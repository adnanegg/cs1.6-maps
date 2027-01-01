"""waysigns.py: the way to A and B. Every map has a thing of its own for it, another object with another outline, not one drawing in seven colours: an oar, a signal arm, tiles, a pennant, bent tin, a pointed plank, a stencil.
make(map) gives the function that streets.Dress.sign() wants: rows of (.., .., site letter, arrow); arrow 1 to the reader's right, -1 left, 2 straight on (the thing points up). Rows without a site letter are left out.
A new map gets a new function in KIND. No panels, no frames, no printed names."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import photo as F_
from mdl import Mesh

STYLE = {"pripyat": dict(how="stencil", rgb=(206, 200, 180), pen=.19, seed=4), "lofoten": dict(how="plank", rgb=(168, 40, 32), pen=.14, wood=("weathered_planks", 1.15, (1, 1, 1)), seed=7)}
W, H, K = 256, 128, 3


def arc(x, y, rx, ry, a, b, n=14):
    return [(x + rx * math.cos(t), y + ry * math.sin(t)) for t in np.linspace(math.radians(a), math.radians(b), n)]


# strokes in a field one high; a letter is about .7 wide, the arrow about .95
A = [[(.02, .95), (.34, .05)], [(.31, .05), (.68, .95)], [(.12, .64), (.58, .62)]]
B = [[(.08, .04), (.1, .96)], [(.06, .07), *arc(.26, .27, .3, .2, -80, 90), (.1, .47)], [(.1, .48), *arc(.28, .71, .34, .23, -85, 92), (.06, .94)]]
ARROW = [[(.0, .52), (.9, .49)], [(.6, .2), (.93, .5)], [(.93, .48), (.58, .8)]]


def laid(letter, arrow, r, wobble=.018):
    """strokes of a letter and an arrow, side by side, in a field 2 wide and 1 high"""
    L = [[(x * .84, y) for x, y in s] for s in {"A": A, "B": B}[letter]]
    P = ARROW if arrow != 2 else [[(.45 + y - .5, .98 - x) for x, y in s] for s in ARROW]
    if arrow == -1:
        P = [[(.93 - x, y) for x, y in s] for s in P]
    a, b = (.16, 1.0) if arrow != -1 else (1.24, .1)
    return [[(.0 + a + x * .86 + r.normal(0, wobble), .09 + y * .82 + r.normal(0, wobble)) for x, y in s] for s in L] + \
           [[(b + x * .9 + r.normal(0, wobble * .7), .09 + y * .82 + r.normal(0, wobble * .7)) for x, y in s] for s in P]


def noise(r, w, h, cell):
    a = r.random((h // cell + 2, w // cell + 2)) * 255
    return np.array(Image.fromarray(a.astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255


def cut(letter, arrow, pen, w, h):
    """a letter and an arrow cut from sheet metal; thin bridges hold the pieces, or the middle of the letter would fall out"""
    from PIL import ImageFont
    im = Image.new("L", (w, h), 0)
    D, f = ImageDraw.Draw(im), ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(h * 1.08))
    x, c = (.27, .72) if arrow != -1 else (.73, .28)
    g = Image.new("L", (w, h), 0)
    ImageDraw.Draw(g).text((w / 2, h / 2), letter, font=f, fill=255, anchor="mm")
    g = g.resize((int(w * .8), h), Image.LANCZOS)                  # narrow letters, as on a crate
    im.paste(g, (int(x * w - g.width / 2), 0), g)
    P = [(-.42, -.1), (.02, -.1), (.02, -.3), (.44, 0), (.02, .3), (.02, .1), (-.42, .1)]
    P = [(-u, v) for u, v in P] if arrow == -1 else [(v, -u) for u, v in P] if arrow == 2 else P
    D.polygon([(c * w + u * h, h * .5 + v * h) for u, v in P], fill=255)
    g = pen * h * .16
    D.rectangle((x * w - g, 0, x * w + g, h), fill=0)
    if arrow == 2:
        D.rectangle((c * w - h, h * .52 - g, c * w + h, h * .52 + g), fill=0)
    else:
        q = c * w - arrow * h * .06
        D.rectangle((q - g, 0, q + g, h), fill=0)
    return np.array(im.filter(ImageFilter.GaussianBlur(K))) / 255.


def ink(letter, arrow, how, pen, seed, drips=0, **_):
    """how thick the paint lies, 0 to 1, W x H"""
    r = np.random.default_rng(seed * 100 + ord(letter) + arrow)
    w, h = W * K, H * K
    out = np.zeros((h, w))
    if how == "stencil":
        out = cut(letter, arrow, pen, w, h)
    for s in laid(letter, arrow, r) if how != "stencil" else ():
        p = np.array(s) * h
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        t = np.linspace(0, d[-1], max(8, int(d[-1] / 3)))
        q = np.column_stack([np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])])
        n = np.gradient(q, axis=0)
        n = np.column_stack([-n[:, 1], n[:, 0]]) / np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
        im = Image.new("L", (w, h), 0)
        D = ImageDraw.Draw(im)
        half = pen * h / 2
        hairs = 34
        if how == "spray":
            for a in q:
                D.ellipse((*(a - half), *(a + half)), fill=255)
            out = np.maximum(out, np.array(im.filter(ImageFilter.GaussianBlur(half * .42))) / 255.)
            continue
        press = np.interp(np.linspace(0, 1, len(t)), (0, .08, .55, 1), (.75, 1.05, .95, .7))      # the brush runs dry towards the end of a stroke
        for k in range(hairs):
            u = (k + r.random()) / hairs * 2 - 1
            stop = len(q) - int(abs(r.normal(0, .05 + .1 * abs(u))) * len(q))
            path = q + n * (u * half * press)[:, None]
            D.line([tuple(v) for v in path[int(r.random() * 3):max(4, stop)]], fill=int(255 * min(1, r.uniform(.62, 1.25))), width=max(2, int(half * 2 / hairs * 2.1)))
        out = np.maximum(out, np.array(im) / 255.)
    for _ in range(drips):
        ys, xs = np.nonzero(out[: int(h * .8)] > .7)
        i = r.integers(len(xs))
        x, y0 = xs[i], ys[i]
        n = int(r.uniform(.12, .3) * h)
        for j in range(n):
            q = max(2, int(h * .012 * (1.4 - j / n)))
            if y0 + j < h:
                out[y0 + j, x - q:x + q] = np.maximum(out[y0 + j, x - q:x + q], .9)
    worn = .55 * noise(r, w, h, 5 * K) + .45 * noise(r, w, h, 2 * K)
    out = np.clip(out * (1.28 if how != "spray" else 1.5) - np.clip(worn - .62, 0, 1) * 2.4, 0, 1)
    return np.array(Image.fromarray((out * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)) / 255.


def onwall(letter, arrow, st):
    """the paint alone, the wall shows between the strokes"""
    a = ink(letter, arrow, **st)
    r = np.random.default_rng(st["seed"])
    if st["how"] == "spray":                                       # the edge of the cloud breaks up into drops
        a = np.where(a > .55, 1, a + (r.random(a.shape) - .62) * 1.1)
    c = np.array(st["rgb"], float) * (.84 + .3 * noise(r, W, H, 9) + .1 * (r.random((H, W)) - .5))[..., None]
    return Image.fromarray(np.dstack([c.clip(0, 255), np.where(a > .5, 255, 0)]).astype(np.uint8), "RGBA")


def arm(m, st, letter, arrow, x0, z0, x1, z1, y=4.0):
    """a plank sawn to a point, slightly crooked; x runs to the left of the reader"""
    k, e = m.skin("wayplank", F_.surface(st["wood"][0], W, H, st["wood"][1], st["wood"][2], turn=1)), m.skin("wayedge", F_.surface(st["wood"][0], 32, 32, st["wood"][1] * .7, st["wood"][2]))
    r = np.random.default_rng(st["seed"] + ord(letter) + arrow)
    j = lambda q: float(r.uniform(-q, q))  # noqa: E731
    w, h = x1 - x0, z1 - z0
    # outline as the reader sees it, u to the right and v up, counter-clockwise
    P = [(0 + abs(j(.03)), .03), (.84, .0 + abs(j(.05))), (1, .5 + j(.05)), (.84, .97), (.02, 1 - abs(j(.05)))]
    if arrow == -1:
        P = [(1 - u, v) for u, v in P][::-1]
    if arrow == 2:
        P = [(0, .02), (1, .0), (.985, .8), (.5, 1.16), (.015, .8)]
    at = lambda u, v, d: (x1 - u * w, d, z0 + v * h)  # noqa: E731
    c = (.5, .5)
    x, z = x1 - w * (.5 + .1 * (0 if arrow == 2 else -arrow)), z0 + h * .5
    m.quad(m.skin("way" + letter, painted(letter, st["rgb"], .17, 7)), (x + 9, y + .3, z - 11.5), (x - 9, y + .3, z - 11.5), (x - 9, y + .3, z + 11.5), (x + 9, y + .3, z + 11.5))
    for a, b in zip(P, P[1:] + P[:1]):
        uv = [(q[0], 1 - min(1, q[1] / (1.16 if arrow == 2 else 1))) for q in (c, a, b)]
        m.tri(k, at(*c, y), at(*a, y), at(*b, y), uv)
        m.quad(e, at(*a, 0), at(*b, 0), at(*b, y), at(*a, y), (0, 0, 1, .15))
        if st.get("free"):
            m.tri(e, at(*c, 0), at(*b, 0), at(*a, 0))


# ------------------------------------------------------------ things that point. s runs the way they point, t across it; the letter always stands upright
class Pen:
    """draws on a wall as the reader sees it, u to the right and v up, turned so that s points where the arrow does"""
    def __init__(self, m, arrow, v0, s0=0):
        self.m, self.d, self.o = m, {1: (1, 0), -1: (-1, 0), 2: (0, 1)}[arrow], (0, v0)
        self.s0, self.up = s0, 1 if arrow != -1 else -1

    def at(self, s, t, y=0):
        s, t = s + self.s0, t * self.up
        return (-(self.o[0] + s * self.d[0] - t * self.d[1]), y, self.o[1] + s * self.d[1] + t * self.d[0])

    def plate(self, skin, edge, P, y0, y1, scale=40):
        """a flat piece with the outline P (s, t), as thick as y1 - y0"""
        q = [self.at(*p) for p in P]
        if sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(q, q[1:] + q[:1])) > 0:      # seen from the front counter-clockwise: clockwise in x, z
            P, q = P[::-1], q[::-1]
        c = np.mean(P, axis=0)
        uv = lambda p: (.5 + p[0] / scale, .5 + p[1] / scale)  # noqa: E731
        for a, b in zip(P, P[1:] + P[:1]):
            self.m.tri(skin, self.at(*c, y1), self.at(*a, y1), self.at(*b, y1), (uv(c), uv(a), uv(b)))
            self.m.quad(edge, self.at(*a, y0), self.at(*b, y0), self.at(*b, y1), self.at(*a, y1), (0, 0, .3, .1))

    def letter(self, name, im, s, size, y):
        x, _, z = self.at(s, 0)
        w = size * im.width / im.height / 2
        self.m.quad(self.m.skin(name, im), (x + w, y, z - size / 2), (x - w, y, z - size / 2), (x - w, y, z + size / 2), (x + w, y, z + size / 2))


def painted(letter, rgb, pen=.17, seed=1, size=(56, 72)):
    """a letter from a brush, nothing around it"""
    r, (w, h) = np.random.default_rng(seed * 9 + ord(letter)), (size[0] * 4, size[1] * 4)
    im = Image.new("L", (w, h), 0)
    D = ImageDraw.Draw(im)
    for s in {"A": A, "B": B}[letter]:
        p = [((.1 + x * 1.12 * .98) * w + r.normal(0, 2), (.07 + y * .86) * h + r.normal(0, 2)) for x, y in s]
        D.line(p, fill=255, width=int(pen * h), joint="curve")
        for x, y in (p[0], p[-1]):
            D.ellipse((x - pen * h / 2, y - pen * h / 2, x + pen * h / 2, y + pen * h / 2), fill=255)
    a = np.array(im.resize(size, Image.LANCZOS)) / 255. - np.clip(noise(r, *size, 5) - .74, 0, 1) * 2.2
    c = np.array(rgb, float) * (.85 + .3 * noise(r, *size, 8))[..., None]
    return Image.fromarray(np.dstack([c.clip(0, 255), np.where(a > .5, 255, 0)]).astype(np.uint8), "RGBA")


def printed(letter, rgb, font, size=(56, 64), k=1.05):
    from PIL import ImageFont
    im = Image.new("L", (size[0] * 4, size[1] * 4), 0)
    ImageDraw.Draw(im).text((size[0] * 2, size[1] * 2), letter, font=ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVu{font}-Bold.ttf", int(size[1] * 4 * k)), fill=255, anchor="mm")
    a = np.array(im.resize(size, Image.LANCZOS))
    c = np.array(rgb, float) * (.85 + .3 * noise(np.random.default_rng(3), *size, 7))[..., None]
    return Image.fromarray(np.dstack([c.clip(0, 255), np.where(a > 127, 255, 0)]).astype(np.uint8), "RGBA")


def oar(m, letter, arrow, v0):
    """Venezia: an oar on two iron hooks, the letter on its blade"""
    p = Pen(m, arrow, v0)
    wood = m.skin("oarwood", F_.surface("brown_planks_09", 64, 64, 1.05, (1.05, .95, .82)))
    white, red = m.skin("oarwhite", F_.dyed("weathered_planks", (206, 198, 178), 64, 64, keep=.2, contrast=1.1)), m.skin("oarred", F_.dyed("weathered_planks", (148, 42, 34), 64, 64, keep=.2, contrast=1.1))
    iron = m.skin("oariron", F_.surface("rusty_metal_02", 32, 32, .6))
    m.tube(wood, [p.at(s, 0, 4) for s in (-56, -20, 14)], [1.7, 2.0, 2.4], 7, 1, 60)
    m.tube(red, [p.at(-56, 0, 4), p.at(-49, 0, 4)], 2.6, 7, 1, 60)
    p.plate(red, wood, [(6, -2.2), (16, -9.5), (20, -10.5), (20, 10.5), (16, 9.5), (6, 2.2)], 2.6, 5.4)
    p.plate(white, wood, [(20, -10.5), (43, -12), (43, 12), (20, 10.5)], 2.6, 5.4)
    p.plate(red, wood, [(43, -12), (53, -10.5), (57, -5), (57, 5), (53, 10.5), (43, 12)], 2.6, 5.4)
    p.letter("oar" + letter, printed(letter, (34, 30, 30), "Serif"), 31.5, 20, 5.7)
    for s in (-40, 0):
        m.tube(iron, [p.at(s, -4, 0), p.at(s, -4, 7), p.at(s, 1, 8)], .9, 5, 1, 20)


def arm_of_signal(m, letter, arrow, v0):
    """Hanoi: the arm of an old railway signal, its round plate carries the letter"""
    p = Pen(m, arrow, v0)
    red, white = m.skin("sigred", F_.dyed("rusty_painted_metal", (160, 38, 30), 64, 64, keep=.3)), m.skin("sigwhite", F_.dyed("rusty_painted_metal", (208, 202, 186), 64, 64, keep=.3))
    iron = m.skin("sigiron", F_.surface("rusty_metal_02", 32, 32, .5))
    p.plate(red, iron, [(-20, -5.5), (44, -8.7), (50, 0), (44, 8.7), (-20, 5.5)], 4, 6)
    for q in ([(20, -7.4), (30, -7.9), (36, 0), (26, 0)], [(26, 0), (36, 0), (30, 7.9), (20, 7.4)]):
        p.plate(white, white, q, 6, 6.5)
    ring = lambda r: [(-32 + r * math.cos(a), r * math.sin(a)) for a in np.arange(14) * math.tau / 14]  # noqa: E731
    p.plate(iron, iron, ring(16.5), 0, 6.6), p.plate(white, iron, ring(14.5), 6.6, 7.2)
    p.letter("sig" + letter, printed(letter, (30, 30, 32), "Sans", k=.95), -32, 19, 7.6)
    m.tube(iron, [p.at(8, 0, 0), p.at(8, 0, 4)], 2, 6, 1, 20)
    for s, t in ((-10, 0), (14, 0)):
        p.plate(iron, iron, [(s - 1.3, t - 1.3), (s + 1.3, t - 1.3), (s + 1.3, t + 1.3), (s - 1.3, t + 1.3)], 6, 7)


MOSAIC = {"A": ("..##..", ".####.", "##..##", "##..##", "######", "######", "##..##", "##..##"), "B": ("#####.", "##..##", "##..##", "#####.", "#####.", "##..##", "##..##", "#####.")}


def tiles(m, letter, arrow, v0):
    """Medina: a glazed star let into the plaster, small cut tiles run from it the way one has to go"""
    p = Pen(m, arrow, v0)

    def glaze(name, rgb):
        r = np.random.default_rng(len(name))
        a = np.array(rgb, float) * (.82 + .36 * noise(r, 64, 64, 9))[..., None]
        a[(np.arange(64) % 16 == 0)] *= .72
        a[:, np.arange(64) % 16 == 0] *= .72
        return m.skin("glz" + name, Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    blue, green, ochre, joint = glaze("blue", (34, 70, 122)), glaze("green", (38, 104, 76)), glaze("ochre", (190, 134, 52)), glaze("joint", (196, 184, 160))
    star = lambda r, k: [(-31 + (r if i % 2 == 0 else r * k) * math.cos(i * math.tau / 16), (r if i % 2 == 0 else r * k) * math.sin(i * math.tau / 16)) for i in range(16)]  # noqa: E731
    p.plate(joint, joint, star(19, .8), 0, .8), p.plate(blue, joint, star(17, .78), .8, 1.6)
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    D, r = ImageDraw.Draw(im), np.random.default_rng(6)
    for j, row in enumerate(MOSAIC[letter]):
        for i, q in enumerate(row):
            if q == "#":
                k = r.uniform(.86, 1.05)
                D.rectangle((i * 8, j * 8, i * 8 + 6, j * 8 + 6), fill=(int(224 * k), int(214 * k), int(190 * k), 255))
    p.letter("tile" + letter, im, -31, 17, 2)
    for i, (s, q, c) in enumerate(((-5, 6.5, green), (10, 6.5, ochre), (25, 6.5, green))):
        p.plate(joint, joint, [(s - q - 1.3, 0), (s, -q - 1.3), (s + q + 1.3, 0), (s, q + 1.3)], 0, .8), p.plate(c, joint, [(s - q, 0), (s, -q), (s + q, 0), (s, q)], .8, 1.6)
    p.plate(joint, joint, [(34, -11.5), (50.5, 0), (34, 11.5)], 0, .8), p.plate(blue, joint, [(35.2, -9.3), (48.4, 0), (35.2, 9.3)], .8, 1.6)


def pennant(m, letter, arrow, v0):
    """Corsair: a torn pennant nailed to the rock"""
    p = Pen(m, arrow, v0)
    cloth = np.array(F_.dyed("floral_jacquard", (128, 34, 30), 128, 64, keep=.05, contrast=.5)).astype(float)[..., :3]
    cloth *= (.72 + .42 * noise(np.random.default_rng(8), 128, 64, 22))[..., None]
    cloth[:, 6:9] = cloth[:, 6:9] * .3 + 110
    red, iron = m.skin("pennant", Image.fromarray(cloth.clip(0, 255).astype(np.uint8))), m.skin("nail", F_.surface("rusty_metal_02", 16, 16, .5))
    r, n = np.random.default_rng(ord(letter)), 11
    half = lambda k: 17 * (1 - k) ** .85 + .4  # noqa: E731
    y = lambda k: 2.4 + 2.0 * math.sin(k * 11) * min(1, k * 5)  # noqa: E731
    up, lo = ([(-46 + 98 * i / n, side * max(.2, half(i / n) + (r.uniform(-1.8, .6) if 0 < i < n else 0)), y(i / n)) for i in range(n + 1)] for side in (1, -1))
    for i in range(n):
        a, b, c, d = p.at(*lo[i]), p.at(*lo[i + 1]), p.at(*up[i + 1]), p.at(*up[i])
        u0, u1 = i / n, (i + 1) / n
        if arrow == -1:
            m.quad(red, b, a, d, c, (u1, 0, u0, 1), both=True)
        else:
            m.quad(red, a, b, c, d, (u0, 0, u1, 1), both=True)
    p.letter("pen" + letter, painted(letter, (216, 204, 174), .17, 3), -29, 21, 5.2)
    for s, t in ((-44, 14.5), (-44, -14.5), (46, 0)):
        p.plate(iron, iron, [(s - 1.5, t - 1.5), (s + 1.5, t - 1.5), (s + 1.5, t + 1.5), (s - 1.5, t + 1.5)], 0, 6)


def tin(m, letter, arrow, v0):
    """Opal: a hubcap and two strips of roof iron, bent to a corner"""
    p = Pen(m, arrow, v0)
    chrome, iron, dark = m.skin("hubcap", F_.dyed("rusty_painted_metal", (186, 184, 174), 64, 64, keep=.2)), m.skin("bentiron", F_.surface("worn_corrugated_iron", 64, 64, 1.25, (1.05, 1, .92))), m.skin("tinedge", F_.surface("rusty_metal_02", 32, 32, .6))
    x, _, z = p.at(-30, 0)
    ring = lambda q, y: [(x + q * math.cos(a), y, z + q * math.sin(a)) for a in np.arange(16) * math.tau / 16]  # noqa: E731
    m.grid(chrome, [ring(17, 0), ring(17, 3), ring(14.5, 5), ring(13, 3.6), ring(11, 5.4), ring(.1, 6)], us=np.linspace(0, 2, 17), vs=np.linspace(0, 1, 6), both=True)
    p.letter("hub" + letter, painted(letter, (34, 30, 28), .17, 5), -30, 20, 6.8)
    for s, k in ((-6, 1.5), (18, -2)):
        for side in (1, -1):
            p.plate(iron, dark, [(s, side * 15 + k), (s + 10, side * 15 + k), (s + 25, k * .5), (s + 15, k * .5)], .5, 2.4, 60)


def plank(m, letter, arrow, v0):
    arm(m, STYLE["lofoten"], letter, arrow, -36, v0 - 14, 36, v0 + 14)


def stencil(m, letter, arrow, v0):
    k = m.skin(f"way{letter}{arrow}", onwall(letter, arrow, STYLE["pripyat"]))
    m.quad(k, (42, .7, v0 - 21), (-42, .7, v0 - 21), (-42, .7, v0 + 21), (42, .7, v0 + 21))


def vane(m, letter, arrow, v0):
    """Updraft: an iron weather vane, the letter cut out of its tail"""
    p = Pen(m, arrow, v0)
    iron, edge, pale = m.skin("vane", F_.dyed("rusty_painted_metal", (52, 58, 64), 64, 64, keep=.15)), m.skin("vaneedge", F_.dyed("rusty_metal_02", (70, 66, 62), 32, 32)), m.skin("vanetail", F_.dyed("rusty_painted_metal", (206, 200, 184), 64, 64, keep=.15))
    p.plate(pale, edge, [(-46, -18), (-14, -18), (-6, 0), (-14, 18), (-46, 18)], 2, 4)
    p.plate(iron, edge, [(-6, -3), (30, -3), (30, 3), (-6, 3)], 2, 5)
    p.plate(iron, edge, [(26, -13), (50, 0), (26, 13)], 2, 5)
    p.letter("vane" + letter, painted(letter, (40, 44, 50), .17, 8), -29, 27, 4.6)


def tape(m, letter, arrow, v0):
    """Moonbase: strips of grey repair tape, torn off and stuck on: an arrow, and the letter beside it"""
    p = Pen(m, arrow, v0)
    k = m.skin("tape", F_.dyed("hessian_230", (222, 104, 44), 64, 32, (0, 0, .3, .15), contrast=.7))
    n = iter(range(99))

    def strip(a, b, wide=6.5, at=p.at):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        o, y = np.array((-d[1], d[0])) * wide / 2, .7 + next(n) * .12
        q = [at(*c, y) for c in (a - d * 2 - o, b + d * 2 - o * .9, b + d * 3.4 + o, a - d * 3 + o * .95)]
        if sum(u[0] * v[2] - v[0] * u[2] for u, v in zip(q, q[1:] + q[:1])) > 0:
            q = [q[1], q[0], q[3], q[2]]
        m.quad(k, *q)
    strip((-8, 0), (42, 0)), strip((26, 15), (44, 0)), strip((26, -15), (44, 0))
    x, _, z = p.at(-32, 0)
    up = lambda s, t, y=0: (x - s, y, z + t)  # noqa: E731
    for a, b in {"A": [((-11, -15), (0, 15)), ((0, 15), (11, -15)), ((-6, -4), (6, -4))],
                 "B": [((-9, -15), (-9, 15)), ((-9, 15), (7, 11)), ((7, 11), (-9, 1)), ((-9, 1), (10, -8)), ((10, -8), (-9, -15))]}[letter]:
        strip(a, b, 5.5, up)


def rope(m, letter, arrow, v0):
    """Tidemark: a ship's rope nailed to the wall, bent into the letter and the arrow"""
    p = Pen(m, arrow, v0)
    im = F_.dyed("hessian_230", (196, 158, 98), 32, 64, (0, 0, .3, .3), contrast=.9)
    d = ImageDraw.Draw(im)
    for i in range(-4, 9):
        d.line((-4, i * 12, 36, i * 12 + 22), fill=(118, 86, 48), width=3)
    k = m.skin("rope", im)

    def lay(P, at=p.at):
        m.tube(k, [at(*q, 3) for q in P], [2.7] * len(P), 4, 1, 18)
    lay([(-10, 0), (44, 0)]), lay([(27, 15), (45, 0), (27, -15)])
    x, _, z = p.at(-32, 0)
    up = lambda s, t, y=0: (x - s, y, z + t)  # noqa: E731
    for P in {"A": [[(-11, -15), (0, 15), (11, -15)], [(-7, -4), (7, -4)]], "B": [[(-9, -15), (-9, 15), (4, 14), (8, 8), (3, 1), (-8, 0)], [(3, 1), (10, -7), (5, -14), (-9, -15)]]}[letter]:
        lay(P, up)


def fin(m, letter, arrow, v0):
    """Fathom: a diver's fin on a hook, its blade the way to go, the letter painted on the blade"""
    p = Pen(m, arrow, v0)
    k, e = m.skin("finrubber", F_.dyed("blue_metal_plate", (214, 92, 34), 64, 64, contrast=.5)), m.skin("finedge", F_.dyed("blue_metal_plate", (52, 50, 50), 32, 32, contrast=.5))
    p.plate(k, e, [(-22, -9), (10, -14), (46, -19), (52, -8), (47, 0), (52, 8), (46, 19), (10, 14), (-22, 9)], 1.5, 4.5, 110)
    for t in (-15, 15):                                                        # stiff edges of the blade
        q = [(-20, math.copysign(9, t)), (10, math.copysign(14, t)), (46, math.copysign(19, t))]
        m.tube(e, [p.at(*c, 5) for c in q], [2.6] * 3, 4, 1, 30)
    p.plate(e, e, [(-52, -9), (-46, -12), (-22, -12), (-14, -8), (-14, 8), (-22, 12), (-46, 12), (-52, 9)], 1, 11, 80)       # the shoe
    p.plate(k, k, [(-50, -4), (-36, -6), (-36, 6), (-50, 4)], 11, 11.6, 80)
    p.letter("fin" + letter, painted(letter, (238, 232, 214), .19, 4), 14, 25, 5.4)


def clockhand(m, letter, arrow, v0):
    """Yesterday: the hour hand of the town clock, its round eye carries the letter"""
    p = Pen(m, arrow, v0)
    k, e = m.skin("handblack", F_.dyed("rusty_painted_metal", (38, 38, 40), 64, 64, contrast=.5)), m.skin("handedge", F_.dyed("rusty_painted_metal", (150, 118, 58), 32, 32, contrast=.5))
    c = m.skin("handeye", F_.dyed("white_rough_plaster", (228, 218, 192), 64, 64, keep=.1, contrast=.4))
    disc = lambda s0, r, n=14: [(s0 + r * math.cos(i / n * math.tau), r * math.sin(i / n * math.tau)) for i in range(n)]  # noqa: E731
    p.plate(k, e, [(-12, -3.5), (24, -4.5), (24, 4.5), (-12, 3.5)], 2, 6, 60)
    p.plate(k, e, [(20, 0), (27, -10), (33, -14), (39, -10), (56, 0), (39, 10), (33, 14), (27, 10)], 2, 6, 60)        # the spade at its end
    p.plate(k, e, disc(-31, 20), 2, 6, 60), p.plate(c, c, disc(-31, 16), 6, 6.8, 60)
    p.letter("hand" + letter, painted(letter, (36, 32, 34), .19, 5), -31, 24, 7.3)


def shovel(m, letter, arrow, v0):
    """Condemned: a shovel of the demolition crew on two nails, its blade the way to go, the letter in white paint on the blade"""
    p = Pen(m, arrow, v0)
    k, e = m.skin("shovelsteel", F_.dyed("rusty_painted_metal", (72, 76, 80), 64, 64, keep=.3, contrast=.8)), m.skin("shoveledge", F_.dyed("rusty_painted_metal", (138, 140, 140), 32, 32, contrast=.5))
    h = m.skin("shovelwood", F_.dyed("weathered_brown_planks", (176, 128, 78), 64, 32, keep=.25))
    p.plate(k, e, [(8, -17), (36, -17), (46, -11), (54, 0), (46, 11), (36, 17), (8, 17), (4, 6), (4, -6)], 2, 4.5, 90)
    p.plate(h, h, [(-46, -2.6), (10, -2.6), (10, 2.6), (-46, 2.6)], 2, 7, 70)
    p.plate(h, h, [(-54, -11), (-48, -11), (-48, 11), (-54, 11)], 2, 7, 40)
    p.letter("shovel" + letter, painted(letter, (236, 234, 222), .2, 6), 28, 29, 5)


# map: the thing, how long it is, how wide, whether it needs its length in height when it points up
KIND = {"condemned": (shovel, 108, 36, 1), "yesterday": (clockhand, 108, 42, 1), "fathom": (fin, 106, 40, 1), "tidemark": (rope, 106, 36, 1), "moonbase": (tape, 104, 36, 1), "venezia": (oar, 116, 28, 1), "hanoi": (arm_of_signal, 102, 36, 1), "medina": (tiles, 102, 40, 1), "corsair": (pennant, 100, 38, 1), "opal": (tin, 92, 38, 1), "lofoten": (plank, 74, 34, 0), "pripyat": (stencil, 84, 42, 0), "updraft": (vane, 98, 38, 1)}


def make(name):
    thing, long, wide, turns = KIND[name]

    def size(rows):
        """half its width and its height"""
        q = [r for r in rows if r[2]]
        return max(wide if r[3] == 2 and turns else long for r in q) / 2, sum(long if r[3] == 2 and turns else wide for r in q)

    def signs(rows):
        m = Mesh()
        z = size(rows)[1] / 2
        for _, _, c, arrow in (r for r in rows if r[2]):
            h = long if arrow == 2 and turns else wide
            thing(m, c, arrow, z - h / 2)
            z -= h
        return m
    signs.size = size
    return signs


if __name__ == "__main__":                                         # python3 waysigns.py out.png: every kind, to the right, to the left and straight on
    import sys
    from venice import flat_view
    im = Image.new("RGB", (3 * 330, 7 * 250), (150, 138, 120))
    for j, n in enumerate(KIND):
        for i, (c, d) in enumerate((("A", 1), ("B", -1), ("B", 2))):
            f = make(n)
            half, tall = f.size([("", "", c, d)])
            t = next(iter(flat_view(f([("", "", c, d)]), (int(half * 5), int(tall * 2.5))).skins.values()))
            im.paste(t.convert("RGB"), (i * 330 + 165 - t.width // 2, j * 250 + 125 - t.height // 2), t.convert("RGBA"))
    im.save(sys.argv[1])
