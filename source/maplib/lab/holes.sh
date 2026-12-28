#!/usr/bin/env bash
# holes.sh <map> <views> [seed]: the same random views with our culling and with everything visible, without models. Big numbers = something vanishes.
. "$(dirname "$0")/env.sh"; M=$1; N=${2:-60}; B="$ROOT/$M/build"; W="$OUT/holes"; rm -rf "$W"; mkdir -p "$W/full"
python3 - "$B/$M.bsp" "$W/full/$M.bsp" <<'P'
import struct, sys
d = bytearray(open(sys.argv[1], "rb").read())
o, l = struct.unpack_from("<2i", d, 4 + 8 * 10)
for i in range(l // 28):
    struct.pack_into("<i", d, o + 28 * i + 4, -1)               # a leaf without a table sees everything
open(sys.argv[2], "wb").write(d)
P
python3 - "$B/$M.bsp" "$N" "${3:-1}" > "$W/views.txt" <<'P'
import random, sys
from pathlib import Path
import numpy as np
import lod
from bspcheck import Bsp
b, r, n = Bsp(Path(sys.argv[1])), random.Random(int(sys.argv[3])), 0
lo, hi = b.models[0][:3], b.models[0][3:6]
while n < int(sys.argv[2]):                                    # places where somebody can stand
    x, y, z = r.uniform(lo[0], hi[0]), r.uniform(lo[1], hi[1]), r.uniform(-300, 420)
    if not lod.eyes(b, np.array([[x, y, z]]))[0] or lod.eyes(b, np.array([[x, y, z - 70]]))[0] or b.leaves[b.leaf((x, y, z))][0] != -1:
        continue
    print(round(x), round(y), round(z), r.randint(-14, 10), r.randrange(360))
    n += 1
P
mapfile -t V < "$W/views.txt"
ENTS=0 KEEP="$W/a" bash "$LAB/shots.sh" "$M" "$W/a.jpg" "${V[@]}" &
ENTS=0 KEEP="$W/b" BSP="$W/full/$M.bsp" bash "$LAB/shots.sh" "$M" "$W/b.jpg" "${V[@]}" & wait
python3 - "$W" <<'P'
import sys
from pathlib import Path
import numpy as np
from PIL import Image
W = Path(sys.argv[1]); V = (W / "views.txt").read_text().split("\n"); R = []
for f in sorted((W / "a").glob("*.png")):
    g = W / "b" / f.name
    if g.exists():
        p, q = [np.array(Image.open(k).convert("RGB")).astype(int)[20:-24] for k in (f, g)]
        R.append((int((abs(p - q).sum(2) > 40).sum()), f.name, V[int(f.stem)]))
R.sort(reverse=True)
print(f"{len(R)} views, {sum(r[0] > 30 for r in R)} differ; worst:", *R[:8], sep="\n  ")
im = Image.new("RGB", (1290, 4 * 402))
for k, (_, n, _) in enumerate(R[:4]):
    for t, d in enumerate("ab"):
        im.paste(Image.open(W / d / n).convert("RGB").resize((640, 400)), (t * 645, k * 402))
im.save(W / "worst.jpg", quality=80)
print("left: culled, right: full ->", W / "worst.jpg")
P
