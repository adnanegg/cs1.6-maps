"""hightide.py <in.bsp> <out.bsp> [share]: the same map with the tide in and its clock stopped (or every glass tunnel flooded, deep.py, or every charge gone off, blasts.py), for pictures and walks. share: how far it is in, 1 = high water."""
import re
import struct
import sys

b = bytearray(open(sys.argv[1], "rb").read())
share = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
o, n = struct.unpack_from("<2i", b, 4)
mo, _ = struct.unpack_from("<2i", b, 4 + 8 * 14)


def up(e):
    d = dict(re.findall(r'"([^"]*)" "([^"]*)"', e))
    if d.get("classname") == "trigger_auto" and d.get("target", "").endswith("clock"):
        return e.replace(d["target"], "nothing")
    if d.get("targetname", "").startswith("boom") and d.get("classname") in ("func_breakable", "func_door_rotating"):      # blasts.py: everything has come down
        return ""
    if d.get("targetname", "").startswith("land") and d.get("classname") == "func_door":
        return e.replace('"spawnflags" "257"', '"spawnflags" "256"')
    if d.get("targetname", "").startswith(("tide", "flood")) and d.get("model", "")[:1] == "*":
        v = struct.unpack_from("<6f", b, mo + 64 * int(d["model"][1:]))
        lift = (v[5] - v[2] - 2 - float(d["lip"])) * share                        # the compiler gives a box one unit more on every side; the engine counts the same way
        return e.replace("{", '{\n"origin" "0 0 %.0f"' % lift, 1)
    return e


t = re.sub(r"\{[^}]*\}", lambda m: up(m.group()), b[o:o + n].decode("latin1")).encode("latin1")
struct.pack_into("<2i", b, 4, len(b), len(t))
open(sys.argv[2], "wb").write(b + t + b"\0" * (-len(t) % 4))
