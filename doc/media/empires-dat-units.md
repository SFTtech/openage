# Civilizations and unit statistics in empires.dat

Start immediately after the [effect bundles](empires-dat.md#effect-bundles).
This guide follows the [openage reader](/openage/convert/value_object/read/media/datfile/empiresdat.py).
It gives the sizes needed to walk the records and the offsets of selected unit statistics.
A different game update may need a different layout even within the same edition.

All numbers are little-endian and packed without alignment bytes.
`i` and `u` indicate signed and unsigned integers with a width in bits.
`f32` is a 32-bit float.
All string lengths count bytes.
In the tables below, “other” covers AOK, AOC, AOCDEMO and HDEDITION.

## Unit lines and headers

Read these sections in order before the civilization count.

| Editions | Count | Records |
|---|---|---|
| SWGB only | `unit_line_count` (`u16`) | One `UnitLine` per entry |
| All except ROR and AOE1DE | `unit_count` (`u32`) | One `UnitHeader` per entry |

A [UnitLine](/openage/convert/value_object/read/media/datfile/unit.py) starts with `id` (`i16`), `name_length` (`u16`) and that many name bytes.
Read `unit_ids_count` (`u16`) followed by that many unit IDs (`i16` each).

Each `UnitHeader` begins with `exists` (`u8`).
Zero ends the header after just one byte.
Otherwise read `unit_command_count` (`u16`) and that many consecutive `UnitCommand` records.
The header count is independent of the number of unit slots in any one civilization.

### Commands

A `UnitCommand` is 59 bytes, or 69 in AOE2DE.
Offsets start at the first byte of the command.
The same layout is used for commands stored inside [action units](#movement-and-actions).

| Offset | Fields in order | Type |
|---|---|---|
| 0 | `command_used`, `command_id` | 2 × `i16` |
| 4 | `is_default` | `i8` |
| 5 | `type`, `class_id`, `unit_id`, `terrain_id` | 4 × `i16` |
| 13 | `resource_in`, `resource_multiplier`, `resource_out`, `unused_resource` | 4 × `i16` |
| 21 | `work_value1`, `work_value2`, `work_range` | 3 × `f32` |
| 33 | `search_mode` | `i8` |
| 34 | `search_time` | `f32` |
| 38 | `enable_targeting`, `combat_level_flag` | 2 × `i8` |
| 40 | `gather_type`, `work_mode2` | 2 × `i16` |
| 44 | `owner_type`, `carry_check`, `state_build` | 3 × `i8` |
| 47 | `move_sprite_id`, `proceed_sprite_id`, `work_sprite_id`, `carry_sprite_id` | 4 × `i16` |
| 55 | `resource_gather_sound_id`, `resource_deposit_sound_id` | 2 × `i16` |
| 59 | `wwise_resource_gather_sound_id`, `wwise_resource_deposit_sound_id` | AOE2DE only, 2 × `u32` |
| 67 | `unknown_de2` | AOE2DE only, `i16` |

## Civilizations

Read `civ_count` (`u16`) and then that many [Civ records](/openage/convert/value_object/read/media/datfile/civ.py).
Each civilization contains its own resources, slot table and unit records.
Finish all the units for one civilization before reading the next.

| Field | Type or count | Meaning |
|---|---|---|
| `player_type` | `i8` | Skipped by the reader |
| `name` | 20 bytes or a counted string | AOE1DE and AOE2DE use `name_len_debug` and `name_len` (both `u16`), then `name_len` bytes |
| `resources_count` | `u16` | Number of resource values, R |
| `tech_tree_id` | `i16` | Effect bundle for the civilization's technology tree |
| `team_bonus_id` | `i16` | Team bonus reference, omitted in ROR and AOE1DE |
| `name2`, `unique_unit_techs` | 20 bytes, then 4 × `i16` | SWGB only |
| `resources` | R × `f32` | Values indexed by resource ID |
| `icon_set` | `i8` | Selects the building icons |
| `unit_count` | `u16` | Number of slots, S |
| `unit_offsets` | S × `i32` | Signed presence values |
| `units` | Variable | One type byte and body per positive slot |

The [civilization converter](/openage/convert/entity_object/conversion/aoc/genie_civ.py) treats a `team_bonus_id` of `-1` as no team bonus.

Read the entire `unit_offsets` array first.
Visit the slots in order and consume a record at the current stream position only if the value is **greater than zero**.
For example, `[12, 0, -1, 6]` gives two consecutive records belonging to slots 0 and 3.
The reader never seeks to byte 12 or byte 6.
Retain the slot index if you need it later because the reader groups decoded units by type.

After the last civilization, skip one unknown `i8` in SWGB only.
The next field is `research_count` (`u16`), described in [research and technology trees](empires-dat-research.md).

## Unit records

Read `unit_type` (`i8`) first.
Use the [unit type lookup](/openage/convert/value_object/read/media/datfile/unit.py) to choose a complete row below.
Each row lists the blocks in file order.
A tree ends after the object block even though its type number is larger than a building's.

| Type | Reader name | Blocks |
|---|---|---|
| 10 | `object` | Object |
| 20 | `animated` | Object, speed |
| 25 | `doppelganger` | Object, speed |
| 30 | `moving` | Object, speed, movement |
| 40 | `action` | Object, speed, movement, action |
| 60 | `missile` | Object, speed, movement, action, combat, missile |
| 70 | `living` | Object, speed, movement, action, combat, living |
| 80 | `building` | Object, speed, movement, action, combat, living, building |
| 90 | `tree` | Object |

### Object

Measure these offsets from **after** the type byte.
`H` is the offset of `hit_points`.
`D` is the number of damage graphics and `N` is the unit name length.
`M` is the length of the second name in SWGB.
The last column includes all fields through the final ID.

| Edition | `id0` | `unit_class` | H | `damage_graphic_count` | Object bytes |
|---|---|---|---|---|---|
| ROR | 2 | 8 | 17 | 136 | `145 + 5*D + N` |
| AOE1DE | 0 | 6 | 15 | 138 | `153 + 5*D + N` |
| AOE2DE | 0 | 10 | 21 | 156 | `187 + 5*D + N` |
| SWGB | 2 | 8 | 19 | 148 | `164 + 5*D + N + M` |
| Other | 2 | 8 | 19 | 148 | `159 + 5*D + N` |

| Field | Type | Meaning |
|---|---|---|
| `id0` | `i16` | Unit identifier |
| `unit_class` | `i16` | Index into [UNIT_CLASSES](/openage/convert/value_object/read/media/datfile/lookup_dicts.py) |
| `hit_points` | `i16` at H | Base hit points |
| `line_of_sight` | `f32` at H + 2 | Sight distance |
| `garrison_capacity` | `i8` at H + 6 | Garrison space |
| `radius_x`, `radius_y`, `radius_z` | 3 × `f32` at H + 7 | Extents along the three axes |

Immediately before `damage_graphic_count` are three 7-byte resource storage entries, each with `type` (`i16`), `amount` (`f32`) and `used_mode` (`i8`).
Read `damage_graphic_count` (`i8`) and D entries of `graphic_id` (`i16`), `damage_percent`, `old_apply_mode` and `apply_mode` (three `i8` values).
Next come `selection_sound_id` and `dying_sound_id` (two `i16`), four additional `u32` sound IDs in AOE2DE only, then `old_attack_mode` and `convert_terrain` (two `i8`).

In AOE1DE and AOE2DE, read `name_len_debug` and `name_len` (two `u16`) here to get N from the second value.
In all other editions, `name_length` (`u16`) at object offset 0 already gave N.
Read N bytes in either case.
SWGB adds `name2_length` (`u16`), M name bytes, `unit_line_id` (`i16`) and `min_tech_level` (`i8`).

Read `id1` (`i16`) in all editions.
ROR ends here.
AOE1DE adds `telemetry_id` (`i16`) and the remaining editions add `id2` (`i16`).

### Movement and actions

The speed block is a single `speed` (`f32`).
The movement block begins with `move_graphics` and `run_graphics` (two `i16`) and `turn_speed` (`f32`).
Its total size is 17 bytes in ROR and AOE1DE, 41 in AOE2DE and 37 elsewhere.

The action block begins with `default_task_id` (`i16`), `search_radius` and `work_rate` (two `f32`).
Read two `i16` drop site IDs except in AOE2DE, which stores `drop_sites_count` (`i16`) followed by that many IDs.
Then read `task_group` (`i8`), `command_sound_id` and `stop_sound_id` (two `i16`), two extra `u32` sound IDs in AOE2DE only, and `run_pattern` (`i8`).
ROR, AOE1DE and AOE2DE also store `unit_command_count` (`u16`) followed by that many [commands](#commands) here.
In AOE2DE read these even if you already read the global headers.

| Edition | Action bytes for C local commands and L drop sites |
|---|---|
| ROR, AOE1DE | `22 + 59*C` |
| AOE2DE | `28 + 2*L + 69*C` |
| SWGB, other | 20 |

### Combat

The `ProjectileUnit` block is common to missiles, living units and buildings.
Read `default_armor` (`u8` in ROR, `i16` elsewhere), `attack_count` (`u16`) and that many attacks, then `armor_count` (`u16`) and that many armour entries.
Each entry in either array is a `type_id` and an `amount` (two `i16`).
The type refers to [ARMOR_CLASS](/openage/convert/value_object/read/media/datfile/lookup_dicts.py).
Preserve the class and signed amount together when comparing the attack and armour arrays.

Measure the following offsets from the byte **after the last armour entry**, or just after `armor_count` for an empty array.
The size of this remaining block is 52 bytes in ROR and AOE1DE, 80 in AOE2DE and 56 elsewhere.

| Field | Type | AOE2DE offset | All other editions | Meaning |
|---|---|---|---|---|
| `weapon_range_max` | `f32` | 6 | 2 | Maximum range |
| `blast_range` | `f32` | 10 | 6 | Area of effect |
| `attack_speed` | `f32` | 14 | 10 | Reload time in seconds |
| `projectile_id0` | `i16` | 18 | 14 | Primary projectile |
| `accuracy` | `i16` | 20 | 16 | Accuracy |
| `frame_delay` | `i16` | 23 | 19 | Frames before applying the attack |
| `weapon_range_min` | `f32` | 38 | 34 | Minimum range |
| `attack_sprite_id` | `i16` | 46 | 38 in ROR and AOE1DE, 42 elsewhere | Attack animation |

For example, the [discrete effect converter](/openage/convert/processor/conversion/aoc/ability_subprocessor.py) uses `attack_speed` for the reload time of a melee attack.
It multiplies `frame_delay` by `frame_rate` (time per frame) from the [attack graphic](empires-dat.md#graphics) to get the delay before the hit.

A missile adds nine bytes after the combat block and ends there.
Read `projectile_type`, `smart_mode`, `drop_animation_mode`, `penetration_mode` and `area_of_effect_special` (five `i8` values), then `projectile_arc` (`f32`).

Living units and buildings instead continue with the following block.

### Training and buildings

The living block starts with three `resource_cost` entries.
Each entry contains `type_id`, `amount` and `enabled` (three `i16` values).
AOE2DE then stores `variant_count_de2` (`i16`).
Read `creation_time` (`i16`, seconds), `train_location_id` (`i16`, producing unit ID) and `creation_button_id` (`i8`).
The creation time is at living offset 20 in AOE2DE and 18 elsewhere.
Immediately after the button, AOE2DE has `V = max(0, variant_count_de2 - 1)` entries of nine bytes each.

| Edition | Total living bytes | Extra bytes for a building |
|---|---|---|
| ROR, AOE1DE | 25 | 16 |
| AOE2DE | `126 + 9*V` | 98 |
| SWGB, other | 65 | 82 |

The building extension begins with `construction_graphic_id` (`i16`).
Two more `i16` values, `foundation_terrain_id` and `research_id`, select the terrain under the finished building and the research enabled when it is created.

## Worked example

Continue the [synthetic AOE2DE stream](empires-dat.md#worked-example) at byte 85772.
For two headers, one absent and one with a single command, `civ_count` starts at `85772 + 4 + 1 + 3 + 69 = 85849`.
Suppose there is one civilization, with a five-byte name, two resources and three slots marked `[1, 0, -1]`.
The only unit type byte is at `85849 + 2 + 1 + 4 + 5 + 2 + 2 + 2 + 8 + 1 + 2 + 12 = 85890`.

For a living unit (type 70), read hit points at `85890 + 1 + 21 = 85912`.
With one damage graphic and a three-byte name, the speed starts at `85890 + 1 + 187 + 5 + 3 = 86086`.
The action block starts at `86086 + 4 + 41 = 86131`.
For two drop sites and one local command the combat block starts at `86131 + 28 + 2*2 + 69 = 86232`.
With two attacks and one armour entry the living block starts at `86232 + 2 + 2 + 2*4 + 2 + 4 + 80 = 86330`.
If `variant_count_de2` is 3, the research count starts at `86330 + 126 + 9*2 = 86474`.

Continue with the [research and technology tree example](empires-dat-research.md#worked-example).
