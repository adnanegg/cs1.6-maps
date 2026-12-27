"""Texture painters shared by the maps."""
import random
from PIL import Image, ImageChops, ImageDraw
from mapkit import label, noisy, text  # noqa: F401

SPECIAL = {"CLIP": (160, 60, 160), "NULL": (0, 60, 200), "AAATRIGGER": (230, 120, 0), "sky": (120, 180, 230), "ORIGIN": (0, 200, 120), "HINT": (0, 200, 200), "SKIP": (200, 200, 0)}
WALL_SCALE = 3.2        # wall textures are 160 px = 512 units


def special():
    return {k: Image.new("RGB", (64, 64), v) for k, v in SPECIAL.items()}


def flats(table):
    return {k: noisy(64, 64, rgb, grain) for k, (rgb, grain) in table.items()}


def grid(size, step, sigma, *colours):
    """Checked tiles with joints."""
    img = noisy(size, size, colours[0], sigma)
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, size, step):
        for y in range(0, size, step):
            c = colours[(x + y) // step % len(colours)]
            if c != colours[0]:
                img.paste(noisy(step, step, c, sigma), (x, y))
    for k in range(0, size, step):
        d.line((k, 0, k, size), fill=(0, 0, 0, 80))
        d.line((0, k, size, k), fill=(0, 0, 0, 80))
    return img


def wall(rgb, band, base=0, line=None, tile=0, sigma=10):
    """Wall for one floor level: a painted base starting at height `base`, an optional stripe, plain above."""
    img, rnd = noisy(160, 160, rgb, sigma, 1.0), random.Random(sum(rgb) + base)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(24):
        x, y, w = rnd.randrange(150), rnd.randrange(130), rnd.randint(8, 30)
        d.rectangle((x, y, x + w, y + rnd.randint(2, 6)), fill=(0, 0, 0, rnd.randint(6, 20)))
    img.paste(noisy(160, 18, band, 8), (0, 142))
    if line:
        d.rectangle((0, 134, 159, 139), fill=(*line, 255))
    if tile:
        for k in range(0, 160, tile):
            d.line((k, 0, k, 159), fill=(0, 0, 0, 45))
            d.line((0, k, 159, k), fill=(0, 0, 0, 45))
    return ImageChops.offset(img, 0, -round(base / WALL_SCALE))


def boards(rgb, step=16, seed=2, upright=False):
    img, rnd = noisy(64, 64, rgb, 12), random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(0, 64, step):
        d.rectangle((0, y, 63, y + step - 1), fill=(0, 0, 0, rnd.randint(0, 40)))
        d.line((0, y, 63, y), fill=(0, 0, 0, 130))
    return img.transpose(Image.ROTATE_90) if upright else img


def plates(rgb, step=32, rust=None, seed=1):
    """Riveted steel."""
    img, rnd = noisy(128, 128, rgb, 10), random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    if rust:
        for _ in range(16):
            x, y, w = rnd.randrange(128), rnd.randrange(128), rnd.randint(6, 26)
            d.ellipse((x, y, x + w, y + rnd.randint(10, 40)), fill=(*rust, rnd.randint(30, 90)))
    for x in range(0, 128, step * 2):
        for y in range(0, 128, step):
            o = (y // step % 2) * step
            d.rectangle((x + o, y, x + o + step * 2 - 1, y + step - 1), outline=(0, 0, 0, 110))
            for k in range(4, step * 2, 12):
                d.point((x + o + k, y + 3), fill=(255, 255, 255, 90))
    return img


def bricks(rgb, joint, w=32, h=16):
    img, rnd = noisy(128, 128, joint, 6), random.Random(4)
    for r, y in enumerate(range(0, 128, h)):
        for x in range(-w, 128, w):
            shade = rnd.randint(-16, 16)
            c = tuple(v + shade for v in rgb)
            img.paste(noisy(w - 2, h - 2, c, 8), (x + (r % 2) * w // 2, y))
    return img


def liquid(rgb, seed=1):
    """64 px surface for real water; name it with a leading "!". The engine ripples it."""
    img, rnd = noisy(64, 64, rgb, 14, 2.0), random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(14):
        x, y, w = rnd.randrange(64), rnd.randrange(64), rnd.randint(8, 22)
        d.arc((x, y, x + w, y + w // 2), 180, 340, fill=(255, 255, 255, 60))
    return img


def stripes(a=(220, 178, 30), b=(34, 32, 30), width=16):
    img = Image.new("RGB", (64, 64))
    img.putdata([a if (x + y) // width % 2 else b for y in range(64) for x in range(64)])
    return img


def ladder(rail, rung, back=(40, 40, 46)):
    img = noisy(64, 64, back, 6)
    d = ImageDraw.Draw(img)
    for x in (4, 50):
        d.rectangle((x, 0, x + 9, 63), fill=rail)
    for y in (6, 38):
        d.rectangle((4, y, 59, y + 10), fill=rung, outline=tuple(v // 2 for v in rung))
    return img


def crate(rgb, mark=None):
    img = boards(rgb, 16)
    d = ImageDraw.Draw(img)
    dark = tuple(int(v * .6) for v in rgb)
    d.rectangle((0, 0, 63, 63), outline=dark, width=5)
    d.line((4, 4, 59, 59), fill=dark, width=4)
    return text(img, [(mark, 14, 32)], (250, 240, 220)) if mark else img


def rat(fur=(132, 122, 116)):
    img = noisy(64, 64, fur, 12)
    d = ImageDraw.Draw(img)
    for x in (18, 46):
        d.ellipse((x - 7, 16, x + 7, 30), fill=(10, 10, 10))
        d.ellipse((x - 4, 18, x, 22), fill=(255, 255, 255))
    d.ellipse((26, 36, 38, 46), fill=(236, 140, 150))
    for s in (-1, 1):
        for k in (0, 6):
            d.line((32 + s * 8, 42 + k, 32 + s * 28, 38 + k * 2), fill=(230, 230, 230))
    d.rectangle((28, 48, 36, 58), fill=(250, 250, 240))
    return img


def site(letter, name, bg=(238, 234, 220), fg=(176, 36, 28)):
    return label(128, 128, bg, [(letter, 84, 54), (name, 14, 108)], fg, fg)
