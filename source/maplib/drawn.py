"""drawn.py: blocks that stay solid but are drawn as models.

A polygon of the world costs the engine as much as 15 triangles of a model. What is made of hundreds of small blocks (a ship's planking, a stepped bridge) is therefore built inside
    with w.drawn("galleon", inside=("holdwood",)):
        ...
Every block is still there for players, bullets and shadows, but carries no picture (NULL); the picture is a mesh in the map's own textures, cut into the jungle's sectors, with
the sun and the shadows of these blocks and of the houses painted into its corners.
inside: textures that are only seen in rooms: they get the even light of a room. keep: textures that stay in the world. floors: large faces to walk on stay in the world, with their
real shadows. Bullet holes do not show on what is drawn like this."""
import math
import numpy as np
from PIL import Image
from mdl import Mesh

BLANK = ("NULL", "CLIP", "SKIP", "HINT", "sky", "AAATRIGGER", "SOLIDHINT", "!", "{", "scroll")


class Tape:
    def __init__(self, layers, keep, floors):
        self.layers, self.keep, self.floors, self.faces, self.hulls = layers, keep, floors, [], []

    def note(self, faces):
        """faces = [(unit normal, points, texture, scale)] of one block; returns which of them the mesh takes over."""
        self.hulls.append((np.array([u for u, *_ in faces], float), np.array([np.dot(u, on[0]) for u, on, *_ in faces], float)))
        took = []
        for u, on, name, scale in faces:
            ok = not name.startswith(BLANK) and name not in self.keep and isinstance(scale, (int, float))
            if ok and self.floors and u[2] > .7:
                q = np.array(on, float)
                ok = np.prod(np.sort(np.ptp(q, axis=0))[1:]) < self.floors
            if ok:
                self.faces.append((np.array(u, float), np.array(on, float), name, scale, len(self.hulls) - 1))
            took.append(ok)
        return took


def ordered(u, P):
    """Corners of a convex face, counter-clockwise from outside, without those that lie on a straight side."""
    c = P.mean(0)
    a = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(u, a)
    P = P[np.argsort(np.arctan2((P - c) @ b, (P - c) @ a))]
    k = [i for i in range(len(P)) if np.linalg.norm(np.cross(P[i] - P[i - 1], P[(i + 1) % len(P)] - P[i])) > .5]
    return P[k]


def clip(P, axis, at, sign):
    """Part of the polygon (rows: x y z s t) where column axis is on one side of `at`."""
    out = []
    for i in range(len(P)):
        p, q = P[i - 1], P[i]
        a, b = sign * (p[axis] - at), sign * (q[axis] - at)
        if (a > 1e-6) != (b > 1e-6) and abs(a - b) > 1e-9:
            out.append(p + (q - p) * (a / (a - b)))
        if b > 1e-6:
            out.append(q)
    return np.array(out)


def pieces(u, P, k, size):
    """The face in pieces that each lie on one tile of the picture: [corners with s, t in tiles]"""
    if abs(u[2]) > .75:
        s, t = np.array((1, 0, 0.)), np.array((0, -1, 0.))
    else:
        h = math.hypot(u[0], u[1])
        s, t = np.array((-u[1] / h, u[0] / h, 0)), np.array((0, 0, -1.))
    Q = [np.column_stack([P, P @ s / (k * size[0]), P @ t / (k * size[1])])]
    for axis in (3, 4):
        new = []
        for q in Q:
            for i in range(math.floor(q[:, axis].min() + 1e-4), math.ceil(q[:, axis].max() - 1e-4)):
                c = clip(q, axis, i, 1)
                c = clip(c, axis, i + 1, -1) if len(c) > 2 else c
                if len(c) > 2:
                    c[:, axis] = np.clip(c[:, axis] - i, 0, 1)
                    new.append(c)
        Q = new
    return Q


def apart(F):
    """Where two faces lie in one plane and overlap, only the first keeps the place: both would flicker in the game."""
    from shapely.geometry import Polygon
    import shapely
    from town import merged, triangles
    out, planes = [], {}
    for u, P, tex, k in F:
        key = (*np.round(u * 50).astype(int), round(float(u @ P[0])))
        e = (1, 0, 0) if abs(u[2]) > .75 else (0, 0, 1)                                            # the same two axes for all faces of a plane
        a = np.cross(u, np.cross(e, u))
        a /= np.linalg.norm(a)
        b = np.cross(u, a)
        me = Polygon([(p @ a, p @ b) for p in P])
        rest = me
        for q in (q for d in (-1, 0, 1) for q in planes.get((*key[:3], key[3] + d), ())):
            if rest.intersects(q) and rest.intersection(q).area > 4:
                rest = rest.difference(q)
        planes.setdefault(key, []).append(me)
        if rest is me:
            out.append((u, P, tex, k))
            continue
        for g in getattr(rest, "geoms", [rest]):
            g = shapely.set_precision(g, .1) if g.geom_type == "Polygon" else g
            for g in getattr(g, "geoms", [g]):
                if g.geom_type != "Polygon" or g.area < 6:
                    continue
                parts = [list(t) for t in merged(triangles(shapely.Polygon(g.exterior)))] if not g.interiors else [list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms]
                for t in parts:
                    Q = np.array([x * a + y * b + u * (u @ P[0]) for x, y in t])
                    Q = ordered(u, Q)
                    if len(Q) > 2:
                        out.append((u, Q, tex, k))
    return out


def strips(q, axis, step):
    """The piece cut into strips of at most this width."""
    lo, hi = q[:, axis].min(), q[:, axis].max()
    n = max(1, math.ceil((hi - lo) / step - .3))
    out = [q]
    for i in range(1, n):
        rest = out.pop()
        at = lo + (hi - lo) * i / n
        out += [c for c in (clip(rest, axis, at, -1), clip(rest, axis, at, 1)) if len(c) > 2]
    return out


def within(p, hulls, slack=.3):
    """Which of the points lie inside one of the blocks."""
    out = np.zeros(len(p), bool)
    for N, D in hulls:
        rest = ~out
        if rest.any():
            out[rest] = (p[rest] @ N.T < D + slack).all(1)
    return out


def shaded(w, p, sun, hulls):
    """Share of the sun at each point: 0 where a block of the tape or a house stands between."""
    lit = np.ones(len(p))
    for N, D in hulls:
        a, b = p @ N.T - D, N @ sun                                                   # inside while a + t b < 0
        t0, t1 = np.full(len(p), .5), np.full(len(p), 1e9)
        for j in range(len(D)):
            if abs(b[j]) < 1e-9:
                t1[a[:, j] >= 0] = -1
            elif b[j] < 0:
                t0 = np.maximum(t0, -a[:, j] / b[j])
            else:
                t1 = np.minimum(t1, -a[:, j] / b[j])
        lit[t1 > t0 + .5] = 0
    if hasattr(w, "cells"):
        seen = {}
        for i in np.flatnonzero(lit):
            key = tuple(np.round(p[i] / 24).astype(int))
            if key not in seen:
                q, seen[key] = p[i] + sun * 6, 1.0
                for _ in range(90):
                    air = [r for r in w.heights(q[0], q[1])]
                    if any(q[2] >= r[1] - 1 and r[2].open for r in air):
                        break                                                           # out through the sky
                    if not any(r[0] - 1 <= q[2] <= r[1] for r in air):
                        seen[key] = 0.0
                        break
                    q = q + sun * 28
            lit[i] = seen[key]
    return lit


def finish(w, name, tape, inside, cell=440):
    from wild import HALF
    p_, y_ = math.radians(w.pitch), math.radians(w.angle)
    sun = -np.array((math.cos(p_) * math.cos(y_), math.cos(p_) * math.sin(y_), math.sin(p_)))
    # faces that lie against another block are not drawn
    F, probes, owner = [], [], []
    for u, P, tex, k in apart([(u, Q, tex, k) for u, P, tex, k, _ in tape.faces for Q in [ordered(u, P)] if len(Q) > 2]):
        c = P.mean(0)
        F.append((u, P, tex, k))
        E = np.concatenate([P, (P + np.roll(P, 1, 0)) / 2])                          # just inside every corner and side: of the front of a high step only the top edge is free
        r = np.linalg.norm(E - c, axis=1, keepdims=True)
        for q in (c, *(c + (E - c) * .55), *(c + (E - c) * np.maximum(.5, 1 - 2.5 / r))):
            probes.append(q + u * .8), owner.append(len(F) - 1)
    hidden = within(np.array(probes), tape.hulls, 0)
    for j, q in enumerate(probes):
        if not hidden[j] and hasattr(w, "cells") and not any(r[0] - 1 < q[2] < r[1] + 1 for r in w.heights(q[0], q[1])):
            hidden[j] = True
    probes, owner, roofed = np.array(probes), np.array(owner), np.zeros(len(F), bool)
    show = np.zeros(len(F), bool)
    np.logical_or.at(show, owner, ~hidden)
    if hasattr(w, "cells"):                                                            # under a ceiling: the light of the room
        for j in np.flatnonzero(~hidden):
            for r in w.heights(probes[j][0], probes[j][1]):
                if r[0] - 1 < probes[j][2] < r[1] + 1 and not r[2].open:
                    roofed[owner[j]] = True
    lamps = [(np.array(kv["origin"], float), kv["_light"]) for kv, _ in w.m.ents if kv["classname"] == "light" and "_light" in kv]
    chunks = {}
    for f, ok, r in zip(F, show, roofed):
        if ok:
            c = f[1].mean(0)
            chunks.setdefault((bool(r) or f[2] in inside, *((c[:2] + HALF) // cell).astype(int)), []).append(f)
    total = afar = 0
    for key, fs in sorted(chunks.items()):
        room = key[0]
        o = np.round(np.concatenate([f[1] for f in fs]).mean(0))
        o[2] = min(f[1][:, 2].min() for f in fs)
        tint = None
        near = [(p, l) for p, l in lamps if np.linalg.norm(p - o) < 700] if room else []
        if near:
            t = np.mean([l[:3] for p, l in sorted(near, key=lambda v: np.linalg.norm(v[0] - o))[:4]], 0)
            tint = np.round((t / t.max()) ** .6 * 8) / 8                                 # models get white light: the colour of the lamps goes into the picture

        def mesh(wide):
            """wide: how many tiles of the texture one picture holds. More tiles, fewer cuts, less detail: for afar."""
            q, todo, i = Mesh(), [], 0
            for u, P, tex, k in fs:
                img = w.tex[tex]
                skin = "W" + tex + ("" if tint is None else "".join(str(int(v * 8)) for v in tint)) + ("" if wide == 1 else "far")
                if skin not in q.skins:
                    img = img.convert("RGB")
                    img = img.resize(tuple(min(256, v) for v in img.size), 1) if wide == 1 else img.resize((256 // wide, 256 // wide), 1)
                    if wide > 1:
                        img = Image.fromarray(np.tile(np.asarray(img), (wide, wide, 1)))
                    q.skin(skin, img if tint is None else Image.fromarray(np.clip(np.asarray(img) * tint, 0, 255).astype(np.uint8)))
                cut_ = pieces(u, P, k * wide, w.m.sizes[tex])
                if room and wide == 1 and near:                                                # small pieces, or the pool of light under a lamp is lost
                    for axis in (3, 4):
                        cut_ = [c for q_ in cut_ for c in strips(q_, axis, 100 / (k * w.m.sizes[tex][axis - 3]))]
                todo += [(skin, u, c) for c in cut_]
            V = np.concatenate([c[:, :3] + (c[:, :3].mean(0) - c[:, :3]) * .04 + u * .7 for _, u, c in todo])
            N = np.concatenate([np.repeat(u[None], len(c), 0) for _, u, c in todo])
            face = np.clip(N @ sun, 0, 1)
            if room:
                b = .17 + .05 * (N[:, 2] + 1) / 2 + .05 * np.abs(N @ np.array((.8, .6, 0)))
                for p, l in near:
                    d = p - V
                    r = np.linalg.norm(d, axis=1)
                    b += .85 * l[3] / 150 * np.maximum(.12, (d * N).sum(1) / np.maximum(r, 1)) / (1 + (r / 75) ** 2)
                b = np.minimum(b, .85)
            else:
                lit = np.zeros(len(V))
                lit[face > .02] = shaded(w, V[face > .02], sun, tape.hulls)
                b = .20 + .14 * (N[:, 2] + 1) / 2 + lit * (.18 + .46 * face)
            q.lit, q.order = [], []
            for skin, u, c in todo:
                n = len(c)
                idx = [0] + [v for a, z in zip(range(1, n), range(n - 1, 0, -1)) for v in ((a, z) if a < z else (a,) if a == z else ())]     # one strip that zigzags over the convex face
                idx = idx[:n]
                q.strip(skin, [(c[j, :3] - o, u, c[j, 3], c[j, 4]) for j in idx])
                q.order.append((skin, 0))
                q.lit.append([float(b[i + j]) for j in idx])
                i += n
            return q
        q, far, eyes = mesh(1), mesh(2), [P.mean(0) + u * 7 for u, P, _, _ in fs]
        q.eyes = [tuple(e - o) for e in eyes[::max(1, len(eyes) // 60)]]
        n = f"drawn_{name}{'_in' if room else ''}_{key[1]}_{key[2]}"
        w.middle[n], w.simple[n] = far, mesh(4)
        w.model(n, q, *o, 0)
        total, afar = total + q.count(), afar + far.count()
    print(f"drawn {name}: {len(tape.faces)} faces of {len(tape.hulls)} blocks, {int(show.sum())} shown, {total} triangles ({afar} from afar) in {len(chunks)} pieces")
