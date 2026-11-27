"""
TeacherMitra V3 Complete Report — Part VI (Governance, Limitations, Glossary & Sign-Off)
(Work Package P3-F, Canonical Pages 31–32)
========================================================================================
Implements Canonical Pages 31–32:
  - Canonical Page 31 (SEC-23): Scientific Limitations & Bilingual Technical/Educational Glossary
  - Canonical Page 32 (SEC-24): Consent Audit, Report Version Provenance, Authenticity Information
    & Counsellor / Guardian Sign-Off

HONESTY & COMPLIANCE GUARANTEES:
  - Does NOT invent a QR verification service or certify unimplemented electronic signatures.
  - States clearly how authenticity is verified through the assessment centre and record reference.
  - Preserves consent audit metadata (`GRANTED`, timestamp, recorded_by) and exact schema/template/scoring versions.
"""

import html as html_lib
from typing import Any, Dict, List


def build_part7_governance_pages(ctx: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Builds ordered PageDescriptor dicts for Part VI Governance (Canonical Pages 31–32, P3-F).
    """
    is_bn = ctx["is_bn"]
    fmt_num = ctx["fmt_num"]
    make_header = ctx["make_header"]
    make_footer = ctx["make_footer"]
    brand = ctx["brand"]
    assessment = ctx["assessment"]

    descriptors: List[Dict[str, Any]] = []

    # =========================================================================
    # CANONICAL PAGE 31 (SEC-23): SCIENTIFIC LIMITATIONS & BILINGUAL GLOSSARY
    # =========================================================================
    def render_page_31_limitations_glossary(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ২৩ • বৈজ্ঞানিক সীমাবদ্ধতা ও দ্বিভাষিক শব্দকোষ" if is_bn else "PART VI • SECTION 23 • SCIENTIFIC LIMITATIONS & BILINGUAL GLOSSARY"
        h1 = "বৈজ্ঞানিক সীমাবদ্ধতা, নৈতিক নীতিমালা এবং দ্বিভাষিক শিক্ষামূলক শব্দকোষ" if is_bn else "Scientific Limitations, Methodological Boundaries & Bilingual Glossary"
        lead = (
            "এই প্রতিবেদনের সঠিক, দায়িত্বশীল ও বিজ্ঞানসম্মত ব্যবহারের জন্য ছয়টি আবশ্যিক সীমাবদ্ধতা এবং ব্যবহৃত পরিভাষার সহজ ব্যাখ্যা।"
            if is_bn
            else "Six mandatory methodological boundaries governing responsible interpretation of this report, paired with a plain-language glossary of anatomical and study terms."
        )

        limitations = (
            [
                ("১. অ-চিকিৎসা ও অ-ক্লিনিক্যাল পরিধি", "এই প্রতিবেদন কোনো চিকিৎসা, স্নায়বিক বা মনস্তাত্ত্বিক রোগনির্ণয় নয়। এটি শিক্ষামূলক আত্ম-প্রতিফলনের সহায়ক নথি।"),
                ("২. কোনো আইকিউ (IQ) পরীক্ষা নয়", "এখানে কোনো প্রমিত ক্লিনিক্যাল আইকিউ বা বুদ্ধিমত্তা পরীক্ষা গৃহীত হয়নি; ৮টি ক্ষেত্র কেবল বর্তমান কার্যক্রমের আগ্রহ নির্দেশ করে।"),
                ("৩. বায়োমেট্রিক-মনস্তাত্ত্বিক বিচ্ছিন্নতা", "আঙুলের ছাপের রেখা (Arch, Loop, Whorl) কেবল শারীরবৃত্তীয় রূপতত্ত্ব; এটি থেকে কখনোই মস্তিষ্কের ক্ষমতা, ব্যক্তিত্ব বা ক্যারিয়ার নির্ধারণ করা হয় না।"),
                ("৪. অ-নির্ধারণমূলক ও পরিবর্তনশীল", "শিক্ষার্থীর শিখন স্বাচ্ছন্দ্য, শখ ও আগ্রহ বয়স ও অনুশীলনের সাথে পরিবর্তিত হয়; কোনো ফলাফলই স্থায়ী সীমা নয়।"),
                ("৫. স্ব-প্রতিবেদনের প্রেক্ষাপট", "প্রশ্নপত্রের স্কোর শিক্ষার্থীর বর্তমান উপলব্ধির প্রতিফলন; অনুত্তরিত বা খসড়া ক্ষেত্র কখনোই কাল্পনিক সংখ্যায় পূরণ করা হয় না।"),
                ("৬. গোপনীয়তা ও সম্মতি সুরক্ষা", "শিক্ষার্থীর ছবি ও আঙুলের ছাপ ব্যক্তিগত সুরক্ষিত স্টোরেজে সংরক্ষিত এবং কেবল যাচাইকৃত সম্মতি ও অনুমোদিত কেন্দ্রের মাধ্যমেই প্রদর্শিত হয়।"),
            ]
            if is_bn
            else [
                ("1. Non-Medical & Non-Clinical Scope", "This report is an educational guidance document—not a medical, neurological, or clinical psychological diagnosis."),
                ("2. Not an IQ or Cognitive Test", "No standardized clinical IQ battery was administered; the 8 activity domains measure current self-reported enjoyment only."),
                ("3. Strict Biometric–Psychometric Firewall", "Fingerprint patterns (Arch, Loop, Whorl) document prenatal epidermal morphology only and are never used to infer brain lobes, personality, or career destiny."),
                ("4. Non-Deterministic Growth Mindset", "Study preferences, habits, and career curiosities evolve naturally with age, instruction, and practice."),
                ("5. Self-Report Context & Zero Fabrication", "Questionnaire profiles reflect current student/family input; unanswered or DRAFT items are never substituted with synthetic scores."),
                ("6. Consent & Private Media Protection", "Student photos and fingerprint impressions are stored privately and never exposed through public media URLs."),
            ]
        )

        lim_rows = "".join(
            f"<tr><td style='width:31%;'><strong>{t}</strong></td><td style='width:69%;'>{d}</td></tr>"
            for t, d in limitations
        )

        glossary = (
            [
                ("আর্চ / লুপ / হোর্ল (Arch / Loop / Whorl)", "আঙুলের ডগার ঘর্ষণ রেখার তিনটি প্রধান শারীরবৃত্তীয় ধরন (যথাক্রমে ০, ১ ও ≥২টি ডেল্টা বিশিষ্ট)।"),
                ("ডেল্টা (Delta Triradius)", "তিন দিক থেকে আগত ত্বকের ঘর্ষণ রেখার ত্রিকোণাকার সংযোগস্থল, যা ছাপ শ্রেণিবিন্যাসে ব্যবহৃত হয়।"),
                ("সক্রিয় পুনরাবৃত্তি (Active Recall)", "পাঠ্যবই বন্ধ করে নিজের স্মৃতি থেকে মূল ধারণা ও উত্তর বের করার প্রমাণিত অধ্যয়ন কৌশল।"),
                ("ব্যবধানভিত্তিক পুনরাবৃত্তি (Spaced Repetition)", "দীর্ঘমেয়াদী স্মৃতির জন্য ১ম, ৩য়, ৭ম ও ২১তম দিনে পরিকল্পিত বিরতিতে রিভিশন করার পদ্ধতি।"),
                ("কর্নেল নোট (Cornell Notes)", "প্রশ্ন-সূত্র (Cue), মূল নোট এবং নিচে ২ লাইনের সারাংশ—এই তিন অংশে বিভক্ত সুশৃঙ্খল নোট পদ্ধতি।"),
                ("পোমোডোরো ব্লক (Pomodoro Block)", "নির্দিষ্ট সময় (যেমন ৪৫ মিনিট) বিক্ষেপহীন মনোযোগের পর ১০ মিনিটের স্ক্রিনমুক্ত বিরতি নেওয়ার ছন্দ।"),
                ("SWOT প্রতিফলন", "শিক্ষার্থীর শক্তি (Strengths), উন্নয়নের ক্ষেত্র (Weaknesses), সুযোগ (Opportunities) ও অধ্যয়ন ঝুঁকি (Threats)-এর উৎস-সংযুক্ত তালিকা।"),
            ]
            if is_bn
            else [
                ("Arch / Loop / Whorl", "The three primary anatomical friction-ridge pattern families (0, 1, and >=2 delta landmarks respectively)."),
                ("Delta Triradius", "A triangular anatomical landmark where three diverging friction-ridge flows meet."),
                ("Active Recall", "An evidence-based study technique of retrieving concepts from memory without looking at the textbook."),
                ("Spaced Repetition", "Reviewing material at expanding intervals (e.g., Days 1, 3, 7, 21) to strengthen long-term retention."),
                ("Cornell Notes", "A structured 3-zone notebook layout separating Cue questions, Main Notes, and a 2-line Summary."),
                ("Worked Examples", "Studying a fully solved step-by-step problem before independently solving a parallel practice problem."),
                ("Educational SWOT", "A source-attributed reflection of recorded Strengths, Growth Areas, Exploration Opportunities, and Study Risks."),
            ]
        )
        gloss_rows = "".join(
            f"<tr><td style='width:31%;'><strong>{t}</strong></td><td style='width:69%;'>{d}</td></tr>"
            for t, d in glossary
        )

        return f"""
        <div class="v3-page" id="v3-p3f-page-{page_num:02d}" data-section-id="SEC-23" data-canonical-page="31">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ৩১' if is_bn else 'CANONICAL PAGE 31'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. ছয়টি আবশ্যিক বৈজ্ঞানিক ও নৈতিক সীমাবদ্ধতা' if is_bn else '1. Six Mandatory Scientific & Methodological Limitations'}</h2>
                <table class="v3-table v3-table-compact">
                    <tbody>{lim_rows}</tbody>
                </table>

                <h2 class="sub-h2">{'২. দ্বিভাষিক কারিগরি ও শিক্ষামূলক শব্দকোষ' if is_bn else '2. Bilingual Technical & Educational Glossary'}</h2>
                <table class="v3-table v3-table-compact" style="margin-bottom:0;">
                    <tbody>{gloss_rows}</tbody>
                </table>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-23",
        "canonical_page": "31",
        "part_number": 6,
        "section_number": "২৩" if is_bn else "23",
        "toc_title": "বৈজ্ঞানিক সীমাবদ্ধতা এবং দ্বিভাষিক শিক্ষামূলক শব্দকোষ" if is_bn else "Scientific Limitations & Bilingual Educational Glossary",
        "bookmark_title": "অধ্যায় ২৩: বৈজ্ঞানিক সীমাবদ্ধতা ও শব্দকোষ" if is_bn else "Section 23: Scientific Limitations & Glossary",
        "is_continuation": False,
        "render_fn": render_page_31_limitations_glossary,
    })

    # =========================================================================
    # CANONICAL PAGE 32 (SEC-24): CONSENT, PROVENANCE, AUTHENTICITY & SIGN-OFF
    # =========================================================================
    def render_page_32_signoff(page_num: int, total_pages: int) -> str:
        tag = "পর্ব ৬ • অধ্যায় ২৪ • সম্মতি অডিট, সংস্করণ প্রত্যয়ন ও স্বাক্ষর" if is_bn else "PART VI • SECTION 24 • CONSENT, PROVENANCE, AUTHENTICITY & SIGN-OFF"
        h1 = "বায়োমেট্রিক সম্মতি, সংস্করণ প্রত্যয়ন, সত্যতা যাচাই ও স্বাক্ষর পাতা" if is_bn else "Consent Audit, Version Provenance, Authenticity & Counsellor Sign-Off"
        lead = (
            "প্রতিবেদনটির সংস্করণ, বায়োমেট্রিক সম্মতির অডিট তথ্য, সত্যতা যাচাইয়ের পদ্ধতি এবং কাউন্সেলর ও অভিভাবকের আনুষ্ঠানিক স্বাক্ষরের স্থান।"
            if is_bn
            else "Formal provenance ledger recording biometric consent, report schema and scoring versions, centre-based authenticity verification, and physical review sign-off."
        )

        consent_by_user = getattr(assessment, "consent_recorded_by", None)
        consent_by_name = html_lib.escape(
            (consent_by_user.name or consent_by_user.email)
            if consent_by_user
            else ctx["assessor_name"]
        )
        centre_code = html_lib.escape(assessment.centre.code if assessment.centre else "TM-CENTRE")

        return f"""
        <div class="v3-page" id="v3-p3f-page-{page_num:02d}" data-section-id="SEC-24" data-canonical-page="32">
            <div class="v3-main">
                {make_header(tag)}
                <div class="sec-tag">{tag} &bull; {'ক্যানোনিকাল পৃষ্ঠা ৩২' if is_bn else 'CANONICAL PAGE 32'}</div>
                <h1 class="page-h1">{h1}</h1>
                <p class="page-lead">{lead}</p>

                <h2 class="sub-h2">{'১. বায়োমেট্রিক সম্মতি ও সংস্করণ প্রত্যয়ন তালিকা' if is_bn else '1. Consent Audit & Report Version Provenance Ledger'}</h2>
                <table class="v3-table v3-table-compact">
                    <tbody>
                        <tr>
                            <td style="width:28%;"><strong>{'মূল্যায়ন রেফারেন্স ও কেন্দ্র' if is_bn else 'Assessment Ref & Centre'}</strong></td>
                            <td style="width:72%;"><strong>{ctx['student_ref']}</strong> &bull; {ctx['centre_name']} ({centre_code})</td>
                        </tr>
                        <tr>
                            <td><strong>{'বায়োমেট্রিক সম্মতি স্থিতি' if is_bn else 'Biometric Consent Status'}</strong></td>
                            <td>{ctx['consent_badge']} &bull; {'তারিখ:' if is_bn else 'Recorded:'} {ctx['consent_timestamp_str']} &bull; {'নথিভুক্তকারী:' if is_bn else 'Recorded By:'} {consent_by_name}</td>
                        </tr>
                        <tr>
                            <td><strong>{'স্কিমা, টেমপ্লেট ও স্কোরিং' if is_bn else 'Schema, Template & Scoring'}</strong></td>
                            <td>{ctx['schema_template_label']}</td>
                        </tr>
                        <tr>
                            <td><strong>{'সংশোধন ও প্রকাশের তারিখ' if is_bn else 'Revision & Generation Date'}</strong></td>
                            <td>{ctx['revision_label']} &bull; {'ভাষা:' if is_bn else 'Language:'} {'বাংলা (BN)' if is_bn else 'English (EN)'}</td>
                        </tr>
                        <tr>
                            <td><strong>{'ডেটা মোড ও প্রস্তুতি স্থিতি' if is_bn else 'Data Mode & Readiness'}</strong></td>
                            <td>{ctx['data_mode_label']} &bull; {ctx['report_mode_label']}</td>
                        </tr>
                    </tbody>
                </table>

                <h2 class="sub-h2">{'২. প্রতিবেদন সত্যতা যাচাই তথ্য (Authenticity Notice)' if is_bn else '2. Report Authenticity & Verification Information'}</h2>
                <div class="scope-card">
                    <div>
                        {'• <strong>সত্যতা যাচাই পদ্ধতি:</strong> এই পিডিএফটি কেবল অনুমোদিত টিচারমিত্র পোর্টাল থেকে নিবন্ধিত মূল্যায়ন রেফারেন্স (<strong>' + ctx['student_ref'] + '</strong>) এবং সংশোধন নম্বর (<strong>' + fmt_num(ctx['report_version']) + '</strong>)-এর মাধ্যমে তৈরি হয়েছে। প্রতিবেদনটির সত্যতা নিশ্চিত করতে সংশ্লিষ্ট মূল্যায়ন কেন্দ্র অথবা টিচারমিত্র সহায়তা ডেস্কে রেফারেন্স নম্বরসহ যোগাযোগ করুন।<br/>'
                         '• <strong>ডিজিটাল স্বাক্ষর বিজ্ঞপ্তি:</strong> এই নথিতে কোনো স্বয়ংক্রিয় কিউআর (QR) যাচাইকরণ সেবা বা প্রত্যয়িত ইলেকট্রনিক স্বাক্ষর সংযুক্ত নয়; আনুষ্ঠানিক কাউন্সেলিং শেষে নিচের নির্ধারিত স্থানে কাউন্সেলর ও অভিভাবক স্বহস্তে স্বাক্ষর করবেন।'
                         if is_bn else
                         f'• <strong>How to Verify Authenticity:</strong> This report was generated through the access-controlled TeacherMitra platform under Assessment Reference <strong>{ctx["student_ref"]}</strong> (Revision <strong>{ctx["report_version"]}</strong>). Families or institutions may confirm record authenticity directly with the issuing assessment centre ({ctx["centre_name"]}) using this reference ID.<br/>'
                         '• <strong>Signature Disclosure:</strong> This document does not include an external QR verification endpoint or cryptographic e-signature certificate; physical review acknowledgment is recorded in the sign-off boxes below.'}
                    </div>
                </div>

                <h2 class="sub-h2">{'৩. কাউন্সেলর ও অভিভাবকের আনুষ্ঠানিক স্বাক্ষর' if is_bn else '3. Counsellor & Guardian Review Sign-Off'}</h2>
                <div class="exec-grid-2x2" style="gap:3mm; margin-bottom:2.4mm;">
                    <div class="exec-card" style="padding:3mm 3.5mm;">
                        <div class="exec-card-hdr">{'প্রত্যয়িত কাউন্সেলর / মূল্যায়নকারী' if is_bn else 'Certified Counsellor / Assessor'}</div>
                        <div style="font-size:8.6pt; color:#334155; margin-bottom:9mm;">
                            <strong>{'নাম:' if is_bn else 'Name:'}</strong> {ctx['assessor_name']}<br/>
                            <strong>{'কেন্দ্র:' if is_bn else 'Centre:'}</strong> {ctx['centre_name']}
                        </div>
                        <div style="border-top:1px solid #64748b; padding-top:1mm; font-size:8.1pt; color:#475569; display:flex; justify-content:space-between;">
                            <span>{'স্বাক্ষর (Signature)' if is_bn else 'Physical Signature'}</span>
                            <span>{'তারিখ: ____ / ____ / ______' if is_bn else 'Date: ____ / ____ / ______'}</span>
                        </div>
                    </div>
                    <div class="exec-card" style="padding:3mm 3.5mm;">
                        <div class="exec-card-hdr">{'অভিভাবক / শিক্ষার্থী প্রাপ্তি স্বীকার' if is_bn else 'Parent / Guardian Acknowledgment'}</div>
                        <div style="font-size:8.6pt; color:#334155; margin-bottom:9mm;">
                            <strong>{'অভিভাবকের নাম:' if is_bn else 'Guardian Name:'}</strong> {ctx['guardian_name']}<br/>
                            <strong>{'সম্পর্ক:' if is_bn else 'Relationship:'}</strong> {ctx['guardian_rel']}
                        </div>
                        <div style="border-top:1px solid #64748b; padding-top:1mm; font-size:8.1pt; color:#475569; display:flex; justify-content:space-between;">
                            <span>{'স্বাক্ষর (Signature)' if is_bn else 'Physical Signature'}</span>
                            <span>{'তারিখ: ____ / ____ / ______' if is_bn else 'Date: ____ / ____ / ______'}</span>
                        </div>
                    </div>
                </div>

                <div class="provenance-strip" style="margin-bottom:0; font-size:8.3pt;">
                    <strong>{html_lib.escape(brand['name'])}</strong> &bull; {html_lib.escape(brand['address'])}<br/>
                    <strong>{'ওয়েবসাইট:' if is_bn else 'Website:'}</strong> {html_lib.escape(brand['website'])}
                    &bull; <strong>{'ইমেইল:' if is_bn else 'Email:'}</strong> {html_lib.escape(brand['email'])}
                    &bull; <strong>{'ফোন:' if is_bn else 'Phone:'}</strong> {html_lib.escape(brand['phone'])}
                </div>
            </div>
            {make_footer(page_num, total_pages)}
        </div>
        """

    descriptors.append({
        "section_id": "SEC-24",
        "canonical_page": "32",
        "part_number": 6,
        "section_number": "২৪" if is_bn else "24",
        "toc_title": "সম্মতি অডিট, সংস্করণ প্রত্যয়ন, সত্যতা যাচাই ও স্বাক্ষর" if is_bn else "Consent Audit, Version Provenance, Authenticity & Sign-Off",
        "bookmark_title": "অধ্যায় ২৪: সম্মতি, প্রত্যয়ন ও স্বাক্ষর" if is_bn else "Section 24: Consent, Provenance & Sign-Off",
        "is_continuation": False,
        "render_fn": render_page_32_signoff,
    })

    return descriptors
