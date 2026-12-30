# shared by the lab scripts
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; ROOT="$(dirname "$(dirname "$LAB")")"
ENG="${ENGINE:-$ROOT/tools/engine}"; T="$ROOT/tools/SDHLT/tools"; OUT="${LAB_OUT:-$ROOT/tools/lab_out}"
export PYTHONPATH="$ROOT/maplib" PYTHONDONTWRITEBYTECODE=1; mkdir -p "$OUT"
export LP_NUM_THREADS="${LP_NUM_THREADS:-1}"          # one core per engine: several run side by side
wads() { for f in "$ENG"/wads/*.wad; do [ -f "$f" ] && ln -sf "$f" "$1/"; done; return 0; }          # wads <valve folder>: the owner's original textures, if they are here
