"""sunk.py <map>: places where the floor that carries a player lies lower than the floor one sees (the compiler lost a clip brush): he sinks in and stands before an invisible step.
Compares both in a grid of 16 units over the floors that bots walk, less than a minute."""
import sys
from pathlib import Path

import numpy as np

import world

ROOT = Path(__file__).resolve().parents[2]
MAP = sys.argv[1]
b = world.Bsp(ROOT / MAP / "build" / f"{MAP}.bsp")
P = []
for a in world.areas(ROOT / MAP / "build" / f"{MAP}.nav").values():
    (x0, y0, _), (x1, y1, _) = a[:2]
    for x in np.arange(x0 + 8, x1, 16):
        for y in np.arange(y0 + 8, y1, 16):
            P.append((x, y, world.height(a, x, y)))
P = np.array(P, float)
up = lambda d: P + (0, 0, d)  # noqa: E731
floor = np.full(len(P), np.nan)                                  # the floor one sees, to 2 units, near the one the bots know
for d in range(-30, 32, 2):
    k = b.solid(up(d - 1)) & ~b.solid(up(d + 1)) & np.isnan(floor)
    floor[k] = P[k, 2] + d
P[:, 2] = floor
P = P[~np.isnan(floor)]
bad = P[~b.solid(up(37), True) & ~b.solid(up(37 - 10), True)]
spots = []
for p in bad:
    if all(np.linalg.norm(p - q) > 120 for q in spots):
        spots.append(p)
for q in spots:
    print("sunk", *q.round().astype(int), f"{int((np.linalg.norm(bad - q, axis=1) < 120).sum())} points")
print(f"{MAP}: {len(P)} points of floor, {len(spots)} places where a player sinks in")
sys.exit(len(spots) > 0)
