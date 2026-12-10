import io

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.files.base import ContentFile
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.assessments.forms import (
    AssessmentRegistrationForm,
    AssessmentProfileEditForm,
    SheetUploadForm,
    FingerprintReviewForm,
    AssessmentConsentForm,
    AssessmentQuestionnaireForm,
    PersonalDevelopmentGoalForm,
)
from apps.assessments.models import (
    Assessment,
    AssessmentCentre,
    FingerprintSheet,
    FingerprintCrop,
    AssessmentReport,
    AssessmentAuditEvent,
    AssessmentQuestionnaire,
    PersonalDevelopmentGoal,
)
from apps.assessments.permissions import (
    visible_assessments,
    get_user_centres,
    require_assessment_access,
    require_fingerprint_assessment_access,
    can_review_assessments,
    can_record_consent,
)
from apps.assessments.services.sheet_generator import generate_printable_sheet
from apps.assessments.services.image_processing import process_fingerprint_sheet
from apps.assessments.services.report_generator import generate_assessment_report
from apps.assessments.services.questionnaire_scoring import (
    evaluate_questionnaire_results,
    summarize_fingerprint_review,
)


def _consent_is_granted(assessment):
    """Return whether biometric processing/access is currently consented."""
    return assessment.consent_status == Assessment.ConsentStatus.GRANTED


def _get_latest_crops_queryset(assessment):
    """
    Return a QuerySet containing at most one (latest uploaded) FingerprintCrop per finger.
    Prevents duplicate 20-crop galleries or form collisions when a cleaner sheet is re-uploaded.
    """
    latest_by_finger = {}
    for pk, finger in (
        assessment.crops.select_related("sheet")
        .order_by("sheet__uploaded_at", "pk")
        .values_list("pk", "finger")
    ):
        latest_by_finger[finger] = pk
    if not latest_by_finger:
        return assessment.crops.none()
    return (
        assessment.crops.filter(pk__in=list(latest_by_finger.values()))
        .select_related("reviewed_by", "sheet")
        .order_by("finger")
    )


@login_required
def dashboard(request):
    """Assessment dashboard with KPI metrics, filters, and access controls."""
    require_fingerprint_assessment_access(request.user)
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
    require_fingerprint_assessment_access(request.user)
    centres = get_user_centres(request.user)

    if not centres.exists() and request.user.role == "PARTNER":
        from apps.partners.models import Partner
        from apps.partners.services import ensure_partner_assessment_centre
        partner = Partner.objects.filter(
            user_id=request.user.pk,
            status=Partner.Status.ACTIVE,
            fingerprint_assessment_enabled=True,
        ).first()
        if partner:
            ensure_partner_assessment_centre(partner)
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
def assessment_edit(request, reference):
    """Update student profile details, portrait photo, contact/address & external observations."""
    assessment = get_object_or_404(
        Assessment.objects.select_related("centre", "created_by"),
        reference=reference,
    )
    require_assessment_access(request.user, assessment)

    if request.method == "POST":
        form = AssessmentProfileEditForm(request.POST, request.FILES, instance=assessment)
        if form.is_valid():
            with transaction.atomic():
                updated = form.save(commit=False)
                updated.full_clean()
                updated.save()
                AssessmentAuditEvent.objects.create(
                    assessment=updated,
                    actor=request.user,
                    action="PROFILE_UPDATED",
                    new_state=updated.status,
                    notes=f"Updated student profile details for {updated.student_name}.",
                )
            messages.success(request, f"Student profile for {assessment.student_name} updated successfully.")
            return redirect("assessments:detail", reference=assessment.reference)
    else:
        form = AssessmentProfileEditForm(instance=assessment)

    return render(
        request,
        "assessments/profile_edit.html",
        {"assessment": assessment, "form": form},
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
        sheets = assessment.sheets.all().order_by("-uploaded_at", "-pk")
        latest_sheet = sheets.first()
        crops = _get_latest_crops_queryset(assessment)
        reports = assessment.reports.all().order_by("-version")
        latest_report = reports.first()
    else:
        sheets = assessment.sheets.none()
        latest_sheet = None
        crops = assessment.crops.none()
        reports = assessment.reports.none()
        latest_report = None

    audit_events = assessment.audit_events.all().order_by("-created_at")[:15]
    latest_questionnaire = assessment.questionnaires.first()
    questionnaires = assessment.questionnaires.all()
    development_goals = assessment.development_goals.all()
    fingerprint_review_summary = summarize_fingerprint_review(list(crops)) if consent_granted else summarize_fingerprint_review([])
    questionnaire_summary = evaluate_questionnaire_results(
        latest_questionnaire,
        fallback_counsellor_notes=assessment.counsellor_observations or "",
    )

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
            "latest_report": latest_report,
            "audit_events": audit_events,
            "latest_questionnaire": latest_questionnaire,
            "questionnaires": questionnaires,
            "development_goals": development_goals,
            "fingerprint_review_summary": fingerprint_review_summary,
            "questionnaire_summary": questionnaire_summary,
            "can_review": can_review_assessments(request.user),
            "can_record_consent": can_record_consent(request.user, assessment),
        },
    )


@login_required
def consent_review(request, reference):
    """
    Dedicated view for reviewing and recording biometric consent for an assessment.
    Enforces authentication, role permissions, and assessment centre isolation.
    """
    assessment = get_object_or_404(
        Assessment.objects.select_related("centre", "centre__partner", "created_by", "consent_recorded_by"),
        reference=reference,
    )
    require_assessment_access(request.user, assessment)

    if not can_record_consent(request.user, assessment):
        raise PermissionDenied("You are not authorized to review or record biometric consent for this assessment.")

    if request.method == "POST":
        form = AssessmentConsentForm(request.POST, assessment=assessment)
        if form.is_valid():
            decision = form.cleaned_data["decision"]
            consenting_party = form.cleaned_data["consenting_party"]
            consenting_party_name = form.cleaned_data.get("consenting_party_name", "").strip()
            consent_method = form.cleaned_data["consent_method"]
            consent_method_label = dict(AssessmentConsentForm.CONSENT_METHOD_CHOICES).get(consent_method, consent_method)
            consenting_party_label = dict(AssessmentConsentForm.CONSENTING_PARTY_CHOICES).get(consenting_party, consenting_party)
            notes = form.cleaned_data.get("notes", "").strip()

            with transaction.atomic():
                assessment.refresh_from_db()
                previous_consent = assessment.consent_status
                previous_status = assessment.status

                formatted_notes = (
                    f"Consenting Party: {consenting_party_label} ({consenting_party_name or 'N/A'})\n"
                    f"Method: {consent_method_label}\n"
                    f"Recorded by: {request.user.name or request.user.email}"
                )
                if notes:
                    formatted_notes += f"\nDetails: {notes}"

                assessment.consent_status = decision
                assessment.consent_recorded_at = timezone.now()
                assessment.consent_recorded_by = request.user
                assessment.consent_notes = formatted_notes

                if decision == Assessment.ConsentStatus.GRANTED:
                    if assessment.status in (Assessment.Status.DRAFT, Assessment.Status.AWAITING_CONSENT):
                        assessment.status = Assessment.Status.AWAITING_UPLOAD
                    action_label = "CONSENT_GRANTED"
                    success_msg = f"Biometric consent granted and verified for {assessment.student_name}. Fingerprint collection is unlocked."
                else:  # REVOKED
                    if assessment.status not in (Assessment.Status.DRAFT, Assessment.Status.AWAITING_CONSENT, Assessment.Status.CANCELLED):
                        assessment.status = Assessment.Status.AWAITING_CONSENT
                    action_label = "CONSENT_REVOKED"
                    success_msg = f"Biometric consent has been recorded as {assessment.get_consent_status_display()} for {assessment.student_name}. Biometric processing is blocked."

                assessment.full_clean()
                assessment.save()

                AssessmentAuditEvent.objects.create(
                    assessment=assessment,
                    actor=request.user,
                    action=action_label,
                    previous_state=f"Consent: {previous_consent}, Status: {previous_status}",
                    new_state=f"Consent: {assessment.consent_status}, Status: {assessment.status}",
                    notes=(
                        f"Decision: {assessment.get_consent_status_display()}. "
                        f"Party: {consenting_party_label} ({consenting_party_name or 'N/A'}). "
                        f"Method: {consent_method_label}. "
                        + (f"Details: {notes}" if notes else "")
                    ),
                )

            messages.success(request, success_msg)
            return redirect("assessments:detail", reference=assessment.reference)
    else:
        form = AssessmentConsentForm(assessment=assessment)

    return render(
        request,
        "assessments/consent.html",
        {
            "assessment": assessment,
            "form": form,
            "consent_granted": _consent_is_granted(assessment),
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

    crops = list(_get_latest_crops_queryset(assessment))

    if not crops:
        messages.warning(
            request,
            "No fingerprint crops found. Please upload a collection sheet first.",
        )
        return redirect("assessments:detail", reference=reference)

    if request.method == "POST":
        form = FingerprintReviewForm(request.POST, crops=crops, assessment=assessment)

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
                    subtype_val = (form.cleaned_data.get(f"subtype_{crop.finger}") or "").strip()
                    ridge_val = form.cleaned_data.get(f"ridge_{crop.finger}")
                    notes_val = form.cleaned_data.get(
                        f"notes_{crop.finger}", ""
                    )

                    if pattern_val:
                        crop.pattern = pattern_val

                    if f"subtype_{crop.finger}" in request.POST:
                        crop.pattern_subtype = subtype_val
                    if f"ridge_{crop.finger}" in request.POST:
                        crop.ridge_count = ridge_val
                    crop.staff_notes = notes_val
                    crop.reviewed_by = request.user
                    crop.reviewed_at = timezone.now()
                    crop.save(
                        update_fields=[
                            "pattern",
                            "pattern_subtype",
                            "ridge_count",
                            "staff_notes",
                            "reviewed_by",
                            "reviewed_at",
                        ]
                    )

                # Update reviewer observations and recommendations if provided
                new_obs = form.cleaned_data.get("counsellor_observations")
                new_recs = form.cleaned_data.get("recommendations")
                update_fields = ["status"]
                if new_obs is not None:
                    assessment.counsellor_observations = new_obs.strip()
                    update_fields.append("counsellor_observations")
                if new_recs is not None:
                    assessment.recommendations = new_recs.strip()
                    update_fields.append("recommendations")

                assessment.status = Assessment.Status.REVIEWED
                assessment.save(update_fields=update_fields)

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
        form = FingerprintReviewForm(crops=crops, assessment=assessment)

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

    schema_param = request.POST.get("schema", "").strip()
    if schema_param and schema_param not in ("v2", "v12", "v3", "v3_complete", "v3_34page", "v3_final", "dmit_34", "v4_dmit", "classic_34"):
        raise Http404("Unsupported report schema version.")

    lang_param = request.POST.get("lang", "en").lower().strip() or "en"
    if lang_param not in ("en", "bn"):
        raise Http404("Unsupported language.")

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

        pdf_content, summary_data = generate_assessment_report(
            assessment,
            report_version=new_version,
            language=lang_param,
            return_summary=True,
            schema_version=schema_param or None,
        )

        report = AssessmentReport.objects.create(
            assessment=assessment,
            version=new_version,
            summary_data=summary_data,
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
            notes=f"Generated PDF Assessment Report version {new_version}"
                  + (f" ({schema_param}, {lang_param.upper()})" if schema_param else f" ({lang_param.upper()})")
                  + ".",
        )

    messages.success(
        request,
        f"Assessment Report v{new_version} generated successfully.",
    )
    if schema_param in ("dmit_34", "v4_dmit", "classic_34", "v3", "v3_complete", "v3_34page", "v3_final"):
        download_url = reverse(
            "assessments:report_download",
            kwargs={"reference": assessment.reference, "version": new_version},
        )
        return redirect(f"{download_url}?lang={lang_param}&schema={schema_param}")
    if lang_param != "en":
        download_url = reverse(
            "assessments:report_download",
            kwargs={"reference": assessment.reference, "version": new_version},
        )
        if schema_param in ("v2", "v12"):
            return redirect(f"{download_url}?lang={lang_param}&schema={schema_param}")
        return redirect(f"{download_url}?lang={lang_param}")
    return redirect(
        "assessments:report_download",
        reference=assessment.reference,
        version=new_version,
    )


@login_required
def report_download(request, reference, version):
    """Stream an access-controlled bilingual assessment PDF report (English / Bengali)."""
    require_fingerprint_assessment_access(request.user)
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

    lang = request.GET.get("lang", "en").lower().strip()
    if lang not in ("en", "bn"):
        raise Http404("Unsupported language.")

    schema_param = request.GET.get("schema", "").strip()
    if schema_param and schema_param not in ("v2", "v12", "v3_prototype", "v3", "v3_complete", "v3_34page", "v3_final", "dmit_34", "v4_dmit", "classic_34"):
        raise Http404("Unsupported report schema version.")

    if schema_param in ("dmit_34", "v4_dmit", "classic_34"):
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language=lang,
            schema_version="dmit_34",
        )
    elif schema_param in ("v3_34page", "v3_final"):
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language=lang,
            schema_version="v3_34page",
        )
    elif schema_param in ("v3", "v3_complete"):
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language=lang,
            schema_version="v3",
        )
    elif schema_param == "v3_prototype":
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language=lang,
            schema_version="v3_prototype",
        )
    elif schema_param in ("v2", "v12"):
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language=lang,
            schema_version="v2",
        )
    elif lang == "bn":
        pdf_content = generate_assessment_report(
            assessment,
            report_version=version,
            language="bn",
        )
    else:
        if report.file:
            report.file.seek(0)
            pdf_content = report.file.read()
        else:
            pdf_content = generate_assessment_report(
                assessment,
                report_version=version,
                language="en",
            )

    response = HttpResponse(pdf_content, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'inline; filename="TeacherMitra_Report_{assessment.reference}_{lang.upper()}.pdf"'
    )

    AssessmentAuditEvent.objects.create(
        assessment=assessment,
        actor=request.user,
        action="REPORT_DOWNLOADED",
        notes=f"Downloaded {lang.upper()} PDF Report v{version}",
    )
    return response


@login_required
def crop_image_view(request, crop_id):
    """Securely stream a private fingerprint crop image."""
    require_fingerprint_assessment_access(request.user)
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


@login_required
def questionnaire_edit(request, reference):
    """
    Dedicated view for creating and updating structured educational questionnaires.
    Supports versioning, auto-calculates archetype and preference metrics,
    and logs audit events.
    """
    assessment = get_object_or_404(
        Assessment.objects.select_related("centre", "created_by"),
        reference=reference,
    )
    require_assessment_access(request.user, assessment)

    existing_questionnaire = assessment.questionnaires.first()
    create_new_version = request.GET.get("new_version") == "1"

    if create_new_version or not existing_questionnaire:
        current_version = (existing_questionnaire.version + 1) if existing_questionnaire else 1
        instance = AssessmentQuestionnaire(assessment=assessment, version=current_version)
    else:
        instance = existing_questionnaire

    if request.method == "POST":
        form = AssessmentQuestionnaireForm(request.POST, instance=instance)
        if form.is_valid():
            with transaction.atomic():
                questionnaire = form.save(commit=False)
                questionnaire.assessment = assessment
                if questionnaire.status == AssessmentQuestionnaire.Status.COMPLETED:
                    if not questionnaire.completed_at:
                        questionnaire.completed_by = request.user
                        questionnaire.completed_at = timezone.now()
                else:
                    questionnaire.completed_by = None
                    questionnaire.completed_at = None
                questionnaire.save()

                AssessmentAuditEvent.objects.create(
                    assessment=assessment,
                    actor=request.user,
                    action="QUESTIONNAIRE_UPDATED",
                    notes=f"Saved Questionnaire v{questionnaire.version} ({questionnaire.get_status_display()})",
                )

            messages.success(
                request,
                f"Questionnaire v{questionnaire.version} saved successfully.",
            )
            return redirect("assessments:detail", reference=assessment.reference)
    else:
        form = AssessmentQuestionnaireForm(instance=instance)

    return render(
        request,
        "assessments/questionnaire.html",
        {
            "assessment": assessment,
            "form": form,
            "instance": instance,
            "existing_questionnaire": existing_questionnaire,
        },
    )


@login_required
def goal_create(request, reference):
    """Create a structured 30/90/180-day personal development goal."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)

    if request.method == "POST":
        form = PersonalDevelopmentGoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.assessment = assessment
            goal.save()

            AssessmentAuditEvent.objects.create(
                assessment=assessment,
                actor=request.user,
                action="DEVELOPMENT_GOAL_CREATED",
                notes=f"Created [{goal.get_timeframe_display()}] goal: {goal.goal_title}",
            )
            messages.success(request, f"Development goal '{goal.goal_title}' created successfully.")
            return redirect("assessments:detail", reference=assessment.reference)
    else:
        form = PersonalDevelopmentGoalForm()

    return render(
        request,
        "assessments/goal_form.html",
        {"assessment": assessment, "form": form, "title": "Add Development Goal"},
    )


@login_required
def goal_update(request, reference, goal_id):
    """Update progress or details on an existing development goal."""
    assessment = get_object_or_404(Assessment, reference=reference)
    require_assessment_access(request.user, assessment)
    goal = get_object_or_404(PersonalDevelopmentGoal, pk=goal_id, assessment=assessment)

    if request.method == "POST":
        form = PersonalDevelopmentGoalForm(request.POST, instance=goal)
        if form.is_valid():
            goal = form.save()
            AssessmentAuditEvent.objects.create(
                assessment=assessment,
                actor=request.user,
                action="DEVELOPMENT_GOAL_UPDATED",
                notes=f"Updated [{goal.get_timeframe_display()}] goal: {goal.goal_title} ({goal.get_status_display()})",
            )
            messages.success(request, f"Goal '{goal.goal_title}' updated successfully.")
            return redirect("assessments:detail", reference=assessment.reference)
    else:
        form = PersonalDevelopmentGoalForm(instance=goal)

    return render(
        request,
        "assessments/goal_form.html",
        {"assessment": assessment, "form": form, "title": f"Update Goal: {goal.goal_title}"},
    )

