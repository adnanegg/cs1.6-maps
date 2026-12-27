"""sub.py: exact replacements for map tuning. Reads python [(old, new), ...] from stdin."""
import ast
import sys
path = sys.argv[1]
s = open(path).read()
for a, b in ast.literal_eval(sys.stdin.read()):
    assert s.count(a) == 1, (path, s.count(a), a)
    s = s.replace(a, b)
open(path, "w").write(s)
