from django.contrib import admin

from .models import FollowUp, FollowUpHistory


@admin.register(FollowUp)
class FollowUpAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "lead",
        "followup_type",
        "scheduled_at",
        "assigned_to",
        "status",
        "completed_at",
        "created_at",
    )

    list_filter = (
        "status",
        "followup_type",
        "assigned_to",
        "scheduled_at",
    )

    search_fields = (
        "lead__full_name",
        "lead__phone",
        "lead__email",
        "assigned_to__username",
        "assigned_to__email",
    )

    readonly_fields = (
        "lead",
        "assigned_to",
        "followup_type",
        "scheduled_at",
        "status",
        "outcome",
        "notes",
        "created_by",
        "created_at",
        "updated_at",
        "completed_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    ordering = (
        "scheduled_at",
        "pk",
    )

    list_select_related = (
        "lead",
        "assigned_to",
        "created_by",
    )


@admin.register(FollowUpHistory)
class FollowUpHistoryAdmin(admin.ModelAdmin):
    list_display = ("followup", "event_type", "actor", "created_at", "new_status", "scheduled_at")
    list_filter = ("event_type", "new_status", "created_at")
    search_fields = ("followup__lead__full_name", "actor__username", "actor__email")
    readonly_fields = tuple(field.name for field in FollowUpHistory._meta.fields)
    ordering = ("-created_at", "-pk")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
