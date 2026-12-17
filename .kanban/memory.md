# Project Memory — paperless-ngx fork (`rkc_custom`)

## Project identity
- Fork of **paperless-ngx** with customizations, referred to as `rkc_custom`.
- Backend under `src/` (Django app `documents`, project package `paperless`); frontend under `src-ui/` (Angular, TypeScript).
- Latest shipped customization marker: **v1.7.4**; **v1.7.5** (topbar brand mark) is in planning — planned, not yet implemented. Tracked in `RKC_CUSTOMIZATIONS.md`.
- Commits land on branch `rkc_custom` and are pushed (latest shipped: `1850ee65`, absolute date+time change).

## Fork feature: Application Title & Logo configuration
- Unlike stock upstream, this fork supports configuring **Application Title** and **Application Logo** from the UI.
- Precedence: **UI/DB values always win over env vars / `paperless.conf`**; env vars apply only when the corresponding UI value is empty.
- Enforcement in `src/documents/config_exchange` and `src/paperless/config.py`; the config page info text states the same.
- Title shows in the topbar/app header and login page.
- Uploaded logo is served on the login page to unauthenticated users and renders via `pngx-logo` (dashboard page header, 404 page) — it is **not** used in the top navbar, which keeps the built-in mark.

## Canonical answer — how to set the title/logo (asked repeatedly)
- Answer with **Option A (UI) first**, then **Option B (env)**; always state the precedence rule and the EXIF caveat. Reuse verbatim; do not re-investigate.

### Option A — UI (recommended)
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: extensions allowed `jpg / png / gif / svg`. Then **Save**.
- Uploaded logos are stored in the media volume at `media/logo/<file>` and served via `/logo/<filename>`.

### Option B — environment (only when the UI field is blank)
- `PAPERLESS_APP_TITLE` — plain text.
- `PAPERLESS_APP_LOGO` — path under the media dir's `logo/` subfolder; filename **must contain the substring `logo`** (e.g. `/logo/My_logo.svg` or `/logo/Atari_logo.svg`).
- Set in the `webserver` service env (Docker) or `paperless.conf`, then recreate the container.
- Copy the file first, e.g. `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg` then `docker compose up -d webserver`.

## Fork feature: Absolute date+time in document detail view (v1.7.4)
- Both dated panels in the document detail view always show an **exact timestamp** — never relative wording, never a date without a time.
  - **Notes** (`pngx-document-notes`) footer: `customDate:'longDate'` + `customDate:'shortTime'`.
  - **History** (`pngx-document-history`): same inline full date + time; old hover-only tooltip `<ng-template>` and `NgbTooltipModule` import removed.
- `customDate:'relative'` (the `INTERVALS` table in `custom-date.pipe.ts`) was the **only** source of relative wording ("Just now", "Yesterday", "Last week") in the whole UI; no longer used in the detail view.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: added `shortTime: 'HH:mm'` to `FORMAT_TO_ISO_FORMAT` so time-only formats still show a time under the `iso-8601` preference; other locales use their own short-time pattern.
- Output is independent of the user's *Date format* preference. Examples: `December 15, 2026 3:50 PM` (en-us), `15. Dezember 2026 15:50` (de-de), `2026-12-15 15:50` (iso-8601).
- Related specs: `custom-date.pipe.spec.ts` (shortTime in en-US / iso-8601 / de-de), `document-notes.component.spec.ts`, `document-history.component.spec.ts`.
- Docs: current-state section "Absolute Date+Time in Document Detail" in `docs/rkc/ui-defaults.md`; bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`.

## Topbar / app-frame internals (basis for v1.7.5 work)
- `src-ui/src/app/components/app-frame/app-frame.component.html` (~lines 7–26): `a.navbar-brand` containing the Paperless leaf SVG (inline, `width="1em" height="1.5em"` → 16×24 px) plus a title block; `routerLink="/dashboard"`, `tourAnchor="tour.intro"`, and `ngClass` for `slim` / `col-auto col-md-3 col-lg-2 col-xxxl-1` plus conditional `py-3` / `py-2`.
- Custom title today renders **two lines**: `.title` + `.byline` (`text-uppercase font-monospace`, `i18n` string `by Paperless-ngx`). `.byline` is styled only in `app-frame.component.scss` (media-scoped `.navbar-brand .byline`).
- Navbar is **56 px** tall; `main { padding-top: 56px }` in `app-frame.component.scss`. Leaf (24 px) + brand `py-3` (32 px) = exactly 56 px, so enlarging the logo requires reducing brand padding or the navbar grows and overlaps content.
- Slim sidebar mode: brand gets `slim`; a `padding-inline` tweak is needed to keep a ~32 px mark within the existing `max-width: 50px`.
- Login page `src/documents/templates/paperless-ngx/base.html` has its **own** "by Paperless-ngx" byline (~lines 29 & 36) — independent of the topbar.
- 42 locale files `src-ui/src/locale/messages.*.xlf` are crowdin-managed; removing an `i18n` string leaves inert entries (leave them; next `ng extract-i18n` cleans up).

## Theme colour tokens (no JS needed for theme-aware marks)
- `src-ui/src/theme.scss` derives all tokens from `--pngx-primary` (h,s) + `--pngx-primary-lightness`: `--pngx-primary-lighten-10/30`, `--pngx-primary-darken-5/15/18/27`, `--pngx-primary-faded`, `--pngx-primary-text-contrast` (white on dark themes, `#212529` on light).
- `src-ui/src/app/services/settings.service.ts` (~464–477) writes the user/org theme colour into those two root vars.
- Navbar background is `bg-primary` = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))`, so a two-tone SVG mark can be driven purely by CSS fills.

## Known bug: SVG logo upload rejects `viewBox`
- `src/paperless/validators.py::reject_dangerous_svg` lowercases tag/attribute names but compares against whitelists holding **camelCase** names → any SVG using `viewBox`, `preserveAspectRatio`, `gradientTransform`, `gradientUnits` (and tags `linearGradient`, `radialGradient`, `clipPath`) is rejected with 400.
- lxml reports `xlink:href` as `{http://www.w3.org/1999/xlink}href`, which is also rejected.
- Existing test to mirror: `test_api_rejects_malicious_svg_logo` in `src/documents/tests/test_api_app_config.py`.
- Planned fix: precomputed lowercase whitelist sets (`_ALLOWED_SVG_TAGS_LOWER`, `_ALLOWED_SVG_ATTRIBUTES_LOWER`) + xlink namespace normalisation; dangerous tags/attrs and `javascript:` still rejected; error messages keep original casing.

## CasaDesk brand asset (source for topbar mark)
- External local file: `/Users/rob/dev/logos/clean/casadesk-cd.svg` — `viewBox="0 0 1024 1024"`, full-bleed `<circle r="512" fill="#4D2EAD">` + one compound `fill-rule="evenodd"` path (`#FBFDFC`) with cut-outs.
- Two separate fills (disc + glyph) → copy the two elements inline so CSS can colour both tones; a `mask-image` asset cannot.

## Key file locations
- `src/paperless/settings.py` (~1388-1389): `APP_TITLE` / `APP_LOGO` resolution.
- `src/paperless/models.py` (~181): `app_logo` field, `upload_to="logo/"`, extension whitelist.
- `src/documents/context_processors.py`: injects title/logo into templates.
- `src/paperless/urls.py` (~276) + `src/documents/views.py` (~3332): `/logo/<filename>` route, served as file download/attachment.
- `src/paperless/validators.py`: SVG whitelists + `reject_dangerous_svg`.
- `src-ui/src/app/data/paperless-config.ts` (~170-183): UI config keys for title/logo.
- `src-ui/src/app/components/app-frame/`: topbar markup, styles, component.
- `src-ui/src/app/components/common/logo/`: existing `logo/` component (pattern for a new `brand-mark/`).
- `src-ui/src/app/pipes/custom-date.pipe.ts`: `INTERVALS`, `FORMAT_TO_ISO_FORMAT`.
- `src-ui/src/app/components/document-notes/`, `document-history/`: detail-view dated panels.
- `src-ui/src/theme.scss`: theme token derivation.
- `docs/rkc/ui-defaults.md`: current-state fork UI docs; `docs/rkc/*.md` per-topic docs.

## Pending work — v1.7.5 topbar brand mark (**plan delivered, awaiting approval; no files modified**)
- Goal: replace the topbar Paperless leaf with the CasaDesk mark coloured from theme tokens, remove the "by Paperless-ngx" byline in the topbar, single-line app title.
- Analysis + 5-phase plan were presented to the user; **no reply yet** — do not start editing until approved. If the user answers "approve as-is", use the recommended options below.
- Open decisions asked of the user (recommendations in bold):
  1. Colour scheme — **A: disc `--pngx-primary-lighten-30`, glyph the exact theme colour**; B: disc `--pngx-primary-text-contrast`.
  2. Whether topbar honours an uploaded logo — **A: no, always the built-in CasaDesk mark** (uploads still show on dashboard header/404/login); B: uploaded logo wins in topbar, mark as fallback.
  3. Byline removal scope — **topbar only** vs. also login `base.html`.
  4. Sizing — **2rem (32 px) square mark, brand `py-3` → `py-2`, slim `padding-inline: .3rem`, title ~1.25rem / line-height 1 / ellipsis**.
- Plan phases:
  1. Backend: lowercase whitelist sets + xlink normalisation in `reject_dangerous_svg`; new sample `src/documents/tests/samples/logo_with_viewbox.svg`; new test `test_api_accepts_svg_logo_with_viewbox` (PATCH → 200, `/logo/…` serves `image/svg+xml`).
  2. New component `src-ui/src/app/components/common/logo/brand-mark/` — ts (`pngx-brand-mark`, `@Input() height = '2rem'`, square, mirrors `LogoComponent.height`), html (CasaDesk SVG inline, `width`/`height` attrs dropped, `<circle class="disc">` + `<path class="glyph" fill-rule="evenodd">`), scss (theme-token fills), spec (one `svg`, both shapes, height input).
  3. `app-frame.component.html` (brand mark + single-line `.custom-title`, byline span removed, plain `py-2`), `.ts` (register `BrandMarkComponent`), `.scss` (drop `.byline`, add `.custom-title` sizing/ellipsis, slim padding fix, mobile tweak; keep existing `<345px` media rule).
  4. Locale housekeeping — **recommended: leave the xlf entries**.
  5. Docs: new `docs/rkc/app-branding.md`, `RKC_CUSTOMIZATIONS.md` bullet + v1.7.5 entry + doc-reference row + review-key-files additions, `STRUCTURE.md`, `IMPLEMENT.md`, `TODO.md`.
- Explicitly out of scope unless re-scoped: login page `base.html`, dashboard/404 `pngx-logo` wordmark, `docs/configuration.md`, `paperless/models.py`, title/logo precedence logic.

## Gotchas
- Logo file is served publicly on the login page → **strip EXIF** metadata before uploading.
- Docker: adding/copying a logo requires copying into the `webserver` container's media path and recreating/restarting `webserver`; env-only changes also need a container recreate.
- Changing `PAPERLESS_APP_LOGO` / `PAPERLESS_APP_TITLE` has **no effect** once a value was saved via the UI.
- Any SVGs must avoid `viewBox`-adjacent attributes until the validator fix lands (currently 400). `svg` uploads still pass for SVGs without camelCase attributes/tags.
- `src-ui/node_modules` is absent in this working checkout; `pnpm install` is cut off at the **30 s** shell limit. Jest suites were not run for the date+time change (only a clean `tsc` syntax check).
- No Python venv/deps detectable in this worktree either — Django tests / `manage.py check` should be treated as requiring approval/setup.
- Running installs/tests/builds requires the user's explicit go-ahead — repo rules forbid unprompted execution.
- If asked to run the date+time specs: `pnpm install` then `pnpm exec jest src/app/pipes/custom-date.pipe.spec.ts src/app/components/document-notes/document-notes.component.spec.ts src/app/components/document-history/document-history.component.spec.ts` (ideally from the main checkout with `node_modules`).

## Working conventions observed
- Heavily recurring request: "how do I set the app title/logo?" — answer UI path first, env vars second, mention precedence + EXIF caveat; reuse the same answer.
- **Customization protocol**: every change wrapped in `<!-- RKC: … -->` / `// RKC: …` / `# RKC: …` … `/end RKC edit` comment blocks; one paragraph in `RKC_CUSTOMIZATIONS.md` + full detail in `docs/rkc/<topic>.md`; add a version entry; current-state wording only.
- **Documentation bookkeeping is mandatory** per customization: current-state section in `docs/rkc/*.md`, at-a-glance bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`, then reset `IMPLEMENT.md`/`TODO.md`. `STRUCTURE.md` only changes when files/folders are added or removed.
- Keep `TODO.md` *Future improvements* accurate for deferred work (e.g. unrun tests).
- Read-only investigation is the norm for first contact: present analysis + plan + explicit numbered decisions, **do not modify files** until approved. Report before/after behavior and validation status explicitly.
- Validation style: cheap always-safe checks (e.g. `python3 -c "import ast; ast.parse(...)"`, `tsc --noEmit` when deps exist) up front; anything needing a toolchain is requested from the user first, with a manual QA checklist (default theme, custom light theme e.g. yellow, dark mode, slim sidebar, long app title, logo upload) proposed instead.
