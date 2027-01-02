"""Sounds of the sticks, the trowel and the riveter. Run: python kit.py <output folder>. Separate from sounds.py, whose dice nothing here touches."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

OUT = sys.argv[1]; SR = 44100; rng = np.random.default_rng(412)
T = lambda d: np.arange(int(d * SR)) / SR
def filt(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
def burst(d, lo, hi, a, dec): return filt(rng.standard_normal(int(d * SR)), lo, hi) * env(T(d), a, dec)
def thump(f0, f1, d, dec): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 10 / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .002, dec)
def metal(f, d, ratios, dec, bright=.8): t = T(d); return sum(bright ** i * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t / (dec / (1 + .5 * i))) for i, r in enumerate(ratios))
BAR, PLATE = (1, 2.76, 5.40, 8.93), (1, 1.52, 2.30, 2.92, 3.87, 4.61, 5.9)
def mix(*parts):
    y = np.zeros(max(int(at * SR) + len(x) for at, _, x in parts))
    for at, g, x in parts: i = int(at * SR); y[i:i + len(x)] += g * x
    return y
t = T(1.2); IR = filt(rng.standard_normal(len(t)) * np.exp(-t / .30), 180, 3200); IR[:int(.012 * SR)] = 0; IR /= np.sqrt((IR ** 2).sum())
def hall(x, wet, tail=.9): d = np.concatenate([x, np.zeros(int(tail * SR))]); return d + wet * fftconvolve(d, IR)[:len(d)]
def save(name, x, peak):
    x = x - x.mean(); x = np.tanh(x / np.abs(x).max() * 1.25); x = x / np.abs(x).max() * peak; n = int(.03 * SR); x[-n:] *= np.linspace(1, 0, n); x[:20] *= np.linspace(0, 1, 20)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

# An oak stick with a steel ball on a robot: a knock with a body, and a little of the plate it met
save('stick', hall(mix((0, 1.6, metal(310, .22, (1, 2.3, 3.9), .035, .6)), (0, 1.6, thump(210, 105, .22, .05)), (0, .9, burst(.06, 900, 4500, .0006, .009)), (0, .45, metal(560, .4, PLATE, .07))), .16), .8)
# The big blade: broad and dull
save('bash', hall(mix((0, 2.6, thump(150, 62, .4, .09)), (0, 1, metal(205, .8, PLATE, .17, .7)), (0, 1.0, burst(.10, 400, 2600, .001, .020)), (.02, .25, metal(470, .4, BAR, .06))), .26), .9)
# Compressed air lets go, the rivet leaves, the spring comes back
save('rivet', hall(mix((0, 2.2, thump(320, 70, .22, .045)), (0, 1.6, burst(.09, 700, 6500, .0005, .014)), (.012, .7, burst(.40, 2400, 9000, .004, .07)), (0, .5, metal(890, .3, BAR, .05)), (.13, .30, metal(640, .2, BAR, .03))), .22), .88)
save('rivet_hit', hall(mix((0, 1, metal(980, .5, PLATE, .08)), (0, 1.3, burst(.05, 1800, 9000, .0005, .008)), (0, .9, thump(260, 120, .12, .03))), .2), .7)
save('rivet_load', mix((0, 1, metal(720, .14, BAR, .020)), (0, .7, burst(.03, 1800, 7000, .0005, .005)), (.075, 1, metal(960, .14, BAR, .022)), (.075, .8, burst(.03, 2200, 8000, .0005, .005))), .5)
