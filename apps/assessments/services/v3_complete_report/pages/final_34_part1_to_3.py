"""
TeacherMitra Final 34-Page Illustrated Student Report — Parts I, II & III (Pages 1–15)
======================================================================================
Implements Canonical Pages 1–15 with original in-house bilingual (EN/BN) SVG cartoon
illustrations, illustrated children's workbook composition, >= 8 pt print legibility,
age-adaptive study guidance, and strict biometric/questionnaire data provenance:

  PART I — INTRODUCTION & PROFILE (Pages 1–6)
    1. Cover page (cover_hero.svg)
    2. Welcome note and how to use this report (learning_journey.svg)
    3. Student profile and assessment summary (student_profile.svg)
    4. Table of contents (Dynamic 2-column 34-page directory)
    5. Executive summary snapshot (localized display domain names)
    6. Scientific methodology and report boundaries (scientific_method.svg)

  PART II — FINGERPRINT DOCUMENTATION & SCIENCE (Pages 7–10)
    7. Fingerprint science overview (fingerprint_education.svg)
    8. Pattern classification guide (Arch / Loop / Whorl / core & delta landmarks)
    9. Right-hand fingerprint gallery (R1–R5 — spacious 3×2 print layout)
   10. Left-hand fingerprint gallery (L1–L5 — spacious 3×2 print layout + tally)

  PART III — QUESTIONNAIRE & LEARNING PROFILE (Pages 11–15)
   11. Questionnaire completion and evidence overview
   12. Learning preferences overview (7-dimension chart + student worksheet)
   13. Study habits and practical learning methods (study_habits.svg)
   14. Behavioral reflection / communication style (bird_reflection.svg + distinct 4-bird tips)
   15. Summary of learning support guidance (learning_support.svg + age-adaptive rhythm)
"""

import html as html_lib
from typing import Any, Dict, List

from apps.assessments.services.questionnaire_scoring import (
    ARCHETYPE_DEFINITIONS,
    LEARNING_PREFERENCE_DIMENSIONS,
)
from apps.assessments.services.report_translations import format_localized_date
from apps.assessments.services.v3_complete_report.asset_loader import (
    render_static_icon,
    render_static_illustration,
    render_synthetic_fingerprint_svg,
)
from apps.assessments.services.v3_complete_report.context_builder import (
    format_user_text,
    get_image_data_uri,
)
from apps.assessments.services.v3_complete_report.copy_bn import (
    ACTIVITY_DOMAINS_BN,
    FINGER_LABELS_BN,
    PATTERN_LABELS_BN,
    QUALITY_LABELS_BN,
    REVIEW_STATE_LABELS_BN,
)
from apps.assessments.services.v3_complete_report.copy_en import (
    ACTIVITY_DOMAINS_EN,
    FINGER_LABELS_EN,
    PATTERN_LABELS_EN,
    QUALITY_LABELS_EN,
    REVIEW_STATE_LABELS_EN,
)
from apps.assessments.services.v3_complete_report.illustrations import (
    _svg_brand_crest,
    _svg_hand_orientation_left,
    _svg_hand_orientation_right,
    _svg_pattern_landmarks_triptych,
)
from apps.assessments.services.v3_complete_report.illustrations_p3c_f import (
    _svg_questionnaire_completeness_bar,
)
from apps.assessments.services.v3_complete_report.pages.part3_study_reflection import (
    BIRD_META,
    PREF_LABELS_BN,
    STUDY_HABIT_FIELDS,
)


def get_age_appropriate_guidance(age: Any, is_bn: bool = False) -> Dict[str, str]:
    """
    Returns age-flexible focus-block, break, and sleep guidance based on student age.
    Avoids rigid one-size-fits-all prescriptions across primary, middle, and secondary learners.
    """
    try:
        age_int = int(age) if age is not None else None
    except (TypeError, ValueError):
        age_int = None

    if age_int is not None and age_int <= 9:
        return {
            "band_label": "প্রাথমিক পর্যায় (বয়স ≤ ৯)" if is_bn else "Primary Stage (Age <= 9)",
            "focus_block": "১৫–২০ মিনিট" if is_bn else "15–20 min",
            "weekly_blocks": "১৫–২০ মি. × ২ হালকা ব্লক + ৫–১০ মি. সক্রিয় বিরতি" if is_bn else "2 × 15–20 min light blocks + active breaks",
            "sleep_range": "৯–১১ ঘণ্টা" if is_bn else "9–11 hours",
            "break_tip": "প্রতি ১৫–২০ মিনিট পর ৫–১০ মিনিট হাঁটা, পানি পান বা হালকা খেলা।" if is_bn else "Take a 5–10 minute movement or water break every 15–20 minutes.",
        }
    if age_int is not None and age_int <= 13:
        return {
            "band_label": "মধ্যম বিদ্যালয় পর্যায় (বয়স ১০–১৩)" if is_bn else "Middle School Stage (Age 10–13)",
            "focus_block": "২৫–৩৫ মিনিট" if is_bn else "25–35 min",
            "weekly_blocks": "২৫–৩৫ মি. × ২ ব্লক + ৫–১০ মি. বিরতি" if is_bn else "2 × 25–35 min focus blocks + 5–10 min breaks",
            "sleep_range": "৯–১০ ঘণ্টা" if is_bn else "9–10 hours",
            "break_tip": "প্রতি ২৫–৩৫ মিনিট পর ৫–১০ মিনিট স্ক্রিনমুক্ত বিরতি ও হালকা ব্যায়াম।" if is_bn else "Take a 5–10 minute screen-free stretch break after each 25–35 minute block.",
        }
    if age_int is not None and age_int <= 16:
        return {
            "band_label": "মাধ্যমিক পর্যায় (বয়স ১৪–১৬)" if is_bn else "Secondary Stage (Age 14–16)",
            "focus_block": "৩০–৪৫ মিনিট" if is_bn else "30–45 min",
            "weekly_blocks": "৩০–৪৫ মি. × ২ নমনীয় ব্লক + ১০ মি. বিরতি" if is_bn else "2 × 30–45 min flexible blocks + 10 min breaks",
            "sleep_range": "৮–১০ ঘণ্টা" if is_bn else "8–10 hours",
            "break_tip": "মনোযোগ অনুযায়ী ৩০–৪৫ মিনিট পর ৫–১০ মিনিট স্ক্রিনমুক্ত বিরতি নিন।" if is_bn else "Pause for a 5–10 minute screen-free break after each 30–45 minute focus block.",
        }
    return {
        "band_label": "বয়স-উপযোগী নমনীয় নির্দেশিকা" if is_bn else "Flexible Age-Adaptive Guide",
        "focus_block": "২৫–৪৫ মিনিট (বয়স অনুযায়ী)" if is_bn else "25–45 min (adapt to age)",
        "weekly_blocks": "বয়স ও মনোযোগ অনুযায়ী ২৫–৪৫ মি. নমনীয় ব্লক + বিরতি" if is_bn else "Age-adapted 25–45 min focus blocks + screen-free breaks",
        "sleep_range": "বয়স-উপযোগী পর্যাপ্ত ঘুম (সাধারণত ৮–১০ ঘণ্টা)" if is_bn else "age-appropriate sleep (typically 8–10 hours for school-age youth)",
        "break_tip": "শিক্ষার্থীর বয়স ও মনোযোগ অনুযায়ী নিয়মিত ৫–১০ মিনিট স্ক্রিনমুক্ত বিরতি দিন।" if is_bn else "Schedule regular 5–10 minute screen-free breaks matched to the student's attention span.",
    }


DISTINCT_BIRD_TIPS = {
    "EAGLE": {
        "en_desc": "Enjoys clear targets, taking initiative in group tasks, and working briskly toward visible outcomes.",
        "en_tip": "Channel natural leadership by setting one clear team goal first, then pausing to invite quieter teammates' ideas before finalizing decisions.",
        "bn_desc": "স্পষ্ট লক্ষ্য নির্ধারণ, চ্যালেঞ্জ গ্রহণ এবং স্বাধীনভাবে উদ্যোগ নিয়ে কাজ সম্পন্ন করতে পছন্দ করে।",
        "bn_tip": "নেতৃত্বের গুণ ধরে রেখে দ্রুত সিদ্ধান্ত নেওয়ার আগে দলের অপেক্ষাকৃত শান্ত বন্ধুদের মতামত শোনার অভ্যাস চর্চা করুন।",
    },
    "OWL": {
        "en_desc": "Values logic, structured steps, evidence checking, and understanding why an answer works before moving on.",
        "en_tip": "Use your analytical eye for accuracy, and set a gentle 10-minute timer to begin a first draft so perfectionism never delays progress.",
        "bn_desc": "তথ্য-প্রমাণ, যুক্তি, সূক্ষ্ম বিশ্লেষণ এবং প্রতিটি ধাপ ভালোভাবে বুঝে নিয়ে প্রস্তুতি নিতে গুরুত্ব দেয়।",
        "bn_tip": "নির্ভুলতার শক্তি কাজে লাগান এবং অতিরিক্ত বিশ্লেষণে আটকে না থেকে ১০ মিনিটের মধ্যে প্রথম খসড়া শুরু করার চর্চা করুন।",
    },
    "PEACOCK": {
        "en_desc": "Brings energy, storytelling, creative brainstorming, and cheerful encouragement into class discussions and projects.",
        "en_tip": "Pair your expressive energy with a simple 3-item checklist so creative presentations always finish with every required detail complete.",
        "bn_desc": "আলোচনা, উপস্থাপনা, গল্প বলা, সৃজনশীল ভাবনা বিনিময় এবং দলগত উৎসাহে শ্রেণিকক্ষকে প্রাণবন্ত রাখে।",
        "bn_tip": "সৃজনশীল উপস্থাপনার পাশাপাশি ৩-দফা সহজ চেকলিস্ট রাখলে প্রতিটি প্রকল্পের মূল ধাপগুলো সময়মতো সম্পন্ন হবে।",
    },
    "DOVE": {
        "en_desc": "Contributes calm listening, steady reliability, fairness, and supportive teamwork that helps classmates feel heard.",
        "en_tip": "Your calm dependability strengthens every team; practice sharing at least one of your own ideas aloud early in group discussions.",
        "bn_desc": "শান্ত মনোযোগ, বিশ্বস্ততা, সহমর্মিতা এবং দলগত সহযোগিতার মাধ্যমে বন্ধুদের সাথে চমৎকার সম্পর্ক গড়ে তোলে।",
        "bn_tip": "তোমার শান্ত সহযোগিতা দলের বড় শক্তি; দলগত আলোচনার শুরুতেই নিজের অন্তত একটি ভাবনা আত্মবিশ্বাসের সাথে প্রকাশ করুন।",
    },
}


def build_final34_parts_1_to_3(
    ctx: Dict[str, Any],
    all_descriptors_ref: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Builds ordered PageDescriptors for Pages 1–15 of the Final 34-Page Illustrated Report."""
    is_bn = ctx["is_bn"]
    lang = ctx["lang"]
    c = ctx["c"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]
    brand = ctx["brand"]
    assessment = ctx["assessment"]
    fp_summary = ctx["fp_summary"]
    crop_map = ctx["crop_map"]
    is_synthetic = bool(ctx.get("is_synthetic", False))
    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    is_draft = q_status == "DRAFT"
    pref_data = ctx["pref_data"]
    archetype_data = ctx["archetype_data"]
    mi_data = ctx["mi_data"]
    swot_data = ctx["swot_data"]
    domain_catalog = ACTIVITY_DOMAINS_BN if is_bn else ACTIVITY_DOMAINS_EN
    age_guide = get_age_appropriate_guidance(getattr(assessment, "age", None), is_bn=is_bn)
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    descriptors: List[Dict[str, Any]] = []

    def _desc(sec_id, canon, part_no, sec_no_en, sec_no_bn, toc_en, toc_bn, bm_en, bm_bn, fn):
        descriptors.append({
            "section_id": sec_id,
            "canonical_page": str(canon),
            "part_number": part_no,
            "section_number": sec_no_bn if is_bn else sec_no_en,
            "toc_title": toc_bn if is_bn else toc_en,
            "bookmark_title": bm_bn if is_bn else bm_en,
            "is_continuation": False,
            "render_fn": fn,
        })

    def _build_v34_finger_card(f_code: str) -> str:
        """
        Builds a spacious, print-legible (>= 8.0pt captions) fingerprint gallery card
        for the 3x2 grid on Pages 9–10.
        DATA PROVENANCE RULE:
          - For REAL student reports (`is_synthetic == False`): ONLY embeds authorized
            private `crop.image_file` data URI or an explicit `No Image File` placeholder.
            NEVER substitutes illustrative example diagrams!
          - For SYNTHETIC PREVIEW fixtures (`is_synthetic == True`): replaces synthetic
            gray stripe files on CLASSIFIED digits with scientifically accurate Arch / Loop /
            Whorl reference SVGs explicitly labeled `ILLUSTRATIVE — NOT A REAL FINGERPRINT`.
        """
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

        illus_tag_html = ""
        if is_synthetic and r_state == "CLASSIFIED" and raw_pat in ("ARCH", "LOOP", "WHORL"):
            # Synthetic preview fixture ONLY — show matching Arch/Loop/Whorl educational diagram
            img_box = render_synthetic_fingerprint_svg(raw_pat, is_bn=is_bn)
            illus_lbl = (
                "নমুনা চিত্র — প্রকৃত আঙুলের ছাপ নয়"
                if is_bn
                else "ILLUSTRATIVE — NOT A REAL FINGERPRINT"
            )
            illus_tag_html = f'<div class="v34-finger-illus-tag">{illus_lbl}</div>'
        elif is_synthetic and r_state == "AWAITING_REVIEW":
            pend_lbl = "নমুনা স্ক্যান • পর্যালোচনা বাকি" if is_bn else "ILLUSTRATIVE — AWAITING REVIEW"
            img_box = f"""
            <div class="missing-crop-placeholder" style="color:#92400e;">
                <svg width="40" height="40" viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="20" cy="20" r="16" fill="#fffbeb" stroke="#d97706" stroke-width="2" stroke-dasharray="4,3"/>
                    <path d="M13 24 C13 15, 27 15, 27 24" fill="none" stroke="#b45309" stroke-width="2"/>
                    <circle cx="20" cy="21" r="2.2" fill="#d97706"/>
                </svg>
                <div style="font-size:8.2pt; font-weight:bold;">{pend_lbl}</div>
            </div>
            """
        elif img_uri:
            # Real student authorized private crop embedded directly as data URI
            img_box = f'<img src="{img_uri}" alt="{html_lib.escape(f_meta[1])}"/>'
        else:
            no_img_lbl = "ছাপ সংগৃহীত হয়নি" if is_bn else "No Image File"
            img_box = f"""
            <div class="missing-crop-placeholder">
                <svg width="38" height="38" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
                    <circle cx="18" cy="18" r="15" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="3,3"/>
                    <path d="M12 22 C12 14, 24 14, 24 22" fill="none" stroke="#94a3b8" stroke-width="1.6"/>
                    <circle cx="18" cy="19" r="2" fill="#94a3b8"/>
                </svg>
                <div style="font-size:8.4pt;">{no_img_lbl}</div>
            </div>
            """

        qual_prefix = "মান:" if is_bn else "Quality:"
        sc_line = (
            f"স্পষ্টতা: {sharp_val} | কনট্রাস্ট: {contr_val}"
            if is_bn
            else f"Sharp: {sharp_val} | Cont: {contr_val}"
        )
        note_html = (
            f'<div style="font-size:8.1pt; color:#475569; margin-top:0.5mm;">{staff_note}</div>'
            if staff_note
            else ""
        )

        return f"""
        <div class="v34-finger-card">
            <div class="v34-finger-hdr">{f_meta[2]}</div>
            <div class="v34-finger-img">{img_box}</div>
            <div class="v34-finger-body">
                <div class="v34-finger-pat">{pat_txt}</div>
                <div class="v34-finger-meta">{qual_prefix} <strong>{q_txt}</strong></div>
                <div class="v34-finger-meta">{sc_line}</div>
                <div style="margin-top:1mm;"><span class="f-badge {badge_cls}">{state_lbl}</span></div>
                {illus_tag_html}
                {note_html}
            </div>
        </div>
        """

    # =========================================================================
    # PAGE 1: COVER PAGE
    # =========================================================================
    def render_p01(page_num: int, total_pages: int) -> str:
        readiness_pill = status_pill_html(ctx["overall_readiness_code"])
        q_pill = status_pill_html(q_status)
        fp_pill = status_pill_html(fp_summary["overall_status"])
        readiness_line = (
            f"প্রশ্নপত্র: {q_pill} &bull; আঙুলের ছাপ: {fp_pill}"
            if is_bn
            else f"Questionnaire: {q_pill} &bull; Biometric Review: {fp_pill}"
        )
        cover_illus = render_static_illustration(
            "cover_hero.svg",
            alt="TeacherMitra Student Discovery Illustration",
            style="width:100%; max-height:62mm;",
            is_bn=is_bn,
        )
        chapters = (
            [
                ("পর্ব ১", "পরিচিতি ও সারসংক্ষেপ"),
                ("পর্ব ২", "১০ আঙুলের ছাপ বিজ্ঞান"),
                ("পর্ব ৩", "শিখন ও অধ্যয়ন কৌশল"),
                ("পর্ব ৪", "৮টি আগ্রহ ক্ষেত্র"),
                ("পর্ব ৫", "বিষয় ও ক্যারিয়ার পথ"),
                ("পর্ব ৬", "লক্ষ্য ও পরিবার নির্দেশনা"),
            ]
            if is_bn
            else [
                ("Part I", "Profile & Overview"),
                ("Part II", "10-Finger Science"),
                ("Part III", "Study & Reflection"),
                ("Part IV", "8 Interest Domains"),
                ("Part V", "Subjects & Careers"),
                ("Part VI", "Action Plan & Sign-Off"),
            ]
        )
        chap_html = "".join(
            f"<div style='background:#f0f9ff; border:1px solid #bae6fd; border-radius:6px; padding:1.6mm 2.2mm; text-align:center;'>"
            f"<div style='font-size:8.2pt; font-weight:bold; color:#0284c7;'>{p}</div>"
            f"<div style='font-size:8.2pt; color:#1e293b;'>{t}</div></div>"
            for p, t in chapters
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-01" data-canonical-page="1">
            <div class="v3-main">
                <div class="cover-hero v34-cover-hero">
                    <div class="cover-top-row" style="margin-bottom:2.4mm;">
                        <div class="cover-brand-box">
                            {_svg_brand_crest()}
                            <div>
                                <div style="font-size:15.5pt; font-weight:bold; letter-spacing:0.3px;">{brand['name']}</div>
                                <div style="font-size:8.6pt; color:#bae6fd;">{brand['subtitle']} &bull; {brand['website']}</div>
                            </div>
                        </div>
                        <div class="cover-edition-pill">{'৩৪-পৃষ্ঠা সংস্করণ' if is_bn else '34-Page Illustrated Edition'} &bull; {ctx['work_package_edition']}</div>
                    </div>
                    <h1 class="cover-title">{c['hero_title']}</h1>
                    <p class="cover-sub">{c['hero_subtitle']}</p>
                </div>

                {cover_illus}

                <div class="cov-showcase-card" style="padding:3.4mm 4.6mm; margin:2.4mm 0;">
                    <div class="cov-showcase-hdr" style="gap:3mm;">
                        <span style="white-space:nowrap;">{c['cover_card_title']}</span>
                        <span style="font-size:8.4pt; white-space:nowrap;">{ctx['student_ref']} &bull; {ctx['revision_label']}</span>
                    </div>
                    <div class="cov-showcase-body">
                        {ctx['avatar_html']}
                        <div class="cov-meta-grid">
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_student_name']}</div>
                                <div class="cov-meta-val"><strong style="font-size:10.8pt; color:#0c4a6e;">{ctx['student_name']}</strong> &bull; <span style="font-size:8.8pt; color:#334155;">{ctx['centre_name']}</span></div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_dob_age']}</div>
                                <div class="cov-meta-val">{ctx['student_dob']} ({ctx['student_age']}) &bull; {ctx['student_gender']}</div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{'মূল্যায়ন প্রস্তুতি ও স্থিতি' if is_bn else 'Assessment Readiness'}</div>
                                <div class="cov-meta-val">{readiness_pill}<div style="margin-top:0.6mm; font-size:8.4pt; color:#334155;">{readiness_line}</div></div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_schema_template']}</div>
                                <div class="cov-meta-val" style="font-size:8.6pt;">{ctx['schema_template_label']} &bull; <strong>{ctx['data_mode_label']}</strong></div>
                            </div>
                        </div>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:2mm; margin:2.2mm 0 2.4mm 0;">{chap_html}</div>

                <div class="scope-card" style="padding:2.6mm 3.6mm; margin-bottom:0;">
                    <div class="scope-card-title">{c['cover_scope_title']}</div>
                    <div style="font-size:8.9pt;">{c['cover_scope_body']}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-01", 1, 1, "01", "০১",
          "Cover Page & Assessment Identity", "প্রচ্ছদ ও শিক্ষার্থীর মূল্যায়ন পরিচিতি",
          "1. Cover Page", "১. প্রচ্ছদ ও পরিচিতি", render_p01)

    # =========================================================================
    # PAGE 2: WELCOME NOTE & HOW TO USE THIS REPORT
    # =========================================================================
    def render_p02(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "learning_journey.svg",
            alt="Learning Journey Trail",
            style="width:100%; max-height:41mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-02" data-canonical-page="2">
            <div class="v3-main">
                {make_header(c['p2_tag'])}
                <div class="sec-tag">{render_static_icon('book.svg', size_mm=4.2)} {'পর্ব ১ • স্বাগতম ও পাঠ নির্দেশিকা' if is_bn else 'PART I • WELCOME & HOW TO USE THIS REPORT'}</div>
                <h1 class="page-h1">{c['p2_title']}</h1>
                <p class="page-lead">{c['p2_lead']}</p>

                <div class="welcome-letter-card" style="margin-bottom:2.6mm; padding:3mm 4mm;">
                    <div style="font-weight:bold; color:#0369a1; margin-bottom:1.1mm; font-size:10pt;">{c['p2_letter_title']}</div>
                    <p style="margin:0 0 1.4mm 0; font-size:9.3pt;">{c['p2_letter_p1']}</p>
                    <p style="margin:0; font-size:9.3pt;">{c['p2_letter_p2']}</p>
                </div>

                <h2 class="sub-h2">{'প্রতিবেদনটি কীভাবে একসাথে পড়বেন (৪ ধাপ)' if is_bn else 'Your Four-Step Reading Adventure'}</h2>
                {illus}

                <h2 class="sub-h2">{c['p2_status_title']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:24%;">{'স্থিতি ব্যাজ' if is_bn else 'Status Badge'}</th>
                            <th style="width:38%;">{'এর অর্থ কী?' if is_bn else 'What It Means'}</th>
                            <th style="width:38%;">{'পরবর্তী করণীয়' if is_bn else 'Recommended Next Step'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr><td>{status_pill_html('COMPLETED')}</td><td>{'সকল প্রয়োজনীয় উত্তর বা ছাপ যাচাইকৃত।' if is_bn else 'All domain items or impressions verified.'}</td><td>{'ফলাফল ও অধ্যয়ন টিপস দৈনিক রুটিনে প্রয়োগ করুন।' if is_bn else 'Apply strategies to weekly study routines.'}</td></tr>
                        <tr><td>{status_pill_html('PARTIAL')}</td><td>{'আংশিক উত্তর জমা হয়েছে; শূন্য ০.০% সংরক্ষিত।' if is_bn else 'Some items answered; valid 0.0% preserved.'}</td><td>{'অবশিষ্ট প্রশ্নগুলো সম্পন্ন করলে পূর্ণ চিত্র মিলবে।' if is_bn else 'Complete remaining items for full coverage.'}</td></tr>
                        <tr><td>{status_pill_html('DRAFT')}</td><td>{'খসড়া অবস্থায় সংরক্ষিত; চূড়ান্ত জমা হয়নি।' if is_bn else 'Saved as draft; not yet formally submitted.'}</td><td>{'খসড়ায় স্কোর দেখানো হয় না; জমা সম্পন্ন করুন।' if is_bn else 'Scores are suppressed until final submission.'}</td></tr>
                        <tr><td>{status_pill_html('UNASSESSED')}</td><td>{'এই অধ্যায়ের কোনো উত্তর এখনো জমা হয়নি।' if is_bn else 'No student responses recorded yet.'}</td><td>{'কাল্পনিক স্কোর নেই; শিক্ষামূলক নির্দেশিকা পড়ুন।' if is_bn else 'Zero fabricated scores; explore the guide blocks.'}</td></tr>
                    </tbody>
                </table>

                <div class="v34-worksheet" style="margin-top:2mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'শিক্ষার্থী ও পরিবারের প্রথম পাঠ নোট (Workbook Box)' if is_bn else 'Family & Student First-Read Note (Workbook Box)'}</span>
                        <span class="pill pill-slate">{'ব্যক্তিগত অনুশীলন' if is_bn else 'Write Together'}</span>
                    </div>
                    <div class="v34-write-line">{'এই প্রতিবেদনের কোন অধ্যায়টি পড়তে আমি সবচেয়ে বেশি আগ্রহী:' if is_bn else 'One chapter I am most curious to explore first:'}</div>
                    <div class="v34-write-line">{'একটি প্রশ্ন যা আমরা কাউন্সেলরের সাথে আলোচনা করব:' if is_bn else 'One question we want to ask our teacher or counsellor:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-02", 2, 1, "02", "০২",
          "Welcome Note & How to Use This Report", "স্বাগতম ও প্রতিবেদন পাঠের সহজ নির্দেশিকা",
          "2. Welcome & How to Use This Report", "২. স্বাগতম ও পাঠ নির্দেশিকা", render_p02)

    # =========================================================================
    # PAGE 3: STUDENT PROFILE & ASSESSMENT SUMMARY
    # =========================================================================
    def render_p03(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "student_profile.svg",
            alt="Student Profile Desk",
            style="width:66mm; height:auto;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-03" data-canonical-page="3">
            <div class="v3-main">
                {make_header(c['p3_tag'])}
                <div class="sec-tag">{'পর্ব ১ • শিক্ষার্থীর প্রোফাইল ও মূল্যায়ন সারসংক্ষেপ' if is_bn else 'PART I • STUDENT PROFILE & ASSESSMENT SUMMARY'}</div>
                <h1 class="page-h1">{'শিক্ষার্থীর পরিচিতি, অভিভাবক তথ্য ও মূল্যায়ন সারসংক্ষেপ' if is_bn else 'Student Profile, Guardian Details & Assessment Summary'}</h1>
                <p class="page-lead">{c['p3_lead']}</p>

                <div class="v34-split-banner" style="margin-bottom:2.8mm;">
                    <div style="flex:1;">
                        <h2 class="sub-h2" style="margin-top:0;">{c['p3_sub1']}</h2>
                        <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                            <tbody>
                                <tr><td style="width:35%;"><strong>{c['lbl_student_name']}</strong></td><td><strong>{ctx['student_name']}</strong> ({ctx['student_ref']})</td></tr>
                                <tr><td><strong>{c['lbl_dob_age']}</strong></td><td>{ctx['student_dob']} ({ctx['student_age']}) &bull; {ctx['student_gender']}</td></tr>
                                <tr><td><strong>{'অভিভাবক' if is_bn else 'Guardian'}</strong></td><td>{ctx['guardian_name']} ({ctx['guardian_rel']})</td></tr>
                                <tr><td><strong>{'মূল্যায়ন কেন্দ্র ও তারিখ' if is_bn else 'Centre & Date'}</strong></td><td>{ctx['centre_name']} &bull; {ctx['assessment_date']}</td></tr>
                                <tr><td><strong>{c['lbl_consent']}</strong></td><td><strong style="color:#15803d;">{ctx['consent_badge']}</strong> ({ctx['consent_timestamp_str']})</td></tr>
                            </tbody>
                        </table>
                    </div>
                    <div style="flex:0 0 68mm; display:flex; align-items:center; justify-content:center;">
                        {illus}
                    </div>
                </div>

                <h2 class="sub-h2">{'তিন-স্তরীয় তথ্যের উৎস ও প্রমাণপঞ্জি (Evidence Provenance)' if is_bn else 'Three-Tier Evidence Provenance Register'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:25%;">{'প্রতিবেদন উপাদান' if is_bn else 'Report Component'}</th>
                            <th style="width:32%;">{'উৎস ও পদ্ধতি' if is_bn else 'Evidence Source'}</th>
                            <th style="width:19%;">{'বর্তমান স্থিতি' if is_bn else 'Current State'}</th>
                            <th style="width:24%;">{'সতর্কতা ও পরিধি' if is_bn else 'Scope Boundary'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'১০ আঙুলের ছাপ নথি' if is_bn else '10-Finger Biometrics'}</strong></td>
                            <td>{'মানব মূল্যায়নকারীর শারীরিক ছাপ শ্রেণিবিন্যাস' if is_bn else 'Trained staff physical pattern review'}</td>
                            <td>{status_pill_html(fp_summary['overall_status'])}</td>
                            <td>{'কেবল শারীরবৃত্তীয় নথি' if is_bn else 'Anatomical documentation only'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'শিক্ষার্থীর প্রশ্নপত্র' if is_bn else 'Student Questionnaire'}</strong></td>
                            <td>{ctx['q_respondent_label']} &bull; {ctx['q_instrument_label']}</td>
                            <td>{status_pill_html(q_status)}</td>
                            <td>{'স্ব-প্রতিবেদিত পছন্দ ও আগ্রহ' if is_bn else 'Self-reported preferences only'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'উন্নয়ন লক্ষ্য (৩০/৯০/১৮০)' if is_bn else 'Development Goals'}</strong></td>
                            <td>{'কাউন্সেলিং ও পরিবারের যৌথ লক্ষ্যমাত্রা' if is_bn else 'Counsellor & family action plan'}</td>
                            <td>{status_pill_html('COMPLETED' if ctx['all_goals'] else 'UNASSESSED')}</td>
                            <td>{fmt_num(len(ctx['all_goals']))} {'টি লক্ষ্য নথিবদ্ধ' if is_bn else 'goal(s) recorded'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ক্লিনিক্যাল আইকিউ / পরীক্ষা' if is_bn else 'Clinical IQ / Medical'}</strong></td>
                            <td>{'কোনো ক্লিনিক্যাল পরীক্ষা গৃহীত হয়নি' if is_bn else 'No clinical battery administered'}</td>
                            <td>{status_pill_html('NOT_ASSESSED')}</td>
                            <td>{'কখনোই অনুমান করা হয় না' if is_bn else 'Never inferred or fabricated'}</td>
                        </tr>
                    </tbody>
                </table>

                <div class="v34-worksheet">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার ব্যক্তিগত শেখার পরিচয় (Student Warm-Up Box)' if is_bn else 'About Me — Student Warm-Up Box'}</span>
                        <span class="pill pill-blue">{age_guide['band_label']}</span>
                    </div>
                    <div class="v34-write-line">{'এই মাসে আমি নতুন যে দক্ষতা বা শখটি চেষ্টা করতে চাই:' if is_bn else 'One new skill or hobby I want to try this month:'}</div>
                    <div class="v34-write-line">{'পড়াশোনায় আমাকে সবচেয়ে বেশি অনুপ্রাণিত করে:' if is_bn else 'What makes learning feel fun and exciting for me:'}</div>
                </div>

                <div class="provenance-strip" style="margin-top:2.4mm; margin-bottom:0;">
                    <strong>{'প্রস্তুতকারক:' if is_bn else 'Prepared By:'}</strong> {ctx['assessor_name']} &bull;
                    <strong>{'সংস্করণ:' if is_bn else 'Edition:'}</strong> {ctx['work_package_edition']} &bull;
                    <strong>{'ডেটা মোড:' if is_bn else 'Data Mode:'}</strong> {ctx['data_mode_label']}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-03", 3, 1, "03", "০৩",
          "Student Profile & Assessment Summary", "শিক্ষার্থীর প্রোফাইল ও মূল্যায়ন সারসংক্ষেপ",
          "3. Student Profile & Assessment Summary", "৩. শিক্ষার্থীর প্রোফাইল ও সারসংক্ষেপ", render_p03)

    # =========================================================================
    # PAGE 4: DYNAMIC 34-PAGE TABLE OF CONTENTS (2-COLUMN CLEAN DIRECTORY)
    # =========================================================================
    def render_p04(page_num: int, total_pages: int) -> str:
        part_names = {
            1: ("PART I: Introduction & Profile", "পর্ব ১: পরিচিতি ও প্রোফাইল"),
            2: ("PART II: Fingerprint Science & Gallery", "পর্ব ২: আঙুলের ছাপ বিজ্ঞান ও গ্যালারি"),
            3: ("PART III: Questionnaire & Learning", "পর্ব ৩: প্রশ্নপত্র ও শিখন প্রোফাইল"),
            4: ("PART IV: Eight Activity Domains", "পর্ব ৪: ৮টি কার্যক্রমের আগ্রহ ক্ষেত্র"),
            5: ("PART V: Academic & Career Paths", "পর্ব ৫: একাডেমিক ও ক্যারিয়ার অন্বেষণ"),
            6: ("PART VI: Personal Development", "পর্ব ৬: ব্যক্তিগত উন্নয়ন ও স্বাক্ষর"),
        }

        indexed = list(enumerate(all_descriptors_ref, start=1))
        compact_toc = len(indexed) > 36
        hdr_style = "font-size:8.0pt; padding:0.75mm 2mm;" if compact_toc else "font-size:8.6pt; padding:1.2mm 2.4mm;"
        row_style = "font-size:8.0pt; padding:0.55mm 1.2mm;" if compact_toc else "font-size:8.6pt; padding:1.05mm 1.4mm;"

        def _render_col(entries_slice: List[Dict[str, Any]]) -> str:
            html_parts: List[str] = []
            last_part = None
            for idx_num, item in entries_slice:
                pno = item["part_number"]
                if pno != last_part:
                    lbl = part_names[pno][1] if is_bn else part_names[pno][0]
                    html_parts.append(f'<div class="v34-toc-part-hdr" style="{hdr_style}">{lbl}</div>')
                    last_part = pno
                p_str = fmt_num(f"{idx_num:02d}")
                cont_badge = (
                    f' <span class="pill pill-slate" style="font-size:7.6pt; padding:0.1mm 1.1mm;">{"অতিরিক্ত" if is_bn else "Cont."}</span>'
                    if item.get("is_continuation")
                    else ""
                )
                html_parts.append(
                    f'<div class="v34-toc-row" style="{row_style}">'
                    f'<span class="v34-toc-title">{item["toc_title"]}{cont_badge}</span>'
                    f'<span class="v34-toc-pg">{p_str}</span>'
                    f"</div>"
                )
            return "".join(html_parts)

        split_at = (len(indexed) + 1) // 2
        left_html = _render_col(indexed[:split_at])
        right_html = _render_col(indexed[split_at:])
        toc_tip_html = (
            ""
            if compact_toc
            else f"""
                <div class="scope-card" style="margin-top:3mm; margin-bottom:2mm;">
                    <div class="scope-card-title">{'বইটি পড়ার সহজ পরামর্শ' if is_bn else 'Quick Navigation Tip'}</div>
                    <div style="font-size:8.8pt;">{'প্রতিটি অধ্যায় নিজস্ব রঙিন শিরোনাম ও বুকমার্কসহ সাজানো। প্রথমে পর্ব ১ ও ৩ পড়ে শিক্ষার্থীর শিখন পছন্দ বুঝে নিন, তারপর পর্ব ৪–৬ থেকে সাপ্তাহিক অনুশীলন ও প্রজেক্ট বেছে নিন।' if is_bn else 'Start with Parts I & III to see how the student prefers to study today, then jump straight to Parts IV–VI to choose fun mini-projects and family action steps.'}</div>
                </div>
            """
        )

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-04" data-canonical-page="4">
            <div class="v3-main">
                {make_header('সূচিপত্র (৩৪ পৃষ্ঠা)' if is_bn else 'TABLE OF CONTENTS (34 PAGES)')}
                <div class="sec-tag">{render_static_icon('compass.svg', size_mm=4.2)} {'পর্ব ১ • পূর্ণাঙ্গ সূচিপত্র ও অধ্যায় মানচিত্র' if is_bn else 'PART I • COMPLETE TABLE OF CONTENTS'}</div>
                <h1 class="page-h1">{'প্রতিবেদনের পূর্ণাঙ্গ সূচিপত্র ও অধ্যায় নির্দেশিকা' if is_bn else 'Complete Table of Contents & Report Directory'}</h1>
                <p class="page-lead" style="margin-bottom:2.4mm;">{'নিচের প্রতিটি পৃষ্ঠা নম্বর এই পিডিএফ নথির প্রকৃত পৃষ্ঠা ও বুকমার্কের সাথে স্বয়ংক্রিয়ভাবে সমন্বিত।' if is_bn else 'Every page number below is dynamically synchronized 1-to-1 with the rendered PDF pages and clickable bookmarks.'}</p>

                <div class="v34-toc-2col">
                    <div class="v34-toc-col">{left_html}</div>
                    <div class="v34-toc-col">{right_html}</div>
                </div>

                {toc_tip_html}

                <div class="provenance-strip" style="margin-top:2mm; margin-bottom:0;">
                    <strong>{'মোট পৃষ্ঠা:' if is_bn else 'Total Rendered Pages:'}</strong> {fmt_num(total_pages)} &bull;
                    <strong>{'প্রতিবেদন মোড:' if is_bn else 'Report Mode:'}</strong> {ctx['report_mode_label']}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-04", 4, 1, "04", "০৪",
          "Table of Contents", "পূর্ণাঙ্গ সূচিপত্র",
          "4. Table of Contents", "৪. পূর্ণাঙ্গ সূচিপত্র", render_p04)

    # =========================================================================
    # PAGE 5: EXECUTIVE SUMMARY SNAPSHOT (LOCALIZED DISPLAY DOMAIN LABELS!)
    # =========================================================================
    def render_p05(page_num: int, total_pages: int) -> str:
        # CRITICAL FIX: Map internal domain keys (`logical_mathematical`, etc.) to localized display names!
        mi_domains = mi_data.get("domains", {}) if isinstance(mi_data.get("domains"), dict) else {}
        scored_domains = []
        for k, v in mi_domains.items():
            if isinstance(v, dict) and v.get("score") is not None and not is_draft:
                display_name = (
                    domain_catalog.get(k, {}).get("name")
                    or v.get("name")
                    or k.replace("_", " ").title()
                )
                scored_domains.append((k, float(v["score"]), str(display_name)))
        scored_domains.sort(key=lambda x: x[1], reverse=True)
        top_domains_html = (
            "<br/>".join(
                f"&bull; <strong>{html_lib.escape(lbl)}</strong>: {fmt_num(f'{sc:.1f}%')}"
                for _, sc, lbl in scored_domains[:3]
            )
            if scored_domains
            else (
                "<em>প্রশ্নপত্র সম্পন্ন হলে শীর্ষ আগ্রহ ক্ষেত্র এখানে প্রদর্শিত হবে।</em>"
                if is_bn
                else "<em>Top activity-interest domains will appear once questionnaire responses are submitted.</em>"
            )
        )

        # Bird reflection summary
        arch_st = archetype_data.get("status", "UNASSESSED")
        if arch_st in ("COMPLETED", "PARTIAL") and not is_draft:
            arch_label = html_lib.escape(str(archetype_data.get("profile_label") or "Recorded"))
            arch_box = f"<strong>{arch_label}</strong><br/><span style='font-size:8.6pt; color:#475569;'>{'স্ব-প্রতিবেদিত আচরণগত ধাঁচ (Category D)' if is_bn else 'Self-reported behavioral reflection (Category D)'}</span>"
        else:
            arch_box = f"{status_pill_html('DRAFT' if is_draft else arch_st)}<br/><span style='font-size:8.5pt; color:#64748b;'>{'কোনো কাল্পনিক ফলাফল নয়' if is_bn else 'No fabricated score shown'}</span>"

        outstanding_html = (
            "".join(f"<li style='margin-bottom:0.8mm;'>{item}</li>" for item in ctx["outstanding_items"])
            if ctx["outstanding_items"]
            else f"<li>{'সকল নির্ধারিত ইনটেক ও মানব পর্যালোচনা ধাপ সম্পন্ন হয়েছে।' if is_bn else 'All scheduled intake, biometric verification, and questionnaire milestones are complete.'}</li>"
        )

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-05" data-canonical-page="5">
            <div class="v3-main">
                {make_header('নির্বাহী সারসংক্ষেপ' if is_bn else 'EXECUTIVE SUMMARY SNAPSHOT')}
                <div class="sec-tag">{render_static_icon('brain_growth.svg', size_mm=4.2)} {'পর্ব ১ • একনজরে নির্বাহী সারসংক্ষেপ' if is_bn else 'PART I • EXECUTIVE SUMMARY SNAPSHOT'}</div>
                <h1 class="page-h1">{'একনজরে শিক্ষার্থীর মূল্যায়ন ও অগ্রগতি সারসংক্ষেপ' if is_bn else 'Executive Summary Snapshot & Assessment Readiness'}</h1>
                <p class="page-lead">{'এই পাতায় শিক্ষার্থীর বায়োমেট্রিক নথি, স্ব-প্রতিবেদিত প্রশ্নপত্র, শীর্ষ আগ্রহ এবং ব্যক্তিগত লক্ষ্যের তাৎক্ষণিক সারসংক্ষেপ তুলে ধরা হয়েছে।' if is_bn else 'A consolidated snapshot of verified biometric documentation, self-reported questionnaire highlights, top activity interests, and recorded development goals.'}</p>

                <div class="provenance-strip" style="margin-bottom:2.6mm;">
                    <strong>{'ব্যক্তিগত নথিবদ্ধ তথ্য:' if is_bn else 'Personalized Recorded Results:'}</strong>
                    {'নিচের চারটি কার্ড সম্পূর্ণভাবে শিক্ষার্থীর সংরক্ষিত ডেটাবেস রেকর্ড থেকে প্রস্তুত।' if is_bn else 'All four summary cards below reflect stored student/family records — never guessed or extrapolated.'}
                </div>

                <div class="exec-grid-2x2" style="gap:3.2mm; margin-bottom:3mm;">
                    <div class="v34-kpi-card v34-kpi-sky" style="padding:3.2mm 3.8mm;">
                        <div class="v34-kpi-hdr" style="font-size:9pt;">{'১. ১০ আঙুলের ছাপ নথি' if is_bn else '1. Ten-Finger Biometric Review'}</div>
                        <div class="v34-kpi-big">{fmt_num(fp_summary['classified_count'])} / {fmt_num(10)}</div>
                        <div style="font-size:8.8pt; color:#334155; line-height:1.45;">
                            {status_pill_html(fp_summary['overall_status'])}<br/>
                            {'আর্চ:' if is_bn else 'Arch:'} <strong>{fmt_num(fp_summary['verified_pattern_distribution'].get('ARCH', 0))}</strong> &bull;
                            {'লুপ:' if is_bn else 'Loop:'} <strong>{fmt_num(fp_summary['verified_pattern_distribution'].get('LOOP', 0))}</strong> &bull;
                            {'হোর্ল:' if is_bn else 'Whorl:'} <strong>{fmt_num(fp_summary['verified_pattern_distribution'].get('WHORL', 0))}</strong>
                        </div>
                    </div>
                    <div class="v34-kpi-card v34-kpi-teal" style="padding:3.2mm 3.8mm;">
                        <div class="v34-kpi-hdr" style="font-size:9pt;">{'২. প্রশ্নপত্র ও আচরণগত প্রতিফলন' if is_bn else '2. Questionnaire & Reflection'}</div>
                        <div style="margin:1.2mm 0;">{status_pill_html(q_status)}</div>
                        <div style="font-size:9pt; color:#1e293b; line-height:1.42;">{arch_box}</div>
                    </div>
                    <div class="v34-kpi-card v34-kpi-amber" style="padding:3.2mm 3.8mm;">
                        <div class="v34-kpi-hdr" style="font-size:9pt;">{'৩. শীর্ষ নথিবদ্ধ আগ্রহ ক্ষেত্র' if is_bn else '3. Top Self-Reported Activity Interests'}</div>
                        <div style="font-size:8.9pt; color:#1e293b; line-height:1.52;">{top_domains_html}</div>
                    </div>
                    <div class="v34-kpi-card v34-kpi-violet" style="padding:3.2mm 3.8mm;">
                        <div class="v34-kpi-hdr" style="font-size:9pt;">{'৪. উন্নয়ন লক্ষ্য ও SWOT' if is_bn else '4. Development Goals & SWOT'}</div>
                        <div class="v34-kpi-big">{fmt_num(len(ctx['all_goals']))} <span style="font-size:9.8pt; font-weight:normal; color:#475569;">{'টি লক্ষ্য' if is_bn else 'Goals'}</span></div>
                        <div style="font-size:8.8pt; color:#334155;">
                            {'SWOT স্থিতি:' if is_bn else 'SWOT Status:'} {status_pill_html('DRAFT' if is_draft else swot_data.get('status', 'UNASSESSED'))}
                        </div>
                    </div>
                </div>

                <h2 class="sub-h2">{'করণীয় ও বাকি থাকা ধাপসমূহ (Intake Readiness Checklist)' if is_bn else 'Action & Intake Readiness Checklist'}</h2>
                <div class="v34-callout-box" style="margin-bottom:2.8mm;">
                    <ul style="margin:0; padding-left:4.8mm; font-size:9.3pt; line-height:1.45;">{outstanding_html}</ul>
                </div>

                <div class="v34-worksheet" style="margin-bottom:2.6mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'শিক্ষার্থীর তাৎক্ষণিক প্রতিক্রিয়া (My Snapshot Check-In)' if is_bn else 'My Snapshot Check-In (Student Reflection)'}</span>
                        <span class="pill pill-amber">{'ব্যক্তিগত নোট' if is_bn else 'Student Box'}</span>
                    </div>
                    <div class="v34-write-line">{'আমার শীর্ষ আগ্রহ ক্ষেত্র দেখে আমি সবচেয়ে অবাক বা আনন্দিত হলাম:' if is_bn else 'Something in this summary that made me smile or surprised me:'}</div>
                    <div class="v34-write-line">{'এই সপ্তাহে আমি যে ১টি ছোট অভ্যাসে মনোযোগ দেব:' if is_bn else 'One small learning habit I want to focus on this week:'}</div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'বৈজ্ঞানিক ব্যাখ্যা স্মারক' if is_bn else 'Key Interpretation Reminder'}</div>
                    <div style="font-size:8.9pt;">{'এই সারসংক্ষেপের প্রতিটি সংখ্যা সরাসরি নথিবদ্ধ তথ্য থেকে নেওয়া হয়েছে। আঙুলের ছাপ ও প্রশ্নপত্রের স্কোর সম্পূর্ণ আলাদা রাখা হয়েছে এবং অনুপস্থিত তথ্য কখনোই কাল্পনিক মান দিয়ে পূরণ করা হয়নি।' if is_bn else 'Every indicator above is traced strictly to stored database records. Biometric morphology and questionnaire self-reports remain scientifically separated, and missing responses are never replaced with artificial scores.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-05", 5, 1, "05", "০৫",
          "Executive Summary Snapshot", "নির্বাহী সারসংক্ষেপ",
          "5. Executive Summary Snapshot", "৫. নির্বাহী সারসংক্ষেপ", render_p05)

    # =========================================================================
    # PAGE 6: SCIENTIFIC METHODOLOGY & REPORT BOUNDARIES
    # =========================================================================
    def render_p06(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "scientific_method.svg",
            alt="Scientific Methodology Firewall",
            style="width:100%; max-height:41mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-06" data-canonical-page="6">
            <div class="v3-main">
                {make_header('বৈজ্ঞানিক পদ্ধতি ও সীমাবদ্ধতা' if is_bn else 'SCIENTIFIC METHODOLOGY & BOUNDARIES')}
                <div class="sec-tag">{render_static_icon('shield_check.svg', size_mm=4.2)} {'পর্ব ১ • বৈজ্ঞানিক পদ্ধতি ও প্রতিবেদন সীমাবদ্ধতা' if is_bn else 'PART I • SCIENTIFIC METHODOLOGY & REPORT BOUNDARIES'}</div>
                <h1 class="page-h1">{'বৈজ্ঞানিক সততা, প্রমাণভিত্তিক পদ্ধতি ও স্পষ্ট সীমারেখা' if is_bn else 'Scientific Methodology, Data Integrity & Ethical Report Boundaries'}</h1>
                <p class="page-lead">{'টিচারমিত্র প্রতিবেদনটি আধুনিক শিক্ষাবিজ্ঞান, স্বচ্ছ তথ্যের উৎস এবং কঠোর নৈতিক সীমারেখার ওপর প্রতিষ্ঠিত।' if is_bn else 'TeacherMitra adheres to transparent educational science: documenting physical anatomy honestly while keeping learning guidance strictly grounded in student and family reflection.'}</p>

                <h2 class="sub-h2">{'১. বায়োমেট্রিক ও শিক্ষামূলক তথ্যের কঠোর পৃথকীকরণ' if is_bn else '1. Strict Separation Between Biometrics and Learning Guidance'}</h2>
                {illus}

                <h2 class="sub-h2">{'২. আমরা যা করি বনাম যা কখনোই দাবি করি না' if is_bn else '2. What This Report Does — And What It Explicitly Rejects'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:50%; background:#0f766e;">{'বৈজ্ঞানিকভাবে সমর্থিত শিক্ষামূলক পদ্ধতি (YES)' if is_bn else 'Evidence-Aligned Practices Included (YES)'}</th>
                            <th style="width:50%; background:#b91c1c;">{'অবৈজ্ঞানিক দাবি যা আমরা প্রত্যাখ্যান করি (NO)' if is_bn else 'Pseudoscientific Claims Explicitly Rejected (NO)'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{'মানব পর্যালোচকের যাচাইকৃত ১০ আঙুলের শারীরিক প্যাটার্ন নথি।' if is_bn else 'Human-verified physical documentation of 10-finger ridge patterns.'}</td>
                            <td>{'আঙুলের ছাপ থেকে আইকিউ (IQ), বাম/ডান মস্তিষ্ক বা প্রতিভা নির্ধারণ (DMIT)।' if is_bn else 'Inferring IQ, brain-lobe dominance, or academic destiny from fingerprints (DMIT).'}</td>
                        </tr>
                        <tr>
                            <td>{'শিক্ষার্থীর স্ব-প্রতিবেদিত অধ্যয়ন অভ্যাস, শখ ও আগ্রহ বিশ্লেষণ।' if is_bn else 'Transparent summaries of self-reported study habits, hobbies, and interests.'}</td>
                            <td>{'অনুত্তরিত বা খসড়া প্রশ্নপত্র থেকে কাল্পনিক শতাংশ স্কোর তৈরি।' if is_bn else 'Generating synthetic fallback scores for blank, partial, or draft questionnaires.'}</td>
                        </tr>
                        <tr>
                            <td>{'সক্রিয় পুনরাবৃত্তি, ব্যবধানভিত্তিক রিভিশন ও কর্নেল নোটের মতো প্রমাণিত কৌশল।' if is_bn else 'Research-backed study methods (Active Recall, Spaced Repetition, Cornell Notes).'}</td>
                            <td>{'একটি স্থায়ী ব্যক্তিত্ব লেবেল দিয়ে শিক্ষার্থীর ভবিষ্যৎ ক্যারিয়ার সীমাবদ্ধ করা।' if is_bn else 'Using rigid personality labels to lock students out of future subjects or careers.'}</td>
                        </tr>
                    </tbody>
                </table>

                <div class="v34-generic-panel" style="margin-bottom:2.2mm;">
                    <div style="font-weight:bold; color:#0c4a6e; font-size:9.3pt; margin-bottom:1mm;">{'৩. দ্রুত বিজ্ঞান কুইজ: সত্য না মিথ্যা? (Quick Myth-Buster)' if is_bn else '3. Quick Science Myth-Buster for Students & Families'}</div>
                    <div style="font-size:8.8pt; color:#1e293b; line-height:1.45;">
                        {'&bull; <strong>আঙুলের ছাপ কি বলে দিতে পারে কে ডাক্তার বা শিল্পী হবে?</strong> না—পেশা ও দক্ষতা গড়ে ওঠে শিক্ষা, কৌতূহল ও পরিশ্রমে।<br/>'
                         '&bull; <strong>কঠিন বিষয় কি চিরকাল কঠিনই থাকে?</strong> না—সঠিক কৌশল ও নিয়মিত অনুশীলনে মস্তিষ্কে নতুন স্নায়ুপথ তৈরি হয়।'
                         if is_bn else
                         '&bull; <strong>Can fingerprints predict whether you become a doctor or artist?</strong> No — skills grow through study, practice, and curiosity.<br/>'
                         '&bull; <strong>Do challenging subjects stay hard forever?</strong> No — neuroplasticity allows every learner to build mastery step by step.'}
                    </div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'বিকাশমুখী মানসিকতা (Growth Mindset Principle)' if is_bn else 'Growth Mindset & Neuroplasticity Commitment'}</div>
                    <div style="font-size:8.9pt;">{'শিশু ও কিশোরদের শেখার ক্ষমতা, আত্মবিশ্বাস ও আগ্রহ অনুশীলন, সঠিক শিক্ষকতা এবং পারিবারিক উৎসাহের সাথে ক্রমাগত বিকশিত হয়। এই প্রতিবেদনটি শিক্ষার্থীর সম্ভাবনাকে সীমাবদ্ধ করার জন্য নয়—বরং নতুন পথ অন্বেষণের জন্য তৈরি।' if is_bn else 'Abilities, study habits, and interests grow continuously through practice, supportive teaching, and family encouragement. Use every page of this report as an exploratory conversation starter—never as a fixed label.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-06", 6, 1, "06", "০৬",
          "Scientific Methodology & Report Boundaries", "বৈজ্ঞানিক পদ্ধতি ও প্রতিবেদন সীমাবদ্ধতা",
          "6. Scientific Methodology & Boundaries", "৬. বৈজ্ঞানিক পদ্ধতি ও সীমাবদ্ধতা", render_p06)

    # =========================================================================
    # PART II — FINGERPRINT DOCUMENTATION & SCIENCE (Pages 7–10)
    # =========================================================================
    def render_p07(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "fingerprint_education.svg",
            alt="Fingerprint Education Illustration",
            style="width:100%; max-height:42mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-07" data-canonical-page="7">
            <div class="v3-main">
                {make_header(c['p7_tag'])}
                <div class="sec-tag">{render_static_icon('fingerprint.svg', size_mm=4.2)} {'পর্ব ২ • আঙুলের ছাপ বিজ্ঞান পরিচিতি' if is_bn else 'PART II • FINGERPRINT SCIENCE OVERVIEW'}</div>
                <h1 class="page-h1">{'আঙুলের ছাপের বিজ্ঞান: ত্বকের ঘর্ষণ রেখার শারীরবৃত্তীয় পরিচিতি' if is_bn else 'Fingerprint Science Overview: How Epidermal Ridges Form'}</h1>
                <p class="page-lead">{c['p7_lead']}</p>

                {illus}

                <h2 class="sub-h2">{'ত্বকের ঘর্ষণ রেখার তিনটি মূল জীববৈজ্ঞানিক বৈশিষ্ট্য' if is_bn else 'Three Key Biological Facts About Friction Ridges'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:27%;">{'শারীরবৃত্তীয় উপাদান' if is_bn else 'Anatomical Structure'}</th>
                            <th style="width:45%;">{'বৈজ্ঞানিক ব্যাখ্যা' if is_bn else 'Scientific Explanation'}</th>
                            <th style="width:28%;">{'ছাপ নথিতে ভূমিকা' if is_bn else 'Documentation Role'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'ঘর্ষণ রেখা ও খাঁজ' if is_bn else 'Friction Ridges & Furrows'}</strong></td>
                            <td>{'আঙুলের ডগার উঁচু রেখা ও খাঁজ বস্তু শক্তভাবে ধরতে এবং স্পর্শ অনুভবে সাহায্য করে।' if is_bn else 'Raised epidermal ridges and valleys provide natural grip and tactile sensitivity.'}</td>
                            <td>{'স্ক্যানে গাঢ় রেখা হিসেবে কোর ও ডেল্টা তৈরি করে।' if is_bn else 'Forms visible Core and Delta landmarks.'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ডার্মাল প্যাপিলা (স্থায়িত্ব)' if is_bn else 'Dermal Papillae (Permanence)'}</strong></td>
                            <td>{'অন্তঃত্বকের সূক্ষ্ম খুঁটির মতো গঠন রেখাগুলোকে আজীবন একই বিন্যাসে ধরে রাখে।' if is_bn else 'Interlocking dermal pegs anchor ridge patterns stably throughout life.'}</td>
                            <td>{'ছোটখাটো ক্ষয়েও মূল প্যাটার্ন অক্ষুণ্ণ থাকে।' if is_bn else 'Maintains stable pattern identity.'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ভোলার প্যাড (সপ্তাহ ১৩–১৯)' if is_bn else 'Prenatal Volar Pads (Wks 13–19)'}</strong></td>
                            <td>{'জন্মের আগে গর্ভস্থ ১৩–১৯ সপ্তাহে ভোলার প্যাডের গড়ন অনুযায়ী আর্চ, লুপ বা হোর্ল গঠিত হয়।' if is_bn else 'Transient embryological pads determine whether ridges curve into Arch, Loop, or Whorl.'}</td>
                            <td>{'জন্মপূর্ব শারীরিক গড়ন; শিক্ষায় পরিবর্তিত হয় না।' if is_bn else 'Fixed prenatally; unrelated to schooling.'}</td>
                        </tr>
                    </tbody>
                </table>

                <div class="v34-worksheet" style="margin-bottom:2.4mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'ক্ষুদে বিজ্ঞান গোয়েন্দা কার্যক্রম (Hands-On Curiosity Activity)' if is_bn else 'Mini Science Detective Activity (Try at Home!)'}</span>
                        <span class="pill pill-blue">{'আনন্দময় বিজ্ঞান' if is_bn else 'Fun Science'}</span>
                    </div>
                    <div style="font-size:8.9pt; color:#1e293b; line-height:1.46;">
                        {'১. উজ্জ্বল আলোর নিচে নিজের বৃদ্ধাঙ্গুলির দিকে তাকাও — রেখাগুলো কি ঢেউয়ের মতো (আর্চ), ইউ-টার্নের মতো (লুপ), নাকি গোল চাকার মতো (হোর্ল)?<br/>'
                         '২. পেন্সিলের দাগ কাগজে ঘষে আঙুল চেপে সাদা কাগজে নিজের একটি মজার বিজ্ঞান নমুনা এঁকে দেখো!'
                         if is_bn else
                         '1. Look closely at your thumb under a bright lamp — do the tiny ridges look like a wave (Arch), a U-turn (Loop), or a spiral target (Whorl)?<br/>'
                         '2. Compare your right thumb and left thumb: even on the same person, every single finger has its own unique pattern!'}
                    </div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'শিশুদের জন্য সহজ বিজ্ঞান বার্তা' if is_bn else 'Student-Friendly Science Note'}</div>
                    <div style="font-size:8.9pt;">{'প্রত্যেক মানুষের আঙুলের ছাপ তুষারকণার মতোই অনন্য! তবে আঙুলের ছাপ কেবল ত্বকের একটি চমৎকার জ্যামিতিক নকশা—তোমার বুদ্ধি, সৃজনশীলতা ও স্বপ্ন গড়ে ওঠে তোমার মস্তিষ্ক, পরিশ্রম ও কৌতূহল দিয়ে।' if is_bn else 'Every person’s fingerprints are as unique as snowflakes! They are a fascinating anatomical pattern on your skin—while your intelligence, creativity, and future skills are shaped by your brain, curiosity, and effort.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-07", 7, 2, "07", "০৭",
          "Fingerprint Science Overview", "আঙুলের ছাপ বিজ্ঞান পরিচিতি",
          "7. Fingerprint Science Overview", "৭. আঙুলের ছাপ বিজ্ঞান পরিচিতি", render_p07)

    def render_p08(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-08" data-canonical-page="8">
            <div class="v3-main">
                {make_header('প্যাটার্ন শ্রেণিবিন্যাস নির্দেশিকা' if is_bn else 'PATTERN CLASSIFICATION GUIDE')}
                <div class="sec-tag">{render_static_icon('fingerprint.svg', size_mm=4.2)} {'পর্ব ২ • প্যাটার্ন শ্রেণিবিন্যাস ও ল্যান্ডমার্ক নির্দেশিকা' if is_bn else 'PART II • PATTERN CLASSIFICATION & LANDMARKS GUIDE'}</div>
                <h1 class="page-h1">{'আর্চ, লুপ ও হোর্ল প্যাটার্ন এবং ৫-স্তরীয় মানব যাচাইকরণ প্রোটোকল' if is_bn else 'Pattern Classification Guide (Arch, Loop, Whorl) & Landmarks'}</h1>
                <p class="page-lead">{'প্রশিক্ষিত মূল্যায়নকারীরা প্রতিটি আঙুলের ছাপের কোর (কেন্দ্র) ও ডেল্টা (ত্রিমুখী সংযোগস্থল) দেখে নিচের আন্তর্জাতিক হেনরি-গ্যাল্টন শ্রেণিবিন্যাস অনুসরণ করেন।' if is_bn else 'Trained staff inspect anatomical Core and Delta landmarks under the Henry-Galton classification system and apply a strict 5-state quality protocol.'}</p>

                {_svg_pattern_landmarks_triptych(is_bn)}

                <div class="exec-grid-2x2" style="gap:2.6mm; margin:2.4mm 0;">
                    <div class="v34-mini-card" style="border-top-color:#0d9488;">
                        <strong style="color:#0f766e; font-size:9.2pt;">{'কোর (Core — সবুজ বিন্দু)' if is_bn else 'Core Landmark (Teal Dot)'}</strong>
                        <div style="font-size:8.7pt; color:#334155; margin-top:0.6mm;">{'প্যাটার্নের একদম ভেতরের কেন্দ্রবিন্দু বা বাঁকের শীর্ষ বিন্দু, যা লুপ ও হোর্ল প্যাটার্নে দেখা যায়।' if is_bn else 'The innermost turning point or center of a ridge loop or concentric spiral circuit.'}</div>
                    </div>
                    <div class="v34-mini-card" style="border-top-color:#dc2626;">
                        <strong style="color:#b91c1c; font-size:9.2pt;">{'ডেল্টা (Delta — লাল ত্রিভুজ)' if is_bn else 'Delta Triradius (Red Triangle)'}</strong>
                        <div style="font-size:8.7pt; color:#334155; margin-top:0.6mm;">{'যেখানে তিনটি দিকের ঘর্ষণ রেখা একত্রিত হয়ে ছোট ত্রিভুজাকৃতি সংযোগ তৈরি করে (আর্চ=০, লুপ=১, হোর্ল≥২)।' if is_bn else 'The triangular junction where three ridge flows diverge (Arch = 0, Loop = 1, Whorl >= 2).'}</div>
                    </div>
                </div>

                <h2 class="sub-h2">{'মানব পর্যালোচনার ৫টি স্বচ্ছ স্থিতি (5-State Verification Protocol)' if is_bn else 'Five-State Human Verification Protocol'}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                    <thead>
                        <tr>
                            <th style="width:27%;">{'স্থিতি' if is_bn else 'Verification State'}</th>
                            <th style="width:43%;">{'ব্যাখ্যা' if is_bn else 'Operational Meaning'}</th>
                            <th style="width:30%;">{'প্রতিবেদনে ব্যবহার' if is_bn else 'How Reported'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr><td><span class="f-badge f-badge-green">{(REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN)['CLASSIFIED']}</span></td><td>{'স্পষ্ট রেখা ও ল্যান্ডমার্ক মানব মূল্যায়নকারী দ্বারা নিশ্চিত।' if is_bn else 'Clear ridge flow & landmarks verified by trained staff.'}</td><td>{'যাচাইকৃত প্যাটার্ন তালিকায় অন্তর্ভুক্ত।' if is_bn else 'Included in verified tally.'}</td></tr>
                        <tr><td><span class="f-badge f-badge-amber">{(REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN)['AWAITING_REVIEW']}</span></td><td>{'ছাপ স্ক্যান হয়েছে তবে এখনো মানব যাচাই সম্পন্ন হয়নি।' if is_bn else 'Image captured; awaiting trained human inspection.'}</td><td>{'স্বয়ংক্রিয়ভাবে শ্রেণিবদ্ধ করা হয় না।' if is_bn else 'Never auto-classified.'}</td></tr>
                        <tr><td><span class="f-badge f-badge-red">{(REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN)['REJECTED_QUALITY']}</span></td><td>{'কালি ঝাপসা, অতিরিক্ত চাপ বা অস্পষ্ট রেখা।' if is_bn else 'Smudged ink, low contrast, or illegible ridges.'}</td><td>{'পুনরায় সংগ্রহ (Retake) সুপারিশকৃত।' if is_bn else 'Retake recommended.'}</td></tr>
                        <tr><td><span class="f-badge f-badge-slate">{(REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN)['CONFIRMED_UNCLASSIFIABLE']}</span></td><td>{'শারীরবৃত্তীয় বা ত্বকজনিত কারণে স্পষ্ট শ্রেণিবিন্যাস অসম্ভব।' if is_bn else 'Confirmed unclassifiable after manual inspection.'}</td><td>{'স্বচ্ছভাবে অশ্রেণিবদ্ধ হিসেবে নথিবদ্ধ।' if is_bn else 'Recorded transparently.'}</td></tr>
                        <tr><td><span class="f-badge f-badge-muted">{(REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN)['NOT_CAPTURED']}</span></td><td>{'এই আঙুলের ছাপ এখনো সংগ্রহ করা হয়নি।' if is_bn else 'No fingerprint image uploaded for this digit yet.'}</td><td>{'ফাঁকা প্লেসহোল্ডার প্রদর্শিত।' if is_bn else 'Empty placeholder shown.'}</td></tr>
                    </tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-08", 8, 2, "08", "০৮",
          "Pattern Classification Guide (Arch / Loop / Whorl)", "প্যাটার্ন শ্রেণিবিন্যাস নির্দেশিকা (আর্চ / লুপ / হোর্ল)",
          "8. Pattern Classification Guide", "৮. প্যাটার্ন শ্রেণিবিন্যাস নির্দেশিকা", render_p08)

    # =========================================================================
    # PAGE 9: RIGHT-HAND FINGERPRINT GALLERY (SPACIOUS 3x2 PRINT LAYOUT)
    # =========================================================================
    def render_p09(page_num: int, total_pages: int) -> str:
        r_codes = ["R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE"]
        r_cards = "".join(_build_v34_finger_card(fc) for fc in r_codes)
        info_card = f"""
        <div class="v34-finger-info-card">
            <div style="font-weight:bold; color:#0c4a6e; font-size:9.3pt;">{'ডান হাতের নথি নির্দেশিকা' if is_bn else 'Right-Hand Gallery Key'}</div>
            <div style="font-size:8.4pt; line-height:1.4;">
                {'&bull; <strong>সুরক্ষিত সংগ্রহ:</strong> প্রকৃত প্রতিবেদনে কেবল সম্মতি-ভিত্তিক ব্যক্তিগত ছাপ যুক্ত হয়।<br/>'
                 '&bull; <strong>মান সূচক:</strong> স্পষ্টতা (Sharpness) ও কনট্রাস্ট ছবির গুণমান যাচাইয়ে ব্যবহৃত হয়।'
                 if is_bn else
                 '&bull; <strong>Private Custody:</strong> Actual reports embed authorized private scans only — never placeholder diagrams.<br/>'
                 '&bull; <strong>Quality Telemetry:</strong> Sharpness &amp; Contrast help staff decide if a digit needs a clean retake.'}
            </div>
            {'<div class="v34-finger-illus-tag" style="text-align:center;">' + ('নমুনা প্রিভিউ মোড • প্রকৃত ছাপ নয়' if is_bn else 'SYNTHETIC PREVIEW — ILLUSTRATIVE ONLY') + '</div>' if is_synthetic else ''}
        </div>
        """
        privacy_txt = (
            "এই নমুনা প্রিভিউয়ে প্রকৃত শিক্ষার্থীর কোনো ছাপ নেই; শিক্ষামূলক রেফারেন্স আর্চ/লুপ/হোর্ল চিত্র প্রদর্শিত হয়েছে। প্রকৃত প্রতিবেদনে কেবল সম্মতি-ভিত্তিক ব্যক্তিগত ছাপ যুক্ত হয়।"
            if (is_synthetic and is_bn)
            else (
                "SYNTHETIC PREVIEW MODE: Displays educational Arch/Loop/Whorl reference diagrams labeled ILLUSTRATIVE — NOT A REAL FINGERPRINT. Actual student reports embed authorized private crops only."
                if is_synthetic
                else (
                    "সকল ছাপের ছবি সরাসরি ব্যক্তিগত স্টোরেজ থেকে ইনলাইন এনকোড করে সংযুক্ত করা হয়েছে; কোনো পাবলিক ইউআরএল তৈরি করা হয়নি এবং অনুপস্থিত ছাপের স্থানে কখনোই নমুনা চিত্র বসানো হয় না।"
                    if is_bn
                    else "All biometric crops are embedded directly from private consent-gated storage with zero public media URLs. Missing or unverified digits are never substituted with example diagrams."
                )
            )
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-09R" data-canonical-page="9">
            <div class="v3-main">
                {make_header('ডান হাতের ছাপ গ্যালারি (R1–R5)' if is_bn else 'RIGHT-HAND FINGERPRINT GALLERY (R1–R5)')}
                <div class="sec-tag">{render_static_icon('fingerprint.svg', size_mm=4.2)} {'পর্ব ২ • ডান হাতের পাঁচ আঙুলের বায়োমেট্রিক গ্যালারি' if is_bn else 'PART II • RIGHT-HAND FINGERPRINT GALLERY (R1–R5)'}</div>
                <h1 class="page-h1">{'ডান হাতের আঙুলের ছাপ নথিবদ্ধকরণ গ্যালারি (R1–R5)' if is_bn else 'Right-Hand Fingerprint Documentation Gallery (Digits R1–R5)'}</h1>
                <p class="page-lead">{'ডান হাতের পাঁচটি আঙুলের ছাপ নথি, মান সূচক এবং প্রশিক্ষিত মূল্যায়নকারীর যাচাইকৃত শ্রেণিবিন্যাস স্থিতি।' if is_bn else 'Spacious print-legible cards for all five right-hand digits displaying image telemetry and human-verified pattern status.'}</p>

                {_svg_hand_orientation_right(is_bn)}
                <div class="v34-finger-grid-3x2" style="margin-top:2.8mm;">{r_cards}{info_card}</div>

                <div class="provenance-strip" style="margin-top:3mm; margin-bottom:0;">
                    <strong>{'তথ্য সুরক্ষা ও সত্যতা:' if is_bn else 'Privacy & Provenance Safeguard:'}</strong> {privacy_txt}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-09R", 9, 2, "09", "০৯",
          "Right-Hand Fingerprint Gallery (R1–R5)", "ডান হাতের আঙুলের ছাপ গ্যালারি (R1–R5)",
          "9. Right-Hand Fingerprint Gallery", "৯. ডান হাতের ছাপ গ্যালারি", render_p09)

    # =========================================================================
    # PAGE 10: LEFT-HAND FINGERPRINT GALLERY (3x2 LAYOUT + VERIFIED TALLY)
    # =========================================================================
    def render_p10(page_num: int, total_pages: int) -> str:
        l_codes = ["L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"]
        l_cards = "".join(_build_v34_finger_card(fc) for fc in l_codes)
        dist = fp_summary["verified_pattern_distribution"]
        pat_lbls = PATTERN_LABELS_BN if is_bn else PATTERN_LABELS_EN
        tally_card = f"""
        <div class="v34-finger-info-card" style="background:#f0fdfa; border-color:#14b8a6;">
            <div style="font-weight:bold; color:#0f766e; font-size:9.3pt;">{'বাম হাত ও মোট যাচাই' if is_bn else '10-Finger Verification Summary'}</div>
            <div style="font-size:8.6pt; color:#1e293b; line-height:1.45;">
                {'যাচাইকৃত:' if is_bn else 'Classified:'} <strong style="color:#15803d;">{fmt_num(fp_summary['classified_count'])} / {fmt_num(10)}</strong><br/>
                {'অপেক্ষমান:' if is_bn else 'Awaiting Review:'} <strong style="color:#b45309;">{fmt_num(fp_summary['awaiting_review_count'])}</strong><br/>
                {'সংগৃহীত নয়:' if is_bn else 'Not Captured:'} <strong>{fmt_num(fp_summary['not_captured_count'])}</strong>
            </div>
            <div style="font-size:8.1pt; color:#475569;">{'কেবল মানব-যাচাইকৃত ছাপ নিচের হিসাবে যুক্ত।' if is_bn else 'Only staff-verified digits enter the tally below.'}</div>
        </div>
        """
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-10L" data-canonical-page="10">
            <div class="v3-main">
                {make_header('বাম হাতের ছাপ গ্যালারি (L1–L5)' if is_bn else 'LEFT-HAND FINGERPRINT GALLERY (L1–L5)')}
                <div class="sec-tag">{render_static_icon('fingerprint.svg', size_mm=4.2)} {'পর্ব ২ • বাম হাতের পাঁচ আঙুলের গ্যালারি ও চূড়ান্ত সারসংক্ষেপ' if is_bn else 'PART II • LEFT-HAND FINGERPRINT GALLERY & VERIFIED TALLY'}</div>
                <h1 class="page-h1">{'বাম হাতের ছাপ গ্যালারি (L1–L5) ও ১০ আঙুলের যাচাইকৃত হিসাব' if is_bn else 'Left-Hand Fingerprint Gallery (L1–L5) & 10-Finger Tally'}</h1>
                <p class="page-lead" style="margin-bottom:2mm;">{'বাম হাতের পাঁচ আঙুলের নথি এবং উভয় হাতের কেবল মানব-যাচাইকৃত প্যাটার্নগুলোর সারসংক্ষেপ।' if is_bn else 'Impressions for the five left-hand digits paired with the verified anatomical pattern tally across all ten digits.'}</p>

                {_svg_hand_orientation_left(is_bn)}
                <div class="v34-finger-grid-3x2" style="margin-top:2.2mm; gap:2.4mm;">{l_cards}{tally_card}</div>

                <h2 class="sub-h2" style="margin-top:2.2mm; margin-bottom:1.2mm;">{'১০ আঙুলের যাচাইকৃত প্যাটার্ন সারসংক্ষেপ' if is_bn else 'Verified Ten-Finger Pattern Tally'}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                    <thead>
                        <tr>
                            <th>{pat_lbls['ARCH']}</th>
                            <th>{pat_lbls['LOOP']}</th>
                            <th>{pat_lbls['WHORL']}</th>
                            <th>{'যাচাইকৃত মোট' if is_bn else 'Classified'}</th>
                            <th>{'পর্যালোচনা বাকি' if is_bn else 'Awaiting Review'}</th>
                            <th>{'সংগৃহীত নয়' if is_bn else 'Not Captured'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="text-align:center; font-weight:bold;">
                            <td>{fmt_num(dist.get('ARCH', 0))}</td>
                            <td>{fmt_num(dist.get('LOOP', 0))}</td>
                            <td>{fmt_num(dist.get('WHORL', 0))}</td>
                            <td style="color:#15803d;">{fmt_num(fp_summary['classified_count'])} / {fmt_num(10)}</td>
                            <td style="color:#b45309;">{fmt_num(fp_summary['awaiting_review_count'])}</td>
                            <td style="color:#64748b;">{fmt_num(fp_summary['not_captured_count'])}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-10L", 10, 2, "10", "১০",
          "Left-Hand Fingerprint Gallery (L1–L5)", "বাম হাতের আঙুলের ছাপ গ্যালারি (L1–L5)",
          "10. Left-Hand Fingerprint Gallery", "১০. বাম হাতের ছাপ গ্যালারি", render_p10)

    # =========================================================================
    # PART III — QUESTIONNAIRE & LEARNING PROFILE (Pages 11–15)
    # =========================================================================
    def render_p11(page_num: int, total_pages: int) -> str:
        cat_specs = [
            ("personal_interests", "A", "Personal Interests & School Subjects", "ক — ব্যক্তিগত আগ্রহ ও বিদ্যালয়ের বিষয়"),
            ("study_habits", "B", "Study Habits & Daily Routine", "খ — অধ্যয়ন অভ্যাস ও দৈনিক রুটিন"),
            ("learning_preferences", "C", "Seven Learning-Preference Dimensions", "গ — সাতটি শিখন-পছন্দ মাত্রা"),
            ("personality_reflection", "D", "Four-Bird Behavioral Self-Reflection", "ঘ — চার-পাখি আচরণগত প্রতিফলন"),
            ("career_exploration", "E", "Academic & Career Exploration", "ঙ — একাডেমিক ও ক্যারিয়ার অন্বেষণ"),
            ("parent_observations", "F", "Parent / Guardian Observations", "চ — অভিভাবকের পর্যবেক্ষণ"),
            ("counsellor_observations", "G", "Counsellor Dialogue & Goals", "ছ — কাউন্সেলরের পর্যবেক্ষণ ও লক্ষ্য"),
        ]
        cat_rows = ""
        cat_bar_items: List[Dict[str, Any]] = []
        short_lbl_map = {
            "A": ("Interests", "আগ্রহ"),
            "B": ("Habits", "অভ্যাস"),
            "C": ("Learning", "শিখন"),
            "D": ("Birds", "আচরণ"),
            "E": ("Careers", "ক্যারিয়ার"),
            "F": ("Parent", "অভিভাবক"),
            "G": ("Counsellor", "কাউন্সেলর"),
        }
        for attr, code, en_nm, bn_nm in cat_specs:
            raw_obj = getattr(latest_q, attr, None) if latest_q else None
            filled = isinstance(raw_obj, dict) and any(
                v not in (None, "", [], {}) for v in raw_obj.values()
            )
            if is_draft:
                c_stat = "DRAFT"
                st_badge = status_pill_html("DRAFT")
                note = "খসড়া — চূড়ান্ত জমার পর প্রকাশিত হবে" if is_bn else "Draft — suppressed until submission"
            elif filled:
                c_stat = "COMPLETED"
                st_badge = status_pill_html("COMPLETED")
                note = "শিক্ষার্থী/পরিবারের নথিবদ্ধ তথ্য সক্রিয়" if is_bn else "Recorded response active"
            else:
                c_stat = "UNASSESSED"
                st_badge = status_pill_html("UNASSESSED")
                note = "তথ্য জমা হয়নি (কাল্পনিক মান নেই)" if is_bn else "Not recorded (zero fabricated values)"
            cat_bar_items.append({
                "code": f"Cat {code}" if not is_bn else f"বিভাগ {code}",
                "short_label": short_lbl_map[code][1 if is_bn else 0],
                "status": c_stat,
            })
            cat_rows += (
                f"<tr><td><strong>{bn_nm if is_bn else f'Category {code}: {en_nm}'}</strong></td>"
                f"<td>{st_badge}</td><td style='font-size:8.8pt; color:#334155;'>{note}</td></tr>"
            )

        q_submitted = (
            format_localized_date(latest_q.completed_at.date(), lang)
            if (latest_q and getattr(latest_q, "completed_at", None))
            else ("নথিভুক্ত নয়" if is_bn else "Not submitted")
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-11" data-canonical-page="11">
            <div class="v3-main">
                {make_header('প্রশ্নপত্র ও তথ্যের উৎস' if is_bn else 'QUESTIONNAIRE COMPLETION & EVIDENCE')}
                <div class="sec-tag">{render_static_icon('book.svg', size_mm=4.2)} {'পর্ব ৩ • প্রশ্নপত্র সম্পন্নতা ও তথ্যের উৎস নিরীক্ষা' if is_bn else 'PART III • QUESTIONNAIRE COMPLETION & EVIDENCE OVERVIEW'}</div>
                <h1 class="page-h1">{'প্রশ্নপত্র সম্পন্নতা ও ৭টি বিভাগের তথ্যের উৎস সারসংক্ষেপ' if is_bn else 'Questionnaire Completion Audit & Evidence Overview'}</h1>
                <p class="page-lead">{'পর্ব ৩ থেকে পর্ব ৬-এর সকল ব্যক্তিগত শিক্ষামূলক বিশ্লেষণ সম্পূর্ণভাবে শিক্ষার্থী ও পরিবারের স্ব-প্রতিবেদিত প্রশ্নপত্রের ওপর ভিত্তি করে তৈরি।' if is_bn else 'All learning preferences, activity domains, and reflections in Parts III–VI come strictly from submitted self-report questionnaire records.'}</p>

                <div class="provenance-strip">
                    <strong>{'প্রশ্নপত্র স্থিতি:' if is_bn else 'Questionnaire Status:'}</strong> {status_pill_html(q_status)} &bull;
                    <strong>{'উত্তরদাতা:' if is_bn else 'Respondent:'}</strong> {ctx['q_respondent_label']} &bull;
                    <strong>{'তারিখ:' if is_bn else 'Completed:'}</strong> {q_submitted}
                </div>

                {_svg_questionnaire_completeness_bar(cat_bar_items, is_bn=is_bn)}

                <h2 class="sub-h2">{'৭টি প্রশ্নপত্র বিভাগের বিস্তারিত স্থিতি (Categories A–G)' if is_bn else 'Seven-Category Completeness Register (Categories A–G)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:42%;">{'প্রশ্নপত্র বিভাগ' if is_bn else 'Questionnaire Category'}</th>
                            <th style="width:22%;">{'স্থিতি' if is_bn else 'Status'}</th>
                            <th style="width:36%;">{'তথ্যের উৎস ও প্রয়োগ' if is_bn else 'Provenance & Reporting Note'}</th>
                        </tr>
                    </thead>
                    <tbody>{cat_rows}</tbody>
                </table>

                <div class="v34-generic-panel" style="margin-bottom:2.2mm;">
                    <div style="font-weight:bold; color:#0c4a6e; font-size:9.2pt; margin-bottom:0.8mm;">{'ব্যক্তিগত ফলাফল বনাম সাধারণ শিক্ষামূলক পরামর্শ' if is_bn else 'How We Separate Personalized Results vs. Generic Guides'}</div>
                    <div style="font-size:8.7pt; color:#1e293b;">
                        {'এই প্রতিবেদনের প্রতিটি পাতায় নথিবদ্ধ শিক্ষার্থী/অভিভাবকের উত্তরগুলো আলাদা বক্সে উৎসসহ উল্লেখ করা হয়েছে, আর সবার জন্য উপযোগী সাধারণ অধ্যয়ন কৌশলগুলোকে স্পষ্টভাবে “সাধারণ শিক্ষামূলক নির্দেশিকা” ব্যাজ দিয়ে আলাদা রাখা হয়েছে।'
                         if is_bn else
                         'Throughout this workbook, recorded student, parent, and counsellor responses are explicitly cited by category, while general study techniques and project ideas are clearly badged as Generic Educational Guides.'}
                    </div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'স্ব-প্রতিবেদনের সততা নীতি (Zero-Fabrication Rule)' if is_bn else 'Self-Report Integrity & Zero-Fabrication Rule'}</div>
                    <div style="font-size:8.9pt;">{'বৈধ ০.০% উত্তরকে সঠিকভাবে ০.০% হিসেবেই দেখানো হয়—কখনোই "অপেক্ষমান"-এর সাথে গুলিয়ে ফেলা হয় না। খসড়া (DRAFT) বা অনুত্তরিত প্রশ্নপত্রের ক্ষেত্রে কোনো শতাংশ স্কোর তৈরি করা হয় না।' if is_bn else 'Legitimate 0.0% answers are preserved verbatim as 0.0% and never conflated with Pending/Unreported. DRAFT or empty categories display educational guides only, with zero invented scores.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-11", 11, 3, "11", "১১",
          "Questionnaire Completion & Evidence Overview", "প্রশ্নপত্র সম্পন্নতা ও তথ্যের উৎস",
          "11. Questionnaire Completion & Evidence", "১১. প্রশ্নপত্র সম্পন্নতা ও উৎস", render_p11)

    def render_p12(page_num: int, total_pages: int) -> str:
        dims_scored = pref_data.get("dimensions", {}) if isinstance(pref_data.get("dimensions"), dict) else {}
        pref_status = "DRAFT" if is_draft else pref_data.get("status", "UNASSESSED")
        rows_html = ""
        bar_colors = ["#0ea5e9", "#14b8a6", "#6366f1", "#f97316", "#0284c7", "#8b5cf6", "#10b981"]
        for i, (dim_key, meta) in enumerate(LEARNING_PREFERENCE_DIMENSIONS.items()):
            dim_en = meta.get("name", dim_key)
            dim_desc_en = meta.get("description", "")
            dim_tip_en = meta.get("strategy", dim_desc_en)
            bn_meta = PREF_LABELS_BN.get(dim_key, (dim_en, dim_desc_en, dim_tip_en))
            title = bn_meta[0] if is_bn else dim_en
            tip = bn_meta[2] if is_bn else dim_tip_en
            if dim_key == "individual_study":
                tip = (
                    f"নির্দিষ্ট টেবিলে {age_guide['focus_block']}-এর বিক্ষেপহীন ব্লকে অধ্যয়ন ও বিরতি নিন।"
                    if is_bn
                    else f"Use calm {age_guide['focus_block']} distraction-free focus blocks matched to your age and energy."
                )
            entry = dims_scored.get(dim_key) if isinstance(dims_scored.get(dim_key), dict) else {}
            sc = None if is_draft else entry.get("score")
            col = bar_colors[i % len(bar_colors)]
            if sc is None:
                bar_cell = f"<span class='pill pill-muted'>{'খসড়া (DRAFT)' if is_draft else ('অপেক্ষমান' if is_bn else 'Pending / Unreported')}</span>"
            else:
                sc_f = float(sc)
                sc_txt = fmt_num(f"{sc_f:.1f}%")
                w_pct = max(2.0, min(100.0, sc_f))
                bar_cell = (
                    f"<div style='display:flex; align-items:center; gap:2mm;'>"
                    f"<div style='flex:1; height:4.4mm; background:#e2e8f0; border-radius:999px; overflow:hidden;'>"
                    f"<div style='width:{w_pct:.1f}%; height:100%; background:{col}; border-radius:999px;'></div></div>"
                    f"<strong style='min-width:12.5mm; text-align:right; font-size:8.9pt; color:#0f172a;'>{sc_txt}</strong>"
                    f"</div>"
                )
            rows_html += (
                f"<tr>"
                f"<td style='width:31%;'><strong>{title}</strong></td>"
                f"<td style='width:32%;'>{bar_cell}</td>"
                f"<td style='width:37%; font-size:8.7pt; color:#334155;'>{tip}</td>"
                f"</tr>"
            )

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-12" data-canonical-page="12">
            <div class="v3-main">
                {make_header('শিখন পছন্দ প্রোফাইল' if is_bn else 'LEARNING PREFERENCES OVERVIEW')}
                <div class="sec-tag">{'পর্ব ৩ • স্ব-প্রতিবেদিত ৭টি শিখন পছন্দ মাত্রা' if is_bn else 'PART III • SELF-REPORTED LEARNING PREFERENCES OVERVIEW'}</div>
                <h1 class="page-h1">{'সাতটি শিখন-পছন্দ মাত্রা ও অধ্যয়ন স্বাচ্ছন্দ্য প্রোফাইল' if is_bn else 'Seven Self-Reported Learning-Preference Dimensions'}</h1>
                <p class="page-lead">{'এই গ্রাফটি শিক্ষার্থীর বর্তমান স্ব-প্রতিবেদিত শিখন স্বাচ্ছন্দ্য তুলে ধরে। এটি কোনো স্থায়ী “লার্নিং স্টাইল” লেবেল নয়—বরং একাধিক মাধ্যম মিলিয়ে পড়ার ব্যবহারিক নির্দেশিকা।' if is_bn else 'Visualizes the student’s self-reported study comfort across seven dimensions. Modern educational research favors multimodal blending rather than single-style labels.'}</p>

                <div class="provenance-strip">
                    <strong>{'ব্যক্তিগত ফলাফলের উৎস:' if is_bn else 'Personalized Result Source:'}</strong>
                    {'শিক্ষার্থীর স্ব-প্রতিবেদিত প্রশ্নপত্র (Category C)' if is_bn else 'Student Self-Report Questionnaire (Category C)'}
                    &bull; {status_pill_html(pref_status)}
                </div>

                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th>{'শিখন-পছন্দ মাত্রা' if is_bn else 'Learning Dimension'}</th>
                            <th>{'স্ব-প্রতিবেদিত স্বাচ্ছন্দ্য (%)' if is_bn else 'Self-Reported Comfort (%)'}</th>
                            <th>{'ব্যবহারিক কৌশল (সাধারণ নির্দেশিকা)' if is_bn else 'Practical Strategy (Generic Guide)'}</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>

                <div class="v34-worksheet" style="margin-bottom:2.4mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার পছন্দের ২-মাধ্যম শেখার রেসিপি (Student Action Box)' if is_bn else 'My 2-Step Multimodal Study Recipe (Student Box)'}</span>
                        <span class="pill pill-blue">{'চেক করুন' if is_bn else 'Pick Two'}</span>
                    </div>
                    <div style="font-size:8.8pt; color:#1e293b; line-height:1.5;">
                        {'পরবর্তী কঠিন অধ্যায়ের জন্য দুটি উপায় বেছে টিক (✓) দিন: &nbsp; &#9744; রঙিন ডায়াগ্রাম আঁকা &nbsp; &#9744; জোরে ব্যাখ্যা করা &nbsp; &#9744; কর্নেল নোট লেখা &nbsp; &#9744; হাতে-কলমে মডেল/অঙ্ক করা'
                         if is_bn else
                         'Tick two ways to combine on your next tricky chapter: &nbsp; &#9744; Draw a Diagram &nbsp; &#9744; Explain Aloud &nbsp; &#9744; Write Summary Notes &nbsp; &#9744; Solve Worked Problems'}
                    </div>
                    <div class="v34-write-line">{'এই সপ্তাহে কোন অধ্যায়ে আমি এই রেসিপি চেষ্টা করব:' if is_bn else 'Chapter where I will test this blend this week:'}</div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'মাল্টিমোডাল শেখার শক্তি (Dual-Coding & Multimodal Study)' if is_bn else 'Why Blending Modalities Works Best'}</div>
                    <div style="font-size:8.9pt;">{'পড়ার সময় ছবি বা ডায়াগ্রাম আঁকা (Visual), নিজের ভাষায় জোরে ব্যাখ্যা করা (Verbal) এবং হাতে-কলমে অনুশীলনী সমাধান করা (Practice)—এই তিনটি একসাথে যুক্ত করলে যেকোনো কঠিন অধ্যায় অনেক দ্রুত মনে থাকে।' if is_bn else 'Combining a visual diagram, a short written or spoken summary, and 2–3 practice problems activates multiple memory pathways and helps every learner master challenging topics.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-12", 12, 3, "12", "১২",
          "Learning Preferences Overview", "শিখন পছন্দ ও স্বাচ্ছন্দ্য প্রোফাইল",
          "12. Learning Preferences Overview", "১২. শিখন পছন্দ প্রোফাইল", render_p12)

    # =========================================================================
    # PAGE 13: STUDY HABITS & PRACTICAL LEARNING METHODS
    # =========================================================================
    def render_p13(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "study_habits.svg",
            alt="Study Habits Illustration",
            style="width:100%; max-height:40mm;",
            is_bn=is_bn,
        )
        habits_raw = (getattr(latest_q, "study_habits", None) or {}) if (latest_q and not is_draft) else {}
        h_rows = ""
        for fk, en_lbl, bn_lbl in STUDY_HABIT_FIELDS:
            raw_v = str(habits_raw.get(fk, "") or "").strip()
            if is_draft:
                val_html = "<em style='color:#64748b;'>খসড়া (DRAFT)</em>" if is_bn else "<em style='color:#64748b;'>DRAFT — suppressed</em>"
            elif raw_v:
                val_html = format_user_text(raw_v, is_bn=is_bn, approved_map=approved_translations, lookup_keys=(fk, raw_v), field_name=fk)
            else:
                val_html = "<em style='color:#64748b;'>নথিভুক্ত নয় (অপেক্ষমান)</em>" if is_bn else "<em style='color:#64748b;'>Not recorded yet (Pending)</em>"
            h_rows += f"<tr><td style='width:34%;'><strong>{bn_lbl if is_bn else en_lbl}</strong></td><td>{val_html}</td></tr>"

        methods = (
            [
                ("সক্রিয় পুনরাবৃত্তি (Active Recall)", "বই বন্ধ করে খালি কাগজে অধ্যায়টির ৩টি মূল কথা স্মৃতি থেকে লিখুন।"),
                ("ব্যবধানভিত্তিক রিভিশন (Spaced Repetition)", "নতুন পড়া ১ম, ৩য়, ৭ম ও ২১তম দিনে সংক্ষেপে পুনরায় যাচাই করুন।"),
                ("কর্নেল নোট (Cornell Notes)", "পাতার বামে প্রশ্ন, ডানে মূল নোট এবং নিচে ২ লাইনের সারাংশ লিখুন।"),
                (f"নমনীয় ফোকাস ব্লক ({age_guide['focus_block']})", age_guide["break_tip"]),
            ]
            if is_bn
            else [
                ("Active Recall", "Close the textbook and write 3 key ideas from memory before re-checking."),
                ("Spaced Repetition", "Review fresh chapters briefly on Days 1, 3, 7, and 21 to lock in memory."),
                ("Cornell Notes", "Split notebook pages into Cue Questions (left), Notes (right), and Summary (bottom)."),
                (f"Age-Flexible Focus ({age_guide['focus_block']})", age_guide["break_tip"]),
            ]
        )
        m_cards = "".join(
            f"<div class='v34-mini-card'><div style='font-weight:bold; color:#0369a1; font-size:9.2pt; margin-bottom:0.6mm;'>{t}</div><div style='font-size:8.6pt; color:#334155;'>{d}</div></div>"
            for t, d in methods
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-13" data-canonical-page="13">
            <div class="v3-main">
                {make_header('অধ্যয়ন অভ্যাস ও কার্যকর কৌশল' if is_bn else 'STUDY HABITS & PRACTICAL LEARNING METHODS')}
                <div class="sec-tag">{'পর্ব ৩ • অধ্যয়ন অভ্যাস ও প্রমাণিত শেখার কৌশল' if is_bn else 'PART III • STUDY HABITS & PRACTICAL LEARNING METHODS'}</div>
                <h1 class="page-h1">{'দৈনিক অধ্যয়ন অভ্যাস ও বিজ্ঞানসম্মত শেখার কৌশল' if is_bn else 'Study Habits & Evidence-Based Practical Learning Methods'}</h1>
                <p class="page-lead">{'শিক্ষার্থীর নথিবদ্ধ অধ্যয়ন রুটিনের পাশাপাশি বয়স-উপযোগী ও প্রমাণিত চারটি পড়াশোনার কৌশল নিচে দেওয়া হলো।' if is_bn else 'Pairs the student’s personalized Category B study routine with four cognitive-science-backed, age-flexible study methods.'}</p>

                {illus}

                <h2 class="sub-h2">{'১. শিক্ষার্থীর নথিবদ্ধ অধ্যয়ন অভ্যাস (Personalized — Category B)' if is_bn else '1. Recorded Study Habits (Personalized — Category B)'}</h2>
                <table class="v3-table v3-table-compact">{h_rows}</table>

                <h2 class="sub-h2">{'২. চারটি প্রমাণিত স্মার্ট-স্টাডি কৌশল' if is_bn else '2. Four Evidence-Backed Smart-Study Methods'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Educational Guide'}</span></h2>
                <div class="exec-grid-2x2" style="gap:2.4mm; margin-bottom:0;">{m_cards}</div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-13", 13, 3, "13", "১৩",
          "Study Habits & Practical Learning Methods", "অধ্যয়ন অভ্যাস ও কার্যকর শেখার কৌশল",
          "13. Study Habits & Learning Methods", "১৩. অধ্যয়ন অভ্যাস ও শেখার কৌশল", render_p13)

    # =========================================================================
    # PAGE 14: BEHAVIORAL REFLECTION & COMMUNICATION STYLE (4 DISTINCT TIPS)
    # =========================================================================
    def render_p14(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "bird_reflection.svg",
            alt="Four Bird Reflection Quartet",
            style="width:100%; max-height:41mm;",
            is_bn=is_bn,
        )
        arch_st = "DRAFT" if is_draft else archetype_data.get("status", "UNASSESSED")
        scores_map = archetype_data.get("scores", {}) if (not is_draft and isinstance(archetype_data.get("scores"), dict)) else {}
        profile_lbl = (
            html_lib.escape(str(archetype_data.get("profile_label", "")))
            if (not is_draft and archetype_data.get("profile_label"))
            else ("প্রশ্নপত্র সম্পন্ন হলে প্রদর্শিত হবে" if is_bn else "Available once questionnaire is submitted")
        )

        bird_cards = ""
        for b_key in ("EAGLE", "OWL", "PEACOCK", "DOVE"):
            meta = BIRD_META[b_key]
            b_copy = DISTINCT_BIRD_TIPS[b_key]
            b_def = ARCHETYPE_DEFINITIONS.get(b_key, {})
            b_name = meta["bn_name"] if is_bn else f"{meta['en_name']} ({meta['en_tag']})"
            b_desc = b_copy["bn_desc"] if is_bn else (b_def.get("summary") or b_copy["en_desc"])
            b_tip = b_copy["bn_tip"] if is_bn else b_copy["en_tip"]
            raw_sc = scores_map.get(b_key.lower())
            if raw_sc is None:
                raw_sc = scores_map.get(b_key)
            if is_draft:
                sc_pill = f"<span class='pill pill-slate'>{'খসড়া (DRAFT)' if is_bn else 'DRAFT'}</span>"
            elif raw_sc is not None:
                sc_pill = f"<span class='pill pill-blue' style='background:{meta['tint']}; color:{meta['color']}; border-color:{meta['color']};'>{fmt_num(f'{float(raw_sc):.1f}%')}</span>"
            else:
                sc_pill = f"<span class='pill pill-muted'>{'অপেক্ষমান' if is_bn else 'Pending'}</span>"
            bird_cards += f"""
            <div class="v34-bird-card" style="border-left:4px solid {meta['color']}; background:{meta['tint']}; padding:2.6mm 3mm;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1mm;">
                    <strong style="color:{meta['color']}; font-size:9.8pt;">{b_name}</strong>
                    {sc_pill}
                </div>
                <div style="font-size:8.8pt; color:#1e293b; margin-bottom:0.9mm; line-height:1.38;">{b_desc}</div>
                <div style="font-size:8.5pt; color:#334155; line-height:1.36;"><strong>{'যোগাযোগ টিপ:' if is_bn else 'Tailored Growth Tip:'}</strong> {b_tip}</div>
            </div>
            """

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-14B" data-canonical-page="14">
            <div class="v3-main">
                {make_header('আচরণগত প্রতিফলন ও যোগাযোগ শৈলী' if is_bn else 'BEHAVIORAL REFLECTION & COMMUNICATION STYLE')}
                <div class="sec-tag">{'পর্ব ৩ • চার-পাখি আচরণগত আত্ম-প্রতিফলন ও যোগাযোগ ধাঁচ' if is_bn else 'PART III • BEHAVIORAL REFLECTION & COMMUNICATION STYLE'}</div>
                <h1 class="page-h1">{'চার-পাখি আচরণগত প্রতিফলন ও শ্রেণিকক্ষে যোগাযোগ শৈলী' if is_bn else 'Four-Bird Behavioral Reflection & Communication Style'}</h1>
                <p class="page-lead">{'শিশুদের নিজের কাজের ধরন ও দলগত যোগাযোগ সহজে বোঝার জন্য একটি বন্ধুত্বপূর্ণ শিক্ষামূলক রূপক (এটি কোনো ক্লিনিক্যাল মনস্তাত্ত্বিক পরীক্ষা নয়)।' if is_bn else 'A student-friendly self-reflection metaphor exploring teamwork, decision-making, and classroom communication habits (informal educational reflection — not a clinical diagnosis).'}</p>

                <div class="provenance-strip">
                    <strong>{'প্রতিফলন স্থিতি (Category D):' if is_bn else 'Reflection Status (Category D):'}</strong> {status_pill_html(arch_st)} &bull;
                    <strong>{'প্রধান সমন্বয়:' if is_bn else 'Profile Highlight:'}</strong> {profile_lbl}
                </div>

                {illus}

                <div class="exec-grid-2x2" style="gap:2.8mm; margin-top:2.4mm; margin-bottom:2.6mm;">{bird_cards}</div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'সব পাখির গুণই আমাদের মাঝে থাকে!' if is_bn else 'Every Student Blends All Four Birds!'}</div>
                    <div style="font-size:8.9pt;">{'কেউই কেবল একটি পাখির মতো নয়। কখনো দ্রুত সিদ্ধান্তে ঈগলের সাহস, কখনো অঙ্কে পেঁচার মনোযোগ, কখনো উপস্থাপনায় ময়ূরের উৎসাহ, আবার কখনো বন্ধুদের সাথে ঘুঘুর শান্ত সহযোগিতা আমাদের এগিয়ে নিয়ে যায়।' if is_bn else 'No student is just one bird! Strong learners borrow Eagle initiative for leadership, Owl precision for problem-solving, Peacock enthusiasm for presentations, and Dove empathy for teamwork.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-14B", 14, 3, "14", "১৪",
          "Behavioral Reflection & Communication Style", "আচরণগত প্রতিফলন ও যোগাযোগ শৈলী",
          "14. Behavioral Reflection & Communication", "১৪. আচরণগত প্রতিফলন ও যোগাযোগ", render_p14)

    # =========================================================================
    # PAGE 15: SUMMARY OF LEARNING SUPPORT GUIDANCE (AGE-ADAPTIVE RHYTHM!)
    # =========================================================================
    def render_p15(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "learning_support.svg",
            alt="Learning Support Weekly Rhythm",
            style="width:100%; max-height:39mm;",
            is_bn=is_bn,
        )
        support_rows = (
            [
                ("সোম – মঙ্গল", "নতুন অধ্যায় ৫ মিনিট চোখ বুলানো + রঙিন কর্নেল নোট তৈরি", age_guide["weekly_blocks"]),
                ("বুধ – বৃহস্পতি", "কঠিন বিষয়ের ২টি সমাধান উদাহরণ অনুশীলন + সক্রিয় পুনরাবৃত্তি কুইজ", "দৈনিক ১৫ মি. অতিরিক্ত চর্চা"),
                ("শুক্রবার", "সহপাঠী বা অভিভাবককে সপ্তাহের সেরা অধ্যায়টি নিজের ভাষায় শেখানো", "টিচ-ব্যাক রিভিউ (১৫–২০ মি.)"),
                ("শনি – রবি", f"হালকা সাপ্তাহিক রিভিশন, শখের প্রজেক্ট, খেলাধুলা ও পর্যাপ্ত ঘুম ({age_guide['sleep_range']})", "সৃজনশীল ও বিশ্রাম সময়"),
            ]
            if is_bn
            else [
                ("Mon – Tue", "5-minute chapter preview scan + visual Cornell notes on new lessons", age_guide["weekly_blocks"]),
                ("Wed – Thu", "2 worked examples on challenging topics + closed-book Active Recall quiz", "15-min daily confidence drill"),
                ("Friday", "Teach-Back session: explain one key concept aloud to a parent or peer", "15–20 min verbal check"),
                ("Sat – Sun", f"Light spaced revision + hands-on hobby project, outdoor play & rest ({age_guide['sleep_range']})", "Creative enrichment & recharge"),
            ]
        )
        s_rows = "".join(
            f"<tr><td style='width:18%;'><strong>{d}</strong></td><td style='width:50%;'>{a}</td><td style='width:32%; color:#0f766e; font-weight:bold;'>{t}</td></tr>"
            for d, a, t in support_rows
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-15S" data-canonical-page="15">
            <div class="v3-main">
                {make_header('শিখন সহায়তা সারসংক্ষেপ' if is_bn else 'SUMMARY OF LEARNING SUPPORT GUIDANCE')}
                <div class="sec-tag">{'পর্ব ৩ • শিখন সহায়তা ও সাপ্তাহিক অধ্যয়ন রূপরেখা' if is_bn else 'PART III • SUMMARY OF LEARNING SUPPORT GUIDANCE'}</div>
                <h1 class="page-h1">{'সমন্বিত শিখন সহায়তা নির্দেশিকা ও সাপ্তাহিক অধ্যয়ন ছন্দ' if is_bn else 'Summary of Learning Support Guidance & Weekly Study Rhythm'}</h1>
                <p class="page-lead">{'শিখন পছন্দ, অধ্যয়ন অভ্যাস ও যোগাযোগের ধরন একত্রিত করে বয়স-উপযোগী ও চাপমুক্ত সাপ্তাহিক রুটিন এবং শ্রেণিকক্ষ সহায়তা চেকলিস্ট।' if is_bn else 'Turns study preferences and habits into a flexible, age-appropriate weekly study rhythm (adapt block lengths to student energy and school workload).'}</p>

                {illus}

                <h2 class="sub-h2">{'১. বয়স-উপযোগী সাপ্তাহিক স্মার্ট-স্টাডি ছন্দ' if is_bn else '1. Age-Adaptive Weekly Smart-Study Rhythm'} <span class="pill pill-slate">{'সাধারণ নমুনা টেমপ্লেট' if is_bn else 'Generic Study Template'}</span> <span class="pill pill-blue">{age_guide['band_label']}</span></h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th>{'দিন' if is_bn else 'Days'}</th>
                            <th>{'প্রধান অধ্যয়ন কার্যক্রম' if is_bn else 'Core Learning Activity'}</th>
                            <th>{'নমনীয় সময়সীমা' if is_bn else 'Flexible Rhythm'}</th>
                        </tr>
                    </thead>
                    <tbody>{s_rows}</tbody>
                </table>

                <h2 class="sub-h2">{'২. শ্রেণিকক্ষ ও বাড়ির দ্রুত সহায়তা চেকলিস্ট' if is_bn else '2. Quick Home & Classroom Support Checklist'}</h2>
                <div class="exec-grid-2x2" style="gap:2.6mm; margin-bottom:2.2mm;">
                    <div class="v34-mini-card">
                        <div style="font-weight:bold; color:#0369a1; font-size:9.2pt; margin-bottom:0.8mm;">{'বাড়ির অধ্যয়ন পরিবেশ' if is_bn else 'Home Study Environment'}</div>
                        <div style="font-size:8.7pt; color:#334155; line-height:1.42;">
                            {'&bull; পড়ার সময় মোবাইল ও টিভি দৃষ্টির বাইরে রাখা।<br/>&bull; প্রতিদিন নির্দিষ্ট সময়ে শুরু ও শেষ করা।<br/>&bull; ' + age_guide['break_tip']
                             if is_bn else
                             '&bull; Keep phones and distracting screens outside study reach.<br/>&bull; Start and finish at a predictable daily anchor time.<br/>&bull; ' + age_guide['break_tip']}
                        </div>
                    </div>
                    <div class="v34-mini-card">
                        <div style="font-weight:bold; color:#0f766e; font-size:9.2pt; margin-bottom:0.8mm;">{'শ্রেণিকক্ষে সক্রিয় অংশগ্রহণ' if is_bn else 'Active Classroom Engagement'}</div>
                        <div style="font-size:8.7pt; color:#334155; line-height:1.42;">
                            {'&bull; প্রতিটি ক্লাসে অন্তত ১টি কৌতূহলী প্রশ্ন খাতায় লেখা।<br/>&bull; ভুল উত্তরকে শেখার ধাপ হিসেবে দেখা ও ভুল-খাতা রাখা।<br/>&bull; পরীক্ষার আগে রাত না জেগে সাপ্তাহিক হালকা রিভিশন করা।'
                             if is_bn else
                             '&bull; Write at least 1 curiosity question during each class.<br/>&bull; Keep an “Error Discovery Log” to learn from mistakes.<br/>&bull; Replace pre-exam cramming with steady weekly reviews.'}
                        </div>
                    </div>
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার দৈনিক পড়ার সময় নির্ধারণ (My Daily Study Anchor)' if is_bn else 'My Daily Study Anchor (Fill Together)'}</span>
                        <span class="pill pill-slate">{'নমনীয় রুটিন' if is_bn else 'Flexible Plan'}</span>
                    </div>
                    <div class="v34-write-line">{'আমার সবচেয়ে মনোযোগী সময়: ____________ &nbsp;&nbsp;|&nbsp;&nbsp; পছন্দের বিরতির কাজ: ________________________' if is_bn else 'My best focus window: ______________ &nbsp;&nbsp;|&nbsp;&nbsp; My favorite screen-free break: _______________________'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-15S", 15, 3, "15", "১৫",
          "Summary of Learning Support Guidance", "শিখন সহায়তা নির্দেশিকা সারসংক্ষেপ",
          "15. Learning Support Guidance Summary", "১৫. শিখন সহায়তা সারসংক্ষেপ", render_p15)

    return descriptors
