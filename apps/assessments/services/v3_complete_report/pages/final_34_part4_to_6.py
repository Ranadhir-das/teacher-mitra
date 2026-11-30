"""
TeacherMitra Final 34-Page Illustrated Student Report — Parts IV, V & VI (Pages 16–34)
======================================================================================
Implements Canonical Pages 16–34 with original bilingual (EN/BN) cartoon SVG illustrations,
full-width high-legibility 8-domain radar, strict SWOT source provenance (zero fabricated
assessments or unrecorded counsellor claims), Reported Interest Overlap career framing,
age-adaptive study/sleep guidance, adaptive continuations, and strict internal-note exclusion:

  PART IV — EIGHT EDUCATIONAL ACTIVITY-INTEREST DOMAINS (Pages 16–21)
   16. Eight-domain radar overview (FULL-WIDTH >= 10pt radar + 2-column score grid)
   17. Linguistic and logical-mathematical domains
   18. Visual-spatial and bodily-kinesthetic domains
   19. Musical and interpersonal domains
   20. Intrapersonal and naturalistic domains
   21. Extracurricular exploration and student hobbies

  PART V — ACADEMIC & CAREER EXPLORATION (Pages 22–27)
   22. Favorite and challenging subjects (classroom_subjects.svg)
   23. Subject-to-skill pathways (academic_pathways.svg)
   24. Academic stream exploration
   25. Career families overview — Reported Interest Overlap (career_families.svg)
   26. Career exploration activities and project suggestions
   27. Skill-building roadmap for future exploration

  PART VI — PERSONAL DEVELOPMENT (Pages 28–34)
   28. Student strengths and growth opportunities (strengths_growth.svg)
   29. Evidence-linked SWOT reflection + separate Generic Educational Examples panel
   30. 30-day and 90-day action plan (action_plan_steps.svg + adaptive continuation)
   31. 180-day development roadmap
   32. Parent / guardian guidance (family_guidance.svg + age-adaptive sleep range)
   33. Teacher / counsellor guidance (teacher_guidance.svg; ZERO counsellor_notes!)
   34. Glossary, scientific limitations, consent, authenticity, and sign-off
"""

import html as html_lib
from typing import Any, Dict, List

from apps.assessments.services.questionnaire_scoring import CAREER_FAMILIES
from apps.assessments.services.report_translations import format_localized_date
from apps.assessments.services.v3_complete_report.asset_loader import (
    render_static_icon,
    render_static_illustration,
)
from apps.assessments.services.v3_complete_report.context_builder import format_user_text
from apps.assessments.services.v3_complete_report.copy_bn import ACTIVITY_DOMAINS_BN
from apps.assessments.services.v3_complete_report.copy_en import ACTIVITY_DOMAINS_EN
from apps.assessments.services.v3_complete_report.illustrations import (
    _svg_mi_polar_radar,
)
from apps.assessments.services.v3_complete_report.pages.final_34_part1_to_3 import (
    get_age_appropriate_guidance,
)
from apps.assessments.services.v3_complete_report.pages.part4_activity_domains import (
    ORDERED_DOMAIN_KEYS,
)
from apps.assessments.services.v3_complete_report.pages.part5_academic_careers import (
    CAREER_FAMILY_META_EXT,
)
from apps.assessments.services.v3_complete_report.pages.part6_action_plan import (
    _chunk_text_blocks,
)


SWOT_SOURCE_BN_MAP = {
    "Student Questionnaire — Category A (favorite_subjects)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ ক (প্রিয় বিষয়)",
    "Student Questionnaire — Category A (hobbies)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ ক (শখ)",
    "Student Questionnaire — Category A (difficult_subjects)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ ক (চ্যালেঞ্জিং বিষয়)",
    "Student Questionnaire — Category A (extracurricular_activities)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ ক (সহপাঠ্যক্রমিক)",
    "Student Questionnaire — Category A (voluntary_topics)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ ক (স্বতঃস্ফূর্ত কৌতূহল)",
    "Student Questionnaire — Category B (time_management_difficulties)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ খ (সময় ব্যবস্থাপনা)",
    "Student Questionnaire — Category B (revision_frequency)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ খ (পুনরাবৃত্তি)",
    "Student Questionnaire — Category B (concentration_environment)": "শিক্ষার্থীর প্রশ্নপত্র — বিভাগ খ (অধ্যয়ন পরিবেশ)",
    "Guardian Observation — Category F (observed_strengths)": "অভিভাবকের পর্যবেক্ষণ — বিভাগ চ (শক্তির ক্ষেত্র)",
    "Guardian Observation — Category F (areas_needing_support)": "অভিভাবকের পর্যবেক্ষণ — বিভাগ চ (সহায়তা ক্ষেত্র)",
    "Guardian Observation — Category F (preferred_support_methods)": "অভিভাবকের পর্যবেক্ষণ — বিভাগ চ (সহায়তা পদ্ধতি)",
    "Guardian Observation — Category F (environmental_challenges)": "অভিভাবকের পর্যবেক্ষণ — বিভাগ চ (পরিবেশগত ঝুঁকি)",
    "Approved Counsellor Observation (Recorded Session Note)": "অনুমোদিত কাউন্সেলর পর্যবেক্ষণ (নথিবদ্ধ নোট)",
    "Approved Counsellor Recommendation — Category G": "অনুমোদিত কাউন্সেলর সুপারিশ — বিভাগ ছ",
    "Approved Counsellor Observation — Category G (academic_risks)": "অনুমোদিত কাউন্সেলর পর্যবেক্ষণ — বিভাগ ছ (ঝুঁকি)",
    "Pending Intake": "অপেক্ষমান ইনটেক",
    "No Risk Recorded (Intake)": "কোনো ঝুঁকি নথিভুক্ত নয়",
}


def build_final34_parts_4_to_6(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Builds ordered PageDescriptors for Pages 16–34 (+ adaptive continuations if needed)."""
    is_bn = ctx["is_bn"]
    lang = ctx["lang"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]
    brand = ctx["brand"]
    assessment = ctx["assessment"]
    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    is_draft = q_status == "DRAFT"
    mi_data = ctx["mi_data"]
    mi_status = "DRAFT" if is_draft else mi_data.get("status", "UNASSESSED")
    mi_domains_scored = mi_data.get("domains", {}) if (not is_draft and isinstance(mi_data.get("domains"), dict)) else {}
    domain_catalog = ACTIVITY_DOMAINS_BN if is_bn else ACTIVITY_DOMAINS_EN
    age_guide = get_age_appropriate_guidance(getattr(assessment, "age", None), is_bn=is_bn)
    swot_data = ctx["swot_data"]
    career_matches = ctx["career_matches"] or []
    all_goals = ctx["all_goals"]
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    pi_raw = (getattr(latest_q, "personal_interests", None) or {}) if (latest_q and not is_draft) else {}
    ce_raw = (getattr(latest_q, "career_exploration", None) or {}) if (latest_q and not is_draft) else {}
    po_raw = (getattr(latest_q, "parent_observations", None) or {}) if (latest_q and not is_draft) else {}
    co_raw = (getattr(latest_q, "counsellor_observations", None) or {}) if (latest_q and not is_draft) else {}

    descriptors: List[Dict[str, Any]] = []

    def _desc(sec_id, canon, part_no, sec_no_en, sec_no_bn, toc_en, toc_bn, bm_en, bm_bn, fn, is_cont=False):
        descriptors.append({
            "section_id": sec_id,
            "canonical_page": str(canon),
            "part_number": part_no,
            "section_number": sec_no_bn if is_bn else sec_no_en,
            "toc_title": toc_bn if is_bn else toc_en,
            "bookmark_title": bm_bn if is_bn else bm_en,
            "is_continuation": is_cont,
            "render_fn": fn,
        })

    def _fmt_field(raw_val: Any, key_name: str, empty_en="Not recorded yet (Pending intake)", empty_bn="নথিভুক্ত করা হয়নি (অপেক্ষমান)") -> str:
        if is_draft:
            return f"<em style='color:#64748b;'>{'খসড়া (DRAFT) — চূড়ান্ত জমা অপেক্ষমান' if is_bn else 'DRAFT — suppressed pending final submission'}</em>"
        if isinstance(raw_val, list):
            s = ", ".join(str(x).strip() for x in raw_val if str(x).strip())
        else:
            s = str(raw_val or "").strip()
        if not s:
            return f"<em style='color:#64748b;'>{empty_bn if is_bn else empty_en}</em>"
        return format_user_text(
            s, is_bn=is_bn, approved_map=approved_translations, lookup_keys=(key_name, s), field_name=key_name
        )

    def _domain_score_badge(d_key: str) -> str:
        if is_draft:
            return f'<span class="pill pill-slate">{"খসড়া (DRAFT)" if is_bn else "DRAFT"}</span>'
        scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
        sc = scored.get("score")
        if sc is None:
            return f'<span class="pill pill-muted">{"অপেক্ষমান (Unreported)" if is_bn else "Pending / Unreported"}</span>'
        sc_f = float(sc)
        sc_str = fmt_num(f"{sc_f:.1f}%")
        if sc_f >= 75.0:
            return f'<span class="pill pill-green">{sc_str} &bull; {"উচ্চ আগ্রহ" if is_bn else "High Interest"}</span>'
        if sc_f >= 50.0:
            return f'<span class="pill pill-blue">{sc_str} &bull; {"মাঝারি আগ্রহ" if is_bn else "Moderate Interest"}</span>'
        return f'<span class="pill pill-amber">{sc_str} &bull; {"বিকাশমান আগ্রহ" if is_bn else "Emerging Interest"}</span>'

    def _build_domain_card(d_key: str) -> str:
        meta = domain_catalog[d_key]
        color = meta["color"]
        tint = meta["tint"]
        scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
        sc = None if is_draft else scored.get("score")
        if sc is None:
            interp = (
                "বর্তমানে এই ক্ষেত্রের কোনো উত্তর জমা হয়নি। নিচের শিক্ষামূলক কার্যক্রমগুলো পড়ে শিক্ষার্থী নিজের আগ্রহ যাচাই করতে পারে।"
                if is_bn
                else "No responses recorded for this domain yet. Use the exploratory activities below as an educational guide."
            )
        elif float(sc) == 0.0:
            interp = f"{'নথিবদ্ধ শূন্য হার' if is_bn else 'Recorded rating'} ({fmt_num('0.0%')}): {meta['zero_interp']}"
        elif float(sc) >= 75.0:
            interp = f"{'নথিবদ্ধ উচ্চ আগ্রহ' if is_bn else 'High self-reported enjoyment'} ({fmt_num(f'{float(sc):.1f}%')}): {meta['high_interp']}"
        elif float(sc) >= 50.0:
            interp = f"{'মাঝারি নথিবদ্ধ আগ্রহ' if is_bn else 'Moderate self-reported enjoyment'} ({fmt_num(f'{float(sc):.1f}%')}): {meta['mod_interp']}"
        else:
            interp = f"{'বর্তমান নথিবদ্ধ আগ্রহ' if is_bn else 'Emerging self-reported interest'} ({fmt_num(f'{float(sc):.1f}%')}): {meta['low_interp']}"

        subj_list = [s.strip().rstrip(".") for s in str(meta["relevant_subjects"]).split(",") if s.strip()]
        chips = "".join(f'<span class="p3b-subj-chip">{s}</span>' for s in subj_list[:6])
        return f"""
        <div class="p3b-domain-module" style="border-color:{color}55; margin-bottom:2.8mm;">
            <div class="p3b-domain-hdr" style="background:{tint}; border-bottom-color:{color}33; padding:2.2mm 3.4mm;">
                <div>
                    <div class="p3b-domain-title" style="color:{color}; font-size:11pt;">{meta['title']}</div>
                    <div class="p3b-domain-sub" style="font-size:8.5pt;">{meta['short_focus']}</div>
                </div>
                {_domain_score_badge(d_key)}
            </div>
            <div class="p3b-domain-body" style="padding:2.3mm 3.4mm;">
                <p class="p3b-domain-desc" style="font-size:9.1pt;">{meta['description']}</p>
                <div class="p3b-domain-interp" style="border-left-color:{color}; font-size:8.8pt;">{interp}</div>
                <div class="p3b-domain-lines">
                    <div class="p3b-domain-line-row" style="font-size:8.8pt;"><span class="p3b-domain-line-lbl">{'আনন্দদায়ক কার্যক্রম:' if is_bn else 'Enjoyable Activities:'}</span> {meta['enjoyable_activities']}</div>
                    <div class="p3b-domain-line-row" style="font-size:8.8pt;"><span class="p3b-domain-line-lbl">{'নমুনা প্রজেক্ট:' if is_bn else 'Sample Projects:'}</span> {meta['example_projects']}</div>
                    <div class="p3b-domain-line-row" style="font-size:8.8pt;"><span class="p3b-domain-line-lbl">{'সংযুক্ত বিষয়:' if is_bn else 'Connected Subjects:'}</span> {chips}</div>
                </div>
                <div class="p3b-domain-tip-bar" style="font-size:8.7pt;"><strong>{'দক্ষতা বিকাশ টিপ (সাধারণ নির্দেশিকা):' if is_bn else 'Skill-Building Tip (Educational Guide):'}</strong> {meta['skill_development']}</div>
            </div>
        </div>
        """

    # =========================================================================
    # PART IV — EIGHT EDUCATIONAL ACTIVITY-INTEREST DOMAINS (Pages 16–21)
    # =========================================================================
    def render_p16(page_num: int, total_pages: int) -> str:
        """
        PAGE 16 REDESIGN: Full-width (~164mm) 8-axis radar so all concentric ring
        labels (25%, 50%, 75%, 100%) and all 8 axis labels render at >= 10.4–11.2 pt
        in A4 PDF output, paired below with a clean 2-column 8-domain score breakdown!
        """
        radar_svg = _svg_mi_polar_radar(mi_domains_scored, is_bn=is_bn)

        def _make_bar_table(keys_slice: List[str]) -> str:
            rows = ""
            for d_key in keys_slice:
                meta = domain_catalog[d_key]
                scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
                sc = None if is_draft else scored.get("score")
                if sc is None:
                    val_col = f"<span class='pill pill-muted'>{'খসড়া' if is_draft else ('অপেক্ষমান' if is_bn else 'Pending')}</span>"
                else:
                    sc_f = float(sc)
                    w_pct = max(2.0, min(100.0, sc_f))
                    val_col = (
                        f"<div style='display:flex; align-items:center; gap:1.8mm;'>"
                        f"<div style='flex:1; height:3.8mm; background:#e2e8f0; border-radius:999px; overflow:hidden;'>"
                        f"<div style='width:{w_pct:.1f}%; height:100%; background:{meta['color']}; border-radius:999px;'></div></div>"
                        f"<strong style='min-width:12mm; text-align:right; font-size:8.6pt;'>{fmt_num(f'{sc_f:.1f}%')}</strong></div>"
                    )
                rows += f"<tr><td style='width:50%; font-size:8.6pt;'><strong>{meta['name']}</strong></td><td style='width:50%;'>{val_col}</td></tr>"
            return (
                f"<table class='v3-table v3-table-compact' style='margin-bottom:0;'>"
                f"<thead><tr><th>{'আগ্রহ ক্ষেত্র' if is_bn else 'Activity Domain'}</th><th>{'নথিবদ্ধ স্কোর' if is_bn else 'Reported Score'}</th></tr></thead>"
                f"<tbody>{rows}</tbody></table>"
            )

        left_tbl = _make_bar_table(ORDERED_DOMAIN_KEYS[:4])
        right_tbl = _make_bar_table(ORDERED_DOMAIN_KEYS[4:])

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-16R" data-canonical-page="16">
            <div class="v3-main">
                {make_header('৮টি কার্যক্রমের আগ্রহ রাডার' if is_bn else 'EIGHT-DOMAIN ACTIVITY INTEREST RADAR')}
                <div class="sec-tag">{'পর্ব ৪ • ৮টি শিক্ষামূলক কার্যক্রমের আগ্রহ রাডার ও তুলনামূলক চিত্র' if is_bn else 'PART IV • EIGHT-DOMAIN ACTIVITY-INTEREST RADAR OVERVIEW'}</div>
                <h1 class="page-h1">{'আটটি শিক্ষামূলক কার্যক্রমের আগ্রহ রাডার ও তুলনামূলক মানচিত্র' if is_bn else 'Eight Educational Activity-Interest Domains: Radar Overview'}</h1>
                <p class="page-lead" style="margin-bottom:2mm;">{'গার্ডনারের বহুমুখী আগ্রহ কাঠামোর আলোকে শিক্ষার্থীর স্ব-প্রতিবেদিত আটটি কার্যক্রমের আগ্রহের সার্বিক মানচিত্র (এটি কোনো ক্লিনিক্যাল আইকিউ বা বুদ্ধিমত্তা স্কোর নয়)।' if is_bn else 'An exploratory 8-axis radar mapping self-reported student enjoyment across eight activity domains (strictly self-reported interest — not an IQ or cognitive ability score).'}</p>

                <div class="provenance-strip" style="margin-bottom:2mm;">
                    <strong>{'ব্যক্তিগত ফলাফলের উৎস:' if is_bn else 'Personalized Result Source:'}</strong>
                    {'স্ব-প্রতিবেদিত প্রশ্নপত্র (Multiple Intelligences Activity Survey)' if is_bn else 'Student Self-Report Questionnaire (Activity-Interest Survey)'}
                    &bull; {status_pill_html(mi_status)}
                </div>

                <div class="v34-radar-full">{radar_svg}</div>

                <div class="v34-score-2col" style="margin-bottom:2.4mm;">
                    <div>{left_tbl}</div>
                    <div>{right_tbl}</div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'রাডার মানচিত্র পড়ার সঠিক নিয়ম' if is_bn else 'How to Read Your 8-Domain Radar'}</div>
                    <div style="font-size:8.9pt;">{'বাইরের দিকের উচ্চ শতাংশ বর্তমান সময়ের প্রবল আনন্দ ও আগ্রহ নির্দেশ করে; আর কম শতাংশ দেখায় কোন নতুন কার্যক্রমগুলো এখনো অন্বেষণের অপেক্ষায় রয়েছে। পরবর্তী ৪ পৃষ্ঠায় প্রতিটি ক্ষেত্রের বিস্তারিত প্রোফাইল দেওয়া হয়েছে।' if is_bn else 'Higher outer spokes indicate activities the student currently enjoys most; lower spokes highlight fresh domains open for playful exploration. The next four pages detail each pair of domains.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-16R", 16, 4, "16", "১৬",
          "Eight-Domain Radar Overview", "আটটি আগ্রহ ক্ষেত্রের রাডার মানচিত্র",
          "16. Eight-Domain Radar Overview", "১৬. ৮টি ক্ষেত্রের রাডার মানচিত্র", render_p16)

    domain_pages = [
        ("SEC-17D", 17, "17", "১৭", "linguistic", "logical_mathematical", "domain_linguistic_logical.svg", "book.svg",
         "Linguistic & Logical-Mathematical Domains", "ভাষাগত ও যুক্তি-গাণিতিক আগ্রহ ক্ষেত্র"),
        ("SEC-18D", 18, "18", "১৮", "visual_spatial", "bodily_kinesthetic", "domain_visual_kinesthetic.svg", "palette.svg",
         "Visual-Spatial & Bodily-Kinesthetic Domains", "দৃশ্য-স্থানিক ও শারীরিক-সঞ্চালন আগ্রহ ক্ষেত্র"),
        ("SEC-19D", 19, "19", "১৯", "musical", "interpersonal", "domain_musical_interpersonal.svg", "music.svg",
         "Musical & Interpersonal Domains", "সংগীত-ছন্দ ও আন্তঃব্যক্তিক আগ্রহ ক্ষেত্র"),
        ("SEC-20D", 20, "20", "২০", "intrapersonal", "naturalistic", "domain_intrapersonal_naturalistic.svg", "leaf.svg",
         "Intrapersonal & Naturalistic Domains", "আত্ম-অন্তর্মুখী ও প্রকৃতি-অনুরাগী আগ্রহ ক্ষেত্র"),
    ]
    for sec_id, canon_p, s_en, s_bn, k1, k2, illus_fn, ico_fn, t_en, t_bn in domain_pages:
        def _make_domain_renderer(s_id=sec_id, cp=canon_p, dk1=k1, dk2=k2, il=illus_fn, ic=ico_fn, te=t_en, tb=t_bn):
            def _render(page_num: int, total_pages: int) -> str:
                banner = render_static_illustration(
                    il, alt=te, style="width:100%; max-height:33mm;", is_bn=is_bn
                )
                return f"""
                <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="{s_id}" data-canonical-page="{cp}">
                    <div class="v3-main">
                        {make_header(tb if is_bn else te.upper())}
                        <div class="sec-tag">{render_static_icon(ic, size_mm=4.2)} {'পর্ব ৪ • আগ্রহ প্রোফাইল' if is_bn else 'PART IV • ACTIVITY-INTEREST PROFILES'}</div>
                        <h1 class="page-h1">{tb if is_bn else te}</h1>
                        {banner}
                        <div style="margin-top:2.4mm;">
                            {_build_domain_card(dk1)}
                            {_build_domain_card(dk2)}
                        </div>
                    </div>
                    {make_footer(page_num, total_pages)}
                </div>
                """
            return _render

        _desc(sec_id, canon_p, 4, s_en, s_bn, t_en, t_bn,
              f"{canon_p}. {t_en}", f"{fmt_num(canon_p)}. {t_bn}", _make_domain_renderer())

    def render_p21(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "extracurricular_clubs.svg",
            alt="Extracurricular School Clubs",
            style="width:100%; max-height:39mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-21E" data-canonical-page="21">
            <div class="v3-main">
                {make_header('সহপাঠ্যক্রমিক কার্যক্রম ও শখ' if is_bn else 'EXTRACURRICULAR EXPLORATION & HOBBIES')}
                <div class="sec-tag">{render_static_icon('palette.svg', size_mm=4.2)} {'পর্ব ৪ • সহপাঠ্যক্রমিক অন্বেষণ ও শিক্ষার্থীর শখ' if is_bn else 'PART IV • EXTRACURRICULAR EXPLORATION & STUDENT HOBBIES'}</div>
                <h1 class="page-h1">{'সহপাঠ্যক্রমিক কার্যক্রম, ক্লাব অন্বেষণ ও শিক্ষার্থীর শখ' if is_bn else 'Extracurricular Exploration, Clubs & Student Hobbies'}</h1>
                <p class="page-lead">{'পাঠ্যবইয়ের বাইরের শখ, ক্লাব ও সৃজনশীল চর্চা শিক্ষার্থীর আত্মবিশ্বাস, দলগত দক্ষতা ও আনন্দময় শেখা গড়ে তোলে।' if is_bn else 'Connects the student’s recorded hobbies and voluntary interests with school clubs and balanced weekly enrichment.'}</p>

                {illus}

                <h2 class="sub-h2">{'১. শিক্ষার্থীর নথিবদ্ধ শখ ও সহপাঠ্যক্রমিক আগ্রহ (Personalized — Category A)' if is_bn else '1. Student-Reported Hobbies & Activities (Personalized — Category A)'}</h2>
                <div class="p3b-recorded-box">
                    <div class="p3b-recorded-grid">
                        <div class="p3b-recorded-item"><div class="p3b-recorded-item-hdr">{'শখ (Hobbies)' if is_bn else 'Recorded Hobbies'}</div><div>{_fmt_field(pi_raw.get('hobbies'), 'hobbies')}</div></div>
                        <div class="p3b-recorded-item"><div class="p3b-recorded-item-hdr">{'প্রিয় কার্যক্রম (Favorite Activities)' if is_bn else 'Favorite Activities'}</div><div>{_fmt_field(pi_raw.get('favorite_activities'), 'favorite_activities')}</div></div>
                        <div class="p3b-recorded-item"><div class="p3b-recorded-item-hdr">{'সহপাঠ্যক্রমিক ক্লাব' if is_bn else 'Extracurricular Clubs'}</div><div>{_fmt_field(pi_raw.get('extracurricular_activities'), 'extracurricular_activities')}</div></div>
                        <div class="p3b-recorded-item"><div class="p3b-recorded-item-hdr">{'নিজ আগ্রহে শেখার বিষয়' if is_bn else 'Voluntary Curiosity Topics'}</div><div>{_fmt_field(pi_raw.get('voluntary_topics'), 'voluntary_topics')}</div></div>
                    </div>
                </div>

                <h2 class="sub-h2">{'২. ভারসাম্যপূর্ণ সহপাঠ্যক্রমিক অন্বেষণ পরামর্শ' if is_bn else '2. Balanced Enrichment Suggestions'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Educational Guide'}</span></h2>
                <div class="exec-grid-2x2" style="gap:2.4mm; margin-bottom:2.2mm;">
                    <div class="v34-mini-card"><strong>{'সৃজনশীল ও শিল্প চর্চা' if is_bn else 'Creative & Expressive Clubs'}</strong><div style="font-size:8.6pt; color:#334155; margin-top:0.5mm;">{'অঙ্কন, দেয়াল পত্রিকা, আবৃত্তি, সংগীত বা নাট্যদলে অংশগ্রহণ।' if is_bn else 'Art studio, school magazine, music ensemble, or drama club.'}</div></div>
                    <div class="v34-mini-card"><strong>{'বিজ্ঞান ও উদ্ভাবন ক্লাব' if is_bn else 'STEM & Maker Clubs'}</strong><div style="font-size:8.6pt; color:#334155; margin-top:0.5mm;">{'বিজ্ঞান মেলা মডেল, কোডিং/স্ক্র্যাচ, রোবটিক্স বা গণিত অলিম্পিয়াড।' if is_bn else 'Science fair prototyping, Scratch/Python coding, or math puzzles.'}</div></div>
                    <div class="v34-mini-card"><strong>{'খেলাধুলা ও সুস্থতা' if is_bn else 'Sports & Outdoor Movement'}</strong><div style="font-size:8.6pt; color:#334155; margin-top:0.5mm;">{'সপ্তাহে অন্তত ৪ দিন ৩০ মিনিট দলগত খেলা, সাঁতার বা যোগব্যায়াম।' if is_bn else 'At least 30 minutes of team sports, cycling, or yoga 4 days/week.'}</div></div>
                    <div class="v34-mini-card"><strong>{'প্রকৃতি ও সমাজসেবা' if is_bn else 'Eco & Community Clubs'}</strong><div style="font-size:8.6pt; color:#334155; margin-top:0.5mm;">{'বিদ্যালয় বাগান, বই বিনিময় ক্লাব বা পরিবেশ সংরক্ষণ উদ্যোগ।' if is_bn else 'School gardening, peer book-swap club, or eco-conservation projects.'}</div></div>
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'সাপ্তাহিক আনন্দময় শখের পরিকল্পনা (My Hobby Plan)' if is_bn else 'My Weekend Hobby & Club Plan (Student Box)'}</span>
                        <span class="pill pill-amber">{'ব্যক্তিগত নোট' if is_bn else 'Try This Term'}</span>
                    </div>
                    <div class="v34-write-line">{'এই সেমিস্টারে আমি যে ১টি নতুন ক্লাব বা শখ চেষ্টা করতে চাই:' if is_bn else 'One school club or weekend hobby I would love to try this term:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-21E", 21, 4, "21", "২১",
          "Extracurricular Exploration & Student Hobbies", "সহপাঠ্যক্রমিক অন্বেষণ ও শিক্ষার্থীর শখ",
          "21. Extracurricular Exploration & Hobbies", "২১. সহপাঠ্যক্রমিক অন্বেষণ ও শখ", render_p21)

    # =========================================================================
    # PART V — ACADEMIC & CAREER EXPLORATION (Pages 22–27)
    # =========================================================================
    def render_p22(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "classroom_subjects.svg",
            alt="Favorite and Challenging Subjects Balance",
            style="width:100%; max-height:33mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-22" data-canonical-page="22">
            <div class="v3-main">
                {make_header('প্রিয় ও চ্যালেঞ্জিং বিদ্যালয় বিষয়' if is_bn else 'FAVORITE & CHALLENGING SUBJECTS')}
                <div class="sec-tag">{render_static_icon('book.svg', size_mm=4.2)} {'পর্ব ৫ • প্রিয় ও চ্যালেঞ্জিং বিদ্যালয় বিষয় পর্যালোচনা' if is_bn else 'PART V • FAVORITE & CHALLENGING SCHOOL SUBJECTS'}</div>
                <h1 class="page-h1">{'প্রিয় ও চ্যালেঞ্জিং বিদ্যালয় বিষয় এবং আত্মবিশ্বাস গঠনের সেতু' if is_bn else 'Favorite & Challenging Subjects and Confidence Bridge Strategy'}</h1>
                <p class="page-lead">{'কোন বিষয়গুলো পড়তে ভালো লাগে এবং কোন বিষয়গুলোতে বাড়তি সহায়তা দরকার—তা স্পষ্টভাবে চিহ্নিত করলে পরীক্ষার ভীতি কমে ও আনন্দ বাড়ে।' if is_bn else 'Separating favorite subjects from challenging ones allows families and teachers to build targeted, stress-free mastery plans.'}</p>

                {illus}

                <h2 class="sub-h2">{'১. শিক্ষার্থীর নথিবদ্ধ বিদ্যালয় বিষয় (Personalized — Categories A & E)' if is_bn else '1. Recorded School Subject Affinity (Personalized — Categories A & E)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead><tr><th style="width:34%;">{'বিষয়ের ক্ষেত্র' if is_bn else 'Subject Field'}</th><th style="width:66%;">{'নথিবদ্ধ উত্তর' if is_bn else 'Recorded Response'}</th></tr></thead>
                    <tbody>
                        <tr><td><strong>{'প্রিয় বিদ্যালয় বিষয়' if is_bn else 'Favorite School Subjects'}</strong></td><td>{_fmt_field(pi_raw.get('favorite_subjects'), 'favorite_subjects')}</td></tr>
                        <tr><td><strong>{'চ্যালেঞ্জিং / কঠিন বিষয়' if is_bn else 'Challenging / Difficult Subjects'}</strong></td><td>{_fmt_field(pi_raw.get('difficult_subjects'), 'difficult_subjects')}</td></tr>
                        <tr><td><strong>{'ভবিষ্যৎ সংযুক্ত বিষয়' if is_bn else 'Connected Exploratory Subjects'}</strong></td><td>{_fmt_field(ce_raw.get('connected_subjects'), 'connected_subjects')}</td></tr>
                        <tr><td><strong>{'পছন্দের কাজের ধরন' if is_bn else 'Preferred Project Activities'}</strong></td><td>{_fmt_field(ce_raw.get('preferred_work_activities'), 'preferred_work_activities')}</td></tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. কঠিন বিষয়ে আত্মবিশ্বাস তৈরির ৩-ধাপ সেতু কৌশল' if is_bn else '2. Three-Step Bridge Strategy for Challenging Subjects'} <span class="pill pill-slate">{'সাধারণ নির্দেশিকা' if is_bn else 'Generic Guide'}</span></h2>
                <div class="v34-step-row" style="margin-bottom:2.4mm;">
                    <div class="v34-step-card">
                        <div class="v34-step-num">1</div>
                        <strong>{'ভিত্তিগত ঘাটতি চিহ্নিতকরণ' if is_bn else 'Find the Exact Micro-Gap'}</strong>
                        <p>{'পুরো বিষয়টিকে "কঠিন" না বলে ঠিক কোন পূর্ব-ধারণায় (যেমন ভগ্নাংশ বা ব্যাকরণ) আটকে যাচ্ছে তা লিখুন।' if is_bn else 'Pinpoint the specific prerequisite skill causing friction rather than labeling the whole subject hard.'}</p>
                    </div>
                    <div class="v34-step-card">
                        <div class="v34-step-num">2</div>
                        <strong>{'প্রিয় মাধ্যমের সাথে যুক্ত করা' if is_bn else 'Pair With a Strong Modality'}</strong>
                        <p>{'কঠিন অধ্যায়কে ছবি, গল্প, রঙিন ফ্লোচার্ট বা বাস্তব জীবনের উদাহরণের সাথে যুক্ত করে শিখুন।' if is_bn else 'Approach difficult topics through visual diagrams, spoken explanations, or hands-on models.'}</p>
                    </div>
                    <div class="v34-step-card">
                        <div class="v34-step-num">3</div>
                        <strong>{'দৈনিক ১৫ মিনিট অনুশীলন' if is_bn else '15-Minute Daily Drill'}</strong>
                        <p>{'একদিনে ২ ঘণ্টা চাপ না নিয়ে প্রতিদিন ১৫ মিনিট ২টি সমাধান উদাহরণ অনুশীলন করলে দ্রুত উন্নতি হয়।' if is_bn else 'Short 15-minute daily practice blocks build lasting fluency without pre-exam anxiety.'}</p>
                    </div>
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার চ্যালেঞ্জিং অধ্যায় জয়ের পরিকল্পনা (Student Action Box)' if is_bn else 'My Challenging-Topic Confidence Plan (Student Box)'}</span>
                        <span class="pill pill-blue">{'১৫ মি. অনুশীলন' if is_bn else '15-Min Plan'}</span>
                    </div>
                    <div class="v34-write-line">{'এই সপ্তাহে আমি যে নির্দিষ্ট অধ্যায়টি সহজভাবে বুঝতে চাই:' if is_bn else 'One specific chapter/skill I want to make easier this week:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-22", 22, 5, "22", "২২",
          "Favorite & Challenging Subjects", "প্রিয় ও চ্যালেঞ্জিং বিদ্যালয় বিষয়",
          "22. Favorite & Challenging Subjects", "২২. প্রিয় ও চ্যালেঞ্জিং বিষয়", render_p22)

    # =========================================================================
    # PAGE 23: SUBJECT-TO-SKILL PATHWAYS (LOCALIZED BN SVG + WORKBOOK BALANCE)
    # =========================================================================
    def render_p23(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "academic_pathways.svg",
            alt="Subject to Skill Pathways Bridge",
            style="width:100%; max-height:41mm;",
            is_bn=is_bn,
        )
        map_rows = (
            [
                ("গণিত ও পরিসংখ্যান", "যুক্তিগত বিশ্লেষণ, ডেটা পড়া, আর্থিক হিসাব ও অ্যালগরিদম", "প্রকৌশল, কম্পিউটিং, অর্থনীতি, ডেটা সায়েন্স"),
                ("পদার্থ, রসায়ন ও জীববিজ্ঞান", "পর্যবেক্ষণ, ল্যাব পরীক্ষা, কারণ-ফলাফল বিশ্লেষণ ও গবেষণা", "চিকিৎসা, জৈবপ্রযুক্তি, পরিবেশ ও স্থাপত্য"),
                ("ভাষা ও সাহিত্য (বাংলা/ইংরেজি)", "স্পষ্ট লেখা, গল্প বলা, উপস্থাপনা ও সমালোচনামূলক পাঠ", "সাংবাদিকতা, আইন, শিক্ষাদান, কনটেন্ট ডিজাইন"),
                ("ইতিহাস, ভূগোল ও সমাজবিজ্ঞান", "নাগরিক সচেতনতা, যুক্তি, নীতি বিশ্লেষণ ও বিশ্বদৃষ্টি", "জননীতি, মনোবিজ্ঞান, প্রশাসন, গবেষণা"),
                ("চারুকলা, সংগীত ও কম্পিউটার", "সৃজনশীল প্রোটোটাইপিং, ডিজিটাল নকশা ও ভিজ্যুয়াল চিন্তা", "ইউআই/ইউএক্স ডিজাইন, মিডিয়া, অ্যানিমেশন, স্থাপত্য"),
            ]
            if is_bn
            else [
                ("Mathematics & Statistics", "Logical reasoning, data literacy, budgeting & algorithmic thinking", "Engineering, Computing, Economics, Data Analytics"),
                ("Physics, Chemistry & Biology", "Scientific inquiry, lab precision, modeling & evidence testing", "Healthcare, Biotech, Environmental Science, Tech"),
                ("Languages & Literature", "Clear writing, persuasion, storytelling & critical reading", "Law, Journalism, Education, Editorial & Media"),
                ("History, Geography & Civics", "Context analysis, ethical debate, policy & cultural empathy", "Public Policy, Psychology, Social Research, Management"),
                ("Arts, Music & Computing", "Visual prototyping, digital fluency, design & aesthetics", "Product Design, Architecture, Creative Media, EdTech"),
            ]
        )
        rows_html = "".join(f"<tr><td><strong>{s}</strong></td><td>{k}</td><td style='color:#0369a1;'>{p}</td></tr>" for s, k, p in map_rows)
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-23P" data-canonical-page="23">
            <div class="v3-main">
                {make_header('বিষয় থেকে বাস্তব দক্ষতার সেতু' if is_bn else 'SUBJECT-TO-SKILL PATHWAYS')}
                <div class="sec-tag">{'পর্ব ৫ • বিদ্যালয় বিষয় থেকে বাস্তব জীবনের দক্ষতা পথরেখা' if is_bn else 'PART V • SUBJECT-TO-SKILL PATHWAYS'}</div>
                <h1 class="page-h1">{'বিদ্যালয়ের প্রতিটি বিষয় কীভাবে বাস্তব জীবনের দক্ষতা গড়ে তোলে' if is_bn else 'Subject-to-Skill Pathways: Connecting Classrooms to Real Skills'}</h1>
                <p class="page-lead">{'শিক্ষার্থীরা প্রায়ই জানতে চায় “এই অধ্যায় পড়ে বাস্তবে কী কাজে লাগবে?” নিচের সেতুটি স্কুলের বিষয়গুলোকে বাস্তব দক্ষতা ও ভবিষ্যৎ ক্ষেত্রের সাথে যুক্ত করেছে।' if is_bn else 'Shows students how everyday classroom subjects build transferable real-world skills across multiple modern fields.'}</p>

                {illus}

                <h2 class="sub-h2">{'বিষয় → হস্তান্তরযোগ্য দক্ষতা → অন্বেষণ ক্ষেত্র' if is_bn else 'School Subject → Transferable Skills → Exploratory Fields'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Educational Guide'}</span></h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:26%;">{'বিদ্যালয় বিষয়' if is_bn else 'Subject Group'}</th>
                            <th style="width:42%;">{'অর্জিত বাস্তব দক্ষতা' if is_bn else 'Real-World Skills Built'}</th>
                            <th style="width:32%;">{'ভবিষ্যৎ অন্বেষণ ক্ষেত্র' if is_bn else 'Connected Fields'}</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>

                <div class="v34-worksheet" style="margin-bottom:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'বাস্তব জীবনের সাথে আমার প্রিয় বিষয়ের সংযোগ (Curiosity Activity)' if is_bn else 'Connect My Favorite Subject to Real Life (Workbook Activity)'}</span>
                        <span class="pill pill-blue">{'অন্বেষণ বক্স' if is_bn else 'Student Box'}</span>
                    </div>
                    <div class="v34-write-line">{'আমার প্রিয় ১টি বিদ্যালয় বিষয় এবং এর সাথে যুক্ত ১টি বাস্তব দক্ষতা:' if is_bn else 'One school subject I enjoy and a real-world skill it helps build:'}</div>
                    <div class="v34-write-line">{'এই দক্ষতা ব্যবহার করেন এমন ১জন পেশাজীবীর সাথে কথা বলতে বা বই পড়তে চাই:' if is_bn else 'One person, book, or museum exhibit I want to learn from:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-23P", 23, 5, "23", "২৩",
          "Subject-to-Skill Pathways", "বিষয় থেকে বাস্তব দক্ষতার পথরেখা",
          "23. Subject-to-Skill Pathways", "২৩. বিষয় থেকে দক্ষতার পথরেখা", render_p23)

    def render_p24(page_num: int, total_pages: int) -> str:
        streams = (
            [
                ("বিজ্ঞান ও প্রযুক্তি (Science & STEM)", "#0284c7", "#eff6ff", "পদার্থবিজ্ঞান, রসায়ন, গণিত, জীববিজ্ঞান, কম্পিউটার সায়েন্স", "পরীক্ষাগার, গাণিতিক সমস্যা সমাধান, প্রকৌশল ও চিকিৎসা অন্বেষণে আগ্রহীদের জন্য।"),
                ("বাণিজ্য ও অর্থনীতি (Commerce & Finance)", "#7c3aed", "#faf5ff", "হিসাববিজ্ঞান, অর্থনীতি, ব্যবসায় শিক্ষা, ফলিত গণিত", "বাজার বিশ্লেষণ, উদ্যোক্তা মানসিকতা, আর্থিক পরিকল্পনা ও ব্যবস্থাপনায় আগ্রহীদের জন্য।"),
                ("মানবিক ও সমাজবিজ্ঞান (Humanities & Social)", "#15803d", "#f0fdf4", "ইতিহাস, রাষ্ট্রবিজ্ঞান, মনোবিজ্ঞান, সাহিত্য, সমাজবিজ্ঞান", "যোগাযোগ, আইন, শিক্ষাদান, জননীতি ও মানবিক গবেষণায় আগ্রহীদের জন্য।"),
                ("সৃজনশীল ও বৃত্তিমূলক (Design & Multidisciplinary)", "#d97706", "#fffbeb", "চারুকলা, ডিজাইন, মিডিয়া স্টাডিজ, প্রয়োগমুখী প্রযুক্তি", "নকশা, অ্যানিমেশন, স্থাপত্য, ডিজিটাল প্রোডাক্ট ও বহুমুখী সৃজনশীল ক্ষেত্রে।"),
            ]
            if is_bn
            else [
                ("Science & STEM", "#0284c7", "#eff6ff", "Physics, Chemistry, Mathematics, Biology, Computer Science", "Ideal for curious experimenters exploring engineering, computing, medicine, or research."),
                ("Commerce & Economics", "#7c3aed", "#faf5ff", "Accountancy, Economics, Business Studies, Applied Math", "Suited for students drawn to financial literacy, markets, analytics, and entrepreneurship."),
                ("Humanities & Social Sciences", "#15803d", "#f0fdf4", "History, Political Science, Psychology, Literature, Law", "Builds deep analytical writing, civic insight, leadership, law, and education pathways."),
                ("Design, Media & Multidisciplinary", "#d97706", "#fffbeb", "Fine Arts, Visual Design, Media Studies, Applied Tech", "Blends creativity with technology for architecture, UX design, filmmaking, and modern studios."),
            ]
        )
        cards_html = "".join(
            f"<div class='v34-stream-card' style='border-top:4px solid {col}; background:{bg}; padding:3.2mm 3.6mm;'>"
            f"<strong style='color:{col}; font-size:10.2pt;'>{title}</strong>"
            f"<div style='font-size:8.7pt; color:#1e293b; margin:1.2mm 0;'><strong>{'মূল বিষয়:' if is_bn else 'Core Subjects:'}</strong> {subs}</div>"
            f"<div style='font-size:8.7pt; color:#334155; line-height:1.4;'>{desc}</div></div>"
            for title, col, bg, subs, desc in streams
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-24S" data-canonical-page="24">
            <div class="v3-main">
                {make_header('একাডেমিক ধারা অন্বেষণ' if is_bn else 'ACADEMIC STREAM EXPLORATION')}
                <div class="sec-tag">{render_static_icon('compass.svg', size_mm=4.2)} {'পর্ব ৫ • উচ্চমাধ্যমিক একাডেমিক ধারা অন্বেষণ' if is_bn else 'PART V • ACADEMIC STREAM EXPLORATION'}</div>
                <h1 class="page-h1">{'উচ্চমাধ্যমিক একাডেমিক ধারা ও বহুমুখী সংমিশ্রণ নির্দেশিকা' if is_bn else 'Academic Stream Exploration & Multidisciplinary Flexibility'}</h1>
                <p class="page-lead">{'জাতীয় শিক্ষানীতি (NEP) ও আধুনিক শিক্ষাব্যবস্থায় কোনো ধারাই একমাত্র পথ নয়—সব ধারাতেই সম্মানজনক ও আধুনিক ক্যারিয়ার সুযোগ রয়েছে।' if is_bn else 'Modern education rewards curiosity across every stream. Explore how Science, Commerce, Humanities, and Creative paths stay interconnected.'}</p>

                <div class="exec-grid-2x2" style="gap:3.2mm; margin:2.4mm 0 3.2mm 0;">{cards_html}</div>

                <h2 class="sub-h2">{'ধারা নির্বাচনের আগে ৩টি গুরুত্বপূর্ণ প্রশ্ন' if is_bn else 'Three Smart Questions Before Choosing Senior Streams'}</h2>
                <div class="v34-callout-box" style="margin-bottom:2.6mm;">
                    <ol style="margin:0; padding-left:5mm; font-size:9.2pt; color:#1e293b; line-height:1.48;">
                        <li style="margin-bottom:1.1mm;">{'কোন বিষয়গুলো পড়ার সময় আমি স্বেচ্ছায় আরও জানতে আগ্রহী হই?' if is_bn else 'Which subjects make me curious enough to read or practice beyond homework?'}</li>
                        <li style="margin-bottom:1.1mm;">{'আমার পছন্দের ৩টি উচ্চশিক্ষা ক্ষেত্রের জন্য ন্যূনতম কোন পূর্বশর্ত বিষয় প্রয়োজন?' if is_bn else 'Which prerequisite subjects keep my top 3 future exploration fields open?'}</li>
                        <li>{'আমি কি একজন শিক্ষক বা কাউন্সেলরের সাথে গত ২ সেমিস্টারের প্রকৃত অগ্রগতি নিয়ে আলোচনা করেছি?' if is_bn else 'Have I discussed real semester progress (not pressure or stereotypes) with a teacher or counsellor?'}</li>
                    </ol>
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার একাডেমিক কৌতূহল নোট (Stream Exploration Box)' if is_bn else 'My Academic Stream Curiosity Notes (Student Box)'}</span>
                        <span class="pill pill-slate">{'সাধারণ অন্বেষণ' if is_bn else 'Exploratory'}</span>
                    </div>
                    <div class="v34-write-line">{'এই মুহূর্তে আমার সবচেয়ে আকর্ষণীয় দুটি ধারা বা বিষয়ের সংমিশ্রণ:' if is_bn else 'Two streams or subject combinations I want to keep exploring:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-24S", 24, 5, "24", "২৪",
          "Academic Stream Exploration", "একাডেমিক ধারা অন্বেষণ",
          "24. Academic Stream Exploration", "২৪. একাডেমিক ধারা অন্বেষণ", render_p24)

    # =========================================================================
    # PAGE 25: CAREER FAMILIES OVERVIEW — REPORTED INTEREST OVERLAP (NOT APTITUDE!)
    # =========================================================================
    def render_p25(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "career_families.svg",
            alt="Five Career Families Explorer",
            style="width:100%; max-height:40mm;",
            is_bn=is_bn,
        )
        cf_by_id = {cf["id"]: cf for cf in CAREER_FAMILIES}
        match_by_id = {
            (m.get("id") or m.get("key")): m
            for m in career_matches
            if isinstance(m, dict)
        }
        rows_html = ""
        for fk, fmeta in CAREER_FAMILY_META_EXT.items():
            cf = cf_by_id.get(fk, {})
            m = match_by_id.get(fk, {})
            title = fmeta["bn_title"] if is_bn else cf.get("title", fk.replace("_", " ").title())
            en_subs = ", ".join(cf.get("foundation_subjects", [])) or "Mathematics, Sciences, Languages"
            subs = fmeta["bn_subjects"] if is_bn else en_subs
            lv = "DRAFT" if is_draft else str(m.get("match_level") or m.get("alignment") or "Unassessed")
            if is_draft:
                pill = f"<span class='pill pill-slate'>{'খসড়া (DRAFT)' if is_bn else 'DRAFT'}</span>"
            elif lv == "High Alignment":
                pill = f"<span class='pill pill-green'>{'প্রবল আগ্রহের মিল (২+)' if is_bn else 'Strong Interest Overlap'}</span>"
            elif lv == "Moderate Alignment":
                pill = f"<span class='pill pill-blue'>{'মাঝারি আগ্রহের মিল (১)' if is_bn else 'Moderate Interest Overlap'}</span>"
            elif lv == "Exploratory":
                pill = f"<span class='pill pill-amber'>{'অন্বেষণের জন্য উন্মুক্ত' if is_bn else 'Open to Explore'}</span>"
            else:
                pill = f"<span class='pill pill-muted'>{'সাধারণ পরিচিতি' if is_bn else 'Generic Overview'}</span>"
            kws = ", ".join(m.get("matched_keywords", [])[:4]) if not is_draft else ""
            kw_note = f"<br/><span style='font-size:8.1pt; color:#475569;'>{'নথিবদ্ধ মিল:' if is_bn else 'Reported overlap:'} {html_lib.escape(kws)}</span>" if kws else ""
            rows_html += (
                f"<tr><td style='width:30%;'><strong style='color:{fmeta['color']};'>{title}</strong></td>"
                f"<td style='width:27%;'>{pill}{kw_note}</td>"
                f"<td style='width:43%; font-size:8.6pt;'>{subs}</td></tr>"
            )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-25C" data-canonical-page="25">
            <div class="v3-main">
                {make_header('ক্যারিয়ার পরিবার ও নথিবদ্ধ আগ্রহের মিল' if is_bn else 'CAREER FAMILIES — REPORTED INTEREST OVERLAP')}
                <div class="sec-tag">{render_static_icon('compass.svg', size_mm=4.2)} {'পর্ব ৫ • পাঁচটি ক্যারিয়ার পরিবার ও নথিবদ্ধ আগ্রহের মিল' if is_bn else 'PART V • CAREER FAMILIES & REPORTED INTEREST OVERLAP'}</div>
                <h1 class="page-h1">{'পাঁচটি ক্যারিয়ার পরিবার ও নথিবদ্ধ আগ্রহের মিল' if is_bn else 'Career Families Overview: Reported Interest Overlap Map'}</h1>
                <p class="page-lead">{'এটি কোনো ক্যারিয়ার যোগ্যতা পরীক্ষা বা ভবিষ্যদ্বাণী নয়—কেবল শিক্ষার্থীর বর্তমান নথিবদ্ধ বিষয় ও শখের সাথে ৫টি আধুনিক ক্যারিয়ার পরিবারের স্বচ্ছ আগ্রহের মিল দেখানো হয়েছে।' if is_bn else 'Maps keyword overlap between the student’s currently recorded subjects/hobbies and five modern career families — strictly Reported Interest Overlap, NEVER career aptitude or destiny.'}</p>

                {illus}

                <table class="v3-table v3-table-compact" style="margin-top:2.2mm;">
                    <thead>
                        <tr>
                            <th>{'ক্যারিয়ার পরিবার' if is_bn else 'Career Family'}</th>
                            <th>{'নথিবদ্ধ আগ্রহের মিল' if is_bn else 'Reported Interest Overlap'}</th>
                            <th>{'সংযুক্ত পূর্বশর্ত বিষয়' if is_bn else 'Core Prerequisite Subjects'}</th>
                        </tr>
                    </thead>
                    <tbody>{rows_html}</tbody>
                </table>

                <div class="provenance-strip" style="margin-bottom:2.2mm;">
                    <strong>{'স্বচ্ছ মিলের নিয়ম (যোগ্যতা নির্ধারণ নয়):' if is_bn else 'Transparent Keyword-Overlap Rule (Not Aptitude):'}</strong>
                    {'২ বা ততোধিক নথিবদ্ধ আগ্রহের শব্দ মিল = প্রবল আগ্রহের মিল • ১টি মিল = মাঝারি মিল • ০টি মিল = অন্বেষণের জন্য উন্মুক্ত। আঙুলের ছাপ এতে কখনোই ব্যবহৃত হয় না।'
                     if is_bn else
                     '>=2 matches with recorded Categories A/E interests = Strong Interest Overlap • 1 match = Moderate Overlap • 0 matches = Open to Explore. Fingerprints are never used.'}
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমি যে ২টি ক্যারিয়ার পরিবার সম্পর্কে আরও জানতে চাই' if is_bn else 'Two Career Families I Want to Discover More About'}</span>
                        <span class="pill pill-blue">{'কৌতূহল তালিকা' if is_bn else 'Student Pick'}</span>
                    </div>
                    <div class="v34-write-line">{'১. ______________________________ &nbsp;&nbsp;&nbsp;&nbsp; ২. ______________________________' if is_bn else '1. ______________________________ &nbsp;&nbsp;&nbsp;&nbsp; 2. ______________________________'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-25C", 25, 5, "25", "২৫",
          "Career Families Overview (Interest Overlap)", "ক্যারিয়ার পরিবার ও নথিবদ্ধ আগ্রহের মিল",
          "25. Career Families (Interest Overlap)", "২৫. ক্যারিয়ার পরিবার ও আগ্রহের মিল", render_p25)

    def render_p26(page_num: int, total_pages: int) -> str:
        cf_by_id = {cf["id"]: cf for cf in CAREER_FAMILIES}
        proj_cards = ""
        for fk, fmeta in CAREER_FAMILY_META_EXT.items():
            cf = cf_by_id.get(fk, {})
            title = fmeta["bn_title"] if is_bn else cf.get("title", fk.replace("_", " ").title())
            proj = fmeta["bn_project"] if is_bn else fmeta["en_project"]
            en_skills = ", ".join(cf.get("core_skills", [])) or "Exploration, curiosity & prototyping"
            skills = fmeta["bn_skills"] if is_bn else en_skills
            proj_cards += f"""
            <div class="v34-project-strip" style="border-left:4px solid {fmeta['color']}; background:{fmeta['tint']}; padding:2.5mm 3.2mm;">
                <div style="display:flex; justify-content:space-between; align-items:baseline;">
                    <strong style="color:{fmeta['color']}; font-size:9.6pt;">{title}</strong>
                    <span class="pill pill-slate">{'সাধারণ প্রজেক্ট আইডিয়া' if is_bn else 'Generic Mini-Project'}</span>
                </div>
                <div style="font-size:8.8pt; color:#0f172a; margin-top:0.7mm;"><strong>{'প্রজেক্ট আইডিয়া:' if is_bn else 'Try This Project:'}</strong> {proj}</div>
                <div style="font-size:8.4pt; color:#475569; margin-top:0.5mm;"><strong>{'বিকশিত দক্ষতা:' if is_bn else 'Skills Practiced:'}</strong> {skills}</div>
            </div>
            """
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-26P" data-canonical-page="26">
            <div class="v3-main">
                {make_header('ক্যারিয়ার অন্বেষণ কার্যক্রম ও প্রজেক্ট' if is_bn else 'CAREER EXPLORATION ACTIVITIES & PROJECTS')}
                <div class="sec-tag">{render_static_icon('trophy.svg', size_mm=4.2)} {'পর্ব ৫ • হাতে-কলমে ক্যারিয়ার অন্বেষণ প্রজেক্ট' if is_bn else 'PART V • CAREER EXPLORATION ACTIVITIES & PROJECT SUGGESTIONS'}</div>
                <h1 class="page-h1">{'ক্যারিয়ার অন্বেষণ কার্যক্রম ও শিক্ষার্থী-বান্ধব মিনি প্রজেক্ট' if is_bn else 'Career Exploration Activities & Hands-On Student Projects'}</h1>
                <p class="page-lead">{'ছোট ছোট হাতে-কলমে প্রজেক্ট করলে শিক্ষার্থী নিজের চোখে বুঝতে পারে কোন কাজটি করতে তার সত্যিই আনন্দ লাগে।' if is_bn else 'Low-cost, age-appropriate weekend mini-projects let students test real curiosity across each career family before making big decisions.'}</p>

                <div style="display:flex; flex-direction:column; gap:2.5mm; margin-bottom:2.6mm;">{proj_cards}</div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'অন্বেষণ জার্নাল টিপ (Career Curiosity Log)' if is_bn else 'Keep a 1-Page Curiosity Log'}</div>
                    <div style="font-size:8.9pt;">{'প্রতিটি প্রজেক্ট শেষে মাত্র ৩টি বাক্য লিখুন: (১) কোন অংশটি সবচেয়ে মজার ছিল? (২) কোন অংশটি কঠিন লেগেছে? (৩) আমি কি আরও গভীরভাবে এটি শিখতে চাই?' if is_bn else 'After trying any mini-project, jot down 3 lines: (1) What felt most exciting? (2) What felt tricky? (3) Would I like to explore a deeper project next term?'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-26P", 26, 5, "26", "২৬",
          "Career Exploration Activities & Projects", "ক্যারিয়ার অন্বেষণ কার্যক্রম ও মিনি প্রজেক্ট",
          "26. Career Exploration Projects", "২৬. ক্যারিয়ার অন্বেষণ প্রজেক্ট", render_p26)

    def render_p27(page_num: int, total_pages: int) -> str:
        ladders = (
            [
                ("১. যোগাযোগ ও উপস্থাপনা", "#0284c7", "স্পষ্ট উচ্চারণ, ২ মিনিটের বিষয় উপস্থাপনা, প্রশ্ন করা এবং মনোযোগ দিয়ে অন্যের কথা শোনা।", "সপ্তাহে ১ বার পরিবারের সামনে একটি নতুন গল্প বা বিজ্ঞান তথ্য ব্যাখ্যা করুন।"),
                ("২. বিশ্লেষণী ও ডিজিটাল দক্ষতা", "#7c3aed", "চার্ট ও সারণি বোঝা, যুক্তি দিয়ে ধাপ সাজানো, নিরাপদ ডিজিটাল গবেষণা এবং প্রাথমিক কোডিং।", "মাসে ১টি স্কুলের তথ্য নিয়ে সহজ স্প্রেডশিট বা চার্ট তৈরি করুন।"),
                ("৩. সৃজনশীল সমস্যা সমাধান", "#d97706", "একই সমস্যার একাধিক সমাধান ভাবা, খসড়া আঁকা এবং ভুল থেকে নতুনভাবে চেষ্টা করা।", "দৈনন্দিন ছোট সমস্যা সমাধানে নিজের হাতে ১টি মডেল বা পোস্টার তৈরি করুন।"),
                ("৪. আত্ম-ব্যবস্থাপনা ও সহযোগিতা", "#15803d", "সময়মতো কাজ শেষ করা, সাপ্তাহিক চেকলিস্ট রাখা এবং দলগত কাজে নিজের দায়িত্ব পালন।", "প্রতি রোববার সন্ধ্যায় আগামী সপ্তাহের ৩টি অগ্রাধিকার কাজ নোটবুকে লিখুন।"),
            ]
            if is_bn
            else [
                ("1. Communication & Presentation", "#0284c7", "Clear writing, 2-minute topic explanations, thoughtful questioning, and active listening.", "Practice explaining one interesting science or history fact at dinner weekly."),
                ("2. Analytical & Digital Fluency", "#7c3aed", "Reading charts/tables, step-by-step logic, safe online research, and introductory coding.", "Build one simple spreadsheet chart or Scratch logic puzzle each month."),
                ("3. Creative Problem-Solving", "#d97706", "Brainstorming multiple solutions, visual sketching, and iterating calmly after mistakes.", "Design a poster, comic explainer, or DIY prototype for a school topic."),
                ("4. Self-Management & Teamwork", "#15803d", "Meeting deadlines, keeping checklists, managing emotions, and sharing group roles fairly.", "Spend 10 minutes each Sunday listing 3 priority goals for the week ahead."),
            ]
        )
        l_cards = "".join(
            f"<div class='v34-project-strip' style='border-left:4px solid {c_hex}; background:#f8fafc; padding:2.6mm 3.4mm;'>"
            f"<strong style='color:{c_hex}; font-size:9.8pt;'>{title}</strong>"
            f"<div style='font-size:8.8pt; color:#1e293b; margin-top:0.6mm;'>{desc}</div>"
            f"<div style='font-size:8.5pt; color:#0f766e; margin-top:0.6mm;'><strong>{'মাসিক অভ্যাস:' if is_bn else 'Practical Habit:'}</strong> {hab}</div></div>"
            for title, c_hex, desc, hab in ladders
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-27R" data-canonical-page="27">
            <div class="v3-main">
                {make_header('দক্ষতা-বিকাশ রোডম্যাপ' if is_bn else 'SKILL-BUILDING ROADMAP')}
                <div class="sec-tag">{render_static_icon('brain_growth.svg', size_mm=4.2)} {'পর্ব ৫ • ভবিষ্যতের জন্য দক্ষতা-বিকাশ রোডম্যাপ' if is_bn else 'PART V • SKILL-BUILDING ROADMAP FOR FUTURE EXPLORATION'}</div>
                <h1 class="page-h1">{'ভবিষ্যৎ অন্বেষণের জন্য ৪টি মৌলিক দক্ষতা-বিকাশ রোডম্যাপ' if is_bn else 'Skill-Building Roadmap for Future Exploration'}</h1>
                <p class="page-lead">{'শিক্ষার্থী ভবিষ্যতে যে পেশাই বেছে নিক না কেন—এই চারটি মৌলিক ২১শ শতাব্দীর দক্ষতা প্রতিটি ক্ষেত্রে তাকে আত্মবিশ্বাসী করে তুলবে।' if is_bn else 'Regardless of which academic stream or career family a student eventually chooses, these four foundational skill ladders unlock long-term adaptability.'}</p>

                <div class="provenance-strip" style="margin-bottom:2.4mm;">
                    <strong>{'শিক্ষার্থীর নথিবদ্ধ পছন্দের দক্ষতা (Personalized — Category E):' if is_bn else 'Student-Recorded Skills to Develop (Personalized — Category E):'}</strong>
                    {_fmt_field(ce_raw.get('skills_to_develop'), 'skills_to_develop')}
                </div>

                <h2 class="sub-h2" style="margin-top:0;">{'চারটি সার্বজনীন দক্ষতা সিঁড়ি' if is_bn else 'Four Universal Skill Ladders'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Guide'}</span></h2>
                <div style="display:flex; flex-direction:column; gap:2.6mm; margin-bottom:2.4mm;">{l_cards}</div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'এই মাসের আমার ১টি দক্ষতা লক্ষ্য (My Monthly Skill Pick)' if is_bn else 'My Monthly Skill Pick (Student Worksheet)'}</span>
                        <span class="pill pill-blue">{'টিক দিন' if is_bn else 'Choose One'}</span>
                    </div>
                    <div class="v34-write-line">{'এই মাসে আমি অনুশীলন করব: &#9744; যোগাযোগ &nbsp; &#9744; বিশ্লেষণ ও ডিজিটাল &nbsp; &#9744; সৃজনশীল সমাধান &nbsp; &#9744; আত্ম-ব্যবস্থাপনা' if is_bn else 'Skill I will practice this month: &#9744; Communication &nbsp; &#9744; Analytical/Digital &nbsp; &#9744; Creative Problem-Solving &nbsp; &#9744; Self-Management'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-27R", 27, 5, "27", "২৭",
          "Skill-Building Roadmap for Future Exploration", "ভবিষ্যৎ দক্ষতা-বিকাশ রোডম্যাপ",
          "27. Skill-Building Roadmap", "২৭. দক্ষতা-বিকাশ রোডম্যাপ", render_p27)

    # =========================================================================
    # PART VI — PERSONAL DEVELOPMENT (Pages 28–34)
    # =========================================================================
    def render_p28(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "strengths_growth.svg",
            alt="Strengths and Growth Watering Tree",
            style="width:100%; max-height:39mm;",
            is_bn=is_bn,
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-28" data-canonical-page="28">
            <div class="v3-main">
                {make_header('শক্তি ও বিকাশের সুযোগ' if is_bn else 'STRENGTHS & GROWTH OPPORTUNITIES')}
                <div class="sec-tag">{render_static_icon('brain_growth.svg', size_mm=4.2)} {'পর্ব ৬ • শিক্ষার্থীর শক্তির ক্ষেত্র ও বিকাশের সুযোগ' if is_bn else 'PART VI • STUDENT STRENGTHS & GROWTH OPPORTUNITIES'}</div>
                <h1 class="page-h1">{'শিক্ষার্থীর শক্তির ক্ষেত্র, গর্বের অর্জন ও বিকাশের সুযোগ' if is_bn else 'Student Strengths, Proud Achievements & Growth Opportunities'}</h1>
                <p class="page-lead">{'প্রতিটি শিক্ষার্থীর মাঝে উজ্জ্বল শক্তি এবং নতুন শেখার সুযোগ পাশাপাশি থাকে। শক্তিগুলোকে উদযাপন করে ধীরে ধীরে চ্যালেঞ্জিং দক্ষতাগুলো গড়ে তুলতে হয়।' if is_bn else 'Highlights the student’s recorded strengths and constructive areas for guided growth, grounded strictly in student, parent, and counsellor inputs.'}</p>

                {illus}

                <h2 class="sub-h2">{'নথিবদ্ধ শক্তি ও বিকাশের ক্ষেত্র (Personalized — Categories A, E, F & G)' if is_bn else 'Recorded Strengths & Growth Focus Areas (Personalized Records)'}</h2>
                <table class="v3-table v3-table-compact">
                    <tbody>
                        <tr><td style="width:34%;"><strong>{'গর্বের অর্জন ও আনন্দময় কাজ (বিভাগ ক)' if is_bn else 'Proud Achievements & Enjoyment (Cat A)'}</strong></td><td>{_fmt_field(pi_raw.get('proud_achievements') or pi_raw.get('favorite_activities'), 'proud_achievements')}</td></tr>
                        <tr><td><strong>{'অভিভাবকের চোখে শক্তির ক্ষেত্র (বিভাগ চ)' if is_bn else 'Parent-Observed Strengths (Cat F)'}</strong></td><td>{_fmt_field(po_raw.get('observed_strengths') or po_raw.get('strengths'), 'observed_strengths')}</td></tr>
                        <tr><td><strong>{'শেখার চ্যালেঞ্জ / বিকাশের সুযোগ (বিভাগ ক/চ)' if is_bn else 'Recorded Growth & Support Areas (Cat A/F)'}</strong></td><td>{_fmt_field(po_raw.get('areas_needing_support') or pi_raw.get('difficult_subjects'), 'areas_needing_support')}</td></tr>
                        <tr><td><strong>{'শিক্ষার্থীর নিজের উন্নয়ন লক্ষ্য (বিভাগ ঙ/ছ)' if is_bn else 'Student’s Own Growth Aspirations (Cat E/G)'}</strong></td><td>{_fmt_field(co_raw.get('student_goals') or ce_raw.get('skills_to_develop'), 'student_goals')}</td></tr>
                    </tbody>
                </table>

                <div class="v34-worksheet" style="margin-bottom:2.4mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার গর্বের মুহূর্ত (My Strength Spotlight)' if is_bn else 'My Strength Spotlight (Student Reflection)'}</span>
                        <span class="pill pill-green">{'আত্মবিশ্বাস বক্স' if is_bn else 'Celebrate Wins'}</span>
                    </div>
                    <div class="v34-write-line">{'এই মাসে একটি কাজ যা আমি চেষ্টা করে নিজে সমাধান করতে পেরেছি:' if is_bn else 'One challenge I worked hard on and felt proud solving recently:'}</div>
                </div>

                <div class="scope-card" style="margin-bottom:0;">
                    <div class="scope-card-title">{'ইতিবাচক ভাষা নীতি (Constructive Framing)' if is_bn else 'Constructive Growth Framing'}</div>
                    <div style="font-size:8.9pt;">{'আমরা কখনোই কোনো শিক্ষার্থীর ব্যক্তিত্ব বা আচরণগত বৈশিষ্ট্যকে “দুর্বলতা” হিসেবে চিহ্নিত করি না; বরং প্রতিটি চ্যালেঞ্জকে নির্দিষ্ট অভ্যাস ও সহায়তার মাধ্যমে উত্তরণের সুযোগ হিসেবে দেখি।' if is_bn else 'TeacherMitra never auto-labels personality traits as defects; growth opportunities always point to concrete habits, study strategies, or supportive mentorship.'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-28", 28, 6, "28", "২৮",
          "Student Strengths & Growth Opportunities", "শিক্ষার্থীর শক্তি ও বিকাশের সুযোগ",
          "28. Strengths & Growth Opportunities", "২৮. শক্তি ও বিকাশের সুযোগ", render_p28)

    # =========================================================================
    # PAGE 29: EVIDENCE-LINKED SWOT REFLECTION (MANDATORY DATA-INTEGRITY GATE!)
    # =========================================================================
    def render_p29(page_num: int, total_pages: int) -> str:
        """
        STRICT DATA-INTEGRITY GUARANTEE:
          - Every student-specific SWOT bullet is traced ONLY to an actual recorded
            model field (Category A–G or approved `assessment.counsellor_observations`).
          - NEVER attributes generic tips to unconducted assessments or unrecorded
            counsellor evaluations (ZERO 'Digital Distraction Assessment', ZERO
            'Counsellor Academic Risk Evaluation', ZERO 'Pedagogical Framework').
          - General study examples live exclusively in a clearly separated,
            explicitly badged `Generic Educational Study Examples (Not Student-Specific)`
            box below the 4 student-specific quadrants.
        """
        swot_st = "DRAFT" if is_draft else swot_data.get("status", "UNASSESSED")

        def _localize_src(src_en: str) -> str:
            if not is_bn:
                return src_en
            return SWOT_SOURCE_BN_MAP.get(src_en, src_en)

        def _render_q_list(items: List[Dict[str, Any]], empty_en: str, empty_bn: str) -> str:
            if is_draft:
                return f"<em style='color:#64748b;'>{'খসড়া (DRAFT) — চূড়ান্ত জমা অপেক্ষমান' if is_bn else 'DRAFT — suppressed pending submission'}</em>"
            recorded = [it for it in (items or []) if isinstance(it, dict) and it.get("is_recorded_evidence", True)]
            if not recorded:
                return f"<em style='color:#64748b;'>{empty_bn if is_bn else empty_en}</em>"
            li_parts = []
            for it in recorded[:4]:
                pt_txt = format_user_text(str(it.get("point", "")), is_bn=is_bn)
                src_lbl = html_lib.escape(_localize_src(str(it.get("source", ""))))
                li_parts.append(
                    f"<li style='margin-bottom:1.1mm; line-height:1.38;'>{pt_txt} "
                    f"<span class='pill pill-slate' style='font-size:7.6pt; padding:0.15mm 1.3mm;'>{src_lbl}</span></li>"
                )
            return "<ul style='margin:0; padding-left:4.2mm;'>" + "".join(li_parts) + "</ul>"

        emp_gen_en = "Pending intake — no response recorded in this quadrant yet."
        emp_gen_bn = "অপেক্ষমান — এই অংশে এখনো কোনো উত্তর নথিভুক্ত হয়নি।"
        emp_risk_en = "No specific study environment risk or threat was recorded by the student, guardian, or counsellor during intake."
        emp_risk_bn = "ইনটেক চলাকালে শিক্ষার্থী, অভিভাবক বা কাউন্সেলর কোনো বিশেষ অধ্যয়ন ঝুঁকি নথিভুক্ত করেননি।"

        generic_examples = swot_data.get("generic_educational_examples", []) if isinstance(swot_data.get("generic_educational_examples"), list) else []
        if is_bn:
            gen_bullets = [
                "ব্যবধানভিত্তিক রিভিশন (১ম, ৩য়, ৭ম ও ২১তম দিন) এবং কর্নেল নোট সব শিক্ষার্থীর দীর্ঘমেয়াদী স্মৃতিশক্তি বাড়াতে সহায়তা করে।",
                "পড়ার সময় ফোন ও নোটিফিকেশন দূরে রাখলে এবং বয়স-উপযোগী ফোকাস ব্লক অনুসরণ করলে মনোযোগ গভীর হয়।",
                "পরীক্ষার আগে রাত না জেগে সাপ্তাহিক হালকা পুনরালোচনা চাপ কমায় ও আত্মবিশ্বাস বাড়ায়।",
            ]
        else:
            gen_bullets = [str(ex.get("point", "")) for ex in generic_examples if isinstance(ex, dict) and ex.get("point")]
            if not gen_bullets:
                gen_bullets = [
                    "General Study Tip: Spaced revision (Days 1, 3, 7, 21) and structured Cornell notes support long-term retention for all students.",
                    "General Habit Tip: Keeping phones away during study blocks helps protect focus for any learner.",
                    "General Exam-Prep Tip: Steady weekly light review lowers pre-exam stress compared to last-minute cramming.",
                ]
        gen_li = "".join(f"<li style='margin-bottom:0.6mm;'>{html_lib.escape(b)}</li>" for b in gen_bullets[:3])

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-29" data-canonical-page="29">
            <div class="v3-main">
                {make_header('উৎস-সংযুক্ত শিক্ষামূলক SWOT' if is_bn else 'EVIDENCE-LINKED SWOT REFLECTION')}
                <div class="sec-tag">{'পর্ব ৬ • তথ্যের উৎস-সংযুক্ত চার-স্তরীয় SWOT প্রতিফলন' if is_bn else 'PART VI • EVIDENCE-LINKED SWOT REFLECTION'}</div>
                <h1 class="page-h1">{'তথ্যের উৎস-সংযুক্ত চার-স্তরীয় শিক্ষামূলক SWOT প্রতিফলন' if is_bn else 'Evidence-Linked Four-Quadrant Educational SWOT Reflection'}</h1>
                <p class="page-lead">{'নিচের চারটি বক্সে কেবল শিক্ষার্থী, অভিভাবক বা কাউন্সেলরের প্রকৃত নথিবদ্ধ তথ্যই উৎসসহ প্রদর্শিত হয়েছে; কোনো অমূল্যায়িত দাবি বা অনুমান যুক্ত করা হয়নি।' if is_bn else 'Every bullet inside the four quadrants below traces strictly to an actual recorded database field (Student, Guardian, or Approved Counsellor record). Unrecorded fields stay transparently blank.'}</p>

                <div class="provenance-strip">
                    <strong>{'SWOT স্থিতি:' if is_bn else 'SWOT Status:'}</strong> {status_pill_html(swot_st)} &bull;
                    <strong>{'তথ্য-সততা নিশ্চয়তা:' if is_bn else 'Provenance Gate:'}</strong>
                    {'কেবল নথিবদ্ধ মডেল ক্ষেত্র • কোনো কাল্পনিক মূল্যায়ন বা অলিখিত কাউন্সেলর মন্তব্য নয়' if is_bn else 'Recorded model fields only • Zero unconducted assessments or fabricated counsellor claims'}
                </div>

                <div class="exec-grid-2x2" style="gap:3mm; margin-bottom:2.6mm;">
                    <div class="v34-swot-box" style="border-top:4px solid #15803d; background:#f0fdf4; min-height:48mm;">
                        <div class="v34-swot-hdr" style="color:#15803d;">{'S — নথিবদ্ধ শক্তির ক্ষেত্র (Recorded Strengths)' if is_bn else 'S — Recorded Strengths'}</div>
                        <div style="font-size:8.7pt;">{_render_q_list(swot_data.get('strengths', []), emp_gen_en, emp_gen_bn)}</div>
                    </div>
                    <div class="v34-swot-box" style="border-top:4px solid #b45309; background:#fffbeb; min-height:48mm;">
                        <div class="v34-swot-hdr" style="color:#b45309;">{'W — নথিবদ্ধ বিকাশের ক্ষেত্র (Recorded Growth Areas)' if is_bn else 'W — Recorded Growth Areas & Friction'}</div>
                        <div style="font-size:8.7pt;">{_render_q_list(swot_data.get('weaknesses', []), emp_gen_en, emp_gen_bn)}</div>
                    </div>
                    <div class="v34-swot-box" style="border-top:4px solid #0284c7; background:#eff6ff; min-height:48mm;">
                        <div class="v34-swot-hdr" style="color:#0284c7;">{'O — নথিবদ্ধ অন্বেষণের সুযোগ (Recorded Opportunities)' if is_bn else 'O — Recorded Exploration Opportunities'}</div>
                        <div style="font-size:8.7pt;">{_render_q_list(swot_data.get('opportunities', []), emp_gen_en, emp_gen_bn)}</div>
                    </div>
                    <div class="v34-swot-box" style="border-top:4px solid #b91c1c; background:#fef2f2; min-height:48mm;">
                        <div class="v34-swot-hdr" style="color:#b91c1c;">{'T — নথিবদ্ধ অধ্যয়ন ঝুঁকি (Recorded Risks Only)' if is_bn else 'T — Recorded Study Environment Risks'}</div>
                        <div style="font-size:8.7pt;">{_render_q_list(swot_data.get('threats', []), emp_risk_en, emp_risk_bn)}</div>
                    </div>
                </div>

                <div class="v34-generic-panel" style="margin-top:0;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1.1mm;">
                        <strong style="color:#334155; font-size:9.3pt;">{'সাধারণ শিক্ষামূলক অধ্যয়ন উদাহরণ (শিক্ষার্থী-নির্দিষ্ট পর্যবেক্ষণ নয়)' if is_bn else 'Generic Educational Study Examples (Not Student-Specific Observations)'}</strong>
                        <span class="pill pill-slate">{'সাধারণ নির্দেশিকা' if is_bn else 'General Guide Only'}</span>
                    </div>
                    <ul style="margin:0; padding-left:4.5mm; font-size:8.6pt; color:#334155; line-height:1.42;">{gen_li}</ul>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-29", 29, 6, "29", "২৯",
          "Evidence-Linked SWOT Reflection", "উৎস-সংযুক্ত শিক্ষামূলক SWOT প্রতিফলন",
          "29. Evidence-Linked SWOT Reflection", "২৯. শিক্ষামূলক SWOT প্রতিফলন", render_p29)

    # =========================================================================
    # PAGE 30 (+ adaptive continuation): 30-DAY & 90-DAY ACTION PLAN
    # =========================================================================
    short_med_goals = [g for g in all_goals if getattr(g, "timeframe", "") in ("30_DAYS", "90_DAYS")]
    long_goals = [g for g in all_goals if getattr(g, "timeframe", "") == "180_DAYS"]

    def _goal_card_html(g: Any) -> str:
        tf_map = {
            "30_DAYS": ("৩০ দিন (ভিত্তি)" if is_bn else "30-Day Foundation", "#0284c7", "#eff6ff"),
            "90_DAYS": ("৯০ দিন (দৃঢ়করণ)" if is_bn else "90-Day Consolidation", "#0f766e", "#f0fdfa"),
            "180_DAYS": ("১৮০ দিন (প্রদর্শন)" if is_bn else "180-Day Showcase", "#7c3aed", "#faf5ff"),
        }
        tf_lbl, col, bg = tf_map.get(getattr(g, "timeframe", ""), ("Goal", "#334155", "#f8fafc"))
        raw_t = str(getattr(g, "goal_title", "") or "")
        raw_s = str(getattr(g, "action_steps", "") or "")
        raw_sup = str(getattr(g, "support_needed", "") or "")
        lkeys = (str(getattr(g, "pk", "")), raw_t, str(getattr(g, "timeframe", "")))
        g_t = format_user_text(raw_t, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lkeys, field_name="goal_title")
        g_s = format_user_text(raw_s, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lkeys, field_name="action_steps")
        g_sup = format_user_text(raw_sup, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lkeys, field_name="support_needed") if raw_sup else ("অভিভাবক ও শিক্ষক" if is_bn else "Family & Teacher")
        t_date = format_localized_date(getattr(g, "target_date", None), lang) if getattr(g, "target_date", None) else "—"
        return f"""
        <div class="v34-project-strip" style="border-left:4px solid {col}; background:{bg}; padding:2.6mm 3.2mm;">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:2mm;">
                <strong style="color:{col}; font-size:9.6pt;">{g_t}</strong>
                <span class="pill pill-slate">{tf_lbl} &bull; {t_date}</span>
            </div>
            <div style="font-size:8.8pt; color:#1e293b; margin-top:0.8mm; line-height:1.4;"><strong>{'কর্মপরিকল্পনা:' if is_bn else 'Action Steps:'}</strong> {g_s}</div>
            <div style="font-size:8.4pt; color:#475569; margin-top:0.5mm;"><strong>{'সহায়তা:' if is_bn else 'Support:'}</strong> {g_sup}</div>
        </div>
        """

    avg_len = (
        sum(len(str(getattr(g, "action_steps", "") or "")) for g in short_med_goals) / len(short_med_goals)
        if short_med_goals
        else 0
    )
    per_page_30_90 = 2 if (is_bn and avg_len > 220) or avg_len > 420 else 3
    goal_chunks = (
        [short_med_goals[i : i + per_page_30_90] for i in range(0, len(short_med_goals), per_page_30_90)]
        if short_med_goals
        else [[]]
    )

    for c_idx, chunk in enumerate(goal_chunks):
        is_cont = c_idx > 0

        def _make_p30(goals_slice=chunk, cont=is_cont, part_i=c_idx + 1):
            def _render(page_num: int, total_pages: int) -> str:
                illus_html = (
                    render_static_illustration(
                        "action_plan_steps.svg",
                        alt="30-90-180 Day Action Plan Roadmap",
                        style="width:100%; max-height:33mm;",
                        is_bn=is_bn,
                    )
                    if (not cont and avg_len < 240)
                    else ""
                )
                if goals_slice:
                    cards_html = "".join(_goal_card_html(g) for g in goals_slice)
                else:
                    cards_html = f"""
                    <div class="v34-callout-box">
                        <strong>{'এখনো কোনো ৩০/৯০ দিনের লক্ষ্য নিবন্ধিত হয়নি (Pending Intake)' if is_bn else 'No 30/90-Day Goals Registered Yet (Generic Planning Template)'}</strong>
                        <p style="margin:1mm 0 0 0; font-size:8.9pt;">{'পরবর্তী কাউন্সেলিং সেশনে শিক্ষার্থী ও অভিভাবক একসাথে নিচের কাঠামো অনুযায়ী ১টি ৩০-দিনের অভ্যাস লক্ষ্য এবং ১টি ৯০-দিনের দক্ষতা লক্ষ্য নির্ধারণ করতে পারেন।' if is_bn else 'During the next counselling session, agree on 1 concrete 30-day routine habit and 1 measurable 90-day subject/project milestone.'}</p>
                    </div>
                    <table class="v3-table v3-table-compact" style="margin-top:2.2mm;">
                        <thead><tr><th style="width:24%;">{'সময়সীমা' if is_bn else 'Horizon'}</th><th style="width:40%;">{'নমুনা লক্ষ্য ক্ষেত্র (Generic Template)' if is_bn else 'Sample Milestone Focus (Generic)'}</th><th style="width:36%;">{'যাচাইয়ের উপায়' if is_bn else 'Check-In Indicator'}</th></tr></thead>
                        <tbody>
                            <tr><td><strong>{'৩০ দিন (ভিত্তি)' if is_bn else '30-Day Foundation'}</strong></td><td>{'দৈনিক নির্দিষ্ট সময়ে ' + age_guide['focus_block'] + ' বিক্ষেপহীন অধ্যয়ন অভ্যাস।' if is_bn else f'Consistent {age_guide["focus_block"]} distraction-free daily study block.'}</td><td>{'সপ্তাহে ৫ দিন চেকলিস্টে টিক চিহ্ন।' if is_bn else '5/7 days checked on weekly tracker.'}</td></tr>
                            <tr><td><strong>{'৯০ দিন (দৃঢ়করণ)' if is_bn else '90-Day Consolidation'}</strong></td><td>{'চ্যালেঞ্জিং বিষয়ে সমাধান উদাহরণ ও কর্নেল নোটের নিয়মিত চর্চা।' if is_bn else 'Weekly worked examples & Cornell notes in challenging subject.'}</td><td>{'পরবর্তী ইউনিট টেস্টে আত্মবিশ্বাস ও স্পষ্টতা বৃদ্ধি।' if is_bn else 'Improved clarity in next unit assessment.'}</td></tr>
                        </tbody>
                    </table>
                    """
                tracker_box = ""
                if not cont and len(goals_slice) <= 2 and avg_len < 220:
                    tracker_box = f"""
                    <div class="v34-worksheet" style="margin-top:2.6mm;">
                        <div class="v34-worksheet-hdr">
                            <span>{'প্রথম ৪ সপ্তাহের অভ্যাস চেক-ইন (30-Day Mini Habit Tracker)' if is_bn else 'First 4 Weeks Mini Habit Tracker (Tick Each Completed Week)'}</span>
                            <span class="pill pill-blue">{age_guide['focus_block']}</span>
                        </div>
                        <div style="font-size:8.8pt; color:#1e293b; margin-bottom:1.2mm;">
                            {'&#9744; সপ্তাহ ১ সম্পন্ন &nbsp;&nbsp; &#9744; সপ্তাহ ২ সম্পন্ন &nbsp;&nbsp; &#9744; সপ্তাহ ৩ সম্পন্ন &nbsp;&nbsp; &#9744; সপ্তাহ ৪ সম্পন্ন &nbsp; (প্রতি সপ্তাহ শেষে ছোট পুরস্কার উদযাপন!)'
                             if is_bn else
                             '&#9744; Week 1 Done &nbsp;&nbsp; &#9744; Week 2 Done &nbsp;&nbsp; &#9744; Week 3 Done &nbsp;&nbsp; &#9744; Week 4 Done &nbsp; (Celebrate each steady week!)'}
                        </div>
                        <div class="v34-write-line">{'এই মাসে আমার সবচেয়ে বড় অগ্রগতি:' if is_bn else 'My favorite small win from these 30 days:'}</div>
                    </div>
                    """
                suffix = f" ({'অতিরিক্ত পাতা' if is_bn else 'Continuation'} {fmt_num(part_i)})" if cont else ""
                return f"""
                <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-30" data-canonical-page="30">
                    <div class="v3-main">
                        {make_header('৩০ ও ৯০ দিনের কর্মপরিকল্পনা' if is_bn else '30-DAY & 90-DAY ACTION PLAN')}
                        <div class="sec-tag">{render_static_icon('calendar.svg', size_mm=4.2)} {'পর্ব ৬ • ৩০-দিন ও ৯০-দিনের কর্মপরিকল্পনা' if is_bn else 'PART VI • 30-DAY & 90-DAY ACTION PLAN'}{suffix}</div>
                        <h1 class="page-h1">{'৩০-দিন ও ৯০-দিনের ব্যক্তিগত উন্নয়ন কর্মপরিকল্পনা' if is_bn else '30-Day & 90-Day Personal Development Action Plan'}{suffix}</h1>
                        <p class="page-lead">{'স্বল্পমেয়াদে (৩০ দিন) নিয়মিত অভ্যাস গঠন এবং মধ্যমেয়াদে (৯০ দিন) দক্ষতা ও আত্মবিশ্বাস দৃঢ় করার সুনির্দিষ্ট ধাপসমূহ।' if is_bn else 'Concrete milestones turning insights into steady 30-day daily habits and 90-day skill consolidation.'}</p>

                        {illus_html}
                        <div style="display:flex; flex-direction:column; gap:2.6mm; margin-top:2mm; margin-bottom:0;">{cards_html}</div>
                        {tracker_box}
                    </div>
                    {make_footer(page_num, total_pages)}
                </div>
                """
            return _render

        _desc(
            "SEC-30", "30" if not is_cont else f"30-{c_idx+1}", 6, "30", "৩০",
            "30-Day & 90-Day Action Plan" + (" (Cont.)" if is_cont else ""),
            "৩০-দিন ও ৯০-দিনের কর্মপরিকল্পনা" + (" (অতিরিক্ত)" if is_cont else ""),
            "30. 30-Day & 90-Day Action Plan" + (" (Cont.)" if is_cont else ""),
            "৩০. ৩০ ও ৯০ দিনের কর্মপরিকল্পনা" + (" (অতিরিক্ত)" if is_cont else ""),
            _make_p30(), is_cont=is_cont,
        )

    # =========================================================================
    # PAGE 31: 180-DAY DEVELOPMENT ROADMAP
    # =========================================================================
    def render_p31(page_num: int, total_pages: int) -> str:
        if long_goals:
            g180_html = "".join(_goal_card_html(g) for g in long_goals[:3])
        else:
            g180_html = f"""
            <div class="v34-callout-box">
                <strong>{'১৮০-দিনের সেমিস্টার লক্ষ্য এখনো নিবন্ধিত হয়নি (Generic Roadmap)' if is_bn else 'No 180-Day Goal Registered Yet (Generic Semester Guide)'}</strong>
                <p style="margin:1mm 0 0 0; font-size:8.9pt;">{'আগামী ৬ মাসে শিক্ষার্থী ১টি প্রিয় শখের প্রজেক্ট, ১টি বিজ্ঞান/শিল্প প্রদর্শনী বা ১টি সৃজনশীল পোর্টফোলিও সম্পন্ন করার লক্ষ্য নিতে পারে।' if is_bn else 'Over the next 6 months, students can aim to complete 1 showcase project, 1 school club portfolio, and 1 full self-review with family.'}</p>
            </div>
            """
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-31" data-canonical-page="31">
            <div class="v3-main">
                {make_header('১৮০ দিনের উন্নয়ন রোডম্যাপ' if is_bn else '180-DAY DEVELOPMENT ROADMAP')}
                <div class="sec-tag">{render_static_icon('trophy.svg', size_mm=4.2)} {'পর্ব ৬ • ১৮০-দিনের সেমিস্টার উন্নয়ন রোডম্যাপ' if is_bn else 'PART VI • 180-DAY DEVELOPMENT ROADMAP'}</div>
                <h1 class="page-h1">{'১৮০-দিনের (৬ মাস) সেমিস্টার অগ্রগতি রোডম্যাপ ও অভ্যাস ট্র্যাকার' if is_bn else '180-Day Semester Development Roadmap & Habit Tracker'}</h1>
                <p class="page-lead">{'ছয় মাসের দীর্ঘমেয়াদী লক্ষ্য, সৃজনশীল প্রদর্শনী মাইলফলক এবং প্রতি মাসের অগ্রগতি মূল্যায়ন ছক।' if is_bn else 'Six-month semester milestones, showcase portfolio targets, and a printable monthly progress check-in sheet.'}</p>

                <h2 class="sub-h2">{'১. ১৮০-দিনের নথিবদ্ধ লক্ষ্যমাত্রা (Personalized Goals)' if is_bn else '1. Recorded 180-Day Semester Milestones (Personalized)'}</h2>
                <div style="display:flex; flex-direction:column; gap:2.2mm; margin-bottom:2.8mm;">{g180_html}</div>

                <h2 class="sub-h2">{'২. ৬-মাসের অগ্রগতি পর্যালোচনা চেকলিস্ট (Printable Tracker)' if is_bn else '2. Six-Month Progress Check-In Grid (Printable Tracker)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:18%;">{'মাস' if is_bn else 'Month'}</th>
                            <th style="width:44%;">{'প্রধান ফোকাস' if is_bn else 'Key Checkpoint'}</th>
                            <th style="width:20%;">{'অগ্রগতি' if is_bn else 'Check'}</th>
                            <th style="width:18%;">{'অভিভাবক মন্তব্য' if is_bn else 'Initial'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr><td><strong>{'মাস ১–২' if is_bn else 'Months 1–2'}</strong></td><td>{'নিয়মিত দৈনিক অধ্যয়ন ব্লক ও নোট অভ্যাস স্থাপন' if is_bn else 'Stabilize daily study block & Cornell note habit'}</td><td>&#9744; {'সম্পন্ন' if is_bn else 'Done'}</td><td>________</td></tr>
                        <tr><td><strong>{'মাস ৩–৪' if is_bn else 'Months 3–4'}</strong></td><td>{'চ্যালেঞ্জিং বিষয়ে উন্নতি ও ১টি ক্লাব/মিনি প্রজেক্ট শুরু' if is_bn else 'Build confidence in tricky subject & start 1 mini-project'}</td><td>&#9744; {'সম্পন্ন' if is_bn else 'Done'}</td><td>________</td></tr>
                        <tr><td><strong>{'মাস ৫–৬' if is_bn else 'Months 5–6'}</strong></td><td>{'প্রজেক্ট উপস্থাপন, ৬-মাসের আত্ম-পর্যালোচনা ও নতুন লক্ষ্য নির্ধারণ' if is_bn else 'Showcase project, review progress & set next-term goals'}</td><td>&#9744; {'সম্পন্ন' if is_bn else 'Done'}</td><td>________</td></tr>
                    </tbody>
                </table>

                <div class="v34-worksheet" style="margin-top:2.4mm;">
                    <div class="v34-worksheet-hdr">
                        <span>{'আমার ৬-মাসের প্রদর্শনী প্রজেক্ট আইডিয়া (Showcase Project Box)' if is_bn else 'My 6-Month Showcase Project Idea (Student Workbook)'}</span>
                        <span class="pill pill-amber">{'সৃজনশীল লক্ষ্য' if is_bn else 'Semester Goal'}</span>
                    </div>
                    <div class="v34-write-line">{'আগামী ৬ মাসে আমি যে প্রজেক্ট, মডেল বা পোর্টফোলিও তৈরি করে দেখাতে চাই:' if is_bn else 'Project, science model, art portfolio, or coding showcase I want to finish:'}</div>
                    <div class="v34-write-line">{'প্রজেক্টটি শুরু করতে প্রথম ছোট পদক্ষেপ:' if is_bn else 'First tiny step I can take this weekend:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-31", 31, 6, "31", "৩১",
          "180-Day Development Roadmap", "১৮০-দিনের উন্নয়ন রোডম্যাপ",
          "31. 180-Day Development Roadmap", "৩১. ১৮০ দিনের উন্নয়ন রোডম্যাপ", render_p31)

    # =========================================================================
    # PAGE 32: PARENT / GUARDIAN GUIDANCE (LOCALIZED BN SVG + AGE-ADAPTIVE SLEEP!)
    # =========================================================================
    def render_p32(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "family_guidance.svg",
            alt="Family Reading and Guidance Illustration",
            style="width:100%; max-height:39mm;",
            is_bn=is_bn,
        )
        parent_fb = getattr(assessment, "parent_feedback", "") or po_raw.get("additional_notes", "")
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-32" data-canonical-page="32">
            <div class="v3-main">
                {make_header('অভিভাবক নির্দেশিকা' if is_bn else 'PARENT & GUARDIAN GUIDANCE')}
                <div class="sec-tag">{render_static_icon('family.svg', size_mm=4.2)} {'পর্ব ৬ • পিতা-মাতা ও অভিভাবকের জন্য সহায়ক নির্দেশিকা' if is_bn else 'PART VI • PARENT / GUARDIAN GUIDANCE'}</div>
                <h1 class="page-h1">{'অভিভাবকের ভূমিকা: আনন্দময় ও চাপমুক্ত বাড়ির শেখার পরিবেশ' if is_bn else 'Parent & Guardian Guidance: Building a Supportive Home Environment'}</h1>
                <p class="page-lead">{'শিশু ও কিশোরদের আত্মবিশ্বাস সবচেয়ে বেশি বাড়ে যখন বাড়িতে তুলনার বদলে উৎসাহ, নিয়মিত রুটিন এবং খোলামেলা কথোপকথন থাকে।' if is_bn else 'Practical family strategies to nurture curiosity, steady habits, and emotional resilience without comparison or exam pressure.'}</p>

                {illus}

                <h2 class="sub-h2">{'১. অভিভাবকের নথিবদ্ধ পর্যবেক্ষণ ও মতামত (Personalized — Category F)' if is_bn else '1. Recorded Parent / Guardian Observations (Personalized — Category F)'}</h2>
                <table class="v3-table v3-table-compact">
                    <tbody>
                        <tr><td style="width:34%;"><strong>{'বাড়িতে অধ্যয়ন অভ্যাস' if is_bn else 'Home Study Habits'}</strong></td><td>{_fmt_field(po_raw.get('home_study_habits'), 'home_study_habits')}</td></tr>
                        <tr><td><strong>{'অভিভাবকের নথিবদ্ধ শক্তি' if is_bn else 'Guardian-Observed Strengths'}</strong></td><td>{_fmt_field(po_raw.get('observed_strengths') or po_raw.get('strengths'), 'observed_strengths')}</td></tr>
                        <tr><td><strong>{'অভিভাবকের মন্তব্য / প্রত্যাশা' if is_bn else 'Recorded Parent Feedback'}</strong></td><td>{_fmt_field(parent_fb, 'parent_feedback')}</td></tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. অভিভাবকদের জন্য ৫টি কার্যকর সাপ্তাহিক অভ্যাস' if is_bn else '2. Five High-Impact Weekly Habits for Families'} <span class="pill pill-slate">{'সাধারণ নির্দেশিকা' if is_bn else 'Generic Guide'}</span></h2>
                <div class="v34-callout-box" style="margin-bottom:2.4mm; font-size:8.9pt; line-height:1.45;">
                    {'&bull; <strong>১. প্রচেষ্টার প্রশংসা করুন:</strong> কেবল নম্বরের বদলে নিয়মিত পরিশ্রম, সততা ও নতুন কৌশল চেষ্টার প্রশংসা করুন।<br/>'
                     '&bull; <strong>২. তুলনা এড়িয়ে চলুন:</strong> প্রতিটি শিশুর বিকাশের গতি ভিন্ন; অন্য কারও সাথে তুলনা আত্মবিশ্বাস কমায়।<br/>'
                     '&bull; <strong>৩. শান্ত ও স্ক্রিনমুক্ত পড়ার কোণ:</strong> পড়ার সময় ঘরে শান্ত পরিবেশ ও পর্যাপ্ত আলো নিশ্চিত করুন।<br/>'
                     '&bull; <strong>৪. সপ্তাহে ১৫ মিনিট খোলা আড্ডা:</strong> রোববার সন্ধ্যায় পরীক্ষার চাপ ছাড়াই প্রিয় বিষয় ও শখ নিয়ে কথা বলুন।<br/>'
                     f'&bull; <strong>৫. বয়স-উপযোগী ঘুম ও খেলাধুলা ({age_guide["band_label"]}):</strong> পর্যাপ্ত ঘুম ({age_guide["sleep_range"]}) ও বাইরের খেলাধুলা স্মৃতিশক্তি শক্তিশালী করে।'
                     if is_bn else
                     '&bull; <strong>1. Praise Process Over Marks:</strong> Highlight effort, curiosity, and persistence rather than only test percentages.<br/>'
                     '&bull; <strong>2. Avoid Sibling or Peer Comparison:</strong> Every learner matures on their own timeline; compare progress only to last month.<br/>'
                     '&bull; <strong>3. Protect a Calm Study Zone:</strong> Provide a well-lit, phone-free study corner with predictable start times.<br/>'
                     '&bull; <strong>4. Hold a 15-Minute Sunday Check-In:</strong> Ask what felt exciting this week and celebrate one small win together.<br/>'
                     f'&bull; <strong>5. Guard Age-Appropriate Sleep &amp; Play ({age_guide["band_label"]}):</strong> Aim for {age_guide["sleep_range"]} of sleep and daily active play to support memory.'}
                </div>

                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'রোববারের পারিবারিক আড্ডা বক্স (Sunday Conversation Starter)' if is_bn else 'Sunday Family Conversation Starter (Workbook Box)'}</span>
                        <span class="pill pill-blue">{'১৫ মিনিট' if is_bn else '15 Minutes'}</span>
                    </div>
                    <div class="v34-write-line">{'এই সপ্তাহে সন্তানের যে প্রচেষ্টাটির জন্য আমরা প্রশংসা করব:' if is_bn else 'One effort or habit we want to praise this Sunday:'}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-32", 32, 6, "32", "৩২",
          "Parent / Guardian Guidance", "অভিভাবকের জন্য সহায়ক নির্দেশিকা",
          "32. Parent / Guardian Guidance", "৩২. অভিভাবক নির্দেশিকা", render_p32)

    # =========================================================================
    # PAGE 33 (+ adaptive continuation): TEACHER / COUNSELLOR GUIDANCE
    # SECURITY: NEVER reads or renders `assessment.counsellor_notes`!
    # =========================================================================
    obs_raw = str(getattr(assessment, "counsellor_observations", "") or co_raw.get("session_observations", "") or "").strip()
    rec_raw = str(getattr(assessment, "recommendations", "") or co_raw.get("actionable_recommendations", "") or "").strip()
    follow_dt = (
        format_localized_date(getattr(assessment, "follow_up_date", None), lang)
        if getattr(assessment, "follow_up_date", None)
        else ("নির্ধারিত হয়নি" if is_bn else "Not scheduled yet")
    )

    chunk_limit = 640 if is_bn else 860
    obs_chunks = _chunk_text_blocks(obs_raw, max_chars=chunk_limit) if obs_raw else [""]
    rec_chunks = _chunk_text_blocks(rec_raw, max_chars=chunk_limit) if rec_raw else [""]
    extra_narrative_chunks = obs_chunks[1:] + rec_chunks[1:]

    def render_p33(page_num: int, total_pages: int) -> str:
        illus = render_static_illustration(
            "teacher_guidance.svg",
            alt="Teacher and Counsellor Guidance Illustration",
            style="width:100%; max-height:35mm;",
            is_bn=is_bn,
        )
        show_agenda = (len(obs_chunks[0]) + len(rec_chunks[0])) < 380
        agenda_html = (
            f"""
                <div class="v34-worksheet" style="margin-top:0;">
                    <div class="v34-worksheet-hdr">
                        <span>{'পরবর্তী ফলো-আপ আলোচনার নোট (Follow-Up Agenda)' if is_bn else 'Next Follow-Up Review Agenda (Teacher / Counsellor Box)'}</span>
                        <span class="pill pill-blue">{follow_dt}</span>
                    </div>
                    <div class="v34-write-line">{'ফলো-আপ সেশনে পর্যালোচনার মূল বিষয় (অভ্যাস / বিষয় অগ্রগতি / প্রজেক্ট):' if is_bn else 'Key review focus for follow-up session (habit progress / tricky subject / mini-project):'}</div>
                </div>
            """
            if show_agenda
            else ""
        )
        obs_html = (
            format_user_text(obs_chunks[0], is_bn=is_bn, approved_map=approved_translations, lookup_keys=("counsellor_observations", obs_chunks[0]), field_name="counsellor_observations")
            if obs_chunks[0]
            else f"<em style='color:#64748b;'>{'কোনো অনুমোদিত কাউন্সেলর পর্যবেক্ষণ এখনো নথিভুক্ত হয়নি।' if is_bn else 'No externally shareable counsellor observations recorded yet.'}</em>"
        )
        rec_html = (
            format_user_text(rec_chunks[0], is_bn=is_bn, approved_map=approved_translations, lookup_keys=("recommendations", rec_chunks[0]), field_name="recommendations")
            if rec_chunks[0]
            else f"<em style='color:#64748b;'>{'কোনো অতিরিক্ত সুপারিশ নথিভুক্ত হয়নি; পূর্ববর্তী অধ্যায়ের সাধারণ কৌশলগুলো অনুসরণ করুন।' if is_bn else 'No additional recommendations recorded yet; use the evidence-based strategies above.'}</em>"
        )
        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-33" data-canonical-page="33">
            <div class="v3-main">
                {make_header('শিক্ষক ও কাউন্সেলর নির্দেশিকা' if is_bn else 'TEACHER & COUNSELLOR GUIDANCE')}
                <div class="sec-tag">{render_static_icon('teacher.svg', size_mm=4.2)} {'পর্ব ৬ • শিক্ষক ও কাউন্সেলর নির্দেশিকা এবং অনুমোদিত মন্তব্য' if is_bn else 'PART VI • TEACHER / COUNSELLOR GUIDANCE'}</div>
                <h1 class="page-h1">{'শিক্ষক ও কাউন্সেলর নির্দেশিকা এবং ফলো-আপ পরিকল্পনা' if is_bn else 'Teacher & Counsellor Guidance and Follow-Up Plan'}</h1>
                <p class="page-lead">{'শ্রেণিকক্ষে ব্যবহারিক শিক্ষাদান সহায়তা এবং কাউন্সেলিং সেশনে নথিবদ্ধ অনুমোদিত পর্যবেক্ষণ ও সুপারিশসমূহ।' if is_bn else 'Classroom scaffolding tips paired with externally approved counsellor observations, recommendations, and follow-up date.'}</p>

                {illus}

                <h2 class="sub-h2">{'১. অনুমোদিত কাউন্সেলর পর্যবেক্ষণ ও সুপারিশ (Approved External Record)' if is_bn else '1. Approved Counsellor Observations & Recommendations (Recorded)'}</h2>
                <table class="v3-table v3-table-compact">
                    <tbody>
                        <tr><td style="width:30%;"><strong>{'কাউন্সেলরের পর্যবেক্ষণ' if is_bn else 'Counsellor Observations'}</strong></td><td style="white-space:pre-line;">{obs_html}</td></tr>
                        <tr><td><strong>{'প্রস্তাবিত সুপারিশ' if is_bn else 'Recommendations'}</strong></td><td style="white-space:pre-line;">{rec_html}</td></tr>
                        <tr><td><strong>{'পরবর্তী ফলো-আপ তারিখ' if is_bn else 'Scheduled Follow-Up'}</strong></td><td><strong>{follow_dt}</strong> &bull; {ctx['centre_name']}</td></tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. শ্রেণিকক্ষে শিক্ষকের জন্য দ্রুত সহায়তা নির্দেশিকা' if is_bn else '2. Practical Classroom Scaffolding Guide for Teachers'} <span class="pill pill-slate">{'সাধারণ নির্দেশিকা' if is_bn else 'Generic Guide'}</span></h2>
                <div class="v34-callout-box" style="margin-bottom:2.2mm; font-size:8.8pt; line-height:1.44;">
                    {'&bull; <strong>বহুমুখী ব্যাখ্যা:</strong> নতুন ধারণা শেখানোর সময় বোর্ডে চিত্র (Visual) ও বাস্তব জীবনের উদাহরণ যুক্ত করুন।<br/>'
                     '&bull; <strong>ক্ষুদ্র ফরমেটিভ যাচাই:</strong> অধ্যায়ের শেষে ২ মিনিটের মৌখিক বা লিখিত চেক-ইন নিন যাতে ঘাটতি আগেই ধরা পড়ে।<br/>'
                     '&bull; <strong>উৎসাহমূলক প্রতিক্রিয়া:</strong> শিক্ষার্থীর সঠিক ধাপগুলো উল্লেখ করে নির্দিষ্ট ও ইতিবাচক পরামর্শ দিন।'
                     if is_bn else
                     '&bull; <strong>Multimodal Delivery:</strong> Pair spoken explanations with simple board diagrams and concrete worked examples.<br/>'
                     '&bull; <strong>Low-Stakes Check-Ins:</strong> Use quick 2-minute exit questions to spot prerequisite gaps early.<br/>'
                     '&bull; <strong>Actionable Feedback:</strong> Highlight what the student did well and name one clear next step to practice.'}
                </div>

                {agenda_html}
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-33", 33, 6, "33", "৩৩",
          "Teacher / Counsellor Guidance", "শিক্ষক ও কাউন্সেলর নির্দেশিকা",
          "33. Teacher / Counsellor Guidance", "৩৩. শিক্ষক ও কাউন্সেলর নির্দেশিকা", render_p33)

    for ex_idx, ex_text in enumerate(extra_narrative_chunks, start=2):
        def _make_p33_cont(txt=ex_text, idx_n=ex_idx):
            def _render(page_num: int, total_pages: int) -> str:
                formatted = format_user_text(txt, is_bn=is_bn, approved_map=approved_translations, lookup_keys=(txt,))
                return f"""
                <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-33C" data-canonical-page="33-{idx_n}">
                    <div class="v3-main">
                        {make_header('কাউন্সেলর নির্দেশিকা (অতিরিক্ত)' if is_bn else 'TEACHER & COUNSELLOR GUIDANCE (CONT.)')}
                        <div class="sec-tag">{'পর্ব ৬ • কাউন্সেলর পর্যবেক্ষণ ও সুপারিশ (অতিরিক্ত পাতা)' if is_bn else 'PART VI • COUNSELLOR GUIDANCE (CONTINUATION)'}</div>
                        <h1 class="page-h1">{'অনুমোদিত কাউন্সেলর পর্যবেক্ষণ ও সুপারিশ (চলমান)' if is_bn else 'Approved Counsellor Observations & Recommendations (Continued)'}</h1>
                        <div class="v34-callout-box" style="white-space:pre-line; font-size:9.3pt; line-height:1.58;">{formatted}</div>
                    </div>
                    {make_footer(page_num, total_pages)}
                </div>
                """
            return _render

        _desc("SEC-33C", f"33-{ex_idx}", 6, f"33.{ex_idx}", f"৩৩.{fmt_num(ex_idx)}",
              "Teacher / Counsellor Guidance (Cont.)", "শিক্ষক ও কাউন্সেলর নির্দেশিকা (অতিরিক্ত)",
              "33. Teacher / Counsellor Guidance (Cont.)", "৩৩. শিক্ষক ও কাউন্সেলর নির্দেশিকা (অতিরিক্ত)",
              _make_p33_cont(), is_cont=True)

    # =========================================================================
    # PAGE 34: GLOSSARY, SCIENTIFIC LIMITATIONS, CONSENT, AUTHENTICITY & SIGN-OFF
    # =========================================================================
    def render_p34(page_num: int, total_pages: int) -> str:
        seal = render_static_illustration(
            "completion_signoff.svg",
            alt="TeacherMitra Verified Report Seal",
            style="width:52mm; height:auto;",
            is_bn=is_bn,
        )
        consent_by = getattr(assessment, "consent_recorded_by", None)
        consent_by_name = html_lib.escape((consent_by.name or consent_by.email) if consent_by else ctx["assessor_name"])
        centre_code = html_lib.escape(assessment.centre.code if assessment.centre else "TM-CENTRE")

        gloss_items = (
            [
                ("আর্চ / লুপ / হোর্ল", "আঙুলের ঘর্ষণ রেখার ৩টি প্রধান শারীরবৃত্তীয় ধরন (০, ১ ও ≥২টি ডেল্টা)।"),
                ("সক্রিয় পুনরাবৃত্তি", "বই বন্ধ করে স্মৃতি থেকে মূল ধারণা বের করার প্রমাণিত অধ্যয়ন কৌশল।"),
                ("ব্যবধানভিত্তিক রিভিশন", "১ম, ৩য়, ৭ম ও ২১তম দিনে পরিকল্পিত বিরতিতে পুনরালোচনা।"),
                ("কর্নেল নোট ও SWOT", "সুশৃঙ্খল ৩-অংশের নোট পদ্ধতি এবং উৎস-সংযুক্ত শক্তি/সুযোগ প্রতিফলন।"),
            ]
            if is_bn
            else [
                ("Arch / Loop / Whorl", "Three primary anatomical ridge families (0, 1, and >=2 delta landmarks)."),
                ("Active Recall", "Retrieving key ideas from memory without looking at the textbook."),
                ("Spaced Repetition", "Reviewing chapters at expanding intervals (Days 1, 3, 7, 21) for retention."),
                ("Cornell Notes & SWOT", "Structured 3-zone study notes and source-attributed strengths/growth matrix."),
            ]
        )
        g_rows = "".join(f"<tr><td style='width:30%;'><strong>{k}</strong></td><td>{v}</td></tr>" for k, v in gloss_items)

        return f"""
        <div class="v3-page v34-page" id="v34-page-{page_num:02d}" data-section-id="SEC-34" data-canonical-page="34">
            <div class="v3-main">
                {make_header('শব্দকোষ, সীমাবদ্ধতা, সম্মতি ও স্বাক্ষর' if is_bn else 'GLOSSARY, LIMITATIONS, CONSENT & SIGN-OFF')}
                <div class="sec-tag">{render_static_icon('shield_check.svg', size_mm=4.2)} {'পর্ব ৬ • শব্দকোষ, বৈজ্ঞানিক সীমাবদ্ধতা, সম্মতি ও স্বাক্ষর' if is_bn else 'PART VI • GLOSSARY, LIMITATIONS, CONSENT, AUTHENTICITY & SIGN-OFF'}</div>
                <h1 class="page-h1">{'শব্দকোষ, বৈজ্ঞানিক সীমাবদ্ধতা, সম্মতি ও আনুষ্ঠানিক স্বাক্ষর' if is_bn else 'Glossary, Scientific Limitations, Consent, Authenticity & Sign-Off'}</h1>

                <div class="v34-split-banner" style="margin-bottom:2.2mm;">
                    <div style="flex:1;">
                        <h2 class="sub-h2" style="margin-top:0;">{'১. সংক্ষিপ্ত দ্বিভাষিক শব্দকোষ' if is_bn else '1. Quick Bilingual Glossary'}</h2>
                        <table class="v3-table v3-table-compact" style="margin-bottom:0; font-size:8.4pt;"><tbody>{g_rows}</tbody></table>
                    </div>
                    <div style="flex:0 0 54mm; display:flex; align-items:center; justify-content:center;">{seal}</div>
                </div>

                <h2 class="sub-h2">{'২. বৈজ্ঞানিক সীমাবদ্ধতা ও সত্যতা যাচাই (Limitations & Authenticity)' if is_bn else '2. Scientific Limitations & Authenticity Verification'}</h2>
                <div class="scope-card" style="padding:2.2mm 3.2mm; margin-bottom:2.2mm; font-size:8.5pt;">
                    {'&bull; <strong>সীমাবদ্ধতা:</strong> এই প্রতিবেদনটি অ-চিকিৎসা, অ-ক্লিনিক্যাল এবং কোনো আইকিউ পরীক্ষা নয়। আঙুলের ছাপ কেবল শারীরিক রূপতত্ত্ব এবং কখনোই শিক্ষামূলক ক্ষমতা নির্ধারণে ব্যবহৃত হয় না।<br/>'
                     '&bull; <strong>সত্যতা যাচাই:</strong> রেফারেন্স <strong>' + ctx['student_ref'] + '</strong> (সংশোধন ' + fmt_num(ctx['report_version']) + ') সংশ্লিষ্ট কেন্দ্র (' + ctx['centre_name'] + ', ' + centre_code + ') থেকে যাচাইযোগ্য। এতে কোনো স্বয়ংক্রিয় QR বা ই-স্বাক্ষর সার্টিফিকেট নেই।'
                     if is_bn else
                     f'&bull; <strong>Limitations:</strong> Non-medical, non-clinical educational guidance; not an IQ test. Fingerprint patterns document anatomy only and never predict academic ability or career destiny.<br/>'
                     f'&bull; <strong>Authenticity:</strong> Confirm Record Reference <strong>{ctx["student_ref"]}</strong> (Rev {ctx["report_version"]}) directly with {ctx["centre_name"]} ({centre_code}). No external QR verification or e-signature certificate is claimed.'}
                </div>

                <h2 class="sub-h2">{'৩. বায়োমেট্রিক সম্মতি ও সংস্করণ অডিট' if is_bn else '3. Consent Audit & Version Provenance'}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:2.4mm; font-size:8.4pt;">
                    <tbody>
                        <tr><td style="width:28%;"><strong>{'সম্মতি স্থিতি' if is_bn else 'Biometric Consent'}</strong></td><td>{ctx['consent_badge']} &bull; {ctx['consent_timestamp_str']} &bull; {'নথিভুক্তকারী:' if is_bn else 'By:'} {consent_by_name}</td></tr>
                        <tr><td><strong>{'সংস্করণ ও স্কিমা' if is_bn else 'Schema & Template'}</strong></td><td>{ctx['schema_template_label']} &bull; {ctx['work_package_edition']} &bull; {'ভাষা:' if is_bn else 'Lang:'} {'বাংলা' if is_bn else 'English'}</td></tr>
                    </tbody>
                </table>

                <div class="exec-grid-2x2" style="gap:3mm; margin-bottom:2.2mm;">
                    <div class="exec-card" style="padding:2.8mm 3.4mm;">
                        <div class="exec-card-hdr">{'কাউন্সেলর / মূল্যায়নকারী স্বাক্ষর' if is_bn else 'Certified Counsellor Sign-Off'}</div>
                        <div style="font-size:8.5pt; color:#334155; margin-bottom:7.5mm;"><strong>{ctx['assessor_name']}</strong> &bull; {ctx['centre_name']}</div>
                        <div style="border-top:1px solid #64748b; padding-top:0.8mm; font-size:8.1pt; color:#475569; display:flex; justify-content:space-between;">
                            <span>{'স্বাক্ষর' if is_bn else 'Signature'}</span><span>{'তারিখ: ____/____/______' if is_bn else 'Date: ____/____/______'}</span>
                        </div>
                    </div>
                    <div class="exec-card" style="padding:2.8mm 3.4mm;">
                        <div class="exec-card-hdr">{'অভিভাবক প্রাপ্তি স্বীকার' if is_bn else 'Parent / Guardian Acknowledgment'}</div>
                        <div style="font-size:8.5pt; color:#334155; margin-bottom:7.5mm;"><strong>{ctx['guardian_name']}</strong> ({ctx['guardian_rel']})</div>
                        <div style="border-top:1px solid #64748b; padding-top:0.8mm; font-size:8.1pt; color:#475569; display:flex; justify-content:space-between;">
                            <span>{'স্বাক্ষর' if is_bn else 'Signature'}</span><span>{'তারিখ: ____/____/______' if is_bn else 'Date: ____/____/______'}</span>
                        </div>
                    </div>
                </div>

                <div class="provenance-strip" style="margin-bottom:0; font-size:8.2pt;">
                    <strong>{html_lib.escape(brand['name'])}</strong> &bull; {html_lib.escape(brand['website'])} &bull; {html_lib.escape(brand['email'])} &bull; {html_lib.escape(brand['phone'])}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    _desc("SEC-34", 34, 6, "34", "৩৪",
          "Glossary, Limitations, Consent & Sign-Off", "শব্দকোষ, সীমাবদ্ধতা, সম্মতি ও স্বাক্ষর",
          "34. Glossary, Limitations, Consent & Sign-Off", "৩৪. শব্দকোষ, সীমাবদ্ধতা, সম্মতি ও স্বাক্ষর", render_p34)

    return descriptors
