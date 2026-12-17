# Default configuration bundle

`default-config.zip` is the configuration this fork ships as its default. It is
imported by the `config_init` management command to reset an instance: the
instance's configuration is deleted and replaced by the contents of this bundle.

It is a plain `config_exporter` bundle (`config.json`, `metadata.json` and, when
an app logo was configured, `assets/`), so it can be inspected with any unzip
tool and imported with `config_importer` as well.

## Regenerating it

Export the configuration that should become the new default from a reference
instance, then replace this file and commit it:

```bash
# reference instance (writes ../export/default-config.zip)
docker compose exec webserver config_exporter ../export --zip --zip-name default-config

# copy the file into the source tree and commit (nothing here is git-ignored)
cp export/default-config.zip <repo>/src/documents/config_exchange/defaults/default-config.zip
```

The bundle has to live in the source tree, not in `export/`: `export/` is a
git- and Docker-ignored runtime folder that every compose file bind-mounts over
the container path, so a default stored there would never ship with the image.

Keep credentials out of the bundle: the mail account passwords/tokens it
carries are installed on every instance that runs `config_init`. Blank them (or
export with `--passphrase` and pass the same passphrase to `config_init`)
before committing a regenerated bundle.
