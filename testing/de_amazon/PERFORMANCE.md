# de_amazon: performance test guide

**Reported problem (first version):** FPS was unstable, mostly 20 to 60. This is the third version. The second one was measured at 41 to 49 fps in typical heavy views (`results/RESULTS.md`); this one is not measured yet.
**Goal of this test:** find out whether that is solved, and if not, what costs the frames, and where. Please report numbers, not only impressions.

## Setup

1. Copy everything inside `cstrike/` (`maps`, `sound`, `models`, `gfx`) into the game's `cstrike` folder, overwriting old files.
2. Delete an older `models/de_amazon` folder before copying. The matching `maps/de_amazon.nav` is included.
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

| # | Spot | x, y | Worst direction (yaw) * | Model triangles there * | World polygons there * | Estimated fps * |
|---|---|---|---|---|---|---|
| 1 | CT spawn, ranger post (southwest) | -2400, -2850 | 100 | 19,324 | 1,338 | 79 |
| 2 | T spawn, logging camp (northeast) | 3000, 3000 | 220 | 15,589 | 1,497 | 81 |
| 3 | Site A, stilt village | -1850, 1850 | please find it | | |  |
| 4 | Site B, plane wreck | 2050, -1650 | please find it | | |  |
| 5 | Middle of the rope bridge | 700, 160 | 180 | 22,828 | 1,316 | 74 |
| 6 | Middle of the fallen giant tree | -1500, -260 | 80 | 17,528 | 1,780 | 73 |
| 7 | Inside the lodge | 480, 2400 | please find it | | |  |
| 8 | Hill path | 1680, 1330 | 180 | 26,004 | 1,139 | 73 |
| 9 | Crossroads in the south | -300, -1160 | 100 | 19,555 | 983 | 87 |
| 10 | Inside the cave | -440, 3440 | 280 | 26,024 | 796 | 80 |
| 11 | West ford | -2950, -330 | 0 | 22,867 | 1,545 | 70 |

\* Calculated from the compiled map for a 90 degree view and the cost formula from the last test (`source/maplib/lab/cost.py`). Large differences are important: please report them.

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

- Terrain and houses hidden behind hills are no longer sent to the player.
- Plants and props have a near version (up to about 480 units), a far version (up to about 1150) and flat pictures beyond that.
- New houses, inside walls, furniture and props. Things no longer stand in slopes.

Please also look for side effects: holes in distant hills, the thin white line seen near site A last time, trees that change visibly while walking, objects that are missing or doubled,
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
