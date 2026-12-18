# TODO

## Mail outcome webhook (v1.7.10) — SHIPPED
- [x] `src/documents/mail_outcome.py` — event constants, payload builder,
      `get_mail_uid()`, `fire_mail_outcome_webhook()` (10 s timeout, one retry)
- [x] `email_action()` fires `mail_sent` / `mail_failed`; the email queue fires
      `mail_sent` on a late success and `mail_abandoned` (with `attempts`)
- [x] `create_mail_send_note()` shares the timestamp and adds an
      `Outcome webhook → …` line
- [x] Tests `test_mail_outcome_webhook.py`, `test_mail_outcome_queue.py`
- [x] `ast.parse` syntax check + offline delivery-logic check
- [x] Docs `docs/rkc/mail-outcome-webhook.md`, env tables, v1.7.10 entry
- [ ] Run the Django suite for both new test modules (needs an environment with
      dependencies)

### Future improvements
- Fire the outcome webhook for manual sends from the document view
  (`views.email_documents()`) once a consumer needs those events.
- Store the rendered subject on `PendingEmail` so `mail_abandoned` never carries
  an unrendered template.
- Optional second delivery attempt with backoff, or a dead-letter table, if a
  consumer ever needs at-least-once delivery.

## Workflow lint warnings (v1.7.8)

### Phase 1 - backend helper
- [x] `src/documents/workflow_lint.py` (`can_fire_repeatedly`, `no_outcome_webhook`)
- [x] `WorkflowSerializer.warnings` method field
- [x] `WorkflowViewSet` prefetch for the negative tag filter

### Phase 2 - frontend
- [x] `Workflow.warnings` in the data model
- [x] `pngx-workflow-lint` component (+ spec)
- [x] Render in the workflow editor Triggers accordion
- [x] Locale entries (en_US + de_DE)

### Phase 3 - tests
- [x] `src/documents/tests/test_workflow_lint.py` (rules, API, saves)
- [x] `ast.parse` syntax check + offline rule-logic check on the helper
- [ ] Run the Django suite (needs an environment with dependencies)

### Phase 4 - docs
- [x] `docs/rkc/workflow-email.md` lint section (rules + why)
- [x] `RKC_CUSTOMIZATIONS.md` paragraph + v1.7.8 entry
- [x] `STRUCTURE.md`, `TESTING.md` manual check

### Future improvements
- Re-derive the warnings live in the editor (currently server-side only, so a
  fix becomes visible after save + reopen)
- Show the warning badge in the workflow list
- Turn Rule B into an outcome-webhook check (done: the webhook landed in v1.7.10)
- Surface lint findings in `config_importer` output after an import

## Workflow action order (v1.7.9)

### Phase 1 — model + migration
- [x] `WorkflowAction.order` (`PositiveIntegerField`, default 0) + `Meta.ordering`
- [x] `1078_workflowaction_order.py` (AddField, AlterModelOptions, pk backfill)

### Phase 2 — API + engine
- [x] `order` in `WorkflowActionSerializer`
- [x] Comment in `run_workflows()` about the Meta ordering + deferred tag write

### Phase 3 — UI
- [x] `WorkflowAction.order` in `data/workflow-action.ts`
- [x] `Sort order` input in the action form + FormControl + `addAction()`
- [x] Drag-and-drop renumbers `order` instead of nulling ids (spec updated)
- [x] Hint string in `messages.en_US.xlf` / `messages.de_DE.xlf`

### Phase 4 — tests
- [x] `tests/test_workflow_action_order.py` (execution order, pk tie-break,
      API reorder round-trip, migration backfill)

### Phase 5 — docs
- [x] `docs/rkc/workflow-actions.md` (incl. Files Modified)
- [x] `RKC_CUSTOMIZATIONS.md` paragraph + version entry + doc row
- [x] `STRUCTURE.md`, `TESTING.md` manual check

### Future improvements
- Run the Django suite for `test_workflow_action_order` + `test_api_workflows`
  (needs `uv sync`)
- Run the src-ui jest spec for the workflow dialog (needs `pnpm install`)
- Optional: show the order value in the workflows management list
- Optional: `order` for workflow triggers, for symmetry with actions

## config_init — reset to default config (v1.7.7)

### Phase 1 — command
- [x] `documents/config_exchange/default_bundle.py` (bundle path + resolver)
- [x] `documents/management/commands/config_init.py` (confirmation, clear import)
- [x] Docker: `config_init` in `install_management_commands.sh` + rootfs wrapper

### Phase 2 — shipped bundle
- [x] `src/documents/config_exchange/defaults/default-config.zip` (18 KB, 157
      records: 26 tags incl. ids 9–41, 11 document types, 15 storage paths,
      13 custom fields, 17 saved views + 22 rules, 8 workflows, 2 groups,
      3 mail accounts/rules) — the tracked copy lives in the package, which
      ships in the image; `export/` stays a git- and Docker-ignored runtime
      folder (bind-mounted in every compose file), so nothing is force-added
- [x] `defaults/README.md` (what the bundle is, regeneration recipe)
- [x] Audit: export version 2.20.1, logo asset present, `app_title`
      `CasaDOKU BGF-W` — the two customer mail accounts carried **live
      Microsoft OAuth refresh tokens**, which were blanked
      (`password`/`refresh_token`/`smtp_password` emptied; nothing else
      touched). Rotate those tokens at the provider.

### Phase 3 — tests
- [x] `documents/tests/test_config_init.py` (reset, dry-run, confirmation,
      automation state, missing bundle)
- [ ] Run the Django suite for `test_config_init` + `test_config_exchange`
      (needs an environment with dependencies)

### Phase 4 — docs
- [x] `docs/rkc/config-export-import.md` (reset section + regeneration)
- [x] `RKC_CUSTOMIZATIONS.md` (paragraph, v1.7.7 entry, doc-reference row)
- [x] `STRUCTURE.md` (new files, bundle dir)

### Future improvements
- Env-var override for the default bundle path (`PAPERLESS_CONFIG_DEFAULT_BUNDLE`)
- `--merge` mode for `config_init` (import without wiping)
- REST/Angular UI for the reset

## Re-run OCR / post-consume from the UI (v1.7.6) — SHIPPED
- [x] `src/documents/post_consume.py` — shared argv/env builder + script runner
- [x] `consumer.py` delegates to the shared runner (same status codes/messages)
- [x] `tasks.run_post_consume_script_for_document` celery task
- [x] `bulk_edit.post_consume` + `BulkEditSerializer` method `post_consume`
- [x] UiSettings flag `post_consume_script_configured`
- [x] UI: "Re-run OCR" right after Reprocess in document detail + bulk editor, hidden when unset
- [x] Tests: `tests/test_post_consume.py`, API bulk-edit test, both UI specs
- [x] Docs: `docs/rkc/post-consume-rerun.md`, RKC_CUSTOMIZATIONS.md, STRUCTURE.md, TESTING.md
- [x] `ast.parse` syntax check on all changed Python files + `tsc` syntax check on changed TS files
- [x] Detail-page dropdown entries use `@if` (the component does not import `NgIf`) — also fixes the PDF Editor entry never rendering
- [ ] Run Django + Jest suites (`uv sync` / `pnpm install` — waiting for go-ahead)

## App branding (v1.7.5) — SHIPPED
- [x] `pngx-brand-logo`: uploaded logo or built-in CasaDesk mark, both from the theme palette
- [x] Palette: backdrop = `--pngx-primary-text-contrast`, ink = the configured theme colour
- [x] Uploaded SVGs repainted (`themedSvgMarkup()`): whitelist rebuild, first shape = backdrop, rest = ink
- [x] Single-line topbar title; `by Paperless-ngx` byline removed from topbar + login page
- [x] `reject_dangerous_svg`: case-insensitive whitelist + xlink namespace (`viewBox` uploads)
- [x] `appLogoUrl()` helper, `docs/rkc/app-branding.md`, RKC_CUSTOMIZATIONS.md, STRUCTURE.md
- [x] Favicon: `casadesk-mark.ts` + theme-coloured data-URL icon applied by `settings.service.ts`
- [x] Regenerated `favicon.ico` (16-256) + `apple-touch-icon.png` (180) + manifest icons, `?v=` cache-buster
- [x] Offline validator checks + `tsc --strict` on the new TS files
- [ ] Jest specs (`brand-logo.component.spec.ts`, `svg-theme.spec.ts`, `app-logo.spec.ts`) — no `node_modules` here
- [ ] Django suites (`paperless.tests.test_validators`, `test_api_accepts_svg_logo_with_viewbox`) — needs `uv sync`

## Absolute date + time in doc detail (v1.7.4)
- [x] `customDate` renders `shortTime` as a time under the `iso-8601` date locale
- [x] Notes tab: full date + time in the note footer (no format-setting dependency)
- [x] History tab: full date + time inline instead of "last week" labels
- [x] Unit tests for both tabs (full date + time, no relative wording)
- [x] docs/rkc/ui-defaults.md + RKC_CUSTOMIZATIONS.md, STRUCTURE.md check

## Phase 2 — Retry on paperless API calls
- [x] New `scripts/ai_ocr_http.py` with `http_request()` + `retry_delay()`
- [x] Use it for the tag GET and content PATCH in `ai_ocr_post_consume.py`
- [x] Drop the duplicated local `_retry_delay` from `ai_ocr_post_consume.py`

## Phase 3 — AI_OCR_PAPERLESS_URL
- [x] Add env lookup (falls back to PAPERLESS_URL) in post_consume, rerun, test

## Phase 4 — Keep loud failure
- [x] Confirm retries exhausted still exits non-zero (no behavioural change)

## Phase 5 — Docs, sample env, tests, structure
- [x] docs/rkc/ai-ocr.md
- [x] docs/rkc/environment-variables.md
- [x] RKC_CUSTOMIZATIONS.md (fix stale AI_OCR_RASTERIZE_FALLBACK row)
- [x] docker/compose/docker-compose.env sample
- [x] scripts/test_ai_ocr_helpers.py (offline unit tests)
- [x] STRUCTURE.md

## AI OCR pre-flight skip (v1.7.2)
- [x] New `scripts/ai_ocr_preflight.py` (geometry probe + `should_skip_ocr`, fail-open)
- [x] Wire pre-flight skip into `ai_ocr_post_consume.py` (before base64/OCR)
- [x] New env vars `AI_OCR_MIN_PAGE_PX` / `AI_OCR_MIN_FILE_BYTES` / `AI_OCR_EMPTY_RETRIES`
- [x] `scripts/test_ai_ocr_preflight.py` (offline unit tests) + TESTING.md
- [x] docs/rkc/ai-ocr.md, RKC_CUSTOMIZATIONS.md, STRUCTURE.md

## Tolerant .eml parsing (v1.7.3)
- [x] New `src/paperless_mail/eml_parsing.py` (tolerant From/Sender/Reply-To/Return-Path)
- [x] `src/paperless_mail/parsers.py` delegates `parse_file_to_message`
- [x] Sample fixtures + unit tests in `paperless_mail/tests/`
- [x] docs/rkc/bug-fixes.md, RKC_CUSTOMIZATIONS.md, STRUCTURE.md
- [ ] Optional: run the real pytest suite (needs `uv sync`)

## Future improvements
- Run the src-ui jest specs (`pnpm install`, then `pnpm exec jest` on
  `custom-date.pipe.spec.ts`, `document-notes.component.spec.ts`,
  `document-history.component.spec.ts`) — not run in this worktree, no `node_modules`.
- Offline unit tests for `rasterize_pdf()` (needs poppler/ImageMagick).
- Consider retry for the downloads in `ai_ocr_rerun.py` / `ai_ocr_test.py`.
- Operator: re-run `ai_ocr_rerun.py` on a known tiny-image doc and confirm the pre-flight skip fires (no `/v1/ocr` call in LiteLLM logs).
- Config export/import: REST API endpoints + Angular UI (currently CLI only).
- Config export/import: a destructive `replace` (wipe) import mode.
- Operator: re-run `ai_ocr_rerun.py` on a gibberish doc with `AI_OCR_FALLBACK_MODEL=azure-ocr` and confirm the fallback engages.
- Consider `AI_OCR_FALLBACK_EXTRA_PARAMS` so Mistral-only params can be applied to non-"mistral"-named models.
- Re-run OCR: a large bulk selection fires one Celery task per document with no throttle — consider a rate limit if AI OCR cost becomes a problem.
- Re-run OCR: surface task failures as a websocket status/toast instead of worker-log only.
- src-ui: consider `strictTemplates: true` so an unbound `*ngIf` in a standalone component fails the build instead of silently rendering nothing.
