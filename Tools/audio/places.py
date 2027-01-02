"""Synthesises what every area sounds like: a quiet loop (bed_*) and rare single sounds from far off (far_*).
Run: python places.py <output folder>. Separate from sounds.py, whose dice nothing here touches.
Loops are stereo at 22 kHz, singles mono at 44 kHz. Every loop has the same loudness; how loud it plays is set in Ambience.cs."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(1931); SR = 22050
BAR, PLATE, BELL = (1, 2.76, 5.40, 8.93), (1, 1.52, 2.30, 2.92, 3.87, 4.61, 5.9), (.5, 1, 1.19, 1.5, 2.0, 2.52, 3.01, 4.1)
def T(d): return np.arange(int(d * SR)) / SR
def noise(d): return rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
def env(t, a, d): return np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
def burst(d, lo, hi, a, dec): return filt(noise(d), lo, hi) * env(T(d), a, dec)
def thump(f0, f1, d, dec): t = T(d); f = f1 + (f0 - f1) * np.exp(-t * 10 / d); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(t, .003, dec)
def metal(f, d, ratios, dec, bright=.8): t = T(d); return sum(bright ** i * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6)) * np.exp(-t / (dec / (1 + .5 * i))) for i, r in enumerate(ratios) if f * r < SR * .45) * np.minimum(t / .001, 1)
def mix(*parts):
    y = np.zeros(max(int(at * SR) + len(x) for at, _, x in parts))
    for at, g, x in parts: i = int(at * SR); y[i:i + len(x)] += g * x
    return y
def room(x, wet, size=.5, tail=2.0, hi=2600):
    """Stone around a sound. size is how long it rings."""
    t = T(size * 4.5); ir = filt(rng.standard_normal(len(t)) * np.exp(-t / size), 140, hi); ir[:int(.015 * SR)] = 0; ir /= np.sqrt((ir ** 2).sum()); d = np.concatenate([x, np.zeros(int(tail * SR))]); return d + wet * fftconvolve(d, ir)[:len(d)]
def write(name, x, ch):
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

# ---- loops. Slow movements repeat a whole number of times in L seconds; noise is faded over its own start; single drops and taps wrap round the end.
L, X = 26, 2; N = L * SR
def per(k, p=0): return np.sin(2 * np.pi * k * np.arange(N) / N + p)
def hiss(lo, hi, o=2): x = filt(noise(L + X + 1), lo, hi, o)[SR:]; f = np.linspace(0, np.pi / 2, X * SR); y = x[:N].copy(); y[:len(f)] = y[:len(f)] * np.sin(f) + x[N:N + len(f)] * np.cos(f); return y / y.std()
def tone(f, p=0): return per(round(f * L), p)      # a steady hum that closes on itself
def scatter(items):
    """(when, how loud, sound) laid round the loop."""
    y = np.zeros(N)
    for at, g, x in items: np.add.at(y, (int(at * SR) + np.arange(len(x))) % N, g * x)
    return y
def wide(make, same=.45): m = make(); return np.stack([same * m + (1 - same) * make() for _ in range(2)], 1)
def pan(x, p): return np.stack([x * np.sqrt((1 - p) / 2), x * np.sqrt((1 + p) / 2)], 1)
def bed(name, x):
    x = x - x.mean(0); x = x / x.std() * .07; top = .55; x = np.tanh(x / top) * top; write('bed_' + name, x, 2)
def times(n, gap=.6):
    """n moments spread unevenly round the loop."""
    return (np.arange(n) + rng.uniform(0, gap, n)) * L / n

fan = lambda f, r: (tone(f) + .4 * tone(f * 2, 1) + .15 * tone(f * 3, 2)) * (1 + .18 * per(round(r * L)))
# Home: an old fan turning slowly somewhere behind the wall, and air through it
bed('home', wide(lambda: hiss(60, 260) * .8 + hiss(260, 900) * .22 * (1 + .25 * per(round(1.15 * L)))) + pan(fan(58, 1.15) * .55, -.3))
# Corridor: water running in the pipes along the wall
run = lambda: hiss(350, 1100) * .30 * (1 + .35 * per(7, rng.uniform(0, 6)) + .25 * per(11, rng.uniform(0, 6))) + hiss(1400, 2600) * .07
bub = scatter([(a, rng.uniform(.3, 1), np.sin(2 * np.pi * np.cumsum(f * (1 + 1.2 * T(.09))) / SR) * env(T(.09), .01, .025)) for a in rng.uniform(0, L, 70) for f in [rng.uniform(260, 620)]])
bed('corridor', wide(lambda: hiss(50, 220) * .7) + pan(run() + bub * .45, .45) + pan(tone(100) * .12, -.4))
# Gallery: cold air falling down the shaft, a low hollow note in it
hollow = lambda f, k, p: hiss(f * .97, f * 1.03, 1) * np.clip(per(k, p), 0, 1) ** 2
bed('gallery', wide(lambda: hiss(45, 200) * .9 * (1 + .3 * per(3, 1)) + hiss(300, 1000) * .16 * (1 + .6 * per(4, rng.uniform(0, 6)))) + pan(hollow(138, 2, 0) * .55 + hollow(207, 3, 2.1) * .30, .1))
# Store: small and dead, a transformer humming in its box
bed('store', wide(lambda: hiss(60, 300) * .45) + pan((tone(50) * .8 + tone(100, 1) * .9 + tone(150, 2) * .25 + tone(200, .4) * .30 + tone(300) * .10) * (1 + .06 * per(9)) + hiss(1800, 3600) * .03, .35))
# Canteen: the one place that still runs. A cool box ticking over, soft enough to leave the radio alone
bed('canteen', wide(lambda: hiss(60, 320) * .6) + pan((tone(49) + .6 * tone(98, 1) + .25 * tone(147)) * (1 + .22 * per(round(6.1 * L))) * .6, -.5) + pan(scatter([(a, .8, metal(1900, .05, BAR, .008)) for a in times(13, .15)]) * .5, .6))
# Stairs and the way up: a draught that finds its way down from outside
draught = lambda a, b, k: hiss(a, b) * (.55 + .30 * per(k, rng.uniform(0, 6)) + .15 * per(k * 2 + 1, rng.uniform(0, 6)))
bed('stairs', wide(lambda: draught(60, 300, 2) + .25 * draught(350, 900, 3)) + pan(hollow(172, 3, .8) * .30, 0))
bed('way', wide(lambda: draught(70, 420, 3) + .40 * draught(450, 1500, 4)) + pan(hollow(262, 3, 2.5) * .28 + hollow(350, 2, .5) * .18, .2))
# Terrace: height. Wide air, and cloth that snaps in it
flap = lambda: mix(*[(i * rng.uniform(.07, .11), rng.uniform(.3, 1), burst(.10, 180, 1300, .006, .022)) for i in range(rng.integers(2, 6))])
bed('terrace', wide(lambda: draught(60, 350, 3) + .22 * draught(500, 1600, 5)) + pan(scatter([(a, rng.uniform(.5, 1.1), flap()) for a in times(8)]) * .9, -.55) + pan(scatter([(a, rng.uniform(.4, .9), flap()) for a in times(6)]) * .7, .6))
# Arcade: leaves, close by on both sides
leaves = lambda k, p: hiss(1500, 5200) * np.clip(.35 + .4 * per(k, p) + .25 * per(k * 2 + 1, p * 2), .05, 1) ** 1.6
bed('arcade', wide(lambda: hiss(70, 350) * .55) + np.stack([leaves(3, .3), leaves(4, 2.2)], 1) * .38)
# Tram: the wires over the street hum, and the air sings a little in them
bed('tram', wide(lambda: draught(70, 380, 3) * .8) + pan((tone(100) * .5 + tone(200, 1) * .35 + tone(300, 2) * .12) * (.7 + .3 * per(2, 1)) * .55 + sum(hiss(f * .996, f * 1.004, 1) * np.clip(per(k, p), 0, 1) ** 3 for f, k, p in ((620, 2, 0), (745, 3, 2), (930, 2, 4))) * .22, 0))
# Square: wide and empty. Pennants, and a rope that taps its mast when the wind is up
tap = lambda f: metal(f, .5, (1, 1.9, 2.76, 4.2), .09, .6)
ropes = scatter([(a + i * rng.uniform(.28, .42), rng.uniform(.25, .9), tap(rng.uniform(690, 720))) for a in times(5) for i in range(rng.integers(1, 5))])
bed('square', wide(lambda: draught(55, 300, 2) + .18 * draught(450, 1400, 5)) + pan(scatter([(a, rng.uniform(.4, .9), flap()) for a in times(9)]) * .6, .5) + pan(room(ropes, .5, .3, 0)[:N] * .28, -.6))
# Harbor: the sea against the quay, heavy and slow
def waves():
    y = np.zeros(N)
    for a in times(5, .35):
        d = 7.5; t = T(d); e = np.sin(np.pi * np.clip(t / d, 0, 1) ** .55) ** 2; y += scatter([(a, rng.uniform(.6, 1), (filt(noise(d), 60, 380) * 1.6 + filt(noise(d), 500, 2400) * .5 * np.roll(e, int(.5 * SR))) * e)])
    return y
bed('harbor', wide(waves, .55) * 1.1 + wide(lambda: hiss(45, 170) * .28))

# ---- singles: rare, far, dulled by what lies between
SR = 44100
def far(name, x, peak=.7, lo=None, hi=None):
    if lo or hi: x = filt(x, lo, hi)
    x = x - x.mean(); x = np.tanh(x / np.abs(x).max() * 1.2); x = x / np.abs(x).max() * peak; n = int(.25 * SR); x[-n:] *= np.linspace(1, 0, n); x[:60] *= np.linspace(0, 1, 60); write('far_' + name, x, 1)
def groan(d, f0, f1, rough, parts=(1, 1.48, 2.09, 2.83, 3.9)):
    """Iron under load: it sticks and slips, so its note wanders and shakes."""
    t = T(d); k = t / d; slow = filt(noise(d), None, 3); slow /= np.abs(slow).max(); f = f0 + (f1 - f0) * k + f0 * .10 * slow; ph = 2 * np.pi * np.cumsum(f) / SR; slip = np.clip(.55 + .45 * filt(noise(d), 4, 18) / .03, .05, 1.3) if rough else 1
    return sum(.7 ** i * np.sin(ph * r + .6 * np.sin(ph * .5)) for i, r in enumerate(parts)) * slip * np.sin(np.pi * k ** .7) ** 1.5 + .12 * filt(noise(d), 300, 1600) * np.sin(np.pi * k) ** 2
door = lambda f: mix((0, .5, groan(1.3, f, f * 1.25, True)), (1.25, 3.2, thump(95, 42, .7, .13)), (1.25, 1.0, burst(.25, 150, 1100, .001, .05)), (1.27, .5, metal(165, 1.2, PLATE, .25)), (1.62, .7, metal(420, .2, BAR, .03)))
for k in range(2): far(f'door{k}', room(door(150 + 35 * k), 1.6, .75, 2.5), .75, 50, 900)
knock = lambda f, n, g: mix(*[(i * g * rng.uniform(.9, 1.15), rng.uniform(.5, 1), mix((0, 1, metal(f, .8, BAR, .16, .6)), (0, 1.2, thump(210, 110, .1, .02)))) for i in range(n)])
far('pipe0', room(knock(330, 3, .34), 1.2, .6), .6, 120, 1500); far('pipe1', room(knock(262, 2, .9), 1.2, .6), .6, 120, 1300)
t = T(2.2); wob = filt(noise(2.2), None, 9); wob /= np.abs(wob).max(); far('gurgle', room(mix(*[(a, rng.uniform(.3, 1), np.sin(2 * np.pi * np.cumsum(f * (1 + 2.5 * T(.14))) / SR) * env(T(.14), .02, .035)) for a in np.sort(rng.beta(1.6, 2, 26) * 1.9) for f in [rng.uniform(150, 330)]], (0, .25, filt(noise(2.2), 200, 700) * np.sin(np.pi * t / 2.2) * (1 + wob))), 1.0, .4), .6, 90, 1100)
far('stones', room(mix(*[(a, g, mix((0, 1, burst(.06, 700, 3800, .0005, .010)), (0, 1, metal(rng.uniform(800, 1500), .09, (1, 1.62, 2.4), .012, .6)))) for a, g in ((0, 1), (.16, .6), (.27, .75), (.46, .4), (.55, .3), (.83, .22), (1.3, .10))]), 1.5, .8), .55, 200, 2600)
far('tin', room(mix((0, 1, metal(520, .5, (1, 1.34, 2.11, 2.9), .07, .8)), (.35, .5, metal(545, .4, (1, 1.34, 2.11), .06, .8)), (.52, .35, metal(560, .4, (1, 1.34, 2.11), .05, .8)), (.62, .22, metal(565, .3, (1, 1.34), .05, .8))), .5, .25, 1), .5, 200, 3000)
far('relay', room(mix((0, 1, burst(.03, 700, 4000, .0005, .004)), (0, 1.4, thump(240, 150, .06, .012)), (.05, .25, np.sign(np.sin(2 * np.pi * 50 * T(1.2))) * env(T(1.2), .01, .35) * .35), (1.3, .8, burst(.03, 700, 4000, .0005, .004))), .4, .25, 1), .45, 90, 2200)
for k in range(2): far(f'iron{k}', room(mix((0, 1, groan(4.2, (74, 96)[k], (58, 112)[k], True)), (3.2, .9, thump(80, 38, .7, .16))), 1.4, 1.1, 3), .75, 40, 800)
t = T(7.5); far('bell', room(mix((0, 1, sum(a * np.sin(2 * np.pi * 104 * r * t) * np.exp(-t / d) for r, a, d in ((.5, .7, 3.6), (1, 1, 2.6), (1.19, .8, 2.0), (1.5, .45, 1.5), (2, .7, 1.3), (2.52, .3, .8), (3.01, .25, .6))) * np.minimum(t / .006, 1)), (0, .5, burst(.08, 200, 1100, .002, .02))), 1.3, 1.4, 1.5), .6, 40, 1100)
ring = lambda f: sum(a * np.sin(2 * np.pi * f * r * T(2.6)) * np.exp(-T(2.6) / d) for r, a, d in ((1, 1, .9), (2.4, .5, .5), (3.9, .25, .25))) * np.minimum(T(2.6) / .003, 1)
far('buoy', room(mix((0, 1, ring(392)), (.95, .55, ring(394)), (2.5, .8, ring(391)), (3.3, .3, ring(393))), 1.0, 1.0), .5, 150, 1900)
def squeak(d, f0, f1): t = T(d); k = t / d; f = f0 + (f1 - f0) * np.sin(np.pi * k) + 25 * filt(noise(d), None, 30) * 8; ph = 2 * np.pi * np.cumsum(f) / SR; return (np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(3 * ph)) * np.sin(np.pi * k) ** 1.3 * (1 + .5 * np.sin(2 * np.pi * 38 * t))
far('sign', room(mix((0, .8, squeak(.55, 560, 760)), (.75, 1, squeak(.70, 520, 690)), (1.75, .5, squeak(.55, 560, 720)), (2.6, .25, squeak(.5, 540, 660))), .7, .5), .45, 250, 2600)
far('glass', room(mix(*[(a, g, metal(rng.uniform(2300, 4300), .2, (1, 1.47, 2.09), .035, .7)) for a, g in ((0, 1), (.05, .7), (.12, .8), (.21, .4), (.38, .5), (.62, .25), (.95, .15))], (0, .5, burst(.05, 1500, 6000, .0005, .008))), 1.0, .6), .4, 800, 6000)
t = T(3.0); far('wire', room(sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * r))) / SR) * np.exp(-t / d) for f, a, r, d in ((210, 1, 9, .8), (415, .7, 12, .6), (640, .5, 16, .45), (1010, .3, 22, .3))) * np.minimum(t / .004, 1), .8, .6), .5, 120, 2600)
far('tram', room(mix((0, 1, groan(1.8, 190, 150, True)), (1.5, .9, thump(110, 60, .3, .06)), (1.55, .3, metal(310, .6, PLATE, .1))), .6, .4), .6, 70, 1400)
far('mast', room(mix(*[(a, g, metal(f, .9, (1, 1.9, 2.76, 4.2), .17, .6)) for a, g, f in ((0, .7, 640), (.34, 1, 655), (.71, .6, 640), (1.22, .8, 650), (1.5, .35, 640))]), .9, .6), .45, 250, 2600)
d = 2.4; t = T(d); gate = np.repeat(rng.random(int(d * 90) + 2) < .45, SR // 90 + 1)[:len(t)].astype(float); far('speaker', room(filt(noise(d) * .5 * gate + (np.sign(np.sin(2 * np.pi * 100 * t)) * .35 + np.sin(2 * np.pi * 470 * t) * .3) * np.clip(np.sin(np.pi * t / d), 0, 1) * (gate * .7 + .3), 420, 2800) * np.minimum((d - t) / .1, 1), 1.0, .7), .4, 400, 2800)
