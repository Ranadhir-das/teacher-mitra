"""
TeacherMitra V3 Complete Report — Part V: Academic Pathways & Career-Family Exploration
(Work Package P3-D, Canonical Pages 22–25)
=======================================================================================
Implements Canonical Pages 22–25:
  - Canonical Page 22 (SEC-15): Favorite & Difficult School Subjects, Bridge Strategy & Academic Stream Roadmap
  - Canonical Page 23 (SEC-16): Five Career Families Overview & Transparent Rule-Based Alignment Matrix
  - Canonical Page 24 (SEC-17A): Exploratory Career Pathways — Families 1 & 2 (STEM/Computing & Healthcare/Bio)
  - Canonical Page 25 (SEC-17B): Exploratory Career Pathways — Families 3, 4 & 5 + Subject-to-Skill Guidance

REQUIREMENTS:
  - Recommendations reflect actual student responses when personalized; generic educational ideas are explicitly labeled.
  - Strictly avoids predictive career rankings or deterministic career destiny claims.
  - Displays matched keywords and transparent alignment rules (`>=2` matches = High Alignment, `1` = Moderate, `0` = Exploratory).
  - Age-appropriate, project-based exploration guidance.
"""

import html as html_lib
from typing import Any, Dict, List

from apps.assessments.services.questionnaire_scoring import SCORING_RULES_VERSION
from apps.assessments.services.v3_complete_report.context_builder import format_user_text
from apps.assessments.services.v3_complete_report.illustrations_p3c_f import (
    _svg_academic_stream_roadmap,
    _svg_career_stepping_stones,
)


CAREER_FAMILY_META_EXT = {
    "tech_computing": {
        "bn_title": "প্রযুক্তি, প্রকৌশল ও কম্পিউটিং",
        "bn_desc": "কাঠামোগত সমস্যা সমাধান, অ্যালগরিদম, সফটওয়্যার ডিজাইন ও প্রকৌশল সিস্টেমে আগ্রহী শিক্ষার্থীদের জন্য।",
        "bn_subjects": "গণিত, পদার্থবিজ্ঞান, কম্পিউটার সায়েন্স, পরিসংখ্যান",
        "bn_skills": "অ্যালগরিদমিক চিন্তা, প্রোগ্রামিং, ডেটা বিশ্লেষণ, সিস্টেম ডিজাইন",
        "en_project": "Build a Scratch/Python quiz app, wire a simple Arduino weather sensor, or automate a school timetable spreadsheet.",
        "bn_project": "Scratch/Python দিয়ে একটি কুইজ অ্যাপ তৈরি, সহজ Arduino সেন্সর সার্কিট বানানো, বা স্কুল রুটিনের স্প্রেডশিট তৈরি।",
        "bn_qs": [
            "কোনো কোড বা যন্ত্রের ত্রুটি খুঁজে বের করে ঠিক করতে কি তোমার ভালো লাগে?",
            "নিজের হাতে ছোট অ্যাপ বা ডিজিটাল প্রজেক্ট তৈরি করতে কি উৎসাহ পাও?",
        ],
        "color": "#1d4ed8",
        "tint": "#eff6ff",
    },
    "healthcare_biotech": {
        "bn_title": "স্বাস্থ্যসেবা, জীববিজ্ঞান ও জৈবপ্রযুক্তি",
        "bn_desc": "জীবন্ত প্রাণীর গঠন, মানবদেহের ক্রিয়া, ল্যাবরেটরি অনুসন্ধান ও স্বাস্থ্যসেবায় আগ্রহী শিক্ষার্থীদের জন্য।",
        "bn_subjects": "জীববিজ্ঞান, রসায়ন, পদার্থবিজ্ঞান, গণিত",
        "bn_skills": "বৈজ্ঞানিক পর্যবেক্ষণ, ল্যাবরেটরি সূক্ষ্মতা, জৈবিক মডেলিং, সহমর্মিতা",
        "en_project": "Maintain a local plant/biodiversity log, build a 3D cell or heart diagram model, or investigate nutrition labels scientifically.",
        "bn_project": "স্থানীয় উদ্ভিদ ও জীববৈচিত্র্যের নোটবুক তৈরি, কোষ বা হৃদপিণ্ডের ত্রিমাত্রিক মডেল বানানো, বা খাদ্যের পুষ্টিমান পর্যালোচনা।",
        "bn_qs": [
            "জীববিজ্ঞান ও মানবদেহের কার্যপ্রণালি জানতে কি তোমার গভীর কৌতূহল হয়?",
            "বিজ্ঞান ও গবেষণার মাধ্যমে মানুষের স্বাস্থ্য ও পরিবেশের উন্নতিতে কাজ করতে চাও?",
        ],
        "color": "#0f766e",
        "tint": "#f0fdfa",
    },
    "economics_analytics": {
        "bn_title": "বিশ্লেষণ, অর্থনীতি ও কৌশলগত ব্যবস্থাপনা",
        "bn_desc": "ডেটা-ভিত্তিক সিদ্ধান্ত গ্রহণ, বাজার ও অর্থনীতি, আর্থিক পরিকল্পনা এবং সাংগঠনিক কৌশলে আগ্রহীদের জন্য।",
        "bn_subjects": "অর্থনীতি, ফলিত গণিত, হিসাববিজ্ঞান, পরিসংখ্যান",
        "bn_skills": "সংখ্যাগত বিশ্লেষণ, কৌশলগত যোগাযোগ, বাজেট পরিকল্পনা, বাজার গবেষণা",
        "en_project": "Plan a mock budget for a school science fair, chart household electricity savings, or analyze sports statistics.",
        "bn_project": "স্কুল বিজ্ঞান মেলার নমুনা বাজেট তৈরি, বিদ্যুৎ সাশ্রয়ের ডেটা চার্ট বানানো, বা খেলাধুলার পরিসংখ্যান বিশ্লেষণ।",
        "bn_qs": [
            "চার্ট ও পরিসংখ্যান থেকে অর্থপূর্ণ সিদ্ধান্ত খুঁজে বের করতে কি ভালো লাগে?",
            "দল বা ইভেন্টের পরিকল্পনা ও বাজেট সাজাতে কি আগ্রহ পাও?",
        ],
        "color": "#7c3aed",
        "tint": "#faf5ff",
    },
    "design_media": {
        "bn_title": "ডিজাইন, মিডিয়া ও সৃজনশীল চারুকলা",
        "bn_desc": "দৃশ্যগত গল্প বলা, স্থাপত্য ও স্থানিক নকশা, গ্রাফিক ডিজাইন এবং মানব-কেন্দ্রিক সৃজনশীলতায় আগ্রহীদের জন্য।",
        "bn_subjects": "চারুকলা, ভিজ্যুয়াল কমিউনিকেশন, মনোবিজ্ঞান, ডিজাইন থিংকিং",
        "bn_skills": "ভিজ্যুয়াল প্রোটোটাইপিং, গল্প বলার দক্ষতা, নান্দনিক বিন্যাস, ব্যবহারকারী সহমর্মিতা",
        "en_project": "Design an illustrated school magazine spread, storyboard a 2-minute educational video, or sketch a green classroom layout.",
        "bn_project": "স্কুল ম্যাগাজিনের রঙিন পাতা নকশা করা, ২ মিনিটের শিক্ষামূলক ভিডিওর স্টোরিবোর্ড আঁকা, বা আদর্শ শ্রেণিকক্ষের নকশা তৈরি।",
        "bn_qs": [
            "পোস্টার, স্থাপত্য বা দৃশ্যগত বিন্যাস কল্পনা করতে কি তোমার আনন্দ লাগে?",
            "সৃজনশীল খসড়া তৈরি ও তা পরিমার্জন করতে কি আগ্রহ বোধ করো?",
        ],
        "color": "#b45309",
        "tint": "#fffbeb",
    },
    "social_policy": {
        "bn_title": "শিক্ষা, সমাজবিজ্ঞান ও জননীতি",
        "bn_desc": "শিক্ষাদান, আইন, ইতিহাস, মনোবিজ্ঞান, নাগরিক অধিকার এবং সামাজিক কল্যাণে আগ্রহী শিক্ষার্থীদের জন্য।",
        "bn_subjects": "রাষ্ট্রবিজ্ঞান, ইতিহাস, মনোবিজ্ঞান, সমাজবিজ্ঞান, আইন",
        "bn_skills": "সমালোচনামূলক পাঠ বিশ্লেষণ, বিতর্ক ও উপস্থাপনা, নৈতিক যুক্তি, সামাজিক সহমর্মিতা",
        "en_project": "Lead a school debate club motion, interview community elders for a local history zine, or tutor a younger peer weekly.",
        "bn_project": "স্কুল বিতর্ক ক্লাবে অংশগ্রহণ, স্থানীয় ইতিহাস নিয়ে ক্ষুদ্র সংকলন তৈরি, বা ছোট শ্রেণির শিক্ষার্থীকে সপ্তাহে ১ দিন পড়ানো।",
        "bn_qs": [
            "সামাজিক ন্যায়বিচার, শিক্ষা বা আইনি যুক্তি নিয়ে ভাবতে কি তোমার ভালো লাগে?",
            "ভিন্ন মতামত শুনে বিতর্ক বা আলোচনার মাধ্যমে সমাধানে পৌঁছাতে কি পছন্দ করো?",
        ],
        "color": "#15803d",
        "tint": "#f0fdf4",
    },
}


def build_part5_academic_careers_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Builds ordered PageDescriptor dicts for Part V (Canonical Pages 22–25, Work Package P3-D).
    """
    is_bn = ctx["is_bn"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]

    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    is_draft = q_status == "DRAFT"
    career_matches = ctx["career_matches"] or []
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    pi_raw = (getattr(latest_q, "personal_interests", None) or {}) if (latest_q and not is_draft) else {}
    ce_raw = (getattr(latest_q, "career_exploration", None) or {}) if (latest_q and not is_draft) else {}

    def _fmt_field(raw_val: Any, key_name: str) -> str:
        if is_draft:
            return (
                "<span style='color:#64748b; font-style:italic;'>খসড়া (DRAFT) — চূড়ান্ত জমা অপেক্ষমান</span>"
                if is_bn else "<span style='color:#64748b; font-style:italic;'>DRAFT — suppressed pending final submission</span>"
            )
        if isinstance(raw_val, list):
            s = ", ".join(str(x).strip() for x in raw_val if str(x).strip())
        else:
            s = str(raw_val or "").strip()
        if not s:
            return (
                "<span style='color:#64748b; font-style:italic;'>নথিভুক্ত করা হয়নি (অপেক্ষমান)</span>"
                if is_bn else "<span style='color:#64748b; font-style:italic;'>Not recorded yet (Pending intake)</span>"
            )
        return format_user_text(
            s,
            is_bn=is_bn,
            approved_map=approved_translations,
            lookup_keys=(key_name, s),
            field_name=key_name,
        )

    def _match_pill(level: str) -> str:
        lv = str(level or "Unassessed")
        if is_draft:
            return f"<span class='pill pill-slate'>{'খসড়া (DRAFT)' if is_bn else 'DRAFT'}</span>"
        if lv == "High Alignment":
            return f"<span class='pill pill-green'>{'উচ্চ আগ্রহ সামঞ্জস্য' if is_bn else 'High Alignment (Personalized)'}</span>"
        if lv == "Moderate Alignment":
            return f"<span class='pill pill-blue'>{'মাঝারি আগ্রহ সামঞ্জস্য' if is_bn else 'Moderate Alignment (Personalized)'}</span>"
        if lv == "Exploratory":
            return f"<span class='pill pill-amber'>{'অন্বেষণমূলক (সাধারণ প্রস্তাবনা)' if is_bn else 'Exploratory (Generic Suggestion)'}</span>"
        return f"<span class='pill pill-muted'>{'অমূল্যায়িত (সাধারণ পরিচিতি)' if is_bn else 'Unassessed (Generic Overview)'}</span>"

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # CANONICAL PAGE 22 (SEC-15): SCHOOL SUBJECTS & ACADEMIC STREAM ROADMAP
    # =========================================================================
    def render_page_22_subjects(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৫ • অধ্যায় ১৫ • বিদ্যালয়ের বিষয় ও একাডেমিক ধারা" if is_bn else "PART V • SECTION 15 • SCHOOL SUBJECTS & ACADEMIC PATHWAYS"
        h1 = "প্রিয় ও কঠিন বিদ্যালয় বিষয় এবং উচ্চমাধ্যমিক ধারা অন্বেষণ" if is_bn else "Favorite & Difficult School Subjects and Academic Stream Exploration"
        lead = (
            "শিক্ষার্থীর প্রিয় ও চ্যালেঞ্জিং বিষয়গুলোর ভারসাম্যমূলক পর্যালোচনা এবং বয়স-উপযোগী একাডেমিক ধারা অন্বেষণ নির্দেশিকা।"
            if is_bn
            else "Maps the student's recorded favorite and challenging school subjects alongside practical bridge strategies and non-deterministic senior secondary stream pathways."
        )

        return f"""
        <div class="v3-page" id="v3-p3d-page-{page_num:02d}" data-section-id="SEC-15" data-canonical-page="22">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২২' if is_bn else 'CANONICAL PAGE 22'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. নথিবদ্ধ বিদ্যালয় বিষয় ও কাজের আগ্রহ (Category A & E)' if is_bn else '1. Recorded Subject Affinity & Work-Activity Interests (Categories A & E)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:32%;">{'ক্ষেত্র' if is_bn else 'Reflection Field'}</th>
                            <th style="width:68%;">{'শিক্ষার্থীর নথিবদ্ধ উত্তর' if is_bn else 'Recorded Student Response'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'প্রিয় বিদ্যালয় বিষয় (Favorite Subjects)' if is_bn else 'Favorite School Subjects'}</strong></td>
                            <td>{_fmt_field(pi_raw.get('favorite_subjects'), 'favorite_subjects')}</td>
                        </tr>
                        <tr>
                            <td><strong>{'চ্যালেঞ্জিং / কঠিন বিষয় (Difficult Subjects)' if is_bn else 'Difficult / Challenging Subjects'}</strong></td>
                            <td>{_fmt_field(pi_raw.get('difficult_subjects'), 'difficult_subjects')}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ভবিষ্যৎ সংযুক্ত বিষয় (Connected Subjects)' if is_bn else 'Connected Exploratory Subjects'}</strong></td>
                            <td>{_fmt_field(ce_raw.get('connected_subjects'), 'connected_subjects')}</td>
                        </tr>
                        <tr>
                            <td><strong>{'পছন্দের কাজের ধরন (Preferred Activities)' if is_bn else 'Preferred Work / Project Activities'}</strong></td>
                            <td>{_fmt_field(ce_raw.get('preferred_work_activities'), 'preferred_work_activities')}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. একাডেমিক ধারা অন্বেষণ পথরেখা' if is_bn else '2. Academic Stream Exploration Roadmap'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Educational Guide'}</span></h2>
                {_svg_academic_stream_roadmap(is_bn=is_bn)}

                <h2 class="sub-h2">{'৩. কঠিন বিষয়ে আত্মবিশ্বাস গঠনের ৩-ধাপ সেতু কৌশল' if is_bn else '3. Three-Step Bridge Strategy for Challenging Subjects'}</h2>
                <div class="scope-card" style="margin-bottom:0;">
                    <div>
                        {'• <strong>ধাপ ১ — ভিত্তিগত ঘাটতি চিহ্নিতকরণ:</strong> পুরো অধ্যায় কঠিন মনে না করে কোন নির্দিষ্ট পূর্ব-ধারণায় (যেমন ভগ্নাংশ, ব্যাকরণ বা সমীকরণ) আটকে যাচ্ছে তা লিখুন।<br/>'
                         '• <strong>ধাপ ২ — প্রিয় মাধ্যমের সাথে যুক্ত করা:</strong> কঠিন বিষয়টিকে প্রিয় শেখার কৌশল (চিত্র, গল্প বা বাস্তব উদাহরণ) দিয়ে অনুশীলন করুন।<br/>'
                         '• <strong>ধাপ ৩ — দৈনিক ১৫ মিনিট অনুশীলন:</strong> একসাথে ২ ঘণ্টা না পড়ে প্রতিদিন মাত্র ১৫ মিনিট দুটি সমাধান উদাহরণ অনুশীলন করলে ভয় দূর হয়।'
                         if is_bn else
                         '• <strong>Step 1 — Pinpoint the Prerequisite Gap:</strong> Instead of labeling an entire subject "hard", identify the exact foundational concept causing friction.<br/>'
                         '• <strong>Step 2 — Pair With a Comfortable Modality:</strong> Study challenging topics using visual diagrams, spoken peer explanations, or worked examples.<br/>'
                         '• <strong>Step 3 — 15-Minute Daily Micro-Practice:</strong> Short, consistent 15-minute daily drills build far more confidence than stressful pre-exam marathons.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-15",
        "canonical_page": "22",
        "part_number": 5,
        "section_number": "১৫" if is_bn else "15",
        "toc_title": "প্রিয় ও কঠিন বিদ্যালয় বিষয় এবং একাডেমিক ধারা পথরেখা" if is_bn else "School Subjects & Academic Stream Exploration",
        "bookmark_title": "অধ্যায় ১৫: বিদ্যালয় বিষয় ও একাডেমিক ধারা" if is_bn else "Section 15: School Subjects & Academic Pathways",
        "is_continuation": False,
        "render_fn": render_page_22_subjects,
    })

    # =========================================================================
    # CANONICAL PAGE 23 (SEC-16): FIVE CAREER FAMILIES OVERVIEW
    # =========================================================================
    def render_page_23_career_overview(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৫ • অধ্যায় ১৬ • পাঁচটি ক্যারিয়ার পরিবার অন্বেষণ" if is_bn else "PART V • SECTION 16 • FIVE CAREER FAMILIES OVERVIEW"
        h1 = "নিয়মভিত্তিক ক্যারিয়ার পরিবার সামঞ্জস্য ও অন্বেষণ ম্যাট্রিক্স" if is_bn else "Five Career Families & Transparent Interest-Alignment Matrix"
        lead = (
            "এখানে কোনো ভবিষ্যদ্বাণীমূলক ক্যারিয়ার র‍্যাংকিং দেওয়া হয়নি। শিক্ষার্থীর নথিবদ্ধ প্রিয় বিষয় ও আগ্রহের শব্দগুলোর সাথে ৫টি বৃহৎ ক্যারিয়ার পরিবারের স্বচ্ছ নিয়মভিত্তিক সংযোগ দেখানো হয়েছে।"
            if is_bn
            else "TeacherMitra never publishes predictive career rankings. Instead, this matrix transparently shows how the student's recorded subject and career keywords align with five broad multidisciplinary families."
        )

        rows_html = ""
        for fam in career_matches:
            fid = fam.get("id", "")
            ext = CAREER_FAMILY_META_EXT.get(fid, {})
            f_title = ext.get("bn_title", fam.get("title", "")) if is_bn else fam.get("title", "")
            f_subs = ext.get("bn_subjects", ", ".join(fam.get("foundation_subjects", []))) if is_bn else ", ".join(fam.get("foundation_subjects", []))
            kws = fam.get("matched_keywords", []) if not is_draft else []
            kw_str = (
                ", ".join(html_lib.escape(str(k)) for k in kws)
                if kws
                else ("কোনো নির্দিষ্ট মিল নথিবদ্ধ নয় (সাধারণ পরিচিতি)" if is_bn else "No specific keyword match (Generic exploration)")
            )
            rows_html += f"""
            <tr>
                <td><strong>{html_lib.escape(f_title)}</strong></td>
                <td>{_match_pill(fam.get('match_level', 'Unassessed'))}</td>
                <td>{kw_str}</td>
                <td>{html_lib.escape(f_subs)}</td>
            </tr>
            """

        return f"""
        <div class="v3-page" id="v3-p3d-page-{page_num:02d}" data-section-id="SEC-16" data-canonical-page="23">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৩' if is_bn else 'CANONICAL PAGE 23'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. বিদ্যালয় থেকে ক্যারিয়ার অন্বেষণের ৪ ধাপ' if is_bn else '1. Four-Stage School-to-Career Exploration Journey'}</h2>
                {_svg_career_stepping_stones(is_bn=is_bn)}

                <h2 class="sub-h2">{'২. পাঁচটি ক্যারিয়ার পরিবার ও স্বচ্ছ সামঞ্জস্য সারণি' if is_bn else '2. Five Career Families — Transparent Rule-Based Alignment'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:27%;">{'ক্যারিয়ার পরিবার' if is_bn else 'Career Family'}</th>
                            <th style="width:22%;">{'সামঞ্জস্য স্তর' if is_bn else 'Alignment Level'}</th>
                            <th style="width:25%;">{'শিক্ষার্থীর নথিবদ্ধ মিল (Keywords)' if is_bn else 'Matched Student Keywords'}</th>
                            <th style="width:26%;">{'ভিত্তি বিদ্যালয় বিষয়' if is_bn else 'Foundation Subjects'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'স্বচ্ছ নিয়মভিত্তিক সূত্র (Scoring Rules v১.০) ও অ-ভবিষ্যদ্বাণীমূলক নীতি' if is_bn else f'Transparent Alignment Rules (v{SCORING_RULES_VERSION}) & Non-Predictive Policy'}</div>
                    <div>
                        {'• <strong>নিয়ম:</strong> ≥২টি বিষয়/আগ্রহের মিল বা সরাসরি পরিবারের নাম উল্লেখ থাকলে <em>উচ্চ সামঞ্জস্য</em>, ১টি মিল থাকলে <em>মাঝারি সামঞ্জস্য</em> এবং ০ মিল থাকলে <em>অন্বেষণমূলক (সাধারণ প্রস্তাবনা)</em>।<br/>'
                         '• <strong>সীমানা:</strong> এই তালিকা কোনো র‍্যাংকিং বা চূড়ান্ত পেশা নির্ধারণ নয়; বয়সের সাথে শিক্ষার্থীর নতুন আগ্রহ তৈরি হওয়া সম্পূর্ণ স্বাভাবিক এবং কখনোই আঙুলের ছাপ থেকে ক্যারিয়ার নির্ধারিত হয় না।'
                         if is_bn else
                         '• <strong>Transparent Rule:</strong> >=2 recorded subject/interest keyword overlaps (or direct family mention) -> <em>High Alignment</em>; 1 overlap -> <em>Moderate Alignment</em>; 0 overlaps -> <em>Exploratory (Generic)</em>; no survey inputs -> <em>Unassessed</em>.<br/>'
                         '• <strong>No Predictive Rankings:</strong> All five families remain open for age-appropriate exploration; career paths are never ranked or inferred from biometric fingerprints.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-16",
        "canonical_page": "23",
        "part_number": 5,
        "section_number": "১৬" if is_bn else "16",
        "toc_title": "পাঁচটি ক্যারিয়ার পরিবার ও স্বচ্ছ আগ্রহ সামঞ্জস্য" if is_bn else "Five Career Families & Transparent Alignment Matrix",
        "bookmark_title": "অধ্যায় ১৬: পাঁচটি ক্যারিয়ার পরিবার" if is_bn else "Section 16: Five Career Families Overview",
        "is_continuation": False,
        "render_fn": render_page_23_career_overview,
    })

    # Helper to render a career family deep-dive card
    fam_by_id = {f.get("id"): f for f in career_matches}

    def _render_career_card(fid: str, compact: bool = False) -> str:
        fam = fam_by_id.get(fid, {})
        ext = CAREER_FAMILY_META_EXT[fid]
        f_title = ext["bn_title"] if is_bn else fam.get("title", fid)
        f_desc = ext["bn_desc"] if is_bn else fam.get("description", "")
        f_subs = ext["bn_subjects"] if is_bn else ", ".join(fam.get("foundation_subjects", []))
        f_skills = ext["bn_skills"] if is_bn else ", ".join(fam.get("core_skills", []))
        f_proj = ext["bn_project"] if is_bn else ext["en_project"]
        f_qs = ext["bn_qs"] if is_bn else fam.get("investigative_questions", [])
        kws = fam.get("matched_keywords", []) if not is_draft else []
        match_lv = fam.get("match_level", "Unassessed")
        kw_badge = (
            f"<span style='font-size:8pt; color:#0f766e;'><strong>{'মিল:' if is_bn else 'Matched:'}</strong> {', '.join(html_lib.escape(str(k)) for k in kws)}</span>"
            if kws
            else f"<span style='font-size:8pt; color:#64748b;'>{'সাধারণ শিক্ষামূলক অন্বেষণ' if is_bn else 'Generic Educational Exploration'}</span>"
        )
        pad_body = "1.5mm 2.8mm" if compact else "2mm 3.2mm"
        qs_html = " &bull; ".join(html_lib.escape(q) for q in f_qs[:2])

        return f"""
        <div class="p3b-domain-module" style="border-color:{ext['color']}; margin-bottom:{'2mm' if compact else '2.8mm'};">
            <div class="p3b-domain-hdr" style="background:{ext['tint']}; border-bottom-color:{ext['color']}; padding:{'1.3mm 2.8mm' if compact else '1.8mm 3.2mm'};">
                <div>
                    <h2 class="p3b-domain-title" style="color:{ext['color']}; font-size:{'10pt' if compact else '10.8pt'};">{html_lib.escape(f_title)}</h2>
                    <div>{kw_badge}</div>
                </div>
                <div>{_match_pill(match_lv)}</div>
            </div>
            <div class="p3b-domain-body" style="padding:{pad_body}; font-size:{'8.4pt' if compact else '8.8pt'};">
                <p style="margin:0 0 1mm 0; color:#1e293b;">{html_lib.escape(f_desc)}</p>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'ভিত্তি বিষয়:' if is_bn else 'Foundation Subjects:'}</span> {html_lib.escape(f_subs)}</div>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'মূল দক্ষতা:' if is_bn else 'Core Skills:'}</span> {html_lib.escape(f_skills)}</div>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'প্রজেক্টভিত্তিক অন্বেষণ:' if is_bn else 'Project-Based Exploration:'}</span> {html_lib.escape(f_proj)}</div>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'অন্বেষণ প্রশ্ন:' if is_bn else 'Exploration Questions:'}</span> {qs_html}</div>
            </div>
        </div>
        """

    # =========================================================================
    # CANONICAL PAGE 24 (SEC-17A): CAREER PATHWAYS — FAMILIES 1 & 2
    # =========================================================================
    def render_page_24_careers_a(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৫ • অধ্যায় ১৭-ক • প্রজেক্টভিত্তিক ক্যারিয়ার অন্বেষণ (১ ও ২)" if is_bn else "PART V • SECTION 17A • PROJECT-BASED CAREER EXPLORATION (1 & 2)"
        h1 = "অন্বেষণমূলক পথরেখা: প্রযুক্তি-কম্পিউটিং ও স্বাস্থ্যসেবা-জীববিজ্ঞান" if is_bn else "Project-Based Career Exploration: STEM/Computing & Healthcare/Life Sciences"
        lead = (
            "কোনো পেশা বেছে নেওয়ার চাপ ছাড়াই বিদ্যালয় পর্যায়ে হাতে-কলমে ক্ষুদ্র প্রজেক্টের মাধ্যমে বিজ্ঞান, প্রকৌশল ও জীববিজ্ঞানের জগৎ অন্বেষণের নির্দেশিকা।"
            if is_bn
            else "Age-appropriate, project-based guides for exploring Technology/Computing and Healthcare/Biological Sciences through school clubs and hands-on inquiry."
        )
        return f"""
        <div class="v3-page" id="v3-p3d-page-{page_num:02d}" data-section-id="SEC-17A" data-canonical-page="24">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৪' if is_bn else 'CANONICAL PAGE 24'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>
                {_render_career_card('tech_computing', compact=False)}
                {_render_career_card('healthcare_biotech', compact=False)}
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-17A",
        "canonical_page": "24",
        "part_number": 5,
        "section_number": "১৭-ক" if is_bn else "17A",
        "toc_title": "প্রজেক্টভিত্তিক ক্যারিয়ার অন্বেষণ: প্রযুক্তি ও জীববিজ্ঞান" if is_bn else "Project-Based Career Pathways: Technology & Healthcare",
        "bookmark_title": "অধ্যায় ১৭-ক: প্রযুক্তি ও জীববিজ্ঞান পথরেখা" if is_bn else "Section 17A: Technology & Healthcare Pathways",
        "is_continuation": False,
        "render_fn": render_page_24_careers_a,
    })

    # =========================================================================
    # CANONICAL PAGE 25 (SEC-17B): CAREER PATHWAYS — FAMILIES 3, 4 & 5 + QUESTIONS
    # =========================================================================
    def render_page_25_careers_b(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৫ • অধ্যায় ১৭-খ • ক্যারিয়ার অন্বেষণ (৩–৫) ও বিষয়-থেকে-দক্ষতা" if is_bn else "PART V • SECTION 17B • CAREER PATHWAYS (3–5) & SUBJECT-TO-SKILL GUIDE"
        h1 = "অন্বেষণমূলক পথরেখা: অর্থনীতি, ডিজাইন-মিডিয়া, সমাজনীতি ও শিক্ষার্থীর প্রশ্ন" if is_bn else "Career Pathways: Economics, Design & Public Policy + Subject-to-Skill Guidance"
        lead = (
            "অর্থনীতি, সৃজনশীল ডিজাইন ও সমাজনীতি পরিবারের প্রজেক্ট ধারণা এবং শিক্ষার্থীর নথিবদ্ধ ক্যারিয়ার জিজ্ঞাসা।"
            if is_bn
            else "Explores Analytics/Economics, Design/Creative Media, and Education/Public Policy alongside the student's recorded career questions."
        )

        q_concerns = _fmt_field(ce_raw.get("career_concerns_questions"), "career_concerns_questions")

        return f"""
        <div class="v3-page" id="v3-p3d-page-{page_num:02d}" data-section-id="SEC-17B" data-canonical-page="25">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৫' if is_bn else 'CANONICAL PAGE 25'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead" style="margin-bottom:1.6mm;">{lead}</p>

                {_render_career_card('economics_analytics', compact=True)}
                {_render_career_card('design_media', compact=True)}
                {_render_career_card('social_policy', compact=True)}

                <div class="scope-card" style="padding:1.6mm 2.8mm; margin-bottom:0; font-size:8.4pt;">
                    <div class="scope-card-title" style="font-size:8.9pt;">{'শিক্ষার্থীর নথিবদ্ধ ক্যারিয়ার প্রশ্ন ও দক্ষতা বিকাশের লক্ষ্য' if is_bn else 'Student Career Questions & Subject-to-Skill Reflection'}</div>
                    <div><strong>{'শিক্ষার্থীর জিজ্ঞাসা (Category E):' if is_bn else 'Recorded Career Questions (Category E):'}</strong> {q_concerns}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-17B",
        "canonical_page": "25",
        "part_number": 5,
        "section_number": "১৭-খ" if is_bn else "17B",
        "toc_title": "ক্যারিয়ার অন্বেষণ: অর্থনীতি, ডিজাইন, সমাজনীতি ও বিষয়-দক্ষতা সংযোগ" if is_bn else "Career Pathways: Economics, Design, Public Policy & Subject-to-Skill",
        "bookmark_title": "অধ্যায় ১৭-খ: অর্থনীতি, ডিজাইন ও সমাজনীতি" if is_bn else "Section 17B: Economics, Design & Policy Pathways",
        "is_continuation": False,
        "render_fn": render_page_25_careers_b,
    })

    return descriptors
