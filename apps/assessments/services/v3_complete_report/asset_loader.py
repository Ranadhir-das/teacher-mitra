"""
TeacherMitra V3 Final 34-Page Report — Bilingual Static SVG Asset Loader & Manifest
===================================================================================
Loads committed, original in-house SVG cartoon illustrations and vector icons
directly from `static/assessments/v3/illustrations/{en,bn}/` and `icons/`.

Inlines committed SVG artwork with scoped `<defs>` IDs so Chromium applies the
document's embedded Noto Sans / Noto Sans Bengali `@font-face` rules directly
(full HarfBuzz Bengali conjunct shaping + selectable, measurable vector text)
with ZERO external network fetches and ZERO AI-generated artwork.
"""

import base64
import html as html_lib
import re
from pathlib import Path
from typing import Dict, List

V3_STATIC_ASSET_ROOT = Path(__file__).resolve().parents[4] / "static" / "assessments" / "v3"
V3_ILLUSTRATIONS_DIR = V3_STATIC_ASSET_ROOT / "illustrations"
V3_ICONS_DIR = V3_STATIC_ASSET_ROOT / "icons"

_ILLUSTRATION_SPECS = [
    ("cover_hero.svg", "illustration", "1"),
    ("learning_journey.svg", "illustration", "2"),
    ("student_profile.svg", "illustration", "3"),
    ("scientific_method.svg", "diagram", "6"),
    ("fingerprint_education.svg", "illustration", "7"),
    ("fp_ref_arch.svg", "synthetic_reference_diagram", "9,10 (Synthetic Previews Only)"),
    ("fp_ref_loop.svg", "synthetic_reference_diagram", "9,10 (Synthetic Previews Only)"),
    ("fp_ref_whorl.svg", "synthetic_reference_diagram", "9,10 (Synthetic Previews Only)"),
    ("study_habits.svg", "illustration", "13"),
    ("bird_reflection.svg", "illustration", "14"),
    ("learning_support.svg", "diagram", "15"),
    ("domain_linguistic_logical.svg", "illustration", "17"),
    ("domain_visual_kinesthetic.svg", "illustration", "18"),
    ("domain_musical_interpersonal.svg", "illustration", "19"),
    ("domain_intrapersonal_naturalistic.svg", "illustration", "20"),
    ("extracurricular_clubs.svg", "illustration", "21"),
    ("classroom_subjects.svg", "illustration", "22"),
    ("academic_pathways.svg", "diagram", "23"),
    ("career_families.svg", "illustration", "25"),
    ("strengths_growth.svg", "illustration", "28"),
    ("action_plan_steps.svg", "diagram", "30"),
    ("family_guidance.svg", "illustration", "32"),
    ("teacher_guidance.svg", "illustration", "33"),
    ("completion_signoff.svg", "illustration", "34"),
]

_ICON_SPECS = [
    ("book.svg", "2,11,22"),
    ("brain_growth.svg", "5,27,28"),
    ("compass.svg", "4,24,25"),
    ("fingerprint.svg", "7,8,9,10"),
    ("palette.svg", "18,21"),
    ("music.svg", "19"),
    ("leaf.svg", "20"),
    ("trophy.svg", "26,31"),
    ("calendar.svg", "30"),
    ("family.svg", "32"),
    ("teacher.svg", "33"),
    ("shield_check.svg", "6,34"),
]

ASSET_REGISTER: List[Dict[str, object]] = []
for _fn, _cat, _pgs in _ILLUSTRATION_SPECS:
    for _lg in ("en", "bn"):
        ASSET_REGISTER.append({
            "file": f"illustrations/{_lg}/{_fn}",
            "category": _cat,
            "language": _lg.upper(),
            "pages": _pgs,
            "source": "TeacherMitra Programmatically Authored Original Vector SVG",
            "ai_generated": False,
            "license": "Proprietary — TeacherMitra Original",
        })
for _fn, _pgs in _ICON_SPECS:
    ASSET_REGISTER.append({
        "file": f"icons/{_fn}",
        "category": "icon",
        "language": "UNIVERSAL",
        "pages": _pgs,
        "source": "TeacherMitra Programmatically Authored Original Vector SVG",
        "ai_generated": False,
        "license": "Proprietary — TeacherMitra Original",
    })

_DATA_URI_CACHE: Dict[str, str] = {}
_INLINE_SVG_CACHE: Dict[str, str] = {}


def _resolve_safe_path(relative_path: str) -> Path:
    target = (V3_STATIC_ASSET_ROOT / relative_path).resolve()
    if not str(target).startswith(str(V3_STATIC_ASSET_ROOT.resolve())):
        raise ValueError(f"Invalid asset path outside v3 static root: {relative_path}")
    if not target.is_file():
        raise FileNotFoundError(f"Missing TeacherMitra V3 SVG asset: {target}")
    return target


def load_static_svg_data_uri(relative_path: str) -> str:
    """Returns a base64 `data:image/svg+xml;base64,...` URI for a committed SVG asset."""
    cached = _DATA_URI_CACHE.get(relative_path)
    if cached:
        return cached
    target = _resolve_safe_path(relative_path)
    uri = "data:image/svg+xml;base64," + base64.b64encode(target.read_bytes()).decode("ascii")
    _DATA_URI_CACHE[relative_path] = uri
    return uri


def load_static_svg_inline(relative_path: str, css_class: str = "v34-illus-svg", style: str = "") -> str:
    """
    Loads a committed local SVG file and prepares it for direct inline embedding
    inside the report HTML (stripping the XML declaration and scoping internal
    `<defs>` IDs so multiple SVGs on the document never collide).
    """
    cache_key = f"{relative_path}|{css_class}|{style}"
    cached = _INLINE_SVG_CACHE.get(cache_key)
    if cached:
        return cached

    target = _resolve_safe_path(relative_path)
    raw = target.read_text(encoding="utf-8")
    raw = re.sub(r"<\?xml[^>]*\?>\s*", "", raw, count=1).strip()

    # Scope internal IDs (e.g., id="skyBg" -> id="v34_en_cover_hero_skyBg")
    prefix = "v34_" + re.sub(r"[^a-zA-Z0-9]+", "_", relative_path).strip("_") + "_"
    found_ids = re.findall(r'\bid="([^"]+)"', raw)
    for orig_id in set(found_ids):
        scoped = prefix + orig_id
        raw = raw.replace(f'id="{orig_id}"', f'id="{scoped}"')
        raw = raw.replace(f"url(#{orig_id})", f"url(#{scoped})")
        raw = raw.replace(f'href="#{orig_id}"', f'href="#{scoped}"')

    extra_attrs = (
        f' class="{html_lib.escape(css_class)}" '
        f'preserveAspectRatio="xMidYMid meet" '
        f'data-asset="{html_lib.escape(relative_path)}"'
    )
    if style:
        extra_attrs += f' style="{html_lib.escape(style)}"'
    raw = raw.replace("<svg ", f"<svg{extra_attrs} ", 1)
    _INLINE_SVG_CACHE[cache_key] = raw
    return raw


def render_static_illustration(
    filename: str,
    alt: str = "",
    css_class: str = "v34-illus-svg",
    style: str = "",
    is_bn: bool = False,
) -> str:
    """
    Renders a committed bilingual SVG illustration (`en/` or `bn/`) inline from disk
    so embedded Noto Sans / Noto Sans Bengali fonts shape every label cleanly.
    """
    lang_dir = "bn" if is_bn else "en"
    rel_path = f"illustrations/{lang_dir}/{filename}"
    svg_markup = load_static_svg_inline(rel_path, css_class=css_class, style=style)
    return f'<div class="v34-illus-wrap" data-asset="{html_lib.escape(rel_path)}">{svg_markup}</div>'


def render_synthetic_fingerprint_svg(pattern_code: str, is_bn: bool = False) -> str:
    """
    Renders a clearly labeled illustrative Arch / Loop / Whorl reference SVG
    strictly for synthetic preview fixtures (`is_synthetic_fixture=True`).
    NEVER called for real student reports.
    """
    p = str(pattern_code or "").upper()
    if "ARCH" in p:
        fname = "fp_ref_arch.svg"
    elif "WHORL" in p:
        fname = "fp_ref_whorl.svg"
    else:
        fname = "fp_ref_loop.svg"
    lang_dir = "bn" if is_bn else "en"
    return load_static_svg_inline(
        f"illustrations/{lang_dir}/{fname}",
        css_class="v34-fp-ref-svg",
        style="width:100%; height:auto; max-height:36mm; display:block;",
    )


def render_static_icon(filename: str, alt: str = "", size_mm: float = 5.5) -> str:
    """Returns a compact embedded vector icon `<img>` tag (data URI from local disk)."""
    uri = load_static_svg_data_uri(f"icons/{filename}")
    safe_alt = html_lib.escape(alt)
    return (
        f'<img src="{uri}" alt="{safe_alt}" class="v34-inline-icon" '
        f'data-asset="icons/{html_lib.escape(filename)}" '
        f'style="width:{size_mm}mm; height:{size_mm}mm; vertical-align:middle; flex-shrink:0;"/>'
    )


def get_asset_register() -> List[Dict[str, object]]:
    """Returns the complete verified asset provenance register (zero AI artwork)."""
    return list(ASSET_REGISTER)
