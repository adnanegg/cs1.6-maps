#!/usr/bin/env bash
# lod.sh <map>: level of detail and culling again, from the compile that draft.sh kept
. "$(dirname "$0")/env.sh"; cd "$ROOT/$1/build" || exit 1; cp raw.keep "$1.bsp"; GAZE=${GAZE:-30000} python3 "$ROOT/maplib/lod.py" .
