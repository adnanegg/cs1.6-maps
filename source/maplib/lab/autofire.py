"""autofire.py <in.bsp> <out.bsp> name:seconds ...: copy of a map in which something is set off by a clock, for things that a player starts with a shot. For tests only."""
import struct
import sys
d = bytearray(open(sys.argv[1], "rb").read())
o, n = struct.unpack_from("<2i", d, 4)
t = bytes(d[o:o + n]).rstrip(b"\0\n ")
for a in sys.argv[3:]:
    name, sec = a.split(":")
    t += f'\n{{\n"classname" "trigger_auto"\n"target" "{name}"\n"delay" "{sec}"\n"triggerstate" "2"\n}}'.encode()
t += b"\n\0"
struct.pack_into("<2i", d, 4, len(d), len(t))
open(sys.argv[2], "wb").write(d + t)
