"""
RKC: Mail outcome webhook (v1.7.10)

Posts one small, status-shaped JSON event per workflow email outcome —
``mail_sent``, ``mail_failed`` or ``mail_abandoned`` — to
``PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL`` so an external consumer can follow the
fate of a mail it triggered instead of polling the document for the
success/failure tag.

Unlike the content mirror in :func:`documents.mail.fire_mail_send_webhook` this
payload carries no body and no attachments: ``document_id`` is the correlation
key and ``mail_uid`` carries the caller's own mail id read from a custom field.
"""
from __future__ import annotations

import logging

from django.conf import settings
from django.utils import timezone

logger = logging.getLogger("paperless.mail.outcome")

EVENT_MAIL_SENT = "mail_sent"
EVENT_MAIL_FAILED = "mail_failed"
EVENT_MAIL_ABANDONED = "mail_abandoned"

WEBHOOK_TIMEOUT_SECONDS = 10.0
WEBHOOK_ATTEMPTS = 2  # one delivery attempt plus one immediate retry


def local_timestamp() -> str:
    """Local ``YYYY-MM-DDTHH:MM:SS`` stamp — the format the send note uses."""
    return timezone.localtime(timezone.now()).strftime("%Y-%m-%dT%H:%M:%S")


def recipient_list(
    to: list[str] | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
) -> list[str]:
    """
    TO, CC and BCC addresses as one de-duplicated list, in that order.
    """
    recipients: list[str] = []
    for address in [*(to or []), *(cc or []), *(bcc or [])]:
        if address and address not in recipients:
            recipients.append(address)
    return recipients


def _resolve_uid_field():
    """
    The custom field named by ``PAPERLESS_MAIL_UID_FIELD_ID``, or None.

    The value may be the field's primary key or its name, so an operator can
    point the webhook at an existing field without looking up ids.
    """
    raw = str(getattr(settings, "MAIL_UID_FIELD_ID", "") or "").strip()
    if not raw:
        return None

    from documents.models import CustomField

    field = CustomField.objects.filter(pk=int(raw)).first() if raw.isdigit() else None
    return field or CustomField.objects.filter(name=raw).first()


def get_mail_uid(document) -> str | None:
    """
    Value of the configured mail-id custom field on ``document``, if present.
    """
    if document is None or getattr(document, "pk", None) is None:
        return None

    try:
        field = _resolve_uid_field()
        if field is None:
            return None
        from documents.models import CustomFieldInstance

        instance = CustomFieldInstance.objects.filter(
            document=document,
            field=field,
        ).first()
    except Exception as exc:
        logger.warning(f"Mail outcome webhook: mail uid lookup failed: {exc}")
        return None

    if instance is None or instance.value in (None, ""):
        return None
    return str(instance.value)


def build_mail_outcome_payload(
    event: str,
    *,
    document=None,
    recipients: list[str] | None = None,
    subject: str = "",
    sent_at: str | None = None,
    error: str | None = None,
    attempts: int | None = None,
) -> dict:
    """
    Build the event payload.  Optional keys are omitted when they have no value.
    """
    if sent_at is None and event == EVENT_MAIL_SENT:
        sent_at = local_timestamp()

    payload: dict = {
        "event": event,
        "document_id": getattr(document, "pk", None),
        "recipients": list(recipients or []),
        "subject": subject or "",
    }
    mail_uid = get_mail_uid(document)
    if mail_uid:
        payload["mail_uid"] = mail_uid
    if sent_at:
        payload["sent_at"] = sent_at
    if error:
        payload["error"] = error
    if attempts is not None:
        payload["attempts"] = attempts
    return payload


def _post_event(url: str, payload: dict, headers: dict[str, str]) -> tuple[bool, str]:
    """
    Deliver a single POST; returns ``(delivered, short status text)``.
    """
    import httpx

    try:
        response = httpx.post(
            url,
            json=payload,
            headers=headers,
            timeout=WEBHOOK_TIMEOUT_SECONDS,
        )
    except Exception as exc:
        return False, str(exc) or exc.__class__.__name__
    return 200 <= response.status_code < 300, f"HTTP {response.status_code}"


def fire_mail_outcome_webhook(
    event: str,
    *,
    document=None,
    recipients: list[str] | None = None,
    subject: str = "",
    sent_at: str | None = None,
    error: str | None = None,
    attempts: int | None = None,
) -> str | None:
    """
    POST one outcome event to the configured endpoint.

    Returns a short status string (``"OK (HTTP 200)"`` / ``"FAILED: ..."``) so
    callers can add it to the send note, or None when no URL is configured.
    Fire-and-forget: a 10 s timeout per attempt, one immediate retry, and never
    an exception — a failed delivery only ever logs a warning.
    """
    url = getattr(settings, "MAIL_OUTCOME_WEBHOOK_URL", "")
    if not url:
        return None

    try:
        payload = build_mail_outcome_payload(
            event,
            document=document,
            recipients=recipients,
            subject=subject,
            sent_at=sent_at,
            error=error,
            attempts=attempts,
        )
    except Exception as exc:
        logger.warning(f"Mail outcome webhook: could not build {event} payload: {exc}")
        return None

    headers: dict[str, str] = {"Content-Type": "application/json"}
    token = getattr(settings, "MAIL_OUTCOME_WEBHOOK_TOKEN", "")
    if token:
        token_header = getattr(
            settings,
            "MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER",
            "Authorization",
        )
        headers[token_header] = token

    document_id = payload["document_id"]
    status = "no attempt made"
    for attempt in range(1, WEBHOOK_ATTEMPTS + 1):
        delivered, status = _post_event(url, payload, headers)
        if delivered:
            logger.debug(
                f"Mail outcome webhook: {event} for document {document_id} → {status}",
            )
            return f"OK ({status})"
        logger.warning(
            f"Mail outcome webhook: {event} for document {document_id} failed "
            f"({status}), attempt {attempt}/{WEBHOOK_ATTEMPTS}",
        )

    return f"FAILED: {status}"
# /end RKC edit
