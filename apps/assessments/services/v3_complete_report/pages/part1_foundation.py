"""
TeacherMitra V3 Complete Report — Part I: Foundation, Orientation, Profile, Dynamic TOC,
Executive Summary & Educational Methodology (P3-A: Pages 1–6 + Adaptive Continuations)
========================================================================================
Implements Pages 1–6 of the V3 Complete Report architecture:
  Page 1: Illustrated Student Cover, Identity Showcase Card & Scientific Scope
  Page 2: Student-Friendly Welcome Note, 4-Step Reading Journey & Status/Mode Guide
  Page 3: Student & Guardian Profile, 3-Tier Evidence Firewall & Domain Provenance
  Page 4: Six-Part Architecture Roadmap & Dynamic Table of Contents (Implemented Pages Only)
  Page 5 (+5B..): Executive Summary (Completion Mode, Biometrics, Questionnaire, Interests & Goals)
  Page 6: Educational Methodology, Multimodal Study Ecosystem & Scientific Boundaries
"""

import html as html_lib
from typing import Any, Callable, Dict, List

from apps.assessments.services.questionnaire_scoring import SCORING_RULES_VERSION
from apps.assessments.services.v3_complete_report.context_builder import (
    V3_COMPLETE_SCHEMA_VERSION,
    V3_COMPLETE_TEMPLATE_VERSION,
    format_user_text,
)
from apps.assessments.services.v3_complete_report.illustrations import (
    _svg_brand_crest,
    _svg_cover_discovery_scene,
    _svg_welcome_reading_journey,
    _svg_evidence_architecture_diagram,
    _svg_report_roadmap_6parts,
    _svg_executive_snapshot_gauges,
    _svg_study_habits_ecosystem,
)


def build_part1_foundation_pages(
    ctx: Dict[str, Any],
    all_descriptors_ref: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Returns ordered PageDescriptor dicts for Part I (Pages 1–6, plus any adaptive
    continuation page if >3 development goals exist on the Executive Summary).
    `all_descriptors_ref` is populated with all active PageDescriptors before `render_fn`
    is invoked, allowing Page 4 (Dynamic Table of Contents) to render exact 1-to-1 page
    numbers for every implemented section.
    """
    is_bn = ctx["is_bn"]
    c = ctx["c"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    status_pill_html = ctx["status_pill_html"]
    brand = ctx["brand"]
    assessment = ctx["assessment"]
    fp_summary = ctx["fp_summary"]
    archetype_data = ctx["archetype_data"]
    pref_data = ctx["pref_data"]
    mi_data = ctx["mi_data"]
    swot_data = ctx["swot_data"]

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # PAGE 1: ILLUSTRATED STUDENT COVER
    # =========================================================================
    def render_page_1(page_num: int, total_pages: int) -> str:
        readiness_pill = status_pill_html(ctx["overall_readiness_code"])
        q_pill = status_pill_html(ctx["q_status"])
        fp_pill = status_pill_html(fp_summary["overall_status"])
        readiness_detail = (
            f"প্রশ্নপত্র: {q_pill} &bull; আঙুলের ছাপ: {fp_pill}"
            if is_bn
            else f"Questionnaire: {q_pill} &bull; Biometric Review: {fp_pill}"
        )
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-01">
            <div class="v3-main">
                <div class="cover-hero" style="padding:4.6mm 6mm; margin-bottom:2.5mm;">
                    <div class="cover-top-row" style="margin-bottom:2.4mm;">
                        <div class="cover-brand-box">
                            {_svg_brand_crest()}
                            <div>
                                <div style="font-size:15pt; font-weight:bold; letter-spacing:0.3px;">{brand['name']}</div>
                                <div style="font-size:8.6pt; color:#99f6e4;">{brand['subtitle']} &bull; {brand['website']}</div>
                            </div>
                        </div>
                        <div class="cover-edition-pill">{c['edition_pill']} &bull; {ctx['work_package_edition']}</div>
                    </div>
                    <h1 class="cover-title">{c['hero_title']}</h1>
                    <p class="cover-sub">{c['hero_subtitle']}</p>
                </div>

                {_svg_cover_discovery_scene(is_bn)}

                <div class="cov-showcase-card" style="padding:3mm 4.4mm; margin:2.4mm 0;">
                    <div class="cov-showcase-hdr">
                        <span>{c['cover_card_title']}</span>
                        <span>{ctx['student_ref']} &bull; {ctx['work_package_edition']}</span>
                    </div>
                    <div class="cov-showcase-body">
                        {ctx['avatar_html']}
                        <div class="cov-meta-grid">
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_student_name']}</div>
                                <div class="cov-meta-val"><strong style="font-size:10.2pt; color:#1e3a8a;">{ctx['student_name']}</strong> &bull; <span style="font-size:8.6pt; color:#334155;">{ctx['centre_name']}</span></div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_revision_date']}</div>
                                <div class="cov-meta-val">{ctx['revision_label']} &bull; <strong>{ctx['data_mode_label']}</strong></div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{'মূল্যায়ন প্রস্তুতি ও স্থিতি' if is_bn else 'Assessment Readiness'}</div>
                                <div class="cov-meta-val">{readiness_pill}<div style="margin-top:0.6mm; font-size:8.3pt; color:#334155;">{readiness_detail}</div></div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{'উপলব্ধ প্রতিবেদন অধ্যায়' if is_bn else 'Available Report Sections'}</div>
                                <div class="cov-meta-val" style="font-size:8.5pt;">{ctx['available_sections_summary']}</div>
                            </div>
                            <div class="cov-meta-row">
                                <div class="cov-meta-lbl">{c['lbl_schema_template']}</div>
                                <div class="cov-meta-val" style="font-size:8.5pt;">{ctx['schema_template_label']}</div>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="scope-card" style="padding:2.2mm 3.4mm; margin-bottom:0;">
                    <div class="scope-card-title">{c['cover_scope_title']}</div>
                    <div>{c['cover_scope_body']}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-01",
        "part_number": 1,
        "section_number": "০১" if is_bn else "01",
        "toc_title": "প্রচ্ছদ: শিক্ষার্থীর সম্ভাবনা ও মূল্যায়ন পরিচিতি" if is_bn else "Cover: Student Identity, Report Mode & Scientific Scope",
        "bookmark_title": "প্রচ্ছদ: শিক্ষার্থীর সম্ভাবনা ও মূল্যায়ন পরিচিতি" if is_bn else "Cover: Student Potential & Assessment Identity",
        "is_continuation": False,
        "render_fn": render_page_1,
    })

    # =========================================================================
    # PAGE 2: WELCOME & GUIDE TO READING THE REPORT
    # =========================================================================
    def render_page_2(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-02">
            <div class="v3-main">
                {make_header(c['p2_tag'])}
                <div class="sec-tag">{c['p2_tag']}</div>
                <h1 class="page-h1">{c['p2_title']}</h1>
                <p class="page-lead">{c['p2_lead']}</p>

                <h2 class="sub-h2">{c['p2_letter_title']}</h2>
                <div class="welcome-letter-card">
                    <p style="margin:0 0 1.6mm 0;">{c['p2_letter_p1']}</p>
                    <p style="margin:0;">{c['p2_letter_p2']}</p>
                </div>

                <h2 class="sub-h2">{c['p2_journey_title']}</h2>
                {_svg_welcome_reading_journey(is_bn)}

                <h2 class="sub-h2">{c['p2_status_title']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:24%;">{'স্থিতি ব্যাজ / মোড' if is_bn else 'Status Badge / Mode'}</th>
                            <th style="width:38%;">{'এর অর্থ কী?' if is_bn else 'What It Means in This Report'}</th>
                            <th style="width:38%;">{'শিক্ষার্থী ও অভিভাবকের করণীয়' if is_bn else 'Recommended Family / Educator Action'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{status_pill_html('COMPLETED')}</td>
                            <td>{'সকল প্রয়োজনীয় প্রশ্ন বা ছাপ মানব পর্যালোচক দ্বারা যাচাইকৃত।' if is_bn else 'All required domain items or impressions are verified.'}</td>
                            <td>{'প্রদর্শিত ফলাফল ও অধ্যয়ন কৌশলগুলো দৈনন্দিন রুটিনে প্রয়োগ করুন।' if is_bn else 'Use the reported insights to plan weekly study routines and projects.'}</td>
                        </tr>
                        <tr>
                            <td>{status_pill_html('PARTIAL')}</td>
                            <td>{'কিছু প্রশ্নের উত্তর দেওয়া হয়েছে, তবে কয়েকটি আইটেম এখনো বাকি।' if is_bn else 'Some items were answered; unanswered items remain blank.'}</td>
                            <td>{'বৈধ উত্তরগুলো (শূন্য ০.০% সহ) সংরক্ষিত থাকে; বাকি প্রশ্নগুলো সম্পন্ন করুন।' if is_bn else 'Answered items (including valid 0.0%) are shown; complete remaining items.'}</td>
                        </tr>
                        <tr>
                            <td>{status_pill_html('DRAFT')}</td>
                            <td>{'প্রশ্নপত্রটি খসড়া হিসেবে সংরক্ষিত; চূড়ান্তভাবে জমা দেওয়া হয়নি।' if is_bn else 'Questionnaire is saved as an unsubmitted work-in-progress draft.'}</td>
                            <td>{'খসড়া অবস্থায় কোনো চূড়ান্ত শতাংশ স্কোর প্রকাশ করা হয় না; জমা সম্পন্ন করুন।' if is_bn else 'Finalized scores are suppressed on drafts until formal submission.'}</td>
                        </tr>
                        <tr>
                            <td>{status_pill_html('UNASSESSED')}</td>
                            <td>{'এই ক্ষেত্রের কোনো প্রশ্নপত্র বা তথ্য এখনো জমা দেওয়া হয়নি।' if is_bn else 'No valid responses have been recorded for this domain yet.'}</td>
                            <td>{'কোনো কাল্পনিক স্কোর দেখানো হয় না; কাউন্সেলিং সেশনে প্রশ্নপত্র পূরণ করুন।' if is_bn else 'Zero fabricated fallback scores are shown; complete intake with counsellor.'}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{c['p2_how_to_use_title']}</h2>
                <div class="scope-card">
                    <div>{c['p2_how_to_use_body']}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-02",
        "part_number": 1,
        "section_number": "০২" if is_bn else "02",
        "toc_title": "স্বাগতম ও প্রতিবেদন পাঠের সহজ নির্দেশিকা" if is_bn else "Welcome to Your Discovery Journey & Reading Guide",
        "bookmark_title": "অধ্যায় ২: স্বাগতম ও প্রতিবেদন পাঠ নির্দেশিকা" if is_bn else "Section 2: Welcome & Reading Guide",
        "is_continuation": False,
        "render_fn": render_page_2,
    })

    # =========================================================================
    # PAGE 3: STUDENT PROFILE & PROVENANCE REGISTER
    # =========================================================================
    def render_page_3(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-03">
            <div class="v3-main">
                {make_header(c['p3_tag'])}
                <div class="sec-tag">{c['p3_tag']}</div>
                <h1 class="page-h1">{c['p3_title']}</h1>
                <p class="page-lead" style="margin-bottom:1.6mm;">{c['p3_lead']}</p>

                <h2 class="sub-h2" style="margin:1.3mm 0 1mm 0;">{c['p3_sub1']}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:1.5mm; font-size:8.6pt;">
                    <tbody>
                        <tr>
                            <td style="width:23%; padding:0.9mm 2mm;"><strong>{c['lbl_student_name']}</strong></td>
                            <td style="width:27%; padding:0.9mm 2mm;"><strong>{ctx['student_name']}</strong></td>
                            <td style="width:23%; padding:0.9mm 2mm;"><strong>{c['lbl_reference']}</strong></td>
                            <td style="width:27%; padding:0.9mm 2mm;"><strong>{ctx['student_ref']}</strong></td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{c['lbl_dob_age']}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['student_dob']} ({ctx['student_age']})</td>
                            <td style="padding:0.9mm 2mm;"><strong>{c['lbl_gender']}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['student_gender']}</td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{'অভিভাবকের নাম ও সম্পর্ক' if is_bn else 'Guardian & Relationship'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['guardian_name']} ({ctx['guardian_rel']})</td>
                            <td style="padding:0.9mm 2mm;"><strong>{c['lbl_consent']}</strong></td>
                            <td style="padding:0.9mm 2mm;"><strong style="color:#15803d;">{ctx['consent_badge']}</strong> ({ctx['consent_timestamp_str']})</td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{c['lbl_centre']}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['centre_name']}</td>
                            <td style="padding:0.9mm 2mm;"><strong>{c['lbl_assessor']}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['assessor_name']}</td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{'মূল্যায়ন সংশোধন ও তারিখ' if is_bn else 'Assessment Revision'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{'সংশোধন ' + fmt_num(ctx['report_version']) + ' (' + ctx['assessment_date'] + ')' if is_bn else f"Revision {ctx['report_version']} ({ctx['assessment_date']})"}</td>
                            <td style="padding:0.9mm 2mm;"><strong>{'স্কিমা, সংস্করণ ও প্রস্তুতি' if is_bn else 'Schema, Edition & Readiness'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['report_schema_version']} &bull; {ctx['work_package_edition']} &bull; {status_pill_html(ctx['overall_readiness_code'])}</td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{'টেমপ্লেট ও স্কোরিং সূত্র' if is_bn else 'Template & Scoring Rules'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{'টেমপ্লেট v' + fmt_num(ctx['template_version']) + ' • স্কোরিং v' + fmt_num(ctx['scoring_rules_version']) if is_bn else f"Template v{ctx['template_version']} • Scoring v{ctx['scoring_rules_version']}"}</td>
                            <td style="padding:0.9mm 2mm;"><strong>{'উপলব্ধ অধ্যায়' if is_bn else 'Active Sections'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ 'পর্ব ১–৬ (পূর্ণাঙ্গ V3)' if (is_bn and ctx['work_package'] in ('complete', 'v3', 'v3_complete', 'p3f', 'p3g', 'full')) else ('পর্ব ১, ২ ও ৪' if (is_bn and ctx['work_package'] not in ('p3a', 'p3_a')) else ('পর্ব ১ ও ২' if is_bn else ('Parts I–VI (Complete V3)' if ctx['work_package'] in ('complete', 'v3', 'v3_complete', 'p3f', 'p3g', 'full') else ('Parts I, II & IV' if ctx['work_package'] not in ('p3a', 'p3_a') else 'Parts I & II')))) }</td>
                        </tr>
                        <tr>
                            <td style="padding:0.9mm 2mm;"><strong>{'প্রশ্নপত্র ইনভেন্টরি' if is_bn else 'Questionnaire Instrument'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['q_instrument_label']} ({status_pill_html(ctx['q_status'])})</td>
                            <td style="padding:0.9mm 2mm;"><strong>{'উত্তরদাতা ও ছাপ যাচাই' if is_bn else 'Respondent & Biometrics'}</strong></td>
                            <td style="padding:0.9mm 2mm;">{ctx['q_respondent_label']} &bull; {status_pill_html(fp_summary['overall_status'])}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2" style="margin:1.3mm 0 1mm 0;">{c['p3_sub2']}</h2>
                {_svg_evidence_architecture_diagram(is_bn)}

                <h2 class="sub-h2" style="margin:1.3mm 0 1mm 0;">{c['p3_sub3']}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:0; font-size:8.6pt;">
                    <thead>
                        <tr>
                            <th style="width:25%;">{'মূল্যায়ন ক্ষেত্র' if is_bn else 'Assessment Domain'}</th>
                            <th style="width:21%;">{'বর্তমান স্থিতি' if is_bn else 'Completion State'}</th>
                            <th style="width:40%;">{'যন্ত্র, উত্তরদাতা ও ব্যাখ্যার সীমা' if is_bn else 'Instrument, Respondent & Interpretation Scope'}</th>
                            <th style="width:14%;">{'স্কোরিং সূত্র' if is_bn else 'Rule Version'}</th>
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
                            <td><strong>{'বহুমুখী কার্যক্রমের আগ্রহ' if is_bn else '8-Domain Activity Interests'}</strong></td>
                            <td>{status_pill_html(mi_data.get('status', 'UNASSESSED'))}</td>
                            <td>{'৮টি ক্ষেত্রে কার্যক্রমের আগ্রহ জরিপ (আইকিউ বা বুদ্ধিমত্তা পরীক্ষা নয়)' if is_bn else '8-Domain Activity Interest Survey (Not an IQ or Cognitive Test)'}</td>
                            <td>v{fmt_num(mi_data.get('scoring_version', SCORING_RULES_VERSION))}</td>
                        </tr>
                        <tr>
                            <td><strong>{'শিক্ষামূলক SWOT ও লক্ষ্যমাত্রা' if is_bn else 'Contextual SWOT & Goals'}</strong></td>
                            <td>{status_pill_html(swot_data.get('status', 'UNASSESSED'))}</td>
                            <td>{'শিক্ষার্থী, অভিভাবক ও কাউন্সেলরের সমন্বিত তথ্য (উৎস-সংযুক্ত)' if is_bn else 'Multi-Source Student, Guardian & Counsellor Intake Synthesis'}</td>
                            <td>v{fmt_num(swot_data.get('scoring_version', SCORING_RULES_VERSION))}</td>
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
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-03",
        "part_number": 1,
        "section_number": "০৩" if is_bn else "03",
        "toc_title": "শিক্ষার্থী পরিচিতি, ত্রি-স্তরীয় তথ্য কাঠামো ও উৎস রেজিস্টার" if is_bn else "Student Profile, Evidence Firewall & Provenance Register",
        "bookmark_title": "অধ্যায় ৩: শিক্ষার্থী পরিচিতি ও তথ্যের উৎস" if is_bn else "Section 3: Student Profile & Data Provenance",
        "is_continuation": False,
        "render_fn": render_page_3,
    })

    # =========================================================================
    # PAGE 4: DYNAMIC TABLE OF CONTENTS (IMPLEMENTED SECTIONS ONLY)
    # =========================================================================
    def render_page_4(page_num: int, total_pages: int) -> str:
        part_rows: Dict[int, str] = {1: "", 2: "", 3: "", 4: "", 5: "", 6: ""}
        active_part_nums = sorted({desc["part_number"] for desc in all_descriptors_ref})
        active_parts_tuple = tuple(active_part_nums)

        is_full_toc = len(all_descriptors_ref) > 18
        for idx, desc in enumerate(all_descriptors_ref, start=1):
            # In full 6-part TOC, keep Page 4 print-safe by folding continuation pages into their parent section
            # while preserving every continuation page in the PDF outline bookmarks.
            if is_full_toc and desc.get("is_continuation"):
                continue
            p_num_str = fmt_num(idx)
            sec_num_str = desc["section_number"]
            t_title = html_lib.escape(desc["toc_title"])
            page_badge = f"{'পৃ.' if (is_bn and is_full_toc) else ('পৃষ্ঠা' if is_bn else ('P.' if is_full_toc else 'Page'))} {p_num_str}"
            sec_prefix = "" if is_full_toc else ("অধ্যায় " if is_bn else "Sec ")
            row_html = f"""
            <div class="toc-row">
                <span class="toc-sec-num">{sec_prefix}{sec_num_str}</span>
                <span class="toc-sec-title">{t_title}</span>
                <span class="toc-page-badge">{page_badge}</span>
            </div>
            """
            pn = int(desc["part_number"])
            if pn in part_rows:
                part_rows[pn] += row_html

        part_banners = {
            1: (
                "পর্ব ১: পরিচিতি, তথ্য কাঠামো ও পদ্ধতি" if is_bn else "PART I: ORIENTATION, PROFILE & METHODOLOGY",
                "#1e3a8a",
            ),
            2: (
                "পর্ব ২: শারীরবৃত্তীয় বিজ্ঞান ও ১০ আঙুলের গ্যালারি" if is_bn else "PART II: BIOMETRIC SCIENCE & 10-FINGER GALLERY",
                "#0f766e",
            ),
            3: (
                "পর্ব ৩: শিখন পছন্দ, অধ্যয়ন অভ্যাস ও আচরণ প্রতিফলন" if is_bn else "PART III: STUDY PREFERENCES, HABITS & REFLECTION",
                "#1d4ed8",
            ),
            4: (
                "পর্ব ৪: ৮টি কার্যক্রমের ক্ষেত্র ও সহপাঠ্যক্রমিক অন্বেষণ" if is_bn else "PART IV: EIGHT ACTIVITY DOMAINS & EXTRACURRICULARS",
                "#6d28d9",
            ),
            5: (
                "পর্ব ৫: বিদ্যালয় বিষয় ও ক্যারিয়ার অন্বেষণ" if is_bn else "PART V: ACADEMIC PATHWAYS & CAREER FAMILIES",
                "#b45309",
            ),
            6: (
                "পর্ব ৬: SWOT, ৩০/৯০/১৮০ দিন, নির্দেশিকা ও প্রত্যয়ন" if is_bn else "PART VI: SWOT, GOALS, GUIDANCE & GOVERNANCE",
                "#15803d",
            ),
        }

        def _render_part_block(pn: int) -> str:
            if not part_rows[pn]:
                return ""
            b_title, b_col = part_banners[pn]
            return f"""
                <div class="toc-part-banner" style="background:{b_col};">
                    <span>{b_title}</span>
                    <span>{'সক্রিয়' if is_bn else 'Active'}</span>
                </div>
                {part_rows[pn]}
            """

        is_full_toc = len(all_descriptors_ref) > 18
        if is_full_toc:
            left_col = _render_part_block(1) + _render_part_block(2) + _render_part_block(3)
            right_col = _render_part_block(4) + _render_part_block(5) + _render_part_block(6)
            toc_body_html = f"""
            <div class="toc-grid-2col">
                <div>{left_col}</div>
                <div>{right_col}</div>
            </div>
            """
        else:
            toc_wrap_cls = "toc-compact" if len(all_descriptors_ref) > 11 else ""
            toc_body_html = f"""
            <div class="{toc_wrap_cls}">
                {''.join(_render_part_block(pn) for pn in (1, 2, 3, 4, 5, 6))}
            </div>
            """

        has_all_parts = set(active_parts_tuple) >= {1, 2, 3, 4, 5, 6}
        has_p3b = 4 in active_parts_tuple
        if has_all_parts:
            ed_label = f"Complete V3 Edition ({ctx['work_package_edition']})"
        elif has_p3b:
            ed_label = f"P3-A + P3-B.1 Edition ({ctx['work_package_edition']})"
        else:
            ed_label = f"P3-A Foundation Edition ({ctx['work_package_edition']})"

        scope_notice_title = (
            f"সংস্করণ পরিধি ও গতিশীল নেভিগেশন প্রত্যয়ন ({ed_label})"
            if is_bn
            else f"EDITION SCOPE & DYNAMIC NAVIGATION CERTIFICATION ({ed_label})"
        )
        scope_notice_body = (
            f"• <strong>সক্রিয় অধ্যায়সমূহ:</strong> এই সংস্করণে বাস্তবে অন্তর্ভুক্ত ও যাচাইকৃত {fmt_num(total_pages)}টি পৃষ্ঠার অধ্যায়গুলোই সূচিপত্র ও পিডিএফ বুকমার্কে তালিকাভুক্ত হয়েছে।<br/>"
            f"• <strong>বর্তমান প্রতিবেদনের ধরন:</strong> <strong>{ctx['report_mode_label']}</strong>। অতিরিক্ত লক্ষ্যমাত্রা বা দীর্ঘ নোট থাকলে স্বয়ংক্রিয়ভাবে ক্রমশ পৃষ্ঠা যুক্ত হয়।"
            if is_bn
            else f"• <strong>Implemented Sections Only:</strong> Lists all {total_pages} rendered pages present in this document with 1-to-1 synchronized PDF outline bookmarks.<br/>"
                 f"• <strong>Current Adaptive Report Mode:</strong> <strong>{ctx['report_mode_label']}</strong>. Continuation pages for extra goals or long narratives adjust all page offsets automatically."
        )

        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-04">
            <div class="v3-main">
                {make_header(c['p4_tag'])}
                <div class="sec-tag">{c['p4_tag']}</div>
                <h1 class="page-h1">{c['p4_title']}</h1>
                <p class="page-lead" style="margin-bottom:1.6mm;">{c['p4_lead']}</p>

                <h2 class="sub-h2" style="margin:1.2mm 0 1mm 0;">{c['p4_sub1']}</h2>
                {_svg_report_roadmap_6parts(is_bn, active_parts=active_parts_tuple)}

                <h2 class="sub-h2" style="margin:1.4mm 0 1mm 0;">{c['p4_sub2']}</h2>
                {toc_body_html}

                <div class="scope-card" style="margin-top:1.6mm; margin-bottom:0; padding:1.8mm 2.8mm; font-size:8.4pt;">
                    <div class="scope-card-title" style="font-size:8.8pt;">{scope_notice_title}</div>
                    <div>{scope_notice_body}</div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-04",
        "part_number": 1,
        "section_number": "০৪" if is_bn else "04",
        "toc_title": "গতিশীল সূচিপত্র ও ছয়-পর্বের প্রতিবেদন স্থাপত্য" if is_bn else "Dynamic Table of Contents & Six-Part Report Architecture",
        "bookmark_title": "অধ্যায় ৪: সূচিপত্র ও প্রতিবেদন নেভিগেশন" if is_bn else "Section 4: Table of Contents & Report Navigation",
        "is_continuation": False,
        "render_fn": render_page_4,
    })

    # =========================================================================
    # PAGE 5 (+5B..): PERSONAL DEVELOPMENT EXECUTIVE SUMMARY
    # =========================================================================
    all_goals = ctx["all_goals"]
    primary_goals = all_goals[:3]
    extra_goals = all_goals[3:]

    def render_page_5(page_num: int, total_pages: int) -> str:
        v_dist = fp_summary["verified_pattern_distribution"]
        n_class = fp_summary["classified_count"]

        # Card 1: Verified Biometrics
        card1_title = "ক. শারীরবৃত্তীয় ছাপ যাচাই সারাংশ" if is_bn else "A. Verified Fingerprint Review Summary"
        card1_body = (
            f"• <strong>৫-স্তরীয় স্থিতি:</strong> শ্রেণিবদ্ধ: <strong>{fmt_num(n_class)}</strong> • অপেক্ষমান: <strong>{fmt_num(fp_summary['awaiting_review_count'])}</strong> • অস্পষ্ট: <strong>{fmt_num(fp_summary['confirmed_unclassifiable_count'])}</strong> • মান বাতিল: <strong>{fmt_num(fp_summary['rejected_quality_count'])}</strong> • সংগৃহীত নয়: <strong>{fmt_num(fp_summary['not_captured_count'])}</strong><br/>"
            f"• <strong>যাচাইকৃত বিন্যাস (N={fmt_num(n_class)}):</strong> লুপ: {fmt_num(v_dist['LOOP'])}, হোর্ল: {fmt_num(v_dist['WHORL'])}, আর্চ: {fmt_num(v_dist['ARCH'])}। (কেবল শারীরিক রূপতত্ত্ব; অ-অনুমানমূলক)"
            if is_bn
            else f"• <strong>5-State Tally:</strong> Classified: <strong>{n_class}</strong> &bull; Awaiting Review: <strong>{fp_summary['awaiting_review_count']}</strong> &bull; Unclassifiable: <strong>{fp_summary['confirmed_unclassifiable_count']}</strong> &bull; Rejected: <strong>{fp_summary['rejected_quality_count']}</strong> &bull; Not Captured: <strong>{fp_summary['not_captured_count']}</strong><br/>"
                 f"• <strong>Verified Patterns (N={n_class}):</strong> Loop: {v_dist['LOOP']}, Whorl: {v_dist['WHORL']}, Arch: {v_dist['ARCH']}. (Anatomical morphology only; non-inferential)"
        )

        # Card 2: Learning & Behavioral Reflection
        card2_title = "খ. শিখন পছন্দ ও আচরণগত প্রতিফলন" if is_bn else "B. Learning Preferences & Behavioral Reflection"
        pref_name_bn = {
            "Visual Materials": "দৃশ্যগত উপাদান (Visual)",
            "Listening & Discussion": "শ্রবণ ও আলোচনা",
            "Reading & Writing": "পঠন ও লিখিত নোট",
            "Hands-on Practice & Doing": "হাতে-কলমে অনুশীলন",
            "Individual Independent Focus": "একক মনোযোগী অধ্যয়ন",
            "Collaborative Group Study": "দলগত সহপাঠী অধ্যয়ন",
            "Structured Practice & Problem-Solving": "কাঠামোবদ্ধ সমস্যা সমাধান",
        }
        bird_name_bn = {
            "EAGLE": "ঈগল (Eagle)",
            "OWL": "পেঁচা (Owl)",
            "PEACOCK": "ময়ূর (Peacock)",
            "DOVE": "ঘুঘু (Dove)",
        }
        pref_dims = pref_data.get("dimensions", {}) if isinstance(pref_data.get("dimensions"), dict) else {}
        answered_prefs = [
            (pref_name_bn.get(d["name"], d["name"]) if is_bn else d["name"], d["score"])
            for d in pref_dims.values()
            if isinstance(d, dict) and d.get("score") is not None
        ]
        answered_prefs.sort(key=lambda x: x[1], reverse=True)

        if ctx["q_status"] in ("UNASSESSED", "DRAFT"):
            card2_body = (
                "• <strong>শিখন স্বাচ্ছন্দ্য (৭টি মাত্রা):</strong> প্রশ্নপত্র অপেক্ষমান / খসড়া — কোনো কাল্পনিক বা গড় স্কোর তৈরি করা হয়নি।<br/>"
                "• <strong>চার-পাখি আচরণগত প্রতিফলন:</strong> প্রশ্নপত্র চূড়ান্তভাবে জমা দেওয়ার পর তুলনামূলক প্রোফাইল প্রদর্শিত হবে।"
                if is_bn
                else "• <strong>7 Study Modalities:</strong> Pending questionnaire submission — zero fabricated fallback percentages displayed.<br/>"
                     "• <strong>4-Bird Behavioral Reflection:</strong> Comparative profile awaits completed questionnaire submission."
            )
        else:
            if answered_prefs:
                top_pref_str = ", ".join(
                    f"{html_lib.escape(name)} ({fmt_num(f'{sc:.0f}%')})"
                    for name, sc in answered_prefs[:3]
                )
            else:
                top_pref_str = "অপেক্ষমান (Pending)" if is_bn else "Pending"

            b_scores = archetype_data.get("scores")
            if isinstance(b_scores, dict):
                bird_str = ", ".join(
                    f"{bird_name_bn.get(k, k.title()) if is_bn else k.title()}: {fmt_num(f'{v:.1f}%')}"
                    for k, v in b_scores.items()
                )
            else:
                bird_str = (
                    "আংশিক / অপেক্ষমান (সকল ৪টি পাখির উত্তর প্রয়োজন)"
                    if is_bn
                    else "Pending / Partial (Requires all 4 archetype items)"
                )
            card2_body = (
                f"• <strong>নথিবদ্ধ শিখন স্বাচ্ছন্দ্য:</strong> {top_pref_str}<br/>"
                f"• <strong>চার-পাখি প্রতিফলন:</strong> {bird_str}"
                if is_bn
                else f"• <strong>Recorded Study Preferences:</strong> {top_pref_str}<br/>"
                     f"• <strong>Four-Bird Reflection:</strong> {bird_str}"
            )

        # Card 3: Activity Interests & Subject Curiosity
        card3_title = "গ. কার্যক্রমের আগ্রহ ও বিষয়ের কৌতূহল" if is_bn else "C. Activity Interests & Subject Curiosity"
        mi_name_bn = {
            "Linguistic & Verbal": "ভাষাগত ও সাহিত্যিক",
            "Logical & Mathematical": "যৌক্তিক ও গাণিতিক",
            "Visual & Spatial": "স্থানিক ও নকশা",
            "Bodily & Kinesthetic": "শারীরিক ও ব্যবহারিক",
            "Musical & Rhythmic": "সঙ্গীত ও ছন্দময়",
            "Interpersonal & Social": "আন্তঃব্যক্তিক ও দলগত",
            "Intrapersonal & Reflective": "আত্ম-মনন ও লক্ষ্য",
            "Naturalistic & Ecological": "প্রকৃতি ও পরিবেশ",
        }
        mi_doms = mi_data.get("domains", {}) if isinstance(mi_data.get("domains"), dict) else {}
        answered_mi = [
            (mi_name_bn.get(d["name"], d["name"]) if is_bn else d["name"], d["score"])
            for d in mi_doms.values()
            if isinstance(d, dict) and d.get("score") is not None
        ]
        answered_mi.sort(key=lambda x: x[1], reverse=True)

        latest_q = ctx["latest_q"]
        pi_dict = (getattr(latest_q, "personal_interests", None) or {}) if latest_q and ctx["q_status"] != "DRAFT" else {}
        ce_dict = (getattr(latest_q, "career_exploration", None) or {}) if latest_q and ctx["q_status"] != "DRAFT" else {}
        fav_sub_raw = str(pi_dict.get("favorite_subjects", "") or "").strip()
        car_int_raw = str(ce_dict.get("career_areas_of_interest", "") or "").strip()

        if ctx["q_status"] in ("UNASSESSED", "DRAFT") or (not answered_mi and not fav_sub_raw and not car_int_raw):
            card3_body = (
                "• <strong>৮টি কার্যক্রমের আগ্রহ:</strong> প্রশ্নপত্র অপেক্ষমান (অমূল্যায়িত)।<br/>"
                "• <strong>প্রিয় বিষয় ও ক্যারিয়ার কৌতূহল:</strong> প্রশ্নপত্র জমা দেওয়ার পর এখানে শিক্ষার্থীর নিজস্ব আগ্রহ প্রদর্শিত হবে।"
                if is_bn
                else "• <strong>8 Activity-Interest Domains:</strong> Pending questionnaire responses (Unassessed).<br/>"
                     "• <strong>Favorite Subjects & Career Curiosity:</strong> Awaiting student interest survey."
            )
        else:
            mi_str = (
                ", ".join(f"{html_lib.escape(n)} ({fmt_num(f'{s:.0f}%')})" for n, s in answered_mi[:3])
                if answered_mi
                else ("অপেক্ষমান" if is_bn else "Pending")
            )
            fav_str = (
                format_user_text(fav_sub_raw, is_bn=is_bn)
                if fav_sub_raw
                else ("নথিভুক্ত নয়" if is_bn else "Not Recorded")
            )
            card3_body = (
                f"• <strong>শীর্ষ কার্যক্রমের আগ্রহ:</strong> {mi_str}<br/>"
                f"• <strong>প্রিয় বিদ্যালয় বিষয়:</strong> {fav_str}"
                if is_bn
                else f"• <strong>Recorded Activity Interests:</strong> {mi_str}<br/>"
                     f"• <strong>Favorite School Subjects:</strong> {fav_str}"
            )

        # Card 4: Adaptive Report Mode & Outstanding Intake Checklist
        card4_title = "ঘ. বকেয়া তথ্য ও পরবর্তী করণীয়" if is_bn else "D. Intake Completeness & Next Actions"
        if ctx["outstanding_items"]:
            bullets = "<br/>".join(f"• {item}" for item in ctx["outstanding_items"][:3])
            card4_body = bullets
        else:
            card4_body = (
                "• <strong>সকল মূল ইনটেক সম্পন্ন:</strong> দশ আঙুলের ছাপ যাচাইকৃত, প্রশ্নপত্র সম্পন্ন এবং উন্নয়ন লক্ষ্যমাত্রা নিবন্ধিত।"
                if is_bn
                else "• <strong>All Core Intakes Verified:</strong> Biometric review, student self-reflection questionnaire, and development milestones are complete."
            )

        # Goals Table on Page 5 (up to 3 goals; extra goals spill onto Page 5B continuation)
        if primary_goals:
            goal_rows = "".join(ctx["format_goal_row"](g) for g in primary_goals)
        else:
            empty_msg = (
                "কোনো ব্যক্তিগত উন্নয়ন লক্ষ্যমাত্রা এখনো নিবন্ধিত হয়নি। কাউন্সেলিং সেশনে শিক্ষার্থী ও অভিভাবকের সাথে আলোচনা করে ৩০/৯০/১৮০ দিনের লক্ষ্য নির্ধারণ করা হবে।"
                if is_bn
                else "No personal development goals registered yet. Concrete 30/90/180-day milestones will be co-designed during the counselling session."
            )
            goal_rows = f'<tr><td colspan="3" style="text-align:center; color:#475569; font-style:italic;">{empty_msg}</td></tr>'

        cont_note = ""
        if extra_goals:
            cont_note = (
                f'<div style="font-size:8.4pt; color:#0f766e; font-weight:bold;">'
                f'{"+ আরও " + fmt_num(len(extra_goals)) + "টি লক্ষ্যমাত্রা পরবর্তী ক্রমশ পৃষ্ঠায় প্রদর্শিত হয়েছে।" if is_bn else f"+ {len(extra_goals)} additional registered milestone(s) continued on the next page."}'
                f"</div>"
            )

        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-05">
            <div class="v3-main">
                {make_header(c['p5_tag'])}
                <div class="sec-tag">{c['p5_tag']}</div>
                <h1 class="page-h1">{c['p5_title']}</h1>
                <p class="page-lead">{c['p5_lead']}</p>

                <h2 class="sub-h2">{c['p5_sub1']}</h2>
                {_svg_executive_snapshot_gauges(ctx)}

                <h2 class="sub-h2">{c['p5_sub2']}</h2>
                <div class="exec-grid-2x2">
                    <div class="exec-card">
                        <div class="exec-card-hdr">
                            <span>{card1_title}</span>
                            {status_pill_html(fp_summary['overall_status'])}
                        </div>
                        <div>{card1_body}</div>
                    </div>
                    <div class="exec-card">
                        <div class="exec-card-hdr">
                            <span>{card2_title}</span>
                            {status_pill_html(ctx['q_status'])}
                        </div>
                        <div>{card2_body}</div>
                    </div>
                    <div class="exec-card">
                        <div class="exec-card-hdr">
                            <span>{card3_title}</span>
                            {status_pill_html(mi_data.get('status', 'UNASSESSED'))}
                        </div>
                        <div>{card3_body}</div>
                    </div>
                    <div class="exec-card">
                        <div class="exec-card-hdr">
                            <span>{card4_title}</span>
                            {status_pill_html(ctx['overall_readiness_code'])}
                        </div>
                        <div>{card4_body}</div>
                    </div>
                </div>

                <h2 class="sub-h2">{c['p5_sub3']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:23%;">{'সময়সীমা ও লক্ষ্য তারিখ' if is_bn else 'Milestone Window'}</th>
                            <th style="width:32%;">{'লক্ষ্য শিরোনাম' if is_bn else 'Development Goal'}</th>
                            <th style="width:45%;">{'কার্যকর পদক্ষেপ ও অভ্যাস' if is_bn else 'Concrete Action Steps'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {goal_rows}
                    </tbody>
                </table>
                {cont_note}
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-05",
        "part_number": 1,
        "section_number": "০৫" if is_bn else "05",
        "toc_title": "ব্যক্তিগত উন্নয়ন সারসংক্ষেপ ও বকেয়া তথ্য তালিকা" if is_bn else "Executive Summary: Verified Observations, Status & Milestones",
        "bookmark_title": "অধ্যায় ৫: ব্যক্তিগত উন্নয়ন সারসংক্ষেপ" if is_bn else "Section 5: Personal Development Executive Summary",
        "is_continuation": False,
        "render_fn": render_page_5,
    })

    # Adaptive Continuation Pages for Executive Summary Goals when >3 goals exist
    if extra_goals:
        chunk_size = 5
        extra_chunks = [extra_goals[i: i + chunk_size] for i in range(0, len(extra_goals), chunk_size)]
        for c_idx, g_chunk in enumerate(extra_chunks, start=1):
            def make_cont_renderer(chunk_goals: List[Any], cont_num: int) -> Callable[[int, int], str]:
                def _render_cont(page_num: int, total_pages: int) -> str:
                    rows_html = "".join(ctx["format_goal_row"](g) for g in chunk_goals)
                    cont_tag = (
                        f"{c['p5_tag']} (ক্রমশ {fmt_num(cont_num)})"
                        if is_bn
                        else f"{c['p5_tag']} (CONTINUATION {cont_num})"
                    )
                    cont_h1 = (
                        f"{c['p5_title']} (অতিরিক্ত লক্ষ্যমাত্রা — ক্রমশ)"
                        if is_bn
                        else f"{c['p5_title']} (Additional Milestones — Continuation)"
                    )
                    return f"""
                    <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-05-CONT-{cont_num}">
                        <div class="v3-main">
                            {make_header(cont_tag)}
                            <div class="sec-tag">{cont_tag}</div>
                            <h1 class="page-h1">{cont_h1}</h1>
                            <p class="page-lead">{c['p5_lead']}</p>

                            <h2 class="sub-h2">{c['p5_sub3']} ({'ক্রমশ' if is_bn else 'Continued'})</h2>
                            <table class="v3-table">
                                <thead>
                                    <tr>
                                        <th style="width:23%;">{'সময়সীমা ও লক্ষ্য তারিখ' if is_bn else 'Milestone Window'}</th>
                                        <th style="width:32%;">{'লক্ষ্য শিরোনাম' if is_bn else 'Development Goal'}</th>
                                        <th style="width:45%;">{'কার্যকর পদক্ষেপ ও অভ্যাস' if is_bn else 'Concrete Action Steps'}</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {rows_html}
                                </tbody>
                            </table>
                        </div>
                        {make_footer(page_num, total_pages)}
                    </div>
                    """
                return _render_cont

            descriptors.append({
                "section_id": f"SEC-05-CONT-{c_idx}",
                "part_number": 1,
                "section_number": f"০৫-ক্রমশ" if is_bn else f"05-C{c_idx}",
                "toc_title": (
                    f"ব্যক্তিগত উন্নয়ন সারসংক্ষেপ (ক্রমশ — অতিরিক্ত লক্ষ্যমাত্রা)"
                    if is_bn
                    else f"Executive Summary (Continuation — Additional Registered Milestones)"
                ),
                "bookmark_title": (
                    f"অধ্যায় ৫ (ক্রমশ): অতিরিক্ত উন্নয়ন লক্ষ্যমাত্রা"
                    if is_bn
                    else f"Section 5 (Cont.): Additional Development Milestones"
                ),
                "is_continuation": True,
                "render_fn": make_cont_renderer(g_chunk, c_idx),
            })

    # =========================================================================
    # PAGE 6: EDUCATIONAL METHODOLOGY & SCIENTIFIC BOUNDARIES
    # =========================================================================
    def render_page_6(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-06">
            <div class="v3-main">
                {make_header(c['p6_tag'])}
                <div class="sec-tag">{c['p6_tag']}</div>
                <h1 class="page-h1">{c['p6_title']}</h1>
                <p class="page-lead">{c['p6_lead']}</p>

                <h2 class="sub-h2">{c['p6_sub1']}</h2>
                {_svg_study_habits_ecosystem(is_bn)}

                <h2 class="sub-h2">{c['p6_sub2']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:50%;">{'টিচারমিত্র যা অনুসরণ করে (প্রমাণভিত্তিক শিক্ষাবিজ্ঞান)' if is_bn else 'What TeacherMitra Practises (Evidence-Based Pedagogy)'}</th>
                            <th style="width:50%;">{'টিচারমিত্র যা কঠোরভাবে বর্জন করে (বাণিজ্যিক DMIT দাবি)' if is_bn else 'What TeacherMitra Strictly Rejects (Commercial DMIT Claims)'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{'প্রশ্নপত্র ও সাক্ষাৎকারের মাধ্যমে শিক্ষার্থীর বর্তমান আগ্রহ, অধ্যয়ন অভ্যাস ও লক্ষ্য নিরূপণ করে।' if is_bn else 'Evaluates reported study habits, learning comfort, and activity interests via transparent questionnaires.'}</td>
                            <td>{'আঙুলের ছাপ থেকে মস্তিষ্কের লোব, নিউরন সংখ্যা বা জন্মগত আইকিউ (IQ) নির্ধারণের দাবি সম্পূর্ণ বর্জন করে।' if is_bn else 'Rejects inferring cerebral cortex lobes, neuron counts, or innate IQ from fingerprints.'}</td>
                        </tr>
                        <tr>
                            <td>{'আঙুলের ছাপকে কেবল শারীরবৃত্তীয় রূপতত্ত্ব (Arch, Loop, Whorl) হিসেবে মানব যাচাইয়ের মাধ্যমে নথিবদ্ধ করে।' if is_bn else 'Documents fingerprint ridge patterns purely as physical anatomical morphology verified by human review.'}</td>
                            <td>{'আঙুলের রেখা বা ATD কোণ থেকে শিশুর ব্যক্তিত্ব, শিখন শৈলী বা নির্দিষ্ট ক্যারিয়ার ভাগ্য নির্ধারণ করে না।' if is_bn else 'Never predicts personality archetypes, learning styles, or career destiny from epidermal ridges or ATD angles.'}</td>
                        </tr>
                        <tr>
                            <td>{'বহু-মাধ্যম অধ্যয়ন (দৃশ্যগত ডায়াগ্রাম, শ্রবণ/আলোচনা ও হাতে-কলমে অনুশীলনের সমন্বয়) অনুশীলনে উৎসাহিত করে।' if is_bn else 'Promotes multimodal study strategies combining diagrams, peer dialogue, and hands-on problem sets.'}</td>
                            <td>{'অসম্পূর্ণ বা খসড়া প্রশ্নপত্রের ক্ষেত্রে কোনো কাল্পনিক বা গড় স্কোর (যেমন ২৫% বা ৫০%) প্রদর্শন করে না।' if is_bn else 'Never displays fabricated fallback percentages (such as 25% or 50%) when questionnaire responses are missing.'}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{c['p6_sub3']}</h2>
                <div class="scope-card">
                    <div>
                        {'• <strong>স্বচ্ছ স্কোরিং সূত্র (Scoring v১.০):</strong> ৭টি শিখন পছন্দ ও ৮টি কার্যক্রমের আগ্রহের ক্ষেত্রে ০–৫ স্কেলের প্রতিটি বৈধ রেটিং <code>(r / ৫.০) × ১০০%</code> সূত্রে রূপান্তরিত হয়। চার-পাখি আচরণগত প্রতিফলনে চারটি পাখির সবগুলোর উত্তর থাকলে আপেক্ষিক অংশ <code>(r_i / sum(r_১..r_৪)) × ১০০%</code> গণনা করা হয়।<br/>'
                         '• <strong>শূন্য স্কোর বনাম অপেক্ষমান তথ্য:</strong> বৈধ শূন্য রেটিং সুস্পষ্টভাবে <code>০.০%</code> হিসেবে সংরক্ষিত হয়, আর অনুত্তরিত প্রশ্নগুলো <code>অপেক্ষমান (Pending / Unassessed)</code> হিসেবে চিহ্নিত থাকে।'
                         if is_bn else
                         '• <strong>Transparent Normalization Formulas (Scoring Rules v1.0):</strong> Across the 7 learning preferences and 8 activity-interest domains, each valid 0–5 rating is normalized independently via <code>(r / 5.0) * 100%</code>. For the Four-Bird behavioral reflection, relative percentage share <code>(r_i / sum(r_1..r_4)) * 100%</code> is computed only when all four archetype domains have valid responses.<br/>'
                         '• <strong>Legitimate Zero vs. Missing Data:</strong> A recorded zero rating is preserved as <code>0.0%</code>, whereas unanswered items are explicitly labeled <code>Pending / Unassessed</code>.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-06",
        "part_number": 1,
        "section_number": "০৬" if is_bn else "06",
        "toc_title": "বৈজ্ঞানিক মূল্যায়ন পদ্ধতি, বহু-মাধ্যম অধ্যয়ন ও নৈতিক সীমানা" if is_bn else "Scientific Assessment Methodology & Ethical Boundaries",
        "bookmark_title": "অধ্যায় ৬: বৈজ্ঞানিক মূল্যায়ন পদ্ধতি" if is_bn else "Section 6: Scientific Assessment Methodology",
        "is_continuation": False,
        "render_fn": render_page_6,
    })

    return descriptors
