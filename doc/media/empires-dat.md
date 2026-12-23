# Reading the start of an empires.dat file

This documents the layout used by the openage reader from the version string through the technology effect bundles.
Continue with [civilizations and unit statistics](empires-dat-units.md) for the layout through the start of the research table.
The tables describe the bytes consumed, including fields skipped by the converter.
The edition IDs come from [game_editions.toml](/cfg/converter/games/game_editions.toml).
Select the edition before reading the file because several record layouts depend on it.

[Decompress the file](/openage/convert/service/read/gamedata.py) as raw DEFLATE, for example with `zlib.decompress(data, -15)`.
All offsets below are zero-based byte offsets in the decompressed stream.
The [reader](/openage/convert/value_object/read/genie_structure.py) uses little-endian values without implicit padding.
Here `u16` and `i16` mean unsigned and signed 16-bit integers, `i32` is a signed 32-bit integer and `f32` is a 32-bit float.

## Record order

Follow [EmpiresDat](/openage/convert/value_object/read/media/datfile/empiresdat.py) in order.
A count immediately precedes each group of player colours, sounds and graphics.

| Field | Type or count | Meaning |
|---|---|---|
| `versionstr` | 8 bytes | Version string including any trailing null bytes |
| SWGB extension | 18 bytes in SWGB only | `civ_count_swgb` as `u16`, two unknown `i32` values, then `blend_mode_count_swgb` and `blend_mode_count_max_swgb` as `i32` |
| `terrain_restriction_count` | `u16` | Number of restriction records, R |
| `terrain_count` | `u16` | Terrain entries per restriction, T |
| `float_ptr_terrain_tables` | R × `i32` | One entry per restriction |
| `terrain_pass_graphics_ptrs` | R × `i32` | Omitted in ROR and AOE1DE |
| `terrain_restrictions` | R records | [Terrain restrictions](#terrain-restrictions) |
| `player_color_count` | `u16` | Number of player colour records, P |
| `player_colors` | P × 36 bytes | [Player colours](#player-colours) |
| `sound_count` | `u16` | Number of sound records |
| `sounds` | Variable | [Sounds](#sounds), each with its own item count |
| `graphic_count` | `u16` | Number of entries in the following graphics pointer array |

The reader consumes the terrain pointer arrays sequentially without seeking to the values they contain.

## Terrain restrictions

Each [TerrainRestriction](/openage/convert/value_object/read/media/datfile/terrain.py) starts with T `f32` values named `accessible_dmgmultiplier`, indexed by terrain.
In every edition except ROR, T pass graphics follow the complete float array.
Each pass graphic contains three `i32` fields in order, `slp_id_exit_tile`, `slp_id_enter_tile` and `slp_id_walk_tile`.
Its final four bytes are `walk_sprite_rate` as `f32` in SWGB and `replication_amount` as `i32` elsewhere.

The edition determines the offset of `player_color_count`.

| Edition | Byte offset |
|---|---|
| ROR | `12 + 4*R + 4*R*T` |
| AOE1DE | `12 + 4*R + 20*R*T` |
| SWGB | `30 + 8*R + 20*R*T` |
| AOK, AOC, AOCDEMO, HDEDITION, AOE2DE | `12 + 8*R + 20*R*T` |

## Player colours

Both [PlayerColor](/openage/convert/value_object/read/media/datfile/playercolor.py) layouts occupy 36 bytes.
In ROR and AOE1DE, read a 30-byte name, `id` and `resource_id` as `i16`, then `minimap_color` and `type` as unsigned bytes.
Other editions use nine consecutive `i32` values in this order.

| Byte offset within record | Field |
|---|---|
| 0 | `id` |
| 4 | `player_color_base` |
| 8 | `outline_color` |
| 12, 16 | `unit_selection_color1`, `unit_selection_color2` |
| 20, 24, 28 | `minimap_color1`, `minimap_color2`, `minimap_color3` |
| 32 | `statistics_text_color` |

Advance `2 + 36*P` bytes from the start of `player_color_count` to reach `sound_count`.

## Sounds

Each [Sound](/openage/convert/value_object/read/media/datfile/sound.py) starts with a header followed immediately by `file_count` sound items.
A zero count consumes only the header.

| Byte offset within record | Field | Type |
|---|---|---|
| 0 | `sound_id` | `i16` |
| 2 | `play_delay` | `i16` |
| 4 | `file_count` | `u16` |
| 6 | `cache_time` | `i32` |
| 10 | `total_probability` | `i16` in AOE1DE and AOE2DE only |

Start each sound item with the name field indicated below.
Then read `resource_id` as `i32` and the probability as `i16` (spelled `probablilty` in the reader).
Except in ROR and AOE1DE, two more `i16` values follow, `civilization_id` and `icon_set`.

| Edition | Name field | Total bytes per item |
|---|---|---|
| ROR | 13 bytes | 19 |
| AOK, AOC, AOCDEMO, HDEDITION | 13 bytes | 23 |
| SWGB | 27 bytes | 37 |
| AOE1DE | Two `u16` values followed by N bytes | `10 + N` |
| AOE2DE | Two `u16` values followed by N bytes | `14 + N` |

In both Definitive Editions the first value is `name_len_debug`.
The second value, `name_len`, gives N for that item.
After the last item of the last sound, the next two bytes contain `graphic_count`.

## Graphics

Read `graphic_count` entries of `graphic_ptrs` as unsigned 32-bit integers (`u32`).
They are presence markers for the reader.
For each zero, skip that slot without consuming a record.
For each nonzero entry, read one [Graphic](/openage/convert/value_object/read/media/datfile/graphic.py) from the current position after the array or the preceding record.
Do not seek to the stored value.

### Names

| Edition | Fields in order | Bytes |
|---|---|---|
| ROR, AOK, AOC, AOCDEMO, HDEDITION | `name`, `filename` | 21 + 13 |
| SWGB | `name`, `filename` | 25 + 25 |
| AOE1DE | Two counted strings, `name` and `filename`, then `first_frame` as `u16` | 10 + string bytes |
| AOE2DE | Three counted strings, `name`, `filename` and `particle_effect_name` | 12 + string bytes |

Each counted string has its own pair of `u16` values.
Skip the debug value, read the length, then consume exactly that many bytes, even for an empty name.

### Fixed fields

Read the following fields in order, immediately after the names.
Here `i8` and `u8` are signed and unsigned bytes.

| Field | Type | Description |
|---|---|---|
| `slp_id` | `i32` | Graphics resource ID |
| `is_loaded`, `old_color_flag` | 2 × `i8` | Skipped by the reader |
| `layer` | `i8` | [Drawing layer](/openage/convert/value_object/read/media/datfile/lookup_dicts.py) |
| `player_color_force_id`, `adapt_color` | 2 × `i8` | Player colour settings |
| `transparent_selection` | `u8` | Skipped by the reader |
| `coordinates` | 4 × `i16` | Coordinate array |
| `delta_count` | `u16` | Number of graphic deltas, D |
| `sound_id` | `i16` | Sound reference |
| `wwise_sound_id` | `u32` | AOE2DE only |
| `attack_sound_used` | `u8` | Enables a sound group per angle when nonzero |
| `frame_count`, `angle_count` | 2 × `u16` | Frames per angle and number of angles |
| `speed_adjust`, `frame_rate`, `replay_delay` | 3 × `f32` | Speed multiplier, time per frame and replay delay |
| `sequence_type` | `i8` | Animation sequence |
| `graphic_id` | `i16` | Graphic identifier |
| `mirroring_mode` | `i8` | Mirroring setting |
| `editor_flag` | `i8` | Omitted in ROR and AOE1DE |

### Deltas and attack sounds

Each delta occupies 16 bytes.
Read `graphic_id` and `padding_1` as `i16`, `sprite_ptr` as `i32`, then `offset_x`, `offset_y`, `display_angle` and `padding_2` as `i16`.

After all D deltas, read A attack sound groups.
A is zero when `attack_sound_used` is zero and equals `angle_count` otherwise.
Outside AOE2DE, each group contains three pairs of `sound_delay` and `sound_id`, both `i16`.
In AOE2DE the reader consumes three 8-byte entries per group.
It declares the first as delay (`i16`), ID (`i16`), Wwise ID (`u32`) and the other two as delay, Wwise ID, ID.
The reader skips those values, so the byte count alone cannot confirm their interpretation.

| Edition | Bytes after the names and optional `first_frame` |
|---|---|
| ROR, AOE1DE | `43 + 16*D + 12*A` |
| AOE2DE | `48 + 16*D + 24*A` |
| All others | `44 + 16*D + 12*A` |

## Terrain header

The next 140 bytes start immediately after the final graphic or after the pointer array if all slots are empty.

| Relative offset | Fields | Type |
|---|---|---|
| 0 | `virt_function_ptr`, `map_pointer` | 2 × `i32` |
| 8 | `map_width`, `map_height`, `world_width`, `world_height` | 4 × `i32` |
| 24 | [`tile_sizes`](/openage/convert/value_object/read/media/datfile/terrain.py) | 19 triples of `width`, `height`, `delta_z`, each `i16` |
| 138 | `padding1` | `i16` |

The terrain records start at relative offset 140.

## Terrain records

Read the following number of [Terrain](/openage/convert/value_object/read/media/datfile/terrain.py) records, including disabled slots.
The earlier `terrain_count` controls the size of the restriction arrays only.
For the two Definitive Editions, add the lengths of the strings in each record to its base size.
The base size already includes the length fields.

| Edition | Records | Bytes per record |
|---|---|---|
| ROR | 32 | 408 |
| AOK, AOCDEMO | 32 | 416 |
| AOC, HDEDITION without expansions | 42 | 436 |
| HDEDITION with expansions | 100 | 552 |
| SWGB | 55 | 468 |
| AOE1DE | 96 | 528 + string bytes |
| AOE2DE | 200 | 412 + string bytes |

### Terrain identifiers and resources

Start with `enabled` and `random` as two `i8` values.
In AOE1DE and AOE2DE, read `is_water` and `hide_in_editor` as two more `i8` values and `string_id` as `i32`.
AOE1DE then adds `blend_priority` and `blend_type` as two `i16` values.

Read `internal_name` and `filename`.
These are [counted strings](#names) in both Definitive Editions, 17 bytes each in SWGB and 13 bytes each otherwise.
Read `slp_id`, `shape_ptr` and `sound_id` as three `i32` values.
AOE2DE adds `wwise_sound_id` and `wwise_stop_sound_id`, both `u32`.
Except in ROR and AOE1DE, read `blend_priority` and `blend_mode` as two `i32` values.
Only AOE2DE follows them with a third counted string, `overlay_mask_name`.

### Drawing data

This block occupies 150 bytes in every edition.

| Relative offset | Fields | Type |
|---|---|---|
| 0 | `map_color_hi`, `map_color_med`, `map_color_low`, `map_color_cliff_lt`, `map_color_cliff_rt` | 5 × `u8` |
| 5 | `passable_terrain`, `impassable_terrain` | 2 × `i8` |
| 7 | `TerrainAnimation` | 23 bytes |
| 30 | `elevation_graphics` | 19 × `FrameData` |
| 144 | `terrain_replacement_id`, `terrain_to_draw0`, `terrain_to_draw1` | 3 × `i16` |

`TerrainAnimation` starts with `is_animated` (`i8`), `animation_frame_count` and `pause_frame_count` (two `i16`), then `interval` and `pause_between_loops` (two `f32`).
Read `frame` and `draw_frame` (two `i16`), `animate_last` (`f32`), `frame_changed` and `drawn` (two `i8`).
Each `FrameData` contains `frame_count`, `angle_count` and `shape_id` as three `i16` values.

### Borders and unit placement

In AOE2DE, read 30 `i16` values for `terrain_unit_masked_density`.
All other editions store `borders` instead, one `i16` per terrain slot from the table above.
Next read three complete arrays in order, `terrain_unit_id` (30 × `i16`), `terrain_unit_density` (30 × `i16`) and `terrain_placement_flag` (30 × `i8`).
The following `terrain_units_used_count` (`i16`) indicates how many entries are used.
Every edition except SWGB ends the record with `phantom` (`i16`).

## From terrains to random maps

After the final terrain, all editions except AOE2DE store 16 `TerrainBorder` records of 1,440 bytes each followed by `map_row_offset` (`i32`).
Each border starts with `enabled` and `random` (two `i8`), `internal_name` and `filename` (13 bytes each), then `slp_id`, `shape_ptr` and `sound_id` (three `i32`).
Read `color` (three `u8`), one `TerrainAnimation`, 228 `FrameData` records, then `draw_tile`, `underlay_terrain` and `border_style` (three `i16`).

Except in ROR and AOE1DE, read six `f32` values for the map bounds, in order `map_min_x`, `map_min_y`, `map_max_x`, `map_max_y`, `map_max_xplus1` and `map_min_yplus1`.
Then read the following common fields.

| Field | Type |
|---|---|
| `terrain_count_additional`, `borders_used` | 2 × `u16` |
| `max_terrain`, `tile_width`, `tile_height`, `tile_half_height`, `tile_half_width`, `elev_height` | 6 × `i16` |
| `current_row`, `current_column`, `block_beginn_row`, `block_end_row`, `block_begin_column`, `block_end_column` | 6 × `i16` |

ROR and AOE1DE store `any_frame_change`, `search_map_ptr` and `search_map_rows_ptr` as three `i32` values.
Other editions store the two pointers as `i32` first and then `any_frame_change` as `i8`.
Read `map_visible_flag` and `fog_flag` as two `i8` values, then skip the unknown arrays below.
The last column counts **all** bytes from the end of the terrain records, including borders if present.

| Edition | `terrain_blob0` | `terrain_blob1` | Bytes to `random_map_count` |
|---|---|---|---|
| ROR, AOE1DE | 2 × `u8` | 5 × `u32` | 23,108 |
| AOE2DE | Absent | Absent | 63 |
| SWGB | 25 × `u8` | 157 × `u32` | 23,760 |
| Others | 21 × `u8` | 157 × `u32` | 23,756 |

The next two fields are `random_map_count` and `random_map_ptr`, both `u32`.

## Random maps

Let M be `random_map_count`.
Read all M [MapInfo](/openage/convert/value_object/read/media/datfile/maps.py) headers first, then M `Map` records in the same order.
For M = 0, the effect bundle count follows `random_map_ptr` immediately.

Each `MapInfo` occupies 72 bytes.
It starts with `map_id` (`i32`), followed by nine `i32` fields and four pairs of counts and pointers.
The nine fields are `border_south_west`, `border_north_west`, `border_north_east`, `border_south_east`, `border_usage`, `water_shape`, `base_terrain`, `land_coverage` and the skipped `unused_id`.
Each pair consists of a `u32` count and an `i32` pointer.

Each `Map` starts with the same nine fields, omitting `map_id`.
Read the four pairs again in the order below, this time consuming the corresponding array immediately after each pair.
The reader uses the count in the `Map` record, even when its pointer is zero.

| Count | Pointer | Array | Bytes per entry |
|---|---|---|---|
| `base_zone_count` | `base_zone_ptr` | `base_zones` (`MapLand`) | 44 |
| `map_terrain_count` | `map_terrain_ptr` | `map_terrains` (`MapTerrain`) | 24 |
| `map_unit_count` | `map_unit_ptr` | `map_units` (`MapUnit`) | 44 |
| `map_elevation_count` | `map_elevation_ptr` | `map_elevations` (`MapElevation`) | 24 |

Each `Map` consumes 68 bytes plus the four arrays.
All fields in this table are `i32` unless another size is shown.

| Entry | Fields in order |
|---|---|
| `MapLand` | `land_id`, `terrain`, `land_spacing`, `base_size`, `zone` and `placement_type` (one `i8` each), two padding bytes, `base_x`, `base_y`, `land_proportion` and `by_player_flag` (one `i8` each), two padding bytes, `start_area_radius`, `terrain_edge_fade`, `clumpiness` |
| `MapTerrain` | `proportion`, `terrain_id`, `number_of_clumps`, `edge_spacing`, `placement_zone`, `clumpiness` |
| `MapUnit` | `unit_id`, `host_terrain`, `group_placing` and `scale_flag` (one `i8` each), two padding bytes, `objects_per_group`, `fluctuation`, `groups_per_player`, `group_radius`, `own_at_start`, `set_place_for_all_players`, `min_distance_to_players`, `max_distance_to_players` |
| `MapElevation` | `proportion`, `terrain`, `clump_count`, `base_terrain`, `base_elevation`, `tile_spacing` |

## Effect bundles

Read `effect_bundle_count` (`u32`), then that many [EffectBundle](/openage/convert/value_object/read/media/datfile/tech.py) records.
Each starts with a name.
In AOE1DE and AOE2DE, skip `name_len_debug` (`u16`), read `name_len` (`u16`) and consume exactly `name_len` bytes.
In every other edition, consume 31 bytes for the name.

Read `effect_count` (`u16`), then that many 11-byte effects without padding.
The meaning of the four attributes depends on the [effect type](/openage/convert/value_object/read/media/datfile/lookup_dicts.py).

| Byte offset | Field | Type |
|---|---|---|
| 0 | `type_id` | `u8` |
| 1, 3, 5 | `attr_a`, `attr_b`, `attr_c` | `i16` each |
| 7 | `attr_d` | `f32` |

The next field after all bundles is `unit_line_count` (`u16`) in SWGB, `civ_count` (`u16`) in ROR and AOE1DE, or `unit_count` (`u32`) in the other editions.

## Worked example

Consider a synthetic AOE2DE stream with two restrictions, three terrains, two player colours and two sounds.
The player colour count starts at byte `12 + 8*2 + 20*2*3 = 148`.
The sound count starts at byte `148 + 2 + 36*2 = 222`.
If the first sound has items with name lengths 1 and 11 and the second has no items, the graphics count starts at byte `222 + 2 + 12 + (14 + 1) + (14 + 11) + 12 = 288`.

With five graphics slots, the first record starts at byte `288 + 2 + 5*4 = 310`.
Suppose only slots 0, 2 and 4 are present.
Their strings contain 8, 13 and 13 bytes respectively, excluding the length fields.
The first graphic has two deltas, the second has three attack sound groups and the third has neither.
The records occupy `12 + 8 + 48 + 2*16 = 100`, `12 + 13 + 48 + 3*24 = 145` and `12 + 13 + 48 = 73` bytes.
The terrain header starts at byte `310 + 100 + 145 + 73 = 628` and the first terrain at byte `628 + 140 = 768`.
If the three strings per terrain contain 1,821 bytes in total across all 200 slots, the random map count starts at byte `768 + 200*412 + 1821 + 63 = 85052`.

Suppose the stream contains three maps.
Across those maps there is one base zone, two terrain entries, two unit entries and two elevation entries.
The effect bundle count starts at byte `85052 + 8 + 3*72 + 3*68 + 44 + 2*24 + 2*44 + 2*24 = 85708`.
For three bundles with name lengths 0, 3 and 6 and effect counts 2, 0 and 1, the unit count starts at byte `85708 + 4 + 3*(4 + 2) + 9 + 3*11 = 85772`.

Continue this example with the [unit headers and civilization](empires-dat-units.md#worked-example).
