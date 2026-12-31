# Performance test in the original game: what to measure next

The first run (`RESULTS.md`) showed that some maps are far too slow. It took single readings at spawns and bombsites while the PC was in use. **Steady 100 fps with 10 bots now decides whether a map is finished**, so this test has to be solid. It decides which maps get cut, and by how much.

**Test the released maps in `cstrike/` on the branch `main`.** The branch `to-test` holds the sources; the maps there are the same or not yet tested.

## Rules

- PC idle: no other programs, on mains, the power plan written down. Game in the foreground, normal priority, full screen, the owner's usual resolution.
- Same settings for every map. Uncapped: `fps_max 999` and `developer 1` (without it this build stays at 100), `sv_cheats 1`, `r_speeds 1`.
- `de_dust2`, `de_inferno` and `de_aztec` come from the owner's own game. Do not add files of the game to this repository.
- Put the owner's settings back afterwards.
- Report what was measured. If something could not be measured, say so; no estimates in the result tables.

## Part 1: the spots (most important)

**What is left after the big test (`results/RESULTS.md`), in this order:** `de_tidemark` and `de_medina` **first** (rebuilt on 31 December with frames, windows, doors and roof edges as models; their views in `spots.csv` are new, and eight more maps get the same work if these two hold 100), then `de_moonbase` (one view is calculated at 89), `de_condemned`, `de_yesterday` and `de_fathom` (never measured), then the rebuilt `de_venezia`, `de_corsair` and `de_hanoi` (made lighter after that test, same views plus the new 8 and 9), then `de_updraft` (only its winds changed). `de_aztec` once more in the same session as a yardstick. The other maps have not changed.

**`de_updraft`:** two of its three rising winds (x -1152 y 557 and x 2099 y -1382) were set anew. Run into each from the south, and once more with a jump at the edge: you should come down on the roof without losing health.

**`de_condemned`**, a housing estate that is blown up in two steps, 40 and 80 seconds after the freeze time. Measure the views before the first blast and once more after the second. Then check, **in the second and third round too**: does a soft horn come five seconds before each blast, do the walls fall, and does everything stand again in the next round? Walk up the ramp (x -50 y -950) and over the bridge (x -160 y 500 z 150). Is the horn too loud or too harsh, can you still hear steps during the blast? Does the yellow box at (x -563 y -666) set the first blast off early, and only once? Does somebody who stands under a falling wall die, and is nobody hurt who stands two steps beside it?

**`de_yesterday`**, one town in two times, joined by doorways with a misty picture in them. First walk through each of the five, both ways: does the view turn straight ahead without a jolt, does anyone get stuck when three players rush through together, or when somebody stands on the exit? They are at (x, y) -1200 -1157, 48 -1085, 1232 -1173, -1104 1027 and 432 1091. Then blow open the cracked wall in the mill passage of 1920 (x 294 y -1318): the same wall today (x 294 y 2138) must be gone, and both must stand again in the next round. Today's wall alone must take no damage.

**`de_fathom`**, a station under water. Test the views first with all glass whole. Then note what does not work: stand in the west tunnel (x -1056 y -768 z -136), shoot a pane: does the water come up inside within ten seconds, can you swim out through the hole and up into the bell of air (x -1126 y 0, its mouth at z -130) and breathe there? Come up in the pool of A (x -448 y 1715), of B (x 2010 y -1395) and of the dock (x -2138 y -1434) and climb out by the ladders. Is the tunnel dry again in the next round?

**Then `de_moonbase`**, built just as light. Also try what is new in it, and note what does not work: weight changes at the air locks (light outside, normal inside), a running jump from the west canyon onto the roof of the air lock (x -1754 y 371, look east), the glass over the greenhouse (stand on the roof at x -820 y 450, shoot a pane, drop in) and the glass lid over site B (x 1600 y -781).

**Then `de_tidemark`**, where the sea comes in. The water starts to rise 45 seconds into the round, is up after 25 more, stays for a minute and runs out again. Test the views twice: with the sea out and with the sea in (say which). Also note: (new since the clock was rebuilt) does the water rise in the second and third round too, 45 seconds in (a new round starts with the sea running out), and do the floating bridges go down again with the water, do the two floating bridges carry a player up without hurting them (stand at x 0 y 1170 at 40 seconds), can you wade over the sand at high water with the head above it, swim in through the west door of the mill (x 1466 y -614) and come up the well in the fort (x -38 y 474).

`spots.csv` has 125 views: 17 maps, each with 6 heavy ones and a typical one, `de_hanoi`, `de_venezia` and `de_corsair` two more. x, y, z is the **eye** (not the feet), yaw 0 = east, 90 = north, pitch 0. The heavy ones were calculated, so a really worse direction nearby is worth a note.

At each view:

1. Set the camera there, wait 2 seconds, then measure for 5 seconds. Note the median fps, the **slowest 1% of frames** (as fps), and `wpoly` and `epoly` from `r_speeds`.
2. Do this **without bots**, then **with 10 bots** that stand still (`bot_stop 1` or `bot_zombie 1`) and are not in the picture.
3. Three rounds over the whole list, in a different order of maps each time, so that a slow phase of the PC does not hit one map only.

If time is short: first all maps with 10 bots, then the round without bots.

## Part 2: what costs the time

At heavy view 1 of `de_venezia`, `de_corsair`, `de_hanoi`, `de_lofoten` and `de_inferno`, without bots. Change one thing, measure, change it back, measure again:

| Change | Question |
|---|---|
| `r_drawentities 0` | how much are models (this also hides doors and water) |
| look straight down | what is left when almost nothing is in view |
| 640x480 | processor or graphics chip |
| AMX Mod X and plugins off | how much are the plugins |
| 10 bots that stand, then 10 that play | bots as such, and their thinking |

## Part 3: a real round

On every map, 10 bots play for 3 minutes while the camera follows one of them, changing every 20 seconds. Note the median, the slowest 1%, the share of time below 100 fps and below 60 fps, and where the five slowest moments were (x, y, z, yaw).

## What to deliver

1. `testing/real_game/results/spots.csv`: the same rows with `round, bots, fps_median, fps_low1, wpoly, epoly` added, one line per measurement.
2. `testing/real_game/results/RESULTS.md`: PC, game build, resolution and settings; one table per part; a short conclusion that separates what is sure from what is guessed; what was not done.
3. A picture of the slowest view of each map, with `r_speeds` visible.
4. Commit to `main` (no force-push). Change nothing in `cstrike/` or `source/`.

## How it is judged

| Result with 10 bots | Verdict |
|---|---|
| slowest 1% at 100 or more in all heavy views | passes |
| median at 100 or more, slowest 1% below | trim those views |
| median below 100 | cut hard, or change the layout |

If an original map also misses a line, that line is wrong for this PC: say so, and the originals become the measure.
