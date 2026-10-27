import io
from datetime import date
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.partners.models import Partner
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentReport,
    AssessmentAuditEvent,
)
from apps.assessments.services.sheet_generator import generate_printable_sheet
from apps.assessments.services.image_processing import process_fingerprint_sheet
from apps.assessments.services.report_generator import generate_assessment_report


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
        """Generates valid A4 PDF containing disclaimer and reference."""
        pdf_bytes = generate_printable_sheet(self.assessment_a)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertTrue(len(pdf_bytes) > 1000 and pdf_bytes.endswith(b"%%EOF\n"))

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
