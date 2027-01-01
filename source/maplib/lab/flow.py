"""flow.py <map or file.bsp> ...: how a map plays, in numbers: when the teams reach the sites, where they first meet, how many ways lead into a site, how far one sees.
Needs the .nav file beside the .bsp (maps of this repository: build/). A map outside the usual range of the maps everybody knows gets a remark; the range is in GOOD, where it comes from in ONBOARDING.md."""
import heapq, re, struct, sys
from pathlib import Path
import numpy as np
from world import ROOT, Bsp, areas

SPEED = 250.0
GOOD = {"lead": 5, "fronts": 6, "line": 2700}                             # least seconds the defenders have at a site before the attackers; most places where the teams meet; longest usual line of sight


def ents(path):
    b = path.read_bytes()
    L = [struct.unpack_from("<2i", b, 4 + 8 * i) for i in range(15)]
    out = [dict(re.findall(r'"([^"]*)" "([^"]*)"', x)) for x in re.findall(r"\{[^}]*\}", b[L[0][0]:sum(L[0])].decode("latin1"))]
    for e in out:
        if e.get("model", "").startswith("*"):
            q = np.array(struct.unpack_from("<6f", b, L[14][0] + 64 * int(e["model"][1:])))
            e["mid"] = (q[:3] + q[3:]) / 2
        elif "origin" in e:
            e["mid"] = np.array([float(v) for v in e["origin"].split()])
    return out


class Flow:
    def __init__(self, path):
        self.bsp, self.A = Bsp(path), areas(path.with_suffix(".nav"))
        self.K = list(self.A)
        at = {k: i for i, k in enumerate(self.K)}
        a = [self.A[k] for k in self.K]
        self.lo, self.hi = np.array([q[0] for q in a]), np.array([q[1] for q in a])
        self.mid, self.size = (self.lo + self.hi) / 2, np.prod(self.hi[:, :2] - self.lo[:, :2], 1)
        self.to = [[at[j] for j in q[5] if j in at] for q in a]
        self.leap = {(i, j) for i, t in enumerate(self.to) for j in t if (np.maximum(self.lo[i], self.lo[j]) - np.minimum(self.hi[i], self.hi[j]))[:2].max() > 600}      # time doors: one step, however far apart the towns lie
        self.fro = [[] for _ in a]
        for i, t in enumerate(self.to):
            for j in t:
                self.fro[j].append(i)
        E = ents(path)
        pick = lambda c: [e["mid"] for e in E if e["classname"] == c and "mid" in e]  # noqa: E731
        self.sites, self.hostages = pick("func_bomb_target") + pick("info_bomb_target"), pick("hostage_entity")
        self.T = self.CT = None
        self.T, self.CT = self.way(*self.start(pick("info_player_deathmatch"))), self.way(*self.start(pick("info_player_start")))

    def near(self, p):
        """the area nearest to a place; one that both teams can walk to, for the middle of a site may be the top of a crate"""
        q = np.clip(p, np.minimum(self.lo, self.hi), np.maximum(self.lo, self.hi))
        d = np.linalg.norm((q - p) * (1, 1, 2), axis=1)
        if self.T is not None:
            d[~np.isfinite(self.T + self.CT)] = np.inf
        return int(np.argmin(d))

    def start(self, P):
        """areas a team starts in, and how far it is from the nearest player to the middle of each area next to them. Counting from the middle of the own area would hide a start that moved within a big one"""
        d = {}
        for p in P:
            i = self.near(p)
            for j in [i, *self.to[i]]:
                d[j] = min(d.get(j, np.inf), float(np.linalg.norm(self.mid[j] - p)))
        return list(d), False, list(d.values())

    def way(self, starts, back=False, first=None):
        """walking distance from the nearest of some areas to all others; back: from all others to them; first: what has been walked already at each start"""
        D, H = np.full(len(self.K), np.inf), sorted(zip(first or [0.0] * len(starts), starts))
        for d, s in H:
            D[s] = min(D[s], d)
        while H:
            d, i = heapq.heappop(H)
            if d > D[i]:
                continue
            for j in (self.fro if back else self.to)[i]:
                w = d + (90 if (i, j) in self.leap or (j, i) in self.leap else float(np.linalg.norm(self.mid[j] - self.mid[i])))
                if w < D[j]:
                    D[j] = w
                    heapq.heappush(H, (w, j))
        return D

    def parts(self, keep):
        """connected pieces of some areas"""
        keep, out = set(keep), []
        while keep:
            piece, todo = [], [keep.pop()]
            while todo:
                i = todo.pop()
                piece.append(i)
                for j in self.to[i] + self.fro[i]:
                    if j in keep:
                        keep.remove(j)
                        todo.append(j)
            out.append(piece)
        return out

    def ways_in(self, p, ring=700, out=1300):
        D = self.way([self.near(p)], True)
        return sum(1 for q in self.parts(np.flatnonzero((D > ring) & (D < out + 200))) if D[q].max() > out)

    def fronts(self, apart=450):
        """[(seconds, place)]: where both teams arrive at the same time when everybody runs, soonest first; one per passage"""
        t, e, n = self.T, [], len(self.K)
        gap = np.where(np.isfinite(self.T + self.CT), self.T, np.inf) - np.where(np.isfinite(self.CT), self.CT, 0)
        for i in range(n):
            for j in self.to[i]:
                if np.isfinite(gap[i]) and np.isfinite(gap[j]) and (gap[i] <= 0) != (gap[j] <= 0):
                    e.append((float(max(min(t[i], self.CT[i]), min(t[j], self.CT[j]))) / SPEED, *(self.mid[i] + self.mid[j]) / 2))
        out = []
        for q in sorted(e):
            if all(np.linalg.norm((np.array(q[1:]) - o[1:]) * (1, 1, 2)) > apart for o in out):
                out.append(q)
        return out

    def spots(self, n, rnd, near=None, far=500):
        w = self.size.copy()
        if near is not None:
            w[self.way([self.near(near)], True) > far] = 0
        i = rnd.choice(len(w), n, p=w / w.sum())
        p = self.lo[i] + (self.hi[i] - self.lo[i]) * rnd.random((n, 3))
        p[:, 2] = self.mid[i][:, 2] + 53
        return p[~self.bsp.solid(p)]

    def far(self, P, dirs=48, step=20, most=5000):
        """from every place in all directions: how far to the next wall (blocks only, models are not in the way)"""
        a = np.arange(dirs) * 2 * np.pi / dirs
        d = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
        E, out = np.repeat(P, dirs, 0), np.full(len(P) * dirs, float(most))
        V, live = np.tile(d, (len(P), 1)), np.arange(len(P) * dirs)
        for r in range(step, most, step):
            hit = self.bsp.solid(E[live] + V[live] * r)
            out[live[hit]] = r
            live = live[~hit]
            if not len(live):
                break
        return out.reshape(len(P), dirs)

    def stood(self, P, D, over, step=40, drop=320):
        """D, with every line longer than <over> cut back to the last place on it that has ground beneath: a look out over clouds or the sea is no line of fire"""
        D, dirs = D.copy(), D.shape[1]
        for i, k in zip(*np.nonzero(D > over)):
            a = k * 2 * np.pi / dirs
            r = np.arange(D[i, k] - step, 0, -step)
            q = P[i] + r[:, None] * np.array([np.cos(a), np.sin(a), 0])
            ground = np.zeros(len(r), bool)
            for z in range(40, drop, 8):
                ground |= self.bsp.solid(q - (0, 0, z))
            D[i, k] = r[ground.argmax()] if ground.any() else 0
        return D


def look(path, seed=1):
    f, rnd, r = Flow(path), np.random.default_rng(seed), {}
    goals = f.sites or f.hostages[:1]
    n = [f.near(p) for p in goals]
    r["T"], r["CT"] = [f.T[i] / SPEED for i in n], [f.CT[i] / SPEED for i in n]
    r["lead"] = [a - b if f.sites else b - a for a, b in zip(r["T"], r["CT"])]
    r["ab"] = max((f.way([a])[b] / SPEED for a in n for b in n if a != b), default=float("nan"))
    r["ways"] = [f.ways_in(p) for p in goals]
    r["fronts"] = [q for q in f.fronts() if q[0] < 25]
    P = f.spots(260, rnd)
    D = f.far(P)
    D = f.stood(P, D, GOOD["line"])
    r["open"], r["long"], r["longest"] = float(np.median(D)), float(np.median(D.max(1))), float(np.quantile(D.max(1), .9))
    Q = f.spots(260, rnd)
    r["seen"] = float(np.mean([f.bsp.clear(p, Q, 16).mean() for p in P[:80]]) * f.size.sum() / 1e6)
    r["area"] = float(f.size.sum() / 1e6)
    r["site"] = []
    for g in goals:
        S = f.spots(90, rnd, g)
        r["site"].append(float(np.mean([f.bsp.clear(p, S, 16).mean() for p in S[:30]])))
    return r


if __name__ == "__main__":
    print(f"{'map':12}{'T to sites':>12}{'CT':>8}{'lead':>12}{'A-B':>6}{'ways in':>9}{'meet':>6}{'first':>7}{'open':>6}{'long line':>11}{'seen':>6}{'site in view':>14}")
    for a in sys.argv[1:]:
        p = Path(a) if a.endswith(".bsp") else ROOT / a / "build" / f"{a}.bsp"
        r = look(p)
        j = lambda v, k=0: "/".join(f"{x:.{k}f}" for x in v)  # noqa: E731
        print(f"{p.stem:12}{j(r['T']):>12}{j(r['CT']):>8}{j(r['lead'], 1):>12}{r['ab']:6.1f}{j(r['ways']):>9}{len(r['fronts']):6}{r['fronts'][0][0] if r['fronts'] else 0:7.1f}{r['open']:6.0f}{r['long']:6.0f}/{r['longest']:.0f}{r['seen']:6.2f}{j([100 * v for v in r['site']]):>12} %")
        for q in r["fronts"][:9]:
            print("   they meet after %.1f s at %d %d %d" % q)
        bad = []
        if min(r["lead"]) < GOOD["lead"]:
            bad.append(f"defenders reach a site only {min(r['lead']):.1f} s before the attackers (at least {GOOD['lead']})")
        if len(r["fronts"]) > GOOD["fronts"]:
            bad.append(f"the teams can meet in {len(r['fronts'])} places (at most {GOOD['fronts']})")
        if r["longest"] > GOOD["line"]:
            bad.append(f"lines of sight up to {r['longest']:.0f} (at most {GOOD['line']})")
        print("remarks:", "; ".join(bad) or "none")
