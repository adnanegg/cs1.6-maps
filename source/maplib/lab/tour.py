"""Pictures of the whole map, and of every thing props.py complains about: python3 maplib/lab/tour.py <map> <folder> [rooms|flags|changed|seen]
 rooms: standing places that together see everything one can walk on (from the bots' .nav file), four looks from each: rooms_00.jpg ...  one row = one place, its position is written on it
 changed: like rooms, but only the places that see something that is new, moved or gone since "seen"; seen: remember this state, after all pictures were looked at
 flags: a close look at every entry of build/props.json that <map>/looked.txt does not explain yet: flags_00.jpg ...
Look at all of them. A flag that is right goes into looked.txt ("kind name x y z why"), and only after its picture was seen; a flag that is wrong is a fault of the map."""
import fnmatch, json, math, os, pathlib, subprocess, sys, tempfile
import numpy as np
from world import Bsp, explained, floor, same
LAB = pathlib.Path(__file__).resolve().parent
ROOT = LAB.parents[1]


def places(bsp, F, far=750):
    E = F + (0, 0, 64)
    ok = np.flatnonzero(~bsp.solid(F + (0, 0, 40), True) & ~bsp.solid(E))
    F, E = F[ok], E[ok]
    rng = np.random.default_rng(1)
    todo, out = np.ones(len(F), bool), []
    while todo.any():
        best = None
        rest = np.flatnonzero(todo)
        for v in rng.choice(rest, min(14, len(rest)), replace=False):
            near = rest[np.linalg.norm(E[rest] - E[v], axis=1) < far]
            sees = near[bsp.clear(E[v], F[near] + (0, 0, 40), 16)]
            if best is None or len(sees) > len(best[1]):
                best = v, sees
        todo[best[1]] = False
        todo[best[0]] = False
        if len(best[1]) >= 5:
            out.append(E[best[0]])
    return out


def shoot(name, views, folder, stem, across, tall, size):
    from PIL import Image, ImageDraw
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([str(LAB / "shots.sh"), name, "/dev/null", *[" ".join(f"{q:.1f}" for q in v[0]) for v in views]], env={**os.environ, "KEEP": f"{tmp}/k", "FPS": "1000", "SETTLE": "5", "SIZE": f"-width {size[0]} -height {size[1]}", "LIM": "150"}, stdout=subprocess.DEVNULL, check=True)
        lost = 0
        for s in range(0, len(views), across * tall):
            part = views[s:s + across * tall]
            im = Image.new("RGB", (across * size[0], -(-len(part) // across) * size[1]))
            for i, (_, text) in enumerate(part):
                p = pathlib.Path(tmp) / "k" / f"{s + i:03d}.png"
                if not p.exists():
                    lost += 1
                    continue
                g = Image.open(p).convert("RGB").resize((size[0] - 3, size[1] - 3))
                d = ImageDraw.Draw(g)
                d.rectangle((0, 0, 6.2 * len(text) + 4, 12), fill="black")
                d.text((2, 0), text, fill="yellow")
                im.paste(g, (i % across * size[0], i // across * size[1]))
            im.save(folder / f"{stem}_{s // (across * tall):02d}.jpg", quality=80)
    print(f"{name}: {len(views)} {stem} pictures, {lost} lost, in {-(-len(views) // (across * tall))} sheets")


def open_flags(name):
    known = explained(name)
    return [q for q in json.loads((ROOT / name / "build" / "props.json").read_text()) if not any(k == q[0] and fnmatch.fnmatchcase(q[2], n) and same(p, q[3], 6) for k, n, p in known)]


def state(name):
    """every block and every thing of the map with its box"""
    import re
    out = {}
    for b in re.findall(r"\{\n((?:\( [^\n]*\n)+)\}", (ROOT / name / "build" / f"{name}.map").read_text()):
        P = np.array(re.findall(r"\( (\S+) (\S+) (\S+) \)", b), float)
        out[str(hash_(b))] = [*P.min(0), *P.max(0)]
    p = ROOT / name / "build" / "placed.npz"
    if p.exists():
        z = np.load(p)
        size = {}
        for k, x, y, zz, yaw in json.loads(str(z["what"])):
            if k not in size:
                m = z[f"m_{k}"]
                size[k] = float(np.abs(m).max()), hash_(m.round(1).tobytes())
            r = min(size[k][0], 400)
            out[f"{k} {x} {y} {zz} {yaw} {size[k][1]}"] = [x - r, y - r, zz - r, x + r, y + r, zz + r]
    return out


def hash_(b):
    import hashlib
    return hashlib.md5(b if isinstance(b, bytes) else b.encode()).hexdigest()[:12]


def main():
    name, folder, what = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "rooms flags"
    folder.mkdir(parents=True, exist_ok=True)
    B = ROOT / name / "build"
    bsp = Bsp(B / f"{name}.bsp")
    if what == "seen":
        (B / "seen.json").write_text(json.dumps(state(name)))
        return
    if "rooms" in what or "changed" in what:
        V = places(bsp, floor(B / f"{name}.nav"))
        if "changed" in what and (B / "seen.json").exists():
            old, new = json.loads((B / "seen.json").read_text()), state(name)
            C = np.array([v for k, v in [*old.items(), *new.items()] if (k in old) != (k in new)], float).reshape(-1, 6)
            near = lambda v: len(C) and (np.linalg.norm(np.maximum(np.maximum(C[:, :3] - v, v - C[:, 3:]), 0), axis=1) < 450).any()  # noqa: E731
            V, all_ = [v for v in V if near(v)], len(V)
            print(f"{name}: {len(C)} blocks and things changed, seen from {len(V)} of {all_} places")
            if not V:
                return
        shoot(name, [((*v, 4, yaw), f"{v[0]:.0f} {v[1]:.0f} {v[2] - 64:.0f} yaw {yaw}") for v in V for yaw in (0, 90, 180, 270)], folder, "rooms", 4, 8, (400, 250))
    if "flags" in what:
        z = np.load(B / "placed.npz")
        views, blind = [], []
        most = {}
        for kind, val, k, (x, y, zz, yaw), other in open_flags(name):
            most[kind, k] = most.get((kind, k), 0) + 1
            if most[kind, k] > int(os.environ.get("EACH", 999)):        # EACH=4: no more than four of a kind, for a first look
                continue
            T = z[f"m_{k}"].reshape(-1, 3)
            c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
            T = T @ np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))) + (x, y, zz)
            lo, hi = T.min(0), T.max(0)
            mid, r = (lo + hi) / 2, max(60, np.linalg.norm(hi - lo) / 2)
            goal = np.array([mid, (*mid[:2], lo[2] + 2), (*mid[:2], hi[2] - 2)])
            best = None
            for far in (1.7, 1.2, 2.4):
                for up in (.35, 0, .8, -.3):
                    for a in range(0, 360, 30):
                        e = mid + r * far * np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), up))
                        if bsp.solid(e)[0]:
                            continue
                        n = int(bsp.clear(e, goal, 6).sum())
                        if n and (best is None or n > best[0]):
                            best = n, e
                if best and best[0] == 3:
                    break
            if best is None:
                blind.append(f"{kind} {k} {x} {y} {zz}")
                continue
            d = mid - best[1]
            views.append(((*best[1], -math.degrees(math.atan2(d[2], math.hypot(*d[:2]))), math.degrees(math.atan2(d[1], d[0]))), f"{kind} {val} {k} {x} {y} {zz}"))
        if views:
            shoot(name, views, folder, "flags", 5, 8, (320, 200))
        print(f"{name}: {len(views) + len(blind)} flags without an explanation in looked.txt, {len(blind)} of them cannot be seen from anywhere:", "; ".join(blind[:6]))


if __name__ == "__main__":
    main()
