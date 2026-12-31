"""estate.py: pieces of a housing estate that is being pulled down: steel windows, letters made of what lies about there, barriers, heaps."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw
import photo as F_
import medina as M
import venice as N
from mdl import Mesh
from sitemarks import strokes


def casement(state="pane", w=68, h=72, seed=1):
    """Steel window of the 1960s, three lights. pane: dusty glass, dark: glass gone, nailed: a board of chipping before it, cross: taped before the blast"""
    m, r = Mesh(), random.Random(seed)
    im = Image.new("RGB", (96, 96), (28, 31, 34))
    d = ImageDraw.Draw(im)
    if state in ("pane", "cross"):
        g = F_.dyed("concrete_wall_006", (96, 110, 116), 96, 96, keep=.1, contrast=1.2)
        im.paste(g, (0, 0), Image.linear_gradient("L").resize((96, 96)).point(lambda v: 90 + v // 3))
        if state == "cross":
            for x in (0, 48):
                d.line((x + 4, 4, x + 44, 92), fill=(196, 176, 128), width=3), d.line((x + 44, 4, x + 4, 92), fill=(196, 176, 128), width=3)
    else:
        for x, y in ((0, 0), (48, 0), (0, 32), (48, 32)):
            if r.random() < .6:
                a = r.choice(((x, y), (x + 48, y), (x, y + 32)))
                d.polygon([a, (x + r.randint(12, 34), y + r.randint(8, 24)), (x + (48 if a[0] == x else 0), a[1])], fill=(98, 110, 114))
    for x in (0, 45, 91):
        d.rectangle((x, 0, x + 4, 96), fill=(164, 162, 154))
    for y in (0, 30, 91):
        d.rectangle((0, y, 96, y + 4), fill=(164, 162, 154))
    N.opening(m, m.skin(f"casement_{state}{seed}", im), w, h, "square", 6)
    if state == "nailed":
        k = m.skin("chipboard", F_.dyed("wooden_planks", (158, 128, 88), 64, 64, keep=.15, contrast=.6))
        M.bar(m, k, -w / 2 - 3, 1, -2, w / 2 + 3, 3, h + 2, "ewnt", 64)
    return m


def boardmark(letter="A", w=84, h=92):
    """Letter nailed together from the floor boards of the flats"""
    m, r = Mesh(), random.Random(3)
    k = [m.skin(f"floorboard{i}", F_.dyed("old_wood_floor", c, 32, 128, keep=.3)) for i, c in enumerate(((176, 138, 92), (150, 112, 74)))]
    for n, s in enumerate(strokes(letter, w, h)):
        for (x0, z0), (x1, z1) in zip(s, s[1:]):
            L, e = math.dist((x0, z0), (x1, z1)), 7
            dx, dz = (x1 - x0) / L, (z1 - z0) / L
            x0, z0, x1, z1 = x0 - dx * e, z0 - dz * e, x1 + dx * e, z1 + dz * e
            y = 2 + 2.2 * (n % 3)
            p = [(-x0 - dz * 7.5, y, z0 - dx * 7.5), (-x0 + dz * 7.5, y, z0 + dx * 7.5), (-x1 + dz * 7.5, y, z1 + dx * 7.5), (-x1 - dz * 7.5, y, z1 - dx * 7.5)]
            for q in (p, p[::-1]):
                m.quad(k[n % 2], *q, (0, 0, 1, 1))
    return m


def pipemark(letter="B", w=66, h=92):
    """Letter bent from the copper pipe of the boilers, a brass valve on it"""
    m = Mesh()
    k, v = m.skin("copperpipe", F_.dyed("rusty_painted_metal", (196, 112, 66), 64, 64, keep=.2, contrast=.8)), m.skin("redvalve", F_.dyed("rusty_painted_metal", (172, 42, 32), 32, 32, keep=.3))
    for s in strokes(letter, w, h):
        m.tube(k, [(-x, 7, z) for x, z in s], [4.6] * len(s), 7)
    x = w * .42
    m.tube(v, [(x, 11, h * .3), (x, 20, h * .3)], [1.6, 1.6], 5)
    n = 10
    m.tube(v, [(x + 9 * math.cos(i / n * math.tau), 20, h * .3 + 9 * math.sin(i / n * math.tau)) for i in range(n + 1)], [1.5] * (n + 1), 5)
    return m


def stub(L=60, seed=1):
    """Ends of reinforcing rods that stick out of broken concrete along x, 0 is the edge, they point to +y"""
    m, r = Mesh(), random.Random(seed)
    k = m.skin("rebar", F_.dyed("rusty_metal_02", (120, 74, 48), 32, 32))
    for i in range(max(2, L // 22)):
        x, a, b = -L / 2 + 11 + i * 22 + r.uniform(-4, 4), r.uniform(-9, 9), r.uniform(-14, 6)
        m.tube(k, [(x, 0, 0), (x + a * .4, r.uniform(8, 14), b * .3), (x + a, r.uniform(20, 32), b)], [1] * 3, 4)
    return m


def joists(L=512, seed=1):
    """Broken ends of floor joists along a gutted wall"""
    m, r = Mesh(), random.Random(seed)
    k = m.skin("joist", F_.dyed("weathered_brown_planks", (96, 74, 54), 32, 64, keep=.3))
    for x in np.arange(-L / 2 + 20, L / 2 - 10, 41):
        if r.random() < .75:
            M.bar(m, k, x - 3, 0, 0, x + 3, r.uniform(10, 34), 12, "newtb", 64)
    return m


def skip(rgb=(196, 158, 52), full=True, L=132, D=66, H=46):
    """Builder's skip: sloping ends, ribs, a load of rubble"""
    m = Mesh()
    k, i_ = m.skin("skippaint", F_.dyed("rusty_painted_metal", rgb, 128, 64, keep=.2, contrast=.6)), m.skin("skipload", F_.dyed("rustic_stone_wall", (138, 126, 110), 128, 64, keep=.35))
    a, b = L / 2, L / 2 - 26
    y = D / 2
    P = lambda x, y_, z: (x, y_, z)  # noqa: E731
    out = [[P(b, -y, 0), P(-b, -y, 0), P(-a, -y, H), P(a, -y, H)], [P(-b, y, 0), P(b, y, 0), P(a, y, H), P(-a, y, H)], [P(b, y, 0), P(b, -y, 0), P(a, -y, H), P(a, y, H)], [P(-b, -y, 0), P(-b, y, 0), P(-a, y, H), P(-a, -y, H)]]
    for q in out:
        mid = np.mean(q, axis=0)
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        q = q if n @ (mid - (0, 0, H / 2)) < 0 else q[::-1]
        m.quad(k, *q, (0, 0, 1, 1)), m.quad(k, *q[::-1], (0, 0, 1, 1))
    for s in (-1, 1):                                                             # rim and ribs
        M.bar(m, k, -a - 2, s * y - 2.5, H - 5, a + 2, s * y + 2.5, H, "newtb", 64)
        M.bar(m, k, s * a - 2.5, -y, H - 5, s * a + 2.5, y, H, "newtb", 64)
        for x in (-30, 0, 30):
            M.bar(m, k, x - 2.5, s * y - 3, 2, x + 2.5, s * y + 3, H - 5, "newt", 64)
    z = H - 8 if full else 8
    r = random.Random(4)
    g = [[(x, yy, z + (r.uniform(-3, 10) if full and 0 < i < 5 and 0 < j < 3 else -3)) for j, yy in enumerate(np.linspace(-y + 2, y - 2, 4))] for i, x in enumerate(np.linspace(-a + 5, a - 5, 6))]
    for p, q in zip(g, g[1:]):
        for j in range(3):
            c = (p[j], p[j + 1], q[j + 1], q[j])
            n = np.cross(np.subtract(c[1], c[0]), np.subtract(c[2], c[0]))
            c = c if n[2] < 0 else c[::-1]
            m.quad(i_, *c, (0, 0, .4, .5))
    return m
