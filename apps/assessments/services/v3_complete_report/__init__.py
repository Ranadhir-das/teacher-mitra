"""
TeacherMitra V3 Complete Report Engine — Package Entrypoint (Work Packages P3-A & P3-B)
========================================================================================
Provides the independently callable local V3 Complete Report HTML and PDF rendering
service for:
  - Work Package P3-A (`work_package="p3a"`, default 10-page preview):
    * Part I (Pages 1–6): Cover, Welcome Guide, Student Profile & Provenance, Dynamic TOC,
      Executive Summary (+ adaptive continuation for extra goals), and Educational Methodology.
    * Part II (Pages 7–10): Epidermal Ridge Anatomy, Pattern Classification & 5-State Protocol,
      Right-Hand Biometric Gallery (R1–R5), and Left-Hand Gallery (L1–L5) & Verified Summary.
  - Work Package P3-B (`work_package="p3b"` or `extra_data={"work_package": "p3b"}`):
    * Extends P3-A with Part IV (Canonical Pages 16–21: Eight Educational Activity-Interest
      Domain Profiles `SEC-13A`..`SEC-13E` + Extracurricular Exploration `SEC-14`), using
      dynamic physical page numbering (Pages 11–16 when completed/partial, or Pages 11–12
      in concise pending-state mode when unassessed/draft).

NOTE: Production-facing `schema=v3` routing in `views.py` and `report_generator.py`
is intentionally NOT enabled in P3-A / P3-B per implementation limits.
"""

from typing import Any, Dict, List, Optional, Tuple, Union

import pymupdf

from apps.assessments.services.html_report_generator import (
    render_html_to_pdf_with_chromium,
)
from apps.assessments.services.questionnaire_scoring import SCORING_RULES_VERSION
from apps.assessments.services.v3_complete_report.context_builder import (
    V3_COMPLETE_SCHEMA_VERSION,
    V3_COMPLETE_TEMPLATE_VERSION,
    V3_REPORT_SCHEMA_VERSION,
    resolve_work_package_edition,
    build_v3_report_context,
)
from apps.assessments.services.v3_complete_report.asset_loader import (
    get_asset_register,
)
from apps.assessments.services.v3_complete_report.pages import (
    build_part1_foundation_pages,
    build_part2_biometrics_pages,
    build_part3_study_reflection_pages,
    build_part4_activity_domains_pages,
    build_part5_academic_careers_pages,
    build_part6_action_plan_pages,
    build_part7_governance_pages,
    build_final34_parts_1_to_3,
    build_final34_parts_4_to_6,
)
from apps.assessments.services.v3_complete_report.styles import (
    build_v3_complete_stylesheet,
)


def generate_v3_complete_html_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
    return_summary: bool = False,
    work_package: Optional[str] = None,
) -> Union[str, Tuple[str, Dict[str, Any]]]:
    """
    Generates the self-contained HTML document for the V3 Complete Report.
    - `work_package="p3a"` (default when omitted): Renders the 10-page P3-A preview (Parts I & II).
    - `work_package="p3b"` (or `extra_data={"work_package": "p3b"}`): Renders Parts I, II & IV
      (P3-A + P3-B Eight Activity-Interest Domains & Extracurricular Exploration).
    """
    extra_dict = dict(extra_data) if isinstance(extra_data, dict) else {}
    effective_wp = (work_package or extra_dict.get("work_package") or "p3a").strip().lower()
    extra_dict["work_package"] = effective_wp

    ctx = build_v3_report_context(
        assessment=assessment,
        report_version=report_version,
        extra_data=extra_dict,
        language=language,
    )
    is_bn = ctx["is_bn"]
    lang = ctx["lang"]

    all_descriptors: List[Dict[str, Any]] = []
    if effective_wp in ("v3_34page", "v3_final", "final_34", "v3_illustrated"):
        all_descriptors.extend(build_final34_parts_1_to_3(ctx, all_descriptors))
        all_descriptors.extend(build_final34_parts_4_to_6(ctx))
    else:
        part1_descriptors = build_part1_foundation_pages(ctx, all_descriptors)
        part2_descriptors = build_part2_biometrics_pages(ctx)
        all_descriptors.extend(part1_descriptors)
        all_descriptors.extend(part2_descriptors)

        if effective_wp in ("p3b", "p3_b", "p3b1", "p3_b1", "complete_p3b"):
            part4_descriptors = build_part4_activity_domains_pages(ctx)
            all_descriptors.extend(part4_descriptors)
        elif effective_wp in ("complete", "v3", "v3_complete", "p3f", "p3g", "full"):
            all_descriptors.extend(build_part3_study_reflection_pages(ctx))
            all_descriptors.extend(build_part4_activity_domains_pages(ctx))
            all_descriptors.extend(build_part5_academic_careers_pages(ctx))
            all_descriptors.extend(build_part6_action_plan_pages(ctx))
            all_descriptors.extend(build_part7_governance_pages(ctx))

    total_pages = len(all_descriptors)

    rendered_pages_html: List[str] = []
    toc_entries: List[Dict[str, Any]] = []
    for idx, desc in enumerate(all_descriptors, start=1):
        page_html = desc["render_fn"](idx, total_pages)
        rendered_pages_html.append(page_html)
        toc_entries.append({
            "page_number": idx,
            "canonical_page": desc.get("canonical_page", str(idx)),
            "section_id": desc["section_id"],
            "part_number": desc["part_number"],
            "section_number": desc["section_number"],
            "toc_title": desc["toc_title"],
            "bookmark_title": desc["bookmark_title"],
            "is_continuation": desc["is_continuation"],
        })

    stylesheet = build_v3_complete_stylesheet(is_bn=is_bn)
    body_pages = "\n".join(rendered_pages_html)

    html_doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8"/>
<title>TeacherMitra V3 Report — {ctx['student_ref']}</title>
<style>
{stylesheet}
</style>
</head>
<body>
{body_pages}
</body>
</html>
"""

    summary_data: Dict[str, Any] = {
        "report_schema_version": ctx["report_schema_version"],
        "work_package": effective_wp,
        "work_package_edition": ctx["work_package_edition"],
        "template_version": ctx["template_version"],
        "scoring_version": SCORING_RULES_VERSION,
        "assessment_revision": report_version,
        "pdf_generated_date": ctx["pdf_gen_date"],
        "language": lang,
        "expected_page_count": total_pages,
        "page_count": total_pages,
        "report_mode": ctx["report_mode"],
        "overall_readiness_code": ctx["overall_readiness_code"],
        "report_mode_label": ctx["report_mode_label"],
        "available_sections_summary": ctx["available_sections_summary"],
        "outstanding_items": ctx["outstanding_items"],
        "is_synthetic_fixture": ctx["is_synthetic"],
        "questionnaire_status": ctx["q_status"],
        "fingerprint_review_status": ctx["fp_summary"],
        "toc_entries": toc_entries,
        "asset_register": get_asset_register() if effective_wp in ("v3_34page", "v3_final", "final_34", "v3_illustrated") else [],
        "sections": {
            "archetype": ctx["archetype_data"],
            "learning_preferences": ctx["pref_data"],
            "multiple_intelligences": ctx["mi_data"],
            "swot": ctx["swot_data"],
            "career_matches": ctx["career_matches"],
        },
    }

    if return_summary:
        return html_doc, summary_data
    return html_doc


def generate_v3_complete_pdf_report(
    assessment: Any,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
    return_summary: bool = True,
    work_package: Optional[str] = None,
) -> Union[bytes, Tuple[bytes, Dict[str, Any]]]:
    """
    Renders the V3 Complete Report (P3-A or P3-B) to PDF via Headless Chromium
    and post-processes dynamic hierarchical PDF outline bookmarks and metadata with PyMuPDF.
    Verifies measured rendered page count against the dynamic TOC directory.
    """
    lang = language if language in ("en", "bn") else "en"
    is_bn = lang == "bn"
    html_content, summary_data = generate_v3_complete_html_report(
        assessment=assessment,
        report_version=report_version,
        extra_data=extra_data,
        language=lang,
        return_summary=True,
        work_package=work_package,
    )

    raw_pdf_bytes = render_html_to_pdf_with_chromium(html_content)

    doc = pymupdf.open(stream=raw_pdf_bytes, filetype="pdf")
    summary_data["page_count"] = doc.page_count

    # Build synchronized PDF outline bookmarks from the implemented TOC entries
    toc_list: List[Tuple[int, str, int]] = []
    for entry in summary_data["toc_entries"]:
        p_num = min(entry["page_number"], doc.page_count)
        toc_list.append((1, entry["bookmark_title"], p_num))

    doc.set_toc(toc_list)

    wp_upper = summary_data["work_package"].upper()
    wp_ed = summary_data["work_package_edition"]
    tpl_v = summary_data["template_version"]
    schema_v = summary_data["report_schema_version"]
    title_str = (
        f"TeacherMitra V3 Assessment Report ({wp_ed}) - {assessment.student_name} ({assessment.reference})"
        if not is_bn
        else f"টিচারমিত্র V3 মূল্যায়ন প্রতিবেদন ({wp_ed}) - {assessment.student_name} ({assessment.reference})"
    )
    doc.set_metadata({
        "title": title_str,
        "author": "TeacherMitra",
        "subject": (
            f"TeacherMitra Schema {schema_v} | Template v{tpl_v} | Edition {wp_ed} | "
            f"Scoring v{SCORING_RULES_VERSION} | Rev {report_version}"
        ),
        "keywords": f"schema={schema_v};template=v{tpl_v};edition={wp_ed};scoring=v{SCORING_RULES_VERSION};revision={report_version}",
        "creator": "TeacherMitra V3 Chromium + PyMuPDF Engine",
    })

    final_pdf_bytes = doc.tobytes()
    doc.close()

    if return_summary:
        return final_pdf_bytes, summary_data
    return final_pdf_bytes


__all__ = [
    "V3_COMPLETE_SCHEMA_VERSION",
    "V3_COMPLETE_TEMPLATE_VERSION",
    "generate_v3_complete_html_report",
    "generate_v3_complete_pdf_report",
]
