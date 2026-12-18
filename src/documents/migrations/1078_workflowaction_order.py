# RKC: Explicit workflow action order — the visible sequence becomes the
# executed sequence (v1.7.9)

from django.db import migrations
from django.db import models


def backfill_action_order(apps, schema_editor):
    """Give every existing action the position it already runs in.

    run_workflows() iterated the actions of a workflow in primary-key order, so
    numbering them 0..n-1 in that order keeps every existing workflow behaving
    exactly as before once ordering is ("order", "pk").
    """
    Workflow = apps.get_model("documents", "Workflow")
    WorkflowAction = apps.get_model("documents", "WorkflowAction")

    numbered = set()
    actions_to_update = []

    for workflow in Workflow.objects.order_by("pk"):
        actions = workflow.actions.order_by("pk").only("pk")
        for order, action in enumerate(actions):
            if action.pk in numbered:
                # Action shared between workflows: the first workflow that
                # reaches it decides, which mirrors the pk order it ran in.
                continue
            numbered.add(action.pk)
            action.order = order
            actions_to_update.append(action)

    if actions_to_update:
        WorkflowAction.objects.bulk_update(
            actions_to_update,
            ["order"],
            batch_size=500,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("documents", "1077_tag_is_hidden"),
    ]

    operations = [
        migrations.AddField(
            model_name="workflowaction",
            name="order",
            field=models.PositiveIntegerField(
                default=0,
                help_text=(
                    "The order in which this action is executed, ascending. "
                    "Actions with the same order run in creation order."
                ),
                verbose_name="order",
            ),
        ),
        migrations.AlterModelOptions(
            name="workflowaction",
            options={
                "ordering": ("order", "pk"),
                "verbose_name": "workflow action",
                "verbose_name_plural": "workflow actions",
            },
        ),
        migrations.RunPython(
            backfill_action_order,
            migrations.RunPython.noop,
        ),
    ]
