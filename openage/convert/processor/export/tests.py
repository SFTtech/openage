# Copyright 2026-2026 the openage authors. See copying.md for legal info.
"""
Tests for media export.
"""

import multiprocessing
from threading import Barrier, Event, Thread
from unittest.mock import patch

from openage.testing.testing import TestError, assert_value
from openage.util.fslike.directory import Directory
from openage.util.fslike.path import Path

from ...entity_object.export.media_export_request import MediaExportRequest
from ...value_object.read.media_types import MediaType
from .media_exporter import MediaExporter


class _WorkerExportError(RuntimeError):
    """Failure raised by the test export worker."""


def _fail_export(
    _idx: int,
    _source_data: bytes,
    _outqueue: object,
    _dll_manager: object,
    source_filename: str,
    _target_path: Path,
    barrier: Barrier,
    release: Event,
) -> None:
    barrier.wait()
    if source_filename == "blocked.png":
        release.wait()
        return
    raise _WorkerExportError(source_filename)


def _get_export_error(filenames: tuple[str, ...]) -> BaseException | None:
    requests = [MediaExportRequest(MediaType.TERRAIN, "", name, name) for name in filenames]
    root = Directory(".").root
    error: BaseException | None = None

    with multiprocessing.Manager() as manager:
        barrier = manager.Barrier(len(requests))
        release = manager.Event()

        def export() -> None:
            nonlocal error
            try:
                MediaExporter._export_multithreaded(
                    requests,
                    root,
                    root,
                    lambda *_: b"",
                    _fail_export,
                    None,
                    (barrier, release),
                    {},
                    job_count=2,
                )
            except BaseException as exc:
                error = exc

        caller = Thread(target=export, daemon=True)
        caller.start()
        caller.join(timeout=10)
        if caller.is_alive():
            release.set()
            caller.join(timeout=10)
            raise TestError(f"parallel media export did not return within 10 seconds: {filenames}")

    return error


def _check_source_read_error() -> None:
    filenames = ("first.png", "missing.png")
    requests = [MediaExportRequest(MediaType.TERRAIN, "", name, name) for name in filenames]
    root = Directory(".").root
    worker_error = IsADirectoryError(filenames[0])
    source_error = FileNotFoundError(filenames[1])
    error: BaseException | None = None

    with patch.object(multiprocessing, "Pool") as pool_factory:
        pool = pool_factory.return_value.__enter__.return_value

        def read_data(request: MediaExportRequest, _root: Path) -> bytes:
            if request is requests[1]:
                pool.apply_async.call_args.kwargs["error_callback"](worker_error)
                raise source_error
            return b"data"

        try:
            MediaExporter._export_multithreaded(
                requests, root, root, read_data, lambda *_: None, None, (), {}, job_count=2
            )
        except BaseException as exc:
            error = exc

    if not isinstance(error, ExceptionGroup):
        raise TestError("expected recorded worker and source read errors") from error

    assert_value([type(exc) for exc in error.exceptions], [IsADirectoryError, FileNotFoundError])
    assert_value([str(exc) for exc in error.exceptions], list(filenames))


def parallel_export_error() -> None:
    """The caller receives each exception from the parallel export."""
    single = _get_export_error(("terrain.png",))
    assert_value(type(single), _WorkerExportError)
    assert_value(str(single), "terrain.png")

    blocked = _get_export_error(("blocked.png", "failed.png"))
    assert_value(type(blocked), _WorkerExportError)
    assert_value(str(blocked), "failed.png")

    filenames = ("terrain0.png", "terrain1.png")
    grouped = _get_export_error(filenames)
    if not isinstance(grouped, ExceptionGroup):
        raise TestError("expected an ExceptionGroup") from grouped

    assert_value([type(exc) for exc in grouped.exceptions], [_WorkerExportError, _WorkerExportError])
    assert_value(sorted(str(exc) for exc in grouped.exceptions), list(filenames))

    _check_source_read_error()
