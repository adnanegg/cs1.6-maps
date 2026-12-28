#!/usr/bin/env bash
# draft.sh <map>: generate and compile with quick light
set -uo pipefail; . "$(dirname "$0")/env.sh"; M="$1"; cd "$ROOT/$M" || exit 1
mkdir -p build; rm -rf build/models build/sound build/gfx
python3 generate.py > build/gen.log 2>&1 || { tail -5 build/gen.log; exit 1; }; grep WARNING build/gen.log; tail -3 build/gen.log | cut -c1-260
cd build; rm -f "$M".{bsp,err,log,lin,pts,prt}
H=$(grep -q "from wild" ../generate.py && echo -nohull2)
for t in "sdHLCSG -nowadtextures -cliptype $(cat ../clip.txt 2>/dev/null || echo simple)" "sdHLBSP $H" "sdHLVIS -full" "sdHLRAD ${LIGHT:--fast -bounce 1} $(cat ../light.txt 2>/dev/null)"; do set -- $t
    "$T/$1" -threads "${THREADS:-4}" "${@:2}" "$M" > "$1.log" 2>&1 || { echo "$1 failed"; tail -5 "$1.log"; exit 1; }; done
grep -hiE 'warning|error|leak|exceed|clipnodes' sdHL*.log | sort | uniq -c | cut -c1-150 | head -12
[ -e "$M.lin" ] && { echo "LEAK, see build/$M.lin"; exit 1; }
cp "$M.bsp" raw.keep; [ -z "${NOLOD:-}" ] && [ -e lod.json ] && bash "$LAB/lod.sh" "$M"; true
