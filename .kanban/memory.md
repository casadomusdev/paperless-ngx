# Project Memory — paperless-ngx fork (`rkc_custom`)

## Identity & state
- Fork of **paperless-ngx** with customizations (`rkc_custom`). Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent `6684e`).
- Commit hashes vary per worktree/session — **re-verify with `git log` / `git ls-remote` before quoting one as shipped**. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`; **no `export/` dir in any of those trees**.
- **v1.7.4** (absolute date+time in document detail) and **v1.7.5** (application branding / topbar mark / SVG `viewBox` validator fix) are **implemented in the working tree**, docs updated; confirm `RKC_CUSTOMIZATIONS.md` version entries / commit state before calling them shipped.
- No new env vars for recent work → `docs/rkc/environment-variables.md` unchanged.

## Landing workflow & bookkeeping
- Land via `task_land`; `IMPLEMENT.md` (goal/analysis/plan) and `TODO.md` (phased checklists) are **reset at completion**.
- Doc convention per fork feature: `RKC_CUSTOMIZATIONS.md` (bullet + version entry + doc-reference row), a current-state doc under `docs/rkc/`, plus `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.

## Agent-behaviour rules (learned from repeated failure)
- **Do not re-present plans.** The `config_init` plan has been delivered verbatim **~29 times** with **zero files modified** — restating it is a defect, not progress.
- When a plan is blocked only on user input: state the open decisions **once, compactly**, then **stop and wait** — no regenerated findings tables, file lists, or phase breakdowns.
- Never claim work complete/shipped without re-verifying `git log` / files on disk.

## Fork feature: Application Title & Logo
- Unlike upstream, the fork configures **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**; env vars apply only when the UI value is empty. Enforced in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text states the same.
- Title shows in the topbar/app header and login page. Uploaded logo serves to unauthenticated users on the login page and renders via `pngx-logo` (dashboard header, 404 page). The top navbar historically kept the built-in mark; since v1.7.5 it shows the uploaded logo when present, else the built-in CasaDesk mark.

### Canonical answer — how to set title/logo (asked repeatedly)
Answer **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat. Reuse verbatim; don't re-investigate.

**Option A — UI (recommended)**
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**. **Application Logo**: `jpg / png / gif / svg`. Then **Save**.
- Logos stored in the media volume at `media/logo/<file>`, served via `/logo/<filename>`.

**Option B — environment (only when the UI field is blank)**
- `PAPERLESS_APP_TITLE` — plain text.
- `PAPERLESS_APP_LOGO` — path under the media dir's `logo/` subfolder; filename **must contain the substring `logo`** (e.g. `/logo/My_logo.svg`).
- Set in the `webserver` service env (Docker) or `paperless.conf`, then recreate the container: `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg` then `docker compose up -d webserver`.

## v1.7.4 — absolute date+time in document detail
- Both dated panels in the document detail view always show an **exact timestamp** — never relative wording, never a date without a time.
  - **Notes** (`pngx-document-notes`) footer: `customDate:'longDate'` + `customDate:'shortTime'`.
  - **History** (`pngx-document-history`): same inline full date + time; old hover-only tooltip `<ng-template>` and `NgbTooltipModule` import removed.
- `customDate:'relative'` (the `INTERVALS` table in `custom-date.pipe.ts`) was the **only** source of relative wording ("Just now", "Yesterday", "Last week"); no longer used in the detail view.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: added `shortTime: 'HH:mm'` to `FORMAT_TO_ISO_FORMAT` so time-only formats still show a time under the `iso-8601` preference; other locales use their own short-time pattern.
- Output independent of the user's *Date format* preference: `December 15, 2026 3:50 PM` (en-us), `15. Dezember 2026 15:50` (de-de), `2026-12-15 15:50` (iso-8601).
- Specs: `custom-date.pipe.spec.ts` (shortTime in en-US / iso-8601 / de-de), `document-notes.component.spec.ts`, `document-history.component.spec.ts`.
- Docs: "Absolute Date+Time in Document Detail" in `docs/rkc/ui-defaults.md`; bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`.

## v1.7.5 — application branding
- Topbar brand is the new **`pngx-brand-logo`** component in `src-ui/src/app/components/common/logo/brand-logo/`.
  - Uploaded logo (Configuration → General) wins: 2rem high, `object-fit: contain`, capped at 12rem width.
  - Otherwise the built-in **CasaDesk mark**: `viewBox="0 0 1024 1024"`, disc filled `var(--brand-backdrop)`, glyph filled `var(--brand-ink)` — both tones follow the theme colour with no JS.
- Topbar title is a single-line `.custom-title` (1.25rem, 1.1rem at ≤575px, `line-height: 1`, ellipsis + `title` tooltip).
- "by Paperless-ngx" byline gone from **both** topbar and login page (`base.html` + `base.css`).
- Brand padding `py-2` (slim mode: `0.3rem` inline padding, logo capped 2rem) so the navbar stays 56 px.
- Shared helper `appLogoUrl()` in `src-ui/src/app/utils/app-logo.ts`, used by `LogoComponent` and `BrandLogoComponent` (replaces the duplicated `apiBaseUrl` replace regex).
- Current-state doc: `docs/rkc/app-branding.md` plus `RKC_CUSTOMIZATIONS.md` bullet + v1.7.5 entry + doc-reference row + review-key-files additions, and updates to `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.
- Out of scope unless re-scoped: dashboard/404 `pngx-logo` wordmark, `docs/configuration.md`, `paperless/models.py`, title/logo precedence logic.

### v1.7.5 palette — variant 2 (final; supersedes the lighten-30 scheme)
- `--brand-backdrop` = `var(--pngx-primary-text-contrast)` (the topbar's own contrast text colour: `#abb2bf` on dark theme colours, `#212529` on light ones) paints the **disc** of the built-in mark and the **first shape** of an uploaded SVG.
- `--brand-ink` = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))` (exact theme colour) paints the **glyph** and **every later shape**; `brand-stroke` is the stroke class.
- User chose this as "variant 2" after rejecting the first attempt (disc = theme hue lightened 30%, glyph = theme colour), which made the glyph equal the navbar colour and look like a hole — **do not reintroduce it**.

### v1.7.5 uploaded-SVG repaint (not shown as-is)
- `pngx-brand-logo` fetches the logo URL and calls `themedSvgMarkup()` from `src-ui/src/app/utils/svg-theme.ts`, which rebuilds the file from a **whitelist** (shapes, `g`, geometry attributes; `script`/`href`/`foreignObject`/`defs`/gradients/`clipPath`/`use` dropped).
- Paints in **document order**: first shape = backdrop, all later shapes = ink; stroke shapes stay unfilled and get `brand-stroke`.
- Markup injected via `[innerHTML]` + the existing `safeHtml` pipe; styled through `:host ::ng-deep`.
- Fallbacks: non-SVG uploads and SVGs that fail to fetch/re-render use the uploaded `<img>`; the built-in mark shows while loading.
- Resolved plan decisions (don't re-litigate): uploaded logo **does** win in the topbar with CasaDesk fallback (earlier "built-in only" plan superseded); byline removal covered topbar **and** login page; mark 2rem with `py-2`; slim-mode inline padding fix; locale `.xlf` inert entries **left in place** (next `ng extract-i18n` cleans up).

## Topbar / app-frame internals
- `src-ui/src/app/components/app-frame/app-frame.component.html` (~lines 7–26): `a.navbar-brand` with brand component / leaf SVG plus a title block; `routerLink="/dashboard"`, `tourAnchor="tour.intro"`, `ngClass` for `slim` / `col-auto col-md-3 col-lg-2 col-xxxl-1` plus conditional `py-3` / `py-2` (now `py-2`). Legacy inline leaf: `<svg width="1em" height="1.5em">` → 16×24 px.
- Pre-v1.7.5 the custom title was two lines: `.title` + `.byline` (`text-uppercase font-monospace`, i18n `by Paperless-ngx`), `.byline` styled only in `app-frame.component.scss`; both `.byline` and its styles dropped.
- Navbar is **56 px**; `main { padding-top: 56px }` in `app-frame.component.scss`. Leaf (24 px) + brand `py-3` (32 px) = exactly 56 px, so a larger mark requires reducing brand padding or content overlaps.
- Slim sidebar mode: brand gets `slim`; a `padding-inline` tweak keeps the ~32 px mark within `max-width: 50px`.
- Login page `src/documents/templates/paperless-ngx/base.html` had its **own** byline (~lines 29 & 36), independent of the topbar; removed in v1.7.5 along with `base.css` styling.
- 42 locale files `src-ui/src/locale/messages.*.xlf` are crowdin-managed; removing an `i18n` string leaves inert entries (leave them; next `ng extract-i18n` cleans up).

## Theme colour tokens (no JS needed for theme-aware marks)
- `src-ui/src/theme.scss` derives all tokens from `--pngx-primary` (h,s) + `--pngx-primary-lightness`: `--pngx-primary-lighten-10/30`, `--pngx-primary-darken-5/15/18/27`, `--pngx-primary-faded`, `--pngx-primary-text-contrast` (white on dark themes, `#212529` on light).
- `src-ui/src/app/services/settings.service.ts` (~464–477) writes the user/org theme colour into those two root vars.
- Navbar background is `bg-primary` = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))`, so a two-tone SVG mark is driven purely by CSS fills referencing those variables in `fill`/`stroke`.

## SVG logo validation (`viewBox` bug, fixed in v1.7.5)
- Original bug: `src/paperless/validators.py::reject_dangerous_svg` lowercased tag/attribute names but compared against **camelCase** whitelists → any SVG using `viewBox`, `preserveAspectRatio`, `gradientTransform`, `gradientUnits` (and tags `linearGradient`, `radialGradient`, `clipPath`) was rejected with 400. lxml reports `xlink:href` as `{http://www.w3.org/1999/xlink}href`, also rejected.
- Fix: case-insensitive whitelists (`ALLOWED_SVG_TAGS_LOWER`, `ALLOWED_SVG_ATTRIBUTES_LOWER`) plus lxml xlink-namespace normalisation, so `viewBox` / `preserveAspectRatio` / `gradientTransform` / `xlink:href` pass while `<script>`, event handlers and `javascript:` URIs stay rejected. Error messages keep original casing.
- Tests: `src/paperless/tests/test_validators.py` and `test_api_accepts_svg_logo_with_viewbox` (PATCH → 200, `/logo/…` serves `image/svg+xml`; sample `src/documents/tests/samples/logo_with_viewbox.svg`). Mirror existing `test_api_rejects_malicious_svg_logo` in `src/documents/tests/test_api_app_config.py`.
- Legacy gotcha: SVGs without camelCase attributes/tags always uploaded fine; only `viewBox`-adjacent attributes were affected (now fixed).

## CasaDesk brand asset (source for topbar mark)
- External local file: `/Users/rob/dev/logos/clean/casadesk-cd.svg` — `viewBox="0 0 1024 1024"`, full-bleed `<circle r="512" fill="#4D2EAD">` + one compound `fill-rule="evenodd"` path (`#FBFDFC`) with cut-outs.
- Two separate fills (disc + glyph) → both elements copied inline so CSS can colour both tones; a `mask-image` asset cannot.

## Config exchange internals (existing machinery)
- `src/documents/config_exchange/`; docs in `docs/rkc/config-export-import.md`.
  - `exporter.py`: `ConfigExporter.run(target)` → bundle dir (`config.json`, `metadata.json`, `assets/`) or zip (`--zip --zip-name default-config` → `default-config.zip`).
  - `importer.py`: `ConfigImporter(...).run(source)` accepts a **directory or a `.zip`**; idempotent merge.
  - `strategies.py::_clear_config`: `clear=True` wipes tags/doctypes/correspondents/storage paths/custom fields/saved views/workflows/mail accounts/rules/groups **inside the import transaction**; keeps `UiSettings` and the `ApplicationConfiguration` singleton (overwritten anyway).
  - Registry holds 17 config models; ids reused where free; workflows/mail rules force-disabled unless `keep_enabled`.

## `config_init` reset command — PLANNED ONLY, no code written
- Analysis/plan presented **~29 times verbatim**, **zero files modified**. **Do not re-present or re-derive it.** Ask only for sign-off on the 7 decisions + delivery of the bundle (phase 0); then stop.
- Intended shape: a **thin guarded CLI wrapper around `ConfigImporter(clear=True)`** on a bundle shipped with the code — not a new import engine.
- Signature: `config_init [source] [--dry-run] [--passphrase] [--owner] [--ui-settings-user] [--no-preserve-ids] [--disable-automations] [--no-input] [--no-progress-bar]`.
- Behaviour: resolve bundle (positional or shipped default) → banner with bundle path + `metadata.json` version + caveats (**tags detach from existing documents**, **group memberships not restored**) → typed `reset` confirmation unless `--dry-run`/`--no-input` → run importer (its progress lines are the summary) → trailing reminder (users untouched, foreign `UiSettings` skipped, ids reused so `AI_OCR_TAG_ID` & co. keep working).
- Deliberate divergence from `config_importer`: **automations keep the enabled state recorded in the bundle** (`--disable-automations` opt-out), since the shipped bundle is version-controlled/reviewed.

### Bundle location decision (settled by evidence)
- `export/default-config.zip` does not exist on origin, and `export/` can **never** ship: `.gitignore` line 94 `/export/` and `.dockerignore` line 21 `./export`; it would be absent from the Docker image.
- Bundle must live under `src/` (`COPY ./src ./` in Dockerfile): **`src/documents/config_exchange/defaults/default-config.zip`** (tracked, ships in image, importable by command + tests). `uv` runs from `src/` in place; no `check-added-large-files` pre-commit hook, so a zip is acceptable.
- Regeneration recipe: `config_exporter ../export --zip --zip-name default-config`, copy into `src/documents/config_exchange/defaults/`, commit.

### Planned files
- Python: `src/documents/config_exchange/defaults.py` (new, constants + `resolve_default_bundle()`), `src/documents/management/commands/config_init.py` (new, ~110 lines), the bundle zip (new), `src/documents/tests/test_config_init.py` (new).
- Docker: add `config_init` to the `docker/install_management_commands.sh` loop; new `docker/rootfs/usr/local/bin/config_init` (755, generated wrapper).
- Docs: new section in `docs/rkc/config-export-import.md` (incl. bundle regeneration steps); `RKC_CUSTOMIZATIONS.md` paragraph + version entry + doc row; `STRUCTURE.md`.
- Phases: 0 bundle obtain+audit (needs user) → 1 code → 2 tests → 3 docs → 4 `task_land`.
- Tests planned: shipped bundle is a valid zip with `config.json` records; `--no-input --source <temp export>` proves `clear` semantics; `--dry-run` changes nothing; confirmation refusal raises `CommandError`; `--disable-automations` honored.

### Open decisions (awaiting user; do not re-argue)
1. How to deliver the bundle (recommended: copy to `/Users/rob/.cline/worktrees/6684e/paperless-ngx/export/default-config.zip`
