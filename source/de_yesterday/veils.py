"""veils.py: what one sees through each time door is a picture of the place behind it, taken in the engine: the exit in the other time, blurred, golden for 1920, green-grey for today.
Run from source/ after a draft build, then build again: python3 de_yesterday/veils.py [door ...]"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
doors = json.loads((HERE / "build" / "meta.json").read_text())["timedoors"]
shots = [(f"{n}_{e}{side}", x, (y0, y1)[e] + d * 30, z + 60, 0, yaw) for n, x, y0, y1, z, _ in doors for e in (0, 1) for side, d, yaw in (("n", 1, 90), ("s", -1, 270)) if not sys.argv[1:] or n in sys.argv[1:]]
(HERE / "veils").mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as t:
    subprocess.run([str(ROOT / "maplib/lab/shots.sh"), HERE.name, "/dev/null", *[" ".join(map(str, map(round, s[1:]))) for s in shots]], env={**os.environ, "KEEP": t}, check=True)
    for i, (name, *_) in enumerate(shots):
        im = Image.open(Path(t) / f"{i:03d}.png").convert("RGB")
        W, H = im.size
        w = W * .5
        h = w * 112 / 96
        k = min(1, H * .98 / h)
        im = im.crop([round(v) for v in ((W - w * k) / 2, H * .5 - h * k * .5, (W + w * k) / 2, H * .5 + h * k * .5)]).resize((256, 256), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
        a = np.array(im).astype(float)
        g = a.mean(2, keepdims=True)
        g = 40 + (g - np.percentile(g, 2)) / max(1, np.percentile(g, 98) - np.percentile(g, 2)) * 175
        past = "_0" in name
        a = a * .35 + g * .65 * ((1.22, 1.0, .68) if past else (.86, 1.04, .92))
        y, x = np.mgrid[-1:1:256j, -1:1:256j]
        glow = np.clip((np.maximum(abs(x), abs(y)) - .62) / .38, 0, 1)[..., None] ** 1.6
        a = a * (1 - glow * .75) + np.array((255, 214, 140.) if past else (178, 222, 200.)) * glow * .75
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((128, 128), Image.LANCZOS).save(HERE / "veils" / f"{name}.png")
print(len(shots), "veils")
