"""
TeacherMitra V3 Complete Report — Original Inline Vector SVG Library (P3-C through P3-F)
========================================================================================
Provides 100% original, legally usable, local inline vector `<svg>` diagrams for:
  - Part III (P3-C, Canonical Pages 11–15):
      * 7-Category Questionnaire Completeness Bar (`_svg_questionnaire_completeness_bar`)
      * Weekly Spaced-Repetition & Pomodoro Routine (`_svg_weekly_pomodoro_routine`)
      * Practical Study Methods Playbook: Active Recall Curve, Cornell Notes & Worked Examples
        (`_svg_study_methods_playbook`)
      * Four-Bird Behavioral Reflection Vector Emblems (`_svg_bird_emblem`)
  - Part V (P3-D, Canonical Pages 22–25):
      * Senior Secondary Academic Stream Roadmap (`_svg_academic_stream_roadmap`)
      * 4-Stage School-to-Career Stepping-Stone Diagram (`_svg_career_stepping_stones`)
  - Part VI (P3-E & P3-F, Canonical Pages 26–32):
      * 4-Quadrant Visual Educational SWOT Diagram (`_svg_swot_quadrant_diagram`)
      * 3-Horizon 30/90/180-Day Habit Escalation Diagram (`_svg_habit_escalation_horizons`)
      * 5-Pillar Home Support Playbook Infographic (`_svg_parent_five_pillars`)

TYPOGRAPHY SAFETY:
All SVGs are sized to A4 printable width (180mm ≈ 510pt, viewBox width 510–560) so that
SVG font-size values of 9–11 render at >= 8.2pt–10.5pt physical print size (never 3–5pt).
"""

import html as html_lib
from typing import Any, Dict, List

from apps.assessments.services.report_translations import to_bengali_digits


def _svg_questionnaire_completeness_bar(
    categories: List[Dict[str, Any]],
    is_bn: bool = False,
) -> str:
    """
    Page 11 (SEC-09): 7-Category Questionnaire Completeness Visual Audit Bar.
    viewBox 540x132 rendered at 100% width (~510pt) => 1 SVG unit ≈ 0.94pt.
    Font sizes 9.0–10.5 render at >= 8.5pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    title_txt = (
        "সাতটি প্রশ্নপত্র বিভাগের সম্পন্নতা ও তথ্য যাচাই চিত্র"
        if is_bn
        else "SEVEN-CATEGORY QUESTIONNAIRE COMPLETENESS & VALIDATION OVERVIEW"
    )
    n = max(1, len(categories))
    col_w = 516.0 / n
    boxes = ""
    for idx, cat in enumerate(categories):
        x = 12.0 + idx * col_w
        st = str(cat.get("status", "UNASSESSED")).upper()
        if st == "COMPLETED":
            fill, stroke, pill_bg, pill_fg = "#f0fdf4", "#16a34a", "#16a34a", "#ffffff"
            st_lbl = "সম্পন্ন" if is_bn else "DONE"
        elif st == "PARTIAL":
            fill, stroke, pill_bg, pill_fg = "#fffbeb", "#d97706", "#d97706", "#ffffff"
            st_lbl = "আংশিক" if is_bn else "PARTIAL"
        elif st == "DRAFT":
            fill, stroke, pill_bg, pill_fg = "#f1f5f9", "#64748b", "#64748b", "#ffffff"
            st_lbl = "খসড়া" if is_bn else "DRAFT"
        else:
            fill, stroke, pill_bg, pill_fg = "#f8fafc", "#cbd5e1", "#94a3b8", "#ffffff"
            st_lbl = "বাকি" if is_bn else "PENDING"

        code_lbl = html_lib.escape(str(cat.get("code", f"C{idx+1}")))
        short_lbl = html_lib.escape(str(cat.get("short_label", "")))
        cx = x + (col_w - 4.0) / 2.0
        bw = col_w - 4.0
        boxes += f"""
        <rect x="{x:.1f}" y="36" width="{bw:.1f}" height="92" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.4"/>
        <text x="{cx:.1f}" y="56" font-family="{font_fam}" font-size="10.8" font-weight="bold" fill="#0f172a" text-anchor="middle">{code_lbl}</text>
        <text x="{cx:.1f}" y="77" font-family="{font_fam}" font-size="10.0" fill="#334155" text-anchor="middle">{short_lbl}</text>
        <rect x="{x+5:.1f}" y="94" width="{bw-10:.1f}" height="23" rx="4" fill="{pill_bg}"/>
        <text x="{cx:.1f}" y="109.5" font-family="{font_fam}" font-size="10.0" font-weight="bold" fill="{pill_fg}" text-anchor="middle">{st_lbl}</text>
        """

    return f"""
    <svg style="width:100%; height:auto; max-height:38mm; display:block;" viewBox="0 0 540 138" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="536" height="134" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
        <rect x="12" y="9" width="516" height="21" rx="4" fill="#1e3a8a"/>
        <text x="270" y="23.5" font-family="{font_fam}" font-size="10.6" font-weight="bold" fill="#ffffff" text-anchor="middle">{title_txt}</text>
        {boxes}
    </svg>
    """


def _svg_weekly_pomodoro_routine(is_bn: bool = False) -> str:
    """
    Page 13 (SEC-11A): Weekly Spaced-Repetition & 45-Minute Pomodoro Routine Architecture.
    viewBox 540x126 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    hdr = (
        "আদর্শ দৈনিক ও সাপ্তাহিক অধ্যয়ন ছন্দ (পোমোডোরো + ব্যবধানভিত্তিক পুনরাবৃত্তি)"
        if is_bn
        else "RECOMMENDED STUDY RHYTHM: 45-MIN POMODORO BLOCKS + SPACED REVISION"
    )
    blocks = (
        [
            ("ব্লক ১ (৪৫ মি.)", "কঠিন বিষয় চর্চা", "মনোযোগ সর্বোচ্চ", "#1d4ed8", "#eff6ff"),
            ("বিরতি (১০ মি.)", "হাঁটা ও জলপান", "স্ক্রিনমুক্ত বিশ্রাম", "#0f766e", "#f0fdfa"),
            ("ব্লক ২ (৪৫ মি.)", "সক্রিয় পুনরাবৃত্তি", "নোটবুক ও কুইজ", "#7c3aed", "#faf5ff"),
            ("সাপ্তাহিক (রবি)", "ভুল পর্যালোচনা", "৭-দিনের রিভিশন", "#b45309", "#fffbeb"),
        ]
        if is_bn
        else [
            ("Block 1 (45m)", "Challenging Subject", "Peak Fresh Focus", "#1d4ed8", "#eff6ff"),
            ("Break (10m)", "Stretch & Water", "Screen-Free Reset", "#0f766e", "#f0fdfa"),
            ("Block 2 (45m)", "Active Recall Drill", "Self-Quiz & Notes", "#7c3aed", "#faf5ff"),
            ("Weekly (Sun)", "Error-Log Review", "7-Day Spaced Loop", "#b45309", "#fffbeb"),
        ]
    )

    items = ""
    for i, (t1, t2, t3, col, bg) in enumerate(blocks):
        x = 12 + i * 130
        cx = x + 61
        items += f"""
        <rect x="{x}" y="34" width="122" height="80" rx="7" fill="{bg}" stroke="{col}" stroke-width="1.5"/>
        <rect x="{x}" y="34" width="122" height="22" rx="7" fill="{col}"/>
        <text x="{cx}" y="48.5" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t1}</text>
        <text x="{cx}" y="76" font-family="{font_fam}" font-size="9.3" font-weight="bold" fill="#0f172a" text-anchor="middle">{t2}</text>
        <text x="{cx}" y="96" font-family="{font_fam}" font-size="8.6" fill="#475569" text-anchor="middle">{t3}</text>
        """
        if i < 3:
            ax = x + 123
            items += f'<polygon points="{ax+6},74 {ax},70 {ax},78" fill="#64748b"/>'

    return f"""
    <svg width="100%" height="122" viewBox="0 0 540 126" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="536" height="122" rx="9" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.3"/>
        <rect x="12" y="10" width="516" height="18" rx="4" fill="#0f172a"/>
        <text x="270" y="22.5" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#ffffff" text-anchor="middle">{hdr}</text>
        {items}
    </svg>
    """


def _svg_study_methods_playbook(is_bn: bool = False) -> str:
    """
    Page 14 (SEC-11B): Three-Panel Illustrated Study Methods Playbook:
      1. Active Recall & Spaced Repetition (Days 1 -> 3 -> 7 -> 21)
      2. Cornell Note-Taking Page Structure (Cue | Notes | Summary)
      3. Worked Examples & Error-Reflection Loop
    viewBox 540x168 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    if is_bn:
        p1_h, p1_a, p1_b, p1_c = "১. সক্রিয় পুনরাবৃত্তি (১-৩-৭-২১)", "দিন ১", "দিন ৩", "দিন ৭ → ২১"
        p1_cap = "বই বন্ধ করে নিজে উত্তর বলা"
        p2_h, p2_cue, p2_notes, p2_sum = "২. কর্নেল নোট (Cornell)", "প্রশ্ন / সূত্র", "মূল ক্লাস নোট", "নিজের ভাষায় সারাংশ"
        p3_h, p3_s1, p3_s2, p3_s3 = "৩. সমাধান উদাহরণ ও ভুল খাতা", "১. উদাহরণ বোঝা", "২. না দেখে সমাধান", "৩. ভুলের কারণ লেখা"
    else:
        p1_h, p1_a, p1_b, p1_c = "1. Spaced Active Recall", "Day 1", "Day 3", "Day 7 -> 21"
        p1_cap = "Close book & self-test"
        p2_h, p2_cue, p2_notes, p2_sum = "2. Cornell Note Layout", "Cue / Qs", "Main Notes", "2-Line Summary"
        p3_h, p3_s1, p3_s2, p3_s3 = "3. Worked Examples Loop", "1. Study Step", "2. Solve Solo", "3. Log Mistake"

    return f"""
    <svg width="100%" height="164" viewBox="0 0 540 168" xmlns="http://www.w3.org/2000/svg">
        <!-- Panel 1: Spaced Active Recall -->
        <rect x="4" y="4" width="170" height="160" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
        <rect x="4" y="4" width="170" height="24" rx="8" fill="#1d4ed8"/>
        <text x="89" y="19.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{p1_h}</text>
        <line x1="20" y1="124" x2="160" y2="124" stroke="#64748b" stroke-width="1.4"/>
        <line x1="20" y1="42" x2="20" y2="124" stroke="#64748b" stroke-width="1.4"/>
        <path d="M22 48 Q45 96, 60 108 L60 52 Q82 80, 102 88 L102 50 Q128 62, 156 54"
              fill="none" stroke="#1d4ed8" stroke-width="2.4" stroke-linecap="round"/>
        <circle cx="22" cy="48" r="3.5" fill="#1d4ed8"/>
        <circle cx="60" cy="52" r="3.5" fill="#0d9488"/>
        <circle cx="102" cy="50" r="3.5" fill="#0d9488"/>
        <circle cx="156" cy="54" r="3.5" fill="#16a34a"/>
        <text x="26" y="137" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#1e3a8a">{p1_a}</text>
        <text x="60" y="137" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#0f766e" text-anchor="middle">{p1_b}</text>
        <text x="128" y="137" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#15803d" text-anchor="middle">{p1_c}</text>
        <text x="89" y="155" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{p1_cap}</text>

        <!-- Panel 2: Cornell Note Layout -->
        <rect x="185" y="4" width="170" height="160" rx="8" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.5"/>
        <rect x="185" y="4" width="170" height="24" rx="8" fill="#0f766e"/>
        <text x="270" y="19.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{p2_h}</text>
        <rect x="197" y="36" width="146" height="118" rx="4" fill="#ffffff" stroke="#0d9488" stroke-width="1.3"/>
        <line x1="245" y1="36" x2="245" y2="124" stroke="#0d9488" stroke-width="1.3"/>
        <line x1="197" y1="124" x2="343" y2="124" stroke="#0d9488" stroke-width="1.3"/>
        <text x="221" y="72" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#0f766e" text-anchor="middle">{p2_cue}</text>
        <text x="294" y="64" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#1e293b" text-anchor="middle">{p2_notes}</text>
        <line x1="255" y1="78" x2="333" y2="78" stroke="#cbd5e1" stroke-width="2"/>
        <line x1="255" y1="92" x2="325" y2="92" stroke="#cbd5e1" stroke-width="2"/>
        <line x1="255" y1="106" x2="330" y2="106" stroke="#cbd5e1" stroke-width="2"/>
        <text x="270" y="142" font-family="{font_fam}" font-size="8.5" font-weight="bold" fill="#134e4a" text-anchor="middle">{p2_sum}</text>

        <!-- Panel 3: Worked Examples & Error Notebook -->
        <rect x="366" y="4" width="170" height="160" rx="8" fill="#fffbeb" stroke="#b45309" stroke-width="1.5"/>
        <rect x="366" y="4" width="170" height="24" rx="8" fill="#b45309"/>
        <text x="451" y="19.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{p3_h}</text>
        <rect x="380" y="38" width="142" height="30" rx="5" fill="#ffffff" stroke="#d97706" stroke-width="1.2"/>
        <text x="451" y="56.5" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#92400e" text-anchor="middle">{p3_s1}</text>
        <polygon points="451,76 446,70 456,70" fill="#d97706"/>
        <rect x="380" y="79" width="142" height="30" rx="5" fill="#ffffff" stroke="#d97706" stroke-width="1.2"/>
        <text x="451" y="97.5" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#92400e" text-anchor="middle">{p3_s2}</text>
        <polygon points="451,117 446,111 456,111" fill="#d97706"/>
        <rect x="380" y="120" width="142" height="30" rx="5" fill="#fef3c7" stroke="#b45309" stroke-width="1.4"/>
        <text x="451" y="138.5" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#78350f" text-anchor="middle">{p3_s3}</text>
    </svg>
    """


def _svg_bird_emblem(bird_key: str) -> str:
    """Page 15 (SEC-12): Compact original vector emblem for Eagle, Owl, Peacock, Dove."""
    b = bird_key.upper()
    if b == "EAGLE":
        return """
        <svg width="30" height="30" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
            <circle cx="18" cy="18" r="16" fill="#fef3c7" stroke="#b45309" stroke-width="1.8"/>
            <path d="M8 20 Q18 8, 28 20 Q22 17, 18 22 Q14 17, 8 20 Z" fill="#b45309"/>
            <circle cx="18" cy="13" r="2.2" fill="#78350f"/>
        </svg>
        """
    if b == "OWL":
        return """
        <svg width="30" height="30" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
            <circle cx="18" cy="18" r="16" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.8"/>
            <circle cx="13.5" cy="16.5" r="4" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.6"/>
            <circle cx="22.5" cy="16.5" r="4" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.6"/>
            <circle cx="13.5" cy="16.5" r="1.5" fill="#1e3a8a"/>
            <circle cx="22.5" cy="16.5" r="1.5" fill="#1e3a8a"/>
            <polygon points="18,19 16,22.5 20,22.5" fill="#d97706"/>
        </svg>
        """
    if b == "PEACOCK":
        return """
        <svg width="30" height="30" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
            <circle cx="18" cy="18" r="16" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.8"/>
            <path d="M9 24 A10 10 0 0 1 27 24" fill="none" stroke="#7c3aed" stroke-width="2.2"/>
            <circle cx="12" cy="14" r="2.2" fill="#0d9488"/>
            <circle cx="18" cy="11" r="2.2" fill="#7c3aed"/>
            <circle cx="24" cy="14" r="2.2" fill="#0d9488"/>
            <circle cx="18" cy="23" r="3" fill="#6d28d9"/>
        </svg>
        """
    return """
    <svg width="30" height="30" viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg">
        <circle cx="18" cy="18" r="16" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.8"/>
        <path d="M10 22 C13 13, 21 12, 27 17 C23 19, 20 23, 13 24 Z" fill="#0d9488"/>
        <circle cx="23.5" cy="16.5" r="1.3" fill="#ffffff"/>
    </svg>
    """


def _svg_academic_stream_roadmap(is_bn: bool = False) -> str:
    """
    Page 22 (SEC-15): Senior Secondary Academic Stream Exploration Roadmap (4 Pathways).
    viewBox 540x124 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    hdr = (
        "উচ্চমাধ্যমিক ও পরবর্তী একাডেমিক ধারা অন্বেষণ (অ-নির্ধারণমূলক পথরেখা)"
        if is_bn
        else "ACADEMIC STREAM EXPLORATION ROADMAP (NON-DETERMINISTIC PATHWAYS)"
    )
    streams = (
        [
            ("বিজ্ঞান ও প্রযুক্তি", "গণিত, পদার্থ, জীববিজ্ঞান", "প্রকৌশল, চিকিৎসা, ডেটা", "#1d4ed8", "#eff6ff"),
            ("বাণিজ্য ও বিশ্লেষণ", "অর্থনীতি, হিসাব, পরিসংখ্যান", "ব্যবস্থাপনা, অর্থায়ন", "#0f766e", "#f0fdfa"),
            ("মানবিক ও সমাজ", "ইতিহাস, মনোবিজ্ঞান, আইন", "শিক্ষা, নীতি, সাংবাদিকতা", "#7c3aed", "#faf5ff"),
            ("সৃজনশীল ও কারিগরি", "চারুকলা, ডিজাইন, রোবোটিক্স", "স্থাপত্য, মিডিয়া, ইউআই", "#b45309", "#fffbeb"),
        ]
        if is_bn
        else [
            ("STEM & Sciences", "Math, Physics, Bio, CS", "Engineering, Med, AI", "#1d4ed8", "#eff6ff"),
            ("Commerce & Econ", "Economics, Stats, Accts", "Analytics, Finance", "#0f766e", "#f0fdfa"),
            ("Humanities & Law", "History, Psych, Civics", "Policy, Law, Teaching", "#7c3aed", "#faf5ff"),
            ("Design & Maker", "Arts, CAD, Robotics", "Architecture, Media", "#b45309", "#fffbeb"),
        ]
    )
    cards = ""
    for i, (t, s1, s2, col, bg) in enumerate(streams):
        x = 12 + i * 130
        cx = x + 61
        cards += f"""
        <rect x="{x}" y="34" width="122" height="78" rx="7" fill="{bg}" stroke="{col}" stroke-width="1.5"/>
        <rect x="{x}" y="34" width="122" height="22" rx="7" fill="{col}"/>
        <text x="{cx}" y="48.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{t}</text>
        <text x="{cx}" y="75" font-family="{font_fam}" font-size="8.6" font-weight="bold" fill="#0f172a" text-anchor="middle">{s1}</text>
        <text x="{cx}" y="95" font-family="{font_fam}" font-size="8.4" fill="#475569" text-anchor="middle">{s2}</text>
        """
    return f"""
    <svg width="100%" height="120" viewBox="0 0 540 124" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="536" height="120" rx="9" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.3"/>
        <rect x="12" y="10" width="516" height="18" rx="4" fill="#1e3a8a"/>
        <text x="270" y="22.5" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#ffffff" text-anchor="middle">{hdr}</text>
        {cards}
    </svg>
    """


def _svg_career_stepping_stones(is_bn: bool = False) -> str:
    """
    Page 23 (SEC-16): 4-Stage School-to-Career Exploration Stepping Stones.
    viewBox 540x110 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    steps = (
        [
            ("১. কৌতূহল", "প্রিয় বিষয় ও শখ", "#1d4ed8", "#eff6ff"),
            ("২. ক্ষুদ্র প্রজেক্ট", "মডেল, কোড ও প্রবন্ধ", "#0f766e", "#f0fdfa"),
            ("৩. দক্ষতা গঠন", "বিশ্লেষণ ও যোগাযোগ", "#7c3aed", "#faf5ff"),
            ("৪. ধারা অন্বেষণ", "নমনীয় ক্যারিয়ার পরিবার", "#b45309", "#fffbeb"),
        ]
        if is_bn
        else [
            ("1. Curiosity", "Subjects & Hobbies", "#1d4ed8", "#eff6ff"),
            ("2. Mini-Projects", "Models, Code, Essays", "#0f766e", "#f0fdfa"),
            ("3. Skill Habits", "Logic & Teamwork", "#7c3aed", "#faf5ff"),
            ("4. Broad Families", "Flexible Pathways", "#b45309", "#fffbeb"),
        ]
    )
    items = ""
    for i, (t1, t2, col, bg) in enumerate(steps):
        x = 12 + i * 132
        cx = x + 59
        items += f"""
        <rect x="{x}" y="14" width="118" height="82" rx="8" fill="{bg}" stroke="{col}" stroke-width="1.6"/>
        <circle cx="{cx}" cy="34" r="11" fill="{col}"/>
        <text x="{cx}" y="38" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{to_bengali_digits(str(i+1)) if is_bn else str(i+1)}</text>
        <text x="{cx}" y="63" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="{col}" text-anchor="middle">{t1}</text>
        <text x="{cx}" y="81" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{t2}</text>
        """
        if i < 3:
            ax = x + 120
            items += f'<polygon points="{ax+8},55 {ax},50 {ax},60" fill="#64748b"/>'

    return f"""
    <svg width="100%" height="104" viewBox="0 0 540 110" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="536" height="106" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
        {items}
    </svg>
    """


def _svg_swot_quadrant_diagram(is_bn: bool = False) -> str:
    """
    Page 26 (SEC-18): Visual 4-Quadrant Evidence-Linked Educational SWOT Header Map.
    viewBox 540x114 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    if is_bn:
        q1 = ("S — শক্তির ক্ষেত্র (Strengths)", "নথিবদ্ধ আগ্রহ, শখ ও ইতিবাচক অভ্যাস")
        q2 = ("W — উন্নয়নের সুযোগ (Growth Areas)", "কঠিন বিষয় ও সময় ব্যবস্থাপনার চ্যালেঞ্জ")
        q3 = ("O — অন্বেষণের সুযোগ (Opportunities)", "ক্লাব, প্রজেক্ট ও পরিবারের সহায়তা")
        q4 = ("T — অধ্যয়ন ঝুঁকি (Study Risks)", "ডিজিটাল বিক্ষেপ ও ভিত্তিগত ঘাটতি")
    else:
        q1 = ("S — Recorded Strengths", "Documented interests, hobbies & habits")
        q2 = ("W — Growth Areas", "Challenging subjects & time friction")
        q3 = ("O — Exploration Opportunities", "Clubs, projects & mentoring support")
        q4 = ("T — Study Environment Risks", "Digital distractions & prerequisite gaps")

    return f"""
    <svg width="100%" height="110" viewBox="0 0 540 114" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="4" width="260" height="50" rx="7" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
        <text x="16" y="24" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#15803d">{q1[0]}</text>
        <text x="16" y="42" font-family="{font_fam}" font-size="8.5" fill="#166534">{q1[1]}</text>

        <rect x="276" y="4" width="260" height="50" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
        <text x="288" y="24" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#b45309">{q2[0]}</text>
        <text x="288" y="42" font-family="{font_fam}" font-size="8.5" fill="#92400e">{q2[1]}</text>

        <rect x="4" y="60" width="260" height="50" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
        <text x="16" y="80" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#1e3a8a">{q3[0]}</text>
        <text x="16" y="98" font-family="{font_fam}" font-size="8.5" fill="#1e40af">{q3[1]}</text>

        <rect x="276" y="60" width="260" height="50" rx="7" fill="#fef2f2" stroke="#dc2626" stroke-width="1.5"/>
        <text x="288" y="80" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#b91c1c">{q4[0]}</text>
        <text x="288" y="98" font-family="{font_fam}" font-size="8.5" fill="#991b1b">{q4[1]}</text>
    </svg>
    """


def _svg_habit_escalation_horizons(is_bn: bool = False) -> str:
    """
    Page 27 (SEC-19A): 3-Horizon Progressive 30/90/180-Day Habit Escalation Diagram.
    viewBox 540x120 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    if is_bn:
        h1 = ("প্রথম ৩০ দিন: ভিত্তি গঠন", "দৈনিক ৪৫ মিনিট স্থির অধ্যয়ন", "ভুল-বিশ্লেষণ খাতা শুরু")
        h2 = ("পরবর্তী ৯০ দিন: সংহতকরণ", "সাপ্তাহিক সক্রিয় পুনরাবৃত্তি", "একটি ক্ষুদ্র স্কুল প্রজেক্ট")
        h3 = ("পরবর্তী ১৮০ দিন: অন্বেষণ", "প্রদর্শনী বা ক্লাব উপস্থাপনা", "অগ্রগতি ও লক্ষ্য পর্যালোচনা")
    else:
        h1 = ("Days 1–30: Foundation", "Daily 45-min focus block", "Start Error-Reflection log")
        h2 = ("Days 31–90: Consolidation", "Weekly spaced active recall", "Complete 1 mini-project")
        h3 = ("Days 91–180: Showcase", "Club or school exhibition", "Review growth & next goals")

    return f"""
    <svg width="100%" height="116" viewBox="0 0 540 120" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="34" width="166" height="80" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <rect x="4" y="34" width="166" height="22" rx="7" fill="#1d4ed8"/>
        <text x="87" y="48.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{h1[0]}</text>
        <text x="87" y="76" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#0f172a" text-anchor="middle">{h1[1]}</text>
        <text x="87" y="96" font-family="{font_fam}" font-size="8.5" fill="#475569" text-anchor="middle">{h1[2]}</text>

        <polygon points="184,74 174,68 174,80" fill="#0f766e"/>

        <rect x="187" y="20" width="166" height="94" rx="7" fill="#f0fdfa" stroke="#0f766e" stroke-width="1.6"/>
        <rect x="187" y="20" width="166" height="22" rx="7" fill="#0f766e"/>
        <text x="270" y="34.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{h2[0]}</text>
        <text x="270" y="68" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#0f172a" text-anchor="middle">{h2[1]}</text>
        <text x="270" y="90" font-family="{font_fam}" font-size="8.5" fill="#475569" text-anchor="middle">{h2[2]}</text>

        <polygon points="367,67 357,61 357,73" fill="#b45309"/>

        <rect x="370" y="6" width="166" height="108" rx="7" fill="#fffbeb" stroke="#b45309" stroke-width="1.6"/>
        <rect x="370" y="6" width="166" height="22" rx="7" fill="#b45309"/>
        <text x="453" y="20.5" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#ffffff" text-anchor="middle">{h3[0]}</text>
        <text x="453" y="60" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#0f172a" text-anchor="middle">{h3[1]}</text>
        <text x="453" y="84" font-family="{font_fam}" font-size="8.5" fill="#475569" text-anchor="middle">{h3[2]}</text>
    </svg>
    """


def _svg_parent_five_pillars(is_bn: bool = False) -> str:
    """
    Page 29 (SEC-20): Five-Pillar Home Support Playbook Infographic for Parents & Guardians.
    viewBox 540x104 => 1 unit ≈ 0.94pt.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    pillars = (
        [
            ("১. স্থির রুটিন", "শান্ত পড়ার টেবিল", "#1d4ed8", "#eff6ff"),
            ("২. চেষ্টার প্রশংসা", "ফলাফলের চেয়ে প্রক্রিয়া", "#0f766e", "#f0fdfa"),
            ("৩. তুলনা বর্জন", "নিজস্ব গতিতে উন্নতি", "#7c3aed", "#faf5ff"),
            ("৪. স্বনির্ভরতা", "নিজে পরিকল্পনা করা", "#b45309", "#fffbeb"),
            ("৫. যৌথ পর্যালোচনা", "সাপ্তাহিক ১৫ মি. গল্প", "#15803d", "#f0fdf4"),
        ]
        if is_bn
        else [
            ("1. Calm Routine", "Quiet study desk", "#1d4ed8", "#eff6ff"),
            ("2. Praise Effort", "Process over grades", "#0f766e", "#f0fdfa"),
            ("3. No Comparison", "Personal growth pace", "#7c3aed", "#faf5ff"),
            ("4. Autonomy", "Student-owned plan", "#b45309", "#fffbeb"),
            ("5. Weekly Check", "15-min warm review", "#15803d", "#f0fdf4"),
        ]
    )
    items = ""
    for i, (t1, t2, col, bg) in enumerate(pillars):
        x = 6 + i * 106.5
        cx = x + 51
        items += f"""
        <rect x="{x:.1f}" y="8" width="102" height="88" rx="7" fill="{bg}" stroke="{col}" stroke-width="1.4"/>
        <rect x="{x:.1f}" y="8" width="102" height="22" rx="7" fill="{col}"/>
        <text x="{cx:.1f}" y="22.5" font-family="{font_fam}" font-size="8.6" font-weight="bold" fill="#ffffff" text-anchor="middle">{t1}</text>
        <text x="{cx:.1f}" y="62" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#1e293b" text-anchor="middle">{t2}</text>
        """
    return f"""
    <svg width="100%" height="100" viewBox="0 0 540 104" xmlns="http://www.w3.org/2000/svg">
        {items}
    </svg>
    """
