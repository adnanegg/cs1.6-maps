"""photo.py: the pictures of plants, wood, stone and ground, made of photographs (see assets.py) instead of painted ones."""
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw
import assets as A

# single leaves on the sheets, in 1/1000 of their width: (x0, y0, x1, y1, degrees that bring the tip up)
SHEET = {"fern_02": {"fern1": (85, 105, 240, 950, 0), "fern2": (315, 20, 455, 765, 0), "fern3": (715, 105, 835, 890, 0), "fern4": (500, 505, 625, 970, 0)},
         "anthurium_botany_01": {"ant1": (30, 50, 455, 225, 104), "ant2": (480, 25, 985, 240, 90), "ant3": (225, 315, 645, 490, 102), "ant4": (25, 480, 700, 730, 262), "ant5": (770, 410, 955, 960, 0), "ant6": (45, 720, 725, 980, 90)},
         "calathea_orbifolia_01": {"cal1": (40, 20, 420, 465, 0), "cal2": (460, 15, 875, 435, 0), "cal3": (40, 520, 420, 955, 0), "cal4": (460, 515, 875, 930, 0)},
         "weed_plant_02": {"weed1": (235, 0, 690, 290, 270), "weed2": (145, 485, 670, 780, 262)},
         "periwinkle_plant": {"per1": (335, 800, 610, 965, 63), "bloom1": (280, 240, 525, 495, 0), "bloom2": (790, 600, 965, 780, 0)},
         "pachira_aquatica_01": {"pac1": (30, 45, 470, 545, 0), "pac2": (480, 40, 880, 470, 0), "pac3": (15, 460, 470, 965, 0), "pac4": (480, 455, 905, 890, 0)},
         "grass_medium_02": {"blade1": (30, 15, 175, 965, 0), "blade2": (145, 160, 305, 965, 0), "blade3": (355, 220, 410, 725, 0), "blade4": (660, 160, 830, 890, 0), "blade5": (850, 20, 990, 985, 0), "dry1": (450, 50, 620, 810, 0)}}


@lru_cache(None)
def leaf(name):
    sheet = next(k for k, v in SHEET.items() if name in v)
    x0, y0, x1, y1, turn = SHEET[sheet][name]
    parts = A.masked(sheet, A.load(sheet))
    im = max((q[4] for q in parts), key=lambda i: (np.array(i)[..., 3] < 128).mean())
    k = im.width / 1000
    im = im.crop([round(v * k) for v in (x0, y0, x1, y1)])
    a = np.array(im)
    from scipy import ndimage
    lab, n = ndimage.label(a[..., 3] > 128)                                  # only the biggest piece: scraps of the neighbours go
    if n:
        big = 1 + int(np.argmax(ndimage.sum_labels(np.ones_like(lab), lab, range(1, n + 1))))
        a[..., 3] = np.where(lab == big, 255, 0)
    im = Image.fromarray(a, "RGBA")
    if turn:
        im = im.rotate(turn, expand=True, resample=Image.BICUBIC)
    return im.crop(im.getchannel("A").getbbox())


def tone(im, light=1.0, colour=(1, 1, 1), sat=1.0):
    a = np.array(im.convert("RGBA")).astype(float)
    g = a[..., :3].mean(2, keepdims=True)
    a[..., :3] = (g + (a[..., :3] - g) * sat) * np.array(colour) * light
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def put(sheet, name, x, y, ang, size, light, wide=1.0, colour=(1, 1, 1), stem=True, shadow=True):
    """Lay one leaf on the sheet: its stem at (x, y), its tip `size` away in direction ang (0 = up, clockwise)."""
    q = leaf(name)
    h = max(4, round(size))
    w = max(3, round(size * q.width / q.height * wide))
    q = tone(q.resize((w, h), Image.LANCZOS), light, colour)
    can = Image.new("RGBA", (2 * h + 2 * w, 2 * h + 2 * w))
    c = can.width // 2
    can.paste(q, (c - w // 2, c - h if stem else c - h // 2))
    can = can.rotate(-ang, resample=Image.BICUBIC)
    if shadow:
        s = Image.new("RGBA", can.size, (10, 16, 6, 0))
        s.putalpha(can.getchannel("A").filter(ImageFilter.GaussianBlur(size * .05)).point(lambda v: v * .55))
        sheet.paste(Image.composite(Image.new("RGBA", can.size, (10, 16, 6, 255)), Image.new("RGBA", can.size), Image.new("L", can.size)), (0, 0), Image.new("L", can.size)) if False else None
        base = Image.new("RGBA", sheet.size)
        base.paste(s, (round(x - c + size * .04), round(y - c + size * .06)))
        only = np.array(sheet.getchannel("A"))                               # shade falls on leaves below, never on the empty air
        b = np.array(base)
        b[..., 3] = np.where(only > 100, b[..., 3], 0)
        sheet.alpha_composite(Image.fromarray(b, "RGBA"))
    lay = Image.new("RGBA", sheet.size)
    lay.paste(can, (round(x - c), round(y - c)))
    sheet.alpha_composite(lay)


def cut(sheet, w, h, tight=False):
    """Down to size, with hard edges."""
    a = np.array(sheet).astype(float)
    al = a[..., 3:] / 255
    k = sheet.width // w, sheet.height // h
    f = lambda q: q.reshape(h, k[1], w, k[0], -1).mean((1, 3))  # noqa: E731
    rgb, m = f(a[..., :3] * al) / np.maximum(f(al), 1e-3), f(al)
    return Image.fromarray(np.concatenate((rgb, np.where(m > .42, 255, 0)), 2).clip(0, 255).astype(np.uint8), "RGBA")


def ball(names, seed=1, n=150, size=(150, 240), colour=(1, 1, 1), blooms=0, edge=.96):
    """A bush full of leaves: dark ones deep inside, bright ones on top."""
    r, W = random.Random(seed), 1024
    im = Image.new("RGBA", (W, W))
    ImageDraw.Draw(im).ellipse((W * .3, W * .3, W * .7, W * .7), fill=(34, 48, 18, 255))      # shade behind the leaves: nobody sees through the middle
    for i in range(n):
        t = i / n
        q = math.sqrt(r.random()) * (.60 - .12 * t)
        a = r.uniform(0, math.tau)
        dx, dy = math.cos(a) * q, math.sin(a) * q * .92
        s = r.uniform(*size) * (1.12 - .3 * t)
        ang = math.degrees(math.atan2(dx, .22 - dy)) + r.uniform(-38, 38)
        x, y = W / 2 + dx * W * .62, W / 2 + dy * W * .62
        ex, ey = x + math.sin(math.radians(ang)) * s, y - math.cos(math.radians(ang)) * s
        far = math.hypot(ex - W / 2, ey - W / 2) / (W / 2 * edge)
        if far > 1:                                                          # too long for the ball: pull it in
            x, y = x - (ex - W / 2) * (1 - 1 / far), y - (ey - W / 2) * (1 - 1 / far)
        put(im, r.choice(names), x, y, ang, s, (.42 + .78 * t) * (1.08 - .35 * dy) * r.uniform(.88, 1.12), colour=colour)
    for i in range(n // 9):                                                   # and the middle, which looks at you
        a, q = i * 2.4, math.sqrt((i + .3) / (n // 9)) * .25
        put(im, r.choice(names), W / 2 + math.cos(a) * q * W, W / 2 + math.sin(a) * q * W, math.degrees(math.atan2(math.cos(a), .5 - math.sin(a))) + r.uniform(-60, 60), r.uniform(*size) * .8, r.uniform(.92, 1.2), stem=False, colour=colour)
    for i in range(blooms):
        a, q = i * 2.4 + r.uniform(-.3, .3), math.sqrt((i + .5) / blooms) * .36
        put(im, r.choice(("bloom1", "bloom2")), W / 2 + math.cos(a) * q * W, W / 2 + math.sin(a) * q * W, r.uniform(0, 360), r.uniform(74, 104), 1.08, stem=False, colour=(1.15, .55, .62))
    return cut(im, 256, 256)


def single(name, w, h, wide=1.0, light=1.0, colour=(1, 1, 1)):
    im = leaf(name)
    q = tone(im, light, colour).resize((min(w * 4, round(w * 4 * wide)), h * 4), Image.LANCZOS)
    s = Image.new("RGBA", (w * 4, h * 4))
    s.paste(q, ((w * 4 - q.width) // 2, 0))
    return cut(s, w, h)


def frond(seed=1, w=128, h=256, light=1.0, colour=(1, 1, 1)):
    """Palm frond: long narrow leaflets on both sides of a rib."""
    r, W, Hh = random.Random(seed), w * 4, h * 4
    im = Image.new("RGBA", (W, Hh))
    for i in range(44):
        t = i / 43
        y = Hh * (.97 - .86 * t)
        ln = Hh * .24 * math.sin(math.pi * min(1, .16 + .80 * t)) ** .7 + 30
        for s in (-1, 1):
            put(im, r.choice(("blade3", "blade5")), W / 2, y, s * (66 - 40 * t + r.uniform(-7, 7)), ln * r.uniform(.9, 1.06), light * r.uniform(.8, 1.15), 1.15, colour, shadow=False)
    put(im, "blade3", W / 2, Hh * .995, 0, Hh * .93, light * 1.15, .16, colour, shadow=False)
    return cut(im, w, h)


def tuft(seed, names, n, w=128, h=128, colour=(1, 1, 1), light=1.0, ln=(.6, 1.0), spread=26, wide=1.0):
    r = random.Random(seed)
    im = Image.new("RGBA", (w * 4, h * 4))
    for i in range(n):
        u = r.uniform(-1, 1)
        put(im, r.choice(names), w * 2 + u * w * .62, h * 4 - 2, u * spread + r.uniform(-9, 9), h * 4 * r.uniform(*ln) * .93, light * (.55 + .6 * i / n) * r.uniform(.9, 1.1), wide, colour, shadow=False)
    return cut(im, w, h)


def creeper(seed=1, w=128, h=256, names=("pac2", "pac4", "ant1", "per1"), light=1.0):
    r = random.Random(seed)
    im = Image.new("RGBA", (w * 4, h * 4))
    for i in range(6):
        x, y, end = w * 4 * r.uniform(.14, .86), 0, h * 4 * r.uniform(.55, .97)
        ph = r.uniform(0, 6)
        while y < end:
            put(im, r.choice(names), x + math.sin(y / 90 + ph) * 14, y, 180 + r.choice((-1, 1)) * r.uniform(25, 75), r.uniform(60, 104) * (1.1 - .4 * y / end), light * r.uniform(.65, 1.1))
            y += r.uniform(22, 40)
    return cut(im, w, h)


def lily():
    im = Image.new("RGBA", (512, 512))
    for x, y, s, a in ((160, 170, 290, 20), (384, 140, 210, 200), (350, 370, 260, 120), (120, 404, 190, 290)):
        q = leaf("cal2")
        q = tone(q.crop((0, 0, q.width, round(q.height * .93))).resize((s, s), Image.LANCZOS), 1.25, (1, 1.05, .8), .9).rotate(a, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(q, (max(0, min(511 - q.width, x - q.width // 2)), max(0, min(511 - q.height, y - q.height // 2))))
    put(im, "bloom1", 352, 360, 0, 74, 1.25, stem=False, colour=(1.1, 1.3, 1.15))
    return cut(im, 128, 128)


# ------------------------------------------------------------------ surfaces
def surface(name, w=256, h=256, light=1.0, colour=(1, 1, 1), sat=1.0, part=(0, 0, 1, 1), turn=0, sharp=1.25):
    """A photo texture at game size; part = the piece of it to use, turn = quarter turns."""
    im = A.photo(name)
    if part != (0, 0, 1, 1):
        im = im.crop([round(v * im.width) for v in part])
    if turn:
        im = im.rotate(90 * turn, expand=True)
    im = tone(im.resize((w, h), Image.LANCZOS), light, colour, sat).convert("RGB")
    return ImageEnhance.Sharpness(im).enhance(sharp)


def blend(a, b, seed=1, share=.5, soft=.25, scale=4):
    """Two surfaces mixed in patches that repeat without a seam."""
    n = a.width
    t = np.arange(n) / n * math.tau
    x, y = np.meshgrid(t, np.arange(a.height) / a.height * math.tau)
    r = random.Random(seed)
    q = sum(np.sin(r.randint(-k, k) * x + r.choice((1, 2, 3)) * r.randint(0, k) * y + r.uniform(0, 6)) / k ** .6 for k in range(1, scale + 4) for _ in range(3))
    q = (q - q.min()) / np.ptp(q)
    A_, B_ = np.array(a).astype(float), np.array(b.resize(a.size)).astype(float)
    q = q + (B_.mean(2) - A_.mean(2)) / 400                                   # the brighter grains win at the border
    m = np.clip((q - (1 - share)) / soft + .5, 0, 1)[..., None]
    return Image.fromarray((A_ * (1 - m) + B_ * m).clip(0, 255).astype(np.uint8))


GREEN = (.92, 1.12, .62)
SKINS = {
    "leaves": lambda: ball(("pac1", "pac2", "pac3", "pac4", "ant2", "pac1"), 1, 150, (190, 290), (1.0, 1.32, .8)),
    "leaves2": lambda: ball(("ant1", "ant2", "ant6", "per1", "weed1", "ant5"), 5, 190, (150, 240), (1.08, 1.25, .8)),
    "flower": lambda: ball(("cal1", "cal2", "cal4", "ant2", "cal3"), 9, 120, (150, 230), (1.0, 1.12, .85), 12),
    "frond": lambda: frond(1, light=1.0, colour=(.85, 1.05, .62)), "frondd": lambda: frond(4, light=1.05, colour=(1.35, 1.0, .62)),
    "fern": lambda: single("fern2", 128, 256, 1.0, 1.25, (.95, 1.1, .85)), "banana": lambda: single("ant4", 128, 256, .95, 1.45, (.95, 1.12, .75)),
    "grass": lambda: tuft(1, ("blade1", "blade2", "blade3", "blade5", "blade4"), 54, colour=(.88, 1.12, .60), light=.95, spread=24, wide=1.35, ln=(.45, .98)),
    "reed": lambda: tuft(3, ("blade1", "blade5", "blade3", "dry1"), 26, colour=(1.0, 1.05, .66), light=1.05, ln=(.7, 1.02), spread=12),
    "vine": lambda: creeper(light=1.25), "vine2": lambda: creeper(6, light=1.45), "lily": lily,
    "bark": lambda: surface("bark_brown_02", 128, 256, .95, part=(.25, 0, .75, 1)), "bark2": lambda: surface("japanese_hackberry_bark", 128, 256, .82, part=(0, 0, .5, 1)),
    "rock": lambda: surface("rock_boulder_dry", 256, 256, .8), "mossy": lambda: blend(surface("rock_boulder_dry", 256, 256, .62), surface("mossy_rock", 256, 256, 1.0), 3, .7),
    "wood": lambda: surface("brown_planks_09", 128, 128, .85), "plank1": lambda: surface("weathered_brown_planks", 128, 128, 1.1, part=(0, 0, .5, .5)), "oldwood": lambda: surface("old_planks_02", 128, 128, 1.1),
    "rust": lambda: surface("rusty_corrugated_iron", 128, 128, 1.2, sat=.7), "tyre": None}


def dyed(name, rgb, w, h, part=(0, 0, 1, 1), turn=0, keep=0.0, contrast=1.0):
    """A photo in another colour: its light and dark stay, its own colour goes (but for the share `keep`)."""
    a = np.array(surface(name, w, h, part=part, turn=turn)).astype(float)
    g = a.mean(2, keepdims=True)
    g = 1 + (g / g.mean() - 1) * contrast
    return Image.fromarray((g * np.array(rgb, float) * (1 - keep) + a * keep).clip(0, 255).astype(np.uint8))


def _cloth(rgb, seed=1, w=128, h=128, pattern=None):
    if pattern == "stripes":
        return dyed("hessian_230", tuple(v * .8 + 30 for v in rgb), w, h, (0, 0, .5, .5), contrast=.8)
    return dyed("hessian_230", rgb, w, h, (0, 0, .35, .35), contrast=1.1)


def _wood(rgb=(138, 100, 62), planks=4, seed=1, w=128, h=128, nails=True):
    return dyed("weathered_brown_planks" if planks > 2 else "rough_wood", rgb, w, h, (0, 0, .5, .5), keep=.3, contrast=.9)


def _paint(rgb, seed=1, w=64, h=64, rust=0.0, lines=(), amount=5):
    if min(w, h) < 32:
        return Image.new("RGB", (w, h), tuple(rgb))
    im = dyed("green_metal_rust" if rust else "blue_metal_plate", rgb, w, h, (0, 0, .5, .5), keep=.25 if rust else 0, contrast=.8 if rust else .5)
    d = ImageDraw.Draw(im, "RGBA")
    for y in lines:
        d.line((0, y * h, w, y * h), fill=(0, 0, 0, 90), width=2), d.line((0, y * h + 2, w, y * h + 2), fill=(255, 255, 255, 60))
    return im


def kept(name, f):
    """Pictures made of hundreds of leaves are painted once and kept next to the scans, until this file changes."""
    import hashlib
    from pathlib import Path
    at = A.STORE / "baked" / f"{name}_{hashlib.md5(Path(__file__).read_bytes()).hexdigest()[:10]}.png"

    def get():
        if not at.exists():
            at.parent.mkdir(exist_ok=True)
            for old in at.parent.glob(f"{name}_??????????.png"):
                old.unlink()
            f().save(at)
        return Image.open(at).copy()
    return get


def install():
    """Let shapes.py use the photographs."""
    import shapes as SH
    import skins as K
    K.cloth, K.wood, K.paint = _cloth, _wood, _paint
    for k, f in SKINS.items():
        if f:
            SH.PICS[k] = (kept(k, f),)
    SH.pic.cache_clear()


def skybox(folder, name, photo, sun, size=256, haze=(236, 214, 178), light=1.0, wash=0.0):
    """Six pictures from a photographed sky (Poly Haven, assets/skies), turned so that its sun stands where the light comes from.
    sun: direction towards the sun. Along the horizon lies dust in the colour `haze`."""
    import math
    im = Image.open(A.STORE / "skies" / f"{photo}.jpg").convert("RGB").resize((2048, 1024), Image.LANCZOS)
    a = np.array(im).astype(float)
    g = np.array(im.resize((256, 128), Image.BOX).convert("L"))[:62]
    su = np.unravel_index(np.argmax(g), g.shape)[1] / 256
    turn = su + math.atan2(sun[1], sun[0]) / math.tau                                          # the picture runs clockwise
    folder.mkdir(parents=True, exist_ok=True)
    k = 2
    s, t = np.meshgrid((np.arange(size * k) + .5) / (size * k) * 2 - 1, 1 - (np.arange(size * k) + .5) / (size * k) * 2)
    o = np.ones_like(s)
    for suf, v in {"rt": (o, -s, t), "lf": (-o, s, t), "bk": (s, o, t), "ft": (-s, -o, t), "up": (-t, -s, o), "dn": (t, -s, -o)}.items():
        d = np.stack(v, -1)
        d /= np.linalg.norm(d, axis=-1, keepdims=True)
        el = np.arcsin(d[..., 2])
        U = ((turn - np.arctan2(d[..., 1], d[..., 0]) / math.tau) % 1) * 2048
        V = np.clip((.5 - np.maximum(el, 0) / math.pi) * 1024, 0, 1022)
        i, j = np.floor(U).astype(int), np.floor(V).astype(int)
        fu, fv = (U - i)[..., None], (V - j)[..., None]
        c = (a[j, i % 2048] * (1 - fu) + a[j, (i + 1) % 2048] * fu) * (1 - fv) + (a[j + 1, i % 2048] * (1 - fu) + a[j + 1, (i + 1) % 2048] * fu) * fv
        q = np.clip(1 - el / .30, 0, 1)[..., None] ** 1.6 * .8
        c = c * (1 - wash) + np.array((176, 206, 232.)) * wash                                # paler, as over a dusty town
        c = c * light * (1 - q) + np.array(haze, float) * q
        Image.fromarray(c.clip(0, 255).astype(np.uint8)).resize((size, size), Image.BOX).save(folder / f"{name}{suf}.tga")
