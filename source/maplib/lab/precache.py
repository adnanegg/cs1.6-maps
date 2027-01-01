"""precache.py [map ...]: how many of the 512 places for models a map takes. The original game stops at 512 ("... failed to precache because the item count is over the 512 limit") and crashes while loading;
Xash allows more, so no other test sees it. Loads the released map (or, with "build" as the first word, release/<map>) in the test server and reads the list out of its memory: world, brush models, every
different .mdl and .spr, and what the game itself loads. Fails above SAFE: the original game library, plugins and other player models may take some places more than ours."""
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

LIMIT, SAFE, QPATH = 512, 460, 64
ROOT = Path(__file__).resolve().parents[2]
SRV = Path(os.environ.get("ENGINE", ROOT / "tools/engine")) / "srv"


def table(pid, name):
    """The server's list: entries of 64 bytes, the first used one is the map, the next *1."""
    head = f"maps/{name}.bsp".encode()
    best = []
    with open(f"/proc/{pid}/maps") as f, open(f"/proc/{pid}/mem", "rb", 0) as mem:
        for line in f:
            m = re.match(r"([0-9a-f]+)-([0-9a-f]+) rw", line)
            if not m:
                continue
            a, b = (int(x, 16) for x in m.groups())
            try:
                mem.seek(a)
                d = mem.read(b - a)
            except (OSError, ValueError):
                continue
            for h in re.finditer(re.escape(head) + rb"\0", d):
                out, i = [], h.start()
                while i + QPATH <= len(d) and d[i]:
                    out.append(d[i:i + QPATH].split(b"\0")[0].decode("latin1"))
                    i += QPATH
                if len(out) > len(best) and out[1:2] == ["*1"]:
                    best = out
    return best


def load(name, port):
    p = subprocess.Popen(["./xash", "-dedicated", "-game", "cstrike", "-port", str(port), "+sv_lan", "1", "+maxplayers", "14", "+map", name], cwd=SRV, env={**os.environ, "LD_LIBRARY_PATH": "."},
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        last = 0
        for _ in range(40):                                                       # until the list is there and has stopped growing
            time.sleep(1)
            t = table(p.pid, name)
            if t and len(t) == last:
                return t
            last = len(t)
        return []
    finally:
        p.send_signal(signal.SIGKILL)
        p.wait()


if __name__ == "__main__":
    names, bad = sys.argv[1:], 0
    built = names[:1] == ["build"]
    names = names[built:] or sorted(p.stem for p in (ROOT.parent / "cstrike/maps").glob("*.bsp"))
    for i, n in enumerate(names):
        src = ROOT / "release" / n if built else ROOT.parent / "cstrike"
        (SRV / "cstrike/maps").mkdir(parents=True, exist_ok=True)
        shutil.copy(src / "maps" / f"{n}.bsp", SRV / "cstrike/maps")
        if (src / "models" / n).is_dir():
            shutil.copytree(src / "models" / n, SRV / "cstrike/models" / n, dirs_exist_ok=True)
        t = load(n, 27500 + os.getpid() % 300 + i)
        brush = sum(x[0] == "*" for x in t)
        own = [x for x in t if f"/{n}/" in x]
        ok = 0 < len(t) <= SAFE
        bad += not ok
        print(f"{n}: {len(t) + 1} of {LIMIT} model places taken (world and brushes {brush + 1}, own models {len(own)}, the game {len(t) - brush - len(own)}){'' if ok else f'  TOO MANY, at most {SAFE}' if t else '  COULD NOT BE READ'}", flush=True)
    sys.exit(bool(bad))
