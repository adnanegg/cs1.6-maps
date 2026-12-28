#!/usr/bin/env bash
# play.sh <map> <seconds> <port>: ten bots play (3x speed). Copies the map from release/ first.
. "$(dirname "$0")/env.sh"; M=$1; G="$ENG/srv"; mkdir -p "$G/play" "$G/cstrike/maps"
cp -r "$ROOT/release/$M/." "$G/cstrike/"; cd "$G"
LD_LIBRARY_PATH=. timeout -k 3 "$2" ./xash -dedicated -game cstrike -console -dev 1 -port "$3" +sv_lan 1 +maxplayers 14 +map "$M" 2>&1 < /dev/null | sed 's/\x1b\[[0-9;]*m//g' > "play/$M.log"
L="play/$M.log"; echo "kills $(grep -c 'killed "' "$L")"; grep -oE 'triggered "[A-Za-z_]+"' "$L" | sort | uniq -c | sort -rn | head -12
grep -iE "error|could not|missing|overflow|not precached|no free" "$L" | grep -vE "Could not load model (models/[a-z_0-9]*.mdl|sprites)|models/(v_|w_|p_|player|shield)|sprites/|Unknown command" | sort | uniq -c | sort -rn | head
