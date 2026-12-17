# RKC: Tests for config_init (reset an instance to the shipped default config).
# /end RKC edit
import json
import shutil
import tempfile
from pathlib import Path
from unittest import mock
from zipfile import ZipFile

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from documents.config_exchange.default_bundle import DEFAULT_BUNDLE
from documents.config_exchange.exporter import CONFIG_FILE_NAME
from documents.models import DocumentType
from documents.models import Tag
from documents.models import Workflow
from documents.tests.utils import DirectoriesMixin
from paperless_mail.models import MailAccount
from paperless_mail.models import MailRule


class TestDefaultBundle(TestCase):
    def test_bundle_is_shipped_and_readable(self) -> None:
        """The shipped default bundle must exist and be a valid export."""
        self.assertTrue(
            DEFAULT_BUNDLE.exists(),
            f"The default configuration bundle is missing: {DEFAULT_BUNDLE}",
        )
        with ZipFile(DEFAULT_BUNDLE) as bundle:
            data = json.loads(bundle.read(CONFIG_FILE_NAME))
        models = {record["model"] for record in data["records"]}
        self.assertTrue(models, "The default configuration bundle is empty")
        self.assertNotIn("documents.document", models)


class TestConfigInit(DirectoriesMixin, TestCase):
    def setUp(self) -> None:
        super().setUp()
        self.target = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.target)

        Tag.objects.create(name="default-tag")
        DocumentType.objects.create(name="Invoice")
        account = MailAccount.objects.create(
            name="Mailbox",
            imap_server="imap.example.com",
            username="user@example.com",
            password="",
        )
        MailRule.objects.create(name="From ACME", account=account, folder="INBOX")
        Workflow.objects.create(name="Workflow 1", order=0)

        call_command("config_exporter", str(self.target), "--no-progress-bar")

        # Local state a reset has to replace.
        Tag.objects.create(name="local-only")
        MailRule.objects.all().delete()
        Workflow.objects.all().delete()

    def _init(self, **options) -> None:
        call_command(
            "config_init",
            str(self.target),
            no_input=True,
            no_progress_bar=True,
            **options,
        )

    def test_reset_replaces_configuration(self) -> None:
        self._init()
        self.assertFalse(Tag.objects.filter(name="local-only").exists())
        self.assertTrue(Tag.objects.filter(name="default-tag").exists())
        self.assertTrue(DocumentType.objects.filter(name="Invoice").exists())

    def test_reset_keeps_bundle_automation_state(self) -> None:
        """The reviewed default bundle keeps its enabled state."""
        self._init()
        self.assertTrue(Workflow.objects.get(name="Workflow 1").enabled)
        self.assertTrue(MailRule.objects.get(name="From ACME").enabled)

    def test_disable_automations(self) -> None:
        self._init(disable_automations=True)
        self.assertFalse(Workflow.objects.get(name="Workflow 1").enabled)
        self.assertFalse(MailRule.objects.get(name="From ACME").enabled)

    def test_dry_run_changes_nothing(self) -> None:
        self._init(dry_run=True)
        self.assertTrue(Tag.objects.filter(name="local-only").exists())
        self.assertFalse(MailRule.objects.exists())

    def test_confirmation_is_required(self) -> None:
        with mock.patch("builtins.input", return_value="no"):
            with self.assertRaises(CommandError):
                call_command(
                    "config_init",
                    str(self.target),
                    no_progress_bar=True,
                )
        self.assertTrue(Tag.objects.filter(name="local-only").exists())

    def test_confirmation_accepts_the_word(self) -> None:
        with mock.patch("builtins.input", return_value="reset"):
            call_command(
                "config_init",
                str(self.target),
                no_progress_bar=True,
            )
        self.assertFalse(Tag.objects.filter(name="local-only").exists())

    def test_missing_bundle_reports_its_path(self) -> None:
        missing = self.target / "missing.zip"
        with self.assertRaisesMessage(CommandError, str(missing)):
            call_command("config_init", str(missing), no_input=True)
