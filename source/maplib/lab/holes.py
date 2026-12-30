"""holes.py <map> [eyes per area] [how many to print] [picture.jpg]: looks for holes one can see through. From every place where a player can stand, sight lines go out in all directions;
what they hit has to be drawn: a face there (kind "bare": there is none), in a part of the map that the visibility table sends to that place (kind "cut": lod.py took it out).
What models or moving blocks cover is no hole. Prints every spot worth a look with a camera for shots.sh; one that is right goes into <map>/looked.txt (hole bare x y z why)."""
import ctypes, json, math, struct, subprocess, sys
import numpy as np
from world import ROOT, Bsp, areas, explained, height, same


def covers(name, raw, L):
    """Everything that can cover something: (middle, radius, mesh, turn, place); models where they stand, and blocks that are things of their own."""
    out = []
    p = ROOT / name / "build" / "placed.npz"
    if p.exists():
        z = np.load(p)
        M = {}
        for k, x, y, zz, yaw in json.loads(str(z["what"])):
            if k not in M:
                T = z[f"m_{k}"].reshape(-1, 3, 3).astype(np.float32)
                lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
                M[k] = T, (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
            T, mid, r = M[k]
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            R = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))
            out.append((mid @ R + (x, y, zz), r, T, R, np.array((x, y, zz))))
    g = lambda i, t, w=1: np.frombuffer(raw, t, L[i][1] // np.dtype(t).itemsize, L[i][0]).reshape(-1, w)  # noqa: E731
    F, SE, ED, VE, MO = g(7, np.dtype([("p", "<u2"), ("s", "<u2"), ("e", "<i4"), ("k", "<u2"), ("t", "<u2"), ("l", "<i4", 2)]))[:, 0], g(13, "<i4")[:, 0], g(12, "<u2", 2), g(3, "<f4", 3), g(14, np.dtype([("b", "<f4", 9), ("h", "<i4", 5), ("f", "<i4", 2)]))[:, 0]
    for m in MO[1:]:
        q = []
        for f in F[m["f"][0]:m["f"][0] + m["f"][1]]:
            v = np.array([VE[ED[e, 0] if e >= 0 else ED[-e, 1]] for e in SE[f["e"]:f["e"] + f["k"]]])
            q.append(np.stack([np.repeat(v[:1], len(v) - 2, 0), v[1:-1], v[2:]], 1))
        if q:
            T = np.concatenate(q)
            lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0)
            out.append(((lo + hi) / 2 + m["b"][6:9], np.linalg.norm(hi - lo) / 2, T, np.eye(3), m["b"][6:9]))
    return out


def covered(E, P, C, beyond=50):
    """does something stand between eye and hit, or right behind it"""
    out = np.zeros(len(E), bool)
    if not C:
        return out
    mid, rad = np.array([c[0] for c in C]), np.array([c[1] for c in C])
    for i, (e, p) in enumerate(zip(E, P)):
        d = (p - e) * (1 + beyond / np.linalg.norm(p - e))
        t = np.clip(((mid - e) @ d) / (d @ d), 0, 1)
        for k in np.flatnonzero(np.linalg.norm(e + t[:, None] * d - mid, axis=1) < rad + 2):
            _, _, T, R, o = C[k]
            e_, d_ = (e - o) @ R.T, d @ R.T
            a, b, c = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
            h = np.cross(d_, c)
            det = (b * h).sum(1)
            det = np.where(abs(det) < 1e-6, np.nan, det)
            s = e_ - a
            u, w = (s * h).sum(1) / det, np.cross(s, b)
            v, r = (w @ d_) / det, (c * w).sum(1) / det
            if ((u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (r > 0) & (r <= 1)).any():
                out[i] = True
                break
    return out


def find(name, per=6, rays=500, seed=1):
    B = ROOT / name / "build"
    lib = B.parents[1] / "tools" / "engine" / "holes.so"
    src = ROOT / "maplib" / "holes.c"
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-shared", "-fPIC", str(src), "-o", str(lib), "-lm", "-lpthread"], check=True)
    raw = (B / f"{name}.bsp").read_bytes()
    L = [struct.unpack_from("<2i", raw, 4 + 8 * i) for i in range(15)]
    bsp, rnd = Bsp(B / f"{name}.bsp"), np.random.default_rng(seed)
    E = []
    for a in areas(B / f"{name}.nav").values():
        (x0, y0, _), (x1, y1, _) = a[:2]
        k = max(per, int(per * (x1 - x0) * (y1 - y0) / 20000))
        for x, y in zip(rnd.uniform(x0, x1, k), rnd.uniform(y0, y1, k)):
            E.append((x, y, height(a, x, y) + rnd.choice((30, 53, 53, 96))))
    E = np.array(E, np.float32)
    mid = E - (0, 0, 17)
    low = E - (0, 0, 12)
    E = E[~bsp.solid(E) & (~bsp.solid(mid, 1) | ~bsp.solid(low, 3))]
    if len(E) > 16000:
        E = E[rnd.permutation(len(E))[:16000]]
    E = np.ascontiguousarray(E)
    lump = lambda i: ctypes.create_string_buffer(raw[L[i][0]:sum(L[i])] + bytes(8))  # noqa: E731
    keep = [lump(i) for i in (1, 5, 10, 7, 11, 13, 12, 3, 4)]
    nl = struct.unpack_from("<i", raw, L[14][0] + 52)[0]
    O = np.zeros((len(E) * rays, 8), np.float32)
    P = lambda a: a.ctypes.data_as(ctypes.c_void_p)  # noqa: E731
    ctypes.CDLL(str(lib)).holes(*keep, nl, L[7][1] // 20, int(bsp.head[0]), P(E), len(E), rays, seed, P(O))
    H = O[O[:, 0] > 0].copy()
    del O
    spots = {}                                                              # kind, 128 units of the map, direction the wall looks in
    for i, k in enumerate(zip(H[:, 0].astype(int), *(H[:, 1:4] // 128).astype(int).T, *H[:, 5:8].round().astype(int).T)):
        spots.setdefault(k, []).append(i)
    C, out = covers(name, raw, L), []
    for v in spots.values():
        if len(v) < 3:
            continue
        k = np.array(v)[np.linspace(0, len(v) - 1, min(len(v), 12)).astype(int)]
        e = E[H[k, 4].astype(int)]
        ok = ~covered(e, H[k, 1:4], C)
        if ok.sum() > 1:
            out.append((len(v) * ok.mean(), H[k[ok]], e[ok]))
    return sorted(out, key=lambda q: -q[0]), len(E) * rays


if __name__ == "__main__":
    name = sys.argv[1]
    S, total = find(name, int(sys.argv[2]) if len(sys.argv) > 2 else 6)
    kind = lambda H: "bare" if H[0, 0] == 1 else "cut"  # noqa: E731
    known = [q for q in explained(name) if q[0] == "hole"]
    big = [q for q in S if q[0] / total * 1e6 > 7 and not any(k == kind(q[1]) and same(p, np.median(q[1][:, 1:4], 0), 100) for _, k, p in known)]
    cams = []
    for n, H, E in big if len(sys.argv) < 4 else S[:int(sys.argv[3])]:
        i = int(np.argmin(abs(np.linalg.norm(H[:, 1:4] - E, axis=1) - 200)))
        h, e, c = H[i], E[i], np.median(H[:, 1:4], 0)
        d = h[1:4] - e
        cams.append(f"{e[0]:.0f} {e[1]:.0f} {e[2]:.0f} {-math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))):.1f} {math.degrees(math.atan2(d[1], d[0])) % 360:.1f}")
        print(f"hole {kind(H):4} {c[0]:.0f} {c[1]:.0f} {c[2]:.0f}   {n / total * 1e6:5.0f} of a million sight lines   camera {cams[-1]}")
    if len(sys.argv) > 4 and cams:                                          # a picture of each; the hole is in the middle
        import os
        subprocess.run([str(ROOT / "maplib/lab/shots.sh"), name, sys.argv[4], *cams], env={**os.environ, "FPS": "1000", "SIZE": "-width 480 -height 300"}, stdout=subprocess.DEVNULL)
    print(f"{name}: {len(big)} holes in walls that nobody has looked at, {len(known)} looked at before, {len(S) - len(big)} smaller than one notices")
    sys.exit(bool(big))
