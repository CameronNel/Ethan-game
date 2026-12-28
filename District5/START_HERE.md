# Start here

District 5 is a 500 × 500 m map built entirely in Blender. It has **not been opened in Unreal yet**.

![Main street in daylight](Renders/street_day.jpg)

## Look at it in Blender

1. Install Blender 5.3 or newer.
2. Download this whole folder. The map loads its models and textures from the files next to it, so `D5_Map.blend` does not work on its own.
3. Open `Blender/D5_Map.blend`. It needs a strong PC: about 162 million triangles.
4. Pick the lighting from the scene menu at the top right.

| Scene | What it shows |
|---|---|
| `D5_Sunny_24h` | Clear day and starry night |
| `D5_Cloudy_24h` | Overcast |
| `D5_Rain_24h` | Rain, wet stone and puddles |
| `D5_Windy_24h` | Washing, banners and trees moving |
| `D5_GoldenHour` | One fixed evening, in the mood of your reference picture |

**The four 24h scenes are animated.** Drag the timeline: one frame is one minute of the day, so frame 0 is midnight and frame 720 is noon. Sun, moon, stars, lamps and windows all follow it. Press play and a whole day passes in 60 seconds.

To see it without Blender, open `Renders/day_cycle.mp4`. For a 45-second trailer of the whole map, open `Renders/cinematic.mp4` with the sound on.

Each model is also its own file in `Blender/Assets/`. Change one, save it, and the map picks up the change.

## Put it into Unreal 5.6

The import script is written but has never run in Unreal, so work on a copy of your project and do the two-model trial first. The steps are at the top of `Unreal/import_district5.py`. The day and night cycle is Blender only, as you asked.

## Where things are

| Folder | What is in it |
|---|---|
| `Blender/D5_Map.blend` | The whole map |
| `Blender/Assets/` | 429 models, one file each |
| `Export/FBX/` | The same models for Unreal. 103 of them come as two files, solid and see-through |
| `Textures/` | Shared textures, with their sources in `SOURCES.csv` |
| `Renders/` | Pictures, the film, and `route_map.png` with every story point numbered |
| `Data/manifest.csv` | List of every model: size, collision, materials, story scenes, known issues |
| `Data/story_anchors.csv` | Every story point with its own ID and Unreal position |
| `Data/gameplay_markers.csv` | Patrol routes, places for people, roof jumps, canal exits |
| `AGENTS.md` | What is done, what is not, and notes for Codex |

## Decisions I need from you

- **Creatures in the airship cages:** the cages are closed boxes until you decide what players may see.
- **Checkpoint wall material:** I used dark stone with iron plates at the bottom. The brief left this open.
- **`CityStreet_01.blend` and `CHAPTER_01.md`:** I never received these. The story places follow the scene summary in your brief, so please check them against the full chapter.
