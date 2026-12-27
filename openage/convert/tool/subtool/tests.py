# Copyright 2026-2026 the openage authors. See copying.md for legal info.

"""Exercise conversion source paths without installed games."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ....testing.testing import assert_value
from .acquire_sourcedir import installation_root, mount_source_dir


def macos_installation():
    """The cached location must still expose the bundle and the resource files."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        data = root / "AgeOfEmpires2Data"
        data.mkdir()
        (data / "resources").mkdir()
        # A standalone directory with this name must not expose its parent.
        assert_value(installation_root(str(data)), str(data))
        (root / "Age Of Empires II.app").mkdir()
        for path in (root, data):
            mounted = mount_source_dir(str(path))
            assert_value(mounted["Age Of Empires II.app"].is_dir(), True)
            assert_value(mounted["resources"].is_dir(), True)
            native = mounted.resolve_native_path()
            assert native is not None
            assert_value(installation_root(native), str(root))
