import uuid
from pathlib import Path
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone

from apps.accounts.models import User
from apps.documents.storage import PrivateDocumentStorage
from apps.leads.validators import validate_phone
from apps.partners.models import Partner
from .models_utils import generate_assessment_reference, generate_centre_code


def sheet_upload_path(instance, filename):
    return f"assessments/{instance.assessment.reference}/sheet_{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


def crop_upload_path(instance, filename):
    return f"assessments/{instance.assessment.reference}/finger_{instance.finger}_{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


def report_upload_path(instance, filename):
    return f"assessments/{instance.assessment.reference}/report_v{instance.version}_{uuid.uuid4().hex}.pdf"


def student_photo_path(instance, filename):
    return f"assessments/{instance.reference}/student_photo_{uuid.uuid4().hex}{Path(filename).suffix.lower()}"


class AssessmentCentre(models.Model):
    """
    Assessment Centre supporting internal centres and external partner centres.
    Scoped to partner organization if partner-owned.
    """
    name = models.CharField(max_length=200, db_index=True)
    code = models.CharField(
        max_length=32,
        unique=True,
        default=generate_centre_code,
        validators=[RegexValidator(r"^TM-C[A-Z0-9]{4,16}$", "Use TM-C followed by 4-16 alphanumeric characters.")],
    )
    partner = models.ForeignKey(
        Partner,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assessment_centres",
        help_text="Associated partner if this is an external partner centre",
    )
    contact_person = models.CharField(max_length=150, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "code"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Assessment(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        AWAITING_CONSENT = "AWAITING_CONSENT", "Awaiting consent"
        AWAITING_UPLOAD = "AWAITING_UPLOAD", "Awaiting fingerprint upload"
        PROCESSING = "PROCESSING", "Processing"
        NEEDS_RECAPTURE = "NEEDS_RECAPTURE", "Needs recapture"
        AWAITING_REVIEW = "AWAITING_REVIEW", "Awaiting staff review"
        REVIEWED = "REVIEWED", "Reviewed"
        REPORT_GENERATED = "REPORT_GENERATED", "Report generated"
        CANCELLED = "CANCELLED", "Cancelled"

    class ConsentStatus(models.TextChoices):
        PENDING = "PENDING", "Pending consent"
        GRANTED = "GRANTED", "Consent granted"
        REVOKED = "REVOKED", "Consent revoked"

    class Gender(models.TextChoices):
        MALE = "MALE", "Male"
        FEMALE = "FEMALE", "Female"
        OTHER = "OTHER", "Other"
        PREFER_NOT_TO_SAY = "PREFER_NOT_TO_SAY", "Prefer not to say"

    reference = models.CharField(
        max_length=32,
        unique=True,
        default=generate_assessment_reference,
        validators=[RegexValidator(r"^TM-A[A-Z0-9]{4,16}$", "Valid assessment reference required.")],
        db_index=True,
    )
    centre = models.ForeignKey(AssessmentCentre, on_delete=models.PROTECT, related_name="assessments")
    student_name = models.CharField(max_length=180, db_index=True)
    date_of_birth = models.DateField(db_index=True)
    gender = models.CharField(max_length=20, choices=Gender.choices, default=Gender.PREFER_NOT_TO_SAY)
    student_photo = models.ImageField(
        storage=PrivateDocumentStorage(),
        upload_to=student_photo_path,
        blank=True,
        max_length=255,
        help_text="Student photo (stored privately)",
    )
    # Guardian details for minors
    is_minor = models.BooleanField(default=False)
    guardian_name = models.CharField(max_length=180, blank=True)
    guardian_relationship = models.CharField(max_length=100, blank=True)
    guardian_phone = models.CharField(max_length=30, blank=True, validators=[validate_phone])
    guardian_email = models.EmailField(blank=True)

    # Consent Tracking
    consent_status = models.CharField(
        max_length=20,
        choices=ConsentStatus.choices,
        default=ConsentStatus.PENDING,
        db_index=True,
    )
    consent_recorded_at = models.DateTimeField(null=True, blank=True)
    consent_recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="recorded_assessment_consents",
    )
    consent_notes = models.TextField(blank=True, max_length=2000)

    # Lifecycle Status
    status = models.CharField(max_length=24, choices=Status.choices, default=Status.DRAFT, db_index=True)
    assessment_date = models.DateField(default=timezone.localdate)

    # Counsellor and Staff Observations (Page 5, 6, 7 of report)
    counsellor_observations = models.TextField(
        blank=True,
        max_length=5000,
        help_text="Professional observations from counselling session (self-reported interests, engagement)",
    )
    recommendations = models.TextField(
        blank=True,
        max_length=5000,
        help_text="Development & counselling guidance plan (practical educational guidance; not derived from fingerprints)",
    )
    counsellor_notes = models.TextField(
        blank=True,
        max_length=5000,
        help_text="Internal session notes and follow-up plan",
    )
    parent_feedback = models.TextField(blank=True, max_length=3000)
    follow_up_date = models.DateField(null=True, blank=True)

    # Ownership and Timestamps
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_assessments")
    assigned_counsellor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="assigned_assessments",
    )
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def clean(self):
        super().clean()
        if self.date_of_birth:
            today = timezone.localdate()
            age = today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
            self.is_minor = age < 18
            if self.is_minor and not self.guardian_name.strip():
                raise ValidationError({"guardian_name": "Guardian name is required for minors (under 18 years)."})

        if self.status not in (self.Status.DRAFT, self.Status.AWAITING_CONSENT, self.Status.CANCELLED):
            if self.consent_status != self.ConsentStatus.GRANTED:
                raise ValidationError(
                    "Fingerprint processing cannot proceed without verified guardian/student consent."
                )

    @property
    def age(self):
        if not self.date_of_birth:
            return None
        today = timezone.localdate()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

    def __str__(self):
        return f"{self.student_name} ({self.reference})"


class FingerprintSheet(models.Model):
    class SourceType(models.TextChoices):
        PHOTO = "PHOTO", "Mobile phone photo"
        SCAN = "SCAN", "Flatbed scanner"
        PDF = "PDF", "PDF document"

    class ProcessingStatus(models.TextChoices):
        PENDING = "PENDING", "Pending processing"
        SUCCESS = "SUCCESS", "Aligned & cropped"
        PARTIAL = "PARTIAL", "Partial alignment / warnings"
        FAILED = "FAILED", "Processing failed"

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="sheets")
    file = models.FileField(
        storage=PrivateDocumentStorage(),
        upload_to=sheet_upload_path,
        max_length=255,
    )
    original_filename = models.CharField(max_length=255)
    source_type = models.CharField(max_length=16, choices=SourceType.choices, default=SourceType.PHOTO)
    processing_status = models.CharField(
        max_length=20,
        choices=ProcessingStatus.choices,
        default=ProcessingStatus.PENDING,
    )
    processing_message = models.TextField(blank=True)
    alignment_confidence = models.FloatField(default=0.0)
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"Sheet for {self.assessment.reference} ({self.uploaded_at:%Y-%m-%d %H:%M})"


class FingerprintCrop(models.Model):
    class Finger(models.TextChoices):
        R_THUMB = "R_THUMB", "Right Thumb"
        R_INDEX = "R_INDEX", "Right Index"
        R_MIDDLE = "R_MIDDLE", "Right Middle"
        R_RING = "R_RING", "Right Ring"
        R_LITTLE = "R_LITTLE", "Right Little"
        L_THUMB = "L_THUMB", "Left Thumb"
        L_INDEX = "L_INDEX", "Left Index"
        L_MIDDLE = "L_MIDDLE", "Left Middle"
        L_RING = "L_RING", "Left Ring"
        L_LITTLE = "L_LITTLE", "Left Little"

    class QualityStatus(models.TextChoices):
        CLEAR = "CLEAR", "Clear"
        LOW_CONTRAST = "LOW_CONTRAST", "Low contrast"
        BLURRED = "BLURRED", "Blurred"
        SMUDGED = "SMUDGED", "Smudged / Over-inked"
        MISSING = "MISSING", "Missing / Blank"
        PARTIAL = "PARTIAL", "Partial / Clipped"

    class PatternClassification(models.TextChoices):
        ARCH = "ARCH", "Arch"
        LOOP = "LOOP", "Loop"
        WHORL = "WHORL", "Whorl"
        UNCLEAR = "UNCLEAR", "Unclear / Unclassifiable"
        NOT_CAPTURED = "NOT_CAPTURED", "Not captured"

    sheet = models.ForeignKey(FingerprintSheet, on_delete=models.CASCADE, related_name="crops")
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="crops")
    finger = models.CharField(max_length=16, choices=Finger.choices, db_index=True)
    image_file = models.ImageField(
        storage=PrivateDocumentStorage(),
        upload_to=crop_upload_path,
        max_length=255,
        blank=True,
    )
    quality_status = models.CharField(
        max_length=20,
        choices=QualityStatus.choices,
        default=QualityStatus.CLEAR,
    )
    sharpness_score = models.FloatField(default=0.0)
    contrast_score = models.FloatField(default=0.0)
    quality_flags = models.JSONField(default=list, blank=True)

    # Staff manual review / classification
    pattern = models.CharField(
        max_length=20,
        choices=PatternClassification.choices,
        default=PatternClassification.UNCLEAR,
    )
    staff_notes = models.CharField(max_length=255, blank=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="reviewed_fingerprints",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["finger"]
        constraints = [
            models.UniqueConstraint(fields=["sheet", "finger"], name="unique_finger_per_sheet"),
        ]

    def __str__(self):
        return f"{self.assessment.reference} - {self.get_finger_display()} ({self.get_pattern_display()})"


class AssessmentReport(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="reports")
    version = models.PositiveIntegerField(default=1)
    file = models.FileField(
        storage=PrivateDocumentStorage(),
        upload_to=report_upload_path,
        max_length=255,
    )
    summary_data = models.JSONField(default=dict, blank=True)
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    generated_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-version", "-generated_at"]
        constraints = [
            models.UniqueConstraint(fields=["assessment", "version"], name="unique_report_version_per_assessment"),
        ]

    def __str__(self):
        return f"Report v{self.version} for {self.assessment.reference}"


class AssessmentAuditEvent(models.Model):
    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="audit_events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(max_length=64, db_index=True)
    previous_state = models.CharField(max_length=64, blank=True)
    new_state = models.CharField(max_length=64, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.action} on {self.assessment.reference} by {self.actor}"
