"""silk.py: things of a silk-mill town, each clean (old=False) or after a hundred years (old=True). Units of the game, front towards +y, foot at z = 0."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import assets as A
import medina as M
import photo as F_
import sitemarks as K
from mdl import Mesh

bar = M.bar


def age(im, k=.35, rgb=(92, 74, 48), dim=.72, seed=2):
    """rust and dirt over a picture"""
    im = im.convert("RGB")
    r = F_.dyed("rusty_metal_02", rgb, *im.size, keep=.35, contrast=1.1)
    return F_.blend(Image.fromarray((np.array(im).astype(float) * dim).clip(0, 255).astype(np.uint8)), r, seed, k, .4)


def iron(old, rgb=(52, 62, 58), size=64):
    im = F_.dyed("rusty_painted_metal", rgb, size, size, keep=.1, contrast=.5)
    return age(im, .65, (92, 66, 48)) if old else im


def timber(old, rgb=(122, 84, 52), size=64):
    return F_.dyed("weathered_brown_planks", (96, 88, 74) if old else rgb, size, size, keep=.2)


def tag(old):
    return "old" if old else ""


def powerloom(old=False):
    """A power loom: two cast frames, warp and cloth beam, the woven silk between them. 120 x 60 x 66."""
    m, r = Mesh(), random.Random(4)
    k, d = m.skin("loomiron" + tag(old), iron(old)), m.skin("loomwood" + tag(old), timber(old))
    im = Image.new("RGB", (64, 64), (196, 186, 160) if old else (176, 44, 52))
    g = ImageDraw.Draw(im)
    for x in range(0, 64, 2):
        g.line((x, 0, x, 64), fill=(150, 140, 116) if old else (206, 92, 84) if x % 8 else (232, 190, 120))
    s = m.skin("silk" + tag(old), age(im, .3, (98, 88, 66)) if old else im)
    for x in (-60, 54):
        bar(m, k, x, -28, 0, x + 6, -20, 40, "nsewt"), bar(m, k, x, 20, 0, x + 6, 28, 40, "nsewt"), bar(m, k, x, -28, 34, x + 6, 28, 42, "nsewtb"), bar(m, k, x, -4, 42, x + 6, 4, 66, "nsew")
    bar(m, d, -60, -5, 60, 60, 5, 68, "nsewtb"), bar(m, d, -54, -12, 40, 54, -6, 50, "nst"), bar(m, d, -54, 22, 14, 54, 27, 20, "nstb")
    m.tube(d, [(-54, -20, 30), (54, -20, 30)], [7, 7], 7, 1, 40), m.tube(d, [(-54, 22, 34), (54, 22, 34)], [5, 5], 6, 1, 40)
    if not old:
        m.quad(s, (50, 22, 39), (-50, 22, 39), (-50, -6, 47), (50, -6, 47), (0, 0, 2, 1)), m.quad(s, (-50, -20, 37), (50, -20, 37), (50, -6, 47), (-50, -6, 47), (0, 0, 2, 1))
    else:                                                                       # torn web, hanging
        m.quad(s, (50, 24, 38), (12, 26, 37), (18, 27, 6), (46, 28, 2), (0, 0, 1, 1)), m.quad(s, (12, 26, 37), (50, 24, 38), (46, 28, 2), (18, 27, 6), (0, 0, 1, 1))
    m.tube(k, [(60, 8, 24), (66, 8, 24)], [16, 16], 10, 1, 30, k)
    return m


def column(h=262, old=False):
    m = Mesh()
    k = m.skin("castiron" + tag(old), iron(old, (74, 92, 82)))
    m.tube(k, [(0, 0, 0), (0, 0, 10), (0, 0, 10.1), (0, 0, h - 26), (0, 0, h - 14), (0, 0, h)], [10, 9, 6, 5.4, 11, 11], 8, 1, 60)
    return m


def shaft(L=700, old=False, belts=4, run=None):
    """Line shaft under the ceiling with its pulleys; belts run down to the looms (run: only at these pulleys)"""
    m = Mesh()
    k, b = m.skin("castiron" + tag(old), iron(old, (74, 92, 82))), m.skin("belt", F_.dyed("brown_leather", (74, 54, 38), 32, 32))
    m.tube(k, [(-L / 2, 0, 0), (L / 2, 0, 0)], [2.4, 2.4], 6, 1, 60)
    for i in range(belts):
        x = -L / 2 + L * (i + .5) / belts
        m.tube(k, [(x - 5, 0, 0), (x + 5, 0, 0)], [15, 15], 10, 1, 40, k)
        if i in run if run is not None else not old or i % 3 == 0:
            for s in (-1, 1):
                m.quad(b, (x - 4, s * 15, 0), (x + 4, s * 15, 0), (x + 4, s * 12, -170 if not old else -80), (x - 4, s * 12, -170 if not old else -80), (0, 0, .3, 3)), m.quad(b, (x + 4, s * 15, 0), (x - 4, s * 15, 0), (x - 4, s * 12, -170 if not old else -80), (x + 4, s * 12, -170 if not old else -80), (0, 0, .3, 3))
        bar(m, k, x + 60, -3, 0, x + 66, 3, 32, "nsew")
    return m


def spools(old=False, seed=1):
    """Shelf with silk on bobbins, 112 x 26 x 92"""
    m, r = Mesh(), random.Random(seed)
    d = m.skin("loomwood" + tag(old), timber(old))
    cols = ((168, 48, 48), (206, 160, 70), (64, 96, 132), (92, 122, 84), (206, 192, 160))
    ks = [m.skin(f"thread{i}{tag(old)}", age(F_.dyed("rough_linen", c, 32, 32), .3) if old else F_.dyed("rough_linen", c, 32, 32)) for i, c in enumerate(cols)]
    for x in (-56, 53):
        bar(m, d, x, 0, 0, x + 3, 26, 92, "nsewt")
    bar(m, d, -56, 0, 0, 56, 2, 92, "s")
    for z in (8, 36, 64, 89):
        bar(m, d, -53, 0, z, 53, 26, z + 3, "ntb")
        if z < 89:
            for i in range(7):
                if not old or r.random() < .35:
                    x = -44 + i * 14.6
                    m.tube(ks[r.randrange(5)], [(x, 14, z + 3), (x, 14, z + 21)], [5.6, 4.6], 6, 1, 20, d)
    return m


def broken(shut=None, w=40, h=72, seed=1):
    """A window a hundred years later: dark, a jagged rest of glass, some with boards nailed over it"""
    import venice as N
    m, r = Mesh(), random.Random(seed)
    im = Image.new("RGB", (64, 96), (26, 30, 28))
    g = ImageDraw.Draw(im)
    for i in range(2):
        for j in range(3):
            x, y = i * 32, j * 32
            if r.random() < .75:
                a = r.choice(((x, y), (x + 32, y), (x, y + 32), (x + 32, y + 32)))
                g.polygon([a, (x + r.randint(8, 24), y + r.randint(6, 26)), (x + (32 if a[0] == x else 0), a[1])], fill=(122, 134, 126))
    for x in (0, 31, 61):
        g.rectangle((x, 0, x + 3, 96), fill=(112, 104, 88))
    for y in (0, 31, 63, 93):
        g.rectangle((0, y, 64, y + 3), fill=(112, 104, 88))
    N.opening(m, m.skin(f"shards{seed}", im), w, h, "square", 6)
    if shut:
        d = m.skin("oldboard", timber(True))
        for i in range(3):
            z, t = 12 + i * 22 + r.uniform(-3, 3), r.uniform(-.14, .14)
            x = w / 2 + 6
            m.quad(d, (x, 4, z - x * t), (-x, 4, z + x * t), (-x, 4, z + 11 + x * t), (x, 4, z + 11 - x * t), (0, .3 * i, 2, .3 * i + .3))
    return m


def leaves(size=128, seed=1, rgb=(74, 98, 44)):
    """ivy on a wall, as a picture with holes"""
    r = random.Random(seed)
    im = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    stems = [(r.uniform(.2, .8) * size * 2, size * 2) for _ in range(5)]
    for _ in range(620):
        x0, _ = r.choice(stems)
        t = r.random() ** 1.3
        x = x0 + r.gauss(0, 1) * size * (.12 + .3 * t)
        y = size * 2 * (1 - t) + r.uniform(-6, 6)
        k, s = r.uniform(.6, 1.35), r.uniform(6, 11)
        c = tuple(int(v * k) for v in rgb)
        a = r.uniform(0, 6.3)
        g.polygon([(x + s * q * math.cos(a + b), y + s * q * math.sin(a + b)) for b, q in ((0, 1.2), (.9, .5), (1.7, 1), (2.6, .5), (3.6, .8), (4.5, .5), (5.2, 1))], fill=(*c, 255))
    im = im.resize((size, size), Image.LANCZOS)
    a = np.array(im)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    a[a[..., 3] == 0, :3] = rgb
    return Image.fromarray(a, "RGBA")


def ivy(w=110, h=150, seed=1):
    m = Mesh()
    k = m.skin(f"ivy{seed % 2}", leaves(seed=seed % 2 + 1))
    for y, x0, x1, z1 in ((3, -w / 2, w / 2, h), (7, -w / 2 - 14, w / 4, h * .7)):
        m.quad(k, (x1, y, 0), (x0, y, 0), (x0, y - 1, z1), (x1, y - 1, z1))
    return m


def stones(seed=1, n=9, r_=54):
    """What fell off a wall: cut stones and bricks, lying about"""
    m, r = Mesh(), random.Random(seed)
    k = m.skin("fallstone", F_.dyed("rustic_stone_wall", (126, 118, 104), 64, 64, (0, 0, .3, .3), keep=.3))
    b = m.skin("fallbrick", F_.dyed("brick_wall_006", (132, 88, 70), 64, 64, (0, 0, .2, .2), keep=.4))
    for i in range(n):
        a, q = r.uniform(0, 6.3), r_ * math.sqrt(r.random())
        x, y, s = q * math.cos(a), q * math.sin(a), r.uniform(.7, 1.4) * (1.3 - q / r_ * .6)
        w, d, h, t = 11 * s, 7 * s, 8 * s, r.uniform(0, 3)
        c, e = math.cos(t), math.sin(t)
        p = lambda u, v, z: (x + u * c - v * e, y + u * e + v * c, z)  # noqa: E731, B023
        f = [p(-w, -d, -2), p(w, -d, -2), p(w, d, -2), p(-w, d, -2)]
        o = [p(-w * .9, -d * .9, h), p(w * .9, -d, h + 2), p(w, d * .9, h), p(-w, d, h - 2)]
        s_ = k if r.random() < .65 else b
        for j in range(4):
            m.quad(s_, f[j], f[(j + 1) % 4], o[(j + 1) % 4], o[j])
        m.quad(s_, *o)
    return m


def fountain_jet():
    m = Mesh()
    k = m.skin("castiron", iron(False, (74, 92, 82)))
    m.tube(k, [(0, 0, 0), (0, 0, 14), (0, 0, 60), (0, 0, 66), (0, 0, 72)], [16, 9, 6, 22, 24], 10, 1, 60)
    return m


# ------------------------------------------------------------ marks of the two sites
def bobbinmark(letter="A", h=110, r=34):
    """Mill: a silk bobbin as tall as a child hangs on the wall; the letter is wound on it in red silk"""
    m = Mesh()
    S = 128
    im = F_.dyed("rough_linen", (222, 206, 168), S, S, contrast=.7).convert("RGB")
    a = np.array(im).astype(float) * (1 + .07 * np.sin(np.arange(S) * 1.7))[:, None, None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    g = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(g)
    for s in K.strokes(letter, 62, 92):
        d.line([(S / 2 + x, 110 - y) for x, y in s], fill=255, width=15)
    red = F_.dyed("rough_linen", (168, 30, 34), S, S, contrast=1.2)
    im.paste(red, (0, 0), g)
    k, w = m.skin("bobbin" + letter, im), m.skin("bobbinwood", F_.dyed("weathered_brown_planks", (138, 92, 54), 64, 64, keep=.2))
    n = 10
    P = [[(-r * math.cos(math.pi * i / n), 3 + r * .55 * math.sin(math.pi * i / n), z) for i in range(n + 1)] for z in (12, h / 2, h - 12)]
    m.grid(k, P, np.linspace(1, 0, n + 1), (1, .5, 0), closed=False)
    for z0, z1 in ((0, 12), (h - 12, h)):
        q = [[(-(r + 8) * math.cos(math.pi * i / n), 1 + (r + 8) * .6 * math.sin(math.pi * i / n), z) for i in range(n + 1)] for z in (z0, z1)]
        m.grid(w, q, np.linspace(3, 0, n + 1), (.25, 0), closed=False)
        for z, up in ((z0, -1), (z1, 1)):
            e = [(-(r + 8) * math.cos(math.pi * i / n), 1 + (r + 8) * .6 * math.sin(math.pi * i / n), z) for i in range(n + 1)]
            m.fan(w, e if up < 0 else e[::-1], (0, 0, up))
    return m


def anchormark(letter="B", h=112):
    """Market: the iron ties of the old hall end in a letter, bolted to the bricks, rust running down from it"""
    m = Mesh()
    k = m.skin("tieiron", age(iron(True, (60, 48, 42)), .4, (104, 56, 32)))
    S = 128
    st = Image.new("RGBA", (S, S), (92, 50, 28, 0))
    al = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(al)
    strokes = K.strokes(letter, h * .62, h)
    f = lambda x, z: (S / 2 + x * S / (h * 1.35), S - 14 - z * S / (h * 1.35))  # noqa: E731
    r = random.Random(3)
    for s in strokes:
        for x, z in s:
            u, v = f(x, z)
            for _ in range(3):
                q = u + r.uniform(-4, 4)
                d.line((q, v, q, min(S, v + r.uniform(10, 34))), fill=255, width=2)
        d.line([f(x, z) for x, z in s], fill=255, width=15)
    st.putalpha(al.filter(ImageFilter.GaussianBlur(1)).point(lambda v: 255 if v > 96 else 0))
    w = h * 1.35 / 2
    z0 = -14 * h * 1.35 / S
    m.quad(m.skin("rustrun", st), (w, 1, z0), (-w, 1, z0), (-w, 1, z0 + 2 * w), (w, 1, z0 + 2 * w))
    for s in strokes:
        m.tube(k, [(-x, 6, z) for x, z in s], [5.5] * len(s), 5, 1, 40, k)
    for z in (h * .12, h * .5, h * .88):
        m.tube(k, [(h * .31, 0, z), (h * .31, 14, z)], [6, 6], 6, 1, 20, k)
    return m
