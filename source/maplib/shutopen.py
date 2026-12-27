"""shutopen.py <map>: read "... to nowhere at x y z" lines on stdin and wall those openings up in the hand-drawn plans."""
import re
import sys

p = f"{sys.argv[1]}/generate.py"
src = open(p).read()
hits = [(m[0], float(m[1]), float(m[2]), int(m[3])) for m in re.findall(r"(door|window|balcony) to nowhere at (\S+) (\S+) z (-?\d+)", sys.stdin.read())]
for m in list(re.finditer(r'w\.flat\((\S+), (\S+), (.*?)\)\n(?=w\.|\Z|#)', src, re.S))[::-1]:
    x, y, body = float(m[1]), float(m[2]), m[3]
    z0 = int((re.search(r"\bz=(-?\d+)", body) or [0, 0])[1])
    plans = list(re.finditer(r'"""\n(.*?)\n"""', body, re.S))
    for f, q in list(enumerate(plans))[::-1]:
        rows = [list(r) for r in q[1].split("\n")][::-1]
        done = 0
        for kind, u, v, z in hits:
            if abs(z - z0 - 128 * f) > 5:
                continue
            i, j = (u - x) * 2, (v - y) * 2
            cells = [(a, b) for b, r in enumerate(rows) for a, c in enumerate(r) if c in "EWwN" and abs(a + .5 - i) + abs(b + .5 - j) < 2.2]
            if cells:
                a, b = min(cells, key=lambda c: abs(c[0] + .5 - i) + abs(c[1] + .5 - j))
                c, todo = rows[b][a], [(a, b)]
                while todo:
                    a, b = todo.pop()
                    if 0 <= b < len(rows) and 0 <= a < len(rows[b]) and rows[b][a] == c:
                        rows[b][a] = "#"
                        todo += [(a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)]
                done += 1
        if done:
            print(f"closed {done} at {x} {y} floor {f}")
            body = body[:q.start(1)] + "\n".join("".join(r) for r in rows[::-1]) + body[q.end(1):]
    src = src[:m.start(3)] + body + src[m.end(3):]
open(p, "w").write(src)
