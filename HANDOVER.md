# Handover, 28 December 2026

Read this first, then [ONBOARDING.md](ONBOARDING.md) (how everything works, the owner's rules, traps). This file says **where the work stopped** and what comes next.

## Restore point

The state described here is the git tag **`handover-2026-12-28`**. The state before the repair round is the tag `before-repairs-2026-12-28`.

```
git diff handover-2026-12-28 --stat            # what was changed since
git checkout -b try handover-2026-12-28        # look at it, or go on from it, without touching main
git checkout handover-2026-12-28 -- .          # put every file back as it was; then commit
git checkout handover-2026-12-28 -- cstrike/maps/de_hanoi.bsp source/de_hanoi     # only one map
```

Next agent: do not move or delete these tags, do not force-push `main`, and commit after every map.

## What this round was about

The owner played the maps and reported: things floating in the air (hammocks), an unseen wall at ladders when walking on with W, things that block routes, things in odd places or hidden in other things, too few breakable things, spices floating over the market stalls, "the same thing for the stairs". Later wish: the ladders and boxes of the original game, so that the maps feel familiar.

| Report | Cause | State |
|---|---|---|
| Unseen wall at ladders | 1. The climbing zone ended above the floor and caught people who still stood on it. 2. The rungs were solid: who walked across a narrow shaft landed on the upper edge of the ladder and stayed there. | Fixed in the shared code. `lab/fixladders.py` lowers the zones after every compile; `Map.ladder_look` draws the ladder as a flat picture without collision. `lab/descend.py <map>` proves it with a real player. Results below. |
| Floating things | Hammocks without posts, coaches without wheels, lamps without chain, nets over water, bumper cars, tents outside the map | Fixed in the source of the maps; `lab/props.py` finds such things |
| Things in walls or in each other | Placed by plan position without looking | About 30 crates and 20 things moved with `<map>/nudge.txt` |
| Spices floating over the stall | The board of the stall had no back panel, the bowls stood level on a sloping board | Fixed in `medina.stall` (also used by Hanoi) |
| Stairs, "the same thing" | **Not found.** The block stairs are solid down to the floor. Open steps with nothing below: `ships.Hull.steps` (Corsair), `lofoten.stair`. | **Open.** Ask the owner for a picture or a place |
| Too few breakable things | Only a handful per map | Newer maps: small crates (`w.loose = []`), barrels, chairs, jars, sacks (`Dress.frail`). Older maps: every crate that stands alone with nothing on it (`Big.soften`, 112 in all). `de_dam`, `de_carpark`, `de_rooftops` and `de_twinships` have no such crates: **open** |
| Original ladders and boxes | See the next section | **In all maps**, but never seen in the real game |

## Original ladders and crates (in all maps, waits for the owner's look)

A map may name a texture without carrying it; the game then reads it from its own `.wad` files. Nothing of the game is copied into this repository, and it must stay so.

- `maplib/pack.sh` calls `lab/classic.py`: in the **released** map our ladder becomes `{ladder2`, our crate `sandcrtsmsd` with `sandcrtsmtp` on top, tall 128 crates `sandcrtlrgtp`. `build/<map>.bsp` keeps our own pictures, so all tests and pictures here work without the game.
- The names and the list of wads were read from maps of other people that load exactly these textures from the game. **We have no copy of the game: nobody has seen the result.** Ask the owner whether the maps load and how ladder and crates look.
- **If a map stops the game with "couldn't open ... .wad"** or shows wrong pictures: `OWN=1 maplib/pack.sh <map> <map>/build` packs it with our own pictures (seconds, no rebuild), then `lab/publish.sh`. To drop one wad from the list, change `WADS` in `classic.py` and pack again.
- Fish boxes, cases, green army crates and boxes that are part of a model stay as they are.
- The test engine shows a stand-in: `PYTHONPATH=maplib python3 maplib/lab/classic.py stand tools/engine/cli/valve/cs_dust.wad`, then `BSP=release/<map>/maps/<map>.bsp maplib/lab/shots.sh ...`.

## Results of the tests

(being filled in: the maps are compiling)

## What to do next, in this order

1. Ask the owner how the original ladders and crates look in the game, and where the stairs looked wrong.
2. Finish `de_petra` (see its row above): bots, the sluice wheel, the well up and down, tents, the walks, engine pictures of every area; then README, credits, publish.
3. Older maps: walk tests like those of the newer maps (they have no `walks.py`), more breakable things than crates (barrels, furniture).
4. Models with sides missing (found by `lab/hollow.py`): winch, trestle and workbench of Venezia, plant of Hanoi, open pot of Medina, canteen of Pripyat, insides of boats.
5. Speed: views under 100 fps by `lab/cost.py`: Corsair 80 to 96 (beach, west and north shelf), Venezia 88 to 97 (two fondamente, campo piccolo), Hanoi 97 (street south, south tunnel), Lofoten 85 to 95 (T, breakwater), Amazon about 70. These are estimates.
6. Nothing of this round has been played in the original game by a person.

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
