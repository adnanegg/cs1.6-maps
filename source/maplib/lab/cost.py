"""cost.py <map> [name=x,y,z ...]: what the engine has to draw from spots of a compiled map, in the worst of 18 directions.
Measured on the player's laptop (Ryzen 5 PRO 2500U): frame ms = 1.9 + 3.6 per 1,000 world polygons + 0.21 per 1,000 model triangles
(84 views, 10 bots; a map left out of the fit is met within 17 %). The slowest 1 % of the frames: 3.5 + 4.8 + 0.32. lab/spots.py uses both.
World polygons are counted all round and facing the spot, so the real figure in one view is a good part lower."""
import json
import struct
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "maplib"))
from bspcheck import Bsp  # noqa: E402

B = ROOT / sys.argv[1] / "build"
b = Bsp(next(B.glob("*.bsp")))


def model(p):
    """(triangles of every body, box of every sequence)"""
    d, out = p.read_bytes(), []
    nb, ob = struct.unpack_from("<2i", d, 204)
    for i in range(nb):
        nm, _, mi = struct.unpack_from("<3i", d, ob + 76 * i + 64)
        out.append([sum(struct.unpack_from("<i", d, struct.unpack_from("<2i", d, mi + 112 * k + 72)[1] + 20 * j)[0] for j in range(struct.unpack_from("<i", d, mi + 112 * k + 72)[0])) for k in range(nm)])
    ns, os_ = struct.unpack_from("<2i", d, 164)
    return out, [np.array(struct.unpack_from("<6f", d, os_ + 176 * i + 96)) for i in range(ns)]


lib, E = {}, []
for e in b.ents:
    f = B / e.get("model", "")
    if e.get("model", "").endswith(".mdl") and "origin" in e and f.exists():
        if f not in lib:
            lib[f] = model(f)
        t, box = lib[f]
        o, k = np.array([float(v) for v in e["origin"].split()]), int(e.get("body", 0))
        E.append((f.name, sum(q[k % len(q)] for q in t), np.tile(o, 2) + box[int(e.get("sequence", 0)) % len(box)], b.leaf(o)))
        if b.leaves[E[-1][3]][0] == -2:
            print("origin inside something:", f.name, o)
size, tex = sum(f.stat().st_size for f in lib), sum(struct.unpack_from("<i", f.read_bytes(), 180)[0] for f in lib)
print(f"{len(E)} models in {len(lib)} files, {size / 1e6:.0f} MB, {tex} pictures")


def pvs(p):
    at, leaf, n, out = b.leaves[b.leaf(p)][1], 1, b.models[0][13], set()
    if at < 0:
        return set(range(n + 1))
    while leaf <= n:
        v = b.vis[at]
        at += 1
        if v == 0:
            leaf += 8 * b.vis[at]
            at += 1
            continue
        out |= {leaf + k for k in range(8) if v >> k & 1}
        leaf += 8
    return out


def view(S, p, yaw):
    a = np.radians(yaw)
    f, r, u = np.array((np.cos(a), np.sin(a), 0)), np.array((np.sin(a), -np.cos(a), 0)), np.array((0, 0, 1.))
    out = []
    for i in S:
        q = E[i][2]
        c = np.array([(q[x], q[y], q[z]) for x in (0, 3) for y in (1, 4) for z in (2, 5)]) - p
        if all((c @ n).max() > 0 for n in (f + r, f - r, f * .75 + u, f * .75 - u)):
            out.append(i)
    return out


meta = json.loads((B / "meta.json").read_text())
spots = {a.split("=")[0]: tuple(float(v) for v in a.split("=")[1].split(",")) for a in sys.argv[2:]}
if not spots:
    spots = {k: (v[0], v[1], v[2] + 64) for k, v in {**meta["starts"], **meta["places"]}.items()}
print(f"{'spot':14}{'yaw':>4}{'triangles':>10}{'models':>7}{'world':>7}{'est. ms':>8}{'fps':>5}")
for n, p in spots.items():
    s = pvs(p)
    S = [i for i in range(len(E)) if E[i][3] in s]
    t, yaw, V = max(((sum(E[i][1] for i in v), y, v) for y in range(0, 360, 20) for v in [view(S, np.array(p, float), y)]), key=lambda q: q[0])
    w = b.drawn(p)
    if "LIST" in __import__("os").environ:
        print("   ", n, sorted(((E[i][1], E[i][0]) for i in V), reverse=True)[:9])
    ms = 1.9 + w * .8 * 3.6 / 1000 + t * .21 / 1000
    print(f"{n:14}{yaw:4}{t:10}{len(V):7}{w:7}{ms:8.1f}{1000 / ms:5.0f}")
