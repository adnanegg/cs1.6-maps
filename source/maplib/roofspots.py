"""roofspots.py, run inside a map folder: where a hatch or an outside ladder fits on every hand-drawn building."""
import sys, re, json
import flats, big
seen = []
real = flats.flat


def spy(w, x, y, floors, z=0, **kv):
    seen.append((x, y, floors, z))
    real(w, x, y, floors, z=z, **kv)


def done(w):
    G = 80
    for x, y, floors, z in seen:
        rows = [[r for r in f.strip("\n").split("\n")][::-1] for f in floors]
        W, H = max(map(len, rows[0])), len(rows[0])
        at = lambda f, i, j: rows[f][j][i:i + 1] or "#" if 0 <= j < H and 0 <= i < W else " "
        top = len(floors) - 1
        print(f"building {x},{y} to {x + W / 2:g},{y + H / 2:g}, roof z {z + 128 * len(floors)}")
        out = []
        for j in range(1, H - 2):
            for i in range(1, W - 2):
                if all(at(top, a, b) == "." for a in (i, i + 1) for b in (j, j + 1)):
                    for s, ends, room in (("west", ((i - 1, j), (i - 1, j + 1)), ((i + 2, j), (i + 2, j + 1))), ("east", ((i + 2, j), (i + 2, j + 1)), ((i - 1, j), (i - 1, j + 1))), ("south", ((i, j - 1), (i + 1, j - 1)), ((i, j + 2), (i + 1, j + 2))), ("north", ((i, j + 2), (i + 1, j + 2)), ((i, j - 1), (i + 1, j - 1)))):
                        if all(at(top, *c) == "#" for c in ends) and all(at(top, *c) == "." for c in room):
                            out.append(f"{x + i / 2:g},{y + j / 2:g} {s}")
        print("  hatch:", "; ".join(out[::max(1, len(out) // 14)]))
        out = []
        for s, n in (("west", H), ("east", H), ("south", W), ("north", W)):
            for k in range(1, n - 2):
                cell = lambda f, q: at(f, *{"west": (0, q), "east": (W - 1, q), "south": (q, 0), "north": (q, H - 1)}[s])
                if all(cell(f, q) == "#" for f in range(len(floors)) for q in (k - 1, k, k + 1, k + 2)):
                    t = (k + 1) / 2
                    px, py = {"west": (x - .3, y + t), "east": (x + W / 2 + .3, y + t), "south": (x + t, y - .3), "north": (x + t, y + H / 2 + .3)}[s]
                    X, Y = w.X(px), w.Y(py)
                    q = [q for q in w.zones if q.x0 <= X - 30 * (s in "southnorth") and X + 30 * (s in "southnorth") <= q.x1 and q.y0 <= Y - 30 * (s in "westeast") and Y + 30 * (s in "westeast") <= q.y1 and q.z1 >= z + 128 * len(floors) + 60]
                    if q and not any(a - 40 < X < c + 40 and b - 40 < Y < d + 40 for a, b, c, d, _ in w.solid_spots):
                        out.append(f"{s} {t + (y if s in ('west', 'east') else x):g} z{min(v.z0 for v in q)}")
        print("  street ladder:", "; ".join(out[::max(1, len(out) // 14)]))


flats.flat = spy
fin = big.Big.finish
def finish(w):
    for a in w.lanes: w.strew(*a)
    done(w)
big.Big.finish = finish
exec(compile(open("generate.py").read(), "generate.py", "exec"), {"__name__": "__main__", "__file__": "generate.py"})
