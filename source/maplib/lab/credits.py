"""credits.py <map> <sk_name,...> [sound clip, ...]: writes <map>/credits.txt from the licence notes that lab/sketchfab.py keeps next to every scan."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLIPS = {"1-17808": "Foc.WAV (http://www.freesound.org/people/Everard/sounds/17808/) by Everard",
         "4-223127": "general birdsong.wav (http://www.freesound.org/people/keweldog/sounds/223127/) by keweldog", "4-187769": "binaural-birds-06-05-2013.flac (http://www.freesound.org/people/dwareing/sounds/187769/) by dwareing",
         "4-182795": "bird chirps4.wav (http://www.freesound.org/people/keweldog/sounds/182795/) by keweldog", "3-181132": "bird chirps.wav (http://www.freesound.org/people/keweldog/sounds/181132/) by keweldog",
         "3-136451": "Train passing by in the desert. Close recording. (California, USA) (http://www.freesound.org/people/felix.blume/sounds/136451/) by felix.blume",
         "4-212604": "Water droplets (http://www.freesound.org/people/l3ardoc/sounds/212604/) by l3ardoc"}
name, scans, clips = sys.argv[1], [s for s in sys.argv[2].split(",") if s], sys.argv[3:]
out = [f"{name}: work by others", ""]
if scans:
    out.append("Models, CC Attribution 4.0 (https://creativecommons.org/licenses/by/4.0/) unless noted, simplified and recoloured:")
    old = [line for f in sorted(ROOT.glob("de_*/credits.txt")) for line in f.read_text().splitlines() if line.startswith('- "')]
    for s in scans:
        t = (ROOT / "assets" / s / "license.txt").read_text()
        get = lambda k: re.search(rf"\* {k}:\s*(.+)", t)[1].strip()  # noqa: E731
        out.append(f'- "{get("title")}" by {re.sub(r" [(]https.*", "", get("author"))}, {get("license type").split(" (")[0]}, {get("source")} (simplified)')
    out.append("")
out += ["Textures, crates, furniture and sky: Poly Haven (https://polyhaven.com), CC0.", ""]
if clips:
    out += ["Sounds: clips marked CC0 in ESC-50 by K. J. Piczak (https://github.com/karolpiczak/ESC-50), made from:"] + [f"- {CLIPS[c]} [CC0]" for c in clips]
(ROOT / name / "credits.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
