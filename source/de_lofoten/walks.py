"""Doors, stairs, jetties, ladders and swims that lab/walks.py tries with a real player. Positions in plan units."""
import math
UNIT, MID = 1, (2800, 2650)
U = lambda z: (">", z - 6)  # noqa: E731


def along(name, z, *p, goal=None):
    """Walk from point to point and arrive at the last one."""
    steps = [("go", round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360), round(math.dist(a, b) / 215 + .1, 2)) for a, b in zip(p, p[1:])]
    a, b = p[-2], p[-1]
    d = (b[0] - a[0], b[1] - a[1])
    k = abs(d[0]) > abs(d[1])
    v = (b[0] if k else b[1]) - (50 if d[0 if k else 1] > 0 else -50)
    g = (">" if d[0 if k else 1] > 0 else "<", v)
    return (name, (*p[0], z), steps, goal or ((g, None, None) if k else (None, g, None)))


def house(x, y, yaw):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return lambda u, v: (x + u * c - v * s, y + u * s + v * c)


ha, se, cq, cw, cg, cs, sh, sb = house(2400, 3480, 0), house(2610, 2300, 8), house(2640, 800, 14), house(2820, 1560, -6), house(3790, 960, 22), house(3230, 3500, -12), house(4270, 3960, 8), house(4640, 2730, -8)
TESTS = [
    # the fish hall
    along("hall, big south door", 24, ha(-240, -250), ha(-240, -100)), along("hall, east south door", 24, ha(185, -250), ha(185, -120)), along("hall, west gate", 24, ha(-470, 20), ha(-330, 20)), along("hall, east door", 24, ha(480, -98), ha(330, -98)),
    along("hall, back door", 24, ha(-138, 250), ha(-138, 120)), along("under the loft, south", 32, ha(0, -112), ha(130, -112)), along("under the loft, north", 32, ha(0, 100), ha(110, 100)), along("under the loft, between", 32, ha(182, -60), ha(182, 80)),
    along("hall stairs up", 32, ha(110, 165), ha(350, 165), goal=(None, None, U(176))), along("hall stairs down", 176, ha(345, 165), ha(100, 165), goal=(None, None, ("<", 60))), along("loft bridge in", 152, (2532, 3990), (2532, 3600)), along("loft bridge out", 176, (2532, 3600), (2532, 4010)),
    along("through the loft", 176, ha(140, -40), ha(340, -40)), ("hatch ladder up", (2120, 3385, -100), [("swim", 270, 1.2, -50), ("climb", 270, 2.6)], (None, None, U(32))), ("hatch down", (2198, 3425, 32), [("go", 180, .5), ("wait", 1)], (None, None, ("<", -30))),
    along("jump out of the loft door", 176, ha(380, 0), ha(560, 0), goal=((">", 2870), None, ("<", 60))),
    # the sea house
    along("sea house, south door", 24, se(-120, -200), se(-120, -80)), along("sea house, north door", 24, se(120, 200), se(120, 60)), along("sea house, east door", 24, se(270, -54), se(150, -54)), along("sea house, hall to parlour", 32, se(-100, -60), se(20, -60)),
    along("sea house, inner door", 32, se(90, -40), se(90, 70)), along("sea house stairs up", 32, se(-58, 30), se(-58, 94), se(-178, 94), goal=(None, None, U(160))), along("sea house, off the stairs", 160, se(-178, 92), se(-178, 0)), along("sea house stairs down", 160, se(-160, 94), se(-58, 94), goal=(None, None, ("<", 60))), along("sea house upstairs", 160, se(-60, -30), se(90, -30)),
    # cabins
    *[along(f"{n} {k}", z, f(*a), f(*b)) for n, f, z, w in (("ferry cabin", cq, 8, (("south", (-70, -190), (-70, -40)), ("north", (80, 190), (80, 50)), ("inner", (-40, 0), (80, 0)))), ("water cabin", cw, 24, (("south", (-70, -160), (-70, -40)), ("north", (80, 165), (80, 40)), ("inner", (-90, 0), (50, 0)))),
                                                            ("green cabin", cg, 8, (("south", (80, -190), (80, -50)), ("west", (-230, 40), (-90, 40)), ("inner", (-90, 0), (20, 0)))), ("white cabin", cs, 24, (("south", (60, -180), (60, -40)), ("west", (-230, -30), (-100, -30)), ("inner", (-60, 0), (80, 0)))),
                                                            ("shop", sh, 152, (("south", (-80, -190), (-80, -50)), ("east", (260, -60), (130, -60)), ("inner", (0, 0), (110, 0)))), ("shed", sb, 24, (("south", (0, -200), (-20, -80)), ("west", (-260, 0), (-130, 0))))) for k, a, b in w],
    # jetties
    along("jetty west of the ferry", 8, (1900, 1160), (1900, 1720), (2250, 2120)), along("jetty over the water cabin's deck", 8, (2790, 1180), (2800, 1410)), along("deck to the island", 24, (2850, 1720), (2790, 1860), (2740, 2060)), along("island to the hall, start", 24, (2470, 2560), (2360, 2860)), along("island to the hall, middle", 24, (2380, 2876), (2560, 3024)), along("island to the hall, end", 24, (2580, 3040), (2580, 3240)),
    along("island to the slip", 24, (3000, 2330), (3500, 2430), (4100, 2600)), along("island to the breakwater, start", 24, (2230, 2330), (1720, 2417)), along("island to the breakwater, end", 24, (1430, 2240), (960, 2240)), along("row to the crossing", 8, (3640, 1340), (3600, 1500), (3500, 1850), (3500, 2400)), along("crossing to the quay", 24, (3500, 2430), (3500, 2830), (3370, 3150)),
    # land
    along("breakwater", 8, (1150, 1250), (980, 1700), (900, 2250), (1000, 2850)), along("cove, south ramp down", 24, (1100, 3080), (1100, 3460)), along("cove, south ramp up", -36, (1100, 3450), (1100, 3060)), along("cove, east ramp down", 24, (1700, 3560), (1320, 3648)), along("cove, east ramp up", -36, (1330, 3646), (1720, 3555)),
    along("cove, north ramp up", -36, (980, 3920), (980, 4270)), along("quay steps up", 24, (3560, 3500), (3560, 4060)), along("quay steps down", 152, (3560, 4060), (3560, 3500)), along("yard road up", 24, (4390, 2980), (4440, 3480), (4430, 3680)), along("yard road down", 152, (4430, 3640), (4440, 3480), (4395, 2960)),
    along("road down to the cove", 152, (2000, 4060), (1720, 4130), (1500, 4060), (1400, 4000)), along("road up from the cove", 24, (1400, 4000), (1500, 4060), (1720, 4130), (2000, 4060)), along("quay to the headland", 24, (1880, 3640), (1700, 3500), (1560, 3400)),
    along("road tunnel up", 24, (4900, 2330), (4950, 2300), (5250, 2700), (5260, 3300), (5120, 3760), (4950, 4000)), along("road tunnel down", 152, (4950, 4000), (5120, 3760), (5260, 3300), (5250, 2700), (4950, 2300)), along("south tunnel", 8, (4240, 780), (4300, 800), (4760, 960), (5020, 1420), (4860, 1900)),
    along("row to the yard, west", 8, (3960, 1600), (4010, 1900)), along("row to the yard, east", 8, (4520, 1500), (4540, 1850)), along("slipway out of the water", -140, (3780, 2180), (4300, 2180), goal=(None, None, U(24))),
    # out of the water
    *[(f"ladder at {x}, {y}", (x + 26 * math.cos(math.radians(d)), y + 26 * math.sin(math.radians(d)), -90), [("swim", (d + 180) % 360, .9, -50), ("climb", (d + 180) % 360, 2.4)], (None, None, U(24))) for x, y, d in ((1948, 1550, 0), (3452, 2100, 180), (1551, 2374, 126), (2628, 3130, 0), (3060, 2210, 330), (2108, 2392, 80))],
    along("aboard the smack", 24, (1900, 1500), (1760, 1540)),
]
