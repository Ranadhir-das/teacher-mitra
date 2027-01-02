"""Deterministic Vaani outcome -> TeacherMitra Lead status mapping with monotonicity guards."""
from django.conf import settings
from apps.leads.models import Lead
from .models import LeadCallFeedback

C = LeadCallFeedback.OutcomeCategory
S = Lead.Status

# Vaani outcome code -> (OutcomeCategory, TeacherMitra Lead.Status, Clean Human Label)
VAANI_OUTCOME_MAP = {
    "INTERESTED": (C.INTERESTED, S.INTERESTED, "Interested"),
    "CALL_BACK": (C.CALLBACK, S.CONTACTED, "Call Back Requested"),
    "FOLLOW_UP_REQUIRED": (C.CALLBACK, S.CONTACTED, "Follow-up Required"),
    "FORWARDED_CALLS": (C.CONNECTED, S.CONTACTED, "Forwarded to Counsellor"),
    "ALL_WAITING": (C.CONNECTED, S.CONTACTED, "Call Waiting"),
    "B2B": (C.CONNECTED, S.CONTACTED, "B2B / Institutional Enquiry"),
    "CALLED": (C.CONNECTED, S.CONTACTED, "Contacted"),
    "NO_ANSWER": (C.NOT_CONNECTED, S.NO_RESPONSE, "No Answer"),
    "BUSY": (C.NOT_CONNECTED, S.NO_RESPONSE, "Line Busy"),
    "NOT_REACHABLE": (C.NOT_CONNECTED, S.NO_RESPONSE, "Not Reachable"),
    "RINGING": (C.NOT_CONNECTED, S.NO_RESPONSE, "Ringing (No Pickup)"),
    "DISCONNECTED": (C.NOT_CONNECTED, S.NO_RESPONSE, "Call Disconnected"),
    "NOT_INTERESTED": (C.NOT_INTERESTED, S.NOT_INTERESTED, "Not Interested"),
    "NO_CANDIDATE": (C.NOT_INTERESTED, S.NOT_INTERESTED, "No Candidate"),
    "ADMISSION_DONE_BY_OTHER_CONSULTANCY": (C.NOT_INTERESTED, S.LOST, "Admitted Elsewhere"),
    "WRONG_NUMBER": (C.INVALID, S.WRONG_NUMBER, "Wrong Number"),
    "ADMISSION_DONE": (C.ADMISSION, S.ADMISSION_CONFIRMED, "Admission Done"),
    "CONVERTED": (C.ADMISSION, S.ADMISSION_CONFIRMED, "Converted / Admitted"),
}

# Advanced TeacherMitra CRM stages that must NEVER be regressed by routine calling outcomes.
PROTECTED_ADVANCED_STATUSES = frozenset({
    S.COUNSELLING,
    S.COURSE_SELECTED,
    S.APPLICATION_STARTED,
    S.APPLICATION_SUBMITTED,
    S.PAYMENT_PENDING,
    S.ADMISSION_CONFIRMED,
})

# Routine contact-attempt statuses that must not overwrite INTERESTED or advanced stages.
ROUTINE_CALL_STATUSES = frozenset({
    S.NEW,
    S.ASSIGNED,
    S.CONTACTED,
    S.NO_RESPONSE,
})

# Partner report breakdown categories (stable order + colors matching TeacherMitra palette).
PARTNER_OUTCOME_CATEGORIES = (
    (C.INTERESTED, "Interested", "#10b981"),
    (C.CALLBACK, "Call Back / Follow-up", "#f59e0b"),
    (C.CONNECTED, "Connected", "#0ea5e9"),
    (C.NOT_CONNECTED, "No Answer / Busy / Unreachable", "#64748b"),
    (C.NOT_INTERESTED, "Not Interested / Closed", "#f43f5e"),
    (C.INVALID, "Wrong Number", "#e11d48"),
    (C.ADMISSION, "Admission Confirmed", "#059669"),
)


def classify_vaani_outcome(outcome_code: str, fallback_label: str = "") -> tuple[str, str | None, str]:
    """Return (outcome_category, tm_lead_status, display_label) for a Vaani outcome/status code."""
    code = (outcome_code or "").strip().upper()
    if code in VAANI_OUTCOME_MAP:
        category, tm_status, default_label = VAANI_OUTCOME_MAP[code]
        if code in ("ADMISSION_DONE", "CONVERTED"):
            mode = getattr(settings, "VAANI_ADMISSION_SYNC_MODE", S.ADMISSION_CONFIRMED)
            tm_status = S.APPLICATION_SUBMITTED if mode == S.APPLICATION_SUBMITTED else S.ADMISSION_CONFIRMED
        return category, tm_status, fallback_label.strip() or default_label
    label = (fallback_label or code.replace("_", " ").title() or "Call Logged").strip()
    return C.CONNECTED, S.CONTACTED, label


def resolve_next_lead_status(current_status: str, target_status: str | None, *, event_type: str = "call.logged") -> str | None:
    """
    Monotonicity guard: returns the next TeacherMitra Lead.Status to apply, or None if
    Lead.status should be preserved unchanged while still recording the call feedback.
    """
    if not target_status or target_status == current_status:
        return None

    # Admission confirmation always advances unless already confirmed.
    if event_type == "admission.recorded" or target_status == S.ADMISSION_CONFIRMED:
        return target_status if current_status != S.ADMISSION_CONFIRMED else None

    # Never regress an already confirmed admission via call/status webhooks.
    if current_status == S.ADMISSION_CONFIRMED:
        return None

    # Never regress advanced CRM stages (Counselling / Application / Payment) from routine call outcomes.
    if current_status in PROTECTED_ADVANCED_STATUSES:
        return None

    # Do not downgrade INTERESTED to NO_RESPONSE or generic CONTACTED when a follow-up call wasn't picked up.
    if current_status == S.INTERESTED and target_status in ROUTINE_CALL_STATUSES:
        return None

    # Do not downgrade CONTACTED to NO_RESPONSE on a later missed callback ring.
    if current_status == S.CONTACTED and target_status == S.NO_RESPONSE:
        return None

    return target_status
