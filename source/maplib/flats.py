"""Buildings from hand-drawn floor plans. One character is half a cell (40 units), the first line is north.

#  wall        .  floor         D  inner door    E  street door    W  window with glass   w  window without glass
^v<>  stairs up in that direction   :  open to the floor below   N  balcony door     (space) nothing there
B bed  C wardrobe to hide in  S sofa  T television  R radio  L bookcase  d desk with computer  c chair  t table  r rug
K kitchen counter  O stove  F fridge  M washing machine  G gas bottle  b bathtub  o toilet  s washbasin
P plant  l lamp  X crate  A lockers  V vending machine  $ safe  f fireplace  p piano-less empty shelf rack  H hay  k workbench
"""
import random
from PIL import Image, ImageDraw
from mapkit import noisy, text
from paint import boards

U, FH, RH = .5, 128, 114
FLOOR = set(".:BCSTRLdctrKOFMGbosPlXAV$fpHk^v<>")
NB = {"bottom": "NULL"}


# ------------------------------------------------------------------ pictures of household things
def _img(w, h, rgb, f):
    img = noisy(w, h, rgb, 4)
    f(ImageDraw.Draw(img))
    return img


def _tv(d):
    d.rectangle((0, 0, 63, 63), fill=(30, 30, 34)); d.rectangle((5, 6, 58, 48), fill=(60, 90, 130))
    for i, c in enumerate(((210, 210, 210), (210, 200, 60), (70, 200, 200), (70, 190, 80), (190, 70, 180), (200, 60, 50), (60, 70, 190))): d.rectangle((6 + i * 7, 7, 12 + i * 7, 47), fill=c)
    d.ellipse((50, 52, 56, 58), fill=(150, 150, 150)); d.rectangle((8, 53, 30, 57), fill=(80, 80, 84))


def _stove(d):
    d.rectangle((0, 0, 63, 14), fill=(200, 200, 204)); d.rectangle((8, 22, 56, 54), fill=(40, 40, 46), outline=(120, 120, 124), width=3); d.line((10, 19, 54, 19), fill=(110, 110, 114), width=3)
    for x in (8, 22, 36, 50): d.ellipse((x, 4, x + 7, 11), fill=(50, 50, 54))


def _hob(d):
    for x in (6, 36):
        for y in (6, 36): d.ellipse((x, y, x + 22, y + 22), fill=(40, 40, 44), outline=(200, 80, 50), width=2)


def _fridge(d):
    d.line((0, 20, 63, 20), fill=(120, 124, 130), width=2); d.rectangle((52, 6, 55, 16), fill=(110, 114, 120)); d.rectangle((52, 26, 55, 44), fill=(110, 114, 120)); d.rectangle((10, 28, 26, 40), fill=(240, 220, 90)); d.rectangle((30, 32, 42, 46), fill=(120, 200, 120))


def _wash(d):
    d.ellipse((12, 18, 52, 58), fill=(120, 126, 134)); d.ellipse((18, 24, 46, 52), fill=(50, 80, 120)); d.rectangle((6, 4, 30, 12), fill=(180, 184, 190)); d.ellipse((46, 4, 54, 12), fill=(80, 80, 90))


def _radio(d):
    d.rectangle((0, 0, 63, 31), outline=(60, 34, 20), width=3); d.ellipse((6, 7, 26, 27), fill=(60, 50, 44)); d.rectangle((32, 7, 58, 16), fill=(230, 214, 150)); d.line((44, 7, 44, 16), fill=(200, 40, 30), width=2); d.ellipse((34, 20, 41, 27), fill=(220, 210, 190)); d.ellipse((48, 20, 55, 27), fill=(220, 210, 190))


def _pc(d):
    d.rectangle((0, 0, 63, 63), fill=(196, 190, 172)); d.rectangle((6, 6, 57, 50), fill=(20, 40, 60))
    for i in range(6): d.line((10, 12 + i * 6, 14 + (i * 13) % 36, 12 + i * 6), fill=(90, 230, 120), width=2)


def _locker(d):
    for x in (0, 32):
        d.rectangle((x, 0, x + 31, 63), outline=(50, 60, 70), width=2)
        for y in (8, 13, 18): d.line((x + 8, y, x + 23, y), fill=(50, 60, 70), width=2)
        d.ellipse((x + 24, 32, x + 28, 38), fill=(220, 210, 120))


def _vend(d):
    d.rectangle((6, 6, 44, 50), fill=(40, 60, 90))
    for i in range(4):
        for j in range(4): d.rectangle((9 + j * 9, 9 + i * 10, 14 + j * 9, 16 + i * 10), fill=((220, 60, 50), (240, 200, 60), (80, 190, 90), (240, 240, 240))[(i * 3 + j) % 4])
    d.rectangle((49, 14, 58, 30), fill=(200, 200, 200)); d.rectangle((8, 53, 42, 60), fill=(20, 20, 24))


def _safe(d):
    d.rectangle((4, 4, 59, 59), outline=(150, 156, 164), width=3); d.ellipse((22, 20, 44, 42), fill=(170, 174, 180), outline=(60, 60, 66), width=3); d.line((33, 20, 33, 42), fill=(60, 60, 66), width=2)


def _basin(d):
    d.ellipse((10, 10, 53, 53), fill=(170, 200, 214), outline=(160, 160, 166), width=3); d.rectangle((28, 2, 35, 14), fill=(150, 154, 160))


def _door2(d):
    for x in (2, 34): d.rectangle((x, 3, x + 27, 60), outline=(60, 38, 24), width=2)
    d.ellipse((25, 30, 29, 35), fill=(220, 200, 120)); d.ellipse((35, 30, 39, 35), fill=(220, 200, 120))


def _fire(d):
    d.rectangle((8, 14, 55, 63), fill=(24, 18, 16))
    for i in range(7): d.polygon([(10 + i * 6, 63), (18 + i * 6, 63), (14 + i * 6 + (i % 3) * 2, 34 + (i * 7) % 16)], fill=((240, 120, 30), (250, 190, 60), (220, 70, 20))[i % 3])


ART = {"h_tv": (64, 64, (40, 40, 44), _tv), "h_stove": (64, 64, (226, 226, 224), _stove), "h_hob": (64, 64, (210, 210, 212), _hob), "h_fridge": (64, 64, (230, 232, 234), _fridge), "h_wash": (64, 64, (232, 232, 232), _wash), "h_radio": (64, 32, (130, 78, 44), _radio),
       "h_pc": (64, 64, (200, 196, 180), _pc), "h_lock": (64, 64, (104, 126, 148), _locker), "h_vend": (64, 64, (190, 40, 40), _vend), "h_safe": (64, 64, (90, 96, 104), _safe), "h_basin": (64, 64, (240, 242, 244), _basin), "h_door2": (64, 64, (140, 94, 56), _door2), "h_fire": (64, 64, (150, 84, 66), _fire)}


def art(w, n):
    if n not in w.tex:
        a, b, rgb, f = ART[n]
        w.add(n, _img(a, b, rgb, f))
    return n


class Piece:
    """Box maker in the frame of one piece: u along the wall, v away from the wall, in units."""
    def __init__(self, w, side, box, z):
        self.w, self.side, self.z = w, side, z
        self.x0, self.y0, self.x1, self.y1 = w.X(box[0]), w.Y(box[1]), w.X(box[2]), w.Y(box[3])
        a, b = self.x1 - self.x0, self.y1 - self.y0
        self.L, self.D = (a, b) if side in ("south", "north") else (b, a)

    def rect(self, u0, v0, u1, v1):
        return {"south": (self.x0 + u0, self.y0 + v0, self.x0 + u1, self.y0 + v1), "north": (self.x1 - u1, self.y1 - v1, self.x1 - u0, self.y1 - v0),
                "west": (self.x0 + v0, self.y1 - u1, self.x0 + v1, self.y1 - u0), "east": (self.x1 - v1, self.y0 + u0, self.x1 - v0, self.y0 + u1)}[self.side]

    front = property(lambda s: {"south": "north", "north": "south", "west": "east", "east": "west"}[s.side])

    def __call__(self, u0, v0, z0, u1, v1, z1, tex, face=None, top=None, to=None, thin=False):
        r = self.rect(u0, v0, u1, v1)
        t = {"*": tex, **(NB if z0 == 0 else {})}
        if face:
            t[self.front] = (face, "fit")
        if top:
            t["top"] = (top, "fit")
        self.w.m.box(r[0], r[1], self.z + z0, r[2], r[3], self.z + z1, t, to if to is not None else self.w.m.small if thin else None)


def furniture(w, c, p, rnd, radio):
    L, D = p.L, p.D
    if hasattr(w, "props3d") and w.props3d(c, p, rnd, radio):
        return
    cloth = rnd.choice(("cloth", "blue", "green", "orange"))
    if c == "B":
        p(2, 0, 0, L - 2, D, 14, "wood"), p(4, 3, 14, L - 4, D - 3, 25, cloth), p(8, 5, 25, L - 8, 26, 32, "white"), p(2, 0, 14, L - 2, 3, 46, "wood")
    elif c == "C" and min(L, D) < 60:
        p(0, 0, 0, L, D - 4, 92, "wood", art(w, "h_door2"))
    elif c == "C":
        p(0, 0, 0, L, 4, 96, "wood"), p(0, 4, 0, 4, D, 96, "wood"), p(L - 4, 4, 0, L, D, 96, "wood"), p(0, 0, 96, L, D, 100, "wood")
        p(4, D - 3, 2, L // 2, D, 96, "wood", art(w, "h_door2"))
        for i in range(3):
            p(L - 12 - 9 * i, 12, 40, L - 8 - 9 * i, D - 14, 84, ("cloth", "blue", "white")[i], thin=True)
    elif c == "S":
        p(0, 0, 0, L, D, 17, cloth), p(0, 0, 17, L, 11, 40, cloth), p(0, 11, 17, 8, D, 28, cloth), p(L - 8, 11, 17, L, D, 28, cloth), p(11, 12, 17, 30, 18, 30, "white", thin=True)
    elif c == "T":
        p(0, 2, 0, L, D, 22, "wood", art(w, "h_door2"))
        a, b = (L - 46) // 2, []
        p(a, 5, 22, a + 46, D - 6, 58, "dark", art(w, "h_tv"), to=b)
        w.smash(b, None, 6, 20)
    elif c == "R":
        p(0, 0, 0, L, D, 30, "wood", art(w, "h_door2"))
        a, b = (L - 34) // 2, []
        p(a, 6, 30, a + 34, 18, 48, "wood", art(w, "h_radio"), to=b)
        w.count += 1
        n = f"radio{w.count}"
        w.press(b, n, wait=5)
        r = p.rect(a, 6, a + 34, 24)
        w.sound(n, "static", ((r[0] + r[2]) // 2, (r[1] + r[3]) // 2, p.z + 60), 4 | 32)
        w.sounds.setdefault("static", static())
        w.say(n, "RADIO: " + (radio or "Weather: smoke, later flashes."))
    elif c == "L":
        if "h_books" not in w.tex:
            from big import shelves
            w.add("h_books", shelves(4), 1)
        p(0, 0, 0, L, D - 8 if D > 30 else D, 92, "h_books")
    elif c == "p":
        for h in (2, 34, 66):
            p(0, 0, h, L, D - 4, h + 3, "metal")
            for i in range(L // 30):
                if rnd.random() < .7:
                    p(4 + i * 30, 5, h + 3, 26 + i * 30, D - 9, h + rnd.choice((14, 20, 26)), rnd.choice(("wood", "red", "blue", "white", "green")), thin=True)
        for a in (0, L - 3):
            p(a, 0, 0, a + 3, D - 4, 96, "metal")
    elif c == "d":
        p(0, 0, 30, L, D, 35, "wood"), p(0, 2, 0, 16, D - 2, 30, "wood"), p(L - 4, 2, 0, L, D - 2, 30, "wood")
        a, b = L - 40, []
        p(a, 5, 35, a + 28, 20, 57, "white", art(w, "h_pc"), to=b)
        w.smash(b, None, 6, 15)
        p(a, 23, 35, a + 28, 32, 37, "dark", thin=True)
    elif c == "c":
        p(8, 6, 14, L - 8, D - 6, 18, "wood"), p(8, 4, 18, L - 8, 7, 42, "wood")
        for a in (8, L - 11):
            for b in (6, D - 9):
                p(a, b, 0, a + 3, b + 3, 14, "wood", thin=True)
    elif c == "t":
        p(0, 0, 32, L, D, 36, "wood")
        for a in (3, L - 7):
            for b in (3, D - 7):
                p(a, b, 0, a + 4, b + 4, 32, "wood", thin=True)
        p(L // 2 - 6, D // 2 - 6, 36, L // 2 + 6, D // 2 + 6, 44, rnd.choice(("white", "red", "yellow")), thin=True)
    elif c == "r":
        p(0, 0, 0, L, D, 1, cloth, thin=True), p(6, 6, 1, L - 6, D - 6, 2, "white", thin=True), p(10, 10, 2, L - 10, D - 10, 3, cloth, thin=True)
    elif c == "K":
        p(0, 0, 0, L, D - 4, 34, "wood"), p(0, 0, 34, L, D, 38, "stone")
        p(0, 0, 66, L, 16, 96, "wood", art(w, "h_door2"))
        if L > 90:
            p(L // 2 - 16, 6, 38, L // 2 + 16, 30, 39, "metal", None, art(w, "h_basin"), thin=True)
    elif c == "O":
        p(0, 0, 0, L, D - 2, 36, "white", art(w, "h_stove"), art(w, "h_hob")), p(4, 0, 74, L - 4, 24, 84, "metal"), p(L // 2 - 7, 0, 84, L // 2 + 7, 14, 114, "metal", thin=True)
        p(6, 8, 36, 20, 22, 48, "red", thin=True)
    elif c == "F":
        p(1, 0, 0, L - 1, D - 2, 76, "white", art(w, "h_fridge"))
    elif c == "M":
        p(1, 0, 0, L - 1, D - 2, 38, "white", art(w, "h_wash"))
    elif c == "V":
        p(0, 0, 0, L, D - 2, 88, "red", art(w, "h_vend"))
    elif c == "$":
        p(0, 0, 0, L, D - 2, 42, "metal", art(w, "h_safe"))
    elif c == "A":
        for i in range(max(1, L // 40)):
            p(i * 40, 0, 0, i * 40 + 40, D - 10, 84, "metal", art(w, "h_lock"))
    elif c == "G":
        x, y = (p.x0 + p.x1) // 2, (p.y0 + p.y1) // 2
        w.m.cyl("z", x, y, 11, p.z, p.z + 30, {**NB, "*": "blue"}, 7)
        w.m.cyl("z", x, y, 5, p.z + 30, p.z + 38, {**NB, "*": "metal"}, 6)
    elif c == "b":
        p(0, 0, 0, L, 5, 25, "white"), p(0, D - 5, 0, L, D, 25, "white"), p(0, 5, 0, 6, D - 5, 25, "white"), p(L - 6, 5, 0, L, D - 5, 25, "white"), p(6, 5, 0, L - 6, D - 5, 14, "blue"), p(L // 2 - 3, 1, 25, L // 2 + 3, 8, 36, "metal", thin=True)
    elif c == "o":
        p(L // 2 - 12, 0, 0, L // 2 + 12, 10, 40, "white"), p(L // 2 - 10, 10, 0, L // 2 + 10, min(D, 34), 17, "white"), p(L // 2 - 11, 10, 17, L // 2 + 11, min(D, 36), 20, "wood", thin=True)
    elif c == "s":
        p(6, 0, 28, L - 6, D - 12, 36, "white", None, art(w, "h_basin")), p(L // 2 - 5, 2, 0, L // 2 + 5, 14, 28, "white"), p(8, 0, 50, L - 8, 2, 82, "glass", thin=True)
    elif c in "Pl":
        x, y = (p.x0 + p.x1) // 2, (p.y0 + p.y1) // 2
        if c == "P":
            w.m.cyl("z", x, y, 10, p.z, p.z + 18, {**NB, "*": "orange"}, 7, 13)
            w.m.cyl("z", x, y, 9, p.z + 18, p.z + 46, {**NB, "*": "leaf"}, 6, 20)
            w.m.cyl("z", x, y, 20, p.z + 46, p.z + 72, {**NB, "*": "leaf"}, 6, 4)
        else:
            w.m.cyl("z", x, y, 9, p.z, p.z + 3, {**NB, "*": "dark"}, 7, to=w.m.small)
            w.m.cyl("z", x, y, 2, p.z + 3, p.z + 58, {**NB, "*": "metal"}, 4, to=w.m.small)
            w.m.cyl("z", x, y, 14, p.z + 56, p.z + 76, {"*": "yellow", "top": "lamp", "bottom": "lamp"}, 8, 9, to=w.m.small)
            w.light(x, y, p.z + 86, 70, (255, 214, 150))
    elif c == "X":
        s = min(L, D)
        p(0, 0, 0, s, s, s if s < 70 else 64, "crate", "crate", "crate")
    elif c == "f":
        p(0, 0, 0, L, D - 6, 50, "red", art(w, "h_fire")), p(-3, 0, 50, L + 3, D, 55, "stone"), p(10, 0, 55, L - 10, D - 14, 114, "stone")
        x = p.rect(0, D, L, D + 30)
        w.light((x[0] + x[2]) // 2, (x[1] + x[3]) // 2, p.z + 24, 80, (255, 140, 50))
    elif c == "H":
        w.art("straw")
        p(2, 2, 0, L - 2, D - 2, 36, "straw")
        if L > 70:
            p(10, 6, 36, L // 2 + 14, D - 6, 68, "straw")
    elif c == "k":
        p(0, 0, 30, L, D, 36, "wood"), p(2, 3, 0, 8, D - 3, 30, "wood"), p(L - 8, 3, 0, L - 2, D - 3, 30, "wood"), p(6, 4, 36, 24, 20, 50, "red", thin=True), p(L - 34, 0, 60, L - 6, 2, 84, "metal", thin=True), p(30, 0, 56, 50, 2, 90, "yellow", thin=True)


def static():
    import synth
    n = synth.np
    e = synth.t(2.6)
    talk = synth.tone(150 + 40 * n.sin(2 * n.pi * 3.1 * e) + 60 * n.sin(2 * n.pi * 1.3 * e), 2.6, "saw") * (n.sin(2 * n.pi * 4.3 * e) > -.2) * .28
    return synth.fade(synth.noise(2.6, .8) * .3 + talk, .05, .3), False


# ------------------------------------------------------------------ the builder
def flat(w, x, y, floors, z=0, walls=None, radio=None, seed=1, light=150, name=None, fh=FH):
    """Lower left corner (x, y) in cells. `walls`: list of kinds, one per room in reading order, "" keeps the default."""
    from homes import PAPER, kinds  # noqa: F401
    rnd = random.Random(seed)
    if "kit" not in w.kinds:
        kinds(w, w.paper)
    count = 0
    floors = line_up(floors, x, y)
    for f, text_ in enumerate(floors):
        rows = [r for r in text_.strip("\n").split("\n")]
        W, H = max(map(len, rows)), len(rows)
        for n, r in enumerate(rows):
            if len(r) != W:
                print(f"plan at {x} {y} floor {f} line {n}: {len(r)} characters, not {W}: {r}")
        rows = [r.ljust(W, "#") for r in rows][::-1]                      # row 0 is the south
        zf = z + f * fh
        at = lambda i, j: rows[j][i] if 0 <= i < W and 0 <= j < H else " "  # noqa: E731
        area = lambda g: (x + g[0] * U, y + g[1] * U, x + (g[2] + 1) * U, y + (g[3] + 1) * U)  # noqa: E731
        # rooms: flood fill without doors
        seen, rooms = set(), []
        for j in range(H - 1, -1, -1):
            for i in range(W):
                if (i, j) in seen or at(i, j) not in FLOOR:
                    continue
                todo, cells = [(i, j)], []
                seen.add((i, j))
                while todo:
                    a, b = todo.pop()
                    cells.append((a, b))
                    for c, d in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if (c, d) not in seen and at(c, d) in FLOOR:
                            seen.add((c, d))
                            todo.append((c, d))
                rooms.append(cells)
        for n, cells in enumerate(rooms):
            here = {at(*c) for c in cells}
            kind = walls[count] if walls and count < len(walls) and walls[count] else "kit" if "O" in here else "bath" if here & set("bo") else f"hall{(f + n) % 3}"
            count += 1
            left = {c for c in cells if at(*c) != ":"}
            rects = []
            while left:                                              # cut into rectangles
                i, j = min(left, key=lambda c: (c[1], c[0]))
                a = i
                while (a + 1, j) in left:
                    a += 1
                b = j
                while all((q, b + 1) in left for q in range(i, a + 1)):
                    b += 1
                left -= {(p, q) for p in range(i, a + 1) for q in range(j, b + 1)}
                rects.append((i, j, a, b))
                w.room(*area((i, j, a, b)), kind, zf, RH, lit=False)
            spots = []                                               # one lamp for about every 3 x 3 cells
            for g in sorted(rects, key=lambda g: -(g[2] - g[0] + 1) * (g[3] - g[1] + 1)):
                r = area(g)
                nx, ny = max(1, round((r[2] - r[0]) / 4.4)), max(1, round((r[3] - r[1]) / 4.4))
                for i in range(nx):
                    for j in range(ny):
                        u, v = r[0] + (r[2] - r[0]) * (i + .5) / nx, r[1] + (r[3] - r[1]) * (j + .5) / ny
                        if min(r[2] - r[0], r[3] - r[1]) >= .9 and all(abs(u - p) + abs(v - q) > 3.1 for p, q in spots):
                            spots.append((u, v))
                            if any(at(int((u - x) / U + p), int((v - y) / U + q)) in "^v<>" for p in (-2, -1, 0, 1, 2) for q in (-2, -1, 0, 1, 2)):
                                print(f"lamp over the stairs left out at {u:.1f} {v:.1f} z {zf}")
                                continue
                            w.after(lamp, w, w.X(u), w.Y(v), zf + RH, light, r[2] - r[0] >= r[3] - r[1])
        # groups of equal letters
        used = set()
        for j in range(H):
            for i in range(W):
                c = at(i, j)
                if (i, j) in used or c in "#. :":
                    continue
                a = i
                while at(a + 1, j) == c:
                    a += 1
                b = j
                while all(at(q, b + 1) == c for q in range(i, a + 1)):
                    b += 1
                used |= {(p, q) for p in range(i, a + 1) for q in range(j, b + 1)}
                g = (i, j, a, b)
                r = area(g)
                if c == "D":
                    w.room(*r, "hall0", zf, 100, lit=False)
                elif c in "EWwN":
                    side = "west" if at(i - 1, j) == " " else "east" if at(a + 1, j) == " " else "south" if at(i, j - 1) == " " else "north"
                    outer(w, r, side, c, zf, name or w.name if hasattr(w, "name") else "")
                elif c in "^v<>":
                    w.room(*r, "hall0", zf, fh + RH, lit=False)
                    w.ramp({"^": "north", "v": "south", ">": "east", "<": "west"}[c], *r, "hall0", zf, zf + fh, steps=True, room=False)
                    rails(w, r, c, zf + fh, floors[f + 1] if f + 1 < len(floors) else None, x, y)
                else:
                    near = {"south": sum(at(q, j - 1) in "#WwEN " for q in range(i, a + 1)) / (a - i + 1), "north": sum(at(q, b + 1) in "#WwEN " for q in range(i, a + 1)) / (a - i + 1),
                            "west": sum(at(i - 1, q) in "#WwEN " for q in range(j, b + 1)) / (b - j + 1), "east": sum(at(a + 1, q) in "#WwEN " for q in range(j, b + 1)) / (b - j + 1)}
                    long_x = a - i > b - j
                    if c in "SKLTRdApkO" and a - i != b - j:         # these stand with the long side to the wall
                        near = {k: v + (.5 if (k in ("south", "north")) == long_x else 0) for k, v in near.items()}
                    if c in "B" and a - i != b - j:
                        near = {k: v + (.5 if (k in ("south", "north")) != long_x else 0) for k, v in near.items()}
                    if hasattr(w, "props3d") and c in "LCpKOFRTASdk$" and max(near[k] - (.5 if (k in ("south", "north")) == long_x and a - i != b - j and c in "SKLTRdApkO" else 0) for k in near) < .9:
                        # planned one cell away from a wall: turn its back to that wall, and move it there if nothing is in between
                        ring = lambda n: {"south": [(q, j - n) for q in range(i, a + 1)], "north": [(q, b + n) for q in range(i, a + 1)], "west": [(i - n, q) for q in range(j, b + 1)], "east": [(a + n, q) for q in range(j, b + 1)]}  # noqa: E731
                        far = [k for k in near if all(at(*q) == "." for q in ring(1)[k]) and all(at(*q) in "#W" for q in ring(2)[k])]
                        far.sort(key=lambda k: ((k in ("south", "north")) != (long_x or a - i == b - j)))
                        if far and (a - i == b - j or (far[0] in ("south", "north")) == long_x):
                            near = {k: float(k == far[0]) for k in near}
                            if c != "d":
                                e = {"south": (0, -1), "north": (0, 1), "west": (-1, 0), "east": (1, 0)}[far[0]]
                                r = tuple(v + e[n % 2] * U for n, v in enumerate(r))
                    side = max(near, key=near.get)
                    w.after(furniture, w, c, Piece(w, side, r, zf), rnd, radio)
                    w.solid_furniture.append((r, zf))
    w.homes_built.append(((x, y, x + W * U, y + H * U), len(floors)))


def line_up(floors, x, y):
    """The hole in the floor must be exactly above the stairs, with a free landing at the top end."""
    grids = [[list(r) for r in t.strip("\n").split("\n")] for t in floors]
    for f in range(1, len(grids)):
        low, up = grids[f - 1], grids[f]
        want = {(j, i): c for j, r in enumerate(low) for i, c in enumerate(r) if c in "^v<>"}
        have = {(j, i) for j, r in enumerate(up) for i, c in enumerate(r) if c == ":"}
        if have != set(want):
            print(f"stairs at {x} {y} floor {f}: hole moved above the steps")
            for j, i in have:
                up[j][i] = "."
            for j, i in want:
                up[j][i] = ":"
        for (j, i), c in want.items():
            a, b = {"^": (-1, 0), "v": (1, 0), ">": (0, 1), "<": (0, -1)}[c]
            for n in (1, 2):
                q = (j + a * n, i + b * n)
                if (j + a, i + b) not in want and 0 < q[0] < len(up) - 1 and 0 < q[1] < len(up[q[0]]) - 1 and up[q[0]][q[1]] not in ".:D":
                    up[q[0]][q[1]] = "."
    return ["\n".join("".join(r) for r in g) for g in grids]


def lamp(w, cx, cy, z, v, long_x):
    a, b = (30, 12) if long_x else (12, 30)
    w.strip(cx - a, cy - b, cx + a, cy + b, z, v, w.lamp_rgb)


def rails(w, r, c, z, above, x, y):
    if not above:
        return
    rows = [q for q in above.strip("\n").split("\n")][::-1]
    at = lambda i, j: rows[j][i] if 0 <= j < len(rows) and 0 <= i < len(rows[j]) else " "  # noqa: E731
    i0, j0, i1, j1 = round((r[0] - x) / U), round((r[1] - y) / U), round((r[2] - x) / U) - 1, round((r[3] - y) / U) - 1
    e = .06
    ends = {"west": ((i0 - 1, (j0 + j1) // 2), (r[0], r[1], r[0] + e, r[3])), "east": ((i1 + 1, (j0 + j1) // 2), (r[2] - e, r[1], r[2], r[3])), "south": (((i0 + i1) // 2, j0 - 1), (r[0], r[1], r[2], r[1] + e)), "north": (((i0 + i1) // 2, j1 + 1), (r[0], r[3] - e, r[2], r[3]))}
    top = {"^": "north", "v": "south", ">": "east", "<": "west"}[c]
    for side, (cell, box) in ends.items():
        if side != top and at(*cell) in FLOOR:
            w.after(w.B, box[0], box[1], z, box[2], box[3], z + 34, "wood", world="float")


def outer(w, r, side, c, z, name):
    x0, y0, x1, y1 = r
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    out = {"west": (x0 - .2, mid[1]), "east": (x1 + .2, mid[1]), "south": (mid[0], y0 - .2), "north": (mid[0], y1 + .2)}[side]
    w.must_open.append((out, z, c))
    if c == "E":
        w.room(*r, "hall0", z, 104, lit=False)
        q = {"west": (x0 - .5, y0, x0, y1), "east": (x1, y0, x1 + .5, y1), "south": (x0, y0 - .5, x1, y0), "north": (x0, y1, x1, y1 + .5)}[side]
        w.after(w.B, q[0], q[1], z + 106, q[2], q[3], z + 110, "wood", world="float") if not hasattr(w, "railtex") else None
    elif c == "N":
        w.room(*r, "hall0", z, 104, lit=False)
        d, o = 1.1, .6
        s = {"west": (x0 - d, y0 - o, x0, y1 + o), "east": (x1, y0 - o, x1 + d, y1 + o), "south": (x0 - o, y0 - d, x1 + o, y0), "north": (x0 - o, y1, x1 + o, y1 + d)}[side]
        w.after(w.B, s[0], s[1], z - 12, s[2], s[3], z, "wood", world="float")
        t = .06
        for q in {"west": ((s[0], s[1], s[0] + t, s[3]),), "east": ((s[2] - t, s[1], s[2], s[3]),), "south": ((s[0], s[1], s[2], s[1] + t),), "north": ((s[0], s[3] - t, s[2], s[3]),)}[side]:
            w.after(w.B, *q[:2], z, *q[2:], z + 32, getattr(w, "railtex", "dark"), world="float")
    else:
        w.room(*r, "hall0", z + 40, 58, lit=False)
        if c == "W":
            t = .03
            g = {"west": (mid[0] - t, y0, mid[0] + t, y1), "east": (mid[0] - t, y0, mid[0] + t, y1), "south": (x0, mid[1] - t, x1, mid[1] + t), "north": (x0, mid[1] - t, x1, mid[1] + t)}[side]
            w.after(w.glass, w.X(g[0]), w.Y(g[1]), z + 40, w.X(g[2]), w.Y(g[3]), z + 98, "glass", 8)


def check(w):
    """Every street door and window must look into the open, and no building may cut into another room."""
    bad = 0
    for (x, y), z, c in w.must_open:
        X, Y, h = w.X(x), w.Y(y), z + (60 if c in "Ww" else 30)
        hit = [q for q in w.zones if q.x0 <= X <= q.x1 and q.y0 <= Y <= q.y1 and q.z0 < h < q.z1]
        if not hit or c == "E" and all(abs(q.z0 - z) > 20 for q in hit) or any(a < X < d and b < Y < e and abs(l - z) < 90 for a, b, d, e, l in w.solid_spots):
            bad += 1
            print(f"{ {'E': 'door', 'W': 'window', 'w': 'window', 'N': 'balcony'}[c]} to nowhere at {x:.1f} {y:.1f} z {z}")
    return bad


# ------------------------------------------------------------------ roofs
def roof(w, x0, y0, x1, y1, z, kind, hatch=None, ways=(), things=(), gaps=(), solid=(), lip=34, name="roof"):
    """Walkable roof on a building, in cells. hatch=(x, y, side[, "rope"]): hole of 2 x 2 half cells, (x, y) its lower left corner, `side` the wall
    of the ladder, from the floor below. ways=((side of the wall, x, y, z of the ground[, "rope"]), ...) from the street: ladder on an outer wall.
    things=((shape, x, y), ...). gaps=((side, from, to), ...) places without a low wall. solid=((x0, y0, x1, y1), ...) parts that stay rock."""
    top = max(384, z + 128)
    cuts = [(x0, y0, x1, y1)]
    for a, b, c, d in solid:
        new = []
        for p, q, r, s in cuts:
            if a >= r or c <= p or b >= s or d <= q:
                new.append((p, q, r, s))
                continue
            new += [t for t in ((p, q, r, b), (p, d, r, s), (p, max(q, b), a, min(s, d)), (c, max(q, b), r, min(s, d))) if t[2] > t[0] and t[3] > t[1]]
        cuts = new
    for c in cuts:
        w.room(*c, kind, z, top - z)
    open_ = [list(g) for g in gaps]
    outside = {"west": "east", "east": "west", "south": "north", "north": "south"}
    for side, x, y, g, *how in ways:                                  # `side` is where the building lies, seen from the ladder
        edge = {"east": "west", "west": "east", "north": "south", "south": "north"}[side]
        t = y if side in ("east", "west") else x
        open_.append([edge, t - .7, t + .7])
        (w.rope if how else w.climb)(outside[side], x, y, g, z + 6)
        w.wall_spots.append((side, w.X(x), w.Y(y)))
    e = .1
    for side in ("south", "north", "west", "east"):
        lo, hi = (x0, x1) if side in ("south", "north") else (y0, y1)
        cur = lo
        for a, b in sorted((max(lo, g[1]), min(hi, g[2])) for g in open_ if g[0] == side) + [(hi, hi)]:
            if a - cur > .3:
                r = {"south": (cur, y0, a, y0 + e), "north": (cur, y1 - e, a, y1), "west": (x0, cur, x0 + e, a), "east": (x1 - e, cur, x1, a)}[side]
                w.after(w.B, r[0], r[1], z, r[2], r[3], z + lip, "stone")
            cur = max(cur, b)
    if hatch:
        x, y, side, *how = hatch
        low = z - FH
        w.room(x, y, x + 1, y + 1, "hall0", low, FH + 40, lit=False)
        cx, cy = x + .5, y + .5
        if not any(q.z0 == low and q.x0 <= w.X(cx) <= q.x1 and q.y0 <= w.Y(cy) <= q.y1 for q in w.zones[:-1]):
            print(f"hatch over solid ground at {x} {y}")
        for r, f in w.solid_furniture:
            if f == low and r[0] < x + 1 and r[2] > x and r[1] < y + 1 and r[3] > y:
                print(f"hatch over furniture at {x} {y}")
        p = {"west": (x, cy), "east": (x + 1, cy), "south": (cx, y), "north": (cx, y + 1)}[side]
        (w.rope if how else w.climb)(outside[side], *p, low, z + 6)
        for r in ((x - .1, y - .1, x + 1.1, y), (x - .1, y + 1, x + 1.1, y + 1.1), (x - .1, y, x, y + 1), (x + 1, y, x + 1.1, y + 1)):
            w.after(w.B, r[0], r[1], z, r[2], r[3], z + 3, "strip", world="float")
    for t in things:
        w.after(thing, w, z, *t)
    w.place(name, (x0 + x1) / 2 if not hatch else hatch[0] + .5, (y0 + y1) / 2 if not hatch else hatch[1] + (1.8 if hatch[2] != "north" else -.8), z)


def thing(w, z, c, x, y, turn=0):
    """Objects on a roof; (x, y) is the middle."""
    m, X, Y = w.m, w.X(x), w.Y(y)

    def b(u0, v0, z0, u1, v1, z1, tex, thin=False, **k):
        q = (u0, v0, u1, v1) if not turn else (v0, u0, v1, u1)
        m.box(X + q[0], Y + q[1], z + z0, X + q[2], Y + q[3], z + z1, {"*": tex, **(NB if z0 == 0 else {}), **k}, m.small if thin else None)
    if c == "ac":
        b(-34, -22, 0, 34, 22, 44, "metal")
        m.cyl("z", X, Y, 15, z + 44, z + 48, {"*": "dark", "bottom": "NULL"}, 8, to=m.small)
    elif c == "watertank":
        for u in (-22, 18):
            for v in (-22, 18):
                b(u, v, 0, u + 4, v + 4, 26, "metal", True)
        m.cyl("z", X, Y, 32, z + 26, z + 92, {"*": "blue"}, 9)
    elif c == "chimney":
        b(-20, -20, 0, 20, 20, 74, "red")
        b(-24, -24, 74, 24, 24, 80, "stone")
    elif c == "dish":
        b(-3, -3, 0, 3, 3, 34, "metal")
        m.cyl("y" if not turn else "x", *((X, z + 48) if not turn else (Y, z + 48)), 24, (Y if not turn else X) - 3, (Y if not turn else X) + 3, {"*": "white"}, 10)
    elif c == "vent":
        b(-60, -14, 10, 60, 14, 38, "metal")
        b(-60, -14, 0, -50, 14, 10, "dark"), b(50, -14, 0, 60, 14, 10, "dark")
    elif c == "laundry":
        b(-90, -2, 0, -86, 2, 80, "wood"), b(86, -2, 0, 90, 2, 80, "wood"), b(-86, -1, 77, 86, 0, 78, "dark", True)
        cloth = []
        for u, n in ((-78, "white"), (-36, "red"), (6, "blue"), (46, "yellow")):
            q = (X + u, Y - 1, X + u + 34, Y) if not turn else (X - 1, Y + u, X, Y + u + 34)
            m.box(q[0], q[1], z + 34, q[2], q[3], z + 77, {"*": n}, cloth)
        m.ent("func_illusionary", cloth, skin=-1)
    elif c == "solar":
        for u in (-60, 4):
            q = [(X + u, Y - 26, z + 14), (X + u + 56, Y - 26, z + 14), (X + u, Y + 26, z + 48), (X + u + 56, Y + 26, z + 48), (X + u, Y + 26, z), (X + u + 56, Y + 26, z), (X + u, Y - 26, z), (X + u + 56, Y - 26, z)]
            m.hull(q, "blue")
    elif c == "seat":
        b(-40, -14, 14, 40, 14, 18, "wood"), b(-36, -10, 0, -30, 10, 14, "wood", True), b(30, -10, 0, 36, 10, 14, "wood", True)
    elif c == "hut":
        b(-44, -40, 0, 44, 40, 86, "wood", north=(art(w, "h_door2"), "fit"))
        b(-50, -46, 86, 50, 46, 92, "metal")
    elif c == "scope":
        b(-4, -4, 0, 4, 4, 36, "metal"), b(-26, -8, 36, 26, 8, 52, "white"), b(26, -10, 34, 34, 10, 54, "dark")
    else:
        raise ValueError(c)
