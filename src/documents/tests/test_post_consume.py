"""
Tests for the shared post-consume script runner and the "Re-run OCR" task.
"""

import tempfile
from unittest import mock

from django.test import TestCase
from django.test import override_settings

from documents.models import Correspondent
from documents.models import Document
from documents.models import DocumentType
from documents.models import Tag
from documents.post_consume import PostConsumeScriptFailed
from documents.post_consume import PostConsumeScriptNotFound
from documents.post_consume import run_post_consume_script
from documents.tasks import run_post_consume_script_for_document
from documents.tests.utils import DirectoriesMixin


@override_settings(POST_CONSUME_SCRIPT=None)
class TestPostConsumeScript(DirectoriesMixin, TestCase):
    def setUp(self):
        super().setUp()

        self.correspondent = Correspondent.objects.create(name="my_bank")
        self.document_type = DocumentType.objects.create(name="Test type")
        self.document = Document.objects.create(
            title="Test",
            mime_type="application/pdf",
            correspondent=self.correspondent,
            document_type=self.document_type,
        )
        self.document.tags.add(
            Tag.objects.create(name="a"),
            Tag.objects.create(name="b"),
        )

    @mock.patch("documents.post_consume.run_subprocess")
    def test_no_script_configured(self, m):
        """
        GIVEN:
            - No post-consume script configured
        WHEN:
            - The script runner is called
        THEN:
            - Nothing is executed and False is returned
        """
        self.assertFalse(run_post_consume_script(self.document))
        m.assert_not_called()

    def test_missing_script_raises(self):
        """
        GIVEN:
            - A configured post-consume script which does not exist
        WHEN:
            - The script runner is called
        THEN:
            - PostConsumeScriptNotFound is raised
        """
        with override_settings(POST_CONSUME_SCRIPT="does-not-exist"):
            with self.assertRaisesMessage(
                PostConsumeScriptNotFound,
                "Configured post-consume script does-not-exist does not exist.",
            ):
                run_post_consume_script(self.document)

    @mock.patch("documents.post_consume.run_subprocess")
    def test_script_receives_document_context(self, m):
        """
        GIVEN:
            - A configured post-consume script
        WHEN:
            - The script runner is called for a document
        THEN:
            - The script receives the documented arguments and environment
        """
        with tempfile.NamedTemporaryFile() as script:
            with override_settings(POST_CONSUME_SCRIPT=script.name):
                self.assertTrue(
                    run_post_consume_script(self.document, task_id="abc"),
                )

        m.assert_called_once()
        argv, environment, _ = m.call_args.args

        self.assertEqual(argv[0], script.name)
        self.assertEqual(argv[1], str(self.document.pk))
        self.assertEqual(argv[5], f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(argv[6], f"/api/documents/{self.document.pk}/thumb/")
        self.assertEqual(argv[7], "my_bank")
        self.assertCountEqual(argv[8].split(","), ["a", "b"])

        subset = {
            "DOCUMENT_ID": str(self.document.pk),
            "DOCUMENT_TYPE": "Test type",
            "DOCUMENT_DOWNLOAD_URL": f"/api/documents/{self.document.pk}/download/",
            "DOCUMENT_THUMBNAIL_URL": f"/api/documents/{self.document.pk}/thumb/",
            "DOCUMENT_CORRESPONDENT": "my_bank",
            "DOCUMENT_TAGS": "a,b",
            "DOCUMENT_MIME_TYPE": "application/pdf",
            "TASK_ID": "abc",
        }
        self.assertDictEqual(environment, {**environment, **subset})

    @mock.patch(
        "documents.post_consume.run_subprocess",
        side_effect=Exception("boom"),
    )
    def test_script_failure_is_wrapped(self, m):
        """
        GIVEN:
            - A post-consume script which fails to execute
        WHEN:
            - The script runner is called
        THEN:
            - PostConsumeScriptFailed is raised with the original message
        """
        with tempfile.NamedTemporaryFile() as script:
            with override_settings(POST_CONSUME_SCRIPT=script.name):
                with self.assertRaisesMessage(
                    PostConsumeScriptFailed,
                    "Error while executing post-consume script: boom",
                ):
                    run_post_consume_script(self.document)

    @mock.patch("documents.post_consume.run_subprocess")
    def test_task_runs_script_for_existing_document(self, m):
        """
        GIVEN:
            - An existing document and a configured post-consume script
        WHEN:
            - The Re-run OCR task runs for that document
        THEN:
            - The script is executed once
        """
        with tempfile.NamedTemporaryFile() as script:
            with override_settings(POST_CONSUME_SCRIPT=script.name):
                run_post_consume_script_for_document.apply(
                    args=[self.document.pk],
                )

        m.assert_called_once()

    @mock.patch("documents.post_consume.run_subprocess")
    def test_task_without_script_skips(self, m):
        """
        GIVEN:
            - An existing document and no configured post-consume script
        WHEN:
            - The Re-run OCR task runs for that document
        THEN:
            - Nothing is executed and the skip is logged
        """
        with self.assertLogs("paperless.tasks", level="INFO") as cm:
            run_post_consume_script_for_document.apply(args=[self.document.pk])

        m.assert_not_called()
        self.assertTrue(
            any("No post-consume script configured" in line for line in cm.output),
        )

    @mock.patch(
        "documents.post_consume.run_subprocess",
        side_effect=Exception("boom"),
    )
    def test_task_failure_is_logged_and_raised(self, m):
        """
        GIVEN:
            - A post-consume script which fails to execute
        WHEN:
            - The Re-run OCR task runs for a document
        THEN:
            - The failure is logged and re-raised for Celery
        """
        with tempfile.NamedTemporaryFile() as script:
            with override_settings(POST_CONSUME_SCRIPT=script.name):
                with self.assertLogs("paperless.tasks", level="ERROR") as cm:
                    with self.assertRaises(PostConsumeScriptFailed):
                        run_post_consume_script_for_document.apply(
                            args=[self.document.pk],
                            throw=True,
                        )

        self.assertTrue(
            any(
                "Post-consume script failed for document" in line
                for line in cm.output
            ),
        )
