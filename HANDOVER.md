# Handover, 31 December 2026

Read this first, then [ONBOARDING.md](ONBOARDING.md) (the owner's rules, how everything works, traps). This file says **where the work stopped, what comes next and how to do it**. Replace what is out of date here; do not pile new notes on top.

## First: the right branch

| Branch | What it holds |
|---|---|
| `main` | what players download: the released maps in `cstrike/`, the documents, the performance test. **Its `source/` is old** and has no source for the six newest maps |
| `to-test` | the same released maps **and all current sources and tools**. Work here |

```
git fetch origin && git checkout to-test && cd source
```

## Where it stopped

14 maps are released and in `cstrike/`. All passed `lab/test.sh` as far as it existed when they were built; nothing is half done. The running job is **"finished buildings"**: the owner said that entrances and doors look boxy and machine made, windows sit at random places and closed doors look unfinished. Everything on a wall must have a reason, and what is only decoration must look good. The table says which maps are done.

Slowest 1 % of the frames at the heaviest view, 10 bots. "Measured" is the original game, "calculated" is `lab/heavy.py` on 31 December. Where a map was rebuilt after its measurement, the old number says nothing about the file of now.

| Map | Finished buildings | Calculated | Measured | Remark |
|---|---|---|---|---|
| `de_tidemark` | done, corners and strays too | 109 | never | first map with one lid of sky (see below) |
| `de_medina` | done | 104 | 98, before the rebuild | |
| `de_venezia` | open, skipped for now by the owner | 98 | 60, before the rebuild | most house fronts, most to gain |
| `de_hanoi` | done, corners and strays too | 101 | 81, before the rebuild | |
| `de_corsair` | open | 93 | 54, before the rebuild | no town: huts, ships, caves. Look first at what needs it |
| `de_updraft` | done | 115 | 104, before the rebuild | |
| `de_yesterday` | done, corners and strays too | 118 | never | two styles, 1920 and today. Crashed the original game while loading until the rebuild with shared model files (next to be confirmed there) |
| `de_opal` | done, corners and strays too | 112 | 114, before the rebuild | rendered doorways under tin awnings in fronts cut straight into the rock, timber sets where the mine begins, panelled counters, rugs. Frames stand crooked in rough rock: cut a straight front first (`front()` in `generate.py`) |
| `de_pripyat` | done, strays too (right corners kept on purpose) | 97 | 104, before the rebuild | every front has its own symmetric columns of windows, blank end walls, one balcony colour per house. One skirting board is not drawn from some places close to it (`looked.txt`) |
| `de_condemned` | done, corners and strays too | 108 | never | estate of the 1960s: cast concrete, slabs over the doors, steel sheets, balconies |
| `de_moonbase` | not needed | 89 (one view, the others 104 or more) | never | no houses. **That one view has to be trimmed** if the measurement agrees |
| `de_fathom` | not needed | 109 | never | no houses; at most look at the door frames |
| `de_lofoten` | set aside | 83, source not released | 53 | the owner's decision: a new map is worth more than more hours here |
| `de_amazon` | set aside | | 36 | the same. The owner likes its look |

The formula can be off by a third for a single view (Pripyat is better than calculated). So the owner's test agent should measure `de_tidemark`, `de_medina`, `de_hanoi` and `de_updraft` before many more maps get this work: if the pieces cost more than calculated, better to know after four maps than after ten.

## What to do next, in this order

1. **Look for new results**: `git log origin/main -- testing/real_game`. Another agent of the owner measures in the original game and commits there. Trim every view below 100 before going on.
2. **The next open map** of the table, one at a time, by the recipe below. The owner picks the order and has skipped Venezia for now; left is `de_corsair` (huts and ships).
3. **Sharp corners and stray objects** (wish of the owner, 31 December): done in Yesterday, Hanoi, Condemned and Tidemark. Medina and Updraft were finished before; rebuild them with `w.blunt()` and the finds of `props.py` ("poking"). Then their chimneys get their new places too.
4. Known and open, small:
   - `finish.py` and `town.py` changed with Hanoi (openings are joined, inner frames belong to the rooms, the painted foot of a room goes on below its windows). The released Tidemark and Medina were built before that; look at their gates again when they are rebuilt.
   - Defenders reach a site less than 5 s before the attackers (`lab/flow.py`): Tidemark 2.2, Lofoten 2.3, Fathom 3.6 (B), Hanoi 3.6 (B), Medina 3.8, Venezia 4.4 (B); measured from where the players stand (before January 2027 `flow.py` counted from the middle of the area they stand in, which was up to 5 s wrong). Moving a start is cheap when a map is rebuilt anyway; bots, walks and flow must run again after it.
   - `lab/hollow.py` names models with sides missing: winch, trestle and workbench of Venezia, open pot of Medina, canteen of Pripyat.
   - `de_petra` is a source only: it compiles and all walks arrive. Left: try the sluice wheel, the well and the tents, look at every room, two bombsite marks, the full test.
   - Nobody has seen a bot lead a hostage all the way out on `de_amazon`.
5. A new map only when the owner asks. Settle the idea with the owner first.

## Recipe: finished buildings for one map

Tidemark took 62 minutes, Medina 26, Hanoi 45, Updraft 14, Yesterday (two styles, and the tools for corners and strays) and Condemned about half an hour each, Opal about an hour, Pripyat 71 minutes (its windows were done three times: **windows painted into a wall texture fall where the grid wants, cut by corners and doors. Keep wall textures blank and place windows per front**, see "windows and balconies" in `de_pripyat/dress.py`). Read "Finishing a town" in ONBOARDING first; `de_tidemark/dress.py` (stone and timber, tiled roofs) and `de_medina/dress.py` (arches, flat roofs) and `de_hanoi/dress.py` (moulded plaster outside, dark wood inside, steel at the halls; windows and balcony doors get frames too) and `de_updraft/dress.py` (cushions of plaster, slate roofs, pine) are the examples. **Give each map its own style**, never the frames of another map. All commands run in `source/`, `M=de_corsair`.

1. **See what is there.** `maplib/lab/clock.sh $M planning`. `python3 maplib/lab/doors.py $M 12` prints cameras in front of openings; give them to `maplib/lab/shots.sh $M before.jpg ...` together with some streets and roofs. Note `python3 maplib/lab/heavy.py $M 60` as the number to beat.
   `python3 maplib/lab/corners.py $M` counts the sharp corners between streets and names rooms that stick out of their house into a street. `python3 maplib/lab/props.py $M` lists what is stuck in walls ("poking").
2. **In `$M/generate.py`:** `w.blunt()` right before `w.carve_town()` cuts the tips of sharp wedges; `w.blunt(square=26)` softens ordinary corners too and costs about 2 fps in a dense town (Hanoi went without). Crates that stand in a wall are moved out by themselves; the log says which.
   **Change `$M/dress.py`:** `FI.mouths()` before the way signs; house fronts, `FI.roofs()` and `FI.rooms()` after signs and props. Take out the old loop over `w.fronts()` that set windows and doors, or both sets stand there.
   - Windows in rows with even bays. One shut door per house at most, only on a house that has no open entrance, with a step. Few doors.
   - Frames take their tone from the wall. No pure white beside warm plaster.
3. **Quick build:** `maplib/lab/draft.sh $M` (about 40 s), then look at **every kind of frame from both sides**, corner openings, a shut door, a roof edge from the street and from above, the signs. Compare: `maplib/lab/oldnew.sh $M out.jpg "x y z pitch yaw" ...`.
4. **Speed:** `heavy.py $M 60` must say 101 or more in a draft (the full build comes out about 1 lower). What fills a view: `lab/drawn.py` (blocks), `lab/inview.py` (models). Cheap means: `w.lod_near`, `w.sector_size`, `w.lod_far`, fewer windows.
5. **Full build and test:** `nohup maplib/lab/chain.sh $M > /dev/null 2>&1 &`, about 5 minutes, progress in `$M/build/chain.txt`. **Do not touch `$M/build` while it runs.** A flag that a picture shows to be right goes into `$M/looked.txt`; anything else gets repaired.
6. **Last look**, with the sky in the picture, and `heavy.py $M 60 > heavy.txt` on the finished build.
7. **Publish**, see below.

What went wrong on the first maps, so that it does not happen again:

| Fault | Lesson |
|---|---|
| An opening round a corner became two slivers of a gate | `Finish(..., join=True)` |
| From inside the room one saw the bare back of a gate | look from both sides; `mouths()` puts the frame of a stair on the room's side |
| A line too many was cut from `dress.py` with the debug lines, and the map had no sky | read `git diff` before the full build. `pack.sh` now refuses a map without its sky |
| Battlements hung in the sky when seen from behind | a front only (`crenel(flat=True)`) |
| Old models were put into `build/` for a "before" picture while the test ran | `lab/oldnew.sh` does it in a folder of its own |
| "Before" pictures with the new models seemed full of floating things | the same |
| An invisible block stood on a ramp after a change elsewhere | `lab/phantom.py`, part of `test.sh`; cure `lab/clip.sh $M` |
| `de_yesterday` (528) and `de_hanoi` (518) crashed the original game while loading: it has 512 places for models, about 175 of them its own, and the brush models count too. Our engine allows more, so all tests passed | neighbouring sectors share a file (`wild.pack_sectors`, `w.files` = 90): 405 and 341 now, the same triangles; `lab/precache.py` counts them in the running server and `test.sh` fails above 460. `de_fathom` (452) is the fullest of the others |
| Skirtings and beams of the rooms were drawn for those in the street (91 instead of 101 fps) | they now belong to the rooms (`w.indoor`); a frame or a window that only the upper floors have gets a leaner version (`hanoi.window(high=True)`) |
| A steel post stood in the middle of a gate | the opening lay under two houses and a window; `finish.py` now joins all pieces |
| Frames in the slits where a stair meets the upper floor | `make()` returns `False` for them; `props.py` finds the rest |
| Eaves hung in the sky behind walls higher than the zone beside them | `roofs(high=340)` only for ordinary houses, `skyland.coping` (front only, no underside) for the high ones |
| A picture showed loose plates and poles that were not there | the camera stood inside a wall; compare with `oldnew.sh` before hunting |
| Eaves made of blocks cost 400 world polygons in one view | the same as models: Updraft went from 99 to 115 fps |
| Roof planes shot up as spikes at odd corners, a barrel stood in a frame | look at the roofs from above and at everything beside a frame |
| Two different pictures under one skin name: with shared model files a house could wear the colours of another | every picture gets its own name (`wild.py`, `alias`) |
| Chimneys in the air: beside a corner the ridge is lower, and roof planes are not drawn from behind | `finish.roofs` follows the ridge and looks from every street |
| The back room of the bakery in Yesterday stood out into the street, a hole in the house front | `corners.py` names such rooms |
| Slabs and balconies vanished some 300 units away: `Dress.front` shows a flat picture from `w.lod_near` on | put what stands out far into `w.middle` and `w.simple` yourself first (`deep()` in `de_condemned/dress.py`) |
| The edge of a high roof hung in the sky, seen from a lower street behind it | `roofs(..., under=False)` for houses that are higher than their neighbours |
| A quarter of all polygons in wide views were sky: every cell of the plan had its own lid | `carve_town()` makes one lid for all streets of one height (`w.one_sky = False` for the old way). Tidemark went from 98 to 109 fps calculated; every other town map gets it at its next rebuild |
| An edge of a street moved after areas had been added elsewhere: two places of equal rank overlap, and the winner hung on the order inside the search tree | the later one wins now, as the docs always said. After a rebuild compare the floors with `lab/floordiff.py old.bsp new.bsp`: only cut corners and moved crates may show |
| `heavy.py` missed the heaviest spot: it looks at about 110 of them, drawn anew for every plan | 2 to 3 fps of doubt; compare the same spots of both builds with `lab/cost.py` |
| `blunt()` leaves a sharp corner because its two sides differ in height | `w.blunt(also=((x, y, floor), ...))`: name the corner as `lab/corners.py` lists it and say which floor goes on round it. Run `heavy.py` afterwards: a cut corner can open a view |
| A cut corner between a low street and a high yard stood up as a spike | `blunt()` takes the lower of the two heights |

## Publishing

The owner allowed this for every map that passed its tests: the map to `main`, its source to `to-test`. No pull request, no force-push on `main`. Anything else is pushed only when the owner asks.

```
cd source; M=de_corsair
maplib/lab/clock.sh $M publishing
maplib/lab/publish.sh $M /full/path/pictures.jpg       # refuses a build that did not pass; the zip lands in release/out/
python3 maplib/lab/setspots.py $M heavy.txt            # its views for the performance test
# now bring the table above, the status line in ONBOARDING.md and, if the map changed for players, README.md up to date
cd ..; git add -A
git diff --cached --name-only | grep -iE '\.(bsp|wad|nav|zip)$'      # only our own map may be listed
git commit && git push origin to-test

git fetch origin main && git checkout -b tmp-main origin/main
git checkout to-test -- cstrike README.md HANDOVER.md ONBOARDING.md testing/real_game
git diff --name-only --no-renames --diff-filter=A to-test tmp-main -- cstrike | xargs -r git rm -q --      # models the new build no longer has
git commit && git push origin tmp-main:main
git checkout to-test && git branch -D tmp-main
```

If the test agent has committed to `main` meanwhile, `git merge origin/main` into `to-test` **before** this, or the line with `testing/real_game` puts its results back to the old state.
Then send the owner the before and after picture and the zip, `maplib/lab/clock.sh $M done`, and report how long planning, building and testing took: the owner asked for that split every time.

## Working with the owner

- Short, plain, honest messages; say when an idea is bad. Say "calculated" and "measured" and never mix them up.
- Wants to see pictures and numbers, not descriptions. Quality before speed, but no hours for a tiny feature: propose to cut or to change the layout instead.
- Speed decides: a map is finished only when it holds 100 fps with 10 bots **measured in the original game**.
- The rules for content, sounds, signs, jokes and assets are in ONBOARDING, "What the owner wants". They hold for every map.
- The owner's `.wad` files and any original map are for tests on this machine only. They never enter the repository or a zip.

## A fresh machine

`source/assets/`, `source/tools/`, `source/release/` and every `build/` are not in git. Hosts that must be reachable: github.com, raw.githubusercontent.com, the apt and pip mirrors, api.polyhaven.com, dl.polyhaven.org, ambientcg.com, acg-download.struffelproductions.com, api.sketchfab.com.

1. `pip install numpy scipy pillow fast_simplification shapely`
2. Compiler: clone `https://github.com/seedee/SDHLT` to `source/tools/SDHLT` (used here: commit `9eb9ba6`), build it with cmake, so that `tools/SDHLT/tools/` holds `sdHLCSG`, `sdHLBSP`, `sdHLVIS`, `sdHLRAD`.
3. `maplib/lab/setup_engine.sh`: the two test engines, 10 to 15 minutes, needs root for apt.
4. `python3 maplib/lab/sketchfab.py fetch [map]`: the 70 models and 9 sound clips of `lab/outside.txt`. Needs a Sketchfab token that the environment adds to requests to `api.sketchfab.com`; ask the owner for it, never write it into a file. Poly Haven and ambientCG files come by themselves in the first build.
5. Try it: `maplib/lab/draft.sh de_medina`, then `maplib/lab/shots.sh de_medina out.jpg "-520 -1360 112 -5 90"` shows the hall of a riad behind a big arch.

`de_amazon` and `de_lofoten`: the newest build of these two on the old machine was not the released one, and the shared code has changed a lot since. Rebuild and test them as a whole or leave them alone.

## Restore points

```
git log --oneline origin/main                       # one commit per released map
git checkout d98d26a -- cstrike/maps/de_medina.bsp cstrike/maps/de_medina.nav cstrike/maps/de_medina.res cstrike/models/de_medina      # one older map
```

| Commit | What it holds |
|---|---|
| `8ed85eb` on `main`, `00c5dd4` on `to-test` | Medina and Tidemark finished |
| `d98d26a` on `main`, `6d0ffe6` on `to-test` | Tidemark finished, Medina as before |
| `2ca38ba` on `to-test` | before any of this work on buildings |
| `git log --oneline --grep "HANDOVER 2026-12-30"` | the first 8 maps after the repair round |
| `1a270c9` | the 25 older, boxy maps that the owner had removed |

## Ladders and crates of the original game

A map may name a texture without carrying it; the game reads it from its own `.wad` files (`halflife.wad`, `cs_dust.wad`). `maplib/pack.sh` calls `lab/classic.py`, which does this in the **released** file only: `{ladder2`, `sandcrtsmsd`, `sandcrtsmtp`, `sandcrtlrgtp`. `build/<map>.bsp` keeps our own pictures, so crates look different in pictures of a build and of a release. The first run in the original game showed them correctly on all 8 maps of that time.
If a game stops with "couldn't open ... .wad": `OWN=1 maplib/pack.sh <map> <map>/build`, then `lab/publish.sh`.
Corsair and Lofoten have their own wooden ladders; Venezia and Amazon have none.
