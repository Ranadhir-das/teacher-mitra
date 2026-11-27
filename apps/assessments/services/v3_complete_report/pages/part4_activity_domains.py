"""
TeacherMitra V3 Complete Report — Part IV: Eight Educational Activity-Interest
Domain Profiles & Extracurricular Exploration (Work Package P3-B)
==============================================================================
Implements Canonical Pages 16–21 of the V3 Complete Report architecture:
  - Canonical Page 16 (SEC-13A): Eight-Domain Interest Overview (8-Axis Polar Radar,
    8 Horizontal Interest Bars, Provenance, Formula & Practical 8-Domain Summary)
  - Canonical Page 17 (SEC-13B): Activity Profiles 1 & 2 (Linguistic-Verbal & Logical-Mathematical)
  - Canonical Page 18 (SEC-13C): Activity Profiles 3 & 4 (Visual-Spatial & Bodily-Kinesthetic)
  - Canonical Page 19 (SEC-13D): Activity Profiles 5 & 6 (Musical-Rhythmic & Interpersonal)
  - Canonical Page 20 (SEC-13E): Activity Profiles 7 & 8 (Intrapersonal & Naturalistic)
  - Canonical Page 21 (SEC-14): Extracurricular Exploration (Student-Reported Hobbies vs.
    4-Quadrant Enrichment Matrix & Weekly Exploration Guide, + adaptive continuation for long text)

ADAPTIVE PENDING-STATE PRESENTATION (Step 5):
When the Multiple Intelligences survey is UNASSESSED or DRAFT and no hobbies/interests
have been recorded (and `concise_pending_mode=True`, the default), Part IV automatically
consolidates into 2 high-clarity pages (`SEC-13A` Consolidated 8-Domain Educational Guide
+ `SEC-14` Extracurricular Framework) rather than generating 6 pages of empty charts.
When `COMPLETED`, `PARTIAL`, or `concise_pending_mode=False`, all 6 canonical pages render.
"""

import html as html_lib
from typing import Any, Callable, Dict, List, Optional

from apps.assessments.services.questionnaire_scoring import SCORING_RULES_VERSION
from apps.assessments.services.v3_complete_report.context_builder import (
    format_user_text,
)
from apps.assessments.services.v3_complete_report.copy_en import (
    ACTIVITY_DOMAINS_EN,
)
from apps.assessments.services.v3_complete_report.copy_bn import (
    ACTIVITY_DOMAINS_BN,
)
from apps.assessments.services.v3_complete_report.illustrations import (
    _svg_mi_polar_radar,
    _svg_activity_domain_header_badge,
    _svg_extracurricular_enrichment_matrix,
)


ORDERED_DOMAIN_KEYS = [
    "linguistic",
    "logical_mathematical",
    "visual_spatial",
    "bodily_kinesthetic",
    "musical",
    "interpersonal",
    "intrapersonal",
    "naturalistic",
]


def build_part4_activity_domains_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Returns ordered PageDescriptor dicts for Work Package P3-B (Part IV: Canonical Pages 16–21).
    Calculates physical page numbers dynamically from assembled descriptors.
    """
    is_bn = ctx["is_bn"]
    c = ctx["c"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]
    mi_data = ctx["mi_data"]
    mi_status = mi_data.get("status", "UNASSESSED")
    mi_domains_scored = mi_data.get("domains", {}) if isinstance(mi_data.get("domains"), dict) else {}
    domain_catalog = ACTIVITY_DOMAINS_BN if is_bn else ACTIVITY_DOMAINS_EN

    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    # Extract Category A Personal Interests (only if not DRAFT)
    pi_raw = (
        (getattr(latest_q, "personal_interests", None) or {})
        if (latest_q is not None and q_status != "DRAFT")
        else {}
    )
    fav_activities_raw = str(pi_raw.get("favorite_activities", "") or "").strip()
    hobbies_raw = str(pi_raw.get("hobbies", "") or "").strip()
    voluntary_raw = str(pi_raw.get("voluntary_topics", "") or "").strip()
    extracurricular_raw = str(pi_raw.get("extracurricular_activities", "") or "").strip()
    fav_subjects_raw = str(pi_raw.get("favorite_subjects", "") or "").strip()

    has_recorded_hobbies = any(
        bool(x) for x in (fav_activities_raw, hobbies_raw, voluntary_raw, extracurricular_raw)
    )

    # Determine whether to use concise 2-page pending mode or full 6-page profile mode
    concise_pending_pref = extra_data.get("concise_pending_mode", True)
    use_concise_pending = (
        bool(concise_pending_pref)
        and mi_status in ("UNASSESSED", "DRAFT")
        and not has_recorded_hobbies
    )

    descriptors: List[Dict[str, Any]] = []

    def format_domain_score_badge(d_key: str) -> str:
        scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
        sc = scored.get("score")
        if q_status == "DRAFT":
            lbl = "খসড়া — চূড়ান্ত জমা অপেক্ষমান" if is_bn else "DRAFT — Awaiting Final Submission"
            return f'<span class="pill pill-slate">{lbl}</span>'
        if sc is None:
            lbl = "অপেক্ষমান (Unreported)" if is_bn else "Pending / Unreported"
            return f'<span class="pill pill-muted">{lbl}</span>'
        sc_f = float(sc)
        sc_str = fmt_num(f"{sc_f:.1f}%") if (sc_f % 1.0 != 0) else fmt_num(f"{sc_f:.0f}%")
        if sc_f >= 75.0:
            band = "উচ্চ নথিবদ্ধ আগ্রহ (High Reported Interest)" if is_bn else "High Reported Interest"
            return f'<span class="pill pill-green">{sc_str} &bull; {band}</span>'
        if sc_f >= 50.0:
            band = "মাঝারি নথিবদ্ধ আগ্রহ (Moderate Reported Interest)" if is_bn else "Moderate Reported Interest"
            return f'<span class="pill pill-blue">{sc_str} &bull; {band}</span>'
        if sc_f > 0.0:
            band = "অন্বেষণমূলক আগ্রহ (Exploratory Interest)" if is_bn else "Exploratory Reported Interest"
            return f'<span class="pill pill-amber">{sc_str} &bull; {band}</span>'
        band = "বৈধ শূন্য আগ্রহ (Zero Recorded)" if is_bn else "Zero Recorded (0.0%)"
        return f'<span class="pill pill-slate">{fmt_num("0.0%")} &bull; {band}</span>'

    def build_domain_personalized_interpretation(d_key: str, meta: Dict[str, Any]) -> str:
        scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
        sc = scored.get("score")
        src_lbl = (
            "তথ্যের উৎস: শিক্ষার্থীর স্ব-প্রতিবেদন (বহুমুখী কার্যক্রমের আগ্রহ জরিপ, স্কোরিং v১.০)"
            if is_bn
            else "Evidence Source: Student Self-Report (Activity-Interest Survey, Scoring v1.0)"
        )
        if q_status == "DRAFT":
            msg = (
                "প্রশ্নপত্রটি বর্তমানে খসড়া (DRAFT) অবস্থায় রয়েছে। চূড়ান্তভাবে জমা দেওয়ার পর এখানে শিক্ষার্থীর ব্যক্তিগতকৃত আগ্রহের বিশ্লেষণ প্রদর্শিত হবে। নিচে সাধারণ শিক্ষামূলক নির্দেশিকা দেওয়া হলো।"
                if is_bn
                else "Questionnaire is currently in DRAFT state. Finalize submission to display personalized interest interpretation. Generic educational guidance is shown below."
            )
            return f"<strong>{msg}</strong>"
        if sc is None:
            msg = (
                "এই ক্ষেত্রের প্রশ্নটি এখনো উত্তর দেওয়া হয়নি (Pending / Unreported)। কোনো কাল্পনিক স্কোর তৈরি করা হয়নি; নিচে অভিভাবক ও শিক্ষকদের জন্য সাধারণ শিক্ষামূলক কার্যক্রমের উদাহরণ দেওয়া হলো।"
                if is_bn
                else "No rating recorded for this domain yet (Pending / Unreported). Zero fabricated fallback scores are generated; general educational activity examples are provided below."
            )
            return f"<strong>{msg}</strong>"
        sc_f = float(sc)
        if sc_f >= 75.0:
            interp = meta["high_interp"]
        elif sc_f >= 50.0:
            interp = meta["mod_interp"]
        elif sc_f > 0.0:
            interp = meta["low_interp"]
        else:
            interp = meta["zero_interp"]
        return f"<strong>{interp}</strong> <span style='color:#0f766e; font-size:8.1pt;'>({src_lbl})</span>"

    # =========================================================================
    # CANONICAL PAGE 16 (SEC-13A + SEC-13A-CONT-1): EIGHT-DOMAIN OVERVIEW
    # =========================================================================
    def _build_bars_grid_html() -> str:
        bars_html = ""
        for d_key in ORDERED_DOMAIN_KEYS:
            meta = domain_catalog[d_key]
            scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
            sc = scored.get("score") if q_status != "DRAFT" else None
            if sc is not None:
                sc_f = max(0.0, min(100.0, float(sc)))
                w_pct = sc_f
                val_txt = fmt_num(f"{sc_f:.0f}%") if (sc_f % 1.0 == 0 and sc_f > 0) else fmt_num(f"{sc_f:.1f}%")
                bar_color = meta["color"]
            else:
                w_pct = 0.0
                val_txt = "খসড়া" if (is_bn and q_status == "DRAFT") else (
                    "DRAFT" if q_status == "DRAFT" else ("অপেক্ষমান" if is_bn else "Pending")
                )
                bar_color = "#cbd5e1"

            bars_html += f"""
            <div class="p3b-bar-row">
                <div class="p3b-bar-lbl">{meta['number'] if not is_bn else fmt_num(meta['number'])}. {html_lib.escape(meta['name'])}</div>
                <div class="p3b-bar-track">
                    <div class="p3b-bar-fill" style="width:{w_pct:.1f}%; background:{bar_color};"></div>
                </div>
                <div class="p3b-bar-val">{val_txt}</div>
            </div>
            """
        return bars_html

    def _build_summary_rows_html() -> str:
        summary_rows_html = ""
        for d_key in ORDERED_DOMAIN_KEYS:
            meta = domain_catalog[d_key]
            scored = mi_domains_scored.get(d_key) if isinstance(mi_domains_scored.get(d_key), dict) else {}
            sc = scored.get("score") if q_status != "DRAFT" else None
            if sc is not None:
                sc_f = float(sc)
                if sc_f >= 75.0:
                    band_lbl = "উচ্চ নথিবদ্ধ আগ্রহ" if is_bn else "High Reported Interest"
                elif sc_f >= 50.0:
                    band_lbl = "মাঝারি নথিবদ্ধ আগ্রহ" if is_bn else "Moderate Reported Interest"
                elif sc_f > 0.0:
                    band_lbl = "অন্বেষণমূলক আগ্রহ" if is_bn else "Exploratory Interest"
                else:
                    band_lbl = "বৈধ শূন্য (০.০%)" if is_bn else "Zero Recorded (0.0%)"
                state_cell = f"<strong>{fmt_num(f'{sc_f:.1f}%')}</strong><br/><span style='font-size:8pt; color:#334155;'>{band_lbl}</span>"
            else:
                state_cell = (
                    "<span style='color:#64748b;'>খসড়া (DRAFT)</span>"
                    if (is_bn and q_status == "DRAFT")
                    else (
                        "<span style='color:#64748b;'>DRAFT</span>"
                        if q_status == "DRAFT"
                        else ("<span style='color:#64748b;'>অপেক্ষমান (Pending)</span>" if is_bn else "<span style='color:#64748b;'>Pending</span>")
                    )
                )

            summary_rows_html += f"""
            <tr>
                <td><strong>{fmt_num(meta['number'])}. {html_lib.escape(meta['name'])}</strong></td>
                <td>{html_lib.escape(meta.get('short_focus', meta['description']))}</td>
                <td>{html_lib.escape(meta['relevant_subjects'])}</td>
                <td>{state_cell}</td>
            </tr>
            """
        return summary_rows_html

    def render_page_16_overview(page_num: int, total_pages: int) -> str:
        bars_html = _build_bars_grid_html()
        concise_note = ""
        if use_concise_pending:
            concise_note = (
                "<div class='provenance-strip' style='background:#fffbeb; border-left-color:#d97706; color:#92400e; padding:1.2mm 2.4mm; margin-bottom:1.6mm; font-size:8.4pt;'>"
                "<strong>সংক্ষিপ্ত অপেক্ষমান উপস্থাপনা:</strong> ৮টি কার্যক্রমের জরিপ এখনো জমা না দেওয়ায় ৪টি অতিরিক্ত খালি স্কোর পৃষ্ঠার পরিবর্তে পরবর্তী পৃষ্ঠার সারণিতেই ৮টি ক্ষেত্রের সম্পূর্ণ পরিচিতি একত্রে দেওয়া হলো।"
                "</div>"
                if is_bn
                else "<div class='provenance-strip' style='background:#fffbeb; border-left-color:#d97706; color:#92400e; padding:1.2mm 2.4mm; margin-bottom:1.6mm; font-size:8.4pt;'>"
                     "<strong>Concise Pending Mode:</strong> Because the 8-domain activity survey is pending, all 8 domain summaries and school subjects are consolidated on the next page rather than generating 4 extra empty score-card pages."
                     "</div>"
            )

        return f"""
        <div class="v3-page" id="v3-p3b-page-{page_num:02d}" data-section-id="SEC-13A" data-canonical-page="16">
            <div class="v3-main">
                {make_header(c['p16_tag'])}
                <div class="sec-tag">{c['p16_tag']} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১৬' if is_bn else 'CANONICAL PAGE 16'}</div>
                <h1 class="page-h1">{c['p16_title']}</h1>
                <p class="page-lead">{c['p16_lead']}</p>

                <div class="provenance-strip">
                    <strong>{'তথ্যের উৎস ও রূপান্তর সূত্র:' if is_bn else 'Provenance & Normalization Formula:'}</strong>
                    {ctx['q_instrument_label']} &bull; {'উত্তরদাতা:' if is_bn else 'Respondent:'} <strong>{ctx['q_respondent_label']}</strong>
                    &bull; {'স্থিতি:' if is_bn else 'Status:'} {status_pill_html(mi_status)}
                    &bull; {'সূত্র: ০–৫ রেটিং → (r / ৫.০) × ১০০% (v১.০)' if is_bn else f'Formula: 0–5 Rating -> (r / 5.0) * 100% (v{SCORING_RULES_VERSION})'}
                </div>

                {concise_note}

                <h2 class="sub-h2">{c['p16_sub1']}</h2>
                <div class="p3b-radar-showcase">
                    {_svg_mi_polar_radar(mi_domains_scored if q_status != 'DRAFT' else {}, is_bn=is_bn)}
                </div>

                <div class="p3b-bars-grid-2col">
                    {bars_html}
                </div>

                <div class="scope-card" style="padding:1.8mm 2.8mm; margin-bottom:0; font-size:8.5pt;">
                    <div>
                        {'<strong>নন-আইকিউ (Non-IQ) ও অ-অনুমানমূলক সীমানা:</strong> এই ৮টি ক্ষেত্রের ফলাফল শিক্ষার্থীর বর্তমান আগ্রহের স্ব-প্রতিবেদন (যাচাইকৃত প্রতিভা বা বুদ্ধিমত্তা পরীক্ষা নয়)। উচ্চ নথিবদ্ধ আগ্রহ (≥৭৫%), মাঝারি আগ্রহ (৫০–৭৪%), অন্বেষণমূলক আগ্রহ (<৫০%) এবং বৈধ শূন্য (০.০%) কখনোই আঙুলের ছাপ থেকে নির্ধারিত হয় না। বিস্তারিত ৮-ক্ষেত্রের নির্দেশিকা সারণি পরবর্তী পৃষ্ঠায় দেখুন।'
                         if is_bn else
                         '<strong>Non-IQ & Biometric Independence Boundary:</strong> These eight profiles reflect self-reported activity enjoyment today—never verified innate talent, IQ, or fingerprint-derived aptitude. High (>=75%), Moderate (50–74%), Exploratory (<50%), and legitimate Zero (0.0%) ratings come strictly from the questionnaire. See the next page for the 8-domain reference guide.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    def render_page_16b_guide(page_num: int, total_pages: int) -> str:
        summary_rows_html = _build_summary_rows_html()
        cont_tag = f"{c['p16_tag']} ({'নির্দেশিকা সারণি' if is_bn else 'DOMAIN REFERENCE GUIDE'})"
        h1_txt = (
            "৮টি শিক্ষামূলক কার্যক্রমের ক্ষেত্রের ব্যবহারিক পরিচিতি ও বিষয় সংযোগ"
            if is_bn
            else "Practical Reference Guide to the Eight Educational Activity Domains"
        )
        lead_txt = (
            "রাডার চিত্রের প্রতিটি অক্ষের বিস্তারিত শিক্ষামূলক কার্যক্রম, বিদ্যালয় প্রজেক্টের উদাহরণ, সংশ্লিষ্ট বিষয় এবং নথিবদ্ধ আগ্রহের স্তর নিচে স্পষ্ট আকারে উপস্থাপিত হলো।"
            if is_bn
            else "Adjacent reference legend for the 8-axis radar chart: maps each domain axis to enjoyable activities, school project ideas, connected subjects, and reported interest level."
        )
        return f"""
        <div class="v3-page" id="v3-p3b-page-{page_num:02d}" data-section-id="SEC-13A-CONT-1" data-canonical-page="16B">
            <div class="v3-main">
                {make_header(cont_tag)}
                <div class="sec-tag">{cont_tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ১৬-খ' if is_bn else 'CANONICAL PAGE 16B'}</div>
                <h1 class="page-h1">{h1_txt}</h1>
                <p class="page-lead">{lead_txt}</p>

                <h2 class="sub-h2">{c['p16_sub2']}</h2>
                <table class="v3-table p3b-overview-table">
                    <thead>
                        <tr>
                            <th style="width:21%;">{'কার্যক্রমের ক্ষেত্র' if is_bn else 'Activity Domain'}</th>
                            <th style="width:41%;">{'আনন্দদায়ক কার্যক্রম ও বিদ্যালয় প্রজেক্টের উদাহরণ' if is_bn else 'Core Focus, Enjoyable Activities & Project Examples'}</th>
                            <th style="width:22%;">{'সংশ্লিষ্ট বিদ্যালয় বিষয়' if is_bn else 'Connected School Subjects'}</th>
                            <th style="width:16%;">{'নথিবদ্ধ আগ্রহ' if is_bn else 'Reported Interest'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {summary_rows_html}
                    </tbody>
                </table>

                <div class="scope-card" style="padding:2mm 3mm; margin-bottom:0; font-size:8.6pt;">
                    <div>
                        {'<strong>ব্যবহারিক পঠন নির্দেশনা:</strong> নথিবদ্ধ আগ্রহ জরিপের স্কোর উচ্চ বা প্রাথমিক যাই হোক না কেন, শিক্ষার্থী যেকোনো ক্ষেত্রেই নিয়মিত অনুশীলন ও প্রজেক্ট চর্চার মাধ্যমে দক্ষতা গড়ে তুলতে পারে।'
                         if is_bn else
                         '<strong>How to Use This Reference Table:</strong> Reported interest bands indicate what the student currently enjoys doing—not fixed limits. Encourage balanced exploration across high-interest and emerging domains alike.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-13A",
        "canonical_page": "16",
        "part_number": 4,
        "section_number": "১৩-ক" if is_bn else "13A",
        "toc_title": (
            "৮টি শিক্ষামূলক কার্যক্রমের আগ্রহ প্রোফাইল ও পোলার রাডার চিত্র"
            if is_bn
            else "Eight Educational Activity-Interest Domains & Polar Radar Profile"
        ),
        "bookmark_title": (
            "অধ্যায় ১৩-ক: ৮টি কার্যক্রমের আগ্রহ ও রাডার চিত্র"
            if is_bn
            else "Section 13A: Eight Activity-Interest Domains & Polar Radar"
        ),
        "is_continuation": False,
        "render_fn": render_page_16_overview,
    })

    descriptors.append({
        "section_id": "SEC-13A-CONT-1",
        "canonical_page": "16B",
        "part_number": 4,
        "section_number": "১৩-ক২" if is_bn else "13A-2",
        "toc_title": (
            "৮টি শিক্ষামূলক কার্যক্রমের ব্যবহারিক পরিচিতি ও বিষয় সংযোগ সারণি"
            if is_bn
            else "Practical Reference Guide to the Eight Activity Domains & Subjects"
        ),
        "bookmark_title": (
            "অধ্যায় ১৩-ক (নির্দেশিকা): ৮টি ক্ষেত্রের পরিচিতি ও বিষয় সংযোগ"
            if is_bn
            else "Section 13A (Guide): Eight-Domain Reference Table"
        ),
        "is_continuation": True,
        "render_fn": render_page_16b_guide,
    })

    # =========================================================================
    # CANONICAL PAGES 17–20 (SEC-13B TO SEC-13E): TWO-DOMAIN DEEP-DIVE PAGES
    # =========================================================================
    def render_domain_module_html(d_key: str) -> str:
        meta = domain_catalog[d_key]
        badge_svg = _svg_activity_domain_header_badge(d_key, color=meta["color"], tint=meta["tint"])
        score_pill = format_domain_score_badge(d_key)
        interp_html = build_domain_personalized_interpretation(d_key, meta)

        lbl_act = "ক. আনন্দদায়ক শিখন কার্যক্রম:" if is_bn else "A. Enjoyable Learning Activities:"
        lbl_proj = "খ. বিদ্যালয় প্রজেক্টের উদাহরণ:" if is_bn else "B. Student Project Suggestions:"
        lbl_subj = "গ. সংশ্লিষ্ট বিদ্যালয় বিষয়সমূহ:" if is_bn else "C. Connected School Subjects:"
        lbl_skill = "ঘ. দক্ষতা বিকাশের ব্যবহারিক উপায়:" if is_bn else "D. Practical Skill-Building Habit:"
        lbl_tips = "অভিভাবক ও শিক্ষকদের জন্য পরামর্শ:" if is_bn else "Guardian & Teacher Activity Guidance:"

        raw_subjs = [s.strip().rstrip(".।") for s in meta["relevant_subjects"].replace(" ও ", ", ").split(",") if s.strip()]
        subj_chips = "".join(
            f'<span class="p3b-subj-chip">{html_lib.escape(sp)}</span>' for sp in raw_subjs
        )

        return f"""
        <div class="p3b-domain-module" style="border-color:{meta['color']};">
            <div class="p3b-domain-hdr" style="background:{meta['tint']}; border-bottom-color:{meta['color']};">
                <div class="p3b-domain-hdr-left">
                    {badge_svg}
                    <div>
                        <h2 class="p3b-domain-title" style="color:{meta['color']};">{html_lib.escape(meta['title'])}</h2>
                        <div class="p3b-domain-sub">
                            {'ক্ষেত্র কোড:' if is_bn else 'Domain Code:'} <strong>{meta['code']}</strong>
                            &bull; {'তথ্যের প্রকৃতি: স্ব-প্রতিবেদিত আগ্রহ (প্রতিভা পরীক্ষা নয়)' if is_bn else 'Scope: Self-Reported Interest (Not Verified Talent)'}
                        </div>
                    </div>
                </div>
                <div>{score_pill}</div>
            </div>
            <div class="p3b-domain-body">
                <p class="p3b-domain-desc">{html_lib.escape(meta['description'])}</p>
                <div class="p3b-domain-interp">{interp_html}</div>
                <div class="p3b-domain-lines">
                    <div class="p3b-domain-line-row">
                        <span class="p3b-domain-line-lbl">{lbl_act}</span> {html_lib.escape(meta['enjoyable_activities'])}
                    </div>
                    <div class="p3b-domain-line-row">
                        <span class="p3b-domain-line-lbl">{lbl_proj}</span> {html_lib.escape(meta['example_projects'])}
                    </div>
                    <div class="p3b-domain-line-row">
                        <span class="p3b-domain-line-lbl">{lbl_skill}</span> {html_lib.escape(meta['skill_development'])}
                    </div>
                    <div class="p3b-domain-line-row">
                        <span class="p3b-domain-line-lbl">{lbl_subj}</span> {subj_chips}
                    </div>
                </div>
                <div class="p3b-domain-tip-bar">
                    <strong>{lbl_tips}</strong> {html_lib.escape(meta['guardian_teacher_tips'])}
                </div>
            </div>
        </div>
        """

    domain_pair_pages = [
        (
            "SEC-13B",
            "17",
            "১৩-খ" if is_bn else "13B",
            c["p17_tag"],
            c["p17_title"],
            c["p17_lead"],
            ("linguistic", "logical_mathematical"),
            "ভাষাগত-সাহিত্যিক ও যৌক্তিক-গাণিতিক কার্যক্রম প্রোফাইল"
            if is_bn
            else "Activity Profiles 1 & 2: Linguistic-Verbal & Logical-Mathematical",
            "অধ্যায় ১৩-খ: ভাষাগত ও গাণিতিক কার্যক্রম প্রোফাইল"
            if is_bn
            else "Section 13B: Linguistic & Logical-Mathematical Profiles",
        ),
        (
            "SEC-13C",
            "18",
            "১৩-গ" if is_bn else "13C",
            c["p18_tag"],
            c["p18_title"],
            c["p18_lead"],
            ("visual_spatial", "bodily_kinesthetic"),
            "দৃশ্যগত-স্থানিক নকশা ও হাতে-কলমে নির্মাণ কার্যক্রম প্রোফাইল"
            if is_bn
            else "Activity Profiles 3 & 4: Visual-Spatial & Hands-On Maker Activities",
            "অধ্যায় ১৩-গ: দৃশ্যগত ও ব্যবহারিক নির্মাণ প্রোফাইল"
            if is_bn
            else "Section 13C: Visual-Spatial & Hands-On Maker Profiles",
        ),
        (
            "SEC-13D",
            "19",
            "১৩-ঘ" if is_bn else "13D",
            c["p19_tag"],
            c["p19_title"],
            c["p19_lead"],
            ("musical", "interpersonal"),
            "সঙ্গীত-ছন্দময় ও আন্তঃব্যক্তিক দলগত সহযোগিতা প্রোফাইল"
            if is_bn
            else "Activity Profiles 5 & 6: Musical-Rhythmic & Interpersonal Collaboration",
            "অধ্যায় ১৩-ঘ: সঙ্গীত ও আন্তঃব্যক্তিক সহযোগিতা প্রোফাইল"
            if is_bn
            else "Section 13D: Musical-Rhythmic & Interpersonal Profiles",
        ),
        (
            "SEC-13E",
            "20",
            "১৩-ঙ" if is_bn else "13E",
            c["p20_tag"],
            c["p20_title"],
            c["p20_lead"],
            ("intrapersonal", "naturalistic"),
            "আত্ম-মননশীল পরিকল্পনা ও প্রকৃতি-পরিবেশ অনুসন্ধান প্রোফাইল"
            if is_bn
            else "Activity Profiles 7 & 8: Intrapersonal Reflection & Naturalistic Inquiry",
            "অধ্যায় ১৩-ঙ: আত্ম-মননশীল ও প্রকৃতি অনুসন্ধান প্রোফাইল"
            if is_bn
            else "Section 13E: Intrapersonal & Naturalistic Profiles",
        ),
    ]

    if not use_concise_pending:
        for (
            sec_id,
            can_pg,
            sec_num,
            p_tag,
            p_title,
            p_lead,
            pair_keys,
            toc_t,
            bm_t,
        ) in domain_pair_pages:
            def make_pair_renderer(
                s_id: str,
                c_pg: str,
                tag_s: str,
                title_s: str,
                lead_s: str,
                dk1: str,
                dk2: str,
            ) -> Callable[[int, int], str]:
                def _render_pair(page_num: int, total_pages: int) -> str:
                    mod1 = render_domain_module_html(dk1)
                    mod2 = render_domain_module_html(dk2)
                    can_lbl = f"ক্যানোনিকাল পৃষ্ঠা {fmt_num(c_pg)}" if is_bn else f"CANONICAL PAGE {c_pg}"
                    return f"""
                    <div class="v3-page" id="v3-p3b-page-{page_num:02d}" data-section-id="{s_id}" data-canonical-page="{c_pg}">
                        <div class="v3-main">
                            {make_header(tag_s)}
                            <div class="sec-tag">{tag_s} &bull; {can_lbl}</div>
                            <h1 class="page-h1">{title_s}</h1>
                            <p class="page-lead">{lead_s}</p>
                            {mod1}
                            {mod2}
                        </div>
                        {make_footer(page_num, total_pages)}
                    </div>
                    """
                return _render_pair

            descriptors.append({
                "section_id": sec_id,
                "canonical_page": can_pg,
                "part_number": 4,
                "section_number": sec_num,
                "toc_title": toc_t,
                "bookmark_title": bm_t,
                "is_continuation": False,
                "render_fn": make_pair_renderer(
                    sec_id, can_pg, p_tag, p_title, p_lead, pair_keys[0], pair_keys[1]
                ),
            })

    # =========================================================================
    # CANONICAL PAGE 21 (SEC-14): EXTRACURRICULAR EXPLORATION & ENRICHMENT
    # =========================================================================
    def format_interest_field(raw_val: str, field_key: str) -> str:
        if q_status == "DRAFT":
            return (
                "<span style='color:#64748b; font-style:italic;'>প্রশ্নপত্র খসড়া (DRAFT) অবস্থায় রয়েছে — চূড়ান্ত জমা অপেক্ষমান</span>"
                if is_bn
                else "<span style='color:#64748b; font-style:italic;'>Questionnaire is in DRAFT status — awaiting final submission</span>"
            )
        if not raw_val:
            return (
                "<span style='color:#64748b; font-style:italic;'>নথিভুক্ত করা হয়নি (ইনটেক অপেক্ষমান)</span>"
                if is_bn
                else "<span style='color:#64748b; font-style:italic;'>Not recorded yet (awaiting student intake)</span>"
            )
        return format_user_text(
            raw_val,
            is_bn=is_bn,
            approved_map=approved_translations,
            lookup_keys=(field_key, raw_val),
            field_name=field_key,
        )

    # Check if very long user-entered extracurricular text requires a continuation page
    combined_hobby_len = (
        len(fav_activities_raw)
        + len(hobbies_raw)
        + len(voluntary_raw)
        + len(extracurricular_raw)
    )
    needs_extra_cont = (q_status != "DRAFT") and (combined_hobby_len > 650)

    def render_page_21_extracurricular(page_num: int, total_pages: int) -> str:
        # Truncate per-cell preview on Page 21 only if continuation page will carry the full text
        def cell_preview(raw_s: str, f_key: str) -> str:
            if needs_extra_cont and len(raw_s) > 85:
                short_s = raw_s[:82].rstrip() + "..."
                return format_interest_field(short_s, f_key)
            return format_interest_field(raw_s, f_key)

        rec_state_pill = (
            status_pill_html("COMPLETED")
            if has_recorded_hobbies
            else status_pill_html("DRAFT" if q_status == "DRAFT" else "UNASSESSED")
        )

        cont_banner = ""
        if needs_extra_cont:
            cont_banner = (
                "<div style='font-size:8.3pt; color:#0f766e; font-weight:bold; margin-bottom:1.5mm;'>"
                "+ শিক্ষার্থীর বিস্তারিত সহপাঠ্যক্রমিক বিবরণ পরবর্তী ক্রমশ পৃষ্ঠায় সম্পূর্ণভাবে প্রদর্শিত হয়েছে।"
                "</div>"
                if is_bn
                else "<div style='font-size:8.3pt; color:#0f766e; font-weight:bold; margin-bottom:1.5mm;'>"
                     "+ Extended student-authored extracurricular & hobby narratives continue in full on the next page."
                     "</div>"
            )

        return f"""
        <div class="v3-page" id="v3-p3b-page-{page_num:02d}" data-section-id="SEC-14" data-canonical-page="21">
            <div class="v3-main">
                {make_header(c['p21_tag'])}
                <div class="sec-tag">{c['p21_tag']} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২১' if is_bn else 'CANONICAL PAGE 21'}</div>
                <h1 class="page-h1">{c['p21_title']}</h1>
                <p class="page-lead" style="margin-bottom:1.8mm;">{c['p21_lead']}</p>

                <h2 class="sub-h2" style="margin:1.4mm 0 1.2mm 0;">{c['p21_sub1']}</h2>
                <div class="p3b-recorded-box">
                    <div style="font-size:8.4pt; color:#1e3a8a; margin-bottom:1.4mm;">
                        <strong>{'নথিবদ্ধ তথ্যের উৎস (Category A — Personal Interests):' if is_bn else 'Recorded Evidence Provenance (Category A — Personal Interests):'}</strong>
                        {ctx['q_instrument_label']} &bull; {'উত্তরদাতা:' if is_bn else 'Respondent:'} <strong>{ctx['q_respondent_label']}</strong>
                        &bull; {rec_state_pill}
                    </div>
                    <div class="p3b-recorded-grid">
                        <div class="p3b-recorded-item">
                            <div class="p3b-recorded-item-hdr">
                                <span>{'১. প্রিয় কার্যক্রম (Favorite Activities)' if is_bn else '1. Favorite Activities'}</span>
                                <span class="pill pill-blue">{'শিক্ষার্থীর তথ্য' if is_bn else 'Recorded Input'}</span>
                            </div>
                            <div>{cell_preview(fav_activities_raw, 'favorite_activities')}</div>
                        </div>
                        <div class="p3b-recorded-item">
                            <div class="p3b-recorded-item-hdr">
                                <span>{'২. শখ ও ব্যক্তিগত আগ্রহ (Hobbies)' if is_bn else '2. Hobbies & Personal Interests'}</span>
                                <span class="pill pill-blue">{'শিক্ষার্থীর তথ্য' if is_bn else 'Recorded Input'}</span>
                            </div>
                            <div>{cell_preview(hobbies_raw, 'hobbies')}</div>
                        </div>
                        <div class="p3b-recorded-item">
                            <div class="p3b-recorded-item-hdr">
                                <span>{'৩. স্ব-প্রণোদিত অন্বেষণ (Voluntary Topics)' if is_bn else '3. Topics Explored Voluntarily'}</span>
                                <span class="pill pill-blue">{'শিক্ষার্থীর তথ্য' if is_bn else 'Recorded Input'}</span>
                            </div>
                            <div>{cell_preview(voluntary_raw, 'voluntary_topics')}</div>
                        </div>
                        <div class="p3b-recorded-item">
                            <div class="p3b-recorded-item-hdr">
                                <span>{'৪. সহপাঠ্যক্রমিক ক্লাব (Extracurriculars)' if is_bn else '4. Preferred Extracurricular Clubs'}</span>
                                <span class="pill pill-blue">{'শিক্ষার্থীর তথ্য' if is_bn else 'Recorded Input'}</span>
                            </div>
                            <div>{cell_preview(extracurricular_raw, 'extracurricular_activities')}</div>
                        </div>
                    </div>
                </div>
                {cont_banner}

                <h2 class="sub-h2" style="margin:1.4mm 0 1.2mm 0;">{c['p21_sub2']}</h2>
                {_svg_extracurricular_enrichment_matrix(is_bn=is_bn)}

                <h2 class="sub-h2" style="margin:1.4mm 0 1.2mm 0;">{c['p21_sub3']}</h2>
                <div class="p3b-routine-list">
                    <div class="p3b-routine-strip">
                        <div>
                            <strong style="color:#0f172a;">{'সপ্তাহান্তের মেকার সেশন (৬০ মিনিট):' if is_bn else 'Weekend Maker Block (60 Min):'}</strong>
                            {'হাতে-কলমে একটি বিজ্ঞান মডেল, কোডিং গেম, চারুকলা পোস্টার বা হার্বেরিয়াম নোটবুক তৈরি করা।' if is_bn else 'Build a small hands-on science model, Scratch/Python project, visual Mind-Map poster, or botany log.'}
                        </div>
                        <span class="pill pill-slate" style="flex-shrink:0;">{'সাধারণ শিক্ষামূলক উদাহরণ' if is_bn else 'Generic Educational Example'}</span>
                    </div>
                    <div class="p3b-routine-strip">
                        <div>
                            <strong style="color:#0f172a;">{'সহপাঠী ক্লাব ও পাঠচক্র (সাপ্তাহিক):' if is_bn else 'Peer Club / Reading Pod (Weekly):'}</strong>
                            {'স্কুল বিজ্ঞান ক্লাব, বিতর্ক দল, দাবা সার্কেল বা বই পাঠচক্রে অংশ নিয়ে বন্ধুদের সাথে ধারণা বিনিময়।' if is_bn else 'Join a school science club, debate circle, chess group, or reading pod to share ideas with peers.'}
                        </div>
                        <span class="pill pill-slate" style="flex-shrink:0;">{'সাধারণ শিক্ষামূলক উদাহরণ' if is_bn else 'Generic Educational Example'}</span>
                    </div>
                    <div class="p3b-routine-strip">
                        <div>
                            <strong style="color:#0f172a;">{'দৈনিক ক্রীড়া ও প্রকৃতি বিরতি (৩০ মিনিট):' if is_bn else 'Daily Movement & Outdoors (30 Min):'}</strong>
                            {'বিক্ষেপহীন অধ্যয়নের পর আউটডোর খেলাধুলা, বাগান পর্যবেক্ষণ বা সঙ্গীত চর্চার মাধ্যমে মানসিক সতেজতা।' if is_bn else 'Balance desk study with outdoor athletics, nature observation, or music to refresh focus.'}
                        </div>
                        <span class="pill pill-slate" style="flex-shrink:0;">{'সাধারণ শিক্ষামূলক উদাহরণ' if is_bn else 'Generic Educational Example'}</span>
                    </div>
                </div>

                <div class="scope-card" style="padding:1.8mm 2.8mm; margin-bottom:0; font-size:8.5pt;">
                    <div>
                        {"<strong>নথিবদ্ধ তথ্য বনাম শিক্ষামূলক উদাহরণের পার্থক্য:</strong> উপরের নীল বর্ডারযুক্ত অংশে কেবল শিক্ষার্থীর নিজস্ব প্রশ্নপত্রের উত্তর প্রদর্শিত হয়েছে। নিচের চার-স্তরীয় ম্যাট্রিক্স ও সাপ্তাহিক রুটিনগুলো সকল শিক্ষার্থীর সুষম বিকাশের জন্য সাধারণ শিক্ষামূলক প্রস্তাবনা—এগুলোকে কখনোই যাচাইকৃত জন্মগত প্রতিভা বা বাধ্যতামূলক ভবিষ্যৎ পেশা হিসেবে গণ্য করা যাবে না।"
                         if is_bn else
                         "<strong>Distinction Between Recorded Responses & Generic Suggestions:</strong> Section 1 (blue-bordered cards) displays only the student's recorded questionnaire answers. Sections 2 and 3 provide general educational exploration suggestions—never verified innate talent or deterministic career prescriptions."}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-14",
        "canonical_page": "21",
        "part_number": 4,
        "section_number": "১৪" if is_bn else "14",
        "toc_title": (
            "সহপাঠ্যক্রমিক অন্বেষণ, শিক্ষার্থীর শখ ও চার-স্তরীয় কার্যক্রম ম্যাট্রিক্স"
            if is_bn
            else "Extracurricular Exploration, Student Hobbies & Activity Matrix"
        ),
        "bookmark_title": (
            "অধ্যায় ১৪: সহপাঠ্যক্রমিক অন্বেষণ ও কার্যক্রম ম্যাট্রিক্স"
            if is_bn
            else "Section 14: Extracurricular Exploration & Activity Matrix"
        ),
        "is_continuation": False,
        "render_fn": render_page_21_extracurricular,
    })

    # Adaptive Continuation Page for Section 14 when very long user hobby/extracurricular narratives exist
    if needs_extra_cont:
        def render_page_21_cont(page_num: int, total_pages: int) -> str:
            cont_tag = f"{c['p21_tag']} ({'ক্রমশ' if is_bn else 'CONTINUATION'})"
            cont_title = (
                f"{c['p21_title']} (সম্পূর্ণ নথিবদ্ধ বিবরণ — ক্রমশ)"
                if is_bn
                else f"{c['p21_title']} (Complete Recorded Narrative — Continuation)"
            )
            return f"""
            <div class="v3-page" id="v3-p3b-page-{page_num:02d}" data-section-id="SEC-14-CONT-1" data-canonical-page="21B">
                <div class="v3-main">
                    {make_header(cont_tag)}
                    <div class="sec-tag">{cont_tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২১-খ' if is_bn else 'CANONICAL PAGE 21B'}</div>
                    <h1 class="page-h1">{cont_title}</h1>
                    <p class="page-lead">{c['p21_lead']}</p>

                    <h2 class="sub-h2">{c['p21_sub1']} ({'সম্পূর্ণ বিবরণ' if is_bn else 'Full Verbatim Record'})</h2>
                    <table class="v3-table">
                        <thead>
                            <tr>
                                <th style="width:28%;">{'প্রশ্নপত্রের ক্ষেত্র' if is_bn else 'Questionnaire Dimension'}</th>
                                <th style="width:72%;">{'শিক্ষার্থীর সম্পূর্ণ নথিবদ্ধ উত্তর' if is_bn else 'Complete Student-Reported Narrative'}</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td><strong>{'প্রিয় কার্যক্রম (Favorite Activities)' if is_bn else 'Favorite Activities'}</strong></td>
                                <td>{format_interest_field(fav_activities_raw, 'favorite_activities')}</td>
                            </tr>
                            <tr>
                                <td><strong>{'শখ ও ব্যক্তিগত আগ্রহ (Hobbies)' if is_bn else 'Hobbies & Personal Interests'}</strong></td>
                                <td>{format_interest_field(hobbies_raw, 'hobbies')}</td>
                            </tr>
                            <tr>
                                <td><strong>{'স্ব-প্রণোদিত অন্বেষণ (Voluntary Topics)' if is_bn else 'Topics Explored Voluntarily'}</strong></td>
                                <td>{format_interest_field(voluntary_raw, 'voluntary_topics')}</td>
                            </tr>
                            <tr>
                                <td><strong>{'সহপাঠ্যক্রমিক ক্লাব (Extracurriculars)' if is_bn else 'Preferred Extracurricular Clubs'}</strong></td>
                                <td>{format_interest_field(extracurricular_raw, 'extracurricular_activities')}</td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                {make_footer(page_num, total_pages)}
            </div>
            """

        descriptors.append({
            "section_id": "SEC-14-CONT-1",
            "canonical_page": "21B",
            "part_number": 4,
            "section_number": "১৪-ক্রমশ" if is_bn else "14-C1",
            "toc_title": (
                "সহপাঠ্যক্রমিক অন্বেষণ (ক্রমশ — সম্পূর্ণ নথিবদ্ধ বিবরণ)"
                if is_bn
                else "Extracurricular Exploration (Continuation — Full Recorded Narrative)"
            ),
            "bookmark_title": (
                "অধ্যায় ১৪ (ক্রমশ): সম্পূর্ণ সহপাঠ্যক্রমিক বিবরণ"
                if is_bn
                else "Section 14 (Cont.): Extended Extracurricular Narrative"
            ),
            "is_continuation": True,
            "render_fn": render_page_21_cont,
        })

    return descriptors
