# Copyright 2026-2026 the openage authors. See copying.md for legal info.
"""
Tests for the AoC conversion processors.
"""

from openage.testing.testing import assert_value

from .....nyan.nyan_structs import MemberOperator
from ....entity_object.conversion.aoc.genie_object_container import GenieObjectContainer
from ....entity_object.conversion.aoc.genie_tech import GenieTechEffectBundleGroup, GenieTechObject
from ....entity_object.conversion.aoc.genie_unit import GenieUnitLineGroup, GenieUnitObject
from ....entity_object.conversion.converter_object import ConverterObjectGroup, RawAPIObject
from ....entity_object.conversion.stringresource import StringResource
from ....service.read.nyan_api_loader import load_api
from ....tool.singlefile import AOC_GAME_VERSION
from ....value_object.init.game_version import GameEdition, GameVersion
from ....value_object.read.value_members import FloatMember, IDMember, IntMember
from ..ror.upgrade_ability_subprocessor import RoRUpgradeAbilitySubprocessor
from .upgrade_ability_subprocessor import AoCUpgradeAbilitySubprocessor
from .upgrade_attribute_subprocessor import AoCUpgradeAttributeSubprocessor


def projectile_ranges() -> None:
    """A projectile upgrade can change either end of its range independently."""
    ror = GameVersion(GameEdition("Rise of Rome", "ROR", "YES", [], [], {}, {}, []))
    for version in (AOC_GAME_VERSION, ror):
        _check_projectile_ranges(version)


def _check_projectile_ranges(version: GameVersion) -> None:
    data = GenieObjectContainer(version, load_api(), StringResource())
    data.genie_techs[100] = GenieTechObject(100, data, {"tech_effect_id": IntMember("tech_effect_id", -1)})

    def unit(minimum: float, maximum: float) -> GenieUnitObject:
        members = {
            key: IntMember(key, 0)
            for key in (
                "command_sound_id",
                "projectile_min_count",
                "projectile_max_count",
                "attack_speed",
                "frame_delay",
                "weapon_offset",
                "projectile_spawning_area_width",
                "projectile_spawning_area_length",
                "projectile_spawning_area_randomness",
            )
        }
        return GenieUnitObject(
            4,
            data,
            {
                **members,
                "attack_sprite_id": IDMember("attack_sprite_id", 1),
                "id0": IntMember("id0", 4),
                "weapon_range_min": FloatMember("weapon_range_min", minimum),
                "weapon_range_max": FloatMember("weapon_range_max", maximum),
            },
        )

    line = GenieUnitLineGroup(4, data)
    source = unit(1, 5)
    line.add_unit(source)
    for target, expected in (
        (unit(1, 7), {"max_range": 2}),
        (unit(0, 5), {"min_range": -1}),
        (unit(2, 4), {"min_range": 1, "max_range": -1}),
    ):
        group = GenieTechEffectBundleGroup(100, data)
        diff = source.diff(target)
        if version.edition.game_id == "ROR":
            patches = RoRUpgradeAbilitySubprocessor.shoot_projectile_ability(group, line, "Test", 7, diff)
        else:
            patches = AoCUpgradeAbilitySubprocessor.shoot_projectile_ability(
                group, line, "Test", source, target, 7, diff
            )

        assert_value(len(patches), 1)
        patch = patches[0].resolve_raw().raw_members[0][1].resolve_raw()
        assert_value({m[0]: m[1] for m in patch.raw_members}, expected)
        for member in patch.raw_members:
            assert_value(member[3], MemberOperator.ADD)


def hp_float_patches() -> None:
    """
    HP upgrades patch the float attribute settings without rounding.
    """
    api = load_api()
    dataset = GenieObjectContainer(AOC_GAME_VERSION, api, StringResource())

    # civs 1 and 2 are Britons and Franks, entity 4 the Archer
    britons = ConverterObjectGroup(1)
    franks = ConverterObjectGroup(2)
    line = GenieUnitLineGroup(4, dataset)
    line.add_unit(GenieUnitObject(4, dataset, {"id0": IntMember("id0", 4)}))
    for obj_id, name, parent in (
        ("Archer", "Archer", "engine.util.game_entity.GameEntity"),
        ("Archer.Live.Health", "Health", "engine.util.attribute.AttributeSetting"),
    ):
        raw_api_object = RawAPIObject(obj_id, name, api)
        raw_api_object.add_raw_parent(parent)
        line.add_raw_api_object(raw_api_object)

    # one civ per patch because their names only depend on the civ and entity
    multiply = AoCUpgradeAttributeSubprocessor.hp_upgrade(britons, line, 1.1, MemberOperator.MULTIPLY)
    add = AoCUpgradeAttributeSubprocessor.hp_upgrade(franks, line, 10, MemberOperator.ADD)

    for group in (line, britons, franks):
        group.create_nyan_objects()

    for group in (line, britons, franks):
        group.create_nyan_members()

    for patches, operator, value in (
        (multiply, MemberOperator.MULTIPLY, 1.1),
        (add, MemberOperator.ADD, 10.0),
    ):
        (wrapper,) = patches
        patch = wrapper.resolve().get_member_by_name("patch", api["engine.util.patch.Patch"]).get_value()
        for member_name in ("max_value", "starting_value"):
            member = patch.get_member_by_name(member_name)
            assert_value(member.get_operator(), operator)
            assert_value(type(member.get_value()), float)
            assert_value(member.get_value(), value)
