"""Paints every pixel-art texture for the game. Run: python textures.py <output folder>
128 px tiles. World surfaces use 32 px per metre, characters 64 px per metre."""
import sys, os
import numpy as np
from PIL import Image

N = 128
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def hexes(s):
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in s.split()], float)


def noise(seed, cells, size=N):
    """Tileable smooth value noise, 0..1."""
    r = np.random.default_rng(seed).random((cells, cells))
    t = np.arange(size) * cells / size
    i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    a = r[np.ix_(i, i)] * (1 - f)[None] + r[np.ix_(i, j)] * f[None]
    b = r[np.ix_(j, i)] * (1 - f)[None] + r[np.ix_(j, j)] * f[None]
    return a * (1 - f)[:, None] + b * f[:, None]


def fbm(seed, cells=4, octaves=4, size=N):
    v = sum(noise(seed + o, cells * 2 ** o, size) * 0.5 ** o for o in range(octaves))
    return (v - v.min()) / (v.max() - v.min())


def ramp(v, colours, dither=0.55):
    """Quantise 0..1 into a colour ramp with ordered dithering."""
    c = hexes(colours); n = len(c); s = v.shape[0]
    d = np.tile(BAYER, (s // 4, s // 4)) - 0.5
    k = np.clip(np.floor(v * n + d * dither), 0, n - 1).astype(int)
    return c[k]


def blend(a, b, mask):
    return np.where(mask[..., None], b, a)


def save(name, img):
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.png'))


LIME = '6f6c5e 8a8673 a39e88 b8b29b c9c3ac d6d1bd'
LIME_D = '41423b 535349 66655a 797767 8a8776'
MOSS = '2c3a2b 3a4c33 4a603c 5c7347'
PATINA = '2f4f4b 3d655e 4c7b70 5f9183 77a596'
STEEL = '23272a 2f3538 3c4446 4b5454 5c6664'
RUST = '33211b 482e24 60402f 76503a'


def moss_over(img, seed, amount, cells=3):
    m = fbm(seed, cells, 4)
    return blend(img, ramp(fbm(seed + 9, 8, 3), MOSS), m > 1 - amount)


def blocks(seed, bw, bh, colours, joint, offset=True):
    """Cut stone: each block has its own tone, a lit top edge and a shaded bottom edge."""
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N]
    row = y // bh; sx = (x + (row % 2) * (bw // 2 if offset else 0)) % N
    col = sx // bw; tone = rng.random((N // bh, N // bw))[row, col]
    v = 0.42 + 0.3 * (tone - 0.5) + 0.42 * (fbm(seed + 1, 6, 4) - 0.5)
    iy, ix = y % bh, sx % bw
    v += 0.16 * ((iy == 1) | (ix == 1)) - 0.16 * ((iy == bh - 1) | (ix == bw - 1))
    img = ramp(v, colours)
    chip = fbm(seed + 5, 16, 2) > 0.86
    edge = (iy < 1) | (ix < 1) | (chip & ((iy < 3) | (ix < 3)))
    return blend(img, np.broadcast_to(hexes(joint)[0], img.shape), edge)


def metal(seed, colours, rust=0.0, streak=0.25):
    v = 0.5 + 0.55 * (fbm(seed, 4, 4) - 0.5)
    v += streak * (np.broadcast_to(noise(seed + 3, 32)[:1].T.T, (N, N)) - 0.5)
    img = ramp(v, colours, 0.5)
    if rust:
        img = blend(img, ramp(fbm(seed + 7, 8, 3), RUST), fbm(seed + 11, 3, 4) > 1 - rust)
    return img


def grime(img, seed, amount):
    """Dark water stains that run down the stone, in hard dithered steps."""
    run = np.clip(noise(seed, 16)[:1].repeat(N, 0) * .75 + .55 * fbm(seed + 1, 4, 4) - (1 - amount), 0, 1); k = np.floor(run * 5 + np.tile(BAYER, (N // 4, N // 4)) * .9)
    return img * (1 - .15 * np.clip(k, 0, 3))[..., None] + np.array([2, 5, 4.0]) * np.clip(k, 0, 3)[..., None]


save('limestone_wall', grime(blocks(1, 32, 16, '5f5d51 787565 918c7c a6a08b b8b29b c6c0aa', '45443b'), 31, .62))
save('wall_core', ramp(.5 + .9 * (fbm(33, 9, 3) - .5), '23251f 31322a 424137 555245 686352'))
save('limestone_plain', ramp(0.5 + 0.5 * (fbm(2, 5, 5) - 0.5), LIME))
save('limestone_trim', blocks(3, 64, 32, LIME, '5e5b4e', False))
save('flagstone', blocks(4, 32, 32, LIME_D, '33352f'))
save('flagstone_new', blocks(5, 32, 32, '7a7767 8a8674 9a9582 a7a18d', '4f4d43', False))
save('moss', ramp(fbm(6, 8, 4), MOSS))
save('patina', metal(7, PATINA, .27, .4))
save('steel', metal(8, STEEL, .14))
save('steel_rust', metal(9, STEEL, 0.52))
save('rust', ramp(fbm(10, 6, 4), RUST))
save('cloth_coat', ramp(0.5 + 0.35 * (fbm(12, 5, 3) - 0.5) + 0.10 * ((np.indices((N, N)).sum(0) % 4 < 1)), '1f2a33 283642 334452 405363', 0.3))
save('cloth_trousers', ramp(0.5 + 0.4 * (fbm(13, 5, 3) - 0.5), '37322b 453f35 544c40 62594b', 0.4))
save('leather', ramp(0.5 + 0.5 * (fbm(14, 6, 4) - 0.5), '241a16 33251e 433128 523d32', 0.4))
save('skin', ramp(0.55 + 0.25 * (fbm(15, 4, 3) - 0.5), '8a5f49 9d6e55 ae7e63 bb8c70', 0.3))
save('hair', ramp(0.5 + 0.5 * (noise(16, 32)[:1].repeat(N, 0) - 0.5) + 0.2 * (fbm(17, 4, 3) - 0.5), '17130f 221b16 2e251d 3a2f25', 0.3))
save('rag', ramp(0.5 + 0.5 * (fbm(18, 5, 4) - 0.5), '6b2f2c 7c3a34 8d473e', 0.4))

# Robot enamel: cream 1950s paint with worn patches down to grey primer and broad muted rust.
v = 0.55 + 0.5 * (fbm(20, 3, 4) - 0.5)
img = ramp(v, '77745f 8e8a74 a5a089 b6b19a c3beaa', 0.5)
w = fbm(23, 4, 4)
img = blend(img, ramp(fbm(25, 8, 3), '4b4f4c 5a5e59 696c65'), w > 0.60)
img = blend(img, ramp(fbm(29, 8, 3), '5b4636 6d533f'), (w > .55) & (noise(28, 32)[:1].repeat(N, 0) > .62))      # rust that has run down
img = blend(img, ramp(fbm(27, 8, 3), RUST), w > 0.70)
save('enamel', img)

# The same paint on small machines and furniture: mostly whole, chipped at the edges of old knocks, with a few thin runs of rust.
v = fbm(61, 9, 3); w = fbm(62, 3, 2); chip = v * .6 + w * .4 + (np.tile(BAYER, (N // 4, N // 4)) - .5) * .05; img = ramp(.56 + .30 * (fbm(63, 4, 3) - .5), '8a8672 a19d86 b6b19a c8c3ae'); img = blend(img, ramp(.3 + .5 * v, '4a4c44 5f6056 77766a'), chip > .600); img = blend(img, ramp(fbm(64, 7, 3), RUST), chip > .628)
save('enamel_small', img)


def emblem():
    """City emblem: a construction bolt inside a shield. Transparent outside."""
    s = 64; im = np.zeros((s, s, 4)); y, x = np.mgrid[0:s, 0:s]; cx = (s - 1) / 2; dx = np.abs(x - cx)
    def shield(g):
        half = np.where(y < 34, 27.0 - g, (27.0 - g) * np.sqrt(np.clip(1 - ((y - 34) / (27.0 - g)) ** 2, 0, 1)))
        return (y >= 2 + g) & (y < 61 - g) & (dx <= half)
    def put(mask, colour):
        im[mask] = [*hexes(colour)[0], 255]
    put(shield(0), '2f4f4b'); put(shield(2), '77a596'); put(shield(4), '3d655e')
    hexhead = (y >= 12) & (y < 24) & (dx < 13 - np.abs(y - 17.5) * 0.35)
    shaft = (y >= 24) & (y < 50) & (dx < 5.5)
    thread = (y >= 32) & (y < 50) & (dx < 7.0) & (((y + (x // 5)) % 4) < 2)
    put(hexhead | shaft | thread, 'c9c3ac')
    put((hexhead | shaft) & (x > cx + 2.5), '8a8673')
    put((y >= 22) & (y < 24) & (dx < 11.5), '6f6c5e')
    Image.fromarray(im.astype(np.uint8)).save(os.path.join(OUT, 'emblem.png'))




def moss_decal(i):
    """A patch of moss with a ragged dithered edge, transparent outside."""
    y, x = np.mgrid[0:64, 0:64]; r = np.hypot(x - 31.5, y - 31.5) / 32
    v = 1.05 - r * 1.15 + 0.9 * (fbm(60 + i, 4, 4, 64) - 0.5); rgb = ramp(fbm(80 + i, 6, 3, 64), MOSS)
    a = (v + (np.tile(BAYER, (16, 16)) - .5) * .16 > .42) & (r < .96)
    save(f'moss_decal{i}', np.dstack([rgb, a * 255.0]))


emblem()
for i in range(3): moss_decal(i)


def leaf(im, x, y, r, tone, rng, colours):
    """One small ivy leaf: three lobes, a lit side and a dark side."""
    h, w = im.shape[:2]; c = hexes(colours); a = rng.uniform(0, 6.28); yy, xx = np.mgrid[0:h, 0:w]; dx, dy = (xx - x), yy - y; d = np.hypot(dx, dy); th = np.arctan2(dy, dx) - a; m = (d < r * (.72 + .28 * np.cos(3 * th)))
    k = np.clip(tone + (dx - dy > 0) * 1, 0, len(c) - 1); im[m] = np.column_stack([c[k[m]], np.full(m.sum(), 255.0)])


def ivy(i):
    """A curtain of ivy, 2 by 4 metres: thick at the top, thinning to loose strands."""
    rng = np.random.default_rng(200 + i); im = np.zeros((128, 64, 4)); xs = rng.uniform(5, 59, 9); ends = rng.uniform(45, 124, 9); strands = []
    for x, e in zip(xs, ends):
        p = x
        for y in range(int(e)):
            p += rng.uniform(-.5, .5) + .25 * np.sin(y / 9 + x); p = np.clip(p, 3, 60); im[y, int(p)] = (40, 44, 32, 255)
            if rng.random() < .42 * (1 - .5 * y / e): strands.append((p + rng.normal(0, 3.2), y, e))
    for k, (x, y, e) in enumerate(sorted(strands, key=lambda s: rng.random())): leaf(im, np.clip(x, 3, 60), np.clip(y, 3, 124), rng.uniform(2.2, 4.0) * (1 - .35 * y / e), np.full(im.shape[:2], rng.integers(0, 4)), rng, '2c3d2c 3c5237 4d6841 62804e 7c9a60')
    save(f'ivy{i}', im)


def fern():
    rng = np.random.default_rng(230); im = np.zeros((64, 64, 4)); c = hexes('22301f 30442a 415a35 567044 6c8650')
    for a in np.linspace(-1.15, 1.15, 9):
        L = rng.uniform(44, 62) * (1 - .18 * abs(a)); n = 46
        for j in range(n):
            s = j / n; x = 32 + np.sin(a * (.45 + .75 * s)) * L * s * .78; y = 63 - np.cos(a * (.45 + .75 * s)) * L * s * .96; w = 7.5 * np.sin(np.pi * min(1, .12 + s * .9)) ** .8
            for q in np.arange(-w, w + .5, .5):
                if j % 3 == 0 or abs(q) < 1:
                    X, Y = int(x + q * np.cos(a)), int(y + q * np.sin(a) + abs(q) * .45)
                    if 0 <= X < 64 and 0 <= Y < 64: im[Y, X] = (*c[int(np.clip(1 + 2.6 * s + (q > 0), 0, 4))], 255)
    save('fern', im)


def crack_decal(i):
    """A crack that branches from the middle, with chipped edges."""
    rng = np.random.default_rng(240 + i); im = np.zeros((64, 64, 4))
    def run(x, y, a, L, w):
        for k in range(int(L)):
            a += rng.normal(0, .22); x += np.cos(a); y += np.sin(a)
            for q in range(-int(w * (1 - k / L)) , int(w * (1 - k / L)) + 1):
                X, Y = int(x - q * np.sin(a)), int(y + q * np.cos(a))
                if 1 < X < 62 and 1 < Y < 62: im[Y, X] = (52, 51, 43, 255)
                if 1 < X < 62 and 1 < Y < 61 and im[Y + 1, X, 3] == 0: im[Y + 1, X] = (150, 145, 126, 255)
            if rng.random() < .055 and L > 12: run(x, y, a + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), L * .5, w * .6)
    b = rng.uniform(0, 6.28); run(32, 32, b, 30, 1.2); run(32, 32, b + np.pi + rng.uniform(-.5, .5), 30, 1.2); run(32, 32, b + 1.6, 18, .9); save(f'crack_decal{i}', im)


def rust_decal():
    """Rust that has run down a wall from a pipe joint."""
    y, x = np.mgrid[0:64, 0:64]; col = noise(250, 16, 64)[:1].repeat(64, 0); edge = 1 - np.abs(x - 31.5) / 30; v = col * .9 + edge * .55 - (y / 64) * .95 + .25 * (fbm(251, 8, 2, 64) - .5)
    a = v + (np.tile(BAYER, (16, 16)) - .5) * .30 > .42; save('rust_decal', np.dstack([ramp(np.clip(.25 + .7 * v * (1 - y / 90), 0, 1), '3a2920 4d3527 634331 79533a'), a * 255.0]))


for i in range(2): ivy(i); crack_decal(i)
fern(); rust_decal()
