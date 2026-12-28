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
[ -e "$BUILD/../credits.txt" ] && cp "$BUILD/../credits.txt" "$OUT/maps/${MAP}_credits.txt"      # names that must travel with the map
for d in sound models gfx; do if [ -d "$BUILD/$d" ]; then cp -r "$BUILD/$d" "$OUT/"; fi; done
cd "$OUT"
python3 -m zipfile -c "$RELEASE/$MAP.zip" *
python3 "$(dirname "$RELEASE")/maplib/bundle.py"          # refresh release/all_maps_list.txt
echo "ready: $OUT"
