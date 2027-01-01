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
    wood, r = m.skin("counterwood", F_.surface("brown_planks_03", 64, 64, 1.15)), random.Random(k)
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
    import finish
    L, D, H = 60, 20, 42
    dark = m.skin("counterdark", F_.surface("brown_planks_03", 64, 64, .8))
    m.board(dark, -L + 4, -D + 4, 0, L - 4, D - 4, 6, "nsew", 64), m.board(dark, -L + 2, -D + 2, 6, L - 2, D - 2, H - 4, "nsew", 64)      # a plinth that stands back, and dark panels
    for turn, half, back in ((0, L, D), (1, D, L)):                            # frames of posts and rails on all sides
        for q in (-1, 1):
            b, t = m, wood
            deg = math.radians((0 if q > 0 else 180) - 90 * turn)
            m.mat = np.array([[math.cos(deg), -math.sin(deg), 0], [math.sin(deg), math.cos(deg), 0], [0, 0, 1.]])
            m.off = m.mat @ np.array((0, back - 2., 0))
            n = 3 if half == L else 1
            for i in range(n + 1):
                x = -half + (2 * half - 7) * i / n
                finish.block(b, t, finish.rect(x, 6, x + 7, H - 4), 2.4, .9, 48, i)
            finish.block(b, t, finish.rect(-half, 6, half, 12), 2.6, .9, 48), finish.block(b, t, finish.rect(-half - 2, H - 6, half + 2, H), 4, 1.2, 48)
    m.mat, m.off = np.eye(3), np.zeros(3)
    m.quad(A_, (-L, -D, H), (L, -D, H), (L, D, H), (-L, D, H), (0, 0, 1, 1), (0, 0, 1))
    return m


def rug(k=0, w=150, h=92):
    """Flat-woven rug with a fringe."""
    from PIL import ImageDraw
    from hanoi import grain
    P = (((142, 62, 44), (214, 178, 124), (64, 74, 88)), ((72, 96, 104), (212, 190, 150), (156, 84, 52)), ((176, 126, 66), (92, 50, 40), (222, 204, 170)))[k]
    im = Image.new("RGB", (128, 80), P[0])
    d = ImageDraw.Draw(im)
    for x in (10, 22, 104, 116):
        d.rectangle((x, 0, x + 3, 80), fill=P[1]), d.rectangle((x + 5, 0, x + 6, 80), fill=P[2])
    for i in range(4):
        y = 10 + i * 20
        for q, c in ((9, P[1]), (6, P[2]), (3, P[0])):
            for x in (48, 64, 80):
                d.polygon([(x - q, y), (x, y - q), (x + q, y), (x, y + q)], fill=c)
    d.rectangle((0, 0, 127, 3), fill=P[2]), d.rectangle((0, 76, 127, 79), fill=P[2])
    m = Mesh()
    f = Image.new("RGBA", (64, 8), (0, 0, 0, 0))
    e = ImageDraw.Draw(f)
    for x in range(0, 64, 3):
        e.line((x, 0, x + x % 2, 7), fill=(222, 206, 172, 255))
    m.quad(m.skin(f"rug{k}", grain(im, "weathered_planks", .15)), (-w / 2, -h / 2, .8), (w / 2, -h / 2, .8), (w / 2, h / 2, .8), (-w / 2, h / 2, .8), (0, 0, 1, 1), (0, 0, 1))
    g = m.skin("fringe", f)
    for q in (-1, 1):
        a, b = q * w / 2, q * (w / 2 + 7)
        m.quad(g, (a, h / 2 * q, .8), (b, h / 2 * q, .6), (b, -h / 2 * q, .6), (a, -h / 2 * q, .8), (0, 0, 1, 1), (0, 0, 1), True)
    return m


def mouth(w, h, rgb=(206, 184, 152), wide=15, out=7, level=1, awning=0, deep=12, photo="plastered_wall_04"):
    """Soft rendered surround of an opening in the rock: a thick hand-made lip that follows the rounded top of the tunnel. awning: depth of a sheet of corrugated iron over it, on timber brackets."""
    m = Mesh()
    k = m.skin("render%d" % rgb[0], F_.dyed(photo, rgb, 128, 128, keep=.3, contrast=.9))
    a = w / 2 - 1
    cx, cz = min(31, w * .26), min(22, h * .2)
    half = [(a, 0), (a, h * .5), (a, h - cz - 3), (a - cx * .3, h - cz * .45), (a - cx, h - 2)]      # a little inside the rounding of the rock, which it covers
    P = np.array(half + [(-x, z) for x, z in half[::-1]], float)
    n = len(P)
    N = []
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]
        N.append(np.array((d[1], -d[0])) / np.linalg.norm(d))                    # away from the opening
    N = np.array(N)
    N[0], N[-1] = (1, 0), (-1, 0)
    r = random.Random(w * 7 + h)
    W = [wide * r.uniform(.86, 1.16) for _ in range(n)]
    prof = [(0, -deep, (-1, 0)), (0, out - 2.5, (-.8, .6)), (.18, out, (-.3, 1)), (.72, out - .5, (.4, 1)), (1, -1, (1, .3))]
    run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    v_ = [0, .15, .2, .32, .42]

    def vert(i, j):
        f, y, (e, g) = prof[j]
        q = P[i] + N[i] * f * W[i]
        nn = np.array((N[i][0] * e, g, N[i][1] * e))
        return (float(q[0]), y, float(max(0, q[1]) if i in (0, n - 1) else q[1])), tuple(nn / np.linalg.norm(nn)), v_[j] * 1.0, float(run[i] / 96)
    for j in range(len(prof) - 1):
        s_ = [vert(i, j + o) for i in range(n) for o in (0, 1)]
        p0, p1, p2 = (np.array(s_[q][0]) for q in (0, 1, 2))
        if np.cross(p1 - p0, p2 - p0) @ np.array(s_[0][1]) < 0:
            s_ = [vert(i, j + o) for i in range(n) for o in (1, 0)]
        m.strip(k, s_)
    if level:
        import finish
        finish.threshold(m, m.skin("sill", F_.dyed("sandstone_cracks", (170, 132, 100), 64, 64, keep=.3)), w, deep)
    if awning:
        t, b = m.skin("awning", F_.surface("corrugated_iron_03", 128, 128, 1.0, (1.06, 1, .94), .6)), m.skin("proplog", F_.dyed("bark_platanus", (150, 116, 84), 64, 128, keep=.3))
        X, z = a + wide + 14, h + 24
        m.quad(t, (X, 0, z), (-X, 0, z), (-X, awning, z - 11), (X, awning, z - 11), (0, 0, X / 32, awning / 64), (0, .2, 1))
        m.quad(t, (X, 0, z - 1), (-X, 0, z - 1), (-X, awning, z - 12), (X, awning, z - 12), (0, 0, X / 32, awning / 64), (0, -.2, -1))
        m.tube(b, [(-X + 2, awning - 5, z - 13), (X - 2, awning - 5, z - 13)], 2.6, 6, 1, 90, caps=b)
        for q in (-1, 1):
            x = q * (X - 9)
            m.tube(b, [(x, 0, z - 4), (x, awning - 3, z - 14)], 2.4, 5, 1, 90), m.tube(b, [(x, 0, z - 34), (x, awning - 8, z - 15)], 2.2, 5, 1, 90)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
    return m


def timberset(w, h, level=1, slabs=0):
    """Where a drive of the mine begins: two thick posts and a cap of round timber, wedged against the rock, with boards behind the cap."""
    m = Mesh()
    k, b = m.skin("proplog", F_.dyed("bark_platanus", (150, 116, 84), 64, 128, keep=.3)), m.skin("lagging", F_.surface("weathered_brown_planks", 64, 64, .8))
    a = w / 2
    for q in (-1, 1):
        m.tube(k, [(q * (a + 3), 3, -3), (q * (a - 1), 3, h - 4)], [8.5, 7], 8, 1, 90)
        m.tube(k, [(q * (a - 2), 4, h - 30), (q * (a - 24), 4, h - 6)], 4, 6, 1, 90)
    m.tube(k, [(-a - 17, 4, h - 1), (a + 17, 4, h - 1)], 8.5, 8, 1, 90, caps=k)
    import finish
    for i, x in enumerate(np.linspace(-a + 2, a - 2, max(3, round(w / 34)))):     # wedges between the cap and the rock
        finish.block(m, b, finish.rect(x - 9, h + 5, x + 9, h + 15 + 2 * (i % 2)), 7, 1.2, 64, i)
    m.eyes = [(x, y, z) for x in (-w / 3, 0, w / 3) for y in (24, -20) for z in (30, h - 34)]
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

