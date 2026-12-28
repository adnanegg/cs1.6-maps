"""weigh.py <map> [x y radius]: which pieces make a map heavy. Lists every kind of model with its triangles near / from 850 units / very far, how often it stands (within the radius around x y) and the sum.
Needs a fresh `generate.py` run (it writes build/weights.json)."""
import json
import math
import sys
from pathlib import Path
M = Path(__file__).resolve().parents[2] / sys.argv[1] / "build" / "weights.json"
kinds, stand = json.loads(M.read_text())
x, y, r = ([float(v) for v in sys.argv[2:5]] + [0, 0, 1e9])[:3] if len(sys.argv) > 4 else (0, 0, 1e9)
n = {}
for k, a, b in stand:
    n[k] = n.get(k, 0) + (math.hypot(a - x, b - y) < r)
print(f"{'piece':22}{'near':>6}{'mid':>6}{'far':>6}{'times':>6}{'sum':>8}")
for k in sorted((k for k in n if n[k]), key=lambda k: -n[k] * kinds[k][0])[:32]:
    print(f"{k:22}{kinds[k][0]:6}{kinds[k][1]:6}{kinds[k][2]:6}{n[k]:6}{n[k] * kinds[k][0]:8}")
