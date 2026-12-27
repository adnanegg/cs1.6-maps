#!/usr/bin/env bash
# make.sh <map> [nocheck]: generate, compile and pack a map, then check and render it.
# Extra light options for a map go into <map>/rad.opts.
set -uo pipefail
ROOT="$(dirname "$(dirname "$(readlink -f "$0")")")"
MAP="$1"; THREADS="${THREADS:-6}"; TOOLS="${SDHLT:-$ROOT/tools/SDHLT/tools}"
cd "$ROOT/$MAP" || exit 1
export PYTHONDONTWRITEBYTECODE=1
RAD="$(cat rad.opts 2>/dev/null || true)"
mkdir -p build
build() {
    set -e
    python3 generate.py
    cd build
    rm -f "$MAP".{bsp,err,log,lin,pts}
    "$TOOLS/sdHLCSG" -threads "$THREADS" -nowadtextures "$MAP"    # textures go inside the .bsp
    "$TOOLS/sdHLBSP" -threads "$THREADS" "$MAP"
    "$TOOLS/sdHLVIS" -threads "$THREADS" -full "$MAP"
    # shellcheck disable=SC2086
    "$TOOLS/sdHLRAD" -threads "$THREADS" -extra -bounce 8 $RAD -chart "$MAP"
    if [ -e "$MAP.lin" ] || [ -e "$MAP.pts" ]; then echo "error: LEAK, the map is not sealed"; exit 1; fi
    "$ROOT/maplib/pack.sh" "$MAP" .
}
( build ) > build/make.log 2>&1
STATUS=$?
echo "== $MAP: build exit $STATUS"
grep -iE 'warning|error|leak|assert|File "|entities$' build/make.log | cut -c1-240
if [ $STATUS -ne 0 ]; then tail -4 build/make.log; exit 1; fi
if [ "${2:-}" = nocheck ]; then exit 0; fi
python3 verify.py > build/checks.txt 2>&1 &
CHECK=$!
python3 verify.py render
wait $CHECK; STATUS=$?
cat build/checks.txt
exit $STATUS
