#!/usr/bin/env python3
"""
TeacherMitra V3 — Isolated Linux PDF Release Gate Verification Script
=====================================================================
Runs against an isolated CI/test database (NEVER production credentials or media)
inside a rolled-back transaction to verify:
  - Non-root execution and Chromium sandbox compatibility
  - PyMuPDF version and import integrity
  - Completed EN & BN V3 PDF generation (33 pages)
  - Pending EN & BN V3 PDF generation (29 pages)
  - Legacy V2/V12 report compatibility (20 pages)
  - Biometric consent enforcement (`PermissionError` when not GRANTED)
  - A4 geometry, safe footer margins (<= 822pt), 1-to-1 bookmarks, Bengali font
    embedding, radar chart label legibility (>= 8.0pt), and zero secret/media leaks.
"""

import io
import json
import os
import platform
import sys
from datetime import date, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

import pymupdf
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.db import transaction
from django.utils import timezone

from apps.accounts.models import User
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    AssessmentQuestionnaire,
    FingerprintCrop,
    FingerprintSheet,
    PersonalDevelopmentGoal,
)
from apps.assessments.services.html_report_generator import get_chromium_executable
from apps.assessments.services.report_generator import generate_assessment_report
from apps.assessments.services.v3_complete_report import (
    generate_v3_complete_html_report,
    generate_v3_complete_pdf_report,
)
from apps.assessments.services.dmit_34_report import (
    generate_dmit_34_html_report,
    generate_dmit_34_pdf_report,
)


def make_dummy_jpeg() -> bytes:
    img = Image.new("RGB", (180, 220), color=(240, 244, 248))
    draw = ImageDraw.Draw(img)
    for r in range(18, 76, 10):
        draw.ellipse((90 - r, 110 - r, 90 + r, 110 + r), outline=(30, 64, 175), width=2)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return buf.getvalue()


def audit_pdf(pdf_bytes: bytes, summary: dict, html_str: str, label: str, is_bn: bool, secret: str, check_radar: bool):
    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    errors = []
    if doc.page_count != summary["expected_page_count"]:
        errors.append(f"page_count={doc.page_count} != expected={summary['expected_page_count']}")
    toc = doc.get_toc()
    if len(toc) != doc.page_count:
        errors.append(f"bookmarks={len(toc)} != pages={doc.page_count}")

    max_y1 = 0.0
    fonts = set()
    full_text = []
    for idx, page in enumerate(doc, start=1):
        if abs(page.rect.width - 595.28) > 1.5 or abs(page.rect.height - 841.89) > 1.5:
            errors.append(f"P{idx} non-A4: {page.rect.width:.1f}x{page.rect.height:.1f}")
        for f in page.get_fonts():
            fonts.add(f[3])
        full_text.append(page.get_text("text"))
        for b in page.get_text("dict").get("blocks", []):
            if b.get("type") != 0:
                continue
            for ln in b.get("lines", []):
                for s in ln.get("spans", []):
                    if s.get("text", "").strip():
                        max_y1 = max(max_y1, float(s["bbox"][3]))
                        if check_radar and idx == 16:
                            txt = s["text"].strip()
                            if txt in ("25%", "50%", "75%", "100%", "২৫%", "৫০%", "৭৫%", "১০০%"):
                                if float(s["size"]) < 8.0:
                                    errors.append(f"P16 radar label '{txt}' too small: {s['size']:.2f}pt")

    if max_y1 > 822.0:
        errors.append(f"footer overflow max_y1={max_y1:.1f}pt > 822.0pt")
    if is_bn and not any("bengali" in f.lower() for f in fonts):
        errors.append("NotoSansBengali font not embedded in Bengali PDF")
    joined = "\n".join(full_text)
    if secret in joined or secret in html_str:
        errors.append("internal counsellor_notes leaked into output")
    if 'src="http://' in html_str.lower() or 'src="https://' in html_str.lower() or 'src="/media/' in html_str.lower():
        errors.append("public media or external image URL detected in HTML")

    result = {
        "label": label,
        "pages": doc.page_count,
        "bookmarks": len(toc),
        "max_y1_pt": round(max_y1, 1),
        "has_bengali_font": any("bengali" in f.lower() for f in fonts),
        "errors": errors,
    }
    doc.close()
    return result


def audit_34page_qa2_gates(pdf_bytes: bytes, summary: dict, html_str: str, label: str, is_bn: bool, secret: str):
    """Runs all core Linux PDF checks plus 34-page QA2 Page 1/8/16/29 and collision gates."""
    base = audit_pdf(pdf_bytes, summary, html_str, label, is_bn, secret, check_radar=True)
    errors = list(base["errors"])

    doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    try:
        if doc.page_count != 34:
            errors.append(f"34page expected exactly 34 pages, got {doc.page_count}")

        # Page 1 single-line edition pill check
        p1 = doc[0]
        hero_lines = []
        for blk in p1.get_text("dict").get("blocks", []):
            for ln in blk.get("lines", []):
                lt = "".join(sp.get("text", "") for sp in ln.get("spans", [])).strip()
                if ln["bbox"][1] < 130 and ("v3.4" in lt or "34page" in lt or "Illustrated Edition" in lt or "সংস্করণ" in lt):
                    hero_lines.append(lt)
        if len(hero_lines) != 1 or "v3.4-final-34page" not in hero_lines[0]:
            errors.append(f"P1 edition pill wrapped or missing version: {hero_lines}")

        # Page 8 Arch/Loop/Whorl card-boundary containment (>= 5pt clear left & right margins)
        p8 = doc[7]
        p8_cards = []
        for dr in p8.get_drawings():
            r = dr.get("rect")
            if r and 140 <= r.width <= 190 and 130 <= r.height <= 200 and dr.get("color") is not None:
                if not any(abs(r.x0 - u.x0) < 2 and abs(r.y0 - u.y0) < 2 for u in p8_cards):
                    p8_cards.append(r)
        if len(p8_cards) != 3:
            errors.append(f"P8 expected 3 pattern cards, found {len(p8_cards)}")
        else:
            top, bot = min(c.y0 for c in p8_cards), max(c.y1 for c in p8_cards)
            for blk in p8.get_text("dict").get("blocks", []):
                for ln in blk.get("lines", []):
                    for sp in ln.get("spans", []):
                        txt = sp.get("text", "").strip()
                        if not txt:
                            continue
                        x0, y0, x1, y1 = sp["bbox"]
                        if y0 >= top - 1 and y1 <= bot + 1:
                            cx = (x0 + x1) / 2.0
                            owner = [c for c in p8_cards if c.x0 <= cx <= c.x1]
                            if len(owner) != 1:
                                errors.append(f"P8 text '{txt}' outside card columns")
                            else:
                                c = owner[0]
                                if x0 < c.x0 + 5.0 or x1 > c.x1 - 5.0:
                                    errors.append(
                                        f"P8 text '{txt}' crosses/crowds card border "
                                        f"(x0={x0:.1f} vs {c.x0:.1f}, x1={x1:.1f} vs {c.x1:.1f})"
                                    )

        # Page 29 SWOT provenance check (zero fabricated assessments)
        full_text = "\n".join(p.get_text("text") for p in doc)
        for forbidden in (
            "Digital Distraction Assessment",
            "Counsellor Academic Risk Evaluation",
            "Pedagogical Framework (TeacherMitra Study Architecture)",
        ):
            if forbidden in full_text or forbidden in html_str:
                errors.append(f"Fabricated SWOT label detected: {forbidden}")

        # Zero stray English SVG diagram text inside Bengali 34-page PDF
        if is_bn:
            for stray_en in ("Praise Effort", "School Subjects", "Classroom Support", "Build on Strengths", "Physical Anatomy"):
                if stray_en in full_text:
                    errors.append(f"Untranslated English SVG label leaked into BN PDF: {stray_en}")
    finally:
        doc.close()

    base["errors"] = errors
    return base


def main():
    out_dir = Path(os.environ.get("V3_GATE_OUT_DIR", str(REPO_ROOT / "ci_v3_pdfs")))
    out_dir.mkdir(parents=True, exist_ok=True)

    is_root = hasattr(os, "geteuid") and os.geteuid() == 0
    if is_root:
        raise SystemExit("FAIL: PDF gate must never run as root.")

    browser_bin = get_chromium_executable()
    env_info = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "pymupdf": pymupdf.__version__,
        "chromium_bin": browser_bin,
        "chrome_no_sandbox_env": os.environ.get("CHROME_NO_SANDBOX", "unset"),
        "running_as_root": is_root,
    }
    print("ENV:", json.dumps(env_info, indent=2))

    secret_note = "CI_INTERNAL_STAFF_SECRET_DO_NOT_LEAK_4411"
    results = []

    with transaction.atomic():
        user, _ = User.objects.get_or_create(
            email="ci_v3_gate@teachermitra.local",
            defaults={"name": "CI Assessor", "role": "SUPER_ADMIN", "is_active": True},
        )
        centre, _ = AssessmentCentre.objects.get_or_create(
            code="TM-CCIV31",
            defaults={"name": "TeacherMitra CI Centre", "city": "Kolkata", "state": "West Bengal"},
        )

        # 1. Completed assessment
        a_comp = Assessment.objects.create(
            reference="TM-ACIV301",
            centre=centre,
            student_name="Aarohi Sen",
            date_of_birth=date(2013, 6, 15),
            gender="FEMALE",
            is_minor=True,
            guardian_name="Subrata Sen",
            guardian_relationship="Father",
            consent_status=Assessment.ConsentStatus.GRANTED,
            consent_recorded_at=timezone.now(),
            consent_recorded_by=user,
            status=Assessment.Status.REVIEWED,
            counsellor_observations="Attentive analytical curiosity during session.",
            recommendations="Follow 45-min Pomodoro routine and Cornell notes.",
            counsellor_notes=secret_note,
            follow_up_date=date.today() + timedelta(days=30),
            created_by=user,
            assigned_counsellor=user,
        )
        sheet = FingerprintSheet.objects.create(
            assessment=a_comp, original_filename="ci.jpg", processing_status="SUCCESS", uploaded_by=user
        )
        jpg = make_dummy_jpeg()
        for f_code, _ in FingerprintCrop.Finger.choices:
            crop = FingerprintCrop.objects.create(
                sheet=sheet, assessment=a_comp, finger=f_code, quality_status="CLEAR",
                sharpness_score=140.0, contrast_score=60.0, pattern="LOOP",
                reviewed_by=user, reviewed_at=timezone.now(),
            )
            crop.image_file.save(f"ci_{f_code}.jpg", ContentFile(jpg), save=True)

        AssessmentQuestionnaire.objects.create(
            assessment=a_comp, version=1, respondent_type="COMBINED", status="COMPLETED",
            completed_by=user, completed_at=timezone.now(),
            personal_interests={"favorite_subjects": "Mathematics, Computer Science", "difficult_subjects": "History", "hobbies": "Chess, robotics"},
            learning_preferences={k: 4 for k in ("visual_materials", "listening_discussion", "reading_writing", "hands_on_demos", "individual_study", "collaborative_study", "practice_problem_solving")},
            study_habits={"study_schedule": "6 PM - 8 PM", "revision_frequency": "Weekly"},
            personality_reflection={"eagle_1": 4, "owl_1": 5, "peacock_1": 3, "dove_1": 4, "teamwork": "Strong"},
            multiple_intelligences={"linguistic": 3.5, "logical_mathematical": 5, "visual_spatial": 4.5, "bodily_kinesthetic": 4, "musical": 2.5, "interpersonal": 3.5, "intrapersonal": 4, "naturalistic": 4},
            career_exploration={"career_areas_of_interest": "Robotics, Software Engineering"},
            parent_observations={"observed_strengths": "Patient and curious"},
            counsellor_observations={"interview_notes": "Engaged throughout"},
        )
        PersonalDevelopmentGoal.objects.create(
            assessment=a_comp, timeframe="30_DAYS",
            goal_title="Daily 45-Min Focus Block",
            why_it_matters="Builds distraction-free study consistency.",
            action_steps="Complete two 45-min blocks with a 10-min break.",
            target_date=date.today() + timedelta(days=30),
        )

        # 2. Pending assessment
        a_pend = Assessment.objects.create(
            reference="TM-ACIV302",
            centre=centre,
            student_name="Rohan Das",
            date_of_birth=date(2014, 2, 10),
            gender="MALE",
            is_minor=True,
            guardian_name="Amit Das",
            guardian_relationship="Father",
            consent_status=Assessment.ConsentStatus.GRANTED,
            consent_recorded_at=timezone.now(),
            consent_recorded_by=user,
            status=Assessment.Status.REVIEWED,
            counsellor_notes=secret_note,
            created_by=user,
        )

        # Generate & audit all 4 mandatory V3.2 Complete PDFs (existing production baseline)
        for obj, prefix, check_r in [(a_comp, "Completed", True), (a_pend, "Pending", False)]:
            for lang in ("en", "bn"):
                extra = {"is_synthetic_fixture": True}
                html_s, _ = generate_v3_complete_html_report(obj, 1, extra, lang, return_summary=True, work_package="complete")
                pdf_b, summ = generate_v3_complete_pdf_report(obj, 1, extra, lang, return_summary=True, work_package="complete")
                out_file = out_dir / f"TeacherMitra_V3_Linux_{prefix}_{lang.upper()}.pdf"
                out_file.write_bytes(pdf_b)
                results.append(audit_pdf(pdf_b, summ, html_s, f"V3Complete_{prefix}_{lang.upper()}", lang == "bn", secret_note, check_r))

        # Generate & audit all 4 mandatory V3.4 Final 34-Page PDFs (Completed & Incomplete, EN & BN)
        for obj, prefix in [(a_comp, "Completed"), (a_pend, "Incomplete")]:
            for lang in ("en", "bn"):
                extra = {"is_synthetic_fixture": True}
                html_s, _ = generate_v3_complete_html_report(obj, 1, extra, lang, return_summary=True, work_package="v3_34page")
                pdf_b, summ = generate_v3_complete_pdf_report(obj, 1, extra, lang, return_summary=True, work_package="v3_34page")
                out_file = out_dir / f"TeacherMitra_V3_34Page_Linux_{prefix}_{lang.upper()}.pdf"
                out_file.write_bytes(pdf_b)
                results.append(audit_34page_qa2_gates(pdf_b, summ, html_s, f"V3_34Page_{prefix}_{lang.upper()}", lang == "bn", secret_note))

        # Generate & audit TeacherMitra 34-Page Classic Illustrated DMIT PDFs (Completed & Incomplete, EN & BN)
        for obj, prefix in [(a_comp, "Completed"), (a_pend, "Incomplete")]:
            for lang in ("en", "bn"):
                html_s, _ = generate_dmit_34_html_report(obj, 1, None, lang, return_summary=True)
                pdf_b, summ = generate_dmit_34_pdf_report(obj, 1, None, lang, return_summary=True)
                out_file = out_dir / f"TeacherMitra_DMIT34_Linux_{prefix}_{lang.upper()}.pdf"
                out_file.write_bytes(pdf_b)
                results.append(audit_pdf(pdf_b, summ, html_s, f"DMIT34_{prefix}_{lang.upper()}", lang == "bn", secret_note, False))

        # Verify real-student non-synthetic mode (extra_data=None) NEVER renders illustrative fingerprint diagrams
        real_html, real_summ = generate_v3_complete_html_report(a_comp, 1, None, "en", return_summary=True, work_package="v3_34page")
        assert not real_summ["is_synthetic_fixture"], "Real student mode unexpectedly flagged as synthetic!"
        assert "ILLUSTRATIVE — NOT A REAL FINGERPRINT" not in real_html, "Illustrative fingerprint tag leaked into real report!"
        assert "fp_ref_loop.svg" not in real_html, "Illustrative SVG diagram leaked into real report!"

        # Verify legacy V2/V12 compatibility
        legacy_pdf = generate_assessment_report(a_comp, report_version=1, language="en")
        legacy_doc = pymupdf.open(stream=legacy_pdf, filetype="pdf")
        legacy_pages = legacy_doc.page_count
        legacy_doc.close()
        assert legacy_pages == 20, f"Expected 20-page legacy PDF, got {legacy_pages}"

        # Verify consent gate blocks unconsented V3 & V3_34page generation
        a_pend.consent_status = Assessment.ConsentStatus.REVOKED
        a_pend.save()
        consent_blocked = False
        for wp in ("complete", "v3_34page"):
            blocked_wp = False
            try:
                generate_v3_complete_html_report(a_pend, work_package=wp)
            except PermissionError:
                blocked_wp = True
            assert blocked_wp, f"Consent gate failed to raise PermissionError for work_package={wp}!"
        consent_blocked = True

        transaction.set_rollback(True)

    print("RESULTS:", json.dumps({"legacy_en_pages": legacy_pages, "consent_gate_blocked": consent_blocked, "v3_pdfs": results}, indent=2))
    total_errors = sum(len(r["errors"]) for r in results)
    if total_errors > 0:
        raise SystemExit(f"FAIL: {total_errors} PDF validation error(s) detected.")
    print("PASS: All Linux V3 PDF release gate checks succeeded with 0 errors.")


if __name__ == "__main__":
    main()
