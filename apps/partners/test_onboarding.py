import tempfile
from django.test import TransactionTestCase, override_settings, Client
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse
from rest_framework.test import APIClient
from apps.accounts.models import User
from apps.documents.models import Document
from . import services, onboarding
from .models import Partner

PASSWORD = "Cedar-River-Partner-97!"


@override_settings(SECURE_SSL_REDIRECT=False)
class OnboardingTests(TransactionTestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.settings_override = override_settings(PRIVATE_DOCUMENT_ROOT=self.directory.name)
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.admin = User.objects.create_user("onboarding-admin@example.com", name="Admin", role="ADMIN")
        self.staff = User.objects.create_user("onboarding-staff@example.com", name="Staff")
        self.partner = services.register_partner({"business_name": "Example partner", "contact_person": "Asha", "email": "newpartner@example.com", "phone": "9876543210", "partner_type": "INDIVIDUAL"}, PASSWORD)
        self.user = self.partner.user
        self.api = APIClient()
        self.api.force_authenticate(self.user)

    def file(self, data=b"%PDF-1.4\nPrivate document\n%%EOF", name="proof.pdf"):
        return SimpleUploadedFile(name, data, content_type="application/pdf")

    def complete(self, business=False):
        onboarding.save_draft(self.user, {"address": "Address", "city": "Pune", "state": "MH", "pincode": "411001", "tax_type": "PAN", "tax_identifier": "ABCDE1234F", "partner_type": "CORPORATE" if business else "INDIVIDUAL"})
        self.partner.refresh_from_db()
        for requirement in onboarding.progress(self.partner)["requirements"]:
            onboarding.upload_document(self.user, requirement["code"], self.file())
        onboarding.submit_onboarding(self.user)
        self.partner.refresh_from_db()

    def verify(self):
        for doc in self.partner.onboarding_documents.all():
            onboarding.review_document(self.admin, doc.pk, "verify")

    def test_signup_login_limited_dashboard_and_api_gates(self):
        self.assertTrue(self.client.login(email=self.user.email, password=PASSWORD))
        self.assertContains(self.client.get(reverse("partner-portal:dashboard")), "Complete your onboarding")
        for route in ("leads", "submit", "reports", "profile"):
            self.assertEqual(self.client.get(reverse("partner-portal:" + route)).status_code, 403)
        self.assertEqual(self.api.get(reverse("partner-api:leads")).status_code, 403)
        self.assertEqual(self.api.post(reverse("partner-api:leads"), {"full_name": "Blocked", "phone": "9876543219"}).status_code, 403)
        self.assertEqual(self.api.get(reverse("partner-api:onboarding")).status_code, 200)
        with self.assertRaises(PermissionDenied):
            services.submit_lead(self.user, {"full_name": "Blocked", "phone": "9876543219"})

    def test_draft_progress_upload_validation_and_submit(self):
        response = self.api.patch(reverse("partner-api:onboarding"), {"address": "Saved address"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["status"], "ONBOARDING")
        self.assertEqual(self.api.patch(reverse("partner-api:onboarding"), {"status": "ACTIVE"}).status_code, 400)
        with self.assertRaises(ValidationError):
            onboarding.submit_onboarding(self.user)
        for file in (self.file(b"not PDF"), self.file(name="proof.exe")):
            with self.assertRaises(ValidationError):
                onboarding.upload_document(self.user, "CANCELLED_CHEQUE", file)
        self.assertFalse(Document.objects.exists())
        self.complete(business=True)
        self.assertEqual(self.partner.status, "SUBMITTED")
        self.assertEqual(onboarding.progress(self.partner)["percent"], 100)
        self.assertEqual(self.partner.onboarding_documents.count(), 4)
        with self.assertRaises(ValidationError):
            onboarding.save_draft(self.user, {"business_name": "Changed during review"})
        with self.assertRaises(ValidationError):
            onboarding.upload_document(self.user, "CANCELLED_CHEQUE", self.file())

    def test_document_verification_required_then_full_access(self):
        self.complete()
        with self.assertRaises(ValidationError):
            onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        self.verify()
        partner = onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        self.assertEqual(partner.status, "ACTIVE")
        self.assertEqual(self.api.get(reverse("partner-api:leads")).status_code, 200)
        response = self.api.post(reverse("partner-api:leads"), {"full_name": "Approved student", "phone": "9876543219"})
        self.assertEqual(response.status_code, 201)
        self.assertTrue(partner.onboarding_history.filter(action="APPROVE").exists())

    def test_changes_replacement_and_resubmission(self):
        self.complete()
        doc = self.partner.onboarding_documents.first()
        onboarding.review_document(self.admin, doc.pk, "reject", "Unreadable image")
        with self.assertRaises(ValidationError):
            onboarding.review_onboarding(self.admin, self.partner.pk, "changes")
        onboarding.review_onboarding(self.admin, self.partner.pk, "changes", "Replace the unreadable proof")
        self.assertEqual(self.api.get(reverse("partner-api:onboarding")).data["feedback"], "Replace the unreadable proof")
        with self.assertRaises(ValidationError):
            onboarding.submit_onboarding(self.user)
        replaced = onboarding.upload_document(self.user, doc.document_type, self.file())
        self.assertEqual(replaced.pk, doc.pk)
        self.assertEqual(replaced.status, "SUBMITTED")
        onboarding.submit_onboarding(self.user)
        self.verify()
        onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        self.assertEqual(self.api.get(reverse("partner-api:leads")).status_code, 200)

    def test_rejection_keeps_limited_login_and_blocks_mutation(self):
        self.complete()
        onboarding.review_onboarding(self.admin, self.partner.pk, "reject", "Unable to verify identity")
        self.assertTrue(self.client.login(email=self.user.email, password=PASSWORD))
        self.assertContains(self.client.get(reverse("partner-portal:dashboard")), "Unable to verify identity")
        self.assertEqual(self.api.get(reverse("partner-api:leads")).status_code, 403)
        with self.assertRaises(ValidationError):
            onboarding.save_draft(self.user, {"city": "Other"})

    def test_private_documents_owner_admin_only(self):
        doc = onboarding.upload_document(self.user, "CANCELLED_CHEQUE", self.file())
        self.assertIsNone(doc.application_id)
        self.assertIsNone(doc.lead_id)
        with self.assertRaises(ValueError):
            _ = doc.file.url
        url = reverse("partner-api:onboarding-file", args=[doc.pk])
        response = self.api.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "private, no-store")
        self.assertIn("attachment", response["Content-Disposition"])
        response.close()
        # Streaming response cleanup fires request_finished and closes the
        # CONN_MAX_AGE=0 connection. TransactionTestCase allows the next ORM
        # operation to establish a fresh connection safely.
        self.assertTrue(Document.objects.filter(pk=doc.pk).exists())
        other = services.register_partner({"business_name": "Other", "contact_person": "Other", "email": "otheronboard@example.com", "phone": "9876543218"}, PASSWORD)
        self.api.force_authenticate(other.user)
        self.assertEqual(self.api.get(url).status_code, 404)
        self.api.force_authenticate(self.staff)
        self.assertEqual(self.api.get(reverse("partner-document-review-api", args=[doc.pk])).status_code, 403)
        self.api.force_authenticate(self.admin)
        response = self.api.get(reverse("partner-document-review-api", args=[doc.pk]))
        self.assertEqual(response.status_code, 200)
        response.close()
        self.assertTrue(Document.objects.filter(pk=doc.pk).exists())

    def test_admin_api_no_status_shortcuts_and_csrf(self):
        self.api.force_authenticate(self.admin)
        url = reverse("partner-onboarding-review-api", args=[self.partner.pk])
        self.assertEqual(self.api.post(url, {"decision": "approve"}).status_code, 400)
        self.assertEqual(self.api.patch(f"/api/v1/partners/{self.partner.pk}/", {"status": "ACTIVE"}).status_code, 400)
        self.complete()
        self.assertEqual(self.api.get(url).status_code, 200)
        for doc in self.partner.onboarding_documents.all():
            self.assertEqual(self.api.post(reverse("partner-document-review-api", args=[doc.pk]), {"decision": "verify"}).status_code, 200)
        self.assertEqual(self.api.post(url, {"decision": "approve"}).status_code, 200)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        self.assertEqual(client.post(reverse("partner-portal:onboarding-submit")).status_code, 403)
        client.force_login(self.admin)
        self.assertEqual(client.post(reverse("partners:onboarding", args=[self.partner.pk]), {"decision": "approve"}).status_code, 403)

    def test_tax_nonapplicability_requires_explanation(self):
        onboarding.save_draft(self.user, {"tax_type": "NOT_APPLICABLE"})
        self.partner.refresh_from_db()
        self.assertIn("tax_explanation", onboarding.progress(self.partner)["missing_fields"])
        self.assertNotIn("TAX_DOCUMENT", [item["code"] for item in onboarding.progress(self.partner)["requirements"]])

    def test_web_onboarding_and_admin_review_screens(self):
        self.client.force_login(self.user)
        self.assertContains(self.client.get(reverse("partner-portal:onboarding")), "Save and continue later")
        self.complete()
        self.assertContains(self.client.get(reverse("partner-portal:onboarding")), "Submitted for review")
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse("partners:onboarding", args=[self.partner.pk])), "Verify document")
        doc = self.partner.onboarding_documents.first()
        response = self.client.post(reverse("partners:document-review", args=[doc.pk]), {"decision": "verify"})
        self.assertEqual(response.status_code, 302)
        response = self.client.post(reverse("partners:onboarding", args=[self.partner.pk]), {"decision": "changes", "feedback": "Update the address"})
        self.assertEqual(response.status_code, 302)
        self.partner.refresh_from_db()
        self.assertEqual(self.partner.status, "CHANGES_REQUIRED")

    def test_public_api_signup_and_real_login(self):
        api = APIClient()
        data = {"business_name": "API signup", "contact_person": "Sam", "email": "api-signup@example.com", "phone": "9876543211", "partner_type": "INDIVIDUAL", "city": "", "state": "", "password": PASSWORD, "password_confirm": PASSWORD}
        self.assertEqual(api.post("/api/v1/partners/signup/", {**data, "status": "ACTIVE"}).status_code, 400)
        self.assertEqual(api.post("/api/v1/partners/signup/", data).status_code, 201)
        self.assertEqual(api.post("/api/v1/partners/signup/", data).status_code, 400)
        response = api.post(reverse("auth-api:login"), {"email": data["email"], "password": PASSWORD})
        self.assertEqual(response.status_code, 200)
        api.credentials(HTTP_AUTHORIZATION="Bearer " + response.data["access"])
        self.assertEqual(api.get(reverse("partner-api:onboarding")).status_code, 200)
        self.assertEqual(api.get(reverse("partner-api:leads")).status_code, 403)

    def test_suspension_restore_requires_prior_approval(self):
        self.complete()
        self.verify()
        onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        services.update_partner(self.admin, self.partner.pk, {"status": "SUSPENDED"})
        self.user.refresh_from_db()
        with self.assertRaises(PermissionDenied):
            services.submit_lead(self.user, {"full_name": "Blocked", "phone": "9876543219"})
        services.update_partner(self.admin, self.partner.pk, {"status": "ACTIVE"})
        self.user.refresh_from_db()
        self.assertTrue(self.user.is_active)
        self.assertEqual(self.api.get(reverse("partner-api:leads")).status_code, 200)

    def test_upload_advances_status_download_link_and_readable_labels(self):
        self.assertEqual(self.partner.status, "REGISTERED")
        doc = onboarding.upload_document(self.user, "CANCELLED_CHEQUE", self.file(name="cheque.pdf"))
        self.partner.refresh_from_db()
        self.assertEqual(self.partner.status, "ONBOARDING")
        self.assertTrue(
            self.partner.onboarding_history.filter(action="DOCUMENT_UPLOADED", new_status="ONBOARDING").exists()
        )

        # Limited dashboard shows human-readable labels, never raw DB keys/enum codes
        self.client.force_login(self.user)
        limited_resp = self.client.get(reverse("partner-portal:dashboard"))
        self.assertEqual(limited_resp.status_code, 200)
        self.assertContains(limited_resp, "badge-status")
        self.assertContains(limited_resp, "PAN / GST Number")
        self.assertNotContains(limited_resp, "tax_identifier")
        self.assertNotContains(limited_resp, "ID_ADDRESS_PROOF")

        # Onboarding page exposes download link for partner's uploaded file
        onb_resp = self.client.get(reverse("partner-portal:onboarding"))
        self.assertEqual(onb_resp.status_code, 200)
        file_url = reverse("partner-portal:onboarding-file", args=[doc.pk])
        self.assertContains(onb_resp, file_url)
        dl_resp = self.client.get(file_url)
        self.assertEqual(dl_resp.status_code, 200)
        dl_resp.close()

    def test_fingerprint_assessment_blocked_by_default_and_cannot_self_enable(self):
        from apps.assessments.permissions import (
            can_use_fingerprint_assessments,
            can_record_consent,
            get_user_centres,
            visible_assessments,
        )

        # Unapproved partner cannot be granted Fingerprint Assessment access by admin
        with self.assertRaises(ValidationError):
            services.set_fingerprint_assessment_access(self.admin, self.partner.pk, True)

        # Complete & approve partner WITHOUT enabling Fingerprint Assessment
        self.complete()
        self.verify()
        onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        self.partner.refresh_from_db()
        self.assertEqual(self.partner.status, "ACTIVE")
        self.assertFalse(self.partner.fingerprint_assessment_enabled)

        # Strict backend permission enforcement
        self.assertFalse(can_use_fingerprint_assessments(self.user))
        self.assertFalse(can_record_consent(self.user))
        self.assertEqual(get_user_centres(self.user).count(), 0)
        self.assertEqual(visible_assessments(self.user).count(), 0)

        # Strict HTTP/middleware enforcement
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("assessments:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("assessments:create")).status_code, 403)

        # Partner portal hides Fingerprint Assessment navigation & spotlight when not enabled
        dash_resp = self.client.get(reverse("partner-portal:dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertNotContains(dash_resp, reverse("assessments:dashboard"))
        self.assertNotContains(dash_resp, "Fingerprint Assessment Centre")

        # Partner cannot self-grant via profile form or API
        self.client.post(
            reverse("partner-portal:profile"),
            {
                "contact_person": self.partner.contact_person,
                "phone": self.partner.phone,
                "alternate_phone": "",
                "address": self.partner.address,
                "city": self.partner.city,
                "state": self.partner.state,
                "pincode": self.partner.pincode,
                "fingerprint_assessment_enabled": "on",
            },
        )
        self.partner.refresh_from_db()
        self.assertFalse(self.partner.fingerprint_assessment_enabled)

        api_patch = self.api.patch(
            reverse("partner-api:profile"),
            {"fingerprint_assessment_enabled": True, "city": "Kolkata"},
            format="json",
        )
        self.assertEqual(api_patch.status_code, 400)
        self.partner.refresh_from_db()
        self.assertFalse(self.partner.fingerprint_assessment_enabled)

    def test_admin_enable_fingerprint_assessment_provisions_centre_and_revocation_blocks(self):
        from apps.assessments.models import Assessment, AssessmentCentre
        from apps.assessments.permissions import can_use_fingerprint_assessments, get_user_centres

        self.complete()
        self.verify()

        # Approve AND authorize Fingerprint Assessment in one atomic admin decision
        onboarding.review_onboarding(
            self.admin,
            self.partner.pk,
            "approve",
            feedback="Approved as biometric partner centre.",
            enable_fingerprint_assessment=True,
        )
        self.partner.refresh_from_db()
        self.assertEqual(self.partner.status, "ACTIVE")
        self.assertTrue(self.partner.fingerprint_assessment_enabled)
        self.assertTrue(can_use_fingerprint_assessments(self.user))

        # Auto-provisioned isolated AssessmentCentre exists
        centres = list(get_user_centres(self.user))
        self.assertEqual(len(centres), 1)
        centre = centres[0]
        self.assertEqual(centre.partner_id, self.partner.pk)
        self.assertTrue(centre.is_active)

        # Authorized partner sees Fingerprint Assessments in Partner Portal & stays inside partner shell
        self.client.force_login(self.user)
        dash_resp = self.client.get(reverse("partner-portal:dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, reverse("assessments:dashboard"))
        self.assertContains(dash_resp, "Fingerprint Assessment Centre")

        assess_resp = self.client.get(reverse("assessments:dashboard"))
        self.assertEqual(assess_resp.status_code, 200)
        self.assertContains(assess_resp, "Partner Portal")
        self.assertNotContains(assess_resp, reverse("accounts:employee-list"))

        # Authorized partner can register a student at their centre
        create_resp = self.client.post(
            reverse("assessments:create"),
            {
                "student_name": "Aarav Sen",
                "date_of_birth": "2010-05-14",
                "gender": "MALE",
                "guardian_name": "Sunita Sen",
                "assessment_date": "2026-12-10",
                "centre": centre.pk,
                "record_consent": "on",
            },
        )
        self.assertEqual(create_resp.status_code, 302)
        assessment = Assessment.objects.get(student_name="Aarav Sen")
        self.assertEqual(assessment.centre_id, centre.pk)

        # A second approved partner WITHOUT fingerprint access is strictly blocked
        other = services.register_partner(
            {"business_name": "Other Partner", "contact_person": "Riya", "email": "otherfp@example.com", "phone": "9876543222"},
            PASSWORD,
        )
        other.status = Partner.Status.ACTIVE
        other.save(update_fields=["status"])
        self.client.force_login(other.user)
        self.assertEqual(self.client.get(reverse("assessments:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("assessments:detail", args=[assessment.reference])).status_code, 403)

        # Admin filter works accurately
        self.client.force_login(self.admin)
        enabled_list = self.client.get(reverse("partners:list") + "?fingerprint_access=enabled")
        self.assertContains(enabled_list, self.partner.business_name)
        self.assertNotContains(enabled_list, other.business_name)

        # Admin revokes Fingerprint Assessment access -> immediately blocks partner
        revoke_resp = self.client.post(
            reverse("partners:fingerprint-access", args=[self.partner.pk]),
            {"enabled": "false"},
        )
        self.assertEqual(revoke_resp.status_code, 302)
        self.partner.refresh_from_db()
        self.assertFalse(self.partner.fingerprint_assessment_enabled)

        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("assessments:dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("assessments:detail", args=[assessment.reference])).status_code, 403)
        self.assertNotContains(self.client.get(reverse("partner-portal:dashboard")), "Fingerprint Assessment Centre")

        # Re-enabling reuses the existing AssessmentCentre without duplicating
        self.client.force_login(self.admin)
        enable_resp = self.client.post(
            reverse("partners:fingerprint-access", args=[self.partner.pk]),
            {"enabled": "true"},
        )
        self.assertEqual(enable_resp.status_code, 302)
        self.assertEqual(AssessmentCentre.objects.filter(partner=self.partner).count(), 1)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("assessments:dashboard")).status_code, 200)

    def test_rejected_document_during_submitted_shows_action_banner_and_allows_targeted_reupload(self):
        self.complete()
        cheque = self.partner.onboarding_documents.get(document_type="CANCELLED_CHEQUE")
        id_proof = self.partner.onboarding_documents.get(document_type="ID_ADDRESS_PROOF")

        # Admin verifies one doc and rejects the other without submitting a separate "Request changes" decision
        onboarding.review_document(self.admin, cheque.pk, "verify")
        onboarding.review_document(
            self.admin,
            id_proof.pk,
            "reject",
            "Please upload the proper scan of this document. Its showing Blurry.",
        )
        self.partner.refresh_from_db()
        self.assertEqual(self.partner.status, "SUBMITTED")

        prog = onboarding.progress(self.partner)
        self.assertTrue(prog["has_rejected_documents"])
        self.assertEqual(prog["rejected_count"], 1)
        self.assertEqual(prog["rejected_documents"][0]["code"], "ID_ADDRESS_PROOF")

        # Partner portal dashboard & onboarding both surface the rejection clearly with replacement controls
        self.client.force_login(self.user)
        dash_resp = self.client.get(reverse("partner-portal:dashboard"))
        self.assertEqual(dash_resp.status_code, 200)
        self.assertContains(dash_resp, "Action required: 1 KYC document rejected")
        self.assertContains(dash_resp, "Please upload the proper scan of this document. Its showing Blurry.")
        self.assertContains(dash_resp, "Re-upload rejected document")

        onb_resp = self.client.get(reverse("partner-portal:onboarding"))
        self.assertEqual(onb_resp.status_code, 200)
        self.assertContains(onb_resp, "Action required: 1 document rejected by reviewer")
        self.assertContains(onb_resp, "Please upload the proper scan of this document. Its showing Blurry.")
        self.assertContains(onb_resp, "Upload replacement")
        self.assertContains(onb_resp, 'id="doc-card-ID_ADDRESS_PROOF"')

        # Profile and non-rejected/verified documents remain strictly locked while SUBMITTED
        with self.assertRaises(ValidationError):
            onboarding.save_draft(self.user, {"city": "Mumbai"})
        with self.assertRaises(ValidationError):
            onboarding.upload_document(self.user, "CANCELLED_CHEQUE", self.file(name="tamper.pdf"))

        # Replacing the specifically REJECTED document works directly via web upload endpoint
        upload_resp = self.client.post(
            reverse("partner-portal:onboarding-upload"),
            {
                "document_type": "ID_ADDRESS_PROOF",
                "file": self.file(name="clear_id_scan.pdf"),
            },
        )
        self.assertEqual(upload_resp.status_code, 302)

        id_proof.refresh_from_db()
        cheque.refresh_from_db()
        self.assertEqual(id_proof.status, "SUBMITTED")
        self.assertEqual(id_proof.rejection_reason, "")
        self.assertEqual(id_proof.original_name, "clear_id_scan.pdf")
        self.assertEqual(cheque.status, "VERIFIED")
        self.assertTrue(self.partner.onboarding_history.filter(action="DOCUMENT_REPLACED").exists())

        prog_after = onboarding.progress(self.partner)
        self.assertFalse(prog_after["has_rejected_documents"])
        self.assertEqual(prog_after["percent"], 100)

        # Admin verifies the newly uploaded replacement (and remaining tax doc) and approves
        tax_doc = self.partner.onboarding_documents.get(document_type="TAX_DOCUMENT")
        onboarding.review_document(self.admin, tax_doc.pk, "verify")
        onboarding.review_document(self.admin, id_proof.pk, "verify")
        approved = onboarding.review_onboarding(self.admin, self.partner.pk, "approve")
        self.assertEqual(approved.status, "ACTIVE")
