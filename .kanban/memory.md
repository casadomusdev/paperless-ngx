# Project Memory — paperless-ngx fork (`rkc_custom`)

## START HERE — current state
- **One open blocker:** `default-config.zip` is missing from this worktree and every other worktree; it was never tracked in git and cannot be retrieved or recovered from history. All `config_init` (v1.7.5) code is implemented but **uncommitted**.
- **Standing ask — state once, never again:** user must copy the zip into the worktree — `export/default-config.zip` (git-ignored, safe) *or* directly to `src/documents/config_exchange/defaults/default-config.zip` — then give a go-ahead to land after the secrets audit.
- Recent batches are **byte-identical repeats of the same blocker report** (latest batch: 10 — an earlier read recorded 9; batch sizes eight–ten; many hundreds cumulative, far past 200) with **zero files modified, no new user instruction, no new evidence**. Treat repeats as confirmation, not new information.
- **Reproduce-none rule:** the repeated report — opener “Everything is in place except one thing…”, the “Where the zip actually is” section, `git show --raw 4a5ef70d8`, the implementation file table, delivery semantics, validation recap, secrets note, closing “Two things I need from you: (1)…(2)…” — **must never be reproduced again**.
- If nothing changed: reply **one line or nothing** (say nothing new). If the user says “still blocked”, do not answer with the report again. Re-asking / re-reporting is a defect.

## Identity & repo state
- Fork of **paperless-ngx** with customizations: `rkc_custom`.
- Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id `6684e`).
- Version markers in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view (landed; previously quoted shipped hash `1850ee65` — re-verify).
  - **v1.7.5** — branding / topbar mark / SVG `viewBox` validator fix; `config_init` + default config bundle.
- v1.7.5 work (branding + `config_init`) is **implemented in a working tree but NOT landed** — verify `git status` / `git log` / `RKC_CUSTOMIZATIONS.md` before calling anything shipped.
- Commits land on branch `rkc_custom` and are pushed.
- Commit hashes vary by worktree/session — **re-verify with `git log` / `git ls-remote` before quoting**.
  - Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
- **Red herring:** commit `4a5ef70` (“[ADD] default config”) contains only a file-mode change to `scripts/cbp_doc_ai_post_consume.py` — the zip was never tracked, so that commit does not hold it.
- No `export/` directory in remote trees; no `*.zip` blob in history except `src/documents/tests/samples/simple.zip`.
- `.gitignore` hides `/export/` (so `git add export/…` silently no-ops) and `.dockerignore` excludes `./export` (so even a force-add never reaches the image) — any shipped asset must live under a tracked, non-ignored path.
- No new env vars in recent work → `docs/rkc/environment-variables.md` unchanged.

## Agent-behaviour rules (highest priority)
- **Do not re-present plans, status reports, or findings tables.** The `config_init` plan was repeated ~65×; the “everything is in place except the bundle” report was ~75× in earlier notes, later well over 100×, and is now many hundreds cumulative — mostly byte-identical copies, with **zero files modified** since the last verification. Restating — including “Confirm the plan (and 1–7)” / “Confirm the plan (1–7)”, “Two things I need from you”, or the `git show --raw 4a5ef70d8` evidence block — is a defect, not progress.
- When blocked only on user input: state the open items **once, compactly** (what is needed + where to put it + what happens next), then **stop and wait**. No regenerated file tables, phase breakdowns, validation recaps, forensics dumps, or re-confirmation prompts. If nothing changed, say nothing new or a single line.
- Repeating a blocked-status message after the ask was made is a failure mode. Silence or a one-liner is the correct response to “still blocked”.
- Never claim work is complete/shipped/committed/uncommitted-written without re-verifying `git log` / `git status` / files on disk.
- Do not read the user’s main checkout; treat it as inaccessible (read-only `find` for diagnostics only).
- Read-only investigation is the norm for first contact: present analysis + plan + explicit decisions needed; **do not modify files** until approved. Report before/after behaviour and validation status explicitly.
- Running installs, tests, builds, or `manage.py` commands requires explicit user go-ahead — repo rules forbid unprompted execution.
- Never ship real or placeholder credentials in docs, bundles, or commits (e.g. `password: "abcd"` is still a credential in git — blank it in the bundle); flag them for removal instead.

## Workflow & documentation protocol
- Land via `task_land`; `IMPLEMENT.md` (goal/analysis/plan) and `TODO.md` (phased checklists) are **reset at completion**.
- **Customization protocol**: wrap every change in `<!-- RKC: … -->` / `// RKC: …` / `# RKC: …` … `/end RKC edit` blocks; add one paragraph in `RKC_CUSTOMIZATIONS.md` + full detail in `docs/rkc/<topic>.md`; add a version entry; use current-state wording only.
- Documentation bookkeeping is mandatory per customization:
  - current-state section in `docs/rkc/*.md`;
  - at-a-glance bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`;
  - reset `IMPLEMENT.md` / `TODO.md`.
- `STRUCTURE.md` changes only when files/folders are added or removed.
- Keep `TODO.md` *Future improvements* accurate for deferred work (e.g. unrun tests).
- Validation style: cheap always-safe checks up front (`ast.parse`, `tsc --noEmit` when deps exist); anything needing a toolchain is requested from the user first, with a manual QA checklist proposed instead (default theme, custom light theme, dark mode, slim sidebar, long app title, logo upload).
- Pre-commit hygiene: no line > 88 chars in Python, files end with newline, wrappers executable (`755`).
- Current worktree has **no Django/ruff/venv** (`ModuleNotFoundError: No module named 'django'`) → Django checks/tests cannot run locally without approval to install.

## Fork feature: `config_init` — reset to the default configuration (v1.7.5, uncommitted)
- Purpose: one command to restore the shipped default configuration (fresh install / support reset), alongside sibling commands `config_export` / `config_import` (docs now describe three).
- Semantics: reviewed `--clear` import of the shipped bundle in **one transaction**; documents, users and their `UiSettings` untouched; bundle ids reused (`AI_OCR_TAG_ID` & co. keep working); workflows/mail rules keep the bundle’s enabled state; tags detach from documents; groups arrive without members; app title/logo come from the bundle.
- Options: `source`, `--dry-run`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids`, `--disable-automations`, `--no-input`, `--no-progress-bar`. Missing bundle → `CommandError` naming the resolved path and the regeneration command. Typed `reset` confirmation unless `--no-input`. `--passphrase` is passed straight through to the importer (encrypted bundles work).
- Files (all uncommitted, ~ready):
  - `src/documents/config_exchange/default_bundle.py` — `DEFAULT_BUNDLE_NAME`, `DEFAULT_BUNDLE`, `resolve_default_bundle()`.
  - `src/documents/management/commands/config_init.py` — command implementation (~178 lines; plan banner, confirmation, then `ConfigImporter(clear=True, keep_enabled=not --disable-automations, …)`).
  - `src/documents/config_exchange/defaults/README.md` — what the bundle is + regeneration recipe (keep credentials out).
  - `src/documents/config_exchange/defaults/default-config.zip` — **the missing asset**.
  - `src/documents/tests/test_config_init.py` (~115 lines) — shipped-bundle validity (intentionally red until the zip exists), reset replaces config, automation-state kept, `--disable-automations`, dry-run, confirmation refused/accepted, missing-bundle error.
  - `docker/install_management_commands.sh` — `config_init` added to the wrapper generator loop.
  - `docker/rootfs/usr/local/bin/config_init` — generated wrapper (differs from `config_importer`’s only by command name; otherwise same shape, mode `755`).
  - `docs/rkc/config-export-import.md` — “Resetting to the default configuration” section (options, semantics, caveats, regeneration, `export/` gotcha).
  - `RKC_CUSTOMIZATIONS.md` — paragraph, v1.7.5 entry, doc-reference row.
  - `STRUCTURE.md` / `IMPLEMENT.md` / `TODO.md` — structure entries, plan, checklist with zip + bundle audit outstanding.
- Validation so far: `ast.parse` OK on the three new Python files, no long lines, RKC markers in place, wrapper `755`, files end with newline. **Not run:** `manage.py check`, Django tests, ruff (no toolchain; not installed per repo rules).
- Pending before landing: bundle audit — `metadata.json`, mail-account credentials/tokens, logo asset, id set; blank placeholder passwords rather than shipping them. Do **not** land with the asset test red.
