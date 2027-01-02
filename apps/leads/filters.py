from django.db.models import Case, IntegerField, Q, Value, When
from .forms import LeadFilterForm
from .validators import normalize_phone
from django.core.exceptions import ValidationError


def filter_leads(queryset, params, actor):
    form = LeadFilterForm(params, actor=actor)
    if not form.is_valid():
        return queryset.none(), form
    data = form.cleaned_data
    if data.get("partner"):
        queryset = queryset.filter(partner=data["partner"])
    if data.get("search"):
        term = data["search"]
        query = Q(full_name__icontains=term) | Q(phone__icontains=term) | Q(alternate_phone__icontains=term) | Q(email__icontains=term)
        try:
            normalized = normalize_phone(term)
            if normalized:
                query |= Q(phone__icontains=normalized) | Q(alternate_phone__icontains=normalized)
        except ValidationError:
            pass
        queryset = queryset.filter(query)
    for key in ("status", "priority", "lead_source"):
        if data.get(key):
            queryset = queryset.filter(**{key: data[key]})
    if data.get("assigned_to"):
        queryset = queryset.filter(assigned_counsellor=data["assigned_to"])
    for key in ("city", "state"):
        if data.get(key):
            queryset = queryset.filter(**{key + "__iexact": data[key]})
    if data.get("created_from"):
        queryset = queryset.filter(created_at__date__gte=data["created_from"])
    if data.get("created_to"):
        queryset = queryset.filter(created_at__date__lte=data["created_to"])
    activity = data.get("activity") or "active"
    if activity != "all":
        queryset = queryset.filter(is_active=activity == "active")
    call_outcome = data.get("call_outcome")
    if call_outcome == "NOT_CALLED":
        queryset = queryset.filter(call_feedbacks__isnull=True)
    elif call_outcome:
        from django.db.models import OuterRef, Subquery
        from apps.calls.models import LeadCallFeedback
        latest_cat = Subquery(
            LeadCallFeedback.objects.filter(lead_id=OuterRef("pk"))
            .order_by("-started_at", "-pk")
            .values("outcome_category")[:1]
        )
        queryset = queryset.annotate(_latest_call_cat=latest_cat).filter(_latest_call_cat=call_outcome)
    vaani_sync = data.get("vaani_sync")
    if vaani_sync == "SYNCED":
        queryset = queryset.filter(vaani_sync__sync_status__in=["SYNCED", "DUPLICATE_LINKED"])
    elif vaani_sync == "PENDING":
        queryset = queryset.filter(vaani_sync__sync_status="PENDING")
    elif vaani_sync == "FAILED":
        queryset = queryset.filter(vaani_sync__sync_status="FAILED")
    elif vaani_sync == "NOT_SYNCED":
        queryset = queryset.filter(vaani_sync__isnull=True)
    ordering = {"newest": "-created_at", "oldest": "created_at", "name": "full_name", "updated": "-updated_at"}
    if data.get("sort") == "priority":
        queryset = queryset.annotate(priority_order=Case(
            When(priority="URGENT", then=Value(0)), When(priority="HIGH", then=Value(1)),
            When(priority="MEDIUM", then=Value(2)), default=Value(3), output_field=IntegerField(),
        )).order_by("priority_order", "-created_at", "-pk")
    else:
        queryset = queryset.order_by(ordering.get(data.get("sort"), "-created_at"), "-pk")
    return queryset, form
