"""
TeacherMitra V3 Complete Report — Context Builder & Security/Provenance Engine (P3-A)
=====================================================================================
Normalizes Assessment, FingerprintCrop, AssessmentQuestionnaire, and PersonalDevelopmentGoal
records into a single verified context dictionary without duplicating scoring logic or
exposing internal staff-only notes (`Assessment.counsellor_notes`).
"""

import html as html_lib
from datetime import date
from typing import Any, Dict, List, Optional, Sequence

from django.utils import timezone

from apps.assessments.services.branding import (
    BRAND_NAME,
    BRAND_SUBTITLE,
    BRAND_ADDRESS,
    BRAND_WEBSITE,
    BRAND_EMAIL,
    BRAND_PHONE,
)
from apps.assessments.services.html_report_generator import get_image_data_uri
from apps.assessments.services.questionnaire_scoring import (
    SCORING_RULES_VERSION,
    evaluate_questionnaire_results,
    summarize_fingerprint_review,
)
from apps.assessments.services.report_translations import (
    format_localized_age,
    format_localized_date,
    to_bengali_digits,
)
from apps.assessments.services.v3_complete_report.copy_en import (
    COPY_EN,
    FINGER_LABELS_EN,
    PATTERN_LABELS_EN,
    REVIEW_STATE_LABELS_EN,
    QUALITY_LABELS_EN,
)
from apps.assessments.services.v3_complete_report.copy_bn import (
    COPY_BN,
    FINGER_LABELS_BN,
    PATTERN_LABELS_BN,
    REVIEW_STATE_LABELS_BN,
    QUALITY_LABELS_BN,
)


V3_REPORT_SCHEMA_VERSION = "v3.0"
V3_COMPLETE_SCHEMA_VERSION = V3_REPORT_SCHEMA_VERSION  # backward-compatible alias
V3_COMPLETE_TEMPLATE_VERSION = "3.2"

WORK_PACKAGE_EDITION_MAP: Dict[str, str] = {
    "p3a": "v3.0-p3a-foundation",
    "p3_a": "v3.0-p3a-foundation",
    "p3b": "v3.1-p3b1-activity-domains",
    "p3_b": "v3.1-p3b1-activity-domains",
    "p3b1": "v3.1-p3b1-activity-domains",
    "p3_b1": "v3.1-p3b1-activity-domains",
    "complete_p3b": "v3.1-p3b1-activity-domains",
    "complete": "v3.2-complete",
    "v3": "v3.2-complete",
    "v3_complete": "v3.2-complete",
    "p3f": "v3.2-complete",
    "p3g": "v3.2-complete",
    "full": "v3.2-complete",
    "v3_34page": "v3.4-final-34page",
    "v3_final": "v3.4-final-34page",
    "final_34": "v3.4-final-34page",
    "v3_illustrated": "v3.4-final-34page",
}


def resolve_work_package_edition(work_package: Optional[str]) -> str:
    wp_norm = str(work_package or "p3a").strip().lower()
    return WORK_PACKAGE_EDITION_MAP.get(wp_norm, f"v3.0-{wp_norm}")


def format_user_text(
    raw_text: str,
    is_bn: bool = False,
    approved_map: Optional[Dict[str, Any]] = None,
    lookup_keys: Sequence[str] = (),
    field_name: Optional[str] = None,
) -> str:
    """
    Safely formats user-authored free text with strict localization & preservation rules:
    1. If `is_bn` is True and an approved translation exists in `approved_map` under any key
       in `lookup_keys`, renders the approved Bengali translation.
    2. Otherwise, preserves the original user-authored text verbatim (never silently
       machine-translating or replacing user input).
    3. If `is_bn` is True and the preserved text is ASCII English, appends an explicit
       `[মূল ইংরেজি নোট]` tag so readers know it is an untranslated original note.
    """
    text_str = str(raw_text or "").strip()
    if not text_str:
        return ""

    if is_bn and isinstance(approved_map, dict):
        for k in lookup_keys:
            if not k:
                continue
            entry = approved_map.get(str(k))
            if isinstance(entry, dict) and field_name and entry.get(field_name):
                return html_lib.escape(str(entry[field_name]).strip())
            if isinstance(entry, str) and entry.strip():
                return html_lib.escape(entry.strip())

    escaped = html_lib.escape(text_str)
    if is_bn:
        has_ascii_alpha = any("A" <= ch <= "Z" or "a" <= ch <= "z" for ch in text_str)
        has_bn_char = any("\u0980" <= ch <= "\u09FF" for ch in text_str)
        if has_ascii_alpha and not has_bn_char:
            return f"{escaped} <span class='orig-lang-tag'>[মূল ইংরেজি নোট]</span>"
    return escaped


def build_v3_report_context(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
) -> Dict[str, Any]:
    """
    Constructs the normalized, consent-verified context dictionary for the V3 Complete Report.
    Enforces:
    - Biometric consent gate (`assessment.consent_status == "GRANTED"`).
    - Strict exclusion of internal staff-only `assessment.counsellor_notes`.
    - Private base64 data URI embedding for student photo and fingerprint crops (zero public URLs).
    - Adaptive Report Mode (`COMPLETE_REPORT` vs `INCOMPLETE_REPORT`).
    """
    if getattr(assessment, "consent_status", None) != "GRANTED":
        raise PermissionError(
            "Biometric consent must be GRANTED before generating a V3 assessment report."
        )

    lang = language if language in ("en", "bn") else "en"
    is_bn = lang == "bn"
    c = COPY_BN if is_bn else COPY_EN
    extra_data = extra_data if isinstance(extra_data, dict) else {}
    is_synthetic = bool(extra_data.get("is_synthetic_fixture", False))
    work_package = str(extra_data.get("work_package") or "p3a").strip().lower()
    wp_edition = resolve_work_package_edition(work_package)
    if work_package in ("p3a", "p3_a"):
        tpl_version = "3.0"
    elif work_package in ("p3b", "p3_b", "p3b1", "p3_b1", "complete_p3b"):
        tpl_version = "3.1"
    elif work_package in ("v3_34page", "v3_final", "final_34", "v3_illustrated"):
        tpl_version = "3.4"
    else:
        tpl_version = V3_COMPLETE_TEMPLATE_VERSION

    def fmt_num(val: Any) -> str:
        s = str(val)
        return to_bengali_digits(s) if is_bn else s

    # 1. Evaluate 10-Finger Biometric State (Phase 1/2 Canonical Engine)
    crops = list(assessment.crops.all())
    fp_summary = summarize_fingerprint_review(crops)
    crop_map = {crop.finger: crop for crop in crops}

    # 2. Evaluate Questionnaire State (Phase 1/2 Canonical Engine)
    # NOTE: Internal `assessment.counsellor_notes` is NEVER passed or exposed.
    latest_q = assessment.questionnaires.first()
    q_eval = evaluate_questionnaire_results(
        latest_q,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )
    q_status = q_eval.get("completion_status", "UNASSESSED")
    archetype_data = q_eval.get("archetype", {})
    pref_data = q_eval.get("learning_preferences", {})
    mi_data = q_eval.get("multiple_intelligences", {})
    swot_data = q_eval.get("swot", {})
    career_matches = q_eval.get("career_matches", [])

    # 3. Determine Adaptive Report Mode & Separate Domain Readiness
    biometrics_ready = (
        fp_summary["awaiting_review_count"] == 0
        and fp_summary["classified_count"] > 0
    )
    questionnaire_complete = q_status == "COMPLETED"
    report_mode = (
        "COMPLETE_REPORT"
        if (biometrics_ready and questionnaire_complete)
        else "INCOMPLETE_REPORT"
    )
    if report_mode == "COMPLETE_REPORT":
        overall_readiness_code = "COMPLETE_REPORT"
        report_mode_label = c["mode_complete"]
    elif questionnaire_complete and not biometrics_ready:
        overall_readiness_code = "QUESTIONNAIRE_COMPLETE_BIOMETRICS_PENDING"
        report_mode_label = (
            "প্রশ্নপত্র সম্পন্ন • আঙুলের ছাপ পর্যালোচনা অপেক্ষমান (সকল প্রশ্নপত্র প্রোফাইল সক্রিয়)"
            if is_bn
            else "QUESTIONNAIRE COMPLETE • BIOMETRIC REVIEW PENDING (All Questionnaire Profiles Active)"
        )
    elif biometrics_ready and not questionnaire_complete:
        overall_readiness_code = "BIOMETRICS_VERIFIED_QUESTIONNAIRE_PENDING"
        report_mode_label = (
            "আঙুলের ছাপ যাচাইকৃত • প্রশ্নপত্র ইনটেক অপেক্ষমান (সংক্ষিপ্ত মোড)"
            if is_bn
            else "BIOMETRICS VERIFIED • QUESTIONNAIRE INTAKE PENDING (Summary Mode)"
        )
    else:
        overall_readiness_code = "INCOMPLETE_REPORT"
        report_mode_label = c["mode_incomplete"]

    is_full_v3 = work_package in (
        "complete", "v3", "v3_complete", "p3f", "p3g", "full",
        "v3_34page", "v3_final", "final_34", "v3_illustrated",
    )
    available_sections_summary = (
        (
            "পূর্ণাঙ্গ ৬-পর্ব (পর্ব ১–৬: পরিচিতি, ১০ আঙুলের গ্যালারি, শিখন ও আচরণ, ৮টি ক্ষেত্র, ক্যারিয়ার, SWOT, লক্ষ্য ও সম্মতি)"
            if is_full_v3
            else (
                "পর্ব ১ (পরিচিতি ও সারসংক্ষেপ), পর্ব ২ (১০ আঙুলের গ্যালারি) ও পর্ব ৪ (৮টি কার্যক্রমের আগ্রহ প্রোফাইল ও সহপাঠ্যক্রমিক অন্বেষণ)"
                if work_package not in ("p3a", "p3_a")
                else "পর্ব ১ (পরিচিতি ও সারসংক্ষেপ) ও পর্ব ২ (১০ আঙুলের বায়োমেট্রিক গ্যালারি)"
            )
        )
        if is_bn
        else (
            "All Six Parts (Parts I–VI: Foundation, 10-Finger Gallery, Study & Reflection, 8 Domains, Academic & Careers, SWOT/Goals & Governance)"
            if is_full_v3
            else (
                "Part I (Orientation & Snapshot), Part II (10-Finger Gallery) & Part IV (8 Activity-Interest Profiles & Extracurricular Guide)"
                if work_package not in ("p3a", "p3_a")
                else "Part I (Orientation & Snapshot) & Part II (10-Finger Biometric Gallery)"
            )
        )
    )

    # 4. Build Outstanding Intake Requirements Checklist
    outstanding_items: List[str] = []
    if fp_summary["not_captured_count"] > 0:
        outstanding_items.append(
            f"শারীরবৃত্তীয় ছাপ সংগ্রহ বাকি: {fmt_num(fp_summary['not_captured_count'])}টি আঙুলের ছাপ সংগৃহীত হয়নি।"
            if is_bn
            else f"Biometric capture incomplete: {fp_summary['not_captured_count']} digit(s) not yet captured."
        )
    if fp_summary["awaiting_review_count"] > 0:
        outstanding_items.append(
            f"মানব পর্যালোচনা অপেক্ষমান: {fmt_num(fp_summary['awaiting_review_count'])}টি আঙুলের ছাপ প্রশিক্ষিত মূল্যায়নকারীর যাচাইয়ের অপেক্ষায় রয়েছে।"
            if is_bn
            else f"Human biometric review pending: {fp_summary['awaiting_review_count']} captured digit(s) awaiting staff verification."
        )
    if fp_summary["rejected_quality_count"] > 0:
        outstanding_items.append(
            f"ছাপের মান বাতিল: {fmt_num(fp_summary['rejected_quality_count'])}টি আঙুলের ছাপ ঝাপসা/অস্পষ্ট হওয়ায় পুনরায় সংগ্রহ (Retake) প্রয়োজন।"
            if is_bn
            else f"Quality retake advised: {fp_summary['rejected_quality_count']} digit(s) flagged as degraded quality."
        )
    if q_status == "UNASSESSED":
        outstanding_items.append(
            "শিক্ষার্থীর স্ব-প্রতিবেদিত প্রশ্নপত্র জমা দেওয়া হয়নি (শিখন পছন্দ, চার-পাখি প্রতিফলন ও ৮টি কার্যক্রমের আগ্রহ অপেক্ষমান)।"
            if is_bn
            else "Student self-reflection questionnaire not yet submitted (learning preferences, behavioral reflection, and activity interests pending)."
        )
    elif q_status == "DRAFT":
        outstanding_items.append(
            "প্রশ্নপত্রটি বর্তমানে খসড়া (DRAFT) অবস্থায় রয়েছে; চূড়ান্ত প্রোফাইল প্রকাশের জন্য প্রশ্নপত্রটি সম্পন্ন (COMPLETED) হিসেবে জমা দিন।"
            if is_bn
            else "Questionnaire is currently saved as DRAFT; finalize submission to publish quantitative reflection profiles."
        )
    elif q_status == "PARTIAL":
        outstanding_items.append(
            "প্রশ্নপত্রটি আংশিক সম্পন্ন (PARTIAL); সকল ক্ষেত্রের তুলনামূলক প্রোফাইলের জন্য অনুত্তরিত প্রশ্নগুলো সম্পন্ন করুন।"
            if is_bn
            else "Questionnaire is PARTIALLY completed; answer remaining domain items for a complete profile."
        )

    # 5. Chronological Personal Development Goals
    tf_order = {"30_DAYS": 1, "90_DAYS": 2, "180_DAYS": 3}
    all_goals = sorted(
        list(assessment.development_goals.all()),
        key=lambda g: (
            tf_order.get(getattr(g, "timeframe", ""), 99),
            getattr(g, "target_date", date.max),
        ),
    )
    if not all_goals:
        outstanding_items.append(
            "৩০ / ৯০ / ১৮০ দিনের ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা এখনো নিবন্ধিত হয়নি।"
            if is_bn
            else "30 / 90 / 180-day personal development goals have not yet been registered."
        )

    # 6. Candidate & Guardian Identity Formatting
    student_name = html_lib.escape(assessment.student_name or "Student")
    student_ref = html_lib.escape(assessment.reference or "TM-A0000")
    centre_name = html_lib.escape(assessment.centre.name if assessment.centre else "TeacherMitra Centre")
    centre_city = html_lib.escape(
        f"{assessment.centre.city}, {assessment.centre.state}".strip(", ")
        if assessment.centre and (assessment.centre.city or assessment.centre.state)
        else ""
    )
    student_dob = format_localized_date(assessment.date_of_birth, lang)
    student_age = format_localized_age(assessment.age, lang)
    gender_map_bn = {
        "Male": "পুরুষ",
        "Female": "নারী",
        "Other": "অন্যান্য",
        "Prefer not to say": "উল্লেখ করতে অনিচ্ছুক",
    }
    raw_gender = assessment.get_gender_display()
    student_gender = gender_map_bn.get(raw_gender, raw_gender) if is_bn else raw_gender

    guardian_name = html_lib.escape(
        assessment.guardian_name or ("নথিভুক্ত নয়" if is_bn else "Not Recorded")
    )
    guardian_rel = html_lib.escape(
        assessment.guardian_relationship or ("অভিভাবক" if is_bn else "Guardian")
    )

    assessment_date = format_localized_date(assessment.assessment_date, lang)
    pdf_gen_date = format_localized_date(timezone.localdate(), lang)
    assessor_user = (
        assessment.assigned_counsellor
        or assessment.consent_recorded_by
        or assessment.created_by
    )
    assessor_name = html_lib.escape(
        (assessor_user.name or assessor_user.email)
        if assessor_user
        else "Certified TeacherMitra Assessor"
    )
    consent_badge = (
        "যাচাইকৃত সম্মতি (GRANTED)"
        if is_bn and assessment.consent_status == "GRANTED"
        else (
            "Verified Consent (GRANTED)"
            if assessment.consent_status == "GRANTED"
            else html_lib.escape(assessment.consent_status)
        )
    )
    consent_timestamp_str = (
        format_localized_date(assessment.consent_recorded_at.date(), lang)
        if getattr(assessment, "consent_recorded_at", None)
        else assessment_date
    )

    revision_label = (
        f"রেকর্ড সংশোধন {fmt_num(report_version)} • পিডিএফ তারিখ: {pdf_gen_date}"
        if is_bn
        else f"Record Revision {report_version} • PDF Generated: {pdf_gen_date}"
    )
    schema_template_label = (
        f"স্কিমা {V3_REPORT_SCHEMA_VERSION} • টেমপ্লেট v{fmt_num(tpl_version)} • সংস্করণ {wp_edition} • স্কোরিং সূত্র v{fmt_num(SCORING_RULES_VERSION)}"
        if is_bn
        else f"Schema {V3_REPORT_SCHEMA_VERSION} • Template v{tpl_version} • Edition {wp_edition} • Scoring Rules v{SCORING_RULES_VERSION}"
    )
    data_mode_label = (
        (
            "সিন্থেটিক ডিজাইন ফিক্সচার (নমুনা প্রিভিউ)"
            if is_synthetic
            else "প্রকৃত সংরক্ষিত মূল্যায়ন রেকর্ড"
        )
        if is_bn
        else (
            "SYNTHETIC DESIGN FIXTURE (LABELED PREVIEW)"
            if is_synthetic
            else "Verified Saved Assessment Record"
        )
    )

    # 7. Questionnaire Provenance Labels
    if latest_q is not None:
        resp_map_bn = {
            "STUDENT": "শিক্ষার্থীর আত্ম-প্রতিবেদন (Student Self-Report)",
            "PARENT": "অভিভাবকের প্রতিবেদন (Parent / Guardian)",
            "COUNSELLOR": "প্রত্যয়িত কাউন্সেলর (Certified Counsellor)",
            "COMBINED": "সমন্বিত ইনটেক (Collaborative Intake)",
        }
        q_respondent_label = (
            resp_map_bn.get(latest_q.respondent_type, latest_q.get_respondent_type_display())
            if is_bn
            else latest_q.get_respondent_type_display()
        )
        q_instrument_label = (
            f"টিচারমিত্র কাঠামোবদ্ধ প্রশ্নপত্র ইনভেন্টরি (সংস্করণ {fmt_num(latest_q.version)})"
            if is_bn
            else f"TeacherMitra Structured Self-Reflection Inventory (v{latest_q.version})"
        )
    else:
        q_respondent_label = (
            "উত্তরদাতা নথিভুক্ত নয় (প্রশ্নপত্র জমা হয়নি)"
            if is_bn
            else "No Respondent Recorded (Not Submitted)"
        )
        q_instrument_label = (
            "টিচারমিত্র প্রশ্নপত্র ইনভেন্টরি (অপেক্ষমান)"
            if is_bn
            else "TeacherMitra Self-Reflection Inventory (Pending)"
        )

    # 8. Private Student Photo or Monogram Avatar Fallback
    student_photo_uri = (
        get_image_data_uri(assessment.student_photo)
        if getattr(assessment, "student_photo", None)
        else ""
    )
    initials = (
        "".join([w[0].upper() for w in (assessment.student_name or "S").split()[:2] if w])
        or "TM"
    )
    if student_photo_uri:
        avatar_html = (
            f'<div class="cov-avatar-frame">'
            f'<img src="{student_photo_uri}" alt="Student Photo" class="cov-avatar-img"/>'
            f"</div>"
        )
    else:
        avatar_html = f'<div class="cov-avatar-monogram"><span>{html_lib.escape(initials)}</span></div>'

    # 9. Reusable HTML Component Builders
    def status_pill_html(st: str) -> str:
        st_u = str(st or "UNASSESSED").upper()
        if st_u in ("COMPLETED", "REVIEWED_CLASSIFIED", "CLASSIFIED", "COMPLETE_REPORT"):
            lbl = "সম্পন্ন (COMPLETED)" if is_bn else "COMPLETED"
            if st_u == "COMPLETE_REPORT":
                lbl = "পূর্ণাঙ্গ প্রস্তুত (COMPLETE)" if is_bn else "COMPLETE REPORT"
            return f'<span class="pill pill-green">{lbl}</span>'
        if st_u == "QUESTIONNAIRE_COMPLETE_BIOMETRICS_PENDING":
            lbl = "প্রশ্নপত্র সম্পন্ন • ছাপ অপেক্ষমান" if is_bn else "QUESTIONNAIRE COMPLETE • BIOMETRICS PENDING"
            return f'<span class="pill pill-blue">{lbl}</span>'
        if st_u == "BIOMETRICS_VERIFIED_QUESTIONNAIRE_PENDING":
            lbl = "ছাপ যাচাইকৃত • প্রশ্নপত্র অপেক্ষমান" if is_bn else "BIOMETRICS VERIFIED • QUESTIONNAIRE PENDING"
            return f'<span class="pill pill-amber">{lbl}</span>'
        if st_u in ("PARTIAL", "AWAITING_REVIEW", "INCOMPLETE_REPORT"):
            lbl_map_bn = {
                "PARTIAL": "আংশিক (PARTIAL)",
                "AWAITING_REVIEW": "পর্যালোচনা অপেক্ষমান",
                "INCOMPLETE_REPORT": "আংশিক / সংক্ষিপ্ত মোড",
            }
            lbl_map_en = {
                "PARTIAL": "PARTIAL",
                "AWAITING_REVIEW": "AWAITING REVIEW",
                "INCOMPLETE_REPORT": "INCOMPLETE / SUMMARY MODE",
            }
            lbl = lbl_map_bn.get(st_u, st_u) if is_bn else lbl_map_en.get(st_u, st_u)
            return f'<span class="pill pill-amber">{lbl}</span>'
        if st_u == "DRAFT":
            lbl = "খসড়া (DRAFT)" if is_bn else "DRAFT"
            return f'<span class="pill pill-slate">{lbl}</span>'
        if st_u == "REJECTED_QUALITY":
            lbl = "মান বাতিল (REJECTED)" if is_bn else "REJECTED QUALITY"
            return f'<span class="pill pill-red">{lbl}</span>'
        lbl = "অমূল্যায়িত (UNASSESSED)" if is_bn else "UNASSESSED"
        return f'<span class="pill pill-muted">{lbl}</span>'

    def make_header(sec_label: str) -> str:
        return f"""
        <div class="v3-header">
            <div><span class="v3-header-brand">{BRAND_NAME}</span> &bull; <span class="v3-header-sec">{sec_label}</span></div>
            <div class="v3-header-ref">{student_ref}</div>
        </div>
        """

    def make_footer(page_num: int, total_pages: int) -> str:
        pg_txt = (
            f"পৃষ্ঠা {fmt_num(page_num)} / {fmt_num(total_pages)}"
            if is_bn
            else f"Page {page_num} of {total_pages}"
        )
        rev_short = f"সংশোধন {fmt_num(report_version)}" if is_bn else f"Rev {report_version}"
        return f"""
        <div class="v3-footer">
            <div>{c['footer_disclaimer']}</div>
            <div><span class="v3-footer-pill">{wp_edition}</span> &bull; <span>{rev_short}</span> &bull; <strong>{pg_txt}</strong></div>
        </div>
        """

    approved_goal_translations = extra_data.get("approved_goal_translations") or {}

    def format_goal_row(g: Any) -> str:
        g_tf = html_lib.escape(g.get_timeframe_display())
        if is_bn:
            tf_map = {
                "Next 30 Days (Foundation)": "প্রথম ৩০ দিন (ভিত্তি গঠন)",
                "Next 90 Days (Consolidation)": "পরবর্তী ৯০ দিন (দক্ষতা সংহতকরণ)",
                "Next 180 Days (Exploration / Strategic Alignment)": "পরবর্তী ১৮০ দিন (দীর্ঘমেয়াদী অন্বেষণ)",
            }
            g_tf = tf_map.get(g_tf, g_tf)

        raw_title = str(g.goal_title or "")
        raw_steps = str(g.action_steps or "")
        lookup_keys = (str(g.pk), raw_title, str(getattr(g, "timeframe", "")))

        g_title = format_user_text(
            raw_title,
            is_bn=is_bn,
            approved_map=approved_goal_translations,
            lookup_keys=lookup_keys,
            field_name="goal_title",
        )
        g_steps = format_user_text(
            raw_steps,
            is_bn=is_bn,
            approved_map=approved_goal_translations,
            lookup_keys=lookup_keys,
            field_name="action_steps",
        )
        target_str = format_localized_date(g.target_date, lang) if getattr(g, "target_date", None) else ""
        return f"""
        <tr>
            <td><strong>{g_tf}</strong><br/><span style="font-size:8pt; color:#64748b;">{target_str}</span></td>
            <td><strong>{g_title}</strong></td>
            <td>{g_steps}</td>
        </tr>
        """

    def build_finger_card_large(f_code: str) -> str:
        f_meta = (FINGER_LABELS_BN if is_bn else FINGER_LABELS_EN)[f_code]
        crop = crop_map.get(f_code)
        if crop is not None:
            r_state = crop.review_state
            raw_pat = crop.pattern
            q_stat = crop.quality_status
            sharp_val = fmt_num(f"{crop.sharpness_score:.0f}")
            contr_val = fmt_num(f"{crop.contrast_score:.0f}")
            img_uri = get_image_data_uri(crop.image_file) if getattr(crop, "image_file", None) else ""
            staff_note = format_user_text(getattr(crop, "staff_notes", ""), is_bn=is_bn)
        else:
            r_state = "NOT_CAPTURED"
            raw_pat = "NOT_CAPTURED"
            q_stat = "MISSING"
            sharp_val = fmt_num("0")
            contr_val = fmt_num("0")
            img_uri = ""
            staff_note = ""

        # Never classify pending/unreviewed images automatically
        if r_state == "AWAITING_REVIEW":
            pat_txt = "পর্যালোচনা অপেক্ষমান" if is_bn else "Awaiting Human Review"
        elif r_state == "REJECTED_QUALITY":
            pat_txt = "মান বাতিল (রিটেক)" if is_bn else "Quality Rejected"
        elif r_state == "CONFIRMED_UNCLASSIFIABLE":
            pat_txt = "অশ্রেণিবদ্ধযোগ্য" if is_bn else "Unclassifiable"
        elif r_state == "NOT_CAPTURED":
            pat_txt = "সংগৃহীত নয়" if is_bn else "Not Captured"
        else:
            pat_txt = (PATTERN_LABELS_BN if is_bn else PATTERN_LABELS_EN).get(raw_pat, raw_pat)

        q_txt = (QUALITY_LABELS_BN if is_bn else QUALITY_LABELS_EN).get(q_stat, q_stat)
        state_lbl = (REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN).get(r_state, r_state)

        badge_cls_map = {
            "CLASSIFIED": "f-badge-green",
            "AWAITING_REVIEW": "f-badge-amber",
            "CONFIRMED_UNCLASSIFIABLE": "f-badge-slate",
            "REJECTED_QUALITY": "f-badge-red",
            "NOT_CAPTURED": "f-badge-muted",
        }
        badge_cls = badge_cls_map.get(r_state, "f-badge-muted")

        if img_uri:
            img_box = f'<img src="{img_uri}" alt="{f_meta[1]}"/>'
        else:
            no_img_lbl = "ছাপ সংগৃহীত হয়নি" if is_bn else "No Image File"
            img_box = f"""
            <div class="missing-crop-placeholder">
                <svg width="34" height="34" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="18" cy="18" r="15" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="3,3"/>
                    <path d="M12 22 C12 14, 24 14, 24 22" fill="none" stroke="#94a3b8" stroke-width="1.6"/>
                    <circle cx="18" cy="19" r="2" fill="#94a3b8"/>
                </svg>
                <div>{no_img_lbl}</div>
            </div>
            """

        qual_prefix = "মান:" if is_bn else "Quality:"
        sc_line = (
            f"স্পষ্টতা: {sharp_val} | কনট্রাস্ট: {contr_val}"
            if is_bn
            else f"Sharp: {sharp_val} | Cont: {contr_val}"
        )
        note_html = (
            f'<div style="font-size:7.6pt; color:#475569; margin-top:0.6mm;">{staff_note}</div>'
            if staff_note
            else ""
        )

        return f"""
        <div class="v3-finger-card-large">
            <div class="v3-finger-hdr">{f_meta[2]}</div>
            <div class="v3-finger-img-large">{img_box}</div>
            <div class="v3-finger-body-large">
                <div class="v3-finger-pat">{pat_txt}</div>
                <div class="v3-finger-meta">{qual_prefix} {q_txt}</div>
                <div class="v3-finger-meta">{sc_line}</div>
                <div style="margin-top:1.2mm;"><span class="f-badge {badge_cls}">{state_lbl}</span></div>
                {note_html}
            </div>
        </div>
        """

    return {
        "assessment": assessment,
        "report_version": report_version,
        "report_schema_version": V3_REPORT_SCHEMA_VERSION,
        "template_version": tpl_version,
        "work_package": work_package,
        "work_package_edition": wp_edition,
        "scoring_rules_version": SCORING_RULES_VERSION,
        "extra_data": extra_data,
        "lang": lang,
        "is_bn": is_bn,
        "c": c,
        "is_synthetic": is_synthetic,
        "fmt_num": fmt_num,
        "crops": crops,
        "crop_map": crop_map,
        "fp_summary": fp_summary,
        "latest_q": latest_q,
        "q_eval": q_eval,
        "q_status": q_status,
        "archetype_data": archetype_data,
        "pref_data": pref_data,
        "mi_data": mi_data,
        "swot_data": swot_data,
        "career_matches": career_matches,
        "report_mode": report_mode,
        "overall_readiness_code": overall_readiness_code,
        "report_mode_label": report_mode_label,
        "available_sections_summary": available_sections_summary,
        "outstanding_items": outstanding_items,
        "all_goals": all_goals,
        "student_name": student_name,
        "student_ref": student_ref,
        "centre_name": centre_name,
        "centre_city": centre_city,
        "student_dob": student_dob,
        "student_age": student_age,
        "student_gender": student_gender,
        "guardian_name": guardian_name,
        "guardian_rel": guardian_rel,
        "assessment_date": assessment_date,
        "pdf_gen_date": pdf_gen_date,
        "assessor_name": assessor_name,
        "consent_badge": consent_badge,
        "consent_timestamp_str": consent_timestamp_str,
        "revision_label": revision_label,
        "schema_template_label": schema_template_label,
        "data_mode_label": data_mode_label,
        "q_respondent_label": q_respondent_label,
        "q_instrument_label": q_instrument_label,
        "avatar_html": avatar_html,
        "status_pill_html": status_pill_html,
        "make_header": make_header,
        "make_footer": make_footer,
        "format_goal_row": format_goal_row,
        "build_finger_card_large": build_finger_card_large,
        "brand": {
            "name": BRAND_NAME,
            "subtitle": BRAND_SUBTITLE,
            "address": BRAND_ADDRESS,
            "website": BRAND_WEBSITE,
            "email": BRAND_EMAIL,
            "phone": BRAND_PHONE,
        },
    }
