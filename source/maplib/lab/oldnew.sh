#!/usr/bin/env bash
# oldnew.sh <map> <out.jpg> "x y z pitch yaw" ...: the released map (left) beside the build of now (right). REV=commit takes another release, by default the last commit.
# The old map gets its own old models: with the new ones their old places are wrong, and it seems full of floating things.
. "$(dirname "$0")/env.sh"; M=$1; O=$(readlink -f "$2"); shift 2; R=$(cd "$ROOT" && git rev-parse "${REV:-HEAD}"); W="$OUT/oldnew_$$"; mkdir -p "$W/a" "$W/b" "$W/old"
(cd "$ROOT/.." && git archive "$R" "cstrike/maps/$M.bsp" "cstrike/models/$M") | tar -x -C "$W/old"
BSP="$W/old/cstrike/maps/$M.bsp" MODELS="$W/old/cstrike/models" KEEP="$W/a" "$LAB/shots.sh" "$M" /dev/null "$@"
KEEP="$W/b" "$LAB/shots.sh" "$M" /dev/null "$@"
python3 - "$W" "$O" <<'P'
import glob, sys
from PIL import Image, ImageDraw
A, B = [sorted(glob.glob(f"{sys.argv[1]}/{k}/*.png")) for k in "ab"]
im = Image.new("RGB", (1605, 24 + 502 * len(B)), (20, 20, 20))
d = ImageDraw.Draw(im)
d.text((380, 6), "BEFORE", fill="white"), d.text((1185, 6), "AFTER", fill="white")
for k, F in enumerate((A, B)):
    for i, f in enumerate(F):
        im.paste(Image.open(f).convert("RGB").resize((800, 500)), (k * 805, 24 + i * 502))
im.save(sys.argv[2], quality=87)
print(len(A), "before,", len(B), "after")
P
rm -r "$W"
