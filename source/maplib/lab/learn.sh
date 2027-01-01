#!/usr/bin/env bash
# learn.sh <map> <port>: let the bots learn the map; prints where the .nav file is
. "$(dirname "$0")/env.sh"; M=$1; G="$ENG/srv"; mkdir -p "$G/cstrike/maps"; cp -r "$ROOT/release/$M/." "$G/cstrike/"; N="$G/cstrike/maps/$M.nav"; rm -f "$N"; sed -i 's/"target" "tideclock"/"target" "tideclocx"/' "$G/cstrike/maps/$M.bsp"; python3 "$LAB/eras.py" veils "$G/cstrike/maps/$M.bsp"; cd "$G"          # bots learn a tidal map at low water: its clock does not start (same file size)
LD_LIBRARY_PATH=. timeout -k 3 1500 ./xash -dedicated -game cstrike -console -dev 1 -port "$2" +sv_lan 1 +maxplayers 14 +map "$M" > /dev/null 2>&1 < /dev/null & X=$!
while kill -0 $X 2>/dev/null; do sleep 3; [ -s "$N" ] && { sleep 3; kill $X; break; }; done; wait $X 2>/dev/null
python3 "$LAB/eras.py" links "$G/cstrike/maps/$M.bsp" "$N"      # time doors: join the two towns in the bots' map
ls -la "$N"
