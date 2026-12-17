# Project Memory — paperless-ngx fork (`rkc_custom`)

## Current state / open items
- **Blocker #1 (v1.7.5 `config_init`):** `src/documents/config_exchange/defaults/default-config.zip` is missing from this and every worktree. Never tracked in git; unrecoverable from history. All `config_init` code is written but **uncommitted**.
  - **Standing ask (state once, never repeat):** user places the zip at `export/default-config.zip` (git-ignored, safe; `.dockerignore` excludes it from images) or at `src/documents/config_exchange/defaults/default-config.zip`, then gives go-ahead to land it after the secrets/bundle audit.
- **Open item #2 (v1.7.6 post-consume re-run):** analysis + plan only; **awaiting approval of D1–D7**. Nothing written. If approval arrives without answers, use the stated defaults.
- **Open item #3 (v1.7.5 topbar brand mark + SVG `viewBox` fix):** code **partially written**; user originally chose mapping **A** + **2B**, then code review reopened **2 decisions** (colour variant 1–4; uploaded-logo-in-topbar behaviour). Earlier analysis-only list had **4 decisions** (colour scheme A/B, uploaded-logo A/B, byline-removal scope, mark sizing) with recommended defaults if no answer: **A / A / topbar only / 2rem mark with `py-2`**; byline **topbar only** and **2rem** sizing remain unchanged. Nothing else written/landed. See Branding.
- **Repetition status:** all reports emitted many hundreds of times. **Treat repeats as confirmation, never as new information.** A batch containing only repeats requires no re-derivation and no re-report.
  - Post-consume findings/plan: ≥181 cumulative repeats across dozens of batches (~+4/batch; 45th consecutive repeat batch); latest recorded 4 byte-identical copies, zero files modified, zero tool calls, no new instruction/evidence. One later batch contained **no** post-consume copy; recent/latest batches are branding-only.
  - Branding analysis/plan (4 decisions + Phase 1–5 plan): re-emitted byte-identically across **≥24 consecutive batches** (earlier counts ≥23, ≥22, ≥21, ≥20 … down to ≥5 recorded). Latest batch = **4 byte-identical copies**, zero files modified, zero tool calls, no new instruction/evidence, no new facts; branding-only; content matches memory exactly (no amendments to the 4 decisions or the plan).
  - Branding-preview message (“I opened `brand-preview.html`…”, variant table 1–4, weaknesses #1/#2, “change the two `fill` declarations”, the 2 decisions) re-emitted **8–9 byte-identical times in the latest batch → ≥17 cumulative**; branding-only, zero files modified, zero tool calls, no new instruction/evidence, content fully matches memory.
- **Reproduce-none rule:** never emit again:
  - (a) the `config_init` blocker report: opener “Everything is in place except one thing…”, “Where the zip actually is”, `git show --raw 4a5ef70d8` evidence block, implementation file table, delivery semantics, validation recap, secrets note, closing “Two things I need from you: (1)…(2)…”.
  - (b) Reprocess findings + entry-point table + Phase 1–5 plan + alternatives table + risk list + D1–D7 table.
  - (c) branding findings/plan (topbar markup walk-through, brand geometry / 56 px navbar math, theme-token enumeration, `validators.py` lowercasing walk-through, logo description, Phase 1–5 plan, 4-decision list) **and** the `brand-preview.html` message (variant table, weaknesses #1/#2, “change the two `fill` declarations”). Summarise branding in **one line** at most: *“Branding: `brand-logo` component + topbar rewrite + `validators.py` viewBox fix + docs; pending = colour variant 1–4 and uploaded-logo-in-topbar behaviour.”*
- If nothing changed: reply **one line or nothing**. If user says “still blocked”, do not resend the report; re-asking/re-reporting is a defect.

## Identity & repo state
- Fork of **paperless-ngx**, branded `rkc_custom`. Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript, standalone components, control-flow `@if`).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id `6684e`).
- Version markers in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view (landed; earlier quoted hash `1850ee65` — re-verify).
  - **v1.7.5** — branding / topbar mark / SVG `viewBox` validator fix; `config_init` + default config bundle.
  - **v1.7.6** — *proposed* post-consume re-run action (not implemented; numbering is decision D5, default v1.7.6).
- v1.7.5 work (branding + `config_init`) status is inconsistent: reported implemented in a working tree but **NOT landed**; branding later re-presented as analysis-only, now some branding code present. **Re-verify `git status` / `git log` / `RKC_CUSTOMIZATIONS.md` before calling anything shipped.**
- Commits land on branch `rkc_custom` and are pushed. Hashes vary by worktree/session — re-verify with `git log` / `git ls-remote` before quoting. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
- **Red herring:** commit `4a5ef70` (“[ADD] default config”) is only a file-mode change to `scripts/cbp_doc_ai_post_consume.py`; it does not contain the zip.
- No `export/` directory in remote trees; no `*.zip` blob in history except `src/documents/tests/samples/simple.zip`.
- `.gitignore` hides `/export/` (`git add export/…` silently no-ops) and `.dockerignore` excludes `./export` (force-add never reaches image) — shipped assets must live under a tracked, non-ignored path.
- No new env vars in recent work → `docs/rkc/environment-variables.md` unchanged.

## Branding / SVG work

### Decisions
- User originally chose mapping **A** (disc = `--pngx-primary-lighten-30`; glyph = `hsl(var(--pngx-primary), var(--pngx-primary-lightness))`) and **2B** (uploaded logo wins in topbar).
- Code review of A exposed two weaknesses: the glyph equals the **navbar colour**, so the mark reads as a light disc with a hole; and under 2B an uploaded SVG renders in its own colours with **no theme tint**.
- **Pending decisions (latest state):**
  1. **Colour variant** — 1 = disc +30 % lightness / glyph theme colour (current code); 2 = disc `--pngx-primary-text-contrast` / glyph theme; 3 = disc theme colour / glyph contrast colour; 4 = disc +30 % lightness / glyph contrast colour; or a custom mapping.
  2. **Uploaded logo in topbar** — keep 2B (upload wins, uncoloured; built-in only as fallback) or force the built-in theme-coloured mark always (uploads then only affect login page, dashboard, 404). Recolouring an uploaded SVG would need inlining it and stripping fills — separate scope, must be requested.
- Unchanged defaults: byline removal **topbar only**; mark **2rem** with `py-2`, slim `padding-inline: .3rem`, title ~1.25rem / `line-height: 1` / ellipsis.
- Earlier recommended defaults if no answer: **A / A / topbar-only / 2rem**.

### State of the code
- Some branding code exists in the working tree as **`brand-logo`** (e.g. `brand-logo.component.scss` with `.disc` / `.glyph` fills) — earlier plan said `brand-mark` / `<pngx-brand-mark>`; **verify actual component name/path with `git status` before editing**.
- Throw-away `brand-preview.html` sits in the worktree root (renders the 2rem mark inside a real 56 px navbar for three theme colours, variants side by side) — **delete before landing**.
- Everything else (backend validator fix, topbar markup rewrite, tests, docs) still to be confirmed/landed.

### Durable facts
- Topbar brand lives in `src-ui/src/app/components/app-frame/app-frame.component.html` (~lines 7–26): inline Paperless leaf `<svg viewBox="0 0 198.43 238.91">` at `1em × 1.5em` (16 × 24 px) + optional `customAppTitle` block with an `i18n` “by Paperless-ngx” byline to remove. The anchor carries `routerLink="/dashboard"`, `tourAnchor="tour.intro"`, and an `ngClass` with `slim` + `col-auto col-md-3 col-lg-2 col-xxxl-1` + conditional `py-3`/`py-2`; routerLink/tourAnchor/column classes must survive any rewrite. Planned rewrite: replace padding with plain `py-2`, drop the old conditional `py-3`, replace leaf with `<pngx-brand-mark>`, single-line title `.custom-title` with ellipsis, keep `[class.d-md-none]="slimSidebarEnabled"`.
- **56 px navbar math:** brand `py-3` (32 px) + 24 px leaf = exactly 56 px; `main { padding-top: 56px }` in `app-frame.component.scss`. Any larger mark needs reduced brand padding or the navbar overlaps content.
- `.byline` styling exists only in `app-frame.component.scss` (media-query scoped). Slim `.navbar-brand.slim { padding-inline: .3rem }` fits the existing `max-width: 50px`; existing `<345px` `.custom-title` media rule stays.
- Uploaded *Application logo* is **not** used in the topbar; it renders only via `pngx-logo` (dashboard header, 404 page) and the Django login page/template `src/documents/templates/paperless-ngx/base.html` (which has its own byline, ~lines 29 & 36).
- Theme tokens (`src-ui/src/theme.scss`) derive from `--pngx-primary` + `--pngx-primary-lightness`: `--pngx-primary-lighten-10/30`, `--pngx-primary-darken-5/15/18/27`, `--pngx-primary-faded`, `--pngx-primary-text-contrast` (white on dark themes, `#212529` on light). `settings.service.ts` (~464–477) writes the theme colour into those root vars; navbar is `bg-primary`. Two-tone mark can be pure CSS, no JS.
- **Real bug:** `src/paperless/validators.py::reject_dangerous_svg` lowercases tag/attribute names but compares against camelCase whitelists → any SVG using `viewBox`, `preserveAspectRatio`, `gradientTransform`, `gradientUnits`, `linearGradient`, `radialGradient`, `clipPath` is rejected with 400; lxml also namespaces `xlink:href`. Planned fix: precomputed lowercase whitelist sets (`_ALLOWED_SVG_TAGS_LOWER`, `_ALLOWED_SVG_ATTRIBUTES_LOWER`; error messages keep original casing), optional xlink-namespace normalisation to `xlink:href`; dangerous tags / `javascript:` rejection unchanged.
- Provided logo asset: `/Users/rob/dev/logos/clean/casadesk-cd.svg` — `viewBox="0 0 1024 1024"`, full-bleed `<circle r="512">` disc + one compound `fill-rule="evenodd"` glyph path. Inline both elements so CSS can colour each tone separately (mask-image can't).
- Planned (not written) files: `src-ui/src/app/components/common/logo/brand-mark/` (`pngx-brand-mark` selector, `@Input() height = '2rem'`, disc `.disc` + `.glyph` CSS fills, spec mirroring `logo.component.spec.ts`; register in `app-frame.component.ts` `imports`), test sample `src/documents/tests/samples/logo_with_viewbox.svg`, new `test_api_accepts_svg_logo_with_viewbox` in `src/documents/tests/test_api_app_config.py`, docs `docs/rkc/app-branding.md`, plus `RKC_CUSTOMIZATIONS.md` / `STRUCTURE.md` / `IMPLEMENT.md` / `TODO.md` updates. Component name/path may currently be `brand-logo` — verify.
- Planned topbar styles: `.custom-title { font-size: 1.25rem; line-height: 1; letter-spacing: .01em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis }`, slim `.navbar-brand.slim { padding-inline: .3rem }`, mobile ~2rem mark / 1.1rem title.
- Localisation: removing the `i18n` string leaves inert entries in 42 `src-ui/src/locale/messages.*.xlf` — recommended to leave (crowdin-managed; next `ng extract-i18n` cleans).
- Explicitly out of scope: login page `base.html`, dashboard/404 `pngx-logo`, `docs/configuration.md`, `paperless/models.py`, title/logo precedence logic.

## Conventions
- `RKC_CUSTOMIZATIONS.md` §“Customization Protocol”: every change wrapped in `<!-- RKC: … -->` / `// RKC: …` / `# RKC: …` … `/end RKC edit`; one paragraph in `RKC_CUSTOMIZATIONS.md` + full detail in `docs/rkc/<topic>.md`; add a version entry; write **current-state** wording only.
- Bookkeeping on every landed change: `RKC_CUSTOMIZATIONS.md`, `STRUCTURE.md`, `docs/rkc/*`, `IMPLEMENT.md`, `TODO.md`.
- Tests mirror nearby style (e.g. `test_api_rejects_malicious_svg_logo` docstring pattern; component specs mirror `logo.component.spec.ts`).

### House rule (user instruction, applies to every change in this repo)
- Follow the RKC Customization Protocol in `RKC_CUSTOMIZATIONS.md`:
  1. Wrap every code change in an `RKC:` opening comment and a `/end RKC edit` closing marker — `#` for Python, `//` for TypeScript, an HTML comment for templates. The opening line states what the change achieves, never what it fixed; history belongs to the git log.
  2. Document at two levels: one short paragraph in `RKC_CUSTOMIZATIONS.md` (what it does, which env vars, link to the detail doc) plus full detail in `docs/rkc/<topic>.md` grouped by feature area with a Files Modified list; a new detail doc also gets a row in the Detailed Documentation Reference table.
  3. Add a Version History entry with the next free version number after the current head (**v1.7.7** at the time of writing). Fixes inside an existing customization do **NOT** get their own entry — only fixes to upstream paperless-ngx bugs go into `docs/rkc/bug-fixes.md`.
  4. New env vars are named `PAPERLESS_*`, default to empty or false so behaviour is unchanged, and are listed in **both** the Environment Variables table in `RKC_CUSTOMIZATIONS.md` and `docs/rkc/environment-variables.md` (its Mail System section for mail ones).
  5. Keep custom code inside the files named in Maintenance Notes so an upstream pull can be re-applied; after an upgrade, search for `RKC:` markers before applying updates.
  6. Docs describe current correct behaviour only.
- Before touching the mail path read `docs/rkc/mail-system.md`, `docs/rkc/workflow-email.md` and `docs/rkc/environment-variables.md`; existing conventions there: the `fire_mail_send_webhook` helper, `MAIL_SEND_*` settings and the `PendingEmail` retry queue.

### Naming facts
- (a) The base branch of this project is **`rkc_custom`**, not `main` — Kanban worktrees start from it and every RKC customization lands there.
- (b) Outcome-webhook task: the env trio is `PAPERLESS_MAIL_OUTCOME_WEBHOOK_URL` / `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN` / `PAPERLESS_MAIL_OUTCOME_WEBHOOK_TOKEN_HEADER`, so the Django setting (prefix stripped) is `MAIL_OUTCOME_WEBHOOK_URL`. One contract line in that task brief spells it `MAIL_SEND_OUTCOME_WEBHOOK_URL` — that is a **typo in the brief**, not the intended name. It must never be confused with the existing `MAIL_SEND_WEBHOOK_URL`, the success-only content mirror that fires inside `send_email()` before the tags and note are persisted.

## Tooling / validation constraints
- Current worktrees have **no Django venv/deps or ruff** (`manage.py` cannot run) and **no `node_modules`**; `pnpm install` times out (~30 s cap). Always ask before running anything needing a toolchain.
- Safe always: `python3 -c "import ast; ast.parse(...)"` syntax checks.
- Deferred/needs approval: `manage.py test/check`, `tsc --noEmit`, jest.
- Manual QA checklist for UI work: default theme, custom light theme (e.g. yellow), dark mode, slim sidebar, long app title, logo upload via *Configuration → General*.
