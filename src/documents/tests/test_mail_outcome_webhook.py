"""
RKC: Tests for the mail outcome webhook (v1.7.10).
"""
import re
from unittest import mock

import httpx
from django.test import TestCase
from django.test import override_settings

from documents.mail import create_mail_send_note
from documents.mail_outcome import EVENT_MAIL_FAILED
from documents.mail_outcome import EVENT_MAIL_SENT
from documents.mail_outcome import fire_mail_outcome_webhook
from documents.models import CustomField
from documents.models import CustomFieldInstance
from documents.models import Note
from documents.tests.factories import DocumentFactory

URL = "https://hooks.example.com/paperless-outcome"
TIMESTAMP_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")


def _response(status_code: int = 200):
    return mock.Mock(status_code=status_code)


class TestMailOutcomePayload(TestCase):
    def setUp(self) -> None:
        self.document = DocumentFactory()

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="")
    def test_url_unset_posts_nothing_and_returns_none(self) -> None:
        """With no URL configured no request is made and no status is produced."""
        with mock.patch("httpx.post") as post:
            status = fire_mail_outcome_webhook(
                EVENT_MAIL_SENT,
                document=self.document,
                recipients=["a@example.com"],
                subject="Invoice",
            )

        self.assertIsNone(status)
        post.assert_not_called()

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="")
    def test_send_note_has_no_outcome_line_when_disabled(self) -> None:
        """Without a webhook status the send note stays the single-line note."""
        create_mail_send_note(self.document, "a@example.com", True)

        note = Note.objects.get(document=self.document)
        self.assertNotIn("Outcome webhook", note.note)

    @override_settings(
        MAIL_OUTCOME_WEBHOOK_URL=URL,
        MAIL_OUTCOME_WEBHOOK_TOKEN="",
        MAIL_UID_FIELD_ID="",
    )
    def test_mail_sent_payload(self) -> None:
        """A successful send posts mail_sent with the note timestamp and no error."""
        with mock.patch("httpx.post", return_value=_response(200)) as post:
            status = fire_mail_outcome_webhook(
                EVENT_MAIL_SENT,
                document=self.document,
                recipients=["a@example.com", "b@example.com"],
                subject="Invoice 2025-001",
                sent_at="2025-01-15T14:30:00",
            )

        self.assertEqual(status, "OK (HTTP 200)")
        post.assert_called_once()
        self.assertEqual(post.call_args.kwargs["timeout"], 10.0)
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["event"], "mail_sent")
        self.assertEqual(payload["document_id"], self.document.pk)
        self.assertEqual(payload["recipients"], ["a@example.com", "b@example.com"])
        self.assertEqual(payload["subject"], "Invoice 2025-001")
        self.assertEqual(payload["sent_at"], "2025-01-15T14:30:00")
        self.assertNotIn("mail_uid", payload)
        self.assertNotIn("error", payload)
        self.assertNotIn("attempts", payload)

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL)
    def test_mail_sent_gets_a_timestamp_when_none_is_given(self) -> None:
        """The payload always carries a well-formed send timestamp."""
        with mock.patch("httpx.post", return_value=_response(200)) as post:
            fire_mail_outcome_webhook(
                EVENT_MAIL_SENT,
                document=self.document,
                recipients=["a@example.com"],
                subject="Invoice",
            )

        payload = post.call_args.kwargs["json"]
        self.assertRegex(payload["sent_at"], TIMESTAMP_RE)

    def test_send_note_carries_outcome_line_and_shared_timestamp(self) -> None:
        """The note and the payload report the same moment."""
        create_mail_send_note(
            self.document,
            "a@example.com",
            True,
            outcome_webhook_note="OK (HTTP 200)",
            timestamp="2025-01-15T14:30:00",
        )

        note = Note.objects.get(document=self.document)
        self.assertTrue(note.note.startswith("[2025-01-15T14:30:00] Mail to a@example.com"))
        self.assertIn("Outcome webhook → OK (HTTP 200)", note.note)

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL)
    def test_mail_failed_payload_carries_reason(self) -> None:
        """A failed send posts mail_failed with the failure reason."""
        with mock.patch("httpx.post", return_value=_response(202)) as post:
            status = fire_mail_outcome_webhook(
                EVENT_MAIL_FAILED,
                document=self.document,
                recipients=["a@example.com"],
                subject="Invoice",
                error="SMTP 550 mailbox unavailable",
            )

        self.assertEqual(status, "OK (HTTP 202)")
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["event"], "mail_failed")
        self.assertEqual(payload["error"], "SMTP 550 mailbox unavailable")
        self.assertNotIn("sent_at", payload)
        self.assertNotIn("attempts", payload)


class TestMailUidField(TestCase):
    def setUp(self) -> None:
        self.document = DocumentFactory()
        self.field = CustomField.objects.create(
            name="Mail ID",
            data_type=CustomField.FieldDataType.STRING,
        )
        CustomFieldInstance.objects.create(
            document=self.document,
            field=self.field,
            value_text="mail-1234",
        )

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL, MAIL_UID_FIELD_ID="Mail ID")
    def test_mail_uid_is_read_by_field_name(self) -> None:
        """PAPERLESS_MAIL_UID_FIELD_ID accepts the custom field name."""
        with mock.patch("httpx.post", return_value=_response(200)) as post:
            fire_mail_outcome_webhook(
                EVENT_MAIL_SENT,
                document=self.document,
                recipients=["a@example.com"],
                subject="Invoice",
            )

        self.assertEqual(post.call_args.kwargs["json"]["mail_uid"], "mail-1234")

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL)
    def test_mail_uid_is_read_by_field_pk(self) -> None:
        """PAPERLESS_MAIL_UID_FIELD_ID accepts the custom field primary key."""
        with self.settings(MAIL_UID_FIELD_ID=str(self.field.pk)):
            with mock.patch("httpx.post", return_value=_response(200)) as post:
                fire_mail_outcome_webhook(
                    EVENT_MAIL_SENT,
                    document=self.document,
                    recipients=["a@example.com"],
                    subject="Invoice",
                )

        self.assertEqual(post.call_args.kwargs["json"]["mail_uid"], "mail-1234")


class TestDeliveryFailures(TestCase):
    def setUp(self) -> None:
        self.document = DocumentFactory()

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL)
    def test_non_2xx_is_retried_logged_and_reported(self) -> None:
        """A non-2xx answer is retried once, logged, and never raised."""
        with mock.patch("httpx.post", return_value=_response(503)) as post:
            with self.assertLogs("paperless.mail.outcome", level="WARNING"):
                status = fire_mail_outcome_webhook(
                    EVENT_MAIL_SENT,
                    document=self.document,
                    recipients=["a@example.com"],
                    subject="Invoice",
                )

        self.assertEqual(post.call_count, 2)
        self.assertEqual(status, "FAILED: HTTP 503")

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL)
    def test_timeout_is_logged_and_never_raised(self) -> None:
        """A timeout is retried once, logged, and never raised."""
        with mock.patch(
            "httpx.post",
            side_effect=httpx.ConnectTimeout("timed out"),
        ) as post:
            with self.assertLogs("paperless.mail.outcome", level="WARNING"):
                status = fire_mail_outcome_webhook(
                    EVENT_MAIL_FAILED,
                    document=self.document,
                    recipients=["a@example.com"],
                    subject="Invoice",
                    error="SMTP timeout",
                )

        self.assertEqual(post.call_count, 2)
        self.assertTrue(status.startswith("FAILED: "))

    @override_settings(
        MAIL_OUTCOME_WEBHOOK_URL=URL,
        MAIL_OUTCOME_WEBHOOK_TOKEN="secret",
        MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER="X-Api-Key",
    )
    def test_token_goes_in_the_configured_header(self) -> None:
        """The token is sent under the configured header name."""
        with mock.patch("httpx.post", return_value=_response(200)) as post:
            fire_mail_outcome_webhook(
                EVENT_MAIL_SENT,
                document=self.document,
                recipients=["a@example.com"],
                subject="Invoice",
            )

        headers = post.call_args.kwargs["headers"]
        self.assertEqual(headers["X-Api-Key"], "secret")
        self.assertEqual(headers["Content-Type"], "application/json")