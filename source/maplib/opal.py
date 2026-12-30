"""opal.py: pieces of an opal mining town in the Australian desert: machine-cut sandstone, spoil heaps, shafts, hoists, dugout homes."""
import math
import random

import numpy as np
from PIL import Image, ImageFilter

import assets as A
import photo as F_
from mdl import Mesh


def cut(rgb, seed=1, n=256, pale=(228, 206, 176)):
    """Wall as the tunnelling machine leaves it: sandstone in bands of colour with the round grooves of the cutting head."""
    base = np.array(F_.dyed("sandstone_cracks", rgb, n, n, keep=.35, contrast=.8)).astype(float)
    y, x = np.mgrid[0:n, 0:n].astype(float)
    t = math.tau / n
    wave = 7 * np.sin(x * t + seed) + 4 * np.sin(2 * x * t + 2 * seed)
    band = .5 + .5 * np.sin((y + wave) * t * 3 + seed) * np.sin((y + wave) * t * 2 + 1.3 * seed)
    band = np.clip((band - .55) * 3, 0, 1)[..., None] * .55
    out = base * (1 - band) + np.array(pale, float) * (base.mean(2, keepdims=True) / base.mean()) * band
    groove = np.ones((n, n))
    step = n / 4
    q = random.Random(seed)
    for r in range(4):                                                       # one bite of the machine beside and over the other, never quite in line
        for k in range(4):
            cx, cy, R = (k + .5 * (r % 2) + q.uniform(-.2, .2)) * step, (r + q.uniform(-.16, .16)) * step, step * q.uniform(.7, .98)
            d = np.hypot((x - cx + n / 2) % n - n / 2, (y - cy + n / 2) % n - n / 2) + 1.2 * np.sin(np.arctan2(y - cy, x - cx) * 5 + r)
            g = .5 + .5 * np.cos(d / q.uniform(7, 9.5) * math.tau)
            groove = np.where(d < R, 1 - .075 * g ** 3 + .03 * (1 - g) ** 3 - .06 * np.clip((d - R * .9) / (R * .1), 0, 1), groove)
    out *= groove[..., None]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(1.2, 70, 2))


def flat(m, name, rgb, photo=None, size=64):
    """Skin of one colour with the light and dark of a photograph."""
    return m.skin(name, F_.dyed(photo or "rusty_painted_metal", rgb, size, size, keep=.18, contrast=.8))


def seam(k=0, n=256):
    """A streak of opal in the wall: milky stone with blue, green and a little red fire."""
    r = np.random.default_rng(k + 4)
    y, x = np.mgrid[0:64, 0:n].astype(float)
    f = lambda s: sum(np.sin(x * r.uniform(-1, 1) / s + y * r.uniform(-1, 1) / s * 2 + r.uniform(0, 6)) for _ in range(6)) / 2.4  # noqa: E731
    a, b = f(7), f(5)
    rgb = np.stack([120 + 70 * np.clip(a, 0, 1) + 60 * np.clip(-b - .5, 0, 1), 165 + 45 * b, 190 + 40 * a], -1)
    mid, half = 32 + 9 * np.sin(x / 30 + k) + 4 * np.sin(x / 11), (9 + 6 * np.sin(x / 23 + 2 * k)) * np.clip(np.minimum(x, n - 1 - x) / 40, 0, 1)
    alpha = (np.abs(y - mid + 3 * f(4)) < half) * 255.
    return Image.fromarray(np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8), "RGBA")


def opalseam(k=0, w=120, h=30):
    m = Mesh()
    m.quad(m.skin(f"seam{k}", seam(k)), (-w / 2, .6, 0), (w / 2, .6, 0), (w / 2, .6, h), (-w / 2, .6, h), (1, 0, 0, 1), (0, 1, 0))
    return m


def bulb():
    """Bare lamp on its cable, under the ceiling (z = 0)."""
    m = Mesh()
    k, g = flat(m, "black", (34, 32, 30)), m.skin("bulb", Image.new("RGB", (16, 16), (255, 246, 214)))
    m.tube(k, [(0, 0, 0), (0, 0, -16)], .8, 3), m.tube(k, [(0, 0, -14), (0, 0, -20)], [2.4, 2.8], 6)
    m.tube(g, [(0, 0, -20), (0, 0, -24), (0, 0, -28)], [2, 3.4, 1], 6)
    return m


def prop(wide=128, h=132):
    """Timber frame that holds the roof of a drive; stands across x."""
    m = Mesh()
    k = m.skin("proplog", F_.dyed("bark_platanus", (150, 116, 84), 64, 128, keep=.3))
    for s in (-1, 1):
        m.tube(k, [(s * (wide / 2 - 8), 0, -4), (s * (wide / 2 - 11), 0, h - 9)], [6, 5], 6, 1, 90)
    m.tube(k, [(-wide / 2 + 1, 0, h - 6), (wide / 2 - 1, 0, h - 6)], 6, 6, 1, 90, caps=k)
    return m


def rails(L=128):
    """Narrow track of the mine, along y."""
    m = Mesh()
    s, t = flat(m, "oldrail", (112, 84, 62)), m.skin("proplog", F_.dyed("bark_platanus", (150, 116, 84), 64, 128, keep=.3))
    for y in np.arange(-L / 2 + 16, L / 2, 32):
        m.quad(t, (-20, y - 4, 1.4), (20, y - 4, 1.4), (20, y + 4, 1.4), (-20, y + 4, 1.4), (0, 0, .2, 1), (0, 0, 1))
    for x in (-13, 13):
        for a, b, n in (((x - 1.2, 4), (x + 1.2, 4), (0, 0, 1)), ((x + 1.2, 4), (x + 1.2, 0), (1, 0, 0)), ((x - 1.2, 0), (x - 1.2, 4), (-1, 0, 0))):
            m.quad(s, (a[0], -L / 2, a[1]), (b[0], -L / 2, b[1]), (b[0], L / 2, b[1]), (a[0], L / 2, a[1]), (0, 0, .1, 1), n)
    return m


def minecart():
    m = A.fit("sk_minecart", 700, 44, 66, 44, at=(-22, -33, 0), size=64)
    for k in m.skins:
        m.skins[k] = F_.dyed("rusty_painted_metal", (138, 92, 62), 64, 64, keep=.3)
    return m


def vent(h=52):
    """Breather pipe of a home below, with its little roof."""
    m = Mesh()
    k = flat(m, "ventpaint", (206, 200, 186))
    m.tube(k, [(0, 0, -4), (0, 0, h)], 7, 8, 1, 60), m.tube(k, [(0, 0, h + 5), (0, 0, h + 13)], [13, 1.5], 8), m.tube(k, [(0, 0, h + 5.1), (0, 0, h + 5)], [1, 13], 8)
    for a in (0, 2.1, 4.2):
        m.tube(k, [(6 * math.cos(a), 6 * math.sin(a), h - 2), (8 * math.cos(a), 8 * math.sin(a), h + 6)], .8, 3)
    return m


def winch(span=150, h=112):
    """Two forked posts, a log drum with a crank and the bucket on its rope, over a shaft (along x)."""
    m = Mesh()
    k = m.skin("proplog", F_.dyed("bark_platanus", (150, 116, 84), 64, 128, keep=.3))
    s = flat(m, "oldrail", (112, 84, 62))
    for q in (-1, 1):
        for e in (-1, 1):
            m.tube(k, [(q * span / 2, e * 30, -4), (q * span / 2, -e * 5, h + 12)], [5, 4], 6, 1, 90)
    m.tube(k, [(-span / 2 - 10, 0, h), (span / 2 + 10, 0, h)], 6, 7, 1, 90)
    m.tube(s, [(span / 2 + 10, 0, h), (span / 2 + 18, 0, h), (span / 2 + 18, 0, h - 26), (span / 2 + 32, 0, h - 26)], 1.4, 4)
    r = m.skin("winchrope", F_.dyed("weathered_plank_siding", (170, 146, 104), 32, 32))
    m.tube(r, [(-24, 0, h), (24, 0, h)], 8, 7, 1, 8), m.tube(r, [(0, -7, h), (0, -7, h - 44)], .9, 3)
    m.tube(s, [(0, -7, h - 74), (0, -7, h - 52)], [8, 10], 8), m.tube(s, [(0, -7, h - 73.9), (0, -7, h - 74)], [.5, 8], 8)
    return m


def blower():
    """Truck that sucks the broken stone out of a shaft and drops it on a heap."""
    m = A.join(A.fit("sk_rusttruck", 1500, 112, 250, 110, at=(-56, -125, 0), size=256))
    k, s = flat(m, "drum", (172, 150, 116)), flat(m, "oldrail", (112, 84, 62))
    m.tube(k, [(0, 34, 62), (0, 34, 128)], 40, 10, caps=k), m.tube(k, [(0, 34, 62), (0, 34, 44)], [40, 12], 10)
    m.tube(s, [(0, 34, 128), (0, 34, 150), (0, 60, 166), (0, 120, 166), (0, 170, 150), (0, 186, 110), (0, 186, -20)], 7, 7, 1, 60)
    return m


def clothesline():
    """The turning clothes line that stands in every Australian yard."""
    m = Mesh()
    k, r = flat(m, "ventpaint", (206, 200, 186)), flat(m, "black", (34, 32, 30))
    m.tube(k, [(0, 0, -4), (0, 0, 92)], 2, 6)
    e = [(66 * math.cos(a), 66 * math.sin(a)) for a in np.arange(4) * math.pi / 2]
    for x, y in e:
        m.tube(k, [(0, 0, 78), (x, y, 92)], 1.2, 4)
    for t in (.4, .7, 1):
        for (x0, y0), (x1, y1) in zip(e, e[1:] + e[:1]):
            m.tube(r, [(x0 * t, y0 * t, 78 + 14 * t), (x1 * t, y1 * t, 78 + 14 * t)], .35, 3)
    for j, (c, t0, w) in enumerate((((214, 208, 196), .22, .34), ((92, 120, 150), .62, .24))):
        (x0, y0), (x1, y1) = e[j], e[(j + 1) % 4]
        a, b = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * (t0 + w), y0 + (y1 - y0) * (t0 + w))
        m.quad(m.skin(f"linen{j}", F_._cloth(c, j + 1, 64, 64)), (*a, 46), (*b, 46), (*b, 91), (*a, 91), (0, 0, 1, 1), None, True)
    return m


def grinder():
    """Bench with the wheels on which the stone gets its shine."""
    m = A.fit("wooden_table_02", 160, 92, 44, 36, at=(-46, -22, 0), size=128)
    k, s, c = flat(m, "ventpaint", (120, 136, 128)), flat(m, "black", (52, 50, 48)), flat(m, "wheel", (190, 170, 150))
    m.tube(k, [(-14, 0, 46), (14, 0, 46)], 6.5, 8, caps=k), m.tube(s, [(-30, 0, 46), (30, 0, 46)], 1.2, 5)
    m.tube(k, [(0, 0, 36), (0, 0, 42)], [8, 5], 6)
    for x in (-27, 24):
        m.tube(c, [(x, 0, 46), (x + 4, 0, 46)], 9, 12, caps=c)
    return m


def showcase(k=0):
    """Glass counter with cut stones on cloth."""
    m = Mesh()
    wood, r = m.skin("counterwood", F_.surface("brown_planks_03", 64, 64, .7)), random.Random(k)
    top = F_.dyed("plastered_wall_02", (44, 40, 52), 128, 64, keep=.1)
    px = seam(k + 3).convert("RGB")
    from PIL import ImageDraw
    mask = Image.new("L", (128, 64), 0)
    d = ImageDraw.Draw(mask)
    for i in range(7):
        for j in range(3):
            a, b, q = 12 + i * 17 + r.uniform(-2, 2), 12 + j * 19 + r.uniform(-2, 2), r.uniform(2.5, 5)
            d.ellipse((a - q * 1.3, b - q, a + q * 1.3, b + q), fill=255)
    top.paste(px.crop((60, 0, 188, 64)), (0, 0), mask)
    A_ = m.skin(f"stones{k}", top)
    L, D, H = 60, 20, 42
    for a, b, n in (((-L, -D), (L, -D), (0, -1, 0)), ((L, -D), (L, D), (1, 0, 0)), ((L, D), (-L, D), (0, 1, 0)), ((-L, D), (-L, -D), (-1, 0, 0))):
        m.quad(wood, (*a, 0), (*b, 0), (*b, H), (*a, H), (0, 0, 1, 1), n)
    m.quad(A_, (-L, -D, H), (L, -D, H), (L, D, H), (-L, D, H), (0, 0, 1, 1), (0, 0, 1))
    for s in (-1, 1):
        m.tube(wood, [(-L, s * D, H + 1), (L, s * D, H + 1)], 1.6, 4), m.tube(wood, [(s * L, -D, H + 1), (s * L, D, H + 1)], 1.6, 4)
    return m


FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def painted(rows, w, h, back, ink, wood="weathered_planks"):
    """Hand-painted board. rows: (text, size, y)."""
    from PIL import ImageDraw, ImageFont
    from hanoi import grain
    im = Image.new("RGB", (w * 2, h * 2), back)
    d = ImageDraw.Draw(im)
    for t, s, y in rows:
        while d.textlength(t, font=ImageFont.truetype(FONT, s)) > w * 2 - 30:
            s -= 2
        d.text((w, y), t, font=ImageFont.truetype(FONT, s), fill=ink, anchor="mm")
    return grain(im.resize((w, h), Image.LANCZOS), wood, .5)


def warning():
    """The sign that really stands along the road there."""
    m = Mesh()
    k = m.skin("beware", painted((("BEWARE", 62, 44), ("DEEP SHAFTS", 50, 104), ("DON'T RUN", 34, 160), ("DON'T WALK BACKWARDS", 34, 208)), 256, 128, (222, 186, 60), (30, 26, 22)))
    p = flat(m, "ventpaint", (206, 200, 186))
    for x in (-30, 30):
        m.tube(p, [(x, 0, -6), (x, 0, 84)], 1.6, 5)
    for y, n in ((2, 1), (-2, -1)):
        a, b = (40 * n, -40 * n)
        m.quad(k if n > 0 else p, (a, y, 42), (b, y, 42), (b, y, 82), (a, y, 82), (0, 0, 1, 1), (0, n, 0))
    return m


def signs(rows, wide=84):
    """Thick dark timbers on the wall, lettered by hand. rows: (place, second line, site letter, arrow)."""
    import hanoi as H
    from PIL import ImageDraw, ImageFont
    m = Mesh()
    h = wide * 84 / 256
    for i, (t, low, c, arrow) in enumerate(rows):
        im = Image.new("RGB", (512, 168), (98, 66, 44))
        d, ink = ImageDraw.Draw(im), (228, 206, 160)
        x0, x1 = 22, 490
        x = x1 - 34 if arrow != -1 else x0 + 34
        p = [(-34, -8), (4, -8), (4, -28), (38, 0), (4, 28), (4, 8), (-34, 8)]
        p = [(-a, b) for a, b in p] if arrow == -1 else [(b, -a) for a, b in p] if arrow == 2 else p
        d.polygon([(x + a, 84 + b) for a, b in p], fill=ink)
        x0, x1 = (x0, x1 - 84) if arrow != -1 else (x0 + 84, x1)
        if c:
            q = x0 + 34 if arrow != -1 else x1 - 34
            d.ellipse((q - 36, 48, q + 36, 120), fill=ink), d.text((q, 84), c, font=ImageFont.truetype(FONT, 50), fill=(84, 54, 36), anchor="mm")
            x0, x1 = (x0 + 80, x1) if arrow != -1 else (x0, x1 - 80)
        s = 54
        while d.textlength(low, font=ImageFont.truetype(FONT, s)) > x1 - x0:
            s -= 2
        d.text(((x0 + x1) / 2, 84), low, font=ImageFont.truetype(FONT, s), fill=ink, anchor="mm")
        z = (len(rows) / 2 - i - 1) * (h + 2)
        H.face(m, m.skin("plank" + low[:4].strip() + c + str(arrow), H.grain(im.resize((256, 84), Image.LANCZOS), "weathered_planks", .5)), -wide / 2, z, wide / 2, z + h, 4)
        H.bar(m, m.skin("plankedge", F_.surface("weathered_planks", 32, 32, .6, (1, .8, .62))), -wide / 2, 0, z, wide / 2, 4, z + h, "ewtb")
    return m
