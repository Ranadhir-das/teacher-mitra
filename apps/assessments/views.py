import io

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.assessments.forms import (
    AssessmentRegistrationForm,
    SheetUploadForm,
    FingerprintReviewForm,
)
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentReport,
    AssessmentAuditEvent,
)
from apps.assessments.permissions import (
    visible_assessments,
    get_user_centres,
    require_assessment_access,
    can_review_assessments,
)
from apps.assessments.services.sheet_generator import generate_printable_sheet
from apps.assessments.services.image_processing import process_fingerprint_sheet
from apps.assessments.services.report_generator import generate_assessment_report


def _consent_is_granted(assessment):
    """Return whether biometric processing/access is currently consented."""
    return assessment.consent_status == Assessment.ConsentStatus.GRANTED


@login_required
def dashboard(request):
    """Assessment dashboard with KPI metrics, filters, and access controls."""
    qs = visible_assessments(request.user)

    status_filter = request.GET.get("status", "").strip()
    search_query = request.GET.get("search", "").strip()
    date_filter = request.GET.get("date", "").strip()

    if status_filter:
        qs = qs.filter(status=status_filter)

    if search_query:
        qs = qs.filter(
            Q(student_name__icontains=search_query)
            | Q(reference__icontains=search_query)
        )

    if date_filter:
        try:
            filter_date = timezone.datetime.fromisoformat(date_filter).date()
            qs = qs.filter(assessment_date=filter_date)
        except ValueError:
            pass

    base_qs = visible_assessments(request.user)
    total_count = base_qs.count()
    draft_count = base_qs.filter(
        status__in=[
            Assessment.Status.DRAFT,
            Assessment.Status.AWAITING_CONSENT,
        ]
    ).count()
    awaiting_upload_count = base_qs.filter(
        status=Assessment.Status.AWAITING_UPLOAD
    ).count()
    awaiting_review_count = base_qs.filter(
        status=Assessment.Status.AWAITING_REVIEW
    ).count()
    completed_count = base_qs.filter(
        status__in=[
            Assessment.Status.REVIEWED,
            Assessment.Status.REPORT_GENERATED,
        ]
    ).count()

    paginator = Paginator(
        qs.select_related("centre", "created_by").order_by("-created_at"),
        15,
    )
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "assessments/dashboard.html",
        {
            "page_obj": page_obj,
            "total_count": total_count,
            "draft_count": draft_count,
            "awaiting_upload_count": awaiting_upload_count,
            "awaiting_review_count": awaiting_review_count,
            "completed_count": completed_count,
            "status_filter": status_filter,
            "search_query": search_query,
            "date_filter": date_filter,
            "status_choices": Assessment.Status.choices,
        },
    )


@login_required
def assessment_create(request):
    """Student registration and consent recording."""
    centres = get_user_centres(request.user)

    if not centres.exists():
        messages.error(
            request,
            "No assessment centre is assigned to your profile. Contact support.",
        )
        return redirect("assessments:dashboard")

    if request.method == "POST":
        form = AssessmentRegistrationForm(
            request.POST,
            request.FILES,
            centres_queryset=centres,
        )

        if form.is_valid():
            with transaction.atomic():
                assessment = form.save(commit=False)
                assessment.created_by = request.user

                record_consent = form.cleaned_data.get("record_consent")

                if record_consent:
                    assessment.consent_status = Assessment.ConsentStatus.GRANTED
                    assessment.consent_recorded_at = timezone.now()
                    assessment.consent_recorded_by = request.user
                    assessment.status = Assessment.Status.AWAITING_UPLOAD
                else:
                    assessment.consent_status = Assessment.ConsentStatus.PENDING
                    assessment.status = Assessment.Status.AWAITING_CONSENT

                assessment.full_clean()
                assessment.save()

                AssessmentAuditEvent.objects.create(
                    assessment=assessment,
                    actor=request.user,
                    action="CREATED",
                    new_state=assessment.status,
                    notes=(
                        f"Registered student {assessment.student_name}. "
                        f"Consent: {assessment.get_consent_status_display()}."
                    ),
                )

            messages.success(
                request,
                f"Assessment {assessment.reference} created successfully.",
            )
            return redirect(
                "assessments:detail",
                reference=assessment.reference,
            )
    else:
        form = AssessmentRegistrationForm(centres_queryset=centres)

    return render(
        request,
        "assessments/form.html",
        {"form": form, "title": "Register Assessment"},
    )


@login_required
def assessment_detail(request, reference):
    """Assessment overview with consent-aware biometric data visibility."""
    assessment = get_object_or_404(
        Assessment.objects.select_related("centre", "created_by"),
        reference=reference,
    )
    require_assessment_access(request.user, assessment)

    consent_granted = _consent_is_granted(assessment)

    if consent_granted:
        sheets = assessment.sheets.all().order_by("-uploaded_at")
        latest_sheet = sheets.first()
        crops = assessment.crops.all().order_by("finger")
        reports = assessment.reports.all().order_by("-version")
    else:
        sheets = assessment.sheets.none()
        latest_sheet = None
        crops = assessment.crops.none()
        reports = assessment.reports.none()

    audit_events = assessment.audit_events.all().order_by("-created_at")[:15]

    return render(
        request,
        "assessments/detail.html",
        {
            "assessment": assessment,
            "consent_granted": consent_granted,
            "latest_sheet": latest_sheet,
            "sheets": sheets,
            "crops": crops,
            "reports": reports,
            "audit_events": audit_events,
            "can_review": can_review_assessments(request.user),
        },
    )


@login_required
def printable_sheet_download(request, reference):
    """Generate an A4 printable fingerprint collection PDF."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)

    if not _consent_is_granted(assessment):
        messages.error(
            request,
            "Consent must be recorded before printing the collection sheet.",
        )
        return redirect("assessments:detail", reference=reference)

    pdf_bytes = generate_printable_sheet(assessment)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'inline; filename="Fingerprint_Collection_Sheet_'
        f'{assessment.reference}.pdf"'
    )

    AssessmentAuditEvent.objects.create(
        assessment=assessment,
        actor=request.user,
        action="PRINTABLE_SHEET_DOWNLOADED",
        notes="Downloaded A4 printable collection sheet",
    )
    return response


@login_required
def sheet_upload(request, reference):
    """Upload a fingerprint sheet and run image processing."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)

    if not _consent_is_granted(assessment):
        messages.error(
            request,
            "Cannot upload fingerprints: consent is pending or revoked.",
        )
        return redirect("assessments:detail", reference=reference)

    if request.method == "POST":
        form = SheetUploadForm(request.POST, request.FILES)

        if form.is_valid():
            with transaction.atomic():
                assessment.refresh_from_db()
                if not _consent_is_granted(assessment):
                    messages.error(
                        request,
                        "Sheet upload aborted: consent was revoked.",
                    )
                    return redirect(
                        "assessments:detail",
                        reference=assessment.reference,
                    )

                sheet = form.save(commit=False)
                sheet.assessment = assessment
                sheet.uploaded_by = request.user
                sheet.original_filename = form.cleaned_data["file"].name
                sheet.save()

                assessment.status = Assessment.Status.PROCESSING
                assessment.save(update_fields=["status"])

                AssessmentAuditEvent.objects.create(
                    assessment=assessment,
                    actor=request.user,
                    action="SHEET_UPLOADED",
                    notes=f"Uploaded sheet: {sheet.original_filename}",
                )

            # The processing service also checks consent independently.
            success, message = process_fingerprint_sheet(sheet)

            if success:
                messages.success(request, f"Sheet processed: {message}")
                return redirect(
                    "assessments:review",
                    reference=assessment.reference,
                )

            messages.warning(request, f"Processing warning: {message}")
            return redirect(
                "assessments:detail",
                reference=assessment.reference,
            )
    else:
        form = SheetUploadForm()

    return render(
        request,
        "assessments/upload.html",
        {"assessment": assessment, "form": form},
    )


@login_required
def fingerprint_review(request, reference):
    """Staff review interface for fingerprint pattern classifications."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)

    if not _consent_is_granted(assessment):
        messages.error(
            request,
            "Fingerprint review is unavailable because consent is pending or revoked.",
        )
        return redirect("assessments:detail", reference=reference)

    if not can_review_assessments(request.user):
        messages.error(
            request,
            "Only authorized counsellors or administrators can review fingerprint patterns.",
        )
        return redirect("assessments:detail", reference=reference)

    crops = list(assessment.crops.all().order_by("finger"))

    if not crops:
        messages.warning(
            request,
            "No fingerprint crops found. Please upload a collection sheet first.",
        )
        return redirect("assessments:detail", reference=reference)

    if request.method == "POST":
        form = FingerprintReviewForm(request.POST, crops=crops)

        if form.is_valid():
            with transaction.atomic():
                assessment.refresh_from_db()
                if not _consent_is_granted(assessment):
                    messages.error(
                        request,
                        "Fingerprint review aborted: consent was revoked.",
                    )
                    return redirect(
                        "assessments:detail",
                        reference=assessment.reference,
                    )

                for crop in crops:
                    pattern_val = form.cleaned_data.get(
                        f"pattern_{crop.finger}"
                    )
                    notes_val = form.cleaned_data.get(
                        f"notes_{crop.finger}", ""
                    )

                    if pattern_val:
                        crop.pattern = pattern_val

                    crop.staff_notes = notes_val
                    crop.reviewed_by = request.user
                    crop.reviewed_at = timezone.now()
                    crop.save(
                        update_fields=[
                            "pattern",
                            "staff_notes",
                            "reviewed_by",
                            "reviewed_at",
                        ]
                    )

                assessment.status = Assessment.Status.REVIEWED
                assessment.save(update_fields=["status"])

                AssessmentAuditEvent.objects.create(
                    assessment=assessment,
                    actor=request.user,
                    action="FINGERPRINTS_REVIEWED",
                    new_state=assessment.status,
                    notes="Staff completed pattern classification review.",
                )

            messages.success(
                request,
                "All fingerprint classifications saved successfully.",
            )
            return redirect(
                "assessments:detail",
                reference=assessment.reference,
            )
    else:
        form = FingerprintReviewForm(crops=crops)

    return render(
        request,
        "assessments/review.html",
        {
            "assessment": assessment,
            "crops": crops,
            "form": form,
            "latest_sheet": assessment.sheets.order_by("-uploaded_at").first(),
        },
    )


@login_required
@require_POST
def generate_report_view(request, reference):
    """Generate a versioned assessment PDF report."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)

    if not _consent_is_granted(assessment):
        messages.error(
            request,
            "Report generation is unavailable because consent is pending or revoked.",
        )
        return redirect("assessments:detail", reference=reference)

    if not can_review_assessments(request.user):
        messages.error(
            request,
            "Only authorized staff can generate final reports.",
        )
        return redirect("assessments:detail", reference=reference)

    with transaction.atomic():
        # Re-check consent within transaction to prevent race conditions
        assessment.refresh_from_db()
        if not _consent_is_granted(assessment):
            messages.error(
                request,
                "Report generation aborted: consent was revoked.",
            )
            return redirect("assessments:detail", reference=reference)

        last_report = assessment.reports.select_for_update().order_by("-version").first()
        new_version = last_report.version + 1 if last_report else 1

        pdf_content = generate_assessment_report(
            assessment,
            report_version=new_version,
        )

        report = AssessmentReport.objects.create(
            assessment=assessment,
            version=new_version,
            generated_by=request.user,
        )
        report.file.save(
            f"report_{assessment.reference}_v{new_version}.pdf",
            ContentFile(pdf_content),
        )

        assessment.status = Assessment.Status.REPORT_GENERATED
        assessment.save(update_fields=["status"])

        AssessmentAuditEvent.objects.create(
            assessment=assessment,
            actor=request.user,
            action="REPORT_GENERATED",
            new_state=assessment.status,
            notes=f"Generated PDF Assessment Report version {new_version}.",
        )

    messages.success(
        request,
        f"Assessment Report v{new_version} generated successfully.",
    )
    return redirect(
        "assessments:report_download",
        reference=assessment.reference,
        version=new_version,
    )


@login_required
def report_download(request, reference, version):
    """Stream an access-controlled assessment PDF report."""
    assessment = get_object_or_404(Assessment, reference=reference)
    if not visible_assessments(request.user).filter(pk=assessment.pk).exists():
        raise Http404("Resource not found.")

    if not _consent_is_granted(assessment):
        raise Http404("Report unavailable.")

    report = get_object_or_404(
        AssessmentReport,
        assessment=assessment,
        version=version,
    )

    if not report.file:
        raise Http404("Report file not found.")

    report.file.seek(0)
    response = HttpResponse(report.file.read(), content_type="application/pdf")
    response["Content-Disposition"] = (
        f'inline; filename="TeacherMitra_Report_'
        f'{assessment.reference}_v{version}.pdf"'
    )

    AssessmentAuditEvent.objects.create(
        assessment=assessment,
        actor=request.user,
        action="REPORT_DOWNLOADED",
        notes=f"Downloaded PDF Report v{version}",
    )
    return response


@login_required
def crop_image_view(request, crop_id):
    """Securely stream a private fingerprint crop image."""
    crop = get_object_or_404(
        FingerprintCrop.objects.select_related("assessment"),
        pk=crop_id,
    )
    if not visible_assessments(request.user).filter(
        pk=crop.assessment_id
    ).exists():
        raise Http404("Resource not found.")

    if not _consent_is_granted(crop.assessment):
        raise Http404("Image unavailable.")

    if not crop.image_file:
        raise Http404("Crop image missing.")

    crop.image_file.seek(0)
    return HttpResponse(crop.image_file.read(), content_type="image/jpeg")
