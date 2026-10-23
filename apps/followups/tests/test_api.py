from datetime import timedelta
from unittest.mock import patch

from django.contrib import admin
from django.test import Client, RequestFactory, TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.followups.models import FollowUp, FollowUpHistory
from apps.followups import services
from apps.leads.models import Lead


PASSWORD = "Followup-Test-947!"


@override_settings(
    SECURE_SSL_REDIRECT=False,
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"],
)
class FollowUpAPITests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            "admin-followup@example.com",
            PASSWORD,
            name="Admin",
            role="ADMIN",
            is_staff=True,
        )

        cls.counsellor = User.objects.create_user(
            "counsellor-followup@example.com",
            PASSWORD,
            name="Counsellor",
            role="COUNSELLOR",
        )

        cls.other_counsellor = User.objects.create_user(
            "other-followup@example.com",
            PASSWORD,
            name="Other Counsellor",
            role="COUNSELLOR",
        )

        cls.lead = Lead.objects.create(
            full_name="Followup Student",
            phone="9876543201",
            created_by=cls.admin,
            updated_by=cls.admin,
            assigned_counsellor=cls.counsellor,
        )

        cls.other_lead = Lead.objects.create(
            full_name="Other Student",
            phone="9876543202",
            created_by=cls.admin,
            updated_by=cls.admin,
            assigned_counsellor=cls.other_counsellor,
        )

    def setUp(self):
        self.client = APIClient()

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def create_followup(self, **overrides):
        data = {
            "lead": self.lead.pk,
            "assigned_to": self.counsellor.pk,
            "followup_type": "CALL",
            "scheduled_at": (
                timezone.now() + timedelta(hours=2)
            ).isoformat(),
            "notes": "Initial follow-up",
        }
        data.update(overrides)

        response = self.client.post(
            "/api/v1/followups/",
            data,
            format="json",
        )

        return response

    def test_unauthenticated_access_is_rejected(self):
        response = self.client.get("/api/v1/followups/")
        self.assertEqual(response.status_code, 401)

    def test_list_followups(self):
        self.authenticate(self.admin)

        FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.get("/api/v1/followups/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

    def test_create_followup(self):
        self.authenticate(self.admin)

        response = self.create_followup()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["status"], "SCHEDULED")
        self.assertEqual(
            response.data["lead"],
            self.lead.pk,
        )

        self.assertTrue(
            FollowUp.objects.filter(
                lead=self.lead,
                assigned_to=self.counsellor,
            ).exists()
        )
        event = FollowUpHistory.objects.get(followup_id=response.data["id"])
        self.assertEqual(event.event_type, FollowUpHistory.EventType.SCHEDULED)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual((event.previous_status, event.new_status), ("", FollowUp.Status.SCHEDULED))
        self.assertIsNone(event.previous_scheduled_at)
        self.assertEqual(event.scheduled_at, FollowUp.objects.get(pk=response.data["id"]).scheduled_at)
        self.assertIsNotNone(event.created_at)

    def test_create_followup_with_past_time_is_rejected(self):
        self.authenticate(self.admin)

        response = self.create_followup(
            scheduled_at=(
                timezone.now() - timedelta(hours=1)
            ).isoformat()
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("Follow-up time cannot be in the past.", str(response.data))

    def test_identical_followup_submission_is_rejected_without_duplicate_history(self):
        self.authenticate(self.admin)
        scheduled_at = (timezone.now() + timedelta(days=1)).isoformat()
        data = {
            "lead": self.lead.pk,
            "assigned_to": self.counsellor.pk,
            "followup_type": "CALL",
            "scheduled_at": scheduled_at,
            "notes": "Initial follow-up",
        }
        first = self.client.post("/api/v1/followups/", data, format="json")
        second = self.client.post("/api/v1/followups/", data, format="json")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)
        self.assertEqual(FollowUp.objects.filter(lead=self.lead).count(), 1)
        self.assertEqual(FollowUpHistory.objects.filter(followup_id=first.data["id"]).count(), 1)

    def test_create_followup_with_invalid_assignee_is_rejected(self):
        self.authenticate(self.counsellor)

        response = self.create_followup(
            assigned_to=self.other_counsellor.pk
        )

        self.assertEqual(response.status_code, 400)

    def test_retrieve_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.get(
            f"/api/v1/followups/{followup.pk}/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], followup.pk)
        self.assertEqual(
            response.data["lead_name"],
            "Followup Student",
        )

    def test_update_scheduled_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )
        original_scheduled_at = followup.scheduled_at

        response = self.client.patch(
            f"/api/v1/followups/{followup.pk}/",
            {
                "followup_type": "WHATSAPP",
                "notes": "Updated notes",
                "scheduled_at": (
                    timezone.now() + timedelta(hours=3)
                ).isoformat(),
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["followup_type"], "WHATSAPP")
        self.assertEqual(response.data["notes"], "Updated notes")
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.RESCHEDULED)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual(event.previous_scheduled_at, original_scheduled_at)

    def test_reschedule_conflict_is_atomic_and_does_not_write_history(self):
        self.authenticate(self.admin)
        slot = timezone.now() + timedelta(days=2)
        target = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, followup_type=FollowUp.Type.CALL, scheduled_at=timezone.now() + timedelta(days=1))
        conflict = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, followup_type=FollowUp.Type.CALL, scheduled_at=slot)

        response = self.client.patch(f"/api/v1/followups/{target.pk}/", {
            "scheduled_at": slot.isoformat(), "notes": "Different notes do not change duplicate identity",
        }, format="json")
        self.assertEqual(response.status_code, 400)
        target.refresh_from_db()
        self.assertNotEqual(target.scheduled_at, slot)
        self.assertFalse(target.history.exists())
        self.assertEqual(conflict.scheduled_at, slot)

    def test_reschedule_to_available_slot_records_before_and_after(self):
        self.authenticate(self.admin)
        original = timezone.now() + timedelta(days=1)
        new_slot = timezone.now() + timedelta(days=3)
        followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, followup_type=FollowUp.Type.CALL, scheduled_at=original)
        response = self.client.patch(f"/api/v1/followups/{followup.pk}/", {"scheduled_at": new_slot.isoformat()}, format="json")
        self.assertEqual(response.status_code, 200)
        event = followup.history.get()
        self.assertEqual((event.previous_scheduled_at, event.scheduled_at), (original, new_slot))
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.SCHEDULED, FollowUp.Status.SCHEDULED))
        self.assertEqual(event.actor, self.admin)
        self.assertIsNotNone(event.created_at)

    def test_noop_update_and_self_exclusion_do_not_create_duplicate_event(self):
        self.authenticate(self.admin)
        followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, followup_type=FollowUp.Type.CALL, scheduled_at=timezone.now() + timedelta(days=1))
        response = self.client.patch(f"/api/v1/followups/{followup.pk}/", {
            "scheduled_at": followup.scheduled_at.isoformat(),
            "followup_type": followup.followup_type,
            "notes": followup.notes,
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(followup.history.exists())

    def test_missed_followup_remains_missed_when_edited(self):
        self.authenticate(self.admin)
        original = timezone.now() - timedelta(hours=1)
        new_slot = timezone.now() + timedelta(days=1)
        followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, followup_type=FollowUp.Type.CALL, scheduled_at=original,
            status=FollowUp.Status.MISSED)
        response = self.client.patch(f"/api/v1/followups/{followup.pk}/", {
            "scheduled_at": new_slot.isoformat(), "notes": "Rescheduled after missed call",
        }, format="json")
        self.assertEqual(response.status_code, 200)
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.MISSED)
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.RESCHEDULED)
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.MISSED, FollowUp.Status.MISSED))
        self.assertEqual((event.previous_scheduled_at, event.scheduled_at), (original, new_slot))

    def test_completed_and_cancelled_followups_cannot_be_edited(self):
        self.authenticate(self.admin)
        for state in (FollowUp.Status.COMPLETED, FollowUp.Status.CANCELLED):
            with self.subTest(state=state):
                followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
                    created_by=self.admin, scheduled_at=timezone.now() + timedelta(days=1), status=state)
                original_schedule = followup.scheduled_at
                response = self.client.patch(f"/api/v1/followups/{followup.pk}/", {
                    "scheduled_at": (timezone.now() + timedelta(days=3)).isoformat(), "notes": "Should be rejected",
                }, format="json")
                self.assertEqual(response.status_code, 400)
                followup.refresh_from_db()
                self.assertEqual((followup.status, followup.scheduled_at), (state, original_schedule))
                self.assertFalse(followup.history.exists())

    def test_history_insert_failure_rolls_back_followup_creation(self):
        from apps.followups.services import create_followup
        with patch("apps.followups.services.record_history", side_effect=RuntimeError("history unavailable")):
            with self.assertRaises(RuntimeError):
                create_followup(lead=self.lead, assigned_to=self.counsellor, created_by=self.admin,
                    followup_type=FollowUp.Type.CALL, scheduled_at=timezone.now() + timedelta(days=1))
        self.assertFalse(FollowUp.objects.filter(lead=self.lead).exists())
        self.assertFalse(FollowUpHistory.objects.exists())

    def test_history_insert_failure_rolls_back_followup_status_update(self):
        followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, scheduled_at=timezone.now() + timedelta(days=1))
        with patch("apps.followups.services.record_history", side_effect=RuntimeError("history unavailable")):
            with self.assertRaises(RuntimeError):
                services.complete_followup(followup=followup, actor=self.admin, outcome="Completed")
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.SCHEDULED)
        self.assertFalse(followup.history.exists())

    def test_admin_cannot_add_change_or_delete_followup_history_or_followups(self):
        request = RequestFactory().get("/admin/")
        request.user = self.admin
        history_admin = admin.site._registry[FollowUpHistory]
        followup_admin = admin.site._registry[FollowUp]
        self.assertFalse(history_admin.has_add_permission(request))
        self.assertFalse(history_admin.has_change_permission(request))
        self.assertFalse(history_admin.has_delete_permission(request))
        self.assertFalse(followup_admin.has_add_permission(request))
        self.assertFalse(followup_admin.has_delete_permission(request))
        self.assertEqual(set(followup_admin.get_readonly_fields(request)), {field.name for field in FollowUp._meta.fields if field.name != "id"})

    def test_counsellor_cannot_mutate_another_counsellors_followup(self):
        followup = FollowUp.objects.create(lead=self.other_lead, assigned_to=self.other_counsellor,
            created_by=self.admin, scheduled_at=timezone.now() + timedelta(days=1))
        self.authenticate(self.counsellor)
        update = self.client.patch(f"/api/v1/followups/{followup.pk}/", {"notes": "unauthorized"}, format="json")
        complete = self.client.post(f"/api/v1/followups/{followup.pk}/complete/", {"outcome": "unauthorized"}, format="json")
        self.assertEqual((update.status_code, complete.status_code), (404, 404))
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.SCHEDULED)
        self.assertEqual(followup.notes, "")
        self.assertFalse(followup.history.exists())

    def test_partner_cannot_mutate_followup_on_another_partners_lead(self):
        from apps.partners.models import Partner
        partner_user = User.objects.create_user("followup-partner@example.invalid", PASSWORD, name="Partner", role="PARTNER")
        partner = Partner.objects.create(user=partner_user, business_name="Other partner", contact_person="Owner",
            email="owner@example.invalid", phone="9876543299", created_by=self.admin)
        lead = Lead.objects.create(full_name="Partner student", phone="9876543298", created_by=self.admin,
            updated_by=self.admin, partner=partner, lead_source=Lead.Source.PARTNER)
        followup = FollowUp.objects.create(lead=lead, assigned_to=self.counsellor, created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(days=1))
        self.authenticate(partner_user)
        response = self.client.patch(f"/api/v1/followups/{followup.pk}/", {"notes": "unauthorized"}, format="json")
        self.assertEqual(response.status_code, 403)
        complete = self.client.post(f"/api/v1/followups/{followup.pk}/complete/", {"outcome": "unauthorized"}, format="json")
        self.assertEqual(complete.status_code, 403)
        followup.refresh_from_db()
        self.assertEqual(followup.notes, "")
        self.assertFalse(followup.history.exists())

    def test_invalid_followup_ids_cannot_be_updated_or_completed(self):
        self.authenticate(self.admin)
        update = self.client.patch("/api/v1/followups/999999/", {"notes": "x"}, format="json")
        complete = self.client.post("/api/v1/followups/999999/complete/", {}, format="json")
        self.assertEqual((update.status_code, complete.status_code), (404, 404))

    def test_due_time_boundary_and_offset_are_accepted_exactly(self):
        from datetime import datetime
        from django.core.exceptions import ValidationError
        from apps.followups.forms import FollowUpForm
        from apps.followups.services import create_followup

        now = timezone.make_aware(datetime(2030, 2, 3, 12, 0), timezone.get_current_timezone())
        with patch("apps.followups.services.timezone.now", return_value=now):
            with self.assertRaises(ValidationError):
                create_followup(lead=self.lead, assigned_to=self.counsellor, created_by=self.admin,
                    followup_type=FollowUp.Type.CALL, scheduled_at=now - timedelta(microseconds=1))
            created = create_followup(lead=self.lead, assigned_to=self.counsellor, created_by=self.admin,
                followup_type=FollowUp.Type.CALL, scheduled_at=now + timedelta(microseconds=1))
        self.assertEqual(created.scheduled_at, now + timedelta(microseconds=1))

        local_value = timezone.localtime(now + timedelta(hours=1))
        form = FollowUpForm(data={
            "followup_type": FollowUp.Type.MEETING,
            "scheduled_at": local_value.strftime("%Y-%m-%dT%H:%M"),
            "assigned_to": self.counsellor.pk,
            "notes": "Local time",
        })
        self.assertTrue(form.is_valid(), form.errors)
        self.assertTrue(timezone.is_aware(form.cleaned_data["scheduled_at"]))
        self.assertEqual(timezone.localtime(form.cleaned_data["scheduled_at"]).hour, local_value.hour)

        followup = FollowUp.objects.create(lead=self.lead, assigned_to=self.counsellor,
            created_by=self.admin, scheduled_at=now)
        self.authenticate(self.admin)
        with patch("apps.followups.services.timezone.now", return_value=now):
            response = self.client.post(f"/api/v1/followups/{followup.pk}/mark-missed/", {}, format="json")
        self.assertEqual(response.status_code, 200)
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.MISSED)
        self.assertEqual(followup.history.get().previous_status, FollowUp.Status.SCHEDULED)

        explicit_offset_time = now + timedelta(hours=2)
        self.authenticate(self.admin)
        with patch("apps.followups.services.timezone.now", return_value=now):
            response = self.create_followup(scheduled_at=explicit_offset_time.isoformat())
        self.assertEqual(response.status_code, 201)
        created = FollowUp.objects.get(pk=response.data["id"])
        self.assertEqual(created.scheduled_at, explicit_offset_time)

    def test_complete_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.post(
            f"/api/v1/followups/{followup.pk}/complete/",
            {
                "outcome": "Student is interested",
                "notes": "Discussed MBA options.",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "COMPLETED")
        self.assertEqual(
            response.data["outcome"],
            "Student is interested",
        )
        self.assertIsNotNone(response.data["completed_at"])
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.COMPLETED)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.SCHEDULED, FollowUp.Status.COMPLETED))
        self.assertEqual(event.previous_scheduled_at, followup.scheduled_at)
        self.assertEqual(event.scheduled_at, followup.scheduled_at)

    def test_missed_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() - timedelta(hours=1),
        )

        response = self.client.post(
            f"/api/v1/followups/{followup.pk}/mark-missed/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "MISSED")
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.MISSED)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.SCHEDULED, FollowUp.Status.MISSED))
        self.assertEqual(event.previous_scheduled_at, followup.scheduled_at)
        self.assertEqual(event.scheduled_at, followup.scheduled_at)

    def test_future_followup_cannot_be_marked_missed(self):
        self.authenticate(self.admin)
        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )
        response = self.client.post(f"/api/v1/followups/{followup.pk}/mark-missed/", {}, format="json")
        self.assertEqual(response.status_code, 400)
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.SCHEDULED)
        self.assertFalse(followup.history.exists())

    def test_web_reschedule_updates_schedule_and_actor_history(self):
        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )
        client = Client()
        client.force_login(self.admin)
        response = client.get(f"/followups/{followup.pk}/edit/")
        self.assertEqual(response.status_code, 200)
        new_time = timezone.localtime(timezone.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        response = client.post(f"/followups/{followup.pk}/edit/", {
            "followup_type": "MEETING",
            "scheduled_at": new_time.strftime("%Y-%m-%dT%H:%M"),
            "notes": "Moved by counsellor",
        })
        self.assertEqual(response.status_code, 302)
        followup.refresh_from_db()
        event = followup.history.get()
        self.assertEqual(followup.followup_type, FollowUp.Type.MEETING)
        self.assertEqual(event.event_type, FollowUpHistory.EventType.RESCHEDULED)
        self.assertEqual(event.actor, self.admin)

    def test_web_edit_of_missed_followup_preserves_missed_status(self):
        original_time = timezone.now() - timedelta(hours=1)
        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=original_time,
            status=FollowUp.Status.MISSED,
        )
        client = Client()
        client.force_login(self.admin)
        response = client.get(f"/followups/{followup.pk}/edit/")
        self.assertEqual(response.status_code, 200)

        new_time = timezone.localtime(timezone.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        response = client.post(f"/followups/{followup.pk}/edit/", {
            "followup_type": "MEETING",
            "scheduled_at": new_time.strftime("%Y-%m-%dT%H:%M"),
            "notes": "Rescheduled after missed contact",
        })
        self.assertEqual(response.status_code, 302)
        followup.refresh_from_db()
        self.assertEqual(followup.status, FollowUp.Status.MISSED)
        self.assertEqual(followup.followup_type, FollowUp.Type.MEETING)
        self.assertEqual(followup.scheduled_at, new_time)
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.RESCHEDULED)
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.MISSED, FollowUp.Status.MISSED))
        self.assertEqual(event.actor, self.admin)

    def test_web_edit_rejects_completed_and_cancelled_followups(self):
        client = Client()
        client.force_login(self.admin)
        for state in (FollowUp.Status.COMPLETED, FollowUp.Status.CANCELLED):
            with self.subTest(state=state):
                followup = FollowUp.objects.create(
                    lead=self.lead,
                    assigned_to=self.counsellor,
                    created_by=self.admin,
                    scheduled_at=timezone.now() + timedelta(days=1),
                    status=state,
                )
                original_time = followup.scheduled_at
                path = f"/followups/{followup.pk}/edit/"
                self.assertEqual(client.get(path).status_code, 403)
                self.assertEqual(client.post(path, {
                    "followup_type": "MEETING",
                    "scheduled_at": timezone.localtime(timezone.now() + timedelta(days=3)).strftime("%Y-%m-%dT%H:%M"),
                    "notes": "Must remain terminal",
                }).status_code, 403)
                followup.refresh_from_db()
                self.assertEqual((followup.status, followup.scheduled_at), (state, original_time))
                self.assertFalse(followup.history.exists())

    def test_web_reschedule_cannot_cross_lead_visibility(self):
        followup = FollowUp.objects.create(
            lead=self.other_lead,
            assigned_to=self.other_counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )
        client = Client()
        client.force_login(self.counsellor)
        self.assertEqual(client.get(f"/followups/{followup.pk}/edit/").status_code, 404)

    def test_cancel_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.post(
            f"/api/v1/followups/{followup.pk}/cancel/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "CANCELLED")
        event = followup.history.get()
        self.assertEqual(event.event_type, FollowUpHistory.EventType.CANCELLED)
        self.assertEqual(event.actor, self.admin)
        self.assertEqual((event.previous_status, event.new_status), (FollowUp.Status.SCHEDULED, FollowUp.Status.CANCELLED))
        self.assertEqual(event.previous_scheduled_at, followup.scheduled_at)
        self.assertEqual(event.scheduled_at, followup.scheduled_at)

    def test_delete_endpoint_cancels_followup(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.delete(
            f"/api/v1/followups/{followup.pk}/"
        )

        self.assertEqual(response.status_code, 204)

        followup.refresh_from_db()
        self.assertEqual(
            followup.status,
            FollowUp.Status.CANCELLED,
        )

    def test_completed_followup_cannot_be_edited(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
            status=FollowUp.Status.COMPLETED,
        )

        response = self.client.patch(
            f"/api/v1/followups/{followup.pk}/",
            {
                "notes": "Trying to change completed follow-up",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)

    def test_today_endpoint(self):
        self.authenticate(self.admin)

        FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now(),
        )

        response = self.client.get(
            "/api/v1/followups/today/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_upcoming_endpoint(self):
        self.authenticate(self.admin)

        FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(days=1),
        )

        response = self.client.get(
            "/api/v1/followups/upcoming/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_missed_endpoint(self):
        self.authenticate(self.admin)

        FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() - timedelta(hours=2),
            status=FollowUp.Status.MISSED,
        )

        response = self.client.get(
            "/api/v1/followups/missed/"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)

    def test_counsellor_can_access_own_followup(self):
        self.authenticate(self.counsellor)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.get(
            f"/api/v1/followups/{followup.pk}/"
        )

        self.assertEqual(response.status_code, 200)

    def test_counsellor_cannot_access_other_lead_followup(self):
        self.authenticate(self.counsellor)

        followup = FollowUp.objects.create(
            lead=self.other_lead,
            assigned_to=self.other_counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.get(
            f"/api/v1/followups/{followup.pk}/"
        )

        self.assertIn(response.status_code, (403, 404))

    def test_complete_missing_outcome_is_allowed(self):
        self.authenticate(self.admin)

        followup = FollowUp.objects.create(
            lead=self.lead,
            assigned_to=self.counsellor,
            created_by=self.admin,
            scheduled_at=timezone.now() + timedelta(hours=1),
        )

        response = self.client.post(
            f"/api/v1/followups/{followup.pk}/complete/",
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data["status"],
            FollowUp.Status.COMPLETED,
        )
