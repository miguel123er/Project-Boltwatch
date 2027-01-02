"""The clockwork float on City Hall's steps rolling aside: the brake lets go, teeth tick by, the wheels rumble, and its music box plays the parade's march once more, slower and slower.
Run: python float.py <output folder>. Its times are those in Float.cs: the spring bites at .9 s and has run down at 6.6 s."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; OUT = sys.argv[1]; rng = np.random.default_rng(1951); START, LONG, END = .9, 6.6, 9.4
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
t = T(END); x = np.zeros(len(t)); u = np.clip((t - START) / (LONG - START), 0, 1); s = np.where(u < .18, u * u / .36, u - .09 - (u - .18) ** 2 * .5); s /= s[-1]; v = np.gradient(s, t); v /= v.max()
def add(at, g, y): i = int(at * SR); y = y[:len(x) - i]; x[i:i + len(y)] += g * y
def when(k): return float(t[np.searchsorted(s, k)])
def metal(f, d, ratios, dec, bright=.8): q = T(d); return sum(bright ** i * np.sin(2 * np.pi * f * r * q + rng.uniform(0, 6)) * np.exp(-q / (dec / (1 + .5 * i))) for i, r in enumerate(ratios) if f * r < SR * .45) * np.minimum(q / .001, 1)
PLATE = (1, 1.52, 2.30, 2.92, 3.87, 4.61, 5.9)
def knock(f, dec, hard): q = T(.3); return np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-q * 60))) / SR) * np.exp(-q / dec) + hard * filt(rng.standard_normal(len(q)), 500, 3200) * np.exp(-q / .010)
def creak(d, f0, f1):
    """Dry wood under load: a saw of little slips, its pitch sliding."""
    q = T(d); f = np.linspace(f0, f1, len(q)) * (1 + .06 * np.sin(2 * np.pi * 3.1 * q + rng.uniform(0, 6))); ph = np.cumsum(f) / SR; y = (ph % 1 < .12) * rng.uniform(.6, 1, int(ph[-1]) + 2)[ph.astype(int)]; return filt(filt(y, 380, 2400), 300) * np.sin(np.pi * q / d) ** .6
def box(m, d=1.8):
    """One tooth of a music box that has stood in the sea air for twenty-five years: bright, thin and a little flat."""
    f = 440 * 2 ** ((m - 69) / 12) * (1 + rng.normal(-.004, .006)); q = T(d); y = sum(a * np.sin(2 * np.pi * f * r * q) * np.exp(-q / e) for r, a, e in ((1, 1, .55), (2.01, .35, .30), (5.4, .22, .07), (8.9, .10, .03))); return y * np.minimum(q / .0015, 1)

# the brake lets go, the whole frame shakes, the spring bites
add(.02, .9, knock(96, .09, .9)); add(.02, .30, metal(240, 1.2, PLATE, .30)); [add(a, g, knock(rng.uniform(150, 210), .03, .5)) for a, g in zip(np.linspace(.18, .86, 9), np.linspace(.12, .34, 9))]; add(.25, .55, creak(.75, 34, 92)); add(.9, .8, knock(70, .12, .5))
# wheels on flagstones, with a bump at every joint
x += filt(rng.standard_normal(len(t)), 45, 240) * v ** .8 * .7 * (1 + .35 * np.sin(2 * np.pi * s * 9)); [add(when(k), .30 * v[np.searchsorted(s, k)] + .08, knock(rng.uniform(62, 84), .05, .25)) for k in np.linspace(.05, .97, 13)]
# the ratchet: as many teeth as the key has turns
for k in np.linspace(.004, .996, 118): a = when(k); add(a, .10 + .12 * v[np.searchsorted(s, k)], metal(rng.uniform(1750, 1950), .05, PLATE, .010) + .6 * knock(620, .006, .8)[:int(.05 * SR)])
add(2.6, .28, creak(1.3, 60, 38)); add(5.2, .45, creak(1.5, 52, 21)); add(6.62, .35, knock(80, .07, .4))
# the march, one note for every stretch of the way, so it slows down with the wheels. The last note comes late
TUNE = [74, 77, 81, 81, 79, 77, 76, 74, 77, 81, 86, 84, 82, 81, 79]
for k, m in zip(np.linspace(.06, .985, len(TUNE)), TUNE): a = when(k); add(a, .34, box(m)); m in (74, 81, 86) and add(a + .004, .14, box(m - 12))
add(7.5, .30, box(74, 1.9)); add(7.504, .14, box(62, 1.9))
# a stone front behind it
q = T(1.1); ir = filt(rng.standard_normal(len(q)) * np.exp(-q / .28), 200, 3000); ir[:int(.02 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); x = x + .22 * fftconvolve(x, ir)[:len(x)]; x = filt(x, 40); x = np.tanh(x / np.abs(x).max() * 1.5) / np.tanh(1.5) * .86; n = int(.5 * SR); x[-n:] *= np.linspace(1, 0, n)
with wave.open(os.path.join(OUT, 'float.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
print('float.wav', len(x) / SR, 's, rms', round(float(np.sqrt((x ** 2).mean())), 3))
