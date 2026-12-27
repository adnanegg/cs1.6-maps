# FINAL REPORT (guide format). Details per phase follow below.

**Solved? No.** Typical fps is still 41-49 at spots 1, 2 and 4, with single frames down to 24-26.
The first version (333ab1b) was not measured, so this does not say how much the optimisation gained.

PC / game build / resolution / video mode: Ryzen 5 PRO 2500U, Vega 8, 16 GB, Windows 10 / build 4554 / 1280x720x16 fullscreen / OpenGL
de_dust2 baseline (CT spawn, same weapon): 232-264 typical, 74 lowest

Still view, 3 x 5 s (the guide asks for 10 s). Low = lowest single frame. No bots.

| Spot | fps low | fps typical | wpoly | epoly | worst direction |
|---|---|---|---|---|---|
| 1 CT spawn | 24 | 44 / 45 / 47 | 2,942 | 36,217 | yaw 45: 45 |
| 2 T spawn | 25 | 47 / 41 / 49 | 2,931 | 30,235 | yaw 225: 58 (still view was slower) |
| 3 site A | 55 | 122 / 123 / 122 | 531 | 16,383 | yaw 0: 43 |
| 4 site B | 26 | 41 / 49 / 46 | 1,721 | 46,459 | yaw 135: 32 |
| 5 rope bridge | 32 | 63 / 47 / 44 | 1,566 | 33,510 | yaw 0: 50 |
| 6 fallen tree | 28 | 56 / 52 / 58 | 2,120 | 34,433 | yaw 45: 52 |
| 7 lodge | 69 | 115 / 123 / 125 | 419 | 13,805 | yaw 225: 43 |
| 8 hill path | 59 | 122 / 123 / 123 | 274 | 27,209 | yaw 180: 33 |
| 9 crossroads | 34 | 76 / 80 / 78 | 662 | 35,865 | yaw 90: 54 |
| 10 cave | 60 | 100 / 142 / 142 | 629 | 8,403 | yaw 270: 66 |

| Experiment | spot 1 | spot 5 | spot 6 |
|---|---|---|---|
| r_drawentities 1 -> 0 | 36-44 -> 78 | 57-72 -> 125 | 42-52 -> 108 |
| only wood*.mdl hidden | 36-44 -> 58 | 57-72 -> 109 | 42-52 -> 88 |
| look ahead -> straight down | 37 -> 171 | 42 -> 126 | 36 -> 110 |
| 1280x720 -> 640x480 | no clear gain | no clear gain | no clear gain |
| volume 0.31 -> 0 | no effect | no effect | not measured |
| 10 bots | not measured | not measured | - |
| 3 minutes still | not measured | no slow decline | not measured |

Hitches or slow decline: none that grows with time. Fps rises and falls with the processor clock. Single slow frames remain, cause unknown.
Console errors: no missing models, sounds or sky. overviews/de_amazon.txt is missing.

## Conclusion

1. The processor is the limit, in one thread. Sure: resolution makes no clear difference and the graphics chip is about 20% busy.
2. The amount in view decides the fps. Sure: looking down gives 3 to 4.6 times the fps.
3. The plant models are the largest part that was switched off on its own, but only 30-40% of the frame time at spots 1, 5 and 6. Sure (direct toggle).
   The guide's guess is therefore half right: with every model off, spot 1 still needs 14.5 ms.
4. World polygons are the likely second cause. Fairly sure: two independent fits agree (4.1 and 4.5 ms per 1,000), but they were never switched off alone.
5. Part of the instability is this laptop: its clock moves between 76% and 135% of base. Fairly sure (correlation 0.92 at spot 5, 0.21 at spot 6).

## What to work on first (suggestions; none of these was tested)

1. Heavy views: spot 4 yaw 135, spot 8 yaw 180, spot 3 yaw 0, spots 1 and 2.
2. Terrain drawn behind solid walls: spot 10 yaw 270 (2,838 wpoly), spot 7 yaw 225 (1,980 wpoly). See phase 4.
3. Rough budget from the phase 3 fit, calculated and not measured: about 60 fps needs roughly 1,500 wpoly + 30,000 epoly in view.
   Smaller textures will not help on this PC.
4. If bots matter: ship a finished maps/de_amazon.nav. See phase 4.

## Looks or plays wrong

Seen in still pictures only:
- A thin white horizontal line in the views of site A, also visible at site B.
- Very large butterflies close to the camera at the hill path.
- An orange-red curved band around a tree base at site A. It may be intended.
- No missing or clearly doubled objects seen. Trees changing while walking: not judged by eye in motion.

Pictures with r_speeds visible: folder shots next to this file (spot1 to spot10, phase sheets, p4_views, p4_walk).

---
# de_amazon performance results (real game, measured)

Version tested: commit b4e14dc (bsp md5 D34CD3E15E9D26CABC36824DE27C3CB9). No bots, local game.
The first version (333ab1b) was NOT measured, so there is no before/after for the optimisation.

PC: Ryzen 5 PRO 2500U, Vega 8 integrated, 16 GB DDR4-2400, Windows 10 19045, on mains, Balanced plan.
Game: build 4554 (Jun 15 2009), OpenGL (hw.dll), 1280x720 fullscreen, 16 bpp.
Launch: -steam -game cstrike -noforcemparms -noforcemaccel -condebug. AMX Mod X, ReGameDLL and the user's usual plugins loaded.
Settings: fps_max 999 + developer 1 (without developer 1 this build stays capped at 100), sv_cheats 1.
Missing commands: fps_override, gl_vsync, s_volume.
Held weapon: original USP, 1,103 epoly, included in every epoly figure below unless entities are off.
FPS comes from the r_speeds line of every frame. Yaw 0 = east (+x), 90 = north (+y).

## Phase 1: key spots, standing still, 3 x 5 s

| Spot | typical fps (3 runs) | lowest | wpoly | epoly | slowest of 8 directions |
|---|---|---|---|---|---|
| 5 rope bridge, yaw 90 | 63 / 47 / 44 | 32 | 1,566 | 33,510 | yaw 0: 50 |
| 6 fallen tree, yaw 90 | 56 / 52 / 58 | 28 | 2,120 | 34,433 | yaw 45: 52 |
| 1 CT spawn, yaw 60 | 44 / 45 / 47 | 24 | 2,942 | 36,217 | yaw 45: 45 |

Reference: de_dust2 CT spawn, same weapon: 232-264 typical, 74 lowest, 101 wpoly (an easy view).

## Phase 1: toggles (mean frame time in ms; median fps in brackets)

| Spot | normal, before | r_drawentities 0 | only wood*.mdl hidden | normal, after |
|---|---|---|---|---|
| 5 | 18.8 (57) | 9.1 (125) | 10.2 (109) | 15.5 (72) |
| 6 | 21.0 (52) | 10.5 (108) | 12.9 (88) | 23.3 (42) |
| 1 | 27.9 (36) | 14.5 (78) | 17.9 (58) | 24.5 (44) |

Hiding was done at runtime by a server plugin (EF_NODRAW); no map file was changed.

## Cost estimate from all 45 views (least squares, R2 0.87)

frame ms = 3.1 + 4.1 per 1,000 wpoly + 0.26 per 1,000 epoly
95% ranges: base 1.8-4.4, wpoly 3.4-4.6, epoly 0.22-0.30

This is a correlation: wpoly was never switched off on its own, so part of its cost may be overdraw or something else that grows with it.

## Reading so far

- Plants are the largest single part, but not the only one. With every model hidden, spot 1 still needs 14.5 ms.
- One world polygon costs about as much as 16 model triangles in this estimate. Terrain at spot 1: about 12 ms; models: about 9 ms.
- In-view epoly is 33,000-36,000 at the key spots.
- FPS swings with an unchanged view (single frames 12-28 ms). See phase 2.
- No missing models, sounds or sky in the console. Only: overviews/de_amazon.txt missing, so no overview map.

## Phase 2: resolution, processor clock, graphics load

Same view, 3 x 5 s per spot, typical fps of the 3 runs. Runs 2 and 3 are identical repeats.

| Spot | 1280x720 run 2 | 1280x720 run 3 | 640x480 | lowest at 640x480 |
|---|---|---|---|---|
| 5 | 40 / 41 / 46 | 66 / 67 / 68 | 69 / 68 / 69 | 32 |
| 6 | 55 / 60 / 54 | 51 / 51 / 54 | 55 / 55 / 52 * | 30 |
| 1 | 44 / 38 / 31 | 38 / 35 / 32 | 33 / 39 / 34 | 24 |

\* In the last two 640x480 runs at spot 6 the view was slightly lighter (1,826 wpoly, 29,331 epoly). Reason not found.

- 640x480 has a third of the pixels but gives no clear gain. Corrected for clock speed: about +6% at spot 5, +12% at spot 6 (lighter view), +1% at spot 1.
- Graphics chip 3D load: about 20% on average, 35% at most. The processor is the limit, in one thread.
- The processor clock moved between 76% and 135% of its 2.0 GHz base while playing.
- Fps follows the clock: correlation 0.92 at spot 5, 0.73 at spot 1, 0.21 at spot 6.
  Spot 5: 41 fps with the clock below 90%, 61 fps at 100% or more, same view.
- So part of the instability is this laptop, not the map. Compare versions only over repeated runs.
- Single-frame jumps inside one second remain and are not explained by this.

Consequence: smaller textures or less overdraw will not help here. Fewer world polygons, fewer model triangles and vertices will.
## Phase 3: the other 7 spots (plus spot 5 repeated as a control)

1280x720, same settings, one game session, average clock 105%, graphics load 24%.
Still view = 3 x 5 s. Each direction = 1.2 s, so its fps is less exact than the still runs.

| Spot | still view | typical (3 runs) | lowest | wpoly | epoly | slowest direction: fps, wpoly, epoly |
|---|---|---|---|---|---|---|
| 2 T spawn | yaw 215 | 47 / 41 / 49 | 25 | 2,931 | 30,235 | yaw 225: 58, 2,778, 28,143 |
| 3 site A | yaw 90 | 122 / 123 / 122 | 55 | 531 | 16,383 | yaw 0: 43, 1,953, 42,454 |
| 4 site B | yaw 180 | 41 / 49 / 46 | 26 | 1,721 | 46,459 | yaw 135: 32, 2,499, 42,666 |
| 7 lodge | yaw 90 | 115 / 123 / 125 | 69 | 419 | 13,805 | yaw 225: 43, 1,980, 18,703 |
| 8 hill path | yaw 45 | 122 / 123 / 123 | 59 | 274 | 27,209 | yaw 180: 33, 2,206, 44,074 |
| 9 crossroads | yaw 180 | 76 / 80 / 78 | 34 | 662 | 35,865 | yaw 90: 54, 2,362, 38,160 |
| 10 cave | yaw 180 | 100 / 142 / 142 | 60 | 629 | 8,403 | yaw 270: 66, 2,838, 12,796 |
| 5 bridge (control) | yaw 90 | 67 / 71 / 70 | 33 | 1,566 | 33,510 | yaw 180: 54, 1,795, 39,629 |

Models on/off, median fps:

| Spot | normal before / after | wood*.mdl hidden | r_drawentities 0 |
|---|---|---|---|
| 2 | 43 / 50 | 65 | 85 |
| 3 | 122 / 121 | 186 | 208 |
| 4 | 50 / 52 | 94 | 114 |
| 7 | 166 / 167 | 195 | 204 |
| 8 | 121 / 121 | 223 | 247 |
| 9 | 80 / 46 | 94 | 182 |
| 10 | 144 / 84 | 168 | 198 |
| 5 | 69 / 67 | 110 | 132 |

Spots 7, 9 and 10 changed speed during the test (clock), so treat their toggles as rough.

Cost estimate from these 120 views alone (independent of phase 1), R2 0.91:
frame ms = 2.5 + 4.5 per 1,000 wpoly + 0.25 per 1,000 epoly
95% ranges: base 2.0-3.1, wpoly 4.0-5.0, epoly 0.22-0.28. Phase 1 gave 3.1 / 4.1 / 0.26.

Where to look first:
1. Spot 4 yaw 135, spot 8 yaw 180, spot 3 yaw 0, spots 1 and 2: over 1,900 wpoly together with 28,000-46,000 epoly.
2. Spot 10 yaw 270: 2,838 wpoly are drawn while standing in the cave. Spot 7 yaw 225: 1,980 wpoly from inside the lodge.
   Followed up in phase 4: in the cave it is very likely hidden and not culled.
3. In-view epoly at spot 4 is 46,459 of the 56,462 the guide counts for all directions together, so the sectors there cull little.

No missing models, sounds or sky in the console at any spot. No missing or doubled objects seen in the still views.

## Phase 4: view direction, sound, 3 minutes, moving, bots

Sound, mean frame ms, 3 pairs (volume 0.31 / 0): spot 1 27.3/26.9, 25.2/30.3, 26.8/26.4; spot 5 17.4/17.6, 17.9/17.3, 17.5/15.8. No effect.

View direction, median fps ahead -> straight down:

| Spot | fps | wpoly | epoly |
|---|---|---|---|
| 1 | 37 -> 171 | 2,942 -> 24 | 36,217 -> 16,343 |
| 5 | 42 -> 126 | 1,566 -> 85 | 33,510 -> 11,683 |
| 6 | 36 -> 110 | 2,120 -> 73 | 34,433 -> 13,215 |

3 minutes at spot 5: only the first 147 s count, then the view changed by itself (reason unknown).
10 s medians: 51 58 69 71 72 72 70 68 66 71 47 44 63 68. One frame under 25 fps (23, at 108 s).
The dip at 100-120 s matches a processor clock drop to 82-84%. No slow decline and no console message.

Terrain behind walls (p4_views.jpg): in the cave at yaw 270 the picture is only solid rock, yet 2,838 wpoly and 12,796 epoly are drawn.
So most of that is very likely hidden and not culled. Lodge yaw 225: mostly walls, one window and a doorway, 1,980 wpoly / 18,703 epoly.

Rope bridge, height at x 700, y 160, yaw 90 (player origin z, standing = 61):

| z | 61 | 75 | 90 | 105 | 130 |
|---|---|---|---|---|---|
| epoly | 33,510 | 33,510 | 33,510 | 33,510 | 58,856 |
| wpoly | 1,566 | 1,570 | 1,617 | 1,633 | 1,648 |

The jump in epoly starts between z 105 and 130, above the roughly 45 units of a normal jump. At this point it does not affect normal play.
It does affect a camera or player higher up. Whether near and far versions are both sent there was not checked.

Walking over the bridge, y -650 to 790 (yaw 90): median 61 fps, low 26, epoly 29,952 to 45,418.
Epoly changes in steps on the way, by up to about 8,000 at once. Back (yaw 270, y 790 to 576): median 46, low 31.

Note added when publishing: shots/p4_walk.jpg does not match this range. Its frames on the bridge read roughly 55,000 to 63,000 epoly.
It was probably taken with a higher camera (compare 58,856 at z 130 above), but that is not confirmed. Do not use that picture for the walking figures.

Bots: NOT MEASURED. The map has no .nav file, so the game started building one when the first bot joined.
After about 10 minutes it was still at "Merging navigation areas..." with one processor core busy, and the test was stopped at the user's request.
No .nav file was saved. How long the build takes in total is unknown. Anyone adding bots without that file will probably meet the same wait.
(The Windows clock jumped forward by one hour at 22:07:50 during this, so file times suggest a longer build than it was.)