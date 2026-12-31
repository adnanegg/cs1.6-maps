# lab: tools to look at, measure and play-test a map without the original game

First run `maplib/lab/setup_engine.sh` once (10 to 15 minutes, needs network and apt). It builds two open source engines into `tools/engine`:
`cli` (64 bit, takes pictures) and `srv` (32 bit, plays rounds with bots). Nothing in it comes from Valve.

**Before a release:** `lab/test.sh <map> full`. It runs everything below that can say yes or no; `publish.sh` refuses a map whose current file has not passed. Without `full` the bots only learn and play again when something changed that a player can touch.

| Command | What it tells you |
|---|---|
| `lab/test.sh <map> [full]` | the one command: bots, walks, ladders, floating things, things that are not drawn, holes in walls. Details in `build/test_*.txt` |
| `lab/tour.py <map> <folder> rooms` | pictures of every room and street, four looks from each place. **A person or agent has to look at all of them**; most faults were found this way |
| `lab/tour.py <map> <folder> flags` | a close picture of everything `props.py` complains about |
| `lab/tour.py <map> <folder> changed` | only the places that see something new, moved or gone since `lab/tour.py <map> <folder> seen` |
| `lab/unseen.py <map>` | things one bumps into but that the game does not draw there |
| `lab/holes.py <map> [6] [count] [out.jpg]` | gaps in walls that one can see through, worst first, with a picture of each |
| `lab/walks.py <map>` | a real player through every door, window, stair and narrow way |
| `lab/flow.py <map>` | how a map plays: when each team reaches the sites, where they meet, ways into a site, lines of sight; remarks when it leaves the usual range |
| `lab/draft.sh <map>` | generate and compile with quick light, about 1.5 minutes. Keeps `build/raw.keep` from before lod.py |
| `lab/chain.sh <map>` | full build and full test, 5 to 6 minutes; run it in the background, progress in `build/chain.txt`. Leave `<map>/build` alone meanwhile |
| `lab/clock.sh <map> <stage>` | notes when planning, building, testing and publishing begin; `done` prints the minutes of each |
| `lab/heavy.py <map> [seconds]` | the heaviest views of the map and the fps to expect there with 10 bots |
| `lab/setspots.py <map> <file>` | puts the views that `heavy.py` printed into `testing/real_game/spots.csv` |
| `lab/inview.py <map> x y z yaw` | the models drawn in one view, the heaviest first (`lab/drawn.py`: the same for blocks) |
| `lab/doors.py <map> [count]` | cameras in front of doorways and narrow passages, for `shots.sh` |
| `lab/oldnew.sh <map> out.jpg "x y z pitch yaw" ...` | the released map beside the build of now, each with its own models |
| `lab/phantom.py <map>` | invisible blocks that the compiler left in the air (part of `test.sh`); `lab/clip.sh <map>` is the cure |
| `lab/sketchfab.py find, get, fetch, credits` | models from Sketchfab; `fetch` gets all that `outside.txt` lists |
| `lab/lod.sh <map>` | run lod.py again on `raw.keep` (after changing only lod.py) |
| `lab/shots.sh <map> out.jpg "x y z pitch yaw" ...` | real engine pictures from any spot, up to 8 per minute |
| `lab/cost.py <map> [name=x,y,z ...]` | model triangles and world polygons in the worst direction at every spot |
| `lab/holes.sh <map> 100 [seed]` | the same random views with and without our culling; reports pixels that differ |
| `lab/scans.py out.jpg '("Barrel_01",-10,66)' ...` | preview of Poly Haven scans at a triangle count |
| `lab/collapsed.py` | cached scans that lost part of their shape when simplified |
| `lab/drive.sh <map> out.jpg script.txt` | a real player walks, jumps and climbs as the script says; prints positions, takes pictures. Runs on exact game time, whatever the load |
| `lab/learn.sh <map> <port>` | bots learn the map; writes `srv/cstrike/maps/<map>.nav` |
| `lab/play.sh <map> <seconds> <port>` | bots play; the log lands in `srv/play/<map>.log` |
| `lab/descend.py <map>` | walks at every ladder from all sides with W held: good, stuck or fell. `POOL=1`: one engine at a time |
| `lab/props.py <map>` | things that float, are buried or stand in each other (reads `build/placed.npz`) |
| `lab/floordiff.py <old.bsp> <new.bsp>` | where the floor stands at another height than before: what a change of the plan did that nobody meant (test builds, not released files) |
| `lab/hollow.py <map>` | models one can see through from a side |
| `lab/blank.py <map>` | sides of blocks without a picture that a player may see; many false alarms |
| `lab/classic.py in.bsp out.bsp` | ladder and crates by name from the player's own game; `pack.sh` calls it |
| `lab/fixladders.py in.bsp out.bsp` | climbing zones end below the floor; `makebig.sh` calls it |

Run at most 3 or 4 engines at the same time. `play.sh` runs at 3x speed.

`<map>/looked.txt` (`kind name x y z why`, `*` = any place) keeps what a test complains about and somebody has looked at in a picture and found right. Never write a line there without having seen the picture: four unreadable signs and several floating lamps had been waved through as "false alarms" before.
