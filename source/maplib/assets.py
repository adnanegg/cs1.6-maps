"""assets.py: photo textures and scanned models from Poly Haven (https://polyhaven.com, all CC0), kept in assets/ so that a build works without network."""
import io
import json
import math
import urllib.request
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

STORE = Path(__file__).resolve().parent.parent / "assets"


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-build"}), timeout=60) as f:
        return f.read()


def _files(name):
    p = STORE / name / "files.json"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(_get(f"https://api.polyhaven.com/files/{name}"))
    return json.loads(p.read_text())


def _keep(name, rel, url):
    p = STORE / name / rel
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(_get(url))
    return p


def photo(name):
    """The colour picture of a texture, 1024 x 1024."""
    p = STORE / name / "color.jpg"
    if not p.exists():
        f = _files(name)
        k = next(k for k in ("Diffuse", "diffuse", "Color", "color", "col_1", "col_01") if k in f)
        _keep(name, "color.jpg", f[k]["1k"]["jpg"]["url"])
    return Image.open(p).convert("RGB")


def gltf(name):
    """Path of a model in glTF form with its 1k pictures."""
    if name.startswith("sk_"):                                               # from Sketchfab, put there by lab/sketchfab.py
        return STORE / name / "scene.gltf"
    f = _files(name)["gltf"]["1k"]["gltf"]
    for rel, q in f["include"].items():
        if "nor_gl" not in rel and "_arm" not in rel and "_rough" not in rel and "_metal" not in rel:
            _keep(name, rel, q["url"])
    return _keep(name, f"{name}.gltf", f["url"])


def load(name):
    """[(points, normals, uv, triangles, picture)] of a scanned model, z up, in metres. The picture is RGBA; its rows run downwards."""
    p = gltf(name)
    g = json.loads(p.read_text())
    bins = [(p.parent / b["uri"]).read_bytes() for b in g["buffers"]]
    pics = {}

    def acc(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        t = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
        k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
        step, off = v.get("byteStride", 0), v.get("byteOffset", 0) + a.get("byteOffset", 0)
        size = np.dtype(t).itemsize * k
        if step and step != size:
            raw = np.frombuffer(bins[v["buffer"]], np.uint8, count=step * (a["count"] - 1) + size, offset=off)
            idx = np.arange(a["count"])[:, None] * step + np.arange(size)
            return np.frombuffer(raw[idx].tobytes(), t).reshape(-1, k)
        return np.frombuffer(bins[v["buffer"]], t, count=a["count"] * k, offset=off).reshape(-1, k)

    def picture(m):
        if m not in pics:
            q = g["materials"][m] if m is not None else {}
            t = q.get("pbrMetallicRoughness", {}).get("baseColorTexture") or q.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness", {}).get("diffuseTexture")
            if t is None:
                im = Image.new("RGBA", (8, 8), tuple(int(255 * c) for c in q.get("pbrMetallicRoughness", {}).get("baseColorFactor", (.5, .5, .5, 1))[:3]) + (255,))
            else:
                f = p.parent / g["images"][g["textures"][t["index"]]["source"]]["uri"]
                im = Image.open(f).convert("RGBA")
                if q.get("alphaMode", "OPAQUE") == "OPAQUE":
                    im.putalpha(255)
            pics[m] = im
        return pics[m]
    out = []

    def walk(i, M):
        n = g["nodes"][i]
        T = np.eye(4)
        if "matrix" in n:
            T = np.array(n["matrix"], float).reshape(4, 4).T
        else:
            x, y, z, w = n.get("rotation", (0, 0, 0, 1))
            R = np.array(((1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)), (2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)), (2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y))))
            T[:3, :3], T[:3, 3] = R * np.array(n.get("scale", (1, 1, 1))), n.get("translation", (0, 0, 0))
        M = M @ T
        if "mesh" in n:
            for q in g["meshes"][n["mesh"]]["primitives"]:
                P = acc(q["attributes"]["POSITION"]).astype(float) @ M[:3, :3].T + M[:3, 3]
                N = acc(q["attributes"]["NORMAL"]).astype(float) @ np.linalg.inv(M[:3, :3])
                N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
                uv = acc(q["attributes"]["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in q["attributes"] else np.zeros((len(P), 2))          # plain colour, no picture
                I = acc(q["indices"]).reshape(-1, 3).astype(np.int64)
                up = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float)
                out.append((P @ up.T, N @ up.T, uv, I, picture(q.get("material")), n.get("name", "")))
        for c in n.get("children", ()):
            walk(c, M)
    for r in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    return out


# ------------------------------------------------------------------ pictures of plants
def _lib(name):
    import ctypes
    import subprocess
    src, so = Path(__file__).with_name(f"{name}.c"), STORE / f"{name}.so"
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime:
        STORE.mkdir(exist_ok=True)
        subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", so, src, "-lm", "-lpthread"], check=True)
    return ctypes.CDLL(str(so))


def masked(name, parts):
    """Give the pictures of a plant their transparency, which Poly Haven keeps in an extra file."""
    f = _files(name)
    keys = [k for k in f if "alpha" in k.lower() or "opacity" in k.lower()]
    out, seen = [], {}
    for P, N, uv, I, im, nm in parts:
        if keys:
            i = id(im)
            if i not in seen:
                k = keys[0] if len(keys) == 1 else min(keys, key=lambda k: -sum(w in nm.lower() for w in k.lower().split("_")))
                q = f[k]["1k"]
                a = Image.open(_keep(name, f"{k}.png", q["png" if "png" in q else "jpg"]["url"])).convert("L").resize(im.size)
                j = im.copy()
                j.putalpha(a)
                seen[i] = j
            im = seen[i]
        out.append((P, N, uv, I, im, nm))
    return out


def shot(parts, size=(256, 256), yaw=0.0, pitch=0.0, fit=1.0, light=(-.4, -.6, .75), amb=.62, over=4, keep=True):
    """Picture of the parts from the side (pitch 0) or from above (pitch 90), as RGBA. Returns (picture, width, height in metres)."""
    import ctypes
    from math import cos, radians, sin
    a, b = radians(yaw), radians(pitch)
    right = np.array((cos(a), sin(a), 0))
    fwd = np.array((-sin(a) * cos(b), cos(a) * cos(b), -sin(b)))
    up = np.cross(right, fwd)
    V = np.stack((right, up, fwd))
    Q = [q[0] @ V.T for q in parts]
    allp = np.concatenate(Q)
    lo, hi = allp.min(0), allp.max(0)
    w, h = size[0] * over, size[1] * over
    span = hi - lo
    sx, sy = w / span[0] * fit, h / span[1] * fit
    if keep:
        sx = sy = min(sx, sy)
    out, zb = np.zeros((h, w, 4), np.uint8), np.full((h, w), 1e9, np.float32)
    sun = np.array(light) / np.linalg.norm(light)
    L = _lib("draw")
    p_ = lambda t: t.ctypes.data_as(ctypes.c_void_p)  # noqa: E731
    for (P, N, uv, I, im, _), q in zip(parts, Q):
        S = np.stack((w / 2 + (q[:, 0] - (lo[0] + hi[0]) / 2) * sx, h / 2 - (q[:, 1] - (lo[1] + hi[1]) / 2) * sy, q[:, 2]), 1).astype(np.float32)
        lit = (amb + (1.12 - amb) * np.abs(N @ sun) ** .8).astype(np.float32)
        tex = np.ascontiguousarray(np.array(im.convert("RGBA")))
        tri = np.ascontiguousarray(I.astype(np.int32))
        L.draw(p_(S), p_(np.ascontiguousarray(uv.astype(np.float32))), p_(lit), p_(tri), len(tri), p_(tex), tex.shape[1], tex.shape[0], p_(out), p_(zb), w, h)
    q = out.reshape(size[1], over, size[0], over, 4).astype(float)
    al = q[..., 3:].mean((1, 3))
    rgb = q[..., :3].sum((1, 3)) / np.maximum(q[..., 3:].sum((1, 3)) / 255, 1)
    pic = np.concatenate((rgb, np.where(al > 90, 255, 0)), 2).clip(0, 255).astype(np.uint8)
    return Image.fromarray(pic, "RGBA"), w / sx, h / sy


# ------------------------------------------------------------------ scanned things as game models
def slim(P, uv, I, n):
    """Fewer triangles. The picture's seams stay shut because points are first joined by place; uv is looked up afterwards on the old surface."""
    import fast_simplification as fs
    from scipy.spatial import cKDTree
    key, first, back = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True)
    J = back.reshape(-1)[I]
    J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]
    if n >= len(J):
        return P, uv, I, None
    Q, T = fs.simplify(key.astype(np.float32), J.astype(np.int32), target_count=int(n), agg=8)
    c = Q[T].mean(1)                                                          # every new triangle takes its picture from the old one nearest to its middle
    old = P[I].mean(1)
    on = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    on /= np.maximum(np.linalg.norm(on, axis=1, keepdims=True), 1e-12)
    nn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
    size = np.ptp(P, axis=0).max()
    _, near = cKDTree(np.concatenate((old, on * size * .05), 1)).query(np.concatenate((c, nn * size * .05), 1), k=1)
    return Q.astype(float), None, T, (near, P, uv, I)


def bake(parts, n, size=256, grow=1.0, centre=True, light=1.0, sat=1.0, onto=None):
    """One low model with one new picture: [(points, normals, uv, triangles, RGB picture)], colours taken from the scan by looking them up on the old surface."""
    from scipy.spatial import cKDTree
    total = sum(len(q[3]) for q in parts)
    Q, T, src_p, src_c, src_n = [], [], [], [], []
    base = 0
    for P, N, uv, I, im, _ in parts:
        if onto is None:
            q, _, t, _ = slim(P, uv, I, max(8, n * len(I) / total))
            Q.append(q), T.append(t + base)
            base += len(q)
        k = np.random.default_rng(1)
        m = max(40000, 160000 * len(I) // total)
        a = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1)
        f = k.choice(len(I), m, p=a / a.sum())
        u, v = k.random(m), k.random(m)
        u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
        w = np.stack((1 - u - v, u, v), 1)[..., None]
        src_p.append((P[I[f]] * w).sum(1)), src_n.append((N[I[f]] * w).sum(1))
        t_ = (uv[I[f]] * w).sum(1) % 1
        px = np.array(im.convert("RGB"))
        src_c.append(px[(t_[:, 1] * px.shape[0]).astype(int) % px.shape[0], (t_[:, 0] * px.shape[1]).astype(int) % px.shape[1]])
    if onto is not None:
        Q, T = [onto[0]], [onto[1]]
    Q, T, sp, sc, sn = map(np.concatenate, (Q, T, src_p, src_c, src_n))
    fn = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
    area = np.linalg.norm(fn, axis=1)
    T, fn, area = T[area > 1e-12], fn[area > 1e-12], area[area > 1e-12]
    span = np.ptp(Q, axis=0).max()
    tree = cKDTree(np.concatenate((sp, sn * span * .03), 1))
    # smooth normals, split where the edge is sharp
    unit = fn / area[:, None]
    by = [[] for _ in range(len(Q))]
    for i, t in enumerate(T):
        for v in t:
            by[v].append(i)
    CN = np.zeros((len(T), 3, 3))
    for i, t in enumerate(T):
        for k_, v in enumerate(t):
            q = [j for j in by[v] if unit[j] @ unit[i] > .55]
            s = (unit[q] * area[q, None]).sum(0)
            CN[i, k_] = s / max(np.linalg.norm(s), 1e-9)
    uv, W, Hh = charts(Q, T, unit, size)
    pic = np.zeros((Hh, W, 3))
    have = np.zeros((Hh, W), bool)
    pts, nrm, at = [], [], []
    for i, t in enumerate(T):                                                  # colour every pixel of the new picture
        p = uv[i] * (W, Hh)
        x0, y0 = np.floor(p.min(0) - 1).astype(int)
        x1, y1 = np.ceil(p.max(0) + 1).astype(int)
        gx, gy = np.meshgrid(np.arange(max(0, x0), min(W, x1 + 1)), np.arange(max(0, y0), min(Hh, y1 + 1)))
        g = np.stack((gx.ravel() + .5, gy.ravel() + .5), 1)
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-9 or not len(g):
            continue
        b = ((g[:, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (g[:, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])) / d
        c = ((p[1, 0] - p[0, 0]) * (g[:, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (g[:, 0] - p[0, 0])) / d
        ok = (b > -.02) & (c > -.02) & (b + c < 1.02)
        w = np.stack((1 - b - c, b, c), 1)[ok]
        pts.append(w @ Q[t]), nrm.append(w @ CN[i]), at.append(g[ok].astype(int))
    pts, nrm, at = map(np.concatenate, (pts, nrm, at))
    _, j = tree.query(np.concatenate((pts, nrm * span * .03), 1), k=3)
    pic[at[:, 1], at[:, 0]] = sc[j].mean(1)
    have[at[:, 1], at[:, 0]] = True
    from scipy import ndimage
    idx = ndimage.distance_transform_edt(~have, return_distances=False, return_indices=True)
    pic = pic[idx[0], idx[1]]
    g = pic.mean(2, keepdims=True)
    pic = ((g + (pic - g) * sat) * light).clip(0, 255)
    lo, hi = Q.min(0), Q.max(0)
    if centre:
        Q = Q - ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])
    return Q * grow, CN, uv, T, Image.fromarray(pic.astype(np.uint8))


def charts(Q, T, unit, size):
    """Lay the triangles flat: neighbours that look the same way share a chart, charts are packed on shelves."""
    edges = {}
    for i, t in enumerate(T):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edges.setdefault(tuple(sorted((t[a], t[b]))), []).append(i)
    nb = [[] for _ in T]
    for e in edges.values():
        for a in e:
            nb[a] += [b for b in e if b != a]
    left, groups = set(range(len(T))), []
    area = np.linalg.norm(np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]), axis=1)
    for s in np.argsort(-area):
        if s not in left:
            continue
        left.discard(s)
        g, todo, n = [s], [s], unit[s]
        while todo:
            i = todo.pop()
            for j in nb[i]:
                if j in left and unit[j] @ n > .62:
                    left.discard(j), g.append(j), todo.append(j)
        groups.append((g, n))
    flat = []
    for g, n in groups:
        a = np.cross((0, 0, 1), n) if abs(n[2]) < .9 else np.array((1., 0, 0))
        a = a / np.linalg.norm(a)
        b = np.cross(n, a)
        p = np.stack((Q[T[g]] @ a, -(Q[T[g]] @ b)), -1)
        p -= p.reshape(-1, 2).min(0)
        flat.append([g, p, p.reshape(-1, 2).max(0)])
    flat.sort(key=lambda q: -q[2][1])

    def pack(k, W):
        x = y = row = 0
        out = []
        for g, p, s in flat:
            w, h = s * k + 2.5
            if w > W:
                return None
            if x + w > W:
                x, y, row = 0, y + row, 0
            out.append((x + 1.2, y + 1.2))
            x, row = x + w, max(row, h)
        return out, y + row
    lo, hi = 1e-3, 1e5
    for _ in range(50):
        k = math.sqrt(lo * hi)
        r = pack(k, size)
        if r and r[1] <= size:
            lo = k
        else:
            hi = k
    at, _ = pack(lo, size)
    uv = np.zeros((len(T), 3, 2))
    for (g, p, s), (x, y) in zip(flat, at):
        uv[g] = (p * lo + (x, y)) / size
    return uv, size, size


def drum(parts, sides=10):
    """Round low body for a scanned barrel: (points, triangles)."""
    P = np.concatenate([q[0] for q in parts])
    lo, hi = P.min(0), P.max(0)
    c, r = (lo + hi) / 2, (hi[0] - lo[0]) / 2
    zs = ((lo[2], .97), (lo[2] + (hi[2] - lo[2]) * .5, 1.0), (hi[2], .97))
    Q = [(c[0] + math.cos(a) * r * k, c[1] + math.sin(a) * r * k, z) for z, k in zs for a in np.arange(sides) * math.tau / sides]
    T = []
    for i in range(2):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            T += [(a, b, b + sides), (a, b + sides, a + sides)]
    T += [(2 * sides, 2 * sides + j, 2 * sides + j + 1) for j in range(1, sides - 1)]
    return np.array(Q), np.array(T)


def clump(parts, n, cells=36):
    """Rough body for a scan of many loose pieces, which `slim` cannot reduce: points in one cell of a grid become one point, faces that vanish go, the rest is slimmed."""
    P, T, base = [], [], 0
    for q in parts:
        P.append(q[0]), T.append(q[3] + base)
        base += len(q[0])
    P, T = np.concatenate(P), np.concatenate(T)
    step = np.ptp(P, axis=0).max() / cells
    _, to = np.unique(np.floor((P - P.min(0)) / step).astype(int), axis=0, return_inverse=True)
    to = to.reshape(-1)
    Q = np.stack([np.bincount(to, P[:, k]) / np.bincount(to) for k in range(3)], 1)
    T = to[T]
    T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]
    T = T[np.unique(np.sort(T, 1), axis=0, return_index=True)[1]]
    q, _, t, _ = slim(Q, np.zeros((len(Q), 2)), T, n)
    return q, t


def turned(parts, sides=14, rings=10, share=92):
    """Round body that follows the outline of a scan standing upright (a capsule, a rocket): share = how far out, in percent of what lies at that height."""
    P = np.concatenate([q[0] for q in parts])
    lo, hi = P.min(0), P.max(0)
    c, zs = (lo + hi) / 2, np.linspace(lo[2], hi[2], rings)
    r = np.hypot(*(P[:, :2] - c[:2]).T)
    R = [np.percentile(r[k], share) if (k := np.abs(P[:, 2] - z) < (hi[2] - lo[2]) / rings * .6).any() else 0 for z in zs]
    Q = [(c[0] + math.cos(a) * q, c[1] + math.sin(a) * q, z) for z, q in zip(zs, R) for a in np.arange(sides) * math.tau / sides]
    T = [t for i in range(rings - 1) for j in range(sides) for a, b in ((i * sides + j, i * sides + (j + 1) % sides),) for t in ((a, b, b + sides), (a, b + sides, a + sides))]
    e = (rings - 1) * sides
    T += [(e, e + j, e + j + 1) for j in range(1, sides - 1)] + [(0, j + 1, j) for j in range(1, sides - 1)]
    return np.array(Q), np.array(T)


def chest(parts, trim=0.0):
    """Plain box around a scan, for crates and cupboards: (points, triangles)."""
    P = np.concatenate([q[0] for q in parts])
    lo, hi = np.percentile(P, trim, axis=0), np.percentile(P, 100 - trim, axis=0)
    Q = np.array([[(lo, hi)[(i >> k) & 1][k] for k in range(3)] for i in range(8)])
    F = ((0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6), (4, 5, 7, 6), (1, 0, 2, 3))
    return Q, np.array([t for a, b, c, d in F for t in ((a, b, c), (a, c, d))])


def thing(name, n, units, size=256, pick=None, turn=0, light=1.0, sat=1.0, tag=None, squash=(1, 1, 1), body=None):
    """Mesh for the game: a scan with about n triangles, `units` long on its longest side. body: name of another way to make the shape and its settings: ("clump", 36), ("turned", 14, 10, 92). Kept in assets/, because baking takes a while."""
    import pickle
    from mdl import Mesh
    key = STORE / "baked" / f"{name}_{pick}_{n}_{size}{'_'.join(map(str, body or ()))}.pkl"
    if key.exists():
        Q, CN, uv, T, im = pickle.loads(key.read_bytes())
    else:
        parts = load(name)
        if pick is not None:
            parts = [q for q in parts if pick in q[5]] if isinstance(pick, str) else [parts[pick]]
        Q, CN, uv, T, im = bake(parts, n, size, onto=clump(parts, n, *body[1:]) if body and body[0] == "clump" else turned(parts, *body[1:]) if body else chest(parts, 1.5) if n == 0 else drum(parts, -n) if n < 0 else None)
        full = np.ptp(np.concatenate([q[0] for q in parts]), axis=0)
        left = np.ptp(Q, axis=0) / np.maximum(full, 1e-9)
        if n > 0 and left.min() < .85:                                       # the simplifier ate a wall or a roof: ask for more triangles, or pick= one part
            print(f"WARNING: {name} pick={pick} fell apart at {n} triangles, {left.min():.0%} of its size is left")
        key.parent.mkdir(exist_ok=True)
        key.write_bytes(pickle.dumps((Q, CN, uv, T, im)))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    R = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))
    k = units / np.ptp(Q, axis=0).max()
    m = Mesh()
    if light != 1 or sat != 1:
        a = np.array(im).astype(float)
        g = a.mean(2, keepdims=True)
        im = Image.fromarray(((g + (a - g) * sat) * light).clip(0, 255).astype(np.uint8))
    skin = m.skin(tag or f"{name[:18]}_{pick or ''}{n}"[:30], im)
    Q = Q @ R.T * k * np.array(squash)
    CN = CN @ R.T
    for t, nn, w in zip(T, CN, uv):
        m.strip(skin, [(Q[t[i]], nn[i], w[i][0], w[i][1]) for i in range(3)])
    return m


def fit(name, n, L=None, D=None, H=None, turn=180, at=(0, 0, 0), **kv):
    """A scan pulled to a given width, depth and height (None keeps the proportion), corner at `at`, its front towards +y."""
    m = thing(name, n, 1.0, turn=turn, **kv)
    P = np.array([c[0] for v in m.strips.values() for s in v for c in s])
    lo, size = P.min(0), np.ptp(P, axis=0)
    k = [v / q if v else None for v, q in zip((L, D, H), size)]
    known = [v for v in k if v]
    k = np.array([v or sum(known) / len(known) for v in k])
    for v in m.strips.values():
        for s in v:
            s[:] = [(tuple((np.array(c[0]) - lo) * k + at), *c[1:]) for c in s]
    return m


def join(*meshes):
    """Several scans as one model."""
    from mdl import Mesh
    m = Mesh()
    for q in meshes:
        for k, im in q.skins.items():
            m.skin(k, im)
        for k, v in q.strips.items():
            m.strips.setdefault(k, []).extend(v)
    return m


def parts(m):
    """A finished Mesh in the form that shot() draws."""
    out = []
    for k, S in m.strips.items():
        P, N, U, I = [], [], [], []
        for s in S:
            b = len(P)
            for c in s:
                P.append(c[0]), N.append(c[1]), U.append(c[2:4])
            I += [(b + i, b + i + 1, b + i + 2) for i in range(len(s) - 2)]
        if I:
            out.append((np.array(P, float), np.array(N, float), np.clip(np.array(U, float), 0, .999), np.array(I), m.skins[k], k))
    return out


def picture(m, name, size=(128, 128), light=1.0):
    """The same tree as two crossed photographs of itself: 8 triangles for the far side of the valley."""
    from mdl import Mesh
    out = Mesh()
    P = np.concatenate([q[0] for q in parts(m)])
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2
    im = shot(parts(m), size, 0, 0, keep=False, light=(-.3, -.3, .9), amb=.55, over=3)[0]
    a = np.array(im).astype(float)
    a[..., :3] = (a[..., :3] * light).clip(0, 255)
    out.skin(name, Image.fromarray(a.astype(np.uint8), "RGBA"))              # one picture for both cards: every sector file carries its own copy
    half, up = (hi - lo) / 2, (0, 0, (hi[2] - lo[2]) / 2)
    out.card(name, c, (half[0], 0, 0), up, n=(0, 0, 1)), out.card(name, c, (0, half[1], 0), up, n=(0, 0, 1))
    return out


def outlines(P, I, lo, span, n=112):
    """Shape from the side, the front and above, as three pictures of yes and no."""
    out = []
    for a, b in ((0, 2), (1, 2), (0, 1)):
        im = Image.new("1", (n, n))
        d = ImageDraw.Draw(im)
        q = (P[:, (a, b)] - (lo[a], lo[b])) / span * (n - 1)
        for t in I:
            d.polygon([tuple(q[k]) for k in t], fill=1)
        out.append(np.array(im))
    return np.array(out)


def lighter(m, keep=.94):
    """Points and triangles of a Mesh for afar. The mesh is taken apart: every loose part stays whole or goes whole (the smallest first), and only
    round parts lose triangles, as long as their outline stays. A simplifier that sees all parts at once eats hulls, table legs and shelves."""
    P, I, b = [], [], 0
    for q in parts(m):
        P.append(q[0]), I.append(q[3] + b)
        b += len(q[0])
    P, I = np.concatenate(P), np.concatenate(I)
    _, first, same = np.unique(P.round(2), axis=0, return_index=True, return_inverse=True)
    P, I = P[first], same.reshape(-1)[I]
    I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate((I[:, :2], I[:, 1:]))
    own = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(P), len(P))), False)[1][I[:, 0]]
    lo, span = P.min(0), max(np.ptp(P, axis=0).max(), 1e-6)
    pool = []
    for k in np.unique(own):
        J = I[own == k]
        used, J = np.unique(J, return_inverse=True)
        p, J = P[used], J.reshape(-1, 3)
        l0, s0 = p.min(0), max(np.ptp(p, axis=0).max(), 1e-6)
        want, best = outlines(p, J, l0, s0), (p, J)
        for share in (.15, .25, .4, .6) if len(J) > 16 else ():
            q, _, t, _ = slim(p, np.zeros((len(p), 2)), J, max(8, share * len(J)))
            if len(t) >= 4 and len(t) < len(J) and all((g & h).sum() >= (.86 if keep > .8 else .7) * (g | h).sum() for g, h in zip(outlines(q, t, l0, s0), want)):
                best = (q, t)
                break
        pool.append((*best, outlines(p, J, lo, span)))
    full = np.any([q[2] for q in pool], 0)
    pool.sort(key=lambda q: -q[2].sum())
    seen, Q, T, b = np.zeros_like(full), [], [], 0
    for q, t, o in pool:
        if all(a.sum() >= keep * f.sum() for a, f in zip(seen, full)):
            break
        if (o & ~seen).any():
            Q.append(q), T.append(t + b)
            b, seen = b + len(q), seen | o
    return np.concatenate(Q), np.concatenate(T)


def low(m, n, name, size=128, keep=.94):
    """A finished Mesh with fewer triangles and one picture, for seeing it from afar. Not for leaves. n: what it should cost; the outline comes first."""
    from mdl import Mesh
    Q, CN, uv, T, im = bake(parts(m), n, size, centre=False, onto=lighter(m, keep))
    out = Mesh()
    k = out.skin(name, im)
    for t, nn, w in zip(T, CN, uv):
        out.strip(k, [(Q[t[i]], nn[i], w[i][0], w[i][1]) for i in range(3)])
    return out
