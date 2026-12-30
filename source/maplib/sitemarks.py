"""sitemarks.py: what tells a player that he stands on bombsite A or B. Every one is a thing of its place and is used once; a new map gets two new ones, not these again.
Wall things have their back at y = 0 and look to +y (so x runs to the left for who looks at them); floor things lie on z = 0. streets.Dress.site() puts them up."""
import math, random
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

import photo as F_
from mdl import Mesh
from medina import bar, face, grain

SANS, SERIF = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf")
TAU = math.tau


def glyph(letter, w, h, size, font=SANS, at=(.5, .5)):
    im = Image.new("L", (w, h), 0)
    ImageDraw.Draw(im).text((w * at[0], h * at[1]), letter, font=ImageFont.truetype(font, size), fill=255, anchor="mm")
    return im


def noise(w, h, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((h // cell + 2, w // cell + 2)) * 255
    return np.array(Image.fromarray(a.astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255


def paint(im, mask, rgb, k=1.0):
    """Colour through a mask that keeps the light and shade below it."""
    a, m = np.array(im.convert("RGB")).astype(float), np.array(mask).astype(float)[..., None] / 255 * k
    shade = a.mean(2, keepdims=True) / max(a.mean(), 1)
    return Image.fromarray((a * (1 - m) + np.array(rgb, float) * shade * m).clip(0, 255).astype(np.uint8))


def with_alpha(im, mask):
    im = im.convert("RGBA")
    im.putalpha(mask.point(lambda v: 255 if v > 127 else 0))
    return im


def hung(m, k, wide, tall, y=5, wave=3, n=9, top=0):
    """Cloth that hangs in folds, seen from both sides."""
    rows = [[(wide / 2 - wide * i / (n - 1), y + wave * (.25 + .75 * j / 3) * math.sin(i * 1.9 + j * .5), top - tall * (1 - j / 3)) for i in range(n)] for j in range(4)]
    m.grid(k, rows, np.linspace(0, 1, n), np.linspace(1, 0, 4), closed=False, both=True)


def ball(m, k, x, y, z, r, n=6, squash=1.0):
    with m.at(x, y, z):
        m.lathe(k, [(r * math.cos(a), r * squash * math.sin(a)) for a in (-1.5, -.6, .3, 1.5)], n)


# ------------------------------------------------------------ medina
def dyed_cloth(letter="A", wide=84, tall=104):
    """A cloth fresh from the vats, the letter kept free with paste and dyed over with indigo."""
    W, H = 256, 320
    g = glyph(letter, W, H, 210, SERIF)
    g = Image.fromarray((np.array(g.filter(ImageFilter.GaussianBlur(5))).astype(float) + (noise(W, H, 12, 3) - .5) * 120).clip(0, 255).astype(np.uint8)).point(lambda v: min(255, max(0, (v - 95) * 5)))
    x = np.arange(W)
    base = np.array((206, 146, 44), float) * (.82 + .16 * np.sin(x / 13) + .08 * np.sin(x / 5.3))[None, :, None] * (.85 + .25 * noise(W, H, 40, 5))[..., None]
    im = paint(Image.fromarray(base.clip(0, 255).astype(np.uint8)), g, (38, 46, 104), .92)
    d = ImageDraw.Draw(im)
    for y in (14, 24, H - 44, H - 34):
        d.line((0, y, W, y), fill=(120, 50, 34), width=5)
    a = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(a)
    for i in range(0, W, 9):                                                # fringe
        d.rectangle((i, H - 20, i + 3, H), fill=0)
    m = Mesh()
    hung(m, m.skin("dyed" + letter, with_alpha(im, a).resize((128, 160), Image.LANCZOS)), wide, tall, 7)
    wood = m.skin("rodwood", F_.surface("weathered_planks", 32, 64, .8))
    m.tube(wood, [(-wide / 2 - 8, 7, 0), (wide / 2 + 8, 7, 0)], 1.8, 5)
    for s in (-1, 1):
        m.tube(wood, [(s * (wide / 2 + 3), 0, 3), (s * (wide / 2 + 3), 8, -1)], 1.3, 4)
    return m


def zellij(letter="B", size=136):
    """Inlay in the floor of a court: star tiles round a white field with the letter cut from black ones."""
    S = 768
    im, d0 = Image.new("RGB", (S, S), (226, 216, 190)), None
    d = ImageDraw.Draw(im)
    cols = [(34, 92, 74), (30, 66, 118), (190, 130, 44), (58, 42, 36)]
    star = lambda x, y, r, q, n=8, t=0: [(x + (r if i % 2 == 0 else r * q) * math.cos(t + i * TAU / 2 / n), y + (r if i % 2 == 0 else r * q) * math.sin(t + i * TAU / 2 / n)) for i in range(2 * n)]  # noqa: E731
    p = 96
    for i in range(9):
        for j in range(9):
            x, y = i * p, j * p
            d.polygon(star(x, y, 46, .72), fill=cols[(i + j) % 2], outline=(236, 228, 206), width=3)
            d.polygon(star(x, y, 22, .7), fill=(232, 224, 202))
            d.polygon(star(x + p / 2, y + p / 2, 20, .5, 4), fill=cols[2], outline=(236, 228, 206))
    c = S / 2
    for r, f in ((262, cols[3]), (252, (232, 224, 202)), (240, cols[0]), (222, (236, 230, 212))):
        d.polygon(star(c, c, r, .86), fill=f)
    g = glyph(letter, S, S, 300, SERIF)
    im.paste((34, 30, 32), (0, 0), g)
    q = np.array(im).astype(float)
    cell = 16                                                               # joints between the small pieces
    for k in range(0, S, cell):
        q[k:k + 2] *= .84
        q[:, k:k + 2] *= .84
    im = Image.fromarray(q.clip(0, 255).astype(np.uint8))
    a = Image.new("L", (S, S), 0)
    ImageDraw.Draw(a).regular_polygon((c, c, S / 2 - 2), 8, 22.5, fill=255)
    d.line
    im = with_alpha(grain(im.resize((256, 256), Image.LANCZOS), "plastered_wall_02", .5), a.resize((256, 256)))
    m, h = Mesh(), size / 2
    m.quad(m.skin("zellij" + letter, im), (-h, -h, .8), (h, -h, .8), (h, h, .8), (-h, h, .8))
    return m


# ------------------------------------------------------------ pripyat
def poolmosaic(letter="A", size=104):
    """Letter of small blue tiles set in the wall of the pool; some have fallen off."""
    n, r = 20, random.Random(4)
    g = np.array(glyph(letter, 160, 160, 170).resize((n, n), Image.BOX))
    S = 256
    im, a = Image.new("RGB", (S, S), (150, 158, 152)), Image.new("L", (S, S), 0)
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(a)
    c = S / n
    for j in range(n):
        for i in range(n):
            if g[j, i] < 120:
                continue
            box = (i * c, j * c, i * c + c - 1.4, j * c + c - 1.4)
            e.rectangle((i * c - 1, j * c - 1, i * c + c, j * c + c), fill=255)
            v = r.uniform(.8, 1.15)
            d.rectangle(box, fill=(132, 128, 114) if r.random() < .07 else tuple(int(q * v) for q in (24, 58, 112)))
    m = Mesh()
    face(m, m.skin("poolmosaic" + letter, with_alpha(im, a)), -size / 2, 0, size / 2, size, .7)
    return m


def strokes(letter, w, h):
    """The letter as lines, x to the right for the reader."""
    if letter == "A":
        return [[(-w / 2, 0), (0, h)], [(0, h), (w / 2, 0)], [(-w * .3, h * .36), (w * .3, h * .36)]]
    arc = lambda z0, z1, r: [(0, z1)] + [(r * math.sin(t), (z0 + z1) / 2 + (z1 - z0) / 2 * math.cos(t)) for t in np.linspace(.35, math.pi - .35, 6)] + [(0, z0)]  # noqa: E731
    off = -w * .42
    return [[(off, 0), (off, h)], [(off + x, z) for x, z in arc(h * .52, h, w * .8)], [(off + x, z) for x, z in arc(0, h * .52, w * .95)]]


def funfair(letter="B", w=52, h=68):
    """Letter of the funfair: sheet metal with dead bulbs; two are missing."""
    W, H = 160, 208
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    k = 150 / w
    P = [[(W / 2 + x * k, H - 26 - z * (H - 52) / h) for x, z in s] for s in strokes(letter, w, h)]
    for s in P:
        d.line(s, fill=255, width=32, joint="curve")
        for x, y in s:
            d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=255)
    rim = ImageChops.subtract(im, im.filter(ImageFilter.MinFilter(7)))
    skin = F_.dyed("rusty_painted_metal", (172, 46, 34), W, H, keep=.45, contrast=1.0)
    skin.paste((216, 190, 122), (0, 0), rim)
    m = Mesh()
    f = m.skin("funfair" + letter, with_alpha(skin, im))
    iron = m.skin("funiron", F_.dyed("rusty_painted_metal", (86, 70, 60), 32, 32, keep=.5))
    X, Z = W / k / 2, 26 * h / (H - 52)
    for y in (6, 9):
        face(m, f, -X, -Z, X, h + Z, y)
    m.quad(f, (-X, 5, -Z), (X, 5, -Z), (X, 5, h + Z), (-X, 5, h + Z), (1, 0, 0, 1), (0, -1, 0))
    for s in (-1, 1):                                                       # hangs from the roof beam
        m.tube(iron, [(s * w * .3, 6, h * .8), (s * w * .3, 6, h + Z + 14)], .8, 4)
    for z in (h * .2, h * .8):
        bar(m, iron, -w * .5, 0, z - 2, w * .5, 5.5, z + 2, "newstb")
    b = m.skin("deadbulb", Image.new("RGB", (8, 8), (232, 222, 190)))
    r = random.Random(2)
    for s in strokes(letter, w, h):
        q = np.array(s, float)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        for t in np.arange(8, L[-1] - 4, 17):
            if r.random() > .12:
                ball(m, b, -np.interp(t, L, q[:, 0]), 11, np.interp(t, L, q[:, 1]), 2.9, 5)
    return m


# ------------------------------------------------------------ corsair
def sailcloth(letter="A", wide=92, tall=100):
    """A piece of torn sail with a letter in tar, hung from a spar."""
    W, H, r = 256, 288, random.Random(8)
    x = np.arange(W)
    base = np.array((196, 182, 150), float) * (.86 + .1 * np.sin(x / 15) + .05 * np.sin(x / 6))[None, :, None] * (.72 + .4 * noise(W, H, 48, 9))[..., None]
    im = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for x_ in (W // 3, 2 * W // 3):
        d.line((x_, 0, x_, H), fill=(140, 124, 96), width=2)
    g = Image.new("L", (W, H), 0)
    e = ImageDraw.Draw(g)
    for s in strokes(letter, 150, 190):                                     # brush strokes with drips
        e.line([(W / 2 + a, 232 - b) for a, b in s], fill=255, width=26)
    for _ in range(7):
        a = r.uniform(60, 196)
        e.line((a, 226, a, 226 + r.uniform(8, 40)), fill=255, width=5)
    g = Image.fromarray((np.array(g.filter(ImageFilter.GaussianBlur(3))).astype(float) - 90 * noise(W, H, 6, 2)).clip(0, 255).astype(np.uint8)).point(lambda v: min(255, max(0, (v - 70) * 4)))
    im = paint(im, g, (30, 25, 22), .94)
    a = Image.new("L", (W, H), 255)
    e = ImageDraw.Draw(a)
    e.polygon([(0, H)] + [(i * W / 14, H - r.uniform(2, 34)) for i in range(15)] + [(W, H)], fill=0)
    e.polygon([(W, 60), (W - 26, 82), (W - 14, 96), (W, 104)], fill=0), e.polygon([(0, 170), (18, 184), (0, 206)], fill=0)
    m = Mesh()
    hung(m, m.skin("tarsail" + letter, with_alpha(im, a).resize((128, 144), Image.LANCZOS)), wide, tall, 7, 3.5)
    wood = m.skin("rodwood", F_.surface("weathered_planks", 32, 64, .7))
    m.tube(wood, [(-wide / 2 - 10, 7, 1), (wide / 2 + 10, 7, 1)], [2.8, 2], 6)
    for s in (-1, 1):
        m.tube(wood, [(s * wide * .42, 7, 0), (s * wide * .42, 7, 14)], .8, 4)
    return m


def wreckwood(letter="B", w=88, h=114):
    """Letter nailed together from whitewashed planks of wrecks."""
    m, r = Mesh(), random.Random(6)
    ks = [m.skin(f"wreck{i}", F_.dyed("weathered_planks", c, 32, 128, keep=.3, contrast=.8)) for i, c in enumerate(((214, 204, 180), (196, 180, 150), (186, 196, 188)))]
    x0 = -w * .4
    P = [((x0, 0), (x0, h)), ((x0 - 6, h - 5), (w * .22, h - 6)), ((w * .16, h), (w * .36, h * .74)), ((w * .37, h * .80), (w * .08, h * .50)), ((x0 - 4, h * .51), (w * .16, h * .52)), ((w * .08, h * .55), (w * .46, h * .28)), ((w * .47, h * .33), (w * .2, 1)), ((x0 - 8, 4), (w * .28, 5))]
    for i, (a, b) in enumerate(P):
        a, b = np.array((-a[0], a[1])), np.array((-b[0], b[1]))
        L, t = np.linalg.norm(b - a), math.atan2(b[1] - a[1], b[0] - a[0])
        u, v = np.array((math.cos(t), math.sin(t))) * (L / 2 + 5), np.array((-math.sin(t), math.cos(t))) * r.uniform(8, 9.5)
        c, y0, y1 = (a + b) / 2, 1 + 2.6 * (i % 2), 4 + 2.6 * (i % 2)
        q = [c - u - v, c + u - v, c + u + v * .9, c - u + v]
        f, g = [(p[0], y1, p[1]) for p in q], [(p[0], y0, p[1]) for p in q]
        k = ks[i % 3]
        m.quad(k, f[1], f[0], f[3], f[2], (0, 0, 1, 1), (0, 1, 0))
        for s in range(4):
            n = np.array(((-v, u, v, -u)[s][0], 0, (-v, u, v, -u)[s][1]))
            m.quad(k, f[s], f[(s + 1) % 4], g[(s + 1) % 4], g[s], (0, 0, .15, 1), n / np.linalg.norm(n), True)
    return m


# ------------------------------------------------------------ venezia
def mooringposts(letter="A", h=146, w=104):
    """Three striped mooring posts lashed together for the paint to dry; they make the letter."""
    im = Image.new("RGB", (64, 128), (250, 246, 236))
    d = ImageDraw.Draw(im)
    for i in range(-2, 5):
        d.polygon([(0, i * 64), (64, i * 64 - 64), (64, i * 64 - 32), (0, i * 64 + 32)], fill=(28, 62, 134))
    m = Mesh()
    k = m.skin("palina", grain(im, "weathered_planks", .5))
    g, rope = m.skin("gilt", F_.dyed("rusty_painted_metal", (196, 154, 62), 16, 16, keep=.2)), m.skin("lash", F_.dyed("weathered_planks", (150, 128, 92), 16, 16, keep=.3))
    for s in (-1, 1):
        a, b = np.array((s * w / 2, 13, 0)), np.array((-s * 5, 5 + 3 * (s > 0), h))
        for i in range(2):
            m.tube(k, [a + (b - a) * i / 2, a + (b - a) * (i + 1) / 2], [5.2 - .4 * i, 4.8 - .4 * i], 7, long=62)
        ball(m, g, *(b + (0, 0, 3)), 4.4, 6)
    m.tube(k, [(-w * .36, 14.5, h * .34), (w * .36, 14.5, h * .34)], 4.2, 7, long=64)
    for x, y, z in ((0, 7, h * .9), (-w * .325, 12.5, h * .34), (w * .325, 12.5, h * .34)):
        ball(m, rope, x, y, z, 7, 6, .7)
    return m


def roundel(letter="B", r=46):
    """Round window of leaded crown glass, the work of the house."""
    S = 512
    rr = random.Random(3)
    im = Image.new("RGB", (S, S), (28, 28, 30))
    d = ImageDraw.Draw(im)
    s = 58
    for j in range(-1, 11):
        for i in range(-1, 11):
            x, y = i * s + (j % 2) * s / 2, j * s * .87
            c = np.array(rr.choice(((160, 214, 190), (182, 226, 206), (146, 204, 196), (216, 228, 178))), float)
            for q in range(27, 2, -4):
                v = 1.12 - .30 * (q / 27) + (.25 if q < 6 else 0) + (.08 if q % 8 == 3 else 0)
                d.ellipse((x - q, y - q, x + q, y + q), fill=tuple(int(min(255, k * v)) for k in c))
    g = glyph(letter, S, S, 330, SERIF)
    im.paste((24, 24, 26), (0, 0), g.filter(ImageFilter.MaxFilter(13)))
    sh = noise(S, S, 24, 5)[..., None]
    im.paste(Image.fromarray((np.array((226, 44, 36)) * (.75 + .6 * sh)).clip(0, 255).astype(np.uint8)), (0, 0), g)
    m = Mesh()
    k = m.skin("roundel" + letter, im.resize((256, 256), Image.LANCZOS))
    n = 20
    ring = [(r * math.cos(i * TAU / n), 3, r * math.sin(i * TAU / n)) for i in range(n)]
    c = ((0, 3, 0), (0, 1, 0), .5, .5)
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        uv = lambda p: (p, (0, 1, 0), .5 - p[0] / r / 2, .5 - p[2] / r / 2)  # noqa: E731
        m.strip(k, [uv(b), uv(a), c])
    f = m.skin("rodwood", F_.surface("weathered_planks", 32, 64, .7))
    m.tube(f, [(*(np.array((p[0], p[2])) * 1.03), )[:1] + (3,) + (p[2] * 1.03,) for p in ring + ring[:1]], 3.2, 5)
    return m


# ------------------------------------------------------------ hanoi
def castplate(letter="A", w=104, h=64):
    """Oval number plate of a locomotive, cast iron, painted, the raised parts rubbed bright."""
    W, H = 512, 320
    im = Image.new("RGB", (W, H), (112, 26, 24))
    hi = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(hi)
    d.ellipse((6, 6, W - 7, H - 7), fill=255), d.ellipse((24, 24, W - 25, H - 25), fill=0)
    d.text((W / 2, H * .53), letter, font=ImageFont.truetype(SERIF, 190), fill=255, anchor="mm")
    f = ImageFont.truetype(SERIF, 30)
    d.text((W / 2, 52), "HÀ NỘI", font=f, fill=255, anchor="mm"), d.text((W / 2, H - 44), "XƯỞNG TÀU", font=ImageFont.truetype(SERIF, 24), fill=255, anchor="mm")
    for x in (52, W - 52):
        d.ellipse((x - 9, H / 2 - 9, x + 9, H / 2 + 9), fill=255)
    sh = ImageChops.offset(hi.filter(ImageFilter.GaussianBlur(3)), 5, 6)
    im = paint(im, sh, (30, 8, 8), .85)
    im.paste((206, 176, 104), (0, 0), hi)
    im = grain(im.resize((256, 160), Image.LANCZOS), "rusty_painted_metal", .35)
    m, n = Mesh(), 20
    k = m.skin("castplate" + letter, im)
    p = [(w / 2 * math.cos(i * TAU / n), h / 2 * math.sin(i * TAU / n) + h / 2) for i in range(n)]
    v = lambda q, y=4: ((q[0], y, q[1]), (0, 1, 0), .5 - q[0] / w, 1 - q[1] / h)  # noqa: E731
    for i in range(n):
        a, b = p[i], p[(i + 1) % n]
        m.strip(k, [v(b), v(a), v((0, h / 2))])
        nn = (a[0] / w, 0, (a[1] - h / 2) / h)
        m.quad(k, (a[0], 0, a[1]), (a[0], 4, a[1]), (b[0], 4, b[1]), (b[0], 0, b[1]), (.02, .5, .04, .52), nn, True)
    return m


def silkpair(letter="B"):
    """Two big silk lanterns with the letter brushed on, on a bracket."""
    W, H = 256, 128
    y = np.arange(W)
    a = np.array((186, 34, 30), float) * (.8 + .22 * abs(np.sin(y * math.pi / 21.33)))[None, :, None] * (.85 + .3 * np.sin(np.linspace(0, math.pi, H)))[:, None, None]
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    g = ImageChops.lighter(glyph(letter, W, H, 84, SERIF, (.25, .5)), glyph(letter, W, H, 84, SERIF, (.75, .5)))
    im.paste((244, 206, 104), (0, 0), g)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 7), fill=(214, 170, 74)), d.rectangle((0, H - 8, W, H), fill=(214, 170, 74))
    m = Mesh()
    k = m.skin("silkmark" + letter, im)
    iron = m.skin("markiron", F_.dyed("rusty_painted_metal", (44, 40, 38), 16, 16, keep=.3))
    tassel = m.skin("marktassel", Image.new("RGB", (8, 8), (206, 160, 62)))
    m.tube(iron, [(-46, 24, 76), (46, 24, 76)], 1.3, 5)
    for s in (-1, 1):
        m.tube(iron, [(s * 26, 0, 62), (s * 26, 24, 76)], 1.1, 4)
        with m.at(s * 24, 24, 0):
            z = [(8, 14), (17, 20), (21.5, 30), (22, 38), (19.5, 48), (14, 56), (8, 60)]
            m.lathe(k, z, 12, vs=[1 - (q - 14) / 46 for _, q in z], a0=math.pi / 2 + math.pi / 2)
            m.tube(iron, [(0, 0, 60), (0, 0, 76)], .6, 3)
            m.tube(tassel, [(0, 0, 0), (0, 0, 14)], [3.2, 1.4], 5)
    return m


# ------------------------------------------------------------ opal
def opalinlay(letter="A", w=78, h=78):
    """Polished slab of ironstone, the letter laid with pieces of opal."""
    S, r = 256, np.random.default_rng(12)
    base = F_.surface("red_sandstone_tiles", S, S, .62, (1, .9, .8), .8, part=(.05, .05, .45, .45))
    P, H_ = r.random((300, 2)) * S, r.random(300)
    yy, xx = np.mgrid[:S, :S]
    D = (xx[..., None] - P[:, 0]) ** 2 + (yy[..., None] - P[:, 1]) ** 2
    o = np.partition(D, 1, 2)[..., :2]
    i, edge = D.argmin(2), np.sqrt(o[..., 1]) - np.sqrt(o[..., 0]) < 1.1
    hue = (H_[i] * 150 + 85 + 26 * noise(S, S, 10, 3)) % 256
    hsv = np.stack([hue, np.full((S, S), 128.0), 150 + 100 * noise(S, S, 7, 4)], 2)
    gem = np.array(Image.fromarray(hsv.clip(0, 255).astype(np.uint8), "HSV").convert("RGB"))
    gem[edge] = (52, 44, 40)
    g = glyph(letter, S, S, 230, SERIF, (.5, .5))
    im = base.copy()
    im.paste((30, 22, 18), (0, 0), g.filter(ImageFilter.MaxFilter(5)))
    im.paste(Image.fromarray(gem), (0, 0), g)
    m = Mesh()
    face(m, m.skin("opalmark" + letter, im), -w / 2, 0, w / 2, h, 5)
    k = m.skin("opalrim", F_.surface("weathered_planks", 32, 64, .6))
    for a in ((-w / 2 - 5, 0, -5, -w / 2, 7, h + 5), (w / 2, 0, -5, w / 2 + 5, 7, h + 5), (-w / 2, 0, -5, w / 2, 7, 0), (-w / 2, 0, h, w / 2, 7, h + 5)):
        bar(m, k, *a, "nsewtb")
    return m


def bentrail(letter="B", w=70, h=100):
    """Letter bent from mine rail, held by spikes."""
    m = Mesh()
    k = m.skin("railrust", F_.dyed("rusty_painted_metal", (132, 84, 58), 32, 64, keep=.7))
    s_ = m.skin("railtop", F_.dyed("rusty_painted_metal", (150, 142, 132), 32, 64, keep=.4))
    for s in strokes(letter, w, h):
        p = [(-x, 5, z) for x, z in s]
        m.tube(k, p, 4.2, 6, long=48, caps=k), m.tube(s_, [(x, 9.4, z) for x, _, z in p], 1.8, 4, long=48, caps=s_)
        x, _, z = p[len(p) // 2]
        m.tube(k, [(x, -4, z), (x, 7, z)], 1.6, 4)
    return m


# ------------------------------------------------------------ lofoten
def floats(letter="A", w=70, h=88):
    """A net spread to dry on the wall, its floats tied on so that they make the letter."""
    S = 128
    a = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(a)
    for i in range(-S, 2 * S, 12):
        d.line((i, 0, i + S, S), fill=255, width=1), d.line((i, S, i + S, 0), fill=255, width=1)
    m = Mesh()
    face(m, m.skin("drynet", with_alpha(Image.new("RGB", (S, S), (54, 84, 76)), a)), -w * .72, -10, w * .72, h + 14, 2)
    rope = m.skin("lash", F_.dyed("weathered_planks", (150, 128, 92), 16, 16, keep=.3))
    m.tube(rope, [(-w * .72, 3, h + 14), (w * .72, 3, h + 14)], 1.1, 4)
    k = m.skin("float", F_.dyed("rusty_painted_metal", (222, 104, 34), 32, 32, keep=.18))
    for s in strokes(letter, w, h):
        a, b = np.array(s[0]), np.array(s[-1])
        n = round(np.linalg.norm(b - a) / 11.5)
        for i in range(n + 1):
            x, z = a + (b - a) * i / n
            if not (s[0][1] == h and i == 0):
                ball(m, k, -x, 7, z, 5, 6)
    return m


def lifebuoy(letter="B", r=34):
    im = Image.new("RGB", (128, 32), (226, 222, 210))
    d = ImageDraw.Draw(im)
    for i in range(4):
        d.rectangle((i * 32, 0, i * 32 + 15, 32), fill=(190, 38, 30))
    m = Mesh()
    k = m.skin("lifebuoy", grain(im, "plastered_wall_02", .4))
    n, q = 16, 6
    rows = [[((r + 9 * math.cos(t)) * math.cos(a), 9 + 8 * math.sin(t), (r + 9 * math.cos(t)) * math.sin(a)) for a in np.arange(n) * TAU / n] for t in np.linspace(0, TAU, q + 1)]
    m.grid(k, rows, np.linspace(0, 1, n + 1), np.linspace(0, 1, q + 1), both=True)
    S = 256
    b = F_.surface("weathered_planks", S, S, 2.2, (.98, .98, 1), .4)
    b = paint(b, glyph(letter, S, S, 190), (150, 30, 26), .95)
    face(m, m.skin("buoyboard" + letter, b.resize((128, 128), Image.LANCZOS)), -r * .86, -r * .86, r * .86, r * .86, 2)
    rope = m.skin("lash", F_.dyed("weathered_planks", (150, 128, 92), 16, 16, keep=.3))
    m.tube(m.skin("matpole", F_.surface("weathered_planks", 32, 64, 1.0)), [(0, -3, -100), (0, -3, r + 4)], 4, 6)       # on its post, as at every quay
    m.quad(m.skin("matpole", None), (r * .86, -7, -r * .86), (-r * .86, -7, -r * .86), (-r * .86, -7, r * .86), (r * .86, -7, r * .86), (0, 0, 1, 1), (0, -1, 0))
    m.tube(rope, [((r + 12) * math.cos(a) * (1 + .1 * abs(math.sin(2 * a))), 10, (r + 12) * math.sin(a) * (1 + .1 * abs(math.sin(2 * a)))) for a in np.linspace(0, TAU, 17)], .9, 4)
    return m


# ------------------------------------------------------------ amazon
def wovenmat(letter="A", wide=84, tall=80):
    """Mat of palm leaf between poles, hung on the wall of a hut, the letter rubbed on with red seed dye."""
    S = 256
    yy, xx = np.mgrid[:S, :S]
    t = ((xx // 8 + yy // 8) % 2) * 1.0
    v = .78 + .16 * t + .12 * np.where(t > 0, np.sin((yy % 8) * .8), np.sin((xx % 8) * .8)) + .25 * (noise(S, S, 32, 3) - .5)
    im = Image.fromarray((np.array((190, 158, 96), float) * v[..., None]).clip(0, 255).astype(np.uint8))
    g = Image.new("L", (S, S), 0)
    e = ImageDraw.Draw(g)
    for s in strokes(letter, 140, 170):
        e.line([(S / 2 + a, 216 - b) for a, b in s], fill=255, width=26)
    g = Image.fromarray((np.array(g.filter(ImageFilter.GaussianBlur(4))).astype(float) - 80 * noise(S, S, 5, 7)).clip(0, 255).astype(np.uint8)).point(lambda q: min(255, max(0, (q - 60) * 4)))
    im = paint(im, g, (156, 36, 20), .9).resize((128, 128), Image.LANCZOS)
    m = Mesh()
    k, p = m.skin("wovenmat" + letter, im), m.skin("matpole", F_.surface("weathered_planks", 32, 64, .7, (1, .85, .65)))
    x = wide / 2
    face(m, k, -x, 0, x, tall, 4)
    for s in (-1, 1):
        m.tube(p, [(s * (x + 1), 3, -8), (s * (x + 1), 3, tall + 8)], [2.4, 2], 6)
    for z in (-1, tall + 1):
        m.tube(p, [(-x - 8, 3, z), (x + 8, 3, z)], 2, 6)
    return m


def planeskin(letter="B", w=112, h=92):
    """Torn sheet from the side of the plane, propped up; the letter is the last one of its registration."""
    S, r = 256, random.Random(5)
    im = F_.dyed("rusty_painted_metal", (176, 182, 184), S, S, keep=.16, contrast=.7)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 196, S, 214), fill=(44, 84, 128))
    for x in range(0, S, 64):
        d.line((x, 0, x, S), fill=(112, 118, 120), width=2)
    for y in (24, 188, 236):
        d.line((0, y, S, y), fill=(120, 126, 128), width=1)
        for x in range(6, S, 14):
            d.ellipse((x, y + 4, x + 3, y + 7), fill=(98, 104, 106))
    im.paste((30, 32, 36), (0, 0), glyph(letter, S, S, 190, SANS, (.56, .42)))
    im.paste((30, 32, 36), (0, 0), glyph("-", S, S, 190, SANS, (.1, .42)))
    soot = noise(S, S, 60, 4)
    im = Image.fromarray((np.array(im).astype(float) * (.55 + .6 * soot)[..., None]).clip(0, 255).astype(np.uint8))
    a = Image.new("L", (S, S), 0)
    pts = [(i * S / 9, r.uniform(0, 14)) for i in range(10)] + [(S - r.uniform(0, 24), j * S / 7) for j in range(1, 7)] + [(S - i * S / 9, S - r.uniform(0, 14)) for i in range(10)] + [(r.uniform(0, 24), S - j * S / 7) for j in range(1, 7)]
    ImageDraw.Draw(a).polygon(pts, fill=255)
    m = Mesh()
    k, p = m.skin("planeskin" + letter, with_alpha(im, a)), m.skin("matpole", F_.surface("weathered_planks", 32, 64, .7, (1, .85, .65)))
    n = 6
    rows = [[(w / 2 - w * i / (n - 1), 8 - 26 * z / h - 9 * (1 - (2 * i / (n - 1) - 1) ** 2) + 9, z) for i in range(n)] for z in (-6, h * .5, h)]     # bent like the body it comes from, leaning back
    m.grid(k, rows, np.linspace(0, 1, n), (1, .5, 0), closed=False, both=True)
    for s in (-1, 1):
        m.tube(p, [(s * w * .3, -46, -10), (s * w * .3, -8, h * .8)], [2.6, 2], 5)
    return m
