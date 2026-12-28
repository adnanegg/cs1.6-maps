"""Models that are open on a side one can see: python3 maplib/lab/hollow.py <map> [its build folder]
Looks at every thing that stands free from all around at the height of a player's eyes and counts the places where the first thing in the line of sight is the back of a face, which the engine does not draw: there you look through it."""
import json, re, sys, pathlib
import numpy as np
LAB = pathlib.Path(__file__).resolve().parent
name = sys.argv[1]
B = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else LAB.parents[1] / name / "build"
z = np.load(B / "placed.npz")
exec((LAB / "props.py").read_text().split("\ndef samples")[0].split("\nB = pathlib")[1].split("\n", 1)[1])                                  # its reading of the visible blocks: around(), inside()
z = z_
what = json.loads(str(z["what"]))
N = 30


def look(T, a, up):
    """share of the sight lines that hit T whose first hit is a face seen from behind"""
    d = -np.array((np.cos(a) * np.cos(up), np.sin(a) * np.cos(up), np.sin(up)))
    r = np.array((-np.sin(a), np.cos(a), 0))
    u = np.cross(r, d)
    X, Y, Z = T @ r, T @ -u, T @ d
    gx, gy = np.meshgrid(np.linspace(X.min(), X.max(), N + 2)[1:-1] + .013, np.linspace(Y.min(), Y.max(), N + 2)[1:-1] + .017)
    best, back = np.full(gx.shape, 1e9), np.zeros(gx.shape, bool)
    area = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    for x, y, zz, s in zip(X, Y, Z, area):
        if abs(s) < 1e-3:
            continue
        i = (gx >= x.min()) & (gx <= x.max()) & (gy >= y.min()) & (gy <= y.max())
        if not i.any():
            continue
        p, q = gx[i], gy[i]
        l1 = ((x[1] - p) * (y[2] - q) - (x[2] - p) * (y[1] - q)) / s
        l2 = ((x[2] - p) * (y[0] - q) - (x[0] - p) * (y[2] - q)) / s
        l3 = 1 - l1 - l2
        h = np.where((l1 >= 0) & (l2 >= 0) & (l3 >= 0), l1 * zz[0] + l2 * zz[1] + l3 * zz[2], 1e9)
        # a face drawn on both sides: its front wins
        new = (h < best[i] - .05) | ((h < best[i] + .05) & back[i] & (s * SIGN > 0))
        b, k = best[i], back[i]
        b[new], k[new] = h[new], s * SIGN < 0
        best[i], back[i] = b, k
    hit = best < 1e8
    return back[hit].mean() if hit.sum() > 25 else 0


SIGN = 1
if __name__ == "__main__":
    k = [n for n in ("crate", "barrel", "keg", "table", "jars1", "stool") if f"m_{n}" in z.files]
    if np.mean([look(z[f"m_{n}"], 1, .3) for n in k] or [0]) > .5:
        SIGN = -1
    seen = {}
    for n, x, y, h, yaw in what:
        seen.setdefault(n, []).append((round(x), round(y), round(h)))
    out = []
    for n, l in seen.items():
        T = z[f"m_{n}"].astype(float)
        if len(T) and not n.startswith(("eaves", "crenel", "cornice", "win_", "shop_", "tree", "palm")) and np.ptp(T.reshape(-1, 3), axis=0).max() < 700:
            c0, h0 = (T.reshape(-1, 3).min(0) + T.reshape(-1, 3).max(0)) / 2, np.ptp(T.reshape(-1, 3)[:, :2], axis=0).max() / 2

            def free(a, up):
                """is there a place to stand and look at one of them from here?"""
                for n_, x, y, h, yaw in [q for q in what if q[0] == n][:6]:
                    w_ = a + np.radians(yaw)
                    m = np.array((x, y, h)) + (*(np.array(((np.cos(np.radians(yaw)), -np.sin(np.radians(yaw))), (np.sin(np.radians(yaw)), np.cos(np.radians(yaw))))) @ c0[:2]), c0[2])
                    P = np.array([m + np.array((np.cos(w_), np.sin(w_), np.tan(up))) * d for d in range(5, int(h0) + 64, 6)])
                    if inside(around(P.min(0) - 1, P.max(0) + 1), P, -.5).sum() == 0:
                        return True
                return False
            r = [(float(look(T, a, up)), round(np.degrees(a)) % 360, round(np.degrees(up))) for a in np.arange(8) * np.pi / 4 + .1 for up in (.12, .5) if free(a, up)] or [(0, 0, 0)]
            m = max(r)
            if m[0] > .12:
                out.append((m, n, l, sum(q[0] > .12 for q in r)))
    for (v, a, up), n, l, c in sorted(out, key=lambda q: -q[0][0]):
        print(f"{name}: {n} x{len(l)}: {v:.0%} seen through from {a} degrees, {up} above; {c} of 16 sides; at {l[:2]}")
