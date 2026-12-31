#!/usr/bin/env bash
# clock.sh <map> <stage>: from now on this stage runs (planning, building, testing, publishing, done). "done" prints the minutes per stage since the last "planning".
. "$(dirname "$0")/env.sh"; F="$OUT/clock_$1.txt"; echo "$(date +%s) $2" >> "$F"
[ "$2" != done ] || awk '$2=="planning"{split("",s); p=0} p{s[k]+=($1-p)/60} {p=$1; k=$2} END{for(i in s) printf "%s %.1f min\n", i, s[i]}' "$F"
