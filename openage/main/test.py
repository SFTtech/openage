# Copyright 2026-2026 the openage authors. See copying.md for legal info.

"""Tests for the main entry point."""

from argparse import ArgumentParser, Namespace
from unittest.mock import patch

from openage.testing.testing import assert_raises, assert_value

from .main import init_subparser, main


def bare_engine():
    """Without converted content, the simulation supplies its own engine modpack."""
    parser = ArgumentParser()
    init_subparser(parser)
    args = parser.parse_args(["--headless"], namespace=Namespace(asset_dir=None, cfg_dir=None))
    with (
        patch("openage.cppinterface.setup.setup"),
        patch("openage.convert.service.init.api_export_required.api_export_required", return_value=False),
        patch("openage.convert.tool.subtool.acquire_sourcedir.wanna_convert", return_value=False),
        patch("openage.convert.service.init.modpack_search.enumerate_modpacks", return_value={}),
        patch("openage.main.main_cpp.run_game", return_value=0) as launch,
    ):
        assert_value(main(args, parser.error), 0)
        launch.assert_called_once()
        assert_value(launch.call_args.args[0].modpacks, [])

        args.modpacks = ["missing"]
        args.cfg_dir = None
        with assert_raises(FileNotFoundError):
            main(args, parser.error)
        launch.assert_called_once()
