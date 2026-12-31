"""Write GoldSrc studio models (.mdl, version 10) from plain Python: meshes, painted skins, simple bones and loops."""
import math
import struct
import numpy as np
from PIL import Image

MASKED = 0x40


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.array((0., 0., 1.))


def turn(deg, axis="z"):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array({"z": ((c, -s, 0), (s, c, 0), (0, 0, 1)), "x": ((1, 0, 0), (0, c, -s), (0, s, c)), "y": ((c, 0, s), (0, 1, 0), (-s, 0, c))}[axis])


def _fold(q):
    """The mirror line of a repeated picture must fall on a corner, or it smears across the piece in between."""
    q = np.array(q, float)
    for k in range(math.floor(q.min()) + 1, math.ceil(q.max())):
        i = int(np.argmin(np.abs(q - k)))
        if 0 < i < len(q) - 1:
            q[i] = k
    return q


class Mesh:
    """Triangles by skin. Every corner is (position, normal, u, v, bone) with u, v from 0 to 1."""
    def __init__(self):
        self.skins, self.strips = {}, {}
        self.bones = [("root", -1, (0, 0, 0))]
        self.anims = {}             # bone -> function(phase 0..1) -> (dx, dy, dz, rx, ry, rz) in units and radians
        self.frames, self.fps = 1, 10
        self.bone = 0
        self.mat, self.off = np.eye(3), np.zeros(3)

    # -------------------------------------------------- bookkeeping
    def skin(self, name, img):
        if name not in self.skins:
            self.skins[name] = img
        return name

    def at(self, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, scale=1.0):
        """Everything added inside `with` is moved and turned."""
        mesh, old = self, (self.mat, self.off)

        class Frame:
            def __enter__(s):
                r = turn(yaw) @ turn(pitch, "y") @ turn(roll, "x")
                mesh.off = old[1] + old[0] @ np.array((x, y, z), float)
                mesh.mat = old[0] @ (r * scale)

            def __exit__(s, *a):
                mesh.mat, mesh.off = old
        return Frame()

    def joint(self, name, parent, pos, move=None):
        self.bones.append((name, parent, tuple(self.off + self.mat @ np.array(pos, float))))
        k = len(self.bones) - 1
        if move:
            self.anims[k] = move
        return k

    def strip(self, skin, corners):
        """corners: [(p, n, u, v)], as a triangle strip."""
        out = []
        for p, n, u, v in corners:
            out.append((tuple(self.off + self.mat @ np.asarray(p, float)), tuple(unit(self.mat @ np.asarray(n, float))), u, v, self.bone))
        self.strips.setdefault(skin, []).append(out)

    # -------------------------------------------------- shapes
    def quad(self, skin, a, b, c, d, uv=(0, 0, 1, 1), n=None, both=False):
        """a b c d run counter-clockwise when seen from the front; a is the lower left corner of the picture."""
        a, b, c, d = (np.asarray(p, float) for p in (a, b, c, d))
        f = unit(np.cross(b - a, d - a)) if np.linalg.norm(np.cross(b - a, d - a)) > 1e-9 else unit(np.cross(c - b, d - b))
        ns = [f if n is None else n] * 4 if n is None or np.ndim(n) == 1 else n
        u0, v0, u1, v1 = uv
        q = [(a, ns[0], u0, v1), (b, ns[1], u1, v1), (c, ns[2], u1, v0), (d, ns[3], u0, v0)]
        self.strip(skin, [q[0], q[1], q[3], q[2]])
        if both:
            self.strip(skin, [q[1], q[0], q[2], q[3]])

    def tri(self, skin, a, b, c, uv=((0, 1), (1, 1), (.5, 0)), n=None, both=False):
        a, b, c = (np.asarray(p, float) for p in (a, b, c))
        f = unit(np.cross(b - a, c - a)) if n is None else n
        q = [(p, f, *t) for p, t in zip((a, b, c), uv)]
        self.strip(skin, q)
        if both:
            self.strip(skin, [q[1], q[0], q[2]])

    def grid(self, skin, rows, us=None, vs=None, closed=True, flip=False, both=False):
        """Smooth surface through rows of points. Rows run along v, points along u. Pictures repeat mirrored."""
        P = np.array(rows, float)
        R, C = P.shape[:2]
        if closed:
            P = np.concatenate([P, P[:, :1]], 1)
            C += 1
        du, dv = np.zeros_like(P), np.zeros_like(P)
        if closed:
            du = np.roll(P[:, :-1], -1, 1) - np.roll(P[:, :-1], 1, 1)
            du = np.concatenate([du, du[:, :1]], 1)
        else:
            du = np.gradient(P, axis=1) if C > 2 else np.repeat((P[:, 1:] - P[:, :1]), 2, 1)
        dv = np.gradient(P, axis=0) if R > 1 else dv
        N = np.cross(du, dv)
        size = np.linalg.norm(N, axis=2, keepdims=True)
        for i in range(R):                              # a pole has no normal of its own
            if size[i].max() < 1e-6:
                N[i] = P[i, 0] - P[1 if i == 0 else R - 2].mean(0)
            else:
                bad = size[i, :, 0] < 1e-6
                N[i][bad] = N[i][~bad].mean(0)
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        if flip:
            N = -N
        us = np.linspace(0, 1, C) if us is None else us
        vs = np.linspace(1, 0, R) if vs is None else vs
        us, vs = _fold(us), _fold(vs)

        def m(t):
            t = t % 2
            return 2 - t if t > 1 else t
        for i in range(R - 1):
            for side in (0, 1) if both else (0,):
                f = flip ^ bool(side)
                row = []
                for j in range(C):
                    lo, hi = (P[i, j], N[i, j] * (1 - 2 * side), m(us[j]), m(vs[i])), (P[i + 1, j], N[i + 1, j] * (1 - 2 * side), m(us[j]), m(vs[i + 1]))
                    row += [lo, hi] if f else [hi, lo]
                self.strip(skin, row)

    def fan(self, skin, ring, n, tile=False, flip=False):
        """Flat cap over a closed ring that runs counter-clockwise seen from `n`. The picture is laid over it once."""
        P = np.array(ring, float)
        n = unit(n)
        a = unit(np.cross((0, 0, 1), n)) if abs(n[2]) < .9 else np.array((1., 0, 0))
        b = np.cross(n, a)
        s, t = P @ a, P @ b
        U, V = (s - s.min()) / max(np.ptp(s), 1e-6), 1 - (t - t.min()) / max(np.ptp(t), 1e-6)
        order, i, j = [0], 1, len(P) - 1
        while i <= j:
            order.append(i)
            if i != j:
                order.append(j)
            i, j = i + 1, j - 1
        self.strip(skin, [(P[k], n, U[k], V[k]) for k in order])

    def tube(self, skin, path, radii, sides=8, wrap=1.0, long=None, caps=None, squash=1.0):
        """Round tube along a path. `long`: units of length per picture."""
        path = np.array(path, float)
        radii = np.broadcast_to(np.asarray(radii, float), (len(path),))
        tang = np.gradient(path, axis=0)
        ref = None
        rows, vs, run = [], [], 0
        for i, (p, r) in enumerate(zip(path, radii)):
            t = unit(tang[i])
            if ref is None:
                ref = unit(np.cross(t, (0, 0, 1) if abs(t[2]) < .9 else (1, 0, 0)))
            ref = unit(ref - t * (ref @ t))
            o = np.cross(t, ref)
            if i:
                run += np.linalg.norm(p - path[i - 1])
            vs.append(run)
            rows.append([p + r * (math.cos(a) * ref + math.sin(a) * o * squash) for a in np.arange(sides) * math.tau / sides])
        vs = np.array(vs) / (long or max(run, 1e-6))
        self.grid(skin, rows, np.linspace(0, wrap, sides + 1), 1 - vs)
        if caps:
            self.fan(caps, rows[-1], tang[-1])
            self.fan(caps, rows[0][::-1], -tang[0])

    def lathe(self, skin, profile, sides=12, wrap=1.0, vs=None, a0=0.0):
        """Turn a profile [(radius, z)] around the z axis, from bottom to top."""
        rows = [[(r * math.cos(a), r * math.sin(a), z) for a in a0 + np.arange(sides) * math.tau / sides] for r, z in profile]
        self.grid(skin, rows, np.linspace(0, wrap, sides + 1), vs)

    def pillow(self, skin, x0, y0, z0, x1, y1, z1, r=4, corner=3, bottom=False, puff=0.0, cap=None):
        """Box with rounded edges; `puff` lifts the middle of the top like a cushion."""
        r = min(r, (x1 - x0) / 2 - .01, (y1 - y0) / 2 - .01, (z1 - z0) / 2)
        rows, vs, height = [], [], []
        prof = [(r * (1 - math.cos(a)), r * (1 - math.sin(a))) for a in np.linspace(0, math.pi / 2, 3)]      # (inset, below the edge)
        levels = [(i, z1 - r + r - b) for i, b in prof]
        levels = [(prof[2][0], z0), (prof[1][0], z0 + prof[1][1]), (0, z0 + r)][0 if bottom else 2:] + [(i, z1 - b) for i, b in prof] if r < (z1 - z0) / 2 - .01 or not bottom else [(prof[2][0], z0), (prof[1][0], z0 + prof[1][1]), (0, z0 + r), (prof[1][0], z1 - prof[1][1]), (prof[2][0], z1)]
        if not bottom:
            levels = [(0, z0)] + levels[1:]
        for ins, z in levels:
            ring = []
            for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                for a in np.linspace(a0, a0 + 90, corner):
                    ring.append((cx + (r - ins) * math.cos(math.radians(a)), cy + (r - ins) * math.sin(math.radians(a)), z))
            rows.append(ring)
            height.append(z)
        ring = np.array(rows[0] + rows[0][:1])
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
        size = max(64, x1 - x0, y1 - y0)
        self.grid(skin, rows, run / size, [1 - (z - z0) / size for z in height])
        top = rows[-1]
        if puff:
            mid = [((p[0] * .45 + (x0 + x1) / 2 * .55), (p[1] * .45 + (y0 + y1) / 2 * .55), z1 + puff * .8) for p in top]
            self.grid(skin, [top, mid, [((x0 + x1) / 2, (y0 + y1) / 2, z1 + puff)] * len(top)], np.linspace(0, 1, len(top) + 1), (0, .5, 1))
        else:
            self.fan(cap or skin, top, (0, 0, 1))
        if bottom:
            self.fan(cap or skin, rows[0][::-1], (0, 0, -1))

    def board(self, skin, x0, y0, z0, x1, y1, z1, faces="nsewtb", scale=None):
        """Sharp box, every side with its own part of the picture."""
        s = scale or max(x1 - x0, y1 - y0, z1 - z0)
        w, d, h = min(1, (x1 - x0) / s), min(1, (y1 - y0) / s), min(1, (z1 - z0) / s)
        q = {"s": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), w, h), "n": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), w, h),
             "e": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), d, h), "w": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), d, h),
             "t": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), w, d), "b": ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0), w, d)}
        for f in faces:
            a, b, c, e, u, v = q[f]
            self.quad(skin, a, b, c, e, (0, 1 - v, u, 1))

    def ball(self, skin, x, y, z, rx, ry=None, rz=None, sides=10, rings=6, wrap=1.0):
        ry, rz = ry or rx, rz or rx
        rows = [[(x + rx * math.sin(t) * math.cos(a), y + ry * math.sin(t) * math.sin(a), z - rz * math.cos(t)) for a in np.arange(sides) * math.tau / sides] for t in np.linspace(0, math.pi, rings + 1)]
        self.grid(skin, rows, np.linspace(0, wrap, sides + 1))

    def card(self, skin, mid, right, up, uv=(0, 0, 1, 1), n=None, both=True):
        """Flat picture around `mid`; right and up are half sizes."""
        m, r, u = (np.asarray(v, float) for v in (mid, right, up))
        self.quad(skin, m - r - u, m + r - u, m + r + u, m - r + u, uv, n, both)

    def count(self):
        return sum(len(s) - 2 for v in self.strips.values() for s in v)

    def bounds(self):
        p = np.array([c[0] for v in self.strips.values() for s in v for c in s])
        return p.min(0), p.max(0)


# ------------------------------------------------------------------ file
def _skin(img):
    """(indices, palette, flags) of an 8-bit skin. Alpha below one half becomes the see-through index 255.
    A picture with info["glow"] is added to what lies behind it: black is clear."""
    a, glow = None, 0x20 if img.info.get("glow") else 0
    if img.mode == "RGBA":
        a = np.array(img)[..., 3] < 128
        rgb = np.array(img)[..., :3].copy()
        edge = rgb[~a].mean(0).astype(np.uint8) if (~a).any() else np.zeros(3, np.uint8)
        rgb[a] = edge
        img = Image.fromarray(rgb)
    q = img.convert("RGB").quantize(colors=255, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    pal = (q.getpalette() or [])[:765]
    pal += [0] * (765 - len(pal))
    idx = np.array(q)
    if a is not None and a.any():
        idx[a] = 255
        return idx.astype(np.uint8).tobytes(), bytes(pal) + bytes(int(v * .8) for v in edge), MASKED | glow
    return idx.astype(np.uint8).tobytes(), bytes(pal) + b"\0\0\0", glow


def _rle(vals):
    out = b""
    for i in range(0, len(vals), 255):
        part = vals[i:i + 255]
        out += struct.pack("<BB", len(part), len(part)) + struct.pack(f"<{len(part)}h", *part)
    return out


def write(mesh, path, name, shift=(0, 0, 0), boxes=False):
    """Save the mesh. `shift` is added to every point: it decides where the entity's origin sits.
    A list of meshes with the same skins and bones becomes one file; the entity's `body` chooses which one is shown.
    boxes: one sequence per body (the entity's `sequence` = its `body`), all with the same movement but each with the box of its own body: the engine leaves out what is not in view by that box."""
    shift = np.array(shift, float)
    bodies, mesh = (mesh, mesh[0]) if isinstance(mesh, list) else ([mesh], mesh)
    skins = [k for k in mesh.skins if any(k in q.strips for q in bodies)]
    assert all(set(q.strips) <= set(mesh.skins) for q in bodies)
    world = [np.array(b[2]) for b in mesh.bones]
    world[0] = -shift                           # points are stored relative to their bone
    # Split into body parts of less than 2,048 points.
    split = [[] for _ in bodies]
    for which, si, k, s in ((w, i, k, s) for w, q in enumerate(bodies) for i, k in enumerate(skins) for s in q.strips.get(k, ())):
        parts = split[which]
        cur = parts[-1] if parts else None
        if True:
            if cur is None or len(cur["v"]) + len(s) > 1900 or len(cur["n"]) + len(s) > 1900:
                cur = {"v": {}, "n": {}, "m": {}}
                parts.append(cur)
            w, h = mesh.skins[k].size
            cmd = []
            s = [s[i ^ 1] for i in range(len(s))] if len(s) % 2 == 0 else s[::-1]       # the engine shows clockwise faces
            for p, n, u, v, b in s:
                vk = (tuple(round(float(c), 2) for c in np.array(p) - world[b]), b)
                nk = (tuple(round(float(c), 3) for c in n), b, si)
                cmd.append((cur["v"].setdefault(vk, len(cur["v"])), cur["n"].setdefault(nk, len(cur["n"])), int(round(u * (w - 1))), int(round(v * (h - 1)))))
            cur["m"].setdefault(si, []).append(cmd)
    allp = np.array([c[0] for q in bodies for v in q.strips.values() for s in v for c in s]) + shift
    lo, hi = allp.min(0) - 2, allp.max(0) + 2
    if mesh.anims:
        lo, hi = lo - 8, hi + 8
        if hasattr(mesh, "reach"):
            lo, hi = np.minimum(lo, -np.array(mesh.reach)), np.maximum(hi, np.array(mesh.reach))
    body = bytearray(244)

    def put(data):
        while len(body) % 4:
            body.append(0)
        at = len(body)
        body.extend(data)
        return at
    # bones
    nb, F = len(mesh.bones), mesh.frames
    bones, scales = b"", []
    curves = {}
    for i in range(nb):
        c = np.array([mesh.anims[i](f / max(1, F - 1)) if i in mesh.anims else (0,) * 6 for f in range(F)], float)
        top = np.abs(c).max(0)
        curves[i], sc = c, np.where(top > 1e-6, top / 32000, 1.0)
        scales.append(sc)
        _, parent, _ = mesh.bones[i]
        pos = (0, 0, 0) if parent < 0 else world[i] - world[parent] if parent > 0 else world[i] + shift
        bones += struct.pack("<32s2i6i6f6f", mesh.bones[i][0].encode(), parent, 0, *([-1] * 6), *pos, 0, 0, 0, *sc)
    bone_at = put(bones)
    box_at = put(struct.pack("<2i6f", 0, 0, *lo, *hi))
    # animation
    heads, data = [], b""
    base = 12 * nb
    for i in range(nb):
        offs = []
        for k in range(6):
            v = curves[i][:, k]
            if F == 1 or np.abs(v).max() < 1e-6:
                offs.append(0)
                continue
            offs.append(base + len(data) - 12 * i)
            data += _rle([int(round(x)) for x in v / scales[i][k]])
        heads.append(struct.pack("<6H", *offs))
    assert base + len(data) < 65000, "animation too long"
    anim_at = put(b"".join(heads) + data)
    ranges = [(lo, hi)]
    if boxes:
        own = [np.array([c[0] for v in q.strips.values() for s in v for c in s] or [(0, 0, 0)]) + shift for q in bodies]
        ranges = [(p.min(0) - (10 if mesh.anims else 2), p.max(0) + (10 if mesh.anims else 2)) for p in own]
    seq = b""
    for i, (a, z) in enumerate(ranges):
        seq += struct.pack("<32sf10i3f2i", b"idle%d" % i if i else b"idle", mesh.fps, 1, 0, 0, 0, 0, F, 0, 0, 0, 0, 0, 0, 0, 0, 0) + struct.pack("<6f", *a, *z)
        seq += struct.pack("<2i2i2f2fi", 1, anim_at, 0, 0, 0, 0, 0, 0, 0) + struct.pack("<5i", 0, 0, 0, 0, 0)
    assert len(seq) == 176 * len(ranges), len(seq)
    seq_at = put(seq)
    grp_at = put(struct.pack("<32s64s2i", b"default", b"", 0, 0))
    # body parts
    count = max(len(q) for q in split)
    bp_at = put(bytes(76 * count))
    empty = {"v": {}, "n": {}, "m": {}}
    todo, heads = [(pi, q[pi] if pi < len(q) else empty) for pi in range(count) for q in split], []
    for pi, p in todo:
        verts, norms = list(p["v"]), sorted(p["n"].items(), key=lambda t: (t[0][2], t[1]))
        remap = {old: new for new, (_, old) in enumerate(norms)}
        vi = put(bytes(v[1] for v in verts))
        ni = put(bytes(k[1] for k, _ in norms))
        va = put(b"".join(struct.pack("<3f", *v[0]) for v in verts))
        na = put(b"".join(struct.pack("<3f", *k[0]) for k, _ in norms))
        meshes = []
        for si, cmds in p["m"].items():
            blob = b"".join(struct.pack("<h", len(c)) + b"".join(struct.pack("<4h", a, remap[b], s, t) for a, b, s, t in c) for c in cmds) + struct.pack("<h", 0)
            meshes.append((sum(len(c) - 2 for c in cmds), put(blob), si, sum(k[2] == si for k, _ in norms), 0))
        ma = put(b"".join(struct.pack("<5i", *m) for m in meshes))
        heads.append(struct.pack("<64sif10i", f"part{pi}".encode(), 0, 0.0, len(meshes), ma, len(verts), vi, va, len(norms), ni, na, 0, 0))
    mo = put(b"".join(heads))
    for pi in range(count):
        struct.pack_into("<64s3i", body, bp_at + 76 * pi, f"body{pi}".encode(), len(bodies), 1, mo + 112 * len(bodies) * pi)
    # skins
    tex_at = put(bytes(80 * len(skins)))
    ref_at = put(struct.pack(f"<{len(skins)}h", *range(len(skins))))
    first = None
    for si, k in enumerate(skins):
        idx, pal, fl = _skin(mesh.skins[k])
        a = put(idx + pal)
        first = first or a
        w, h = mesh.skins[k].size
        struct.pack_into("<64s4i", body, tex_at + 80 * si, f"{k}.bmp".encode(), fl, w, h, a)
    while len(body) % 4:
        body.append(0)
    struct.pack_into("<4si64si", body, 0, b"IDST", 10, name.encode(), len(body))
    struct.pack_into("<15f", body, 76, 0, 0, 0, *lo, *hi, *([0] * 6))
    struct.pack_into("<27i", body, 136, 0, nb, bone_at, 0, bone_at, 1, box_at, len(ranges), seq_at, 1, grp_at, len(skins), tex_at, first, len(skins), 1, ref_at, count, bp_at, 0, bp_at, 0, 0, 0, 0, 0, 0)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)
    return mesh.count() if len(bodies) == 1 else [q.count() for q in bodies]
