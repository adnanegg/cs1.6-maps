#!/usr/bin/env bash
# clip.sh <map>: the compiler knows several ways to make the world that players touch out of the blocks, and each of them drops a floor somewhere.
# Tries all four on the generated .map, counts the holes with sink.py and writes the best way to <map>/clip.txt, which makebig.sh and draft.sh read.
. "$(dirname "$0")/env.sh"; M=$1; W=$(mktemp -d); export M W T LAB ROOT
one() { d=$W/$1; mkdir -p "$d"; cp "$ROOT/$M/build/$M.map" "$d/"; cp "$ROOT/$M"/build/*.wad "$d/" 2>/dev/null; cd "$d" || exit
    "$T/sdHLCSG" -nowadtextures -cliptype "$1" -threads 1 "$M" > csg.log 2>&1; "$T/sdHLBSP" -threads 1 -nohull2 "$M" > bsp.log 2>&1
    python3 "$LAB/sink.py" "$d/$M.bsp" 24 > sink.txt; echo "$(sed -n '1s/.* \([0-9]*\) where .*/\1/p' sink.txt) $1"; }
export -f one
printf '%s\n' simple legacy normalized precise | xargs -P 4 -I{} bash -c 'one {}' | sort -n | tee "$W/all"
B=$(head -1 "$W/all" | cut -d' ' -f2); echo "$B" > "$ROOT/$M/clip.txt"; echo "taken: $B"; cat "$W/$B/sink.txt"; rm -rf "$W"
