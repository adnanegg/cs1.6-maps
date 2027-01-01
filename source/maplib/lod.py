"""lod.py: level of detail for a game that has none.

The game sends a model to a player when the visibility table says that the player's leaf can see the leaf around the model's origin.
Jungle sectors therefore keep their origins in tiny closed rooms under the map (their points are stored far away from the origin),
and this script writes, after the compile, from which leaves each room counts as seen: those that can see the plants, and only within
the distance that suits that version. Hills and houses hide things too, which the compiler's own table ignores, so lines of sight are tested one by one (see.c).
build/lod.json holds [{at, pts, near, far, spread}].
"""
import ctypes
import itertools
import json
import os
import re
import struct
import subprocess
import sys
import time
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


def eyes(b, p):
    """Which points can be the eyes of a player: there his body, standing or crouched, is not inside anything."""
    nodes, planes = np.array(b.clips, np.int64), np.array([q[:4] for q in b.planes])
    ok = np.zeros(len(p), bool)
    for hull, dz in ((1, 17), (3, 12)):
        node, live = np.full(len(p), b.models[0][9 + hull]), np.arange(len(p))
        q = p - (0, 0, dz)
        while len(live):
            pl = planes[nodes[node[live], 0]]
            node[live] = nodes[node[live], 1 + ((q[live] * pl[:, :3]).sum(1) < pl[:, 3]).astype(int)]
            live = live[node[live] >= 0]
        ok |= node != -2
    return ok


def cull(b, see, L, want, lib, whole=(), rays=int(os.environ.get('GAZE', 90000)), again=int(os.environ.get('AGAIN', 40)), npt=48):
    """The compiler only knows which rooms are connected; in open country it lets nearly everything be drawn, also what lies behind a hill.
    Here every pair of leaves is asked with lines of sight between random points. Pairs next to a visible one are asked again with many more lines,
    and what still touches a visible pair on several sides stays visible, so that nothing vanishes at the edges."""
    from scipy.sparse import csr_matrix
    n = len(L) - 1
    P_ = lambda a: a.ctypes.data_as(ctypes.c_void_p)  # noqa: E731
    planes = np.array([b.planes[q[0]][:4] for q in b.nodes], np.float32)
    kids = np.array([q[1:3] for q in b.nodes], np.int32)
    full = np.array([l[0] in (-2, -6) for l in b.leaves], np.uint8)
    box = np.ascontiguousarray(L, np.float32)
    pts, cnt = np.zeros((n + 1, npt, 3), np.float32), np.zeros(n + 1, np.int32)
    reach = np.zeros(n + 1, bool)                                        # leaves that can hold somebody's eyes: only they need a short list
    many = np.zeros((n + 1, 256, 3), np.float32)
    lib.fill(P_(planes), P_(kids), P_(box), P_(want.astype(np.uint8)), P_(many), P_(cnt), 256, n + 1, 6000)
    who, k = np.nonzero(np.arange(256)[None] < cnt[:, None])
    p = many[who, k]
    ok = eyes(b, p)
    order = np.flatnonzero(ok)
    first_, start, num = np.unique(who[order], return_index=True, return_counts=True)
    lib.fill(P_(planes), P_(kids), P_(box), P_(want.astype(np.uint8)), P_(pts), P_(cnt), npt, n + 1, 4000)
    pts[:], cnt = many[:, :npt], np.minimum(cnt, npt).astype(np.int32)
    for l, a, m in zip(first_, start, num):
        reach[l] = True
        cnt[l] = min(m, npt)
        pts[l, :cnt[l]] = p[order[a:a + cnt[l]]]
    air = (want & ~reach).astype(np.uint8)                                # up there nobody stands: only what bounds these leaves can be seen
    pts = np.ascontiguousarray(pts)
    many_n = np.zeros(n + 1, np.int32)
    lib.fill(P_(planes), P_(kids), P_(box), P_(air), P_(many), P_(many_n), 256, n + 1, 6000)
    lib.skin(P_(planes), P_(kids), P_(full), P_(many), P_(many_n), 256, P_(air), P_(pts), P_(cnt), npt, n + 1, 4000)
    ask = (see | see.T) & want[:, None] & want[None] & (reach[:, None] | reach[None])
    np.fill_diagonal(ask, False)
    t = time.time()
    out = np.zeros((n + 1, n + 1), np.uint8)
    who = reach.astype(np.uint8)
    lib.gaze(P_(planes), P_(kids), P_(full), P_(pts), P_(cnt), npt, P_(out), P_(who), P_(air), n + 1, rays, 4)
    out = ((out | out.T) & ask).astype(np.uint8)
    first = int(out.sum())
    print(f"  looked around: {time.time() - t:.0f} s", flush=True)
    lo, hi = L[:, :3], L[:, 3:]                                          # leaves that touch
    i, j = [], []
    for k in np.flatnonzero(want):
        t = np.flatnonzero(want & (lo <= hi[k] + 1).all(1) & (hi >= lo[k] - 1).all(1))
        i.append(np.full(len(t), k)), j.append(t)
    i, j = np.concatenate(i), np.concatenate(j)
    N = csr_matrix((np.ones(len(i), np.float32), (i, j)), (n + 1, n + 1))
    deg = np.maximum(np.asarray(N.sum(1)).ravel(), 1)
    fresh = out
    for turn in range(2):                                                # follow the edge of what is visible outwards
        by = N @ fresh.astype(np.float32)
        more = ask & (out == 0) & ((by > 0) | (by.T > 0))
        got = more.astype(np.uint8)
        t = time.time()
        lib.pairs(P_(planes), P_(kids), P_(full), P_(pts), P_(cnt), npt, P_(got), P_(more.astype(np.uint8)), n + 1, again, 4)
        print(f"  again: {int(more.sum())} pairs, {int(got.sum())} seen, {time.time() - t:.0f} s", flush=True)
        out |= got
        fresh = got
    sure = out.astype(bool)
    share = (N @ out.astype(np.float32)) / deg[:, None]
    out = out.astype(bool) | ask & ((share > .34) | (share.T > .34))
    out |= ask & (N.toarray() > 0)                                       # neighbours always see each other
    for q in whole:                                                      # a house far away is drawn whole or not at all
        q = np.array(q, float)
        part = want & (lo <= q[3:]).all(1) & (hi >= q[:3]).all(1) & ((hi - lo).max(1) < 2500)
        if part.any():
            some = sure[:, part].any(1)
            out[np.ix_(some, part)] |= ask[np.ix_(some, part)]
    print(f"cull: {reach.sum()} of {want.sum()} leaves can hold eyes, {int(ask.sum())} pairs of leaves, {first} seen at once, {int(out.sum())} kept, {int((want & (cnt == 0)).sum())} leaves without points")
    keep = ~(reach[:, None] & want[None])
    if Path("dive.json").exists():             # eyes below this height see everything VIS allows: under a hull the gaps are too narrow for our rays
        gap = np.maximum(0, np.maximum(lo[:, None] - hi[None], lo[None] - hi[:, None]))
        keep |= (hi[:, 2] <= json.loads(Path("dive.json").read_text()) + 1)[:, None] & (np.square(gap).sum(2) < 1700 ** 2)
    res = np.where(keep, see, out)
    np.fill_diagonal(res, True)
    return res, reach


def ghosts(lib, text):
    """Blocks of the .map file that stop players and are drawn by nobody stand where models stand. The compiler takes them for walls; sight goes through them."""
    rx = re.compile(r"\( (\S+) (\S+) (\S+) \) " * 3 + r"(\S+)")
    plane, first, box = [], [0], []
    for ent in re.findall(r'"classname" "func_detail"\n(.*?)\n\}\n\}', text, re.S):
        for block in ent.split("{")[1:]:
            if " 0 2 2" in block:                                                    # drawn.py: a model shows this block
                continue
            q = [m.groups() for m in map(rx.match, block.strip().splitlines()) if m]
            if len(q) < 4 or any(f[9] != "NULL" for f in q):
                continue
            v = np.array([f[:9] for f in q], float).reshape(-1, 3, 3)
            u = np.cross(v[:, 2] - v[:, 0], v[:, 1] - v[:, 0])
            u /= np.linalg.norm(u, axis=1)[:, None]
            d = (u * v[:, 0]).sum(1)
            k = np.array(list(itertools.combinations(range(len(u)), 3)))        # the corners: where three sides meet and no other cuts them off
            k = k[abs(np.linalg.det(u[k])) > 1e-4]
            c = np.linalg.solve(u[k], d[k][..., None])[..., 0]
            c = c[(c @ u.T <= d + .1).all(1)]
            if len(c) < 4:
                continue
            plane += np.c_[u, d].tolist()
            first.append(len(plane)), box.append((*c.min(0), *c.max(0)))
    a = [np.array(plane, np.float32).reshape(-1, 4), np.array(first, np.int32), np.array(box, np.float32).reshape(-1, 6)]
    lib.ghosts(*(q.ctypes.data_as(ctypes.c_void_p) for q in a), len(box))
    print(f"{len(box)} blocks that are solid but not drawn: sight goes through them")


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
    subprocess.run(["cc", "-O3", "-march=native", "-shared", "-fPIC", "-o", lib, Path(__file__).with_name("see.c"), "-lpthread", "-lm"], check=True)
    so = ctypes.CDLL(str(lib.resolve()))
    see_c = so.look
    ghosts(so, bsp.with_suffix(".map").read_text())
    reach, every = open_, see.copy()                                     # what the compiler thinks can be seen, before cull() takes away what nobody saw
    if not os.environ.get("NOCULL"):
        see, reach = cull(b, see, L, open_ & ~hidden & (np.arange(n + 1) > 0), so, json.loads((bsp.parent / "whole.json").read_text()) if (bsp.parent / "whole.json").exists() else ())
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
        around = np.concatenate([P + (dx, dy, 0) for dx in (-w, 0, w) for dy in (-w, 0, w)]) if w else P
        around = around[~b.solid(around)]
        if not len(around):
            print("warning: a thing that nobody can see at", [round(v) for v in P[0]])
            return np.zeros(n + 1, bool), np.zeros(n + 1)
        near = {v for v in (b.leaf(p) for p in around) if 0 < v <= n}
        d = np.min([np.hypot(np.maximum(np.maximum(L[:, 0] - x, x - L[:, 3]), 0), np.maximum(np.maximum(L[:, 1] - y, y - L[:, 4]), 0)) for x, y in {(p[0], p[1]) for p in q["pts"]}], axis=0)
        least = np.full(len(group) + 1, 1e9)
        np.minimum.at(least, gid, d)
        d = least[gid]
        may = every[:, sorted(near)].any(1) & open_ & ~hidden & (d < q["limit"])
        may[0] = False
        T, out = np.ascontiguousarray(rng.permutation(around).astype(np.float32)), (may & reach).astype(np.uint8)
        see_c(P_(planes), P_(kids), P_(full), P_(box), P_(T), len(T), P_(out), n + 1, max(int(os.environ.get("RAYS", 2500)), 3 * len(T)), 4)
        got = out.astype(bool) | may & ~reach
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
    if len(vis) > 1.6e6:                                                  # rows of places where no player's eyes can be (high in the air, for spectators): neighbours share one
        high = {}
        for i in np.flatnonzero(open_ & ~hidden & ~reach):
            if i:
                high.setdefault((int((L[i, 0] + L[i, 3]) // 1200), int((L[i, 1] + L[i, 4]) // 1200)), []).append(i)
        for g in high.values():
            see[g] = see[g].any(0)
        was = len(vis)
        vis, at = pack(see[1:, 1:])
        print(f"  {sum(map(len, high.values()))} leaves without eyes share {len(high)} rows: table {was} -> {len(vis)}")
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
    assert len(vis) <= 2 ** 21, f"error: visibility table of {len(vis)} bytes, the format allows 2097152: fewer leaves, that is fewer blocks (NULL ones count) in open places"
    print(f"lod: {len(rooms)} rooms, {n} leaves, table {old[1]} -> {len(vis)} bytes")


if __name__ == "__main__":
    B = Path(sys.argv[1])
    if (B / "lod.json").exists():
        main(next(B.glob("*.bsp")), B / "lod.json")
