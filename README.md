# CS 1.6 maps

14 large custom maps for Counter-Strike 1.6, each with its own place, layout, tricks and sounds.

## Install

1. Download this repository (green **Code** button, then **Download ZIP**) and unpack it.
2. Copy the contents of the `cstrike` folder (`maps`, `sound`, `models` and `gfx`) into your game's `cstrike` folder.
3. If you had an older `de_amazon`, delete the folder `models/de_amazon` before copying. The new bot file `maps/de_amazon.nav` is included.
4. Start a game on any `de_...` map from the list.

Most ladders and wooden crates are the ones of the original game (Corsair and Lofoten have their own wooden ladders): the maps name them and your game loads them from its own `.wad` files (nothing of the game is in here). They need `halflife.wad` (in the game's `valve` folder) and `cs_dust.wad` (in `cstrike`), which every copy of the game has.

## Maps

Sizes are in game units. "A to B" is the walking time between the two bombsites.

| Map | Idea | Mode | Size | A to B |
|---|---|---|---|---|
| `de_medina` | Old hill town on market day: tannery, merchants' inn, covered souk, roofs above and drains below. Pigeons tell on people who run, awnings drop who stands on them. | Bomb | 6414 x 6124 | 12.1 s |
| `de_pripyat` | An abandoned Soviet town in autumn. A is the deep end of a drained pool, B the bumper cars under the big wheel. School, flats and heating ducts to walk through; the garden shortcut is radioactive. | Bomb | 6160 x 6224 | 15.8 s |
| `de_corsair` | A pirate hideout in a ring of sea cliffs. A is the hold of a stranded galleon, B a sea cave. Boardwalks, a rope slide, a cargo trap, one cannon shot that opens a tunnel, and a dive into the cave. | Bomb | 6624 x 6434 | 29.7 s |
| `de_venezia` | The back canals of Venice. The water is the quiet road and the seven bridges are the loud one. A is a gondola yard, B a glass hall with burning furnaces that you can also reach by swimming. A winch lets a barge down that becomes the eighth bridge. | Bomb | 6800 x 6736 | 24.0 s |
| `de_hanoi` | An old quarter where the railway runs down the middle of the street. The train really comes: it kills who stands on the rails and carries who jumps on its roof. A is a coach workshop, B a covered market; upstairs rooms, a footbridge and a drain cross the line without touching it. | Bomb | 6480 x 7116 | 15.6 s |
| `de_opal` | An opal mining town in the desert where people live underground. Three floors: gullies and dugout homes, the hill with its open shafts, and the mine below. A is an opal showroom with a light well, B an underground ballroom with a big hole in its roof that you can jump through. The generator button turns the mine dark for 25 seconds. | Bomb | 6718 x 6595 | 15.2 s |
| `de_lofoten` | A fishing village in the snow round a harbour. Jetties meet on a skerry in the middle, a road runs high along the north, a breakwater low along the west. A is the fish hall: climb its loft, ride the hoist, or shoot the thin ice in the cove, dive, and come up through its hatch. B is the boatyard slip. A shot at the overhanging snow shuts the road tunnel. | Bomb | 6529 x 6145 | 12.1 s |
| `de_updraft` | A mountain village on rock pillars above the clouds, cut in two by a chasm. Three bridges and a low rock arch cross it, and so does the wind: jump into a rising column and it lifts you to a roof. A is a balloon dock, B a wind mill with a hole in its roof. | Bomb | 6992 x 6800 | 18.6 s |
| `de_moonbase` | A mining base on the moon. Outside you weigh a third: one jump carries you over a crater or onto a roof, but you hang in the open for long. Inside the loud air locks all is normal. A is a rocket on its pad in a crater, B a drill hall underground with a glass lid you can shoot and drop through. A greenhouse with a glass roof, a lava tube under the base, a hatch to the roofs. | Bomb | 6612 x 6299 | 22.4 s |
| `de_tidemark` | A harbour where the sea comes in. The round starts at low water: you walk over the sand to the old sea fort (A) and through the tail race into the tide mill (B). After 45 seconds the water rises; gullies become dives, floating bridges lift to the gates, a door above the sand becomes a door to swim into. Lighthouse, rampart, two roofs. | Bomb | 6365 x 6160 | 13.2 s |
| `de_fathom` | A research station on the sea bed, grown on to a sunken freighter. Three glass tunnels cross a canyon: break a pane and in ten seconds the dry way is a dive, and the hole a door to the open water. A is the moon pool with its bathysphere, B the hold of the freighter; you can come up through the floor of both. Two bells of air on the way. | Bomb | 6928 x 6211 | 19.6 s |
| `de_yesterday` | One mill town, twice: in 1920 and today. Five doorways lead through time, to the same spot a hundred years on. A is the weaving mill of 1920, B the market hall of today; Ts start in the past, CTs in the present. The canal is water then and a dry ditch now, a house that stands then is a hill of rubble to the roofs now. Blow open a cracked wall in 1920 and it is gone today, not the other way round. | Bomb | 6365 x 7363 | 14.0 s |
| `de_condemned` | An estate comes down while you fight in it. 40 seconds in, a soft horn, falling dust, and five seconds later the south wall of the middle block falls out and makes a ramp to the flats above; its stairs are gone and the chimney lies across the yard as cover. At 80 seconds the wall of bombsite A falls flat, and another becomes a bridge above the lane. A is the gutted flats, B the boiler house. Two yellow detonators set the charges off early; whoever stands under a wall dies. | Bomb | 6608 x 6762 | 14.8 s |
| `de_amazon` | Dense jungle, a winding river, a village on stilts and a wrecked plane. Rebuilt with 3D models, and the caimans bite. | Bomb + hostages | 8064 x 8064 | 26.0 s |

On the bomb + hostages maps the Counter-Terrorists win when the time runs out, so the Terrorists have to plant.

## Status

- Every map passes `lab/test.sh`: bots play full rounds, a real player walks through every door, window and stair and up and down every ladder, and other tests look for floating things, things that are not drawn and holes in walls. All of this ran in the open source engine Xash3D FWGS with ReGameDLL_CS, not in the original game.
- Speed on the test laptop with 10 bots: Opal, Pripyat and Updraft were measured above 100 fps in the original game (Updraft before its rebuild, which is calculated to be faster), Hanoi, Venezia, Corsair and Medina were made lighter after their measurement, the five newest maps are only calculated, and Lofoten and Amazon are slow (53 and 36 at their worst). The table is in [HANDOVER.md](HANDOVER.md).
- **`de_amazon` was rebuilt again**: new houses with panelled, furnished rooms, scanned props, and hidden terrain is no longer drawn. Estimated 68 to 111 fps in the worst direction of each spot on the test laptop (41 to 57 before). Not measured in the original game yet. See the [test guide](testing/de_amazon/PERFORMANCE.md).
- Leading a hostage all the way to the rescue zone (`de_amazon`) is not yet confirmed.
- 25 older maps were removed on 28 December 2026. They are in the git history: `git checkout 1a270c9 -- cstrike/maps/<map>.bsp cstrike/sound/<map> source/<map>`.

## Build from source

**The current sources and tools are on the branch `to-test`**; `source/` on `main` is older.
The state of the work and the restore point are in [HANDOVER.md](HANDOVER.md). Start with [ONBOARDING.md](ONBOARDING.md): how everything works, the rules for new maps, tests and known traps.
Scanned models and photo textures are CC0 from Poly Haven; `de_medina`, `de_pripyat`, `de_yesterday` and `de_condemned` also use CC BY models from Sketchfab (`maps/<map>_credits.txt`, keep it with the map). See `source/maplib/CREDITS.md`.

The maps are generated by Python scripts in `source/<map>/generate.py`, using the shared code in `source/maplib`.
You need Linux, a C compiler (`cc`), Python 3 with NumPy, SciPy, Pillow, fast_simplification and Shapely, and the [SDHLT](https://github.com/seedee/SDHLT) compile tools
placed so that `source/tools/SDHLT/tools/sdHLCSG` (and `sdHLBSP`, `sdHLVIS`, `sdHLRAD`) exist. Then:

```
cd source
maplib/makebig.sh de_amazon        # add "fast" for a quick draft
```

The finished map lands in `source/release/<map>/`.
