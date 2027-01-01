"""eras.py: one town twice in one map, and doorways that lead from one into the other.

A time door is a doorway in a wall that runs along x: who walks through it to the north in one town comes out of its north side in the other. Both towns have the same
x, so the bots' map can join them (lab/eras.py): a link needs the same x on both sides, whatever the distance. In the middle hangs a veil that nobody can see through."""
import math

DEEP, PUSH = 64, 130                         # half the thickness of the wall with the doorway; how hard an exit slides people out


def timedoor(w, name, x, ys, z=0, wide=96, high=112, tex=("veil", "veil")):
    """name: of the doorway; x: its middle, ys: the middle of its wall in the first and in the second town, all in plan units. The doorway itself has to be carved: DEEP to both sides.
    tex: texture on both faces of the veil per town: ((south, north), (south, north)) or one name per town."""
    m, half = w.m, wide // 2
    for era in (0, 1):
        X, Y = w.P(x, ys[era])
        _, V = w.P(x, ys[1 - era])
        s, n = tex[era] if isinstance(tex[era], tuple) else (tex[era],) * 2
        b = []
        m.box(X - half, Y - 2, z, X + half, Y + 2, z + high, {"south": (s, "fit"), "north": (n, "fit"), "*": "NULL"}, b)
        m.ent("func_illusionary", b, targetname="timeveil")
        for d, yaw in ((1, 90), (-1, 270)):                                       # d: the way somebody walks
            a, c = sorted((Y + d * 24, Y + d * (DEEP + 6)))
            m.zone("trigger_push", (X - half, a, z, X + half, c, z + high), speed=PUSH, angles=(0, yaw, 0))      # nobody can stand on an exit: whoever comes through would be stuck in him
            for i in range(3):                                                    # three strips side by side: everybody keeps his place in the doorway
                e = X - half + wide * (2 * i + 1) / 6
                e = round(max(X - half + 17, min(X + half - 17, e)))
                t = f"time_{name}_{era}{i}{'n' if d > 0 else 's'}"
                m.ent("info_teleport_destination", targetname=t, origin=(e, V + d * 44, z + 1), angles=(0, yaw, 0))
                a, c = sorted((Y - d * 14, Y - d * 4))
                m.zone("trigger_teleport", (X - half + wide * i // 3, a, z, X - half + wide * (i + 1) // 3, c, z + high), target=t)
    w.meta.setdefault("timedoors", []).append((name, *w.P(x, ys[0]), w.P(x, ys[1])[1], z, wide))


def linkedwall(w, name, at, wide, thick, z0, z1, tex=("cracked", "crackedN"), health=90):
    """A wall across a passage that runs along y, in both towns (at = its middle in each). Shot or blown open in the first town it is gone in the second as well; there alone nothing harms it."""
    for era in (0, 1):
        X, Y = w.P(*at[era])
        b = []
        w.m.box(round(X - wide / 2), round(Y - thick / 2), z0, round(X + wide / 2), round(Y + thick / 2), z1, {"south": tex[era], "north": tex[era], "*": "NULL"}, b)
        if era == 0:
            w.m.ent("func_breakable", b, material=4, health=health, targetname=f"past_{name}", target=f"now_{name}")
        else:
            w.m.ent("func_breakable", b, material=4, health=health, spawnflags=1, targetname=f"now_{name}")
