"""lod.py: level of detail for a game that has none.

The game sends a model to a player when the visibility table says that the player's leaf can see the leaf around the model's origin.
Jungle sectors therefore keep their origins in tiny closed rooms under the map (their points are stored far away from the origin),
and this script writes, after the compile, from which leaves each room counts as seen: those that can see the plants, and only within
the distance that suits that version. Hills and houses hide things too, which the compiler's own table ignores, so lines of sight are tested one by one (see.c).
build/lod.json holds [{at, pts, near, far, spread}].
"""
import ctypes
import json
import os
import struct
import subprocess
import sys
from pathlib import Path
import numpy as np
from bspcheck import Bsp


def unpack(b, n):
    """Visibility as a table of bits: row = seen from leaf, column = leaf."""
    out = np.ones((n + 1, n + 1), bool)
    size = (n + 7) // 8
    for i in range(1, n + 1):
        at = b.leaves[i][1]
        if at < 0:
            continue
        row = bytearray()
        while len(row) < size:
            v = b.vis[at]
            if v:
                row.append(v)
                at += 1
            else:
                row += bytes(b.vis[at + 1])
                at += 2
        out[i, 1:] = np.unpackbits(np.frombuffer(bytes(row[:size]), np.uint8), bitorder="little")[:n]
    return out


def pack(rows):
    out, at, seen = bytearray(), [], {}
    for r in rows:
        raw = np.packbits(r, bitorder="little").tobytes()
        if raw in seen:
            at.append(seen[raw])
            continue
        seen[raw] = len(out)
        at.append(len(out))
        i = 0
        while i < len(raw):
            if raw[i]:
                out.append(raw[i])
                i += 1
                continue
            k = i
            while k < len(raw) and raw[k] == 0 and k - i < 255:
                k += 1
            out += bytes((0, k - i))
            i = k
    return bytes(out), at


def main(bsp, plan):
    b, plan = Bsp(bsp), json.loads(plan.read_text())
    n = b.models[0][13]
    see = unpack(b, n)
    L = np.array([l[2:8] for l in b.leaves[:n + 1]], float)
    open_ = np.array([l[0] != -2 for l in b.leaves[:n + 1]])
    group = {}                                                           # leaves that share a row, to keep the table small
    for i in range(1, n + 1):
        c = (L[i, :3] + L[i, 3:]) / 2
        group.setdefault((b.leaves[i][1], int(c[0] // 200), int(c[1] // 200), int(c[2] // 200)), []).append(i)
    gid = np.zeros(n + 1, int)
    for k, g in enumerate(group.values(), 1):
        gid[g] = k
    rooms, bits = {}, []
    for q in plan:
        r = b.leaf(q["at"])
        assert 0 < r <= n and open_[r] and r not in rooms, f"room of {q['at']} is wrong"
        rooms[r] = q
    hidden = np.zeros(n + 1, bool)
    hidden[list(rooms)] = True
    lib = bsp.parent / "see.so"
    subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", lib, Path(__file__).with_name("see.c"), "-lpthread"], check=True)
    see_c = ctypes.CDLL(str(lib.resolve())).look
    planes = np.array([b.planes[q[0]][:4] for q in b.nodes], np.float32)
    kids = np.array([q[1:3] for q in b.nodes], np.int32)
    full = np.array([l[0] in (-2, -6) for l in b.leaves], np.uint8)
    rng = np.random.default_rng(5)
    box = L.astype(np.float32).copy()
    P_ = lambda a: a.ctypes.data_as(ctypes.c_void_p)  # noqa: E731
    known = {}

    def seen(q):
        """(leaves that see it, their distance), the same for all leaves of a group."""
        P, w = np.array(q["pts"], float), q["spread"]
        around = np.concatenate([P + (dx, dy, 0) for dx in (-w, 0, w) for dy in (-w, 0, w)])
        around = around[~b.solid(around)]
        near = {v for v in (b.leaf(p) for p in around) if 0 < v <= n}
        d = np.min([np.hypot(np.maximum(np.maximum(L[:, 0] - x, x - L[:, 3]), 0), np.maximum(np.maximum(L[:, 1] - y, y - L[:, 4]), 0)) for x, y in {(p[0], p[1]) for p in q["pts"]}], axis=0)
        least = np.full(len(group) + 1, 1e9)
        np.minimum.at(least, gid, d)
        d = least[gid]
        may = see[:, sorted(near)].any(1) & open_ & ~hidden & (d < q["limit"])
        may[0] = False
        T, out = np.ascontiguousarray(rng.permutation(around).astype(np.float32)), may.astype(np.uint8)
        see_c(P_(planes), P_(kids), P_(full), P_(box), P_(T), len(T), P_(out), n + 1, int(os.environ.get("RAYS", 480)), 4)
        got = out.astype(bool)
        all_ = got.copy()                                                # a corner that the test missed: ask the neighbours
        for i in np.flatnonzero(may & ~got):
            by = open_ & ~hidden & (box[:, :3] <= box[i, 3:] + 1).all(1) & (box[:, 3:] >= box[i, :3] - 1).all(1)
            all_[i] = got[by].mean() > .5
        any_ = np.zeros(len(group) + 1, bool)
        np.logical_or.at(any_, gid, all_)
        return any_[gid] & open_ & ~hidden, d

    for r, q in rooms.items():
        key = json.dumps(q["pts"])
        q["limit"] = max(o["far"] for o in plan if o["pts"] == q["pts"])
        if key not in known:
            known[key] = seen(q)
        s, d = known[key]
        bits.append((r, s & (d >= q["near"]) & (d < q["far"])))
    for r, s in bits:
        see[:, r] = s
        see[r] = False
        see[r, r] = True
    vis, at = pack(see[1:, 1:])
    data = bytearray(b.data)
    lo = b.lumps[10][0]
    for i in range(1, n + 1):
        struct.pack_into("<i", data, lo + 28 * i + 4, at[i - 1])
        if hidden[i]:
            struct.pack_into("<H", data, lo + 28 * i + 22, 0)            # its sky is never drawn
    while len(data) % 4:
        data.append(0)
    struct.pack_into("<2i", data, 4 + 8 * 4, len(data), len(vis))       # the new table goes to the end of the file
    old = b.lumps[4]
    data[old[0]:sum(old)] = bytes(old[1])
    data += vis
    bsp.write_bytes(data)
    print(f"lod: {len(rooms)} rooms, {n} leaves, table {old[1]} -> {len(vis)} bytes")


if __name__ == "__main__":
    B = Path(sys.argv[1])
    if (B / "lod.json").exists():
        main(next(B.glob("*.bsp")), B / "lod.json")
