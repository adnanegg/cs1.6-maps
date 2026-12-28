"""Sides of visible blocks that carry no picture although one can see them: python3 maplib/lab/blank.py <map> [its build folder with the .map] [the .bsp]
A block with a side "NULL" is seen through from there: steps seem to float, a wall has no back. Every such side is sampled just outside it; a spot in the open air of the map that no other visible block covers counts.
Prints them by picture and place, the largest first. Unseen collision blocks (all sides NULL) are not asked."""
import json, re, sys, pathlib
import numpy as np
LAB = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent))
from bspcheck import Bsp  # noqa: E402
name = sys.argv[1]
B = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else LAB.parents[1] / name / "build"
b = Bsp(pathlib.Path(sys.argv[3]) if len(sys.argv) > 3 else B / f"{name}.bsp")
TOOL = {"NULL", "CLIP", "AAATRIGGER", "SKIP", "ORIGIN", "HINT", "sky", "SKY", "SOLIDHINT", "BEVEL", "BEVELHINT", "SPLITFACE", "NOCLIP"}
FACE = re.compile(r"^\( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) (\S+) ", re.M)
E, text = [], (B / f"{name}.map").read_text()
for e in re.split(r"\n(?=\{\n\")", "\n" + text):
    c = re.search(r'"classname" "([^"]*)"', e)
    for t in re.findall(r"\{\n(\([^{}]*)\}", re.sub(r'^"[^\n]*\n', "", e, flags=re.M)):
        f = FACE.findall(t)
        if not f or all(q[9] in TOOL for q in f) or (c and c[1].startswith(("trigger", "func_ladder", "func_buy", "func_bomb"))):
            continue
        p = np.array([q[:9] for q in f], float).reshape(-1, 3, 3)
        n = np.cross(p[:, 2] - p[:, 1], p[:, 0] - p[:, 1])
        n /= np.linalg.norm(n, axis=1)[:, None]
        d = (n * p[:, 0]).sum(1)
        s = np.where(n @ p.reshape(-1, 3).mean(0) > d, -1, 1)
        E.append((np.column_stack([n * s[:, None], d * s]), [q[9] for q in f], c[1] if c else "?", p))
K = max(len(q[0]) for q in E)
PL = np.array([np.vstack([q[0], np.tile((0, 0, 0, 1e9), (K - len(q[0]), 1))]) for q in E])


def pvs(l):
    at, leaf, n, r = b.leaves[l][1], 1, b.models[0][13], []
    if at < 0:
        return r
    while leaf <= n:
        v = b.vis[at]
        if v == 0:
            leaf += 8 * b.vis[at + 1]
            at += 2
            continue
        r += [leaf + k for k in range(8) if v >> k & 1]
        leaf += 8
        at += 1
    return r


# where people can be: the walk of bigcheck from the starts, thinned out

z = [tuple(map(float, e["origin"].split())) for e in b.ents if e["classname"].startswith("info_player")]
graph = b.routes(np.min(z, 0) - 9999, np.max(z, 0) + 9999, grid=32)
walk, todo = set(), []
for q in z:
    n = min(graph, key=lambda k: abs(k[0] - q[0]) + abs(k[1] - q[1]) + 3 * abs(k[2] - q[2]))
    todo.append(n)
while todo:
    n = todo.pop()
    if n not in walk:
        walk.add(n)
        todo += [k[0] if isinstance(k[0], tuple) else k for k in graph[n]]
eyes = {}
for n in walk:
    e = np.array((n[0], n[1], n[2] + 28.))
    eyes.setdefault((n[0] // 96, n[1] // 96, n[2] // 64), e)
eyes = list(eyes.values())
sees_ = [set(pvs(b.leaf(e))) for e in eyes]
EY = np.array(eyes)


def seen(q, n):
    """does anybody who walks about see this spot, from its open side?"""
    l = b.leaf(q)
    t = [i for i in np.flatnonzero(((q - EY) @ n) < -4) if l in sees_[i]]
    t.sort(key=lambda i: ((EY[i] - q) ** 2).sum())
    return next((EY[i] for i in t[:60] if not np.asarray(b.solid(np.linspace(q, EY[i], 60)[1:-1])).any()), None)


out = {}
for i, (P, tex, cls, pts) in enumerate(E):
    if "NULL" not in tex:
        continue
    main = max((t for t in tex if t not in TOOL), key=tex.count)
    lo, hi = pts.reshape(-1, 3).min(0) - 2, pts.reshape(-1, 3).max(0) + 2
    near = None
    for k, t in enumerate(tex):
        if t != "NULL":
            continue
        n, d = P[k, :3], P[k, 3]
        u = np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0))
        u /= np.linalg.norm(u)
        v = np.cross(n, u)
        c = pts.reshape(-1, 3)
        U, V = c @ u, c @ v
        m = min(24, max(3, int(max(np.ptp(U), np.ptp(V)) / 8)))
        g = np.stack(np.meshgrid(np.linspace(U.min(), U.max(), m + 2)[1:-1], np.linspace(V.min(), V.max(), m + 2)[1:-1]), -1).reshape(-1, 2)
        q = g[:, :1] * u + g[:, 1:] * v + n * d
        q = q[(q @ P[:, :3].T <= P[:, 3] + .05).all(1)]
        if not len(q):
            continue
        area = np.ptp(U) * np.ptp(V) * len(q) / m / m
        q = q + n * 1.5
        if near is None:
            nn = PL[:, :, :3]
            near = [j for j in np.flatnonzero(((np.where(nn > 0, lo, hi) * nn).sum(2) <= PL[:, :, 3]).all(1)) if j != i]
        cover = np.zeros(len(q), bool)
        for j in near:
            cover |= (q @ PL[j, :, :3].T <= PL[j, :, 3] + .3).all(1)
        free = ~cover
        if free.any():
            free[free] = ~np.asarray(b.solid(q[free] + n * 2.5))                       # not in the open air: in rock or outside the map
        a = area * free.mean()
        if a > 60:
            F_ = q[free] + n * 1.5
            eye = next((e for f in F_[:: max(1, len(F_) // 5)] if (e := seen(f, n)) is not None), None)
            if eye is None:
                continue
            c = q[free].mean(0)
            side = "bottom" if n[2] < -.7 else "top" if n[2] > .7 else "side"
            out.setdefault((main, side, cls), []).append((round(a), [round(x) for x in c], [round(x) for x in eye]))
tot = sum(a for l in out.values() for a, *_ in l)
print(f"{name}: {sum(map(len, out.values()))} blank sides in sight, {tot / 4096:.0f} squares of 64")
for (t, side, cls), l in sorted(out.items(), key=lambda q: -sum(a for a, *_ in q[1])):
    l.sort(reverse=True)
    print(f"   {t} {side} {cls if cls != 'worldspawn' else ''} x{len(l)}, {sum(a for a, *_ in l) / 4096:.1f} squares: " + ", ".join(f"{a} at {c} from {e}" for a, c, e in l[:3]))
