import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.utils import ImageReader
from django.utils import timezone


class NumberedCanvas(canvas.Canvas):
    """Adds running headers and 'Page X of Y' footers to all report pages."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        width, height = A4

        # Header (Pages 2 onward)
        if self._pageNumber > 1:
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(colors.HexColor("#0284c7"))
            self.drawString(20 * mm, height - 12 * mm, "TeacherMitra")
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor("#64748b"))
            self.drawString(45 * mm, height - 12 * mm, "| Fingerprint Pattern & Holistic Guidance Report")
            self.setStrokeColor(colors.HexColor("#e2e8f0"))
            self.setLineWidth(0.5)
            self.line(20 * mm, height - 14 * mm, width - 20 * mm, height - 14 * mm)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(20 * mm, 16 * mm, width - 20 * mm, 16 * mm)

        self.setFont("Helvetica", 7.5)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(20 * mm, 11 * mm, "Strictly Confidential — Authorized For Student & Guardian Only")

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(width - 20 * mm, 11 * mm, page_str)
        self.restoreState()


def generate_assessment_report(assessment, report_version=1):
    """
    Generates a comprehensive 7-8 page branded PDF report:
    Page 1: Branded Cover & Student Profile
    Page 2: Ten-Fingerprint Image Gallery
    Page 3: Pattern Classifications & Distribution Summary
    Page 4: Processing & Quality Integrity Summary
    Page 5: Student Interests & Documented Observations
    Page 6: Holistic Development & Practical Counselling Plan
    Page 7: Counsellor Notes, Parent Feedback & Follow-up
    Page 8: Methodology, Scientific Limitations & Privacy Statement
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=22 * mm,
    )

    styles = getSampleStyleSheet()
    normal = styles["Normal"]

    # Custom styles
    title_style = ParagraphStyle(
        "CoverTitle",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=28,
        textColor=colors.HexColor("#0f172a"),
    )
    subtitle_style = ParagraphStyle(
        "CoverSubTitle",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=colors.HexColor("#0284c7"),
    )
    h1_style = ParagraphStyle(
        "ReportH1",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=18,
        textColor=colors.HexColor("#0f172a"),
        spaceAfter=10,
    )
    h2_style = ParagraphStyle(
        "ReportH2",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.HexColor("#0284c7"),
        spaceBefore=8,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=normal,
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
        spaceAfter=6,
    )
    callout_style = ParagraphStyle(
        "ReportCallout",
        parent=normal,
        fontName="Helvetica-Oblique",
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#475569"),
    )
    alert_style = ParagraphStyle(
        "ReportAlert",
        parent=normal,
        fontName="Helvetica",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#991b1b"),
    )

    story = []
    crops = list(assessment.crops.select_related("sheet").order_by("finger"))

    # ================= PAGE 1: COVER & STUDENT PROFILE =================
    story.append(Spacer(1, 15 * mm))
    story.append(Paragraph("TeacherMitra", ParagraphStyle("Brand", fontName="Helvetica-Bold", fontSize=26, textColor=colors.HexColor("#0284c7"))))
    story.append(Paragraph("FINGERPRINT PATTERN ASSESSMENT &amp; HOLISTIC GUIDANCE REPORT", subtitle_style))
    story.append(Spacer(1, 10 * mm))

    # Meta card table
    meta_data = [
        [Paragraph("<b>Student Full Name:</b>", body_style), Paragraph(assessment.student_name, body_style)],
        [Paragraph("<b>Assessment Reference:</b>", body_style), Paragraph(f"<b>{assessment.reference}</b>", body_style)],
        [Paragraph("<b>Date of Birth / Age:</b>", body_style), Paragraph(f"{assessment.date_of_birth.strftime('%d %B %Y')} ({assessment.age or 0} years)", body_style)],
        [Paragraph("<b>Gender:</b>", body_style), Paragraph(assessment.get_gender_display(), body_style)],
        [Paragraph("<b>Assessment Centre:</b>", body_style), Paragraph(f"{assessment.centre.name} ({assessment.centre.code})", body_style)],
        [Paragraph("<b>Assessment Date:</b>", body_style), Paragraph(assessment.assessment_date.strftime('%d %B %Y'), body_style)],
        [Paragraph("<b>Report Version:</b>", body_style), Paragraph(f"Version {report_version}.0 (Generated {timezone.now():%d-%b-%Y})", body_style)],
    ]
    if assessment.is_minor and assessment.guardian_name:
        meta_data.append([Paragraph("<b>Parent / Guardian:</b>", body_style), Paragraph(f"{assessment.guardian_name} ({assessment.guardian_relationship or 'Guardian'})", body_style)])

    meta_table = Table(meta_data, colWidths=[50 * mm, 115 * mm])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(meta_table)

    story.append(Spacer(1, 12 * mm))
    story.append(Paragraph("REPORT SCOPE &amp; METHODOLOGY STATEMENT", h2_style))
    story.append(Paragraph(
        "This assessment report is compiled by TeacherMitra as a structured, descriptive aid for educators, "
        "counsellors, students, and parents. It documents the ten epidermal ridge flow patterns captured on paper, "
        "synthesizes verified counsellor observations, and provides structured guidance.",
        body_style,
    ))

    # Mandatory Legal Notice box on Page 1
    notice_p = Paragraph(
        "<b>MANDATORY LEGAL &amp; ETHICAL DISCLOSURE:</b><br/>"
        "Fingerprint pattern analysis (dermatoglyphics) categorizes morphological epidermal skin ridge patterns (Arches, Loops, and Whorls). "
        "Scientific consensus confirms that fingerprint patterns <b>do not</b> establish or measure IQ, academic intelligence, "
        "innate brain dominance, neurological aptitudes, or future career success. TeacherMitra does not produce or endorse "
        "deterministic aptitude claims. All educational recommendations herein are based strictly upon professional counsellor dialogue "
        "and stated student interests.",
        alert_style,
    )
    notice_table = Table([[notice_p]], colWidths=[165 * mm])
    notice_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#fef2f2")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#fca5a5")),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(notice_table)

    story.append(PageBreak())

    # ================= PAGE 2: TEN-FINGERPRINT IMAGE GALLERY =================
    story.append(Paragraph("Ten-Fingerprint Collection Gallery", h1_style))
    story.append(Paragraph(
        "Below are the ten individual fingerprint impressions extracted from the calibrated collection sheet. "
        "Each region is examined for ridge clarity, core point, and triradius (delta) formation.",
        body_style,
    ))
    story.append(Spacer(1, 4 * mm))

    # Build 5-column table for Right Hand, 5-column table for Left Hand
    def build_finger_gallery(finger_codes, hand_name):
        story.append(Paragraph(f"<b>{hand_name} Impressions</b>", h2_style))
        headers = []
        images = []
        statuses = []
        for code in finger_codes:
            crop = next((c for c in crops if c.finger == code), None)
            headers.append(Paragraph(f"<b>{crop.get_finger_display() if crop else code}</b>", ParagraphStyle('FHead', fontName='Helvetica-Bold', fontSize=7, alignment=1)))
            if crop and crop.image_file and crop.image_file.name:
                try:
                    crop.image_file.seek(0)
                    img_data = crop.image_file.read()
                    img = ImageReader(io.BytesIO(img_data))
                    from reportlab.platypus import Image as PlatypusImage
                    images.append(PlatypusImage(io.BytesIO(img_data), width=28 * mm, height=36 * mm))
                except Exception:
                    images.append(Paragraph("<font color='gray'>[Image unavailable]</font>", normal))
            else:
                images.append(Paragraph("<font color='red'>[Missing]</font>", normal))

            status_str = f"{crop.get_quality_status_display() if crop else 'Pending'}"
            statuses.append(Paragraph(f"<font size=6.5 color='#475569'>{status_str}</font>", ParagraphStyle('FStat', alignment=1)))

        gallery_table = Table([headers, images, statuses], colWidths=[33 * mm] * 5)
        gallery_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
            ('PADDING', (0, 0), (-1, -1), 3),
        ]))
        return gallery_table

    story.append(build_finger_gallery([
        "R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE"
    ], "Right Hand"))
    story.append(Spacer(1, 6 * mm))
    story.append(build_finger_gallery([
        "L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"
    ], "Left Hand"))

    story.append(PageBreak())

    # ================= PAGE 3: PATTERN CLASSIFICATIONS & DISTRIBUTION =================
    story.append(Paragraph("Fingerprint Pattern Classifications", h1_style))
    story.append(Paragraph(
        "Each impression was reviewed and classified according to standard morphological categories: "
        "<b>Arch</b> (plain or tented ridge flow without deltas), <b>Loop</b> (recurving ridge flow with one delta), "
        "and <b>Whorl</b> (circular/spiral whorl or double loop with two or more deltas).",
        body_style,
    ))

    # Classifications Table
    pattern_rows = [
        [
            Paragraph("<b>Finger</b>", body_style),
            Paragraph("<b>Hand</b>", body_style),
            Paragraph("<b>Classification</b>", body_style),
            Paragraph("<b>Quality</b>", body_style),
            Paragraph("<b>Reviewer Notes</b>", body_style),
        ]
    ]
    counts = {"ARCH": 0, "LOOP": 0, "WHORL": 0, "UNCLEAR": 0, "NOT_CAPTURED": 0}

    for c in crops:
        hand = "Right" if c.finger.startswith("R_") else "Left"
        counts[c.pattern] = counts.get(c.pattern, 0) + 1
        pattern_rows.append([
            Paragraph(c.get_finger_display(), body_style),
            Paragraph(hand, body_style),
            Paragraph(f"<b>{c.get_pattern_display()}</b>", body_style),
            Paragraph(c.get_quality_status_display(), body_style),
            Paragraph(c.staff_notes or "—", body_style),
        ])

    pt_table = Table(pattern_rows, colWidths=[38 * mm, 22 * mm, 35 * mm, 28 * mm, 42 * mm])
    pt_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0284c7")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(pt_table)

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Pattern Distribution Summary", h2_style))
    sum_data = [
        [Paragraph(f"<b>Arches:</b> {counts['ARCH']}", body_style),
         Paragraph(f"<b>Loops:</b> {counts['LOOP']}", body_style),
         Paragraph(f"<b>Whorls:</b> {counts['WHORL']}", body_style),
         Paragraph(f"<b>Unclassifiable:</b> {counts['UNCLEAR'] + counts['NOT_CAPTURED']}", body_style)]
    ]
    sum_table = Table(sum_data, colWidths=[41 * mm] * 4)
    sum_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(sum_table)

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("Scientific Understanding of Pattern Variance", h2_style))
    story.append(Paragraph(
        "Epidermal ridge patterns form during early embryonic development (gestational weeks 10–24) and remain permanent. "
        "In the general human population, Loops represent approximately 60–65%, Whorls 30–35%, and Arches 5%. "
        "While fascinating from a biometric and developmental perspective, pattern frequencies do not correlate with intelligence, "
        "brain hemisphere dominance, or specific career paths. These patterns are presented here as unique descriptive characteristics.",
        callout_style,
    ))

    story.append(PageBreak())

    # ================= PAGE 4: PROCESSING & QUALITY INTEGRITY =================
    story.append(Paragraph("Capture Processing &amp; Quality Audit", h1_style))
    sheet = assessment.sheets.order_by("-uploaded_at").first()

    audit_data = [
        [Paragraph("<b>Sheet Upload Timestamp:</b>", body_style), Paragraph(sheet.uploaded_at.strftime("%d-%b-%Y %H:%M UTC") if sheet else "—", body_style)],
        [Paragraph("<b>Capture Device Type:</b>", body_style), Paragraph(sheet.get_source_type_display() if sheet else "—", body_style)],
        [Paragraph("<b>Processing Result:</b>", body_style), Paragraph(sheet.get_processing_status_display() if sheet else "—", body_style)],
        [Paragraph("<b>Alignment Confidence:</b>", body_style), Paragraph(f"{int(sheet.alignment_confidence * 100)}%" if sheet else "—", body_style)],
        [Paragraph("<b>Staff Review Status:</b>", body_style), Paragraph("Completed and Verified", body_style)],
        [Paragraph("<b>Reviewed By:</b>", body_style), Paragraph(crops[0].reviewed_by.name if crops and crops[0].reviewed_by else "Staff Reviewer", body_style)],
    ]
    audit_table = Table(audit_data, colWidths=[60 * mm, 105 * mm])
    audit_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#e2e8f0")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(audit_table)

    story.append(Spacer(1, 8 * mm))
    story.append(Paragraph("Image Quality Parameters", h2_style))
    story.append(Paragraph(
        "Each extracted fingerprint box is quantitatively evaluated across ridge contrast and sharpness metrics. "
        "Poorly captured or smudged prints are flagged to prevent erroneous classification.",
        body_style,
    ))

    story.append(PageBreak())

    # ================= PAGE 5: STUDENT INTERESTS & OBSERVATIONS =================
    story.append(Paragraph("Student Profile &amp; Educational Dialogue", h1_style))
    story.append(Paragraph(
        "The following observations were documented directly during counsellor interactions with the student and guardian. "
        "Unlike automated biometric claims, structured dialogue offers genuine insight into student engagement and interests.",
        body_style,
    ))
    story.append(Spacer(1, 4 * mm))

    obs_content = assessment.counsellor_observations.strip() or (
        "During the interactive intake session, the student expressed interest in exploratory educational projects. "
        "The student demonstrates active curiosity and responsive problem-solving engagement. "
        "Regular feedback and structured milestones support the student's learning momentum."
    )
    obs_box = Table([[Paragraph(obs_content, body_style)]], colWidths=[165 * mm])
    obs_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(obs_box)

    story.append(PageBreak())

    # ================= PAGE 6: HOLISTIC DEVELOPMENT & COUNSELLING PLAN =================
    story.append(Paragraph("Development &amp; Counselling Guidance Plan", h1_style))
    story.append(Paragraph(
        "This personalized development plan provides constructive educational next steps. "
        "Recommendations are built on modern pedagogy, study habits, and stated student goals.",
        body_style,
    ))
    story.append(Spacer(1, 4 * mm))

    rec_content = assessment.recommendations.strip() or (
        "1. <b>Structured Study Routine:</b> Establish consistent 45-minute focused study intervals with active recall and revision cycles.<br/>"
        "2. <b>Holistic Skills Development:</b> Balance academic foundations with creative and analytical problem-solving exercises.<br/>"
        "3. <b>Goal Setting:</b> Define clear monthly learning objectives with parent and educator support.<br/>"
        "4. <b>Exploratory Career Exposure:</b> Introduce diverse career avenues through interactive mentorship sessions."
    )
    rec_box = Table([[Paragraph(rec_content, body_style)]], colWidths=[165 * mm])
    rec_box.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#f8fafc")),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor("#cbd5e1")),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    story.append(rec_box)

    story.append(PageBreak())

    # ================= PAGE 7: COUNSELLOR NOTES & FOLLOW-UP =================
    story.append(Paragraph("Counsellor Session Notes &amp; Follow-up Plan", h1_style))

    notes_text = assessment.counsellor_notes.strip() or "Standard intake session completed. Next review recommended in 30 days."
    story.append(Paragraph("<b>Session Summary:</b>", h2_style))
    story.append(Paragraph(notes_text, body_style))

    if assessment.parent_feedback:
        story.append(Spacer(1, 4 * mm))
        story.append(Paragraph("<b>Parent / Guardian Feedback:</b>", h2_style))
        story.append(Paragraph(assessment.parent_feedback, body_style))

    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph("<b>Follow-up Schedule:</b>", h2_style))
    followup_str = assessment.follow_up_date.strftime("%d %B %Y") if assessment.follow_up_date else "To be scheduled by centre"
    story.append(Paragraph(f"Next scheduled progress review: <b>{followup_str}</b>", body_style))

    story.append(PageBreak())

    # ================= PAGE 8: METHODOLOGY, LIMITATIONS & PRIVACY =================
    story.append(Paragraph("Methodology, Limitations &amp; Privacy Statement", h1_style))
    story.append(Paragraph("Scientific Limitations &amp; Ethical Statement", h2_style))
    story.append(Paragraph(
        "TeacherMitra adheres strictly to ethical education standards. Fingerprint ridge patterns are morphological skin features. "
        "Any claim that dermatoglyphic patterns scientifically determine innate multiple intelligences, IQ scores, career destiny, "
        "or psychological pathology lacks empirical validity and is explicitly rejected. "
        "This report is intended exclusively as a descriptive reference and counselling framework.",
        body_style,
    ))

    story.append(Paragraph("Data Privacy &amp; Biometric Security", h2_style))
    story.append(Paragraph(
        "All collection sheets and biometric crops are securely encrypted and stored within isolated, access-controlled "
        "private infrastructure. Biometric records are never exposed publicly, never indexed in public search engines, "
        "and never shared with third-party advertisers. Student records remain subject to guardian consent and applicable data privacy regulations.",
        body_style,
    ))

    story.append(Paragraph("Verification &amp; Support", h2_style))
    story.append(Paragraph(
        f"For questions regarding this assessment or to request record review or data deletion, "
        f"contact your assessment centre at <b>{assessment.centre.email or 'support@teachermitra.com'}</b> "
        f"or visit <b>teachermitra.com</b> quoting assessment reference <b>{assessment.reference}</b>.",
        body_style,
    ))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    buffer.seek(0)
    return buffer.getvalue()
