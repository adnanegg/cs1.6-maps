"""Carve rooms, alleys and courtyards out of one solid block.

Everything that is not a zone is solid, so buildings always block sight fully
and the map cannot leak. Outdoor zones are capped with sky at their own height.
"""
from collections import namedtuple

Zone = namedtuple("Zone", "x0 y0 x1 y1 z0 z1 wall floor ceil")     # ceil "sky" = outdoors
SIDES = {"west": (-1, 0), "east": (1, 0), "south": (0, -1), "north": (0, 1)}


def carve(m, zones, bottom, top, margin=32, outside=None, storeys=()):
    xs = sorted({v for z in zones for v in (z.x0, z.x1)})
    ys = sorted({v for z in zones for v in (z.y0, z.y1)})
    if margin:
        xs, ys = [xs[0] - margin, *xs, xs[-1] + margin], [ys[0] - margin, *ys, ys[-1] + margin]
    nx, ny = len(xs) - 1, len(ys) - 1
    inside = {(i, j): sorted((z for z in zones if z.x0 <= xs[i] and xs[i + 1] <= z.x1 and z.y0 <= ys[j] and ys[j + 1] <= z.y1), key=lambda z: z.z0)
              for i in range(nx) for j in range(ny)}

    def solids(cell):
        """Vertical runs of stone or sky: (z0, z1, sky?, top texture, bottom texture)."""
        out, z, under = [], bottom, "NULL"
        for q in inside[cell]:
            if q.z0 > z:
                out.append((z, q.z0, False, q.floor, under))
            if q.z1 > z:
                z, under = q.z1, q.ceil
        if z < top:
            out.append((z, top, under == "sky", "NULL", under))
        for c in storeys:                               # a wall through two floors belongs to two rooms: one block per floor, or one room gets the other's wall
            out = [p for r in out for p in (((r[0], c, False, "NULL", r[4]), (c, *r[1:4], "NULL")) if r[0] < c < r[1] and not r[2] else (r,))]
        return out

    def side_texture(cell, run, side):
        i, j = cell[0] + SIDES[side][0], cell[1] + SIDES[side][1]
        if outside and (i, j) not in inside:            # the outer wall of a house that stands in the open
            return outside
        touching = [(min(run[1], q.z1) - max(run[0], q.z0), q.wall) for q in inside.get((i, j), ())]
        best = max(touching, default=(0, None))
        return best[1] if best[0] > 0 else None

    runs = {}
    for cell in inside:
        for r in solids(cell):
            runs.setdefault(r, {})[cell] = {s: side_texture(cell, r, s) for s in SIDES}
    for (z0, z1, sky, floor, ceil), cells in runs.items():
        left = set(cells)

        def fits(group, side):
            """One texture for the whole side of a merged block, or None if it would need two."""
            seen = {cells[c][side] for c in group} - {None}
            return len(seen) <= 1
        for i, j in sorted(cells):
            if (i, j) not in left:
                continue
            w = h = 1
            while (i + w, j) in left and all(fits([(i + k, j) for k in range(w + 1)], s) for s in ("south", "north")):
                w += 1
            while all((i + k, j + h) in left for k in range(w)):
                rows = range(h + 1)
                if not (fits([(i, j + r) for r in rows], "west") and fits([(i + w - 1, j + r) for r in rows], "east")
                        and fits([(i + k, j + h) for k in range(w)], "north")):
                    break
                h += 1
            block = [(i + a, j + b) for a in range(w) for b in range(h)]
            left -= set(block)
            edge = {"west": lambda c: c[0] == i, "east": lambda c: c[0] == i + w - 1, "south": lambda c: c[1] == j, "north": lambda c: c[1] == j + h - 1}
            tex = {"top": floor, "bottom": ceil, "*": "NULL"}
            for s in SIDES:
                tex[s] = next((cells[c][s] for c in block if edge[s](c) and cells[c][s]), "NULL")
            m.box(xs[i], ys[j], z0, xs[i + w], ys[j + h], z1, "sky" if sky else tex, m.world)


def arch(m, axis, lo, hi, a, b, spring, top, tex):
    """Round off the top corners of a doorway. It runs a..b along `axis`, and is lo..hi thick across it."""
    import math
    mid, r = (a + b) / 2, (b - a) / 2
    arc = [(mid - r * math.cos(t), spring + (top - spring) * math.sin(t)) for t in (0, math.pi / 5, math.pi * 0.4)]
    for (p, zp), (q, zq) in zip(arc, arc[1:]):
        for s in (1, -1):
            u, v = mid + s * (p - mid), mid + s * (q - mid)
            m.prism("y" if axis == "x" else "x", [(u, zp), (v, zq), (v, top), (u, top)], lo, hi, {"top": "NULL", "*": tex}, m.small)
