"""cabins.py: river houses with a real timber frame. Walls stay map blocks (they carry shadows and stop bullets); everything that gives a house its
shape is one model: log posts, beams and braces, layered reed or tin roofs, shutters, door frames, railings, ladders."""
import math
import random
import numpy as np
from mdl import Mesh, unit
from PIL import Image
import photo as F


def _fringe(im, seed=1, deep=.30):
    """Lower edge of a course of reed: ragged, see-through."""
    a = np.array(im.convert("RGBA"))
    h, w = a.shape[:2]
    r = np.random.default_rng(seed)
    n = np.convolve(np.tile(r.random(w), 3), np.ones(3) / 3, "same")[w:2 * w] * .6 + r.random(w) * .4
    n = (n - n.min()) / np.ptp(n)
    y = np.arange(h)[:, None] / h
    a[..., 3] = np.where(y > 1 - deep * n[None], 0, 255)
    shade = np.clip(1.08 - .16 * np.clip((.24 - y) / .24, 0, 1) - .12 * np.clip((y - .8) / .2, 0, 1), 0, 1.2)       # the course above throws shade
    a[..., :3] = (a[..., :3] * shade[..., None]).clip(0, 255)
    return Image.fromarray(a, "RGBA")


SKINS = {
    "timber": lambda: F.surface("rough_wood", 256, 256, .82, (1.06, 1, .9)),
    "timberd": lambda: F.surface("weathered_planks", 256, 256, 1.05, (1.05, 1, .92)),
    "logs": lambda: F.surface("bark_brown_01", 128, 256, .8, part=(.3, 0, .8, 1), sat=.7),
    "reedcut": lambda: _fringe(F.surface("reed_roof_04", 256, 128, 1.0, (1, .97, .88), part=(0, .15, 1, .65))),
    "reedcut2": lambda: _fringe(F.surface("reed_roof_03", 256, 128, 1.0, (1.05, 1, .85), part=(0, .4, 1, .9)), 4),
    "tinold": lambda: F.surface("rusty_corrugated_iron", 128, 128, 1.35, (1, 1.05, 1.05), .62, part=(0, 0, .5, .5)),
    "tingrey": lambda: F.surface("worn_corrugated_iron", 128, 128, .92, part=(0, 0, .5, .5)),
    "shutter": lambda: F.surface("green_rough_planks", 128, 128, 1.0, part=(0, 0, .6, .6), turn=1),
    "shutterb": lambda: F.surface("blue_painted_planks", 128, 128, 1.05, part=(0, 0, .6, .6), turn=1),
    "shuttern": lambda: F.surface("weathered_brown_planks", 128, 128, 1.1, part=(0, 0, .6, .6), turn=1),
    "pane": lambda: F.dyed("rough_linen", (34, 44, 46), 32, 32)}
DONE = {}


def use(m, *names):
    for n in names:
        if n not in DONE:
            DONE[n] = SKINS[n]()
        m.skin(n, DONE[n])


def beam(m, skin, a, b, w=6, t=6, rnd=None, roll=(0, 0, 1), ends=False):
    """Sawn timber from a to b, w wide and t thick; the grain runs along it."""
    a, b = np.array(a, float), np.array(b, float)
    d = unit(b - a)
    r = np.array(roll, float)
    if abs(d @ unit(r)) > .95:
        r = np.array((1., 0, 0))
    s = unit(np.cross(d, r))
    u = np.cross(s, d)
    k = (rnd or random).random() * .82
    ln = min(1.0, np.linalg.norm(b - a) / 190)
    v0 = (rnd or random).random() * (1 - ln)
    c = [s * w / 2 * i + u * t / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]
        n = unit(p + q)
        wide = (w if i % 2 == 0 else t) / 90
        m.strip(skin, [(a + q, n, k + wide, v0 + ln), (a + p, n, k, v0 + ln), (b + q, n, k + wide, v0), (b + p, n, k, v0)])
    if ends:
        m.quad(skin, a + c[0], a + c[1], a + c[2], a + c[3], (k, 0, k + .08, .08)), m.quad(skin, b + c[3], b + c[2], b + c[1], b + c[0], (k, 0, k + .08, .08))


def log(m, a, b, r=5.5, sides=6, taper=.88, caps=True):
    m.tube("logs", [a, b], (r, r * taper), sides, .9, max(1, np.linalg.norm(np.subtract(b, a))), "timber" if caps else None)


def slope(m, skin, a, b, c, d, rows, rnd, lap=1.32, lift=5.0, piece=120, wob=2.5):
    """Roof side covered in courses. a, b: the eave from left to right seen from outside; d, c: the ridge above them."""
    a, b, c, d = (np.array(p, float) for p in (a, b, c, d))
    n = unit(np.cross(b - a, d - a))
    cols = max(1, round(np.linalg.norm(b - a) / piece))
    jit = {}

    def at(u, v, up):
        k = (round(u * cols), round(v * rows * 4))
        if k not in jit:
            jit[k] = (rnd.uniform(-wob, wob), rnd.uniform(-wob, wob))
        p = (a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v
        p[2] -= math.sin(math.pi * u) * 3.5 * v                              # an old ridge sags a little
        return p + n * (up + jit[k][0]) + (0, 0, jit[k][1] * .5)
    for i in range(rows):
        v0, v1 = i / rows, min(1.0, (i + lap) / rows)
        for j in range(cols):
            u0, u1 = j / cols, (j + 1) / cols
            f = (j + i) % 2
            m.quad(skin, at(u0, v0, lift + .5), at(u1, v0, lift + .5), at(u1, v1, 1), at(u0, v1, 1), (f, 0, 1 - f, 1), n=unit(n + (0, 0, .25)))


def tin(m, skin, a, b, c, d, rnd, wide=44):
    """Corrugated sheets, two rows, not quite straight."""
    a, b, c, d = (np.array(p, float) for p in (a, b, c, d))
    n, L = unit(np.cross(b - a, d - a)), np.linalg.norm(b - a)
    cols = max(2, round(L / wide))
    e, up = (b - a) / L, unit(d - a)
    for r_, (v0, v1, z) in enumerate(((0, .56, 0), (.48, 1.0, 1.6))):
        for j in range(cols):
            u0, u1 = j / cols, (j + 1) / cols + .012
            s, o = rnd.uniform(-3, 3), rnd.uniform(0, 1.4)
            P = [(a + (b - a) * u) * (1 - v) + (d + (c - d) * u) * v + n * (z + o + (j % 2) * .8) + up * s for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            f = rnd.random() < .5
            q = skin if rnd.random() < .72 else {"tinold": "tingrey", "tingrey": "tinold"}[skin]
            m.quad(q, *P, (1, 0, 0, 1) if f else (0, 0, 1, 1), n=n)
            m.quad(q, P[1] - n, P[0] - n, P[3] - n, P[2] - n, (0, 0, 1, 1), n=-n)


def shutter(m, skin, hinge, along, out, w, h, open_=70):
    """Board shutter on side hinges, standing open."""
    p, a, o = np.array(hinge, float), np.array(along, float), np.array(out, float)
    g = math.radians(180 - open_)
    d = a * math.cos(g) + o * math.sin(g)
    n = unit(np.cross(d, (0, 0, 1)))
    q = [p, p + d * w, p + d * w + (0, 0, h), p + (0, 0, h)]
    m.quad(skin, *[v + n * 1 for v in q], n=n), m.quad(skin, *[v - n * 1 for v in (q[1], q[0], q[3], q[2])], n=-n)


SIDES = {"south": ((1, 0, 0), (0, -1, 0)), "north": ((-1, 0, 0), (0, 1, 0)), "west": ((0, -1, 0), (-1, 0, 0)), "east": ((0, 1, 0), (1, 0, 0))}


def cabin(a, b, h, doors, roof="reed", wood="timber", shut="shutter", rise=70, eave=30, under=60, rails=(), ledge=34, seed=1, far=0):
    """House of a x b with its floor at z = 0; the ridge runs along the longer side. `doors` as for the walls: side -> 'door' or 'window'."""
    m, r = Mesh(), random.Random(seed)
    use(m, wood, "timber", "logs", "reedcut", "reedcut2", "tinold", "tingrey", shut)
    X, Y = a / 2, b / 2
    turn = a < b
    A, B = (Y, X) if turn else (X, Y)                                        # half length along the ridge, half width
    P = (lambda x, y, z: (-y, x, z)) if turn else (lambda x, y, z: (x, y, z))
    top, k = h, rise / B
    low = top - eave * k
    ov = 26
    for s in (-1, 1):                                                        # roof
        q = [P(-s * -(A + ov) * -1, s * -(B + eave), low), P(s * (A + ov), s * -(B + eave), low), P(s * (A + ov), 0, top + rise), P(-s * (A + ov), 0, top + rise)]
        q[0] = P(-s * (A + ov), s * -(B + eave), low)
        if roof == "reed":
            slope(m, "reedcut", *q, 1 if far > 1 else 4, r, piece=400 if far > 1 else 210 if far else 105, lift=2.5)
        elif far > 1:
            m.quad("tinold" if roof == "rust" else "tingrey", *q)
        else:
            tin(m, "tinold" if roof == "rust" else "tingrey", *q, r)
        if roof == "reed" and not far:                                       # what you see from below
            w = [np.array(v, float) - (0, 0, 3) for v in q]
            m.quad("timberd" if "timberd" in m.skins else "timber", w[1], w[0], w[3], w[2], (0, 0, 1, 1))
    if far > 1:
        for sx in (-1, 1):
            for sy in (-1, 1):
                m.board(wood, sx * X - 4, sy * Y - 4, -under, sx * X + 4, sy * Y + 4, h, "nsew", 256)
        return m
    if roof == "reed":                                                       # ridge: a saddle of reed held down by crossed poles
        for s in (-1, 1):
            slope(m, "reedcut2", P(-s * (A + ov + 3), -s * 27, top + rise - 27 * k + 7), P(s * (A + ov + 3), -s * 27, top + rise - 27 * k + 7), P(s * (A + ov + 3), 0, top + rise + 9), P(-s * (A + ov + 3), 0, top + rise + 9), 1, r, 1, 1, 90)
        n = max(3, round(2 * A / 62))
        for i in range(0 if far else n):
            x = -A - ov + 16 + (2 * (A + ov) - 32) * i / (n - 1)
            for s in (-1, 1):
                m.tube("logs", [P(x + 3 * s, -s * 30, top + rise - 30 * k + 10), P(x - 3 * s, s * 9, top + rise + 21)], (2, 1.6), 3, .5)
    else:
        beam(m, "timber", P(-A - ov, 0, top + rise + 3), P(A + ov, 0, top + rise + 3), 9, 3, r)
    for sx in (-1, 1):                                                       # gables: bargeboards, king post, tie beam
        x = sx * (A + ov - 3)
        for sy in (-1, 1):
            beam(m, wood, P(x, sy * (B + eave), low - 1), P(x, 0, top + rise - 1), 3, 8, r)
        beam(m, wood, P(sx * (A + 3), -B - 8, top - 3), P(sx * (A + 3), B + 8, top - 3), 6, 8, r, ends=True)
        beam(m, wood, P(sx * (A + 3), 0, top), P(sx * (A + 3), 0, top + rise - 4), 6, 6, r)
        for sy in () if far else (-1, 1):
            beam(m, wood, P(sx * (A + 3), sy * B * .55, top), P(sx * (A + 3), sy * 5, top + rise * .52), 4, 5, r)
    n = max(3, round(2 * A / 58))
    for i in range(0 if far else n):                                                       # rafter tails under the eaves
        x = -A + 2 * A * i / (n - 1)
        for sy in (-1, 1):
            beam(m, wood, P(x, sy * (B - 8), top + 8 * k - 7), P(x, sy * (B + eave - 3), low - 5), 5, 6, r, ends=True)
    for sy in (-1, 1):
        beam(m, wood, P(-A - 12, sy * (B + 3), top - 5), P(A + 12, sy * (B + 3), top - 5), 6, 8, r, ends=True)
    for sx in (-1, 1):                                                       # corner posts, from the water to the roof
        for sy in (-1, 1):
            log(m, (sx * (X + 1), sy * (Y + 1), -under), (sx * (X + 1), sy * (Y + 1), h - 2), 7, 7, .9, False)
    for side, ((ax, ay, _), (ox, oy, _)) in SIDES.items():
        half, off = (X, Y) if ax else (Y, X)
        at = lambda t, o, z: (ax * t + ox * (off + o), ay * t + oy * (off + o), z)  # noqa: E731
        beam(m, wood, at(-half, 1.5, 3), at(half, 1.5, 3), 4, 7, r) if doors.get(side) != "door" else [beam(m, wood, at(s * half, 1.5, 3), at(s * 32, 1.5, 3), 4, 7, r) for s in (-1, 1)]
        kind = doors.get(side)
        if kind == "door":
            for s in (-1, 1):
                beam(m, "timber", at(s * 31, 1, 0), at(s * 31, 1, 99), 7, 5, r, (ox, oy, 0))
                beam(m, "timber", at(s * 31, -7, 0), at(s * 31, -7, 99), 7, 3, r, (ox, oy, 0))
            beam(m, "timber", at(-40, 1.5, 99), at(40, 1.5, 99), 6, 8, r, ends=True)
        elif kind == "window":
            for s in (-1, 1):
                beam(m, "timber", at(s * 26, 1, 40), at(s * 26, 1, 90), 6, 5, r, (ox, oy, 0))
                shutter(m, shut, at(s * 29, 2.5, 41), (-s * ax, -s * ay, 0), (ox, oy, 0), 26, 48, 172 if s > 0 else 158)
            beam(m, "timber", at(-33, 2, 91), at(33, 2, 91), 6, 5, r, ends=True)
            beam(m, "timber", at(-35, 4, 40), at(35, 4, 40), 11, 3, r, ends=True)
        else:                                                                # blind wall: a diagonal brace keeps it upright
            beam(m, wood, at(-half + 8, 1.5, 8), at(half * .1, 1.5, h - 10), 5, 4, r, (ox, oy, 0))
            beam(m, wood, at(half - 8, 1.5, 8), at(half * -.1, 1.5, h - 10), 5, 4, r, (ox, oy, 0))
        if under > 30 and not far:                                                       # cross braces in the water
            beam(m, wood, at(-half, 1, -under + 14), at(half * .2, 1, -9), 3, 6, r), beam(m, wood, at(half, 3, -under + 14), at(-half * .2, 3, -9), 3, 6, r)
        if side in rails:
            e = off + ledge - 5
            q = lambda t, z: (ax * t + ox * e, ay * t + oy * e, z)  # noqa: E731
            L = half + ledge - 5
            for t in np.linspace(-L, L, max(2, round(2 * L / 74)) + 1):
                log(m, q(t, -8), q(t, 37), 3, 5, .9)
            log(m, q(-L - 6, 36), q(L + 6, 35), 2.6, 5, .9), log(m, q(-L - 6, 19), q(L + 6, 18), 2, 5, .9)
    for s in (-1, 1):                                                        # edge of the floor
        beam(m, wood, (-X - ledge, s * (Y + ledge + 1), -5), (X + ledge, s * (Y + ledge + 1), -5), 3, 9, r)
        beam(m, wood, (s * (X + ledge + 1), -Y - ledge, -5), (s * (X + ledge + 1), Y + ledge, -5), 3, 9, r)
    return m


def steps(n=5, wide=60, rise=14, run=16):
    """Wooden stairs between two stringers, going up along x."""
    m, r = Mesh(), random.Random(n)
    use(m, "timber")
    for i in range(n):
        beam(m, "timber", (run * (i + .5), -wide / 2, rise * (i + 1) - 1.5), (run * (i + .5), wide / 2, rise * (i + 1) - 1.5), run + 2, 3, r)
    for s in (-1, 1):
        beam(m, "timber", (-4, s * wide / 2, 2), (run * n, s * wide / 2, rise * n), 4, 13, r)
    return m


def spots(plan, cell=40):
    """Doors and windows in the outer walls of a floor plan of flats.py: [(side, middle along that side, width, letter)], the house centred on 0."""
    R = plan.strip("\n").split("\n")
    W, H = len(R[0]), len(R)
    out = []
    for side, line in (("north", R[0][::-1]), ("south", R[-1]), ("west", "".join(r[0] for r in R)), ("east", "".join(r[-1] for r in R)[::-1])):
        i = 0
        while i < len(line):
            j = i
            while j < len(line) and line[j] == line[i]:
                j += 1
            if line[i] in "EWwN":
                out.append((side, ((i + j) / 2 - len(line) / 2) * cell, (j - i) * cell, line[i]))
            i = j
    return out


def lodge(a, b, floors, h=252, rise=330, over=70, base=46, porch=(), seed=3, far=0, fh=128, dormers=(-330, 330), ground=-8):
    """Big timber house of two floors around walls of a x b: posts, belts, shutters, small roofs over the doors, a porch and one huge reed roof."""
    m, r = Mesh(), random.Random(seed)
    use(m, "timber", "timberd", "logs", "reedcut", "reedcut2", "shutter", "shuttern")
    X, Y = a / 2, b / 2
    ov, low, half = 60, h - 10, Y + over
    top = low + rise
    k = rise / half
    for s in (-1, 1):
        q = ((-s * (X + ov), -s * half, low), (s * (X + ov), -s * half, low), (s * (X + ov), 0, top), (-s * (X + ov), 0, top))
        slope(m, "reedcut", *q, (9, 5, 2)[far], r, lap=1.3, lift=(3.5, 3, 3)[far], piece=(230, 460, 900)[far], wob=3)
        if far < 2:
            slope(m, "reedcut2", (-s * (X + ov + 4), -s * 50, top - 50 * k + 11), (s * (X + ov + 4), -s * 50, top - 50 * k + 11), (s * (X + ov + 4), 0, top + 13), (-s * (X + ov + 4), 0, top + 13), 1, r, 1, 2, 170)
    if far > 1:
        return m
    for i in range(0 if far else 9):
        x = -X - 20 + (a + 40) * i / 8
        for s in (-1, 1):
            m.tube("logs", [(x + 5 * s, -s * 56, top - 56 * k + 14), (x - 5 * s, s * 18, top + 36)], (3.4, 2.6), 4, .5)
    for sx in (-1, 1):                                                       # gable: heavy bargeboards, a truss in front of the boards, purlins that stick out
        x = sx * (X + ov - 4)
        for sy in (-1, 1):
            beam(m, "timber", (x, sy * half, low - 2), (x, 0, top - 2), 5, 17, r)
            for t in () if far else (.12, .5, .88):
                y, z = sy * half * (1 - t), low + rise * t - 12
                beam(m, "timber", (sx * X, y, z), (sx * (X + ov - 6), y, z), 9, 9, r, ends=True)
                beam(m, "timber", (sx * (X + 2), y, z - 42), (sx * (X + 38), y, z - 5), 6, 6, r, (0, 1, 0))
        g = sx * (X + 4)
        beam(m, "timber", (g, -Y - 30, h + 2), (g, Y + 30, h + 2), 9, 14, r, ends=True)
        beam(m, "timber", (g, -Y * .5, h + rise * .42), (g, Y * .5, h + rise * .42), 8, 11, r)
        beam(m, "timber", (g, 0, h), (g, 0, top - 14), 10, 8, r, (sx, 0, 0))
        for sy in () if far else (-1, 1):
            beam(m, "timber", (g, sy * Y * .5, h), (g, sy * Y * .5, h + rise * .42), 9, 7, r, (sx, 0, 0))
            beam(m, "timber", (g, sy * Y * .72, h + 4), (g, sy * Y * .5, h + rise * .38), 7, 6, r, (sx, 0, 0))
            beam(m, "timber", (g, sy * Y * .46, h + rise * .45), (g, sy * 8, h + rise * .74), 7, 6, r, (sx, 0, 0))
            c = sy * Y * .25                                                 # attic shutters
            m.quad("shutter", *[(sx * (X + 3), c - sx * 24 * u, h + z) for u, z in ((-1, 34), (1, 34), (1, 96), (-1, 96))], n=(sx, 0, 0), both=True)
            for u in (-27, 27):
                beam(m, "timber", (g, c + u, h + 28), (g, c + u, h + 102), 6, 5, r, (sx, 0, 0))
            for z in (30, 100):
                beam(m, "timber", (g + sx, c - 34, h + z), (g + sx, c + 34, h + z), 6, 6, r, ends=True)
    holes = [(f, *q) for f, plan in enumerate(floors) for q in spots(plan)]
    for side, ((ax, ay, _), (ox, oy, _)) in SIDES.items():
        hl, off = (X, Y) if ax else (Y, X)
        at = lambda t, o, z: (ax * t + ox * (off + o), ay * t + oy * (off + o), z)  # noqa: E731
        mine = [q for q in holes if q[1] == side]
        n = round(2 * hl / 190)
        cut = sorted((q[2] - q[3] / 2 - 7, q[2] + q[3] / 2 + 7) for q in mine if q[0] == 0 and q[4] == "E")
        p = -hl
        for lo, hi in cut + [(hl, hl)]:                                      # sill beam on the stones, open at the doors
            if lo - p > 20:
                beam(m, "timber", at(p, 5, base + 1), at(lo, 5, base + 1), 12, 6, r)
            p = hi
        beam(m, "timber", at(-hl - 8, 3, fh - 6), at(hl + 8, 3, fh - 6), 8, 13, r, ends=True)
        beam(m, "timber", at(-hl - 8, 3, h - 9), at(hl + 8, 3, h - 9), 8, 13, r, ends=True)
        for f, (z0, z1) in enumerate(((base + 3, fh - 12), (fh, h - 14))):
            for i in range(1, n):
                t = -hl + 2 * hl * i / n
                if all(abs(t - q[2]) > q[3] / 2 + 22 for q in mine if q[0] == f):
                    beam(m, "timber", at(t, 3, z0), at(t, 3, z1), 9, 7, r, (ox, oy, 0))
                    if f and not far and i % 2:                              # crossed braces between some of the posts
                        w = 2 * hl / n
                        if all(abs(t + w / 2 - q[2]) > q[3] / 2 + w / 2 for q in mine if q[0] == f):
                            beam(m, "timber", at(t + 5, 2, z0 + 3), at(t + w - 5, 2, z1 - 3), 6, 4, r, (ox, oy, 0)), beam(m, "timber", at(t + w - 5, 2, z0 + 3), at(t + 5, 2, z1 - 3), 6, 4, r, (ox, oy, 0))
        for f, _, t, w, c in mine:
            z = f * fh
            if c in "Ww":
                for s in (-1, 1):
                    beam(m, "timber", at(t + s * (w / 2 + 3), 2, z + 38), at(t + s * (w / 2 + 3), 2, z + 100), 7, 6, r, (ox, oy, 0))
                    shutter(m, "shutter", at(t + s * (w / 2 + 7), 4, z + 40), (-s * ax, -s * ay, 0), (ox, oy, 0), min(w * .5, 34), 58, 174 if s > 0 else 162)
                beam(m, "timber", at(t - w / 2 - 12, 4, z + 101), at(t + w / 2 + 12, 4, z + 101), 9, 7, r, ends=True)
                beam(m, "timber", at(t - w / 2 - 12, 6, z + 38), at(t + w / 2 + 12, 6, z + 38), 13, 4, r, ends=True)
            else:
                for s in (-1, 1):
                    beam(m, "timber", at(t + s * (w / 2 + 4), 4, z + (0 if f == 0 else 2)), at(t + s * (w / 2 + 4), 4, z + 104), 10, 9, r, (ox, oy, 0))
                beam(m, "timber", at(t - w / 2 - 16, 5, z + 109), at(t + w / 2 + 16, 5, z + 109), 11, 10, r, ends=True)
            if c == "N":                                                     # balcony: log rail and struts
                q0, q1 = t - w / 2 - 46, t + w / 2 + 46
                for p in np.linspace(q0, q1, 7):
                    log(m, at(p, 86, z - 10), at(p, 86, z + 40), 3.6, 5, .9)
                for zz in (38, 22):
                    log(m, at(q0 - 8, 86, z + zz), at(q1 + 8, 86, z + zz), 3, 5, .95)
                    for p in (q0, q1):
                        log(m, at(p, 0, z + zz), at(p, 90, z + zz), 3, 5, .95)
                for p in (q0, q1, t - w / 2, t + w / 2):
                    beam(m, "timber", at(p, 2, z - 60), at(p, 80, z - 15), 8, 8, r, (ax, ay, 0))
                beam(m, "timber", at(q0 - 4, 87, z - 9), at(q1 + 4, 87, z - 9), 5, 10, r, ends=True)
        doors = [q for q in mine if q[0] == 0 and q[4] == "E"]
        runs = [(-hl + 12, hl - 12)] if side in ("west", "east") else [(q[2] - q[3] / 2 - 60, q[2] + q[3] / 2 + 60) for q in doors] if side == "north" else []
        for p0, p1 in runs:                                                  # small roof between the floors
            z0, z1, o = fh - 16, fh + 26, 84
            slope(m, "reedcut", at(p0 - 12, o, z0), at(p1 + 12, o, z0), at(p1 + 4, 2, z1), at(p0 - 4, 2, z1), 1 if far else 2, r, lap=1.35, lift=3, piece=170, wob=2)
            m.quad("timberd", at(p1 + 10, o - 2, z0 - 2), at(p0 - 10, o - 2, z0 - 2), at(p0 - 4, 2, z1 - 5), at(p1 + 4, 2, z1 - 5), (0, 0, 1, 1))
            beam(m, "timber", at(p0 - 6, o - 14, z0 - 1), at(p1 + 6, o - 14, z0 - 1), 6, 7, r, ends=True)
            for p in np.linspace(p0, p1, max(2, round((p1 - p0) / 200) + 1)):
                if all(abs(p - q[2]) > q[3] / 2 + (4 if q[4] == "E" else 44) for q in mine if q[0] == 0):
                    beam(m, "timber", at(p, 4, z0 - 58), at(p, o - 16, z0 - 7), 7, 7, r, (ax, ay, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            log(m, (sx * (X + 3), sy * (Y + 3), ground), (sx * (X + 3), sy * (Y + 3), h + 4), 13, 8, .9, False)
    for x in () if far else np.arange(-X - 30, X + 31, (a + 60) / 26):       # rafter tails
        for s in (-1, 1):
            beam(m, "timber", (x, s * (Y - 4), h + (over + 4) * k - 24), (x, s * (half - 6), low - 5), 7, 9, r, ends=True)
    for sy, posts, gap in porch:                                             # posts under the eaves: struts up, rail between
        y = sy * (Y + over - 16)
        beam(m, "timber", (-X - 50, y, low - 8), (X + 50, y, low - 8), 10, 12, r, ends=True)
        for x in posts:
            for s in (-1, 1):
                beam(m, "timber", (x, y, low - 62), (x + s * 46, y, low - 14), 6, 7, r, (0, 1, 0))
        for p, q in zip(posts, posts[1:]):
            if gap[0] < (p + q) / 2 < gap[1] or far:
                continue
            for z in (36, 19):
                log(m, (p, y, z), (q, y, z), 3, 5, .97)
    for x in dormers:                                                        # small gables in the south slope
        y0, w, z0 = -Y * .62, 62, low + (half - Y * .62) * k
        zt = z0 + 76
        back = lambda z: -(half - (z - low) / k)  # noqa: E731
        m.quad("timberd", (x - w, y0, z0 - 6), (x + w, y0, z0 - 6), (x + w, y0, zt), (x - w, y0, zt), (0, 0, 1, .7), n=(0, -1, 0))
        m.quad("timberd", (x - w, y0, zt), (x + w, y0, zt), (x, y0, zt + 46), (x, y0, zt + 46), (0, 0, 1, .4), n=(0, -1, 0))
        for s in (-1, 1):
            q = [(x + s * w, y0, z0 - 6), (x + s * w, y0, zt), (x + s * w, back(zt), zt), (x + s * w, back(zt), zt)]
            m.quad("timberd", *(q if s < 0 else q[::-1]), (0, 0, 1, 1), n=(s, 0, 0))
            e, f = x + s * (w + 26), zt - 18
            q = ((e, y0 - 30, f), (e, back(f) + 6, f), (x, back(zt + 50) + 6, zt + 50), (x, y0 - 30, zt + 50))
            slope(m, "reedcut", *(q if s > 0 else (q[1], q[0], q[3], q[2])), 2, r, lap=1.3, lift=3, piece=170, wob=2)
            beam(m, "timber", (e, y0 - 28, f), (x, y0 - 28, zt + 50), 4, 11, r)
            beam(m, "timber", (x + s * w, y0 - 2, z0), (x + s * w, y0 - 2, zt), 8, 7, r, (0, 1, 0))
            shutter(m, "shutter", (x + s * 27, y0 - 5, z0 + 14), (-s, 0, 0), (0, -1, 0), 26, 50, 170)
            beam(m, "timber", (x + s * 25, y0 - 3, z0 + 10), (x + s * 25, y0 - 3, z0 + 66), 5, 6, r, (0, 1, 0))
        for z in (12, 66):
            beam(m, "timber", (x - 32, y0 - 4, z0 + z), (x + 32, y0 - 4, z0 + z), 8, 5, r, ends=True)
        use(m, "pane")
        m.quad("pane", (x - 24, y0 - 1, z0 + 12), (x + 24, y0 - 1, z0 + 12), (x + 24, y0 - 1, z0 + 64), (x - 24, y0 - 1, z0 + 64), n=(0, -1, 0))
    return buried(m, X, Y, h)


def buried(m, X, Y, h):
    """Drop the faces that lie against or inside the walls."""
    n = 0
    for k, v in m.strips.items():
        keep = [s for s in v if not all(abs(c[0][0]) <= X + .6 and abs(c[0][1]) <= Y + .6 and c[0][2] <= h for c in s)]
        n += len(v) - len(keep)
        v[:] = keep
    return m


def joists(dx, dy, h, step=128, size=(9, 8), door=False):
    """Inside of a room of dx x dy: beams under the ceiling; `door`: the lining of a passage through a wall instead."""
    m, r = Mesh(), random.Random(int(dx * 7 + dy))
    use(m, "timber")
    w, t = size
    if door:
        for s in (-1, 1):                                                    # passage along y, dx wide
            y = s * (dy / 2 + 1.5)
            for x in (-1, 1):
                beam(m, "timber", (x * (dx / 2 + 3), y, 0), (x * (dx / 2 + 3), y, h + 6), 9, 3, r, (0, 1, 0))
            beam(m, "timber", (-dx / 2 - 11, y, h + 4), (dx / 2 + 11, y, h + 4), 4, 9, r, ends=True)
        return m
    L, W = max(dx, dy), min(dx, dy)
    P = (lambda u, v, z: (u, v, z)) if dx >= dy else (lambda u, v, z: (-v, u, z))
    n = max(2, round(L / step))
    for i in range(1, n):
        u = -L / 2 + L * i / n
        beam(m, "timber", P(u, -W / 2, h - t / 2), P(u, W / 2, h - t / 2), w, t, r)
    return m
