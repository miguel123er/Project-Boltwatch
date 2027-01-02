"""The Grand Marshal's march, from nothing. Run: python march.py <output folder> [preview.wav]
A worn-out mechanical band in D minor: bass drum, snare, a tuba's oom-pah, and the reeds of the barrel organ on its back.
The fight is not played to a tape. The boss keeps its own beat, which stops when it is hit hard and loses a beat when it is broken, so the tune comes as one
short sound for every beat: march<stage>_<0..7>.wav, two bars of four, each with its own ring. The game plays the next one on every beat the boss really keeps.
Stage 1: slow and thin. Stage 2: faster, the whole band. Stage 3: the same band falling apart, out of tune, with parts missing."""
import sys, os, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 44100; OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(2045)
BEAT = (.68, .56, .56); RING = .42
T = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def filt(x, lo=None, hi=None, o=2):
    if lo and hi: return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(o, lo or hi, 'high' if lo else 'low', fs=SR, output='sos'), x)

def kick(hard=1.0): t = T(.5); f = 52 * (1 + 1.1 * np.exp(-t * 34)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .16) + .45 * hard * filt(rng.standard_normal(len(t)), 300, 2200) * np.exp(-t / .012)
def snare(hard=1.0, d=.22): t = T(d); return (.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05) + filt(rng.standard_normal(len(t)), 900, 7500) * np.exp(-t / (.05 + .03 * hard))) * hard
def cymbal(): t = T(.42); return filt(rng.standard_normal(len(t)), 3800, 11000) * np.exp(-t / .12)
def tuba(m, d, off=0.0):
    t = T(d); v = 1 + off + .004 * np.sin(2 * np.pi * 5 * t); ph = 2 * np.pi * hz(m) * np.cumsum(v) / SR
    return filt(sum(np.sin(ph * k) / k ** 1.15 for k in range(1, 10)), hi=620) * np.minimum(t / .03, 1) * np.minimum((d - t) / .06, 1) * (.75 + .25 * np.exp(-t / .12))
def reed(m, d, off=0.0, wow=0.0):
    """One pipe of the barrel organ: a buzzing reed, a little flat, bellows that breathe. wow: how far the crank lets the pitch sag."""
    t = T(d); v = 1 + off - wow * (1 - np.exp(-t / .12)) + .006 * np.sin(2 * np.pi * 6.3 * t + rng.uniform(0, 6)); ph = 2 * np.pi * hz(m) * np.cumsum(v) / SR
    x = sum(np.sin(ph * k) / k for k in range(1, 14, 2)) + .3 * sum(np.sin(ph * k) / k for k in range(2, 10, 2)); x = filt(x, 320, 3600)
    return (x + .05 * filt(rng.standard_normal(len(t)), 2000, 6000)) * np.minimum(t / .018, 1) * np.minimum((d - t) / .05, 1)
def crackle(d, n): x = np.zeros(int(d * SR)); [x.__setitem__(slice(i, i + 40), x[i:i + 40] + rng.uniform(.3, 1) * rng.standard_normal(40) * np.linspace(1, 0, 40)) for i in rng.integers(0, len(x) - 50, n)]; return filt(x, 900, 6000)

# two bars in D minor. Bass on every beat (oom, pah), the tune in eighths
BASS = [38, 45, 38, 45, 34, 41, 33, 40]
TUNE = [74, 77, 81, 81, 79, 77, 76, 74, 77, 81, 86, 84, 82, 81, 79, 81]
CHORD = [(62, 65, 69), (62, 65, 69), (62, 65, 69), (62, 65, 69), (58, 62, 65), (58, 62, 65), (57, 61, 64), (57, 61, 64)]

def beat(stage, i):
    b = BEAT[stage - 1]; e = b / 2; x = np.zeros(int((b + RING) * SR)); broken = stage == 3; off = rng.uniform(-.022, .022) if broken else rng.uniform(-.004, .004); wow = rng.uniform(0, .035) if broken else 0
    def add(at, g, y): k = int(at * SR); y = y[:len(x) - k]; x[k:k + len(y)] += g * y
    strong = i % 2 == 0
    # drums: bass drum on one and three, snare on two and four; the faster tunes add the off-beats and a roll into the bar line
    if strong: add(0, 1.0 if stage > 1 else .85, kick(1.2 if stage > 1 else .8))
    else: add(0, .55, snare(1.0))
    if stage >= 2: add(e, .30, snare(.6, .12)); i % 4 == 3 and [add(e + e * k / 3, .26 + .06 * k, snare(.6, .08)) for k in (1, 2)]
    if stage >= 2 and i % 4 == 0: add(0, .20, cymbal())
    if broken and rng.random() < .35: add(e * .5, .35, snare(.5, .07))             # a stick that has come loose
    # tuba: oom on the strong beat, pah above it on the weak one
    if not (broken and i in (3, 6)): add(0, .62, tuba(BASS[i], b * (.80 if strong else .45), off))
    if stage >= 2 and not strong: add(e, .34, tuba(BASS[i] + 12, e * .7, off))
    # the organ: in the slow march only the first note of each beat, held; later the whole tune and the chords on the off-beats
    lost = broken and i in (2, 5)                                                   # pipes that no longer speak
    if stage == 1: add(0, .30, reed(TUNE[2 * i], b * .9, off) + .5 * reed(TUNE[2 * i] - 12, b * .9, off))
    elif not lost:
        for k in (0, 1): add(k * e, .30, reed(TUNE[2 * i + k], e * .92, off + (rng.uniform(-.03, .03) if broken else 0), wow) + .45 * reed(TUNE[2 * i + k] - 12, e * .92, off, wow))
    if stage >= 2 and not (broken and i % 4 == 1): [add(e, .09, reed(m, e * .55, off, wow)) for m in CHORD[i]]
    if broken: add(0, .5, crackle(b + RING, 26)); x = np.tanh(x * 1.5) / 1.5
    x = filt(x, 60, 6800 if not broken else 5200); n = int(.06 * SR); x[-n:] *= np.linspace(1, 0, n); return x

def save(path, x):
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())

parts = {}
for stage in (1, 2, 3):
    bs = [beat(stage, i) for i in range(8)]; pk = max(np.abs(b).max() for b in bs); bs = [b / pk * .82 for b in bs]; parts[stage] = bs
    for i, b in enumerate(bs): save(os.path.join(OUT, f'march{stage}_{i}.wav'), b)
    print('stage', stage, 'beat', BEAT[stage - 1], 'rms', round(float(np.sqrt(np.mean(np.concatenate(bs) ** 2))), 3))

if len(sys.argv) > 2:
    # how it sounds in a fight: two rounds of each tune, and in the last one two lost beats, where everything stops for one beat
    out = np.zeros(int(60 * SR)); at = 0.0
    for stage in (1, 2, 3):
        for n in range(16):
            if stage == 3 and n in (6, 13): at += BEAT[2]
            b = parts[stage][n % 8]; k = int(at * SR); out[k:k + len(b)] += b; at += BEAT[stage - 1]
        at += .9
    save(sys.argv[2], out[:int((at + .5) * SR)] * .9)
