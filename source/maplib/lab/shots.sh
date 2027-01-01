#!/usr/bin/env bash
# shots.sh <map> <out.jpg> "x y z pitch yaw" ...: real engine pictures, split over 3 engines. ENTS=0 hides models, BSP=file tests another compile, MODELS=folder with other models.
. "$(dirname "$0")/env.sh"; M=$1; O=$(readlink -f "$2"); shift 2; V=("$@"); B="$ROOT/$M/build"; W="$OUT/shots_$$"; mkdir -p "$W"
for c in 0 1 2; do
    P=(); for ((k=c; k<${#V[@]}; k+=3)); do P+=("${V[$k]}"); done; [ ${#P[@]} -gt 0 ] || continue
    ( D="$W/$c"; cp -r "$ENG/cli" "$D"; v="$D/valve"; wads "$v"; mkdir -p "$v/maps" "$v/models" "$v/gfx/env" "$v/sound"
      cp "${BSP:-$B/$M.bsp}" "$v/maps/$M.bsp"; [ -d "${MODELS:-$B/models}" ] && cp -r "${MODELS:-$B/models}/." "$v/models/"; [ -d "$B/gfx/env" ] && cp "$B"/gfx/env/* "$v/gfx/env/"
      cd "$D"; { echo "cl_showfps 0; hud_draw 0; crosshair 0; r_drawviewmodel 0; con_notifytime 0; sv_cheats 1; r_shadows 0; r_drawentities ${ENTS:-1}; fps_max ${FPS:-60}"
        w() { for ((i=0; i<$1; i++)); do echo wait; done; }; w 60; n=0
        for q in "${P[@]}"; do echo "cam $q"; w ${SETTLE:-14}; echo "screenshot s_$n.png"; w 3; n=$((n+1)); done; w 10; echo quit; } > valve/shot.cfg
      LD_LIBRARY_PATH=. SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 XASH3D_BASEDIR=$PWD timeout -k 2 "${LIM:-90}" xvfb-run -a -s "-screen 0 1280x800x24" \
        ./xash3d -nosound -windowed ${SIZE:--width 1024 -height 640} -ref gl -dev 2 -noerrorbox -console +map "$M" +exec shot.cfg > shot.log 2>&1 || tail -5 shot.log
      for ((n=0; n<${#P[@]}; n++)); do f=$(find valve -name "s_$n.png" | head -1); [ -n "$f" ] && mv "$f" "$W/$(printf %03d $((n*3+c))).png"; done ) &
done; wait
[ -n "${KEEP:-}" ] && { mkdir -p "$KEEP"; cp "$W"/*.png "$KEEP/"; }
[ "$O" = /dev/null ] || python3 - "$W" "$O" <<'P'
import glob, sys
from PIL import Image, ImageDraw
F = sorted(glob.glob(sys.argv[1] + "/*.png"))
im = Image.new("RGB", (1610, 502 * max(1, (len(F) + 1) // 2)))
for i, f in enumerate(F):
    g = Image.open(f).convert("RGB").resize((800, 500))
    ImageDraw.Draw(g).text((5, 5), f[-7:-4], fill="yellow")
    im.paste(g, (i % 2 * 805, i // 2 * 502))
im.save(sys.argv[2], quality=85)
print(len(F), "pictures")
P
rm -rf "$W"
