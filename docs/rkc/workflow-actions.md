# Workflow Action Order

Workflow actions carry an explicit `order`, so the sequence the workflow dialog
shows is the sequence `run_workflows()` executes.

## Overview

`WorkflowAction` has an `order` field (`PositiveIntegerField`, default `0`) and
`Meta.ordering = ("order", "pk")`, mirroring `Workflow.order`. The engine keeps
iterating `workflow.actions.all()`; the model ordering decides the sequence, so
there is no sorting in the engine and no separate ordering table.

- Lower `order` runs first.
- Actions with the same `order` run in creation (primary key) order, which is
  what every action did before the field existed.
- A newly added (or deleted and re-added) action is appended with the next
  order, and that appended position is visible in the dialog.
- The number the dialog shows is the order the engine executes — there is no
  second, implicit ordering behind the UI.

## Where the order comes from

| Place | Behaviour |
|-------|-----------|
| Workflow dialog (`Configuration → Workflows`) | *Sort order* number input per action, plus drag-and-drop of the action list; dropping renumbers the order fields of every action |
| REST API (`/api/workflows/`, `/api/workflow_actions/`) | `order` is readable and writable on create and update; nested workflow payloads may carry it per action |
| Database | `documents_workflowaction.order`, backfilled to `0..n-1` per workflow in primary-key order |

The backfill is the reason existing installations behave identically after the
upgrade: numbering today's actions by their primary key reproduces exactly the
sequence the previous pk-ordered iteration produced.

## Tag semantics

Tag assignment and removal actions of a run do not write tags as they execute.
They collect ids in an in-memory list, and the workflow writes them once, after
the action loop, with a single `document.tags.set(doc_tag_ids)`.

Action order therefore decides:

- the order of the email and webhook actions, and so the moment their side
  effects happen (which matters when one action's side effect is expected to see
  another action's result), and
- nothing about *when* tags are written — there is no per-action tag write that
  could interleave with an email or webhook.

For actions that do not target the same tag, the resulting tag set is the same
whatever the order.

## Configuration exchange

The order travels with the configuration: the exporter serialises every concrete
field, so `order` is in the bundle and is restored on import. It is explicitly
**excluded from the import signature** (`signature_exclude` on the
`WorkflowAction` registry entry), because the order is editable metadata:
re-importing a bundle after a reorder must match the existing action instead of
creating a duplicate, and a bundle exported before `order` existed still matches.

## Files Modified

### Backend

- `src/documents/models.py` — `WorkflowAction.order` +
  `Meta.ordering = ("order", "pk")`
- `src/documents/migrations/1078_workflowaction_order.py` — add the field, set
  the model options, backfill `order` per workflow by primary key
- `src/documents/serialisers.py` — `order` in `WorkflowActionSerializer.fields`
- `src/documents/signals/handlers.py` — comment on the action loop naming the
  ordering and the deferred tag write
- `src/documents/config_exchange/registry.py` — `ConfigModel.signature_exclude`,
  `order` excluded for workflow actions
- `src/documents/config_exchange/strategies.py` — the exclusion applied to both
  the existing-row index and the incoming record signature
- `src/documents/tests/test_workflow_action_order.py` — execution order,
  equal-order tie-break, tag write after the loop, API round-trip, migration
  backfill
- `src/documents/tests/test_config_exchange.py` — re-import still matches an
  action after its order changed

### Frontend

- `src-ui/src/app/data/workflow-action.ts` — `order?: number`
- `src-ui/src/app/components/common/edit-dialog/workflow-edit-dialog/workflow-edit-dialog.component.ts`
  — `order` form control, next order for new actions, drag-and-drop renumbering
- `src-ui/src/app/components/common/edit-dialog/workflow-edit-dialog/workflow-edit-dialog.component.html`
  — *Sort order* input next to the action type
- `src-ui/src/app/components/common/edit-dialog/workflow-edit-dialog/workflow-edit-dialog.component.spec.ts`
  — drag-and-drop renumbering, appended action order
- `src-ui/src/locale/messages.en_US.xlf`, `src-ui/src/locale/messages.de_DE.xlf`
  — hint for the order input

## Version History

- **v1.7.9** — Explicit workflow action order: `WorkflowAction.order` with
  `Meta.ordering`, the pk backfill, the API field and the dialog input, including
  drag-and-drop renumbering
