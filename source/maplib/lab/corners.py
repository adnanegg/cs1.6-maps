"""corners.py [map ...]: how many razor-edged corners between streets a map has, and what Town.blunt() would do about them, and which rooms stick out of their house into a street (their inner wallpaper then shows outside). Runs only the plan of the generator, some seconds per map."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
names = sys.argv[1:] or sorted(p.parent.name for p in ROOT.glob("de_*/generate.py") if "w.carve_town()" in p.read_text())
for n in names:
    d = ROOT / n
    code = (d / "generate.py").read_text()
    code = re.sub(r"^w\.blunt\(.*$", "", code[:code.index("w.carve_town()")], flags=re.M) + """
w.blunt(square=26)
def shapely_box(i):
    r = i.minimum_rotated_rectangle
    c = list(r.exterior.coords) if r.geom_type == "Polygon" and not r.is_empty else []
    return min(math.dist(c[0], c[1]), math.dist(c[1], c[2])) if c else 0
for a in w.areas2:
    for b in w.areas2:
        if not a.open and b.open and b.rank and b.rank != .45 and a.wall and a.z0 < b.z1 and b.z0 < a.z1:
            i = a.poly.intersection(b.poly)
            h = shapely_box(i)
            if a.rank >= b.rank and a.rank <= 1 and h > 26 and i.area > 1500 and (a.poly.bounds[2] - a.poly.bounds[0]) > 150 and (a.poly.bounds[3] - a.poly.bounds[1]) > 150:
                print("STICKS OUT", a.name, "into", b.name, "by", round(h), "at", [round(v) for v in i.centroid.coords[0]])
"""
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "generate.py"
        f.write_text(code)
        for q in d.iterdir():                                                    # what the generator reads beside itself, but not its build folder
            if q.name not in ("generate.py", "build", "__pycache__"):
                (Path(t) / q.name).symlink_to(q)
        r = subprocess.run([sys.executable, "generate.py"], cwd=t, capture_output=True, text=True, env={**__import__("os").environ, "PYTHONPATH": str(ROOT / "maplib")})
    print(f"{n:13}", next((x for x in r.stdout.splitlines() if x.startswith("corners")), (r.stderr.strip().splitlines() or ["?"])[-1])[:330])
    for x in r.stdout.splitlines():
        if x.startswith("STICKS"):
            print("   ", x)
