"""Repairs the ladders of a compiled map in place: python3 maplib/lab/fixladders.py <in.bsp> <out.bsp>
A ladder that reaches above the floor at its top takes hold of people who still stand on that floor; W, looking down, then presses them into it: they are stuck as at an unseen wall.
Every ladder now ends one unit below that floor, and reaches 8 units further out, so that who steps over the edge gets hold of it. Only planes of the ladders change (new ones are appended); all else stays byte for byte."""
import math, re, struct, sys
import numpy as np
raw = bytearray(open(sys.argv[1], "rb").read())
L = [list(struct.unpack_from("<2i", raw, 4 + 8 * i)) for i in range(15)]
PT = np.dtype([("n", "<3f4"), ("d", "<f4"), ("t", "<i4")])
planes = np.frombuffer(bytes(raw), PT, L[1][1] // 20, L[1][0]).copy()
clip = np.frombuffer(bytes(raw), np.dtype([("p", "<i4"), ("c", "<2i2")]), L[9][1] // 8, L[9][0]).copy()
MT = np.dtype([("lo", "<3f4"), ("hi", "<3f4"), ("o", "<3f4"), ("h", "<4i4"), ("v", "<i4"), ("f", "<2i4")])
models = np.frombuffer(bytes(raw), MT, L[14][1] // 64, L[14][0]).copy()
ents = [dict(re.findall(r'"([^"]*)" "([^"]*)"', e)) for e in raw[L[0][0]:L[0][0] + L[0][1]].decode("latin1").split("}")]
new, EXP = [], {1: (16, 36), 2: (32, 32), 3: (16, 18)}


def solid(p, m=0):
    n = int(models[m]["h"][1])
    while n >= 0:
        q = planes[clip[n]["p"]]
        n = int(clip[n]["c"][0 if np.dot(q["n"], p) - q["d"] >= 0 else 1])
    return n == -2


W = [int(e["model"][1:]) for e in ents if e.get("classname") in ("func_wall", "func_breakable") and e.get("model", "").startswith("*")]
hit = lambda p: solid(p) or any(solid(p, k) for k in W)  # noqa: E731


def nodes(n, out):
    if n >= 0 and n not in out:
        out.append(n)
        for c in clip[n]["c"]:
            nodes(int(c), out)
    return out


def plane(old, d):
    q = planes[old].copy()
    q["d"] = d
    new.append(q)
    return len(planes) + len(new) - 1


users = {}
for i, m in enumerate(models):
    for h in (1, 2, 3):
        for n in nodes(int(m["h"][h]), []) if i else []:
            users.setdefault(n, set()).add(i)
for e in ents:
    if e.get("classname") != "func_ladder":
        continue
    i = int(e["model"][1:])
    m = models[i]
    lo, hi = m["lo"].astype(float) + 1, m["hi"].astype(float) - 1                       # the compiler writes the box a unit larger
    c = (lo + hi) / 2
    top = None
    N = nodes(int(m["h"][1]), [])
    flat = [n for n in N if abs(planes[clip[n]["p"]]["n"][2]) > .99]
    ups = [float(planes[clip[n]["p"]]["d"] * planes[clip[n]["p"]]["n"][2]) - 36 for n in flat]
    top = max(ups) if ups else hi[2]
    floors = []
    for k in range(16):
        for r in (34, 46, 58, 70):
            x, y = c[0] + r * math.cos(k * math.pi / 8), c[1] + r * math.sin(k * math.pi / 8)
            for f in np.arange(top + 10, top - 14, -.5):
                if hit(np.array((x, y, f + 36))):
                    floors.append(round(float(f) + .5, 1)) if f < top + 9.9 else None
                    break
    side = {}                                                                             # upright planes in pairs
    for n in N:
        q = planes[clip[n]["p"]]
        if abs(q["n"][2]) < .01:
            a = tuple(np.round(q["n"][:2] * (1 if (q["n"][0], q["n"][1]) > (0, 0) else -1), 3))
            side.setdefault(a, []).append(float(q["d"]) * (1 if (q["n"][0], q["n"][1]) > (0, 0) else -1))
    size = lambda a, ds: max(ds) - min(ds) - 2 * 16 * (abs(a[0]) + abs(a[1]))  # noqa: E731
    pairs = {a: size(a, ds) for a, ds in side.items() if max(ds) - min(ds) > 8 and size(a, ds) > 1}
    thin = min(pairs, key=pairs.get) if pairs else None
    f = min(floors, key=lambda v: abs(v - top)) if floors else None
    say = f"ladder {np.round(c).astype(int).tolist()}: top {top:.1f}, floor there {f}"
    drop = f - 1 if f is not None and top > f - 1 else None
    for h in (1, 2, 3):
        for n in nodes(int(m["h"][h]), []):
            if users[n] != {i}:
                continue
            p = int(clip[n]["p"])
            if p >= len(planes):
                continue
            q = planes[p]
            if drop is not None and abs(q["n"][2]) > .99 and abs(float(q["d"] * q["n"][2]) - EXP[h][1] - top) < .6:
                clip[n]["p"] = plane(p, (drop + EXP[h][1]) * float(q["n"][2]))
            elif thin and pairs[thin] < 18 and abs(q["n"][2]) < .01 and abs(abs(float(q["n"][0] * thin[0] + q["n"][1] * thin[1])) - 1) < .002:
                s = 1 if float(q["n"][0] * thin[0] + q["n"][1] * thin[1]) > 0 else -1
                ds = side[thin]
                v = float(q["d"]) * s
                mid = (max(ds) + min(ds)) / 2
                clip[n]["p"] = plane(p, (v + (8 if v > mid else -8)) * s)
    if thin and pairs[thin] < 18:
        m["lo"][:2] -= 9
        m["hi"][:2] += 9
    if drop is not None:
        m["hi"][2] = drop + 1
    print(say + (f" -> {drop}" if drop is not None else " -> as it was") + (f", {pairs[thin]:.0f} thick" if thin else ""))
allp = np.concatenate([planes, np.array(new, PT)]) if new else planes
assert len(allp) < 32767, "too many planes"
at = (len(raw) + 3) // 4 * 4
raw += b"\0" * (at - len(raw)) + allp.tobytes()
struct.pack_into("<2i", raw, 4 + 8, at, len(allp) * 20)
raw[L[9][0]:L[9][0] + L[9][1]] = clip.tobytes()
raw[L[14][0]:L[14][0] + L[14][1]] = models.tobytes()
open(sys.argv[2], "wb").write(raw)
print(f"{len(new)} planes added")
