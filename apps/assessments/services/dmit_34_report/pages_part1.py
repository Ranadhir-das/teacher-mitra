"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report
Pages 1 to 16 Renderer
================================================================================
Page 1:  Illustrated Cover Page (6 Age/Purpose Clouds + 8 MI Ribbon + Hero Art + Brand)
Page 2:  Personal Details (with Rounded Portrait) + Counselor Details + Disclaimer
Page 3:  Welcome Letter + Confidential Seal
Page 4:  About Dermatoglyphics & Key Research References
Page 5:  Brain Lobes & Their Functions + Left/Right Hemisphere Organization
Page 6:  Prenatal Ridge Development & Student's Reviewed 10-Finger Record
Page 7:  My Innate & Multiple Intelligences (10-Compartment Left/Right Brain Map)
Page 8:  Dr. Howard Gardner & 8 Multiple Intelligences Illustrated Grid
Pages 9–16: 8 Dedicated Individual Multiple Intelligence Deep-Dive Pages
"""

from html import escape
from typing import Any, Dict, List, Tuple

from apps.assessments.services.report_translations import to_bengali_digits
from apps.assessments.services.dmit_34_report.visuals import (
    get_mi_photo_uri,
    load_static_image_uri,
    render_mi_8bar_chart,
    render_mi_editorial_svg,
)


def _pg_num_str(page_no: int, total: int, is_bn: bool) -> str:
    if is_bn:
        return f"পৃষ্ঠা {to_bengali_digits(page_no)} / {to_bengali_digits(total)}"
    return f"Page {page_no} of {total}"


def render_page_shell(
    ctx: Dict[str, Any],
    title: str,
    body_html: str,
    page_no: int,
    total_pages: int = 34,
    show_strip: bool = True,
    compact_footer: bool = False,
    subtitle: str = "",
) -> str:
    """Renders the signature framed A4 page wrapper with banner, student strip & TeacherMitra footer."""
    lbl = ctx["labels"]
    is_bn = ctx["is_bn"]
    strip_html = ""
    if show_strip:
        strip_html = f"""
        <div class="dm-strip">
          <div class="dm-strip-item" style="max-width:46%;">
            <span class="dm-strip-lbl">{escape(lbl['strip_name'])}:</span> {escape(ctx['student_name'])}
          </div>
          <div class="dm-strip-item">
            <span class="dm-strip-lbl">{escape(lbl['strip_analysis'])}:</span> {escape(ctx['student_ref'])}
          </div>
          <div class="dm-strip-item">
            <span class="dm-strip-lbl">{escape(lbl['strip_source'])}:</span> {escape(ctx['source_id'])}
          </div>
        </div>"""

    sub_html = f'<span class="dm-banner-sub">{escape(subtitle)}</span>' if subtitle else ""
    pg_badge = _pg_num_str(page_no, total_pages, is_bn)

    if compact_footer:
        footer_html = f"""
        <div class="dm-footer dm-footer-compact">
          <div class="dm-footer-rights">
            <span>{escape(ctx['brand_name'])} &bull; {escape(ctx['brand_website'])} &bull; {escape(ctx['brand_phone'])}</span>
            <span>{escape(pg_badge)}</span>
          </div>
        </div>"""
    else:
        footer_html = f"""
        <div class="dm-footer">
          <div class="dm-footer-brand">{escape(ctx['brand_name'])} &mdash; {escape(ctx['brand_subtitle'])}</div>
          <div class="dm-footer-info">
            {escape(ctx['brand_address'])}<br/>
            Phone: {escape(ctx['brand_phone'])} &nbsp;|&nbsp; Email: {escape(ctx['brand_email'])} &nbsp;|&nbsp; Web: {escape(ctx['brand_website'])}
          </div>
          <div class="dm-footer-rights">
            <span>{escape(lbl['footer_rights'])}</span>
            <span>{escape(pg_badge)}</span>
          </div>
        </div>"""

    return f"""
    <section class="dm-page" data-page="{page_no}">
      <div class="dm-frame">
        <div class="dm-banner">{escape(title)}{sub_html}</div>
        {strip_html}
        <div class="dm-body">
          {body_html}
        </div>
        {footer_html}
      </div>
    </section>"""


# =============================================================================
# PAGE 1: COVER PAGE
# =============================================================================

def _page_01_cover(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    logo_uri = load_static_image_uri("teachermitra-logo.png", from_brand_dir=True)
    hero_uri = load_static_image_uri("cover_hands_hero.jpg")

    clouds = [
        ("Toddlers (0–3 Yrs)", "Discover Early Natural Tendencies", "#dcfce7"),
        ("Children (4–12 Yrs)", "Discover Intelligence & Learning Styles", "#dbeafe"),
        ("Teenagers (13–19 Yrs)", "Select the Right Subjects & Stream", "#fef3c7"),
        ("Youngsters (20–25 Yrs)", "Choose the Right Career & Direction", "#fce7f3"),
        ("Professionals & HR", "Align Role with Core Strengths", "#ede9fe"),
        ("Couples & Families", "Build Deeper Mutual Understanding", "#e0f2fe"),
    ]
    if is_bn:
        clouds = [
            ("শিশু (০–৩ বছর)", "সহজাত প্রতিভা ও আগ্রহ অন্বেষণ", "#dcfce7"),
            ("বাল্যকাল (৪–১২ বছর)", "বুদ্ধিমত্তা ও শেখার ধরন শনাক্তকরণ", "#dbeafe"),
            ("কিশোর (১৩–১৯ বছর)", "সঠিক বিষয় ও বিভাগ নির্বাচন", "#fef3c7"),
            ("তরুণ (২০–২৫ বছর)", "উপযুক্ত পেশা ও ক্যারিয়ার পরিকল্পনা", "#fce7f3"),
            ("পেশাজীবী ও এইচআর", "শক্তির সাথে কর্মক্ষেত্রের সমন্বয়", "#ede9fe"),
            ("পরিবার ও দম্পতি", "পারস্পরিক বোঝাপড়া ও সম্প্রীতি", "#e0f2fe"),
        ]

    top_clouds_html = "".join(
        f'<div class="cover-cloud" style="background:{bg};">'
        f'<div class="cover-cloud-title">{escape(t)}</div>'
        f'<div class="cover-cloud-sub">&bull; {escape(s)}</div>'
        f'</div>'
        for t, s, bg in clouds[:3]
    )
    bot_clouds_html = "".join(
        f'<div class="cover-cloud" style="background:{bg};">'
        f'<div class="cover-cloud-title">{escape(t)}</div>'
        f'<div class="cover-cloud-sub">&bull; {escape(s)}</div>'
        f'</div>'
        for t, s, bg in clouds[3:]
    )

    mi_chips = "".join(
        f'<span class="cover-mi-chip" style="color:{d["color"]}; background:{d["bg"]};">{escape(d["short"])}</span>'
        for d in ctx["mi_domains"]
    )

    logo_img = (
        f'<img src="{logo_uri}" alt="TeacherMitra" style="height:22mm; width:auto; object-fit:contain;"/>'
        if logo_uri else f'<div style="font-size:20pt;font-weight:800;color:#1e3a8a;">{escape(ctx["brand_name"])}</div>'
    )
    hero_img = (
        f'<div style="display:inline-block; padding:2.2mm; background:#ffffff; border:2.5px solid #1e3a8a; border-radius:14px; box-shadow:0 6px 18px rgba(15,23,42,0.14); margin:2mm auto;">'
        f'<img src="{hero_uri}" alt="Multiple Intelligences Potential Photography" style="display:block; width:146mm; height:96mm; object-fit:cover; border-radius:10px;"/>'
        f'</div>'
        if hero_uri else ""
    )

    title_main = (
        "বহুমুখী বুদ্ধিমত্তা ও সম্ভাবনা বিশ্লেষণ প্রতিবেদন"
        if is_bn
        else "DERMATOGLYPHICS & MULTIPLE INTELLIGENCE REPORT"
    )
    subtitle_main = (
        "শিক্ষার্থী প্রোফাইল, শেখার ধরন, ব্যক্তিত্ব ও ক্যারিয়ার নির্দেশনা (৩৪ পৃষ্ঠা)"
        if is_bn
        else "Comprehensive Potential Discovery, Learning Styles, Personality & Career Guidance"
    )
    prepared_lbl = "প্রস্তুতকৃত শিক্ষার্থী:" if is_bn else "Prepared Exclusively For:"
    ref_lbl = "রেফারেন্স:" if is_bn else "Analysis No.:"

    html = f"""
    <section class="dm-page" data-page="1">
      <div class="cover-frame">
        <div>
          <div class="cover-header-band">
            <div>
              <div style="font-size:13.5pt; font-weight:800; color:#1e3a8a; letter-spacing:0.3px;">{escape(title_main)}</div>
              <div style="font-size:8.6pt; color:#475569; margin-top:0.8mm;">{escape(subtitle_main)}</div>
            </div>
            <span class="cover-pill-tag">{escape('৩৪ পৃষ্ঠা সংস্করণ' if is_bn else '34-PAGE EDITION')}</span>
          </div>

          <div class="cover-cloud-grid" style="margin-top:4mm;">
            {top_clouds_html}
          </div>
        </div>

        <div class="cover-hero-wrap">
          <div class="cover-mi-ribbon">{mi_chips}</div>
          {hero_img}
          <div class="cover-cloud-grid" style="margin-top:2mm;">
            {bot_clouds_html}
          </div>
        </div>

        <div>
          <div style="background:linear-gradient(135deg,#1e3a8a 0%,#2563eb 100%); color:#fff; border-radius:8px; padding:3mm 4.5mm; margin-bottom:3.5mm; display:flex; justify-content:space-between; align-items:center;">
            <div>
              <div style="font-size:7.6pt; text-transform:uppercase; letter-spacing:0.6px; opacity:0.85;">{escape(prepared_lbl)}</div>
              <div style="font-size:13.5pt; font-weight:800; margin-top:0.5mm;">{escape(ctx['student_name'])}</div>
            </div>
            <div style="text-align:right; font-size:8.6pt; line-height:1.45;">
              <div><strong>{escape(ref_lbl)}</strong> {escape(ctx['student_ref'])}</div>
              <div><strong>{escape(ctx['labels']['strip_source'])}:</strong> {escape(ctx['source_id'])} &bull; {escape(ctx['assessment_date_str'])}</div>
            </div>
          </div>

          <div class="cover-brand-footer">
            {logo_img}
            <div style="text-align:right; font-size:8.2pt; color:#334155; line-height:1.45;">
              <div style="font-size:11pt; font-weight:800; color:#1e3a8a;">{escape(ctx['brand_name'])}</div>
              <div style="color:#0d9488; font-weight:700;">{escape(ctx['brand_subtitle'])}</div>
              <div>{escape(ctx['brand_address'])}</div>
              <div><strong>{escape(ctx['brand_phone'])}</strong> &bull; {escape(ctx['brand_website'])}</div>
            </div>
          </div>
        </div>
      </div>
    </section>"""
    return html, ctx["labels"]["p01_title"]


# =============================================================================
# PAGE 2: PERSONAL DETAILS & COUNSELOR DETAILS + DISCLAIMER
# =============================================================================

def _page_02_personal_details(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    if ctx["student_photo_uri"]:
        photo_inner = f'<img src="{ctx["student_photo_uri"]}" alt="{escape(ctx["student_name"])}"/>'
    else:
        photo_inner = (
            f'<div style="text-align:center; padding:3mm;">'
            f'<div style="width:18mm;height:18mm;border-radius:50%;background:#1e3a8a;color:#fff;'
            f'font-size:16pt;font-weight:800;display:flex;align-items:center;justify-content:center;margin:0 auto 2mm auto;">'
            f'{escape(ctx["student_initials"])}</div>'
            f'<div style="font-size:7.6pt;color:#475569;font-weight:600;">{escape("ছবি সংযুক্ত নেই" if is_bn else "Student Photo")}</div>'
            f'</div>'
        )

    counselor_hdr = "কাউন্সেলরের বিবরণ (Counselor Details)" if is_bn else "Counselor Details"
    disclaimer_title = "গুরুত্বপূর্ণ ঘোষণা ও গোপনীয়তা (Disclaimer):" if is_bn else "Disclaimer & Scientific Guidance Notice:"
    disclaimer_text = (
        "এই প্রতিবেদনে প্রদত্ত তথ্য সম্পূর্ণ গোপনীয় এবং শুধুমাত্র শিক্ষার্থী ও (অপ্রাপ্তবয়স্ক হলে) বৈধ অভিভাবকের ব্যক্তিগত ব্যবহারের জন্য। "
        "সংগৃহীত আঙুলের ছাপ ও প্রশ্নমালার তথ্য শুধুমাত্র শিক্ষামূলক মূল্যায়ন ও নির্দেশনার কাজে ব্যবহৃত হয় এবং কোনো তৃতীয় পক্ষের সাথে শেয়ার করা হয় না। "
        "এই বিশ্লেষণ শিক্ষামূলক ও ক্যারিয়ার অনুসন্ধানের সহায়ক নির্দেশিকা হিসেবে প্রস্তুত করা হয়েছে; এটি কোনো চিকিৎসা বা ক্লিনিকাল মনোবৈজ্ঞানিক নির্ণয় নয়। "
        "যেকোনো গুরুত্বপূর্ণ শিক্ষাগত বা স্বাস্থ্যগত সিদ্ধান্তের ক্ষেত্রে অনুগ্রহ করে যোগ্য বিশেষজ্ঞ বা পরামর্শকের সাথে আলোচনা করুন।"
        if is_bn
        else
        "The information provided in this report is strictly confidential and belongs exclusively to the candidate (or legal guardian in the case of a minor). "
        "All biometric impressions and assessment responses are collected under informed voluntary consent and stored securely for generating this guidance report. "
        "The insights, learning styles, multiple intelligence profiles, and career options presented herein are indicative educational and counseling tools designed to encourage self-awareness and structured growth—they are not clinical medical, psychiatric, or fixed IQ diagnoses. "
        "Final educational and career decisions remain solely with the student and family in consultation with qualified educators or specialists."
    )

    body = f"""
    <div style="display:flex; gap:6mm; align-items:flex-start; margin-top:3mm; margin-bottom:2mm;">
      <div style="flex:1;">
        <div class="profile-row">
          <div class="profile-lbl">{escape('নাম :' if is_bn else 'Name :')}</div>
          <div class="profile-val">{escape(ctx['student_name'].upper())}</div>
        </div>
        <div class="profile-row">
          <div class="profile-lbl">{escape('অভিভাবকের নাম :' if is_bn else "Father's / Guardian :")}</div>
          <div class="profile-val">{escape(ctx['guardian_name'].upper())}</div>
        </div>
        <div class="profile-row">
          <div class="profile-lbl">{escape('জন্ম তারিখ :' if is_bn else 'Date of Birth :')}</div>
          <div class="profile-val">{escape(ctx['dob_str'])}</div>
        </div>
        <div class="profile-row">
          <div class="profile-lbl">{escape('মোবাইল নং :' if is_bn else 'Mobile No. :')}</div>
          <div class="profile-val">{escape(ctx['contact_phone'])}</div>
        </div>
        <div class="profile-row">
          <div class="profile-lbl">{escape('ঠিকানা :' if is_bn else 'Address :')}</div>
          <div class="profile-val" style="line-height:1.45;">{escape(ctx['student_address'])}</div>
        </div>
        <div class="profile-row">
          <div class="profile-lbl">{escape('বিশ্লেষণ নং :' if is_bn else 'Analysis Ref. :')}</div>
          <div class="profile-val">{escape(ctx['student_ref'])} &nbsp;&bull;&nbsp; {escape(ctx['assessment_date_str'])}</div>
        </div>
      </div>
      <div class="student-photo-box">{photo_inner}</div>
    </div>

    <div class="dm-sub-banner">{escape(counselor_hdr)}</div>

    <div style="margin-top:2.5mm; margin-bottom:3mm;">
      <div class="profile-row">
        <div class="profile-lbl">{escape('কাউন্সেলরের নাম :' if is_bn else 'Counselor Name :')}</div>
        <div class="profile-val">{escape(ctx['counsellor_name'].upper())}</div>
      </div>
      <div class="profile-row">
        <div class="profile-lbl">{escape('কেন্দ্রের নাম :' if is_bn else 'Centre / Org. :')}</div>
        <div class="profile-val">{escape(ctx['centre_name'])} ({escape(ctx['source_id'])})</div>
      </div>
      <div class="profile-row">
        <div class="profile-lbl">{escape('কেন্দ্রের ঠিকানা :' if is_bn else 'Address :')}</div>
        <div class="profile-val">{escape(ctx['centre_address'])}</div>
      </div>
      <div class="profile-row">
        <div class="profile-lbl">{escape('যোগাযোগ নং :' if is_bn else 'Contact No. :')}</div>
        <div class="profile-val">{escape(ctx['centre_phone'])}</div>
      </div>
    </div>

    <div class="disclaimer-box">
      <strong style="color:#1e3a8a;">{escape(disclaimer_title)}</strong> {escape(disclaimer_text)}
    </div>"""
    title = "ব্যক্তিগত তথ্য ও কাউন্সেলর পরিচিতি" if is_bn else "Personal Details"
    return render_page_shell(ctx, title, body, page_no=2, show_strip=False), ctx["labels"]["p02_title"]


# =============================================================================
# PAGE 3: WELCOME LETTER
# =============================================================================

def _page_03_welcome(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    name = escape(ctx["student_name"])
    brand = escape(ctx["brand_name"])

    if is_bn:
        letter_html = f"""
        <p style="font-size:11.5pt; font-weight:700; color:#1e3a8a; margin-top:4mm;">প্রিয় {name},</p>
        <p><strong>{brand}</strong>-এর পক্ষ থেকে আপনাকে আন্তরিক অভিনন্দন ও শুভেচ্ছা! নিজেকে আরও গভীরভাবে জানার এবং নিজের সুপ্ত সম্ভাবনা আবিষ্কারের এই গুরুত্বপূর্ণ পদক্ষেপ গ্রহণের জন্য আমরা আপনাকে সাধুবাদ জানাই।</p>
        <p>পৃথিবীর প্রতিটি শিক্ষার্থীই অনন্য—প্রত্যেকের শেখার ধরন, চিন্তার ভঙ্গি, আগ্রহ এবং সৃজনশীল শক্তির একটি নিজস্ব সমন্বয় রয়েছে। আমরা প্রায়ই নিজের দুর্বল দিকগুলো নিয়ে চিন্তিত থাকি, কিন্তু সঠিক দিকনির্দেশনার অভাবে নিজের সবচেয়ে বড় শক্তিগুলোকে চিনতে পারি না।</p>
        <p>এই ৩৪-পৃষ্ঠার বিস্তৃত প্রতিবেদনে আপনার <strong>বহুমুখী বুদ্ধিমত্তা (Multiple Intelligences)</strong>, <strong>শেখার ধরন (Visual, Auditory, Kinesthetic)</strong>, <strong>মস্তিষ্কের প্রাধান্য</strong>, <strong>ব্যক্তিত্বের ধরন (DISC ও পাখি প্রোফাইল)</strong>, <strong>সহ-শিক্ষা কার্যক্রম</strong> এবং <strong>১৭টি সম্ভাবনাময় ক্যারিয়ার ক্ষেত্র</strong> সুশৃঙ্খলভাবে তুলে ধরা হয়েছে।</p>
        <p>এই প্রতিবেদনটি কোনো সীমাবদ্ধতা নয়—বরং এটি আপনার, আপনার অভিভাবক এবং শিক্ষকদের জন্য একটি ব্যবহারিক রোডম্যাপ। সঠিক অভ্যাস, নিয়মিত অনুশীলন এবং ইতিবাচক পরামর্শের মাধ্যমে প্রতিটি শিক্ষার্থীই তার কাঙ্ক্ষিত লক্ষ্যে পৌঁছাতে পারে।</p>
        <p>আপনার উজ্জ্বল, আত্মবিশ্বাসী ও সফল ভবিষ্যতের জন্য আমাদের আন্তরিক শুভকামনা রইল।</p>"""
        sign_html = f"""
        <div style="margin-top:6mm;">
          <div style="font-weight:700; color:#334155;">আন্তরিক শুভেচ্ছান্তে,</div>
          <div style="font-size:11.5pt; font-weight:800; color:#1e3a8a; margin-top:1.5mm;">{brand} অ্যাকাডেমিক কাউন্সেলিং টিম</div>
          <div style="font-size:8.6pt; color:#64748b;">{escape(ctx['centre_name'])} &bull; {escape(ctx['assessment_date_str'])}</div>
        </div>"""
    else:
        letter_html = f"""
        <p style="font-size:11.5pt; font-weight:700; color:#1e3a8a; margin-top:4mm;">Dear {name},</p>
        <p><strong>Congratulations!</strong> On behalf of the entire <strong>{brand}</strong> guidance team, we warmly congratulate you on taking this thoughtful step toward understanding your unique strengths, learning style, and future potential.</p>
        <p>Every individual is born with a distinctive blend of curiosity, intelligence, creativity, and personality. Too often, students and families spend years trying to fit into a single one-size-fits-all mold—without first discovering how a learner naturally thinks, absorbs information, communicates, and excels.</p>
        <p>This comprehensive 34-page <strong>{brand} Potential &amp; Multiple Intelligence Report</strong> brings together your <strong>10-Compartment Brain Function Map</strong>, all <strong>8 Multiple Intelligences</strong> with practical improvement strategies, <strong>Extracurricular Alignments</strong>, <strong>4 Composite Quotients (IQ, EQ, CQ, AQ)</strong>, <strong>17 Career Pathways</strong>, <strong>Brain Dominance</strong>, <strong>VAK Learning Styles</strong>, and your <strong>DISC &amp; Bird Personality Profile</strong>.</p>
        <p>Please read this report together with your parents, guardians, and certified counselor as an empowering compass—not a fixed label. When natural strengths are paired with steady daily habits and supportive mentorship, remarkable academic and personal growth follows.</p>
        <p>We are honored to be a trusted partner in your educational journey and wish you joyful learning and lasting success ahead.</p>"""
        sign_html = f"""
        <div style="margin-top:6mm;">
          <div style="font-weight:700; color:#334155;">With warm regards,</div>
          <div style="font-size:11.5pt; font-weight:800; color:#1e3a8a; margin-top:1.5mm;">The Academic Guidance &amp; Counseling Team</div>
          <div style="font-size:8.8pt; color:#0d9488; font-weight:700;">{brand} ({escape(ctx['centre_name'])})</div>
          <div style="font-size:8.4pt; color:#64748b;">Issued on {escape(ctx['assessment_date_str'])}</div>
        </div>"""

    stamp_svg = """
    <svg viewBox="0 0 180 68" width="155" height="58" xmlns="http://www.w3.org/2000/svg" style="transform:rotate(-8deg);">
      <rect x="4" y="4" width="172" height="60" rx="8" fill="#fef2f2" stroke="#dc2626" stroke-width="3" stroke-dasharray="6 3"/>
      <rect x="10" y="10" width="160" height="48" rx="5" fill="none" stroke="#dc2626" stroke-width="1.6"/>
      <text x="90" y="38" text-anchor="middle" font-size="16" font-weight="800" fill="#dc2626" letter-spacing="1.6" font-family="sans-serif">CONFIDENTIAL</text>
      <text x="90" y="51" text-anchor="middle" font-size="8" font-weight="700" fill="#991b1b" font-family="sans-serif">PERSONAL STUDENT REPORT</text>
    </svg>"""

    body = f"""
    <div style="padding:3mm 4mm; font-size:10pt; line-height:1.56; color:#1e293b; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        {letter_html}
      </div>
      <div style="display:flex; justify-content:space-between; align-items:flex-end; border-top:1.5px solid #e2e8f0; padding-top:4mm; margin-top:5mm;">
        {sign_html}
        <div>{stamp_svg}</div>
      </div>
    </div>"""
    title = "স্বাগত পত্র (Welcome Letter)" if is_bn else "Welcome Letter"
    return render_page_shell(ctx, title, body, page_no=3), ctx["labels"]["p03_title"]


# =============================================================================
# PAGE 4: ABOUT DERMATOGLYPHICS & REFERENCES
# =============================================================================

def _page_04_about_dermatoglyphics(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    refs = [
        ("Prof. Harold Cummins & Charles Midlo (1943)", "Finger Prints, Palms and Soles: An Introduction to Dermatoglyphics — foundational morphological taxonomy of Arch, Loop, and Whorl ridge configurations."),
        ("Dr. Howard Gardner (1983, Harvard University)", "Frames of Mind: The Theory of Multiple Intelligences — landmark educational framework recognizing 8 distinct human intelligences beyond a single narrow exam score."),
        ("Dr. Thomas Armstrong (2009)", "Multiple Intelligences in the Classroom — practical classroom and home strategies translating each intelligence into daily student study habits."),
        ("Dr. William Moulton Marston (1928) & Dr. Gary Couture", "DISC Behavioral Model & Bird Profiling — four core communication and collaboration styles (Dominant/Eagle, Influential/Peacock, Steady/Dove, Compliant/Owl)."),
        ("Prof. Roger W. Sperry (Nobel Laureate, 1981)", "Hemispheric Functional Specialization — research on analytical/sequential processing and holistic/spatial processing across left and right cerebral networks."),
        ("Neil Fleming & Colleen Mills (1992)", "VAK / VARK Multimodal Learning Preferences — practical study strategies tailored for Visual, Auditory, and Kinesthetic engagement."),
    ]
    refs_html = "".join(
        f'<div style="padding:2mm 2.8mm; border-left:3.5px solid #2563eb; background:#f8fafc; margin-bottom:2.2mm; border-radius:0 5px 5px 0;">'
        f'<div style="font-size:9pt; font-weight:700; color:#1e3a8a;">{escape(auth)}</div>'
        f'<div style="font-size:8.3pt; color:#334155; margin-top:0.5mm;">{escape(desc)}</div>'
        f'</div>'
        for auth, desc in refs
    )

    intro = (
        """
        <p style="margin:0 0 2.5mm 0;"><strong>ডার্মাটোগ্লিফিকস (Dermatoglyphics)</strong> হলো আঙুলের ডগা ও হাতের তালুর সূক্ষ্ম রেখার (epidermal ridges) বৈজ্ঞানিক পর্যবেক্ষণ ও শ্রেণিবিন্যাস। গ্রিক শব্দ <em>Derma</em> (ত্বক) এবং <em>Glyphe</em> (খোদাইকৃত নকশা) থেকে এই শব্দের উৎপত্তি।</p>
        <p style="margin:0 0 2.5mm 0;">গর্ভাবস্থার ১৩তম থেকে ১৯তম সপ্তাহের মধ্যে ভ্রূণের ত্বকের রেখাগুলো স্থায়ীভাবে গঠিত হয় এবং সারাজীবন অপরিবর্তিত থাকে। পৃথিবীতে কোনো দুইজন মানুষের আঙুলের ছাপ হুবহু এক হয় না।</p>
        <p style="margin:0 0 3mm 0;"><strong>টিচারমিত্র সমন্বিত পদ্ধতি:</strong> আমরা আঙুলের ছাপের শারীরবৃত্তীয় নথিকরণের পাশাপাশি শিক্ষার্থীর সুশৃঙ্খল প্রশ্নমালা, শেখার অভ্যাস, বহু-বুদ্ধিমত্তা (Dr. Howard Gardner) এবং অভিজ্ঞ কাউন্সেলরের পর্যবেক্ষণ যুক্ত করে একটি স্বচ্ছ ও বাস্তবসম্মত নির্দেশিকা তৈরি করি।</p>
        """
        if is_bn
        else
        """
        <p style="margin:0 0 2.5mm 0;"><strong>Dermatoglyphics</strong> (from the Greek <em>derma</em> meaning skin and <em>glyphe</em> meaning carving) is the formal study and anatomical classification of epidermal ridge patterns found on fingertips, palms, and soles.</p>
        <p style="margin:0 0 2.5mm 0;">Epidermal ridges form permanently between the 13th and 19th weeks of prenatal development alongside early ectodermal growth. Every individual carries a one-of-a-kind ridge signature—no two people, not even identical twins, share the exact same fingerprint configurations.</p>
        <p style="margin:0 0 3mm 0;"><strong>The TeacherMitra Integrated Approach:</strong> Modern educational guidance combines objective morphological pattern recording with Dr. Howard Gardner's Multiple Intelligences framework, VAK multimodal study science, DISC behavioral reflection, and structured counselor intake—giving families practical, encouraging, and transparent insights for lifelong growth.</p>
        """
    )

    body = f"""
    <div style="font-size:9.3pt; line-height:1.48; color:#1e293b; margin-top:1.5mm;">
      {intro}
      <div style="background:linear-gradient(90deg,#1e3a8a,#2563eb); color:#fff; font-weight:700; font-size:9.8pt; padding:1.8mm 3.5mm; border-radius:5px; margin:2mm 0 2.6mm 0;">
        {escape('গুরুত্বপূর্ণ গবেষণা ও তাত্ত্বিক ভিত্তি (Key References & Frameworks)' if is_bn else 'Key Scientific & Educational References')}
      </div>
      {refs_html}
    </div>"""
    title = "ডার্মাটোগ্লিফিকস ও গবেষণা পরিচিতি" if is_bn else "About Dermatoglyphics & References"
    return render_page_shell(ctx, title, body, page_no=4), ctx["labels"]["p04_title"]


# =============================================================================
# PAGE 5: BRAIN LOBES & THEIR FUNCTIONS
# =============================================================================

def _page_05_brain_lobes(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    lobes_uri = load_static_image_uri("brain_lobes_anatomy.jpg")
    hemi_uri = load_static_image_uri("brain_hemispheres_top.jpg")

    lobe_cards = [
        ("Frontal Lobe", "#db2777", "#fdf2f8", "Executive planning, decision-making, self-awareness, goal setting & behavioral control"),
        ("Motor Cortex", "#dc2626", "#fef2f2", "Voluntary movement coordination, fine hand dexterity & gross athletic agility"),
        ("Sensory Cortex", "#d97706", "#fffbeb", "Touch, tactile perception, spatial sensation & physical awareness"),
        ("Parietal Lobe", "#16a34a", "#f0fdf4", "Spatial reasoning, arithmetic processing, perception & connecting multi-sensory inputs"),
        ("Temporal Lobe", "#ca8a04", "#fefce8", "Auditory processing, spoken language, rhythm, music & long-term verbal memory"),
        ("Occipital Lobe", "#0284c7", "#f0f9ff", "Visual interpretation, reading patterns, colors, shapes, maps & artistic appreciation"),
    ]
    lobe_grid = "".join(
        f'<div style="border:1.2px solid {col}; background:{bg}; border-radius:6px; padding:1.8mm 2.4mm;">'
        f'<div style="font-size:8.6pt; font-weight:800; color:{col}; margin-bottom:0.5mm;">{escape(name)}</div>'
        f'<div style="font-size:7.8pt; color:#1e293b; line-height:1.3;">{escape(desc)}</div>'
        f'</div>'
        for name, col, bg, desc in lobe_cards
    )

    body = f"""
    <div style="text-align:center; font-size:9.5pt; font-weight:700; color:#1e3a8a; margin-bottom:2mm;">
      {escape('মানব মস্তিষ্কের প্রধান লোবসমূহ এবং তাদের নির্দিষ্ট কার্যাবলি' if is_bn else 'The human brain is organized into specialized lobes—each playing a distinct role in learning.')}
    </div>

    <div style="display:flex; gap:4mm; align-items:center; margin-bottom:2.8mm;">
      <div style="width:45%; text-align:center;">
        <img src="{lobes_uri}" alt="Brain Lobes Diagram" style="max-width:100%; max-height:58mm; object-fit:contain;"/>
      </div>
      <div style="width:55%; display:grid; grid-template-columns:1fr 1fr; gap:2mm;">
        {lobe_grid}
      </div>
    </div>

    <div style="border-top:1.4px solid #cbd5e1; padding-top:2.8mm; margin-top:1mm;">
      <div style="font-size:9.3pt; font-weight:700; color:#1e3a8a; margin-bottom:2mm; text-align:center;">
        {escape('বাম ও ডান মস্তিষ্কের গোলার্ধ — ১০টি কর্ম-বিভাগের সমন্বয়' if is_bn else 'Left & Right Hemispheres — Cross-Body Coordination & 10 Functional Compartments')}
      </div>

      <div style="display:flex; gap:4.5mm; align-items:center;">
        <div style="width:48%; border:1.4px solid #93c5fd; border-radius:8px; padding:2.5mm; background:#f8fafc;">
          <div style="display:flex; align-items:center; gap:2mm;">
            <div style="flex:1; font-size:7.8pt; color:#1e3a8a; line-height:1.4;">
              <strong style="display:block; font-size:8.4pt; margin-bottom:0.8mm;">LEFT HEMISPHERE</strong>
              &bull; Controls Right Hand<br/>
              &bull; Logic &amp; Mathematics<br/>
              &bull; Language &amp; Writing<br/>
              &bull; Sequential Analysis<br/>
              &bull; Linear Thinking
            </div>
            <img src="{hemi_uri}" alt="Left and Right Brain Hemispheres" style="width:27mm; height:27mm; object-fit:contain; flex-shrink:0;"/>
            <div style="flex:1; font-size:7.8pt; color:#9a3412; line-height:1.4; text-align:right;">
              <strong style="display:block; font-size:8.4pt; margin-bottom:0.8mm;">RIGHT HEMISPHERE</strong>
              Controls Left Hand &bull;<br/>
              Imagination &amp; Art &bull;<br/>
              Music &amp; Rhythm &bull;<br/>
              Spatial 3D Vision &bull;<br/>
              Holistic Thinking &bull;
            </div>
          </div>
        </div>

        <div style="flex:1; font-size:8.7pt; color:#1e293b; line-height:1.46;">
          <p style="margin:0 0 2mm 0;">Within the five major cerebral lobes, the <strong>Left Hemisphere</strong> and <strong>Right Hemisphere</strong> specialize in complementary functions—forming <strong>10 distinct functional compartments</strong> (5 Left + 5 Right).</p>
          <p style="margin:0;">Every learner displays a unique balance across these 10 areas. Stronger areas feel energizing and effortless, while quieter areas simply grow faster when supported with structured study techniques, patience, and multi-sensory practice.</p>
        </div>
      </div>
    </div>

    <table class="dm-matrix" style="margin-top:auto; font-size:8.2pt;">
      <thead>
        <tr>
          <th style="width:22%;">Brain Lobe</th>
          <th style="width:39%;">Left Hemisphere (Analytical &amp; Execution)</th>
          <th style="width:39%;">Right Hemisphere (Creative &amp; Spatial)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td style="font-weight:700; text-align:center; color:#1e3a8a;">Pre-Frontal (ACTION)</td><td>Intrapersonal focus, goal setting, planning &amp; self-discipline</td><td>Interpersonal leadership, communication, vision &amp; teamwork</td></tr>
        <tr><td style="font-weight:700; text-align:center; color:#1e3a8a;">Post-Frontal (THINK)</td><td>Logical analysis, mathematics, grammar &amp; conceptual reasoning</td><td>Visualization, 3D imagination, innovation &amp; idea generation</td></tr>
        <tr><td style="font-weight:700; text-align:center; color:#1e3a8a;">Parietal (TACTILE)</td><td>Fine motor dexterity, handwriting, precision crafts &amp; instruments</td><td>Gross motor agility, athletics, dance &amp; full-body coordination</td></tr>
        <tr><td style="font-weight:700; text-align:center; color:#1e3a8a;">Temporal (AUDITORY)</td><td>Spoken &amp; written language, vocabulary, verbal memory &amp; comprehension</td><td>Music appreciation, pitch, rhythm, tone &amp; emotional listening</td></tr>
        <tr><td style="font-weight:700; text-align:center; color:#1e3a8a;">Occipital (VISUAL)</td><td>Observation detail, reading accuracy &amp; naturalistic classification</td><td>Visual aesthetics, colors, art appreciation, maps &amp; design sense</td></tr>
      </tbody>
    </table>"""
    title = "মস্তিষ্কের লোব ও তাদের কার্যাবলি" if is_bn else "Brain Lobes & Their Functions"
    return render_page_shell(ctx, title, body, page_no=5), ctx["labels"]["p05_title"]


# =============================================================================
# PAGE 6: EPIDERMAL RIDGE DEVELOPMENT & STUDENT'S REVIEWED 10-FINGER RECORD
# (Respectful, scientifically grounded replacement for reference PDF's Page 6!)
# =============================================================================

def _page_06_ridge_and_fingerprints(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    right_order = ["R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE"]
    left_order = ["L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"]

    def _render_hand_row(codes: List[str], hand_title: str, hdr_color: str) -> str:
        cards = []
        for idx, code in enumerate(codes, start=1):
            rec = ctx["finger_records"][code]
            if rec["image_uri"]:
                img_html = f'<img src="{rec["image_uri"]}" alt="{escape(rec["label"])}" style="max-width:100%; max-height:22mm; object-fit:contain;"/>'
            else:
                img_html = '<div style="font-size:7.2pt; color:#94a3b8; text-align:center;">No Image<br/>Captured</div>'
            rc_str = f" • RC {rec['ridge_count']}" if rec["ridge_count"] else ""
            pat_col = {"WHORL": "#1d4ed8", "LOOP": "#0d9488", "ARCH": "#7c3aed"}.get(rec["pattern"], "#64748b")
            cards.append(f"""
            <div style="flex:1; border:1.1px solid #cbd5e1; border-radius:6px; overflow:hidden; background:#ffffff;">
              <div style="background:{hdr_color}; color:#fff; font-size:7.5pt; font-weight:700; text-align:center; padding:1mm 0.8mm;">
                {escape(rec['label'])}
              </div>
              <div style="height:24mm; background:#f8fafc; display:flex; align-items:center; justify-content:center; padding:1mm; border-bottom:1px solid #e2e8f0;">
                {img_html}
              </div>
              <div style="padding:1.2mm 1mm; text-align:center;">
                <span style="display:inline-block; background:{pat_col}; color:#fff; font-size:7.4pt; font-weight:700; padding:0.4mm 1.8mm; border-radius:3px;">
                  {escape(rec['badge_code'])} &mdash; {escape(rec['pattern_display'])}
                </span>
                <div style="font-size:6.8pt; color:#475569; margin-top:0.5mm;">{escape(rec['quality_status'])}{escape(rc_str)}</div>
              </div>
            </div>""")
        return f"""
        <div style="margin-bottom:2.6mm;">
          <div style="font-size:8.8pt; font-weight:700; color:{hdr_color}; margin-bottom:1.2mm;">{escape(hand_title)}</div>
          <div style="display:flex; gap:2mm;">{''.join(cards)}</div>
        </div>"""

    # 3 Pattern type legend badges
    patterns_legend = """
    <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:2.5mm; margin-bottom:3mm;">
      <div style="border:1.2px solid #93c5fd; background:#eff6ff; border-radius:6px; padding:2mm 2.6mm;">
        <div style="font-size:8.6pt; font-weight:800; color:#1d4ed8;">Whorl (W) &mdash; 2+ Deltas</div>
        <div style="font-size:7.7pt; color:#334155; margin-top:0.5mm;">Concentric spiral or circular ridge flow around a central core with two triradii/deltas.</div>
      </div>
      <div style="border:1.2px solid #99f6e4; background:#f0fdfa; border-radius:6px; padding:2mm 2.6mm;">
        <div style="font-size:8.6pt; font-weight:800; color:#0f766e;">Loop (L / R) &mdash; 1 Delta</div>
        <div style="font-size:7.7pt; color:#334155; margin-top:0.5mm;">Recurving ridges entering and exiting on the same side (Ulnar or Radial) with one delta.</div>
      </div>
      <div style="border:1.2px solid #d8b4fe; background:#faf5ff; border-radius:6px; padding:2mm 2.6mm;">
        <div style="font-size:8.6pt; font-weight:800; color:#7c3aed;">Arch (A) &mdash; 0 Deltas</div>
        <div style="font-size:7.7pt; color:#334155; margin-top:0.5mm;">Smooth wave-like or tented ridges flowing continuously from one side to the other.</div>
      </div>
    </div>"""

    fp = ctx["fp_summary"]
    dist = fp["pattern_distribution"]
    summary_strip = f"""
    <div style="background:#f8fafc; border:1.2px solid #cbd5e1; border-radius:6px; padding:2mm 3.2mm; display:flex; justify-content:space-between; align-items:center; font-size:8.4pt; margin-top:auto;">
      <div><strong>Reviewed Impressions:</strong> {fp['classified_count']} / 10 Classified</div>
      <div><strong>Whorls:</strong> {dist.get('WHORL', 0)} &nbsp;|&nbsp; <strong>Loops:</strong> {dist.get('LOOP', 0)} &nbsp;|&nbsp; <strong>Arches:</strong> {dist.get('ARCH', 0)}</div>
      <div style="color:#0f766e; font-weight:700;">Consent Verified &bull; Private Storage</div>
    </div>"""

    body = f"""
    <div style="font-size:8.8pt; color:#1e293b; line-height:1.42; margin-bottom:2.6mm;">
      Epidermal skin ridges form permanently during weeks 13–19 of prenatal development and remain unchanged throughout life. Below are the three fundamental morphological pattern families and <strong>{escape(ctx['student_name'])}'s</strong> reviewed 10-digit biometric impressions captured under verified consent.
    </div>
    {patterns_legend}
    {_render_hand_row(right_order, 'Right Hand Impressions (R1–R5 • Associated with Left Hemisphere Analytical Controls)' if not is_bn else 'ডান হাতের আঙুলের ছাপ (R1–R5)', '#1e3a8a')}
    {_render_hand_row(left_order, 'Left Hand Impressions (L1–L5 • Associated with Right Hemisphere Creative Controls)' if not is_bn else 'বাম হাতের আঙুলের ছাপ (L1–L5)', '#0f766e')}
    {summary_strip}"""
    title = "আঙুলের ছাপ গঠন ও ১০-আঙুলের নথি" if is_bn else "Epidermal Ridge Patterns & 10-Finger Record"
    return render_page_shell(ctx, title, body, page_no=6), ctx["labels"]["p06_title"]


# =============================================================================
# PAGE 7: MY INNATE & MULTIPLE INTELLIGENCES (10-COMPARTMENT BRAIN MAP)
# =============================================================================

def _page_07_brain_map(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    lbl = ctx["labels"]
    comps = ctx["compartments"]
    rows_spec = [
        ("L1", "R1", "ACTION"),
        ("L2", "R2", "THINK"),
        ("L3", "R3", "TACTILE"),
        ("L4", "R4", "AUDITORY"),
        ("L5", "R5", "VISUAL"),
    ]

    table_rows = []
    for idx, (l_key, r_key, lobe_name) in enumerate(rows_spec):
        lc = comps[l_key]
        rc = comps[r_key]
        l_subs = "<br/>".join(escape(s) for s in lc["sub_lines"])
        r_subs = "<br/>".join(escape(s) for s in rc["sub_lines"])

        # Add bold L / R watermarks on the middle row (TACTILE) just like Page 7 of reference PDF!
        lr_left = '<div style="font-size:26pt;font-weight:900;color:#0284c7;opacity:0.28;line-height:1;">L</div>' if idx == 2 else ""
        lr_right = '<div style="font-size:26pt;font-weight:900;color:#ea580c;opacity:0.28;line-height:1;">R</div>' if idx == 2 else ""

        table_rows.append(f"""
        <tr>
          <td style="width:27%; text-align:left;">
            <div class="comp-title">{escape(lc['title'])}</div>
            <div class="comp-list">{l_subs}</div>
          </td>
          <td style="width:12%; text-align:center;">
            <span class="comp-pill" style="background:{lc['band_color']};">{escape(lc['pct_str'])}</span>
            <span class="comp-code" style="background:{lc['band_color']}; opacity:0.9;">{escape(lc['pattern_code'])}</span>
          </td>
          <td style="width:22%; text-align:center; background:linear-gradient(90deg,#eff6ff 0%,#f5f3ff 50%,#fff7ed 100%); border-left:1px dashed #cbd5e1; border-right:1px dashed #cbd5e1;">
            <div style="display:flex; align-items:center; justify-content:center; gap:2mm;">
              {lr_left}
              <div class="lobe-center-pill">{escape(lobe_name)}</div>
              {lr_right}
            </div>
          </td>
          <td style="width:12%; text-align:center;">
            <span class="comp-pill" style="background:{rc['band_color']};">{escape(rc['pct_str'])}</span>
            <span class="comp-code" style="background:{rc['band_color']}; opacity:0.9;">{escape(rc['pattern_code'])}</span>
          </td>
          <td style="width:27%; text-align:right;">
            <div class="comp-title">{escape(rc['title'])}</div>
            <div class="comp-list">{r_subs}</div>
          </td>
        </tr>""")

    legend_html = f"""
    <div style="display:flex; justify-content:space-around; align-items:center; padding:2.6mm 2mm; margin:1.5mm 0; border:1px solid #e2e8f0; border-radius:6px; background:#f8fafc; font-size:8.6pt; font-weight:700;">
      <div style="display:flex; align-items:center; gap:2mm;">
        <span style="display:inline-block; width:10mm; height:5mm; background:#15803d; border-radius:4px;"></span>
        <span>{escape(lbl['strength'])}</span>
      </div>
      <div style="display:flex; align-items:center; gap:2mm;">
        <span style="display:inline-block; width:10mm; height:5mm; background:#1d4ed8; border-radius:4px;"></span>
        <span>{escape(lbl['average'])}</span>
      </div>
      <div style="display:flex; align-items:center; gap:2mm;">
        <span style="display:inline-block; width:10mm; height:5mm; background:#dc2626; border-radius:4px;"></span>
        <span>{escape(lbl['needs_focus'])}</span>
      </div>
      <div style="display:flex; align-items:center; gap:2mm;">
        <span style="display:inline-block; width:10mm; height:5mm; background:#7c3aed; border-radius:4px;"></span>
        <span>{escape(lbl['open_potential'])}</span>
      </div>
    </div>"""

    lt = ctx["lobe_totals_str"]
    pending_banner = ""
    if not ctx["has_profile_data"]:
        pending_banner = (
            '<div style="background:#fef3c7; border:1px solid #f59e0b; color:#92400e; border-radius:5px; '
            'padding:1.8mm 3mm; font-size:8.3pt; margin-bottom:2mm; text-align:center; font-weight:600;">'
            'Intake questionnaire or ridge-count profile is currently pending. Complete the questionnaire or ridge review to populate compartment percentages.'
            '</div>'
        )

    body = f"""
    {pending_banner}
    <div style="display:flex; justify-content:space-between; font-size:8pt; font-weight:800; color:#475569; padding:0 1mm 1.2mm 1mm;">
      <span style="color:#1e3a8a;">&#9664; LEFT HEMISPHERE DOMAINS (L1–L5)</span>
      <span style="color:#4338ca;">5 FUNCTIONAL LOBES</span>
      <span style="color:#c2410c;">RIGHT HEMISPHERE DOMAINS (R1–R5) &#9654;</span>
    </div>
    <table class="brain-map-table">
      {''.join(table_rows)}
    </table>
    {legend_html}
    <table class="lobe-summary-tbl">
      <thead>
        <tr>
          <th>ACTION</th>
          <th>THINK</th>
          <th>TACTILE</th>
          <th>AUDITORY</th>
          <th>VISUAL</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td>{escape(lt['ACTION'])}</td>
          <td>{escape(lt['THINK'])}</td>
          <td>{escape(lt['TACTILE'])}</td>
          <td>{escape(lt['AUDITORY'])}</td>
          <td>{escape(lt['VISUAL'])}</td>
        </tr>
      </tbody>
    </table>"""
    title = "আমার সহজাত ও বহুমুখী বুদ্ধিমত্তা মানচিত্র" if is_bn else "My Innate & Multiple Intelligences"
    return render_page_shell(ctx, title, body, page_no=7), ctx["labels"]["p07_title"]


# =============================================================================
# PAGE 8: DR. HOWARD GARDNER & THEORY OF MULTIPLE INTELLIGENCES (4x2 GRID)
# =============================================================================

def _page_08_gardner_mi_overview(ctx: Dict[str, Any]) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    # Reference order: 1. Interpersonal, 2. Intrapersonal, 3. Musical, 4. Visual, 5. Kinesthetic, 6. Linguistic, 7. Logical, 8. Naturalist
    grid_order = [
        "interpersonal", "intrapersonal", "musical", "visual",
        "kinesthetic", "linguistic", "logical", "naturalist",
    ]
    by_key = {d["key"]: d for d in ctx["mi_domains"]}
    grid_sub = {
        "interpersonal": "People & Teamwork",
        "intrapersonal": "Self-Awareness & Goals",
        "musical": "Rhythm & Sound",
        "visual": "Art & 3D Vision",
        "kinesthetic": "Body & Hands-On",
        "linguistic": "Words & Expression",
        "logical": "Numbers & Logic",
        "naturalist": "Nature & Observation",
    }
    cards_html = []
    for idx, k in enumerate(grid_order, start=1):
        dom = by_key[k]
        num_str = to_bengali_digits(idx) if is_bn else str(idx)
        photo_uri = get_mi_photo_uri(k)
        visual_html = (
            f'<img src="{photo_uri}" alt="{escape(dom["short"])}" style="width:100%; height:44mm; object-fit:cover; display:block;"/>'
            if photo_uri
            else f'<div style="height:44mm; display:flex; align-items:center; justify-content:center; background:#f8fafc;">{render_mi_editorial_svg(k, size=92)}</div>'
        )
        cards_html.append(f"""
        <div style="border:1.4px solid #cbd5e1; border-radius:9px; overflow:hidden; background:#ffffff; box-shadow:0 2px 6px rgba(15,23,42,0.06); display:flex; flex-direction:column;">
          <div style="position:relative; border-bottom:2px solid {dom['accent']};">
            {visual_html}
          </div>
          <div style="padding:2.6mm 2mm 3mm 2mm; text-align:center; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:1.4mm; flex:1;">
            <div style="font-size:9pt; font-weight:800; color:#0f172a; line-height:1.2;">
              {num_str}. {escape(dom['short'])}
            </div>
            <div style="font-size:7.6pt; color:#475569;">{escape(grid_sub[k])}</div>
            <div style="background:{dom['color']}; color:#ffffff; font-size:8.8pt; font-weight:800; padding:0.9mm 3.8mm; border-radius:999px; margin-top:0.6mm;">
              {escape(dom['pct_str'])}
            </div>
          </div>
        </div>""")

    gardner_uri = load_static_image_uri("portrait_gardner.jpg")
    gardner_photo = (
        f'<div style="width:27mm; text-align:center; flex-shrink:0;">'
        f'<img src="{gardner_uri}" alt="Dr. Howard Gardner" style="width:27mm; height:32mm; object-fit:cover; object-position:top center; border-radius:8px; border:2px solid #1e3a8a; display:block; box-shadow:0 2px 8px rgba(15,23,42,0.14);"/>'
        f'<div style="font-size:7pt; font-weight:700; color:#1e3a8a; margin-top:1mm;">Harvard • 1983</div>'
        f'</div>'
        if gardner_uri else ""
    )

    bio_text = (
        """
        <p style="margin:0 0 2mm 0;"><strong>ড. হাওয়ার্ড গার্ডনার</strong> (হার্ভার্ড বিশ্ববিদ্যালয়) ১৯৮৩ সালে তাঁর বিখ্যাত গ্রন্থ <em>Frames of Mind</em>-এ <strong>বহুমুখী বুদ্ধিমত্তা তত্ত্ব (Theory of Multiple Intelligences)</strong> প্রকাশ করেন।</p>
        <p style="margin:0;">তাঁর মতে, বুদ্ধিমত্তা কোনো একটি একক পরীক্ষা বা নম্বরে সীমাবদ্ধ নয়; বরং প্রতিটি মানুষের মধ্যে ৮টি ভিন্ন বুদ্ধিমত্তার অনন্য সমন্বয় কাজ করে—যার সঠিক বিকাশ একজন শিক্ষার্থীকে জীবন ও কর্মক্ষেত্রে সফল করে তোলে।</p>
        """
        if is_bn
        else
        """
        <p style="margin:0 0 2mm 0;"><strong>Dr. Howard Gardner</strong>, Professor of Cognition and Education at Harvard University, introduced the landmark <strong>Theory of Multiple Intelligences</strong> in his 1983 work <em>Frames of Mind</em>.</p>
        <p style="margin:0;">Dr. Gardner demonstrated that human potential cannot be reduced to a single traditional exam score. Instead, every learner possesses a rich constellation of <strong>8 distinct intelligences</strong>—all of which can be nurtured, strengthened, and combined throughout life.</p>
        """
    )

    body = f"""
    <div style="display:flex; gap:4.5mm; align-items:center; background:#f8fafc; border:1.3px solid #cbd5e1; border-radius:8px; padding:2.8mm 3.8mm; margin-bottom:3.6mm;">
      {gardner_photo}
      <div style="flex:1; font-size:9.1pt; line-height:1.48; color:#1e293b;">
        <div style="font-size:11pt; font-weight:800; color:#1e3a8a; margin-bottom:1.2mm;">Dr. Howard Gardner &mdash; 8 Multiple Intelligences</div>
        {bio_text}
      </div>
    </div>

    <div style="display:grid; grid-template-columns:repeat(4, 1fr); gap:3.2mm; align-content:start;">
      {''.join(cards_html)}
    </div>"""
    title = "বহুমুখী বুদ্ধিমত্তা তত্ত্ব (ড. হাওয়ার্ড গার্ডনার)" if is_bn else "Theory of Multiple Intelligences"
    return render_page_shell(ctx, title, body, page_no=8), ctx["labels"]["p08_title"]


# =============================================================================
# PAGES 9–16: 8 DEDICATED INDIVIDUAL MULTIPLE INTELLIGENCE DEEP-DIVE PAGES
# =============================================================================

def _page_mi_detail(ctx: Dict[str, Any], mi_idx: int, page_no: int) -> Tuple[str, str]:
    is_bn = ctx["is_bn"]
    lbl = ctx["labels"]
    dom = ctx["mi_domains"][mi_idx]

    desc_html = "".join(f"<p>{escape(p)}</p>" for p in dom["desc"])
    rem_items = "".join(f"<li>{escape(tip)}</li>" for tip in dom["remedies"])
    rem_hdr = (
        f"{lbl['remedies_prefix']} {dom['short']}"
        if is_bn
        else f"{lbl['remedies_prefix']} {dom['short']} Intelligence"
    )
    chart_svg = render_mi_8bar_chart(ctx["mi_domains"], highlight_key=dom["key"], is_bn=is_bn)

    mi_photo_uri = get_mi_photo_uri(dom["key"])
    mi_visual = (
        f'<img src="{mi_photo_uri}" alt="{escape(dom["short"])}" style="width:100%; height:35mm; object-fit:cover; border-radius:7px; display:block;"/>'
        if mi_photo_uri
        else render_mi_editorial_svg(dom["key"], size=112)
    )

    body = f"""
    <div class="mi-top-grid">
      <div class="mi-desc-col">
        {desc_html}
      </div>
      <div class="mi-card-col" style="width:48mm;">
        <div class="mi-illus-frame" style="border-color:{dom['accent']}; padding:1.2mm;">
          {mi_visual}
        </div>
        <div class="mi-score-bar" style="background:linear-gradient(135deg, {dom['color']}, {dom['accent']});">
          {escape(dom['pct_str'])}
        </div>
      </div>
    </div>

    <div>
      <div class="remedies-hdr">{escape(rem_hdr)}</div>
      <ol class="remedies-list">
        {rem_items}
      </ol>
    </div>

    <div style="margin-top:auto;">
      {chart_svg}
    </div>"""

    return render_page_shell(
        ctx,
        dom["title"],
        body,
        page_no=page_no,
        compact_footer=True,
    ), dom["title"]


def build_pages_1_to_16(ctx: Dict[str, Any]) -> List[Tuple[str, str]]:
    """Returns list of (page_html, bookmark_title) for Pages 1 through 16."""
    pages: List[Tuple[str, str]] = [
        _page_01_cover(ctx),
        _page_02_personal_details(ctx),
        _page_03_welcome(ctx),
        _page_04_about_dermatoglyphics(ctx),
        _page_05_brain_lobes(ctx),
        _page_06_ridge_and_fingerprints(ctx),
        _page_07_brain_map(ctx),
        _page_08_gardner_mi_overview(ctx),
    ]
    for idx in range(8):
        pages.append(_page_mi_detail(ctx, mi_idx=idx, page_no=9 + idx))
    return pages
