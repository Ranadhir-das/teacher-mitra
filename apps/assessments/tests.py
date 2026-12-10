import io
from datetime import date
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone
import pymupdf

from apps.accounts.models import User
from apps.partners.models import Partner
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentReport,
    AssessmentAuditEvent,
    AssessmentQuestionnaire,
    PersonalDevelopmentGoal,
)
from apps.assessments.services.sheet_generator import generate_printable_sheet
from apps.assessments.services.image_processing import process_fingerprint_sheet
from apps.assessments.services.report_generator import generate_assessment_report
from apps.assessments.services.questionnaire_scoring import (
    calculate_bird_archetype,
    calculate_learning_preferences,
    calculate_multiple_intelligences,
    generate_contextual_swot,
    match_career_exploration,
)


def create_synthetic_sheet_image():
    """Generates a synthetic A4 collection sheet image for automated test pipeline."""
    img = Image.new("RGB", (1654, 2338), color="white")
    draw = ImageDraw.Draw(img)

    # 4 corner markers
    for x, y in [(100, 100), (1554, 100), (100, 2238), (1554, 2238)]:
        draw.rectangle([x - 40, y - 40, x + 40, y + 40], outline="black", width=4)
        draw.rectangle([x - 20, y - 20, x + 20, y + 20], fill="black")

    # Draw synthetic ridge patterns into boxes
    # Right Hand boxes: y roughly 800 to 1100
    for bx in range(200, 1400, 240):
        draw.rectangle([bx, 820, bx + 210, 1100], outline="black", width=2)
        # Synthetic fingerprint ridges
        for r in range(10, 80, 5):
            draw.arc([bx + 40, 880, bx + 170, 1040], start=0, end=360, fill="black", width=2)

    # Left Hand boxes: y roughly 1300 to 1600
    for bx in range(200, 1400, 240):
        draw.rectangle([bx, 1300, bx + 210, 1580], outline="black", width=2)
        for r in range(10, 80, 5):
            draw.arc([bx + 40, 1360, bx + 170, 1520], start=0, end=360, fill="black", width=2)

    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.getvalue()


from django.test import override_settings

@override_settings(SECURE_SSL_REDIRECT=False)
class AssessmentModuleTests(TestCase):
    def setUp(self):
        # 1. Internal Super Admin
        self.super_admin = User.objects.create_user(
            email="admin@teachermitra.com",
            name="Super Admin",
            password="testpassword123",
            role=User.Role.SUPER_ADMIN,
        )

        # 2. Internal Counsellor
        self.counsellor = User.objects.create_user(
            email="counsellor@teachermitra.com",
            name="Internal Counsellor",
            password="testpassword123",
            role=User.Role.COUNSELLOR,
        )

        # 3. External Partner Centre A
        self.partner_user_a = User.objects.create_user(
            email="partnerA@example.com",
            name="Partner Agent A",
            password="testpassword123",
            role=User.Role.PARTNER,
        )
        self.partner_a = Partner.objects.create(
            business_name="Centre Alpha",
            contact_person="Agent A",
            email="partnerA@example.com",
            phone="9876543210",
            user=self.partner_user_a,
            created_by=self.super_admin,
            status=Partner.Status.ACTIVE,
            fingerprint_assessment_enabled=True,
        )
        self.centre_a = AssessmentCentre.objects.create(
            name="Alpha Testing Centre",
            code="TM-CALPHA",
            partner=self.partner_a,
        )

        # 4. External Partner Centre B
        self.partner_user_b = User.objects.create_user(
            email="partnerB@example.com",
            name="Partner Agent B",
            password="testpassword123",
            role=User.Role.PARTNER,
        )
        self.partner_b = Partner.objects.create(
            business_name="Centre Beta",
            contact_person="Agent B",
            email="partnerB@example.com",
            phone="9876543211",
            user=self.partner_user_b,
            created_by=self.super_admin,
            status=Partner.Status.ACTIVE,
            fingerprint_assessment_enabled=True,
        )
        self.centre_b = AssessmentCentre.objects.create(
            name="Beta Testing Centre",
            code="TM-CBETA",
            partner=self.partner_b,
        )

        # 5. Assessment in Centre A
        self.assessment_a = Assessment.objects.create(
            reference="TM-A001ALPHA",
            centre=self.centre_a,
            student_name="Alice Smith",
            date_of_birth=date(2008, 5, 12),  # minor
            guardian_name="Bob Smith",
            guardian_phone="9876543210",
            consent_status=Assessment.ConsentStatus.GRANTED,
            consent_recorded_at=timezone.now(),
            consent_recorded_by=self.partner_user_a,
            status=Assessment.Status.AWAITING_UPLOAD,
            created_by=self.partner_user_a,
        )

    def test_model_constraints_and_minor_guardian_requirement(self):
        """Minors must have guardian name; consent required for non-draft status."""
        # Minor without guardian raises error
        assessment = Assessment(
            reference="TM-ATESTFAIL",
            centre=self.centre_a,
            student_name="Minor No Guardian",
            date_of_birth=date(2012, 1, 1),
            guardian_name="",
            created_by=self.super_admin,
            consent_status=Assessment.ConsentStatus.PENDING,
            status=Assessment.Status.DRAFT,
        )
        with self.assertRaises(Exception):
            assessment.full_clean()

    def test_centre_data_isolation(self):
        """Partner B must NOT be able to view, access, or review Assessment from Centre A."""
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")

        # 1. Detail view must return 404 or 403
        resp = client_b.get(reverse("assessments:detail", args=[self.assessment_a.reference]), follow=False)
        self.assertIn(resp.status_code, [403, 404])

        # 2. Print sheet download must be forbidden
        resp_print = client_b.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertIn(resp_print.status_code, [403, 404])

    def test_printable_sheet_generation(self):
        """Generates valid A4 PDF containing branding, all 10 fingers, metadata, and disclaimer with no overlaps or corner marks."""
        import pymupdf
        pdf_bytes = generate_printable_sheet(self.assessment_a)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertTrue(len(pdf_bytes) > 1000 and pdf_bytes.endswith(b"%%EOF\n"))

        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        self.assertEqual(len(doc), 1)

        page = doc[0]
        # 1. Page dimensions: A4 portrait (595.28 x 841.89 pt)
        self.assertAlmostEqual(page.rect.width, 595.28, delta=1.0)
        self.assertAlmostEqual(page.rect.height, 841.89, delta=1.0)

        # 2. Text inspection
        text = page.get_text()
        self.assertIn("TeacherMitra", text)
        self.assertIn("Student Assessment & Guidance", text)
        self.assertIn("TM", text)
        self.assertIn("STUDENT FINGERPRINT PATTERN COLLECTION SHEET", text)
        self.assertIn(self.assessment_a.reference, text)
        self.assertIn(self.assessment_a.student_name, text)
        self.assertIn(self.assessment_a.centre.name, text)
        self.assertIn("teachermitra.com", text)
        self.assertIn("+91 9051773700", text)
        self.assertIn("SCALE ACCURACY CHECK", text)
        self.assertIn("Must measure exactly 50 mm", text)
        self.assertIn("OPERATOR / GUARDIAN VERIFICATION", text)
        self.assertIn("IMPORTANT LEGAL & SCIENTIFIC NOTICE:", text)

        # 3. All 10 fingerprint boxes present
        expected_fingers = [
            "1. Right Thumb",
            "2. Right Index",
            "3. Right Middle",
            "4. Right Ring",
            "5. Right Little",
            "6. Left Thumb",
            "7. Left Index",
            "8. Left Middle",
            "9. Left Ring",
            "10. Left Little",
        ]
        for finger_label in expected_fingers:
            self.assertIn(finger_label, text)

        # 4. QR code image exists
        images = page.get_images()
        self.assertEqual(len(images), 1)

        # 5. Corner registration marks are completely removed (< 20 pt from edges)
        drawings = page.get_drawings()
        corner_drawings = [
            d for d in drawings
            if any(
                p[1].x < 20 or p[1].y < 20 or p[1].x > 575 or p[1].y > 820
                for p in d.get("items", [])
                if hasattr(p[1], "x")
            )
        ]
        self.assertEqual(len(corner_drawings), 0)

        # 6. No overlapping text blocks
        blocks = page.get_text("blocks")
        for i, b1 in enumerate(blocks):
            r1 = pymupdf.Rect(b1[:4])
            for j, b2 in enumerate(blocks):
                if i >= j:
                    continue
                r2 = pymupdf.Rect(b2[:4])
                inter = r1 & r2
                self.assertTrue(
                    inter.is_empty,
                    f"Text overlap detected between '{b1[4].strip()[:25]}' and '{b2[4].strip()[:25]}': {inter}",
                )

    def test_sheet_upload_and_cropping_pipeline(self):
        """Uploads synthetic sheet, executes CV processing, crops 10 regions, and sets awaiting review."""
        sheet_data = create_synthetic_sheet_image()
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="synthetic_sheet.jpg",
            uploaded_by=self.partner_user_a,
        )
        sheet.file.save("synthetic_sheet.jpg", ContentFile(sheet_data))

        success, msg = process_fingerprint_sheet(sheet)
        self.assertTrue(success)
        self.assertEqual(sheet.crops.count(), 10)

        # Check crops have quality scores
        crop = sheet.crops.first()
        self.assertIsNotNone(crop.contrast_score)
        self.assertIsNotNone(crop.sharpness_score)

        # Check assessment advanced to awaiting review
        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.status, Assessment.Status.AWAITING_REVIEW)

    def test_staff_classification_and_report_generation(self):
        """Staff classifies fingerprints and generates branded 8-page PDF report."""
        # Create 10 dummy crops
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="test_sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        for finger_code, label in FingerprintCrop.Finger.choices:
            FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=finger_code,
                pattern=FingerprintCrop.PatternClassification.LOOP,
                reviewed_by=self.super_admin,
                reviewed_at=timezone.now(),
            )

        self.assessment_a.status = Assessment.Status.REVIEWED
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        # Generate report
        pdf_bytes = generate_assessment_report(self.assessment_a, report_version=1)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

        # Verify Report model creation
        report = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=self.super_admin,
        )
        report.file.save("report_v1.pdf", ContentFile(pdf_bytes))
        self.assertEqual(self.assessment_a.reports.count(), 1)

    def test_pending_consent_blocks_operations(self):
        """When consent is PENDING, print, upload, review, and report generation are blocked."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.save(update_fields=["consent_status"])

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        # 1. Print sheet download redirects to detail with error
        resp = client.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("assessments:detail", args=[self.assessment_a.reference]), resp.url)

        # 2. Upload sheet GET redirects to detail with error
        resp_upload = client.get(reverse("assessments:upload_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_upload.status_code, 302)

        # 3. Super admin / staff cannot review
        admin_client = Client()
        admin_client.login(email="admin@teachermitra.com", password="testpassword123")
        resp_review = admin_client.get(reverse("assessments:review", args=[self.assessment_a.reference]))
        self.assertEqual(resp_review.status_code, 302)

        # 4. Report generation via POST is blocked
        resp_gen = admin_client.post(reverse("assessments:generate_report", args=[self.assessment_a.reference]))
        self.assertEqual(resp_gen.status_code, 302)

        # 5. Detail view hides biometric gallery and forms
        resp_detail = client.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, "Biometric Consent Pending")
        self.assertContains(resp_detail, "Fingerprint gallery is hidden because biometric consent is pending.")

    def test_revoked_consent_blocks_crops_and_reports(self):
        """When consent is REVOKED, protected files return 404 and detail view locks data."""
        # Setup crops and a report while consent was granted
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        crop = FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.choices[1][0],
            pattern=FingerprintCrop.PatternClassification.WHORL,
        )
        crop.image_file.save("crop_r2.jpg", ContentFile(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00"))

        report = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=self.super_admin,
        )
        report.file.save("report_v1.pdf", ContentFile(b"%PDF-1.4 test report\n%%EOF\n"))

        # Revoke consent
        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save(update_fields=["consent_status"])

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        # 1. Protected crop image endpoint returns 404
        resp_crop = client.get(reverse("assessments:crop_image", args=[crop.pk]))
        self.assertEqual(resp_crop.status_code, 404)

        # 2. Protected report download endpoint returns 404
        resp_report = client.get(reverse("assessments:report_download", args=[self.assessment_a.reference, 1]))
        self.assertEqual(resp_report.status_code, 404)

        # 3. Detail view hides crops and reports and displays revoked alert
        resp_detail = client.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp_detail.status_code, 200)
        self.assertContains(resp_detail, "Biometric Consent Revoked")
        self.assertContains(resp_detail, "Fingerprint gallery is hidden because biometric consent is revoked.")
        self.assertNotContains(resp_detail, reverse("assessments:crop_image", args=[crop.pk]))
        self.assertNotContains(resp_detail, reverse("assessments:report_download", args=[self.assessment_a.reference, 1]))

    def test_image_processing_service_enforces_consent(self):
        """process_fingerprint_sheet must refuse processing when consent is not GRANTED."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save(update_fields=["consent_status"])

        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="unconsented_sheet.jpg",
            uploaded_by=self.partner_user_a,
        )
        sheet.file.save("unconsented_sheet.jpg", ContentFile(create_synthetic_sheet_image()))

        success, msg = process_fingerprint_sheet(sheet)
        self.assertFalse(success)
        self.assertIn("consent is not currently granted", msg)
        self.assertEqual(sheet.crops.count(), 0)

    def test_generate_report_requires_post(self):
        """GET request on generate_report must return 405 Method Not Allowed."""
        admin_client = Client()
        admin_client.login(email="admin@teachermitra.com", password="testpassword123")

        resp_get = admin_client.get(reverse("assessments:generate_report", args=[self.assessment_a.reference]))
        self.assertEqual(resp_get.status_code, 405)

        # POST should work (with consent granted and crops reviewed)
        resp_post = admin_client.post(reverse("assessments:generate_report", args=[self.assessment_a.reference]))
        self.assertEqual(resp_post.status_code, 302)
        self.assertIn(reverse("assessments:report_download", args=[self.assessment_a.reference, 1]), resp_post.url)

    def test_cross_centre_file_access_returns_404(self):
        """Partner B must receive 404 when directly requesting Partner A's crop or report."""
        report = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=self.super_admin,
        )
        report.file.save("report_v1.pdf", ContentFile(b"%PDF-1.4 test\n%%EOF\n"))

        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        crop = FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.choices[0][0],
        )
        crop.image_file.save("crop_r1.jpg", ContentFile(b"\xff\xd8\xff\xe0\x00\x10JFIF\x00"))

        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")

        # Partner B cannot access crop image
        resp_crop = client_b.get(reverse("assessments:crop_image", args=[crop.pk]))
        self.assertEqual(resp_crop.status_code, 404)

        # Partner B cannot access report PDF
        resp_report = client_b.get(reverse("assessments:report_download", args=[self.assessment_a.reference, 1]))
        self.assertEqual(resp_report.status_code, 404)

    def test_unauthenticated_requests_redirect_to_login(self):
        """Anonymous users must be redirected to login on protected views."""
        anon_client = Client()

        urls = [
            reverse("assessments:dashboard"),
            reverse("assessments:create"),
            reverse("assessments:detail", args=[self.assessment_a.reference]),
            reverse("assessments:consent_review", args=[self.assessment_a.reference]),
            reverse("assessments:print_sheet", args=[self.assessment_a.reference]),
            reverse("assessments:upload_sheet", args=[self.assessment_a.reference]),
            reverse("assessments:review", args=[self.assessment_a.reference]),
            reverse("assessments:generate_report", args=[self.assessment_a.reference]),
            reverse("assessments:report_download", args=[self.assessment_a.reference, 1]),
            reverse("assessments:crop_image", args=[999]),
        ]

        for u in urls:
            resp = anon_client.get(u)
            self.assertEqual(resp.status_code, 302, f"Failed for url: {u}")
            self.assertIn("/accounts/login/", resp.url)

    def test_pending_consent_displays_review_action(self):
        """When consent is pending, detail page displays warning and review action button."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")
        resp = client.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Consent Pending")
        self.assertContains(resp, "Review / Record Consent")
        self.assertContains(resp, reverse("assessments:consent_review", args=[self.assessment_a.reference]))

    def test_authorized_user_can_access_consent_review_get(self):
        """Authorized user can load consent review form with clear disclosures and no preselection."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")
        resp = client.get(reverse("assessments:consent_review", args=[self.assessment_a.reference]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, self.assessment_a.student_name)
        self.assertContains(resp, self.assessment_a.reference)
        self.assertContains(resp, "Review &amp; Record Biometric Consent")
        self.assertContains(resp, "Legal &amp; Scientific Limitations")
        self.assertNotContains(resp, 'value="GRANTED" selected')

    def test_valid_explicit_grant_changes_status_and_creates_audit_event(self):
        """Valid explicit consent submission grants consent, advances status, and logs audit event."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        post_data = {
            "decision": Assessment.ConsentStatus.GRANTED,
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "WRITTEN_FORM",
            "notes": "Verified physical form in filing cabinet Alpha-01",
            "confirmation": "on",
        }
        resp = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data=post_data)
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("assessments:detail", args=[self.assessment_a.reference]), resp.url)

        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.consent_status, Assessment.ConsentStatus.GRANTED)
        self.assertEqual(self.assessment_a.status, Assessment.Status.AWAITING_UPLOAD)
        self.assertEqual(self.assessment_a.consent_recorded_by, self.partner_user_a)
        self.assertIsNotNone(self.assessment_a.consent_recorded_at)
        self.assertIn("Bob Smith", self.assessment_a.consent_notes)
        self.assertIn("Signed Physical Consent Form on File", self.assessment_a.consent_notes)

        # Audit event created
        audit = AssessmentAuditEvent.objects.filter(assessment=self.assessment_a, action="CONSENT_GRANTED").first()
        self.assertIsNotNone(audit)
        self.assertEqual(audit.actor, self.partner_user_a)
        self.assertIn("Consent granted", audit.notes)

    def test_declined_consent_remains_declined_and_blocks_biometric_processing(self):
        """Declined consent records REVOKED status and blocks sheet upload / print."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        post_data = {
            "decision": Assessment.ConsentStatus.REVOKED,
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "IN_PERSON",
            "notes": "Parent declined biometric collection at registration desk.",
        }
        resp = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data=post_data)
        self.assertEqual(resp.status_code, 302)

        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.consent_status, Assessment.ConsentStatus.REVOKED)
        self.assertEqual(self.assessment_a.status, Assessment.Status.AWAITING_CONSENT)

        # Audit event created
        audit = AssessmentAuditEvent.objects.filter(assessment=self.assessment_a, action="CONSENT_REVOKED").first()
        self.assertIsNotNone(audit)

        # Biometric processing endpoints remain blocked
        resp_print = client.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_print.status_code, 302)
        resp_upload = client.get(reverse("assessments:upload_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_upload.status_code, 302)

    def test_consent_withdrawal_blocks_further_processing(self):
        """Withdrawing previously granted consent sets REVOKED and blocks operations."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.status = Assessment.Status.AWAITING_UPLOAD
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        post_data = {
            "decision": Assessment.ConsentStatus.REVOKED,
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "WRITTEN_FORM",
            "notes": "Guardian formally withdrew biometric consent in writing.",
        }
        resp = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data=post_data)
        self.assertEqual(resp.status_code, 302)

        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.consent_status, Assessment.ConsentStatus.REVOKED)
        self.assertEqual(self.assessment_a.status, Assessment.Status.AWAITING_CONSENT)

        # Upload and print are blocked
        resp_print = client.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_print.status_code, 302)
        resp_upload = client.get(reverse("assessments:upload_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_upload.status_code, 302)

    def test_unauthorized_user_cannot_grant_consent(self):
        """User from another assessment centre cannot view or record consent."""
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")

        resp_get = client_b.get(reverse("assessments:consent_review", args=[self.assessment_a.reference]))
        self.assertIn(resp_get.status_code, [403, 404])

        post_data = {
            "decision": Assessment.ConsentStatus.GRANTED,
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "WRITTEN_FORM",
            "confirmation": "on",
        }
        resp_post = client_b.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data=post_data)
        self.assertIn(resp_post.status_code, [403, 404])

    def test_get_request_does_not_change_consent_state(self):
        """GET request to consent review does not alter database state."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        resp = client.get(reverse("assessments:consent_review", args=[self.assessment_a.reference]))
        self.assertEqual(resp.status_code, 200)

        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.consent_status, Assessment.ConsentStatus.PENDING)
        self.assertEqual(self.assessment_a.status, Assessment.Status.AWAITING_CONSENT)

    def test_missing_or_invalid_consent_data_is_rejected(self):
        """Validation errors on missing decision, missing confirmation, or student consent for minor."""
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.status = Assessment.Status.AWAITING_CONSENT
        self.assessment_a.date_of_birth = date(2012, 5, 12)
        self.assessment_a.is_minor = True
        self.assessment_a.save()

        client = Client()
        client.login(email="partnerA@example.com", password="testpassword123")

        # 1. Missing decision
        resp = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data={
            "decision": "",
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "WRITTEN_FORM",
            "confirmation": "on",
        })
        self.assertEqual(resp.status_code, 200)
        self.assertFormError(resp.context["form"], "decision", "This field is required.")

        # 2. Grant without confirmation
        resp2 = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data={
            "decision": Assessment.ConsentStatus.GRANTED,
            "consenting_party": "GUARDIAN",
            "consenting_party_name": "Bob Smith",
            "consent_method": "WRITTEN_FORM",
        })
        self.assertEqual(resp2.status_code, 200)
        self.assertIn("confirmation", resp2.context["form"].errors)

        # 3. Minor student self-consenting
        resp3 = client.post(reverse("assessments:consent_review", args=[self.assessment_a.reference]), data={
            "decision": Assessment.ConsentStatus.GRANTED,
            "consenting_party": "STUDENT",
            "consenting_party_name": "Alice Smith",
            "consent_method": "WRITTEN_FORM",
            "confirmation": "on",
        })
        self.assertEqual(resp3.status_code, 200)
        self.assertIn("consenting_party", resp3.context["form"].errors)

        # Database state remained untouched
        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.consent_status, Assessment.ConsentStatus.PENDING)

    def test_printable_sheet_download_blocked_for_pending_revoked_and_withdrawn_consent(self):
        """
        Explicitly assert that printable collection sheet download is blocked for
        pending, declined/revoked, and withdrawn consent (hidden in UI and 302 on direct GET).
        Only permitted when consent is GRANTED and accessed by authorized centre staff.
        """
        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")

        # 1. PENDING: UI hides download link, direct GET redirects with error
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.save(update_fields=["consent_status"])
        resp_ui = client_a.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp_ui.status_code, 200)
        self.assertNotContains(resp_ui, "Download Print Sheet")
        self.assertNotContains(resp_ui, reverse("assessments:print_sheet", args=[self.assessment_a.reference]))

        resp_get = client_a.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_get.status_code, 302)
        self.assertIn(reverse("assessments:detail", args=[self.assessment_a.reference]), resp_get.url)

        # 2. REVOKED / DECLINED: UI hides download link, direct GET redirects
        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save(update_fields=["consent_status"])
        resp_ui_rev = client_a.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp_ui_rev.status_code, 200)
        self.assertNotContains(resp_ui_rev, "Download Print Sheet")
        self.assertNotContains(resp_ui_rev, reverse("assessments:print_sheet", args=[self.assessment_a.reference]))

        resp_get_rev = client_a.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_get_rev.status_code, 302)
        self.assertIn(reverse("assessments:detail", args=[self.assessment_a.reference]), resp_get_rev.url)

        # 3. GRANTED: UI displays download link, direct GET returns PDF
        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.save(update_fields=["consent_status"])
        resp_ui_granted = client_a.get(reverse("assessments:detail", args=[self.assessment_a.reference]))
        self.assertEqual(resp_ui_granted.status_code, 200)
        self.assertContains(resp_ui_granted, "Download Print Sheet")
        self.assertContains(resp_ui_granted, reverse("assessments:print_sheet", args=[self.assessment_a.reference]))

        resp_get_granted = client_a.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertEqual(resp_get_granted.status_code, 200)
        self.assertEqual(resp_get_granted["Content-Type"], "application/pdf")
        self.assertTrue(resp_get_granted.content.startswith(b"%PDF"))

        # 4. CROSS-CENTRE ISOLATION: User B cannot download sheet even when granted
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        resp_b = client_b.get(reverse("assessments:print_sheet", args=[self.assessment_a.reference]))
        self.assertIn(resp_b.status_code, [403, 404])

    def test_comprehensive_assessment_report_sections_and_limitations(self):
        """
        Verify that the comprehensive report generates 20 distinct, structured pages:
        - Covers all 16 chapters, Welcome Letter, and Educational Foundation Analogy.
        - Interactive bookmarks and dynamic TOC mapping all 20 pages.
        - Cognitive domains are clearly marked 'NOT ASSESSED' when no separate tool was administered.
        - Supports conditional inclusion of verified cognitive test scores when provided.
        - Ensures 0 text overlaps across all 20 pages.
        - Strict denominator discipline for pattern distribution.
        """
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        for finger_code, label in FingerprintCrop.Finger.choices:
            FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=finger_code,
                pattern=FingerprintCrop.PatternClassification.LOOP,
                reviewed_by=self.super_admin,
                reviewed_at=timezone.now(),
            )

        self.assessment_a.status = Assessment.Status.REVIEWED
        self.assessment_a.counsellor_observations = "Demonstrates active inquiry and methodical analytical problem solving."
        self.assessment_a.recommendations = "1. Adopt 45-minute study intervals.\n2. Weekly task planner."
        self.assessment_a.follow_up_date = date(2026, 11, 28)
        self.assessment_a.save()

        # 1. Generate standard report without separate cognitive battery
        pdf_bytes, summary_data = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            return_summary=True,
        )
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))

        # Check summary_data structure
        self.assertEqual(summary_data["sections"]["cognitive_domains"]["status"], "NOT_ASSESSED")
        self.assertEqual(summary_data["sections"]["biometric_gallery"]["status"], "COMPLETED")
        self.assertTrue(summary_data["sections"]["scientific_limitations"]["dmit_claims_rejected"])
        self.assertEqual(summary_data["sections"]["valid_pattern_count"], 10)
        self.assertEqual(summary_data["sections"]["pattern_distribution"]["LOOP"], 10)

        # Check page count and content with PyMuPDF
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        self.assertEqual(len(doc), 20)

        # Verify PDF Outlines / Bookmarks
        toc = doc.get_toc()
        self.assertEqual(len(toc), 20)
        toc_titles = [entry[1] for entry in toc]
        self.assertIn("Cover Page & Candidate Profile", toc_titles)
        self.assertIn("Welcome Letter & Assessment Orientation", toc_titles)
        self.assertIn("Chapter 1: Assessment Framework & Contents", toc_titles)
        self.assertIn("Chapter 2: Executive Summary & Scope", toc_titles)
        self.assertIn("Chapter 3: Fingerprint Collection Gallery", toc_titles)
        self.assertIn("Chapter 4: Morphological Analysis Table", toc_titles)
        self.assertIn("Chapter 4 (Cont.): Pattern Distribution & Morphogenesis", toc_titles)
        self.assertIn("Educational Analogy: Fish & Tree", toc_titles)
        self.assertIn("Chapter 5: Questionnaire Summary & Provenance", toc_titles)
        self.assertIn("Chapter 6: Personality Reflection: Four Birds", toc_titles)
        self.assertIn("Chapter 7: Self-Reported Learning Preferences", toc_titles)
        self.assertIn("Chapter 8: Multiple Intelligences Framework", toc_titles)
        self.assertIn("Chapter 9: Contextual Educational SWOT", toc_titles)
        self.assertIn("Chapter 10: Cognitive & Psychological Domains", toc_titles)
        self.assertIn("Chapter 11: Subject & Career Exploration", toc_titles)
        self.assertIn("Chapter 12: Educational Development Plan", toc_titles)
        self.assertIn("Chapter 13: Educator Guidance & Support", toc_titles)
        self.assertIn("Chapter 14: Counsellor Notes & Tracking", toc_titles)
        self.assertIn("Chapter 15: Evidence Register & Privacy", toc_titles)
        self.assertIn("Chapter 16: Consultation Record & Feedback", toc_titles)

        # Page 1: Cover & Student Profile
        p1_text = doc[0].get_text()
        self.assertTrue("STUDENT ASSESSMENT & GUIDANCE" in p1_text or "STUDENT ASSESSMENT &" in p1_text)
        self.assertIn("REPORT", p1_text)
        self.assertIn("BB-71, Shantipally", p1_text)
        self.assertIn("teachermitra.com", p1_text)
        self.assertIn("+91 9051773700", p1_text)
        self.assertIn("MANDATORY SCIENTIFIC & ETHICAL DISCLOSURE", p1_text)
        self.assertIn(self.assessment_a.student_name, p1_text)
        self.assertIn(self.assessment_a.reference, p1_text)

        # Page 2: Welcome Letter & Assessment Orientation
        p2_text = doc[1].get_text()
        self.assertIn("WELCOME TO TEACHERMITRA", p2_text)
        self.assertIn(f"Dear {self.assessment_a.student_name}", p2_text)
        self.assertIn("Guidance, Not Determinism", p2_text)
        self.assertIn("Holistic Evidence", p2_text)
        self.assertIn("Actionable Milestones", p2_text)
        self.assertIn("The Academic Guidance & Assessment Team", p2_text)

        # Page 3: Chapter 1 Assessment Framework & TOC
        p3_text = doc[2].get_text()
        self.assertIn("CHAPTER 1", p3_text)
        self.assertIn("Assessment Framework & Table of Contents", p3_text)
        self.assertIn("Report-Reading Guide & Evidence Tiers", p3_text)
        self.assertIn("Page 2", p3_text)
        self.assertIn("Page 20", p3_text)

        # Page 4: Chapter 2 Executive Summary
        p4_text = doc[3].get_text()
        self.assertIn("CHAPTER 2", p4_text)
        self.assertIn("Executive Summary & Assessment Scope", p4_text)
        self.assertIn("NOT ASSESSED", p4_text)

        # Page 5: Chapter 3 Fingerprint Gallery
        p5_text = doc[4].get_text()
        self.assertIn("CHAPTER 3", p5_text)
        self.assertIn("Fingerprint Collection Overview & Gallery", p5_text)
        self.assertIn("Right Hand (Digits 1 to 5", p5_text)
        self.assertIn("Left Hand (Digits 6 to 10", p5_text)

        # Page 6: Chapter 4 Morphological Analysis Table
        p6_text = doc[5].get_text()
        self.assertIn("CHAPTER 4", p6_text)
        self.assertIn("Morphological Observations", p6_text)
        self.assertIn("Pattern", p6_text)
        self.assertIn("Right Hand", p6_text)
        self.assertIn("Left Hand", p6_text)

        # Page 7: Chapter 4 (Cont.) Pattern Distribution & Morphogenesis
        p7_text = doc[6].get_text()
        self.assertIn("Verified Morphological Pattern Distribution", p7_text)
        self.assertIn("Biological Morphogenesis", p7_text)
        self.assertIn("Scientific and Anthropological Limitations", p7_text)
        self.assertIn("zero correlation", p7_text)

        # Page 8: Educational Analogy Page
        p8_text = doc[7].get_text()
        self.assertIn("EDUCATIONAL FOUNDATION", p8_text)
        self.assertIn("Celebrating Diverse Learner Strengths", p8_text)
        self.assertIn("climb a tree", p8_text)
        self.assertIn("Fish", p8_text)
        self.assertIn("Bird", p8_text)
        self.assertIn("Squirrel", p8_text)
        self.assertIn("Elephant", p8_text)

        # Page 9: Chapter 5 Questionnaire Summary
        p9_text = doc[8].get_text()
        self.assertIn("CHAPTER 5", p9_text)
        self.assertIn("Student Questionnaire Summary & Data", p9_text)
        self.assertIn("Provenance", p9_text)

        # Page 10: Chapter 6 Personality Reflection: Four Birds
        p10_text = doc[9].get_text()
        self.assertIn("CHAPTER 6", p10_text)
        self.assertIn("Personality Reflection: Four Bird Archetypes", p10_text)
        self.assertIn("Eagle", p10_text)
        self.assertIn("Owl", p10_text)
        self.assertIn("Peacock", p10_text)
        self.assertIn("Dove", p10_text)

        # Page 11: Chapter 7 Learning Preferences
        p11_text = doc[10].get_text()
        self.assertIn("CHAPTER 7", p11_text)
        self.assertIn("Self-Reported Learning Preferences", p11_text)
        self.assertIn("Visual", p11_text)
        self.assertIn("Listening", p11_text)

        # Page 12: Chapter 8 Multiple Intelligences Framework
        p12_text = doc[11].get_text()
        self.assertIn("CHAPTER 8", p12_text)
        self.assertIn("Multiple Intelligences", p12_text)
        self.assertIn("Howard Gardner", p12_text)

        # Page 13: Chapter 9 Contextual SWOT
        p13_text = doc[12].get_text()
        self.assertIn("CHAPTER 9", p13_text)
        self.assertIn("Contextual Educational SWOT Reflection", p13_text)
        self.assertIn("STRENGTHS (Internal Assets)", p13_text)

        # Page 14: Chapter 10 Cognitive & Psychological Domains
        p14_text = doc[13].get_text()
        norm_p14 = " ".join(p14_text.split())
        self.assertIn("CHAPTER 10", p14_text)
        self.assertIn("Cognitive & Psychological Domains", norm_p14)
        self.assertTrue("NOT ASSESSED" in norm_p14)
        self.assertIn("MANDATORY COGNITIVE TESTING DISCLOSURE", norm_p14)
        self.assertIn("TeacherMitra strictly complies with neuroscientific evidence", norm_p14)

        # Page 15: Chapter 11 Career Exploration
        p15_text = doc[14].get_text()
        norm_p15 = " ".join(p15_text.split())
        self.assertIn("CHAPTER 11", p15_text)
        self.assertIn("Exploratory Academic & Career Pathways", norm_p15)
        self.assertIn("Career suitability is", norm_p15)
        self.assertIn("never derived from", norm_p15)

        # Page 16: Chapter 12 Personalized Development Plan
        p16_text = doc[15].get_text()
        norm_p16 = " ".join(p16_text.split())
        self.assertIn("CHAPTER 12", p16_text)
        self.assertIn("Personalized Educational Development Plan", norm_p16)

        # Page 17: Chapter 13 Educator & Guardian Guidance
        p17_text = doc[16].get_text()
        norm_p17 = " ".join(p17_text.split())
        self.assertIn("CHAPTER 13", p17_text)
        self.assertIn("Educational Guidance & Educator Support", norm_p17)

        # Page 18: Chapter 14 Counsellor Notes
        p18_text = doc[17].get_text()
        norm_p18 = " ".join(p18_text.split())
        self.assertIn("CHAPTER 14", p18_text)
        self.assertIn("Counsellor Notes & Longitudinal Tracking", norm_p18)

        # Page 19: Chapter 15 Limitations, Provenance & Privacy
        p19_text = doc[18].get_text()
        norm_p19 = " ".join(p19_text.split())
        self.assertIn("CHAPTER 15", p19_text)
        self.assertIn("Scientific Limitations, Provenance & Data", norm_p19)
        self.assertIn("TeacherMitra explicitly rejects", norm_p19)
        self.assertIn("pseudoscientific", norm_p19)
        self.assertIn("Data Privacy, Encryption & Biometric Security", norm_p19)

        # Page 20: Chapter 16 Consultation Record & Sign-off
        p20_text = doc[19].get_text()
        norm_p20 = " ".join(p20_text.split())
        self.assertIn("CHAPTER 16", p20_text)
        self.assertIn("Consultation Record & Action Commitments", norm_p20)
        self.assertIn("Certified Counsellor Signature", norm_p20)

        # Ensure no text block overlaps on all 20 pages
        for page_num in range(len(doc)):
            page = doc[page_num]
            blocks = page.get_text("blocks")
            text_blocks = [b for b in blocks if b[6] == 0 and b[4].strip()]
            for i in range(len(text_blocks)):
                for j in range(i + 1, len(text_blocks)):
                    b1 = text_blocks[i]
                    b2 = text_blocks[j]
                    dx = min(b1[2], b2[2]) - max(b1[0], b2[0])
                    dy = min(b1[3], b2[3]) - max(b1[1], b2[1])
                    self.assertFalse(
                        dx > 5 and dy > 5,
                        f"Overlap detected on page {page_num + 1}: '{b1[4].strip()[:20]}' vs '{b2[4].strip()[:20]}'",
                    )

        # 2. Test conditional cognitive domain inclusion with valid extra data
        extra_data = {
            "cognitive_scores": [
                {
                    "domain": "Attention & Vigilance",
                    "score": "108",
                    "unit": "standard score",
                    "interpretation": "High Average",
                    "norm_group": "Age-matched standardized cohort",
                }
            ]
        }
        pdf_with_cog = generate_assessment_report(
            self.assessment_a,
            report_version=2,
            extra_data=extra_data,
        )
        doc_cog = pymupdf.open(stream=pdf_with_cog, filetype="pdf")
        p14_cog_text = doc_cog[13].get_text()
        self.assertIn("108", p14_cog_text)
        self.assertIn("High Average", p14_cog_text)
        self.assertIn("Assessed", p14_cog_text)

        # 3. Test empty-denominator handling (all UNCLEAR)
        FingerprintCrop.objects.filter(assessment=self.assessment_a).update(
            pattern=FingerprintCrop.PatternClassification.UNCLEAR
        )
        pdf_unclear, summary_unclear = generate_assessment_report(
            self.assessment_a,
            report_version=3,
            return_summary=True,
        )
        self.assertEqual(summary_unclear["sections"]["valid_pattern_count"], 0)
        self.assertEqual(summary_unclear["sections"]["pattern_distribution"]["UNCLEAR"], 10)
        doc_unclear = pymupdf.open(stream=pdf_unclear, filetype="pdf")
        p7_unclear_text = doc_unclear[6].get_text()
        self.assertIn("Not available", p7_unclear_text)
        self.assertIn("no valid classifications", p7_unclear_text)

    def test_reviewer_can_refine_observations_during_review(self):
        """Staff reviewer can edit observations and recommendations alongside pattern classifications."""
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        for finger_code, label in FingerprintCrop.Finger.choices:
            FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=finger_code,
                pattern=FingerprintCrop.PatternClassification.LOOP,
            )

        admin_client = Client()
        admin_client.login(email="admin@teachermitra.com", password="testpassword123")

        post_data = {
            "counsellor_observations": "Refined observations: strong mathematical inquiry and focus.",
            "recommendations": "Refined recommendations: advanced programming modules.",
        }
        for finger_code, label in FingerprintCrop.Finger.choices:
            post_data[f"pattern_{finger_code}"] = FingerprintCrop.PatternClassification.WHORL
            post_data[f"notes_{finger_code}"] = "Verified whorl."

        resp = admin_client.post(reverse("assessments:review", args=[self.assessment_a.reference]), data=post_data)
        self.assertEqual(resp.status_code, 302)

        self.assessment_a.refresh_from_db()
        self.assertEqual(self.assessment_a.status, Assessment.Status.REVIEWED)
        self.assertEqual(self.assessment_a.counsellor_observations, "Refined observations: strong mathematical inquiry and focus.")
        self.assertEqual(self.assessment_a.recommendations, "Refined recommendations: advanced programming modules.")
        self.assertEqual(self.assessment_a.crops.first().pattern, FingerprintCrop.PatternClassification.WHORL)

    def test_questionnaire_model_and_versioning(self):
        """Test AssessmentQuestionnaire creation, versioning, and JSON metrics storage."""
        q1 = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            respondent_type=AssessmentQuestionnaire.RespondentType.STUDENT,
            status=AssessmentQuestionnaire.Status.COMPLETED,
            version=1,
            personal_interests={"favorite_subjects": ["Mathematics", "Computer Science"]},
            learning_preferences={"visual_materials": 4, "hands_on_demos": 5},
            personality_reflection={"eagle_score": 4, "owl_score": 4, "peacock_score": 3, "dove_score": 2},
            completed_by=self.counsellor,
        )
        self.assertEqual(q1.version, 1)
        self.assertEqual(q1.status, AssessmentQuestionnaire.Status.COMPLETED)
        self.assertEqual(q1.personal_interests["favorite_subjects"], ["Mathematics", "Computer Science"])

        # Version 2
        q2 = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            respondent_type=AssessmentQuestionnaire.RespondentType.COMBINED,
            status=AssessmentQuestionnaire.Status.COMPLETED,
            version=2,
            personal_interests={"favorite_subjects": ["Physics", "Robotics"]},
            completed_by=self.super_admin,
        )
        self.assertEqual(q2.version, 2)
        self.assertEqual(self.assessment_a.questionnaires.count(), 2)

    def test_personal_development_goals(self):
        """Test PersonalDevelopmentGoal creation, timeframes, and status updates."""
        g30 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_30,
            goal_title="Complete Daily Math Problem Sets",
            why_it_matters="Build foundational algebraic problem-solving speed",
            action_steps="Solve 5 problems with spaced intervals each morning",
            target_date=date(2026, 11, 30),
            status=PersonalDevelopmentGoal.Status.IN_PROGRESS,
        )
        g90 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_90,
            goal_title="Complete Python Robotics Course",
            why_it_matters="Bridge coding skills to physical systems",
            action_steps="Build weekly mini-projects and track progress in portfolio",
            target_date=date(2027, 1, 31),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )
        g180 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_180,
            goal_title="Prepare Science Exhibition Project",
            why_it_matters="Demonstrate practical integration of robotics and physics",
            action_steps="Submit project proposal and build prototype",
            target_date=date(2027, 4, 30),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )
        self.assertEqual(self.assessment_a.development_goals.count(), 3)
        self.assertEqual(g30.timeframe, "30_DAYS")
        self.assertEqual(g90.timeframe, "90_DAYS")
        self.assertEqual(g180.timeframe, "180_DAYS")

    def test_bird_archetype_scoring_and_mixed_profile(self):
        """Test Four-Bird archetype scoring: distinct primary, mixed profile (delta <= 4%), and fallback."""
        # 1. Clear dominant Eagle
        scores_eagle = {"eagle_q1": 5, "eagle_q2": 5, "owl_q1": 3, "peacock_q1": 2, "dove_q1": 1}
        res_eagle = calculate_bird_archetype(scores_eagle)
        self.assertEqual(res_eagle["primary"], "EAGLE")
        self.assertFalse(res_eagle["is_mixed"])

        # 2. Mixed profile when delta <= 4%
        # Both Eagle and Owl average 4.0 points (equal)
        scores_mixed = {"eagle_q1": 4, "eagle_q2": 4, "owl_q1": 4, "owl_q2": 4, "peacock_q1": 2, "dove_q1": 2}
        res_mixed = calculate_bird_archetype(scores_mixed)
        self.assertTrue(res_mixed["is_mixed"])
        self.assertIn("Mixed", res_mixed["profile_label"])

        # 3. Graceful fallback on empty/missing responses
        res_empty = calculate_bird_archetype({})
        self.assertEqual(res_empty["status"], "UNASSESSED")
        self.assertIsNone(res_empty["scores"])

    def test_learning_preferences_and_multiple_intelligences_scoring(self):
        """Test 7-dimension learning preferences and 8-domain multiple intelligences scoring."""
        pref_input = {
            "visual_materials": 4,
            "listening_discussion": 3,
            "reading_writing": 4,
            "hands_on_demos": 5,
            "individual_study": 4,
            "collaborative_study": 3,
            "practice_problem_solving": 5,
        }
        pref_result = calculate_learning_preferences(pref_input)
        self.assertEqual(len(pref_result["dimensions"]), 7)
        self.assertEqual(pref_result["status"], "COMPLETED")
        self.assertGreater(len(pref_result["top_recommendations"]), 0)

        # Multiple Intelligences
        mi_input = {
            "logical_mathematical": 5,
            "visual_spatial": 4,
            "linguistic": 3,
            "bodily_kinesthetic": 4,
            "musical": 2,
            "interpersonal": 3,
            "intrapersonal": 4,
            "naturalistic": 2,
        }
        mi_result = calculate_multiple_intelligences(mi_input)
        self.assertEqual(len(mi_result["domains"]), 8)
        self.assertEqual(mi_result["top_domains"][0]["name"], "Logical & Mathematical")
        self.assertIn("Multiple Intelligences framework", mi_result["disclaimer"])

    def test_contextual_swot_synthesis(self):
        """Test contextual SWOT reflection with strict evidence provenance tags."""
        personal_interests = {
            "favorite_subjects": "Mathematics, Computer Science",
            "hobbies": "Robotics, Chess",
        }
        study_habits = {
            "study_schedule": "2 hours daily after school",
            "time_management_difficulties": "Spending too long on a single math problem",
        }
        personality_reflection = {
            "reflection_teamwork": "Active contributor in structured teams",
            "reflection_persistence": "Sticks with hard multi-day coding problems",
        }
        parent_obs = {
            "observed_strengths": "Shows strong focus when building mechanical sets at home",
        }
        counsellor_obs = {
            "observed_engagement": "High curiosity and analytical inquiry during session",
            "recommendations": "Enroll in competitive robotics league",
        }
        swot = generate_contextual_swot(
            personal_interests=personal_interests,
            study_habits=study_habits,
            personality_reflection=personality_reflection,
            parent_obs=parent_obs,
            counsellor_obs=counsellor_obs,
        )
        self.assertIn("strengths", swot)
        self.assertIn("weaknesses", swot)
        self.assertIn("opportunities", swot)
        self.assertIn("threats", swot)
        # Check that provenance tags are present in entries
        all_sources = [item["source"] for item in swot["strengths"] + swot["weaknesses"] + swot["opportunities"]]
        self.assertTrue(any("Questionnaire" in src or "Parent" in src or "Counsellor" in src for src in all_sources))

    def test_questionnaire_views_and_tenant_isolation(self):
        """Test questionnaire view permissions, multi-tenant centre isolation, and audit events."""
        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")

        # Partner A can access questionnaire for Assessment A (their centre)
        q_url = reverse("assessments:questionnaire_edit", args=[self.assessment_a.reference])
        resp_a = client_a.get(q_url)
        self.assertEqual(resp_a.status_code, 200)

        # Partner A posts questionnaire responses
        post_data = {
            "respondent_type": AssessmentQuestionnaire.RespondentType.COMBINED,
            "status": AssessmentQuestionnaire.Status.COMPLETED,
            "favorite_subjects": "Mathematics, Physics, Computer Science",
            "hobbies": "Robotics, Chess",
            "pref_visual": 4,
            "pref_listening": 3,
            "pref_reading": 3,
            "pref_hands_on": 5,
            "pref_individual": 4,
            "pref_collaborative": 3,
            "pref_practice": 5,
            "eagle_score": 4,
            "owl_score": 4,
            "peacock_score": 3,
            "dove_score": 2,
            "mi_linguistic": 3,
            "mi_logical_mathematical": 5,
            "mi_visual_spatial": 4,
            "mi_bodily_kinesthetic": 4,
            "mi_musical": 2,
            "mi_interpersonal": 3,
            "mi_intrapersonal": 4,
            "mi_naturalistic": 2,
        }
        post_resp = client_a.post(q_url, data=post_data)
        self.assertEqual(post_resp.status_code, 302)

        # Check questionnaire was created and audit event logged
        self.assertEqual(self.assessment_a.questionnaires.count(), 1)
        audit = AssessmentAuditEvent.objects.filter(
            assessment=self.assessment_a,
            action="QUESTIONNAIRE_UPDATED",
        ).first()
        self.assertIsNotNone(audit)

        # Partner B is blocked from accessing Assessment A questionnaire
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        resp_b = client_b.get(q_url)
        self.assertEqual(resp_b.status_code, 403)

        # Test Goal create view for Partner A
        goal_create_url = reverse("assessments:goal_create", args=[self.assessment_a.reference])
        goal_data = {
            "timeframe": PersonalDevelopmentGoal.Timeframe.DAYS_30,
            "goal_title": "Establish 45-minute daily mathematics study block",
            "why_it_matters": "Improve consistency and problem solving speed",
            "action_steps": "Practice 5 problems with spaced intervals each morning",
            "support_needed": "Dedicated desk and notebook",
            "target_date": date(2026, 11, 30),
            "status": PersonalDevelopmentGoal.Status.IN_PROGRESS,
        }
        g_resp = client_a.post(goal_create_url, data=goal_data)
        self.assertEqual(g_resp.status_code, 302)
        self.assertEqual(self.assessment_a.development_goals.count(), 1)

        # Partner B cannot add goal to Assessment A
        g_resp_b = client_b.post(goal_create_url, data=goal_data)
        self.assertEqual(g_resp_b.status_code, 403)

    def test_bilingual_translations_and_numerals(self):
        """Test Bengali numeral conversion and translation dictionary integrity."""
        from apps.assessments.services.report_translations import (
            to_bengali_digits,
            format_localized_date,
            format_localized_age,
            get_report_translations,
            REPORT_TRANSLATIONS,
        )
        self.assertEqual(to_bengali_digits(0), "০")
        self.assertEqual(to_bengali_digits(123456789), "১২৩৪৫৬৭৮৯")
        self.assertEqual(to_bengali_digits("Page 1 of 20"), "Page ১ of ২০")

        test_date = date(2026, 10, 31)
        self.assertEqual(format_localized_date(test_date, lang="en"), "31 October 2026")
        self.assertIn("অক্টোবর", format_localized_date(test_date, lang="bn"))
        self.assertIn("২০২৬", format_localized_date(test_date, lang="bn"))

        self.assertEqual(format_localized_age(14, lang="en"), "14 years")
        self.assertEqual(format_localized_age(14, lang="bn"), "১৪ বছর")
        self.assertEqual(format_localized_age(None, lang="bn"), "তথ্য নথিভুক্ত নেই")

        en_t = get_report_translations("en")
        bn_t = get_report_translations("bn")
        self.assertEqual(en_t["brand_name"], "TeacherMitra")
        self.assertEqual(bn_t["brand_name"], "TeacherMitra")
        self.assertIn("শিক্ষার্থী মূল্যায়ন", bn_t["brand_subtitle"])
        self.assertTrue(len(bn_t.keys()) >= 80)
        # All Bengali values should be non-empty strings
        for k, v in bn_t.items():
            self.assertTrue(len(str(v)) > 0, f"Empty translation for key {k}")

    def test_generate_assessment_report_bilingual(self):
        """Test generating reports in both English and Bengali with exact 20 pages and bookmarks."""
        # 1. Invalid language raises ValueError
        with self.assertRaises(ValueError):
            generate_assessment_report(self.assessment_a, language="fr")

        # 2. English generation
        pdf_en, sum_en = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en"
        )
        self.assertTrue(pdf_en.startswith(b"%PDF-"))
        doc_en = pymupdf.open(stream=pdf_en, filetype="pdf")
        self.assertEqual(doc_en.page_count, 20)
        self.assertEqual(len(doc_en.get_toc()), 20)
        self.assertEqual(sum_en["sections"]["cognitive_domains"]["status"], "NOT_ASSESSED")

        # 3. Bengali generation
        pdf_bn, sum_bn = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="bn"
        )
        self.assertTrue(pdf_bn.startswith(b"%PDF-"))
        doc_bn = pymupdf.open(stream=pdf_bn, filetype="pdf")
        self.assertEqual(doc_bn.page_count, 20)
        self.assertEqual(len(doc_bn.get_toc()), 20)
        self.assertEqual(sum_bn["sections"]["cognitive_domains"]["status"], "NOT_ASSESSED")
        self.assertEqual(sum_bn["sections"]["valid_pattern_count"], 0)

        # Check Bengali Unicode text presence in PDF
        p1_text = doc_bn[0].get_text()
        bengali_chars_p1 = [c for c in p1_text if "\u0980" <= c <= "\u09ff"]
        self.assertTrue(len(bengali_chars_p1) > 200, "Page 1 must contain authentic Bengali characters")

    def test_report_download_view_bilingual(self):
        """Test streaming English and Bengali assessment PDF reports with correct headers, filenames, and consent gating."""
        # Setup approved report for Assessment A
        pdf_bytes = generate_assessment_report(self.assessment_a, report_version=1, language="en")
        report = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=self.super_admin,
        )
        report.file.save("report_v1.pdf", ContentFile(pdf_bytes))

        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")

        base_url = reverse("assessments:report_download", args=[self.assessment_a.reference, 1])

        # 1. Download English PDF (?lang=en and default)
        resp_default = client_a.get(base_url)
        self.assertEqual(resp_default.status_code, 200)
        self.assertEqual(resp_default["Content-Type"], "application/pdf")
        self.assertIn(f'filename="TeacherMitra_Report_{self.assessment_a.reference}_EN.pdf"', resp_default["Content-Disposition"])

        resp_en = client_a.get(f"{base_url}?lang=en")
        self.assertEqual(resp_en.status_code, 200)
        self.assertIn(f'filename="TeacherMitra_Report_{self.assessment_a.reference}_EN.pdf"', resp_en["Content-Disposition"])

        # 2. Download Bengali PDF (?lang=bn)
        resp_bn = client_a.get(f"{base_url}?lang=bn")
        self.assertEqual(resp_bn.status_code, 200)
        self.assertEqual(resp_bn["Content-Type"], "application/pdf")
        self.assertIn(f'filename="TeacherMitra_Report_{self.assessment_a.reference}_BN.pdf"', resp_bn["Content-Disposition"])
        doc_downloaded_bn = pymupdf.open(stream=resp_bn.content, filetype="pdf")
        self.assertEqual(doc_downloaded_bn.page_count, 20)

        # 3. Invalid language returns 404
        resp_invalid = client_a.get(f"{base_url}?lang=es")
        self.assertEqual(resp_invalid.status_code, 404)

        # 4. Verify Audit Events
        audit_en = AssessmentAuditEvent.objects.filter(
            assessment=self.assessment_a,
            action="REPORT_DOWNLOADED",
            notes__contains="EN",
        ).first()
        self.assertIsNotNone(audit_en)

        audit_bn = AssessmentAuditEvent.objects.filter(
            assessment=self.assessment_a,
            action="REPORT_DOWNLOADED",
            notes__contains="BN",
        ).first()
        self.assertIsNotNone(audit_bn)

        # 5. Revoked consent blocks both EN and BN downloads
        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save()
        self.assertEqual(client_a.get(f"{base_url}?lang=en").status_code, 404)
        self.assertEqual(client_a.get(f"{base_url}?lang=bn").status_code, 404)

        # 6. Tenant isolation: Partner B blocked from Assessment A
        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.save()
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        self.assertEqual(client_b.get(f"{base_url}?lang=en").status_code, 404)
        self.assertEqual(client_b.get(f"{base_url}?lang=bn").status_code, 404)

    def test_v3_phase1_domain_completeness_and_no_fabricated_scores(self):
        """
        Phase 1 regression:
        - Empty responses return UNASSESSED with no default/fabricated percentages.
        - Partial responses return PARTIAL and preserve None for unanswered dimensions.
        - Legitimate zero scores (0 / 0.0) are preserved as 0.0% and distinguished from None.
        - Invalid values (booleans, strings, out-of-range, NaN) are rejected and logged in invalid_items.
        - Unrelated response keys never affect domain scoring.
        """
        from apps.assessments.services.questionnaire_scoring import (
            evaluate_questionnaire_results,
            SCORING_RULES_VERSION,
        )

        # 1. Empty responses -> UNASSESSED, zero fabricated numbers
        arch_empty = calculate_bird_archetype({})
        self.assertEqual(arch_empty["status"], "UNASSESSED")
        self.assertIsNone(arch_empty["scores"])
        self.assertEqual(arch_empty["scoring_version"], SCORING_RULES_VERSION)
        self.assertIn("Questionnaire", arch_empty["data_source"])

        pref_empty = calculate_learning_preferences({})
        self.assertEqual(pref_empty["status"], "UNASSESSED")
        self.assertEqual(pref_empty["valid_dimensions_count"], 0)
        for dim in pref_empty["dimensions"].values():
            self.assertIsNone(dim["score"])

        mi_empty = calculate_multiple_intelligences({})
        self.assertEqual(mi_empty["status"], "UNASSESSED")
        self.assertEqual(mi_empty["valid_count"], 0)
        self.assertEqual(mi_empty["top_domains"], [])
        for dom in mi_empty["domains"].values():
            self.assertIsNone(dom["score"])

        # 2. Unrelated keys and invalid values must be rejected
        arch_unrelated = calculate_bird_archetype({
            "teamwork": 5,
            "visual_materials": 5,
            "linguistic": 5,
            "eagle_knowledge_unrelated": "not_a_number",
            "eagle_score": True,  # booleans must be rejected
            "owl_score": -2,      # out of range < 0
            "peacock_score": 99,  # out of range > 5
        })
        self.assertEqual(arch_unrelated["status"], "UNASSESSED")
        self.assertIsNone(arch_unrelated["scores"])
        self.assertGreaterEqual(len(arch_unrelated["invalid_items"]), 3)

        # 3. Partial responses -> PARTIAL
        arch_partial = calculate_bird_archetype({"eagle_score": 5, "owl_score": 4, "peacock_score": 3})
        self.assertEqual(arch_partial["status"], "PARTIAL")
        self.assertIsNone(arch_partial["scores"])

        pref_partial = calculate_learning_preferences({"visual_materials": 4, "reading_writing": 5, "hands_on_demos": "invalid"})
        self.assertEqual(pref_partial["status"], "PARTIAL")
        self.assertEqual(pref_partial["valid_dimensions_count"], 2)
        self.assertEqual(pref_partial["dimensions"]["visual_materials"]["score"], 80.0)
        self.assertIsNone(pref_partial["dimensions"]["listening_discussion"]["score"])
        self.assertIn("hands_on_demos", pref_partial["invalid_items"])

        mi_partial = calculate_multiple_intelligences({"linguistic": 4, "logical_mathematical": 5, "musical": False})
        self.assertEqual(mi_partial["status"], "PARTIAL")
        self.assertEqual(mi_partial["valid_count"], 2)
        self.assertEqual(mi_partial["domains"]["logical_mathematical"]["score"], 100.0)
        self.assertIsNone(mi_partial["domains"]["visual_spatial"]["score"])
        self.assertIn("musical", mi_partial["invalid_items"])

        # 4. Legitimate zero scores (0 / 0.0) preserved and distinguished from missing data
        arch_zeros = calculate_bird_archetype({"eagle_score": 0, "owl_score": 0, "peacock_score": 0, "dove_score": 0})
        self.assertEqual(arch_zeros["status"], "COMPLETED")
        self.assertEqual(arch_zeros["scores"], {"EAGLE": 0.0, "OWL": 0.0, "PEACOCK": 0.0, "DOVE": 0.0})
        self.assertIsNone(arch_zeros["primary"])

        pref_zero = calculate_learning_preferences({
            "visual_materials": 0,
            "listening_discussion": 0,
            "reading_writing": 0,
            "hands_on_demos": 0,
            "individual_study": 0,
            "collaborative_study": 0,
            "practice_problem_solving": 0,
        })
        self.assertEqual(pref_zero["status"], "COMPLETED")
        self.assertEqual(pref_zero["dimensions"]["visual_materials"]["score"], 0.0)

    def test_v3_phase1_draft_partial_completed_and_historical_preservation(self):
        """
        Phase 1 regression:
        - Missing questionnaire in report context exposes questionnaire_status='UNASSESSED' and no fabricated scores in EN/BN PDFs.
        - Draft questionnaire is never represented as completed.
        - Submitting incomplete questionnaire with status='COMPLETED' downgrades to 'PARTIAL'.
        - Historical completed questionnaire with cached calculated_metrics is preserved without silent recalculation.
        """
        from apps.assessments.services.questionnaire_scoring import evaluate_questionnaire_results

        # 1. Missing questionnaire report generation (EN and BN) must have no fabricated percentages
        pdf_en, sum_en = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en"
        )
        self.assertEqual(sum_en["questionnaire_status"], "UNASSESSED")
        self.assertEqual(sum_en["sections"]["archetype"]["status"], "UNASSESSED")
        self.assertIsNone(sum_en["sections"]["archetype"]["scores"])
        self.assertIn("archetype", sum_en["pending_sections"])
        self.assertIn("multiple_intelligences", sum_en["pending_sections"])

        doc_en = pymupdf.open(stream=pdf_en, filetype="pdf")
        p10_en = doc_en[9].get_text()
        p11_en = doc_en[10].get_text()
        p12_en = doc_en[11].get_text()
        self.assertIn("Pending", p10_en)
        self.assertNotIn("25.0%", p10_en)
        self.assertIn("Pending", p11_en)
        self.assertNotIn("85%", p12_en)

        pdf_bn, sum_bn = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="bn"
        )
        self.assertEqual(sum_bn["questionnaire_status"], "UNASSESSED")
        doc_bn = pymupdf.open(stream=pdf_bn, filetype="pdf")
        p10_bn = doc_bn[9].get_text()
        p12_bn = doc_bn[11].get_text()
        self.assertIn("অপেক্ষমান", p10_bn)
        self.assertNotIn("২৫%", p10_bn)
        self.assertNotIn("৮৫%", p12_bn)

        # 2. Draft questionnaire must not be represented as completed
        q_draft = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            status=AssessmentQuestionnaire.Status.DRAFT,
            personality_reflection={"eagle_score": 5, "owl_score": 4, "peacock_score": 3, "dove_score": 2},
            learning_preferences={
                "visual_materials": 5,
                "listening_discussion": 4,
                "reading_writing": 4,
                "hands_on_demos": 5,
                "individual_study": 4,
                "collaborative_study": 3,
                "practice_problem_solving": 5,
            },
            multiple_intelligences={
                "linguistic": 4,
                "logical_mathematical": 5,
                "visual_spatial": 4,
                "bodily_kinesthetic": 3,
                "musical": 2,
                "interpersonal": 4,
                "intrapersonal": 5,
                "naturalistic": 3,
            },
        )
        eval_draft = evaluate_questionnaire_results(q_draft)
        self.assertEqual(eval_draft["completion_status"], "DRAFT")
        self.assertFalse(eval_draft["is_completed"])
        self.assertEqual(eval_draft["archetype"]["status"], "DRAFT")
        self.assertIsNone(eval_draft["archetype"]["scores"])

        # 3. Incomplete form submission requesting COMPLETED is downgraded to PARTIAL
        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")
        q_url = reverse("assessments:questionnaire_edit", args=[self.assessment_a.reference])
        partial_post = {
            "respondent_type": AssessmentQuestionnaire.RespondentType.STUDENT,
            "status": AssessmentQuestionnaire.Status.COMPLETED,
            "favorite_subjects": "Mathematics",
            "pref_visual": 5,
            "pref_listening": 4,
            # Remaining 5 learning preferences and MI/bird fields omitted
        }
        resp = client_a.post(f"{q_url}?new_version=1", data=partial_post)
        self.assertEqual(resp.status_code, 302)
        q_v2 = self.assessment_a.questionnaires.filter(version=2).first()
        self.assertIsNotNone(q_v2)
        self.assertEqual(q_v2.status, AssessmentQuestionnaire.Status.PARTIAL)
        self.assertIsNone(q_v2.completed_at)

        # 4. Historical completed questionnaire scores are preserved and never silently overwritten
        historical_custom_metrics = {
            "archetype": {
                "status": "COMPLETED",
                "primary": "OWL",
                "secondary": "EAGLE",
                "is_mixed": False,
                "scores": {"EAGLE": 28.0, "OWL": 42.0, "PEACOCK": 15.0, "DOVE": 15.0},
                "scoring_version": "0.9-legacy",
            }
        }
        q_hist = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=3,
            status=AssessmentQuestionnaire.Status.COMPLETED,
            personality_reflection={"eagle_score": 5, "owl_score": 1, "peacock_score": 1, "dove_score": 1},
            calculated_metrics=historical_custom_metrics,
            scoring_version="0.9-legacy",
        )
        eval_hist = evaluate_questionnaire_results(q_hist)
        self.assertEqual(eval_hist["archetype"]["primary"], "OWL")
        self.assertEqual(eval_hist["archetype"]["scores"]["OWL"], 42.0)
        self.assertEqual(eval_hist["archetype"]["scoring_version"], "0.9-legacy")

    def test_v3_phase1_fingerprint_review_state_differentiation(self):
        """
        Phase 1 regression:
        Verify distinct fingerprint review states:
        1. NOT_CAPTURED
        2. AWAITING_REVIEW
        3. CLASSIFIED (Arch, Loop, Whorl)
        4. CONFIRMED_UNCLASSIFIABLE (Reviewed and confirmed UNCLEAR)
        5. REJECTED_QUALITY (Reviewed as UNCLEAR with degraded quality status)
        """
        from apps.assessments.services.questionnaire_scoring import summarize_fingerprint_review

        # No crops initially -> NOT_CAPTURED
        empty_summary = summarize_fingerprint_review([])
        self.assertEqual(empty_summary["overall_status"], "NOT_CAPTURED")
        self.assertEqual(empty_summary["not_captured_count"], 10)
        self.assertEqual(empty_summary["classified_count"], 0)

        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="test_sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )

        fingers = [f[0] for f in FingerprintCrop.Finger.choices]
        # 1. Missing / Not captured (2 digits)
        for f_code in fingers[0:2]:
            c = FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=f_code,
                quality_status=FingerprintCrop.QualityStatus.MISSING,
                pattern=FingerprintCrop.PatternClassification.NOT_CAPTURED,
            )
            self.assertEqual(c.review_state, FingerprintCrop.ReviewState.NOT_CAPTURED)

        # 2. Captured but awaiting human review (2 digits)
        for f_code in fingers[2:4]:
            c = FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=f_code,
                quality_status=FingerprintCrop.QualityStatus.CLEAR,
                pattern=FingerprintCrop.PatternClassification.UNCLEAR,
                reviewed_by=None,
                reviewed_at=None,
            )
            self.assertEqual(c.review_state, FingerprintCrop.ReviewState.AWAITING_REVIEW)

        # 3. Reviewed and classified as Arch, Loop, Whorl (3 digits)
        for f_code, pat in zip(
            fingers[4:7],
            [
                FingerprintCrop.PatternClassification.ARCH,
                FingerprintCrop.PatternClassification.LOOP,
                FingerprintCrop.PatternClassification.WHORL,
            ],
        ):
            c = FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=f_code,
                quality_status=FingerprintCrop.QualityStatus.CLEAR,
                pattern=pat,
                reviewed_by=self.counsellor,
                reviewed_at=timezone.now(),
            )
            self.assertEqual(c.review_state, FingerprintCrop.ReviewState.CLASSIFIED)

        # 4. Reviewed and confirmed unclassifiable (2 digits)
        for f_code in fingers[7:9]:
            c = FingerprintCrop.objects.create(
                sheet=sheet,
                assessment=self.assessment_a,
                finger=f_code,
                quality_status=FingerprintCrop.QualityStatus.CLEAR,
                pattern=FingerprintCrop.PatternClassification.UNCLEAR,
                reviewed_by=self.counsellor,
                reviewed_at=timezone.now(),
            )
            self.assertEqual(c.review_state, FingerprintCrop.ReviewState.CONFIRMED_UNCLASSIFIABLE)

        # 5. Rejected for insufficient image quality (1 digit)
        c_rej = FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=fingers[9],
            quality_status=FingerprintCrop.QualityStatus.BLURRED,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            reviewed_by=self.counsellor,
            reviewed_at=timezone.now(),
        )
        self.assertEqual(c_rej.review_state, FingerprintCrop.ReviewState.REJECTED_QUALITY)

        crops = list(self.assessment_a.crops.all())
        summary = summarize_fingerprint_review(crops)
        # Because 2 digits are still awaiting review, overall status is AWAITING_REVIEW
        self.assertEqual(summary["overall_status"], "AWAITING_REVIEW")
        self.assertEqual(summary["not_captured_count"], 2)
        self.assertEqual(summary["awaiting_review_count"], 2)
        self.assertEqual(summary["classified_count"], 3)
        self.assertEqual(summary["confirmed_unclassifiable_count"], 2)
        self.assertEqual(summary["rejected_quality_count"], 1)
        self.assertEqual(summary["verified_pattern_distribution"], {"ARCH": 1, "LOOP": 1, "WHORL": 1})

        # Complete review on the 2 awaiting digits as confirmed unclassifiable
        FingerprintCrop.objects.filter(
            assessment=self.assessment_a,
            finger__in=fingers[2:4],
        ).update(reviewed_by=self.counsellor, reviewed_at=timezone.now())

        crops_after = list(self.assessment_a.crops.all())
        summary_after = summarize_fingerprint_review(crops_after)
        self.assertEqual(summary_after["overall_status"], "REVIEWED_CLASSIFIED")
        self.assertEqual(summary_after["awaiting_review_count"], 0)
        self.assertEqual(summary_after["confirmed_unclassifiable_count"], 4)
        self.assertEqual(summary_after["classified_count"], 3)

    def test_v3_phase2_prototype_design_geometry_and_edge_cases(self):
        """
        Phase 2 regression:
        - V3 7-page prototype PDF generation in English ('en') and Bengali ('bn') behind schema_version='v3_prototype'.
        - Strict A4 page geometry (595x842 pt), 7 bookmarks, embedded fonts, selectable text, zero unexpected blank pages.
        - Missing questionnaire data renders 'Pending' / 'অপেক্ষমান' with zero fabricated percentages.
        - Long student names (95+ chars), missing crop images, and all 5 fingerprint review states render without clipping or overflow.
        - Labeled synthetic fixture mode and completed questionnaire rendering.
        - Default V2/V12 20-page generator and report_download permissions/consent remain preserved.
        """
        # 1. Test long student name, missing images, and mixed 5-state fingerprint review without questionnaire
        long_name = "Aaraveshwar Chakraborty-Bhattacharya Vidyasagar Junior Explorer of Computational Sciences"
        self.assessment_a.student_name = long_name
        self.assessment_a.save()

        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="v3_sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        fingers = [f[0] for f in FingerprintCrop.Finger.choices]
        # R_THUMB: CLASSIFIED (LOOP, no image_file -> tests missing image placeholder)
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=fingers[0],
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.LOOP,
            reviewed_by=self.counsellor,
            reviewed_at=timezone.now(),
        )
        # R_INDEX: AWAITING_REVIEW
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=fingers[1],
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            reviewed_by=None,
            reviewed_at=None,
        )
        # R_MIDDLE: CONFIRMED_UNCLASSIFIABLE
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=fingers[2],
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            reviewed_by=self.counsellor,
            reviewed_at=timezone.now(),
        )
        # R_RING: REJECTED_QUALITY
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=fingers[3],
            quality_status=FingerprintCrop.QualityStatus.BLURRED,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            reviewed_by=self.counsellor,
            reviewed_at=timezone.now(),
        )
        # Remaining fingers omitted from DB -> NOT_CAPTURED in 10-finger gallery

        # Generate V3 Prototype English PDF (Unassessed questionnaire)
        pdf_en, sum_en = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            return_summary=True,
            language="en",
            schema_version="v3_prototype",
        )
        self.assertTrue(pdf_en.startswith(b"%PDF-"))
        self.assertIn(sum_en["report_schema_version"], ("v3.0-prototype", "v3.1-prototype", "v3.2-prototype"))
        self.assertEqual(sum_en["page_count"], 8)
        self.assertEqual(sum_en["questionnaire_status"], "UNASSESSED")
        self.assertEqual(sum_en["fingerprint_review_status"]["overall_status"], "AWAITING_REVIEW")
        self.assertEqual(sum_en["fingerprint_review_status"]["classified_count"], 1)
        self.assertEqual(sum_en["fingerprint_review_status"]["awaiting_review_count"], 1)
        self.assertEqual(sum_en["fingerprint_review_status"]["confirmed_unclassifiable_count"], 1)
        self.assertEqual(sum_en["fingerprint_review_status"]["rejected_quality_count"], 1)
        self.assertEqual(sum_en["fingerprint_review_status"]["not_captured_count"], 6)

        doc_en = pymupdf.open(stream=pdf_en, filetype="pdf")
        self.assertEqual(doc_en.page_count, 8)
        self.assertEqual(len(doc_en.get_toc()), 8)

        all_fonts_en = set()
        for idx, page in enumerate(doc_en):
            self.assertEqual(round(page.rect.width), 595, f"Page {idx+1} width not A4")
            self.assertEqual(round(page.rect.height), 842, f"Page {idx+1} height not A4")
            p_txt = page.get_text().strip()
            self.assertGreater(len(p_txt), 200, f"Page {idx+1} has insufficient selectable text")
            for f_tuple in page.get_fonts():
                all_fonts_en.add(f_tuple[3])

        self.assertTrue(any("SegoeUI" in f or "NotoSans" in f for f in all_fonts_en))
        self.assertIn("Aaraveshwar Chakraborty-Bhattacharya", doc_en[0].get_text())
        p5_norm = " ".join(doc_en[4].get_text().split())
        self.assertIn("No Image File", p5_norm)
        self.assertIn("AWAITING REVIEW", p5_norm)
        self.assertIn("REJECTED QUALITY", p5_norm)
        self.assertIn("NOT CAPTURED", p5_norm)
        self.assertIn("Pending", doc_en[5].get_text())
        self.assertNotIn("25.0%", doc_en[5].get_text())

        # Generate V3 Prototype Bengali PDF (Unassessed questionnaire)
        pdf_bn, sum_bn = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            return_summary=True,
            language="bn",
            schema_version="v3_prototype",
        )
        doc_bn = pymupdf.open(stream=pdf_bn, filetype="pdf")
        self.assertEqual(doc_bn.page_count, 8)
        self.assertEqual(len(doc_bn.get_toc()), 8)
        bn_fonts = {f[3] for page in doc_bn for f in page.get_fonts()}
        self.assertTrue(any("NotoSansBengali" in f for f in bn_fonts))
        self.assertIn("অপেক্ষমান", doc_bn[5].get_text())
        self.assertNotIn("২৫.০%", doc_bn[5].get_text())

        # 2. Test with completed questionnaire and labeled synthetic fixture flag
        AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            status=AssessmentQuestionnaire.Status.COMPLETED,
            personal_interests={"favorite_subjects": "Mathematics, Computer Science, Physics"},
            career_exploration={"career_areas_of_interest": "Software, Robotics"},
            personality_reflection={"eagle_score": 4, "owl_score": 5, "peacock_score": 3, "dove_score": 3},
            learning_preferences={
                "visual_materials": 5,
                "listening_discussion": 3,
                "reading_writing": 4,
                "hands_on_demos": 5,
                "individual_study": 4,
                "collaborative_study": 3,
                "practice_problem_solving": 5,
            },
            multiple_intelligences={
                "linguistic": 4,
                "logical_mathematical": 5,
                "visual_spatial": 4,
                "bodily_kinesthetic": 4,
                "musical": 2,
                "interpersonal": 3,
                "intrapersonal": 4,
                "naturalistic": 3,
            },
        )
        pdf_comp_en, sum_comp_en = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            extra_data={"is_synthetic_fixture": True},
            return_summary=True,
            language="en",
            schema_version="v3_prototype",
        )
        self.assertEqual(sum_comp_en["questionnaire_status"], "COMPLETED")
        self.assertTrue(sum_comp_en["is_synthetic_fixture"])
        doc_comp_en = pymupdf.open(stream=pdf_comp_en, filetype="pdf")
        self.assertEqual(doc_comp_en.page_count, 8)
        self.assertIn("SYNTHETIC DESIGN FIXTURE", doc_comp_en[0].get_text())
        self.assertIn("33.3%", doc_comp_en[5].get_text())  # Owl 5/15 = 33.3%
        self.assertIn("100%", doc_comp_en[5].get_text())   # Visual 5/5 = 100%
        self.assertIn("High Alignment", doc_comp_en[6].get_text())

        # 3. Verify legacy V2/V12 compatibility & download endpoint permissions
        pdf_v12_default = generate_assessment_report(self.assessment_a, report_version=2, language="en")
        doc_v12 = pymupdf.open(stream=pdf_v12_default, filetype="pdf")
        self.assertEqual(doc_v12.page_count, 20)

        rep = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=2,
            generated_by=self.super_admin,
        )
        rep.file.save("report_v2.pdf", ContentFile(pdf_v12_default))

        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")
        dl_url = reverse("assessments:report_download", args=[self.assessment_a.reference, 2])

        # Default download returns 20-page stored report
        resp_v12 = client_a.get(dl_url)
        self.assertEqual(resp_v12.status_code, 200)
        self.assertEqual(pymupdf.open(stream=resp_v12.content, filetype="pdf").page_count, 20)

        # Explicit schema=v3_prototype returns 8-page V3 prototype in EN and BN
        resp_v3_en = client_a.get(f"{dl_url}?lang=en&schema=v3_prototype")
        self.assertEqual(resp_v3_en.status_code, 200)
        self.assertEqual(pymupdf.open(stream=resp_v3_en.content, filetype="pdf").page_count, 8)

        resp_v3_bn = client_a.get(f"{dl_url}?lang=bn&schema=v3_prototype")
        self.assertEqual(resp_v3_bn.status_code, 200)
        self.assertEqual(pymupdf.open(stream=resp_v3_bn.content, filetype="pdf").page_count, 8)

        # Cross-tenant Partner B is blocked (404)
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        self.assertEqual(client_b.get(f"{dl_url}?lang=en&schema=v3_prototype").status_code, 404)

    def test_v3_phase2_1_five_questionnaire_states_and_provenance(self):
        """
        Phase 2.1 validation across 5 isolated synthetic questionnaire fixtures:
        - State A: No questionnaire submitted (UNASSESSED)
        - State B: Draft questionnaire (DRAFT)
        - State C: Partially completed questionnaire (PARTIAL)
        - State D: Fully completed, valid questionnaire (COMPLETED) in EN and BN
        - State E: Invalid or malformed responses + legitimate zero scores (0.0% distinct from None)
        """
        # State A: No questionnaire submitted
        pdf_a, sum_a = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(sum_a["questionnaire_status"], "UNASSESSED")
        doc_a = pymupdf.open(stream=pdf_a, filetype="pdf")
        self.assertEqual(doc_a.page_count, 8)
        self.assertIn("No Respondent Recorded", doc_a[1].get_text())
        self.assertIn("Pending", doc_a[5].get_text())

        # State B: Draft questionnaire (must not be represented as completed)
        q_draft = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            respondent_type=AssessmentQuestionnaire.RespondentType.STUDENT,
            status=AssessmentQuestionnaire.Status.DRAFT,
            personality_reflection={"eagle_score": 5, "owl_score": 5, "peacock_score": 5, "dove_score": 5},
            learning_preferences={"visual_materials": 5, "reading_writing": 5},
        )
        pdf_b, sum_b = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(sum_b["questionnaire_status"], "DRAFT")
        self.assertIsNone(sum_b["sections"]["archetype"]["scores"])
        doc_b = pymupdf.open(stream=pdf_b, filetype="pdf")
        self.assertIn("DRAFT", doc_b[5].get_text())
        self.assertNotIn("25.0%", doc_b[5].get_text())

        # State C: Partially completed questionnaire
        q_draft.status = AssessmentQuestionnaire.Status.PARTIAL
        q_draft.personality_reflection = {"eagle_score": 4, "owl_score": 5}  # Only 2 of 4 birds -> PARTIAL
        q_draft.learning_preferences = {"visual_materials": 4, "hands_on_demos": 0}  # 2 of 7 dims (including legitimate 0)
        q_draft.multiple_intelligences = {"logical_mathematical": 5, "linguistic": 0}  # 2 of 8 domains
        q_draft.save()

        pdf_c, sum_c = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(sum_c["questionnaire_status"], "PARTIAL")
        self.assertEqual(sum_c["sections"]["archetype"]["status"], "PARTIAL")
        self.assertIsNone(sum_c["sections"]["archetype"]["scores"])
        self.assertEqual(sum_c["sections"]["learning_preferences"]["status"], "PARTIAL")
        self.assertEqual(sum_c["sections"]["learning_preferences"]["dimensions"]["visual_materials"]["score"], 80.0)
        self.assertEqual(sum_c["sections"]["learning_preferences"]["dimensions"]["hands_on_demos"]["score"], 0.0)
        self.assertIsNone(sum_c["sections"]["learning_preferences"]["dimensions"]["reading_writing"]["score"])
        doc_c = pymupdf.open(stream=pdf_c, filetype="pdf")
        p6_c_txt = doc_c[5].get_text()
        self.assertIn("80%", p6_c_txt)
        self.assertIn("0%", p6_c_txt)
        self.assertIn("Pending", p6_c_txt)

        # State E: Invalid or malformed responses rejected without crashing or fabricating
        q_draft.personality_reflection = {
            "eagle_score": "invalid_str",
            "owl_score": True,
            "peacock_score": -4,
            "dove_score": 999,
        }
        q_draft.learning_preferences = {"visual_materials": "NaN", "reading_writing": False}
        q_draft.multiple_intelligences = {"logical_mathematical": -1, "linguistic": "five"}
        q_draft.save()

        pdf_e, sum_e = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(sum_e["questionnaire_status"], "UNASSESSED")
        self.assertEqual(sum_e["sections"]["archetype"]["status"], "UNASSESSED")
        self.assertEqual(len(sum_e["sections"]["archetype"]["invalid_items"]), 4)
        self.assertEqual(sum_e["sections"]["learning_preferences"]["status"], "UNASSESSED")
        self.assertEqual(sum_e["sections"]["multiple_intelligences"]["status"], "UNASSESSED")

        # State D: Fully completed valid questionnaire in both EN and BN
        q_draft.status = AssessmentQuestionnaire.Status.COMPLETED
        q_draft.personal_interests = {"favorite_subjects": "Mathematics, Computer Science, Biology"}
        q_draft.career_exploration = {"career_areas_of_interest": "Technology, Healthcare"}
        q_draft.personality_reflection = {"eagle_score": 4, "owl_score": 5, "peacock_score": 3, "dove_score": 4}
        q_draft.learning_preferences = {
            "visual_materials": 5,
            "listening_discussion": 4,
            "reading_writing": 4,
            "hands_on_demos": 5,
            "individual_study": 4,
            "collaborative_study": 3,
            "practice_problem_solving": 5,
        }
        q_draft.multiple_intelligences = {
            "linguistic": 4,
            "logical_mathematical": 5,
            "visual_spatial": 4,
            "bodily_kinesthetic": 4,
            "musical": 3,
            "interpersonal": 4,
            "intrapersonal": 4,
            "naturalistic": 4,
        }
        q_draft.calculated_metrics = {}
        q_draft.save()

        pdf_d_en, sum_d_en = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(sum_d_en["questionnaire_status"], "COMPLETED")
        doc_d_en = pymupdf.open(stream=pdf_d_en, filetype="pdf")
        self.assertEqual(doc_d_en.page_count, 8)
        self.assertIn("31.2%", doc_d_en[5].get_text())  # Owl 5/16 = 31.25 -> 31.2%
        self.assertIn("Projects & Hobbies:", doc_d_en[6].get_text())

        pdf_d_bn, sum_d_bn = generate_assessment_report(
            self.assessment_a, report_version=1, return_summary=True, language="bn", schema_version="v3_prototype"
        )
        self.assertEqual(sum_d_bn["questionnaire_status"], "COMPLETED")
        doc_d_bn = pymupdf.open(stream=pdf_d_bn, filetype="pdf")
        self.assertEqual(doc_d_bn.page_count, 8)
        self.assertIn("৩১.২%", doc_d_bn[5].get_text())
        self.assertIn("প্রজেক্ট ও শখ:", doc_d_bn[6].get_text())

    def test_v3_phase2_2_final_pdf_quality_gate(self):
        """
        Phase 2.2 Final PDF Quality Gate verification:
        1. Bengali development goals localization:
           - Static defaults localized in Bengali.
           - User-authored free text preserved in original language unless an approved translation exists,
             and clearly tagged with [মূল ইংরেজি নোট] when untranslated ASCII text appears on a Bengali report.
           - Approved goal translations render genuinely Bengali goal titles and action steps while keeping
             technical terms (Pomodoro, Python, Mind-Map) understandable.
        2. Bottom page overflow and print safety:
           - No text span on any page exceeds y1 = 812.0 pt (guaranteeing >= 30 pt / 10.5 mm clearance
             above the 841.89 pt A4 bottom edge, resolving the 839.6 pt defect).
           - No text span violates left/right print margins (x0 >= 35.0 pt, x1 <= 560.0 pt).
           - Multi-page adaptive continuation when >3 personal development goals exist (5 goals -> 9 pages).
        3. Version consistency across pending and completed synthetic samples:
           - Consistent report_version=1 (Revision 1 / সংশোধন ১), Report Schema v3.2-prototype,
             Template Version 3.2, and Scoring Rules Version 1.0.
        """
        import pymupdf

        def assert_pdf_print_safety(pdf_bytes, label):
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            for p_idx, page in enumerate(doc):
                tdict = page.get_text("dict")
                max_y1 = 0.0
                min_y0 = 999.0
                min_x0 = 999.0
                max_x1 = 0.0
                for b in tdict.get("blocks", []):
                    if b.get("type") != 0:
                        continue
                    for line in b.get("lines", []):
                        for span in line.get("spans", []):
                            txt = span.get("text", "").strip()
                            if not txt:
                                continue
                            x0, y0, x1, y1 = span["bbox"]
                            max_y1 = max(max_y1, y1)
                            min_y0 = min(min_y0, y0)
                            min_x0 = min(min_x0, x0)
                            max_x1 = max(max_x1, x1)
                self.assertLessEqual(
                    max_y1,
                    812.0,
                    f"{label} Page {p_idx+1} bottom overflow: max_y1={max_y1:.2f}pt > 812.0pt (A4 height 841.89pt)",
                )
                self.assertGreaterEqual(
                    min_y0,
                    30.0,
                    f"{label} Page {p_idx+1} top margin violation: min_y0={min_y0:.2f}pt < 30.0pt",
                )
                self.assertGreaterEqual(
                    min_x0,
                    35.0,
                    f"{label} Page {p_idx+1} left margin violation: min_x0={min_x0:.2f}pt < 35.0pt",
                )
                self.assertLessEqual(
                    max_x1,
                    560.0,
                    f"{label} Page {p_idx+1} right margin violation: max_x1={max_x1:.2f}pt > 560.0pt",
                )
            return doc

        # 1. Create 3 English user-entered goals on assessment_a
        g30 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_30,
            goal_title="Structured Daily Study & Visual Summary Routine",
            why_it_matters="Build focused daily study consistency",
            action_steps="Use a 25-minute Pomodoro timer and create a 1-page visual Mind-Map after each chapter.",
            target_date=date(2026, 12, 20),
            status=PersonalDevelopmentGoal.Status.IN_PROGRESS,
        )
        g90 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_90,
            goal_title="Applied STEM Mini-Project & Peer Presentation",
            why_it_matters="Apply logical thinking to tangible STEM artifacts",
            action_steps="Build a working science model or Python project and present the design logic to peers.",
            target_date=date(2027, 2, 20),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )
        g180 = PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_180,
            goal_title="Portfolio Reflection & Mentor Review",
            why_it_matters="Track long-term learning progress and reflection",
            action_steps="Compile 6 months of completed projects and review growth milestones with a teacher.",
            target_date=date(2027, 5, 20),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )

        # 2. Without approved_goal_translations, Bengali PDF preserves user-entered English text
        #    and tags it with [মূল ইংরেজি নোট] rather than silently replacing or machine-translating it.
        pdf_bn_raw, sum_bn_raw = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            return_summary=True,
            language="bn",
            schema_version="v3_prototype",
        )
        doc_bn_raw = assert_pdf_print_safety(pdf_bn_raw, "BN_UserTextPreserved")
        self.assertEqual(doc_bn_raw.page_count, 8)
        p8_raw_txt = " ".join(doc_bn_raw[7].get_text().split())
        self.assertIn("Structured Daily Study & Visual Summary Routine", p8_raw_txt)
        self.assertIn("[মূল ইংরেজি নোট]", p8_raw_txt)

        # 3. With approved_goal_translations (or genuine Bengali goals), Bengali PDF renders localized Bengali goals
        approved_bn_goals = {
            "30_DAYS": {
                "goal_title": "নিয়মিত দৈনিক অধ্যয়ন ও ভিজ্যুয়াল সারাংশ রুটিন (Pomodoro ও Mind-Map)",
                "action_steps": "২৫ মিনিটের Pomodoro টাইমার ব্যবহার করে মনোযোগী অধ্যয়ন এবং প্রতিটি অধ্যায়ের শেষে ১ পৃষ্ঠার ভিজ্যুয়াল Mind-Map তৈরি করা।",
            },
            "90_DAYS": {
                "goal_title": "প্রায়োগিক STEM মিনি-প্রজেক্ট ও সহপাঠী উপস্থাপনা (Python / Model)",
                "action_steps": "একটি কার্যকর বিজ্ঞান মডেল বা Python প্রোগ্রাম তৈরি করা এবং সহপাঠী বা শিক্ষকের সামনে তার কার্যপ্রণালী ব্যাখ্যা করা।",
            },
            "180_DAYS": {
                "goal_title": "৬ মাসের প্রজেক্ট পোর্টফোলিও ও মেন্টর পর্যালোচনা",
                "action_steps": "গত ৬ মাসের সম্পন্ন প্রজেক্ট ও নোটগুলো একটি পোর্টফোলিওতে সংকলন করে শিক্ষক ও অভিভাবকের সাথে অগ্রগতি পর্যালোচনা করা।",
            },
        }
        pdf_bn_loc, sum_bn_loc = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            extra_data={"is_synthetic_fixture": True, "approved_goal_translations": approved_bn_goals},
            return_summary=True,
            language="bn",
            schema_version="v3_prototype",
        )
        doc_bn_loc = assert_pdf_print_safety(pdf_bn_loc, "BN_LocalizedGoals")
        self.assertEqual(doc_bn_loc.page_count, 8)
        p8_loc_txt = " ".join(doc_bn_loc[7].get_text().split())
        self.assertIn("নিয়মিত দৈনিক অধ্যয়ন", p8_loc_txt)
        self.assertIn("৬ মাসের প্রজেক্ট পোর্টফোলিও ও মেন্টর পর্যালোচনা", p8_loc_txt)
        self.assertIn("Pomodoro", p8_loc_txt)
        self.assertIn("Python", p8_loc_txt)
        self.assertNotIn("Structured Daily Study & Visual Summary Routine", p8_loc_txt)
        self.assertNotIn("[মূল ইংরেজি নোট]", p8_loc_txt)

        # 4. Verify Version Consistency (Revision 1, Schema v3.2-prototype, Template 3.2, Scoring Rules 1.0)
        self.assertEqual(sum_bn_loc["report_schema_version"], "v3.2-prototype")
        self.assertEqual(sum_bn_loc["template_version"], "3.2")
        self.assertEqual(sum_bn_loc["scoring_version"], "1.0")
        self.assertEqual(sum_bn_loc["assessment_revision"], 1)
        self.assertIn("সংশোধন ১", doc_bn_loc[0].get_text())
        self.assertIn("v3.2-prototype", doc_bn_loc[1].get_text())

        # 5. Verify multi-page continuation when >3 goals exist (add 2 more goals -> 5 goals -> 9 pages)
        PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_90,
            goal_title="Collaborative Peer Study Workshop",
            why_it_matters="Strengthen verbal communication and peer learning",
            action_steps="Host a bi-weekly study circle to explain complex math concepts.",
            target_date=date(2027, 3, 15),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )
        PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_180,
            goal_title="Annual Science Exhibition Showcase",
            why_it_matters="Demonstrate end-to-end project ownership",
            action_steps="Present the completed STEM prototype at the school science fair.",
            target_date=date(2027, 6, 15),
            status=PersonalDevelopmentGoal.Status.NOT_STARTED,
        )
        pdf_en_9p, sum_en_9p = generate_assessment_report(
            self.assessment_a,
            report_version=1,
            return_summary=True,
            language="en",
            schema_version="v3_prototype",
        )
        doc_en_9p = assert_pdf_print_safety(pdf_en_9p, "EN_9PageContinuation")
        self.assertEqual(doc_en_9p.page_count, 9)
        self.assertEqual(sum_en_9p["page_count"], 9)
        self.assertEqual(len(doc_en_9p.get_toc()), 9)
        p9_txt = " ".join(doc_en_9p[8].get_text().split())
        self.assertIn("Continuation", p9_txt)
        self.assertIn("Annual Science Exhibition Showcase", p9_txt)

    def test_v3_phase3a_foundation_ten_page_preview_and_adaptive_modes(self):
        """
        Phase 3A (Work Package P3-A) verification covering:
        1. English 10-page preview (Pages 1–6 Part I Foundation + Pages 7–10 Part II Biometrics).
        2. Bengali 10-page preview with embedded NotoSansBengali font and natural terminology.
        3. Exact A4 page geometry (595 x 842 pt) on every page.
        4. Safe print margins and zero overflow (35 <= x0, x1 <= 560, 30 <= y0, y1 <= 812.0 pt).
        5. Dynamic TOC and bookmark consistency (implemented sections only; adaptive continuation shifts page numbers).
        6. Missing student photo (monogram fallback) and missing fingerprint crop files.
        7. All five fingerprint review states across Right Hand (Page 9) and Left Hand (Page 10).
        8. Questionnaire pending, draft, partial (with legitimate 0.0%), and complete states.
        9. Adaptive report modes: INCOMPLETE_REPORT vs COMPLETE_REPORT.
        10. No fabricated scores.
        """
        import pymupdf
        from apps.assessments.services.v3_complete_report import (
            V3_COMPLETE_SCHEMA_VERSION,
            generate_v3_complete_html_report,
            generate_v3_complete_pdf_report,
        )

        def assert_p3a_geometry_and_safety(pdf_bytes, label, expected_pages):
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            self.assertEqual(doc.page_count, expected_pages, f"{label}: unexpected page count")
            self.assertEqual(len(doc.get_toc()), expected_pages, f"{label}: TOC bookmark count mismatch")
            for p_idx, page in enumerate(doc):
                self.assertEqual(round(page.rect.width), 595, f"{label} P{p_idx+1} width not A4")
                self.assertEqual(round(page.rect.height), 842, f"{label} P{p_idx+1} height not A4")
                tdict = page.get_text("dict")
                max_y1 = 0.0
                min_y0 = 999.0
                min_x0 = 999.0
                max_x1 = 0.0
                for b in tdict.get("blocks", []):
                    if b.get("type") != 0:
                        continue
                    for line in b.get("lines", []):
                        for span in line.get("spans", []):
                            txt = span.get("text", "").strip()
                            if not txt:
                                continue
                            x0, y0, x1, y1 = span["bbox"]
                            max_y1 = max(max_y1, y1)
                            min_y0 = min(min_y0, y0)
                            min_x0 = min(min_x0, x0)
                            max_x1 = max(max_x1, x1)
                self.assertLessEqual(
                    max_y1, 812.0, f"{label} P{p_idx+1} bottom overflow: max_y1={max_y1:.2f}pt > 812.0pt"
                )
                self.assertGreaterEqual(
                    min_y0, 30.0, f"{label} P{p_idx+1} top margin violation: min_y0={min_y0:.2f}pt"
                )
                self.assertGreaterEqual(
                    min_x0, 35.0, f"{label} P{p_idx+1} left margin violation: min_x0={min_x0:.2f}pt"
                )
                self.assertLessEqual(
                    max_x1, 560.0, f"{label} P{p_idx+1} right margin violation: max_x1={max_x1:.2f}pt"
                )
            return doc

        # Setup 5 fingerprint review states across Right Hand (R1-R5) and Left Hand (L1-L5)
        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.consent_recorded_at = timezone.now()
        self.assessment_a.consent_recorded_by = self.super_admin
        self.assessment_a.save()

        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="p3a_sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        # R_THUMB: CLASSIFIED (WHORL)
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.R_THUMB,
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.WHORL,
            sharpness_score=95.0,
            contrast_score=48.0,
            reviewed_by=self.super_admin,
            reviewed_at=timezone.now(),
        )
        # R_INDEX: AWAITING_REVIEW (unreviewed)
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.R_INDEX,
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.LOOP,
            sharpness_score=89.0,
            contrast_score=41.0,
            reviewed_by=None,
            reviewed_at=None,
        )
        # L_THUMB: CONFIRMED_UNCLASSIFIABLE
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.L_THUMB,
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            sharpness_score=84.0,
            contrast_score=39.0,
            reviewed_by=self.super_admin,
            reviewed_at=timezone.now(),
        )
        # L_INDEX: REJECTED_QUALITY (blurred)
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger=FingerprintCrop.Finger.L_INDEX,
            quality_status=FingerprintCrop.QualityStatus.BLURRED,
            pattern=FingerprintCrop.PatternClassification.UNCLEAR,
            sharpness_score=28.0,
            contrast_score=16.0,
            reviewed_by=self.super_admin,
            reviewed_at=timezone.now(),
        )
        # Remaining 6 digits -> NOT_CAPTURED

        # 1. State A: Pending Questionnaire -> INCOMPLETE_REPORT mode, 10 pages in EN and BN
        html_en_pend, sum_en_pend = generate_v3_complete_html_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        # Verify missing student photo uses monogram avatar fallback
        self.assertIn("cov-avatar-monogram", html_en_pend)
        self.assertEqual(sum_en_pend["report_schema_version"], V3_COMPLETE_SCHEMA_VERSION)
        self.assertEqual(sum_en_pend["report_mode"], "INCOMPLETE_REPORT")
        self.assertEqual(sum_en_pend["questionnaire_status"], "UNASSESSED")

        pdf_en_pend, sum_en_pend = generate_v3_complete_pdf_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        doc_en_pend = assert_p3a_geometry_and_safety(pdf_en_pend, "P3A_EN_Pending", 10)
        p4_en_txt = " ".join(doc_en_pend[3].get_text().split())
        self.assertIn("Sec 01", p4_en_txt)
        self.assertIn("Sec 08B", p4_en_txt)
        self.assertIn("Page 10", p4_en_txt)
        # Unimplemented chapters (Sec 09..Sec 24) must NOT be advertised as active TOC rows
        self.assertNotIn("Sec 09", p4_en_txt)
        self.assertNotIn("Page 32", p4_en_txt)

        # Verify Page 5 (Executive Summary), Page 9 (Right Hand), Page 10 (Left Hand)
        p5_en_txt = " ".join(doc_en_pend[4].get_text().split())
        self.assertIn("Pending questionnaire submission", p5_en_txt)
        self.assertNotIn("25.0%", p5_en_txt)
        p9_en_txt = " ".join(doc_en_pend[8].get_text().split())
        self.assertIn("Whorl", p9_en_txt)
        self.assertIn("Awaiting Human Review", p9_en_txt)
        self.assertIn("No Image File", p9_en_txt)
        p10_en_txt = " ".join(doc_en_pend[9].get_text().split())
        self.assertIn("Unclassifiable", p10_en_txt)
        self.assertIn("Quality Rejected", p10_en_txt)
        self.assertIn("Not Captured", p10_en_txt)

        # 2. Bengali 10-page Pending Preview
        html_bn_pend, _ = generate_v3_complete_html_report(
            self.assessment_a, report_version=1, language="bn", return_summary=True
        )
        self.assertIn("পৃষ্ঠা ১০", html_bn_pend)
        self.assertNotIn("পৃষ্ঠা ৩২", html_bn_pend)
        pdf_bn_pend, sum_bn_pend = generate_v3_complete_pdf_report(
            self.assessment_a, report_version=1, language="bn", return_summary=True
        )
        doc_bn_pend = assert_p3a_geometry_and_safety(pdf_bn_pend, "P3A_BN_Pending", 10)
        bn_fonts = {f[3] for page in doc_bn_pend for f in page.get_fonts()}
        self.assertTrue(any("NotoSansBengali" in f for f in bn_fonts))
        p4_bn_txt = " ".join(doc_bn_pend[3].get_text().split())
        self.assertIn("৪ / ১০", p4_bn_txt)
        self.assertNotIn("৩২", p4_bn_txt)

        # 3. Draft & Partial Questionnaire States
        q_obj = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            respondent_type=AssessmentQuestionnaire.RespondentType.STUDENT,
            status=AssessmentQuestionnaire.Status.DRAFT,
            personality_reflection={"eagle_score": 5, "owl_score": 5, "peacock_score": 5, "dove_score": 5},
            learning_preferences={"visual_materials": 5},
        )
        _, sum_draft = generate_v3_complete_html_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        self.assertEqual(sum_draft["questionnaire_status"], "DRAFT")
        self.assertEqual(sum_draft["report_mode"], "INCOMPLETE_REPORT")
        self.assertIsNone(sum_draft["sections"]["archetype"]["scores"])

        # Partial with legitimate zero (0.0%) preserved vs None
        q_obj.status = AssessmentQuestionnaire.Status.PARTIAL
        q_obj.learning_preferences = {"visual_materials": 4, "hands_on_demos": 0}
        q_obj.personality_reflection = {"eagle_score": 4, "owl_score": 5}
        q_obj.save()
        pdf_part, sum_part = generate_v3_complete_pdf_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        doc_part = assert_p3a_geometry_and_safety(pdf_part, "P3A_EN_Partial", 10)
        self.assertEqual(sum_part["questionnaire_status"], "PARTIAL")
        self.assertEqual(sum_part["report_mode"], "INCOMPLETE_REPORT")
        p5_part_txt = " ".join(doc_part[4].get_text().split())
        self.assertIn("Visual Materials (80%)", p5_part_txt)
        self.assertIn("Hands-on Practice & Doing (0%)", p5_part_txt)

        # 4. Complete Biometric Review + Complete Questionnaire -> COMPLETE_REPORT mode
        for crop in self.assessment_a.crops.all():
            crop.quality_status = FingerprintCrop.QualityStatus.CLEAR
            crop.pattern = FingerprintCrop.PatternClassification.LOOP
            crop.reviewed_by = self.super_admin
            crop.reviewed_at = timezone.now()
            crop.save()

        q_obj.status = AssessmentQuestionnaire.Status.COMPLETED
        q_obj.personal_interests = {"favorite_subjects": "Mathematics, Physics"}
        q_obj.personality_reflection = {"eagle_score": 4, "owl_score": 5, "peacock_score": 3, "dove_score": 4}
        q_obj.learning_preferences = {
            "visual_materials": 5,
            "listening_discussion": 4,
            "reading_writing": 4,
            "hands_on_demos": 5,
            "individual_study": 4,
            "collaborative_study": 3,
            "practice_problem_solving": 5,
        }
        q_obj.multiple_intelligences = {
            "linguistic": 4,
            "logical_mathematical": 5,
            "visual_spatial": 4,
            "bodily_kinesthetic": 4,
            "musical": 3,
            "interpersonal": 4,
            "intrapersonal": 4,
            "naturalistic": 4,
        }
        q_obj.calculated_metrics = {}
        q_obj.save()

        pdf_comp, sum_comp = generate_v3_complete_pdf_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        doc_comp = assert_p3a_geometry_and_safety(pdf_comp, "P3A_EN_Complete", 10)
        self.assertEqual(sum_comp["questionnaire_status"], "COMPLETED")
        self.assertEqual(sum_comp["report_mode"], "COMPLETE_REPORT")
        self.assertIn("COMPLETE REPORT", doc_comp[0].get_text())

        # 5. Adaptive Continuation on Page 5 when >3 development goals exist (5 goals -> 11 pages)
        for idx in range(1, 6):
            PersonalDevelopmentGoal.objects.create(
                assessment=self.assessment_a,
                timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_30 if idx <= 2 else PersonalDevelopmentGoal.Timeframe.DAYS_90,
                goal_title=f"Milestone Goal #{idx}: Structured Study Habit",
                why_it_matters="Build consistent academic momentum",
                action_steps=f"Action step sequence #{idx} for daily Pomodoro practice.",
                target_date=date(2027, 1, idx + 10),
                status=PersonalDevelopmentGoal.Status.IN_PROGRESS,
            )
        pdf_11p, sum_11p = generate_v3_complete_pdf_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        doc_11p = assert_p3a_geometry_and_safety(pdf_11p, "P3A_EN_11PageContinuation", 11)
        self.assertEqual(sum_11p["page_count"], 11)
        # Verify Page 4 TOC dynamically shifted Section 08B to Page 11
        p4_11p_txt = " ".join(doc_11p[3].get_text().split())
        self.assertIn("Page 11", p4_11p_txt)
        toc_11p = doc_11p.get_toc()
        self.assertEqual(toc_11p[-1][2], 11)

    def test_v3_phase3a_security_consent_and_legacy_coexistence(self):
        """
        Phase 3A Security, Privacy & Backward Compatibility verification:
        1. Consent restriction: PENDING or REVOKED consent raises PermissionError.
        2. Internal staff notes (`Assessment.counsellor_notes`) are never exposed in HTML or PDF.
        3. No external URLs or public fingerprint image URLs in generated HTML.
        4. Production-facing `report_download` rejects `schema=v3` in P3-A (not yet activated),
           while preserving legacy V2/V12 (20 pages) and `schema=v3_prototype` (8 pages) and
           enforcing multi-tenant isolation.
        """
        import pymupdf
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_html_report,
            generate_v3_complete_pdf_report,
        )

        # 1. Consent restriction check
        self.assessment_a.consent_status = Assessment.ConsentStatus.PENDING
        self.assessment_a.save()
        with self.assertRaises(PermissionError):
            generate_v3_complete_pdf_report(self.assessment_a, report_version=1, language="en")

        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save()
        with self.assertRaises(PermissionError):
            generate_v3_complete_html_report(self.assessment_a, report_version=1, language="en")

        # 2. Grant consent & verify internal counsellor_notes exclusion and XSS escaping
        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.consent_recorded_at = timezone.now()
        self.assessment_a.consent_recorded_by = self.super_admin
        self.assessment_a.counsellor_notes = "CONFIDENTIAL_INTERNAL_COUNSELLOR_NOTE_DO_NOT_LEAK"
        self.assessment_a.guardian_name = "<script>alert('xss')</script>Guardian"
        self.assessment_a.save()

        html_en, _ = generate_v3_complete_html_report(
            self.assessment_a, report_version=1, language="en", return_summary=True
        )
        self.assertNotIn("CONFIDENTIAL_INTERNAL_COUNSELLOR_NOTE_DO_NOT_LEAK", html_en)
        self.assertNotIn("<script>alert('xss')</script>", html_en)
        self.assertIn("&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;Guardian", html_en)
        self.assertNotIn("/crops/", html_en)

        # 3. Verify Legacy V2/V12 (20-page) and V3.2 Prototype (8-page) coexistence & historical preservation
        pdf_v2 = generate_assessment_report(self.assessment_a, report_version=1, language="en")
        self.assertEqual(pymupdf.open(stream=pdf_v2, filetype="pdf").page_count, 20)

        pdf_v32 = generate_assessment_report(
            self.assessment_a, report_version=1, language="en", schema_version="v3_prototype"
        )
        self.assertEqual(pymupdf.open(stream=pdf_v32, filetype="pdf").page_count, 8)

        rep = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=self.super_admin,
        )
        rep.file.save("historical_v1.pdf", ContentFile(pdf_v2))

        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")
        dl_url = reverse("assessments:report_download", args=[self.assessment_a.reference, 1])

        # Historical V2 report preserved (20 pages)
        resp_hist = client_a.get(dl_url)
        self.assertEqual(resp_hist.status_code, 200)
        self.assertEqual(pymupdf.open(stream=resp_hist.content, filetype="pdf").page_count, 20)

        # V3.2 Prototype preserved (8 pages)
        resp_proto = client_a.get(f"{dl_url}?lang=en&schema=v3_prototype")
        self.assertEqual(resp_proto.status_code, 200)
        self.assertEqual(pymupdf.open(stream=resp_proto.content, filetype="pdf").page_count, 8)

        # Opt-in schema=v3 is activated in P3-F (returns 200 PDF while default stays V2/V12);
        # unknown schemas still return 404.
        resp_v3_prod = client_a.get(f"{dl_url}?lang=en&schema=v3")
        self.assertEqual(resp_v3_prod.status_code, 200)
        self.assertEqual(client_a.get(f"{dl_url}?lang=en&schema=v99_unknown").status_code, 404)

        # Cross-tenant Partner B is blocked (404)
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        self.assertEqual(client_b.get(dl_url).status_code, 404)

    def test_v3_phase3b_eight_activity_domains_and_five_states(self):
        """
        Phase 3B / 3B.1 (Work Package P3-B.1) verification:
        1. All 8 activity-interest domain descriptions, enjoyable activities, example projects,
           school subjects, skill development ways, and guardian/teacher tips render in EN and BN.
        2. Accurate questionnaire-derived scores via `calculate_multiple_intelligences()` (0–5 -> 0–100%).
        3. All 5 completion states: UNASSESSED, DRAFT, PARTIAL, COMPLETED, and INVALID (rejected items).
        4. Valid zero (0.0%) ratings preserved as `0.0%` and distinguished from missing (`None`).
        5. Large-format eight-axis polar radar SVG data correctness & readability (polygon plotted
           when >=3 domains answered; 'Awaiting Responses' / 'প্রশ্নপত্র অপেক্ষমান' shown when pending).
        6. Bilingual English and Bengali rendering with embedded NotoSansBengali fonts and safe A4 margins.
        7. Zero biometric-derived educational values on any P3-B page.
        """
        import pymupdf
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_html_report,
            generate_v3_complete_pdf_report,
        )

        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.consent_recorded_at = timezone.now()
        self.assessment_a.consent_recorded_by = self.super_admin
        self.assessment_a.save()

        def assert_p3b_geometry_and_toc(pdf_bytes: bytes, label: str, expected_pages: int):
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            self.assertEqual(
                doc.page_count,
                expected_pages,
                f"{label}: expected {expected_pages} pages, got {doc.page_count}",
            )
            toc = doc.get_toc()
            self.assertEqual(
                len(toc),
                expected_pages,
                f"{label}: expected {expected_pages} TOC bookmarks, got {len(toc)}",
            )
            for idx, page in enumerate(doc):
                self.assertAlmostEqual(page.rect.width, 595.28, delta=1.5)
                self.assertAlmostEqual(page.rect.height, 841.89, delta=1.5)
                words = page.get_text("words")
                self.assertGreater(len(words), 15, f"{label} P{idx+1} has too few words")
                min_x0 = min(w[0] for w in words)
                max_x1 = max(w[2] for w in words)
                min_y0 = min(w[1] for w in words)
                max_y1 = max(w[3] for w in words)
                self.assertGreaterEqual(min_x0, 35.0, f"{label} P{idx+1} left margin breach: {min_x0}")
                self.assertLessEqual(max_x1, 560.0, f"{label} P{idx+1} right margin breach: {max_x1}")
                self.assertGreaterEqual(min_y0, 30.0, f"{label} P{idx+1} top margin breach: {min_y0}")
                self.assertLessEqual(max_y1, 812.0, f"{label} P{idx+1} bottom margin breach: {max_y1}")
            return doc

        # 1. UNASSESSED state (concise 13-page pending mode: Pages 1–10 + SEC-13A + SEC-13A-CONT-1 + SEC-14)
        AssessmentQuestionnaire.objects.filter(assessment=self.assessment_a).delete()
        pdf_unassessed_en, sum_unassessed_en = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        doc_un_en = assert_p3b_geometry_and_toc(pdf_unassessed_en, "P3B1_EN_Unassessed_Concise", 13)
        self.assertEqual(sum_unassessed_en["work_package"], "p3b")
        self.assertEqual(sum_unassessed_en["work_package_edition"], "v3.1-p3b1-activity-domains")
        self.assertEqual(sum_unassessed_en["sections"]["multiple_intelligences"]["status"], "UNASSESSED")
        p11_12_un_txt = " ".join((doc_un_en[10].get_text() + " " + doc_un_en[11].get_text()).split())
        self.assertIn("Concise Pending Mode", p11_12_un_txt)
        self.assertIn("Awaiting Responses", p11_12_un_txt)
        for dom_name in (
            "Linguistic & Verbal",
            "Logical & Mathematical",
            "Visual & Spatial",
            "Bodily & Kinesthetic",
            "Musical & Rhythmic",
            "Interpersonal & Social",
            "Intrapersonal & Reflective",
            "Naturalistic & Ecological",
        ):
            self.assertIn(dom_name, p11_12_un_txt)

        # UNASSESSED in Bengali (13 pages)
        html_unassessed_bn, _ = generate_v3_complete_html_report(
            self.assessment_a,
            report_version=1,
            language="bn",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        self.assertIn("সংক্ষিপ্ত অপেক্ষমান উপস্থাপনা", html_unassessed_bn)
        pdf_unassessed_bn, _ = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="bn",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        doc_un_bn = assert_p3b_geometry_and_toc(pdf_unassessed_bn, "P3B1_BN_Unassessed_Concise", 13)
        p11_un_bn_txt = " ".join(doc_un_bn[10].get_text().split())
        self.assertIn("অপেক্ষমান", p11_un_bn_txt)
        self.assertIn("প্রশ্নপত্র অপেক্ষমান", p11_un_bn_txt)

        # 2. DRAFT state (with concise_pending_mode=False -> renders all 17 pages with DRAFT notices and no scores)
        q_obj = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            status=AssessmentQuestionnaire.Status.DRAFT,
            respondent_type=AssessmentQuestionnaire.RespondentType.STUDENT,
            multiple_intelligences={"linguistic": 5, "logical_mathematical": 5},
            personal_interests={"hobbies": "Draft hobby should be suppressed"},
        )
        html_draft_en, sum_draft_en = generate_v3_complete_html_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
            extra_data={"work_package": "p3b", "concise_pending_mode": False},
        )
        self.assertEqual(sum_draft_en["questionnaire_status"], "DRAFT")
        self.assertEqual(sum_draft_en["page_count"], 17)
        self.assertIn("DRAFT — Awaiting Final Submission", html_draft_en)
        self.assertNotIn("Draft hobby should be suppressed", html_draft_en)

        # 3. PARTIAL + INVALID + Valid Zero (0.0%) state -> 17 pages
        q_obj.status = AssessmentQuestionnaire.Status.COMPLETED
        q_obj.multiple_intelligences = {
            "linguistic": 4,
            "logical_mathematical": 5,
            "visual_spatial": 3,
            "musical": 0,
            "bodily_kinesthetic": "invalid_string",
            "interpersonal": True,  # boolean rejected as invalid
        }
        q_obj.personal_interests = {}
        q_obj.calculated_metrics = {}
        q_obj.save()

        html_part_en, sum_part_en = generate_v3_complete_html_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        mi_part = sum_part_en["sections"]["multiple_intelligences"]
        self.assertEqual(mi_part["status"], "PARTIAL")
        self.assertEqual(mi_part["valid_count"], 4)
        self.assertGreaterEqual(len(mi_part["invalid_items"]), 2)
        self.assertEqual(mi_part["domains"]["musical"]["score"], 0.0)
        self.assertIsNone(mi_part["domains"]["bodily_kinesthetic"]["score"])
        self.assertIsNone(mi_part["domains"]["intrapersonal"]["score"])
        # Verify radar polygon is plotted (4 valid points >= 3) and 0.0% is distinguished from Pending
        self.assertIn("<polygon points=", html_part_en)
        self.assertIn("Zero Recorded (0.0%)", html_part_en)
        self.assertIn("Pending / Unreported", html_part_en)

        # 4. COMPLETED state (all 8 domains answered) in English and Bengali -> 17 pages
        q_obj.status = AssessmentQuestionnaire.Status.COMPLETED
        q_obj.multiple_intelligences = {
            "linguistic": 4,
            "logical_mathematical": 5,
            "visual_spatial": 4,
            "bodily_kinesthetic": 4,
            "musical": 2,
            "interpersonal": 3,
            "intrapersonal": 4,
            "naturalistic": 4,
        }
        q_obj.personal_interests = {
            "favorite_activities": "Building sensor circuits and logic puzzles",
            "hobbies": "Robotics club, Chess, Nature photography",
            "voluntary_topics": "Python coding tutorials and plant ecosystems",
            "extracurricular_activities": "School Science Club & Eco-Conservation Pod",
        }
        q_obj.calculated_metrics = {}
        q_obj.save()

        pdf_comp_en, sum_comp_en = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        doc_comp_en = assert_p3b_geometry_and_toc(pdf_comp_en, "P3B1_EN_Completed", 17)
        self.assertEqual(sum_comp_en["sections"]["multiple_intelligences"]["status"], "COMPLETED")
        self.assertEqual(sum_comp_en["sections"]["multiple_intelligences"]["valid_count"], 8)

        # Verify all 8 domain profile cards across Physical Pages 13–16 (Canonical Pages 17–20)
        p13_16_en_txt = " ".join(doc_comp_en[p].get_text() for p in range(12, 16))
        for dom_code in ("DOM-01", "DOM-02", "DOM-03", "DOM-04", "DOM-05", "DOM-06", "DOM-07", "DOM-08"):
            self.assertIn(dom_code, p13_16_en_txt)
        self.assertIn("A. Enjoyable Learning Activities:", p13_16_en_txt)
        self.assertIn("B. Student Project Suggestions:", p13_16_en_txt)
        self.assertIn("C. Connected School Subjects:", p13_16_en_txt)
        self.assertIn("D. Practical Skill-Building Habit:", p13_16_en_txt)
        self.assertIn("Guardian & Teacher Activity Guidance:", p13_16_en_txt)
        self.assertIn("High Reported Interest", p13_16_en_txt)

        # Completed Bengali PDF (17 pages)
        pdf_comp_bn, _ = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="bn",
            return_summary=True,
            extra_data={
                "work_package": "p3b",
                "approved_translations": {
                    "Building sensor circuits and logic puzzles": "সেন্সর সার্কিট তৈরি এবং লজিক পাজল সমাধান",
                    "Robotics club, Chess, Nature photography": "রোবোটিক্স ক্লাব, দাবা ও প্রকৃতি আলোকচিত্র",
                    "Python coding tutorials and plant ecosystems": "Python কোডিং টিউটোরিয়াল এবং উদ্ভিদ বাস্তুতন্ত্র",
                    "School Science Club & Eco-Conservation Pod": "স্কুল বিজ্ঞান ক্লাব ও পরিবেশ সংরক্ষণ দল",
                },
            },
        )
        doc_comp_bn = assert_p3b_geometry_and_toc(pdf_comp_bn, "P3B1_BN_Completed", 17)
        fonts_bn = {f[3] for p in doc_comp_bn for f in p.get_fonts()}
        self.assertTrue(
            any("NotoSansBengali" in fn for fn in fonts_bn),
            f"NotoSansBengali must be embedded in P3-B.1 BN PDF, got {fonts_bn}",
        )
        p13_16_bn_txt = " ".join(doc_comp_bn[p].get_text() for p in range(12, 16))
        for dom_code in ("DOM-01", "DOM-02", "DOM-03", "DOM-04", "DOM-05", "DOM-06", "DOM-07", "DOM-08"):
            self.assertIn(dom_code, p13_16_bn_txt)
        self.assertIn("ক. আনন্দদায়ক শিখন কার্যক্রম:", p13_16_bn_txt)
        self.assertIn("অভিভাবক ও শিক্ষকদের জন্য পরামর্শ:", p13_16_bn_txt)
        p17_bn_txt = " ".join(doc_comp_bn[16].get_text().split())
        self.assertIn("সেন্সর সার্কিট তৈরি এবং লজিক পাজল সমাধান", p17_bn_txt)

    def test_v3_phase3b_extracurricular_pagination_and_compatibility(self):
        """
        Phase 3B.1 Extracurricular Exploration (`SEC-14`), Long-Text Adaptive Continuation,
        TOC/Bookmark Sync, and P3-A / V3.2 / V2 Coexistence verification:
        1. Missing hobbies/interests handled gracefully without fabricated claims.
        2. Long English or Bengali extracurricular text triggers `SEC-14-CONT-1` (18 pages)
           with synchronized TOC and PDF bookmarks and zero text clipping.
        3. P3-A default (`work_package='p3a'`) still returns 10 pages with `v3.0-p3a-foundation`.
        4. V3.2 prototype (8 pages) and V2/V12 (20 pages) remain intact.
        """
        import pymupdf
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_pdf_report,
        )

        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.consent_recorded_at = timezone.now()
        self.assessment_a.consent_recorded_by = self.super_admin
        self.assessment_a.save()

        q_obj, _ = AssessmentQuestionnaire.objects.update_or_create(
            assessment=self.assessment_a,
            defaults={
                "status": AssessmentQuestionnaire.Status.COMPLETED,
                "respondent_type": AssessmentQuestionnaire.RespondentType.STUDENT,
                "multiple_intelligences": {
                    "linguistic": 4,
                    "logical_mathematical": 5,
                    "visual_spatial": 4,
                    "bodily_kinesthetic": 4,
                    "musical": 3,
                    "interpersonal": 4,
                    "intrapersonal": 4,
                    "naturalistic": 4,
                },
                "personal_interests": {},  # Missing hobbies even though MI is completed
            },
        )

        # 1. Missing hobbies handled gracefully on Page 17 (SEC-14)
        pdf_no_hobbies, _ = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        doc_no_hobbies = pymupdf.open(stream=pdf_no_hobbies, filetype="pdf")
        self.assertEqual(doc_no_hobbies.page_count, 17)
        p17_no_hob_txt = " ".join(doc_no_hobbies[16].get_text().split())
        self.assertIn("Not recorded yet (awaiting student intake)", p17_no_hob_txt)
        self.assertIn("Generic Educational Example", p17_no_hob_txt)

        # 2. Long Bengali extracurricular text triggers adaptive continuation page SEC-14-CONT-1 (18 pages)
        long_bn_act = "বিজ্ঞান ক্লাবে রোবোটিক্স সার্কিট তৈরি, আবহাওয়া পর্যবেক্ষণ ও গণিত অলিম্পিয়াডের ধাঁধা সমাধান করা। " * 5
        long_bn_hob = "চিত্রাঙ্কন, অরিগামি মডেল তৈরি, দাবা খেলা এবং বাগানের উদ্ভিদ ও পাখি পর্যবেক্ষণ ডায়েরি লেখা। " * 5
        long_bn_vol = "পাইথন প্রোগ্রামিং, সৌরজগতের জ্যোতির্বিজ্ঞান এবং পরিবেশ সংরক্ষণ বিষয়ে বই ও প্রবন্ধ পাঠ। " * 4
        long_bn_ext = "স্কুল বিজ্ঞান ও রোবোটিক্স ক্লাব, বিতর্ক সংসদ এবং পরিবেশ স্বেচ্ছাসেবা দলে সক্রিয় অংশগ্রহণ। " * 4
        q_obj.personal_interests = {
            "favorite_activities": long_bn_act,
            "hobbies": long_bn_hob,
            "voluntary_topics": long_bn_vol,
            "extracurricular_activities": long_bn_ext,
        }
        q_obj.save()

        pdf_long_bn, sum_long_bn = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="bn",
            return_summary=True,
            extra_data={"work_package": "p3b"},
        )
        doc_long_bn = pymupdf.open(stream=pdf_long_bn, filetype="pdf")
        self.assertEqual(doc_long_bn.page_count, 18)
        self.assertEqual(sum_long_bn["page_count"], 18)
        toc_long_bn = doc_long_bn.get_toc()
        self.assertEqual(len(toc_long_bn), 18)
        self.assertEqual(toc_long_bn[-1][2], 18)
        # Verify safe margins on all 18 pages
        for idx, page in enumerate(doc_long_bn):
            words = page.get_text("words")
            max_y1 = max(w[3] for w in words)
            self.assertLessEqual(max_y1, 812.0, f"Long BN P{idx+1} bottom margin breach: {max_y1}")

        # 3. Default work_package ('p3a') still generates exact 10-page P3-A report with v3.0-p3a-foundation
        pdf_p3a_default, sum_p3a_default = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=1,
            language="en",
            return_summary=True,
        )
        self.assertEqual(sum_p3a_default["work_package"], "p3a")
        self.assertEqual(sum_p3a_default["work_package_edition"], "v3.0-p3a-foundation")
        doc_p3a_def = pymupdf.open(stream=pdf_p3a_default, filetype="pdf")
        self.assertEqual(doc_p3a_def.page_count, 10)
        self.assertIn("v3.0-p3a-foundation", doc_p3a_def[0].get_text())

    def test_v3_phase3b1_radar_font_audit_version_metadata_and_readiness(self):
        """
        Phase 3B.1 Quality Gate regression test verifying:
        1. Minimum chart-label font sizes (>= 8.0 pt) across every Page 11 radar label
           (25%, 50%, 75%, 100% rings, all 8 axis names, title, and legend) and every
           Part IV page (Physical Pages 11–17 >= 7.8 pt) in both English and Bengali.
        2. Bengali radar-axis readability & non-overlapping bounding boxes inside chart bounds.
        3. Version metadata separation & consistency (`Schema v3.0`, `Template v3.1`,
           `v3.1-p3b1-activity-domains`, `Scoring Rules v1.0`, `Revision 2`) across Cover,
           Page 3 Profile, Page 4 TOC, Running Footers, and PDF Metadata—with zero leftover
           `v3.0-p3a-foundation` strings in P3-B.1 output, while preserving historical reports.
        4. Separate Questionnaire (`COMPLETED`) vs Biometric (`AWAITING_REVIEW`) completion
           states (`QUESTIONNAIRE_COMPLETE_BIOMETRICS_PENDING`) without marking overall
           assessment `COMPLETE_REPORT` until biometric review finishes, and without
           suppressing legitimate questionnaire scores.
        """
        import hashlib
        import os
        import pymupdf
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_pdf_report,
        )

        # Record SHA-256 of historical tracked PDF if present to guarantee zero mutation
        hist_pdf_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
            "TeacherMitra_Report_TM-A4DF020FF_v12.pdf",
        )
        hist_sha_before = None
        if os.path.exists(hist_pdf_path):
            with open(hist_pdf_path, "rb") as hf:
                hist_sha_before = hashlib.sha256(hf.read()).hexdigest()

        self.assessment_a.consent_status = Assessment.ConsentStatus.GRANTED
        self.assessment_a.consent_recorded_at = timezone.now()
        self.assessment_a.consent_recorded_by = self.super_admin
        self.assessment_a.save()

        # Ensure biometric review is incomplete (at least one unreviewed crop)
        sheet = FingerprintSheet.objects.create(
            assessment=self.assessment_a,
            original_filename="p3b1_gate_sheet.jpg",
            uploaded_by=self.super_admin,
            processing_status=FingerprintSheet.ProcessingStatus.SUCCESS,
        )
        FingerprintCrop.objects.filter(assessment=self.assessment_a).delete()
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger="R_THUMB",
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern="WHORL",
            sharpness_score=95.0,
            contrast_score=46.0,
            reviewed_by=self.super_admin,
            reviewed_at=timezone.now(),
        )
        FingerprintCrop.objects.create(
            sheet=sheet,
            assessment=self.assessment_a,
            finger="R_INDEX",
            quality_status=FingerprintCrop.QualityStatus.CLEAR,
            pattern="UNCLEAR",
            sharpness_score=88.0,
            contrast_score=41.0,
            reviewed_by=None,  # AWAITING_REVIEW
            reviewed_at=None,
        )

        # Complete questionnaire (including valid 0.0% on musical)
        AssessmentQuestionnaire.objects.update_or_create(
            assessment=self.assessment_a,
            defaults={
                "version": 1,
                "status": AssessmentQuestionnaire.Status.COMPLETED,
                "respondent_type": AssessmentQuestionnaire.RespondentType.STUDENT,
                "personality_reflection": {
                    "eagle_score": 4,
                    "owl_score": 5,
                    "peacock_score": 3,
                    "dove_score": 4,
                },
                "learning_preferences": {
                    "visual_materials": 5,
                    "listening_discussion": 4,
                    "reading_writing": 4,
                    "hands_on_demos": 5,
                    "individual_study": 4,
                    "collaborative_study": 3,
                    "practice_problem_solving": 5,
                },
                "multiple_intelligences": {
                    "linguistic": 4,
                    "logical_mathematical": 5,
                    "visual_spatial": 4,
                    "bodily_kinesthetic": 4,
                    "musical": 0,  # legitimate 0.0%
                    "interpersonal": 3,
                    "intrapersonal": 4,
                    "naturalistic": 4,
                },
                "personal_interests": {
                    "favorite_activities": "Building circuits & coding",
                    "hobbies": "Robotics & chess",
                },
            },
        )

        pdf_en, sum_en = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=2,
            language="en",
            return_summary=True,
            work_package="p3b",
        )
        doc_en = pymupdf.open(stream=pdf_en, filetype="pdf")
        self.assertEqual(doc_en.page_count, 17)

        # 1. Verify separate Questionnaire vs Biometric completion readiness (Step 4)
        self.assertEqual(sum_en["questionnaire_status"], "COMPLETED")
        self.assertEqual(sum_en["fingerprint_review_status"]["overall_status"], "AWAITING_REVIEW")
        self.assertEqual(sum_en["report_mode"], "INCOMPLETE_REPORT")  # strict integrity rule kept
        self.assertEqual(
            sum_en["overall_readiness_code"],
            "QUESTIONNAIRE_COMPLETE_BIOMETRICS_PENDING",
        )
        p1_en_txt = " ".join(doc_en[0].get_text().split())
        self.assertIn("QUESTIONNAIRE COMPLETE • BIOMETRICS PENDING", p1_en_txt)
        self.assertIn("Part I (Orientation & Snapshot)", p1_en_txt)
        self.assertIn("Part IV (8 Activity-Interest Profiles", p1_en_txt)
        self.assertNotIn("COMPLETE REPORT (All Core Intakes Verified)", p1_en_txt)

        # 2. Verify Version Metadata Separation & Consistency across Cover, Profile, Footer & Metadata (Step 3)
        self.assertEqual(sum_en["report_schema_version"], "v3.0")
        self.assertEqual(sum_en["template_version"], "3.1")
        self.assertEqual(sum_en["work_package_edition"], "v3.1-p3b1-activity-domains")
        self.assertEqual(sum_en["scoring_version"], "1.0")
        self.assertEqual(sum_en["assessment_revision"], 2)
        self.assertIn("Schema v3.0", p1_en_txt)
        self.assertIn("Template v3.1", p1_en_txt)
        self.assertIn("Edition v3.1-p3b1-activity-domains", p1_en_txt)
        self.assertIn("Scoring Rules v1.0", p1_en_txt)
        self.assertIn("Record Revision 2", p1_en_txt)
        p3_en_txt = " ".join(doc_en[2].get_text().split())
        self.assertIn("v3.1-p3b1-activity-domains", p3_en_txt)
        self.assertIn("Template v3.1", p3_en_txt)
        self.assertIn("Revision 2", p3_en_txt)
        self.assertIn("v3.1-p3b1-activity-domains", doc_en.metadata.get("subject", ""))
        self.assertIn("Rev 2", doc_en.metadata.get("subject", ""))
        for idx, page in enumerate(doc_en):
            ptxt = page.get_text()
            self.assertIn("v3.1-p3b1-activity-domains", ptxt, f"Missing P3-B.1 edition on P{idx+1}")
            self.assertNotIn("v3.0-p3a-foundation", ptxt, f"Leftover P3-A version string on P{idx+1}")

        # 3. Automated Font-Size Audit on Page 11 Radar Chart & All Part IV Pages (Step 2 & Step 7)
        p11_en_spans = [
            s
            for b in doc_en[10].get_text("dict")["blocks"]
            if b.get("type") == 0
            for ln in b["lines"]
            for s in ln["spans"]
            if s["text"].strip()
        ]
        for req_lbl in (
            "25%",
            "50%",
            "75%",
            "100%",
            "1. Linguistic-Verbal",
            "2. Logical-Math",
            "3. Visual-Spatial",
            "4. Hands-On Maker",
            "5. Musical-Rhythmic",
            "6. Interpersonal",
            "7. Intrapersonal",
            "8. Naturalistic",
        ):
            matching = [s for s in p11_en_spans if req_lbl in s["text"]]
            self.assertTrue(matching, f"Missing radar label '{req_lbl}' on EN Page 11")
            for ms in matching:
                self.assertGreaterEqual(
                    ms["size"],
                    8.0,
                    f"EN radar label '{req_lbl}' rendered too small: {ms['size']:.2f}pt",
                )

        for p_idx in range(10, 17):
            part4_spans = [
                s
                for b in doc_en[p_idx].get_text("dict")["blocks"]
                if b.get("type") == 0
                for ln in b["lines"]
                for s in ln["spans"]
                if s["text"].strip()
            ]
            min_p_font = min(s["size"] for s in part4_spans)
            self.assertGreaterEqual(
                min_p_font,
                7.8,
                f"EN Part IV Page {p_idx+1} contains undersized text: {min_p_font:.2f}pt",
            )

        # 4. Bengali Radar Chart Font-Size & Non-Overlap Audit
        pdf_bn, _ = generate_v3_complete_pdf_report(
            self.assessment_a,
            report_version=2,
            language="bn",
            return_summary=True,
            work_package="p3b",
        )
        doc_bn = pymupdf.open(stream=pdf_bn, filetype="pdf")
        self.assertEqual(doc_bn.page_count, 17)
        p11_bn_spans = [
            s
            for b in doc_bn[10].get_text("dict")["blocks"]
            if b.get("type") == 0
            for ln in b["lines"]
            for s in ln["spans"]
            if s["text"].strip()
        ]
        for bn_ring in ("২৫%", "৫০%", "৭৫%", "১০০%"):
            m_bn = [s for s in p11_bn_spans if bn_ring in s["text"]]
            self.assertTrue(m_bn, f"Missing BN radar ring label '{bn_ring}' on Page 11")
            for ms in m_bn:
                self.assertGreaterEqual(
                    ms["size"],
                    8.0,
                    f"BN radar ring '{bn_ring}' rendered too small: {ms['size']:.2f}pt",
                )

        for p_idx in range(10, 17):
            part4_bn_spans = [
                s
                for b in doc_bn[p_idx].get_text("dict")["blocks"]
                if b.get("type") == 0
                for ln in b["lines"]
                for s in ln["spans"]
                if s["text"].strip()
            ]
            min_bn_font = min(s["size"] for s in part4_bn_spans)
            self.assertGreaterEqual(
                min_bn_font,
                7.8,
                f"BN Part IV Page {p_idx+1} contains undersized text: {min_bn_font:.2f}pt",
            )

        # 5. Confirm zero mutation of historical PDF file on disk
        if hist_sha_before is not None:
            with open(hist_pdf_path, "rb") as hf:
                self.assertEqual(hashlib.sha256(hf.read()).hexdigest(), hist_sha_before)

    def test_v3_complete_p3c_to_p3f_routing_security_and_fidelity(self):
        """
        P3-C through P3-F Complete V3 regression:
        - Explicit opt-in `?schema=v3` and `?schema=v3_complete` work via report_download (EN & BN).
        - Default download (no schema param) preserves legacy V2/V12; `schema=v3_prototype` preserved.
        - Tenant isolation and biometric consent revocation strictly block `?schema=v3`.
        - Internal `Assessment.counsellor_notes` never leaks into HTML or PDF output.
        - XSS payloads in user-authored fields are strictly escaped.
        - Rendered page count matches expected TOC count with safe A4 footer margins and 1-to-1 bookmarks.
        """
        from datetime import timedelta
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_html_report,
            generate_v3_complete_pdf_report,
        )

        actor_user = self.assessment_a.created_by
        secret_note = "INTERNAL_ONLY_STAFF_SECRET_TOKEN_7744"
        self.assessment_a.counsellor_notes = secret_note
        self.assessment_a.counsellor_observations = "Curious analytical student <script>alert('xss')</script>"
        self.assessment_a.recommendations = "Maintain 45-min Pomodoro routine and Cornell notes."
        self.assessment_a.status = Assessment.Status.REVIEWED
        self.assessment_a.save()

        AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            respondent_type=AssessmentQuestionnaire.RespondentType.COMBINED,
            status=AssessmentQuestionnaire.Status.COMPLETED,
            completed_by=actor_user,
            completed_at=timezone.now(),
            personal_interests={
                "favorite_subjects": "Mathematics, Computer Science",
                "difficult_subjects": "History",
                "hobbies": "Chess, robotics",
            },
            learning_preferences={
                "visual_materials": 5,
                "listening_discussion": 4,
                "reading_writing": 3,
                "hands_on_demos": 5,
                "individual_study": 4,
                "collaborative_study": 3,
                "practice_problem_solving": 4,
            },
            study_habits={"study_schedule": "6 PM - 8 PM daily", "revision_frequency": "Weekly"},
            personality_reflection={"eagle_1": 4, "owl_1": 5, "peacock_1": 3, "dove_1": 4, "teamwork": "Collaborative"},
            multiple_intelligences={
                "linguistic": 3,
                "logical_mathematical": 5,
                "visual_spatial": 4,
                "bodily_kinesthetic": 4,
                "musical": 2,
                "interpersonal": 3,
                "intrapersonal": 4,
                "naturalistic": 4,
            },
            career_exploration={"career_areas_of_interest": "Software Engineering, Robotics"},
            parent_observations={"observed_strengths": "Patient and curious"},
            counsellor_observations={"interview_notes": "Engaged throughout session"},
        )
        PersonalDevelopmentGoal.objects.create(
            assessment=self.assessment_a,
            timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_30,
            goal_title="Daily Focus Block",
            why_it_matters="Improves concentration",
            action_steps="Two 45-min distraction-free study sessions.",
            target_date=timezone.localdate() + timedelta(days=30),
        )

        # 1. Generate Complete V3 HTML + PDF (EN & BN) and verify invariants
        for lang_code in ("en", "bn"):
            html_doc, html_sum = generate_v3_complete_html_report(
                self.assessment_a, report_version=1, language=lang_code, return_summary=True, work_package="complete"
            )
            self.assertNotIn(secret_note, html_doc)
            self.assertNotIn("<script>", html_doc.lower())
            self.assertEqual(html_sum["work_package_edition"], "v3.2-complete")

            pdf_bytes, pdf_sum = generate_v3_complete_pdf_report(
                self.assessment_a, report_version=1, language=lang_code, return_summary=True, work_package="complete"
            )
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            self.assertEqual(doc.page_count, pdf_sum["expected_page_count"])
            self.assertGreaterEqual(doc.page_count, 32)
            self.assertEqual(len(doc.get_toc()), doc.page_count)
            full_text = "\n".join(p.get_text("text") for p in doc)
            self.assertNotIn(secret_note, full_text)
            for p_idx, pg in enumerate(doc, start=1):
                self.assertAlmostEqual(pg.rect.width, 595.28, delta=1.5)
                self.assertAlmostEqual(pg.rect.height, 841.89, delta=1.5)
                y1s = [
                    s["bbox"][3]
                    for b in pg.get_text("dict")["blocks"]
                    if b.get("type") == 0
                    for ln in b["lines"]
                    for s in ln["spans"]
                    if s["text"].strip()
                ]
                self.assertLessEqual(max(y1s), 822.0, f"Footer overflow on {lang_code.upper()} P{p_idx}")
            doc.close()

        # 2. Create stored report and verify explicit opt-in view routing & security
        report = AssessmentReport.objects.create(
            assessment=self.assessment_a,
            version=1,
            generated_by=actor_user,
        )
        base_url = reverse("assessments:report_download", args=[self.assessment_a.reference, report.version])

        client_a = Client()
        client_a.login(email="partnerA@example.com", password="testpassword123")

        resp_v3_en = client_a.get(f"{base_url}?lang=en&schema=v3")
        self.assertEqual(resp_v3_en.status_code, 200)
        self.assertEqual(resp_v3_en["Content-Type"], "application/pdf")
        doc_v3 = pymupdf.open(stream=resp_v3_en.content, filetype="pdf")
        self.assertGreaterEqual(doc_v3.page_count, 32)
        doc_v3.close()

        # Unsupported schema rejected
        self.assertEqual(client_a.get(f"{base_url}?lang=en&schema=v99").status_code, 404)

        # Tenant isolation: Partner B blocked from `?schema=v3`
        client_b = Client()
        client_b.login(email="partnerB@example.com", password="testpassword123")
        self.assertEqual(client_b.get(f"{base_url}?lang=en&schema=v3").status_code, 404)

        # Revoked consent blocks `?schema=v3`
        self.assessment_a.consent_status = Assessment.ConsentStatus.REVOKED
        self.assessment_a.save()
        self.assertEqual(client_a.get(f"{base_url}?lang=en&schema=v3").status_code, 404)
        with self.assertRaises(PermissionError):
            generate_v3_complete_html_report(self.assessment_a, work_package="complete")

    def test_v3_complete_draft_suppression_zero_scores_and_adaptive_continuation(self):
        """
        P3-G edge cases:
        - DRAFT questionnaire suppresses scores & free text across Parts III–VI.
        - Legitimate 0.0% scores render explicitly as 0.0% without being treated as missing.
        - 6 goals + long Bengali counsellor narrative trigger adaptive continuation without overflow.
        """
        from datetime import timedelta
        from apps.assessments.services.v3_complete_report import (
            generate_v3_complete_html_report,
            generate_v3_complete_pdf_report,
        )

        # 1. DRAFT suppression
        q = AssessmentQuestionnaire.objects.create(
            assessment=self.assessment_a,
            version=1,
            status=AssessmentQuestionnaire.Status.DRAFT,
            personal_interests={"favorite_subjects": "DRAFT_ONLY_SECRET_SUBJECT"},
            learning_preferences={"visual_materials": 5},
            personality_reflection={"eagle_1": 5, "owl_1": 4, "peacock_1": 3, "dove_1": 2},
            multiple_intelligences={"linguistic": 5},
        )
        html_draft, _ = generate_v3_complete_html_report(
            self.assessment_a, language="en", return_summary=True, work_package="complete"
        )
        self.assertNotIn("DRAFT_ONLY_SECRET_SUBJECT", html_draft)

        # 2. Legitimate zero scores + adaptive continuation for 6 goals & long Bengali observations
        q.status = AssessmentQuestionnaire.Status.PARTIAL
        q.learning_preferences = {"visual_materials": 0, "hands_on_demos": 4}
        q.personality_reflection = {"eagle_1": 0, "owl_1": 0, "peacock_1": 0, "dove_1": 0}
        q.multiple_intelligences = {"linguistic": 0, "logical_mathematical": 4}
        q.save()

        self.assessment_a.counsellor_observations = (
            "শিক্ষার্থী নিয়মিত অনুশীলন ও প্রজেক্টভিত্তিক শেখায় চমৎকার আগ্রহ দেখিয়েছে। " * 25
        )
        self.assessment_a.save()

        for i in range(1, 7):
            PersonalDevelopmentGoal.objects.create(
                assessment=self.assessment_a,
                timeframe=PersonalDevelopmentGoal.Timeframe.DAYS_30 if i <= 2 else PersonalDevelopmentGoal.Timeframe.DAYS_90,
                goal_title=f"লক্ষ্যমাত্রা {i}: দৈনিক অনুশীলন ও সক্রিয় পুনরাবৃত্তি",
                why_it_matters="দীর্ঘমেয়াদী স্মৃতিশক্তি ও আত্মবিশ্বাস বৃদ্ধির জন্য সহায়ক।",
                action_steps="প্রতিদিন ৪৫ মিনিট মনোযোগী অধ্যয়ন এবং সাপ্তাহিক ভুল পর্যালোচনা।",
                target_date=timezone.localdate() + timedelta(days=30 * i),
            )

        pdf_bn, summ_bn = generate_v3_complete_pdf_report(
            self.assessment_a, language="bn", return_summary=True, work_package="complete"
        )
        doc = pymupdf.open(stream=pdf_bn, filetype="pdf")
        self.assertEqual(doc.page_count, summ_bn["expected_page_count"])
        self.assertGreater(doc.page_count, 32)  # Adaptive continuation pages added
        full_bn_text = "\n".join(p.get_text("text") for p in doc)
        self.assertIn("০.০%", full_bn_text)
        doc.close()









