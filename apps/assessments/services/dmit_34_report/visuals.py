"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report
Vector Charts, Editorial Illustrations & Static Asset Data-URI Engine
================================================================================
Generates razor-sharp inline SVG charts & editorial graphics plus cached
base64 data URIs for static TeacherMitra logos and bespoke illustrations
(zero external HTTP requests during Chromium PDF rendering).
"""

import base64
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import Any, Dict, List, Optional

from django.conf import settings


CLASSIC_IMG_DIR = Path(settings.BASE_DIR) / "static" / "assessments" / "classic_34" / "img"
BRAND_IMG_DIR = Path(settings.BASE_DIR) / "static" / "img"


@lru_cache(maxsize=64)
def load_static_image_uri(filename: str, from_brand_dir: bool = False) -> str:
    """Returns a base64 data URI for a local PNG/JPG image asset."""
    base_dir = BRAND_IMG_DIR if from_brand_dir else CLASSIC_IMG_DIR
    path = base_dir / filename
    if not path.is_file():
        return ""
    raw = path.read_bytes()
    ext = path.suffix.lower().lstrip(".")
    mime = "image/png" if ext == "png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(raw).decode('ascii')}"


def get_mi_photo_uri(mi_key: str) -> str:
    return load_static_image_uri(f"mi_{mi_key}.jpg")


def get_extra_photo_uri(extra_key: str) -> str:
    return load_static_image_uri(f"extra_{extra_key}.jpg")


def get_disc_photo_uri(disc_key: str) -> str:
    mapping = {
        "DOMINANT": "disc_eagle.jpg",
        "INFLUENTIAL": "disc_peacock.jpg",
        "COMPLIANT": "disc_owl.jpg",
        "STEADY": "disc_dove.jpg",
    }
    return load_static_image_uri(mapping.get(disc_key, "disc_eagle.jpg"))


# =============================================================================
# 1. PAGE 9–16: 8-BAR MULTIPLE INTELLIGENCES COMPARATIVE CHART
# =============================================================================

def render_mi_8bar_chart(mi_domains: List[Dict[str, Any]], highlight_key: str = "", is_bn: bool = False) -> str:
    """
    Clean 8-column color-coded vertical bar chart matching Pages 9–16 of the reference PDF,
    with crisp Y-axis gridlines, exact percentage labels above each bar, and a subtle
    golden spotlight ring on the active page's intelligence bar.
    """
    # Order matching reference chart: Inter, Visual, Kinesthetic, Musical, Intra, Logical, Language, Naturalist
    chart_order = [
        "interpersonal", "visual", "kinesthetic", "musical",
        "intrapersonal", "logical", "linguistic", "naturalist",
    ]
    by_key = {d["key"]: d for d in mi_domains}
    ordered = [by_key[k] for k in chart_order if k in by_key]

    w, h = 660, 178
    pad_l, pad_r, pad_t, pad_b = 52, 16, 22, 42
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    valid_vals = [d["pct"] for d in ordered if d["pct"] is not None]
    max_val = max(25.0, ((int(max(valid_vals)) // 5) + 2) * 5.0) if valid_vals else 25.0
    if max_val > 40.0:
        max_val = 45.0

    # Gridlines & Y-axis ticks (5 steps)
    lines = []
    step_count = 5
    for i in range(step_count + 1):
        val = (max_val / step_count) * i
        y = pad_t + plot_h - (val / max_val) * plot_h
        stroke = "#94a3b8" if i == 0 else "#e2e8f0"
        lines.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"/>')
        lines.append(
            f'<text x="{pad_l - 6}" y="{y + 3.5:.1f}" text-anchor="end" font-size="9.5" '
            f'fill="#475569" font-family="sans-serif">{val:.0f}%</text>'
        )

    # Bars
    n = len(ordered)
    slot_w = plot_w / max(1, n)
    bar_w = slot_w * 0.72
    bars_svg = []
    legend_svg = []

    for idx, dom in enumerate(ordered):
        cx = pad_l + slot_w * idx + slot_w / 2.0
        bx = cx - bar_w / 2.0
        pct = dom["pct"]
        is_hl = (dom["key"] == highlight_key)
        fill = dom["color"]

        if pct is not None:
            bh = max(3.0, (pct / max_val) * plot_h)
            by = pad_t + plot_h - bh
            if is_hl:
                bars_svg.append(
                    f'<rect x="{bx - 2.5:.1f}" y="{by - 2.5:.1f}" width="{bar_w + 5:.1f}" height="{bh + 4:.1f}" '
                    f'rx="4" fill="none" stroke="#f59e0b" stroke-width="2.4"/>'
                )
            bars_svg.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" '
                f'rx="3" fill="{fill}" opacity="{"1.0" if is_hl or not highlight_key else "0.86"}"/>'
            )
            lbl_y = max(13.0, by - 5.5)
            lbl_fw = "700" if is_hl else "600"
            lbl_col = "#0f172a" if is_hl else "#334155"
            bars_svg.append(
                f'<text x="{cx:.1f}" y="{lbl_y:.1f}" text-anchor="middle" font-size="9.8" '
                f'font-weight="{lbl_fw}" fill="{lbl_col}" font-family="sans-serif">{escape(dom["pct_str"])}</text>'
            )
        else:
            by = pad_t + plot_h - 14
            bars_svg.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="14" rx="2" fill="#e2e8f0"/>'
            )
            bars_svg.append(
                f'<text x="{cx:.1f}" y="{by - 4:.1f}" text-anchor="middle" font-size="9" fill="#94a3b8">—</text>'
            )

        # Color square + label below bar
        sq_x = cx - 22
        ly = pad_t + plot_h + 16
        legend_svg.append(
            f'<rect x="{cx - 4:.1f}" y="{pad_t + plot_h + 6:.1f}" width="8" height="8" rx="1.5" fill="{fill}"/>'
        )
        legend_svg.append(
            f'<text x="{cx:.1f}" y="{pad_t + plot_h + 27:.1f}" text-anchor="middle" font-size="9.5" '
            f'font-weight="{"700" if is_hl else "500"}" fill="{"#1e3a8a" if is_hl else "#334155"}" '
            f'font-family="sans-serif">{escape(dom["chart_label"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Multiple Intelligences Comparative Chart">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
      {''.join(lines)}
      <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#64748b" stroke-width="1.2"/>
      {''.join(bars_svg)}
      {''.join(legend_svg)}
    </svg>"""


# =============================================================================
# 2. PAGE 17: 10-BAR EXTRACURRICULAR VERTICAL CHART
# =============================================================================

def render_extracurricular_10bar_chart(extra_items: List[Dict[str, Any]]) -> str:
    w, h = 660, 224
    pad_l, pad_r, pad_t, pad_b = 50, 14, 24, 34
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b

    valid_vals = [it["pct"] for it in extra_items if it["pct"] is not None]
    max_val = max(14.0, ((int(max(valid_vals)) // 2) + 2) * 2.0) if valid_vals else 14.0

    grid = []
    steps = 7
    for i in range(steps + 1):
        val = (max_val / steps) * i
        y = pad_t + plot_h - (val / max_val) * plot_h
        stroke = "#64748b" if i == 0 else "#e2e8f0"
        grid.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w - pad_r}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"/>')
        grid.append(
            f'<text x="{pad_l - 6}" y="{y + 3.5:.1f}" text-anchor="end" font-size="9.5" '
            f'fill="#475569" font-family="sans-serif">{val:.0f}%</text>'
        )

    n = len(extra_items)
    slot_w = plot_w / max(1, n)
    bar_w = slot_w * 0.78
    bars = []
    for idx, it in enumerate(extra_items):
        cx = pad_l + slot_w * idx + slot_w / 2.0
        bx = cx - bar_w / 2.0
        pct = it["pct"]
        fill = it["color"]
        if pct is not None:
            bh = max(4.0, (pct / max_val) * plot_h)
            by = pad_t + plot_h - bh
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="3" fill="{fill}"/>')
            bars.append(
                f'<text x="{cx:.1f}" y="{max(13.0, by - 5.5):.1f}" text-anchor="middle" font-size="9.5" '
                f'font-weight="700" fill="#0f172a" font-family="sans-serif">{escape(it["pct_str"])}</text>'
            )
        else:
            bars.append(f'<rect x="{bx:.1f}" y="{pad_t + plot_h - 14:.1f}" width="{bar_w:.1f}" height="14" rx="2" fill="#e2e8f0"/>')
            bars.append(f'<text x="{cx:.1f}" y="{pad_t + plot_h - 18:.1f}" text-anchor="middle" font-size="9" fill="#94a3b8">—</text>')

        bars.append(f'<rect x="{cx - 10:.1f}" y="{pad_t + plot_h + 10:.1f}" width="8" height="8" rx="1.5" fill="{fill}"/>')
        bars.append(
            f'<text x="{cx + 2:.1f}" y="{pad_t + plot_h + 17.5:.1f}" text-anchor="start" font-size="10" '
            f'font-weight="700" fill="#1e293b" font-family="sans-serif">{it["id"]}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Extracurricular Activities Chart">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
      {''.join(grid)}
      <line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" stroke="#64748b" stroke-width="1.2"/>
      {''.join(bars)}
    </svg>"""


# =============================================================================
# 3. PAGE 18 & PAGE 32: DARK ISOMETRIC 3D QUOTIENTS BAR CHART (IQ, EQ, CQ, AQ)
# =============================================================================

def render_quotients_3d_chart(quotients: List[Dict[str, Any]], compact: bool = False) -> str:
    """
    Signature sleek dark-stage 3D isometric bar chart for IQ, EQ, CQ, AQ
    (matches Page 18 & Page 32 of reference PDF in razor-sharp vector SVG).
    """
    w = 340 if compact else 660
    h = 165 if compact else 260
    pad_l = 48 if compact else 82
    pad_r = 22 if compact else 54
    pad_t = 22 if compact else 32
    pad_b = 30 if compact else 44
    dx = 11 if compact else 20
    dy = 8 if compact else 14
    plot_w = w - pad_l - pad_r - dx
    plot_h = h - pad_t - pad_b - dy

    valid_vals = [q["pct"] for q in quotients if q["pct"] is not None]
    max_val = max(35.0, ((int(max(valid_vals)) // 5) + 2) * 5.0) if valid_vals else 40.0
    if max_val > 55.0:
        max_val = 60.0

    # 3D back wall & floor polygons
    x0, y0 = pad_l, pad_t + dy
    x1, y1 = pad_l + plot_w, pad_t + dy + plot_h
    stage = f"""
      <rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="#0b1120"/>
      <!-- Back wall -->
      <polygon points="{x0 + dx},{y0 - dy} {x1 + dx},{y0 - dy} {x1 + dx},{y1 - dy} {x0 + dx},{y1 - dy}" fill="#1e293b"/>
      <!-- Left side wall -->
      <polygon points="{x0},{y0} {x0 + dx},{y0 - dy} {x0 + dx},{y1 - dy} {x0},{y1}" fill="#172033"/>
      <!-- Floor -->
      <polygon points="{x0},{y1} {x0 + dx},{y1 - dy} {x1 + dx},{y1 - dy} {x1},{y1}" fill="#334155"/>
    """

    # Gridlines on back wall + Y ticks
    grid = []
    steps = 4 if compact else 7
    tick_fs = 8.5 if compact else 10.5
    for i in range(steps + 1):
        val = (max_val / steps) * i
        gy = y1 - (val / max_val) * plot_h
        grid.append(
            f'<polyline points="{x0},{gy:.1f} {x0 + dx},{gy - dy:.1f} {x1 + dx},{gy - dy:.1f}" '
            f'fill="none" stroke="#475569" stroke-width="0.7" opacity="0.7"/>'
        )
        grid.append(
            f'<text x="{x0 - 6}" y="{gy + 3:.1f}" text-anchor="end" font-size="{tick_fs}" '
            f'fill="#e2e8f0" font-family="sans-serif">{val:.0f}%</text>'
        )

    # 3D Bars
    n = len(quotients)
    slot_w = plot_w / max(1, n)
    bar_w = slot_w * 0.76
    bars = []
    leg = []
    val_fs = 9.2 if compact else 12.0

    for idx, q in enumerate(quotients):
        bx = x0 + slot_w * idx + (slot_w - bar_w) / 2.0
        pct = q["pct"]
        c_front = q["color"]
        c_top = q["top_color"]
        c_side = q["side_color"]
        if pct is not None:
            bh = max(5.0, (pct / max_val) * plot_h)
            by = y1 - bh
            # Front face
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" fill="{c_front}"/>')
            # Top face
            bars.append(
                f'<polygon points="{bx:.1f},{by:.1f} {bx + dx:.1f},{by - dy:.1f} '
                f'{bx + bar_w + dx:.1f},{by - dy:.1f} {bx + bar_w:.1f},{by:.1f}" fill="{c_top}"/>'
            )
            # Right side face
            bars.append(
                f'<polygon points="{bx + bar_w:.1f},{by:.1f} {bx + bar_w + dx:.1f},{by - dy:.1f} '
                f'{bx + bar_w + dx:.1f},{y1 - dy:.1f} {bx + bar_w:.1f},{y1:.1f}" fill="{c_side}"/>'
            )
            # Value label centered cleanly above top face
            bars.append(
                f'<text x="{bx + bar_w / 2.0 + dx * 0.4:.1f}" y="{by - dy - 4.5:.1f}" text-anchor="middle" '
                f'font-size="{val_fs}" font-weight="700" fill="#ffffff" font-family="sans-serif">{escape(q["pct_str"])}</text>'
            )
        else:
            bh = 14
            by = y1 - bh
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" fill="#475569"/>')
            bars.append(
                f'<text x="{bx + bar_w / 2.0:.1f}" y="{by - 6:.1f}" text-anchor="middle" '
                f'font-size="{val_fs}" fill="#94a3b8">—</text>'
            )

        # Bottom legend item
        lx = x0 + slot_w * idx + slot_w / 2.0 - (14 if compact else 18)
        ly = h - (12 if compact else 16)
        leg.append(f'<rect x="{lx:.1f}" y="{ly - 8:.1f}" width="9" height="9" rx="1.5" fill="{c_front}"/>')
        leg.append(
            f'<text x="{lx + 13:.1f}" y="{ly:.1f}" font-size="{9.5 if compact else 11.5}" '
            f'font-weight="700" fill="#f8fafc" font-family="sans-serif">{escape(q["code"])}</text>'
        )

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Quotients 3D Bar Chart">
      {stage}
      {''.join(grid)}
      {''.join(bars)}
      {''.join(leg)}
    </svg>"""


# =============================================================================
# 4. PAGE 23: 17-BAR HORIZONTAL CAREER SUITABILITY GRAPH
# =============================================================================

def render_career_17bar_graph(careers: List[Dict[str, Any]]) -> str:
    """
    Full-page 17-bar horizontal career suitability graph with crisp category names
    directly aligned on the left, colorful bars, and percentage labels at each bar tip.
    """
    # Display in reverse order matching Page 23 reference (Defense at top -> Music/Art at bottom)
    ordered = list(reversed(careers))
    w, h = 660, 560
    pad_l, pad_r, pad_t, pad_b = 152, 58, 18, 34
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    max_val = 16.0

    grid = []
    for tick in range(0, 17, 2):
        x = pad_l + (tick / max_val) * plot_w
        stroke = "#64748b" if tick == 0 else "#e2e8f0"
        grid.append(f'<line x1="{x:.1f}" y1="{pad_t}" x2="{x:.1f}" y2="{pad_t + plot_h}" stroke="{stroke}" stroke-width="1"/>')
        grid.append(
            f'<text x="{x:.1f}" y="{pad_t + plot_h + 18:.1f}" text-anchor="middle" font-size="9.5" '
            f'fill="#475569" font-family="sans-serif">{tick}%</text>'
        )

    n = len(ordered)
    row_h = plot_h / max(1, n)
    bar_h = row_h * 0.72
    rows = []

    for idx, c in enumerate(ordered):
        cy = pad_t + row_h * idx + row_h / 2.0
        by = cy - bar_h / 2.0
        pct = c["pct"]
        fill = c["color"]
        label = c["short_en"]

        # Category label on left
        rows.append(
            f'<text x="{pad_l - 8}" y="{cy + 3.8:.1f}" text-anchor="end" font-size="10.2" '
            f'font-weight="600" fill="#1e293b" font-family="sans-serif">{escape(label)}</text>'
        )
        if pct is not None:
            bw = max(6.0, min(plot_w, (pct / max_val) * plot_w))
            rows.append(
                f'<rect x="{pad_l}" y="{by:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" rx="3" fill="{fill}"/>'
            )
            rows.append(
                f'<text x="{pad_l + bw + 6:.1f}" y="{cy + 3.8:.1f}" text-anchor="start" font-size="10" '
                f'font-weight="700" fill="#0f172a" font-family="sans-serif">{escape(c["pct_str"])}</text>'
            )
        else:
            rows.append(f'<rect x="{pad_l}" y="{by:.1f}" width="24" height="{bar_h:.1f}" rx="3" fill="#e2e8f0"/>')
            rows.append(f'<text x="{pad_l + 30}" y="{cy + 3.8:.1f}" font-size="9.5" fill="#94a3b8">Pending</text>')

    return f"""<svg viewBox="0 0 {w} {h}" width="100%" height="auto" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="17-Category Career Suitability Graph">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="#ffffff" stroke="#cbd5e1" stroke-width="1"/>
      {''.join(grid)}
      <line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{w - pad_r}" y2="{pad_t + plot_h}" stroke="#64748b" stroke-width="1.2"/>
      {''.join(rows)}
    </svg>"""


# =============================================================================
# 5. PAGE 8 & PAGES 9–16: 8 RICH VECTOR EDITORIAL ILLUSTRATIONS FOR EACH MI
# =============================================================================

def render_mi_editorial_svg(mi_key: str, size: int = 128) -> str:
    """Returns a rich colorful multi-layered vector editorial illustration card for an MI domain."""
    art = {
        "intrapersonal": """
          <rect width="120" height="120" rx="14" fill="#eef2ff"/>
          <circle cx="60" cy="60" r="46" fill="#e0e7ff"/>
          <!-- Mirror reflection motif (calm mindful self-reflection & inner strength) -->
          <ellipse cx="60" cy="54" rx="28" ry="34" fill="#ffffff" stroke="#4338ca" stroke-width="4"/>
          <ellipse cx="60" cy="54" rx="22" ry="28" fill="#dbeafe"/>
          <!-- Compass / inner star & calm silhouette -->
          <circle cx="60" cy="43" r="10" fill="#312e81"/>
          <path d="M43 72 C46 58, 74 58, 77 72" fill="#4f46e5"/>
          <polygon points="60,16 62.5,22 69,22 63.8,25.8 65.8,32 60,28.2 54.2,32 56.2,25.8 51,22 57.5,22" fill="#f59e0b"/>
          <rect x="46" y="90" width="28" height="7" rx="3.5" fill="#4338ca"/>
          <rect x="56" y="84" width="8" height="8" fill="#4338ca"/>
        """,
        "interpersonal": """
          <rect width="120" height="120" rx="14" fill="#ecfeff"/>
          <circle cx="60" cy="60" r="46" fill="#cffafe"/>
          <!-- Three connected smiling peers & speech bubbles -->
          <circle cx="60" cy="42" r="11" fill="#0e7490"/>
          <path d="M44 74 C44 58, 76 58, 76 74 Z" fill="#0891b2"/>
          <circle cx="33" cy="52" r="9" fill="#0284c7"/>
          <path d="M20 80 C20 67, 46 67, 46 80 Z" fill="#38bdf8"/>
          <circle cx="87" cy="52" r="9" fill="#ea580c"/>
          <path d="M74 80 C74 67, 100 67, 100 80 Z" fill="#fb923c"/>
          <rect x="34" y="18" width="24" height="14" rx="7" fill="#ffffff" stroke="#0891b2" stroke-width="2"/>
          <rect x="64" y="21" width="24" height="14" rx="7" fill="#ffffff" stroke="#ea580c" stroke-width="2"/>
          <circle cx="42" cy="25" r="1.8" fill="#0891b2"/><circle cx="46" cy="25" r="1.8" fill="#0891b2"/><circle cx="50" cy="25" r="1.8" fill="#0891b2"/>
          <circle cx="72" cy="28" r="1.8" fill="#ea580c"/><circle cx="76" cy="28" r="1.8" fill="#ea580c"/><circle cx="80" cy="28" r="1.8" fill="#ea580c"/>
          <path d="M35 88 Q60 100 85 88" fill="none" stroke="#0e7490" stroke-width="3.5" stroke-linecap="round"/>
        """,
        "logical": """
          <rect width="120" height="120" rx="14" fill="#fef2f2"/>
          <circle cx="60" cy="60" r="46" fill="#fee2e2"/>
          <!-- Scientific blueprint, gears, geometry & math symbols -->
          <rect x="24" y="26" width="72" height="58" rx="8" fill="#ffffff" stroke="#991b1b" stroke-width="2.5"/>
          <line x1="24" y1="42" x2="96" y2="42" stroke="#fecaca" stroke-width="1.5"/>
          <line x1="48" y1="26" x2="48" y2="84" stroke="#fecaca" stroke-width="1.5"/>
          <line x1="72" y1="26" x2="72" y2="84" stroke="#fecaca" stroke-width="1.5"/>
          <polyline points="30,74 44,58 58,64 74,44 88,36" fill="none" stroke="#dc2626" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="44" cy="58" r="3.5" fill="#1e3a8a"/>
          <circle cx="58" cy="64" r="3.5" fill="#1e3a8a"/>
          <circle cx="74" cy="44" r="3.5" fill="#1e3a8a"/>
          <circle cx="88" cy="36" r="4" fill="#f59e0b"/>
          <circle cx="38" cy="92" r="12" fill="#1e3a8a"/>
          <text x="38" y="96.5" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff" font-family="sans-serif">π</text>
          <circle cx="64" cy="92" r="12" fill="#dc2626"/>
          <text x="64" y="96.5" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff" font-family="sans-serif">Σ</text>
          <circle cx="90" cy="92" r="12" fill="#0d9488"/>
          <text x="90" y="96.5" text-anchor="middle" font-size="13" font-weight="700" fill="#ffffff" font-family="sans-serif">=</text>
        """,
        "visual": """
          <rect width="120" height="120" rx="14" fill="#fff1f2"/>
          <circle cx="60" cy="60" r="46" fill="#ffe4e6"/>
          <!-- Artist palette, prism & 3D cube -->
          <path d="M60 22 C35 22, 20 40, 22 62 C24 82, 42 96, 62 94 C72 93, 76 86, 72 80 C68 74, 74 68, 82 68 C94 68, 98 58, 96 46 C93 30, 78 22, 60 22 Z" fill="#fef3c7" stroke="#b91c1c" stroke-width="2.5"/>
          <circle cx="44" cy="42" r="7" fill="#ef4444"/>
          <circle cx="62" cy="36" r="7" fill="#f59e0b"/>
          <circle cx="79" cy="45" r="7" fill="#10b981"/>
          <circle cx="38" cy="60" r="7" fill="#2563eb"/>
          <circle cx="52" cy="75" r="6" fill="#7c3aed"/>
          <!-- Paintbrush -->
          <line x1="70" y1="88" x2="100" y2="26" stroke="#7c2d12" stroke-width="5" stroke-linecap="round"/>
          <path d="M97 22 L106 16 L104 28 Z" fill="#0ea5e9"/>
        """,
        "kinesthetic": """
          <rect width="120" height="120" rx="14" fill="#fff7ed"/>
          <circle cx="60" cy="60" r="46" fill="#ffedd5"/>
          <!-- Dynamic athlete / gymnast + gear craftsmanship -->
          <circle cx="62" cy="28" r="10" fill="#ea580c"/>
          <path d="M62 40 L54 66 L36 86" fill="none" stroke="#c2410c" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M54 66 L74 74 L86 92" fill="none" stroke="#ea580c" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M32 48 L60 44 L88 34" fill="none" stroke="#1e3a8a" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="28" cy="90" r="9" fill="#0d9488"/>
          <circle cx="94" cy="54" r="7" fill="#f59e0b"/>
          <path d="M22 68 Q34 62 42 68" fill="none" stroke="#fb923c" stroke-width="2.5" stroke-dasharray="3 3"/>
        """,
        "linguistic": """
          <rect width="120" height="120" rx="14" fill="#f0f9ff"/>
          <circle cx="60" cy="60" r="46" fill="#e0f2fe"/>
          <!-- Open book, fountain pen & sparkling dialogue -->
          <path d="M20 44 Q40 36 60 46 L60 88 Q40 78 20 86 Z" fill="#ffffff" stroke="#0284c7" stroke-width="2.5"/>
          <path d="M100 44 Q80 36 60 46 L60 88 Q80 78 100 86 Z" fill="#f8fafc" stroke="#0284c7" stroke-width="2.5"/>
          <line x1="28" y1="54" x2="52" y2="54" stroke="#94a3b8" stroke-width="2"/>
          <line x1="28" y1="62" x2="52" y2="62" stroke="#94a3b8" stroke-width="2"/>
          <line x1="28" y1="70" x2="48" y2="70" stroke="#94a3b8" stroke-width="2"/>
          <line x1="68" y1="54" x2="92" y2="54" stroke="#94a3b8" stroke-width="2"/>
          <line x1="68" y1="62" x2="92" y2="62" stroke="#94a3b8" stroke-width="2"/>
          <line x1="68" y1="70" x2="88" y2="70" stroke="#94a3b8" stroke-width="2"/>
          <!-- Quill pen -->
          <path d="M62 42 L88 18 C94 24 88 34 74 40 Z" fill="#ea580c"/>
          <line x1="60" y1="45" x2="86" y2="20" stroke="#1e3a8a" stroke-width="2.5"/>
          <rect x="24" y="18" width="32" height="16" rx="8" fill="#0284c7"/>
          <text x="40" y="30" text-anchor="middle" font-size="10" font-weight="700" fill="#ffffff" font-family="sans-serif">A-Z</text>
        """,
        "musical": """
          <rect width="120" height="120" rx="14" fill="#eff6ff"/>
          <circle cx="60" cy="60" r="46" fill="#dbeafe"/>
          <!-- Colorful treble & beamed notes + sound wave -->
          <path d="M22 62 Q32 42 42 62 T62 62 T82 62 T102 62" fill="none" stroke="#93c5fd" stroke-width="3.5" stroke-linecap="round"/>
          <path d="M44 76 L44 34 L82 26 L82 68" fill="none" stroke="#1d4ed8" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
          <line x1="44" y1="44" x2="82" y2="36" stroke="#1d4ed8" stroke-width="4"/>
          <ellipse cx="37" cy="78" rx="10" ry="7.5" transform="rotate(-18 37 78)" fill="#1d4ed8"/>
          <ellipse cx="75" cy="70" rx="10" ry="7.5" transform="rotate(-18 75 70)" fill="#ea580c"/>
          <circle cx="92" cy="86" r="6" fill="#0d9488"/>
          <circle cx="28" cy="36" r="5" fill="#f59e0b"/>
        """,
        "naturalist": """
          <rect width="120" height="120" rx="14" fill="#f0fdf4"/>
          <circle cx="60" cy="60" r="46" fill="#dcfce7"/>
          <!-- Sun, lush green mountain, sprouting botanical leaves & butterfly -->
          <circle cx="84" cy="32" r="11" fill="#f59e0b"/>
          <path d="M18 86 L46 48 L70 76 L84 58 L104 86 Z" fill="#16a34a"/>
          <path d="M18 86 L46 48 L58 64 L40 86 Z" fill="#15803d"/>
          <path d="M56 96 L56 58" stroke="#166534" stroke-width="4" stroke-linecap="round"/>
          <path d="M56 72 C40 66, 36 52, 54 58 Z" fill="#22c55e"/>
          <path d="M56 64 C72 56, 78 44, 58 50 Z" fill="#4ade80"/>
          <circle cx="34" cy="38" r="5" fill="#38bdf8"/>
          <circle cx="41" cy="34" r="4" fill="#0284c7"/>
        """,
    }
    inner = art.get(mi_key, art["logical"])
    return f'<svg viewBox="0 0 120 120" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


# =============================================================================
# 6. PAGE 17: 10 EXTRACURRICULAR ILLUSTRATED SVG CARDS
# =============================================================================

def render_extracurricular_icon_svg(key: str) -> str:
    icons = {
        "dance": """
          <rect width="90" height="72" rx="8" fill="#ecfeff"/>
          <circle cx="45" cy="18" r="7" fill="#0e7490"/>
          <path d="M24 30 Q45 22 66 26" stroke="#0891b2" stroke-width="4.5" fill="none" stroke-linecap="round"/>
          <polygon points="45,26 30,52 60,52" fill="#0e7490"/>
          <line x1="39" y1="52" x2="34" y2="66" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>
          <line x1="51" y1="52" x2="58" y2="64" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>
        """,
        "instrumental": """
          <rect width="90" height="72" rx="8" fill="#fef2f2"/>
          <line x1="52" y1="28" x2="74" y2="10" stroke="#7c2d12" stroke-width="5" stroke-linecap="round"/>
          <circle cx="36" cy="48" r="15" fill="#b91c1c"/>
          <circle cx="48" cy="36" r="10" fill="#dc2626"/>
          <circle cx="40" cy="44" r="4.5" fill="#fef3c7"/>
        """,
        "singing": """
          <rect width="90" height="72" rx="8" fill="#fff7ed"/>
          <rect x="38" y="14" width="14" height="24" rx="7" fill="#c2410c"/>
          <path d="M31 32 A14 14 0 0 0 59 32" fill="none" stroke="#1e293b" stroke-width="3"/>
          <line x1="45" y1="46" x2="45" y2="60" stroke="#1e293b" stroke-width="3.5"/>
          <line x1="34" y1="60" x2="56" y2="60" stroke="#1e293b" stroke-width="3.5" stroke-linecap="round"/>
          <circle cx="68" cy="22" r="4" fill="#ea580c"/><line x1="72" y1="22" x2="72" y2="10" stroke="#ea580c" stroke-width="2.5"/>
        """,
        "acting": """
          <rect width="90" height="72" rx="8" fill="#eff6ff"/>
          <path d="M18 18 H46 V38 C46 50 32 56 32 56 C32 56 18 50 18 38 Z" fill="#facc15" stroke="#1d4ed8" stroke-width="2"/>
          <path d="M44 24 H72 V44 C72 56 58 62 58 62 C58 62 44 56 44 44 Z" fill="#c084fc" stroke="#4338ca" stroke-width="2"/>
          <path d="M25 40 Q32 47 39 40" stroke="#1e293b" stroke-width="2.2" fill="none"/>
          <path d="M51 49 Q58 43 65 49" stroke="#1e293b" stroke-width="2.2" fill="none"/>
        """,
        "swimming": """
          <rect width="90" height="72" rx="8" fill="#eef2ff"/>
          <circle cx="56" cy="28" r="8" fill="#3b3a6d"/>
          <path d="M22 40 L46 32 L64 42" stroke="#2563eb" stroke-width="5" fill="none" stroke-linecap="round"/>
          <path d="M12 52 Q24 44 36 52 T60 52 T84 52" fill="none" stroke="#0284c7" stroke-width="3.5"/>
          <path d="M12 62 Q24 54 36 62 T60 62 T84 62" fill="none" stroke="#38bdf8" stroke-width="3"/>
        """,
        "riding": """
          <rect width="90" height="72" rx="8" fill="#f0fdf4"/>
          <path d="M24 52 C24 36 38 30 56 32 L68 18 L74 24 L64 40 L64 60 H56 V48 H34 V60 H26 Z" fill="#7f1d1d"/>
          <circle cx="44" cy="22" r="6" fill="#0d9488"/>
          <line x1="14" y1="62" x2="78" y2="62" stroke="#16a34a" stroke-width="3" stroke-linecap="round"/>
        """,
        "chess": """
          <rect width="90" height="72" rx="8" fill="#f0f9ff"/>
          <path d="M30 58 H62 L58 50 H34 Z" fill="#0284c7"/>
          <path d="M36 50 L40 32 L32 34 L36 20 L52 14 L58 24 L52 34 L56 50 Z" fill="#1e3a8a"/>
          <circle cx="48" cy="22" r="2.2" fill="#ffffff"/>
        """,
        "cue_sports": """
          <rect width="90" height="72" rx="8" fill="#fdf2f8"/>
          <circle cx="45" cy="36" r="24" fill="#15803d"/>
          <circle cx="38" cy="32" r="7" fill="#dc2626"/>
          <circle cx="52" cy="32" r="7" fill="#f59e0b"/>
          <circle cx="45" cy="44" r="7" fill="#ffffff"/>
          <line x1="14" y1="60" x2="36" y2="48" stroke="#92400e" stroke-width="4" stroke-linecap="round"/>
        """,
        "languages": """
          <rect width="90" height="72" rx="8" fill="#fff7ed"/>
          <circle cx="45" cy="36" r="22" fill="#dbeafe" stroke="#ea580c" stroke-width="2.5"/>
          <ellipse cx="45" cy="36" rx="10" ry="22" fill="none" stroke="#0284c7" stroke-width="1.8"/>
          <line x1="23" y1="36" x2="67" y2="36" stroke="#0284c7" stroke-width="1.8"/>
          <rect x="46" y="10" width="32" height="16" rx="6" fill="#ea580c"/>
          <text x="62" y="21.5" text-anchor="middle" font-size="9" font-weight="700" fill="#ffffff" font-family="sans-serif">ABC</text>
        """,
        "painting": """
          <rect width="90" height="72" rx="8" fill="#eef2ff"/>
          <rect x="22" y="14" width="46" height="36" rx="4" fill="#ffffff" stroke="#4f46e5" stroke-width="2.5"/>
          <path d="M24 46 L38 28 L48 38 L56 30 L66 46 Z" fill="#10b981"/>
          <circle cx="56" cy="22" r="4.5" fill="#f59e0b"/>
          <line x1="34" y1="50" x2="26" y2="66" stroke="#7c2d12" stroke-width="3"/>
          <line x1="56" y1="50" x2="64" y2="66" stroke="#7c2d12" stroke-width="3"/>
        """,
    }
    inner = icons.get(key, icons["chess"])
    return f'<svg viewBox="0 0 90 72" width="100%" height="74" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'


# =============================================================================
# 7. PAGE 29: 4 DISC + BIRD PROFILE ILLUSTRATED CARDS
# =============================================================================

def render_disc_bird_svg(disc_key: str) -> str:
    """Clean custom editorial Bird-DISC emblem icon."""
    svgs = {
        "DOMINANT": """
          <circle cx="42" cy="42" r="38" fill="#fee2e2" stroke="#dc2626" stroke-width="2.5"/>
          <!-- Bold Eagle crest -->
          <path d="M18 46 Q34 22 64 26 Q54 38 66 48 Q46 44 36 58 Q30 46 18 46 Z" fill="#dc2626"/>
          <polygon points="62,26 72,30 62,34" fill="#f59e0b"/>
          <circle cx="54" cy="31" r="2.5" fill="#ffffff"/>
          <text x="42" y="70" text-anchor="middle" font-size="8.2" font-weight="800" fill="#991b1b" font-family="sans-serif">EAGLE • D</text>
        """,
        "INFLUENTIAL": """
          <circle cx="42" cy="42" r="38" fill="#f3e8ff" stroke="#7c3aed" stroke-width="2.5"/>
          <!-- Radiant Peacock fan -->
          <path d="M42 54 L20 28 A26 26 0 0 1 64 28 Z" fill="#7c3aed"/>
          <circle cx="30" cy="30" r="4" fill="#06b6d4"/>
          <circle cx="42" cy="24" r="4" fill="#f59e0b"/>
          <circle cx="54" cy="30" r="4" fill="#10b981"/>
          <circle cx="42" cy="44" r="9" fill="#5b21b6"/>
          <text x="42" y="70" text-anchor="middle" font-size="7.6" font-weight="800" fill="#5b21b6" font-family="sans-serif">PEACOCK • I</text>
        """,
        "COMPLIANT": """
          <circle cx="42" cy="42" r="38" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2.5"/>
          <!-- Wise Owl with glasses -->
          <ellipse cx="42" cy="44" rx="18" ry="20" fill="#1e3a8a"/>
          <circle cx="35" cy="38" r="6.5" fill="#ffffff" stroke="#60a5fa" stroke-width="1.8"/>
          <circle cx="49" cy="38" r="6.5" fill="#ffffff" stroke="#60a5fa" stroke-width="1.8"/>
          <circle cx="35" cy="38" r="2.6" fill="#0f172a"/>
          <circle cx="49" cy="38" r="2.6" fill="#0f172a"/>
          <polygon points="42,42 39,48 45,48" fill="#f59e0b"/>
          <text x="42" y="70" text-anchor="middle" font-size="8.2" font-weight="800" fill="#1e3a8a" font-family="sans-serif">OWL • C</text>
        """,
        "STEADY": """
          <circle cx="42" cy="42" r="38" fill="#dcfce7" stroke="#15803d" stroke-width="2.5"/>
          <!-- Peaceful Dove with olive leaf -->
          <path d="M22 48 C26 30, 44 26, 58 34 C50 42, 54 52, 40 54 C30 55, 24 52, 22 48 Z" fill="#15803d"/>
          <path d="M56 34 Q64 30 66 36" fill="none" stroke="#16a34a" stroke-width="2.5"/>
          <circle cx="51" cy="34" r="2" fill="#ffffff"/>
          <text x="42" y="70" text-anchor="middle" font-size="8.2" font-weight="800" fill="#166534" font-family="sans-serif">DOVE • S</text>
        """,
    }
    return f'<svg viewBox="0 0 84 84" width="70" height="70" xmlns="http://www.w3.org/2000/svg">{svgs[disc_key]}</svg>'


# =============================================================================
# 8. PAGE 32: "THIS IS ME" CENTERPIECE DISCOVERY MEDALLION
# =============================================================================

def render_this_is_me_centerpiece(initials: str) -> str:
    safe_init = escape(initials[:2].upper())
    return f"""<svg viewBox="0 0 140 156" width="128" height="142" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="tmMedGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#1e3a8a"/>
          <stop offset="55%" stop-color="#2563eb"/>
          <stop offset="100%" stop-color="#0d9488"/>
        </linearGradient>
      </defs>
      <!-- Radiating 8-domain rings -->
      <circle cx="70" cy="78" r="62" fill="#eff6ff" stroke="#bfdbfe" stroke-width="2" stroke-dasharray="5 4"/>
      <circle cx="70" cy="78" r="48" fill="url(#tmMedGrad)"/>
      <circle cx="70" cy="78" r="41" fill="none" stroke="#ffffff" stroke-width="1.8" opacity="0.6"/>
      <text x="70" y="88" text-anchor="middle" font-size="28" font-weight="800" fill="#ffffff" font-family="sans-serif">{safe_init}</text>
      <!-- 8 colored dots around circle -->
      <circle cx="70" cy="14" r="5.5" fill="#3b3a6d"/>
      <circle cx="115" cy="33" r="5.5" fill="#0e7490"/>
      <circle cx="134" cy="78" r="5.5" fill="#dc2626"/>
      <circle cx="115" cy="123" r="5.5" fill="#ea580c"/>
      <circle cx="70" cy="142" r="5.5" fill="#1d4ed8"/>
      <circle cx="25" cy="123" r="5.5" fill="#15803d"/>
      <circle cx="6" cy="78" r="5.5" fill="#0284c7"/>
      <circle cx="25" cy="33" r="5.5" fill="#7c3aed"/>
    </svg>"""
