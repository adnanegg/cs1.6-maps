"""joinery.py: what a joiner puts into a house. Real timber on inside walls (skirting, dado rail, studs, casings) and shelves filled with scanned things.

    kit.lodge() and kit.hut() call trim() for every room by themselves; walls() paints the matching wall texture."""
import math
import random
import numpy as np
from PIL import Image
import assets as A
import photo as F
from cabins import use
from mdl import Mesh

SIDES = {"south": ((1, 0), (0, 1)), "north": ((-1, 0), (0, -1)), "west": ((0, -1), (1, 0)), "east": ((0, 1), (-1, 0))}      # along the wall, into the room


def outline(P):
    """Convex outline of points in the plane."""
    P = sorted(set((round(x, 1), round(y, 1)) for x, y in P))

    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    return half(P) + half(P[::-1])


def wallpaper(upper, lower, light=1.0, colour=(1, 1, 1), low_light=1.0, low_colour=(1, 1, 1), dado=40, high=128, floor=48, turn=0, part=(0, 0, 1, .5)):
    """Inside wall for one floor, two texels per unit (use scale .5): `upper` above the rail, boards below it. Fits floors at `floor` + n * `high`."""
    a = np.array(F.surface(upper, 512, 256, light, colour, part=part, turn=turn)).astype(float)
    b = np.array(F.surface(lower, 512, 256, low_light, low_colour, part=(0, 0, 1, .5))).astype(float)
    y = (high - dado) * 2
    a[y:] = b[y:]
    a[y:y + 14] *= np.linspace(.5, 1, 14)[:, None, None]                                      # shade under the rail
    a[-24:] *= np.linspace(1, .72, 24)[:, None, None]
    a[28:52] *= np.linspace(.62, 1, 24)[:, None, None]                                        # and under the ceiling
    return Image.fromarray(np.roll(a, -2 * floor, 0).clip(0, 255).astype(np.uint8))


def openings(q, zones):
    """Where the walls of room q are open: (side, from, to, z0, z1), measured from the middle of the wall, along it."""
    out, cx, cy = [], (q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2
    for r in zones:
        if r is q or r.z1 <= q.z0 or r.z0 >= q.z1:
            continue
        for s, hit in (("south", r.y0 < q.y0 <= r.y1), ("north", r.y0 <= q.y1 < r.y1), ("west", r.x0 < q.x0 <= r.x1), ("east", r.x0 <= q.x1 < r.x1)):
            (ax, ay), _ = SIDES[s]
            lo, hi = (max(q.x0, r.x0) - cx, min(q.x1, r.x1) - cx) if ax else (max(q.y0, r.y0) - cy, min(q.y1, r.y1) - cy)
            if hit and hi - lo > 1:
                u = sorted((lo * (ax + ay), hi * (ax + ay)))
                out.append((s, round(u[0]), round(u[1]), round(max(0, r.z0 - q.z0)), round(min(q.z1, r.z1) - q.z0)))
    return sorted(out)


def key(dx, dy, gaps):
    import hashlib
    return hashlib.md5(repr((dx, dy, sorted(gaps))).encode()).hexdigest()[:9]


def lath(m, skin, a, b, wide, out, deep, rnd):
    """Board on a wall from a to b (its middle line): only the three sides that can be seen. wide: direction and half width; out: normal, deep: thickness."""
    a, b, w, n = (np.array(v, float) for v in (a, b, wide, out))
    d = n * deep
    hw = np.linalg.norm(w)
    k, ln = rnd.random() * .8, min(1.0, np.linalg.norm(b - a) / 190)
    v0 = rnd.random() * (1 - ln)
    t = max(.03, 2 * hw / 90)
    m.quad(skin, a - w + d, a + w + d, b + w + d, b - w + d, (k, v0 + ln, k + t, v0), n=n)
    for s in (-1, 1):
        p = [a + w * s, a + w * s + d, b + w * s + d, b + w * s]
        m.quad(skin, *(p if s > 0 else p[::-1]), (k, v0 + ln, k + .04, v0), n=w * s / hw)


def trim(dx, dy, h, gaps, rail=38, step=84, skin="timberd", seed=3):
    """Timber on the inside of a room dx x dy x h around its openings."""
    m, r = Mesh(), random.Random(seed + int(dx * 3 + dy))
    use(m, skin)
    for s, ((ax, ay), (nx, ny)) in SIDES.items():
        hl, off = (dx / 2, dy / 2) if ax else (dy / 2, dx / 2)
        P = lambda u, z: (ax * u - nx * off, ay * u - ny * off, z)  # noqa: E731
        N, U, Z = (nx, ny, 0), (ax, ay, 0), (0, 0, 1)
        mine = sorted((lo, hi, z0, z1) for q, lo, hi, z0, z1 in gaps if q == s)
        doors = [g for g in mine if g[2] < rail]
        runs, at = [], -hl
        for lo, hi, *_ in doors + [(hl, hl)]:
            if lo - at > 6:
                runs.append((at, lo))
            at = max(at, hi)
        for lo, hi in runs:
            for z, w, d in ((5, 5, 2.4), (rail, 2.6, 3.6), (h - 5, 5, 3)):
                lath(m, skin, P(lo, z), P(hi, z), np.multiply(Z, w), N, d, r)
            wins = [g for g in mine if g[2] >= rail and lo <= g[0] and g[1] <= hi]
            posts = {lo + 3, hi - 3}
            for g in wins:
                posts |= {g[0] - 3, g[1] + 3}
                lath(m, skin, P(g[0] - 7, min(h - 13, g[3] + 3)), P(g[1] + 7, min(h - 13, g[3] + 3)), np.multiply(Z, 3), N, 3.4, r)
            edges = sorted(posts)
            for a, b in zip(edges, edges[1:]):
                n = round((b - a) / step)
                if n > 1 and not any(g[0] < (a + b) / 2 < g[1] for g in wins):
                    posts |= {a + (b - a) * i / n for i in range(1, n)}
            for u in posts:
                if lo <= u <= hi:
                    lath(m, skin, P(u, rail + 2), P(u, h - 9), np.multiply(U, -3), N, 2.6, r)
    return m


def plank(m, skin, x0, y0, z0, x1, y1, z1, rnd):
    """Sawn board with its grain along the longest side."""
    lo, hi = np.array((x0, y0, z0), float), np.array((x1, y1, z1), float)
    g = int(np.argmax(hi - lo))
    k = rnd.random() * .5
    for ax in range(3):
        u, v = [i for i in range(3) if i != ax]
        for s in (0, 1):
            c = []
            for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                p = [0, 0, 0]
                p[ax], p[u], p[v] = (lo, hi)[s][ax], (lo, hi)[a][u], (lo, hi)[b][v]
                c.append(p)
            if (np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0]))[ax] > 0) != (s == 1):
                c = [c[1], c[0], c[3], c[2]]
            along = u if u == g or ax == g else v
            other = v if along == u else u
            uv = [(k + (p[other] - lo[other]) / 100, (p[along] - lo[along]) / 128) for p in c]
            n = [0, 0, 0]
            n[ax] = 1 if s else -1
            m.strip(skin, [(c[1], n, *uv[1]), (c[0], n, *uv[0]), (c[2], n, *uv[2]), (c[3], n, *uv[3])])


BOOKS = ((1.25, .9), (1.0, .35), (1.45, .55))


def bookcase(L, D, H, fill="books", seed=1, skin="timberd"):
    """Open case of thick boards, x along the wall, back at y = 0. fill: books or goods."""
    m, r = Mesh(), random.Random(seed)
    use(m, skin)
    b = lambda *a: plank(m, skin, *a, r)  # noqa: E731
    D -= BACK
    bays = max(1, round(L / 62))
    w = (L - 3) / bays
    for i in range(bays + 1):
        b(w * i, 0, 0, w * i + 3, D, H)
    b(-1.5, 0, H, L + 1.5, D + 1.5, H + 4), b(0, 0, 0, L, 1.2, H)
    rows = 4 if fill == "books" else 3
    pitch = (H - 7) / rows
    extra = []
    for j in range(rows):
        z = 5 + pitch * j
        b(3, 1, z - 3, L - 3, D - 1, z)
        for i in range(bays):
            x0, x1 = w * i + 4, w * (i + 1) - 1
            if fill == "books":
                full = r.uniform(.62, 1)
                lt, st = r.choice(BOOKS)
                hh = min(pitch - 6, r.uniform(14, 17))
                extra.append(A.fit("book_encyclopedia_set_01", 0, (x1 - x0) * full, D - 7, hh, at=(x0 if r.random() < .6 else x1 - (x1 - x0) * full, 2, z), size=128, light=lt, sat=st, tag=f"books{BOOKS.index((lt, st))}", turn=BOOKTURN))
            else:
                x = x0 + 1
                while x < x1 - 14:
                    n, k, a, c, e = r.choice((("cardboard_box_01", 0, 24, 18, 15), ("oil_tin", 0, 11, 8, 17), ("wooden_crate_02", 0, 26, 18, 14), ("cardboard_box_01", 0, 18, 18, 20)))
                    if x + a > x1:
                        break
                    extra.append(A.fit(n, k, a, min(c, D - 5), min(e, pitch - 6), at=(x, 3 + r.uniform(0, 2), z), size=128))
                    x += a + r.uniform(1, 7)
    m = A.join(m, *extra)
    for v in m.strips.values():
        for t in v:
            t[:] = [((c[0][0], c[0][1] + BACK, c[0][2]), *c[1:]) for c in t]
    return m


BOOKTURN = 180
BACK = 4                    # clear of the skirting and the dado rail
