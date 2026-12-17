# RKC: Shared invocation of the configured post-consume script (v1.7.6)
#
# The hook contract (positional arguments + DOCUMENT_* environment) lives here
# so the consumption pipeline and the "Re-run OCR" action execute it identically.
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import TYPE_CHECKING

from django.conf import settings
from rest_framework.reverse import reverse

from documents.utils import run_subprocess

if TYPE_CHECKING:
    from documents.models import Document


class PostConsumeScriptError(Exception):
    """Base class for problems with the configured post-consume script."""


class PostConsumeScriptNotFound(PostConsumeScriptError):
    """The configured post-consume script does not exist."""


class PostConsumeScriptFailed(PostConsumeScriptError):
    """The post-consume script could not be executed or exited non-zero."""


def post_consume_script_path() -> str | None:
    """Return the configured post-consume script path, or None if unset."""
    return getattr(settings, "POST_CONSUME_SCRIPT", None) or None


def build_post_consume_argv(script: str, document: Document) -> list[str]:
    """Return the positional arguments the post-consume script receives."""
    return [
        script,
        str(document.pk),
        document.get_public_filename(),
        os.path.normpath(document.source_path),
        os.path.normpath(document.thumbnail_path),
        reverse("document-download", kwargs={"pk": document.pk}),
        reverse("document-thumb", kwargs={"pk": document.pk}),
        str(document.correspondent),
        str(",".join(document.tags.all().values_list("name", flat=True))),
    ]


def build_post_consume_env(document: Document, task_id: str = "") -> dict[str, str]:
    """Return the environment the post-consume script runs in."""
    env = os.environ.copy()

    env["DOCUMENT_ID"] = str(document.pk)
    env["DOCUMENT_TYPE"] = str(document.document_type)
    env["DOCUMENT_CREATED"] = str(document.created)
    env["DOCUMENT_MODIFIED"] = str(document.modified)
    env["DOCUMENT_ADDED"] = str(document.added)
    env["DOCUMENT_FILE_NAME"] = document.get_public_filename()
    env["DOCUMENT_SOURCE_PATH"] = os.path.normpath(document.source_path)
    env["DOCUMENT_ARCHIVE_PATH"] = os.path.normpath(str(document.archive_path))
    env["DOCUMENT_THUMBNAIL_PATH"] = os.path.normpath(document.thumbnail_path)
    env["DOCUMENT_DOWNLOAD_URL"] = reverse(
        "document-download",
        kwargs={"pk": document.pk},
    )
    env["DOCUMENT_THUMBNAIL_URL"] = reverse(
        "document-thumb",
        kwargs={"pk": document.pk},
    )
    env["DOCUMENT_OWNER"] = document.owner.get_username() if document.owner else ""
    env["DOCUMENT_CORRESPONDENT"] = str(document.correspondent)
    env["DOCUMENT_TAGS"] = str(
        ",".join(document.tags.all().values_list("name", flat=True)),
    )
    env["DOCUMENT_ORIGINAL_FILENAME"] = str(document.original_filename)
    # RKC: Pass document MIME type so post-consume scripts can filter by type (v1.2.5)
    env["DOCUMENT_MIME_TYPE"] = document.mime_type or ""
    env["TASK_ID"] = task_id

    return env


def run_post_consume_script(
    document: Document,
    *,
    task_id: str = "",
    logger: logging.Logger | None = None,
) -> bool:
    """
    Run the configured post-consume script for an existing document.

    Returns False when no script is configured. Raises PostConsumeScriptNotFound
    when the configured path does not exist and PostConsumeScriptFailed when the
    script could not be executed or returned a non-zero exit code.
    """
    script = post_consume_script_path()
    if script is None:
        return False

    if not Path(script).is_file():
        raise PostConsumeScriptNotFound(
            f"Configured post-consume script {script} does not exist.",
        )

    if logger:
        logger.info(f"Executing post-consume script {script}")

    try:
        run_subprocess(
            build_post_consume_argv(script, document),
            build_post_consume_env(document, task_id),
            logger,
        )
    except Exception as e:
        raise PostConsumeScriptFailed(
            f"Error while executing post-consume script: {e}",
        ) from e

    return True
# /end RKC edit
