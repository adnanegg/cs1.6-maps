# lab: tools to look at, measure and play-test a map without the original game

First run `maplib/lab/setup_engine.sh` once (10 to 15 minutes, needs network and apt). It builds two open source engines into `tools/engine`:
`cli` (64 bit, takes pictures) and `srv` (32 bit, plays rounds with bots). Nothing in it comes from Valve.

| Command | What it tells you |
|---|---|
| `lab/draft.sh <map>` | generate and compile with quick light, about 1.5 minutes. Keeps `build/raw.keep` from before lod.py |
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
| `lab/hollow.py <map>` | models one can see through from a side |
| `lab/blank.py <map>` | sides of blocks without a picture that a player may see; many false alarms |
| `lab/classic.py in.bsp out.bsp` | ladder and crates by name from the player's own game; `pack.sh` calls it |
| `lab/fixladders.py in.bsp out.bsp` | climbing zones end below the floor; `makebig.sh` calls it |

Run at most 3 or 4 engines at the same time. `play.sh` runs at 3x speed.
