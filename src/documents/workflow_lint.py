# RKC: Workflow lint - server-side warnings for configurations that can send
# the same notification more than once or hide a mail's outcome (v1.7.8).
#
# The helper returns stable warning codes only; translating them into prose is
# the UI's job. It never writes to the database, never blocks a save and never
# changes how a workflow runs.
from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings

from documents.models import WorkflowAction

if TYPE_CHECKING:
    from documents.models import Workflow

# The workflow has an email or webhook action but no trigger excludes documents
# by tag, so one document can match, be modified by the workflow and match again.
CAN_FIRE_REPEATEDLY = "can_fire_repeatedly"

# The workflow sends mail while no outcome webhook is configured, so nobody
# learns whether the mail was delivered without opening the document.
NO_OUTCOME_WEBHOOK = "no_outcome_webhook"

# Action types that leave the instance (mail or HTTP call) and can therefore
# produce a duplicate notification.
NOTIFYING_ACTION_TYPES = frozenset(
    {
        WorkflowAction.WorkflowActionType.EMAIL,
        WorkflowAction.WorkflowActionType.WEBHOOK,
    },
)


def _every_trigger_excludes_a_tag(workflow: Workflow) -> bool:
    """True when every trigger of the workflow excludes documents by tag.

    A workflow without triggers never fires, so it counts as safe.
    """
    triggers = list(workflow.triggers.all())
    return not triggers or all(
        trigger.filter_has_not_tags.exists() for trigger in triggers
    )


def workflow_warnings(workflow: Workflow | None) -> list[str]:
    """Return the lint codes for a workflow configuration.

    Rules:
    * ``can_fire_repeatedly`` - an email or webhook action exists and at least
      one trigger sets no ``filter_has_not_tags``.
    * ``no_outcome_webhook`` - an email action exists and
      ``MAIL_OUTCOME_WEBHOOK_URL`` is empty. Skipped silently while that
      setting is not defined.
    """
    if workflow is None or workflow.pk is None:
        return []

    actions = list(workflow.actions.all())
    notifying = [action for action in actions if action.type in NOTIFYING_ACTION_TYPES]
    if not notifying:
        return []

    warnings: list[str] = []

    if not _every_trigger_excludes_a_tag(workflow):
        warnings.append(CAN_FIRE_REPEATEDLY)

    sends_mail = any(
        action.type == WorkflowAction.WorkflowActionType.EMAIL for action in actions
    )
    if (
        sends_mail
        and hasattr(settings, "MAIL_OUTCOME_WEBHOOK_URL")
        and not getattr(settings, "MAIL_OUTCOME_WEBHOOK_URL", "")
    ):
        warnings.append(NO_OUTCOME_WEBHOOK)

    return warnings
# /end RKC edit
