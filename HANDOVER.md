# Handover, 28 December 2026

Read this first, then [ONBOARDING.md](ONBOARDING.md) (how everything works, the owner's rules, traps). This file says **where the work stopped** and what comes next.

## Restore point

| Commit | What it holds |
|---|---|
| **`@@FINAL@@`** ("HANDOVER 2026-12-28") | the state described here: all maps repaired and tested |
| `1a270c9` | the last state with the 25 older maps, which the owner had removed |
| `7ebc6bd` | everything as it was before the repair round |

```
git diff @@FINAL@@ --stat            # what was changed since
git checkout -b try @@FINAL@@        # look at it, or go on from it, without touching main
git checkout @@FINAL@@ -- .          # put every file back as it was; then commit
git checkout @@FINAL@@ -- cstrike/maps/de_hanoi.bsp cstrike/models/de_hanoi source/de_hanoi     # only one map
git checkout 1a270c9 -- cstrike/maps/de_crossing.bsp cstrike/sound/de_crossing source/de_crossing     # an old map back
```

Next agent: never force-push `main` and never rewrite its history (that is what keeps these points alive); commit after every map.

## What this round was about

The owner played the maps and reported: things floating in the air (hammocks), an unseen wall at ladders when walking on with W, things that block routes, things in odd places or hidden in other things, too few breakable things, spices floating over the market stalls, "the same thing for the stairs". Later wish: the ladders and boxes of the original game, so that the maps feel familiar.

| Report | Cause | State |
|---|---|---|
| Unseen wall at ladders | 1. The climbing zone ended above the floor and caught people who still stood on it. 2. The rungs were solid: who walked across a narrow shaft landed on the upper edge of the ladder and stayed there. | Fixed in the shared code. `lab/fixladders.py` lowers the zones after every compile; `Map.ladder_look` draws the ladder as a flat picture without collision. `lab/descend.py <map>` proves it with a real player. Results below. |
| Floating things | Hammocks without posts, coaches without wheels, lamps without chain, nets over water, bumper cars, tents outside the map | Fixed in the source of the maps; `lab/props.py` finds such things |
| Things in walls or in each other | Placed by plan position without looking | About 30 crates and 20 things moved with `<map>/nudge.txt` |
| Spices floating over the stall | The board of the stall had no back panel, the bowls stood level on a sloping board | Fixed in `medina.stall` (also used by Hanoi) |
| Stairs, "the same thing" | The steps in the ships (Corsair) and in the fish halls (Lofoten) were loose treads between two beams: from the front and from behind they looked like boards in the air | Closed with a board at the back (`ships.Hull._steps`, `lofoten.stair`). All other stairs are solid blocks. Ask the owner whether these were the ones |
| Too few breakable things | Only a handful per map | Newer maps: small crates (`w.loose = []`), barrels, chairs, jars, sacks (`Dress.frail`). |
| Original ladders and boxes | See the next section | Ladders: Hanoi, Medina, Opal, Pripyat. Crates: every map but Lofoten. Never seen in the real game |

## Original ladders and crates (waits for the owner's look)

A map may name a texture without carrying it; the game then reads it from its own `.wad` files. Nothing of the game is copied into this repository, and it must stay so.

- `maplib/pack.sh` calls `lab/classic.py`: in the **released** map our ladder becomes `{ladder2`, our crate `sandcrtsmsd` with `sandcrtsmtp` on top, crates with a 128 texture (`de_amazon`) `sandcrtlrgtp`. `build/<map>.bsp` keeps our own pictures, so all tests and pictures here work without the game.
- The names and the list of wads were read from maps of other people that load exactly these textures from the game. **We have no copy of the game: nobody has seen the result.** Ask the owner whether the maps load and how ladder and crates look.
- **If a map stops the game with "couldn't open ... .wad"** or shows wrong pictures: `OWN=1 maplib/pack.sh <map> <map>/build` packs it with our own pictures (seconds, no rebuild), then `lab/publish.sh`. To drop one wad from the list, change `WADS` in `classic.py` and pack again.
- Corsair and Lofoten keep their own wooden ladders (models, for ships and piers), Lofoten has only fish boxes, Venezia and Amazon have no ladders. Fish boxes, cases and boxes that are part of a model stay as they are.
- The test engine shows a stand-in: `PYTHONPATH=maplib python3 maplib/lab/classic.py stand tools/engine/cli/valve/cs_dust.wad`, then `BSP=release/<map>/maps/<map>.bsp maplib/lab/shots.sh ...`.

## Results of the tests

"Ladders": a real player walks at them with W held and must go down. "Walks": a real player through every doorway, window, stair and way. "Slowest view": `lab/cost.py`, an estimate for the owner's laptop.

| Map | Ladders | Walks that arrive | Slowest view | Things left |
|---|---|---|---|---|
| `de_medina` | 5 of 5 | has no walk tests | 112 fps (gallery) | |
| `de_opal` | 9 of 9 | 30 of 30 | 146 fps | |
| `de_hanoi` | 5 of 5 | 111 of 115, the other 4 checked by hand: two start inside a wall, one stops on the window sill of the cafe and gets in when it goes on, one brushes a corner by one unit | 97 fps (street south) | |
| `de_pripyat` | 10 of 10 (the 11th is the climbing dome) | 160 of 164, the other 4 are a grate and a boarded door that have to be shot first | 105 fps (pool roof) | |
| `de_corsair` | 18 of 18 (the 19th is the climb to the lookout, no floor at its top) | 142 of 142 | 91 fps (beach) | winch and boats are open from below |
| `de_venezia` | has none | 111 of 111 | 88 fps (fondamenta glass) | winch, trestle and workbench are open from below |
| `de_lofoten` | 7 of 7 | 125 of 127, the other 2 checked by hand: the breakwater is open but the test line runs into a fish bin, the road tunnel test stops too early | 84 fps (T start) | |
| `de_petra` (not released) | 1 of 1 | 35 of 35 | 117 fps | see "What to do next" |
| `de_amazon` | has none | not repeated, only its crates changed | about 70 fps | old posters on signs (a melon, "lunch floated away"): the owner does not like such posters |

`props.py` lists as floating only things that hang or are fixed to a wall (lamps on cords in Lofoten, the ladder on the hull in Corsair); these were checked in pictures. Bots learned and played every map after its rebuild (110 seconds each, at 3 times speed).

## What to do next, in this order

1. Ask the owner how the original ladders and crates look in the game, and whether the stairs are right now.
2. Finish `de_petra`: it compiles, bots play it and all walks arrive, but it is **not in `cstrike/`**. Left: turn the sluice wheel and see what it does, climb the well up and down, go into the tents, look at engine pictures of every area; then README, credits, `lab/publish.sh`.
3. Models with sides missing (found by `lab/hollow.py`): winch, trestle and workbench of Venezia, plant of Hanoi, open pot of Medina, canteen of Pripyat, insides of boats.
4. Speed: views under 100 fps by `lab/cost.py`: Corsair 80 to 96 (beach, west and north shelf), Venezia 88 to 97 (two fondamente, campo piccolo), Hanoi 97 (street south, south tunnel), Lofoten 84 to 94 (T, mole), Amazon about 70. These are estimates.
5. Nothing of this round has been played in the original game by a person.

## Tools that are new in this round

| Command (from `source/`) | What it does |
|---|---|
| `lab/descend.py <map>` | a real player walks at every ladder from all sides with W held; says good, stuck, fell. `POOL=1` for one engine at a time |
| `lab/fixladders.py in.bsp out.bsp` | lowers the climbing zones; `makebig.sh` calls it by itself |
| `lab/props.py <map>` | things that float, hover, are buried or stand inside others, from `build/placed.npz` |
| `lab/hollow.py <map>` | models one can see through from a side. Cloth and things that hang on walls are false alarms |
| `lab/blank.py <map>` | sides of blocks without a picture. Many false alarms: look at the spot before changing anything |
| `lab/classic.py` | see above |
| `<map>/nudge.txt` | `name x y dx dy` moves one placed thing, `name x y gone` leaves it out; world coordinates as `props.py` prints them |
| `w.loose = []` | small crates, and crates on crates, become breakable; what stood on one breaks with it |
| `Dress(...).frail = {name: (material, health)}` | makes placed models breakable (1 wood, 2 metal, 3 sacks, 4 pottery) |

`lab/drive.sh` now runs on exact game time (`host_framerate`), so a walk gives the same result on a busy machine. Do not measure ladders with a look of 45 degrees down: up and down cancel out there, in the original game too.
