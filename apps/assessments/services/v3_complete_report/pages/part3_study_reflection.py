"""
TeacherMitra V3 Complete Report — Part III: Self-Reported Learning, Study Habits
& Behavioral Reflection (Work Package P3-C, Canonical Pages 11–15)
================================================================================
Implements Canonical Pages 11–15:
  - Canonical Page 11 (SEC-09): Questionnaire Overview, Data Provenance & 7-Category Completeness Audit
  - Canonical Page 12 (SEC-10): Seven Study-Preference Dimensions & Modality Comfort Profile
  - Canonical Page 13 (SEC-11A): Study Habits, Environment & Daily Routine Architecture
  - Canonical Page 14 (SEC-11B): Practical Study Methods (Active Recall, Spaced Repetition, Cornell Notes, Worked Examples)
  - Canonical Page 15 (SEC-12): Four-Bird Behavioral Self-Reflection & Communication Habits

SCIENTIFIC & DATA INTEGRITY GUARANTEES:
  - Reuses `ctx["pref_data"]` and `ctx["archetype_data"]` from `evaluate_questionnaire_results()`.
  - Legitimate zero scores (`0.0%`) are displayed explicitly as `0.0%`, never conflated with Pending/Unreported.
  - DRAFT questionnaires suppress all quantitative scores and free-text reflections.
  - Behavioral profiles are framed strictly as informal educational self-reflection, never clinical diagnoses.
"""

import html as html_lib
from typing import Any, Dict, List

from apps.assessments.services.questionnaire_scoring import (
    ARCHETYPE_DEFINITIONS,
    LEARNING_PREFERENCE_DIMENSIONS,
    SCORING_RULES_VERSION,
)
from apps.assessments.services.report_translations import format_localized_date
from apps.assessments.services.v3_complete_report.context_builder import format_user_text
from apps.assessments.services.v3_complete_report.illustrations_p3c_f import (
    _svg_bird_emblem,
    _svg_questionnaire_completeness_bar,
    _svg_study_methods_playbook,
    _svg_weekly_pomodoro_routine,
)


PREF_LABELS_BN = {
    "visual_materials": (
        "দৃশ্যগত উপাদান ও ডায়াগ্রাম",
        "ডায়াগ্রাম, ফ্লোচার্ট, মাইন্ড-ম্যাপ ও রঙিন নোটের মাধ্যমে ধারণা বোঝা।",
        "জটিল অধ্যায়কে রঙিন প্রবাহচিত্র ও চিহ্নিত ডায়াগ্রামে রূপান্তর করুন।",
    ),
    "listening_discussion": (
        "শ্রবণ ও সহপাঠী আলোচনা",
        "মৌখিক ব্যাখ্যা শোনা, প্রশ্নোত্তর ও দলগত আলোচনার মাধ্যমে শেখা।",
        "নতুন পড়া অধ্যায় বন্ধু বা অভিভাবকের সামনে নিজের ভাষায় ব্যাখ্যা করুন।",
    ),
    "reading_writing": (
        "পঠন ও লিখিত সারসংক্ষেপ",
        "পাঠ্যবই পড়া, কর্নেল নোট লেখা এবং লিখিত অনুশীলনের মাধ্যমে শেখা।",
        "প্রতিটি অধ্যায়ের শেষে ২-৩ বাক্যে নিজের ভাষায় লিখিত সারাংশ তৈরি করুন।",
    ),
    "hands_on_demos": (
        "হাতে-কলমে অনুশীলন ও প্রয়োগ",
        "মডেল তৈরি, ল্যাবরেটরি পরীক্ষা এবং বাস্তব প্রদর্শনের মাধ্যমে শেখা।",
        "তাত্ত্বিক সূত্রের সাথে বাস্তব উদাহরণ ও ক্ষুদ্র প্রোটোটাইপ যুক্ত করুন।",
    ),
    "individual_study": (
        "একক ও নিরিবিলি অধ্যয়ন",
        "শান্ত পরিবেশে নিজস্ব গতিতে নিরবচ্ছিন্ন মনোযোগ দিয়ে পড়াশোনা।",
        "নির্দিষ্ট টেবিলে ৪৫ মিনিটের বিক্ষেপহীন পোমোডোরো ব্লকে অধ্যয়ন করুন।",
    ),
    "collaborative_study": (
        "দলগত ও যৌথ অধ্যয়ন",
        "সহপাঠী পাঠচক্র, পারস্পরিক কুইজ ও যৌথ সমস্যা-সমাধান অনুশীলন।",
        "সপ্তাহে ১ দিন ২-৩ জন সহপাঠীর সাথে কুইজ ও ধারণা যাচাই সেশন করুন।",
    ),
    "practice_problem_solving": (
        "কাঠামোবদ্ধ অনুশীলন ও সমস্যা সমাধান",
        "ধাপে ধাপে সমাধান উদাহরণ, অনুশীলনী ও সময়বদ্ধ মডেল টেস্ট চর্চা।",
        "নিয়মিত সময় ধরে অনুশীলনী সমাধান করুন এবং একটি ভুল-বিশ্লেষণ খাতা রাখুন।",
    ),
}

STUDY_HABIT_FIELDS = [
    ("study_schedule", "Daily Study Schedule", "দৈনিক অধ্যয়নের সময়সূচি"),
    ("concentration_environment", "Concentration Environment", "মনোযোগ ও অধ্যয়ন পরিবেশ"),
    ("revision_frequency", "Revision Frequency", "পুনরাবৃত্তির নিয়মিততা"),
    ("note_taking_habits", "Note-Taking Habits", "নোট তৈরির অভ্যাস"),
    ("homework_habits", "Homework & Assignment Routine", "বাড়ির কাজ ও অ্যাসাইনমেন্ট রুটিন"),
    ("exam_prep_habits", "Exam Preparation Approach", "পরীক্ষার প্রস্তুতির ধরন"),
    ("time_management_difficulties", "Time-Management Challenges", "সময় ব্যবস্থাপনার চ্যালেঞ্জ"),
]

BIRD_META = {
    "EAGLE": {
        "en_name": "Eagle",
        "bn_name": "ঈগল (Eagle)",
        "en_tag": "Action-Oriented & Decisive",
        "bn_tag": "লক্ষ্যমুখী ও উদ্যোগী",
        "color": "#b45309",
        "tint": "#fffbeb",
        "bn_desc": "স্পষ্ট লক্ষ্য নির্ধারণ, চ্যালেঞ্জ গ্রহণ এবং স্বাধীনভাবে কাজ সম্পন্ন করতে পছন্দ করে।",
        "bn_tip": "দ্রুত সিদ্ধান্ত নেওয়ার পাশাপাশি দলের সবার মতামত শোনার অভ্যাস গড়ে তুলুন।",
    },
    "OWL": {
        "en_name": "Owl",
        "bn_name": "পেঁচা (Owl)",
        "en_tag": "Analytical & Methodical",
        "bn_tag": "বিশ্লেষণী ও সুশৃঙ্খল",
        "color": "#1d4ed8",
        "tint": "#eff6ff",
        "bn_desc": "তথ্য-প্রমাণ, যুক্তি, সূক্ষ্ম বিশ্লেষণ এবং ধাপে ধাপে প্রস্তুতিকে গুরুত্ব দেয়।",
        "bn_tip": "অতিরিক্ত বিশ্লেষণে আটকে না থেকে সময়মতো প্রথম খসড়া শুরু করার চর্চা করুন।",
    },
    "PEACOCK": {
        "en_name": "Peacock",
        "bn_name": "ময়ূর (Peacock)",
        "en_tag": "Expressive & Enthusiastic",
        "bn_tag": "প্রকাশমুখী ও সৃজনশীল",
        "color": "#7c3aed",
        "tint": "#faf5ff",
        "bn_desc": "আলোচনা, উপস্থাপনা, সৃজনশীল ধারণা বিনিময় এবং দলগত উৎসাহে প্রাণবন্ত থাকে।",
        "bn_tip": "সৃজনশীলতার সাথে দৈনিক চেকলিস্ট ও নিয়মিত অনুশীলনের ভারসাম্য রাখুন।",
    },
    "DOVE": {
        "en_name": "Dove",
        "bn_name": "ঘুঘু (Dove)",
        "en_tag": "Cooperative & Supportive",
        "bn_tag": "সহযোগিতামূলক ও ধীরস্থির",
        "color": "#0f766e",
        "tint": "#f0fdfa",
        "bn_desc": "সহমর্মিতা, মনোযোগী শ্রবণ, দলগত সম্প্রীতি এবং ধারাবাহিক কাজের মাধ্যমে অবদান রাখে।",
        "bn_tip": "দলগত আলোচনায় নিজের গুরুত্বপূর্ণ মতামত আত্মবিশ্বাসের সাথে তুলে ধরার চর্চা করুন।",
    },
}

COMMUNICATION_DIMS = [
    ("teamwork", "Teamwork", "দলগত সহযোগিতা"),
    ("independence", "Independent Work", "স্বাধীনভাবে কাজ"),
    ("decision_making", "Decision Making", "সিদ্ধান্ত গ্রহণ"),
    ("speaking_in_groups", "Speaking in Groups", "দলগত আলোচনায় অংশগ্রহণ"),
    ("response_to_challenges", "Response to Challenges", "চ্যালেঞ্জ মোকাবিলা"),
    ("organization", "Organization", "গোছানো অভ্যাস"),
    ("creativity", "Creativity", "সৃজনশীলতা"),
    ("persistence", "Persistence", "অধ্যবসায়"),
    ("asking_for_help", "Asking for Help", "প্রয়োজনে সহায়তা চাওয়া"),
]


def _dict_has_text(d: Any) -> bool:
    if not isinstance(d, dict):
        return False
    for v in d.values():
        if isinstance(v, str) and v.strip():
            return True
        if isinstance(v, list) and any(str(x).strip() for x in v):
            return True
    return False


def build_part3_study_reflection_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Builds ordered PageDescriptor dicts for Part III (Canonical Pages 11–15, Work Package P3-C).
    """
    is_bn = ctx["is_bn"]
    lang = ctx["lang"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]

    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    pref_data = ctx["pref_data"]
    archetype_data = ctx["archetype_data"]
    mi_data = ctx["mi_data"]
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    is_draft = q_status == "DRAFT"
    has_q = latest_q is not None

    q_personal = (getattr(latest_q, "personal_interests", None) or {}) if (has_q and not is_draft) else {}
    q_study = (getattr(latest_q, "study_habits", None) or {}) if (has_q and not is_draft) else {}
    q_personality = (getattr(latest_q, "personality_reflection", None) or {}) if (has_q and not is_draft) else {}
    q_career = (getattr(latest_q, "career_exploration", None) or {}) if (has_q and not is_draft) else {}
    q_parent = (getattr(latest_q, "parent_observations", None) or {}) if (has_q and not is_draft) else {}
    q_counsellor = (getattr(latest_q, "counsellor_observations", None) or {}) if (has_q and not is_draft) else {}

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # CANONICAL PAGE 11 (SEC-09): QUESTIONNAIRE COMPLETENESS & DATA PROVENANCE
    # =========================================================================
    def _cat_status_text_dict(d: Dict[str, Any], expected_keys: int = 3) -> str:
        if is_draft:
            return "DRAFT"
        if not has_q:
            return "UNASSESSED"
        filled = sum(
            1 for v in d.values()
            if (isinstance(v, str) and v.strip()) or (isinstance(v, list) and len(v) > 0)
        )
        if filled == 0:
            return "UNASSESSED"
        return "COMPLETED" if filled >= expected_keys else "PARTIAL"

    cat_audit = [
        {
            "code": "ক (Cat A)" if is_bn else "Cat A",
            "short_label": "আগ্রহ ও শখ" if is_bn else "Interests",
            "title": "ব্যক্তিগত আগ্রহ ও প্রিয় বিষয়" if is_bn else "Personal Interests & Subjects",
            "status": _cat_status_text_dict(q_personal, 2),
            "invalid": [],
            "note": "প্রিয় ও কঠিন বিষয়, শখ, সহপাঠ্যক্রমিক কার্যক্রম" if is_bn else "Favorite/difficult subjects, hobbies & clubs",
        },
        {
            "code": "খ (Cat B)" if is_bn else "Cat B",
            "short_label": "শিখন পছন্দ" if is_bn else "Preferences",
            "title": "৭-মাত্রার শিখন স্বাচ্ছন্দ্য" if is_bn else "7-Dimension Learning Preferences",
            "status": pref_data.get("status", "UNASSESSED"),
            "invalid": pref_data.get("invalid_items", []) or [],
            "note": (
                f"{fmt_num(pref_data.get('valid_dimensions_count', 0))}/{fmt_num(pref_data.get('total_dimensions', 7))} মাত্রা নথিবদ্ধ"
                if is_bn
                else f"{pref_data.get('valid_dimensions_count', 0)}/{pref_data.get('total_dimensions', 7)} valid dimensions"
            ),
        },
        {
            "code": "গ (Cat C)" if is_bn else "Cat C",
            "short_label": "অধ্যয়ন অভ্যাস" if is_bn else "Study Habits",
            "title": "দৈনিক অধ্যয়ন অভ্যাস ও পরিবেশ" if is_bn else "Study Habits & Daily Routine",
            "status": _cat_status_text_dict(q_study, 3),
            "invalid": [],
            "note": "সময়সূচি, মনোযোগ পরিবেশ, পুনরাবৃত্তি ও পরীক্ষার প্রস্তুতি" if is_bn else "Schedule, focus environment, revision & exam habits",
        },
        {
            "code": "ঘ (Cat D)" if is_bn else "Cat D",
            "short_label": "আচরণ প্রতিফলন" if is_bn else "Reflection",
            "title": "চার-পাখি আচরণগত প্রতিফলন" if is_bn else "Four-Bird Behavioral Reflection",
            "status": archetype_data.get("status", "UNASSESSED"),
            "invalid": archetype_data.get("invalid_items", []) or [],
            "note": "অনানুষ্ঠানিক আত্ম-প্রতিফলন (ক্লিনিক্যাল রোগনির্ণয় নয়)" if is_bn else "Informal self-reflection (non-clinical)",
        },
        {
            "code": "ঙ (MI)" if is_bn else "MI-8",
            "short_label": "৮টি ক্ষেত্র" if is_bn else "8 Domains",
            "title": "৮টি শিক্ষামূলক কার্যক্রমের আগ্রহ" if is_bn else "8 Activity-Interest Domains",
            "status": mi_data.get("status", "UNASSESSED"),
            "invalid": mi_data.get("invalid_items", []) or [],
            "note": (
                f"{fmt_num(mi_data.get('valid_count', 0))}/{fmt_num(mi_data.get('total_domains', 8))} ক্ষেত্র নথিবদ্ধ"
                if is_bn
                else f"{mi_data.get('valid_count', 0)}/{mi_data.get('total_domains', 8)} valid domains"
            ),
        },
        {
            "code": "চ (Cat E)" if is_bn else "Cat E",
            "short_label": "ক্যারিয়ার" if is_bn else "Careers",
            "title": "ক্যারিয়ার অন্বেষণ ও দক্ষতা" if is_bn else "Career Exploration & Skills",
            "status": _cat_status_text_dict(q_career, 2),
            "invalid": [],
            "note": "আগ্রহের ক্ষেত্র, প্রিয় কাজের ধরন ও প্রশ্ন" if is_bn else "Career curiosity, work activities & questions",
        },
        {
            "code": "ছ-জ (F/G)" if is_bn else "Cat F/G",
            "short_label": "অভিভাবক/পরামর্শ" if is_bn else "Family/Staff",
            "title": "অভিভাবক ও কাউন্সেলর পর্যবেক্ষণ" if is_bn else "Guardian & Counsellor Observations",
            "status": "DRAFT" if is_draft else (
                "COMPLETED" if (_dict_has_text(q_parent) and _dict_has_text(q_counsellor)) else (
                    "PARTIAL" if (_dict_has_text(q_parent) or _dict_has_text(q_counsellor)) else "UNASSESSED"
                )
            ),
            "invalid": [],
            "note": "অভ্যন্তরীণ স্টাফ নোট পিডিএফ থেকে সম্পূর্ণ বাদ রাখা হয়েছে" if is_bn else "Internal staff-only notes strictly excluded from PDF",
        },
    ]

    all_invalid = (
        list(pref_data.get("invalid_items", []) or [])
        + list(archetype_data.get("invalid_items", []) or [])
        + list(mi_data.get("invalid_items", []) or [])
    )

    def render_page_11_completeness(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৩ • অধ্যায় ০৯ • প্রশ্নপত্র সম্পন্নতা ও তথ্যের উৎস" if is_bn else "PART III • SECTION 09 • QUESTIONNAIRE COMPLETENESS & PROVENANCE"
        h1 = "প্রশ্নপত্রের কাঠামো, তথ্যের উৎস ও ক্ষেত্রভিত্তিক সম্পন্নতা অডিট" if is_bn else "Self-Report Instrument Architecture & Domain Completeness Audit"
        lead = (
            "শিক্ষার্থীর সকল শিক্ষামূলক প্রোফাইল কেবল যাচাইকৃত প্রশ্নপত্র ও কাউন্সেলিং তথ্য থেকে গঠিত। অনুত্তরিত বা অবৈধ ইনপুট কখনোই কাল্পনিক স্কোরে রূপান্তরিত হয় না।"
            if is_bn
            else "All educational profiles are computed strictly from validated questionnaire inputs. Missing, draft, or out-of-range responses are never replaced with fabricated scores."
        )

        q_completed_dt = (
            format_localized_date(latest_q.completed_at.date(), lang)
            if (has_q and getattr(latest_q, "completed_at", None))
            else ("সম্পন্ন হয়নি" if is_bn else "Not Yet Finalized")
        )
        rows_html = ""
        for item in cat_audit:
            inv_cnt = len(item["invalid"])
            inv_txt = (
                f"<span class='pill pill-red'>{fmt_num(inv_cnt)} {'টি অবৈধ বাতিল' if is_bn else 'invalid excluded'}</span>"
                if inv_cnt > 0
                else ("<span style='color:#15803d; font-size:8.2pt;'>০ (স্বচ্ছ)</span>" if is_bn else "<span style='color:#15803d; font-size:8.2pt;'>0 (Clean)</span>")
            )
            rows_html += f"""
            <tr>
                <td><strong>{item['code']}</strong></td>
                <td><strong>{item['title']}</strong></td>
                <td>{status_pill_html(item['status'])}</td>
                <td>{inv_txt}</td>
                <td>{item['note']}</td>
            </tr>
            """

        draft_or_inv_alert = ""
        if is_draft:
            draft_or_inv_alert = (
                "<div class='provenance-strip' style='background:#f1f5f9; border-left-color:#475569; color:#1e293b;'>"
                "<strong>খসড়া (DRAFT) সুরক্ষা সক্রিয়:</strong> প্রশ্নপত্রটি এখনো খসড়া অবস্থায় থাকায় কোনো সংখ্যাসূচক প্রোফাইল বা স্ব-প্রতিবেদিত স্কোর প্রকাশ করা হয়নি।"
                "</div>"
                if is_bn
                else "<div class='provenance-strip' style='background:#f1f5f9; border-left-color:#475569; color:#1e293b;'>"
                     "<strong>DRAFT Suppression Active:</strong> Because this questionnaire is saved as DRAFT, quantitative profiles and draft reflections remain suppressed until formally submitted."
                     "</div>"
            )
        elif all_invalid:
            draft_or_inv_alert = (
                f"<div class='provenance-strip' style='background:#fef2f2; border-left-color:#dc2626; color:#991b1b;'>"
                f"<strong>ইনপুট যাচাই সতর্কতা:</strong> {fmt_num(len(all_invalid))}টি পরিসীমা-বহির্ভূত বা অবৈধ মান নিরাপদে বাদ দেওয়া হয়েছে এবং অ-নথিবদ্ধ (Unreported) হিসেবে চিহ্নিত করা হয়েছে।"
                f"</div>"
                if is_bn
                else f"<div class='provenance-strip' style='background:#fef2f2; border-left-color:#dc2626; color:#991b1b;'>"
                     f"<strong>Input Validation Audit:</strong> {len(all_invalid)} out-of-range or non-numeric item(s) were safely excluded and marked Unreported rather than coerced."
                     f"</div>"
            )

        return f"""
        <div class="v3-page" id="v3-p3c-page-{page_num:02d}" data-section-id="SEC-09" data-canonical-page="11">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১১' if is_bn else 'CANONICAL PAGE 11'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <div class="provenance-strip">
                    <strong>{'প্রশ্নপত্র ইনভেন্টরি:' if is_bn else 'Instrument:'}</strong> {ctx['q_instrument_label']}
                    &bull; <strong>{'উত্তরদাতা:' if is_bn else 'Respondent:'}</strong> {ctx['q_respondent_label']}
                    &bull; <strong>{'জমার তারিখ:' if is_bn else 'Finalized:'}</strong> {q_completed_dt}
                    &bull; <strong>{'সামগ্রিক স্থিতি:' if is_bn else 'Overall Status:'}</strong> {status_pill_html(q_status)}
                </div>

                {draft_or_inv_alert}

                <h2 class="sub-h2">{'১. সাতটি প্রশ্নপত্র বিভাগের সম্পন্নতা চিত্র' if is_bn else '1. Visual Seven-Category Completeness Audit'}</h2>
                {_svg_questionnaire_completeness_bar(cat_audit, is_bn=is_bn)}

                <h2 class="sub-h2">{'২. ক্ষেত্রভিত্তিক ডেটা যাচাই ও উৎস তালিকা' if is_bn else '2. Category-by-Category Data Provenance & Validation Ledger'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:12%;">{'বিভাগ' if is_bn else 'Code'}</th>
                            <th style="width:27%;">{'প্রশ্নপত্রের ক্ষেত্র' if is_bn else 'Questionnaire Category'}</th>
                            <th style="width:17%;">{'সম্পন্নতা স্থিতি' if is_bn else 'Status'}</th>
                            <th style="width:15%;">{'অবৈধ ইনপুট' if is_bn else 'Invalid Items'}</th>
                            <th style="width:29%;">{'বিবরণ ও সীমাবদ্ধতা' if is_bn else 'Scope & Validation Notes'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'বৈধ শূন্য (০.০%) বনাম অনুত্তরিত তথ্যের পার্থক্য' if is_bn else 'Distinguishing Legitimate Zero (0.0%) vs. Missing or Draft Data'}</div>
                    <div>
                        {'• <strong>বৈধ শূন্য (০.০%):</strong> শিক্ষার্থী যদি কোনো বিষয়ে ০ রেটিং দেয়, তা সুস্পষ্টভাবে ০.০% হিসেবে প্রদর্শিত হয়।<br/>'
                         '• <strong>অনুত্তরিত বা খসড়া (Unassessed / Draft):</strong> অনুত্তরিত প্রশ্ন কখনোই ০% বা ৫০% হিসেবে ধরে নেওয়া হয় না; প্রতিটি অনুপস্থিত ক্ষেত্র স্পষ্টভাবে অপেক্ষমান হিসেবে চিহ্নিত থাকে।'
                         if is_bn else
                         '• <strong>Legitimate Zero (0.0%):</strong> When a student intentionally records a 0 rating, it is preserved accurately as 0.0% without substitution.<br/>'
                         '• <strong>Missing or Draft Inputs:</strong> Unanswered items and unsubmitted DRAFT questionnaires never produce fabricated fallback percentages; they remain explicitly labeled Pending or DRAFT.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-09",
        "canonical_page": "11",
        "part_number": 3,
        "section_number": "০৯" if is_bn else "09",
        "toc_title": "প্রশ্নপত্রের সম্পন্নতা, তথ্যের উৎস ও যাচাই অডিট" if is_bn else "Questionnaire Completeness, Validation & Data Provenance",
        "bookmark_title": "অধ্যায় ৯: প্রশ্নপত্র সম্পন্নতা ও তথ্যের উৎস" if is_bn else "Section 9: Questionnaire Completeness & Provenance",
        "is_continuation": False,
        "render_fn": render_page_11_completeness,
    })

    # =========================================================================
    # CANONICAL PAGE 12 (SEC-10): SEVEN STUDY-PREFERENCE DIMENSIONS
    # =========================================================================
    def render_page_12_preferences(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৩ • অধ্যায় ১০ • সাত-মাত্রার শিখন পছন্দ ও স্বাচ্ছন্দ্য" if is_bn else "PART III • SECTION 10 • SEVEN STUDY-PREFERENCE DIMENSIONS"
        h1 = "সাতটি অধ্যয়ন স্বাচ্ছন্দ্য মাত্রা ও বহু-মাধ্যম শিখন প্রোফাইল" if is_bn else "Seven-Dimension Study Comfort & Multimodal Learning Profile"
        lead = (
            "এই সাতটি মাত্রা দেখায় শিক্ষার্থী বর্তমানে কোন অধ্যয়ন পরিবেশ ও পদ্ধতিতে বেশি স্বাচ্ছন্দ্য বোধ করে। এটি কোনো স্থায়ী 'লার্নিং স্টাইল' নয়; বহু-মাধ্যম চর্চাই সর্বোত্তম ফল দেয়।"
            if is_bn
            else "Maps the student's self-reported study comfort across seven dimensions. Cognitive science confirms these are flexible habits—not fixed biological learning styles—and multimodal study yields the strongest retention."
        )

        dims_scored = pref_data.get("dimensions", {}) if isinstance(pref_data.get("dimensions"), dict) else {}
        bars_html = ""
        dim_colors = ["#1d4ed8", "#0f766e", "#7c3aed", "#b45309", "#0369a1", "#15803d", "#be123c"]

        for idx, (dim_key, meta) in enumerate(LEARNING_PREFERENCE_DIMENSIONS.items()):
            scored = dims_scored.get(dim_key, {}) if isinstance(dims_scored.get(dim_key), dict) else {}
            sc = scored.get("score") if not is_draft else None
            bn_tuple = PREF_LABELS_BN[dim_key]
            d_name = bn_tuple[0] if is_bn else meta["name"]
            d_desc = bn_tuple[1] if is_bn else meta["description"]
            bar_col = dim_colors[idx % len(dim_colors)]

            if sc is not None:
                sc_f = max(0.0, min(100.0, float(sc)))
                w_pct = sc_f
                val_txt = fmt_num(f"{sc_f:.1f}%")
                if sc_f >= 75.0:
                    band_badge = f"<span class='pill pill-green'>{'উচ্চ স্বাচ্ছন্দ্য' if is_bn else 'High Comfort'}</span>"
                elif sc_f >= 50.0:
                    band_badge = f"<span class='pill pill-blue'>{'মাঝারি' if is_bn else 'Moderate'}</span>"
                elif sc_f > 0.0:
                    band_badge = f"<span class='pill pill-amber'>{'নিম্ন' if is_bn else 'Low'}</span>"
                else:
                    band_badge = f"<span class='pill pill-slate'>{'বৈধ শূন্য (০.০%)' if is_bn else 'Zero (0.0%)'}</span>"
            else:
                w_pct = 0.0
                val_txt = "খসড়া" if (is_bn and is_draft) else ("DRAFT" if is_draft else ("অপেক্ষমান" if is_bn else "Pending"))
                bar_col = "#cbd5e1"
                band_badge = f"<span class='pill pill-muted'>{val_txt}</span>"

            bars_html += f"""
            <tr>
                <td><strong>{html_lib.escape(d_name)}</strong><br/><span style="font-size:8pt; color:#475569;">{html_lib.escape(d_desc)}</span></td>
                <td style="vertical-align:middle;">
                    <div class="p3b-bar-track" style="height:3.6mm;">
                        <div class="p3b-bar-fill" style="width:{w_pct:.1f}%; background:{bar_col};"></div>
                    </div>
                </td>
                <td style="text-align:right; vertical-align:middle;"><strong>{val_txt}</strong><br/>{band_badge}</td>
            </tr>
            """

        top_recs = pref_data.get("top_recommendations", []) if not is_draft else []
        if top_recs:
            rec_badge = f"<span class='pill pill-green'>{'শিক্ষার্থীর উত্তরের ভিত্তিতে' if is_bn else 'Personalized from Self-Report'}</span>"
            rec_rows = ""
            for rec in top_recs[:3]:
                dim_label = rec.get("dimension", "")
                strat = rec.get("strategy", "")
                if is_bn:
                    for k, m in LEARNING_PREFERENCE_DIMENSIONS.items():
                        if m["name"] == dim_label:
                            dim_label = PREF_LABELS_BN[k][0]
                            strat = PREF_LABELS_BN[k][2]
                            break
                rec_sc = fmt_num(f"{float(rec.get('score', 0)):.0f}%")
                rec_rows += f"<li><strong>{html_lib.escape(dim_label)} ({rec_sc}):</strong> {html_lib.escape(strat)}</li>"
        else:
            rec_badge = f"<span class='pill pill-slate'>{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Educational Guidance'}</span>"
            rec_rows = (
                "<li><strong>বহু-মাধ্যম সমন্বয়:</strong> পাঠ্যবই পড়ার পাশাপাশি রঙিন ডায়াগ্রাম আঁকা এবং নিজে ব্যাখ্যা বলার অভ্যাস করুন।</li>"
                "<li><strong>সক্রিয় অনুশীলন:</strong> প্রতিটি অধ্যায়ের শেষে ৫টি স্ব-পরীক্ষা প্রশ্ন সমাধান করে ধারণা ঝালাই করুন।</li>"
                if is_bn
                else "<li><strong>Multimodal Pairing:</strong> Combine visual diagrams, spoken explanations, and hands-on practice sets for every core chapter.</li>"
                     "<li><strong>Active Self-Testing:</strong> Close the textbook and solve 5 practice questions after each study session.</li>"
            )

        return f"""
        <div class="v3-page" id="v3-p3c-page-{page_num:02d}" data-section-id="SEC-10" data-canonical-page="12">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১২' if is_bn else 'CANONICAL PAGE 12'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <div class="provenance-strip">
                    <strong>{'উৎস ও রূপান্তর সূত্র:' if is_bn else 'Provenance & Formula:'}</strong>
                    {'শিক্ষার্থীর স্ব-প্রতিবেদন (শিখন পছন্দ)' if is_bn else 'Student Self-Report (Learning Preferences)'}
                    &bull; {status_pill_html(pref_data.get('status', 'UNASSESSED'))}
                    &bull; {'সূত্র: (r / ৫.০) × ১০০% (v১.০)' if is_bn else f'Formula: (r / 5.0) * 100% (v{SCORING_RULES_VERSION})'}
                </div>

                <h2 class="sub-h2">{'১. সাত-মাত্রার অধ্যয়ন স্বাচ্ছন্দ্য চার্ট' if is_bn else '1. Seven-Dimension Study Comfort Chart'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:49%;">{'অধ্যয়ন স্বাচ্ছন্দ্য মাত্রা ও বিবরণ' if is_bn else 'Study Comfort Dimension & Description'}</th>
                            <th style="width:31%;">{'তুলনামূলক স্তর (০–১০০%)' if is_bn else 'Relative Comfort Bar (0–100%)'}</th>
                            <th style="width:20%; text-align:right;">{'স্কোর ও স্থিতি' if is_bn else 'Score & Band'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {bars_html}
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. প্রস্তাবিত অধ্যয়ন কৌশল' if is_bn else '2. Recommended Study Strategies'} {rec_badge}</h2>
                <div class="scope-card" style="margin-bottom:0;">
                    <ul style="margin:0; padding-left:4.5mm; font-size:8.9pt;">
                        {rec_rows}
                    </ul>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-10",
        "canonical_page": "12",
        "part_number": 3,
        "section_number": "১০" if is_bn else "10",
        "toc_title": "সাত-মাত্রার শিখন পছন্দ ও বহু-মাধ্যম অধ্যয়ন প্রোফাইল" if is_bn else "Seven-Dimension Study Preferences & Multimodal Profile",
        "bookmark_title": "অধ্যায় ১০: সাত-মাত্রার শিখন পছন্দ" if is_bn else "Section 10: Seven Study-Preference Dimensions",
        "is_continuation": False,
        "render_fn": render_page_12_preferences,
    })

    # =========================================================================
    # CANONICAL PAGE 13 (SEC-11A): STUDY HABITS & DAILY ROUTINE
    # =========================================================================
    def render_page_13_study_habits(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৩ • অধ্যায় ১১-ক • অধ্যয়ন অভ্যাস ও দৈনিক রুটিন" if is_bn else "PART III • SECTION 11A • STUDY HABITS & DAILY ROUTINE"
        h1 = "বর্তমান অধ্যয়ন অভ্যাস, পরিবেশ ও দৈনিক রুটিন কাঠামো" if is_bn else "Reported Study Habits, Focus Environment & Daily Routine"
        lead = (
            "শিক্ষার্থীর বর্তমান পড়ার সময়সূচি, মনোযোগের পরিবেশ, পুনরাবৃত্তি এবং পরীক্ষার প্রস্তুতির অভ্যাসগুলোকে একটি বাস্তবসম্মত দৈনিক ছন্দের সাথে সমন্বয় করা হয়েছে।"
            if is_bn
            else "Reviews the student's reported study schedule, concentration environment, revision habits, and exam preparation alongside a sustainable daily Pomodoro and spaced-revision rhythm."
        )

        rows_html = ""
        for field_key, en_lbl, bn_lbl in STUDY_HABIT_FIELDS:
            raw_v = str(q_study.get(field_key, "") or "").strip()
            if is_draft:
                val_html = (
                    "<span style='color:#64748b; font-style:italic;'>খসড়া (DRAFT) — চূড়ান্ত জমা অপেক্ষমান</span>"
                    if is_bn else "<span style='color:#64748b; font-style:italic;'>DRAFT — suppressed pending final submission</span>"
                )
            elif not raw_v:
                val_html = (
                    "<span style='color:#64748b; font-style:italic;'>নথিভুক্ত করা হয়নি (অপেক্ষমান)</span>"
                    if is_bn else "<span style='color:#64748b; font-style:italic;'>Not recorded yet (Pending intake)</span>"
                )
            else:
                val_html = format_user_text(
                    raw_v,
                    is_bn=is_bn,
                    approved_map=approved_translations,
                    lookup_keys=(field_key, raw_v),
                    field_name=field_key,
                )
            rows_html += f"""
            <tr>
                <td style="width:32%;"><strong>{bn_lbl if is_bn else en_lbl}</strong></td>
                <td style="width:68%;">{val_html}</td>
            </tr>
            """

        return f"""
        <div class="v3-page" id="v3-p3c-page-{page_num:02d}" data-section-id="SEC-11A" data-canonical-page="13">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১৩' if is_bn else 'CANONICAL PAGE 13'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. শিক্ষার্থীর নথিবদ্ধ অধ্যয়ন অভ্যাস (Category C)' if is_bn else '1. Recorded Study Habit Diagnostic Ledger (Category C)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:32%;">{'অভ্যাসের ক্ষেত্র' if is_bn else 'Study Habit Dimension'}</th>
                            <th style="width:68%;">{'নথিবদ্ধ বিবরণ (শিক্ষার্থীর উত্তর)' if is_bn else 'Recorded Student Response'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. আদর্শ দৈনিক ও সাপ্তাহিক অধ্যয়ন ছন্দ (সাধারণ শিক্ষামূলক কাঠামো)' if is_bn else '2. Weekly Spaced-Repetition & Pomodoro Routine (Educational Framework)'}</h2>
                {_svg_weekly_pomodoro_routine(is_bn=is_bn)}

                <div class="scope-card" style="margin-top:2mm; margin-bottom:0;">
                    <div class="scope-card-title">{'মনোযোগ সুরক্ষা ও পরিবেশগত পরামর্শ' if is_bn else 'Focus Hygiene & Environment Checklist'}</div>
                    <div>
                        {'• পড়ার সময় মোবাইল ফোন অন্য কক্ষে বা নীরব মোডে রাখুন।<br/>'
                         '• কঠিন বিষয় দিয়ে প্রথম ৪৫ মিনিটের ব্লক শুরু করুন এবং প্রতি ব্লকের পর ১০ মিনিট স্ক্রিনমুক্ত বিরতি নিন।'
                         if is_bn else
                         '• Keep phones and social notifications outside the study desk during 45-minute focus blocks.<br/>'
                         '• Tackle the most demanding subject first while mental energy is highest, followed by a 10-minute screen-free movement break.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-11A",
        "canonical_page": "13",
        "part_number": 3,
        "section_number": "১১-ক" if is_bn else "11A",
        "toc_title": "অধ্যয়ন অভ্যাস, মনোযোগ পরিবেশ ও দৈনিক রুটিন" if is_bn else "Study Habits, Concentration Environment & Daily Routine",
        "bookmark_title": "অধ্যায় ১১-ক: অধ্যয়ন অভ্যাস ও দৈনিক রুটিন" if is_bn else "Section 11A: Study Habits & Daily Routine",
        "is_continuation": False,
        "render_fn": render_page_13_study_habits,
    })

    # =========================================================================
    # CANONICAL PAGE 14 (SEC-11B): PRACTICAL STUDY METHODS TOOLKIT
    # =========================================================================
    def render_page_14_study_methods(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৩ • অধ্যায় ১১-খ • ব্যবহারিক অধ্যয়ন কৌশল টুলকিট" if is_bn else "PART III • SECTION 11B • PRACTICAL STUDY METHODS TOOLKIT"
        h1 = "বিজ্ঞানসম্মত চারটি অধ্যয়ন কৌশল: সক্রিয় পুনরাবৃত্তি, কর্নেল নোট ও সমাধান উদাহরণ" if is_bn else "Practical Study Methods: Active Recall, Spaced Repetition, Cornell Notes & Worked Examples"
        lead = (
            "কেবল বারবার পাঠ্যবই রিডিং পড়ার পরিবর্তে প্রমাণিত চারটি সক্রিয় কৌশল অনুসরণ করলে দীর্ঘমেয়াদী স্মৃতিশক্তি ও পরীক্ষার আত্মবিশ্বাস দ্রুত বৃদ্ধি পায়।"
            if is_bn
            else "Passive re-reading creates an illusion of mastery. These four evidence-based study methods strengthen long-term memory, problem-solving accuracy, and exam confidence across all school subjects."
        )

        methods = (
            [
                ("১. সক্রিয় পুনরাবৃত্তি (Active Recall)", "অধ্যায় পড়ার পর বই বন্ধ করে একটি সাদা কাগজে মূল ধারণা, সংজ্ঞা বা সূত্রগুলো নিজে মনে করে লিখুন। এরপর বইয়ের সাথে মিলিয়ে বাদ পড়া অংশ চিহ্নিত করুন।", "#1d4ed8"),
                ("২. ব্যবধানভিত্তিক পুনরাবৃত্তি (Spaced Repetition)", "একই দিনে বারবার না পড়ে ১ম দিন, ৩য় দিন, ৭ম দিন এবং ২১তম দিনে সংক্ষেপে অধ্যায়টি পুনরায় ঝালাই করুন—এতে ভুলে যাওয়ার হার কমে।", "#0f766e"),
                ("৩. কর্নেল নোট পদ্ধতি (Cornell Notes)", "খাতার পৃষ্ঠাকে ৩ ভাগে ভাগ করুন: বামে মূল প্রশ্ন/সূত্র, ডানে ক্লাস নোট এবং নিচে ২ লাইনে নিজের ভাষায় অধ্যায়ের সারাংশ।", "#7c3aed"),
                ("৪. সমাধান উদাহরণ ও ভুল খাতা (Worked Examples)", "গণিত বা বিজ্ঞানের একটি সমাধানকৃত উদাহরণ ধাপে ধাপে বুঝুন, তারপর না দেখে অনুরূপ সমস্যা সমাধান করুন এবং যেকোনো ভুলের কারণ একটি আলাদা খাতায় লিখুন।", "#b45309"),
            ]
            if is_bn
            else [
                ("1. Active Recall (Self-Testing)", "After reading a section, close the textbook and write down key definitions, steps, or diagrams from memory. Check against the book and review only the gaps.", "#1d4ed8"),
                ("2. Spaced Repetition (1-3-7-21 Loop)", "Instead of cramming before exams, revisit short recall cues on Day 1, Day 3, Day 7, and Day 21 to consolidate memory efficiently.", "#0f766e"),
                ("3. Cornell Note-Taking System", "Divide each notebook page into three zones: left Cue column for self-test questions, right Notes column for class ideas, and a 2-line Summary at the bottom.", "#7c3aed"),
                ("4. Worked Examples & Error Notebook", "Study a solved problem step by step, immediately solve a paired practice problem solo, and log any slip in an Error-Reflection Notebook.", "#b45309"),
            ]
        )

        cards_html = ""
        for m_title, m_body, m_col in methods:
            cards_html += f"""
            <div class="exec-card" style="border-left:4px solid {m_col};">
                <div class="exec-card-hdr" style="color:{m_col};">{m_title}</div>
                <div style="font-size:8.9pt; color:#1e293b;">{m_body}</div>
            </div>
            """

        return f"""
        <div class="v3-page" id="v3-p3c-page-{page_num:02d}" data-section-id="SEC-11B" data-canonical-page="14">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১৪' if is_bn else 'CANONICAL PAGE 14'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. চিত্রভিত্তিক অধ্যয়ন কৌশল গাইড' if is_bn else '1. Visual Student Study Playbook'}</h2>
                {_svg_study_methods_playbook(is_bn=is_bn)}

                <h2 class="sub-h2">{'২. চারটি প্রমাণিত কৌশলের প্রয়োগ পদ্ধতি' if is_bn else '2. Step-by-Step Application Across Subjects'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Evidence-Based Toolkit'}</span></h2>
                <div class="exec-grid-2x2">
                    {cards_html}
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'বিষয়ভিত্তিক দ্রুত প্রয়োগ' if is_bn else 'Quick Subject Pairing Guide'}</div>
                    <div>
                        {'• <strong>গণিত ও পদার্থবিজ্ঞান:</strong> সমাধান উদাহরণ (Worked Examples) + ভুল-বিশ্লেষণ খাতা।<br/>'
                         '• <strong>জীববিজ্ঞান, ইতিহাস ও সাহিত্য:</strong> কর্নেল নোট (Cornell Notes) + ১-৩-৭-২১ সক্রিয় পুনরাবৃত্তি।'
                         if is_bn else
                         '• <strong>Mathematics & Physics:</strong> Worked Examples + Error-Reflection Notebook + timed problem sprints.<br/>'
                         '• <strong>Biology, History & Literature:</strong> Cornell Notes + 1-3-7-21 Spaced Active Recall + peer explanation.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-11B",
        "canonical_page": "14",
        "part_number": 3,
        "section_number": "১১-খ" if is_bn else "11B",
        "toc_title": "ব্যবহারিক অধ্যয়ন কৌশল: সক্রিয় পুনরাবৃত্তি, কর্নেল নোট ও সমাধান উদাহরণ" if is_bn else "Practical Study Methods: Active Recall, Spaced Repetition, Cornell Notes & Worked Examples",
        "bookmark_title": "অধ্যায় ১১-খ: ব্যবহারিক অধ্যয়ন কৌশল" if is_bn else "Section 11B: Practical Study Methods Toolkit",
        "is_continuation": False,
        "render_fn": render_page_14_study_methods,
    })

    # =========================================================================
    # CANONICAL PAGE 15 (SEC-12): FOUR-BIRD BEHAVIORAL SELF-REFLECTION
    # =========================================================================
    def render_page_15_behavioral(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৩ • অধ্যায় ১২ • চার-পাখি আচরণগত প্রতিফলন ও যোগাযোগ" if is_bn else "PART III • SECTION 12 • BEHAVIORAL SELF-REFLECTION & COMMUNICATION"
        h1 = "চার-পাখি আচরণগত আত্ম-প্রতিফলন এবং যোগাযোগ ও কর্ম-অভ্যাস" if is_bn else "Four-Bird Behavioral Self-Reflection & Communication Habits"
        lead = (
            "চার-পাখি কাঠামোটি শিক্ষার্থীদের নিজস্ব যোগাযোগ ও দলগত কাজের অভ্যাস বোঝার একটি সহজ শিক্ষামূলক মাধ্যম—এটি কোনো মনস্তাত্ত্বিক রোগনির্ণয় বা স্থায়ী ব্যক্তিত্বের ছাঁচ নয়।"
            if is_bn
            else "The Four-Bird framework is an informal educational self-reflection tool for exploring teamwork and communication habits—never a clinical personality diagnosis, fixed trait, or fingerprint-derived label."
        )

        arch_status = archetype_data.get("status", "UNASSESSED")
        b_scores = archetype_data.get("scores") if (not is_draft and isinstance(archetype_data.get("scores"), dict)) else None
        primary_b = archetype_data.get("primary") if not is_draft else None
        secondary_b = archetype_data.get("secondary") if not is_draft else None

        bird_cards_html = ""
        for b_key in ("EAGLE", "OWL", "PEACOCK", "DOVE"):
            bm = BIRD_META[b_key]
            adef = ARCHETYPE_DEFINITIONS[b_key]
            title_s = bm["bn_name"] if is_bn else bm["en_name"]
            sub_s = bm["bn_tag"] if is_bn else bm["en_tag"]
            desc_s = bm["bn_desc"] if is_bn else adef["description"]
            tip_s = bm["bn_tip"] if is_bn else adef["growth_areas"][0]

            if b_scores is not None and b_key in b_scores:
                sc_val = float(b_scores[b_key])
                sc_badge = f"<span class='pill pill-blue'>{fmt_num(f'{sc_val:.1f}%')}</span>"
                w_pct = max(0.0, min(100.0, sc_val))
            elif is_draft:
                sc_badge = f"<span class='pill pill-slate'>{'খসড়া' if is_bn else 'DRAFT'}</span>"
                w_pct = 0.0
            else:
                sc_badge = f"<span class='pill pill-muted'>{'অপেক্ষমান' if is_bn else 'Pending'}</span>"
                w_pct = 0.0

            role_tag = ""
            if primary_b == b_key:
                role_tag = f" <span class='pill pill-green'>{'প্রধান' if is_bn else 'Primary'}</span>"
            elif secondary_b == b_key:
                role_tag = f" <span class='pill pill-amber'>{'সহায়ক' if is_bn else 'Secondary'}</span>"

            bird_cards_html += f"""
            <div class="exec-card" style="border-color:{bm['color']}; background:{bm['tint']}; padding:2mm 2.6mm;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1mm;">
                    <div style="display:flex; align-items:center; gap:2mm;">
                        {_svg_bird_emblem(b_key)}
                        <div>
                            <div style="font-weight:bold; color:{bm['color']}; font-size:9.6pt;">{title_s}{role_tag}</div>
                            <div style="font-size:7.9pt; color:#475569;">{sub_s}</div>
                        </div>
                    </div>
                    <div>{sc_badge}</div>
                </div>
                <div class="p3b-bar-track" style="height:2.6mm; margin-bottom:1.1mm; background:#e2e8f0;">
                    <div class="p3b-bar-fill" style="width:{w_pct:.1f}%; background:{bm['color']};"></div>
                </div>
                <div style="font-size:8.3pt; color:#1e293b; margin-bottom:0.6mm;">{desc_s}</div>
                <div style="font-size:8pt; color:#334155;"><strong>{'উন্নয়ন টিপস:' if is_bn else 'Growth Tip:'}</strong> {html_lib.escape(tip_s)}</div>
            </div>
            """

        # 9 Communication & Working-Style Dimensions
        comm_cells = ""
        for c_key, c_en, c_bn in COMMUNICATION_DIMS:
            raw_v = str(q_personality.get(c_key, "") or "").strip()
            if is_draft:
                c_val = "<span style='color:#64748b;'>খসড়া</span>" if is_bn else "<span style='color:#64748b;'>DRAFT</span>"
            elif not raw_v:
                c_val = "<span style='color:#64748b;'>অপেক্ষমান</span>" if is_bn else "<span style='color:#64748b;'>Pending</span>"
            else:
                c_val = format_user_text(
                    raw_v,
                    is_bn=is_bn,
                    approved_map=approved_translations,
                    lookup_keys=(c_key, raw_v),
                    field_name=c_key,
                )
            comm_cells += f"""
            <div style="border:1px solid #cbd5e1; border-radius:5px; padding:1.1mm 1.8mm; background:#f8fafc; font-size:8.2pt;">
                <div style="font-weight:bold; color:#1e3a8a; font-size:8.1pt;">{c_bn if is_bn else c_en}</div>
                <div style="color:#0f172a;">{c_val}</div>
            </div>
            """

        prof_summary = (
            archetype_data.get("profile_label", "Unassessed")
            if not is_draft
            else ("খসড়া — চূড়ান্ত জমা অপেক্ষমান" if is_bn else "DRAFT — Suppressed Until Submitted")
        )

        return f"""
        <div class="v3-page" id="v3-p3c-page-{page_num:02d}" data-section-id="SEC-12" data-canonical-page="15">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১৫' if is_bn else 'CANONICAL PAGE 15'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <div class="provenance-strip">
                    <strong>{'ফলাফল সারাংশ:' if is_bn else 'Reflection Summary:'}</strong> {html_lib.escape(str(prof_summary))}
                    &bull; {status_pill_html(arch_status)}
                    &bull; {'উৎস: স্ব-প্রতিবেদিত প্রশ্নপত্র (আঙুলের ছাপ থেকে নয়)' if is_bn else 'Source: Student Self-Report (Never Fingerprint-Derived)'}
                </div>

                <h2 class="sub-h2">{'১. চার-পাখি আচরণগত প্রতিফলন প্রোফাইল' if is_bn else '1. Four-Bird Behavioral Self-Reflection Cards'}</h2>
                <div class="exec-grid-2x2" style="gap:2mm; margin-bottom:2mm;">
                    {bird_cards_html}
                </div>

                <h2 class="sub-h2">{'২. নয়টি যোগাযোগ ও কর্ম-অভ্যাস মাত্রা' if is_bn else '2. Nine Communication & Working-Style Dimensions'}</h2>
                <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:1.5mm; margin-bottom:1.8mm;">
                    {comm_cells}
                </div>

                <div class="scope-card" style="padding:1.6mm 2.8mm; margin-bottom:0; font-size:8.3pt;">
                    {'<strong>অ-ক্লিনিক্যাল সীমানা:</strong> এই আচরণগত প্রতিফলন কোনো মনস্তাত্ত্বিক বা ক্লিনিক্যাল রোগনির্ণয় নয়। শিক্ষার্থীর বয়স, পরিবেশ ও অভিজ্ঞতার সাথে যোগাযোগের অভ্যাস স্বাভাবিকভাবেই বিকশিত হয়।'
                     if is_bn else
                     '<strong>Non-Clinical Boundary:</strong> This behavioral reflection is an informal educational conversation starter—not a psychological diagnosis or fixed personality label. Communication habits evolve naturally with practice.'}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-12",
        "canonical_page": "15",
        "part_number": 3,
        "section_number": "১২" if is_bn else "12",
        "toc_title": "চার-পাখি আচরণগত প্রতিফলন ও যোগাযোগ অভ্যাস" if is_bn else "Four-Bird Behavioral Reflection & Communication Habits",
        "bookmark_title": "অধ্যায় ১২: আচরণগত প্রতিফলন ও যোগাযোগ" if is_bn else "Section 12: Behavioral Reflection & Communication",
        "is_continuation": False,
        "render_fn": render_page_15_behavioral,
    })

    return descriptors
