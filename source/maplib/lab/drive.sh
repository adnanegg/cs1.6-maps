#!/usr/bin/env bash
# drive.sh <map> <out.jpg> <script>: steer a real player through the map. Every line of the script is a console line; besides the engine's own
# (+forward, -forward, +jump, +duck, screenshot) there are: body x y z pitch yaw (stand there, z = feet), look pitch yaw, cam x y z pitch yaw,
# AUTO="name:seconds ..." sets off entities by a clock (what a player would shoot at).
# BSP=file: another build of the same map (lab/hightide.py). where <tag> (prints the feet position), pause <frames of 1/60 s of game time, whatever the speed of the machine: host_framerate>, snap (a picture). Prints all "where" lines.
. "$(dirname "$0")/env.sh"; M=$1; O=$(readlink -f "$2"); Q=$(readlink -f "$3"); B="$ROOT/$M/build"; D="$OUT/drive_$$"; cp -r "$ENG/cli" "$D"; v="$D/valve"; mkdir -p "$v/maps" "$v/models" "$v/gfx/env"
if [ -n "${AUTO:-}" ]; then python3 "$ROOT/maplib/lab/autofire.py" "${BSP:-$B/$M.bsp}" "$v/maps/$M.bsp" $AUTO; else cp "${BSP:-$B/$M.bsp}" "$v/maps/$M.bsp"; fi; cp -r "$B/models/." "$v/models/"; cp "$B"/gfx/env/* "$v/gfx/env/" 2>/dev/null
{ echo "cl_showfps 0; hud_draw 0; crosshair 0; r_drawviewmodel 0; con_notifytime 0; sv_cheats 1; r_shadows 0; fps_max ${FPS:-60}; host_framerate 0.0166667; sv_maxspeed 250; cl_forwardspeed 250"; for ((i=0; i<60; i++)); do echo wait; done; n=0
  while read -r l; do case "$l" in ""|"#"*) ;; pause*) for ((i=0; i<${l#pause }; i++)); do echo wait; done ;; snap) printf 'screenshot s_%03d.png\nwait\nwait\n' $n; n=$((n+1)) ;; *) echo "$l"; echo wait ;; esac; done < "$Q"; echo quit; } > "$v/shot.cfg"
cd "$D"; LD_LIBRARY_PATH=. SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 XASH3D_BASEDIR=$PWD timeout -k 2 "${LIM:-60}" xvfb-run -a -s "-screen 0 1280x800x24" ./xash3d -nosound -windowed ${SIZE:--width 800 -height 500} -ref gl -dev 2 -noerrorbox -console +map "$M" +exec shot.cfg > shot.log 2>&1
grep -a "WHERE" shot.log || tail -5 shot.log
python3 - "$D" "$O" <<'P'
import glob, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + "/valve/**/s_*.png", recursive=True))
im = Image.new("RGB", (1206, 252 * max(1, (len(F) + 2) // 3)))
for i, f in enumerate(F):
    g = Image.open(f).convert("RGB").resize((400, 250))
    ImageDraw.Draw(g).text((5, 5), f[-7:-4], fill="yellow")
    im.paste(g, (i % 3 * 403, i // 3 * 252))
im.save(sys.argv[2], quality=85)
P
rm -rf "$D"
