# de_amazon: performance test guide

**Reported problem:** FPS is unstable, mostly 20 to 60.
**Goal of this test:** find out what costs the frames, and where. Please report numbers, not only impressions.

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

| # | Spot | x, y | Model triangles potentially visible * | World polygons potentially visible * |
|---|---|---|---|---|
| 1 | CT spawn, ranger post (southwest) | -2400, -2850 | 149,522 | 2,654 |
| 2 | T spawn, logging camp (northeast) | 3000, 3000 | 157,068 | 3,078 |
| 3 | Site A, stilt village | -1850, 1850 | 187,780 | 2,103 |
| 4 | Site B, plane wreck | 2050, -1650 | 114,698 | 1,149 |
| 5 | Middle of the rope bridge | 700, 160 | 203,322 | 2,238 |
| 6 | Middle of the fallen giant tree | -1500, -260 | 221,076 | 2,409 |
| 7 | Inside the lodge | 480, 2400 | 125,170 | 1,918 |
| 8 | Hill path | 1680, 1330 | 132,338 | 2,334 |
| 9 | Crossroads in the south | -300, -1160 | 119,324 | 1,249 |
| 10 | Inside the cave | -440, 3440 | 185,640 | 2,755 |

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

## What we suspect

The models, above all the plants. The map holds 242,170 model triangles, and 164,652 of them are the jungle:
59 large models named `models/de_amazon/wood*.mdl`, each holding all plants of one area. If one corner of such an area is in view,
all of it is drawn. This is a hypothesis; the experiments above are meant to confirm or refute it.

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
