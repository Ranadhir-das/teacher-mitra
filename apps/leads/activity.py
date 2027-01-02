from dataclasses import dataclass
from typing import Any
from django.utils import timezone

from apps.applications.models import Admission, Application
from apps.followups.models import FollowUp, FollowUpHistory


@dataclass
class ActivityItem:
    kind: str
    timestamp: Any
    title: str
    description: str = ""
    actor: str = ""
    icon: str = "•"
    object_id: int | None = None


def build_lead_activity(
    *,
    lead,
    notes,
    status_history,
    assignment_history,
    followups,
    applications=(),
    admissions=(),
    call_feedbacks=(),
):
    activities = []

    # Vaani / Calling feedback
    for call in call_feedbacks:
        parts = [call.outcome_label]
        if call.duration_seconds:
            parts.append(call.duration_display)
        if call.interested_course:
            parts.append(f"Course: {call.interested_course}")
        if call.callback_at:
            parts.append(f"Callback: {timezone.localtime(call.callback_at).strftime('%d %b %Y, %H:%M')}")
        if call.raw_notes:
            parts.append(call.raw_notes[:300])
        activities.append(
            ActivityItem(
                kind="CALL",
                timestamp=call.started_at,
                title=f"Vaani Call · {call.outcome_label}",
                description=" — ".join(parts),
                actor=call.caller_name or "Vaani Calling Team",
                icon="📞",
                object_id=call.pk,
            )
        )

    # Notes
    for note in notes:
        activities.append(
            ActivityItem(
                kind="NOTE",
                timestamp=note.created_at,
                title="Note added",
                description=note.note,
                actor=note.created_by.name,
                icon="📝",
                object_id=note.pk,
            )
        )

    # Status changes
    for event in status_history:
        previous = (
            event.get_previous_status_display()
            if event.previous_status
            else "Created"
        )

        activities.append(
            ActivityItem(
                kind="STATUS",
                timestamp=event.changed_at,
                title="Lead created" if not event.previous_status else "Status changed",
                description=(
                    event.get_new_status_display()
                    if not event.previous_status
                    else f"{previous} → {event.get_new_status_display()}"
                )
                + (f" — {event.note}" if event.note else ""),
                actor=event.changed_by.name,
                icon="🔄",
                object_id=event.pk,
            )
        )

    # Assignments
    for event in assignment_history:
        previous_counsellor = (
            event.previous_counsellor.name
            if event.previous_counsellor
            else "Unassigned"
        )

        new_counsellor = (
            event.new_counsellor.name
            if event.new_counsellor
            else "Unassigned"
        )

        activities.append(
            ActivityItem(
                kind="ASSIGNMENT",
                timestamp=event.assigned_at,
                title="Lead assigned",
                description=(
                    f"{previous_counsellor} → "
                    f"{new_counsellor}"
                    + (
                        f" — {event.reason}"
                        if event.reason
                        else ""
                    )
                ),
                actor=event.assigned_by.name,
                icon="👤",
                object_id=event.pk,
            )
        )

    # Follow-ups
    for followup in followups:
        events = list(followup.history.all())
        if not any(event.event_type == FollowUpHistory.EventType.SCHEDULED for event in events):
            # Pre-ledger follow-ups still need their synthetic creation event
            # even after later lifecycle events have been recorded.
            activities.append(ActivityItem(
                kind="FOLLOWUP",
                timestamp=followup.created_at,
                title="Follow-up scheduled",
                description=_followup_schedule_text(followup.followup_type, followup.scheduled_at),
                actor=followup.created_by.name,
                icon="📅",
                object_id=followup.pk,
            ))
        for event in events:
            activities.append(_followup_activity(event, outcome=followup.outcome))

    for application in applications:
        for event in application.history.all():
            status_labels = dict(Application.Status.choices)
            if not event.previous_status:
                title = "Application created"
                description = status_labels.get(event.new_status, event.new_status)
            elif event.previous_status != event.new_status:
                title = "Application status changed"
                description = f"{status_labels.get(event.previous_status, event.previous_status)} → {status_labels.get(event.new_status, event.new_status)}"
            else:
                title = "Application details updated"
                description = "Application information was updated."
            activities.append(ActivityItem(
                kind="APPLICATION",
                timestamp=event.changed_at,
                title=title,
                description=description,
                actor=event.changed_by.name,
                icon="📄",
                object_id=event.pk,
            ))

    for admission in admissions:
        for event in admission.history.all():
            status_labels = dict(Admission.Status.choices)
            if not event.previous_status:
                title = "Admission recorded"
                description = status_labels.get(event.new_status, event.new_status)
            elif event.previous_status != event.new_status:
                title = "Admission status changed"
                description = f"{status_labels.get(event.previous_status, event.previous_status)} → {status_labels.get(event.new_status, event.new_status)}"
            else:
                title = "Admission details updated"
                description = "Admission information was updated."
            activities.append(ActivityItem(
                kind="ADMISSION",
                timestamp=event.created_at,
                title=title,
                description=description,
                actor=event.actor.name,
                icon="🎓",
                object_id=event.pk,
            ))

    return sorted(
        activities,
        key=lambda item: item.timestamp,
        reverse=True,
    )


def _followup_schedule_text(followup_type, scheduled_at):
    label = dict(FollowUp.Type.choices).get(followup_type, followup_type)
    return f"{label} for {timezone.localtime(scheduled_at):%d %b %Y, %H:%M}"


def _followup_activity(event, *, outcome=""):
    event_titles = {
        FollowUpHistory.EventType.SCHEDULED: "Follow-up scheduled",
        FollowUpHistory.EventType.RESCHEDULED: "Follow-up rescheduled",
        FollowUpHistory.EventType.UPDATED: "Follow-up details updated",
        FollowUpHistory.EventType.COMPLETED: "Follow-up completed",
        FollowUpHistory.EventType.MISSED: "Follow-up marked missed",
        FollowUpHistory.EventType.CANCELLED: "Follow-up cancelled",
    }
    description = _followup_schedule_text(event.followup_type, event.scheduled_at)
    if event.event_type == FollowUpHistory.EventType.RESCHEDULED and event.previous_scheduled_at:
        previous = timezone.localtime(event.previous_scheduled_at)
        current = timezone.localtime(event.scheduled_at)
        label = dict(FollowUp.Type.choices).get(event.followup_type, event.followup_type)
        description = f"{label} moved from {previous:%d %b %Y, %H:%M} to {current:%d %b %Y, %H:%M}"
    elif event.event_type == FollowUpHistory.EventType.UPDATED:
        description = f"{description}. Details were updated."
    if event.event_type == FollowUpHistory.EventType.COMPLETED:
        description = _with_outcome(description, outcome)
    return ActivityItem(
        kind="FOLLOWUP",
        timestamp=event.created_at,
        title=event_titles.get(event.event_type, "Follow-up updated"),
        description=description,
        actor=event.actor.name,
        icon="📅",
        object_id=event.followup_id,
    )


def _with_outcome(description, outcome):
    return f"{description} — {outcome}" if outcome else description
