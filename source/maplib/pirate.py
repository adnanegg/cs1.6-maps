"""pirate.py: rigging and gear of a robbers' harbour: sails, yards, shrouds, ropes, nets, hammocks, guns, painted boards. Pictures are photographs (Poly Haven) with holes and letters added."""
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import assets as A
import photo as F_
from medina import bar, face, grain
from mdl import Mesh


def clear(im):
    """Pure blue becomes a hole."""
    a = np.array(im.convert("RGBA"))
    a[(a[..., 2] > 200) & (a[..., 0] < 60) & (a[..., 1] < 60), 3] = 0
    return Image.fromarray(a)


@lru_cache(None)
def pic(name):
    if name == "sail":
        return F_.dyed("rough_linen", (190, 174, 142), 128, 128, contrast=1.6)
    if name == "torn":                                                           # sail with ragged lower edge and holes; blue is clear
        im = F_.dyed("rough_linen", (176, 158, 126), 256, 256, contrast=1.6)
        a = np.array(im).astype(float)
        y = np.arange(256)[:, None] / 256
        a *= (1.06 - .22 * y)[..., None]
        for x in range(0, 256, 43):
            a[:, x:x + 2] *= .72
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
        d, r = ImageDraw.Draw(im), random.Random(4)
        edge = [(0, 256)] + [(x, 256 - abs(r.gauss(0, 26)) - (26 if x % 3 else 0)) for x in range(0, 257, 8)] + [(256, 256)]
        d.polygon(edge, fill=(0, 0, 255))
        for _ in range(7):
            x, y, k = r.randint(20, 236), r.randint(60, 220), r.randint(6, 20)
            d.polygon([(x + k * math.cos(t) * r.uniform(.4, 1), y + k * 1.7 * math.sin(t) * r.uniform(.4, 1)) for t in np.linspace(0, 6, 9)], fill=(0, 0, 255))
        return clear(im)
    if name == "net":
        im = Image.new("RGB", (128, 128), (0, 0, 255))
        d = ImageDraw.Draw(im)
        for k in range(-128, 257, 16):
            d.line((k, 0, k + 128, 128), fill=(120, 98, 66), width=2), d.line((k + 128, 0, k, 128), fill=(98, 80, 54), width=2)
        return clear(im)
    if name == "rope":
        im = F_.dyed("rough_linen", (138, 112, 74), 32, 32, contrast=1.5)
        d = ImageDraw.Draw(im)
        for k in range(-32, 64, 8):
            d.line((k, 32, k + 32, 0), fill=(92, 72, 46), width=2)
        return im
    if name == "iron":
        return F_.dyed("rusty_metal_02", (62, 60, 60), 64, 64, keep=.2, contrast=.7)
    if name == "wood":
        return F_.surface("weathered_brown_planks", 128, 128, .95, part=(0, 0, .5, .5))
    if name == "dark":
        return F_.surface("weathered_brown_planks", 64, 64, .55, part=(0, 0, .25, .25))
    if name == "tar":
        return F_.surface("weathered_brown_planks", 64, 64, .36, part=(0, 0, .25, .25))
    if name == "board":
        return F_.surface("old_planks_02", 128, 128, 1.1, turn=1)
    if name == "red":
        return F_.dyed("rough_linen", (128, 46, 36), 64, 64, contrast=1.6)
    if name == "blue":
        return F_.dyed("rough_linen", (62, 86, 104), 64, 64, contrast=1.6)
    raise KeyError(name)


def use(m, *names):
    for n in names:
        m.skin(n, pic(n))
    return names[0]


def yard(L=420, sail="furled", drop=230, seed=1, lite=False):
    """Spar across a mast, its middle at the origin, along x. sail: furled, torn or None."""
    m, r = Mesh(), random.Random(seed)
    use(m, "wood", "sail", "rope")
    m.tube("wood", [(-L / 2, 0, 0), (-L / 4, 0, 0), (0, 0, 0), (L / 4, 0, 0), (L / 2, 0, 0)], [4, 7, 9, 7, 4], 4 if lite else 7, 1, 90, "wood")
    n = 6 if lite else 11
    if sail == "furled":
        xs = np.linspace(-L * .44, L * .44, n)
        m.tube("sail", [(x, 11 + r.uniform(-1.5, 1.5), -11 - 5 * math.cos(3.1 * x / L) * (i % 2)) for i, x in enumerate(xs)], [4] + [12 + 3 * (i % 2) + r.uniform(-1, 1) for i in range(n - 2)] + [4], 8, 2, 90, "sail")
        for x in () if lite else xs[1:-1:2]:
            m.tube("rope", [(x, -8, 4), (x, 6, 9), (x, 25, -8), (x, 12, -28), (x, -8, -10), (x, -8, 4)], 1.5, 3)
    elif sail == "torn":
        m.skin("torn", pic("torn"))
        cols, rows = (6, 4) if lite else (9, 6)
        P = [[(L * (.42 - .84 * i / (cols - 1)), 9 + 46 * math.sin(math.pi * i / (cols - 1)) ** .7 * math.sin(math.pi * min(1, .15 + j / rows)) , -4 - drop * j / (rows - 1)) for i in range(cols)] for j in range(rows)]
        m.grid("torn", P, np.linspace(0, 1, cols), np.linspace(0, 1, rows), closed=False, both=True)
    return m


def rope(L, drop=0.0, sag=0.0, r=1.6, n=10):
    """Rope from the origin along x; it ends `drop` lower and hangs through by `sag`."""
    m = Mesh()
    use(m, "rope")
    m.tube("rope", [(L * t, 0, -drop * t - 4 * sag * t * (1 - t)) for t in np.linspace(0, 1, n)], r, 5, 1, 24)
    return m


def shroud(h=300, wide=110, lean=70, top=22):
    """Ratlines: ropes from the ship's side (origin, along x) up to the mast (towards +y)."""
    m = Mesh()
    use(m, "rope")
    for i in range(4):
        t = i / 3 - .5
        m.tube("rope", [(wide * t, 0, 0), (top * t, lean, h)], 1.6, 4, 1, 24)
    for z in range(16, int(h) - 10, 18):
        k = z / h
        w = (wide + (top - wide) * k) / 2
        m.tube("rope", [(-w, lean * k, z), (w, lean * k, z)], 1, 3, 1, 24)
    return m


def netting(L=140, h=110, seed=1, posts=True, far=False):
    """Fishing net hung up to dry between two posts, along x."""
    m, r = Mesh(), random.Random(seed)
    use(m, "net", "wood", "rope")
    if posts:
        for s in (-1, 1):
            m.tube("wood", [(s * L / 2, 0, -10), (s * L / 2, 0, h + 12)], [4, 3], 3 if far else 6, 1, 80, "wood")
    n = 3 if far else 7
    P = [[(L * (.49 - .98 * i / (n - 1)), (6 if j == 1 else 14 * j / 3) * r.uniform(.3, 1), h - (12 * math.sin(math.pi * i / (n - 1))) - (h - 16) * j / 3) for i in range(n)] for j in range(4)]
    m.grid("net", P, np.linspace(0, L / 60, n), np.linspace(0, h / 60, 4), closed=False, both=True)
    if not far:
        m.tube("rope", P[0], 1.4, 4, 1, 24)
    return m


def spar(L, r=5):
    m = Mesh()
    use(m, "wood")
    m.tube("wood", [(0, 0, 0), (L, 0, 0)], r, 6, 1, 60, "wood")
    return m


def pole(h, r=6):
    m = Mesh()
    use(m, "wood")
    m.tube("wood", [(0, 0, 0), (0, 0, h)], r, 6, 1, 60, "wood")
    return m


def hammock(L=150, col="sail", h=64, posts=True):
    """Hammock along x between two hooks at height h; it hangs down to a third of that."""
    m = Mesh()
    use(m, col, "rope", "wood")
    n = 9
    rows = []
    for j in range(5):
        v = j / 4 * 2 - 1
        rows.append([((L * .36) * (2 * i / (n - 1) - 1), v * 22 * math.sin(math.pi * (.12 + .76 * i / (n - 1))), h * .42 + 24 * (2 * i / (n - 1) - 1) ** 2 + 9 * v * v) for i in range(n)])
    m.grid(col, rows, np.linspace(0, 2, n), np.linspace(0, 1, 5), closed=False, both=True)
    for s in (-1, 1):
        for v in (-1, 0, 1):
            m.tube("rope", [(s * L * .36, v * 9, h * .42 + 24 + 9 * v * v), (s * L / 2, 0, h)], .9, 3, 1, 24)
        if posts:                                                           # it hangs from something: a post with a strut and a foot
            m.tube("wood", [(s * (L / 2 + 4), 0, 0), (s * (L / 2 + 4), 0, h + 14)], 4, 6, 1, 40)
            m.tube("wood", [(s * (L / 2 + 34), 0, 1), (s * (L / 2 + 5), 0, h * .7)], 2.6, 5, 1, 40)
            m.tube("wood", [(s * (L / 2 + 4), -22, 2), (s * (L / 2 + 4), 22, 2)], 3, 5, 1, 40)
    return m


def cannon(n=8):
    """Ship's gun on its truck, muzzle to +x; about 120 long."""
    m = Mesh()
    use(m, "iron", "wood", "dark")
    prof = [(-46, 3), (-44, 7), (-40, 6), (-38, 13), (-30, 14), (-29, 15.5), (-25, 15.5), (-24, 13.5), (0, 12), (1, 13), (4, 13), (5, 11.4), (52, 9), (54, 11.5), (60, 12), (61, 7)]
    m.tube("iron", [(x, 0, 38 + x * .05) for x, _ in prof], [r for _, r in prof], n, 1, 60, "dark")
    m.tube("iron", [(2, -21, 37), (2, 21, 37)], 4, 5, 1, 60, "iron")
    for s in (-1, 1):
        y0, y1 = (15, 21) if s > 0 else (-21, -15)
        for x0, x1, h in ((-46, -28, 22), (-28, -12, 28), (-12, 16, 36)):
            bar(m, "wood", x0, y0, 9, x1, y1, h, "nsewtb")
        for x in (-34, 6):
            m.tube("dark", [(x, s * 21, 9), (x, s * 28, 9)], 9, n, 1, 40, "wood")
    bar(m, "wood", -42, -15, 9, -30, 15, 15), bar(m, "wood", 2, -15, 9, 12, 15, 15)
    return m


def coil(r=18, n=4):
    m = Mesh()
    use(m, "rope")
    P = []
    for i in range(n * 7 + 1):
        t = i / 7 * math.tau
        P.append((math.cos(t) * (r - (i // 7) * .8), math.sin(t) * (r - (i // 7) * .8), 2 + i * .6))
    m.tube("rope", P, 2.4, 3, 1, 24)
    return m


def cargonet(w=92, h=80):
    """Net around a load, with the rope that carries it; the middle of the bottom at the origin."""
    m = Mesh()
    use(m, "net", "rope")
    k = w / 2 + 3
    ring = lambda a, z: [(-a, -a, z), (a, -a, z), (a, a, z), (-a, a, z)]  # noqa: E731
    m.grid("net", [ring(k * .9, -3), ring(k, 14), ring(k, h * .8), ring(k * .55, h + 12), ring(2, h + 34)], np.linspace(0, 6, 5), np.linspace(0, 3, 5), both=True)
    return m


FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"


def board(name, letter="", arrow=0):
    """Name painted on a ship's plank. arrow as in soviet.plate: 1 to the reader's right, -1 left, 2 straight on."""
    from PIL import ImageFont
    W, H = 512, 112
    im = F_.surface("old_planks_02", W, W, .95, (1.05, 1, .9), turn=1).crop((0, 60, W, 60 + H))
    ink = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(ink)
    x0, x1 = 24, W - 24
    if arrow:
        c = x1 - 34 if arrow != -1 else x0 + 34
        p = [(-34, -8), (6, -8), (6, -26), (36, 0), (6, 26), (6, 8), (-34, 8)]
        p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
        d.polygon([(c + a, H / 2 + b) for a, b in p], fill=255)
        x0, x1 = (x0, x1 - 84) if arrow != -1 else (x0 + 84, x1)
    t = f"{letter}  {name}" if letter else name
    s = 58
    while d.textlength(t, font=ImageFont.truetype(FONT, s)) > x1 - x0:
        s -= 2
    d.text(((x0 + x1) / 2, H / 2), t, font=ImageFont.truetype(FONT, s), fill=255, anchor="mm")
    r = np.random.default_rng(len(name) + arrow)
    n = Image.fromarray((r.random((H // 4, W // 4)) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
    a = np.array(ink) / 255 * (.72 + .28 * (np.array(n) > 90))
    im = np.array(im).astype(float)
    im = im * (1 - a[..., None]) + np.array((226, 218, 196.)) * a[..., None]
    return Image.fromarray(im.clip(0, 255).astype(np.uint8)).resize((256, 56), Image.LANCZOS)


def boards(rows, wide=92):
    m = Mesh()
    use(m, "dark")
    h = wide * 56 / 256
    for i, (_, name, letter, arrow) in enumerate(rows):
        z = (len(rows) / 2 - i - 1) * (h + 3)
        face(m, m.skin(f"plank{i}", board(name, letter, arrow)), -wide / 2, z, wide / 2, z + h, 3)
        bar(m, "dark", -wide / 2, 0, z, wide / 2, 2.8, z + h, "ewtb")
    return m


def sea(rgb=(38, 92, 96)):
    """Calm water, repeats without a seam."""
    n, t = 256, np.arange(256) / 256 * math.tau
    x, y = np.meshgrid(t, t)
    r = random.Random(8)
    q = sum(math.sqrt(1 / k) * np.sin(r.randint(-k, k) * x + r.choice((1, 2)) * r.randint(1, 1 + k) * y + r.uniform(0, 6)) for k in (2, 3, 4, 5, 7, 9, 12, 16) for _ in range(3))
    q = q / np.abs(q).max()
    c = np.array(rgb, float) + np.clip(q, 0, 1)[..., None] * np.array((26, 44, 42.)) + (np.clip(1 - np.abs(q - .1) * 10, 0, 1) ** 2)[..., None] * np.array((22, 36, 36.))
    return Image.fromarray(c.clip(0, 255).astype(np.uint8))


def ladder(h, wide=40, lite=False):
    """Wooden ladder, its face towards +y, foot at the origin."""
    m = Mesh()
    use(m, "tar")
    for u in (-wide / 2, wide / 2 - 4):
        m.board("tar", u, 1, 0, u + 4, 5, h, "ns" if lite else "nsewt", 64)
    for z in range(10, int(h), 16):
        m.board("tar", -wide / 2 + 4, 1, z, wide / 2 - 4, 4, z + 3, "ns" if lite else "nstb", 64)
    return m


def table(L=96, D=48, H=36):
    """Table of ship's planks on two trestles."""
    m = Mesh()
    use(m, "tar")
    m.board("tar", -L / 2, -D / 2, H - 4, L / 2, D / 2, H, "nsewtb", 64)
    for s in (-1, 1):
        x = s * L * .36
        m.board("tar", x - 3, -D * .4, H - 9, x + 3, D * .4, H - 4, "nsewb", 64)
        for y in (-D * .34, D * .34 - 5):
            m.board("tar", x - 3, y, 0, x + 3, y + 5, H - 9, "nsew", 64)
    m.board("tar", -L * .36, -2, 9, L * .36, 2, 14, "nstb", 64)
    return m


def stool():
    m = Mesh()
    use(m, "tar")
    m.lathe("tar", [(11, 21), (11, 25), (0, 25)], 8)
    for a in range(3):
        c, s = math.cos(a * 2.1), math.sin(a * 2.1)
        m.tube("tar", [(c * 10, s * 10, 0), (c * 5, s * 5, 22)], 1.8, 4, 1, 40)
    return m
