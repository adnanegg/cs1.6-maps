"""Reads a compiled map (Bsp: what is solid, what sees what) and its .nav file (areas, floor points, narrow ways). Used by tour.py and walks.py."""
import math, pathlib, struct
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]


class Bsp:
    def __init__(self, path):
        raw = pathlib.Path(path).read_bytes()
        L = [struct.unpack_from("<2i", raw, 4 + 8 * i) for i in range(15)]
        g = lambda i, t: np.frombuffer(raw, t, L[i][1] // np.dtype(t).itemsize, L[i][0])  # noqa: E731
        self.planes, self.nodes = g(1, np.dtype([("n", "<3f4"), ("d", "<f4"), ("t", "<i4")])), g(5, np.dtype([("p", "<i4"), ("c", "<2i2"), ("b", "<6i2"), ("f", "<2u2")]))
        self.leaf, self.clip = g(10, np.dtype([("c", "<i4"), ("v", "<i4"), ("b", "<6i2"), ("m", "<2u2"), ("a", "<4u1")]))["c"], g(9, np.dtype([("p", "<i4"), ("c", "<2i2")]))
        self.head = g(14, np.dtype([("lo", "<3f4"), ("hi", "<3f4"), ("o", "<3f4"), ("h", "<4i4"), ("v", "<i4"), ("f", "<2i4")]))["h"][0]

    def solid(self, P, body=False):
        """for many points at once: in a wall (or in the sky); body: 1 would a standing player with his middle here be stuck, 3 a crouched one"""
        P = np.asarray(P, float).reshape(-1, 3)
        N, n = (self.clip if body else self.nodes), np.full(len(P), self.head[int(body)])
        live = np.flatnonzero(n >= 0)
        while len(live):
            q = N[n[live]]
            pl = self.planes[q["p"]]
            back = (pl["n"] * P[live]).sum(1) < pl["d"]
            n[live] = np.where(back, q["c"][:, 1], q["c"][:, 0])
            live = live[n[live] >= 0]
        return n == -2 if body else np.isin(self.leaf[-1 - n], (-2, -6))

    def clear(self, a, B, step=12):
        """can one see from a to each of the points B"""
        B = np.asarray(B, float).reshape(-1, 3)
        k = max(2, int(np.linalg.norm(B - a, axis=1).max() / step))
        t = np.linspace(0, 1, k, endpoint=False)[None, 1:, None]
        return ~self.solid((a + (B - a)[:, None] * t).reshape(-1, 3)).reshape(len(B), -1).any(1)


def areas(nav):
    """{number: (corner of least x y with its z, opposite corner with its z, z at (x1, y0), z at (x0, y1), attributes, [numbers one can go to])}   attributes: 1 crouch, 2 jump"""
    b, o = pathlib.Path(nav).read_bytes(), 0

    def u(f):
        nonlocal o
        v = struct.unpack_from("<" + f, b, o)
        o += struct.calcsize("<" + f)
        return v

    def skip(size, f):
        nonlocal o
        n = u(f)[0]                                              # first, for it moves o itself
        o += size * n
    _, ver = u("II")
    u("I")
    if ver >= 5:
        for _ in range(u("H")[0]):
            skip(1, "H")
    out = {}
    for _ in range(u("I")[0]):
        n, attr, x0, y0, z0, x1, y1, z1, ne, sw = u("IB8f")
        to = [k for _ in range(4) for k in u(f"{u('I')[0]}I")]
        skip(17, "B")
        skip(14, "B")
        for _ in range(u("I")[0]):
            o += 10
            skip(5, "B")
        o += 2 if ver >= 5 else 0
        out[n] = ((x0, y0, z0), (x1, y1, z1), ne, sw, attr, to)
    return out


def height(a, x, y):
    (x0, y0, z0), (x1, y1, z1), ne, sw = a[:4]
    s, t = (x - x0) / max(1, x1 - x0), (y - y0) / max(1, y1 - y0)
    return (z0 * (1 - s) + ne * s) * (1 - t) + (sw * (1 - s) + z1 * s) * t


def floor(nav):
    """points 48 apart on everything the bots can walk on"""
    out = []
    for a in areas(nav).values():
        (x0, y0, _), (x1, y1, _) = a[:2]
        nx, ny = max(1, round((x1 - x0) / 48)), max(1, round((y1 - y0) / 48))
        for i in range(nx):
            for j in range(ny):
                x, y = x0 + (i + .5) / nx * (x1 - x0), y0 + (j + .5) / ny * (y1 - y0)
                out.append((x, y, height(a, x, y)))
    return np.array(out)


def level(bsp, a, b, hull=1):
    """can one walk straight from a to b on the bare map, without a step over 18"""
    n, z = max(2, int(math.dist(a[:2], b[:2]) / 6)), a[2] + 4
    H = np.arange(min(a[2], b[2]) - 24, max(a[2], b[2]) + 44, 2.0)
    q = np.linspace(0, 1, n + 1)[:, None] * (np.subtract(b[:2], a[:2])) + a[:2]
    P = np.column_stack([np.repeat(q, len(H), 0), np.tile(H + (18.5 if hull == 3 else 36.5), n + 1)])
    for s in bsp.solid(P, hull).reshape(n + 1, len(H)):
        k = int(np.searchsorted(H, z + 18, "right")) - 1
        if s[k] or not s[:k].any():
            return False                                         # a wall or a high step; or a hole
        z = H[np.flatnonzero(s[:k])[-1] + 1]
    return True


def stand(bsp, p):
    """the same place with the feet on the real floor (the mesh is rough at rims and steps), None if nobody can stand there"""
    H = np.arange(p[2] - 24, p[2] + 26, 1.0)
    s = bsp.solid([(p[0], p[1], h + 36.5) for h in H], 1)
    k = [i for i in range(1, len(H)) if s[i - 1] and not s[i]]
    return (p[0], p[1], float(min((H[i] for i in k), key=lambda h: abs(h - p[2])))) if k else None


def tight(bsp, nav, wide=110, apart=40, space=90):
    """[((x, y, z), (x, y, z), crouched)]: every narrow way from one area to the next, a start and an end about 80 apart"""
    N, out = areas(nav), []
    for n, a in N.items():
        for k in a[5]:
            b = N.get(k)
            if b is None:
                continue
            lo, hi = np.maximum(a[0][:2], b[0][:2]), np.minimum(a[1][:2], b[1][:2])
            axis = 0 if hi[0] - lo[0] <= hi[1] - lo[1] else 1    # the way goes across the short side of what they share
            if hi[1 - axis] - lo[1 - axis] > wide or hi[1 - axis] < lo[1 - axis]:
                continue
            m = (lo + hi) / 2
            if abs(height(a, *m) - height(b, *m)) > 18:          # a jump up or a drop down: another matter
                continue
            s = 1 if a[0][axis] + a[1][axis] < b[0][axis] + b[1][axis] else -1
            ends = []
            for q, d in ((a, -s), (b, s)):
                p = m.copy()
                p[axis] = min(max(m[axis] + d * apart, q[0][axis] + 1), q[1][axis] - 1)
                ends.append((float(p[0]), float(p[1]), float(height(q, *p))))
            if math.dist(ends[0][:2], ends[1][:2]) < 30 or abs(ends[1][2] - ends[0][2]) > .9 * math.dist(ends[0][:2], ends[1][:2]):
                continue
            side = np.zeros(2)
            side[1 - axis] = 1
            z = (ends[0][2] + ends[1][2]) / 2 + 48               # a step up beside him is no wall
            if not all(bsp.solid([(*(m + f * d * side), z) for d in range(4, 52, 6)], True).any() for f in (1, -1)):
                continue
            low = bool((a[4] | b[4]) & 1)
            ends[0] = stand(bsp, ends[0])
            if ends[0] and not any(math.dist(ends[0], q[0]) < space and math.dist(ends[1], q[1]) < space for q in out) and level(bsp, *ends, 3 if low else 1):
                out.append((*ends, low))                         # neighbours of nearly the same way say nothing new
    return out


def explained(name):
    """<map>/looked.txt: "kind name x y z why", what a test complains about and a person has looked at. kind: walk (name: way), ladder, or one of props.py. A * stands for any place"""
    p = ROOT / name / "looked.txt"
    return [(q[0], q[1], [math.nan if v == "*" else float(v) for v in q[2:5]]) for q in (l.split() for l in (p.read_text().splitlines() if p.exists() else ())) if len(q) > 5 and q[0][0] != "#"]


def same(p, q, far):
    """is the noted place p the place q"""
    return all(math.isnan(a) or abs(a - b) <= far for a, b in zip(p, q))
