# Test in the original game, 30 December 2026

First run of the released files (commit `fc8cd54`) in the real Counter-Strike 1.6 instead of the open source test engine: GoldSrc build 4554, ReGameDLL 5.28, Metamod and AMX Mod X with the owner's plugins, on the owner's PC (Radeon Vega 8).

Each map ran once for about 30 seconds with 10 bots. Six pictures per map: T spawn, CT spawn, the two bombsites, behind a T bot, behind a CT bot (`de_<map>.jpg`, in that order).

## Result

All 8 maps load with the plugins and did not crash. On every map all 10 bots (5 per team) moved. No missing texture or model was seen in the 48 pictures. The game's own crates show correctly.

| Map | fps in the six pictures | Estimate for the slowest view (`lab/cost.py`) | Kills in 30 s | Ladder tops not connected |
|---|---|---|---|---|
| `de_opal` | 99, 99, 99, 99, 99, 99 | above 140 | 1 | 0 |
| `de_hanoi` | 99, 99, 99, 99, 99, 99 | 97 | 2 | 3 |
| `de_medina` | 99, 99, 99, 88, 99, 99 | 112 | 1 | 0 |
| `de_pripyat` | 98, 99, 99, 74, 99, 99 | 102 | 2, and one bomb planted | 1 |
| `de_venezia` | 98, 75, 61, 85, 91, 62 | 84 | 0 | 0 |
| `de_corsair` | 50, 97, 99, 86, 57, 99 | 83 | 0 | 9 |
| `de_amazon` | 42, 59, 99, 36, 43, 38 | 68 | 0 | 0 |
| `de_lofoten` | 35, 99, 41, 41, 51, 58 | 79 | 0 | 1 |

**The fps are rough.** They are single readings, shortly after the camera was moved, from an 800x600 window at below-normal priority on a hidden desktop while the PC was in use. The game is capped at about 100. The low ones on `de_lofoten` and `de_amazon` need a proper measurement.

## Ladder messages

`ERROR: Unconnected ladder top at ...` comes from the bots' navigation, so bots may not use these ladders properly. Climbing them as a player was not tested here.

- `de_corsair`: (-1487, 290, 338), (-1487, 740, 338), (-1155, 240, 206), (250, 509, 133), (1008, 1000, 26), (-323, -1450, 42), (678, -1081.5, 28), (-299.5, 781, 26), (-1210.5, 187.5, 420)
- `de_hanoi`: (815, -678, 2), (-2133, 141, 162), (1485, 271, 154)
- `de_lofoten`: (647, -550, 26)
- `de_pripyat`: (-1152, -1549, 114)

## Not tested

Sound (it was off), full matches, climbing ladders as a player, hostage rescue, and the special things of the maps (train, cannon, barge, generator and so on).
