"""Voices of the rain forest and the painted sky. Everything is synthesised: no recordings, no melodies."""
import math
import random
import numpy as np
from PIL import Image
import synth as sy

RATE = sy.RATE
T = lambda s: np.arange(int(s * RATE)) / RATE  # noqa: E731
rng = np.random.default_rng(23)


def band(sec, lo, hi):
    """Noise between two frequencies; it repeats without a seam."""
    n = int(sec * RATE)
    f = np.fft.rfftfreq(n, 1 / RATE)
    s = np.fft.rfft(rng.normal(size=n)) * np.exp(-np.clip(np.log2(np.maximum(f, 1) / hi), 0, None) * 2.2) * np.exp(-np.clip(np.log2(lo / np.maximum(f, 1)), 0, None) * 2.2)
    x = np.fft.irfft(s, n)
    return x / np.abs(x).max()


def drift(sec, n, seed, lo=0.0):
    """Slow random swell between lo and 1, also seamless."""
    r, t, x = random.Random(seed), T(sec) / sec, 0
    for k in range(1, n + 1):
        x = x + math.sqrt(1 / k) * np.sin(2 * np.pi * (k * t + r.random()))
    x = (x - x.min()) / (x.max() - x.min())
    return lo + (1 - lo) * x


def hall(x, sec=1.5, wet=.5, loop=False):
    """The echo between the trees."""
    ir = rng.normal(size=int(sec * RATE)) * np.exp(-T(sec) * 5 / sec)
    ir = np.convolve(ir, np.ones(5) / 5, "same")
    ir[:int(.02 * RATE)] = 0
    n = len(x) if loop else len(x) + len(ir)
    y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir / np.sqrt((ir ** 2).sum()), n), n)
    d = np.concatenate([x, np.zeros(n - len(x))])
    return d * (1 - wet * .5) + y * wet


def voice(f, amp, harm=(1,), rough=0.0):
    ph = 2 * np.pi * np.cumsum(f) / RATE
    x = sum(a * np.sin(ph * (k + 1)) for k, a in enumerate(harm))
    return x * amp * (1 + rough * rng.normal(size=len(x)))


def curve(sec, *pts):
    t = T(sec) / sec
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])


# ------------------------------------------------------------------ single calls
def piha():
    """Screaming piha: the call everybody knows from the Amazon. Two soft notes, then the whip."""
    a = voice(curve(.32, (0, 1500), (1, 1900)), curve(.32, (0, 0), (.3, .22), (1, 0)))
    b = voice(curve(.28, (0, 1900), (.35, 3700), (1, 3500)), curve(.28, (0, 0), (.2, 1), (.8, .8), (1, 0)), (1, .16))
    c = voice(curve(.5, (0, 3600), (.2, 2500), (.55, 2900), (1, 1700)), curve(.5, (0, 0), (.1, 1), (.7, .7), (1, 0)), (1, .14))
    return hall(sy.at(2.2, (0, a), (.42, a * 1.2), (.95, b), (1.24, c)), 2.0, .55)


def howler():
    s = 6.2
    env = curve(s, (0, 0), (.12, .4), (.3, 1), (.75, .9), (1, 0)) * (.62 + .38 * np.sin(2 * np.pi * np.cumsum(curve(s, (0, 1.4), (.5, 2.6), (1, 1.5))) / RATE))
    f = curve(s, (0, 78), (.3, 122), (.7, 112), (1, 74)) * (1 + .03 * drift(s, 60, 3))
    x = voice(f, env, (.5, .9, 1, .8, .5, .4, .25), .5) + band(s, 170, 700) * env * 2.2
    return hall(x, 2.4, .6)


def macaws():
    r, parts = random.Random(4), []
    for i in range(9):
        d, f = r.uniform(.22, .42), r.uniform(560, 760)
        t = curve(d, (0, .8), (.2, 1.25), (1, .85)) * f * (1 + .06 * np.sin(2 * np.pi * 47 * T(d)))
        parts.append((.2 + i * .42 + r.uniform(0, .2), voice(t, curve(d, (0, 0), (.1, 1), (.7, .8), (1, 0)), (.3, .6, 1, .9, .7, .5, .3), .35) * r.uniform(.5, 1)))
    return hall(sy.at(4.8, *parts), 1.6, .45)


def toucan():
    c = voice(curve(.3, (0, 640), (.4, 780), (1, 560)), curve(.3, (0, 0), (.15, 1), (.7, .6), (1, 0)), (1, .7, .5, .3), .25)
    return hall(sy.at(5.6, *[(i * .62 + (.2 if i > 4 else 0), c * (.6 + .1 * (i % 4))) for i in range(8)]), 1.8, .5)


def antbird():
    d = .085
    return hall(sy.at(3.0, *[(sum(.21 * .9 ** k for k in range(i)), voice(curve(d, (0, 2300 + 30 * i), (1, 1950 + 30 * i)), curve(d, (0, 0), (.2, 1), (1, 0)), (1, .2)) * (.35 + .05 * i)) for i in range(13)]), 1.6, .45)


def pecker():
    k = sy.noise(.03, .6) * np.exp(-T(.03) * 160) + np.sin(2 * np.pi * 620 * T(.03)) * np.exp(-T(.03) * 120)
    return hall(sy.at(1.6, *[(.055 * i, k * (1 - i * .03)) for i in range(17)]), 1.5, .5)


def thunder():
    s = 9.0
    x = band(s, 24, 90) * curve(s, (0, 0), (.06, .8), (.12, .5), (.2, 1), (.4, .5), (.5, .7), (1, 0)) + band(s, 90, 260) * curve(s, (0, 0), (.05, .3), (.2, .25), (.5, .05), (1, 0))
    return hall(x, 2.4, .5)


def splash():
    s = 1.8
    x = band(s, 300, 3600) * (curve(s, (0, 0), (.02, 1), (.12, .5), (.5, .12), (1, 0))) + voice(curve(s, (0, 160), (.1, 70), (1, 60)), curve(s, (0, 0), (.01, 1), (.12, 0), (1, 0)))
    for i in range(12):
        a = int((.3 + i * .09) * RATE)
        d = T(.05)
        x[a:a + len(d)] += .12 * np.sin(2 * np.pi * (700 + 90 * (i * 7 % 11)) * d * (1 + d * 6)) * np.exp(-d * 60)
    return hall(x, .9, .3)


def bite():
    """Hiss, then jaws that slam shut in the water."""
    s = 1.1
    x = band(s, 1200, 5200) * curve(s, (0, 0), (.03, .5), (.10, .25), (.13, 0), (1, 0)) + band(s, 200, 2600) * curve(s, (0, 0), (.13, 0), (.135, 1.2), (.17, .3), (.5, .08), (1, 0))
    return hall(x + voice(curve(s, (0, 95), (.2, 60), (1, 50)), curve(s, (0, 0), (.13, 0), (.14, 1), (.22, 0), (1, 0))), .5, .2)


def branch():
    s, x = 2.6, np.zeros(int(2.6 * RATE))
    r = random.Random(8)
    for i in range(26):
        a, n = int(r.uniform(0, .5) * RATE), int(.02 * RATE)
        x[a:a + n] += rng.normal(size=n) * np.exp(-np.arange(n) / 70) * r.uniform(.3, 1)
    return hall(x + band(s, 900, 5000) * curve(s, (0, 0), (.15, .1), (.35, .6), (.5, .3), (1, 0)), 1.2, .4)


def monkeys():
    r, parts = random.Random(6), []
    for i in range(16):
        d = r.uniform(.07, .16)
        parts.append((r.uniform(.1, 3.4), voice(curve(d, (0, 1200), (.5, r.uniform(1700, 2500)), (1, 1300)), curve(d, (0, 0), (.2, 1), (1, 0)), (1, .5, .3), .3) * r.uniform(.3, 1)))
    return hall(sy.at(3.8, *parts), 1.5, .45)


# ------------------------------------------------------------------ carpets: long loops of different lengths, so they never line up the same way
def cicadas(sec=43):
    t = T(sec)
    x = band(sec, 5200, 7400) * (.55 + .45 * np.sin(2 * np.pi * 61 * t)) * drift(sec, 6, 1, .15) * .5
    x += band(sec, 3900, 4500) * (.5 + .5 * np.sin(2 * np.pi * 23 * t)) * drift(sec, 9, 2) ** 2 * .5
    x += band(sec, 200, 900) * drift(sec, 7, 5, .3) * .16                      # leaves in the wind
    for k in range(5):                                                         # single crickets, each with its own rest
        r = random.Random(k)
        f, gate = 4300 + 390 * k, drift(sec, 12, 20 + k) > .62
        x += np.sin(2 * np.pi * round(f * sec) / sec * t) * (np.sin(2 * np.pi * (15 + 4 * k) * t) > .2) * np.convolve(gate, np.ones(900) / 900, "same") * r.uniform(.03, .07)
    return x


def frogs(sec=37):
    x, n = np.zeros(int(sec * RATE)), int(sec * RATE)
    r = random.Random(5)

    def put(at_, y):
        i = (int(at_ * RATE) + np.arange(len(y))) % n
        x[i] += y
    for who, (f, d, gap, harm) in enumerate(((150, .16, 1.9, (1, .8, .6, .4, .3)), (420, .09, .74, (1, .6, .3)), (1150, .045, .33, (1, .3)), (690, .12, 2.7, (1, .5, .4, .2)))):
        s = r.uniform(0, 1)
        while s < sec:
            if r.random() < .72:
                q = r.uniform(.9, 1.1)
                y = voice(curve(d, (0, f * q), (.4, f * q * 1.25), (1, f * q * .9)), curve(d, (0, 0), (.15, 1), (1, 0)), harm, .15)
                if who == 0:
                    y = y * (.5 + .5 * np.sign(np.sin(2 * np.pi * 55 * T(d))))
                put(s, y * r.uniform(.15, .6) * (.9, .55, .35, .45)[who])
            else:
                s += r.uniform(.5, 4)
            s += gap * r.uniform(.6, 1.5)
    return hall(x, 1.0, .3, True) + band(sec, 4000, 5200) * .02


def river(sec=29):
    x = band(sec, 120, 700) * .8 * drift(sec, 14, 7, .5) + band(sec, 700, 2600) * .35 * drift(sec, 30, 8, .3)
    n, r = len(x), random.Random(3)
    for _ in range(260):                                                       # gurgles
        d = r.uniform(.03, .1)
        f = r.uniform(300, 900)
        y = voice(curve(d, (0, f), (1, f * r.uniform(1.3, 2))), curve(d, (0, 0), (.3, 1), (1, 0))) * r.uniform(.03, .14)
        x[(int(r.uniform(0, sec) * RATE) + np.arange(len(y))) % n] += y
    return x


def falls(sec=19):
    return band(sec, 90, 5000) * drift(sec, 40, 9, .75) + band(sec, 60, 240) * .7


def drips(sec=23):
    x, r = np.zeros(int(sec * RATE)), random.Random(9)
    for _ in range(34):
        d, f = .07, r.uniform(900, 2300)
        y = voice(curve(d, (0, f), (1, f * 1.5)), curve(d, (0, 0), (.05, 1), (1, 0)) ** 2) * r.uniform(.2, 1)
        x[(int(r.uniform(0, sec) * RATE) + np.arange(len(y))) % len(x)] += y
    return hall(x, 2.4, .7, True) + band(sec, 60, 200) * .05


# ------------------------------------------------------------------ sky
def sky(folder, name, sun, size=256):
    """Six pictures: blue between tall rain clouds, haze above the tree line, and the forest that goes on for ever."""
    r = np.random.default_rng(12)
    waves = [(r.normal(size=3) * k, r.uniform(0, 6.28), 1 / k ** 1.05) for k in (1.6, 1.9, 2.7, 3.3, 4.4, 5.6, 7.3, 9, 12, 15, 20, 26, 34, 45, 58, 75) for _ in range(3)]
    trees = [(r.integers(18, 420), r.uniform(0, 6.28)) for _ in range(46)]

    def look(d):
        x, y, z = d[..., 0], d[..., 1], d[..., 2]
        h = np.hypot(x, y)
        el, az = np.arctan2(z, h), np.arctan2(y, x)
        t = np.clip(el / 1.3, 0, 1)[..., None]
        haze, high = np.array((206, 218, 208.)), np.array((84, 134, 186.))
        c = haze * (1 - t ** .55) + high * t ** .55
        q = np.stack([x, y, z * 1.9 + .25], -1) / (np.abs(z) + .42)[..., None]
        n = sum(a * np.sin((q * w).sum(-1) * 1.15 + p) for w, p, a in waves)
        n = n / 2.1
        cloud = np.clip((n + .38) * 1.25, 0, 1) * np.clip((el + .02) / .12, 0, 1)
        low = np.clip((n + .1) * .9, 0, 1)
        glow = np.clip(d @ np.array(sun), 0, 1)
        white = np.array((250, 250, 244.)) - np.array((96, 92, 80.)) * (low ** 1.5)[..., None] + np.array((20, 14, 0.)) * (glow ** 6)[..., None]
        c = c * (1 - cloud[..., None]) + white * cloud[..., None]
        c = c + np.array((255, 246, 214.)) * (np.clip((glow - .9965) * 420, 0, 1) + .34 * glow ** 40)[..., None] * (1 - .45 * cloud[..., None])
        for k, (base, amp, tone) in enumerate(((.085, .022, (150, 176, 164)), (.055, .020, (104, 138, 116)), (.028, .024, (62, 96, 66)))):     # three rows of forest in the haze
            ridge = base + amp * sum(np.sin(az * f + p + k * 2) / (1 + f / 60) for f, p in trees[k::3]) * .42
            m = np.clip((ridge - el) * 300, 0, 1)[..., None]
            shade = 1 + .10 * np.sin(az * 260 + el * 500 + k) * np.sin(el * 300 + az * 90)
            c = c * (1 - m) + np.array(tone, float) * shade[..., None] * m
        g = (np.clip((.16 - el) / .16, 0, 1) * np.clip((el + .12) / .12, 0, 1))[..., None] * .20
        low = np.clip(-el / .10, 0, 1)[..., None]                               # seen through gaps below the horizon: dark leaves
        leaf = 1 + .5 * sum(np.sin((d * w).sum(-1) * 9 + p) * a for w, p, a in waves[9:33])[..., None] * 1.6
        c = c * (1 - low) + np.array((40, 62, 32.)) * leaf.clip(.4, 1.7) * low
        return np.clip(c * (1 - g) + haze * g, 0, 255)
    folder.mkdir(parents=True, exist_ok=True)
    k = 2
    s, t = np.meshgrid((np.arange(size * k) + .5) / (size * k) * 2 - 1, 1 - (np.arange(size * k) + .5) / (size * k) * 2)
    o = np.ones_like(s)
    for suf, v in {"rt": (o, -s, t), "lf": (-o, s, t), "bk": (s, o, t), "ft": (-s, -o, t), "up": (-t, -s, o), "dn": (t, -s, -o)}.items():
        d = np.stack(v, -1)
        img = Image.fromarray(look(d / np.linalg.norm(d, axis=-1, keepdims=True)).astype(np.uint8)).resize((size, size), Image.BOX)
        img.save(folder / f"{name}{suf}.tga")


def curtain(w=128, h=64):
    """Falling water; s runs downwards."""
    r = np.random.default_rng(5)
    n = r.normal(size=(h, w))
    k = np.exp(-(np.fft.fftfreq(w)[None] * w / 5) ** 2 - (np.fft.fftfreq(h)[:, None] * h / 22) ** 2)
    q = np.fft.ifft2(np.fft.fft2(n) * k).real
    q = (q - q.min()) / (q.max() - q.min())
    return Image.fromarray((np.array((96, 118, 112.)) + (q ** 1.4)[..., None] * np.array((158, 138, 142.))).clip(0, 255).astype(np.uint8))
