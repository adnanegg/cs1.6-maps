# shared by the lab scripts
LAB="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; ROOT="$(dirname "$(dirname "$LAB")")"
ENG="${ENGINE:-$ROOT/tools/engine}"; T="$ROOT/tools/SDHLT/tools"; OUT="${LAB_OUT:-$ROOT/tools/lab_out}"
export PYTHONPATH="$ROOT/maplib" PYTHONDONTWRITEBYTECODE=1; mkdir -p "$OUT"
