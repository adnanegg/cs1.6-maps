"""Checks that work on any compiled map from this workshop."""
import math
import struct
from collections import Counter
import numpy as np

STANDARD = {"classname", "targetname", "origin", "spawnflags"}


def vec(e, key="origin"):
    return [float(v) for v in e.get(key, "0 0 0").split()]


class Checker:
    def __init__(self, bsp, build, name):
        self.b, self.build, self.name, self.fail = bsp, build, name, []
        self.named = {}
        for e in bsp.ents:
            if "targetname" in e:
                self.named.setdefault(e["targetname"], []).append(e)

    def need(self, ok, msg):
        if not ok:
            self.fail.append(msg)

    def report(self):
        print("FAILED:\n  " + "\n  ".join(self.fail) if self.fail else "all checks passed")
        return bool(self.fail)

    # ------------------------------------------------------------ walking
    @staticmethod
    def close(graph, shut):
        """Remove the floor inside doors that start shut, given as (x0, y0, x1, y1) boxes."""
        def blocked(n):
            return any(q[0] <= n[0] <= q[2] and q[1] <= n[1] <= q[3] for q in shut)
        return {n: [e for e in out if not blocked(e[0])] for n, out in graph.items() if not blocked(n)} if shut else graph

    def routes(self, starts, places, budget=None, launch_pads=(), shut=()):
        b = self.b
        for cls in ("info_player_deathmatch", "info_player_start"):
            for e in b.of(cls):
                self.need(b.contents(vec(e), 1) == -1, f"{cls} stuck at {e['origin']}")
        lo, hi = b.models[0][:3], b.models[0][3:6]
        graph = self.graph = self.close(b.routes(lo, hi), shut)

        def node(p):
            return min(graph, key=lambda n: abs(n[0] - p[0]) + abs(n[1] - p[1]) + 2 * abs(n[2] - p[2]))
        starts = {k: node(p) for k, p in starts.items()}
        seen = {k: b.times(graph, v) for k, v in starts.items()}
        self.seen = seen
        print(f"{'seconds from spawn':20}" + "".join(f"{k:>7}" for k in starts))
        for name, p in places.items():
            n = node(p)
            t = [seen[k].get(n) for k in starts]
            print(f"{name:20}" + "".join(f"{v:7.1f}" if v is not None else "   none" for v in t),
                  "" if abs(n[2] - p[2]) < 24 else f"  nearest floor {n}")
            self.need(None not in t, f"unreachable: {name}")
        # Allow long falls here: they hurt, but the player is not stuck.
        first = next(iter(starts))
        back = b.times(b.reverse(self.close(b.routes(lo, hi, max_drop=600), shut)), starts[first])
        traps = [n for n in seen[first] if n not in back]
        # Launch pads throw the player out, which the walk graph does not know.
        traps = [n for n in traps if not any(abs(n[0] - x) < 60 and abs(n[1] - y) < 60 for x, y in launch_pads)]
        self.need(not traps, f"{len(traps)} spots with no way out: "
                  f"{Counter((n[0] // 128 * 128, n[1] // 128 * 128, n[2]) for n in traps).most_common(8)}")
        # The use key finds buttons within 64 units of the middle of the player.
        for e in b.of("func_button"):
            if int(e.get("spawnflags", 0)) & 256 or int(e.get("health", 0)):     # touched or shot, not pressed
                continue
            blo, bhi = b.bounds(e)
            d, n = min((sum(max(blo[k] - q, 0, q - bhi[k]) ** 2 for k, q in enumerate((n[0], n[1], n[2] + 36))) ** 0.5, n) for n in seen[first])
            print(f"  button for {e['target']:10} reach {d:3.0f} of 64")
            self.need(d <= 56, f"button for {e['target']} is out of reach")
        spots = list(seen[first])[::25]
        load = sorted((b.drawn((n[0], n[1], n[2] + 60)), n) for n in spots)
        print(f"polygons drawn: typical {load[len(load) // 2][0]}, 90% of spots under {load[len(load) * 9 // 10][0]}, worst {load[-1]}")
        if budget:
            self.need(load[-1][0] <= budget, f"worst view is over the budget of {budget} polygons")
        styled = sum(any(s not in (0, 255) for s in f[5:9]) for f in b.faces)
        self.need(not styled, f"{styled} faces have flickering light")
        return seen

    # ------------------------------------------------------------ sight
    def sight(self, a="T", b="CT", spacing=80, longest=2000):
        """When and where the two teams can first see each other, and the longest open line."""
        def spots(team):
            cell = {}
            for n, t in self.seen[team].items():
                if n[2] + 60 < getattr(self, "water", -9999):     # under water nobody is seen from outside
                    continue
                k = (n[0] // spacing, n[1] // spacing, n[2] // 64)
                if t < cell.get(k, (1e9,))[0]:
                    cell[k] = (t, n[0], n[1], n[2] + 60)
            return np.array(sorted(cell.values()))
        p, q = spots(a), spots(b)
        when = np.maximum(p[:, 0][:, None], q[:, 0][None])
        order = np.argsort(when, axis=None)
        for k in range(0, len(order), 20000):
            i, j = np.unravel_index(order[k:k + 20000], when.shape)
            hit = np.flatnonzero(self.b.sees(p[i, 1:], q[j, 1:]))
            if len(hit):
                h = hit[0]
                first = when[i[h], j[h]]
                print(f"first contact after {first:.1f} s: {a} at {p[i[h], 1:].astype(int)}, {b} at {q[j[h], 1:].astype(int)}")
                break
        i, j = np.triu_indices(len(p), 1)
        dist = np.linalg.norm(p[i, 1:] - p[j, 1:], axis=1)
        order = np.argsort(-dist)
        for k in range(0, len(order), 20000):
            o = order[k:k + 20000]
            hit = np.flatnonzero(self.b.sees(p[i[o], 1:], p[j[o], 1:]))
            hit = hit[self.b.sees(p[i[o[hit]], 1:], p[j[o[hit]], 1:], step=3)] if len(hit) else hit    # the coarse steps jump over thin walls
            if len(hit):
                o = o[hit[0]]
                print(f"longest sight line {dist[o]:.0f}: {p[i[o], 1:].astype(int)} to {p[j[o], 1:].astype(int)}")
                self.need(dist[o] <= longest, "a sight line is too long")
                break
        return first

    # ------------------------------------------------------------ machines
    def cycle(self, e):
        """(seconds until the door is home again, distance)."""
        if e["classname"] == "func_door_rotating":
            dist = float(e["distance"])
        else:
            lo, hi = self.b.bounds(e)
            pitch, y = vec(e, "angles")[:2]
            axis = 2 if y in (-1, -2) or abs(pitch) == 90 else 0 if abs(math.cos(math.radians(y))) > 0.5 else 1
            dist = hi[axis] - lo[axis] - 2 - float(e.get("lip", 0))
        return 2 * dist / float(e["speed"]) + float(e.get("wait", 0)), dist

    def links(self):
        b, named = self.b, self.named

        def steps(mm):
            return [(k.split("#")[0], float(v)) for k, v in mm.items() if k not in STANDARD]
        for e in b.ents:
            if e["classname"] == "multi_manager":
                for name, _ in steps(e):
                    self.need(name in named, f"{e['targetname']} fires missing {name}")
            elif "target" in e:
                self.need(e["target"] in named, f"{e['classname']} targets missing {e['target']}")
        for mm in b.of("multi_manager"):
            fired, end = {}, 0
            for name, t in steps(mm):
                fired.setdefault(name, []).append(t)
            for name, ts in fired.items():
                ts.sort()
                end = max(end, ts[-1])
                for e in named.get(name, []):
                    c = e["classname"]
                    if c == "func_door" and len(ts) == 1 and float(e.get("wait", 0)) < 0:
                        continue        # opens for the rest of the round
                    if c in ("trigger_hurt", "trigger_push", "func_wall_toggle"):
                        self.need(len(ts) % 2 == 0, f"{name} is left switched on")
                        self.need(int(e["spawnflags"]) & (1 if c == "func_wall_toggle" else 2), f"{name} starts on")
                    if c.startswith("func_door"):
                        cycle, _ = self.cycle(e)
                        if int(e.get("spawnflags", 0)) & 32 and float(e.get("wait", 0)) < 0:          # goes and comes back by turns (maplib/tide.py): it only has to arrive
                            cycle = (cycle + 1) / 2
                        self.need(all(q - p >= cycle - 0.05 for p, q in zip(ts, ts[1:])), f"{name} fired while moving, cycle {cycle:.2f}")
                        end = max(end, ts[-1] + cycle)
            users = [e for e in b.ents if e.get("target") == mm["targetname"] or e["classname"] == "path_corner" and e.get("message") == mm["targetname"]]
            if mm["targetname"].startswith("wild"):         # two timetables that start each other all the time
                continue
            self.need(users, f"nothing starts {mm['targetname']}")
            for e in users:
                self.need((e["classname"] == "trigger_auto" or float(e["wait"]) >= end - 0.05 or float(e["wait"]) == -1), f"{mm['targetname']} can restart too early: wait {e.get("wait")}, needs {end:.1f}")
            print(f"  {mm['targetname']:10} {len(users)} starter(s), runs {end:4.1f} s")

    def places(self):
        b = self.b
        for e in b.of("trigger_teleport"):
            for d in self.named.get(e["target"], []):
                p = vec(d)
                self.need(b.contents((p[0], p[1], p[2] + 37), 1) == -1, f"teleport exit blocked: {d['targetname']}")
        for e in b.of("armoury_entity") + b.of("ambient_generic"):
            self.need(b.leaves[b.leaf(vec(e))][0] == -1, f"{e['classname']} inside a wall at {e['origin']}")
        spawns = [vec(e) for c in ("info_player_start", "info_player_deathmatch") for e in b.of(c)]
        for e in b.ents:
            if e.get("target", "").startswith("wild") or e["classname"] == "trigger_gravity":          # gravity only sets what a player weighs
                continue
            if e["classname"].startswith(("func_door", "trigger_", "func_train", "func_break")) and e.get("model", "")[:1] == "*":
                lo, hi = b.bounds(e)
                near = [s for s in spawns if not e["classname"].startswith("trigger_") or b.contents(s, 1, int(e["model"][1:])) == -2]      # a trigger may have gaps
                self.need(not any(all(s[k] + r > lo[k] and s[k] - r < hi[k] for k, r in ((0, 16), (1, 16), (2, 36))) for s in near),
                          f"a spawn touches {e['classname']} {e.get('targetname', '')}")

    def sounds(self):
        res = (self.build / f"{self.name}.res").read_text().split()
        for e in self.b.of("ambient_generic"):
            path = self.build / "sound" / e["message"]
            self.need(path.exists() and f"sound/{e['message']}" in res, f"missing sound {path.name}")
            if path.exists():
                d = path.read_bytes()
                fmt = struct.unpack_from("<HHIIHH", d, 20)
                self.need(fmt[0] == 1 and fmt[1] == 1 and struct.unpack_from("<I", d, 4)[0] == len(d) - 8, f"bad wav {path.name}")
                self.need((b"cue " in d[:80]) == (not int(e["spawnflags"]) & 32), f"loop flag mismatch: {path.name}")
        print(f"  {len(self.b.of('ambient_generic'))} sound entities, {len(res)} files")

    def push_at(self, pos):
        total = [0.0, 0.0, 0.0]
        for e in self.b.of("trigger_push"):
            if int(e.get("spawnflags", 0)) & 2:
                continue
            lo, hi = self.b.bounds(e)
            if all(pos[k] + s > lo[k] and pos[k] - s < hi[k] for k, s in ((0, 16), (1, 16), (2, 36))):
                p, y = (math.radians(v) for v in vec(e, "angles")[:2])
                for k, d in enumerate((math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), -math.sin(p))):
                    total[k] += d * float(e["speed"])
        return total

    def launcher(self, x, y, feet, spread, land):
        """Fly players by the game's rule: upward push adds speed * frametime every frame."""
        ends, tops = [], []
        for fps in (40, 60, 100):
            for dx, dy in ((0, 0), (-spread, 0), (spread, 0), (0, -spread), (0, spread)):
                pos, vel, last, top, dt = [x + dx, y + dy, feet + 36.0], [0.0] * 3, [0.0] * 3, 0, 1 / fps
                for _ in range(6 * fps):
                    base = self.push_at(pos)
                    if not any(base[:2]) and any(last[:2]):
                        vel[0] += last[0]
                        vel[1] += last[1]
                    last = base
                    vel[2] += (base[2] - 800) * dt
                    landed = False
                    for k in range(3):
                        move = (vel[k] + (base[k] if k < 2 else 0)) * dt
                        new = list(pos)
                        new[k] += move
                        if self.b.contents(new, 1) == -2:
                            landed |= k == 2 and move < 0
                            vel[k] = 0
                        else:
                            pos = new
                    top = max(top, pos[2] - 36)
                    if landed:
                        break
                ends.append(tuple(round(v) for v in (pos[0], pos[1], pos[2] - 36)))
                tops.append(top)
        good = sum(land(e) for e in ends)
        self.need(good == len(ends), f"launcher misses: {ends}")
        print(f"  launcher: {good}/{len(ends)} flights land, peak {min(tops):.0f}-{max(tops):.0f}, e.g. {ends[0]}")
