"""floordiff.py <old.bsp> <new.bsp>: where the floor of the world stands at another height than before, in patches of 16 units: what a change of the plan did that nobody meant.
+ floor where there was a wall (a cut corner), - wall where there was a floor, > higher, < lower."""
import sys
from pathlib import Path
import numpy as np
from scipy import ndimage
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bspcheck import Bsp  # noqa: E402


def heights(f):
    """Highest world face that looks up below the sky, for a grid of 16 units."""
    b, H = Bsp(Path(f)), np.full((512, 512), -9999.)
    m = b.models[0]
    for i in range(m[14], m[14] + m[15]):
        q, n = b.polys[i], np.array(b.planes[b.faces[i][0]][:3]) * (-1 if b.faces[i][1] else 1)
        if n[2] < .7 or b.textures[b.texinfo[b.faces[i][4]][8]][0].lower().startswith("sky"):
            continue
        lo, hi = np.ceil((q.min(0)[:2] + 4088) / 16).astype(int), np.floor((q.max(0)[:2] + 4088) / 16).astype(int)
        if (hi < lo).any():
            continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1), indexing="ij")
        x, y = X * 16 - 4088, Y * 16 - 4088
        s = [(c[0] - a[0]) * (y - a[1]) - (c[1] - a[1]) * (x - a[0]) for a, c in zip(q, np.roll(q, -1, 0))]
        ok = np.all([v <= .01 for v in s], 0) | np.all([v >= -.01 for v in s], 0)
        z = q[0][2] - (n[0] * (x - q[0][0]) + n[1] * (y - q[0][1])) / n[2]
        H[X[ok], Y[ok]] = np.maximum(H[X[ok], Y[ok]], z[ok])
    return H


a, b = map(heights, sys.argv[1:3])
for sign, M in (("+", (a < -9000) & (b > -9000)), ("-", (a > -9000) & (b < -9000)), (">", (a > -9000) & (b > a + 4)), ("<", (b > -9000) & (a > b + 4))):
    L, n = ndimage.label(M, np.ones((3, 3)))
    for k in sorted(range(1, n + 1), key=lambda k: -(L == k).sum())[:25]:
        I = np.argwhere(L == k)
        if len(I) >= 3:
            c = I.mean(0) * 16 - 4088
            i = tuple(I[len(I) // 2])
            print(sign, f"{len(I):4} patches at {c[0]:.0f} {c[1]:.0f}, {a[i]:.0f} -> {b[i]:.0f}")
