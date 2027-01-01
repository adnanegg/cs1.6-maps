"""Tides: water that rises and falls by the clock, and rafts that float on it.

The game treats func_water as a slow door, so one clock (blasts.py: it starts anew each round, also in the original game) can move every basin and every raft of a map together, without a plugin. A new round lets the water
run off at the same slow speed (ReGameDLL sends every door home). While the tide is out the water lies inside the ground, where it is not sent to anybody.
The surface is one drifting photo ("scroll..."), not a "!" texture: the engine cuts those into tiles of 64 units and draws thousands of them on a bay."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import medina as M
import photo as F_
import sitemarks as K
from blasts import Blasts
from mdl import Mesh


class Tide:
    def __init__(self, w, low, high, bed, name="tide", tex="scrollsea", amount=172):
        """low, high: the two levels of the surface; bed: the deepest floor that gets wet"""
        self.w, self.low, self.high, self.bed, self.name, self.tex, self.amount = w, low, high, bed, name, tex, amount
        self.lift = high - low

    def timer(self, spare, start=45, rise=25, stay=60, times=3):
        """water begins to come in `start` seconds after the round began, takes `rise` seconds, stays, and goes out again; the same once more.
        spare: a place deep in solid ground for the works of the clock, 200 units free along x"""
        self.speed = self.lift / rise
        clock = Blasts(self.w, spare)
        for i in range(times):
            clock.after(start + i * (rise + stay), f"turn{i}"), clock.relay(f"turn{i}", self.name)
        clock.works()

    def sea(self, x0, y0, x1, y1):
        """one basin; make several of a wide bay, for a basin is drawn whole as soon as a corner of it is in view"""
        b, z0 = [], self.low - (self.high - self.bed) - 16
        self.w.m.box(x0, y0, z0, x1, y1, self.low, {"top": self.tex, "*": "NULL"}, b)
        self.move("func_water", b, self.low - z0, skin=-3, rendermode=2, renderamt=self.amount, rendercolor="0 0 40", WaveHeight=0)
        b = []                                                                 # the same surface for those who look up from below
        self.w.m.box(x0, y0, self.low - 2, x1, y1, self.low - 1, {"bottom": self.tex, "*": "NULL"}, b)
        self.move("func_door", b, 1, spawnflags=40, movesnd=0, stopsnd=0, rendermode=2, renderamt=self.amount, rendercolor="0 0 40")

    def raft(self, brushes, z0, z1, above=6, **kv):
        """something that lies on the ground at low tide and floats at high tide; z0, z1: height of its brushes on the ground; above: how far its deck stands out of the water"""
        self.move("func_door", brushes, z1 - z0, self.high + above - z1, **{"spawnflags": 32, "movesnd": 0, "stopsnd": 0, "zhlt_lightflags": 0, **kv})

    def move(self, cls, b, tall, lift=None, **kv):
        self.w.m.ent(cls, b, targetname=self.name, angles="-90 0 0", speed=round(self.speed * (lift or self.lift) / self.lift, 2), wait=-1, lip=tall - 2 - (lift or self.lift), dmg=0, **{"spawnflags": 32, **kv})

    def pontoon(self, x0, y0, x1, y1, ground, wide=92, deck="planks", log="timber"):
        """one floating length of a bridge, in world units: planks on three logs. Its deck comes level with a quay 8 units above high water."""
        w, m = self.w, self.w.m
        L = math.dist((x0, y0), (x1, y1))
        dx, dy = (x1 - x0) / L, (y1 - y0) / L
        q = lambda u, v, z: (round(x0 + dx * u - dy * v), round(y0 + dy * u + dx * v), z)  # noqa: E731
        slab = lambda u0, u1, v0, v1, a, b, t, to: m.hull([q(u, v, z) for u in (u0, u1) for v in (v0, v1) for z in (a, b)], t, to)  # noqa: E731
        b = []
        slab(0, L, -wide / 2, wide / 2, ground + 12, ground + 18, {"*": log, "top": deck}, b)
        for v in (-wide / 2 + 10, wide / 2 - 10):
            slab(4, L - 4, v - 8, v + 8, ground + 1, ground + 12, {"*": log, "top": "NULL"}, b)
        self.raft(b, ground + 1, ground + 18, 8)


def water(rgb=(48, 104, 104), n=256, seed=5):
    """a calm sea from above: small waves lit from one side. Repeats without a seam."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    q = np.hypot(fx * .8, fy * 1.25)
    h = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * np.exp(-((q - .035) / .02) ** 2)))
    s = np.roll(h, 1, 0) - np.roll(h, -1, 0) + .6 * (np.roll(h, 1, 1) - np.roll(h, -1, 1))
    s /= np.abs(s).max()
    a = np.array(rgb, float) * (1 + .26 * s[..., None]) + np.array((150, 168, 160.)) * np.clip(s - .42, 0, 1)[..., None] * 1.1
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def seasky(folder, name, sun, near=(44, 104, 116), far=(150, 184, 200), haze=(206, 220, 228)):
    """Paints an open sea into the lower half of the six pictures of a sky, with the glitter of the sun on it."""
    r = np.random.default_rng(8)
    n = 512
    f = np.fft.fftfreq(n)
    q = np.hypot(*np.meshgrid(f, f))
    h = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * np.exp(-((q - .03) / .02) ** 2)))
    h /= np.abs(h).max()
    s = np.array(sun, float) / np.linalg.norm(sun)
    for suf in ("rt", "lf", "bk", "ft", "dn"):
        p = folder / f"{name}{suf}.tga"
        im = np.array(Image.open(p).convert("RGB")).astype(float)
        k = im.shape[0]
        S, T = np.meshgrid((np.arange(k) + .5) / k * 2 - 1, 1 - (np.arange(k) + .5) / k * 2)
        o = np.ones_like(S)
        d = np.stack({"rt": (o, -S, T), "lf": (-o, S, T), "bk": (S, o, T), "ft": (-S, -o, T), "dn": (T, -S, -o)}[suf], -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        down = np.maximum(-d[..., 2], 2e-3)
        t = np.minimum(1 / down, 60)
        wave = ndimage.map_coordinates(h, [(d[..., 1] * t * 60) % n, (d[..., 0] * t * 60) % n], order=1, mode="grid-wrap") * np.exp(-t / 9)
        k1 = np.clip(1 - down * 2.2, 0, 1)[..., None] ** 2
        c = np.array(near, float) * (1 - k1) + np.array(far, float) * k1
        c = c * (1 + .3 * wave[..., None])
        glit = np.clip(d[..., 0] * s[0] / np.hypot(*s[:2]) + d[..., 1] * s[1] / np.hypot(*s[:2]), 0, 1) ** 14 * np.clip(1 - down * 1.6, 0, 1)
        c += np.array((90, 80, 56.)) * (glit * (.6 + 1.2 * wave))[..., None]
        fog = np.clip(1 - down / .07, 0, 1)[..., None] ** 2
        c = c * (1 - fog) + np.array(haze, float) * fog
        mix = np.clip((.004 - d[..., 2]) / .01, 0, 1)[..., None]
        Image.fromarray((im * (1 - mix) + c * mix).clip(0, 255).astype(np.uint8)).save(p)


# ------------------------------------------------------------ things
def shell_a(size=104):
    """The letter A laid in cockle shells on a patch of old mortar. About 200 triangles."""
    m, r = Mesh(), random.Random(3)
    im = F_.dyed("white_rough_plaster", (112, 104, 92), 128, 128, contrast=.7)
    edge = [(-(size * .5 + r.uniform(-7, 5)) * math.cos(i / 14 * math.tau), 1, size * .54 + (size * .58 + r.uniform(-7, 5)) * math.sin(i / 14 * math.tau)) for i in range(14)]
    m.fan(m.skin("mortar", im), edge, (0, 1, 0))
    g = Image.new("RGB", (64, 64), (250, 240, 220))
    d = ImageDraw.Draw(g)
    for i in range(13):
        a = math.pi * (i + .5) / 13
        d.line((32, 62, 32 + 60 * math.cos(a), 62 - 60 * math.sin(a)), fill=(196, 160, 130), width=1)
    for q in (22, 38, 52):
        d.arc((32 - q, 62 - q, 32 + q, 62 + q), 180, 360, fill=(236, 226, 206), width=2)
    k = m.skin("cockle", g.filter(ImageFilter.GaussianBlur(.6)))
    S, top, z = size * .33, size * 1.0, size * .12
    spots = [(-S + S * t, z + (top - z) * t) for t in np.linspace(0, 1, 8)] + [(S - S * t, z + (top - z) * t) for t in np.linspace(0, .88, 7)] + [(x, z + (top - z) * .34) for x in (-S * .36, 0, S * .36)]
    for x, h in spots:
        a, R = r.uniform(-.5, .5), r.uniform(10, 11.6)
        c, s = math.cos(a), math.sin(a)
        rim = [(R * math.cos(t), R * math.sin(t) * 1.05 - R * .45) for t in np.linspace(math.pi, 0, 6)]
        P = [(x - (u * c - v * s), 2, h + u * s + v * c) for u, v in rim]
        crown = (x, 6, h)
        uv = [(.5 + u / R / 2.1, .95 - (v + R * .45) / R / 1.15) for u, v in rim]
        for i in range(5):
            m.strip(k, [(crown, (0, 1, 0), .5, .45), (P[i + 1], (0, .8, .6), *uv[i + 1]), (P[i], (0, .8, .6), *uv[i])])
        m.strip(k, [(crown, (0, 1, 0), .5, .45), (P[0], (0, .8, -.6), *uv[0]), (P[5], (0, .8, -.6), *uv[5])])
    return m


def sack_b(w=78, h=104):
    """A full flour sack hung on a hook, the letter B stencilled on it. About 130 triangles."""
    m = Mesh()
    im = F_.dyed("hessian_230", (206, 184, 142), 128, 128, (0, 0, .5, .5), contrast=.9).convert("RGB")
    g = np.array(K.glyph("B", 128, 128, 92, at=(.5, .6)).convert("L").filter(ImageFilter.GaussianBlur(.8))).astype(float)[..., None] / 255
    g[:, 60:64] *= .25
    a = np.array(im).astype(float)
    k = m.skin("floursack", Image.fromarray((a * (1 - g * .8) + np.array((40, 52, 84.)) * g * .8).clip(0, 255).astype(np.uint8)))
    n, rows = 7, 8
    P = []
    for j in range(rows + 1):
        t = j / rows
        z = h * (1 - t)
        half = w / 2 * (.24 if j == 0 else .16 if j == 1 else min(1, .55 + .28 * (j - 1) ** .7)) * (1 if j < rows else .86)
        deep = (5 if j < 2 else 13 + 5 * math.sin(t * math.pi)) * (1 if j < rows else .5)
        P.append([(half * math.cos(math.pi * i / n) * -1, 1 + deep * math.sin(math.pi * i / n) ** .7, z) for i in range(n + 1)])
    m.grid(k, P, np.linspace(1, 0, n + 1), np.linspace(0, 1, rows + 1), closed=False)
    M.bar(m, m.skin("sackhook", F_.dyed("rusty_metal_02", (70, 64, 58), 32, 32)), -2, 0, h - 2, 2, 9, h + 7, "nstbew")
    return m


def whole(m, far=10, few=16):
    """The same thing without the crumbs that a coarse copy leaves in the air: strips of a few corners with nothing else near them."""
    every = [(k, i, np.array([c[0] for c in s], float)) for k, q in m.strips.items() for i, s in enumerate(q)]
    drop = set()
    P = np.concatenate([e[2] for e in every])
    owner = np.concatenate([np.full(len(e[2]), n) for n, e in enumerate(every)])
    lump = list(range(len(every)))                                                # strips that touch belong together

    def root(a):
        while lump[a] != a:
            a = lump[a]
        return a
    for n, e in enumerate(every):
        for p in e[2]:
            for o in set(owner[(np.abs(P - p) < far).all(1)]):
                lump[root(o)] = root(n)
    size = {}
    for n, e in enumerate(every):
        size[root(n)] = size.get(root(n), 0) + len(e[2]) - 2
    for n, (k, i, _) in enumerate(every):
        if size[root(n)] <= few:
            drop.add((k, i))
    for k in m.strips:
        m.strips[k] = [s for i, s in enumerate(m.strips[k]) if (k, i) not in drop]
    return m


def gauge(h=170):
    """Tide pole: white and red feet, so that everybody sees how high the water stands."""
    m = Mesh()
    im = Image.new("RGB", (32, 128), (222, 216, 202))
    d = ImageDraw.Draw(im)
    for i in range(0, 128, 32):
        d.rectangle((0, i, 32, i + 15), fill=(170, 48, 36))
    m.tube(m.skin("gauge", im), [(0, 0, 0), (0, 0, h)], [5, 5], 6, 1, 96)
    return m
