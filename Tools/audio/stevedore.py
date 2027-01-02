"""The Stevedore's own sounds, made from nothing like all the others. Run: python stevedore.py <output folder>
crane_horn: the two-tone horn a quay crane sounds before it moves. winch: the hoist motor running up. slew: the house turning on its ring.
chain_out: rope and block paying out. hook_land: a quarter of a ton of forged steel on stone. hook_ring: the hook struck with a wrench.
rope_creak: wire rope under load. rope_snap: the rope letting go. rail_step: a bogie set down on the quay."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(1953)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
noise = lambda d: rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
def sweep(f0, f1, d, k=1.0): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * k / d * 4); return np.sin(2 * np.pi * np.cumsum(f) / SR)
def metal(f, d, ratios, decay, bright=.8):
    t = T(d); return sum(bright ** i * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t / (decay / (1 + .5 * i))) for i, r in enumerate(ratios))
BAR, PLATE, BELL = (1, 2.76, 5.40, 8.93), (1, 1.52, 2.30, 2.92, 3.87, 4.61, 5.9), (1, 2.0, 2.41, 3.01, 4.17, 5.43)
def mix(*parts):
    n = max(int(at * SR) + len(x) for at, _, x in parts); y = np.zeros(n)
    for at, g, x in parts: i = int(at * SR); y[i:i + len(x)] += g * x
    return y
_ir = None
def hall(x, wet=.25, tail=1.5):
    """Open water all round: a longer, thinner tail than the rooms have."""
    global _ir
    if _ir is None: t = T(2.4); _ir = filt(rng.standard_normal(len(t)) * np.exp(-t / .55), 220, 2600); _ir[:int(.03 * SR)] = 0; _ir /= np.sqrt((_ir ** 2).sum())
    d = np.concatenate([x, np.zeros(int(tail * SR))]); return d + wet * fftconvolve(d, _ir)[:len(d)]
def save(name, x, peak=.85):
    x = x - x.mean(); x = np.tanh(x / np.abs(x).max() * 1.25); x = x / np.abs(x).max() * peak; n = int(.03 * SR); x[-n:] *= np.linspace(1, 0, n); x[:40] *= np.linspace(0, 1, 40)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
def thump(f0, f1, d, dec): t = T(d); return sweep(f0, f1, d, 2.5) * env(t, .002, dec)
def burst(d, lo, hi, a, dec): return filt(noise(d), lo, hi) * env(T(d), a, dec)
def horn(f, d):
    t = T(d); v = 1 + .004 * np.sin(2 * np.pi * 4.1 * t); ph = 2 * np.pi * f * np.cumsum(v) / SR
    return sum(np.sin(ph * k) / k ** .7 for k in range(1, 14)) * np.minimum(t / .08, 1) * np.minimum((d - t) / .25, 1)

# two low notes a tritone apart, the second a little late, as from two worn diaphragms
save('crane_horn', hall(filt(mix((0, 1, horn(73.4, 1.5)), (.06, .85, horn(103.8, 1.45)), (0, .5, burst(1.5, 700, 2600, .05, .5))), 60, 1900), .35, 2.2), .9)
# the hoist: a motor that runs up, gear whine on top, a ratchet pawl clicking faster and faster
t = T(1.3); f = 70 + 150 * np.minimum(t / .9, 1) ** 1.3; ph = 2 * np.pi * np.cumsum(f) / SR; pawl = (np.sin(ph * .25) > .96).astype(float)
save('winch', hall(filt((np.sin(ph) + .5 * np.sign(np.sin(ph * 2)) + .3 * np.sin(ph * 7.03)) * env(t, .12, .9) + 1.6 * filt(pawl * noise(1.3), 1500, 6000) * env(t, .05, .8), 70, 5200), .2), .6)
# slewing: a long groan of dry steel on steel, with the ring's teeth ticking under it
t = T(1.5); f = 58 + 16 * np.sin(2 * np.pi * .7 * t); groan = filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (1 + .6 * filt(noise(1.5), None, 30) * 6), 90, 900) * np.minimum(t / .25, 1) * np.minimum((1.5 - t) / .4, 1)
teeth = mix(*[(i * .085, .5 + .5 * rng.random(), metal(float(rng.uniform(700, 1100)), .06, BAR, .012)) for i in range(16)])
save('slew', hall(mix((0, 1, groan), (.05, .35, teeth), (0, .5, filt(noise(1.5), 2500, 5200) * env(t, .3, .5) * (1 + np.sin(2 * np.pi * 9 * t)))), .3), .6)
# rope paying out: the block's sheave rattling, a falling whirr
t = T(.8); f = 900 * np.exp(-t * 1.6) + 240; whirr = filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .4 + noise(.8), 400, 4200) * env(t, .02, .35)
save('chain_out', mix((0, 1, whirr), *[(i * .05, .6, metal(float(rng.uniform(1300, 2400)), .05, BAR, .010)) for i in range(12)]), .55)
# the hook on stone: a deep thud, the forging ringing low, grit thrown
save('hook_land', hall(mix((0, 5, thump(100, 26, 1.1, .26)), (0, 1.6, metal(148, 1.8, BELL, .55, .75)), (0, 1.0, metal(392, .9, BAR, .2)), (0, 2.0, burst(.4, 120, 1500, .002, .08)), (.03, .8, burst(.9, 1500, 5000, .01, .22))), .4, 2), .95)
# the hook struck: a cracked bell
save('hook_ring', hall(mix((0, 1, metal(262, 2.2, BELL, .7, .8)), (0, .7, metal(277, 1.9, BELL, .55, .7)), (0, .8, metal(1040, .7, BAR, .14)), (0, 1.6, burst(.05, 1800, 8000, .0005, .010)), (0, 1.8, thump(200, 70, .25, .06))), .4, 2), .9)
# wire rope under load: a rising creak in three jerks
t = T(.7); f = 240 + 330 * (t / .7) ** 2; jerk = (np.sin(2 * np.pi * 4.3 * t) > -.2) * 1.0
save('rope_creak', hall(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .03 * filt(noise(.7), None, 60) * 8)) / SR)) * jerk, 500, 3600) * env(t, .1, .4), .25), .45)
# the rope lets go: a whip crack, strands singing, the loose end falling
save('rope_snap', hall(mix((0, 3, burst(.05, 2000, 10000, .0003, .008)), (0, 2.5, thump(320, 60, .3, .05)), (.01, 1, metal(660, 1.1, BAR, .26, .7)), (.02, .8, metal(985, .9, BAR, .2, .6)), (.05, .8, burst(.7, 600, 3000, .02, .2))), .45, 2), .95)
# a bogie set down: wheel flanges on stone, the frame knocking
save('rail_step', hall(mix((0, 3, thump(82, 34, .5, .11)), (0, 1.0, burst(.12, 250, 1800, .002, .03)), (.012, .5, metal(230, .5, PLATE, .10)), (.05, .35, metal(1400, .12, BAR, .03))), .3), .8)
print('written', len([f for f in os.listdir(OUT) if f.endswith('.wav')]))
