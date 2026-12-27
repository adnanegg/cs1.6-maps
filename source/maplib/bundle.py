#!/usr/bin/env python3
"""List and bundle the released maps.

bundle.py            rewrite release/all_maps_list.txt, one name per line (pack.sh runs this)
bundle.py <name> [maps]  also put these maps, or every de_ map, into release/<name>/ and <name>.zip,
                     with its own <name>_list.txt
"""
import os
import shutil
import sys
import zipfile
from pathlib import Path

RELEASE = Path(__file__).resolve().parent.parent / "release"


def released():
    return sorted(d.name for d in RELEASE.iterdir() if (d / "maps" / f"{d.name}.bsp").is_file())


def bundle(name, maps):
    out, files = RELEASE / name, {f"{name}_list.txt": "".join(f"{n}\n" for n in maps).encode()}
    for n in maps:
        for f in sorted((RELEASE / n).rglob("*")):
            if f.is_file():
                k = f.relative_to(RELEASE / n).as_posix()
                assert k not in files, f"two maps bring {k}"
                files[k] = f.read_bytes()
    if out.exists():
        strange = {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()} - set(files)
        if strange:
            sys.exit(f"{out} holds files that no map brings, nothing changed: {sorted(strange)}")
        shutil.rmtree(out)
    for k, data in files.items():
        (out / k).parent.mkdir(parents=True, exist_ok=True)
        (out / k).write_bytes(data)
    tmp = RELEASE / f"{name}.zip.tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for k in sorted(files):
            z.write(out / k, f"{name}/{k}")
    with zipfile.ZipFile(tmp) as z:
        assert {i: z.read(i) for i in z.namelist()} == {f"{name}/{k}": v for k, v in files.items()}
    os.replace(tmp, RELEASE / f"{name}.zip")
    print(f"{name}: {len(maps)} maps, {len(files)} files, zip verified")


if __name__ == "__main__":
    names = released()
    (RELEASE / "all_maps_list.txt").write_text("".join(f"{n}\n" for n in names))
    if len(sys.argv) > 1:
        bundle(sys.argv[1], sys.argv[2:] or [n for n in names if n.startswith("de_")])
