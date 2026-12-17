# Project Memory — paperless-ngx fork (`rkc_custom`)

## Identity & state
- Fork of **paperless-ngx** with customizations (`rkc_custom`). Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent `6684e`).
- Commit hashes vary per worktree/session — **re-verify with `git log` / `git ls-remote` before quoting as shipped**. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`; **no `export/` dir in any of those trees**.
- **v1.7.4** (absolute date+time in document detail) and **v1.7.5** (branding / topbar mark / SVG `viewBox` validator fix; plus `config_init`) are **implemented in the working tree**, docs updated; confirm `RKC_CUSTOMIZATIONS.md` version entries / commit state before calling them shipped.
- No new env vars for recent work → `docs/rkc/environment-variables.md` unchanged.

## Build / packaging gotchas
- `src/` is what ships: Dockerfile does `COPY ./src ./`. Anything that must exist **inside the container** has to live under `src/`.
- `export/` is doubly excluded: `.gitignore` line 94 (`/export/`) and `.dockerignore` line 21 (`./export`). A bundle there is invisible to git (a plain `git add export/...` **silently no-ops**) **and absent from the Docker image** — never place shipped assets in `export/`.
- Proof the default-config zip was never committed: commit `4a5ef70` ("[ADD] default config") contains **only a file-mode change** on `scripts/cbp_doc_ai_post_consume.py` (`git show --raw` → `:100644 100755 … M`); `git ls-tree -r 973252ae9` has no `export/` path; the only `*.zip` blob in history is `src/documents/tests/samples/simple.zip`; `find` under the user's checkout found no `*default-config*`. Don't re-investigate this a fourth time.
- Management-command wrappers are generated: `docker/install_management_commands.sh` loops over command names and writes `docker/rootfs/usr/local/bin/<name>`. A new command needs an entry there plus the generated wrapper (755).
- No `check-added-large-files` pre-commit hook exists, so committing a small `.zip` asset is acceptable. `uv` runs from `src/` in place.
- **This worktree has no Django, ruff, or venv** (`ModuleNotFoundError: No module named 'django'`). Do **not** install anything; validate Python changes with `ast.parse` / import checks only.

## Workflow & bookkeeping
- Land via `task_land`; `IMPLEMENT.md` (goal/analysis/plan) and `TODO.md` (phased checklists) are **reset at completion**.
- Doc convention per fork feature: `RKC_CUSTOMIZATIONS.md` (bullet + version entry + doc-reference row), a current-state doc under `docs/rkc/`, plus `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.

## Agent-behaviour rules (learned from repeated failure — highest priority)
- **Do not re-present plans, status reports, or findings tables.** The `config_init` plan was delivered ~47× verbatim with zero files modified; the "everything is in place except the bundle" report has since been posted **~12× identically**, and the latest batch was **7 more copies** with no code change. Restating — including variants ending "Confirm the plan (and 1–7)" — is a defect, not progress.
- When blocked only on user input: state the open items **once, compactly** (what's needed + where to put it + what happens next), then **stop and wait**. No regenerated file tables, phase breakdowns, validation recaps, or re-confirmation prompts.
- Never claim work complete/shipped/uncommitted-written without re-verifying `git log` / `git status` / files on disk.
- Do not read the user's main checkout; treat it as inaccessible.

## Fork feature: Application Title & Logo
- Unlike upstream, the fork configures **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**; env vars apply only when the UI value is empty. Enforced in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text says the same.
- Title shows in topbar/app header and login page. Uploaded logo serves unauthenticated users on the login page and renders via `pngx-logo` (dashboard header, 404 page). The top navbar historically kept the built-in mark; since v1.7.5 it shows the uploaded logo when present, else the built-in CasaDesk mark.

### Canonical answer — how to set title/logo (asked repeatedly; reuse, don't re-investigate)
Answer **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat.

**Option A — UI (recommended)**
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: image upload (jpg/png/svg; quote the config page's stated formats/size limit rather than guessing). Stored as an asset, used on the login page for unauthenticated users.
- Save; persisted in the `ApplicationConfiguration` singleton and **overrides any env var**.
- **EXIF caveat**: images carrying EXIF orientation may render rotated; strip/normalise EXIF (or re-save) before uploading.

**Option B — env (`paperless.conf`)**
- Title/logo env vars are a fallback only; they apply **only if the UI value is empty**. If a value is already set in the UI, env changes have no effect until it is cleared.

## Fork feature: `config_init` — implemented, uncommitted, NOT landed
Status: **code + tests + docs written in the worktree; nothing committed.** Blocked on (a) the shipped bundle zip and (b) a go-ahead to land. **No changes were made by the recent batch** — this status is unchanged.

### What exists now (working tree)
- `src/documents/config_exchange/default_bundle.py` *(new)* — `DEFAULT_BUNDLE_NAME`, `DEFAULT_BUNDLE` (`…/config_exchange/defaults/default-config.zip`), `resolve_default_bundle()`.
- `src/documents/management/commands/config_init.py` *(new, ~178 lines)* — plan banner (bundle path + `metadata.json` version + caveats), typed `reset` confirmation (`--no-input` to skip), then `ConfigImporter(clear=True, keep_enabled=not --disable-automations, …)`. Options: optional positional `source`, `--dry-run`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids`, `--disable-automations`, `--no-input`, `--no-progress-bar`. Missing bundle → `CommandError` naming the resolved absolute path + regeneration command.
- `src/documents/config_exchange/defaults/README.md` *(new)* — what the bundle is, regeneration recipe, keep credentials out.
- `src/documents/tests/test_config_init.py` *(new, ~115 lines)* — bundle validity, reset replaces config, bundle automation state kept, `--disable-automations`, dry-run, confirmation refused/accepted, missing-bundle error.
- `docker/install_management_commands.sh` — `config_init` added to the loop; `docker/rootfs/usr/local/bin/config_init` *(new, 755)* — differs from `config_importer`'s wrapper only by command name.
- `docs/rkc/config-export-import.md` — intro now says three commands; new "Resetting to the default configuration" section (options table, semantics, caveats, regeneration, the `export/` gotcha).
- `RKC_CUSTOMIZATIONS.md` — "Reset to the Default Configuration" paragraph, **v1.7.5** entry, doc-reference row. `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md` updated.
- Validation done: `ast.parse` OK on the three new files, no line > 88 chars, RKC marker blocks present, trailing newlines, wrapper mode 755. Django/ruff not run (unavailable).

### Missing asset (the only blocker)
- `src/documents/config_exchange/defaults/default-config.zip` **does not exist**. The shipped-bundle test **fails by design** until it does — that is the guard that the asset really ships. Do not land with the test red.
- The user must supply it **once**: copy to `src/documents/config_exchange/defaults/default-config.zip`, or to `/Users/rob/.cline/worktrees/6684e/paperless-ngx/export/default-config.zip` (git-ignored) for the agent to move. Say this once, then wait.
- On arrival: audit `metadata.json` version, per-model record counts, mail-account passwords/tokens, `assets/app_logo.*`, id set; **blank placeholder passwords** (`password: "abcd"` is still a credential in git). `--passphrase` already passes through to the importer, so encrypted bundles work.

### Delivery semantics (settled)
`config_init` = reviewed `--clear` import of the shipped bundle: everything configurable deleted and re-imported in **one transaction**; documents, users and their `UiSettings` untouched; bundle ids reused (`AI_OCR_TAG_ID` & co. keep working); workflows/mail rules keep the bundle's enabled state (`--disable-automations` opts out); app title/logo come from the bundle; tags detach from documents and groups arrive without members.

### Settled decisions
1. Bundle delivered by the user into the worktree (paths above).
2. Bundle stays a **zip** (byte-identical to exporter output, ids preserved).
3. Automations keep the bundle's enabled state; `--disable-automations` opt-out.
4. Safety gate = typed `reset` confirmation, `--no-input` bypass.
5. `--passphrase` pass-through documented; bundle must be credential-free or encrypted.
6. Version entry **v1.7.5**.
- **Still open:** whether the bundle's `ApplicationConfiguration` (title/logo + logo asset) should be applied on reset or the instance's current title/logo kept — current code applies the bundle.

### Reusable facts about the existing machinery
- `src/documents/config_exchange/` provides the reset semantics; `config_init` is a thin guarded CLI wrapper around `config_importer --clear`, not a new import engine.
- `exporter.py`: `ConfigExporter.run(target)` → bundle dir (`config.json`, `metadata.json`, `assets/`) or zip (`--zip --zip-name default-config` → `default-config.zip`).
- `importer.py`: `ConfigImporter(...).run(source)` accepts a **directory or a `.zip`**; idempotent merge.
- `strategies.py::_clear_config`: `clear=True` wipes tags / document types / correspondents / storage paths / custom fields / saved views / workflows / mail accounts / mail rules / groups inside the import transaction; keeps `UiSettings` and the `ApplicationConfiguration` singleton (overwritten anyway).
- Registry covers **17 config models**; ids reused where free; workflows and mail rules force-disabled unless `keep_enabled`.
- Regeneration recipe: `config_exporter ../export --zip --zip-name default-config` → copy into `src/documents/config_exchange/defaults/` → commit.

## Verification quick-reference
- Shipped state: `git log --oneline -n 5`, `git ls-remote origin`, `git status`, and read the actual file rather than trusting memory or prior summaries.
- Confirm no stray assets committed under `export/` (both `.gitignore` and `.dockerignore` exclude it).
- For Python-only changes: `ast.parse` / import the module from `src/`; skip `tsc` (no TS), skip ruff/Django tests (not installed here).
