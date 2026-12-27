# de_amazon: performance test guide

**Reported problem (first version):** FPS was unstable, mostly 20 to 60. This is the optimised version; its fps in the original game is not measured yet.
**Goal of this test:** find out whether that is solved, and if not, what costs the frames, and where. Please report numbers, not only impressions.

## Setup

1. Copy everything inside `cstrike/` (`maps`, `sound`, `models`, `gfx`) into the game's `cstrike` folder, overwriting old files.
2. If bots are used, delete an older `maps/de_amazon.nav` first. It belongs to the previous layout.
3. Start a **local** game, and first test **without bots**. In the console:

```
sv_cheats 1
fps_max 999
fps_override 1
gl_vsync 0
r_speeds 1
restart
```

`r_speeds 1` prints fps, frame time, `wpoly` (world polygons) and `epoly` (model polygons). `noclip` helps to reach the spots.
Some builds lack one of these commands; write down which.

Also write down: CPU, GPU, RAM, resolution, video mode (OpenGL / software), game build (`version`), launch options and custom configs.

## Where to measure

Stand still for 10 seconds, note the lowest and the typical fps, `wpoly` and `epoly`. Then turn a full circle and note the worst direction.
Coordinates are map units (x, y); north is +y. `plan.png` shows the layout, `screenshots.jpg` shows the places.

| # | Spot | x, y | Model triangles, first version * | Model triangles now * | World polygons potentially visible * |
|---|---|---|---|---|---|
| 1 | CT spawn, ranger post (southwest) | -2400, -2850 | 149,522 | 37,752 | 3,225 |
| 2 | T spawn, logging camp (northeast) | 3000, 3000 | 157,068 | 31,438 | 3,197 |
| 3 | Site A, stilt village | -1850, 1850 | 187,780 | 52,386 | 2,154 |
| 4 | Site B, plane wreck | 2050, -1650 | 114,698 | 56,462 | 2,638 |
| 5 | Middle of the rope bridge | 700, 160 | 203,322 | 61,610 | 2,250 |
| 6 | Middle of the fallen giant tree | -1500, -260 | 221,076 | 60,126 | 2,444 |
| 7 | Inside the lodge | 480, 2400 | 125,170 | 40,530 | 2,148 |
| 8 | Hill path | 1680, 1330 | 132,338 | 62,736 | 2,380 |
| 9 | Crossroads in the south | -300, -1160 | 119,324 | 63,314 | 2,543 |
| 10 | Inside the cave | -440, 3440 | 185,640 | 19,948 | 3,076 |

\* Calculated from the compiled map's visibility data, for all directions together, before the engine drops what is behind the player.
`epoly` in the game should be lower. If it is not, that is important.

## Experiments

Do these at spots 1, 5 and 6, changing one thing at a time, and note fps before and after.

1. `r_drawentities 0` hides all models (and doors, water and other brush entities). A big jump means that models are the bottleneck.
2. Look straight down, then along the longest view. A big difference means that the amount in view matters.
3. 640x480 against the normal resolution. No change means that the CPU is the limit, not the graphics card.
4. `s_volume 0`, then `volume 0`. This rules out the sound.
5. The same spots on `de_dust2`, as the baseline for this computer.
6. Then add 10 bots and repeat spots 1 and 5, to separate the cost of the map from the cost of the bots.
7. Wait 3 minutes at one spot. Note whether fps falls slowly, or drops at certain moments (for example when an animal sound starts).

## What was changed

The first version drew every plant of a large area as soon as one corner of it was in view. Now:

- Plants and props are grouped in 800-unit sectors. Each sector has a near version (up to about 850 units), a far version (up to about 2100),
  a horizon version beyond that, and ground cover that is only drawn within about 1300 units.
- `source/maplib/lod.py` edits the visibility data of the compiled map, so each version is only sent where it is needed,
  and most of what is hidden behind hills and houses is not sent at all.

Please also look for side effects: trees that change visibly while walking, objects that are missing or doubled,
or things that disappear although they should be in view. Note the position.

## Report format

```
PC / game build / resolution / video mode:
de_dust2 baseline: fps
Spot | fps low | fps typical | wpoly | epoly | worst direction
Experiment | spot | fps before | fps after
Hitches or slow decline: when, where
Console errors (missing models, sounds, sky):
Anything that looks or plays wrong:
```
