# Project Memory — paperless-ngx fork (`rkc_custom`)

## Identity & state
- Fork of **paperless-ngx** with customizations (`rkc_custom`). Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent `6684e`).
- Commit hashes vary per worktree/session — **re-verify with `git log` / `git ls-remote` before quoting as shipped**. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`; **no `export/` dir in any of those trees**.
- **v1.7.4** (absolute date+time in document detail) and **v1.7.5** (branding / topbar mark / SVG `viewBox` validator fix) are **implemented in the working tree**, docs updated; confirm `RKC_CUSTOMIZATIONS.md` version entries / commit state before calling them shipped. `v1.7.5` is also the proposed version entry for `config_init` (see below).
- No new env vars for recent work → `docs/rkc/environment-variables.md` unchanged.

## Build / packaging gotchas
- `src/` is what ships: Dockerfile does `COPY ./src ./`. Anything that must exist **inside the container** has to live under `src/`.
- `export/` is doubly excluded: `.gitignore` line 94 (`/export/`) and `.dockerignore` line 21 (`./export`). A bundle there is invisible to git (needs `-f`) **and absent from the Docker image** — never place shipped assets in `export/`.
- Management-command wrappers are generated: `docker/install_management_commands.sh` loops over command names and writes `docker/rootfs/usr/local/bin/<name>`. A new command needs an entry there plus the generated wrapper (755).
- No `check-added-large-files` pre-commit hook exists, so committing a small `.zip` asset is acceptable. `uv` runs from `src/` in place.

## Workflow & bookkeeping
- Land via `task_land`; `IMPLEMENT.md` (goal/analysis/plan) and `TODO.md` (phased checklists) are **reset at completion**.
- Doc convention per fork feature: `RKC_CUSTOMIZATIONS.md` (bullet + version entry + doc-reference row), a current-state doc under `docs/rkc/`, plus `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.

## Agent-behaviour rules (learned from repeated failure)
- **Do not re-present plans.** The `config_init` plan has now been delivered **~47 times** verbatim with **zero files modified**; the most recent batch contained **5 identical re-presentations**. Restating it — including variants ending “Confirm the plan (and 1–7)” / “(and 1–5)” — is a defect, not progress.
- When a plan is blocked only on user input: state the open decisions **once, compactly**, then **stop and wait** — no regenerated findings tables, file lists, phase breakdowns, or re-confirmation prompts repeating the same questions. The decisions are already recorded below; do not re-derive them. A new session sees them already recorded; do not re-ask in long form.
- Never claim work complete/shipped without re-verifying `git log` / files on disk.
- Do not read the user's main checkout; treat it as inaccessible.

## Fork feature: Application Title & Logo
- Unlike upstream, the fork configures **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**; env vars apply only when the UI value is empty. Enforced in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text says the same.
- Title shows in topbar/app header and login page. Uploaded logo serves unauthenticated users on the login page and renders via `pngx-logo` (dashboard header, 404 page). The top navbar historically kept the built-in mark; since v1.7.5 it shows the uploaded logo when present, else the built-in CasaDesk mark.

### Canonical answer — how to set title/logo (asked repeatedly)
Answer **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat. Reuse verbatim; don't re-investigate.

**Option A — UI (recommended)**
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: image upload (jpg/png/svg; the config page states accepted formats and size limit — quote it rather than guessing). The logo is stored as an asset and is used on the login page for unauthenticated users.
- Save; the value is persisted in the `ApplicationConfiguration` singleton and **overrides any env var**.
- **EXIF caveat**: images carrying EXIF orientation may render rotated; strip/normalise EXIF (or re-save) before uploading.

**Option B — env (`paperless.conf`)**
- Set the title/logo env vars only as a fallback; they apply **only if the UI value is empty**. If a title/logo is already set in the UI, changing env vars has no effect until the UI value is cleared.

## Fork feature: `config_init` — planned, NOT implemented
Status: **analysis only, no files written**. Blocked on the user answering the 7 decisions below.

### Reusable facts about the existing machinery
- `src/documents/config_exchange/` already provides the required reset semantics; `config_init` should be a **thin, guarded CLI wrapper around `config_importer --clear`** on a bundle shipped with the code — not a new import engine.
- `exporter.py`: `ConfigExporter.run(target)` → bundle dir (`config.json`, `metadata.json`, `assets/`) or zip (`--zip --zip-name default-config` → `default-config.zip`).
- `importer.py`: `ConfigImporter(...).run(source)` accepts a **directory or a `.zip`**; idempotent merge.
- `strategies.py::_clear_config`: `clear=True` wipes tags / document types / correspondents / storage paths / custom fields / saved views / workflows / mail accounts / mail rules / groups **inside the import transaction**; keeps `UiSettings` and the `ApplicationConfiguration` singleton (the latter is overwritten anyway).
- Registry covers **17 config models**; ids are reused where free; workflows and mail rules are **force-disabled unless `keep_enabled`** (guard for imports of unknown provenance).

### Intended design (if/when approved)
- Bundle path: `src/documents/config_exchange/defaults/default-config.zip` — tracked, ships in the image, loadable by command and tests.
- New `src/documents/config_exchange/defaults.py` (~25 lines): `DEFAULT_CONFIG_BUNDLE_NAME`, `DEFAULT_CONFIG_BUNDLE`, `resolve_default_bundle()`.
- New `src/documents/management/commands/config_init.py` (~110 lines): optional positional `source`, `--dry-run`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids`, `--disable-automations`, `--no-input`, `--no-progress-bar`.
- Behaviour: resolve source or shipped bundle (missing → `CommandError` naming the resolved absolute path); print bundle path + `metadata.json` version + caveats (**existing documents lose their tags**; **group memberships are not restored** — users are per-instance); typed `reset` confirmation unless `--dry-run`/`--no-input`; delegate to `ConfigImporter(clear=True, keep_enabled=..., preserve_ids=..., passphrase=..., owner=..., ui_settings_user=...)`; trailing reminder that users are untouched, foreign `UiSettings` skipped, ids reused (`AI_OCR_TAG_ID` & co. keep working).
- New `src/documents/tests/test_config_init.py` (~90 lines, `DirectoriesMixin` + `TestCase`, mirroring `test_config_exchange.py`): shipped bundle is a valid zip with records; `--source <temp export> --no-input` clears local-only config and restores exported config; `--dry-run` changes nothing; missing confirmation → `CommandError`; `--disable-automations` forces workflows/mail rules off while default keeps bundle state.
- Docs: new section in `docs/rkc/config-export-import.md` (“Reset to the shipped default configuration”, incl. bundle regeneration: `config_exporter ../export --zip --zip-name default-config` → copy into `src/documents/config_exchange/defaults/` → commit); extend `RKC_CUSTOMIZATIONS.md` Configuration Management paragraph + version entry **v1.7.5** + doc-reference row; update `STRUCTURE.md`. No env-var doc change.
- Phases: 0 obtain/audit bundle → 1 code + Docker wrapper + install script → 2 tests → 3 docs/bookkeeping + `ast.parse` import check (no `tsc`, no TS) → 4 `task_land`.

### Open decisions (recorded; ask once, then wait)
1. **Bundle delivery**: (a) user copies it into the worktree (e.g. `/Users/rob/.cline/worktrees/6684e/paperless-ngx/export/default-config.zip`) for the agent to move — **recommended**; (b) it lives elsewhere and access is granted; (c) ship the command without the bundle.
2. **Bundle format**: keep as zip (byte-identical to exporter output, ids preserved) — **recommended**; vs. unpacked `config.json` + `metadata.json` + `assets/` for diff review.
3. **Automation state after reset**: preserve the bundle's enabled state — **recommended** (bundle is version-controlled/reviewed); vs. importer default of disabling all + `--keep-enabled` opt-in.
4. **Safety gate**: typed confirmation with `--no-input` bypass — **recommended** (Docker/CI-friendly); vs. `--force` only; vs. none.
5. **Bundle hygiene**: mail-account passwords must be blank or encrypted; add `--passphrase` pass-through and document it regardless — **recommended**.
6. **Branding**: the bundle's `ApplicationConfiguration` (title/logo + logo asset) is applied on reset — confirm intended, or keep the instance's current title/logo.
7. **Version entry**: land as **v1.7.5** in `RKC_CUSTOMIZATIONS.md`.

## Verification quick-reference
- Shipped state: `git log --oneline -n 5`, `git ls-remote origin`, and read the actual file rather than trusting memory or prior summaries.
- Confirm no stray assets committed under `export/` (both `.gitignore` and `.dockerignore` exclude it).
- For Python-only changes: `ast.parse` / import the module from `src/` with `uv`; skip `tsc`.
