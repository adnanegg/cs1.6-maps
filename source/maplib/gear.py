"""Cover and scenery in many shapes. Every map picks its own kit, so no two look built by the same hand.

Shapes take the world position of their centre (x, y), the floor z and a number r that varies them.
"""
import math
import random
from PIL import Image, ImageDraw
from mapkit import noisy, ring
from paint import boards, bricks, plates, stripes

NB = {"bottom": "NULL"}


# ------------------------------------------------------------ pictures
def sack(rgb=(178, 156, 112)):
    img = noisy(64, 32, rgb, 14)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 28, 63, 31), fill=(0, 0, 0, 120))
    for x in (0, 32):
        d.line((x, 0, x, 28), fill=(0, 0, 0, 110), width=2)
    return img


def barrel(rgb):
    img = noisy(64, 64, rgb, 8)
    d = ImageDraw.Draw(img, "RGBA")
    for y in (0, 20, 41, 60):
        d.rectangle((0, y, 63, y + 3), fill=(0, 0, 0, 70))
        d.line((0, y + 4, 63, y + 4), fill=(255, 255, 255, 60))
    return img


def cask():
    img = boards((126, 82, 46), 8, upright=True)
    d = ImageDraw.Draw(img)
    for y in (8, 50):
        d.rectangle((0, y, 63, y + 5), fill=(70, 70, 74))
    return img


def rings(rgb=(170, 128, 80), n=6):
    img = noisy(64, 64, rgb, 8)
    d = ImageDraw.Draw(img)
    for i in range(n):
        r = 31 - i * 30 // n
        d.ellipse((32 - r, 32 - r, 32 + r, 32 + r), outline=tuple(int(v * .7) for v in rgb), width=1)
    return img


def straw():
    img, rnd = noisy(64, 64, (206, 170, 80), 16), random.Random(5)
    d = ImageDraw.Draw(img)
    for _ in range(90):
        x, y = rnd.randrange(64), rnd.randrange(64)
        d.line((x, y, x + rnd.randint(-9, 9), y + rnd.randint(-4, 4)), fill=rnd.choice(((236, 206, 120), (164, 126, 50), (220, 186, 96))))
    return img


def tyre():
    img = noisy(64, 32, (40, 40, 44), 8)
    d = ImageDraw.Draw(img)
    for x in range(0, 64, 8):
        d.line((x, 0, x + 6, 31), fill=(22, 22, 24), width=2)
    return img


def bigcrate(rgb, mark=""):
    """128 px side of a large freight crate."""
    img = boards(rgb, 16).resize((64, 64)).crop((0, 0, 64, 64))
    big = Image.new("RGB", (128, 128))
    for x in (0, 64):
        for y in (0, 64):
            big.paste(img, (x, y))
    d, dark, lite = ImageDraw.Draw(big), tuple(int(v * .55) for v in rgb), tuple(min(255, int(v * 1.25)) for v in rgb)
    d.line((8, 8, 119, 119), fill=dark, width=13)
    d.line((8, 8, 119, 119), fill=lite, width=9)
    for box in ((0, 0, 127, 12), (0, 115, 127, 127), (0, 0, 12, 127), (115, 0, 127, 127)):
        d.rectangle(box, fill=lite, outline=dark)
    for x in (6, 121):
        for y in range(6, 127, 23):
            d.point((x, y), fill=dark)
    if mark:
        from mapkit import text
        text(big, [(mark, 24, 64)], (240, 232, 210))
    return big


def steelcase(rgb):
    img = plates(rgb, 64)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((0, 0, 127, 127), outline=(0, 0, 0, 160), width=6)
    d.rectangle((8, 8, 119, 119), outline=(255, 255, 255, 60), width=2)
    return img


ART = {"sack": (sack, 1.5), "drumr": (lambda: barrel((168, 50, 42)), 1), "drumb": (lambda: barrel((48, 86, 150)), 1), "drumg": (lambda: barrel((72, 104, 66)), 1), "drumy": (lambda: barrel((214, 170, 46)), 1), "cask": (cask, 1),
       "logend": (rings, 1), "bark": (lambda: noisy(64, 64, (92, 66, 44), 24, 1.0), 2), "straw": (straw, 1.5), "tyre": (tyre, 1), "conc": (lambda: noisy(64, 64, (158, 156, 150), 12), 2.5), "clay": (lambda: noisy(64, 64, (188, 106, 66), 9), 2),
       "boulder": (lambda: noisy(64, 64, (128, 120, 108), 26, 1.2), 3), "moss": (lambda: noisy(64, 64, (86, 104, 62), 26, 1.0), 3), "hazard": (stripes, 1), "ply": (lambda: boards((176, 142, 96), 32), 2), "big": (lambda: bigcrate((150, 108, 62)), 1),
       "bigg": (lambda: bigcrate((96, 110, 80), "MIL"), 1), "case": (lambda: steelcase((116, 124, 132)), 1), "canvas": (lambda: noisy(64, 64, (120, 124, 92), 12), 2.5), "rubble": (lambda: bricks((160, 110, 84), (120, 100, 86)), 2), "rust": (lambda: plates((140, 92, 66), 32, (90, 40, 20)), 2)}


class Gear:
    def art(self, n):
        if n not in self.tex and n in ART:
            self.add(n, ART[n][0](), ART[n][1])
        return n

    def rbox(self, cx, cy, w, d, z0, z1, deg, tex, to=None, taper=1.0):
        """Box turned by `deg` around its middle. Every face gets one whole picture if tex is a string."""
        a = math.radians(deg)
        pts = [(cx + (x * math.cos(a) - y * math.sin(a)) * k, cy + (x * math.sin(a) + y * math.cos(a)) * k, z) for z, k in ((z0, 1), (z1, taper)) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2)]
        self.m.hull(pts, {**NB, "*": (self.art(tex), "fit")} if isinstance(tex, str) else tex, to)

    # -------- wood
    def g_crate(self, x, y, z, r):
        self.rbox(x, y, 64, 64, z, z + 64, (0, 8, -12, 0)[r % 4], "crate")

    def g_bigcrate(self, x, y, z, r, tex="big"):
        """128 high: too tall to climb."""
        self.rbox(x, y, 128, 128, z, z + 128, 0, tex)

    def g_military(self, x, y, z, r):
        self.g_bigcrate(x, y, z, r, "bigg")
        if r % 2:
            self.rbox(x + 104, y + 10, 72, 40, z, z + 36, 14, "bigg")

    def g_tower(self, x, y, z, r):
        """Two huge crates on top of each other with a small one leaning on them."""
        self.rbox(x, y, 128, 128, z, z + 128, 0, "big")
        self.rbox(x + 6, y - 4, 104, 104, z + 128, z + 232, 9, "big")
        self.rbox(x + 102, y - 20, 64, 64, z, z + 64, -10, "crate")

    def g_longbox(self, x, y, z, r):
        self.rbox(x, y, 176, 56, z, z + 52, (0, 90)[r % 2], "ply")
        if r % 3 == 0:
            self.rbox(x, y, 120, 44, z + 52, z + 90, (4, 94)[r % 2], "ply")

    def g_planks(self, x, y, z, r):
        for i in range(4):
            self.rbox(x + (i * 7 % 5), y, 150, 60, z + 11 * i, z + 11 * i + 9, (r * 40) % 90 + (i * 5 % 4), {**NB, "*": "wood"} if i else {**NB, "*": "wood"})

    def g_spool(self, x, y, z, r):
        """Cable drum, standing or lying."""
        m, a = self.m, self.art("logend")
        if r % 2:
            m.cyl("z", x, y, 46, z, z + 8, {**NB, "top": (a, 1.5), "*": "wood"}, 10)
            m.cyl("z", x, y, 24, z + 8, z + 58, {**NB, "top": "NULL", "*": self.art("tyre")}, 8)
            m.cyl("z", x, y, 46, z + 58, z + 66, {"*": "wood", "top": (a, 1.5), "bottom": "wood"}, 10)
        else:
            for k in (-32, 24):
                m.cyl("x", y, z + 46, 46, x + k, x + k + 8, {"*": "wood", "east": (a, 1.5), "west": (a, 1.5)}, 10)
            m.cyl("x", y, z + 46, 24, x - 24, x + 24, {"*": self.art("tyre"), "east": "NULL", "west": "NULL"}, 8)

    def g_logs(self, x, y, z, r):
        a, b = self.art("bark"), self.art("logend")
        t = {"*": a, **({"east": (b, .8), "west": (b, .8)} if r % 2 else {"north": (b, .8), "south": (b, .8)})}
        for o, h in ((-46, 0), (0, 0), (46, 0), (-23, 40), (23, 40), (0, 80)):
            if r % 2:
                self.m.cyl("x", y + o, z + 23 + h, 24, x - 80 + h // 8, x + 80 - h // 10, t, 7)
            else:
                self.m.cyl("y", x + o, z + 23 + h, 24, y - 80 + h // 8, y + 80 - h // 10, t, 7)

    def g_cask(self, x, y, z, r):
        c = self.art("cask")
        for i, (dx, dy) in enumerate(((0, 0), (52, 6), (22, 48))[:1 + r % 3]):
            self.m.cyl("z", x + dx, y + dy, 20, z, z + 28, {**NB, "top": "NULL", "*": (c, ("wrap", 2, 8))}, 8, 26)
            self.m.cyl("z", x + dx, y + dy, 26, z + 28, z + 58, {**NB, "top": "wood", "*": (c, ("wrap", 2, 8))}, 8, 20)

    def g_cart(self, x, y, z, r):
        """Two-wheeled cart, loaded or empty."""
        m, w = self.m, {"*": "wood"}
        m.box(x - 60, y - 34, z + 30, x + 60, y + 34, z + 38, w)
        for a, b, c, d in ((-60, -34, 60, -30), (-60, 30, 60, 34), (-60, -30, -56, 30)):
            m.box(x + a, y + b, z + 38, x + c, y + d, z + 58, w, m.small)
        for s in (-44, 38):
            m.cyl("y", x + 10, z + 26, 27, y + s, y + s + 6, {"*": "dark", "north": (self.art("logend"), .9), "south": (self.art("logend"), .9)}, 10)
        m.box(x + 60, y - 3, z + 32, x + 120, y + 3, z + 37, w, m.small)
        if r % 2:
            m.cyl("x", y, z + 52, 26, x - 50, x + 50, {"*": self.art("straw")}, 8)

    # -------- metal
    def g_drums(self, x, y, z, r, col=None):
        c = col or ("drumr", "drumb", "drumg", "drumy")
        for i, (dx, dy) in enumerate(((0, 0), (50, 8), (18, 50), (66, 58))[:1 + r % 4]):
            t = self.art(c[(r + i) % len(c)])
            self.m.cyl("z", x + dx, y + dy, 24, z, z + 66, {**NB, "top": "dark", "*": (t, ("wrap", 1, 10))}, 10)

    def g_drumlying(self, x, y, z, r):
        t = self.art(("drumy", "drumr")[r % 2])
        self.m.cyl("x", y, z + 24, 24, x - 34, x + 34, {"*": t, "east": "dark", "west": "dark"}, 10)
        self.m.cyl("x", y + 52, z + 24, 24, x - 26, x + 42, {"*": t, "east": "dark", "west": "dark"}, 10)

    def g_case(self, x, y, z, r):
        self.rbox(x, y, 112, 80, z, z + 72, (0, 90, 15)[r % 3], "case")
        if r % 2:
            self.rbox(x, y, 70, 60, z + 72, z + 112, 20, "case")

    def g_tank(self, x, y, z, r):
        """Lying fuel tank on two feet, 110 high."""
        t = self.art("rust")
        self.m.cyl("x", y, z + 62, 50, x - 90, x + 90, {"*": t}, 12)
        for s in (1, -1):
            self.m.cyl("x", y, z + 62, *((50, x + 90, x + 108) if s > 0 else (30, x - 108, x - 90)), {"*": t}, 12, 30 if s > 0 else 50)
            self.m.box(x + s * 60 - 8, y - 40, z, x + s * 60 + 8, y + 40, z + 24, {**NB, "*": "conc" if self.art("conc") else ""})

    def g_silo(self, x, y, z, r):
        t = self.art("rust")
        self.m.cyl("z", x, y, 62, z, z + 170, {**NB, "top": "NULL", "*": t}, 12)
        self.m.cyl("z", x, y, 62, z + 170, z + 206, {**NB, "*": t}, 12, 14)

    def g_gascage(self, x, y, z, r):
        for i in range(3):
            self.m.cyl("z", x + 30 * i - 30, y, 13, z, z + 64, {**NB, "top": "NULL", "*": ("red", "blue", "yellow")[(i + r) % 3]}, 7)
            self.m.cyl("z", x + 30 * i - 30, y, 13, z + 64, z + 76, {**NB, "*": "metal"}, 7, 5)
        self.m.box(x - 50, y - 20, z + 34, x + 50, y - 16, z + 40, "metal", self.m.small)

    def g_tyres(self, x, y, z, r):
        t = self.art("tyre")
        for i, (dx, dy, n) in enumerate(((0, 0, 4), (62, 10, 2), (20, 60, 3))[:1 + r % 3]):
            for k in range(n):
                self.m.cyl("z", x + dx + (k * 5 % 4), y + dy + (k * 3 % 4), 31, z + 17 * k, z + 17 * k + 16, {"*": t, "top": "dark", "bottom": "dark"}, 10)

    # -------- stone, concrete, earth
    def g_jersey(self, x, y, z, r):
        """Concrete road barrier with a slanted foot."""
        c = self.art("conc")
        lo, hi = (y - 84, y + 84) if r % 2 else (x - 84, x + 84)
        o = x if r % 2 else y
        prof = [(o - 22, z), (o + 22, z), (o + 20, z + 10), (o + 9, z + 24), (o + 6, z + 46), (o - 6, z + 46), (o - 9, z + 24), (o - 20, z + 10)]
        for pts in ((prof[0], prof[1], prof[2], prof[7]), (prof[7], prof[2], prof[3], prof[6]), (prof[6], prof[3], prof[4], prof[5])):
            self.m.prism("y" if r % 2 else "x", pts, lo, hi, {**NB, "*": c})

    def g_sacks(self, x, y, z, r):
        """Sandbag wall, bent like a real position."""
        s = self.art("sack")
        for dx, dy, l, a in ((0, 0, 110, 0), (74, 34, 80, 60), (-74, 34, 80, -60)):
            a += (r % 4) * 90
            q = math.radians((r % 4) * 90)
            cx, cy = x + dx * math.cos(q) - dy * math.sin(q), y + dx * math.sin(q) + dy * math.cos(q)
            self.rbox(cx, cy, l, 36, z, z + 24, a, {**NB, "*": s}, taper=.97)
            self.rbox(cx, cy, l - 10, 28, z + 24, z + 46, a, {**NB, "*": s}, taper=.94)

    def g_bagpile(self, x, y, z, r):
        s = self.art("sack")
        for i, (dx, dy, w, h) in enumerate(((0, 0, 110, 0), (6, -4, 84, 20), (-4, 5, 54, 40))):
            self.rbox(x + dx, y + dy, w, w * .75, z + h, z + h + 20, r * 37 + i * 31, {**NB, "*": s}, taper=.86)

    def g_boulder(self, x, y, z, r, tex="boulder", s=1.0):
        rnd, t = random.Random(r * 7 + 3), self.art(tex)
        for i in range(1 + r % 2):
            q = s * (1 if i == 0 else .55)
            cx, cy = x + i * 70 * s, y + i * 30 * s
            pts = []
            for h, k in ((-6, .85), (34, 1), (70, .75), (92, .35)):
                for j in range(5):
                    a = j * math.tau / 5 + rnd.uniform(-.4, .4) + h
                    pts.append((cx + math.cos(a) * 52 * k * q, cy + math.sin(a) * 52 * k * q, z + h * q))
            self.m.hull(pts, t)

    def g_mossrock(self, x, y, z, r):
        self.g_boulder(x, y, z, r, "moss", 1.2)

    def g_bigrock(self, x, y, z, r):
        self.g_boulder(x, y, z, r | 1, "boulder", 1.9)

    def g_pots(self, x, y, z, r):
        c = self.art("clay")
        for i, (dx, dy, s) in enumerate(((0, 0, 1.3), (54, 10, 1), (14, 52, .8), (64, 56, 1.1))[:2 + r % 2]):
            X, Y = x + dx, y + dy
            for a, b, h0, h1 in ((12, 26, 0, 26), (26, 22, 26, 44), (22, 9, 44, 58), (9, 14, 58, 66)):
                self.m.cyl("z", X, Y, a * s, z + h0 * s, z + h1 * s, {**NB, "top": "dark" if h1 == 66 else "NULL", "*": c}, 6, b * s)

    def g_ruin(self, x, y, z, r):
        """End of a broken wall."""
        t = self.art("rubble")
        lo, hi, o = (x - 80, x + 80, y) if r % 2 else (y - 80, y + 80, x)
        ax = "y" if r % 2 else "x"
        for poly in ([(lo, z), (lo + 60, z), (lo + 60, z + 130), (lo, z + 170)], [(lo + 60, z), (lo + 110, z), (lo + 110, z + 60), (lo + 60, z + 96)], [(lo + 110, z), (hi, z), (hi, z + 14), (lo + 110, z + 40)]):
            self.m.prism(ax, poly, o - 14, o + 14, {**NB, "*": t})

    def g_column(self, x, y, z, r):
        """Fallen column and its stump."""
        m = self.m
        m.cyl("z", x - 50, y, 34, z, z + 12, {**NB, "*": "stone"}, 8)
        m.hull([(*p, z + 12) for p in ring(x - 50, y, 26, 8)] + [(p[0], p[1], z + 40 + (p[0] - x + 50)) for p in ring(x - 50, y, 26, 8)], {**NB, "*": "stone"})
        m.cyl("x", y + 6, z + 26, 27, x + 6, x + 110, {"*": "stone"}, 8)

    def g_pipes(self, x, y, z, r):
        """Concrete pipes you can crawl through."""
        c, ax = self.art("conc"), ("x", "y")[r % 2]
        a, b = (x, y) if r % 2 else (y, x)
        self.m.tube(ax, a, z + 48, 38, 48, b - 90, b + 90, {"*": c}, 8)
        if r % 3 != 1:
            self.m.tube(ax, a + 100, z + 48, 38, 48, b - 80, b + 100, {"*": c}, 8)

    # -------- soft things
    def g_hay(self, x, y, z, r):
        s, m = self.art("straw"), self.m
        if r % 2:
            m.cyl("y", x, z + 40, 42, y - 34, y + 34, {"*": s, "north": (self.art("logend"), 1.4), "south": (self.art("logend"), 1.4)}, 12)
        else:
            self.rbox(x, y, 100, 52, z, z + 40, 5, {**NB, "*": s})
            self.rbox(x - 10, y, 70, 48, z + 40, z + 80, -9, {**NB, "*": s})

    def g_carpets(self, x, y, z, r):
        m = self.m
        for i, (o, h) in enumerate(((-22, 0), (22, 0), (0, 34))):
            m.cyl("x", y + o, z + 20 + h, 21, x - 58, x + 58, {"*": ("cloth", "blue", "orange")[(i + r) % 3], "east": (self.art("logend"), .7), "west": (self.art("logend"), .7)}, 8)

    def g_tent(self, x, y, z, r):
        c = self.art("canvas")
        self.m.prism("x", [(y - 70, z), (y + 70, z), (y, z + 110)], x - 80, x + 80, {**NB, "*": c})

    def g_stall(self, x, y, z, r):
        """Market stall with slanted awning and heaps of goods."""
        m = self.m
        m.box(x - 70, y - 30, z, x + 70, y + 30, z + 36, {**NB, "*": "wood"})
        for i, c in enumerate(("orange", "red", "green", "yellow")):
            m.cyl("z", x - 52 + 35 * i, y, 16, z + 36, z + 50, {**NB, "*": c}, 6, 4)
        for a in (-68, 62):
            m.box(x + a, y - 28, z + 36, x + a + 6, y - 22, z + 112, {"*": "wood", **NB}, m.small)
            m.box(x + a, y + 22, z + 36, x + a + 6, y + 28, z + 130, {"*": "wood", **NB}, m.small)
        m.plank("x", (y - 46, z + 108), (y + 40, z + 140), x - 80, x + 80, ("cloth", "blue", "yellow")[r % 3], 5)

    def g_planter(self, x, y, z, r):
        m = self.m
        m.cyl("z", x, y, 50, z, z + 30, {**NB, "*": "stone"}, 8, 56)
        m.cyl("z", x, y, 44, z + 30, z + 62, {**NB, "*": "leaf"}, 7, 50)
        m.cyl("z", x, y, 50, z + 62, z + 98, {**NB, "*": "leaf"}, 7, 14)

    def g_bush(self, x, y, z, r):
        m = self.m
        m.cyl("z", x, y, 40, z - 2, z + 34, {**NB, "top": "NULL", "*": "leaf"}, 6, 56)
        m.cyl("z", x, y, 56, z + 34, z + 78, {**NB, "*": "leaf"}, 6, 18)
        m.cyl("z", x + 58, y + 24, 26, z - 2, z + 48, {**NB, "*": "leaf"}, 5, 34)

    # -------- rooms
    def g_shelf(self, x, y, z, r):
        """Warehouse rack, 180 high, boxes on every level."""
        m, long_x = self.m, r % 2
        a, b = (90, 26) if long_x else (26, 90)
        for h in (4, 62, 120):
            m.box(x - a, y - b, z + h, x + a, y + b, z + h + 5, {"*": "metal"})
            for i in range(3):
                k = -58 + 58 * i
                if (i + h + r) % 4:
                    cx, cy = (x + k, y) if long_x else (x, y + k)
                    self.rbox(cx, cy, 42, 38, z + h + 5, z + h + 34 + (i * 7 % 15), (r + i) * 9 % 14, ("ply", "crate", "case")[(r + i + h) % 3])
        for i in (-1, 1):
            for j in (-1, 1):
                X, Y = x + i * (a - 2), y + j * (b - 2)
                m.box(X - 2, Y - 2, z, X + 2, Y + 2, z + 178, {**NB, "*": "blue"}, m.small)

    def g_sofa(self, x, y, z, r):
        m, c = self.m, ("cloth", "blue", "green", "orange")[r % 4]
        m.box(x - 64, y - 28, z, x + 64, y + 28, z + 20, {**NB, "*": c})
        m.prism("x", [(y + 10, z + 20), (y + 30, z + 20), (y + 38, z + 56), (y + 24, z + 56)], x - 64, x + 64, {**NB, "*": c})
        for s in (-64, 52):
            m.box(x + s, y - 28, z + 20, x + s + 12, y + 12, z + 36, {**NB, "*": c})

    def g_desk(self, x, y, z, r):
        m = self.m
        m.box(x - 52, y - 28, z + 34, x + 52, y + 28, z + 40, "wood")
        m.box(x - 50, y - 26, z, x - 18, y + 26, z + 34, {**NB, "top": "NULL", "*": "wood"})
        m.box(x + 44, y - 26, z, x + 50, y + 26, z + 34, {**NB, "top": "NULL", "*": "wood"})
        m.box(x + 2, y - 4, z + 40, x + 36, y + 10, z + 66, {**NB, "*": "dark"}, m.small)

    def g_sofa2(self, x, y, z, r):
        self.g_sofa(x, y, z, r + 2)

    def g_machine(self, x, y, z, r):
        """Lathe-like block with a wheel and a chimney."""
        m = self.m
        m.box(x - 64, y - 36, z, x + 40, y + 36, z + 58, {**NB, "*": "green"})
        m.prism("y", [(x - 64, z + 58), (x - 6, z + 58), (x - 22, z + 92), (x - 58, z + 92)], y - 28, y + 28, {**NB, "*": "green"})
        m.cyl("y", x + 40, z + 40, 34, y - 10, y + 10, {"*": "metal"}, 10)
        m.cyl("z", x - 40, y, 9, z + 92, z + 150, {**NB, "*": "dark"}, 6)

    def g_boat(self, x, y, z, r):
        """Rowing boat, turned over."""
        self.m.hull([(x - 110, y, z + 6), (x + 110, y, z + 6), (x - 60, y - 40, z), (x + 60, y - 40, z), (x - 60, y + 40, z), (x + 60, y + 40, z), (x - 50, y, z + 46), (x + 50, y, z + 46), (x - 50, y - 24, z + 34), (x + 50, y - 24, z + 34), (x - 50, y + 24, z + 34), (x + 50, y + 24, z + 34)],
                    ("blue", "red", "white")[r % 3])

    def g_truck(self, x, y, z, r):
        """Lorry with a canvas back, 300 long: solid cover for a whole team."""
        m, c, t = self.m, self.art("canvas"), ("green", "blue", "red")[r % 3]
        q = (lambda a, b, h: (x + a, y + b, h)) if r % 2 == 0 else (lambda a, b, h: (x + b, y + a, h))

        def slab(a0, b0, h0, a1, b1, h1, tex, to=None):
            p, s = q(a0, b0, z + h0), q(a1, b1, z + h1)
            m.box(min(p[0], s[0]), min(p[1], s[1]), z + h0, max(p[0], s[0]), max(p[1], s[1]), z + h1, tex, to)
        slab(-150, -48, 26, 60, 48, 40, "dark")
        m.hull([q(a, b, z + h) for a in (-150, 56) for b, h in ((-48, 40), (48, 40), (-48, 116), (48, 116), (-28, 138), (28, 138))], c)
        m.hull([q(a, b, z + h) for b in (-46, 46) for a, h in ((64, 24), (150, 24), (150, 62), (124, 72), (112, 112), (64, 112))], t)
        for a in (-120, -70, 90):
            for b in (-48, 34):
                m.hull([q(*p[:1], bb, p[1]) for p in ring(a + 20, z + 22, 22, 8) for bb in (b, b + 14)], "dark", m.small)

    # ------------------------------------------------------------ big things that fill a box and stop a sniper: x0, y0, x1, y1, z in units
    def k_rock(self, a, b, c, d, z, i):
        rnd, t = random.Random(i + 5), self.art("boulder")
        pts = []
        for h, k in ((-4, -.08), (110, 0), (190, .2), (260, .36)):
            for u in (0, .5, 1):
                for v in (0, .5, 1):
                    if (u, v) != (.5, .5):
                        pts.append((a + (c - a) * (u + (.5 - u) * 2 * k * rnd.uniform(.6, 1.2)), b + (d - b) * (v + (.5 - v) * 2 * k * rnd.uniform(.6, 1.2)), z + h))
        self.m.hull(pts, t)

    def k_shed(self, a, b, c, d, z, i):
        """Hut with a slanted roof and two painted doors."""
        m, h = self.m, 150
        m.box(a, b, z, c, d, z + h, {**NB, "top": "NULL", "*": ("wood", "ply")[i % 2] if self.art("ply") else ""})
        if c - a > d - b:
            m.prism("x", [(b, z + h), (d, z + h), ((b + d) // 2, z + h + 60)], a, c, {"*": self.art("rust")})
        else:
            m.prism("y", [(a, z + h), (c, z + h), ((a + c) // 2, z + h + 60)], b, d, {"*": self.art("rust")})

    def k_conts(self, a, b, c, d, z, i):
        """Two shipping containers on top of each other."""
        from big import container
        for n, rgb in (("cont_k0", (170, 60, 46)), ("cont_k1", (50, 90, 140)), ("cont_k2", (200, 150, 50)), ("cont_k3", (70, 120, 80))):
            if n not in self.tex:
                self.add(n, container(rgb), 1.9)
        self.m.box(a, b, z, c, d, z + 118, {**NB, "*": f"cont_k{i % 4}"})
        self.m.box(a + 7, b + 5, z + 118, c - 4, d - 8, z + 236, {"*": f"cont_k{(i + 1) % 4}"})

    def k_hay(self, a, b, c, d, z, i):
        t = self.art("straw")
        for k in range(4):
            e = 7 * max(0, k - 1)
            self.m.box(a + e, b + e, z + 44 * k, c - e, d - e, z + 44 * k + 44, {**NB, "*": t})

    def k_kiosk(self, a, b, c, d, z, i):
        """Street kiosk with its own sign on every side."""
        m, txt = self.m, self.kiosks[i % len(self.kiosks)] if self.kiosks else ["KIOSK", "CLOSED"]
        col = ("green", "blue", "red", "orange")[i % 4]
        m.box(a, b, z, c, d, z + 40, {**NB, "*": "wood"})
        m.box(a, b, z + 40, c, d, z + 112, {**NB, "*": self.art("ply")})
        m.box(a, b, z + 112, c, d, z + 120, {"*": col})
        m.box(a + 16, b + 16, z + 120, c - 16, d - 16, z + 160, {**NB, "*": col})
        n = f"kio{i % max(1, len(self.kiosks))}"
        if n not in self.tex:
            from mapkit import label
            self.add(n, label(128, 64, (240, 232, 206), [(txt[0], 20, 20), (txt[1], 13, 46)], (150, 40, 34), (150, 40, 34)))
        x, y, w = (a + c) // 2, (b + d) // 2, min(c - a, d - b, 128) - 40
        for side, u, v, U, V in (("south", x, b + 16, x, b), ("north", x, d - 16, x, d), ("west", a + 16, y, a, y), ("east", c - 16, y, c, y)):
            m.sign(side, u, v, z + 140, w, 36, n)
            m.sign(side, U, V, z + 78, w, 56, "h_vend" if self.house_art("h_vend") else "")

    def house_art(self, n):
        import flats
        return flats.art(self, n)

    def k_ruin(self, a, b, c, d, z, i):
        """Corner of a house that fell down."""
        t, m = self.art("rubble"), self.m
        for u0, u1, h in ((0, .3, 250), (.3, .62, 180), (.62, .85, 130), (.85, 1, 70)):
            m.box(a + (c - a) * u0, b, z, a + (c - a) * u1, b + 26, z + h, {**NB, "*": t})
            m.box(a, b + 26 + (d - b - 26) * u0, z, a + 26, b + 26 + (d - b - 26) * u1, z + h - 20, {**NB, "*": t})
        m.hull([(a + 26, b + 26, z), (c - 10, b + 26, z), (a + 26, d - 10, z), (a + 26, b + 26, z + 110), (a + 60, b + 60, z + 90)], t)

    def k_bus(self, a, b, c, d, z, i):
        """Old bus or van that fills the box."""
        if "busside" not in self.tex:
            img = noisy(128, 64, (206, 180, 70), 6)
            g = ImageDraw.Draw(img)
            for x in range(6, 120, 24):
                g.rectangle((x, 8, x + 18, 28), fill=(60, 80, 96), outline=(40, 40, 40))
            g.rectangle((0, 36, 127, 40), fill=(150, 50, 40))
            self.add("busside", img)
        m = self.m
        m.box(a, b, z + 18, c, d, z + 140, {s: ("busside", "fit") for s in ("south", "north", "east", "west")} | {"*": "yellow"})
        m.box(a + 10, b + 10, z, c - 10, d - 10, z + 18, {**NB, "top": "NULL", "*": "dark"})

    def k_crates(self, a, b, c, d, z, i):
        self.art("big")
        m = self.m
        m.box(a, b, z, c, d, z + 128, {**NB, "*": ("big", "fit")})
        m.box(a + 4, b + 3, z + 128, c - 5, d - 4, z + 236, {**NB, "*": ("big", "fit")})

    def k_hedge(self, a, b, c, d, z, i):
        self.m.box(a, b, z, c, d, z + 170, {**NB, "*": "leaf"})
        self.m.box(a + 12, b + 12, z + 170, c - 12, d - 12, z + 210, {**NB, "*": "leaf"})

    def k_silo(self, a, b, c, d, z, i):
        t, r = self.art("rust"), min(c - a, d - b) // 2
        x, y = (a + c) // 2, (b + d) // 2
        if c - a > d - b:
            spots = ((a + r, y), (c - r, y))
        else:
            spots = ((x, b + r), (x, d - r))
        self.m.box(a, b, z, c, d, z + 90, {**NB, "*": "stone"})
        for u, v in spots:
            self.m.cyl("z", u, v, r - 2, z + 90, z + 230, {**NB, "top": "NULL", "*": t}, 10)
            self.m.cyl("z", u, v, r - 2, z + 230, z + 280, {**NB, "*": t}, 10, 12)

    def k_logs(self, a, b, c, d, z, i):
        t, e = self.art("bark"), self.art("logend")
        n = max(2, (d - b) // 48)
        self.m.box(a + 6, b, z, c - 6, d, z + 90, {**NB, "*": t})
        for k in range(4):
            for j in range(n - (k % 2)):
                y = b + 24 + (j + .5 * (k % 2)) * (d - b - 48) / max(1, n - 1)
                self.m.cyl("x", y, z + 23 + 41 * k, 24, a + 5 * k, c - 4 * k, {"*": t, "east": (e, .8), "west": (e, .8)}, 7)

    # ------------------------------------------------------------ placing
    def cover(self, *spots, z=0, kit=None):
        """Put the next shape of the map's kit on each spot (cells, middle of the shape)."""
        kit = kit or self.kit
        for s in spots:
            self.turn = getattr(self, "turn", 0) + 1
            self.props.append((kit[self.turn % len(kit)], s[0], s[1], z, self.turn * 5 // 3))

    def put(self, *items, z=0):
        """("shape", x, y[, number])"""
        for it in items:
            self.turn = getattr(self, "turn", 0) + 1
            self.props.append((it[0], it[1], it[2], z, it[3] if len(it) > 3 else self.turn))

    def furnish(self):
        """Build the props, but never on a spawn, a hostage or the middle of a bombsite."""
        keep = [tuple(e["origin"]) for e, _ in self.m.ents if e["classname"].startswith("info_player") or e["classname"] == "hostage_entity"] + [v["spot"] for v in self.meta["sites"].values()] + [(self.X(u[0]), self.Y(u[1]), z) for u, z, c in self.must_open if c in "EN"]
        for shape, x, y, z, r in self.props:
            X, Y, size = self.X(x), self.Y(y), {"truck": 190, "bigcrate": 100, "military": 130, "tower": 130, "bigrock": 130, "tank": 140, "logs": 110, "sacks": 120}.get(shape, 90)
            if any(abs(X - k[0]) < size and abs(Y - k[1]) < size and abs(z - k[2]) < 100 for k in keep) or any(a - 60 < X < c + 60 and b - 60 < Y < d + 60 and abs(z - h) < 90 for a, b, c, d, h in self.solid_spots):
                print(f"left out {shape} at {x} {y}")
                continue
            getattr(self, "g_" + shape)(X, Y, z, r)

    # ------------------------------------------------------------ 9wads: drains and crawl pipes
    def pipe(self, points, z=0, r=36, tex=None):
        """Crawl pipe with chamfered corners through the points (cells); z is its floor. Duck to use it."""
        if "pipe_w" not in self.tex:
            self.add("pipe_w", plates(tex or (104, 100, 94), 32, (120, 70, 40)), 2)
        self.kinds["pipe"] = (("plate", tex or (104, 100, 94), (120, 70, 40)), ("flat", (82, 78, 72), 16), tex or (90, 86, 80))
        c = r / 80
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            q = self.room(min(x0, x1) - c, min(y0, y1) - c, max(x0, x1) + c, max(y0, y1) + c, "pipe", z, 2 * r, lit=False)
            ends = {tuple(points[0]), tuple(points[-1])}
            along = x0 != x1
            lo, hi = (q.x0, q.x1) if along else (q.y0, q.y1)
            lo, hi = lo + 2 * r, hi - 2 * r
            if hi - lo > 40:
                k = 18
                a, b = (q.y0, q.y1) if along else (q.x0, q.x1)
                for tri in ([(a, z), (a + k, z), (a, z + k)], [(b, z), (b, z + k), (b - k, z)], [(a, z + 2 * r), (a, z + 2 * r - k), (a + k, z + 2 * r)], [(b, z + 2 * r), (b - k, z + 2 * r), (b, z + 2 * r - k)]):
                    self.after(self.m.prism, "x" if along else "y", tri, lo, hi, "pipe_w", self.m.small)
            self.light((q.x0 + q.x1) // 2, (q.y0 + q.y1) // 2, z + r, 34, (200, 220, 180))
            del ends

    def grate(self, side, x, y, z, tex=None):
        """Breakable cover on the mouth of a pipe, 72 wide."""
        if "grate" not in self.tex:
            img = noisy(64, 64, (60, 58, 54), 8)
            d = ImageDraw.Draw(img)
            for k in range(4, 64, 12):
                d.rectangle((k, 0, k + 3, 63), fill=(130, 124, 112))
            d.rectangle((0, 0, 63, 63), outline=(130, 124, 112), width=5)
            self.add("grate", img)
        c = 36 / 80
        b = (x - c, y - .06, x + c, y + .06) if side in ("north", "south") else (x - .06, y - c, x + .06, y + c)
        self.weak(b[0], b[1], z, b[2], b[3], z + 72, "NULL", None, 12, 2, shut=False, **({"north": ("grate", "fit"), "south": ("grate", "fit")} if side in ("north", "south") else {"east": ("grate", "fit"), "west": ("grate", "fit")}))

    def shaft(self, x, y, z0, z1, side="south", s=.75):
        """Manhole with a ladder from the sewer floor z0 to the street z1."""
        self.room(x - s, y - s, x + s, y + s, "sewer", z0, z1 - z0, lit=False)
        at = {"south": (x, y + s), "north": (x, y - s), "west": (x + s, y), "east": (x - s, y)}[side]
        self.climb(side, *at, z0, z1 + 4)
        self.light(self.X(x), self.Y(y), z0 + 80, 60, (190, 220, 170))

    def sewer(self, *boxes, z=-192, h=112, water=True):
        """Walk-in sewer tunnels (cells x0, y0, x1, y1) with a wet floor."""
        self.kinds.setdefault("sewer", (("brick", (92, 104, 82), (52, 60, 48)), ("flat", (76, 82, 66), 14), (66, 72, 58)))
        for b in boxes:
            self.room(*b, "sewer", z, h, lit=False)
            w, d = b[2] - b[0], b[3] - b[1]
            n = max(1, round(max(w, d) / 7))
            for i in range(n):
                t = (i + .5) / n
                x, y = (b[0] + w * t, (b[1] + b[3]) / 2) if w >= d else ((b[0] + b[2]) / 2, b[1] + d * t)
                self.light(self.X(x), self.Y(y), z + h - 20, 84, (190, 226, 160))
            if water and min(w, d) >= 1.9:
                if "!sewage" not in self.tex:
                    from paint import liquid
                    self.add("!sewage", liquid((84, 100, 52), 3), 2)
                self.pool(self.X(b[0]), self.Y(b[1]), z, self.X(b[2]), self.Y(b[3]), z + 10, "!sewage", amount=170, wave=0)
