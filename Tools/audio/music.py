"""Synthesises the music from nothing. Run: python music.py <output folder>
An original piece in D for plucked double bass, toms, struck iron, low brass and nervous strings, in five.
fight_a and fight_b have the same length and run locked together: b is the Mason's second stage."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, fftconvolve

SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(1957)
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)

# ---- instruments
def bass(m, d, hard=1.0):
    """Plucked string (Karplus-Strong) with a wooden body and a finger slap."""
    f = hz(m); n = int(d * SR); p = SR / f; k = int(p); fr = p - k; ex = np.zeros(n); b = rng.uniform(-1, 1, k); ex[:k] = filt(b, hi=700 + 2300 * hard)
    g = .9965; a = np.zeros(k + 3); a[0] = 1; w = .5; a[k] -= g * w * (1 - fr); a[k + 1] -= g * (w * fr + (1 - w) * (1 - fr)); a[k + 2] -= g * (1 - w) * fr
    x = lfilter([1], a, ex); t = T(d)[:n]; x = x / (np.abs(x).max() + 1e-9); body = filt(x, 70, 240); x = filt(x, hi=2600) + 1.2 * body
    return x * np.minimum((d - t) / .05, 1) * np.exp(-t / .9) + .25 * hard * filt(rng.standard_normal(n), 900, 3800) * np.exp(-t / .006)
def tom(f, d=.9, hard=1.0):
    t = T(d); fr = f * (1 + .55 * np.exp(-t * 32)); return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .22) + .35 * np.sin(2 * np.pi * np.cumsum(fr * 1.59) / SR) * np.exp(-t / .09) + .5 * hard * filt(rng.standard_normal(len(t)), 250, 2600) * np.exp(-t / .016)
def iron(f, d=1.4, dec=.3):
    t = T(d); return sum(.82 ** i * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t / (dec / (1 + .55 * i))) for i, r in enumerate((1, 1.52, 2.31, 2.92, 3.87, 4.63, 5.9, 7.2))) + 1.2 * filt(rng.standard_normal(len(t)), 1500, 8000) * np.exp(-t / .008)
def tick(f=2600): t = T(.06); return np.sin(2 * np.pi * f * t) * np.exp(-t / .006) + .6 * filt(rng.standard_normal(len(t)), 3000, 9000) * np.exp(-t / .004)
def shaker(d=.12, a=.03): t = T(d); return filt(rng.standard_normal(len(t)), 4200, 11000) * env(t, a, .03)
def voices(m, d, n, spread, harm, roll):
    """A section: n slightly different players on one note, as a left and right pair."""
    t = T(d); out = np.zeros((len(t), 2))
    for i in range(n):
        v = 1 + spread * rng.uniform(-1, 1) + .0035 * np.sin(2 * np.pi * rng.uniform(4.6, 5.8) * t + rng.uniform(0, 6)) * np.minimum(t / .5, 1); ph = 2 * np.pi * hz(m) * np.cumsum(v) / SR + rng.uniform(0, 6)
        x = sum(np.sin(ph * k) / k ** roll for k in range(1, harm) if hz(m) * k < 12000); p = (i + .5) / n; out += np.stack([x * np.cos(p * np.pi / 2), x * np.sin(p * np.pi / 2)], 1)
    return out / n
def both(f, x): return np.stack([f(x[:, 0]), f(x[:, 1])], 1)
def brass(m, d, bite=1.0, swell=False):
    t = T(d); x = voices(m, d, 4, .003, 22, .75); dark = both(lambda c: filt(c, hi=hz(m) * 3.2), x); bright = both(lambda c: filt(c, 120, 3400), x)
    b = (t / d) ** 2.2 if swell else np.minimum(t / .045, 1) * np.exp(-t / (.30 + .2 * d)); a = (t / d) ** 1.3 * np.minimum((d - t) / .05, 1) if swell else np.minimum(t / .03, 1) * np.minimum((d - t) / .09, 1)
    return (dark * .8 + bright * b[:, None] * bite) * a[:, None]
def strings(m, d, trem=0.0, rate=11.0, swell=False, hi=5200):
    t = T(d); x = both(lambda c: filt(c, 180, hi), voices(m, d, 7, .005, 30, 1.0)); a = np.minimum(t / (.9 * d if swell else .12), 1) ** (1.6 if swell else 1) * np.minimum((d - t) / (.06 if swell else .2), 1)
    if trem: a = a * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * rate * t)) ** .7)
    return x * a[:, None]
def spic(m, acc=1.0): x = strings(m, .22, hi=6500); t = T(.22); return x * (np.minimum(t / .006, 1) * np.exp(-t / .055))[:, None] * acc

# ---- desk
_ir = None
def room(x, wet, tail=3.2):
    global _ir
    if _ir is None: t = T(tail); _ir = np.stack([filt(rng.standard_normal(len(t)) * np.exp(-t / .62), 160, 4200) for _ in range(2)], 1); _ir[:int(.018 * SR)] = 0; _ir /= np.sqrt((_ir ** 2).sum(0))
    y = np.concatenate([x, np.zeros((int(tail * SR), 2))]); return y + wet * np.stack([fftconvolve(y[:, c], _ir[:, c])[:len(y)] for c in (0, 1)], 1)
class Song:
    def __init__(s, secs): s.n = int(round(secs * SR)); s.dry = np.zeros((s.n + 8 * SR, 2)); s.wet = np.zeros_like(s.dry)
    def add(s, at, g, x, pan=0.0, send=.25):
        if x.ndim == 1: p = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(p), x * np.sin(p)], 1) * 1.2
        i = int((at + .004 * rng.random()) * SR); x = x[:len(s.dry) - i]; s.dry[i:i + len(x)] += g * x; s.wet[i:i + len(x)] += g * send * x
    def done(s):
        y = s.dry + (room(s.wet, 1.0)[:len(s.dry)] - s.wet); out = y[:s.n].copy(); k = 0
        while (k + 1) * s.n < len(y): k += 1; tail = y[k * s.n:(k + 1) * s.n]; out[:len(tail)] += tail      # the tail folds onto the start: no seam
        return out
def save(name, x, rms, drive=1.0, low=.5):
    """low: how much of the deep end stays, so small speakers keep the tune."""
    if low < 1: pre = np.concatenate([x[-SR:], x]); x = np.stack([filt(pre[:, c], lo=38) - (1 - low) * filt(filt(pre[:, c], lo=38), hi=105, o=1) for c in (0, 1)], 1)[SR:]
    x = x - x.mean(0); x = x / np.sqrt((x ** 2).mean()) * rms; x = np.tanh(x * drive) / drive; pk = np.abs(x).max(); x = x * min(1, .95 / pk)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, f'{len(x) / SR:.2f}s rms {20 * np.log10(np.sqrt((x ** 2).mean())):.1f} dB peak {np.abs(x).max():.2f}')

# ---- before the fight: a held breath. Low D, strings that never settle, iron far away, a slow heart
n = 48.0; s = Song(n)
for at, m in ((0, 26), (12, 26), (24, 25), (36, 26)): s.add(at, .34, voices(m, 14, 5, .004, 12, .8) * (np.sin(np.pi * T(14) / 14) ** .7)[:, None], send=.3)
for at, m, d in ((3, 62, 9), (9.5, 63, 8), (16, 69, 9), (22, 68, 9), (29, 62, 8), (34, 61, 9), (40, 74, 7)): s.add(at, .30, strings(m, d, .35, 6.5, hi=2600) * np.sin(np.pi * T(d) / d)[:, None], send=.9)
for at, m, d in ((7, 87, 5), (19.5, 86, 6), (31, 88, 5), (43, 87, 4.5)): s.add(at, .085, strings(m, d, .6, 9, hi=7000) * np.sin(np.pi * T(d) / d)[:, None], send=1.2)
for at in np.arange(0, n, 4.0): s.add(at, .34, tom(44, 1.2, .1), send=.5); s.add(at + .42, .20, tom(41, 1.2, .1), send=.5)
for at, f, p in ((5.6, 196, -.7), (14.3, 147, .8), (21.1, 233, -.3), (33.4, 165, .6), (41.7, 185, -.8)): s.add(at, .12, filt(iron(f, 2.6, .8), hi=1800), p, 1.8)
for at, m in ((10.8, 38), (11.5, 39), (26.8, 38), (27.5, 44), (38.8, 38), (39.5, 37)): s.add(at, .34, bass(m, 2.2, .3), send=.4)
save('dread', s.done(), .085, 1, .35)

# ---- the fight, in five (3+2): bars of 10 eighths
BPM = 152; E = 30 / BPM; BAR = 10 * E; BARS = 24
ROOT = [0, 0, 0, 1, 0, 0, 3, 1,  0, 0, 0, 1, 5, 5, 6, 1,  -2, -2, 0, 0, 1, 1, 6, 7]                                  # steps above D
RIFF = [(0, 0, 1), (2, 0, .6), (3, 12, .8), (5, 1, .7), (6, 0, 1), (8, 6, .8), (9, 5, .6)]                              # eighth, step, weight
RIFF2 = [(0, 0, 1), (1, 0, .5), (3, 12, .9), (4, 11, .6), (6, 6, 1), (7, 5, .6), (8, 1, .8), (9, 0, .5)]
a = Song(BARS * BAR); b = Song(BARS * BAR)
for bar in range(BARS):
    at = bar * BAR; r = 38 + ROOT[bar]; fill = bar % 8 == 7; low = r - 12 if r - 12 >= 26 else r
    for e, st, w in (RIFF2 if bar % 4 == 3 else RIFF): a.add(at + e * E, .62 * w, bass(r - 12 + st if r - 12 + st >= 28 else r + st, .55, w), -.08, .10)
    for e, f, w in ((0, 58, 1), (3, 72, .55), (6, 58, .9), (9, 84, .45)) + (((7, 96, .6), (7.5, 88, .6), (8, 78, .7), (8.5, 70, .8), (9.5, 64, .9)) if fill else ()): a.add(at + e * E, .62 * w, tom(f, .9, w), (f - 70) / 60, .22)
    for e in range(10): a.add(at + e * E, .050 if e % 2 else .075, shaker(), .45, .1)
    for e in (2, 4, 7, 9): a.add(at + e * E, .050, tick(2300 if e % 2 else 2900), -.5, .3)
    a.add(at + 6 * E, .085, iron(311 if bar % 2 else 262), .3, .55)                                                   # the Mason's hammer on the second beat group
    if bar % 2 == 0: a.add(at, .42, brass(low, 3.0 * E, .7), send=.35); a.add(at + 6 * E, .30, brass(low + 1, 1.6 * E, .9), send=.35)
    elif bar % 8 == 5: a.add(at, .30, brass(low, 9.5 * E, 1.0, True), send=.4)
    if bar >= 8:                                                                                                       # strings creep in above
        m = r + 24; a.add(at, .24, strings(m, BAR * .98, .75, 1 / (2 * E), hi=3600), send=.45); a.add(at, .18, strings(m + (13 if bar % 2 else 6), BAR * .98, .75, 1 / (2 * E), hi=3600), send=.45)
    # second stage: everything doubles its step
    for e in range(20): st = (0, 0, 1, 0, 6, 0, 5, 0, 1, 0)[e % 10]; b.add(at + e * E / 2, 1.15 * (1 if e in (0, 6, 12, 16) else .6), spic(r + 24 + st), send=.28)
    for e, f, w in ((0, 50, 1), (1.5, 62, .6), (3, 50, .8), (4.5, 62, .6), (6, 50, 1), (7, 74, .5), (8, 62, .8), (9, 74, .7), (9.5, 84, .6)): b.add(at + e * E, .30 * w, tom(f, .8, 1.2), (62 - f) / 50, .25)
    for e in (3, 8): b.add(at + e * E, .11, iron(392 if e == 3 else 440, 1.0, .18), -.4 if e == 3 else .5, .5)
    for e in (0, 3, 6): b.add(at + e * E, .62 if e else .85, sum(brass(low + 12 + k, 1.3 * E, 1.25) for k in ((0, 6, 11) if e == 6 else (0, 1, 7))) / 2, send=.4)
    if bar % 4 == 3: b.add(at, .34, strings(r + 36, BAR, .5, 1 / E, True, 7000) + strings(r + 37, BAR, .5, 1 / E, True, 7000), send=.6)
    if bar % 4 == 2: b.add(at + 4 * E, .7, brass(low + 7, 6 * E, 1.3, True), send=.45)
    if bar % 8 == 0: t = T(3.0); b.add(at, .16, filt(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .7), .2, .6)
save('fight_a', a.done(), .115, 1.2); save('fight_b', b.done(), .085, 1.2)

# ---- it goes down: one chord that lets go, and the room again
s = Song(9); s.add(0, .9, tom(40, 1.6, .6), send=.6); s.add(0, .30, iron(98, 4, 1.4), send=1)
for m in (26, 38, 45, 53): s.add(0, .30, voices(m, 7, 5, .004, 12, 1.1) * np.exp(-T(7) / 1.9)[:, None] * np.minimum(T(7) / .05, 1)[:, None], send=.5)
for m in (62, 69, 77): s.add(1.2, .07, strings(m, 6, 0, hi=2400) * np.sin(np.pi * T(6) / 6)[:, None], send=.8)
x = s.done(); x[-SR:] *= np.linspace(1, 0, SR)[:, None]; save('release', x, .09)

# ---- the dead loudspeaker in the wall: mains hum, crackle, a loose wire
n = 11; t = T(n); h = sum(np.sin(2 * np.pi * 50 * k * t) / k for k in (2, 3, 5, 9)) * (.6 + .4 * np.sin(2 * np.pi * 2 * t / n)); c = np.zeros(len(t))
for i in rng.integers(0, len(t) - 900, 150): L = int(rng.uniform(30, 800)); c[i:i + L] += rng.uniform(.2, 1.4) * rng.standard_normal(L) * np.linspace(1, 0, L)
x = filt(h * .5 + filt(c, 700, 5000) * 1.6, 90, 5200); x[:2000] *= np.linspace(0, 1, 2000); x[-2000:] *= np.linspace(1, 0, 2000); save('static', np.stack([x, x], 1), .08)
