"""setspots.py <map> <file>: puts the lines that heavy.py printed for a map into testing/real_game/spots.csv, in place of its old ones."""
import sys
from pathlib import Path

p = Path(__file__).resolve().parents[3] / "testing/real_game/spots.csv"
m, new = sys.argv[1] + ",", [t.split()[0] for t in Path(sys.argv[2]).read_text().splitlines() if t.startswith(sys.argv[1] + ",")]
if len(new) < 7:
    sys.exit(f"only {len(new)} lines for {sys.argv[1]}, nothing changed")
L = p.read_text().splitlines()
i = next((k for k, t in enumerate(L) if t.startswith(m)), len(L))
L = [t for t in L if not t.startswith(m)]
L[i:i] = new
p.write_text("\n".join(L) + "\n")
print(len(new), "views of", sys.argv[1])
