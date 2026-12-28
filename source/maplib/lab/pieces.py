"""pieces.py <out.jpg> <module> 'name(args)' ...: a contact sheet of pieces of maplib/<module>.py, with their triangle counts. Append @yaw,pitch to a piece to turn it."""
import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import assets as A  # noqa: E402

mod = import_module(sys.argv[2])
L, W = sys.argv[3:], 6
im = Image.new("RGB", (W * 300, (len(L) + W - 1) // W * 260), (140, 165, 200))
d = ImageDraw.Draw(im)
for i, t in enumerate(L):
    code, _, view = t.partition("@")
    yaw, pitch = map(float, (view or "65,10").split(","))
    m = eval(code, vars(mod))
    v, n = [], 0
    for k, s in m.strips.items():
        P, N, U, I = [], [], [], []
        for st in s:
            for j in range(len(st) - 2):
                f = [st[j], st[j + 1], st[j + 2]]
                f = f if j % 2 == 0 else [f[1], f[0], f[2]]
                b = len(P)
                P += [c[0] for c in f]
                N += [c[1] for c in f]
                U += [c[2:4] for c in f]
                I.append((b, b + 1, b + 2))
                n += 1
        v.append((np.array(P), np.array(N), np.array(U), np.array(I), m.skins[k], ""))
    s = A.shot(v, (290, 240), yaw, pitch, over=2)[0]
    x, y = i % W * 300, i // W * 260
    im.paste(s, (x, y), s)
    d.text((x + 4, y + 244), f"{code[:38]} {n}", fill="black")
im.save(sys.argv[1], quality=90)
