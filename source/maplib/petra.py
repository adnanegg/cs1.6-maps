"""petra.py: pieces of a town cut from rose sandstone: banded rock, facades, columns, tents of the people who live there."""
import math
import random
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import assets as A
import photo as F_
from mdl import Mesh

BANDS = ((176, 92, 70), (204, 130, 94), (226, 178, 140), (158, 74, 66), (192, 112, 84), (214, 152, 108), (150, 80, 72), (200, 118, 82))
S_ = 256                                                                              # units per picture of banded rock


@lru_cache(None)
def banded(n=512, seed=1, wild=1.0, photo="cliff_side", keep=.12, rough=1.0, pale=0.0, light=1.0):
    """Rock in the wavy layers of the place: light and dark of a photograph, colours in bands that swell and fade. Repeats without a seam."""
    a = np.array(F_.dyed(photo, (128, 128, 128), n, n, contrast=rough)).astype(float).mean(2)
    own = np.array(F_.surface(photo, n, n)).astype(float)
    y, x = np.mgrid[0:n, 0:n].astype(float) * math.tau / n
    q = random.Random(seed)
    bend = sum(q.uniform(.4, 1) / k ** 1.2 * np.sin(k * x + r * y + q.uniform(0, 6)) for k, r in ((1, 0), (2, 1), (3, -1), (5, 1), (7, 0))) * .34 * wild
    t = (y + bend) / math.tau * len(BANDS) * (2 if wild > 1.5 else 1)
    t = t + .55 * np.sin(2 * y + 1.7 * np.sin(x) + q.uniform(0, 6)) + .2 * np.sin(9 * y + 2 * bend)
    B = np.array(BANDS, float)
    i = np.floor(t).astype(int)
    f = (t - i)[..., None]
    f = np.clip((f - .5) * (3.2 if wild > 1.5 else 1.7) + .5, 0, 1)
    c = B[i % len(B)] * (1 - f) + B[(i + 1) % len(B)] * f
    if pale:
        c = c * (1 - pale) + np.array((214, 160, 122), float) * pale
    g = (a / a.mean())[..., None]
    out = c * g * (1 - keep) + own * keep
    return Image.fromarray((out * light).clip(0, 255).astype(np.uint8))


def dressed(seed=2, pale=.35, light=1.0, n=256):
    """The same rock smoothed by the chisel: fine slanting strokes."""
    im = np.array(banded(n, seed, 1.0, "sandstone_cracks", .1, .55, pale, light)).astype(float)
    y, x = np.mgrid[0:n, 0:n]
    s = (np.sin((x + y) * math.tau / n * 32 + 1.5 * np.sin(y * math.tau / n * 3)) + .6 * np.sin((x + y * 2) * math.tau / n * 21)) * .5
    return Image.fromarray((im * (1 + .035 * s[..., None])).clip(0, 255).astype(np.uint8))


def riser(seed=9):
    """Front of a stone step, 16 units high (two in the picture at scale .5): worn bright edge, shadow below it, dirt at the foot."""
    im = np.array(dressed(seed, .5, .86)).astype(float)[:64, :256]
    y = np.arange(64) % 32 / 32
    im *= np.interp(y, (0, .1, .16, .3, .75, 1), (1.22, 1.2, .62, .9, .95, .6))[:, None, None]
    return Image.fromarray(im.clip(0, 255).astype(np.uint8))


def warm(im, k):
    """Colours times k. Where that is too bright for the picture the whole colour is scaled: cut off channel by channel, rose turns to a pale green."""
    a = np.array(im).astype(float) * k
    return Image.fromarray((a * np.minimum(1, 246 / np.maximum(1, a.max(2, keepdims=True)))).astype(np.uint8))


@lru_cache(None)
def pic(name):
    if name == "cut":
        return warm(dressed(2, .4, .86), (1.5, 1.22, 1.16))                                    # models stand in the shade of their own wall: brighter than the rock
    if name == "behind":                                                                # wall behind the columns: in their shade, so that the front stands out
        return Image.fromarray((np.array(pic("cut")).astype(float) * (.76, .7, .69)).astype(np.uint8))
    if name == "rock":
        return warm(banded(256, 3, 1.0, "cliff_side", .1, .9, .05, .82), (1.42, 1.2, 1.14))
    if name == "dark":
        return dressed(4, .2, .34)
    if name == "hair":
        return F_.dyed("hessian_230", (52, 42, 38), 128, 128, contrast=1.2)
    if name == "hairband":
        im = np.array(F_.dyed("hessian_230", (54, 44, 40), 128, 128, contrast=1.2)).astype(float)
        for y0, h, c in ((10, 8, (186, 168, 140)), (52, 5, (120, 52, 42)), (84, 9, (186, 168, 140))):
            im[y0:y0 + h] = im[y0:y0 + h] / 48 * np.array(c) * .9
        return Image.fromarray(im.clip(0, 255).astype(np.uint8))
    if name == "pole":
        return F_.surface("weathered_brown_planks", 64, 128, 1.15, (1.08, 1, .9))
    if name == "wood":
        return F_.surface("weathered_brown_planks", 128, 128, .95)
    if name == "rope":
        return F_.dyed("hessian_230", (168, 142, 100), 32, 32, contrast=1.2)
    if name == "iron":
        return F_.surface("rusty_metal_02", 64, 64, .8)
    if name == "copper":
        return F_.dyed("rusty_painted_metal", (150, 92, 54), 64, 64, contrast=.8)
    if name == "soot":
        return F_.dyed("rusty_painted_metal", (40, 38, 36), 64, 64)
    if name == "clay":
        return F_.dyed("clay_plaster", (178, 104, 72), 64, 64, contrast=1.1)
    if name == "sand":
        return F_.dyed("sandy_gravel_02", (196, 142, 104), 128, 128)
    raise KeyError(name)


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return m


def block(m, skin, x0, y0, z0, x1, y1, z1, faces="nsewt", s=S_):
    """Sharp block; its picture lies at the same place on all blocks, so that the layers of the rock run through."""
    P = {"n": (((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), 0), "s": (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), 0),
         "e": (((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), 1), "w": (((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), 1),
         "t": (((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), 2), "b": (((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)), 2)}
    for f in faces:
        q, k = P[f]
        a, b, c, d = q
        uv = [(p[0] / s, -p[2] / s) if k == 0 else (p[1] / s, -p[2] / s) if k == 1 else (p[0] / s, p[1] / s) for p in (a, b, d, c)]
        n = {"n": (0, 1, 0), "s": (0, -1, 0), "e": (1, 0, 0), "w": (-1, 0, 0), "t": (0, 0, 1), "b": (0, 0, -1)}[f]
        m.strip(skin, [(p, n, u, v) for p, (u, v) in zip((a, b, d, c), uv)])


def moulding(m, skin, x0, x1, z, prof, s=S_, ends=True):
    """Band along the wall with the profile [(out, up)] from bottom to top, out from y = 0."""
    P = [(d, z + h) for d, h in prof]
    for (d0, h0), (d1, h1) in zip(P, P[1:]):
        L = math.hypot(d1 - d0, h1 - h0)
        n = ((h1 - h0) / L, -(d1 - d0) / L)
        N = (0, n[0], n[1])
        a, b, c, d = (x1, d0, h0), (x0, d0, h0), (x0, d1, h1), (x1, d1, h1)
        m.strip(skin, [(p, N, p[0] / s, -(p[2] + p[1] * .7) / s) for p in (a, b, d, c)])
    if ends:
        for x, k in ((x0, -1), (x1, 1)):
            ring = [(x, 0, P[0][1])] + [(x, d, h) for d, h in P] + [(x, 0, P[-1][1])]
            for i in range(1, len(ring) - 1):
                q = [ring[0], ring[i], ring[i + 1]]
                if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[0] * k < 0:
                    q = [q[0], q[2], q[1]]
                if np.linalg.norm(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))) > .1:
                    m.strip(skin, [(p, (k, 0, 0), p[1] / s, -p[2] / s) for p in q])


CAVETTO = ((0, 0), (5, 0), (6, 4), (8, 12), (14, 20), (22, 24), (22, 30), (0, 30))           # the hollow Egyptian cornice that all facades here share
ARCHITRAVE = ((0, 0), (7, 0), (7, 9), (10, 9), (10, 18), (13, 20), (13, 24), (0, 24))


def scaled(p, k):
    return [(a * k, b * k) for a, b in p]


def pilaster(m, x, w, z0, z1, d=8):
    block(m, "cut", x - w / 2, 0, z0, x + w / 2, d, z1 - 22, "new")
    block(m, "cut", x - w / 2 - 3, 0, z0, x + w / 2 + 3, d + 3, z0 + 10, "newt")
    for (h0, h1, o) in ((22, 17, 2), (17, 7, 5), (7, 0, 9)):                                 # the horned capital of the Nabataeans, in three steps
        block(m, "cut", x - w / 2 - o, 0, z1 - h0, x + w / 2 + o, d + o, z1 - h1, "newtb")


def column(m, x, y, r, z0, z1, sides=12):
    """Round column with base and bell-shaped capital."""
    h = z1 - z0
    c = r * .92
    m2 = [(r * 1.4, z0), (r * 1.4, z0 + r * .35), (r * 1.15, z0 + r * .5), (r * 1.22, z0 + r * .75), (r, z0 + r * .95), (c, z1 - r * 2.1), (c * 1.12, z1 - r * 2.0), (c * 1.02, z1 - r * 1.9), (c * 1.18, z1 - r * 1.1), (c * 1.5, z1 - r * .42)]
    with m.at(x, y, 0):
        m.lathe("cut", m2, sides, max(1, round(math.tau * r / S_ * 2)) / 1, [-(z) / S_ for _, z in m2])
    k = r * 1.5
    block(m, "cut", x - k, y - k, z1 - r * .42, x + k, y + k, z1, "nsewtb")


def doorway(m, w, h, x=0, z=0, gable=True, blind=False):
    """Frame of a door in relief: half columns, beam, low gable. The opening itself stays free, or dark if nobody goes in."""
    for s in (-1, 1):
        pilaster(m, x + s * (w / 2 + 9), 14, z, z + h + 2, 7)
    moulding(m, "cut", x - w / 2 - 24, x + w / 2 + 24, z + h, scaled(ARCHITRAVE, .8))
    if gable:
        z1, a, b = z + h + 19, w / 2 + 28, (w + 56) * .19
        for s in (-1, 1):
            q = [(x + s * a, 11, z1), (x, 11, z1 + b), (x, 11, z1 + b - 7), (x + s * (a - 26), 11, z1)]
            q2 = [(x + s * a, 0, z1), (x + s * a, 11, z1), (x, 11, z1 + b), (x, 0, z1 + b)]
            for c in (q, q2):
                nn = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0]))
                if (nn[1] if c is q else nn[2]) < 0:
                    c = [c[1], c[0], c[3], c[2]]
                nn = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0]))
                nn = nn / np.linalg.norm(nn)
                m.strip("cut", [(p, nn, p[0] / S_, -(p[2] + p[1]) / S_) for p in (c[0], c[1], c[3], c[2])])
    if blind:
        block(m, "dark", x - w / 2, 0, z, x + w / 2, .8, z + h, "n")


def steps(m, x0, x1, z, h=110, n=5, d=10):
    """The two big flights of steps that meet at the edges of a facade: high outside, low in the middle."""
    w = (x1 - x0) / 2
    for i in range(n):
        a = w * (1 - i / n) * .96
        for s in (-1, 1):
            e = (x0, x0 + a) if s < 0 else (x1 - a, x1)
            block(m, "cut", e[0], 0, z + h * i / n, e[1], d, z + h * (i + 1) / n, "newt")


def plain(m, w, h, door=None, y=.6):
    """The smoothed wall behind a front, with the door left open."""
    a, b = door or (0, 0)
    for x0, x1, z0, z1 in ((-w / 2, -a / 2, 0, b), (a / 2, w / 2, 0, b), (-w / 2, w / 2, b, h)) if door else ((-w / 2, w / 2, 0, h),):
        if z1 > z0:
            block(use(m, "behind"), "behind", x0, 0, z0, x1, y, z1, "n")


def facade(w=300, h=360, door=(64, 112), kind=0, blind=False):
    """House or tomb front cut into the cliff. Wall at y = 0, out along +y, the door in the middle."""
    m = use(Mesh(), "cut")
    if blind:
        use(m, "dark")
    top = h - 120 if kind != 2 else h - 70
    plain(m, w, top, door)
    z = top - 54
    for x in (-w / 2 + 14, w / 2 - 14) + ((-w / 6 - 14, w / 6 + 14) if w > 330 else ()):
        pilaster(m, x, 26 if w > 260 else 20, 0, z)
    moulding(m, "cut", -w / 2 - 4, w / 2 + 4, z, ARCHITRAVE)
    moulding(m, "cut", -w / 2 - 4, w / 2 + 4, z + 24, scaled(CAVETTO, 1.0))
    if kind == 2:                                                                       # two rows of small steps
        k = max(4, round(w / 62))
        for r in range(2):
            zz = top + r * 46
            for i in range(k):
                c = -w / 2 + (i + .5) * w / k
                for j in range(3):
                    block(m, "cut", c - w / k / 2 * (1 - j / 3) + 1, 0, zz + j * 11, c + w / k / 2 * (1 - j / 3) - 1, 7, zz + j * 11 + 11, "newt")
            if not r:
                moulding(m, "cut", -w / 2 - 2, w / 2 + 2, zz + 34, scaled(CAVETTO, .4))
    else:
        steps(m, -w / 2, w / 2, top + 4, h - top - 4)
    doorway(m, *door, gable=kind != 1, blind=blind)
    return m


def treasury(w=600, h=640, door=(104, 190), far=False):
    """The great front: six columns below, a broken gable with a round temple between above, an urn on top that everybody has shot at."""
    m = use(Mesh(), "cut")
    r, z0, z1 = 21, 0, 262
    X = [-w / 2 + 42, -w / 2 + 128, -92, 92, w / 2 - 128, w / 2 - 42]
    n = 7 if far else 12
    plain(m, w, h - 92, door)
    for x in X:
        column(m, x, 34, r, z0, z1, n)
    deep = 62
    block(m, "cut", -w / 2, 0, z1, w / 2, deep, z1 + 22, "newb"), moulding(m, "cut", -w / 2, w / 2, z1 + 22, [(deep, 0), (deep + 4, 2), (deep + 4, 10), (deep + 12, 18), (deep + 12, 24), (0, 24)])
    z = z1 + 46
    for s in (-1, 1):                                                                 # low gable over the four in the middle
        a, b = 190, 62
        for q, k in (([(s * a, deep, z), (0, deep, z + b), (0, deep, z), (0, deep, z)], 1), ([(s * a, 0, z), (s * a, deep + 8, z), (0, deep + 8, z + b), (0, 0, z + b)], 2), ([(s * a, deep + 8, z - 1), (s * a, deep + 8, z + 11), (0, deep + 8, z + b + 1), (0, deep + 8, z + b - 11)], 1)):
            nn = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])) if k == 1 else np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0]))
            if nn[k] < 0:
                q, nn = [q[1], q[0], q[3], q[2]] if k == 2 or q[2] != q[3] else [q[1], q[0], q[2], q[2]], -nn
            nn = nn / np.linalg.norm(nn)
            m.strip("cut", [(p, nn, p[0] / S_, -(p[2] + p[1] * .5) / S_) for p in ((q[0], q[1], q[3], q[2]) if q[2] != q[3] else (q[0], q[1], q[2]))])
    zu, zt = z + 66, h - 92                                                           # upper floor
    block(m, "cut", -w / 2 + 16, 0, z, w / 2 - 16, 30, zu, "newt")
    for x in (-w / 2 + 42, -w / 2 + 128, w / 2 - 128, w / 2 - 42):
        column(m, x, 22, 15, zu, zt - 30, n)
    for s in (-1, 1):                                                                 # the halves of the broken gable
        x0, x1 = sorted((s * (w / 2 - 14), s * (w / 2 - 156)))
        block(m, "cut", x0, 0, zt - 30, x1, 40, zt - 12, "newb"), moulding(m, "cut", x0, x1, zt - 12, [(40, 0), (48, 7), (48, 12), (0, 12)])
        a, b = (s * (w / 2 - 14), zt), (s * (w / 2 - 156), zt + 58)
        for q, k in (([(a[0], 40, zt), (b[0], 40, b[1]), (b[0], 40, zt)], 1), ([(a[0], 0, a[1]), (a[0], 48, a[1]), (b[0], 48, b[1]), (b[0], 0, b[1])], 2), ([(b[0], 0, zt), (b[0], 48, zt), (b[0], 48, b[1]), (b[0], 0, b[1])], 0)):
            nn = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            if nn[k] * (-s if k == 0 else 1) < 0:
                q, nn = ([q[1], q[0], *q[2:][::-1]] if len(q) == 4 else [q[1], q[0], q[2]]), -nn
            nn = nn / np.linalg.norm(nn)
            m.strip("cut", [(p, nn, (p[0] if k else p[1]) / S_, -(p[2] + (p[1] * .5 if k == 2 else 0)) / S_) for p in ((q[0], q[1], q[3], q[2]) if len(q) == 4 else q)])
    s_ = 8 if far else 16
    with m.at(0, 26, 0):                                                              # the round temple
        prof = [(58, zu), (58, zu + 12), (46, zu + 14), (46, zt - 34), (62, zt - 30), (62, zt - 12), (70, zt - 6), (70, zt), (58, zt + 6), (34, zt + 34), (14, zt + 46), (9, zt + 48), (4, zt + 53), (6, zt + 57), (17, zt + 67), (19, zt + 75), (13, zt + 82), (7, zt + 84), (9, zt + 88), (2, zt + 92)]
        m.lathe("cut", prof, s_, 2, [-p[1] / S_ for p in prof])
        for i in range(0 if far else 4):
            g = math.pi / 2 + (i - 1.5) * .62
            column(m, 55 * math.cos(g), 55 * math.sin(g), 8, zu + 12, zt - 30, 8)
    for s in (-1, 1):
        pilaster(m, s * (door[0] / 2 + 12), 18, 0, door[1] + 4, 8)
    moulding(m, "cut", -door[0] / 2 - 30, door[0] / 2 + 30, door[1], scaled(ARCHITRAVE, 1.1))
    return m


def urn():
    """The urn on the roof, with the marks of a hundred years of bullets. Foot at z = 0, 44 high."""
    m = use(Mesh(), "cut")
    p = [(9, 0), (9, 4), (4, 8), (6, 12), (17, 22), (19, 30), (13, 37), (7, 39), (9, 43), (3, 47)]
    m.lathe("cut", p, 12, 1, [-z / 64 for _, z in p])
    return m


def drum(r=22, h=26, seed=0):
    """Fallen piece of a column, lying down along x, on the ground."""
    m = use(Mesh(), "cut")
    q = random.Random(seed)
    n = 12
    R = [[(x, r * f * math.cos(a), r + r * f * math.sin(a)) for a, f in zip(np.arange(n) * math.tau / n, F)] for x, F in ((-h / 2, [q.uniform(.9, 1) for _ in range(n)]), (-h / 2 + 2, [1] * n), (h / 2 - 2, [1] * n), (h / 2, [q.uniform(.86, 1) for _ in range(n)]))]
    m.grid("cut", R, [k * 2 / n * .5 for k in range(n + 1)], [0, .02, .1, .12], flip=False)
    m.fan("cut", R[-1], (1, 0, 0)), m.fan("cut", R[0][::-1], (-1, 0, 0))
    return m


def standing(h=170, r=22, broken=True, seed=1):
    """Column of the old street, broken off or whole, made of drums."""
    m = use(Mesh(), "cut")
    q = random.Random(seed)
    p = [(r * 1.4, 0), (r * 1.4, r * .4), (r * 1.15, r * .55), (r * 1.2, r * .8), (r, r)]
    z = r
    while z < h - 8:
        z1 = min(h, z + q.uniform(38, 52))
        p += [(r, z1 - 1.2), (r - 1.2, z1), (r, z1 + 1.2)]
        z = z1
    m.lathe("cut", p, 12, 1, [-c / S_ * 1.4 for _, c in p])
    top = [(r * math.cos(a), r * math.sin(a), h + (q.uniform(-1, 9) if broken else 0)) for a in np.arange(12) * math.tau / 12]
    low = [(r * math.cos(a), r * math.sin(a), h - 2) for a in np.arange(12) * math.tau / 12]
    m.grid("cut", [low, top], np.linspace(0, 1, 13), [0, .06])
    m.fan("cut", top, (0, 0, 1))
    return m


def tent(L=330, D=170, h=112, seed=1):
    """House of hair: long black tent of woven goat hair, open to the front (+y). Middle at the origin."""
    m = use(Mesh(), "hair", "hairband", "pole", "rope")
    q = random.Random(seed)
    nx, X = 9, np.linspace(-L / 2, L / 2, 9)
    def z(x, y):
        k = abs(((x / L + .5) * 3) % 1 - .5) * 2                                       # high at the poles, sagging between
        ridge = h * (.86 + .14 * (1 - k) if abs(x) < L / 2 - 4 else .8)
        t = y / (D / 2)
        return ridge * (1 - .42 * max(0, -t) ** 1.2 - .2 * max(0, t) ** 1.3)
    Y = (-D / 2, -D / 4, 0, D / 4, D / 2)
    top = [[(x, y, z(x, y)) for x in X] for y in Y]
    m.grid("hair", top, np.linspace(0, 3, nx), np.linspace(0, 1.6, 5), closed=False, both=True)
    back = [[(x, -D / 2 - 6 * (1 - t), z(x, -D / 2) * t) for x in X] for t in (0, .5, 1)]
    m.grid("hairband", back, np.linspace(0, 3, nx), (0, .5, 1), closed=False, both=True)
    for s in (-1, 1):
        side = [[(s * (L / 2 + 6 * (1 - t)), y, z(s * (L / 2 - 1), y) * t) for y in Y[:4]] for t in (0, .5, 1)]
        m.grid("hairband", side, np.linspace(0, 1.4, 4), (0, .5, 1), closed=False, both=True)
    for x in (-L / 3, 0, L / 3):
        for y in (0, D / 2 - 4):
            m.tube("pole", [(x, y, 0), (x + q.uniform(-3, 3), y, z(x, y) - 1)], 2.4, 6, 1, 90)
    for x in (-L / 2, -L / 6, L / 6, L / 2):
        for s in (-1, 1):
            m.tube("rope", [(x, s * D / 2, z(x, s * D / 2)), (x * 1.06, s * (D / 2 + 74), 0)], .7, 4, 1, 40)
            m.tube("pole", [(x * 1.06, s * (D / 2 + 74), -4), (x * 1.06 + 1, s * (D / 2 + 77), 9)], 1.3, 5, 1, 40)
    return m


def fire():
    """Ring of stones, ashes, a blackened coffee pot on three legs."""
    m = use(Mesh(), "cut", "soot", "iron", "wood")
    for i in range(9):
        a = i * math.tau / 9
        m.ball("cut", 21 * math.cos(a), 21 * math.sin(a), 3, 7, 6, 5, 6, 4)
    m.lathe("soot", [(17, .8), (.5, 3)], 10)
    for i in range(3):
        a = i * math.tau / 3 + .4
        m.tube("iron", [(14 * math.cos(a), 14 * math.sin(a), 0), (2 * math.cos(a), 2 * math.sin(a), 40)], .9, 5), m.tube("wood", [(13 * math.cos(a + 1), 13 * math.sin(a + 1), 2), (2, 1, 5)], 2.2, 6, 1, 40)
    m.lathe("copper", [(5, 14), (6.5, 17), (4, 25), (3, 28), (4, 30), (0.4, 33)], 10) if m.skin("copper", pic("copper")) else None
    m.tube("copper", [(5, 0, 20), (10, 0, 25), (13, 0, 30)], [2, 1.4, .8], 6)
    return m


def finds(L=130, seed=1):
    """Trestle table of the diggers: sherds and pots with numbers, a brush, a notebook."""
    m = use(Mesh(), "wood", "clay", "iron")
    q = random.Random(seed)
    m.skin("paper", F_.dyed("hessian_230", (222, 214, 190), 32, 32, contrast=.3))
    m.board("wood", -L / 2, -24, 33, L / 2, 24, 36, "nsewtb", 64)
    for x in (-L / 2 + 12, L / 2 - 12):
        for s in (-1, 1):
            m.tube("wood", [(x, s * 20, 0), (x, s * 8, 34)], 2, 4, 1, 40)
        m.board("wood", x - 1.5, -15, 14, x + 1.5, 15, 17, "nsewt", 64)
    for i in range(16):
        x, y, a, r = q.uniform(-L / 2 + 8, L / 2 - 8), q.uniform(-20, 20), q.uniform(0, 6), q.uniform(3, 6)
        P = [(x + r * q.uniform(.6, 1) * math.cos(a + k * 1.26), y + r * q.uniform(.6, 1) * math.sin(a + k * 1.26), 36.8) for k in range(5)]
        m.fan("clay", P, (0, 0, 1))
    for x, y, h, r in ((-L / 2 + 20, 8, 16, 7), (-4, 12, 11, 6), (L / 2 - 26, 9, 19, 7)):
        with m.at(x, y, 36):
            m.lathe("clay", [(r * .5, 0), (r, h * .4), (r * .9, h * .6), (r * .45, h * .85), (r * .6, h)], 10)
    m.board("paper", 14, -18, 36, 32, -6, 37.5, "nsewt", 32)
    return m


def wheel(r=17):
    """Iron wheel of the sluice on a short axle, with the stone it is set in. Wall at y = 0, out along +y, axle at the origin."""
    m = use(Mesh(), "iron", "cut")
    block(m, "cut", -25, 0, -27, 25, 5, 27, "nsewtb")
    m.tube("iron", [(0, 4, 0), (0, 19, 0)], 2.6, 8, 1, 40, caps="iron")
    ring = [(r * math.cos(a), 16, r * math.sin(a)) for a in np.linspace(0, math.tau, 17)]
    m.tube("iron", ring, 1.9, 6, 1, 40)
    for i in range(5):
        a = i * math.tau / 5
        m.tube("iron", [(0, 16, 0), (r * math.cos(a), 16, r * math.sin(a))], 1.3, 5, 1, 40)
    return m


def boulder(L=120, seed=0, sides=11, rings=7):
    """Boulder that fell from the cliff and was rounded by the sand. Foot at z = 0, a little sunk in."""
    m, q = use(Mesh(), "rock"), random.Random(seed)
    B = [(q.uniform(0, 6.28), q.uniform(.5, 2.4), q.uniform(.12, .26)) for _ in range(5)]
    lean, dirn, tall = q.uniform(.15, .4), q.uniform(0, 6.28), q.uniform(.85, 1.35)
    rows = []
    for t in np.linspace(.42, math.pi * .62, rings):
        row = []
        for a in np.arange(sides) * math.tau / sides:
            k = 1 + sum(c * math.cos(a - p) * math.sin(t * f) for p, f, c in B)
            flat = min(1, .72 / max(.05, abs(math.cos(a)), abs(math.sin(a))) + .22)          # broken along two directions, not a ball
            r = L / 2 * k * flat * math.sin(t) ** .7
            row.append((r * math.cos(a), r * .8 * math.sin(a), max(0, L * .33 * tall * (math.cos(t) * (1 + .3 * (k - 1)) + .36) * (1 + lean * math.cos(a - dirn) * math.sin(t)))))
        rows.append(row)
    m.grid("rock", rows[::-1], [i * 2 / sides for i in range(sides + 1)], np.linspace(1, .2, rings))
    m.fan("rock", rows[0], (0, 0, 1))
    return m


BLOCKS = {0: ((-44, -24, 0, 76, 44, 36, 4), (38, -20, 0, 52, 40, 34, -12), (-20, -16, 36, 66, 38, 32, 9)), 1: ((-30, -20, 0, 60, 42, 40, -7), (34, 8, 0, 40, 56, 28, 24)), 2: ((-60, -18, 0, 58, 40, 34, 3), (0, -22, 0, 60, 42, 36, -4), (62, -16, 0, 50, 38, 30, 10), (-34, -18, 34, 62, 38, 33, -6), (28, -20, 36, 54, 40, 30, 7))}


def blocks(k=0):
    """Fallen building blocks, the cover of this town. BLOCKS gives (x, y, z, length, depth, height, turn) of each, for the solid shapes too."""
    m = use(Mesh(), "cut")
    for x, y, z, a, d, h, t in BLOCKS[k]:
        with m.at(x, y, z, t):
            c = 2.5                                                                      # worn edges
            rows = [[(-a / 2 + i, -d / 2 + i, zz), (a / 2 - i, -d / 2 + i, zz), (a / 2 - i, d / 2 - i, zz), (-a / 2 + i, d / 2 - i, zz)] for i, zz in ((0, 0), (0, h - c), (c, h))]
            for lo, hi in zip(rows, rows[1:]):
                for i in range(4):
                    j = (i + 1) % 4
                    nn = np.cross(np.subtract(lo[j], lo[i]), np.subtract(hi[i], lo[i]))
                    nn = nn / np.linalg.norm(nn)
                    u = [0, a, a + d, 2 * a + d][i]
                    e = [a, d, a, d][i]
                    m.strip("cut", [(p, nn, q / 128 + z * .01 + x * .013, -(p[2] + z) / 128) for p, q in ((lo[i], u), (lo[j], u + e), (hi[i], u), (hi[j], u + e))])
            m.strip("cut", [(p, (0, 0, 1), p[0] / 128 + .3, p[1] / 128) for p in (rows[2][0], rows[2][1], rows[2][3], rows[2][2])])
    return m
