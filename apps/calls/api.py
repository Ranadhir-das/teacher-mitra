"""HMAC-SHA256 authenticated webhook receiver for Vaani CRM call feedback & lead events."""
import hashlib
import hmac
import json
import time

from django.conf import settings
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .sync import process_vaani_webhook_event

MAX_WEBHOOK_BODY_BYTES = 128 * 1024
WEBHOOK_TIMESTAMP_TOLERANCE_SECONDS = 300


def verify_vaani_signature(secret: str, timestamp_raw: str, signature_raw: str, body_bytes: bytes) -> tuple[bool, str]:
    """Verify timestamp replay window and HMAC-SHA256 signature."""
    if not secret:
        return False, "Webhook secret not configured."
    if not timestamp_raw or not signature_raw:
        return False, "Missing signature or timestamp headers."
    try:
        ts = int(str(timestamp_raw).strip())
    except ValueError:
        return False, "Invalid webhook timestamp."
    now = int(time.time())
    if abs(now - ts) > WEBHOOK_TIMESTAMP_TOLERANCE_SECONDS:
        return False, "Webhook timestamp outside allowed replay window."

    signed_content = f"{ts}.".encode("utf-8") + body_bytes
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), signed_content, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, str(signature_raw).strip()):
        return False, "Invalid webhook signature."
    return True, ""


class VaaniWebhookView(APIView):
    """Receives signed events from Vaani CRM (call.logged, lead.assigned, lead.status_changed, admission.recorded)."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = ()
    http_method_names = ["post"]

    def post(self, request):
        secret = (getattr(settings, "VAANI_WEBHOOK_SECRET", "") or "").strip()
        if not secret:
            return Response(
                {"detail": "Vaani webhook receiver is not configured."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        body_bytes = request.body or b""
        if len(body_bytes) > MAX_WEBHOOK_BODY_BYTES:
            return Response(
                {"detail": "Payload exceeds limit."},
                status=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            )

        timestamp_raw = request.headers.get("X-Vaani-Timestamp", "")
        signature_raw = request.headers.get("X-Vaani-Signature", "")
        ok, err = verify_vaani_signature(secret, timestamp_raw, signature_raw, body_bytes)
        if not ok:
            return Response({"detail": err}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            payload = json.loads(body_bytes.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return Response({"detail": "Invalid JSON body."}, status=status.HTTP_400_BAD_REQUEST)
        if not isinstance(payload, dict):
            return Response({"detail": "Expected a JSON object."}, status=status.HTTP_400_BAD_REQUEST)

        event_type = (
            request.headers.get("X-Vaani-Event")
            or payload.get("event_type")
            or ""
        ).strip()
        event_id = (
            request.headers.get("X-Vaani-Event-Id")
            or payload.get("event_id")
            or ""
        ).strip()
        if not event_type:
            return Response({"detail": "Missing event_type."}, status=status.HTTP_400_BAD_REQUEST)

        result = process_vaani_webhook_event(event_id, event_type, payload)
        return Response(result, status=status.HTTP_200_OK)
