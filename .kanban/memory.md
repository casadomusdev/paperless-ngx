# Project Memory — paperless-ngx fork (`rkc_custom`)

## Identity & repo state
- Fork of **paperless-ngx** with customizations, referred to as `rkc_custom`.
- Backend under `src/` (Django app `documents`, project package `paperless`); frontend under `src-ui/` (Angular, TypeScript).
- Worktrees live at `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id: `6684e`).
- Version markers tracked in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view (landed).
  - **v1.7.5** — branding / topbar mark / SVG `viewBox` validator fix; also `config_init` + default config bundle.
- v1.7.5 work (branding + `config_init`) is **implemented in a working tree but NOT landed** — confirm `git status` / `git log` and `RKC_CUSTOMIZATIONS.md` before calling anything shipped.
- Commit hashes vary by worktree/session — **re-verify with `git log` / `git ls-remote` before quoting**.
  - Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
  - No `export/` dir in any of those trees; no `*.zip` blob in history except `src/documents/tests/samples/simple.zip`.
- Commits land on branch `rkc_custom` and are pushed. Previously quoted shipped hash: `1850ee65` (absolute date+time change); re-verify.
- No new env vars for recent work → `docs/rkc/environment-variables.md` unchanged.

## Agent-behaviour rules (learned from repeated failure — highest priority)
- **Do not re-present plans, status reports, or findings tables.** The `config_init` plan has been delivered ~65× verbatim (earlier count ~55×; many more copies in the latest batch), the “everything is in place except the bundle” report **~75×** most recently (dozens of byte-identical copies in the last batch; earlier counts ~30×, before that ~20×) — with **zero files modified** since the last verification. Restating — including variants ending “Confirm the plan (and 1–7)”, “Two things I need from you” or “two things I need from you” — is a defect, not progress.
- When blocked only on user input: state the open items **once, compactly** (what is needed + where to put it + what happens next), then **stop and wait**. No regenerated file tables, phase breakdowns, validation recaps, or re-confirmation prompts. If nothing changed since the last message, say nothing new or a single line.
- Repeating a blocked-status message even once more after the ask was already made is a failure mode. Silence or a one-liner is the correct response to “still blocked”.
- Never claim work is complete/shipped/uncommitted-written without re-verifying `git log` / `git status` / files on disk.
- Do not read the user's main checkout; treat it as inaccessible (read-only `find` for diagnostics only).
- Read-only investigation is the norm for first contact: present analysis + plan + explicit decisions needed, **do not modify files** until approved. Report before/after behaviour and validation status explicitly.
- Running installs, tests, builds, or `manage.py` commands requires the user's explicit go-ahead — repo rules forbid unprompted execution.

## Workflow & documentation protocol
- Land via `task_land`; `IMPLEMENT.md` (goal/analysis/plan) and `TODO.md` (phased checklists) are **reset at completion**.
- **Customization protocol**: every change wrapped in `<!-- RKC: … -->` / `// RKC: …` / `# RKC: …` … `/end RKC edit` comment blocks; one paragraph in `RKC_CUSTOMIZATIONS.md` + full detail in `docs/rkc/<topic>.md`; add a version entry; current-state wording only.
- Documentation bookkeeping is mandatory per customization:
  - current-state section in `docs/rkc/*.md`;
  - at-a-glance bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`;
  - reset `IMPLEMENT.md` / `TODO.md`.
- `STRUCTURE.md` only changes when files/folders are added or removed.
- Keep `TODO.md` *Future improvements* accurate for deferred work (e.g. unrun tests).
- Validation style: cheap always-safe checks up front (`ast.parse`, `tsc --noEmit` when deps exist); anything needing a toolchain is requested from the user first, with a manual QA checklist proposed instead (default theme, custom light theme, dark mode, slim sidebar, long app title, logo upload).
- Current worktree has **no Django/ruff/venv** (`ModuleNotFoundError: No module named 'django'`), so Django checks/tests cannot run locally without user approval to install.

## Fork feature: `config_init` — reset to the default configuration (v1.7.5, uncommitted)
- Purpose: reviewed `--clear` import of a **shipped default config bundle**, i.e. one-command reset of all *configurable* content.
- Semantics: everything configurable deleted + re-imported in **one transaction**; documents, users and their `UiSettings` untouched; bundle ids reused (`AI_OCR_TAG_ID` & co. keep working); workflows/mail rules keep the bundle's enabled state (`--disable-automations` opts out); app title/logo come from the bundle; tags detach from documents; groups arrive without members.
- Files (new unless noted):
  - `src/documents/config_exchange/default_bundle.py` — `DEFAULT_BUNDLE_NAME`, `DEFAULT_BUNDLE` (`…/config_exchange/defaults/default-config.zip`), `resolve_default_bundle()`.
  - `src/documents/management/commands/config_init.py` (~178 lines) — plan banner, typed `reset` confirmation (`--no-input` to skip), then `ConfigImporter(clear=True, keep_enabled=not --disable-automations, …)`. Options: `source`, `--dry-run`, `--passphrase`, `--owner`, `--ui-settings-user`, `--no-preserve-ids`, `--disable-automations`, `--no-input`, `--no-progress-bar`. Missing bundle → `CommandError` naming resolved path + regeneration command.
  - `src/documents/config_exchange/defaults/README.md` — what the bundle is, regeneration recipe, keep credentials out.
  - `src/documents/tests/test_config_init.py` (~115 lines) — shipped-bundle validity, reset replaces config, bundle automation state kept, `--disable-automations`, dry-run, confirmation refused/accepted, missing-bundle error.
  - `docker/install_management_commands.sh` (modified) — `config_init` added to the generator loop.
  - `docker/rootfs/usr/local/bin/config_init` — generated wrapper (mode 755); differs from `config_importer`'s wrapper only by command name.
  - `docs/rkc/config-export-import.md` — intro now says three commands; new “Resetting to the default configuration” section (options table, semantics, caveats, regeneration, `export/` gotcha).
  - `RKC_CUSTOMIZATIONS.md` — “Reset to the Default Configuration” paragraph + v1.7.5 entry + doc-reference row; plus `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.
- **Blocker (still open): the bundle zip is not retrievable via git.**
  - Commit `4a5ef70d8` (“[ADD] default config”) contains **only a file-mode change** on `scripts/cbp_doc_ai_post_consume.py` (`:100644 100755 …`).
  - `.gitignore` line 94 `/export/` makes `git add export/default-config.zip` a silent no-op; `.dockerignore` line 21 `./export` means even force-added it would never reach the container.
  - Confirmed three ways: `git ls-tree -r 973252ae9` has no `export/` path and no `*.zip` blob in history except `src/documents/tests/samples/simple.zip`; `find` on the main checkout (`/Users/rob/dev/projects/paperless-ngx`) finds no `*default-config*` and no `export/` dir; dockerignore as above. Zip producer was `root@…plesk.page`; file stayed untracked.
- **Resolution path / outstanding asks (state once, don't re-list):** (1) user copies `default-config.zip` into the worktree — `export/default-config.zip` (git-ignored, safe) or straight to `src/documents/config_exchange/defaults/default-config.zip`; (2) go-ahead to land after the audit. Landing without the zip (asset test red) was offered and **not recommended**.
- **Secrets audit before landing** (not yet done, bundle absent): `metadata.json`, mail-account records (passwords/tokens), logo asset, id set. Placeholder values like `password: "abcd"` are still credentials in git — blank them in the bundle. `--passphrase` is passed straight through, so encrypted bundles work.
- The shipped-bundle test **intentionally fails until the zip exists** — it is the guard proving the asset is shipped. Do not land without the asset.
- Validation done so far: `ast.parse` OK on all three new Python files; no line > 88 chars; RKC marker blocks present; files end with newline; wrapper mode `755`. Django tests / ruff / `manage.py check` **not run**.

## Fork feature: Application Title & Logo configuration
- Unlike stock upstream, the fork supports configuring **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**. Env vars apply only when the corresponding UI value is empty.
- Enforcement lives in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text states the same.
- Title shows in the topbar/app header and on the login page.
- Uploaded logo is served on the login page to unauthenticated users and renders via `pngx-logo` (dashboard page header, 404 page).
- Top navbar history: built-in mark before v1.7.5; since v1.7.5 it shows the uploaded logo when present, otherwise the built-in CasaDesk mark. (Earlier planning recommended always using the built-in mark; implemented behaviour is upload-wins.)

### Canonical answer — how to set the title/logo (asked repeatedly; reuse, don’t re-investigate)
Answer with **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat.

#### Option A — UI (recommended)
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: image upload. Fork docs/ancestor list allowed extensions `jpg / png / gif / svg`; quote the config page's stated formats/size limit rather than guessing.
- Then **Save**.
- Persisted in the `ApplicationConfiguration` singleton and **overrides any env var**.
- Uploaded logos stored in the media volume at `media/logo/<file>`, served via `/logo/<filename>`.
- **EXIF caveat**: images carrying EXIF orientation may render rotated; strip/normalise EXIF (or re-save) before uploading, because the logo is served publicly on the login page.

#### Option B — environment (only when the UI field is blank)
- `PAPERLESS_APP_TITLE` — plain text.
- `PAPERLESS_APP_LOGO` — path under the media dir’s `logo/` subfolder; the filename **must contain the substring `logo`** (e.g. `/logo/My_logo.svg`).
- Set in the `webserver` service env (Docker) or `paperless.conf`, then recreate the container.
- Copy the file into the volume first: `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg` then `docker compose up -d webserver`.

## Fork feature: Absolute date+time in document detail view (v1.7.4)
- Both dated panels in document detail always show an **exact timestamp** — never relative wording, never a date without a time.
  - **Notes** (`pngx-document-notes`) footer: `customDate:'longDate'` + `customDate:'shortTime'`.
  - **History** (`pngx-document-history`): same inline full date + time; old hover-only tooltip `<ng-template>` and `NgbTooltipModule` import removed.
- `customDate:'relative'` (the `INTERVALS` table in `custom-date.pipe.ts`) was the **only** source of relative wording (“Just now”, “Yesterday”, “Last week”) in the whole UI.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: added `shortTime: 'HH:mm'` to `FORMAT_TO_ISO_FORMAT` so time-only formats still show a time under the `iso-8601` date-display preference.
- Output is independent of the user’s *Date format* preference. Examples: `December 15, 2026 3:50 PM` (en-us), `15. Dezember 2026 15:50` (de-de), `2026-12-15 15:50` (iso-8601).
- Specs: `custom-date.pipe.spec.ts` (shortTime in en-US / iso-8601 / de-de), `document-notes.component.spec.ts`, `document-history.component.spec.ts`.
- Docs: current-state section “Absolute Date+Time in Document Detail” in `docs/rkc/ui-defaults.md`; bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`.

## Topbar / app-frame internals (basis for v1.7.5 branding)
- `src-ui/src/app/components/app-frame/app-frame.component.html` (~lines 7–26): `a.navbar-brand` containing the Paperless leaf SVG (inline, `width="1em" height="1.5em"`) plus a title block; `routerLink="/dashboard"`, `tourAnchor="tour.intro"`, and `ngClass` for `slim` / `col-auto col-md-3 col-lg-2 col-xxxl-1`.
- Custom title historically renders **two lines**: `.title` + `.byline` (`text-uppercase font-monospace`, `i18n` string `by Paperless-ngx`). `.byline` styled only in `app-frame.component.scss`.
- Navbar is **56 px** tall; `main { padding-top: 56px }` in `app-frame.component.scss`. Leaf (24 px) + brand `py-3` (32 px) = exactly 56 px, so enlarging the logo requires reducing brand padding.
- Slim sidebar mode: brand gets `slim`; a `padding-inline` tweak keeps a ~32 px mark within the existing `max-width: 50px`.
- Login page `src/documents/templates/paperless-ngx/base.html` has its **own** “by Paperless-ngx” byline (~lines 29 & 36) — independent of the topbar.
- 42 locale files `src-ui/src/locale/messages.*.xlf` are crowdin-managed; removing an `i18n` string leaves inert entries — leave them; next `ng extract-i18n` cleans up.

## Theme colour tokens (no JS needed for theme-aware marks)
- `src-ui/src/theme.scss` derives all tokens from `--pngx-primary` (h,s) + `--pngx-primary-lightness`: `--pngx-primary-lighten-10/30`, `--pngx-primary-darken-5/15/18/27`, `--pngx-primary-faded`, `--pngx-primary-text-contrast` (white on dark themes, `#212529` on light).
- `src-ui/src/app/services/settings.service.ts` (~464–477) writes the user/org theme colour into those two root vars.
- Navbar background is `bg-primary` = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))`, so a two-tone SVG mark can be driven purely by CSS fills.

## CasaDesk brand asset (source for topbar mark)
- External local file: `/Users/rob/dev/logos/clean/casadesk-cd.svg` — `viewBox="0 0 1024 1024"`, full-bleed `<circle r="512" fill="#4D2EAD">` + one compound `fill-rule="evenodd"` path (`#FBFDFC`) with cut-outs.
- Two separate fills (disc + glyph) → copy the two elements inline so CSS can colour both tones; a `mask-image` asset cannot.

## v1.7.5 topbar brand mark — implementation notes
- Goal: replace topbar Paperless leaf with the CasaDesk mark coloured from theme tokens, remove the “by Paperless-ngx” byline in the topbar, single-line app title.
- Recorded design decisions:
  1. Colour scheme — **A: disc `--pngx-primary-lighten-30`, glyph the exact theme colour**; B: disc `--pngx-primary-text-contrast`.
  2. Topbar logo behaviour — implemented v1.7.5: **uploaded logo wins when present**, else built-in CasaDesk mark (uploads also show on dashboard header/404/login).
  3. Byline removal scope — **topbar only**; login `base.html` remains independent.
  4. Sizing — **2rem (32 px) square mark, brand `py-3` → `py-2`, slim `padding-inline: .3rem`, title ~1.25rem / line-height 1 / ellipsis**.
- Phases: (1) validator fix + `src/documents/tests/samples/logo_with_viewbox.svg` + acceptance test; (2) new `src-ui/src/app/components/common/logo/brand-mark/` component (`pngx-brand-mark`, `@Input() height='2rem'`, scss fills, spec); (3) `app-frame` html/ts/scss edits; (4) locale housekeeping.
