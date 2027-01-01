"""Build GoldSrc .map files from convex hulls, plus WAD3 textures.

Every brush is the convex hull of integer points, so boxes, ramps, prisms and
cones share one code path.
"""
import itertools
import math
import random
import struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


# ---------------------------------------------------------------- textures
def noisy(w, h, rgb, sigma=16, blur=0.6):
    """Flat colour with tileable grain."""
    n = Image.effect_noise((w, h), sigma)
    big = Image.new("L", (w * 3, h * 3))
    for i in range(9):
        big.paste(n, (i % 3 * w, i // 3 * h))
    n = big.filter(ImageFilter.GaussianBlur(blur)).crop((w, h, 2 * w, 2 * h))
    return Image.merge("RGB", [n.point(lambda v, c=c: max(0, min(255, c + v - 128))) for c in rgb])


def text(img, lines, fill=(20, 20, 20)):
    """Draw (string, size, y) lines, centred and shrunk to fit the width."""
    d = ImageDraw.Draw(img)
    for s, size, y in lines:
        while True:
            try:
                font = ImageFont.truetype(FONT, size)
            except OSError:
                font = ImageFont.load_default(size)
            if d.textlength(s, font=font) <= img.width - 8 or size <= 6:
                break
            size -= 1
        d.text((img.width / 2, y), s, font=font, fill=fill, anchor="mm")
    return img


def label(w, h, bg, lines, fg=(20, 20, 20), frame=None, sigma=8):
    """Sign with centred text lines."""
    img = noisy(w, h, bg, sigma)
    if frame:
        ImageDraw.Draw(img).rectangle((3, 3, w - 4, h - 4), outline=frame, width=4)
    return text(img, lines, fg)


def ladder_picture():
    """Two rails and rungs with nothing between them, 32 x 32: stands in for {ladder1 of the game, under its name (lab/classic.py takes ours out, the player's own game puts its picture there)."""
    rnd = random.Random(5)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for y in range(32):
        for x in range(32):
            rail = 1 if x < 5 else -1 if x > 26 else 0
            rung = 5 <= x <= 26 and y % 16 in (6, 7, 8, 9)
            if rail or rung:
                v = {0: 150, 1: 176, 2: 160, 3: 132, 4: 92}[x if rail == 1 else x - 27] if rail else {6: 184, 7: 158, 8: 126, 9: 82}[y % 16]
                v += rnd.uniform(-10, 10)
                img.putpixel((x, y), (int(v), int(v * .95), int(v * .86), 255))
    return img


def miptex(name, img):
    assert len(name) <= 15 and img.width % 16 == 0 and img.height % 16 == 0, name
    if name[0] == "{":                                                                  # colour 255 of the palette is what one looks through
        w, h = img.size
        see = img.convert("RGBA").getchannel("A").point(lambda a: 255 if a < 128 else 0)
        q = img.convert("RGB").quantize(255)
        pal = (bytes(q.getpalette() or [])[:765].ljust(765, b"\0") + b"\0\0\xff")
        q.paste(255, mask=see)
        mips = [q.tobytes()] + [q.resize((w // s, h // s), Image.NEAREST).tobytes() for s in (2, 4, 8)]
        offs = [40 + sum(map(len, mips[:i])) for i in range(4)]
        return struct.pack("<16s6I", name.encode(), w, h, *offs) + b"".join(mips) + struct.pack("<H", 256) + pal + b"\0\0"
    q = img.convert("RGB").quantize(251 if name[0] == "!" else 256)
    pal = bytes(q.getpalette() or [])[:768].ljust(768, b"\0")
    if name[0] == "!":
        # The engine reads underwater fog from palette entries 3 (colour) and 4 (density), so keep both free of pixels.
        mean = bytes(int(v * 0.6) for v in img.convert("RGB").resize((1, 1), Image.BOX).getpixel((0, 0)))
        pal = (pal[:9] + mean + bytes((40, 0, 0)) + pal[9:])[:768]
        q = q.point([i if i < 3 else min(i + 2, 255) for i in range(256)])
        q.putpalette(pal)
    w, h = img.size
    mips = [q.tobytes()]
    for s in (2, 4, 8):
        mips.append(img.convert("RGB").resize((w // s, h // s), Image.BOX).quantize(palette=q, dither=0).tobytes())
    offs = [40 + sum(map(len, mips[:i])) for i in range(4)]
    return struct.pack("<16s6I", name.encode(), w, h, *offs) + b"".join(mips) + struct.pack("<H", 256) + pal + b"\0\0"


def write_wad(path, textures):
    body = entries = b""
    for name, img in textures.items():
        data = miptex(name, img)
        entries += struct.pack("<3I4B16s", 12 + len(body), len(data), len(data), 0x43, 0, 0, 0, name.encode())
        body += data
    with open(path, "wb") as f:
        f.write(struct.pack("<4s2I", b"WAD3", len(textures), 12 + len(body)) + body + entries)


# ---------------------------------------------------------------- geometry
def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def hull_faces(points):
    """[(outward normal, points on the face)] of the convex hull of integer points."""
    pts = sorted(set(tuple(int(round(c)) for c in p) for p in points))
    found = {}
    for a, b, c in itertools.combinations(pts, 3):
        n = cross(sub(b, a), sub(c, a))
        if n == (0, 0, 0):
            continue
        g = math.gcd(*n)
        n = tuple(v // g for v in n)
        side = [dot(n, p) - dot(n, a) for p in pts]
        if min(side) < 0 < max(side):
            continue
        if max(side) > 0:
            n = tuple(-v for v in n)
        found.setdefault(n, [p for p, s in zip(pts, side) if s == 0])
    assert len(found) >= 4, f"flat brush: {pts}"
    return list(found.items())


def cut(box, *holes):
    """Box minus axis-aligned holes, as a list of boxes."""
    out = [tuple(box)]
    for h in holes:
        rest = []
        for b in out:
            if any(max(b[k], h[k]) >= min(b[k + 3], h[k + 3]) for k in range(3)):
                rest.append(b)
                continue
            b = list(b)
            for k in range(3):
                if b[k] < h[k]:
                    rest.append(tuple(b[:k + 3] + [h[k]] + b[k + 4:]))
                    b[k] = h[k]
                if b[k + 3] > h[k + 3]:
                    rest.append(tuple(b[:k] + [h[k + 3]] + b[k + 1:]))
                    b[k + 3] = h[k + 3]
        out = rest
    return out


def ring(c1, c2, r, n):
    """n-gon with a flat bottom edge."""
    return [(c1 + r * math.sin(math.pi * (2 * i + 1) / n), c2 - r * math.cos(math.pi * (2 * i + 1) / n)) for i in range(n)]


def lift(axis, p, v):
    return {"x": (v, *p), "y": (p[0], v, p[1]), "z": (*p, v)}[axis]


class Map:
    def __init__(self, textures, scales):
        textures.setdefault("{ladder1", ladder_picture())
        self.sizes = {k: v.size for k, v in textures.items()}
        self.scales = scales
        self.world, self.detail, self.small, self.ents, self.ghostly = [], [], [], [], []          # ghostly: seen and shot, but players collide with something simpler (CLIP)
        self.layer = self.detail
        self.nowhere = (0, 0, 0)     # where logic-only entities are parked
        self.ladder_tex = "g_ladder"

    # A texture is a name, (name, scale), (name, "fit"), or a dict keyed by
    # side: top bottom north south east west, with "*" for the rest.
    # Scale ("wrap", times, n) wraps a label around an upright n-sided cylinder.
    def hull(self, points, tex, to=None):
        faces, seen = [], []
        for n, on in hull_faces(points):
            size = math.sqrt(dot(n, n))
            u = tuple(v / size for v in n)
            k = max(range(3), key=lambda i: abs(u[i]))
            side = (("west", "east"), ("south", "north"), ("bottom", "top"))[k][u[k] > 0]
            t = tex(u) if callable(tex) else tex.get(side, tex.get("*", "NULL")) if isinstance(tex, dict) else tex
            name, scale = t if isinstance(t, tuple) else (t, self.scales.get(t, 1))
            seen.append((u, n, on, name, scale))
        tape = getattr(self, "tape", None)                                                       # drawn.py: a mesh shows these faces, the block keeps none. Scale 2 tells lod.py that this block does stop the eye
        if tape and any((self.layer if to is None else to) is q for q in tape.layers):
            took = tape.note([(u, on, name, scale) for u, n, on, name, scale in seen])
            seen = [(u, n, on, "NULL", 2) if t else (u, n, on, name, scale) for t, (u, n, on, name, scale) in zip(took, seen)]
        faces = [self.face(*q) for q in seen]
        (self.layer if to is None else to).append("{\n" + "\n".join(faces) + "\n}\n")

    def face(self, u, n, on, name, scale):
        a, b, c = max(itertools.combinations(on, 3), key=lambda t: dot(*[cross(sub(t[1], t[0]), sub(t[2], t[0]))] * 2))
        if dot(cross(sub(a, b), sub(c, b)), n) < 0:
            a, c = c, a
        if abs(u[2]) > 0.75:
            s, t = (1, 0, 0), (0, -1, 0)
        else:
            h = math.hypot(u[0], u[1])
            s, t = (-u[1] / h, u[0] / h, 0), (0, 0, -1)
        if name.startswith("scroll"):           # the engine moves these along s: let them run down
            s, t = t, s
        out = []
        for vec, texels in zip((s, t), self.sizes[name]):
            k, off = scale, 0
            if scale == "fit":
                along = [dot(vec, p) for p in on]
                k = (max(along) - min(along)) / texels
                off = -min(along) / k
            elif isinstance(scale, tuple) and scale[0] == "across":                       # once from side to side, and as large the other way
                along = [dot(vec, p) for p in on]
                wide = [dot(s, p) for p in on]
                k = (max(wide) - min(wide)) / self.sizes[name][0]
                off = -min(along) / k
            elif isinstance(scale, tuple):
                along = [dot(vec, p) for p in on]
                wide, mid = max(along) - min(along), (max(along) + min(along)) / 2
                if vec[2]:
                    k, off = wide / texels, -min(along) / wide * texels
                else:
                    turn = scale[1] * texels
                    k = wide * scale[2] / turn
                    off = (math.atan2(u[1], u[0]) / math.tau * turn - mid / k) % texels
            out.append(("[ %.6g %.6g %.6g %.6g ]" % (*vec, off), k))
        pts = " ".join("( %d %d %d )" % p for p in (a, b, c))
        return f"{pts} {name} {out[0][0]} {out[1][0]} 0 {out[0][1]:.6g} {out[1][1]:.6g}"

    def box(self, x0, y0, z0, x1, y1, z1, tex, to=None):
        assert x0 < x1 and y0 < y1 and z0 < z1, (x0, y0, z0, x1, y1, z1)
        self.hull(itertools.product((x0, x1), (y0, y1), (z0, z1)), tex, to)

    def shell(self, box, holes, tex, to=None):
        for b in cut(box, *holes):
            t = tex
            if isinstance(tex, dict) and tex.get("bottom") == "NULL" and b[2] > box[2]:
                t = {k: v for k, v in tex.items() if k != "bottom"}     # a ceiling or lintel, visible from below
            self.box(*b, t, to)

    def prism(self, axis, poly, lo, hi, tex, to=None):
        """Extrude a convex polygon. Its plane is the two other axes, in x-y-z order."""
        self.hull([lift(axis, p, v) for p in poly for v in (lo, hi)], tex, to)

    def cyl(self, axis, c1, c2, r, lo, hi, tex, n=12, r2=None, to=None):
        a, b = ring(c1, c2, r, n), ring(c1, c2, r if r2 is None else r2, n)
        self.hull([lift(axis, p, lo) for p in a] + [lift(axis, p, hi) for p in b], tex, to)

    def tube(self, axis, c1, c2, ri, ro, lo, hi, tex, n=8, to=None):
        a, b = ring(c1, c2, ri, n), ring(c1, c2, ro, n)
        for i in range(n):
            self.prism(axis, (a[i - 1], a[i], b[i], b[i - 1]), lo, hi, tex, to)

    def plank(self, axis, a, b, lo, hi, tex, thick=12, to=None):
        """Board whose top runs from a to b, both (horizontal, z), with width lo..hi across."""
        poly = [a, b, (b[0], b[1] - thick), (a[0], a[1] - thick)]
        self.prism(axis, poly, lo, hi, tex, to)

    def ent(self, cls, brushes=None, **kv):
        self.ents.append(({"classname": cls, **kv}, brushes or []))

    def ladder(self, side, x, y, z0, z1, tex=None, width=64):
        """Climbable board. (x, y) is the middle of its back, side is the way it faces."""
        w, tex = width // 2, tex or self.ladder_tex
        dx, dy = {"south": (0, -1), "north": (0, 1), "west": (-1, 0), "east": (1, 0)}[side]

        def slab(a, b, lo, hi):
            xs = sorted((x + dx * a, x + dx * b)) if dx else (x - w, x + w)
            ys = sorted((y + dy * a, y + dy * b)) if dy else (y - w, y + w)
            return xs[0], ys[0], lo, xs[1], ys[1], hi
        self.ladder_look(x + dx * 2, y + dy * 2, (dx, dy), z0, z1)
        zone = []
        self.box(*slab(3, 8, z0, z1), "AAATRIGGER", zone)
        self.ent("func_ladder", zone)

    def ladder_look(self, x, y, out, z0, z1, wide=32):
        """The ladder one sees: a flat picture nobody can bump into or stand on. (x, y) is its middle, `out` the way it faces."""
        s = (-out[1], out[0])
        pts = [(round(x + s[0] * u + out[0] * v), round(y + s[1] * u + out[1] * v), z) for u in (-wide / 2, wide / 2) for v in (0, 2) for z in (z0, z1)]
        b = []
        self.hull(pts, lambda u: ("{ladder1", ("across",)) if abs(u[0] * out[0] + u[1] * out[1]) > .8 else "NULL", b)
        self.ent("func_illusionary", b, rendermode=4, renderamt=255)

    def sign(self, side, x, y, z, w, h, tex, back="NULL"):
        """Thin picture on a wall, one polygon. (x, y, z) is the middle of its back. back: texture of the other side, for one that does not hang on a wall."""
        a, b = w // 2, h // 2
        box = {"south": (x - a, y - 3, x + a, y), "north": (x - a, y, x + a, y + 3),
               "west": (x - 3, y - a, x, y + a), "east": (x, y - a, x + 3, y + a)}[side]
        self.box(box[0], box[1], z - b, box[2], box[3], z + b, {side: (tex, "fit"), "*": back}, self.small)

    def zone(self, cls, box, **kv):
        b = []
        self.box(*box, "AAATRIGGER", b)
        self.ent(cls, b, **kv)

    def write(self, path, **world):
        def keys(kv):
            return "".join('"%s" "%s"\n' % (k, " ".join(f"{c:g}" for c in v) if isinstance(v, tuple) else v) for k, v in kv.items())
        with open(path, "w") as f:
            f.write("{\n" + keys({"classname": "worldspawn", "mapversion": 220, **world}) + "".join(self.world) + "}\n")
            # Level 2 props do not cut the faces of level 1 brushes, which saves polygons.
            for level, brushes in ((1, self.detail), (2, self.small), (1, self.ghostly)):
                if brushes:
                    f.write("{\n" + keys({"classname": "func_detail", "zhlt_detaillevel": level, **({"zhlt_noclip": 1} if brushes is self.ghostly else {})}) + "".join(brushes) + "}\n")
            for kv, brushes in self.ents:
                f.write("{\n" + keys(kv) + "".join(brushes) + "}\n")
        print(f"{len(self.world)} world, {len(self.detail) + len(self.small)} detail, "
              f"{sum(len(b) for _, b in self.ents)} entity brushes, {len(self.ents)} entities")
