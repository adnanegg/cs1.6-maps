"""Painted pictures for the models. Everything is drawn here, stroke by stroke."""
import math
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 3       # everything is painted three times too large and shrunk: soft edges


def shade(rgb, k):
    return tuple(max(0, min(255, int(v * k))) for v in rgb)


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def grain(w, h, rgb, amount=12, blur=.8, seed=1, stretch=(1, 1)):
    r = np.random.default_rng(seed)
    n = np.zeros((h, w))
    for k, a in ((1, .5), (2, .7), (4, .9), (8, 1.0), (16, 1.0)):
        a0 = r.normal(size=(max(2, h // (k * stretch[1])), max(2, w // (k * stretch[0]))))
        n += a * np.array(Image.fromarray((a0 * 40 + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 40
    n = (n - n.mean()) / n.std() * amount
    return Image.fromarray((np.array(rgb)[None, None] + n[..., None]).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))


def clear(w, h):
    return Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))


def done(img):
    w, h = img.width // S, img.height // S
    a = np.array(img).astype(float)
    k = a[..., 3:] / 255
    small = (a[..., :3] * k).reshape(h, S, w, S, 3).mean((1, 3))
    al = k.reshape(h, S, w, S, 1).mean((1, 3))
    rgb = small / np.maximum(al, 1e-3)
    return Image.fromarray(np.concatenate([rgb, (al > .45) * 255.], 2).clip(0, 255).astype(np.uint8), "RGBA")


def leaf(d, x, y, ang, ln, wd, rgb, rib=True, tip=.6, droop=0.0):
    """One leaf from its stalk (x, y); the two halves catch the light differently."""
    n, up, lo, mid = 9, [], [], []
    for i in range(n + 1):
        t = i / n
        a = ang + droop * t
        cx, cy = x + math.cos(a) * ln * t, y - math.sin(a) * ln * t
        w = wd * math.sin(math.pi * min(1, t ** tip)) ** .8 * .5 if 0 < t < 1 else 0
        px, py = math.sin(a) * w, math.cos(a) * w
        mid.append((cx, cy)), up.append((cx - px, cy - py)), lo.append((cx + px, cy + py))
    d.polygon(up + mid[::-1], fill=(*shade(rgb, 1.18), 255))
    d.polygon(lo + mid[::-1], fill=(*shade(rgb, .84), 255))
    if rib:
        d.line(mid, fill=(*shade(rgb, 1.42), 255), width=max(1, int(wd * .06)))


GREEN = ((46, 92, 34), (58, 110, 40), (38, 78, 34), (74, 124, 44), (90, 136, 52))


def foliage(seed=1, greens=GREEN, n=150, size=(30, 46), w=256, h=256, spread=.47, flowers=None):
    """A bunch of leaves around a twig: the card every crown is made of. Dark inside, bright outside."""
    img, r = clear(w, h), random.Random(seed)
    d = ImageDraw.Draw(img)
    W, H = w * S, h * S
    for _ in range(9):
        a = r.uniform(0, math.tau)
        d.line((W / 2, H / 2, W / 2 + math.cos(a) * W * .4, H / 2 + math.sin(a) * H * .4), fill=(60, 46, 30, 255), width=2 * S)
    spots = []
    for _ in range(n):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        wob = .78 + .22 * math.sin(a * 3 + seed) * math.cos(a * 2 + seed * 2)
        spots.append((q * wob, a))
    for q, a in sorted(spots, key=lambda t: t[0] + r.uniform(-.25, .25)):
        x, y = W / 2 + math.cos(a) * q * W * spread * .86, H / 2 - math.sin(a) * q * H * spread * .86
        k = .50 + .52 * q + .22 * math.sin(a) + r.uniform(-.1, .1)
        ln = r.uniform(*size) * S * .8
        leaf(d, x - math.cos(a) * ln * .5, y + math.sin(a) * ln * .5, a + r.uniform(-.9, .9), ln, ln * .46, shade(r.choice(greens), k))
    for _ in range(flowers[1] if flowers else 0):
        a, q = r.uniform(0, math.tau), r.uniform(.4, .9)
        x, y = W / 2 + math.cos(a) * q * W * .38, H / 2 - math.sin(a) * q * H * .38
        for i in range(5):
            leaf(d, x, y, a + i * math.tau / 5, 13 * S, 9 * S, flowers[0], False)
        d.ellipse((x - 2 * S, y - 2 * S, x + 2 * S, y + 2 * S), fill=(240, 214, 90, 255))
    return done(img)


def frond(seed=1, rgb=(66, 118, 44), w=128, h=256, n=30, wide=.47, drop=.5):
    """Feathered frond, stalk at the bottom."""
    img, r = clear(w, h), random.Random(seed)
    d, W, H = ImageDraw.Draw(img), w * S, h * S
    for i in range(n):
        t = i / n
        y = H * (.97 - .93 * t)
        ln = W * wide * math.sin(math.pi * (.12 + .86 * t) ** .8) ** .7 * 1.04
        for s in (0, 1):
            a = drop + r.uniform(-.07, .07)
            leaf(d, W / 2, y, a if s == 0 else math.pi - a, ln, H * .042 + 3 * S, shade(rgb, r.uniform(.72, 1.2)), False, .5, -.25 if s == 0 else .25)
    d.line((W / 2, H, W / 2, H * .04), fill=(*shade(rgb, 1.35), 255), width=3 * S)
    return done(img)


def bigleaf(seed=1, rgb=(72, 132, 50), w=128, h=256):
    """One banana leaf with torn edges."""
    img, r = clear(w, h), random.Random(seed)
    d, W, H = ImageDraw.Draw(img), w * S, h * S
    for i in range(46):
        t = i / 46
        y, ln = H * (.93 - .90 * t), W * .47 * math.sin(math.pi * (.06 + .93 * t) ** .75) ** .55
        if r.random() < .09:
            continue
        for s in (0, 1):
            k = r.uniform(.86, 1.1) * (1.08 if s else .88)
            a = .42
            leaf(d, W / 2, y, a if s == 0 else math.pi - a, ln, H * .05, shade(rgb, k), False, .35)
    d.line((W / 2, H, W / 2, H * .03), fill=(*shade(rgb, 1.5), 255), width=5 * S)
    return done(img)


def grass(seed=1, rgb=(86, 122, 48), w=128, h=128, n=70, reed=False):
    img, r = clear(w, h), random.Random(seed)
    d, W, H = ImageDraw.Draw(img), w * S, h * S
    for i in range(n):
        x = W * r.uniform(.12, .88)
        ln = H * r.uniform(.45, .96)
        a = math.pi / 2 + (x / W - .5) * -1.1 + r.uniform(-.3, .3)
        leaf(d, x * .6 + W * .2, H, a, ln, (5 if reed else 6) * S, shade(rgb, r.uniform(.6, 1.25)), False, .35, r.uniform(-.5, .5))
    if reed:
        for _ in range(6):
            x, y = W * r.uniform(.2, .8), H * r.uniform(.06, .3)
            d.line((x, H, x, y), fill=(110, 120, 60, 255), width=2 * S)
            d.rounded_rectangle((x - 3 * S, y, x + 3 * S, y + 24 * S), 3 * S, fill=(104, 66, 36, 255))
    return done(img)


def creeper(seed=1, rgb=(56, 104, 40), w=128, h=256):
    """Hanging vines with leaves."""
    img, r = clear(w, h), random.Random(seed)
    d, W, H = ImageDraw.Draw(img), w * S, h * S
    for k in range(7):
        x, ln = W * (.08 + .14 * k), H * r.uniform(.5, .99)
        ph = r.uniform(0, 6)
        pts = [(x + math.sin(ph + i * .5) * 4 * S, ln * i / 20) for i in range(21)]
        d.line(pts, fill=(70, 62, 36, 255), width=2 * S)
        for px, py in pts[::1]:
            for s in (-1, 1):
                if r.random() < .8:
                    leaf(d, px, py, -math.pi / 2 + s * r.uniform(.5, 1.2), r.uniform(12, 22) * S, 9 * S, shade(rgb, r.uniform(.6, 1.3)))
    return done(img)


def bark(seed=1, rgb=(96, 76, 54), moss=.35, w=128, h=256):
    img = grain(w, h, rgb, 15, .5, seed, (1, 5))
    d, r = ImageDraw.Draw(img, "RGBA"), random.Random(seed)
    for _ in range(70):
        x, y, ln = r.randrange(w), r.randrange(-40, h), r.randint(20, 90)
        pts = [(x + math.sin(i * .9 + x) * 2.2, y + ln * i / 6) for i in range(7)]
        d.line(pts, fill=(*shade(rgb, .45), r.randint(70, 170)), width=r.choice((1, 1, 2)))
        d.line([(a + 1.5, b) for a, b in pts], fill=(*shade(rgb, 1.5), 60), width=1)
    if moss:
        g = np.array(grain(w, h, (128, 128, 128), 40, 1.5, seed + 7), float)[..., 0]
        k = ((g - 128 - 40 * (1 - 2 * moss)) / 26).clip(0, .85)[..., None]
        img = Image.fromarray((np.array(img) * (1 - k) + np.array(grain(w, h, (74, 104, 44), 16, .5, seed + 9)) * k).astype(np.uint8))
    return img


def rockface(seed=1, rgb=(124, 118, 106), moss=.3, w=256, h=256):
    img = grain(w, h, rgb, 17, .5, seed)
    d, r = ImageDraw.Draw(img, "RGBA"), random.Random(seed)
    for _ in range(22):
        x, y, a = r.randrange(w), r.randrange(h), r.uniform(-.5, 1.2)
        pts = [(x, y)]
        for _ in range(r.randint(3, 7)):
            a += r.uniform(-.7, .7)
            pts.append((pts[-1][0] + math.cos(a) * 14, pts[-1][1] + math.sin(a) * 14))
        d.line(pts, fill=(20, 18, 14, 120), width=2)
        d.line([(p + 1, q + 2) for p, q in pts], fill=(255, 250, 230, 46), width=1)
    if moss:                    # grows on top: the top of the picture is the top of the stone
        g = np.array(grain(w, h, (128, 128, 128), 34, 1.2, seed + 3), float)[..., 0]
        up = np.linspace(60, -70, h)[:, None]
        k = ((g - 128 + up - 40 * (1 - 2 * moss)) / 30).clip(0, .9)[..., None]
        img = Image.fromarray((np.array(img) * (1 - k) + np.array(grain(w, h, (82, 112, 46), 18, .5, seed + 5)) * k).astype(np.uint8))
    return img


def wood(rgb=(138, 100, 62), planks=4, seed=1, w=128, h=128, nails=True):
    """Boards running along the width."""
    out, r = Image.new("RGB", (w, h)), random.Random(seed)
    ph = h // max(1, planks)
    for i in range(max(1, planks)):
        c = shade(rgb, r.uniform(.86, 1.12))
        b = grain(w, ph, c, 9, .4, seed * 31 + i, (7, 1))
        d = ImageDraw.Draw(b, "RGBA")
        for _ in range(5):
            y = r.randrange(ph)
            d.line([(x, y + math.sin(x * .05 + y) * 2) for x in range(0, w + 8, 8)], fill=(*shade(c, .6), 80))
        if planks > 1:
            d.line((0, 0, w, 0), fill=(255, 240, 210, 70)), d.line((0, ph - 1, w, ph - 1), fill=(0, 0, 0, 170), width=2)
            if nails:
                for x in (5, w - 6):
                    d.ellipse((x - 1, ph // 2 - 1, x + 1, ph // 2 + 1), fill=(40, 34, 30, 220))
        out.paste(b, (0, i * ph))
    return out


def rings(rgb=(176, 136, 88), w=64):
    img = grain(w, w, rgb, 7, .5, 4)
    d, c = ImageDraw.Draw(img), w / 2
    for i in range(9):
        q = c * (1 - i / 9)
        d.ellipse((c - q, c - q, c + q, c + q), outline=shade(rgb, .74 if i else .45), width=1 if i else 3)
    d.line((c, c, w * .9, w * .3), fill=shade(rgb, .5))
    return img


def cloth(rgb, seed=1, w=128, h=128, pattern=None):
    img = grain(w, h, rgb, 5, .3, seed)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, w, 4):
        d.line((x, 0, x, h), fill=(0, 0, 0, 12))
        d.line((0, x, w, x), fill=(255, 255, 255, 12))
    if pattern == "stripes":
        for x in range(0, w, 32):
            d.rectangle((x, 0, x + 9, h), fill=(255, 246, 224, 120))
            d.rectangle((x + 14, 0, x + 16, h), fill=(0, 0, 0, 60))
    if pattern == "check":
        for x in range(0, w, 32):
            d.rectangle((x, 0, x + 15, h), fill=(255, 255, 255, 40))
            d.rectangle((0, x, w, x + 15), fill=(0, 0, 0, 36))
    if pattern == "rug":
        for i, c in enumerate(((240, 220, 180), (60, 40, 60), (220, 160, 70))):
            d.rectangle((4 + i * 7, 4 + i * 7, w - 5 - i * 7, h - 5 - i * 7), outline=(*c, 255), width=3)
        for x in range(36, w - 30, 14):
            for y in range(36, h - 30, 14):
                d.polygon([(x, y - 5), (x + 5, y), (x, y + 5), (x - 5, y)], fill=(240, 220, 180, 220) if (x + y) // 14 % 2 else (220, 160, 70, 220))
    return img


def paint(rgb, seed=1, w=64, h=64, rust=0.0, lines=(), amount=5):
    """Painted metal with worn spots."""
    img = grain(w, h, rgb, amount, .5, seed)
    if rust:
        g = np.array(grain(w, h, (128, 128, 128), 36, 1, seed + 2), float)[..., 0]
        k = ((g - 128 - 46 * (1 - 2 * rust)) / 16).clip(0, 1)[..., None]
        img = Image.fromarray((np.array(img) * (1 - k) + np.array(grain(w, h, (120, 66, 36), 18, .4, seed + 4)) * k).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for y in lines:
        d.line((0, y * h, w, y * h), fill=(0, 0, 0, 90), width=2), d.line((0, y * h + 2, w, y * h + 2), fill=(255, 255, 255, 60))
    return img


def fuselage(rgb=(226, 226, 218), stripe=(58, 92, 150), w=256, h=256):
    """One section of the plane: u runs around the hull from the belly, v along it."""
    img = paint(rgb, 5, w, h, .28)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, w, 64):
        d.line((x, 0, x, h), fill=(0, 0, 0, 70))
    for y in range(0, h, 64):
        d.line((0, y, w, y), fill=(0, 0, 0, 80))
        for x in range(4, w, 8):
            d.point((x, y + 3), fill=(0, 0, 0, 130)), d.point((x, y - 3), fill=(0, 0, 0, 130))
    return img


def speckle(rgb, spots, seed=1, w=64, h=64, n=60, size=(2, 5), belly=None):
    """Animal hide: v = 1 is the belly."""
    img, r = grain(w, h, rgb, 8, .4, seed), random.Random(seed)
    if belly:
        a = np.array(img, float)
        k = (np.linspace(-1.6, 1.4, h)).clip(0, 1)[:, None, None]
        img = Image.fromarray((a * (1 - k) + np.array(belly)[None, None] * k).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(n):
        x, y, s = r.randrange(w), r.randrange(int(h * (.7 if belly else 1))), r.uniform(*size)
        d.ellipse((x, y, x + s, y + s * .8), fill=(*spots, 200))
    return img


def feather(rgb, tip, w=64, h=64):
    img = grain(w, h, rgb, 7, .4, 3)
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, h, 7):
        for x in range(-4 + y % 2 * 4, w, 9):
            d.arc((x, y, x + 9, y + 9), 0, 180, fill=(0, 0, 0, 70))
    if tip:
        for i, c in enumerate(tip):
            d.rectangle((w * (.55 + .22 * i), 0, w * (.55 + .22 * (i + 1)) + 1, h), fill=(*c, 215))
    return img


def screen():
    w, h = 64, 64
    img = Image.new("RGB", (w, h), (30, 46, 58))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 2):
        d.line((0, y, w, y), fill=(38, 58, 72))
    d.polygon([(6, 0), (26, 0), (8, 40), (0, 40), (0, 14)], fill=(84, 112, 126))
    return img


def ground(rgb=(104, 88, 54), litter=((126, 92, 44), (88, 74, 38), (74, 96, 40), (146, 116, 60)), n=520, seed=2, w=256, h=256, tufts=9, stones=0):
    """Forest floor for the map itself: it repeats without a seam."""
    base = np.array(grain(w // 2, h // 2, rgb, 13, .6, seed), np.uint8)
    base = np.concatenate([base, base[:, ::-1]], 1)
    base = np.concatenate([base, base[::-1]], 0)
    big, r = Image.fromarray(base).resize((w * S, h * S), Image.BICUBIC), random.Random(seed)
    d = ImageDraw.Draw(big)

    def around(f, x, y, *a):
        for dx in (-w * S, 0, w * S):
            for dy in (-h * S, 0, h * S):
                if -60 * S < x + dx < (w + 60) * S and -60 * S < y + dy < (h + 60) * S:
                    f(d, x + dx, y + dy, *a)
    for _ in range(stones):
        x, y, q, c = r.randrange(w * S), r.randrange(h * S), r.uniform(3, 8) * S, shade((134, 126, 110), r.uniform(.7, 1.1))
        around(lambda d, x, y: (d.ellipse((x - q, y - q * .7 + 2 * S, x + q, y + q * .8 + 2 * S), fill=shade(rgb, .5)), d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=c), d.ellipse((x - q * .6, y - q * .55, x + q * .4, y), fill=shade(c, 1.15))), x, y)
    for _ in range(n):
        around(leaf, r.randrange(w * S), r.randrange(h * S), r.uniform(0, 6.3), r.uniform(6, 13) * S, r.uniform(2.6, 5) * S, shade(r.choice(litter), r.uniform(.5, .88)))
    for _ in range(tufts):
        x, y, g = r.randrange(w * S), r.randrange(h * S), r.choice(GREEN)
        for k in range(8):
            around(leaf, x, y, r.uniform(0, 6.3), r.uniform(5, 10) * S, 2 * S, shade(g, r.uniform(.6, .95)), False)
    return big.resize((w, h), Image.LANCZOS)


def thicket(seed=4, w=256, h=256):
    """Wall of the jungle: trunks in the dark, leaves in front. Repeats sideways and upwards."""
    big, r = Image.new("RGB", (w * S, h * S), (12, 22, 12)), random.Random(seed)
    d = ImageDraw.Draw(big)
    W, H = w * S, h * S
    for _ in range(7):
        x, q, c = r.randrange(W), r.randint(5, 12) * S, shade((62, 50, 36), r.uniform(.5, .9))
        for dx in (-W, 0, W):
            d.rectangle((x + dx, 0, x + dx + q, H), fill=c)
            d.rectangle((x + dx + q * .6, 0, x + dx + q, H), fill=shade(c, .6))
    for i in range(700):
        k = i / 700
        x, y, a, ln = r.randrange(W), r.randrange(H), r.uniform(-2.6, -.5), r.uniform(16, 40) * S
        c = shade(r.choice(GREEN), .28 + .5 * k + r.uniform(-.08, .08))
        for dx in (-W, 0, W):
            for dy in (-H, 0, H):
                if -50 * S < x + dx < W + 50 * S and -50 * S < y + dy < H + 50 * S:
                    leaf(d, x + dx, y + dy, a, ln, ln * .4, c)
    return big.resize((w, h), Image.LANCZOS)
