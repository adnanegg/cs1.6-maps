"""Crates (and other named textures) of a compiled map from the player's own Counter-Strike: python3 maplib/lab/classic.py <in.bsp> <out.bsp> [ours=side[/top] ...]
A map may name a texture without carrying it; the game then reads it from its own .wad files. Nothing of the game is copied: only the name stands in the map.
Works without a rebuild, but only where our texture has the same size as the game's (the light of a face depends on it). Default: {ladder1={ladder2, crate=sandcrtsmsd/sandcrtsmtp for 64 x 64, sandcrtlrgsd/sandcrtlrgtp for 128 x 128 and for the tall crates called "big".
With original wads in tools/engine/wads (never in git), BSP=release/<map>/maps/<map>.bsp lab/shots.sh shows the real thing. Without them: python3 maplib/lab/classic.py stand <wad> writes a wad with our own pictures under those names, to see that the search works."""
import re, struct, sys
import numpy as np
WADS = "halflife.wad;cs_dust.wad"                                  # {ladder2 is in the first, the crates in the second (looked up in an original copy); a wad that is missing stops the game, so name no others
SIZE = {"sandcrtsmsd": 64, "sandcrtsmtp": 64, "sandcrtlrgsd": 128, "sandcrtlrgtp": 128}
if sys.argv[1] == "stand":
    from PIL import Image
    from mapkit import ladder_picture, write_wad
    write_wad(sys.argv[2], {"{ladder2": ladder_picture(), **{k: Image.new("RGB", (s, s), (200, 160, 90) if k.endswith("sd") else (230, 200, 130)) for k, s in SIZE.items()}})
    sys.exit()
raw = open(sys.argv[1], "rb").read()
L = [raw[o:o + n] for o, n in (struct.unpack_from("<2i", raw, 4 + 8 * i) for i in range(15))]
n = struct.unpack_from("<i", L[2])[0]
off = struct.unpack_from(f"<{n}i", L[2], 4)
ends = sorted({o for o in off if o >= 0} | {len(L[2])})
tex = [None if o < 0 else L[2][o:next(e for e in ends if e > o)] for o in off]
name = lambda t: t[:16].split(b"\0")[0].decode("latin1").lower() if t else ""  # noqa: E731
ask = dict(a.split("=") for a in sys.argv[3:])
info = np.frombuffer(L[6], np.dtype([("v", "<8f4"), ("t", "<i4"), ("f", "<i4")])).copy()
planes = np.frombuffer(L[1], np.dtype([("n", "<3f4"), ("d", "<f4"), ("t", "<i4")]))
faces = np.frombuffer(L[7], np.dtype([("p", "<u2"), ("s", "<u2"), ("e", "<i4"), ("n", "<u2"), ("i", "<u2"), ("l", "<4u1"), ("o", "<i4")]))
flat = {}
for f in faces:
    flat.setdefault(int(f["i"]), set()).add(bool(abs(planes[f["p"]]["n"][2]) > .7))
done = 0
for i, t in enumerate(list(tex)):
    if not t:
        continue
    w, h = struct.unpack_from("<2i", t, 16)
    to = ask.get(name(t)) or ({64: "sandcrtsmsd/sandcrtsmtp", 128: "sandcrtlrgsd/sandcrtlrgtp"}.get(w) if name(t) in ("crate", "big") and w == h and not ask else "{ladder2" if name(t) == "{ladder1" and not ask else None)
    if not to:
        continue
    side, *top = to.split("/")
    for x in (side, *top):
        assert SIZE.get(x, w) == w == h, f"{x} has another size than {name(t)}"
    blank = lambda x: x.encode().ljust(16, b"\0") + struct.pack("<6i", w, h, 0, 0, 0, 0)  # noqa: E731
    tex[i] = blank(side)
    if top:
        tex.append(blank(top[0]))
        for k in np.flatnonzero(info["t"] == i):
            if flat.get(int(k)) == {True}:
                info["t"][k] = len(tex) - 1
    done += 1
    print(f"{name(t)} {w}x{h} -> {to}, {sum(int(info['t'][f['i']]) == i for f in faces)} sides")
if not done:
    print("nothing to change")
    open(sys.argv[2], "wb").write(raw)
    sys.exit()
L[6] = info.tobytes()
body, at = b"", 4 + 4 * len(tex)
heads = []
for t in tex:
    heads.append(-1 if t is None else at + len(body))
    body += (t or b"") + b"\0" * (-len(t or b"") % 4)
L[2] = struct.pack(f"<i{len(tex)}i", len(tex), *heads) + body
e = L[0].decode("latin1")
world, rest = e.split("}", 1)
world = re.sub(r'\n?"wad" "[^"]*"', "", world).rstrip("\n") + f'\n"wad" "{WADS}"\n'
L[0] = (world + "}" + rest).encode("latin1")
out, head = b"", []
for l in L:
    head += [4 + 120 + len(out), len(l)]
    out += l + b"\0" * (-len(l) % 4)
open(sys.argv[2], "wb").write(struct.pack("<i30i", 30, *head) + out)
