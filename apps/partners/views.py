from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.views.decorators.debug import sensitive_post_parameters
from apps.leads.views import form_error
from apps.leads.models import Lead
from .models import Partner
from .permissions import manager_required, partner_required, onboarding_required
from .forms import PartnerForm, LoginAccountForm, PartnerStatusForm, AccountAccessForm, ProfileForm, SubmissionForm
from .queries import partner_list, portal_leads, portal_cards, decorate_leads
from . import services


@manager_required
def index(request):
    queryset, form = partner_list(Partner.objects.all(), request.GET)
    page = Paginator(queryset, 20).get_page(request.GET.get("page"))
    query = request.GET.copy()
    query.pop("page", None)
    pending_onboarding_count = Partner.objects.filter(status=Partner.Status.SUBMITTED).count()
    fp_enabled_count = Partner.objects.filter(status=Partner.Status.ACTIVE, fingerprint_assessment_enabled=True).count()
    return render(request, "partners/list.html", {
        "page_obj": page,
        "form": form,
        "query": query.urlencode(),
        "pending_onboarding_count": pending_onboarding_count,
        "fp_enabled_count": fp_enabled_count,
    })


@manager_required
def detail(request, pk):
    from apps.assessments.models import Assessment
    from .onboarding import progress as onboarding_progress

    partner = get_object_or_404(Partner.objects.select_related("user", "created_by"), pk=pk)
    leads = partner.leads.all()
    assessment_centres = list(partner.assessment_centres.all())
    assessments_count = Assessment.objects.filter(centre__partner=partner).count()
    cards = [
        {"label": "Total leads", "value": leads.count(), "note": "Attributed referrals"},
        {"label": "Active leads", "value": leads.filter(is_active=True).count(), "note": "Not archived"},
        {"label": "Interested leads", "value": leads.filter(status=Lead.Status.INTERESTED).count(), "note": "Current lead status"},
        {"label": "Admission confirmed", "value": leads.filter(status=Lead.Status.ADMISSION_CONFIRMED).count(), "note": "Lead status, not admission records"},
    ]
    return render(request, "partners/detail.html", {
        "partner": partner,
        "cards": cards,
        "recent_leads": leads[:5],
        "assessment_centres": assessment_centres,
        "assessments_count": assessments_count,
        "onboarding_progress": onboarding_progress(partner),
    })


@manager_required
@require_http_methods(["POST"])
def fingerprint_access(request, pk):
    enabled = str(request.POST.get("enabled", "")).strip().lower() in ("1", "true", "yes", "on", "enable")
    try:
        partner = services.set_fingerprint_assessment_access(request.user, pk, enabled)
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        if partner.fingerprint_assessment_enabled:
            messages.success(
                request,
                f"Fingerprint Assessment enabled for {partner.business_name}. Their isolated Assessment Centre is ready.",
            )
        else:
            messages.info(request, f"Fingerprint Assessment access revoked for {partner.business_name}.")
    next_url = request.POST.get("next", "")
    if next_url and next_url.startswith("/partners/"):
        return redirect(next_url)
    return redirect("partners:detail", pk=pk)


@sensitive_post_parameters("password", "password_confirm")
@manager_required
@require_http_methods(["GET", "POST"])
def edit(request, pk=None):
    partner = get_object_or_404(Partner, pk=pk) if pk else None
    form = PartnerForm(request.POST if request.method == "POST" else None, instance=partner)
    if request.method == "POST" and form.is_valid():
        data = {field: form.cleaned_data[field] for field in services.PARTNER_FIELDS if field in form.cleaned_data}
        try:
            if partner:
                result = services.update_partner(request.user, partner.pk, data)
            else:
                result = services.create_partner(request.user, data, create_login=form.cleaned_data["create_login"],
                    login_email=form.cleaned_data["login_email"], password=form.cleaned_data["password"])
        except ValidationError as exc:
            form_error(form, exc)
        else:
            messages.success(request, "Partner saved successfully.")
            return redirect("partners:detail", pk=result.pk)
    return render(request, "partners/form.html", {"form": form, "partner": partner})


@sensitive_post_parameters("password", "password_confirm")
@manager_required
@require_http_methods(["GET", "POST"])
def action(request, pk, action):
    partner = get_object_or_404(Partner, pk=pk)
    if action == "account":
        form = LoginAccountForm(request.POST if request.method == "POST" else None, initial={"login_email": partner.email})
        title = "Create login account"
    elif action == "account-access":
        form = AccountAccessForm(request.POST if request.method == "POST" else None)
        title = "Manage login access"
    else:
        form = PartnerStatusForm(request.POST if request.method == "POST" else None, initial={"status": partner.status})
        title = "Change partner status"
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            if action == "account":
                services.create_login(request.user, pk, data["login_email"], data["password"])
            elif action == "account-access":
                services.account_access(request.user, pk, data["is_active"])
            else:
                services.update_partner(request.user, pk, {"status": data["status"]})
        except ValidationError as exc:
            form_error(form, exc)
        else:
            messages.success(request, "Partner account updated.")
            return redirect("partners:detail", pk=pk)
    return render(request, "partners/action.html", {"partner": partner, "form": form, "title": title})


@onboarding_required
def portal_dashboard(request):
    if request.partner.status != "ACTIVE":
        from .onboarding import progress
        return render(request, "partner_portal/limited.html", {"partner": request.partner, "progress": progress(request.partner)})
    from .queries import portal_dashboard_summary
    queryset = request.partner.leads.all()
    summary = portal_dashboard_summary(queryset)

    assessments_count = 0
    recent_assessments = []
    if request.partner.fingerprint_assessment_enabled:
        from apps.assessments.models import Assessment
        partner_assessments = Assessment.objects.filter(centre__partner=request.partner).select_related("centre").order_by("-created_at")
        assessments_count = partner_assessments.count()
        recent_assessments = list(partner_assessments[:5])

    return render(request, "partner_portal/dashboard.html", {
        "partner": request.partner,
        "cards": portal_cards(queryset),
        "recent_leads": decorate_leads(list(queryset[:6])),
        "assessments_count": assessments_count,
        "recent_assessments": recent_assessments,
        **summary,
    })


@partner_required
def portal_list(request):
    queryset, form = portal_leads(request.partner.leads.all(), request.GET)
    page = Paginator(queryset, 20).get_page(request.GET.get("page"))
    decorate_leads(page.object_list)
    query = request.GET.copy()
    query.pop("page", None)
    return render(request, "partner_portal/leads.html", {"partner": request.partner, "form": form, "page_obj": page, "query": query.urlencode()})


@partner_required
def portal_detail(request, pk):
    lead = get_object_or_404(request.partner.leads.all(), pk=pk)
    decorate_leads([lead])
    values = [(lead._meta.get_field(field).verbose_name, getattr(lead, f"get_{field}_display")() if lead._meta.get_field(field).choices else getattr(lead, field)) for field in services.SUBMISSION_FIELDS]
    # Project only partner-safe fields from this already ownership-scoped lead.
    # Internal notes, assignment reasons and staff identities stay in the CRM.
    labels = dict(Lead.Status.choices)
    events = lead.status_history.order_by("-changed_at", "-pk").values(
        "previous_status", "new_status", "changed_at"
    )
    logs = Paginator(events, 20).get_page(request.GET.get("log_page"))
    for event in logs.object_list:
        event["previous_label"] = labels.get(event["previous_status"], "Submitted")
        event["new_label"] = labels.get(event["new_status"], "Updated")

    from apps.calls.models import LeadCallFeedback
    raw_calls = list(
        LeadCallFeedback.objects.filter(lead=lead, is_visible_to_partner=True)
        .order_by("-started_at", "-pk")[:50]
    )
    call_updates = [
        {
            "outcome_label": fb.outcome_label,
            "badge_tone": fb.badge_tone,
            "duration_display": fb.duration_display if fb.duration_seconds else "",
            "started_at": fb.started_at,
            "callback_at": fb.callback_at,
            "interested_course": fb.interested_course,
            "feedback": fb.display_partner_feedback,
        }
        for fb in raw_calls
    ]
    return render(request, "partner_portal/detail.html", {"partner": request.partner,
        "lead": lead, "values": values, "student_logs": logs, "call_updates": call_updates,
        "can_edit": services.can_edit_submission(request.user, lead)})


@partner_required
@require_http_methods(["GET", "POST"])
def portal_submit(request, pk=None):
    lead = get_object_or_404(request.partner.leads.all(), pk=pk) if pk else None
    if lead and not services.can_edit_submission(request.user, lead):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("This referral is already being processed.")
    form = SubmissionForm(request.POST if request.method == "POST" else None, instance=lead)
    if request.method == "POST" and form.is_valid():
        # Ignore no hidden ownership inputs: unknown submitted fields are rejected.
        unknown = set(request.POST) - set(form.fields) - {"csrfmiddlewaretoken"}
        if unknown:
            form.add_error(None, "The submission contains fields that are not permitted.")
        else:
            try:
                data = {field: form.cleaned_data[field] for field in services.SUBMISSION_FIELDS}
                if lead:
                    result = services.edit_submission(request.user, lead.pk, data, confirm_duplicate=form.cleaned_data["confirm_duplicate"])
                else:
                    result = services.submit_lead(request.user, data, confirm_duplicate=form.cleaned_data["confirm_duplicate"])
            except ValidationError as exc:
                form_error(form, exc)
            else:
                messages.success(request, "Your referral has been saved.")
                return redirect("partner-portal:detail", pk=result.pk)
    return render(request, "partner_portal/form.html", {"partner": request.partner, "form": form, "lead": lead})


@partner_required
@require_http_methods(["GET", "POST"])
def portal_profile(request):
    form = ProfileForm(request.POST if request.method == "POST" else None, instance=request.partner)
    if request.method == "POST" and form.is_valid():
        if set(request.POST) - set(form.fields) - {"csrfmiddlewaretoken"}:
            form.add_error(None, "Only the displayed contact fields can be updated.")
        else:
            try:
                services.update_profile(request.user, form.cleaned_data)
            except ValidationError as exc:
                form_error(form, exc)
            else:
                messages.success(request, "Profile updated. Your login email has not changed.")
                return redirect("partner-portal:profile")
    return render(request, "partner_portal/profile.html", {"partner": request.partner, "form": form})


@sensitive_post_parameters("password", "password_confirm")
@require_http_methods(["GET", "POST"])
def signup(request):
    from .forms import PartnerSignupForm
    if request.user.is_authenticated:
        return redirect("partner-portal:dashboard" if request.user.role == "PARTNER" else "dashboard:index")
    form = PartnerSignupForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        if set(request.POST) - set(form.fields) - {"csrfmiddlewaretoken"}:
            form.add_error(None, "Only the displayed registration fields are permitted.")
        else:
            try:
                services.register_partner({key: form.cleaned_data[key] for key in services.SIGNUP_FIELDS}, form.cleaned_data["password"])
            except ValidationError as exc:
                form_error(form, exc)
            else:
                messages.success(request, "Account created. Sign in to complete onboarding and submit it for approval.")
                return redirect("accounts:login")
    from config.seo import build_partner_signup_seo_context
    return render(request, "partner_portal/signup.html", {"form": form, **build_partner_signup_seo_context(request)})


@manager_required
@require_http_methods(["POST"])
def review(request, pk, decision):
    get_object_or_404(Partner, pk=pk)
    try:
        services.review_registration(request.user, pk, approve=decision == "approve")
    except ValidationError as exc:
        messages.error(request, " ".join(exc.messages))
    else:
        messages.success(request, "Partner registration approved." if decision == "approve" else "Partner registration rejected.")
    return redirect("partners:detail", pk=pk)


@partner_required
@require_http_methods(["GET", "POST"])
def portal_import(request):
    from apps.leads.forms import LeadImportForm
    from apps.leads.imports import import_leads_from_file

    form = LeadImportForm(request.POST or None, request.FILES or None, for_partner=True)
    result = None
    if request.method == "POST" and form.is_valid():
        unknown = set(request.POST) - set(form.fields) - {"csrfmiddlewaretoken"}
        if unknown:
            form.add_error(None, "Only the displayed import fields are permitted.")
        else:
            try:
                result = import_leads_from_file(
                    request.user,
                    form.cleaned_data["file"],
                    partner=request.partner,
                    skip_duplicates=bool(form.cleaned_data.get("skip_duplicates", True)),
                )
            except ValidationError as exc:
                form_error(form, exc)
            else:
                if result["imported_count"]:
                    messages.success(
                        request,
                        f"Imported {result['imported_count']} student referral{'s' if result['imported_count'] != 1 else ''} from {result['filename']}.",
                    )
                else:
                    messages.warning(
                        request,
                        "No new referrals were imported. Review the duplicate or validation details below.",
                    )
                form = LeadImportForm(
                    for_partner=True,
                    initial={"skip_duplicates": bool(form.cleaned_data.get("skip_duplicates", True))},
                )
    return render(request, "partner_portal/import.html", {"partner": request.partner, "form": form, "result": result})


@partner_required
@require_http_methods(["GET"])
def portal_import_sample(request):
    from django.http import HttpResponse
    from apps.leads.imports import build_sample_csv, build_sample_xlsx

    fmt = (request.GET.get("format") or "xlsx").strip().lower()
    if fmt == "csv":
        response = HttpResponse(build_sample_csv(), content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="teachermitra_partner_leads_sample.csv"'
    else:
        response = HttpResponse(
            build_sample_xlsx(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="teachermitra_partner_leads_sample.xlsx"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


@partner_required
def portal_reports(request):
    from .queries import partner_report
    period = (request.GET.get("period") or "all").strip().lower()
    return render(
        request,
        "partner_portal/reports.html",
        {"partner": request.partner, **partner_report(request.partner.leads.all(), period=period)},
    )


@partner_required
@require_http_methods(["GET"])
def portal_reports_export(request):
    """Download a partner-safe CSV summary of this partner's referrals only (no internal notes/staff)."""
    import csv
    from django.http import StreamingHttpResponse
    from django.utils import timezone
    from apps.leads.csv_utils import safe_csv_cell
    from .queries import filter_report_queryset
    from .statuses import public_status

    class _Buf:
        def write(self, value):
            return value

    period = (request.GET.get("period") or "all").strip().lower()
    scoped, period_key, _, _ = filter_report_queryset(
        request.partner.leads.select_related("selected_course").order_by("-created_at", "-pk"),
        period,
    )

    from apps.calls.models import LeadCallFeedback
    scoped_ids = list(scoped.values_list("pk", flat=True))
    latest_call_map = {}
    call_count_map = {}
    if scoped_ids:
        for fb in (
            LeadCallFeedback.objects.filter(lead_id__in=scoped_ids, is_visible_to_partner=True)
            .order_by("-started_at", "-pk")
        ):
            call_count_map[fb.lead_id] = call_count_map.get(fb.lead_id, 0) + 1
            if fb.lead_id not in latest_call_map:
                latest_call_map[fb.lead_id] = fb

    def rows():
        writer = csv.writer(_Buf())
        yield "\ufeff" + writer.writerow([
            "Student Name",
            "Phone",
            "Email",
            "Course Interest",
            "Progress Stage",
            "Call Attempts",
            "Latest Call Outcome",
            "Latest Call Date",
            "Next Callback",
            "Latest Call Feedback",
            "Priority",
            "City",
            "State",
            "Submitted On",
            "Last Updated",
        ])
        for lead in scoped.iterator(chunk_size=500):
            latest_fb = latest_call_map.get(lead.pk)
            yield writer.writerow([
                safe_csv_cell(lead.full_name),
                safe_csv_cell(lead.phone),
                safe_csv_cell(lead.email),
                safe_csv_cell(lead.desired_course or (lead.selected_course.name if lead.selected_course_id else "")),
                safe_csv_cell(public_status(lead)["label"]),
                call_count_map.get(lead.pk, 0),
                safe_csv_cell(latest_fb.outcome_label if latest_fb else "Awaiting call"),
                timezone.localtime(latest_fb.started_at).strftime("%Y-%m-%d %H:%M") if latest_fb and latest_fb.started_at else "",
                timezone.localtime(latest_fb.callback_at).strftime("%Y-%m-%d %H:%M") if latest_fb and latest_fb.callback_at else "",
                safe_csv_cell(latest_fb.display_partner_feedback if latest_fb else ""),
                safe_csv_cell(lead.get_priority_display()),
                safe_csv_cell(lead.city),
                safe_csv_cell(lead.state),
                timezone.localtime(lead.created_at).strftime("%Y-%m-%d %H:%M"),
                timezone.localtime(lead.updated_at).strftime("%Y-%m-%d %H:%M"),
            ])

    response = StreamingHttpResponse(rows(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="teachermitra_partner_report_{period_key}.csv"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


@manager_required
@require_http_methods(["GET", "POST"])
def delete(request, pk):
    from django.db.models.deletion import ProtectedError
    from django.urls import reverse
    partner = get_object_or_404(Partner, pk=pk)
    if request.method == "POST":
        try:
            services.delete_partner(request.user, pk)
        except ProtectedError:
            messages.error(request, "This partner has linked CRM records, documents or audit history and cannot be deleted. Deactivate the partner instead.")
            return redirect("partners:detail", pk=pk)
        messages.success(request, "Partner and associated login deleted.")
        return redirect("partners:list")
    return render(request, "accounts/delete_confirm.html", {"object_name": partner.business_name,
        "kind": "partner", "cancel_url": reverse("partners:detail", args=[pk])})
