"""lofoten.py: a fishing village in the snow: painted timber houses with real rooms, racks full of dried cod, smacks, jetties.

House(w, x, y, yaw, a, b, z, ...) is bent out of blocks at any angle: boarded walls with real openings, a steep roof under snow, floors, inner walls,
and one model with everything white on it (corner boards, barge boards, window casings, doorposts). House places are (u, v): u along the ridge, v across."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets as A
import photo as F_
from mdl import Mesh

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLOURS = {"red": (112, 35, 31), "ochre": (172, 128, 60), "white": (186, 186, 180), "green": (66, 88, 74), "grey": (128, 126, 122)}


def boards(rgb, light=1.0):
    """Upright painted cladding, a little worn."""
    return F_.blend(F_.dyed("white_planks_clean", tuple(v * light for v in rgb), 256, 256, contrast=1.7), F_.dyed("weathered_planks", tuple(v * .86 * light + 8 for v in rgb), 256, 256, contrast=1.0), 5, .32, .5)


@lru_cache(None)
def pic(name):
    if name == "white":
        return F_.dyed("white_planks_clean", (214, 212, 204), 64, 64, part=(0, 0, .25, .25), contrast=1.2)
    if name in ("log", "pole"):
        return F_.dyed("bark_platanus", (136, 124, 108) if name == "log" else (156, 138, 112), 64, 128, keep=.2)
    if name == "iron":
        return F_.dyed("rusty_metal_02", (70, 70, 72), 64, 64, keep=.15, contrast=.7)
    if name == "snow":
        return F_.surface("snow_02", 64, 64, 1.18, (1, 1.01, 1.04), part=(.3, .3, .6, .6))
    if name == "orange":
        return F_.dyed("rusty_painted_metal", (214, 92, 38), 32, 32, keep=.05, contrast=.4)
    if name == "pink":
        return F_.dyed("rusty_painted_metal", (206, 72, 66), 32, 32, keep=.05, contrast=.4)
    if name in ("cod", "codback"):                                                 # museum scan of a dried fish, cut out along its own edge, tail up
        im = Image.open(A.STORE / "sk_jerky/textures/M_Fish_Jerky_baseColor.png").convert("RGB")
        nm = np.array(Image.open(A.STORE / "sk_jerky/textures/M_Fish_Jerky_normal.png").convert("RGB").resize(im.size)).astype(int)
        hole = np.abs(nm - (128, 128, 255)).max(2) < 5
        a = np.dstack([np.array(im), np.where(hole, 0, 255)]).astype(np.uint8)
        n = im.height
        a = a[:int(n * .45)] if name == "cod" else a[int(n * .455):]
        q = np.array(Image.fromarray(a).rotate(90, expand=True).resize((64, 128), Image.LANCZOS)).astype(float)
        g = q[..., :3].mean(2, keepdims=True)
        q[..., :3] = (q[..., :3] * .45 + g * np.array((1.12, .98, .78)) * .55) * 1.25 + 8
        solid = np.pad(q[..., 3] > 200, 1)
        solid = solid & np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1)            # the pale rim goes
        q[..., 3] = np.where(solid[1:-1, 1:-1], 255, 0)
        return Image.fromarray(q.clip(0, 255).astype(np.uint8), "RGBA")
    if name == "codrow":                                                           # eight of them in a row, for the distance
        im = Image.new("RGBA", (256, 64))
        for i in range(8):
            f = pic(("cod", "codback")[i % 2]).resize((36, 62 - 5 * (i * 5 % 3)))
            im.paste(f, (i * 32 - 2, 0), f)
        return im
    if name.startswith("pane"):                                                    # what stands behind the glass: the grey sky, or a lamp and a curtain
        lit = name[4] == "l"
        t = np.linspace(0, 1, 64)[:, None, None]
        a = np.repeat(np.array((240, 190, 112.)) * (1 - .35 * t) if lit else np.array((104, 122, 140.)) * (1 - t) + np.array((30, 36, 44.)) * t, 64, 1)
        f = .8 + .2 * np.sin(np.arange(64) * .8)
        c = np.array((236, 226, 204.) if lit else (150, 150, 146.)) * f[None, :, None]
        w_ = 9 + int(name[5]) * 4
        a[:, :w_], a[:, 64 - w_:], a[:9] = (np.repeat(c * (1 - .3 * t), 1, 0)[:, :w_], np.repeat(c * (1 - .3 * t), 1, 0)[:, 64 - w_:], c[:, :] * .95)
        return Image.fromarray(a.clip(0, 255).astype(np.uint8))
    if name.startswith("door"):
        im = F_.dyed("white_planks_clean", COLOURS[name[4:]], 64, 128, part=(0, 0, .5, 1), contrast=1.6)
        d = ImageDraw.Draw(im)
        dark = tuple(int(v * .55) for v in COLOURS[name[4:]])
        for y in (14, 62, 104):
            d.rectangle((3, y, 60, y + 8), outline=dark)
        d.rectangle((52, 66, 56, 74), fill=(60, 58, 54))
        return im
    raise KeyError(name)


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return m


def bar(m, skin, x0, y0, z0, x1, y1, z1, faces="nsewtb", s=48):
    """Box between two corners; the picture repeats every s units."""
    c = {"s": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), "n": ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), "e": ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)),
         "w": ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), "t": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), "b": ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))}
    for f in faces:
        q = c[f]
        m.quad(skin, *q, (0, 0, max(.1, math.dist(q[0], q[1]) / s), max(.1, math.dist(q[0], q[3]) / s)))
    return m


class House:
    """holes: (wall, u0, u1, z0, z1) with wall 's' 'n' (along u, v = -b/2, b/2), 'w' 'e' (gables), heights from the floor.
    windows: (wall, middle, height of the sill, wide, tall, look) on closed wall: look 'l' lit, 'd' dark. doors: (wall, middle, colour) shut ones."""

    def __init__(self, w, x, y, yaw, a, b, z, eave=130, rise=None, wall="red", inner="panel", roof="snow", under="eaves", over=20, holes=(), windows=(), doors=(), closed=False, floor="planks", base=0, storeys=(), snow=9, name=None, floorhole=None):
        self.w, self.a, self.b, self.z, self.eave, self.yaw, self.at0 = w, a, b, z, eave, yaw, w.P(x, y)
        self.rise = rise or round(b / 2 * 1.04)                                    # a little more than 45 degrees: nobody stands on such a roof
        wall = "wall" + wall
        self.wall, self.inner, self.holes, self.windows, self.doors, self.over, self.base = wall, inner, list(holes), list(windows), list(doors), over, base
        self.closed, self.snow = closed, snow + 5
        self.c, self.s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        m = w.m
        T = self.T
        h, r = z + eave, self.rise
        if closed:
            for k in (-1, 1):                                                      # two halves with one flat top each keep every block simple
                w.m.hull(self.along([(-a / 2, v, zz) for v, zz in ((0, z - base), (k * b / 2, z - base), (k * b / 2, h), (0, h + r))], (a, 0, 0)), {"bottom": "NULL", "top": "NULL", "*": wall}, m.world)
        else:
            t = 8
            for side in "snwe":
                self.strip(side, -a / 2 if side in "sn" else -b / 2 + t, a / 2 if side in "sn" else b / 2 - t, t)
            if base:
                m.hull([T(u, v, zz) for u in (-a / 2, a / 2) for v in (-b / 2, b / 2) for zz in (z - base, z - 8)], {"*": "stonebase"}, m.world if base > 40 else m.detail)
            for q in self.minus((-a / 2, -b / 2, a / 2, b / 2), floorhole):
                m.hull([T(u, v, zz) for u in (q[0], q[2]) for v in (q[1], q[3]) for zz in (z - 8, z)], {"*": "sill", "top": floor, "bottom": under}, m.detail)
            for zz, us, hole in storeys:                                           # (height, (u0, u1), hole or None)
                for q in self.minus((us[0], -b / 2 + t, us[1], b / 2 - t), hole):
                    m.hull([T(u, v, z + zz + k) for u in (q[0], q[2]) for v in (q[1], q[3]) for k in (-8, 0)], {"*": "planks", "bottom": under}, m.detail)
        o, ge, ceiling = over, 16, []
        for k in (-1, 1):                                                          # boards and, on them, the snow
            e = b / 2 + o
            ze = h - o * r / (b / 2)
            L_ = a + 2 * ge
            R_ = self.along([(-a / 2 - ge, v, zz) for v, zz in ((0, h + r), (k * e, ze))], (L_, 0, 0))                # one block: boards below, snow on top and at the edges
            m.hull(R_ + [(x_, y_, z_ + snow + 5) for x_, y_, z_ in R_], "NULL", m.detail)        # the snow itself is drawn by trim()
            if not closed:                                                         # the boards below: an entity of its own, or every wall that touches the roof cuts them (48 pieces a house, now 6)
                m.hull(R_ + [(x_, y_, z_ - 1) for x_, y_, z_ in R_], lambda n: under if n[2] < -.3 else "NULL", ceiling)
        if ceiling:
            m.ent("func_illusionary", ceiling, skin=-1)
        P = [T(u, v, 0)[:2] for u, v in ((-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2))]
        if closed:
            w.footprint(name or "house", P, z - base, "stilts")
        n = name or "house_" + "_".join(map(str, (w.name[3:6], round(x), round(y))))
        w.middle[n] = self.trim(1)
        w.simple[n] = self.trim(2)
        w.model(n, lambda: self.trim(0), *self.at0, z, yaw, (0, -b / 2 - 70, 90))
        w.ban(*self.at0, max(a, b) / 2 + 30)

    def T(self, u, v, z):
        return round(self.at0[0] + u * self.c - v * self.s), round(self.at0[1] + u * self.s + v * self.c), round(z)

    def along(self, pts, by):
        """Rounded places and the same moved by `by`: whatever stands in one plane before stays in one plane."""
        o = self.T(0, 0, 0)
        d = [round(p - q) for p, q in zip(self.T(*by), o)]
        W = [self.T(*p) for p in pts]
        return W + [tuple(c + e for c, e in zip(p, d)) for p in W]

    def plan(self, u, v):
        """Plan position (for the dressing) of a place in the house."""
        x, y, _ = self.T(u, v, 0)
        x0, y0 = self.w.P(0, 0)
        return x - x0, y - y0

    @staticmethod
    def minus(q, h):
        if not h:
            return [q]
        return [p for p in ((q[0], q[1], h[0], q[3]), (h[2], q[1], q[2], q[3]), (h[0], q[1], h[2], h[1]), (h[0], h[3], h[2], q[3])) if p[2] - p[0] > 1 and p[3] - p[1] > 1]

    def top(self, side, u):
        return self.eave + (self.rise * (1 - abs(u) / (self.b / 2)) if side in "we" else 0)

    def strip(self, side, u0, u1, t, at=None, tex=None, holes=None, low=0, high=None):
        """One wall with its openings, cut into upright pieces. side 'x' / 'y': an inner wall along u / v at `at`."""
        m = self.w.m
        half = self.b / 2 if side in "sn" else self.a / 2
        hs = [q[1:] for q in self.holes if q[0] == side] if holes is None else holes
        cuts = sorted({u0, u1, *([0] if side in "we" or side == "y" else []), *[min(max(c, u0), u1) for q in hs for c in q[:2]]})
        k = 1 if side in "ne" else -1
        d0, d1 = sorted((k * half, k * (half - t))) if at is None else (at - t / 2, at + t / 2)
        lengthwise = side in "snx"
        gable = side in "wey"
        nx, ny = (0, k) if side in "sn" else (k, 0)
        out = (nx * self.c - ny * self.s, nx * self.s + ny * self.c)
        face = tex or (lambda n: self.wall if n[0] * out[0] + n[1] * out[1] > .9 else self.inner if n[0] * out[0] + n[1] * out[1] < -.9 else "casing")
        for a, b in zip(cuts, cuts[1:]):
            if b - a < 1:
                continue
            mid = (a + b) / 2
            inside = sorted((q[2], q[3]) for q in hs if q[0] < mid < q[1])
            top = (lambda u: self.eave + self.rise * (1 - abs(u) / (self.b / 2))) if gable else (lambda u: self.eave)
            zs, z = [], low
            for lo, hi in inside:
                zs.append((z, lo)), zs.__class__
                z = hi
            zs.append((z, None))
            for lo, hi in zs:
                ta, tb = (top(a), top(b)) if hi is None else (hi, hi)
                if high is not None:
                    ta, tb = min(ta, high), min(tb, high)
                if max(ta, tb) - lo < 2:
                    continue
                pts = [(u, d0, self.z + z_) for u, z_ in ((a, lo), (b, lo), (a, max(ta, lo)), (b, max(tb, lo)))]
                skin = face
                if at is None:                                                         # the insides of the openings belong to the model with the casings: many small faces less for the engine
                    ux, uy = (self.c, self.s) if lengthwise else (-self.s, self.c)

                    def skin(n, a=a, b=b, hi=hi, lo=lo):
                        g = n[0] * ux + n[1] * uy
                        cut = g > .9 and b != u1 or g < -.9 and a != u0 or n[2] > .9 and hi is not None or n[2] < -.9
                        return "NULL" if cut else face(n)
                m.hull(self.along([p if lengthwise else (p[1], p[0], p[2]) for p in pts], (0, d1 - d0, 0) if lengthwise else (d1 - d0, 0, 0)), skin, m.detail)

    def inner_wall(self, along, at, u0, u1, holes=(), high=None, t=6):
        self.strip("x" if along == "u" else "y", u0, u1, t, at, "panel" if self.inner == "panel" else self.inner, list(holes), 0, high or self.eave - 8)

    # ------------------------------------------------------------ everything white
    def face(self, side):
        """(u along the wall seen from outside, height) -> place on the outside of that wall; and its normal."""
        a, b = self.a / 2, self.b / 2
        return {"s": (lambda u, d, z: (u, -b - d, z)), "n": (lambda u, d, z: (u, b + d, z)), "w": (lambda u, d, z: (-a - d, u, z)), "e": (lambda u, d, z: (a + d, u, z))}[side]

    def plank(self, m, side, u0, z0, u1, z1, d=3, skin="white", s=48, back=0, sides=True):
        f = self.face(side)
        P = [f(u, d, z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]
        flip = side in "nw"
        uv = (0, 0, max(.1, (u1 - u0) / s), max(.1, (z1 - z0) / s))
        q = [P[1], P[0], P[3], P[2]] if flip else P
        m.quad(skin, *q, uv)
        if sides:
            for (ua, za), (ub, zb) in (((u0, z1), (u1, z1)), ((u0, z0), (u0, z1)), ((u1, z1), (u1, z0)), ((u1, z0), (u0, z0))):
                e = [f(ua, d, za), f(ub, d, zb), f(ub, back, zb), f(ua, back, za)]
                m.quad(skin, *(e[::-1] if flip else e), (0, 0, .5, .08))

    def trim(self, far=0):
        m = use(Mesh(), "white")
        a, b, h, r = self.a / 2, self.b / 2, self.eave, self.rise
        lo = -min(self.base, 40)
        for u in (-1, 1):
            for v in (-1, 1):                                                      # corner boards
                for side, c in ((("s", "n")[v > 0], u * a), (("w", "e")[u > 0], v * b)):
                    s = 1 if c > 0 else -1
                    p, q = sorted((c + s * 2, c - s * 7))
                    self.plank(m, side, p, lo, q, h - 2, 2, sides=False)
        o, ge = self.over, 18
        k_ = r / b
        for s in (-1, 1):                                                          # barge boards under the snow
            for v in (-1, 1):
                y0, y1 = v * (b + o), 0
                z0, z1 = h - o * k_ + 5, h + r + 5
                x = s * (a + ge)
                P = [(x, y0, z0 - 13), (x, y1, z1 - 15), (x, y1, z1), (x, y0, z0)]
                if (s > 0) != (v < 0):
                    P = [P[1], P[0], P[3], P[2]]
                m.quad("white", *P, (0, 0, 4, .25))
                if not far:
                    m.quad("white", *[(p[0] - s * 3, *p[1:]) for p in (P[1], P[0], P[3], P[2])], (0, 0, 4, .25))
                if self.closed and s > 0:                                              # the boards under the overhang; in open houses they are blocks, with the light of the room
                    m.skin("soffit", F_.surface("weathered_planks", 64, 64, .5, (.95, .95, 1)))
                    n_ = (0, v * k_, -1)
                    for q in ([(-x, v * b, h), (x, v * b, h), (x, y0, z0 - 5), (-x, y0, z0 - 5)], *([(e * a, 0, z1 - 5), (e * (a + ge - 2), 0, z1 - 5), (e * (a + ge - 2), v * b, h), (e * a, v * b, h)] for e in (-1, 1))):
                        q = [np.array(c, float) for c in q]
                        m.quad("soffit", *(q if np.cross(q[1] - q[0], q[3] - q[0])[2] < 0 else [q[1], q[0], q[3], q[2]]), (0, 0, 3, .6))
        g_, e_, s_ = a + 16, b + o, self.snow                                      # the snow on the roof: as blocks it cost the engine twelve polygons a house
        ze, L_ = h - o * k_, math.hypot(b + o, r + o * k_)
        m.skin("roofsnow", F_.surface("snow_02", 128, 128, 1.3, (.9, .97, 1.1)))
        for v in (-1, 1):
            if v > 0:
                q = [(g_, e_, ze + s_), (-g_, e_, ze + s_), (-g_, 0, h + r + s_), (g_, 0, h + r + s_)]
            else:
                q = [(-g_, -e_, ze + s_), (g_, -e_, ze + s_), (g_, 0, h + r + s_), (-g_, 0, h + r + s_)]
            m.quad("roofsnow", *q, (0, 0, 2 * g_ / 260, L_ / 260))
            m.quad("roofsnow", (q[0][0], q[0][1], ze), (q[1][0], q[1][1], ze), q[1], q[0], (0, 0, 2 * g_ / 260, s_ / 260))
            for s in (-1, 1):
                P = [(s * g_, v * e_, ze), (s * g_, 0, h + r), (s * g_, 0, h + r + s_), (s * g_, v * e_, ze + s_)]
                if (s > 0) != (v < 0):
                    P = [P[1], P[0], P[3], P[2]]
                m.quad("roofsnow", *P, (0, 0, L_ / 260, s_ / 260))
        for side, u, z, wd, ht, look in self.windows:
            n = f"pane{look}{int(abs(u) * 7 + z) % 3}"
            use(m, n)
            self.plank(m, side, u - wd / 2, z, u + wd / 2, z + ht, .8, n, 1, sides=False) if False else self.pane(m, side, u, z, wd, ht, n)
            if far > 1:
                continue
            for q in ((u - wd / 2 - 7, z - 3, u - wd / 2, z + ht + 3), (u + wd / 2, z - 3, u + wd / 2 + 7, z + ht + 3), (u - wd / 2 - 9, z + ht, u + wd / 2 + 9, z + ht + 8), (u - wd / 2 - 9, z - 8, u + wd / 2 + 9, z)):
                self.plank(m, side, *q, 3.2, sides=not far)
            if not far:
                self.plank(m, side, u - 1.5, z, u + 1.5, z + ht, 2, sides=False)
                for zz in (z + ht * .36, z + ht * .7):
                    self.plank(m, side, u - wd / 2, zz - 1, u + wd / 2, zz + 1, 1.8, sides=False)
        for side, u, col in self.doors:
            use(m, "door" + col)
            self.pane(m, side, u, 0, 52, 104, "door" + col)
            for q in ((u - 34, 0, u - 26, 108), (u + 26, 0, u + 34, 108), (u - 38, 104, u + 38, 114)):
                self.plank(m, side, *q, 3.2, sides=not far)
        for side, u0, u1, z0, z1 in self.holes:                                    # casings round the open ones
            t = 7
            for q in ((u0 - t, max(z0, 0), u0, z1 + 1), (u1, max(z0, 0), u1 + t, z1 + 1), (u0 - t - 2, z1, u1 + t + 2, z1 + 9), *(((u0 - t - 2, z0 - 7, u1 + t + 2, z0),) if z0 > 4 else ())):
                self.plank(m, side, *q, 2.6, sides=not far)
            f, g0, g1 = self.face(side), max(z0, 0), z1
            c = np.array(f((u0 + u1) / 2, -4, (g0 + g1) / 2))
            for (ua, za), (ub, zb) in (((u0, g0), (u0, g1)), ((u1, g0), (u1, g1)), ((u0, g1), (u1, g1)), *((((u0, g0), (u1, g0)),) if z0 > 2 else ())):
                q = [np.array(f(ua, .5, za)), np.array(f(ub, .5, zb)), np.array(f(ub, -8.5, zb)), np.array(f(ua, -8.5, za))]
                if np.cross(q[1] - q[0], q[3] - q[0]) @ (c - q[0]) < 0:
                    q = [q[1], q[0], q[3], q[2]]
                m.quad("white", *q, (0, 0, math.dist((ua, za), (ub, zb)) / 48, .2))
        return m

    def pane(self, m, side, u, z, wd, ht, skin):
        f = self.face(side)
        P = [f(uu, 1, zz) for uu, zz in ((u - wd / 2, z), (u + wd / 2, z), (u + wd / 2, z + ht), (u - wd / 2, z + ht))]
        m.quad(skin, *([P[1], P[0], P[3], P[2]] if side in "nw" else P), (0, 0, 1, 1))

    # ------------------------------------------------------------ help for the dressing
    def put(self, D, name, mesh, u, v, z=0, yaw=0, box=None, more=()):
        return D.at(name, mesh, *self.plan(u, v), self.z + z, self.yaw + yaw, box, more)

    def lamp(self, u, v, z, value=150, rgb=(255, 196, 124)):
        self.w.light(*self.T(u, v, self.z + z), value, rgb)

    def solid(self, u0, v0, z0, u1, v1, z1, tex="NULL", to=None):
        m = self.w.m
        m.hull([self.T(u, v, self.z + z) for u in (u0, u1) for v in (v0, v1) for z in (z0, z1)], tex, m.small if to is None else to)

    def beam(self, D, u0, v0, z0, u1, v1, z1, solid=False):
        """Beam or post as a model: as blocks of the world, a dozen of them cost more than a whole house front. solid: people and shots stop at it."""
        a, b, h = u1 - u0, v1 - v0, z1 - z0

        def mesh():
            m = Mesh()
            m.skin("beam", F_.surface("weathered_brown_planks", 64, 128, .8, (1, .98, .95), .6, turn=1))
            bar(m, "beam", -a / 2, -b / 2, 0, a / 2, b / 2, h, "nsewtb", 128)
            return m
        name = f"beam{a:.0f}_{b:.0f}_{h:.0f}"
        if name not in self.w.shapes:
            self.w.middle[name] = self.w.simple[name] = mesh()
        self.put(D, name, mesh, (u0 + u1) / 2, (v0 + v1) / 2, z0)
        if solid:
            self.solid(u0, v0, z0, u1, v1, z1)

    def stair(self, u0, u1, z0, z1, v0, v1, tex="planks", n=None):
        """Steps from (u0, z0) up to (u1, z1)."""
        n = n or round((z1 - z0) / 12)
        for i in range(n):
            p, q = sorted((u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n))
            zt = z0 + (z1 - z0) * (i + 1) / n
            self.solid(p, v0 + 2, zt - (5 if i else zt - z0), q, v1 - 2, zt, tex, self.w.m.detail)
        d = 1 if u1 > u0 else -1
        for v in (v0, v1 - 2):                                                     # the two beams that carry them
            f = [(u0, z0), (u0 + 14 * d, z0), (u1, z1 - 12), (u1, z1), (u1 - 6 * d, z1), (u0, z0 + 14)]
            self.w.m.hull(self.along([(u, v, self.z + z) for u, z in f], (0, 2, 0)), "trunk", self.w.m.detail)
        f = [(u0 + 14 * d, z0), (u0 + 11 * d, z0), (u1, z1 - 12), (u1, z1 - 9)]         # closed at the back: without it the treads look like loose boards in the air
        self.w.m.hull(self.along([(u, v0 + 2, self.z + z) for u, z in f], (0, v1 - v0 - 4, 0)), tex, self.w.m.detail)


# ------------------------------------------------------------ things of the place
def rack(L=360, W=150, H=176, seed=1, full=True, far=0):
    """Hjell: a gallery of poles where cod dries from February to May. Along x; people walk through below."""
    m, r = use(Mesh(), "log", "pole", "cod", "codback", "codrow"), random.Random(seed)
    n = max(2, round(L / 180))
    for i in range(n + 1):
        x = -L / 2 + L * i / n
        for s in (-1, 1):
            m.tube("log", [(x + s * 3, s * W / 2, -10), (x - s * 3, -s * 14, H + 46)], [5, 3.6], 4 if far else 6, 1, 90)
        if not far:
            m.tube("pole", [(x, -W * .36, H * .64), (x, W * .36, H * .64)], 3, 5, 1, 90)
    ys = [(-W * .26, H), (-W * .09, H), (W * .09, H), (W * .26, H)]
    for y, z in [*ys, (-W * .40, H * .52), (W * .40, H * .52), (0, H + 40)]:
        m.tube("pole", [(-L / 2 - 16, y, z + 3), (L / 2 + 16, y, z + 3)], 2.6, 3 if far else 5, 1, 90)
    if not full:
        return m
    for y, z in ys:
        if far:
            m.quad("codrow", (-L / 2, y, z - 56), (L / 2, y, z - 56), (L / 2, y, z + 2), (-L / 2, y, z + 2), (0, 0, L / 180, 1), both=True)
            continue
        x = -L / 2 + 14
        while x < L / 2 - 10:
            a, hgt, wd = r.uniform(-.7, .7), r.uniform(48, 62), r.uniform(11, 14)
            c, s = math.cos(a) * wd, math.sin(a) * wd
            m.quad(("cod", "codback")[r.random() < .5], (x - c, y - s, z - hgt), (x + c, y + s, z - hgt), (x + c, y + s, z + 3), (x - c, y - s, z + 3), (0, 0, 1, 1), both=True)
            x += r.uniform(19, 27)
    return m


def codline(L=120, seed=1):
    """One pole with dried cod, to hang under a ceiling (z = 0)."""
    m, r = use(Mesh(), "pole", "cod", "codback"), random.Random(seed)
    m.tube("pole", [(-L / 2, 0, -3), (L / 2, 0, -3)], 2.2, 5, 1, 90)
    for x in np.arange(-L / 2 + 12, L / 2 - 6, 21):
        a, hgt, wd = r.uniform(-.8, .8), r.uniform(44, 56), r.uniform(10, 13)
        c, s = math.cos(a) * wd, math.sin(a) * wd
        m.quad(("cod", "codback")[r.random() < .5], (x - c, -s, -hgt), (x + c, s, -hgt), (x + c, s, 0), (x - c, -s, 0), (0, 0, 1, 1), both=True)
    return m


def stilts(L, h, step=110, two=True, W=0):
    """Piles below a house front: posts with crossed braces, along x, top at 0."""
    m = use(Mesh(), "log")
    n = max(1, round(L / step))
    for y in ((-W / 2, W / 2) if two else (0,)):
        for i in range(n + 1):
            x = -L / 2 + 8 + (L - 16) * i / n
            m.tube("log", [(x, y, -h - 8), (x, y, 0)], [7, 6], 6, 1, 90)
        for i in range(n):
            x0, x1 = -L / 2 + 8 + (L - 16) * i / n, -L / 2 + 8 + (L - 16) * (i + 1) / n
            t = min(h, 90)
            m.tube("log", [(x0, y, -t if i % 2 else -6), (x1, y, -6 if i % 2 else -t)], 3.4, 5, 1, 90)
    return m


def buoys(n=6, seed=1, R=13, far=False):
    """Net floats on a rope, hung on a wall (y = 0). far: rougher balls without the ropes."""
    m, r = use(Mesh(), "orange", "pink", "iron"), random.Random(seed)
    for i in range(n):
        x, z, q = (i - (n - 1) / 2) * 1.35 * R + r.uniform(-3, 3), -r.uniform(18, 46), R * r.uniform(.7, 1)
        c = ("orange", "orange", "pink")[r.randrange(3)]
        t = np.linspace(0, math.pi, 4 if far else 5)
        m.tube(c, [(x, q + 1, z + q * math.cos(k)) for k in t], [max(.4, q * math.sin(k)) for k in t], 4 if far else 7)
        if far:
            continue
        m.tube("iron", [(x, q + 1, z + q), (x * .8, 1.5, 0)], .7, 3)
    if not far:
        m.tube("iron", [(-n * .6 * R, 1.5, 0), (n * .6 * R, 1.5, 0)], 1, 3)
    return m


def boat(L=520, tris=1750):
    """Fishing smack: hull, wheelhouse, two masts. Bow along +y, keel at z = 0."""
    m, k = A.fit("sk_trawl2", tris, D=L, turn=180, size=256, at=(-L * .177, -L / 2, 0)), L / 520
    if "smackroof" not in m.skins:                                                              # the scan has an open frame for a roof
        m.skin("smackroof", F_.dyed("weathered_planks", (196, 84, 38), 64, 64, keep=.2, contrast=.6))
        P = [(x * k, y * k, 135 * k) for x, y in ((-36, -160), (36, -160), (36, -42), (-36, -42))]
        m.quad("smackroof", *P, (0, 0, 1, 1.5)), m.quad("smackroof", *P[::-1], (0, 0, 1, 1.5))
    return m


def rowboat(far=False):
    """Clinker-built Nordland boat, 200 long, bow and stern alike high and sharp, keel at z = 0, along y."""
    m = use(Mesh(), "pole")
    m.skin("strake", F_.dyed("brown_planks_09", (128, 92, 62), 128, 128, turn=1, contrast=1.4)), m.skin("inside", F_.dyed("brown_planks_09", (150, 118, 84), 128, 64, turn=1, contrast=1.2))
    ys = np.linspace(-100, 100, 5 if far else 11)
    half = lambda y: 29 * (1 - abs(y / 100) ** 2.6)  # noqa: E731
    keel = lambda y: 26 * abs(y / 100) ** 5  # noqa: E731
    rail = lambda y: 22 + 24 * abs(y / 100) ** 2.4  # noqa: E731
    rows = 3 if far else 5
    for s_ in (-1, 1):
        for inner in ((0,) if far else (0, 1)):
            P = [[(s_ * (half(y) * math.sin(math.pi / 2 * (k / (rows - 1)) ** .8) - inner * 1.6), y, keel(y) + (rail(y) - keel(y)) * (k / (rows - 1)) ** 1.7 + inner * 1.4) for y in ys] for k in range(rows)]
            m.grid(("strake", "inside")[inner], P, np.linspace(0, 2, len(ys)), np.linspace(0, 1, rows), closed=False, flip=(s_ > 0) == bool(inner))
        if not far:
            m.tube("pole", [(s_ * (half(y) + .6), y, rail(y)) for y in ys], 1.5, 4, 1, 80)
    for s_ in (-1, 1):
        m.tube("pole", [(0, s_ * 90, 14), (0, s_ * 99, 28), (0, s_ * 101, 54)], 1.9, 4, 1, 60)
    if far:
        return m
    for y in (-52, 0, 50):
        bar(m, "pole", -half(y) + 1, y - 5, 15, half(y) - 1, y + 5, 17, "nstb")
    for s_ in (-1, 1):
        m.tube("pole", [(s_ * 9, -66, 19), (s_ * 13, 72, 20)], 1.3, 4, 1, 60), bar(m, "pole", s_ * 13 - 3, 62, 19.4, s_ * 13 + 3, 88, 20.6, "nsewtb")
    return m


@lru_cache(None)
def rockskin(snow):
    return F_.surface("snow_02", 128, 128, 1.3, (.8, .97, 1.22)) if snow else F_.blend(F_.dyed("rock_face_03", (94, 105, 124), 256, 256, keep=.15, contrast=1.3), F_.dyed("cliff_side", (88, 98, 116), 256, 256, keep=.1), 3, .4, .3)


@lru_cache(None)
def cliffskin():
    stone = F_.blend(F_.dyed("rock_face_03", (94, 105, 124), 256, 256, keep=.15, contrast=1.3), F_.dyed("cliff_side", (88, 98, 116), 256, 256, keep=.1), 3, .4, .3)
    return ledges(stone, F_.surface("snow_02", 256, 256, 1.05, (.9, 1.0, 1.14)), share=.17)


def crag(r=150, h=560, seed=1, far=False):
    """Skerry: a tall weathered rock. Steep sides with snow on the ledges, a broken crown. Foot at z = 0, widest at a third of its height."""
    m, q = Mesh(), random.Random(seed)
    a, b = m.skin("crag", cliffskin()), m.skin("rocksnow", rockskin(1))
    n = 7 if far else 11
    Z = (0, .36, .7, .9) if far else (0, .2, .36, .54, .7, .82, .92)
    W = lambda t: 1 + .04 * t / .36 if t < .36 else 1.04 - .56 * ((t - .36) / .56) ** 1.4  # noqa: E731
    big = [(q.uniform(0, 6), q.uniform(.8, 1.02)) for _ in range(4)]
    peak = q.uniform(0, 6)
    R = []
    for i, t in enumerate(Z):
        row = []
        for k in range(n):
            g = k * math.tau / n + q.uniform(-.13, .13) + i * .12
            f = min([1.08] + [v / math.cos(g - c) for c, v in big if math.cos(g - c) > .5]) * q.uniform(.92, 1.05)
            row.append((r * W(t) * f * math.cos(g), r * W(t) * f * math.sin(g), h * t + (h * .05 * q.uniform(-1, 1) + h * .07 * t * math.cos(g - peak) if i else 0)))
        R.append(row)
    top = (r * .2 * math.cos(peak), r * .2 * math.sin(peak), h * 1.0)
    F = [f for i in range(len(R) - 1) for k in range(n) for o in ((k + 1) % n,) for f in ((R[i][k], R[i][o], R[i + 1][o]), (R[i][k], R[i + 1][o], R[i + 1][k]))] + [(R[-1][k], R[-1][(k + 1) % n], top) for k in range(n)]
    for f in F:
        N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
        N_ = N_ / max(1e-6, np.linalg.norm(N_))
        c = np.mean(f, 0)
        up = N_[2] > .6 and c[2] > h * .78
        w0 = math.atan2(c[1], c[0])
        ang = [w0 + (math.atan2(p[1], p[0]) - w0 + math.pi) % math.tau - math.pi if math.hypot(p[0], p[1]) > r * .3 else w0 for p in f]
        m.tri(b if up else a, *f, [(p[0] / 180, p[1] / 180) if up else (g * round(math.tau * r / 300) / math.tau, -p[2] / 300) for p, g in zip(f, ang)], N_)
    return m


def crest(P, seed=1, foot=200, rise=150):
    """Broken, snowed-in top for a block of rock with the outline P (counter-clockwise, round the origin). z = foot is the flat top it hides; the origin lies lower, in open air, so that lod.py can ask who sees it."""
    m, q = Mesh(), random.Random(seed)
    a, b = m.skin("crag", cliffskin()), m.skin("rocksnow", rockskin(1))
    n = len(P)
    ax = max(P, key=lambda p: math.hypot(*p))
    wave = [q.uniform(0, 1) for _ in P]
    R = [[(x * f(i) + g * ax[0], y * f(i) + g * ax[1], foot + z(i)) for i, (x, y) in enumerate(P)] for f, g, z in (
        (lambda i: 1 + 3 / math.hypot(*P[i]), 0, lambda i: -10), (lambda i: q.uniform(.9, .97), 0, lambda i: rise * (.12 + .4 * wave[i])),
        (lambda i: q.uniform(.6, .78), 0, lambda i: rise * (.3 + .35 * wave[i])), (lambda i: q.uniform(.22, .36), .14, lambda i: rise * (.62 + .3 * wave[i])))]
    top = (ax[0] * .2, ax[1] * .2, foot + rise)
    F = [f for i in range(3) for k in range(n) for o in ((k + 1) % n,) for f in ((R[i][k], R[i][o], R[i + 1][o]), (R[i][k], R[i + 1][o], R[i + 1][k]))] + [(R[-1][k], R[-1][(k + 1) % n], top) for k in range(n)]
    for f in F:
        N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
        N_ = N_ / max(1e-6, np.linalg.norm(N_))
        up = N_[2] > .5
        side = np.array((-N_[1], N_[0])) / max(.05, math.hypot(N_[0], N_[1]))
        m.tri(b if up else a, *f, [(p[0] / 180, p[1] / 180) if up else ((p[0] * side[0] + p[1] * side[1]) / 300, -p[2] / 300) for p in f], N_)
    return m


def rock(r=60, h=80, seed=1, far=False):
    """Boulder: a cut-up ball with flat faces like broken granite; snow on whatever looks up."""
    m, q = Mesh(), random.Random(seed)
    a, b = m.skin("granite", rockskin(0)), m.skin("rocksnow", rockskin(1))
    n, rings = (6, 3) if far else (9, 5)
    big = [(q.uniform(0, 6), q.uniform(.75, 1.1)) for _ in range(3)]
    R = []
    for i in range(rings):
        t = i / (rings - 1)
        w_ = (1, 1.03, .9, .62, .2)[i] if rings == 5 else (1, .95, .3)[i]
        row = []
        for k in range(n):
            g = k * math.tau / n + q.uniform(-.16, .16) + i * .2
            f = min(1.12, min(v / max(.35, math.cos(g - c)) if math.cos(g - c) > .35 else 9 for c, v in big)) * q.uniform(.9, 1.06)
            row.append((r * w_ * f * math.cos(g), r * w_ * f * math.sin(g), -8 if i == 0 else h * (t ** .85) * q.uniform(.92, 1.04) + (r * .1 * math.cos(g - big[0][0]) if i else 0)))
        R.append(row)
    top = (0, 0, h * 1.03)
    F = []
    for i in range(rings - 1):
        for k in range(n):
            o = (k + 1) % n
            F += [(R[i][k], R[i][o], R[i + 1][o]), (R[i][k], R[i + 1][o], R[i + 1][k])]
    F += [(R[-1][k], R[-1][(k + 1) % n], top) for k in range(n)]
    for f in F:
        N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0]))
        N_ = N_ / max(1e-6, np.linalg.norm(N_))
        up = N_[2] > .56
        c = np.mean(f, 0)
        side = np.array((-N_[1], N_[0])) / max(.05, math.hypot(N_[0], N_[1]))
        u = [(p[0] / 90, p[1] / 90) if up else ((p[0] * side[0] + p[1] * side[1]) / 110, p[2] / 110) for p in f]
        m.tri(b if up else a, *f, u, N_)
    return m


def harbourlamp(h=210):
    m = use(Mesh(), "log", "iron")
    m.skin("bulb", Image.new("RGB", (8, 8), (255, 236, 190)))
    m.tube("log", [(0, 0, -10), (0, 0, h)], [6, 4.5], 7, 1, 90)
    m.tube("iron", [(0, 0, h - 8), (0, 14, h + 6), (0, 34, h + 4)], 1.5, 5)
    m.tube("iron", [(0, 34, h + 6), (0, 34, h - 1), (0, 34, h - 7)], [2, 5, 15], 10), m.tube("iron", [(0, 34, h - 7), (0, 34, h - 1)], [15, 5], 10)
    m.tube("bulb", [(0, 34, h - 2), (0, 34, h - 8), (0, 34, h - 12)], [3, 4, 1], 7)
    return m


def cabinlamp(drop=26):
    """Paraffin lamp under a tin shade, hung from the ceiling (z = 0)."""
    m = use(Mesh(), "iron")
    m.skin("bulb", Image.new("RGB", (8, 8), (255, 236, 190)))
    m.tube("iron", [(0, 0, 0), (0, 0, -drop)], .6, 3)
    m.tube("iron", [(0, 0, -drop), (0, 0, -drop - 9)], [2.5, 13], 10), m.tube("iron", [(0, 0, -drop - 9), (0, 0, -drop)], [13, 2.5], 10)
    m.tube("bulb", [(0, 0, -drop - 4), (0, 0, -drop - 12), (0, 0, -drop - 17)], [2, 4, 1], 7)
    return m


def bunk(L=150, W=62, H=112):
    """Two berths of painted boards with their blankets, long side at y = 0."""
    m = use(Mesh(), "white")
    m.skin("wood", F_.surface("weathered_planks", 64, 64, 1.0)), m.skin("wool", F_.dyed("knitted_fleece", (62, 84, 108), 64, 64, contrast=1.3)), m.skin("sheet", F_.dyed("rough_linen", (206, 200, 186), 32, 32))
    for x in (-L / 2, L / 2 - 5):
        for y in (0, W - 5):
            bar(m, "wood", x, y, 0, x + 5, y + 5, H)
    for z in (20, 76):
        bar(m, "wood", -L / 2, 2, z, L / 2, W - 2, z + 10, "nsewb"), bar(m, "wool", -L / 2 + 4, 4, z + 6, L / 2 - 34, W - 3, z + 17, "nsewt", 40), bar(m, "sheet", L / 2 - 36, 5, z + 6, L / 2 - 6, W - 6, z + 19, "nsewt", 40)
    return m


def sledge():
    """Kick sled: two steel runners, a seat of slats, a handle."""
    m = use(Mesh(), "pole", "iron")
    for x in (-11, 11):
        m.tube("iron", [(x, -52, 1), (x, 30, 1), (x, 44, 6), (x, 50, 13)], 1, 4)
        m.tube("pole", [(x, 2, 0), (x, -3, 52)], 1.6, 5, 1, 60), m.tube("pole", [(x, 28, 2), (x, 27, 24)], 1.4, 5, 1, 60)
    for y in (4, 10, 16, 22):
        bar(m, "pole", -13, y, 23, 13, y + 4.4, 25)
    m.tube("pole", [(-20, -3, 52), (20, -3, 52)], 1.7, 6, 1, 60)
    return m


def fishbox(n=3, seed=1, far=False):
    """Stacked boxes of slats, the way they go to the scales; the top one is full of cod."""
    m, r = use(Mesh(), "cod", "codback"), random.Random(seed)
    m.skin("slat", F_.surface("weathered_planks", 64, 64, 1.1)), m.skin("dark", F_.surface("weathered_planks", 32, 32, .4))
    if far:
        bar(m, "slat", -30, -19, 1, 30, 19, n * 21 - 2, "nsew", 40)
        for i in range(1, 2 * n) if far < 2 else ():
            for s in (-1, 1):                                                    # the dark gaps between the slats
                z = i * 10.5 - 1
                m.quad("dark", (s * -30, s * -19.4, z), (s * 30, s * -19.4, z), (s * 30, s * -19.4, z + 2), (s * -30, s * -19.4, z + 2))
                m.quad("dark", (s * 30.4, s * -19, z), (s * 30.4, s * 19, z), (s * 30.4, s * 19, z + 2), (s * 30.4, s * -19, z + 2))
        m.quad("cod", (-30, -19, n * 21 - 5), (30, -19, n * 21 - 5), (30, 19, n * 21 - 5), (-30, 19, n * 21 - 5))
        return m
    for i in range(n):
        z, a = i * 21, r.uniform(-2, 2)
        x0, y0, x1, y1 = -30 + a, -19 + a, 30 + a, 19 + a
        for zz in (0, 10):
            bar(m, "slat", x0, y0, z + zz + 1, x1, y1, z + zz + 9, "nsew", 40)
        bar(m, "dark", x0 + 1, y0 + 1, z, x1 - 1, y1 - 1, z + (15 if i == n - 1 else 20), "nsewt")
    z = n * 21 - 5
    for k in range(7):
        x, y, a = r.uniform(-14, 14), r.uniform(-8, 8), r.uniform(-.5, .5) + (0 if k % 2 else math.pi)
        c, s = math.cos(a), math.sin(a)
        q = [(x + u * c - v * s, y + u * s + v * c, z + k * .35) for u, v in ((-20, -8), (20, -8), (20, 8), (-20, 8))]
        m.quad(("cod", "codback")[k % 2], q[0], q[1], q[2], q[3], (0, 0, 1, 1)) if False else m.quad(("cod", "codback")[k % 2], q[3], q[0], q[1], q[2], (0, 0, 1, 1))
    return m


def bench(L=170, tub=True):
    """Table where the fish is headed and gutted, long side in front."""
    m = use(Mesh(), "white", "iron", "cod")
    m.skin("slat", F_.surface("weathered_planks", 64, 64, 1.1))
    bar(m, "slat", -L / 2, -20, 34, L / 2, 20, 38, s=60)
    for s in (-1, 1):
        bar(m, "slat", -L / 2, s * 20 - 1.5, 38, L / 2, s * 20 + 1.5, 44, s=60)
        for x in (-L / 2 + 8, 0, L / 2 - 8):
            bar(m, "slat", x - 3, s * 15 - 3, 0, x + 3, s * 15 + 3, 34, "nsew")
    for k, x in enumerate(np.arange(-L / 2 + 26, L / 2 - 20, 44)):
        m.quad("cod", (x - 9, -16, 39 + k * .1), (x + 9, -14, 39), (x + 10, 15, 39), (x - 8, 14, 39), (0, 0, 1, 1))
    return m


def scales():
    m = use(Mesh(), "iron", "white")
    bar(m, "iron", -17, -20, 0, 17, 20, 7), m.tube("iron", [(0, 18, 6), (0, 18, 52)], 2.4, 6), bar(m, "iron", -20, 16, 50, 20, 20, 54)
    m.tube("white", [(0, 14, 62), (0, 18, 62)], 11, 12, caps="white")
    return m


def hoist(reach=92):
    """Beam with a block and rope that stands out of a gable, to lift fish into the loft. Wall at y = 0, out along +y."""
    m = use(Mesh(), "log", "iron")
    m.tube("log", [(0, -20, 0), (0, reach, 0)], 5, 6, 1, 90), m.tube("log", [(0, 2, -44), (0, 46, -4)], 3, 5, 1, 90)
    m.tube("iron", [(0, reach - 10, -4), (0, reach - 10, -20)], [5, 5], 8)
    return m


def switch(cable=90):
    """Push-button box for a hoist, with its cable up the wall. Wall at y = 0, out along +y, middle of the box at the origin."""
    m = use(Mesh(), "iron")
    for k, c in (("red", (150, 34, 28)), ("green", (46, 112, 58))):
        m.skin(k, F_.dyed("rusty_painted_metal", c, 32, 32, contrast=.4))
    m.skin("case", F_.dyed("rusty_painted_metal", (150, 146, 132), 64, 64, contrast=.8))
    bar(m, "case", -7, 0, -11, 7, 5, 11, "nsewtb")
    m.tube("green", [(0, 5, 5), (0, 7.5, 5)], 3.4, 10, caps="green"), m.tube("red", [(0, 5, -5), (0, 7.5, -5)], 3.4, 10, caps="red")
    m.tube("iron", [(0, 2, 11), (0, 2, cable)], 1.1, 5)
    return m


BOARD = (38, 58, 82)                                                                  # colour of the sign boards; another map sets its own


def plate(rows, wide=92):
    """Painted boards: white letters on dark blue, site letter, arrow. rows: (small line, name, site letter, arrow 2 ahead, -1 left, 1 right)."""
    m = Mesh()
    h = wide * 84 / 256
    for i, (t, low, c, arrow) in enumerate(rows):
        im = np.array(F_.dyed("weathered_planks", BOARD, 512, 168, turn=1, contrast=.9))
        im = Image.fromarray(im)
        d, ink = ImageDraw.Draw(im), (232, 230, 220)
        d.rectangle((6, 6, 505, 161), outline=ink, width=4)
        x0, x1 = 28, 484
        if arrow:
            x = x1 - 30 if arrow != -1 else x0 + 30
            p = [(-34, -8), (4, -8), (4, -28), (38, 0), (4, 28), (4, 8), (-34, 8)]
            p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
            d.polygon([(x + a, 84 + b) for a, b in p], fill=(226, 184, 84))
            x0, x1 = (x0, x1 - 80) if arrow != -1 else (x0 + 80, x1)
        if c:
            q = x0 + 34 if arrow != -1 else x1 - 34
            d.ellipse((q - 36, 48, q + 36, 120), fill=(226, 184, 84)), d.text((q, 84), c, font=ImageFont.truetype(FONT, 50), fill=BOARD, anchor="mm")
            x0, x1 = (x0 + 80, x1) if arrow != -1 else (x0, x1 - 80)
        s = 58
        while d.textlength(low, font=ImageFont.truetype(FONT, s)) > x1 - x0:
            s -= 2
        d.text(((x0 + x1) / 2, 84), low, font=ImageFont.truetype(FONT, s), fill=ink, anchor="mm")
        z = (len(rows) / 2 - i - 1) * (h + 2)
        k = m.skin("plate" + low[:4].strip() + c + str(arrow), im.resize((256, 84), Image.LANCZOS))
        m.quad(k, (wide / 2, 1.6, z), (-wide / 2, 1.6, z), (-wide / 2, 1.6, z + h), (wide / 2, 1.6, z + h), (0, 0, 1, 1))
    return m


def ice(size=256):
    """Sea ice: dark and clear where it is thin, white with old snow elsewhere, with cracks."""
    y, x = np.mgrid[0:size, 0:size].astype(float) * math.tau / size
    q = np.sin(x + 1.3 * np.sin(y)) + np.sin(2 * y + 1.1 * np.sin(x)) + .6 * np.sin(3 * x - 2 * y + 1)
    q = np.clip(q * .4 + .62, 0, 1)[..., None]
    s = np.array(F_.surface("snow_02", size, size, 1.12, (.98, 1.01, 1.05))).astype(float)
    g = np.array(F_.dyed("marble_01" if False else "snow_02", (138, 172, 186), size, size, contrast=1.5)).astype(float)
    im = Image.fromarray((s * q + g * (1 - q)).clip(0, 255).astype(np.uint8)).resize((size, size))
    d, r = ImageDraw.Draw(im, "RGBA"), random.Random(3)
    for _ in range(9):
        px, py, a = r.uniform(0, size), r.uniform(0, size), r.uniform(0, 6)
        for _ in range(9):
            a += r.uniform(-.5, .5)
            nx, ny = px + 16 * math.cos(a), py + 16 * math.sin(a)
            for ox in (-size, 0, size):
                for oy in (-size, 0, size):
                    d.line((px + ox, py + oy, nx + ox, ny + oy), fill=(226, 240, 246, 150), width=1)
            px, py = nx, ny
    return im


def thin(size=128):
    """Thin ice: dark water shows through, a net of white cracks."""
    im = F_.dyed("snow_02", (96, 134, 150), size, size, contrast=1.6)
    d, r = ImageDraw.Draw(im, "RGBA"), random.Random(8)
    for k in range(11):
        px, py, a = size / 2, size / 2, k * math.tau / 11 + r.uniform(-.2, .2)
        for _ in range(8):
            a += r.uniform(-.35, .35)
            nx, ny = px + 10 * math.cos(a), py + 10 * math.sin(a)
            d.line((px, py, nx, ny), fill=(232, 244, 250, 210), width=1)
            px, py = nx, ny
    for q in (18, 34, 52):
        d.ellipse((size / 2 - q, size / 2 - q * .9, size / 2 + q, size / 2 + q), outline=(220, 236, 244, 120))
    return im


def ledges(rock, snow, seed=3, share=.24):
    """Cliff in winter: snow lies in long uneven strips on the ledges of the rock, and nowhere else."""
    n = rock.width
    a, b = np.array(rock).astype(float), np.array(snow.resize(rock.size)).astype(float)
    y, x = np.mgrid[0:n, 0:n].astype(float) * math.tau / n
    r = random.Random(seed)
    bend = sum(r.uniform(.3, 1) / k * np.sin(k * x + r.uniform(0, 6)) for k in (1, 2, 3, 5, 8))
    lines = sum(np.sin(k * y + bend * c + r.uniform(0, 6)) / k ** .5 for k, c in ((3, 1.1), (7, 1.7), (12, 2.2), (19, 2.4)))
    along = sum(np.sin(k * x + m_ * y + r.uniform(0, 6)) for k, m_ in ((2, 1), (3, -2), (5, 2), (7, -3))) * .33
    g = a.mean(2)
    q = lines + along + (g - g.mean()) / 38                                       # the light edges of the photograph are the ledges
    t = np.quantile(q, 1 - share)
    k = np.clip((q - t) / .5, 0, 1)[..., None]
    shade = 1 - .45 * np.clip((np.roll(q, -5, 0) - t) / .5, 0, 1)[..., None] * (1 - k)     # dark under each strip
    return Image.fromarray((a * shade * (1 - k) + b * k).clip(0, 255).astype(np.uint8))


def terrain(n=1024, seed=9):
    """Steep alpine ridges as a height field, -1 .. 1 across."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    out, amp, keep = np.zeros((n, n)), 1.0, 1.0
    for o in range(7):
        c = 3.2 * 2 ** o / n
        z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * np.exp(-f / (2 * (c * .5) ** 2)) * (f > 0)).real
        z = 1 - np.abs(z / z.std()) * .8
        z = np.clip(z, -.5, 1) ** 2 * np.sign(np.clip(z, -.5, 1))
        out += amp * z * keep
        keep = np.clip(z * 1.3, .15, 1)
        amp *= .47
    return (out - out.min()) / np.ptp(out)


def shore(folder, name, sun, size=256, sea=(44, 62, 70), tall=.40, haze=(188, 200, 214)):
    """Puts real mountains round the horizon of a skybox - a height field, seen from the middle, lit by the map's sun - and the open sea below it."""
    n = 1024
    h = terrain(n)
    y, x = np.mgrid[0:n, 0:n] / (n / 2) - 1
    d = np.hypot(x, y)
    h = h * np.clip((d - .16) / .30, 0, 1) ** .8 * tall                             # the fjord in the middle
    gy, gx = np.gradient(h, 2 / n)
    N_ = np.dstack([-gx, -gy, np.ones_like(h)])
    N_ /= np.linalg.norm(N_, axis=2, keepdims=True)
    lit = np.clip(N_ @ np.array(sun, float), 0, 1)
    r_ = np.random.default_rng(3).normal(size=(n, n))
    steep = np.hypot(gx, gy) + r_ * .10
    snow = np.clip((1.75 - steep) / .35, 0, 1)[..., None]
    col = np.array((226, 232, 242.)) * snow + np.array((92, 96, 106.)) * (1 - snow)
    col = col * (np.array((.50, .58, .72)) + lit[..., None] * np.array((.86, .72, .56)))
    A_, R = 2048, np.linspace(.14, .98, 760)
    az = np.arange(A_) / A_ * math.tau
    X, Y = np.cos(az)[:, None] * R, np.sin(az)[:, None] * R
    I, J = ((Y + 1) * n / 2).astype(int).clip(0, n - 1), ((X + 1) * n / 2).astype(int).clip(0, n - 1)
    e = np.maximum.accumulate(np.arctan2(h[I, J], R), 1)
    E = np.linspace(0, .62, 900)
    pano = np.zeros((900, A_, 4))
    for a in range(A_):
        k = np.searchsorted(e[a], E)
        hit = k < len(R)
        kk = k.clip(0, len(R) - 1)
        f = np.clip((R[kk] - .15) / 1.0, 0, 1)[:, None] ** .8 * .72
        pano[:, a, :3] = col[I[a, kk], J[a, kk]] * (1 - f) + np.array(haze, float) * f
        pano[:, a, 3] = hit * 1.0
    s, t = np.meshgrid((np.arange(size * 2) + .5) / size - 1, 1 - (np.arange(size * 2) + .5) / size)
    o = np.ones_like(s)
    for suf, v in {"rt": (o, -s, t), "lf": (-o, s, t), "bk": (s, o, t), "ft": (-s, -o, t), "dn": (t, -s, -o)}.items():
        d = np.stack(v, -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        el, a = np.arcsin(d[..., 2]), (np.arctan2(d[..., 1], d[..., 0]) % math.tau) / math.tau * A_
        p = folder / f"{name}{suf}.tga"
        c = np.array(Image.open(p).convert("RGB").resize((size * 2, size * 2), Image.BICUBIC)).astype(float)
        q = pano[(el / .62 * 899).round().astype(int).clip(0, 899), a.astype(int) % A_]
        k = (q[..., 3] * (el > 0) * (el < .62))[..., None]
        c = c * (1 - k) + q[..., :3] * k
        low = np.clip(-el / .32, 0, 1)[..., None] ** .6
        c = np.where((el <= 0)[..., None], np.array((120, 138, 152.)) * (1 - low) + np.array(sea, float) * low, c)
        Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((size, size), Image.BOX).save(p)


def smack(D, x, y, z, yaw, L=520, name="smack"):
    """A fishing smack at a plan position with the shapes people stand on: hull, gunwales, wheelhouse. z = keel."""
    k = L / 520
    hull = [(u * k, v * k, h * k) for u, v, h in ((-10, -240, 14), (10, -240, 14), (-10, 200, 8), (10, 200, 8), (-70, -246, 66), (70, -246, 66), (-88, -60, 60), (88, -60, 60), (-80, 90, 62), (80, 90, 62), (0, 250, 66))]
    X, Y = D.at(name, lambda: boat(L), x, y, z, yaw)
    w = D.w
    w.ghosthull([tuple(map(round, p)) for p in w.turned(X, Y, yaw, [(a, b, z + c) for a, b, c in hull])])
    return X, Y


def signpost(D, x, y, deg, rows):
    """Boards on a post, read by somebody who looks in direction deg. rows: (small line, name, letter, direction in which it lies)."""
    out = []
    for a, b, c, to in rows:
        d = (to - deg + 180) % 360 - 180
        out.append((a, b, c, 2 if abs(d) < 30 else -1 if d > 0 else 1))

    def mesh():
        m = plate(out)
        tall = len(out) * 32
        for k in m.strips:
            m.strips[k] = [[(tuple(np.add(v[0], (0, 4, 92))), *v[1:]) for v in s] for s in m.strips[k]]
        use(m, "log")
        m.skin("back", F_.dyed("weathered_planks", [v * .8 for v in BOARD], 64, 64, turn=1))
        for s in (-1, 1):
            m.tube("log", [(s * 34, 0, -8), (s * 34, 0, 100 + tall / 2)], 3.4, 6, 1, 90)
        m.quad("back", (-46, 4.4, 92 - tall / 2), (46, 4.4, 92 - tall / 2), (46, 4.4, 92 + tall / 2), (-46, 4.4, 92 + tall / 2), (0, 0, 1, .4))
        return m
    X, Y = D.at("sign_" + "_".join(f"{q[1][:4].strip()}{q[3]}" for q in out), mesh, x, y, None, deg + 90, (38, 5, 124))
    r = math.radians(deg)
    D.w.meta.setdefault("plates", []).append((out, X - 60 * math.cos(r), Y - 60 * math.sin(r), deg, D.w.ground(X, Y)[0] + 92))
    print("sign", out, "at", (x, y), "seen towards", deg)


def cradle():
    """Timber frame that carries a smack ashore, on two rails that run down into the water along -x. Middle of the frame at the origin."""
    m = use(Mesh(), "log", "iron")
    m.skin("beam", F_.surface("weathered_brown_planks", 64, 128, .7, turn=1))
    for x in (-170, -10, 150):
        bar(m, "beam", x - 8, -90, 0, x + 8, 90, 14, "nsewt")
        for s in (-1, 1):
            m.tube("log", [(x, s * 82, 10), (x, s * 82, 68)], 7, 7, 1, 90, "log"), m.tube("log", [(x, s * 80, 60), (x, s * 40, 12)], 4, 5, 1, 90)
    for y in (-46, 46):
        bar(m, "iron", -330, y - 3, 0, 130, y + 3, 4, "nst")
        q = [(-330, y - 3, 4), (-330, y + 3, 4), (-800, y + 3, -168), (-800, y - 3, -168)]
        m.quad("iron", q[0], q[1], q[2], q[3], (0, 0, 1, 9))
        for s in (-1, 1):
            e = [(-330, y + s * 3, 0), (-330, y + s * 3, 4), (-800, y + s * 3, -168), (-800, y + s * 3, -172)]
            m.quad("iron", *(e if s < 0 else e[::-1]), (0, 0, 1, 9))
    return m


def slope(rows):
    """Snow that clings to a cliff, wall at y = -90. rows: (place along the cliff, how thick, lower edge, upper edge)."""
    m = Mesh()
    m.skin("rocksnow", rockskin(1))
    P = [[(x, y, z) for y, z in ((-92, lo), (-26 * f, lo - 4), (2 * f, lo + 16), (-10 * f, lo + 44 * f), (-44, hi - 26), (-92, hi))] for x, f, lo, hi in rows]
    P = [list(c) for c in zip(*P)]
    m.grid("rocksnow", P, [r[0] / 150 for r in rows], [0, .3, .45, .7, 1, 1.3], closed=False, flip=True)
    return m


def shelf(L=128, h=84, deep=30, seed=1):
    """Shelf of boards against a wall (wall at y = deep / 2) with paint tins, small boxes and rolls of line."""
    m, r = use(Mesh(), "iron"), random.Random(seed)
    m.skin("board", F_.surface("weathered_brown_planks", 128, 64, .95)), m.skin("boxwood", F_.surface("weathered_planks", 64, 64, .8, (1.05, .95, .82))), m.skin("line", F_.dyed("weathered_planks", (164, 138, 92), 32, 32))
    for k, c in (("tinred", (140, 44, 34)), ("tinblue", (52, 78, 104)), ("tingrey", (128, 128, 122))):
        m.skin(k, F_.dyed("rusty_painted_metal", c, 32, 32, contrast=.6))
    y0, y1 = -deep / 2, deep / 2
    for x in (-L / 2, 0, L / 2 - 4):
        bar(m, "board", x, y0, 0, x + 4, y1, h, "newst")
    for z in (6, 32, 58, h):
        bar(m, "board", -L / 2 - 2, y0, z, L / 2 + 2, y1, z + 2.5, "newstb")
    for z in (8.5, 34.5, 60.5):
        for x0 in (-L / 2 + 8, 8):
            x = x0
            while x < x0 + L / 2 - 26:
                q = r.random()
                if q < .42:
                    k = r.choice(("tinred", "tinblue", "tingrey", "tingrey"))
                    m.tube(k, [(x + 5, y0 + 9, z), (x + 5, y0 + 9, z + 11)], 5, 9, 1, 24, caps=k)
                    x += 13
                elif q < .66:
                    bar(m, "boxwood", x, y0 + 3, z, x + 17, y0 + 18, z + r.choice((9, 13)), "nsewt")
                    x += 21
                elif q < .8:
                    m.tube("line", [(x + 7, y0 + 11, z), (x + 7, y0 + 11, z + 6)], 7, 9, 1, 12, caps="line")
                    x += 17
                else:
                    x += 10
    return m
