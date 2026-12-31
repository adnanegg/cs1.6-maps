"""Read a compiled GoldSrc .bsp: collision, walkable routes, polygon load, renders."""
import heapq
import math
import struct
from collections import defaultdict
import numpy as np
from PIL import Image

STEP, JUMP, DUCKJUMP = 18, 44, 60
RUN = 240.0


class Bsp:
    sky = (28, 36, 66)      # colour of the sky in renders

    def __init__(self, path):
        d = self.data = path.read_bytes()
        assert struct.unpack_from("<i", d)[0] == 30, "not a GoldSrc BSP"
        self.lumps = [struct.unpack_from("<2i", d, 4 + 8 * i) for i in range(15)]
        self.planes, self.nodes = self.lump(1, "4fi"), self.lump(5, "i2h6h2H")
        self.texinfo, self.faces = self.lump(6, "8f2i"), self.lump(7, "HhihH4Bi")
        self.clips, self.leaves = self.lump(9, "i2h"), self.lump(10, "2i6h2H4B")
        self.marks, self.models = self.lump(11, "H"), self.lump(14, "9f4i3i")
        verts, edges, se = self.lump(3, "3f"), self.lump(12, "2H"), self.lump(13, "i")
        self.polys = [np.array([verts[edges[e][0] if e >= 0 else edges[-e][1]] for (e,) in se[f[2]:f[2] + f[3]]]) for f in self.faces]
        self.shift = np.zeros((len(self.faces), 3))     # origin of the entity that owns each face
        self.light, self.vis = self.raw(8), self.raw(4)
        self.ents = []
        for block in self.raw(0).decode("latin1").split("{")[1:]:
            self.ents.append(dict(s.strip()[1:-1].split('" "', 1) for s in block.splitlines() if '" "' in s))
        for e in self.ents:
            if e.get("model", "").startswith("*") and "origin" in e:
                q = self.models[int(e["model"][1:])]
                for i in range(q[14], q[14] + q[15]):
                    self.shift[i] = [float(v) for v in e["origin"].split()]
                    self.polys[i] = self.polys[i] + self.shift[i]
        self.textures = []
        base = self.lumps[2][0]
        for (off,) in struct.iter_unpack("<i", d[base + 4:base + 4 + 4 * struct.unpack_from("<i", d, base)[0]]):
            name, w, h, mip, _, _, m3 = struct.unpack_from("<16s6I", d, base + off)
            name = name.split(b"\0")[0].decode()
            assert mip, f"texture not embedded: {name}"
            idx = np.frombuffer(d, np.uint8, w * h, base + off + mip).reshape(h, w)
            pal = np.frombuffer(d, np.uint8, 768, base + off + m3 + (w // 8) * (h // 8) + 2).reshape(256, 3)
            self.textures.append((name, pal[idx].astype(np.float32)))

    def raw(self, i):
        return self.data[self.lumps[i][0]:sum(self.lumps[i])]

    def lump(self, i, fmt):
        return list(struct.iter_unpack("<" + fmt, self.raw(i)))

    def of(self, cls):
        return [e for e in self.ents if e.get("classname") == cls]

    def bounds(self, e):
        m = self.models[int(e["model"][1:])] if e["model"][0] == "*" else (-100, -100, -40, 100, 100, 40)       # a door that moves a model: about a flock of birds
        o = [float(v) for v in e.get("origin", "0 0 0").split()]
        return [a + b for a, b in zip(m[:3], o)], [a + b for a, b in zip(m[3:6], o)]

    # ------------------------------------------------------------ collision
    def leaf(self, p):
        n = 0
        while n >= 0:
            q = self.planes[self.nodes[n][0]]
            n = self.nodes[n][1 if p[0] * q[0] + p[1] * q[1] + p[2] * q[2] >= q[3] else 2]
        return -n - 1

    def contents(self, p, hull, model=0):
        n = self.models[model][9 + hull]
        while n >= 0:
            c = self.clips[n]
            q = self.planes[c[0]]
            n = c[1 if p[0] * q[0] + p[1] * q[1] + p[2] * q[2] >= q[3] else 2]
        return n

    def column(self, x, y, lo, hi, hull):
        """Open vertical spans at x, y as merged (z0, z1) for a player hull origin."""
        out = []
        tilt = self.tilt = {}

        def walk(n, a, b):
            while n >= 0:
                pl, front, back = self.clips[n]
                q = self.planes[pl]
                k, nz = q[0] * x + q[1] * y - q[3], q[2]
                if abs(nz) < 1e-6:
                    n = front if k >= 0 else back
                    continue
                z = -k / nz
                tilt[round(z)] = max(tilt.get(round(z), 0), abs(nz))
                below, above = (back, front) if nz > 0 else (front, back)
                if z <= a:
                    n = above
                elif z >= b:
                    n = below
                else:
                    walk(below, a, z)
                    a, n = z, above
            if n != -2:
                if out and abs(out[-1][1] - a) < 0.01:
                    out[-1][1] = b
                else:
                    out.append([a, b])
        walk(self.models[0][9 + hull], lo, hi)
        return out

    def solid(self, pts):
        """Whether each point of an (n, 3) array is in solid or sky."""
        if not hasattr(self, "tree"):
            self.tree = (np.array([self.planes[n[0]][:4] for n in self.nodes]), np.array([n[1:3] for n in self.nodes]),
                         np.array([f[0] in (-2, -6) for f in self.leaves]))
        planes, kids, full = self.tree
        node, live = np.zeros(len(pts), int), np.arange(len(pts))
        while len(live):
            q = planes[node[live]]
            behind = (pts[live] * q[:, :3]).sum(1) < q[:, 3]
            node[live] = kids[node[live], behind.astype(int)]
            live = live[node[live] >= 0]
        return full[-node - 1]

    def sees(self, a, b, step=16):
        """Clear line between a[i] and b[i], for two (n, 3) arrays."""
        n = int(np.linalg.norm(b - a, axis=1).max() / step) + 2
        clear = np.ones(len(a), bool)
        for t in np.random.default_rng(1).permutation(np.linspace(0, 1, n)):
            live = np.flatnonzero(clear)
            clear[live] = ~self.solid(a[live] + (b[live] - a[live]) * t)
        return clear

    # ------------------------------------------------------------ routes
    def routes(self, lo, hi, grid=16, max_drop=240):
        """Walk graph on the real collision hulls: {node: [(node, seconds)]}. Node = (x, y, feet z)."""
        cols = {}
        for x in range(int(lo[0]) + 8, int(hi[0]), grid):
            for y in range(int(lo[1]) + 8, int(hi[1]), grid):
                duck = self.column(x, y, lo[2], hi[2], 3)
                if duck:
                    tilt = self.tilt                                # nobody can stand on ground steeper than 45 degrees
                    cols[x, y] = ([(a - 18, b - 18) for a, b in duck if a > lo[2] + 1 and tilt.get(round(a), 1) >= .7],
                                  [(a - 36, b - 36) for a, b in self.column(x, y, lo[2], hi[2], 1)])
        graph, tall = {}, {}
        for (x, y), (spans, stand) in cols.items():
            for a, b in spans:
                graph[x, y, round(a)] = []
                tall[x, y, round(a)] = any(s - 2 <= a <= t for s, t in stand)
        for (x, y), (spans, _) in cols.items():
            for a, top in spans:
                here = (x, y, round(a))
                for dx, dy in itertools_dirs(grid):
                    for b, top2 in cols.get((x + dx, y + dy), ((), ()))[0]:
                        rise, high = b - a, max(a, b)
                        if rise > DUCKJUMP or rise < -max_drop or high > top or high > top2:
                            continue
                        there = (x + dx, y + dy, round(b))
                        t = math.hypot(dx, dy) / RUN
                        if not (tall[here] and tall[there]):
                            t *= 3
                        if rise > STEP:
                            t += 0.35 if rise <= JUMP else 0.6
                        elif rise < -STEP:
                            t += math.sqrt(-2 * rise / 800)
                        graph[here].append((there, t))
        for e in self.of("func_ladder"):
            a, b = self.bounds(e)
            near = [n for n in graph if a[0] - 34 <= n[0] <= b[0] + 34 and a[1] - 34 <= n[1] <= b[1] + 34 and a[2] - 40 <= n[2] <= b[2] + 8]
            for p in near:
                for q in near:
                    if abs(p[2] - q[2]) > STEP:
                        graph[p].append((q, abs(p[2] - q[2]) / 180 + 0.3))
        to = {e.get("targetname"): [float(v) for v in e["origin"].split()] for e in self.of("info_teleport_destination")}
        for e in self.of("trigger_teleport"):                                     # time doors: whoever touches one stands in the other town
            a, b = self.bounds(e)
            x, y, z = to[e["target"]]
            there = min((n for n in graph if abs(n[0] - x) < 24 and abs(n[1] - y) < 24 and abs(n[2] - z) < 24), key=lambda n: math.dist(n, (x, y, z)), default=None)
            if there:
                for n in graph:
                    if a[0] - 15 <= n[0] <= b[0] + 15 and a[1] - 15 <= n[1] <= b[1] + 15 and a[2] - 70 <= n[2] <= b[2]:
                        graph[n] = [(there, .05)]
        return graph

    @staticmethod
    def times(graph, start):
        best, heap = {start: 0.0}, [(0.0, start)]
        while heap:
            t, n = heapq.heappop(heap)
            if t > best[n]:
                continue
            for m, dt in graph[n]:
                if t + dt < best.get(m, 1e9):
                    best[m] = t + dt
                    heapq.heappush(heap, (t + dt, m))
        return best

    @staticmethod
    def reverse(graph):
        r = defaultdict(list)
        for n in graph:
            r[n]
        for n, out in graph.items():
            for m, t in out:
                r[m].append((n, t))
        return r

    # ------------------------------------------------------------ polygon load
    def drawn(self, p):
        """Most polygons the engine draws from p in any of 8 directions (90-degree view)."""
        if not hasattr(self, "mid"):
            self.mid = np.array([q.mean(0) for q in self.polys])
            self.rad = np.array([np.linalg.norm(q - c, axis=1).max() for q, c in zip(self.polys, self.mid)])
            sign = np.array([-1.0 if f[1] else 1.0 for f in self.faces])
            pl = np.array([self.planes[f[0]][:4] for f in self.faces]) * sign[:, None]
            self.fn, self.fd = pl[:, :3], pl[:, 3] + (pl[:, :3] * self.shift).sum(1)
        ids = np.array(sorted(self.visible_faces(p)))
        ids = ids[self.fn[ids] @ np.array(p) > self.fd[ids]]
        rel, best = self.mid[ids] - np.array(p), 0
        for a in range(8):
            keep = np.ones(len(ids), bool)
            for side in (math.pi * a / 4 + math.pi / 4, math.pi * a / 4 - math.pi / 4):
                inward = (math.cos(side), math.sin(side))
                keep &= rel[:, 0] * inward[0] + rel[:, 1] * inward[1] > -self.rad[ids]
            best = max(best, int(keep.sum()))
        return best

    def visible_faces(self, p):
        """World faces in the potentially visible set at p, plus all entity faces."""
        ofs = self.leaves[self.leaf(p)][1]
        ent = {i for m in self.models[1:] for i in range(m[14], m[14] + m[15])}
        if ofs < 0:
            return set(range(self.models[0][15])) | ent
        seen, leaf, count = set(), 1, self.models[0][13]
        while leaf <= count:
            v = self.vis[ofs]
            ofs += 1
            if v == 0:
                leaf += 8 * self.vis[ofs]
                ofs += 1
                continue
            for bit in range(8):
                if v >> bit & 1 and leaf + bit <= count:
                    f = self.leaves[leaf + bit]
                    seen.update(m[0] for m in self.marks[f[8]:f[8] + f[9]])
            leaf += 8
        return seen | ent

    # ------------------------------------------------------------ rendering
    def render(self, eye, yaw, pitch, w=640, h=400, fov=90, gain=1.0):
        """Z-buffer render with the map's own textures and lightmaps. Holes are magenta."""
        cy, sy, cp, sp = (g(math.radians(a)) for a in (yaw, pitch) for g in (math.cos, math.sin))
        fwd, right, up = np.array([cp * cy, cp * sy, sp]), np.array([sy, -cy, 0.0]), np.array([-sp * cy, -sp * sy, cp])
        eye, f = np.array(eye, float), w / 2 / math.tan(math.radians(fov / 2))
        px, py = np.meshgrid(np.arange(w) + .5 - w / 2, h / 2 - np.arange(h) - .5)
        rays = fwd + px[..., None] / f * right + py[..., None] / f * up
        depth, img = np.full((h, w), 1e9), np.full((h, w, 3), (255, 0, 255), np.float32)
        glass = {}
        for e in self.ents:
            if e.get("model", "").startswith("*"):
                m = self.models[int(e["model"][1:])]
                a = 0 if e["classname"].startswith(("func_ladder", "func_bomb", "func_buy", "trigger")) else \
                    int(e.get("renderamt", 255)) / 255 if e.get("rendermode", "0") != "0" else 1
                glass.update((i, a) for i in range(m[14], m[14] + m[15]))
        order = sorted(range(len(self.faces)), key=lambda i: glass.get(i, 1) < 1)
        for i in order:
            alpha = glass.get(i, 1)
            face = self.faces[i]
            q = self.planes[face[0]]
            n = np.array(q[:3]) * (-1 if face[1] else 1)
            dist = q[3] * (-1 if face[1] else 1) + n @ self.shift[i] - n @ eye
            if dist >= -0.01 or not alpha:
                continue
            c = self.polys[i] - eye
            z = c @ fwd
            if z.max() < 1:
                continue
            clipped = []
            for j in range(len(c)):
                a, b, za, zb = c[j - 1], c[j], z[j - 1], z[j]
                if (za < 1) != (zb < 1):
                    clipped.append(a + (b - a) * (1 - za) / (zb - za))
                if zb >= 1:
                    clipped.append(b)
            c = np.array(clipped)
            if len(c) < 3:
                continue
            z = c @ fwd
            u, v = w / 2 + c @ right / z * f, h / 2 - c @ up / z * f
            x0, x1 = max(int(u.min()), 0), min(int(u.max()) + 2, w)
            y0, y1 = max(int(v.min()), 0), min(int(v.max()) + 2, h)
            if x0 >= x1 or y0 >= y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
            inside = np.ones(gx.shape, bool)
            for j in range(len(u)):
                inside &= (u[j] - u[j - 1]) * (gy - v[j - 1]) - (v[j] - v[j - 1]) * (gx - u[j - 1]) >= -0.02 * (abs(u[j] - u[j - 1]) + abs(v[j] - v[j - 1]))
            r = rays[y0:y1, x0:x1]
            with np.errstate(divide="ignore", invalid="ignore"):
                t = dist / (r @ n)
            inside &= (t > 0) & (t < depth[y0:y1, x0:x1])
            if not inside.any():
                continue
            t, r = t[inside], r[inside]
            col = self.shade(i, eye + r * t[:, None], gain)
            part = img[y0:y1, x0:x1]
            part[inside] = col if alpha == 1 else part[inside] * (1 - alpha) + col * alpha
            if alpha == 1:
                depth[y0:y1, x0:x1][inside] = t
        holes = int((img == (255, 0, 255)).all(-1).sum())
        return Image.fromarray(img.clip(0, 255).astype(np.uint8)), holes

    def shade(self, i, p, gain):
        face, ti = self.faces[i], self.texinfo[self.faces[i][4]]
        name, tex = self.textures[ti[8]]
        if name.lower() == "sky":
            return np.array(self.sky, np.float32)
        axes = np.array([ti[0:3], ti[4:7]])
        off = np.array([ti[3], ti[7]])
        st = (p - self.shift[i]) @ axes.T + off
        s, t = np.floor(st).astype(int).T
        col = tex[t % tex.shape[0], s % tex.shape[1]]
        if name[0] == "!":
            return col              # water carries no lightmap
        if face[9] < 0:
            return col * 0
        ext = (self.polys[i] - self.shift[i]) @ axes.T + off
        lo = np.floor(ext.min(0) / 16 + 1e-3).astype(int)
        w, h = np.ceil(ext.max(0) / 16 - 1e-3).astype(int) - lo + 1
        lm = np.frombuffer(self.light, np.uint8, w * h * 3, face[9]).reshape(h, w, 3).astype(np.float32)
        l = st / 16 - lo
        x, y = np.clip(l[:, 0], 0, w - 1), np.clip(l[:, 1], 0, h - 1)
        x0, y0 = x.astype(int), y.astype(int)
        x1, y1 = np.minimum(x0 + 1, w - 1), np.minimum(y0 + 1, h - 1)
        fx, fy = (x - x0)[:, None], (y - y0)[:, None]
        light = (lm[y0, x0] * (1 - fx) + lm[y0, x1] * fx) * (1 - fy) + (lm[y1, x0] * (1 - fx) + lm[y1, x1] * fx) * fy
        return col * light / 128 * gain


def itertools_dirs(g):
    return [(dx, dy) for dx in (-g, 0, g) for dy in (-g, 0, g) if dx or dy]
