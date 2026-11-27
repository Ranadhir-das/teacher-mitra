import io
import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader

from apps.assessments.services.branding import (
    BRAND_NAME,
    BRAND_SUBTITLE,
    BRAND_ADDRESS,
    BRAND_ADDRESS_SHORT,
    BRAND_WEBSITE,
    BRAND_PHONE,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    COLOR_TEAL,
    COLOR_MUTED,
    COLOR_BORDER,
    COLOR_BORDER_CARD,
    COLOR_BG_SUBTLE,
    draw_teachermitra_vector_badge,
)


def generate_printable_sheet(assessment):
    """
    Generates a professional, print-calibrated A4 portrait fingerprint collection sheet with:
    - Official TeacherMitra vector brand emblem and typography
    - Opaque QR code and assessment reference with quiet-zone padding
    - Well-aligned student, centre, and assessment metadata information panel
    - Clear printing and inking instructions separated cleanly from calibration guide
    - Dedicated scale calibration check bar (exactly 50 mm) in its own reserved area
    - Clean 10-fingerprint capture grid (Right Hand 1-5, Left Hand 6-10) with pure white capture areas (no crosshairs)
    - Operator / guardian verification and attestation section with distinct signature fields
    - Prominent legal & scientific disclaimer notice regarding dermatoglyphic limitations
    """
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4  # 210mm x 297mm (approx 595.27 x 841.89 points)

    margin_x = 25 * mm
    content_w = width - 50 * mm  # 160mm

    # -------------------------------------------------------------------------
    # 1. Header & Logo (Upper Left)
    # Official TeacherMitra Vector Emblem & Brand Typography
    # -------------------------------------------------------------------------
    logo_x = margin_x
    logo_y = height - 32 * mm
    logo_size = 14 * mm

    draw_teachermitra_vector_badge(p, logo_x, logo_y, size=logo_size)

    # Brand Title, Subtitle, and Document Heading
    text_x = logo_x + logo_size + 4.2 * mm
    p.setFillColor(COLOR_PRIMARY)
    p.setFont("Helvetica-Bold", 14)
    p.drawString(text_x, height - 18.5 * mm, BRAND_NAME)

    p.setFillColor(COLOR_TEAL)
    p.setFont("Helvetica-Bold", 7.5)
    p.drawString(text_x, height - 24.5 * mm, BRAND_SUBTITLE)

    p.setFillColor(COLOR_SECONDARY)
    p.setFont("Helvetica-Bold", 8)
    p.drawString(text_x, height - 30.0 * mm, "STUDENT FINGERPRINT PATTERN COLLECTION SHEET")

    p.setFillColor(COLOR_MUTED)
    p.setFont("Helvetica", 6.2)
    p.drawString(text_x, height - 35.0 * mm, f"{BRAND_ADDRESS_SHORT}  •  {BRAND_WEBSITE}  •  {BRAND_PHONE}")

    # -------------------------------------------------------------------------
    # 2. QR Code (Upper Right)
    # Encodes opaque assessment reference with quiet-zone padding
    # -------------------------------------------------------------------------
    qr = qrcode.QRCode(box_size=3, border=0)
    qr.add_data(f"TM-ASSESSMENT:{assessment.reference}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_buffer = io.BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    qr_box_size = 20 * mm
    qr_x = width - margin_x - qr_box_size
    qr_y = height - 33 * mm

    # Border and quiet zone container
    p.setFillColor(colors.white)
    p.setStrokeColor(colors.HexColor("#e2e8f0"))
    p.setLineWidth(0.8)
    p.roundRect(
        qr_x - 1.5 * mm,
        qr_y - 1.5 * mm,
        qr_box_size + 3 * mm,
        qr_box_size + 3 * mm,
        1.5 * mm,
        fill=1,
        stroke=1,
    )
    p.drawImage(ImageReader(qr_buffer), qr_x, qr_y, width=qr_box_size, height=qr_box_size)

    p.setFillColor(colors.HexColor("#64748b"))
    p.setFont("Helvetica", 6.5)
    p.drawCentredString(qr_x + qr_box_size / 2.0, qr_y - 4.5 * mm, "Scan to verify reference")

    # -------------------------------------------------------------------------
    # 3. Assessment & Student Info Panel
    # Structured two-row information grid
    # -------------------------------------------------------------------------
    panel_y = height - 57 * mm
    panel_h = 18 * mm
    p.setFillColor(colors.HexColor("#f8fafc"))
    p.setStrokeColor(colors.HexColor("#cbd5e1"))
    p.setLineWidth(0.8)
    p.roundRect(margin_x, panel_y, content_w, panel_h, 3 * mm, fill=1, stroke=1)

    # Line 1: Reference, Student Name, DOB
    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 4 * mm, panel_y + 11.5 * mm, "ASSESSMENT REF:")
    p.setFont("Helvetica-Bold", 8.5)
    p.setFillColor(colors.HexColor("#0284c7"))
    p.drawString(margin_x + 32 * mm, panel_y + 11.5 * mm, assessment.reference)

    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 62 * mm, panel_y + 11.5 * mm, "STUDENT:")
    p.setFont("Helvetica-Bold", 8.5)
    p.setFillColor(colors.HexColor("#0f172a"))
    student_display = assessment.student_name
    if len(student_display) > 22:
        student_display = student_display[:20] + "…"
    p.drawString(margin_x + 78 * mm, panel_y + 11.5 * mm, student_display)

    dob_str = assessment.date_of_birth.strftime("%d-%b-%Y") if assessment.date_of_birth else "—"
    age_str = f"({assessment.age}y)" if assessment.age is not None else ""
    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 120 * mm, panel_y + 11.5 * mm, "DOB:")
    p.setFont("Helvetica", 8)
    p.setFillColor(colors.HexColor("#0f172a"))
    p.drawString(margin_x + 129 * mm, panel_y + 11.5 * mm, f"{dob_str} {age_str}")

    # Line 2: Centre, Date, Gender / Guardian
    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 4 * mm, panel_y + 4.5 * mm, "TEST CENTRE:")
    p.setFont("Helvetica", 8)
    p.setFillColor(colors.HexColor("#0f172a"))
    centre_str = f"{assessment.centre.name} ({assessment.centre.code})" if assessment.centre else "—"
    if len(centre_str) > 34:
        centre_str = centre_str[:32] + "…"
    p.drawString(margin_x + 26 * mm, panel_y + 4.5 * mm, centre_str)

    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 91 * mm, panel_y + 4.5 * mm, "DATE:")
    p.setFont("Helvetica", 8)
    p.setFillColor(colors.HexColor("#0f172a"))
    date_str = assessment.assessment_date.strftime("%d-%b-%Y") if assessment.assessment_date else "—"
    p.drawString(margin_x + 102 * mm, panel_y + 4.5 * mm, date_str)

    if assessment.is_minor and assessment.guardian_name:
        p.setFont("Helvetica-Bold", 8)
        p.setFillColor(colors.HexColor("#64748b"))
        p.drawString(margin_x + 124 * mm, panel_y + 4.5 * mm, "GUARDIAN:")
        p.setFont("Helvetica", 8)
        p.setFillColor(colors.HexColor("#0f172a"))
        guardian_display = assessment.guardian_name
        if len(guardian_display) > 16:
            guardian_display = guardian_display[:14] + "…"
        p.drawString(margin_x + 143 * mm, panel_y + 4.5 * mm, guardian_display)
    else:
        p.setFont("Helvetica-Bold", 8)
        p.setFillColor(colors.HexColor("#64748b"))
        p.drawString(margin_x + 124 * mm, panel_y + 4.5 * mm, "GENDER:")
        p.setFont("Helvetica", 8)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.drawString(margin_x + 140 * mm, panel_y + 4.5 * mm, assessment.get_gender_display())

    # -------------------------------------------------------------------------
    # 4. Printing Instructions (Left Column) & Scale Accuracy Bar (Right Column)
    # Placed in non-overlapping columns with ample breathing room
    # -------------------------------------------------------------------------
    instr_top = height - 61 * mm
    p.setFont("Helvetica-Bold", 7.5)
    p.setFillColor(colors.HexColor("#0f172a"))
    p.drawString(margin_x, instr_top - 3 * mm, "PRINTING & INKING INSTRUCTIONS:")

    p.setFont("Helvetica", 7)
    p.setFillColor(colors.HexColor("#334155"))
    p.drawString(margin_x, instr_top - 7.5 * mm, "1. Print at 100% actual size (do NOT select 'Fit to page' or scale to printable area).")
    p.drawString(margin_x, instr_top - 11.5 * mm, "2. Check print scale using the 50 mm calibration bar on the right before inking.")
    p.drawString(margin_x, instr_top - 15.5 * mm, "3. Use standard inkpad. Roll each finger gently nail-to-nail to capture core and deltas.")

    # Dedicated Scale Check Box (Right Column)
    scale_box_w = 54 * mm
    scale_box_x = width - margin_x - scale_box_w
    scale_box_y = height - 80 * mm
    scale_box_h = 18.5 * mm

    p.setFillColor(colors.HexColor("#f8fafc"))
    p.setStrokeColor(colors.HexColor("#e2e8f0"))
    p.setLineWidth(0.8)
    p.roundRect(scale_box_x, scale_box_y, scale_box_w, scale_box_h, 2 * mm, fill=1, stroke=1)

    p.setFont("Helvetica-Bold", 6.5)
    p.setFillColor(colors.HexColor("#475569"))
    p.drawCentredString(scale_box_x + scale_box_w / 2.0, scale_box_y + 13.5 * mm, "SCALE ACCURACY CHECK")

    cal_x = scale_box_x + 2 * mm
    cal_y = scale_box_y + 7.5 * mm
    p.setStrokeColor(colors.HexColor("#0f172a"))
    p.setLineWidth(1.2)
    p.line(cal_x, cal_y, cal_x + 50 * mm, cal_y)
    # Ticks at 0, 25, 50 mm
    p.line(cal_x, cal_y - 2 * mm, cal_x, cal_y + 2 * mm)
    p.line(cal_x + 25 * mm, cal_y - 1.5 * mm, cal_x + 25 * mm, cal_y + 1.5 * mm)
    p.line(cal_x + 50 * mm, cal_y - 2 * mm, cal_x + 50 * mm, cal_y + 2 * mm)

    p.setFont("Helvetica", 6)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawCentredString(scale_box_x + scale_box_w / 2.0, scale_box_y + 2.5 * mm, "Must measure exactly 50 mm")

    # -------------------------------------------------------------------------
    # 5. Fingerprint Capture Grid (10 Boxes)
    # Box dimensions: 30 mm x 42 mm with 2 mm gap
    # Preserves coordinates matching FINGER_COORDINATES in image_processing.py
    # -------------------------------------------------------------------------
    box_width = 30 * mm
    box_height = 42 * mm
    gap_x = 2 * mm

    # Row 1: Right Hand (Thumb, Index, Middle, Ring, Little)
    # y range from top: 102 mm to 144 mm (Canvas y: height - 144 mm)
    r1_y = height - 144 * mm
    p.setFont("Helvetica-Bold", 8.5)
    p.setFillColor(colors.HexColor("#0284c7"))
    p.drawString(margin_x, r1_y + box_height + 3.5 * mm, "RIGHT HAND")
    p.setFont("Helvetica", 7.5)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 24 * mm, r1_y + box_height + 3.5 * mm, "- Fingers 1 to 5 (Thumb, Index, Middle, Ring, Little)")

    right_fingers = [
        ("R_THUMB", "1. Right Thumb"),
        ("R_INDEX", "2. Right Index"),
        ("R_MIDDLE", "3. Right Middle"),
        ("R_RING", "4. Right Ring"),
        ("R_LITTLE", "5. Right Little"),
    ]

    for i, (code, label) in enumerate(right_fingers):
        bx = margin_x + i * (box_width + gap_x)
        # Clean white box - no crosshairs or decorative marks inside capture area
        p.setStrokeColor(colors.HexColor("#94a3b8"))
        p.setFillColor(colors.white)
        p.setLineWidth(0.8)
        p.rect(bx, r1_y, box_width, box_height, fill=1, stroke=1)

        # Label pill header on top of box
        pill_h = 5.5 * mm
        p.setFillColor(colors.HexColor("#f1f5f9"))
        p.rect(bx, r1_y + box_height - pill_h, box_width, pill_h, fill=1, stroke=0)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.setFont("Helvetica-Bold", 7.5)
        p.drawCentredString(bx + box_width / 2.0, r1_y + box_height - 4.0 * mm, label)

    # Row 2: Left Hand (Thumb, Index, Middle, Ring, Little)
    # y range from top: 162 mm to 204 mm (Canvas y: height - 204 mm)
    r2_y = height - 204 * mm
    p.setFont("Helvetica-Bold", 8.5)
    p.setFillColor(colors.HexColor("#0284c7"))
    p.drawString(margin_x, r2_y + box_height + 3.5 * mm, "LEFT HAND")
    p.setFont("Helvetica", 7.5)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(margin_x + 22 * mm, r2_y + box_height + 3.5 * mm, "- Fingers 6 to 10 (Thumb, Index, Middle, Ring, Little)")

    left_fingers = [
        ("L_THUMB", "6. Left Thumb"),
        ("L_INDEX", "7. Left Index"),
        ("L_MIDDLE", "8. Left Middle"),
        ("L_RING", "9. Left Ring"),
        ("L_LITTLE", "10. Left Little"),
    ]

    for i, (code, label) in enumerate(left_fingers):
        bx = margin_x + i * (box_width + gap_x)
        p.setStrokeColor(colors.HexColor("#94a3b8"))
        p.setFillColor(colors.white)
        p.setLineWidth(0.8)
        p.rect(bx, r2_y, box_width, box_height, fill=1, stroke=1)

        # Label pill header
        pill_h = 5.5 * mm
        p.setFillColor(colors.HexColor("#f1f5f9"))
        p.rect(bx, r2_y + box_height - pill_h, box_width, pill_h, fill=1, stroke=0)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.setFont("Helvetica-Bold", 7.5)
        p.drawCentredString(bx + box_width / 2.0, r2_y + box_height - 4.0 * mm, label)

    # -------------------------------------------------------------------------
    # 6. Operator / Guardian Verification Section
    # Distinct fields for collector name, signature, and date
    # -------------------------------------------------------------------------
    att_y = height - 242 * mm
    att_h = 28 * mm
    p.setFillColor(colors.HexColor("#f8fafc"))
    p.setStrokeColor(colors.HexColor("#cbd5e1"))
    p.setLineWidth(0.8)
    p.roundRect(margin_x, att_y, content_w, att_h, 2.5 * mm, fill=1, stroke=1)

    p.setFillColor(colors.HexColor("#0f172a"))
    p.setFont("Helvetica-Bold", 7.5)
    p.drawString(margin_x + 4 * mm, att_y + 22 * mm, "OPERATOR / GUARDIAN VERIFICATION")

    p.setFont("Helvetica", 6.8)
    p.setFillColor(colors.HexColor("#475569"))
    p.drawString(
        margin_x + 4 * mm,
        att_y + 17 * mm,
        "I verify that these fingerprint impressions were collected with informed voluntary consent from the student/guardian,",
    )
    p.drawString(
        margin_x + 4 * mm,
        att_y + 13 * mm,
        "adhering to privacy standards. All impressions belong strictly to the registered individual candidate.",
    )

    line_y = att_y + 5 * mm
    p.setFont("Helvetica", 7)
    p.setFillColor(colors.HexColor("#0f172a"))
    p.drawString(margin_x + 4 * mm, line_y, "Collector Name: ____________________________")
    p.drawString(margin_x + 65 * mm, line_y, "Signature: ____________________________")
    p.drawString(margin_x + 125 * mm, line_y, "Date: __________________")

    # -------------------------------------------------------------------------
    # 7. Important Legal & Scientific Notice
    # Clear disclosure of dermatoglyphic analysis scope
    # -------------------------------------------------------------------------
    notice_y = height - 277 * mm
    notice_h = 27 * mm
    p.setFillColor(colors.HexColor("#fef2f2"))  # Light alert-red background
    p.setStrokeColor(colors.HexColor("#fecaca"))  # Subtle red border
    p.setLineWidth(0.8)
    p.roundRect(margin_x, notice_y, content_w, notice_h, 2.5 * mm, fill=1, stroke=1)

    p.setFont("Helvetica-Bold", 7)
    p.setFillColor(colors.HexColor("#b91c1c"))  # Dark red heading
    p.drawString(margin_x + 4 * mm, notice_y + 21 * mm, "IMPORTANT LEGAL & SCIENTIFIC NOTICE:")

    disclaimer_text = (
        "Fingerprint dermatoglyphic patterns are biological morphological traits and DO NOT determine, measure, or predict "
        "human intelligence (IQ), academic aptitude, innate personality traits, brain hemisphere dominance, or career destiny. "
        "TeacherMitra provides descriptive biometric pattern indexing and structured educational counselling solely for "
        "exploratory development support. No medical, psychological, or genetic diagnosis is implied or provided."
    )
    styles = getSampleStyleSheet()
    style = ParagraphStyle(
        "DisclaimerStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.5,
        leading=8.2,
        textColor=colors.HexColor("#475569"),
    )
    para = Paragraph(disclaimer_text, style)
    para.wrapOn(p, content_w - 8 * mm, 16 * mm)
    para.drawOn(p, margin_x + 4 * mm, notice_y + 4 * mm)

    # -------------------------------------------------------------------------
    # 8. Document Footer Line
    # -------------------------------------------------------------------------
    p.setFont("Helvetica", 6.2)
    p.setFillColor(COLOR_MUTED)
    p.drawCentredString(
        width / 2.0,
        7.5 * mm,
        f"{BRAND_NAME}  •  {BRAND_ADDRESS}  •  {BRAND_WEBSITE}  •  {BRAND_PHONE}",
    )

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer.getvalue()
