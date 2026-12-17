# RKC: Location of the default configuration bundle shipped with this fork.
# config_init imports it to reset an instance to the default configuration.
# /end RKC edit
from __future__ import annotations

from pathlib import Path

DEFAULT_BUNDLE_NAME = "default-config.zip"

# Kept inside the package so the bundle is part of the Docker image and can be
# addressed by tests regardless of where the repository is checked out.
DEFAULT_BUNDLE = Path(__file__).parent / "defaults" / DEFAULT_BUNDLE_NAME


def resolve_default_bundle(source: str | None = None) -> Path:
    """Return an explicitly requested bundle, or the shipped default one."""
    return Path(source) if source else DEFAULT_BUNDLE
