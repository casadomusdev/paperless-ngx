# Testing

Testing guidance for the RKC customizations, focused on the AI OCR helper
scripts in `scripts/`.

## Offline unit tests (no server, no network)

The AI OCR helpers are covered by offline unit tests that mock `urllib` — no
paperless instance, LiteLLM proxy or container is needed.

```bash
# Straight from the repo root
python3 scripts/test_ai_ocr_helpers.py

# Or via unittest discovery
python3 -m unittest scripts.test_ai_ocr_helpers -v
```

Covered:

| Script                     | What is tested |
|----------------------------|----------------|
| `scripts/ai_ocr_http.py`   | `retry_delay()` backoff + `Retry-After` handling; `http_request()` success, retry on DNS/connection errors, retry on HTTP 429/5xx, immediate raise on other HTTP errors, exhaustion raises, log callback |
| `scripts/ai_ocr_quality.py`| `check_quality()` clean content, contiguous `K`-run, interleaved repetition loop, in-line repetition, empty content |

These tests need only the Python standard library. Run them before every
commit that touches `scripts/ai_ocr_*.py`.

### AI OCR pre-flight skip

The pre-flight skip logic (`scripts/ai_ocr_preflight.py`) has its own offline
tests — no server, network, ImageMagick or poppler required (the geometry
probes are mocked).

```bash
python3 scripts/test_ai_ocr_preflight.py
```

Expected: `Ran 18 tests ... OK`.

Covered:
- `identify` / `pdfinfo` output parsing (including multi-page and malformed output).
- Skip decisions: tiny image/page skipped, normal image/page not skipped.
- Fail-open behaviour when geometry cannot be probed.
- Size-only fallback for images when geometry is unavailable.
- Source image preferred over the archive; archive used when no source exists.
- Both checks disabled (`min_px=0`, `min_bytes=0`) never skips.

## Re-run OCR (post-consume script) — Django tests

The shared hook runner (`src/documents/post_consume.py`), its Celery task and the
bulk-edit method are covered by Django tests. They need the app environment
(`uv sync` from `src/`).

```bash
# From the repo root (pytest config lives in pyproject.toml)
uv run pytest src/documents/tests/test_post_consume.py -v
uv run pytest src/documents/tests/test_api_bulk_edit.py -k post_consume -v
uv run pytest src/documents/tests/test_consumer.py -k post_consume -v  # refactor guard
```

Covered: unconfigured script (no-op), missing script, argv/environment parity
with the consumption hook (incl. `DOCUMENT_MIME_TYPE` and `TASK_ID`), wrapped
execution failures, and the task logging/re-raising behaviour.

### Manual test scenarios

1. **Script configured** — open a document, Actions → *Re-run OCR*, confirm.
   Worker log shows `Executing post-consume script …`; the document content is
   refreshed by the script; the archive download and thumbnail are unchanged.
2. **Bulk** — select 2–3 documents in the list, Actions → *Re-run OCR*, confirm.
   One Celery task per document.
3. **Script not configured** — with `PAPERLESS_POST_CONSUME_SCRIPT` unset, the
   action is absent from both dropdowns.
4. **Foreign document** — as a user without `change_document` on the document,
   the API answers `403 Insufficient permissions`.
5. **Comparison** — Actions → *Reprocess* still rebuilds the archive file with the
   parser (Tesseract) and does not run the hook; *Re-run OCR* does not touch the
   archive.

## Workflow lint warnings — Django tests

The lint helper (`src/documents/workflow_lint.py`), its serializer exposure and
the save behaviour are covered by Django tests. They need the app environment
(`uv sync` from `src/`).

```bash
# From the repo root (pytest config lives in pyproject.toml)
uv run pytest src/documents/tests/test_workflow_lint.py -v
```

Covered: Rule A fires for an email and for a webhook action without a negative
tag filter and clears once the filter is set, a tag-only workflow produces no
warnings, Rule B fires with an empty `MAIL_OUTCOME_WEBHOOK_URL` and is skipped
while the setting is absent, and both `POST` and `PATCH` of a warned workflow
still succeed.

### Manual test scenarios

1. **Rule A fires** — Configuration → Workflows: create a workflow with a
   *Trigger Workflow On: Document Updated* trigger and an *Email* action, save
   it, reopen it. A yellow warning appears in the Triggers section: the
   workflow can fire more than once for the same document.
2. **Rule A clears** — add an *Advanced filter* → *Does not have these tags*
   holding a tag the workflow's own assignment action sets, save and reopen:
   the warning is gone.
3. **Tag-only workflow** — a workflow with only assignment/removal actions
   shows no warning at all.
4. **Rule B** — with `PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL` empty, an email
   workflow warns about the missing outcome webhook next to the duplicate-send
   warning; setting a URL clears that line.
5. **Saving is never blocked** — every one of the workflows above saves with the
   *Save* button; the warning is informational only.
## Mail outcome webhook — Django tests

The outcome webhook (`src/documents/mail_outcome.py`), its call sites in
`email_action()` and the email queue, and the send-note line are covered by
Django tests. They need the app environment (`uv sync` from `src/`).

```bash
# From the repo root (pytest config lives in pyproject.toml)
uv run pytest src/documents/tests/test_mail_outcome_webhook.py -v
uv run pytest src/documents/tests/test_mail_outcome_queue.py -v
```

Covered:
- URL unset → no request, no status, no extra note line.
- `mail_sent` / `mail_failed` payload shape, `sent_at`, token header, 10 s timeout.
- `mail_uid` read from the configured custom field by pk and by name.
- `mail_abandoned` from `_abandon()` with `attempts`, and a queued retry that
  succeeds posting one `mail_sent`.
- Non-2xx and timeout: retried once, logged at WARNING, never raised.

### Manual test scenarios (mail outcome webhook)

These need the running Docker deployment and a reachable collector, e.g.
`docker run --rm -p 8099:8099 kennethreitz/httpbin` →
`PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL=http://<host>:8099/post`.

1. **Feature off** — with the URL unset, send a workflow mail. No request
   appears in the collector, and the send note has only the `Mail to … — OK`
   line (plus the content-mirror `Webhook →` line when that one is enabled).
2. **Success** — set the URL and send a workflow mail; the collector receives one
   POST with `event=mail_sent`, the document id, the recipients, the subject and
   `sent_at` equal to the note's timestamp. The note gains
   `Outcome webhook → OK (HTTP 200)`.
3. **`mail_uid`** — create a string custom field (e.g. `Mail ID`), set
   `PAPERLESS_MAIL_UID_FIELD_ID=Mail ID`, give the document a value, resend.
   The payload carries `mail_uid`; with the var unset the key is absent.
4. **Failure** — break the SMTP credentials (or point the mail account at an
   unreachable host) and send. The payload has `event=mail_failed` with the
   reason in `error`; the mail is still queued for retry.
5. **Abandoned** — on a test instance set `PAPERLESS_MAIL_RETRY_MAX_ATTEMPTS=1`
   and force a send failure, then run the queue task
   (`process_pending_emails`). One POST with `event=mail_abandoned`,
   `attempts=1` and the reason; the failure tag and note are applied as before.
6. **Collector down** — stop the collector and resend: two attempts appear in
   the worker log at WARNING, the note shows `FAILED: …`, and the mail is still
   reported as sent / queued exactly as without the feature.

## Workflow action order — Django tests

Action ordering (`WorkflowAction.order` + `Meta.ordering`) is covered by
`src/documents/tests/test_workflow_action_order.py`. It needs the app
environment (`uv sync` from `src/`).

```bash
# From the repo root (pytest config lives in pyproject.toml)
uv run pytest src/documents/tests/test_workflow_action_order.py -v
uv run pytest src/documents/tests/test_api_workflows.py -v   # regression guard
```

Covered: execution follows `order` even when the actions were created in the
opposite primary-key order, equal orders fall back to creation order, a tag
assignment still lands on the document when it is the last action of the run,
a reorder round-trips through `PATCH /api/workflows/{id}/`, and the migration
numbers existing actions by primary key.

### Manual test scenarios

1. **Order wins over creation order** — in *Configuration → Workflows*, create
   two actions on one workflow; set the second one's *Sort order* to `0` and the
   first one's to `1`. Save, and confirm the dialog reopens with the same
   sequence. Trigger the workflow (e.g. patch a matching document) and confirm
   in the worker log that the actions are applied in that sequence.
2. **Drag and drop** — drag the lower action to the top; the *Sort order* fields
   renumber and, after saving, the worker log shows the new sequence. The action
   ids stay the same (no re-creation).
3. **Existing configuration** — after upgrading, open an existing multi-action
   workflow: the order values are `0..n-1` in the sequence it had before, and a
   workflow run behaves as before.

## Syntax / import check

```bash
python3 -c "import ast; [ast.parse(open(f).read()) for f in \
  ['scripts/ai_ocr_http.py','scripts/ai_ocr_quality.py', \
   'scripts/ai_ocr_post_consume.py','scripts/ai_ocr_rerun.py', \
   'scripts/ai_ocr_test.py']]; print('syntax OK')"

cd scripts && python3 -c \
  "import ai_ocr_http, ai_ocr_quality, ai_ocr_post_consume, ai_ocr_rerun, ai_ocr_test; print('imports OK')"
```

## Manual / live test scenarios

These require the running Docker deployment (container name shown as
`casabot-filderbau-paperless`; adjust to your `COMPOSE_PROJECT`).

### 1. Re-run AI OCR on an existing document

```bash
docker exec -it casabot-filderbau-paperless \
  python3 /usr/src/paperless/scripts/ai_ocr_rerun.py <document_id>
```

Expect the log to end with `Document <id> updated successfully`.

### 2. Inspect OCR output without modifying the document

```bash
docker exec -e AI_OCR_DEBUG=true -it casabot-filderbau-paperless \
  python3 /usr/src/paperless/scripts/ai_ocr_rerun.py <document_id>
```

Expect `DEBUG MODE done — document NOT updated`.

### 3. Verify the transient-failure retry path

Temporarily point the script at an unreachable internal URL and confirm it
retries (with backoff) and, only after exhausting retries, exits non-zero:

```bash
docker exec -e AI_OCR_PAPERLESS_URL=http://no-such-host.invalid \
  -it casabot-filderbau-paperless \
  python3 /usr/src/paperless/scripts/ai_ocr_rerun.py <document_id>
```

Expect repeated `GET attempt n/N — ... Retrying in Ns...` lines, then a loud
failure. A single momentary DNS blip should instead recover on its own.

### 4. Confirm the internal-URL path removes the external dependency

With `AI_OCR_PAPERLESS_URL=http://webserver:8000` set in the compose env, a
normal consume should show `GET ... HTTP 200` and `PATCH ... HTTP 200` with no
external hostname involved.

### 5. Pre-flight skip fires on a known icon-sized document

Re-run AI OCR on a document that is an icon/thumbnail:

```bash
docker exec -it casabot-filderbau-paperless \
  python3 /usr/src/paperless/scripts/ai_ocr_rerun.py <icon_document_id>
```

Expected:
```
AI OCR [  0.0s]: Pre-flight skip — ... is 57x57 - smaller than the 100px OCR floor; no text to OCR; leaving Tesseract output intact
```
and **no** `/v1/ocr` request appears in the LiteLLM logs. Exit code 0.

### 6. Normal documents are unaffected

Re-run AI OCR on a regular scanned PDF; expect
`Pre-flight OK — ... is W x H - above the 100px OCR floor` followed by a normal
OCR run and PATCH.

### 7. Disable the pre-flight check

Set `AI_OCR_MIN_PAGE_PX=0` and `AI_OCR_MIN_FILE_BYTES=0` and re-run scenario 5.
Expected: the document is OCR-OCRed as before (no skip line).
