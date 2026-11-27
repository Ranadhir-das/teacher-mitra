"""
TeacherMitra High-Fidelity HTML/CSS Print Report Generator
Renders publication-grade, bilingual (Bengali & English) 20-page A4 assessment reports
with native OpenType Indic complex script shaping (HarfBuzz via Chromium), embedded Noto fonts,
crisp vector graphics, and 100% selectable, searchable text.
"""

import os
import io
import sys
import base64
import shutil
import tempfile
import subprocess
from pathlib import Path
from datetime import date
from django.conf import settings
from django.utils import timezone
import pymupdf

from apps.assessments.services.branding import (
    BRAND_NAME,
    BRAND_SUBTITLE,
    BRAND_ADDRESS,
    BRAND_ADDRESS_SHORT,
    BRAND_WEBSITE,
    BRAND_EMAIL,
    BRAND_PHONE,
)
from apps.assessments.services.report_translations import (
    REPORT_TRANSLATIONS,
    BILINGUAL_TOC_ENTRIES,
    BILINGUAL_BOOKMARKS,
    to_bengali_digits,
    format_localized_date,
    format_localized_age,
    get_translation,
)
from apps.assessments.services.questionnaire_scoring import (
    calculate_bird_archetype,
    calculate_learning_preferences,
    calculate_multiple_intelligences,
    generate_contextual_swot,
    match_career_exploration,
    evaluate_questionnaire_results,
    summarize_fingerprint_review,
    SCORING_RULES_VERSION,
    REPORT_SCHEMA_VERSION,
)


def get_chromium_executable():
    """Locates an available Chrome, Edge, or Chromium browser binary."""
    paths = [
        os.environ.get("CHROME_BIN"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for p in paths:
        if p and os.path.exists(p):
            return p
    for name in ["chromium", "chromium-browser", "google-chrome", "google-chrome-stable", "chrome", "msedge", "edge"]:
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No Chromium/Chrome/Edge browser binary found for PDF rendering.")


def get_base64_font(font_filename):
    """Loads a font file from static/fonts and returns base64 encoded data URI."""
    fonts_dir = os.path.join(settings.BASE_DIR, "static", "fonts")
    f_path = os.path.join(fonts_dir, font_filename)
    if os.path.exists(f_path):
        with open(f_path, "rb") as f:
            encoded = base64.b64encode(f.read()).decode("ascii")
            return f"data:font/truetype;charset=utf-8;base64,{encoded}"
    return ""


def get_image_data_uri(image_field):
    """Safely extracts image bytes and returns base64 data URI."""
    if not image_field:
        return None
    try:
        image_field.seek(0)
        data = image_field.read()
        image_field.seek(0)
        if data:
            encoded = base64.b64encode(data).decode("ascii")
            return f"data:image/jpeg;base64,{encoded}"
    except Exception:
        pass
    return None


def generate_bilingual_html_report(assessment, report_version=1, extra_data=None, language="bn", return_summary=False):
    """
    Renders the complete 20-page A4 report in HTML with embedded fonts, CSS paged media,
    vector illustrations, and full translation coverage for the specified language.
    """
    lang = language if language in ("en", "bn") else "bn"
    t = REPORT_TRANSLATIONS[lang]
    is_bn = (lang == "bn")

    # Fonts
    font_reg_uri = get_base64_font("NotoSansBengali-Regular.ttf")
    font_bold_uri = get_base64_font("NotoSansBengali-Bold.ttf")

    # Dynamic Candidate Data
    student_name = assessment.student_name or ("Student" if not is_bn else "শিক্ষার্থী")
    student_age = format_localized_age(assessment.age, lang=lang)
    student_dob = format_localized_date(assessment.date_of_birth, lang=lang)
    assessment_date = format_localized_date(assessment.assessment_date or timezone.localdate(), lang=lang)
    centre_name = assessment.centre.name if assessment.centre else ("TeacherMitra Central" if not is_bn else "টিচারমিত্র কেন্দ্রীয় কার্যালয়")
    centre_code = assessment.centre.code if assessment.centre else "TM-HQ"
    assessor_name = assessment.created_by.name if assessment.created_by else ("Certified Assessor" if not is_bn else "অনুমোদিত মূল্যায়নকারী")

    gender_display = assessment.get_gender_display()
    if is_bn:
        gender_map = {"Male": "পুরুষ", "Female": "মহিলা", "Other": "অন্যান্য", "Prefer not to say": "বলতে অনিচ্ছুক"}
        student_gender = gender_map.get(gender_display, gender_display)
    else:
        student_gender = gender_display

    has_staff_review = bool(getattr(assessment, "reviewed_by", None)) and assessment.status in (
        assessment.Status.REVIEWED, assessment.Status.REPORT_GENERATED
    )

    if has_staff_review:
        reviewer_title = assessment.reviewed_by.name
        review_badge_html = f"<div class='status-badge badge-green'>{t['badge_reviewed']}</div><div class='text-muted small'>{'Reviewer:' if not is_bn else 'পর্যালোচক:'} {reviewer_title}</div>"
        status_label = t["status_label_reviewed"]
    else:
        review_badge_html = f"<div class='status-badge badge-blue'>{t['badge_confidential']}</div><div class='text-muted small'>{'Status:' if not is_bn else 'স্থিতি:'} {assessment.get_status_display()}</div>"
        status_label = assessment.get_status_display()

    # Fingerprint Crops & Review Integrity Summary
    crops = list(assessment.crops.select_related("reviewed_by").order_by("finger"))
    fp_review_summary = summarize_fingerprint_review(crops)
    pattern_counts = fp_review_summary["pattern_distribution"]
    valid_pattern_count = fp_review_summary["classified_count"]
    valid_count_str = to_bengali_digits(valid_pattern_count) if is_bn else str(valid_pattern_count)

    FINGER_ORDER = ["R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE", "L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"]
    crop_map = {getattr(c, "finger", ""): c for c in crops}
    r_crops = [crop_map[f] for f in FINGER_ORDER[:5] if f in crop_map]
    l_crops = [crop_map[f] for f in FINGER_ORDER[5:] if f in crop_map]
    ordered_crops = [crop_map[f] for f in FINGER_ORDER if f in crop_map] or crops

    # Questionnaire Evaluation via Authoritative Evaluator
    latest_q = assessment.questionnaires.first()
    has_questionnaire = latest_q is not None
    q_eval = evaluate_questionnaire_results(
        latest_q,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )
    q_completion_status = q_eval["completion_status"]

    if has_questionnaire:
        q_version = to_bengali_digits(latest_q.version) if is_bn else str(latest_q.version)
        if q_completion_status == "PARTIAL":
            q_status = "আংশিক সম্পন্ন" if is_bn else "Partially Completed"
        elif q_completion_status == "DRAFT":
            q_status = "খসড়া (অসমাপ্ত)" if is_bn else "In Progress / Draft"
        else:
            q_status = latest_q.get_status_display()
        q_respondent = latest_q.get_respondent_type_display()
        q_completed_date = (
            format_localized_date(latest_q.completed_at, lang=lang)
            if latest_q.completed_at and q_completion_status == "COMPLETED"
            else ("In Progress" if not is_bn else "চলমান")
        )
        q_personal = latest_q.personal_interests or {}
        q_learning = latest_q.learning_preferences or {}
        q_study = latest_q.study_habits or {}
        q_personality = latest_q.personality_reflection or {}
        q_mi = latest_q.multiple_intelligences or {}
        q_career = latest_q.career_exploration or {}
        q_parent = latest_q.parent_observations or {}
        q_counsellor = latest_q.counsellor_observations or {}
    else:
        q_version = "১" if is_bn else "1"
        q_status = "সংলাপ অপেক্ষমান" if is_bn else "Intake Dialogue Pending"
        q_respondent = "প্রত্যয়িত কাউন্সেলর (নির্ধারিত)" if is_bn else "Certified Counsellor Intake"
        q_completed_date = "নির্ধারিত অধিবেশন" if is_bn else "Scheduled Session"
        q_personal = {}
        q_learning = {}
        q_study = {}
        q_personality = {}
        q_mi = {}
        q_career = {}
        q_parent = {}
        q_counsellor = {"interview_notes": assessment.counsellor_observations or ("সরাসরি কাউন্সেলিং অধিবেশন নির্ধারিত রয়েছে।" if is_bn else "Intake dialogue scheduled. Longitudinal profile will incorporate counsellor interview notes.")}

    archetype_data = q_eval["archetype"]
    pref_data = q_eval["learning_preferences"]
    mi_data = q_eval["multiple_intelligences"]
    swot_data = q_eval["swot"]
    career_matches = q_eval["career_matches"]

    followup_str = format_localized_date(assessment.follow_up_date or date(2026, 11, 28), lang=lang)

    # Base HTML template construction
    # We will assemble all 20 pages with identical headers, footers, and layout
    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{t['report_title_line1']} {t['report_title_line2']} - {assessment.reference}</title>
<style>
@font-face {{
    font-family: 'Noto Sans Bengali';
    src: url('{font_reg_uri}') format('truetype');
    font-weight: normal;
    font-style: normal;
}}
@font-face {{
    font-family: 'Noto Sans Bengali';
    src: url('{font_bold_uri}') format('truetype');
    font-weight: bold;
    font-style: normal;
}}

@page {{
    size: A4 portrait;
    margin: 12mm 15mm 12mm 15mm;
}}

* {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}}

body {{
    font-family: 'Noto Sans Bengali', 'Segoe UI', Arial, sans-serif;
    color: #334155;
    background: #ffffff;
    font-size: 9.8pt;
    line-height: 1.5;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}}

.page {{
    page-break-after: always;
    break-after: page;
    height: 273mm;
    max-height: 273mm;
    overflow: hidden;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}

.page:last-child {{
    page-break-after: avoid;
    break-after: avoid;
}}

/* Header & Footer Components */
.running-header {{
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    padding-bottom: 3.5mm;
    border-bottom: 2.5px solid #1e3a8a;
    position: relative;
    margin-bottom: 4mm;
}}

.running-header::after {{
    content: '';
    position: absolute;
    bottom: -2.5px;
    left: 0;
    width: 48mm;
    height: 2.5px;
    background: #0d9488;
}}

.running-header-left {{
    display: flex;
    align-items: center;
    gap: 3mm;
}}

.brand-emblem-svg {{
    width: 14mm;
    height: 14mm;
    flex-shrink: 0;
}}

.header-title-box {{
    display: flex;
    flex-direction: column;
}}

.header-brand-name {{
    font-size: 13pt;
    font-weight: bold;
    color: #1e3a8a;
    line-height: 1.1;
}}

.header-brand-sub {{
    font-size: 8.5pt;
    font-weight: bold;
    color: #0d9488;
    line-height: 1.1;
}}

.header-centre-sub {{
    font-size: 7.2pt;
    color: #64748b;
}}

.running-header-right {{
    text-align: right;
    font-size: 7pt;
    color: #64748b;
    line-height: 1.25;
}}

.running-header-right .ref {{
    font-size: 8.5pt;
    font-weight: bold;
    color: #1e3a8a;
}}

.page-content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
}}

.running-footer {{
    border-top: 1px solid #cbd5e1;
    padding-top: 2.5mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 7pt;
    color: #64748b;
    margin-top: 3mm;
}}

.running-footer .page-num {{
    font-size: 8.5pt;
    font-weight: bold;
    color: #1e3a8a;
}}

/* Typography */
h1.page-title {{
    font-size: 21pt;
    font-weight: bold;
    color: #1e3a8a;
    line-height: 1.2;
    margin-bottom: 2.5mm;
}}

h2.section-title {{
    font-size: 13.5pt;
    font-weight: bold;
    color: #172554;
    line-height: 1.25;
    margin-top: 3mm;
    margin-bottom: 2mm;
}}

h3.sub-title {{
    font-size: 11pt;
    font-weight: bold;
    color: #0d9488;
    margin-top: 2mm;
    margin-bottom: 1.5mm;
}}

.chap-tag {{
    font-size: 9.5pt;
    font-weight: bold;
    color: #0d9488;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 1.5mm;
}}

p.body-lead {{
    font-size: 9.6pt;
    line-height: 1.45;
    color: #334155;
    margin-bottom: 2.5mm;
}}

p.body-text {{
    font-size: 9.2pt;
    line-height: 1.42;
    color: #334155;
    margin-bottom: 2mm;
}}

/* Cards & Callouts */
.callout-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 3mm 3.5mm;
    margin-bottom: 2.5mm;
    font-size: 8.8pt;
    line-height: 1.4;
}}

.callout-alert {{
    background: #fef2f2;
    border: 1px solid #fca5a5;
    color: #991b1b;
}}

.callout-teal {{
    background: #f0fdfa;
    border: 1px solid #99f6e4;
    color: #115e59;
}}

.callout-blue {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    color: #1e40af;
}}

.status-badge {{
    display: inline-block;
    padding: 1.5px 6px;
    border-radius: 3px;
    font-size: 7.2pt;
    font-weight: bold;
}}

.badge-green {{
    background: #f0fdf4;
    color: #166534;
    border: 1px solid #bbf7d0;
}}

.badge-blue {{
    background: #f0f9ff;
    color: #0369a1;
    border: 1px solid #bae6fd;
}}

.badge-gray {{
    background: #f8fafc;
    color: #475569;
    border: 1px solid #cbd5e1;
}}

/* Tables */
table.data-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 2.5mm;
    font-size: 8.2pt;
}}

table.data-table th {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: bold;
    padding: 2.2mm 2.5mm;
    border: 0.5px solid #cbd5e1;
    text-align: left;
    font-size: 8.4pt;
}}

table.data-table td {{
    padding: 1.8mm 2.5mm;
    border: 0.5px solid #cbd5e1;
    vertical-align: top;
    line-height: 1.35;
}}

table.data-table tr:nth-child(even) td {{
    background: #f8fafc;
}}

/* Grid columns */
.row-3 {{
    display: flex;
    gap: 3mm;
    margin-bottom: 2.5mm;
}}

.col-3 {{
    flex: 1;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 2.8mm 3mm;
}}

/* Fingerprint cards */
.gallery-row {{
    display: flex;
    gap: 2mm;
    margin-bottom: 2.5mm;
}}

.finger-card {{
    flex: 1;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    text-align: center;
}}

.finger-card-hdr {{
    background: #f1f5f9;
    padding: 1.5mm 1mm;
    font-size: 7.5pt;
    font-weight: bold;
    color: #1e293b;
    border-bottom: 0.5px solid #cbd5e1;
}}

.finger-card-img {{
    height: 33mm;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #ffffff;
    padding: 1mm;
}}

.finger-card-img img {{
    max-width: 100%;
    max-height: 31mm;
    object-fit: contain;
}}

.finger-card-det {{
    background: #f8fafc;
    padding: 1.5mm 1mm;
    font-size: 6.8pt;
    line-height: 1.3;
    border-top: 0.5px solid #cbd5e1;
}}
</style>
</head>
<body>
"""

    # Helper to generate running header
    def make_running_header():
        return f"""
        <div class="running-header">
            <div class="running-header-left">
                <svg class="brand-emblem-svg" viewBox="0 0 40 40">
                    <rect width="40" height="40" rx="9" fill="#1e3a8a"/>
                    <rect x="6.4" y="5" width="27.2" height="4.4" rx="2" fill="#0d9488"/>
                    <polygon points="31,31 35,27 31,23 27,27" fill="#14b8a6"/>
                    <rect x="9" y="24.8" width="10.4" height="2.8" fill="#ffffff"/>
                    <rect x="12.8" y="12.8" width="2.8" height="13.2" fill="#ffffff"/>
                    <rect x="20.8" y="12.8" width="2.8" height="14.8" fill="#ffffff"/>
                    <rect x="29.6" y="12.8" width="2.8" height="14.8" fill="#ffffff"/>
                    <polygon points="23.2,27.6 26.6,18.4 30,27.6 28,27.6 26.6,22.8 25.2,27.6" fill="#ffffff"/>
                </svg>
                <div class="header-title-box">
                    <div class="header-brand-name">{t['brand_name']}</div>
                    <div class="header-brand-sub">{t['brand_subtitle']}</div>
                    <div class="header-centre-sub">{"Centre:" if not is_bn else "কেন্দ্র:"} {centre_name} ({centre_code})</div>
                </div>
            </div>
            <div class="running-header-right">
                <div class="ref">{t['ref_prefix']} {assessment.reference}</div>
                <div>{t['brand_address_short']}</div>
                <div>{t['brand_website']} &bull; {t['brand_phone']}</div>
            </div>
        </div>
        """

    # Helper to generate running footer
    def make_running_footer(page_num):
        pg_str = to_bengali_digits(page_num) if is_bn else str(page_num)
        tot_str = "২০" if is_bn else "20"
        return f"""
        <div class="running-footer">
            <div>{t['ref_prefix']} {assessment.reference} &bull; {t['footer_confidential']}</div>
            <div class="page-num">{t['page_counter'].format(page=pg_str, total=tot_str)}</div>
        </div>
        """

    # =========================================================================
    # PAGE 1: COVER PAGE & CANDIDATE PROFILE
    # =========================================================================
    html += f"""
    <div class="page" id="page-01">
        <div class="page-content">
            <!-- Hero Cover Header -->
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #e2e8f0; padding-bottom: 3.5mm; margin-bottom: 4mm;">
                <div style="display: flex; align-items: center; gap: 3.5mm;">
                    <svg style="width: 16mm; height: 16mm;" viewBox="0 0 40 40">
                        <rect width="40" height="40" rx="9" fill="#1e3a8a"/>
                        <rect x="6.4" y="5" width="27.2" height="4.4" rx="2" fill="#0d9488"/>
                        <polygon points="31,31 35,27 31,23 27,27" fill="#14b8a6"/>
                        <rect x="9" y="24.8" width="10.4" height="2.8" fill="#ffffff"/>
                        <rect x="12.8" y="12.8" width="2.8" height="13.2" fill="#ffffff"/>
                        <rect x="20.8" y="12.8" width="2.8" height="14.8" fill="#ffffff"/>
                        <rect x="29.6" y="12.8" width="2.8" height="14.8" fill="#ffffff"/>
                        <polygon points="23.2,27.6 26.6,18.4 30,27.6 28,27.6 26.6,22.8 25.2,27.6" fill="#ffffff"/>
                    </svg>
                    <div>
                        <div style="font-size: 16pt; font-weight: bold; color: #1e3a8a; line-height: 1.1;">{t['brand_name']}</div>
                        <div style="font-size: 9pt; font-weight: bold; color: #0d9488; line-height: 1.1;">{t['brand_subtitle']}</div>
                    </div>
                </div>
                <div style="text-align: right;">
                    {review_badge_html}
                    <div style="font-size: 8.5pt; font-weight: bold; color: #1e3a8a; margin-top: 1mm;">{t['ref_prefix']} {assessment.reference}</div>
                    <div style="font-size: 7.2pt; color: #64748b;">{t['issue_date_prefix']} {assessment_date}</div>
                </div>
            </div>

            <!-- Main Report Title -->
            <div style="margin-bottom: 4mm;">
                <h1 style="font-size: 27pt; font-weight: bold; color: #172554; line-height: 1.15; margin-bottom: 2mm;">
                    {t['report_title_line1']}<br/>{t['report_title_line2']}
                </h1>
                <div style="font-size: 11pt; font-weight: bold; color: #0d9488; line-height: 1.35;">
                    {t['brand_subtitle_long']}
                </div>
            </div>

            <!-- Candidate Profile Grid -->
            <table class="data-table" style="margin-bottom: 3.5mm;">
                <tr>
                    <td style="width: 25%; font-weight: bold; background: #f8fafc;">{t['candidate_full_name']}</td>
                    <td style="width: 25%; font-weight: bold; color: #1e3a8a;">{student_name}</td>
                    <td style="width: 25%; font-weight: bold; background: #f8fafc;">{t['assessment_reference']}</td>
                    <td style="width: 25%; font-weight: bold; color: #1e3a8a;">{assessment.reference}</td>
                </tr>
                <tr>
                    <td style="font-weight: bold; background: #f8fafc;">{t['dob_age']}</td>
                    <td>{student_dob} ({student_age})</td>
                    <td style="font-weight: bold; background: #f8fafc;">{t['gender_label']}</td>
                    <td>{student_gender}</td>
                </tr>
                <tr>
                    <td style="font-weight: bold; background: #f8fafc;">{t['assessment_centre']}</td>
                    <td>{centre_name} <span style="font-size: 7pt; color: #64748b;">({centre_code})</span></td>
                    <td style="font-weight: bold; background: #f8fafc;">{t['assessment_date_label']}</td>
                    <td>{assessment_date}</td>
                </tr>
                <tr>
                    <td style="font-weight: bold; background: #f8fafc;">{t['report_status_version']}</td>
                    <td><strong style="color: #16a34a;">{status_label}</strong> (v{to_bengali_digits(report_version) if is_bn else report_version}.0)</td>
                    <td style="font-weight: bold; background: #f8fafc;">{t['lead_assessor']}</td>
                    <td>{assessor_name}</td>
                </tr>
            </table>

            <!-- Headquarters Bar -->
            <div class="callout-box" style="margin-bottom: 3.5mm; font-size: 7.5pt; color: #475569;">
                <strong>{t['official_hq_bar']}:</strong> {t['brand_name']} &bull; {t['brand_address']}<br/>
                <strong>{t['online_inquiries']}:</strong> {t['brand_website']} &bull; <strong>Email:</strong> {t['brand_email']} &bull; <strong>Phone:</strong> {t['brand_phone']}
            </div>

            <!-- Scope Statement -->
            <h2 class="section-title" style="margin-top: 1mm; font-size: 13pt;">{t['scope_statement_title']}</h2>
            <p class="body-text" style="font-size: 9pt;">{t['scope_statement_body']}</p>

            <!-- Mandatory Ethical Disclosure -->
            <div class="callout-box callout-alert" style="margin-top: 2.5mm;">
                <strong style="font-size: 9.5pt;">{t['disclosure_title']}</strong><br/>
                <span style="font-size: 8.8pt;">{t['disclosure_body']}</span>
            </div>
        </div>
        {make_running_footer(1)}
    </div>
    """

    # =========================================================================
    # PAGE 2: WELCOME LETTER & ASSESSMENT ORIENTATION
    # =========================================================================
    html += f"""
    <div class="page" id="page-02">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['welcome_tag']}</div>
            <h1 class="page-title">{t['welcome_salutation'].format(student_name=student_name)}</h1>
            <p class="body-lead">{t['welcome_body_1']}</p>

            <div class="row-3" style="margin-top: 2mm;">
                <div class="col-3">
                    <strong style="color: #1e3a8a; font-size: 9.2pt;">{t['guidance_principle_1_title']}</strong>
                    <p style="font-size: 8pt; margin-top: 1.5mm; color: #475569;">{t['guidance_principle_1_text']}</p>
                </div>
                <div class="col-3">
                    <strong style="color: #1e3a8a; font-size: 9.2pt;">{t['guidance_principle_2_title']}</strong>
                    <p style="font-size: 8pt; margin-top: 1.5mm; color: #475569;">{t['guidance_principle_2_text']}</p>
                </div>
                <div class="col-3">
                    <strong style="color: #1e3a8a; font-size: 9.2pt;">{t['guidance_principle_3_title']}</strong>
                    <p style="font-size: 8pt; margin-top: 1.5mm; color: #475569;">{t['guidance_principle_3_text']}</p>
                </div>
            </div>

            <h2 class="section-title">{t['approach_heading']}</h2>
            <div class="callout-box" style="line-height: 1.5; font-size: 8.8pt;">
                <div>{t['approach_bullet_1']}</div>
                <div style="margin-top: 1.5mm;">{t['approach_bullet_2']}</div>
                <div style="margin-top: 1.5mm;">{t['approach_bullet_3']}</div>
                <div style="margin-top: 1.5mm;">{t['approach_bullet_4']}</div>
            </div>

            <div class="callout-box callout-teal" style="margin-top: 2.5mm; font-size: 9pt;">
                <div style="font-style: italic; font-weight: bold; margin-bottom: 2mm;">{t['welcome_quote']}</div>
                <div>{t['welcome_signoff'].format(centre_name=centre_name, website=t['brand_website'])}</div>
            </div>
        </div>
        {make_running_footer(2)}
    </div>
    """

    # =========================================================================
    # PAGE 3: CHAPTER 1: TABLE OF CONTENTS & READING GUIDE
    # =========================================================================
    toc_items = BILINGUAL_TOC_ENTRIES[lang]
    toc_rows_html = ""
    for title, desc, pg in toc_items:
        p_str = to_bengali_digits(pg) if is_bn else str(pg)
        pg_label = f"পৃষ্ঠা {p_str}" if is_bn else f"Page {p_str}"
        toc_rows_html += f"""
        <tr>
            <td style="font-weight: bold; color: #1e3a8a; width: 44%;">{title}</td>
            <td style="color: #475569; width: 46%;">{desc}</td>
            <td style="text-align: right; font-weight: bold; width: 10%;">{pg_label}</td>
        </tr>
        """

    html += f"""
    <div class="page" id="page-03">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch1_tag']}</div>
            <h1 class="page-title">{t['ch1_title']}</h1>
            <p class="body-lead">{t['ch1_intro']}</p>

            <table class="data-table" style="font-size: 7.8pt;">
                <thead>
                    <tr>
                        <th>{t['toc_col_chapter']}</th>
                        <th>{t['toc_col_topics']}</th>
                        <th style="text-align: right;">{t['toc_col_page']}</th>
                    </tr>
                </thead>
                <tbody>
                    {toc_rows_html}
                </tbody>
            </table>

            <h2 class="section-title" style="margin-top: 1mm; font-size: 11.5pt;">{t['guide_title']}</h2>
            <div class="callout-box" style="font-size: 8pt; line-height: 1.35; margin-bottom: 0;">
                <div>{t['guide_bullet_1']}</div>
                <div style="margin-top: 1mm;">{t['guide_bullet_2']}</div>
                <div style="margin-top: 1mm;">{t['guide_bullet_3']}</div>
            </div>
        </div>
        {make_running_footer(3)}
    </div>
    """

    # =========================================================================
    # PAGE 4: CHAPTER 2: EXECUTIVE SUMMARY & ASSESSMENT SCOPE
    # =========================================================================
    morph_review_val = f"{valid_count_str} / {'১০' if is_bn else '10'} {'বৈধ' if is_bn else 'Valid'}" if valid_pattern_count > 0 else ("অপেক্ষমান" if is_bn else "Pending Review")

    html += f"""
    <div class="page" id="page-04">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch2_tag']}</div>
            <h1 class="page-title">{t['ch2_title']}</h1>
            <p class="body-lead">{t['ch2_intro']}</p>

            <div class="row-3" style="margin-top: 1mm;">
                <div class="col-3">
                    <div style="font-weight: bold; font-size: 8.5pt;">{t['card_biometric_title']}</div>
                    <div style="font-size: 13pt; font-weight: bold; color: #1e3a8a; margin: 1mm 0;">{t['card_biometric_val']}</div>
                    <div style="font-size: 7.5pt; font-weight: bold; color: #16a34a;">{t['card_biometric_sub']}</div>
                    <div style="font-size: 7pt; color: #64748b;">{t['card_biometric_note']}</div>
                </div>
                <div class="col-3">
                    <div style="font-weight: bold; font-size: 8.5pt;">{t['card_intake_title']}</div>
                    <div style="font-size: 13pt; font-weight: bold; color: #0d9488; margin: 1mm 0;">{t['card_intake_val']}</div>
                    <div style="font-size: 7.5pt; font-weight: bold; color: #16a34a;">{t['card_intake_sub']}</div>
                    <div style="font-size: 7pt; color: #64748b;">{q_status}</div>
                </div>
                <div class="col-3">
                    <div style="font-weight: bold; font-size: 8.5pt;">{t['card_morphology_title']}</div>
                    <div style="font-size: 13pt; font-weight: bold; color: #1e3a8a; margin: 1mm 0;">{morph_review_val}</div>
                    <div style="font-size: 7.5pt; font-weight: bold; color: #0284c7;">{t['card_morphology_sub']}</div>
                    <div style="font-size: 7pt; color: #64748b;">{t['card_morphology_note']}</div>
                </div>
            </div>

            <h2 class="section-title">{t['core_domains_heading']}</h2>
            <table class="data-table">
                <thead>
                    <tr>
                        <th style="width: 28%;">{t['col_domain']}</th>
                        <th style="width: 36%;">{t['col_indicator']}</th>
                        <th style="width: 36%;">{t['col_pedagogical']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{t['domain_1_name']}</strong></td>
                        <td>{t['domain_1_desc'].format(valid_count=valid_count_str)}</td>
                        <td>{t['domain_1_imp']}</td>
                    </tr>
                    <tr>
                        <td><strong>{t['domain_2_name']}</strong></td>
                        <td>{t['domain_2_desc'].format(q_status=q_status)}</td>
                        <td>{t['domain_2_imp']}</td>
                    </tr>
                    <tr>
                        <td><strong>{t['domain_3_name']}</strong></td>
                        <td>{t['domain_3_desc']}</td>
                        <td>{t['domain_3_imp']}</td>
                    </tr>
                    <tr>
                        <td><strong>{t['domain_4_name']}</strong></td>
                        <td>{t['domain_4_desc']}</td>
                        <td>{t['domain_4_imp']}</td>
                    </tr>
                </tbody>
            </table>

            <div class="callout-box callout-alert" style="margin-top: 2mm;">
                <strong>{t['boundaries_box_title']}</strong><br/>
                <span style="font-size: 8.6pt;">{t['boundaries_box_text']}</span>
            </div>
        </div>
        {make_running_footer(4)}
    </div>
    """

    # =========================================================================
    # PAGE 5: CHAPTER 3: FINGERPRINT COLLECTION OVERVIEW & GALLERY
    # =========================================================================
    def render_gallery_cards(crop_list):
        card_html = ""
        for crop in crop_list:
            f_display = crop.get_finger_display() if hasattr(crop, "get_finger_display") else str(crop)
            if is_bn:
                b_fmap = {
                    "Right Thumb": "ডান বৃদ্ধাঙ্গুলি (R1)",
                    "Right Index": "ডান তর্জনী (R2)",
                    "Right Middle": "ডান মধ্যমা (R3)",
                    "Right Ring": "ডান অনামিকা (R4)",
                    "Right Little": "ডান কনিষ্ঠা (R5)",
                    "Left Thumb": "বাম বৃদ্ধাঙ্গুলি (L1)",
                    "Left Index": "বাম তর্জনী (L2)",
                    "Left Middle": "বাম মধ্যমা (L3)",
                    "Left Ring": "বাম অনামিকা (L4)",
                    "Left Little": "বাম কনিষ্ঠা (L5)",
                }
                f_display = b_fmap.get(f_display, f_display)

            data_uri = get_image_data_uri(getattr(crop, "image_file", None))
            if data_uri:
                img_tag = f"<img src='{data_uri}' alt='Crop'>"
            else:
                img_tag = f"<div style='color: #991b1b; font-size: 7.5pt;'><strong>{t['crop_pending']}</strong><br/><span style='font-size: 6.5pt; color: #64748b;'>{t['crop_pending_sub']}</span></div>"

            r_state = getattr(crop, "review_state", None)
            if r_state == "NOT_CAPTURED":
                pat_name = "সংগৃহীত হয়নি" if is_bn else "Not Captured"
                badge_html = f"<span style='color: #dc2626; font-weight: bold;'>{t['needs_review']}</span>"
            elif r_state == "AWAITING_REVIEW":
                pat_name = "পর্যালোচনা অপেক্ষমান" if is_bn else "Awaiting Review"
                badge_html = f"<span style='color: #d97706; font-weight: bold;'>{t['needs_review']}</span>"
            elif r_state == "REJECTED_QUALITY":
                pat_name = "বাতিল (নিম্নমান)" if is_bn else "Rejected (Quality)"
                badge_html = f"<span style='color: #dc2626; font-weight: bold;'>{t['needs_review']}</span>"
            elif r_state == "CONFIRMED_UNCLASSIFIABLE":
                pat_name = "অস্পষ্ট / অশ্রেণিবদ্ধযোগ্য" if is_bn else "Unclear / Unclassifiable"
                badge_html = f"<span style='color: #64748b; font-weight: bold;'>{t['inconclusive_pattern']}</span>"
            else:
                pat_name = crop.get_pattern_display() if hasattr(crop, "get_pattern_display") else "Unreviewed"
                if is_bn:
                    pat_map = {"Loop": "লুপ", "Whorl": "ঘূর্ণি / হোর্ল", "Arch": "আর্চ", "Unclear / Unclassifiable": "অনির্ধারিত"}
                    pat_name = pat_map.get(pat_name, pat_name)
                badge_html = f"<span style='color: #16a34a; font-weight: bold;'>{t['verified_pattern']}</span>"

            qual_val = crop.get_quality_status_display() if hasattr(crop, "get_quality_status_display") else "Clear"
            if is_bn:
                q_map = {"Clear": "পরিষ্কার", "Acceptable": "গ্রহণযোগ্য", "Low Quality": "নিম্নমান", "Unusable": "অনুপযোগী"}
                qual_val = q_map.get(qual_val, qual_val)

            s_val = to_bengali_digits(int(crop.sharpness_score)) if is_bn else int(crop.sharpness_score)
            c_val = to_bengali_digits(int(crop.contrast_score)) if is_bn else int(crop.contrast_score)

            card_html += f"""
            <div class="finger-card">
                <div class="finger-card-hdr">{f_display}</div>
                <div class="finger-card-img">{img_tag}</div>
                <div class="finger-card-det">
                    <strong>{pat_name}</strong><br/>
                    <span style="color: #0d9488;">{t['quality_label']} {qual_val}</span><br/>
                    <span style="color: #64748b;">{t['sharpness_label']}{s_val} | {t['contrast_label']}{c_val}</span><br/>
                    {badge_html}
                </div>
            </div>
            """
        return f"<div class='gallery-row'>{card_html}</div>"

    html += f"""
    <div class="page" id="page-05">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch3_tag']}</div>
            <h1 class="page-title">{t['ch3_title']}</h1>
            <p class="body-lead">{t['ch3_intro']}</p>

            <h2 class="section-title" style="margin-top: 1mm; font-size: 11pt;">{t['right_hand_title']}</h2>
            {render_gallery_cards(r_crops)}

            <h2 class="section-title" style="margin-top: 1mm; font-size: 11pt;">{t['left_hand_title']}</h2>
            {render_gallery_cards(l_crops)}
        </div>
        {make_running_footer(5)}
    </div>
    """

    # =========================================================================
    # PAGE 6: CHAPTER 4: MORPHOLOGICAL ANALYSIS TABLE
    # =========================================================================
    table_rows_html = ""
    for crop in ordered_crops:
        f_display = crop.get_finger_display() if hasattr(crop, "get_finger_display") else str(crop)
        is_r = getattr(crop, "finger", "").startswith("R_")
        h_display = ("Right Hand" if not is_bn else "ডান হাত") if is_r else ("Left Hand" if not is_bn else "বাম হাত")

        if is_bn:
            b_fmap = {
                "Right Thumb": "ডান বৃদ্ধাঙ্গুলি (R1)",
                "Right Index": "ডান তর্জনী (R2)",
                "Right Middle": "ডান মধ্যমা (R3)",
                "Right Ring": "ডান অনামিকা (R4)",
                "Right Little": "ডান কনিষ্ঠা (R5)",
                "Left Thumb": "বাম বৃদ্ধাঙ্গুলি (L1)",
                "Left Index": "বাম তর্জনী (L2)",
                "Left Middle": "বাম মধ্যমা (L3)",
                "Left Ring": "বাম অনামিকা (L4)",
                "Left Little": "বাম কনিষ্ঠা (L5)",
            }
            f_display = b_fmap.get(f_display, f_display)

        r_state = getattr(crop, "review_state", None)
        q_display = crop.get_quality_status_display() if hasattr(crop, "get_quality_status_display") else "Standard"
        if is_bn:
            q_map = {"Clear": "পরিষ্কার (Clear)", "Acceptable": "গ্রহণযোগ্য", "Low Quality": "নিম্নমান", "Unusable": "অনুপযোগী"}
            q_display = q_map.get(q_display, q_display)

        rev_by = crop.reviewed_by.name if getattr(crop, "reviewed_by", None) else assessor_name

        if r_state == "NOT_CAPTURED":
            p_display = "সংগৃহীত হয়নি" if is_bn else "Not Captured"
            src_display = "সংগৃহীত হয়নি" if is_bn else "Not Captured"
            notes = getattr(crop, "staff_notes", "") or ("ছাপ সংগৃহীত হয়নি।" if is_bn else "Impression not captured.")
        elif r_state == "AWAITING_REVIEW":
            p_display = "পর্যালোচনা অপেক্ষমান" if is_bn else "Awaiting Review"
            src_display = "স্বয়ংক্রিয় প্রক্রিয়াকরণ (পর্যালোচনা অপেক্ষমান)" if is_bn else "Captured (Awaiting Review)"
            notes = getattr(crop, "staff_notes", "") or ("মানব পর্যালোচনার অপেক্ষায়।" if is_bn else "Awaiting human pattern review.")
        elif r_state == "REJECTED_QUALITY":
            p_display = "বাতিল (নিম্নমান)" if is_bn else "Rejected (Quality)"
            src_display = f"পর্যালোচিত ({rev_by})" if is_bn else f"Reviewed ({rev_by})"
            notes = getattr(crop, "staff_notes", "") or ("শ্রেণিবিন্যাসের জন্য ছাপের মান অপর্যাপ্ত।" if is_bn else "Insufficient image quality for classification.")
        elif r_state == "CONFIRMED_UNCLASSIFIABLE":
            p_display = "অস্পষ্ট / অশ্রেণিবদ্ধযোগ্য" if is_bn else "Unclear / Unclassifiable"
            src_display = f"মানব-পর্যালোচিত ({rev_by})" if is_bn else f"Human-reviewed ({rev_by})"
            notes = getattr(crop, "staff_notes", "") or ("পর্যালোচিত ও অশ্রেণিবদ্ধযোগ্য।" if is_bn else "Reviewed and confirmed unclassifiable.")
        else:
            p_display = crop.get_pattern_display() if hasattr(crop, "get_pattern_display") else "Unreviewed"
            if is_bn:
                pat_map = {"Loop": "লুপ (Recurving)", "Whorl": "ঘূর্ণি / হোর্ল (Spiral)", "Arch": "আর্চ (Wave)", "Unclear / Unclassifiable": "অনির্ধারিত রূপতত্ত্ব"}
                p_display = pat_map.get(p_display, p_display)
            src_display = (f"মানব-পর্যালোচিত ({rev_by})" if is_bn else f"Human-reviewed ({rev_by})") if getattr(crop, "is_reviewed", False) else ("পর্যালোচনা অপেক্ষমান" if is_bn else "Captured (Awaiting Review)")
            notes = getattr(crop, "staff_notes", "") or ("রেখাচিত্রের স্পষ্টতা যাচাইকৃত।" if is_bn else "Verified ridge landmark clarity.")

        table_rows_html += f"""
        <tr>
            <td><strong>{f_display}</strong></td>
            <td>{h_display}</td>
            <td><strong>{p_display}</strong></td>
            <td>{q_display}</td>
            <td>{src_display}</td>
            <td>{notes}</td>
        </tr>
        """

    html += f"""
    <div class="page" id="page-06">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch4_tag']}</div>
            <h1 class="page-title">{t['ch4_title']}</h1>
            <p class="body-lead">{t['ch4_intro']}</p>

            <table class="data-table" style="font-size: 7.8pt;">
                <thead>
                    <tr>
                        <th style="width: 22%;">{t['col_digit']}</th>
                        <th style="width: 14%;">{t['col_hand']}</th>
                        <th style="width: 18%;">{t['col_pattern']}</th>
                        <th style="width: 14%;">{t['col_quality']}</th>
                        <th style="width: 16%;">{t['col_status_source']}</th>
                        <th style="width: 16%;">{t['col_notes']}</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows_html}
                </tbody>
            </table>

            <div class="callout-box" style="font-size: 8pt; color: #64748b; margin-top: 1mm;">
                {t['morph_methodology_note']}
            </div>
        </div>
        {make_running_footer(6)}
    </div>
    """

    # =========================================================================
    # PAGE 7: CHAPTER 4 CONT: PATTERN DISTRIBUTION & MORPHOGENESIS
    # =========================================================================
    if valid_pattern_count == 0:
        dist_body_html = f"""
        <div class="callout-box callout-teal" style="padding: 4.5mm; font-size: 9pt; line-height: 1.5; margin-bottom: 3.5mm;">
            <strong style="font-size: 10.5pt; color: #0f766e;">{t['deferred_card_title']}</strong><br/>
            <span style="color: #64748b; font-size: 8.5pt;">{t['deferred_card_sub']}</span><br/><br/>
            {t['deferred_card_body'].format(student_name=student_name)}
        </div>
        """
    else:
        loop_cnt = pattern_counts["LOOP"]
        whorl_cnt = pattern_counts["WHORL"]
        arch_cnt = pattern_counts["ARCH"]
        l_pct = loop_cnt / valid_pattern_count * 100.0
        w_pct = whorl_cnt / valid_pattern_count * 100.0
        a_pct = arch_cnt / valid_pattern_count * 100.0

        c_str = lambda c: to_bengali_digits(c) if is_bn else str(c)
        p_str = lambda p: to_bengali_digits(f"{p:.1f}") if is_bn else f"{p:.1f}"

        dist_body_html = f"""
        <table class="data-table" style="margin-bottom: 3mm;">
            <thead>
                <tr>
                    <th>{t['freq_col_pattern']}</th>
                    <th>{t['freq_col_count']}</th>
                    <th>{t['freq_col_pct'].format(valid_count=valid_count_str)}</th>
                    <th>{t['freq_col_benchmark']}</th>
                    <th>{t['freq_col_ridge']}</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>{'লুপ (Loop)' if is_bn else 'Loop (Ulnar / Radial)'}</strong></td>
                    <td>{c_str(loop_cnt)}</td>
                    <td><strong>{p_str(l_pct)}%</strong></td>
                    <td>{'৬০% – ৬৫%' if is_bn else '60% – 65%'}</td>
                    <td>{'১টি ডেল্টা; বাঁকানো রেখাপ্রবাহ' if is_bn else 'One delta triradius; recurving ridge flow'}</td>
                </tr>
                <tr>
                    <td><strong>{'ঘূর্ণি / হোর্ল (Whorl)' if is_bn else 'Whorl (Spiral / Target)'}</strong></td>
                    <td>{c_str(whorl_cnt)}</td>
                    <td><strong>{p_str(w_pct)}%</strong></td>
                    <td>{'৩০% – ৩৫%' if is_bn else '30% – 35%'}</td>
                    <td>{'২ বা ততোধিক ডেল্টা; বৃত্তাকার সর্পিল' if is_bn else 'Two or more deltas; concentric spiral ridges'}</td>
                </tr>
                <tr>
                    <td><strong>{'আর্চ (Arch)' if is_bn else 'Arch (Plain / Tented)'}</strong></td>
                    <td>{c_str(arch_cnt)}</td>
                    <td><strong>{p_str(a_pct)}%</strong></td>
                    <td>{'৫%' if is_bn else '5%'}</td>
                    <td>{'ডেল্টাহীন; সরল তরঙ্গপ্রবাহ' if is_bn else 'Zero deltas; continuous wave/tent ridge flow'}</td>
                </tr>
                <tr style="background: #f0fdfa; font-weight: bold;">
                    <td>{'সর্বমোট যাচাইকৃত' if is_bn else 'Total Verified Patterns'}</td>
                    <td>{c_str(valid_pattern_count)}</td>
                    <td>{'১০০.০%' if is_bn else '100.0%'}</td>
                    <td>{'১০০.০%' if is_bn else '100.0%'}</td>
                    <td>{'অনির্ধারিত ছাপ হিসাবের বাইরে' if is_bn else 'Excludes inconclusive/unreviewed impressions'}</td>
                </tr>
            </tbody>
        </table>
        """

    html += f"""
    <div class="page" id="page-07">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch4_cont_tag']}</div>
            <h1 class="page-title">{t['ch4_dist_title']}</h1>
            <p class="body-lead">{t['ch4_dist_intro'].format(valid_count=valid_count_str)}</p>

            {dist_body_html}

            <h2 class="section-title" style="margin-top: 1mm;">{t['morphogenesis_heading']}</h2>
            <p class="body-text">{t['morphogenesis_body']}</p>

            <h3 class="sub-title" style="margin-top: 2mm;">{t['limitations_heading']}</h3>
            <p class="body-text" style="font-size: 8.5pt; color: #64748b;">{t['limitations_body']}</p>
        </div>
        {make_running_footer(7)}
    </div>
    """

    # =========================================================================
    # PAGE 8: EDUCATIONAL FOUNDATION: THE FISH & THE TREE
    # =========================================================================
    html += f"""
    <div class="page" id="page-08">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['edu_tag']}</div>
            <h1 class="page-title">{t['edu_title']}</h1>
            <p class="body-lead">{t['edu_intro']}</p>

            <!-- Vector Illustration: Fish & Tree -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 3mm; margin-bottom: 3.5mm; text-align: center;">
                <svg viewBox="0 0 500 180" style="width: 100%; height: 55mm;">
                    <!-- Sky & Ground -->
                    <rect width="500" height="180" rx="6" fill="#f8fafc"/>
                    <rect y="150" width="500" height="30" fill="#e2e8f0"/>
                    
                    <!-- Aquarium / Ocean (Left) -->
                    <rect x="25" y="45" width="130" height="105" rx="8" fill="#e0f2fe" stroke="#38bdf8" stroke-width="2"/>
                    <path d="M 25,75 Q 55,68 90,75 T 155,75 L 155,150 L 25,150 Z" fill="#bae6fd" opacity="0.6"/>
                    <!-- Fish -->
                    <ellipse cx="85" cy="105" rx="28" ry="16" fill="#0284c7"/>
                    <polygon points="113,105 130,92 130,118" fill="#0284c7"/>
                    <circle cx="70" cy="101" r="3.5" fill="#ffffff"/>
                    <circle cx="69" cy="101" r="1.8" fill="#0f172a"/>
                    <circle cx="62" cy="88" r="4" fill="none" stroke="#38bdf8" stroke-width="1.5"/>
                    <circle cx="56" cy="74" r="3" fill="none" stroke="#38bdf8" stroke-width="1.2"/>
                    <text x="90" y="140" font-family="'Noto Sans Bengali', sans-serif" font-size="10" font-weight="bold" fill="#0369a1" text-anchor="middle">{'মাছ (সাঁতার)' if is_bn else 'The Fish (Swim)'}</text>

                    <!-- Tree (Right) -->
                    <rect x="360" y="55" width="22" height="95" rx="3" fill="#92400e"/>
                    <!-- Tree foliage -->
                    <circle cx="371" cy="48" r="42" fill="#16a34a" opacity="0.9"/>
                    <circle cx="340" cy="55" r="28" fill="#15803d" opacity="0.85"/>
                    <circle cx="400" cy="55" r="28" fill="#15803d" opacity="0.85"/>
                    <circle cx="371" cy="22" r="24" fill="#22c55e" opacity="0.95"/>
                    
                    <!-- Animals on Tree / Ground -->
                    <!-- Bird in Sky -->
                    <path d="M 230,45 Q 242,32 254,45 Q 266,32 278,45" fill="none" stroke="#6366f1" stroke-width="3"/>
                    <text x="254" y="62" font-family="'Noto Sans Bengali', sans-serif" font-size="9" font-weight="bold" fill="#4338ca" text-anchor="middle">{'পাখি (উড্ডয়ন)' if is_bn else 'The Bird (Flight)'}</text>

                    <!-- Squirrel Climbing Tree -->
                    <ellipse cx="348" cy="85" rx="10" ry="7" fill="#d97706"/>
                    <circle cx="342" cy="80" r="5" fill="#d97706"/>
                    <text x="312" y="90" font-family="'Noto Sans Bengali', sans-serif" font-size="8.5" font-weight="bold" fill="#b45309" text-anchor="end">{'কাঠবিড়ালি' if is_bn else 'Squirrel'}</text>

                    <!-- Elephant Standing on Ground -->
                    <ellipse cx="230" cy="125" rx="32" ry="22" fill="#64748b"/>
                    <circle cx="202" cy="115" r="14" fill="#64748b"/>
                    <path d="M 194,120 Q 186,132 188,142" fill="none" stroke="#64748b" stroke-width="5" stroke-linecap="round"/>
                    <rect x="210" y="142" width="7" height="15" fill="#475569"/>
                    <rect x="238" y="142" width="7" height="15" fill="#475569"/>
                    <text x="230" y="168" font-family="'Noto Sans Bengali', sans-serif" font-size="9" font-weight="bold" fill="#334155" text-anchor="middle">{'হাতি (শক্তি ও স্থায়িত্ব)' if is_bn else 'Elephant (Strength)'}</text>
                </svg>
            </div>

            <!-- Quote Box -->
            <div class="callout-box callout-teal" style="font-size: 9.5pt; line-height: 1.45; margin-bottom: 3.5mm;">
                <em>{t['einstein_quote']}</em>
            </div>

            <!-- Archetypes Description -->
            <h2 class="section-title">{t['archetypes_heading']}</h2>
            <div class="callout-box" style="line-height: 1.55; font-size: 9pt;">
                <div>{t['archetype_fish']}</div>
                <div style="margin-top: 1.8mm;">{t['archetype_bird']}</div>
                <div style="margin-top: 1.8mm;">{t['archetype_squirrel']}</div>
                <div style="margin-top: 1.8mm;">{t['archetype_elephant']}</div>
            </div>
        </div>
        {make_running_footer(8)}
    </div>
    """

    # =========================================================================
    # PAGE 9: CHAPTER 5: QUESTIONNAIRE SUMMARY & DATA PROVENANCE
    # =========================================================================
    html += f"""
    <div class="page" id="page-09">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch5_tag']}</div>
            <h1 class="page-title">{t['ch5_title']}</h1>
            <p class="body-lead">{t['ch5_intro']}</p>

            <table class="data-table" style="margin-bottom: 3.5mm;">
                <thead>
                    <tr>
                        <th>{t['q_col_param']}</th>
                        <th>{t['q_col_val']}</th>
                        <th>{t['q_col_status']}</th>
                        <th>{t['q_col_privacy']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'প্রশ্নপত্র সংস্করণ' if is_bn else 'Questionnaire Version'}</strong></td>
                        <td>{'সংস্করণ ' + q_version + '.০' if is_bn else 'Version ' + q_version + '.0'}</td>
                        <td><span style="color: #16a34a; font-weight: bold;">● {'যাচাইকৃত সংস্করণ' if is_bn else 'Verified Version'}</span></td>
                        <td>{'অপরিবর্তনীয় স্ন্যাপশট' if is_bn else 'Immutable historical record'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'উত্তরদাতার ভূমিকা' if is_bn else 'Respondent Role'}</strong></td>
                        <td>{q_respondent}</td>
                        <td><span style="color: #16a34a; font-weight: bold;">● {'সার্টিফাইড প্রক্রিয়া' if is_bn else 'Certified Intake'}</span></td>
                        <td>{'ভূমিকাভিত্তিক প্রবেশাধিকার' if is_bn else 'Role-based access controlled'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'সম্পন্নতার স্থিতি' if is_bn else 'Completion Status'}</strong></td>
                        <td><strong>{q_status}</strong></td>
                        <td>{q_completed_date}</td>
                        <td>{'অনুমোদিত কর্মী পর্যালোচনা' if is_bn else 'Authorized staff submission only'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'বায়োমেট্রিক বিচ্ছিন্নতা' if is_bn else 'Biometric Isolation'}</strong></td>
                        <td>{'সম্পূর্ণ সংযোগহীন' if is_bn else 'Strictly Disconnected'}</td>
                        <td><span style="color: #16a34a; font-weight: bold;">● {'শূন্য বায়োমেট্রিক প্রভাব' if is_bn else 'Zero Biometric Coupling'}</span></td>
                        <td>{'প্রশ্নোত্তর স্বাধীনভাবে মূল্যায়িত' if is_bn else 'Questionnaire independent of biometrics'}</td>
                    </tr>
                </tbody>
            </table>

            <h2 class="section-title">{'মূল্যায়িত প্রশ্নপত্র অনুসন্ধানের বিভাগসমূহ' if is_bn else 'Evaluated Questionnaire Intake Categories'}</h2>
            <table class="data-table" style="font-size: 8pt;">
                <thead>
                    <tr>
                        <th style="width: 24%;">{t['cat_col_category']}</th>
                        <th style="width: 42%;">{t['cat_col_scope']}</th>
                        <th style="width: 20%;">{t['cat_col_source']}</th>
                        <th style="width: 14%;">{t['cat_col_status']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'ক. ব্যক্তিগত আগ্রহ ও প্রিয় বিষয়' if is_bn else 'A. Personal Interests'}</strong></td>
                        <td>{'পছন্দের বিষয় ও সৃজনশীল শখের বিবরণ' if is_bn else 'Favorite subjects, hobbies, and reading areas'}</td>
                        <td>{'শিক্ষার্থীর আত্ম-প্রতিবেদন' if is_bn else 'Student Self-Report'}</td>
                        <td>{'নথিভুক্ত' if is_bn else 'Recorded'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'খ. শিখন পছন্দ ও স্বাচ্ছন্দ্য' if is_bn else 'B. Learning Preferences'}</strong></td>
                        <td>{'৭টি সংবেদনশীল ও অধ্যয়ন মাধ্যমের রেটিং' if is_bn else '7 sensory & study modality ratings'}</td>
                        <td>{'শিক্ষার্থীর আত্ম-প্রতিবেদন' if is_bn else 'Student Self-Report'}</td>
                        <td>{'বিশ্লেষিত (অধ্যায় ৭)' if is_bn else 'Analyzed (Ch 7)'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'গ. অধ্যয়নের অভ্যাস ও পরিবেশ' if is_bn else 'C. Study Habits'}</strong></td>
                        <td>{'নিয়মিত পড়ার সময়সূচি ও পুনরাবৃত্তির নিয়ম' if is_bn else 'Study schedule, quiet desk, and active recall'}</td>
                        <td>{'শিক্ষার্থী / অভিভাবক' if is_bn else 'Student / Parent'}</td>
                        <td>{'নথিভুক্ত' if is_bn else 'Recorded'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'ঘ. ব্যক্তিত্ব প্রতিফলন' if is_bn else 'D. Personality Reflection'}</strong></td>
                        <td>{'চার পাখির রূপক কাঠামো ও আচরণিক বৈশিষ্ট্য' if is_bn else 'Four Bird Archetype items & behavioral reflection'}</td>
                        <td>{'শিক্ষার্থীর আত্ম-প্রতিবেদন' if is_bn else 'Student Self-Report'}</td>
                        <td>{'বিশ্লেষিত (অধ্যায় ৬)' if is_bn else 'Analyzed (Ch 6)'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'ঙ. বহুবিধ বুদ্ধিমত্তা অন্বেষণ' if is_bn else 'E. Multiple Intelligences'}</strong></td>
                        <td>{'৮টি কার্যকলাপ ও মেধার আগ্রহের পরিমাপ' if is_bn else '8 activity-interest engagement ratings'}</td>
                        <td>{'শিক্ষার্থীর আত্ম-প্রতিবেদন' if is_bn else 'Student Self-Report'}</td>
                        <td>{'বিশ্লেষিত (অধ্যায় ৮)' if is_bn else 'Analyzed (Ch 8)'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'চ. ক্যারিয়ার অন্বেষণ' if is_bn else 'F. Career Exploration'}</strong></td>
                        <td>{'সম্ভাব্য উচ্চশিক্ষা ও পেশাগত আগ্রহের ক্ষেত্র' if is_bn else 'Exploratory career pathways and subjects'}</td>
                        <td>{'শিক্ষার্থী / কাউন্সেলর' if is_bn else 'Student / Counsellor'}</td>
                        <td>{'ম্যাপকৃত (অধ্যায় ১১)' if is_bn else 'Mapped (Ch 11)'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'ছ. অভিভাবক ও কাউন্সেলর পর্যবেক্ষণ' if is_bn else 'G. Parent & Counsellor'}</strong></td>
                        <td>{'পারিবারিক পর্যবেক্ষণ ও মুখোমুখি সেশনের সারসংক্ষেপ' if is_bn else 'Home observations and qualitative session notes'}</td>
                        <td>{'অভিভাবক / কাউন্সেলর' if is_bn else 'Parent / Counsellor'}</td>
                        <td>{'সমন্বিত (অধ্যায় ১৪)' if is_bn else 'Integrated (Ch 14)'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(9)}
    </div>
    """

    # =========================================================================
    # PAGE 10: CHAPTER 6: PERSONALITY REFLECTION: FOUR BIRD ARCHETYPES
    # =========================================================================
    arch_completed = isinstance(archetype_data, dict) and archetype_data.get("status") == "COMPLETED"
    arch_scores = (archetype_data.get("scores") or {}) if arch_completed else {}

    def format_bird_score_html(bird_key):
        val = arch_scores.get(bird_key) if arch_completed else None
        if val is not None:
            num_str = f"{float(val):.1f}"
            pct_txt = f"{to_bengali_digits(num_str) if is_bn else num_str}%"
            sub_txt = "মূল্যায়িত" if is_bn else "Assessed"
            return pct_txt, sub_txt
        return ("অপেক্ষমান" if is_bn else "Pending"), ("উত্তর সংগৃহীত হয়নি" if is_bn else "Unassessed")

    eagle_pct_txt, eagle_sub_txt = format_bird_score_html("EAGLE")
    owl_pct_txt, owl_sub_txt = format_bird_score_html("OWL")
    peacock_pct_txt, peacock_sub_txt = format_bird_score_html("PEACOCK")
    dove_pct_txt, dove_sub_txt = format_bird_score_html("DOVE")

    html += f"""
    <div class="page" id="page-10">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch6_tag']}</div>
            <h1 class="page-title">{t['ch6_title']}</h1>
            <p class="body-lead">{t['ch6_intro']}</p>

            <!-- Four Bird Archetypes Matrix Cards -->
            <div style="display: flex; gap: 2.5mm; margin-bottom: 3.5mm;">
                <!-- Eagle -->
                <div style="flex: 1; border: 1.5px solid #d97706; background: #fffbeb; border-radius: 5px; overflow: hidden;">
                    <div style="background: #d97706; color: #ffffff; padding: 2mm 1mm; text-align: center; font-weight: bold; font-size: 9pt;">
                        {'ঈগল (Eagle)' if is_bn else 'Eagle'}
                    </div>
                    <div style="padding: 2.5mm 2mm; text-align: center;">
                        <div style="font-size: 7.5pt; font-weight: bold; color: #b45309; margin-bottom: 1.5mm;">{'কর্মোদ্যোগ ও ফলাফল' if is_bn else 'Action & Results'}</div>
                        <div style="background: #ffffff; border: 1px solid #fde68a; border-radius: 4px; padding: 1.5mm; margin-bottom: 2mm;">
                            <div style="font-size: 11pt; font-weight: bold; color: #d97706;">{eagle_pct_txt}</div>
                            <div style="font-size: 6.5pt; color: #64748b;">{eagle_sub_txt}</div>
                        </div>
                        <div style="font-size: 7pt; color: #475569; line-height: 1.35;">{'প্রত্যক্ষ, সিদ্ধান্ত গ্রহণে তৎপর ও লক্ষ্যমুখী।' if is_bn else 'Decisive, goal-oriented, takes initiative.'}</div>
                    </div>
                </div>
                <!-- Owl -->
                <div style="flex: 1; border: 1.5px solid #1e3a8a; background: #f8fafc; border-radius: 5px; overflow: hidden;">
                    <div style="background: #1e3a8a; color: #ffffff; padding: 2mm 1mm; text-align: center; font-weight: bold; font-size: 9pt;">
                        {'পেঁচা (Owl)' if is_bn else 'Owl'}
                    </div>
                    <div style="padding: 2.5mm 2mm; text-align: center;">
                        <div style="font-size: 7.5pt; font-weight: bold; color: #1e3a8a; margin-bottom: 1.5mm;">{'যুক্তি ও বিশ্লেষণ' if is_bn else 'Logic & Analysis'}</div>
                        <div style="background: #ffffff; border: 1px solid #cbd5e1; border-radius: 4px; padding: 1.5mm; margin-bottom: 2mm;">
                            <div style="font-size: 11pt; font-weight: bold; color: #1e3a8a;">{owl_pct_txt}</div>
                            <div style="font-size: 6.5pt; color: #64748b;">{owl_sub_txt}</div>
                        </div>
                        <div style="font-size: 7pt; color: #475569; line-height: 1.35;">{'পদ্ধতিগত, সুশৃঙ্খল ও নির্ভুলতা সন্ধানকারী।' if is_bn else 'Systematic, detail-focused, values accuracy.'}</div>
                    </div>
                </div>
                <!-- Peacock -->
                <div style="flex: 1; border: 1.5px solid #7c3aed; background: #faf5ff; border-radius: 5px; overflow: hidden;">
                    <div style="background: #7c3aed; color: #ffffff; padding: 2mm 1mm; text-align: center; font-weight: bold; font-size: 9pt;">
                        {'ময়ূর (Peacock)' if is_bn else 'Peacock'}
                    </div>
                    <div style="padding: 2.5mm 2mm; text-align: center;">
                        <div style="font-size: 7.5pt; font-weight: bold; color: #6d28d9; margin-bottom: 1.5mm;">{'সৃজন ও সামাজিক প্রকাশ' if is_bn else 'Expression & Energy'}</div>
                        <div style="background: #ffffff; border: 1px solid #ddd6fe; border-radius: 4px; padding: 1.5mm; margin-bottom: 2mm;">
                            <div style="font-size: 11pt; font-weight: bold; color: #7c3aed;">{peacock_pct_txt}</div>
                            <div style="font-size: 6.5pt; color: #64748b;">{peacock_sub_txt}</div>
                        </div>
                        <div style="font-size: 7pt; color: #475569; line-height: 1.35;">{'প্রাণবন্ত, সৃজনশীল ও ভাবপ্রকাশে সাবলীল।' if is_bn else 'Enthusiastic, creative, socially articulate.'}</div>
                    </div>
                </div>
                <!-- Dove -->
                <div style="flex: 1; border: 1.5px solid #0d9488; background: #f0fdfa; border-radius: 5px; overflow: hidden;">
                    <div style="background: #0d9488; color: #ffffff; padding: 2mm 1mm; text-align: center; font-weight: bold; font-size: 9pt;">
                        {'ঘুঘু (Dove)' if is_bn else 'Dove'}
                    </div>
                    <div style="padding: 2.5mm 2mm; text-align: center;">
                        <div style="font-size: 7.5pt; font-weight: bold; color: #0f766e; margin-bottom: 1.5mm;">{'ধৈর্য ও সহযোগিতা' if is_bn else 'Harmony & Support'}</div>
                        <div style="background: #ffffff; border: 1px solid #99f6e4; border-radius: 4px; padding: 1.5mm; margin-bottom: 2mm;">
                            <div style="font-size: 11pt; font-weight: bold; color: #0d9488;">{dove_pct_txt}</div>
                            <div style="font-size: 6.5pt; color: #64748b;">{dove_sub_txt}</div>
                        </div>
                        <div style="font-size: 7pt; color: #475569; line-height: 1.35;">{'সহানুভূতিশীল, শান্ত ও দলগত সহযোগী।' if is_bn else 'Cooperative, patient, relationship-oriented.'}</div>
                    </div>
                </div>
            </div>

            <h2 class="section-title">{'চার ব্যক্তিত্ব ধরনের বৈশিষ্ট্য ও প্রতিফলন নির্দেশিকা' if is_bn else 'Archetype Descriptions & Student Reflection Guidance'}</h2>
            <div class="callout-box" style="line-height: 1.55; font-size: 8.8pt;">
                <div>{t['bird_eagle_desc']}</div>
                <div style="margin-top: 2mm;">{t['bird_owl_desc']}</div>
                <div style="margin-top: 2mm;">{t['bird_peacock_desc']}</div>
                <div style="margin-top: 2mm;">{t['bird_dove_desc']}</div>
            </div>
        </div>
        {make_running_footer(10)}
    </div>
    """

    # =========================================================================
    # PAGE 11: CHAPTER 7: SELF-REPORTED LEARNING PREFERENCES
    # =========================================================================
    pref_dims = (pref_data.get("dimensions") or {}) if isinstance(pref_data, dict) else {}
    pref_items = [
        ("visual_materials", "দৃশ্যগত উপাদান (চিত্র ও ডায়াগ্রাম)" if is_bn else "Visual Materials (Diagrams & Charts)", "#0d9488"),
        ("listening_discussion", "শ্রবণ ও আলোচনা (বক্তৃতা ও প্রশ্নোত্তর)" if is_bn else "Listening & Discussion (Dialogue & Lectures)", "#1e3a8a"),
        ("reading_writing", "পঠন ও নোট তৈরি (পাঠ্যপুস্তক ও সারাংশ)" if is_bn else "Reading & Written Notes (Textbooks & Summaries)", "#0284c7"),
        ("hands_on_demos", "হাতে-কলমে কাজ (বাস্তব পরীক্ষা ও মডেলিং)" if is_bn else "Hands-on Practice (Demonstrations & Doing)", "#d97706"),
        ("individual_study", "একক অধ্যয়ন (নীরব স্ব-অনুশীলন)" if is_bn else "Individual Study (Quiet Self-Pacing)", "#7c3aed"),
        ("collaborative_study", "দলগত অধ্যয়ন (সহপাঠী আলোচনা ও কুইজ)" if is_bn else "Collaborative Study (Peer Pods & Quizzing)", "#e11d48"),
        ("practice_problem_solving", "কাঠামোবদ্ধ সমাধান (অনুশীলনী ও সমস্যা সমাধান)" if is_bn else "Structured Practice (Problem Sets & Drills)", "#16a34a"),
    ]

    pref_bars_html = ""
    for dim_key, label, col in pref_items:
        dim_entry = pref_dims.get(dim_key) if isinstance(pref_dims.get(dim_key), dict) else {}
        score = dim_entry.get("score")
        if score is not None:
            bar_w = max(0.0, min(100.0, float(score)))
            s_num = f"{bar_w:.0f}"
            s_display = f"{to_bengali_digits(s_num) if is_bn else s_num}%"
        else:
            bar_w = 0.0
            s_display = "অপেক্ষমান" if is_bn else "Pending"

        pref_bars_html += f"""
        <div style="display: flex; align-items: center; gap: 3mm; margin-bottom: 2mm;">
            <div style="width: 44%; font-size: 8pt; font-weight: bold; color: #334155;">{label}</div>
            <div style="flex: 1; background: #e2e8f0; height: 4mm; border-radius: 2mm; overflow: hidden;">
                <div style="width: {bar_w}%; background: {col}; height: 100%; border-radius: 2mm;"></div>
            </div>
            <div style="width: 10%; text-align: right; font-size: 8pt; font-weight: bold; color: #1e3a8a;">{s_display}</div>
        </div>
        """

    html += f"""
    <div class="page" id="page-11">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch7_tag']}</div>
            <h1 class="page-title">{t['ch7_title']}</h1>
            <p class="body-lead">{t['ch7_intro']}</p>

            <div class="callout-box" style="padding: 3mm 4mm; margin-bottom: 3.5mm;">
                <strong style="color: #1e3a8a; font-size: 8.5pt;">{'৭-মাত্রার শিখন স্বাচ্ছন্দ্য প্রোফাইল' if is_bn else 'Self-Reported Learning Preferences (7-Dimension Profile)'}</strong>
                <div style="margin-top: 2.5mm;">{pref_bars_html}</div>
            </div>

            <h2 class="section-title">{'উপযোগী শিক্ষাতাত্ত্বিক অধ্যয়ন কৌশল' if is_bn else 'Targeted Pedagogical Study Strategies'}</h2>
            <table class="data-table" style="font-size: 8pt;">
                <thead>
                    <tr>
                        <th style="width: 24%;">{t['col_modality']}</th>
                        <th style="width: 44%;">{t['col_technique']}</th>
                        <th style="width: 32%;">{t['col_home_env']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'দৃশ্যগত উপাদান' if is_bn else 'Visual Materials'}</strong></td>
                        <td>{'মাইন্ড ম্যাপ, রঙ-চিহ্নিত রিভিশন কার্ড এবং প্রবাহচিত্র ব্যবহার করুন।' if is_bn else 'Use mind maps, dual-coding flowcharts, and color-coded revision cards.'}</td>
                        <td>{'কঠিন প্রমাণ ও সূত্র স্কেচ করার জন্য হোয়াইটবোর্ড।' if is_bn else 'Whiteboard for sketching difficult proofs and timelines.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'শ্রবণ ও আলোচনা' if is_bn else 'Listening & Discussion'}</strong></td>
                        <td>{'অন্য কাউকে বুঝিয়ে বলার মাধ্যমে পড়া (ফাইনম্যান টেকনিক); অডিও রেকর্ড।' if is_bn else 'Explain concepts aloud (Feynman technique); record audio summaries.'}</td>
                        <td>{'পারিবারিক আড্ডায় দিনের নতুন ধারণার আলোচনা।' if is_bn else 'Discuss daily takeaways during family dinner conversations.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'পঠন ও লিখন' if is_bn else 'Reading & Writing'}</strong></td>
                        <td>{'কর্নেল নোটপদ্ধতি অনুসরণ; নিজের ভাষায় সারাংশ রচনা।' if is_bn else 'Maintain structured Cornell-style notes; write chapter syntheses.'}</td>
                        <td>{'পড়ার টেবিলে প্রয়োজনীয় বইয়ের সুশৃঙ্খল বিন্যাস।' if is_bn else 'Curated quiet reading library with reference texts.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'হাতে-কলমে কাজ' if is_bn else 'Hands-on Practice'}</strong></td>
                        <td>{'সময় বেঁধে মক টেস্ট এবং বাস্তব পরীক্ষামূলক সমস্যা সমাধান।' if is_bn else 'Prioritize timed problem sets, practical kits, and mock tests.'}</td>
                        <td>{'বিক্ষেপহীন নিরিবিলি পড়ার টেবিলের পরিবেশ।' if is_bn else 'Dedicated distraction-free desk equipped with needed materials.'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(11)}
    </div>
    """

    # =========================================================================
    # PAGE 12: CHAPTER 8: MULTIPLE INTELLIGENCES FRAMEWORK
    # =========================================================================
    mi_domains = (mi_data.get("domains") or {}) if isinstance(mi_data, dict) else {}
    mi_items = [
        ("logical_mathematical", "যৌক্তিক-গাণিতিক (Logical-Mathematical)" if is_bn else "Logical-Mathematical", "#0d9488"),
        ("linguistic", "ভাষাগত ও বাচনিক (Linguistic & Verbal)" if is_bn else "Linguistic & Verbal", "#1e3a8a"),
        ("visual_spatial", "স্থানিক ও চাক্ষুষ (Visual-Spatial)" if is_bn else "Visual-Spatial", "#0284c7"),
        ("bodily_kinesthetic", "শারীরবৃত্তীয়-গতিশীল (Bodily-Kinesthetic)" if is_bn else "Bodily-Kinesthetic", "#d97706"),
        ("musical", "সঙ্গীত ও ছন্দময় (Musical & Rhythmic)" if is_bn else "Musical & Rhythmic", "#7c3aed"),
        ("interpersonal", "আন্তঃব্যক্তিক (Interpersonal & Social)" if is_bn else "Interpersonal & Social", "#e11d48"),
        ("intrapersonal", "আত্ম-অনুসন্ধানী (Intrapersonal)" if is_bn else "Intrapersonal & Reflective", "#16a34a"),
        ("naturalistic", "প্রাকৃতিক ও বাস্তুসংস্থানিক (Naturalistic)" if is_bn else "Naturalistic & Ecological", "#14b8a6"),
    ]

    mi_bars_html = ""
    for dom_key, label, col in mi_items:
        dom_entry = mi_domains.get(dom_key) if isinstance(mi_domains.get(dom_key), dict) else {}
        score = dom_entry.get("score")
        if score is not None:
            bar_w = max(0.0, min(100.0, float(score)))
            s_num = f"{bar_w:.0f}"
            s_val = to_bengali_digits(s_num) if is_bn else s_num
            level_str = (
                ("উচ্চ" if bar_w >= 75 else ("মধ্যম" if bar_w >= 50 else "অন্বেষণমূলক"))
                if is_bn
                else ("High" if bar_w >= 75 else ("Moderate" if bar_w >= 50 else "Exploratory"))
            )
            s_display = f"{s_val}% ({level_str})"
        else:
            bar_w = 0.0
            s_display = "অপেক্ষমান" if is_bn else "Pending"

        mi_bars_html += f"""
        <div style="display: flex; align-items: center; gap: 3mm; margin-bottom: 1.8mm;">
            <div style="width: 44%; font-size: 8pt; font-weight: bold; color: #334155;">{label}</div>
            <div style="flex: 1; background: #e2e8f0; height: 3.8mm; border-radius: 2mm; overflow: hidden;">
                <div style="width: {bar_w}%; background: {col}; height: 100%; border-radius: 2mm;"></div>
            </div>
            <div style="width: 14%; text-align: right; font-size: 7.5pt; font-weight: bold; color: #1e3a8a;">{s_display}</div>
        </div>
        """

    html += f"""
    <div class="page" id="page-12">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch8_tag']}</div>
            <h1 class="page-title">{t['ch8_title']}</h1>
            <p class="body-lead">{t['ch8_intro']}</p>

            <div class="callout-box" style="padding: 3mm 4mm; margin-bottom: 3.5mm;">
                <strong style="color: #1e3a8a; font-size: 8.5pt;">{'হাওয়ার্ড গার্ডনারের ৮টি আগ্রহ ক্ষেত্র' if is_bn else 'Multiple Intelligences Exploratory Survey (8 Activity Domains)'}</strong>
                <div style="margin-top: 2.2mm;">{mi_bars_html}</div>
            </div>

            <h2 class="section-title">{'আগ্রহের ক্ষেত্র ও পাঠ্যক্রমের প্রাসঙ্গিকতা' if is_bn else 'Gardner Domain Descriptions & Curriculum Connections'}</h2>
            <table class="data-table" style="font-size: 8pt;">
                <thead>
                    <tr>
                        <th style="width: 25%;">{t['col_intelligence']}</th>
                        <th style="width: 43%;">{t['col_activity_profile']}</th>
                        <th style="width: 32%;">{t['col_curriculum']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'যৌক্তিক-গাণিতিক' if is_bn else 'Logical-Mathematical'}</strong></td>
                        <td>{'বিমূর্ত যুক্তি, প্যাটার্ন বিশ্লেষণ ও অ্যালগরিদমিক চিন্তা।' if is_bn else 'Abstract reasoning, pattern deduction, algorithmic problem solving.'}</td>
                        <td>{'গণিত, পদার্থবিজ্ঞান, কম্পিউটার সায়েন্স, অর্থনীতি।' if is_bn else 'Mathematics, Physics, Computer Science, Economics.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'ভাষাগত ও বাচনিক' if is_bn else 'Linguistic & Verbal'}</strong></td>
                        <td>{'ভাষার ভাবপ্রকাশ, বিতর্ক, প্রবন্ধ রচনা ও গভীর পঠন।' if is_bn else 'Language nuance, persuasive writing, reading comprehension, debate.'}</td>
                        <td>{'সাহিত্য, ইতিহাস, সাংবাদিকতা, আইন, সৃজনশীল লেখা।' if is_bn else 'Literature, History, Journalism, Law, Creative Writing.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'স্থানিক ও চাক্ষুষ' if is_bn else 'Visual-Spatial'}</strong></td>
                        <td>{'ত্রিমাত্রিক কল্পনা, মানচিত্র অনুধাবন ও গ্রাফিক্যাল ডিজাইন।' if is_bn else 'Mental spatial rotation, 3D visualization, architectural design.'}</td>
                        <td>{'জ্যামিতি, ডিজাইন টেকনোলজি, আর্কিটেকচার, চারুকলা।' if is_bn else 'Geometry, Design Technology, Architecture, Fine Arts.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'আত্ম-অনুসন্ধানী' if is_bn else 'Intrapersonal'}</strong></td>
                        <td>{'আত্মসচেতনতা, লক্ষ্য নির্ধারণ ও নিজের শিখন পর্যালোচনা।' if is_bn else 'Metacognitive awareness, independent goal tracking, self-regulation.'}</td>
                        <td>{'মনোবিজ্ঞান, দর্শন, স্বাধীন গবেষণা ও প্রজেক্ট।' if is_bn else 'Philosophy, Psychology, Independent Research, Capstone Projects.'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(12)}
    </div>
    """

    # =========================================================================
    # PAGE 13: CHAPTER 9: CONTEXTUAL EDUCATIONAL SWOT REFLECTION
    # =========================================================================
    def format_swot_items(items):
        html_items = ""
        for it in items:
            pt = it.get("point", "")
            src = it.get("source", "Intake")
            if is_bn:
                # Localize standard source names
                s_map = {
                    "Pending Intake": "কাউন্সেলিং অপেক্ষমান",
                    "Pedagogical Framework (TeacherMitra Study Architecture)": "শিক্ষাতাত্ত্বিক পরামর্শ (টিচারমিত্র)",
                    "Cognitive Hygiene Baseline (Digital Distraction Assessment)": "ডিজিটাল স্বাস্থ্য বিধি",
                    "Counsellor Academic Risk Evaluation": "কাউন্সেলর ঝুঁকি মূল্যায়ন",
                }
                src = s_map.get(src, src)
            html_items += f"<div style='margin-bottom: 2mm;'>&bull; <strong>{pt}</strong><br/><span style='font-size: 6.8pt; color: #0d9488;'>[{'উৎস:' if is_bn else 'Source:'} {src}]</span></div>"
        return html_items or f"<em>{'তথ্য অপেক্ষমান' if is_bn else 'Awaiting intake responses.'}</em>"

    s_items = format_swot_items(swot_data.get("strengths", []))
    w_items = format_swot_items(swot_data.get("weaknesses", []))
    o_items = format_swot_items(swot_data.get("opportunities", []))
    t_items = format_swot_items(swot_data.get("threats", []))

    html += f"""
    <div class="page" id="page-13">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch9_tag']}</div>
            <h1 class="page-title">{t['ch9_title']}</h1>
            <p class="body-lead">{t['ch9_intro']}</p>

            <!-- 4-Quadrant SWOT Matrix -->
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 3.5mm; margin-bottom: 3.5mm;">
                <!-- Strengths -->
                <div style="border: 1px solid #bbf7d0; border-radius: 5px; overflow: hidden; background: #f0fdf4;">
                    <div style="background: #166534; color: #ffffff; padding: 2mm 3mm; font-weight: bold; font-size: 8.5pt;">
                        {t['swot_s_title']}<br/><span style="font-size: 6.8pt; font-weight: normal; color: #bbf7d0;">{t['swot_s_sub']}</span>
                    </div>
                    <div style="padding: 3mm; font-size: 8pt; color: #166534; line-height: 1.4;">
                        {s_items}
                    </div>
                </div>
                <!-- Weaknesses -->
                <div style="border: 1px solid #fca5a5; border-radius: 5px; overflow: hidden; background: #fef2f2;">
                    <div style="background: #991b1b; color: #ffffff; padding: 2mm 3mm; font-weight: bold; font-size: 8.5pt;">
                        {t['swot_w_title']}<br/><span style="font-size: 6.8pt; font-weight: normal; color: #fca5a5;">{t['swot_w_sub']}</span>
                    </div>
                    <div style="padding: 3mm; font-size: 8pt; color: #991b1b; line-height: 1.4;">
                        {w_items}
                    </div>
                </div>
                <!-- Opportunities -->
                <div style="border: 1px solid #bfdbfe; border-radius: 5px; overflow: hidden; background: #eff6ff;">
                    <div style="background: #1e3a8a; color: #ffffff; padding: 2mm 3mm; font-weight: bold; font-size: 8.5pt;">
                        {t['swot_o_title']}<br/><span style="font-size: 6.8pt; font-weight: normal; color: #bfdbfe;">{t['swot_o_sub']}</span>
                    </div>
                    <div style="padding: 3mm; font-size: 8pt; color: #1e40af; line-height: 1.4;">
                        {o_items}
                    </div>
                </div>
                <!-- Threats -->
                <div style="border: 1px solid #fde68a; border-radius: 5px; overflow: hidden; background: #fffbeb;">
                    <div style="background: #d97706; color: #ffffff; padding: 2mm 3mm; font-weight: bold; font-size: 8.5pt;">
                        {t['swot_t_title']}<br/><span style="font-size: 6.8pt; font-weight: normal; color: #fde68a;">{t['swot_t_sub']}</span>
                    </div>
                    <div style="padding: 3mm; font-size: 8pt; color: #92400e; line-height: 1.4;">
                        {t_items}
                    </div>
                </div>
            </div>

            <div class="callout-box" style="font-size: 8pt; color: #64748b;">
                <strong>{'SWOT পর্যবেক্ষণ নীতি:' if is_bn else 'SWOT Governance Principle:'}</strong> {'এটি একটি সক্রিয় শিক্ষণ সহায়িকা যা প্রতি ৯০ দিন অন্তর নিয়মিত একাডেমিক মূল্যায়নের সময় হালনাগাদ করা বাঞ্ছনীয়।' if is_bn else 'This matrix is an active coaching document. It must be updated every 90 days during regular academic milestone reviews.'}
            </div>
        </div>
        {make_running_footer(13)}
    </div>
    """

    # =========================================================================
    # PAGE 14: CHAPTER 10: COGNITIVE & PSYCHOLOGICAL DOMAINS (NOT ASSESSED)
    # =========================================================================
    has_ext_cog = bool(extra_data and "cognitive_scores" in extra_data and extra_data["cognitive_scores"])
    ext_cog_rows = ""
    if has_ext_cog:
        for ext in extra_data["cognitive_scores"]:
            dom = ext.get("domain", "Verified Clinical Subtest")
            val = ext.get("score", "N/A")
            val_str = to_bengali_digits(val) if is_bn else str(val)
            interp = ext.get("interpretation", "Standard Score")
            norm_g = ext.get("norm_group", "Age-matched standardized cohort")
            ext_cog_rows += f"""
            <tr>
                <td><strong>{dom}</strong></td>
                <td><strong style="color: #16a34a;">{'মূল্যায়িত' if is_bn else 'Assessed'} ({val_str})</strong><br/><span style="font-size: 7.2pt;">{interp}</span></td>
                <td>{'বহিরাগত অনুমোদিত ব্যাটারি' if is_bn else 'External Verified Battery'}</td>
                <td>Norm: {norm_g}</td>
            </tr>
            """

    html += f"""
    <div class="page" id="page-14">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch10_tag']}</div>
            <h1 class="page-title">{t['ch10_title']}</h1>
            <p class="body-lead">{t['ch10_intro']}</p>

            <div class="callout-box callout-alert" style="margin-bottom: 3.5mm;">
                <strong style="font-size: 9.5pt;">{t['cog_box_title']}</strong><br/>
                <span style="font-size: 8.8pt;">{t['cog_box_body']}</span>
            </div>

            <table class="data-table" style="font-size: 8.2pt;">
                <thead>
                    <tr>
                        <th style="width: 26%;">{'মনস্তাত্ত্বিক / সংজ্ঞানাত্মক ক্ষেত্র' if is_bn else 'Cognitive / Clinical Domain'}</th>
                        <th style="width: 22%;">{'মূল্যায়ন স্থিতি' if is_bn else 'Assessment Status'}</th>
                        <th style="width: 26%;">{'প্রয়োজনীয় সাইকোমেট্রিক টেস্ট' if is_bn else 'Standard Psychometric Instrument'}</th>
                        <th style="width: 26%;">{'অনুমোদিত ক্লিনিক্যাল শর্ত' if is_bn else 'Clinical Requirement'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'সাধারণ বুদ্ধিমত্তা (IQ)' if is_bn else 'General Intelligence (IQ)'}</strong></td>
                        <td><strong style="color: #991b1b;">{t['not_assessed_badge']}</strong></td>
                        <td>WISC-V / Stanford-Binet 5</td>
                        <td>{'ক্লিনিক্যাল সাইকোলজিস্টের তত্ত্বাবধান' if is_bn else 'Licensed Clinical Psychologist only'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'কার্যকরী স্মৃতি ও প্রক্রিয়াকরণ' if is_bn else 'Working Memory & Processing'}</strong></td>
                        <td><strong style="color: #991b1b;">{t['not_assessed_badge']}</strong></td>
                        <td>WAIS-IV / Woodcock-Johnson IV</td>
                        <td>{'মানসম্মত সাবটেস্ট ও স্কোরিং' if is_bn else 'Standardized subtests & norm tables'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'মনোযোগ ও চঞ্চলতা (ADHD)' if is_bn else 'Attention / Executive Function (ADHD)'}</strong></td>
                        <td><strong style="color: #991b1b;">{t['not_assessed_badge']}</strong></td>
                        <td>Conners-3 / BRIEF-2 / TOVA</td>
                        <td>{'বহু-তথ্যভিত্তিক ক্লিনিক্যাল ব্যাটারি' if is_bn else 'Multi-informant clinical battery required'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'শিখন অসুবিধা (Dyslexia)' if is_bn else 'Specific Learning Difficulties (Dyslexia)'}</strong></td>
                        <td><strong style="color: #991b1b;">{t['not_assessed_badge']}</strong></td>
                        <td>DIDA-T / WRAT-5 / GORT-5</td>
                        <td>{'বিশেষ শিক্ষাগত ডায়াগনস্টিক টেস্ট' if is_bn else 'Formal diagnostic educational assessment'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অটিজম স্পেকট্রাম / স্নায়ুবিকাশ' if is_bn else 'Autism Spectrum / Neurodiversity'}</strong></td>
                        <td><strong style="color: #991b1b;">{t['not_assessed_badge']}</strong></td>
                        <td>ADOS-2 / ADI-R / CARS-2</td>
                        <td>{'বিশেষজ্ঞ চিকিৎসক দলের পর্যবেক্ষণ' if is_bn else 'Multidisciplinary developmental clinic'}</td>
                    </tr>
                    {ext_cog_rows}
                </tbody>
            </table>
        </div>
        {make_running_footer(14)}
    </div>
    """

    # =========================================================================
    # PAGE 15: CHAPTER 11: EXPLORATORY ACADEMIC & CAREER PATHWAYS
    # =========================================================================
    career_rows_html = ""
    for cm in career_matches[:4]:
        c_title = cm.get("title", "")
        c_desc = cm.get("description", "")
        lvl = cm.get("match_level", "Exploratory")
        subj = ", ".join(cm.get("foundation_subjects", []))
        skills = ", ".join(cm.get("core_skills", []))
        q_list = cm.get("investigative_questions", [])
        q_str = "<br/>&bull; ".join(q_list[:2]) if q_list else "Explore domain through projects."

        if is_bn:
            lvl_b = "অন্বেষণমূলক (Exploratory)"
            career_rows_html += f"""
            <tr>
                <td><strong>{c_title}</strong><br/><span style="font-size: 7.2pt; color: #64748b;">{c_desc}</span></td>
                <td><strong>{lvl_b}</strong></td>
                <td>{subj}</td>
                <td><strong>দক্ষতা:</strong> {skills}<br/>&bull; {q_str}</td>
            </tr>
            """
        else:
            career_rows_html += f"""
            <tr>
                <td><strong>{c_title}</strong><br/><span style="font-size: 7.2pt; color: #64748b;">{c_desc}</span></td>
                <td><strong>{lvl}</strong></td>
                <td>{subj}</td>
                <td><strong>Skills:</strong> {skills}<br/>&bull; {q_str}</td>
            </tr>
            """

    html += f"""
    <div class="page" id="page-15">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch11_tag']}</div>
            <h1 class="page-title">{t['ch11_title']}</h1>
            <p class="body-lead">{t['ch11_intro']}</p>

            <table class="data-table" style="font-size: 8pt;">
                <thead>
                    <tr>
                        <th style="width: 28%;">{'পেশাগত পরিবার ও বিবরণ' if is_bn else 'Career Family & Description'}</th>
                        <th style="width: 14%;">{'ম্যাচের মাত্রা' if is_bn else 'Match Level'}</th>
                        <th style="width: 26%;">{'প্রয়োজনীয় ভিত্তি বিষয়' if is_bn else 'Recommended Foundation Subjects'}</th>
                        <th style="width: 32%;">{'প্রয়োজনীয় দক্ষতা ও অনুসন্ধান প্রশ্ন' if is_bn else 'Core Competencies & Questions'}</th>
                    </tr>
                </thead>
                <tbody>
                    {career_rows_html}
                </tbody>
            </table>

            <div class="callout-box" style="font-size: 8pt; color: #64748b; margin-top: 1mm;">
                <strong>{'ক্যারিয়ার পরামর্শ:' if is_bn else 'Career Exploration Advice:'}</strong> {'শৈশবে বা কৈশোরে নির্দিষ্ট পেশাগত গণ্ডিতে আবদ্ধ না হয়ে বহুমুখী মৌলিক দক্ষতা (গাণিতিক চিন্তা, স্পষ্ট যোগাযোগ ও বৈজ্ঞানিক অনুসন্ধান) অর্জনে জোর দিন।' if is_bn else 'Do not rush early vocational specialization. Prioritize mastering rigorous foundational competencies.'}
            </div>
        </div>
        {make_running_footer(15)}
    </div>
    """

    # =========================================================================
    # PAGE 16: CHAPTER 12: PERSONALIZED DEVELOPMENT PLAN
    # =========================================================================
    html += f"""
    <div class="page" id="page-16">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch12_tag']}</div>
            <h1 class="page-title">{t['ch12_title']}</h1>
            <p class="body-lead">{t['ch12_intro']}</p>

            <!-- Milestone Roadmap SVG -->
            <div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 6px; padding: 2.5mm; margin-bottom: 3.5mm;">
                <svg viewBox="0 0 500 80" style="width: 100%; height: 26mm;">
                    <!-- Phase 1 -->
                    <polygon points="10,15 155,15 170,40 155,65 10,65" fill="#1e3a8a"/>
                    <text x="80" y="34" font-family="'Noto Sans Bengali', sans-serif" font-size="10" font-weight="bold" fill="#ffffff" text-anchor="middle">{'১ম পর্যায়: ভিত্তিপ্রস্তর' if is_bn else 'Phase 1: Foundation'}</text>
                    <text x="80" y="52" font-family="'Noto Sans Bengali', sans-serif" font-size="8.5" fill="#93c5fd" text-anchor="middle">{'১ থেকে ৩০ দিন' if is_bn else 'Days 1 to 30'}</text>

                    <!-- Phase 2 -->
                    <polygon points="175,15 320,15 335,40 320,65 175,65 190,40" fill="#0d9488"/>
                    <text x="250" y="34" font-family="'Noto Sans Bengali', sans-serif" font-size="10" font-weight="bold" fill="#ffffff" text-anchor="middle">{'২য় পর্যায়: আত্মস্থকরণ' if is_bn else 'Phase 2: Mastery'}</text>
                    <text x="250" y="52" font-family="'Noto Sans Bengali', sans-serif" font-size="8.5" fill="#99f6e4" text-anchor="middle">{'৩১ থেকে ৯০ দিন' if is_bn else 'Days 31 to 90'}</text>

                    <!-- Phase 3 -->
                    <polygon points="340,15 485,15 485,65 340,65 355,40" fill="#0284c7"/>
                    <text x="415" y="34" font-family="'Noto Sans Bengali', sans-serif" font-size="10" font-weight="bold" fill="#ffffff" text-anchor="middle">{'৩য় পর্যায়: স্বায়ত্তশাসন' if is_bn else 'Phase 3: Autonomy'}</text>
                    <text x="415" y="52" font-family="'Noto Sans Bengali', sans-serif" font-size="8.5" fill="#bae6fd" text-anchor="middle">{'৯১ থেকে ১৮০ দিন' if is_bn else 'Days 91 to 180'}</text>
                </svg>
            </div>

            <table class="data-table" style="font-size: 8.2pt;">
                <thead>
                    <tr>
                        <th style="width: 22%;">{'পর্যায় / সময়সীমা' if is_bn else 'Phase / Horizon'}</th>
                        <th style="width: 24%;">{'উন্নয়নের মূল লক্ষ্য' if is_bn else 'Developmental Focus'}</th>
                        <th style="width: 40%;">{'সুনির্দিষ্ট পদক্ষেপ ও অধ্যয়নের সুঅভ্যাস' if is_bn else 'Target Actions & Micro-Habits'}</th>
                        <th style="width: 14%;">{'পর্যালোচনা' if is_bn else 'Review'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'১ম পর্যায়: ভিত্তিপ্রস্তর' if is_bn else 'Phase 1: Foundation'}<br/><span style="font-size: 7.2pt; color: #64748b;">({'১ থেকে ৩০ দিন' if is_bn else 'Days 1 to 30'})</span></strong></td>
                        <td>{'পড়ার টেবিল সুশৃঙ্খল করা ও বিভ্রান্তি নিয়ন্ত্রণ' if is_bn else 'Study hygiene & distraction management'}</td>
                        <td>
                            {'১. ফোন দূরে রেখে ৪৫ মিনিটের পোমোডোরো স্টাডি ব্লক চালু করা।<br/>২. শান্ত ও পর্যাপ্ত আলোর পড়ার পরিবেশ নিশ্চিত করা।<br/>৩. প্রতিদিনের ডায়েরিতে কাজের তালিকা টিক দেওয়া।' if is_bn else '1. Establish 45-min Pomodoro blocks without phones.<br/>2. Create dedicated study desk.<br/>3. Maintain daily evening planner.'}
                        </td>
                        <td>{'৩০ দিনের মূল্যায়ন' if is_bn else 'Day 30 Check-in'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'২য় পর্যায়: আত্মস্থকরণ' if is_bn else 'Phase 2: Mastery'}<br/><span style="font-size: 7.2pt; color: #64748b;">({'৩১ থেকে ৯০ দিন' if is_bn else 'Days 31 to 90'})</span></strong></td>
                        <td>{'নিয়মিত অ্যাক্টিভ রিকল ও কঠিন বিষয়ে সহায়তা' if is_bn else 'Active recall & subject scaffolding'}</td>
                        <td>
                            {'১. কঠিন অধ্যায়গুলো প্রতি সপ্তাহে নিজে নিজে পরীক্ষা দেওয়া।<br/>২. সহপাঠীর সাথে আলোচনার মাধ্যমে পরস্পরকে বুঝিয়ে পড়া।<br/>৩. সাপ্তাহিক সময় মেপে অনুশীলনী সমাধান করা।' if is_bn else '1. Weekly active recall quizzing on hard subjects.<br/>2. Two-person peer study group.<br/>3. Timed practice problem sets.'}
                        </td>
                        <td>{'৯০ দিনের মূল্যায়ন' if is_bn else 'Day 90 Review'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'৩য় পর্যায়: স্বায়ত্তশাসন' if is_bn else 'Phase 3: Autonomy'}<br/><span style="font-size: 7.2pt; color: #64748b;">({'৯১ থেকে ১৮০ দিন' if is_bn else 'Days 91 to 180'})</span></strong></td>
                        <td>{'স্বাধীন প্রজেক্ট ও পেশাগত অনুসন্ধান' if is_bn else 'Independent projects & career inquiry'}</td>
                        <td>
                            {'১. প্রিয় আগ্রহের বিষয়ে একটি স্বাধীন অনুসন্ধানমূলক প্রজেক্ট করা।<br/>২. কোনো পেশাদার বিশেষজ্ঞের সাথে ক্যারিয়ার আলোচনা করা।<br/>৩. শিক্ষকের সাথে ৬ মাসের অগ্রগতি পর্যালোচনা করা।' if is_bn else '1. Independent exploratory capstone project.<br/>2. Informational interview with industry expert.<br/>3. Longitudinal review with counsellor.'}
                        </td>
                        <td>{'১৮০ দিনের মূল্যায়ন' if is_bn else 'Day 180 Evaluation'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(16)}
    </div>
    """

    # =========================================================================
    # PAGE 17: CHAPTER 13: EDUCATOR GUIDANCE & GUARDIAN SUPPORT
    # =========================================================================
    html += f"""
    <div class="page" id="page-17">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch13_tag']}</div>
            <h1 class="page-title">{t['ch13_title']}</h1>
            <p class="body-lead">{t['ch13_intro']}</p>

            <h2 class="section-title">{'শ্রেণিকক্ষে শিক্ষকদের জন্য সহায়ক কৌশল' if is_bn else 'Practical Scaffolding for Classroom Educators'}</h2>
            <table class="data-table" style="font-size: 8pt; margin-bottom: 3.5mm;">
                <thead>
                    <tr>
                        <th style="width: 28%;">{'শিক্ষাদানের ক্ষেত্র' if is_bn else 'Pedagogical Area'}</th>
                        <th style="width: 72%;">{'শ্রেণিকক্ষের কৌশল ও পদ্ধতি' if is_bn else 'Classroom Strategy & Technique'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'পদ্ধতিগত গতি' if is_bn else 'Instructional Pacing'}</strong></td>
                        <td>{'তাত্ত্বিক আলোচনার পর কিছুক্ষণ ভাবার সময় দিন; ফর্মুলায় যাওয়ার আগে চাক্ষুষ ডায়াগ্রামের মাধ্যমে ধারণা স্পষ্ট করুন।' if is_bn else 'Allow brief conceptual pauses after dense proofs. Provide visual anchor diagrams before formulas.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'গঠনমূলক প্রতিক্রিয়া' if is_bn else 'Formative Feedback'}</strong></td>
                        <td>{'কেবল ফলের ওপর নয়, বরং সমাধানের প্রক্রিয়া, অধ্যবসায় এবং যুক্তির ওপর ভিত্তি করে প্রশংসা করুন।' if is_bn else 'Offer process-oriented praise focusing on analytical rigor, persistence, and method selection.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'দলগত সমন্বয়' if is_bn else 'Collaborative Pods'}</strong></td>
                        <td>{'শিক্ষার্থীকে এমন সহপাঠীর সাথে যুক্ত করুন যারা যুক্তির সাথে সৃজনশীল ভাবপ্রকাশের সমন্বয় ঘটাতে পারে।' if is_bn else 'Pair candidate with peer partners who offer complementary communication styles.'}</td>
                    </tr>
                </tbody>
            </table>

            <h2 class="section-title">{'গৃহপরিবেশে অভিভাবকদের জন্য সহায়ক নির্দেশিকা' if is_bn else 'Supportive Practices for Parents & Guardians'}</h2>
            <table class="data-table" style="font-size: 8pt;">
                <thead>
                    <tr>
                        <th style="width: 28%;">{'সহায়তার ক্ষেত্র' if is_bn else 'Home Support Area'}</th>
                        <th style="width: 72%;">{'বাস্তবসম্মত পারিবারিক চর্চা' if is_bn else 'Constructive Home Routine Guideline'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'ডিজিটাল স্বাস্থ্যবিধি' if is_bn else 'Cognitive Hygiene'}</strong></td>
                        <td>{'রাতে ঘুমানোর ঘরের বাইরে ফোন চার্জ দেওয়ার নিয়ম চালু রাখুন; পরীক্ষার মৌসুমে অন্তত ৮ ঘণ্টা নিশ্চিন্ত ঘুম নিশ্চিত করুন।' if is_bn else 'Establish a phone-free charging station outside bedroom. Maintain regular sleep rhythms (8+ hours).'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'কৌতূহলে উৎসাহ দান' if is_bn else 'Curiosity Encouragement'}</strong></td>
                        <td>{'কেবল পরীক্ষার নম্বরের বাইরে শিক্ষার্থী আজ কী নতুন বা রোমাঞ্চকর শিখেছে সে বিষয়ে খোলামেলা আলাপ করুন।' if is_bn else 'Ask open-ended questions about what student found intriguing or challenging today.'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'পড়ার উপযোগী পরিবেশ' if is_bn else 'Study Space Architecture'}</strong></td>
                        <td>{'পড়ার টেবিলে স্বাভাবিক আলো ও বসার আরামদায়ক চেয়ার রাখুন; টেলিভিশন ও পারিবারিক কোলাহল থেকে দূরে রাখুন।' if is_bn else 'Ensure study desk has consistent natural lighting, ergonomic seating, and separation from noise.'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(17)}
    </div>
    """

    # =========================================================================
    # PAGE 18: CHAPTER 14: COUNSELLOR NOTES & LONGITUDINAL TRACKING
    # =========================================================================
    c_obs_text = assessment.counsellor_observations or (
        "শিক্ষার্থী মূল্যায়নের সময় অত্যন্ত আন্তরিক ও মনোযোগী ছিল। বিশ্লেষণাত্মক কৌতূহল ও সমস্যা সমাধানের আগ্রহ লক্ষণীয়। সুশৃঙ্খল পড়ার অভ্যাস ও মনোযোগ নিয়ন্ত্রণের পরামর্শ দেওয়া হয়েছে।"
        if is_bn else
        "Candidate engaged actively throughout the assessment session. Exhibited strong analytical curiosity and methodical focus. Stated clear preference for structured study intervals."
    )
    c_rec_text = assessment.recommendations or (
        "১. ৪৫ মিনিটের পোমোডোরো স্টাডি ইন্টারভাল মেনে চলুন।<br/>২. কঠিন বিষয়গুলোর জন্য নিয়মিত সাপ্তাহিক অ্যাক্টিভ রিকল মক টেস্ট দিন।<br/>৩. যৌক্তিক ও প্রযুক্তিগত সমস্যা সমাধানের প্রজেক্টে যুক্ত হন।<br/>৪. পরবর্তী পর্যালোচনা অধিবেশন: " + followup_str
        if is_bn else
        "1. Adopt structured 45-minute study intervals.<br/>2. Weekly active recall practice sets.<br/>3. Engage in multidisciplinary analytical projects.<br/>4. Scheduled review: " + followup_str
    )

    html += f"""
    <div class="page" id="page-18">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch14_tag']}</div>
            <h1 class="page-title">{t['ch14_title']}</h1>
            <p class="body-lead">{t['ch14_intro']}</p>

            <table class="data-table" style="margin-bottom: 3.5mm;">
                <thead>
                    <tr>
                        <th style="width: 32%;">{'পরামর্শ ও পর্যবেক্ষণের বিষয়' if is_bn else 'Counsellor Assessment Area'}</th>
                        <th style="width: 68%;">{'নথিভুক্ত অধিবেশন মন্তব্য ও সুপারিশ' if is_bn else 'Documented Session Notes & Recommendations'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'মূল্যায়নকারীর পর্যবেক্ষণ:' if is_bn else 'Assessor Qualitative Observations:'}</strong></td>
                        <td>{c_obs_text}</td>
                    </tr>
                    <tr>
                        <td><strong>{'নির্ধারিত সুপারিশসমূহ:' if is_bn else 'Formulated Recommendations:'}</strong></td>
                        <td>{c_rec_text}</td>
                    </tr>
                    <tr>
                        <td><strong>{'পরবর্তী পর্যালোচনার তারিখ:' if is_bn else 'Scheduled Follow-up Checkpoint:'}</strong></td>
                        <td><strong>{followup_str}</strong> ({"কেন্দ্র:" if is_bn else "Centre:"} {centre_name})</td>
                    </tr>
                </tbody>
            </table>

            <h2 class="section-title">{'দীর্ঘমেয়াদি অগ্রগতি পর্যালোচনার রুব্রিক' if is_bn else 'Longitudinal Progress Review Rubric'}</h2>
            <table class="data-table" style="font-size: 7.8pt;">
                <thead>
                    <tr>
                        <th style="width: 24%;">{'পর্যালোচনা সূচক' if is_bn else 'Review Dimension'}</th>
                        <th style="width: 19%;">{'সূচনা (Baseline)' if is_bn else 'Baseline (Intake)'}</th>
                        <th style="width: 19%;">{'৩০ দিনের লক্ষ্য' if is_bn else '30-Day Checkpoint'}</th>
                        <th style="width: 19%;">{'৯০ দিনের মূল্যায়ন' if is_bn else '90-Day Evaluation'}</th>
                        <th style="width: 19%;">{'১৮০ দিনের পূর্ণতা' if is_bn else '180-Day Review'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'পড়ার সময়ের ধারাবাহিকতা' if is_bn else 'Study Interval Consistency'}</strong></td>
                        <td>{'অনিয়মিত' if is_bn else 'Emerging'}</td>
                        <td>{'সময় বেঁধে পড়া' if is_bn else 'Structured blocks'}</td>
                        <td>{'নিয়মিত পোমোডোরো' if is_bn else 'Consistent Pomodoro'}</td>
                        <td>{'স্বাভাবিক দৈনন্দিন অভ্যাস' if is_bn else 'Autonomous mastery'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'মনোযোগ ও বিভ্রান্তি নিয়ন্ত্রণ' if is_bn else 'Distraction Management'}</strong></td>
                        <td>{'মাঝে মাঝে অন্যমনস্ক' if is_bn else 'Occasional switching'}</td>
                        <td>{'ফোনহীন পড়ার টেবিল' if is_bn else 'Phone-free desk'}</td>
                        <td>{'দৃঢ় ডিজিটাল স্বাস্থ্যবিধি' if is_bn else 'Digital hygiene solid'}</td>
                        <td>{'সম্পূর্ণ একাগ্র পড়ার অঞ্চল' if is_bn else 'Zero distraction zone'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অ্যাক্টিভ রিকলের চর্চা' if is_bn else 'Active Recall Frequency'}</strong></td>
                        <td>{'কেবল পরীক্ষার আগে' if is_bn else 'Pre-exam only'}</td>
                        <td>{'পাক্ষিক ফ্ল্যাশকার্ড' if is_bn else 'Bi-weekly flashcards'}</td>
                        <td>{'সাপ্তাহিক মক টেস্ট' if is_bn else 'Weekly practice sets'}</td>
                        <td>{'নিয়মিত ব্যবধানে স্মৃতি ঝালাই' if is_bn else 'Spaced repetition habit'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'কঠিন বিষয়ে আত্মবিশ্বাস' if is_bn else 'Confidence in Subjects'}</strong></td>
                        <td>{'দ্বিধাগ্রস্ত' if is_bn else 'Moderate hesitation'}</td>
                        <td>{'নির্দিষ্ট প্রশ্ন উত্থাপন' if is_bn else 'Targeted questions'}</td>
                        <td>{'উন্নত সমস্যা সমাধান' if is_bn else 'Improved problem solve'}</td>
                        <td>{'উচ্চ আত্মবিশ্বাস ও স্বাচ্ছন্দ্য' if is_bn else 'High self-efficacy'}</td>
                    </tr>
                </tbody>
            </table>
        </div>
        {make_running_footer(18)}
    </div>
    """

    # =========================================================================
    # PAGE 19: CHAPTER 15: SCIENTIFIC LIMITATIONS, PROVENANCE & PRIVACY
    # =========================================================================
    html += f"""
    <div class="page" id="page-19">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch15_tag']}</div>
            <h1 class="page-title">{t['ch15_title']}</h1>
            <p class="body-lead">{t['ch15_intro']}</p>

            <div class="callout-box callout-alert" style="margin-bottom: 3.5mm;">
                <strong style="font-size: 9.5pt;">{t['dmit_reject_title']}</strong><br/>
                <span style="font-size: 8.8pt;">{t['dmit_reject_body']}</span>
            </div>

            <h2 class="section-title">{'বহুস্তরীয় মূল্যায়ন প্রমাণ রেজিস্টার' if is_bn else 'Multi-Tier Assessment Evidence Register'}</h2>
            <table class="data-table" style="font-size: 7.8pt; margin-bottom: 3.5mm;">
                <thead>
                    <tr>
                        <th style="width: 24%;">{'প্রতিবেদন বিভাগ' if is_bn else 'Report Section'}</th>
                        <th style="width: 24%;">{'তথ্যের প্রাথমিক উৎস' if is_bn else 'Primary Evidence Source'}</th>
                        <th style="width: 26%;">{'বৈজ্ঞানিক ভিত্তি ও মান' if is_bn else 'Scientific Basis & Validation'}</th>
                        <th style="width: 26%;">{'শিক্ষাতাত্ত্বিক ব্যবহার' if is_bn else 'Pedagogical Intended Use'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'অধ্যায় ৩ ও ৪ (বায়োমেট্রিক)' if is_bn else 'Chapters 3 & 4 (Biometrics)'}</strong></td>
                        <td>{'অপটিক্যাল স্ক্যানার ক্রপ' if is_bn else 'Optical scanner crops'}</td>
                        <td>{'ডার্মাটোগ্লিফিক রূপতত্ত্ব (1943)' if is_bn else 'Dermatoglyphic anatomy (1943)'}</td>
                        <td>{'শারীরিক সনাক্তকরণ ও রূপরেখা' if is_bn else 'Physical identification only'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অধ্যায় ৫ ও ৬ (ব্যক্তিত্ব)' if is_bn else 'Chapters 5 & 6 (Personality)'}</strong></td>
                        <td>{'স্ব-প্রতিবেদিত প্রশ্নপত্র' if is_bn else 'Self-reported questionnaire'}</td>
                        <td>{'DISC আচরণিক প্রতিফলন মডেল' if is_bn else 'DISC behavioral framework'}</td>
                        <td>{'যোগাযোগ ও দলগত সচেতনতা' if is_bn else 'Self-awareness & study reflection'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অধ্যায় ৭ (শিখন পছন্দ)' if is_bn else 'Chapter 7 (Learning Prefs)'}</strong></td>
                        <td>{'শিক্ষার্থীর রেটিং উত্তর' if is_bn else 'Student rating responses'}</td>
                        <td>{'বহু-ইন্দ্রিয়ভিত্তিক শিখন কৌশল' if is_bn else 'Multimodal study strategies'}</td>
                        <td>{'অধ্যয়ন অভ্যাস সংস্কার ও শিখন' if is_bn else 'Study habit optimization'}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অধ্যায় ৮ (বহুবিধ বুদ্ধিমত্তা)' if is_bn else 'Chapter 8 (Multiple Int.)'}</strong></td>
                        <td>{'আগ্রহের সমীক্ষা' if is_bn else 'Activity-interest survey'}</td>
                        <td>{'গার্ডনার প্রজেক্ট জিরো ফ্রেমওয়ার্ক' if is_bn else 'Gardner Project Zero model'}</td>
                        <td>{'সম্ভাব্য পাঠ্যক্রমের দিগন্ত প্রসার' if is_bn else 'Curricular curiosity expansion'}</td>
                    </tr>
                </tbody>
            </table>

            <h2 class="section-title">{t['privacy_heading']}</h2>
            <div class="callout-box" style="font-size: 8pt; color: #475569;">
                {t['privacy_body']}
            </div>
        </div>
        {make_running_footer(19)}
    </div>
    """

    # =========================================================================
    # PAGE 20: CHAPTER 16: CONSULTATION RECORD & ACTION COMMITMENTS
    # =========================================================================
    html += f"""
    <div class="page" id="page-20">
        {make_running_header()}
        <div class="page-content">
            <div class="chap-tag">{t['ch16_tag']}</div>
            <h1 class="page-title">{t['ch16_title']}</h1>
            <p class="body-lead">{t['ch16_intro']}</p>

            <table class="data-table" style="margin-bottom: 3mm;">
                <thead>
                    <tr>
                        <th style="width: 32%;">{'অধিবেশনের বিবরণ' if is_bn else 'Consultation Session Parameter'}</th>
                        <th style="width: 68%;">{'কার্যকরী সিদ্ধান্ত ও যৌথ অঙ্গীকার' if is_bn else 'Session Record & Agreed Commitments'}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>{'শিক্ষার্থীর নাম ও রেফারেন্স:' if is_bn else 'Candidate Name & Ref:'}</strong></td>
                        <td>{student_name} ({assessment.reference})</td>
                    </tr>
                    <tr>
                        <td><strong>{'পর্যালোচনাকারী কাউন্সেলর:' if is_bn else 'Reviewing Counsellor:'}</strong></td>
                        <td>{assessor_name}</td>
                    </tr>
                    <tr>
                        <td><strong>{'অধিবেশনের মূল সিদ্ধান্তসমূহ:' if is_bn else 'Key Session Takeaways:'}</strong></td>
                        <td style="color: #94a3b8; font-size: 7.5pt;">
                            __________________________________________________________________________________<br/><br/>
                            __________________________________________________________________________________
                        </td>
                    </tr>
                    <tr>
                        <td><strong>{'শিক্ষার্থীর অঙ্গীকার (৩০ দিন):' if is_bn else 'Student Action Commitments:'}</strong></td>
                        <td style="color: #94a3b8; font-size: 7.5pt;">
                            ১. _______________________________________________________________________________<br/><br/>
                            ২. _______________________________________________________________________________
                        </td>
                    </tr>
                    <tr>
                        <td><strong>{'অভিভাবকের সহায়তামূলক ভূমিকা:' if is_bn else 'Guardian Support Commitments:'}</strong></td>
                        <td style="color: #94a3b8; font-size: 7.5pt;">
                            ১. _______________________________________________________________________________<br/><br/>
                            ২. _______________________________________________________________________________
                        </td>
                    </tr>
                    <tr>
                        <td><strong>{'পরবর্তী ফলো-আপ অধিবেশন:' if is_bn else 'Follow-up Review Checkpoint:'}</strong></td>
                        <td><strong>{followup_str}</strong> &bull; {centre_name}</td>
                    </tr>
                </tbody>
            </table>

            <h2 class="section-title">{'অধিবেশনের স্বীকৃতি ও আনুষ্ঠানিক স্বাক্ষর' if is_bn else 'Consultation Acknowledgement & Sign-off'}</h2>
            <div style="display: flex; gap: 3mm; margin-top: 1mm; margin-bottom: 3mm;">
                <div style="flex: 1; border: 1px solid #cbd5e1; border-radius: 4px; padding: 3mm; background: #f8fafc; font-size: 8pt;">
                    <strong>{t['candidate_signature']}</strong><br/><br/><br/><br/>
                    __________________________________
                </div>
                <div style="flex: 1; border: 1px solid #cbd5e1; border-radius: 4px; padding: 3mm; background: #f8fafc; font-size: 8pt;">
                    <strong>{t['guardian_signature']}</strong><br/><br/><br/><br/>
                    __________________________________
                </div>
                <div style="flex: 1; border: 1px solid #cbd5e1; border-radius: 4px; padding: 3mm; background: #f8fafc; font-size: 8pt;">
                    <strong>{t['counsellor_signature']}</strong><br/><br/><br/><br/>
                    __________________________________
                </div>
            </div>

            <div style="font-size: 7.2pt; color: #64748b; font-style: italic; text-align: center;">
                {'পুনরায় কাউন্সেলিং বুকিং বা যেকোনো তথ্যের জন্য যোগাযোগ করুন: ' if is_bn else 'To reschedule a session or inquire regarding personalized planning, contact '}
                <strong>{t['brand_phone']}</strong> | <strong>{t['brand_email']}</strong> | <strong>{t['brand_website']}</strong>
            </div>
        </div>
        {make_running_footer(20)}
    </div>
    </body>
    </html>
    """

    cog_assessed = bool(extra_data and isinstance(extra_data, dict) and extra_data.get("cognitive_scores"))
    cog_status_block = (
        {"status": "ASSESSED", "data_source": "Standardized Clinical Cognitive Instrument"}
        if cog_assessed
        else {"status": "NOT_ASSESSED", "reason": "No clinical instrument administered", "data_source": "Clinical Instrument Required (Not Administered)"}
    )

    pending_sections = []
    if fp_review_summary["overall_status"] != "REVIEWED_CLASSIFIED":
        pending_sections.append("fingerprint_review")
    if archetype_data.get("status") != "COMPLETED":
        pending_sections.append("archetype")
    if pref_data.get("status") != "COMPLETED":
        pending_sections.append("learning_preferences")
    if mi_data.get("status") != "COMPLETED":
        pending_sections.append("multiple_intelligences")
    if swot_data.get("status") != "COMPLETED":
        pending_sections.append("swot")
    if not cog_assessed:
        pending_sections.append("cognitive_domains")

    evidence_sources = {
        "biometrics": fp_review_summary["data_source"],
        "archetype": archetype_data.get("data_source", "Student Self-Report (Questionnaire: Personality Reflection)"),
        "learning_preferences": pref_data.get("data_source", "Student Self-Report (Questionnaire: Learning Preferences)"),
        "multiple_intelligences": mi_data.get("data_source", "Student Self-Report (Questionnaire: Multiple Intelligences Survey)"),
        "swot": swot_data.get("data_source", "Multi-Source Questionnaire & Intake Synthesis"),
        "career_exploration": "Student Self-Report (Personal Interests & Career Exploration)",
        "cognitive_domains": cog_status_block["data_source"],
    }

    summary_data = {
        "assessment_reference": assessment.reference,
        "student_name": student_name,
        "report_version": report_version,
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "scoring_version": q_eval["scoring_version"],
        "questionnaire_status": q_completion_status,
        "questionnaire_results": q_eval,
        "fingerprint_review_status": fp_review_summary,
        "verified_pattern_distribution": fp_review_summary["verified_pattern_distribution"],
        "evidence_sources": evidence_sources,
        "pending_sections": pending_sections,
        "language": lang,
        "generated_at": timezone.now().isoformat(),
        "sections": {
            "biometric_gallery": {
                "status": "COMPLETED" if len(crops) > 0 else "NOT_CAPTURED",
                "crop_count": len(crops),
                "review_status": fp_review_summary["overall_status"],
            },
            "fingerprint_review": fp_review_summary,
            "valid_pattern_count": valid_pattern_count,
            "pattern_distribution": pattern_counts,
            "verified_pattern_distribution": fp_review_summary["verified_pattern_distribution"],
            "questionnaire_status": q_completion_status,
            "archetype": archetype_data,
            "learning_preferences": pref_data,
            "multiple_intelligences": mi_data,
            "swot": swot_data,
            "career_exploration": career_matches,
            "cognitive_domains": cog_status_block,
            "scientific_limitations": {"dmit_claims_rejected": True},
        },
    }

    if return_summary:
        return html, summary_data
    return html


def render_html_to_pdf_with_chromium(html_content, output_pdf_path=None):
    """
    Invokes headless Chromium to render HTML to PDF with complete OpenType shaping,
    page size A4, zero header/footers, and returns the raw PDF bytes.
    """
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        raise PermissionError(
            "Refusing to run headless Chromium PDF renderer as root. Run as the least-privilege service user."
        )

    browser_bin = get_chromium_executable()

    with tempfile.TemporaryDirectory() as tmp_dir:
        input_html_path = os.path.join(tmp_dir, "report.html")
        tmp_pdf_path = os.path.join(tmp_dir, "report.pdf")
        chrome_profile_dir = os.path.join(tmp_dir, "chrome-profile")

        with open(input_html_path, "w", encoding="utf-8") as f:
            f.write(html_content)

        file_url = Path(input_html_path).resolve().as_uri()

        cmd = [
            browser_bin,
            "--headless=new",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--no-first-run",
            "--disable-crash-reporter",
            f"--user-data-dir={chrome_profile_dir}",
            "--allow-file-access-from-files",
            "--no-pdf-header-footer",
            f"--print-to-pdf={tmp_pdf_path}",
        ]
        # Preserve Chromium's browser sandbox by default on Linux.
        # Only opt out when explicitly configured for restricted namespaces.
        if os.environ.get("CHROME_NO_SANDBOX") == "1":
            cmd.append("--no-sandbox")
        cmd.append(file_url)

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if result.returncode != 0:
            raise RuntimeError(f"Chromium PDF generation failed: {result.stderr or result.stdout}")

        with open(tmp_pdf_path, "rb") as f:
            pdf_bytes = f.read()

    if output_pdf_path:
        with open(output_pdf_path, "wb") as f:
            f.write(pdf_bytes)

    return pdf_bytes


def generate_bilingual_pdf_report(assessment, report_version=1, extra_data=None, language="bn"):
    """
    High-level entry point for bilingual report generation using the Chromium HTML engine.
    Ensures correct 20-page structure, sets outline bookmarks via PyMuPDF, and attaches metadata.
    """
    lang = language if language in ("en", "bn") else "bn"
    html_content, summary_data = generate_bilingual_html_report(
        assessment=assessment,
        report_version=report_version,
        extra_data=extra_data,
        language=lang,
        return_summary=True,
    )

    raw_pdf = render_html_to_pdf_with_chromium(html_content)

    # Post-process with PyMuPDF: add outline bookmarks & metadata
    doc = pymupdf.open(stream=raw_pdf, filetype="pdf")
    bookmarks = BILINGUAL_BOOKMARKS.get(lang, BILINGUAL_BOOKMARKS["bn"])
    doc.set_toc(bookmarks)

    doc.set_metadata({
        "title": f"TeacherMitra Assessment Report - {assessment.reference} ({lang.upper()})",
        "author": BRAND_NAME,
        "subject": "Student Educational Assessment & Guidance Report",
        "creator": "TeacherMitra Bilingual Report Engine v12",
    })

    final_pdf_bytes = doc.tobytes(deflate=True)

    return final_pdf_bytes, summary_data
