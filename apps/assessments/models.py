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
    student_phone = models.CharField(
        max_length=30,
        blank=True,
        validators=[validate_phone],
        help_text="Student contact mobile number (optional; falls back to guardian phone)",
    )
    student_address = models.TextField(
        blank=True,
        max_length=500,
        help_text="Student residential address shown on assessment report profile",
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

    class ReviewState(models.TextChoices):
        NOT_CAPTURED = "NOT_CAPTURED", "Not captured / Missing"
        AWAITING_REVIEW = "AWAITING_REVIEW", "Captured — Awaiting review"
        CLASSIFIED = "CLASSIFIED", "Reviewed & Classified (Arch / Loop / Whorl)"
        CONFIRMED_UNCLASSIFIABLE = "CONFIRMED_UNCLASSIFIABLE", "Reviewed — Confirmed Unclassifiable"
        REJECTED_QUALITY = "REJECTED_QUALITY", "Rejected — Insufficient image quality"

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
    pattern_subtype = models.CharField(
        max_length=16,
        blank=True,
        help_text="Optional DMIT subtype code (e.g., W1, W2, W3, UL, RL, AS, AT)",
    )
    ridge_count = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="Optional dermal ridge count (0–40) for quantitative compartment breakdown",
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

    @property
    def is_reviewed(self) -> bool:
        """Whether a human assessor has completed review on this impression."""
        return bool(self.reviewed_at is not None or self.reviewed_by_id is not None)

    @property
    def review_state(self) -> str:
        """
        Canonical fingerprint review state separating review completion from pattern classification:
        1. NOT_CAPTURED: Missing/blank crop or explicitly marked NOT_CAPTURED.
        2. AWAITING_REVIEW: Image captured/processed by pipeline, awaiting human review.
        3. REJECTED_QUALITY: Reviewed as unclassifiable due to degraded image quality
           (BLURRED, LOW_CONTRAST, SMUDGED, PARTIAL) or explicitly flagged as quality-rejected.
        4. CLASSIFIED: Human-reviewed and assigned ARCH, LOOP, or WHORL.
        5. CONFIRMED_UNCLASSIFIABLE: Human-reviewed and confirmed UNCLEAR / Unclassifiable.
        """
        if (
            self.pattern == self.PatternClassification.NOT_CAPTURED
            or self.quality_status == self.QualityStatus.MISSING
        ):
            return self.ReviewState.NOT_CAPTURED

        if not self.is_reviewed:
            return self.ReviewState.AWAITING_REVIEW

        if self.pattern in (
            self.PatternClassification.ARCH,
            self.PatternClassification.LOOP,
            self.PatternClassification.WHORL,
        ):
            return self.ReviewState.CLASSIFIED

        if self.quality_status in (
            self.QualityStatus.BLURRED,
            self.QualityStatus.LOW_CONTRAST,
            self.QualityStatus.SMUDGED,
            self.QualityStatus.PARTIAL,
        ) or "REJECTED_QUALITY" in (self.quality_flags or []):
            return self.ReviewState.REJECTED_QUALITY

        return self.ReviewState.CONFIRMED_UNCLASSIFIABLE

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


class AssessmentQuestionnaire(models.Model):
    """
    Student assessment questionnaire capturing structured educational, behavioural,
    learning preference, personality reflection, and career exploration responses.
    Maintained independently of biometric fingerprint collections.
    Versioned to preserve historical results.
    """
    class RespondentType(models.TextChoices):
        STUDENT = "STUDENT", "Student Self-Report"
        PARENT = "PARENT", "Parent / Guardian"
        COUNSELLOR = "COUNSELLOR", "Certified Counsellor"
        COMBINED = "COMBINED", "Collaborative Intake"

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "In Progress / Draft"
        PARTIAL = "PARTIAL", "Partially Completed"
        COMPLETED = "COMPLETED", "Completed"

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="questionnaires")
    version = models.PositiveIntegerField(default=1)
    respondent_type = models.CharField(max_length=24, choices=RespondentType.choices, default=RespondentType.COMBINED)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT, db_index=True)

    # Category A: Personal Interests
    # favorite_subjects, difficult_subjects, favorite_activities, hobbies, voluntary_topics, extracurricular_activities
    personal_interests = models.JSONField(default=dict, blank=True)

    # Category B: Self-Reported Learning Preferences
    # reading_writing, diagrams_visual, listening_discussion, hands_on_demos, group_work, individual_work, practice_problem_solving (ratings 1-5)
    learning_preferences = models.JSONField(default=dict, blank=True)

    # Category C: Study Habits
    # study_schedule, concentration_environment, revision_frequency, note_taking_habits, homework_habits, exam_prep_habits, time_management_difficulties
    study_habits = models.JSONField(default=dict, blank=True)

    # Category D: Personality Reflection
    # bird archetype responses (eagle, owl, peacock, dove items) + reflection on: teamwork, independence, decision_making, speaking_in_groups, response_to_challenges, organization, creativity, persistence, asking_for_help
    personality_reflection = models.JSONField(default=dict, blank=True)

    # Multiple Intelligences exploratory interest ratings (1-5 for linguistic, logical, spatial, kinesthetic, musical, interpersonal, intrapersonal, naturalistic)
    multiple_intelligences = models.JSONField(default=dict, blank=True)

    # Category E: Career Exploration
    # career_areas_of_interest, preferred_work_activities, connected_subjects, skills_to_develop, career_concerns_questions
    career_exploration = models.JSONField(default=dict, blank=True)

    # Category F: Parent/Guardian Observations
    # observed_interests, observed_strengths, development_areas, preferred_support_methods, parent_goals
    parent_observations = models.JSONField(default=dict, blank=True)

    # Category G: Counsellor Observations
    # interview_notes, observed_engagement, student_goals, recommendations, follow_up_requirements
    counsellor_observations = models.JSONField(default=dict, blank=True)

    # Calculated summary metrics cached for fast report generation
    calculated_metrics = models.JSONField(default=dict, blank=True)
    scoring_version = models.CharField(max_length=16, default="1.0")

    completed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="completed_questionnaires",
    )
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-version", "-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["assessment", "version"], name="unique_questionnaire_version_per_assessment"),
        ]

    def __str__(self):
        return f"Questionnaire v{self.version} ({self.get_respondent_type_display()}) for {self.assessment.reference}"


class PersonalDevelopmentGoal(models.Model):
    """
    Structured 30-day, 90-day, and 180-day personal development milestones
    linked to an assessment.
    """
    class Timeframe(models.TextChoices):
        DAYS_30 = "30_DAYS", "Next 30 Days (Foundation)"
        DAYS_90 = "90_DAYS", "Next 90 Days (Consolidation)"
        DAYS_180 = "180_DAYS", "Next 180 Days (Exploration / Strategic Alignment)"

    class Status(models.TextChoices):
        NOT_STARTED = "NOT_STARTED", "Not Started"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"
        DEFERRED = "DEFERRED", "Deferred"

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE, related_name="development_goals")
    timeframe = models.CharField(max_length=20, choices=Timeframe.choices, default=Timeframe.DAYS_30, db_index=True)
    goal_title = models.CharField(max_length=200)
    why_it_matters = models.TextField()
    action_steps = models.TextField(help_text="Concrete sequential action steps")
    support_needed = models.CharField(max_length=255, blank=True)
    target_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.IN_PROGRESS, db_index=True)
    review_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["timeframe", "target_date", "-created_at"]

    def __str__(self):
        return f"[{self.get_timeframe_display()}] {self.goal_title} ({self.assessment.reference})"

