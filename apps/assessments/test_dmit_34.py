"""
Comprehensive Verification Suite for the TeacherMitra 34-Page Classic
Illustrated DMIT & Multiple Intelligence Report (`schema=dmit_34`).
"""

import io
import math
import re
from datetime import date, timedelta

import numpy as np
import pymupdf
from django.core.files.base import ContentFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from apps.accounts.models import User
from apps.assessments.models import (
    Assessment,
    AssessmentAuditEvent,
    AssessmentCentre,
    AssessmentQuestionnaire,
    AssessmentReport,
    FingerprintCrop,
    FingerprintSheet,
)
from apps.assessments.services.dmit_34_report import (
    DMIT_34_EDITION_CODE,
    generate_dmit_34_html_report,
    generate_dmit_34_pdf_report,
)
from apps.assessments.services.dmit_34_report.scoring import build_dmit_34_context
from apps.assessments.services.report_generator import generate_assessment_report
from apps.partners.models import Partner


def _make_jpeg(size=(160, 180), color=(235, 240, 248)) -> bytes:
    img = Image.new("RGB", size, color=color)
    draw = ImageDraw.Draw(img)
    for r in range(15, 65, 9):
        draw.ellipse((80 - r, 90 - r, 80 + r, 90 + r), outline=(30, 58, 138), width=2)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def _make_synthetic_fingerprint_jpeg(
    pattern: str = "LOOP",
    freq: float = 0.24,
    angle_deg: float = 18.0,
    phase: float = 0.0,
    size=(180, 216),
    brightness: float = 1.0,
    blur_radius: float = 0.0,
    shift_xy=(0, 0),
    rotate_deg: float = 0.0,
    jpeg_quality: int = 88,
) -> bytes:
    """
    Deterministic synthetic fingerprint ridge generator (concentric whorls,
    slanted ridge loops, or gentle arches) with optional realistic capture
    perturbations (lighting, blur, shift, rotation, JPEG compression).
    """
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx = w * 0.5 + shift_xy[0]
    cy = h * 0.5 + shift_xy[1]
    dx = xx - cx
    dy = yy - cy
    theta = math.radians(angle_deg)
    xr = dx * math.cos(theta) + dy * math.sin(theta)
    yr = -dx * math.sin(theta) + dy * math.cos(theta)

    if pattern == "WHORL":
        r = np.sqrt((xr * 1.05) ** 2 + (yr * 0.88) ** 2)
        wave = np.sin(2.0 * math.pi * freq * r + phase)
    elif pattern == "ARCH":
        arch_y = yr + 0.0065 * (xr ** 2)
        wave = np.sin(2.0 * math.pi * freq * arch_y + phase)
    else:  # LOOP
        loop_field = xr * 0.82 + 0.45 * np.sqrt((xr * 0.6) ** 2 + (yr + 18.0) ** 2)
        wave = np.sin(2.0 * math.pi * freq * loop_field + phase)

    # Oval finger contact mask
    mask = np.clip(1.45 - np.sqrt((dx / (w * 0.42)) ** 2 + (dy / (h * 0.44)) ** 2), 0.0, 1.0)
    gray = 232.0 - mask * (75.0 + 62.0 * wave)
    arr = np.clip(gray, 18, 250).astype(np.uint8)
    img = Image.fromarray(arr, mode="L").convert("RGB")
    if abs(rotate_deg) > 1e-3:
        img = img.rotate(rotate_deg, resample=Image.Resampling.BICUBIC, fillcolor=(236, 236, 236))
    if blur_radius > 0.0:
        img = img.filter(ImageFilter.GaussianBlur(radius=blur_radius))
    if abs(brightness - 1.0) > 1e-3:
        img = ImageEnhance.Brightness(img).enhance(brightness)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=jpeg_quality)
    return buf.getvalue()


@override_settings(SECURE_SSL_REDIRECT=False)
class Dmit34IllustratedReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            email="admin_dmit34@teachermitra.com",
            password="testpassword123",
            name="Admin Counselor",
            role=User.Role.SUPER_ADMIN,
        )
        cls.counsellor = User.objects.create_user(
            email="counsellor_dmit34@teachermitra.com",
            password="testpassword123",
            name="Lead Counselor",
            role=User.Role.COUNSELLOR,
        )
        cls.partner_user_a = User.objects.create_user(
            email="partner_dmit_a@teachermitra.com",
            password="testpassword123",
            name="Partner A",
            role=User.Role.PARTNER,
        )
        cls.partner_a = Partner.objects.create(
            business_name="TeacherMitra Kolkata Hub",
            contact_person="Partner A",
            email="partner_dmit_a@teachermitra.com",
            phone="9830011220",
            user=cls.partner_user_a,
            created_by=cls.admin,
            status=Partner.Status.ACTIVE,
            fingerprint_assessment_enabled=True,
        )
        cls.centre_a = AssessmentCentre.objects.create(
            name="TeacherMitra Kolkata Hub",
            code="TM-CDMITA",
            address="BB-71, Shantipally, Naskarhat",
            city="Kolkata",
            state="West Bengal",
            phone="+91 9051773700",
            partner=cls.partner_a,
        )
        cls.partner_user_b = User.objects.create_user(
            email="partner_dmit_b@teachermitra.com",
            password="testpassword123",
            name="Partner B",
            role=User.Role.PARTNER,
        )
        cls.partner_b = Partner.objects.create(
            business_name="TeacherMitra Durgapur Hub",
            contact_person="Partner B",
            email="partner_dmit_b@teachermitra.com",
            phone="9830011221",
            user=cls.partner_user_b,
            created_by=cls.admin,
            status=Partner.Status.ACTIVE,
            fingerprint_assessment_enabled=True,
        )
        cls.centre_b = AssessmentCentre.objects.create(
            name="TeacherMitra Durgapur Hub",
            code="TM-CDMITB",
            city="Durgapur",
            state="West Bengal",
            partner=cls.partner_b,
        )

    def _build_assessment(self, ref="TM-ADMIT01", full=True, with_ridges=False, consent="GRANTED"):
        a = Assessment.objects.create(
            reference=ref,
            centre=self.centre_a,
            created_by=self.partner_user_a,
            assigned_counsellor=self.counsellor,
            student_name="Ananya Roy",
            date_of_birth=date(2012, 8, 14),
            gender="FEMALE",
            student_phone="+91 9830055566",
            student_address="Salt Lake Sector II, Kolkata 700091",
            guardian_name="Debasis Roy",
            guardian_relationship="Father",
            guardian_phone="+91 9830011122",
            consent_status=consent,
            consent_recorded_at=timezone.now() if consent == "GRANTED" else None,
            consent_recorded_by=self.admin if consent == "GRANTED" else None,
            status=Assessment.Status.REVIEWED if full else Assessment.Status.DRAFT,
            counsellor_observations="Thoughtful, creative, and structured learner.",
            recommendations="Follow 40-min visual mind-mapping sprints and weekend chess/robotics club.",
            counsellor_notes="SECRET_DMIT_INTERNAL_ONLY_991122",
            follow_up_date=date.today() + timedelta(days=30),
        )
        if full:
            a.student_photo.save(f"{ref}_photo.jpg", ContentFile(_make_jpeg((180, 220))), save=True)
            sheet = FingerprintSheet.objects.create(
                assessment=a,
                uploaded_by=self.admin,
                original_filename=f"{ref}_sheet.jpg",
                source_type="SCAN",
                processing_status="SUCCESS",
            )
            jpg = _make_jpeg()
            specs = [
                ("L_THUMB", "WHORL", "W2", 18), ("R_THUMB", "WHORL", "W3.1", 15),
                ("L_INDEX", "LOOP", "RL", 14), ("R_INDEX", "LOOP", "UL", 11),
                ("L_MIDDLE", "LOOP", "RL", 13), ("R_MIDDLE", "LOOP", "UL", 10),
                ("L_RING", "LOOP", "RL", 12), ("R_RING", "LOOP", "UL", 12),
                ("L_LITTLE", "ARCH", "AS", 9), ("R_LITTLE", "LOOP", "UL", 8),
            ]
            for f, pat, st, rc in specs:
                crop = FingerprintCrop.objects.create(
                    assessment=a,
                    sheet=sheet,
                    finger=f,
                    pattern=pat,
                    pattern_subtype=st if with_ridges else "",
                    ridge_count=rc if with_ridges else None,
                    quality_status="CLEAR",
                    sharpness_score=90.0,
                    contrast_score=80.0,
                    reviewed_by=self.admin,
                    reviewed_at=timezone.now(),
                )
                crop.image_file.save(f"{ref}_{f}.jpg", ContentFile(jpg), save=True)

            AssessmentQuestionnaire.objects.create(
                assessment=a,
                version=1,
                status="COMPLETED",
                respondent_type="COMBINED",
                completed_at=timezone.now(),
                personal_interests={
                    "favorite_subjects": "Mathematics, Science, Art",
                    "hobbies": "Chess, Painting, Singing",
                    "extracurricular_activities": "School Science Club",
                },
                learning_preferences={
                    "visual_materials": 5,
                    "listening_discussion": 4,
                    "reading_writing": 4,
                    "hands_on_demos": 4,
                    "individual_study": 5,
                    "collaborative_study": 4,
                    "practice_problem_solving": 5,
                },
                personality_reflection={
                    "eagle_score": 5,
                    "owl_score": 4,
                    "peacock_score": 3,
                    "dove_score": 4,
                },
                multiple_intelligences={
                    "intrapersonal": 5,
                    "interpersonal": 4,
                    "logical_mathematical": 5,
                    "visual_spatial": 4,
                    "bodily_kinesthetic": 4,
                    "linguistic": 4,
                    "musical": 3,
                    "naturalistic": 4,
                },
                career_exploration={
                    "career_areas_of_interest": "Data Analytics, Engineering, Psychology",
                },
            )
        return a

    def test_01_scoring_mathematical_reconciliation_across_all_four_active_modes(self):
        # 1. QUANTITATIVE_RIDGE_PROFILE (manual ridge counts + questionnaire)
        a_ridge = self._build_assessment(ref="TM-ADMITMR", full=True, with_ridges=True)
        # 2. BIOMETRIC_AND_QUESTIONNAIRE_PROFILE (10 classified prints + questionnaire, no manual ridges)
        a_combo = self._build_assessment(ref="TM-ADMITMB", full=True, with_ridges=False)
        # 3. BIOMETRIC_PATTERN_RIDGE_PROFILE (10 classified prints ONLY — no questionnaire, no manual ridges)
        a_bio = self._build_assessment(ref="TM-ADMITMO", full=True, with_ridges=False)
        a_bio.questionnaires.all().delete()
        # 4. STRUCTURED_QUESTIONNAIRE_PROFILE (questionnaire ONLY — no classified prints)
        a_q = self._build_assessment(ref="TM-ADMITMQ", full=True, with_ridges=False)
        a_q.crops.all().delete()

        cases = [
            (a_ridge, "QUANTITATIVE_RIDGE_PROFILE", "DOMINANT"),
            (a_combo, "BIOMETRIC_AND_QUESTIONNAIRE_PROFILE", "DOMINANT"),
            (a_bio, "BIOMETRIC_PATTERN_RIDGE_PROFILE", None),
            (a_q, "STRUCTURED_QUESTIONNAIRE_PROFILE", "DOMINANT"),
        ]
        for a, expected_mode, expected_disc in cases:
            ctx = build_dmit_34_context(a, language="en")
            self.assertEqual(ctx["data_source_mode"], expected_mode)
            self.assertTrue(ctx["has_profile_data"])

            # 10 compartments sum to exactly 100.00%
            comp_sum = round(sum(c["pct"] for c in ctx["compartments"].values()), 2)
            self.assertAlmostEqual(comp_sum, 100.0, places=2)

            # 5 lobe totals sum to exactly 100.00%
            lobe_sum = round(sum(ctx["lobe_totals"].values()), 2)
            self.assertAlmostEqual(lobe_sum, 100.0, places=2)

            # Left + Right brain dominance sum to exactly 100.00%
            self.assertAlmostEqual(ctx["left_brain_pct"] + ctx["right_brain_pct"], 100.0, places=2)

            # 8 MI domains sum to exactly 100.00%
            mi_sum = round(sum(d["pct"] for d in ctx["mi_domains"]), 2)
            self.assertAlmostEqual(mi_sum, 100.0, places=2)

            # 10 Extracurricular scores sum to exactly 100.00%
            extra_sum = round(sum(e["pct"] for e in ctx["extra_items"]), 2)
            self.assertAlmostEqual(extra_sum, 100.0, places=2)

            # 4 Quotients sum to exactly 100.00%
            q_sum = round(sum(q["pct"] for q in ctx["quotients"]), 2)
            self.assertAlmostEqual(q_sum, 100.0, places=2)

            # 3 VAK styles sum to exactly 100.00%
            vak_sum = round(sum(ctx["vak_pcts"].values()), 2)
            self.assertAlmostEqual(vak_sum, 100.0, places=2)

            # 4 Acquiring methods sum to 100%
            acq_sum = sum(r["pct"] for r in ctx["acquiring_rows"])
            self.assertEqual(acq_sum, 100)

            # 17 Career categories populated across all 5 realistic star tiers (1 to 5 stars)
            self.assertEqual(len(ctx["careers"]), 17)
            self.assertEqual({c["stars"] for c in ctx["careers"]}, {1, 2, 3, 4, 5})
            self.assertIn(ctx["primary_disc_key"], ("DOMINANT", "INFLUENTIAL", "COMPLIANT", "STEADY"))
            if expected_disc is not None:
                self.assertEqual(ctx["primary_disc_key"], expected_disc)

    def test_02_full_34page_en_and_bn_pdf_geometry_bookmarks_no_secret_or_third_party_leak(self):
        a = self._build_assessment("TM-ADMIT34", full=True, with_ridges=True)
        for lang in ("en", "bn"):
            html_doc, html_sum = generate_dmit_34_html_report(a, report_version=1, language=lang, return_summary=True)
            self.assertEqual(html_sum["expected_page_count"], 34)
            self.assertEqual(html_sum["work_package_edition"], DMIT_34_EDITION_CODE)
            self.assertNotIn("SECRET_DMIT_INTERNAL_ONLY_991122", html_doc)
            self.assertIsNone(re.search(r'<img[^>]+src=["\']https?://', html_doc, re.IGNORECASE))
            self.assertIsNone(re.search(r'<img[^>]+src=["\']/media/', html_doc, re.IGNORECASE))
            self.assertIn("data:image/jpeg;base64,", html_doc)
            self.assertIn("data:image/png;base64,", html_doc)

            pdf_bytes, summary = generate_dmit_34_pdf_report(a, report_version=1, language=lang, return_summary=True)
            self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
            self.assertEqual(summary["page_count"], 34)

            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            try:
                self.assertEqual(doc.page_count, 34)
                toc = doc.get_toc()
                self.assertEqual(len(toc), 34)
                for idx, (lvl, title, pno) in enumerate(toc, start=1):
                    self.assertEqual(lvl, 1)
                    self.assertTrue(bool(title.strip()))
                    self.assertEqual(pno, idx)

                full_text = []
                fonts = set()
                for p_idx in range(34):
                    page = doc[p_idx]
                    self.assertAlmostEqual(page.rect.width, 595.3, delta=4.0)
                    self.assertAlmostEqual(page.rect.height, 841.9, delta=4.0)
                    txt = page.get_text("text")
                    self.assertGreater(len(txt.strip()), 30, f"Page {p_idx + 1} unexpectedly sparse")
                    full_text.append(txt)
                    for f in page.get_fonts():
                        fonts.add(f[3].lower())

                joined = "\n".join(full_text)
                self.assertNotIn("SECRET_DMIT_INTERNAL_ONLY_991122", joined)
                self.assertIn("TeacherMitra", joined)
                self.assertIn("Ananya Roy", joined)
                self.assertIn("Salt Lake Sector II", joined)
                # Ensure zero third-party branding or offensive reference artifacts
                for banned in ("Excellent Brain", "tapasmaity", "mentally retarded", "Adolf Hitler", "CARTOONADAY"):
                    self.assertNotIn(banned.lower(), joined.lower())
                if lang == "bn":
                    self.assertTrue(any("bengali" in fn for fn in fonts), f"Bengali font missing: {fonts}")
                    self.assertTrue(any("\u0980" <= ch <= "\u09FF" for ch in joined))
            finally:
                doc.close()

    def test_03_pending_incomplete_assessment_renders_34_pages_honestly(self):
        a = self._build_assessment("TM-ADMITINC", full=False)
        pdf_bytes, summary = generate_dmit_34_pdf_report(a, report_version=1, language="en", return_summary=True)
        self.assertEqual(summary["page_count"], 34)
        self.assertEqual(summary["report_mode"], "INCOMPLETE_REPORT")
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        try:
            self.assertEqual(doc.page_count, 34)
            txt = "\n".join(p.get_text("text") for p in doc)
            self.assertIn("Pending", txt)
        finally:
            doc.close()

    def test_04_web_workflow_profile_edit_ridge_review_generation_rbac_and_consent(self):
        a = self._build_assessment("TM-ADMITWEB", full=True, with_ridges=False)
        detail_url = reverse("assessments:detail", args=[a.reference])
        edit_url = reverse("assessments:edit", args=[a.reference])
        review_url = reverse("assessments:review", args=[a.reference])
        gen_url = reverse("assessments:generate_report", args=[a.reference])

        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin_dmit34@teachermitra.com", password="testpassword123"))

        # 1. Edit student profile updates address & phone and logs audit event
        r_edit = admin_client.post(
            edit_url,
            data={
                "student_name": "Ananya Roy",
                "date_of_birth": "2012-08-14",
                "gender": "FEMALE",
                "student_phone": "+91 9830099988",
                "student_address": "New Town Action Area I, Kolkata 700156",
                "guardian_name": "Debasis Roy",
                "guardian_relationship": "Father",
                "guardian_phone": "+91 9830011122",
                "assessment_date": date.today().isoformat(),
                "counsellor_observations": "Updated observation note.",
                "recommendations": "Updated recommendation note.",
            },
        )
        self.assertEqual(r_edit.status_code, 302)
        a.refresh_from_db()
        self.assertEqual(a.student_address, "New Town Action Area I, Kolkata 700156")
        self.assertTrue(AssessmentAuditEvent.objects.filter(assessment=a, action="PROFILE_UPDATED").exists())

        # 2. Review prints saves optional pattern_subtype & ridge_count
        review_payload = {
            "counsellor_observations": "Updated review observation.",
            "recommendations": "Updated review recommendation.",
        }
        for c in a.crops.all():
            review_payload[f"pattern_{c.finger}"] = c.pattern
            review_payload[f"subtype_{c.finger}"] = "W2" if c.pattern == "WHORL" else "UL"
            review_payload[f"ridge_{c.finger}"] = "16"
            review_payload[f"notes_{c.finger}"] = "Verified"
        r_rev = admin_client.post(review_url, data=review_payload)
        self.assertEqual(r_rev.status_code, 302)
        self.assertEqual(a.crops.filter(ridge_count=16).count(), 10)

        # 3. Detail page defaults cleanly to latest PDF report (dmit_34, no hardcoded '34-Page' or old editions)
        r_det = admin_client.get(detail_url)
        self.assertContains(r_det, '<input type="hidden" name="schema" value="dmit_34">')
        self.assertContains(r_det, "Generate Report PDF")
        self.assertNotContains(r_det, "34-Page")
        self.assertNotContains(r_det, "schema=v2")
        self.assertNotContains(r_det, "schema=v3")
        r_gen = admin_client.post(gen_url, data={"schema": "dmit_34", "lang": "en"})
        self.assertEqual(r_gen.status_code, 302)
        self.assertIn("schema=dmit_34", r_gen.url)
        r_dl = admin_client.get(r_gen.url)
        self.assertEqual(r_dl.status_code, 200)
        self.assertEqual(r_dl["Content-Type"], "application/pdf")
        doc = pymupdf.open(stream=r_dl.content, filetype="pdf")
        try:
            self.assertEqual(doc.page_count, 34)
            txt = "\n".join(p.get_text("text") for p in doc)
            self.assertIn("New Town Action Area I", txt)
        finally:
            doc.close()

        # Generating a second version displays ONLY the latest report (v2.0), never cluttering with v1.0
        r_gen2 = admin_client.post(gen_url, data={"schema": "dmit_34", "lang": "bn"})
        self.assertEqual(r_gen2.status_code, 302)
        r_det2 = admin_client.get(detail_url)
        self.assertContains(r_det2, "Latest Report (v2.0)")
        self.assertNotContains(r_det2, "Latest Report (v1.0)")
        self.assertNotContains(r_det2, "/report/v1/")
        self.assertContains(r_det2, "/report/v2/?lang=en&amp;schema=dmit_34")
        self.assertContains(r_det2, "/report/v2/?lang=bn&amp;schema=dmit_34")

        # 4. Cross-tenant Partner B denied across edit, generate, and download
        client_b = Client()
        self.assertTrue(client_b.login(email="partner_dmit_b@teachermitra.com", password="testpassword123"))
        self.assertEqual(client_b.get(edit_url).status_code, 403)
        self.assertEqual(client_b.post(gen_url, data={"schema": "dmit_34"}).status_code, 403)
        self.assertEqual(client_b.get(r_gen.url).status_code, 404)

        # 5. Revoked consent blocks service & HTTP immediately
        a.consent_status = Assessment.ConsentStatus.REVOKED
        a.save(update_fields=["consent_status"])
        with self.assertRaises(PermissionError):
            generate_assessment_report(a, schema_version="dmit_34")
        self.assertEqual(admin_client.get(r_gen.url).status_code, 404)
        self.assertEqual(admin_client.post(gen_url, data={"schema": "dmit_34"}).url, detail_url)

    def _create_biometric_student(self, ref, name, finger_specs, questionnaire_data=None):
        """Helper creating a realistic assessment with bespoke synthetic fingerprint ridges."""
        a = Assessment.objects.create(
            reference=ref,
            centre=self.centre_a,
            created_by=self.partner_user_a,
            assigned_counsellor=self.counsellor,
            student_name=name,
            date_of_birth=date(2013, 5, 10),
            gender="MALE",
            guardian_name="Guardian",
            guardian_relationship="Parent",
            guardian_phone="+91 9830011199",
            consent_status=Assessment.ConsentStatus.GRANTED,
            consent_recorded_at=timezone.now(),
            consent_recorded_by=self.admin,
            status=Assessment.Status.REVIEWED,
        )
        sheet = FingerprintSheet.objects.create(
            assessment=a,
            uploaded_by=self.admin,
            original_filename=f"{ref}_sheet.jpg",
            source_type="SCAN",
            processing_status="SUCCESS",
        )
        for f_code, pat, st, q_status, img_bytes in finger_specs:
            crop = FingerprintCrop.objects.create(
                assessment=a,
                sheet=sheet,
                finger=f_code,
                pattern=pat,
                pattern_subtype=st,
                quality_status=q_status,
                sharpness_score=88.0 if q_status == "CLEAR" else 34.0,
                contrast_score=80.0 if q_status == "CLEAR" else 32.0,
                reviewed_by=self.admin,
                reviewed_at=timezone.now(),
            )
            crop.image_file.save(f"{ref}_{f_code}.jpg", ContentFile(img_bytes), save=True)

        if questionnaire_data:
            AssessmentQuestionnaire.objects.create(
                assessment=a,
                version=1,
                status="COMPLETED",
                respondent_type="COMBINED",
                completed_at=timezone.now(),
                **questionnaire_data,
            )
        return a

    def test_05_different_students_produce_unique_non_perfect_reports(self):
        """
        Verifies Requirement #3:
        - Different students receive genuinely unique profiles driven by real finger prints + patterns.
        - No student receives an unrealistic 'all perfect' or flat uniform report
          (every profile shows distinct Strengths, Average, and Needs Focus compartments
          and realistic 1-to-5 star career spreads).
        """
        # Student A: Left-brain / analytical whorl-dominant prints
        specs_a = [
            ("L_THUMB",  "WHORL", "W3", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.145, angle_deg=12)),
            ("L_INDEX",  "WHORL", "W2", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.155, angle_deg=24)),
            ("L_MIDDLE", "LOOP",  "RL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.115, angle_deg=15)),
            ("L_RING",   "WHORL", "W2", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.135, angle_deg=30)),
            ("L_LITTLE", "ARCH",  "AS", "CLEAR", _make_synthetic_fingerprint_jpeg("ARCH",  freq=0.070, angle_deg=5)),
            ("R_THUMB",  "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.095, angle_deg=20)),
            ("R_INDEX",  "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.088, angle_deg=14)),
            ("R_MIDDLE", "ARCH",  "AS", "CLEAR", _make_synthetic_fingerprint_jpeg("ARCH",  freq=0.068, angle_deg=8)),
            ("R_RING",   "ARCH",  "AS", "CLEAR", _make_synthetic_fingerprint_jpeg("ARCH",  freq=0.065, angle_deg=10)),
            ("R_LITTLE", "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.082, angle_deg=18)),
        ]
        # Student B: Right-brain / creative musical & interpersonal loop+whorl prints
        specs_b = [
            ("L_THUMB",  "ARCH",  "AS", "CLEAR", _make_synthetic_fingerprint_jpeg("ARCH",  freq=0.068, angle_deg=6)),
            ("L_INDEX",  "ARCH",  "AS", "CLEAR", _make_synthetic_fingerprint_jpeg("ARCH",  freq=0.072, angle_deg=11)),
            ("L_MIDDLE", "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.095, angle_deg=22)),
            ("L_RING",   "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.090, angle_deg=17)),
            ("L_LITTLE", "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.085, angle_deg=19)),
            ("R_THUMB",  "LOOP",  "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP",  freq=0.145, angle_deg=14)),
            ("R_INDEX",  "WHORL", "W3", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.158, angle_deg=25)),
            ("R_MIDDLE", "WHORL", "W2", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.142, angle_deg=18)),
            ("R_RING",   "WHORL", "W3", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.160, angle_deg=28)),
            ("R_LITTLE", "WHORL", "W2", "CLEAR", _make_synthetic_fingerprint_jpeg("WHORL", freq=0.148, angle_deg=16)),
        ]
        # Student C: Even if all 10 prints are LOOP + uniform 4/4/4/4 questionnaire ratings,
        # real per-finger ridge density differences still produce realistic highs & lows!
        uniform_q = {
            "learning_preferences": {
                "visual_materials": 4, "listening_discussion": 4, "reading_writing": 4,
                "hands_on_demos": 4, "practice_problem_solving": 4,
            },
            "multiple_intelligences": {
                "intrapersonal": 4, "interpersonal": 4, "logical_mathematical": 4,
                "visual_spatial": 4, "bodily_kinesthetic": 4, "linguistic": 4,
                "musical": 4, "naturalistic": 4,
            },
        }
        specs_c = [
            ("L_THUMB",  "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.155, angle_deg=12)),
            ("L_INDEX",  "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.072, angle_deg=20)),
            ("L_MIDDLE", "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.110, angle_deg=15)),
            ("L_RING",   "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.142, angle_deg=22)),
            ("L_LITTLE", "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.068, angle_deg=18)),
            ("R_THUMB",  "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.130, angle_deg=14)),
            ("R_INDEX",  "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.078, angle_deg=26)),
            ("R_MIDDLE", "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.118, angle_deg=19)),
            ("R_RING",   "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.148, angle_deg=16)),
            ("R_LITTLE", "LOOP", "UL", "CLEAR", _make_synthetic_fingerprint_jpeg("LOOP", freq=0.066, angle_deg=10)),
        ]

        a_stud = self._create_biometric_student("TM-AUNIQ1", "Aarav Sen", specs_a)
        b_stud = self._create_biometric_student("TM-AUNIQ2", "Riya Das", specs_b)
        c_stud = self._create_biometric_student("TM-AUNIQ3", "Kabir Roy", specs_c, questionnaire_data=uniform_q)

        ctx_a = build_dmit_34_context(a_stud, language="en")
        ctx_b = build_dmit_34_context(b_stud, language="en")
        ctx_c = build_dmit_34_context(c_stud, language="en")

        for label, ctx in (("Student A", ctx_a), ("Student B", ctx_b), ("Student C", ctx_c)):
            comp_vals = [c["pct"] for c in ctx["compartments"].values()]
            bands = {c["band"] for c in ctx["compartments"].values()}
            # Never flat / never all perfect: must have both Strength (>=11%) and Needs Focus (<9%)
            self.assertIn("strength", bands, f"{label} missing Strength band: {comp_vals}")
            self.assertIn("weak", bands, f"{label} missing Needs Focus band: {comp_vals}")
            self.assertGreaterEqual(max(comp_vals) - min(comp_vals), 3.0, f"{label} too flat: {comp_vals}")
            # Careers must span all 5 star tiers (1 to 5 stars), never all 5-star
            stars = {c["stars"] for c in ctx["careers"]}
            self.assertEqual(stars, {1, 2, 3, 4, 5}, f"{label} career star spread too narrow")

        # Student A vs Student B must be clearly distinct
        l1_diff = sum(
            abs(ctx_a["compartments"][s]["pct"] - ctx_b["compartments"][s]["pct"])
            for s in ctx_a["compartments"]
        )
        self.assertGreaterEqual(l1_diff, 18.0, f"Students A & B too similar: L1={l1_diff:.2f}%")
        self.assertGreater(ctx_a["left_brain_pct"], 53.0)
        self.assertGreater(ctx_b["right_brain_pct"], 53.0)

        top_mi_a = max(ctx_a["mi_pcts"].items(), key=lambda kv: kv[1])[0]
        top_mi_b = max(ctx_b["mi_pcts"].items(), key=lambda kv: kv[1])[0]
        self.assertNotEqual(top_mi_a, top_mi_b)

        top_career_a = max(ctx_a["careers"], key=lambda c: c["pct"])["key"]
        top_career_b = max(ctx_b["careers"], key=lambda c: c["pct"])["key"]
        self.assertNotEqual(top_career_a, top_career_b)
        self.assertNotEqual(ctx_a["primary_disc_key"], ctx_b["primary_disc_key"])

    def test_06_same_student_repeat_assessment_consistency_and_quality_tolerance(self):
        """
        Verifies Requirement #4:
        - Assessing the SAME student twice (different assessment PK, reference, date) with
          identical prints yields 100.00% identical results (0.00% drift).
        - Re-scanning the SAME student with realistic capture quality differences (lighting
          shift, mild blur, 3-4px offset, 2.5 deg tilt, lower JPEG quality, 2 LOW_CONTRAST
          crops) preserves core identity (same DISC personality, same dominant hemisphere,
          consistent top intelligences) with only minor realistic delta due to print quality.
        """
        base_params = [
            ("L_THUMB",  "WHORL", "W3", 0.148, 12.0),
            ("L_INDEX",  "WHORL", "W2", 0.136, 22.0),
            ("L_MIDDLE", "LOOP",  "RL", 0.112, 16.0),
            ("L_RING",   "LOOP",  "UL", 0.104, 18.0),
            ("L_LITTLE", "ARCH",  "AS", 0.072, 7.0),
            ("R_THUMB",  "WHORL", "W2", 0.138, 14.0),
            ("R_INDEX",  "LOOP",  "UL", 0.098, 20.0),
            ("R_MIDDLE", "LOOP",  "UL", 0.092, 15.0),
            ("R_RING",   "LOOP",  "UL", 0.108, 24.0),
            ("R_LITTLE", "ARCH",  "AS", 0.068, 9.0),
        ]
        # Capture 1 (Clean original)
        specs_clean = [
            (f, pat, st, "CLEAR", _make_synthetic_fingerprint_jpeg(pat, freq=freq, angle_deg=ang))
            for f, pat, st, freq, ang in base_params
        ]
        # Capture 2B (Same student, realistic re-capture quality variations!)
        specs_rescan = []
        for idx, (f, pat, st, freq, ang) in enumerate(base_params):
            q_stat = "LOW_CONTRAST" if idx in (3, 7) else "CLEAR"
            img_b = _make_synthetic_fingerprint_jpeg(
                pat,
                freq=freq,
                angle_deg=ang,
                brightness=1.18 if idx % 2 == 0 else 0.86,
                blur_radius=0.85 if idx in (1, 3, 7) else 0.35,
                shift_xy=(4 if idx % 2 == 0 else -3, -3 if idx % 3 == 0 else 3),
                rotate_deg=2.4 if idx % 2 == 0 else -2.0,
                jpeg_quality=70,
            )
            specs_rescan.append((f, pat, st, q_stat, img_b))

        a1 = self._create_biometric_student("TM-AREP01", "Arjun Chatterjee", specs_clean)
        a2_exact = self._create_biometric_student("TM-AREP02", "Arjun Chatterjee", specs_clean)
        a2_rescan = self._create_biometric_student("TM-AREP03", "Arjun Chatterjee", specs_rescan)

        ctx1 = build_dmit_34_context(a1, language="en")
        ctx2_exact = build_dmit_34_context(a2_exact, language="en")
        ctx2_rescan = build_dmit_34_context(a2_rescan, language="en")

        # Subtest A: Exact repeat scan -> 0.00% drift across EVERY metric!
        for slot in ctx1["compartments"]:
            self.assertEqual(ctx1["compartments"][slot]["pct"], ctx2_exact["compartments"][slot]["pct"])
        self.assertEqual(ctx1["mi_pcts"], ctx2_exact["mi_pcts"])
        self.assertEqual(ctx1["left_brain_pct"], ctx2_exact["left_brain_pct"])
        self.assertEqual(ctx1["right_brain_pct"], ctx2_exact["right_brain_pct"])
        self.assertEqual(ctx1["vak_pcts"], ctx2_exact["vak_pcts"])
        self.assertEqual(ctx1["primary_disc_key"], ctx2_exact["primary_disc_key"])
        self.assertEqual(ctx1["secondary_disc_key"], ctx2_exact["secondary_disc_key"])
        self.assertEqual([q["pct"] for q in ctx1["quotients"]], [q["pct"] for q in ctx2_exact["quotients"]])
        self.assertEqual([c["pct"] for c in ctx1["careers"]], [c["pct"] for c in ctx2_exact["careers"]])
        self.assertEqual([c["stars"] for c in ctx1["careers"]], [c["stars"] for c in ctx2_exact["careers"]])
        self.assertEqual([r["pct"] for r in ctx1["acquiring_rows"]], [r["pct"] for r in ctx2_exact["acquiring_rows"]])

        # Subtest B: Noisy/quality-varied re-scan -> core profile stable, small realistic drift only!
        self.assertEqual(ctx1["primary_disc_key"], ctx2_rescan["primary_disc_key"])
        self.assertEqual(
            ctx1["left_brain_pct"] >= ctx1["right_brain_pct"],
            ctx2_rescan["left_brain_pct"] >= ctx2_rescan["right_brain_pct"],
        )
        top3_1 = [k for k, _ in sorted(ctx1["mi_pcts"].items(), key=lambda kv: kv[1], reverse=True)[:3]]
        top3_2 = [k for k, _ in sorted(ctx2_rescan["mi_pcts"].items(), key=lambda kv: kv[1], reverse=True)[:3]]
        self.assertGreaterEqual(len(set(top3_1) & set(top3_2)), 2, f"Top-3 MI drifted: {top3_1} vs {top3_2}")
        self.assertIn(top3_1[0], top3_2[:2], f"Primary MI shifted too far: {top3_1} vs {top3_2}")

        comp_deltas = [
            abs(ctx1["compartments"][s]["pct"] - ctx2_rescan["compartments"][s]["pct"])
            for s in ctx1["compartments"]
        ]
        mean_delta = sum(comp_deltas) / len(comp_deltas)
        max_delta = max(comp_deltas)
        self.assertGreater(max_delta, 0.0, "Re-scan with quality differences should reflect subtle quality sensitivity")
        self.assertLessEqual(mean_delta, 1.25, f"Mean compartment drift too high on re-scan: {mean_delta:.2f}%")
        self.assertLessEqual(max_delta, 2.50, f"Max compartment drift too high on re-scan: {max_delta:.2f}%")

    def test_07_multi_sheet_reupload_deduplicates_to_latest_sheet_crops(self):
        """Re-uploading a cleaner sheet cleanly supersedes older sheet crops in UI, review, and PDF."""
        a = self._build_assessment("TM-AMULTI1", full=True, with_ridges=False)
        self.assertEqual(a.crops.count(), 10)

        # Upload a second sheet with cleaner prints & updated patterns
        sheet2 = FingerprintSheet.objects.create(
            assessment=a,
            uploaded_by=self.admin,
            original_filename="TM-AMULTI1_sheet_v2.jpg",
            source_type="SCAN",
            processing_status="SUCCESS",
        )
        for f_code, _ in FingerprintCrop.Finger.choices:
            c2 = FingerprintCrop.objects.create(
                assessment=a,
                sheet=sheet2,
                finger=f_code,
                pattern="WHORL" if f_code.startswith("R_") else "ARCH",
                pattern_subtype="W3" if f_code.startswith("R_") else "AS",
                quality_status="CLEAR",
                sharpness_score=95.0,
                contrast_score=88.0,
                reviewed_by=self.admin,
                reviewed_at=timezone.now(),
            )
            c2.image_file.save(f"v2_{f_code}.jpg", ContentFile(_make_synthetic_fingerprint_jpeg("WHORL", freq=0.14)), save=True)

        # DB retains historical audit trail (20 rows total), while views & scoring resolve cleanly to latest 10!
        self.assertEqual(a.crops.count(), 20)
        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin_dmit34@teachermitra.com", password="testpassword123"))

        r_det = admin_client.get(reverse("assessments:detail", args=[a.reference]))
        self.assertEqual(r_det.status_code, 200)
        self.assertContains(r_det, "10 / 10 Captured")

        ctx = build_dmit_34_context(a, language="en")
        # Latest sheet had WHORL on all right fingers and ARCH on all left fingers
        self.assertEqual(ctx["finger_records"]["R_THUMB"]["pattern"], "WHORL")
        self.assertEqual(ctx["finger_records"]["L_THUMB"]["pattern"], "ARCH")
        self.assertEqual(ctx["fp_summary"]["total_crop_records"], 10)

        # Submitting fingerprint review updates only Sheet 2's latest 10 crops cleanly
        review_url = reverse("assessments:review", args=[a.reference])
        payload = {"counsellor_observations": "Sheet 2 clean.", "recommendations": "Proceed."}
        for f_code, _ in FingerprintCrop.Finger.choices:
            payload[f"pattern_{f_code}"] = "LOOP"
            payload[f"subtype_{f_code}"] = "UL"
            payload[f"ridge_{f_code}"] = "14"
            payload[f"notes_{f_code}"] = "Updated on Sheet 2"
        r_rev = admin_client.post(review_url, data=payload)
        self.assertEqual(r_rev.status_code, 302)
        self.assertEqual(sheet2.crops.filter(pattern="LOOP", ridge_count=14).count(), 10)
