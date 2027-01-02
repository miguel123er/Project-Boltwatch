"""The Bellringer's own sounds and the music of its fight, made from nothing like all the others. Run: python bellringer.py <output folder>
A bell's voice is five low partials that founders tune: hum (an octave under), prime, tierce (a minor third), quint, nominal (an octave over), and a crowd of higher ones that die fast.
This one is cracked: every partial is a pair a little apart, so it beats, and the crack buzzes when it is struck hard.
bell_toll: the stroke, heard in the nave. bell_far: the same bell from the streets below. bell_hit: the wrench on the bell. bell_hum: the bell swung up without a stroke.
bell_choke: a ring thrown back into it. bell_hush: it has lost you. bell_crack: the bell on the stones at the end. knell1..3: the fight's music, one voice more with every stage."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(1911)
T = lambda d: np.arange(int(d * SR)) / SR
env = lambda t, a, d: np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
noise = lambda d: rng.standard_normal(int(d * SR))
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)
def mix(*parts):
    n = max(int(at * SR) + len(x) for at, _, x in parts); y = np.zeros(n)
    for at, g, x in parts: i = int(at * SR); y[i:i + len(x)] += g * x
    return y
_ir = {}
def hall(x, wet=.3, tail=3.0, size=1.1):
    """A stone nave: a long tail with little top."""
    if size not in _ir: t = T(3.2 * size); ir = filt(rng.standard_normal(len(t)) * np.exp(-t / (.75 * size)), 160, 2400); ir[:int(.04 * SR)] = 0; _ir[size] = ir / np.sqrt((ir ** 2).sum())
    d = np.concatenate([x, np.zeros(int(tail * SR))]); return d + wet * fftconvolve(d, _ir[size])[:len(d)]
def save(name, x, peak=.85, fade=.03):
    x = x - x.mean(); x = np.tanh(x / np.abs(x).max() * 1.25); x = x / np.abs(x).max() * peak
    if fade: n = int(fade * SR); x[-n:] *= np.linspace(1, 0, n); x[:40] *= np.linspace(0, 1, 40)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

#            ratio  level  seconds to die away
PARTIALS = ((.5, .55, 7.0), (1.0, 1.0, 4.2), (1.2, .7, 3.0), (1.5, .35, 2.2), (2.0, .8, 1.8), (2.51, .30, 1.0), (3.01, .28, .8), (4.0, .22, .55), (5.33, .14, .35), (6.8, .10, .22))
def bell(f, d, hard=1.0, crack=.006, long=1.0):
    """One stroke on a bell whose prime is f."""
    t = T(d); y = np.zeros(len(t))
    for i, (r, a, dec) in enumerate(PARTIALS):
        a = a * (hard ** (i * .35)); dec = dec * long
        for k, det in ((1, 0), (.6, crack * (1 + .3 * i))): y += a * k * np.sin(2 * np.pi * f * r * (1 + det) * t + rng.uniform(0, 6)) * np.exp(-t / dec)
    clang = filt(noise(.06), 900, 7000) * env(T(.06), .0008, .012) * 2.2 * hard
    y[:len(clang)] += clang; return y * np.minimum(t / .002, 1)
def buzz(f, d, amount):
    """The crack: the metal's two lips touching on every swing of the prime."""
    t = T(d); return filt(np.maximum(0, np.sin(2 * np.pi * f * t)) ** 8 * noise(d), 1400, 5200) * np.exp(-t / .5) * amount

F = 146.8                                                   # the tenor's prime: D
stroke = bell(F, 6.0, 1.1) + buzz(F, 6.0, .9)
save('bell_toll', hall(mix((0, 1, stroke), (0, 2.2, np.sin(2 * np.pi * np.cumsum(90 * np.exp(-T(.3) * 9) + 40) / SR) * env(T(.3), .002, .07))), .35, 2.5), .95, .4)
# from the streets: the top is gone, the hum and the prime carry, and the city answers late
far = filt(bell(F, 7.0, .7), None, 700); far = mix((0, 1, far), (.42, .35, filt(far, None, 380)), (.95, .16, filt(far, None, 300)))
save('bell_far', hall(far, .6, 3.0, 1.5), .8, .6)
# the wrench on the bell: short, bright, a little sharp of the stroke
save('bell_hit', hall(mix((0, 1, bell(F * 1.012, 1.6, 1.7, .009, .28)), (0, .8, buzz(F, 1.6, 1.4)), (0, 1.4, filt(noise(.04), 1800, 9000) * env(T(.04), .0005, .008))), .25, 1.2), .9)
# swung up, no stroke: the bell hums with the air in its mouth, and the headstock creaks
t = T(1.8); creak = filt(np.sign(np.sin(2 * np.pi * np.cumsum(170 + 120 * (t / 1.8) ** 2 + 30 * filt(noise(1.8), None, 40)) / SR)) * (np.sin(2 * np.pi * 5.1 * t) > -.3), 500, 3200) * env(t, .15, .5)
save('bell_hum', hall(mix((0, 1, sum(a * np.sin(2 * np.pi * F * r * t + i) for i, (r, a, _) in enumerate(PARTIALS[:3])) * env(t, .5, .6)), (0, .25, creak), (0, .3, filt(noise(1.8), 200, 900) * env(t, .4, .5))), .35, 2), .6)
# a ring thrown back into the bell: the stroke cut short with a flat hand, and the crack rattling
t = T(1.0); damp = bell(F, 1.0, 1.4, .02, .10) * np.exp(-t / .12)
save('bell_choke', hall(mix((0, 1, damp), (0, 1.2, buzz(F, 1.0, 2.5) * np.exp(-t / .2)), (.02, 1.2, np.sin(2 * np.pi * np.cumsum(120 * np.exp(-T(.25) * 12) + 45) / SR) * env(T(.25), .002, .06))), .3, 1.5), .9)
# it has lost you: the hum sinks a half tone and goes out, like a held breath
t = T(1.6); bend = F * .5 * (1 - .056 * np.minimum(t / 1.2, 1))
save('bell_hush', hall((np.sin(2 * np.pi * np.cumsum(bend) / SR) + .4 * np.sin(2 * np.pi * np.cumsum(bend * 2.4) / SR)) * env(t, .25, .5) + .12 * filt(noise(1.6), 300, 1200) * env(t, .3, .4), .45, 2), .5)
# the end: the bell comes down on the stones mouth first and the crack goes right through. No ring after that, only halves knocking
save('bell_crack', hall(mix((0, 1.2, bell(F * .97, 1.2, 1.8, .03, .12)), (0, 3, np.sin(2 * np.pi * np.cumsum(110 * np.exp(-T(.5) * 7) + 30) / SR) * env(T(.5), .002, .14)), (0, 2, filt(noise(.09), 700, 8000) * env(T(.09), .0005, .02)),
                           (.16, .7, bell(F * 1.31, .5, 1.5, .04, .05)), (.33, .5, bell(F * 1.77, .4, 1.5, .04, .04)), (.05, .6, filt(noise(.8), 1500, 6000) * env(T(.8), .01, .16))), .4, 2.5), .95)

# ------------------------------------------------------------------ the music: a ring of bells that nobody is ringing, over the breath of the nave
L = 32.0; N = int(L * SR)
def put(y, at, g, x):
    """Adds x at a time in the loop. What runs past the end comes round to the beginning, so the loop has no seam."""
    i = int(at * SR) % N; idx = (i + np.arange(len(x))) % N; np.add.at(y, idx, g * x)
NOTES = dict(D=F, E=F * 9 / 8, F=F * 6 / 5, G=F * 4 / 3, A=F * 3 / 2, Bb=F * 8 / 5, C=F * 16 / 9, d=F * 2)
_b = {}
def note(n, hard=.8): k = (n, hard); _b.setdefault(k, filt(hall(bell(NOTES[n], 5.0, hard, .004), .5, 3, 1.5), 90, 3800)); return _b[k]
def drone(y, gain, top):
    t = np.arange(N) / SR
    for f, a in ((F / 4, 1), (F / 4 * 1.004, .8), (F / 2, .5), (F / 2 * 1.498, .25 * top), (F * .5 * 1.2, .18 * top)):
        # every rate fits the loop a whole number of times
        y += gain * a * np.sin(2 * np.pi * round(f * L) / L * t) * (.75 + .25 * np.sin(2 * np.pi * round(.11 * L + a * 3) / L * t))
    w = filt(np.tile(noise(L), 2), 120, 520)[N // 2:N // 2 + N]; w *= np.linspace(0, 1, N) ** 0 ; y += gain * .10 * w * (.6 + .4 * np.sin(2 * np.pi * 2 / L * t))
def thud(y, at, g): t = T(.5); put(y, at, g, np.sin(2 * np.pi * np.cumsum(70 * np.exp(-t * 10) + 36) / SR) * env(t, .003, .12))
ROUNDS = ['d', 'C', 'Bb', 'A', 'G', 'F', 'E', 'D']
def knell(stage):
    y = np.zeros(N); drone(y, .30, 1 if stage > 1 else .4)
    # the tenor, every eight seconds, a little behind the place a living ringer would put it
    for k in range(4): put(y, k * 8 + .08, .55, note('D', .9))
    if stage == 1:
        for at, n in ((4.0, 'A'), (12.0, 'F'), (20.0, 'A'), (28.0, 'G')): put(y, at, .22, note(n, .6))
    if stage >= 2:
        # half a round, coming down to the tenor, one row each eight seconds; and something walking under it
        for k in range(4):
            row = ROUNDS[4:] if k % 2 == 0 else [ROUNDS[4], ROUNDS[6], ROUNDS[5], ROUNDS[7]]
            for i, n in enumerate(row[:-1]): put(y, k * 8 + 5.0 + i * 1.0, .26, note(n, .7))
        for k in range(16): thud(y, k * 2.0, .5); thud(y, k * 2.0 + .32, .28)
    if stage == 3:
        # the whole ring, out of order, the way bells go when nobody holds the ropes; and the air of the nave set on edge
        order = [0, 2, 1, 4, 3, 6, 5, 7]
        for k in range(8):
            for i, j in enumerate(order if k % 2 else ROUNDS and list(range(8))): put(y, k * 4 + 1.0 + i * .36 + rng.uniform(-.03, .03), .17, note(ROUNDS[j], .9))
        t = np.arange(N) / SR; y += .05 * sum(np.sin(2 * np.pi * round(f * L) / L * t + i) for i, f in enumerate((F * 4 * 16 / 15, F * 4 * 1.414, F * 4 * 1.5))) * (.5 + .5 * np.sin(2 * np.pi * 3 / L * t)) ** 2
        for k in range(32): thud(y, k * 1.0 + .5, .2)
    return y
for s in (1, 2, 3): save(f'knell{s}', knell(s), .8, 0)
print('written', len([f for f in os.listdir(OUT) if f.endswith('.wav')]))
