"""
Comprehensive 17-Point Verification Suite for the TeacherMitra Final 34-Page
Illustrated Bilingual Student Assessment Report (`schema=v3_34page`).
"""

import io
import re
from datetime import date, timedelta

import pymupdf
from django.core.files.base import ContentFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from apps.accounts.models import User
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    AssessmentQuestionnaire,
    AssessmentReport,
    FingerprintCrop,
    FingerprintSheet,
    PersonalDevelopmentGoal,
)
from apps.partners.models import Partner
from apps.assessments.services.report_generator import generate_assessment_report
from apps.assessments.services.v3_complete_report import (
    generate_v3_complete_html_report,
    generate_v3_complete_pdf_report,
)
from apps.assessments.services.v3_complete_report.asset_loader import (
    V3_STATIC_ASSET_ROOT,
    get_asset_register,
)


def _dummy_jpeg_bytes() -> bytes:
    buf = io.BytesIO()
    img = Image.new("L", (160, 180), color=225)
    for y in range(20, 160, 8):
        for x in range(25, 135):
            img.putpixel((x, y), 65)
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


@override_settings(SECURE_SSL_REDIRECT=False)
class Final34PageReportTests(TestCase):
    """Covers all 17 mandatory QA, security, bilingual, chart, geometry & compatibility gates."""

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(
            email="admin34@teachermitra.com",
            password="testpassword123",
            name="Admin Evaluator",
            role=User.Role.SUPER_ADMIN,
        )
        cls.staff_a = User.objects.create_user(
            email="staff34a@teachermitra.com",
            password="testpassword123",
            name="Partner Counsellor A",
            role=User.Role.PARTNER,
        )
        cls.partner_a = Partner.objects.create(
            business_name="TeacherMitra Kolkata North",
            contact_person="Counsellor A",
            email="staff34a@teachermitra.com",
            phone="9830011220",
            user=cls.staff_a,
            created_by=cls.admin,
            status=Partner.Status.ACTIVE,
        )
        cls.centre_a = AssessmentCentre.objects.create(
            name="TeacherMitra Kolkata North",
            code="TM-CKOL34A",
            city="Kolkata",
            state="West Bengal",
            partner=cls.partner_a,
        )
        cls.staff_b = User.objects.create_user(
            email="staff34b@teachermitra.com",
            password="testpassword123",
            name="Partner Counsellor B",
            role=User.Role.PARTNER,
        )
        cls.partner_b = Partner.objects.create(
            business_name="TeacherMitra Siliguri Hub",
            contact_person="Counsellor B",
            email="staff34b@teachermitra.com",
            phone="9830011221",
            user=cls.staff_b,
            created_by=cls.admin,
            status=Partner.Status.ACTIVE,
        )
        cls.centre_b = AssessmentCentre.objects.create(
            name="TeacherMitra Siliguri Hub",
            code="TM-CSIL34B",
            city="Siliguri",
            state="West Bengal",
            partner=cls.partner_b,
        )

    def _create_assessment(self, ref="TM-34P-001", with_full_data=True, consent="GRANTED"):
        assessment = Assessment.objects.create(
            reference=ref,
            centre=self.centre_a,
            created_by=self.staff_a,
            student_name="Aarav Sen",
            date_of_birth=date(2013, 4, 15),
            gender="MALE",
            guardian_name="Subhajit Sen",
            guardian_relationship="Father",
            guardian_phone="+91-9830011223",
            consent_status=consent,
            consent_recorded_at=timezone.now() if consent == "GRANTED" else None,
            consent_recorded_by=self.staff_a if consent == "GRANTED" else None,
            status=Assessment.Status.REVIEWED if with_full_data else Assessment.Status.DRAFT,
            counsellor_notes="SECRET_INTERNAL_STAFF_NOTE_DO_NOT_LEAK_998877",
            counsellor_observations="Aarav shows enthusiastic curiosity during visual science discussions and steady reading focus.",
            recommendations="Continue daily 45-minute study blocks with Cornell summary notes and weekend robotics mini-projects.",
            parent_feedback="Enjoys sketching diagrams and asking science questions at home.",
            follow_up_date=date.today() + timedelta(days=30),
        )
        if with_full_data:
            patterns = [
                ("R_THUMB", "WHORL"), ("R_INDEX", "LOOP"), ("R_MIDDLE", "LOOP"),
                ("R_RING", "WHORL"), ("R_LITTLE", "ARCH"),
                ("L_THUMB", "WHORL"), ("L_INDEX", "LOOP"), ("L_MIDDLE", "LOOP"),
                ("L_RING", "LOOP"), ("L_LITTLE", "ARCH"),
            ]
            jpg = _dummy_jpeg_bytes()
            sheet = FingerprintSheet.objects.create(
                assessment=assessment,
                uploaded_by=self.staff_a,
                original_filename=f"{ref}_sheet.jpg",
                source_type="SCANNER",
                processing_status="PROCESSED",
            )
            for finger, pat in patterns:
                crop = FingerprintCrop.objects.create(
                    assessment=assessment,
                    sheet=sheet,
                    finger=finger,
                    pattern=pat,
                    quality_status="GOOD",
                    sharpness_score=84.0,
                    contrast_score=76.0,
                    reviewed_by=self.staff_a,
                    reviewed_at=timezone.now(),
                )
                crop.image_file.save(f"{ref}_{finger}.jpg", ContentFile(jpg), save=True)

            AssessmentQuestionnaire.objects.create(
                assessment=assessment,
                version=1,
                status="COMPLETED",
                respondent_type="STUDENT_AND_PARENT",
                completed_at=timezone.now(),
                personal_interests={
                    "favorite_subjects": "Mathematics, Science, Art",
                    "difficult_subjects": "Grammar, Long History Dates",
                    "hobbies": "Sketching, Lego robotics, Cricket",
                    "favorite_activities": "Building models and drawing diagrams",
                    "extracurricular_activities": "School Science Club & Football",
                    "voluntary_topics": "Space exploration and coding games",
                    "proud_achievements": "Won 2nd prize in district science exhibition",
                },
                study_habits={
                    "study_schedule": "6:30 PM to 8:15 PM daily",
                    "concentration_environment": "Quiet desk near window",
                    "revision_frequency": "Three times a week",
                    "note_taking_habits": "Bullet points with simple sketches",
                    "homework_habits": "Completes same evening before dinner",
                    "exam_prep_habits": "Starts revising 10 days before exams",
                    "time_management_difficulties": "Sometimes spends too long on drawing covers",
                },
                learning_preferences={
                    "visual_materials": 5,
                    "listening_discussion": 4,
                    "reading_writing": 3,
                    "hands_on_demos": 5,
                    "individual_study": 4,
                    "collaborative_study": 4,
                    "practice_problem_solving": 4,
                },
                personality_reflection={
                    "eagle_q1": 4, "eagle_q2": 4, "eagle_q3": 3,
                    "owl_q1": 5, "owl_q2": 4, "owl_q3": 5,
                    "peacock_q1": 4, "peacock_q2": 3, "peacock_q3": 4,
                    "dove_q1": 4, "dove_q2": 4, "dove_q3": 4,
                },
                multiple_intelligences={
                    "linguistic": 4,
                    "logical_mathematical": 5,
                    "visual_spatial": 5,
                    "bodily_kinesthetic": 4,
                    "musical": 3,
                    "interpersonal": 4,
                    "intrapersonal": 4,
                    "naturalistic": 5,
                },
                career_exploration={
                    "connected_subjects": "Mathematics, Physics, Computer Science, Art",
                    "preferred_work_activities": "Designing prototypes, coding puzzles, science experiments",
                    "skills_to_develop": "Public speaking, Python programming, structured essay writing",
                },
                parent_observations={
                    "home_study_habits": "Consistent evening routine with short breaks",
                    "observed_strengths": "Patient problem solver and kind teammate",
                    "areas_needing_support": "Writing speed during timed language exams",
                },
                counsellor_observations={
                    "student_goals": "Build a Scratch quiz game and improve grammar confidence",
                },
            )

            PersonalDevelopmentGoal.objects.create(
                assessment=assessment,
                timeframe="30_DAYS",
                goal_title="Daily 15-Minute Grammar & Writing Practice",
                action_steps="Write one 6-sentence paragraph daily and review punctuation with parent.",
                support_needed="Parent weekly review",
                target_date=date.today() + timedelta(days=30),
                status="IN_PROGRESS",
            )
            PersonalDevelopmentGoal.objects.create(
                assessment=assessment,
                timeframe="90_DAYS",
                goal_title="Master Cornell Summary Notes in Science",
                action_steps="Create one visual Cornell summary sheet after every science chapter.",
                support_needed="Science teacher feedback",
                target_date=date.today() + timedelta(days=90),
                status="NOT_STARTED",
            )
            PersonalDevelopmentGoal.objects.create(
                assessment=assessment,
                timeframe="180_DAYS",
                goal_title="Build a School Science Fair Prototype",
                action_steps="Design, test, and present a small solar or Scratch educational project.",
                support_needed="STEM club mentor",
                target_date=date.today() + timedelta(days=180),
                status="NOT_STARTED",
            )
        return assessment

    def _assert_pdf_geometry_and_bookmarks(self, pdf_bytes: bytes, summary: dict, min_pages: int = 34):
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        try:
            self.assertGreaterEqual(doc.page_count, min_pages)
            self.assertEqual(doc.page_count, summary["expected_page_count"])
            toc = doc.get_toc()
            self.assertEqual(len(toc), doc.page_count)
            for idx, (lvl, title, page_no) in enumerate(toc, start=1):
                self.assertEqual(lvl, 1)
                self.assertTrue(bool(title.strip()))
                self.assertEqual(page_no, idx)

            for p_idx in range(doc.page_count):
                page = doc[p_idx]
                rect = page.rect
                # A4 portrait ~ 595 x 842 pt
                self.assertAlmostEqual(rect.width, 595.3, delta=4.0)
                self.assertAlmostEqual(rect.height, 841.9, delta=4.0)
                txt = page.get_text("text")
                self.assertGreater(len(txt.strip()), 40, f"Page {p_idx+1} unexpectedly empty")
                # Ensure no text block clips past bottom edge of A4 page
                for blk in page.get_text("blocks"):
                    y1 = blk[3]
                    self.assertLessEqual(y1, rect.height - 8.0, f"Text overflow near bottom on page {p_idx+1}: y1={y1}")
        finally:
            doc.close()

    # 1, 2, 9, 10, 11, 14, 17: Full EN & BN 34-page generation, charts, bookmarks, images, no leak, geometry
    def test_01_full_completed_34page_en_and_bn_with_assets_charts_geometry_no_leak(self):
        assessment = self._create_assessment("TM-34P-FULL", with_full_data=True)
        for lang in ("en", "bn"):
            html_doc, html_sum = generate_v3_complete_html_report(
                assessment, report_version=1, language=lang, return_summary=True, work_package="v3_34page"
            )
            self.assertEqual(html_sum["expected_page_count"], 34)
            self.assertEqual(html_sum["work_package_edition"], "v3.4-final-34page")
            # Internal staff note must NEVER leak
            self.assertNotIn("SECRET_INTERNAL_STAFF_NOTE_DO_NOT_LEAK_998877", html_doc)
            # Zero external network image fetches
            self.assertIsNone(re.search(r'<img[^>]+src=["\']https?://', html_doc, re.IGNORECASE))
            # Embedded static SVG assets & radar chart present
            self.assertIn("data:image/svg+xml;base64,", html_doc)
            self.assertIn("<svg", html_doc)
            # Private fingerprint JPEG crops embedded via base64 data URI
            self.assertIn("data:image/jpeg;base64,", html_doc)

            pdf_bytes, pdf_sum = generate_v3_complete_pdf_report(
                assessment, report_version=1, language=lang, return_summary=True, work_package="v3_34page"
            )
            self.assertEqual(pdf_sum["page_count"], 34)
            self.assertEqual(pdf_sum["report_mode"], "COMPLETE_REPORT")
            self._assert_pdf_geometry_and_bookmarks(pdf_bytes, pdf_sum, min_pages=34)

            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            full_text = "\n".join(p.get_text("text") for p in doc)
            doc.close()
            self.assertNotIn("SECRET_INTERNAL_STAFF_NOTE_DO_NOT_LEAK_998877", full_text)
            if lang == "bn":
                # Verify real Bengali script rendered & selectable
                self.assertTrue(any("\u0980" <= ch <= "\u09FF" for ch in full_text))
                self.assertIn("টিচারমিত্র", full_text)
            else:
                # English completed report must have zero stray Bengali template characters
                self.assertFalse(any("\u0980" <= ch <= "\u09FF" for ch in full_text))

        # Asset register check: all 60 committed bilingual files exist & ai_generated is strictly False
        reg = get_asset_register()
        self.assertGreaterEqual(len(reg), 60)
        for entry in reg:
            self.assertFalse(entry["ai_generated"])
            self.assertTrue((V3_STATIC_ASSET_ROOT / entry["file"]).is_file(), f"Missing {entry['file']}")

    # 3: Incomplete report (EN & BN) — zero fabricated scores
    def test_02_incomplete_34page_en_and_bn_no_fabrication(self):
        assessment = self._create_assessment("TM-34P-INC", with_full_data=False)
        for lang in ("en", "bn"):
            pdf_bytes, summary = generate_v3_complete_pdf_report(
                assessment, report_version=1, language=lang, return_summary=True, work_package="v3_34page"
            )
            self.assertEqual(summary["page_count"], 34)
            self.assertEqual(summary["report_mode"], "INCOMPLETE_REPORT")
            self._assert_pdf_geometry_and_bookmarks(pdf_bytes, summary, min_pages=34)

    # 4, 5, 6: Draft, Partial (with legitimate 0.0%), and Invalid questionnaire handling
    def test_03_draft_partial_zero_score_and_invalid_questionnaire_states(self):
        # Draft suppresses scores & free text
        a_draft = self._create_assessment("TM-34P-DRF", with_full_data=False)
        AssessmentQuestionnaire.objects.create(
            assessment=a_draft,
            version=1,
            status="DRAFT",
            personal_interests={"favorite_subjects": "DRAFT_SECRET_SUBJECT_XYZ"},
            learning_preferences={"visual_materials": 5},
            multiple_intelligences={"linguistic_1": 5},
        )
        html_draft, _ = generate_v3_complete_html_report(
            a_draft, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertNotIn("DRAFT_SECRET_SUBJECT_XYZ", html_draft)
        self.assertIn("DRAFT", html_draft)

        # Partial with legitimate 0.0% score preserved verbatim
        a_part = self._create_assessment("TM-34P-PRT", with_full_data=False)
        AssessmentQuestionnaire.objects.create(
            assessment=a_part,
            version=1,
            status="PARTIAL",
            learning_preferences={"visual_materials": 0},
            multiple_intelligences={"linguistic_1": 0, "logical_mathematical_1": 5},
        )
        html_part, _ = generate_v3_complete_html_report(
            a_part, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertIn("0.0%", html_part)
        self.assertIn("Pending / Unreported", html_part)

        # Invalid/corrupt payload safely handled without crash or fabricated numbers
        a_inv = self._create_assessment("TM-34P-INV", with_full_data=False)
        AssessmentQuestionnaire.objects.create(
            assessment=a_inv,
            version=1,
            status="COMPLETED",
            learning_preferences={"visual_materials": "not-a-number", "hands_on_demos": None},
            multiple_intelligences={"linguistic_1": "bad", "musical_1": -99},
        )
        html_inv, sum_inv = generate_v3_complete_html_report(
            a_inv, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertEqual(sum_inv["expected_page_count"], 34)
        self.assertIn("Pending / Unreported", html_inv)

    # 7 & 8: Long Bengali content & Long development plan adaptive continuation
    def test_04_long_bengali_and_long_development_plan_adaptive_continuation(self):
        assessment = self._create_assessment("TM-34P-LONG", with_full_data=True)
        long_bn_para = (
            "শিক্ষার্থী শ্রেণিকক্ষে অত্যন্ত মনোযোগী এবং বিজ্ঞান ও চিত্রকলার সমন্বিত প্রকল্পে দারুণ আগ্রহ দেখায়। "
            "প্রতিদিন সন্ধ্যায় ৪৫ মিনিটের দুটি শান্ত অধ্যয়ন ব্লকে কর্নেল নোট ও সক্রিয় পুনরাবৃত্তি অনুশীলন করলে "
            "ভাষাগত লেখার গতি ও পরীক্ষায় সময় ব্যবস্থাপনা উল্লেখযোগ্যভাবে উন্নত হবে। "
        ) * 14
        assessment.counsellor_observations = long_bn_para
        assessment.recommendations = long_bn_para
        assessment.save()

        for i in range(5):
            PersonalDevelopmentGoal.objects.create(
                assessment=assessment,
                timeframe="30_DAYS" if i < 3 else "90_DAYS",
                goal_title=f"দীর্ঘমেয়াদী অভ্যাস লক্ষ্য #{i+1}",
                action_steps="প্রতিদিন ২০ মিনিট মনোযোগ দিয়ে অনুশীলন ও সপ্তাহান্তে অভিভাবকের সাথে পর্যালোচনা করা। " * 8,
                target_date=date.today() + timedelta(days=30 + i * 10),
                status="IN_PROGRESS",
            )

        pdf_bytes, summary = generate_v3_complete_pdf_report(
            assessment, report_version=1, language="bn", return_summary=True, work_package="v3_34page"
        )
        # Must adaptively expand beyond 34 pages without clipping!
        self.assertGreater(summary["page_count"], 34)
        self._assert_pdf_geometry_and_bookmarks(pdf_bytes, summary, min_pages=35)

    # 12, 13, 15, 16: Tenant isolation, consent gating, legacy V2 & deployed V3 compatibility
    def test_05_routing_security_consent_and_v2_v3_compatibility(self):
        assessment = self._create_assessment("TM-34P-SEC", with_full_data=True)
        report = AssessmentReport.objects.create(
            assessment=assessment, version=1, generated_by=self.staff_a
        )
        base_url = reverse("assessments:report_download", args=[assessment.reference, report.version])

        client_a = Client()
        client_a.login(email="staff34a@teachermitra.com", password="testpassword123")
        client_b = Client()
        client_b.login(email="staff34b@teachermitra.com", password="testpassword123")

        # 34-page route works for authorized centre A
        resp_34 = client_a.get(f"{base_url}?lang=en&schema=v3_34page")
        self.assertEqual(resp_34.status_code, 200)
        self.assertEqual(resp_34["Content-Type"], "application/pdf")
        doc_34 = pymupdf.open(stream=resp_34.content, filetype="pdf")
        self.assertEqual(doc_34.page_count, 34)
        doc_34.close()

        # Legacy V2/V12 route preserved
        resp_v2 = client_a.get(f"{base_url}?lang=en&schema=v2")
        self.assertEqual(resp_v2.status_code, 200)
        self.assertTrue(resp_v2.content.startswith(b"%PDF-"))

        # Deployed V3 route preserved
        resp_v3 = client_a.get(f"{base_url}?lang=en&schema=v3")
        self.assertEqual(resp_v3.status_code, 200)
        doc_v3 = pymupdf.open(stream=resp_v3.content, filetype="pdf")
        self.assertGreaterEqual(doc_v3.page_count, 32)
        doc_v3.close()

        # Tenant isolation: Centre B blocked with 404
        self.assertEqual(client_b.get(f"{base_url}?lang=en&schema=v3_34page").status_code, 404)

        # Revoked consent blocks both HTTP route (404) and direct service call (PermissionError)
        assessment.consent_status = Assessment.ConsentStatus.REVOKED
        assessment.save()
        self.assertEqual(client_a.get(f"{base_url}?lang=en&schema=v3_34page").status_code, 404)
        with self.assertRaises(PermissionError):
            generate_assessment_report(assessment, schema_version="v3_34page")

    # QA2 Gate 1: Strict Page 29 SWOT Provenance — zero fabricated assessments or unrecorded counsellor claims
    def test_06_swot_provenance_integrity_no_fabricated_assessments_or_unrecorded_counsellor(self):
        assessment = self._create_assessment("TM-34P-SWOT", with_full_data=True)
        # Clear counsellor observations and any threat fields so Threats MUST stay honestly empty
        assessment.counsellor_observations = ""
        assessment.save()
        q = assessment.questionnaires.first()
        q.study_habits["time_management_difficulties"] = ""
        q.parent_observations = {"observed_strengths": "Curious reader"}
        q.counsellor_observations = {}
        q.save()

        for lang in ("en", "bn"):
            html_doc, _ = generate_v3_complete_html_report(
                assessment, language=lang, return_summary=True, work_package="v3_34page"
            )
            # Banned fabricated/misattributed labels must NEVER appear anywhere
            for forbidden in (
                "Digital Distraction Assessment",
                "Counsellor Academic Risk Evaluation",
                "Pedagogical Framework (TeacherMitra Study Architecture)",
                "Cognitive Hygiene Baseline",
            ):
                self.assertNotIn(forbidden, html_doc)

            if lang == "en":
                self.assertIn("No specific study environment risk or threat was recorded", html_doc)
                self.assertIn("Generic Educational Study Examples (Not Student-Specific Observations)", html_doc)
                self.assertNotIn("Counsellor Observation (Approved External Field)", html_doc)
            else:
                self.assertIn("ইনটেক চলাকালে শিক্ষার্থী, অভিভাবক বা কাউন্সেলর কোনো বিশেষ অধ্যয়ন ঝুঁকি নথিভুক্ত করেননি", html_doc)
                self.assertIn("সাধারণ শিক্ষামূলক অধ্যয়ন উদাহরণ (শিক্ষার্থী-নির্দিষ্ট পর্যবেক্ষণ নয়)", html_doc)

        # Now add an explicit counsellor risk & verified observation -> must appear with accurate attribution!
        q.counsellor_observations = {"academic_risks": "Exam pacing pressure during timed math papers"}
        q.save()
        html_with_risk, _ = generate_v3_complete_html_report(
            assessment, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertIn("Exam pacing pressure during timed math papers", html_with_risk)
        self.assertIn("Approved Counsellor Observation — Category G (academic_risks)", html_with_risk)

    # QA2 Gate 2: Fingerprint Galleries — Synthetic Illustrative Diagrams vs Real Private Custody
    def test_07_fingerprint_synthetic_illustrative_vs_real_private_custody(self):
        # 1. Synthetic preview fixture -> recognizable Arch/Loop/Whorl SVGs explicitly labeled ILLUSTRATIVE
        a_syn = self._create_assessment("TM-34P-SYN", with_full_data=True)
        for lang in ("en", "bn"):
            html_syn, _ = generate_v3_complete_html_report(
                a_syn,
                language=lang,
                return_summary=True,
                work_package="v3_34page",
                extra_data={"is_synthetic_fixture": True},
            )
            self.assertIn(f"illustrations/{lang}/fp_ref_arch.svg", html_syn)
            self.assertIn(f"illustrations/{lang}/fp_ref_loop.svg", html_syn)
            self.assertIn(f"illustrations/{lang}/fp_ref_whorl.svg", html_syn)
            if lang == "en":
                self.assertIn("ILLUSTRATIVE — NOT A REAL FINGERPRINT", html_syn)
            else:
                self.assertIn("নমুনা চিত্র — প্রকৃত আঙুলের ছাপ নয়", html_syn)

        # 2. Real student report (`is_synthetic_fixture=False`) -> ONLY private JPEG crops or honest No Image placeholder
        a_real = self._create_assessment("TM-34P-REAL", with_full_data=True)
        # Remove R_LITTLE crop to confirm absent real image NEVER substitutes example diagrams!
        FingerprintCrop.objects.filter(assessment=a_real, finger="R_LITTLE").delete()
        html_real, _ = generate_v3_complete_html_report(
            a_real,
            language="en",
            return_summary=True,
            work_package="v3_34page",
            extra_data={"is_synthetic_fixture": False},
        )
        self.assertIn("data:image/jpeg;base64,", html_real)
        self.assertNotIn("fp_ref_arch.svg", html_real)
        self.assertNotIn("fp_ref_loop.svg", html_real)
        self.assertNotIn("fp_ref_whorl.svg", html_real)
        self.assertNotIn("ILLUSTRATIVE — NOT A REAL FINGERPRINT", html_real)
        self.assertIn("No Image File", html_real)

    # QA2 Gate 3: Print Typography Font-Size Audit (Pages 8, 9, 10, 11, 16) + 100% Bengali SVG Localization
    def test_08_typography_font_size_audit_pages_8_9_10_11_16_and_bengali_svg_localization(self):
        assessment = self._create_assessment("TM-34P-FONT", with_full_data=True)
        audit_pages = (8, 9, 10, 11, 16)

        for lang in ("en", "bn"):
            pdf_bytes, summary = generate_v3_complete_pdf_report(
                assessment,
                report_version=1,
                language=lang,
                return_summary=True,
                work_package="v3_34page",
                extra_data={"is_synthetic_fixture": True},
            )
            self.assertEqual(summary["page_count"], 34)
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            try:
                for pno in audit_pages:
                    page = doc[pno - 1]
                    sizes = []
                    for blk in page.get_text("dict").get("blocks", []):
                        for ln in blk.get("lines", []):
                            for sp in ln.get("spans", []):
                                txt = sp.get("text", "").strip()
                                if len(txt) >= 2:
                                    sizes.append((float(sp.get("size", 0.0)), txt))
                    self.assertTrue(sizes, f"No text spans found on {lang.upper()} page {pno}")
                    min_sz, min_txt = min(sizes, key=lambda x: x[0])
                    # Essential labels must NEVER fall back into the old 5.6–6.9 pt range!
                    self.assertGreaterEqual(
                        min_sz,
                        7.4,
                        f"{lang.upper()} page {pno} has tiny font {min_sz:.2f}pt on '{min_txt}'",
                    )

                if lang == "bn":
                    full_bn_text = "\n".join(p.get_text("text") for p in doc)
                    # Zero English-only SVG illustration text leakage inside Bengali PDF!
                    for stray_en in (
                        "Praise Effort",
                        "School Subjects",
                        "Classroom Support",
                        "Build on Strengths",
                        "Physical Anatomy",
                        "STEM & Computing",
                        "Creative & Media",
                        "Smooth Wave Flow",
                        "Spiral Target Ring",
                        "ILLUSTRATIVE — NOT REAL",
                    ):
                        self.assertNotIn(stray_en, full_bn_text, f"Untranslated English SVG label '{stray_en}' leaked into BN PDF")
            finally:
                doc.close()

    # QA2 Gate 4: Content Refinements (Page 5 Display Keys, Page 14 Distinct Birds, Page 25 Interest Overlap, Age-Adaptive Study/Sleep)
    def test_09_content_refinements_page5_labels_page14_birds_page25_overlap_age_guidance(self):
        assessment = self._create_assessment("TM-34P-REF", with_full_data=True)
        for lang in ("en", "bn"):
            html_doc, _ = generate_v3_complete_html_report(
                assessment, language=lang, return_summary=True, work_package="v3_34page"
            )
            # Page 5 must NEVER expose raw snake_case internal domain keys
            for raw_key in ("logical_mathematical", "visual_spatial", "bodily_kinesthetic"):
                self.assertNotIn(f"<strong>{raw_key}</strong>", html_doc)

            # Page 25 must frame matching explicitly as Reported Interest Overlap
            if lang == "en":
                self.assertIn("Reported Interest Overlap", html_doc)
                # Page 14 must have 4 distinct tailored tips
                self.assertIn("invite quieter teammates", html_doc)
                self.assertIn("gentle 10-minute timer", html_doc)
                self.assertIn("simple 3-item checklist", html_doc)
                self.assertIn("one of your own ideas aloud", html_doc)
            else:
                self.assertIn("নথিবদ্ধ আগ্রহের মিল", html_doc)

        # Age-adaptive guidance test: 8-year-old primary learner vs 15-year-old secondary learner
        young = self._create_assessment("TM-34P-AGE8", with_full_data=False)
        young.date_of_birth = date.today() - timedelta(days=8 * 365 + 40)
        young.save()
        html_young, _ = generate_v3_complete_html_report(
            young, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertIn("15–20 min", html_young)
        self.assertIn("9–11 hours", html_young)

        teen = self._create_assessment("TM-34P-AGE15", with_full_data=False)
        teen.date_of_birth = date.today() - timedelta(days=15 * 365 + 40)
        teen.save()
        html_teen, _ = generate_v3_complete_html_report(
            teen, language="en", return_summary=True, work_package="v3_34page"
        )
        self.assertIn("30–45 min", html_teen)
        self.assertIn("8–10 hours", html_teen)

    # QA2 Acceptance Gate: SVG card-boundary containment (Page 8 + all 34 pages),
    # zero text collisions across all 34 EN/BN pages, and single-line Page 1 cover edition pill.
    def test_10_svg_card_boundary_text_collision_and_cover_pill_all_34_pages(self):
        assessment = self._create_assessment("TM-34P-BND", with_full_data=True)
        for lang in ("en", "bn"):
            pdf_bytes, summary = generate_v3_complete_pdf_report(
                assessment,
                report_version=1,
                language=lang,
                return_summary=True,
                work_package="v3_34page",
                extra_data={"is_synthetic_fixture": True},
            )
            self.assertEqual(summary["page_count"], 34)
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            try:
                # 1. Cover Page 1 edition pill must render cleanly on ONE horizontal line (no hyphen wrap)
                p1 = doc[0]
                hero_edition_lines = []
                for blk in p1.get_text("dict").get("blocks", []):
                    for ln in blk.get("lines", []):
                        lt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                        if ln["bbox"][1] < 130 and ("v3.4" in lt or "34page" in lt or "Illustrated Edition" in lt or "সংস্করণ" in lt):
                            hero_edition_lines.append((lt, ln["bbox"]))
                self.assertEqual(
                    len(hero_edition_lines),
                    1,
                    f"{lang.upper()} Page 1 edition pill wrapped onto multiple lines: {hero_edition_lines}",
                )
                self.assertIn("v3.4-final-34page", hero_edition_lines[0][0])

                # 2. Explicit Page 8 Arch/Loop/Whorl triptych card-containment gate (>= 5pt clear side margins)
                p8 = doc[7]
                p8_cards = []
                for dr in p8.get_drawings():
                    r = dr.get("rect")
                    if r and 140 <= r.width <= 190 and 130 <= r.height <= 200 and dr.get("color") is not None:
                        if not any(abs(r.x0 - u.x0) < 2 and abs(r.y0 - u.y0) < 2 for u in p8_cards):
                            p8_cards.append(r)
                self.assertEqual(len(p8_cards), 3, f"{lang.upper()} Page 8 expected 3 pattern cards, found {len(p8_cards)}")
                p8_band_top = min(c.y0 for c in p8_cards)
                p8_band_bot = max(c.y1 for c in p8_cards)
                p8_text_checked = 0
                for blk in p8.get_text("dict").get("blocks", []):
                    for ln in blk.get("lines", []):
                        for sp in ln.get("spans", []):
                            txt = sp.get("text", "").strip()
                            if not txt:
                                continue
                            x0, y0, x1, y1 = sp["bbox"]
                            if y0 >= p8_band_top - 1 and y1 <= p8_band_bot + 1:
                                cx = (x0 + x1) / 2.0
                                owner = [c for c in p8_cards if c.x0 <= cx <= c.x1]
                                self.assertEqual(len(owner), 1, f"{lang.upper()} P8 span '{txt}' outside card columns")
                                card = owner[0]
                                self.assertGreaterEqual(
                                    x0,
                                    card.x0 + 5.0,
                                    f"{lang.upper()} P8 text '{txt}' crosses/crowds left border of card ({x0:.1f} vs {card.x0:.1f})",
                                )
                                self.assertLessEqual(
                                    x1,
                                    card.x1 - 5.0,
                                    f"{lang.upper()} P8 text '{txt}' crosses/crowds right border of card ({x1:.1f} vs {card.x1:.1f})",
                                )
                                p8_text_checked += 1
                self.assertGreaterEqual(p8_text_checked, 15, f"{lang.upper()} P8 expected 15 wrapped card text lines")

                # 3. All-34-page SVG/card boundary overflow & text-to-text collision audit
                for idx in range(doc.page_count):
                    page = doc[idx]
                    pno = idx + 1
                    spans = []
                    for blk in page.get_text("dict").get("blocks", []):
                        for ln in blk.get("lines", []):
                            for sp in ln.get("spans", []):
                                txt = sp.get("text", "").strip()
                                if not txt:
                                    continue
                                x0, y0, x1, y1 = sp["bbox"]
                                spans.append((x0, y0, x1, y1, txt))

                    # 3a. Text-to-text overlap/collision check
                    for i in range(len(spans)):
                        ax0, ay0, ax1, ay1, at = spans[i]
                        for j in range(i + 1, len(spans)):
                            bx0, by0, bx1, by1, bt = spans[j]
                            ix = min(ax1, bx1) - max(ax0, bx0)
                            iy = min(ay1, by1) - max(ay0, by0)
                            min_h = min(ay1 - ay0, by1 - by0)
                            if ix > 3.5 and iy > max(2.5, min_h * 0.35):
                                self.fail(
                                    f"{lang.upper()} Page {pno} text collision: '{at}' overlaps '{bt}' "
                                    f"(ix={ix:.1f}pt, iy={iy:.1f}pt)"
                                )

                    # 3b. Bordered SVG/HTML card horizontal containment check
                    rects = []
                    for dr in page.get_drawings():
                        r = dr.get("rect")
                        if r and 45 <= r.width <= 320 and 25 <= r.height <= 260 and dr.get("color") is not None:
                            rects.append(r)
                    for x0, y0, x1, y1, txt in spans:
                        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                        cands = [r for r in rects if r.x0 <= cx <= r.x1 and r.y0 <= cy <= r.y1]
                        if not cands:
                            continue
                        box = min(cands, key=lambda r: r.width * r.height)
                        self.assertGreaterEqual(
                            x0,
                            box.x0 - 0.5,
                            f"{lang.upper()} Page {pno} span '{txt}' extends past left card boundary ({x0:.1f} < {box.x0:.1f})",
                        )
                        self.assertLessEqual(
                            x1,
                            box.x1 + 0.5,
                            f"{lang.upper()} Page {pno} span '{txt}' extends past right card boundary ({x1:.1f} > {box.x1:.1f})",
                        )
            finally:
                doc.close()

    # Release Gate Security Check: Synthetic-fixture mode CANNOT be enabled via HTTP params,
    # POST fields, or editable assessment/questionnaire fields; existing reports stay default.
    def test_11_http_requests_and_editable_fields_cannot_enable_synthetic_fixture_and_defaults_preserved(self):
        assessment = self._create_assessment("TM-34P-NOSYN", with_full_data=True)
        # Attempt to inject synthetic flag into editable questionnaire JSON fields
        q = assessment.questionnaires.first()
        q.personal_interests["is_synthetic_fixture"] = True
        q.parent_observations["is_synthetic_fixture"] = True
        q.counsellor_observations["is_synthetic_fixture"] = True
        q.save()
        # Delete one digit crop so missing real digit MUST stay "No Image File", never illustrative SVG
        FingerprintCrop.objects.filter(assessment=assessment, finger="L_LITTLE").delete()

        report = AssessmentReport.objects.create(
            assessment=assessment, version=1, generated_by=self.staff_a
        )
        client_a = Client()
        client_a.login(email="staff34a@teachermitra.com", password="testpassword123")

        # 1. Attempt to force synthetic mode via GET query parameters on report_download
        dl_url = reverse("assessments:report_download", args=[assessment.reference, report.version])
        resp = client_a.get(
            f"{dl_url}?lang=en&schema=v3_34page&is_synthetic_fixture=true&synthetic=1&preview=true"
        )
        self.assertEqual(resp.status_code, 200)
        doc = pymupdf.open(stream=resp.content, filetype="pdf")
        try:
            self.assertEqual(doc.page_count, 34)
            full_text = "\n".join(p.get_text("text") for p in doc)
            self.assertNotIn("ILLUSTRATIVE — NOT A REAL FINGERPRINT", full_text)
            self.assertNotIn("SYNTHETIC DESIGN FIXTURE", full_text)
            self.assertIn("No Image File", full_text)
        finally:
            doc.close()

        # 2. Partner role cannot call generate_report_view (RBAC), and SUPER_ADMIN posting
        #    is_synthetic_fixture=true still produces a strictly non-synthetic real report.
        gen_url = reverse("assessments:generate_report", args=[assessment.reference])
        partner_post = client_a.post(gen_url, data={"schema": "v3_34page", "is_synthetic_fixture": "true"})
        self.assertEqual(partner_post.status_code, 302)
        self.assertEqual(AssessmentReport.objects.filter(assessment=assessment).count(), 1)

        client_admin = Client()
        client_admin.login(email="admin34@teachermitra.com", password="testpassword123")
        post_resp = client_admin.post(
            gen_url,
            data={"schema": "v3_34page", "is_synthetic_fixture": "true", "synthetic": "1"},
        )
        self.assertEqual(post_resp.status_code, 302)
        newest = AssessmentReport.objects.filter(assessment=assessment).order_by("-version").first()
        self.assertIsNotNone(newest)
        self.assertEqual(newest.version, 2)
        self.assertIn("is_synthetic_fixture", newest.summary_data)
        self.assertFalse(newest.summary_data["is_synthetic_fixture"])
        self.assertEqual(newest.summary_data.get("work_package_edition"), "v3.4-final-34page")
        newest.file.seek(0)
        doc2 = pymupdf.open(stream=newest.file.read(), filetype="pdf")
        try:
            self.assertEqual(doc2.page_count, 34)
            txt2 = "\n".join(p.get_text("text") for p in doc2)
            self.assertNotIn("ILLUSTRATIVE — NOT A REAL FINGERPRINT", txt2)
            self.assertIn("No Image File", txt2)
        finally:
            doc2.close()

        # 3. Default report generation (no schema param) must NOT default to v3_34page
        def_resp = client_admin.post(gen_url, data={})
        self.assertEqual(def_resp.status_code, 302)
        def_report = AssessmentReport.objects.filter(assessment=assessment).order_by("-version").first()
        self.assertEqual(def_report.version, 3)
        self.assertNotEqual(def_report.summary_data.get("work_package_edition"), "v3.4-final-34page")

    # Phase B UI Integration: Default selection preserved, 34-Page Illustrated EN/BN option
    # wired to existing generate_report & report_download endpoints, and legacy V2/V12/V3 intact.
    def test_12_phase_b_ui_controls_default_selection_and_bilingual_generation(self):
        assessment = self._create_assessment("TM-34P-UIGEN", with_full_data=True)
        assessment.status = Assessment.Status.REPORT_GENERATED
        assessment.save(update_fields=["status"])
        report = AssessmentReport.objects.create(
            assessment=assessment,
            version=1,
            generated_by=self.admin,
            summary_data={"work_package_edition": "v3.2-complete"},
        )

        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin34@teachermitra.com", password="testpassword123"))

        detail_url = reverse("assessments:detail", args=[assessment.reference])
        resp = admin_client.get(detail_url)
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode("utf-8")

        # 1. Existing editions & new flagship 34-page DMIT default preserved in generate form & top bar
        gen_url = reverse("assessments:generate_report", args=[assessment.reference])
        self.assertIn(f'action="{gen_url}"', html)
        self.assertIn('<option value="dmit_34" selected>34-Page Classic Illustrated DMIT Report (Default)</option>', html)
        self.assertIn('<option value="v3">TeacherMitra V3 Complete Report</option>', html)
        self.assertIn('<option value="en" selected>English</option>', html)
        self.assertIn(
            '<option value="v3_34page">34-Page Illustrated Report — English / Bengali</option>',
            html,
        )
        self.assertIn('<option value="v2">Legacy Report (v2 / v12 Archive)</option>', html)

        # 2. Download dropdown exposes existing V3 + new 34-Page EN/BN + Legacy v2 links
        dl_v1 = reverse("assessments:report_download", args=[assessment.reference, report.version])
        self.assertIn(f'{dl_v1}?lang=en&amp;schema=v3', html)
        self.assertIn(f'{dl_v1}?lang=bn&amp;schema=v3', html)
        self.assertIn(f'{dl_v1}?lang=en&amp;schema=v3_34page', html)
        self.assertIn(f'{dl_v1}?lang=bn&amp;schema=v3_34page', html)
        self.assertIn("34-Page Illustrated Report — English / Bengali", html)
        self.assertIn(f'{dl_v1}?lang=en&amp;schema=v2', html)
        self.assertIn(f'{dl_v1}?lang=bn&amp;schema=v2', html)

        # 3. POST generate_report with schema=v3_34page & lang=en redirects to EN 34-page download
        post_en = admin_client.post(gen_url, data={"schema": "v3_34page", "lang": "en"})
        self.assertEqual(post_en.status_code, 302)
        dl_v2 = reverse("assessments:report_download", args=[assessment.reference, 2])
        self.assertEqual(post_en.url, f"{dl_v2}?lang=en&schema=v3_34page")
        resp_en = admin_client.get(post_en.url)
        self.assertEqual(resp_en.status_code, 200)
        self.assertEqual(resp_en["Content-Type"], "application/pdf")
        doc_en = pymupdf.open(stream=resp_en.content, filetype="pdf")
        try:
            self.assertEqual(doc_en.page_count, 34)
        finally:
            doc_en.close()

        # 4. POST generate_report with schema=v3_34page & lang=bn redirects to BN 34-page download with Bengali font
        post_bn = admin_client.post(gen_url, data={"schema": "v3_34page", "lang": "bn"})
        self.assertEqual(post_bn.status_code, 302)
        dl_v3 = reverse("assessments:report_download", args=[assessment.reference, 3])
        self.assertEqual(post_bn.url, f"{dl_v3}?lang=bn&schema=v3_34page")
        resp_bn = admin_client.get(post_bn.url)
        self.assertEqual(resp_bn.status_code, 200)
        doc_bn = pymupdf.open(stream=resp_bn.content, filetype="pdf")
        try:
            self.assertEqual(doc_bn.page_count, 34)
            fonts_bn = {f[3].lower() for p in doc_bn for f in p.get_fonts()}
            self.assertTrue(any("bengali" in fn for fn in fonts_bn), f"Missing Bengali font: {fonts_bn}")
        finally:
            doc_bn.close()

        # 5. Detail page renders edition badge for newly generated 34-page version
        resp_after = admin_client.get(detail_url)
        self.assertContains(resp_after, "34-Page Illustrated")

        # 6. Invalid lang/schema rejected cleanly with 404
        self.assertEqual(admin_client.post(gen_url, data={"schema": "v3_34page", "lang": "fr"}).status_code, 404)
        self.assertEqual(admin_client.post(gen_url, data={"schema": "invalid_schema"}).status_code, 404)

        # 7. Existing V2, V12, and V3 downloads continue to work identically
        for schema_q, expected_pages in [("v2", 20), ("v12", 20), ("v3", 33)]:
            r_compat = admin_client.get(f"{dl_v1}?lang=en&schema={schema_q}")
            self.assertEqual(r_compat.status_code, 200)
            d_compat = pymupdf.open(stream=r_compat.content, filetype="pdf")
            try:
                self.assertEqual(d_compat.page_count, expected_pages)
            finally:
                d_compat.close()

    # Phase B UI Security: Permission-gated controls (staff vs partner vs counsellor),
    # unauthenticated redirect, cross-tenant denial, and strict consent gating.
    def test_13_phase_b_ui_permissions_cross_tenant_and_consent_gating(self):
        assessment = self._create_assessment("TM-34P-UIPERM", with_full_data=True)
        assessment.status = Assessment.Status.REPORT_GENERATED
        assessment.save(update_fields=["status"])
        report = AssessmentReport.objects.create(
            assessment=assessment,
            version=1,
            generated_by=self.admin,
            summary_data={"work_package_edition": "v3.2-complete"},
        )

        detail_url = reverse("assessments:detail", args=[assessment.reference])
        gen_url = reverse("assessments:generate_report", args=[assessment.reference])
        dl_url = reverse("assessments:report_download", args=[assessment.reference, report.version])

        # 1. Unauthenticated requests redirect to login (never expose UI or PDFs)
        anon = Client()
        for url in (detail_url, f"{dl_url}?lang=en&schema=v3_34page", f"{dl_url}?lang=bn&schema=v3_34page"):
            r = anon.get(url)
            self.assertEqual(r.status_code, 302)
            self.assertIn("/accounts/login/", r.url)
        r_anon_post = anon.post(gen_url, data={"schema": "v3_34page"})
        self.assertEqual(r_anon_post.status_code, 302)
        self.assertIn("/accounts/login/", r_anon_post.url)

        # 2. Partner A (same centre, can_review=False): sees Download PDF options (including 34-page),
        #    must NOT see top or panel Generate Report controls, and cannot POST generate_report.
        partner_a_client = Client()
        self.assertTrue(partner_a_client.login(email="staff34a@teachermitra.com", password="testpassword123"))
        resp_pa = partner_a_client.get(detail_url)
        self.assertEqual(resp_pa.status_code, 200)
        html_pa = resp_pa.content.decode("utf-8")
        self.assertNotIn('id="top-generate-report-form"', html_pa)
        self.assertNotIn('id="panel-generate-report-form"', html_pa)
        self.assertNotIn('id="report-schema-select"', html_pa)
        self.assertNotIn("Generate Report PDF", html_pa)
        self.assertNotIn("Generate V3 Report PDF", html_pa)
        self.assertIn(f"{dl_url}?lang=en&amp;schema=v3_34page", html_pa)
        self.assertIn(f"{dl_url}?lang=bn&amp;schema=v3_34page", html_pa)
        # Permitted partner can download existing report in 34-page format
        self.assertEqual(partner_a_client.get(f"{dl_url}?lang=en&schema=v3_34page").status_code, 200)
        # Partner POST to generate_report must not create a new report
        partner_a_client.post(gen_url, data={"schema": "v3_34page", "lang": "en"})
        self.assertEqual(AssessmentReport.objects.filter(assessment=assessment).count(), 1)

        # 3. Assigned Counsellor (can_review=True) & Administrator with GRANTED consent:
        #    both see top & panel generate forms (with V3 default) and can generate reports.
        counsellor = User.objects.create_user(
            email="counsellor34@teachermitra.com",
            password="testpassword123",
            name="Assigned Counsellor",
            role=User.Role.COUNSELLOR,
        )
        assessment.assigned_counsellor = counsellor
        assessment.save(update_fields=["assigned_counsellor"])
        c_client = Client()
        self.assertTrue(c_client.login(email="counsellor34@teachermitra.com", password="testpassword123"))
        resp_c = c_client.get(detail_url)
        self.assertEqual(resp_c.status_code, 200)
        html_c = resp_c.content.decode("utf-8")
        self.assertIn('id="top-generate-report-form"', html_c)
        self.assertIn('id="panel-generate-report-form"', html_c)
        self.assertIn('<option value="dmit_34" selected>34-Page Classic Illustrated DMIT Report (Default)</option>', html_c)
        self.assertIn("34-Page Illustrated Report — English / Bengali", html_c)
        post_c = c_client.post(gen_url, data={"schema": "v3_34page", "lang": "en"})
        self.assertEqual(post_c.status_code, 302)
        self.assertEqual(AssessmentReport.objects.filter(assessment=assessment).count(), 2)

        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin34@teachermitra.com", password="testpassword123"))
        resp_adm = admin_client.get(detail_url)
        self.assertEqual(resp_adm.status_code, 200)
        html_adm = resp_adm.content.decode("utf-8")
        self.assertIn('id="top-generate-report-form"', html_adm)
        self.assertIn('id="panel-generate-report-form"', html_adm)
        self.assertIn('<option value="dmit_34" selected>34-Page Classic Illustrated DMIT Report (Default)</option>', html_adm)
        post_adm = admin_client.post(gen_url, data={"schema": "v3"})
        self.assertEqual(post_adm.status_code, 302)
        self.assertEqual(AssessmentReport.objects.filter(assessment=assessment).count(), 3)

        # 4. Cross-tenant Partner B: blocked from detail (403), generate (403), and download (404)
        partner_b_client = Client()
        self.assertTrue(partner_b_client.login(email="staff34b@teachermitra.com", password="testpassword123"))
        self.assertEqual(partner_b_client.get(detail_url).status_code, 403)
        self.assertEqual(partner_b_client.post(gen_url, data={"schema": "v3_34page"}).status_code, 403)
        self.assertEqual(partner_b_client.get(f"{dl_url}?lang=en&schema=v3_34page").status_code, 404)
        self.assertEqual(partner_b_client.get(f"{dl_url}?lang=bn&schema=v3_34page").status_code, 404)

        # 5. Consent gating: PENDING and REVOKED hide top form, panel form, and download controls
        #    for both administrators and counsellors, and block direct POST & GET server-side.
        baseline_count = AssessmentReport.objects.filter(assessment=assessment).count()
        for bad_consent in (Assessment.ConsentStatus.PENDING, Assessment.ConsentStatus.REVOKED):
            assessment.consent_status = bad_consent
            assessment.save(update_fields=["consent_status"])
            for role_client in (admin_client, c_client):
                r_det = role_client.get(detail_url)
                self.assertEqual(r_det.status_code, 200)
                h_det = r_det.content.decode("utf-8")
                self.assertNotIn('id="top-generate-report-form"', h_det)
                self.assertNotIn('id="panel-generate-report-form"', h_det)
                self.assertNotIn("Generate V3 Report PDF", h_det)
                self.assertNotIn("Generate Report PDF", h_det)
                self.assertNotIn('id="report-schema-select"', h_det)
                self.assertNotIn("Download PDF", h_det)
                self.assertNotIn("schema=v3_34page", h_det)
                self.assertNotIn(dl_url, h_det)
                # Direct POST requests without valid consent remain blocked server-side
                for post_payload in ({}, {"schema": "v3"}, {"schema": "v3_34page", "lang": "en"}):
                    r_post = role_client.post(gen_url, data=post_payload)
                    self.assertEqual(r_post.status_code, 302)
                    self.assertEqual(r_post.url, detail_url)
                    self.assertEqual(AssessmentReport.objects.filter(assessment=assessment).count(), baseline_count)
                # Direct GET report download requests remain blocked with 404
                self.assertEqual(role_client.get(f"{dl_url}?lang=en&schema=v3_34page").status_code, 404)
                self.assertEqual(role_client.get(f"{dl_url}?lang=bn&schema=v3_34page").status_code, 404)

    # Phase B Safe Handling: Pre-review pending assessments hide generate controls;
    # reviewed-but-incomplete assessments show honest incomplete notice & generate honest incomplete 34-page PDF.
    def test_14_phase_b_ui_pending_and_incomplete_assessment_safe_handling(self):
        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin34@teachermitra.com", password="testpassword123"))

        # 1. Pre-review pending assessment (AWAITING_UPLOAD / AWAITING_REVIEW): no generate form rendered
        pending = self._create_assessment("TM-34P-UIPND", with_full_data=False)
        for pending_status in (Assessment.Status.AWAITING_UPLOAD, Assessment.Status.AWAITING_REVIEW):
            pending.status = pending_status
            pending.save(update_fields=["status"])
            resp = admin_client.get(reverse("assessments:detail", args=[pending.reference]))
            self.assertEqual(resp.status_code, 200)
            html = resp.content.decode("utf-8")
            self.assertNotIn('id="report-schema-select"', html)
            self.assertNotIn("schema=v3_34page", html)

        # 2. Reviewed assessment with incomplete questionnaire/fingerprints: shows honest notice and generates honest incomplete 34-page PDF
        pending.status = Assessment.Status.REVIEWED
        pending.save(update_fields=["status"])
        resp_rev = admin_client.get(reverse("assessments:detail", args=[pending.reference]))
        self.assertEqual(resp_rev.status_code, 200)
        self.assertContains(resp_rev, 'id="report-incomplete-hint"')
        self.assertContains(resp_rev, "34-Page Illustrated Report — English / Bengali")

        gen_url = reverse("assessments:generate_report", args=[pending.reference])
        post_inc = admin_client.post(gen_url, data={"schema": "v3_34page", "lang": "en"})
        self.assertEqual(post_inc.status_code, 302)
        dl_inc = admin_client.get(post_inc.url)
        self.assertEqual(dl_inc.status_code, 200)
        doc_inc = pymupdf.open(stream=dl_inc.content, filetype="pdf")
        try:
            self.assertEqual(doc_inc.page_count, 34)
            txt = "\n".join(p.get_text("text") for p in doc_inc)
            self.assertNotIn("ILLUSTRATIVE — NOT A REAL FINGERPRINT", txt)
            self.assertNotIn("Digital Distraction Assessment", txt)
            self.assertIn("Pending", txt)
        finally:
            doc_inc.close()

    # Phase B Redirect Compatibility: Verify exact pre-Phase-B redirect contracts for
    # no schema, v2, v12, v3, and v3_34page (plus explicit BN opt-in).
    def test_15_phase_b_generate_report_redirect_compatibility(self):
        assessment = self._create_assessment("TM-34P-REDIR", with_full_data=True)
        admin_client = Client()
        self.assertTrue(admin_client.login(email="admin34@teachermitra.com", password="testpassword123"))
        gen_url = reverse("assessments:generate_report", args=[assessment.reference])

        cases = [
            # (post_data, expected_query_suffix, expected_pages, expect_34p_edition)
            ({}, "", 20, False),
            ({"schema": "v2"}, "", 20, False),
            ({"schema": "v12"}, "", 20, False),
            ({"schema": "v3"}, "?lang=en&schema=v3", 33, False),
            ({"schema": "v3_34page"}, "?lang=en&schema=v3_34page", 34, True),
            ({"schema": "v3_34page", "lang": "bn"}, "?lang=bn&schema=v3_34page", 34, True),
            ({"schema": "v2", "lang": "bn"}, "?lang=bn&schema=v2", 20, False),
        ]
        for expected_version, (payload, expected_qs, expected_pages, expect_34p) in enumerate(cases, start=1):
            resp = admin_client.post(gen_url, data=payload)
            self.assertEqual(resp.status_code, 302, f"Failed POST for payload={payload}")
            base_dl = reverse("assessments:report_download", args=[assessment.reference, expected_version])
            self.assertEqual(resp.url, f"{base_dl}{expected_qs}", f"Redirect mismatch for payload={payload}")
            dl_resp = admin_client.get(resp.url)
            self.assertEqual(dl_resp.status_code, 200)
            self.assertEqual(dl_resp["Content-Type"], "application/pdf")
            doc = pymupdf.open(stream=dl_resp.content, filetype="pdf")
            try:
                self.assertEqual(doc.page_count, expected_pages, f"Page count mismatch for payload={payload}")
            finally:
                doc.close()
            rep = AssessmentReport.objects.get(assessment=assessment, version=expected_version)
            if expect_34p:
                self.assertEqual(rep.summary_data.get("work_package_edition"), "v3.4-final-34page")
            else:
                self.assertNotEqual(rep.summary_data.get("work_package_edition"), "v3.4-final-34page")
