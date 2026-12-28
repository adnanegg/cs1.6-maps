"""3alamat: funny pictures that mark the bombsites instead of a plain A or B. Drawn with simple shapes."""
import math
from PIL import Image, ImageDraw
from mapkit import noisy, text


def _teapot(d, c, k):
    d.ellipse((36, 34, 92, 82), fill=c, outline=k, width=3); d.polygon([(90, 52), (112, 34), (116, 40), (92, 70)], fill=c, outline=k)
    d.arc((18, 40, 50, 74), 90, 270, fill=k, width=6); d.rectangle((50, 28, 78, 36), fill=c, outline=k); d.ellipse((58, 18, 70, 29), fill=k)


def _boot(d, c, k):
    d.polygon([(44, 14), (74, 14), (74, 54), (108, 66), (110, 82), (44, 82)], fill=c, outline=k); d.rectangle((42, 80, 112, 88), fill=k)
    for y in (24, 34, 44): d.line((58, y, 74, y), fill=k, width=3)


def _fish(d, c, k):
    d.ellipse((22, 30, 88, 74), fill=c, outline=k, width=3); d.polygon([(82, 52), (112, 28), (112, 76)], fill=c, outline=k); d.ellipse((34, 42, 44, 52), fill=k); d.arc((50, 36, 70, 68), 270, 90, fill=k, width=3)


def _donut(d, c, k):
    d.ellipse((32, 16, 98, 82), fill=c, outline=k, width=3); d.ellipse((54, 38, 76, 60), fill=(240, 234, 216), outline=k, width=3)
    for i in range(11): a = i * 2.4; x, y = 65 + 23 * math.cos(a), 49 + 23 * math.sin(a); d.line((x, y, x + 5 * math.sin(a * 3), y + 5 * math.cos(a * 3)), fill=((250, 230, 80), (90, 200, 230), (255, 255, 255))[i % 3], width=3)


def _sock(d, c, k):
    d.polygon([(48, 12), (78, 12), (78, 52), (102, 70), (94, 88), (70, 84), (48, 62)], fill=c, outline=k); d.rectangle((48, 12, 78, 22), fill=(255, 255, 255), outline=k); d.ellipse((82, 68, 96, 82), fill=(240, 234, 216), outline=k)


def _cactus(d, c, k):
    for b in ((54, 14, 72, 84), (32, 38, 44, 62), (84, 28, 96, 54)): d.rounded_rectangle(b, 8, fill=c, outline=k, width=2)
    d.rectangle((40, 54, 56, 62), fill=c); d.rectangle((70, 46, 88, 54), fill=c); d.polygon([(44, 76), (82, 76), (76, 92), (50, 92)], fill=(190, 100, 60), outline=k)


def _key(d, c, k):
    d.ellipse((18, 32, 56, 70), fill=c, outline=k, width=3); d.ellipse((30, 44, 44, 58), fill=(240, 234, 216)); d.rectangle((54, 46, 112, 56), fill=c, outline=k); d.rectangle((92, 56, 98, 70), fill=c, outline=k); d.rectangle((104, 56, 110, 74), fill=c, outline=k)


def _bulb(d, c, k):
    d.ellipse((40, 12, 90, 62), fill=c, outline=k, width=3); d.rectangle((54, 60, 76, 80), fill=(150, 150, 156), outline=k)
    for y in (66, 73): d.line((54, y, 76, y), fill=k, width=2)
    d.line((58, 44, 65, 32, 72, 44), fill=k, width=2)


def _banana(d, c, k):
    d.chord((22, -30, 112, 80), 20, 160, fill=c, outline=k, width=3); d.chord((26, -44, 108, 60), 15, 165, fill=(240, 234, 216)); d.rectangle((20, 38, 30, 48), fill=k)


def _cheese(d, c, k):
    d.polygon([(20, 62), (96, 22), (110, 46), (110, 82), (20, 82)], fill=c, outline=k); d.line((20, 62, 110, 52), fill=k, width=2)
    for b in ((36, 66, 48, 78), (64, 60, 80, 76), (90, 62, 100, 72)): d.ellipse(b, fill=tuple(int(v * .75) for v in c), outline=k)


def _chicken(d, c, k):
    d.ellipse((30, 34, 90, 78), fill=c, outline=k, width=3); d.ellipse((76, 16, 102, 42), fill=c, outline=k, width=3); d.polygon([(100, 26), (114, 31), (100, 36)], fill=(240, 160, 40)); d.rectangle((82, 10, 94, 18), fill=(200, 40, 40)); d.ellipse((90, 24, 95, 29), fill=k)
    for x in (52, 66): d.line((x, 76, x, 90), fill=(220, 140, 40), width=4)


def _camera(d, c, k):
    d.rectangle((24, 32, 106, 80), fill=c, outline=k, width=3); d.rectangle((44, 22, 72, 34), fill=c, outline=k); d.ellipse((48, 36, 86, 74), fill=(60, 70, 90), outline=k, width=4); d.ellipse((58, 44, 68, 54), fill=(200, 220, 240))


def _umbrella(d, c, k):
    d.pieslice((22, 14, 108, 100), 180, 360, fill=c, outline=k, width=3); d.line((65, 56, 65, 84), fill=k, width=4); d.arc((65, 76, 81, 92), 0, 180, fill=k, width=4)


def _anchor(d, c, k):
    d.ellipse((55, 10, 75, 30), outline=c, width=6); d.line((65, 28, 65, 84), fill=c, width=8); d.line((46, 38, 84, 38), fill=c, width=7); d.arc((28, 28, 102, 88), 20, 160, fill=c, width=8)


def _watermelon(d, c, k):
    d.pieslice((18, -14, 112, 82), 0, 180, fill=(50, 130, 60), outline=k, width=3); d.pieslice((26, -8, 104, 74), 0, 180, fill=(220, 60, 60))
    for x, y in ((44, 44), (56, 56), (70, 44), (84, 48), (66, 64)): d.ellipse((x, y, x + 5, y + 7), fill=k)


def _snail(d, c, k):
    d.polygon([(16, 82), (24, 70), (98, 66), (104, 34), (114, 34), (114, 82)], fill=(220, 196, 140), outline=k); d.ellipse((30, 24, 84, 78), fill=c, outline=k, width=3)
    for r in (18, 9): d.arc((57 - r, 51 - r, 57 + r, 51 + r), 0, 300, fill=k, width=3)
    d.line((106, 34, 100, 20), fill=k, width=3); d.line((111, 34, 116, 20), fill=k, width=3)


def _ladle(d, c, k):
    d.ellipse((26, 44, 74, 84), fill=c, outline=k, width=3); d.line((70, 56, 108, 14), fill=k, width=7)


def _egg(d, c, k):
    d.polygon([(22, 50), (36, 22), (66, 18), (98, 28), (110, 58), (86, 84), (46, 82)], fill=(255, 255, 250), outline=k); d.ellipse((48, 34, 82, 66), fill=c, outline=k)


def _wheel(d, c, k):
    d.ellipse((28, 12, 102, 86), outline=k, width=9)
    for i in range(6): a = i * math.pi / 3; d.line((65, 49, 65 + 34 * math.cos(a), 49 + 34 * math.sin(a)), fill=c, width=5)
    d.ellipse((56, 40, 74, 58), fill=c, outline=k)


def _slipper(d, c, k):
    d.polygon([(14, 66), (24, 54), (52, 48), (84, 28), (106, 34), (112, 54), (106, 72), (60, 80), (26, 78)], fill=c, outline=k); d.ellipse((66, 34, 104, 62), fill=tuple(int(v * .45) for v in c), outline=k, width=3); d.line((26, 78, 106, 72), fill=k, width=4)


def _icecream(d, c, k):
    d.polygon([(46, 46), (84, 46), (65, 92)], fill=(214, 160, 90), outline=k); d.ellipse((42, 14, 88, 56), fill=c, outline=k, width=3); d.ellipse((60, 6, 70, 16), fill=(200, 30, 40))


ICONS = {n[1:]: f for n, f in list(globals().items()) if n.startswith("_") and callable(f) and n[1:2].isalpha()}


def mark(icon, caption, rgb=(214, 80, 60), bg=(240, 234, 216)):
    img = noisy(128, 128, bg, 4)
    d = ImageDraw.Draw(img)
    ICONS[icon](d, rgb, (40, 36, 40))
    d.rectangle((2, 2, 125, 125), outline=(40, 36, 40), width=4)
    size = 15 if len(caption) < 13 else 12 if len(caption) < 17 else 10
    text(img, [(caption, size, 109)], (40, 36, 40))
    return img
