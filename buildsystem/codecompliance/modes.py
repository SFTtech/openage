# Copyright 2016-2022 the openage authors. See copying.md for legal info.

"""
Checks the mode of all files and prevents executable source files.
"""

import re
import stat
from pathlib import Path

from .util import SHEBANG, Issue, select_files

SHEBANG_RE = re.compile("^" + SHEBANG)

EXTENSIONS_NO_X_BIT = {
    ".h",
    ".cpp",
    ".cppm",
    ".py",
    ".pyx",
    ".pxi",
    ".cmake",
    ".h.in",
    ".cpp.in",
    ".py.in",
    ".h.template",
    ".cpp.template",
    ".py.template",
    ".qml",
}

# extensionless scripts (e.g. 'configure') may carry a shebang and x-bit, too
EXTENSIONS_SHEBANG_XBIT = {"", ".sh", ".py"}


def check_mode(filename: Path) -> None:
    """
    Test if the the file has no executable bit set.
    """

    filemode = filename.stat().st_mode

    x_ok = False

    if filemode & (stat.S_IXGRP | stat.S_IXOTH | stat.S_IXUSR):
        if filename.suffix in EXTENSIONS_SHEBANG_XBIT:
            # if the file is allowed to have a shebang,
            # allow its executable bit if it actually has a shebang
            with filename.open(encoding="utf-8") as file:
                firstline = file.readline()

                if SHEBANG_RE.match(firstline):
                    x_ok = True

        if not x_ok:
            raise ValueError("file is executable")


def find_issues(check_files, paths):
    """
    Check all source files for their required filesystem bits.
    """

    for filename in select_files(check_files, paths, EXTENSIONS_NO_X_BIT):
        try:
            check_mode(filename)
        except ValueError as exc:
            yield Issue("wrong file access bits", filename, str(exc))
            continue
