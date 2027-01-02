"""Comprehensive tests for TeacherMitra <-> Vaani CRM two-way lead & call-feedback sync."""
from datetime import timedelta
import hashlib
import hmac
import io
import json
import time
import uuid
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.calls.models import LeadCallFeedback, VaaniLeadSync, VaaniWebhookEvent
from apps.calls.sync import sync_pending_leads
from apps.calls.vaani_client import VaaniClientError
from apps.leads.imports import import_leads_from_file
from apps.leads.models import Lead
from apps.partners.models import Partner
from apps.partners.services import submit_lead


def _sign_webhook(secret: str, body_dict: dict, *, ts: int | None = None):
    timestamp = int(time.time()) if ts is None else ts
    raw = json.dumps(body_dict, separators=(",", ":"), sort_keys=True).encode("utf-8")
    sig = "sha256=" + hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.".encode("utf-8") + raw,
        hashlib.sha256,
    ).hexdigest()
    return raw, {
        "HTTP_X_VAANI_TIMESTAMP": str(timestamp),
        "HTTP_X_VAANI_SIGNATURE": sig,
        "HTTP_X_VAANI_EVENT": body_dict.get("event_type", ""),
        "HTTP_X_VAANI_EVENT_ID": str(body_dict.get("event_id", "")),
    }


@override_settings(
    VAANI_SYNC_ENABLED=True,
    VAANI_API_BASE_URL="https://vaaniapp.co.in",
    VAANI_WEBSITE_API_KEY="ws_test_vaani_key",
    VAANI_WEBSITE_SOURCE_CODE="teachermitra_partner",
    VAANI_WEBHOOK_SECRET="whsec_tm_test_secret_999",
    VAANI_SYNC_SCOPE="PARTNER_ONLY",
    VAANI_SYNC_AUTO_DISPATCH=False,
)
class VaaniIntegrationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            email="admin@teachermitra.test",
            name="Super Admin",
            password="Password123!",
            role=User.Role.SUPER_ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.partner_user_a = User.objects.create_user(
            email="partnera@teachermitra.test",
            name="Partner A Contact",
            password="Password123!",
            role=User.Role.PARTNER,
        )
        self.partner_a = Partner.objects.create(
            partner_code="TM-P-1001",
            business_name="Bright Future Academy",
            contact_person="Partner A Contact",
            email="partnera@teachermitra.test",
            phone="9830010001",
            status=Partner.Status.ACTIVE,
            user=self.partner_user_a,
            created_by=self.admin,
        )
        self.partner_user_b = User.objects.create_user(
            email="partnerb@teachermitra.test",
            name="Partner B Contact",
            password="Password123!",
            role=User.Role.PARTNER,
        )
        self.partner_b = Partner.objects.create(
            partner_code="TM-P-1002",
            business_name="Horizon Scholars",
            contact_person="Partner B Contact",
            email="partnerb@teachermitra.test",
            phone="9830010002",
            status=Partner.Status.ACTIVE,
            user=self.partner_user_b,
            created_by=self.admin,
        )

    def test_single_partner_lead_and_bulk_import_enqueue_and_sync_to_vaani(self):
        # 1. Single lead submission creates VaaniLeadSync PENDING
        lead = submit_lead(
            self.partner_user_a,
            {
                "full_name": "Ananya Roy",
                "phone": "9830020001",
                "desired_course": "MBBS Abroad",
                "partner_submitted_notes": "Looking for 2027 intake",
            },
        )
        sync_row = VaaniLeadSync.objects.get(lead=lead)
        self.assertEqual(sync_row.sync_status, VaaniLeadSync.SyncStatus.PENDING)

        # 2. Bulk CSV import by Partner A enqueues 2 more leads
        csv_content = b"Name,Phone\nRohan Das,9830020002\nMeera Sen,9830020003\n"
        uploaded = SimpleUploadedFile("partner_leads.csv", csv_content, content_type="text/csv")
        res = import_leads_from_file(self.partner_user_a, uploaded, partner=self.partner_a)
        self.assertEqual(res["imported_count"], 2)
        self.assertEqual(VaaniLeadSync.objects.filter(sync_status=VaaniLeadSync.SyncStatus.PENDING).count(), 3)

        # 3. sync_pending_leads pushes all 3 via Vaani batch endpoint
        all_ids = list(Lead.objects.order_by("pk").values_list("pk", flat=True))
        mock_batch_response = {
            "created_count": 3,
            "duplicate_count": 0,
            "error_count": 0,
            "results": [
                {"external_lead_id": str(lid), "lead_id": 500 + idx, "is_duplicate": False, "status": "created"}
                for idx, lid in enumerate(all_ids)
            ],
        }
        with patch("apps.calls.sync.push_batch_leads_to_vaani", return_value=mock_batch_response) as mock_push:
            summary = sync_pending_leads(limit=50)
            self.assertEqual(summary["synced"], 3)
            self.assertEqual(summary["failed"], 0)
            mock_push.assert_called_once()

        sync_row.refresh_from_db()
        self.assertEqual(sync_row.sync_status, VaaniLeadSync.SyncStatus.SYNCED)
        self.assertEqual(sync_row.vaani_lead_id, 500)

    def test_failed_sync_schedules_retry_and_recovers(self):
        lead = submit_lead(self.partner_user_a, {"full_name": "Retry Student", "phone": "9830020099"})
        with patch("apps.calls.sync.push_single_lead_to_vaani", side_effect=VaaniClientError("Timeout")):
            summary = sync_pending_leads(limit=10)
            self.assertEqual(summary["failed"], 1)
        row = VaaniLeadSync.objects.get(lead=lead)
        self.assertEqual(row.attempt_count, 1)
        self.assertIn("Timeout", row.last_error)

        # Make due and recover
        row.next_retry_at = timezone.now() - timedelta(seconds=5)
        row.save(update_fields=["next_retry_at"])
        with patch("apps.calls.sync.push_single_lead_to_vaani", return_value={"lead_id": 777, "is_duplicate": False}):
            summary2 = sync_pending_leads(limit=10)
            self.assertEqual(summary2["synced"], 1)
        row.refresh_from_db()
        self.assertEqual(row.sync_status, VaaniLeadSync.SyncStatus.SYNCED)
        self.assertEqual(row.vaani_lead_id, 777)

    def test_webhook_security_idempotency_monotonicity_and_admission(self):
        lead = submit_lead(self.partner_user_a, {"full_name": "Soham Ghosh", "phone": "9830030001"})
        url = reverse("vaani-webhook")

        # 1. Invalid signature rejected with 401
        raw, headers = _sign_webhook("wrong_secret", {"event_id": str(uuid.uuid4()), "event_type": "webhook.ping"})
        r_bad = self.client.post(url, data=raw, content_type="application/json", **headers)
        self.assertEqual(r_bad.status_code, 401)

        # 2. Expired timestamp (>5 min) rejected with 401
        raw_old, headers_old = _sign_webhook(
            "whsec_tm_test_secret_999",
            {"event_id": str(uuid.uuid4()), "event_type": "webhook.ping"},
            ts=int(time.time()) - 600,
        )
        r_old = self.client.post(url, data=raw_old, content_type="application/json", **headers_old)
        self.assertEqual(r_old.status_code, 401)

        # 3. Valid call.logged (INTERESTED) updates Lead.status and records feedback
        ev1_id = str(uuid.uuid4())
        callback_dt = (timezone.now() + timedelta(days=2)).isoformat()
        call_payload = {
            "event_id": ev1_id,
            "event_type": "call.logged",
            "source_code": "teachermitra_partner",
            "external_lead_id": str(lead.pk),
            "vaani_lead_id": 901,
            "lead_status": "INTERESTED",
            "lead_status_label": "Interested",
            "assigned_caller_name": "Priya Caller Internal",
            "data": {
                "call_id": 4401,
                "direction": "OUTBOUND",
                "outcome": "INTERESTED",
                "outcome_label": "Interested",
                "notes": "Student interested in MBA 2027 intake; requested brochure.",
                "duration_seconds": 145,
                "started_at": timezone.now().isoformat(),
                "callback_at": callback_dt,
                "interested_course": "MBA",
                "caller_name": "Priya Caller Internal",
            },
        }
        raw1, h1 = _sign_webhook("whsec_tm_test_secret_999", call_payload)
        r1 = self.client.post(url, data=raw1, content_type="application/json", **h1)
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.json()["status"], "processed")

        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.INTERESTED)
        self.assertEqual(LeadCallFeedback.objects.filter(lead=lead).count(), 1)

        # 4. Duplicate event_id is safely ignored (idempotent)
        r1_dup = self.client.post(url, data=raw1, content_type="application/json", **h1)
        self.assertEqual(r1_dup.status_code, 200)
        self.assertEqual(r1_dup.json()["status"], "duplicate")
        self.assertEqual(LeadCallFeedback.objects.filter(lead=lead).count(), 1)

        # 5. Monotonicity guard: subsequent NO_ANSWER saves feedback WITHOUT downgrading INTERESTED
        no_ans_payload = {
            "event_id": str(uuid.uuid4()),
            "event_type": "call.logged",
            "source_code": "teachermitra_partner",
            "external_lead_id": str(lead.pk),
            "vaani_lead_id": 901,
            "lead_status": "NO_ANSWER",
            "data": {
                "call_id": 4402,
                "outcome": "NO_ANSWER",
                "outcome_label": "No Answer",
                "notes": "Did not pick up follow-up ring.",
                "duration_seconds": 0,
                "started_at": timezone.now().isoformat(),
                "caller_name": "Priya Caller Internal",
            },
        }
        raw2, h2 = _sign_webhook("whsec_tm_test_secret_999", no_ans_payload)
        r2 = self.client.post(url, data=raw2, content_type="application/json", **h2)
        self.assertEqual(r2.status_code, 200)
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.INTERESTED)
        self.assertEqual(LeadCallFeedback.objects.filter(lead=lead).count(), 2)

        # 6. Admission recorded advances to ADMISSION_CONFIRMED
        adm_payload = {
            "event_id": str(uuid.uuid4()),
            "event_type": "admission.recorded",
            "source_code": "teachermitra_partner",
            "external_lead_id": str(lead.pk),
            "vaani_lead_id": 901,
            "lead_status": "ADMISSION_DONE",
            "data": {
                "admission_id": 12,
                "college": "Techno India University",
                "course": "MBA",
                "notes": "Seat locked",
                "caller_name": "Priya Caller Internal",
            },
        }
        raw3, h3 = _sign_webhook("whsec_tm_test_secret_999", adm_payload)
        r3 = self.client.post(url, data=raw3, content_type="application/json", **h3)
        self.assertEqual(r3.status_code, 200)
        lead.refresh_from_db()
        self.assertEqual(lead.status, Lead.Status.ADMISSION_CONFIRMED)
        self.assertEqual(VaaniWebhookEvent.objects.filter(lead=lead).count(), 3)

    def test_partner_portal_visibility_privacy_and_cross_partner_isolation(self):
        lead_a = submit_lead(self.partner_user_a, {"full_name": "Student Alpha", "phone": "9830040001"})
        fb_visible = LeadCallFeedback.objects.create(
            lead=lead_a,
            external_call_id=8801,
            outcome="INTERESTED",
            outcome_label="Interested",
            outcome_category=LeadCallFeedback.OutcomeCategory.INTERESTED,
            duration_seconds=120,
            started_at=timezone.now(),
            interested_course="BCA",
            raw_notes="Student asked for scholarship details.",
            partner_feedback="Student asked for scholarship details.",
            is_visible_to_partner=True,
            caller_name="Secret Caller Name",
        )
        fb_hidden = LeadCallFeedback.objects.create(
            lead=lead_a,
            external_call_id=8802,
            outcome="NOT_INTERESTED",
            outcome_label="Not Interested",
            outcome_category=LeadCallFeedback.OutcomeCategory.NOT_INTERESTED,
            duration_seconds=30,
            started_at=timezone.now() - timedelta(hours=1),
            raw_notes="INTERNAL_ONLY_SENSITIVE_NOTE",
            partner_feedback="INTERNAL_ONLY_SENSITIVE_NOTE",
            is_visible_to_partner=False,
            caller_name="Secret Caller Name",
        )

        # Partner A sees visible feedback, NEVER sees hidden note or caller's personal name
        self.client.force_login(self.partner_user_a)
        resp_detail = self.client.get(reverse("partner-portal:detail", args=[lead_a.pk]))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, "Student asked for scholarship details.")
        self.assertContains(resp_detail, "Counselling Team")
        self.assertNotContains(resp_detail, "Secret Caller Name")
        self.assertNotContains(resp_detail, "INTERNAL_ONLY_SENSITIVE_NOTE")

        resp_list = self.client.get(reverse("partner-portal:leads"), {"call_outcome": "INTERESTED"})
        self.assertEqual(resp_list.status_code, 200)
        self.assertContains(resp_list, "Student Alpha")
        self.assertContains(resp_list, "1 call")

        resp_reports = self.client.get(reverse("partner-portal:reports"))
        self.assertEqual(resp_reports.status_code, 200)
        self.assertContains(resp_reports, "Calling &amp; outcome summary")
        self.assertContains(resp_reports, "Student asked for scholarship details.")
        self.assertNotContains(resp_reports, "INTERNAL_ONLY_SENSITIVE_NOTE")

        resp_csv = self.client.get(reverse("partner-portal:reports-export"))
        self.assertEqual(resp_csv.status_code, 200)
        csv_body = b"".join(resp_csv.streaming_content).decode("utf-8")
        self.assertIn("Latest Call Outcome", csv_body)
        self.assertIn("Student asked for scholarship details.", csv_body)
        self.assertNotIn("Secret Caller Name", csv_body)
        self.assertNotIn("INTERNAL_ONLY_SENSITIVE_NOTE", csv_body)

        # Partner B is completely isolated from Partner A's leads and call feedback
        self.client.force_login(self.partner_user_b)
        self.assertEqual(self.client.get(reverse("partner-portal:detail", args=[lead_a.pk])).status_code, 404)
        resp_b_rep = self.client.get(reverse("partner-portal:reports"))
        self.assertEqual(resp_b_rep.status_code, 200)
        self.assertNotContains(resp_b_rep, "Student Alpha")
        self.assertNotContains(resp_b_rep, "Student asked for scholarship details.")

        # Admin sees BOTH feedback entries + caller name and can open Vaani Sync Monitor
        self.client.force_login(self.admin)
        resp_admin_detail = self.client.get(reverse("leads:detail", args=[lead_a.pk]))
        self.assertEqual(resp_admin_detail.status_code, 200)
        self.assertContains(resp_admin_detail, "Secret Caller Name")
        self.assertContains(resp_admin_detail, "INTERNAL_ONLY_SENSITIVE_NOTE")
        self.assertEqual(self.client.get(reverse("leads:vaani-sync")).status_code, 200)

        # Admin updates partner-visible override on visible feedback
        resp_upd = self.client.post(
            reverse("leads:call-feedback-update", args=[lead_a.pk, fb_visible.pk]),
            {"partner_feedback": "Curated partner-safe summary.", "is_visible_to_partner": "on"},
        )
        self.assertEqual(resp_upd.status_code, 302)
        fb_visible.refresh_from_db()
        self.assertEqual(fb_visible.partner_feedback, "Curated partner-safe summary.")
        self.assertEqual(fb_hidden.is_visible_to_partner, False)
