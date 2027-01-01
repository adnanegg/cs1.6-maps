#!/usr/bin/env bash
# test.sh <map> [full]: every test of a built map, one line each; about a minute. publish.sh takes only a map whose last test passed and that was not built again since.
# Bots learn and play again only when something changed that a player can touch, or with "full". Flags of props.py need a word in <map>/looked.txt after a look at their picture (lab/tour.py).
set -uo pipefail; . "$(dirname "$0")/env.sh"; M=$1; B="$ROOT/$M/build"; cd "$ROOT"; BAD=0; T0=$(date +%s)
say() { printf '%-9s %s\n' "$1" "$2"; }
KEY=$(python3 - "$B/$M.bsp" <<'P'
import hashlib, re, struct, sys
b = open(sys.argv[1], "rb").read()
l = lambda i: b[(q := struct.unpack_from("<2i", b, 4 + 8 * i))[0]:sum(q)]
ents = "".join(sorted(e for e in re.findall(r"\{[^}]*\}", l(0).decode("latin1")) if re.search(r"func_|info_|trigger_|armoury|hostage", e)))
print(hashlib.md5(l(1) + l(9) + l(14) + ents.encode()).hexdigest())
P
)
if [ "${2:-}" = full ] || [ "$KEY" != "$(cat "$B/bots.key" 2>/dev/null)" ]; then
    P=$((27100 + RANDOM % 800)); maplib/pack.sh "$M" "$B" > "$B/test_bots.txt" 2>&1; maplib/lab/learn.sh "$M" $P >> "$B/test_bots.txt" 2>&1
    if [ -s "$ENG/srv/cstrike/maps/$M.nav" ]; then
        cp "$ENG/srv/cstrike/maps/$M.nav" "$B/"; maplib/pack.sh "$M" "$B" >> "$B/test_bots.txt" 2>&1; maplib/lab/play.sh "$M" 110 $P > "$B/test_play.txt" 2>&1
        if grep -q Round_End "$B/test_play.txt"; then echo "$KEY" > "$B/bots.key"; fi
    fi
    [ "$KEY" = "$(cat "$B/bots.key" 2>/dev/null)" ] && say bots "$(head -1 "$B/test_play.txt"), $(grep -oE '[0-9]+ triggered "Round_End"' "$B/test_play.txt" | grep -oE '^[0-9]+') rounds" || { say bots "FAILED, see build/test_bots.txt and test_play.txt"; BAD=1; }
else
    say bots "nothing changed that a player can touch: $(head -1 "$B/test_play.txt" 2>/dev/null) last time"
fi
L=$(python3 maplib/lab/precache.py build "$M" 2>&1 | tail -1); say models "${L#*: }"; case "$L" in *"TOO MANY"*|*"COULD NOT"*|"") BAD=1 ;; *"model places taken"*) ;; *) BAD=1 ;; esac      # the original game crashes above 512
python3 maplib/lab/walks.py "$M" > "$B/test_walks.txt" 2>&1; say walks "$(tail -1 "$B/test_walks.txt")"; grep -q ", 0 did not arrive" "$B/test_walks.txt" || { grep FAIL "$B/test_walks.txt" | cut -c1-150; BAD=1; }
python3 maplib/lab/descend.py "$M" > "$B/test_ladders.txt" 2>&1; L=$(tail -1 "$B/test_ladders.txt"); say ladders "${L#*: }"; case "$L" in *" ladders, 0 that"*) ;; *) BAD=1 ;; esac
if [ -f "$B/placed.npz" ]; then
    python3 maplib/lab/props.py "$M" > "$B/test_props.txt" 2>&1; F=$(cd maplib/lab && python3 -c "import sys, tour; print(len(tour.open_flags(sys.argv[1])))" "$M"); say things "$F flags that nobody has looked at"; [ "$F" = 0 ] || BAD=1
else say things "this map keeps no list of its things"; fi
for c in unseen:drawn holes:holes sunk:floors; do                                     # things one cannot see but bump into; gaps in the walls; floors a player sinks into. A right one goes into looked.txt after a look at its picture
    python3 "maplib/lab/${c%:*}.py" "$M" > "$B/test_${c%:*}.txt" 2>&1; R=$?; L=$(tail -1 "$B/test_${c%:*}.txt"); say "${c#*:}" "${L#*: }"
    [ $R = 0 ] || { BAD=1; grep -v "^$M" "$B/test_${c%:*}.txt" | head -5; }
done
python3 maplib/lab/phantom.py "$M" 24 > "$B/test_phantom.txt" 2>&1 && say clear "no invisible blocks left by the compiler" || { say clear "INVISIBLE BLOCKS (cure: lab/clip.sh $M)"; cat "$B/test_phantom.txt"; BAD=1; }
say play "$(python3 maplib/lab/flow.py "$M" 2>/dev/null | sed -n "s/^remarks: //p")"      # timing and sight lines: advice, never a reason to fail
echo "$BAD $(md5sum < "$B/$M.bsp" | cut -c1-32)" > "$B/tested"
[ $BAD = 0 ] && echo "$M passed in $(($(date +%s) - T0)) s" || { echo "$M FAILED in $(($(date +%s) - T0)) s"; exit 1; }
