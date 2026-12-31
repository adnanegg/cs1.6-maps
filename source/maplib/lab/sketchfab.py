"""Fetch free models from Sketchfab into assets/sk_<name>/ (then A.thing("sk_<name>", triangles, units) works like any scan).
sketchfab.py find "<words>" [cc0|by]        list downloadable models
sketchfab.py get <name>=<uid> ...           download, one after the other (the site allows about 15 in a row, then wait some minutes)
sketchfab.py fetch [map]                    everything in outside.txt that is not in assets/ yet, sound clips too (for a fresh machine)
sketchfab.py credits <map>                  lines for CREDITS.md of the models that <map>/generate.py and maplib use
Downloading needs an account token for api.sketchfab.com, given by the environment (never write it into a file). Only CC0 and CC BY are taken."""
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
API = "https://api.sketchfab.com/v3/"


def ask(url, wait=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "map-build"}), timeout=wait).read()


def find(words, licence="by"):
    q = urllib.parse.urlencode(dict(type="models", q=words, downloadable="true", license=licence, count=24, max_face_count=60000))
    for m in json.loads(ask(API + "search?" + q))["results"]:
        text = (m["name"] + " " + (m.get("description") or "") + " " + " ".join(t["name"] for t in m["tags"])).lower()
        print(m["uid"], m["faceCount"], m["user"]["username"], "|", m["name"], "| says it is AI made" if re.search(r"\b(ai|meshy|tripo|generated)\b", text) else "")


def get(name, uid):
    d = ROOT / "assets" / f"sk_{name}"
    if (d / "info.json").exists():
        return "have it"
    i = json.loads(ask(API + "models/" + uid))
    if i["license"]["label"] not in ("CC Attribution", "CC0 Public Domain"):
        return "licence does not fit: " + i["license"]["label"]
    z = zipfile.ZipFile(io.BytesIO(ask(json.loads(ask(API + f"models/{uid}/download"))["gltf"]["url"], 90)))
    if any(m.startswith("/") or ".." in m for m in z.namelist()):
        return "strange paths in the archive"
    d.mkdir(parents=True)
    z.extractall(d)
    (d / "info.json").write_text(json.dumps(dict(name=i["name"], author=i["user"]["displayName"], url=i["viewerUrl"], license=i["license"]["label"])))
    return f"{i['name']} by {i['user']['displayName']}, {i['license']['label']}"


def fetch(which=""):
    for line in (Path(__file__).parent / "outside.txt").read_text().splitlines():
        if line.startswith("#") or which and not {which, "maplib"} & set(line.split()[2].split(",")):
            continue
        n, uid, _ = line.split()
        wav = ROOT / "assets/sound" / f"{n}.wav"
        if uid == "ESC-50":
            if not wav.exists():
                wav.parent.mkdir(parents=True, exist_ok=True)
                wav.write_bytes(ask(f"https://raw.githubusercontent.com/karolpiczak/ESC-50/master/audio/{n}.wav"))
                print(n, "sound")
        elif not (ROOT / "assets" / n / "info.json").exists():
            print(n, "->", get(n[3:], uid))
            time.sleep(3)


def credits(which):
    text = "".join(p.read_text() for p in [*(ROOT / "maplib").glob("*.py"), *(ROOT / which).glob("*.py")])
    for n in sorted(set(re.findall(r"sk_\w+", text))):
        f = ROOT / "assets" / n / "info.json"
        if f.exists():
            i = json.loads(f.read_text())
            print(f"- \"{i['name']}\" by {i['author']}, {i['license']}, {i['url']} (simplified)")


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:]
    if cmd == "get":
        for a in rest:
            print(a, "->", get(*a.split("=")))
            time.sleep(3)
    else:
        {"find": find, "credits": credits, "fetch": fetch}[cmd](*rest)
