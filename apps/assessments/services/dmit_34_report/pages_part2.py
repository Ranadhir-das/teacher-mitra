"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report
Pages 17 to 34 Renderer
================================================================================
Page 17:    Extra Curricular Activities (10-Bar Chart + 5x2 Illustrated Grid)
Page 18:    My Quotients (Dark 3D IQ/EQ/CQ/AQ Chart + 2x2 Trait Cards)
Pages 19–22: Career Options Matrix (17 Categories with Star Rankings)
Page 23:    Career Suitability Graph (17-Bar Horizontal Colorful Chart)
Page 24:    Brain Dominance (Left vs. Right Hemisphere Split Art & Analysis)
Page 25:    My Learning Style Overview (Visual / Auditory / Kinesthetic Cards)
Pages 26–28: Visual, Auditory & Kinesthetic Individual Deep-Dive Pages
Page 29:    Personality & Behavior (DISC + Bird Profiling 4-Quadrant Cards)
Page 30:    DISC 4-Quadrant Traits Matrix with Centered Primary Badge
Page 31:    My Acquiring Methods (Self-Cognitive, Affective, Reverse, Reflective)
Page 32:    "This Is Me" One-Page Visual Executive Summary Dashboard
Page 33:    Counselor's Remarks & Sign-Off Sheet
Page 34:    TeacherMitra Official Back Cover & Verification Card
"""

from html import escape
from typing import Any, Dict, List, Tuple

from apps.assessments.services.dmit_34_report.content_en_bn import (
    DISC_PROFILES,
    VAK_CONTENT,
)
from apps.assessments.services.dmit_34_report.pages_part1 import render_page_shell
from apps.assessments.services.dmit_34_report.visuals import (
    get_disc_photo_uri,
    get_extra_photo_uri,
    load_static_image_uri,
    render_career_17bar_graph,
    render_disc_bird_svg,
    render_extracurricular_10bar_chart,
    render_extracurricular_icon_svg,
    render_quotients_3d_chart,
    render_this_is_me_centerpiece,
)


# =============================================================================
# PAGE 17: EXTRA CURRICULAR ACTIVITIES
# =============================================================================

def _page_17_extracurricular(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    chart_svg = render_extracurricular_10bar_chart(ctx["extra_items"])

    extra_sub = {
        "dance": "Rhythm & Motion",
        "instrumental": "Melody & Dexterity",
        "singing": "Vocal & Pitch",
        "acting": "Stage & Expression",
        "swimming": "Stamina & Flow",
        "riding": "Balance & Nature",
        "chess": "Logic & Foresight",
        "cue_sports": "Focus & Precision",
        "languages": "Global Fluency",
        "painting": "Color & Design",
    }
    grid_cards = []
    for item in ctx["extra_items"]:
        photo_uri = get_extra_photo_uri(item["key"])
        photo_html = (
            f'<img src="{photo_uri}" alt="{escape(item["name"])}" style="width:100%; height:34mm; object-fit:cover; display:block;"/>'
            if photo_uri
            else f'<div style="height:34mm; display:flex; align-items:center; justify-content:center;">{render_extracurricular_icon_svg(item["key"])}</div>'
        )
        grid_cards.append(f"""
        <div style="border:1.3px solid #cbd5e1; border-radius:8px; overflow:hidden; background:#ffffff; box-shadow:0 2px 5px rgba(15,23,42,0.06); display:flex; flex-direction:column;">
          <div style="border-bottom:2px solid {item['color']};">
            {photo_html}
          </div>
          <div style="padding:2mm 1.5mm 2.4mm 1.5mm; text-align:center; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:1mm; flex:1;">
            <div style="font-size:7.9pt; font-weight:800; color:#0f172a; line-height:1.2;">{escape(item['name'])}</div>
            <div style="font-size:6.9pt; color:#475569;">{escape(extra_sub.get(item['key'], ''))}</div>
            <div style="background:{item['color']}; color:#fff; font-size:8pt; font-weight:800; padding:0.6mm 2.8mm; border-radius:999px; margin-top:0.4mm;">{escape(item['pct_str'])}</div>
          </div>
        </div>""")

    body = f"""
    <div style="margin-bottom:3.4mm;">
      {chart_svg}
    </div>
    <div style="display:grid; grid-template-columns:repeat(5, 1fr); gap:2.6mm; align-content:start;">
      {''.join(grid_cards)}
    </div>"""
    title = "সহ-শিক্ষা কার্যক্রম (Extra Curricular Activities)" if is_bn else "Extra Curricular Activities"
    return render_page_shell(ctx, title, body, page_no=17), ctx["labels"]["p17_title"]


# =============================================================================
# PAGE 18: MY QUOTIENTS (IQ, EQ, CQ, AQ)
# =============================================================================

def _page_18_quotients(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    chart_svg = render_quotients_3d_chart(ctx["quotients"], compact=False)

    cards_html = []
    for q in ctx["quotients"]:
        pts = "".join(f"<li>{escape(p)}</li>" for p in q["points"])
        cards_html.append(f"""
        <div class="quotient-card">
          <div class="quotient-left">
            <div class="quotient-code" style="background:{q['color']};">
              <div style="text-align:center;">
                <div>{escape(q['code'])}</div>
                <div style="font-size:9.5pt; font-weight:700; opacity:0.92; margin-top:0.8mm;">{escape(q['pct_str'])}</div>
              </div>
            </div>
            <div class="quotient-name">{escape(q['title'])}</div>
          </div>
          <div class="quotient-right">
            <ul>{pts}</ul>
          </div>
        </div>""")

    note = (
        "দ্রষ্টব্য: এই চারটি সূচক (IQ, EQ, CQ, AQ) শিক্ষার্থীর সামগ্রিক মূল্যায়ন প্রোফাইলের আপেক্ষিক ভারসাম্য নির্দেশ করে—এগুলো কোনো ক্লিনিকাল আইকিউ পরীক্ষা নয়।"
        if is_bn
        else
        "Note: IQ, EQ, CQ, and AQ represent relative composite emphasis indices across this educational profile to guide balanced growth; they are not clinical standardized IQ tests."
    )

    body = f"""
    <div>{chart_svg}</div>
    <div class="quotient-grid">
      {''.join(cards_html)}
    </div>
    <div style="font-size:7.6pt; color:#64748b; margin-top:auto; padding-top:2mm; text-align:center;">
      {escape(note)}
    </div>"""
    title = "আমার চারটি সূচক (My Quotients)" if is_bn else "My Quotients"
    return render_page_shell(ctx, title, body, page_no=18), ctx["labels"]["p18_title"]


# =============================================================================
# PAGES 19–22: CAREER OPTIONS MATRIX (17 CATEGORIES ACROSS 4 CLEAN PAGES)
# =============================================================================

def _page_career_matrix(ctx: Dict[str, Any], slice_start: int, slice_end: int, page_no: int, part_num: int) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    chunk = ctx["careers"][slice_start:slice_end]

    rows = []
    for c in chunk:
        occs = "<br/>".join(escape(o) for o in c["occupations_en"])
        rows.append(f"""
        <tr>
          <td style="width:22%; text-align:center; font-weight:800; color:#1e3a8a; font-size:9.3pt;">
            {escape(c['name'])}
            <div style="font-size:8pt; color:#475569; font-weight:700; margin-top:1mm;">{escape(c['pct_str'])}</div>
          </td>
          <td style="width:17%; text-align:center;">
            <span class="star-rank">{escape(c['stars_str'])}</span>
          </td>
          <td style="width:28%; text-align:center; font-size:8.6pt; color:#1e293b; line-height:1.42;">
            {escape(c['subjects_en'])}
          </td>
          <td style="width:33%; text-align:left; font-size:8.6pt; color:#0f172a; line-height:1.48;">
            {occs}
          </td>
        </tr>""")

    hdr_cat = "বিভাগ (Category)" if is_bn else "Category"
    hdr_rank = "র‍্যাঙ্ক (Rank)" if is_bn else "Rank"
    hdr_subj = "বিষয় ও ক্ষেত্র (Subject & Field)" if is_bn else "Subject & Field"
    hdr_occ = "সম্ভাব্য পেশাসমূহ (Occupations)" if is_bn else "Occupations"

    body = f"""
    <table class="dm-matrix" style="flex:1;">
      <thead>
        <tr>
          <th>{escape(hdr_cat)}</th>
          <th>{escape(hdr_rank)}</th>
          <th>{escape(hdr_subj)}</th>
          <th>{escape(hdr_occ)}</th>
        </tr>
      </thead>
      <tbody>
        {''.join(rows)}
      </tbody>
    </table>"""
    title = f"ক্যারিয়ার বিকল্পসমূহ (পর্ব {part_num})" if is_bn else "Career Options"
    bmk = ctx["labels"][f"p{page_no}_title"]
    return render_page_shell(ctx, title, body, page_no=page_no), bmk


# =============================================================================
# PAGE 23: CAREER SUITABILITY GRAPH (17-BAR HORIZONTAL CHART)
# =============================================================================

def _page_23_career_graph(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    graph_svg = render_career_17bar_graph(ctx["careers"])

    if ctx["has_profile_data"]:
        top3 = sorted(ctx["careers"], key=lambda x: x["pct"] or 0.0, reverse=True)[:3]
        top3_chips = " &nbsp;&bull;&nbsp; ".join(
            f"<strong>#{i + 1} {escape(c['name'])} ({escape(c['pct_str'])})</strong>"
            for i, c in enumerate(top3)
        )
        spotlight = f"""
        <div style="background:#eff6ff; border:1.2px solid #93c5fd; border-radius:6px; padding:2.2mm 3.5mm; margin-top:2.8mm; font-size:8.6pt; color:#1e3a8a; text-align:center;">
          <span style="font-weight:800; color:#0f766e;">TOP ALIGNED PATHWAYS:</span> &nbsp; {top3_chips}
        </div>"""
    else:
        spotlight = ""

    body = f"""
    <div style="flex:1; display:flex; flex-direction:column; justify-content:center;">
      {graph_svg}
      {spotlight}
    </div>"""
    title = "ক্যারিয়ার উপযোগিতা গ্রাফ (Career Graph)" if is_bn else "Career Suitability Graph"
    return render_page_shell(ctx, title, body, page_no=23), ctx["labels"]["p23_title"]


# =============================================================================
# PAGE 24: BRAIN DOMINANCE (LEFT VS RIGHT BRAIN)
# =============================================================================

def _page_24_brain_dominance(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    split_uri = load_static_image_uri("brain_dominance_split.jpg")
    l_pct = ctx["left_brain_pct"] if ctx["left_brain_pct"] is not None else 50.0
    r_pct = ctx["right_brain_pct"] if ctx["right_brain_pct"] is not None else 50.0

    body = f"""
    <div style="text-align:center; margin-bottom:2.8mm;">
      <img src="{split_uri}" alt="Left vs Right Brain Dominance" style="max-width:96%; max-height:82mm; object-fit:contain; border-radius:8px;"/>
    </div>

    <!-- Dual Percentage Comparison Bar -->
    <div style="max-width:138mm; margin:0 auto 3.5mm auto; width:100%;">
      <table style="width:100%; border-collapse:collapse; margin-bottom:2mm; font-size:10.2pt; font-weight:800;">
        <tr>
          <td style="width:25%; background:#ddd6fe; border:1.2px solid #1e293b; text-align:center; padding:2mm; color:#1e3a8a;">
            {escape('বাম মস্তিষ্ক' if is_bn else 'Left Brain')}
          </td>
          <td style="width:25%; background:#1e3a8a; color:#ffffff; border:1.2px solid #1e293b; text-align:center; padding:2mm;">
            {escape(ctx['left_brain_str'])}
          </td>
          <td style="width:25%; background:#ffedd5; border:1.2px solid #1e293b; text-align:center; padding:2mm; color:#9a3412;">
            {escape('ডান মস্তিষ্ক' if is_bn else 'Right Brain')}
          </td>
          <td style="width:25%; background:#ea580c; color:#ffffff; border:1.2px solid #1e293b; text-align:center; padding:2mm;">
            {escape(ctx['right_brain_str'])}
          </td>
        </tr>
      </table>
      <div style="height:5mm; border-radius:999px; overflow:hidden; display:flex; border:1.2px solid #1e293b;">
        <div style="width:{l_pct:.1f}%; background:linear-gradient(90deg,#1e3a8a,#2563eb);"></div>
        <div style="width:{r_pct:.1f}%; background:linear-gradient(90deg,#f97316,#ea580c);"></div>
      </div>
    </div>

    <div style="display:flex; flex-direction:column; gap:3mm; font-size:9pt; line-height:1.48; color:#1e293b;">
      <div style="border-left:4px solid #1e3a8a; background:#eff6ff; padding:3mm 3.8mm; border-radius:0 7px 7px 0;">
        <strong style="color:#1e3a8a; font-size:9.6pt;">Left Brain Dominance (Analytical &amp; Sequential):</strong>
        Inclined toward self-awareness, logical reasoning, structured language &amp; grammar, fine motor accuracy, and careful observation. Left-dominant tendencies support convergent thinking, step-by-step problem analysis, structured routines, verbal instructions, puzzles, crosswords, and organized test-taking.
      </div>
      <div style="border-left:4px solid #ea580c; background:#fff7ed; padding:3mm 3.8mm; border-radius:0 7px 7px 0;">
        <strong style="color:#9a3412; font-size:9.6pt;">Right Brain Dominance (Creative &amp; Holistic):</strong>
        Inclined toward interpersonal empathy, vivid imagination, gross motor coordination, music, colors, visual arts, storytelling, rhythm, and big-picture synthesis. Right-dominant tendencies support divergent brainstorming, visual demonstrations, creative expression, intuitive insight, and connecting ideas into a meaningful whole.
      </div>
    </div>"""
    title = "মস্তিষ্কের প্রাধান্য (Brain Dominance)" if is_bn else "Brain Dominance"
    return render_page_shell(ctx, title, body, page_no=24), ctx["labels"]["p24_title"]


# =============================================================================
# PAGE 25: MY LEARNING STYLE OVERVIEW (VAK)
# =============================================================================

def _page_25_learning_overview(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    rows_html = []
    for k in ("visual", "auditory", "kinesthetic"):
        meta = VAK_CONTENT[k]
        img_uri = load_static_image_uri(meta["img_file"])
        pct = ctx["vak_pcts"].get(k)
        pct_str = ctx["vak_str"].get(k, "—")
        bar_w = min(100.0, max(6.0, (pct or 0.0) * 1.8)) if pct is not None else 12.0
        title_loc = meta["title_bn"] if is_bn else meta["title_en"]
        tag_loc = meta["tagline_bn"] if is_bn else meta["tagline_en"]

        rows_html.append(f"""
        <div class="vak-overview-row">
          <div style="flex:1; padding-right:4mm;">
            <div style="display:flex; align-items:center; gap:3mm; margin-bottom:2.2mm;">
              <span style="font-size:16pt; font-weight:800; color:{meta['color']};">{escape(pct_str)}</span>
              <span style="font-size:11.5pt; font-weight:800; color:#0f172a;">{escape(title_loc)}</span>
            </div>
            <div style="height:4mm; width:100%; background:#e2e8f0; border-radius:999px; overflow:hidden; margin-bottom:2.5mm;">
              <div style="height:100%; width:{bar_w:.1f}%; background:{meta['color']}; border-radius:999px;"></div>
            </div>
            <div style="font-size:9.6pt; color:#334155; line-height:1.45;">
              {escape(tag_loc)}
            </div>
          </div>
          <div style="width:46mm; text-align:center; flex-shrink:0;">
            <img src="{img_uri}" alt="{escape(meta['title_en'])}" style="width:44mm; height:40mm; object-fit:cover; border-radius:10px; border:2px solid {meta['color']}; display:block; margin:0 auto; box-shadow:0 3px 8px rgba(15,23,42,0.12);"/>
            <div style="font-size:8.8pt; font-weight:800; color:{meta['color']}; margin-top:1.5mm;">{escape(meta['title_en'])}</div>
          </div>
        </div>""")

    body = f'<div style="display:flex; flex-direction:column; flex:1;">{"".join(rows_html)}</div>'
    title = "আমার শেখার ধরন (My Learning Style)" if is_bn else "My Learning Style"
    return render_page_shell(ctx, title, body, page_no=25), ctx["labels"]["p25_title"]


# =============================================================================
# PAGES 26–28: VISUAL, AUDITORY & KINESTHETIC INDIVIDUAL DEEP-DIVES
# =============================================================================

def _page_vak_detail(ctx: Dict[str, Any], vak_key: str, page_no: int) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    lbl = ctx["labels"]
    meta = VAK_CONTENT[vak_key]
    img_uri = load_static_image_uri(meta["img_file"])
    pct_str = ctx["vak_str"].get(vak_key, "—")

    traits_li = "".join(f"<li style='margin-bottom:1.1mm;'>{escape(t)}</li>" for t in meta["traits_en"])
    tips_li = "".join(f"<li style='margin-bottom:1.1mm;'>{escape(t)}</li>" for t in meta["tips_en"])

    body = f"""
    <div style="display:flex; gap:5mm; align-items:flex-start; margin-bottom:2mm;">
      <div style="flex:1;">
        <ul style="margin:0; padding-left:4.5mm; font-size:9.2pt; line-height:1.42; color:#1e293b;">
          {traits_li}
        </ul>
      </div>
      <div style="width:48mm; flex-shrink:0; text-align:center;">
        <div style="border:2px solid {meta['color']}; border-radius:10px; overflow:hidden; background:#ffffff; margin-bottom:2mm; box-shadow:0 3px 8px rgba(15,23,42,0.12);">
          <img src="{img_uri}" alt="{escape(meta['title_en'])}" style="width:100%; height:42mm; object-fit:cover; display:block;"/>
        </div>
        <div style="background:linear-gradient(135deg,#1d3587,#2541df); color:#ffffff; font-size:12pt; font-weight:800; padding:2mm; border:1.2px solid #1e293b; border-bottom:none;">
          {escape(pct_str)}
        </div>
        <div style="background:#84cc16; height:4.5mm; border:1.2px solid #1e293b;"></div>
      </div>
    </div>

    <div>
      <div class="vak-pill-hdr">{escape(lbl['study_tips'])}</div>
      <ul style="margin:0 0 2mm 0; padding-left:4.5mm; font-size:9.1pt; line-height:1.42; color:#1e293b;">
        {tips_li}
      </ul>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:3.5mm; margin-top:auto;">
      <div style="border:1.3px solid #86efac; background:#f0fdf4; border-radius:7px; padding:2.5mm 3mm;">
        <div style="display:inline-block; background:#15803d; color:#fff; font-size:8.4pt; font-weight:700; padding:0.8mm 2.8mm; border-radius:4px; margin-bottom:1.5mm;">
          {escape(lbl['best_test'])}
        </div>
        <div style="font-size:8.6pt; color:#14532d; line-height:1.4;">{escape(meta['best_test_en'])}</div>
      </div>
      <div style="border:1.3px solid #fca5a5; background:#fef2f2; border-radius:7px; padding:2.5mm 3mm;">
        <div style="display:inline-block; background:#dc2626; color:#fff; font-size:8.4pt; font-weight:700; padding:0.8mm 2.8mm; border-radius:4px; margin-bottom:1.5mm;">
          {escape(lbl['worst_test'])}
        </div>
        <div style="font-size:8.6pt; color:#7f1d1d; line-height:1.4;">{escape(meta['worst_test_en'])}</div>
      </div>
    </div>"""
    title = meta["title_bn"] if is_bn else meta["title_en"]
    return render_page_shell(ctx, title, body, page_no=page_no), ctx["labels"][f"p{page_no}_title"]


# =============================================================================
# PAGE 29: PERSONALITY & BEHAVIOR (DISC + BIRD PROFILING)
# =============================================================================

def _page_29_disc_intro(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    active_key = ctx["primary_disc_key"]
    scores = ctx["disc_scores"] or {}

    marston_uri = load_static_image_uri("portrait_marston.jpg")
    marston_photo = (
        f'<div style="width:25mm; text-align:center; flex-shrink:0;">'
        f'<img src="{marston_uri}" alt="Dr. William Moulton Marston" style="width:25mm; height:30mm; object-fit:cover; object-position:top center; border-radius:8px; border:2px solid #1e293b; display:block; box-shadow:0 2px 8px rgba(15,23,42,0.14);"/>'
        f'<div style="font-size:7pt; font-weight:700; color:#334155; margin-top:1mm;">DISC • 1928</div>'
        f'</div>'
        if marston_uri else ""
    )

    cards_html = []
    for dk in ("DOMINANT", "INFLUENTIAL", "COMPLIANT", "STEADY"):
        meta = DISC_PROFILES[dk]
        is_active = (dk == active_key)
        pct_val = scores.get(dk)
        pct_badge = f"{pct_val:.1f}%" if pct_val is not None else "—"
        ring_style = (
            f"border:2.6px solid {meta['color']}; box-shadow:0 4px 12px rgba(15,23,42,0.16); background:{meta['card_bg']};"
            if is_active
            else "border:1.3px solid #cbd5e1; background:#ffffff;"
        )
        check_badge = (
            '<span style="background:#15803d; color:#fff; font-size:7.6pt; font-weight:800; padding:0.7mm 2.4mm; border-radius:999px;">&#10004; PRIMARY</span>'
            if is_active
            else f'<span style="background:#f1f5f9; color:#475569; font-size:7.6pt; font-weight:700; padding:0.5mm 2.2mm; border-radius:999px;">{escape(pct_badge)}</span>'
        )
        highlights = "".join(
            f"<span style='display:inline-block; background:#ffffff; border:1px solid #cbd5e1; border-radius:999px; padding:0.5mm 2mm; font-size:7.2pt; font-weight:600; color:#1e293b; margin:0.5mm 0.6mm 0 0;'>&bull; {escape(tr)}</span>"
            for tr in meta["traits_left"][:4]
        )
        bird_uri = get_disc_photo_uri(dk)
        bird_visual = (
            f'<img src="{bird_uri}" alt="{escape(meta["bird"])}" style="width:100%; height:33mm; object-fit:cover; display:block;"/>'
            if bird_uri
            else f'<div style="height:33mm; display:flex; align-items:center; justify-content:center;">{render_disc_bird_svg(dk)}</div>'
        )
        cards_html.append(f"""
        <div style="{ring_style} border-radius:10px; overflow:hidden; display:flex; flex-direction:column;">
          <div style="position:relative; border-bottom:2.2px solid {meta['color']};">
            {bird_visual}
            <div style="position:absolute; top:2mm; left:2mm; background:rgba(15,23,42,0.82); color:#ffffff; font-size:8pt; font-weight:800; padding:0.7mm 2.4mm; border-radius:999px;">
              {escape(meta['name_en'])} ({escape(meta['bird'])})
            </div>
            <div style="position:absolute; top:2mm; right:2mm;">
              {check_badge}
            </div>
          </div>
          <div style="padding:2.4mm 3mm; display:flex; flex-direction:column; justify-content:space-between; flex:1;">
            <div style="background:#0f172a; color:#f8fafc; border-radius:6px; padding:1.8mm 2.6mm; font-size:8.1pt; font-style:italic; line-height:1.34; margin-bottom:1.8mm;">
              &ldquo;{escape(meta['quote_en'])}&rdquo;
            </div>
            <div>{highlights}</div>
            <div style="font-size:8pt; color:#334155; font-weight:700; margin-top:1.8mm; text-align:right; border-top:1px dashed #cbd5e1; padding-top:1.2mm;">
              Profile Share: <span style="color:{meta['color']};">{escape(pct_badge)}</span>
            </div>
          </div>
        </div>""")

    body = f"""
    <div style="display:flex; gap:4mm; align-items:center; background:#f8fafc; border:1.2px solid #cbd5e1; border-radius:8px; padding:2.6mm 3.5mm; margin-bottom:2.8mm;">
      {marston_photo}
      <div style="flex:1; font-size:8.8pt; line-height:1.45; color:#1e293b;">
        <strong>Dr. William Moulton Marston</strong>, psychologist and researcher, developed the <strong>DISC Behavioral Model</strong> in the late 1920s, organizing human communication and behavioral tendencies into four recognizable dimensions: <strong>Dominant (D)</strong>, <strong>Influential (I)</strong>, <strong>Steady (S)</strong>, and <strong>Compliant (C)</strong>. Later, <strong>Dr. Gary Couture</strong> paired the four profiles with memorable bird archetypes—<strong>Eagle, Peacock, Dove, and Owl</strong>—making self-awareness clear and encouraging for students and families.
      </div>
    </div>

    <div style="background:linear-gradient(90deg,#1d3587,#2541df); color:#ffffff; border:1.2px solid #1e293b; border-radius:6px; padding:2.2mm 4.5mm; display:flex; justify-content:space-between; align-items:center; font-size:10.4pt; font-weight:800; margin-bottom:3mm;">
      <span>Personality of {escape(ctx['student_name'].upper())}</span>
      <span style="background:#facc15; color:#0f172a; padding:0.7mm 3.5mm; border-radius:999px; font-size:9.6pt;">{escape(ctx['primary_personality_label'])}</span>
    </div>

    <div style="display:grid; grid-template-columns:1fr 1fr; gap:3.2mm; flex:1;">
      {''.join(cards_html)}
    </div>"""
    title = "ব্যক্তিত্ব ও আচরণ (Personality & Behavior)" if is_bn else "Personality & Behavior"
    return render_page_shell(ctx, title, body, page_no=29), ctx["labels"]["p29_title"]


# =============================================================================
# PAGE 30: DISC 4-QUADRANT PERSONALITY TRAITS MATRIX
# =============================================================================

def _page_30_disc_matrix(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    active_key = ctx["primary_disc_key"]
    active_meta = DISC_PROFILES.get(active_key) if active_key else None
    center_bg = active_meta["color"] if active_meta else "#475569"
    center_title = active_meta["name_en"] if active_meta else "Pending"
    center_sub = f"({active_meta['bird']})" if active_meta else ""

    quads = []
    for dk in ("DOMINANT", "INFLUENTIAL", "COMPLIANT", "STEADY"):
        m = DISC_PROFILES[dk]
        items_html = []
        for l_t, r_t in zip(m["traits_left"], m["traits_right"]):
            items_html.append(f"<div>&bull; {escape(l_t)}</div><div>&bull; {escape(r_t)}</div>")
        quads.append(f"""
        <div class="disc-quad">
          <div class="disc-quad-hdr">{escape(m['name_en'])} ({escape(m['bird'])})</div>
          <div class="disc-quad-body" style="background:{m['matrix_bg']}; color:{m['matrix_fg']};">
            {''.join(items_html)}
          </div>
        </div>""")

    body = f"""
    <div class="disc-matrix-wrap">
      <div class="disc-matrix-row">
        {quads[0]}
        {quads[1]}
      </div>
      <div class="disc-center-ribbon">
        <div class="disc-center-badge" style="background:{center_bg};">
          <span>PRIMARY PROFILE:</span>
          <span>{escape(center_title)} {escape(center_sub)}</span>
        </div>
      </div>
      <div class="disc-matrix-row">
        {quads[2]}
        {quads[3]}
      </div>
    </div>"""
    title = "DISC ব্যক্তিত্বের চার-চতুর্থাংশ বিশ্লেষণ" if is_bn else "Personality & Behavior Matrix"
    return render_page_shell(ctx, title, body, page_no=30), ctx["labels"]["p30_title"]


# =============================================================================
# PAGE 31: MY ACQUIRING METHODS
# =============================================================================

def _page_31_acquiring_methods(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    rows_html = []
    for row in ctx["acquiring_rows"]:
        is_high = (row["pct"] is not None and row["pct"] >= 30)
        bg = "#eff6ff" if is_high else "#ffffff"
        left_li = "".join(f"<div style='margin-bottom:0.8mm;'>&bull; {escape(t)}</div>" for t in row["traits_left"])
        right_li = "".join(f"<div style='margin-bottom:0.8mm;'>&bull; {escape(t)}</div>" for t in row["traits_right"])
        rows_html.append(f"""
        <tr style="background:{bg};">
          <td style="width:28%; text-align:center;">
            <div style="font-size:10pt; font-weight:800; color:#1e3a8a; margin-bottom:1.2mm;">{escape(row['title'])}</div>
            <div style="font-size:8pt; color:#475569; line-height:1.35;">({escape(row['sub'])})</div>
          </td>
          <td style="width:15%; text-align:center; font-size:13pt; font-weight:800; color:{'#1d4ed8' if is_high else '#334155'};">
            {escape(row['pct_str'])}
          </td>
          <td style="width:57%;">
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:0 3mm; font-size:8.4pt; color:#1e293b;">
              <div>{left_li}</div>
              <div>{right_li}</div>
            </div>
          </td>
        </tr>""")

    body = f"""
    <table class="dm-matrix" style="flex:1;">
      <thead>
        <tr>
          <th>{escape('পদ্ধতি (Category)' if is_bn else 'Category')}</th>
          <th>{escape('শতাংশ (%)' if is_bn else 'Percentage')}</th>
          <th>{escape('বৈশিষ্ট্যসমূহ (Characteristics)' if is_bn else 'Characteristics')}</th>
        </tr>
      </thead>
      <tbody>
        {''.join(rows_html)}
      </tbody>
    </table>"""
    title = "আমার জ্ঞান অর্জনের পদ্ধতি (My Acquiring Methods)" if is_bn else "My Acquiring Methods"
    return render_page_shell(ctx, title, body, page_no=31), ctx["labels"]["p31_title"]


# =============================================================================
# PAGE 32: "THIS IS ME" ONE-PAGE EXECUTIVE SUMMARY DASHBOARD
# =============================================================================

def _page_32_this_is_me(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    by_key = {d["key"]: d for d in ctx["mi_domains"]}
    left_keys = ["intrapersonal", "logical", "linguistic", "naturalist"]
    right_keys = ["interpersonal", "visual", "kinesthetic", "musical"]

    left_col = "".join(
        f'<div class="summary-mi-pill" style="justify-content:flex-end;">'
        f'<span style="font-size:9.5pt; font-weight:700; color:#0f172a;">{escape(by_key[k]["short"])}</span>'
        f'<span class="summary-mi-val" style="background:{by_key[k]["color"]};">{escape(by_key[k]["pct_str"])}</span>'
        f'</div>'
        for k in left_keys
    )
    right_col = "".join(
        f'<div class="summary-mi-pill">'
        f'<span class="summary-mi-val" style="background:{by_key[k]["color"]};">{escape(by_key[k]["pct_str"])}</span>'
        f'<span style="font-size:9.5pt; font-weight:700; color:#0f172a;">{escape(by_key[k]["short"])}</span>'
        f'</div>'
        for k in right_keys
    )

    mini_q_chart = render_quotients_3d_chart(ctx["quotients"], compact=True)
    if ctx["student_photo_uri"]:
        centerpiece = (
            f'<div style="width:36mm; height:36mm; margin:1.5mm auto 0 auto; border-radius:50%; '
            f'padding:1.4mm; background:linear-gradient(135deg,#1e3a8a,#2563eb,#0d9488); '
            f'box-shadow:0 4px 12px rgba(15,23,42,0.18);">'
            f'<img src="{ctx["student_photo_uri"]}" alt="{escape(ctx["student_name"])}" '
            f'style="width:100%; height:100%; object-fit:cover; object-position:top center; border-radius:50%; border:2px solid #ffffff; display:block;"/>'
            f'</div>'
        )
    else:
        centerpiece = render_this_is_me_centerpiece(ctx["student_initials"])

    body = f"""
    <!-- Top Section: 8 Multiple Intelligences flanking Central Medallion -->
    <div style="display:flex; align-items:center; justify-content:space-between; gap:3mm; margin-top:2mm; margin-bottom:4mm;">
      <div style="flex:1;">{left_col}</div>
      <div style="text-align:center; width:44mm; flex-shrink:0;">
        <div class="summary-blue-bar" style="margin-bottom:2mm; padding:1.4mm 2mm; font-size:9pt;">
          {escape('আমার বহুমুখী বুদ্ধিমত্তা' if is_bn else 'My Innate Potential')}
        </div>
        {centerpiece}
      </div>
      <div style="flex:1;">{right_col}</div>
    </div>

    <!-- Middle Row: My Personality Type & My Brain Dominance -->
    <div style="display:grid; grid-template-columns:1fr 1fr; gap:3.5mm; margin-bottom:3.5mm;">
      <div class="summary-box-card">
        <div class="summary-blue-bar">{escape('আমার ব্যক্তিত্বের ধরন' if is_bn else 'My Personality Type')}</div>
        <div class="summary-green-bar">{escape(ctx['primary_personality_label'])}</div>
      </div>
      <div class="summary-box-card">
        <div class="summary-blue-bar">{escape('আমার মস্তিষ্কের প্রাধান্য' if is_bn else 'My Brain Dominance')}</div>
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:2.5mm;">
          <div class="summary-green-bar">Left &nbsp; {escape(ctx['left_brain_str'])}</div>
          <div class="summary-green-bar">Right &nbsp; {escape(ctx['right_brain_str'])}</div>
        </div>
      </div>
    </div>

    <!-- Top Career & Extracurricular Highlights Band -->
    {''.join([
        '<div class="summary-box-card" style="margin-bottom:3.5mm; padding:2.4mm 3.4mm;">'
        f'<div class="summary-blue-bar" style="margin-bottom:2mm;">{escape("শীর্ষ ৩ ক্যারিয়ার ও সহ-শিক্ষা সম্ভাবনা" if is_bn else "Top 3 Aligned Career Pathways & Extracurricular Focus")}</div>'
        '<div style="display:grid; grid-template-columns:repeat(3,1fr); gap:2.5mm; text-align:center;">'
        + ''.join(
            f'<div style="background:#eff6ff; border:1px solid #93c5fd; border-radius:6px; padding:1.6mm 2mm;">'
            f'<div style="font-size:7.6pt; font-weight:800; color:#0f766e;">#{i+1} CAREER MATCH</div>'
            f'<div style="font-size:8.6pt; font-weight:800; color:#1e3a8a; margin-top:0.4mm;">{escape(c["name"])}</div>'
            f'<div style="font-size:8pt; font-weight:700; color:#d97706;">{escape(c["stars_str"])} &bull; {escape(c["pct_str"])}</div>'
            f'</div>'
            for i, c in enumerate(sorted(ctx["careers"], key=lambda x: x["pct"] or 0.0, reverse=True)[:3])
        )
        + '</div></div>'
    ]) if ctx['has_profile_data'] else ''}

    <!-- Bottom Row: My Learning Styles & My Quotients 3D Mini Chart -->
    <div style="display:grid; grid-template-columns:1fr 1.15fr; gap:4mm; align-items:stretch; margin-top:auto;">
      <div style="display:flex; flex-direction:column; justify-content:space-between;">
        <div class="summary-blue-bar" style="margin-bottom:3mm;">{escape('আমার শেখার ধরন (VAK)' if is_bn else 'My Learning Styles')}</div>
        <div style="display:flex; flex-direction:column; gap:2.8mm; flex:1; justify-content:center;">
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:2.5mm;">
            <div class="summary-blue-bar" style="margin:0;">Visual</div>
            <div class="summary-green-bar">{escape(ctx['vak_str']['visual'])}</div>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:2.5mm;">
            <div class="summary-blue-bar" style="margin:0;">Auditory</div>
            <div class="summary-green-bar">{escape(ctx['vak_str']['auditory'])}</div>
          </div>
          <div style="display:grid; grid-template-columns:1fr 1fr; gap:2.5mm;">
            <div class="summary-blue-bar" style="margin:0;">Kinesthetic</div>
            <div class="summary-green-bar">{escape(ctx['vak_str']['kinesthetic'])}</div>
          </div>
        </div>
      </div>

      <div style="display:flex; flex-direction:column;">
        <div class="summary-blue-bar" style="margin-bottom:2.2mm;">{escape('আমার চারটি সূচক (Quotients)' if is_bn else 'My Quotients')}</div>
        <div style="flex:1; display:flex; align-items:center;">{mini_q_chart}</div>
      </div>
    </div>"""
    title = "এক নজরে আমি (This Is Me)" if is_bn else "This Is Me"
    return render_page_shell(ctx, title, body, page_no=32), ctx["labels"]["p32_title"]


# =============================================================================
# PAGE 33: COUNSELOR'S REMARKS & SIGN-OFF
# =============================================================================

def _page_33_counselor_remarks(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    obs = ctx["counsellor_observations"]
    recs = ctx["recommendations"]

    printed_blocks = ""
    if obs or recs:
        obs_box = (
            f'<div style="background:#f8fafc; border-left:4px solid #1e3a8a; border:1px solid #cbd5e1; border-left-width:4px; border-radius:6px; padding:3mm 3.8mm; margin-bottom:3mm;">'
            f'<div style="font-size:8.8pt; font-weight:800; color:#1e3a8a; margin-bottom:1mm;">{escape("কাউন্সেলরের পর্যবেক্ষণ (Session Observations)" if is_bn else "Recorded Session Observations")}</div>'
            f'<div style="font-size:9.1pt; color:#1e293b; line-height:1.48; white-space:pre-line;">{escape(obs)}</div>'
            f'</div>'
            if obs else ""
        )
        rec_box = (
            f'<div style="background:#f0fdfa; border-left:4px solid #0d9488; border:1px solid #99f6e4; border-left-width:4px; border-radius:6px; padding:3mm 3.8mm; margin-bottom:3mm;">'
            f'<div style="font-size:8.8pt; font-weight:800; color:#0f766e; margin-bottom:1mm;">{escape("শিক্ষামূলক পরামর্শ ও পরবর্তী ধাপ (Recommendations)" if is_bn else "Educational Recommendations & Action Steps")}</div>'
            f'<div style="font-size:9.1pt; color:#134e4a; line-height:1.48; white-space:pre-line;">{escape(recs)}</div>'
            f'</div>'
            if recs else ""
        )
        printed_blocks = obs_box + rec_box
        line_count = 7 if (obs and recs) else 11
    else:
        line_count = 16

    ruled_lines = "".join('<div class="ruled-line"></div>' for _ in range(line_count))

    body = f"""
    <div style="flex:1; display:flex; flex-direction:column; justify-content:space-between; padding:1.5mm 2mm;">
      <div>
        {printed_blocks}
        <div style="font-size:8.6pt; font-weight:700; color:#475569; margin-bottom:1mm;">
          {escape('অতিরিক্ত কাউন্সেলিং নোট ও মন্তব্য:' if is_bn else 'Additional Consultation Remarks & Personalized Notes:')}
        </div>
        {ruled_lines}
      </div>

      <div style="display:grid; grid-template-columns:1fr 1.2fr 1fr; gap:6mm; padding-top:6mm; margin-top:4mm; border-top:1.5px solid #cbd5e1; font-size:9.2pt;">
        <div>
          <div style="border-bottom:1.2px solid #334155; padding-bottom:1.2mm; font-weight:700;">{escape(ctx['assessment_date_str'])}</div>
          <div style="font-size:8pt; color:#64748b; margin-top:1mm;">{escape('তারিখ (Date)' if is_bn else 'Date')}</div>
        </div>
        <div>
          <div style="border-bottom:1.2px solid #334155; padding-bottom:1.2mm; font-weight:700;">{escape(ctx['counsellor_name'])}</div>
          <div style="font-size:8pt; color:#64748b; margin-top:1mm;">{escape('কাউন্সেলরের নাম (Counselor Name)' if is_bn else 'Counselor Name')}</div>
        </div>
        <div>
          <div style="border-bottom:1.2px solid #334155; padding-bottom:1.2mm; min-height:6mm;">&nbsp;</div>
          <div style="font-size:8pt; color:#64748b; margin-top:1mm;">{escape('স্বাক্ষর ও সীলমোহর (Signature)' if is_bn else 'Authorized Signature')}</div>
        </div>
      </div>
    </div>"""
    title = "কাউন্সেলরের মন্তব্য ও স্বাক্ষর" if is_bn else "Counselor's Remarks"
    return render_page_shell(ctx, title, body, page_no=33), ctx["labels"]["p33_title"]


# =============================================================================
# PAGE 34: OFFICIAL TEACHERMITRA BACK COVER
# =============================================================================

def _page_34_back_cover(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    logo_uri = load_static_image_uri("teachermitra-logo.png", from_brand_dir=True)
    logo_html = (
        f'<img src="{logo_uri}" alt="TeacherMitra" style="height:36mm; width:auto; object-fit:contain; margin-bottom:4mm;"/>'
        if logo_uri else f'<div style="font-size:26pt; font-weight:900; color:#1e3a8a;">{escape(ctx["brand_name"])}</div>'
    )

    body = f"""
    <div style="flex:1; display:flex; flex-direction:column; justify-content:space-between; align-items:center; text-align:center; padding:12mm 10mm 8mm 10mm; background:linear-gradient(180deg,#ffffff 0%,#f8fafc 60%,#eff6ff 100%);">
      <div>
        {logo_html}
        <div style="font-size:17pt; font-weight:800; color:#1e3a8a; letter-spacing:0.3px;">{escape(ctx['brand_name'])}</div>
        <div style="font-size:10.5pt; font-weight:700; color:#0d9488; margin-top:1mm;">{escape(ctx['brand_subtitle'])}</div>
        <p style="max-width:132mm; margin:5mm auto 0 auto; font-size:9.4pt; color:#334155; line-height:1.58;">
          {escape('প্রতিটি শিক্ষার্থীর নিজস্ব প্রতিভা, শেখার ধরন ও ভবিষ্যৎ সম্ভাবনা আবিষ্কারে এবং সঠিক শিক্ষামূলক দিকনির্দেশনা প্রদানে টিচারমিত্র অঙ্গীকারবদ্ধ।' if is_bn else 'Empowering students, parents, and educators with structured multiple intelligence insights, personalized learning strategies, and transparent academic & career counseling.')}
        </p>
      </div>

      <table class="dm-matrix" style="max-width:142mm; margin:6mm auto; text-align:left;">
        <thead>
          <tr>
            <th colspan="2" style="font-size:10.5pt; padding:2.6mm;">{escape('অফিসিয়াল যোগাযোগ ও কেন্দ্র তথ্য' if is_bn else 'Official Organization & Contact Directory')}</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td style="width:34%; font-weight:700; color:#1e3a8a;">Organization</td>
            <td style="font-weight:700;">{escape(ctx['brand_name'])} ({escape(ctx['brand_subtitle'])})</td>
          </tr>
          <tr>
            <td style="font-weight:700; color:#1e3a8a;">Headquarters Address</td>
            <td>{escape(ctx['brand_address'])}</td>
          </tr>
          <tr>
            <td style="font-weight:700; color:#1e3a8a;">Helpline / Phone</td>
            <td style="font-weight:700;">{escape(ctx['brand_phone'])}</td>
          </tr>
          <tr>
            <td style="font-weight:700; color:#1e3a8a;">Email &amp; Website</td>
            <td>{escape(ctx['brand_email'])} &nbsp;|&nbsp; {escape(ctx['brand_website'])}</td>
          </tr>
          <tr>
            <td style="font-weight:700; color:#1e3a8a;">Assessment Centre</td>
            <td>{escape(ctx['centre_name'])} ({escape(ctx['source_id'])})</td>
          </tr>
          <tr>
            <td style="font-weight:700; color:#1e3a8a;">Report Verification</td>
            <td>Ref: <strong>{escape(ctx['student_ref'])}</strong> &bull; Version {ctx['report_version']}.0 &bull; Issued {escape(ctx['pdf_gen_date'])}</td>
          </tr>
        </tbody>
      </table>

      <div style="font-size:8.4pt; color:#475569; border-top:1.5px solid #cbd5e1; padding-top:4mm; width:100%;">
        <strong style="color:#1e3a8a;">&copy; {escape(ctx['brand_name'])}. All Rights Reserved.</strong><br/>
        Confidential Assessment Document &bull; Unauthorized reproduction or distribution is prohibited.
      </div>
    </div>"""
    title = "টিচারমিত্র যোগাযোগ ও প্রতিবেদন যাচাইকরণ" if is_bn else "TeacherMitra Official Contact & Verification"
    return render_page_shell(ctx, title, body, page_no=34, show_strip=False, compact_footer=True), ctx["labels"]["p34_title"]


def build_pages_17_to_34(ctx: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Returns list of (page_html, bookmark_title) for Pages 17 through 34."""
    return [
        _page_17_extracurricular(ctx),
        _page_18_quotients(ctx),
        _page_career_matrix(ctx, 0, 5, page_no=19, part_num=1),
        _page_career_matrix(ctx, 5, 9, page_no=20, part_num=2),
        _page_career_matrix(ctx, 9, 13, page_no=21, part_num=3),
        _page_career_matrix(ctx, 13, 17, page_no=22, part_num=4),
        _page_23_career_graph(ctx),
        _page_24_brain_dominance(ctx),
        _page_25_learning_overview(ctx),
        _page_vak_detail(ctx, "visual", page_no=26),
        _page_vak_detail(ctx, "auditory", page_no=27),
        _page_vak_detail(ctx, "kinesthetic", page_no=28),
        _page_29_disc_intro(ctx),
        _page_30_disc_matrix(ctx),
        _page_31_acquiring_methods(ctx),
        _page_32_this_is_me(ctx),
        _page_33_counselor_remarks(ctx),
        _page_34_back_cover(ctx),
    ]
