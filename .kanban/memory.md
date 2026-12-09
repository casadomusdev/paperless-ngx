# Project Memory — paperless-ngx fork (`rkc_custom`)

## Project identity
- This repo is a fork of **paperless-ngx** with customizations, referred to as `rkc_custom`.
- Backend lives under `src/` (Django app `documents`, project package `paperless`); frontend lives under `src-ui/` (Angular, TypeScript).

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

## Key file locations
- `src/paperless/settings.py` (~lines 1388-1389): `APP_TITLE` / `APP_LOGO` settings resolution.
- `src/paperless/models.py` (~line 181): `app_logo` field, `upload_to="logo/"`, extension whitelist.
- `src/documents/context_processors.py`: injects title/logo into templates.
- `src/paperless/urls.py` (~line 276) + `src/documents/views.py` (~line 3332): `/logo/<filename>` route, served as a file download/attachment.
- `src-ui/src/app/data/paperless-config.ts` (~lines 170-183): UI config keys for title/logo.
- Uploaded logos are stored in the media volume at `media/logo/<file>`.

## Gotchas
- Logo file is served publicly on the login page → **strip EXIF** metadata before uploading (privacy).
- With Docker, adding/copying a logo into the volume requires copying into the `webserver` container's media path (e.g. `docker compose cp ./My_logo.svg webserver:/usr/src/paperless/media/logo/My_logo.svg`) and recreating/restarting the `webserver` service; env-only changes also need a container recreate.
- Changing `PAPERLESS_APP_LOGO` in env has **no effect** if a logo was already saved via the UI (same for title).
- Env-only changes also need a container recreate.

## Working conventions observed
- Heavily recurring request: "how do I set the app title/logo?" — answer with the UI path first (Option A), env vars second (Option B), noting precedence and the EXIF caveat.
- Keep reusing the same answer; it has been given many times unchanged.
- All tasks so far have been **read-only investigation**; no files were modified or committed. Confirm scope before making changes.
