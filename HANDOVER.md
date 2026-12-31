# Handover, 30 December 2026

> **State after this file was written:** the first test in the original game showed that most maps are too slow (`testing/real_game/`). Work on the 8 older maps was **paused** until `PERFORMANCE_TEST.md` had results: they are now in `testing/real_game/results/RESULTS.md` (all maps but `de_moonbase` and `de_tidemark`).
> The branch `to-test` holds their next sources (new starts on Hanoi, Venezia, Corsair and Amazon, a different kind of way sign per map in `waysigns.py`) and the newest builder. The released files of those maps in `cstrike/` are still the ones described below.
> **After that test:** `de_hanoi`, `de_medina` and `de_updraft` were rebuilt and released again. Hanoi and Medina are lighter (calculated: at least 103 and 101 fps in the slowest 1 % at their heaviest views, before 81 and 98 measured); two winds of Updraft no longer throw people over the roof. Not yet measured again.
> **Then `de_venezia` and `de_corsair`** were cut hard and released again. Calculated, slowest 1 % of the frames at the heaviest views that `lab/heavy.py` finds: Venezia 98 (one view, all others 110 or more; before 60 measured), Corsair 93 (one view, the town beach, all others 99 or more; before 54 measured). Not yet measured in the original game. What did it: `w.chop()` and `w.drawn()`, see ONBOARDING "Performance".
> **`de_lofoten` and `de_amazon` are set aside** by the owner's decision: a new map built with these means is worth more than more hours there. The Lofoten source on `to-test` has the new means in it (calculated 83 at the heaviest view, before 53 measured) but was **not tested and not released**; the released file is the old one.
> `de_updraft` is new and released; its source and `skyland.py` are on `to-test`.
> `de_moonbase` is the newest, released the same way; its source and `lunar.py` are on `to-test`. 
> `de_tidemark` came after it (a harbour with a tide), released the same way; its source, `tide.py` and the new checks are on `to-test`. The owner does not want bombsites stacked above each other.
> `de_condemned` is the newest (a housing block that is blown up in two steps during the round), released the same way; its source, `blasts.py`, `estate.py` and `lab/longlines.py` are on `to-test`. Calculated: every view above 100 fps in the slowest 1 %. Not yet measured in the original game.
> `de_yesterday` came before it (one town twice, in 1920 and today, joined by doorways through time), released the same way; its source, `eras.py`, `silk.py` and `lab/eras.py` are on `to-test`. Calculated: every view above 100 fps in the slowest 1 %. Not yet measured in the original game.
> `de_fathom` came before it (a station under water with glass tunnels that flood), released the same way; its source and `deep.py` are on `to-test`. Calculated: every view above 100 fps in the slowest 1 %. Not yet measured in the original game.

Read this first, then [ONBOARDING.md](ONBOARDING.md) (how everything works, the owner's rules, traps). This file says **where the work stopped** and what comes next.

## Restore point

| Commit | What it holds |
|---|---|
| the commit "HANDOVER 2026-12-30" (`git log --oneline --grep "HANDOVER 2026-12-30"`) | the state described here: all 8 maps passed `lab/test.sh` |
| `f3755c3` ("HANDOVER 2026-12-28") | the round before: original ladders and crates, first repairs |
| `1a270c9` | the last state with the 25 older maps, which the owner had removed |
| `7ebc6bd` | everything as it was before the repairs |

```
git checkout -b try f3755c3        # look at an older state, or go on from it, without touching main
git checkout f3755c3 -- .          # put every file back as it was; then commit
git checkout f3755c3 -- cstrike/maps/de_hanoi.bsp cstrike/models/de_hanoi source/de_hanoi     # only one map
git checkout 1a270c9 -- cstrike/maps/de_crossing.bsp cstrike/sound/de_crossing source/de_crossing     # an old map back
```

Next agent: never force-push `main` and never rewrite its history (that is what keeps these points alive); commit after every map.

## What this round was about

The owner asked for better tests, so that people do not find faults that a test could have found, for a mark of its own at every bombsite, and for no more joke stickers.

**One command now says whether a map may go out:** `lab/test.sh <map> full`. `lab/publish.sh` refuses a file that did not pass. What the new tests found:

| Fault | Cause | Fixed in |
|---|---|---|
| Things vanished when seen from far away, on every map | `see.c` paired eyes and target points badly, `lod.py` asked the wrong table | `see.c`, `lod.py` |
| Cliffs and planks missing when looking out of a gun port (Corsair) | the unseen blocks that stop players at models counted as walls | `lod.py ghosts()`, `see.c through()` |
| Shed without a roof underside (Opal), gap in a cabin ceiling (Corsair) | the compiler drops faces where thin detail blocks touch in one plane | the maps; see the traps in ONBOARDING |
| Slits in a keel, a slit through a cliff (Lofoten), sandbank in the air (Corsair) | corners that did not meet | `ships.keelson`, the maps |
| See-through floor behind the stairs, a sign one could not see from behind (Amazon) | faces left out because "nobody looks there" | `big.ramp`, `mapkit.sign(back=)` |
| Trees that hung over slopes, plants in a waterfall and in a bed, lamps in fish, a boat without a roof | placed or simplified without a look | `shapes.py`, `wild.py`, `lofoten.boat`, the maps |

Letters A and B are now things that belong to the place (`maplib/sitemarks.py`): two different ones per map, no panels that look alike.

## Original ladders and crates (waits for the owner's look)

A map may name a texture without carrying it; the game then reads it from its own `.wad` files. Nothing of the game is copied into this repository, and it must stay so.

- `maplib/pack.sh` calls `lab/classic.py`: in the **released** map our ladder becomes `{ladder2`, our crate `sandcrtsmsd` with `sandcrtsmtp` on top, crates with a 128 texture (`de_amazon`) `sandcrtlrgtp`. `build/<map>.bsp` keeps our own pictures, so all tests and pictures here work without the game.
- The names and the list of wads were read from maps of other people that load exactly these textures from the game. The owner lent the `.wad` files for tests: the names and sizes are right, and `halflife.wad` and `cs_dust.wad` are all that is needed. **They belong to the game and must never get into this repository** (they sit in ignored folders). Nobody has seen the result in the real game yet.
- **If a map stops the game with "couldn't open ... .wad"** or shows wrong pictures: `OWN=1 maplib/pack.sh <map> <map>/build` packs it with our own pictures (seconds, no rebuild), then `lab/publish.sh`. To drop one wad from the list, change `WADS` in `classic.py` and pack again.
- Corsair and Lofoten keep their own wooden ladders (models, for ships and piers), Lofoten has only fish boxes, Venezia and Amazon have no ladders. Fish boxes, cases and boxes that are part of a model stay as they are.
- The test engine shows a stand-in: `PYTHONPATH=maplib python3 maplib/lab/classic.py stand tools/engine/cli/valve/cs_dust.wad`, then `BSP=release/<map>/maps/<map>.bsp maplib/lab/shots.sh ...`.

## Results of the tests

Every line is the last full run on the released file. "Slowest views" come from `lab/cost.py`, an **estimate** for the owner's laptop, not a measurement.

| Map | Bots: kills / rounds | Walks that arrive | Ladders | Slowest views (fps) |
|---|---|---|---|---|
| `de_opal` | 30 / 5 | 450 of 450 | 9 of 9 | all above 140 |
| `de_medina` | 17 / 4 | 291 of 291 | 5 of 5 | 112 gallery |
| `de_pripyat` | 27 / 6 | 535 of 535 | 11 of 11 | 102 pool roof |
| `de_hanoi` | 31 / 6 | 502 of 502 | 5 of 5 | 97 street south |
| `de_venezia` | 15 / 4 | 402 of 402 | none | 98 at 862 1300, the others 110 or more (`lab/heavy.py`, slowest 1 %) |
| `de_corsair` | 16 / 5 | 279 of 279 | 19 of 19 | 93 town beach, the others 99 or more (`lab/heavy.py`, slowest 1 %) |
| `de_lofoten` | 21 / 4 | 297 of 297 | 7 of 7 | 79 T start, 90 road, 92 mole, 96 headland |
| `de_amazon` | 18 / 4 | 879 of 879 | none | 68 west ford, 70 fallen giant, 71 hill path, 73 bridge; 78 to 111 elsewhere |

What was looked at in a picture and found right stands in `<map>/looked.txt`; a walk listed there counts as arrived.

## First run in the original game (30 December 2026)

All 8 maps load and run in the real game with the owner's plugins and 10 bots; no missing texture or model was seen. Details and pictures: [testing/real_game/RESULTS.md](testing/real_game/RESULTS.md).

- **Slower than estimated**, in rough single readings: `de_lofoten` down to 35 fps (T spawn), `de_amazon` 36 (site in the plane), `de_corsair` 50, `de_venezia` 61, `de_pripyat` 74. Measure properly before changing the maps.
- The bots' navigation reports ladder tops that are not connected: Corsair 9, Hanoi 3, Lofoten 1, Pripyat 1.
- Not tested: sound, full matches, ladders as a player, hostage rescue, the special things of the maps. The owner still has to play them (point 1 below).

## What to do next, in this order

1. The owner plays each map for five minutes in the real game: does it load, do ladder and crates look right, fps at the slowest views above.
2. Speed at the views under 100. The cheap means are used up; what is left costs something one sees (fewer things on that spot, shorter views).
3. `de_medina`, `de_opal`, `de_hanoi` and `de_pripyat` were built before `lod.py ghosts()`. `lab/holes.py` finds nothing wrong in them; they get it at their next build.
4. Finish `de_petra`: it compiles, bots play it and all walks arrive, but it is **not in `cstrike/`**. Left: turn the sluice wheel and see what it does, climb the well, go into the tents, look at every room (`lab/tour.py`), two marks for its sites, `lab/test.sh`; then README, credits, `lab/publish.sh`.
5. Models with sides missing (`lab/hollow.py`): winch, trestle and workbench of Venezia, open pot of Medina, canteen of Pripyat, insides of boats.
