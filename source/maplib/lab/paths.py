"""paths.py <map>: tries the plain walks of <map>/walks.py on the compiled map without the engine, in seconds. Says where a path is blocked and by which model stands next to it.
Walks with climbing, swimming or lifts are left to walks.py. A walk that passes here can still fail there (steps, doors), one that fails here fails there too."""
import importlib.util
import json
import math
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "maplib"))
from bspcheck import Bsp  # noqa: E402

M = sys.argv[1]
b = Bsp(next((ROOT / M / "build").glob("*.bsp")))
sp = importlib.util.spec_from_file_location("walks", ROOT / M / "walks.py")
W = importlib.util.module_from_spec(sp)
sp.loader.exec_module(W)
ok = lambda x, y, z: b.contents((x, y, z + 36.5), 1) != -2  # noqa: E731   z = feet
P = json.loads((ROOT / M / "build" / "weights.json").read_text())[1]
bad = n = 0
UNIT = getattr(W, "UNIT", 1)
for name, (x, y, z), steps, goal in W.TESTS:
    if any(s[0] not in ("go", "wait") for s in steps):
        continue
    n += 1
    x, y = (x - W.MID[0]) * UNIT, (y - W.MID[1]) * UNIT
    z = next((z + k for k in range(0, 20) if ok(x, y, z + k)), None)
    hit = "the start" if z is None else None
    tight = (99, 0, 0, 0)
    for s in steps:
        if hit or s[0] != "go":
            continue
        d, (dx, dy) = 0, (math.cos(math.radians(s[1])), math.sin(math.radians(s[1])))
        while d < s[2] * 215 - 22 and not hit:
            for side in (0, 8, -8, 16, -16):                                       # a player slides along what he meets at a slant
                X, Y = x + dx * 4 - dy * side * .5, y + dy * 4 + dx * side * .5
                up = next((k for k in range(0, 19, 2) if ok(X, Y, z + k)), None)
                if up is not None:
                    break
            else:
                hit = f"{s[1]} degrees"
                break
            x, y, z = X, Y, z + up
            wide = 0
            for sgn in (1, -1):                                                        # how far the middle of the player can shift to each side
                for k in range(3, 25, 3):
                    if not any(ok(x - dy * k * sgn, y + dx * k * sgn, z + h) for h in (0, 8, 16)):
                        break
                    wide += 3
            if wide < 13 and wide < tight[0]:
                tight = (wide, x, y, z)
            for _ in range(260):
                if not ok(x, y, z - 1):
                    break
                z -= 1
            d += 4
    if tight[0] < 13 and not hit:
        x, y, z = tight[1:]
        near = sorted((math.dist((x, y), (u, v)), m) for m, u, v in P)[:3]
        print(f"narrow: {name}: {tight[0]} units of play at plan {x / UNIT + W.MID[0]:.0f} {y / UNIT + W.MID[1]:.0f} height {z:.0f}; near:", ", ".join(f"{m} {d:.0f}" for d, m in near))
    if hit:
        bad += 1
        near = sorted((math.dist((x, y), (u, v)), m) for m, u, v in P)[:4]
        print(f"blocked: {name}: {hit} at world {x:.0f} {y:.0f} {z or 0:.0f}, plan {x / UNIT + W.MID[0]:.0f} {y / UNIT + W.MID[1]:.0f}; near:", ", ".join(f"{m} {d:.0f}" for d, m in near))
print(f"{n - bad} of {n} walks are free")
