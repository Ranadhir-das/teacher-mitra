"""
TeacherMitra V3 Complete Report — Print-Safe A4 CSS Design System (P3-A)
========================================================================
Inherits and extends the verified V3.2 print-safe CSS foundation:
- Exact A4 portrait geometry (`210mm x 297mm`) with safe binding and bottom margins
  (`padding: 13.5mm 15mm 14.5mm 15mm`).
- Zero `overflow: hidden` or fixed `max-height` clipping on `.v3-page` containers.
- Embedded base64 local fonts (`Noto Sans`, `Noto Sans Bengali`, `Segoe UI`) with
  zero external network fetches.
- Readable typography: `10.2pt` body copy, `9.2pt–9.5pt` tables/cards, `11.4pt`
  subheadings, `16.8pt` page headings, `8.5pt` headers/footers.
"""

from apps.assessments.services.html_report_generator import get_base64_font


def build_v3_complete_stylesheet(is_bn: bool = False) -> str:
    """
    Returns the complete inline `<style>` content with embedded base64 font faces
    and bilingual typographic line-height calibration.
    """
    bengali_regular_b64 = get_base64_font("NotoSansBengali-Regular.ttf")
    bengali_bold_b64 = get_base64_font("NotoSansBengali-Bold.ttf")
    noto_regular_b64 = get_base64_font("NotoSans-Regular.ttf")
    noto_bold_b64 = get_base64_font("NotoSans-Bold.ttf")

    font_faces_css = ""
    if bengali_regular_b64:
        font_faces_css += f"""
        @font-face {{
            font-family: 'Noto Sans Bengali';
            src: url('{bengali_regular_b64}') format('truetype');
            font-weight: normal;
            font-style: normal;
        }}
        """
    if bengali_bold_b64:
        font_faces_css += f"""
        @font-face {{
            font-family: 'Noto Sans Bengali';
            src: url('{bengali_bold_b64}') format('truetype');
            font-weight: bold;
            font-style: normal;
        }}
        """
    if noto_regular_b64:
        font_faces_css += f"""
        @font-face {{
            font-family: 'Noto Sans';
            src: url('{noto_regular_b64}') format('truetype');
            font-weight: normal;
            font-style: normal;
        }}
        """
    if noto_bold_b64:
        font_faces_css += f"""
        @font-face {{
            font-family: 'Noto Sans';
            src: url('{noto_bold_b64}') format('truetype');
            font-weight: bold;
            font-style: normal;
        }}
        """

    base_font_stack = (
        "'Noto Sans Bengali', 'Segoe UI', 'Noto Sans', sans-serif"
        if is_bn
        else "'Segoe UI', 'Noto Sans', 'Noto Sans Bengali', sans-serif"
    )
    body_lh = "1.56" if is_bn else "1.46"

    return f"""
{font_faces_css}
@page {{
    size: A4 portrait;
    margin: 0;
}}
* {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
}}
html, body {{
    margin: 0;
    padding: 0;
    width: 210mm;
    font-family: {base_font_stack};
    font-size: 10.2pt;
    line-height: {body_lh};
    color: #0f172a;
    background: #ffffff;
}}

/* Print-Safe Adaptive A4 Page Container: NO overflow:hidden clipping */
.v3-page {{
    width: 210mm;
    min-height: 297mm;
    padding: 13.5mm 15mm 14.5mm 15mm;
    position: relative;
    page-break-after: always;
    break-after: page;
    background: #ffffff;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}}
.v3-page:last-child {{
    page-break-after: auto;
    break-after: auto;
}}
.v3-main {{
    flex: 1;
    display: flex;
    flex-direction: column;
}}

/* Running Header & Footer */
.v3-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1.5px solid #cbd5e1;
    padding-bottom: 1.8mm;
    margin-bottom: 2.8mm;
    font-size: 8.5pt;
    color: #334155;
}}
.v3-header-brand {{
    font-weight: bold;
    color: #1e3a8a;
}}
.v3-header-sec {{
    color: #475569;
}}
.v3-header-ref {{
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #93c5fd;
    padding: 0.5mm 2.2mm;
    border-radius: 4px;
    font-weight: bold;
    font-size: 8.2pt;
}}

.v3-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 3mm;
    border-top: 1.2px solid #cbd5e1;
    padding-top: 1.6mm;
    margin-top: 1.8mm;
    font-size: 8.2pt;
    color: #475569;
    white-space: nowrap;
}}
.v3-footer-pill {{
    background: #f0fdfa;
    color: #0f766e;
    border: 1px solid #99f6e4;
    padding: 0.25mm 1.6mm;
    border-radius: 3px;
    font-weight: bold;
    font-size: 8.1pt;
}}

/* Section Typography */
.sec-tag {{
    display: inline-block;
    align-self: flex-start;
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    font-size: 8.4pt;
    font-weight: bold;
    padding: 0.6mm 2.6mm;
    border-radius: 4px;
    margin-bottom: 1.4mm;
    letter-spacing: 0.25px;
}}
.page-h1 {{
    font-size: 16.5pt;
    font-weight: bold;
    color: #0f172a;
    margin: 0 0 1.4mm 0;
    line-height: {"1.42" if is_bn else "1.28"};
}}
.page-lead {{
    font-size: 10pt;
    color: #334155;
    margin: 0 0 2.6mm 0;
}}
.sub-h2 {{
    font-size: 11.2pt;
    font-weight: bold;
    color: #1e3a8a;
    border-left: 3.5px solid #0d9488;
    padding-left: 2.4mm;
    margin: 2.2mm 0 1.6mm 0;
    line-height: 1.3;
}}

/* Cover Page Styles */
.cover-hero {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 58%, #0f766e 100%);
    color: #ffffff;
    border-radius: 10px;
    padding: 5.5mm 6.5mm;
    margin-bottom: 3.2mm;
}}
.cover-top-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 3.2mm;
}}
.cover-brand-box {{
    display: flex;
    align-items: center;
    gap: 3mm;
}}
.cover-edition-pill {{
    background: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.35);
    color: #f8fafc;
    font-size: 8pt;
    font-weight: bold;
    padding: 1mm 2.8mm;
    border-radius: 999px;
    white-space: nowrap;
    flex-shrink: 0;
}}
.cover-title {{
    font-size: 20pt;
    font-weight: bold;
    margin: 0 0 1.8mm 0;
    line-height: {"1.36" if is_bn else "1.28"};
    color: #ffffff;
}}
.cover-sub {{
    font-size: 10.2pt;
    color: #cbd5e1;
    margin: 0;
}}

.cov-showcase-card {{
    border: 1.5px solid #93c5fd;
    border-radius: 10px;
    background: #f8fafc;
    padding: 3.6mm 4.8mm;
    margin: 3mm 0;
}}
.cov-showcase-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 9.2pt;
    font-weight: bold;
    color: #1e3a8a;
    border-bottom: 1.5px solid #bfdbfe;
    padding-bottom: 1.4mm;
    margin-bottom: 2.6mm;
}}
.cov-showcase-body {{
    display: flex;
    align-items: center;
    gap: 4.5mm;
}}
.cov-avatar-frame, .cov-avatar-monogram {{
    width: 24mm;
    height: 24mm;
    border-radius: 50%;
    border: 2.5px solid #1d4ed8;
    background: #dbeafe;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    flex-shrink: 0;
}}
.cov-avatar-img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
}}
.cov-avatar-monogram span {{
    font-size: 15.5pt;
    font-weight: bold;
    color: #1e3a8a;
}}
.cov-meta-grid {{
    flex: 1;
    display: table;
    width: 100%;
    border-collapse: collapse;
}}
.cov-meta-row {{
    display: table-row;
}}
.cov-meta-lbl {{
    display: table-cell;
    width: 35%;
    padding: 1.15mm 2.2mm;
    font-weight: bold;
    color: #475569;
    font-size: 9.2pt;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
}}
.cov-meta-val {{
    display: table-cell;
    width: 65%;
    padding: 1.15mm 2.2mm;
    color: #0f172a;
    font-size: 9.5pt;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
    overflow-wrap: break-word;
    word-break: break-word;
}}

/* Tables & Callout Panels */
.v3-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 2.2mm;
    font-size: 9.2pt;
}}
.v3-table th {{
    background: #1e3a8a;
    color: #ffffff;
    text-align: left;
    padding: 1.5mm 2.5mm;
    font-weight: bold;
    border: 1px solid #1e3a8a;
}}
.v3-table td {{
    padding: 1.5mm 2.5mm;
    border: 1px solid #cbd5e1;
    vertical-align: top;
    overflow-wrap: break-word;
}}
.v3-table tr:nth-child(even) td {{
    background: #f8fafc;
}}
.v3-table-compact th,
.v3-table-compact td {{
    padding: 1.1mm 2.2mm;
    font-size: 8.9pt;
    line-height: 1.35;
}}

.scope-card {{
    border: 1.5px solid #0d9488;
    background: #f0fdfa;
    border-radius: 8px;
    padding: 2.8mm 3.8mm;
    font-size: 9.3pt;
    color: #134e4a;
    margin-bottom: 2mm;
}}
.scope-card-title {{
    font-weight: bold;
    color: #0f766e;
    font-size: 9.8pt;
    margin-bottom: 0.8mm;
}}

.welcome-letter-card {{
    border: 1.5px solid #93c5fd;
    background: linear-gradient(180deg, #eff6ff 0%, #ffffff 100%);
    border-radius: 8px;
    padding: 3.2mm 4.2mm;
    font-size: 9.6pt;
    color: #1e293b;
    margin-bottom: 2.2mm;
}}

.provenance-strip {{
    background: #eff6ff;
    border-left: 3.5px solid #1d4ed8;
    padding: 1.8mm 3.2mm;
    font-size: 8.9pt;
    color: #1e3a8a;
    margin-bottom: 2.2mm;
    border-radius: 0 5px 5px 0;
}}

.orig-lang-tag {{
    display: inline-block;
    font-size: 8pt;
    color: #64748b;
    font-weight: normal;
}}

/* Status Pills */
.pill {{
    display: inline-block;
    padding: 0.5mm 2mm;
    border-radius: 4px;
    font-size: 8.2pt;
    font-weight: bold;
}}
.pill-green {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
.pill-amber {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}
.pill-slate {{ background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; }}
.pill-red {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
.pill-muted {{ background: #f8fafc; color: #64748b; border: 1px solid #e2e8f0; }}
.pill-blue {{ background: #dbeafe; color: #1d4ed8; border: 1px solid #93c5fd; }}

/* Dynamic TOC Directory Styles (Page 4) */
.toc-part-banner {{
    background: #1e3a8a;
    color: #ffffff;
    font-size: 9pt;
    font-weight: bold;
    padding: 1.1mm 2.6mm;
    border-radius: 5px;
    margin: 1.4mm 0 0.9mm 0;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.toc-row {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.95mm 2.2mm;
    border-bottom: 1px dashed #cbd5e1;
    font-size: 9pt;
    line-height: 1.35;
}}
.toc-row:nth-child(even) {{
    background: #f8fafc;
}}
.toc-sec-num {{
    display: inline-block;
    width: 24mm;
    flex-shrink: 0;
    font-weight: bold;
    color: #0f766e;
}}
.toc-sec-title {{
    flex: 1;
    font-weight: bold;
    color: #0f172a;
}}
.toc-page-badge {{
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    font-weight: bold;
    font-size: 8.6pt;
    padding: 0.4mm 2.2mm;
    border-radius: 4px;
    margin-left: 3mm;
}}
.toc-compact .toc-part-banner {{
    font-size: 8.3pt;
    padding: 0.65mm 2mm;
    margin: 0.7mm 0 0.4mm 0;
}}
.toc-compact .toc-row {{
    padding: 0.42mm 1.8mm;
    font-size: 8.2pt;
    line-height: 1.18;
}}
.toc-compact .toc-page-badge {{
    font-size: 7.9pt;
    padding: 0.15mm 1.6mm;
}}
.toc-grid-2col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.2mm;
    align-items: start;
}}
.toc-grid-2col .toc-part-banner {{
    font-size: 7.6pt;
    padding: 0.55mm 1.6mm;
    margin: 0.9mm 0 0.35mm 0;
}}
.toc-grid-2col .toc-row {{
    padding: 0.34mm 1.2mm;
    font-size: 7.5pt;
    line-height: 1.15;
}}
.toc-grid-2col .toc-sec-num {{
    width: 14mm;
    font-size: 7.4pt;
}}
.toc-grid-2col .toc-page-badge {{
    font-size: 7.3pt;
    padding: 0.1mm 1.2mm;
    margin-left: 1.5mm;
    flex-shrink: 0;
}}

/* Executive Summary 2x2 Grid (Page 5) */
.exec-grid-2x2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.5mm;
    margin-bottom: 2.2mm;
}}
.exec-card {{
    border: 1.3px solid #cbd5e1;
    border-radius: 7px;
    background: #ffffff;
    padding: 2.4mm 3mm;
    font-size: 9pt;
}}
.exec-card-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 1.1mm;
    margin-bottom: 1.4mm;
    font-weight: bold;
    color: #1e3a8a;
    font-size: 9.4pt;
}}

/* Pages 9 & 10 Large Five-Digit Hand Gallery Cards */
.v3-finger-grid-large {{
    display: flex;
    gap: 2.4mm;
    margin-bottom: 2.6mm;
}}
.v3-finger-card-large {{
    flex: 1;
    border: 1.4px solid #cbd5e1;
    border-radius: 7px;
    background: #ffffff;
    display: flex;
    flex-direction: column;
}}
.v3-finger-hdr {{
    background: #1e3a8a;
    color: #ffffff;
    font-size: 8.6pt;
    font-weight: bold;
    text-align: center;
    padding: 1.6mm 1mm;
    border-radius: 5px 5px 0 0;
}}
.v3-finger-img-large {{
    height: 36mm;
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    border-bottom: 1px solid #e2e8f0;
    padding: 1.4mm;
}}
.v3-finger-img-large img {{
    max-width: 100%;
    max-height: 33mm;
    width: auto;
    height: auto;
    object-fit: contain;
}}
.missing-crop-placeholder {{
    text-align: center;
    color: #64748b;
    font-size: 8.2pt;
}}
.v3-finger-body-large {{
    padding: 2mm 1.5mm;
    text-align: center;
    font-size: 8.6pt;
}}
.v3-finger-pat {{
    font-weight: bold;
    color: #0f172a;
    font-size: 9.2pt;
    margin-bottom: 0.7mm;
}}
.v3-finger-meta {{
    color: #334155;
    font-size: 8.2pt;
    margin-bottom: 0.5mm;
}}
.f-badge {{
    display: inline-block;
    padding: 0.6mm 1.8mm;
    border-radius: 3px;
    font-size: 7.8pt;
    font-weight: bold;
}}
.f-badge-green {{ background: #dcfce7; color: #15803d; border: 1px solid #86efac; }}
.f-badge-amber {{ background: #fef3c7; color: #b45309; border: 1px solid #fde68a; }}
.f-badge-slate {{ background: #e2e8f0; color: #334155; border: 1px solid #cbd5e1; }}
.f-badge-red {{ background: #fee2e2; color: #b91c1c; border: 1px solid #fca5a5; }}
.f-badge-muted {{ background: #f1f5f9; color: #64748b; border: 1px solid #cbd5e1; }}

/* Work Package P3-B.1: Eight Educational Activity-Interest Domains (Canonical Pages 16–21) */
.p3b-radar-showcase {{
    margin-bottom: 2.2mm;
}}
.p3b-bars-grid-2col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.5mm 3.5mm;
    border: 1.3px solid #cbd5e1;
    background: #f8fafc;
    border-radius: 8px;
    padding: 2.2mm 3.2mm;
    margin-bottom: 2mm;
}}
.p3b-bar-row {{
    display: flex;
    align-items: center;
    gap: 2mm;
    margin-bottom: 0;
}}
.p3b-bar-lbl {{
    width: 48%;
    font-size: 8.7pt;
    font-weight: bold;
    color: #0f172a;
}}
.p3b-bar-track {{
    flex: 1;
    height: 3.1mm;
    background: #e2e8f0;
    border-radius: 999px;
    overflow: hidden;
}}
.p3b-bar-fill {{
    height: 100%;
    border-radius: 999px;
}}
.p3b-bar-val {{
    width: 24%;
    text-align: right;
    font-size: 8.5pt;
    font-weight: bold;
    color: #1e293b;
}}
.p3b-overview-table {{
    font-size: 8.5pt;
    margin-bottom: 1.8mm;
}}
.p3b-overview-table th,
.p3b-overview-table td {{
    padding: 1.05mm 2mm !important;
    font-size: 8.5pt !important;
    line-height: {"1.3" if is_bn else "1.22"} !important;
}}

/* Two-Domain Deep-Dive Editorial Profiles (Canonical Pages 17–20) */
.p3b-domain-module {{
    border: 1.5px solid #cbd5e1;
    border-radius: 8px;
    background: #ffffff;
    margin-bottom: 2.8mm;
    overflow: hidden;
}}
.p3b-domain-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 1.8mm 3.2mm;
    border-bottom: 1.2px solid #cbd5e1;
}}
.p3b-domain-hdr-left {{
    display: flex;
    align-items: center;
    gap: 2.8mm;
}}
.p3b-domain-title {{
    font-size: 10.8pt;
    font-weight: bold;
    color: #0f172a;
    margin: 0;
    line-height: {"1.34" if is_bn else "1.24"};
}}
.p3b-domain-sub {{
    font-size: 8.2pt;
    color: #475569;
}}
.p3b-domain-body {{
    padding: 2mm 3.2mm;
    font-size: 8.9pt;
    line-height: {"1.4" if is_bn else "1.32"};
}}
.p3b-domain-desc {{
    margin: 0 0 1.4mm 0;
    color: #1e293b;
    font-size: 9pt;
}}
.p3b-domain-interp {{
    padding: 1.2mm 2.4mm;
    border-radius: 5px;
    font-size: 8.6pt;
    margin-bottom: 1.5mm;
    border-left: 3.5px solid #0d9488;
    background: #f0fdfa;
    color: #134e4a;
}}
.p3b-domain-lines {{
    margin: 0 0 1.4mm 0;
}}
.p3b-domain-line-row {{
    padding: 0.7mm 0;
    border-bottom: 1px dashed #e2e8f0;
    font-size: 8.7pt;
    color: #1e293b;
}}
.p3b-domain-line-row:last-child {{
    border-bottom: none;
}}
.p3b-domain-line-lbl {{
    font-weight: bold;
    color: #1e3a8a;
}}
.p3b-subj-chip {{
    display: inline-block;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 999px;
    padding: 0.25mm 2mm;
    font-size: 8.2pt;
    font-weight: bold;
    color: #0f172a;
    margin: 0.25mm 0.8mm 0.25mm 0;
}}
.p3b-domain-tip-bar {{
    margin-top: 1.2mm;
    background: #eff6ff;
    border: 1.2px solid #93c5fd;
    border-left: 3.5px solid #1d4ed8;
    border-radius: 5px;
    padding: 1.2mm 2.4mm;
    font-size: 8.6pt;
    color: #1e3a8a;
}}

/* Extracurricular Exploration Structured Strips (Canonical Page 21) */
.p3b-recorded-box {{
    border: 1.5px solid #93c5fd;
    border-radius: 8px;
    background: #f8fafc;
    padding: 2mm 3mm;
    margin-bottom: 2.2mm;
}}
.p3b-recorded-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.6mm 2.6mm;
}}
.p3b-recorded-item {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-left: 3.2px solid #1d4ed8;
    border-radius: 5px;
    padding: 1.3mm 2.2mm;
    font-size: 8.7pt;
}}
.p3b-recorded-item-hdr {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5mm;
    font-weight: bold;
    font-size: 8.4pt;
    color: #1e3a8a;
}}
.p3b-routine-list {{
    display: flex;
    flex-direction: column;
    gap: 1.4mm;
    margin-bottom: 2mm;
}}
.p3b-routine-strip {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 2.5mm;
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #64748b;
    border-radius: 6px;
    padding: 1.3mm 2.4mm;
    font-size: 8.6pt;
}}

/* ==========================================================================
   TeacherMitra Final 34-Page Illustrated Edition (.v34-*) Styling
   Child-friendly Sky Blue & White visual hierarchy, print-safe A4 geometry.
   ========================================================================== */
.v34-page {{
    padding: 12.5mm 14.5mm 13mm 14.5mm;
}}
.v34-cover-hero {{
    background: linear-gradient(135deg, #0c4a6e 0%, #0284c7 62%, #0ea5e9 100%) !important;
    padding: 4.4mm 5.8mm !important;
    margin-bottom: 2.4mm !important;
    border-radius: 10px;
}}
.v34-illus-wrap {{
    width: 100%;
    text-align: center;
    margin: 1.4mm 0 1.8mm 0;
}}
.v34-illus-img {{
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
}}
.v34-illus-svg {{
    width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
}}
.v34-page .f-badge {{
    font-size: 8.2pt;
    padding: 0.45mm 2.1mm;
}}
.v34-page .pill {{
    font-size: 8.1pt;
}}
.v34-page .v3-table-compact th,
.v34-page .v3-table-compact td {{
    font-size: 9.0pt;
    padding: 1.55mm 2.4mm;
    line-height: {"1.42" if is_bn else "1.34"};
}}
.v34-page .page-lead {{
    font-size: 10.1pt;
    line-height: {"1.46" if is_bn else "1.38"};
    margin-bottom: 2.8mm;
}}
.v34-page .sub-h2 {{
    font-size: 11.4pt;
    margin: 2.8mm 0 1.8mm 0;
}}
.v34-finger-grid-3x2 {{
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 2.8mm;
    align-items: stretch;
}}
.v34-finger-card {{
    min-width: 0;
    border: 1.4px solid #cbd5e1;
    border-radius: 9px;
    overflow: hidden;
    background: #ffffff;
    display: flex;
    flex-direction: column;
}}
.v34-finger-hdr {{
    background: #0c4a6e;
    color: #ffffff;
    font-size: 9.0pt;
    font-weight: bold;
    padding: 1.4mm 2mm;
    text-align: center;
}}
.v34-finger-img {{
    height: 36mm;
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.3mm;
    border-bottom: 1px solid #e2e8f0;
}}
.v34-finger-img img {{
    max-width: 100%;
    max-height: 33mm;
    object-fit: contain;
}}
.v34-finger-body {{
    padding: 1.8mm 2.1mm;
    font-size: 8.6pt;
    text-align: center;
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
}}
.v34-finger-pat {{
    font-weight: bold;
    color: #0f172a;
    font-size: 9.3pt;
    margin-bottom: 0.6mm;
}}
.v34-finger-meta {{
    font-size: 8.3pt;
    color: #334155;
    line-height: 1.32;
}}
.v34-finger-illus-tag {{
    display: inline-block;
    margin-top: 0.8mm;
    padding: 0.4mm 1.5mm;
    border-radius: 4px;
    background: #fef3c7;
    border: 1px solid #d97706;
    color: #92400e;
    font-size: 8.0pt;
    font-weight: bold;
}}
.v34-finger-info-card {{
    border: 1.4px dashed #38bdf8;
    border-radius: 9px;
    background: #f0f9ff;
    padding: 2.6mm 3mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 1.4mm;
    font-size: 8.6pt;
    color: #1e293b;
}}
.v34-worksheet {{
    background: #f8fafc;
    border: 1.5px dashed #38bdf8;
    border-radius: 9px;
    padding: 2.6mm 3.4mm;
    margin-top: 2.6mm;
}}
.v34-worksheet-hdr {{
    font-size: 9.4pt;
    font-weight: bold;
    color: #0369a1;
    margin-bottom: 1.2mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}
.v34-write-line {{
    border-bottom: 1px dotted #94a3b8;
    min-height: 5.8mm;
    margin-top: 1.2mm;
    font-size: 8.8pt;
    color: #334155;
    padding-bottom: 0.5mm;
}}
.v34-generic-panel {{
    background: #f8fafc;
    border: 1.4px solid #94a3b8;
    border-left: 4px solid #64748b;
    border-radius: 8px;
    padding: 2.4mm 3.2mm;
    margin-top: 2.2mm;
}}
.v34-score-2col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.4mm 3.5mm;
}}
.v34-radar-full {{
    width: 100%;
    max-width: 164mm;
    margin: 1.2mm auto 2.2mm auto;
    text-align: center;
}}
.v34-inline-icon {{
    margin-right: 1.2mm;
}}
.v34-split-banner {{
    display: flex;
    align-items: stretch;
    gap: 3.2mm;
}}
.v34-toc-2col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 4mm;
}}
.v34-toc-col {{
    display: flex;
    flex-direction: column;
    gap: 0.9mm;
}}
.v34-toc-part-hdr {{
    background: linear-gradient(90deg, #0284c7 0%, #0ea5e9 100%);
    color: #ffffff;
    font-size: 8.1pt;
    font-weight: bold;
    padding: 0.9mm 2.2mm;
    border-radius: 4px;
    margin-top: 1.2mm;
    margin-bottom: 0.4mm;
}}
.v34-toc-row {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 2mm;
    padding: 0.65mm 1.2mm;
    border-bottom: 1px dotted #cbd5e1;
    font-size: 8.2pt;
    line-height: 1.28;
}}
.v34-toc-title {{
    color: #1e293b;
    flex: 1;
}}
.v34-toc-pg {{
    font-weight: bold;
    color: #0284c7;
    min-width: 6mm;
    text-align: right;
}}
.v34-kpi-card {{
    border-radius: 9px;
    padding: 2.8mm 3.4mm;
    border: 1.4px solid #cbd5e1;
    background: #ffffff;
}}
.v34-kpi-sky {{ border-top: 3.5px solid #0ea5e9; background: #f0f9ff; }}
.v34-kpi-teal {{ border-top: 3.5px solid #14b8a6; background: #f0fdfa; }}
.v34-kpi-amber {{ border-top: 3.5px solid #f59e0b; background: #fffbeb; }}
.v34-kpi-violet {{ border-top: 3.5px solid #8b5cf6; background: #f5f3ff; }}
.v34-kpi-hdr {{
    font-size: 8.5pt;
    font-weight: bold;
    color: #1e3a8a;
    margin-bottom: 1mm;
}}
.v34-kpi-big {{
    font-size: 16pt;
    font-weight: bold;
    color: #0f172a;
    line-height: 1.15;
    margin-bottom: 1mm;
}}
.v34-callout-box {{
    background: #f8fafc;
    border: 1.3px solid #bae6fd;
    border-left: 4px solid #0ea5e9;
    border-radius: 7px;
    padding: 2.4mm 3.2mm;
    color: #1e293b;
}}
.v34-mini-card {{
    background: #ffffff;
    border: 1.2px solid #cbd5e1;
    border-top: 3px solid #0ea5e9;
    border-radius: 7px;
    padding: 2.2mm 2.8mm;
}}
.v34-bird-card {{
    border: 1.2px solid #cbd5e1;
    border-radius: 8px;
    padding: 2.2mm 2.8mm;
}}
.v34-step-row {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2.6mm;
}}
.v34-step-card {{
    background: #f0f9ff;
    border: 1.2px solid #bae6fd;
    border-radius: 9px;
    padding: 2.6mm 2.8mm;
    font-size: 8.6pt;
}}
.v34-step-card p {{
    margin: 1mm 0 0 0;
    color: #334155;
}}
.v34-step-num {{
    width: 6.5mm;
    height: 6.5mm;
    border-radius: 50%;
    background: #0284c7;
    color: #ffffff;
    font-weight: bold;
    font-size: 9.5pt;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 1.2mm;
}}
.v34-stream-card {{
    border: 1.2px solid #cbd5e1;
    border-radius: 9px;
    padding: 2.8mm 3.2mm;
}}
.v34-project-strip {{
    border: 1.2px solid #cbd5e1;
    border-radius: 8px;
    padding: 2.1mm 3mm;
}}
.v34-swot-box {{
    border: 1.2px solid #cbd5e1;
    border-radius: 8px;
    padding: 2.4mm 3mm;
    min-height: 46mm;
}}
.v34-swot-hdr {{
    font-size: 9.2pt;
    font-weight: bold;
    margin-bottom: 1.2mm;
}}
.v3-finger-grid-5 {{
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 2mm;
    align-items: stretch;
}}
.v3-finger-grid-5 .v3-finger-card-large {{
    min-width: 0;
    border: 1.2px solid #cbd5e1;
    border-radius: 7px;
    overflow: hidden;
    background: #ffffff;
    display: flex;
    flex-direction: column;
}}
.v3-finger-grid-5 .v3-finger-hdr {{
    background: #0c4a6e;
    color: #ffffff;
    font-size: 7.4pt;
    font-weight: bold;
    padding: 1.1mm 1.4mm;
    text-align: center;
}}
.v3-finger-grid-5 .v3-finger-img-large {{
    height: 30mm;
    background: #f8fafc;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.2mm;
    border-bottom: 1px solid #e2e8f0;
}}
.v3-finger-grid-5 .v3-finger-img-large img {{
    max-width: 100%;
    max-height: 27mm;
    object-fit: contain;
}}
.v3-finger-grid-5 .v3-finger-body-large {{
    padding: 1.4mm 1.5mm;
    font-size: 7.4pt;
    text-align: center;
    flex: 1;
}}
.v3-finger-grid-5 .v3-finger-pat {{
    font-weight: bold;
    color: #0f172a;
    font-size: 7.8pt;
    margin-bottom: 0.5mm;
}}
.v3-finger-grid-5 .v3-finger-meta {{
    font-size: 6.9pt;
    color: #475569;
    line-height: 1.25;
}}
"""
