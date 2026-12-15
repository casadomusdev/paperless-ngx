# Project Memory — paperless-ngx fork (`rkc_custom`)

## Project identity
- This repo is a fork of **paperless-ngx** with customizations, referred to as `rkc_custom`.
- Backend lives under `src/` (Django app `documents`, project package `paperless`); frontend lives under `src-ui/` (Angular, TypeScript).
- Current customization version marker: **v1.7.4** (tracked in `RKC_CUSTOMIZATIONS.md`).

## Fork feature: Application Title & Logo configuration
- Unlike stock upstream, this fork supports configuring **Application Title** and **Application Logo** from the UI.
- Precedence rule: **UI/DB values always win over env vars / `paperless.conf`**. Env vars only take effect when the corresponding UI value is empty.
- Enforcement lives in `src/documents/config_exchange` and `src/paperless/config.py`; the config page's own info text states the same.
- Where title/logo appear: app header and login page; the logo is served on the login page to unauthenticated users.

## Canonical answer — how to set the title/logo (asked repeatedly)
- Answer with **Option A (UI) first**, then **Option B (env)**.
- Always mention the precedence rule and the EXIF caveat.
- Reuse this answer verbatim rather than re-investigating; it has been repeated unchanged many times.

### Option A — UI (recommended)
- Requires a **superuser** with *change* permission on `AppConfig`.
- Path: **Settings → Application Configuration** (`/config`) → tab **General**.
- **Application Title**: max **48 chars**.
- **Application Logo**: extensions allowed `jpg / png / gif / svg`.
- Then **Save**.
- Title shows in the app header and login page; logo shows in the header and on the login page.
- Uploaded logos are stored in the media volume at `media/logo/<file>` and served via the `/logo/<filename>` route.

### Option B — environment (only when the UI field is blank)
- `PAPERLESS_APP_TITLE` — plain text.
- `PAPERLESS_APP_LOGO` — path under the media dir's `logo/` subfolder; the filename **must contain the substring `logo`** (e.g. `/logo/My_logo.svg` or `/logo/Atari_logo.svg`).
- Set in the `webserver` service env (Docker) or `paperless.conf`, then recreate the container.
- Copy the file into the volume first, e.g.:
  `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg` then `docker compose up -d webserver`.

## Fork feature: Absolute date+time in document detail view (v1.7.4)
- Both dated panels in the document detail view now always show an **exact timestamp**, never relative wording and never a date without a time.
  - **Notes** (`pngx-document-notes`) footer: `customDate:'longDate'` + `customDate:'shortTime'`.
  - **History** (`pngx-document-history`): same inline full date + time; the old hover-only tooltip `<ng-template>` and the `NgbTooltipModule` import were removed.
- `customDate:'relative'` (the `INTERVALS` table in `custom-date.pipe.ts`) was the **only** source of relative wording ("Just now", "Yesterday", "Last week") in the whole UI; it is no longer used in the detail view.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: added `shortTime: 'HH:mm'` to `FORMAT_TO_ISO_FORMAT` so time-only formats still show a time under the `iso-8601` date-display preference; other locales use their own short-time pattern.
- Output is independent of the user's *Date format* preference. Examples: `December 15, 2026 3:50 PM` (en-us), `15. Dezember 2026 15:50` (de-de), `2026-12-15 15:50` (iso-8601).
- Related specs: `custom-date.pipe.spec.ts` (shortTime in en-US / iso-8601 / de-de), `document-notes.component.spec.ts`, `document-history.component.spec.ts`.
- Docs: current-state section "Absolute Date+Time in Document Detail" in `docs/rkc/ui-defaults.md`; bullet + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`.

## Key file locations
- `src/paperless/settings.py` (~lines 1388-1389): `APP_TITLE` / `APP_LOGO` settings resolution.
- `src/paperless/models.py` (~line 181): `app_logo` field, `upload_to="logo/"`, extension whitelist.
- `src/documents/context_processors.py`: injects title/logo into templates.
- `src/paperless/urls.py` (~line 276) + `src/documents/views.py` (~line 3332): `/logo/<filename>` route, served as a file download/attachment.
- `src-ui/src/app/data/paperless-config.ts` (~lines 170-183): UI config keys for title/logo.
- `src-ui/src/app/pipes/custom-date.pipe.ts`: `INTERVALS` (relative) and `FORMAT_TO_ISO_FORMAT` (`shortTime`, `longDate`, …).
- `src-ui/src/app/components/document-notes/`, `src-ui/src/app/components/document-history/`: detail-view dated panels.
- `docs/rkc/ui-defaults.md`: current-state documentation of fork UI behavior.

## Gotchas
- Logo file is served publicly on the login page → **strip EXIF** metadata before uploading (privacy).
- With Docker, adding/copying a logo into the volume requires copying into the `webserver` container's media path and recreating/restarting the `webserver` service; env-only changes also need a container recreate.
- Changing `PAPERLESS_APP_LOGO`/`PAPERLESS_APP_TITLE` in env has **no effect** if a logo/title was already saved via the UI.
- `src-ui/node_modules` is absent in the working checkout; `pnpm install` cannot finish because shell commands are cut off at **30s**. Jest suites therefore were not run for the date+time change (only a `tsc` syntax check, which was clean).
- Running installs/tests requires the user's explicit go-ahead — repo rules forbid doing so unprompted.
- If asked to run the specs, the commands are: `pnpm install` then `pnpm exec jest src/app/pipes/custom-date.pipe.spec.ts src/app/components/document-notes/document-notes.component.spec.ts src/app/components/document-history/document-history.component.spec.ts` (ideally from the main checkout with `node_modules`).

## Working conventions observed
- Heavily recurring request: "how do I set the app title/logo?" — answer with the UI path first (Option A), env vars second (Option B), noting precedence and the EXIF caveat; reuse the same answer.
- **Documentation bookkeeping is mandatory** for each customization: add/update a current-state section in `docs/rkc/*.md`, add an at-a-glance bullet + a version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`, then reset `IMPLEMENT.md`/`TODO.md`. `STRUCTURE.md` only changes when files are added/removed.
- Keep `TODO.md` *Future improvements* accurate when work (e.g. unrun tests) is deferred.
- Commits land on branch `rkc_custom` and are pushed (latest: `1850ee65` for the absolute date+time change).
- Earlier tasks were read-only investigation; confirm scope before making changes, and report before/after behavior and validation status explicitly.
