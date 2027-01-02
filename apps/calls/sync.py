"""TeacherMitra <-> Vaani synchronization outbox and inbound webhook processor."""
from datetime import timedelta
import logging
import threading
import uuid

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.accounts.models import User
from apps.leads.models import Lead, LeadStatusHistory
from .mapping import classify_vaani_outcome, resolve_next_lead_status
from .models import LeadCallFeedback, VaaniLeadSync, VaaniWebhookEvent
from .vaani_client import VaaniClientError, push_batch_leads_to_vaani, push_single_lead_to_vaani

logger = logging.getLogger(__name__)

SYNC_BACKOFF_SECONDS = (30, 120, 600, 1800, 7200, 14400, 28800, 43200)
SYSTEM_USER_EMAIL = "vaani-sync@system.teachermitra.internal"
BATCH_CHUNK_SIZE = 100


def should_sync_lead(lead) -> bool:
    """Determine if a TeacherMitra lead is eligible for Vaani CRM sync."""
    if not getattr(settings, "VAANI_SYNC_ENABLED", False):
        return False
    if not getattr(settings, "VAANI_WEBSITE_API_KEY", ""):
        return False
    scope = (getattr(settings, "VAANI_SYNC_SCOPE", "PARTNER_ONLY") or "PARTNER_ONLY").upper()
    if scope == "ALL_LEADS":
        return bool(lead and lead.is_active)
    return bool(lead and lead.is_active and lead.partner_id is not None)


def get_vaani_system_user() -> User:
    """Return (or lazily create) the dedicated inactive system user for webhook audit entries."""
    user = User.objects.filter(email=SYSTEM_USER_EMAIL).first()
    if user:
        return user
    try:
        user = User(
            email=SYSTEM_USER_EMAIL,
            username="vaani_sync_bot",
            name="Vaani Calling Sync",
            role=User.Role.ADMIN,
            is_active=False,
            account_status=User.Status.INACTIVE,
        )
        user.set_unusable_password()
        user.save()
        return user
    except IntegrityError:
        return User.objects.get(email=SYSTEM_USER_EMAIL)


def _dispatch_single_async(lead_id: int) -> None:
    if not getattr(settings, "VAANI_SYNC_AUTO_DISPATCH", True):
        return
    if getattr(settings, "VAANI_SYNC_SYNC_DISPATCH", False):
        sync_single_lead(lead_id)
        return

    def _worker():
        from django.db import connections
        try:
            sync_single_lead(lead_id)
        except Exception as exc:
            logger.exception("Background Vaani single-lead sync failed lead_id=%s: %s", lead_id, exc)
        finally:
            connections.close_all()

    threading.Thread(target=_worker, name=f"tm-vaani-sync-{lead_id}", daemon=True).start()


def _dispatch_batch_async(lead_ids: list[int]) -> None:
    if not lead_ids or not getattr(settings, "VAANI_SYNC_AUTO_DISPATCH", True):
        return
    if getattr(settings, "VAANI_SYNC_SYNC_DISPATCH", False):
        sync_leads_batch(lead_ids)
        return

    def _worker():
        from django.db import connections
        try:
            sync_leads_batch(lead_ids)
        except Exception as exc:
            logger.exception("Background Vaani batch sync failed count=%s: %s", len(lead_ids), exc)
        finally:
            connections.close_all()

    threading.Thread(target=_worker, name=f"tm-vaani-batch-{len(lead_ids)}", daemon=True).start()


def enqueue_lead_for_vaani_sync(lead, *, force: bool = False, dispatch: bool = True) -> VaaniLeadSync | None:
    """Create or reset a VaaniLeadSync row inside the current transaction and dispatch on_commit."""
    if not force and not should_sync_lead(lead):
        return None
    now = timezone.now()
    sync_row, created = VaaniLeadSync.objects.get_or_create(
        lead=lead,
        defaults={
            "sync_status": VaaniLeadSync.SyncStatus.PENDING,
            "next_retry_at": now,
        },
    )
    if not created and not sync_row.is_synced:
        sync_row.sync_status = VaaniLeadSync.SyncStatus.PENDING
        sync_row.next_retry_at = now
        sync_row.last_error = ""
        sync_row.save(update_fields=["sync_status", "next_retry_at", "last_error", "updated_at"])
    if dispatch:
        transaction.on_commit(lambda lid=lead.pk: _dispatch_single_async(lid))
    return sync_row


def enqueue_leads_batch_for_vaani_sync(lead_ids: list[int], *, dispatch: bool = True) -> int:
    """Bulk-create VaaniLeadSync PENDING rows for eligible newly imported leads."""
    if not lead_ids or not getattr(settings, "VAANI_SYNC_ENABLED", False) or not getattr(settings, "VAANI_WEBSITE_API_KEY", ""):
        return 0
    scope = (getattr(settings, "VAANI_SYNC_SCOPE", "PARTNER_ONLY") or "PARTNER_ONLY").upper()
    qs = Lead.objects.filter(pk__in=lead_ids, is_active=True)
    if scope != "ALL_LEADS":
        qs = qs.filter(partner_id__isnull=False)
    eligible_ids = list(qs.values_list("pk", flat=True))
    if not eligible_ids:
        return 0

    existing_ids = set(VaaniLeadSync.objects.filter(lead_id__in=eligible_ids).values_list("lead_id", flat=True))
    now = timezone.now()
    to_create = [
        VaaniLeadSync(
            lead_id=lid,
            sync_status=VaaniLeadSync.SyncStatus.PENDING,
            next_retry_at=now,
        )
        for lid in eligible_ids
        if lid not in existing_ids
    ]
    if to_create:
        VaaniLeadSync.objects.bulk_create(to_create, ignore_conflicts=True)
    if dispatch:
        transaction.on_commit(lambda ids=list(eligible_ids): _dispatch_batch_async(ids))
    return len(eligible_ids)


def _record_sync_failure(sync_row: VaaniLeadSync, error_message: str) -> None:
    now = timezone.now()
    sync_row.attempt_count += 1
    sync_row.last_error = (error_message or "Sync failed")[:1000]
    if sync_row.attempt_count >= len(SYNC_BACKOFF_SECONDS):
        sync_row.sync_status = VaaniLeadSync.SyncStatus.FAILED
        sync_row.next_retry_at = None
    else:
        delay = SYNC_BACKOFF_SECONDS[sync_row.attempt_count - 1]
        sync_row.sync_status = VaaniLeadSync.SyncStatus.PENDING
        sync_row.next_retry_at = now + timedelta(seconds=delay)
    sync_row.save(update_fields=[
        "attempt_count", "last_error", "sync_status", "next_retry_at", "updated_at",
    ])


def sync_single_lead(lead_id: int) -> bool:
    """Push one TeacherMitra lead to Vaani CRM and update its VaaniLeadSync record."""
    lead = (
        Lead.objects.select_related("partner", "selected_course")
        .filter(pk=lead_id)
        .first()
    )
    if not lead:
        return False
    sync_row, _ = VaaniLeadSync.objects.get_or_create(lead=lead)
    if sync_row.is_synced:
        return True

    try:
        data = push_single_lead_to_vaani(lead)
    except VaaniClientError as exc:
        _record_sync_failure(sync_row, str(exc))
        logger.warning("Vaani sync failed lead_id=%s err=%s", lead_id, exc)
        return False

    now = timezone.now()
    vaani_lead_id = data.get("lead_id")
    is_dup = bool(data.get("is_duplicate"))
    sync_row.vaani_lead_id = int(vaani_lead_id) if vaani_lead_id is not None else sync_row.vaani_lead_id
    sync_row.sync_status = (
        VaaniLeadSync.SyncStatus.DUPLICATE_LINKED if is_dup else VaaniLeadSync.SyncStatus.SYNCED
    )
    sync_row.attempt_count += 1
    sync_row.last_synced_at = now
    sync_row.next_retry_at = None
    sync_row.last_error = ""
    sync_row.save(update_fields=[
        "vaani_lead_id", "sync_status", "attempt_count",
        "last_synced_at", "next_retry_at", "last_error", "updated_at",
    ])
    return True


def sync_leads_batch(lead_ids: list[int]) -> dict:
    """Push multiple TeacherMitra leads to Vaani in chunks of 100 via /api/v1/public/leads/batch/."""
    leads = list(
        Lead.objects.select_related("partner", "selected_course")
        .filter(pk__in=lead_ids)
        .order_by("pk")
    )
    if not leads:
        return {"processed": 0, "synced": 0, "failed": 0}
    if len(leads) == 1:
        ok = sync_single_lead(leads[0].pk)
        return {"processed": 1, "synced": 1 if ok else 0, "failed": 0 if ok else 1}

    synced = 0
    failed = 0
    for start in range(0, len(leads), BATCH_CHUNK_SIZE):
        chunk = leads[start:start + BATCH_CHUNK_SIZE]
        sync_map = {
            row.lead_id: row
            for row in VaaniLeadSync.objects.filter(lead_id__in=[l.pk for l in chunk])
        }
        for l in chunk:
            if l.pk not in sync_map:
                sync_map[l.pk] = VaaniLeadSync.objects.create(lead=l)
        pending_chunk = [l for l in chunk if not sync_map[l.pk].is_synced]
        if not pending_chunk:
            continue

        try:
            resp = push_batch_leads_to_vaani(pending_chunk)
        except VaaniClientError as exc:
            for l in pending_chunk:
                _record_sync_failure(sync_map[l.pk], str(exc))
                failed += 1
            continue

        now = timezone.now()
        results_by_ext = {
            str(item.get("external_lead_id", "")): item
            for item in (resp.get("results") or [])
            if isinstance(item, dict)
        }
        for l in pending_chunk:
            row = sync_map[l.pk]
            item = results_by_ext.get(str(l.pk))
            if item and item.get("status") in ("created", "duplicate"):
                v_id = item.get("lead_id")
                row.vaani_lead_id = int(v_id) if v_id is not None else row.vaani_lead_id
                row.sync_status = (
                    VaaniLeadSync.SyncStatus.DUPLICATE_LINKED
                    if item.get("is_duplicate")
                    else VaaniLeadSync.SyncStatus.SYNCED
                )
                row.attempt_count += 1
                row.last_synced_at = now
                row.next_retry_at = None
                row.last_error = ""
                row.save(update_fields=[
                    "vaani_lead_id", "sync_status", "attempt_count",
                    "last_synced_at", "next_retry_at", "last_error", "updated_at",
                ])
                synced += 1
            else:
                err = str((item or {}).get("errors") or "Missing item result from Vaani batch response")
                _record_sync_failure(row, err)
                failed += 1

    return {"processed": len(leads), "synced": synced, "failed": failed}


def sync_pending_leads(*, limit: int = 200, include_failed: bool = False) -> dict:
    """Retry due PENDING (and optionally FAILED) VaaniLeadSync rows."""
    now = timezone.now()
    qs = VaaniLeadSync.objects.filter(
        sync_status=VaaniLeadSync.SyncStatus.PENDING,
    ).filter(next_retry_at__isnull=True) | VaaniLeadSync.objects.filter(
        sync_status=VaaniLeadSync.SyncStatus.PENDING,
        next_retry_at__lte=now,
    )
    if include_failed:
        qs = qs | VaaniLeadSync.objects.filter(sync_status=VaaniLeadSync.SyncStatus.FAILED)

    lead_ids = list(qs.order_by("created_at", "pk").values_list("lead_id", flat=True)[:limit])
    if include_failed and lead_ids:
        VaaniLeadSync.objects.filter(
            lead_id__in=lead_ids,
            sync_status=VaaniLeadSync.SyncStatus.FAILED,
        ).update(
            sync_status=VaaniLeadSync.SyncStatus.PENDING,
            attempt_count=0,
            next_retry_at=now,
        )
    return sync_leads_batch(lead_ids)


def _parse_iso_dt(value, fallback=None):
    if not value:
        return fallback
    dt = parse_datetime(str(value))
    if dt is None:
        return fallback
    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt


def _resolve_lead_for_webhook(payload: dict) -> Lead | None:
    ext_id = str(payload.get("external_lead_id") or "").strip()
    if ext_id.isdigit():
        lead = Lead.objects.select_for_update().filter(pk=int(ext_id)).first()
        if lead:
            return lead
    vaani_lead_id = payload.get("vaani_lead_id")
    if vaani_lead_id is not None:
        sync_row = VaaniLeadSync.objects.select_related("lead").filter(vaani_lead_id=vaani_lead_id).first()
        if sync_row:
            return Lead.objects.select_for_update().filter(pk=sync_row.lead_id).first()
    return None


def _apply_safe_status_update(lead: Lead, target_status: str | None, *, event_type: str, history_note: str, contacted_at=None):
    next_status = resolve_next_lead_status(lead.status, target_status, event_type=event_type)
    update_fields = []
    if contacted_at and (lead.last_contacted_at is None or contacted_at > lead.last_contacted_at):
        lead.last_contacted_at = contacted_at
        update_fields.append("last_contacted_at")

    if next_status:
        system_user = get_vaani_system_user()
        prev_status = lead.status
        lead.status = next_status
        lead.updated_by = system_user
        update_fields.extend(["status", "updated_by", "updated_at"])
        lead.save(update_fields=list(dict.fromkeys(update_fields)))
        LeadStatusHistory.objects.create(
            lead=lead,
            previous_status=prev_status,
            new_status=next_status,
            changed_by=system_user,
            note=history_note[:500],
        )
    elif update_fields:
        update_fields.append("updated_at")
        lead.save(update_fields=list(dict.fromkeys(update_fields)))


@transaction.atomic
def process_vaani_webhook_event(event_id_raw: str, event_type: str, payload: dict) -> dict:
    """Idempotently process a verified inbound Vaani webhook event."""
    try:
        event_uuid = uuid.UUID(str(event_id_raw))
    except (ValueError, TypeError):
        event_uuid = uuid.uuid4()

    existing = VaaniWebhookEvent.objects.filter(event_id=event_uuid).first()
    if existing:
        return {"status": "duplicate", "event_id": str(event_uuid), "processed_status": existing.processed_status}

    vaani_lead_id = payload.get("vaani_lead_id")
    if event_type == "webhook.ping":
        VaaniWebhookEvent.objects.create(
            event_id=event_uuid,
            event_type=event_type,
            vaani_lead_id=vaani_lead_id,
            payload=payload,
            processed_status=VaaniWebhookEvent.ProcessedStatus.PROCESSED,
        )
        return {"status": "pong", "event_id": str(event_uuid)}

    lead = _resolve_lead_for_webhook(payload)
    if not lead:
        VaaniWebhookEvent.objects.create(
            event_id=event_uuid,
            event_type=event_type,
            vaani_lead_id=vaani_lead_id,
            payload=payload,
            processed_status=VaaniWebhookEvent.ProcessedStatus.IGNORED,
            error_message="Matching TeacherMitra lead not found.",
        )
        return {"status": "ignored", "reason": "lead_not_found", "event_id": str(event_uuid)}

    now = timezone.now()
    sync_row, _ = VaaniLeadSync.objects.get_or_create(
        lead=lead,
        defaults={"sync_status": VaaniLeadSync.SyncStatus.SYNCED, "last_synced_at": now},
    )
    if vaani_lead_id is not None:
        sync_row.vaani_lead_id = int(vaani_lead_id)
    if not sync_row.is_synced:
        sync_row.sync_status = VaaniLeadSync.SyncStatus.SYNCED
        sync_row.last_synced_at = now
    if payload.get("lead_status"):
        sync_row.vaani_status = str(payload["lead_status"])[:64]
    if payload.get("lead_status_label"):
        sync_row.vaani_status_label = str(payload["lead_status_label"])[:100]
    if payload.get("assigned_caller_name"):
        sync_row.vaani_assigned_caller = str(payload["assigned_caller_name"])[:150]
    if payload.get("assigned_at"):
        sync_row.vaani_assigned_at = _parse_iso_dt(payload.get("assigned_at"), sync_row.vaani_assigned_at)
    sync_row.save()

    data = payload.get("data") if isinstance(payload.get("data"), dict) else {}

    if event_type == "call.logged":
        raw_call_id = data.get("call_id")
        call_id_int = int(raw_call_id) if raw_call_id is not None and str(raw_call_id).isdigit() else None
        outcome_code = str(data.get("outcome") or "").strip().upper()
        outcome_cat, tm_status, outcome_label = classify_vaani_outcome(
            outcome_code,
            fallback_label=str(data.get("outcome_label") or ""),
        )
        started_at = _parse_iso_dt(data.get("started_at"), fallback=now)
        ended_at = _parse_iso_dt(data.get("ended_at"), fallback=None)
        callback_at = _parse_iso_dt(data.get("callback_at"), fallback=None)
        notes = str(data.get("notes") or "").strip()[:5000]
        caller_name = str(data.get("caller_name") or payload.get("assigned_caller_name") or "").strip()[:150]
        interested_course = str(data.get("interested_course") or "").strip()[:150]
        expected_year = str(data.get("expected_admission_year") or "").strip()[:40]
        duration_sec = max(0, int(data.get("duration_seconds") or 0))
        direction = str(data.get("direction") or "OUTBOUND").strip().upper()[:16]

        defaults = {
            "lead": lead,
            "source_system": LeadCallFeedback.SourceSystem.VAANI,
            "external_event_id": event_uuid,
            "direction": direction,
            "outcome": outcome_code or "CALLED",
            "outcome_label": outcome_label[:100],
            "outcome_category": outcome_cat,
            "duration_seconds": duration_sec,
            "started_at": started_at,
            "ended_at": ended_at,
            "callback_at": callback_at,
            "interested_course": interested_course,
            "expected_admission_year": expected_year,
            "raw_notes": notes,
            "partner_feedback": notes,
            "caller_name": caller_name,
        }
        if call_id_int is not None:
            feedback, created = LeadCallFeedback.objects.get_or_create(
                external_call_id=call_id_int,
                defaults=defaults,
            )
            if not created:
                # Preserve any admin-edited partner_feedback or visibility flag
                feedback.outcome = defaults["outcome"]
                feedback.outcome_label = defaults["outcome_label"]
                feedback.outcome_category = defaults["outcome_category"]
                feedback.duration_seconds = defaults["duration_seconds"]
                feedback.callback_at = defaults["callback_at"]
                feedback.interested_course = defaults["interested_course"]
                feedback.raw_notes = defaults["raw_notes"]
                if not feedback.edited_by_id:
                    feedback.partner_feedback = defaults["partner_feedback"]
                feedback.save()
        else:
            LeadCallFeedback.objects.create(**defaults)

        _apply_safe_status_update(
            lead,
            tm_status,
            event_type=event_type,
            history_note=f"Vaani call outcome: {outcome_label}",
            contacted_at=started_at,
        )

    elif event_type == "lead.assigned":
        assigned_name = str(data.get("assigned_caller_name") or payload.get("assigned_caller_name") or "").strip()
        if assigned_name:
            sync_row.vaani_assigned_caller = assigned_name[:150]
            sync_row.vaani_assigned_at = _parse_iso_dt(data.get("assigned_at"), fallback=now)
            sync_row.save(update_fields=["vaani_assigned_caller", "vaani_assigned_at", "updated_at"])
        if lead.status == Lead.Status.NEW:
            _apply_safe_status_update(
                lead,
                Lead.Status.ASSIGNED,
                event_type=event_type,
                history_note="Assigned to calling team via Vaani.",
            )

    elif event_type == "lead.status_changed":
        new_vaani_status = str(data.get("new_status") or payload.get("lead_status") or "").strip().upper()
        _, tm_status, label = classify_vaani_outcome(
            new_vaani_status,
            fallback_label=str(data.get("new_status_label") or ""),
        )
        _apply_safe_status_update(
            lead,
            tm_status,
            event_type=event_type,
            history_note=f"Vaani status updated: {label}",
        )

    elif event_type == "admission.recorded":
        _, tm_status, _ = classify_vaani_outcome("ADMISSION_DONE", fallback_label="Admission Confirmed")
        college = str(data.get("college") or "").strip()
        course = str(data.get("course") or "").strip()
        notes = str(data.get("notes") or "").strip()
        detail_parts = [p for p in (course, college, notes) if p]
        feedback_text = " · ".join(detail_parts) or "Admission confirmed via calling & counselling team."

        LeadCallFeedback.objects.create(
            lead=lead,
            source_system=LeadCallFeedback.SourceSystem.VAANI,
            external_event_id=event_uuid,
            direction="OUTBOUND",
            outcome="ADMISSION_DONE",
            outcome_label="Admission Confirmed",
            outcome_category=LeadCallFeedback.OutcomeCategory.ADMISSION,
            duration_seconds=0,
            started_at=now,
            interested_course=course[:150],
            raw_notes=feedback_text[:5000],
            partner_feedback=feedback_text[:5000],
            caller_name=str(data.get("caller_name") or payload.get("assigned_caller_name") or "")[:150],
        )
        _apply_safe_status_update(
            lead,
            tm_status,
            event_type=event_type,
            history_note=f"Admission recorded in Vaani ({college or course or 'confirmed'}).",
        )

    VaaniWebhookEvent.objects.create(
        event_id=event_uuid,
        event_type=event_type,
        vaani_lead_id=vaani_lead_id,
        lead=lead,
        payload=payload,
        processed_status=VaaniWebhookEvent.ProcessedStatus.PROCESSED,
    )
    return {"status": "processed", "lead_id": lead.pk, "event_id": str(event_uuid)}
