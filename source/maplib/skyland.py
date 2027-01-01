"""skyland.py: maps above the clouds. Chasms whose bottom is the sky (cheap: nothing is drawn there), parapets along every brink, bridges, updrafts,
and a sea of clouds with rock pillars in the lower half of the skybox."""
import math
import random
import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage
import assets as A
import finish as FI
import medina as M
import photo as F_
import sitemarks as K
from mdl import Mesh

DEEP = -700


# ------------------------------------------------------------ the void
def chasm(w, name, pts, top=640, wall="rock"):
    """Open air down to the clouds. It never lowers a street: whatever is laid across it stays."""
    a = w.place(name, pts, DEEP, top, wall=wall, floor="sky", rank=.5)
    w.voids = getattr(w, "voids", []) + [a]


def horizon(w, name, pts, top=640):
    """Outer strip of a chasm: its far side is sky."""
    a = w.place(name, pts, DEEP, top, wall="sky", floor="sky", rank=.4)
    w.voids = getattr(w, "voids", []) + [a]


def deadly(w, z=-420, dmg=500):
    """Whoever falls past z dies."""
    for a in w.voids:
        for t in shapely.constrained_delaunay_triangles(a.poly).geoms:
            b = []
            w.m.hull([(round(x), round(y), h) for x, y in t.exterior.coords[:-1] for h in (z - 60, z)], "AAATRIGGER", b)
            w.m.ent("trigger_hurt", b, dmg=dmg, damagetype=32)


def brink(w, gaps, high=34, thick=16, tex="masonry", cap="slate"):
    """Low walls along every edge above a void. gaps: [(x, y, radius)] in plan units that stay open: bridges and places to jump."""
    void = shapely.union_all([a.poly for a in w.voids])
    open_ = shapely.union_all([shapely.Point(w.P(x, y)).buffer(r) for x, y, r in gaps])
    n, rnd = 0, random.Random(3)
    for z in sorted({a.z0 for a in w.areas2 if a not in w.voids and a.open and not a.base}):
        W = shapely.union_all([a.poly for a in w.areas2 if a not in w.voids and a.open and a.z0 == z and not a.base]).buffer(0)
        line = shapely.line_merge(shapely.simplify(W.boundary, 6).intersection(void.buffer(-3)).difference(open_))
        for g in getattr(line, "geoms", [line]):
            C = list(g.coords)
            for a, b in zip(C, C[1:]):
                a, b = np.array(a), np.array(b)
                L = np.linalg.norm(b - a)
                if L < 24:
                    continue
                d = (b - a) / L
                nrm = np.array((-d[1], d[0]))
                if not W.contains(shapely.Point(*((a + b) / 2 + nrm * 6))):
                    nrm = -nrm
                h = z + high + rnd.choice((0, 0, 4, -4))
                for t, lo, hi, e in ((tex, z, h, 0), (cap, h, h + 5, 3)):
                    w.m.hull([(round(p[0]), round(p[1]), q) for p in (a - nrm * e, b - nrm * e, b + nrm * (thick + e), a + nrm * (thick + e)) for q in (lo, hi)], {"*": t, "bottom": "NULL" if t == tex else t}, w.m.detail)
                n += 1
    print("parapets:", n)


def bar(w, a, b, side0, side1, z, tex, to=None):
    """Beam from plan position a to b (each x, y), between two distances to the left of that line; z = (low, high) at a and optionally at b."""
    a, b = np.array(w.P(*a), float), np.array(w.P(*b), float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array((-d[1], d[0]))
    z = [*z, *z] if len(z) == 2 else z
    w.m.hull([(*(p + n * s).round().astype(int), round(q)) for p, zz in ((a, z[:2]), (b, z[2:])) for s in (side0, side1) for q in zz], tex, w.m.detail if to is None else to)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def stonebridge(w, a, b, z, wide=170, tex="masonry", floor="pave", parts=7, rail=34):
    top = {"*": tex, "top": floor}
    for i in range(parts):
        f = lambda t: 90 * (2 * t - 1) ** 2 + 18  # noqa: E731
        t0, t1 = i / parts, (i + 1) / parts
        bar(w, lerp(a, b, t0), lerp(a, b, t1), -wide / 2, wide / 2, (z - f(t0), z, z - f(t1), z), top)
    for s in (-1, 1):
        q = sorted((s * wide / 2, s * (wide / 2 - 14)))
        bar(w, a, b, *q, (z, z + rail), tex), bar(w, a, b, q[0] - 3, q[1] + 3, (z + rail, z + rail + 5), "slate")


def coveredbridge(w, a, b, z, wide=190, h=122, n=4):
    """Timber bridge with a roof: closed below the windows, open above."""
    H_ = wide / 2
    bar(w, a, b, -H_, H_, (z - 20, z), {"*": "timber", "top": "planks"})
    for s in (-1, 1):
        q = sorted((s * H_, s * (H_ - 8)))
        bar(w, a, b, *q, (z, z + 40), "timber"), bar(w, a, b, *q, (z + h - 24, z + h), "timber")
        L = math.dist(a, b)
        for i in range(n + 1):
            t = i / n * (1 - 14 / L)
            bar(w, lerp(a, b, t), lerp(a, b, t + 14 / L), *q, (z + 40, z + h - 24), "timber")
        p = [w.P(*a), w.P(*b)]
        d = np.subtract(p[1], p[0]) / math.dist(*p)
        nn = np.array((-d[1], d[0]))
        w.m.hull([(*(np.array(v) + nn * k).round().astype(int), int(q_)) for v in p for k, q_ in ((s * (H_ + 22), z + h - 4), (s * (H_ + 22), z + h + 3), (0, z + h + 46), (0, z + h + 53))], {"*": "slate"}, w.m.detail)


def ropebridge(w, a, b, z, wide=110, sag=26, n=8):
    for i in range(n):
        t0, t1 = i / n, min(1, (i + 1) / n + 3 / math.dist(a, b))                 # each piece laps over the next: no crack between them
        q = lambda t: z - sag * 4 * t * (1 - t)  # noqa: E731
        bar(w, lerp(a, b, t0), lerp(a, b, t1), -wide / 2, wide / 2, (q(t0) - 6, q(t0), q(t1) - 6, q(t1)), "planks")
    L = math.dist(a, b)

    def rails():
        m = Mesh()
        r = m.skin("rope", F_.dyed("hessian_230", (150, 122, 84), 32, 32))
        t_ = m.skin("bridgepost", F_.dyed("rough_wood", (116, 86, 58), 32, 64))
        for s in (-1, 1):
            for h in (20, 42):
                m.tube(r, [((t - .5) * L, s * wide / 2, h - sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, 7)], [1.6] * 7, 3, 1, 40)
            for t in np.linspace(.125, .875, 7):
                m.tube(r, [((t - .5) * L, s * wide / 2, h - sag * 4 * t * (1 - t)) for h in (-3, 43)], [1.2, 1.2], 3, 1, 40)
            for e in (-1, 1):
                m.tube(t_, [(e * L / 2, s * wide / 2, h) for h in (-30, 62)], [6, 5], 5, 1, 64)
        return m
    (x0, y0), (x1, y1) = w.P(*a), w.P(*b)
    w.model("ropebridge", rails, (x0 + x1) / 2, (y0 + y1) / 2, z, math.degrees(math.atan2(y1 - y0, x1 - x0)), lift=(0, 0, 60))
    for s in (-1, 1):
        i = [np.array(w.P(*lerp(a, b, t))) for t in (0, .5, 1)]
        d = (i[2] - i[0]) / np.linalg.norm(i[2] - i[0])
        nn = np.array((-d[1], d[0])) * s
        for p, q, z0, z1 in ((i[0], i[1], z, z - sag), (i[1], i[2], z - sag, z)):
            w.ghosthull([(*(v + nn * k).round().astype(int), int(h + e)) for v, h in ((p, z0), (q, z1)) for k in (wide / 2 - 3, wide / 2 + 3) for e in (-4, 42)])


def rockarch(w, a, b, z, wide=120, parts=6, tex="rock"):
    """Natural bridge."""
    r = random.Random(5)
    q = [(lerp(a, b, i / parts), z - 40 - 130 * (2 * i / parts - 1) ** 2, wide / 2 + r.uniform(0, 22)) for i in range(parts + 1)]
    p = [np.array(w.P(*v[0]), float) for v in q]
    d = (p[-1] - p[0]) / np.linalg.norm(p[-1] - p[0])
    n = np.array((-d[1], d[0]))
    for i in range(parts):
        pts = []
        for j in (i, i + 1):
            _, lo, h = q[j]
            pts += [(*(p[j] + n * s * h).round().astype(int), z) for s in (-1, 1)] + [(*(p[j] + n * s * h * .55).round().astype(int), round(lo)) for s in (-1, 1)]
        w.m.hull(pts, {"*": tex, "top": "grit"}, w.m.detail)


# ------------------------------------------------------------ updrafts
def streaks(seed=2):
    """Pale streaks on black; added to what is behind them. The picture runs along s, so it is drawn lying down."""
    r = np.random.default_rng(seed)
    a = np.zeros((128, 256))
    for _ in range(34):
        y, x, L, k = r.integers(0, 128), r.integers(0, 256), r.integers(50, 190), r.uniform(60, 190)
        t = np.arange(L)
        a[y, (x + t) % 256] = np.maximum(a[y, (x + t) % 256], k * np.sin(t / L * math.pi) ** 1.5)
    a = ndimage.gaussian_filter(a, (1.0, 3), mode="grid-wrap") * 1.7
    return Image.fromarray(np.stack([a * .92, a * .97, a], -1).clip(0, 255).astype(np.uint8))


def updraft(w, x, y, yaw, z0, z1, half=140, lift=1550, drift=210):
    """Column of rising wind around plan position (x, y): it carries a player up and towards yaw. lift - 800 is what is left after gravity."""
    X, Y = w.P(x, y)
    if "scrollwind" not in w.tex:
        w.add("scrollwind", streaks(), 1)
    b = []
    w.m.hull([(round(X + half * math.cos(a)), round(Y + half * math.sin(a)), z) for a in np.arange(8) * math.pi / 4 + math.pi / 8 for z in (z0, z1)], "AAATRIGGER", b)
    w.m.ent("trigger_push", b, angles=f"{-math.degrees(math.atan2(lift, drift)):.1f} {yaw:.0f} 0", speed=round(math.hypot(lift, drift)), spawnflags=0)
    for k in range(3):                                                        # three crossed sheets of streaks, drawn from both sides
        a = math.radians(yaw + 60 * k)
        c, s = math.cos(a), math.sin(a)
        e, p = half * .7, []
        for q in (-1, 1):
            p += [(X + c * e * u - s * q * .5, Y + s * e * u + c * q * .5) for u in (-1, 1)]
        P = [tuple(round(v) for v in (X + c * e * u - s * q, Y + s * e * u + c * q)) for q in (-1, 1) for u in (-1, 1)]
        sheet(w, P, c, s, z0, z1 + 110)
    w.meta.setdefault("updrafts", []).append((X, Y, z0, z1, yaw))


def sheet(w, P, c, s, z0, z1):
    faces, A0, A1, B0, B1 = [], *P
    tex = f"scrollwind [ 0 0 1 0 ] [ {c:.5f} {s:.5f} 0 0 ] 0 1.5 1.5"
    q = lambda p, z: "( %d %d %d )" % (*p, z)  # noqa: E731
    L = [(A0, z0), (A0, z1), (A1, z1)], [(B1, z0), (B1, z1), (B0, z1)], [(B0, z0), (B0, z1), (A0, z1)], [(A1, z0), (A1, z1), (B1, z1)], [(A0, z1), (B0, z1), (B1, z1)], [(A0, z0), (A1, z0), (B1, z0)]
    mid = np.array((*np.mean(P, 0), (z0 + z1) / 2))
    for i, f in enumerate(L):
        v = [np.array((*p, z), float) for p, z in f]
        if np.cross(v[2] - v[0], v[1] - v[0]) @ (v[0] - mid) < 0:             # the normal of a .map plane points out
            f = f[::-1]
        faces.append(" ".join(q(*p) for p in f) + " " + (tex if i < 2 else "NULL [ 1 0 0 0 ] [ 0 -1 0 0 ] 0 1 1"))
    w.m.ent("func_conveyor", ["{\n" + "\n".join(faces) + "\n}\n"], spawnflags=2, speed=260, angles="0 0 0", rendermode=5, renderamt=150, zhlt_lightflags=2)


# ------------------------------------------------------------ the skybox: clouds below, rock pillars that stand in them
def cloudsea(folder, name, sun, haze=(226, 232, 238), low=.16):
    """Paints the lower half of the six pictures: a height field of clouds seen from above, lit by the sun of the map, with pillars of rock."""
    n = 1024
    rng = np.random.default_rng(4)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None] ** 2
    noise = lambda p, cut: np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * (f + cut) ** (-p / 2)))  # noqa: E731
    norm = lambda a: (a - a.min()) / np.ptp(a)  # noqa: E731
    big, mid = norm(noise(3.2, 2e-5)), norm(noise(2.6, 4e-4))
    H = .16 * big + .55 * ndimage.gaussian_filter(np.sqrt(np.clip(mid - .45, 0, 1)), 2, mode="grid-wrap")      # heaps of cloud on a level floor
    H -= H.mean()
    size = 20.0
    gy, gx = np.gradient(ndimage.gaussian_filter(H, 3.0, mode="grid-wrap"), size / n)
    s = np.array(sun, float) / np.linalg.norm(sun)
    N = np.stack([-gx, -gy, np.ones_like(gx)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    lit = np.clip(N @ s, 0, 1)
    C = np.array((128, 148, 184.)) + (np.array((255, 251, 242.)) - (128, 148, 184.)) * np.clip((lit - lit.mean()) * 2.4 + .62 + 3.2 * H, 0, 1)[..., None]
    soft = [C] + [ndimage.gaussian_filter(C, (s_, s_, 0), mode="grid-wrap") for s_ in (1.6, 3.2, 6.4, 13, 26)]
    rock = np.array(F_.dyed("cliff_side", (134, 126, 116), 256, 256, keep=.3)).astype(float)
    r = random.Random(11)
    towers = [(a + r.uniform(-.12, .12), r.uniform(4.0, 9.5), r.uniform(.16, .42), r.uniform(.72, 1.22)) for a in np.arange(13) * math.tau / 13]     # direction, distance, half width, top; the eye is at 1
    for suf, (vx, vy, vz) in {"rt": (1, 0, 0), "lf": (-1, 0, 0), "bk": (0, 1, 0), "ft": (0, -1, 0), "dn": (0, 0, -1)}.items():
        p = folder / f"{name}{suf}.tga"
        im = np.array(Image.open(p).convert("RGB")).astype(float)
        k = im.shape[0]
        S, T = np.meshgrid((np.arange(k) + .5) / k * 2 - 1, 1 - (np.arange(k) + .5) / k * 2)
        o = np.ones_like(S)
        d = np.stack({"rt": (o, -S, T), "lf": (-o, S, T), "bk": (S, o, T), "ft": (-S, -o, T), "dn": (T, -S, -o)}[suf], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        down = np.maximum(-d[..., 2], 1e-3)
        t = 1 / down
        for _ in range(6):                                                    # walk to where the ray meets the clouds
            x, y = d[..., 0] * t, d[..., 1] * t
            h = ndimage.map_coordinates(H, [(y / size * n) % n, (x / size * n) % n], order=1, mode="grid-wrap")
            t = (1 - h * np.exp(-t / 7)) / down
        x, y = d[..., 0] * t, d[..., 1] * t
        far = np.clip(1 - np.exp(-(np.hypot(x, y) / 24) ** 1.5), 0, 1)[..., None]
        lev = np.clip(np.log2(np.maximum(t, 1)) * 1.15 - .4, 0, len(soft) - 1.001)               # the farther, the softer: nothing glitters
        rows = [np.stack([ndimage.map_coordinates(q[..., i], [(y / size * n) % n, (x / size * n) % n], order=1, mode="grid-wrap") for i in range(3)], -1) for q in soft]
        c = sum(r_ * np.clip(1 - np.abs(lev - j), 0, 1)[..., None] for j, r_ in enumerate(rows))
        c = c * (1 - far) + np.array(haze, float) * far
        el = d[..., 2]
        m = np.clip((.012 - el) / .03, 0, 1)[..., None]
        out = im * (1 - m) + c * m
        for a, D, R, top in sorted(towers, key=lambda q: -q[1]):
            hx, hy = d[..., 0], d[..., 1]
            hyp = np.maximum(np.hypot(hx, hy), 1e-6)
            off = (np.arctan2(hy, hx) - a + math.pi) % math.tau - math.pi
            z = 1 + el / hyp * D                                              # height at that distance, clouds at 0
            side = np.sin(np.clip(off, -1.5, 1.5)) * D
            u = side / R
            wob = np.sin(z * 9 + a * 7) * .10 + np.sin(z * 23 + a * 3) * .05
            wide = 1.0 - .18 * z + wob
            crown = top - .22 * np.abs(u) ** 2 + .05 * np.sin(u * 5 + a * 9)
            inside = (np.abs(u) < wide) & (z < crown) & (z > 0) & (np.abs(off) < 1.2)
            q = rock[((-z * 210) % 256).astype(int), ((side * 210 + a * 90) % 256).astype(int)]
            turn = np.cos(a) * s[0] + np.sin(a) * s[1]
            left = -np.sin(a) * s[0] + np.cos(a) * s[1]
            sh = np.clip(.72 - .22 * turn + .42 * left * np.clip(u, -1, 1), .4, 1.2)[..., None]
            q = q * sh
            q = np.where((z > crown - .035)[..., None], np.array((112, 128, 78.)) * sh * 1.1, q)
            fog = np.clip(1 - np.exp(-(D / 9) ** 1.3) + np.exp(-np.maximum(z, 0) / .07) * .95, 0, 1)[..., None]
            q = q * (1 - fog) + np.array(haze, float) * fog
            out = np.where(inside[..., None], q, out)
        Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(p)


# ------------------------------------------------------------ things, all light
def cloth(rgb, w=64, h=64):
    return F_.dyed("hessian_230", rgb, w, h, (0, 0, .5, .5), contrast=.7)


def balloon(R=230):
    """Moored cargo balloon, about 330 triangles. Zero is the floor of its basket."""
    m = Mesh()
    a = np.array(cloth((206, 196, 170), 256, 128)).astype(float)
    for i in range(0, 256, 64):
        a[:, i:i + 32] = np.array(cloth((44, 88, 120), 32, 128))
    a[52:66] = np.array(cloth((190, 116, 44), 256, 14))
    k = m.skin("envelope", Image.fromarray(a.astype(np.uint8)))
    z0 = 190
    q = [(.0, .16), (.08, .30), (.25, .66), (.42, .90), (.6, 1), (.78, .90), (.92, .58), (1, .04)]
    m.tube(k, [(0, 0, z0 + t * 2.25 * R) for t, _ in q], [r * R for _, r in q], 12, 2, 2.25 * R)
    b, rope = m.skin("basket", F_.dyed("wicker_basket_01" if False else "bamboo_wall", (150, 112, 66), 64, 64)), m.skin("rope", F_.dyed("hessian_230", (150, 122, 84), 32, 32))
    M.bar(m, b, -52, -38, 0, 52, 38, 44, "nsewtb", 48)
    for x in (-50, 50):
        for y in (-36, 36):
            m.tube(rope, [(x, y, 40), (x * .7, y * .9, z0 + 6)], [1.5, 1.5], 3, 1, 40)
    return m


def kite(letter=None, w=70, h=92, rgb=(176, 58, 40), rgb2=(224, 206, 164)):
    """Paper kite, flat on the wall: four fields, two sticks, a tail."""
    m = Mesh()
    s = 4
    im = Image.new("RGBA", (w * s, h * s), (0, 0, 0, 0))
    base = np.array(cloth(rgb, w * s, h * s).convert("RGBA"))
    alt = np.array(cloth(rgb2, w * s, h * s).convert("RGBA"))
    yy, xx = np.mgrid[0:h * s, 0:w * s]
    cx, cy = w * s / 2, h * s * .36
    pick = (xx > cx) ^ (yy > cy)
    a = np.where(pick[..., None], base, alt)
    mask = Image.new("L", im.size, 0)
    P = [(cx, 2), (w * s - 2, cy), (cx, h * s - 2), (2, cy)]
    ImageDraw.Draw(mask).polygon(P, fill=255)
    im = Image.fromarray(a.astype(np.uint8))
    if letter:
        g = K.glyph(letter, w * s, h * s, round(h * s * .46), at=(.5, .42))
        ink = np.array(im)
        t = (np.array(g if g.mode == "L" else g.convert("L")).astype(float) / 255)[..., None]
        ink[..., :3] = (ink[..., :3] * (1 - t) + np.array((38, 34, 32)) * t).astype(np.uint8)
        im = Image.fromarray(ink)
    im = im.convert("RGB").resize((w * 2 // 8 * 8, h * 2 // 8 * 8), Image.LANCZOS)
    k = m.skin("kite" + (letter or "") + "%d" % rgb[0], im)
    z = h - cy / s
    m.fan(k, [(0, 6, h), (w / 2, 5, z), (0, 6, 0), (-w / 2, 5, z)], (0, 1, 0))
    st = m.skin("kitestick", F_.dyed("rough_wood", (120, 88, 56), 32, 32))
    m.tube(st, [(-w / 2, 5, z), (0, 7, z), (w / 2, 5, z)], [1, 1, 1], 3, 1, 30)
    return m


def kite_a():
    return kite("A", 92, 118)


def millstone_b():
    """An old millstone leaning flat on the wall, the letter cut into it. About 60 triangles."""
    R, m = 46, Mesh()
    im = F_.dyed("rock_face_03", (164, 154, 140), 128, 128, contrast=.7).convert("RGB")
    g = np.array(K.glyph("B", 128, 128, 78).convert("L")).astype(float) / 255
    a = np.array(im).astype(float)
    a = a * (1 - g[..., None] * .72)
    a += np.roll(g, 2, 0)[..., None] * (1 - g[..., None]) * 40
    f, e = m.skin("stoneB", Image.fromarray(a.clip(0, 255).astype(np.uint8))), m.skin("stonerim", F_.dyed("rock_face_03", (140, 130, 118), 64, 32))
    ring = [(-R * math.cos(i / 14 * math.tau), 12, R + R * math.sin(i / 14 * math.tau)) for i in range(14)]
    m.fan(f, ring, (0, 1, 0))
    m.grid(e, [[(x, y, z) for x, _, z in ring] for y in (0, 12)], np.linspace(0, 4, 15), (0, 1), both=True)
    return m


def limewash(rgb):
    """The smooth pale plaster that goes round every opening, in a lighter tone of its wall."""
    return F_.dyed("white_rough_plaster", tuple(round(a + (238 - a) * .5) for a in rgb), 64, 64, keep=.12, contrast=.45)


def funnel(m, s, P, wide=13, ridge=6, lip=5, inner=2, closed=True):
    """Plaster drawn round an opening like a cushion: it rises from the wall to a ridge and falls into the opening. P: its edge (x, z), from the left foot over the top to the right one; closed: all the way round."""
    P = [np.array(p, float) for p in P]
    n = len(P)
    c = np.mean(P, 0)
    out = []
    for i in range(n):
        a, b, d = P[i - 1] if closed or i else None, P[i], P[(i + 1) % n] if closed or i < n - 1 else None
        N = []
        for u, v in ((a, b), (b, d)):
            if u is None or v is None:
                continue
            e = (v - u) / np.hypot(*(v - u))
            k = np.array((e[1], -e[0]))
            N.append(k if k @ ((u + v) / 2 - c) > 0 else -k)
        k = sum(N)
        out.append(k / max(.5, (k @ N[0])))
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for (r0, y0), (r1, y1) in (((wide, 0), (lip, ridge)), ((lip, ridge), (0, inner))):
            q = [(*(P[k] + out[k] * r), y) for k, r, y in ((i, r0, y0), (j, r0, y0), (j, r1, y1), (i, r1, y1))]
            q = [(x, y, z) for x, z, y in q]
            h = (out[i] + out[j]) / 2 * (1 if y1 > y0 else -1)
            L = math.dist(P[i], P[j]) / 64
            FI.side(m, s, *q, (0, 0, L, .2), (h[0] * .7, 1, h[1] * .7))


def portal(pic, w, h, sill=True, outdoors=True):
    """A way in: a round-shouldered opening in a cushion of plaster, with a slab of slate to step on."""
    m = Mesh()
    s = m.skin("limewash", pic)
    A = FI.arch(w - 2, h, 17, 6)
    P = [(w / 2 - 1, 0), *A, (1 - w / 2, 0)]
    funnel(m, s, P, 15, 7, 6, 4, closed=False)
    FI.reveal(m, s, P, -6, 4)
    for a, b in zip(A, A[1:]):
        FI.side(m, s, (b[0], -6, b[1]), (a[0], -6, a[1]), (a[0], -6, h + 1), (b[0], -6, h + 1), (0, 0, .2, .2), (0, -1, 0))
    if sill:
        FI.threshold(m, m.skin("slab", F_.dyed("rustic_stone_wall", (118, 122, 128), 64, 64, keep=.1, contrast=.4)), w, 6)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    if not outdoors:
        m.sun = .34
    return m


def pineframe(w, h, sill=True):
    """The same from inside the room: posts of pine under a log whose ends are cut slanting."""
    m = Mesh()
    s = m.skin("pine", F_.dyed("rough_wood", (164, 124, 82), 64, 128, keep=.15, contrast=.7))
    t = m.skin("pineh", m.skins["pine"].rotate(90, expand=True))
    X = w / 2 - 2
    for q in (-1, 1):
        a, b = sorted((q * X, q * (X + 10)))
        FI.block(m, s, FI.rect(a, 0, b, h - 2), 4, 1.5, 96)
    FI.block(m, t, [(-X - 12, h - 3), (X + 12, h - 3), (X + 22, h + 5), (X + 18, h + 12), (-X - 18, h + 12), (-X - 22, h + 5)], 7, 2, 96)
    FI.reveal(m, s, [(X, 0), (X, h - 3), (-X, h - 3), (-X, 0)], -5, 4)
    if sill:
        FI.threshold(m, m.skin("slab", F_.dyed("rustic_stone_wall", (118, 122, 128), 64, 64, keep=.1, contrast=.4)), w, 5, 7)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    m.sun = .34
    return m


def window(shut=(58, 96, 116), pic=None, state="open", w=38, h=56):
    """Small window at the bottom of a funnel in a thick wall, on a sill of slate. state: open, half or shut."""
    m = Mesh()
    gl = Image.new("RGB", (64, 64), (34, 40, 48))
    d = ImageDraw.Draw(gl)
    d.polygon([(0, 0), (40, 0), (0, 46)], fill=(66, 78, 92))
    for a, b in (((29, 0), (34, 63)), ((0, 20), (63, 24)), ((0, 42), (63, 46))):
        d.rectangle((*a, *b), fill=(150, 118, 84))
    d.rectangle((0, 0, 63, 63), outline=(150, 118, 84), width=4)
    c = "%d_%d" % (shut[0], shut[1])
    b = m.skin("board" + c, F_.dyed("rough_pine_door", shut, 32, 64, contrast=1.1))
    if state != "shut":
        M.face(m, m.skin("pane", gl), -w / 2, 0, w / 2, h, .8)
    funnel(m, m.skin("limewash", pic or limewash((208, 200, 184))), [(-w / 2, 0), (-w / 2, h), (w / 2, h), (w / 2, 0)], 11, 5, 5, 1)
    m.board(m.skin("slab", F_.dyed("rustic_stone_wall", (118, 122, 128), 64, 64, keep=.1, contrast=.4)), -w / 2 - 6, 0, -4, w / 2 + 6, 10, 0, "ntew", 64)
    for q in (-1, 1):
        if state == "shut":
            M.face(m, b, min(0, q * w / 2), 0, max(0, q * w / 2), h, 1.5)
        elif state == "open" or q < 0:
            a, e = sorted((q * (w / 2 + 11), q * (w / 2 + 11 + w * .5)))
            m.board(b, a, 0, 0, e, 3, h, "newt", 64)
        else:
            M.face(m, b, 0, 0, w / 2, h, 1.6)
    return m


def coping(L):
    """Slate on the edge of a wall that ends higher than the zone behind it: only what one sees from the front and from above, so that nothing hangs in the sky for those behind."""
    m = Mesh()
    s = m.skin("slab", F_.dyed("rustic_stone_wall", (118, 122, 128), 64, 64, keep=.1, contrast=.4))
    x, u = L / 2, L / 64
    FI.side(m, s, (x, 3, -9), (-x, 3, -9), (-x, 3, 1), (x, 3, 1), (0, .1, u, .26), (0, 1, 0))                 # no underside: from the side it would be a rod in the sky
    FI.side(m, s, (x, 3, 1), (-x, 3, 1), (-x, -9, 2), (x, -9, 2), (0, .5, u, .7), (0, .1, 1))
    m.sun = .9
    return m


def housedoor(rgb=(58, 96, 116), pic=None, w=60, h=106):
    """A front door that stays shut: boards under a round shoulder of plaster, an iron ring, a slab before it."""
    m = Mesh()
    s = m.skin("limewash", pic or limewash((208, 200, 184)))
    M.face(m, m.skin("doorleaf%d" % rgb[0], F_.dyed("rough_pine_door", rgb, 64, 128, contrast=1.1)), -w / 2, 0, w / 2, h, 1)
    A = FI.arch(w, h, 17, 6)
    funnel(m, s, [(w / 2, 0), *A, (-w / 2, 0)], 14, 7, 6, 1.2, closed=False)
    FI.block(m, m.skin("slab", F_.dyed("rustic_stone_wall", (118, 122, 128), 64, 64, keep=.1, contrast=.4)), FI.rect(-w / 2 - 14, 0, w / 2 + 14, 6), 20, 1.5)
    m.board("slab", -w / 2 - 13, 0, 5.5, w / 2 + 13, 18.5, 6, "t", 64)
    k = m.skin("ring", F_.dyed("rusty_painted_metal", (60, 58, 56), 32, 32))
    m.board(k, w * .26, 1, 48, w * .26 + 5, 4, 57, "newtb", 64)
    return m


def windsock(h=150):
    """Pole with a wind bag that stands straight up: here the air rises."""
    m = Mesh()
    p = m.skin("sockpole", F_.dyed("rusty_painted_metal", (150, 146, 138), 32, 64))
    m.tube(p, [(0, 0, 0), (0, 0, h)], [3, 2], 5, 1, 64)
    a = np.array(cloth((214, 206, 188))).copy()
    a[:, 16:32] = a[:, 48:64] = np.array(cloth((196, 84, 34)))[:, 16:32]
    k = m.skin("sock", Image.fromarray(a).rotate(90))
    m.tube(k, [(0, 0, h - 4), (3, 1, h + 28), (8, 3, h + 62)], [11, 9, 5], 6, 1, 64)
    return m
