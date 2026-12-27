# Research and technology trees in empires.dat

Continue after the [civilizations and unit records](empires-dat-units.md).
Read `research_count` (`u16`), then that many [Tech records](/openage/convert/value_object/read/media/datfile/research.py).
The index identifies a technology.
Its `tech_effect_id` refers to an [effect bundle](empires-dat.md#effect-bundles), while the connections at the end of the file describe the technology tree.

All values are packed and little-endian.
The `i` and `u` prefixes indicate signed and unsigned integers with widths in bits.
This guide describes the layout consumed by the current openage reader.
Check the edition and game update before applying these offsets to another file.

## Research records

Read the fields in order, omitting rows that do not apply to the selected edition.

| Field | Type or count | Meaning |
|---|---|---|
| `required_techs` | 4 × `i16` in ROR and AOE1DE, 6 × `i16` elsewhere | Prerequisite technology IDs |
| `research_resource_costs` | 3 × 5 bytes | Each cost is `type_id` (`i16`), `amount` (`i16`) and `enabled` (`i8`) |
| `required_tech_count` | `i16` | Minimum number of prerequisites to satisfy |
| `civilization_id` | `i16` except in ROR and AOE1DE | Civilization receiving the technology |
| `full_tech_mode` | `i16` except in ROR and AOE1DE | Availability with the full technology tree enabled |
| `research_location_id` | `i16` except in AOE2DE | Unit or building where the technology is researched |
| `language_dll_name`, `language_dll_description` | 2 × `u32` in AOE2DE, 2 × `u16` elsewhere | Localized string IDs |
| `research_time` | `i16` except in AOE2DE | Duration in seconds |
| `tech_effect_id`, `tech_type`, `icon_id` | 3 × `i16` | Effect bundle, technology type and icon |
| `button_id` | `i8` except in AOE2DE | Button in the command panel |
| `language_dll_help`, `language_dll_techtree` | 2 × `i32` | Help and technology tree string references |
| `hotkey` | `i32` except in AOE2DE | Hotkey reference |
| `name_length_debug` | `u16` in AOE1DE and AOE2DE only | Skipped |
| `name_length`, `name` | `u16` followed by N bytes | Internal name, where N is `name_length` |
| `name2_length`, `name2` | `u16` followed by M bytes in SWGB only | Second name, where M is `name2_length` |
| Research locations | AOE2DE only | See below |

The prerequisite array has a fixed capacity even when only one prerequisite is needed.
A research cost uses a one-byte flag, whereas the [unit training cost](empires-dat-units.md#training-and-buildings) uses a two-byte flag.
All three research costs occupy space even if disabled.

### AOE2DE research locations

Immediately after the name, read `repeatable` (`i8`) and `research_location_count` (`i16`).
The reader always consumes the first location, even for a count of zero.
It then reads `max(0, research_location_count - 1)` more locations.
Each location occupies nine bytes.

| Offset within location | Field | Type |
|---|---|---|
| 0 | `research_location_id` | `i16` |
| 2 | `research_time` | `i16` |
| 4 | `button_id` | `i8` |
| 5 | `hotkey` | `i32` |

### Sizes including names

The following sizes include all length fields.
In AOE2DE, E is the number of locations **after** the first.

| Edition | Bytes per research record |
|---|---|
| ROR | `54 + N` |
| AOE1DE | `56 + N` |
| AOK, AOC, AOCDEMO, HDEDITION | `62 + N` |
| SWGB | `64 + N + M` |
| AOE2DE | `71 + N + 9*E` |

## Technology tree header

In ROR and AOE1DE the [top-level reader](/openage/convert/value_object/read/media/datfile/empiresdat.py) ends after the last research record.
In SWGB read one unknown `i8` after all research records.

The remaining editions, including SWGB, have seven `i32` values before the connection counts.
In order these are `time_slice`, `unit_kill_rate`, `unit_kill_total`, `unit_hitpoint_rate`, `unit_hitpoint_total`, `razing_kill_rate` and `razing_kill_total`.
The reader skips these 28 bytes.

| Field | Type |
|---|---|
| `age_connection_count` | `u8` |
| `building_connection_count` | `u8` |
| `unit_connection_count` | `u16` in SWGB and AOE2DE, `u8` elsewhere |
| `tech_connection_count` | `u8` |
| `total_unit_tech_groups` | `i32` |

Read all four counts and the group total before the first connection.
The counts select the number of records in each consecutive array in the order below.

## Connection records

The four [connection types](/openage/convert/value_object/read/media/datfile/tech.py) share these blocks.

- **Identity** contains `id` (`i32`) and `status` (`i8`).
- **Lists** contains three consecutive counted arrays of building, unit and research IDs, in that order.
  Each array starts with its own `u8` count immediately followed by that many `i32` IDs.
- **Slots** begins with `connected_slots_used` (`i32`).
  Read S `other_connected_ids` (`i32` each), then S `other_connections` (`i32` each).
  S is 20 in SWGB and 10 elsewhere, regardless of the number of slots in use.
  Each [connection mode](/openage/convert/value_object/read/media/datfile/lookup_dicts.py) describes the ID at the same index, with 0 for age, 1 for building, 2 for unit and 3 for research.

In the table, K is the sum of the variable list counts within that record.
For unit connections, K is just the unit count.
The size formulas include the count bytes.

| Record | Fields in file order | Total bytes |
|---|---|---|
| `AgeTechTree` | Identity, lists, slots, `building_level_count` (`i8`), `buildings_per_zone` and `group_length_per_zone` (S × `i8` each), `max_age_length` (`i8`), `line_mode` (`i32`) | `18 + 10*S + 4*K` |
| `BuildingConnection` | Identity, lists, slots, `location_in_age` (`i8`), `unit_techs_total` and `unit_techs_first` (5 × `i8` each), `line_mode` and `enabling_research` (2 × `i32`) | `31 + 8*S + 4*K` |
| `UnitConnection` | Identity, `upper_building` (`i32`), slots, `vertical_line` (`i32`), `unit_count` (`u8`), K unit IDs (`i32` each), `location_in_age`, `required_research`, `line_mode` and `enabling_research` (4 × `i32`) | `34 + 8*S + 4*K` |
| `ResearchConnection` | Identity, `upper_building` (`i32`), lists, slots, `vertical_line`, `location_in_age` and `line_mode` (3 × `i32`) | `28 + 8*S + 4*K` |

The final research connection ends the structure read by openage.
If the last count is zero, the structure ends after the preceding arrays.

## Worked example

Continue the [synthetic AOE2DE stream](empires-dat-units.md#worked-example) at byte 86474.
Suppose there is one technology with a three-byte name and three research locations.
There are two extra locations, so the first byte after the technology is `86474 + 2 + 71 + 3 + 2*9 = 86568`.
After the seven skipped values, counts and group total, the first age record starts at `86568 + 28 + 1 + 1 + 2 + 1 + 4 = 86605`.

Suppose there is one record of each type.
Give the age, building and research records one building, no units and two research IDs each.
Give the unit record one unit ID.
With S equal to 10 the four records occupy 130, 123, 118 and 120 bytes respectively.
The stream ends at byte offset `86605 + 130 + 123 + 118 + 120 = 87096`, just past the final byte.
