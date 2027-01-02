"""Synthesises every sound in the game from nothing. Run: python sounds.py <output folder>"""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(2070)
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
    global _ir
    if _ir is None: t = T(1.9); _ir = filt(rng.standard_normal(len(t)) * np.exp(-t / .42), 180, 3200); _ir[:int(.012 * SR)] = 0; _ir /= np.sqrt((_ir ** 2).sum())
    d = np.concatenate([x, np.zeros(int(tail * SR))]); return d + wet * fftconvolve(d, _ir)[:len(d)]
def save(name, x, peak=.85, loop=False):
    x = x - x.mean(); x = np.tanh(x / np.abs(x).max() * 1.25); x = x / np.abs(x).max() * peak
    if not loop: n = int(.03 * SR); x[-n:] *= np.linspace(1, 0, n); x[:40] *= np.linspace(0, 1, 40)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

def thump(f0, f1, d, dec): t = T(d); return sweep(f0, f1, d, 2.5) * env(t, .002, dec)
def burst(d, lo, hi, a, dec): return filt(noise(d), lo, hi) * env(T(d), a, dec)
def whoosh(d, lo, hi, peak):
    t = T(d); e = np.exp(-((t - peak * d) / (.17 * d)) ** 2); x = noise(d); a, b = filt(x, lo, hi), filt(x, lo * 2, hi * 2); m = e; return (a * (1 - m) + b * m) * e

save('whoosh', whoosh(.34, 500, 1800, .5), .5); save('whoosh_heavy', whoosh(.5, 260, 1100, .5), .7); save('whoosh_big', mix((0, 1, whoosh(.8, 110, 520, .45)), (0, .5, whoosh(.8, 50, 160, .5))), .85)
save('hit', hall(mix((0, 1, metal(410, .5, PLATE, .10)), (0, 1.3, burst(.12, 900, 5000, .001, .018)), (0, 2.0, thump(190, 75, .25, .06))), .18))
save('hit_heavy', hall(mix((0, 1, metal(240, .9, PLATE, .20)), (0, 1.5, burst(.2, 500, 4000, .001, .03)), (0, 3.4, thump(150, 42, .5, .12))), .28), .95)
save('clank', hall(mix((0, 1, metal(620, .6, BAR, .12)), (0, 1, burst(.08, 1500, 6000, .001, .012)), (0, 1.8, thump(170, 80, .2, .05))), .2))
save('parry', hall(mix((0, 1, metal(1180, 1.6, BELL, .50, .7)), (0, .7, metal(1770, 1.2, BELL, .32, .6)), (0, 1.5, burst(.06, 2500, 9000, .0005, .010)), (0, 2, thump(220, 70, .3, .08))), .4), .9)
save('guard', mix((0, 1, burst(.10, 500, 2200, .004, .02)), (.02, .4, metal(520, .2, BAR, .04))), .4)
save('break', hall(mix((0, 1, metal(330, .7, PLATE, .14)), (0, 2.5, thump(130, 45, .4, .11)), (.05, 1, burst(.4, 300, 1500, .01, .10))), .25))
save('slam', hall(mix((0, 5, thump(95, 28, 1.0, .24)), (0, 2.2, burst(.5, 80, 900, .002, .09)), (0, 1.0, burst(.25, 1200, 5000, .001, .03)), (.05, .5, sum(np.pad(burst(.07, 900, 3800, .001, .012), (int(rng.uniform(0, .5) * SR), 0))[:int(.6 * SR)] if False else np.concatenate([np.zeros(i), burst(.07, 900, 3800, .001, .012), np.zeros(int(.7 * SR) - i - int(.07 * SR))]) for i in (rng.uniform(0, .6, 14) * SR).astype(int)))), .35), .97)
save('tamp', hall(mix((0, 3, thump(105, 48, .4, .09)), (0, 1.2, burst(.12, 300, 2200, .001, .025))), .35), .8)
save('tread', hall(mix((0, 3, thump(85, 38, .45, .10)), (0, .9, burst(.12, 200, 1400, .002, .03)), (.01, .25, metal(190, .4, PLATE, .08))), .25), .8)
save('kneel', hall(mix((0, 4, thump(90, 30, .8, .18)), (0, 1, metal(140, 1.0, PLATE, .25)), (.02, 1.4, burst(.4, 150, 1800, .002, .08))), .35), .95)
save('step', mix((0, 1, burst(.09, 250, 1500, .002, .016)), (0, .8, thump(150, 90, .08, .02)), (.045, .35, burst(.06, 600, 2500, .004, .012))), .5)
t = T(.45); save('splash', filt(noise(.45), 500, 3800) * env(t, .012, .09) * (1 + .5 * np.sin(2 * np.pi * 23 * t)), .5)
save('roll', mix((0, 1, burst(.35, 150, 900, .06, .09)), (.18, .9, burst(.25, 200, 1200, .03, .06)), (.2, .6, thump(110, 60, .2, .05))), .55)
save('skid', hall(filt(noise(.9), 250, 1600) * env(T(.9), .03, .25) * (1 + .6 * np.sign(np.sin(2 * np.pi * 31 * T(.9)))), .2), .7)
save('hurt', mix((0, 2.4, thump(150, 55, .3, .08)), (0, 1, burst(.15, 300, 1700, .001, .03)), (0, .4, burst(.3, 120, 500, .01, .08))), .85)
t = T(1.1); cork = mix((0, 1, thump(500, 900, .05, .01)), (.18, .5, sum(np.concatenate([np.zeros(int(k * .17 * SR)), np.sin(2 * np.pi * (260 + 60 * k) * T(.11) + 6 * np.sin(2 * np.pi * 17 * T(.11))) * env(T(.11), .02, .04), np.zeros(int((3 - k) * .17 * SR))]) for k in range(4)))); save('drink', cork, .5)
click = lambda f: mix((0, 1, metal(f, .09, BAR, .015)), (0, 1, burst(.03, 2000, 7000, .0005, .004)))
save('drum', hall(mix((0, 3, thump(128, 72, .5, .13)), (0, 1.0, burst(.09, 180, 1500, .001, .018)), (.004, .35, metal(150, .3, PLATE, .05))), .28), .8); save('boom', hall(mix((0, 6, thump(88, 30, 1.5, .38)), (0, 1.6, burst(.3, 60, 900, .002, .07)), (.0, 1.2, thump(170, 64, .5, .12)), (.03, .7, burst(1.1, 90, 420, .03, .32))), .42, 2.0), .95)
save('ratchet', hall(mix(*[(i * .042, 1 - .08 * i, click(900 + 30 * i)) for i in range(6)], (.0, 1.0, filt(noise(.35), 180, 700) * env(T(.35), .1, .09)), (.25, 1.4, thump(140, 70, .2, .05))), .2), .8)
save('pop', hall(mix((0, 1.5, metal(520, 1.4, PLATE, .35)), (0, 3, thump(240, 50, .5, .12)), (0, 2, burst(.1, 1500, 8000, .0005, .015)), (.03, 1.2, burst(1.0, 2500, 9000, .01, .28))), .35), .95)
save('plate', hall(mix((0, 1, metal(310, 1.3, PLATE, .34)), (0, .8, burst(.08, 1000, 5000, .0005, .012)), (0, 1, thump(160, 90, .2, .05))), .35), .8)
save('steam', filt(noise(1.1), 2200, 9000) * env(T(1.1), .03, .30), .5)
t = T(1.0); f = 90 + 190 * np.minimum(t / .55, 1) ** 1.5; ph = 2 * np.pi * np.cumsum(f) / SR; save('servo', hall(filt((np.sin(ph) + .5 * np.sign(np.sin(ph * 2)) + .3 * np.sin(ph * 7.1)) * env(t, .05, .32) + .3 * burst(1.0, 800, 2600, .05, .2), 90, 2600), .2), .6)
def horn(f, d): t = T(d); v = 1 + .006 * np.sin(2 * np.pi * 5.3 * t); return sum(np.sin(2 * np.pi * f * k * np.cumsum(v) / SR) / k ** .8 for k in range(1, 12)) * np.minimum(t / .05, 1) * np.minimum((d - t) / .18, 1)
save('horn', hall(filt(mix((0, 1, horn(98, 1.15)), (0, .8, horn(116.5, 1.15)), (.02, .6, horn(146.8, 1.1)), (0, .8, burst(1.1, 900, 3000, .03, .3))), 90, 2100), .4), .9)
t = T(1.1); g = (1 - .5 * np.minimum(t / .9, 1)); save('stagger', hall(mix((0, 1.6, metal(210, .9, PLATE, .2)), (.05, 1, filt(np.sign(np.sin(2 * np.pi * np.cumsum(260 * g) / SR)) * (np.sin(2 * np.pi * 19 * t) > -.2), 120, 1900) * env(t, .02, .4)), (.1, 1.2, burst(.9, 1800, 7000, .05, .25))), .3), .85)
t = T(2.6); f = 210 * np.exp(-t * 1.25) + 18; save('powerdown', hall(filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + .6 * np.sin(2 * np.pi * np.cumsum(f * 3.02) / SR), 30, 1100) * env(t, .02, 1.0), .35), .7)
t = T(4.2); rumble = filt(noise(4.2), 45, 420) * np.minimum(t / .3, 1) * np.minimum((4.2 - t) / .4, 1); save('gate', hall(mix((0, 1, rumble), (0, .8, thump(90, 35, .6, .15)), *[(.25 + .31 * i, .18, metal(240, .3, PLATE, .05)) for i in range(12)], (4.0, 1.2, thump(80, 30, .7, .17))), .3), .7)
t = T(3.4); save('lost', hall(filt(sum(np.sin(2 * np.pi * f * t * (1 - .004 * t)) / (i + 1) ** .5 for i, f in enumerate((65.4, 77.8, 98, 155.6))) * env(t, .5, 1.1), 50, 1200), .5), .6)


def loopify(x, n):
    """Folds the tail back onto the start so the loop has no seam."""
    y = x[:n].copy(); tail = x[n:2 * n]; y[:len(tail)] += tail; return y


# The hall itself: low air, far water, single drips
n = 24 * SR; base = filt(noise(26), 60, 300) * .5 + filt(noise(26), 400, 1100) * .06; lfo = 1 + .4 * np.sin(2 * np.pi * np.arange(len(base)) / (8 * SR)); drips = np.zeros(len(base))
for at in rng.uniform(.5, 22, 17): d = T(.16); f = rng.uniform(900, 1700); i = int(at * SR); drips[i:i + len(d)] += rng.uniform(.3, 1) * np.sin(2 * np.pi * np.cumsum(f * (1 + .5 * np.exp(-d * 60))) / SR) * env(d, .002, .025)
a = base * lfo; fade = np.linspace(0, 1, 2 * SR); a[:2 * SR] = a[:2 * SR] * fade + a[n:n + 2 * SR] * (1 - fade); save('air', a[:n] + loopify(hall(drips, .9, 1.5), n) * .9, .5, True)

# Jazz for a broken loudspeaker: an original slow ballad in C minor
BPM = 69; B = 60 / BPM; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
CH = [(36, (51, 55, 58, 62)), (41, (51, 56, 60, 63)), (34, (50, 56, 60, 65)), (39, (50, 55, 58, 65)), (44, (51, 55, 60, 63)), (38, (53, 56, 60, 65)), (43, (53, 56, 59, 63)), (36, (51, 55, 58, 62))]
def pluck(m, d): t = T(d); return (np.sin(2 * np.pi * hz(m) * t) + .35 * np.sin(4 * np.pi * hz(m) * t) * np.exp(-t * 6)) * env(t, .008, .5)
def vibe(m, d): t = T(d); return (np.sin(2 * np.pi * hz(m) * t) + .25 * np.sin(2 * np.pi * hz(m) * 4 * t) * np.exp(-t * 7)) * env(t, .004, 1.0) * (1 + .25 * np.sin(2 * np.pi * 4.6 * t))
def trumpet(m, d, scoop=.06): t = T(d); v = 1 + .005 * np.sin(2 * np.pi * 5.1 * t) * np.minimum(t / .35, 1) - scoop * np.exp(-t * 26); ph = 2 * np.pi * hz(m) * np.cumsum(v) / SR; return filt(sum(np.sin(ph * k) / k ** .9 for k in range(1, 9)), 500, 2600) * np.minimum(t / .04, 1) * np.minimum((d - t) / .09, 1) * (.8 + .2 * np.minimum(t / .3, 1))
song = []; sw = 2 / 3
for bar in range(16):
    r, ch = CH[bar % 8]; nx = CH[(bar + 1) % 8][0]; at = bar * 4 * B
    for b, m in enumerate((r, r + 7, r + 12 if bar % 2 else r + 3, nx + (1 if nx < r else -1))): song.append((at + b * B, .55, pluck(m, B * 1.2)))
    for j, m in enumerate(ch): song.append((at + .018 * j, .15, vibe(m + 12, 3.2))); 
    if bar % 2: song += [(at + (2 + sw) * B, .10, vibe(m + 12, 1.6)) for m in ch[1:]]
    for b in range(4):
        song.append((at + b * B, .05, burst(.45, 2500, 7500, .09, .12)))
        if b % 2: song += [(at + b * B, .07, burst(.12, 3500, 9000, .002, .03)), (at + (b + sw) * B, .045, burst(.1, 3500, 9000, .002, .025))]
LINE = [(0, 1, 1.5, 67), (0, 2.67, .3, 70), (0, 3, 1.9, 72), (1, 1.67, .3, 70), (1, 2, .6, 68), (1, 2.67, 1.2, 67), (2, 1, 1.6, 65), (2, 3, .6, 67), (2, 3.67, .3, 68), (3, 0, 2.8, 70), (4, 1, .6, 72), (4, 1.67, .3, 74), (4, 2, 1.8, 75), (5, 1, .6, 74), (5, 1.67, 1.9, 72), (6, .67, .3, 71), (6, 1, 1.2, 74), (6, 2.67, 1.2, 68), (7, 0, 3.2, 67),
        (9, 1, .6, 63), (9, 1.67, .3, 65), (9, 2, 1.7, 68), (10, .67, 1.2, 67), (10, 2.67, 1.2, 65), (11, 1, 2.6, 62), (13, .67, .3, 68), (13, 1, .6, 72), (13, 1.67, .3, 75), (13, 2, 1.8, 77), (14, .67, .6, 75), (14, 1.67, .6, 74), (14, 2.67, 1.2, 71), (15, 0, 3.0, 72)]
song += [(b * 4 * B + q * B, .26, trumpet(m, d * B)) for b, q, d, m in LINE]
L = int(16 * 4 * B * SR); x = hall(mix(*song), .22, 2); x = loopify(np.concatenate([x, np.zeros(max(0, 2 * L - len(x)))]), L)
pos = np.arange(L) + 95 * np.sin(2 * np.pi * np.arange(L) * 24 / L) + 9 * np.sin(2 * np.pi * np.arange(L) * 380 / L); x = np.interp(pos % L, np.arange(L), x)      # warped record
x = filt(np.concatenate([x[-SR:], x]), 260, 3100)[SR:]; x = np.tanh(x / np.abs(x).max() * 3.2); x += filt(noise(L / SR), 1500, 6000)[:L] * .018
for i in rng.integers(0, L - 400, 420): x[i:i + 60] += rng.uniform(-.35, .35) * np.exp(-np.arange(60) / 9)
for at in (11.3, 26.8, 27.15, 44.2): i = int(at * SR); k = int(.13 * SR); x[i:i + k] *= .08     # loose wire
save('jazz', x, .6, True)

# Under the fight: the Mason's own work rhythm, far down, with a low brass breath
BP = 60 / 84; L = int(16 * BP * SR); p = []
for b in range(16):
    if b % 4 in (0, 3): p.append((b * BP, 2.2 if b % 4 == 0 else 1.3, thump(78, 34, .7, .16)))
    if b % 4 == 0: p.append((b * BP, .5, metal(132, 1.2, PLATE, .22)))
    if b % 2: p.append(((b + .5) * BP, .35, burst(.14, 300, 1500, .002, .03)))
for s, m in ((0, 36), (4, 36), (8, 34), (12, 31)): t = T(4 * BP); p.append((s * BP, .32, filt(sum(np.sin(2 * np.pi * hz(m) * k * t + .3 * np.sin(2 * np.pi * .7 * t)) / k for k in range(1, 7)), 30, 420) * np.sin(np.pi * t / t[-1]) ** .8)); p.append(((s + 2) * BP, .10, vibe(m + 27, 2.4)))
x = hall(mix(*p), .45, 2); save('pulse', loopify(np.concatenate([x, np.zeros(max(0, 2 * L - len(x)))]), L), .7, True)

# 0.3: what the wrench hits, the counter cue, breaking stone and torn cables
save('hit_plate', hall(mix((0, 1.2, metal(355, .8, PLATE, .17)), (0, 1.5, burst(.10, 1200, 6500, .0005, .014)), (0, 2.6, thump(175, 62, .3, .07)), (.015, .35, metal(1240, .5, BAR, .09))), .22), .9)
save('hit_core', hall(mix((0, 1.6, burst(.16, 300, 2600, .001, .035)), (0, 2.8, thump(210, 48, .4, .09)), (.01, .8, metal(760, .7, BELL, .16)), (.02, .9, burst(.5, 2600, 9000, .01, .12))), .25), .92)
save('glint', hall(mix((0, 1, metal(1568, .9, BAR, .22, .55)), (.05, .7, metal(2349, .8, BAR, .20, .5))), .4), .45)
save('crack', hall(mix((0, 4, thump(110, 32, .8, .18)), (0, 2.4, burst(.35, 250, 3200, .001, .07)), *[(at, .8, burst(.09, 500, 3600, .001, .016)) for at in rng.uniform(.02, .75, 18)]), .32), .96)
t = T(.5); gate_ = np.repeat(rng.random(50) > .42, int(.01 * SR))[:len(t)]; save('zap', filt((np.sign(np.sin(2 * np.pi * 100 * t)) * .5 + noise(.5)) * gate_, 900, 8000) * env(t, .002, .13), .55)

# 0.5: the lab. A polisher's running brush, the punch clock, a found bolt and paper
n = 3 * SR; t = T(4); whirr = sum(np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * 7 * t)) * a for f, a in ((118, 1), (236, .5), (354, .35), (590, .2), (1180, .08))); br = filt(noise(4), 700, 4200) * (.55 + .45 * np.sin(2 * np.pi * 9 * t) ** 2); x = filt(whirr * .5 + br * .8, 90, 4600); fade = np.linspace(0, 1, SR); y = x[:n].copy(); y[:SR] = y[:SR] * fade + x[n:n + SR] * (1 - fade); save('brush', y, .5, True)
save('punch', hall(mix((0, 1.4, burst(.05, 900, 5200, .0005, .008)), (.05, 3.2, thump(190, 70, .3, .05)), (.055, .8, metal(520, .5, PLATE, .08)), (.19, .8, burst(.05, 1200, 6000, .0005, .007)), (.24, .55, metal(1975, 1.4, BELL, .42, .5))), .18), .85)
save('pickup', hall(mix((0, .8, metal(988, .8, BAR, .16, .5)), (.09, .8, metal(1319, .9, BAR, .20, .5)), (.19, .9, metal(1976, 1.2, BELL, .36, .5))), .4), .55)
save('paper', filt(noise(.34), 1400, 8000) * (env(T(.34), .01, .05) + .7 * np.roll(env(T(.34), .01, .06), int(.13 * SR))), .4)

# Outside: wind round broken fronts, and a storm far over the sea. Their own dice, so nothing above changes
rng = np.random.default_rng(405); n = 24 * SR; t = np.arange(26 * SR) / SR; per = lambda k, p: np.sin(2 * np.pi * k * t / 24 + p)      # everything repeats after 24 s
gust = .55 + .25 * per(2, .4) + .16 * per(5, 2.0) + .10 * per(9, 1.1); low = filt(noise(26), 70, 420) * gust; high = filt(noise(26), 500, 1500) * np.clip(gust - .45, 0, 1) ** 1.5 * .55
gap = sum(filt(noise(26), f * .985, f * 1.015, 1) * np.clip(per(k, p), 0, 1) ** 2 for f, k, p in ((410, 3, 0), (545, 4, 2.2), (305, 2, 4.0))) * .55      # the whistle of a few empty windows
a = low + high + gap; fade = np.linspace(0, 1, 2 * SR); a[:2 * SR] = a[:2 * SR] * fade + a[n:n + 2 * SR] * (1 - fade); save('wind', a[:n], .55, True)
for k in range(2):
    d = 6.5; t = T(d); roll = sum(g * np.exp(-np.maximum(t - at, 0) / dec) * np.minimum(np.maximum(t - at, 0) / .12, 1) for at, g, dec in ((0, 1, .8), (rng.uniform(.5, .9), .7, 1.1), (rng.uniform(1.4, 2.0), .9, .9), (rng.uniform(2.6, 3.2), .45, 1.3)))
    save(f'thunder{k}', filt(noise(d), 28, 150 + 60 * k) * roll + .25 * filt(noise(d), 150, 420) * roll ** 2, .8)

# ---- 0.8: things that break, bolts, the jolt and the hero's own voice. Its own dice, so nothing above changes
rng = np.random.default_rng(2069)
def many(n, d, spread, make):
    """n small sounds, most of them early."""
    return mix(*[(float(rng.beta(1, 3.2) * spread), float(rng.uniform(.25, 1)), make()) for _ in range(n)], (0, 0, np.zeros(int(d * SR))))
shard = lambda lo=2600, hi=6800, dec=.05: metal(float(rng.uniform(lo, hi)), .22, (1, 1.47, 2.09, 2.56), float(dec * rng.uniform(.5, 1.5)), .7)
for k in range(3): save(f'glass{k}', hall(mix((0, 1.5, burst(.07, 2200, 11000, .0005, .010)), (0, .8, thump(420, 160, .08, .015)), (.004, .55, many(16, .8, .16, shard)), (.10, .30, many(13, .9, .55, lambda: shard(3400, 8200, .035)))), .22, .7), .8)
for k in range(2): save(f'clay{k}', hall(mix((0, 1.6, burst(.08, 500, 3600, .0005, .014)), (0, 1.5, thump(300, 130, .12, .025)), (.004, .6, many(11, .6, .14, lambda: metal(float(rng.uniform(900, 2400)), .12, (1, 1.62, 2.4), .018, .6))), (.08, .4, many(9, .7, .40, lambda: burst(.04, 900, 4200, .0005, .008)))), .2, .6), .8)
for k in range(2): save(f'tin{k}', hall(mix((0, 1, metal(480 + 90 * k, .5, (1, 1.34, 2.11, 2.9, 3.7), .09, .85)), (0, 1.2, burst(.05, 1200, 6000, .0005, .010)), (0, .8, thump(260, 140, .1, .02))), .2, .6), .7)
for k in range(2):
    t = T(.42); wet = filt(noise(.42), 260, 1900) * env(t, .004, .05) * (1 + .7 * np.sin(2 * np.pi * (31 + 9 * k) * t)); save(f'splat{k}', mix((0, 1.2, wet), (0, 1.6, thump(210, 75, .16, .035)), (.03, .5, many(7, .4, .22, lambda: burst(.05, 500, 2600, .003, .010)))), .75)
for k in range(2): save(f'crate{k}', hall(mix((0, 2.6, thump(165, 68, .3, .06)), (0, 1.7, burst(.10, 350, 3200, .0005, .020)), (.01, .9, many(8, .7, .16, lambda: mix((0, 1, metal(float(rng.uniform(320, 780)), .14, (1, 1.9, 3.1), .022, .6)), (0, .8, burst(.05, 600, 3800, .0005, .009))))), (.14, .55, many(8, .9, .5, lambda: metal(float(rng.uniform(380, 900)), .10, (1, 2.1, 3.3), .016, .55)))), .24, .7), .9)
save('tick_glass', shard(3600, 5200, .05), .5); save('tick_clay', mix((0, 1, metal(1500, .12, (1, 1.62, 2.4), .016, .6)), (0, .5, burst(.04, 1200, 4200, .0005, .006))), .5); save('tick_tin', mix((0, 1, metal(560, .3, (1, 1.34, 2.11, 2.9), .06, .8)), (0, .6, burst(.03, 1200, 5000, .0005, .006))), .6); save('tick_wood', mix((0, 1, metal(520, .12, (1, 2.1, 3.3), .018, .6)), (0, .6, burst(.04, 500, 2600, .0005, .008))), .6)
save('tick_bolt', metal(1900, .18, BAR, .035, .6), .5); save('bolt', mix((0, .8, metal(1420, .30, BAR, .06, .55)), (.018, .5, metal(2130, .26, BAR, .05, .5)), (0, .3, burst(.02, 2500, 7000, .0005, .004))), .5)
save('bolts', hall(mix((0, .8, thump(200, 110, .1, .02)), (0, .8, many(26, .9, .5, lambda: metal(float(rng.uniform(1100, 2600)), .20, BAR, .035, .6)))), .2, .6), .7)
save('buy', hall(mix((0, 1.0, click(900)), (.06, 1.0, click(980)), (.12, 1.1, click(1060)), (.19, 2.4, thump(210, 80, .25, .05)), (.19, 1.2, burst(.05, 1000, 5200, .0005, .008)), (.22, .55, metal(784, .9, BAR, .22, .5)), (.30, .55, metal(1175, 1.0, BAR, .26, .5))), .28), .85)
save('knock_stone', hall(mix((0, 1, metal(1080, .5, BAR, .09)), (0, 1.5, burst(.07, 900, 5200, .0005, .012)), (0, 2.2, thump(170, 78, .18, .04)), (.02, .4, burst(.25, 700, 2600, .002, .05))), .25), .85)
save('knock_metal', hall(mix((0, 1, metal(286, 1.3, PLATE, .30)), (0, .8, metal(905, .7, BAR, .14)), (0, 1.2, burst(.05, 1500, 7000, .0005, .009)), (0, 1.2, thump(180, 90, .15, .035))), .3), .85)
save('knock_wood', hall(mix((0, 1, metal(300, .22, (1, 2.1, 3.3, 4.6), .035, .7)), (0, 1.3, burst(.06, 400, 2800, .0005, .012)), (0, 2.4, thump(190, 86, .18, .04)), (.02, .35, metal(240, .3, (1, 1.5), .06, .7))), .18), .85)
# The jolt: the coil winds up for half a second, then everything goes at once
t = T(.62); up = t / .62; f = 70 + 520 * up ** 2.2; ph = 2 * np.pi * np.cumsum(f) / SR; crackle = (np.repeat(rng.random(125) < .25 + .6 * np.linspace(0, 1, 125), int(.005 * SR))[:len(t)]); crackle = np.pad(crackle, (0, len(t) - len(crackle))).astype(float)
save('jolt_up', filt((np.sign(np.sin(ph)) * .35 + np.sin(ph * 2) * .5 + np.sin(ph * 5.02) * .25) * up ** 1.3 + noise(.62) * crackle * .55 * up, 90, 7500) * np.minimum((.62 - t) / .03, 1), .7)
t = T(1.5); g = np.repeat(rng.random(150) < np.linspace(.95, .05, 150), int(.01 * SR)); g = np.pad(g, (0, max(0, len(t) - len(g))))[:len(t)].astype(float); hum_ = sum(np.sign(np.sin(2 * np.pi * 50 * k * t)) / k for k in (1, 2, 3, 5)); arcs = filt((hum_ * .6 + noise(1.5) * 1.1) * g, 500, 9500) * env(t, .002, .30)
save('jolt', hall(mix((0, 5.5, thump(120, 30, 1.0, .24)), (0, 3.0, burst(.12, 1200, 11000, .0003, .020)), (0, 1.5, arcs), (.01, 2.0, burst(.7, 90, 800, .002, .13)), (.03, .7, metal(196, 1.2, PLATE, .3))), .38, 1.6), .97)
# The roll: cloth and tools, a shoulder on the stones, a boot coming down
save('tumble', mix((0, .9, filt(noise(.20), 500, 3200) * env(T(.20), .05, .05)), (.10, 2.2, thump(125, 58, .2, .05)), (.10, .9, burst(.10, 200, 1300, .003, .03)), (.16, .8, filt(noise(.24), 350, 2200) * env(T(.24), .05, .06)), (.20, .35, metal(740, .15, BAR, .03)), (.27, .22, metal(930, .12, BAR, .025)), (.34, 1.9, thump(150, 72, .15, .035)), (.34, .9, burst(.08, 300, 1800, .001, .018))), .8)
def voice(d, f0, f1, tract, breath, rough, peak):
    """A short effort from the throat: folds that open and shut, shaped by mouth and nose, with air around it."""
    t = T(d); k = t / d; f = (f0 + (f1 - f0) * k) * (1 + .18 * np.exp(-((k - peak) / .16) ** 2)); f *= 1 + rough * filt(noise(d), None, 60) * 8; ph = np.cumsum(f) / SR; x = (ph % 1); fold = np.where(x < .58, np.sin(np.pi / 2 * x / .58) ** 1.6, np.exp(-(x - .58) / .035)); fold = np.diff(fold, prepend=0); fold /= np.abs(fold).max() + 1e-9
    shape = np.minimum(k / peak, 1) ** 1.4 * np.minimum((1 - k) / (1 - peak), 1) ** 1.7; air = noise(d) * .05 * breath; src = fold * (.35 + .65 * shape) * (1 + .5 * rough * 20 * filt(noise(d), None, 90)) + air; y = np.zeros(len(t))
    for c, w, a in tract: y += a * filt(src, max(60, c - w), c + w, 2)
    return (y + .35 * filt(noise(d), 900, 5200) * .02 * breath) * shape
male, female = ((590, 90, 1.0), (1090, 120, .9), (2380, 200, .8), (3300, 300, .5)), ((740, 110, 1.0), (1420, 150, .8), (2850, 240, .7), (3900, 350, .45))
for who, tract, f in (('a', male, 122), ('b', female, 226)):
    for k, (d, r0, r1, br, pk) in enumerate(((.24, 1.10, .80, 1.3, .30), (.20, 1.24, .92, 1.0, .26), (.29, 1.0, .74, 1.8, .36))): v = voice(d, f * r0, f * r1, tract, br, .004, pk); v = v / np.abs(v).max(); save(f'grunt_{who}{k}', mix((0, 1, v), (d * .55, .16 + .05 * k, filt(noise(.20), 700, 4200) * env(T(.20), .03, .05))), .6)

# ---- The scuffs: a pack of shoeshine boxes. Bristles, wood, a tin lid and a spring. Their own dice, so nothing above changes
rng = np.random.default_rng(1951)
bristle = lambda d, a, dec: filt(noise(d), 1700, 8200) * env(T(d), a, dec) * (.6 + .4 * np.sin(2 * np.pi * 46 * T(d)) ** 2)
wood = lambda f: mix((0, 1, metal(f, .16, (1, 2.1, 3.3, 4.6), .022, .65)), (0, 1.1, burst(.04, 500, 3400, .0005, .008)), (0, 1.2, thump(f * .55, f * .28, .10, .022)))
save('scuff_call', hall(mix((0, 1, wood(620)), (.11, 1, wood(700)), (.19, .8, wood(760)), (.02, .30, metal(1660, .7, BELL, .16, .5)), (.19, .22, metal(1860, .6, BELL, .14, .5)), (.06, .5, bristle(.22, .03, .06))), .24, .8), .8)
t = T(.5); f = 150 + 420 * np.exp(-t * 9) + 26 * np.sin(2 * np.pi * 27 * t); save('scuff_leap', hall(mix((0, .9, filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .4 + np.sin(2 * np.pi * np.cumsum(f * 2.01) / SR), 140, 2800) * env(t, .003, .10)), (0, 1.0, wood(430)), (.02, .55, bristle(.30, .08, .08))), .18, .6), .75)
save('scuff_clap', hall(mix((0, 1.5, wood(540)), (.012, 1.1, wood(660)), (0, 1.1, bristle(.24, .002, .05)), (0, 1.0, thump(210, 90, .14, .03))), .22, .6), .85)
save('scuff_break', hall(mix((0, 2.4, thump(185, 70, .3, .06)), (0, 1.6, burst(.09, 500, 4200, .0005, .016)), (.0, 1.0, wood(360)), (.01, .9, many(10, .8, .22, lambda: wood(float(rng.uniform(380, 980))))), (.05, .5, many(6, .9, .45, lambda: metal(float(rng.uniform(900, 2100)), .25, (1, 1.34, 2.11, 2.9), .05, .7))), (.30, .5, metal(1320, .8, BELL, .2, .5))), .26, .8), .9)
n = int(1.2 * SR); x = np.zeros(2 * n)
for k in range(16): i = int((k * .075 + rng.uniform(-.008, .008) + .01) * SR); c = (.7 + .3 * (k % 2)) * rng.uniform(.7, 1) * mix((0, 1, metal(float(rng.uniform(620, 980)), .07, (1, 2.1, 3.3), .010, .6)), (0, .9, burst(.03, 900, 4600, .0005, .006))); x[i:i + len(c)] += c
save('scuttle', loopify(x, n), .5, True)
