"""The medina as data: places with heights, ways between them. `python3 plan.py` checks the times and draws plan.png. generate.py will build from the same tables."""
import heapq
import itertools
import math
from PIL import Image, ImageDraw, ImageFont

# name: (x, y, floor height, level)
PLACES = {
    "T": (560, 620, 0, "street"), "broken gate": (1150, 1080, 16, "street"), "potters' stairs": (1000, 2000, 96, "street"), "seven turns": (1950, 1380, 48, "street"),
    "souk mouth": (1500, 2720, 128, "street"), "covered souk": (2200, 2800, 128, "street"), "B": (2950, 2650, 128, "street"), "bakers' corner": (2780, 1420, 32, "street"),
    "dyers' street": (3560, 1180, 0, "street"), "A": (4480, 1420, -48, "street"), "leather stairs": (4420, 2480, 112, "street"), "well square": (3620, 2880, 144, "street"),
    "fort lane": (2900, 3760, 224, "street"), "weavers' passage": (1900, 3560, 192, "street"), "CT": (3820, 4560, 288, "street"), "rampart foot": (4420, 3560, 208, "street"),
    "big family's house": (2150, 2120, 112, "house"), "dyer's house": (3440, 1800, 64, "house"), "tea seller's house": (3560, 3330, 208, "house"),
    "potters' roof": (1420, 1820, 288, "roof"), "laundry roofs": (2180, 1880, 304, "roof"), "pigeon roof": (2820, 2050, 336, "roof"), "gallery of B": (2950, 2900, 272, "roof"),
    "drying roof": (3860, 1850, 240, "roof"), "tannery terrace": (4180, 1720, 128, "roof"), "weavers' roof": (2280, 3300, 368, "roof"), "rampart walk": (4000, 3120, 352, "roof"),
    "gate grate": (1420, 760, -144, "drain"), "cistern": (2420, 1620, -160, "drain"), "well bottom": (3360, 2420, -112, "drain"), "river mouth": (3900, 860, -176, "drain")}

# from, to, kind, how much longer than a straight line
WAYS = [
    ("T", "broken gate", "street", 1.05), ("broken gate", "potters' stairs", "street", 1.15), ("broken gate", "seven turns", "street", 1.25), ("potters' stairs", "souk mouth", "street", 1.1),
    ("souk mouth", "covered souk", "street", 1.1), ("covered souk", "B", "street", 1.05), ("seven turns", "bakers' corner", "street", 1.2), ("bakers' corner", "B", "street", 1.2),
    ("bakers' corner", "dyers' street", "street", 1.1), ("dyers' street", "A", "street", 1.1), ("A", "leather stairs", "street", 1.15), ("leather stairs", "well square", "street", 1.15),
    ("well square", "B", "street", 1.1), ("well square", "fort lane", "street", 1.15), ("fort lane", "CT", "street", 1.15), ("fort lane", "B", "street", 1.2), ("weavers' passage", "fort lane", "street", 1.15),
    ("weavers' passage", "souk mouth", "street", 1.15), ("CT", "rampart foot", "street", 1.1), ("rampart foot", "leather stairs", "street", 1.1),
    ("seven turns", "big family's house", "house", 1.15), ("big family's house", "covered souk", "house", 1.1), ("big family's house", "laundry roofs", "stairs", 1.6),
    ("bakers' corner", "dyer's house", "house", 1.1), ("dyer's house", "drying roof", "stairs", 1.4), ("dyer's house", "dyers' street", "house", 1.1), ("fort lane", "tea seller's house", "house", 1.1), ("tea seller's house", "rampart walk", "stairs", 1.4),
    ("tea seller's house", "well square", "house", 1.1), ("potters' stairs", "potters' roof", "ladder", 1.1), ("potters' roof", "laundry roofs", "roof", 1.05), ("laundry roofs", "pigeon roof", "roof", 1.1), ("pigeon roof", "gallery of B", "rope", 1.05),
    ("pigeon roof", "drying roof", "awning", 1.1), ("drying roof", "tannery terrace", "roof", 1.1), ("tannery terrace", "A", "drop", 1.1), ("weavers' passage", "weavers' roof", "ladder", 1.1), ("weavers' roof", "gallery of B", "roof", 1.1),
    ("gallery of B", "B", "drop", 1.6), ("rampart walk", "leather stairs", "stairs", 1.2), ("rampart walk", "rampart foot", "stairs", 1.2),
    ("T", "gate grate", "drain", 1.1), ("gate grate", "cistern", "drain", 1.15), ("cistern", "bakers' corner", "ladder", 1.1), ("cistern", "well bottom", "drain", 1.15), ("well bottom", "well square", "ladder", 1.0), ("well bottom", "B", "ladder", 1.0), ("cistern", "river mouth", "drain", 1.15), ("river mouth", "A", "drain", 1.1)]
ONEWAY = {"drop"}
SLOW = {"ladder": 1.6, "drain": 1.25, "rope": 1.3, "stairs": 1.15}      # crouching, wading, climbing


def graph(skip=()):
    G = {k: [] for k in PLACES}
    for a, b, kind, bend in WAYS:
        if kind in skip:
            continue
        d = math.dist(PLACES[a][:2], PLACES[b][:2]) * bend * SLOW.get(kind, 1)
        if kind == "ladder":
            d += abs(PLACES[a][2] - PLACES[b][2]) * 1.4
        G[a].append((b, d / 250))
        if kind not in ONEWAY:
            G[b].append((a, d / 250))
    return G


def ways(G, a, b=None, ban=()):
    T, P, Q = {a: 0}, {}, [(0, a)]
    while Q:
        t, n = heapq.heappop(Q)
        if t > T[n]:
            continue
        for m, d in G[n]:
            if m not in ban and t + d < T.get(m, 1e9):
                T[m], P[m] = t + d, n
                heapq.heappush(Q, (t + d, m))
    if b is None:
        return T
    r = [b]
    while r[-1] != a and r[-1] in P:
        r.append(P[r[-1]])
    return T.get(b), r[::-1]


if __name__ == "__main__":
    G = graph()
    for s in ("T", "CT"):
        for b in "AB":
            t, r = ways(G, s, b)
            print(f"{s} to {b}: {t:.1f} s  {' > '.join(r)}")
    print("A to B %.1f s, B to A %.1f s" % (ways(G, "A", "B")[0], ways(G, "B", "A")[0]))
    Tt, Tc = ways(G, "T"), ways(G, "CT")
    meet = sorted((max(Tt[p], Tc[p]), p, round(Tt[p], 1), round(Tc[p], 1)) for p in PLACES)
    print("earliest meetings:", *[(p, a, b) for _, p, a, b in meet[:6]])
    for b in "AB":
        near = [m for m in PLACES if any(q == b for q, _ in G[m])]
        print(f"ways into {b}: {len(near)}", near)
        for p in near:
            t = [ways(G, s, p, ban=(b,))[0] for s in ("T", "CT")]
            print("   ", p, *["-" if v is None else f"{v:.1f}" for v in t])
    print("longest way between two places: %.1f s" % max(math.dist(PLACES[a][:2], PLACES[b][:2]) * c / 250 for a, b, _, c in WAYS), "| dead ends:", [k for k in PLACES if len(G[k]) < 2])

    # ------------------------------------------------------------ the drawing
    F = lambda n, b=True: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", n)  # noqa: E731
    k, W, H = .36, 1900, 1900
    im = Image.new("RGB", (W, H), (244, 236, 220))
    d = ImageDraw.Draw(im)
    X = lambda p: (60 + p[0] * k, H - 60 - p[1] * k)  # noqa: E731
    look = {"street": ((196, 160, 104), 26), "house": ((150, 92, 160), 12), "stairs": ((150, 92, 160), 6), "ladder": ((60, 60, 60), 6), "roof": ((206, 84, 48), 13), "awning": ((206, 84, 48), 6), "rope": ((206, 84, 48), 5), "drop": ((206, 84, 48), 5), "drain": ((52, 120, 170), 11)}

    def line(a, b, c, w, dash=0):
        n = max(1, round(math.dist(a, b) / dash)) if dash else 1
        for i in range(0, n, 2 if dash else 1):
            p, q = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (i, i + 1)]
            d.line((*p, *q), fill=c, width=w)
    for kind in ("street", "drain", "house", "stairs", "ladder", "roof", "awning", "rope", "drop"):
        for a, b, q, _ in WAYS:
            if q == kind:
                line(X(PLACES[a]), X(PLACES[b]), *look[q], 0 if q in ("street", "house", "roof", "drain") else 14)
    tint = {"street": (110, 80, 40), "house": (112, 58, 124), "roof": (176, 58, 26), "drain": (28, 86, 132)}
    for n, (x, y, z, lv) in PLACES.items():
        u, v = X((x, y))
        big = n in ("A", "B", "T", "CT")
        R = 30 if big else 11
        d.ellipse((u - R, v - R, u + R, v + R), fill={"A": (200, 30, 40), "B": (200, 30, 40), "T": (220, 130, 20), "CT": (40, 80, 180)}.get(n, tint[lv]), outline="white", width=3)
        if big:
            d.text((u, v), n, font=F(26), fill="white", anchor="mm")
        t = {"A": "Tannery", "B": "Funduq", "T": "Taxi stand", "CT": "Old fort"}.get(n, n)
        for (ox, oy, an) in (((0, -R - 4, "md") if n in ("drying roof", "tea seller's house", "gallery of B") else (0, R + 4, "ma")),):
            w = f"{t}  {z:+d}"
            box = d.textbbox((u + ox, v + oy), w, font=F(19), anchor=an)
            d.rectangle((box[0] - 4, box[1] - 2, box[2] + 4, box[3] + 2), fill=(255, 252, 244))
            d.text((u + ox, v + oy), w, font=F(19), fill=tint[lv], anchor=an)
    d.text((60, 30), "de_medina: plan of the ways (not of the walls)", font=F(38), fill=(60, 40, 20))
    for i, (c, w, t) in enumerate((((196, 160, 104), 26, "streets and squares"), ((150, 92, 160), 12, "through houses (dashed: stairs)"), ((206, 84, 48), 13, "over the roofs (dashed: rope, awning, drop)"), ((52, 120, 170), 11, "drains below"), ((60, 60, 60), 6, "ladder"))):
        d.line((64, 110 + i * 36, 130, 110 + i * 36), fill=c, width=w)
        d.text((146, 110 + i * 36), t, font=F(22, False), fill=(60, 40, 20), anchor="lm")
    d.text((64, 300), "Numbers are floor heights. The town climbs from the taxi stand to the old fort.", font=F(20, False), fill=(60, 40, 20))
    im.save("de_medina/plan.png" if __import__("os").path.isdir("de_medina") else "plan.png")
