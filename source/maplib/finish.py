"""finish.py: what turns a block with holes into a house. For any Town, after carve_town() and after the crates and signs are placed:

    F = finish.Finish(w, D_, finish.Style(...))       colours and materials of this map
    F.mouths()        a frame, a lintel and a threshold in every opening between two areas: dressed stone (with an arch) or timber
    F.houses(tones)   every house gets bays: windows in rows above each other at even distances, the front door in one of these bays, on the best side of the house.
                      No door where one can walk in, no windows on narrow pieces, no door behind a crate.
    F.roofs(...)      tiled roofs that rise from the eaves; they stand behind the sky and cost no world polygon
    F.rooms()         skirting and ceiling beams indoors
Everything is a model: a frame costs about as much as three world polygons, and from w.lod_near on it is one flat picture."""
import math
import random
import numpy as np
import shapely
from shapely.geometry import Point
from scipy import ndimage
from PIL import Image, ImageDraw
import photo as F_
from mdl import Mesh, unit


class Style:
    """Materials of one map. Pictures: stone (dressed blocks), beam (timber), tiles, leaf (door), shutter, soffit."""
    def __init__(self, stone, beam, tiles, slope=.55, out=22):
        self.stone, self.beam, self.tiles, self.slope, self.out = stone, beam, tiles, slope, out


def block(m, skin, P, y, cham=2.0, scale=64, seed=0):
    """Stone or beam that stands out of a wall: outline P (x, z) counter-clockwise as seen from the street (x runs to the left there), chamfered all round. No razor edges."""
    P = np.array(P, float)
    c = P.mean(0)
    Q = c + (P - c) * np.maximum(.2, 1 - cham / np.maximum(1e-6, np.abs(P - c)))
    r = random.Random(repr((P.round(1).tolist(), seed)))
    ou, ov = r.random(), r.random()
    uv = lambda p: (ou + p[0] / scale, ov - p[1] / scale)  # noqa: E731
    n = len(P)
    f = [((q[0], y, q[1]), (0, 1, 0), *uv(q)) for q in Q]
    order, i, j = [0], 1, n - 1
    while i <= j:
        order.append(i)
        if i != j:
            order.append(j)
        i, j = i + 1, j - 1
    s = [f[k] for k in order]
    a, b, d = (np.array(s[k][0]) for k in range(3))
    if np.cross(b - a, d - a)[1] < 0:                                            # the first triangle has to look at the street
        order = [0] + [n - k for k in order[1:]]
        s = [f[k] for k in order]
    m.strip(skin, s)
    for k in range(n):
        p, q, u, v = P[k], P[(k + 1) % n], Q[(k + 1) % n], Q[k]
        e = [(p[0], 0, p[1]), (q[0], 0, q[1]), (u[0], y, u[1]), (v[0], y, v[1])]
        nn = unit(np.cross(np.subtract(e[1], e[0]), np.subtract(e[3], e[0])))
        mid = np.mean(e, 0) - (c[0], 0, c[1])
        g = [(e[0], nn, *uv(p)), (e[1], nn, *uv(q)), (e[3], nn, *uv(v)), (e[2], nn, *uv(u))]
        if nn @ mid < 0:
            g = [(x[0], -nn, *x[2:]) for x in (g[1], g[0], g[3], g[2])]
        m.strip(skin, g)


def side(m, skin, a, b, c, d, uv, n):
    """One-sided quad that looks towards n, whatever way round its corners were given."""
    if np.cross(np.subtract(b, a), np.subtract(d, a)) @ np.array(n, float) < 0:
        a, b, c, d, uv = b, a, d, c, (uv[2], uv[1], uv[0], uv[3])
    m.quad(skin, a, b, c, d, uv, n=unit(n))


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def reveal(m, skin, P, y0, y1, scale=64):
    """Inner side of an opening along the line P (x, z), from the left foot over the top to the right foot; seen from inside the opening."""
    t = 0
    mid = np.mean(P, 0)
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b)
        e = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]
        nn = unit(np.cross(np.subtract(e[1], e[0]), np.subtract(e[3], e[0])))
        w_ = [(y0 / scale, t / scale), (y0 / scale, (t + L) / scale), (y1 / scale, (t + L) / scale), (y1 / scale, t / scale)]
        q = [(e[k], nn, *w_[k]) for k in (0, 1, 3, 2)]
        if nn @ (mid[0] - (a[0] + b[0]) / 2, 0, mid[1] - (a[1] + b[1]) / 2) < 0:
            q = [(x[0], -nn, *x[2:]) for x in (q[1], q[0], q[3], q[2])]
        m.strip(skin, q)
        t += L


def arch(w, h, rise, n=6):
    """Lower edge of a shallow arch from +w/2 to -w/2."""
    return [(w / 2 * math.cos(math.pi * i / n), h - rise + (rise - 1) * math.sin(math.pi * i / n) ** .8) for i in range(n + 1)]


def stoneframe(st, w, h, sill=True, deep=14, wide=13, out=5, rise=None, outdoors=True, pic=None):
    """Dressed stones round an opening, long and short in turn, and a shallow arch cut into a row of wedge stones. +y is the street, the opening starts at y = 0."""
    m = Mesh()
    s = m.skin("dressed", pic or st.stone)
    rise = (22 if w > 135 else 12) if rise is None else rise
    A = arch(w - 4, h, rise, 6 if w > 135 else 4)
    foot, z = h - rise, 0
    n = max(3, round(foot / 26))
    for i in range(n):
        z0, z1 = foot * i / n, foot * (i + 1) / n
        for q in (-1, 1):
            k = wide + (7 if (i + (q > 0)) % 2 else 0)
            x0, x1 = sorted((q * (w / 2 - 2), q * (w / 2 + k)))
            block(m, s, rect(x0, z0, x1, z1), out, 1.6, seed=i * q)
    N = len(A) - 1
    top = h + 13
    for i in range(N):
        a, b = A[i], A[i + 1]
        o = lambda p: (p[0] / (w / 2 - 2) * (w / 2 + wide + 5), top)  # noqa: E731
        foot_ = [(math.copysign(w / 2 + wide + 5, a[0]), foot)] if i == 0 else []
        last = [(math.copysign(w / 2 + wide + 5, b[0]), foot)] if i == N - 1 else []
        block(m, s, [a, *foot_, o(a), o(b), *last, b], out + (2.5 if N % 2 and i == N // 2 else 0), 1.6, seed=i + 40)
    reveal(m, s, [(w / 2 - 2, 0), *A, (2 - w / 2, 0)], -deep, out)
    for i in range(N if deep else 0):                                            # the back of the arch, seen by who walks out
        a, b = A[i], A[i + 1]
        side(m, s, (b[0], -deep, b[1]), (a[0], -deep, a[1]), (a[0], -deep, h + 1), (b[0], -deep, h + 1), (0, 0, abs(a[0] - b[0]) / 64, .3), (0, -1, 0))
    if sill:
        threshold(m, s, w, deep)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    if not outdoors:
        m.sun = .34
    return m


def threshold(m, skin, w, deep, out=11, z=2.0):
    W = w / 2 + 3
    u = 2 * W / 64
    m.quad(skin, (W, out - 2, z), (-W, out - 2, z), (-W, -deep, z), (W, -deep, z), (0, 0, u, (out + deep) / 64), n=(0, 0, 1))
    m.quad(skin, (W, out, 0), (-W, out, 0), (-W, out - 2, z), (W, out - 2, z), (0, 0, u, .05))
    m.quad(skin, (-W, -deep - 2, 0), (W, -deep - 2, 0), (W, -deep, z), (-W, -deep, z), (0, 0, u, .05))


def timberframe(st, w, h, sill=None, deep=12, outdoors=True):
    """Posts and a beam that reaches over both of them; a stone threshold."""
    m = Mesh()
    t, b = m.skin("post", st.beam), m.skin("beam", st.beam.rotate(90, expand=True))
    for q in (-1, 1):
        x0, x1 = sorted((q * (w / 2 - 3), q * (w / 2 + 8)))
        block(m, t, rect(x0, 0, x1, h), 4.5, 1.4, 96, q)
    k = w / 2 + (17 if outdoors else 10)
    block(m, b, rect(-k, h - 3, k, h + 10), 7 if outdoors else 5.5, 1.8, 96)
    reveal(m, t, [(w / 2 - 3, 0), (w / 2 - 3, h - 3), (3 - w / 2, h - 3), (3 - w / 2, 0)], -deep, 4)
    if sill:
        threshold(m, m.skin("dressed", st.stone), w, deep)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    if not outdoors:
        m.sun = .34
    return m


def horseshoe(w, h, pinch=4, head=78, n=9):
    """Line of a slightly pointed horseshoe arch in an opening of w by h, from the right foot over the top to the left foot. Below `head` it is as wide as a player needs."""
    a, z = w / 2 - 1, h - 2
    up = min(a * 1.1, z - head)
    s = z - up
    c = [math.pi * i / n for i in range(n + 1)]
    A = [(a * math.copysign(abs(math.cos(t)) ** 1.12, math.cos(t)), s + up * math.sin(t) ** 1.12) for t in c]
    return [(a - pinch, 0), (a - pinch, s - 5), (a, s - 5), *A, (-a, s - 5), (pinch - a, s - 5), (pinch - a, 0)]


def moorish(plaster, band, w, h, sill=None, deep=10, side_=13, over=16, out=4, outdoors=True, back=0):
    """Moroccan opening: a pointed horseshoe arch cut out of smooth plaster, a band of brick or cut tiles along its edge, and a raised square moulding around it. sill: picture of a threshold."""
    m, deep = Mesh(), max(deep, back + 6)
    P, B = m.skin("plaster", plaster), m.skin("band", band)
    O = horseshoe(w, h)
    X, H, mz = w / 2 + side_, h + over, O[1][1]
    uv = lambda x, z: (x / 64, -z / 64)  # noqa: E731

    def edge(q):
        dx, dz = q[0], q[1] - mz
        if dz <= 0:
            return (math.copysign(X + 3, dx), q[1])
        k = min((X + 3) / max(abs(dx), 1e-6), (H - mz) / dz)
        return (dx * k, mz + dz * k)
    for a, b in zip(O, O[1:]):
        if a[1] == b[1] and a[1] <= mz:
            continue
        c, e = edge(a), edge(b)
        ring = [a, b, e, c]
        if abs(abs(c[0]) - abs(e[0])) > .1 and abs(c[1] - e[1]) > .1:
            ring = [a, b, e, (math.copysign(X + 3, c[0] + e[0]), H), c]
        for i in range(1, len(ring) - 1):
            t = [ring[0], ring[i], ring[i + 1]]
            if (t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[1][1] - t[0][1]) * (t[2][0] - t[0][0]) > 0:
                t = t[::-1]
            m.strip(P, [((x, out, z), (0, 1, 0), *uv(x, z)) for x, z in t])
    A, run = O[2:-2], 0                                                          # the band follows the arch only
    grow = lambda q: (q[0] * (1 + 9 / (w / 2)), q[1] + 9 * max(0, (q[1] - mz) / (h - mz)))  # noqa: E731
    for a, b in zip(A, A[1:]):
        L = math.dist(a, b)
        c, e = grow(a), grow(b)
        side(m, B, (*a[:1], out + 1, a[1]), (b[0], out + 1, b[1]), (e[0], out + 1, e[1]), (c[0], out + 1, c[1]), (run / 40, 1, (run + L) / 40, .55), (0, 1, 0))
        run += L
    reveal(m, P, O, -deep, out + 1)
    for a, b in zip(A, A[1:]):                                                   # seen by who walks out
        side(m, P, (b[0], -deep, b[1]), (a[0], -deep, a[1]), (a[0], -deep, h + 1), (b[0], -deep, h + 1), (0, 0, abs(a[0] - b[0]) / 64, .3), (0, -1, 0))
    for x0, z0, x1, z1 in ((-X - 6, 0, -X, H + 6), (X, 0, X + 6, H + 6), (-X, H, X, H + 6))[2 if back > 1 else 0:]:      # a gate at a corner has no wall beside it for the sides
        block(m, P, rect(x0, z0, x1, z1), out + 4, 1.8)
    if back > 1:                                                                 # stands before the wall: cheeks and a top
        for q in (-1, 1):
            x = q * (X + 6)
            side(m, P, (x, -back, 0), (x, out, 0), (x, out, H + 6), (x, -back, H + 6), (0, 0, back / 64, H / 64), (q, 0, 0))
        side(m, P, (-X - 6, -back, H + 6), (X + 6, -back, H + 6), (X + 6, out, H + 6), (-X - 6, out, H + 6), (0, 0, X / 32, back / 64), (0, 0, 1))
    if sill is not None:
        threshold(m, m.skin("sill", sill), w, deep)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    if not outdoors:
        m.sun = .34
    return m


def panes(seed=0):
    """Glass with a wooden cross and what one makes out behind it: a curtain, a dark room."""
    im = Image.new("RGB", (64, 96), (30, 35, 42))
    d, r = ImageDraw.Draw(im), random.Random(seed)
    d.polygon([(0, 70), (52, 0), (64, 0), (64, 20), (8, 96), (0, 96)], fill=(48, 60, 72))
    if seed % 3:                                                                 # curtains drawn back
        for q in (0, 1):
            for i in range(9):
                x = i * 2.2 if not q else 63 - i * 2.2
                g = 150 + r.randint(-16, 16) - i % 3 * 14
                d.line((x, 0, x * .8 + (13 if q else 0) * 1.0, 96), fill=(g, g - 6, g - 22), width=2)
    for x in (0, 31, 62):
        d.rectangle((x, 0, x + 2, 96), fill=(196, 188, 168))
    for z in (0, 30, 62, 93):
        d.rectangle((0, z, 64, z + 2), fill=(196, 188, 168))
    return im


def window(st, rgb, w=40, h=62, state="open", seed=0, box=False):
    """Window with a stone surround and a sill that throws the rain off. state: open (shutters against the wall), half, shut."""
    m = Mesh()
    s = m.skin("dressed", st.stone)
    m.quad(m.skin(f"panes{seed % 3}", panes(seed % 3)), (w / 2, .7, 0), (-w / 2, .7, 0), (-w / 2, .7, h), (w / 2, .7, h), (0, 0, 1, 1))
    for q in (-1, 1):
        x0, x1 = sorted((q * w / 2, q * (w / 2 + 7)))
        block(m, s, rect(x0, 0, x1, h), 4, 1.3, seed=q)
    block(m, s, rect(-w / 2 - 11, h, w / 2 + 11, h + 10), 5.5, 1.5)
    block(m, s, rect(-w / 2 - 12, -6, w / 2 + 12, 0), 9, 1.5)
    k = m.skin("shutter%d" % rgb[0], F_.dyed("wood_shutter", rgb, 64, 128, contrast=.9))
    for q in (-1, 1):
        x, y = q * (w / 2 - .5), 5.0
        if state == "shut" or state == "half" and q > 0:
            a, b = (x, 3.2), (q * .4, 3.2)
        else:
            a, b = (q * (w / 2 + 7), y), (q * (w / 2 + 7 + w / 2 * .97), y + 3)
        if a[0] < b[0]:
            a, b = b, a
        u = (0, 0, 1, 1) if q > 0 else (1, 0, 0, 1)
        m.quad(k, (a[0], a[1], 0), (b[0], b[1], 0), (b[0], b[1], h), (a[0], a[1], h), u)
        if state != "shut":
            e = a if q > 0 else b                                                # the free edge has a thickness
            m.quad(k, (e[0], 0, 0), (e[0], e[1], 0), (e[0], e[1], h), (e[0], 0, h), (0, 0, .06, 1), both=True)
    if box:
        import medina as M
        M.bar(m, m.skin("post", st.beam), -w / 2, 4, 0, w / 2, 13, 8, "newt", 64)
        g = m.skin("herbs", F_.dyed("mossy_rock", (104, 136, 66), 64, 64, contrast=1.2))
        r = random.Random(seed)
        for i in range(5):
            x = (i - 2) * w / 5.4
            t = r.uniform(7, 12)
            m.tri(g, (x + 6, 12, 7), (x - 6, 12, 7), (x + r.uniform(-3, 3), 14, 8 + t), n=(0, .5, .8))
            m.tri(g, (x + 3, 6, 7), (x - 8, 9, 7), (x + r.uniform(-3, 3), 9, 10 + t), n=(0, .5, .8), both=True)
    return m


def closeddoor(st, rgb, w=54, h=98, double=False, step=8):
    """Front door that stays shut: a stone surround with a shallow arch, a leaf of boards on iron hinges with a latch, and the step before it."""
    w = 92 if double else w
    m = stoneframe(st, w, h + (10 if double else 8), sill=False, deep=0, wide=9, out=6, rise=10)
    s = m.skins and "dressed"
    k = m.skin("leaf%d" % rgb[0], F_.dyed("rough_pine_door", rgb, 128, 128, part=(0, 0, 1, 1), contrast=1.0))
    H = h + 10
    iron = m.skin("strap", F_.dyed("rusty_metal_02", (46, 44, 44), 32, 32, contrast=.7))
    for q in ((-1, 1) if double else (0,)):
        x0, x1 = (-w / 2, w / 2) if not double else sorted((0, q * w / 2))
        m.quad(k, (x1, 1.2, 0), (x0, 1.2, 0), (x0, 1.2, H), (x1, 1.2, H), (0, 0, .5, 1) if q <= 0 else (.5, 0, 0, 1))
        a = x0 if q <= 0 else x1                                                 # hinges outside, latch where the leaf opens
        d = 1 if q <= 0 else -1
        for z in (20, h - 26):
            u, v = sorted((a + d * 2, a + d * (x1 - x0) * .62))
            m.board(iron, u, 1.2, z, v, 2.6, z + 4, "ntb", 48)
        u, v = sorted((a + d * (x1 - x0 - 9), a + d * (x1 - x0 - 5)))
        m.board(iron, u, 1.2, 42, v, 5, 54, "newtb", 24)
    W = w / 2 + 11
    m.quad(s, (W, 18, step), (-W, 18, step), (-W, 0, step), (W, 0, step), (0, 0, W / 32, .3), n=(0, 0, 1))
    m.quad(s, (W, 19, 0), (-W, 19, 0), (-W, 18, step), (W, 18, step), (0, .4, W / 32, .5))
    for q in (-1, 1):
        a, b = ((q * W, 0), (q * W, 19)) if q < 0 else ((q * W, 19), (q * W, 0))
        m.quad(s, (*b, 0), (*a, 0), (*a, step), (*b, step), (0, .4, .3, .5), n=(q, 0, 0), both=True)
    m.eyes = [(x, 30, z) for x in (-w / 3, 0, w / 3) for z in (30, 80)]
    return m


class Finish:
    def __init__(self, w, D, style, seed=5, join=False):
        self.w, self.D, self.st, self.rnd = w, D, style, random.Random(seed)
        self.pieces = [f for f in w.fronts(14)]
        self.over = []                                                           # openings: (middle, normal, wide, floor, top, area, home)
        P_, grown = [f for f in (self.pieces if join else w.fronts(1)) if f[2] - f[5].z0 >= 74], True
        while grown:                                                             # one opening under the walls of several houses, or under a wall that windows upstairs cut into pieces
            grown = False
            for f in P_:
                g = next((g for g in P_ if g is not f and tuple(g[0]) == tuple(f[1]) and g[2] == f[2] and g[5].name == f[5].name and g[7] @ f[7] > .999), None)
                if g is not None:
                    P_ = [x for x in P_ if x is not f and x is not g] + [(f[0], g[1], *(f if math.dist(f[0], f[1]) > math.dist(g[0], g[1]) else g)[2:])]
                    grown = True
                    break
        for a, b, lo, hi, tex, q, home, n in P_:
            p = (a + b) / 2
            if lo - q.z0 < 74:
                continue
            under = [r for r in w.heights(*(p - n * 4)) if abs(r[1] - lo) < 3 and 55 < lo - r[0] < 200]
            if under:
                self.over.append((p, n, math.dist(a, b), max(under[0][0], q.z0), lo, q, home, tex, under[0][2]))

        self.back = {} if join else None
        if join:                                                                 # an opening round a corner becomes one gate on the straight line between its ends; back: how far it stands before the corner
            E_ = {}
            for i, o in enumerate(self.over):
                t = np.array((-o[1][1], o[1][0])) * o[2] / 2                     # a lies on the right of who looks at the wall
                E_[i] = [o[0] + t, o[0] - t]
            left, out = set(E_), []
            while left:
                c = [min(left)]
                left.discard(c[0])
                grown = True
                while grown:
                    grown = False
                    for j in sorted(left):
                        for at_, k, e, f in ((len(c), c[-1], 1, 0), (0, c[0], 0, 1), (len(c), c[-1], 0, 1), (0, c[0], 1, 0)):
                            if e == f or math.dist(E_[k][e], E_[j][f]) > 3 or self.over[k][1] @ self.over[j][1] < .2 or abs(self.over[k][3] - self.over[j][3]) > 20:
                                continue
                            c.insert(at_, j)
                            left.discard(j)
                            grown = True
                            break
                        if grown:
                            break
                if len(c) == 1:
                    out.append(self.over[c[0]])
                    continue
                o = max((self.over[k] for k in c), key=lambda o: o[2])
                P = np.array([q for k in c for q in E_[k]])
                n = sum(self.over[k][1] * self.over[k][2] for k in c)
                n = n / np.hypot(*n)
                t = np.array((-n[1], n[0]))
                a, b = max(P, key=lambda q: q @ t), min(P, key=lambda q: q @ t)
                d = (a - b) / math.dist(a, b)
                n = np.array((d[1], -d[0]))
                p = (a + b) / 2
                self.back[tuple(p.round().astype(int))] = max(0, float(max((p - q) @ n for q in P)))
                out.append((p, n, math.dist(a, b), min(self.over[k][3] for k in c), min(self.over[k][4] for k in c), *o[5:]))
            self.over = out

    def yaw(self, n):
        return math.degrees(math.atan2(n[1], n[0])) - 90

    def put(self, name, mesh, p, z, n):
        self.D.front(name, mesh, float(p[0]), float(p[1]), z, self.yaw(n), size=(128, 128))

    def mouths(self, stone=("fort",), skip=(), none=(), make=None, raised=False):
        """stone: walls whose openings get dressed stone; all others get timber, or what make(wall, wide, high, level, outdoors) -> (name, mesh function) says (None: the usual, False: nothing). raised: windows and doors on to balconies get their frame where they begin, with level = 2. none: names of areas whose mouths stay as they are."""
        c = {}
        for p, n, L, z0, z1, q, home, tex, below in self.over:
            if q.name in none or below.name in none or L < 50:
                continue
            if self.back is not None and below.name == q.name and q.open and tex not in stone and tuple(p.round().astype(int)) not in self.back:                                        # a stair cut straight into a room: the frame belongs on the room's side
                t = 0
                while t < 40 and below.poly.covers(Point(*(p + n * (t + 1)))):
                    t += 1
                p, n = p + n * t, -n
            g = self.w.ground(*(p + n * 6), near=z0)[0]
            up = raised and z0 - g > 20                                                 # a window, or a door on to a balcony: it begins above the ground of whoever stands before it
            g = z0 if up else g
            h, kind = round(z1 - g), "stone" if tex in stone else "timber"
            level = 2 if up else abs(self.w.ground(*(p - n * 8), near=z0)[0] - g) < 1.5       # no slab across a stair
            self.here = q.name, below.name, p, L, z0                                       # for make(): from which area into which
            name = f"mouth_{kind}{round(L)}x{h}" + ("" if q.open else "in") + ("" if level else "s")
            f = stoneframe if kind == "stone" else timberframe
            own = make and make(tex, round(L), h, level, q.open, round((self.back or {}).get(tuple(p.round().astype(int)), 0)))
            if own is False:
                continue
            if own:
                name, kind = own[0], "own"
            was, self.w.indoor = getattr(self.w, "indoor", False), not q.open     # what is in a room is not drawn for those who stand in the street
            self.put(name, own[1] if own else lambda: f(self.st, round(L), h, level, outdoors=q.open), p, g, n)  # noqa: B023
            self.w.indoor = was
            self.D.taken.append((*p, L / 2 + 14, g, z1 + 12))
            c[kind] = c.get(kind, 0) + 1
        print("mouths:", c)

    def houses(self, tones, doors=None, stores=(), wide=138, low=46, up=178, boxes=.3, nodoor=()):
        """tones: {wall texture: (shutter colour, door colour)}. stores: numbers of houses with a double door."""
        w, rnd, D = self.w, self.rnd, self.D
        open_ = {o[6] for o in self.over}
        homes = {}
        for f in self.pieces:
            a, b, lo, hi, tex, q, home, n = f
            if q.open and tex in tones and home is not None and hi - max(q.z0, 0) > 180:
                homes.setdefault(home, []).append(f)
        crates = [P.mean(0) for name, P, z, on in w.placed]
        count = [0, 0, 0]
        for home, V in sorted(homes.items()):
            tex = V[0][4]
            shut, leaf = tones[tex]
            style = rnd.randrange(3)                                             # how this family keeps its shutters
            bays = []
            for a, b, lo, hi, _, q, _, n in V:
                L, d = math.dist(a, b), (b - a) / math.dist(a, b)
                if L < 84:
                    continue
                k = max(1, int((L - 30) // wide))
                z = max(q.z0 + (q.base or 0), 0)
                for i in range(k):
                    bays.append((a + d * L * (i + .5) / k, n, z, lo, hi, q, L, abs(i - (k - 1) / 2)))
            free = lambda p, z0, z1, half: not any(math.dist(p, t[:2]) < t[2] + half and z0 < t[4] and z1 > t[3] for t in D.taken)  # noqa: E731
            door = None
            if home not in open_ and home not in nodoor:
                can = [y for y in bays if y[3] < y[2] + 20 and not y[5].base and y[5].z0 > -10 and free(y[0], y[2], y[2] + 118, 50)
                       and abs(w.ground(*(y[0] + y[1] * 30))[0] - y[2]) < 1 and not any(math.dist(c, y[0] + y[1] * 40) < 84 for c in crates)]
                if can:
                    door = max(can, key=lambda y: (min(y[6], 420) - 60 * y[7]))
            for y in bays:
                p, n, z, lo, hi, q, *_ = y
                if y is door:
                    two = home in stores
                    name = f"frontdoor_{leaf[0]}" + ("d" if two else "")
                    self.put(name, lambda: closeddoor(self.st, leaf, double=two), p, z, n)  # noqa: B023
                    W = 57 if two else 38
                    t = np.array((-n[1], n[0]))
                    w.ghosthull([tuple(map(round, (*(p + t * i + n * j), z + h))) for i in (-W, W) for j in (0, 18) for h in (0, 8)])
                    D.taken.append((*p, W, z, z + 124))
                    count[1] += 1
                elif lo < z + 20 and free(p, z + low - 8, z + low + 74, 48):
                    st = ("open", "half", "shut")[(style + (rnd.random() < .3)) % 3]
                    self.pane(shut, st, p, z + low, n, False)
                    count[0] += 1
                if z + up + 76 < hi and lo < z + up - 8 and free(p, z + up - 8, z + up + 74, 48):
                    st = ("open", "open", "half")[(style + (rnd.random() < .3)) % 3]
                    self.pane(shut, st, p, z + up, n, st == "open" and rnd.random() < boxes)
                    count[2] += 1
        print(f"houses: {len(homes)}, windows below {count[0]}, above {count[2]}, front doors {count[1]}, walk in: {len(open_ & set(homes))}")

    def pane(self, shut, state, p, z, n, box):
        s = self.rnd.randrange(3)
        self.put(f"win_{shut[0]}{state}{s}{'b' if box else ''}", lambda: window(self.st, shut, state=state, seed=s, box=box), p, z, n)
        self.D.taken.append((*p, 46, z - 6, z + 72))

    def roofs(self, walls, low=180, high=380, deep=120, chimneys=.5, all_=False, rafters=True, under=True):
        """Roof planes behind every wall that ends at the sky. A small `deep` gives a coping of tiles for flat roofs; all_: also around the roofs one walks on. rafters=False: no rafter ends, for eaves far above everybody. under=False: no underside, for houses that rise over lower streets: from there one would see it hang in the sky."""
        w, st = self.w, self.st
        F = {}
        for a, b, lo, hi, tex, q, home, n in w.fronts(1):
            if q.open and tex in walls and hi == q.z1 and low < hi - max(q.z0, 0) < high and (q.rank or all_):
                F.setdefault((home, hi), {})[tuple(a)] = (a, b, n)
        street = shapely.union_all([a.poly for a in w.areas2 if a.open and a.rank])
        stacks, G_ = [0, 0], 16
        x0, y0, x1, y1 = (int(v) for v in street.bounds)
        gx, gy = np.arange(x0 - 200, x1 + 200, G_), np.arange(y0 - 200, y1 + 200, G_)
        inn_ = shapely.contains_xy(street, *np.meshgrid(gx, gy, indexing="ij"))
        away = ndimage.distance_transform_edt(~inn_) * G_                              # how far every spot of the plan lies from the nearest street
        eyes_ = np.argwhere(inn_)[::37]
        eyes_ = np.stack([gx[eyes_[:, 0]], gy[eyes_[:, 1]]], 1).astype(float)

        def behind(p, z, n, hi):
            """Roof planes are only drawn from their street side. Does somebody in another street see the foot of a chimney at p over the roofs in between?"""
            E = eyes_[((eyes_ - p) @ n < 0) & (np.hypot(*(eyes_ - p).T) < 2600)]
            if not len(E):
                return False
            t = np.linspace(.02, .985, 90)[None, :, None]
            P = E[:, None] * (1 - t) + p * t
            d = away[((P[..., 0] - gx[0]) / G_).astype(int).clip(0, len(gx) - 1), ((P[..., 1] - gy[0]) / G_).astype(int).clip(0, len(gy) - 1)]
            top = np.where(d <= 0, -999, np.where(d < deep, hi - 11 + (st.out + d) * st.slope, hi))
            return bool((top < 54 + (z + 6 - 54) * t[..., 0]).all(1).any())
        tris = 0
        for (home, hi), S in sorted(F.items(), key=lambda t: str(t[0])):
            ends = {tuple(v[1]): v for v in S.values()}
            chains, left = [], dict(S)
            while left:
                k = next((k for k in left if k not in ends), next(iter(left)))
                c = []
                while k in left:
                    c.append(left.pop(k))
                    k = tuple(c[-1][1])
                chains.append(c)
            for c in chains:
                room = deep
                for a, b, n in c:                                                # half of the way to the street behind: there the two planes meet in a ridge
                    if math.dist(a, b) < 40:
                        continue
                    for t in range(24, deep * 2 + 8, 12):
                        if any(r[2].open for r in w.heights(*((a + b) / 2 - n * t))):
                            room = min(room, t / 2)
                            break
                shut_ = tuple(c[-1][1]) == tuple(c[0][0])
                off = []
                for i in range(len(c) + 1):
                    n1 = c[i - 1][2] if i or shut_ else None
                    n2 = c[i % len(c)][2] if i < len(c) or shut_ else None
                    n1, n2 = n2 if n1 is None else n1, n1 if n2 is None else n2
                    v = (n1 + n2) / max(.35, 1 + n1 @ n2)
                    off.append(v)
                V = [f[0] for f in c] + [c[-1][1]]
                far = []                                                         # how deep each corner of the ridge lies: never deeper than half of the way to any street
                for v, o in zip(V, off):
                    t = room
                    while t > 6 and street.distance(Point(*(v - o * t))) < t * .97:
                        t -= 4
                    far.append(t)
                inn = [v - o * t for v, o, t in zip(V, off, far)]
                up_ = [hi - 11 + (st.out + t) * st.slope for t in far]
                run = 0
                for i, (a, b, n) in enumerate(c):
                    mid = (a + b) / 2
                    m = Mesh()
                    s, u_ = m.skin("rooftile", st.tiles), m.skin("post", st.beam)
                    d = (b - a) / math.dist(a, b)
                    at = lambda p, v, o, z: (*(p + v * o - mid), z - hi)  # noqa: E731, B023
                    o, ze = st.out, hi - 11
                    E = [at(a, off[i], o, ze), at(b, off[i + 1], o, ze), (*(inn[i + 1] - mid), up_[i + 1] - hi), (*(inn[i] - mid), up_[i] - hi)]
                    nn = unit((*(n * st.slope), 1))
                    U = [((run + np.dot(np.array(e[:2]) + mid - a, d)) / 300, 1 - k / 300) for e, k in zip(E, (0, 0, (o + far[i + 1]) * 1.14, (o + far[i]) * 1.14))]
                    q = [(E[k], nn, *U[k]) for k in (0, 3, 1, 2)]                 # a is on the right of who looks at the house
                    x, y, z = (np.array(q[k][0]) for k in range(3))
                    if np.cross(y - x, z - x)[2] < 0:
                        q = [q[1], q[0], q[3], q[2]]
                    m.strip(s, q)
                    L = math.dist(a, b)
                    side(m, s, at(b, off[i + 1], o, ze - 5), at(a, off[i], o, ze - 5), at(a, off[i], o, ze), at(b, off[i + 1], o, ze), (0, 0, L / 300, .03), (*n, 0))
                    if under:
                        side(m, u_, at(a, off[i], 0, ze - 4), at(a, off[i], o, ze - 5), at(b, off[i + 1], o, ze - 5), at(b, off[i + 1], 0, ze - 4), (0, 0, .25, L / 64), (*(n * .3), -.9))
                    run += L
                    for x in range(1, int(L // 56) if rafters else 0):                             # rafter ends under the eaves
                        p = a + d * L * x / int(L // 56)
                        P = [p + d * j + n * k - mid for j in (-3, 3) for k in (0, o - 4)]
                        z0, z1 = ze - 12 - hi, ze - 4 - hi
                        side(m, u_, (*P[1], z0), (*P[3], z0), (*P[3], z1), (*P[1], z1), (0, 0, .1, .12), (*n, 0))
                        side(m, u_, (*P[0], z0), (*P[1], z0), (*P[1], z1), (*P[0], z1), (0, 0, .3, .12), (*-d, 0))
                        side(m, u_, (*P[2], z0), (*P[3], z0), (*P[3], z1), (*P[2], z1), (0, 0, .3, .12), (*d, 0))
                    m.sun = .92
                    m.eyes = [(*((a + (b - a) * t + n * 30) - mid), -34) for t in (.06, .3, .5, .7, .94)]
                    name = f"roof_{home}_{round(mid[0])}_{round(mid[1])}"
                    flat = Mesh()
                    flat.skins, flat.strips = m.skins, {k: v[:2 if k == "rooftile" else 1] for k, v in m.strips.items()}
                    w.middle[name] = w.simple[name] = flat
                    w.model(name, m, float(mid[0]), float(mid[1]), hi)
                    tris += m.count()
                j = max(range(len(c)), key=lambda i: math.dist(*c[i][:2]))
                if room > 44 and math.dist(*c[j][:2]) > 170 and self.rnd.random() < chimneys:
                    ts = [.24, .76] if self.rnd.random() < .5 else [.76, .24]
                    for i, t in [(i, t) for i in sorted(range(len(c)), key=lambda i: -math.dist(*c[i][:2]))[:4] for t in (*ts, .5)]:
                        a, b, n = c[i]
                        in_ = .62 * (far[i] + (far[i + 1] - far[i]) * t)              # the ridge comes closer near a corner: the chimney stays on the tiles
                        p, z = a + (b - a) * t - n * in_, hi - 11 + (st.out + in_) * st.slope
                        if in_ < 20 or math.dist(a, b) < 130 or behind(p, z, n, hi):
                            continue
                        w.model(f"chimney{home}", lambda: chimney(st), float(p[0]), float(p[1]), z - 24, self.yaw(n))
                        w.simple[f"chimney{home}"] = w.shapes[f"chimney{home}"]
                        w.shapes[f"chimney{home}"].eyes = [(*(n * (in_ + 30)), -90)]                    # over its own street
                        stacks[0] += 1
                        break
                    else:
                        stacks[1] += 1
        print("roofs:", sum(len(v) for v in F.values()), "planes,", tris, "triangles,", stacks[0], "chimneys,", stacks[1], "left out: seen from behind they would hang in the air")

    def rooms(self, names=None, every=104, beams=True, skirt=9, least=90000):
        """Skirting boards along the walls and beams across the ceiling."""
        w, st, n_ = self.w, self.st, [0, 0]
        was, w.indoor = getattr(w, "indoor", False), True
        for a, b, lo, hi, tex, q, home, n in self.pieces:
            if not skirt or q.open or lo > q.z0 + 1 or names and q.name not in names or math.dist(a, b) < 14:
                continue
            L = round(math.dist(a, b))
            p = (a + b) / 2
            if L < 22 and any(math.dist(p, o[0]) < o[2] / 2 + L / 2 + 14 and abs(o[3] - q.z0) < 20 for o in self.over):
                continue                                                         # the door frame stands there

            k = math.ceil(L / 250)                                               # long walls in lengths, each belongs to its own part of the room
            L = round(L / k)

            def mesh(L=L):
                m = Mesh()
                block(m, m.skin("beam", st.beam.rotate(90, expand=True)), rect(-L / 2, 0, L / 2, skirt), 2.2, 1, 96)
                m.sun = .34
                m.eyes = [(L * t, 20, 20) for t in np.linspace(-.45, .45, max(3, L // 90))]
                return m
            for i in range(k):
                p = a + (b - a) * (i + .5) / k
                w.model(f"skirt{L}", mesh, float(p[0]), float(p[1]), q.z0, self.yaw(n))
                n_[0] += 1
        for r in w.areas2:
            if r.open or not beams or names and r.name not in names or r.poly.area < least:
                continue
            x0, y0, x1, y1 = r.poly.bounds
            ax = 0 if x1 - x0 > y1 - y0 else 1
            k = round((x1 - x0, y1 - y0)[ax] / every)
            W = round((y1 - y0, x1 - x0)[ax])

            def mesh(W=W):
                m = Mesh()
                m.board(m.skin("beam", st.beam.rotate(90, expand=True)), -W / 2, -5, -11, W / 2, 5, 0, "nsb", 128)
                m.sun = .34
                m.eyes = [(W * t, 24, -30) for t in (-.4, -.2, 0, .2, .4)]
                return m
            for i in range(1, k):
                c = (x0 + (x1 - x0) * i / k, (y0 + y1) / 2) if ax == 0 else ((x0 + x1) / 2, y0 + (y1 - y0) * i / k)
                d, best, run = np.array((0, 1) if ax == 0 else (1, 0)), (0, 0), None
                for t in [*range(-W // 2 + 2, W // 2 - 1, 4), None]:             # only under the ceiling of this room: a stair leaves a hole in it
                    if t is not None and any(h[2] is r for h in w.heights(*(np.array(c) + d * t))[:9]) and not any(h[2] is not r and h[0] < r.z1 - 20 < h[1] for h in w.heights(*(np.array(c) + d * t))):
                        run = t if run is None else run
                    elif run is not None:
                        best, run = max(best, (run, (t if t is not None else W // 2 + 2) - 4), key=lambda v: v[1] - v[0]), None
                W_ = round(best[1] - best[0]) + 4
                if W_ < 100:
                    continue
                if W_ > W - 12:
                    W_, best = W, (0, 0)
                c = np.array(c) + d * (best[0] + best[1]) / 2
                w.model(f"beam{W_}", lambda: mesh(W_), float(c[0]), float(c[1]), r.z1, 90 if ax == 0 else 0)  # noqa: B023
                n_[1] += 1
        w.indoor = was
        print("skirtings:", n_[0], "beams:", n_[1])


def chimney(st):
    m = Mesh()
    s = m.skin("dressed", st.stone)
    m.board(s, -15, -12, 0, 15, 12, 62, "nsew", 64), m.board(s, -18, -15, 62, 18, 15, 69, "nsewtb", 64)
    t = m.skin("rooftile", st.tiles)
    for x in (-7, 7):
        m.board(t, x - 4, -4, 69, x + 4, 4, 82, "nsew", 128)
    m.sun = .92
    return m
