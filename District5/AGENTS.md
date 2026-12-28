# Notes for Codex and other agents

Read [START_HERE.md](START_HERE.md) for the layout of this folder and [README.md](README.md) for test results and rebuild steps.

**Status: built and tested in Blender 5.3.1, never opened in Unreal.** There was no Unreal project in this repository, so nothing about collision, navigation, swimming or frame rate has been checked in the engine.

## Before you import

1. Work on a copy or branch of the Unreal project. The brief forbids replacing its architecture.
2. Follow the steps at the top of `Unreal/import_district5.py`. Run `trial()` first: `SM_Lamp_A` must come in 470 cm tall.
3. After `assets()`, `size_check()` must report 0 problems.

`Unreal/test_import_offline.py` runs the importer against a stand-in for Unreal. It proves the coordinates and data are right, not that Unreal accepts every call.

## Interaction contract

**Coordinates.** Blender metres become Unreal centimetres with Y flipped: `(x, y, z)` → `(100x, -100y, 100z)`, and yaw changes sign. The CSV files already hold Unreal values.

**IDs.** Keep these stable. `Scripts/04_layout.py` creates them, so changing the layout can renumber props.

| What | Where | Example |
|---|---|---|
| Every placed object | `Data/placements.json`, `id` | `Bld_A12_001` |
| Story points | `Data/story_anchors.csv`, `unique_id` | `D5_S10_GuardPositionBattlementS` |
| Patrol, idle, jump, canal and stair markers | `Data/gameplay_markers.csv`, `id` | `D5_Patrol_0001` |
| Hiding places | `Data/hiding_places.csv`, `object_id` | |

**Tags the importer puts on each actor:** the folder name, plus `story:`, `hide:` and `use:` where they apply.

**Per-model properties** in `Data/manifest.csv`: `breakable`, `moving_part`, `element` (water, fire, earth), `collision`, `sockets`. These are proposals. Everything not marked breakable is meant to be protected.

**Split models.** Nanite cannot draw see-through materials, so 103 models are two FBX files with the same origin: `SM_X.fbx` (solid, Nanite, collision) and `SM_X_Clear.fbx` (glass, water, stains). `fbx_clear` in the manifest names the second file, and the importer attaches it to the first.

**Clock hands.** The hands on the clock tower and scanner gate are separate models, `SM_ClockHand_Hour` and `SM_ClockHand_Minute`. In Blender they follow the time of day. In Unreal they stand still at 10:09; turn them about their own Y axis, where 0° is twelve o'clock.

**World states.** Two copies of each site sit in the same place. The importer shows the first and hides the second. Show one and hide the other, collision included.

| Site | Start | Later |
|---|---|---|
| Clinic | `STATE_Clinic_Intact` | `STATE_Clinic_Devastated` |
| Rooftop bunkers | `STATE_Bunkers_Construction` | `STATE_Bunkers_Finished` |

**Materials.** Red crystal glow, lit windows and flames use the `Glow` and `GlowStrength` parameters. On crystals only the red veins glow; the body stays grey. Vertex colour red is grime and green is a small shade change from stone to stone.

## Requirements

DONE means built in Blender and checked there. Nothing below is confirmed in Unreal.

| Requirement | Status | Evidence or gap |
|---|---|---|
| Map opens in Unreal 5.6 | NOT STARTED | Importer written, not run |
| 500 × 500 m boundary | DONE | Streets and houses fill the space up to the walls, which stand at the edge |
| Canal, both banks, under the scanner gate, grates | DONE | Water 3.2 m deep; 25 exits a player can reach on foot |
| Swimming volumes | PARTIAL | `SM_CanalSwimVolume` has the shape of the water. Swimming itself needs Unreal |
| Bridges (4 designs) | DONE | Stone, iron, covered, wood |
| Iron outer wall cannot be climbed | DONE | 45 m high; no jump reaches it (`roof_test.json`) |
| Story scenes 1 to 27 | DONE | All 27 have labelled points; all 57 at ground level can be walked to |
| 15 shops, 10 homes, 4 rooftop houses | DONE | On the route map; story interiors are counted separately |
| Story interiors furnished | DONE | In the scanner tower only the research room is an interior. The other storeys are solid |
| Roofs reachable by normal jumps | DONE | 789 of 790 (`roof_test.json`) |
| Large gap that needs a power | DONE | 8.5 m at the opening race, with a way round |
| Loose tile | DONE | 4 tiles, each with a start and a landing position (`gameplay_markers.csv`). The fall is not animated |
| Outside stairs | DONE | 40 of 40 climbable (`level_test.json`), but steep at about 47° |
| Building height 12 to 16 m, 4 to 5 storeys | PARTIAL | 777 of 790 are 12 to 16 m, the rest 11 m or a little more. Counted from the designs of the standard houses: 27 have 5 storeys, 685 have 4 and 23 have 3 |
| Street and alley widths | DONE | Alleys 2.5 m, streets 5 m, lanes 4.5 m, avenues 9 m |
| 20 kinds of hiding place | DONE | All 20 are marked, 3,047 places |
| 20 microdetails | DONE | All 20 made. The last six were dirty windows, worn steps, broken roof corners, patched laundry, faded signs and repaired crystal mechanisms |
| Water pipes along every house | DONE | 786 of 790 houses have a glass pipe within 2 m |
| A flame near every house | DONE | All 790 have a lamp within 2 m |
| Crystals grey with red aura | DONE | Colours follow the brief; exact values were left open |
| Clinic and bunker states | DONE | See the table above |
| Daylight and golden hour | DONE | `D5_Sunny_24h` and `D5_GoldenHour` |
| Night, cloud, rain and wind | DONE | Four animated 24-hour scenes in Blender. Not made for Unreal, by request |
| Airship route and camera points | DONE | 5 route points, 5 camera points |
| Patrol, idle, jump and cover markers | DONE | 4,348 markers; 849 of 849 street markers stand on ground a player can reach |
| Kit quantities in section 10 of the brief | DONE | 15 shopfront designs exist. The 15 walk-in shops still share 5 building shells |
| Levels of detail for non-Nanite models | PARTIAL | Solid parts use Nanite. See-through parts are split off and small, 3,596 triangles at most; the importer asks Unreal to simplify them, untested |
| Easter eggs | DONE | Outhouse, lion carving, fish, five figurines, portrait, tiled roof with lattice windows, heraldry on banners, floating lanterns |
| Performance profile | NOT STARTED | No frame rate has been measured, and none is claimed |

## Choices made where the brief was open

- The checkpoint wall is dark stone with iron plates at its foot, 25 m high.
- The break-in happens at the checkpoint wall, not the ancient iron wall, as the brief warned.
- Airship cages are closed boxes.
- Outside the walls there is only distant scenery. It cannot be reached.
- `CityStreet_01.blend`, `CHAPTER_01.md`, `WORLD_LORE.md` and `IMPLEMENTATION.md` were not supplied.

## Known issues

- Cloth, leaves, grass, glass, wall stains, rope, paper, straw and water are single sheets. Their Unreal materials must be two-sided; the importer sets this.
- Canal water, smoke and flames are still. Replace them with Unreal water and Niagara.
- Rooms behind windows, puddles and the skyline are simpler in Unreal than in the pictures, because Blender makes them with its own shader effects.
- Street lamps get real lights only with `level(street_lamps=True)`. That adds 332 lights, so measure it.

## Next tasks

1. Import into a copy of the project, run `size_check()`, and fix what Unreal rejects.
2. Walk and jump the map with both characters. Compare their real jump with 1.5 m up and 5.5 m across; the limits are at the top of `Scripts/test_roofs.py`.
3. Turn `SM_CanalSwimVolume` into a water volume; add navigation and the loose-tile fall.
4. The map now holds about 162 million triangles before Nanite. Profile a street, a roof, the market and an interior. Record resolution, settings and frame times.
5. Convert repeated props to instances if the profile shows a need.
6. Fill the gaps in the table above.
