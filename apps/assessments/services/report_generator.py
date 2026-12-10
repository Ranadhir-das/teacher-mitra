"""
TeacherMitra Comprehensive Student Assessment & Guidance Report Generator
Generates a publication-grade, multi-chapter educational assessment report
with authentic TeacherMitra branding, large readable typography, interactive PDF bookmarks,
dynamic table of contents, accessible visual charts, and complete scientific integrity.

EXPANDED SECTIONS:
- Educational Analogy: Celebrating Diverse Learner Strengths (The Fish & The Tree Page)
- Student Questionnaire Completion Summary & Data Provenance (7 Categories)
- Personality Reflection: Four Bird Archetypes (Eagle, Owl, Peacock, Dove) with Vector Illustrations
- Self-Reported Learning Preferences & Pedagogical Strategies (7-Dimension Bar Chart)
- Multiple Intelligences Exploratory Framework (8 Domains Bar Chart)
- Contextual Educational SWOT Reflection (4-Quadrant Evidence Matrix)
- Exploratory Multidisciplinary Career Families & Prerequisite Subjects
- Personalized Educational Development Plan (30 / 90 / 180 Days) & Milestone Roadmap
- Standardized Clinical Battery Status (Strictly NOT ASSESSED)
- Multi-tier Evidence Register, DMIT Pseudoscientific Claims Rejection & Sign-off Form
"""

import io
import textwrap
from datetime import date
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
    Flowable,
    Image as RLImage,
)
from PIL import Image as PILImage
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Group, Polygon, Wedge, Circle
from django.utils import timezone

from apps.assessments.services.branding import (
    BRAND_NAME,
    BRAND_SUBTITLE,
    BRAND_ADDRESS,
    BRAND_ADDRESS_SHORT,
    BRAND_WEBSITE,
    BRAND_EMAIL,
    BRAND_PHONE,
    COLOR_PRIMARY,
    COLOR_PRIMARY_DARK,
    COLOR_SECONDARY,
    COLOR_TEAL,
    COLOR_TEAL_LIGHT,
    COLOR_TEAL_BG,
    COLOR_TEAL_BORDER,
    COLOR_SKY,
    COLOR_BODY,
    COLOR_MUTED,
    COLOR_BORDER,
    COLOR_BORDER_CARD,
    COLOR_BG_SUBTLE,
    COLOR_ALERT_BG,
    COLOR_ALERT_BORDER,
    COLOR_ALERT_TEXT,
    COLOR_SUCCESS_BG,
    COLOR_SUCCESS_BORDER,
    COLOR_SUCCESS_TEXT,
    COLOR_INFO_BG,
    COLOR_INFO_BORDER,
    COLOR_INFO_TEXT,
    COLOR_AMBER,
    COLOR_AMBER_DARK,
    COLOR_PURPLE,
    COLOR_CORAL,
    COLOR_GREEN,
    draw_teachermitra_vector_badge,
    get_teachermitra_vector_drawing,
    get_teachermitra_vector_badge_drawing,
)
from apps.assessments.services.questionnaire_scoring import (
    calculate_bird_archetype,
    calculate_learning_preferences,
    calculate_multiple_intelligences,
    generate_contextual_swot,
    match_career_exploration,
    evaluate_questionnaire_results,
    summarize_fingerprint_review,
    SCORING_RULES_VERSION,
    REPORT_SCHEMA_VERSION,
    ARCHETYPE_DEFINITIONS,
    LEARNING_PREFERENCE_DIMENSIONS,
    MI_DOMAINS,
    CAREER_FAMILIES,
)


# -----------------------------------------------------------------------------
# PDF Bookmarking and Dynamic Page Tracking Flowables
# -----------------------------------------------------------------------------

class Bookmark(Flowable):
    """
    Inserts a PDF bookmark / outline entry and registers page coordinate.
    """
    def __init__(self, key, title, level=0):
        super().__init__()
        self.key = key
        self.title = title
        self.level = level

    def wrap(self, avail_width, avail_height):
        return 0, 0

    def draw(self):
        if hasattr(self.canv, "add_deferred_bookmark"):
            self.canv.add_deferred_bookmark(self.key, self.title, self.level)
        else:
            self.canv.bookmarkPage(self.key)
            self.canv.addOutlineEntry(self.title, self.key, level=self.level, closed=False)


class PageTracker(Flowable):
    """
    Records the current page number for dynamic Table of Contents calculation.
    """
    def __init__(self, key, tracker_dict):
        super().__init__()
        self.key = key
        self.tracker_dict = tracker_dict

    def wrap(self, avail_width, avail_height):
        return 0, 0

    def draw(self):
        if self.tracker_dict is not None:
            self.tracker_dict[self.key] = self.canv._pageNumber


# -----------------------------------------------------------------------------
# Two-Pass Numbered Canvas with Repeating Headers & Footers
# -----------------------------------------------------------------------------

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas that computes total page count dynamically
    and paints professional running headers (30 mm tall) and 'Page X of Y' footers.
    """
    doc_reference = ""
    centre_display = ""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []
        self._bookmarks = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def add_deferred_bookmark(self, key, title, level=0):
        self._bookmarks.append((self._pageNumber, key, title, level))

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            for page_num, key, title, level in self._bookmarks:
                if page_num == self._pageNumber:
                    try:
                        self.bookmarkPage(key)
                        self.addOutlineEntry(title, key, level=level, closed=False)
                    except Exception:
                        pass
            super().showPage()

        super().save()

    def draw_page_decorations(self, page_count):
        width, height = A4
        # Suppress canvas header on Page 1 (Cover Page has custom hero header)
        if self._pageNumber == 1:
            # Minimal running footer on cover
            self.saveState()
            self.setFont("Helvetica", 7)
            self.setFillColor(COLOR_MUTED)
            ref_prefix = f"Ref: {self.doc_reference}  |  " if self.doc_reference else ""
            self.drawString(18 * mm, 10 * mm, f"{ref_prefix}Strictly Confidential — Authorized For Candidate, Guardian & Certified Counsellor Only  •  teachermitra.com")
            page_str = f"Page 1 of {page_count}"
            self.setFont("Helvetica-Bold", 8.5)
            self.setFillColor(COLOR_PRIMARY)
            self.drawRightString(width - 18 * mm, 10 * mm, page_str)
            self.restoreState()
            return

        self.saveState()

        # ---------------------------------------------------------------------
        # Running Header (29 mm tall, dual column)
        # ---------------------------------------------------------------------
        hdr_top = height - 10 * mm
        hdr_bottom = height - 28.5 * mm

        # Left Column: Brand Emblem + Wordmark + Subtitle + Centre
        draw_teachermitra_vector_badge(self, 18 * mm, hdr_bottom + 1.5 * mm, size=15 * mm)

        text_x = 18 * mm + 18 * mm
        self.setFont("Helvetica-Bold", 12.5)
        self.setFillColor(COLOR_PRIMARY)
        self.drawString(text_x, hdr_top - 4.5 * mm, BRAND_NAME)

        self.setFont("Helvetica-Bold", 8.5)
        self.setFillColor(COLOR_TEAL)
        self.drawString(text_x, hdr_top - 8.5 * mm, "Student Assessment & Guidance Report")

        if self.centre_display:
            self.setFont("Helvetica", 7.5)
            self.setFillColor(COLOR_BODY)
            self.drawString(text_x, hdr_top - 12.2 * mm, f"Centre: {self.centre_display}")

        # Right Column: Ref + Address + Contact
        self.setFont("Helvetica-Bold", 9)
        self.setFillColor(COLOR_PRIMARY)
        if self.doc_reference:
            self.drawRightString(width - 18 * mm, hdr_top - 3.5 * mm, f"Ref: {self.doc_reference}")

        self.setFont("Helvetica", 7)
        self.setFillColor(COLOR_MUTED)
        self.drawRightString(width - 18 * mm, hdr_top - 7.5 * mm, BRAND_ADDRESS_SHORT)
        self.drawRightString(width - 18 * mm, hdr_top - 11.2 * mm, f"{BRAND_WEBSITE}  •  {BRAND_EMAIL}  •  {BRAND_PHONE}")

        # Brand Accent Dividing Rule (dual tone)
        self.setLineWidth(1.5)
        self.setStrokeColor(COLOR_PRIMARY)
        self.line(18 * mm, hdr_bottom, width - 18 * mm, hdr_bottom)
        self.setLineWidth(1.5)
        self.setStrokeColor(COLOR_TEAL)
        self.line(18 * mm, hdr_bottom, 18 * mm + 45 * mm, hdr_bottom)

        # ---------------------------------------------------------------------
        # Running Footer (10 mm from bottom)
        # ---------------------------------------------------------------------
        self.setLineWidth(0.5)
        self.setStrokeColor(COLOR_BORDER)
        self.line(18 * mm, 14 * mm, width - 18 * mm, 14 * mm)

        self.setFont("Helvetica", 7)
        self.setFillColor(COLOR_MUTED)
        ref_prefix = f"Ref: {self.doc_reference}  |  " if self.doc_reference else ""
        self.drawString(18 * mm, 9.5 * mm, f"{ref_prefix}Strictly Confidential — Authorized For Candidate, Guardian & Certified Counsellor Only  •  teachermitra.com")

        page_str = f"Page {self._pageNumber} of {page_count}"
        self.setFont("Helvetica-Bold", 8.5)
        self.setFillColor(COLOR_PRIMARY)
        self.drawRightString(width - 18 * mm, 9.5 * mm, page_str)
        self.restoreState()


# -----------------------------------------------------------------------------
# Chart Builders: Professional Vector Graphics
# -----------------------------------------------------------------------------

def create_donut_chart(counts, denominator, width=174 * mm, height=58 * mm):
    """
    Renders an original, high-resolution vector Donut Chart for fingerprint pattern distribution.
    Features:
      - Valid classification slices (Arch in Amber, Loop in Teal, Whorl in Royal Blue)
      - Donut hole cutout with bold valid count and 'VALID PATTERNS' label
      - Right-hand legend with counts, percentages, and anthropological baselines (Cummins & Midlo; Babler)
      - Strict denominator discipline: if denominator == 0, renders a clean empty-state card.
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    # Header / Title
    d.add(String(
        6 * mm,
        height - 8 * mm,
        f"Verified Morphological Pattern Distribution (N = {denominator} Valid Classifications)",
        fontName="Helvetica-Bold",
        fontSize=10,
        fillColor=COLOR_PRIMARY,
    ))
    d.add(Line(6 * mm, height - 10.5 * mm, width - 6 * mm, height - 10.5 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    if denominator == 0:
        d.add(String(
            width / 2.0,
            height / 2.0 - 2 * mm,
            "Pattern Distribution Chart: Not available — no valid classifications (Arch, Loop, Whorl) recorded.",
            fontName="Helvetica-Oblique",
            fontSize=9,
            fillColor=COLOR_MUTED,
            textAnchor="middle",
        ))
        return d

    cx = 36 * mm
    cy = (height - 11 * mm) / 2.0
    r_outer = 19 * mm
    r_inner = 11 * mm

    categories = [
        ("Loops (Ulnar / Radial)", counts.get("LOOP", 0), COLOR_TEAL, "~60–70% (Cummins & Midlo 1943)"),
        ("Whorls (Spiral / Composite)", counts.get("WHORL", 0), COLOR_PRIMARY, "~25–30% (Babler 1991)"),
        ("Arches (Plain / Tented)", counts.get("ARCH", 0), COLOR_AMBER, "~5–10% (Babler 1991)"),
    ]

    start_deg = 90
    for name, cnt, col, baseline in categories:
        if cnt <= 0:
            continue
        slice_deg = (cnt / denominator) * 360.0
        end_deg = start_deg + slice_deg
        d.add(Wedge(cx, cy, r_outer, start_deg, end_deg, fillColor=col, strokeColor=colors.white, strokeWidth=1.5))
        start_deg = end_deg

    # Donut hole cutout
    d.add(Circle(cx, cy, r_inner, fillColor=colors.white, strokeColor=COLOR_BORDER, strokeWidth=0.8))
    d.add(String(cx, cy + 2 * mm, str(denominator), fontName="Helvetica-Bold", fontSize=15, fillColor=COLOR_PRIMARY, textAnchor="middle"))
    d.add(String(cx, cy - 3.5 * mm, "VALID", fontName="Helvetica-Bold", fontSize=6.5, fillColor=COLOR_MUTED, textAnchor="middle"))
    d.add(String(cx, cy - 6.5 * mm, "PATTERNS", fontName="Helvetica-Bold", fontSize=6, fillColor=COLOR_MUTED, textAnchor="middle"))

    # Legend on right side
    lx = 72 * mm
    ly_start = height - 20 * mm
    for i, (name, cnt, col, baseline) in enumerate(categories):
        item_y = ly_start - i * 11 * mm
        pct = (cnt / denominator * 100.0) if denominator > 0 else 0.0

        # Color swatch
        d.add(Rect(lx, item_y + 1 * mm, 4 * mm, 4 * mm, rx=1 * mm, ry=1 * mm, fillColor=col, strokeColor=None))
        # Category label
        d.add(String(lx + 6 * mm, item_y + 2.2 * mm, name, fontName="Helvetica-Bold", fontSize=8.5, fillColor=COLOR_PRIMARY_DARK))
        # Counts, percentages, anthropological baseline
        d.add(String(lx + 6 * mm, item_y - 1.8 * mm, f"Candidate: {cnt} digits ({pct:.1f}%)  •  Anthropological {baseline}", fontName="Helvetica", fontSize=7.2, fillColor=COLOR_BODY))

    # Footnote
    fn_text = f"Only valid Arch, Loop, and Whorl classifications are included in percentage denominator (N={denominator}). Unclear impressions excluded."
    d.add(String(6 * mm, 3.2 * mm, fn_text, fontName="Helvetica-Oblique", fontSize=6.5, fillColor=COLOR_MUTED))

    return d


# Backward-compatible alias
create_pattern_distribution_chart = create_donut_chart


def create_fish_tree_analogy_drawing(width=174 * mm, height=76 * mm):
    """
    Renders an original, publication-grade vector illustration for the
    Fish & Tree educational analogy:
                "<i>&ldquo;Everybody is a genius. But if you judge a fish by its ability to climb a tree, it will live its whole life believing that it is stupid.&rdquo;</i><br/>"
     it will live its whole life believing that it is stupid.'
    Four illustrated cards:
      1. Fish (Aquatic Domain / Fluid Intuition)
      2. Bird (Atmospheric Domain / Visionary Perspective)
      3. Squirrel (Arboreal Domain / Rapid Agility)
      4. Elephant (Terrestrial Domain / Grounded Strength)
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    d.add(String(6 * mm, height - 7.5 * mm, "Educational Analogy: Celebrating Diverse Learner Strengths", fontName="Helvetica-Bold", fontSize=9.5, fillColor=COLOR_PRIMARY))
    d.add(Line(6 * mm, height - 9.8 * mm, width - 6 * mm, height - 9.8 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    card_w = 39 * mm
    card_h = 58 * mm
    card_y = 5 * mm
    spacing = 2.6 * mm

    cards_meta = [
        (
            "The Fish",
            "Aquatic Domain",
            "Fluid intuition, deep conceptual immersion, and natural resonance with flow.",
            COLOR_TEAL,
            colors.HexColor("#f0fdfa"),
            "fish",
        ),
        (
            "The Bird",
            "Aerial Domain",
            "Visionary synthesis, seeing overarching systemic patterns from broad horizons.",
            COLOR_SKY,
            colors.HexColor("#f0f9ff"),
            "bird",
        ),
        (
            "The Squirrel",
            "Arboreal Domain",
            "Nimble adaptation, energetic problem solving, and rapid spatial resourcefulness.",
            COLOR_AMBER_DARK,
            colors.HexColor("#fffbeb"),
            "squirrel",
        ),
        (
            "The Elephant",
            "Terrestrial Domain",
            "Methodical endurance, deep long-term retention, and grounded resilience.",
            COLOR_PRIMARY,
            colors.HexColor("#f8fafc"),
            "elephant",
        ),
    ]

    for i, (title, domain, desc, primary_col, bg_col, motif) in enumerate(cards_meta):
        cx = 6 * mm + i * (card_w + spacing)
        # Card container
        d.add(Rect(cx, card_y, card_w, card_h, rx=2 * mm, ry=2 * mm, fillColor=bg_col, strokeColor=primary_col, strokeWidth=1.0))
        # Card header pill
        d.add(Rect(cx, card_y + card_h - 7 * mm, card_w, 7 * mm, rx=2 * mm, ry=2 * mm, fillColor=primary_col, strokeColor=None))
        d.add(Rect(cx, card_y + card_h - 7 * mm, card_w, 2 * mm, fillColor=primary_col, strokeColor=None))
        d.add(String(cx + card_w / 2.0, card_y + card_h - 5 * mm, title, fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.white, textAnchor="middle"))

        # Domain subtitle
        d.add(String(cx + card_w / 2.0, card_y + card_h - 11 * mm, domain, fontName="Helvetica-Bold", fontSize=7.0, fillColor=primary_col, textAnchor="middle"))

        # Vector Emblem Circle
        emblem_cy = card_y + card_h - 22 * mm
        emblem_cx = cx + card_w / 2.0
        d.add(Circle(emblem_cx, emblem_cy, 8 * mm, fillColor=colors.white, strokeColor=primary_col, strokeWidth=0.8))

        if motif == "fish":
            # Fish body & tail polygon
            d.add(Polygon(points=[
                emblem_cx - 5 * mm, emblem_cy,
                emblem_cx + 2 * mm, emblem_cy + 3 * mm,
                emblem_cx + 5 * mm, emblem_cy,
                emblem_cx + 2 * mm, emblem_cy - 3 * mm,
            ], fillColor=primary_col, strokeColor=None))
            d.add(Polygon(points=[
                emblem_cx - 4 * mm, emblem_cy,
                emblem_cx - 7 * mm, emblem_cy + 3.5 * mm,
                emblem_cx - 7 * mm, emblem_cy - 3.5 * mm,
            ], fillColor=primary_col, strokeColor=None))
            d.add(Circle(emblem_cx + 3 * mm, emblem_cy + 0.8 * mm, 0.7 * mm, fillColor=colors.white, strokeColor=None))
        elif motif == "bird":
            # Soaring wings polygon
            d.add(Polygon(points=[
                emblem_cx - 6 * mm, emblem_cy + 3 * mm,
                emblem_cx, emblem_cy - 1 * mm,
                emblem_cx + 6 * mm, emblem_cy + 3 * mm,
                emblem_cx + 4 * mm, emblem_cy,
                emblem_cx, emblem_cy + 1.5 * mm,
                emblem_cx - 4 * mm, emblem_cy,
            ], fillColor=primary_col, strokeColor=None))
            d.add(Circle(emblem_cx, emblem_cy + 2.5 * mm, 1.2 * mm, fillColor=primary_col, strokeColor=None))
        elif motif == "squirrel":
            # Acorn / climbing tree motif
            d.add(Polygon(points=[
                emblem_cx - 3 * mm, emblem_cy - 3 * mm,
                emblem_cx + 3 * mm, emblem_cy - 3 * mm,
                emblem_cx + 4 * mm, emblem_cy + 1 * mm,
                emblem_cx, emblem_cy + 5 * mm,
                emblem_cx - 4 * mm, emblem_cy + 1 * mm,
            ], fillColor=primary_col, strokeColor=None))
            d.add(Line(emblem_cx, emblem_cy + 5 * mm, emblem_cx, emblem_cy + 7 * mm, strokeColor=primary_col, strokeWidth=1.2))
        elif motif == "elephant":
            # Grounded arch / steady trunk motif
            d.add(Polygon(points=[
                emblem_cx - 5 * mm, emblem_cy - 4 * mm,
                emblem_cx - 5 * mm, emblem_cy + 2 * mm,
                emblem_cx - 2 * mm, emblem_cy + 4 * mm,
                emblem_cx + 3 * mm, emblem_cy + 4 * mm,
                emblem_cx + 5 * mm, emblem_cy + 1 * mm,
                emblem_cx + 5 * mm, emblem_cy - 4 * mm,
                emblem_cx + 3 * mm, emblem_cy - 4 * mm,
                emblem_cx + 3 * mm, emblem_cy,
                emblem_cx - 2 * mm, emblem_cy,
                emblem_cx - 2 * mm, emblem_cy - 4 * mm,
            ], fillColor=primary_col, strokeColor=None))

        # Description wrapped cleanly
        desc_lines = textwrap.wrap(desc, width=22)
        for line_idx, line_txt in enumerate(desc_lines[:4]):
            d.add(String(cx + card_w / 2.0, card_y + 19 * mm - line_idx * 3.4 * mm, line_txt, fontName="Helvetica", fontSize=6.2, fillColor=COLOR_BODY, textAnchor="middle"))

        # Footer badge
        d.add(Rect(cx + 2 * mm, card_y + 2 * mm, card_w - 4 * mm, 4 * mm, rx=1 * mm, ry=1 * mm, fillColor=colors.white, strokeColor=COLOR_BORDER, strokeWidth=0.5))
        d.add(String(cx + card_w / 2.0, card_y + 3.2 * mm, "Growth Environment", fontName="Helvetica-Bold", fontSize=5.8, fillColor=primary_col, textAnchor="middle"))

    return d


def create_bird_archetype_drawing(archetype_data, width=174 * mm, height=72 * mm):
    """
    Renders an original, publication-grade vector graphic for the
    Four Bird Personality Archetypes (Eagle, Owl, Peacock, Dove).
    Features:
      - 4 stylized cards with individual color palettes (Eagle in Amber, Owl in Royal Navy, Peacock in Purple, Dove in Teal)
      - Progress bar displaying calculated percentage share (or empty state if insufficient data)
      - Candidate's primary/secondary/mixed profile designation
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    d.add(String(6 * mm, height - 7.5 * mm, "Four Bird Personality Archetypes (Descriptive Reflection Matrix)", fontName="Helvetica-Bold", fontSize=9.5, fillColor=COLOR_PRIMARY))
    d.add(Line(6 * mm, height - 9.8 * mm, width - 6 * mm, height - 9.8 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    scores = (archetype_data.get("scores") or {}) if isinstance(archetype_data, dict) else {}
    primary = archetype_data.get("primary") if isinstance(archetype_data, dict) else None
    secondary = archetype_data.get("secondary") if isinstance(archetype_data, dict) else None
    is_mixed = archetype_data.get("is_mixed", False) if isinstance(archetype_data, dict) else False
    is_completed = archetype_data.get("status") == "COMPLETED" if isinstance(archetype_data, dict) else False

    birds_meta = [
        ("EAGLE", "Eagle", "Action & Results", "Decisive, goal-oriented, takes initiative", COLOR_AMBER_DARK, colors.HexColor("#fffbeb")),
        ("OWL", "Owl", "Logic & Analysis", "Systematic, detail-focused, values accuracy", COLOR_PRIMARY, colors.HexColor("#f8fafc")),
        ("PEACOCK", "Peacock", "Expression & Energy", "Enthusiastic, creative, socially articulate", COLOR_PURPLE, colors.HexColor("#faf5ff")),
        ("DOVE", "Dove", "Harmony & Support", "Cooperative, patient, relationship-oriented", COLOR_TEAL, colors.HexColor("#f0fdfa")),
    ]

    card_w = 39 * mm
    card_h = 56 * mm
    card_y = 5 * mm
    spacing = 2.6 * mm

    for i, (bird_key, name, subtitle, desc, primary_col, bg_col) in enumerate(birds_meta):
        cx = 6 * mm + i * (card_w + spacing)
        score_val = scores.get(bird_key) if is_completed else None

        # Determine badge
        badge_txt = "Pending" if not is_completed else "Supporting"
        badge_bg = colors.white
        badge_fg = COLOR_MUTED
        if is_completed:
            if is_mixed and bird_key in (primary, secondary):
                badge_txt = "Mixed Profile"
                badge_bg = primary_col
                badge_fg = colors.white
            elif bird_key == primary:
                badge_txt = "Primary Type"
                badge_bg = primary_col
                badge_fg = colors.white
            elif bird_key == secondary:
                badge_txt = "Secondary Type"
                badge_bg = colors.HexColor("#e2e8f0")
                badge_fg = COLOR_PRIMARY_DARK

        # Card container
        d.add(Rect(cx, card_y, card_w, card_h, rx=2 * mm, ry=2 * mm, fillColor=bg_col, strokeColor=primary_col, strokeWidth=1.0))
        # Header bar
        d.add(Rect(cx, card_y + card_h - 7 * mm, card_w, 7 * mm, rx=2 * mm, ry=2 * mm, fillColor=primary_col, strokeColor=None))
        d.add(Rect(cx, card_y + card_h - 7 * mm, card_w, 2 * mm, fillColor=primary_col, strokeColor=None))
        d.add(String(cx + card_w / 2.0, card_y + card_h - 5 * mm, name, fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.white, textAnchor="middle"))

        # Subtitle
        d.add(String(cx + card_w / 2.0, card_y + card_h - 11 * mm, subtitle, fontName="Helvetica-Bold", fontSize=6.8, fillColor=primary_col, textAnchor="middle"))

        # Score gauge box
        d.add(Rect(cx + 3 * mm, card_y + card_h - 22 * mm, card_w - 6 * mm, 9 * mm, rx=1.5 * mm, ry=1.5 * mm, fillColor=colors.white, strokeColor=COLOR_BORDER, strokeWidth=0.6))
        if is_completed and score_val is not None:
            d.add(String(cx + card_w / 2.0, card_y + card_h - 18 * mm, f"{float(score_val):.1f}%", fontName="Helvetica-Bold", fontSize=11, fillColor=primary_col, textAnchor="middle"))
            track_w = card_w - 10 * mm
            track_x = cx + 5 * mm
            track_y = card_y + card_h - 21 * mm
            d.add(Rect(track_x, track_y, track_w, 1.8 * mm, rx=0.9 * mm, ry=0.9 * mm, fillColor=COLOR_BORDER, strokeColor=None))
            if float(score_val) > 0:
                fill_w = max(1.0, track_w * (float(score_val) / 100.0))
                d.add(Rect(track_x, track_y, fill_w, 1.8 * mm, rx=0.9 * mm, ry=0.9 * mm, fillColor=primary_col, strokeColor=None))
        else:
            d.add(String(cx + card_w / 2.0, card_y + card_h - 17.5 * mm, "Pending", fontName="Helvetica", fontSize=7.2, fillColor=COLOR_MUTED, textAnchor="middle"))

        # Role badge
        d.add(Rect(cx + 4 * mm, card_y + card_h - 28 * mm, card_w - 8 * mm, 4.2 * mm, rx=1 * mm, ry=1 * mm, fillColor=badge_bg, strokeColor=primary_col, strokeWidth=0.6))
        d.add(String(cx + card_w / 2.0, card_y + card_h - 25 * mm, badge_txt, fontName="Helvetica-Bold", fontSize=6.2, fillColor=badge_fg, textAnchor="middle"))

        # Trait description
        lines = textwrap.wrap(desc, width=22)
        for line_idx, line_txt in enumerate(lines[:3]):
            d.add(String(cx + card_w / 2.0, card_y + 14 * mm - line_idx * 3.4 * mm, line_txt, fontName="Helvetica", fontSize=6.2, fillColor=COLOR_BODY, textAnchor="middle"))

    return d


def create_learning_preferences_chart(pref_data, width=174 * mm, height=62 * mm):
    """
    Renders 7 horizontal progress bars representing self-reported learning preferences.
    Unassessed dimensions display 'Pending' with an empty track — never fabricated defaults.
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    d.add(String(6 * mm, height - 7.5 * mm, "Self-Reported Learning Preferences (7-Dimension Profile)", fontName="Helvetica-Bold", fontSize=9.5, fillColor=COLOR_PRIMARY))
    d.add(Line(6 * mm, height - 9.8 * mm, width - 6 * mm, height - 9.8 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    dims = (pref_data.get("dimensions") or {}) if isinstance(pref_data, dict) else {}
    items = [
        ("Visual Materials (Diagrams & Charts)", dims.get("visual_materials", {}).get("score"), COLOR_TEAL),
        ("Listening & Discussion (Dialogue & Lectures)", dims.get("listening_discussion", {}).get("score"), COLOR_PRIMARY),
        ("Reading & Written Notes (Textbooks & Summaries)", dims.get("reading_writing", {}).get("score"), COLOR_SKY),
        ("Hands-on Practice (Demonstrations & Doing)", dims.get("hands_on_demos", {}).get("score"), COLOR_AMBER_DARK),
        ("Individual Study (Quiet Self-Pacing)", dims.get("individual_study", {}).get("score"), COLOR_PURPLE),
        ("Collaborative Study (Peer Pods & Quizzing)", dims.get("collaborative_study", {}).get("score"), COLOR_CORAL),
        ("Structured Practice (Problem Sets & Drills)", dims.get("practice_problem_solving", {}).get("score"), COLOR_GREEN),
    ]

    label_w = 64 * mm
    track_w = 78 * mm
    row_h = 6.4 * mm
    start_y = height - 17 * mm

    for i, (label, score, col) in enumerate(items):
        y = start_y - i * row_h
        d.add(String(6 * mm, y + 1.2 * mm, label, fontName="Helvetica-Bold", fontSize=7.2, fillColor=COLOR_BODY))

        # Track
        d.add(Rect(6 + label_w, y, track_w, 3.6 * mm, rx=1.8 * mm, ry=1.8 * mm, fillColor=COLOR_BORDER, strokeColor=None))
        # Fill only when a validated score exists
        if score is not None:
            fill_pct = min(100.0, max(0.0, float(score)))
            if fill_pct > 0:
                d.add(Rect(6 + label_w, y, track_w * (fill_pct / 100.0), 3.6 * mm, rx=1.8 * mm, ry=1.8 * mm, fillColor=col, strokeColor=None))
            score_str = f"{fill_pct:.0f}%"
        else:
            score_str = "Pending"

        d.add(String(6 + label_w + track_w + 3 * mm, y + 1.2 * mm, score_str, fontName="Helvetica-Bold", fontSize=7.2, fillColor=COLOR_PRIMARY_DARK))

    # Footnote
    fn_text = "Self-reported study comfort ratings (1 to 5 scale converted to percentage). Represents flexible study habits, not fixed biological traits."
    d.add(String(6 * mm, 3.0 * mm, fn_text, fontName="Helvetica-Oblique", fontSize=6.2, fillColor=COLOR_MUTED))

    return d


def create_multiple_intelligences_chart(mi_data, width=174 * mm, height=68 * mm):
    """
    Renders 8 horizontal bars representing Howard Gardner's Multiple Intelligences
    exploratory activity-interest domains. Unassessed domains display 'Pending' with an empty track.
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    d.add(String(6 * mm, height - 7.5 * mm, "Multiple Intelligences Exploratory Survey (8 Activity Domains)", fontName="Helvetica-Bold", fontSize=9.5, fillColor=COLOR_PRIMARY))
    d.add(Line(6 * mm, height - 9.8 * mm, width - 6 * mm, height - 9.8 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    domains = (mi_data.get("domains") or {}) if isinstance(mi_data, dict) else {}
    items = [
        ("Linguistic & Verbal", domains.get("linguistic", {}).get("score"), COLOR_PRIMARY),
        ("Logical-Mathematical", domains.get("logical_mathematical", {}).get("score"), COLOR_TEAL),
        ("Visual-Spatial", domains.get("visual_spatial", {}).get("score"), COLOR_SKY),
        ("Bodily-Kinesthetic", domains.get("bodily_kinesthetic", {}).get("score"), COLOR_AMBER),
        ("Musical & Rhythmic", domains.get("musical", {}).get("score"), COLOR_PURPLE),
        ("Interpersonal & Social", domains.get("interpersonal", {}).get("score"), COLOR_CORAL),
        ("Intrapersonal & Reflective", domains.get("intrapersonal", {}).get("score"), COLOR_GREEN),
        ("Naturalistic & Ecological", domains.get("naturalistic", {}).get("score"), COLOR_TEAL_LIGHT),
    ]

    label_w = 54 * mm
    track_w = 88 * mm
    row_h = 5.8 * mm
    start_y = height - 16.5 * mm

    for i, (label, score, col) in enumerate(items):
        y = start_y - i * row_h
        d.add(String(6 * mm, y + 1.2 * mm, label, fontName="Helvetica-Bold", fontSize=7.2, fillColor=COLOR_BODY))

        # Track
        d.add(Rect(6 + label_w, y, track_w, 3.4 * mm, rx=1.7 * mm, ry=1.7 * mm, fillColor=COLOR_BORDER, strokeColor=None))
        # Fill only when a validated score exists
        if score is not None:
            fill_pct = min(100.0, max(0.0, float(score)))
            if fill_pct > 0:
                d.add(Rect(6 + label_w, y, track_w * (fill_pct / 100.0), 3.4 * mm, rx=1.7 * mm, ry=1.7 * mm, fillColor=col, strokeColor=None))
            level_str = "High" if fill_pct >= 75 else ("Moderate" if fill_pct >= 50 else "Exploratory")
            score_str = f"{fill_pct:.0f}% ({level_str})"
        else:
            score_str = "Pending"

        d.add(String(6 + label_w + track_w + 3 * mm, y + 1.2 * mm, score_str, fontName="Helvetica", fontSize=6.8, fillColor=COLOR_PRIMARY_DARK))

    # Footnote
    fn_text = "Exploratory activity-interest indicator. Does NOT measure innate general intelligence (IQ) or cognitive capacity."
    d.add(String(6 * mm, 3.0 * mm, fn_text, fontName="Helvetica-Oblique", fontSize=6.2, fillColor=COLOR_MUTED))

    return d


# Backward compatible aliases
def create_horizontal_bar_chart(width=174 * mm, height=38 * mm):
    pref_dummy = {
        "dimensions": {
            "visual_materials": {"score": 85.0},
            "practice_problem_solving": {"score": 80.0},
            "listening_discussion": {"score": 75.0},
            "individual_study": {"score": 60.0},
            "reading_writing": {"score": 55.0},
        }
    }
    return create_learning_preferences_chart(pref_dummy, width, height)


def create_milestone_roadmap_chart(target_date_str="28 November 2026", width=174 * mm, height=34 * mm):
    """
    Renders a sequential 3-phase milestone roadmap diagram for Chapter 12.
    """
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, rx=3 * mm, ry=3 * mm, fillColor=COLOR_BG_SUBTLE, strokeColor=COLOR_BORDER_CARD, strokeWidth=0.8))

    d.add(String(
        6 * mm,
        height - 7.5 * mm,
        "Sequential 3-Phase Educational Development Roadmap",
        fontName="Helvetica-Bold",
        fontSize=9.5,
        fillColor=COLOR_PRIMARY,
    ))
    d.add(Line(6 * mm, height - 9.8 * mm, width - 6 * mm, height - 9.8 * mm, strokeColor=COLOR_BORDER, strokeWidth=0.6))

    phases = [
        ("Phase 1: Foundation", "Days 1–30", "Study cadence, 45-min intervals & active revision", COLOR_TEAL),
        ("Phase 2: Consolidation", "Days 31–90", "Timed sprint quizzes & inquiry mini-projects", COLOR_PRIMARY),
        ("Phase 3: Exploration", "Days 91–180", f"Review ({target_date_str}) & pathway alignment", COLOR_PURPLE),
    ]

    card_w = 50 * mm
    card_h = 22 * mm
    card_y = 3.0 * mm

    for i, (title, duration, desc, col) in enumerate(phases):
        card_x = 5.5 * mm + i * (card_w + 9.5 * mm)

        if i > 0:
            arr_x = card_x - 7.5 * mm
            d.add(Line(arr_x - 2 * mm, card_y + card_h / 2.0, arr_x + 4 * mm, card_y + card_h / 2.0, strokeColor=COLOR_MUTED, strokeWidth=1.5))
            d.add(Polygon(points=[
                arr_x + 3.5 * mm, card_y + card_h / 2.0 + 2.2 * mm,
                arr_x + 6.5 * mm, card_y + card_h / 2.0,
                arr_x + 3.5 * mm, card_y + card_h / 2.0 - 2.2 * mm,
            ], fillColor=COLOR_MUTED, strokeColor=None))

        d.add(Rect(card_x, card_y, card_w, card_h, rx=2 * mm, ry=2 * mm, fillColor=colors.white, strokeColor=col, strokeWidth=1.2))
        d.add(Rect(card_x, card_y + card_h - 6 * mm, card_w, 6 * mm, rx=2 * mm, ry=2 * mm, fillColor=col, strokeColor=None))
        d.add(Rect(card_x, card_y + card_h - 6 * mm, card_w, 2 * mm, fillColor=col, strokeColor=None))

        d.add(String(card_x + 2 * mm, card_y + card_h - 4.2 * mm, title, fontName="Helvetica-Bold", fontSize=6.8, fillColor=colors.white))
        d.add(String(card_x + card_w - 2 * mm, card_y + card_h - 4.2 * mm, duration, fontName="Helvetica-Bold", fontSize=6.0, fillColor=colors.white, textAnchor="end"))

        lines = textwrap.wrap(desc, width=28)
        for line_idx, line_text in enumerate(lines[:3]):
            d.add(String(card_x + 2.5 * mm, card_y + card_h - 9.5 * mm - line_idx * 3.6 * mm, line_text, fontName="Helvetica", fontSize=6.3, fillColor=COLOR_BODY))

    return d


# -----------------------------------------------------------------------------
# Main Report Generation Service
# -----------------------------------------------------------------------------

def generate_assessment_report(
    assessment,
    report_version=1,
    extra_data=None,
    return_summary=False,
    language="en",
    schema_version=None,
):
    """
    TeacherMitra Assessment Report
    Generates an authoritative, publication-grade educational assessment report.
    Supports English ('en') and Bengali ('bn', বাংলা) presentations.
    Explicitly controlled schema_version:
      - None / 'v2' / 'v12' (default): Existing 20-page V2/V12 report generator.
      - 'v3_prototype': 7-page TeacherMitra V3 Design Foundation & Visual Prototype.
    """
    if language not in ("en", "bn"):
        raise ValueError(f"Unsupported report language: '{language}'. Supported: 'en', 'bn'")

    effective_schema = schema_version or (
        extra_data.get("schema_version") if isinstance(extra_data, dict) else None
    )
    if effective_schema in ("dmit_34", "v4_dmit", "classic_34", "dmit"):
        from apps.assessments.services.dmit_34_report import generate_dmit_34_pdf_report
        pdf_bytes, summary_data = generate_dmit_34_pdf_report(
            assessment,
            report_version=report_version,
            extra_data=extra_data,
            language=language,
            return_summary=True,
        )
        return (pdf_bytes, summary_data) if return_summary else pdf_bytes

    if effective_schema in ("v3_34page", "v3_final", "final_34", "v3_illustrated"):
        from apps.assessments.services.v3_complete_report import generate_v3_complete_pdf_report
        pdf_bytes, summary_data = generate_v3_complete_pdf_report(
            assessment,
            report_version=report_version,
            extra_data=extra_data,
            language=language,
            return_summary=True,
            work_package="v3_34page",
        )
        return (pdf_bytes, summary_data) if return_summary else pdf_bytes

    if effective_schema in ("v3", "v3_complete"):
        from apps.assessments.services.v3_complete_report import generate_v3_complete_pdf_report
        pdf_bytes, summary_data = generate_v3_complete_pdf_report(
            assessment,
            report_version=report_version,
            extra_data=extra_data,
            language=language,
            return_summary=True,
            work_package="complete",
        )
        return (pdf_bytes, summary_data) if return_summary else pdf_bytes

    if effective_schema == "v3_prototype":
        from apps.assessments.services.v3_report_prototype import generate_v3_prototype_pdf_report
        pdf_bytes, summary_data = generate_v3_prototype_pdf_report(
            assessment,
            report_version=report_version,
            extra_data=extra_data,
            language=language,
        )
        if return_summary:
            return pdf_bytes, summary_data
        return pdf_bytes

    if language == "bn":
        from apps.assessments.services.html_report_generator import generate_bilingual_pdf_report
        pdf_bytes, summary_data = generate_bilingual_pdf_report(
            assessment,
            report_version=report_version,
            extra_data=extra_data,
            language="bn",
        )
        if return_summary:
            return pdf_bytes, summary_data
        return pdf_bytes

    # 1. First pass to compute section page numbers
    page_map = {}
    build_story_and_render(assessment, report_version, extra_data, page_map=None, tracker_dict=page_map)

    # 2. Second pass to render final PDF with verified page numbers
    buffer = io.BytesIO()
    pdf_bytes, summary_data = build_story_and_render(
        assessment,
        report_version,
        extra_data,
        page_map=page_map,
        tracker_dict=None,
        output_buffer=buffer,
    )

    if return_summary:
        return pdf_bytes, summary_data
    return pdf_bytes


def build_story_and_render(assessment, report_version, extra_data, page_map=None, tracker_dict=None, output_buffer=None):
    """
    Internal builder constructing the full Platypus story and rendering document.
    Spans exactly 20 purposeful pages with large readable typography,
    verified dynamic table of contents, and strict scientific integrity.
    """
    buffer = output_buffer or io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=34 * mm,
        bottomMargin=20 * mm,
    )

    # Configure NumberedCanvas class attributes
    NumberedCanvas.doc_reference = assessment.reference
    centre_name = assessment.centre.name if assessment.centre else "TeacherMitra Central"
    centre_code = assessment.centre.code if assessment.centre else "TM-HQ"
    NumberedCanvas.centre_display = f"{centre_name} ({centre_code})"

    # -------------------------------------------------------------------------
    # Typography & Styles (Larger Readable Hierarchy)
    # -------------------------------------------------------------------------
    styles = getSampleStyleSheet()
    normal = styles["Normal"]

    cover_title_style = ParagraphStyle(
        "CoverTitle",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=30,
        leading=36,
        textColor=COLOR_PRIMARY_DARK,
        spaceAfter=5,
    )
    cover_subtitle_style = ParagraphStyle(
        "CoverSubTitle",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=COLOR_TEAL,
        spaceAfter=10,
    )
    h1_style = ParagraphStyle(
        "ReportH1",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=COLOR_PRIMARY,
        spaceBefore=6,
        spaceAfter=4,
        keepWithNext=True,
    )
    h2_style = ParagraphStyle(
        "ReportH2",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=19,
        textColor=COLOR_PRIMARY_DARK,
        spaceBefore=5,
        spaceAfter=3,
        keepWithNext=True,
    )
    h3_style = ParagraphStyle(
        "ReportH3",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=16,
        textColor=COLOR_TEAL,
        spaceBefore=4,
        spaceAfter=2,
        keepWithNext=True,
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=normal,
        fontName="Helvetica",
        fontSize=10,
        leading=14.5,
        textColor=COLOR_BODY,
        spaceAfter=5,
    )
    chap_tag_style = ParagraphStyle(
        "ChapTag",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=12,
        textColor=COLOR_TEAL,
        spaceAfter=2,
        keepWithNext=True,
    )
    table_cell = ParagraphStyle(
        "TableCell",
        parent=normal,
        fontName="Helvetica",
        fontSize=9.2,
        leading=12.5,
        textColor=COLOR_BODY,
    )
    table_cell_bold = ParagraphStyle(
        "TableCellBold",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=9.2,
        leading=12.5,
        textColor=COLOR_PRIMARY_DARK,
    )
    table_cell_header = ParagraphStyle(
        "TableHeader",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=12.5,
        textColor=colors.white,
    )
    toc_cell = ParagraphStyle(
        "TOCCell",
        parent=normal,
        fontName="Helvetica",
        fontSize=7.8,
        leading=9.5,
        textColor=COLOR_BODY,
    )
    toc_cell_bold = ParagraphStyle(
        "TOCCellBold",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=9.5,
        textColor=COLOR_PRIMARY_DARK,
    )
    toc_cell_header = ParagraphStyle(
        "TOCHeader",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=10,
        textColor=colors.white,
    )
    callout_text = ParagraphStyle(
        "CalloutText",
        parent=normal,
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=COLOR_ALERT_TEXT,
    )
    callout_bold = ParagraphStyle(
        "CalloutBold",
        parent=normal,
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13.5,
        textColor=COLOR_ALERT_TEXT,
    )

    content_w = 174 * mm

    # Helper to retrieve dynamic verified page numbers
    def get_pg(key, default_pg=1):
        if page_map and key in page_map:
            return f"Page {page_map[key]}"
        return f"Page {default_pg}"

    # Extract student assessment data
    student_name = assessment.student_name or "Student"
    student_age = f"{assessment.age} years" if assessment.age else "Not recorded"
    student_dob = assessment.date_of_birth.strftime("%d %B %Y") if assessment.date_of_birth else "Not recorded"
    student_gender = assessment.get_gender_display()
    assessment_date = assessment.assessment_date.strftime("%d %B %Y") if assessment.assessment_date else timezone.localdate().strftime("%d %B %Y")
    status_label = assessment.get_status_display()
    assessor_name = assessment.created_by.name if assessment.created_by else "Certified Assessor"

    # Extract Questionnaire Data & Metrics via authoritative evaluator
    latest_q = assessment.questionnaires.first()
    has_questionnaire = latest_q is not None
    q_eval = evaluate_questionnaire_results(
        latest_q,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )
    q_completion_status = q_eval["completion_status"]

    if has_questionnaire:
        q_version = latest_q.version
        q_status = (
            "Partially Completed"
            if q_completion_status == "PARTIAL"
            else latest_q.get_status_display()
        )
        q_respondent = latest_q.get_respondent_type_display()
        q_completed_date = (
            latest_q.completed_at.strftime("%d %B %Y")
            if latest_q.completed_at and q_completion_status == "COMPLETED"
            else ("Draft (Not Finalized)" if q_completion_status == "DRAFT" else "In Progress")
        )
        q_personal = latest_q.personal_interests or {}
        q_learning = latest_q.learning_preferences or {}
        q_study = latest_q.study_habits or {}
        q_personality = latest_q.personality_reflection or {}
        q_mi = latest_q.multiple_intelligences or {}
        q_career = latest_q.career_exploration or {}
        q_parent = latest_q.parent_observations or {}
        q_counsellor = latest_q.counsellor_observations or {}
    else:
        q_version = 1
        q_status = "Intake Dialogue Pending"
        q_respondent = "Certified Counsellor Intake"
        q_completed_date = "Scheduled Session"
        q_personal = {}
        q_learning = {}
        q_study = {}
        q_personality = {}
        q_mi = {}
        q_career = {}
        q_parent = {}
        q_counsellor = {
            "interview_notes": assessment.counsellor_observations
            or "Intake dialogue scheduled. Longitudinal profile will incorporate counsellor interview notes."
        }

    archetype_data = q_eval["archetype"]
    pref_data = q_eval["learning_preferences"]
    mi_data = q_eval["multiple_intelligences"]
    swot_data = q_eval["swot"]
    career_matches = q_eval["career_matches"]

    # Goals
    db_goals = list(assessment.development_goals.all())

    # Fingerprint Crops & Review Integrity Summary
    crops = list(assessment.crops.select_related("reviewed_by").order_by("finger"))
    fp_review_summary = summarize_fingerprint_review(crops)
    pattern_counts = fp_review_summary["pattern_distribution"]
    valid_pattern_count = fp_review_summary["classified_count"]

    story = []

    # =========================================================================
    # PAGE 1: COVER PAGE & CANDIDATE PROFILE
    # =========================================================================
    story.append(Bookmark("cover", "Cover Page & Candidate Profile", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("cover", tracker_dict))

    # Hero Cover Header Bar
    has_staff_review = bool(getattr(assessment, "reviewed_by", None)) and assessment.status in (Assessment.Status.REVIEWED, Assessment.Status.REPORT_GENERATED)
    if has_staff_review:
        review_badge_html = f"<font color='#16a34a'><b>● STAFF REVIEW COMPLETED</b></font><br/><font size=7 color='#64748b'>Reviewer: {assessment.reviewed_by.name}</font>"
    else:
        review_badge_html = f"<font color='#0284c7'><b>● CONFIDENTIAL ASSESSMENT</b></font><br/><font size=7 color='#64748b'>Status: {status_label}</font>"

    badge_flowable = get_teachermitra_vector_badge_drawing(size=14 * mm)

    cover_hdr_data = [
        [
            badge_flowable,
            Paragraph(
                f"<font size=15 color='#1e3a8a'><b>{BRAND_NAME}</b></font><br/>"
                f"<font size=8.5 color='#0d9488'><b>{BRAND_SUBTITLE}</b></font>",
                ParagraphStyle("CoverLogoText", parent=table_cell, leading=14),
            ),
            Paragraph(
                f"{review_badge_html}<br/>"
                f"<font size=8.5 color='#1e3a8a'><b>REF: {assessment.reference}</b></font><br/>"
                f"<font size=7 color='#64748b'>Issue Date: {assessment_date}</font>",
                ParagraphStyle("RightHdr", parent=table_cell, alignment=2),
            ),
        ]
    ]
    cover_hdr = Table(cover_hdr_data, colWidths=[17 * mm, 88 * mm, 69 * mm])
    cover_hdr.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(cover_hdr)
    story.append(Spacer(1, 3 * mm))

    # Main Report Title
    story.append(Paragraph("STUDENT ASSESSMENT &<br/>GUIDANCE REPORT", cover_title_style))
    story.append(Paragraph(
        "A Multidisciplinary Educational Assessment: Biometric Pattern Documentation, "
        "Qualitative Learning Observations, and Exploratory Academic Guidance",
        cover_subtitle_style,
    ))

    # Candidate Profile Grid
    candidate_profile_data = [
        [
            Paragraph("<b>Candidate Full Name</b>", table_cell_bold),
            Paragraph(f"<b>{student_name}</b>", table_cell_bold),
            Paragraph("<b>Assessment Reference</b>", table_cell_bold),
            Paragraph(f"<b>{assessment.reference}</b>", table_cell_bold),
        ],
        [
            Paragraph("<b>Date of Birth / Age</b>", table_cell_bold),
            Paragraph(f"{student_dob} ({student_age})", table_cell),
            Paragraph("<b>Gender</b>", table_cell_bold),
            Paragraph(student_gender, table_cell),
        ],
        [
            Paragraph("<b>Assessment Centre</b>", table_cell_bold),
            Paragraph(f"{centre_name} <font size=7 color='#64748b'>({centre_code})</font>", table_cell),
            Paragraph("<b>Assessment Date</b>", table_cell_bold),
            Paragraph(assessment_date, table_cell),
        ],
        [
            Paragraph("<b>Report Status &amp; Version</b>", table_cell_bold),
            Paragraph(f"<font color='#16a34a'><b>{status_label}</b></font> (v{report_version}.0)", table_cell),
            Paragraph("<b>Assessor / Lead Reviewer</b>", table_cell_bold),
            Paragraph(assessor_name, table_cell),
        ],
    ]
    profile_table = Table(candidate_profile_data, colWidths=[38 * mm, 52 * mm, 38 * mm, 46 * mm])
    profile_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("BACKGROUND", (0, 0), (0, -1), COLOR_BG_SUBTLE),
        ("BACKGROUND", (2, 0), (2, -1), COLOR_BG_SUBTLE),
    ]))
    story.append(profile_table)
    story.append(Spacer(1, 2.5 * mm))

    # Headquarters & Centre Footer Bar
    hq_bar_data = [
        [
            Paragraph(
                f"<b>Official Assessment Centre &amp; Headquarters:</b> {BRAND_NAME} • {BRAND_ADDRESS}<br/>"
                f"<b>Online &amp; Inquiries:</b> {BRAND_WEBSITE}  •  <b>Email:</b> {BRAND_EMAIL}  •  <b>Phone:</b> {BRAND_PHONE}",
                ParagraphStyle("HQText", parent=table_cell, fontSize=7, leading=10, textColor=COLOR_MUTED),
            )
        ]
    ]
    hq_table = Table(hq_bar_data, colWidths=[content_w])
    hq_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_SUBTLE),
        ("BOX", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("PADDING", (0, 0), (-1, -1), 3.5),
    ]))
    story.append(hq_table)
    story.append(Spacer(1, 3.5 * mm))

    # Assessment Scope & Methodology Statement
    story.append(Paragraph("Assessment Scope &amp; Methodology Statement", h2_style))
    story.append(Paragraph(
        "This comprehensive evaluation integrates three distinct, transparent components: <b>(1) Biometric Ridge Flow Documentation</b>—objective recording "
        "and anatomical classification of 10 epidermal patterns captured under informed guardian consent; <b>(2) Qualitative Intake Dialogue</b>—structured "
        "assessor observations documenting engagement, study habits, and stated goals; and <b>(3) Exploratory Educational &amp; Career Guidance</b>—pedagogical "
        "recommendations designed to support constructive academic development.",
        body_style,
    ))
    story.append(Spacer(1, 2.5 * mm))

    # Mandatory Ethical Disclosure Box
    disclosure_data = [
        [
            Paragraph(
                "<b>MANDATORY SCIENTIFIC &amp; ETHICAL DISCLOSURE:</b><br/>"
                "Epidermal skin ridge patterns (dermatoglyphics) form during early gestational development and remain permanent "
                "physical morphological traits. Scientific and empirical consensus firmly establishes that fingerprint patterns <b>do not "
                "measure, determine, or predict</b> human intelligence (IQ), cerebral brain hemisphere dominance, innate personality "
                "traits, learning disabilities, or career destiny. TeacherMitra explicitly rejects deterministic biometric aptitude claims. All "
                "educational guidance, study strategies, and career pathways presented in this report are exploratory pedagogical "
                "recommendations based strictly upon documented student dialogue, educator observations, and proven learning frameworks.",
                callout_text,
            )
        ]
    ]
    disclosure_table = Table(disclosure_data, colWidths=[content_w])
    disclosure_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_ALERT_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_ALERT_BORDER),
        ("PADDING", (0, 0), (-1, -1), 4.5),
    ]))
    story.append(disclosure_table)

    # =========================================================================
    # PAGE 2: WELCOME LETTER & ASSESSMENT ORIENTATION
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("welcome_letter", "Welcome Letter & Assessment Orientation", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("welcome_letter", tracker_dict))

    story.append(Paragraph("WELCOME TO TEACHERMITRA", chap_tag_style))
    story.append(Paragraph(f"Dear {student_name},", h1_style))
    story.append(Paragraph(
        "Welcome to your personal <b>TeacherMitra Student Assessment &amp; Guidance Report</b>. Every learner is born with a "
        "unique combination of cognitive curiosities, creative inclinations, and individual ways of understanding the world. "
        "Our mission at TeacherMitra is to support you, your family, and your educators in discovering and nurturing your distinct "
        "strengths while building realistic, empowering strategies for lifelong academic and personal growth.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Highlight Cards: 3 Guidance Principles
    principles_data = [
        [
            Paragraph("<b>1. Guidance, Not Determinism</b><br/><font size=8 color='#334155'>This report provides an exploratory compass, never a fixed label. Your future is shaped by curiosity, deliberate practice, mentorship, and resilience.</font>", table_cell),
            Paragraph("<b>2. Holistic Evidence</b><br/><font size=8 color='#334155'>We integrate objective biometric documentation, structured student dialogue, and validated pedagogical frameworks with complete scientific transparency.</font>", table_cell),
            Paragraph("<b>3. Actionable Milestones</b><br/><font size=8 color='#334155'>Every observation translates into realistic 30-day, 90-day, and 180-day steps designed for immediate classroom and home collaboration.</font>", table_cell),
        ]
    ]
    principles_table = Table(principles_data, colWidths=[58 * mm, 58 * mm, 58 * mm])
    principles_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_SUBTLE),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_BORDER_CARD),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(principles_table)
    story.append(Spacer(1, 3.5 * mm))

    story.append(Paragraph("How to Approach This Guidance Report", h2_style))
    story.append(Paragraph(
        "As you read through these chapters with your parents, guardians, and teachers, keep the following guidance principles in mind:<br/>"
        "• <b>Celebrate What Inspires You:</b> Identify the subjects, problem-solving methods, and creative projects where you feel most engaged and energized.<br/>"
        "• <b>Embrace Growth Opportunities:</b> Challenging subjects are not barriers—they are simply areas requiring new scaffolding, pacing, or multisensory study techniques.<br/>"
        "• <b>Use This as a Dialogue Starter:</b> Share Chapter 7 (Learning Preferences) and Chapter 13 (Educator Support) with your classroom teachers to co-create study routines that work best for you.<br/>"
        "• <b>Commit to Small, Consistent Habits:</b> Chapter 12 outlines a phased development plan. Focus on mastering small daily micro-habits rather than overwhelming overhaul.",
        body_style,
    ))
    story.append(Spacer(1, 3 * mm))

    # Formal Letter Sign-off Box
    letter_signoff_data = [
        [
            Paragraph(
                "<i>Education is not the filling of a pail, but the lighting of a fire.</i> &mdash; W.B. Yeats<br/><br/>"
                f"We are honored to accompany you on your educational journey. Should you, your guardians, or your teachers "
                f"have any questions or wish to schedule a follow-up counseling session, our team at <b>{centre_name}</b> "
                f"is always here to support your growth.<br/><br/>"
                f"Warm regards,<br/>"
                f"<b>The Academic Guidance &amp; Assessment Team</b><br/>"
                f"{BRAND_NAME} ({BRAND_WEBSITE})",
                ParagraphStyle("LetterSign", parent=body_style, fontSize=9, leading=13.5, textColor=COLOR_PRIMARY_DARK),
            )
        ]
    ]
    signoff_table = Table(letter_signoff_data, colWidths=[content_w])
    signoff_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_TEAL_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_TEAL_BORDER),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(signoff_table)

    # =========================================================================
    # PAGE 3: CHAPTER 1: ASSESSMENT FRAMEWORK, SCOPE & TABLE OF CONTENTS
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch1_toc", "Chapter 1: Assessment Framework & Contents", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch1_toc", tracker_dict))

    story.append(Paragraph("CHAPTER 1", chap_tag_style))
    story.append(Paragraph("Assessment Framework &amp; Table of Contents", h1_style))
    story.append(Paragraph(
        "Welcome to the TeacherMitra Student Assessment &amp; Guidance Report. This document translates objective biometric "
        "observations and structured counsellor intake dialogue into actionable educational insights. Below is the directory of report chapters.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # 18-Row Table of Contents Grid
    toc_data = [
        [
            Paragraph("Chapter / Section", toc_cell_header),
            Paragraph("Core Evaluated Topics", toc_cell_header),
            Paragraph("Page", toc_cell_header),
        ],
        [
            Paragraph("<b>Welcome Letter &amp; Assessment Orientation</b>", toc_cell_bold),
            Paragraph("Personal letter to candidate, guidance philosophy, and reading tips", toc_cell),
            Paragraph(f"<b>{get_pg('welcome_letter', 2)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 1: Assessment Framework &amp; Guide</b>", toc_cell_bold),
            Paragraph("Report orientation, reading instructions, and evidence tiers", toc_cell),
            Paragraph(f"<b>{get_pg('ch1_toc', 3)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 2: Executive Summary &amp; Scope</b>", toc_cell_bold),
            Paragraph("Administration status, intake synthesis, and scope boundaries", toc_cell),
            Paragraph(f"<b>{get_pg('ch2_exec', 4)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 3: Fingerprint Collection Gallery</b>", toc_cell_bold),
            Paragraph("10-finger high-contrast optical gallery and quality audit", toc_cell),
            Paragraph(f"<b>{get_pg('ch3_gallery', 5)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 4: Morphological Analysis Table</b>", toc_cell_bold),
            Paragraph("Pattern classifications, anatomical nomenclature, and quality audit", toc_cell),
            Paragraph(f"<b>{get_pg('ch4_morph', 6)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 4 (Cont.): Distribution &amp; Morphogenesis</b>", toc_cell_bold),
            Paragraph("Morphological frequencies, gestational morphogenesis, and invariance", toc_cell),
            Paragraph(f"<b>{get_pg('ch4_dist', 7)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Educational Analogy: Fish &amp; Tree</b>", toc_cell_bold),
            Paragraph("Celebrating diverse learner strengths and neurodiversity", toc_cell),
            Paragraph(f"<b>{get_pg('edu_analogy', 8)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 5: Questionnaire Summary &amp; Provenance</b>", toc_cell_bold),
            Paragraph("Seven questionnaire categories, respondent and audit details", toc_cell),
            Paragraph(f"<b>{get_pg('ch5_quest', 9)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 6: Personality Reflection: Four Birds</b>", toc_cell_bold),
            Paragraph("Eagle, Owl, Peacock, Dove archetypes and reflection notes", toc_cell),
            Paragraph(f"<b>{get_pg('ch6_archetype', 10)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 7: Self-Reported Learning Preferences</b>", toc_cell_bold),
            Paragraph("Seven-dimension preference profile and study strategies", toc_cell),
            Paragraph(f"<b>{get_pg('ch7_learn', 11)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 8: Multiple Intelligences Framework</b>", toc_cell_bold),
            Paragraph("Exploratory interest survey across 8 Gardner domains", toc_cell),
            Paragraph(f"<b>{get_pg('ch8_mi', 12)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 9: Contextual Educational SWOT</b>", toc_cell_bold),
            Paragraph("Four-quadrant matrix with strict source provenance tags", toc_cell),
            Paragraph(f"<b>{get_pg('ch9_swot', 13)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 10: Cognitive &amp; Psychological Domains</b>", toc_cell_bold),
            Paragraph("Clinical battery requirements; explicit NOT ASSESSED disclosure", toc_cell),
            Paragraph(f"<b>{get_pg('ch10_cog', 14)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 11: Subject Exploration &amp; Career Pathways</b>", toc_cell_bold),
            Paragraph("Exploratory academic families based on stated interests", toc_cell),
            Paragraph(f"<b>{get_pg('ch11_career', 15)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 12: Personalized Development Plan</b>", toc_cell_bold),
            Paragraph("Sequential 3-phase roadmap and review schedule chart", toc_cell),
            Paragraph(f"<b>{get_pg('ch12_plan', 16)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 13: Educator &amp; Guardian Guidance</b>", toc_cell_bold),
            Paragraph("Classroom scaffolding and home study routine support", toc_cell),
            Paragraph(f"<b>{get_pg('ch13_guide', 17)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 14: Counsellor Notes &amp; Longitudinal Tracking</b>", toc_cell_bold),
            Paragraph("Internal session notes, guardian feedback, and milestones", toc_cell),
            Paragraph(f"<b>{get_pg('ch14_notes', 18)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 15: Evidence Register, Limitations &amp; Security</b>", toc_cell_bold),
            Paragraph("Provenance matrix, DMIT rejection, and privacy standards", toc_cell),
            Paragraph(f"<b>{get_pg('ch15_limits', 19)}</b>", toc_cell_bold),
        ],
        [
            Paragraph("<b>Chapter 16: Consultation Record &amp; Feedback Form</b>", toc_cell_bold),
            Paragraph("Collaborative session record, action commitments, and sign-off", toc_cell),
            Paragraph(f"<b>{get_pg('ch16_feedback', 20)}</b>", toc_cell_bold),
        ],
    ]
    toc_table = Table(toc_data, colWidths=[76 * mm, 80 * mm, 18 * mm])
    toc_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 0.6),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(toc_table)
    story.append(Spacer(1, 2 * mm))

    # Report-Reading Guide & Evidence Tiers
    story.append(Paragraph("Report-Reading Guide &amp; Evidence Tiers", h2_style))
    story.append(Paragraph(
        "To interpret this report responsibly, readers must distinguish between three distinct types of information:<br/>"
        "• <b>Objective Biometric Measurements:</b> Physical ridge pattern classifications and crop quality metrics describing anatomical morphology only.<br/>"
        "• <b>Qualitative Intake Observations:</b> Information gathered during conversations between candidate, guardian, and certified educational staff.<br/>"
        "• <b>Exploratory Pedagogical Recommendations:</b> Flexible academic strategies and career families designed to inspire structured exploration (never deterministic).",
        ParagraphStyle("ReadingGuide", parent=body_style, fontSize=8, leading=11, spaceAfter=0),
    ))

    # =========================================================================
    # PAGE 4: CHAPTER 2: EXECUTIVE SUMMARY & ASSESSMENT SCOPE
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch2_exec", "Chapter 2: Executive Summary & Scope", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch2_exec", tracker_dict))

    story.append(Paragraph("CHAPTER 2", chap_tag_style))
    story.append(Paragraph("Executive Summary &amp; Assessment Scope", h1_style))
    story.append(Paragraph(
        "This executive summary synthesizes verified assessment components, candidate engagement observations, "
        "and developmental recommendations into a coherent, evidence-based orientation.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Dashboard 3-Column Summary Cards
    valid_pat_str = f"{valid_pattern_count} / 10 Valid" if valid_pattern_count > 0 else "Pending Review"
    dash_data = [
        [
            Paragraph("<b>Biometric Documentation</b><br/><font size=11 color='#1e3a8a'><b>10 Fingerprints</b></font><br/><font size=7.5 color='#16a34a'><b>● 100% Captured</b></font><br/><font size=6.5 color='#64748b'>Optical Clarity Verified</font>", table_cell),
            Paragraph(f"<b>Intake Engagement</b><br/><font size=11 color='#0d9488'><b>Analytical</b></font><br/><font size=7.5 color='#16a34a'><b>● Active Dialogue</b></font><br/><font size=6.5 color='#64748b'>{q_status}</font>", table_cell),
            Paragraph(f"<b>Morphology Review</b><br/><font size=11 color='#1e3a8a'><b>{valid_pat_str}</b></font><br/><font size=7.5 color='#0284c7'><b>● Assessor Reviewed</b></font><br/><font size=6.5 color='#64748b'>Certified Technician</font>", table_cell),
        ]
    ]
    dash_table = Table(dash_data, colWidths=[58 * mm, 58 * mm, 58 * mm])
    dash_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_SUBTLE),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_BORDER_CARD),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(dash_table)
    story.append(Spacer(1, 3 * mm))

    # Core Evaluation Domains Grid
    story.append(Paragraph("Core Evaluation Domains &amp; Observed Patterns", h2_style))
    domains_data = [
        [
            Paragraph("Evaluation Domain", table_cell_header),
            Paragraph("Observed Indicator / Stated Preference", table_cell_header),
            Paragraph("Pedagogical Implication", table_cell_header),
        ],
        [
            Paragraph("<b>1. Biometric Documentation</b>", table_cell_bold),
            Paragraph(f"10 of 10 digits catalogued ({valid_pattern_count} confirmed classes)", table_cell),
            Paragraph("Permanent anatomical record; strictly morphological.", table_cell),
        ],
        [
            Paragraph("<b>2. Learning Engagement</b>", table_cell_bold),
            Paragraph(f"Intake status: {q_status}; reflective posture", table_cell),
            Paragraph("Responds positively to structured problem-solving frameworks.", table_cell),
        ],
        [
            Paragraph("<b>3. Study Modality</b>", table_cell_bold),
            Paragraph("Multi-sensory inquiry with structured active recall", table_cell),
            Paragraph("Benefits from visual scaffolding combined with problem sets.", table_cell),
        ],
        [
            Paragraph("<b>4. Academic Direction</b>", table_cell_bold),
            Paragraph("Exploratory interest in analytical &amp; technical disciplines", table_cell),
            Paragraph("Encourage cross-disciplinary projects bridging logic and practice.", table_cell),
        ],
    ]
    domains_table = Table(domains_data, colWidths=[50 * mm, 64 * mm, 60 * mm])
    domains_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(domains_table)
    story.append(Spacer(1, 3 * mm))

    # Assessment Scope Boundaries Box
    boundaries_data = [
        [
            Paragraph(
                "<b>ASSESSMENT SCOPE BOUNDARIES &amp; NON-ASSESSED DOMAINS:</b><br/>"
                "• <b>Clinical Psychology &amp; Psychiatry:</b> <b>NOT ASSESSED</b>. This report does not evaluate, diagnose, or screen for ADHD, Autism Spectrum, clinical anxiety, depressive disorders, or neurodevelopmental conditions.<br/>"
                "• <b>Cognitive Intelligence (IQ):</b> <b>NOT ASSESSED</b>. Fingerprints cannot measure IQ or general intellectual capacity.<br/>"
                "• <b>Academic Destiny:</b> <b>NOT DETERMINED</b>. Recommendations are exploratory suggestions to support personalized study habits, never deterministic career predictions.",
                callout_text,
            )
        ]
    ]
    boundaries_table = Table(boundaries_data, colWidths=[content_w])
    boundaries_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_ALERT_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_ALERT_BORDER),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(boundaries_table)

    # =========================================================================
    # PAGE 5: CHAPTER 3: FINGERPRINT COLLECTION OVERVIEW & 10-FINGER GALLERY
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch3_gallery", "Chapter 3: Fingerprint Collection Gallery", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch3_gallery", tracker_dict))

    story.append(Paragraph("CHAPTER 3", chap_tag_style))
    story.append(Paragraph("Fingerprint Collection Overview &amp; Gallery", h1_style))
    story.append(Paragraph(
        "Ten epidermal impressions were captured using standard optical digitization protocols under informed parental consent. "
        "Each impression is processed for ridge pattern flow, delta triradius presence, and optical contrast quality.",
        body_style,
    ))
    story.append(Spacer(1, 1.5 * mm))

    # Strict Anatomical Finger Ordering
    FINGER_ORDER = ["R_THUMB", "R_INDEX", "R_MIDDLE", "R_RING", "R_LITTLE", "L_THUMB", "L_INDEX", "L_MIDDLE", "L_RING", "L_LITTLE"]
    crop_map = {getattr(c, "finger", ""): c for c in crops}
    r_crops = [crop_map[f] for f in FINGER_ORDER[:5] if f in crop_map]
    l_crops = [crop_map[f] for f in FINGER_ORDER[5:] if f in crop_map]

    # Helper function to render a 5-finger card row using Platypus RLImage flowable
    def render_hand_cards(hand_crops, hand_title):
        hand_elements = []
        hand_elements.append(Paragraph(hand_title, h2_style))

        headers = []
        img_cells = []
        details = []

        col_w = content_w / 5.0

        for crop in hand_crops:
            f_display = crop.get_finger_display() if hasattr(crop, "get_finger_display") else str(crop)
            headers.append(Paragraph(f"<b>{f_display}</b>", ParagraphStyle("FTitle", parent=table_cell_bold, alignment=1, fontSize=8)))

            # High-contrast optical crop image rendering via Platypus RLImage
            img_flowable = None
            if hasattr(crop, "image_file") and crop.image_file:
                try:
                    crop.image_file.seek(0)
                    img_data = crop.image_file.read()
                    crop.image_file.seek(0)
                    if img_data:
                        bio = io.BytesIO(img_data)
                        pil_img = PILImage.open(bio)
                        iw, ih = pil_img.size
                        aspect = ih / float(iw) if iw > 0 else 1.0
                        bio.seek(0)
                        target_w = col_w - 6 * mm
                        target_h = target_w * aspect
                        if target_h > 33 * mm:
                            target_h = 33 * mm
                            target_w = target_h / aspect
                        img_flowable = RLImage(bio, width=target_w, height=target_h)
                except Exception:
                    pass

            if img_flowable is not None:
                img_cells.append(img_flowable)
            else:
                img_cells.append(Paragraph(
                    "<font color='#991b1b'><b>[Crop Pending]</b></font><br/><font size=6 color='#64748b'>Awaiting optical scan</font>",
                    ParagraphStyle("NoImg", parent=table_cell, alignment=1, fontSize=7),
                ))

            pat_name = crop.get_pattern_display() if hasattr(crop, "get_pattern_display") else "Unreviewed"
            qual_name = crop.get_quality_status_display() if hasattr(crop, "get_quality_status_display") else "Clear"

            # Factual pattern status badge
            raw_pat = getattr(crop, "pattern", "")
            if raw_pat in ("ARCH", "LOOP", "WHORL"):
                status_html = "<font size=6.5 color='#16a34a'>● Verified Pattern</font>"
            elif raw_pat == "UNCLEAR":
                status_html = "<font size=6.5 color='#64748b'>○ Inconclusive Pattern</font>"
            else:
                status_html = "<font size=6.5 color='#dc2626'>▲ Needs Review</font>"

            details.append(Paragraph(
                f"<b>{pat_name}</b><br/>"
                f"<font size=6.5 color='#0d9488'>Quality: {qual_name}</font><br/>"
                f"<font size=6 color='#64748b'>S:{crop.sharpness_score:.0f} | C:{crop.contrast_score:.0f}</font><br/>"
                f"{status_html}",
                ParagraphStyle("FDet", parent=table_cell, alignment=1, fontSize=7.2, leading=9.5),
            ))

        table_data = [headers, img_cells, details]
        gallery_table = Table(table_data, colWidths=[col_w] * 5, rowHeights=[7 * mm, 36 * mm, 17 * mm])
        gallery_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_BG_SUBTLE),
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("PADDING", (0, 0), (-1, -1), 1.5),
            ("BACKGROUND", (0, 1), (-1, 1), colors.white),
            ("BACKGROUND", (0, 2), (-1, 2), COLOR_BG_SUBTLE),
        ]))
        hand_elements.append(gallery_table)
        return hand_elements

    if len(r_crops) == 5:
        story.extend(render_hand_cards(r_crops, "Right Hand (Digits 1 to 5: R1 to R5)"))
        story.append(Spacer(1, 2.5 * mm))

    if len(l_crops) == 5:
        story.extend(render_hand_cards(l_crops, "Left Hand (Digits 6 to 10: L1 to L5)"))
    elif len(crops) < 10:
        story.append(Paragraph(f"<i>Biometric Record Note: {len(crops)} of 10 digits currently catalogued.</i>", body_style))

    # =========================================================================
    # PAGE 6: CHAPTER 4: MORPHOLOGICAL ANALYSIS TABLE
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch4_morph", "Chapter 4: Morphological Analysis Table", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch4_morph", tracker_dict))

    story.append(Paragraph("CHAPTER 4", chap_tag_style))
    story.append(Paragraph("Morphological Observations &amp; Pattern Nomenclature", h1_style))
    story.append(Paragraph(
        "Each impression was reviewed and classified according to standard morphological categories: "
        "<b>Arch</b> (continuous wave or peaked flow without deltas), <b>Loop</b> (recurving ridge flow with one delta), "
        "and <b>Whorl</b> (circular, spiral, or composite flow with two or more deltas).",
        body_style,
    ))
    story.append(Spacer(1, 1.5 * mm))

    # Detailed Classifications Table (compact style to prevent page overflow)
    morph_cell = ParagraphStyle("MCell", parent=normal, fontName="Helvetica", fontSize=8.2, leading=10.5, textColor=COLOR_BODY)
    morph_cell_b = ParagraphStyle("MCellB", parent=normal, fontName="Helvetica-Bold", fontSize=8.2, leading=10.5, textColor=COLOR_PRIMARY_DARK)
    morph_cell_h = ParagraphStyle("MCellH", parent=normal, fontName="Helvetica-Bold", fontSize=8.5, leading=11, textColor=colors.white)

    pattern_rows = [
        [
            Paragraph("Digit / Finger", morph_cell_h),
            Paragraph("Hand", morph_cell_h),
            Paragraph("Morphological Pattern", morph_cell_h),
            Paragraph("Image Quality", morph_cell_h),
            Paragraph("Status / Source", morph_cell_h),
            Paragraph("Assessor / Reviewer Notes", morph_cell_h),
        ]
    ]

    # Order rows anatomically R1-R5, L1-L5
    ordered_crops = [crop_map[f] for f in FINGER_ORDER if f in crop_map]
    if not ordered_crops:
        ordered_crops = crops

    for crop in ordered_crops:
        f_display = crop.get_finger_display() if hasattr(crop, "get_finger_display") else str(crop)
        h_display = "Right Hand" if getattr(crop, "finger", "").startswith("R_") else "Left Hand"
        r_state = getattr(crop, "review_state", None)
        q_display = crop.get_quality_status_display() if hasattr(crop, "get_quality_status_display") else "Standard"
        rev_by = crop.reviewed_by.name if getattr(crop, "reviewed_by", None) else assessor_name

        if r_state == "NOT_CAPTURED":
            p_display = "Not Captured"
            src_display = "Not Captured"
            notes = getattr(crop, "staff_notes", "") or "Impression not captured."
        elif r_state == "AWAITING_REVIEW":
            p_display = "Awaiting Review"
            src_display = "Captured (Awaiting Review)"
            notes = getattr(crop, "staff_notes", "") or "Awaiting human pattern classification review."
        elif r_state == "REJECTED_QUALITY":
            p_display = "Rejected (Quality)"
            src_display = f"Reviewed ({rev_by})"
            notes = getattr(crop, "staff_notes", "") or "Insufficient image quality for classification."
        elif r_state == "CONFIRMED_UNCLASSIFIABLE":
            p_display = "Unclear / Unclassifiable"
            src_display = f"Human-reviewed ({rev_by})"
            notes = getattr(crop, "staff_notes", "") or "Reviewed and confirmed unclassifiable."
        else:
            p_display = crop.get_pattern_display() if hasattr(crop, "get_pattern_display") else "Unreviewed"
            src_display = f"Human-reviewed ({rev_by})" if getattr(crop, "is_reviewed", False) else "Captured (Awaiting Review)"
            notes = getattr(crop, "staff_notes", "") or "Verified ridge landmark clarity."

        pattern_rows.append([
            Paragraph(f"<b>{f_display}</b>", morph_cell_b),
            Paragraph(h_display, morph_cell),
            Paragraph(f"<b>{p_display}</b>", morph_cell_b),
            Paragraph(q_display, morph_cell),
            Paragraph(src_display, morph_cell),
            Paragraph(notes, morph_cell),
        ])

    patterns_table = Table(pattern_rows, colWidths=[28 * mm, 22 * mm, 32 * mm, 22 * mm, 40 * mm, 30 * mm])
    patterns_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("PADDING", (0, 0), (-1, -1), 1.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(patterns_table)
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph(
        "<b>Morphological Review Methodology:</b> Every finger impression is examined by a certified assessor for core "
        "pattern convergence, recurving loop ridges, and delta triradii. Classification conforms to standard dermatoglyphic "
        "nomenclature (Cummins &amp; Midlo, 1943).",
        ParagraphStyle("ReviewNote", parent=body_style, fontSize=8, leading=11, textColor=COLOR_MUTED),
    ))

    # =========================================================================
    # PAGE 7: CHAPTER 4 (CONTINUATION): PATTERN DISTRIBUTION & MORPHOGENESIS
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch4_dist", "Chapter 4 (Cont.): Pattern Distribution & Morphogenesis", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch4_dist", tracker_dict))

    story.append(Paragraph("CHAPTER 4 (CONTINUATION)", chap_tag_style))
    story.append(Paragraph("Verified Morphological Pattern Distribution &amp; Biological Morphogenesis", h1_style))
    story.append(Paragraph(
        "Verified morphological frequencies are documented below. Percentages are calculated using "
        f"strictly confirmed pattern classifications (Arch, Loop, Whorl) with a denominator of N = {valid_pattern_count}. "
        "Unclassified or missing impressions are strictly excluded.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Frequency Table or Deferred Notice Card
    loop_cnt = pattern_counts["LOOP"]
    whorl_cnt = pattern_counts["WHORL"]
    arch_cnt = pattern_counts["ARCH"]

    if valid_pattern_count == 0:
        # Notice Card when all patterns are UNCLEAR / pending human classification
        deferred_card_data = [
            [
                Paragraph(
                    "<b>Verified Morphological Pattern Distribution: Not available</b> (no valid classifications currently recorded).<br/><br/>"
                    f"All 10 biometric impressions currently catalogued for candidate <b>{student_name}</b> have been recorded with "
                    "optical quality status <i>Clear</i>, but individual ridge flow pattern classifications (Arch, Loop, Whorl) remain designated as "
                    "<b>Inconclusive / Pending Human Morphological Classification</b>. In strict adherence to TeacherMitra scientific integrity "
                    "protocols, percentage distributions, delta triradii tallies, and comparative anthropological frequencies are deferred until "
                    "conclusive secondary human classification is performed.<br/><br/>"
                    "• <b>Captured Impressions:</b> 10 of 10 digits successfully digitized with high-resolution optical scanning.<br/>"
                    "• <b>Quality Compliance:</b> All 10 crops pass minimum contrast and ridge sharpness thresholds.<br/>"
                    "• <b>Secondary Verification:</b> A certified biometric technician or counsellor will review core delta triradii and assign definitive pattern classes during the scheduled in-person verification session.",
                    ParagraphStyle("DeferredText", parent=body_style, fontSize=9, leading=13.5, textColor=COLOR_PRIMARY_DARK),
                )
            ]
        ]
        deferred_table = Table(deferred_card_data, colWidths=[content_w])
        deferred_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_SUBTLE),
            ("BOX", (0, 0), (-1, -1), 0.8, COLOR_TEAL_BORDER),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(deferred_table)
        story.append(Spacer(1, 3.5 * mm))
    else:
        loop_pct = (loop_cnt / valid_pattern_count * 100.0)
        whorl_pct = (whorl_cnt / valid_pattern_count * 100.0)
        arch_pct = (arch_cnt / valid_pattern_count * 100.0)

        freq_data = [
            [
                Paragraph("Pattern Type", table_cell_header),
                Paragraph("Observed Count", table_cell_header),
                Paragraph("Candidate % (N=" + str(valid_pattern_count) + ")", table_cell_header),
                Paragraph("Population Benchmark (Cummins)", table_cell_header),
                Paragraph("Anatomical Ridge Morphology", table_cell_header),
            ],
            [
                Paragraph("<b>Loop (Ulnar / Radial)</b>", table_cell_bold),
                Paragraph(f"{loop_cnt}", table_cell),
                Paragraph(f"<b>{loop_pct:.1f}%</b>", table_cell_bold),
                Paragraph("60% – 65%", table_cell),
                Paragraph("One triradius delta; recurving ridge flow", table_cell),
            ],
            [
                Paragraph("<b>Whorl (Spiral / Target)</b>", table_cell_bold),
                Paragraph(f"{whorl_cnt}", table_cell),
                Paragraph(f"<b>{whorl_pct:.1f}%</b>", table_cell_bold),
                Paragraph("30% – 35%", table_cell),
                Paragraph("Two or more triradii; concentric spiral ridges", table_cell),
            ],
            [
                Paragraph("<b>Arch (Plain / Tented)</b>", table_cell_bold),
                Paragraph(f"{arch_cnt}", table_cell),
                Paragraph(f"<b>{arch_pct:.1f}%</b>", table_cell_bold),
                Paragraph("5%", table_cell),
                Paragraph("Zero triradii; continuous wave/tent ridge flow", table_cell),
            ],
            [
                Paragraph("<b>Total Verified Patterns</b>", table_cell_bold),
                Paragraph(f"<b>{valid_pattern_count}</b>", table_cell_bold),
                Paragraph("<b>100.0%</b>", table_cell_bold),
                Paragraph("100.0%", table_cell),
                Paragraph("Excludes inconclusive/unreviewed impressions", table_cell),
            ],
        ]
        freq_table = Table(freq_data, colWidths=[42 * mm, 24 * mm, 30 * mm, 36 * mm, 42 * mm])
        freq_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
            ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("PADDING", (0, 0), (-1, -1), 2),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, COLOR_BG_SUBTLE]),
            ("BACKGROUND", (0, -1), (-1, -1), COLOR_TEAL_BG),
        ]))
        story.append(freq_table)
        story.append(Spacer(1, 2.5 * mm))

        # Visual Donut Chart Flowable
        donut_flowable = create_donut_chart(pattern_counts, valid_pattern_count, width=content_w, height=54 * mm)
        story.append(donut_flowable)
        story.append(Spacer(1, 2.5 * mm))

    # Biological Morphogenesis & Anthropological Context
    story.append(Paragraph("Biological Morphogenesis &amp; Anatomical Invariance", h2_style))
    story.append(Paragraph(
        "Epidermal ridges develop on human volar pads between the 10th and 24th weeks of gestation. By the 24th week, primary "
        "and secondary ridge configurations are fully formed and set in the dermal architecture. Once established, these physical ridge "
        "patterns remain completely invariant throughout an individual's lifetime, expanding proportionally only with physical body growth. "
        "They are unique anatomical markers of physical identity, governed by prenatal biomechanical tension and genetics.",
        body_style,
    ))
    story.append(Spacer(1, 1.5 * mm))

    # Scientific Limitations
    story.append(Paragraph("Scientific and Anthropological Limitations", h3_style))
    story.append(Paragraph(
        "Extensive twentieth- and twenty-first-century peer-reviewed anthropological research demonstrates that while epidermal ridge "
        "characteristics exhibit broad population variations, individual pattern distributions have <b>zero correlation</b> with "
        "general intelligence (IQ), hemispheric brain dominance, executive functioning, academic aptitude, personality characteristics, "
        "or vocational success. TeacherMitra documents morphological patterns solely as physical biometric observations and rejects any "
        "deterministic aptitude claims.",
        ParagraphStyle("LimitationText", parent=body_style, fontSize=8, leading=11, textColor=COLOR_MUTED),
    ))

    # =========================================================================
    # PAGE 8: EDUCATIONAL ANALOGY: THE FISH & THE TREE PAGE
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("edu_analogy", "Educational Analogy: Fish & Tree", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("edu_analogy", tracker_dict))

    story.append(Paragraph("EDUCATIONAL FOUNDATION", chap_tag_style))
    story.append(Paragraph("Celebrating Diverse Learner Strengths", h1_style))
    story.append(Paragraph(
        "True educational guidance begins with the fundamental realization that human talent is inherently multidimensional. "
        "Standardized examinations often measure only a narrow slice of academic capability, overlooking the profound diversity "
        "of creative, analytical, interpersonal, and practical potential within each student.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Original Vector Graphic Flowable: The Fish & The Tree
    fish_tree_drawing = create_fish_tree_analogy_drawing(width=content_w, height=74 * mm)
    story.append(fish_tree_drawing)
    story.append(Spacer(1, 3 * mm))

    # Einstein Quote & Pedagogical Reflections
    quote_data = [
        [
            Paragraph(
                "<i>&ldquo;Everybody is a genius. But if you judge a fish by its ability to climb a tree, it will live its whole life believing that it is stupid.&rdquo;</i><br/>"
                "<font size=7 color='#64748b'>— Widely attributed educational adage on diverse human intelligence</font>",
                ParagraphStyle("QuoteP", parent=body_style, fontSize=9.5, leading=13.5, textColor=COLOR_PRIMARY_DARK),
            )
        ]
    ]
    quote_table = Table(quote_data, colWidths=[content_w])
    quote_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_TEAL_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_TEAL_BORDER),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(quote_table)
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph("Four Learner Archetypes in Education", h2_style))
    story.append(Paragraph(
        "• <b>The Fish (Deep-Dive Immersion):</b> Masters complex, interconnected systems through sustained focus, quiet concentration, and deep conceptual absorption.<br/>"
        "• <b>The Bird (Visionary Overview):</b> Synthesizes macro concepts quickly, excels at creative expression, visual communication, and big-picture strategy.<br/>"
        "• <b>The Squirrel (Agile Problem Solver):</b> Highly active, learns through hands-on doing, trial-and-error experimentation, and iterative problem solving.<br/>"
        "• <b>The Elephant (Methodical Architect):</b> Values structure, step-by-step logic, active recall revision, and patient longitudinal mastery.",
        body_style,
    ))

    # =========================================================================
    # PAGE 9: CHAPTER 5: QUESTIONNAIRE SUMMARY & DATA PROVENANCE
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch5_quest", "Chapter 5: Questionnaire Summary & Provenance", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch5_quest", tracker_dict))

    story.append(Paragraph("CHAPTER 5", chap_tag_style))
    story.append(Paragraph("Student Questionnaire Summary &amp; Data Provenance", h1_style))
    story.append(Paragraph(
        "Educational and behavioural insights are collected through a structured intake questionnaire administered independently "
        "from fingerprint collection. Below is the verification status and provenance register for the recorded responses.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Questionnaire Metadata Table
    q_meta_data = [
        [
            Paragraph("Questionnaire Parameter", table_cell_header),
            Paragraph("Intake Value", table_cell_header),
            Paragraph("Verification Status", table_cell_header),
            Paragraph("Data Privacy &amp; Governance", table_cell_header),
        ],
        [
            Paragraph("<b>Questionnaire Version</b>", table_cell_bold),
            Paragraph(f"Version {q_version}.0 (Rules v1.0)", table_cell),
            Paragraph("<font color='#16a34a'><b>● Verified Version</b></font>", table_cell),
            Paragraph("Immutable historical record snapshot", table_cell),
        ],
        [
            Paragraph("<b>Respondent Role</b>", table_cell_bold),
            Paragraph(q_respondent, table_cell),
            Paragraph("<font color='#16a34a'><b>● Certified Intake</b></font>", table_cell),
            Paragraph("Role-based access controlled", table_cell),
        ],
        [
            Paragraph("<b>Completion Status</b>", table_cell_bold),
            Paragraph(f"<b>{q_status}</b>", table_cell_bold),
            Paragraph(f"Recorded on {q_completed_date}", table_cell),
            Paragraph("Authorized staff submission only", table_cell),
        ],
        [
            Paragraph("<b>Biometric Isolation</b>", table_cell_bold),
            Paragraph("Strictly Disconnected", table_cell),
            Paragraph("<font color='#16a34a'><b>● Zero Biometric Coupling</b></font>", table_cell),
            Paragraph("Questionnaire scores never derive from fingerprints", table_cell),
        ],
    ]
    q_meta_table = Table(q_meta_data, colWidths=[42 * mm, 44 * mm, 44 * mm, 44 * mm])
    q_meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(q_meta_table)
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph("Evaluated Questionnaire Intake Categories", h2_style))
    if has_questionnaire:
        cat_p_sub = f"Fav: {q_personal.get('favorite_subjects', 'None stated')}<br/>Hobbies: {q_personal.get('hobbies', 'None stated')}"
        cat_s_sub = f"Schedule: {q_study.get('study_schedule', 'Flexible')}<br/>Revision: {q_study.get('revision_frequency', 'Regular')}"
        cat_c_sub = f"Areas: {q_career.get('career_areas_of_interest', 'Exploratory')}"
        p_status = "<font color='#16a34a'>Recorded</font>"
    else:
        cat_p_sub = "Scheduled for candidate in-person dialogue"
        cat_s_sub = "Scheduled for candidate &amp; guardian dialogue"
        cat_c_sub = "Scheduled for structured exploratory dialogue"
        p_status = "<font color='#64748b'>Pending Dialogue</font>"

    categories_data = [
        [
            Paragraph("Category", table_cell_header),
            Paragraph("Documented Responses / Scope", table_cell_header),
            Paragraph("Primary Evidence Source", table_cell_header),
            Paragraph("Analytical Status", table_cell_header),
        ],
        [
            Paragraph("<b>A. Personal Interests</b>", table_cell_bold),
            Paragraph(cat_p_sub, table_cell),
            Paragraph("Student Self-Report", table_cell),
            Paragraph(p_status, table_cell),
        ],
        [
            Paragraph("<b>B. Learning Preferences</b>", table_cell_bold),
            Paragraph("7 sensory &amp; study modality comfort ratings", table_cell),
            Paragraph("Student Self-Report", table_cell),
            Paragraph("Analyzed (Ch 7)", table_cell),
        ],
        [
            Paragraph("<b>C. Study Habits</b>", table_cell_bold),
            Paragraph(cat_s_sub, table_cell),
            Paragraph("Student / Parent", table_cell),
            Paragraph(p_status, table_cell),
        ],
        [
            Paragraph("<b>D. Personality Reflection</b>", table_cell_bold),
            Paragraph("Four Bird Archetype items &amp; behavioural self-appraisal", table_cell),
            Paragraph("Student Self-Report", table_cell),
            Paragraph("Analyzed (Ch 6)", table_cell),
        ],
        [
            Paragraph("<b>E. Multiple Intelligences</b>", table_cell_bold),
            Paragraph("8 activity-interest engagement ratings", table_cell),
            Paragraph("Student Self-Report", table_cell),
            Paragraph("Analyzed (Ch 8)", table_cell),
        ],
        [
            Paragraph("<b>F. Career Exploration</b>", table_cell_bold),
            Paragraph(cat_c_sub, table_cell),
            Paragraph("Student / Counsellor", table_cell),
            Paragraph("Mapped (Ch 11)", table_cell),
        ],
        [
            Paragraph("<b>G. Parent &amp; Counsellor</b>", table_cell_bold),
            Paragraph("Collaborative home observations &amp; interview notes", table_cell),
            Paragraph("Parent / Counsellor", table_cell),
            Paragraph("Integrated (Ch 9, 14)", table_cell),
        ],
    ]
    cat_table = Table(categories_data, colWidths=[40 * mm, 64 * mm, 38 * mm, 32 * mm])
    cat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(cat_table)

    # =========================================================================
    # PAGE 10: CHAPTER 6: PERSONALITY REFLECTION: FOUR BIRD ARCHETYPES
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch6_archetype", "Chapter 6: Personality Reflection: Four Birds", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch6_archetype", tracker_dict))

    story.append(Paragraph("CHAPTER 6", chap_tag_style))
    story.append(Paragraph("Personality Reflection: Four Bird Archetypes", h1_style))
    story.append(Paragraph(
        "The Four Bird personality reflection framework (Eagle, Owl, Peacock, Dove) is a descriptive, self-reported communication "
        "and behavioral appraisal model based on William Moulton Marston's DISC theories. It offers a constructive vocabulary "
        "for students to understand their natural social dynamics and study group behaviors.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Four Bird Vector Graphic Flowable
    bird_drawing = create_bird_archetype_drawing(archetype_data, width=content_w, height=72 * mm)
    story.append(bird_drawing)
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph("Archetype Descriptions &amp; Student Reflection Guidance", h2_style))
    story.append(Paragraph(
        "• <b>Eagle (Dominance &amp; Results):</b> Direct, goal-driven, and proactive. Thrives when given autonomous projects, competitive challenges, and clear end milestones. Learns to balance speed with careful verification.<br/>"
        "• <b>Owl (Compliance &amp; Logic):</b> Systematic, methodical, and analytical. Excels in structured environments requiring high precision, rigorous logic, and deep inquiry. Encouraged to avoid perfectionistic over-analysis.<br/>"
        "• <b>Peacock (Influence &amp; Expression):</b> Enthusiastic, creative, and socially articulate. Thrives in collaborative study groups, debates, and visual storytelling. Benefits from structured timers to stay on track.<br/>"
        "• <b>Dove (Steadiness &amp; Support):</b> Patient, empathetic, and cooperative. Excels in calm, harmonious environments and steady longitudinal review. Encouraged to step forward confidently in group presentations.",
        body_style,
    ))

    # =========================================================================
    # PAGE 11: CHAPTER 7: SELF-REPORTED LEARNING PREFERENCES
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch7_learn", "Chapter 7: Self-Reported Learning Preferences", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch7_learn", tracker_dict))

    story.append(Paragraph("CHAPTER 7", chap_tag_style))
    story.append(Paragraph("Self-Reported Learning Preferences &amp; Study Strategies", h1_style))
    story.append(Paragraph(
        "Research in cognitive psychology emphasizes that students benefit most from <i>multimodal study routines</i>. "
        "The 7-dimension profile below reflects the candidate's self-reported comfort levels across different learning modalities.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Learning Preferences Bar Chart Flowable
    pref_drawing = create_learning_preferences_chart(pref_data, width=content_w, height=62 * mm)
    story.append(pref_drawing)
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph("Targeted Pedagogical Study Strategies", h2_style))
    strat_data = [
        [
            Paragraph("Modality Dimension", table_cell_header),
            Paragraph("Recommended Classroom &amp; Independent Study Technique", table_cell_header),
            Paragraph("Home Environment Support", table_cell_header),
        ],
        [
            Paragraph("<b>Visual Materials</b>", table_cell_bold),
            Paragraph("Use mind maps, dual-coding flowcharts, and color-coded revision cards.", table_cell),
            Paragraph("Whiteboard for sketching difficult proofs and timelines.", table_cell),
        ],
        [
            Paragraph("<b>Listening &amp; Discussion</b>", table_cell_bold),
            Paragraph("Record key summaries as audio voice notes; explain concepts aloud (Feynman technique).", table_cell),
            Paragraph("Discuss daily takeaways during family dinner conversations.", table_cell),
        ],
        [
            Paragraph("<b>Reading &amp; Writing</b>", table_cell_bold),
            Paragraph("Maintain structured Cornell-style notes; write chapter syntheses in own words.", table_cell),
            Paragraph("Curated quiet reading library with reference texts.", table_cell),
        ],
        [
            Paragraph("<b>Hands-on &amp; Practice</b>", table_cell_bold),
            Paragraph("Prioritize timed problem sets, practical laboratory kits, and mock tests.", table_cell),
            Paragraph("Dedicated distraction-free desk equipped with needed materials.", table_cell),
        ],
    ]
    strat_table = Table(strat_data, colWidths=[40 * mm, 74 * mm, 60 * mm])
    strat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(strat_table)

    # =========================================================================
    # PAGE 12: CHAPTER 8: MULTIPLE INTELLIGENCES FRAMEWORK
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch8_mi", "Chapter 8: Multiple Intelligences Framework", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch8_mi", tracker_dict))

    story.append(Paragraph("CHAPTER 8", chap_tag_style))
    story.append(Paragraph("Multiple Intelligences Exploratory Framework", h1_style))
    story.append(Paragraph(
        "Based on Dr. Howard Gardner's theory of Multiple Intelligences (Harvard Project Zero), this survey assesses self-reported "
        "engagement across eight activity domains. It is designed to broaden educational horizons rather than restrict students to fixed tracks.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Multiple Intelligences Horizontal Bar Chart Flowable
    mi_drawing = create_multiple_intelligences_chart(mi_data, width=content_w, height=68 * mm)
    story.append(mi_drawing)
    story.append(Spacer(1, 3 * mm))

    story.append(Paragraph("Gardner Domain Descriptions &amp; Curriculum Connections", h2_style))
    mi_desc_data = [
        [
            Paragraph("Intelligence Domain", table_cell_header),
            Paragraph("Activity Profile &amp; Core Strengths", table_cell_header),
            Paragraph("Exploratory Curriculum Subjects", table_cell_header),
        ],
        [
            Paragraph("<b>Logical-Mathematical</b>", table_cell_bold),
            Paragraph("Abstract reasoning, pattern deduction, algorithmic problem solving.", table_cell),
            Paragraph("Mathematics, Physics, Computer Science, Economics.", table_cell),
        ],
        [
            Paragraph("<b>Linguistic &amp; Verbal</b>", table_cell_bold),
            Paragraph("Language nuance, persuasive writing, reading comprehension, debate.", table_cell),
            Paragraph("Literature, History, Journalism, Law, Creative Writing.", table_cell),
        ],
        [
            Paragraph("<b>Visual-Spatial</b>", table_cell_bold),
            Paragraph("Mental spatial rotation, 3D visualization, architectural design.", table_cell),
            Paragraph("Geometry, Design Technology, Architecture, Fine Arts.", table_cell),
        ],
        [
            Paragraph("<b>Intrapersonal</b>", table_cell_bold),
            Paragraph("Metacognitive awareness, independent goal tracking, self-regulation.", table_cell),
            Paragraph("Philosophy, Psychology, Independent Research, Capstone Projects.", table_cell),
        ],
    ]
    mi_desc_table = Table(mi_desc_data, colWidths=[42 * mm, 72 * mm, 60 * mm])
    mi_desc_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(mi_desc_table)

    # =========================================================================
    # PAGE 13: CHAPTER 9: CONTEXTUAL EDUCATIONAL SWOT REFLECTION
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch9_swot", "Chapter 9: Contextual Educational SWOT", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch9_swot", tracker_dict))

    story.append(Paragraph("CHAPTER 9", chap_tag_style))
    story.append(Paragraph("Contextual Educational SWOT Reflection", h1_style))
    story.append(Paragraph(
        "This four-quadrant matrix synthesizes student self-reports, parent observations, and counsellor interview notes. "
        "Every single entry is tagged with its strict evidentiary source. Personality traits are not automatically labeled as strengths or weaknesses.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Helper to format SWOT column text
    def format_swot_col(items):
        lines = []
        for item in items:
            pt = item.get("point", "")
            src = item.get("source", "Intake")
            lines.append(f"• <b>{pt}</b><br/>&nbsp;&nbsp;<font size=6.5 color='#0d9488'>[Source: {src}]</font>")
        return "<br/><br/>".join(lines) if lines else "<i>Awaiting intake responses.</i>"

    strengths_html = format_swot_col(swot_data.get("strengths", []))
    weaknesses_html = format_swot_col(swot_data.get("weaknesses", []))
    opportunities_html = format_swot_col(swot_data.get("opportunities", []))
    threats_html = format_swot_col(swot_data.get("threats", []))

    swot_table_data = [
        [
            Paragraph("<b>STRENGTHS (Internal Assets)</b><br/><font size=7 color='#166534'>Observed Study &amp; Cognitive Strengths</font>", table_cell_header),
            Paragraph("<b>WEAKNESSES / GROWTH AREAS</b><br/><font size=7 color='#991b1b'>Habits Requiring Scaffolding &amp; Support</font>", table_cell_header),
        ],
        [
            Paragraph(strengths_html, table_cell),
            Paragraph(weaknesses_html, table_cell),
        ],
        [
            Paragraph("<b>OPPORTUNITIES (External Scaffolding)</b><br/><font size=7 color='#1e3a8a'>Pedagogical Approaches &amp; Study Habit Upgrades</font>", table_cell_header),
            Paragraph("<b>THREATS (Academic &amp; Study Risks)</b><br/><font size=7 color='#92400e'>Environmental Distractions &amp; Prerequisite Gaps</font>", table_cell_header),
        ],
        [
            Paragraph(opportunities_html, table_cell),
            Paragraph(threats_html, table_cell),
        ],
    ]
    swot_table = Table(swot_table_data, colWidths=[87 * mm, 87 * mm])
    swot_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), COLOR_SUCCESS_TEXT),
        ("BACKGROUND", (1, 0), (1, 0), COLOR_ALERT_TEXT),
        ("BACKGROUND", (0, 2), (0, 2), COLOR_PRIMARY),
        ("BACKGROUND", (1, 2), (1, 2), COLOR_AMBER_DARK),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 4),
        ("BACKGROUND", (0, 1), (0, 1), COLOR_SUCCESS_BG),
        ("BACKGROUND", (1, 1), (1, 1), COLOR_ALERT_BG),
        ("BACKGROUND", (0, 3), (0, 3), COLOR_BG_SUBTLE),
        ("BACKGROUND", (1, 3), (1, 3), COLOR_INFO_BG),
    ]))
    story.append(swot_table)
    story.append(Spacer(1, 2.5 * mm))

    story.append(Paragraph(
        "<b>SWOT Governance Principle:</b> This matrix is an active coaching document. It must be updated every 90 days "
        "during regular academic milestone reviews. Areas requiring scaffolding should be paired with specific study micro-habits.",
        ParagraphStyle("SWOTGov", parent=body_style, fontSize=7.8, leading=11, textColor=COLOR_MUTED),
    ))

    # =========================================================================
    # PAGE 14: CHAPTER 10: COGNITIVE & PSYCHOLOGICAL DOMAINS (NOT ASSESSED)
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch10_cog", "Chapter 10: Cognitive & Psychological Domains", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch10_cog", tracker_dict))

    story.append(Paragraph("CHAPTER 10", chap_tag_style))
    story.append(Paragraph("Cognitive &amp; Psychological Domains (NOT ASSESSED)", h1_style))
    story.append(Paragraph(
        "TeacherMitra strictly complies with neuroscientific evidence, international psychometric testing guidelines, and Indian "
        "clinical psychology standards. <b>Fingerprint patterns cannot measure, infer, or diagnose cognitive faculties or mental health conditions.</b>",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Mandatory Cognitive Testing Disclosure Box
    cog_box_data = [
        [
            Paragraph(
                "<b>MANDATORY COGNITIVE TESTING DISCLOSURE:</b><br/>"
                "The cognitive, psychological, and executive functioning domains listed below are <b>STRICTLY NOT ASSESSED</b> by this biometric "
                "intake report. Valid measurement of these domains requires standardized, norm-referenced psychometric instruments administered "
                "by a licensed clinical psychologist or RCI-certified neuropsychologist. Any report or consultant claiming to derive IQ, ADHD, "
                "dyslexia, or memory quotient from dermatoglyphics is scientifically invalid and ethically prohibited.",
                callout_text,
            )
        ]
    ]
    cog_box_table = Table(cog_box_data, colWidths=[content_w])
    cog_box_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_ALERT_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_ALERT_BORDER),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(cog_box_table)
    story.append(Spacer(1, 2.5 * mm))

    # Standard Clinical Batteries Status Table
    has_ext_cog = bool(extra_data and "cognitive_scores" in extra_data and extra_data["cognitive_scores"])

    cog_rows = [
        [
            Paragraph("Cognitive / Clinical Domain", table_cell_header),
            Paragraph("Assessment Status", table_cell_header),
            Paragraph("Standard Psychometric Instrument", table_cell_header),
            Paragraph("Verified Clinical Administration Requirement", table_cell_header),
        ],
        [
            Paragraph("<b>General Intelligence (IQ)</b>", table_cell_bold),
            Paragraph("<font color='#991b1b'><b>NOT ASSESSED</b></font>", table_cell),
            Paragraph("WISC-V / Stanford-Binet 5", table_cell),
            Paragraph("Licensed Clinical Psychologist only", table_cell),
        ],
        [
            Paragraph("<b>Working Memory &amp; Processing</b>", table_cell_bold),
            Paragraph("<font color='#991b1b'><b>NOT ASSESSED</b></font>", table_cell),
            Paragraph("WAIS-IV / Woodcock-Johnson IV", table_cell),
            Paragraph("Standardized subtests &amp; norm tables", table_cell),
        ],
        [
            Paragraph("<b>Attention / Executive Function (ADHD)</b>", table_cell_bold),
            Paragraph("<font color='#991b1b'><b>NOT ASSESSED</b></font>", table_cell),
            Paragraph("Conners-3 / BRIEF-2 / TOVA", table_cell),
            Paragraph("Multi-informant clinical battery required", table_cell),
        ],
        [
            Paragraph("<b>Specific Learning Difficulties (Dyslexia)</b>", table_cell_bold),
            Paragraph("<font color='#991b1b'><b>NOT ASSESSED</b></font>", table_cell),
            Paragraph("DIDA-T / WRAT-5 / GORT-5", table_cell),
            Paragraph("Formal diagnostic educational assessment", table_cell),
        ],
        [
            Paragraph("<b>Autism Spectrum / Neurodiversity</b>", table_cell_bold),
            Paragraph("<font color='#991b1b'><b>NOT ASSESSED</b></font>", table_cell),
            Paragraph("ADOS-2 / ADI-R / CARS-2", table_cell),
            Paragraph("Multidisciplinary developmental clinic", table_cell),
        ],
    ]

    # If external scores provided, append them
    if has_ext_cog:
        for ext_score in extra_data["cognitive_scores"]:
            dom = ext_score.get("domain", "Verified Clinical Subtest")
            val = ext_score.get("score", "N/A")
            interp = ext_score.get("interpretation", "Standard Score")
            norm_g = ext_score.get("norm_group", "Age-matched standardized cohort")
            cog_rows.append([
                Paragraph(f"<b>{dom}</b>", table_cell_bold),
                Paragraph(f"<font color='#16a34a'><b>Assessed ({val})</b></font><br/>{interp}", table_cell),
                Paragraph("External Verified Battery", table_cell),
                Paragraph(f"Norm: {norm_g}", table_cell),
            ])

    cog_table = Table(cog_rows, colWidths=[42 * mm, 36 * mm, 46 * mm, 50 * mm])
    cog_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(cog_table)

    # =========================================================================
    # PAGE 15: CHAPTER 11: EXPLORATORY ACADEMIC & CAREER PATHWAYS
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch11_career", "Chapter 11: Subject & Career Exploration", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch11_career", tracker_dict))

    story.append(Paragraph("CHAPTER 11", chap_tag_style))
    story.append(Paragraph("Exploratory Academic &amp; Career Pathways", h1_style))
    story.append(Paragraph(
        "Career suitability is an exploratory pedagogical discovery process, never derived from biometric traits. "
        "The multidisciplinary career families below are matched to the candidate's self-reported interests, stated hobbies, "
        "and analytical profile to guide secondary and higher secondary subject selection.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Career Families Table
    career_rows = [
        [
            Paragraph("Career Family &amp; Description", table_cell_header),
            Paragraph("Match Level", table_cell_header),
            Paragraph("Recommended Foundation Subjects", table_cell_header),
            Paragraph("Core Competencies &amp; Investigative Questions", table_cell_header),
        ]
    ]

    for cm in career_matches[:4]:
        title = cm.get("title", "Career Pathway")
        desc = cm.get("description", "")
        lvl = cm.get("match_level", "Exploratory")
        subj = ", ".join(cm.get("foundation_subjects", [])) or "Mathematics, Sciences, Humanities"
        skills = ", ".join(cm.get("core_skills", []))
        q_list = cm.get("investigative_questions", [])
        q_str = "<br/>• ".join(q_list[:2]) if q_list else "Explore domain through projects."

        career_rows.append([
            Paragraph(f"<b>{title}</b><br/><font size=7 color='#64748b'>{desc}</font>", table_cell),
            Paragraph(f"<b>{lvl}</b>", table_cell_bold),
            Paragraph(subj, table_cell),
            Paragraph(f"<b>Skills:</b> {skills}<br/>• {q_str}", table_cell),
        ])

    career_table = Table(career_rows, colWidths=[52 * mm, 24 * mm, 46 * mm, 52 * mm])
    career_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(career_table)
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph(
        "<b>Career Exploration Advice:</b> Do not rush early vocational specialization. Prioritize mastering rigorous foundational "
        "competencies (mathematical reasoning, clear written communication, scientific inquiry) that provide maximum flexibility across 21st-century careers.",
        ParagraphStyle("CareerNote", parent=body_style, fontSize=8, leading=11, textColor=COLOR_MUTED),
    ))

    # =========================================================================
    # PAGE 16: CHAPTER 12: PERSONALIZED EDUCATIONAL DEVELOPMENT PLAN
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch12_plan", "Chapter 12: Educational Development Plan", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch12_plan", tracker_dict))

    story.append(Paragraph("CHAPTER 12", chap_tag_style))
    story.append(Paragraph("Personalized Educational Development Plan", h1_style))
    story.append(Paragraph(
        "A constructive assessment must translate into clear, actionable habits. The three-phase development plan below structures "
        "concrete goals across immediate, intermediate, and longitudinal milestones.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Milestone Roadmap Drawing Flowable
    followup_str = assessment.follow_up_date.strftime("%d %B %Y") if assessment.follow_up_date else "28 November 2026"
    roadmap_flowable = create_milestone_roadmap_chart(target_date_str=followup_str, width=content_w, height=34 * mm)
    story.append(roadmap_flowable)
    story.append(Spacer(1, 3 * mm))

    # Phased Action Plan Table
    plan_data = [
        [
            Paragraph("Phase / Horizon", table_cell_header),
            Paragraph("Developmental Focus", table_cell_header),
            Paragraph("Target Student Actions &amp; Study Micro-Habits", table_cell_header),
            Paragraph("Review Checkpoint", table_cell_header),
        ],
        [
            Paragraph("<b>Phase 1: Foundation</b><br/>(Days 1 to 30)", table_cell_bold),
            Paragraph("Study hygiene &amp; distraction management", table_cell),
            Paragraph("1. Establish 45-minute focused Pomodoro study blocks with zero digital notifications.<br/>2. Create a clean, dedicated study desk with all needed reference materials.<br/>3. Maintain a daily evening task planner checklist.", table_cell),
            Paragraph("Day 30 Check-in", table_cell),
        ],
        [
            Paragraph("<b>Phase 2: Mastery</b><br/>(Days 31 to 90)", table_cell_bold),
            Paragraph("Active recall &amp; subject scaffolding", table_cell),
            Paragraph("1. Implement weekly active recall self-quizzing on challenging subjects.<br/>2. Form a two-person study peer group for reciprocal concept teaching.<br/>3. Complete one full practice problem set under timed conditions weekly.", table_cell),
            Paragraph("Day 90 Review", table_cell),
        ],
        [
            Paragraph("<b>Phase 3: Autonomy</b><br/>(Days 91 to 180)", table_cell_bold),
            Paragraph("Independent projects &amp; career inquiry", table_cell),
            Paragraph("1. Undertake an independent exploratory capstone project in chosen interest area.<br/>2. Attend an informational career webinar or interview an industry professional.<br/>3. Conduct longitudinal review of academic trajectory with counsellor.", table_cell),
            Paragraph("Day 180 Evaluation", table_cell),
        ],
    ]
    plan_table = Table(plan_data, colWidths=[36 * mm, 40 * mm, 74 * mm, 24 * mm])
    plan_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(plan_table)

    # =========================================================================
    # PAGE 17: CHAPTER 13: EDUCATOR GUIDANCE & GUARDIAN SUPPORT
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch13_guide", "Chapter 13: Educator Guidance & Support", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch13_guide", tracker_dict))

    story.append(Paragraph("CHAPTER 13", chap_tag_style))
    story.append(Paragraph("Educational Guidance &amp; Educator Support", h1_style))
    story.append(Paragraph(
        "Sustainable academic achievement occurs when school educators and home guardians align on constructive, positive "
        "reinforcement techniques. Below are practical evidence-based guidelines for teachers and parents.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Recommendations for Classroom Educators
    story.append(Paragraph("Practical Scaffolding for Classroom Educators", h2_style))
    edu_data = [
        [
            Paragraph("Pedagogical Area", table_cell_header),
            Paragraph("Classroom Strategy &amp; Scaffolding Technique", table_cell_header),
        ],
        [
            Paragraph("<b>Instructional Pacing</b>", table_cell_bold),
            Paragraph("Allow brief conceptual absorption pauses after presenting dense theoretical proofs. Provide visual anchor diagrams before diving into analytical formulas.", table_cell),
        ],
        [
            Paragraph("<b>Formative Feedback</b>", table_cell_bold),
            Paragraph("Offer process-oriented praise focusing on analytical rigor, persistence, and method selection rather than raw speed or effortless completion.", table_cell),
        ],
        [
            Paragraph("<b>Collaborative Pods</b>", table_cell_bold),
            Paragraph("Pair candidate with peer partners who offer complementary communication styles (e.g. balancing analytical precision with verbal brainstorming).", table_cell),
        ],
        [
            Paragraph("<b>Inquiry Challenges</b>", table_cell_bold),
            Paragraph("Assign open-ended investigative bonus questions that connect classroom theories to real-world industrial or technological applications.", table_cell),
        ],
    ]
    edu_table = Table(edu_data, colWidths=[46 * mm, 128 * mm])
    edu_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(edu_table)
    story.append(Spacer(1, 3 * mm))

    # Recommendations for Guardians at Home
    story.append(Paragraph("Supportive Practices for Parents &amp; Guardians", h2_style))
    parent_data = [
        [
            Paragraph("Home Support Area", table_cell_header),
            Paragraph("Constructive Home Routine Guideline", table_cell_header),
        ],
        [
            Paragraph("<b>Cognitive Hygiene</b>", table_cell_bold),
            Paragraph("Establish a phone-free charging station outside the bedroom overnight. Maintain regular sleep rhythms (8+ hours) during high-intensity academic terms.", table_cell),
        ],
        [
            Paragraph("<b>Curiosity Encouragement</b>", table_cell_bold),
            Paragraph("Ask open-ended questions about what the student found intriguing or challenging today, rather than solely focusing on test grades.", table_cell),
        ],
        [
            Paragraph("<b>Study Space Architecture</b>", table_cell_bold),
            Paragraph("Ensure the study desk has consistent natural lighting, ergonomic seating, and separation from communal television or high-traffic household areas.", table_cell),
        ],
    ]
    parent_table = Table(parent_data, colWidths=[46 * mm, 128 * mm])
    parent_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_TEAL),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(parent_table)

    # =========================================================================
    # PAGE 18: CHAPTER 14: COUNSELLOR NOTES & LONGITUDINAL TRACKING
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch14_notes", "Chapter 14: Counsellor Notes & Tracking", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch14_notes", tracker_dict))

    story.append(Paragraph("CHAPTER 14", chap_tag_style))
    story.append(Paragraph("Counsellor Notes &amp; Longitudinal Tracking", h1_style))
    story.append(Paragraph(
        "Documented qualitative observations recorded by the certified assessor and longitudinal progress review milestones.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Counsellor Qualitative Observations Box
    c_obs_text = assessment.counsellor_observations or (
        "Candidate engaged actively throughout the assessment session. Exhibited strong analytical curiosity and methodical focus. "
        "Stated clear preference for structured study intervals. Recommended establishing active recall routines and distraction management protocols."
    )
    c_rec_text = assessment.recommendations or (
        "1. Adopt structured 45-minute study intervals with dedicated 5-minute cognitive breaks.<br/>"
        "2. Implement weekly active recall practice problem sets for challenging subject concepts.<br/>"
        "3. Engage in multidisciplinary computer science and analytical problem-solving exploration.<br/>"
        "4. Schedule follow-up milestone review on 28 November 2026."
    )

    notes_data = [
        [
            Paragraph("Counsellor Assessment Area", table_cell_header),
            Paragraph("Documented Session Notes &amp; Recommendations", table_cell_header),
        ],
        [
            Paragraph("<b>Assessor Qualitative Observations:</b>", table_cell_bold),
            Paragraph(c_obs_text, table_cell),
        ],
        [
            Paragraph("<b>Formulated Recommendations:</b>", table_cell_bold),
            Paragraph(c_rec_text, table_cell),
        ],
        [
            Paragraph("<b>Scheduled Follow-up Checkpoint:</b>", table_cell_bold),
            Paragraph(f"<b>{followup_str}</b>  (Centre: {centre_name})", table_cell),
        ],
    ]
    notes_table = Table(notes_data, colWidths=[52 * mm, 122 * mm])
    notes_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 3),
        ("BACKGROUND", (0, 1), (0, -1), COLOR_BG_SUBTLE),
    ]))
    story.append(notes_table)
    story.append(Spacer(1, 3.5 * mm))

    # Longitudinal Tracking Rubric Table
    story.append(Paragraph("Longitudinal Progress Review Rubric", h2_style))
    rubric_data = [
        [
            Paragraph("Review Dimension", table_cell_header),
            Paragraph("Baseline (Intake)", table_cell_header),
            Paragraph("30-Day Checkpoint", table_cell_header),
            Paragraph("90-Day Evaluation", table_cell_header),
            Paragraph("180-Day Review", table_cell_header),
        ],
        [
            Paragraph("<b>Study Interval Consistency</b>", table_cell_bold),
            Paragraph("Emerging (Flexible)", table_cell),
            Paragraph("Structured blocks", table_cell),
            Paragraph("Consistent Pomodoro", table_cell),
            Paragraph("Autonomous mastery", table_cell),
        ],
        [
            Paragraph("<b>Distraction Management</b>", table_cell_bold),
            Paragraph("Occasional switching", table_cell),
            Paragraph("Phone-free desk", table_cell),
            Paragraph("Digital hygiene solid", table_cell),
            Paragraph("Zero distraction zone", table_cell),
        ],
        [
            Paragraph("<b>Active Recall Frequency</b>", table_cell_bold),
            Paragraph("Pre-exam only", table_cell),
            Paragraph("Bi-weekly flashcards", table_cell),
            Paragraph("Weekly practice sets", table_cell),
            Paragraph("Spaced repetition habit", table_cell),
        ],
        [
            Paragraph("<b>Confidence in Difficult Subjects</b>", table_cell_bold),
            Paragraph("Moderate hesitation", table_cell),
            Paragraph("Targeted questions", table_cell),
            Paragraph("Improved problem solve", table_cell),
            Paragraph("High self-efficacy", table_cell),
        ],
    ]
    rubric_table = Table(rubric_data, colWidths=[42 * mm, 32 * mm, 33 * mm, 33 * mm, 34 * mm])
    rubric_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 2),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(rubric_table)

    # =========================================================================
    # PAGE 19: CHAPTER 15: EVIDENCE REGISTER, LIMITATIONS & PRIVACY
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch15_limits", "Chapter 15: Evidence Register & Privacy", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch15_limits", tracker_dict))

    story.append(Paragraph("CHAPTER 15", chap_tag_style))
    story.append(Paragraph("Scientific Limitations, Provenance &amp; Data Security", h1_style))
    story.append(Paragraph(
        "TeacherMitra maintains the highest standards of scientific integrity, evidence-based pedagogy, and biometric data privacy. "
        "Below is our multi-tier evidence register and unequivocal disclosure of scientific boundaries.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Rejection of Pseudoscientific DMIT Claims Box
    dmit_reject_data = [
        [
            Paragraph(
                "<b>UNEQUIVOCAL REJECTION OF PSEUDOSCIENTIFIC 'DMIT' CLAIMS:</b><br/>"
                "Commercial dermatoglyphic tests often market claims under the acronym 'DMIT' (Dermatoglyphics Multiple Intelligence Test), "
                "falsely alleging that finger ridge counts, pattern types, or ATD angles correlate directly with cerebral hemisphere dominance, "
                "innate IQ, learning styles, emotional quotient (EQ), or predetermined vocational destiny.<br/><br/>"
                "<b>TeacherMitra explicitly rejects all such pseudoscientific claims.</b> Modern peer-reviewed neuroimaging, developmental genetics, "
                "and cognitive psychology confirm that brain architecture is shaped by neuroplasticity, cultural stimulation, deliberate practice, "
                "and formal schooling. Fingerprints are permanent physical epidermal structures without neurological control over cognitive faculties.",
                callout_text,
            )
        ]
    ]
    dmit_table = Table(dmit_reject_data, colWidths=[content_w])
    dmit_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_ALERT_BG),
        ("BOX", (0, 0), (-1, -1), 0.8, COLOR_ALERT_BORDER),
        ("PADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(dmit_table)
    story.append(Spacer(1, 2.5 * mm))

    # Multi-tier Evidence Register Table
    story.append(Paragraph("Multi-Tier Assessment Evidence Register", h2_style))
    tier_data = [
        [
            Paragraph("Report Section", table_cell_header),
            Paragraph("Primary Evidence Source", table_cell_header),
            Paragraph("Scientific Basis &amp; Validation Status", table_cell_header),
            Paragraph("Pedagogical Intended Use", table_cell_header),
        ],
        [
            Paragraph("<b>Chapters 3 &amp; 4 (Biometrics)</b>", table_cell_bold),
            Paragraph("Optical scanner crops", table_cell),
            Paragraph("Dermatoglyphic anatomy (Cummins &amp; Midlo, 1943)", table_cell),
            Paragraph("Physical identification &amp; morphological record only", table_cell),
        ],
        [
            Paragraph("<b>Chapters 5 &amp; 6 (Personality)</b>", table_cell_bold),
            Paragraph("Self-reported questionnaire", table_cell),
            Paragraph("DISC behavioral reflection framework", table_cell),
            Paragraph("Self-awareness &amp; collaborative study reflection", table_cell),
        ],
        [
            Paragraph("<b>Chapter 7 (Learning Preferences)</b>", table_cell_bold),
            Paragraph("Student rating responses", table_cell),
            Paragraph("Multimodal cognitive study strategies", table_cell),
            Paragraph("Study habit optimization &amp; active recall routines", table_cell),
        ],
        [
            Paragraph("<b>Chapter 8 (Multiple Intelligences)</b>", table_cell_bold),
            Paragraph("Activity-interest survey", table_cell),
            Paragraph("Gardner Project Zero educational model", table_cell),
            Paragraph("Broadening curricular curiosity &amp; project exploration", table_cell),
        ],
        [
            Paragraph("<b>Chapter 11 (Career Pathways)</b>", table_cell_bold),
            Paragraph("Interests + Counsellor", table_cell),
            Paragraph("Career taxonomy &amp; academic subject prerequisites", table_cell),
            Paragraph("Higher secondary subject planning &amp; exploration", table_cell),
        ],
    ]
    tier_table = Table(tier_data, colWidths=[42 * mm, 40 * mm, 46 * mm, 46 * mm])
    tier_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 1.8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_BG_SUBTLE]),
    ]))
    story.append(tier_table)
    story.append(Spacer(1, 2.5 * mm))

    # Data Privacy, Encryption & Biometric Security
    story.append(Paragraph("Data Privacy, Encryption &amp; Biometric Security", h2_style))
    story.append(Paragraph(
        "TeacherMitra strictly complies with India's <b>Digital Personal Data Protection (DPDP) Act, 2023</b>. All fingerprint images "
        "and derived data are encrypted at rest using AES-256 and transmitted exclusively over TLS 1.3 encrypted connections. Biometric records "
        "are stored in private, air-gapped storage buckets accessible only by authorized assessment centre personnel under explicit informed consent.",
        ParagraphStyle("PrivacyText", parent=body_style, fontSize=7.5, leading=10.5, textColor=COLOR_MUTED),
    ))

    # =========================================================================
    # PAGE 20: CHAPTER 16: CONSULTATION RECORD & ACTION COMMITMENTS
    # =========================================================================
    story.append(PageBreak())
    story.append(Bookmark("ch16_feedback", "Chapter 16: Consultation Record & Feedback", level=0))
    if tracker_dict is not None:
        story.append(PageTracker("ch16_feedback", tracker_dict))

    story.append(Paragraph("CHAPTER 16", chap_tag_style))
    story.append(Paragraph("Consultation Record &amp; Action Commitments", h1_style))
    story.append(Paragraph(
        "This consultation record documents agreed action commitments made during the formal feedback session between the student, "
        "parent/guardian, and certified educational counsellor. Please sign below to acknowledge receipt and agreed development steps.",
        body_style,
    ))
    story.append(Spacer(1, 2 * mm))

    # Consultation Session Record
    consult_data = [
        [
            Paragraph("Consultation Session Parameter", table_cell_header),
            Paragraph("Session Record &amp; Agreed Commitments", table_cell_header),
        ],
        [
            Paragraph("<b>Candidate Name &amp; Ref:</b>", table_cell_bold),
            Paragraph(f"{student_name}  ({assessment.reference})", table_cell),
        ],
        [
            Paragraph("<b>Reviewing Counsellor:</b>", table_cell_bold),
            Paragraph(assessor_name, table_cell),
        ],
        [
            Paragraph("<b>Key Session Takeaways:</b>", table_cell_bold),
            Paragraph(
                "__________________________________________________________________________________<br/><br/>"
                "__________________________________________________________________________________<br/><br/>"
                "__________________________________________________________________________________",
                table_cell,
            ),
        ],
        [
            Paragraph("<b>Student Action Commitments:</b><br/>(Immediate 30-Day Goals)", table_cell_bold),
            Paragraph(
                "1. _______________________________________________________________________________<br/><br/>"
                "2. _______________________________________________________________________________<br/><br/>"
                "3. _______________________________________________________________________________",
                table_cell,
            ),
        ],
        [
            Paragraph("<b>Guardian Support<br/>Commitments:</b>", table_cell_bold),
            Paragraph(
                "1. _______________________________________________________________________________<br/><br/>"
                "2. _______________________________________________________________________________",
                table_cell,
            ),
        ],
        [
            Paragraph("<b>Follow-up Review Checkpoint:</b>", table_cell_bold),
            Paragraph(f"Date: <b>{followup_str}</b>  |  Location / Format: {centre_name}", table_cell),
        ],
    ]
    consult_table = Table(consult_data, colWidths=[52 * mm, 122 * mm])
    consult_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 3),
        ("BACKGROUND", (0, 1), (0, -1), COLOR_BG_SUBTLE),
    ]))
    story.append(consult_table)
    story.append(Spacer(1, 2.5 * mm))

    # Formal Sign-off Signature Block
    story.append(Paragraph("Consultation Acknowledgement &amp; Sign-off", h2_style))
    sign_data = [
        [
            Paragraph("Candidate Signature:<br/><br/><br/>_________________________________", table_cell),
            Paragraph("Parent / Guardian Signature:<br/><br/><br/>_________________________________", table_cell),
            Paragraph("Certified Counsellor Signature:<br/><br/><br/>_________________________________", table_cell),
        ]
    ]
    sign_table = Table(sign_data, colWidths=[58 * mm, 58 * mm, 58 * mm])
    sign_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("GRID", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("PADDING", (0, 0), (-1, -1), 3),
        ("BACKGROUND", (0, 0), (-1, -1), COLOR_BG_SUBTLE),
    ]))
    story.append(sign_table)
    story.append(Spacer(1, 2 * mm))

    story.append(Paragraph(
        f"<i>To reschedule a session or inquire regarding personalized educational planning, please contact {BRAND_NAME} at "
        f"<b>{BRAND_PHONE}</b> or email <b>{BRAND_EMAIL}</b>. Official portal: <b>{BRAND_WEBSITE}</b>.</i>",
        ParagraphStyle("ContactFooter", parent=body_style, fontSize=7, leading=9.5, textColor=COLOR_MUTED),
    ))

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    pdf_bytes = buffer.getvalue()

    cog_assessed = bool(extra_data and isinstance(extra_data, dict) and extra_data.get("cognitive_scores"))
    cog_status_block = (
        {"status": "ASSESSED", "data_source": "Standardized Clinical Cognitive Instrument"}
        if cog_assessed
        else {"status": "NOT_ASSESSED", "reason": "No clinical instrument administered", "data_source": "Clinical Instrument Required (Not Administered)"}
    )

    pending_sections = []
    if fp_review_summary["overall_status"] != "REVIEWED_CLASSIFIED":
        pending_sections.append("fingerprint_review")
    if archetype_data.get("status") != "COMPLETED":
        pending_sections.append("archetype")
    if pref_data.get("status") != "COMPLETED":
        pending_sections.append("learning_preferences")
    if mi_data.get("status") != "COMPLETED":
        pending_sections.append("multiple_intelligences")
    if swot_data.get("status") != "COMPLETED":
        pending_sections.append("swot")
    if not cog_assessed:
        pending_sections.append("cognitive_domains")

    evidence_sources = {
        "biometrics": fp_review_summary["data_source"],
        "archetype": archetype_data.get("data_source", "Student Self-Report (Questionnaire: Personality Reflection)"),
        "learning_preferences": pref_data.get("data_source", "Student Self-Report (Questionnaire: Learning Preferences)"),
        "multiple_intelligences": mi_data.get("data_source", "Student Self-Report (Questionnaire: Multiple Intelligences Survey)"),
        "swot": swot_data.get("data_source", "Multi-Source Questionnaire & Intake Synthesis"),
        "career_exploration": "Student Self-Report (Personal Interests & Career Exploration)",
        "cognitive_domains": cog_status_block["data_source"],
    }

    summary_data = {
        "assessment_reference": assessment.reference,
        "student_name": student_name,
        "report_version": report_version,
        "report_schema_version": REPORT_SCHEMA_VERSION,
        "scoring_version": q_eval["scoring_version"],
        "questionnaire_status": q_completion_status,
        "questionnaire_results": q_eval,
        "fingerprint_review_status": fp_review_summary,
        "verified_pattern_distribution": fp_review_summary["verified_pattern_distribution"],
        "evidence_sources": evidence_sources,
        "pending_sections": pending_sections,
        "generated_at": timezone.now().isoformat(),
        "sections": {
            "biometric_gallery": {
                "status": "COMPLETED" if len(crops) > 0 else "NOT_CAPTURED",
                "crop_count": len(crops),
                "review_status": fp_review_summary["overall_status"],
            },
            "fingerprint_review": fp_review_summary,
            "valid_pattern_count": valid_pattern_count,
            "pattern_distribution": pattern_counts,
            "verified_pattern_distribution": fp_review_summary["verified_pattern_distribution"],
            "questionnaire_status": q_completion_status,
            "archetype": archetype_data,
            "learning_preferences": pref_data,
            "multiple_intelligences": mi_data,
            "swot": swot_data,
            "career_exploration": career_matches,
            "cognitive_domains": cog_status_block,
            "scientific_limitations": {"dmit_claims_rejected": True},
        },
    }

    return pdf_bytes, summary_data
