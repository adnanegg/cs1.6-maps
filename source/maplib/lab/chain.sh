#!/usr/bin/env bash
# chain.sh <map>: full build, then the full test, 5 to 6 minutes. Start it in the background: nohup maplib/lab/chain.sh <map> > /dev/null 2>&1 &
# build/chain.txt shows how far it is; its last line is "built", "NOT BUILT", "passed" or "NOT PASSED".
# While it runs do not touch <map>/build (no draft, no generator, no swapped models): the test takes pictures of what lies there.
. "$(dirname "$0")/env.sh"; M=$1; B="$ROOT/$M/build"; mkdir -p "$B"; C="$B/chain.txt"; : > "$C"
"$LAB/clock.sh" "$M" building
THREADS="${THREADS:-4}" GAZE="${GAZE:-90000}" timeout 900 "$ROOT/maplib/makebig.sh" "$M" full >> "$C" 2>&1 || { echo "NOT BUILT" >> "$C"; exit 1; }
echo built >> "$C"; "$LAB/clock.sh" "$M" testing
if "$LAB/test.sh" "$M" full >> "$C" 2>&1; then echo passed >> "$C"; else echo "NOT PASSED" >> "$C"; exit 1; fi
