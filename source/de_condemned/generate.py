"""de_condemned: a housing block that comes down while people fight in it. Twice in a round a horn, dust, then a wall falls: one way less, one way more. Plan in cells of 128 units."""
import math
import sys
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Point, Polygon
from town import Town
from wild import *
import photo as F_
import blasts
from streets import Dress

F_.install()
UP, G, TOP, HIGH = 144, -144, 320, 480                                            # upper floor, cellars, houses along the streets, blocks round the yard
FIRST, SECOND, WARN = 46, 86, 5                                                   # seconds after the round began (6 of them are freeze time), and how long the horn goes before
w = Town("de_condemned", "Condemned", """
The old estate comes down today, and nobody told the crew that you
are inside. A soft horn and falling dust: five seconds later a wall falls.
After 40 seconds: the chimney and the south wall of the middle block.
After 80 seconds: the wall of site A, and a bridge above the lane.
Terrorists: blow up the gutted flats (A) or the boiler house (B).
The yellow detonators set a charge off early.
""", (18.5 * 128, 21.5 * 128), top=660, bottom=-300, wall="brick", floor="asphalt", roof="felt", sky="condemned", sun=(255, 236, 208, 150), amb=(188, 198, 214, 400), angle=215, pitch=-46, lamp=(255, 222, 176), longest=3000, budget=1500)
m = w.m
w.steps_drawn = True
D = F_.dyed

# ------------------------------------------------------------ surfaces. A storey is 144 high, a picture of 224 dots at scale 9/7 shows two of them
STOREY = 9 / 7


def storeys(base, band=(150, 146, 138), soot=.25, seed=1):
    """wall of an estate block: brick with the edge of a concrete floor every storey, and what the gutters let run down"""
    im = base.resize((512, 224)).convert("RGB")
    con = D("concrete_wall_006", band, 512, 224, keep=.2)
    d = ImageDraw.Draw(im)
    for y in (0, 112):
        im.paste(con.crop((0, y, 512, y + 13)), (0, y))
        d.line((0, y + 13, 512, y + 13), fill=(58, 52, 48)), d.line((0, y, 512, y), fill=(176, 172, 162))
    a = np.array(im).astype(float)
    r = np.random.default_rng(seed)
    run = np.convolve(r.random(560), np.ones(9) / 9, "same")[24:536]
    down = np.tile(np.concatenate([np.linspace(1, 0, 112)] * 2)[:, None], (1, 512))
    a *= 1 - soot * down[..., None] * np.clip((run - .47) * 9, 0, 1)[None, :, None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def ghosts(seed=1):
    """What stays on a wall when the rooms before it are gone: a strip of wallpaper here, tiles there, the line of the stairs, soot of a stove"""
    r = random.Random(seed)
    im = D("rough_plaster_broken", (158, 148, 134), 512, 224, keep=.4)
    pap = [((168, 176, 150), "beige_wall_001"), ((178, 140, 112), "beige_wall_001"), ((128, 148, 160), "plastered_wall_03"), ((188, 172, 126), "beige_wall_001"), ((196, 196, 186), "square_tiles"), ((150, 160, 140), "painted_plaster_wall")]
    r.shuffle(pap)
    for f in (0, 1):
        x = 0
        for i in range(4):
            L = 128
            rgb, n = pap[(f * 3 + i) % 6]
            p = D(n, rgb, 256, 256, keep=.2, contrast=.8).crop((0, 0, L - 7, 97))
            k = Image.new("L", p.size, 255)
            e = ImageDraw.Draw(k)
            for _ in range(7):                                                   # torn
                a, b = r.randint(0, L), r.choice((0, 97, r.randint(0, 97)))
                e.polygon([(a + r.randint(-26, 26), b + r.randint(-20, 20)) for _ in range(5)], fill=0)
            q = p.convert("RGB")
            t = ImageDraw.Draw(q)
            if n == "beige_wall_001":
                for v in range(4, L, 12):
                    t.line((v, 0, v, 97), fill=tuple(int(c * .9) for c in rgb))
            im.paste(q, (x + 4, 112 * f + 14), k)
            x += L
    d = ImageDraw.Draw(im)
    for f in (0, 112):                                                            # where the floor was: a slot and the ends of the beams
        d.rectangle((0, f, 512, f + 12), fill=(96, 86, 78))
        for x in range(6, 512, 32):
            d.rectangle((x, f + 2, x + 9, f + 11), fill=(48, 38, 32))
    for x in range(0, 512, 128):
        d.rectangle((x - 3, 0, x + 3, 224), fill=(112, 100, 90))
    return im


def paper(rgb, stripes=0, seed=1, low=None):
    im = F_.blend(D("beige_wall_001", rgb, 256, 256, keep=.12, contrast=.7), D("rough_plaster_broken", (150, 142, 130), 256, 256, keep=.4), seed, .22, .12)
    if stripes:
        a = np.array(im).astype(float)
        a[:, np.arange(256) % stripes < stripes // 3] *= .9
        im = Image.fromarray(a.astype(np.uint8))
    return im


def bricks(rgb):
    """courses of brick of the right size: the photo at half scale"""
    q = D("brick_wall_006", rgb, 256, 256, keep=.3, contrast=.85)
    im = Image.new("RGB", (512, 256))
    im.paste(q, (0, 0)), im.paste(q, (256, 0))
    return im.crop((0, 16, 512, 240))


w.add("brick", storeys(bricks((146, 118, 94))), STOREY)
w.add("redbrick", storeys(bricks((128, 86, 70)), seed=2), STOREY)
w.add("render", storeys(F_.blend(D("plastered_wall_03", (176, 174, 160), 512, 512, keep=.15), D("rough_plaster_brick_02", (140, 112, 92), 512, 512, keep=.5), 3, .2, .2).crop((0, 0, 512, 224)), seed=3, soot=.35), STOREY)
w.add("bluewall", storeys(F_.blend(D("plastered_wall_03", (128, 150, 158), 512, 512, keep=.15), D("rough_plaster_broken", (150, 146, 138), 512, 512, keep=.4), 5, .2, .2).crop((0, 0, 512, 224)), seed=5, soot=.35), STOREY)
w.add("ghost", ghosts(1), STOREY)
w.add("plinth", D("concrete_wall_006", (128, 124, 116), 512, 256, keep=.25), 1.2)
w.add("asphalt", F_.blend(D("asphalt_02", (92, 90, 88), 512, 512, keep=.2, contrast=.8), D("brown_mud_02", (112, 98, 80), 512, 512, keep=.3), 4, .25, .3), 1.4)
w.add("yard", F_.blend(D("brown_mud_rocks_01", (116, 102, 86), 512, 512, keep=.3, contrast=.6), D("cracked_concrete", (122, 116, 106), 512, 512, keep=.3), 6, .35, .3), 1.4)
w.add("grass", F_.blend(D("forest_ground_04", (84, 92, 56), 512, 512, keep=.3), D("brown_mud_02", (112, 98, 78), 512, 512, keep=.3), 8, .3, .3), 1.4)
w.add("concfloor", D("concrete_floor_worn_001", (138, 132, 122), 512, 512, keep=.3), 1.3)
w.add("lino", F_.blend(D("checkered_pavement_tiles", (132, 128, 112), 256, 256, keep=.25, contrast=.7), D("concrete_floor_worn_001", (128, 122, 112), 256, 256, keep=.3), 2, .3, .15), 1.2)
w.add("boards", D("old_wood_floor", (128, 100, 72), 256, 256, keep=.3), 1.2)
w.add("slabceil", D("concrete_slab_wall", (150, 146, 138), 256, 256, keep=.2, contrast=.7), 1.5)
w.add("pgreen", paper((156, 170, 140), 24, 1), 1.2)
w.add("prose", paper((188, 148, 126), 16, 2), 1.2)
w.add("pblue", paper((136, 156, 168), 32, 3), 1.2)
w.add("pyellow", paper((194, 176, 124), 0, 4), 1.2)
w.add("stairpaint", D("painted_plaster_wall", (164, 168, 150), 256, 256, keep=.2, contrast=.8), 1.2)
w.add("bricks_in", D("white_bricks", (152, 146, 134), 512, 512, keep=.2, contrast=.55), 1.2)
w.add("cellar", D("medieval_wall_01", (118, 108, 96), 512, 512, keep=.3), 1.3)
w.add("felt", D("asphalt_02", (84, 84, 84), 256, 256, keep=.15, contrast=.6), 1.4)
w.add("frames", D("concrete_wall_006", (146, 142, 134), 128, 128, keep=.2), 1.4)
w.add("woodtrim", D("weathered_brown_planks", (112, 90, 68), 128, 128, keep=.2), 1)
w.add("steelwork", D("rusty_painted_metal", (84, 74, 68), 128, 128, keep=.2, contrast=.7), 1)
w.add("broken", D("rustic_stone_wall", (142, 134, 122), 256, 256, keep=.3, contrast=1.2), 1)
w.add("stack", D("brick_wall_006", (128, 78, 60), 256, 256, keep=.4), 1)
w.add("rung", F_.surface("rusty_metal_02", 64, 64, .95, (1, .92, .8), .4), 1)

U = lambda p: [(x * 128, y * 128) for x, y in p]  # noqa: E731


def box_(x0, x1, y0, y1):
    return U([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def place(n, pts, top=HIGH, floor="yard", **kv):
    return w.place(n, U(pts), 0, top, floor=floor, **kv)


def lane(n, *pts, wide=240, top=TOP, floor="asphalt", **kv):
    return w.lane(n, [(x * 128, y * 128, z, wide) for x, y, z in pts], top, floor=floor, **kv)


def room(n, x0, x1, y0, y1, z=0, h=None, wall="pgreen", floor="lino", ceil="slabceil", **kv):
    return w.inside(n, box_(x0, x1, y0, y1), z, h or (128 if z < UP else 112), wall, floor, ceil, **kv)


def gap(x0, x1, y0, y1, z=0, h=108, tex="frames", floor="concfloor", rank=.8):
    return w.inside("gap", box_(x0, x1, y0, y1), z, h, tex, floor, tex, rank=rank)


def stair(n, a, b, wide=92, wall="stairpaint", floor="concfloor", h=112):
    w.lane(n, [(a[0] * 128, a[1] * 128, a[2], wide), (b[0] * 128, b[1] * 128, b[2], wide)], 0, wall=wall, floor=floor, ceil="slabceil", h=h, rank=1.3)


# ------------------------------------------------------------ outside
place("terraces", [(-2.2, 15.4), (4.6, 14.8), (5.4, 17), (5.4, 21.6), (4.4, 23.4), (-2.2, 23)], TOP, "asphalt")
place("east square", [(33.6, 15.4), (39, 15.2), (39, 24.6), (33.8, 24.4)], TOP, "asphalt")
place("west yard", [(10.2, 14.6), (16, 15), (16, 26.4), (15, 26.8), (10.4, 26.2)])
place("the gap", [(15, 24.2), (26, 24.2), (26, 26.8), (15, 26.8)])
place("south yard", [(13.4, 11.4), (28, 11.4), (28, 16.9), (13.4, 16.9)])
place("east yard", [(24.4, 15.2), (30.6, 15.6), (30.6, 24.4), (26, 26.8), (24.4, 26.8)])
place("drying green", [(13.6, 38.4), (27, 38.4), (27.6, 43), (13.2, 43.2)], TOP, "grass")
lane("estate road", (5, 19, 0), (7.8, 21.3, 0), (10.6, 18.8, 0), wide=230), lane("gate road", (30.2, 21.8, 0), (32.1, 22.1, 0), (34, 19.6, 0), wide=250)
lane("north street", (2, 22.6, 0), (3, 28, 0), (4.4, 33, 0), (9, 35, 0), (14.3, 33.2, 0))
lane("south street", (2.4, 15.6, 0), (3.4, 10, 0), (7.4, 6.6, 0), (14, 5.6, 0), (20.4, 6.6, 0))
lane("north alley", (14, 25.4, 0), (13.2, 29, 0), (10.8, 34.6, 0), wide=170), lane("south alley", (12.4, 15.4, 0), (12, 5.8, 0), wide=170)
lane("green west", (9, 34.6, 0), (10.6, 39.6, 0), (14, 40.6, 0), wide=200, floor="grass"), lane("green east", (27, 40.6, 0), (32, 39.4, 0), (34.6, 33.4, 0), wide=200, floor="grass")
lane("east lane north", (37.4, 24, 0), (37.4, 29, 0), (34.4, 33.6, 0), (30, 34, 0), wide=220), lane("east lane south", (37, 15.8, 0), (36.2, 10.8, 0), (33.6, 8.8, 0), (30.4, 9, 0), wide=220)
lane("coal lane", (14, 5.4, 0), (16, 1.4, 0), (22.4, 1.4, 0), wide=180)
w.roofway("garage roofs", U([(8.2, 7), (11.3, 6.6), (11.3, 14.9), (8.2, 14.7)]), 112, TOP, floor="felt", wall="redbrick")

# ------------------------------------------------------------ the middle block: two halls below, flats above, a cellar with a duct to the boiler house
room("lobby", 16.6, 19.2, 18, 23.6, wall="stairpaint"), room("east hall", 19.8, 23.8, 17.6, 21.2, wall="pblue"), room("stairwell", 19.8, 23.8, 22, 23.6, wall="stairpaint", floor="concfloor", h=112)
gap(15.9, 16.7, 21.6, 22.5), gap(19.1, 19.9, 18.4, 19.3), gap(23.7, 24.5, 20, 20.8), gap(22.9, 23.7, 21.1, 22.1)
stair("middle stairs", (22.8, 22.8, 0), (20.4, 22.8, UP))
room("flat 4", 16.6, 20.5, 21.4, 23.6, UP, wall="prose", floor="boards"), room("flat 5", 16.6, 19.6, 17.4, 20.7, UP, wall="pyellow", floor="boards"), room("flat 6", 20.2, 23.8, 17.4, 21.2, UP, wall="pgreen")
gap(18.2, 19, 20.6, 21.5, UP, tex="woodtrim"), gap(19.5, 20.3, 18, 18.8, UP, tex="woodtrim")
gap(16.7, 17.8, 23.5, 24.3, UP), gap(17, 19.2, 16.8, 17.5, UP)                    # shut until the walls before them fall
for x0, x1, y0, y1 in ((15.9, 16.7, 18.9, 19.5), (23.7, 24.5, 18.6, 19.2), (15.9, 16.7, 22.2, 22.8)):
    gap(x0, x1, y0, y1, UP + 40, 60)
stair("cellar steps", (22.6, 19.2, 0), (22.6, 16.9, G), wide=96, wall="cellar")
w.lane("duct", [(x * 128, y * 128, G, 132) for x, y in ((22.6, 17.1), (22.6, 14.2), (28.4, 13), (28.4, 9.8), (26.5, 9.8))], 0, wall="cellar", floor="concfloor", ceil="slabceil", h=104)
stair("boiler steps", (24.4, 9.8, 0), (26.8, 9.8, G), wide=100, wall="cellar")

# ------------------------------------------------------------ A: the gutted block. Two storeys of flats have been cleared out, what is left hangs on the walls
room("gutted hall", 18.4, 24.2, 27.8, 34.6, h=262, wall="ghost", floor="concfloor")
room("west entrance", 15, 18, 29.6, 34.2, wall="stairpaint"), room("flat 7", 15, 18, 28, 34.2, UP, wall="pblue", floor="boards")
gap(14.1, 15.1, 32.5, 33.4), gap(17.9, 18.5, 30.6, 31.5), gap(16.7, 17.8, 26.7, 28.1, UP), gap(17.9, 18.5, 32.4, 33.6, UP, tex="woodtrim")
stair("west stairs", (15.4, 30, 0), (15.4, 32.4, UP))
gap(23.2, 24, 26.7, 27.9), gap(18.75, 22.25, 26.75, 27.9, h=128)                    # the door, and what the second blast opens
room("wash house", 18.4, 24.2, 35.4, 37.6, wall="bricks_in", floor="lino"), gap(22.9, 23.7, 34.5, 35.5), gap(19, 19.8, 37.5, 38.5)
room("flat 1", 24.8, 29.2, 28, 32.4, wall="prose"), room("kitchen", 24.8, 26, 33, 36.6, wall="bricks_in"), room("flat 2", 26.6, 29.2, 33, 36.6, wall="pyellow")
gap(24.1, 24.9, 33.1, 33.9), gap(25, 25.8, 32.3, 33.1), gap(25.9, 26.7, 35.5, 36.3), gap(29.1, 30.2, 33.5, 34.3), gap(27, 27.8, 25.5, 28.1)
stair("east stairs", (28.8, 28.5, 0), (28.8, 30.9, UP)), room("flat 3", 24.8, 29.2, 30.8, 36.6, UP, wall="pblue", floor="boards"), gap(24.1, 24.9, 30.9, 32.3, UP, tex="woodtrim")
gap(29.1, 29.8, 32, 32.6, UP + 40, 60)

# ------------------------------------------------------------ B: the boiler house
room("boiler hall", 21.4, 29.6, 3.4, 10.8, h=262, wall="bricks_in", floor="concfloor")
gap(20.2, 21.5, 6.2, 7.1, h=116), gap(29.5, 30.6, 8.6, 9.5, h=116), gap(27, 27.8, 10.7, 11.5, h=116), gap(22.2, 23.5, 10.7, 11.5, h=120)
room("coal store", 23, 27.6, .2, 2.6, h=150, wall="cellar", floor="concfloor"), gap(26.4, 27.2, 2.5, 3.5), gap(22.1, 23.1, .95, 1.85)

for x, y, tex in ((0, 0, "redbrick"), (1.4, 12, "render"), (-3, 19, "redbrick"), (1, 26, "bluewall"), (6.6, 16.6, "bluewall"), (6.6, 23.4, "render"), (3, 36, "redbrick"), (9, 30, "redbrick"), (8, 38, "render"), (13.4, 30, "render"), (12.6, 37, "bluewall"), (13, 45, "redbrick"), (20, 45, "render"), (27, 45, "redbrick"),
                  (8, 3, "render"), (10, 10, "redbrick"), (13.6, 8.6, "render"), (17, 9, "redbrick"), (18, 4, "bluewall"), (13, 1, "redbrick"), (19, -1, "render"),
                  (17.6, 20.5, "brick"), (22.6, 20.5, "brick"), (17.6, 31, "brick"), (22, 31, "brick"), (27, 31, "brick"), (22, 36.8, "brick"), (27, 35.6, "brick"),
                  (25.5, 7, "redbrick"), (25.5, 1, "redbrick"), (32.4, 12, "render"), (32.2, 17, "bluewall"), (32.2, 23, "render"), (32.6, 28.6, "redbrick"), (30.4, 37, "bluewall"), (36, 37, "render"), (40, 30, "bluewall"), (41, 20, "redbrick"), (40, 9, "render"), (34, 3, "redbrick")):
    w.quarter(x * 128, y * 128, (tex, "plinth", 40))
for n, x, y, z in (("terraces", 1.6, 19, 0), ("east square", 36.4, 20, 0), ("north street", 4.4, 33, 0), ("south street", 7.4, 6.6, 0), ("west yard", 13, 20, 0), ("south yard", 19, 14, 0), ("east yard", 28, 20, 0), ("the gap", 20, 25.4, 0), ("drying green", 20, 40.8, 0), ("coal lane", 18, 1.4, 0), ("garage roofs", 10, 11, 112), ("lobby", 18, 21, 0), ("east hall", 21, 20, 0),
                   ("flat 4", 19, 22.4, UP), ("flat 5", 18, 19, UP), ("flat 6", 22, 19.4, UP), ("duct", 25, 13.7, G), ("flat 7", 17, 31, UP), ("west entrance", 17, 32, 0), ("wash house", 21, 36.5, 0), ("flat 1", 26.6, 30.6, 0), ("flat 2", 28, 35, 0), ("flat 3", 27, 34.6, UP), ("coal store", 25, 1.4, 0), ("north lane", 35, 32.4, 0), ("south lane", 35, 9.8, 0)):
    w.meta["places"][n] = (*w.P(x * 128, y * 128), z)
# ------------------------------------------------------------ teams, sites
T0, C0 = w.P(-.4 * 128, 19 * 128), w.P(35.3 * 128, 19.8 * 128)
for n, (x, y), t, yaw in (("T", T0, 1, 0), ("CT", C0, 2, 180)):
    w.spawns(t, [x + d for d in (-150, -50, 50, 150)], [y + d for d in (-120, -40, 40, 120)], 0, yaw, (x - 300, y - 300, 0, x + 300, y + 300, 160))
    w.meta["starts"][n] = (x, y, 0)
C = lambda v: (v + HALF) / 80  # noqa: E731
for k, n, p, (dx, dy) in (("A", "GUTTED FLATS", (21.3, 31.2), (3.2, 3.4)), ("B", "BOILER HOUSE", (25.4, 6.4), (4.2, 3.2))):
    a, b = (C(v) for v in w.P(p[0] * 128, p[1] * 128))
    w.site(k, n, a - dx, b - dy, a + dx, b + dy, 0, (a, b), [-4, 14], floor=False)
w.blunt(square=26)                                                              # no corner between two ways as sharp as a knife
w.carve_town()
exec(compile((w.out.parent / "dress.py").read_text(), "dress.py", "exec"))
if "plan" in sys.argv:
    w.picture()
w.finish()
