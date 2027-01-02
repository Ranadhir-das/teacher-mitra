from django.db.models import Count, Q
from .forms import PartnerFilterForm, PortalLeadFilterForm
from .statuses import PUBLIC_STATUSES, public_status


def partner_list(queryset, params):
    form = PartnerFilterForm(params)
    queryset = queryset.select_related("user").annotate(total_leads=Count("leads"))
    if not form.is_valid():
        return queryset.none(), form
    data = form.cleaned_data
    if data.get("search"):
        term = data["search"]
        queryset = queryset.filter(Q(partner_code__icontains=term) | Q(business_name__icontains=term) | Q(contact_person__icontains=term) | Q(phone__icontains=term) | Q(email__icontains=term))
    for key in ("status", "partner_type"):
        if data.get(key):
            queryset = queryset.filter(**{key: data[key]})
    fp_filter = data.get("fingerprint_access")
    if fp_filter == "enabled":
        queryset = queryset.filter(fingerprint_assessment_enabled=True)
    elif fp_filter == "disabled":
        queryset = queryset.filter(fingerprint_assessment_enabled=False)
    ordering = {"newest": "-created_at", "oldest": "created_at", "name": "business_name", "leads": "-total_leads"}
    return queryset.order_by(ordering.get(data.get("sort"), "-created_at"), "-pk"), form


def portal_leads(queryset, params):
    form = PortalLeadFilterForm(params)
    if not form.is_valid():
        return queryset.none(), form
    data = form.cleaned_data
    if data.get("search"):
        term = data["search"]
        queryset = queryset.filter(Q(full_name__icontains=term) | Q(phone__icontains=term) | Q(email__icontains=term) | Q(desired_course__icontains=term))
    if data.get("status"):
        queryset = queryset.filter(status__in=PUBLIC_STATUSES[data["status"]][1])
    call_outcome = data.get("call_outcome")
    if call_outcome == "NOT_CALLED":
        queryset = queryset.exclude(call_feedbacks__is_visible_to_partner=True)
    elif call_outcome:
        from django.db.models import OuterRef, Subquery
        from apps.calls.models import LeadCallFeedback
        latest_cat = Subquery(
            LeadCallFeedback.objects.filter(lead_id=OuterRef("pk"), is_visible_to_partner=True)
            .order_by("-started_at", "-pk")
            .values("outcome_category")[:1]
        )
        queryset = queryset.annotate(_partner_latest_call_cat=latest_cat).filter(_partner_latest_call_cat=call_outcome)
    ordering = {"newest": "-created_at", "oldest": "created_at", "name": "full_name", "updated": "-updated_at"}
    return queryset.order_by(ordering.get(data.get("sort"), "-created_at"), "-pk"), form


def portal_cards(queryset):
    counts = dict(queryset.order_by().values_list("status").annotate(total=Count("id")))
    cards = [{"label": "Total leads submitted", "value": sum(counts.values()), "note": "Your referrals"}]
    for code, (label, statuses) in PUBLIC_STATUSES.items():
        cards.append({"label": label, "value": sum(counts.get(s, 0) for s in statuses), "note": "Current referral progress"})
    return cards


def portal_dashboard_summary(queryset):
    """Build compact, scannable KPIs and stage progress bars for the Partner Dashboard."""
    from datetime import timedelta
    from django.db.models.functions import TruncDate
    from django.utils import timezone
    from apps.leads.models import Lead

    counts = dict(queryset.order_by().values_list("status").annotate(total=Count("id")))
    total = sum(counts.values())
    closed_statuses = PUBLIC_STATUSES["CLOSED"][1]
    admission_count = counts.get(Lead.Status.ADMISSION_CONFIRMED, 0)
    closed_count = sum(counts.get(s, 0) for s in closed_statuses)
    in_progress_count = max(total - admission_count - closed_count, 0)
    conversion_rate = round((admission_count / total) * 100, 1) if total else 0.0

    today = timezone.localdate()
    month_start = today.replace(day=1)
    start_30 = today - timedelta(days=29)
    this_month_count = queryset.filter(created_at__date__gte=month_start).count()

    daily = dict(
        queryset.filter(created_at__date__gte=start_30, created_at__date__lte=today)
        .order_by()
        .annotate(day=TruncDate("created_at"))
        .values_list("day")
        .annotate(total=Count("pk"))
    )
    last_30_count = sum(daily.values())
    trend_labels = [(start_30 + timedelta(days=i)).strftime("%d %b") for i in range(30)]
    trend_values = [daily.get(start_30 + timedelta(days=i), 0) for i in range(30)]

    stage_colors = {
        "SUBMITTED": "#0284c7",
        "CONTACTING": "#0ea5e9",
        "COUNSELLING": "#8b5cf6",
        "APPLICATION": "#f59e0b",
        "ADMISSION": "#10b981",
        "CLOSED": "#64748b",
    }
    pipeline_stages = []
    chart_status_data = []
    for code, (label, statuses) in PUBLIC_STATUSES.items():
        val = sum(counts.get(s, 0) for s in statuses)
        pct = round((val / total) * 100, 1) if total else 0.0
        pipeline_stages.append({
            "code": code,
            "label": label,
            "value": val,
            "percent": pct,
            "color": stage_colors.get(code, "#0284c7"),
        })
        if val:
            chart_status_data.append({"label": label, "value": val, "color": stage_colors.get(code, "#0284c7")})

    return {
        "total_referrals": total,
        "in_progress_count": in_progress_count,
        "admission_count": admission_count,
        "closed_count": closed_count,
        "this_month_count": this_month_count,
        "last_30_count": last_30_count,
        "conversion_rate": conversion_rate,
        "pipeline_stages": pipeline_stages,
        "chart_status_data": chart_status_data,
        "chart_trend_data": {"labels": trend_labels, "values": trend_values},
    }


def decorate_leads(leads):
    leads_list = list(leads)
    lead_ids = [lead.pk for lead in leads_list]
    latest_map = {}
    count_map = {}
    if lead_ids:
        from apps.calls.models import LeadCallFeedback
        for fb in (
            LeadCallFeedback.objects.filter(lead_id__in=lead_ids, is_visible_to_partner=True)
            .order_by("-started_at", "-pk")
        ):
            count_map[fb.lead_id] = count_map.get(fb.lead_id, 0) + 1
            if fb.lead_id not in latest_map:
                latest_map[fb.lead_id] = {
                    "outcome_label": fb.outcome_label,
                    "outcome_category": fb.outcome_category,
                    "badge_tone": fb.badge_tone,
                    "started_at": fb.started_at,
                    "callback_at": fb.callback_at,
                    "duration_display": fb.duration_display,
                    "feedback": fb.display_partner_feedback,
                }
    for lead in leads_list:
        lead.public_progress = public_status(lead)
        lead.latest_call_update = latest_map.get(lead.pk)
        lead.partner_call_count = count_map.get(lead.pk, 0)
    return leads_list


REPORT_PERIODS = {
    "all": ("All time", None, 30),
    "7d": ("Last 7 days", 7, 7),
    "30d": ("Last 30 days", 30, 30),
    "90d": ("Last 90 days", 90, 90),
    "month": ("This month", "month", 30),
}


def filter_report_queryset(queryset, period="all"):
    """Apply an optional date range filter on an already partner-scoped queryset."""
    from datetime import timedelta
    from django.utils import timezone

    period_key = period if period in REPORT_PERIODS else "all"
    label, span, trend_days = REPORT_PERIODS[period_key]
    today = timezone.localdate()

    if span == "month":
        start_date = today.replace(day=1)
        scoped = queryset.filter(created_at__date__gte=start_date, created_at__date__lte=today)
        trend_days = max((today - start_date).days + 1, 1)
    elif isinstance(span, int):
        start_date = today - timedelta(days=span - 1)
        scoped = queryset.filter(created_at__date__gte=start_date, created_at__date__lte=today)
    else:
        scoped = queryset
    return scoped, period_key, label, trend_days


def partner_report(queryset, period="all"):
    """Aggregate only the already ownership-scoped queryset; never include private notes."""
    from datetime import timedelta
    import math
    import textwrap
    from django.db.models.functions import TruncDate, TruncMonth
    from django.utils import timezone
    from apps.leads.models import Lead, LeadStatusHistory

    scoped, period_key, period_label, trend_days = filter_report_queryset(queryset, period)

    counts = dict(scoped.order_by().values_list("status").annotate(total=Count("pk")))
    total = sum(counts.values())
    colors = ["#3b82f6", "#8b5cf6", "#06b6d4", "#f59e0b", "#ec4899", "#84cc16", "#6366f1", "#f97316", "#14b8a6", "#22c55e", "#f43f5e", "#64748b", "#a855f7", "#ef4444"]
    rows, stops, position = [], [], 0
    groups = [(code, label, {code}) for code, label in Lead.Status.choices if code not in {"LOST", "NOT_INTERESTED"}]
    groups.append(("LOST", "Lost / Not Interested", {"LOST", "NOT_INTERESTED"}))
    for index, (code, label, statuses) in enumerate(groups):
        value = sum(counts.get(status, 0) for status in statuses)
        end = position + (value / total * 100 if total else 0)
        color = colors[index % len(colors)]
        stops.append(f"{color} {position:.4f}% {end:.4f}%")
        rows.append({"code": code, "label": label, "value": value, "color": color, "percentage": round(value / total * 100, 1) if total else 0})
        position = end

    populated = sum(row["value"] > 0 for row in rows)
    offset = 0
    for row in rows:
        share = row["value"] / total * 100 if total else 0
        angle = math.radians((offset + share / 2) * 3.6 - 90)
        row.update({
            "arc": f"{share:.6f} {100 - share:.6f}",
            "offset": f"{-offset:.6f}",
            "percent_x": f"{250 + 190 * math.cos(angle):.2f}",
            "percent_y": f"{250 + 190 * math.sin(angle):.2f}",
            "label_x": f"{250 + 94 * math.cos(angle):.2f}",
            "label_y": f"{250 + 94 * math.sin(angle):.2f}",
            "label_lines": textwrap.wrap(row["label"], width=15),
            "show_percentage": share >= 4,
            "show_label": share >= 6 and populated <= 8,
        })
        offset += share

    # Accurate KPI breakdowns
    closed_statuses = PUBLIC_STATUSES["CLOSED"][1]
    admission_students = counts.get(Lead.Status.ADMISSION_CONFIRMED, 0)
    closed_students = sum(counts.get(s, 0) for s in closed_statuses)
    active_students = max(total - admission_students - closed_students, 0)
    conversion_rate = round((admission_students / total) * 100, 1) if total else 0.0

    # Public funnel stages (grouped cleanly for partners)
    stage_colors = {
        "SUBMITTED": "#0284c7",
        "CONTACTING": "#0ea5e9",
        "COUNSELLING": "#8b5cf6",
        "APPLICATION": "#f59e0b",
        "ADMISSION": "#10b981",
        "CLOSED": "#64748b",
    }
    funnel_stages = []
    for code, (label, statuses) in PUBLIC_STATUSES.items():
        val = sum(counts.get(s, 0) for s in statuses)
        pct = round((val / total) * 100, 1) if total else 0.0
        funnel_stages.append({
            "code": code,
            "label": label,
            "value": val,
            "percent": pct,
            "color": stage_colors.get(code, "#0284c7"),
        })

    # Daily trend over selected trend window (default 30 days)
    today = timezone.localdate()
    start = today - timedelta(days=trend_days - 1)
    daily = dict(
        scoped.filter(created_at__date__gte=start, created_at__date__lte=today)
        .order_by()
        .annotate(day=TruncDate("created_at"))
        .values_list("day")
        .annotate(total=Count("pk"))
    )
    peak = max(daily.values(), default=1) or 1
    trend = [
        {
            "day": start + timedelta(days=i),
            "value": daily.get(start + timedelta(days=i), 0),
            "height": round(daily.get(start + timedelta(days=i), 0) / peak * 100, 2),
        }
        for i in range(trend_days)
    ]

    # 6-month referral & admission comparison (always computed over partner's full queryset)
    months = []
    cur_year, cur_month = today.year, today.month
    for _ in range(6):
        months.append((cur_year, cur_month))
        cur_month -= 1
        if cur_month == 0:
            cur_month = 12
            cur_year -= 1
    months.reverse()
    six_month_start = today.replace(year=months[0][0], month=months[0][1], day=1)
    monthly_totals = dict(
        queryset.filter(created_at__date__gte=six_month_start)
        .order_by()
        .annotate(month=TruncMonth("created_at"))
        .values_list("month")
        .annotate(total=Count("pk"))
    )
    monthly_admissions = dict(
        queryset.filter(created_at__date__gte=six_month_start, status=Lead.Status.ADMISSION_CONFIRMED)
        .order_by()
        .annotate(month=TruncMonth("created_at"))
        .values_list("month")
        .annotate(total=Count("pk"))
    )
    monthly_lookup = {(dt.year, dt.month): val for dt, val in monthly_totals.items() if dt}
    monthly_adm_lookup = {(dt.year, dt.month): val for dt, val in monthly_admissions.items() if dt}
    import calendar
    monthly_series = {
        "labels": [f"{calendar.month_abbr[m]} {str(y)[2:]}" for y, m in months],
        "referrals": [monthly_lookup.get((y, m), 0) for y, m in months],
        "admissions": [monthly_adm_lookup.get((y, m), 0) for y, m in months],
    }

    # Top requested courses / programs (partner-safe aggregate)
    course_counts = {}
    for desired, selected_name in scoped.values_list("desired_course", "selected_course__name"):
        name = (desired or selected_name or "").strip() or "Not specified"
        course_counts[name] = course_counts.get(name, 0) + 1
    top_courses = sorted(course_counts.items(), key=lambda pair: (-pair[1], pair[0]))[:6]
    max_course_val = top_courses[0][1] if top_courses else 1
    top_course_rows = [
        {
            "name": name,
            "count": count,
            "percent": round((count / total) * 100, 1) if total else 0.0,
            "bar_width": round((count / max_course_val) * 100, 1),
        }
        for name, count in top_courses
    ]

    # Recent partner-safe activity timeline (no internal notes, no staff identities)
    activity = list(
        LeadStatusHistory.objects.filter(lead__in=scoped)
        .order_by("-changed_at", "-pk")
        .values("lead_id", "lead__full_name", "new_status", "changed_at")[:12]
    )
    labels = dict(Lead.Status.choices)
    for item in activity:
        item["label"] = labels.get(item.pop("new_status"), "Updated")

    # Partner-safe calling outcomes & feedback analytics (strictly visible_to_partner=True on scoped leads)
    from apps.calls.mapping import PARTNER_OUTCOME_CATEGORIES
    from apps.calls.models import LeadCallFeedback

    scoped_calls = LeadCallFeedback.objects.filter(
        lead__in=scoped,
        is_visible_to_partner=True,
    ).select_related("lead")
    total_calls = scoped_calls.count()
    leads_called = scoped_calls.values("lead_id").distinct().count()
    call_coverage_pct = round((leads_called / total) * 100, 1) if total else 0.0

    # Latest visible outcome category per student lead in this report scope
    latest_cat_per_lead = {}
    for lid, cat in scoped_calls.order_by("-started_at", "-pk").values_list("lead_id", "outcome_category"):
        if lid not in latest_cat_per_lead:
            latest_cat_per_lead[lid] = cat

    cat_counts = {}
    for cat in latest_cat_per_lead.values():
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

    connected_cats = {
        LeadCallFeedback.OutcomeCategory.INTERESTED,
        LeadCallFeedback.OutcomeCategory.CALLBACK,
        LeadCallFeedback.OutcomeCategory.CONNECTED,
        LeadCallFeedback.OutcomeCategory.NOT_INTERESTED,
        LeadCallFeedback.OutcomeCategory.ADMISSION,
    }
    connected_leads = sum(cat_counts.get(c, 0) for c in connected_cats)
    connected_rate_pct = round((connected_leads / leads_called) * 100, 1) if leads_called else 0.0
    interested_leads = cat_counts.get(LeadCallFeedback.OutcomeCategory.INTERESTED, 0) + cat_counts.get(LeadCallFeedback.OutcomeCategory.ADMISSION, 0)
    pending_callbacks = scoped_calls.filter(callback_at__gte=timezone.now()).values("lead_id").distinct().count()

    call_outcome_rows = []
    for code, label, color in PARTNER_OUTCOME_CATEGORIES:
        val = cat_counts.get(code, 0)
        call_outcome_rows.append({
            "code": code,
            "label": label,
            "color": color,
            "value": val,
            "percent": round((val / total) * 100, 1) if total else 0.0,
        })
    not_called_count = max(total - leads_called, 0)
    call_outcome_rows.append({
        "code": "NOT_CALLED",
        "label": "Awaiting First Call",
        "color": "#94a3b8",
        "value": not_called_count,
        "percent": round((not_called_count / total) * 100, 1) if total else 0.0,
    })

    recent_call_feedbacks = []
    for fb in scoped_calls.order_by("-started_at", "-pk")[:10]:
        recent_call_feedbacks.append({
            "lead_id": fb.lead_id,
            "student_name": fb.lead.full_name,
            "outcome_label": fb.outcome_label,
            "badge_tone": fb.badge_tone,
            "duration_display": fb.duration_display,
            "started_at": fb.started_at,
            "callback_at": fb.callback_at,
            "interested_course": fb.interested_course,
            "feedback": fb.display_partner_feedback,
        })

    active_status_rows = [r for r in rows if r["value"] > 0]

    return {
        "report_total": total,
        "active_students": active_students,
        "admission_students": admission_students,
        "closed_students": closed_students,
        "conversion_rate": conversion_rate,
        "period": period_key,
        "period_label": period_label,
        "period_choices": [(k, v[0]) for k, v in REPORT_PERIODS.items()],
        "trend_days": trend_days,
        "status_rows": rows,
        "active_status_rows": active_status_rows,
        "funnel_stages": funnel_stages,
        "donut_gradient": ", ".join(stops) if total else "#e7ede9 0% 100%",
        "trend": trend,
        "trend_total": sum(daily.values()),
        "monthly_series": monthly_series,
        "top_courses": top_course_rows,
        "activity": activity,
        "call_stats": {
            "total_calls": total_calls,
            "leads_called": leads_called,
            "call_coverage_pct": call_coverage_pct,
            "connected_rate_pct": connected_rate_pct,
            "interested_leads": interested_leads,
            "pending_callbacks": pending_callbacks,
        },
        "call_outcome_rows": call_outcome_rows,
        "recent_call_feedbacks": recent_call_feedbacks,
    }
