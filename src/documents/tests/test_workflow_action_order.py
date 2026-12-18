import json
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework import status
from rest_framework.test import APITestCase

from documents.models import Document
from documents.models import Tag
from documents.models import Workflow
from documents.models import WorkflowAction
from documents.models import WorkflowActionWebhook
from documents.models import WorkflowTrigger
from documents.signals.handlers import run_workflows
from documents.tests.utils import DirectoriesMixin
from documents.tests.utils import TestMigrations


class TestWorkflowActionOrder(DirectoriesMixin, TestCase):
    """run_workflows() executes the actions in their configured order."""

    def setUp(self) -> None:
        super().setUp()
        self.trigger = WorkflowTrigger.objects.create(
            type=WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED,
        )
        self.workflow = Workflow.objects.create(name="Workflow 1", order=0)
        self.workflow.triggers.add(self.trigger)

    def _document(self) -> Document:
        return Document.objects.create(
            title="sample test",
            original_filename="sample.pdf",
            mime_type="application/pdf",
        )

    def _webhook_action(self, url: str, order: int) -> WorkflowAction:
        webhook = WorkflowActionWebhook.objects.create(use_params=True, url=url)
        return WorkflowAction.objects.create(
            type=WorkflowAction.WorkflowActionType.WEBHOOK,
            webhook=webhook,
            order=order,
        )

    def _webhook_urls(self, mock_send_webhook) -> list[str]:
        return [call.kwargs["url"] for call in mock_send_webhook.call_args_list]

    @mock.patch("documents.signals.handlers.send_webhook.delay")
    def test_actions_run_in_configured_order(self, mock_send_webhook) -> None:
        """
        GIVEN:
            - Two webhook actions, the first created one configured to run last
        WHEN:
            - The workflow runs
        THEN:
            - Webhooks are queued in order, not in creation (pk) order
        """
        created_first = self._webhook_action("http://example.com/second", order=2)
        created_second = self._webhook_action("http://example.com/first", order=1)
        self.assertGreater(created_second.pk, created_first.pk)
        self.workflow.actions.set([created_first, created_second])

        run_workflows(
            WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED,
            self._document(),
        )

        self.assertEqual(
            self._webhook_urls(mock_send_webhook),
            ["http://example.com/first", "http://example.com/second"],
        )

    @mock.patch("documents.signals.handlers.send_webhook.delay")
    def test_actions_with_equal_order_run_in_creation_order(
        self,
        mock_send_webhook,
    ) -> None:
        """
        GIVEN:
            - Two webhook actions that share the default order
        WHEN:
            - The workflow runs
        THEN:
            - They run in creation (pk) order
        """
        first = self._webhook_action("http://example.com/first", order=0)
        second = self._webhook_action("http://example.com/second", order=0)
        self.workflow.actions.set([second, first])

        run_workflows(
            WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED,
            self._document(),
        )

        self.assertEqual(
            self._webhook_urls(mock_send_webhook),
            ["http://example.com/first", "http://example.com/second"],
        )

    @mock.patch("documents.signals.handlers.send_webhook.delay")
    def test_tag_assignment_applies_whatever_the_action_order(
        self,
        mock_send_webhook,
    ) -> None:
        """
        GIVEN:
            - A workflow whose tag assignment is the last action of the run
        WHEN:
            - The workflow runs
        THEN:
            - The tag is on the document (tags are written once after the loop)
        """
        tag = Tag.objects.create(name="from workflow")
        assignment = WorkflowAction.objects.create(
            type=WorkflowAction.WorkflowActionType.ASSIGNMENT,
            order=2,
        )
        assignment.assign_tags.add(tag)
        self.workflow.actions.set(
            [self._webhook_action("http://example.com/first", order=1), assignment],
        )

        document = self._document()
        run_workflows(WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED, document)

        self.assertIn(tag, document.tags.all())


class TestApiWorkflowActionOrder(DirectoriesMixin, APITestCase):
    ENDPOINT = "/api/workflows/"

    def setUp(self) -> None:
        super().setUp()
        user = User.objects.create_superuser(username="temp_admin")
        self.client.force_authenticate(user=user)

        self.trigger = WorkflowTrigger.objects.create(
            type=WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED,
        )
        self.action_a = WorkflowAction.objects.create(assign_title="a", order=0)
        self.action_b = WorkflowAction.objects.create(assign_title="b", order=1)
        self.workflow = Workflow.objects.create(name="Workflow 1", order=0)
        self.workflow.triggers.add(self.trigger)
        self.workflow.actions.set([self.action_a, self.action_b])

    @staticmethod
    def _payload(action: WorkflowAction, order: int) -> dict:
        return {
            "id": action.id,
            "order": order,
            "assign_title": action.assign_title,
        }

    def test_reorder_persists_through_the_api(self) -> None:
        """
        GIVEN:
            - A workflow with two ordered actions
        WHEN:
            - The workflow is patched with the orders swapped
        THEN:
            - The new order is stored and returned in that sequence
        """
        response = self.client.patch(
            f"{self.ENDPOINT}{self.workflow.id}/",
            json.dumps(
                {
                    "actions": [
                        self._payload(self.action_a, 1),
                        self._payload(self.action_b, 0),
                    ],
                },
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        self.action_a.refresh_from_db()
        self.action_b.refresh_from_db()
        self.assertEqual(self.action_a.order, 1)
        self.assertEqual(self.action_b.order, 0)
        self.assertEqual(
            list(self.workflow.actions.values_list("id", flat=True)),
            [self.action_b.id, self.action_a.id],
        )

        response = self.client.get(f"{self.ENDPOINT}{self.workflow.id}/")
        self.assertEqual(
            [(a["id"], a["order"]) for a in response.data["actions"]],
            [(self.action_b.id, 0), (self.action_a.id, 1)],
        )


class TestMigrateWorkflowActionOrder(TestMigrations):
    migrate_from = "1077_tag_is_hidden"
    migrate_to = "1078_workflowaction_order"

    def setUpBeforeMigration(self, apps) -> None:
        WorkflowTrigger = apps.get_model("documents", "WorkflowTrigger")
        Workflow = apps.get_model("documents", "Workflow")
        WorkflowAction = apps.get_model("documents", "WorkflowAction")

        trigger = WorkflowTrigger.objects.create(type=3)
        action_a = WorkflowAction.objects.create(assign_title="a")
        action_b = WorkflowAction.objects.create(assign_title="b")
        action_c = WorkflowAction.objects.create(assign_title="c")

        first = Workflow.objects.create(name="Workflow 1", order=0)
        first.triggers.set([trigger])
        first.actions.set([action_b, action_c])

        second = Workflow.objects.create(name="Workflow 2", order=1)
        second.triggers.set([trigger])
        second.actions.set([action_a])

        self.expected = {
            "Workflow 1": ["b", "c"],
            "Workflow 2": ["a"],
        }

    def test_existing_workflows_keep_their_effective_order(self) -> None:
        Workflow = self.apps.get_model("documents", "Workflow")

        for name, expected_titles in self.expected.items():
            workflow = Workflow.objects.get(name=name)
            self.assertEqual(
                list(workflow.actions.values_list("assign_title", flat=True)),
                expected_titles,
            )
            self.assertEqual(
                list(workflow.actions.values_list("order", flat=True)),
                list(range(len(expected_titles))),
            )
