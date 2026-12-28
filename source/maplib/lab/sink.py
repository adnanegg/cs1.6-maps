"""sink.py <map or .bsp> [grid]: looks for places where people fall through a floor that they see (or stand in the air above it).
Compares the drawn world (hull 0) with the world that a standing player touches (hull 1) in every column of a grid, without the engine.
The compiler's warning "Ambiguous leafnode content" is a hint; this says whether anything is really broken, and where."""
import re
import struct
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
a = sys.argv[1]
f = Path(a) if a.endswith(".bsp") else next((ROOT / a / "build").glob("*.bsp"))
G = int(sys.argv[2]) if len(sys.argv) > 2 else 20
D = f.read_bytes()
L = [struct.unpack_from("<ii", D, 4 + 8 * i) for i in range(15)]
lump = lambda i, t: np.frombuffer(D, t, L[i][1] // np.dtype(t).itemsize, L[i][0])  # noqa: E731
planes = lump(1, np.dtype([("n", "<f4", 3), ("d", "<f4"), ("t", "<i4")]))
nodes = lump(5, np.dtype([("p", "<i4"), ("c", "<i2", 2), ("b", "<i2", 6), ("f", "<u2", 2)]))
leaves = lump(10, np.dtype([("c", "<i4"), ("v", "<i4"), ("b", "<i2", 6), ("m", "<u2", 2), ("a", "u1", 4)]))
clips = lump(9, np.dtype([("p", "<i4"), ("c", "<i2", 2)]))
model = struct.unpack_from("<9f7i", D, L[14][0])
N, P = planes["n"].astype(float), planes["d"].astype(float)


def solid(pts, hull, at=None):
    tree, at = (nodes, model[9]) if hull == 0 else (clips, model[9 + hull] if at is None else at)
    cur, out = np.full(len(pts), at), np.zeros(len(pts), bool)
    todo = np.arange(len(pts))
    while len(todo):
        q = tree[cur[todo]]
        side = (pts[todo] * N[q["p"]]).sum(1) - P[q["p"]] < 0
        nxt = np.where(side, q["c"][:, 1], q["c"][:, 0]).astype(int)
        cur[todo] = nxt
        end = nxt < 0
        out[todo[end]] = leaves["c"][~nxt[end]] == -2 if hull == 0 else nxt[end] == -2
        todo = todo[~end]
    return out


x0, y0, z0, x1, y1, z1 = model[:6]
walls = []                                                                                  # func_wall: they carry people as well (Hull.floor(plate=True))
for e in D[L[0][0]:L[0][0] + L[0][1]].decode("latin1").split("}"):
    e = dict(re.findall(r'"([^"]*)" "([^"]*)"', e))
    if e.get("classname") == "func_wall" and e.get("model", "").startswith("*"):
        q = struct.unpack_from("<9f7i", D, L[14][0] + 64 * int(e["model"][1:]))
        walls.append((np.array(q[:3]) - 40, np.array(q[3:6]) + 40, q[10]))


def carried(pts):
    """Does a player touch the world or a func_wall here?"""
    out = solid(pts, 1)
    for lo, hi, at in walls:
        i = np.nonzero(~out & np.all((pts > lo) & (pts < hi), 1))[0]
        if len(i):
            out[i] = solid(pts[i], 1, at)
    return out


zs = np.arange(z0 + 1, z1, 8)
bad, seen = [], 0
for x in np.arange(x0 + 7, x1, G):
    ys = np.arange(y0 + 7, y1, G)
    p = np.stack(np.broadcast_arrays(x, ys[:, None], zs[None]), -1).reshape(-1, 3)
    s = solid(p, 0).reshape(len(ys), -1)
    floor = s[:, :-10] & ~np.any([s[:, k:len(zs) - 10 + k] for k in range(1, 11)], 0)      # ground with room for a player above it
    i, k = np.nonzero(floor)
    if not len(i):
        continue
    seen += len(i)
    z = zs[k]                                                                               # solid here, free 8 higher
    free = lambda dz: ~carried(np.stack([np.full(len(i), x), ys[i], z + 36 + dz], 1))  # noqa: E731
    fall = free(12) & free(4) & free(-6) & free(-14)
    bad += [(x, ys[j], z[n]) for n, j in enumerate(i) if fall[n]]
print(f"{f.stem}: {seen} standing places looked at, {len(bad)} where the visible floor does not carry")
left = [np.array(b) for b in bad]
while left:                                                                                  # neighbours are one hole
    g, new = [left.pop()], True
    while new:
        new = [q for q in left if any(np.abs(q - o).max() < G * 1.6 for o in g[-60:])]
        left = [q for q in left if not any(q is n for n in new)]
        g += new
    g = np.array(g)
    print(f"  hole of {len(g)} points round world {g.mean(0).round().astype(int).tolist()}, from {g.min(0).astype(int).tolist()} to {g.max(0).astype(int).tolist()}")
