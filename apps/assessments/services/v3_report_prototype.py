"""
TeacherMitra V3 — Phase 2.2: Final PDF Quality Gate & Adaptive Bilingual Foundation
===================================================================================
Implements an editorial-grade, illustrated, print-safe A4 visual design system
and adaptive 8-page bilingual (English & Bengali) prototype report rendered via
Headless Chromium + PyMuPDF.

Adaptive Page Architecture (8 Base Pages + Automatic Continuation Pages):
  Page 1: Premium Illustrated Cover Page, Candidate Showcase Card & Scope Statement
  Page 2: Student Profile, Version Metadata, 3-Tier Evidence Firewall & Provenance Register
  Page 3: Assessment Methodology, Whole-Child Study Ecosystem & Scientific Governance
  Page 4: Epidermal Ridge Anatomy, Large Pattern Archetypes & Metric Explanations
  Page 5: Palmar Hand Orientation Guide & Ten-Finger Biometric Review Gallery
  Page 6: Self-Reported Behavioral Reflection, Learning Preferences, Activity Radar & Formulas
  Page 7: Exploratory Career Families (Subjects/Projects/Skills/Activities) & Alignment Rules
  Page 8+: Personal Development Milestones (30/90/180 Days), Guardian/Educator Action Guide
           & Version Provenance Sign-off (with automatic continuation pages for extra goals)

PRINT SAFETY & DATA INTEGRITY GUARANTEES:
- No `overflow: hidden` on `.v3-page` containers — excess content is never silently clipped.
- Safe margins enforced: top >= 13.5mm, bottom >= 14mm (footer y1 <= 806pt on 841.9pt A4),
  left/right >= 15mm.
- Readable typography: 10.2pt-10.5pt body text, 9.2pt-9.8pt tables/charts, 8.5pt-9pt metadata.
- User-authored free text preserved in original language unless an approved translation exists;
  never silently machine-translated.
- Clearly distinguishes Report Schema Version, Template Version, Scoring Rules Version,
  Assessment Revision, and PDF Generation Date.
"""

import html as html_lib
import math
from datetime import date
from typing import Any, Dict, List, Optional, Tuple

import pymupdf
from django.utils import timezone

from apps.assessments.services.branding import (
    BRAND_NAME,
    BRAND_SUBTITLE,
    BRAND_ADDRESS,
    BRAND_WEBSITE,
    BRAND_EMAIL,
    BRAND_PHONE,
)
from apps.assessments.services.html_report_generator import (
    get_base64_font,
    get_image_data_uri,
    render_html_to_pdf_with_chromium,
)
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


V3_PROTOTYPE_SCHEMA_VERSION = "v3.2-prototype"
V3_PROTOTYPE_TEMPLATE_VERSION = "3.2"

V3_PROTOTYPE_BOOKMARKS: Dict[str, List[Tuple[int, str, int]]] = {
    "en": [
        (1, "Cover: Student Potential & Career Exploration Report", 1),
        (1, "Section 1: Candidate Profile & Data Provenance", 2),
        (1, "Section 2: Assessment Methodology & Whole-Child Framework", 3),
        (1, "Section 3: Dermatoglyphic Science & Pattern Archetypes", 4),
        (1, "Section 4: Ten-Finger Biometric Review Gallery", 5),
        (1, "Section 5: Self-Reported Reflection & Learning Preferences", 6),
        (1, "Section 6: Exploratory Career Pathways & Alignment Rules", 7),
    ],
    "bn": [
        (1, "প্রচ্ছদ: শিক্ষার্থীর সম্ভাবনা ও ক্যারিয়ার অন্বেষণ প্রতিবেদন", 1),
        (1, "অধ্যায় ১: শিক্ষার্থীর পরিচিতি ও তথ্যের উৎস", 2),
        (1, "অধ্যায় ২: মূল্যায়ন পদ্ধতি ও সামগ্রিক কাঠামো", 3),
        (1, "অধ্যায় ৩: ডার্মাটোইগ্লিফিক্স বিজ্ঞান ও ছাপের ধরন", 4),
        (1, "অধ্যায় ৪: দশ আঙুলের বায়োমেট্রিক পর্যালোচনা গ্যালারি", 5),
        (1, "অধ্যায় ৫: স্ব-প্রতিবেদিত প্রতিফলন ও শিখন পছন্দ", 6),
        (1, "অধ্যায় ৬: ক্যারিয়ার অন্বেষণ ও সামঞ্জস্যের নিয়ম", 7),
    ],
}


# -----------------------------------------------------------------------------
# BILINGUAL EDITORIAL COPY & TERMINOLOGY (ENGLISH + BENGALI)
# -----------------------------------------------------------------------------

V3_COPY: Dict[str, Dict[str, str]] = {
    "en": {
        "edition_pill": "TEACHERMITRA V3 DESIGN FOUNDATION • BILINGUAL EDITION",
        "hero_title": "Student Potential, Learning Preferences & Career Exploration Report",
        "hero_subtitle": "A Structured Self-Discovery, Study Strategy & Multidisciplinary Guidance Portfolio",
        "cover_card_title": "STUDENT & ASSESSMENT IDENTITY",
        "lbl_student_name": "Student Name",
        "lbl_reference": "Assessment Reference",
        "lbl_dob_age": "Date of Birth & Age",
        "lbl_gender": "Gender",
        "lbl_centre": "Assessment Centre",
        "lbl_revision_date": "Assessment Revision & Date",
        "lbl_schema_template": "Schema & Template Version",
        "lbl_consent": "Biometric Consent",
        "lbl_assessor": "Supervising Assessor",
        "lbl_data_mode": "Record Provenance",
        "cover_scope_title": "SCIENTIFIC SCOPE & EDUCATIONAL PURPOSE",
        "cover_scope_body": (
            "This report brings together two strictly independent records: (1) physical dermatoglyphic documentation "
            "of the student's ten finger impressions, and (2) educational reflections derived from structured student "
            "questionnaires and session observations. Fingerprint patterns are permanent anatomical traits and are never "
            "used to infer intelligence, personality, or career aptitude."
        ),
        "p2_tag": "SECTION 01 • STUDENT PROFILE & DATA PROVENANCE",
        "p2_title": "Candidate Profile, Evidence Architecture & Domain Status",
        "p2_lead": (
            "Every section in a TeacherMitra assessment identifies its instrument, respondent, completion status, "
            "and interpretation boundary so families and educators can distinguish physical observations from self-reported reflections."
        ),
        "p3_tag": "SECTION 02 • METHODOLOGY & WHOLE-CHILD FRAMEWORK",
        "p3_title": "Assessment Methodology, Study Ecosystem & Scientific Governance",
        "p3_lead": (
            "Grounded in growth-mindset pedagogy, TeacherMitra helps students reflect on how they enjoy learning today "
            "while equipping parents and teachers with practical, non-deterministic study strategies."
        ),
        "p4_tag": "SECTION 03 • DERMATOGLYPHIC ANATOMY & TAXONOMY",
        "p4_title": "Epidermal Friction Ridge Anatomy & Pattern Classification Guide",
        "p4_lead": (
            "Epidermal friction ridges form between weeks 13 and 19 of prenatal development. Morphological classification "
            "examines ridge flow curvature, central core landmarks, and delta triradii convergence points (Cummins & Midlo, 1943)."
        ),
        "p5_tag": "SECTION 04 • TEN-FINGER BIOMETRIC GALLERY",
        "p5_title": "Palmar Hand Orientation & Ten-Finger Review Verification Gallery",
        "p5_lead": (
            "Each finger impression is organized anatomically by Right Hand (R1–R5) and Left Hand (L1–L5), displaying "
            "optical sharpness, contrast, and its verified human review status."
        ),
        "p6_tag": "SECTION 05 • SELF-REPORTED LEARNING & BEHAVIORAL INSIGHTS",
        "p6_title": "Self-Reported Behavioral Reflection, Study Preferences & Activity Interests",
        "p6_lead": (
            "All percentages on this page represent normalized self-reported questionnaire responses (0–5 rating scale) — "
            "never innate cognitive capacity, IQ, clinical diagnoses, or fingerprint inferences."
        ),
        "p7_tag": "SECTION 06 • EXPLORATORY CAREER PATHWAYS & PROJECTS",
        "p7_title": "Multidisciplinary Career Exploration, School Subjects & Practical Projects",
        "p7_lead": (
            "Connects reported subject interests with broad career families, hands-on school projects, and transferable "
            "skills using transparent, rule-based subject and interest keyword alignment."
        ),
        "p8_tag": "SECTION 07 • DEVELOPMENT MILESTONES & ACTION GUIDE",
        "p8_title": "Personal Development Milestones (30 / 90 / 180 Days) & Support Guide",
        "p8_lead": (
            "Translates exploratory insights into concrete 30-day, 90-day, and 180-day habits supported by parents, "
            "guardians, and educators."
        ),
        "footer_left": "TeacherMitra Educational Assessment • Strict Biometric–Psychometric Separation",
        "page_word": "Page",
        "of_word": "of",
    },
    "bn": {
        "edition_pill": "টিচারমিত্র V3 ডিজাইন ফাউন্ডেশন • দ্বিভাষিক সংস্করণ",
        "hero_title": "শিক্ষার্থী সম্ভাবনা, শিখন পছন্দ ও ক্যারিয়ার অন্বেষণ প্রতিবেদন",
        "hero_subtitle": "একটি কাঠামোবদ্ধ আত্ম-অন্বেষণ, অধ্যয়ন কৌশল ও বহুমুখী শিক্ষা নির্দেশিকা পোর্টফোলিও",
        "cover_card_title": "শিক্ষার্থী ও মূল্যায়ন পরিচিতি",
        "lbl_student_name": "শিক্ষার্থীর নাম",
        "lbl_reference": "মূল্যায়ন রেফারেন্স আইডি",
        "lbl_dob_age": "জন্মতারিখ ও বয়স",
        "lbl_gender": "লিঙ্গ",
        "lbl_centre": "মূল্যায়ন কেন্দ্র",
        "lbl_revision_date": "মূল্যায়ন সংশোধন ও তারিখ",
        "lbl_schema_template": "স্কিমা ও টেমপ্লেট সংস্করণ",
        "lbl_consent": "বায়োমেট্রিক সম্মতি",
        "lbl_assessor": "তত্ত্বাবধায়ক মূল্যায়নকারী",
        "lbl_data_mode": "তথ্যের উৎস মোড",
        "cover_scope_title": "বৈজ্ঞানিক পরিধি ও শিক্ষামূলক উদ্দেশ্য",
        "cover_scope_body": (
            "এই প্রতিবেদনে দুটি সম্পূর্ণ স্বতন্ত্র নথি উপস্থাপিত হয়েছে: (১) শিক্ষার্থীর দশ আঙুলের ছাপের শারীরবৃত্তীয় রূপতত্ত্ব নথিবদ্ধকরণ, "
            "এবং (২) কাঠামোবদ্ধ প্রশ্নপত্র থেকে প্রাপ্ত শিক্ষামূলক আত্ম-প্রতিফলন। আঙুলের রেখার ধরন একটি স্থায়ী শারীরিক বৈশিষ্ট্য; "
            "এটি থেকে কখনোই বুদ্ধিমত্তা (IQ), ব্যক্তিত্ব বা ক্যারিয়ার নির্ধারণ করা হয় না।"
        ),
        "p2_tag": "অধ্যায় ০১ • শিক্ষার্থী পরিচিতি ও তথ্যের উৎস",
        "p2_title": "শিক্ষার্থীর বিবরণ, ত্রি-স্তরীয় তথ্য কাঠামো ও মূল্যায়ন স্থিতি",
        "p2_lead": (
            "টিচারমিত্র প্রতিবেদনের প্রতিটি অংশে ব্যবহৃত প্রশ্নপত্র, উত্তরদাতা, সম্পন্নতার স্থিতি এবং ব্যাখ্যার সীমাবদ্ধতা "
            "সুস্পষ্টভাবে উল্লেখ করা হয়, যাতে শারীরিক পর্যবেক্ষণ ও স্ব-প্রতিবেদিত আগ্রহের পার্থক্য স্বচ্ছ থাকে।"
        ),
        "p3_tag": "অধ্যায় ০২ • মূল্যায়ন পদ্ধতি ও সামগ্রিক শিক্ষা কাঠামো",
        "p3_title": "মূল্যায়ন পদ্ধতি, অধ্যয়ন ইকোসিস্টেম ও বৈজ্ঞানিক নীতিমালা",
        "p3_lead": (
            "বিকাশমান মানসিকতা (Growth Mindset) শিক্ষাদর্শনের ওপর ভিত্তি করে টিচারমিত্র শিক্ষার্থীদের বর্তমান শেখার স্বাচ্ছন্দ্য "
            "বুঝতে এবং অভিভাবক ও শিক্ষকদের কার্যকর অধ্যয়ন কৌশল গ্রহণে সহায়তা করে।"
        ),
        "p4_tag": "অধ্যায় ০৩ • ডার্মাটোইগ্লিফিক শারীরস্থান ও শ্রেণিবিন্যাস",
        "p4_title": "ত্বকের ঘর্ষণ রেখার শারীরস্থান ও প্যাটার্ন শ্রেণিবিন্যাস নির্দেশিকা",
        "p4_lead": (
            "মাতৃগর্ভে ভ্রূণের বিকাশের ১৩ থেকে ১৯ সপ্তাহের মধ্যে ত্বকের ঘর্ষণ রেখা (Friction Ridges) গঠিত হয়। "
            "রেখার প্রবাহ, কেন্দ্রীয় কোর (Core) এবং ডেল্টা ট্রাইরেডিয়াস (Delta Triradius) অনুযায়ী এদের আর্চ, লুপ ও হোর্ল শ্রেণিতে ভাগ করা হয়।"
        ),
        "p5_tag": "অধ্যায় ০৪ • দশ আঙুলের বায়োমেট্রিক গ্যালারি",
        "p5_title": "হাতের শারীরবৃত্তীয় বিন্যাস ও দশ আঙুলের পর্যালোচনা যাচাইকরণ গ্যালারি",
        "p5_lead": (
            "ডান হাত (R1–R5) এবং বাম হাত (L1–L5) অনুযায়ী প্রতিটি আঙুলের ছাপের অপটিক্যাল স্পষ্টতা, কনট্রাস্ট "
            "এবং মানব পর্যালোচকের যাচাইকৃত স্থিতি নিচে প্রদর্শিত হয়েছে।"
        ),
        "p6_tag": "অধ্যায় ০৫ • স্ব-প্রতিবেদিত শিখন ও আচরণগত অন্তর্দৃষ্টি",
        "p6_title": "স্ব-প্রতিবেদিত আচরণগত প্রতিফলন, শিখন পছন্দ ও কার্যক্রমের আগ্রহ প্রোফাইল",
        "p6_lead": (
            "এই পৃষ্ঠার সকল শতাংশ টিচারমিত্র প্রশ্নপত্রে প্রদত্ত শিক্ষার্থীর নিজস্ব উত্তরের (০–৫ স্কেল) গাণিতিক রূপান্তর—"
            "এগুলো কোনো জন্মগত বুদ্ধিবৃত্তিক ক্ষমতা (IQ), ক্লিনিক্যাল রোগনির্ণয় বা আঙুলের ছাপ থেকে অনুমিত নয়।"
        ),
        "p7_tag": "অধ্যায় ০৬ • অন্বেষণমূলক ক্যারিয়ার পথরেখা ও প্রজেক্ট",
        "p7_title": "বহুমুখী ক্যারিয়ার অন্বেষণ, বিদ্যালয় বিষয় ও ব্যবহারিক প্রজেক্ট",
        "p7_lead": (
            "শিক্ষার্থীর প্রিয় বিদ্যালয় বিষয় ও আগ্রহের সাথে বহুমুখী ক্যারিয়ার ক্ষেত্র, হাতে-কলমে প্রজেক্ট এবং বিকাশযোগ্য "
            "দক্ষতার স্বচ্ছ ও নিয়মভিত্তিক সংযোগ নিচে উপস্থাপন করা হয়েছে।"
        ),
        "p8_tag": "অধ্যায় ০৭ • ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা ও নির্দেশিকা",
        "p8_title": "ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা (৩০ / ৯০ / ১৮০ দিন) ও অভিভাবক-শিক্ষক নির্দেশিকা",
        "p8_lead": (
            "অন্বেষণমূলক ফলাফলগুলোকে ৩০ দিন, ৯০ দিন এবং ১৮০ দিনের বাস্তবসম্মত অধ্যয়ন অভ্যাসে রূপান্তরিত করা হয়েছে, "
            "যাতে অভিভাবক ও শিক্ষকরা শিক্ষার্থীকে ধারাবাহিক সহায়তা দিতে পারেন।"
        ),
        "footer_left": "টিচারমিত্র শিক্ষা মূল্যায়ন • বায়োমেট্রিক ও মনস্তাত্ত্বিক তথ্যের কঠোর বিচ্ছিন্নতা",
        "page_word": "পৃষ্ঠা",
        "of_word": "/",
    },
}


# -----------------------------------------------------------------------------
# ORIGINAL SVG ILLUSTRATION SYSTEM (LOCALLY EMBEDDED, ZERO NETWORK ACCESS)
# -----------------------------------------------------------------------------

def _svg_brand_crest(size: int = 48) -> str:
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="tmCrestGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#1e40af"/>
                <stop offset="100%" stop-color="#0d9488"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="60" height="60" rx="14" fill="url(#tmCrestGrad)" stroke="#99f6e4" stroke-width="2"/>
        <path d="M13 45 C13 38, 23 38, 32 43 C41 38, 51 38, 51 45 L51 23 C51 17, 41 17, 32 22 C23 17, 13 17, 13 23 Z"
              fill="none" stroke="#ffffff" stroke-width="2.6" stroke-linejoin="round"/>
        <line x1="32" y1="22" x2="32" y2="43" stroke="#99f6e4" stroke-width="2.2"/>
        <circle cx="32" cy="12.5" r="4.2" fill="#fbbf24"/>
        <path d="M22 51 L42 51" stroke="#99f6e4" stroke-width="2.2" stroke-linecap="round"/>
    </svg>
    """


def _svg_cover_discovery_scene(is_bn: bool = False) -> str:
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
    <svg width="100%" height="214" viewBox="0 0 680 214" xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="covSceneBg" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" stop-color="#eff6ff"/>
                <stop offset="48%" stop-color="#f0fdfa"/>
                <stop offset="100%" stop-color="#fefce8"/>
            </linearGradient>
            <linearGradient id="covArcGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#0d9488"/>
                <stop offset="50%" stop-color="#1d4ed8"/>
                <stop offset="100%" stop-color="#d97706"/>
            </linearGradient>
        </defs>
        <rect x="2" y="2" width="676" height="210" rx="12" fill="url(#covSceneBg)" stroke="#93c5fd" stroke-width="1.6"/>

        <rect x="16" y="12" width="648" height="24" rx="6" fill="#1e3a8a"/>
        <text x="340" y="28" font-family="{font_fam}" font-size="9.5" font-weight="bold" fill="#ffffff" text-anchor="middle">{banner_title}</text>

        <path d="M 65 104 Q 200 40, 340 86 T 615 94" fill="none" stroke="url(#covArcGrad)" stroke-width="2.4" stroke-dasharray="6,4"/>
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


def _svg_evidence_architecture_diagram(is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    t1 = ("স্তর ১: শারীরবৃত্তীয় পর্যবেক্ষণ", "দশ আঙুলের ছাপ ও রেখার রূপতত্ত্ব", "কেবল শারীরিক নথিবদ্ধকরণ (অ-অনুমানমূলক)") if is_bn else ("Tier 1: Physical Biometrics", "10-Finger Ridge Morphology", "Anatomical Documentation Only")
    t2 = ("স্তর ২: স্ব-প্রতিবেদিত প্রশ্নপত্র", "আচরণগত প্রতিফলন ও শিখন পছন্দ", "শিক্ষার্থীর বর্তমান আগ্রহ ও অধ্যয়ন অভ্যাস") if is_bn else ("Tier 2: Self-Report Inventory", "Learning Preferences & Interests", "Reported Habits & Activity Reflections")
    t3 = ("স্তর ৩: কাউন্সেলিং ও কর্মপরিকল্পনা", "ক্যারিয়ার অন্বেষণ ও ৩০/৯০/১৮০ দিন", "বাস্তবসম্মত লক্ষ্য ও অভিভাবক-শিক্ষক সহায়তা") if is_bn else ("Tier 3: Actionable Guidance", "Career Exploration & Milestones", "30/90/180-Day Goals & Study Support")

    return f"""
    <svg width="100%" height="96" viewBox="0 0 680 114" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="676" height="110" rx="9" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.3"/>

        <rect x="14" y="12" width="194" height="88" rx="7" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <rect x="14" y="12" width="194" height="24" rx="7" fill="#0d9488"/>
        <text x="111" y="28" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t1[0]}</text>
        <text x="111" y="56" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{t1[1]}</text>
        <text x="111" y="76" font-family="{font_fam}" font-size="8.2" fill="#334155" text-anchor="middle">{t1[2]}</text>

        <rect x="218" y="12" width="26" height="88" rx="5" fill="#fef2f2" stroke="#dc2626" stroke-width="1.4" stroke-dasharray="4,2"/>
        <line x1="231" y1="20" x2="231" y2="92" stroke="#dc2626" stroke-width="2" stroke-dasharray="3,3"/>
        <circle cx="231" cy="56" r="8" fill="#dc2626"/>
        <line x1="227" y1="52" x2="235" y2="60" stroke="#ffffff" stroke-width="2"/>
        <line x1="235" y1="52" x2="227" y2="60" stroke="#ffffff" stroke-width="2"/>

        <rect x="254" y="12" width="196" height="88" rx="7" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <rect x="254" y="12" width="196" height="24" rx="7" fill="#1d4ed8"/>
        <text x="352" y="28" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t2[0]}</text>
        <text x="352" y="56" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{t2[1]}</text>
        <text x="352" y="76" font-family="{font_fam}" font-size="8.2" fill="#334155" text-anchor="middle">{t2[2]}</text>

        <line x1="453" y1="56" x2="467" y2="56" stroke="#1d4ed8" stroke-width="2.2"/>
        <polygon points="470,56 463,51 463,61" fill="#1d4ed8"/>

        <rect x="472" y="12" width="194" height="88" rx="7" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
        <rect x="472" y="12" width="194" height="24" rx="7" fill="#d97706"/>
        <text x="569" y="28" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#ffffff" text-anchor="middle">{t3[0]}</text>
        <text x="569" y="56" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#b45309" text-anchor="middle">{t3[1]}</text>
        <text x="569" y="76" font-family="{font_fam}" font-size="8.2" fill="#334155" text-anchor="middle">{t3[2]}</text>
    </svg>
    """


def _svg_study_habits_ecosystem(is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    hdr = "বহু-মাধ্যম অধ্যয়ন চক্র (বিজ্ঞানসম্মত শিখন অভ্যাস ও অভিভাবক-শিক্ষক সমন্বয়)" if is_bn else "Multimodal Study Habits Ecosystem — Combining Visual, Verbal, Hands-On & Reflective Practice"
    b1 = ("দৃশ্যগত মানচিত্র", "মাইন্ড-ম্যাপ ও প্রবাহচিত্র", "ধারণার কাঠামোগত সংযোগ") if is_bn else ("Visual Concept Mapping", "Diagrams & Flowcharts", "Organize complex ideas spatially")
    b2 = ("সক্রিয় পুনরাবৃত্তি", "নিজের ভাষায় ব্যাখ্যা ও কুইজ", "দীর্ঘমেয়াদী স্মৃতিতে সংরক্ষণ") if is_bn else ("Active Recall & Dialogue", "Feynman Peer Teaching", "Test understanding aloud & in writing")
    b3 = ("হাতে-কলমে প্রয়োগ", "ল্যাব পরীক্ষা ও মডেল তৈরি", "তত্ত্বের সাথে বাস্তবের মেলবন্ধন") if is_bn else ("Hands-On Prototyping", "Experiments & Building", "Connect theory to real-world models")
    b4 = ("মনোযোগ ও লক্ষ্য ট্র্যাকিং", "৪৫ মিনিটের পোমোডোরো সেশন", "নিয়মিত অগ্রগতি পর্যালোচনা") if is_bn else ("Focused Pomodoro Blocks", "45-Min Distraction-Free Study", "Track weekly goals & error logs")

    return f"""
    <svg width="100%" height="142" viewBox="0 0 680 142" xmlns="http://www.w3.org/2000/svg">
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


def _svg_epidermal_anatomy_and_patterns(is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    anat_hdr = "ত্বকের ঘর্ষণ রেখার প্রস্থচ্ছেদ" if is_bn else "Friction Ridge Cross-Section"
    anat_l1 = "উপরিত্বকীয় রেখা (Epidermal Ridges)" if is_bn else "Epidermal Friction Ridges"
    anat_l2 = "ডার্মাল প্যাপিলা (Dermal Papillae)" if is_bn else "Dermal Papillae Pegs"
    anat_l3 = "স্থায়ী শারীরিক গঠন (১৩–১৯ সপ্তাহ)" if is_bn else "Formed Weeks 13–19 In Utero"

    arch_t = ("১. আর্চ (Arch) • ডেল্টা = ০", "ঢেউয়ের মতো অবিচ্ছিন্ন প্রবাহ", "কোনো ট্রাইরেডিয়াস কোণ নেই") if is_bn else ("1. Arch Pattern (Delta = 0)", "Continuous wave-like ridge flow", "Zero delta triradius landmarks")
    loop_t = ("২. লুপ (Loop) • ডেল্টা = ১", "কেন্দ্রীয় কোর ঘিরে বাঁকানো রেখা", "১টি কোর ও ১টি লাল ডেল্টা বিন্দু") if is_bn else ("2. Loop Pattern (Delta = 1)", "Recurving ridge flow around core", "1 central core & 1 delta triradius")
    whorl_t = ("৩. হোর্ল (Whorl) • ডেল্টা ≥ ২", "কেন্দ্রীয় বৃত্তাকার বা সর্পিল রেখা", "১টি কোর ও ২টি লাল ডেল্টা বিন্দু") if is_bn else ("3. Whorl Pattern (Delta >= 2)", "Concentric or spiral ridge rings", "Central core & 2+ delta triradii")

    return f"""
    <svg width="100%" height="160" viewBox="0 0 680 160" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="4" width="162" height="152" rx="8" fill="#f8fafc" stroke="#475569" stroke-width="1.5"/>
        <rect x="2" y="4" width="162" height="23" rx="8" fill="#334155"/>
        <text x="83" y="19" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#ffffff" text-anchor="middle">{anat_hdr}</text>
        <path d="M16 52 Q28 38 40 52 T64 52 T88 52 T112 52 T136 52 L150 52 L150 82 L16 82 Z" fill="#fde68a" stroke="#b45309" stroke-width="1.8"/>
        <path d="M16 82 Q28 70 40 82 T64 82 T88 82 T112 82 T136 82 L150 82 L150 105 L16 105 Z" fill="#fecdd3" stroke="#be123c" stroke-width="1.6"/>
        <text x="83" y="120" font-family="{font_fam}" font-size="8" font-weight="bold" fill="#b45309" text-anchor="middle">{anat_l1}</text>
        <text x="83" y="134" font-family="{font_fam}" font-size="8" font-weight="bold" fill="#be123c" text-anchor="middle">{anat_l2}</text>
        <text x="83" y="148" font-family="{font_fam}" font-size="7.8" fill="#334155" text-anchor="middle">{anat_l3}</text>

        <rect x="174" y="4" width="162" height="152" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.6"/>
        <g transform="translate(205, 14)">
            <path d="M2 76 Q50 10 98 76" fill="none" stroke="#b45309" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M10 83 Q50 24 90 83" fill="none" stroke="#b45309" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M18 89 Q50 38 82 89" fill="none" stroke="#b45309" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M26 94 Q50 52 74 94" fill="none" stroke="#b45309" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M35 98 Q50 66 65 98" fill="none" stroke="#b45309" stroke-width="2.3" stroke-linecap="round"/>
        </g>
        <text x="255" y="121" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#b45309" text-anchor="middle">{arch_t[0]}</text>
        <text x="255" y="135" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{arch_t[1]}</text>
        <text x="255" y="148" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{arch_t[2]}</text>

        <rect x="346" y="4" width="162" height="152" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.6"/>
        <g transform="translate(378, 14)">
            <path d="M90 80 C90 14, 14 14, 20 66 C22 84, 56 86, 92 88" fill="none" stroke="#0f766e" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M88 71 C82 28, 28 28, 30 62 C32 74, 58 76, 88 79" fill="none" stroke="#0f766e" stroke-width="2.5" stroke-linecap="round"/>
            <path d="M84 62 C74 42, 42 42, 44 59 C46 68, 62 68, 84 70" fill="none" stroke="#0f766e" stroke-width="2.5" stroke-linecap="round"/>
            <circle cx="55" cy="54" r="3.5" fill="#0d9488"/>
            <polygon points="13,76 21,89 5,89" fill="#dc2626"/>
        </g>
        <text x="427" y="121" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#0f766e" text-anchor="middle">{loop_t[0]}</text>
        <text x="427" y="135" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{loop_t[1]}</text>
        <text x="427" y="148" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{loop_t[2]}</text>

        <rect x="516" y="4" width="162" height="152" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.6"/>
        <g transform="translate(550, 14)">
            <circle cx="47" cy="52" r="36" fill="none" stroke="#1e3a8a" stroke-width="2.4"/>
            <circle cx="47" cy="52" r="26" fill="none" stroke="#1e3a8a" stroke-width="2.4"/>
            <circle cx="47" cy="52" r="16" fill="none" stroke="#1e3a8a" stroke-width="2.4"/>
            <circle cx="47" cy="52" r="7" fill="none" stroke="#1d4ed8" stroke-width="2.4"/>
            <circle cx="47" cy="52" r="3" fill="#1d4ed8"/>
            <polygon points="8,78 16,91 0,91" fill="#dc2626"/>
            <polygon points="86,78 94,91 78,91" fill="#dc2626"/>
        </g>
        <text x="597" y="121" font-family="{font_fam}" font-size="9" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{whorl_t[0]}</text>
        <text x="597" y="135" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{whorl_t[1]}</text>
        <text x="597" y="148" font-family="{font_fam}" font-size="7.8" fill="#64748b" text-anchor="middle">{whorl_t[2]}</text>
    </svg>
    """


def _svg_hand_orientation_strip(is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    rh_t = "ডান হাত: R1 বৃদ্ধাঙ্গুলি • R2 তর্জনী • R3 মধ্যমা • R4 অনামিকা • R5 কনিষ্ঠা" if is_bn else "Right Hand: R1 Thumb • R2 Index • R3 Middle • R4 Ring • R5 Little"
    lh_t = "বাম হাত: L1 বৃদ্ধাঙ্গুলি • L2 তর্জনী • L3 মধ্যমা • L4 অনামিকা • L5 কনিষ্ঠা" if is_bn else "Left Hand: L1 Thumb • L2 Index • L3 Middle • L4 Ring • L5 Little"

    return f"""
    <svg width="100%" height="40" viewBox="0 0 680 40" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="332" height="36" rx="6" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.2"/>
        <circle cx="19" cy="20" r="10" fill="#1e3a8a"/>
        <text x="19" y="23.5" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#ffffff" text-anchor="middle">R</text>
        <text x="178" y="23.5" font-family="{font_fam}" font-size="8" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{rh_t}</text>

        <rect x="346" y="2" width="332" height="36" rx="6" fill="#f0fdfa" stroke="#99f6e4" stroke-width="1.2"/>
        <circle cx="363" cy="20" r="10" fill="#0f766e"/>
        <text x="363" y="23.5" font-family="{font_fam}" font-size="8.4" font-weight="bold" fill="#ffffff" text-anchor="middle">L</text>
        <text x="522" y="23.5" font-family="{font_fam}" font-size="8" font-weight="bold" fill="#0f766e" text-anchor="middle">{lh_t}</text>
    </svg>
    """


def _svg_mi_polar_radar(mi_domains: Dict[str, Any], is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    axes = [
        ("logical_mathematical", "গাণিতিক" if is_bn else "Logic"),
        ("linguistic", "ভাষাগত" if is_bn else "Verbal"),
        ("visual_spatial", "স্থানিক" if is_bn else "Spatial"),
        ("bodily_kinesthetic", "শারীরিক" if is_bn else "Body"),
        ("musical", "সঙ্গীত" if is_bn else "Music"),
        ("interpersonal", "সামাজিক" if is_bn else "Social"),
        ("intrapersonal", "আত্ম-মনন" if is_bn else "Reflective"),
        ("naturalistic", "প্রকৃতি" if is_bn else "Nature"),
    ]
    cx, cy = 115, 108
    max_r = 51.0

    rings_svg = ""
    for pct in (0.25, 0.50, 0.75, 1.0):
        rr = max_r * pct
        rings_svg += f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="#cbd5e1" stroke-width="1" stroke-dasharray="2,2"/>'

    spokes_svg = ""
    labels_svg = ""
    poly_pts = []
    dots_svg = ""

    for idx, (k, lbl) in enumerate(axes):
        angle = -math.pi / 2.0 + idx * (2.0 * math.pi / 8.0)
        x_end = cx + max_r * math.cos(angle)
        y_end = cy + max_r * math.sin(angle)
        spokes_svg += f'<line x1="{cx}" y1="{cy}" x2="{x_end:.1f}" y2="{y_end:.1f}" stroke="#cbd5e1" stroke-width="1"/>'

        lbl_r = max_r + 14.5
        lx = cx + lbl_r * math.cos(angle)
        ly = cy + lbl_r * math.sin(angle) + 3.0
        labels_svg += f'<text x="{lx:.1f}" y="{ly:.1f}" font-family="{font_fam}" font-size="8" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{lbl}</text>'

        entry = mi_domains.get(k) if isinstance(mi_domains.get(k), dict) else {}
        sc = entry.get("score")
        if sc is not None:
            val_r = max_r * (max(0.0, min(100.0, float(sc))) / 100.0)
            px = cx + val_r * math.cos(angle)
            py = cy + val_r * math.sin(angle)
            poly_pts.append((px, py))
            dots_svg += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.2" fill="#0d9488" stroke="#ffffff" stroke-width="1.2"/>'

    if len(poly_pts) >= 3:
        pts_str = " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in poly_pts)
        poly_svg = f'<polygon points="{pts_str}" fill="#0d9488" fill-opacity="0.24" stroke="#0d9488" stroke-width="2.2"/>{dots_svg}'
    else:
        pend_txt = "প্রশ্নপত্র অপেক্ষমান" if is_bn else "Awaiting Responses"
        poly_svg = f"""
        <rect x="{cx-54}" y="{cy-12}" width="108" height="24" rx="5" fill="#ffffff" stroke="#94a3b8" stroke-width="1.2"/>
        <text x="{cx}" y="{cy+4}" font-family="{font_fam}" font-size="8.2" font-weight="bold" fill="#64748b" text-anchor="middle">{pend_txt}</text>
        """

    title_txt = "আগ্রহ রাডার চিত্র" if is_bn else "8-Domain Interest Radar"
    return f"""
    <svg width="230" height="192" viewBox="0 0 230 192" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="226" height="188" rx="8" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.2"/>
        <text x="115" y="17" font-family="{font_fam}" font-size="8.8" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{title_txt}</text>
        {rings_svg}
        {spokes_svg}
        {poly_svg}
        {labels_svg}
    </svg>
    """


def _svg_career_roadmap_diagram(is_bn: bool = False) -> str:
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    m1 = ("ধাপ ১: বিদ্যালয় ভিত্তি", "প্রিয় বিষয় ও পঠন অভ্যাস") if is_bn else ("Stage 1: School Foundation", "Core Subjects & Curiosity")
    m2 = ("ধাপ ২: ব্যবহারিক প্রজেক্ট", "ক্লাব, কোডিং, বিজ্ঞান ও শিল্পকলা") if is_bn else ("Stage 2: Hands-On Projects", "Clubs, Labs & Creative Hobbies")
    m3 = ("ধাপ ৩: উচ্চমাধ্যমিক ধারা", "বিজ্ঞান, বাণিজ্য, মানবিক বা কারিগরি") if is_bn else ("Stage 3: Stream Exploration", "STEM, Commerce, Arts or Technical")
    m4 = ("ধাপ ৪: ক্যারিয়ার পরিবার", "উচ্চশিক্ষা ও দক্ষতা পোর্টফোলিও") if is_bn else ("Stage 4: Career Horizons", "Higher Ed & Skill Portfolios")

    return f"""
    <svg width="100%" height="76" viewBox="0 0 680 76" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="5" width="156" height="66" rx="8" fill="#f0fdf4" stroke="#16a34a" stroke-width="1.5"/>
        <text x="80" y="29" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#15803d" text-anchor="middle">{m1[0]}</text>
        <text x="80" y="49" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{m1[1]}</text>

        <line x1="160" y1="38" x2="171" y2="38" stroke="#64748b" stroke-width="2"/>
        <polygon points="173,38 167,34 167,42" fill="#64748b"/>

        <rect x="175" y="5" width="156" height="66" rx="8" fill="#eff6ff" stroke="#2563eb" stroke-width="1.5"/>
        <text x="253" y="29" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#1d4ed8" text-anchor="middle">{m2[0]}</text>
        <text x="253" y="49" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{m2[1]}</text>

        <line x1="333" y1="38" x2="344" y2="38" stroke="#64748b" stroke-width="2"/>
        <polygon points="346,38 340,34 340,42" fill="#64748b"/>

        <rect x="348" y="5" width="156" height="66" rx="8" fill="#faf5ff" stroke="#7c3aed" stroke-width="1.5"/>
        <text x="426" y="29" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#6d28d9" text-anchor="middle">{m3[0]}</text>
        <text x="426" y="49" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{m3[1]}</text>

        <line x1="506" y1="38" x2="517" y2="38" stroke="#64748b" stroke-width="2"/>
        <polygon points="519,38 513,34 513,42" fill="#64748b"/>

        <rect x="521" y="5" width="157" height="66" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
        <text x="599" y="29" font-family="{font_fam}" font-size="9.4" font-weight="bold" fill="#b45309" text-anchor="middle">{m4[0]}</text>
        <text x="599" y="49" font-family="{font_fam}" font-size="8.4" fill="#334155" text-anchor="middle">{m4[1]}</text>
    </svg>
    """


def _svg_milestone_growth_diagram(is_bn: bool = False) -> str:
    """
    Page 8 Illustration: 30 / 90 / 180-Day Progressive Habit & Milestone Architecture
    """
    font_fam = "'Noto Sans Bengali', sans-serif" if is_bn else "'Segoe UI', sans-serif"
    s1 = ("প্রথম ৩০ দিন: ভিত্তি গঠন", "দৈনিক ৪৫ মিনিটের পোমোডোরো অভ্যাস ও ত্রুটি নোটবুক") if is_bn else ("First 30 Days: Foundation Habits", "Daily 45-Minute Pomodoro Routine & Error Log")
    s2 = ("পরবর্তী ৯০ দিন: দক্ষতা সংহতকরণ", "হাতে-কলমে মিনি-প্রজেক্ট ও সাপ্তাহিক স্ব-মূল্যায়ন") if is_bn else ("Next 90 Days: Skill Consolidation", "Hands-On Mini-Project & Weekly Self-Review")
    s3 = ("পরবর্তী ১৮০ দিন: প্রদর্শনী ও বিস্তার", "স্কুল প্রদর্শনী, মাইন্ড-ম্যাপ উপস্থাপন ও পোর্টফোলিও") if is_bn else ("Next 180 Days: Portfolio & Showcase", "School Exhibition, Concept Poster & Peer Demo")

    return f"""
    <svg width="100%" height="78" viewBox="0 0 680 78" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="6" width="214" height="66" rx="8" fill="#eff6ff" stroke="#1d4ed8" stroke-width="1.5"/>
        <text x="109" y="29" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#1e3a8a" text-anchor="middle">{s1[0]}</text>
        <text x="109" y="50" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{s1[1]}</text>

        <line x1="218" y1="39" x2="229" y2="39" stroke="#0d9488" stroke-width="2.2"/>
        <polygon points="231,39 225,35 225,43" fill="#0d9488"/>

        <rect x="233" y="6" width="214" height="66" rx="8" fill="#f0fdfa" stroke="#0d9488" stroke-width="1.5"/>
        <text x="340" y="29" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#0f766e" text-anchor="middle">{s2[0]}</text>
        <text x="340" y="50" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{s2[1]}</text>

        <line x1="449" y1="39" x2="460" y2="39" stroke="#d97706" stroke-width="2.2"/>
        <polygon points="462,39 456,35 456,43" fill="#d97706"/>

        <rect x="464" y="6" width="214" height="66" rx="8" fill="#fffbeb" stroke="#d97706" stroke-width="1.5"/>
        <text x="571" y="29" font-family="{font_fam}" font-size="9.2" font-weight="bold" fill="#b45309" text-anchor="middle">{s3[0]}</text>
        <text x="571" y="50" font-family="{font_fam}" font-size="8" fill="#334155" text-anchor="middle">{s3[1]}</text>
    </svg>
    """


# -----------------------------------------------------------------------------
# RICH CAREER EXPLORATION ENRICHMENT METADATA (PROJECTS, HOBBIES & ACTIVITIES)
# -----------------------------------------------------------------------------

CAREER_ENRICHMENT_EN: Dict[str, Dict[str, str]] = {
    "tech_computing": {
        "projects_hobbies": "Robotics kits, Python/Scratch coding games, logic puzzles, electronics tinkering",
        "exploration_activity": "Build a simple calculator, weather logger, or interactive web project for a school exhibition.",
    },
    "healthcare_biotech": {
        "projects_hobbies": "Microscopy observation, botanical herbarium logs, first-aid volunteering, kitchen chemistry",
        "exploration_activity": "Document local plant biodiversity or construct an anatomical model demonstrating physiological systems.",
    },
    "economics_analytics": {
        "projects_hobbies": "Strategy board games, school club budgeting, data journalism charts, debate societies",
        "exploration_activity": "Track a household or school event budget in a spreadsheet and present visual chart findings.",
    },
    "design_media": {
        "projects_hobbies": "Sketching, UI/UX poster design, architectural origami, photography, creative storytelling",
        "exploration_activity": "Redesign a school magazine layout, storyboard an educational comic, or build a 3D paper scale model.",
    },
    "social_policy": {
        "projects_hobbies": "Model United Nations (MUN), community service clubs, historical essays, peer mentoring",
        "exploration_activity": "Organize a classroom debate on civic sustainability or lead a peer study-support circle.",
    },
}

CAREER_ENRICHMENT_BN: Dict[str, Dict[str, str]] = {
    "tech_computing": {
        "title": "প্রযুক্তি, প্রকৌশল ও কম্পিউটিং",
        "subjects": "গণিত, পদার্থবিজ্ঞান, কম্পিউটার সায়েন্স, পরিসংখ্যান",
        "skills": "অ্যালগরিদমিক চিন্তা, সফটওয়্যার প্রোগ্রামিং (Python/Scratch), সিস্টেম ডিজাইন, সমস্যা সমাধান",
        "projects_hobbies": "রোবোটিক্স কিট, পাইথন/স্ক্র্যাচ কোডিং, লজিক পাজল ও ইলেকট্রনিক্স মডেল তৈরি",
        "exploration_activity": "স্কুল বিজ্ঞান প্রদর্শনীর জন্য একটি সাধারণ ক্যালকুলেটর বা আবহাওয়া পর্যবেক্ষণ প্রজেক্ট তৈরি করা।",
    },
    "healthcare_biotech": {
        "title": "স্বাস্থ্যসেবা, জীববিজ্ঞান ও চিকিৎসা বিজ্ঞান",
        "subjects": "জীববিজ্ঞান, রসায়ন, পদার্থবিজ্ঞান, গণিত",
        "skills": "পরীক্ষামূলক গবেষণা পদ্ধতি, ল্যাবরেটরি সূক্ষ্মতা, জীববৈজ্ঞানিক বিশ্লেষণ",
        "projects_hobbies": "অণুবীক্ষণ পর্যবেক্ষণ, উদ্ভিদ হার্বেরিয়াম নোটবুক, প্রাথমিক চিকিৎসা ও প্রকৃতি পর্যবেক্ষণ",
        "exploration_activity": "স্থানীয় উদ্ভিদের বৈচিত্র্য নথিবদ্ধ করা অথবা মানবদেহের কোনো তন্ত্রের ত্রিমাত্রিক মডেল তৈরি করা।",
    },
    "economics_analytics": {
        "title": "অর্থনীতি, ডেটা অ্যানালিটিক্স ও কৌশলগত ব্যবস্থাপনা",
        "subjects": "অর্থনীতি, ফলিত গণিত, হিসাববিজ্ঞান, পরিসংখ্যান",
        "skills": "পরিমাণগত আর্থিক বিশ্লেষণ, কৌশলগত যোগাযোগ, বাজার ও তথ্য গবেষণা",
        "projects_hobbies": "কৌশলগত বোর্ড গেম, স্কুল ক্লাব বাজেট পরিকল্পনা, ডেটা চার্ট তৈরি ও বিতর্ক চর্চা",
        "exploration_activity": "স্প্রেডশিটে একটি স্কুল অনুষ্ঠানের বাজেট বা তথ্যের চার্ট তৈরি করে বিশ্লেষণ উপস্থাপন করা।",
    },
    "design_media": {
        "title": "ডিজাইন, মিডিয়া ও ফলিত সৃজনশীল শিল্পকলা",
        "subjects": "চারুকলা, ভিজ্যুয়াল কমিউনিকেশন, মনোবিজ্ঞান, ডিজাইন থিংকিং",
        "skills": "ভিজ্যুয়াল প্রোটোটাইপিং, ত্রিমাত্রিক নকশা, সৃজনশীল সংশ্লেষণ ও নান্দনিক উপস্থাপনা",
        "projects_hobbies": "চিত্রাঙ্কন, পোস্টার ও গ্রাফিক ডিজাইন, অরিগামি স্থাপত্য, ফটোগ্রাফি ও গল্প লেখা",
        "exploration_activity": "স্কুল ম্যাগাজিনের প্রচ্ছদ নকশা করা অথবা শিক্ষামূলক কমিক স্টোরিবোর্ড ও ত্রিমাত্রিক মডেল তৈরি করা।",
    },
    "social_policy": {
        "title": "শিক্ষা, সমাজবিজ্ঞান ও জননীতি",
        "subjects": "ইতিহাস, রাষ্ট্রবিজ্ঞান, মনোবিজ্ঞান, সমাজবিজ্ঞান, সাহিত্য",
        "skills": "সমালোচনামূলক পাঠ বিশ্লেষণ, বাগ্মিতা, নৈতিক নীতি বিশ্লেষণ ও সহমর্মিতা",
        "projects_hobbies": "মডেল ইউনাইটেড নেশনস (MUN), সমাজসেবা ক্লাব, প্রবন্ধ রচনা ও সহপাঠী মেন্টরিং",
        "exploration_activity": "পরিবেশ বা নাগরিক সচেতনতা বিষয়ে শ্রেণিকক্ষে বিতর্ক আয়োজন বা সহপাঠী পাঠচক্র পরিচালনা করা।",
    },
}


# -----------------------------------------------------------------------------
# V3.2 ADAPTIVE PROTOTYPE HTML & PDF GENERATOR
# -----------------------------------------------------------------------------

def generate_v3_prototype_html_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
    return_summary: bool = False,
) -> Any:
    """
    Renders the TeacherMitra V3.2 Refined Bilingual Visual Prototype HTML.
    Uses adaptive pagination (no `overflow: hidden`), readable 10pt+ typography,
    and explicit version/provenance differentiation.
    """
    if language not in ("en", "bn"):
        raise ValueError(f"Unsupported language '{language}'. Supported: 'en', 'bn'.")

    lang = language
    is_bn = lang == "bn"
    c = V3_COPY[lang]
    extra_data = extra_data if isinstance(extra_data, dict) else {}

    font_reg_uri = get_base64_font("NotoSansBengali-Regular.ttf")
    font_bold_uri = get_base64_font("NotoSansBengali-Bold.ttf")

    def fmt_num(val: Any) -> str:
        s = str(val)
        return to_bengali_digits(s) if is_bn else s

    raw_name = assessment.student_name or ("Student" if not is_bn else "শিক্ষার্থী")
    student_name = html_lib.escape(str(raw_name))
    student_ref = html_lib.escape(str(assessment.reference))
    student_age = format_localized_age(assessment.age, lang=lang)
    student_dob = format_localized_date(assessment.date_of_birth, lang=lang)
    assessment_date = format_localized_date(assessment.assessment_date or timezone.localdate(), lang=lang)
    pdf_gen_date = format_localized_date(timezone.localdate(), lang=lang)
    centre_name = html_lib.escape(
        assessment.centre.name
        if getattr(assessment, "centre", None)
        else ("TeacherMitra Central" if not is_bn else "টিচারমিত্র কেন্দ্রীয় কার্যালয়")
    )
    assessor_name = html_lib.escape(
        assessment.created_by.name
        if getattr(assessment, "created_by", None)
        else ("Certified Assessor" if not is_bn else "প্রত্যয়িত মূল্যায়নকারী")
    )

    gender_display = assessment.get_gender_display()
    if is_bn:
        gender_map = {"Male": "পুরুষ", "Female": "মহিলা", "Other": "অন্যান্য", "Prefer not to say": "বলতে অনিচ্ছুক"}
        student_gender = gender_map.get(gender_display, gender_display)
    else:
        student_gender = gender_display

    consent_granted = assessment.consent_status == "GRANTED"
    consent_badge = (
        ("যাচাইকৃত সম্মতি (GRANTED)" if is_bn else "Verified Consent (GRANTED)")
        if consent_granted
        else html_lib.escape(assessment.get_consent_status_display())
    )

    student_photo_uri = get_image_data_uri(getattr(assessment, "student_photo", None)) if consent_granted else None
    initials = "".join([part[0].upper() for part in str(raw_name).split() if part][:2]) or "TM"
    if student_photo_uri:
        avatar_html = f"<div class='cov-avatar'><img src='{student_photo_uri}' alt='Student Photo'/></div>"
    else:
        avatar_html = f"<div class='cov-avatar cov-avatar-monogram'><span>{html_lib.escape(initials)}</span></div>"

    is_synthetic_fixture = bool(extra_data.get("is_synthetic_fixture", False))
    data_mode_label = (
        ("সিন্থেটিক ডিজাইন ফিক্সচার (নমুনা প্রিভিউ)" if is_bn else "SYNTHETIC DESIGN FIXTURE (LABELED PREVIEW)")
        if is_synthetic_fixture
        else ("প্রকৃত সংরক্ষিত মূল্যায়ন রেকর্ড" if is_bn else "Verified Saved Assessment Record")
    )

    # Version Consistency Metadata (Step 5)
    revision_label = (
        f"সংশোধন {fmt_num(report_version)} • পিডিএফ তারিখ: {pdf_gen_date}"
        if is_bn
        else f"Revision {report_version} • PDF Generated: {pdf_gen_date}"
    )
    schema_template_label = (
        f"স্কিমা {V3_PROTOTYPE_SCHEMA_VERSION} • টেমপ্লেট v{fmt_num(V3_PROTOTYPE_TEMPLATE_VERSION)} • স্কোরিং সূত্র v{fmt_num(SCORING_RULES_VERSION)}"
        if is_bn
        else f"Schema {V3_PROTOTYPE_SCHEMA_VERSION} • Template v{V3_PROTOTYPE_TEMPLATE_VERSION} • Scoring Rules v{SCORING_RULES_VERSION}"
    )

    # 1. Fingerprint Review Integrity Summary
    crops = list(assessment.crops.select_related("reviewed_by").order_by("finger"))
    fp_summary = summarize_fingerprint_review(crops)
    pattern_counts = fp_summary["pattern_distribution"]
    verified_dist = fp_summary["verified_pattern_distribution"]
    valid_pattern_count = fp_summary["classified_count"]

    FINGER_ORDER = [
        "R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE",
        "L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE",
    ]
    crop_map = {getattr(cr, "finger", ""): cr for cr in crops}

    # 2. Questionnaire Evaluation (Null-safe, zero fabrication)
    latest_q = assessment.questionnaires.first()
    q_eval = evaluate_questionnaire_results(
        latest_q,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )
    q_completion_status = q_eval["completion_status"]
    archetype_data = q_eval["archetype"]
    pref_data = q_eval["learning_preferences"]
    mi_data = q_eval["multiple_intelligences"]
    swot_data = q_eval["swot"]
    career_matches = q_eval["career_matches"]

    if latest_q is not None:
        resp_raw = latest_q.get_respondent_type_display()
        if is_bn:
            rmap = {
                "Student Self-Report": "শিক্ষার্থীর আত্ম-প্রতিবেদন",
                "Parent / Guardian": "অভিভাবক পর্যবেক্ষণ",
                "Certified Counsellor": "প্রত্যয়িত কাউন্সেলর",
                "Collaborative Intake": "সমন্বিত প্রশ্নপত্র গ্রহণ",
            }
            q_respondent_label = rmap.get(resp_raw, resp_raw)
        else:
            q_respondent_label = resp_raw
        q_instrument_label = (
            f"টিচারমিত্র কাঠামোবদ্ধ প্রশ্নপত্র ইনভেন্টরি (সংস্করণ {fmt_num(latest_q.version)})"
            if is_bn
            else f"TeacherMitra Structured Self-Reflection Inventory (v{latest_q.version})"
        )
    else:
        q_respondent_label = "উত্তরদাতা নথিভুক্ত নয় (প্রশ্নপত্র জমা হয়নি)" if is_bn else "No Respondent Recorded (Not Submitted)"
        q_instrument_label = "টিচারমিত্র প্রশ্নপত্র ইনভেন্টরি (অপেক্ষমান)" if is_bn else "TeacherMitra Self-Reflection Inventory (Pending)"

    def status_pill_html(st: str) -> str:
        st_upper = (st or "UNASSESSED").upper()
        if st_upper in ("COMPLETED", "REVIEWED_CLASSIFIED", "ASSESSED"):
            lbl = ("সম্পন্ন (COMPLETED)" if st_upper == "COMPLETED" else "পর্যালোচিত ও শ্রেণিবদ্ধ") if is_bn else st_upper
            return f"<span class='pill pill-green'>{lbl}</span>"
        if st_upper in ("PARTIAL", "AWAITING_REVIEW"):
            lbl = ("আংশিক সম্পন্ন (PARTIAL)" if st_upper == "PARTIAL" else "পর্যালোচনা অপেক্ষমান (AWAITING REVIEW)") if is_bn else st_upper
            return f"<span class='pill pill-amber'>{lbl}</span>"
        if st_upper in ("DRAFT", "REVIEWED_UNCLASSIFIABLE"):
            lbl = ("খসড়া (DRAFT)" if st_upper == "DRAFT" else "অশ্রেণিবদ্ধযোগ্য নিশ্চিতকৃত") if is_bn else st_upper
            return f"<span class='pill pill-slate'>{lbl}</span>"
        if st_upper == "REJECTED_QUALITY":
            lbl = "মান বাতিল (REJECTED QUALITY)" if is_bn else st_upper
            return f"<span class='pill pill-red'>{lbl}</span>"
        lbl = "অমূল্যায়িত (UNASSESSED)" if is_bn else st_upper
        return f"<span class='pill pill-muted'>{lbl}</span>"

    # Page 5 Finger Gallery Builder
    FINGER_LABELS_EN = {
        "R_THUMB": "R1 • Right Thumb",
        "R_INDEX": "R2 • Right Index",
        "R_MIDDLE": "R3 • Right Middle",
        "R_RING": "R4 • Right Ring",
        "R_LITTLE": "R5 • Right Little",
        "L_THUMB": "L1 • Left Thumb",
        "L_INDEX": "L2 • Left Index",
        "L_MIDDLE": "L3 • Left Middle",
        "L_RING": "L4 • Left Ring",
        "L_LITTLE": "L5 • Left Little",
    }
    FINGER_LABELS_BN = {
        "R_THUMB": "R1 • ডান বৃদ্ধাঙ্গুলি",
        "R_INDEX": "R2 • ডান তর্জনী",
        "R_MIDDLE": "R3 • ডান মধ্যমা",
        "R_RING": "R4 • ডান অনামিকা",
        "R_LITTLE": "R5 • ডান কনিষ্ঠা",
        "L_THUMB": "L1 • বাম বৃদ্ধাঙ্গুলি",
        "L_INDEX": "L2 • বাম তর্জনী",
        "L_MIDDLE": "L3 • বাম মধ্যমা",
        "L_RING": "L4 • বাম অনামিকা",
        "L_LITTLE": "L5 • বাম কনিষ্ঠা",
    }

    def render_finger_row(finger_codes: List[str]) -> str:
        cards_html = ""
        for f_code in finger_codes:
            crop = crop_map.get(f_code)
            f_title = FINGER_LABELS_BN[f_code] if is_bn else FINGER_LABELS_EN[f_code]
            if crop is None:
                r_state = "NOT_CAPTURED"
                data_uri = None
                q_label = "সংগৃহীত নয়" if is_bn else "Missing"
                sharp_str = fmt_num(0)
                contr_str = fmt_num(0)
            else:
                r_state = crop.review_state
                data_uri = get_image_data_uri(getattr(crop, "image_file", None))
                q_raw = crop.get_quality_status_display()
                if is_bn:
                    q_map = {
                        "Clear": "পরিষ্কার (Clear)",
                        "Low contrast": "কম কনট্রাস্ট",
                        "Blurred": "ঝাপসা (Blurred)",
                        "Smudged / Over-inked": "অতিরিক্ত কালি",
                        "Missing / Blank": "ফাঁকা (Blank)",
                        "Partial / Clipped": "আংশিক ছাপ",
                    }
                    q_label = q_map.get(q_raw, q_raw)
                else:
                    q_label = q_raw
                sharp_str = fmt_num(int(round(crop.sharpness_score or 0)))
                contr_str = fmt_num(int(round(crop.contrast_score or 0)))

            if data_uri:
                img_box = f"<img src='{data_uri}' alt='{f_title}'/>"
            else:
                no_img_txt = "ছাপ সংগৃহীত হয়নি" if is_bn else "No Image File"
                img_box = f"""
                <div class="missing-crop-placeholder">
                    <svg width="28" height="28" viewBox="0 0 32 32">
                        <circle cx="16" cy="16" r="13" fill="none" stroke="#94a3b8" stroke-width="1.8" stroke-dasharray="3,3"/>
                        <path d="M11 18 C11 12, 21 12, 21 18" fill="none" stroke="#94a3b8" stroke-width="1.6"/>
                    </svg>
                    <div>{no_img_txt}</div>
                </div>
                """

            if r_state == "CLASSIFIED" and crop is not None:
                pat_raw = crop.get_pattern_display()
                if is_bn:
                    pmap = {"Arch": "আর্চ (Arch)", "Loop": "লুপ (Loop)", "Whorl": "হোর্ল (Whorl)"}
                    pat_txt = pmap.get(pat_raw, pat_raw)
                else:
                    pat_txt = pat_raw
                state_badge = f"<span class='f-badge f-badge-green'>{'যাচাইকৃত শ্রেণিবদ্ধ' if is_bn else 'CLASSIFIED'}</span>"
            elif r_state == "AWAITING_REVIEW":
                pat_txt = "পর্যালোচনা অপেক্ষমান" if is_bn else "Awaiting Review"
                state_badge = f"<span class='f-badge f-badge-amber'>{'পর্যালোচনা অপেক্ষমান' if is_bn else 'AWAITING REVIEW'}</span>"
            elif r_state == "CONFIRMED_UNCLASSIFIABLE":
                pat_txt = "অশ্রেণিবদ্ধযোগ্য" if is_bn else "Unclassifiable"
                state_badge = f"<span class='f-badge f-badge-slate'>{'অস্পষ্ট নিশ্চিতকৃত' if is_bn else 'UNCLASSIFIABLE'}</span>"
            elif r_state == "REJECTED_QUALITY":
                pat_txt = "মান বাতিল" if is_bn else "Quality Rejected"
                state_badge = f"<span class='f-badge f-badge-red'>{'বাতিল (নিম্নমান)' if is_bn else 'REJECTED QUALITY'}</span>"
            else:
                pat_txt = "সংগৃহীত নয়" if is_bn else "Not Captured"
                state_badge = f"<span class='f-badge f-badge-muted'>{'সংগৃহীত নয়' if is_bn else 'NOT CAPTURED'}</span>"

            cards_html += f"""
            <div class="v3-finger-card">
                <div class="v3-finger-hdr">{f_title}</div>
                <div class="v3-finger-img">{img_box}</div>
                <div class="v3-finger-body">
                    <div class="v3-finger-pat">{pat_txt}</div>
                    <div class="v3-finger-meta">{'মান:' if is_bn else 'Quality:'} <strong>{q_label}</strong></div>
                    <div class="v3-finger-meta">{'স্পষ্টতা:' if is_bn else 'Sharp:'} {sharp_str} | {'কনট্রাস্ট:' if is_bn else 'Cont:'} {contr_str}</div>
                    <div style="margin-top: 1.2mm;">{state_badge}</div>
                </div>
            </div>
            """
        return f"<div class='v3-finger-grid'>{cards_html}</div>"

    # Page 4 Pattern Distribution block
    if valid_pattern_count > 0:
        loop_cnt = verified_dist["LOOP"]
        whorl_cnt = verified_dist["WHORL"]
        arch_cnt = verified_dist["ARCH"]
        loop_pct = round(loop_cnt / valid_pattern_count * 100.0, 1)
        whorl_pct = round(whorl_cnt / valid_pattern_count * 100.0, 1)
        arch_pct = round(arch_cnt / valid_pattern_count * 100.0, 1)

        dist_block_html = f"""
        <table class="v3-table">
            <thead>
                <tr>
                    <th style="width:26%;">{'প্যাটার্ন শ্রেণি' if is_bn else 'Morphological Class'}</th>
                    <th style="width:18%;">{'যাচাইকৃত সংখ্যা' if is_bn else 'Verified Digits'}</th>
                    <th style="width:20%;">{'শতাংশ (N=' + fmt_num(valid_pattern_count) + ')' if is_bn else f'Candidate Share (N={valid_pattern_count})'}</th>
                    <th style="width:36%;">{'শারীরবৃত্তীয় ল্যান্ডমার্ক বৈশিষ্ট্য (Cummins & Midlo, 1943)' if is_bn else 'Defining Anatomical Landmarks (Cummins & Midlo, 1943)'}</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>{'লুপ (Loop — Ulnar/Radial)' if is_bn else 'Loop (Ulnar / Radial)'}</strong></td>
                    <td><strong>{fmt_num(loop_cnt)}</strong></td>
                    <td><strong>{fmt_num(loop_pct)}%</strong></td>
                    <td>{'১টি কেন্দ্রীয় কোর এবং ১টি ডেল্টা ট্রাইরেডিয়াস (Δ = ১)' if is_bn else 'Single central core with one recurving delta triradius (Delta = 1)'}</td>
                </tr>
                <tr>
                    <td><strong>{'হোর্ল (Whorl — Spiral/Target)' if is_bn else 'Whorl (Spiral / Concentric)'}</strong></td>
                    <td><strong>{fmt_num(whorl_cnt)}</strong></td>
                    <td><strong>{fmt_num(whorl_pct)}%</strong></td>
                    <td>{'বৃত্তাকার বা সর্পিল রেখা এবং কমপক্ষে ২টি ডেল্টা (Δ ≥ ২)' if is_bn else 'Concentric or spiral ridge circuits with two or more deltas (Delta >= 2)'}</td>
                </tr>
                <tr>
                    <td><strong>{'আর্চ (Arch — Plain/Tented)' if is_bn else 'Arch (Plain / Tented)'}</strong></td>
                    <td><strong>{fmt_num(arch_cnt)}</strong></td>
                    <td><strong>{fmt_num(arch_pct)}%</strong></td>
                    <td>{'অবিচ্ছিন্ন ঢেউয়ের মতো রেখা প্রবাহ; কোনো ডেল্টা নেই (Δ = ০)' if is_bn else 'Continuous wave-like ridge elevation with zero delta landmarks (Delta = 0)'}</td>
                </tr>
            </tbody>
        </table>
        """
    else:
        dist_block_html = f"""
        <div class="v3-pending-banner">
            <strong>{'যাচাইকৃত প্যাটার্ন বিভাজন উপলব্ধ নয় (N = ০ শ্রেণিবদ্ধ আঙুল)' if is_bn else 'Verified Pattern Distribution Not Available (N = 0 Classified Digits)'}</strong><br/>
            <span>
                {'কোনো আঙুলের ছাপ এখনো মানব-যাচাইকৃত আর্চ, লুপ বা হোর্ল হিসেবে শ্রেণিবদ্ধ হয়নি। টিচারমিত্রের বৈজ্ঞানিক অখণ্ডতা নীতিমালা অনুযায়ী শূন্য হর (Zero-Denominator) অবস্থায় শতাংশ গণনা স্থগিত রাখা হয়েছে।'
                 if is_bn else
                 'No finger impressions have been human-classified as Arch, Loop, or Whorl yet. Under TeacherMitra data integrity rules, zero-denominator percentages are deferred until human morphological review is completed.'}
            </span>
        </div>
        """

    # Page 6 Questionnaire Insights
    arch_completed = archetype_data.get("status") == "COMPLETED"
    arch_scores = (archetype_data.get("scores") or {}) if arch_completed else {}
    arch_primary = archetype_data.get("primary") if arch_completed else None
    arch_secondary = archetype_data.get("secondary") if arch_completed else None
    arch_mixed = bool(archetype_data.get("is_mixed", False)) if arch_completed else False

    bird_specs = [
        ("EAGLE", "ঈগল (Eagle)" if is_bn else "Eagle", "লক্ষ্য ও কর্মোদ্যোগ" if is_bn else "Goal & Action Focus", "#d97706", "#fffbeb"),
        ("OWL", "পেঁচা (Owl)" if is_bn else "Owl", "যুক্তি ও বিশ্লেষণ" if is_bn else "Logic & Methodical Inquiry", "#1e3a8a", "#eff6ff"),
        ("PEACOCK", "ময়ূর (Peacock)" if is_bn else "Peacock", "সৃজন ও ভাবপ্রকাশ" if is_bn else "Expression & Dialogue", "#7c3aed", "#faf5ff"),
        ("DOVE", "ঘুঘু (Dove)" if is_bn else "Dove", "সহমর্মিতা ও দলগত কাজ" if is_bn else "Harmony & Collaboration", "#0d9488", "#f0fdfa"),
    ]
    bird_cards_html = ""
    for b_key, b_name, b_sub, b_col, b_bg in bird_specs:
        b_val = arch_scores.get(b_key) if arch_completed else None
        if b_val is not None:
            b_score_str = f"{fmt_num(f'{float(b_val):.1f}')}%"
            if arch_mixed and b_key in (arch_primary, arch_secondary):
                b_state_str = "মিশ্র প্রতিফলন" if is_bn else "Balanced Reflection"
            elif b_key == arch_primary:
                b_state_str = "প্রধান প্রবণতা" if is_bn else "Primary Reflection"
            elif b_key == arch_secondary:
                b_state_str = "সহযোগী প্রবণতা" if is_bn else "Secondary Reflection"
            else:
                b_state_str = "স্ব-প্রতিবেদিত অনুপাত" if is_bn else "Reported Share"
        else:
            b_score_str = "অপেক্ষমান" if is_bn else "Pending"
            b_state_str = "উত্তর সংগৃহীত হয়নি" if is_bn else "Unassessed Domain"

        bird_cards_html += f"""
        <div class="v3-bird-card" style="background:{b_bg}; border-color:{b_col};">
            <div class="v3-bird-hdr" style="background:{b_col};">{b_name}</div>
            <div class="v3-bird-body">
                <div class="v3-bird-sub" style="color:{b_col};">{b_sub}</div>
                <div class="v3-bird-score" style="color:{b_col};">{b_score_str}</div>
                <div class="v3-bird-state">{b_state_str}</div>
            </div>
        </div>
        """

    pref_dims = (pref_data.get("dimensions") or {}) if isinstance(pref_data, dict) else {}
    pref_rows = [
        ("visual_materials", "দৃশ্যগত উপাদান (চিত্র ও ডায়াগ্রাম)" if is_bn else "Visual Materials (Diagrams & Charts)", "#0d9488"),
        ("listening_discussion", "শ্রবণ ও আলোচনা (বক্তৃতা ও প্রশ্নোত্তর)" if is_bn else "Listening & Discussion (Dialogue)", "#1e3a8a"),
        ("reading_writing", "পঠন ও লিখিত নোট (পাঠ্যপুস্তক)" if is_bn else "Reading & Written Notes", "#0284c7"),
        ("hands_on_demos", "হাতে-কলমে অনুশীলন ও প্রয়োগ" if is_bn else "Hands-on Practice & Building", "#d97706"),
        ("individual_study", "একক মনোযোগী অধ্যয়ন" if is_bn else "Individual Independent Study", "#7c3aed"),
        ("collaborative_study", "দলগত সহপাঠী অধ্যয়ন" if is_bn else "Collaborative Group Study", "#e11d48"),
        ("practice_problem_solving", "কাঠামোবদ্ধ সমস্যা সমাধান অনুশীলন" if is_bn else "Structured Problem-Solving Drills", "#16a34a"),
    ]
    pref_bars_html = ""
    for d_key, d_label, d_col in pref_rows:
        d_info = pref_dims.get(d_key) if isinstance(pref_dims.get(d_key), dict) else {}
        sc = d_info.get("score")
        if sc is not None:
            w_pct = max(0.0, min(100.0, float(sc)))
            val_txt = f"{fmt_num(f'{w_pct:.0f}')}%"
        else:
            w_pct = 0.0
            val_txt = "অপেক্ষমান" if is_bn else "Pending"

        pref_bars_html += f"""
        <div class="v3-bar-row">
            <div class="v3-bar-lbl">{d_label}</div>
            <div class="v3-bar-track">
                <div class="v3-bar-fill" style="width:{w_pct}%; background:{d_col};"></div>
            </div>
            <div class="v3-bar-val">{val_txt}</div>
        </div>
        """

    mi_domains = (mi_data.get("domains") or {}) if isinstance(mi_data, dict) else {}
    mi_rows = [
        ("logical_mathematical", "যৌক্তিক ও গাণিতিক কার্যক্রম" if is_bn else "Logical & Mathematical Activities", "#0d9488"),
        ("linguistic", "ভাষাগত ও বাচনিক কার্যক্রম" if is_bn else "Linguistic & Verbal Activities", "#1e3a8a"),
        ("visual_spatial", "স্থানিক ও চাক্ষুষ নকশা" if is_bn else "Visual & Spatial Design", "#0284c7"),
        ("bodily_kinesthetic", "শারীরিক ও ব্যবহারিক নির্মাণ" if is_bn else "Bodily & Hands-On Maker Activities", "#d97706"),
        ("musical", "সঙ্গীত ও ছন্দময় চর্চা" if is_bn else "Musical & Rhythmic Exploration", "#7c3aed"),
        ("interpersonal", "আন্তঃব্যক্তিক ও দলগত সমন্বয়" if is_bn else "Interpersonal & Peer Collaboration", "#e11d48"),
        ("intrapersonal", "আত্ম-মনন ও লক্ষ্য পরিকল্পনা" if is_bn else "Intrapersonal & Reflective Planning", "#16a34a"),
        ("naturalistic", "প্রকৃতি ও পরিবেশ পর্যবেক্ষণ" if is_bn else "Naturalistic & Ecological Inquiry", "#14b8a6"),
    ]
    mi_bars_html = ""
    for m_key, m_label, m_col in mi_rows:
        m_info = mi_domains.get(m_key) if isinstance(mi_domains.get(m_key), dict) else {}
        sc = m_info.get("score")
        if sc is not None:
            w_pct = max(0.0, min(100.0, float(sc)))
            val_txt = f"{fmt_num(f'{w_pct:.0f}')}%"
        else:
            w_pct = 0.0
            val_txt = "অপেক্ষমান" if is_bn else "Pending"

        mi_bars_html += f"""
        <div class="v3-bar-row">
            <div class="v3-bar-lbl" style="width:48%;">{m_label}</div>
            <div class="v3-bar-track">
                <div class="v3-bar-fill" style="width:{w_pct}%; background:{m_col};"></div>
            </div>
            <div class="v3-bar-val" style="width:16%;">{val_txt}</div>
        </div>
        """

    # Page 7 Career Exploration Cards
    career_cards_html = ""
    for fam in (career_matches or [])[:4]:
        fid = fam.get("id", "")
        m_level = fam.get("match_level", "Unassessed")
        if is_bn and fid in CAREER_ENRICHMENT_BN:
            b_meta = CAREER_ENRICHMENT_BN[fid]
            f_title = b_meta["title"]
            f_subs = b_meta["subjects"]
            f_skills = b_meta["skills"]
            f_proj = b_meta["projects_hobbies"]
            f_act = b_meta["exploration_activity"]
        else:
            e_meta = CAREER_ENRICHMENT_EN.get(fid, {})
            f_title = html_lib.escape(str(fam.get("title", "")))
            f_subs = html_lib.escape(", ".join(fam.get("foundation_subjects", [])))
            f_skills = html_lib.escape(", ".join(fam.get("core_skills", [])))
            f_proj = html_lib.escape(e_meta.get("projects_hobbies", "School clubs, reading, and guided maker projects"))
            f_act = html_lib.escape(e_meta.get("exploration_activity", "Participate in a school project or workshop in this domain."))

        if m_level == "High Alignment":
            m_badge = f"<span class='pill pill-green'>{'উচ্চ আগ্রহ সামঞ্জস্য (High Alignment)' if is_bn else 'High Alignment (Reported Interests)'}</span>"
        elif m_level == "Moderate Alignment":
            m_badge = f"<span class='pill pill-amber'>{'অন্বেষণের উপযোগী (Moderate Alignment)' if is_bn else 'Worth Exploring (Subject Overlap)'}</span>"
        elif m_level == "Exploratory":
            m_badge = f"<span class='pill pill-slate'>{'প্রাথমিক অন্বেষণ (Exploratory)' if is_bn else 'Exploratory Horizon'}</span>"
        else:
            m_badge = f"<span class='pill pill-muted'>{'অমূল্যায়িত (আগ্রহ জরিপ অপেক্ষমান)' if is_bn else 'Unassessed (Awaiting Interest Survey)'}</span>"

        career_cards_html += f"""
        <div class="v3-career-card">
            <div class="v3-career-top">
                <strong>{f_title}</strong>
                {m_badge}
            </div>
            <div class="v3-career-grid">
                <div><strong>{'বিদ্যালয় বিষয়:' if is_bn else 'School Subjects:'}</strong> {f_subs}</div>
                <div><strong>{'বিকাশযোগ্য দক্ষতা:' if is_bn else 'Skills to Build:'}</strong> {f_skills}</div>
                <div><strong>{'প্রজেক্ট ও শখ:' if is_bn else 'Projects & Hobbies:'}</strong> {f_proj}</div>
                <div><strong>{'বাস্তব অন্বেষণ কাজ:' if is_bn else 'Practical Activity:'}</strong> {f_act}</div>
            </div>
        </div>
        """

    # Page 8+: Development Goals Localization & Adaptive Chunking (Steps 2 & 3)
    approved_goal_translations = extra_data.get("approved_goal_translations") or {}
    tf_order = {"30_DAYS": 1, "90_DAYS": 2, "180_DAYS": 3}
    all_goals = sorted(
        list(assessment.development_goals.all()),
        key=lambda g: (tf_order.get(getattr(g, "timeframe", ""), 99), getattr(g, "target_date", date.max)),
    )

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

        # Check explicit approved translation map (by PK, exact title key, or timeframe key)
        approved_entry = (
            approved_goal_translations.get(str(g.pk))
            or approved_goal_translations.get(raw_title)
            or approved_goal_translations.get(str(getattr(g, "timeframe", "")))
        )
        if is_bn and isinstance(approved_entry, dict):
            g_title = html_lib.escape(str(approved_entry.get("goal_title", raw_title)))
            g_steps = html_lib.escape(str(approved_entry.get("action_steps", raw_steps)))
        else:
            # Preserve user-authored free text in its original language without silent replacement
            g_title = html_lib.escape(raw_title)
            g_steps = html_lib.escape(raw_steps)
            if is_bn and raw_title and all(ord(ch) < 128 for ch in raw_title):
                g_title = f"{g_title} <span class='orig-lang-tag'>[মূল ইংরেজি নোট]</span>"

        return f"<tr><td><strong>{g_tf}</strong></td><td><strong>{g_title}</strong></td><td>{g_steps}</td></tr>"

    # Chunk goals at most 3 per page so Page 8 never overflows bottom margin
    if all_goals:
        goal_chunks = [all_goals[i:i + 3] for i in range(0, len(all_goals), 3)]
    else:
        goal_chunks = [[]]

    total_pages = 7 + len(goal_chunks)

    def make_header(section_label: str) -> str:
        return f"""
        <div class="v3-header">
            <div class="v3-header-left">
                <strong>{BRAND_NAME}</strong> &bull; <span>{section_label}</span>
            </div>
            <div class="v3-header-right">
                <span class="ref-chip">{student_ref}</span>
            </div>
        </div>
        """

    def make_footer(page_num: int) -> str:
        p_str = fmt_num(page_num)
        tot_str = fmt_num(total_pages)
        return f"""
        <div class="v3-footer">
            <div>{c['footer_left']}</div>
            <div><span class="ver-chip">{V3_PROTOTYPE_SCHEMA_VERSION}</span> &bull; <strong>{c['page_word']} {p_str} {c['of_word']} {tot_str}</strong></div>
        </div>
        """

    # Build Page 8 (and any continuation pages 9+ if > 3 goals exist)
    milestone_pages_html = ""
    for chunk_idx, chunk in enumerate(goal_chunks):
        pg_no = 8 + chunk_idx
        is_cont = chunk_idx > 0
        tag_txt = (f"{c['p8_tag']} (CONT.)" if not is_bn else f"{c['p8_tag']} (ক্রমশ)") if is_cont else c["p8_tag"]
        title_txt = (f"{c['p8_title']} (Continuation)" if not is_bn else f"{c['p8_title']} (অতিরিক্ত পাতা)") if is_cont else c["p8_title"]

        if chunk:
            rows_html = "".join(format_goal_row(g) for g in chunk)
        else:
            empty_g = (
                "কোনো ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা এখনো নিবন্ধিত হয়নি। কাউন্সেলিং অধিবেশনে শিক্ষার্থী ও অভিভাবকের সাথে আলোচনা করে ৩০/৯০/১৮০ দিনের লক্ষ্য নির্ধারণ করা হবে।"
                if is_bn
                else "No personal development goals registered yet. Concrete 30/90/180-day milestones will be co-designed during the counselling session."
            )
            rows_html = f"<tr><td colspan='3' style='text-align:center; color:#64748b;'><em>{empty_g}</em></td></tr>"

        milestone_pages_html += f"""
        <div class="v3-page" id="v3-page-{pg_no:02d}">
            <div class="v3-main">
                {make_header(tag_txt)}
                <div class="sec-tag">{tag_txt}</div>
                <h1 class="page-h1">{title_txt}</h1>
                <p class="page-lead">{c['p8_lead']}</p>

                <h2 class="sub-h2">{'১. পর্যায়ক্রমিক অভ্যাস ও দক্ষতা বিকাশের কাঠামো' if is_bn else '1. Progressive 30 / 90 / 180-Day Habit & Skill Architecture'}</h2>
                {_svg_milestone_growth_diagram(is_bn)}

                <h2 class="sub-h2">{'২. শিক্ষার্থীর নিবন্ধিত ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা' if is_bn else '2. Registered Personal Development Milestones'}</h2>
                <table class="v3-table">
                    <thead>
                        <tr>
                            <th style="width:25%;">{'সময়সীমা' if is_bn else 'Milestone Window'}</th>
                            <th style="width:33%;">{'লক্ষ্য শিরোনাম' if is_bn else 'Development Goal'}</th>
                            <th style="width:42%;">{'কার্যকর পদক্ষেপ ও অভ্যাস' if is_bn else 'Concrete Action Steps'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows_html}
                    </tbody>
                </table>

                <h2 class="sub-h2">{'৩. অভিভাবক ও শিক্ষকদের জন্য ব্যবহারিক সহায়তা নির্দেশিকা' if is_bn else '3. Practical Action Guide for Guardians & Educators'}</h2>
                <div class="scope-card" style="margin-bottom:3mm;">
                    <div>
                        {'• <strong>বাড়ির অধ্যয়ন পরিবেশ (অভিভাবক):</strong> তুলনামূলক চাপ পরিহার করে প্রতিদিন ৪৫ মিনিটের বিক্ষেপহীন পোমোডোরো (Pomodoro) অধ্যয়নের রুটিন ও সাপ্তাহিক প্রজেক্টে উৎসাহ দিন।<br/>'
                         '• <strong>শ্রেণিকক্ষের কৌশল (শিক্ষক):</strong> পাঠ্যবিষয় বোঝাতে দৃশ্যগত ডায়াগ্রাম, সহপাঠী আলোচনা এবং হাতে-কলমে সমস্যা সমাধানের সমন্বয় ঘটান।'
                         if is_bn else
                         '• <strong>Home Study Environment (Guardians):</strong> Avoid comparative pressure; support a consistent 45-minute distraction-free Pomodoro study block and celebrate weekly project milestones.<br/>'
                         '• <strong>Classroom Differentiation (Educators):</strong> Pair textbook reading with visual concept maps, peer explanation (Feynman method), and hands-on problem sets.'}
                    </div>
                </div>

                <div class="provenance-strip" style="margin-bottom:0;">
                    <strong>{'সংস্করণ ও তথ্যের অখণ্ডতা প্রত্যয়ন:' if is_bn else 'Version & Provenance Certification:'}</strong>
                    {schema_template_label} &bull; {revision_label} &bull; {data_mode_label}
                </div>
            </div>
            {make_footer(pg_no)}
        </div>
        """

    line_height_body = "1.58" if is_bn else "1.48"

    html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{BRAND_NAME} V3 Prototype - {student_ref}</title>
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
    margin: 0;
}}

* {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}}

body {{
    margin: 0;
    padding: 0;
    background: #ffffff;
    color: #0f172a;
    font-family: 'Noto Sans Bengali', 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    font-size: 10.2pt;
    line-height: {line_height_body};
    font-feature-settings: "liga" 1, "calt" 1;
}}

/* Print-safe A4 Page Container: NO overflow:hidden clipping, >=14mm bottom margin */
.v3-page {{
    width: 210mm;
    min-height: 297mm;
    padding: 13.5mm 15mm 14.5mm 15mm;
    position: relative;
    page-break-after: always;
    break-after: page;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background: #ffffff;
}}

.v3-page:last-child {{
    page-break-after: auto;
    break-after: auto;
}}

.v3-main {{
    flex: 1;
    display: flex;
    flex-direction: column;
}}

/* Running Header & Footer */
.v3-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 2.2mm;
    margin-bottom: 3mm;
    border-bottom: 1.5px solid #cbd5e1;
    font-size: 9pt;
    color: #334155;
}}
.v3-header-left strong {{
    color: #1e3a8a;
    font-size: 10pt;
}}
.ref-chip {{
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    padding: 0.7mm 2.6mm;
    border-radius: 4px;
    font-weight: bold;
    font-size: 8.6pt;
}}
.ver-chip {{
    background: #f0fdfa;
    color: #0f766e;
    border: 1px solid #99f6e4;
    padding: 0.5mm 2mm;
    border-radius: 3px;
    font-weight: bold;
    font-size: 8.2pt;
}}
.v3-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 2.2mm;
    margin-top: 3mm;
    border-top: 1px solid #cbd5e1;
    font-size: 8.5pt;
    color: #475569;
}}

/* Section & Page Titles */
.sec-tag {{
    display: inline-block;
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    font-size: 8.5pt;
    font-weight: bold;
    padding: 0.8mm 2.8mm;
    border-radius: 4px;
    margin-bottom: 1.6mm;
    align-self: flex-start;
}}
.page-h1 {{
    font-size: 16.8pt;
    font-weight: bold;
    color: #0f172a;
    margin: 0 0 1.8mm 0;
    line-height: 1.24;
}}
.page-lead {{
    font-size: 10.2pt;
    color: #334155;
    margin: 0 0 3mm 0;
}}
.sub-h2 {{
    font-size: 11.4pt;
    font-weight: bold;
    color: #1e3a8a;
    margin: 2.5mm 0 1.6mm 0;
    padding-bottom: 0.8mm;
    border-bottom: 1.2px solid #e2e8f0;
}}

/* Page 1: Editorial Cover Layout */
.cover-hero-box {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 62%, #0f766e 100%);
    color: #ffffff;
    padding: 6.5mm 7mm;
    border-radius: 10px;
    margin-bottom: 3.5mm;
}}
.cover-brand-bar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 4mm;
}}
.cover-edition-pill {{
    background: rgba(255,255,255,0.16);
    border: 1px solid rgba(255,255,255,0.35);
    color: #99f6e4;
    font-size: 8.2pt;
    font-weight: bold;
    padding: 1mm 3mm;
    border-radius: 4px;
}}
.cover-title {{
    font-size: 20.5pt;
    font-weight: bold;
    line-height: 1.24;
    margin: 0 0 2mm 0;
    color: #ffffff;
}}
.cover-sub {{
    font-size: 10.4pt;
    color: #e2e8f0;
    margin: 0;
}}

/* Cover Candidate Identity Showcase Card */
.cov-showcase-card {{
    border: 1.6px solid #93c5fd;
    border-radius: 10px;
    background: #f8fafc;
    margin-top: 3.5mm;
    margin-bottom: 3.5mm;
}}
.cov-showcase-hdr {{
    background: #1e3a8a;
    color: #ffffff;
    font-weight: bold;
    font-size: 10pt;
    padding: 2.2mm 4.5mm;
    border-radius: 8px 8px 0 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.cov-showcase-body {{
    display: flex;
    align-items: center;
    gap: 5mm;
    padding: 3.8mm 4.5mm;
}}
.cov-avatar {{
    width: 24mm;
    height: 24mm;
    border-radius: 50%;
    overflow: hidden;
    border: 2px solid #1d4ed8;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #eff6ff;
}}
.cov-avatar img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
}}
.cov-avatar-monogram span {{
    font-size: 16pt;
    font-weight: bold;
    color: #1e3a8a;
}}
.cov-meta-grid {{
    flex: 1;
    display: table;
    width: 100%;
    border-collapse: collapse;
}}
.cov-meta-row {{
    display: table-row;
}}
.cov-meta-lbl {{
    display: table-cell;
    width: 35%;
    padding: 1.4mm 2.5mm;
    font-weight: bold;
    color: #475569;
    font-size: 9.5pt;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
}}
.cov-meta-val {{
    display: table-cell;
    width: 65%;
    padding: 1.4mm 2.5mm;
    color: #0f172a;
    font-size: 9.8pt;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
    overflow-wrap: break-word;
    word-break: break-word;
}}

/* Tables & Callout Panels */
.v3-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 2.2mm;
    font-size: 9.4pt;
}}
.v3-table th {{
    background: #1e3a8a;
    color: #ffffff;
    text-align: left;
    padding: 1.6mm 2.6mm;
    font-weight: bold;
    border: 1px solid #1e3a8a;
}}
.v3-table td {{
    padding: 1.6mm 2.6mm;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    overflow-wrap: break-word;
}}
#v3-page-02 .v3-table {{
    line-height: 1.35;
    margin-bottom: 1.8mm;
}}
#v3-page-02 .v3-table th,
#v3-page-02 .v3-table td {{
    padding: 1.1mm 2.2mm;
    font-size: 9pt;
}}
#v3-page-02 .page-lead {{
    margin-bottom: 2mm;
}}
#v3-page-02 .sub-h2 {{
    margin: 1.8mm 0 1.2mm 0;
}}
.v3-table tr:nth-child(even) td {{
    background: #f8fafc;
}}

.scope-card {{
    border: 1.5px solid #0d9488;
    background: #f0fdfa;
    border-radius: 8px;
    padding: 3.2mm 4.2mm;
    font-size: 9.5pt;
    color: #134e4a;
}}
.scope-card-title {{
    font-weight: bold;
    color: #0f766e;
    font-size: 10pt;
    margin-bottom: 1mm;
}}

.v3-pending-banner {{
    border: 1.5px solid #0d9488;
    background: #f0fdfa;
    border-radius: 6px;
    padding: 2.8mm 3.8mm;
    font-size: 9.4pt;
    color: #134e4a;
    margin-bottom: 2.6mm;
}}

.provenance-strip {{
    background: #eff6ff;
    border-left: 3.5px solid #1d4ed8;
    padding: 2mm 3.4mm;
    font-size: 9pt;
    color: #1e3a8a;
    margin-bottom: 2.4mm;
    border-radius: 0 5px 5px 0;
}}

.orig-lang-tag {{
    display: inline-block;
    font-size: 8pt;
    color: #64748b;
    font-weight: normal;
}}

/* Status Pills */
.pill {{
    display: inline-block;
    padding: 0.6mm 2.2mm;
    border-radius: 4px;
    font-size: 8.4pt;
    font-weight: bold;
}}
.pill-green {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
.pill-amber {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}
.pill-slate {{ background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }}
.pill-red {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
.pill-muted {{ background: #f8fafc; color: #64748b; border: 1px solid #e2e8f0; }}

/* Page 5 Finger Gallery Grid */
.v3-finger-grid {{
    display: flex;
    gap: 2.2mm;
    margin-bottom: 2.5mm;
}}
.v3-finger-card {{
    flex: 1;
    border: 1.3px solid #cbd5e1;
    border-radius: 6px;
    background: #ffffff;
    display: flex;
    flex-direction: column;
}}
.v3-finger-hdr {{
    background: #1e3a8a;
    color: #ffffff;
    font-size: 8.4pt;
    font-weight: bold;
    text-align: center;
    padding: 1.4mm 1mm;
    border-radius: 4px 4px 0 0;
}}
.v3-finger-img {{
    height: 28mm;
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 1px solid #e2e8f0;
    padding: 1mm;
}}
.v3-finger-img img {{
    max-width: 100%;
    max-height: 25mm;
    width: auto;
    height: auto;
    object-fit: contain;
}}
.missing-crop-placeholder {{
    text-align: center;
    color: #64748b;
    font-size: 8.2pt;
}}
.v3-finger-body {{
    padding: 1.6mm 1.4mm;
    text-align: center;
    font-size: 8.4pt;
}}
.v3-finger-pat {{
    font-weight: bold;
    color: #0f172a;
    font-size: 9pt;
    margin-bottom: 0.5mm;
}}
.v3-finger-meta {{
    color: #334155;
    font-size: 8pt;
}}
.f-badge {{
    display: inline-block;
    padding: 0.6mm 1.8mm;
    border-radius: 3px;
    font-size: 7.8pt;
    font-weight: bold;
}}
.f-badge-green {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
.f-badge-amber {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}
.f-badge-slate {{ background: #e2e8f0; color: #334155; border: 1px solid #cbd5e1; }}
.f-badge-red {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
.f-badge-muted {{ background: #f1f5f9; color: #64748b; border: 1px solid #cbd5e1; }}

/* Page 6 Bird & Progress Bars */
.v3-bird-grid {{
    display: flex;
    gap: 2.5mm;
    margin-bottom: 2.4mm;
}}
.v3-bird-card {{
    flex: 1;
    border: 1.5px solid #cbd5e1;
    border-radius: 6px;
    text-align: center;
}}
.v3-bird-hdr {{
    color: #ffffff;
    font-weight: bold;
    font-size: 9.5pt;
    padding: 1.5mm 1mm;
    border-radius: 4px 4px 0 0;
}}
.v3-bird-body {{
    padding: 1.8mm 1.5mm;
}}
.v3-bird-sub {{
    font-size: 8.4pt;
    font-weight: bold;
    margin-bottom: 0.8mm;
}}
.v3-bird-score {{
    font-size: 11.8pt;
    font-weight: bold;
    background: #ffffff;
    border-radius: 4px;
    padding: 0.8mm;
    margin-bottom: 0.6mm;
}}
.v3-bird-state {{
    font-size: 8pt;
    color: #475569;
    font-weight: bold;
}}

.v3-bar-box {{
    border: 1.2px solid #cbd5e1;
    background: #f8fafc;
    border-radius: 6px;
    padding: 2.2mm 3.2mm;
    margin-bottom: 2.2mm;
}}
.v3-bar-row {{
    display: flex;
    align-items: center;
    gap: 2.4mm;
    margin-bottom: 1.4mm;
}}
.v3-bar-row:last-child {{
    margin-bottom: 0;
}}
.v3-bar-lbl {{
    width: 44%;
    font-size: 9pt;
    font-weight: bold;
    color: #1e293b;
}}
.v3-bar-track {{
    flex: 1;
    height: 3.6mm;
    background: #e2e8f0;
    border-radius: 2mm;
}}
.v3-bar-fill {{
    height: 100%;
    border-radius: 2mm;
}}
.v3-bar-val {{
    width: 14%;
    text-align: right;
    font-size: 9pt;
    font-weight: bold;
    color: #1e3a8a;
}}

/* Page 7 Career Cards */
.v3-career-card {{
    border: 1.3px solid #cbd5e1;
    border-radius: 6px;
    background: #f8fafc;
    padding: 2.4mm 3.5mm;
    margin-bottom: 2.4mm;
}}
.v3-career-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.2mm;
    font-size: 10pt;
    color: #0f172a;
}}
.v3-career-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1mm 3.5mm;
    font-size: 9pt;
    color: #334155;
}}
</style>
</head>
<body>

<!-- ===================================================================== -->
<!-- PAGE 1: PREMIUM ILLUSTRATED COVER PAGE                                -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-01">
    <div class="v3-main">
        <div class="cover-hero-box">
            <div class="cover-brand-bar">
                <div style="display:flex; align-items:center; gap:3.2mm;">
                    {_svg_brand_crest(48)}
                    <div>
                        <div style="font-size:15pt; font-weight:bold; letter-spacing:0.3px;">{BRAND_NAME}</div>
                        <div style="font-size:8.8pt; color:#99f6e4;">{BRAND_SUBTITLE} &bull; {BRAND_WEBSITE}</div>
                    </div>
                </div>
                <div class="cover-edition-pill">{c['edition_pill']}</div>
            </div>
            <h1 class="cover-title">{c['hero_title']}</h1>
            <p class="cover-sub">{c['hero_subtitle']}</p>
        </div>

        {_svg_cover_discovery_scene(is_bn)}

        <div class="cov-showcase-card">
            <div class="cov-showcase-hdr">
                <span>{c['cover_card_title']}</span>
                <span>{student_ref} &bull; {V3_PROTOTYPE_SCHEMA_VERSION}</span>
            </div>
            <div class="cov-showcase-body">
                {avatar_html}
                <div class="cov-meta-grid">
                    <div class="cov-meta-row">
                        <div class="cov-meta-lbl">{c['lbl_student_name']}</div>
                        <div class="cov-meta-val"><strong style="font-size:10.6pt; color:#1e3a8a;">{student_name}</strong></div>
                    </div>
                    <div class="cov-meta-row">
                        <div class="cov-meta-lbl">{c['lbl_centre']}</div>
                        <div class="cov-meta-val"><strong>{centre_name}</strong></div>
                    </div>
                    <div class="cov-meta-row">
                        <div class="cov-meta-lbl">{c['lbl_revision_date']}</div>
                        <div class="cov-meta-val">{revision_label}</div>
                    </div>
                    <div class="cov-meta-row">
                        <div class="cov-meta-lbl">{c['lbl_schema_template']}</div>
                        <div class="cov-meta-val">{schema_template_label}</div>
                    </div>
                    <div class="cov-meta-row">
                        <div class="cov-meta-lbl">{c['lbl_data_mode']}</div>
                        <div class="cov-meta-val"><strong>{data_mode_label}</strong></div>
                    </div>
                </div>
            </div>
        </div>

        <div class="scope-card">
            <div class="scope-card-title">{c['cover_scope_title']}</div>
            <div>{c['cover_scope_body']}</div>
        </div>
    </div>
    {make_footer(1)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 2: STUDENT DETAILS, EVIDENCE ARCHITECTURE & PROVENANCE REGISTER  -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-02">
    <div class="v3-main">
        {make_header(c['p2_tag'])}
        <div class="sec-tag">{c['p2_tag']}</div>
        <h1 class="page-h1">{c['p2_title']}</h1>
        <p class="page-lead">{c['p2_lead']}</p>

        <h2 class="sub-h2">{'১. নিবন্ধিত শিক্ষার্থী, অভিভাবক ও সংস্করণ বিবরণ' if is_bn else '1. Comprehensive Candidate, Guardian, Consent & Version Record'}</h2>
        <table class="v3-table">
            <tbody>
                <tr>
                    <td style="width:23%;"><strong>{c['lbl_student_name']}</strong></td>
                    <td style="width:27%;"><strong>{student_name}</strong></td>
                    <td style="width:23%;"><strong>{c['lbl_reference']}</strong></td>
                    <td style="width:27%;"><strong>{student_ref}</strong></td>
                </tr>
                <tr>
                    <td><strong>{c['lbl_dob_age']}</strong></td>
                    <td>{student_dob} ({student_age})</td>
                    <td><strong>{c['lbl_gender']}</strong></td>
                    <td>{student_gender}</td>
                </tr>
                <tr>
                    <td><strong>{'অভিভাবকের নাম' if is_bn else 'Guardian Name'}</strong></td>
                    <td>{html_lib.escape(assessment.guardian_name or ('নথিভুক্ত নয়' if is_bn else 'Not Recorded'))}</td>
                    <td><strong>{c['lbl_consent']}</strong></td>
                    <td><strong style="color:#15803d;">{consent_badge}</strong></td>
                </tr>
                <tr>
                    <td><strong>{c['lbl_centre']}</strong></td>
                    <td>{centre_name}</td>
                    <td><strong>{c['lbl_assessor']}</strong></td>
                    <td>{assessor_name}</td>
                </tr>
                <tr>
                    <td><strong>{'মূল্যায়ন সংশোধন ও তারিখ' if is_bn else 'Assessment Revision'}</strong></td>
                    <td>{'সংশোধন ' + fmt_num(report_version) + ' (' + assessment_date + ')' if is_bn else f'Revision {report_version} ({assessment_date})'}</td>
                    <td><strong>{'স্কিমা ও টেমপ্লেট' if is_bn else 'Schema & Template'}</strong></td>
                    <td>{V3_PROTOTYPE_SCHEMA_VERSION} &bull; v{fmt_num(V3_PROTOTYPE_TEMPLATE_VERSION)}</td>
                </tr>
                <tr>
                    <td><strong>{'প্রশ্নপত্র ইনভেন্টরি' if is_bn else 'Questionnaire Instrument'}</strong></td>
                    <td>{q_instrument_label}</td>
                    <td><strong>{'উত্তরদাতা' if is_bn else 'Recorded Respondent'}</strong></td>
                    <td>{q_respondent_label}</td>
                </tr>
            </tbody>
        </table>

        <h2 class="sub-h2">{'২. ত্রি-স্তরীয় তথ্য ও বৈজ্ঞানিক বিচ্ছিন্নতা স্থাপত্য' if is_bn else '2. Three-Tier Evidence & Scientific Separation Architecture'}</h2>
        {_svg_evidence_architecture_diagram(is_bn)}

        <h2 class="sub-h2">{'৩. মূল্যায়ন ক্ষেত্রের সম্পন্নতা ও তথ্যের উৎস রেজিস্টার' if is_bn else '3. Domain Completeness, Instrument & Provenance Register'}</h2>
        <table class="v3-table">
            <thead>
                <tr>
                    <th style="width:25%;">{'মূল্যায়ন ক্ষেত্র' if is_bn else 'Assessment Domain'}</th>
                    <th style="width:21%;">{'বর্তমান স্থিতি' if is_bn else 'Completion State'}</th>
                    <th style="width:39%;">{'যন্ত্র, উত্তরদাতা ও ব্যাখ্যার সীমা' if is_bn else 'Instrument, Respondent & Interpretation Scope'}</th>
                    <th style="width:15%;">{'স্কোরিং সূত্র' if is_bn else 'Rule Version'}</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>{'শারীরবৃত্তীয় আঙুলের ছাপ' if is_bn else 'Biometric Ridge Gallery'}</strong></td>
                    <td>{status_pill_html(fp_summary['overall_status'])}</td>
                    <td>{'অপটিক্যাল ছাপ ও মানব পর্যালোচনা (কেবল শারীরিক রূপতত্ত্ব)' if is_bn else 'Optical Sheet Capture & Human Review (Physical Morphology Only)'}</td>
                    <td>v{fmt_num('1.0')}</td>
                </tr>
                <tr>
                    <td><strong>{'চার পাখি আচরণগত প্রতিফলন' if is_bn else 'Four-Bird Behavioral Reflection'}</strong></td>
                    <td>{status_pill_html(archetype_data.get('status', 'UNASSESSED'))}</td>
                    <td>{'স্ব-প্রতিবেদিত আচরণগত প্রশ্নপত্র (ক্লিনিক্যাল রোগনির্ণয় নয়)' if is_bn else 'Self-Reported Behavioral Reflection (Non-Clinical Exploratory Tool)'}</td>
                    <td>v{fmt_num(archetype_data.get('scoring_version', SCORING_RULES_VERSION))}</td>
                </tr>
                <tr>
                    <td><strong>{'৭-মাত্রার শিখন পছন্দ' if is_bn else '7-Dimension Study Preferences'}</strong></td>
                    <td>{status_pill_html(pref_data.get('status', 'UNASSESSED'))}</td>
                    <td>{'স্ব-প্রতিবেদিত অধ্যয়ন স্বাচ্ছন্দ্য জরিপ (পরিবর্তনশীল অভ্যাস)' if is_bn else 'Self-Reported Study Comfort Survey (Flexible Habits, Not Fixed Traits)'}</td>
                    <td>v{fmt_num(pref_data.get('scoring_version', SCORING_RULES_VERSION))}</td>
                </tr>
                <tr>
                    <td><strong>{'বহুমুখী কার্যক্রমের আগ্রহ' if is_bn else 'Multiple Intelligences Interests'}</strong></td>
                    <td>{status_pill_html(mi_data.get('status', 'UNASSESSED'))}</td>
                    <td>{'৮টি ক্ষেত্রে কার্যক্রমের আগ্রহ জরিপ (আইকিউ বা বুদ্ধিমত্তা পরীক্ষা নয়)' if is_bn else '8-Domain Activity Interest Survey (Not an IQ or Cognitive Test)'}</td>
                    <td>v{fmt_num(mi_data.get('scoring_version', SCORING_RULES_VERSION))}</td>
                </tr>
                <tr>
                    <td><strong>{'ক্লিনিক্যাল আইকিউ ও স্নায়বিক ক্ষমতা' if is_bn else 'Clinical IQ & Neurological Battery'}</strong></td>
                    <td><span class="pill pill-muted">{'পরিমাপকৃত নয় (NOT ASSESSED)' if is_bn else 'NOT ASSESSED'}</span></td>
                    <td>{'কোনো ক্লিনিক্যাল মনস্তাত্ত্বিক পরীক্ষা গৃহীত হয়নি' if is_bn else 'No standardized clinical psychometric battery administered'}</td>
                    <td>N/A</td>
                </tr>
            </tbody>
        </table>
    </div>
    {make_footer(2)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 3: ASSESSMENT METHODOLOGY, STUDY ECOSYSTEM & GOVERNANCE          -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-03">
    <div class="v3-main">
        {make_header(c['p3_tag'])}
        <div class="sec-tag">{c['p3_tag']}</div>
        <h1 class="page-h1">{c['p3_title']}</h1>
        <p class="page-lead">{c['p3_lead']}</p>

        <h2 class="sub-h2">{'১. বহু-মাধ্যম অধ্যয়ন ইকোসিস্টেম ও শিখন অভ্যাস' if is_bn else '1. The Whole-Child Study Habits & Multimodal Learning Ecosystem'}</h2>
        {_svg_study_habits_ecosystem(is_bn)}

        <h2 class="sub-h2">{'২. বৈজ্ঞানিক সীমানা ও নৈতিক মানদণ্ড' if is_bn else '2. Scientific Governance & Ethical Boundaries'}</h2>
        <table class="v3-table">
            <thead>
                <tr>
                    <th style="width:50%;">{'টিচারমিত্র যা অনুসরণ করে (প্রমাণভিত্তিক শিক্ষাবিজ্ঞান)' if is_bn else 'What TeacherMitra Practises (Evidence-Based Pedagogy)'}</th>
                    <th style="width:50%;">{'টিচারমিত্র যা প্রত্যাখ্যান করে (বাণিজ্যিক DMIT অপবিজ্ঞান)' if is_bn else 'What TeacherMitra Strictly Rejects (Commercial DMIT Claims)'}</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>{'প্রশ্নপত্র ও সাক্ষাৎকারের মাধ্যমে শিক্ষার্থীর বর্তমান আগ্রহ ও অধ্যয়নের অভ্যাস নিরূপণ করে।' if is_bn else 'Evaluates reported study habits and activity interests via transparent questionnaires.'}</td>
                    <td>{'আঙুলের ছাপ থেকে মস্তিষ্কের লোব, নিউরন সংখ্যা বা জন্মগত আইকিউ (IQ) নির্ধারণের দাবি সম্পূর্ণ বর্জন করে।' if is_bn else 'Rejects inferring cerebral cortex lobes, neuron counts, or innate IQ from fingerprints.'}</td>
                </tr>
                <tr>
                    <td>{'আঙুলের ছাপকে কেবল শারীরবৃত্তীয় রূপতত্ত্ব (Arch, Loop, Whorl) হিসেবে নথিবদ্ধ করে।' if is_bn else 'Documents fingerprint ridge patterns purely as physical anatomical morphology.'}</td>
                    <td>{'আঙুলের রেখা থেকে শিশুর ব্যক্তিত্ব বা নির্দিষ্ট ক্যারিয়ার ভাগ্য নির্ধারণ করে না।' if is_bn else 'Never predicts personality archetypes, learning styles, or career destiny from ridges.'}</td>
                </tr>
                <tr>
                    <td>{'বহু-মাধ্যম অধ্যয়ন (দৃশ্যগত, শ্রবণ ও লিখিত অনুশীলনের সমন্বয়) অনুশীলনে উৎসাহিত করে।' if is_bn else 'Promotes multimodal study strategies combining diagrams, dialogue, and practice.'}</td>
                    <td>{'অসম্পূর্ণ বা খসড়া প্রশ্নপত্রের ক্ষেত্রে কোনো কাল্পনিক বা গড় স্কোর প্রদর্শন করে না।' if is_bn else 'Never displays fabricated fallback percentages when questionnaire responses are missing.'}</td>
                </tr>
            </tbody>
        </table>

        <h2 class="sub-h2">{'৩. অভিভাবক ও শিক্ষকদের জন্য প্রতিবেদন পাঠ নির্দেশিকা' if is_bn else '3. How Guardians & Educators Should Use This Report'}</h2>
        <div class="scope-card">
            <div>
                {'• <strong>নির্ধারণবাদ নয়, অন্বেষণ:</strong> প্রশ্নপত্রের ফলাফল শিক্ষার্থীর বর্তমান পছন্দের প্রতিফলন। নিয়মিত অনুশীলন ও উৎসাহের মাধ্যমে যেকোনো বিষয়ে দক্ষতা বৃদ্ধি সম্ভব।<br/>'
                 '• <strong>শূন্য স্কোর ও অপেক্ষমান তথ্যের পার্থক্য:</strong> কোনো ক্ষেত্র অমূল্যায়িত থাকলে তা সুস্পষ্টভাবে "অপেক্ষমান (Pending)" হিসেবে চিহ্নিত থাকে; আর বৈধ শূন্য রেটিং "০%" হিসেবে সংরক্ষিত হয়।'
                 if is_bn else
                 '• <strong>Exploration Over Labeling:</strong> Questionnaire profiles reflect how the student currently enjoys engaging with tasks. Skills across all academic areas grow through structured practice and encouragement.<br/>'
                 '• <strong>Transparent Missing vs. Zero Data:</strong> Unanswered domains are explicitly marked "Pending / Unassessed", while legitimate zero ratings are preserved as 0.0% without artificial inflation.'}
            </div>
        </div>
    </div>
    {make_footer(3)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 4: FINGERPRINT ANATOMY, PATTERN ARCHETYPES & METRICS GUIDE       -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-04">
    <div class="v3-main">
        {make_header(c['p4_tag'])}
        <div class="sec-tag">{c['p4_tag']}</div>
        <h1 class="page-h1">{c['p4_title']}</h1>
        <p class="page-lead">{c['p4_lead']}</p>

        <h2 class="sub-h2">{'১. ত্বকের ঘর্ষণ রেখার শারীরস্থান ও তিনটি প্রধান প্যাটার্ন আর্কিটাইপ' if is_bn else '1. Epidermal Ridge Cross-Section & Three Primary Pattern Archetypes'}</h2>
        {_svg_epidermal_anatomy_and_patterns(is_bn)}

        <h2 class="sub-h2">{'২. শিক্ষার্থীর মানব-যাচাইকৃত প্যাটার্ন বিভাজন সারাংশ' if is_bn else '2. Candidate Verified Pattern Distribution Summary'}</h2>
        {dist_block_html}

        <h2 class="sub-h2">{'৩. ডার্মাটোইগ্লিফিক পরিমাপ সূচকগুলোর বৈজ্ঞানিক ব্যাখ্যা' if is_bn else '3. Meaning of Morphological & Optical Quality Metrics'}</h2>
        <table class="v3-table">
            <thead>
                <tr>
                    <th style="width:26%;">{'পরিমাপ সূচক (Metric)' if is_bn else 'Biometric Metric'}</th>
                    <th style="width:44%;">{'শারীরবৃত্তীয় ও অপটিক্যাল অর্থ' if is_bn else 'Anatomical & Optical Definition'}</th>
                    <th style="width:30%;">{'প্রতিবেদনে প্রদর্শনের নিয়ম' if is_bn else 'Reporting & Verification Rule'}</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td><strong>{'কোর ও ডেল্টা ট্রাইরেডিয়াস (Core & Delta)' if is_bn else 'Core & Delta Triradius'}</strong></td>
                    <td>{'কোর হলো রেখার কেন্দ্রীয় বাঁক এবং ডেল্টা হলো তিনটি ভিন্নমুখী রেখা প্রবাহের ত্রিভুজাকার সংযোগস্থল।' if is_bn else 'The core is the central ridge turnaround; the delta is the triangular junction where three ridge systems meet.'}</td>
                    <td>{'মানব পর্যালোচক কর্তৃক যাচাইকৃত (Arch: ০, Loop: ১, Whorl: ≥২)' if is_bn else 'Verified by human reviewer (Arch: 0, Loop: 1, Whorl: 2+)'}</td>
                </tr>
                <tr>
                    <td><strong>{'অপটিক্যাল স্পষ্টতা ও কনট্রাস্ট (Sharpness & Contrast)' if is_bn else 'Optical Sharpness (S) & Contrast (C)'}</strong></td>
                    <td>{'ল্যাপ্লাসিয়ান ভ্যারিয়েন্স (Sharpness) ও পিক্সেল কনট্রাস্ট ছাপের রেখার দৃশ্যমান স্পষ্টতা পরিমাপ করে।' if is_bn else 'Laplacian variance (S) and grayscale spread (C) quantify image clarity prior to human pattern review.'}</td>
                    <td>{'নিম্নমানের ছাপ স্বয়ংক্রিয়ভাবে "মান বাতিল" হিসেবে চিহ্নিত হয়' if is_bn else 'Blurred or smudged prints are flagged as Rejected Quality'}</td>
                </tr>
                <tr>
                    <td><strong>{'রিজ কাউন্ট ও ATD কোণ (TRC & ATD Angle)' if is_bn else 'Ridge Count (TRC) & ATD Angle'}</strong></td>
                    <td>{'কোর থেকে ডেল্টা পর্যন্ত রেখার সংখ্যা (TRC) এবং হাতের তালুর ট্রাইরেডিয়াস কোণ (ATD)।' if is_bn else 'Ridge count between core and delta (TRC) and palmar triradius angle (ATD).'}</td>
                    <td>{'কেবল সরাসরি পরিমাপকৃত ও যাচাইকৃত হলেই প্রদর্শিত হয় (অনুমান নিষিদ্ধ)' if is_bn else 'Shown only when physically measured & verified; never estimated'}</td>
                </tr>
            </tbody>
        </table>
    </div>
    {make_footer(4)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 5: TEN-FINGER IMAGE GALLERY WITH 5-STATE REVIEW VERIFICATION     -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-05">
    <div class="v3-main">
        {make_header(c['p5_tag'])}
        <div class="sec-tag">{c['p5_tag']}</div>
        <h1 class="page-h1">{c['p5_title']}</h1>
        <p class="page-lead">{c['p5_lead']}</p>

        {_svg_hand_orientation_strip(is_bn)}

        <div style="display:flex; justify-content:space-between; align-items:center; background:#f8fafc; border:1.2px solid #cbd5e1; border-radius:6px; padding:2mm 3.5mm; margin:2mm 0; font-size:8.6pt;">
            <div><strong>{'৫-স্থিতি পর্যালোচনা ট্যালি:' if is_bn else '5-State Review Tally:'}</strong></div>
            <div><span class="f-badge f-badge-green">{'শ্রেণিবদ্ধ:' if is_bn else 'Classified:'} {fmt_num(fp_summary['classified_count'])}</span></div>
            <div><span class="f-badge f-badge-amber">{'অপেক্ষমান:' if is_bn else 'Awaiting Review:'} {fmt_num(fp_summary['awaiting_review_count'])}</span></div>
            <div><span class="f-badge f-badge-slate">{'অস্পষ্ট নিশ্চিত:' if is_bn else 'Unclassifiable:'} {fmt_num(fp_summary['confirmed_unclassifiable_count'])}</span></div>
            <div><span class="f-badge f-badge-red">{'মান বাতিল:' if is_bn else 'Rejected Quality:'} {fmt_num(fp_summary['rejected_quality_count'])}</span></div>
            <div><span class="f-badge f-badge-muted">{'সংগৃহীত নয়:' if is_bn else 'Not Captured:'} {fmt_num(fp_summary['not_captured_count'])}</span></div>
        </div>

        <h2 class="sub-h2" style="margin-top:0.6mm;">{'ডান হাত (ডিজিট ১ থেকে ৫ — R1–R5)' if is_bn else 'Right Hand Impressions (Digits R1 to R5)'}</h2>
        {render_finger_row(FINGER_ORDER[:5])}

        <h2 class="sub-h2" style="margin-top:0.6mm;">{'বাম হাত (ডিজিট ৬ থেকে ১০ — L1–L5)' if is_bn else 'Left Hand Impressions (Digits L1 to L5)'}</h2>
        {render_finger_row(FINGER_ORDER[5:])}

        <div class="provenance-strip" style="margin-top:0.6mm;">
            <strong>{'পর্যালোচনা ও নৈতিকতা প্রোটোকল:' if is_bn else 'Biometric Review & Non-Inference Protocol:'}</strong>
            {'স্বয়ংক্রিয়ভাবে কর্তিত ছাপগুলো মানব পর্যালোচনার আগে "পর্যালোচনা অপেক্ষমান" থাকে। আঙুলের ছাপ থেকে কোনো শিক্ষাগত বা মনস্তাত্ত্বিক স্কোর গণনা করা হয় না।'
             if is_bn else
             'Optically extracted impressions remain in AWAITING REVIEW until verified by a trained reviewer. No educational or psychological scores are derived from this gallery.'}
        </div>
    </div>
    {make_footer(5)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 6: SELF-REPORTED QUESTIONNAIRE INSIGHTS & ACTIVITY RADAR         -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-06">
    <div class="v3-main">
        {make_header(c['p6_tag'])}
        <div class="sec-tag">{c['p6_tag']}</div>
        <h1 class="page-h1">{c['p6_title']}</h1>
        <p class="page-lead">{c['p6_lead']}</p>

        <div class="provenance-strip">
            <strong>{'তথ্যের উৎস ও রূপান্তর সূত্র:' if is_bn else 'Provenance & Normalization Formula:'}</strong>
            {q_instrument_label} &bull; {'উত্তরদাতা:' if is_bn else 'Respondent:'} <strong>{q_respondent_label}</strong>
            &bull; {'স্থিতি:' if is_bn else 'Status:'} {status_pill_html(q_completion_status)}
            &bull; {'সূত্র:' if is_bn else 'Formula:'} {'০–৫ রেটিং → (r / ৫.০)×১০০%' if is_bn else '0–5 Rating → (r / 5.0)×100%'} (v{fmt_num(q_eval['scoring_version'])})
        </div>

        <h2 class="sub-h2" style="margin-top:0.6mm;">{'১. চার পাখি আচরণগত প্রতিফলন (স্ব-প্রতিবেদিত কাজের ধারা)' if is_bn else '1. Four-Bird Behavioral Reflection Matrix (Relative Share of Reported Ratings)'}</h2>
        <div class="v3-bird-grid">
            {bird_cards_html}
        </div>

        <h2 class="sub-h2" style="margin-top:0.6mm;">{'২. স্ব-প্রতিবেদিত শিখন স্বাচ্ছন্দ্য (৭টি অধ্যয়ন মাত্রা)' if is_bn else '2. Self-Reported Learning Comfort Preferences (7 Study Dimensions)'}</h2>
        <div class="v3-bar-box">
            {pref_bars_html}
        </div>

        <h2 class="sub-h2" style="margin-top:0.6mm;">{'৩. বহুমুখী কার্যক্রমের আগ্রহ প্রোফাইল ও রাডার চিত্র (৮টি ক্ষেত্র)' if is_bn else '3. Exploratory Activity Interest Profile & Radar (8 Domains — Non-IQ)'}</h2>
        <div style="display:flex; gap:3.5mm; align-items:stretch;">
            <div class="v3-bar-box" style="flex:1; margin-bottom:0;">
                {mi_bars_html}
            </div>
            <div style="width:230px; flex-shrink:0; display:flex; align-items:center; justify-content:center;">
                {_svg_mi_polar_radar(mi_domains, is_bn)}
            </div>
        </div>
    </div>
    {make_footer(6)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 7: EXPLORATORY CAREER FAMILIES, PROJECTS & ALIGNMENT RULES       -->
<!-- ===================================================================== -->
<div class="v3-page" id="v3-page-07">
    <div class="v3-main">
        {make_header(c['p7_tag'])}
        <div class="sec-tag">{c['p7_tag']}</div>
        <h1 class="page-h1">{c['p7_title']}</h1>
        <p class="page-lead">{c['p7_lead']}</p>

        <h2 class="sub-h2" style="margin-top:0.5mm;">{'১. চার-ধাপের শিক্ষামূলক ও ক্যারিয়ার অন্বেষণ পথরেখা' if is_bn else '1. Four-Stage Educational & Career Exploration Stepping Stones'}</h2>
        {_svg_career_roadmap_diagram(is_bn)}

        <h2 class="sub-h2" style="margin-top:1.5mm;">{'২. বহুমুখী ক্যারিয়ার পরিবার, বিদ্যালয় বিষয় ও ব্যবহারিক প্রজেক্ট' if is_bn else '2. Multidisciplinary Career Families, School Subjects & Practical Projects'}</h2>
        {career_cards_html}

        <div class="provenance-strip" style="margin-top:1.5mm; margin-bottom:0;">
            <strong>{'ক্যারিয়ার সামঞ্জস্য নির্ধারণের নিয়ম (Rule-Based Alignment):' if is_bn else 'Rule-Based Career Alignment Methodology:'}</strong>
            {'শিক্ষার্থীর প্রিয় বিষয় ও পেশাগত আগ্রহের সাথে ক্যারিয়ার পরিবারের কীওয়ার্ডের মিল অনুযায়ী "উচ্চ আগ্রহ সামঞ্জস্য" (≥২টি মিল), "অন্বেষণের উপযোগী" (১টি মিল) অথবা "প্রাথমিক অন্বেষণ" নির্ধারিত হয়। আঙুলের ছাপ এখানে সম্পূর্ণ অপ্রাসঙ্গিক।'
             if is_bn else
             'Career family labels reflect transparent keyword intersection between reported favorite subjects/career curiosity and domain keywords (2+ matches = High Alignment; 1 match = Worth Exploring; 0 = Exploratory Horizon; unsubmitted = Unassessed). Never derived from fingerprints.'}
        </div>
    </div>
    {make_footer(7)}
</div>

<!-- ===================================================================== -->
<!-- PAGE 8+: PERSONAL DEVELOPMENT MILESTONES & ACTION GUIDE               -->
<!-- ===================================================================== -->
{milestone_pages_html}

</body>
</html>
"""

    cog_assessed = bool(extra_data.get("cognitive_scores"))
    cog_status_block = (
        {"status": "ASSESSED", "data_source": "Standardized Clinical Cognitive Instrument"}
        if cog_assessed
        else {"status": "NOT_ASSESSED", "reason": "No clinical instrument administered", "data_source": "Clinical Instrument Required (Not Administered)"}
    )

    pending_sections = []
    if fp_summary["overall_status"] != "REVIEWED_CLASSIFIED":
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

    summary_data = {
        "assessment_reference": assessment.reference,
        "student_name": assessment.student_name,
        "report_version": report_version,
        "assessment_revision": report_version,
        "report_schema_version": V3_PROTOTYPE_SCHEMA_VERSION,
        "template_version": V3_PROTOTYPE_TEMPLATE_VERSION,
        "page_count": total_pages,
        "is_synthetic_fixture": is_synthetic_fixture,
        "scoring_version": q_eval["scoring_version"],
        "questionnaire_status": q_completion_status,
        "questionnaire_results": q_eval,
        "fingerprint_review_status": fp_summary,
        "verified_pattern_distribution": verified_dist,
        "pending_sections": pending_sections,
        "language": lang,
        "generated_at": timezone.now().isoformat(),
        "sections": {
            "biometric_gallery": {
                "status": "COMPLETED" if len(crops) > 0 else "NOT_CAPTURED",
                "crop_count": len(crops),
                "review_status": fp_summary["overall_status"],
            },
            "fingerprint_review": fp_summary,
            "valid_pattern_count": valid_pattern_count,
            "pattern_distribution": pattern_counts,
            "verified_pattern_distribution": verified_dist,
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


def generate_v3_prototype_pdf_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
) -> Tuple[bytes, Dict[str, Any]]:
    """
    Renders the V3.2 Refined Bilingual Visual Prototype HTML to PDF via Headless Chromium
    and post-processes dynamic PDF outline bookmarks and metadata with PyMuPDF.
    """
    lang = language if language in ("en", "bn") else "en"
    is_bn = lang == "bn"
    html_content, summary_data = generate_v3_prototype_html_report(
        assessment,
        report_version=report_version,
        extra_data=extra_data,
        language=lang,
        return_summary=True,
    )

    raw_pdf_bytes = render_html_to_pdf_with_chromium(html_content)

    doc = pymupdf.open(stream=raw_pdf_bytes, filetype="pdf")
    summary_data["page_count"] = doc.page_count

    base_toc = list(V3_PROTOTYPE_BOOKMARKS.get(lang, V3_PROTOTYPE_BOOKMARKS["en"]))
    # Add Section 7 (Page 8) and any continuation pages (9+) to the bookmark tree
    for p_idx in range(8, doc.page_count + 1):
        if p_idx == 8:
            b_title = (
                "অধ্যায় ৭: ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা ও নির্দেশিকা"
                if is_bn
                else "Section 7: Personal Development Milestones & Action Guide"
            )
        else:
            b_title = (
                f"অধ্যায় ৭ (ক্রমশ): উন্নয়ন লক্ষ্যমাত্রা — পৃষ্ঠা {to_bengali_digits(p_idx)}"
                if is_bn
                else f"Section 7 (Cont.): Development Milestones — Page {p_idx}"
            )
        base_toc.append((1, b_title, p_idx))

    valid_toc = [entry for entry in base_toc if entry[2] <= doc.page_count]
    doc.set_toc(valid_toc)

    title_str = (
        f"TeacherMitra V3 Assessment Report Prototype - {assessment.student_name} ({assessment.reference})"
        if lang == "en"
        else f"টিচারমিত্র V3 মূল্যায়ন প্রতিবেদন প্রোটোটাইপ - {assessment.student_name} ({assessment.reference})"
    )
    doc.set_metadata({
        "title": title_str,
        "author": BRAND_NAME,
        "subject": f"TeacherMitra {V3_PROTOTYPE_SCHEMA_VERSION} Design Foundation & Visual Prototype",
        "creator": "TeacherMitra V3 Chromium + PyMuPDF Engine",
    })

    final_pdf_bytes = doc.tobytes()
    doc.close()
    return final_pdf_bytes, summary_data
