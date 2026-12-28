"""Helpers for moving machines.

Stock CS does not reset trigger_hurt, trigger_push or multi_manager between
rounds; ReGameDLL resets them all, but not func_rotating. So everything that
moves on demand is a door that returns by itself, and each multi_manager
switches a trigger on and off in pairs.
"""
START_OFF, REVERSE, PASSABLE, ONEWAY, ABOUT_X, ABOUT_Y = 2, 2, 8, 16, 64, 128
EVERYWHERE, SMALL, MEDIUM, LARGE, SILENT, ONCE = 1, 2, 4, 8, 16, 32
TOUCH = 256


class Gadgets:
    def __init__(self, m, name):
        self.m, self.name = m, name           # sounds live in sound/<map name>/

    def solid(self, *boxes):
        b = []
        for x in boxes:
            self.m.box(*x, to=b)
        return b

    def sound(self, name, wav, at, flags, volume=10):
        self.m.ent("ambient_generic", targetname=name, origin=at, message=f"{self.name}/{wav}.wav", health=volume, pitch=100, spawnflags=flags)

    def spin(self, name, brushes, at, **kv):
        """Door that turns about the point `at`."""
        x, y, z = at
        self.m.box(x - 4, y - 4, z - 4, x + 4, y + 4, z + 4, "ORIGIN", brushes)
        self.m.ent("func_door_rotating", brushes, targetname=name, **kv)

    def rise(self, name, brushes, z0, z1, height, at, passable=False, **kv):
        """Thing hidden in the ground from z0 to z1 that comes up by `height`.

        `at` is a free spot in the open: the part takes its light from there,
        because everything inside the ground would be black.
        """
        self.lights = getattr(self, "lights", 0) + 1
        self.m.ent("info_null", targetname=f"shine{self.lights}", origin=at)
        self.m.ent("func_door", brushes, targetname=name, angles="0 -1 0", lip=z1 - z0 - 2 - height, dmg=0, spawnflags=PASSABLE if passable else 0, light_origin=f"shine{self.lights}", **kv)

    def plan(self, name, **steps):
        """Timetable. A list of times fires the same target more than once."""
        kv = {}
        for target, times in steps.items():
            for i, t in enumerate(times if isinstance(times, (list, tuple)) else [times]):
                kv[f"{target}#{i}" if i else target] = f"{t:g}"
        assert len(kv) <= 16, name
        self.m.ent("multi_manager", targetname=name, origin=self.m.nowhere, **kv)

    def shown(self, name, target, yes):
        """Fired by its name it shows or hides a model. Unlike a toggle it cannot get out of step when a round starts anew."""
        self.m.ent("env_render", targetname=name, target=target, origin=self.m.nowhere, rendermode=0 if yes else 2, renderamt=255 if yes else 0, rendercolor="0 0 0", renderfx=0)

    def shake(self, name, at, radius=700):
        self.m.ent("env_shake", targetname=name, origin=at, amplitude=8, frequency=60, duration=0.6, radius=radius)
