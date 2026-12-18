import json

from django.conf import settings
from django.contrib.auth.models import User
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase

from documents.models import Tag
from documents.models import Workflow
from documents.models import WorkflowAction
from documents.models import WorkflowTrigger
from documents.tests.utils import DirectoriesMixin
from documents.workflow_lint import CAN_FIRE_REPEATEDLY
from documents.workflow_lint import NO_OUTCOME_WEBHOOK
from documents.workflow_lint import workflow_warnings

UPDATED_TRIGGER = WorkflowTrigger.WorkflowTriggerType.DOCUMENT_UPDATED


class TestWorkflowWarnings(DirectoriesMixin, APITestCase):
    ENDPOINT = "/api/workflows/"

    def setUp(self) -> None:
        super().setUp()
        user = User.objects.create_superuser(username="workflow_admin")
        self.client.force_authenticate(user=user)
        self.tag = Tag.objects.create(name="notified")

    def _create_workflow(self, action_type, negative_tags=None, name="Workflow"):
        trigger = WorkflowTrigger.objects.create(type=UPDATED_TRIGGER)
        if negative_tags:
            trigger.filter_has_not_tags.set(negative_tags)
        action = WorkflowAction.objects.create(type=action_type)
        workflow = Workflow.objects.create(name=name)
        workflow.triggers.add(trigger)
        workflow.actions.add(action)
        return workflow

    def _api_warnings(self, workflow):
        response = self.client.get(f"{self.ENDPOINT}{workflow.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        return response.data["warnings"]

    def test_email_action_without_negative_tag_filter_warns(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.EMAIL)

        self.assertIn(CAN_FIRE_REPEATEDLY, workflow_warnings(workflow))
        self.assertIn(CAN_FIRE_REPEATEDLY, self._api_warnings(workflow))
        # read-only: rendering the warnings stored nothing
        self.assertEqual(Workflow.objects.count(), 1)

    def test_webhook_action_without_negative_tag_filter_warns(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.WEBHOOK)

        self.assertIn(CAN_FIRE_REPEATEDLY, workflow_warnings(workflow))

    def test_negative_tag_filter_clears_the_warning(self):
        workflow = self._create_workflow(
            WorkflowAction.WorkflowActionType.EMAIL,
            negative_tags=[self.tag],
        )

        self.assertNotIn(CAN_FIRE_REPEATEDLY, workflow_warnings(workflow))
        self.assertNotIn(CAN_FIRE_REPEATEDLY, self._api_warnings(workflow))

    def test_tag_only_workflow_has_no_warnings(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.ASSIGNMENT)

        self.assertEqual(workflow_warnings(workflow), [])
        self.assertEqual(self._api_warnings(workflow), [])

    def test_outcome_webhook_warning_is_skipped_while_setting_is_absent(self):
        if hasattr(settings, "MAIL_OUTCOME_WEBHOOK_URL"):
            self.skipTest("MAIL_OUTCOME_WEBHOOK_URL is defined in this build")

        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.EMAIL)

        self.assertNotIn(NO_OUTCOME_WEBHOOK, workflow_warnings(workflow))

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="")
    def test_outcome_webhook_warning_fires_when_url_is_empty(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.EMAIL)

        self.assertIn(NO_OUTCOME_WEBHOOK, workflow_warnings(workflow))
        self.assertIn(NO_OUTCOME_WEBHOOK, self._api_warnings(workflow))

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="https://example.com/outcome")
    def test_outcome_webhook_warning_clears_when_url_is_set(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.EMAIL)

        self.assertNotIn(NO_OUTCOME_WEBHOOK, workflow_warnings(workflow))

    @override_settings(MAIL_OUTCOME_WEBHOOK_URL="")
    def test_webhook_only_workflow_never_warns_about_mail_outcome(self):
        workflow = self._create_workflow(WorkflowAction.WorkflowActionType.WEBHOOK)

        self.assertNotIn(NO_OUTCOME_WEBHOOK, workflow_warnings(workflow))

    def test_warnings_never_block_saving_a_workflow(self):
        response = self.client.post(
            self.ENDPOINT,
            json.dumps(
                {
                    "name": "Duplicate mail",
                    "order": 0,
                    "triggers": [{"type": UPDATED_TRIGGER}],
                    "actions": [
                        {
                            "type": WorkflowAction.WorkflowActionType.EMAIL,
                            "email": {
                                "subject": "Document updated",
                                "body": "Body",
                                "to": "someone@example.com",
                            },
                        },
                    ],
                },
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn(CAN_FIRE_REPEATEDLY, response.data["warnings"])

        response = self.client.patch(
            f"{self.ENDPOINT}{response.data['id']}/",
            json.dumps(
                {
                    "triggers": [
                        {
                            "type": UPDATED_TRIGGER,
                            "filter_has_not_tags": [self.tag.id],
                        },
                    ],
                },
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn(CAN_FIRE_REPEATEDLY, response.data["warnings"])
