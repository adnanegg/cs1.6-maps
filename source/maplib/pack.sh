#!/usr/bin/env bash
# pack.sh <map> <build folder>: fill release/<map>/ with the folders to copy into cstrike/, and zip it.
set -euo pipefail
MAP="$1"; BUILD="$(readlink -f "$2")"
RELEASE="$(dirname "$(dirname "$(readlink -f "$0")")")/release"
OUT="$RELEASE/$MAP"

rm -rf "${OUT:?}" "$RELEASE/$MAP.zip"
mkdir -p "$OUT/maps"
for ext in bsp res txt; do
    if [ -e "$BUILD/$MAP.$ext" ]; then cp "$BUILD/$MAP.$ext" "$OUT/maps/"; fi
done
if [ "$BUILD/$MAP.nav" -nt "$BUILD/$MAP.bsp" ]; then cp "$BUILD/$MAP.nav" "$OUT/maps/"; fi      # what the bots learned (lab/learn.sh); only if it belongs to this compile
if [ -z "${OWN:-}" ]; then     # crates and ladders from the player's own game (OWN=1 keeps ours); the bots' file notes the size of the map
    python3 "$(dirname "$RELEASE")/maplib/lab/classic.py" "$BUILD/$MAP.bsp" "$OUT/maps/$MAP.bsp"
    python3 - "$OUT/maps/$MAP" <<'P'
import os, struct, sys
b, n = sys.argv[1] + ".bsp", sys.argv[1] + ".nav"
if os.path.exists(n):
    raw = bytearray(open(n, "rb").read())
    if struct.unpack_from("<2I", raw)[0] == 0xFEEDFACE and struct.unpack_from("<2I", raw)[1] >= 4:
        struct.pack_into("<I", raw, 8, os.path.getsize(b))
        open(n, "wb").write(raw)
P
fi
[ -e "$BUILD/../credits.txt" ] && cp "$BUILD/../credits.txt" "$OUT/maps/${MAP}_credits.txt"      # names that must travel with the map
SKY=$(grep -m1 -o '"skyname" "[^"]*"' "$BUILD/$MAP.map" | cut -d'"' -f4) || true; if [ -n "$SKY" ] && [ ! -e "$BUILD/gfx/env/${SKY}up.tga" ]; then echo "FAILED: the sky $SKY has no pictures in build/gfx/env"; exit 1; fi
for d in sound models gfx; do if [ -d "$BUILD/$d" ]; then cp -r "$BUILD/$d" "$OUT/"; fi; done
cd "$OUT"
python3 -m zipfile -c "$RELEASE/$MAP.zip" *
python3 "$(dirname "$RELEASE")/maplib/bundle.py"          # refresh release/all_maps_list.txt
echo "ready: $OUT"
