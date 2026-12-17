# Re-run OCR — re-running the post-consume script from the UI

The **Re-run OCR** action executes the configured `PAPERLESS_POST_CONSUME_SCRIPT`
for documents that already exist, without consuming them again. In this instance
that script is the AI OCR hook (`scripts/ai_ocr_post_consume.py`), so the action
replaces the stored content with fresh AI OCR output.

## Why it is a separate action

Upstream's **Reprocess** is not a hook replay. It re-parses the *original* file
with the current parser settings, regenerates the archive PDF and the
thumbnail and overwrites `content` — for an AI-OCR'd document that means plain
Tesseract text replaces the AI OCR text, and nothing puts it back.

Re-running the post-consume script is the cheap, targeted operation: the
archive, thumbnail, metadata, tags and permissions are left exactly as they are
and only the script runs. The two actions are therefore deliberately separate;
Reprocess is unchanged.

| | Reprocess | Re-run OCR |
|---|---|---|
| Runs | Parser (OCRmyPDF/Tesseract) on the original | `PAPERLESS_POST_CONSUME_SCRIPT` |
| Rewrites archive PDF | yes | no |
| Regenerates thumbnail | yes | no |
| Overwrites `content` | yes (parser output) | only if the script does |
| Works without archive | yes | yes (script receives `DOCUMENT_ARCHIVE_PATH=None`) |
| Async | one Celery task per document | one Celery task per document |

## Where to find it

- **Document detail → Actions → Re-run OCR** (right below *Reprocess*).
- **Documents list → Actions → Re-run OCR** for the current selection.

The entry is only rendered when a post-consume script is configured. The
backend reports that with `post_consume_script_configured` in the UiSettings
response, which the UI mirrors as `SETTINGS_KEYS.POST_CONSUME_SCRIPT_CONFIGURED`.

Both entries use the built-in `@if` control flow. The document-detail component
is standalone and does not import `NgIf`, so a legacy `*ngIf` never resolves
there and the element is never rendered.

Both entry points ask for confirmation first, because the script may replace
the document's content.

### Permissions

Same model as *Reprocess*: the user needs the global `change_document`
permission and owner/object-level permissions on every selected document.
Re-processing a document the user may not change is rejected with
`403 Insufficient permissions`.

## API

The action is a bulk-edit method, so it works for one or many documents:

```bash
curl -X POST https://paperless.example.com/api/documents/bulk_edit/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"documents": [19713], "method": "post_consume", "parameters": {}}'
```

`parameters` is unused and may be omitted. The call returns immediately with
`{"result": "OK"}`; the script runs in the Celery worker.

## Hook contract

The invocation (argument list and environment) is built in
`src/documents/post_consume.py` and shared with the consumption pipeline, so a
re-run is byte-for-byte the same call the consumer makes:

- 8 positional arguments: document id, public filename, source path,
  thumbnail path, download URL, thumbnail URL, correspondent, comma-separated
  tag names.
- `DOCUMENT_*` environment variables (`DOCUMENT_ID`, `DOCUMENT_TYPE`,
  `DOCUMENT_CREATED/MODIFIED/ADDED`, `DOCUMENT_FILE_NAME`,
  `DOCUMENT_SOURCE_PATH`, `DOCUMENT_ARCHIVE_PATH`, `DOCUMENT_THUMBNAIL_PATH`,
  `DOCUMENT_DOWNLOAD_URL`, `DOCUMENT_THUMBNAIL_URL`, `DOCUMENT_OWNER`,
  `DOCUMENT_CORRESPONDENT`, `DOCUMENT_TAGS`, `DOCUMENT_ORIGINAL_FILENAME`,
  `DOCUMENT_MIME_TYPE`) plus `TASK_ID`.

The worker logs the script path, its stdout/stderr and its exit code. A missing
script is logged and the task is marked failed; a non-zero exit code is logged
and re-raised so the Celery task shows as failure.

## Implementation

| File | Role |
|---|---|
| `src/documents/post_consume.py` | argv/env builders + `run_post_consume_script()` (`PostConsumeScriptNotFound` / `PostConsumeScriptFailed`) |
| `src/documents/consumer.py` | `ConsumerPlugin.run_post_consume_script` delegates to the shared runner, keeping its `ConsumerStatusShortMessage` codes |
| `src/documents/tasks.py` | `run_post_consume_script_for_document(document_id)` Celery task |
| `src/documents/bulk_edit.py` | `post_consume(doc_ids)` bulk-editor method |
| `src/documents/serialisers.py` | `post_consume` entry in `BulkEditSerializer` |
| `src/documents/views.py` | `post_consume_script_configured` in the UiSettings response |
| `src-ui/.../document-detail.component.*` | single-document action |
| `src-ui/.../document-list/bulk-editor/*` | multi-document action |

## Limits

- Every selected document becomes its own Celery task; a large selection will
  hit the AI OCR provider concurrently (Celery worker concurrency is the only
  throttle). Prefer modest selections for AI OCR.
- The task does not report websocket progress; failures are visible in the
  worker log and in the task result.
- `DOCUMENT_ARCHIVE_PATH` is the literal string `None` for documents without an
  archive (same as during consumption); the AI OCR script falls back to the
  source file in that case.

## Relationship to `ai_ocr_rerun.py`

`scripts/ai_ocr_rerun.py` remains the CLI route for the same job: it downloads
the archived PDF through the Document API into a temporary file and runs the AI
OCR script on it, which also works for debugging (`AI_OCR_DEBUG=true`) and does
not require a Celery worker. The **Re-run OCR** action is the UI route for
day-to-day use and for any configured post-consume script, not only AI OCR.
