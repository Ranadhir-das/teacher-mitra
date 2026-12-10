"""
TeacherMitra 34-Page Classic Illustrated DMIT & Multiple Intelligence Report
Deterministic Scoring & Context Builder
================================================================================
Builds a mathematically consistent, transparent, consent-enforced context dict
covering all 34 pages:
- Enforces `assessment.consent_status == GRANTED` (raises PermissionError otherwise)
- NEVER reads or exposes `assessment.counsellor_notes` (internal staff only)
- Embeds private student photo & 10-finger crop images via base64 data URIs
- Supports quantitative ridge counts when entered by staff, or derives clean
  reconciled percentages from the completed/partial educational questionnaire
- Transparently marks pending assessments without fabricating fake scores
"""

from typing import Any, Dict, List, Optional, Tuple
from django.utils import timezone

from apps.assessments.models import Assessment, FingerprintCrop
from apps.assessments.services.branding import (
    BRAND_ADDRESS,
    BRAND_EMAIL,
    BRAND_NAME,
    BRAND_PHONE,
    BRAND_SUBTITLE,
    BRAND_WEBSITE,
)
from apps.assessments.services.html_report_generator import get_image_data_uri
from apps.assessments.services.questionnaire_scoring import (
    evaluate_questionnaire_results,
    summarize_fingerprint_review,
)
from apps.assessments.services.report_translations import (
    format_localized_date,
    to_bengali_digits,
)
from apps.assessments.services.dmit_34_report.biometric_metrics import (
    estimate_crop_ridge_score,
)
from apps.assessments.services.dmit_34_report.content_en_bn import (
    ACQUIRING_METHODS_CATALOG,
    BIRD_TO_DISC,
    CAREER_CATEGORIES,
    DISC_PROFILES,
    EXTRACURRICULAR_ITEMS,
    MI_CATALOG,
    MI_ORDER,
    PAGE_LABELS,
    QUOTIENT_CARDS,
)


DMIT_34_SCHEMA_VERSION = "4.0"
DMIT_34_EDITION_CODE = "v4.0-dmit-classic-34page"
DMIT_34_TEMPLATE_VERSION = "4.0.0"

# Canonical 10-compartment mapping matching Page 7 Left/Right Brain Map
COMPARTMENT_SPECS = [
    # (slot_key, side, lobe, finger_code, mi_key, title_en, title_bn, sub_lines_en)
    ("L1", "L", "ACTION",   "L_THUMB",  "intrapersonal", "Intrapersonal aspect",    "অন্তর্ব্যক্তিক দিক",      ["Self achievement & focus", "Planning & executing", "Personal values", "Self understanding"]),
    ("R1", "R", "ACTION",   "R_THUMB",  "interpersonal", "Interpersonal aspect",    "আন্তঃব্যক্তিক দিক",      ["Personality & behavior", "Leadership skills", "Goal & vision", "Understanding others"]),
    ("L2", "L", "THINK",    "L_INDEX",  "logical",       "Logical Ability / Think", "যুক্তি ও বিশ্লেষণ",       ["Concepts & process", "Maths, science, grammar", "Reasoning & analysis", "Calculation"]),
    ("R2", "R", "THINK",    "R_INDEX",  "visual",        "Visualization",           "কল্পনা ও দৃশ্যায়ন",     ["Imagination", "Idea formation", "Visual-spatial abilities", "3D recognition"]),
    ("L3", "L", "TACTILE",  "L_MIDDLE", "kinesthetic",   "Fine motor skills",       "সূক্ষ্ম পেশী দক্ষতা",     ["Hand control", "Finger dexterity", "Precision tasks", "Writing & craft"]),
    ("R3", "R", "TACTILE",  "R_MIDDLE", "kinesthetic",   "Gross motor skills",      "স্থূল পেশী দক্ষতা",      ["Full body coordination", "Outdoor activities", "Dance & athletics", "Sports agility"]),
    ("L4", "L", "AUDITORY", "L_RING",   "linguistic",    "Language ability",        "ভাষাগত দক্ষতা",          ["Language understanding", "Words spoken or written", "Word formation & memory", "Speech & communication"]),
    ("R4", "R", "AUDITORY", "R_RING",   "musical",       "Music & Sound",           "সঙ্গীত ও ধ্বনি",         ["Rhythm & tone", "Listening skills", "Auditory sensitivity", "Musical emotion"]),
    ("L5", "L", "VISUAL",   "L_LITTLE", "naturalist",    "Nature & Observation",    "প্রকৃতি ও পর্যবেক্ষণ",   ["Observation skills", "Sensory awareness", "Reading detail", "Environment-centric"]),
    ("R5", "R", "VISUAL",   "R_LITTLE", "visual",        "Visual appreciation",     "নান্দনিক দৃষ্টিভঙ্গি",   ["Maps & patterns", "Visual interpretation", "Art & drawing", "Aesthetic sense"]),
]

PATTERN_SHORT_CODE = {
    "WHORL": "W",
    "LOOP": "L",
    "ARCH": "A",
    "UNCLEAR": "?",
    "NOT_CAPTURED": "—",
}


def _normalize_to_100(raw_map: Dict[str, float], decimals: int = 2) -> Dict[str, float]:
    """Deterministically normalizes positive weights so rounded values sum to exactly 100.00."""
    keys = list(raw_map.keys())
    if not keys:
        return {}
    cleaned = {k: max(0.0, float(raw_map[k])) for k in keys}
    total = sum(cleaned.values())
    if total <= 0.0:
        return {k: 0.0 for k in keys}

    scale = 10 ** decimals
    exact = {k: (cleaned[k] / total) * 100.0 for k in keys}
    rounded = {k: round(v, decimals) for k, v in exact.items()}
    diff_units = int(round((100.0 - sum(rounded.values())) * scale))
    if diff_units != 0:
        # Adjust the largest bucket(s) by minimal unit so sum is mathematically exact 100.00
        order = sorted(keys, key=lambda k: exact[k], reverse=(diff_units > 0))
        step = (1.0 / scale) if diff_units > 0 else (-1.0 / scale)
        for i in range(abs(diff_units)):
            k = order[i % len(order)]
            rounded[k] = round(rounded[k] + step, decimals)
    return rounded


def _format_pct(val: Optional[float], is_bn: bool = False, decimals: int = 2) -> str:
    if val is None:
        return "—"
    s = f"{val:.{decimals}f}%"
    return to_bengali_digits(s) if is_bn else s


def _apply_contrast(raw_map: Dict[str, float], gamma: float = 1.25) -> Dict[str, float]:
    """
    Deterministically shapes relative score spread around the mean using a monotonic
    power curve (preserves exact rank order; zero randomness; prevents flat uniform profiles).
    """
    if not raw_map:
        return {}
    vals = [max(0.01, float(v)) for v in raw_map.values()]
    mean_v = sum(vals) / len(vals)
    if mean_v <= 0.0:
        return dict(raw_map)
    return {
        k: max(0.01, (max(0.01, float(v)) / mean_v) ** gamma) * mean_v
        for k, v in raw_map.items()
    }


def _classify_band(pct: float, pattern: str = "", avg_threshold: float = 10.0) -> Tuple[str, str]:
    """Returns (band_key, hex_color) matching the 4-color legend on Page 7."""
    if pattern == "ARCH" and pct >= 9.0:
        return ("open", "#7c3aed")
    if pct >= avg_threshold + 1.0:
        return ("strength", "#15803d")
    if pct >= avg_threshold - 1.0:
        return ("average", "#1d4ed8")
    return ("weak", "#dc2626")


def build_dmit_34_context(
    assessment: Assessment,
    report_version: int = 1,
    extra_data: Optional[Dict[str, Any]] = None,
    language: str = "en",
) -> Dict[str, Any]:
    """
    Validates biometric consent and builds the full 34-page context dictionary.
    """
    if getattr(assessment, "consent_status", None) != Assessment.ConsentStatus.GRANTED:
        raise PermissionError(
            "Biometric consent must be GRANTED before generating a TeacherMitra assessment report."
        )

    lang = "bn" if str(language).strip().lower() == "bn" else "en"
    is_bn = (lang == "bn")
    labels = PAGE_LABELS[lang]

    # 1. Student & Counsellor Profile (Page 2 + running strip)
    student_name = (assessment.student_name or "Student").strip()
    guardian_name = (assessment.guardian_name or "").strip() or "—"
    dob_str = (
        assessment.date_of_birth.strftime("%d-%m-%Y")
        if assessment.date_of_birth
        else "—"
    )
    if is_bn and assessment.date_of_birth:
        dob_str = to_bengali_digits(dob_str)

    contact_phone = (
        (getattr(assessment, "student_phone", "") or "").strip()
        or (assessment.guardian_phone or "").strip()
        or "—"
    )
    centre = getattr(assessment, "centre", None)
    centre_name = centre.name if centre else BRAND_NAME
    centre_code = centre.code if centre else "TM-HQ"
    centre_addr_parts = [
        p.strip()
        for p in (
            getattr(centre, "address", "") if centre else "",
            getattr(centre, "city", "") if centre else "",
            getattr(centre, "state", "") if centre else "",
        )
        if p and p.strip()
    ]
    centre_address = ", ".join(centre_addr_parts) if centre_addr_parts else BRAND_ADDRESS
    centre_phone = (getattr(centre, "phone", "") if centre else "").strip() or BRAND_PHONE

    student_address = (getattr(assessment, "student_address", "") or "").strip()
    if not student_address:
        city_state = ", ".join(
            p.strip()
            for p in (
                getattr(centre, "city", "") if centre else "",
                getattr(centre, "state", "") if centre else "",
            )
            if p and p.strip()
        )
        student_address = city_state or "—"

    counsellor_user = getattr(assessment, "assigned_counsellor", None) or getattr(assessment, "created_by", None)
    counsellor_name = (
        (getattr(counsellor_user, "name", "") or getattr(counsellor_user, "email", "") or "").strip()
        if counsellor_user
        else ""
    ) or (getattr(centre, "contact_person", "") if centre else "").strip() or "TeacherMitra Certified Counsellor"

    student_photo_uri = get_image_data_uri(getattr(assessment, "student_photo", None))
    initials = "".join(part[0].upper() for part in student_name.split()[:2] if part) or "TM"

    assessment_date_str = format_localized_date(
        assessment.assessment_date or timezone.localdate(),
        lang=lang,
    )

    # 2. Reviewed 10-Finger Impressions (strictly real private crops — latest sheet wins cleanly!)
    crops = list(
        assessment.crops.select_related("reviewed_by", "sheet").order_by("sheet__uploaded_at", "pk")
    )
    crop_by_finger: Dict[str, FingerprintCrop] = {}
    for c in crops:
        crop_by_finger[c.finger] = c
    latest_crops = list(crop_by_finger.values())
    fp_summary = summarize_fingerprint_review(latest_crops)

    finger_records: Dict[str, Dict[str, Any]] = {}
    ridge_counts_present = 0
    classified_prints_present = 0
    captured_images_present = 0
    for f_code, f_label in FingerprintCrop.Finger.choices:
        c = crop_by_finger.get(f_code)
        pat = c.pattern if c else "NOT_CAPTURED"
        subtype = (getattr(c, "pattern_subtype", "") or "").strip() if c else ""
        rc = getattr(c, "ridge_count", None) if c else None
        if rc is not None and rc > 0:
            ridge_counts_present += 1
        is_classified = pat in ("ARCH", "LOOP", "WHORL")
        if is_classified:
            classified_prints_present += 1

        raw_img_bytes: Optional[bytes] = None
        img_uri = None
        if c and c.image_file:
            try:
                c.image_file.seek(0)
                raw_img_bytes = c.image_file.read()
                c.image_file.seek(0)
            except Exception:
                raw_img_bytes = None
            img_uri = get_image_data_uri(c.image_file)

        bio_est = estimate_crop_ridge_score(
            finger_code=f_code,
            pattern=pat,
            pattern_subtype=subtype,
            manual_ridge_count=rc,
            quality_status=c.quality_status if c else "MISSING",
            image_bytes=raw_img_bytes,
        )
        if c and raw_img_bytes and c.quality_status != "MISSING" and bio_est.get("has_measurable_image"):
            captured_images_present += 1

        eff_pat = pat if is_classified else bio_est.get("estimated_pattern", pat)
        badge_code = subtype or PATTERN_SHORT_CODE.get(eff_pat, "—")
        if is_classified:
            pattern_disp = c.get_pattern_display()
        elif c and eff_pat in ("ARCH", "LOOP", "WHORL"):
            pattern_disp = f"Auto: {eff_pat.title()}"
        elif c:
            pattern_disp = c.get_pattern_display()
        else:
            pattern_disp = "Not Captured"

        finger_records[f_code] = {
            "finger": f_code,
            "label": f_label,
            "pattern": pat,
            "effective_pattern": eff_pat,
            "pattern_display": pattern_disp,
            "subtype": subtype,
            "badge_code": badge_code,
            "ridge_count": rc,
            "effective_rc": bio_est["effective_rc"],
            "bio_source": bio_est["source"],
            "quality_status": c.get_quality_status_display() if c else "Missing",
            "image_uri": img_uri,
            "is_classified": is_classified,
        }

    # 3. Questionnaire Evaluation (strict DRAFT suppression + provenance)
    latest_q = assessment.questionnaires.first()
    q_eval = evaluate_questionnaire_results(
        latest_q,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )
    q_status = q_eval["completion_status"]
    q_is_usable = q_status in ("COMPLETED", "PARTIAL")

    mi_eval = q_eval["multiple_intelligences"]
    pref_eval = q_eval["learning_preferences"]
    arch_eval = q_eval["archetype"]
    q_personal = (latest_q.personal_interests or {}) if (latest_q and q_is_usable) else {}
    q_career = (latest_q.career_exploration or {}) if (latest_q and q_is_usable) else {}

    # Check if we have numeric MI ratings from questionnaire
    mi_raw_q: Dict[str, float] = {}
    q_to_short = {
        "intrapersonal": "intrapersonal",
        "interpersonal": "interpersonal",
        "logical_mathematical": "logical",
        "visual_spatial": "visual",
        "bodily_kinesthetic": "kinesthetic",
        "linguistic": "linguistic",
        "musical": "musical",
        "naturalistic": "naturalist",
    }
    if q_is_usable:
        for q_key, short_key in q_to_short.items():
            sc = mi_eval["domains"].get(q_key, {}).get("score")
            if sc is not None:
                mi_raw_q[short_key] = float(sc)

    has_ridge_mode = ridge_counts_present >= 6
    has_biometric_mode = (classified_prints_present >= 6) or (captured_images_present >= 6)
    has_mi_mode = len(mi_raw_q) >= 4
    has_profile_data = has_ridge_mode or has_biometric_mode or has_mi_mode

    # 4. Compute 10-Compartment Brain Map (Page 7) + 8 MI Scores (Pages 9–16)
    compartments: Dict[str, Dict[str, Any]] = {}
    lobe_totals: Dict[str, Optional[float]] = {k: None for k in ("ACTION", "THINK", "TACTILE", "AUDITORY", "VISUAL")}
    mi_pcts: Dict[str, Optional[float]] = {k: None for k in MI_ORDER}
    left_brain_pct: Optional[float] = None
    right_brain_pct: Optional[float] = None

    if has_profile_data:
        raw_comp: Dict[str, float] = {}

        # Build biometric per-slot scores (deterministic from real finger pixels + pattern class)
        bio_comp: Dict[str, float] = {}
        for slot, _side, _lobe, f_code, *_ in COMPARTMENT_SPECS:
            bio_comp[slot] = max(1.0, float(finger_records[f_code]["effective_rc"]))

        # Build amplified questionnaire compartment scores when questionnaire is usable
        q_comp: Dict[str, float] = {}
        if has_mi_mode:
            avg_mi = sum(mi_raw_q.values()) / len(mi_raw_q)
            mi_filled = {k: mi_raw_q.get(k, avg_mi) for k in MI_ORDER}
            # Contrast exponent (1.45) prevents flat/identical percentages when ratings differ by 1-2 points
            mi_amp = {k: max(1.0, (max(5.0, v) / 20.0) ** 1.45 * 20.0) for k, v in mi_filled.items()}
            lp_dims = pref_eval.get("dimensions", {})
            vis_pref = lp_dims.get("visual_materials", {}).get("score") or avg_mi
            rw_pref = lp_dims.get("reading_writing", {}).get("score") or avg_mi
            prac_pref = lp_dims.get("practice_problem_solving", {}).get("score") or avg_mi
            hands_pref = lp_dims.get("hands_on_demos", {}).get("score") or avg_mi

            q_comp = {
                "L1": max(1.0, mi_amp["intrapersonal"] * 1.06),
                "R1": max(1.0, mi_amp["interpersonal"] * 1.04),
                "L2": max(1.0, mi_amp["logical"] * 0.88 + prac_pref * 0.16),
                "R2": max(1.0, mi_amp["visual"] * 0.86 + vis_pref * 0.18),
                "L3": max(1.0, mi_amp["kinesthetic"] * 0.84 + rw_pref * 0.14),
                "R3": max(1.0, mi_amp["kinesthetic"] * 0.86 + hands_pref * 0.16),
                "L4": max(1.0, mi_amp["linguistic"] * 0.90 + rw_pref * 0.14),
                "R4": max(1.0, mi_amp["musical"] * 1.00),
                "L5": max(1.0, mi_amp["naturalist"] * 0.92),
                "R5": max(1.0, mi_amp["visual"] * 0.80 + vis_pref * 0.14),
            }

        if has_ridge_mode:
            valid_rcs = [
                float(finger_records[f]["ridge_count"])
                for _, _, _, f, *_ in COMPARTMENT_SPECS
                if finger_records[f]["ridge_count"] and finger_records[f]["ridge_count"] > 0
            ]
            mean_rc = sum(valid_rcs) / len(valid_rcs)
            for slot, _side, _lobe, f_code, *_ in COMPARTMENT_SPECS:
                rc = finger_records[f_code]["ridge_count"]
                raw_comp[slot] = float(rc) if (rc is not None and rc > 0) else mean_rc
            data_source_mode = "QUANTITATIVE_RIDGE_PROFILE"
        elif has_biometric_mode and has_mi_mode:
            # Blend real biometric finger ridge signal (60%) + questionnaire profile (40%)
            # so every student's report reflects BOTH their real fingerprints and responses cleanly
            bio_norm = _normalize_to_100(_apply_contrast(bio_comp, gamma=1.18), decimals=4)
            q_norm = _normalize_to_100(q_comp, decimals=4)
            blended_comp = {
                slot: 0.60 * bio_norm[slot] + 0.40 * q_norm[slot]
                for slot in bio_comp
            }
            raw_comp = _apply_contrast(blended_comp, gamma=1.15)
            data_source_mode = "BIOMETRIC_AND_QUESTIONNAIRE_PROFILE"
        elif has_biometric_mode:
            raw_comp = _apply_contrast(bio_comp, gamma=1.18)
            data_source_mode = (
                "BIOMETRIC_PATTERN_RIDGE_PROFILE"
                if classified_prints_present >= 6
                else "BIOMETRIC_IMAGE_AUTO_PROFILE"
            )
        else:
            raw_comp = _apply_contrast(q_comp, gamma=1.15)
            data_source_mode = "STRUCTURED_QUESTIONNAIRE_PROFILE"

        norm_comp = _normalize_to_100(raw_comp, decimals=2)

        for slot, side, lobe, f_code, mi_key, t_en, t_bn, subs_en in COMPARTMENT_SPECS:
            pct = norm_comp[slot]
            frec = finger_records[f_code]
            band_key, band_color = _classify_band(pct, pattern=frec["effective_pattern"], avg_threshold=10.0)
            compartments[slot] = {
                "slot": slot,
                "side": side,
                "lobe": lobe,
                "finger": f_code,
                "mi_key": mi_key,
                "title": t_bn if is_bn else t_en,
                "sub_lines": subs_en,
                "pct": pct,
                "pct_str": _format_pct(pct, is_bn=is_bn),
                "band": band_key,
                "band_color": band_color,
                "pattern_code": frec["badge_code"],
            }

        for lobe in ("ACTION", "THINK", "TACTILE", "AUDITORY", "VISUAL"):
            lobe_totals[lobe] = round(
                sum(c["pct"] for c in compartments.values() if c["lobe"] == lobe),
                2,
            )

        left_brain_pct = round(sum(compartments[f"L{i}"]["pct"] for i in range(1, 6)), 2)
        right_brain_pct = round(100.0 - left_brain_pct, 2)

        # 8 MI Scores normalized cleanly to 100.00% (unbiased reconciliation with 10-compartment map)
        if has_ridge_mode or has_biometric_mode:
            mi_raw_8 = {
                "intrapersonal": compartments["L1"]["pct"],
                "interpersonal": compartments["R1"]["pct"],
                "logical": compartments["L2"]["pct"],
                "visual": (compartments["R2"]["pct"] + compartments["R5"]["pct"]) / 2.0,
                "kinesthetic": (compartments["L3"]["pct"] + compartments["R3"]["pct"]) / 2.0,
                "linguistic": compartments["L4"]["pct"],
                "musical": compartments["R4"]["pct"],
                "naturalist": compartments["L5"]["pct"],
            }
        else:
            avg_mi = sum(mi_raw_q.values()) / len(mi_raw_q)
            mi_raw_8 = {k: max(1.0, (max(5.0, mi_raw_q.get(k, avg_mi)) / 20.0) ** 1.45 * 20.0) for k in MI_ORDER}

        norm_mi = _normalize_to_100(mi_raw_8, decimals=2)
        for k in MI_ORDER:
            mi_pcts[k] = norm_mi[k]
    else:
        data_source_mode = "PENDING_INTAKE"
        for slot, side, lobe, f_code, mi_key, t_en, t_bn, subs_en in COMPARTMENT_SPECS:
            frec = finger_records[f_code]
            compartments[slot] = {
                "slot": slot,
                "side": side,
                "lobe": lobe,
                "finger": f_code,
                "mi_key": mi_key,
                "title": t_bn if is_bn else t_en,
                "sub_lines": subs_en,
                "pct": None,
                "pct_str": "—",
                "band": "pending",
                "band_color": "#64748b",
                "pattern_code": frec["badge_code"],
            }

    # Build enriched MI list
    mi_domains_list: List[Dict[str, Any]] = []
    for key in MI_ORDER:
        meta = MI_CATALOG[key]
        pct = mi_pcts[key]
        mi_domains_list.append({
            **meta,
            "title": meta["title_bn"] if is_bn else meta["title_en"],
            "short": meta["short_bn"] if is_bn else meta["short_en"],
            "chart_label": meta["chart_label_bn"] if is_bn else meta["chart_label_en"],
            "desc": meta["desc_bn"] if is_bn else meta["desc_en"],
            "remedies": meta["remedies_bn"] if is_bn else meta["remedies_en"],
            "pct": pct,
            "pct_str": _format_pct(pct, is_bn=is_bn),
        })

    # 5. Extracurricular Activities (Page 17)
    hobbies_blob = " ".join([
        str(q_personal.get("hobbies", "") or ""),
        str(q_personal.get("extracurricular_activities", "") or ""),
        str(q_personal.get("favorite_activities", "") or ""),
    ]).lower()

    extra_items: List[Dict[str, Any]] = []
    if has_profile_data:
        raw_extra = {}
        for item in EXTRACURRICULAR_ITEMS:
            score = sum((mi_pcts[m] or 0.0) * w for m, w in item["weights"].items())
            if any(kw in hobbies_blob for kw in item["keywords"]):
                score *= 1.10
            raw_extra[item["key"]] = max(1.0, score)
        norm_extra = _normalize_to_100(_apply_contrast(raw_extra, gamma=1.55), decimals=2)
        for item in EXTRACURRICULAR_ITEMS:
            pct = norm_extra[item["key"]]
            extra_items.append({
                **item,
                "name": item["name_bn"] if is_bn else item["name_en"],
                "pct": pct,
                "pct_str": _format_pct(pct, is_bn=is_bn),
            })
    else:
        for item in EXTRACURRICULAR_ITEMS:
            extra_items.append({
                **item,
                "name": item["name_bn"] if is_bn else item["name_en"],
                "pct": None,
                "pct_str": "—",
            })

    # 6. My Quotients: IQ, EQ, CQ, AQ (Page 18 & Page 32)
    quotients: List[Dict[str, Any]] = []
    if has_profile_data:
        raw_q = {
            "IQ": (mi_pcts["logical"] or 0.0) * 0.55 + (mi_pcts["linguistic"] or 0.0) * 0.35 + (mi_pcts["visual"] or 0.0) * 0.10,
            "EQ": (mi_pcts["interpersonal"] or 0.0) * 0.52 + (mi_pcts["intrapersonal"] or 0.0) * 0.48,
            "CQ": (mi_pcts["visual"] or 0.0) * 0.48 + (mi_pcts["musical"] or 0.0) * 0.37 + (mi_pcts["linguistic"] or 0.0) * 0.15,
            "AQ": (mi_pcts["intrapersonal"] or 0.0) * 0.35 + (mi_pcts["kinesthetic"] or 0.0) * 0.40 + (mi_pcts["naturalist"] or 0.0) * 0.25,
        }
        norm_q = _normalize_to_100(_apply_contrast(raw_q, gamma=1.55), decimals=2)
        for qc in QUOTIENT_CARDS:
            pct = norm_q[qc["code"]]
            quotients.append({
                **qc,
                "title": qc["title_bn"] if is_bn else qc["title_en"],
                "points": qc["points_bn"] if is_bn else qc["points_en"],
                "pct": pct,
                "pct_str": _format_pct(pct, is_bn=is_bn),
            })
    else:
        for qc in QUOTIENT_CARDS:
            quotients.append({
                **qc,
                "title": qc["title_bn"] if is_bn else qc["title_en"],
                "points": qc["points_bn"] if is_bn else qc["points_en"],
                "pct": None,
                "pct_str": "—",
            })

    # 7. 17 Career Options Matrix (Pages 19–22) & Career Suitability Graph (Page 23)
    career_blob = " ".join([
        str(q_personal.get("favorite_subjects", "") or ""),
        str(q_career.get("career_areas_of_interest", "") or ""),
        str(q_career.get("connected_subjects", "") or ""),
        str(q_career.get("preferred_work_activities", "") or ""),
    ]).lower()

    careers: List[Dict[str, Any]] = []
    if has_profile_data:
        raw_careers = {}
        for cat in CAREER_CATEGORIES:
            score = sum((mi_pcts[m] or 0.0) * w for m, w in cat["weights"].items())
            if any(kw in career_blob for kw in cat["keywords"]):
                score *= 1.12
            raw_careers[cat["key"]] = max(1.0, score)

        # Scale into realistic 6.80%–14.80% suitability band matching Page 23 visual range
        # across all 5 star tiers (1 to 5 stars) so every student sees genuine strengths AND lower-fit pathways
        vals = list(raw_careers.values())
        v_min, v_max = min(vals), max(vals)
        span = max(0.01, v_max - v_min)
        ranked_sorted = sorted(raw_careers.items(), key=lambda x: (-x[1], x[0]))
        rank_pos = {k: idx for idx, (k, _) in enumerate(ranked_sorted)}

        for cat in CAREER_CATEGORIES:
            raw_v = raw_careers[cat["key"]]
            rel = (raw_v - v_min) / span
            pct = round(6.80 + rel * 8.00, 2)
            pos = rank_pos[cat["key"]]
            if pos < 2:
                stars = 5
            elif pos < 6:
                stars = 4
            elif pos < 11:
                stars = 3
            elif pos < 15:
                stars = 2
            else:
                stars = 1
            careers.append({
                **cat,
                "name": cat["name_bn"] if is_bn else cat["name_en"],
                "pct": pct,
                "pct_str": _format_pct(pct, is_bn=is_bn),
                "stars": stars,
                "stars_str": "★" * stars + "☆" * (5 - stars),
            })
    else:
        for cat in CAREER_CATEGORIES:
            careers.append({
                **cat,
                "name": cat["name_bn"] if is_bn else cat["name_en"],
                "pct": None,
                "pct_str": "—",
                "stars": 0,
                "stars_str": "Pending",
            })

    # 8. VAK Learning Styles (Pages 25–28 & Page 32)
    vak_pcts: Dict[str, Optional[float]] = {"visual": None, "auditory": None, "kinesthetic": None}
    lp_dims = pref_eval.get("dimensions", {}) if q_is_usable else {}
    lp_vis = lp_dims.get("visual_materials", {}).get("score")
    lp_rw = lp_dims.get("reading_writing", {}).get("score")
    lp_aud = lp_dims.get("listening_discussion", {}).get("score")
    lp_kin = lp_dims.get("hands_on_demos", {}).get("score")
    lp_prac = lp_dims.get("practice_problem_solving", {}).get("score")

    bio_vak_raw = None
    if has_profile_data and (has_ridge_mode or has_biometric_mode):
        bio_vak_raw = {
            "visual": max(1.0, (lobe_totals["VISUAL"] or 15.0) + (compartments["R2"]["pct"] or 8.0) * 0.45),
            "auditory": max(1.0, (lobe_totals["AUDITORY"] or 15.0) * 1.15),
            "kinesthetic": max(1.0, (lobe_totals["TACTILE"] or 15.0) * 1.10),
        }

    if any(v is not None for v in (lp_vis, lp_aud, lp_kin)):
        q_vak_raw = {
            "visual": max(1.0, ((lp_vis or 50.0) * 0.70 + (lp_rw or lp_vis or 50.0) * 0.30)),
            "auditory": max(1.0, (lp_aud or 50.0)),
            "kinesthetic": max(1.0, ((lp_kin or 50.0) * 0.70 + (lp_prac or lp_kin or 50.0) * 0.30)),
        }
        if bio_vak_raw is not None:
            q_v_norm = _normalize_to_100(q_vak_raw, decimals=4)
            b_v_norm = _normalize_to_100(bio_vak_raw, decimals=4)
            raw_vak = {k: 0.75 * q_v_norm[k] + 0.25 * b_v_norm[k] for k in ("visual", "auditory", "kinesthetic")}
        else:
            raw_vak = q_vak_raw
        vak_pcts = _normalize_to_100(_apply_contrast(raw_vak, gamma=1.35), decimals=2)
    elif has_profile_data:
        raw_vak = bio_vak_raw or {
            "visual": max(1.0, (lobe_totals["VISUAL"] or 15.0) + (compartments["R2"]["pct"] or 8.0) * 0.45),
            "auditory": max(1.0, (lobe_totals["AUDITORY"] or 15.0) * 1.15),
            "kinesthetic": max(1.0, (lobe_totals["TACTILE"] or 15.0) * 1.10),
        }
        vak_pcts = _normalize_to_100(_apply_contrast(raw_vak, gamma=1.35), decimals=2)

    # 9. DISC + Bird Personality Profile (Pages 29–30 & Page 32)
    primary_disc_key: Optional[str] = None
    secondary_disc_key: Optional[str] = None
    disc_scores: Optional[Dict[str, float]] = None

    if q_is_usable and arch_eval.get("status") == "COMPLETED" and arch_eval.get("primary"):
        primary_disc_key = BIRD_TO_DISC.get(arch_eval["primary"], "DOMINANT")
        secondary_disc_key = BIRD_TO_DISC.get(arch_eval.get("secondary") or "", "STEADY")
        raw_bird_scores = arch_eval.get("scores") or {}
        disc_scores = {
            BIRD_TO_DISC[b]: float(raw_bird_scores.get(b, 25.0))
            for b in ("EAGLE", "PEACOCK", "OWL", "DOVE")
        }
    elif has_profile_data:
        # Derive behavioral style deterministically from 10-finger dermatoglyphic pattern mix + MI strengths
        whorl_cnt = sum(1 for r in finger_records.values() if r["effective_pattern"] == "WHORL")
        loop_cnt = sum(1 for r in finger_records.values() if r["effective_pattern"] == "LOOP")
        arch_cnt = sum(1 for r in finger_records.values() if r["effective_pattern"] == "ARCH")
        rl_cnt = sum(1 for r in finger_records.values() if r["subtype"].upper() in ("RL", "R"))
        l_thumb_pat = finger_records["L_THUMB"]["effective_pattern"]
        r_thumb_pat = finger_records["R_THUMB"]["effective_pattern"]

        pat_dom = whorl_cnt * 1.6 + (3.2 if l_thumb_pat == "WHORL" else 0.0) + (2.0 if r_thumb_pat == "WHORL" else 0.0)
        pat_std = loop_cnt * 1.3 + (2.8 if r_thumb_pat == "LOOP" else 0.0) + (1.6 if l_thumb_pat == "LOOP" else 0.0)
        pat_cmp = whorl_cnt * 0.9 + rl_cnt * 2.4 + (2.4 if finger_records["L_INDEX"]["effective_pattern"] == "WHORL" else 0.0)
        pat_inf = arch_cnt * 2.2 + loop_cnt * 0.8 + (2.4 if r_thumb_pat == "ARCH" or l_thumb_pat == "ARCH" else 0.0)

        raw_d = {
            "DOMINANT": (mi_pcts["intrapersonal"] or 0.0) * 0.65 + (mi_pcts["logical"] or 0.0) * 0.35 + pat_dom,
            "INFLUENTIAL": (mi_pcts["interpersonal"] or 0.0) * 0.55 + (mi_pcts["linguistic"] or 0.0) * 0.45 + pat_inf,
            "COMPLIANT": (mi_pcts["logical"] or 0.0) * 0.60 + (mi_pcts["naturalist"] or 0.0) * 0.40 + pat_cmp,
            "STEADY": (mi_pcts["interpersonal"] or 0.0) * 0.50 + (mi_pcts["musical"] or 0.0) * 0.25 + (mi_pcts["kinesthetic"] or 0.0) * 0.25 + pat_std,
        }
        disc_scores = _normalize_to_100(_apply_contrast(raw_d, gamma=1.60), decimals=1)
        ordered_d = sorted(disc_scores.items(), key=lambda x: (-x[1], x[0]))
        primary_disc_key = ordered_d[0][0]
        secondary_disc_key = ordered_d[1][0]

    primary_disc_meta = DISC_PROFILES[primary_disc_key] if primary_disc_key else None
    primary_personality_label = (
        f"{primary_disc_meta['name_bn'] if is_bn else primary_disc_meta['name_en']} ({primary_disc_meta['bird_bn'] if is_bn else primary_disc_meta['bird']})"
        if primary_disc_meta
        else labels["pending_label"]
    )

    # 10. Acquiring Methods (Page 31) summing cleanly to 100%
    acquiring_rows: List[Dict[str, Any]] = []
    if disc_scores:
        raw_acq = {
            "self_cognitive": max(1.0, disc_scores.get("DOMINANT", 25.0)),
            "affective": max(1.0, disc_scores.get("STEADY", 25.0)),
            "reverse_thinker": max(1.0, disc_scores.get("COMPLIANT", 25.0)),
            "reflective": max(1.0, disc_scores.get("INFLUENTIAL", 25.0)),
        }
        norm_acq = _normalize_to_100(_apply_contrast(raw_acq, gamma=1.30), decimals=0)
        for row in ACQUIRING_METHODS_CATALOG:
            pct = int(round(norm_acq[row["key"]]))
            acquiring_rows.append({
                **row,
                "title": row["title_bn"] if is_bn else row["title_en"],
                "sub": row["sub_bn"] if is_bn else row["sub_en"],
                "pct": pct,
                "pct_str": _format_pct(pct, is_bn=is_bn, decimals=0),
            })
    else:
        for row in ACQUIRING_METHODS_CATALOG:
            acquiring_rows.append({
                **row,
                "title": row["title_bn"] if is_bn else row["title_en"],
                "sub": row["sub_bn"] if is_bn else row["sub_en"],
                "pct": None,
                "pct_str": "—",
            })

    # 11. Client-facing Counsellor Observations & Recommendations (NEVER counsellor_notes!)
    counsellor_observations = (assessment.counsellor_observations or "").strip()
    recommendations = (assessment.recommendations or "").strip()

    report_mode = "COMPLETE_REPORT" if has_profile_data else "INCOMPLETE_REPORT"

    return {
        "lang": lang,
        "is_bn": is_bn,
        "labels": labels,
        "report_version": report_version,
        "report_schema_version": DMIT_34_SCHEMA_VERSION,
        "work_package_edition": DMIT_34_EDITION_CODE,
        "template_version": DMIT_34_TEMPLATE_VERSION,
        "report_mode": report_mode,
        "has_profile_data": has_profile_data,
        "data_source_mode": data_source_mode,
        "pdf_gen_date": timezone.localdate().isoformat(),
        # Branding
        "brand_name": BRAND_NAME,
        "brand_subtitle": BRAND_SUBTITLE,
        "brand_address": BRAND_ADDRESS,
        "brand_phone": BRAND_PHONE,
        "brand_email": BRAND_EMAIL,
        "brand_website": BRAND_WEBSITE,
        # Student & Counsellor
        "student_name": student_name,
        "student_ref": assessment.reference,
        "source_id": centre_code,
        "guardian_name": guardian_name,
        "dob_str": dob_str,
        "contact_phone": contact_phone,
        "student_address": student_address,
        "student_photo_uri": student_photo_uri,
        "student_initials": initials,
        "assessment_date_str": assessment_date_str,
        "counsellor_name": counsellor_name,
        "centre_name": centre_name,
        "centre_address": centre_address,
        "centre_phone": centre_phone,
        # Biometrics & Questionnaires
        "fp_summary": fp_summary,
        "finger_records": finger_records,
        "q_status": q_status,
        "q_eval": q_eval,
        # Scored Profiles
        "compartments": compartments,
        "lobe_totals": lobe_totals,
        "lobe_totals_str": {k: _format_pct(v, is_bn=is_bn) for k, v in lobe_totals.items()},
        "mi_pcts": mi_pcts,
        "mi_domains": mi_domains_list,
        "extra_items": extra_items,
        "quotients": quotients,
        "careers": careers,
        "left_brain_pct": left_brain_pct,
        "right_brain_pct": right_brain_pct,
        "left_brain_str": _format_pct(left_brain_pct, is_bn=is_bn),
        "right_brain_str": _format_pct(right_brain_pct, is_bn=is_bn),
        "vak_pcts": vak_pcts,
        "vak_str": {k: _format_pct(v, is_bn=is_bn) for k, v in vak_pcts.items()},
        "primary_disc_key": primary_disc_key,
        "secondary_disc_key": secondary_disc_key,
        "disc_scores": disc_scores,
        "primary_personality_label": primary_personality_label,
        "acquiring_rows": acquiring_rows,
        # Approved External Remarks (strictly excluding counsellor_notes)
        "counsellor_observations": counsellor_observations,
        "recommendations": recommendations,
    }
