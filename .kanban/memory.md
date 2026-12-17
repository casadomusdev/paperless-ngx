# Project Memory — paperless-ngx fork (`rkc_custom`)

## Cross-cutting priorities / open items
- **Agent behavior overrides all else:** do not re-present plans, status reports, findings tables, or blocker reports. Repeating “Confirm the plan (1–7)”, “Two things I need from you”, evidence dumps, etc. is a defect, not progress.
- **Treat repeats as confirmation, never new information.** Reports here have been repeated hundreds of times across byte-identical batches, usually with zero files modified and zero tool calls. Do not re-derive or re-report them.
- **Never re-emit:** `config_init` blocker report, post-consume findings/plan/D1–D7 table, branding findings/plan or `brand-preview.html` message. Branding may be summarized in at most one line: *“Branding: `brand-logo` component + topbar rewrite + `validators.py` viewBox fix + docs; pending = colour variant 1–4 and uploaded-logo-in-topbar behaviour.”*
- When blocked only on user input: state open items **once, compactly** (what is needed, where to put it, what happens next), then stop and wait. If nothing changed, reply one line or nothing. If user says “still blocked”, do not answer with the report again; silence or a one-liner is correct.
- Never claim work is complete/shipped/committed/uncommitted-written without re-verifying `git log`, `git status`, and files on disk.
- Do not read the user’s main checkout; treat it as inaccessible (read-only `find` for diagnostics only).
- First contact is read-only investigation: present analysis + plan + explicit decisions; **do not modify files until approved**. Report before/after behaviour and validation status explicitly.
- Running installs, tests, builds, or `manage.py` commands requires explicit user go-ahead; repo rules forbid unprompted execution.
- Never ship real or placeholder credentials in docs, bundles, or commits (`password: "abcd"` is still a credential); blank them in bundles and flag for removal.

### Open item #1 — v1.7.5 `config_init` blocker
- `src/documents/config_exchange/defaults/default-config.zip` is missing from this and every worktree. It was never tracked in git and is unrecoverable from history (no `*.zip` blob except `src/documents/tests/samples/simple.zip`).
- All `config_init` code is written but **uncommitted**. Do **not** land while the shipped-bundle test is red.
- **Standing ask (state once, never repeat):** user places the zip at `export/default-config.zip` (git-ignored, safe; `.dockerignore` excludes it) or at `src/documents/config_exchange/defaults/default-config.zip`, then gives go-ahead to land after the secrets/bundle audit.

### Open item #2 — v1.7.6 post-consume re-run
- Analysis + plan only; **awaiting approval of D1–D7**. Nothing written. If approval arrives without answers, use the stated defaults.

### Open item #3 — v1.7.5 topbar brand mark + SVG `viewBox` fix
- Code **partially written**. User originally chose mapping **A** + **2B**; code review reopened 2 decisions: **colour variant 1–4** and **uploaded-logo-in-topbar behaviour**.
- Earlier analysis-only list had 4 decisions (colour scheme A/B, uploaded-logo A/B, byline-removal scope, mark sizing); recommended defaults if no answer: **A / A / topbar only / 2rem mark with `py-2`**. Byline removal **topbar only** and **2rem** sizing remain unchanged. Nothing else written/landed.

## Identity & repo state
- Fork of **paperless-ngx**, branded `rkc_custom`.
- Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript, standalone components, control-flow `@if`).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id `6684e`).
- Version markers in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view (landed; earlier shipped hash `1850ee65` — re-verify).
  - **v1.7.5** — branding/topbar mark/SVG `viewBox` validator fix; `config_init` + default config bundle.
  - **v1.7.6** — *proposed* post-consume re-run action (not implemented; numbering decision D5, default v1.7.6).
- v1.7.5 status is inconsistent: reported implemented in a working tree but **NOT landed**; branding at times analysis-only, now some code present. **Re-verify `git status` / `git log` / `RKC_CUSTOMIZATIONS.md` before calling anything shipped.**
- Commits land on branch `rkc_custom` and are pushed. Hashes vary by worktree/session — **re-verify with `git log` / `git ls-remote` before quoting**. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
- **Red herring:** commit `4a5ef70` (“[ADD] default config”) only changes file mode of `scripts/cbp_doc_ai_post_consume.py`; the zip was never tracked.
- No `export/` directory in remote trees.
- `.gitignore` hides `/export/` (`git add export/…` silently no-ops); `.dockerignore` excludes `./export` (force-add still never reaches image). Shipped assets must live under tracked, non-ignored paths.
- No new env vars in recent work → `docs/rkc/environment-variables.md` unchanged.

## Fork feature: `config_init` — reset to default configuration (v1.7.5, uncommitted)
- Purpose: one command to restore the shipped default configuration (fresh install/support reset), alongside sibling `config_export` / `config_import` (docs now describe three).
- Semantics: reviewed `--clear` import of shipped bundle in **one transaction**; documents, users, and their `UiSettings` untouched; bundle ids reused (`AI_OCR_TAG_ID` & co. keep working); workflows/mail rules keep bundle enabled state; tags detach from documents; groups arrive without members; app title/logo come from bundle.
- Options/args: `source`, `--dry-run`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids`, `--disable-automations`, `--no-input`, `--no-progress-bar`.
- Missing bundle → `CommandError` naming resolved path and regeneration command. Typed `reset` confirmation unless `--no-input`. `--passphrase` passed straight to importer (encrypted bundles work).
- Files (all uncommitted, ~ready):
  - `src/documents/config_exchange/default_bundle.py` — `DEFAULT_BUNDLE_NAME`, `DEFAULT_BUNDLE`, `resolve_default_bundle()`.
  - `src/documents/management/commands/config_init.py` — command implementation; plan banner, confirmation, then `ConfigImporter(clear=True, keep_enabled=not --disable-automations, …)`.
  - `src/documents/config_exchange/defaults/README.md` — bundle description + regeneration recipe (keep credentials out).
  - `src/documents/config_exchange/defaults/default-config.zip` — **missing asset**.
  - `src/documents/tests/test_config_init.py` — shipped-bundle validity (intentionally red until zip exists), reset replaces config, automation state kept, `--disable-automations`, dry-run, confirmation refused/accepted, missing-bundle error.
  - `docker/install_management_commands.sh` — `config_init` added to wrapper generator loop.
  - `docker/rootfs/usr/local/bin/config_init` — generated wrapper (differs from `config_importer`’s only by command name; mode `755`).
  - `docs/rkc/config-export-import.md` — “Resetting to the default configuration” section (options, semantics, caveats, regeneration, `export/` gotcha).
  - `RKC_CUSTOMIZATIONS.md` — paragraph, v1.7.5 entry, doc-reference row.
  - `STRUCTURE.md` / `IMPLEMENT.md` / `TODO.md` — structure entries, plan, checklist with zip + bundle audit outstanding.
- Validation so far: `ast.parse` OK on three new Python files; no long lines; RKC markers present; wrapper `755`; files end with newline. **Not run:** `manage.py check`, Django tests, ruff (no toolchain; not installed per repo rules).
- Pending before landing: bundle audit — `metadata.json`, mail-account credentials/tokens, logo asset, id set; blank placeholder passwords rather than shipping them.

## Branding / SVG work

### Decisions
- Originally chosen: mapping **A** (disc = `--pngx-primary-lighten-30`; glyph = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))`) and **2B** (uploaded logo wins in topbar).
- Code review exposed: glyph equals navbar colour, so mark reads as light disc with a hole; under 2B an uploaded SVG renders in its own colours with no theme tint.
- **Pending decisions:**
  1. **Colour variant** — 1 = disc +30 % lightness / glyph theme colour (current code); 2 = disc `--pngx-primary-text-contrast` / glyph theme; 3 = disc theme colour / glyph contrast colour; 4 = disc +30 % lightness / glyph contrast colour; or custom mapping.
  2. **Uploaded logo in topbar** — keep 2B (
