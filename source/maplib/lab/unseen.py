"""unseen.py <map>: things that stand in the map but are not drawn for a player who looks at them (one bumps into nothing). lod.py decides from which parts of the map a model is sent;
here every thing of build/placed.npz is asked from the places round it where a player can stand and has a clear view of its outside."""
import json, math, struct, sys
import numpy as np
from world import ROOT, Bsp, areas, explained, same


def table(raw, L):
    """reads who sees whom: row(leaf) = set of leaves as bits"""
    leaf = np.frombuffer(raw, np.dtype([("c", "<i4"), ("v", "<i4"), ("b", "<6i2"), ("m", "<2u2"), ("a", "<4u1")]), L[10][1] // 28, L[10][0])
    n, vis, known = struct.unpack_from("<i", raw, L[14][0] + 52)[0], raw[L[4][0]:sum(L[4])], {}

    def row(i):
        at = int(leaf["v"][i])
        if at < 0:
            return np.ones(n + 1, bool)
        if at not in known:
            out, k = bytearray(), at
            while len(out) < (n + 7) // 8:
                if vis[k]:
                    out.append(vis[k])
                    k += 1
                else:
                    out += bytes(vis[k + 1])
                    k += 2
            known[at] = np.concatenate([[False], np.unpackbits(np.frombuffer(bytes(out[:(n + 7) // 8]), np.uint8), bitorder="little")[:n].astype(bool)])
        return known[at]
    return row


def leaves(b, P):
    n = np.full(len(P), b.head[0])
    live = np.flatnonzero(n >= 0)
    while len(live):
        q = b.nodes[n[live]]
        pl = b.planes[q["p"]]
        n[live] = np.where((pl["n"] * P[live]).sum(1) < pl["d"], q["c"][:, 1], q["c"][:, 0])
        live = live[n[live] >= 0]
    return -1 - n


def check(name, far=420):
    # near > 0: the simpler version of the same things, which takes over within this distance on some maps (w.lod_near)
    B = ROOT / name / "build"
    raw = (B / f"{name}.bsp").read_bytes()
    L = [struct.unpack_from("<2i", raw, 4 + 8 * i) for i in range(15)]
    b, row = Bsp(B / f"{name}.bsp"), table(raw, L)
    F = np.array([p for a in areas(B / f"{name}.nav").values() for p in spots(a)], float)
    E = np.concatenate([F + (0, 0, 60), F + (0, 0, 36)])
    E = E[~b.solid(E)]
    LE = leaves(b, E)
    plan, z = [q for q in json.loads((B / "lod.json").read_text()) if q["near"] < far], np.load(B / "placed.npz")
    P = [np.array(q["pts"], float) for q in plan]
    at = leaves(b, np.array([q["at"] for q in plan], float))
    whose = np.repeat(np.arange(len(P)), [len(p) for p in P])
    P, wide = np.concatenate(P), np.array([q["spread"] > 0 for q in plan])
    bad, asked = [], 0
    for k, x, y, zz, yaw in json.loads(str(z["what"])):
        T = z[f"m_{k}"].reshape(-1, 3)
        if not len(T):
            continue
        lo, hi = T.min(0), T.max(0)
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        G = np.stack(np.meshgrid(*[(lo[i] - 5, (lo[i] + hi[i]) / 2, hi[i] + 5) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
        G = G @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) + (x, y, zz)
        G = G[~b.solid(G)]
        Q = (P - (x, y, zz)) @ np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))        # its own test points lie 5 units outside its box, those of outdoor things inside; a breakable thing has none, it is a part of the map
        mine = set(at[whose[((Q > lo - 5.6) & (Q < hi + 5.6)).all(1) & (wide[whose] | ((Q < lo - 4.4) | (Q > hi + 4.4)).any(1))]].tolist())
        d = np.linalg.norm(E - (x, y, zz + (lo[2] + hi[2]) / 2), axis=1)
        near = np.flatnonzero((d < far + np.ptp(T, 0).max() / 2) & (abs(E[:, 2] - zz) < 260))
        if not len(near) or not len(G) or not mine:
            continue
        near = near[np.random.default_rng(1).permutation(len(near))[:60]]
        views = np.array([b.clear(E[e], G, 8).sum() for e in near])
        near = near[views >= max(3, len(G) // 4)]                             # looks at it, not past a corner of it
        if len(near) < 3:
            continue
        asked += 1
        blind = [e for e in near if not row(LE[e])[list(mine)].any()]
        if len(blind) > .15 * len(near):
            e = E[blind[int(np.argmin(np.linalg.norm(E[blind] - (x, y, zz), axis=1) < 90))]]
            bad.append((len(blind) / len(near), k, x, y, zz, f"{e[0]:.0f} {e[1]:.0f} {e[2]:.0f} {math.degrees(math.atan2(e[2] - zz - (lo[2] + hi[2]) / 2, math.hypot(e[0] - x, e[1] - y))):.0f} {math.degrees(math.atan2(y - e[1], x - e[0])) % 360:.0f}"))
    return sorted(bad, reverse=True), asked


def spots(a):
    (x0, y0, _), (x1, y1, _) = a[:2]
    from world import height
    return [(x, y, height(a, x, y)) for x in np.linspace(x0, x1, 2 + int((x1 - x0) // 90))[:-1] + 1 for y in np.linspace(y0, y1, 2 + int((y1 - y0) // 90))[:-1] + 1]


if __name__ == "__main__":
    bad, n = check(sys.argv[1])
    known = [q for q in explained(sys.argv[1]) if q[0] == "unseen"]
    bad = [q for q in bad if not any(same(k[2], q[2:5], 12) and k[1] == q[1] for k in known)]
    for share, k, x, y, z, cam in bad:
        print(f"{share:4.0%} of the places that look at it do not get  {k:14} {x:.0f} {y:.0f} {z:.0f}   camera {cam}")
    print(f"{sys.argv[1]}: {len(bad)} of {n} things are not drawn where one looks at them, {len(known)} looked at before")
    sys.exit(bool(bad))
