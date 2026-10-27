from django.contrib import admin
from .models import (
    AssessmentCentre,
    Assessment,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentReport,
    AssessmentAuditEvent,
)


@admin.register(AssessmentCentre)
class AssessmentCentreAdmin(admin.ModelAdmin):
    list_display = ("name", "code", "partner", "city", "state", "is_active")
    search_fields = ("name", "code", "city")
    list_filter = ("is_active", "state")


class FingerprintCropInline(admin.TabularInline):
    model = FingerprintCrop
    extra = 0
    readonly_fields = ("finger", "quality_status", "sharpness_score", "contrast_score", "reviewed_at", "reviewed_by")


class FingerprintSheetInline(admin.TabularInline):
    model = FingerprintSheet
    extra = 0
    readonly_fields = ("original_filename", "source_type", "processing_status", "uploaded_by", "uploaded_at")


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ("reference", "student_name", "centre", "date_of_birth", "consent_status", "status", "created_at")
    search_fields = ("reference", "student_name", "guardian_name", "guardian_phone")
    list_filter = ("status", "consent_status", "centre", "is_minor")
    inlines = [FingerprintSheetInline, FingerprintCropInline]


@admin.register(AssessmentReport)
class AssessmentReportAdmin(admin.ModelAdmin):
    list_display = ("assessment", "version", "generated_by", "generated_at", "is_active")
    search_fields = ("assessment__reference", "assessment__student_name")


@admin.register(AssessmentAuditEvent)
class AssessmentAuditEventAdmin(admin.ModelAdmin):
    list_display = ("assessment", "actor", "action", "created_at")
    search_fields = ("assessment__reference", "action")
    list_filter = ("action",)
