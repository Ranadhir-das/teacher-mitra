from django.core.exceptions import ValidationError, PermissionDenied
from django.db import transaction
from django.utils import timezone

from .models import FollowUp, FollowUpHistory


def record_history(followup, actor, event_type, *, previous_status="", previous_scheduled_at=None):
    return FollowUpHistory.objects.create(
        followup=followup,
        event_type=event_type,
        actor=actor,
        previous_status=previous_status,
        new_status=followup.status,
        previous_scheduled_at=previous_scheduled_at,
        scheduled_at=followup.scheduled_at,
        followup_type=followup.followup_type,
    )


def locked_followup(followup, actor):
    from apps.leads.services import locked_lead
    from .permissions import visible_followups
    from django.shortcuts import get_object_or_404
    locked_lead(actor, followup.lead_id)
    return get_object_or_404(visible_followups(actor).select_for_update(), pk=followup.pk)



@transaction.atomic
def create_followup(
    *,
    lead,
    assigned_to,
    created_by,
    followup_type,
    scheduled_at,
    notes="",
):
    from apps.leads.services import locked_lead
    from .permissions import assignee_choices
    lead = locked_lead(created_by, lead.pk)
    if not assignee_choices(created_by, lead).filter(pk=assigned_to.pk).exists():
        raise PermissionDenied("Choose an accessible follow-up owner.")
    if scheduled_at < timezone.now():
        raise ValidationError(
            "Follow-up time cannot be in the past."
        )
    duplicate = FollowUp.objects.filter(
        lead=lead,
        assigned_to=assigned_to,
        followup_type=followup_type,
        scheduled_at=scheduled_at,
        status=FollowUp.Status.SCHEDULED,
    ).exists()
    if duplicate:
        raise ValidationError("An identical follow-up is already scheduled.")

    followup = FollowUp(
        lead=lead,
        assigned_to=assigned_to,
        created_by=created_by,
        followup_type=followup_type,
        scheduled_at=scheduled_at,
        notes=notes,
        status=FollowUp.Status.SCHEDULED,
    )

    followup.full_clean()
    followup.save()
    record_history(followup, created_by, FollowUpHistory.EventType.SCHEDULED)

    return followup


@transaction.atomic
def update_followup(*, followup, actor, scheduled_at=None, followup_type=None, notes=None):
    followup = locked_followup(followup, actor)
    if followup.status not in {FollowUp.Status.SCHEDULED, FollowUp.Status.MISSED}:
        raise ValidationError("Completed or cancelled follow-ups cannot be edited.")

    previous_status = followup.status
    previous_scheduled_at = followup.scheduled_at
    before = (followup.scheduled_at, followup.followup_type, followup.notes)
    if scheduled_at is not None:
        if scheduled_at < timezone.now():
            raise ValidationError("Follow-up time cannot be in the past.")
        followup.scheduled_at = scheduled_at
    if followup_type is not None:
        followup.followup_type = followup_type
    if notes is not None:
        followup.notes = notes

    duplicate = FollowUp.objects.filter(
        lead=followup.lead,
        assigned_to=followup.assigned_to,
        followup_type=followup.followup_type,
        scheduled_at=followup.scheduled_at,
        status=FollowUp.Status.SCHEDULED,
    ).exclude(pk=followup.pk).exists()
    if duplicate:
        raise ValidationError("An identical follow-up is already scheduled.")

    followup.full_clean()
    after = (followup.scheduled_at, followup.followup_type, followup.notes)
    if before == after:
        return followup

    followup.save(update_fields=["scheduled_at", "followup_type", "notes", "updated_at"])
    event_type = (
        FollowUpHistory.EventType.RESCHEDULED
        if previous_scheduled_at != followup.scheduled_at
        else FollowUpHistory.EventType.UPDATED
    )
    record_history(
        followup,
        actor,
        event_type,
        previous_status=previous_status,
        previous_scheduled_at=previous_scheduled_at,
    )
    return followup


@transaction.atomic
def complete_followup(
    *,
    followup,
    actor,
    outcome="",
    notes="",
):
    followup = locked_followup(followup, actor)
    if followup.status == FollowUp.Status.COMPLETED:
        raise ValidationError(
            "This follow-up is already completed."
        )

    if followup.status == FollowUp.Status.CANCELLED:
        raise ValidationError(
            "A cancelled follow-up cannot be completed."
        )

    previous_status = followup.status
    previous_scheduled_at = followup.scheduled_at
    followup.status = FollowUp.Status.COMPLETED
    followup.outcome = outcome
    followup.notes = notes
    followup.completed_at = timezone.now()

    followup.full_clean()
    followup.save(
        update_fields=[
            "status",
            "outcome",
            "notes",
            "completed_at",
            "updated_at",
        ]
    )
    record_history(
        followup,
        actor,
        FollowUpHistory.EventType.COMPLETED,
        previous_status=previous_status,
        previous_scheduled_at=previous_scheduled_at,
    )

    return followup


@transaction.atomic
def mark_followup_missed(*, followup, actor):
    followup = locked_followup(followup, actor)
    if followup.status != FollowUp.Status.SCHEDULED:
        raise ValidationError("Only scheduled follow-ups can be marked as missed.")
    if followup.scheduled_at > timezone.now():
        raise ValidationError("A follow-up cannot be marked as missed before its scheduled time.")

    previous_status = followup.status
    previous_scheduled_at = followup.scheduled_at
    followup.status = FollowUp.Status.MISSED
    followup.completed_at = None

    followup.full_clean()
    followup.save(
        update_fields=[
            "status",
            "completed_at",
            "updated_at",
        ]
    )
    record_history(
        followup,
        actor,
        FollowUpHistory.EventType.MISSED,
        previous_status=previous_status,
        previous_scheduled_at=previous_scheduled_at,
    )

    return followup


@transaction.atomic
def cancel_followup(*, followup, actor):
    followup = locked_followup(followup, actor)
    if followup.status == FollowUp.Status.COMPLETED:
        raise ValidationError(
            "A completed follow-up cannot be cancelled."
        )

    if followup.status == FollowUp.Status.CANCELLED:
        raise ValidationError(
            "This follow-up is already cancelled."
        )

    previous_status = followup.status
    previous_scheduled_at = followup.scheduled_at
    followup.status = FollowUp.Status.CANCELLED
    followup.completed_at = None

    followup.full_clean()
    followup.save(
        update_fields=[
            "status",
            "completed_at",
            "updated_at",
        ]
    )
    record_history(
        followup,
        actor,
        FollowUpHistory.EventType.CANCELLED,
        previous_status=previous_status,
        previous_scheduled_at=previous_scheduled_at,
    )

    return followup
