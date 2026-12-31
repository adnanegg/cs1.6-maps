"""eras.py veils <map.bsp> | eras.py links <map.bsp> <map.nav>: the bots of a map with time doors (maplib/eras.py).
veils: before they learn: the veils become walls, so that their map ends in the middle of every doorway (same file size).
links: after they have learned: joins the two halves of every doorway across the two towns, and no bot hides in a doorway. Both do nothing on a map without time doors."""
import re
import struct
import sys
from pathlib import Path


def entities(b):
    a, n = struct.unpack_from("<2i", b, 4)
    return a, [(m.start() + a, m.group()) for m in re.finditer(rb"\{[^}]*\}", b[a:a + n])]


def value(e, k):
    m = re.search(b'"%s" "([^"]*)"' % k.encode(), e)
    return m and m[1].decode()


def veils(path):
    b = bytearray(Path(path).read_bytes())
    n = 0
    for at, e in entities(b)[1]:
        if value(e, "targetname") == "timeveil":
            q = e.replace(b'"func_illusionary"', b'"func_wall"' + b" " * 7).replace(b'"timeveil"', b'"timewall"')
            b[at:at + len(e)], n = q, n + 1
    if n:
        print(n, "veils are walls while the bots learn")
    k = 0
    for at, e in entities(b)[1]:                                                 # blasts.py: the clock stands, and what will shut a way does so already
        q = e.replace(b'"roundclock"', b'"roundclocx"') if value(e, "targetname") == "roundclock" else e.replace(b'"func_door"', b'"func_wall"') if value(e, "closer") else e
        if q != e:
            b[at:at + len(e)], k = q, k + 1
    if k:
        print(k, "parts of the blasts stand still while the bots learn")
    if n or k:
        Path(path).write_bytes(b)


def doors(path):
    """[(x0, x1, y of the wall here, y of the wall there, floor)] for both ways through every doorway"""
    b = Path(path).read_bytes()
    lump = struct.unpack_from("<2i", b, 4 + 8 * 14)[0]
    E = [e for _, e in entities(b)[1]]
    to = {value(e, "targetname"): [float(v) for v in value(e, "origin").split()] for e in E if value(e, "classname") == "info_teleport_destination"}
    out = {}
    for e in E:
        t = value(e, "target") or ""
        if value(e, "classname") == "trigger_teleport" and t.startswith("time_"):
            q = struct.unpack_from("<6f", b, lump + 64 * int(value(e, "model")[1:]))
            d = 1 if t.endswith("n") else -1
            k = t[:-2] + t[-1]
            y = (q[1] + q[4]) / 2 + d * 9
            x0, x1 = out[k][:2] if k in out else (9e9, -9e9)
            out[k] = (min(x0, q[0]), max(x1, q[3]), y, to[t][1] - d * 44, q[2], d)
    return list(out.values())


def links(path, nav):
    D = doors(path)
    if not D:
        return 0
    b, o = Path(nav).read_bytes(), 12
    if struct.unpack_from("<I", b, 4)[0] >= 5:
        n, = struct.unpack_from("<H", b, o)
        o += 2
        for _ in range(n):
            o += 2 + struct.unpack_from("<H", b, o)[0]
    n, = struct.unpack_from("<I", b, o)
    o += 4
    head, A, dropped = b[:o], [], 0
    lost = lambda q: any(x0 - 20 < q[0] < x1 + 20 and abs(q[1] - y) < 84 and abs(q[2] - z) < 60 for x0, x1, y, _, z, _ in D)  # noqa: E731
    for _ in range(n):
        s = o
        i, _, *e = struct.unpack_from("<IB8f", b, o)
        o += 37
        con = []
        for _ in range(4):
            k, = struct.unpack_from("<I", b, o)
            con.append(list(struct.unpack_from(f"<{k}I", b, o + 4)))
            o += 4 + 4 * k
        k = b[o]
        spots = [b[o + 1 + 17 * j:o + 18 + 17 * j] for j in range(k)]
        o += 1 + 17 * k
        t = o
        keep = [q for q in spots if not lost(struct.unpack_from("<3f", q, 4))]
        dropped += k - len(keep)
        k = b[o]
        o += 1
        for _ in range(k):                                                     # ways to approach: 14 bytes each
            o += 14
        k, = struct.unpack_from("<I", b, o)
        o += 4
        for _ in range(k):                                                     # what one meets on the way through
            o += 10
            o += 1 + 5 * b[o]
        o += 2
        A.append([i, b[s:s + 37], con, bytes([len(keep)]) + b"".join(keep) + b[t:o], e])
    assert o == len(b), "the .nav file was not read right"
    made, left = 0, []
    for x0, x1, y, y2, z, d in D:
        half = lambda yy, side: [a for a in A if abs(a[4][2] - z) < 60 and min(a[4][3], x1) - max(a[4][0], x0) > 20 and (yy - 72 < a[4][4] < yy + 1 if side < 0 else yy - 1 < a[4][1] < yy + 72)]  # noqa: E731
        S, N = half(y, -d), half(y2, d)
        pairs = [(s, q) for s in S for q in N if min(s[4][3], q[4][3]) - max(s[4][0], q[4][0]) >= 20]
        for s, q in pairs:
            s[2][2 if d > 0 else 0].append(q[0])                               # 2 = the side of larger y, 0 = of smaller y
        made += len(pairs)
        if not pairs:
            left.append((round(x0), round(y), d))
    Path(nav).write_bytes(head + b"".join(h + b"".join(struct.pack(f"<I{len(c)}I", len(c), *c) for c in con) + t for _, h, con, t, _ in A))
    print(f"time doors: {len(D) // 4} doorways joined by {made} links, {dropped} hiding spots dropped" + (f", NOT JOINED: {left}" if left else ""))
    return len(left)


if __name__ == "__main__":
    sys.exit(veils(sys.argv[2]) if sys.argv[1] == "veils" else links(*sys.argv[2:4]))
