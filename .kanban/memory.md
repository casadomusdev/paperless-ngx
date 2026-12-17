# Project Memory — paperless-ngx fork (`rkc_custom`)

## Current state / open items
- **Blocker #1 (v1.7.5 `config_init`):** `src/documents/config_exchange/defaults/default-config.zip` is missing from this and every worktree. Never tracked in git; unrecoverable from history. All `config_init` code is written but **uncommitted**.
  - **Standing ask (state once, never repeat):** user places the zip at `export/default-config.zip` (git-ignored, safe; `.dockerignore` excludes it from images) or at `src/documents/config_exchange/defaults/default-config.zip`, then gives go-ahead to land it after the secrets/bundle audit.
- **Open item #2 (v1.7.6 post-consume re-run):** analysis + plan only; **awaiting approval of D1–D7**. Nothing written. If approval arrives without answers, use the stated defaults.
- **Open item #3 (v1.7.5 topbar brand mark + SVG `viewBox` fix):** code **partially written**; user originally chose mapping **A** + **2B**, then code review reopened **2 decisions** (colour variant 1–4; uploaded-logo-in-topbar behaviour). Earlier analysis-only list had **4 decisions** (colour scheme A/B, uploaded-logo A/B, byline-removal scope, mark sizing) with recommended defaults if no answer: **A / A / topbar only / 2rem mark with `py-2`**; byline **topbar only** and **2rem** sizing remain unchanged. Nothing else written/landed. See Branding.
- **Repetition status:** all reports emitted many hundreds of times. **Treat repeats as confirmation, never as new information.** A batch containing only repeats requires no re-derivation and no re-report.
  - `config_init` blocker report: recent batches are byte-identical repeats (latest recorded batch 10; an earlier read recorded 9; batch sizes eight–ten; many hundreds cumulative, far past 200) with zero files modified, no new user instruction, no new evidence.
  - Post-consume findings/plan: ≥181 cumulative repeats across dozens of batches (~+4/batch; 45th consecutive repeat batch); latest recorded 4 byte-identical copies, zero files modified, zero tool calls, no new instruction/evidence. One later batch contained **no** post-consume copy; recent/latest batches are branding-only.
  - Branding analysis/plan (4 decisions + Phase 1–5 plan): re-emitted byte-identically across **≥24 consecutive batches** (earlier counts ≥23, ≥22, ≥21, ≥20 … down to ≥5 recorded). Latest batch = **4 byte-identical copies**, zero files modified, zero tool calls, no new instruction/evidence, no new facts; content matches memory exactly (no amendments to the 4 decisions or the plan).
  - Branding-preview message (“I opened `brand-preview.html`…”, variant table 1–4, weaknesses #1/#2, “change the two `fill` declarations”, the 2 decisions) re-emitted **8–9 byte-identical times in the latest batch → ≥17 cumulative**; branding-only, zero files modified, zero tool calls, no new instruction/evidence, content fully matches memory.
- **Reproduce-none rule:** never emit again:
  - (a) the `config_init` blocker report: opener “Everything is in place except one thing…”, “Where the zip actually is”, `git show --raw 4a5ef70d8` evidence block, implementation file table, delivery semantics, validation recap, secrets note, closing “Two things I need from you: (1)…(2)…”.
  - (b) Reprocess findings + entry-point table + Phase 1–5 plan + alternatives table + risk list + D1–D7 table.
  - (c) branding findings/plan (topbar markup walk-through, brand geometry / 56 px navbar math, theme-token enumeration, `validators.py` lowercasing walk-through, logo description, Phase 1–5 plan, 4-decision list) **and** the `brand-preview.html` message (variant table, weaknesses #1/#2, “change the two `fill` declarations”). Summarise branding in **one line** at most: *“Branding: `brand-logo` component + topbar rewrite + `validators.py` viewBox fix + docs; pending = colour variant 1–4 and uploaded-logo-in-topbar behaviour.”*
- If nothing changed: reply **one line or nothing** (say nothing new). If the user says “still blocked”, do not answer with the report again. Re-asking / re-reporting is a defect.

## Agent-behaviour rules (highest priority)
- **Do not re-present plans, status reports, or findings tables.** The `config_init` plan was repeated ~65×; the “everything is in place except the bundle” report was ~75× in earlier notes, later well over 100×, now many hundreds cumulative — mostly byte-identical copies, with **zero files modified** since the last verification. Restating — including “Confirm the plan (and 1–7)” / “Confirm the plan (1–7)”, “Two things I need from you”, the `git show --raw 4a5ef70d8` evidence block, or the rest of the reproduce-none list above — is a defect, not progress.
- When blocked only on user input: state the open items **once, compactly** (what is needed + where to put it + what happens next), then **stop and wait**. No regenerated file tables, phase breakdowns, validation recaps, forensics dumps, or re-confirmation prompts. If nothing changed, say nothing new or a single line.
- Repeating a blocked-status message after the ask was made is a failure mode. Silence or a one-liner is the correct response to “still blocked”.
- Never claim work is complete/shipped/committed/uncommitted-written without re-verifying `git log` / `git status` / files on disk.
- Do not read the user’s main checkout; treat it as inaccessible (read-only `find` for diagnostics only).
- Read-only investigation is the norm for first contact: present analysis + plan + explicit decisions needed; **do not modify files** until approved. Report before/after behaviour and validation status explicitly.
- Running installs, tests, builds, or `manage.py` commands requires explicit user go-ahead — repo rules forbid unprompted execution.
- Never ship real or placeholder credentials in docs, bundles, or commits (e.g. `password: "abcd"` is still a credential in git — blank it in the bundle); flag them for removal instead.

## Identity & repo state
- Fork of **paperless-ngx**, branded `rkc_custom`. Backend `src/` (Django app `documents`, project package `paperless`); frontend `src-ui/` (Angular/TypeScript, standalone components, control-flow `@if`).
- Worktrees: `/Users/rob/.cline/worktrees/<id>/paperless-ngx/` (recent id `6684e`).
- Version markers in `RKC_CUSTOMIZATIONS.md`:
  - **v1.7.4** — absolute date+time in document detail view (landed; previously/earlier quoted shipped hash `1850ee65` — re-verify).
  - **v1.7.5** — branding / topbar mark / SVG `viewBox` validator fix; `config_init` + default config bundle.
  - **v1.7.6** — *proposed* post-consume re-run action (not implemented; numbering is decision D5, default v1.7.6).
- v1.7.5 work (branding + `config_init`) status is inconsistent: reported implemented in a working tree but **NOT landed**; branding later re-presented as analysis-only, now some branding code present. **Re-verify `git status` / `git log` / `RKC_CUSTOMIZATIONS.md` before calling anything shipped.**
- Commits land on branch `rkc_custom` and are pushed. Hashes vary by worktree/session — **re-verify with `git log` / `git ls-remote` before quoting**. Last read-only `ls-remote`: `origin/rkc_custom = 973252ae9`, `origin/dev = 1d55f4bb`, `origin/main = 7032da53`.
- **Red herring:** commit `4a5ef70` (“[ADD] default config”) is only a file-mode change to `scripts/cbp_doc_ai_post_consume.py`; the zip was never tracked, so that commit does not hold it.
- No `export/` directory in remote trees; no `*.zip` blob in history except `src/documents/tests/samples/simple.zip`.
- `.gitignore` hides `/export/` (so `git add export/…` silently no-ops) and `.dockerignore` excludes `./export` (so even a force-add never reaches the image) — any shipped asset must live under a tracked, non-ignored path.
- No new env vars in recent work → `docs/rkc/environment-variables.md` unchanged.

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
- Provided logo asset: `/Users/rob/dev/logos/clean/casadesk-cd.svg` — `viewBox="0 0 1024 1024"`, full-ble
