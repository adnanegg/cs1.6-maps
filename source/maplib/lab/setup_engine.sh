#!/usr/bin/env bash
# setup_engine.sh: build the open source test engines into tools/engine (see README.md). Safe to run again.
set -euo pipefail; . "$(dirname "$0")/env.sh"; J="${JOBS:-3}"; S="$ENG/src"; mkdir -p "$S"
apt-get update -q > "$ENG/apt.log" 2>&1 || true
apt-get install -y -q gcc-multilib g++-multilib cmake xvfb libsdl2-dev libfreetype-dev libopus-dev libvorbis-dev libogg-dev libgl-dev unzip >> "$ENG/apt.log" 2>&1
get() { [ -d "$S/$1" ] || { git init -q "$S/$1"; git -C "$S/$1" fetch -q --depth 1 "https://github.com/$2" "$3"; git -C "$S/$1" checkout -q FETCH_HEAD; [ -z "${4:-}" ] || git -C "$S/$1" apply "$4"; git -C "$S/$1" submodule update -q --init --recursive --depth 1 "${@:5}"; }; }
get xash FWGS/xash3d-fwgs 2ff75a9b7d9e5afc5c7f9593fc3ca6f89c6d4df4
get regame rehlds/ReGameDLL_CS 856e0d2361cf1f07bc004ad1c7f9aa3871030d33 "$LAB/regamedll.patch"
get hlsdk FWGS/hlsdk-portable 7e48ed44f9283457b1e5521bd50338bc441aa412 "$LAB/hlsdk.patch"
[ -d "$S/xash64" ] || cp -r "$S/xash" "$S/xash64"
echo "server"; (cd "$S/xash"; python3 waf configure -T release -d; python3 waf build -j$J; python3 waf install --destdir="$ENG/srv") > "$ENG/server.log" 2>&1
(cd "$S/regame"; cmake -B build -DCMAKE_BUILD_TYPE=Release; cmake --build build -j$J) > "$ENG/regame.log" 2>&1
echo "client"; (cd "$S/xash64"; python3 waf configure -T release -8 --enable-bundled-deps; python3 waf build -j$J; python3 waf install --destdir="$ENG/cli") > "$ENG/client.log" 2>&1
(cd "$S/hlsdk"; python3 waf configure -T release -8; python3 waf build -j$J; python3 waf install --destdir="$ENG/cli") > "$ENG/hlsdk.log" 2>&1
C="$ENG/srv/cstrike"; mkdir -p "$C/dlls" "$ENG"/{srv,cli}/valve/gfx "$ENG/cli/valve/maps" "$ENG/cli/valve/sound"
cp "$S"/regame/dist/* "$C/"; cp "$S/regame/build/regamedll/cs.so" "$C/dlls/"; (cd "$C"; unzip -oqj "$S/regame/regamedll/extra/zBot/bot_profiles.zip" '*.db')
printf 'game "Counter-Strike"\ngamedir "cstrike"\ntype "multiplayer_only"\nmpentity "info_player_start"\ngamedll "dlls\\cs.dll"\ngamedll_linux "dlls/cs.so"\nfallback_dir "valve"\n' | tee "$C/liblist.gam" > "$ENG/srv/valve/liblist.gam"
sed -i '/^bot_join_after_player/d' "$C/game.cfg"
BOTS='bot_join_after_player 0\nbot_join_delay 0\nbot_quota_mode normal\nbot_chatter off\nbot_quota 10\nmp_autoteambalance 0\nmp_limitteams 0\nmp_freezetime 1\nmp_startmoney 16000\nmp_logdetail 3\nmp_logmessages 1\n'
printf "$BOTS"'log on\n' > "$C/server.cfg"
for f in game.cfg game_init.cfg; do printf "\nbot_enable 1\n$BOTS"'bot_quicksave 1\nsys_timescale 3\nmp_roundtime 3\nmp_c4timer 40\nmp_timelimit 0\nmp_maxrounds 0\nbot_difficulty 2\nbot_debug 0\n' >> "$C/$f"; done
printf 'game "Half-Life"\nstartmap "c0a0"\ntype "singleplayer_only"\ngamedll "dlls/hl.dll"\ngamedll_linux "dlls/hl.so"\n' > "$ENG/cli/valve/liblist.gam"
for v in "$ENG"/{srv,cli}/valve; do cp "$C/delta.lst" "$v/"
    python3 -c "import sys; v=sys.argv[1]; open(v+'/gfx/palette.lmp','wb').write(bytes(c for i in range(256) for c in (i,i,i))); [open(v+'/gfx/'+n,'wb').write(bytes(16384)) for n in ('conchars','conchars.lmp')]" "$v"; done
echo stuffcmds > "$ENG/cli/valve/valve.rc"; cp "$ENG/cli/valve/valve.rc" "$ENG/cli/valve/autoexec.cfg"
ls "$ENG/cli" "$ENG/srv"; echo "ready"
