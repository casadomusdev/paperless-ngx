# Project Structure

Custom fork of [Paperless-ngx](https://github.com/paperless-ngx/paperless-ngx) with RKC enhancements. All customizations are marked with `RKC:` comments in the codebase.

## Project Layout

```
paperless-ngx/
├── RKC_CUSTOMIZATIONS.md           # High-level overview of all RKC customizations
├── MS365_OAUTH_SETUP.md            # Microsoft 365 OAuth setup guide
├── IMPLEMENT.md                    # Current implementation task
├── TODO.md                         # Current task progress
├── STRUCTURE.md                    # This file
├── TESTING.md                      # How to run the AI OCR helper tests + manual scenarios
│
├── docs/                           # Documentation
│   ├── rkc/                        # RKC customization detail docs
│   │   ├── ai-ocr.md
│   │   ├── post-consume-rerun.md   # Re-run OCR from the UI, hook contract, bulk-edit API
│   │   ├── app-branding.md         # Topbar brand logo, title, login page, SVG upload rules
│   │   ├── orphaned-files-recovery.md
│   │   ├── pdf-editor-restriction.md
│   │   ├── global-saved-views.md
│   │   ├── ui-defaults.md
│   │   ├── hidden-tags.md
│   │   ├── sso-debug.md
│   │   ├── custom-field-filters.md
│   │   ├── config-export-import.md
│   │   ├── duplicate-readd.md
│   │   ├── mail-system.md
│   │   ├── mail-outcome-webhook.md  # Mail outcome events (mail_sent/failed/abandoned)
│   │   ├── workflow-email.md
│   │   ├── workflow-actions.md       # Explicit workflow action order
│   │   ├── bug-fixes.md
│   │   └── environment-variables.md
│   ├── administration.md
│   ├── api.md
│   ├── configuration.md
│   └── ...                         # Other upstream docs
│
├── src/                            # Backend (Django/Python)
│   ├── paperless/                  # Core Django app
│   │   ├── settings.py             # RKC env vars defined here
│   │   ├── models.py               # ApplicationConfiguration (global view ordering)
│   │   ├── validators.py           # RKC: case-insensitive SVG whitelist (viewBox, xlink:href)
│   │   ├── adapter.py              # SSO adapter with debug logging
│   │   ├── tests/                  # test_validators.py (SVG whitelist), settings, checks
│   │   └── migrations/
│   ├── documents/                  # Document management app
│   │   ├── views.py                # RKC: PDF editor, saved views, UI settings
│   │   ├── consumer.py             # RKC: duplicate re-add, mail metadata
│   │   ├── models.py               # RKC: workflow email fields, action order, PendingEmail model
│   │   ├── mail.py                 # RKC: unified email sending with inline retry
│   │   ├── mail_outcome.py         # RKC: mail outcome webhook (mail_sent/failed/abandoned)
│   │   ├── email_queue.py          # RKC: email send queue processing with retry (NEW)
│   │   ├── email_queue_api.py      # RKC: PendingEmail REST API (NEW)
│   │   ├── config_exchange/        # RKC: config export/import + reset to defaults (NEW)
│   │   │   ├── registry.py         # Declarative config-model registry + strategies
│   │   │   ├── remap.py            # FK / M2M PK remapping helpers
│   │   │   ├── rules.py            # Embedded-id remap (filter rules, CF queries, ordering)
│   │   │   ├── exporter.py         # ConfigExporter (config-only bundle)
│   │   │   ├── importer.py         # ConfigImporter loader/orchestrator (idempotent merge)
│   │   │   ├── strategies.py       # MergeStrategyMixin (upsert/signature/children/...)
│   │   │   ├── default_bundle.py   # Path of the shipped default-config.zip (NEW)
│   │   │   └── defaults/           # Shipped default configuration bundle (NEW)
│   │   │       ├── default-config.zip  # Exporter bundle imported by config_init
│   │   │       └── README.md       # What the bundle is, how to regenerate it
│   │   ├── management/commands/    # config_exporter.py, config_importer.py, config_init.py
│   │   ├── post_consume.py         # RKC: shared post-consume hook runner (Re-run OCR, v1.7.6)
│   │   ├── workflow_lint.py        # RKC: workflow lint warnings (duplicate send, missing outcome webhook, v1.7.8)
│   │   ├── serialisers.py          # RKC: workflow email serializers, workflow warnings field, post_consume bulk method
│   │   ├── signals/handlers.py     # RKC: SSO, webhooks, email action, outcome events
│   │   ├── tests/                  # Django tests (incl. mail_outcome webhook + queue events)
│   │   ├── data_models.py          # RKC: ConsumableDocument metadata fields
│   │   ├── templating/             # RKC: Jinja2 custom field context
│   │   ├── tests/                  # RKC: test_workflow_action_order.py, test_config_init.py, ...
│   │   └── migrations/
│   └── paperless_mail/             # Mail system app
│       ├── models.py               # RKC: SMTP fields, FROM_SMART, PROCESS_ALL
│       ├── mail.py                 # RKC: smart matching, pooling, metadata
│       ├── eml_parsing.py          # RKC: tolerant .eml parsing (malformed From)
│       ├── mail_oauth.py           # RKC: unified email backend
│       ├── mail_graph.py           # RKC: Graph API sending (NEW)
│       ├── mail_graph_retrieval.py # RKC: Graph API retrieval, multi-mailbox
│       ├── oauth.py                # RKC: updated OAuth scopes
│       ├── serialisers.py          # RKC: SMTP fields, password obfuscation
│       ├── filters.py              # RKC: server-side processed mail filtering
│       ├── views.py                # RKC: enhanced bulk_delete
│       ├── tasks.py                # RKC: enhanced log messaging
│       └── migrations/
│
├── src-ui/                         # Frontend (Angular/TypeScript)
│   ├── src/
│   │   ├── styles.scss             # RKC: tooltip dark mode fix
│   │   ├── locale/                 # RKC: EN + DE translations
│   │   └── app/
│   │       ├── data/               # RKC: ui-settings.ts, mail-account.ts, etc.
│   │       ├── services/           # RKC: settings.service.ts, saved-view.service.ts
│   │       ├── utils/              # RKC: app-logo.ts (logo URL), svg-theme.ts (uploaded SVG repaint),
│   │       │                       #      casadesk-mark.ts (mark geometry + theme-coloured favicon)
│   │       └── components/
│   │           ├── document-detail/ # RKC: PDF editor, custom field filters
│   │           ├── document-list/   # RKC: card view filters, date format
│   │           ├── dashboard/       # RKC: global views, race condition fix
│   │           ├── app-frame/       # RKC: sidebar global views, brand logo + single-line title
│   │           ├── manage/
│   │           │   ├── mail/        # RKC: processed mail UI, sending badges, email queue dialog
│   │           │   └── saved-views/ # RKC: global views management
│   │           ├── admin/settings/  # RKC: date+time format options
│   │           └── common/
│   │               ├── edit-dialog/ # RKC: mail account, workflow, correspondent
│   │               ├── input/       # RKC: filter support on all input types
│   │               ├── logo/brand-logo/ # RKC: topbar brand logo (uploaded logo or CasaDesk mark)
│   │               ├── workflow-lint/ # RKC: workflow config warnings rendered in the editor (v1.7.8)
│   │               └── custom-field-display/ # RKC: reusable filter component
│   └── ...
│
├── scripts/                        # Deployment scripts and hooks
│   ├── ai_ocr_post_consume.py      # RKC: AI OCR post-consumption hook (LiteLLM /v1/ocr)
│   ├── ai_ocr_quality.py           # RKC: OCR quality detection + PDF rasterization fallback
│   ├── ai_ocr_http.py              # RKC: shared HTTP helper with retry/backoff for the OCR scripts
│   ├── ai_ocr_preflight.py         # RKC: Pre-flight skip for non-text inputs (geometry probe)
│   ├── ai_ocr_rerun.py             # RKC: Re-run logic (runs inside container, all env vars present)
│   ├── ai_ocr_test.py              # RKC: Standalone CLI tool for testing OCR on a PDF file
│   ├── test_ai_ocr_helpers.py      # RKC: offline unit tests for the AI OCR helpers
│   ├── test_ai_ocr_preflight.py    # RKC: Offline unit tests for ai_ocr_preflight.py
│   ├── check_smtp_port25.py        # RKC: Admin utility to test outbound SMTP port 25 reachability (v1.2.9)
│   ├── post-consumption-example.sh # Upstream example post-consumption script
│   ├── start_services.sh           # Service startup script
│   └── paperless-*.service         # Systemd service unit files
│
└── docker/                         # Docker configuration
```

## RKC Documentation Architecture

```
RKC_CUSTOMIZATIONS.md (232 lines)
  ├── High-level overview of all features
  ├── Quick Start & Deployment
  ├── Environment Variables summary table
  ├── Version History (one line per version)
  ├── Maintenance Notes
  └── Links to detailed docs ↓

docs/rkc/ (17 files)
  ├── ai-ocr.md                     — Processing: AI OCR post-consumption hook
  ├── post-consume-rerun.md         — Processing: Re-run OCR (post-consume script) from the UI
  ├── app-branding.md               — Branding: topbar logo, title, login page, SVG uploads
  ├── config-export-import.md       — Config: export/import + reset to defaults
  ├── orphaned-files-recovery.md    — Troubleshooting: recovering missing/moved files
  ├── pdf-editor-restriction.md     — Security: PDF editor access control
  ├── global-saved-views.md         — Collaborative: shared views system
  ├── ui-defaults.md                — Defaults: theme, language, appearance
  ├── hidden-tags.md                — Tags: hidden tag handling
  ├── sso-debug.md                  — Debug: SSO logging & UiSettings
  ├── custom-field-filters.md       — UI: filter buttons for custom fields
  ├── duplicate-readd.md            — Processing: duplicate document handling
  ├── mail-system.md                — Mail: SMTP, Graph API, matching, metadata
  ├── workflow-email.md             — Workflow: dynamic email templates + configuration lint warnings
  ├── workflow-actions.md           — Workflow: explicit action order
  ├── bug-fixes.md                  — Fixes: webhook, dashboard, tooltips, etc.
  └── environment-variables.md      — Reference: all RKC env vars
```
