"""Props shared by the maps: crates, lamps, cloth, water, and easter egg switches."""
from gadgets import EVERYWHERE, Gadgets, LARGE, MEDIUM, ONCE, SILENT, SMALL  # noqa: F401
from mapkit import ring

NB = {"bottom": "NULL"}
SHOT = SILENT | ONCE
OPPOSITE = {"north": "south", "south": "north", "east": "west", "west": "east"}


class Props(Gadgets):
    def __init__(self, m, name, crate="crate", lamp="lamp"):
        super().__init__(m, name)
        self.crate_tex, self.lamp_tex = crate, lamp

    # ------------------------------------------------------------ dressing
    def crate(self, x, y, w=64, h=64, z=0, tex=None):
        self.m.box(x, y, z, x + w, y + w, z + h, {**NB, "*": (tex or self.crate_tex, "fit")})

    def block(self, x0, y0, z0, x1, y1, z1, tex, hide=(), world=False, **sides):
        """Box standing on something. `hide` lists more sides that touch a wall."""
        t = {"*": tex, **NB, **{s: "NULL" for s in hide}, **sides}
        self.m.box(x0, y0, z0, x1, y1, z1, t, self.m.world if world else None)

    def hang(self, x0, y0, x1, y1, z0, z1, tex):
        """Cloth that blocks sight, but not players or bullets."""
        b, sides = [], ("south", "north") if y1 - y0 < x1 - x0 else ("west", "east")
        self.m.box(x0, y0, z0, x1, y1, z1, {**{s: (tex, "fit") for s in sides}, "*": "NULL"}, b)
        self.m.ent("func_illusionary", b)

    def light(self, x, y, z, value, rgb=(255, 214, 160)):
        self.m.ent("light", origin=(x, y, z), _light=(*rgb, value))

    def strip(self, x0, y0, x1, y1, z, value, rgb=(236, 240, 255), thick=6):
        """Ceiling lamp panel with a light under its middle."""
        self.m.box(x0, y0, z - thick, x1, y1, z, {"top": "NULL", "*": self.lamp_tex})
        self.light((x0 + x1) / 2, (y0 + y1) / 2, z - thick - 24, value, rgb)

    def glass(self, x0, y0, z0, x1, y1, z1, tex, health=20, **kv):
        """Breakable pane. Only its two big sides are drawn."""
        b, sides = [], ("south", "north") if y1 - y0 < x1 - x0 else ("west", "east")
        self.m.box(x0, y0, z0, x1, y1, z1, {**{s: tex for s in sides}, "*": "NULL"}, b)
        self.m.ent("func_breakable", b, material=0, health=health, rendermode=2, renderamt=90, **kv)

    def stairs(self, up, start, lo, hi, z0, count, tex, run=24, base=None):
        """`count` steps of 16 units climbing towards `up`. `start` is the foot, lo..hi the width."""
        sign, foot = 1 if up in ("north", "east") else -1, z0 if base is None else base
        for i in range(count):
            a, b = sorted((start + sign * run * i, start + sign * run * (i + 1)))
            box = (lo, a, foot, hi, b, z0 + 16 * (i + 1)) if up in ("north", "south") else (a, lo, foot, b, hi, z0 + 16 * (i + 1))
            self.m.box(*box, {"*": tex, "bottom": "NULL", up: "NULL"}, self.m.detail)

    def spawns(self, team, xs, ys, z, yaw, zone):
        """Sixteen starts and the buy zone of one team (1 = T, 2 = CT)."""
        assert len(xs) * len(ys) == 16
        for x in xs:
            for y in ys:
                self.m.ent("info_player_deathmatch" if team == 1 else "info_player_start", origin=(x, y, z + 40), angles=(0, yaw, 0))
        self.m.zone("func_buyzone", zone, team=team)

    def finish(self, out, textures, sounds, briefing, **world):
        """Write the .map, the textures, the sounds and the text files."""
        import synth
        from mapkit import write_wad
        self.m.ent("info_map_parameters", origin=self.m.nowhere, buying=0, bombradius=500)
        files = [f"sound/{self.name}/{n}" for n in synth.write(out / "sound" / self.name, sounds)]
        (out / f"{self.name}.res").write_text("\n".join(files) + "\n")
        (out / f"{self.name}.txt").write_text(briefing)
        write_wad(out / f"{self.name}.wad", textures)
        self.m.write(out / f"{self.name}.map", wad=out / f"{self.name}.wad", **{"MaxRange": 5120, **world})

    # ------------------------------------------------------------ water
    def water(self, brushes, amount=170, wave=0):
        """Real water: players wade, swim and splash. The surface texture must start with "!"."""
        self.m.ent("func_water", brushes, skin=-3, rendermode=2, renderamt=amount, WaveHeight=wave, speed=1, lip=0, wait=-1, angles="0 0 0")

    def pool(self, x0, y0, z0, x1, y1, z1, tex, **kv):
        b = []
        self.m.box(x0, y0, z0, x1, y1, z1, {"top": tex, "*": "NULL"}, b)
        self.water(b, **kv)

    def basin(self, x, y, inner, outer, z0, z1, level, rim, tex, n=8, **kv):
        """Round tub with water up to `level`."""
        self.m.tube("z", x, y, inner, outer, z0, z1, {"bottom": "NULL", "*": rim}, n)
        b = []
        self.m.hull([(*p, z) for p in ring(x, y, inner, n) for z in (z0, level)], {"top": tex, "*": "NULL"}, b)
        self.water(b, **kv)

    # ------------------------------------------------------------ easter eggs
    def say(self, name, text, everyone=False, rgb=(255, 210, 90), hold=4, y=0.3):
        """Message on the screen of whoever set it off, or of everyone."""
        self.m.ent("game_text", targetname=name, origin=self.m.nowhere, message=text, x=-1, y=y, effect=0, color=rgb, color2=rgb,
                   fadein=0.2, fadeout=0.6, holdtime=hold, channel=3, spawnflags=int(everyone))

    def press(self, brushes, target, wait=4, **kv):
        """Fires `target` when somebody presses use on it."""
        self.m.ent("func_button", brushes, target=target, wait=wait, spawnflags=1, angles="0 0 0", sounds=0, **kv)

    def shoot(self, brushes, target, wait=4):
        """Fires `target` when somebody shoots it."""
        self.m.ent("func_button", brushes, target=target, wait=wait, spawnflags=1, angles="0 0 0", sounds=0, health=1)

    def smash(self, brushes, target=None, material=0, health=15):
        """Breaks when shot or knifed, comes back next round."""
        self.m.ent("func_breakable", brushes, material=material, health=health, **({"target": target} if target else {}))
