"""Standard check run for a normal-scale map. Each map's verify.py only lists its places and views."""
import sys
from multiprocessing import get_context
import numpy as np
from PIL import Image
from bspcheck import Bsp
from checks import Checker

STATE = {}


def _draw(name):
    return name, *STATE["bsp"].render(*STATE["views"][name])


def run(name, build, starts, places, sites, views, sky=(150, 196, 236), budget=600, longest=2000, launch_pads=(), shut=()):
    """sites = {"A": (box, planting spot), "B": ...}; box = x0, y0, x1, y1."""
    b = Bsp(build / f"{name}.bsp")
    b.sky = sky
    if "render" in sys.argv:
        STATE.update(bsp=b, views=views)
        with get_context("fork").Pool(3) as pool:   # children inherit the loaded map
            shots = pool.map(_draw, views)
        for part in range(0, len(shots), 4):
            sheet = Image.new("RGB", (1280, 800))
            for i, (_, img, _) in enumerate(shots[part:part + 4]):
                sheet.paste(img, (i % 2 * 640, i // 2 * 400))
            sheet.save(build / f"render{part // 4 + 1}.png")
        bad = {n: h for n, _, h in shots if h}
        print("views with holes:", bad or "none")
        return bool(bad)
    c = Checker(b, build, name)
    c.links()
    c.places()
    if b.of("ambient_generic"):
        c.sounds()
    c.routes(starts, {**{f"SITE {k}": spot for k, (_, spot) in sites.items()}, **places}, budget, launch_pads, shut)
    for k, (_, spot) in sites.items():
        near = {team: min((t for n, t in c.seen[team].items() if max(abs(n[i] - spot[i]) for i in range(3)) < 24), default=None) for team in starts}
        lead = near["T"] - near["CT"] if None not in near.values() else 0
        c.need(1.5 <= lead <= 4.5, f"CT lead at {k} is {lead:.1f} s, wanted about 2 to 4")
    first = c.sight(longest=longest)
    c.need(first >= 5, "the teams meet too early")
    if len(sites) == 2:
        (box_a, spot_a), (box_b, spot_b) = sites.values()
        eyes = [np.array([(n[0], n[1], n[2] + 60) for n in c.seen["T"] if q[0] < n[0] < q[2] and q[1] < n[1] < q[3] and abs(n[2] - s[2]) < 100
                          and n[0] % 48 < 16 and n[1] % 48 < 16], float) for q, s in ((box_a, spot_a), (box_b, spot_b))]
        i, j = (k.ravel() for k in np.meshgrid(range(len(eyes[0])), range(len(eyes[1]))))
        open_ = np.flatnonzero(b.sees(eyes[0][i], eyes[1][j]))
        lines = len(open_)
        for k in open_[::max(1, lines // 4)][:4]:
            print(f"  open: {eyes[0][i[k]].astype(int)} to {eyes[1][j[k]].astype(int)}")
        print(f"open lines between the sites: {lines} of {len(i)}")
        c.need(not lines, "the sites see each other")
        way = b.times(c.graph, min(c.seen["T"], key=lambda n: sum(abs(p - q) for p, q in zip(n, spot_a))))
        turn = min(t for n, t in way.items() if all(abs(p - q) < 24 for p, q in zip(n, spot_b)))
        print(f"rotation {' to '.join(sites)}: {turn:.1f} s")
        c.need(turn <= 10, "rotation is too long")
    return c.report()
