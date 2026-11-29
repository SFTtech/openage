# Copyright 2026-2026 the openage authors. See copying.md for legal info.
"""
Tests for media export.
"""

from threading import Thread
from typing import NoReturn

from openage.testing.testing import TestError, assert_raises
from openage.util.fslike.directory import Directory

from ...entity_object.export.media_export_request import MediaExportRequest
from ...value_object.read.media_types import MediaType
from .media_exporter import MediaExporter


class _WorkerExportError(RuntimeError):
    """Failure raised by the test export worker."""


def _fail_export(*_args: object) -> NoReturn:
    raise _WorkerExportError("media export worker failed")


def parallel_export_error() -> None:
    """A media worker's exception reaches the exporter caller."""
    request = MediaExportRequest(MediaType.TERRAIN, "", "terrain.png", "terrain.png")
    root = Directory(".").root
    error: BaseException | None = None

    def export() -> None:
        nonlocal error
        try:
            MediaExporter._export_multithreaded(
                [request], root, root, lambda *_: b"", _fail_export, None, (), {}, job_count=2
            )
        except BaseException as exc:
            error = exc

    caller = Thread(target=export, daemon=True)
    caller.start()
    caller.join(timeout=60)
    if caller.is_alive():
        raise TestError("parallel media export did not return within 60 seconds")

    with assert_raises(_WorkerExportError):
        if error is not None:
            raise error
