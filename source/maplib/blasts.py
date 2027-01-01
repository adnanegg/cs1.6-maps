"""blasts.py: parts of a building that come down at a fixed time of the round, and a clock that every round starts anew, also in the original game.

The original CS starts again at a new round: func_door, func_door_rotating, func_breakable, env_sprite, ambient_generic, light. It does NOT restart trigger_auto, multi_manager,
trigger_hurt, func_wall_toggle and pressed buttons (ReGameDLL does; compare CleanUpMap() there). A clock of trigger_auto + multi_manager runs in the first round only. So everything here is
a door or a breakable, and time is measured by doors:

    timer    a door that has no way to go: "opens" at once, waits, "shuts" at once and then fires. A new round shuts it at the same moment, and it fires once too much. It must look along x
             (angles 0 0 0): straight up is not exact in the game, a way of 0.0000007 units is left, and the door hangs from the second round on;
    relay    a small door that fires when it has arrived. It stands later in the map than the timers, so the new round stops it before it has moved: the shot too much is lost here;
    start    a door that never moves. Each new round "shuts" it, and it starts the timers. It has to stand behind them.

A func_door_rotating that starts open is broken in the original game after one round. So a wall that topples is drawn upright and turns without a body; where it lands
another door (`landed`), drawn in its last place (true light, flat ground for the feet), waits under the earth and jumps up when it hits the ground.
"""
import math

STARTOPEN, REVERSE, PASSABLE, ONEWAY, ROLL, PITCH, USEONLY = 1, 2, 8, 16, 64, 128, 256


class Blasts:
    def __init__(self, w, spare):
        """spare: a place in the world (x, y, z) deep in solid ground, about 700 units free along x: the works of the clock lie there"""
        self.w, self.m, self.at, self.n = w, w.m, spare, 0
        self.timers, self.relays = [], []

    def _cube(self):
        x, y, z = self.at
        x += 24 * self.n
        self.n += 1
        b = []
        self.m.box(x, y, z, x + 16, y + 16, z + 16, "NULL", b)
        return b

    def after(self, sec, fires):
        """`fires` goes off this many seconds after the round began (the freeze time counts)"""
        self.timers.append((sec, fires))

    def relay(self, name, fires, sec=.1):
        """fired by its name it fires everything called `fires`, `sec` seconds later, once in a round"""
        self.relays.append((name, fires, sec))

    def works(self):
        """write the clock: call it before any other door or breakable is made that a timer could reach at once (it can only reach relays, so the order here is enough)"""
        for sec, fires in self.timers:
            assert any(r[0] == fires for r in self.relays), f"a timer may only fire a relay: {fires}"
            self.m.ent("func_door", self._cube(), targetname="roundclock", netname=fires, angles="0 0 0", lip=16, speed=1000, wait=round(sec, 2), dmg=0, movesnd=0, stopsnd=0, spawnflags=PASSABLE | USEONLY)
        self.m.ent("func_door", self._cube(), targetname="roundbegin", netname="roundclock", angles="0 0 0", lip=16, speed=1000, wait=-1, dmg=0, movesnd=0, stopsnd=0, spawnflags=PASSABLE | USEONLY)
        for name, fires, sec in self.relays:
            self.m.ent("func_door", self._cube(), targetname=name, netname=fires, angles="-90 0 0", lip=14 - 64, speed=round(64 / sec, 2), wait=-1, dmg=0, movesnd=0, stopsnd=0, spawnflags=STARTOPEN | PASSABLE | USEONLY)

    # ------------------------------------------------------------ what comes down
    def turning(self, name, brushes, hinge, degrees, about="x", back=False, sec=.9):
        """picture of something upright that falls over: no body. about: the axis it turns round"""
        x, y, z = map(round, hinge)
        self.m.box(x - 4, y - 4, z - 4, x + 4, y + 4, z + 4, "ORIGIN", brushes)
        self.m.ent("func_door_rotating", brushes, targetname=name, distance=round(degrees, 1), speed=round(degrees / sec, 1), wait=-1, dmg=0, movesnd=0, stopsnd=0, spawnflags=(ROLL if about == "x" else PITCH) | PASSABLE | ONEWAY | USEONLY | (REVERSE if back else 0))

    def landed(self, name, brushes, tall, light=None, closer=False):
        """the same thing where it comes to lie, drawn there, solid. Until then it is `tall` units deeper. closer: it shuts a way that bots should not learn (lab/learn.sh)"""
        kv = {"light_origin": light} if light else {}
        lo = min(p[2] for b in [brushes] for p in self._corners(b))
        hi = max(p[2] for b in [brushes] for p in self._corners(b))
        size = hi - lo
        self.m.ent("func_door", brushes, targetname=name, angles="90 0 0", lip=round(size) - tall, speed=6000, wait=-1, dmg=300, movesnd=0, stopsnd=0, spawnflags=STARTOPEN | USEONLY, zhlt_lightflags=0, **({"closer": 1} if closer else {}), **kv)

    @staticmethod
    def _corners(brushes):
        import re
        for b in brushes:
            t = b if isinstance(b, str) else "\n".join(map(str, b)) if isinstance(b, (list, tuple)) else str(b)
            for x, y, z in re.findall(r"\( (-?[\d.]+) (-?[\d.]+) (-?[\d.]+) \)", t):
                yield float(x), float(y), float(z)

    def crumbles(self, name, brushes, **kv):
        """a wall that nothing harms but the blast"""
        self.m.ent("func_breakable", brushes, targetname=name, material=4, health=1, spawnflags=1, **kv)

    def press(self, name, x0, y0, x1, y1, floor, top, sec=.7):
        """kills whoever stands under it: an unseen block that comes down, goes on into the ground and stays there until the next round"""
        b = []
        self.m.box(x0, y0, top - 16, x1, y1, top, "NULL", b)
        way = top - floor + 4
        self.m.ent("func_door", b, targetname=name, angles="90 0 0", lip=16 - way, speed=round(way / sec), wait=-1, dmg=500, movesnd=0, stopsnd=0, spawnflags=USEONLY)


def horn(sec=1.0):
    """The foreman's horn, far off and soft: one low note that swells and goes. Nothing shrill: players listen for steps."""
    import numpy as np
    from synth import t
    e = t(sec)
    swell = np.sin(np.pi * (e / sec) ** .7) ** 1.5
    return (np.sin(2 * np.pi * 146 * e) + .35 * np.sin(2 * np.pi * 292 * e) + .1 * np.sin(2 * np.pi * 438 * e)) * swell


def thud(sec=2.4, land=.9):
    """Charge, dull, and the second blow when the wall lands. No crack, no hiss: everything above 500 Hz is gone."""
    import numpy as np
    from synth import RATE, at, noise, t
    def blow(s, f0, f1, k):
        e = t(s)
        f = f1 + (f0 - f1) * np.exp(-e * 9)
        return np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-e * k)
    x = at(sec, (0, blow(1.1, 88, 40, 5)), (0, noise(1.2, .05) * np.exp(-t(1.2) * 4) * .5), (land, blow(1.2, 70, 34, 4) * .9), (land, noise(1.4, .06) * np.exp(-t(1.4) * 3) * .6))
    x[:60] *= np.linspace(0, 1, 60)
    x[-2000:] *= np.linspace(1, 0, 2000)
    return np.tanh(x * 1.2)


def detonator():
    """Yellow box with a bar to push down, a cable on its side"""
    import photo as F_
    import medina as M
    from mdl import Mesh
    m = Mesh()
    k, d = m.skin("detbox", F_.dyed("rusty_painted_metal", (206, 164, 44), 64, 64, keep=.3)), m.skin("detbar", F_.dyed("blue_metal_plate", (58, 56, 54), 32, 32, contrast=.5))
    M.bar(m, k, -11, -8, 0, 11, 8, 22, "snewt")
    M.bar(m, d, -12, -9, 21, 12, 9, 24, "snewt")
    m.tube(d, [(0, 0, 24), (0, 0, 37)], [1.6] * 2, 6)
    m.tube(d, [(-11, 0, 37), (11, 0, 37)], [2] * 2, 6)
    m.tube(d, [(10, 0, 4), (22, 4, 1), (40, 2, 1), (64, -8, 1)], [1.2] * 4, 4)
    return m
