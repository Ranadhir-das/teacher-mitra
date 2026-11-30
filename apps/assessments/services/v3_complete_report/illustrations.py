"""
TeacherMitra V3 Complete Report — Original Inline Vector SVG Library (P3-A: Pages 1–10)
=======================================================================================
Provides 100% original, legally usable, local inline vector `<svg>` diagrams for
Part I (Pages 1–6) and Part II (Pages 7–10) with bilingual English/Bengali labels
and zero external network requests.
"""

import math
from typing import Dict, Any, Tuple
from apps.assessments.services.report_translations import to_bengali_digits


def _svg_brand_crest() -> str:
    """SVG-01: TeacherMitra Academic Shield & Open-Book Vector Emblem (Page 1)."""
    return """
    <svg width="46" height="46" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="crestGradP3" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#38bdf8"/>
                <stop offset="100%" stop-color="#0d9488"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="11" fill="url(#crestGradP3)" stroke="#ffffff" stroke-width="2"/>
        <path d="M12 33 C16 29, 21 29, 24 32 C27 29, 32 29, 36 33 L36 18 C32 15, 27 15, 24 18 C21 15, 16 15, 12 18 Z"
              fill="none" stroke="#ffffff" stroke-width="2.4" stroke-linejoin="round"/>
        <line x1="24" y1="18" x2="24" y2="32" stroke="#ffffff" stroke-width="2.2"/>
        <circle cx="24" cy="11.5" r="2.8" fill="#fde047"/>
    </svg>
    """


def _svg_cover_discovery_scene(is_bn: bool = False) -> str:
    """SVG-02: Multidimensional Student Discovery Hero Scene (Page 1)."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    banner_title = (
        "বহুমাত্রিক শিক্ষার্থী অন্বেষণ: শারীরবৃত্তীয় নথি, আত্ম-প্রতিফলন ও ভবিষ্যৎ পথরেখা"
        if is_bn
        else "MULTIDIMENSIONAL STUDENT DISCOVERY • ANATOMY, SELF-REFLECTION & FUTURE HORIZONS"
    )
    p1 = ("১. শারীরবৃত্তীয় রূপতত্ত্ব", "আর্চ • লুপ • হোর্ল নথিবদ্ধকরণ") if is_bn else ("1. Anatomical Morphology", "Arch • Loop • Whorl Records")
    p2 = ("২. শিখন স্বাচ্ছন্দ্য ও অভ্যাস", "৭টি অধ্যয়ন মাধ্যম ও কৌশল") if is_bn else ("2. Study Habits & Modalities", "7 Learning Comfort Dimensions")
    p3 = ("৩. বহুমুখী কার্যক্রমের আগ্রহ", "৮টি সৃজনশীল ও বিশ্লেষণী ক্ষেত্র") if is_bn else ("3. Activity Interest Domains", "8 Exploratory Interest Areas")
    p4 = ("৪. ক্যারিয়ার ও উন্নয়ন লক্ষ্য", "বিষয়, প্রজেক্ট ও ৩০/৯০/১৮০ দিন") if is_bn else ("4. Career & Growth Horizons", "Subjects, Projects & Goals")

    return f"""
    <svg width="100%" height="206" viewBox="0 0 680 214" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="covSceneBgP3" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#eff6ff"/>
                <stop offset="48%" stop-color="#f0fdfa"/>
                <stop offset="100%" stop-color="#fefce8"/>
            </linearGradient>
            <linearGradient id="covArcGradP3" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#0d9488"/>
                <stop offset="50%" stop-color="#1d4ed8"/>
                <stop offset="100%" stop-color="#d97706"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="676" height="210" rx="12" fill="url(#covSceneBgP3)" stroke="#93c5fd" stroke-width="1.6"/>

        <rect x="16" y="12" width="648" height="24" rx="6" fill="#1e3a8a"/>
        <text x="340" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{banner_title}</text>

        <path d="M 65 104 Q 200 40, 340 86 T 615 94" fill="none" stroke="url(#covArcGradP3)" stroke-width="2.4" stroke-dasharray="6,4"/>
        <circle cx="195" cy="64" r="3.5" fill="#fbbf24"/>
        <circle cx="485" cy="70" r="3.5" fill="#fbbf24"/>

        <g transform="translate(285, 38)">
            <circle cx="55" cy="46" r="35" fill="#ffffff" stroke="#1e3a8a" stroke-width="2.5"/>
            <circle cx="55" cy="46" r="28" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.2"/>
            <path d="M33 60 C39 54, 48 54, 55 59 C62 54, 71 54, 77 60 L77 43 C71 38, 62 38, 55 43 C48 38, 39 38, 33 43 Z"
                  fill="#ffffff" stroke="#1d4ed8" stroke-width="2" stroke-linejoin="round"/>
            <polygon points="55,18 60,33 75,38 60,43 55,58 50,43 35,38 50,33" fill="#d97706" opacity="0.92"/>
            <circle cx="55" cy="38" r="4.2" fill="#ffffff" stroke="#1e3a8a" stroke-width="1.8"/>
        </g>

        <rect x="16" y="124" width="153" height="78" rx="8" fill="#ffffff" stroke="#0d9488" stroke-width="1.6"/>
        <circle cx="92.5" cy="142" r="11" fill="#ccfbf1"/>
        <path d="M86 146 C86 137, 99 137, 99 146" fill="none" stroke="#0f766e" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="92.5" cy="145" r="2" fill="#0f766e"/>
        <text x="92.5" y="168" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#0f766e" text-anchor="middle">{p1[0]}</text>
        <text x="92.5" y="182" font-family="{font_fam}" font-size="7.8" fill="#475569" text-anchor="middle">{p1[1]}</text>
        <rect x="28" y="190" width="129" height="5" rx="2.5" fill="#ccfbf1"/>
        <rect x="28" y="190" width="88" height="5" rx="2.5" fill="#0d9488"/>

        <rect x="181" y="124" width="153" height="78" rx="8" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.6"/>
        <circle cx="257.5" cy="142" r="11" fill="#dbeafe"/>
        <rect x="251.5" y="136" width="12" height="12" rx="2" fill="none" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="257.5" y="168" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{p2[0]}</text>
        <text x="257.5" y="182" font-family="{font_fam}" font-size="7.8" fill="#475569" text-anchor="middle">{p2[1]}</text>
        <rect x="193" y="190" width="129" height="5" rx="2.5" fill="#dbeafe"/>
        <rect x="193" y="190" width="96" height="5" rx="2.5" fill="#1d4ed8"/>

        <rect x="346" y="124" width="153" height="78" rx="8" fill="#ffffff" stroke="#7c3aed" stroke-width="1.6"/>
        <circle cx="422.5" cy="142" r="11" fill="#f3e8ff"/>
        <polygon points="422.5,134 425,139 430,140 426,144 427,149 422.5,146 418,149 419,144 415,140 420,139"
                 fill="none" stroke="#7c3aed" stroke-width="1.5"/>
        <text x="422.5" y="168" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#6d28d9" text-anchor="middle">{p3[0]}</text>
        <text x="422.5" y="182" font-family="{font_fam}" font-size="7.8" fill="#475569" text-anchor="middle">{p3[1]}</text>
        <rect x="358" y="190" width="129" height="5" rx="2.5" fill="#f3e8ff"/>
        <rect x="358" y="190" width="92" height="5" rx="2.5" fill="#7c3aed"/>

        <rect x="511" y="124" width="153" height="78" rx="8" fill="#ffffff" stroke="#d97706" stroke-width="1.6"/>
        <circle cx="587.5" cy="142" r="11" fill="#fef3c7"/>
        <path d="M581 146 L585 140 L589 143 L594 136" fill="none" stroke="#d97706" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="587.5" y="168" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#b45309" text-anchor="middle">{p4[0]}</text>
        <text x="587.5" y="182" font-family="{font_fam}" font-size="7.8" fill="#475569" text-anchor="middle">{p4[1]}</text>
        <rect x="523" y="190" width="129" height="5" rx="2.5" fill="#fef3c7"/>
        <rect x="523" y="190" width="102" height="5" rx="2.5" fill="#d97706"/>
    </svg>
    """


def _svg_welcome_reading_journey(is_bn: bool = False) -> str:
    """SVG-03: Page 2 Child-Friendly 4-Step Reading & Action Journey Diagram."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    s1 = ("ধাপ ১: তথ্যের উৎস দেখো", "শারীরিক ছাপ ও প্রশ্নপত্র আলাদা", "কোনটি সম্পন্ন ও অপেক্ষমান জানো") if is_bn else ("Step 1: Check Provenance", "Anatomy vs. Self-Report", "See what is completed vs. pending")
    s2 = ("ধাপ ২: শিখন কৌশল বোঝো", "ছবি, আলোচনা ও হাতে-কলমে কাজ", "বহু-মাধ্যম অধ্যয়নের অভ্যাস") if is_bn else ("Step 2: Explore Study Tools", "Diagrams, Dialogue & Doing", "Combine multimodal study habits")
    s3 = ("ধাপ ৩: কৌতূহল ও প্রজেক্ট", "প্রিয় বিষয় ও সহপাঠ্যক্রমিক ক্লাব", "নতুন বিষয়ে ভয় না পেয়ে চেষ্টা") if is_bn else ("Step 3: Try Fun Projects", "Subjects, Clubs & Hobbies", "Grow new skills through practice")
    s4 = ("ধাপ ৪: ৩০/৯০/১৮০ দিন", "দৈনিক ৪৫ মিনিটের পোমোডোরো", "অভিভাবক ও শিক্ষকের সাথে পর্যালোচনা") if is_bn else ("Step 4: Build Daily Habits", "30 / 90 / 180-Day Milestones", "Review progress with family & teachers")

    return f"""
    <svg width="100%" height="106" viewBox="0 0 680 112" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="4" width="156" height="104" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <circle cx="80" cy="24" r="11" fill="#1d4ed8"/>
        <text x="80" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{'১' if is_bn else '1'}</text>
        <text x="80" y="54" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{s1[0]}</text>
        <text x="80" y="72" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#334155" text-anchor="middle">{s1[1]}</text>
        <text x="80" y="90" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{s1[2]}</text>

        <line x1="160" y1="56" x2="172" y2="56" stroke="#64748b" stroke-width="2"/>
        <polygon points="174,56 168,52 168,60" fill="#64748b"/>

        <rect x="176" y="4" width="156" height="104" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <circle cx="254" cy="24" r="11" fill="#0d9488"/>
        <text x="254" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{'২' if is_bn else '2'}</text>
        <text x="254" y="54" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{s2[0]}</text>
        <text x="254" y="72" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#334155" text-anchor="middle">{s2[1]}</text>
        <text x="254" y="90" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{s2[2]}</text>

        <line x1="334" y1="56" x2="346" y2="56" stroke="#64748b" stroke-width="2"/>
        <polygon points="348,56 342,52 342,60" fill="#64748b"/>

        <rect x="350" y="4" width="156" height="104" rx="8" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.6"/>
        <circle cx="428" cy="24" r="11" fill="#7c3aed"/>
        <text x="428" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{'৩' if is_bn else '3'}</text>
        <text x="428" y="54" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#6d28d9" text-anchor="middle">{s3[0]}</text>
        <text x="428" y="72" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#334155" text-anchor="middle">{s3[1]}</text>
        <text x="428" y="90" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{s3[2]}</text>

        <line x1="508" y1="56" x2="520" y2="56" stroke="#64748b" stroke-width="2"/>
        <polygon points="522,56 516,52 516,60" fill="#64748b"/>

        <rect x="524" y="4" width="154" height="104" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
        <circle cx="601" cy="24" r="11" fill="#d97706"/>
        <text x="601" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{'৪' if is_bn else '4'}</text>
        <text x="601" y="54" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#b45309" text-anchor="middle">{s4[0]}</text>
        <text x="601" y="72" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#334155" text-anchor="middle">{s4[1]}</text>
        <text x="601" y="90" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{s4[2]}</text>
    </svg>
    """


def _svg_evidence_architecture_diagram(is_bn: bool = False) -> str:
    """SVG-04: Page 3 Three-Tier Evidence & Scientific Separation Firewall."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    t1 = ("স্তর ১: শারীরবৃত্তীয় পর্যবেক্ষণ", "দশ আঙুলের ছাপ ও রেখার রূপতত্ত্ব", "কেবল শারীরিক নথিবদ্ধকরণ (অ-অনুমানমূলক)") if is_bn else ("Tier 1: Physical Biometrics", "10-Finger Ridge Morphology", "Anatomical Documentation Only")
    t2 = ("স্তর ২: স্ব-প্রতিবেদিত প্রশ্নপত্র", "আচরণগত প্রতিফলন ও শিখন পছন্দ", "শিক্ষার্থীর বর্তমান আগ্রহ ও অধ্যয়ন অভ্যাস") if is_bn else ("Tier 2: Self-Report Inventory", "Learning Preferences & Interests", "Reported Habits & Activity Reflections")
    t3 = ("স্তর ৩: কাউন্সেলিং ও কর্মপরিকল্পনা", "ক্যারিয়ার অন্বেষণ ও ৩০/৯০/১৮০ দিন", "বাস্তবসম্মত লক্ষ্য ও অভিভাবক-শিক্ষক সহায়তা") if is_bn else ("Tier 3: Actionable Guidance", "Career Exploration & Milestones", "30/90/180-Day Goals & Study Support")

    return f"""
    <svg width="100%" height="102" viewBox="0 0 680 114" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="676" height="110" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>

        <rect x="14" y="12" width="194" height="88" rx="7" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <rect x="14" y="12" width="194" height="24" rx="7" fill="#0d9488"/>
        <text x="111" y="28" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t1[0]}</text>
        <text x="111" y="56" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{t1[1]}</text>
        <text x="111" y="77" font-family="{font_fam}" font-size="9.6" fill="#334155" text-anchor="middle">{t1[2]}</text>

        <rect x="218" y="12" width="26" height="88" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="4,2"/>
        <line x1="231" y1="20" x2="231" y2="92" stroke="#dc2626" stroke-width="2" stroke-dasharray="3,3"/>
        <circle cx="231" cy="56" r="8" fill="#dc2626"/>
        <line x1="227" y1="52" x2="235" y2="60" stroke="#ffffff" stroke-width="2"/>
        <line x1="235" y1="52" x2="227" y2="60" stroke="#ffffff" stroke-width="2"/>

        <rect x="254" y="12" width="196" height="88" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <rect x="254" y="12" width="196" height="24" rx="7" fill="#1d4ed8"/>
        <text x="352" y="28" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t2[0]}</text>
        <text x="352" y="56" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{t2[1]}</text>
        <text x="352" y="77" font-family="{font_fam}" font-size="9.6" fill="#334155" text-anchor="middle">{t2[2]}</text>

        <line x1="453" y1="56" x2="467" y2="56" stroke="#1d4ed8" stroke-width="2.2"/>
        <polygon points="470,56 463,51 463,61" fill="#1d4ed8"/>

        <rect x="472" y="12" width="194" height="88" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
        <rect x="472" y="12" width="194" height="24" rx="7" fill="#d97706"/>
        <text x="569" y="28" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t3[0]}</text>
        <text x="569" y="56" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#b45309" text-anchor="middle">{t3[1]}</text>
        <text x="569" y="77" font-family="{font_fam}" font-size="9.6" fill="#334155" text-anchor="middle">{t3[2]}</text>
    </svg>
    """


def _svg_report_roadmap_6parts(
    is_bn: bool = False,
    active_parts: Tuple[int, ...] = (1, 2),
) -> str:
    """
    SVG-05: Page 4 Six-Part Report Architecture Roadmap.
    Highlights active parts in the current edition (e.g., Parts I & II in P3-A,
    or Parts I, II & IV in P3-B) and shows modular slots for remaining parts.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    active_lbl = "সক্রিয় (Active)" if is_bn else "Active in Edition"
    parts = [
        (1, "পর্ব ১ (Part I)", "পরিচিতি ও সারসংক্ষেপ", active_lbl if 1 in active_parts else "মডুলার স্লট (P3-A)")
        if is_bn
        else (1, "Part I: Foundation", "Profile & Summary", active_lbl if 1 in active_parts else "Modular Slot (P3-A)"),
        (2, "পর্ব ২ (Part II)", "শারীরবৃত্তীয় গ্যালারি", active_lbl if 2 in active_parts else "মডুলার স্লট (P3-A)")
        if is_bn
        else (2, "Part II: Biometrics", "Anatomy & 10 Digits", active_lbl if 2 in active_parts else "Modular Slot (P3-A)"),
        (3, "পর্ব ৩ (Part III)", "শিখন ও অধ্যয়ন অভ্যাস", active_lbl if 3 in active_parts else "মডুলার স্লট (P3-C)")
        if is_bn
        else (3, "Part III: Study Habits", "Modalities & Reflection", active_lbl if 3 in active_parts else "Modular Slot (P3-C)"),
        (4, "পর্ব ৪ (Part IV)", "৮টি কার্যক্রমের ক্ষেত্র", active_lbl if 4 in active_parts else "মডুলার স্লট (P3-B)")
        if is_bn
        else (4, "Part IV: 8 Domains", "Activity Interests", active_lbl if 4 in active_parts else "Modular Slot (P3-B)"),
        (5, "পর্ব ৫ (Part V)", "বিষয় ও ক্যারিয়ার ধারা", active_lbl if 5 in active_parts else "মডুলার স্লট (P3-D)")
        if is_bn
        else (5, "Part V: Pathways", "Streams & Careers", active_lbl if 5 in active_parts else "Modular Slot (P3-D)"),
        (6, "পর্ব ৬ (Part VI)", "উন্নয়ন পরিকল্পনা", active_lbl if 6 in active_parts else "মডুলার স্লট (P3-E/F)")
        if is_bn
        else (6, "Part VI: Action Plan", "Goals & Governance", active_lbl if 6 in active_parts else "Modular Slot (P3-E/F)"),
    ]

    boxes_svg = ""
    for idx, (p_num, p_title, p_sub, p_state) in enumerate(parts):
        x = 6 + idx * 112
        is_active = p_num in active_parts
        if p_num == 1:
            bg, stroke, hdr_bg = ("#eff6ff", "#1d4ed8", "#1e3a8a") if is_active else ("#f8fafc", "#cbd5e1", "#64748b")
        elif p_num == 2:
            bg, stroke, hdr_bg = ("#f0fdfa", "#0d9488", "#0f766e") if is_active else ("#f8fafc", "#cbd5e1", "#64748b")
        elif p_num == 4:
            bg, stroke, hdr_bg = ("#faf5ff", "#7c3aed", "#6d28d9") if is_active else ("#f8fafc", "#cbd5e1", "#64748b")
        else:
            bg, stroke, hdr_bg = ("#fffbeb", "#d97706", "#b45309") if is_active else ("#f8fafc", "#cbd5e1", "#64748b")
        badge_bg = "#dcfce7" if is_active else "#e2e8f0"
        badge_fg = "#15803d" if is_active else "#475569"
        cx = x + 53
        boxes_svg += f"""
        <rect x="{x}" y="6" width="106" height="76" rx="7" fill="{bg}" stroke="{stroke}" stroke-width="1.5"/>
        <rect x="{x}" y="6" width="106" height="21" rx="7" fill="{hdr_bg}"/>
        <text x="{cx}" y="20" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{p_title}</text>
        <text x="{cx}" y="44" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#0f172a" text-anchor="middle">{p_sub}</text>
        <rect x="{x+8}" y="55" width="90" height="19" rx="4" fill="{badge_bg}"/>
        <text x="{cx}" y="68" font-family="{font_fam}" font-size="8.6" font-weight="bold" fill="{badge_fg}" text-anchor="middle">{p_state}</text>
        """

    return f"""
    <svg width="100%" height="84" viewBox="0 0 680 88" xmlns="http://www.w3.org/2000/svg">
        {boxes_svg}
    </svg>
    """


def _svg_executive_snapshot_gauges(ctx: Dict[str, Any]) -> str:
    """SVG-06: Page 5 Four-Panel Executive Snapshot Status Strip."""
    is_bn = ctx["is_bn"]
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    fp = ctx["fp_summary"]
    q_eval = ctx["q_eval"]
    goals_count = len(ctx["all_goals"])

    def fmt_n(v: Any) -> str:
        return to_bengali_digits(str(v)) if is_bn else str(v)

    r_code = ctx.get("overall_readiness_code", ctx["report_mode"])
    if r_code == "COMPLETE_REPORT":
        mode_lbl = "পূর্ণাঙ্গ প্রস্তুত" if is_bn else "COMPLETE REPORT"
        mode_sub = "সকল মূল তথ্য যাচাইকৃত" if is_bn else "All Core Intakes Verified"
        mode_stroke = "#16a34a"
        mode_bg = "#f0fdf4"
    elif r_code == "QUESTIONNAIRE_COMPLETE_BIOMETRICS_PENDING":
        mode_lbl = "প্রশ্নপত্র সম্পন্ন" if is_bn else "SURVEY COMPLETE"
        mode_sub = "ছাপ পর্যালোচনা অপেক্ষমান" if is_bn else "Biometric Review Pending"
        mode_stroke = "#1d4ed8"
        mode_bg = "#eff6ff"
    elif r_code == "BIOMETRICS_VERIFIED_QUESTIONNAIRE_PENDING":
        mode_lbl = "ছাপ যাচাইকৃত" if is_bn else "BIOMETRICS READY"
        mode_sub = "প্রশ্নপত্র জমা অপেক্ষমান" if is_bn else "Survey Intake Pending"
        mode_stroke = "#d97706"
        mode_bg = "#fffbeb"
    else:
        mode_lbl = "সংক্ষিপ্ত / আংশিক মোড" if is_bn else "SUMMARY / PENDING"
        mode_sub = "পূর্ণ প্রশ্নপত্র/ছাপ অপেক্ষমান" if is_bn else "Awaiting Full Intake"
        mode_stroke = "#d97706"
        mode_bg = "#fffbeb"

    fp_val = f"{fmt_n(fp['classified_count'])} / {fmt_n(10)}"
    fp_sub = f"{'অপেক্ষমান:' if is_bn else 'Awaiting:'} {fmt_n(fp['awaiting_review_count'])} • {'সংগৃহীত নয়:' if is_bn else 'Missing:'} {fmt_n(fp['not_captured_count'])}"

    q_stat = q_eval.get("completion_status", "UNASSESSED")
    q_sub = (
        f"{'সংস্করণ' if is_bn else 'Version'} v{fmt_n(q_eval.get('version') or 1)}"
        if q_eval.get("has_questionnaire")
        else ("জমা দেওয়া হয়নি" if is_bn else "Not Yet Submitted")
    )

    g_val = f"{fmt_n(goals_count)} {'টি লক্ষ্য' if is_bn else 'Registered'}"
    g_sub = ("৩০ / ৯০ / ১৮০ দিনের পরিকল্পনা" if is_bn else "30 / 90 / 180-Day Plan")

    return f"""
    <svg width="100%" height="78" viewBox="0 0 680 82" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="4" width="161" height="74" rx="8" fill="{mode_bg}" stroke="{mode_stroke}" stroke-width="1.6"/>
        <text x="82.5" y="23" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#475569" text-anchor="middle">{'১. সামগ্রিক প্রস্তুতি' if is_bn else '1. OVERALL READINESS'}</text>
        <text x="82.5" y="45" font-family="{font_fam}" font-size="10.2" font-weight="bold" fill="#0f172a" text-anchor="middle">{mode_lbl}</text>
        <text x="82.5" y="64" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{mode_sub}</text>

        <rect x="173" y="4" width="161" height="74" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <text x="253.5" y="23" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{'২. যাচাইকৃত আঙুলের ছাপ' if is_bn else '2. VERIFIED FINGERPRINTS'}</text>
        <text x="253.5" y="45" font-family="{font_fam}" font-size="11.5" font-weight="bold" fill="#0f766e" text-anchor="middle">{fp_val}</text>
        <text x="253.5" y="64" font-family="{font_fam}" font-size="7.8" fill="#334155" text-anchor="middle">{fp_sub}</text>

        <rect x="344" y="4" width="161" height="74" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <text x="424.5" y="23" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{'৩. প্রশ্নপত্রের স্থিতি' if is_bn else '3. QUESTIONNAIRE STATE'}</text>
        <text x="424.5" y="45" font-family="{font_fam}" font-size="10.5" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{q_stat}</text>
        <text x="424.5" y="64" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{q_sub}</text>

        <rect x="515" y="4" width="163" height="74" rx="8" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.6"/>
        <text x="596.5" y="23" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#6d28d9" text-anchor="middle">{'৪. উন্নয়ন লক্ষ্যমাত্রা' if is_bn else '4. DEVELOPMENT GOALS'}</text>
        <text x="596.5" y="45" font-family="{font_fam}" font-size="10.5" font-weight="bold" fill="#6d28d9" text-anchor="middle">{g_val}</text>
        <text x="596.5" y="64" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{g_sub}</text>
    </svg>
    """


def _svg_study_habits_ecosystem(is_bn: bool = False) -> str:
    """SVG-07: Page 6 Multimodal Study Habits Ecosystem Diagram."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    hdr = "বহু-মাধ্যম অধ্যয়ন চক্র (বিজ্ঞানসম্মত শিখন অভ্যাস ও অভিভাবক-শিক্ষক সমন্বয়)" if is_bn else "Multimodal Study Habits Ecosystem — Combining Visual, Verbal, Hands-On & Reflective Practice"
    b1 = ("দৃশ্যগত মানচিত্র", "মাইন্ড-ম্যাপ ও প্রবাহচিত্র", "ধারণার কাঠামোগত সংযোগ") if is_bn else ("Visual Concept Mapping", "Diagrams & Flowcharts", "Organize complex ideas spatially")
    b2 = ("সক্রিয় পুনরাবৃত্তি", "নিজের ভাষায় ব্যাখ্যা ও কুইজ", "দীর্ঘমেয়াদী স্মৃতিতে সংরক্ষণ") if is_bn else ("Active Recall & Dialogue", "Feynman Peer Teaching", "Test understanding aloud & in writing")
    b3 = ("হাতে-কলমে প্রয়োগ", "ল্যাব পরীক্ষা ও মডেল তৈরি", "তত্ত্বের সাথে বাস্তবের মেলবন্ধন") if is_bn else ("Hands-On Prototyping", "Experiments & Building", "Connect theory to real-world models")
    b4 = ("মনোযোগ ও লক্ষ্য ট্র্যাকিং", "৪৫ মিনিটের পোমোডোরো সেশন", "নিয়মিত অগ্রগতি পর্যালোচনা") if is_bn else ("Focused Pomodoro Blocks", "45-Min Distraction-Free Study", "Track weekly goals & error logs")

    return f"""
    <svg width="100%" height="136" viewBox="0 0 680 142" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="676" height="138" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
        <rect x="14" y="10" width="652" height="22" rx="5" fill="#1e3a8a"/>
        <text x="340" y="25" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#ffffff" text-anchor="middle">{hdr}</text>

        <rect x="14" y="38" width="154" height="92" rx="7" fill="#ffffff" stroke="#0d9488" stroke-width="1.5"/>
        <circle cx="91" cy="58" r="13" fill="#ccfbf1"/>
        <rect x="83" y="51" width="16" height="14" rx="2" fill="none" stroke="#0f766e" stroke-width="2"/>
        <line x1="87" y1="56" x2="95" y2="56" stroke="#0f766e" stroke-width="1.8"/>
        <text x="91" y="86" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#0f766e" text-anchor="middle">{b1[0]}</text>
        <text x="91" y="102" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#334155" text-anchor="middle">{b1[1]}</text>
        <text x="91" y="118" font-family="{font_fam}" font-size="8" fill="#64748b" text-anchor="middle">{b1[2]}</text>

        <rect x="180" y="38" width="154" height="92" rx="7" fill="#ffffff" stroke="#1d4ed8" stroke-width="1.5"/>
        <circle cx="257" cy="58" r="13" fill="#dbeafe"/>
        <path d="M249 61 L257 49 L265 61 Z" fill="none" stroke="#1d4ed8" stroke-width="2"/>
        <text x="257" y="86" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{b2[0]}</text>
        <text x="257" y="102" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#334155" text-anchor="middle">{b2[1]}</text>
        <text x="257" y="118" font-family="{font_fam}" font-size="8" fill="#64748b" text-anchor="middle">{b2[2]}</text>

        <rect x="346" y="38" width="154" height="92" rx="7" fill="#ffffff" stroke="#d97706" stroke-width="1.5"/>
        <circle cx="423" cy="58" r="13" fill="#fef3c7"/>
        <circle cx="423" cy="58" r="6.5" fill="none" stroke="#d97706" stroke-width="2"/>
        <text x="423" y="86" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#b45309" text-anchor="middle">{b3[0]}</text>
        <text x="423" y="102" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#334155" text-anchor="middle">{b3[1]}</text>
        <text x="423" y="118" font-family="{font_fam}" font-size="8" fill="#64748b" text-anchor="middle">{b3[2]}</text>

        <rect x="512" y="38" width="154" height="92" rx="7" fill="#ffffff" stroke="#7c3aed" stroke-width="1.5"/>
        <circle cx="589" cy="58" r="13" fill="#f3e8ff"/>
        <circle cx="589" cy="58" r="7" fill="none" stroke="#7c3aed" stroke-width="1.8"/>
        <line x1="589" y1="58" x2="589" y2="53" stroke="#7c3aed" stroke-width="1.8"/>
        <line x1="589" y1="58" x2="593" y2="58" stroke="#7c3aed" stroke-width="1.8"/>
        <text x="589" y="86" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#6d28d9" text-anchor="middle">{b4[0]}</text>
        <text x="589" y="102" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#334155" text-anchor="middle">{b4[1]}</text>
        <text x="589" y="118" font-family="{font_fam}" font-size="8" fill="#64748b" text-anchor="middle">{b4[2]}</text>
    </svg>
    """


def _svg_epidermal_cross_section_and_timeline(is_bn: bool = False) -> str:
    """
    SVG-08: Page 7 Two-Panel Scientific Illustration:
    - Panel A (Left): Epidermal Friction Ridge Cross-Section (Epidermal Ridges, Sweat Pores,
      Dermal Papillae Pegs, Basal Layer).
    - Panel B (Right): Prenatal Weeks 13–19 Friction Ridge Morphogenesis Timeline.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    left_hdr = "ক. উপরিত্বকীয় ঘর্ষণ রেখার প্রস্থচ্ছেদ (Friction Ridge Skin)" if is_bn else "A. Epidermal Friction Ridge Cross-Section Anatomy"
    right_hdr = "খ. প্রাক-জন্ম ঘর্ষণ রেখা গঠন কালরেখা (Weeks 13 to 19)" if is_bn else "B. Prenatal Friction Ridge Morphogenesis Timeline (Weeks 13–19)"

    l1 = "১. উপরিত্বকীয় রেখা ও ঘর্মরন্ধ্র (Epidermal Ridges & Sweat Pores)" if is_bn else "1. Epidermal Friction Ridges & Sweat Pores (Surface)"
    l2 = "২. ডার্মাল প্যাপিলা (Dermal Papillae Interlocking Pegs)" if is_bn else "2. Dermal Papillae Interlocking Pegs (Structural Anchor)"
    l3 = "৩. অন্তঃত্বকীয় ভিত্তি স্তর (Subcutaneous Dermis Matrix)" if is_bn else "3. Deeper Dermis Matrix (Permanent Lifelong Template)"

    w1 = ("সপ্তাহ ১০–১২", "ভোলার প্যাড স্ফীতি", "আঙুলের ডগায় প্যাড গঠন") if is_bn else ("Weeks 10–12", "Volar Pad Swelling", "Fingertip pads form")
    w2 = ("সপ্তাহ ১৩–১৫", "প্রাথমিক রেখা সূচনা", "বেসাল স্তরে রেখার ভাঁজ") if is_bn else ("Weeks 13–15", "Primary Ridge Initiation", "Basal layer begins folding")
    w3 = ("সপ্তাহ ১৬–১৯", "স্থায়ী রূপতত্ত্ব সম্পন্ন", "আর্চ, লুপ ও হোর্ল স্থির") if is_bn else ("Weeks 16–19", "Pattern Finalization", "Arch, Loop & Whorl locked")

    return f"""
    <svg width="100%" height="162" viewBox="0 0 680 168" xmlns="http://www.w3.org/2000/svg">
        <!-- Left Panel: Cross-Section Anatomy -->
        <rect x="2" y="4" width="276" height="160" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>
        <rect x="2" y="4" width="276" height="24" rx="8" fill="#1e3a8a"/>
        <text x="140" y="20" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#ffffff" text-anchor="middle">{left_hdr}</text>

        <path d="M22 56 Q38 38 54 56 T86 56 T118 56 T150 56 T182 56 T214 56 T246 56 L258 56 L258 84 L22 84 Z"
              fill="#fde68a" stroke="#b45309" stroke-width="1.8"/>
        <circle cx="38" cy="47" r="2" fill="#b45309"/>
        <circle cx="102" cy="47" r="2" fill="#b45309"/>
        <circle cx="166" cy="47" r="2" fill="#b45309"/>
        <circle cx="230" cy="47" r="2" fill="#b45309"/>

        <path d="M22 84 Q38 70 54 84 T86 84 T118 84 T150 84 T182 84 T214 84 T246 84 L258 84 L258 110 L22 110 Z"
              fill="#fecdd3" stroke="#be123c" stroke-width="1.6"/>

        <text x="140" y="125" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#b45309" text-anchor="middle">{l1}</text>
        <text x="140" y="140" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#be123c" text-anchor="middle">{l2}</text>
        <text x="140" y="155" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{l3}</text>

        <!-- Right Panel: Prenatal Morphogenesis Timeline -->
        <rect x="290" y="4" width="388" height="160" rx="8" fill="#f8fafc" stroke="#0d9488" stroke-width="1.5"/>
        <rect x="290" y="4" width="388" height="24" rx="8" fill="#0f766e"/>
        <text x="484" y="20" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#ffffff" text-anchor="middle">{right_hdr}</text>

        <rect x="302" y="40" width="114" height="112" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
        <circle cx="359" cy="60" r="12" fill="#fef3c7" stroke="#d97706" stroke-width="1.5"/>
        <path d="M349 64 Q359 50 369 64" fill="none" stroke="#b45309" stroke-width="2"/>
        <text x="359" y="88" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#b45309" text-anchor="middle">{w1[0]}</text>
        <text x="359" y="105" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#0f172a" text-anchor="middle">{w1[1]}</text>
        <text x="359" y="124" font-family="{font_fam}" font-size="7.6" fill="#475569" text-anchor="middle">{w1[2]}</text>

        <line x1="418" y1="96" x2="425" y2="96" stroke="#0d9488" stroke-width="2"/>

        <rect x="427" y="40" width="114" height="112" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
        <circle cx="484" cy="60" r="12" fill="#dbeafe" stroke="#1d4ed8" stroke-width="1.5"/>
        <path d="M476 62 Q484 52 492 62 M478 66 Q484 58 490 66" fill="none" stroke="#1d4ed8" stroke-width="1.8"/>
        <text x="484" y="88" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{w2[0]}</text>
        <text x="484" y="105" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#0f172a" text-anchor="middle">{w2[1]}</text>
        <text x="484" y="124" font-family="{font_fam}" font-size="7.6" fill="#475569" text-anchor="middle">{w2[2]}</text>

        <line x1="543" y1="96" x2="550" y2="96" stroke="#0d9488" stroke-width="2"/>

        <rect x="552" y="40" width="114" height="112" rx="7" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
        <circle cx="609" cy="60" r="12" fill="#dcfce7" stroke="#16a34a" stroke-width="1.5"/>
        <circle cx="609" cy="60" r="6" fill="none" stroke="#15803d" stroke-width="1.8"/>
        <circle cx="609" cy="60" r="2.5" fill="#15803d"/>
        <text x="609" y="88" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#15803d" text-anchor="middle">{w3[0]}</text>
        <text x="609" y="105" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#0f172a" text-anchor="middle">{w3[1]}</text>
        <text x="609" y="124" font-family="{font_fam}" font-size="7.6" fill="#475569" text-anchor="middle">{w3[2]}</text>
    </svg>
    """


def _svg_pattern_landmarks_triptych(is_bn: bool = False) -> str:
    """
    SVG-09: Page 8 Three-Panel Primary Pattern Archetypes (Arch, Loop, Whorl)
    highlighting Core and Delta Triradius landmarks.
    Each card's explanatory copy is wrapped onto measured 2-line blocks strictly
    inside its 218px card width (>= 18pt inner side margins, >= 8.2pt print font).
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    if is_bn:
        arch_t = (
            "১. আর্চ পরিবার • ডেল্টা = ০",
            "ঢেউয়ের মতো একপাশ থেকে",
            "অন্যপাশে রেখার প্রবাহ",
            "কোনো কেন্দ্রীয় কোর বা",
            "লাল ডেল্টা কোণ থাকে না",
        )
        loop_t = (
            "২. লুপ পরিবার • ডেল্টা = ১",
            "কেন্দ্রীয় কোর ঘিরে ইউ-টার্ন",
            "বাঁকানো রেখার প্রবাহ",
            "১টি সবুজ কোর বিন্দু ও",
            "১টি লাল ডেল্টা ত্রিভুজ",
        )
        whorl_t = (
            "৩. হোর্ল পরিবার • ডেল্টা ≥ ২",
            "কেন্দ্রীয় বৃত্তাকার বা সর্পিল",
            "রেখার পূর্ণ আবর্তন",
            "১টি কেন্দ্রীয় কোর ও",
            "২টি বা বেশি লাল ডেল্টা",
        )
    else:
        arch_t = (
            "1. Arch Family (Delta = 0)",
            "Wave-like ridge flow across",
            "the fingertip without loops",
            "Zero central core landmark",
            "&amp; zero delta triradii",
        )
        loop_t = (
            "2. Loop Family (Delta = 1)",
            "Recurving ridges turn back",
            "around a central core point",
            "1 teal core landmark &amp;",
            "1 red delta triradius",
        )
        whorl_t = (
            "3. Whorl Family (Delta >= 2)",
            "Concentric or spiral ridge",
            "circuits enclosing the center",
            "1 central core surrounded",
            "by 2+ red delta triradii",
        )

    return f"""
    <svg style="width:100%; height:auto; display:block;" viewBox="0 0 680 226" xmlns="http://www.w3.org/2000/svg">
        <!-- Arch Panel -->
        <rect x="2" y="4" width="218" height="218" rx="9" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
        <g transform="translate(61, 10)">
            <path d="M2 78 Q50 10 98 78" fill="none" stroke="#b45309" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M10 85 Q50 24 90 85" fill="none" stroke="#b45309" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M18 91 Q50 38 82 91" fill="none" stroke="#b45309" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M26 96 Q50 52 74 96" fill="none" stroke="#b45309" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M35 100 Q50 66 65 100" fill="none" stroke="#b45309" stroke-width="2.4" stroke-linecap="round"/>
        </g>
        <text x="111" y="129" font-family="{font_fam}" font-size="11.8" font-weight="bold" fill="#b45309" text-anchor="middle">{arch_t[0]}</text>
        <text x="111" y="150" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{arch_t[1]}</text>
        <text x="111" y="166" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{arch_t[2]}</text>
        <text x="111" y="188" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{arch_t[3]}</text>
        <text x="111" y="204" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{arch_t[4]}</text>

        <!-- Loop Panel -->
        <rect x="231" y="4" width="218" height="218" rx="9" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <g transform="translate(290, 10)">
            <path d="M92 82 C92 14, 14 14, 20 68 C22 86, 56 88, 94 90" fill="none" stroke="#0f766e" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M90 73 C84 28, 28 28, 30 64 C32 76, 58 78, 90 81" fill="none" stroke="#0f766e" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M86 64 C76 42, 42 42, 44 61 C46 70, 62 70, 86 72" fill="none" stroke="#0f766e" stroke-width="2.6" stroke-linecap="round"/>
            <circle cx="56" cy="55" r="4" fill="#0d9488"/>
            <polygon points="14,77 23,91 5,91" fill="#dc2626"/>
        </g>
        <text x="340" y="129" font-family="{font_fam}" font-size="11.8" font-weight="bold" fill="#0f766e" text-anchor="middle">{loop_t[0]}</text>
        <text x="340" y="150" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{loop_t[1]}</text>
        <text x="340" y="166" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{loop_t[2]}</text>
        <text x="340" y="188" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{loop_t[3]}</text>
        <text x="340" y="204" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{loop_t[4]}</text>

        <!-- Whorl Panel -->
        <rect x="460" y="4" width="218" height="218" rx="9" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <g transform="translate(522, 10)">
            <circle cx="47" cy="54" r="37" fill="none" stroke="#1e3a8a" stroke-width="2.5"/>
            <circle cx="47" cy="54" r="27" fill="none" stroke="#1e3a8a" stroke-width="2.5"/>
            <circle cx="47" cy="54" r="17" fill="none" stroke="#1e3a8a" stroke-width="2.5"/>
            <circle cx="47" cy="54" r="8" fill="none" stroke="#1d4ed8" stroke-width="2.5"/>
            <circle cx="47" cy="54" r="3.5" fill="#1d4ed8"/>
            <polygon points="7,79 16,93 -2,93" fill="#dc2626"/>
            <polygon points="87,79 96,93 78,93" fill="#dc2626"/>
        </g>
        <text x="569" y="129" font-family="{font_fam}" font-size="11.8" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{whorl_t[0]}</text>
        <text x="569" y="150" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{whorl_t[1]}</text>
        <text x="569" y="166" font-family="{font_fam}" font-size="11.0" fill="#1e293b" text-anchor="middle">{whorl_t[2]}</text>
        <text x="569" y="188" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{whorl_t[3]}</text>
        <text x="569" y="204" font-family="{font_fam}" font-size="10.8" fill="#475569" text-anchor="middle">{whorl_t[4]}</text>
    </svg>
    """


def _svg_hand_orientation_right(is_bn: bool = False) -> str:
    """SVG-10: Page 9 Right-Hand Palmar Orientation Strip (Digits R1 to R5) — >=8.5pt print legibility."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    digits = [
        ("R1", "ডান বৃদ্ধাঙ্গুলি" if is_bn else "Right Thumb"),
        ("R2", "ডান তর্জনী" if is_bn else "Right Index"),
        ("R3", "ডান মধ্যমা" if is_bn else "Right Middle"),
        ("R4", "ডান অনামিকা" if is_bn else "Right Ring"),
        ("R5", "ডান কনিষ্ঠা" if is_bn else "Right Little"),
    ]
    pills = ""
    for idx, (code, lbl) in enumerate(digits):
        x = 12 + idx * 133
        cx = x + 64
        pills += f"""
        <rect x="{x}" y="8" width="125" height="40" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.4"/>
        <circle cx="{x+19}" cy="28" r="12" fill="#1e3a8a"/>
        <text x="{x+19}" y="32" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{code}</text>
        <text x="{cx+12}" y="32" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{lbl}</text>
        """
    return f"""
    <svg width="100%" height="56" viewBox="0 0 680 56" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="676" height="52" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
        {pills}
    </svg>
    """


def _svg_hand_orientation_left(is_bn: bool = False) -> str:
    """SVG-11: Page 10 Left-Hand Palmar Orientation Strip (Digits L1 to L5) — >=8.5pt print legibility."""
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    digits = [
        ("L1", "বাম বৃদ্ধাঙ্গুলি" if is_bn else "Left Thumb"),
        ("L2", "বাম তর্জনী" if is_bn else "Left Index"),
        ("L3", "বাম মধ্যমা" if is_bn else "Left Middle"),
        ("L4", "বাম অনামিকা" if is_bn else "Left Ring"),
        ("L5", "বাম কনিষ্ঠা" if is_bn else "Left Little"),
    ]
    pills = ""
    for idx, (code, lbl) in enumerate(digits):
        x = 12 + idx * 133
        cx = x + 64
        pills += f"""
        <rect x="{x}" y="8" width="125" height="40" rx="7" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.4"/>
        <circle cx="{x+19}" cy="28" r="12" fill="#0f766e"/>
        <text x="{x+19}" y="32" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{code}</text>
        <text x="{cx+12}" y="32" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{lbl}</text>
        """
    return f"""
    <svg width="100%" height="56" viewBox="0 0 680 56" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="676" height="52" rx="8" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2"/>
        {pills}
    </svg>
    """


def _svg_mi_polar_radar(mi_domains: Dict[str, Any], is_bn: bool = False) -> str:
    """
    SVG-17: Canonical Page 16 Large-Format Eight-Axis Polar Radar Chart (`1:1` viewBox to PDF
    points scale so every essential label renders at >= 8.2 pt–10.5 pt in the final A4 PDF):
      - Concentric rings clearly labeled at 25%, 50%, 75%, and 100%.
      - Eight full readable axis labels in English or Bengali without boundary overlap.
      - Preserves valid zero (0.0% plotted at center node), partial, and pending states.
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    axes = [
        ("logical_mathematical", "২. যৌক্তিক ও গাণিতিক" if is_bn else "2. Logical-Math"),
        ("linguistic", "১. ভাষাগত ও সাহিত্যিক" if is_bn else "1. Linguistic-Verbal"),
        ("visual_spatial", "৩. স্থানিক ও নকশা" if is_bn else "3. Visual-Spatial"),
        ("bodily_kinesthetic", "৪. শারীরিক ও ব্যবহারিক" if is_bn else "4. Hands-On Maker"),
        ("musical", "৫. সঙ্গীত ও ছন্দময়" if is_bn else "5. Musical-Rhythmic"),
        ("interpersonal", "৬. আন্তঃব্যক্তিক ও দলগত" if is_bn else "6. Interpersonal"),
        ("intrapersonal", "৭. আত্ম-মনন ও লক্ষ্য" if is_bn else "7. Intrapersonal"),
        ("naturalistic", "৮. প্রকৃতি ও পরিবেশ" if is_bn else "8. Naturalistic"),
    ]
    cx, cy = 250.0, 148.0
    max_r = 82.0

    rings_svg = ""
    ring_labels_svg = ""
    for pct, r_lbl in ((0.25, "25%"), (0.50, "50%"), (0.75, "75%"), (1.0, "100%")):
        rr = max_r * pct
        stroke_col = "#94a3b8" if pct in (0.50, 1.0) else "#cbd5e1"
        dash_attr = "" if pct == 1.0 else ' stroke-dasharray="3,2"'
        rings_svg += (
            f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" '
            f'stroke="{stroke_col}" stroke-width="1.2"{dash_attr}/>'
        )
        # Place 25%, 50%, 75%, 100% ring scale pills along upper-left ray (-113 deg);
        # drawn ABOVE spokes_svg so radial spokes never cut across the ring labels
        ang_lbl = math.radians(-113.0)
        rx = cx + rr * math.cos(ang_lbl) - (10.0 if pct == 0.25 else 0.0)
        ry = cy + rr * math.sin(ang_lbl) - (3.5 if pct == 0.25 else 0.0)
        lbl_s = to_bengali_digits(r_lbl) if is_bn else r_lbl
        ring_labels_svg += f"""
        <rect x="{rx-21:.1f}" y="{ry-8.5:.1f}" width="42" height="16.5" rx="4" fill="#ffffff" fill-opacity="0.96" stroke="#cbd5e1" stroke-width="0.9"/>
        <text x="{rx:.1f}" y="{ry+3.6:.1f}" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#1e293b" text-anchor="middle">{lbl_s}</text>
        """

    spokes_svg = ""
    labels_svg = ""
    poly_pts = []
    dots_svg = ""

    for idx, (k, lbl) in enumerate(axes):
        angle = -math.pi / 2.0 + idx * (2.0 * math.pi / 8.0)
        x_end = cx + max_r * math.cos(angle)
        y_end = cy + max_r * math.sin(angle)
        spokes_svg += f'<line x1="{cx}" y1="{cy}" x2="{x_end:.1f}" y2="{y_end:.1f}" stroke="#cbd5e1" stroke-width="1.2"/>'

        if idx == 0:  # Top (Logical-Math)
            lx, ly, anchor = cx, cy - max_r - 12.0, "middle"
        elif idx == 4:  # Bottom (Musical)
            lx, ly, anchor = cx, cy + max_r + 18.0, "middle"
        elif idx in (1, 2, 3):  # Right side
            pad = 12.0 if idx == 2 else 10.0
            lx = x_end + pad
            ly = y_end + (3.5 if idx == 2 else (-3.0 if idx == 1 else 10.0))
            anchor = "start"
        else:  # Left side (5, 6, 7)
            pad = 12.0 if idx == 6 else 10.0
            lx = x_end - pad
            ly = y_end + (3.5 if idx == 6 else (10.0 if idx == 5 else -3.0))
            anchor = "end"

        labels_svg += (
            f'<text x="{lx:.1f}" y="{ly:.1f}" font-family="{font_fam}" '
            f'font-size="11.8" font-weight="bold" fill="#1e3a8a" text-anchor="{anchor}">{lbl}</text>'
        )

        entry = mi_domains.get(k) if isinstance(mi_domains.get(k), dict) else {}
        sc = entry.get("score")
        if sc is not None:
            sc_clamped = max(0.0, min(100.0, float(sc)))
            val_r = max_r * (sc_clamped / 100.0)
            px = cx + val_r * math.cos(angle)
            py = cy + val_r * math.sin(angle)
            poly_pts.append((px, py))
            dot_fill = "#64748b" if sc_clamped == 0.0 else "#0d9488"
            dots_svg += (
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" '
                f'fill="{dot_fill}" stroke="#ffffff" stroke-width="1.5"/>'
            )

    if len(poly_pts) >= 3:
        pts_str = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in poly_pts)
        poly_svg = f'<polygon points="{pts_str}" fill="#0d9488" fill-opacity="0.24" stroke="#0d9488" stroke-width="2.4"/>{dots_svg}'
    elif len(poly_pts) > 0:
        poly_svg = dots_svg
    else:
        pend_txt = "প্রশ্নপত্র অপেক্ষমান" if is_bn else "Awaiting Responses"
        poly_svg = f"""
        <rect x="{cx-76:.1f}" y="{cy-10:.1f}" width="152" height="26" rx="6" fill="#ffffff" stroke="#94a3b8" stroke-width="1.5"/>
        <text x="{cx:.1f}" y="{cy+6.5:.1f}" font-family="{font_fam}" font-size="11.4" font-weight="bold" fill="#475569" text-anchor="middle">{pend_txt}</text>
        """

    title_txt = (
        "৮-ক্ষেত্রের স্ব-প্রতিবেদিত কার্যক্রমের আগ্রহ রাডার (০%–১০০%)"
        if is_bn
        else "8-Domain Self-Reported Activity Interest Polar Radar (0%–100%)"
    )
    leg_txt = (
        "সবুজ বহুভুজ = নথিবদ্ধ আগ্রহ • বৃত্ত = ২৫%, ৫০%, ৭৫%, ১০০% • কেন্দ্র = বৈধ ০.০%"
        if is_bn
        else "Teal Polygon = Reported Interest • Rings = 25%, 50%, 75%, 100% • Center = Valid 0.0%"
    )
    return f"""
    <svg style="width:100%; height:auto; max-height:92mm; display:block;" viewBox="0 0 500 292" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="496" height="288" rx="9" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.4"/>
        <rect x="2" y="2" width="496" height="28" rx="9" fill="#1e3a8a"/>
        <text x="250" y="20" font-family="{font_fam}" font-size="12.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{title_txt}</text>
        {rings_svg}
        {spokes_svg}
        {poly_svg}
        {ring_labels_svg}
        {labels_svg}
        <rect x="10" y="261" width="480" height="23" rx="5" fill="#f0fdfa" stroke="#99f6e4" stroke-width="1.1"/>
        <text x="250" y="276.5" font-family="{font_fam}" font-size="11.0" font-weight="bold" fill="#0f766e" text-anchor="middle">{leg_txt}</text>
    </svg>
    """


def _svg_activity_domain_header_badge(domain_key: str, color: str = "#1d4ed8", tint: str = "#eff6ff") -> str:
    """
    SVG-18..21: Eight distinct original vector educational icons for the 8 activity-interest domains
    rendered on Canonical Pages 17–20 (`SEC-13B` through `SEC-13E`).
    """
    if domain_key == "linguistic":
        # Open Book, Quill & Speech Dialogue
        glyph = f"""
        <path d="M12 31 C16 27, 21 27, 24 30 C27 27, 32 27, 36 31 L36 17 C32 14, 27 14, 24 17 C21 14, 16 14, 12 17 Z"
              fill="#ffffff" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>
        <line x1="24" y1="17" x2="24" y2="30" stroke="{color}" stroke-width="1.8"/>
        <path d="M29 10 L35 10 L32 14 Z" fill="{color}"/>
        """
    elif domain_key == "logical_mathematical":
        # Logic Abacus Frame, Nodes & Coordinate Axes
        glyph = f"""
        <rect x="12" y="12" width="24" height="24" rx="4" fill="#ffffff" stroke="{color}" stroke-width="2"/>
        <line x1="16" y1="19" x2="32" y2="19" stroke="{color}" stroke-width="1.6"/>
        <line x1="16" y1="27" x2="32" y2="27" stroke="{color}" stroke-width="1.6"/>
        <circle cx="20" cy="19" r="2.8" fill="{color}"/>
        <circle cx="27" cy="19" r="2.8" fill="{color}"/>
        <circle cx="24" cy="27" r="2.8" fill="{color}"/>
        """
    elif domain_key == "visual_spatial":
        # 3D Isometric Cube & Design Compass
        glyph = f"""
        <polygon points="24,10 36,17 24,24 12,17" fill="#ffffff" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
        <polygon points="12,17 24,24 24,36 12,29" fill="{tint}" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
        <polygon points="36,17 24,24 24,36 36,29" fill="#ffffff" stroke="{color}" stroke-width="1.8" stroke-linejoin="round"/>
        """
    elif domain_key == "bodily_kinesthetic":
        # Maker Gear, Protractor Arc & Robotics Arm Joint
        glyph = f"""
        <circle cx="24" cy="24" r="10" fill="#ffffff" stroke="{color}" stroke-width="2.2" stroke-dasharray="4,2"/>
        <circle cx="24" cy="24" r="4.5" fill="{color}"/>
        <path d="M14 34 L20 28 M28 20 L34 14" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>
        """
    elif domain_key == "musical":
        # Musical Note & Acoustic Sound Waveform Bars
        glyph = f"""
        <line x1="14" y1="28" x2="14" y2="18" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>
        <line x1="19" y1="31" x2="19" y2="14" stroke="{color}" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M25 29 L25 14 L34 12 L34 27" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>
        <circle cx="23.5" cy="29" r="3" fill="{color}"/>
        <circle cx="32.5" cy="27" r="3" fill="{color}"/>
        """
    elif domain_key == "interpersonal":
        # Collaborative Peer Nodes & Connection Bridge
        glyph = f"""
        <circle cx="17" cy="18" r="4" fill="#ffffff" stroke="{color}" stroke-width="2"/>
        <circle cx="31" cy="18" r="4" fill="#ffffff" stroke="{color}" stroke-width="2"/>
        <path d="M11 32 C11 26, 23 26, 23 32" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>
        <path d="M25 32 C25 26, 37 26, 37 32" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round"/>
        <line x1="21" y1="18" x2="27" y2="18" stroke="{color}" stroke-width="1.6" stroke-dasharray="2,2"/>
        """
    elif domain_key == "intrapersonal":
        # Reflective Compass Star & Goal Target Ring
        glyph = f"""
        <circle cx="24" cy="24" r="11" fill="#ffffff" stroke="{color}" stroke-width="1.8"/>
        <polygon points="24,12 27,21 36,24 27,27 24,36 21,27 12,24 21,21" fill="{color}" opacity="0.88"/>
        <circle cx="24" cy="24" r="2.5" fill="#ffffff"/>
        """
    else:  # naturalistic
        # Botanical Leaf & Ecological Vein Structure
        glyph = f"""
        <path d="M14 34 C14 18, 24 12, 35 12 C35 23, 29 34, 14 34 Z" fill="#ffffff" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>
        <path d="M14 34 L29 19" stroke="{color}" stroke-width="1.8" stroke-linecap="round"/>
        <path d="M20 28 L20 22 M25 23 L31 23" stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>
        """

    return f"""
    <svg width="50" height="50" viewBox="0 0 48 48" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="44" height="44" rx="10" fill="{tint}" stroke="{color}" stroke-width="1.8"/>
        {glyph}
    </svg>
    """


def _svg_extracurricular_enrichment_matrix(is_bn: bool = False) -> str:
    """
    SVG-22: Canonical Page 21 Four-Quadrant Extracurricular Exploration Matrix.
    Uses `viewBox="0 0 510 184"` (matching 510 pt page width 1:1) so all labels render at >= 8.2–10 pt!
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    banner = (
        "চার-স্তরীয় সহপাঠ্যক্রমিক অন্বেষণ ম্যাট্রিক্স (সুষম সাপ্তাহিক বিকাশের শিক্ষামূলক উদাহরণ)"
        if is_bn
        else "FOUR-QUADRANT CO-CURRICULAR EXPLORATION MATRIX (EDUCATIONAL EXAMPLES)"
    )
    q1 = (
        "১. বিজ্ঞান, কোডিং ও মেকার ল্যাব",
        "রোবোটিক্স • পাইথন কোডিং • বিজ্ঞান মডেল • দাবা",
        "যৌক্তিক ও ব্যবহারিক নির্মাণের অভ্যাস গড়ে",
    ) if is_bn else (
        "1. STEM, Coding & Maker Labs",
        "Robotics • Scratch/Python • Science Models",
        "Builds algorithmic & prototyping habits",
    )
    q2 = (
        "২. সাহিত্য, বিতর্ক ও প্রকাশনা",
        "বই পাঠচক্র • বিতর্ক • স্কুল ম্যাগাজিন • কুইজ",
        "ভাষাগত স্পষ্টতা ও আত্মবিশ্বাসী যোগাযোগ",
    ) if is_bn else (
        "2. Literary, Debate & Media Clubs",
        "Book Circle • Debate • School Magazine • Quiz",
        "Strengthens verbal clarity & critical dialogue",
    )
    q3 = (
        "৩. চারুকলা, নকশা ও সঙ্গীত চর্চা",
        "চিত্রাঙ্কন • অরিগামি • সঙ্গীত ও ছন্দ • নাট্যকলা",
        "স্থানিক কল্পনা ও নান্দনিক সৃজনশীলতা",
    ) if is_bn else (
        "3. Visual Design, Crafts & Arts",
        "Sketching • Origami & 3D • Music • Drama",
        "Nurtures spatial & creative expression",
    )
    q4 = (
        "৪. ক্রীড়া, প্রকৃতি ও সমাজসেবা",
        "দলগত ক্রীড়া • উদ্ভিদ লগ • পরিবেশ ক্লাব",
        "শারীরিক সুস্থতা, দলগত কাজ ও প্রকৃতি যত্ন",
    ) if is_bn else (
        "4. Athletics, Nature & Service",
        "Team Sports • Botany Logs • Eco Service",
        "Develops stamina, teamwork & nature care",
    )

    return f"""
    <svg width="100%" height="184" viewBox="0 0 510 184" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="506" height="180" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>
        <rect x="10" y="8" width="490" height="25" rx="5" fill="#1e3a8a"/>
        <text x="255" y="24.5" font-family="{font_fam}" font-size="11.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{banner}</text>

        <!-- Quadrant 1: Top Left -->
        <rect x="10" y="39" width="241" height="65" rx="7" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
        <circle cx="23" cy="54" r="8.5" fill="#0d9488"/>
        <text x="23" y="57.5" font-family="{font_fam}" font-size="10.8" font-weight="bold" fill="#ffffff" text-anchor="middle">A</text>
        <text x="137" y="56" font-family="{font_fam}" font-size="11.4" font-weight="bold" fill="#0f766e" text-anchor="middle">{q1[0]}</text>
        <text x="130" y="75" font-family="{font_fam}" font-size="10.6" font-weight="bold" fill="#0f172a" text-anchor="middle">{q1[1]}</text>
        <text x="130" y="93" font-family="{font_fam}" font-size="10.5" fill="#334155" text-anchor="middle">{q1[2]}</text>

        <!-- Quadrant 2: Top Right -->
        <rect x="259" y="39" width="241" height="65" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
        <circle cx="272" cy="54" r="8.5" fill="#1d4ed8"/>
        <text x="272" y="57.5" font-family="{font_fam}" font-size="10.8" font-weight="bold" fill="#ffffff" text-anchor="middle">B</text>
        <text x="386" y="56" font-family="{font_fam}" font-size="11.4" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{q2[0]}</text>
        <text x="379" y="75" font-family="{font_fam}" font-size="10.6" font-weight="bold" fill="#0f172a" text-anchor="middle">{q2[1]}</text>
        <text x="379" y="93" font-family="{font_fam}" font-size="10.5" fill="#334155" text-anchor="middle">{q2[2]}</text>

        <!-- Quadrant 3: Bottom Left -->
        <rect x="10" y="110" width="241" height="65" rx="7" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.5"/>
        <circle cx="23" cy="125" r="8.5" fill="#7c3aed"/>
        <text x="23" y="128.5" font-family="{font_fam}" font-size="10.8" font-weight="bold" fill="#ffffff" text-anchor="middle">C</text>
        <text x="137" y="127" font-family="{font_fam}" font-size="11.4" font-weight="bold" fill="#6d28d9" text-anchor="middle">{q3[0]}</text>
        <text x="130" y="146" font-family="{font_fam}" font-size="10.6" font-weight="bold" fill="#0f172a" text-anchor="middle">{q3[1]}</text>
        <text x="130" y="164" font-family="{font_fam}" font-size="10.5" fill="#334155" text-anchor="middle">{q3[2]}</text>

        <!-- Quadrant 4: Bottom Right -->
        <rect x="259" y="110" width="241" height="65" rx="7" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
        <circle cx="272" cy="125" r="8.5" fill="#16a34a"/>
        <text x="272" y="128.5" font-family="{font_fam}" font-size="10.8" font-weight="bold" fill="#ffffff" text-anchor="middle">D</text>
        <text x="386" y="127" font-family="{font_fam}" font-size="11.4" font-weight="bold" fill="#15803d" text-anchor="middle">{q4[0]}</text>
        <text x="379" y="146" font-family="{font_fam}" font-size="10.6" font-weight="bold" fill="#0f172a" text-anchor="middle">{q4[1]}</text>
        <text x="379" y="164" font-family="{font_fam}" font-size="10.5" fill="#334155" text-anchor="middle">{q4[2]}</text>
    </svg>
    """

