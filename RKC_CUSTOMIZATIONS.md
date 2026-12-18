# RKC Customizations Documentation

This document provides a high-level inventory of all RKC customizations made to the Paperless-ngx project. Implementation details for each feature area are in [`docs/rkc/`](docs/rkc/).

All customizations are marked with `RKC:` comments throughout the codebase for easy identification. Blocks end with `# /end RKC edit` (Python), `// /end RKC edit` (TypeScript), or `<!-- /end RKC edit -->` (HTML).

## Customization Protocol

Every RKC customization must follow these conventions to ensure we can cleanly re-apply our changes after pulling upstream updates from Paperless-ngx.

### 1. Code Markers

Every code change **must** be enclosed in opening and closing RKC comments. The opening comment describes **what** the change achieves (not what it fixes). The closing comment marks the end of the block.

```python
# RKC: Ensure correspondents created from mail rules use the configured matching algorithm
correspondent, created = Correspondent.objects.get_or_create(...)
# /end RKC edit
```
```typescript
// RKC: Provide global saved views sort order for consistent sidebar display
get globalViewsSortOrder(): number[] { ... }
// /end RKC edit
```
```html
<!-- RKC: Filter button for custom field values across all data types -->
<button (click)="filterByCustomField(fieldInstance)">...</button>
<!-- /end RKC edit -->
```

### 2. Documentation Structure

Each customization is documented at **two levels**:

- **`RKC_CUSTOMIZATIONS.md`** (this file): Brief overview — what the feature does, which env vars it uses, and a link to the detail doc. One paragraph per feature, no code snippets.
- **`docs/rkc/<topic>.md`**: Full implementation details — env vars, behavior, code snippets, files modified, security model, use cases. Grouped by feature area, not by individual version. This is the reference for re-implementing the customization after an upstream merge conflict.

Every new customization or enhancement gets a **version number** in the Version History section. When a customization spans multiple versions (e.g., the mail system evolved from v1.0.12 through v1.1.0), the detail doc tracks the full evolution.

### 3. Bug Fixes vs. Features

When fixing a bug **within an RKC customization**, treat it as feature completion — not as a separate bug fix. Update the existing customization's documentation and code comments to describe the **correct behavior**, not the history of what was broken. Use language like "ensures X" or "prevents Y" rather than "fixes bug where Z". The git log is the only place that records what changed and why.

Bug fixes only get their own version entry when they address **upstream Paperless-ngx bugs** (e.g., webhook hostname validation, dashboard race condition). These are documented in [`docs/rkc/bug-fixes.md`](docs/rkc/bug-fixes.md).

---

## Table of Contents

1. [Customization Protocol](#customization-protocol)
2. [Customizations At A Glance](#customizations-at-a-glance)
3. [Quick Start & Deployment](#quick-start--deployment)
4. [Environment Variables](#environment-variables)
5. [Version History](#version-history)
6. [Maintenance Notes](#maintenance-notes)
7. [Detailed Documentation Reference](#detailed-documentation-reference)

---

## Customizations At A Glance

### Security & Access Control

**PDF Editor Superuser Restriction** — Optionally restrict PDF editing to superusers only, preventing accidental modifications by regular users. Disabled by default; when enabled, superusers can edit ANY document's PDF regardless of ownership. Defense in depth with both backend validation and frontend hiding.
→ [Details](docs/rkc/pdf-editor-restriction.md)

### Collaborative Features

**Global Saved Views** — Organization-wide saved views visible to all users by setting `owner_id = NULL`. Includes a full management UI for superusers (Settings > Saved Views), toggle switches for personal ↔ global conversion, drag-drop reordering in sidebar and dashboard, and system-wide ordering stored in `ApplicationConfiguration`. Angular signal-based reactivity ensures reliable dashboard loading.
→ [Details](docs/rkc/global-saved-views.md)

### UI Customization Defaults

**Theme Color, Language & Appearance Defaults** — Set organization-wide defaults for theme color, dark mode thumbnail inversion, UI language, and unsaved changes warnings via environment variables. All work as fallbacks without overriding existing user preferences. Also adds 4 date+time format options, lets card views respect the user's date format setting, and makes the document detail Notes and History tabs always show the full date and time instead of relative approximations.
→ [Details](docs/rkc/ui-defaults.md)

### Application Branding

**Topbar Brand, Title & SVG Logo Uploads** — The top navigation bar shows the logo uploaded in Configuration → General, repainted in the theme palette: an uploaded SVG is fetched, rebuilt from a whitelist of safe SVG shapes and painted so the first shape takes the topbar's contrast text colour and every shape after it the theme colour. With no logo configured, a built-in CasaDesk mark is painted the same way (disc = contrast text colour, glyph = theme colour), so the mark stays readable on any configured navbar colour and follows a theme colour change live. The browser favicon is the same mark inverted (theme-colour disc, contrast glyph), generated at runtime from the theme colour as an SVG data URL so it can never go stale, with regenerated `favicon.ico`/`apple-touch-icon.png` as the pre-boot, login-page and PWA fallback. The application title sits next to it as a single line filling the brand height; the "by Paperless-ngx" byline is gone from the topbar and the login page. SVG logo uploads accept real-world files carrying camelCase attributes (`viewBox`, `preserveAspectRatio`, `gradientTransform`) and namespaced `xlink:href` references, while still rejecting scripts, event handlers and `javascript:` URIs.
→ [Details](docs/rkc/app-branding.md)

### Mail System

**Universal SMTP & Microsoft Graph API Integration** — Complete mail system overhaul providing:
- **Universal SMTP sending** for all account types (OAuth2 XOAUTH2 + traditional)
- **Microsoft Graph API** for Outlook accounts (bypasses M365 Security Defaults blocking SMTP)
- **Multi-mailbox** access via delegated permissions using a single OAuth app
- **App-only send mode** (`PAPERLESS_OUTLOOK_OAUTH_USE_APP_SEND`) — Graph API sends via `client_credentials` token, enabling sending from any licensed personal mailbox without per-user Exchange delegation
- **Connection pooling** via Celery Beat to eliminate OAuth2 authentication storms
- **Smart correspondent matching** using RFC 5322 format with email-based three-tier matching
- **Email metadata capture** into custom fields (UID, From, Sender, Subject, Date)
- **Email Date: header as document created date** — attachments and .eml files get their `created` date set from the email's `Date:` header instead of OCR text or today's date
- **"Process all mails"** action for read+unread without modifying mail state
- **Processed mail UI** with server-side filtering, error modals, Mail UID column, select-all-in-database, pagination fix
- **Correspondent matching algorithm** consistency between mail-created and UI-created correspondents
- **Mail send webhook** — every outgoing email (workflow and manual) POSTs a full JSON payload (all fields + base64 attachments) to a configurable endpoint; outcome appended as a second line in the send note
- **Email send queue with retry** (`PendingEmail`) — failed outgoing emails are queued and retried with exponential backoff (5min→24h, up to 50 attempts over ~5 days); templates re-rendered with fresh document context on each retry; inline retry (2s/4s) catches transient blips before queueing; admin UI dialog on Mail Settings page for viewing/managing the queue
- **Mail outcome webhook** — one small status-shaped event per workflow mail: `mail_sent`, `mail_failed` or `mail_abandoned`, carrying `document_id` (the correlation key), `recipients`, `subject`, optional `mail_uid` from a custom field, `sent_at`, `error` and `attempts`. Fired after the success/failure tag decision, one retry with a 10 s timeout, result appended to the send note. Lets a consumer that triggered the mail be event-driven instead of polling the document for the tag.

→ [Details](docs/rkc/mail-system.md) | [Outcome Webhook](docs/rkc/mail-outcome-webhook.md) | [MS365 OAuth Setup](MS365_OAUTH_SETUP.md)

### Document Processing

**AI OCR via Post-Consumption Script** — Replaces Tesseract OCR output with higher-quality text from an AI OCR provider (Mistral OCR, Azure Document Intelligence, or any LiteLLM-compatible OCR model) without modifying the paperless-ngx source code. Implemented as a `PAPERLESS_POST_CONSUME_SCRIPT` hook — zero changes to paperless-ngx itself. Sends the archived PDF as a base64 data URL to LiteLLM's `/v1/ocr` endpoint (native endpoint, not the Mistral pass-through, so cost tracking works). The `content` field is overwritten via `PATCH /api/documents/{id}/`; the search index auto-updates. Processes all document types including email documents (`message/rfc822`) — the Gotenberg-generated archive PDF is sent through the same OCR pipeline as any other document, producing high-quality text extraction where Tesseract alone often fails. Includes automatic retry with exponential backoff (configurable via `AI_OCR_MAX_RETRIES` / `AI_OCR_RETRY_DELAY`) for transient failures and empty responses. OCR quality detection with rasterization fallback for degraded output. Icon-sized images are skipped up front via a geometry pre-flight check (they are still stored as documents, just not AI-OCRed). Disabled by default via `AI_OCR_ENABLED`.
→ [Details](docs/rkc/ai-ocr.md)

**Re-run OCR (post-consume script) on existing documents** — A **Re-run OCR** action in the document-detail Actions dropdown and in the document-list bulk Actions dropdown (directly below *Reprocess*) executes the configured `PAPERLESS_POST_CONSUME_SCRIPT` for already-consumed documents. The hook contract is shared with the consumption pipeline (`src/documents/post_consume.py`), so the script receives the identical argument list and `DOCUMENT_*` environment as during a normal consumption; the archive PDF, thumbnail, metadata, tags and permissions are left untouched. Implemented as the `post_consume` bulk-edit method (`POST /api/documents/bulk_edit/`), one Celery task per document, with the same permission model as *Reprocess*. The action is hidden when no post-consume script is configured (`post_consume_script_configured` in the UiSettings response). Reprocess keeps its upstream behaviour — it rebuilds the archive with the parser and does not run the hook.
→ [Details](docs/rkc/post-consume-rerun.md)

**Duplicate Document Re-Add** — When a duplicate is detected during consumption, the existing document's `added` date is reset so it surfaces in the inbox again. Uses two-tier deduplication: MD5 checksum for binary-identical files (PDFs, images) and Mail UID custom field lookup for EML documents whose byte representation varies across fetches. Supports optional tagging, informational notes with source context (mail metadata or source type), and trashed document handling (restore-readd-optionally-retrash). Disabled by default.
→ [Details](docs/rkc/duplicate-readd.md)

### Workflow Enhancements

**Dynamic Workflow Email Templates** — Jinja2 templating for all 6 email fields (subject, body, to, from, cc, bcc) with custom field value placeholders. Includes HTML auto-detection, email validation with error tagging, and a fix for the upstream bug where `to` wasn't templated. New model fields: `from_address`, `cc`, `bcc`, `error_tag`. Templates referencing custom fields that are not yet set when the workflow fires log a warning and skip the send instead of propagating an HTTP 500.
→ [Details](docs/rkc/workflow-email.md)

**Workflow Configuration Warnings** — The workflow editor lints the configuration being edited. A workflow with an email or webhook action and no *Does not have these tags* filter is flagged as able to fire more than once for the same document; an email workflow while no outcome webhook is configured is flagged as hiding its mail outcome. The rules live in one server-side helper (`documents/workflow_lint.py`) that returns stable codes (`can_fire_repeatedly`, `no_outcome_webhook`); the API exposes them as a read-only `warnings` field and the editor renders them inline next to the trigger/filter block. Warnings are advisory — they never block `POST`/`PATCH` and existing configurations keep working. `no_outcome_webhook` stays silent while `MAIL_OUTCOME_WEBHOOK_URL` is not defined in the settings.
→ [Details](docs/rkc/workflow-email.md)

**Explicit Workflow Action Order** — Every workflow action carries an `order` (`WorkflowAction.Meta.ordering = ("order", "pk")`), so the sequence the workflow dialog shows is the sequence `run_workflows()` executes; ties fall back to creation order and an existing installation keeps its effective order through a primary-key backfill. The order is editable per action in the dialog (with drag-and-drop renumbering the fields) and through the API. Tags of a run are still collected during the action loop and written once with `document.tags.set()` afterwards, so the order decides when the email and webhook side effects happen, never when tags are written.
→ [Details](docs/rkc/workflow-actions.md)

### Custom Field Enhancements

**Custom Field Filter Buttons** — Quick filter buttons for custom field values on document detail page and card views. Works with all 10 field data types including null/empty values. Card views optionally show "FieldName: Value" format via environment variable.
→ [Details](docs/rkc/custom-field-filters.md)

### Configuration Management

**Instance-to-Instance Configuration Export/Import** — Two management commands (`config_exporter`, `config_importer`) move the complete configuration (groups with their Django permissions, correspondents, tags, document types, storage paths, custom fields, saved views, workflows, mail accounts/rules, all UI Settings including default permissions, and the whole ApplicationConfiguration) between instances without documents. Users and SSO apps/tokens are excluded (per-instance) — group membership is not transferred, but groups themselves are imported; ownership and user references are remapped by username with graceful fallback. The importer is idempotent and safe on both empty and populated instances: records are matched by name (or field signature) and updated in place, with full PK remapping of foreign keys, many-to-many relations and embedded ids (filter-rule values, custom-field queries). Imported workflows and mail rules arrive **disabled** so they cannot fire or fetch mail before review (`--keep-enabled` preserves the exported state). Exported ids are **reused for newly created rows** (sequences realigned afterwards) so id-based tooling (`AI_OCR_TAG_ID` and friends) keeps working; disable with `--no-preserve-ids`. `--clear` wipes the target's existing configuration first (ORM-based, same transaction) when a clean match — including original ids — is wanted. Supports `--passphrase` encryption of mail secrets, `--dry-run`, `--owner` and `--ui-settings-user`.
→ [Details](docs/rkc/config-export-import.md)

**Reset to the Default Configuration** — The `config_init` management command resets an instance to the configuration bundle shipped in `src/documents/config_exchange/defaults/default-config.zip`: the current groups, correspondents, tags, document types, storage paths, custom fields, saved views, workflows, mail accounts/rules and the `ApplicationConfiguration` singleton are deleted and replaced by the bundle's records in one transaction, while documents, users and their UI settings are untouched. It is the reviewed `--clear` import path, so workflows and mail rules keep the enabled state recorded in the bundle (force them off with `--disable-automations`), bundle ids are reused so id-based tooling keeps working, tags are detached from documents and groups arrive without members. Interactive confirmation (`reset`) unless `--no-input`; supports `--dry-run`, `--source`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids` and `--no-progress-bar`.
→ [Details](docs/rkc/config-export-import.md)

### Troubleshooting & Debugging

**SSO Debug Logging** — Verbose django-allauth debug logging via `PAPERLESS_DEBUG_SSO` without full DEBUG mode. Includes automatic UiSettings creation for new SSO users (post_save signal) to prevent login errors.
→ [Details](docs/rkc/sso-debug.md)

### Bug Fixes

- **Webhook Docker Hostname Fix** — Fixes upstream bug where workflow webhooks targeting Docker internal hostnames are blocked even when `PAPERLESS_WEBHOOKS_ALLOW_INTERNAL_REQUESTS` is `true`
- **Dashboard Race Condition** — Signal-based reactivity fix for empty dashboard on direct URL access
- **Card Views Date Format** — Card views now respect user's date format preference
- **Processed Mail Pagination** — Fixed pagination showing only one page regardless of total count
- **Bootstrap Tooltip Dark Mode** — Fixed unreadable tooltips in dark mode
- **SSO UiSettings Auto-Creation** — Prevents login errors for new SSO users
- **OCRmyPDF Text Degradation Fallback** — PDFs with corrupted internal streams cause Ghostscript to mangle the text layer during PDF/A conversion (font substitution, garbled text). The parser now compares post-OCR text against the original; if >50% of text was lost, it falls back to the original text while preserving the archive PDF for downstream features

- **Malformed Email `From` Header** — Emails whose `From` display name
  has unquoted square brackets (`E-Rechnung [Schaal & Mueller] <...>`) are no
  longer rejected with `Missing 'from'`; the sender is recovered from `Sender`
  / `Reply-To` / `Return-Path` or a tolerant regex

→ [Details](docs/rkc/bug-fixes.md)

---

## Quick Start & Deployment

### Setting Environment Variables

All RKC environment variables are optional with sensible defaults. Add to your deployment:

**Docker Compose** (`docker-compose.yml` or `.env`):
```yaml
services:
  webserver:
    environment:
      PAPERLESS_UI_THEME_COLOR: "#2563eb"
      PAPERLESS_UI_DEFAULT_LANGUAGE: "de-de"
      PAPERLESS_CONSUMER_READD_DOCUMENTS: "true"
```

**Bare Metal** (export or systemd):
```bash
export PAPERLESS_UI_THEME_COLOR="#2563eb"
export PAPERLESS_UI_DEFAULT_LANGUAGE="de-de"
```

### Applying Changes

- **Environment variables**: Restart the container/service — no rebuild needed
- **Code modifications**: Rebuild frontend (`cd src-ui && npm run build`), collect static files, restart backend
- **User preferences**: Existing user preferences are never overridden by env var defaults

### Rebuilding Frontend

```bash
# Docker
docker compose build

# Bare Metal
cd src-ui && npm install && npm run build && cd ..
python3 manage.py collectstatic --clear --no-input

# Development
cd src-ui && npm run start  # http://localhost:4200
```

---

## Environment Variables

Complete reference with types and defaults. → [Full details](docs/rkc/environment-variables.md)

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `PAPERLESS_PDF_EDITOR_RESTRICT_TO_SUPERUSER` | Bool | `false` | Restrict PDF editor to superusers |
| `PAPERLESS_UI_THEME_COLOR` | String | `#17541f` | Default theme color |
| `PAPERLESS_UI_DARK_MODE_THUMB_INVERTED` | Bool | `true` | Dark mode thumbnail inversion |
| `PAPERLESS_UI_DEFAULT_LANGUAGE` | String | `de-de` | Default UI language |
| `PAPERLESS_SAVED_VIEWS_WARN_ON_UNSAVED_CHANGE_DEFAULT` | Bool | `true` | Unsaved changes warning |
| `PAPERLESS_SHOW_CUSTOM_FIELD_NAMES_IN_CARDS` | Bool | `false` | Field names in card views |
| `PAPERLESS_DEBUG_SSO` | Bool | `false` | SSO debug logging |
| `PAPERLESS_SOCIALACCOUNT_LOGIN_ON_GET` | Bool | `true` | Allow GET to initiate OIDC login directly (skip allauth "Continue" page) |
| `PAPERLESS_MAIL_CORRESPONDENT_MATCHING_ALGORITHM` | Int | `6` | Mail correspondent matching |
| `PAPERLESS_MAIL_UID_FIELD` | String | `"Mail UID"` | Mail UID custom field name |
| `PAPERLESS_MAIL_FROM_FIELD` | String | `"Mail From"` | Mail From custom field name |
| `PAPERLESS_MAIL_SENDER_FIELD` | String | `"Mail Sender"` | Mail Sender custom field name |
| `PAPERLESS_MAIL_SUBJECT_FIELD` | String | `"Mail Subject"` | Mail Subject custom field name |
| `PAPERLESS_MAIL_DATE_FIELD` | String | `"Mail Date"` | Mail Date custom field name |
| `PAPERLESS_OUTLOOK_OAUTH_USE_APP_SEND` | Bool | `false` | Use app-only (client_credentials) Graph API send mode for personal mailboxes |
| `PAPERLESS_OUTLOOK_OAUTH_TENANT_ID` | String | — | Azure AD tenant ID required for app-only send mode |
| `AI_OCR_ENABLED` | Bool | `false` | Enable AI OCR post-consume replacement |
| `AI_OCR_URL` | String | — | LiteLLM proxy base URL |
| `AI_OCR_KEY` | String | — | LiteLLM virtual API key |
| `AI_OCR_MODEL` | String | `mistral-ocr-latest` | OCR model name |
| `AI_OCR_TAG_ID` | Int | None | Tag ID to apply on successful AI OCR |
| `AI_OCR_MAX_RETRIES` | Int | `3` | Max retries on transient failures (OCR + paperless API calls: empty content, DNS/connection errors, HTTP 429/5xx) |
| `AI_OCR_EMPTY_RETRIES` | Int | `AI_OCR_MAX_RETRIES` | Cap on retries triggered specifically by empty OCR content |
| `AI_OCR_RETRY_DELAY` | Int | `5` | Base retry delay in seconds; doubles each attempt |
| `AI_OCR_RASTERIZE` | String | `auto` | Rasterization mode: `auto`, `always`, or `never` |
| `AI_OCR_DEGRADATION_THRESHOLD` | Int | `30` | Garbage-line percentage above which a fallback/rasterized retry triggers |
| `AI_OCR_REPEAT_MIN` | Int | `4` | Minimum repeat count for the repetition-loop garbage detector |
| `AI_OCR_FALLBACK_MODEL` | String | — | Fallback OCR model for degraded output |
| `AI_OCR_STATS_LOG` | String | — | Path to JSON-lines stats log |
| `AI_OCR_QUALITY_MODEL` | String | — | Cheap LLM model for quality scoring (disabled if empty) |
| `AI_OCR_QUALITY_KEY` | String | — | API key for the quality model (falls back to `AI_OCR_KEY`) |
| `AI_OCR_QUALITY_URL` | String | — | LiteLLM URL for quality model (falls back to `AI_OCR_URL`) |
| `AI_OCR_QUALITY_THRESHOLD` | Int | `70` | Minimum quality score (0-100) to accept without rasterizing |
| `AI_OCR_PAPERLESS_URL` | String | — | Internal paperless API URL for the OCR tag GET / content PATCH (falls back to `PAPERLESS_URL`) |
| `AI_OCR_MIN_PAGE_PX` | Int | `100` | Skip AI OCR when the smaller page/image dimension is below this many pixels |
| `AI_OCR_MIN_FILE_BYTES` | Int | `2048` | Size-only fallback for images when geometry cannot be probed |
| `PAPERLESS_API_TOKEN` | String | — | Paperless API token for AI OCR script |
| `PAPERLESS_CONSUMER_READD_DOCUMENTS` | Bool | `false` | Enable duplicate re-add |
| `PAPERLESS_CONSUMER_READD_TAG_ID` | Int | None | Tag ID for re-added documents |
| `PAPERLESS_CONSUMER_READD_ADD_NOTE` | Bool | `true` | Add note on re-add |
| `PAPERLESS_CONSUMER_READD_RETRASH` | Bool | `false` | Re-trash after re-add |
| `PAPERLESS_MAIL_SEND_SUCCESS_TAG_ID` | Int | None | Tag ID to apply when workflow email sends successfully |
| `PAPERLESS_MAIL_SEND_FAILURE_TAG_ID` | Int | None | Tag ID to apply when workflow email fails to send |
| `PAPERLESS_MAIL_SEND_ADD_NOTE` | Bool | `false` | Attach a system note on every send attempt |
| `PAPERLESS_MAIL_VERIFY_RECIPIENT` | String | `"dns"` | Recipient domain verification for workflow emails (`none`/`dns`/`dns+smtp`) |
| `PAPERLESS_MAIL_TO_FIELD` | String | `""` | CF name to pre-fill the To field in the manual send dialog |
| `PAPERLESS_MAIL_CC_FIELD` | String | `""` | CF name to pre-fill the CC field in the manual send dialog |
| `PAPERLESS_MAIL_BCC_FIELD` | String | `""` | CF name to pre-fill the BCC field in the manual send dialog |
| `PAPERLESS_MAIL_BODY_FIELD` | String | `""` | CF name to pre-fill the message body in the manual send dialog |
| `PAPERLESS_MAIL_SEND_WEBHOOK_URL` | String | `""` | URL to POST full email payload to after every successful send |
| `PAPERLESS_MAIL_SEND_WEBHOOK_TOKEN` | String | `""` | Token value sent in the webhook auth header |
| `PAPERLESS_MAIL_SEND_WEBHOOK_TOKEN_HEADER` | String | `"Authorization"` | HTTP header name used to carry the webhook token |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL` | String | `""` | URL to POST one outcome event per workflow mail (`mail_sent`/`mail_failed`/`mail_abandoned`) |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN` | String | `""` | Token value sent in the outcome webhook auth header |
| `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER` | String | `"Authorization"` | HTTP header name used to carry the outcome webhook token |
| `PAPERLESS_MAIL_UID_FIELD_ID` | String | `""` | Custom field (pk or name) posted as `mail_uid` in outcome events |
| `PAPERLESS_MAIL_RETRY_MAX_ATTEMPTS` | Int | `50` | Maximum retry attempts before abandoning a queued email |
| `PAPERLESS_MAIL_RETRY_BASE_SECONDS` | Int | `300` | Base retry interval in seconds (5 minutes) |
| `PAPERLESS_MAIL_RETRY_MAX_SECONDS` | Int | `86400` | Maximum retry interval cap in seconds (24 hours) |
| `PAPERLESS_MAIL_QUEUE_CRON` | Cron | `*/5 * * * *` | How often the pending email queue is checked (default every 5 min) |


---

## Version History

- **v1.7.10** — Mail outcome webhook: Paperless is the mailer, so only Paperless
  knows whether a mail went out. Alongside the existing content mirror
  (`PAPERLESS_MAIL_SEND_WEBHOOK_URL`) a second, status-shaped webhook
  (`PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL`) posts exactly one small event per
  workflow mail — `mail_sent`, `mail_failed` (`error` = the reason) or
  `mail_abandoned` (`error` + `attempts`) — so a consumer that triggered the
  mail can be event-driven instead of polling the document for the
  success/failure tag. `document_id` is the correlation key, `recipients` and
  `subject` describe the mail, `sent_at` is the same timestamp the send note
  carries, and `mail_uid` is included when `PAPERLESS_MAIL_UID_FIELD_ID` names
  the custom field that holds the caller's mail id — otherwise the key is
  omitted. Fired after the tag decision and before the note write (queued
  retries included), one attempt plus one immediate retry at a 10 s timeout, a
  non-2xx counts as a failure, and the result is appended to the send note as
  an `Outcome webhook → …` line. A failed delivery only logs a warning; it never
  changes the mail outcome. Empty URL leaves behaviour untouched. New module
  `src/documents/mail_outcome.py`; documented in
  `docs/rkc/mail-outcome-webhook.md`.
- **v1.7.9** — Explicit workflow action order: `WorkflowAction.order`
  (`PositiveIntegerField`, default 0) with `Meta.ordering = ("order", "pk")`,
  so `run_workflows()` executes the sequence the workflow dialog shows instead of
  the arbitrary primary-key order — deleting and re-adding an action keeps its
  visible position. The migration numbers every existing action `0..n-1` within
  its workflow by primary key, so current instances behave identically. `order`
  is exposed on `WorkflowActionSerializer` (single action and nested workflow
  payloads), editable per action in the workflow dialog, and drag-and-drop now
  renumbers the order fields instead of re-creating the actions. Tag assignment
  and removal still collect ids and write them once after the action loop, so
  ordering changes when email/webhook side effects happen, not which tags end up
  on the document. Detail: `docs/rkc/workflow-actions.md`.
- **v1.7.8** — Workflow lint warnings: the workflow editor shows the configuration
  problems that produce duplicate mails, instead of leaving them to be discovered
  after the fact. `documents/workflow_lint.py` returns stable codes —
  `can_fire_repeatedly` (an email or webhook action exists and at least one
  trigger sets no `filter_has_not_tags`, so the workflow can re-fire on the
  document it modified) and `no_outcome_webhook` (an email action exists while
  `MAIL_OUTCOME_WEBHOOK_URL` is empty, so the send result is only visible in the
  document) — as a read-only `warnings` field of `WorkflowSerializer`, with
  `triggers__filter_has_not_tags` prefetched on the viewset. The
  `pngx-workflow-lint` component renders them inline in the editor's Triggers
  section, translated from the locale files. Warnings never block a save; the
  second rule is evaluated whenever the outcome webhook setting exists.
- **v1.7.7** — Reset to the default configuration: new `config_init` management
  command (registered in Docker) applies the bundle shipped in
  `src/documents/config_exchange/defaults/default-config.zip` through the
  existing `config_importer --clear` engine — the instance's configuration is
  deleted and replaced in one transaction while documents, users and their
  `UiSettings` stay untouched. Workflows and mail rules keep the enabled state
  recorded in the reviewed bundle (`--disable-automations` forces them off), ids
  are reused so id-based tooling keeps working, and a typed confirmation guards
  the wipe unless `--no-input` is given. New module
  `documents/config_exchange/default_bundle.py`; bundle format and regeneration
  documented in `docs/rkc/config-export-import.md`.
- **v1.7.6** — Re-run OCR: a new **Re-run OCR** action in the document-detail
  Actions dropdown and in the document-list bulk Actions dropdown (directly below
  *Reprocess*) executes the configured `PAPERLESS_POST_CONSUME_SCRIPT` for
  existing documents. The hook invocation (8 positional arguments + `DOCUMENT_*`
  environment) is extracted into `src/documents/post_consume.py` and shared with
  the consumption pipeline, so a re-run matches a normal consumption exactly;
  the archive file, thumbnail, metadata, tags and permissions are left untouched.
  Exposed as the `post_consume` bulk-edit method (`POST /api/documents/bulk_edit/`),
  one Celery task per document (`run_post_consume_script_for_document`), same
  permission model as *Reprocess*. The action is hidden when no post-consume
  script is configured (`post_consume_script_configured` in the UiSettings
  response). Both detail-page dropdown entries now use `@if` control flow: the
  standalone document-detail component does not import `NgIf`, so the legacy
  `*ngIf` used by the PDF Editor entry never resolved and the element was never
  rendered. *Reprocess* is unchanged: it rebuilds the archive with the parser and
  does not run the hook.
- **v1.7.5** — Application branding: the topbar brand logo is now `pngx-brand-logo`, painted
  from one theme palette (`--brand-backdrop` = the topbar's contrast text colour,
  `--brand-ink` = the theme colour). An uploaded SVG is fetched and rebuilt from a whitelist
  of safe shapes — scripts, event handlers, `href`, `foreignObject`, gradients and
  `<use>` references are dropped — then painted in document order: first shape = backdrop,
  every shape after it = ink; non-SVG uploads and SVGs that cannot be re-rendered are shown
  as uploaded. With no logo configured a built-in CasaDesk mark is painted the same way. The
  application title is a single line that fills the brand height. The "by Paperless-ngx"
  byline is removed from the topbar and the login page (`base.html` + `base.css`); brand
  padding drops to `py-2` (slim mode `0.3rem`) so the larger logo keeps the 56px navbar. SVG
  logo uploads now pass validation for real-world files: `reject_dangerous_svg` matched its
  camelCase whitelist against lowercased names and therefore rejected every
  `viewBox`/`preserveAspectRatio` SVG; matching is now case-insensitive and namespaced
  `xlink:href` attributes are normalised, with scripts, event handlers and `javascript:` URIs
  still rejected. The browser favicon is the same mark inverted — theme-colour disc, contrast
  glyph — generated from `casadesk-mark.ts` as an SVG data URL whenever the theme colour is
  applied, with regenerated multi-size `favicon.ico` and a 180×180 `apple-touch-icon.png` (and
  matching `manifest.webmanifest` icons) requested with a `?v=` cache-buster for the pre-boot
  page, the login page and install icons. New `pngx-brand-logo` component,
  `themedSvgMarkup()` helper (`src-ui/src/app/utils/svg-theme.ts`), `casadesk-mark.ts` and the
  shared `appLogoUrl()` helper.
- **v1.7.4** — Absolute date+time in the document detail view: the **Notes** tab footer
  and the **History** tab render the full date and time of an entry
  (`customDate:'longDate'` + `customDate:'shortTime'`) instead of relative
  approximations ("Just now", "Last week", …) or a date-only value. Both parts follow the
  *Date display* locale, are independent of the *Date format* preference, and render as
  `2026-12-15 15:50` under `iso-8601` (new `shortTime` → `HH:mm` mapping in
  `FORMAT_TO_ISO_FORMAT`).
- **v1.7.3** — Tolerant .eml parsing: emails whose `From` header carries
  an unquoted display name with square brackets (e.g.
  `E-Rechnung [Schaal & Mueller] <e-rechnung@schaal-mueller.de>`) were rejected
  with `Missing 'from'` because `email.utils.getaddresses()` returns nothing
  for that shape. The parser now falls back to `Sender` / `Reply-To` /
  `Return-Path` and a tolerant regex, synthesizing the sender so the mail
  consumes. New module `src/paperless_mail/eml_parsing.py`.
- **v1.7.2** — AI OCR pre-flight skip for non-text inputs: before any OCR request the post-consume script probes the input geometry (ImageMagick `identify` for images, poppler `pdfinfo` for PDFs) and skips documents whose smaller dimension is below `AI_OCR_MIN_PAGE_PX` (default 100) — e.g. icon-sized `.png` files that paperless wraps into a PDF archive. Such documents are still consumed and stored; only the AI OCR step is skipped, avoiding wasted API calls and the empty-content retry loop that held up consumption. Fails open when geometry cannot be probed. New env vars: `AI_OCR_MIN_PAGE_PX`, `AI_OCR_MIN_FILE_BYTES`, `AI_OCR_EMPTY_RETRIES`. New module `scripts/ai_ocr_preflight.py`.
- **v1.7.1** — AI OCR transient-failure hardening: the paperless API tag `GET` and content `PATCH` now retry with exponential backoff (reusing `AI_OCR_MAX_RETRIES` / `AI_OCR_RETRY_DELAY`), so a momentary DNS/connection hiccup no longer fails an entire document consumption. New `AI_OCR_PAPERLESS_URL` env var lets the script call the internal webserver URL (`http://webserver:8000`) instead of the public domain, removing the external-DNS dependency. Persistent failures still exit non-zero (loud fail). Shared retry helper in `scripts/ai_ocr_http.py`.
- **v1.7.0** — Instance-to-instance configuration export/import: `config_exporter` and `config_importer` management commands (registered in Docker) backed by `documents/config_exchange/`. Exports all configuration except documents; excludes users and SSO as per-instance, but imports groups with their Django permissions (members excluded). Idempotent natural-key/signature merge with full PK remapping; exported ids are reused for newly created rows (sequences realigned) so id-based integrations keep working, opt out with `--no-preserve-ids`; `--clear` wipes the target's existing configuration first (same transaction) for an exact match; imported workflows and mail rules arrive disabled (opt out with `--keep-enabled`); `--passphrase` encryption of mail secrets, `--dry-run`, `--owner`, `--ui-settings-user`.
- **v1.6.5** — AI OCR in-line repetition detection: `check_quality()` gains a third signal (character n-gram distinctness) that catches runaway loops living *inside* a single line with no line breaks — e.g. an OCR result whose whole body is one JSON string repeating `567a/567b/…/567z/` thousands of times. Both line-based signals previously missed this and the result was accepted as "clean", overwriting document content.
- **v1.6.4** — AI OCR response parsing hardening: `_extract_text()` now falls back to concatenating a page's `blocks[].content` when `header`/`markdown`/`footer` are all empty, so OCR text returned only inside the block list is still captured (applied to both the post-consume script and the `ai_ocr_test.py` CLI).
- **v1.6.3** — AI OCR decision-logic fix: a fallback / rasterized result is now accepted when the primary output is degraded (comparing garbage %, not length against garbage — a clean result is often shorter than the junk it replaces), rasterized results apply immediately instead of being retried by a redundant second rasterize pass (≈5 OCR calls → 3), empty fallback responses are logged, and the optional LLM quality check now skips already-rasterized documents. New shared `_is_better()` decision helper.
- **v1.6.2** — AI OCR repetition-loop detection: the quality check now also flags *interleaved* gibberish (a repeated word alternating with a repeated single character, e.g. `Bezirkungsbesitz`/`K`) in addition to contiguous `K\nK\nK` runs, so the fallback model / rasterization engages on this failure mode instead of passing it through as "clean". New env var: `AI_OCR_REPEAT_MIN` (default 4).
- **v1.6.1** — OCRmyPDF text degradation fallback: PDFs with corrupted internal streams cause Ghostscript to mangle the text layer during PDF/A conversion (font substitution, garbled text). The tesseract parser now compares post-OCR text against the text originally extracted from the raw PDF; if the archive text is >50% shorter (or empty while original had content), it falls back to the original text. The archive PDF is still preserved for downstream features (download, AI OCR, bulk export).
- **v1.5.5** — Email validation failure tag fix: `error_tag` was silently overwritten by `document.tags.set()` in the workflow loop; fixed to use `doc_tag_ids.append()`. Added global `PAPERLESS_MAIL_SEND_FAILURE_TAG_ID` / `PAPERLESS_MAIL_SEND_SUCCESS_TAG_ID` to email validation failure path
- **v1.5.4** — AI OCR processes email documents (`message/rfc822`): removed the `message/*` MIME type skip from the post-consume script. Email documents now flow through the same AI OCR pipeline as any other document — the Gotenberg-generated archive PDF is sent to the OCR API, producing high-quality text extraction where Tesseract alone often fails. The v1.4.1 race condition concern (workflow email actions firing before custom fields are set) is already mitigated by `Jinja2 UndefinedError` catching in the workflow email action handler.
- **v1.5.3** — Encrypted/signed PDF archive creation fix: OCRmyPDF raises `DigitalSignatureError`/`EncryptedPdfError` for signed/encrypted PDFs, but the tesseract parser never set `archive_path`, leaving `has_archive_version = False` and breaking downloads, bulk export, and AI OCR. The original PDF is now copied as the archive file. AI OCR post-consume script falls back to `DOCUMENT_SOURCE_PATH` when archive is missing (safety net for any edge case).
- **v1.5.2** — Select all across pages for management lists: Gmail-style "Select all N items" link in the footer of Correspondents, Tags, Document Types, and Storage Paths lists. Uses the existing `all` field from the API response (zero additional API calls). When items are selected on the current page, a link appears to select all matching items across all pages. When all are selected, shows "All N selected" with a clear selection link.
- **v1.5.1** — AI OCR retry with exponential backoff, response debugging, and MIME type fix: automatic retry (default 3 attempts, 5s→10s→20s backoff) for transient failures — empty content, HTTP 429/5xx, connection errors. Response summary dump on empty content for debugging what the OCR API actually returned. All script output unified to stdout for clean paperless log integration. `DOCUMENT_MIME_TYPE` env var now passed to post-consume scripts so email-skip logic actually works. New env vars: `AI_OCR_MAX_RETRIES`, `AI_OCR_RETRY_DELAY`
- **v1.5.0** — Email send queue with retry: failed outgoing emails (workflow and manual) are queued as `PendingEmail` entries and retried with exponential backoff (5min→24h cap, up to50 attempts over~5 days). Templates are re-rendered with fresh document context on each retry. Includes admin UI dialog on the Mail Settings page for viewing/managing the queue. Inline retry (2s/4s) in `send_email()` catches transient blips before queueing. New env vars: `PAPERLESS_MAIL_RETRY_MAX_ATTEMPTS`, `PAPERLESS_MAIL_RETRY_BASE_SECONDS`, `PAPERLESS_MAIL_RETRY_MAX_SECONDS`, `PAPERLESS_MAIL_QUEUE_CRON`
- **v1.4.2** — `SOCIALACCOUNT_LOGIN_ON_GET = True` (env: `PAPERLESS_SOCIALACCOUNT_LOGIN_ON_GET`, default `true`) — GET requests directly initiate OIDC login without the allauth confirmation page, enabling one-click SSO from external launchpads
- **v1.4.1** — AI OCR skips email documents (`message/rfc822`) to prevent race condition with send-mail pipeline; workflow email action catches `Jinja2 UndefinedError` so templates referencing unresolved custom fields log a warning and skip instead of propagating HTTP 500
- **v1.4.0** — Mail send webhook: every outgoing email POSTs full JSON payload (all fields + base64 attachments + `document_id` per attachment) to `PAPERLESS_MAIL_SEND_WEBHOOK_URL`; webhook outcome appended as second line of send note when `PAPERLESS_MAIL_SEND_ADD_NOTE` is enabled
- **v1.3.1** — Workflow email notes always attributed to a valid user: `document.owner` or the system `consumer` user for ownerless documents, preventing 500 errors on `GET /api/documents/{id}/`
- **v1.3.0** — Enhanced manual send email dialog: From/CC/BCC fields, custom field pre-fill from document CF values, recipient domain verification and send feedback (tags+notes) now applied to manual sends
- **v1.2.10** — App-only (client_credentials) Graph API send mode for personal mailboxes: `PAPERLESS_OUTLOOK_OAUTH_USE_APP_SEND` + `PAPERLESS_OUTLOOK_OAUTH_TENANT_ID`; requires `Mail.Send` APPLICATION permission + admin consent
- **v1.2.9** — Recipient domain verification for workflow emails: DNS MX check (default) with optional SMTP port 25 probe (`dns+smtp`); admin check script at `scripts/check_smtp_port25.py`
- **v1.2.8** — Mail send feedback: apply success/failure tags and optional system note on every workflow email send attempt

- **v1.2.7** — Graph API shared mailbox Sent Items: `sendMail` endpoint scoped to shared mailbox when `from_email` differs from account username
- **v1.2.6** — WebSocket upload progress UI hang fix (missing `not owner_id` check in server-side _can_view)
- **v1.2.5** — AI OCR post-consumption script: replaces Tesseract content with Mistral/Azure OCR via LiteLLM `/v1/ocr`
- **v1.2.4** — Opaque S/MIME signed message support (smime.p7m) via OpenSSL CMS unwrap; shared MIME walking helper
- **v1.2.3** — Detached S/MIME signed message support (smime.p7s) for Graph API mail retrieval
- **v1.2.2** — Mail consumption sets document `created` from email `Date:` header
- **v1.2.1** — Duplicate Document Re-Add with two-tier dedup (MD5 + Mail UID for EML), tagging, notes, and trashed document handling
- **v1.2.0** — Dynamic Workflow Email with Jinja2 templating for all 6 fields, HTML auto-detection, error tagging
- **v1.1.1** — Webhook Docker hostname validation fix
- **v1.1.0** — Mail System overhaul: Universal SMTP, Graph API, multi-mailbox, connection pooling, UI/UX
- **v1.0.29** — Saved views unsaved changes warning default
- **v1.0.28** — Mail correspondent matching algorithm consistency fix
- **v1.0.27** — Smart correspondent matching (FROM_SMART with email-based three-tier matching)
- **v1.0.26** — Email metadata custom fields (From, Sender, Subject, Date)
- **v1.0.25** — Custom field names and filter buttons in card views
- **v1.0.24** — Processed mail "select all in database" with deletion
- **v1.0.23** — Dashboard saved views race condition fix (Angular signals)
- **v1.0.22** — Card views respect user date format preference (bug fix)
- **v1.0.21** — Date+time format options for user preferences
- **v1.0.20** — Mail UID column in processed mail overview
- **v1.0.19** — Mail action "Process all mails (read and unread)"
- **v1.0.18** — OAuth2 Email Sending Support
- **v1.0.17** — Mail action connection pooling (Celery Beat)
- **v1.0.16** — Server-side filtering for Processed Mail
- **v1.0.15** — Client-side Processed Mail filtering
- **v1.0.14** — Processed mail error modal and date+time columns
- **v1.0.13** — Processed mail pagination fix
- **v1.0.12** — Mail-document correlation via IMAP UID custom field
- **v1.0.11** — System-wide global view ordering with drag-drop
- **v1.0.10** — Toggle switches for personal/global view conversion
- **v1.0.9** — Global saved views management UI
- **v1.0.8** — PDF Editor restriction made optional via env var
- **v1.0.7** — PDF Editor ownership fix (superusers can edit any document)
- **v1.0.6** — Global saved views ordering and custom field filter buttons
- **v1.0.5** — SSO UiSettings comprehensive fix with auto-creation signal
- **v1.0.4** — SSO UiSettings bug fix (deprecated by v1.0.5)
- **v1.0.3** — Social account debug logging
- **v1.0.2** — Default language environment variable
- **v1.0.1** — Theme color and dark mode thumbnail defaults
- **v1.0.0** — Initial: PDF editor restriction, shared saved views

---

## Maintenance Notes

### When Upgrading Paperless-ngx

1. **Search for `RKC:` markers** before applying updates — all custom code is tagged
2. **Review key files**: `src/documents/views.py`, `src/documents/signals/handlers.py`, `src/documents/consumer.py`, `src/documents/post_consume.py`, `src/documents/mail.py`, `src/documents/mail_outcome.py`, `src/documents/email_queue.py`, `src/paperless/validators.py`, `src/paperless_mail/mail.py`, `src/paperless_mail/mail_oauth.py`, `src/paperless_mail/mail_graph.py`, `src/paperless_mail/mail_graph_retrieval.py`, `src/paperless_mail/parsers.py`, `src/paperless_mail/eml_parsing.py`, `src-ui/src/app/components/app-frame/app-frame.component.html`, `src-ui/src/app/components/common/logo/`, `src-ui/src/app/utils/`
3. **Test customizations** after upgrade (PDF editor, saved views, mail system, workflow emails)
4. **Update this documentation** if customizations change

### Dependencies
- Django permissions system (superuser flag)
- Angular permissions service (`PermissionsService.isSuperUser()`)
- Existing saved view, custom field, and filter infrastructure
- django-allauth (SSO)
- Microsoft Graph API (Outlook mail)

---

## Detailed Documentation Reference

| Document | Content |
|----------|---------|
| [`docs/rkc/pdf-editor-restriction.md`](docs/rkc/pdf-editor-restriction.md) | PDF Editor superuser restriction — env var, backend/frontend implementation, security model |
| [`docs/rkc/global-saved-views.md`](docs/rkc/global-saved-views.md) | Shared views (NULL owner), ordering, management UI, drag-drop, toggle switches, dashboard fix |
| [`docs/rkc/ui-defaults.md`](docs/rkc/ui-defaults.md) | Theme color, dark mode thumbnails, default language, unsaved changes warning, date+time formats, absolute date+time in document detail |
| [`docs/rkc/app-branding.md`](docs/rkc/app-branding.md) | Topbar brand logo (uploaded logo or theme-coloured CasaDesk mark), single-line title, login page header, SVG logo upload rules |
| [`docs/rkc/sso-debug.md`](docs/rkc/sso-debug.md) | SSO debug logging, UiSettings auto-creation for SSO users |
| [`docs/rkc/custom-field-filters.md`](docs/rkc/custom-field-filters.md) | Filter buttons on document detail page + card views, field name display |
| [`docs/rkc/ai-ocr.md`](docs/rkc/ai-ocr.md) | AI OCR post-consumption hook — LiteLLM `/v1/ocr`, Mistral/Azure providers, cost tracking, Docker Compose setup |
| [`docs/rkc/post-consume-rerun.md`](docs/rkc/post-consume-rerun.md) | Re-run OCR — re-running the post-consume script from the UI, hook contract, bulk-edit API, permissions, limits |
| [`docs/rkc/orphaned-files-recovery.md`](docs/rkc/orphaned-files-recovery.md) | Troubleshooting: recovering documents with missing/moved files |
| [`docs/rkc/duplicate-readd.md`](docs/rkc/duplicate-readd.md) | Duplicate document re-add with tagging, notes, trash handling |
| [`docs/rkc/mail-system.md`](docs/rkc/mail-system.md) | Universal SMTP, Graph API, multi-mailbox, OAuth2, connection pooling, smart correspondents, metadata, processed mail UI |
| [`docs/rkc/mail-outcome-webhook.md`](docs/rkc/mail-outcome-webhook.md) | Mail outcome webhook — `mail_sent`/`mail_failed`/`mail_abandoned` events, payload, delivery and retry, env vars, files modified |
| [`docs/rkc/workflow-email.md`](docs/rkc/workflow-email.md) | Dynamic workflow email templates with Jinja2, HTML auto-detection, error tagging; workflow lint warnings (`can_fire_repeatedly`, `no_outcome_webhook`) |
| [`docs/rkc/workflow-actions.md`](docs/rkc/workflow-actions.md) | Explicit workflow action order — model field + ordering, pk backfill, API field, dialog input and drag-and-drop renumbering, tag-write semantics |
| [`docs/rkc/bug-fixes.md`](docs/rkc/bug-fixes.md) | Webhook hostname fix, dashboard race condition, card date format, tooltip dark mode, pagination, text degradation fallback, malformed email From header |
| [`docs/rkc/environment-variables.md`](docs/rkc/environment-variables.md) | Complete reference table of ALL RKC environment variables |
| [`docs/rkc/config-export-import.md`](docs/rkc/config-export-import.md) | Configuration export/import commands, reset to the shipped defaults, merge semantics, options, limitations |

### Related Documentation

- [Paperless-ngx Official Docs](https://docs.paperless-ngx.com/)
- [MS365 OAuth Setup Guide](MS365_OAUTH_SETUP.md)

---

*This documentation should be updated whenever new RKC customizations are added or existing ones are modified.*

