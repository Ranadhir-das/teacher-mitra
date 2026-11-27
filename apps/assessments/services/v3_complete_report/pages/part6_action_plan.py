"""
TeacherMitra V3 Complete Report — Part VI (Action Plan & Stakeholder Guidance)
(Work Package P3-E, Canonical Pages 26–30+)
==============================================================================
Implements Canonical Pages 26–30+ with adaptive continuation:
  - Canonical Page 26 (SEC-18): Evidence-Linked 4-Quadrant Student SWOT Reflection
  - Canonical Page 27 (SEC-19A): 30/90/180-Day Development Plan Architecture & Student Aspirations
  - Canonical Page 28 (+28B.. SEC-19B): Registered Personal Development Goals & Action Steps
    (Adaptive pagination: max 3 goals per page, or 2 per page if long Bengali text > 420 chars)
  - Canonical Page 29 (SEC-20): Parent & Guardian Guidance + Recorded Guardian Observations
  - Canonical Page 30 (+30B.. SEC-21/22): Teacher Guidance, Counsellor Observations & Follow-Up Plan
    (Adaptive continuation when observations/recommendations exceed 1,100 chars)

SECURITY & PRIVACY INVARIANT:
  - Internal staff-only `Assessment.counsellor_notes` is NEVER read or rendered into the PDF.
  - Only externally shareable `Assessment.counsellor_observations`, `Assessment.recommendations`,
    `Assessment.parent_feedback`, `Assessment.follow_up_date`, and Questionnaire Categories F/G are used.
  - Never invents counsellor or teacher observations when fields are blank.
  - Preserves untranslated user-authored text verbatim (tagged `[মূল ইংরেজি নোট]` in BN) unless
    an approved translation exists in `extra_data["approved_goal_translations"]` / `approved_translations`.
"""

import html as html_lib
from typing import Any, Callable, Dict, List

from apps.assessments.services.report_translations import format_localized_date
from apps.assessments.services.v3_complete_report.context_builder import format_user_text
from apps.assessments.services.v3_complete_report.illustrations_p3c_f import (
    _svg_habit_escalation_horizons,
    _svg_parent_five_pillars,
    _svg_swot_quadrant_diagram,
)


def _chunk_text_blocks(text: str, max_chars: int = 1100) -> List[str]:
    """Splits long narrative text cleanly on paragraph/sentence boundaries without clipping."""
    s = str(text or "").strip()
    if not s:
        return []
    if len(s) <= max_chars:
        return [s]
    chunks: List[str] = []
    remaining = s
    while remaining:
        if len(remaining) <= max_chars:
            chunks.append(remaining)
            break
        cut = remaining.rfind("\n", 0, max_chars)
        if cut < max_chars // 2:
            cut = remaining.rfind("।", 0, max_chars)
            if cut != -1:
                cut += 1
        if cut < max_chars // 2:
            cut = remaining.rfind(". ", 0, max_chars)
            if cut != -1:
                cut += 1
        if cut < max_chars // 2:
            cut = remaining.rfind(" ", 0, max_chars)
        if cut <= 0:
            cut = max_chars
        chunks.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    return [c for c in chunks if c]


def build_part6_action_plan_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Builds ordered PageDescriptor dicts for Part VI Action Plan (Canonical Pages 26–30+, P3-E).
    """
    is_bn = ctx["is_bn"]
    lang = ctx["lang"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]

    assessment = ctx["assessment"]
    latest_q = ctx["latest_q"]
    q_status = ctx["q_status"]
    is_draft = q_status == "DRAFT"
    swot_data = ctx["swot_data"]
    all_goals = ctx["all_goals"]
    extra_data = ctx["extra_data"]
    approved_translations = (
        extra_data.get("approved_translations")
        or extra_data.get("approved_goal_translations")
        or {}
    )

    q_career = (getattr(latest_q, "career_exploration", None) or {}) if (latest_q and not is_draft) else {}
    q_parent = (getattr(latest_q, "parent_observations", None) or {}) if (latest_q and not is_draft) else {}
    q_counsellor = (getattr(latest_q, "counsellor_observations", None) or {}) if (latest_q and not is_draft) else {}

    def _fmt_user(raw_val: Any, key_name: str, empty_en: str = "Not recorded yet.", empty_bn: str = "নথিভুক্ত করা হয়নি।") -> str:
        s = str(raw_val or "").strip()
        if not s:
            return f"<span style='color:#64748b; font-style:italic;'>{empty_bn if is_bn else empty_en}</span>"
        return format_user_text(
            s,
            is_bn=is_bn,
            approved_map=approved_translations,
            lookup_keys=(key_name, s),
            field_name=key_name,
        )

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # CANONICAL PAGE 26 (SEC-18): EVIDENCE-LINKED STUDENT SWOT REFLECTION
    # =========================================================================
    def render_page_26_swot(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ১৮ • তথ্যের উৎস-সংযুক্ত শিক্ষামূলক SWOT" if is_bn else "PART VI • SECTION 18 • EVIDENCE-LINKED STUDENT SWOT REFLECTION"
        h1 = "শিক্ষার্থীর শক্তির ক্ষেত্র, উন্নয়নের সুযোগ ও অধ্যয়ন পরিবেশ (SWOT)" if is_bn else "Evidence-Linked Four-Quadrant Educational SWOT Reflection"
        lead = (
            "প্রতিটি SWOT পয়েন্টের পাশে এর সুনির্দিষ্ট তথ্যের উৎস (শিক্ষার্থী, অভিভাবক বা কাউন্সেলর) উল্লেখ করা হয়েছে। কোনো কাল্পনিক বা আঙুলের ছাপভিত্তিক বিশ্লেষণ এখানে নেই।"
            if is_bn
            else "Every SWOT reflection bullet cites its exact evidence source (Student Self-Report, Guardian Observation, or Counsellor Dialogue). No personality traits are auto-labeled as weaknesses."
        )

        def _render_swot_list(items: List[Dict[str, Any]], empty_lbl: str) -> str:
            if is_draft:
                return f"<div style='color:#64748b; font-style:italic;'>{'খসড়া (DRAFT) — চূড়ান্ত জমা অপেক্ষমান' if is_bn else 'DRAFT — suppressed pending final submission'}</div>"
            if not items:
                return f"<div style='color:#64748b; font-style:italic;'>{empty_lbl}</div>"
            out = "<ul style='margin:0; padding-left:4mm;'>"
            for it in items[:4]:
                pt = format_user_text(str(it.get("point", "")), is_bn=is_bn)
                src = html_lib.escape(str(it.get("source", "")))
                out += f"<li style='margin-bottom:0.8mm;'>{pt} <span class='pill pill-slate' style='font-size:7.4pt; padding:0.2mm 1.3mm;'>{src}</span></li>"
            out += "</ul>"
            return out

        swot_st = swot_data.get("status", "UNASSESSED")
        s_html = _render_swot_list(swot_data.get("strengths", []), "অপেক্ষমান" if is_bn else "Pending intake")
        w_html = _render_swot_list(swot_data.get("weaknesses", []), "অপেক্ষমান" if is_bn else "Pending intake")
        o_html = _render_swot_list(swot_data.get("opportunities", []), "অপেক্ষমান" if is_bn else "Pending intake")
        t_html = _render_swot_list(swot_data.get("threats", []), "অপেক্ষমান" if is_bn else "Pending intake")

        return f"""
        <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-18" data-canonical-page="26">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৬' if is_bn else 'CANONICAL PAGE 26'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <div class="provenance-strip">
                    <strong>{'সমন্বিত উৎস:' if is_bn else 'Evidence Synthesis:'}</strong>
                    {'শিক্ষার্থী প্রশ্নপত্র, অভিভাবক ফর্ম ও কাউন্সেলিং পর্যবেক্ষণ' if is_bn else 'Multi-Source Questionnaire, Guardian Intake & Counsellor Dialogue'}
                    &bull; {status_pill_html(swot_st)}
                </div>

                {_svg_swot_quadrant_diagram(is_bn=is_bn)}

                <h2 class="sub-h2">{'তথ্যের উৎস-সংযুক্ত চার-স্তরীয় SWOT সারণি' if is_bn else 'Source-Attributed Four-Quadrant SWOT Matrix'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:50%; background:#15803d;">{'S — শক্তির ক্ষেত্র (Strengths)' if is_bn else 'S — Recorded Strengths'}</th>
                            <th style="width:50%; background:#b45309;">{'W — উন্নয়নের সুযোগ (Growth Areas)' if is_bn else 'W — Growth Areas / Friction'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{s_html}</td>
                            <td>{w_html}</td>
                        </tr>
                    </tbody>
                </table>

                <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                    <thead>
                        <tr>
                            <th style="width:50%; background:#1d4ed8;">{'O — অন্বেষণের সুযোগ (Opportunities)' if is_bn else 'O — Exploration Opportunities'}</th>
                            <th style="width:50%; background:#b91c1c;">{'T — অধ্যয়ন পরিবেশের ঝুঁকি (Study Risks)' if is_bn else 'T — Study Environment Risks'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{o_html}</td>
                            <td>{t_html}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-18",
        "canonical_page": "26",
        "part_number": 6,
        "section_number": "১৮" if is_bn else "18",
        "toc_title": "তথ্যের উৎস-সংযুক্ত শিক্ষামূলক SWOT প্রতিফলন" if is_bn else "Evidence-Linked Four-Quadrant Educational SWOT Reflection",
        "bookmark_title": "অধ্যায় ১৮: শিক্ষামূলক SWOT প্রতিফলন" if is_bn else "Section 18: Evidence-Linked SWOT Reflection",
        "is_continuation": False,
        "render_fn": render_page_26_swot,
    })

    # =========================================================================
    # CANONICAL PAGE 27 (SEC-19A): 30/90/180-DAY ARCHITECTURE & ASPIRATIONS
    # =========================================================================
    def render_page_27_plan_arch(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ১৯-ক • ৩০/৯০/১৮০ দিনের উন্নয়ন পরিকল্পনা কাঠামো" if is_bn else "PART VI • SECTION 19A • 30/90/180-DAY DEVELOPMENT ARCHITECTURE"
        h1 = "পর্যায়ক্রমিক ৩০ / ৯০ / ১৮০ দিনের অভ্যাস ও দক্ষতা বিকাশের কাঠামো" if is_bn else "Progressive 30 / 90 / 180-Day Habit & Skill Development Architecture"
        lead = (
            "দীর্ঘমেয়াদী লক্ষ্যকে তিনটি বাস্তবসম্মত ধাপে ভাগ করে নিয়মিত অভ্যাসে রূপান্তর করার কাঠামো এবং শিক্ষার্থীর নিজের নথিবদ্ধ দক্ষতা-উন্নয়ন লক্ষ্য।"
            if is_bn
            else "Breaks educational growth into three achievable horizons (Foundation, Consolidation, Showcase) paired with the student's recorded skill-development aspirations."
        )

        skills_dev = (
            "<span style='color:#64748b; font-style:italic;'>খসড়া (DRAFT)</span>"
            if (is_bn and is_draft)
            else ("<span style='color:#64748b; font-style:italic;'>DRAFT — suppressed</span>" if is_draft else _fmt_user(q_career.get("skills_to_develop"), "skills_to_develop"))
        )
        stud_goals = (
            "<span style='color:#64748b; font-style:italic;'>খসড়া (DRAFT)</span>"
            if (is_bn and is_draft)
            else ("<span style='color:#64748b; font-style:italic;'>DRAFT — suppressed</span>" if is_draft else _fmt_user(q_counsellor.get("student_goals"), "student_goals"))
        )

        return f"""
        <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-19A" data-canonical-page="27">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৭' if is_bn else 'CANONICAL PAGE 27'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. ৩০ / ৯০ / ১৮০ দিনের অগ্রগতি ধাপসমূহ' if is_bn else '1. Three-Horizon Habit Escalation Architecture'}</h2>
                {_svg_habit_escalation_horizons(is_bn=is_bn)}

                <h2 class="sub-h2">{'২. শিক্ষার্থীর নথিবদ্ধ দক্ষতা ও লক্ষ্যমাত্রা' if is_bn else '2. Recorded Student Aspirations & Skills to Develop'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:34%;">{'তথ্যের ক্ষেত্র ও উৎস' if is_bn else 'Field & Provenance'}</th>
                            <th style="width:66%;">{'নথিবদ্ধ বিবরণ' if is_bn else 'Recorded Entry'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'যে দক্ষতাগুলো গড়তে চায় (Category E)' if is_bn else 'Skills Student Wants to Develop (Cat E)'}</strong></td>
                            <td>{skills_dev}</td>
                        </tr>
                        <tr>
                            <td><strong>{'সেশনে নির্ধারিত শিক্ষার্থীর লক্ষ্য (Category G)' if is_bn else 'Session-Recorded Student Goals (Cat G)'}</strong></td>
                            <td>{stud_goals}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'৩. সাপ্তাহিক অভ্যাস পর্যালোচনা টেমপ্লেট (সাধারণ শিক্ষামূলক সহায়ক)' if is_bn else '3. Weekly Student Habit Check-In Template (Educational Tool)'}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                    <thead>
                        <tr>
                            <th style="width:36%;">{'সাপ্তাহিক অভ্যাস' if is_bn else 'Weekly Habit Checkpoint'}</th>
                            <th style="width:16%;">{'সোম–বুধ' if is_bn else 'Mon–Wed'}</th>
                            <th style="width:16%;">{'বৃহঃ–শনি' if is_bn else 'Thu–Sat'}</th>
                            <th style="width:32%;">{'রবিবার পর্যালোচনা নোট' if is_bn else 'Sunday Reflection Note'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{'৪৫ মিনিট বিক্ষেপহীন অধ্যয়ন ব্লক' if is_bn else '45-Min Distraction-Free Focus Block'}</td>
                            <td>☐ ☐ ☐</td>
                            <td>☐ ☐ ☐</td>
                            <td>{'কতটি ব্লক সম্পন্ন হলো?' if is_bn else 'Blocks completed cleanly:'}</td>
                        </tr>
                        <tr>
                            <td>{'সক্রিয় পুনরাবৃত্তি ও ভুল-বিশ্লেষণ খাতা' if is_bn else 'Active Recall & Error-Reflection Log'}</td>
                            <td>☐ ☐ ☐</td>
                            <td>☐ ☐ ☐</td>
                            <td>{'কোন অধ্যায়টি এখন সহজ লাগছে?' if is_bn else 'Topic mastered this week:'}</td>
                        </tr>
                        <tr>
                            <td>{'সৃজনশীল প্রজেক্ট / সহপাঠ্যক্রমিক অনুশীলন' if is_bn else 'Hands-On Project / Club Exploration'}</td>
                            <td>☐</td>
                            <td>☐</td>
                            <td>{'পরবর্তী সপ্তাহের ক্ষুদ্র ধাপ:' if is_bn else 'Next week mini-milestone:'}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-19A",
        "canonical_page": "27",
        "part_number": 6,
        "section_number": "১৯-ক" if is_bn else "19A",
        "toc_title": "৩০/৯০/১৮০ দিনের উন্নয়ন কাঠামো ও শিক্ষার্থীর দক্ষতা লক্ষ্য" if is_bn else "30/90/180-Day Development Architecture & Habit Tracker",
        "bookmark_title": "অধ্যায় ১৯-ক: ৩০/৯০/১৮০ দিন কাঠামো" if is_bn else "Section 19A: 30/90/180-Day Plan Architecture",
        "is_continuation": False,
        "render_fn": render_page_27_plan_arch,
    })

    # =========================================================================
    # CANONICAL PAGE 28 (+28B.. SEC-19B): REGISTERED PERSONAL DEVELOPMENT GOALS
    # =========================================================================
    def _goal_card_html(g: Any) -> str:
        tf_raw = html_lib.escape(g.get_timeframe_display())
        if is_bn:
            tf_map = {
                "Next 30 Days (Foundation)": "প্রথম ৩০ দিন (ভিত্তি গঠন)",
                "Next 90 Days (Consolidation)": "পরবর্তী ৯০ দিন (দক্ষতা সংহতকরণ)",
                "Next 180 Days (Exploration / Strategic Alignment)": "পরবর্তী ১৮০ দিন (দীর্ঘমেয়াদী অন্বেষণ)",
            }
            tf_lbl = tf_map.get(tf_raw, tf_raw)
        else:
            tf_lbl = tf_raw

        st_raw = getattr(g, "status", "IN_PROGRESS")
        st_map_bn = {
            "NOT_STARTED": "শুরু হয়নি",
            "IN_PROGRESS": "চলমান (In Progress)",
            "COMPLETED": "সম্পন্ন (Completed)",
            "DEFERRED": "স্থগিত (Deferred)",
        }
        st_lbl = st_map_bn.get(st_raw, g.get_status_display()) if is_bn else g.get_status_display()
        st_cls = "pill-green" if st_raw == "COMPLETED" else ("pill-blue" if st_raw == "IN_PROGRESS" else "pill-amber")

        raw_title = str(getattr(g, "goal_title", "") or "")
        raw_why = str(getattr(g, "why_it_matters", "") or "")
        raw_steps = str(getattr(g, "action_steps", "") or "")
        raw_sup = str(getattr(g, "support_needed", "") or "")
        lookup_keys = (str(g.pk), raw_title, str(getattr(g, "timeframe", "")))

        g_title = format_user_text(raw_title, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lookup_keys, field_name="goal_title")
        g_why = format_user_text(raw_why, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lookup_keys, field_name="why_it_matters")
        g_steps = format_user_text(raw_steps, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lookup_keys, field_name="action_steps")
        g_sup = format_user_text(raw_sup, is_bn=is_bn, approved_map=approved_translations, lookup_keys=lookup_keys, field_name="support_needed") if raw_sup else (
            "অভিভাবক ও শিক্ষকের নিয়মিত উৎসাহ" if is_bn else "Regular guardian & teacher check-in"
        )
        t_date = format_localized_date(g.target_date, lang) if getattr(g, "target_date", None) else ""

        return f"""
        <div class="p3b-domain-module" style="border-color:#1d4ed8; margin-bottom:2.4mm;">
            <div class="p3b-domain-hdr" style="background:#eff6ff; border-bottom-color:#93c5fd; padding:1.5mm 2.8mm;">
                <div>
                    <div style="font-size:8.1pt; font-weight:bold; color:#0f766e;">{tf_lbl} &bull; {'লক্ষ্য তারিখ:' if is_bn else 'Target Date:'} {t_date}</div>
                    <h2 class="p3b-domain-title" style="color:#1e3a8a; font-size:10.2pt;">{g_title}</h2>
                </div>
                <div><span class="pill {st_cls}">{html_lib.escape(st_lbl)}</span></div>
            </div>
            <div class="p3b-domain-body" style="padding:1.8mm 2.8mm; font-size:8.6pt;">
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'কেন এটি গুরুত্বপূর্ণ:' if is_bn else 'Why It Matters:'}</span> {g_why}</div>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'কার্যকর পদক্ষেপসমূহ:' if is_bn else 'Concrete Action Steps:'}</span> {g_steps}</div>
                <div class="p3b-domain-line-row"><span class="p3b-domain-line-lbl">{'প্রয়োজনীয় সহায়তা:' if is_bn else 'Support Needed:'}</span> {g_sup}</div>
            </div>
        </div>
        """

    # Adaptive chunking for registered goals (prevent overflow for long Bengali descriptions)
    goal_chunks: List[List[Any]] = []
    if all_goals:
        cur_chunk: List[Any] = []
        cur_weight = 0
        for g in all_goals:
            g_len = (
                len(str(getattr(g, "goal_title", "") or ""))
                + len(str(getattr(g, "why_it_matters", "") or ""))
                + len(str(getattr(g, "action_steps", "") or ""))
                + len(str(getattr(g, "support_needed", "") or ""))
            )
            # Each goal card needs ~1 unit; very long Bengali narratives count as heavier
            if cur_chunk and (len(cur_chunk) >= 3 or (cur_weight + g_len > 1100)):
                goal_chunks.append(cur_chunk)
                cur_chunk = [g]
                cur_weight = g_len
            else:
                cur_chunk.append(g)
                cur_weight += g_len
        if cur_chunk:
            goal_chunks.append(cur_chunk)
    else:
        goal_chunks = [[]]

    for g_idx, g_chunk in enumerate(goal_chunks, start=1):
        is_cont = g_idx > 1

        def make_goals_renderer(chunk_items: List[Any], chunk_num: int, cont_flag: bool) -> Callable[[int, int], str]:
            def _render_goals(page_num: int, total_pages: int) -> str:
                tag = (
                    f"পর্ব ৬ • অধ্যায় ১৯-খ • নিবন্ধিত উন্নয়ন লক্ষ্যমাত্রা{f' (ক্রমশ {fmt_num(chunk_num)})' if cont_flag else ''}"
                    if is_bn
                    else f"PART VI • SECTION 19B • REGISTERED DEVELOPMENT GOALS{f' (CONT. {chunk_num})' if cont_flag else ''}"
                )
                h1 = (
                    f"নিবন্ধিত ৩০ / ৯০ / ১৮০ দিনের ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা{f' (ক্রমশ)' if cont_flag else ''}"
                    if is_bn
                    else f"Registered 30 / 90 / 180-Day Personal Development Milestones{f' (Continued)' if cont_flag else ''}"
                )
                lead = (
                    "এই লক্ষ্যমাত্রাগুলো শিক্ষার্থী, অভিভাবক ও কাউন্সেলরের যৌথ পরিকল্পনায় সংরক্ষিত। ব্যবহারকারীর মূল লেখা অক্ষুণ্ণ রাখা হয়েছে।"
                    if is_bn
                    else "Saved development milestones co-created in the TeacherMitra platform. User-authored text is preserved verbatim unless an approved translation is supplied."
                )
                if chunk_items:
                    cards_html = "".join(_goal_card_html(g) for g in chunk_items)
                else:
                    cards_html = (
                        "<div class='scope-card'>"
                        f"<strong>{'কোনো লক্ষ্যমাত্রা এখনো নিবন্ধিত হয়নি:' if is_bn else 'No Development Goals Registered Yet:'}</strong> "
                        f"{'কাউন্সেলিং সেশনের মাধ্যমে ৩০, ৯০ এবং ১৮০ দিনের বাস্তবসম্মত লক্ষ্যমাত্রা যোগ করা হলে এখানে তা স্বয়ংক্রিয়ভাবে প্রদর্শিত হবে।' if is_bn else 'Once 30, 90, and 180-day personal development goals are saved in the assessment portal, they will appear here with concrete action steps and target dates.'}"
                        "</div>"
                    )
                can_pg = "28" if not cont_flag else f"28-{chr(64 + chunk_num)}"
                return f"""
                <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-19B{f'-CONT-{chunk_num-1}' if cont_flag else ''}" data-canonical-page="{can_pg}">
                    <div class="v3-main">
                        {make_header(tag)}
                        <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ' + fmt_num(can_pg) if is_bn else f'CANONICAL PAGE {can_pg}'}</div>
                        <h1 class="page-h1">{h1}</h1>
                        <p class="page-lead">{lead}</p>
                        {cards_html}
                    </div>
                    {make_footer(page_num, total_pages)}
                </div>
                """
            return _render_goals

        descriptors.append({
            "section_id": f"SEC-19B-CONT-{g_idx - 1}" if is_cont else "SEC-19B",
            "canonical_page": f"28-{chr(64 + g_idx)}" if is_cont else "28",
            "part_number": 6,
            "section_number": (f"১৯-খ{fmt_num(g_idx)}" if is_bn else f"19B-C{g_idx - 1}") if is_cont else ("১৯-খ" if is_bn else "19B"),
            "toc_title": (
                f"নিবন্ধিত ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা{' (ক্রমশ)' if is_cont else ''}"
                if is_bn
                else f"Registered 30/90/180-Day Development Milestones{' (Continued)' if is_cont else ''}"
            ),
            "bookmark_title": (
                f"অধ্যায় ১৯-খ{' (ক্রমশ)' if is_cont else ''}: নিবন্ধিত উন্নয়ন লক্ষ্যমাত্রা"
                if is_bn
                else f"Section 19B{' (Cont.)' if is_cont else ''}: Registered Development Milestones"
            ),
            "is_continuation": is_cont,
            "render_fn": make_goals_renderer(g_chunk, g_idx, is_cont),
        })

    # =========================================================================
    # CANONICAL PAGE 29 (SEC-20): PARENT & GUARDIAN GUIDANCE
    # =========================================================================
    def render_page_29_parent(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ২০ • অভিভাবক নির্দেশিকা ও পর্যবেক্ষণ" if is_bn else "PART VI • SECTION 20 • PARENT & GUARDIAN GUIDANCE"
        h1 = "অভিভাবকের নথিবদ্ধ পর্যবেক্ষণ এবং বাড়িতে সহায়তা নির্দেশিকা" if is_bn else "Parent & Guardian Observations and Home Study Support Playbook"
        lead = (
            "অভিভাবকের নিজস্ব পর্যবেক্ষণগুলোকে কোনো পরিবর্তন না করেই এখানে উপস্থাপন করা হয়েছে, এবং সাথে রয়েছে বাড়ির শান্ত অধ্যয়ন পরিবেশ গঠনের ৫টি ব্যবহারিক স্তম্ভ।"
            if is_bn
            else "Displays recorded guardian observations without fabrication alongside five evidence-based home support pillars for nurturing curiosity and calm study routines."
        )

        p_fields = [
            ("observed_interests", "Observed Interests at Home", "বাড়িতে পরিলক্ষিত আগ্রহ"),
            ("observed_strengths", "Observed Strengths", "অভিভাবকের চোখে শক্তির ক্ষেত্র"),
            ("development_areas", "Areas Needing Support", "সহায়তা প্রয়োজন এমন ক্ষেত্র"),
            ("preferred_support_methods", "Preferred Home Support Methods", "বাড়িতে সহায়তার পদ্ধতি"),
            ("parent_goals", "Guardian Goals for Student", "অভিভাবকের প্রত্যাশা ও লক্ষ্য"),
        ]
        p_rows = ""
        for fk, en_l, bn_l in p_fields:
            if is_draft:
                v_html = "<span style='color:#64748b; font-style:italic;'>খসড়া (DRAFT)</span>" if is_bn else "<span style='color:#64748b; font-style:italic;'>DRAFT — suppressed</span>"
            else:
                v_html = _fmt_user(q_parent.get(fk), fk)
            p_rows += f"<tr><td style='width:34%;'><strong>{bn_l if is_bn else en_l}</strong></td><td style='width:66%;'>{v_html}</td></tr>"

        parent_fb_html = _fmt_user(
            getattr(assessment, "parent_feedback", ""),
            "parent_feedback",
            empty_en="No additional session parent feedback recorded.",
            empty_bn="অতিরিক্ত সেশন অভিভাবক মতামত নথিভুক্ত নেই।",
        )

        return f"""
        <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-20" data-canonical-page="29">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ২৯' if is_bn else 'CANONICAL PAGE 29'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. অভিভাবকের নথিবদ্ধ পর্যবেক্ষণ (Category F ও সেশন মতামত)' if is_bn else '1. Recorded Guardian Observations (Category F & Session Feedback)'}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:34%;">{'পর্যবেক্ষণ ক্ষেত্র' if is_bn else 'Observation Field'}</th>
                            <th style="width:66%;">{'নথিবদ্ধ বিবরণ (অভিভাবক: ' + ctx['guardian_name'] + ')' if is_bn else f"Recorded Entry (Guardian: {ctx['guardian_name']})"}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {p_rows}
                        <tr>
                            <td><strong>{'কাউন্সেলিং সেশনে অভিভাবকের মতামত' if is_bn else 'Counselling Session Parent Feedback'}</strong></td>
                            <td>{parent_fb_html}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. বাড়িতে ইতিবাচক অধ্যয়ন সহায়তার পাঁচটি স্তম্ভ' if is_bn else '2. Five-Pillar Home Support Playbook'} <span class="pill pill-slate">{'সাধারণ শিক্ষামূলক নির্দেশিকা' if is_bn else 'Generic Family Guidance'}</span></h2>
                {_svg_parent_five_pillars(is_bn=is_bn)}

                <div class="scope-card" style="margin-top:2mm; margin-bottom:0;">
                    <div class="scope-card-title">{'অভিভাবকদের জন্য ব্যবহারিক করণীয়' if is_bn else 'Practical Home Support Checklist'}</div>
                    <div>
                        {'• প্রতিদিন নির্দিষ্ট সময়ে শান্ত, আলোকিত ও মোবাইলমুক্ত অধ্যয়ন পরিবেশ নিশ্চিত করুন।<br/>'
                         '• নম্বর বা সহপাঠীদের সাথে তুলনা না করে শিক্ষার্থীর নিয়মিত প্রচেষ্টা ও কৌশলগত উন্নতির প্রশংসা করুন।'
                         if is_bn else
                         '• Protect a predictable, quiet, phone-free study window each evening.<br/>'
                         '• Praise consistent effort, curiosity, and strategy improvement rather than comparing scores with peers or siblings.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-20",
        "canonical_page": "29",
        "part_number": 6,
        "section_number": "২০" if is_bn else "20",
        "toc_title": "অভিভাবকের পর্যবেক্ষণ ও বাড়িতে সহায়তা নির্দেশিকা" if is_bn else "Parent & Guardian Observations and Home Support Guidance",
        "bookmark_title": "অধ্যায় ২০: অভিভাবক নির্দেশিকা" if is_bn else "Section 20: Parent & Guardian Guidance",
        "is_continuation": False,
        "render_fn": render_page_29_parent,
    })

    # =========================================================================
    # CANONICAL PAGE 30 (+30B.. SEC-21/22): TEACHER GUIDANCE, COUNSELLOR
    # OBSERVATIONS & FOLLOW-UP PLANNING (NEVER INCLUDES counsellor_notes!)
    # =========================================================================
    # Assemble externally shareable counsellor observations strictly excluding `assessment.counsellor_notes`
    ext_obs_parts: List[str] = []
    if getattr(assessment, "counsellor_observations", None) and assessment.counsellor_observations.strip():
        ext_obs_parts.append(assessment.counsellor_observations.strip())
    if not is_draft:
        for k in ("interview_notes", "observed_engagement"):
            v = str(q_counsellor.get(k, "") or "").strip()
            if v and v not in ext_obs_parts:
                ext_obs_parts.append(v)
    combined_obs = "\n\n".join(ext_obs_parts)

    ext_rec_parts: List[str] = []
    if getattr(assessment, "recommendations", None) and assessment.recommendations.strip():
        ext_rec_parts.append(assessment.recommendations.strip())
    if not is_draft:
        v_rec = str(q_counsellor.get("recommendations", "") or "").strip()
        if v_rec and v_rec not in ext_rec_parts:
            ext_rec_parts.append(v_rec)
    combined_recs = "\n\n".join(ext_rec_parts)

    follow_up_dt_str = (
        format_localized_date(assessment.follow_up_date, lang)
        if getattr(assessment, "follow_up_date", None)
        else ("নির্ধারিত হয়নি (কাউন্সেলরের সাথে সময় নির্ধারণ করুন)" if is_bn else "Not yet scheduled (coordinate with assessment centre)")
    )
    follow_up_req = (
        str(q_counsellor.get("follow_up_requirements", "") or "").strip()
        if not is_draft
        else ""
    )

    obs_chunks = _chunk_text_blocks(combined_obs, max_chars=950)
    rec_chunks = _chunk_text_blocks(combined_recs, max_chars=950)

    first_obs = obs_chunks[0] if obs_chunks else ""
    extra_obs_chunks = obs_chunks[1:]
    first_rec = rec_chunks[0] if rec_chunks else ""
    extra_rec_chunks = rec_chunks[1:]

    def render_page_30_teacher_counsellor(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ২১ ও ২২ • শিক্ষক নির্দেশিকা, কাউন্সেলর পর্যবেক্ষণ ও ফলো-আপ" if is_bn else "PART VI • SECTIONS 21 & 22 • TEACHER GUIDANCE, COUNSELLOR OBSERVATIONS & FOLLOW-UP"
        h1 = "শ্রেণিকক্ষ শিক্ষক নির্দেশিকা, কাউন্সেলর পর্যবেক্ষণ ও ফলো-আপ পরিকল্পনা" if is_bn else "Teacher Guidance, Counsellor Observations & Follow-Up Plan"
        lead = (
            "শ্রেণিকক্ষে বহু-মাধ্যম শিক্ষণ কৌশল এবং প্রত্যয়িত কাউন্সেলরের আনুষ্ঠানিক পর্যবেক্ষণ ও পরবর্তী ফলো-আপ তারিখ। অভ্যন্তরীণ স্টাফ নোট এই নথি থেকে কঠোরভাবে বাদ রাখা হয়েছে।"
            if is_bn
            else "Practical classroom differentiation tips for teachers alongside formal counsellor observations and follow-up scheduling. Internal staff-only notes are strictly excluded from externally shared PDFs."
        )

        obs_html = (
            format_user_text(first_obs, is_bn=is_bn, approved_map=approved_translations, lookup_keys=("counsellor_observations", first_obs), field_name="counsellor_observations")
            if first_obs
            else ("<span style='color:#64748b; font-style:italic;'>কোনো আনুষ্ঠানিক কাউন্সেলর পর্যবেক্ষণ এখনো নথিভুক্ত হয়নি।</span>" if is_bn else "<span style='color:#64748b; font-style:italic;'>No formal counsellor observations recorded yet.</span>")
        )
        rec_html = (
            format_user_text(first_rec, is_bn=is_bn, approved_map=approved_translations, lookup_keys=("recommendations", first_rec), field_name="recommendations")
            if first_rec
            else ("<span style='color:#64748b; font-style:italic;'>কোনো কাউন্সেলর সুপারিশ এখনো নথিভুক্ত হয়নি।</span>" if is_bn else "<span style='color:#64748b; font-style:italic;'>No formal counsellor recommendations recorded yet.</span>")
        )
        fu_req_html = (
            format_user_text(follow_up_req, is_bn=is_bn, approved_map=approved_translations, lookup_keys=("follow_up_requirements", follow_up_req), field_name="follow_up_requirements")
            if follow_up_req
            else ("৩০ দিন পর লক্ষ্যমাত্রা অগ্রগতি পর্যালোচনা।" if is_bn else "Review 30-day milestone adherence and study routine comfort.")
        )

        cont_hint = ""
        if extra_obs_chunks or extra_rec_chunks:
            cont_hint = (
                "<div style='font-size:8.3pt; color:#0f766e; font-weight:bold; margin-top:1.2mm;'>"
                "+ বিস্তারিত কাউন্সেলর পর্যবেক্ষণ ও সুপারিশ পরবর্তী ক্রমশ পৃষ্ঠায় সম্পূর্ণভাবে প্রদর্শিত হয়েছে।"
                "</div>"
                if is_bn
                else "<div style='font-size:8.3pt; color:#0f766e; font-weight:bold; margin-top:1.2mm;'>"
                     "+ Extended counsellor observations and recommendations continue in full on the next page."
                     "</div>"
            )

        return f"""
        <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-21-22" data-canonical-page="30">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ৩০' if is_bn else 'CANONICAL PAGE 30'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. শ্রেণিকক্ষ শিক্ষকদের জন্য নির্দেশিকা (সাধারণ শিক্ষাবিজ্ঞান)' if is_bn else '1. Classroom Teacher Differentiation Guide (Generic Pedagogy)'} <span class="pill pill-slate">{'সাধারণ নির্দেশিকা' if is_bn else 'Generic Framework'}</span></h2>
                <div class="exec-grid-2x2" style="gap:2mm; margin-bottom:2mm;">
                    <div class="exec-card" style="padding:1.8mm 2.4mm;">
                        <div class="exec-card-hdr">{'বহু-মাধ্যম পাঠদান ও অংশগ্রহণ' if is_bn else 'Multimodal Lesson Framing'}</div>
                        <div style="font-size:8.5pt;">{'মৌখিক বক্তৃতার পাশাপাশি বোর্ডে ফ্লোচার্ট আঁকা, বাস্তব উদাহরণ দেখানো এবং ২-মিনিটের সহপাঠী আলোচনার সুযোগ রাখুন।' if is_bn else 'Pair verbal instruction with board flowcharts, concrete examples, and brief 2-minute peer think-pair-share checks.'}</div>
                    </div>
                    <div class="exec-card" style="padding:1.8mm 2.4mm;">
                        <div class="exec-card-hdr">{'বিকাশমান প্রতিক্রিয়া (Formative Feedback)' if is_bn else 'Formative Feedback & Scaffolding'}</div>
                        <div style="font-size:8.5pt;">{'ভুল উত্তরকে ব্যর্থতা না দেখে সমাধানের ধাপ হিসেবে বিশ্লেষণ করুন এবং শিক্ষার্থীর প্রশ্ন করার আগ্রহকে উৎসাহিত করুন।' if is_bn else 'Treat errors as diagnostic steps in the problem-solving process and encourage structured clarifying questions.'}</div>
                    </div>
                </div>

                <h2 class="sub-h2">{'২. প্রত্যয়িত কাউন্সেলরের পর্যবেক্ষণ ও সুপারিশ' if is_bn else '2. Certified Counsellor Session Observations & Recommendations'} <span class="pill pill-blue">{'কাউন্সেলর: ' + ctx['assessor_name'] if is_bn else f"Assessor: {ctx['assessor_name']}"}</span></h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:28%;">{'বিভাগ' if is_bn else 'Section'}</th>
                            <th style="width:72%;">{'নথিবদ্ধ বিবরণ (বাহ্যিকভাবে প্রকাশযোগ্য)' if is_bn else 'Recorded Entry (Externally Shareable)'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'কাউন্সেলর পর্যবেক্ষণ' if is_bn else 'Counsellor Observations'}</strong></td>
                            <td style="white-space:pre-line;">{obs_html}</td>
                        </tr>
                        <tr>
                            <td><strong>{'উন্নয়ন সুপারিশ' if is_bn else 'Developmental Recommendations'}</strong></td>
                            <td style="white-space:pre-line;">{rec_html}</td>
                        </tr>
                        <tr>
                            <td><strong>{'পরবর্তী ফলো-আপ তারিখ ও লক্ষ্য' if is_bn else 'Follow-Up Date & Focus'}</strong></td>
                            <td><strong>{follow_up_dt_str}</strong> &bull; {fu_req_html}</td>
                        </tr>
                    </tbody>
                </table>
                {cont_hint}
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-21-22",
        "canonical_page": "30",
        "part_number": 6,
        "section_number": "২১–২২" if is_bn else "21–22",
        "toc_title": "শিক্ষক নির্দেশিকা, কাউন্সেলর পর্যবেক্ষণ ও ফলো-আপ পরিকল্পনা" if is_bn else "Teacher Guidance, Counsellor Observations & Follow-Up Plan",
        "bookmark_title": "অধ্যায় ২১–২২: শিক্ষক ও কাউন্সেলর নির্দেশিকা" if is_bn else "Sections 21–22: Teacher & Counsellor Guidance",
        "is_continuation": False,
        "render_fn": render_page_30_teacher_counsellor,
    })

    # Adaptive continuation pages for long counsellor observations / recommendations
    extra_narrative_blocks: List[tuple] = []
    for ch in extra_obs_chunks:
        extra_narrative_blocks.append(("obs", ch))
    for ch in extra_rec_chunks:
        extra_narrative_blocks.append(("rec", ch))

    for idx_c, (kind, chunk_txt) in enumerate(extra_narrative_blocks, start=1):
        def make_narr_cont_renderer(k_type: str, text_val: str, c_num: int) -> Callable[[int, int], str]:
            def _render_narr_cont(page_num: int, total_pages: int) -> str:
                tag = (
                    f"পর্ব ৬ • অধ্যায় ২২ • কাউন্সেলর পর্যবেক্ষণ (ক্রমশ {fmt_num(c_num)})"
                    if is_bn
                    else f"PART VI • SECTION 22 • COUNSELLOR OBSERVATIONS (CONTINUATION {c_num})"
                )
                sub_t = (
                    ("কাউন্সেলর পর্যবেক্ষণ (ক্রমশ)" if k_type == "obs" else "উন্নয়ন সুপারিশ (ক্রমশ)")
                    if is_bn
                    else ("Counsellor Observations (Continued)" if k_type == "obs" else "Developmental Recommendations (Continued)")
                )
                body_html = format_user_text(text_val, is_bn=is_bn, approved_map=approved_translations)
                can_pg = f"30-{chr(65 + c_num)}"
                return f"""
                <div class="v3-page" id="v3-p3e-page-{page_num:02d}" data-section-id="SEC-22-CONT-{c_num}" data-canonical-page="{can_pg}">
                    <div class="v3-main">
                        {make_header(tag)}
                        <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ' + fmt_num(can_pg) if is_bn else f'CANONICAL PAGE {can_pg}'}</div>
                        <h1 class="page-h1">{sub_t}</h1>
                        <div class="welcome-letter-card" style="white-space:pre-line; font-size:9.3pt;">
                            {body_html}
                        </div>
                    </div>
                    {make_footer(page_num, total_pages)}
                </div>
                """
            return _render_narr_cont

        descriptors.append({
            "section_id": f"SEC-22-CONT-{idx_c}",
            "canonical_page": f"30-{chr(65 + idx_c)}",
            "part_number": 6,
            "section_number": f"২২-ক্রমশ{fmt_num(idx_c)}" if is_bn else f"22-C{idx_c}",
            "toc_title": (
                f"কাউন্সেলর পর্যবেক্ষণ ও সুপারিশ (ক্রমশ {fmt_num(idx_c)})"
                if is_bn
                else f"Counsellor Observations & Recommendations (Cont. {idx_c})"
            ),
            "bookmark_title": (
                f"অধ্যায় ২২ (ক্রমশ {fmt_num(idx_c)}): কাউন্সেলর নোট"
                if is_bn
                else f"Section 22 (Cont. {idx_c}): Counsellor Notes"
            ),
            "is_continuation": True,
            "render_fn": make_narr_cont_renderer(kind, chunk_txt, idx_c),
        })

    return descriptors
