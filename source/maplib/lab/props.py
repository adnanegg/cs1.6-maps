"""Looks for things that hang in the air, sit in a wall, or stand in each other: python3 maplib/lab/props.py <map> [its build folder]
Reads what the generator wrote down about every model (build/placed.npz) and the visible blocks of build/<map>.map. The unseen collision blocks of the things do not count: a bed on nothing but its own box hangs in the air.
 floating: nothing touches it, and nothing that touches it stands on anything
 hovering: it touches something, but its lowest points hang 3 to 60 units above what is below them (right for lamps and signs, wrong for a bed)
 buried:   much of its surface lies inside visible blocks
 poking:   a corner of it goes into a wall or a floor, further than a thing that leans on it
 inside:   much of it lies among the triangles of another thing"""
import json, re, sys, pathlib
import numpy as np
from scipy.spatial import cKDTree
LAB = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
B = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else LAB.parents[1] / name / "build"
z_ = np.load(B / "placed.npz")
what = json.loads(str(z_["what"]))
rng = np.random.default_rng(3)
DEEP, POKE = 3, .06                                                          # poking: this part of its surface lies deeper than this in a wall
TOOL = {"NULL", "CLIP", "AAATRIGGER", "SKIP", "ORIGIN", "HINT", "sky", "SKY", "SOLIDHINT", "BEVEL", "BEVELHINT", "SPLITFACE", "NOCLIP"}
FACE = re.compile(r"^\( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) \( (\S+) (\S+) (\S+) \) (\S+) ", re.M)
planes, wet, boxes = [], [], []
for t in re.findall(r"\{\n(\([^{}]*)\}", re.sub(r'^"[^\n]*\n', "", (B / f"{name}.map").read_text(), flags=re.M)):
    f = FACE.findall(t)
    if not f or all(q[9] in TOOL for q in f):
        continue
    p = np.array([q[:9] for q in f], float).reshape(-1, 3, 3)
    n = np.cross(p[:, 2] - p[:, 1], p[:, 0] - p[:, 1])
    n /= np.linalg.norm(n, axis=1)[:, None]
    d = (n * p[:, 0]).sum(1)
    mid = p.reshape(-1, 3).mean(0)
    s = np.where(n @ mid > d, -1, 1)
    planes.append(np.column_stack([n * s[:, None], d * s]))
    wet.append(any(q[9][0] == "!" for q in f))                              # water holds a boat, but hides nothing
    if any("crate" in q[9].lower() for q in f):
        boxes.append((len(planes) - 1, p.reshape(-1, 3).min(0), p.reshape(-1, 3).max(0)))
K = max(map(len, planes))
PL = np.array([np.vstack([p, np.tile((0, 0, 0, 1e9), (K - len(p), 1))]) for p in planes])


wet = np.array(wet)


def around(lo, hi, dry=False, but=()):
    """blocks that may meet this box"""
    n = PL[:, :, :3]
    hit = ((np.where(n > 0, lo, hi) * n).sum(2) <= PL[:, :, 3]).all(1)
    if dry:
        hit &= ~wet
    hit[list(but)] = False
    return PL[hit]


def inside(Q, P, eps=0.0):
    r = np.zeros(len(P), bool)
    for q in Q:
        r |= (P @ q[:, :3].T <= q[:, 3] + eps).all(1)
    return r


def samples(T):
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    n = int(min(9000, max(320, a.sum() / 60)))                                  # a house is hung with things too
    if a.sum() <= 0:
        return T.reshape(-1, 3)
    i = rng.choice(len(T), n, p=a / a.sum())
    u, v = rng.random((2, n, 1))
    f = u + v > 1
    u, v = np.where(f, 1 - u, u), np.where(f, 1 - v, v)
    return T[i, 0] + u * (T[i, 1] - T[i, 0]) + v * (T[i, 2] - T[i, 0])


S = {k: samples(z_[f"m_{k}"]) for k in {w[0] for w in what}}
V = {k: np.unique(z_[f"m_{k}"].reshape(-1, 3).round(1), axis=0) for k in S}
things = []
what = [q for q in what if not q[0].startswith("drawn_")]                    # the picture of blocks (drawn.py) stands where the blocks stand
for k, x, y, z, yaw in what:
    c, s = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    R = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1)))
    v = V[k] if len(V[k]) < 400 else V[k][rng.permutation(len(V[k]))[:400]]
    v = np.vstack([v] + [V[k][np.argsort(f * V[k][:, a])[:12]] for a in range(3) for f in (1, -1)])      # its outermost points always
    low = V[k][V[k][:, 2] < V[k][:, 2].min() + 2]
    things.append((k, S[k] @ R + (x, y, z), v @ R + (x, y, z), low[rng.permutation(len(low))[:60]] @ R + (x, y, z)))
box = np.array([(*np.minimum(q.min(0), v.min(0)), *np.maximum(q.max(0), v.max(0))) for _, q, v, _ in things])
tree = [cKDTree(np.vstack([q, v])) for _, q, v, _ in things]
held, gaps, links, bur, poke, out = [], [], [], [], [], []
for i, (k, P, W, low) in enumerate(things):
    lo, hi = box[i, :3], box[i, 3:]
    Q = around(lo - 6, hi + 6)
    held.append(bool(inside(Q, np.vstack([W, P, low]), 4).any()))
    near = [j for j in np.flatnonzero((box[:, :3] <= hi + 6).all(1) & (box[:, 3:] >= lo - 6).all(1)) if j != i]
    links.append([j for j in near if tree[j].query(np.vstack([W, P]), distance_upper_bound=10)[0].min() < 10])
    U = around(np.minimum(low.min(0) - (0, 0, 202), lo), np.maximum(low.max(0), lo))
    under = [j for j in np.flatnonzero((box[:, :2] <= low.max(0)[:2] + 2).all(1) & (box[:, 3:5] >= low.min(0)[:2] - 2).all(1) & (box[:, 2] < lo[2] + 1)) if j != i]
    gap = 999
    for g in (0, 1, 2, 3, 4, 6, 8, 11, 15, 20, 28, 40, 60, 100, 200):
        q = low - (0, 0, g)
        if inside(U, q, 1).any() or any(tree[j].query(q, distance_upper_bound=5)[0].min() < 5 for j in under):
            gap = g
            break
    gaps.append(gap)
    bur.append(float(inside(around(lo, hi, True), P, -.5).mean()))
    poke.append(float(inside(around(lo, hi, True), P, -DEEP).mean()))
    for j in near:
        if np.prod(hi - lo) <= np.prod(box[j, 3:] - box[j, :3]) and (i < j or k != things[j][0]):
            a, b = np.maximum(lo, box[j, :3]), np.minimum(hi, box[j, 3:])
            if (b > a).all() and np.prod(b - a) > .4 * np.prod(hi - lo):
                f = float((tree[j].query(P, distance_upper_bound=5)[0] < 5).mean())
                if f > .4:
                    out.append(("inside", round(f, 2), k, i, things[j][0]))
ok, todo = set(i for i, h in enumerate(held) if h), [i for i, h in enumerate(held) if h]
back = [[] for _ in things]
for i, l in enumerate(links):
    for j in l:
        back[j].append(i), back[i].append(j)
while todo:
    for j in back[todo.pop()]:
        if j not in ok:
            ok.add(j), todo.append(j)
for i, (k, *_) in enumerate(things):
    if i not in ok:
        out.append(("floating", gaps[i], k, i, ""))
    elif 3 <= gaps[i] <= 60:
        out.append(("hovering", gaps[i], k, i, ""))
    if bur[i] > .4:
        out.append(("buried", round(bur[i], 2), k, i, ""))
    elif poke[i] > POKE and not k.startswith(("roof_", "chimney", "coping", "skirt", "beam", "ropebridge")):        # these are made to end in a wall
        out.append(("poking", round(poke[i], 2), k, i, ""))
for i, lo, hi in boxes:                                                      # crates are blocks: one that stands half in a wall
    g = np.stack(np.meshgrid(*[np.linspace(a + 2, b - 2, 9) for a, b in zip(lo, hi)]), -1).reshape(-1, 3)
    f = float(inside(around(lo, hi, True, [j for j, *_ in boxes]), g, -DEEP).mean())
    if f > .03:
        what.append(("crate", *((lo + hi) / 2 * (1, 1, 0) + (0, 0, lo[2])), 0))
        out.append(("poking", round(f, 2), "crate", len(what) - 1, ""))
at = lambda i: [round(v) for v in what[i][1:]]  # noqa: E731
json.dump([(a, v, k, at(i), o) for a, v, k, i, o in out], open(B / "props.json", "w"))
for kind in ("floating", "hovering", "buried", "poking", "inside"):
    r = [q for q in out if q[0] == kind]
    print(f"{name}: {kind} {len(r)} of {len(things)}")
    seen = {}
    for _, v, k, i, o in r:
        seen.setdefault((k, o), []).append((v, at(i)))
    for (k, o), l in sorted(seen.items(), key=lambda t: -len(t[1])):
        print(f"   {k}{' in ' + o if kind == 'inside' else ''} x{len(l)}: " + ", ".join(f"{v} at {a}" for v, a in l[:3]))
