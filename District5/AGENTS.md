# Notes for Codex and other agents

Read [START_HERE.md](START_HERE.md) for the layout of this folder and [README.md](README.md) for test results and rebuild steps.

**Status: complete in Blender 5.3.1, never opened in Unreal.** There was no Unreal project in this repository, so nothing about collision, navigation, swimming or frame rate has been checked in the engine.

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
| 500 × 500 m boundary | PARTIAL | 500 × 500 m including the outer walls. The space inside them is 465 × 484 m |
| Canal, both banks, under the scanner gate, grates | DONE | Water 3.2 m deep; 26 exits a player can reach on foot |
| Swimming volumes | NOT STARTED | Needs Unreal |
| Bridges (4 designs) | DONE | Stone, iron, covered, wood |
| Iron outer wall cannot be climbed | DONE | 45 m high; no jump reaches it (`roof_test.json`) |
| Story scenes 1 to 27 | DONE | All 27 have labelled points; all 57 at ground level can be walked to |
| 15 shops, 10 homes, 4 rooftop houses | DONE | On the route map; story interiors are counted separately |
| Story interiors furnished | DONE | The scanner tower's upper floors are empty |
| Roofs reachable by normal jumps | DONE | 685 of 686 (`roof_test.json`) |
| Large gap that needs a power | DONE | 8.5 m at the opening race, with a way round |
| Loose tile | PARTIAL | 5 start positions; no end position |
| Outside stairs | DONE | 43 of 43 climbable (`level_test.json`), but steep at about 47° |
| Building height 12 to 16 m, 4 to 5 storeys | PARTIAL | 648 of 686 are 12 to 16 m, the rest 11 m. Most have 4 storeys, 24 have 3, none has 5 |
| Street and alley widths | DONE | Alleys 2.5 m, streets 5 m, lanes 4.5 m, avenues 9 m |
| 20 kinds of hiding place | PARTIAL | 18 of the 20 are marked, 2,890 places. Doorways are only 24 cm deep, too shallow to hide in; sloping roofs exist but are not marked |
| 20 microdetails | PARTIAL | 14 made. Missing: dirty windows, worn steps, broken roof corners, patched laundry, faded shop signs, repaired crystal mechanisms |
| Water pipes along every house | PARTIAL | 305 of 686 houses have a pipe within 2 m |
| A flame near every house | DONE | 677 of 686 have a lamp within 2 m |
| Crystals grey with red aura | DONE | Colours follow the brief; exact values were left open |
| Clinic and bunker states | DONE | See the table above |
| Daylight and golden hour | DONE | Two Blender scenes |
| Night, cloud, rain and wind | PARTIAL | Lamps and windows glow and puddles exist. No night scene, wet materials or wind movement |
| Airship route and camera points | DONE | 5 route points, 5 camera points |
| Patrol, idle, jump and cover markers | DONE | 3,556 markers; 819 of 819 street markers stand on ground a player can reach |
| Kit quantities in section 10 of the brief | PARTIAL | All met except shopfronts: the 15 shops share 5 building designs, each with its own sign and goods |
| Levels of detail for non-Nanite models | NOT STARTED | 100 models with see-through parts need them |
| Easter eggs | PARTIAL | Made: outhouse, lion carving, fish, five figurines, portrait, tiled roof with lattice windows. Not made: heraldry, floating lanterns |
| Performance profile | NOT STARTED | No frame rate has been measured, and none is claimed |

## Choices made where the brief was open

- The checkpoint wall is dark stone with iron plates at its foot, 25 m high.
- The break-in happens at the checkpoint wall, not the ancient iron wall, as the brief warned.
- Airship cages are closed boxes.
- Outside the walls there is only distant scenery. It cannot be reached.
- `CityStreet_01.blend`, `CHAPTER_01.md`, `WORLD_LORE.md` and `IMPLEMENTATION.md` were not supplied.

## Known issues

- Cloth, leaves, glass, rope, paper, straw and water are single sheets. Their Unreal materials must be two-sided; the importer sets this.
- Canal water, smoke and flames are still. Replace them with Unreal water and Niagara.
- Windows, stains and the skyline use textures baked from Blender, so each lit window looks alike in Unreal, unlike in the pictures.
- Street lamps get real lights only with `level(street_lamps=True)`. That adds 332 lights, so measure it.

## Next tasks

1. Import into a copy of the project, run `size_check()`, and fix what Unreal rejects.
2. Walk and jump the map with both characters. Compare their real jump with 1.5 m up and 5.5 m across; the limits are at the top of `Scripts/test_roofs.py`.
3. Add canal swim volumes, navigation and the loose-tile fall.
4. Profile a street, a roof, the market and an interior. Record resolution, settings and frame times.
5. Convert repeated props to instances if the profile shows a need.
6. Fill the gaps in the table above.
