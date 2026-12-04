# Copyright 2014-2025 the openage authors. See copying.md for legal info.

"""
Entry point for the code compliance checker.
"""

import argparse
import itertools
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .util import log_setup


def parse_args():
    """Returns the raw argument namespace."""

    cli = argparse.ArgumentParser()
    check_types = cli.add_mutually_exclusive_group()
    check_types.add_argument(
        "--fast", action="store_true", help="do all checks that can be performed quickly"
    )
    check_types.add_argument(
        "--merge", action="store_true", help="do all checks that are required before merges to master"
    )
    check_types.add_argument("--all", action="store_true", help="do all checks, even the really slow ones")

    cli.add_argument(
        "--only-changed-files",
        metavar="GITREF",
        help=("slow checks are only done on files that have changed since GITREF."),
    )
    cli.add_argument(
        "--authors",
        action="store_true",
        help=("check whether all git authors are in copying.md. repo must be a git repository."),
    )
    cli.add_argument(
        "--clang-tidy",
        action="store_true",
        help=(
            "Check the C++ code with clang-tidy. Make sure you have build the "
            "project with ./configure --clang-tidy or have set "
            "CMAKE_CXX_CLANG_TIDY for your CMake build."
        ),
    )
    cli.add_argument("--cppstyle", action="store_true", help="check the cpp code style")
    cli.add_argument("--cython", action="store_true", help="check if cython is turned off")
    cli.add_argument("--headerguards", action="store_true", help="check all header guards")
    cli.add_argument("--legal", action="store_true", help="check whether all sourcefiles have legal headers")
    cli.add_argument(
        "--filemodes",
        action="store_true",
        help=("check whether files in the repo have the correct access bits (-> 0644) "),
    )
    cli.add_argument(
        "--ruff", action="store_true", help="run ruff (linting and formatting) on the python code"
    )
    cli.add_argument("--ty", action="store_true", help="run ty (type checking) on the python code")
    cli.add_argument("--textfiles", action="store_true", help="check text files for whitespace issues")
    cli.add_argument("--fix", action="store_true", help="try to automatically fix the found issues")

    cli.add_argument("-v", "--verbose", action="count", default=0, help="increase program verbosity")
    cli.add_argument("-q", "--quiet", action="count", default=0, help="decrease program verbosity")

    args = cli.parse_args()
    process_args(args, cli.error)

    return args


def process_args(args, error):
    """
    Sanitizes the given argument namespace, modifying it in the process.

    Calls error (with a string argument) in case of errors.
    """

    # set up log level
    log_setup(args.verbose - args.quiet)

    if args.fast or args.merge or args.all:
        # enable "fast" tests
        args.authors = True
        args.cppstyle = True
        args.cython = True
        args.headerguards = True
        args.legal = True
        args.filemodes = True
        args.textfiles = True
        args.ty = True
        args.ruff = True

    if args.all:
        # enable tests that take a bit longer
        args.clang_tidy = True

    if not any(
        (
            args.headerguards,
            args.legal,
            args.authors,
            args.ruff,
            args.cppstyle,
            args.cython,
            args.ty,
            args.filemodes,
            args.textfiles,
            args.clang_tidy,
        )
    ):
        error("no checks were specified")

    has_git = bool(shutil.which("git"))
    is_git_repo = os.path.exists(".git")

    if args.only_changed_files and not all((has_git, is_git_repo)):
        error("can not check only changed files: git is required")

    if args.authors:
        if not all((has_git, is_git_repo)):
            # non-fatal fail
            print("can not check author list for compliance: git is required")
            args.authors = False

    if args.ruff:
        if not shutil.which("ruff"):
            error("ruff not found in PATH; run 'uv sync' or install ruff")

    if args.ty:
        if not shutil.which("ty"):
            error("ty not found in PATH; run 'uv sync' or install ty")

    if args.clang_tidy:
        if not shutil.which("clang-tidy"):
            error("--clang-tidy requires clang-tidy to be installed")


def get_project_root():
    """
    Returns the path of the project root directory.

    The checker relies on running from there: all locations are relative
    paths, and the tools it invokes resolve their config from the cwd.
    """
    return Path(__file__).parents[2]


def get_changed_files(gitref):
    """
    return a list of changed files
    """
    invocation = ["git", "diff", "--name-only", "--diff-filter=ACMRTUXB", gitref]

    try:
        file_list = subprocess.check_output(invocation)

    except subprocess.CalledProcessError as exc:
        raise RuntimeError("could not determine list of recently-changed files with git") from exc

    return {Path(name) for name in file_list.decode("ascii").strip().split("\n")}


def main(args):
    """
    Takes an argument namespace as returned by parse_args.

    Calls find_all_issues(main args, list of files to consider)

    Returns True if no issues were found.
    """
    os.chdir(get_project_root())

    if args.only_changed_files:
        check_files = get_changed_files(args.only_changed_files)
    else:
        check_files = None

    auto_fixes = []
    fixes_possible = False

    # stable sort: issues stay in checker order within a file, those without a file come last
    issues = sorted(
        find_all_issues(args, check_files),
        key=lambda issue: (issue.filename is None, str(issue.filename)),
    )
    issues_count = len(issues)

    for filename, file_issues in itertools.groupby(issues, key=lambda issue: issue.filename):
        if filename is not None:
            print(f"\x1b[1m{filename}\x1b[m")

        for issue in file_issues:
            print(f"\x1b[33;1mWARNING\x1b[m {issue.title}")
            for line in issue.text.splitlines():
                print(f"\t{line}")

            if issue.fix:
                fixes_possible = True

                if args.fix:
                    print("\tThis will be fixed automatically.")
                    auto_fixes.append(issue.fix)
                else:
                    print("\tThis can be fixed automatically.")

        # nicely separate files
        print()

    if args.fix and auto_fixes:
        print(f"\x1b[33;1mApplying {len(auto_fixes):d} automatic fixes...\x1b[m")

        for auto_fix in auto_fixes:
            print(auto_fix())
            issues_count -= 1

        print()

    if issues_count > 0:
        plural = "s" if issues_count > 1 else ""

        if args.fix and auto_fixes:
            remainfound = f"remain{plural}"
        else:
            remainfound = ("were" if issues_count > 1 else "was") + " found"

        print(f"==> \x1b[33;1m{issues_count} issue{plural}\x1b[m {remainfound}.")

        if not args.fix and fixes_possible:
            print("When invoked with --fix, I can try to automatically resolve some of the issues.\n")

    return issues_count == 0


def find_all_issues(args, check_files=None):
    """
    Invokes all the individual issue checkers, and yields their returned
    issues.

    If check_files is not None, all other files are ignored during the
    more resource-intense checks.
    That is, check_files is the set of files to verify.

    Yields an Issue (see util.py) for each problem found.
    """

    python_locations = [Path("openage"), Path("buildsystem"), Path("etc/gdb_pretty"), Path("configure")]
    cpp_locations = [Path("libopenage")]

    if args.headerguards:
        from .headerguards import find_issues

        yield from find_issues(cpp_locations[0])

    if args.authors:
        from .authors import find_issues

        yield from find_issues()

    if args.ruff:
        from .ruff import find_issues

        yield from find_issues(python_locations)

    if args.ty:
        from .ty import find_issues

        yield from find_issues(python_locations)

    if args.cython:
        from buildsystem.codecompliance.cython import find_issues

        yield from find_issues(check_files, [Path("openage")])

    if args.cppstyle:
        from .cppstyle import find_issues

        yield from find_issues(check_files, cpp_locations)

    if args.textfiles:
        from .textfiles import find_issues

        yield from find_issues(
            [Path("libopenage"), *python_locations, Path("doc"), Path("legal")],
            (
                ".pxd",
                ".pyx",
                ".pxi",
                ".py",
                ".h",
                ".cpp",
                ".cppm",
                ".template",
                "",
                ".txt",
                ".md",
                ".conf",
                ".cmake",
                ".in",
                ".yml",
                ".supp",
                ".desktop",
            ),
        )

    if args.legal:
        from .legal import find_issues

        yield from find_issues([*python_locations, *cpp_locations])

    if args.filemodes:
        from .modes import find_issues

        yield from find_issues(check_files, [*python_locations, *cpp_locations])

    if args.clang_tidy:
        from .clangtidy import find_issues

        yield from find_issues(check_files, cpp_locations)


if __name__ == "__main__":
    if main(parse_args()):
        sys.exit(0)
    else:
        sys.exit(1)
