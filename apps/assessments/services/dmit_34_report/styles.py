"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report
Print-Safe A4 CSS Design System
================================================================================
Features:
- Exact A4 portrait pages (`210mm x 297mm`) with ZERO drifted headers or overflow
- Iconic framed outer border (`1.8px solid #1e293b`) matching the user's reference
  PDF while upgrading typography, spacing, and visual hierarchy to modern print quality
- Bold Royal Blue/Indigo top title banner (`linear-gradient(135deg, #1e3a8a, #2563eb)`)
- Crisp Lavender-Indigo student metadata strip (`Name | Analysis No. | Source ID`)
- Consistent TeacherMitra official footer bar on every content page
- Embedded Noto Sans & Noto Sans Bengali fonts (zero external network fetches)
"""

from apps.assessments.services.html_report_generator import get_base64_font


def build_dmit_34_stylesheet(is_bn: bool = False) -> str:
    bengali_reg = get_base64_font("NotoSansBengali-Regular.ttf")
    bengali_bold = get_base64_font("NotoSansBengali-Bold.ttf")

    font_faces = ""
    if bengali_reg:
        font_faces += f"""
        @font-face {{
            font-family: 'Noto Sans Bengali';
            src: url('{bengali_reg}') format('truetype');
            font-weight: 400;
            font-style: normal;
        }}"""
    if bengali_bold:
        font_faces += f"""
        @font-face {{
            font-family: 'Noto Sans Bengali';
            src: url('{bengali_bold}') format('truetype');
            font-weight: 700;
            font-style: normal;
        }}"""

    font_stack = (
        "'Noto Sans Bengali', 'Segoe UI', Arial, sans-serif"
        if is_bn
        else "'Segoe UI', 'Noto Sans Bengali', Arial, Helvetica, sans-serif"
    )
    body_lh = "1.5" if is_bn else "1.42"

    return f"""
{font_faces}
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
    font-family: {font_stack};
    font-size: 9.8pt;
    line-height: {body_lh};
    color: #0f172a;
    background: #ffffff;
}}

/* Exact Single-A4 Print Page Container */
.dm-page {{
    width: 210mm;
    height: 297mm;
    padding: 8.5mm 9.5mm 8.5mm 9.5mm;
    page-break-after: always;
    break-after: page;
    background: #ffffff;
    display: flex;
    flex-direction: column;
}}
.dm-page:last-child {{
    page-break-after: auto;
    break-after: auto;
}}

/* Outer Classic Print Frame */
.dm-frame {{
    flex: 1;
    border: 1.6px solid #1e293b;
    display: flex;
    flex-direction: column;
    background: #ffffff;
    position: relative;
}}

/* Bold Top Banner matching reference PDF */
.dm-banner {{
    background: linear-gradient(135deg, #1d3587 0%, #2541df 58%, #1e40af 100%);
    color: #ffffff;
    text-align: center;
    padding: 4.2mm 5mm;
    font-size: 14.8pt;
    font-weight: 700;
    letter-spacing: 0.2px;
    border-bottom: 1.4px solid #1e293b;
    position: relative;
}}
.dm-banner-sub {{
    font-size: 8.2pt;
    font-weight: 500;
    opacity: 0.9;
    display: block;
    margin-top: 0.6mm;
}}

/* Lavender Student Strip */
.dm-strip {{
    background: linear-gradient(90deg, #ddd6fe 0%, #e0e7ff 55%, #ddd6fe 100%);
    border-bottom: 1.2px solid #1e293b;
    padding: 1.6mm 4mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 8.8pt;
    font-weight: 700;
    color: #0f172a;
    gap: 3mm;
}}
.dm-strip-item {{
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}
.dm-strip-lbl {{
    color: #312e81;
    margin-right: 1mm;
}}

/* Page Content Body */
.dm-body {{
    flex: 1;
    padding: 3.6mm 4.6mm 3mm 4.6mm;
    display: flex;
    flex-direction: column;
}}

/* Branded Organization Footer */
.dm-footer {{
    border-top: 1.4px solid #1e293b;
    text-align: center;
}}
.dm-footer-brand {{
    background: linear-gradient(90deg, #1e3a8a 0%, #2541df 50%, #1e3a8a 100%);
    color: #ffffff;
    font-size: 11.2pt;
    font-weight: 700;
    padding: 1.5mm 3mm;
    letter-spacing: 0.3px;
}}
.dm-footer-info {{
    background: #ddd6fe;
    color: #0f172a;
    font-size: 8pt;
    font-weight: 600;
    padding: 1.2mm 3mm;
    line-height: 1.32;
}}
.dm-footer-rights {{
    background: #1d3587;
    color: #f8fafc;
    font-size: 7.4pt;
    font-weight: 600;
    padding: 1mm 4mm;
    display: flex;
    justify-content: space-between;
    align-items: center;
}}

/* Compact Footer for Dense Chart Pages (Pages 9–16) */
.dm-footer-compact .dm-footer-rights {{
    padding: 1.3mm 4mm;
    font-size: 7.8pt;
}}

/* Page 1 Cover Layout */
.cover-frame {{
    flex: 1;
    border: 2px solid #1e3a8a;
    background: linear-gradient(180deg, #f8fafc 0%, #ffffff 30%, #ffffff 74%, #eff6ff 100%);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    padding: 5.5mm 6mm 5mm 6mm;
    position: relative;
}}
.cover-header-band {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-bottom: 2px solid #e2e8f0;
    padding-bottom: 3mm;
}}
.cover-pill-tag {{
    background: #1e3a8a;
    color: #ffffff;
    font-size: 8pt;
    font-weight: 700;
    padding: 1.2mm 3.4mm;
    border-radius: 999px;
    letter-spacing: 0.4px;
}}
.cover-cloud-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 2.8mm;
    margin-top: 2mm;
}}
.cover-cloud {{
    border: 2px dotted #dc2626;
    border-radius: 16px;
    padding: 2.4mm 2.8mm;
    text-align: center;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.06);
}}
.cover-cloud-title {{
    font-size: 8.2pt;
    font-weight: 700;
    color: #0f172a;
    line-height: 1.25;
    margin-bottom: 0.8mm;
}}
.cover-cloud-sub {{
    font-size: 7.8pt;
    font-weight: 600;
    color: #1e3a8a;
    line-height: 1.25;
}}
.cover-hero-wrap {{
    position: relative;
    text-align: center;
    margin: 2mm auto;
    width: 100%;
}}
.cover-mi-ribbon {{
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 1.6mm;
    margin-bottom: 1.5mm;
}}
.cover-mi-chip {{
    font-size: 7.8pt;
    font-weight: 700;
    padding: 0.7mm 2.4mm;
    border-radius: 999px;
    border: 1px solid currentColor;
}}
.cover-brand-footer {{
    border-top: 2px solid #1e3a8a;
    padding-top: 3.5mm;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4mm;
}}

/* Section Bar & Profile Table (Page 2) */
.dm-sub-banner {{
    background: linear-gradient(90deg, #1d3587 0%, #2541df 100%);
    color: #ffffff;
    text-align: center;
    font-size: 11.2pt;
    font-weight: 700;
    padding: 2.2mm 4mm;
    margin: 2.5mm -4.6mm 2.5mm -4.6mm;
    border-top: 1.2px solid #1e293b;
    border-bottom: 1.2px solid #1e293b;
}}
.profile-row {{
    display: flex;
    align-items: baseline;
    margin-bottom: 3.4mm;
    font-size: 9.8pt;
}}
.profile-lbl {{
    width: 34mm;
    font-weight: 700;
    color: #334155;
    flex-shrink: 0;
}}
.profile-val {{
    flex: 1;
    font-weight: 700;
    color: #0f172a;
    border-bottom: 1.4px solid #334155;
    padding-bottom: 0.9mm;
    min-height: 5.5mm;
}}
.student-photo-box {{
    width: 40mm;
    height: 49mm;
    border-radius: 12px;
    border: 2.5px solid #1e3a8a;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.14);
    overflow: hidden;
    background: linear-gradient(135deg, #dbeafe 0%, #eff6ff 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}
.student-photo-box img {{
    width: 100%;
    height: 100%;
    object-fit: cover;
}}
.disclaimer-box {{
    border: 1.2px solid #cbd5e1;
    background: #f8fafc;
    border-radius: 6px;
    padding: 2.6mm 3.4mm;
    font-size: 8pt;
    line-height: 1.38;
    color: #334155;
    margin-top: auto;
}}

/* Page 7: 10-Compartment Brain Map */
.brain-map-table {{
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 2.5mm;
}}
.brain-map-table td {{
    border-bottom: 1px solid #cbd5e1;
    padding: 1.6mm 1.5mm;
    vertical-align: middle;
}}
.comp-title {{
    font-size: 8.8pt;
    font-weight: 700;
    color: #0f172a;
    margin-bottom: 0.4mm;
}}
.comp-list {{
    font-size: 7.6pt;
    color: #334155;
    line-height: 1.28;
}}
.comp-pill {{
    display: block;
    text-align: center;
    color: #ffffff;
    font-weight: 700;
    font-size: 8.6pt;
    padding: 1.1mm 1.6mm;
    border-radius: 4px;
    margin-bottom: 1.4mm;
    min-width: 17mm;
}}
.comp-code {{
    display: block;
    text-align: center;
    color: #ffffff;
    font-weight: 700;
    font-size: 8.4pt;
    padding: 0.9mm 1.6mm;
    border-radius: 4px;
    min-width: 17mm;
}}
.lobe-center-pill {{
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%);
    color: #ffffff;
    font-size: 8.4pt;
    font-weight: 800;
    letter-spacing: 0.4px;
    text-align: center;
    padding: 1.8mm 2.6mm;
    border-radius: 7px;
    box-shadow: 0 2px 4px rgba(79, 70, 229, 0.25);
}}
.lobe-summary-tbl {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 2.5mm;
}}
.lobe-summary-tbl th {{
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-size: 9.2pt;
    font-weight: 700;
    padding: 2.8mm 1.5mm;
    border: 1.2px solid #1e293b;
    text-align: center;
}}
.lobe-summary-tbl td {{
    background: #ddd6fe;
    color: #0f172a;
    font-size: 10pt;
    font-weight: 800;
    padding: 2.4mm 1.5mm;
    border: 1.2px solid #1e293b;
    text-align: center;
}}

/* Pages 9–16 MI Deep Dive */
.mi-top-grid {{
    display: flex;
    gap: 5mm;
    align-items: flex-start;
    margin-bottom: 2.6mm;
}}
.mi-desc-col {{
    flex: 1;
    font-size: 9.2pt;
    line-height: 1.44;
    color: #1e293b;
}}
.mi-desc-col p {{
    margin: 0 0 2mm 0;
}}
.mi-card-col {{
    width: 44mm;
    flex-shrink: 0;
    text-align: center;
}}
.mi-illus-frame {{
    border: 1.6px solid #cbd5e1;
    border-radius: 10px;
    padding: 2mm;
    background: #ffffff;
    box-shadow: 0 3px 8px rgba(15, 23, 42, 0.08);
    margin-bottom: 2mm;
}}
.mi-score-bar {{
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-size: 11.5pt;
    font-weight: 800;
    padding: 1.8mm 2mm;
    border: 1.2px solid #1e293b;
    border-radius: 5px;
}}
.remedies-hdr {{
    display: inline-block;
    background: #ddd6fe;
    border: 1.2px solid #1e293b;
    color: #0f172a;
    font-size: 9.5pt;
    font-weight: 700;
    padding: 1.4mm 3.5mm;
    margin-bottom: 2mm;
}}
.remedies-list {{
    margin: 0 0 2.6mm 0;
    padding-left: 5mm;
    font-size: 8.85pt;
    line-height: 1.38;
    color: #1e293b;
}}
.remedies-list li {{
    margin-bottom: 0.9mm;
}}

/* Generic Clean Matrix Table (Careers, Acquiring Methods) */
.dm-matrix {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.8pt;
}}
.dm-matrix th {{
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-weight: 700;
    padding: 2.3mm 2.4mm;
    border: 1.2px solid #1e293b;
    text-align: center;
}}
.dm-matrix td {{
    border: 1.1px solid #1e293b;
    padding: 2.2mm 2.6mm;
    vertical-align: middle;
}}
.dm-matrix tr:nth-child(even) td {{
    background: #f8fafc;
}}
.star-rank {{
    font-size: 11.5pt;
    color: #d97706;
    letter-spacing: 0.8px;
    white-space: nowrap;
}}

/* Quotient 2x2 Grid (Page 18) */
.quotient-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 2.8mm;
    margin-top: 3mm;
}}
.quotient-card {{
    border: 1.3px solid #1e293b;
    display: flex;
    min-height: 41mm;
    background: #ffffff;
}}
.quotient-left {{
    width: 31mm;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    border-right: 1.2px solid #1e293b;
}}
.quotient-code {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #ffffff;
    font-size: 15pt;
    font-weight: 800;
}}
.quotient-name {{
    background: #0f172a;
    color: #ffffff;
    font-size: 7.6pt;
    font-weight: 700;
    text-align: center;
    padding: 1.5mm 1mm;
}}
.quotient-right {{
    flex: 1;
    padding: 2mm 2.5mm;
    font-size: 8.1pt;
    line-height: 1.34;
}}
.quotient-right ul {{
    margin: 0;
    padding-left: 3.6mm;
}}
.quotient-right li {{
    margin-bottom: 0.8mm;
}}

/* VAK Learning Styles (Pages 25–28) */
.vak-overview-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 5mm;
    border-bottom: 1.2px solid #cbd5e1;
    padding: 4.5mm 3mm;
    flex: 1;
}}
.vak-overview-row:last-child {{
    border-bottom: none;
}}
.vak-pill-hdr {{
    display: inline-block;
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-size: 9.2pt;
    font-weight: 700;
    padding: 1.4mm 4mm;
    border: 1.2px solid #1e293b;
    margin: 2.5mm 0 1.8mm 0;
}}

/* DISC 4-Quadrant Matrix (Page 30) */
.disc-matrix-wrap {{
    display: flex;
    flex-direction: column;
    gap: 2.4mm;
    flex: 1;
    margin-top: 1.5mm;
}}
.disc-matrix-row {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 3mm;
    flex: 1;
}}
.disc-quad {{
    border: 1.4px solid #1e293b;
    display: flex;
    flex-direction: column;
}}
.disc-quad-hdr {{
    background: #0f172a;
    color: #ffffff;
    text-align: center;
    font-size: 10pt;
    font-weight: 700;
    padding: 1.8mm;
}}
.disc-quad-body {{
    flex: 1;
    padding: 2.6mm 3.2mm;
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1.2mm 2.5mm;
    font-size: 8.3pt;
    font-weight: 700;
    align-content: space-around;
}}
.disc-center-ribbon {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 3mm;
    padding: 1mm 0;
}}
.disc-center-badge {{
    min-width: 58mm;
    padding: 2mm 6mm;
    border: 2px solid #1e293b;
    box-shadow: 0 3px 10px rgba(15, 23, 42, 0.22);
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 2.5mm;
    color: #ffffff;
    font-weight: 800;
    font-size: 10.5pt;
    text-align: center;
    border-radius: 999px;
}}

/* Page 32 "This Is Me" Summary */
.summary-mi-pill {{
    display: flex;
    align-items: center;
    gap: 2.5mm;
    margin-bottom: 3.2mm;
}}
.summary-mi-val {{
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-weight: 800;
    font-size: 9.5pt;
    padding: 1.6mm 2.8mm;
    border: 1.2px solid #1e293b;
    min-width: 19mm;
    text-align: center;
    border-radius: 3px;
}}
.summary-box-card {{
    border: 1.6px solid #64748b;
    border-radius: 12px;
    padding: 3mm 3.6mm;
    background: #ffffff;
}}
.summary-blue-bar {{
    background: linear-gradient(135deg, #1d3587, #2541df);
    color: #ffffff;
    font-weight: 700;
    font-size: 9.8pt;
    text-align: center;
    padding: 2mm 3mm;
    border-radius: 3px;
    margin-bottom: 2.4mm;
}}
.summary-green-bar {{
    background: #84cc16;
    color: #0f172a;
    font-weight: 800;
    font-size: 10.2pt;
    text-align: center;
    padding: 2.2mm 3mm;
    border-radius: 3px;
}}

/* Ruled Writing Lines (Page 33) */
.ruled-line {{
    border-bottom: 1px dashed #94a3b8;
    height: 9.5mm;
    width: 100%;
}}
"""
