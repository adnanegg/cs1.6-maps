#!/usr/bin/env bash
# publish.sh <map> <pictures.jpg>: copies a packed and tested map into ../cstrike and makes release/out/<map>.zip. Changes no text files and pushes nothing.
set -euo pipefail; . "$(dirname "$0")/env.sh"; M=$1; cd "$ROOT"
[ "$(cat "$M/build/tested" 2>/dev/null)" = "0 $(md5sum < "$M/build/$M.bsp" | cut -c1-32)" ] || { echo "$M: this build has not passed lab/test.sh"; exit 1; }
for d in models sound; do [ -d "release/$M/$d/${M:?}" ] && rm -rf "../cstrike/$d/${M:?}"; done          # no old models left behind
for d in maps models sound gfx; do [ -d "release/$M/$d" ] && cp -r "release/$M/$d" ../cstrike/; done
mkdir -p release/out; cp "$2" "release/out/${M}_pictures.jpg"
python3 -c "import shutil, sys; shutil.make_archive('release/out/' + sys.argv[1], 'zip', 'release/' + sys.argv[1])" "$M"
ls -la release/out/"$M"*
