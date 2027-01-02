"""Stdlib HTTPS client for pushing TeacherMitra leads to Vaani CRM Website Integration API."""
import json
import urllib.error
import urllib.request

from django.conf import settings


class VaaniClientError(Exception):
    def __init__(self, message: str, *, status_code: int | None = None, body: str = ""):
        super().__init__(message)
        self.status_code = status_code
        self.body = body


def build_vaani_lead_payload(lead) -> dict:
    """Build a Vaani PublicLeadSerializer-compatible JSON object from a TeacherMitra Lead."""
    location_parts = [p.strip() for p in (lead.city, lead.state) if (p or "").strip()]
    location = ", ".join(location_parts)[:150]
    if not location and lead.location_preference:
        location = lead.location_preference.strip()[:150]

    course_name = (lead.desired_course or "").strip()
    if not course_name and lead.selected_course_id:
        course_name = lead.selected_course.name.strip()

    notes_parts = []
    if (lead.partner_submitted_notes or "").strip():
        notes_parts.append(lead.partner_submitted_notes.strip())
    if (lead.highest_qualification or "").strip():
        notes_parts.append(f"Qualification: {lead.highest_qualification.strip()}")
    if (lead.career_goal or "").strip():
        notes_parts.append(f"Goal: {lead.career_goal.strip()}")
    notes = " | ".join(notes_parts)[:2000]

    partner_code = lead.partner.partner_code if lead.partner_id else ""
    partner_name = lead.partner.business_name if lead.partner_id else ""
    source_code = (getattr(settings, "VAANI_WEBSITE_SOURCE_CODE", "") or "teachermitra_partner").strip()
    service_code = (getattr(settings, "VAANI_DEFAULT_SERVICE_CODE", "") or "").strip()

    payload = {
        "name": (lead.full_name or "Student")[:200],
        "phone": (lead.phone or "").strip(),
        "email": (lead.email or "").strip(),
        "source": source_code,
        "campaign": (partner_code or "teachermitra")[:200],
        "location": location,
        "college": (lead.preferred_university or "")[:200],
        "preferred_course": course_name[:150],
        "notes": notes,
        "external_lead_id": str(lead.pk),
        "external_partner_code": partner_code[:64],
        "external_partner_name": partner_name[:200],
    }
    if service_code:
        payload["service"] = service_code
    return payload


def _post_json(path: str, data: dict) -> tuple[int, dict]:
    base_url = (getattr(settings, "VAANI_API_BASE_URL", "") or "").rstrip("/")
    api_key = (getattr(settings, "VAANI_WEBSITE_API_KEY", "") or "").strip()
    if not base_url or not api_key:
        raise VaaniClientError("Vaani API base URL or Website API key is not configured.")

    url = f"{base_url}{path}"
    body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(
        url=url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "TeacherMitra-VaaniSync/1.0",
            "X-Api-Key": api_key,
        },
    )
    timeout = int(getattr(settings, "VAANI_HTTP_TIMEOUT_SECONDS", 12) or 12)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status_code = resp.getcode()
            raw = resp.read().decode("utf-8", errors="replace")
            parsed = json.loads(raw) if raw.strip() else {}
            return status_code, parsed
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:500]
        except Exception:
            pass
        raise VaaniClientError(f"Vaani HTTP {exc.code}: {err_body}", status_code=exc.code, body=err_body) from exc
    except urllib.error.URLError as exc:
        raise VaaniClientError(f"Vaani connection error: {exc.reason}") from exc
    except (TimeoutError, OSError, ValueError) as exc:
        raise VaaniClientError(f"Vaani request error: {exc}") from exc


def push_single_lead_to_vaani(lead) -> dict:
    """Push a single TeacherMitra lead to Vaani POST /api/v1/public/leads/."""
    payload = build_vaani_lead_payload(lead)
    _, data = _post_json("/api/v1/public/leads/", payload)
    return data


def push_batch_leads_to_vaani(leads) -> dict:
    """Push up to 100 TeacherMitra leads to Vaani POST /api/v1/public/leads/batch/."""
    items = [build_vaani_lead_payload(lead) for lead in leads]
    _, data = _post_json("/api/v1/public/leads/batch/", {"leads": items})
    return data
