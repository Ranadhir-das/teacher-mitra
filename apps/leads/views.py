import csv

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import DateTimeField, OuterRef, Subquery
from django.http import Http404, HttpResponse, HttpResponseBadRequest, StreamingHttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from . import services
from .filters import filter_leads
from .forms import LeadForm, LeadImportForm, AssignmentForm, StatusForm, NoteForm, ArchiveForm, BulkForm, TagForm, SECTIONS
from .imports import build_sample_csv, build_sample_xlsx, import_leads_from_file
from .csv_utils import safe_csv_cell
from .models import Lead, Tag
from .permissions import manageable_leads, visible_leads, optimized, can_create, can_assign, can_archive, is_admin

from apps.followups.models import FollowUp
from apps.followups.permissions import visible_followups
from .activity import build_lead_activity


class _CSVBuffer:
    def write(self, value):
        return value


def get_lead(actor, pk):
    return get_object_or_404(optimized(visible_leads(actor)), pk=pk)


def form_error(form, exc):
    if isinstance(exc, services.DuplicateLeadError):
        form.duplicate_matches = exc.matches
    if hasattr(exc, "message_dict"):
        for field, errors in exc.message_dict.items():
            form.add_error(field if field in form.fields else None, errors)
    else:
        form.add_error(None, exc)


@login_required
def lead_list(request, students=False):
    queryset = visible_leads(request.user)
    if students:
        queryset = queryset.filter(status=Lead.Status.ADMISSION_CONFIRMED)
    queryset, form = filter_leads(queryset, request.GET, request.user)
    now = timezone.now()
    scheduled = visible_followups(request.user).filter(
        lead_id=OuterRef("pk"),
        status=FollowUp.Status.SCHEDULED,
    )
    queryset = queryset.annotate(
        next_followup_at=Subquery(
            scheduled.filter(scheduled_at__gte=now).order_by("scheduled_at", "pk").values("scheduled_at")[:1],
            output_field=DateTimeField(),
        ),
        overdue_followup_at=Subquery(
            scheduled.filter(scheduled_at__lt=now).order_by("scheduled_at", "pk").values("scheduled_at")[:1],
            output_field=DateTimeField(),
        ),
    )
    page_size = form.cleaned_data.get("page_size") or 20
    page = Paginator(optimized(queryset).select_related("vaani_sync"), page_size).get_page(request.GET.get("page"))
    from apps.calls.models import LeadCallFeedback
    page_ids = [item.pk for item in page.object_list]
    latest_call_map = {}
    call_count_map = {}
    if page_ids:
        for fb in LeadCallFeedback.objects.filter(lead_id__in=page_ids).order_by("-started_at", "-pk"):
            call_count_map[fb.lead_id] = call_count_map.get(fb.lead_id, 0) + 1
            if fb.lead_id not in latest_call_map:
                latest_call_map[fb.lead_id] = fb
    for item in page.object_list:
        item.latest_call_feedback = latest_call_map.get(item.pk)
        item.call_attempts_count = call_count_map.get(item.pk, 0)
        try:
            item.vaani_sync_obj = item.vaani_sync
        except Exception:
            item.vaani_sync_obj = None
    query = request.GET.copy()
    query.pop("page", None)
    export_query = query.copy()
    if students:
        export_query["students"] = "1"
    return render(request, "leads/list.html", {"page_obj": page, "filter_form": form, "query": query.urlencode(),
        "export_query": export_query.urlencode(), "students": students, "can_create": can_create(request.user),
        "can_assign": can_assign(request.user), "is_admin": is_admin(request.user)})


@login_required
def lead_export(request):
    students = request.GET.get("students") == "1"
    queryset = visible_leads(request.user)
    if students:
        queryset = queryset.filter(status=Lead.Status.ADMISSION_CONFIRMED)
    queryset, form = filter_leads(queryset, request.GET, request.user)
    if not form.is_valid():
        return HttpResponseBadRequest("Please correct the filters before downloading.")
    queryset = queryset.select_related("selected_course", "partner", "assigned_counsellor")

    def rows():
        writer = csv.writer(_CSVBuffer())
        yield "\ufeff" + writer.writerow([
            "Lead ID", "Student", "Phone", "Email", "Status", "Priority", "Source",
            "Course", "Partner", "Counsellor", "City", "State", "Created", "Last updated", "Record status",
        ])
        for lead in queryset.iterator(chunk_size=500):
            yield writer.writerow([
                lead.pk,
                safe_csv_cell(lead.full_name),
                safe_csv_cell(lead.phone),
                safe_csv_cell(lead.email),
                safe_csv_cell(lead.get_status_display()),
                safe_csv_cell(lead.get_priority_display()),
                safe_csv_cell(lead.get_lead_source_display()),
                safe_csv_cell(lead.desired_course or (lead.selected_course.name if lead.selected_course_id else "")),
                safe_csv_cell(lead.partner.business_name if lead.partner_id else ""),
                safe_csv_cell(lead.assigned_counsellor.name if lead.assigned_counsellor_id else ""),
                safe_csv_cell(lead.city),
                safe_csv_cell(lead.state),
                timezone.localtime(lead.created_at).isoformat(),
                timezone.localtime(lead.updated_at).isoformat(),
                "Active" if lead.is_active else "Archived",
            ])

    filename = "students.csv" if students else "leads.csv"
    response = StreamingHttpResponse(rows(), content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
def lead_detail(request, pk):
    lead = get_lead(request.user, pk)

    sections = []

    for title, fields in SECTIONS[:3]:
        values = []

        for name in fields:
            field = lead._meta.get_field(name)

            value = (
                getattr(lead, f"get_{name}_display")()
                if field.choices
                else getattr(lead, name)
            )

            values.append(
                (
                    field.verbose_name.replace("_", " ").title(),
                    value,
                )
            )

        sections.append(
            (
                title,
                values,
            )
        )

    from apps.applications.models import Admission, Application
    now = timezone.now()
    followups = (
        visible_followups(request.user)
        .filter(lead=lead)
        .select_related(
            "assigned_to",
            "created_by",
        )
        .prefetch_related("history__actor")
        .order_by("-scheduled_at", "-pk")
    )

    upcoming_followups = followups.filter(status=FollowUp.Status.SCHEDULED, scheduled_at__gte=now).order_by("scheduled_at", "pk")
    next_followup = upcoming_followups.first()
    overdue_followup_count = followups.filter(status=FollowUp.Status.SCHEDULED, scheduled_at__lt=now).count()
    applications = lead.applications.prefetch_related("history__changed_by")
    admissions = lead.admissions.prefetch_related("history__actor")
    from django.conf import settings as django_settings
    from apps.calls.models import LeadCallFeedback, VaaniLeadSync
    call_feedbacks = list(
        LeadCallFeedback.objects.filter(lead=lead)
        .select_related("edited_by")
        .order_by("-started_at", "-pk")[:50]
    )
    vaani_sync = VaaniLeadSync.objects.filter(lead=lead).first()

    activity = build_lead_activity(
        lead=lead,
        notes=lead.notes.select_related("created_by"),
        status_history=lead.status_history.select_related(
            "changed_by"
        ),
        assignment_history=lead.assignment_history.select_related(
            "previous_counsellor",
            "new_counsellor",
            "assigned_by",
            "previous_team",
            "new_team",
        ),
        followups=followups,
        applications=applications,
        admissions=admissions,
        call_feedbacks=call_feedbacks,
    )

    return render(
        request,
        "leads/detail.html",
        {
            "lead": lead,
            "sections": sections,

            "notes": lead.notes.select_related(
                "created_by"
            ),

            "status_history": lead.status_history.select_related(
                "changed_by"
            ),

            "assignment_history": lead.assignment_history.select_related(
                "previous_counsellor",
                "new_counsellor",
                "assigned_by",
                "previous_team",
                "new_team",
            ),

            "followups": followups,
            "upcoming_followups": upcoming_followups,
            "next_followup": next_followup,
            "overdue_followup_count": overdue_followup_count,
            "now": now,

            "activity": activity,

            "can_manage_lead": manageable_leads(request.user).filter(pk=lead.pk).exists(),
            "can_assign": can_assign(request.user),
            "can_archive": can_archive(request.user),
            "is_admin": is_admin(request.user),
            "vaani_sync": vaani_sync,
            "call_feedbacks": call_feedbacks,
            "vaani_sync_enabled": bool(getattr(django_settings, "VAANI_SYNC_ENABLED", False)),
        },
    )


@login_required
@require_http_methods(["POST"])
def lead_vaani_retry(request, pk):
    if not is_admin(request.user):
        raise PermissionDenied("Only administrators can trigger Vaani CRM sync.")
    lead = get_lead(request.user, pk)
    from apps.calls.models import VaaniLeadSync
    from apps.calls.sync import sync_single_lead

    sync_row, _ = VaaniLeadSync.objects.get_or_create(lead=lead)
    if sync_row.is_synced:
        messages.info(request, f"This lead is already synced to Vaani (Lead #{sync_row.vaani_lead_id}).")
        return redirect("leads:detail", pk=pk)

    sync_row.sync_status = VaaniLeadSync.SyncStatus.PENDING
    sync_row.next_retry_at = timezone.now()
    sync_row.save(update_fields=["sync_status", "next_retry_at", "updated_at"])
    ok = sync_single_lead(lead.pk)
    sync_row.refresh_from_db()
    if ok:
        messages.success(request, f"Lead synced to Vaani CRM (Vaani Lead #{sync_row.vaani_lead_id}).")
    else:
        messages.error(request, f"Vaani sync failed: {sync_row.last_error or 'Connection error.'}")
    return redirect("leads:detail", pk=pk)


@login_required
@require_http_methods(["POST"])
def call_feedback_update(request, pk, feedback_id):
    if not is_admin(request.user):
        raise PermissionDenied("Only administrators can edit partner call feedback visibility.")
    lead = get_lead(request.user, pk)
    from apps.calls.models import LeadCallFeedback

    feedback = get_object_or_404(LeadCallFeedback, pk=feedback_id, lead=lead)
    action = (request.POST.get("mode") or "save").strip()
    if action == "toggle_visibility":
        feedback.is_visible_to_partner = not feedback.is_visible_to_partner
        feedback.edited_by = request.user
        feedback.save(update_fields=["is_visible_to_partner", "edited_by", "updated_at"])
        state = "visible to partner" if feedback.is_visible_to_partner else "hidden from partner"
        messages.success(request, f"Call feedback is now {state}.")
    else:
        partner_note = (request.POST.get("partner_feedback") or "").strip()[:5000]
        visible = request.POST.get("is_visible_to_partner") == "on"
        feedback.partner_feedback = partner_note
        feedback.is_visible_to_partner = visible
        feedback.edited_by = request.user
        feedback.save(update_fields=["partner_feedback", "is_visible_to_partner", "edited_by", "updated_at"])
        messages.success(request, "Partner-visible call feedback updated.")
    return redirect("leads:detail", pk=pk)


@login_required
@require_http_methods(["GET", "POST"])
def vaani_sync_monitor(request):
    if not is_admin(request.user):
        raise PermissionDenied("Only administrators can access the Vaani Sync Monitor.")
    from django.conf import settings as django_settings
    from apps.calls.models import LeadCallFeedback, VaaniLeadSync, VaaniWebhookEvent
    from apps.calls.sync import sync_pending_leads

    if request.method == "POST":
        include_failed = request.POST.get("include_failed") == "1"
        result = sync_pending_leads(limit=200, include_failed=include_failed)
        messages.success(
            request,
            f"Vaani sync sweep completed: {result['synced']} synced, {result['failed']} failed (of {result['processed']} checked).",
        )
        return redirect("leads:vaani-sync")

    sync_qs = VaaniLeadSync.objects.select_related("lead", "lead__partner")
    stats = {
        "total": sync_qs.count(),
        "synced": sync_qs.filter(sync_status__in=[VaaniLeadSync.SyncStatus.SYNCED, VaaniLeadSync.SyncStatus.DUPLICATE_LINKED]).count(),
        "pending": sync_qs.filter(sync_status=VaaniLeadSync.SyncStatus.PENDING).count(),
        "failed": sync_qs.filter(sync_status=VaaniLeadSync.SyncStatus.FAILED).count(),
        "total_calls": LeadCallFeedback.objects.count(),
    }
    recent_syncs = list(sync_qs.order_by("-updated_at", "-pk")[:30])
    recent_events = list(VaaniWebhookEvent.objects.select_related("lead").order_by("-received_at", "-pk")[:25])

    return render(
        request,
        "leads/vaani_sync_monitor.html",
        {
            "stats": stats,
            "recent_syncs": recent_syncs,
            "recent_events": recent_events,
            "vaani_enabled": bool(getattr(django_settings, "VAANI_SYNC_ENABLED", False)),
            "vaani_base_url": getattr(django_settings, "VAANI_API_BASE_URL", ""),
            "vaani_source_code": getattr(django_settings, "VAANI_WEBSITE_SOURCE_CODE", ""),
            "vaani_scope": getattr(django_settings, "VAANI_SYNC_SCOPE", "PARTNER_ONLY"),
            "webhook_configured": bool(getattr(django_settings, "VAANI_WEBHOOK_SECRET", "")),
        },
    )

@login_required
@require_http_methods(["GET", "POST"])
def lead_edit(request, pk=None):
    lead = get_lead(request.user, pk) if pk else None
    if lead and not lead.is_active:
        raise PermissionDenied("Restore the archived lead before editing.")
    if not lead and not can_create(request.user):
        raise PermissionDenied
    form = LeadForm(request.POST or None, instance=lead, actor=request.user)
    if request.method == "POST" and form.is_valid():
        data = {key: form.cleaned_data[key] for key in services.EDITABLE_FIELDS if key in form.cleaned_data}
        try:
            if lead:
                result = services.update_lead(request.user, lead.pk, data, tags=form.cleaned_data["tags"], confirm_duplicate=form.cleaned_data.get("confirm_duplicate", False))
            else:
                result = services.create_lead(request.user, data, tags=form.cleaned_data["tags"],
                    counsellor=form.cleaned_data.get("assigned_counsellor"), team=form.cleaned_data.get("assigned_team"),
                    confirm_duplicate=form.cleaned_data.get("confirm_duplicate", False))
        except ValidationError as exc:
            form_error(form, exc)
        else:
            messages.success(request, "Lead saved successfully.")
            return redirect("leads:detail", pk=result.pk)
    return render(request, "leads/form.html", {"form": form, "lead": lead})


@login_required
@require_http_methods(["GET", "POST"])
def lead_action(request, pk, action):
    lead = get_lead(request.user, pk)
    if action == "assign":
        if not can_assign(request.user):
            raise PermissionDenied
        form = AssignmentForm(request.POST or None, actor=request.user,
            initial={"assigned_counsellor": lead.assigned_counsellor, "assigned_team": lead.assigned_team})
    elif action == "status":
        form = StatusForm(request.POST or None, actor=request.user, lead=lead)
    elif action == "note":
        form = NoteForm(request.POST or None)
    elif action == "archive":
        if not can_archive(request.user):
            raise PermissionDenied
        form = ArchiveForm(request.POST or None, initial={"action": "archive" if lead.is_active else "restore"})
    else:
        raise Http404
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data
        try:
            if action == "assign":
                services.assign_lead(request.user, pk, data["assigned_counsellor"], data["assigned_team"], data["reason"])
            elif action == "status":
                services.change_status(request.user, pk, data["status"], data["note"])
            elif action == "note":
                services.add_note(request.user, pk, data["note"])
            else:
                services.archive_lead(request.user, pk, active=data["action"] == "restore")
        except ValidationError as exc:
            form_error(form, exc)
        else:
            messages.success(request, "Lead updated successfully.")
            return redirect("leads:detail", pk=pk)
    title = {"assign": "Assign lead", "status": "Change status", "note": "Add note", "archive": "Archive lead" if lead.is_active else "Restore lead"}[action]
    return render(request, "leads/action.html", {"form": form, "lead": lead, "title": title, "action": action})


@login_required
@require_http_methods(["POST"])
def bulk_action(request):
    if request.POST.get("confirm") == "yes":
        form = BulkForm(request.POST, actor=request.user)
        if form.is_valid():
            data = form.cleaned_data
            try:
                kwargs = {"counsellor": data["assigned_counsellor"], "team": data["assigned_team"], "reason": data["reason"]} if data["operation"] == "assign" else {"status": data["status"], "note": data["note"]}
                count = services.bulk_update(request.user, data["ids"], data["operation"], **kwargs)
            except ValidationError as exc:
                form_error(form, exc)
            else:
                messages.success(request, f"Bulk action completed for {count} leads.")
                return redirect("leads:list")
        raw_ids = request.POST.get("ids", "")
    else:
        raw_ids = ",".join(request.POST.getlist("selected"))
        form = BulkForm(actor=request.user, initial={"ids": raw_ids, "operation": request.POST.get("operation", "status")})
    try:
        ids = sorted(set(int(value) for value in raw_ids.split(",") if value))
    except ValueError:
        raise Http404
    if not ids or len(ids) > 100:
        messages.error(request, "Select between 1 and 100 leads.")
        return redirect("leads:list")
    selected = list(visible_leads(request.user).filter(pk__in=ids))
    if len(selected) != len(ids):
        raise PermissionDenied
    return render(request, "leads/bulk.html", {"form": form, "selected": selected})


@login_required
@require_http_methods(["GET", "POST"])
def lead_import(request):
    if not is_admin(request.user):
        raise PermissionDenied("Only administrators can import leads.")
    form = LeadImportForm(request.POST or None, request.FILES or None)
    result = None
    if request.method == "POST" and form.is_valid():
        try:
            result = import_leads_from_file(
                request.user,
                form.cleaned_data["file"],
                lead_source=form.cleaned_data.get("lead_source") or Lead.Source.OTHER,
                skip_duplicates=bool(form.cleaned_data.get("skip_duplicates", True)),
            )
        except ValidationError as exc:
            form_error(form, exc)
        else:
            if result["imported_count"]:
                messages.success(
                    request,
                    f"Imported {result['imported_count']} lead{'s' if result['imported_count'] != 1 else ''} from {result['filename']}.",
                )
            else:
                messages.warning(
                    request,
                    "No new leads were imported. Review the duplicate or validation details below.",
                )
            form = LeadImportForm(
                initial={
                    "lead_source": form.cleaned_data.get("lead_source") or Lead.Source.OTHER,
                    "skip_duplicates": bool(form.cleaned_data.get("skip_duplicates", True)),
                }
            )
    return render(request, "leads/import.html", {"form": form, "result": result})


@login_required
@require_http_methods(["GET"])
def lead_import_sample(request):
    if not is_admin(request.user):
        raise PermissionDenied("Only administrators can download the lead import template.")
    fmt = (request.GET.get("format") or "xlsx").strip().lower()
    if fmt == "csv":
        response = HttpResponse(build_sample_csv(), content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="teachermitra_leads_sample.csv"'
    else:
        response = HttpResponse(
            build_sample_xlsx(),
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        response["Content-Disposition"] = 'attachment; filename="teachermitra_leads_sample.xlsx"'
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "private, no-store"
    return response


@login_required
@require_http_methods(["GET", "POST"])
def tag_manage(request, pk=None):
    if not is_admin(request.user):
        raise PermissionDenied
    tag = get_object_or_404(Tag, pk=pk) if pk else None
    form = TagForm(request.POST or None, instance=tag)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Tag saved.")
        return redirect("leads:tags")
    return render(request, "leads/tags.html", {"form": form, "tags": Tag.objects.all(), "tag": tag})
