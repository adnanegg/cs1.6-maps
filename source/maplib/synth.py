"""Small sound synthesiser. Writes 16-bit mono wav files that GoldSrc can play and loop."""
import struct
import numpy as np

RATE = 22050
rng = np.random.default_rng(7)


def t(sec):
    return np.arange(int(sec * RATE)) / RATE


def tone(freq, sec, shape="sin"):
    """freq is a number or an array of instantaneous frequencies."""
    ph = np.cumsum(np.broadcast_to(np.asarray(freq, float), t(sec).shape)) / RATE
    if shape == "sin":
        return np.sin(2 * np.pi * ph)
    return 2 * (ph % 1) - 1 if shape == "saw" else np.sign(np.sin(2 * np.pi * ph))


def noise(sec, low=0.2):
    """Noise through a one-pole low-pass; low near 0 is dull, 1 is white."""
    x, out, y = rng.uniform(-1, 1, len(t(sec))), np.zeros(len(t(sec))), 0.0
    for i, v in enumerate(x):
        y += low * (v - y)
        out[i] = y
    return out / np.abs(out).max()


def fade(x, a=0.01, b=0.05):
    n, k = max(int(a * RATE), 1), max(int(b * RATE), 1)
    x = x.copy()
    x[:n] *= np.linspace(0, 1, n)
    x[-k:] *= np.linspace(1, 0, k)
    return x


def decay(sec, rate):
    return np.exp(-t(sec) * rate)


def at(total, *parts):
    """Mix (start second, samples) parts into one sound."""
    out = np.zeros(int(total * RATE))
    for start, x in parts:
        i = int(start * RATE)
        x = x[:len(out) - i]
        out[i:i + len(x)] += x
    return out


def write(folder, sounds):
    """sounds = {name: (samples, loops)}. Returns the file names."""
    folder.mkdir(parents=True, exist_ok=True)
    names = []
    for name, (x, loop) in sounds.items():
        pcm = (x / np.abs(x).max() * 0.85 * 32767).astype("<i2").tobytes()
        chunks = b"fmt " + struct.pack("<IHHIIHH", 16, 1, 1, RATE, RATE * 2, 2, 16)
        if loop:    # the engine loops any wav with a cue point
            chunks += b"cue " + struct.pack("<II", 28, 1) + struct.pack("<II4sIII", 1, 0, b"data", 0, 0, 0)
        chunks += b"data" + struct.pack("<I", len(pcm)) + pcm
        (folder / f"{name}.wav").write_bytes(b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks)
        names.append(f"{name}.wav")
    return names
