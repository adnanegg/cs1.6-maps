"""Sound effects for easter eggs, made with the synthesiser."""
import numpy as np
from synth import at, decay, fade, noise, t, tone


def ping(freq=1300, ring=.4, volume=.6):
    """One struck glass or coin. No melodies in these maps: use single pings and noises."""
    return (tone(freq, ring) + .35 * tone(2.71 * freq, ring)) * decay(ring, 9) * volume


def crunch(bites=3, gap=.22):
    return at(bites * gap + .3, *((i * gap, noise(.16, .8) * decay(.16, 22) * (1 - .15 * (i % 2))) for i in range(bites)))


def whimper(sec=1.2):
    """A small cartoon voice, sobbing."""
    e = t(sec)
    return fade(tone(np.interp(e, [0, sec * .2, sec], [520, 600, 260]), sec, "saw") * (.55 + .45 * np.sin(2 * np.pi * 5 * e)) * .4, .04, .25)


def cheer(sec=1.6):
    e = t(sec)
    return fade(noise(sec, .3) * np.interp(e, [0, .3, sec], [.2, 1, .1]), .05, .2)


def bell(freq=660, sec=2.0):
    return sum(tone(freq * k, sec) * decay(sec, 2 + 1.4 * i) * v for i, (k, v) in enumerate(((1, .6), (2.4, .4), (3.9, .25), (5.4, .15))))


def smash():
    return at(.7, (0, noise(.12, .9) * decay(.12, 25)), *((.02 + .045 * i, tone(1900 + 410 * (i * 7 % 5), .2) * decay(.2, 26) * .4) for i in range(9)))


def meow():
    e = t(.8)
    return fade(tone(np.interp(e, [0, .2, .8], [420, 760, 380]), .8, "saw") * .5 + tone(np.interp(e, [0, .2, .8], [840, 1520, 760]), .8) * .3, .06, .25)


def horn(freqs=(110, 138, 165), sec=2.4):
    return fade(sum(tone(f, sec, "saw") for f in freqs) + noise(sec, .1) * .4, .12, .5)


def growl(freq=70, sec=1.6):
    e = t(sec)
    return fade((tone(freq + 14 * np.sin(2 * np.pi * 3 * e), sec, "saw") * .7 + noise(sec, .12) * .7) * (.65 + .35 * np.sin(2 * np.pi * 24 * e)), .1, .5)


def buzz(sec=.5, freq=130):
    return fade(tone(freq, sec, "square"))


def whoosh(sec=1.0):
    e = t(sec)
    return noise(sec, .35) * np.sin(np.pi * e / sec) ** 2


def quack():
    one = fade(tone(np.interp(t(.18), [0, .06, .18], [620, 760, 480]), .18, "saw") * (.6 + .4 * tone(90, .18)), .01, .05)
    return at(.62, (0, one), (.3, one * .8))
