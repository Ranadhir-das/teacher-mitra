from django.contrib import admin
from .models import LeadCallFeedback, VaaniLeadSync, VaaniWebhookEvent


@admin.register(VaaniLeadSync)
class VaaniLeadSyncAdmin(admin.ModelAdmin):
    list_display = ("lead", "sync_status", "vaani_lead_id", "vaani_assigned_caller", "vaani_status", "attempt_count", "last_synced_at")
    list_filter = ("sync_status",)
    search_fields = ("lead__full_name", "lead__phone", "vaani_lead_id", "vaani_assigned_caller")
    raw_id_fields = ("lead",)


@admin.register(LeadCallFeedback)
class LeadCallFeedbackAdmin(admin.ModelAdmin):
    list_display = ("lead", "outcome_label", "outcome_category", "duration_seconds", "caller_name", "is_visible_to_partner", "started_at")
    list_filter = ("outcome_category", "is_visible_to_partner", "source_system")
    search_fields = ("lead__full_name", "lead__phone", "raw_notes", "partner_feedback", "caller_name")
    raw_id_fields = ("lead",)


@admin.register(VaaniWebhookEvent)
class VaaniWebhookEventAdmin(admin.ModelAdmin):
    list_display = ("event_type", "processed_status", "vaani_lead_id", "lead", "received_at")
    list_filter = ("event_type", "processed_status")
    search_fields = ("event_id", "vaani_lead_id", "error_message")
    readonly_fields = ("event_id", "payload", "received_at")
