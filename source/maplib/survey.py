"""survey.py <map> ...: free ground between the streets, to know where a hand-drawn building fits. Prints cells."""
import json
import sys
import numpy as np

for name in sys.argv[1:]:
    meta = json.load(open(f"{name}/build/meta.json"))
    ox, oy = meta["off"]
    Z = [((a + ox) / 80, (b + oy) / 80, (c + ox) / 80, (d + oy) / 80, e, f) for a, b, c, d, e, f in meta["zones"]]
    lx, ly = min(q[0] for q in Z), min(q[1] for q in Z)
    n, m = int((max(q[2] for q in Z) - lx) * 2) + 1, int((max(q[3] for q in Z) - ly) * 2) + 1
    used = np.zeros((n, m), int)
    for a, b, c, d, e, f in Z:
        if e < 250 and f > -20:
            used[int(np.floor((a - lx) * 2 + .01)):int(np.ceil((c - lx) * 2 - .01)), int(np.floor((b - ly) * 2 + .01)):int(np.ceil((d - ly) * 2 - .01))] = 1
    print("==", name)
    for _ in range(9):
        best = (0,)
        h = np.zeros(m, int)
        for i in range(n):                                    # largest empty rectangle
            h = np.where(used[i] == 0, h + 1, 0)
            stack = []
            for j in range(m + 1):
                cur = h[j] if j < m else 0
                start = j
                while stack and stack[-1][1] >= cur:
                    s, k = stack.pop()
                    if min(k, j - s) >= 10 and k * (j - s) > best[0]:
                        best = (k * (j - s), i - k + 1, s, i + 1, j)
                    start = s
                stack.append((start, cur))
        if best[0] < 150:
            break
        _, a, b, c, d = best
        used[a:c, b:d] = 1
        r = (a / 2 + lx, b / 2 + ly, c / 2 + lx, d / 2 + ly)
        near = []
        for q in Z:
            if q[4] not in (0, 208, -176) and q[4] % 16:
                continue
            for side, gap, lo, hi in (("W", abs(q[2] - r[0]), max(q[1], r[1]), min(q[3], r[3])), ("E", abs(q[0] - r[2]), max(q[1], r[1]), min(q[3], r[3])), ("S", abs(q[3] - r[1]), max(q[0], r[0]), min(q[2], r[2])), ("N", abs(q[1] - r[3]), max(q[0], r[0]), min(q[2], r[2]))):
                if gap < .6 and hi - lo > 1.4:
                    near.append(f"{side} {lo:g}-{hi:g} z{q[4]:g}" + ("" if q[5] - q[4] > 250 else " low"))
        print(f"  {r[0]:g},{r[1]:g} to {r[2]:g},{r[3]:g} ({r[2] - r[0]:g} x {r[3] - r[1]:g}): " + "; ".join(near))
