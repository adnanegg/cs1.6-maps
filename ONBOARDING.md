# Start here: CS 1.6 map builder

**Picking up the work? Read [HANDOVER.md](HANDOVER.md) first:** the right branch (`to-test`, not `main`), where it stopped, what comes next with a recipe, how to publish.

Python scripts write complete Counter-Strike 1.6 maps: geometry, textures, models, sounds, bot navigation. One folder per map with a
`generate.py`; everything reusable lives in `maplib/`. `de_amazon` is the reference: copy its methods, never its look.

One folder holds everything: the repository. All paths below are relative to `source/`, so `cd source` first. Finished maps sit in `cstrike/`, ready to copy into the game.
Git ignores the heavy local folders: `assets/` (cache), `tools/` (compiler, engines), `release/`, `old/`, every `build/`, and the first small maps.

## First hour

1. Install: `pip install numpy scipy pillow fast_simplification shapely`, a C compiler, and SDHLT built so that `tools/SDHLT/tools/sdHLCSG` exists. Then `python3 maplib/lab/sketchfab.py fetch` for models and sounds from outside. Details in HANDOVER, "A fresh machine".
2. `maplib/lab/setup_engine.sh` builds the test engines (10 to 15 minutes, once).
3. `maplib/lab/draft.sh de_amazon`, then `maplib/lab/shots.sh de_amazon out.jpg "-2400 -2850 125 0 45"`, and look at the picture.
4. Read `de_amazon/generate.py` from top to bottom next to the docstrings of `maplib/kit.py` and `maplib/wild.py`.

The first build downloads scans and photos (Poly Haven, CC0) into `assets/`. That folder is a cache of about 260 MB: do not commit it.

## What the owner wants (standing rules)

- **Quality assets or none.** No bare boxes as houses, furniture, vehicles or trees. Walls carry photo textures and real trim: posts, beams, stone base, roof overhang, shutters. If a scan or model does not hold up in a picture, leave it out.
- **Every map is unique:** its own idea, tricks, routes, mind games, building shapes, mood. As if made by different people. Automate the repetitive work, not the design.
- **Big, but quick to defend:** Counter-Terrorists walk from A to B well under a minute; never one straight path between the sites. Hostage and bomb maps are about twice de_dust.
- **No poster jokes.** Pictures with a drawn icon and a slogan (`w.marks`, `marks.py`) look machine made: do not use them in new maps. Bombsites are recognised by what they are (`w.site(..., floor=False)`) plus a street plate. A joke has to be something that could really stand there: one slipper too many in the row, a slate that says credit is given tomorrow.
- **Quiet, natural sound.** No wind, hum, creaking, scraping or other one-off noises; nothing synthetic that can be heard as such. A few cleaned bird calls and a little water with silence between are enough (`medina.bed`, `medina.clean`).
- **One or two things per street,** not a row of props. Few doors (de_medina went from 89 to 26). Nothing where it does not belong, such as cars in a medina.
- **Every bombsite has its own mark, made of something that belongs there** (`maplib/sitemarks.py`, put up with `Dress.site`): a dyed cloth in the tannery, floats on a net in the fish hall, the letter bent from mine rail. Not a panel, never the same thing in two maps, no jokes on boards. A new map gets two new ones.
- **People must find their way, but never by a panel.** The owner rejected framed plates with a letter badge, a printed name and an arrow ("AI panels"), and then also the same letter and arrow in seven kinds of paint. The way to A and B is shown by **a different object in every map** (`waysigns.py`: oar, signal arm, tiles, pennant, bent tin, pointed plank, stencil); a new map gets a new function in `KIND`. Only at forks, only A and B. Test every arrow against the shortest walk (`lab/arrows.py`).
- **What looks climbable has to be climbable:** stall roofs, ledges, wells. Prove it with `lab/drive.sh`.
- **Rooms are furnished**, there are roofs, ladders, ropes, sewers, shortcuts, big shapes. No vast empty places. Fighting comes first: nothing may block fair movement or hide a player unfairly.
- **A sense of place:** every area looks and plays differently, with height, landmarks, cover and choices on the way. No long flat corridors that players only run through.
- **Steady FPS** on a weak laptop (Ryzen 5 PRO 2500U). New maps: 100 everywhere, also in the worst direction. Plan sight lines for it from the first sketch; see "Performance".
- **Content:** no music or melodies, gambling, alcohol, pork, nightclubs, idols or statues, genies, sexual content; no place of worship as a bombsite. Check names of scans too.
- **No AI-generated pictures**, no Valve files, no textures copied from other people's maps. CC0 photos and scans only.
- The release folder must be copyable straight into `cstrike/`.
- Push to GitHub only when the owner asks. No pull requests unless asked. Keep private information out of files and commits.
- Talk briefly and honestly, disagree when needed, and do not sink hours into a tiny feature.

## The pieces

| File | Job |
|---|---|
| `mapkit.py` | brushes and WAD textures: `box`, `prism`, `hull`, `cyl`, `plank`, entities |
| `big.py`, `flats.py`, `homes.py` | town maps from streets and hand-drawn floor plans (`w.flat`), doors, stairs, furniture, rules, spawns, sites, sounds, triggers (`w.plan`) |
| `wild.py` | open country: ground from paths (`w.way`, `w.cave`), water, jungle (`w.grow`), models in level-of-detail sectors, scanned furniture |
| `town.py` | crooked old towns from polygons: `place`, `lane` (steps by themselves), `inside`, `roofway`, `quarter` (who owns which wall, with a painted foot), `rungs`; `wall_at` and `fronts` give the finished walls for dressing |
| `medina.py` | pieces of a North African town: doors, lattice windows, eaves, awnings, stalls, wool, cut tiles, smoke; `recorded` and `loop` for real sounds |
| `soviet.py` | pieces of a Soviet town: panel walls, half-painted walls, balconies, doors, Cyrillic letters, big wheel, bumper cars, wall units, dosimeter ticks |
| `waysigns.py` | what points to A and B, one kind of object per map; `python3 waysigns.py out.png` draws them all |
| `eras.py`, `silk.py` | time doors between two towns in one map; looms, spools, broken windows, ivy, each new and a hundred years old |
| `blasts.py`, `estate.py` | a clock that starts anew each round also in the original game, walls and chimneys that fall at a set time, soft horn, dull blast; steel windows, skips, letters of floor boards and of pipe |
| `finish.py` | makes boxes into buildings: frames round every doorway, windows in even bays with sill and shutters, one shut front door per house that cannot be entered, tiled roofs over the eaves, skirting and beams. See "Finishing a town" |
| `drawn.py` | blocks that stay solid but are drawn as models: `with w.drawn(...)`, see "Performance" |
| `streets.py` | class `Dress(w)`: `at`, `wall`, `clear`, `sign`, `solid`, `freeladder`. Use it to furnish any town map |
| `lab/walks.py` | steers a real player through every doorway, window, ladder and flight of steps and lists what did not arrive; ladders and jumps go into `<map>/walks.py` |
| `lab/pieces.py` | contact sheet of pieces of any module with their triangle counts; it also shows faces that look away, the game does not |
| `lab/credits.py` | writes `<map>/credits.txt` from the licence notes kept beside every scan |
| `lab/arrows.py` | compares every street plate with the shortest walk; `w.meta["lead"]` in the map says where the unlettered plates lead |
| `kit.py` | ready pieces: `hut`, `lodge`, `walkway`, `hanging` bridge, `stone`, `deadtree`, `tent`, `canoe`, `drums`, `car`, `surface`, `thing` |
| `cabins.py` | the timber around walls: frames, roofs, shutters, railings, near / middle / far versions |
| `joinery.py` | insides: wall textures (`wallpaper`), real skirting, rails and studs (`trim`, used by `hut` and `lodge` by themselves), filled bookcases |
| `assets.py` | Poly Haven download, `thing` / `fit` (scan at a triangle count), `low`, `picture` (flat far version), `join` |
| `photo.py` | photo textures: `surface`, `blend`, `dyed`, `skybox` (photographed sky with the sun in the right place), leaves and bark. `install()` swaps the painted skins for photos |
| `shapes.py`, `skins.py`, `mdl.py` | own models, painted skins, the .mdl writer |
| `lod.py`, `see.c` | after the compile: level of detail and hiding what hills and houses cover |
| `bigcheck.py`, `checks.py`, `bspcheck.py` | automatic checks: reachability, spawns, timing, sight lines, hostages, polygons |
| `lab/descend.py`, `lab/fixladders.py` | ladders: a real player with W held at every ladder; the repair of the climbing zones after every compile |
| `lab/props.py`, `lab/hollow.py`, `lab/blank.py` | things that float or stand in walls; models with a side missing; sides of blocks without a picture (many false alarms) |
| `lab/classic.py` | ladder and crates from the player's own game, by name; called by `pack.sh` (`OWN=1` keeps ours) |
| `makebig.sh`, `pack.sh`, `lab/` | build, package, measure, photograph, play |

## Making or upgrading a map

1. Write the idea in two sentences: what makes a round here different? Sketch the routes, sites and timings.
2. Script: `w = Wild(...)` or `Big(...)`, `kit = Kit(w)`. Give it its **own** surfaces (`kit.surface`), wall and roof mix, plans, rocks (`Kit(w, rocks=...)`) and trees. If you need a new piece, add it to `kit.py` with parameters, not to the map script.
3. `kit.thing` places any mesh with its own solid shape. Every new model needs three versions: near, `w.middle[name]` (from about 480 units), `w.simple[name]` (from about 1150). Things under 300 units may skip the last.
4. Every generate run prints `WARNING, placing:` for things that stand in a hill, in the air or in each other, with level places nearby (`w.flattest`). Fix all of them. Things need a reason to be where they are: a boat at a jetty, not in a field.
   In floor plans furniture goes on a cell next to a wall, never in front of a door (`D`); one cell away is moved to the wall.
5. `lab/draft.sh`, `lab/shots.sh` at eye height from 6 to 10 spots, look, fix, repeat. Looking at pictures finds more than any check.
6. `lab/cost.py`, `lab/holes.sh <map> 100`.
7. `THREADS=4 maplib/makebig.sh <map>`: full light, all checks, package in `release/<map>/`, then copy it over `../cstrike/`. It must end with "all checks passed".
8. `lab/learn.sh <map> 27100`, copy the .nav to `<map>/build/`, run `maplib/pack.sh <map> <map>/build`, then `lab/play.sh <map> 100 27101`.
9. After changing shared code, generate two other maps and compare their `.map` files (ignore the wad path) with the old ones: they must not change by accident.

If only models or skins changed and the `.map` is identical, keep the compile: regenerate, compare, `pack.sh`.

## Finishing a town
First used on `de_tidemark` (`dress.py`), written so that any `Town` map can use it. Bare holes in flat walls, windows at random places and straight wall tops are what makes a map look generated; well-known maps are as square but finished.
1. `ST = finish.Style(stone, beam, tiles)`: three pictures that belong to the place. Give every map its own, otherwise all towns look alike. Flat-roofed places skip `roofs` or use it as a cap (point 6).
2. `FI = finish.Finish(w, D_, ST)`, then `FI.mouths(stone=(wall textures))` before the way signs, so that signs keep clear of the frames.
3. After signs and props: `FI.houses({wall texture: (shutter colour, door colour)})`, `FI.roofs((wall textures))`, `FI.rooms(names=(rooms))`. Remove windows, eaves and doors placed by hand before.
4. All of it is models; from `w.lod_near` on each piece is a flat picture. Then look for the cost with `lab/heavy.py <map> 60`. What helped on Tidemark: lighter distant versions of big scans (`Dress(w, {"trawler": 260, ...})`), `w.lod_far` 800, `w.sector_size` 380, and a bend in a lane that gave a long view.
5. Roofs and chimneys stand above the line where the sky begins; `props.py` calls them buried: lines for `looked.txt` are in `de_tidemark/looked.txt`.
6. Other styles: `de_medina` gives `mouths(make=...)` its own frame, `finish.moorish` (horseshoe arch, band of cut tiles, raised square), and uses `roofs(all_=True)` as a cap on flat roofs. `Finish(..., join=True)` makes one gate of an opening that goes round a corner, and puts the frame of a stair on the side of the room. Look at every kind of gate from both sides.
   `de_hanoi` also frames windows and balcony doors: `mouths(make=..., raised=True)`; `FI.here` tells `make` from which area into which the opening leads, and `False` leaves an opening bare.
7. Things on top of a wall that is higher than the zone beside it hang in the sky when seen from behind, because that wall is not drawn there: give them a front only (`medina.crenel(flat=True)`).
   `de_yesterday` has two styles in one map: `FI.st` is changed between the calls, and every model name carries the era, because models are kept by name. Windows and doors get their random choices from the house, so both towns match.
8. Sharp corners: `w.blunt()` before `w.carve_town()`; `lab/corners.py` counts them. `lab/props.py` reports "poking": 6 % or more of a thing, or of a crate, more than 3 units deep in a wall.
9. Step by step, with times and the faults of the first maps: HANDOVER, "Recipe: finished buildings for one map".

## The tests, in one line

`maplib/lab/test.sh <map> full`, then look at every picture of `maplib/lab/tour.py <map> <folder> rooms`. `publish.sh` takes only a map that passed. What is right although a test complains goes into `<map>/looked.txt`, after its picture was seen (see `maplib/lab/README.md`).

Two faults of the shared code that hid in all maps until December 2026, so that nobody builds them in again:
- `Town.prism`: a straight wall made of several parts got no picture when only a part *before* the first one is visible (you looked through the house). `lab/holes.py` finds it.
- `harvest.points` / `lod.py`: a model is sent to a player when he can see its test points. They must lie outside its box. At its origin they were inside its own unseen body or behind the wall, and about 65 shelves, racks, tables and lamps stood there solid but undrawn. `lab/unseen.py` finds it.

## What the owner found by playing (test for these before every release)

1. **Ladders:** walk straight on with W, from every open side, and you must go down: `lab/descend.py <map>`. Use only `ladder`, `rungs`, `freeladder` or `ships.ladder`: what one sees of a ladder must never be solid.
2. **Nothing floats and nothing is sunk in a wall:** `lab/props.py <map>`, then look at each place it names. Hanging things need a post, a chain or a hook that one can see. Small repairs go into `<map>/nudge.txt`.
3. **No way is blocked by furniture:** `lab/walks.py <map>` through every door and window.
4. **Things are closed from behind and below** (stalls, shelves, racks, stairs): `lab/hollow.py <map>` and pictures from the back.
5. **Enough things break:** `w.loose = []` for small crates, `Dress.frail` for barrels, chairs, jars and sacks. `Big` maps do it by themselves for crates that stand alone.
6. **Crates and ladders look like those of the game,** the rest belongs to the place.

## Colours

The owner looks at colours. Judge them in engine pictures with full light (`LIGHT="-bounce 5" lab/draft.sh`), never in the texture file.
- Frames, plinths and cornices take their tone from the wall they sit on (`trim` in `de_medina/dress.py`). No pure white next to warm plaster.
- Cloth and spices in plant dyes, not in full red, yellow or blue. Shade must stay readable: `<map>/light.txt` holds extra options for sdHLRAD.

## Where outside material may come from

- Yes: Poly Haven and ambientCG (CC0); Sketchfab through its API only (`lab/sketchfab.py find | get | credits`, CC0 and CC BY, needs the network secret for api.sketchfab.com, stops after about 15 downloads in a row for some minutes); ESC-50 clips that its LICENSE marks CC0, in `assets/sound/`.
- Everything taken from Sketchfab and ESC-50 stands in `lab/outside.txt` with its id, or a fresh machine cannot build the map: add a line with every new model or clip.
- No: OpenGameArt, Kenney and Freesound turn automatic visitors away; the terms of ShareTextures forbid automatic downloads. Skip models that say they are AI made.
- CC BY needs credits: `<map>/credits.txt` is packed as `maps/<map>_credits.txt`.

## Performance

**Speed comes first.** The big test in the original game (`testing/real_game/results/RESULTS.md`, 12 maps, 84 views) is the measure: a map is finished when its heaviest view has 100 fps with 10 bots, also in the slowest 1 % of the frames. De_aztec has 111 there.
From those views, with 10 bots (a map left out of the fit is met within 17 %, single views can be 35 % off):

- median frame ms = 1.9 + 3.6 per 1,000 world polygons + 0.21 per 1,000 model triangles
- slowest 1 % ms = 3.5 + 4.8 per 1,000 world polygons + 0.32 per 1,000 model triangles

So 100 fps in the slowest 1 % allows about 1,250 world polygons with 1,000 model triangles, 1,000 with 5,000, or 670 with 10,000. The processor is the limit; resolution and texture size do not matter.
`lab/spots.py <map>` gives both numbers for the listed views and what fills them, `lab/heavy.py <map>` looks for the heaviest views (run it again after every change: another spot may be the worst now), `lab/weigh.py` names the heavy pieces.
Layout first, decoration last; detail comes from textures and light.
What made de_hanoi and de_medina lighter without changing how they look: every wall piece has a `w.middle` version (`venice.flat_view` for windows), it takes over earlier (`w.lod_near`), smaller groups (`w.sector_size` 440 instead of 640: by far the most), simple versions for furniture too (`w.lod_inner`, `w.lod_rooms`), and **HINT planes across long streets**: what a player gets is decided per cell of the compiler, by its nearest corner, and an open street is one cell of 700 units. Cut every 256 units (`de_hanoi/dress.py`, "short ones"), the view down the tracks went from 12,500 to 6,100 model triangles.
The two largest steps after that, found on de_venezia and de_corsair:

- `w.chop(300)`, after `carve_town()`: HINT planes through all open ground. What a player is sent is decided per cell, by its nearest corner; on a long quay or canal everything along it came in full detail.
- `with w.drawn("name", inside=("lining texture",)):` around whatever is built of many small blocks (a ship, a stepped bridge). The blocks stay solid but carry no picture; a model in the map's own textures shows them,
  with sun, shadows and lamps painted into its corners (`drawn.py`). A polygon of the world costs as much as 15 triangles, so this alone took 700 to 1,400 polygons out of a view. `w.steps_drawn = True` (before `carve_town()`)
  does it for all flights of steps (look at smooth slopes and pale stone afterwards: on de_tidemark they came out darker than the ground and wall they join, and one flight was not sent to players right before it, so steps and battlements went back into the world there), `w.piers_drawn = True` for boardwalks. `floors=7000` leaves faces to walk on above that area in the world, with their real shadows. Bullet holes do not show on drawn blocks.
- `w.lod_near`, `w.lod_inner`, `w.lod_rooms`, `w.lod_far` say from which distance things show their middle and coarse version. Drawn blocks have three versions by themselves; give everything over 150 triangles one, and `None` as the coarse one for small things in rooms.
- The table of who sees what may hold 2 MB. Many small cells in a wide open map (Lofoten) go over it: `lod.py` then lets places high in the air share rows; if that is not enough, `w.chop(400)`.
- Signs are placed by `D_.sign` on walls, but it does not know loose boulders before the wall. `lab/props.py` calls such a sign "buried": place it by hand with `D_.wall`.

`TEX=12 lab/spots.py <map>` tells which textures the world polygons of a view carry: that names the culprit at once.
Texture scale matters most for the world: the engine cuts walls into pieces by texture size, so a scale of 1 to 2 gives far fewer polygons than 0.5.

How models get a level of detail: the engine has none, but it only sends models whose origin leaf is visible. Every sector's origins sit in tiny
sky rooms under the map, one per version, and `lod.py` writes into the visibility table from where each room counts as seen.
World culling: `lod.py` shoots rays from everywhere a player's eyes can be and drops leaves nobody can see.
Tuning: `harvest(size, near, far, cover)` in `wild.py`, share `.34` and `GAZE` in `lod.py`, texture scale (big scale = fewer splits).

## What the well-known maps have in common

Measured with `lab/flow.py` on seven maps that everybody knows (dust2, inferno, train, nuke, cbble, aztec, italy). Only these numbers were taken, no layout and no texture; do not copy either. Aim for them in every new map, **before** dressing it.

| | Well-known maps | Our first eight |
|---|---|---|
| Lead of the defenders at a site | mostly 7 to 13 s, the closest 3 s (aztec) | 0 to 8 s, on Corsair the attackers are first |
| Places where the teams can meet | 4 or 5 | 4 to 10 |
| First meeting when all run | 7 to 14 s | 10 to 19 s |
| Ways into a site | 1 to 4 | 2 to 6 |
| From A to B | 12 to 21 s | 13 to 31 s |
| Longest lines of sight (one spot in ten sees farther) | 1700 to 2500 | 1300 to 3200, Amazon 4800 |

- The defenders must have time to take places, or every round is a chance meeting. Put their start between the sites, not opposite the attackers.
- Few places to meet, each with a face of its own, are better than many: players learn them and can plan. Rooms and floors belong **round** such a place, not as one more way past it.
- Sites may differ: one easy to hold and one that has to be fought for is good.
- Numbers for ladders, swims and closed doors are not in it (nuke's upper site is wrong for that reason).

## Limits and traps

- clipnodes 32767, visleafs 8192, 512 models (precache), skins at most 256 colours and 512 pixels. World faces split every 240 texels.
- Every .mdl carries its own copy of its pictures: small sectors mean many copies.
- `assets.py` warns "fell apart" when a scan loses its shape at low triangle counts: ask for more, or `pick=` one part.
- Look at rooms from inside, standing, on every floor, and at the back of things: the owner notices bare backs, flat walls and torn scans.
- The unseen body of a prop that reaches into a wall makes the compiler drop that piece of wall (a see-through panel behind the cloth rolls in de_medina). Keep bodies a few units off the wall; `lab/holes.py` finds it.
- `lab/draft.sh` must finish its last step (`lod.sh`); a compile without it shows no models.
- There is no good scan of a safe; `$` in a plan becomes a cupboard. The radio scan falls apart.
- Bucket, suitcase, lantern and life jacket scans never simplify well.
- Hill cores are sky brushes: they stop our rays, but the engine still draws things behind them. Distant ridges can miss in bare views; trees hide it. Houses are listed in `w.whole` so they show completely or not at all.
- A picture that is all green or shows holes: the camera is probably inside a rock or tree.
- The compiler warning "bbox overlaps leaves" is harmless so far; "Ambiguous leafnode content" is not always, see below.
- An old `.nav` with a new layout makes bots stupid. `pack.sh` only ships one newer than the compile.
- `bake` results are cached in `assets/baked`; delete an entry after changing how it is made.

- `lab/walks.py` also tries by itself: every ladder in `meta["ladders"]`, every boardwalk or bridge in `meta["boards"]` both ways, every corner the checker calls a trap. Failures get two more tries alone, because parallel games stutter. Step `("swim", yaw, seconds, pitch)` is for water.
- A walk that fails every time is checked by hand with `lab/drive.sh`, also when it looks like a fault of the test: a door frame lower than 140 units at the foot of a flight of steps stops people who come down it.
- `m.ghostly` holds brushes without collision (planks of a hull); put coarse CLIP brushes next to them. This keeps leaves and clipnodes low.
- `w.dive = z` turns the extra culling off for eyes below that height (divers under a ship saw walls vanish); lay `HINT` brushes at the surface so that leaves end there. `meta["water"]` gives divers their own polygon limit.
- Use `GAZE=90000` (the default) for a release; fewer rays are only for drafts.
- Never name a surface like a compiler word (`sky...`, `clip`, `null`, `hint`, `origin`): a blue wash called "sky" turned five houses into sky, and all map checks still passed. `Big.add` now refuses such names. Only `lab/holes.sh` and pictures with models showed it: run both for every release.
- `lab/weigh.py <map> [x y radius]` lists which pieces make a map (or a spot) heavy; `Dress(w, {piece: triangles})` gives heavy solid pieces a lighter copy from 850 units.
- Heaps and leaning rocks: `ships.lump`, not `m.hull`; it moves the points until no two faces are nearly in one plane, which the compiler refuses. It prints "no shape found" when it leaves one out; `flat=True` for things that stand on the ground.
- A brush entity with rendermode 2 is drawn at full brightness: good for lamps that are switched on and off (`de_hanoi`).
- Where areas overlap, the higher `rank` wins the whole column: a shaft or a hole through a field (`place`, rank 2) needs rank 3, or the field closes it without a word. Only the ladder walks showed it.
- Steps and ramps (`lane` with two heights) must reach their top before the next field begins, then run on flat: add a third point at the top height.
- Rings of a pillar: whole-number offsets times one factor per ring. Rounding each corner alone bends the sides and the compiler leaves cracks.
- **`lab/paths.py <map>` first.** It tries the plain walks of `walks.py` on the compiled map in one second, without the engine and without VIS or light, and names the pieces that stand near a blocked spot. Generate, CSG, BSP, `paths.py` takes ten seconds; use it after every change of furniture. `walks.py` in the engine stays the real test.
- Reserve the tested paths before loose things are strewn (`w.ban` along every walk, see `de_lofoten/dress.py`), or a rock lands on a stair.
- `lab/faces.py <map> x,y,z` says which textures, places and heights the world polygons in sight belong to: the way to find what makes a view heavy.
- **Open water shows the engine the whole map at once.** `de_lofoten` stayed below 70 fps in its worst view with tall loose rocks in the harbour; six ridges that are simply not carved (`RIDGES` in its `generate.py`, solid up to the sky, with a `lofoten.crest` model on each flat top) brought it to 85 and made the visibility table smaller too. Loose tall rocks are models round a hull of `NULL` (`lofoten.crag` and `crag()` in its `dress.py`): the core stops eyes and bullets, costs no polygons, and as detail it costs no VIS time. The same rocks as textured world brushes made VIS take minutes and added 350 polygons.
- The insides of door and window openings belong to the model with the casings (`House.strip`, `House.trim`): hundreds of tiny faces less.
- `Town.prism` cuts a block whose side bends by a hair; the compiler takes such sides for one plane ("Illegal Brush").
- **The compiler can lose collision without an error** ("Ambiguous leafnode content" in `make.log` is only a hint). `lab/sink.py <map>` finds floors that people see and fall through, `lab/phantom.py <map>` finds the opposite, invisible blocks in the air at the places the compiler warned about (one stood on a ramp of `de_tidemark` after a change elsewhere on the map; part of `lab/test.sh` now), `lab/brushat.py <map> x,y,z` names the blocks there. Cures, in this order: no four-cornered slope that is not flat; `lab/clip.sh <map>` tries the compiler's four ways to build collision and writes the best to `<map>/clip.txt` (check afterwards that `bigcheck` finds no "spots with no way out": one way closed holes in `de_corsair` and opened 90 traps); `Hull.floor(plate=True)`, an unseen second deck as an entity.
- `lab/ladders.py <map>`: is something above or in front of a ladder? A pier can cover one.
- **Look at light models from afar.** `Dress(w, {piece: n})` prints how much of the outline its light copy keeps and says LOOK AT IT below 75%. The old simplifier ate hulls, table legs and shelves, and turned see-through nets blue; `assets.lighter` keeps loose parts whole. `lab/lows.py` draws both side by side.
- **What a polygon costs:** one world polygon is worth about 14 model triangles. What helped, in order: solid ground between open places; roofs as part of the house model over a `NULL` block; ceilings as `func_illusionary`, so that walls do not cut them; coarse texture scales on thin trims and wide floors (a face is cut every 240 texels: a trim at scale .5 breaks every 120 units); one block instead of touching blocks in one entity; `Dress(gone=...)` for things in rooms that nobody can make out across the map; `w.sector_size` smaller while the visibility table stays below 2 MB (`lod.py` now stops above it).
- `lab/drawn.py <map>`: polygons by picture and distance in the most expensive direction.
- `Town.flow = True` lets the picture of a cliff run on round its corners.
- Things that a shot sets off: in `lab/drive.sh` use `give weapon_9mmAR`, `+attack`. Its weapons do no damage until `sk_plr_9mmAR_bullet1 8` (also 2 and 3) and `restart`; `AUTO="name:seconds"` sets an entity off by a clock instead.
- To change only models of a released map, generate it with the code of its own commit; when the `.map` is identical, compile and tests still hold.
- **The compiler can drop a drawn face without an error** where thin detail blocks touch in one plane (a shed without a roof underside, a gap in a cabin ceiling). Change a height by a few units or leave the touching beam out. `lab/holes.py` finds it.
- Unseen blocks that stop players at models (`ghost`, `ghosthull`: detail blocks with only `NULL`) count as walls for the compiler. The game draws past them, so `lod.py ghosts()` lets sight through. A new kind of unseen block has to be detail with only `NULL` to be found.
- Such a block also cuts away the ground face it stands in. Where the model bends up like a bridge (`kit.deadtree`), let the block begin above the ground.
- Never leave out a face because "nobody looks there": the back of the last step, the back of a sign on a balcony. If in doubt draw it; the compiler drops what is inside something.
- Trunks of trees on slopes need a root: a mesh that goes on 90 to 150 units below the ground.
- A wall that bends by less than about 0.004 (rounding, where the border of two houses meets it) makes the compiler drop a strip of it: one sees the sky through the wall. `Town.unbent()` corrects this; de_updraft had 38 such places. Maps built before it get it at their next build.
- `lab/holes.py` and `lab/walks.py` find what `bspcheck.py` does not (a tunnel shut by rock, a gap at the end of a bridge). Run both early, on a `fast` build.
- **The original game stops at 512 models** (world, every brush model, every .mdl and .spr, about 175 of its own) and crashes while loading. `lab/precache.py [map ...]` counts them in the server's memory; `test.sh` fails above 460. Cures: fewer brush entities, a smaller `w.files` (how many files the sectors are packed into; each file holds four bodies per sector and one sequence per body, whose box the engine uses to leave out what is not in view).
- `lab/flow.py` uses the routes that the bots learned. After moving a start, its times are old until `lab/test.sh <map> full` ran.
- **Maps above the clouds** (`skyland.py`): a chasm is an area whose floor is sky, it costs nothing to draw. `updraft()` is a `trigger_push`. Let the player run in towards the roof: his own speed is kept, the wind does not turn him. Begin the wind right at the edge, end it a little below the roof, and test the landing in `walks.py` with a goal ("land", field, height): where he first comes down, unhurt. A goal "past this line" let two winds through that threw people over the roof. The height of the column decides how high he flies (about twice its top), `drift` how far; try running, jumping at the edge and walking.
- **Maps on the moon** (`lunar.py`): `Base` is a Town in open rock with modules of a base in it (their roofs are `roofway`s that must not overlap; it cuts away needles of rock left between roof and canyon). `gravity()` lays `trigger_gravity` over every bit of air (light under the open sky, normal in rooms; areas named in `dense` or `w.airless` the other way): no plugin. Call it after `carve_town()`. `airlock()` is a pair of doors that open by themselves. `relit()` lights a photo texture from its normal map, for ground whose colour is flat. `talus()` puts slopes at the foot of the cliffs.
- With a third of the gravity a jump goes about 136 units up, 154 crouched, but from a standstill only about 140 units far: test jumps in `walks.py` close to the edge.
- **Maps with a tide** (`tide.py`): `Tide` moves `func_water`, which is a slow door: `timer()` first (it sets the speed and writes the clock of `blasts.py`; give it a place deep in solid ground), then `sea()` for each basin and `pontoon()` / `raft()` for what floats. Keep wide ground at most 56 below high water, so that a player wades with the head above it: bots do not know that they drown. Only narrow gullies are deep. The water is one tint brush with a texture named `scroll...`, not `!`: that is a hundred times fewer polygons. `whole()` takes the crumbs off a coarsely simplified model.
- **Maps under water** (`deep.py`): `Sea(w, bed)`: `water()` for each body of water, `pocket()` for each dry room or bell of air in it, `tube()` for a glass tunnel through points, and `pour()` last: it cuts the dry places out and writes the water. Every pane of a tunnel is a `func_breakable` that triggers `flood<n>`, a sunk `func_water` that rises. Keep tunnels below 23 degrees (bots do not learn steeper ones) and run each tunnel a little way into its doorway: a slit of 4 units between two floors cuts the bots' map. Set `w.meta["water"]` a little below the dry floors. The sun colours every model in the game, also in rooms: keep it nearly white and put the blue into rock and sand.
- **Maps with time doors** (`eras.py`, model things in `silk.py`): the same town stands twice in one map, one `town(e)` function carves both, and only y differs. `timedoor()` joins them: a doorway through a wall that runs along x, `DEEP` to both sides, at **the same x in both towns** (the bots' map needs that; make x a multiple of 1/32 cell, or the 96 wide opening is rounded off the 4-unit grid and an exit is stuck). Per way three `trigger_teleport` strips, each to its own `info_teleport_destination`, so that a group keeps its lanes; a `trigger_push` on each exit slides people out, so nobody can block it. No landmark or keep-angle keys: the original game has none, so the view snaps straight ahead. Crossing the wall changes the side **and** the time. The veil carries a picture of the place behind it: `python3 de_yesterday/veils.py` takes them in the engine after a draft build, then build again. `linkedwall()`: blown open in the first town it is gone in the second, never the other way round.
- **Bots and time doors:** `lab/eras.py` does both parts and is called by `lab/learn.sh` for every map (it does nothing without time doors): while they learn, the veils are walls (texture names and file size stay), afterwards the two halves of each doorway are linked in the .nav file and hiding spots inside are dropped; it prints `NOT JOINED` if a doorway failed. The learner starts again from every start and teleport exit it has not reached (`regamedll.patch`; an older test engine has to be built again with `setup_engine.sh`). `bigcheck.py` and `lab/flow.py` count a time door as one step.
- **Things that happen at a set time** (`blasts.py`): the original game restarts only doors, breakables, lights, `env_sprite` and `ambient_generic` at a new round, NOT `trigger_auto`, `multi_manager`, `trigger_hurt`, `func_wall_toggle` or pressed buttons. A clock of `trigger_auto` + `multi_manager` runs in the first round only (`tide.py` had one until it got this clock too). `Blasts` measures time with doors: `after()` + `relay()`, then `works()` before anything else that moves; `turning()` is the picture of a falling wall, `landed()` the solid thing it becomes, `crumbles()` a wall that vanishes, `press()` kills who stands below. No `func_door_rotating` that starts open (broken after one round in the original game), and no way of zero length along z (rounding leaves a hair, and the door hangs from round two on). Test over several rounds, with ReGameDLL built with `REGAMEDLL_FIXES` undefined in `doors.cpp` and in `CleanUpMap()`: that is how the bug was found. While bots learn, `lab/eras.py veils` stops the clock and shuts what will be shut later (`closer=True`).
- **Warning sounds**: players listen for steps. Low (below 500 Hz), short, soft, one note; let dust and a lamp do the rest.
- `linkedwall()` was tried with `AUTO="past_mill:1" lab/drive.sh`: both halves whole block, the first one broken opens both. That a new round closes them again is left to the real game.
- `w.house_deep = 9000`: with two towns in one plan every house needs its own block out to the rim, or the ground between them takes one wall texture.
- A covered way under a room with an open street in the same place: cut the street there (two lanes), or its sky and the room above become one space and the way is walled up.
- `lab/hightide.py in.bsp out.bsp` freezes a map at high water (or with all glass tunnels flooded); `BSP=out.bsp` gives it to `lab/shots.sh` and `lab/drive.sh`. Tests in `walks.py` whose name begins with "high " run in it. `lab/learn.sh` stops the clock, so bots learn at low water. After a new round the water runs out as slowly as it came.
- `lab/hightide.py` also shows a map of `blasts.py` with everything fallen. `lab/longlines.py <map> [2900]` lists every too long open line of the last build at once; mend them all before the next build.
- `lab/sunk.py` finds floors that the compiler gave no body (a player sinks in and stands before a step nobody sees). Move the slope a little.
- An area with a floor of sky needs the bottom of the map well below it, and keep it narrow: two cells do. A wide one lost pieces of its floor (`lab/holes.py` finds it).
- A sloped tunnel (`lane` with h=) takes the height of its whole length. Under other floors it must be laid in short pieces (see `hall()` in de_moonbase/generate.py), or the floor above cuts it.
- **Scans of many loose pieces** do not get smaller with `slim` (a rocket kept 4,700 triangles). `A.thing(..., body=("clump", 40))` joins points on a grid first; `body=("turned", 16, 10, 88)` wraps a round body. Look at the result, and at the counts in `build/placed.npz`.
- `lab/publish.sh <map> <pictures.jpg>` copies a tested map to `../cstrike` and makes the zip.

## Where things stand (December 2026)

The state of every map in numbers, and what comes next, is in [HANDOVER.md](HANDOVER.md). This list says what each map is made of; **where its fps differ from the table there, the table is right** (many figures below are older estimates).
- 14 maps are released, `de_petra` exists only as source. The owner had the 25 older, boxy maps removed; do not bring that look back. Their ideas (commit `1a270c9`, table in its `README.md`) are free to be used again in a new map with real models.
- `de_amazon`, fourth edition, **approved by the owner after playing it**: photo textures, new houses, scanned props, culling, bot navigation. Estimated 70 to 107 fps in the worst direction of each spot, before 41 to 57. **Not yet measured in the original game.**
- `de_medina`, third edition: horseshoe gates in every opening, windows in rows, one shut door per house, tiled wall caps, beams (see "Finishing a town"). Calculated: at least 104 fps in the slowest 1 % at its heaviest view with 10 bots, typical 187; not yet measured in the original game. Remark still open: defenders reach one site only 3.8 s before the attackers (5 is the aim; it was 3.9 before). The second edition was rebuilt after the owner played the first one and listed what was wrong (sounds, doors, clutter, posters, oven, well, stalls, pigeons, no signs); **neither is played yet**. `generate.py` holds the town, `dress.py` everything in it, `PLAN.md` the idea.
- `de_pripyat`: new, plan in cells of 128 units, `Town.steps(rise=0)` makes the smooth pool floor, `Town.picture()` draws the plan. Passed walks, plates, sight lines and bot rounds; **not yet played by a person**. Rebuilt in January 2027: wall textures are blank, windows and balconies are placed per house front in symmetric columns that follow the real openings; tiled entrances at public buildings. Defenders start before the fire station: 5.4 s ahead at A, 7.7 at B. Calculated 97 fps at the heaviest view (measured 104 in the original game when 89 was calculated).
- `de_corsair`: new, ships with rooms (`ships.py`: `Hull`, `ladder`, `pier`; `pirate.py`: sails, nets, cannon, signs). Passed the map checks, 141 walks, signs and bot rounds; **not yet played by a person**. Estimated 86 to 185 fps in the worst direction of each spot.
- `de_venezia`: new, canals and stone bridges (`venice.py`: windows, bridges, gondolas, furnace, `flat_view` = a flat picture of a wall piece for the distance). Passed the map checks, 111 walks, 21 street plates, the barge and bot rounds; **not yet played by a person**. Estimated 90 to 179 fps in the worst direction of each spot.
- `de_hanoi`, second edition: plaster surrounds, casements and shop doors, windows in columns, a moulding between shop and flats, tiles on the roof edge, dark wood frames and beams inside (`hanoi.py`: `doorway`, `casement`, `lining`, `girders`, `belt`); a street with a running train (`hanoi.py`: lanterns, stalls, scooter, signal lamps; the train is a `func_train` with a clock in `generate.py`/`dress.py`). Passed the map checks, the walks, signs, the train (rails kill, the roof carries) and bot rounds; **not yet played by a person**. Calculated: at least 101 fps in the slowest 1 % at its heaviest view with 10 bots, typical 186.
- `de_opal`: new, a desert mining town on three floors (`opal.py`: machine-cut sandstone, seams, bulbs, minecart, winch, showcase; `dress.py`: arched ceilings, leaning rocks, `tor`, tanks). Passed the map checks, 30 walks over every ramp, incline, shaft and tank, the generator, the jump into the hole (about 25 to 30 health) and bot rounds; **not yet played by a person**. Rebuilt in January 2027 with finished doorways (`opal.mouth`, `opal.timberset`) and a start for the defenders under the roof of the road house: 5.6 s ahead at A, 8.5 at B. There is no door from the truck yard into the homes on purpose: it brought the attackers to A 2.5 s earlier. Calculated 112 fps at the heaviest view.
- `de_lofoten`: new, a fishing village in the snow round a harbour (`lofoten.py`: `House` in boards with casings, stilts, racks of dried cod, boats, `crag`, `rock`, rendered mountains `shore`). Passed the map checks, 127 walks, 13 signs, bot rounds, and with a real player the hoist, the thin ice (shot through, then the dive) and the cornice that shuts the tunnel; **not yet played by a person**. Estimated 85 to 144 fps in the worst direction of each spot (T and the breakwater stay below 100).
- `de_updraft`, second edition: a mountain village above the clouds (`skyland.py`: `portal`, `funnel`, `window`, `housedoor`, `pineframe`, `coping`). Eaves and windows that were blocks are models now. Calculated: at least 115 fps in the slowest 1 % at its heaviest view with 10 bots, typical 199. `clip.txt` is needed: with the default way the rock arch let players sink in. Passed all tests; **this edition is not yet measured in the original game**. Remark open: defenders reach one site only 3.8 s before the attackers.
- `de_moonbase`: new, a mining base on the moon (`lunar.py`). The heaviest views have about 1,400 world polygons with 2,700 model triangles, or 440 with 4,200 (calculated). Passed all tests; **not yet measured in the original game, not yet played by a person**.
- `de_tidemark`: new, a harbour with a tide (`tide.py`). Finished with `finish.py` (frames, windows, front doors, tiled roofs). The heaviest view is 955 world polygons with 3,300 model triangles, 109 fps in the slowest 1 % with ten bots (calculated, sea out; the water adds two layers over the picture). Passed all tests, a rising tide with a player on the floating bridge included; **not yet measured in the original game, not yet played by a person**.
- `de_fathom`: new, a station on the sea bed (`deep.py`). The heaviest view has about 780 world polygons with 5,900 model triangles, or 590 with 8,300 (calculated). Passed all tests, a tunnel that floods round a player after a shot at its glass included; **not yet measured in the original game, not yet played by a person**.
- `de_yesterday`, second edition: one mill town in 1920 and today, joined by time doors (`eras.py`; house pieces of both eras in `silk.py`: `oldwindow`, `millwindow`, `olddoor`, `timeframe`). Calculated: at least 117 fps in the slowest 1 % at its heaviest view with 10 bots. Passed all tests, 396 walks included; **not yet measured in the original game, not yet played by a person**.
- `de_condemned`, second edition: a housing estate blown up in two steps (`blasts.py`), finished as a 1960s estate (`estate.py`: `castframe`, `flatwindow`, `blockdoor`, `balcony`). Every window has a reason: steel sheets below, curtains above, tape near a charge, bare in the blocks that go next. Calculated: 108 fps in the slowest 1 % at its heaviest view with 10 bots. Looked at before and after both blasts (`AUTO="horn1:5 horn2:6" lab/drive.sh`). **Not yet measured in the original game, not yet played by a person**.
- Next for de_amazon if it is not enough: shorten the long views along the river (west ford is the heaviest) with bends and hills.
- Known and open: nobody has yet seen a bot lead a hostage all the way to the rescue zone; the thin white line that a tester saw at site A was never reproduced here.
- Test guide and results: `../testing/de_amazon/`.
