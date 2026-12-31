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


# ------------------------------------------------------------ finished buildings of the 1960s (finish.py): cast concrete, steel windows, a slab over every entrance
def bay(state="lived", seed=1, w=64, h=72):
    """What one sees in a steel window. lived: the curtains stayed; taped: a cross of tape before a blast; gone: the glass is out"""
    r = random.Random(seed)
    im = Image.new("RGB", (96, 96), (24, 27, 31))
    d = ImageDraw.Draw(im)
    if state != "gone":
        d.polygon([(0, 74), (74, 0), (96, 0), (96, 22), (22, 96), (0, 96)], fill=(44, 53, 60))
    if state == "lived":
        rgb = ((176, 166, 140), (150, 96, 78), (112, 132, 128))[seed % 3]
        for q in (0, 1):
            for i in range(11):
                x, g = i * 2.4, r.randint(-14, 10) - i % 3 * 16
                x0, x1 = (x, x * 1.25) if q == 0 else (95 - x, 95 - x * 1.25)
                d.line((x0, 0, x1, 96), fill=tuple(max(0, v + g) for v in rgb), width=3)
    if state == "gone":
        for x, y in ((0, 0), (48, 0), (0, 32), (48, 32)):
            if r.random() < .55:
                a = r.choice(((x, y), (x + 48, y), (x, y + 32)))
                d.polygon([a, (x + r.randint(12, 34), y + r.randint(8, 24)), (x + (48 if a[0] == x else 0), a[1])], fill=(92, 104, 108))
    if state == "taped":
        for x in (0, 48):
            d.line((x + 3, 34, x + 45, 92), fill=(188, 170, 126), width=3), d.line((x + 45, 34, x + 3, 92), fill=(188, 170, 126), width=3)
    f = (150, 150, 142)
    for x in (0, 45, 91):
        d.rectangle((x, 0, x + 4, 96), fill=f), d.line((x + 5, 0, x + 5, 96), fill=(16, 18, 20))
    for y in (0, 29, 91):
        d.rectangle((0, y, 96, y + 4), fill=f), d.line((0, y + 5, 96, y + 5), fill=(16, 18, 20))
    return im


def screen():
    """Perforated steel sheet the council bolts over the windows of an empty house"""
    im = F_.dyed("rusty_painted_metal", (126, 132, 134), 128, 128, keep=.15, contrast=.5).convert("RGB")
    d = ImageDraw.Draw(im)
    for i in range(7, 124, 7):
        for j in range(9, 122, 7):
            d.rectangle((i, j, i + 2, j + 2), fill=(52, 56, 58))
    for x in (0, 62, 125):
        d.rectangle((x, 0, x + 2, 128), fill=(152, 158, 158))
    for x in (4, 120):
        for y in (4, 62, 120):
            d.rectangle((x, y, x + 3, y + 3), fill=(74, 72, 68))
    return im


def surround(m, st, w, h, wide=6, out=4, sill=True):
    import finish
    s = m.skin("cast", st.stone)
    for q in (-1, 1):
        x0, x1 = sorted((q * w / 2, q * (w / 2 + wide)))
        finish.block(m, s, finish.rect(x0, 0, x1, h), out, 1.3, seed=q)
    finish.block(m, s, finish.rect(-w / 2 - wide, h, w / 2 + wide, h + wide + 2), out + 1, 1.4)
    if sill:
        finish.block(m, s, finish.rect(-w / 2 - wide - 3, -6, w / 2 + wide + 3, 0), out + 5, 1.5)
    return s


def flatwindow(st, state="lived", seed=1, w=64, h=72):
    m = Mesh()
    surround(m, st, w, h)
    if state == "screen":
        k = m.skin("screen", screen())
        M.bar(m, k, -w / 2 - 2, 1, -1, w / 2 + 2, 5.4, h + 2, "newtb", 128)
        m.quad(k, (w / 2 + 2, 5.5, -1), (-w / 2 - 2, 5.5, -1), (-w / 2 - 2, 5.5, h + 2), (w / 2 + 2, 5.5, h + 2), (0, 0, 1, 1))
        return m
    m.quad(m.skin(f"bay_{'gone' if state == 'boards' else state}{seed}", bay("gone" if state == "boards" else state, seed)), (w / 2, .7, 0), (-w / 2, .7, 0), (-w / 2, .7, h), (w / 2, .7, h), (0, 0, 1, 1))
    if state == "boards":                                                        # floor boards from inside, laid tight, on two battens
        k = m.skin("sealboard", F_.dyed("weathered_brown_planks", (146, 122, 92), 64, 64, keep=.3))
        r, z = random.Random(seed), 0
        for i in range(5):
            t = h / 5
            m.quad(k, (w / 2 + 3, 3 + i % 2, z + .7), (-w / 2 - 3, 3 + i % 2, z + .7), (-w / 2 - 3, 3 + i % 2, z + t - .7), (w / 2 + 3, 3 + i % 2, z + t - .7), (r.random(), .2 * i, 1 + r.random(), .2 * i + .2))
            z += t
        for x in (-w / 3.2, w / 3.2):
            M.bar(m, k, x - 3, 4, 2, x + 3, 6.5, h - 2, "newt", 64)
    return m


def balcony(st, rgb, state="lived", seed=1, w=112, D=36, H=38):
    """A slab with a front of coloured sheet between steel posts, and the glass door behind it. 0 is the floor of the flat."""
    import finish
    m = Mesh()
    s = surround(m, st, 52, 104, sill=False)
    m.quad(m.skin(f"bay_{state}{seed}", bay(state, seed)), (26, .7, 0), (-26, .7, 0), (-26, .7, 104), (26, .7, 104), (0, 0, 1, 1))
    finish.block(m, s, finish.rect(-w / 2, -9, w / 2, 0), D, 1.5)
    m.quad(s, (w / 2, D, -9.4), (w / 2, 0, -9.4), (-w / 2, 0, -9.4), (-w / 2, D, -9.4), (0, 0, .5, 1.8), n=(0, 0, -1))
    k, e = m.skin("sheet%d" % rgb[0], F_.dyed("rusty_painted_metal", rgb, 128, 64, keep=.2, contrast=.6)), m.skin("railsteel", F_.dyed("rusty_painted_metal", (74, 76, 76), 32, 32, keep=.2, contrast=.6))
    y = D - 3
    m.quad(k, (w / 2 - 3, y, 4), (3 - w / 2, y, 4), (3 - w / 2, y, H - 5), (w / 2 - 3, y, H - 5), (0, 0, 1, 1), both=True)
    for q in (-1, 1):
        x = q * (w / 2 - 3)
        m.quad(k, (x, 0, 4), (x, y, 4), (x, y, H - 5), (x, 0, H - 5), (0, 0, .4, 1), both=True)
        M.bar(m, e, x - 1.5, y - 1.5, 0, x + 1.5, y + 1.5, H, "new", 32), M.bar(m, e, x - 1.5, 0, H - 3, x + 1.5, y, H, "ewtb", 32)
    M.bar(m, e, -w / 2 + 2, y - 1.5, H - 3, w / 2 - 2, y + 1.5, H, "nstb", 32)
    return m


def castframe(st, w, h, level=1, deep=10, canopy=0, wide=11, out=5, outdoors=True, pic=None, sill=False):
    """Cast concrete round an opening, square as such houses are, with a chamfer; canopy: a slab that keeps the rain off whoever looks for the key."""
    import finish
    m = Mesh()
    s = m.skin("cast" if pic is None else "steelangle", pic or st.stone)
    a = w / 2 - 2
    for q in (-1, 1):
        x0, x1 = sorted((q * a, q * (a + wide)))
        finish.block(m, s, finish.rect(x0, 0, x1, h - 2), out, 1.8, seed=q)
    finish.block(m, s, finish.rect(-a - wide, h - 2, a + wide, h + 11), out + 1.5, 1.8)
    finish.reveal(m, s, [(a, 0), (a, h - 2), (-a, h - 2), (-a, 0)], -deep, out)
    if sill:
        finish.block(m, s, finish.rect(-a - wide - 2, -7, a + wide + 2, 0), out + 4, 1.5)
    elif level:
        finish.threshold(m, s, w, deep)
    if canopy:
        W = w / 2 + 24
        finish.block(m, s, finish.rect(-W, h + 13, W, h + 22), canopy, 1.6)
        m.quad(s, (W, canopy, h + 12.6), (W, 0, h + 12.6), (-W, 0, h + 12.6), (-W, canopy, h + 12.6), (0, 0, canopy / 64, W / 32), n=(0, 0, -1))
        for q in (-1, 1):                                                        # brackets of the same cast
            x = q * (a + wide / 2)
            M.bar(m, s, x - 3.5, 0, h + 4, x + 3.5, canopy * .6, h + 13, "newb", 64)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (min(30, h / 2), h - min(34, h / 3))]
    if not outdoors:
        m.sun = .34
    return m


def blockdoor(st, rgb, boxes=8):
    """Entrance of a staircase with eight flats: a painted door with wired glass, a slab above it, a step, and the letter boxes beside it. A bar and a padlock keep it shut."""
    import finish
    w, h = 58, 102
    m = castframe(st, w, h, level=0, deep=0, canopy=34)
    im = F_.dyed("rusty_painted_metal", rgb, 128, 256, keep=.12, contrast=.5).convert("RGB")
    d = ImageDraw.Draw(im)
    dark, light = tuple(int(v * .62) for v in rgb), tuple(min(255, int(v * 1.2)) for v in rgb)
    for x0, y0, x1, y1 in ((14, 150, 114, 236),):
        d.rectangle((x0, y0, x1, y1), outline=dark, width=3), d.line((x0, y1 + 1, x1, y1 + 1), fill=light, width=2)
    d.rectangle((18, 24, 110, 128), fill=(58, 68, 72)), d.polygon([(18, 104), (96, 24), (110, 24), (110, 50), (40, 128), (18, 128)], fill=(82, 94, 98))
    for i in range(18, 111, 8):
        d.line((i, 24, i, 128), fill=(44, 52, 56))
    for j in range(24, 129, 8):
        d.line((18, j, 110, j), fill=(44, 52, 56))
    d.rectangle((16, 22, 112, 130), outline=dark, width=3)
    m.quad(m.skin("blockdoor%d" % rgb[0], im), (w / 2, 1.2, 0), (-w / 2, 1.2, 0), (-w / 2, 1.2, h), (w / 2, 1.2, h), (0, 0, 1, 1))
    e = m.skin("railsteel", F_.dyed("rusty_painted_metal", (74, 76, 76), 32, 32, keep=.2, contrast=.6))
    M.bar(m, e, -w / 2 + 2, 1.2, 46, w / 2 - 2, 3.6, 50, "ntb", 32), M.bar(m, e, w / 2 - 14, 3, 40, w / 2 - 7, 6, 48, "newtb", 16)
    W, s = w / 2 + 16, "cast"
    m.quad(s, (W, 20, 8), (-W, 20, 8), (-W, 0, 8), (W, 0, 8), (0, 0, W / 32, .3), n=(0, 0, 1))
    m.quad(s, (W, 21, 0), (-W, 21, 0), (-W, 20, 8), (W, 20, 8), (0, .4, W / 32, .52))
    for q in (-1, 1):
        m.quad(s, (q * W, 0, 0), (q * W, 21, 0), (q * W, 20, 8), (q * W, 0, 8), (0, .4, .3, .52), n=(q, 0, 0), both=True)
    if boxes:
        im = F_.dyed("rusty_painted_metal", (132, 128, 116), 64, 64, keep=.15, contrast=.5).convert("RGB")
        d = ImageDraw.Draw(im)
        for i in (0, 1):
            for j in range(4):
                x, y = i * 32, j * 16
                d.rectangle((x + 1, y + 1, x + 30, y + 14), outline=(70, 68, 62)), d.line((x + 7, y + 5, x + 24, y + 5), fill=(30, 30, 30), width=2), d.rectangle((x + 13, y + 9, x + 18, y + 11), fill=(196, 188, 164))
        k, x = m.skin("letterboxes", im), -w / 2 - 32
        M.bar(m, e, x - 17, 0, 44, x + 17, 6, 78, "ewtb", 32)
        m.quad(k, (x + 17, 6, 44), (x - 17, 6, 44), (x - 17, 6, 78), (x + 17, 6, 78), (0, 0, 1, 1))
    m.eyes = [(x, 36, z) for x in (-20, 0, 20) for z in (30, 80)]
    return m
