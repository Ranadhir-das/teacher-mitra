"""
TeacherMitra Official Brand & Identity System
Defines official branding constants, brand color palette, contact information,
and vector logo drawing primitives for PDF reports and printable sheets.
"""

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Rect, String, Polygon


# -----------------------------------------------------------------------------
# Official Organization & Brand Identity Metadata
# -----------------------------------------------------------------------------
BRAND_NAME = "TeacherMitra"
BRAND_SUBTITLE = "Student Assessment & Guidance"
BRAND_ADDRESS = "BB-71, Shantipally, Naskarhat, East Kolkata Twp, Kolkata, West Bengal 700107"
BRAND_ADDRESS_SHORT = "BB-71, Shantipally, Naskarhat, Kolkata 700107"
BRAND_WEBSITE = "https://teachermitra.com"
BRAND_EMAIL = "aspiring.designing@gmail.com"
BRAND_PHONE = "+91 9051773700"
BRAND_PHONE_DISPLAY = "+91 9051773700"


# -----------------------------------------------------------------------------
# Color Palette
# Primary Deep Blue, Subtle Teal Accent, Clean Neutrals
# -----------------------------------------------------------------------------
COLOR_PRIMARY = colors.HexColor("#1e3a8a")        # Deep Blue (Primary Brand)
COLOR_PRIMARY_DARK = colors.HexColor("#172554")   # Deep Blue 950
COLOR_SECONDARY = colors.HexColor("#0f172a")      # Slate 900 (Headings/Ink)
COLOR_TEAL = colors.HexColor("#0d9488")           # Teal 600 (Guidance Accent)
COLOR_TEAL_LIGHT = colors.HexColor("#14b8a6")     # Teal 500 (Highlights)
COLOR_TEAL_BG = colors.HexColor("#f0fdfa")        # Teal 50 (Accent background)
COLOR_TEAL_BORDER = colors.HexColor("#99f6e4")    # Teal 200 (Accent border)
COLOR_SKY = colors.HexColor("#0284c7")            # Sky Blue 600
COLOR_BODY = colors.HexColor("#334155")           # Slate 700 (Body text)
COLOR_MUTED = colors.HexColor("#64748b")          # Slate 500 (Muted text/labels)
COLOR_BORDER = colors.HexColor("#e2e8f0")         # Slate 200 (Subtle dividers)
COLOR_BORDER_CARD = colors.HexColor("#cbd5e1")    # Slate 300 (Card borders)
COLOR_BG_SUBTLE = colors.HexColor("#f8fafc")      # Slate 50 (Panel backgrounds)

COLOR_ALERT_BG = colors.HexColor("#fef2f2")       # Red 50
COLOR_ALERT_BORDER = colors.HexColor("#fca5a5")   # Red 300
COLOR_ALERT_TEXT = colors.HexColor("#991b1b")     # Red 800

COLOR_SUCCESS_BG = colors.HexColor("#f0fdf4")     # Green 50
COLOR_SUCCESS_BORDER = colors.HexColor("#bbf7d0") # Green 200
COLOR_SUCCESS_TEXT = colors.HexColor("#166534")   # Green 800

COLOR_INFO_BG = colors.HexColor("#fffbeb")        # Amber 50
COLOR_INFO_BORDER = colors.HexColor("#fcd34d")    # Amber 300
COLOR_INFO_TEXT = colors.HexColor("#92400e")      # Amber 800

COLOR_AMBER = colors.HexColor("#f59e0b")          # Amber 500
COLOR_AMBER_DARK = colors.HexColor("#d97706")     # Amber 600
COLOR_PURPLE = colors.HexColor("#7c3aed")         # Purple 600
COLOR_CORAL = colors.HexColor("#e11d48")          # Rose/Coral 600
COLOR_GREEN = colors.HexColor("#16a34a")          # Green 600


# -----------------------------------------------------------------------------
# Vector Logo Drawing Primitives
# -----------------------------------------------------------------------------

def draw_teachermitra_vector_badge(p, x, y, size=14 * mm):
    """
    Renders an original TeacherMitra vector emblem directly onto a ReportLab canvas.
    Consists of:
      - Deep Blue rounded badge container (#1e3a8a)
      - Subtle Teal foundation / guidance bar (#0d9488)
      - Guiding beacon diamond in bright teal (#14b8a6)
      - Crisp, centered 'TM' monogram in pure white (#ffffff)
    """
    radius = size * 0.22
    p.saveState()

    # 1. Badge container
    p.setFillColor(COLOR_PRIMARY)
    p.roundRect(x, y, size, size, radius, fill=1, stroke=0)

    # 2. Guidance foundation bar (subtle teal accent)
    p.setFillColor(COLOR_TEAL)
    bar_h = size * 0.11
    p.roundRect(x + size * 0.16, y + size * 0.12, size * 0.68, bar_h, size * 0.05, fill=1, stroke=0)

    # 3. Guiding beacon diamond (top right accent)
    d_x = x + size * 0.78
    d_y = y + size * 0.78
    d_s = size * 0.10
    p.setFillColor(COLOR_TEAL_LIGHT)
    path = p.beginPath()
    path.moveTo(d_x, d_y + d_s)
    path.lineTo(d_x + d_s, d_y)
    path.lineTo(d_x, d_y - d_s)
    path.lineTo(d_x - d_s, d_y)
    path.close()
    p.drawPath(path, fill=1, stroke=0)

    # 4. 'T' and 'M' vector geometric glyphs (pure vector shapes, zero font/text collisions)
    p.setFillColor(colors.white)
    # T glyph: top bar & stem
    p.rect(x + size * 0.22, y + size * 0.62, size * 0.26, size * 0.07, fill=1, stroke=0)
    p.rect(x + size * 0.32, y + size * 0.32, size * 0.07, size * 0.33, fill=1, stroke=0)

    # M glyph: two vertical legs and center V
    p.rect(x + size * 0.52, y + size * 0.32, size * 0.07, size * 0.37, fill=1, stroke=0)
    p.rect(x + size * 0.74, y + size * 0.32, size * 0.07, size * 0.37, fill=1, stroke=0)
    m_v = p.beginPath()
    m_v.moveTo(x + size * 0.59, y + size * 0.69)
    m_v.lineTo(x + size * 0.665, y + size * 0.46)
    m_v.lineTo(x + size * 0.74, y + size * 0.69)
    m_v.lineTo(x + size * 0.70, y + size * 0.69)
    m_v.lineTo(x + size * 0.665, y + size * 0.53)
    m_v.lineTo(x + size * 0.63, y + size * 0.69)
    m_v.close()
    p.drawPath(m_v, fill=1, stroke=0)

    p.restoreState()


def draw_teachermitra_logo(p, x, y, size=14 * mm, show_wordmark=True, subtitle=BRAND_SUBTITLE):
    """
    Draws the complete TeacherMitra brand identity (badge + wordmark + subtitle)
    onto a ReportLab canvas.
    """
    draw_teachermitra_vector_badge(p, x, y, size=size)

    if show_wordmark:
        text_x = x + size + 3.8 * mm
        p.saveState()
        p.setFillColor(COLOR_PRIMARY)
        p.setFont("Helvetica-Bold", size * 0.50)
        p.drawString(text_x, y + size * 0.52, BRAND_NAME)

        p.setFillColor(COLOR_TEAL)
        p.setFont("Helvetica-Bold", size * 0.26)
        p.drawString(text_x, y + size * 0.16, subtitle)
        p.restoreState()


def get_teachermitra_vector_badge_drawing(size=14 * mm):
    """
    Returns a scalable ReportLab Drawing Flowable containing the official
    TeacherMitra vector emblem (badge container, guidance foundation bar,
    beacon diamond, and white 'TM' vector monogram glyphs).
    """
    d = Drawing(size, size)
    radius = size * 0.22

    # 1. Badge container
    d.add(Rect(0, 0, size, size, rx=radius, ry=radius, fillColor=COLOR_PRIMARY, strokeColor=None))

    # 2. Guidance foundation bar
    d.add(Rect(
        size * 0.16,
        size * 0.12,
        size * 0.68,
        size * 0.10,
        rx=size * 0.04,
        ry=size * 0.04,
        fillColor=COLOR_TEAL,
        strokeColor=None,
    ))

    # 3. Guiding beacon diamond
    dx = size * 0.78
    dy = size * 0.78
    ds = size * 0.09
    d.add(Polygon(points=[dx, dy + ds, dx + ds, dy, dx, dy - ds, dx - ds, dy], fillColor=COLOR_TEAL_LIGHT, strokeColor=None))

    # 4. 'T' and 'M' vector geometric glyphs (pure vector shapes, zero font/text collisions)
    # T glyph: top crossbar & vertical stem
    d.add(Rect(size * 0.22, size * 0.62, size * 0.26, size * 0.07, fillColor=colors.white, strokeColor=None))
    d.add(Rect(size * 0.32, size * 0.32, size * 0.07, size * 0.33, fillColor=colors.white, strokeColor=None))

    # M glyph: two vertical legs and center V
    d.add(Rect(size * 0.52, size * 0.32, size * 0.07, size * 0.37, fillColor=colors.white, strokeColor=None))
    d.add(Rect(size * 0.74, size * 0.32, size * 0.07, size * 0.37, fillColor=colors.white, strokeColor=None))
    d.add(Polygon(points=[
        size * 0.58, size * 0.69,
        size * 0.665, size * 0.46,
        size * 0.75, size * 0.69,
        size * 0.70, size * 0.69,
        size * 0.665, size * 0.57,
        size * 0.63, size * 0.69,
    ], fillColor=colors.white, strokeColor=None))

    return d


def get_teachermitra_vector_drawing(size=16 * mm, show_wordmark=True, subtitle=BRAND_SUBTITLE, width=140 * mm, height=22 * mm):
    """
    Returns a scalable ReportLab Drawing Flowable suitable for inclusion in
    Platypus stories and tables.
    """
    d = Drawing(width, height)
    badge_size = size
    radius = badge_size * 0.22
    base_y = (height - badge_size) / 2.0

    # 1. Badge container
    d.add(Rect(0, base_y, badge_size, badge_size, rx=radius, ry=radius, fillColor=COLOR_PRIMARY, strokeColor=None))

    # 2. Guidance foundation bar
    d.add(Rect(
        badge_size * 0.16,
        base_y + badge_size * 0.12,
        badge_size * 0.68,
        badge_size * 0.11,
        rx=badge_size * 0.05,
        ry=badge_size * 0.05,
        fillColor=COLOR_TEAL,
        strokeColor=None,
    ))

    # 3. Guiding beacon diamond
    dx = badge_size * 0.78
    dy = base_y + badge_size * 0.78
    ds = badge_size * 0.10
    d.add(Polygon(points=[dx, dy + ds, dx + ds, dy, dx, dy - ds, dx - ds, dy], fillColor=COLOR_TEAL_LIGHT, strokeColor=None))

    # 4. TM Monogram
    d.add(String(
        badge_size * 0.48,
        base_y + badge_size * 0.31,
        "TM",
        fontName="Helvetica-Bold",
        fontSize=badge_size * 0.44,
        fillColor=colors.white,
        textAnchor="middle",
    ))

    if show_wordmark:
        tx = badge_size + 3.8 * mm
        d.add(String(tx, base_y + badge_size * 0.52, BRAND_NAME, fontName="Helvetica-Bold", fontSize=15, fillColor=COLOR_PRIMARY))
        d.add(String(tx, base_y + badge_size * 0.16, subtitle, fontName="Helvetica-Bold", fontSize=8.5, fillColor=COLOR_TEAL))

    return d
