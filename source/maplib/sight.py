"""Find sight lines that are too long on the ground plan and break them with extra buildings, without closing any path."""
import math
import numpy as np
from scipy import ndimage

S = .5         # raster, in cells


class Raster:
    def __init__(self, w, level):
        g = 80
        self.w, self.level = w, level
        xs, ys = [v for q in w.zones for v in (q.x0, q.x1)], [v for q in w.zones for v in (q.y0, q.y1)]
        self.x0, self.y0 = min(xs) / g - 1, min(ys) / g - 1
        self.n = (int((max(xs) / g - self.x0 + 1) / S) + 1, int((max(ys) / g - self.y0 + 1) / S) + 1)
        self.px, self.py = [(np.arange(k) + .5) * S + o for k, o in zip(self.n, (self.x0, self.y0))]
        self.open, self.zone, self.stand = np.zeros(self.n, bool), np.full(self.n, -1), np.zeros(self.n, bool)
        eye = level + 60
        for i, q in enumerate(w.zones):
            if q.z0 < eye < q.z1:
                a = self.box(q.x0 / g, q.y0 / g, q.x1 / g, q.y1 / g)
                self.open[a] = True
                if abs(q.z0 - level) <= 100:
                    self.stand[a] = True
                if abs(q.z0 - level) <= 40:
                    self.zone[a] = i
        for x0, y0, x1, y1, z in w.solid_spots + w.screens:
            if abs(z - level) < 50:
                self.open[self.box(x0 / g, y0 / g, x1 / g, y1 / g)] = False

    def box(self, x0, y0, x1, y1):
        return np.ix_((self.px > x0) & (self.px < x1), (self.py > y0) & (self.py < y1))

    def longest(self, limit):
        stand = self.open & self.stand                 # somebody must stand on both ends
        pts = np.argwhere(stand)
        pts = pts[(pts[:, 0] % 2 == 0) & (pts[:, 1] % 2 == 0)]
        best = []
        for a in np.arange(0, 180, 1.5):
            d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a))))
            alive, run = np.ones(len(pts), bool), np.zeros(len(pts))
            for k in range(1, int(max(self.n) * 1.5)):
                idx = np.flatnonzero(alive)
                if not len(idx):
                    break
                p = np.rint(pts[idx] + d * k).astype(int)
                ok = (p >= 0).all(1) & (p[:, 0] < self.n[0]) & (p[:, 1] < self.n[1])
                ok[ok] = self.open[p[ok, 0], p[ok, 1]]
                q = p[ok]
                here = stand[q[:, 0], q[:, 1]]
                run[idx[ok][here]] = k
                alive[idx[~ok]] = False
            i = int(run.argmax())
            best.append((run[i] * S, pts[i], d))
        return sorted(best, key=lambda t: -t[0])


def break_lines(w, limit, level=0, most=55):
    keep = [(v["spot"][0] / 80, v["spot"][1] / 80, 2.4) for v in w.meta["sites"].values()] + [(p[0] / 80, p[1] / 80, 1.9) for p in w.meta["places"].values()]
    keep += [(h[0] / 80, h[1] / 80, 2) for h in w.meta["hostages"]] + [(x / 80, y / 80, 1.8) for _, x, y in w.wall_spots]
    keep += [(w.X(u[0]) / 80, w.Y(u[1]) / 80, 1.7) for u, z, c in w.must_open if abs(z - level) < 90]
    areas = [tuple(v / 80 for v in a) for a in w.areas] + [tuple(v / 80 for v in s[:4]) for s in w.meta["shut"]]
    added = 0
    length = 0
    for _ in range(most):
        r = Raster(w, level)
        lines = r.longest(limit)
        length = lines[0][0]
        if length <= limit:
            break
        if not any(try_line(w, r, *line, keep, areas) for line in lines[::3] if line[0] > limit) and not any(try_line(w, r, *line, keep, areas, True) for line in lines[::2] if line[0] > limit):
            print(f"cannot break a line of {length:.0f} cells from {r.px[lines[0][1][0]] + w.ox / 80:.0f} {r.py[lines[0][1][1]] + w.oy / 80:.0f} towards {lines[0][2].round(2)}")
            break
        added += 1
    print(f"sight: {added} buildings added at level {level}, longest line left {length * 80:.0f}")


def try_line(w, r, length, p, d, keep, areas, tight=False):
    level = r.level
    tries = []
    for k in np.arange(6, length / S - 6, 1):
        i, j = np.rint(p + d * k).astype(int)
        z = r.zone[i, j]
        if z < 0:
            continue
        q = w.zones[z]
        x0, y0, x1, y1 = q.x0 / 80, q.y0 / 80, q.x1 / 80, q.y1 / 80
        if min(x1 - x0, y1 - y0) < (3.2 if tight else 3.9) or q in w.noblock:
            continue
        cx, cy = r.px[i], r.py[j]
        for wx, wy in (((1.7, 1.2), (1.2, 1.7), (2.4, 1.2), (1.2, 2.4)) if tight else ((2.4, 1.8), (1.8, 2.4))):
            bx, by = max(x0, min(cx - wx / 2, x1 - wx)), max(y0, min(cy - wy / 2, y1 - wy))
            box = [bx, by, bx + wx, by + wy]          # lean on a wall that is close
            for e, (lo, hi) in enumerate(((x0, x1), (y0, y1))):
                if box[e] - lo < 1.6:
                    box[e] = lo
                if hi - box[e + 2] < 1.6 and box[e] != lo:
                    box[e + 2] = hi
            if any(box[0] - s < x < box[2] + s and box[1] - s < y < box[3] + s for x, y, s in keep) or any(a[0] - 1 < box[2] and a[2] + 1 > box[0] and a[1] - 1 < box[3] and a[3] + 1 > box[1] for a in areas):
                continue
            if not tight and any(o is not q and o.z0 < level + 100 and o.z1 > level - 20 and o.x0 / 80 < box[2] + .8 and o.x1 / 80 > box[0] - .8 and o.y0 / 80 < box[3] + .8 and o.y1 / 80 > box[1] - .8 for o in w.zones):
                continue
            mid = abs(k * S / length - .5)
            tries.append((mid + .3 * (q.ceil != "sky"), box, q))
    for _, box, q in sorted(tries, key=lambda t: t[0])[:120 if tight else 40]:
        near = r.box(box[0] - 3, box[1] - 3, box[2] + 3, box[3] + 3)
        before, was = parts(r.open[near]), r.open.copy()
        r.open[r.box(*box)] = False
        after, r.open = parts(r.open[near]), was
        if after <= before:
            w.screen(*box, q)
            return True
    return False


def parts(a):
    """Separate walkable areas when the walls are half a cell fatter."""
    lab, n = ndimage.label(ndimage.binary_erosion(a, np.ones((3, 3)), border_value=1))
    return int((np.bincount(lab.ravel())[1:] > 3).sum())
