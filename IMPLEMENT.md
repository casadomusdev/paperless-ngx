# IMPLEMENT

## GOAL

Add a `config_init` management command that resets the current configuration to
the default configuration (a `config_exporter` bundle shipped with the build),
and ship that default bundle with the code.

## ANALYSIS

- `documents/config_exchange/` already implements everything the reset needs:
  `ConfigImporter(clear=True, ...)` deletes the instance's configuration inside
  the import transaction and re-creates it from a bundle (directory or `.zip`),
  reusing ids, remapping users/groups, and copying the app logo asset.
- `config_importer --clear` is therefore the engine; `config_init` is a guarded
  CLI wrapper plus a shipped bundle, not new import logic.
- The bundle cannot live in `export/`: `.gitignore` ignores `/export/` and
  `.dockerignore` excludes `./export`, so it would neither be committed (a
  plain `git add` silently skips it) nor present in the Docker image. `src/`
  is copied into the image, so the bundle belongs to
  `src/documents/config_exchange/defaults/`.
- Decisions taken: keep the bundle zipped; keep the enabled state recorded in
  the bundle for automations (opt-out `--disable-automations`); typed
  confirmation (`reset`) with `--no-input` to skip; app title/logo come from
  the bundle; version entry v1.7.7 (v1.7.5 and v1.7.6 were taken by the app
  branding and re-run OCR features).

## IMPLEMENTATION

1. `documents/config_exchange/default_bundle.py` — bundle name/path constants
   and `resolve_default_bundle()`.
2. `documents/config_exchange/defaults/default-config.zip` (+ `README.md`) —
   the shipped bundle and its regeneration recipe.
3. `documents/management/commands/config_init.py` — arguments, destructive
   plan banner, confirmation, `ConfigImporter(clear=True)` wiring, summary.
4. `documents/tests/test_config_init.py` — shipped-bundle validity plus
   reset/dry-run/confirmation/automation-state coverage.
5. Docker: `config_init` in `docker/install_management_commands.sh` and the
   generated `docker/rootfs/usr/local/bin/config_init` wrapper.
6. Docs: reset section in `docs/rkc/config-export-import.md`, at-a-glance
   paragraph + version entry + doc-reference row in `RKC_CUSTOMIZATIONS.md`,
   `STRUCTURE.md`.

Out of scope: REST/Angular UI for the reset, env-var override of the bundle
path, live-instance verification.
