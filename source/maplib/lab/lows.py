"""lows.py <map> <out.png> name…: outline of light models (red) beside the full ones (grey), from the side and from the front. Run inside the map's folder after generate."""
import sys
import numpy as np
from PIL import Image, ImageDraw


def sheet(w, names, out, n=230):
    im = Image.new("RGB", (n * 4 + 10, (n + 14) * len(names)), "white")
    d = ImageDraw.Draw(im)
    for r, k in enumerate(names):
        full, low = w.shapes[k], w.middle[k]
        lo, hi = full.bounds()
        s = max(np.subtract(hi, lo))
        for c, (m, axis) in enumerate(((full, 1), (low, 1), (full, 0), (low, 0))):
            a, b = (0, 2) if axis == 1 else (1, 2)
            tri = []
            for strips in m.strips.values():
                for q in strips:
                    for i in range(len(q) - 2):
                        P = np.array([v[0] for v in q[i:i + 3]])
                        tri.append((P[:, axis].mean() * (1 if axis == 1 else -1), P))
            for _, P in sorted(tri, key=lambda t: -t[0]):
                nn = np.cross(P[1] - P[0], P[2] - P[0])
                g = int(90 + 140 * abs(nn[2]) / (np.linalg.norm(nn) + 1e-9))
                d.polygon([(c * n + 6 + (p[a] - lo[a]) / s * (n - 14), r * (n + 14) + n - 4 - (p[b] - lo[2]) / s * (n - 14)) for p in P], fill=(g, g, g) if c % 2 == 0 else (220, g // 2, g // 2))
        d.text((4, r * (n + 14)), f"{k} {full.count()} -> {low.count()}", fill="black")
    im.save(out)
