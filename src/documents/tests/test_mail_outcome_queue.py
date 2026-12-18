"""
RKC: Tests for the mail outcome webhook on the email send queue (v1.7.10).
"""
from unittest import mock

from django.test import TestCase
from django.test import override_settings
from django.utils import timezone

from documents.email_queue import _abandon
from documents.mail_outcome import EVENT_MAIL_ABANDONED
from documents.mail_outcome import EVENT_MAIL_SENT
from documents.models import Note
from documents.models import PendingEmail
from documents.tests.factories import DocumentFactory

URL = "https://hooks.example.com/paperless-outcome"


def _response(status_code: int = 200):
    return mock.Mock(status_code=status_code)


class TestAbandonedEvent(TestCase):
    def setUp(self) -> None:
        self.document = DocumentFactory()
        self.pending = PendingEmail.objects.create(
            document=self.document,
            subject_template="Invoice {{ title }}",
            rendered_to="a@example.com, b@example.com",
            attempts=7,
            max_attempts=7,
            next_retry_at=timezone.now(),
        )

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL=URL, MAIL_SEND_ADD_NOTE=True)
    def test_abandoned_posts_once_with_attempts(self) -> None:
        """An exhausted queued mail posts one mail_abandoned event with attempts."""
        with mock.patch("httpx.post", return_value=_response(200)) as post:
            _abandon(self.pending, "Graph API timeout", subject="Invoice 42")

        post.assert_called_once()
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["event"], EVENT_MAIL_ABANDONED)
        self.assertEqual(payload["attempts"], 7)
        self.assertEqual(payload["error"], "Graph API timeout")
        self.assertEqual(payload["subject"], "Invoice 42")
        self.assertEqual(payload["document_id"], self.document.pk)
        self.assertEqual(
            payload["recipients"],
            ["a@example.com", "b@example.com"],
        )

        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, PendingEmail.STATUS_ABANDONED)
        note = Note.objects.get(document=self.document)
        self.assertIn("FAILED: Graph API timeout", note.note)
        self.assertIn("Outcome webhook → OK (HTTP 200)", note.note)

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="")
    def test_abandoned_without_url_posts_nothing(self) -> None:
        """With the feature off the abandon path behaves as before."""
        with mock.patch("httpx.post") as post:
            _abandon(self.pending, "Document no longer exists")

        post.assert_not_called()
        self.assertFalse(Note.objects.filter(document=self.document).exists())


class TestQueuedSendSuccess(TestCase):
    def setUp(self) -> None:
        self.document = DocumentFactory()
        self.pending = PendingEmail.objects.create(
            document=self.document,
            subject_template="Invoice",
            body_template="Body",
            to_template="a@example.com",
            rendered_to="a@example.com",
            include_document=False,
            attempts=1,
            max_attempts=50,
            next_retry_at=timezone.now(),
        )

    @override_settings(
        MAIL_OUTCOME_WEBHOOK_URL=URL,
        MAIL_SEND_ADD_NOTE=True,
        MAIL_VERIFY_RECIPIENT="none",
    )
    def test_queued_success_posts_mail_sent_once(self) -> None:
        """A queued mail that finally goes out posts exactly one mail_sent."""
        from documents.email_queue import _process_single_pending_email

        with mock.patch("documents.mail.send_email", return_value=(1, None)):
            with mock.patch("httpx.post", return_value=_response(200)) as post:
                _process_single_pending_email(self.pending)

        post.assert_called_once()
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["event"], EVENT_MAIL_SENT)
        self.assertEqual(payload["document_id"], self.document.pk)
        self.assertEqual(payload["subject"], "Invoice")

        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, PendingEmail.STATUS_SENT)
        note = Note.objects.get(document=self.document)
        self.assertIn("Outcome webhook → OK (HTTP 200)", note.note)
