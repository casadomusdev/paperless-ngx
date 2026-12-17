# Project Memory — paperless-ngx fork (`rkc_custom`)

## Identity & repo state
- Fork of **paperless-ngx** with customizations, referred to as `rkc_custom`.
- Backend under `src/` (Django app `documents`, project package `paperless`); frontend under `src-ui/` (Angular, TypeScript).
- Worktrees live at `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id: `6684e`).
- Version markers tracked in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view.
  - **v1.7.5** — branding / topbar mark / SVG `viewBox` validator fix; also `config_init`.
- v1.7.5 code + tests + docs are **implemented in the working tree**, but may be uncommitted/unlanded — confirm `RKC_CUSTOMIZATIONS.md` version entries and commit state before calling it shipped.
- Commit hashes vary by worktree/session — **re-verify with `git log` / `git ls-remote` before quoting as shipped**.
  - Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
  - No `export/` dir in any of those trees.
- Commits land on branch `rkc_custom` and are pushed. Latest previously quoted shipped hash: `1850ee65` (absolute date+time change); re-verify.
- No new env vars for recent work → `docs/rkc/environment-variables.md` unchanged.

## Agent-behaviour rules (learned from repeated failure — highest priority)
- **Do not re-present plans, status reports, or findings tables.** The `config_init` plan was delivered ~47× verbatim with zero files modified; the “everything is in place except the bundle” report was posted ~12× identically, plus 7 more copies with no code change. Restating — including variants ending “Confirm the plan (and 1–7)” — is a defect, not progress.
- When blocked only on user input: state the open items **once, compactly** (what is needed + where to put it + what happens next), then **stop and wait**. No regenerated file tables, phase breakdowns, validation recaps, or re-confirmation prompts.
- Never claim work is complete/shipped/uncommitted-written without re-verifying `git log` / `git status` / files on disk.
- Do not read the user's main checkout; treat it as inaccessible.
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
- Validation style: cheap always-safe checks up front (e.g. `ast.parse`, `tsc --noEmit` when deps exist); anything needing a toolchain is requested from the user first, with a manual QA checklist (default theme, custom light theme, dark mode, slim sidebar, long app title, logo upload) proposed instead.

## Fork feature: Application Title & Logo configuration
- Unlike stock upstream, the fork supports configuring **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**. Env vars apply only when the corresponding UI value is empty.
- Enforcement lives in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text states the same.
- Title shows in the topbar/app header and on the login page.
- Uploaded logo is served on the login page to unauthenticated users and renders via `pngx-logo` (dashboard page header, 404 page).
- Top navbar history: kept the built-in mark before v1.7.5; since v1.7.5 it shows the uploaded logo when present, otherwise the built-in CasaDesk mark. (Earlier planning had recommended always using the built-in CasaDesk mark; implemented behaviour is upload-wins.)

### Canonical answer — how to set the title/logo (asked repeatedly; reuse, don’t re-investigate)
Answer with **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat. Reuse verbatim.

#### Option A — UI (recommended)
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: image upload. Fork docs/ancestor list allowed extensions `jpg / png / gif / svg`; quote the config page's stated formats/size limit rather than guessing.
- Then **Save**.
- Persisted in the `ApplicationConfiguration` singleton and **overrides any env var**.
- Uploaded logos are stored in the media volume at `media/logo/<file>` and served via the `/logo/<filename>` route.
- Title shows in the app header and login page; logo shows in the topbar (v1.7.5+), header/dashboard, and login page.
- **EXIF caveat**: images carrying EXIF orientation may render rotated; strip/normalise EXIF (or re-save) before uploading, because the logo is served publicly on the login page.

#### Option B — environment (only when the UI field is blank)
- `PAPERLESS_APP_TITLE` — plain text.
- `PAPERLESS_APP_LOGO` — path under the media dir’s `logo/` subfolder; the filename **must contain the substring `logo`** (e.g. `/logo/My_logo.svg` or `/logo/Atari_logo.svg`).
- Set in the `webserver` service env (Docker) or `paperless.conf`, then recreate the container.
- Copy the file into the volume first, e.g.:
  `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg` then `docker compose up -d webserver`.

## Fork feature: Absolute date+time in document detail view (v1.7.4)
- Both dated panels in the document detail view always show an **exact timestamp** — never relative wording, never a date without a time.
  - **Notes** (`pngx-document-notes`) footer: `customDate:'longDate'` + `customDate:'shortTime'`.
  - **History** (`pngx-document-history`): same inline full date + time; old hover-only tooltip `<ng-template>` and `NgbTooltipModule` import removed.
- `customDate:'relative'` (the `INTERVALS` table in `custom-date.pipe.ts`) was the **only** source of relative wording (“Just now”, “Yesterday”, “Last week”) in the whole UI; no longer used in the detail view.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: added `shortTime: 'HH:mm'` to `FORMAT_TO_ISO_FORMAT` so time-only formats still show a time under the `iso-8601` date-display preference; other locales use their own short-time pattern.
- Output is independent of the user’s *Date format* preference. Examples: `December 15, 2026 3:50 PM` (en-us), `15. Dezember 2026 15:50` (de-de), `2026-12-15 15:50` (iso-8601).
- Related specs: `custom-date.pipe.spec.ts` (shortTime in en-US / iso-8601 / de-de), `document-notes.component.spec.ts`, `document-history.component.spec.ts`.
- Docs: current-state section “Absolute Date+Time in Document Detail” in `docs/rkc/ui-defaults.md`; bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`.

## Topbar / app-frame internals (basis for v1.7.5 branding)
- `src-ui/src/app/components/app-frame/app-frame.component.html` (~lines 7–26): `a.navbar-brand` containing the Paperless leaf SVG (inline, `width="1em" height="1.5em"`) plus a title block; `routerLink="/dashboard"`, `tourAnchor="tour.intro"`, and `ngClass` for `slim` / `col-auto col-md-3 col-lg-2 col-xxxl-1`.
- Custom title historically renders **two lines**: `.title` + `.byline` (`text-uppercase font-monospace`, `i18n` string `by Paperless-ngx`). `.byline` is styled only in `app-frame.component.scss` (media-scoped `.navbar-brand .byline`).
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
  2. Topbar logo behaviour — earlier recommendation was always the built-in CasaDesk mark; implemented v1.7.5 behaviour is **uploaded logo wins when present**, else built-in CasaDesk mark (uploads also show on dashboard header/404/login).
  3. Byline removal scope — **topbar only**; login `base.html` remains independent.
  4. Sizing — **2rem (32 px) square mark, brand `py-3` → `py-2`, slim `padding-inline: .3rem`, title ~1.25rem / line-height 1 / ellipsis**.
- Planned/implemented phases:
  1. Validator fix + `src/documents/tests/samples/logo_with_viewbox.svg` + acceptance test.
  2. New `src-ui/src/app/components/common/logo/brand-mark/` component (`pngx-brand-mark`, `@Input() height='2rem'`, scss fills, spec).
  3. `app-frame` html/ts/scss edits.
  4. Locale housekeeping — leave xlf entries.
  5. Docs: new `docs/rkc/app-branding.md`, `RKC_CUSTOMIZATIONS.md` bullet + v1.7.5 entry + doc-reference row, `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.
- Explicitly out of scope unless re-scoped: login page `base.html`, dashboard/404 `pngx-logo` wordmark, `docs/configuration.md`, `paperless/models.py`, title/logo precedence logic.

## Known bug: SVG logo upload rejects `viewBox` (fixed in v1.7.5 working tree)
- `src/paperless/validators.py::reject_dangerous_svg` lowercases tag/attribute names but compares against whitelists holding **camelCase** names → any SVG using `viewBox`, `preserveAspectRatio`, `gradientTransform`, `gradientUnits` (and tags `linearGradient`, `
