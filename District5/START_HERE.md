# Start here

District 5 is a 500 × 500 m map built entirely in Blender. It has **not been opened in Unreal yet**.

![Main street at golden hour](Renders/street_golden.jpg)

## Look at it in Blender

1. Install Blender 5.3 or newer.
2. Download this whole folder. The map loads its models from the files next to it, so `D5_Map.blend` does not work on its own.
3. Open `Blender/D5_Map.blend`.
4. Pick the lighting from the scene menu at the top right: **D5_Daylight** or **D5_GoldenHour**.

Each model is also its own file in `Blender/Assets/`. Change one, save it, and the map picks up the change.

## Put it into Unreal 5.6

The import script is written but has never run in Unreal, so work on a copy of your project and do the two-model trial first. The steps are at the top of `Unreal/import_district5.py`.

## Where things are

| Folder | What is in it |
|---|---|
| `Blender/D5_Map.blend` | The whole map |
| `Blender/Assets/` | 405 models, one file each |
| `Export/FBX/` | The same 405 models for Unreal |
| `Textures/` | Shared textures |
| `Renders/` | Pictures, plus `route_map.png` with every story point numbered |
| `Data/manifest.csv` | List of every model: size, collision, materials, story scenes, known issues |
| `Data/story_anchors.csv` | Every story point with its own ID and Unreal position |
| `Data/gameplay_markers.csv` | Patrol routes, places for people, roof jumps, canal exits |
| `AGENTS.md` | What is done, what is not, and notes for Codex |

## Decisions I need from you

- **Creatures in the airship cages:** the cages are closed boxes until you decide what players may see.
- **Checkpoint wall material:** I used dark stone with iron plates at the bottom. The brief left this open.
- **`CityStreet_01.blend` and `CHAPTER_01.md`:** I never received these. The story places follow the scene summary in your brief, so please check them against the full chapter.
