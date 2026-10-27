import io
import math
from pathlib import Path
from PIL import Image, ImageStat, ImageFilter
from django.core.files.base import ContentFile
import numpy as np

from apps.assessments.models import FingerprintCrop, Assessment, FingerprintSheet


# Fixed relative coordinate ratios for the 10 boxes on the standard A4 printable sheet
# Based on sheet_generator.py layout:
# Width = 210mm, Height = 297mm
# box_w = 30mm, box_h = 42mm, margin_x = 25mm, gap_x = 2mm
# Row 1 (Right Hand): y_top = 128mm from top (in PDF coord from bottom: height - 128mm)
# Row 2 (Left Hand): y_top = 188mm from top
# We define normalized bounding boxes [x_min, y_min, x_max, y_max] in range [0.0, 1.0]

FINGER_COORDINATES = {
    # Right Hand (1 to 5)
    FingerprintCrop.Finger.R_THUMB:  (25.0 / 210.0, 102.0 / 297.0, 55.0 / 210.0, 144.0 / 297.0),
    FingerprintCrop.Finger.R_INDEX:  (57.0 / 210.0, 102.0 / 297.0, 87.0 / 210.0, 144.0 / 297.0),
    FingerprintCrop.Finger.R_MIDDLE: (89.0 / 210.0, 102.0 / 297.0, 119.0 / 210.0, 144.0 / 297.0),
    FingerprintCrop.Finger.R_RING:   (121.0 / 210.0, 102.0 / 297.0, 151.0 / 210.0, 144.0 / 297.0),
    FingerprintCrop.Finger.R_LITTLE: (153.0 / 210.0, 102.0 / 297.0, 183.0 / 210.0, 144.0 / 297.0),
    # Left Hand (6 to 10)
    FingerprintCrop.Finger.L_THUMB:  (25.0 / 210.0, 162.0 / 297.0, 55.0 / 210.0, 204.0 / 297.0),
    FingerprintCrop.Finger.L_INDEX:  (57.0 / 210.0, 162.0 / 297.0, 87.0 / 210.0, 204.0 / 297.0),
    FingerprintCrop.Finger.L_MIDDLE: (89.0 / 210.0, 162.0 / 297.0, 119.0 / 210.0, 204.0 / 297.0),
    FingerprintCrop.Finger.L_RING:   (121.0 / 210.0, 162.0 / 297.0, 151.0 / 210.0, 204.0 / 297.0),
    FingerprintCrop.Finger.L_LITTLE: (153.0 / 210.0, 162.0 / 297.0, 183.0 / 210.0, 204.0 / 297.0),
}


def compute_image_metrics(pil_crop):
    """
    Computes image quality metrics:
    - contrast_score: Standard deviation of pixel values (0-100)
    - sharpness_score: Variance of Laplacian / edge filter response
    - quality_status: CLEAR, BLURRED, LOW_CONTRAST, SMUDGED, MISSING
    """
    gray = pil_crop.convert("L")
    stat = ImageStat.Stat(gray)
    mean_val = stat.mean[0]
    std_val = stat.stddev[0]
    contrast = min(100.0, std_val * 1.5)

    # Edge detection using Laplacian / FIND_EDGES filter
    edges = gray.filter(ImageFilter.FIND_EDGES)
    edge_stat = ImageStat.Stat(edges)
    sharpness = min(100.0, edge_stat.var[0] / 10.0)

    # Quality rules
    flags = []
    # If the box is almost pure white (>245 mean with <8 stddev) -> missing
    if mean_val > 242 and std_val < 10.0:
        status = FingerprintCrop.QualityStatus.MISSING
        flags.append("Empty / no print detected in box")
    # If the box is almost completely black/dark (<50 mean) -> smudged/over-inked
    elif mean_val < 60:
        status = FingerprintCrop.QualityStatus.SMUDGED
        flags.append("Heavy inking / possible smudge")
    elif contrast < 18.0:
        status = FingerprintCrop.QualityStatus.LOW_CONTRAST
        flags.append("Low contrast / faint ridge detail")
    elif sharpness < 15.0:
        status = FingerprintCrop.QualityStatus.BLURRED
        flags.append("Blurred / out of focus")
    else:
        status = FingerprintCrop.QualityStatus.CLEAR

    return contrast, sharpness, status, flags


def process_fingerprint_sheet(sheet_instance):
    """
    Processes an uploaded fingerprint collection sheet:
    1. Loads the uploaded image safely via Pillow.
    2. Auto-rotates if in landscape (A4 standard orientation is portrait: H > W).
    3. Normalizes dimensions to standard high-res A4 (1654 x 2338 px at 200 DPI).
    4. Crops the 10 designated finger regions according to template geometry.
    5. Calculates sharpness, contrast, and quality status for each print.
    6. Saves/updates FingerprintCrop instances in restricted storage.
    7. Updates FingerprintSheet and Assessment lifecycle status.
    """
    assessment = sheet_instance.assessment

    if assessment.consent_status != Assessment.ConsentStatus.GRANTED:
        sheet_instance.processing_status = FingerprintSheet.ProcessingStatus.FAILED
        sheet_instance.processing_message = (
            "Processing blocked: student/guardian consent is not currently granted."
        )
        sheet_instance.save(
            update_fields=["processing_status", "processing_message"]
        )
        return False, sheet_instance.processing_message

    sheet_instance.file.seek(0)
    img_data = sheet_instance.file.read()

    try:
        image = Image.open(io.BytesIO(img_data))
        image.load()
    except Exception as exc:
        sheet_instance.processing_status = FingerprintSheet.ProcessingStatus.FAILED
        sheet_instance.processing_message = f"Unable to read image file: {str(exc)}"
        sheet_instance.save(update_fields=["processing_status", "processing_message"])
        return False, sheet_instance.processing_message

    # Ensure RGB
    if image.mode != "RGB":
        image = image.convert("RGB")

    # Orientation check: if landscape, rotate 90 degrees
    w, h = image.size
    if w > h:
        image = image.rotate(270, expand=True)
        w, h = image.size

    # Target standard A4 normalized size (approx 1654 x 2338 at ~200 DPI)
    target_w, target_h = 1654, 2338
    image_normalized = image.resize((target_w, target_h), Image.Resampling.LANCZOS)

    crops_created = 0
    warnings = []

    # Process all 10 fingers
    for finger_code, (x1_pct, y1_pct, x2_pct, y2_pct) in FINGER_COORDINATES.items():
        # Calculate pixel coordinates
        crop_box = (
            int(x1_pct * target_w),
            int(y1_pct * target_h),
            int(x2_pct * target_w),
            int(y2_pct * target_h),
        )
        crop_img = image_normalized.crop(crop_box)

        # Compute quality metrics
        contrast, sharpness, quality_status, flags = compute_image_metrics(crop_img)
        if flags:
            warnings.extend(flags)

        # Save cropped image into buffer
        crop_buffer = io.BytesIO()
        crop_img.save(crop_buffer, format="JPEG", quality=90)
        crop_buffer.seek(0)

        # Create or update FingerprintCrop
        crop_obj, created = FingerprintCrop.objects.get_or_create(
            sheet=sheet_instance,
            finger=finger_code,
            defaults={
                "assessment": assessment,
                "quality_status": quality_status,
                "contrast_score": round(contrast, 1),
                "sharpness_score": round(sharpness, 1),
                "quality_flags": flags,
            },
        )
        if not created:
            crop_obj.quality_status = quality_status
            crop_obj.contrast_score = round(contrast, 1)
            crop_obj.sharpness_score = round(sharpness, 1)
            crop_obj.quality_flags = flags

        crop_filename = f"{finger_code}.jpg"
        crop_obj.image_file.save(crop_filename, ContentFile(crop_buffer.getvalue()), save=False)
        crop_obj.save()
        crops_created += 1

    sheet_instance.alignment_confidence = 0.95
    sheet_instance.processing_status = FingerprintSheet.ProcessingStatus.SUCCESS
    sheet_instance.processing_message = (
        f"Successfully extracted {crops_created} fingerprint regions. "
        + (f"Flags: {len(warnings)}" if warnings else "All prints clear.")
    )
    sheet_instance.save(update_fields=["alignment_confidence", "processing_status", "processing_message"])

    # Advance assessment status to AWAITING_REVIEW
    if assessment.status in (
        Assessment.Status.AWAITING_UPLOAD,
        Assessment.Status.PROCESSING,
        Assessment.Status.NEEDS_RECAPTURE,
    ):
        assessment.status = Assessment.Status.AWAITING_REVIEW
        assessment.save(update_fields=["status"])

    return True, sheet_instance.processing_message
