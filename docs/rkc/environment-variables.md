# RKC Environment Variables Reference

Complete reference of all environment variables introduced by RKC customizations. All are optional with sensible defaults.

## Security & Access Control

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `PAPERLESS_PDF_EDITOR_RESTRICT_TO_SUPERUSER` | Boolean | `false` | Restrict PDF editor to superusers only | [PDF Editor](pdf-editor-restriction.md) |

## UI Defaults

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `PAPERLESS_UI_THEME_COLOR` | String (hex) | `#17541f` | Default theme color | [UI Defaults](ui-defaults.md) |
| `PAPERLESS_UI_DARK_MODE_THUMB_INVERTED` | Boolean | `true` | Dark mode thumbnail inversion default | [UI Defaults](ui-defaults.md) |
| `PAPERLESS_UI_DEFAULT_LANGUAGE` | String | `de-de` | Default UI language | [UI Defaults](ui-defaults.md) |
| `PAPERLESS_SAVED_VIEWS_WARN_ON_UNSAVED_CHANGE_DEFAULT` | Boolean | `true` | Unsaved changes warning default | [UI Defaults](ui-defaults.md) |
| `PAPERLESS_SHOW_CUSTOM_FIELD_NAMES_IN_CARDS` | Boolean | `false` | Show field names in card views | [Custom Field Filters](custom-field-filters.md) |

## Debugging

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `PAPERLESS_DEBUG_SSO` | Boolean | `false` | Verbose SSO debug logging | [SSO Debug](sso-debug.md) |

## Mail System

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `PAPERLESS_MAIL_CORRESPONDENT_MATCHING_ALGORITHM` | Integer | `6` | Matching algorithm for mail-created correspondents | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_UID_FIELD` | String | `"Mail UID"` | Custom field name for IMAP UID | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_FROM_FIELD` | String | `"Mail From"` | Custom field name for sender email | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_SENDER_FIELD` | String | `"Mail Sender"` | Custom field name for sender display name | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_SUBJECT_FIELD` | String | `"Mail Subject"` | Custom field name for email subject | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_DATE_FIELD` | String | `"Mail Date"` | Custom field name for received date | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_SEND_SUCCESS_TAG_ID` | Integer | None | Tag ID to apply when email sends successfully | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_SEND_FAILURE_TAG_ID` | Integer | None | Tag ID to apply when email fails to send | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_SEND_ADD_NOTE` | Boolean | `false` | Attach system note on every send attempt | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_VERIFY_RECIPIENT` | String | `"dns"` | Recipient domain verification: `none`, `dns`, `dns+smtp` | [Mail System](mail-system.md) |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL` | String | `""` | URL to POST one outcome event per workflow mail (`mail_sent`/`mail_failed`/`mail_abandoned`); empty disables it | [Outcome Webhook](mail-outcome-webhook.md) |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN` | String | `""` | Token value sent in the outcome webhook auth header | [Outcome Webhook](mail-outcome-webhook.md) |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER` | String | `"Authorization"` | HTTP header name carrying the outcome webhook token | [Outcome Webhook](mail-outcome-webhook.md) |
| `PAPERLESS_MAIL_UID_FIELD_ID` | String | `""` | Custom field (pk or name) whose value is posted as `mail_uid`; empty omits the key | [Outcome Webhook](mail-outcome-webhook.md) |
| `PAPERLESS_MAIL_RETRY_MAX_ATTEMPTS` | Integer | `50` | Maximum retry attempts before abandoning a queued email | [Mail System](mail-system.md#16-email-send-queue-with-retry-v150) |
| `PAPERLESS_MAIL_RETRY_BASE_SECONDS` | Integer | `300` | Base retry interval in seconds (5 minutes) | [Mail System](mail-system.md#16-email-send-queue-with-retry-v150) |
| `PAPERLESS_MAIL_RETRY_MAX_SECONDS` | Integer | `86400` | Maximum retry interval cap in seconds (24 hours) | [Mail System](mail-system.md#16-email-send-queue-with-retry-v150) |
| `PAPERLESS_MAIL_QUEUE_CRON` | Cron | `*/5 * * * *` | How often the pending email queue is checked (set to `disable` to turn off) | [Mail System](mail-system.md#16-email-send-queue-with-retry-v150) |

## AI OCR

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `AI_OCR_ENABLED` | Boolean | `false` | Enable AI OCR post-consumption script | [AI OCR](ai-ocr.md) |
| `AI_OCR_URL` | String | — | LiteLLM proxy base URL (e.g. `http://litellm:4000`) | [AI OCR](ai-ocr.md) |
| `AI_OCR_KEY` | String | — | LiteLLM virtual API key | [AI OCR](ai-ocr.md) |
| `AI_OCR_MODEL` | String | `mistral-ocr-latest` | OCR model name as configured in LiteLLM | [AI OCR](ai-ocr.md) |
| `AI_OCR_TAG_ID` | Integer | None | Tag ID to apply to the document on successful OCR | [AI OCR](ai-ocr.md) |
| `AI_OCR_MAX_RETRIES` | Integer | `3` | Maximum retry attempts on transient failures (empty content, HTTP 429/5xx) | [AI OCR](ai-ocr.md) |
| `AI_OCR_RETRY_DELAY` | Integer | `5` | Base retry delay in seconds; doubles each attempt (5s → 10s → 20s) | [AI OCR](ai-ocr.md) |
| `AI_OCR_RASTERIZE` | String | `auto` | Rasterization mode: `auto`, `always`, or `never` | [AI OCR](ai-ocr.md) |
| `AI_OCR_FALLBACK_MODEL` | String | _(none)_ | Fallback OCR model for degraded output — garbage-loop or table-only blocks (e.g. `mistral-ocr-latest`) | [AI OCR](ai-ocr.md) |
| `AI_OCR_STATS_LOG` | String | _(none)_ | Path to JSON-lines stats log (e.g. `/logs/ai_ocr_stats.jsonl`) | [AI OCR](ai-ocr.md) |
| `AI_OCR_DEGRADATION_THRESHOLD` | Integer | `30` | Garbage percentage above which a retry (fallback model / rasterization) is triggered | [AI OCR](ai-ocr.md) |
| `AI_OCR_REPEAT_MIN` | Integer | `4` | Minimum repeat count for the repetition-loop garbage detector (catches interleaved `word`/`K` gibberish) | [AI OCR](ai-ocr.md) |
| `AI_OCR_QUALITY_MODEL` | String | _(none)_ | Cheap LLM model for quality scoring (disabled if empty) | [AI OCR](ai-ocr.md) |
| `AI_OCR_QUALITY_KEY` | String | _(none)_ | API key for quality model (falls back to `AI_OCR_KEY`) | [AI OCR](ai-ocr.md) |
| `AI_OCR_QUALITY_URL` | String | _(none)_ | LiteLLM URL for quality model (falls back to `AI_OCR_URL`) | [AI OCR](ai-ocr.md) |
| `AI_OCR_QUALITY_THRESHOLD` | Integer | `70` | Minimum quality score (0-100) to accept without rasterizing | [AI OCR](ai-ocr.md) |
| `AI_OCR_PAPERLESS_URL` | String | _(falls back to `PAPERLESS_URL`)_ | Internal paperless API base URL for the OCR tag GET / content PATCH (e.g. `http://webserver:8000`) | [AI OCR](ai-ocr.md) |
| `PAPERLESS_URL` | String | `http://localhost:8000` | Public paperless URL; fallback for `AI_OCR_PAPERLESS_URL` (also a core paperless-ngx setting) | [AI OCR](ai-ocr.md) |
| `PAPERLESS_API_TOKEN` | String | — | Paperless superuser API token for OCR script | [AI OCR](ai-ocr.md) |

> Note: `AI_OCR_PAPERLESS_URL` (or its `PAPERLESS_URL` fallback) and `PAPERLESS_API_TOKEN` are consumed by the AI OCR post-consumption script. `PAPERLESS_URL` is additionally a core paperless-ngx setting (CSRF/CORS/host, email links, OAuth callbacks) — prefer `AI_OCR_PAPERLESS_URL` for the script so it reaches the internal webserver directly.

## Document Processing

| Variable | Type | Default | Description | Details |
|----------|------|---------|-------------|---------|
| `PAPERLESS_CONSUMER_READD_DOCUMENTS` | Boolean | `false` | Enable duplicate document re-add | [Duplicate Re-Add](duplicate-readd.md) |
| `PAPERLESS_CONSUMER_READD_TAG_ID` | Integer | None | Tag ID to apply on re-add | [Duplicate Re-Add](duplicate-readd.md) |
| `PAPERLESS_CONSUMER_READD_ADD_NOTE` | Boolean | `true` | Add note with re-add context | [Duplicate Re-Add](duplicate-readd.md) |
| `PAPERLESS_CONSUMER_READD_RETRASH` | Boolean | `false` | Re-trash trashed documents after re-add | [Duplicate Re-Add](duplicate-readd.md) |

## Removed Variables

| Variable | Removed In | Replaced By |
|----------|-----------|-------------|
| `PAPERLESS_GLOBAL_VIEWS_ADMIN_USER_ID` | v1.0.11 | System-wide `ApplicationConfiguration` model — any superuser can reorder |
| `PAPERLESS_SOCIALACCOUNT_DEBUG` | v1.0.5 | Renamed to `PAPERLESS_DEBUG_SSO` |
