import io
import qrcode
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas


def generate_printable_sheet(assessment):
    """
    Generates an A4 portrait fingerprint collection sheet with:
    - TeacherMitra branding and header
    - Opaque QR code and non-guessable assessment reference
    - Minimal student identification
    - 4 corner fiducial alignment markers (crosshairs & boxes) for computer vision
    - 10 clearly labelled boxes (Left 5, Right 5) with precise calibration coordinates
    - Clear inkpad collection instructions
    - Prominent scientific/legal disclaimer stating prints do NOT determine IQ or career aptitude
    - 100% scale print recommendation notice
    """
    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4  # 210mm x 297mm (approx 595.27 x 841.89 points)

    # 1. Four Corner Alignment Markers (Fiducials)
    # Placed exactly 15mm from page edges
    marker_offset = 15 * mm
    marker_size = 12 * mm

    corners = [
        (marker_offset, height - marker_offset),             # Top-Left
        (width - marker_offset, height - marker_offset),     # Top-Right
        (marker_offset, marker_offset),                      # Bottom-Left
        (width - marker_offset, marker_offset),              # Bottom-Right
    ]

    p.setStrokeColor(colors.black)
    p.setFillColor(colors.black)
    p.setLineWidth(1.5)

    for cx, cy in corners:
        # Outer solid box
        p.rect(cx - marker_size / 2, cy - marker_size / 2, marker_size, marker_size, fill=0, stroke=1)
        # Inner solid square
        p.rect(cx - marker_size / 4, cy - marker_size / 4, marker_size / 2, marker_size / 2, fill=1, stroke=0)
        # Crosshairs extending outside
        p.line(cx - marker_size, cy, cx + marker_size, cy)
        p.line(cx, cy - marker_size, cx, cy + marker_size)

    # 2. Header & Branding
    p.setFillColor(colors.HexColor("#0284c7"))  # TeacherMitra Sky Blue
    p.setFont("Helvetica-Bold", 20)
    p.drawString(25 * mm, height - 25 * mm, "TeacherMitra")

    p.setFont("Helvetica", 9)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawString(25 * mm, height - 29 * mm, "STUDENT FINGERPRINT PATTERN COLLECTION SHEET")

    # 3. QR Code (Contains only reference + URL verification, no private details)
    qr = qrcode.QRCode(box_size=3, border=0)
    qr.add_data(f"TM-ASSESSMENT:{assessment.reference}")
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_buffer = io.BytesIO()
    qr_img.save(qr_buffer, format="PNG")
    qr_buffer.seek(0)

    from reportlab.lib.utils import ImageReader
    p.drawImage(ImageReader(qr_buffer), width - 50 * mm, height - 38 * mm, width=22 * mm, height=22 * mm)

    # 4. Assessment Metadata Box
    p.setFillColor(colors.HexColor("#f8fafc"))
    p.setStrokeColor(colors.HexColor("#e2e8f0"))
    p.setLineWidth(1)
    p.roundRect(25 * mm, height - 52 * mm, width - 50 * mm, 18 * mm, 3, fill=1, stroke=1)

    p.setFillColor(colors.black)
    p.setFont("Helvetica-Bold", 10)
    p.drawString(28 * mm, height - 40 * mm, f"Ref: {assessment.reference}")

    p.setFont("Helvetica", 9)
    p.drawString(28 * mm, height - 46 * mm, f"Student: {assessment.student_name}")
    p.drawString(85 * mm, height - 46 * mm, f"DOB: {assessment.date_of_birth.strftime('%d-%b-%Y')}")
    p.drawString(135 * mm, height - 46 * mm, f"Date: {assessment.assessment_date.strftime('%d-%b-%Y')}")
    p.drawString(28 * mm, height - 50 * mm, f"Centre: {assessment.centre.name} ({assessment.centre.code})")

    # 5. Instructions & Disclaimers
    p.setFont("Helvetica-Bold", 8)
    p.setFillColor(colors.HexColor("#0f172a"))
    p.drawString(25 * mm, height - 58 * mm, "PRINTING & CAPTURE INSTRUCTIONS:")
    p.setFont("Helvetica", 7.5)
    p.setFillColor(colors.HexColor("#334155"))
    p.drawString(25 * mm, height - 62 * mm, "1. Print at 100% scale (Do NOT select 'Fit to page' or scale to paper).")
    p.drawString(25 * mm, height - 66 * mm, "2. Use a standard inkpad. Roll each finger gently from nail-edge to nail-edge to capture delta & core.")
    p.drawString(25 * mm, height - 70 * mm, "3. Ensure prints stay strictly within the designated boxes. Avoid smudging or excessive ink.")

    # Calibration & Scale Bar (50 mm)
    p.setStrokeColor(colors.HexColor("#0f172a"))
    p.setLineWidth(1.5)
    cal_x = width - 75 * mm
    cal_y = height - 66 * mm
    p.line(cal_x, cal_y, cal_x + 50 * mm, cal_y)
    p.line(cal_x, cal_y - 2 * mm, cal_x, cal_y + 2 * mm)
    p.line(cal_x + 50 * mm, cal_y - 2 * mm, cal_x + 50 * mm, cal_y + 2 * mm)
    p.setFont("Helvetica", 6.5)
    p.setFillColor(colors.HexColor("#64748b"))
    p.drawCentredString(cal_x + 25 * mm, cal_y + 3 * mm, "Scale Check: Exactly 50 mm")

    # 6. Fingerprint Boxes Grid
    # 2 rows of 5 fingers each
    # Row 1: Right Hand (Thumb, Index, Middle, Ring, Little)
    # Row 2: Left Hand (Thumb, Index, Middle, Ring, Little)
    box_width = 30 * mm
    box_height = 42 * mm
    margin_x = 25 * mm
    gap_x = 2 * mm

    # Row 1: Right Hand
    p.setFont("Helvetica-Bold", 10)
    p.setFillColor(colors.HexColor("#0284c7"))
    p.drawString(margin_x, height - 80 * mm, "RIGHT HAND")

    right_fingers = [
        ("R_THUMB", "1. Right Thumb"),
        ("R_INDEX", "2. Right Index"),
        ("R_MIDDLE", "3. Right Middle"),
        ("R_RING", "4. Right Ring"),
        ("R_LITTLE", "5. Right Little"),
    ]

    r1_y = height - 128 * mm
    for i, (code, label) in enumerate(right_fingers):
        bx = margin_x + i * (box_width + gap_x)
        # Box background
        p.setStrokeColor(colors.HexColor("#94a3b8"))
        p.setFillColor(colors.white)
        p.setLineWidth(0.8)
        p.rect(bx, r1_y, box_width, box_height, fill=1, stroke=1)

        # Subtle crosshairs in center of box for placement
        p.setStrokeColor(colors.HexColor("#e2e8f0"))
        p.setLineWidth(0.5)
        p.line(bx + 5 * mm, r1_y + box_height / 2, bx + box_width - 5 * mm, r1_y + box_height / 2)
        p.line(bx + box_width / 2, r1_y + 5 * mm, bx + box_width / 2, r1_y + box_height - 5 * mm)

        # Label pill on top of box
        p.setFillColor(colors.HexColor("#f1f5f9"))
        p.rect(bx, r1_y + box_height - 6 * mm, box_width, 6 * mm, fill=1, stroke=0)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.setFont("Helvetica-Bold", 7.5)
        p.drawCentredString(bx + box_width / 2, r1_y + box_height - 4.5 * mm, label)

    # Row 2: Left Hand
    p.setFont("Helvetica-Bold", 10)
    p.setFillColor(colors.HexColor("#0284c7"))
    p.drawString(margin_x, height - 140 * mm, "LEFT HAND")

    left_fingers = [
        ("L_THUMB", "6. Left Thumb"),
        ("L_INDEX", "7. Left Index"),
        ("L_MIDDLE", "8. Left Middle"),
        ("L_RING", "9. Left Ring"),
        ("L_LITTLE", "10. Left Little"),
    ]

    r2_y = height - 188 * mm
    for i, (code, label) in enumerate(left_fingers):
        bx = margin_x + i * (box_width + gap_x)
        p.setStrokeColor(colors.HexColor("#94a3b8"))
        p.setFillColor(colors.white)
        p.setLineWidth(0.8)
        p.rect(bx, r2_y, box_width, box_height, fill=1, stroke=1)

        # Crosshairs
        p.setStrokeColor(colors.HexColor("#e2e8f0"))
        p.setLineWidth(0.5)
        p.line(bx + 5 * mm, r2_y + box_height / 2, bx + box_width - 5 * mm, r2_y + box_height / 2)
        p.line(bx + box_width / 2, r2_y + 5 * mm, bx + box_width / 2, r2_y + box_height - 5 * mm)

        # Label pill
        p.setFillColor(colors.HexColor("#f1f5f9"))
        p.rect(bx, r2_y + box_height - 6 * mm, box_width, 6 * mm, fill=1, stroke=0)
        p.setFillColor(colors.HexColor("#0f172a"))
        p.setFont("Helvetica-Bold", 7.5)
        p.drawCentredString(bx + box_width / 2, r2_y + box_height - 4.5 * mm, label)

    # 7. Verification & Attestation Box
    att_y = height - 232 * mm
    p.setFillColor(colors.HexColor("#fafafa"))
    p.setStrokeColor(colors.HexColor("#cbd5e1"))
    p.roundRect(margin_x, att_y, width - 50 * mm, 38 * mm, 2, fill=1, stroke=1)

    p.setFillColor(colors.HexColor("#0f172a"))
    p.setFont("Helvetica-Bold", 8)
    p.drawString(margin_x + 4 * mm, att_y + 32 * mm, "OPERATOR / PARENT VERIFICATION")

    p.setFont("Helvetica", 7.5)
    p.drawString(margin_x + 4 * mm, att_y + 26 * mm, "I verify that these prints were collected with valid consent from the student/guardian,")
    p.drawString(margin_x + 4 * mm, att_y + 21 * mm, "adhering to privacy guidelines. All prints belong strictly to the registered individual.")

    p.drawString(margin_x + 4 * mm, att_y + 8 * mm, "Collector Name: _______________________")
    p.drawString(margin_x + 85 * mm, att_y + 8 * mm, "Signature: _______________________")
    p.drawString(margin_x + 130 * mm, att_y + 8 * mm, "Date: _____________")

    # 8. Mandatory Ethical & Scientific Disclaimer
    p.setFont("Helvetica-Bold", 7.5)
    p.setFillColor(colors.HexColor("#dc2626"))  # Alert red
    p.drawString(margin_x, height - 245 * mm, "IMPORTANT LEGAL & SCIENTIFIC NOTICE:")

    p.setFont("Helvetica", 7)
    p.setFillColor(colors.HexColor("#475569"))
    disclaimer_text = (
        "Fingerprint dermatoglyphic patterns are biological traits and DO NOT determine, measure, or predict "
        "human intelligence (IQ), academic aptitude, innate personality traits, brain hemisphere dominance, or career success. "
        "TeacherMitra provides descriptive biometric pattern indexing and structured educational counselling solely for "
        "exploratory development support. No medical, psychological, or genetic diagnosis is implied or provided."
    )
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import Paragraph
    styles = getSampleStyleSheet()
    style = ParagraphStyle(
        "DisclaimerStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.8,
        leading=8.5,
        textColor=colors.HexColor("#475569"),
    )
    para = Paragraph(disclaimer_text, style)
    para.wrapOn(p, width - 50 * mm, 20 * mm)
    para.drawOn(p, margin_x, height - 262 * mm)

    p.showPage()
    p.save()
    buffer.seek(0)
    return buffer.getvalue()
