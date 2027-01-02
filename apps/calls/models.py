"""Call feedback, Vaani CRM lead sync outbox, and inbound webhook audit models."""
from django.conf import settings
from django.db import models


class VaaniLeadSync(models.Model):
    """Tracks synchronization between a TeacherMitra Lead and Vaani CRM."""

    class SyncStatus(models.TextChoices):
        PENDING = "PENDING", "Pending sync"
        SYNCED = "SYNCED", "Synced"
        DUPLICATE_LINKED = "DUPLICATE_LINKED", "Linked to existing Vaani lead"
        FAILED = "FAILED", "Sync failed"
        SKIPPED = "SKIPPED", "Skipped"

    lead = models.OneToOneField(
        "leads.Lead",
        on_delete=models.CASCADE,
        related_name="vaani_sync",
    )
    sync_status = models.CharField(
        max_length=24,
        choices=SyncStatus.choices,
        default=SyncStatus.PENDING,
        db_index=True,
    )
    vaani_lead_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    vaani_status = models.CharField(max_length=64, blank=True)
    vaani_status_label = models.CharField(max_length=100, blank=True)
    vaani_assigned_caller = models.CharField(max_length=150, blank=True)
    vaani_assigned_at = models.DateTimeField(null=True, blank=True)
    attempt_count = models.PositiveSmallIntegerField(default=0)
    next_retry_at = models.DateTimeField(null=True, blank=True, db_index=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at", "-pk"]
        indexes = [
            models.Index(fields=["sync_status", "next_retry_at"]),
        ]

    @property
    def is_synced(self):
        return self.sync_status in (self.SyncStatus.SYNCED, self.SyncStatus.DUPLICATE_LINKED)

    def __str__(self):
        return f"Lead #{self.lead_id} -> Vaani #{self.vaani_lead_id or 'pending'} ({self.sync_status})"


class LeadCallFeedback(models.Model):
    """Stores call outcomes and partner-safe calling feedback synced from Vaani CRM."""

    class SourceSystem(models.TextChoices):
        VAANI = "VAANI", "Vaani Calling App"
        MANUAL = "MANUAL", "TeacherMitra CRM"

    class OutcomeCategory(models.TextChoices):
        INTERESTED = "INTERESTED", "Interested"
        CALLBACK = "CALLBACK", "Callback / Follow-up"
        CONNECTED = "CONNECTED", "Connected"
        NOT_CONNECTED = "NOT_CONNECTED", "Not Connected"
        NOT_INTERESTED = "NOT_INTERESTED", "Not Interested"
        INVALID = "INVALID", "Wrong Number"
        ADMISSION = "ADMISSION", "Admission Confirmed"

    lead = models.ForeignKey(
        "leads.Lead",
        on_delete=models.CASCADE,
        related_name="call_feedbacks",
    )
    source_system = models.CharField(
        max_length=16,
        choices=SourceSystem.choices,
        default=SourceSystem.VAANI,
        db_index=True,
    )
    external_call_id = models.BigIntegerField(null=True, blank=True, unique=True)
    external_event_id = models.UUIDField(null=True, blank=True, unique=True)
    direction = models.CharField(max_length=16, default="OUTBOUND")
    outcome = models.CharField(max_length=64, db_index=True)
    outcome_label = models.CharField(max_length=100)
    outcome_category = models.CharField(
        max_length=24,
        choices=OutcomeCategory.choices,
        default=OutcomeCategory.CONNECTED,
        db_index=True,
    )
    duration_seconds = models.PositiveIntegerField(default=0)
    started_at = models.DateTimeField(db_index=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    callback_at = models.DateTimeField(null=True, blank=True, db_index=True)
    interested_course = models.CharField(max_length=150, blank=True)
    expected_admission_year = models.CharField(max_length=40, blank=True)
    raw_notes = models.TextField(blank=True)
    partner_feedback = models.TextField(blank=True)
    is_visible_to_partner = models.BooleanField(default=True, db_index=True)
    caller_name = models.CharField(max_length=150, blank=True)
    edited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="edited_call_feedbacks",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-started_at", "-pk"]
        indexes = [
            models.Index(fields=["lead", "is_visible_to_partner", "-started_at"]),
            models.Index(fields=["outcome_category", "-started_at"]),
        ]

    @property
    def duration_display(self):
        secs = int(self.duration_seconds or 0)
        if secs <= 0:
            return "0s"
        mins, rem = divmod(secs, 60)
        if mins >= 60:
            hrs, mins = divmod(mins, 60)
            return f"{hrs}h {mins}m"
        if mins:
            return f"{mins}m {rem}s"
        return f"{rem}s"

    @property
    def display_partner_feedback(self):
        """Partner-safe feedback text (admin override takes precedence over sanitized caller note)."""
        if not self.is_visible_to_partner:
            return ""
        text = (self.partner_feedback or self.raw_notes or "").strip()
        return text

    @property
    def badge_tone(self):
        tones = {
            self.OutcomeCategory.INTERESTED: "emerald",
            self.OutcomeCategory.ADMISSION: "emerald",
            self.OutcomeCategory.CALLBACK: "amber",
            self.OutcomeCategory.CONNECTED: "sky",
            self.OutcomeCategory.NOT_CONNECTED: "slate",
            self.OutcomeCategory.NOT_INTERESTED: "rose",
            self.OutcomeCategory.INVALID: "rose",
        }
        return tones.get(self.outcome_category, "slate")

    def __str__(self):
        return f"Lead #{self.lead_id} · {self.outcome_label} ({self.started_at:%Y-%m-%d %H:%M})"


class VaaniWebhookEvent(models.Model):
    """Idempotency and audit log for inbound webhooks received from Vaani CRM."""

    class ProcessedStatus(models.TextChoices):
        PROCESSED = "PROCESSED", "Processed"
        IGNORED = "IGNORED", "Ignored"
        FAILED = "FAILED", "Failed"

    event_id = models.UUIDField(unique=True)
    event_type = models.CharField(max_length=50, db_index=True)
    vaani_lead_id = models.BigIntegerField(null=True, blank=True, db_index=True)
    lead = models.ForeignKey(
        "leads.Lead",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="vaani_webhook_events",
    )
    payload = models.JSONField(default=dict)
    processed_status = models.CharField(
        max_length=16,
        choices=ProcessedStatus.choices,
        default=ProcessedStatus.PROCESSED,
        db_index=True,
    )
    error_message = models.TextField(blank=True)
    received_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-received_at", "-pk"]

    def __str__(self):
        return f"{self.event_type} ({self.processed_status}) #{self.event_id}"
