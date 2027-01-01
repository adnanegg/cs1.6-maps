"""inview.py <map> x y z yaw: which models are drawn in this view and what each costs, the heaviest first (lab/drawn.py does the same for the blocks)."""
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
v, sys.argv = [float(x) for x in sys.argv[2:6]], sys.argv[:2]
src = (here / "cost.py").read_text()
exec(src[:src.index("meta = json")])
p = np.array(v[:3])
s = pvs(p)  # noqa: F821
r = sorted(((E[j][1], [str(x)[:60] for x in E[j]]) for j in view([j for j, e in enumerate(E) if e[3] in s], p, v[3])), key=lambda t: -t[0])  # noqa: F821
print(sum(t[0] for t in r), "triangles in", len(r), "models")
for t in r[:26]:
    print(*t)
