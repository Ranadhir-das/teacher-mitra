"""
TeacherMitra V3 Complete Report — Part II: Physical Dermatoglyphic Documentation &
Ten-Finger Biometric Verification Gallery (P3-A: Pages 7–10)
==================================================================================
Implements Pages 7–10 of the V3 Complete Report architecture:
  Page 7 (Sec 07A): Epidermal Friction Ridge Anatomy & Prenatal Weeks 13–19 Formation
  Page 8 (Sec 07B): Primary Pattern Archetypes (Arch, Loop, Whorl), Landmarks & 5-State Protocol
  Page 9 (Sec 08A): Right-Hand Palmar Orientation & Digit Impressions (Digits R1–R5)
  Page 10 (Sec 08B): Left-Hand Palmar Orientation, Digit Impressions (Digits L1–L5) & Verified Summary
"""

from typing import Any, Dict, List

from apps.assessments.services.v3_complete_report.copy_en import (
    FINGER_LABELS_EN,
    PATTERN_LABELS_EN,
    QUALITY_LABELS_EN,
    REVIEW_STATE_LABELS_EN,
)
from apps.assessments.services.v3_complete_report.copy_bn import (
    FINGER_LABELS_BN,
    PATTERN_LABELS_BN,
    QUALITY_LABELS_BN,
    REVIEW_STATE_LABELS_BN,
)
from apps.assessments.services.v3_complete_report.illustrations import (
    _svg_epidermal_cross_section_and_timeline,
    _svg_pattern_landmarks_triptych,
    _svg_hand_orientation_right,
    _svg_hand_orientation_left,
)


def build_part2_biometrics_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Returns ordered PageDescriptor dicts for Part II (Pages 7–10).
    """
    is_bn = ctx["is_bn"]
    c = ctx["c"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    fp_summary = ctx["fp_summary"]
    crop_map = ctx["crop_map"]
    build_finger_card_large = ctx["build_finger_card_large"]

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # PAGE 7: EPIDERMAL FRICTION RIDGE ANATOMY & PRENATAL MORPHOGENESIS
    # =========================================================================
    def render_page_7(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-07A">
            <div class="v3-main">
                {make_header(c['p7_tag'])}
                <div class="sec-tag">{c['p7_tag']}</div>
                <h1 class="page-h1">{c['p7_title']}</h1>
                <p class="page-lead">{c['p7_lead']}</p>

                <h2 class="sub-h2">{c['p7_sub1']}</h2>
                {_svg_epidermal_cross_section_and_timeline(is_bn)}

                <h2 class="sub-h2">{c['p7_sub2']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:28%;">{'শারীরবৃত্তীয় স্তর ও উপাদান' if is_bn else 'Anatomical Layer / Structure'}</th>
                            <th style="width:42%;">{'জীববৈজ্ঞানিক গঠন ও কার্যাবলি' if is_bn else 'Biological Structure & Function'}</th>
                            <th style="width:30%;">{'মূল্যায়ন প্রতিবেদনে প্রাসঙ্গিকতা' if is_bn else 'Relevance in Biometric Documentation'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'উপরিত্বকীয় ঘর্ষণ রেখা (Epidermal Friction Ridges)' if is_bn else 'Epidermal Friction Ridges'}</strong></td>
                            <td>{'আঙুলের ডগার বহিরাবরণে উঁচু রেখা (Ridges) এবং নিচু খাঁজ (Furrows), যা বস্তু আঁকড়ে ধরতে ঘর্ষণ তৈরি করে।' if is_bn else 'Raised ridges and recessed furrows on the outer palmar epidermis that provide mechanical grip and tactile friction.'}</td>
                            <td>{'অপটিক্যাল স্ক্যানে গাঢ় রেখা হিসেবে দৃশ্যমান হয় এবং কোর ও ডেল্টা গঠন করে।' if is_bn else 'Appears as dark lines on optical scans forming Core and Delta landmarks.'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ডার্মাল প্যাপিলা (Dermal Papillae Pegs)' if is_bn else 'Dermal Papillae Pegs'}</strong></td>
                            <td>{'উপরিত্বক ও অন্তঃত্বকের সংযোগস্থলে দ্বৈত সারির খুঁটির মতো গঠন, যা রেখার বিন্যাসকে স্থায়ীভাবে ধরে রাখে।' if is_bn else 'Double-row interlocking dermal pegs anchoring the epidermis to the dermis, locking ridge geometry for life.'}</td>
                            <td>{'পৃষ্ঠতলের ক্ষুদ্র আঁচড় বা ক্ষয় সত্ত্বেও ছাপের মূল প্যাটার্ন অপরিবর্তিত রাখে।' if is_bn else 'Ensures pattern permanence across childhood and adulthood.'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'প্রাক-জন্ম ভোলার প্যাড (Prenatal Volar Pads)' if is_bn else 'Prenatal Volar Pads (Weeks 10–19)'}</strong></td>
                            <td>{'গর্ভাবস্থার ১০–১৯ সপ্তাহে আঙুলের ডগার ভোলার প্যাডের উচ্চতা ও প্রতিসাম্য অনুযায়ী আর্চ, লুপ বা হোর্ল গঠিত হয়।' if is_bn else 'Transient embryological pads whose height and symmetry during weeks 13–19 govern whether ridges form Arch, Loop, or Whorl.'}</td>
                            <td>{'১৯ সপ্তাহের পর এই শারীরিক গঠন স্থির হয় এবং শিক্ষার দ্বারা পরিবর্তিত হয় না।' if is_bn else 'Finalized by week 19 in utero; unaffected by postnatal schooling.'}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{c['p7_sub3']}</h2>
                <div class="scope-card">
                    <div>
                        {'• <strong>শারীরিক স্থায়িত্ব বনাম মস্তিষ্কের নমনীয়তা (Neuroplasticity):</strong> আঙুলের ঘর্ষণ রেখা জন্মের আগেই স্থির হয়ে যায়, কিন্তু মানুষের মস্তিষ্ক ও শিখন দক্ষতা আজীবন পরিবর্তনশীল। নিয়মিত অধ্যয়ন, কৌতূহল ও সঠিক নির্দেশনার মাধ্যমে শিক্ষার্থী যেকোনো বিষয়ে দক্ষতা অর্জন করতে পারে।<br/>'
                         '• <strong>বৈজ্ঞানিক সতর্কবার্তা:</strong> আঙুলের ছাপ কেবল শারীরিক পরিচয় ও রূপতত্ত্ব নথিবদ্ধকরণের জন্য ব্যবহৃত হয়; এটি থেকে কখনোই বুদ্ধিমত্তা বা ভবিষ্যৎ পেশা নির্ধারণ করা যায় না।'
                         if is_bn else
                         '• <strong>Anatomical Permanence vs. Cognitive Neuroplasticity:</strong> While epidermal friction ridges remain fixed after week 19 of gestation, the human brain continuously forms new neural pathways through study, practice, and encouragement.<br/>'
                         '• <strong>Scientific Boundary:</strong> Fingerprint morphology is documented strictly as physical anatomy (Cummins & Midlo, 1943) and is never used to infer academic potential or career destiny.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-07A",
        "part_number": 2,
        "section_number": "০৭-ক" if is_bn else "07A",
        "toc_title": "ত্বকের ঘর্ষণ রেখার শারীরস্থান ও প্রাক-জন্ম গঠন প্রক্রিয়া" if is_bn else "Epidermal Friction Ridge Anatomy & Prenatal Formation",
        "bookmark_title": "অধ্যায় ৭-ক: ত্বকের ঘর্ষণ রেখার শারীরস্থান" if is_bn else "Section 7A: Epidermal Friction Ridge Anatomy",
        "is_continuation": False,
        "render_fn": render_page_7,
    })

    # =========================================================================
    # PAGE 8: PATTERN CLASSIFICATION, QUALITY METRICS & 5-STATE PROTOCOL
    # =========================================================================
    def render_page_8(page_num: int, total_pages: int) -> str:
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-07B">
            <div class="v3-main">
                {make_header(c['p8_tag'])}
                <div class="sec-tag">{c['p8_tag']}</div>
                <h1 class="page-h1">{c['p8_title']}</h1>
                <p class="page-lead">{c['p8_lead']}</p>

                <h2 class="sub-h2">{c['p8_sub1']}</h2>
                {_svg_pattern_landmarks_triptych(is_bn)}

                <h2 class="sub-h2">{c['p8_sub2']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:26%;">{'পরিমাপক সূচক (Metric)' if is_bn else 'Biometric / Optical Metric'}</th>
                            <th style="width:42%;">{'শারীরবৃত্তীয় ও অপটিক্যাল সংজ্ঞা' if is_bn else 'Anatomical & Optical Definition'}</th>
                            <th style="width:32%;">{'প্রতিবেদনে প্রদর্শনের নিয়ম' if is_bn else 'Verification & Reporting Rule'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'কোর ও ডেল্টা ট্রাইরেডিয়াস (Core & Delta)' if is_bn else 'Core & Delta Triradius'}</strong></td>
                            <td>{'কোর হলো রেখার কেন্দ্রীয় বাঁক এবং ডেল্টা হলো তিনটি দিকমুখী রেখা প্রবাহের ত্রিভুজাকার সংযোগস্থল।' if is_bn else 'The Core is the central ridge turnaround; the Delta is the triangular junction where three ridge systems converge.'}</td>
                            <td>{'কেবল মানব পর্যালোচক কর্তৃক যাচাইয়ের পর শ্রেণিবিন্যাস নিশ্চিত করা হয়।' if is_bn else 'Verified by human reviewer (Arch: 0, Loop: 1, Whorl: 2+ deltas).'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ল্যাপ্লাসিয়ান স্পষ্টতা ও কনট্রাস্ট (Sharpness & Contrast)' if is_bn else 'Optical Sharpness (S) & Contrast (C)'}</strong></td>
                            <td>{'ল্যাপ্লাসিয়ান ভ্যারিয়েন্স (Sharpness) ও গ্রেস্কেল কনট্রাস্ট ছাপের রেখার সূক্ষ্মতা ও স্পষ্টতা পরিমাপ করে।' if is_bn else 'Laplacian variance (S) and grayscale spread (C) quantify ridge boundary clarity prior to human review.'}</td>
                            <td>{'ঝাপসা বা কম কনট্রাস্টযুক্ত ছাপকে "মান বাতিল (Rejected Quality)" হিসেবে চিহ্নিত করা হয়।' if is_bn else 'Blurred or smudged prints are flagged as Rejected Quality for retake.'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'রিজ কাউন্ট ও ATD কোণ (TRC & ATD Angle)' if is_bn else 'Ridge Count (TRC) & ATD Angle'}</strong></td>
                            <td>{'কোর থেকে ডেল্টা পর্যন্ত রেখার সংখ্যা (TRC) এবং হাতের তালুর ট্রাইরেডিয়াস কোণ (ATD)।' if is_bn else 'Ridge count between core and delta (TRC) and palmar triradius angle (ATD).'}</td>
                            <td>{'কখনোই অনুমান করা হয় না এবং কোনো বুদ্ধিমত্তা স্কোরিংয়ে ব্যবহৃত হয় না।' if is_bn else 'Never estimated or used to calculate cognitive or educational scores.'}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{c['p8_sub3']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:26%;">{'পর্যালোচনা স্থিতি (Review State)' if is_bn else 'Canonical Review State'}</th>
                            <th style="width:44%;">{'মানদণ্ড ও যাচাইকরণ শর্ত' if is_bn else 'Verification Condition'}</th>
                            <th style="width:30%;">{'বিন্যাস গণনায় অন্তর্ভুক্তি' if is_bn else 'Inclusion in Verified Tally'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><span class="f-badge f-badge-green">{REVIEW_STATE_LABELS_BN['CLASSIFIED'] if is_bn else REVIEW_STATE_LABELS_EN['CLASSIFIED']}</span></td>
                            <td>{'মানব মূল্যায়নকারী কর্তৃক যাচাইকৃত এবং আর্চ, লুপ বা হোর্ল হিসেবে শ্রেণিবদ্ধ।' if is_bn else 'Reviewed by a certified assessor and assigned Arch, Loop, or Whorl.'}</td>
                            <td>{'যাচাইকৃত বিন্যাস সারাংশে অন্তর্ভুক্ত।' if is_bn else 'Included in verified pattern distribution.'}</td>
                        </tr>
                        <tr>
                            <td><span class="f-badge f-badge-amber">{REVIEW_STATE_LABELS_BN['AWAITING_REVIEW'] if is_bn else REVIEW_STATE_LABELS_EN['AWAITING_REVIEW']}</span></td>
                            <td>{'ছাপটি সংগৃহীত হয়েছে কিন্তু এখনো মানব মূল্যায়নকারী কর্তৃক যাচাই করা হয়নি।' if is_bn else 'Image captured by optical pipeline; awaiting human staff verification.'}</td>
                            <td>{'মানব যাচাইয়ের আগে স্বয়ংক্রিয়ভাবে শ্রেণিবদ্ধ করা হয় না।' if is_bn else 'Never auto-classified prior to human review.'}</td>
                        </tr>
                        <tr>
                            <td><span class="f-badge f-badge-slate">{REVIEW_STATE_LABELS_BN['CONFIRMED_UNCLASSIFIABLE'] if is_bn else REVIEW_STATE_LABELS_EN['CONFIRMED_UNCLASSIFIABLE']}</span></td>
                            <td>{'মানব মূল্যায়নকারী যাচাই করে নিশ্চিত করেছেন যে ল্যান্ডমার্ক অস্পষ্ট।' if is_bn else 'Reviewed by staff and confirmed unclear / ambiguous landmarks.'}</td>
                            <td>{'অশ্রেণিবদ্ধযোগ্য হিসেবে পৃথকভাবে গণনা করা হয়।' if is_bn else 'Counted separately as Confirmed Unclassifiable.'}</td>
                        </tr>
                        <tr>
                            <td><span class="f-badge f-badge-red">{REVIEW_STATE_LABELS_BN['REJECTED_QUALITY'] if is_bn else REVIEW_STATE_LABELS_EN['REJECTED_QUALITY']}</span></td>
                            <td>{'ঝাপসা, কালি লেপ্টে যাওয়া বা আংশিক ছাপের কারণে মান বাতিল।' if is_bn else 'Rejected due to blur, low contrast, smudge, or partial clipping.'}</td>
                            <td>{'পুনরায় ছাপ সংগ্রহের (Retake) জন্য চিহ্নিত।' if is_bn else 'Flagged for optical recapture (Retake).'}</td>
                        </tr>
                        <tr>
                            <td><span class="f-badge f-badge-muted">{REVIEW_STATE_LABELS_BN['NOT_CAPTURED'] if is_bn else REVIEW_STATE_LABELS_EN['NOT_CAPTURED']}</span></td>
                            <td>{'এই আঙুলের কোনো ছাপ ফাইল এখনো আপলোড বা সংগৃহীত হয়নি।' if is_bn else 'No fingerprint image has been captured or uploaded for this digit.'}</td>
                            <td>{'সংগৃহীত নয় হিসেবে চিহ্নিত।' if is_bn else 'Tracked as Not Captured / Missing.'}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-07B",
        "part_number": 2,
        "section_number": "০৭-খ" if is_bn else "07B",
        "toc_title": "প্রধান ছাপের ধরন (আর্চ, লুপ, হোর্ল) ও পাঁচ-স্তরীয় যাচাই প্রোটোকল" if is_bn else "Pattern Archetypes (Arch, Loop, Whorl) & 5-State Protocol",
        "bookmark_title": "অধ্যায় ৭-খ: ছাপের শ্রেণিবিন্যাস ও যাচাই প্রোটোকল" if is_bn else "Section 7B: Pattern Taxonomy & Review Protocol",
        "is_continuation": False,
        "render_fn": render_page_8,
    })

    # =========================================================================
    # PAGE 9: RIGHT-HAND BIOMETRIC GALLERY (DIGITS R1 TO R5)
    # =========================================================================
    right_fingers = ["R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE"]

    def render_hand_ledger_rows(finger_codes: List[str]) -> str:
        rows = ""
        f_labels = FINGER_LABELS_BN if is_bn else FINGER_LABELS_EN
        p_labels = PATTERN_LABELS_BN if is_bn else PATTERN_LABELS_EN
        q_labels = QUALITY_LABELS_BN if is_bn else QUALITY_LABELS_EN
        s_labels = REVIEW_STATE_LABELS_BN if is_bn else REVIEW_STATE_LABELS_EN
        badge_cls_map = {
            "CLASSIFIED": "f-badge-green",
            "AWAITING_REVIEW": "f-badge-amber",
            "CONFIRMED_UNCLASSIFIABLE": "f-badge-slate",
            "REJECTED_QUALITY": "f-badge-red",
            "NOT_CAPTURED": "f-badge-muted",
        }
        for fc in finger_codes:
            f_meta = f_labels[fc]
            crop = crop_map.get(fc)
            if crop is not None:
                r_state = crop.review_state
                q_txt = q_labels.get(crop.quality_status, crop.quality_status)
                sharp_s = fmt_num(f"{crop.sharpness_score:.1f}")
                contr_s = fmt_num(f"{crop.contrast_score:.1f}")
                pat_txt = (
                    p_labels.get(crop.pattern, crop.pattern)
                    if r_state == "CLASSIFIED"
                    else s_labels.get(r_state, r_state)
                )
            else:
                r_state = "NOT_CAPTURED"
                q_txt = q_labels["MISSING"]
                sharp_s = fmt_num("0.0")
                contr_s = fmt_num("0.0")
                pat_txt = s_labels["NOT_CAPTURED"]

            b_cls = badge_cls_map.get(r_state, "f-badge-muted")
            s_lbl = s_labels.get(r_state, r_state)
            rows += f"""
            <tr>
                <td><strong>{f_meta[2]}</strong></td>
                <td>{q_txt}</td>
                <td>{sharp_s} / {contr_s}</td>
                <td><strong>{pat_txt}</strong></td>
                <td><span class="f-badge {b_cls}">{s_lbl}</span></td>
            </tr>
            """
        return rows

    def render_page_9(page_num: int, total_pages: int) -> str:
        right_cards_html = "".join(build_finger_card_large(fc) for fc in right_fingers)
        right_ledger_rows = render_hand_ledger_rows(right_fingers)
        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-08A">
            <div class="v3-main">
                {make_header(c['p9_tag'])}
                <div class="sec-tag">{c['p9_tag']}</div>
                <h1 class="page-h1">{c['p9_title']}</h1>
                <p class="page-lead">{c['p9_lead']}</p>

                <h2 class="sub-h2">{c['p9_sub1']}</h2>
                {_svg_hand_orientation_right(is_bn)}

                <h2 class="sub-h2">{c['p9_sub2']}</h2>
                <div class="v3-finger-grid-large">
                    {right_cards_html}
                </div>

                <h2 class="sub-h2">{c['p9_sub3']}</h2>
                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:25%;">{'আঙুলের নাম (Digit)' if is_bn else 'Anatomical Digit'}</th>
                            <th style="width:18%;">{'ছাপের মান' if is_bn else 'Image Quality'}</th>
                            <th style="width:19%;">{'স্পষ্টতা / কনট্রাস্ট' if is_bn else 'Sharpness / Contrast'}</th>
                            <th style="width:18%;">{'যাচাইকৃত ধরন' if is_bn else 'Verified Pattern'}</th>
                            <th style="width:20%;">{'পর্যালোচনা স্থিতি' if is_bn else 'Review State'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        {right_ledger_rows}
                    </tbody>
                </table>

                <div class="scope-card">
                    <div>
                        {'<strong>গোপনীয়তা ও অ-অনুমানমূলক সুরক্ষা:</strong> উপরের প্রতিটি ছাপ ব্যক্তিগত স্টোরেজ থেকে সরাসরি এনক্রিপ্টেড ডেটা হিসেবে যুক্ত করা হয়েছে (কোনো পাবলিক ইউআরএল ব্যবহৃত হয়নি)। মানব পর্যালোচনার আগে কোনো ছাপ স্বয়ংক্রিয়ভাবে শ্রেণিবদ্ধ করা হয় না।'
                         if is_bn else
                         '<strong>Privacy & Non-Inference Guard:</strong> All authorized digit crops are rendered directly from private storage via embedded data URIs (zero public URLs). Unreviewed impressions remain strictly in AWAITING REVIEW until verified by a trained assessor.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-08A",
        "part_number": 2,
        "section_number": "০৮-ক" if is_bn else "08A",
        "toc_title": "ডান হাতের পাঁচ আঙুলের বায়োমেট্রিক ছাপ গ্যালারি (R1–R5)" if is_bn else "Right-Hand Five-Digit Biometric Gallery (Digits R1–R5)",
        "bookmark_title": "অধ্যায় ৮-ক: ডান হাতের বায়োমেট্রিক গ্যালারি (R1–R5)" if is_bn else "Section 8A: Right-Hand Biometric Gallery (R1–R5)",
        "is_continuation": False,
        "render_fn": render_page_9,
    })

    # =========================================================================
    # PAGE 10: LEFT-HAND BIOMETRIC GALLERY (DIGITS L1 TO L5) & VERIFIED SUMMARY
    # =========================================================================
    left_fingers = ["L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"]

    def render_page_10(page_num: int, total_pages: int) -> str:
        left_cards_html = "".join(build_finger_card_large(fc) for fc in left_fingers)
        v_dist = fp_summary["verified_pattern_distribution"]
        n_class = fp_summary["classified_count"]

        def pat_pct(cnt: int) -> str:
            if n_class <= 0:
                return "০.০%" if is_bn else "0.0%"
            return fmt_num(f"{(cnt / n_class) * 100.0:.1f}%")

        return f"""
        <div class="v3-page" id="v3-p3a-page-{page_num:02d}" data-section-id="SEC-08B">
            <div class="v3-main">
                {make_header(c['p10_tag'])}
                <div class="sec-tag">{c['p10_tag']}</div>
                <h1 class="page-h1">{c['p10_title']}</h1>
                <p class="page-lead">{c['p10_lead']}</p>

                <h2 class="sub-h2">{c['p10_sub1']}</h2>
                {_svg_hand_orientation_left(is_bn)}

                <h2 class="sub-h2">{c['p10_sub2']}</h2>
                <div class="v3-finger-grid-large">
                    {left_cards_html}
                </div>

                <h2 class="sub-h2">{c['p10_sub3']}</h2>
                <div class="provenance-strip">
                    <strong>{'১০ আঙুলের ৫-স্তরীয় পর্যালোচনা ট্যালি:' if is_bn else '10-Finger 5-State Review Tally:'}</strong>
                    &nbsp; {'শ্রেণিবদ্ধ:' if is_bn else 'Classified:'} <strong>{fmt_num(fp_summary['classified_count'])}</strong>
                    &nbsp;&bull;&nbsp; {'অপেক্ষমান:' if is_bn else 'Awaiting Review:'} <strong>{fmt_num(fp_summary['awaiting_review_count'])}</strong>
                    &nbsp;&bull;&nbsp; {'অস্পষ্ট নিশ্চিতকৃত:' if is_bn else 'Confirmed Unclassifiable:'} <strong>{fmt_num(fp_summary['confirmed_unclassifiable_count'])}</strong>
                    &nbsp;&bull;&nbsp; {'মান বাতিল:' if is_bn else 'Rejected Quality:'} <strong>{fmt_num(fp_summary['rejected_quality_count'])}</strong>
                    &nbsp;&bull;&nbsp; {'সংগৃহীত নয়:' if is_bn else 'Not Captured:'} <strong>{fmt_num(fp_summary['not_captured_count'])}</strong>
                </div>

                <table class="v3-table v3-table-compact">
                    <thead>
                        <tr>
                            <th style="width:26%;">{'প্যাটার্ন শ্রেণি (Pattern Family)' if is_bn else 'Morphological Pattern Class'}</th>
                            <th style="width:16%;">{'যাচাইকৃত সংখ্যা' if is_bn else 'Verified Digits'}</th>
                            <th style="width:18%;">{f'শতাংশ (N={fmt_num(n_class)})' if is_bn else f'Verified Share (N={n_class})'}</th>
                            <th style="width:40%;">{'শারীরবৃত্তীয় ল্যান্ডমার্ক বৈশিষ্ট্য (Cummins & Midlo, 1943)' if is_bn else 'Defining Anatomical Landmarks (Cummins & Midlo, 1943)'}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>{'লুপ (Loop — Ulnar / Radial)' if is_bn else 'Loop (Ulnar / Radial)'}</strong></td>
                            <td><strong>{fmt_num(v_dist['LOOP'])}</strong></td>
                            <td><strong>{pat_pct(v_dist['LOOP'])}</strong></td>
                            <td>{'১টি কেন্দ্রীয় কোর এবং ১টি ডেল্টা ট্রাইরেডিয়াস (Δ = ১)' if is_bn else 'Single central core with one recurving delta triradius (Delta = 1)'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'হোর্ল (Whorl — Spiral / Concentric)' if is_bn else 'Whorl (Spiral / Concentric)'}</strong></td>
                            <td><strong>{fmt_num(v_dist['WHORL'])}</strong></td>
                            <td><strong>{pat_pct(v_dist['WHORL'])}</strong></td>
                            <td>{'বৃত্তাকার বা সর্পিল রেখা এবং কমপক্ষে ২টি ডেল্টা (Δ ≥ ২)' if is_bn else 'Concentric or spiral ridge circuits with two or more deltas (Delta >= 2)'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'আর্চ (Arch — Plain / Tented)' if is_bn else 'Arch (Plain / Tented)'}</strong></td>
                            <td><strong>{fmt_num(v_dist['ARCH'])}</strong></td>
                            <td><strong>{pat_pct(v_dist['ARCH'])}</strong></td>
                            <td>{'অবিচ্ছিন্ন ঢেউয়ের মতো রেখা প্রবাহ; কোনো ডেল্টা নেই (Δ = ০)' if is_bn else 'Continuous wave-like ridge elevation with zero delta landmarks (Delta = 0)'}</td>
                        </tr>
                    </tbody>
                </table>

                <div class="scope-card">
                    <div>
                        {'<strong>পর্ব ২ সমাপ্তি ও অ-অনুমানমূলক প্রত্যয়ন:</strong> উপরে প্রদর্শিত দশ আঙুলের ছাপ ও বিন্যাস কেবল শারীরবৃত্তীয় নথিবদ্ধকরণ। এই শারীরিক ছাপ থেকে কোনো বুদ্ধিমত্তা (IQ), ব্যক্তিত্ব বা ক্যারিয়ার উপযোগিতা নির্ধারণ করা হয় না।'
                         if is_bn else
                         '<strong>Part II Completion & Non-Inference Certification:</strong> The ten-finger dermatoglyphic records above document physical friction-ridge morphology only. Zero cognitive, personality, or career aptitude inferences are derived from these impressions.'}
                    </div>
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-08B",
        "part_number": 2,
        "section_number": "০৮-খ" if is_bn else "08B",
        "toc_title": "বাম হাতের ছাপ গ্যালারি (L1–L5) ও ১০ আঙুলের যাচাইকৃত বিন্যাস" if is_bn else "Left-Hand Biometric Gallery (Digits L1–L5) & Verified Summary",
        "bookmark_title": "অধ্যায় ৮-খ: বাম হাতের গ্যালারি ও বিন্যাস সারাংশ" if is_bn else "Section 8B: Left-Hand Gallery & Verified Pattern Summary",
        "is_continuation": False,
        "render_fn": render_page_10,
    })

    return descriptors
