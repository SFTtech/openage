# Copyright 2026+ the openage authors. See copying.md for legal info.
"""
Check how the AoC and DE2 processors schedule civilization bonuses.
"""

from openage.testing.testing import assert_value

from .....nyan.nyan_structs import MemberOperator
from ....entity_object.conversion.aoc.genie_civ import GenieCivilizationGroup, GenieCivilizationObject
from ....entity_object.conversion.aoc.genie_object_container import GenieObjectContainer
from ....entity_object.conversion.stringresource import StringResource
from ....service.read.nyan_api_loader import load_api
from ....tool.singlefile import AOC_GAME_VERSION
from ....value_object.init.game_version import GameEdition, GameVersion
from ....value_object.read.value_members import IntMember


def civilization_bonuses() -> None:
    """Activate immediate effects and attach each deferred group only to its own technology."""
    from unittest.mock import Mock, patch

    from ....value_object.conversion.forward_ref import ForwardRef
    from ..de2.civ_subprocessor import DE2CivSubprocessor
    from ..de2.tech_subprocessor import DE2TechSubprocessor
    from .civ_subprocessor import AoCCivSubprocessor
    from .tech_subprocessor import AoCTechSubprocessor

    de2 = GameVersion(GameEdition("DE2", "AOE2DE", "YES", [], [], {}, {}, []))
    for version, civ_processor, tech_processor in (
        (AOC_GAME_VERSION, AoCCivSubprocessor, AoCTechSubprocessor),
        (de2, DE2CivSubprocessor, DE2TechSubprocessor),
    ):
        dataset = GenieObjectContainer(version, load_api(), StringResource())
        dataset.genie_civs[1] = GenieCivilizationObject(
            1, dataset, {"tech_tree_id": IntMember("tech_tree_id", -1)}
        )
        civ = GenieCivilizationGroup(1, dataset)
        for tech_id in (101, 102):
            dataset.tech_groups[tech_id] = Mock(is_researchable=Mock(return_value=True))

        effects = []
        for index, required in enumerate((None, 101, 102, 101)):
            bonus = Mock()
            bonus.replaces_researchable_tech.return_value = False
            bonus.tech = {
                "required_tech_count": IntMember("count", int(required is not None)),
                "required_techs": [IntMember("tech", required)] if required else [],
            }
            civ.civ_boni[index] = bonus
            effects.append(ForwardRef(civ, f"Effect{index}"))

        with patch.object(tech_processor, "get_patches", side_effect=[[ref] for ref in effects]):
            setup = civ_processor.setup_civ_bonus(civ)

        assert_value(len(setup), 3)
        assert_value(setup[0], effects[0])
        for wrapper, age, expected in (
            (setup[1], "FeudalAge", [effects[1], effects[3]]),
            (setup[2], "CastleAge", [effects[2]]),
        ):
            assert_value(wrapper.raw_api_object_ref, f"Britons.{age}CivBonusWrapper")
            update = wrapper.resolve_raw().raw_members[0][1].resolve_raw()
            assert_value(
                update.raw_members[0], ("updates", expected, "engine.util.tech.Tech", MemberOperator.ADD)
            )
