#!/usr/bin/env bash
# makebig.sh <map> [fast]: generate, compile, check, draw. "fast" skips good light and packing.
set -uo pipefail
ROOT="$(dirname "$(dirname "$(readlink -f "$0")")")"; MAP="$1"; T="$ROOT/tools/SDHLT/tools"; N="${THREADS:-1}"
cd "$ROOT/$MAP" || exit 1
export PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$ROOT/maplib"
mkdir -p build; rm -rf build/sound build/models build/gfx
(
    set -e
    python3 generate.py
    cd build; rm -f "$MAP".{bsp,err,log,lin,pts}
    "$T/sdHLCSG" -threads $N -nowadtextures -cliptype "$(cat ../clip.txt 2>/dev/null || echo simple)" "$MAP"          # lab/clip.sh writes clip.txt
    "$T/sdHLBSP" -threads $N $(grep -q "from wild" ../generate.py && echo -nohull2) "$MAP"
    if [ -e "$MAP.lin" ] || [ -e "$MAP.pts" ]; then echo "error: LEAK"; exit 1; fi
    if [ "${2:-}" = fast ]; then "$T/sdHLVIS" -threads $N -fast "$MAP"; "$T/sdHLRAD" -threads $N -fast -bounce 1 $(cat ../light.txt 2>/dev/null) "$MAP"
    else "$T/sdHLVIS" -threads $N -full "$MAP"; "$T/sdHLRAD" -threads $N -extra -bounce 5 -chart $(cat ../light.txt 2>/dev/null) "$MAP"; fi
    python3 "$ROOT/maplib/lab/fixladders.py" "$MAP.bsp" laddered.bsp; mv laddered.bsp "$MAP.bsp"      # W takes you over the edge and down
    cp "$MAP.bsp" raw.keep                      # for lab/lod.sh
    python3 "$ROOT/maplib/lod.py" .
) > build/make.log 2>&1
S=$?
{
echo "=== $MAP: build exit $S"
grep -iE 'warning|error|leak|assert|File "|entities$|exceed' build/make.log | cut -c1-220
grep -iE 'allocblock|clipnodes' build/make.log | head -2
if [ $S -ne 0 ]; then tail -4 build/make.log; exit 1; fi
python3 "$ROOT/maplib/bigcheck.py" . & python3 "$ROOT/maplib/bigcheck.py" . render; wait %1; S=$?
} > build/checks.txt 2>&1
cat build/checks.txt
if [ $S = 0 ] && [ "${2:-}" != fast ]; then "$ROOT/maplib/pack.sh" "$MAP" build; fi
exit $S
