"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report Engine
================================================================================
Generates the complete 34-page A4 framed bilingual (English / Bengali)
illustrated report matching the classic DMIT & Multiple Intelligence layout:
  - Enforces strict biometric consent (`GRANTED` required)
  - Zero `counsellor_notes` leakage and zero public URLs for private media
  - Exact 34 A4 portrait pages with 1-to-1 PyMuPDF bookmarks & embedded fonts
"""

from html import escape
from typing import Any, Dict, List, Optional, Tuple, Union

import pymupdf

from apps.assessments.services.html_report_generator import (
    render_html_to_pdf_with_chromium,
)
from apps.assessments.services.questionnaire_scoring import SCORING_RULES_VERSION
from apps.assessments.services.dmit_34_report.pages_part1 import build_pages_1_to_16
from apps.assessments.services.dmit_34_report.pages_part2 import build_pages_17_to_34
from apps.assessments.services.dmit_34_report.scoring import (
    DMIT_34_EDITION_CODE,
    DMIT_34_SCHEMA_VERSION,
    DMIT_34_TEMPLATE_VERSION,
    build_dmit_34_context,
)
from apps.assessments.services.dmit_34_report.styles import build_dmit_34_stylesheet


def generate_dmit_34_html_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
    return_summary: bool = False,
) -> Union[str, Tuple[str, Dict[str, Any]]]:
    """Generates the self-contained 34-page HTML document and structured summary metadata."""
    ctx = build_dmit_34_context(
        assessment=assessment,
        report_version=report_version,
        extra_data=extra_data,
        language=language,
    )
    pages = build_pages_1_to_16(ctx) + build_pages_17_to_34(ctx)
    rendered_html = "\n".join(p_html for p_html, _ in pages)
    toc_entries = [
        {"page_number": idx, "bookmark_title": bmk}
        for idx, (_, bmk) in enumerate(pages, start=1)
    ]

    stylesheet = build_dmit_34_stylesheet(is_bn=ctx["is_bn"])
    html_doc = f"""<!DOCTYPE html>
<html lang="{ctx['lang']}">
<head>
<meta charset="utf-8"/>
<title>{escape(ctx['brand_name'])} 34-Page Report — {escape(ctx['student_ref'])}</title>
<style>
{stylesheet}
</style>
</head>
<body>
{rendered_html}
</body>
</html>
"""

    summary_data: Dict[str, Any] = {
        "report_schema_version": DMIT_34_SCHEMA_VERSION,
        "work_package": "dmit_34",
        "work_package_edition": DMIT_34_EDITION_CODE,
        "template_version": DMIT_34_TEMPLATE_VERSION,
        "scoring_version": SCORING_RULES_VERSION,
        "assessment_revision": report_version,
        "pdf_generated_date": ctx["pdf_gen_date"],
        "language": ctx["lang"],
        "expected_page_count": len(pages),
        "page_count": len(pages),
        "report_mode": ctx["report_mode"],
        "data_source_mode": ctx["data_source_mode"],
        "questionnaire_status": ctx["q_status"],
        "fingerprint_review_status": ctx["fp_summary"],
        "toc_entries": toc_entries,
        "left_brain_pct": ctx["left_brain_pct"],
        "right_brain_pct": ctx["right_brain_pct"],
        "primary_personality": ctx["primary_personality_label"],
    }

    if return_summary:
        return html_doc, summary_data
    return html_doc


def generate_dmit_34_pdf_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
    return_summary: bool = True,
) -> Union[bytes, Tuple[bytes, Dict[str, Any]]]:
    """Renders the 34-page report to PDF via Headless Chromium and writes PyMuPDF bookmarks."""
    lang = "bn" if str(language).strip().lower() == "bn" else "en"
    is_bn = (lang == "bn")
    html_content, summary_data = generate_dmit_34_html_report(
        assessment=assessment,
        report_version=report_version,
        extra_data=extra_data,
        language=lang,
        return_summary=True,
    )

    raw_pdf = render_html_to_pdf_with_chromium(html_content)
    doc = pymupdf.open(stream=raw_pdf, filetype="pdf")
    summary_data["page_count"] = doc.page_count

    toc_list: List[Tuple[int, str, int]] = [
        (1, entry["bookmark_title"], min(entry["page_number"], doc.page_count))
        for entry in summary_data["toc_entries"]
    ]
    doc.set_toc(toc_list)

    title_str = (
        f"টিচারমিত্র ৩৪-পৃষ্ঠা মূল্যায়ন প্রতিবেদন - {assessment.student_name} ({assessment.reference})"
        if is_bn
        else f"TeacherMitra 34-Page Comprehensive Report - {assessment.student_name} ({assessment.reference})"
    )
    doc.set_metadata({
        "title": title_str,
        "author": "TeacherMitra",
        "subject": f"TeacherMitra Edition {DMIT_34_EDITION_CODE} | Rev {report_version}",
        "keywords": f"schema=dmit_34;edition={DMIT_34_EDITION_CODE};revision={report_version}",
        "creator": "TeacherMitra Chromium + PyMuPDF Engine",
    })

    final_bytes = doc.tobytes()
    doc.close()

    if return_summary:
        return final_bytes, summary_data
    return final_bytes


__all__ = [
    "DMIT_34_EDITION_CODE",
    "DMIT_34_SCHEMA_VERSION",
    "DMIT_34_TEMPLATE_VERSION",
    "generate_dmit_34_html_report",
    "generate_dmit_34_pdf_report",
]
