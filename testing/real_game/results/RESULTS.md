# Performance test in the original game: results, 30 December 2026

Follows `../PERFORMANCE_TEST.md`, on the released files at commit `cfcb231` (12 maps, 84 views). Raw lines: `spots.csv`. All numbers are measured.
`de_moonbase` and `de_tidemark` were added while the test was running and are **not** measured.

## Verdicts

Median of three rounds with 10 standing bots, judged by the table in the guide. "Worst" is the slowest of the six heavy views.

| Map | Worst median fps | Worst slowest 1% | Heavy views with median below 100 | Heavy views with slowest 1% below 100 | Verdict |
|---|---|---|---|---|---|
| `de_dust2` | 264 | 164 | 0 | 0 | passes |
| `de_inferno` | 214 | 135 | 0 | 0 | passes |
| `de_aztec` | 177 | 111 | 0 | 0 | passes |
| `de_updraft` | 163 | 104 | 0 | 0 | passes |
| `de_opal` | 185 | 114 | 0 | 0 | passes |
| `de_pripyat` | 161 | 104 | 0 | 0 | passes, narrowly |
| `de_medina` | 172 | 98 | 0 | 2 (views 1, 3) | trim those views; borderline |
| `de_hanoi` | 126 | 81 | 0 | 6 | trim |
| `de_venezia` | 84 | 60 | 2 (views 1, 2) | 6 | cut hard |
| `de_lofoten` | 85 | 53 | 6 | 6 | cut hard |
| `de_corsair` | 79 | 54 | 4 (views 1 to 4) | 6 | cut hard |
| `de_amazon` | 54 | 36 | 6 | 6 | cut hard |

The three original maps meet every line in Part 1, so the 100 fps line is fair for this PC.

## PC, game and settings

- AMD Ryzen 5 PRO 2500U, Radeon Vega 8 (driver 30.0.13040.6001), 16 GB, Windows 10. On mains, power plan Balanced.
- GoldSrc build 4554, OpenGL, ReGameDLL 5.28.0.756-dev, Metamod 1.21-am, AMX Mod X 1.9.0.5294 with the owner's plugins.
- 1280x720, 16 bit as in the owner's settings. `fps_max 999`, `developer 1`, `r_speeds 1`, `sv_cheats 1`. Normal priority.
- Frame times come from a small AMX Mod X plugin that reads the engine clock every frame. "Slowest 1%" is the average of the slowest 1% of frames, as fps. In a 5 second window of a slow map that is only 3 to 5 frames, so it moves more than the median: between rounds 2 and 3 the median differed by 2.4% on average (at most 12%), the slowest 1% by 4.8% (at most 22%).

### Where this differs from the guide

- **Not full screen in the foreground, but in a window on a hidden desktop**, without sound, in a private copy of the game. Checked on `de_lofoten`, average of the heavy views, two runs each (median / slowest 1%): full screen 90.8 / 58.5 and 89.8 / 60.9, hidden 89.9 / 59.5 and 91.0 / 61.0. The light view 7 ran about 4% faster hidden.
- The laptop lid was meant to be closed during the test. Same check: open 90.7 / 62.4, 90.5 / 61.5, 90.6 / 61.5; closed 90.1 / 60.7, 90.2 / 62.4, 90.9 / 62.2, 91.1 / 62.4.
- `wpoly` and `epoly` were read in separate runs, because writing them to a log costs time. They are the same in all rounds in `spots.csv`.

For comparison, the same map while the owner was using Chrome: 70.6 / 39.9 and 84.1 / 47.2.

### Things that disturbed the test

- **`de_amazon`, round 1 with bots: about 8 fps** in six of the seven views, and normal in view 4. Nothing else was busy and nobody touched the PC. Seven more starts (views 1, 4 and 5) did not show it again. Cause unknown. The lines are kept in `spots.csv`; the medians here are not moved by it, but the 8 fps are real measurements.
- Round 1 with bots was slower than rounds 2 and 3 on `de_medina` (13%), `de_venezia` (10%) and `de_lofoten` (7%). These three ran earlier than the rest of the round. Kept as well.
- Windows logged that the firmware was limiting the processor speed (event 37, at 17:49), and installed a small Defender update at 18:08, during the rounds without bots.

## Part 1: the spots

Median of three rounds. `de_dust2` view 3 is the only one where bots changed the polygon count (874 `epoly` instead of 0).

| Map | View | 10 bots: median | 10 bots: slowest 1% | No bots: median | No bots: slowest 1% | wpoly | epoly |
|---|---|---|---|---|---|---|---|
| `de_dust2` | 1 | 273.9 | 167.5 | 282 | 178.9 | 504 | 0 |
| `de_dust2` | 2 | 295.2 | 184.7 | 305.9 | 191.3 | 469 | 0 |
| `de_dust2` | 3 | 264.3 | 163.8 | 314 | 176.4 | 431 | 0 |
| `de_dust2` | 4 | 334.8 | 200.1 | 359.6 | 211.4 | 362 | 0 |
| `de_dust2` | 5 | 333.1 | 198.4 | 356.1 | 215.4 | 401 | 0 |
| `de_dust2` | 6 | 291.9 | 182.6 | 313.6 | 194.6 | 441 | 0 |
| `de_dust2` | 7 (typical) | 434 | 259.4 | 468.2 | 266 | 179 | 0 |
| `de_inferno` | 1 | 213.7 | 135.1 | 224.5 | 140.8 | 868 | 0 |
| `de_inferno` | 2 | 248.8 | 157.2 | 264 | 168.9 | 762 | 0 |
| `de_inferno` | 3 | 271.7 | 155.5 | 291.9 | 185.6 | 638 | 0 |
| `de_inferno` | 4 | 238.5 | 153.6 | 252.3 | 161.4 | 724 | 0 |
| `de_inferno` | 5 | 263.7 | 170.9 | 273.4 | 172.3 | 673 | 0 |
| `de_inferno` | 6 | 231.2 | 147.5 | 241 | 147.6 | 787 | 0 |
| `de_inferno` | 7 (typical) | 376.6 | 230.6 | 387.7 | 240.7 | 275 | 0 |
| `de_aztec` | 1 | 177.2 | 111.1 | 185.7 | 119.9 | 876 | 435 |
| `de_aztec` | 2 | 177.8 | 115.3 | 198.1 | 124 | 671 | 1015 |
| `de_aztec` | 3 | 190 | 122 | 199.8 | 118.3 | 708 | 1015 |
| `de_aztec` | 4 | 190.2 | 123 | 196.5 | 132.7 | 760 | 290 |
| `de_aztec` | 5 | 194.7 | 121.2 | 205.3 | 122.8 | 752 | 1450 |
| `de_aztec` | 6 | 250.4 | 135.9 | 259.1 | 156.5 | 512 | 1015 |
| `de_aztec` | 7 (typical) | 323.6 | 198 | 335.2 | 204.3 | 247 | 580 |
| `de_opal` | 1 | 184.5 | 113.7 | 189.8 | 117.9 | 809 | 4881 |
| `de_opal` | 2 | 238.1 | 148.9 | 247.1 | 147.5 | 405 | 5852 |
| `de_opal` | 3 | 205.9 | 131.6 | 218.3 | 135.8 | 717 | 3928 |
| `de_opal` | 4 | 245.5 | 154 | 261.6 | 162.8 | 485 | 5109 |
| `de_opal` | 5 | 231.9 | 149.1 | 244.6 | 155.3 | 467 | 4381 |
| `de_opal` | 6 | 247.8 | 141.9 | 261.6 | 160.9 | 303 | 5383 |
| `de_opal` | 7 (typical) | 327.7 | 196 | 373.4 | 226.9 | 271 | 600 |
| `de_hanoi` | 1 | 126.4 | 80.7 | 126.1 | 75.6 | 490 | 16855 |
| `de_hanoi` | 2 | 136 | 89.2 | 142.5 | 86.8 | 776 | 15268 |
| `de_hanoi` | 3 | 141.2 | 91.7 | 145.2 | 86.5 | 413 | 16455 |
| `de_hanoi` | 4 | 150.5 | 91.9 | 146.1 | 88.5 | 283 | 16879 |
| `de_hanoi` | 5 | 131.3 | 86.1 | 134.8 | 81.5 | 538 | 15357 |
| `de_hanoi` | 6 | 147.4 | 93.3 | 134.7 | 87.8 | 520 | 14326 |
| `de_hanoi` | 7 (typical) | 264.8 | 169.1 | 280 | 181.8 | 101 | 6650 |
| `de_medina` | 1 | 181.8 | 99.2 | 186.9 | 115.3 | 196 | 15206 |
| `de_medina` | 2 | 193.6 | 121.9 | 200.1 | 124.3 | 211 | 13152 |
| `de_medina` | 3 | 172.1 | 97.8 | 184.7 | 113.4 | 479 | 11598 |
| `de_medina` | 4 | 201.2 | 126.7 | 208.6 | 129 | 284 | 11688 |
| `de_medina` | 5 | 202 | 126.6 | 208.6 | 129.4 | 299 | 11357 |
| `de_medina` | 6 | 190.5 | 121.3 | 196.8 | 124.4 | 460 | 9356 |
| `de_medina` | 7 (typical) | 287.4 | 179 | 293.9 | 180 | 169 | 4668 |
| `de_pripyat` | 1 | 160.9 | 104.1 | 165.8 | 106.7 | 503 | 15396 |
| `de_pripyat` | 2 | 166.6 | 105.8 | 172.7 | 111.6 | 723 | 13568 |
| `de_pripyat` | 3 | 178.6 | 113.3 | 189.3 | 114.3 | 369 | 14944 |
| `de_pripyat` | 4 | 179.2 | 114.5 | 190.5 | 120.5 | 549 | 13520 |
| `de_pripyat` | 5 | 205.6 | 122.1 | 212.1 | 131.3 | 108 | 14377 |
| `de_pripyat` | 6 | 228.4 | 142.5 | 235.3 | 147.6 | 137 | 13660 |
| `de_pripyat` | 7 (typical) | 272.5 | 175.1 | 278 | 172.7 | 216 | 4621 |
| `de_venezia` | 1 | 94.7 | 65.2 | 102.5 | 64.8 | 1205 | 16805 |
| `de_venezia` | 2 | 84 | 60.3 | 90.9 | 60.3 | 974 | 22628 |
| `de_venezia` | 3 | 100.4 | 63.8 | 109.5 | 60.3 | 1112 | 15724 |
| `de_venezia` | 4 | 111.1 | 69.4 | 121.5 | 74.4 | 839 | 16407 |
| `de_venezia` | 5 | 111.9 | 75.4 | 114.2 | 70.7 | 634 | 16452 |
| `de_venezia` | 6 | 111.3 | 75.5 | 120.3 | 68.9 | 914 | 13867 |
| `de_venezia` | 7 (typical) | 174.8 | 106.9 | 196.8 | 120.3 | 285 | 5805 |
| `de_corsair` | 1 | 78.8 | 54.1 | 85.9 | 59.8 | 2996 | 8400 |
| `de_corsair` | 2 | 89.5 | 61.9 | 93.7 | 61.6 | 2460 | 8320 |
| `de_corsair` | 3 | 93.7 | 65.8 | 98.4 | 69.1 | 2460 | 7364 |
| `de_corsair` | 4 | 96.9 | 69.8 | 102.1 | 69.3 | 2392 | 6094 |
| `de_corsair` | 5 | 104.5 | 72.7 | 109.5 | 68.5 | 1885 | 9000 |
| `de_corsair` | 6 | 118.6 | 81 | 127.9 | 72.2 | 1762 | 9408 |
| `de_corsair` | 7 (typical) | 174.8 | 113 | 192.5 | 114.2 | 752 | 4042 |
| `de_amazon` | 1 | 57.8 | 35.5 | 62 | 40.2 | 1716 | 32807 |
| `de_amazon` | 2 | 59.5 | 45.4 | 69.6 | 45.3 | 895 | 37890 |
| `de_amazon` | 3 | 65.5 | 43.3 | 71 | 45.4 | 1431 | 32241 |
| `de_amazon` | 4 | 60.4 | 43.2 | 65.2 | 44.6 | 1350 | 30342 |
| `de_amazon` | 5 | 56.3 | 42.4 | 63.2 | 46.9 | 1857 | 30373 |
| `de_amazon` | 6 | 54.3 | 40.6 | 60.9 | 44.8 | 2028 | 27103 |
| `de_amazon` | 7 (typical) | 91.9 | 62.3 | 99.4 | 66.6 | 777 | 22160 |
| `de_lofoten` | 1 | 92.6 | 64.9 | 99.6 | 66.1 | 933 | 16751 |
| `de_lofoten` | 2 | 85.1 | 58.3 | 90.4 | 54.2 | 1360 | 14303 |
| `de_lofoten` | 3 | 86.8 | 52.7 | 95.6 | 60.6 | 1005 | 15288 |
| `de_lofoten` | 4 | 92.3 | 64.1 | 99.8 | 61.1 | 1113 | 14930 |
| `de_lofoten` | 5 | 90.8 | 62.1 | 98.9 | 60.6 | 968 | 14623 |
| `de_lofoten` | 6 | 94.4 | 65.8 | 102.1 | 63.8 | 854 | 15398 |
| `de_lofoten` | 7 (typical) | 186 | 120.1 | 192.2 | 112.7 | 270 | 6736 |
| `de_updraft` | 1 | 162.7 | 105.4 | 166.4 | 109.2 | 1164 | 1054 |
| `de_updraft` | 2 | 165.6 | 103.6 | 177.3 | 116.5 | 1173 | 766 |
| `de_updraft` | 3 | 184.2 | 123.8 | 192.5 | 127 | 969 | 964 |
| `de_updraft` | 4 | 186 | 125.8 | 198 | 132.9 | 895 | 1222 |
| `de_updraft` | 5 | 182 | 124.8 | 189.5 | 127.7 | 905 | 746 |
| `de_updraft` | 6 | 190.8 | 128.9 | 204.2 | 135.4 | 878 | 1106 |
| `de_updraft` | 7 (typical) | 361.1 | 223.7 | 387.7 | 233.3 | 300 | 110 |

Ten standing bots out of the picture cost 5.5% of the median fps on average.

### The rising winds on `de_updraft`

A living player ran at each wind from every side that has floor, holding forward. Heights are those of the player's origin (36 above the floor).

| Wind | Run in from | Result |
|---|---|---|
| x -262 y 6 | west, south-west, south | **Lands on the roof** all three times, at height 196, no damage. |
| x -1152 y 557 | south | **Misses the roof.** Flies over it (highest point 305 to 311) and comes down on the ground beyond at about x -1147 y 1530, losing 6 to 11 health. The same when forward is let go in the air. |
| x -1152 y 557 | south-east corner, heading north-west | Crosses only the edge of the wind, **falls into the chasm and dies**. |
| x 2099 y -1382 | south | **Lands on the roof** at height 324, but loses 22 to 23 health. |
| x 2099 y -1382 | west | Stopped at x 1882 by something at the edge; running alone does not get in. Jumping was not tried. |

Steering back in the air was not tried, so a skilled player may still reach the second roof.

## Part 2: what costs the time

Heavy view 1, no bots unless stated. Median fps / slowest 1%.

| | `de_venezia` | `de_corsair` | `de_hanoi` | `de_lofoten` | `de_inferno` |
|---|---|---|---|---|---|
| normal | 98.9 / 67.9 | 84.0 / 58.8 | 128.5 / 78.2 | 95.8 / 66.8 | 214.4 / 142.4 |
| `r_drawentities 0` | 206.3 / 136.3 | 115.7 / 74.7 | 323.6 / 198.3 | 209.2 / 137.9 | 275.1 / 174.7 |
| normal again | 101.4 / 70.0 | 84.8 / 58.5 | 134.1 / 84.1 | 98.0 / 65.7 | 234.1 / 153.6 |
| looking straight down | 299.2 / 173.1 | 355.7 / 209.9 | 441.3 / 233.9 | 256.3 / 164.6 | 590.3 / 344.2 |
| normal again | 99.9 / 66.1 | 84.8 / 56.1 | 133.3 / 76.3 | 98.9 / 69.7 | 234.9 / 152.9 |
| 10 bots standing | 97.5 / 67.9 | 75.6 / 51.2 | 131.7 / 84.2 | 95.3 / 58.1 | 233.2 / 154.4 |
| 10 bots playing | 94.5 / 53.9 | 77.4 / 53.2 | 129.8 / 80.0 | 91.2 / 57.9 | 222.2 / 138.8 |
| bots standing again | 97.7 / 67.6 | 82.0 / 58.2 | 132.1 / 85.4 | 95.3 / 63.0 | 231.6 / 140.6 |
| 640x480 | 99.3 / 66.5 | 81.5 / 56.5 | 129.6 / 83.4 | 96.0 / 64.3 | 229.5 / 145.2 |
| other plugins off | 98.9 / 65.1 | 83.1 / 59.5 | 137.1 / 86.5 | 101.1 / 66.9 | 232.9 / 153.4 |
| normal again (new start) | 98.9 / 66.2 | 82.4 / 58.1 | 130.0 / 79.9 | 95.9 / 67.4 | 217.1 / 143.8 |

Some bots had died by the end of "playing", so "standing again" had only 5 bots alive on Venezia and Corsair and 6 on Hanoi.

## Part 3: a real round

10 bots, 3 minutes, one round per map, camera behind a bot. Shares are shares of the time.

| Map | Median fps | Slowest 1% | Time below 100 fps | Time below 60 fps |
|---|---|---|---|---|
| `de_dust2` | 302.0 | 136.0 | 0.1% | 0.0% |
| `de_inferno` | 248.3 | 106.4 | 0.4% | 0.0% |
| `de_aztec` | 205.1 | 89.5 | 2.4% | 0.0% |
| `de_opal` | 234.1 | 91.3 | 1.1% | 0.4% |
| `de_updraft` | 224.3 | 90.4 | 2.0% | 0.1% |
| `de_medina` | 222.9 | 92.3 | 1.1% | 0.3% |
| `de_pripyat` | 210.7 | 88.5 | 2.2% | 0.1% |
| `de_hanoi` | 184.1 | 60.6 | 16.9% | 1.0% |
| `de_venezia` | 146.6 | 67.6 | 16.2% | 0.4% |
| `de_corsair` | 135.3 | 59.0 | 22.0% | 0.5% |
| `de_lofoten` | 146.6 | 52.8 | 30.3% | 1.6% |
| `de_amazon` | 96.4 | 33.5 | 67.4% | 16.0% |

`de_aztec` also falls below 100 in its slowest 1% here. For a real round, the original maps (about 90 and better) are the measure, not a flat 100.

The five slowest moments, at least one second apart: single frames, position and direction of the bot being followed.

| Map | fps at x, y, z, yaw |
|---|---|
| `de_dust2` | 45.1 at -347, 2117, -75, 169; 49.2 at -1822, -652, 181, 358; 57.0 at -1808, -72, 53, 94; 58.7 at -390, 340, 53, 66; 60.4 at -764, 2262, -75, 358 |
| `de_inferno` | 58.0 at 2528, 1872, 146, 0; 58.1 at 2251, 2582, 159, 143; 58.1 at 1234, 460, 201, 172; 67.1 at 687, -694, 181, 6; 78.7 at 1400, 2713, 181, 342 |
| `de_aztec` | 53.8 at -352, -507, -459, 102; 59.9 at -320, -1451, -171, 61; 60.6 at 226, -537, -171, 28; 71.3 at -193, -1492, -171, 110; 72.5 at -153, -1296, -171, 110 |
| `de_opal` | 17.0 at 1383, -881, -171, 171; 27.4 at 1835, 1767, 80, 33; 28.6 at -1572, -237, 53, 260; 30.6 at -125, 743, 229, 342; 31.2 at 2100, 1988, 53, 228 |
| `de_hanoi` | 22.4 at 623, -967, 53, 322; 35.4 at -1863, -536, 35, 96; 35.7 at -1271, -285, 35, 226; 36.1 at 1241, -1503, 53, 88; 36.9 at -907, -915, 53, 10 |
| `de_medina` | 28.7 at 782, -179, -59, 234; 40.2 at 1936, 823, 261, 275; 40.3 at -176, -673, 165, 98; 43.3 at 1151, 138, -87, 10; 43.5 at 1240, 162, 85, 357 |
| `de_pripyat` | 46.5 at 1156, -812, 53, 170; 51.0 at 896, 917, 181, 194; 53.9 at 1156, -812, 53, 169; 57.4 at 1778, 1460, 171, 253; 57.6 at 1199, 690, 181, 101 |
| `de_venezia` | 30.4 at 20, 775, -95, 1; 33.7 at 1112, 124, 53, 269; 37.1 at 1456, 727, 92, 228; 38.7 at -163, -340, 35, 93; 38.9 at 1014, -407, -81, 256 |
| `de_corsair` | 3.4 at 1023, 1384, 92, 264; 31.2 at -999, -60, 59, 91; 35.1 at -1481, 957, 77, 231; 38.1 at 1636, -228, -9, 315; 38.4 at -1302, -730, 90, 82 |
| `de_amazon` | 9.6 at -3033, -868, 5, 175; 10.3 at -187, 2501, 100, 155; 13.7 at 49, 1347, 80, 208; 13.8 at -309, 1161, 93, 209; 13.9 at 821, 952, 96, 151 |
| `de_lofoten` | 5.4 at -685, -276, -2, 264; 27.2 at -72, -1208, 77, 327; 31.6 at -157, -2105, 61, 18; 32.4 at -550, -513, 118, 337; 33.1 at 247, -1609, 61, 44 |
| `de_updraft` | 34.4 at 1510, 376, 53, 175; 44.4 at -973, 1677, 97, 294; 52.3 at 708, 672, 53, 141; 54.5 at -1821, -1976, 58, 0; 57.1 at 491, -1437, 53, 70 |

The slowest frame on `de_corsair` (3.4 fps) came 1.8 seconds after the measurement began.

## Conclusion

**Sure (measured):**

- Six maps pass: the three originals, `de_updraft`, `de_opal` and `de_pripyat`. `de_updraft` runs like `de_aztec`, so building that light works.
- `de_amazon` is by far the slowest, then `de_corsair`, `de_lofoten` and `de_venezia`.
- What `r_drawentities 0` hides (models, but also doors and water) takes about half of the frame time or more at view 1 of `de_venezia`, `de_lofoten` and `de_hanoi`. On `de_corsair` it is about a quarter; most of the rest goes away when looking down, so there the world itself is the bigger part.
- 640x480 is not faster at any of the five views. The number of pixels is not the limit there.
- Turning the other plugins off changes no more than the repeated normal readings differ from each other.

**Guessed:**

- The limit is probably how many polygons the processor and driver can send. The test does not separate the processor from the vertex work of the graphics chip.
- Passes at 104 (`de_updraft`, `de_pripyat`) and misses at 98 (`de_medina`) are within the spread between rounds.
- The 8 fps on `de_amazon` may belong to the map or its bots, or to this PC. One in ten starts with bots is too few to tell.

## Not done

- `de_moonbase` and `de_tidemark`: nothing measured or tried.
- AMX Mod X itself could not be switched off, because the measuring tool runs in it. Only the other plugins were off.
- No search for worse directions near the listed views. Part 2 and Part 3 ran once per map.
- No sound, no human playing.

## Pictures

`de_<map>.jpg`: the view with the lowest median with 10 bots, with an enlarged, brightened copy of the `r_speeds` line below. The fps in a picture are single readings during separate runs with logging on, so they are lower than in the tables.
