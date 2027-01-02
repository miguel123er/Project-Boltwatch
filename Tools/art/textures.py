"""Paints every pixel-art texture for the game. Run: python textures.py <output folder>
128 px tiles. World surfaces use 32 px per metre, characters 64 px per metre."""
import math, sys, os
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
    c = hexes(colours); n = len(c); h, w = v.shape
    d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] - 0.5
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
LIME_O = '3b3a31 4f4d41 636051 757260 85816c 938f78'      # the same stone after twenty-four years outside
save('limestone_plain_old', grime(ramp(.5 + .6 * (fbm(41, 5, 5) - .5), LIME_O), 43, .60))
save('limestone_trim_old', grime(blocks(3, 64, 32, LIME_O, '2e2d26', False), 47, .58))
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
# The hero's own clothes: soft woven patches in few tones, as in the drawings
def woven(seed, colours, cells=7, loose=.34, spread=.55):
    r = np.random.default_rng(seed); px = r.random((N, N)); run = np.repeat(r.random((N, N // 2)), 2, 1); thread = .55 * px + .45 * run
    return ramp(np.clip(.5 + spread * (fbm(seed, cells, 3) - .5) + loose * (thread - .5), 0, .999), colours, .15)
save('hero_coat', woven(301, '1e2228 262b33 2e343e 383e4a'))
save('hero_canvas', woven(302, '3a3230 4a403d 5a4f4a 695d57', 8, .30, .8))
save('hero_leather', woven(303, '3a2419 4d3122 60402c 745038', 9, .30, .7))
save('hero_strap', woven(304, '33231a 443025 554030 64503e', 9, .30, .6))
save('hero_patch', woven(305, '2a1f19 382a22 463529', 8, .30, .6))
save('hero_metal', woven(309, '45464a 5b5c5e 72726f 88867f', 9, .30, .7))
save('hero_scarf', woven(306, '662a24 7c362e 924339 a65347', 9, .42, .5))
save('hero_skin', woven(307, '92644a a07054 ab7a5c b48364', 3, .10, .45))
save('hero_hair', woven(308, '1b1310 261b16 32241d 3e2e25', 6, .22, .6))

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
    """A crack that branches from the middle: now wide, now a hair, broken off in places, with a chip gone here and there."""
    rng = np.random.default_rng(240 + i); im = np.zeros((64, 64, 4)); lit = []
    def run(x, y, a, L, w):
        fat = rng.uniform(.5, 1.2); a0 = a
        for k in range(int(L)):
            a += rng.normal(0, .42) + (a0 - a) * .30; x += np.cos(a); y += np.sin(a); fat = np.clip(fat + rng.normal(0, .28), .15, 1.25); half = w * fat * (1 - k / L)
            if k > 5 and rng.random() < .07: continue
            for q in range(-int(half + .35), int(half + .35) + 1):
                X, Y = int(x - q * np.sin(a)), int(y + q * np.cos(a))
                if 1 < X < 62 and 1 < Y < 62: im[Y, X] = (30, 30, 26, 255) if abs(q) < half else (47, 46, 39, 255)
                lit.append((X, Y + 1, fat))
            if rng.random() < .06:                                      # a chip out of the edge: bare stone, darker than the face
                r = rng.uniform(1.0, 2.3); cx, cy = x + rng.uniform(-2, 2), y + rng.uniform(-2, 2)
                for Y in range(int(cy - 3), int(cy + 4)):
                    for X in range(int(cx - 3), int(cx + 4)):
                        if 1 < X < 62 and 1 < Y < 62 and np.hypot(X - cx, (Y - cy) * 1.3) < r + rng.uniform(-.5, .4) and im[Y, X, 3] == 0: im[Y, X] = (72, 70, 60, 255) if Y < cy + .6 else (92, 89, 76, 255)
            if rng.random() < .055 and L > 12: run(x, y, a + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), L * .5, w * .6)
    b = rng.uniform(0, 6.28); run(32, 32, b, 30, 1.5); run(32, 32, b + np.pi + rng.uniform(-.5, .5), 30, 1.5); run(32, 32, b + 1.6, 18, 1.1)
    for X, Y, fat in lit:                                               # only the wide parts catch light on their lower edge
        if fat > .95 and 1 < X < 62 and 1 < Y < 62 and im[Y, X, 3] == 0: im[Y, X] = (104, 101, 87, 255)
    save(f'crack_decal{i}', im)


def rust_decal():
    """Rust that has run down a wall from a pipe joint."""
    y, x = np.mgrid[0:64, 0:64]; col = noise(250, 16, 64)[:1].repeat(64, 0); edge = 1 - np.abs(x - 31.5) / 30; v = col * .9 + edge * .55 - (y / 64) * .95 + .25 * (fbm(251, 8, 2, 64) - .5)
    a = v + (np.tile(BAYER, (16, 16)) - .5) * .30 > .42; save('rust_decal', np.dstack([ramp(np.clip(.25 + .7 * v * (1 - y / 90), 0, 1), '3a2920 4d3527 634331 79533a'), a * 255.0]))


for i in range(2): ivy(i); crack_decal(i)
fern(); rust_decal()


# ------------------------------------------------------------------ Centennial Square
def stucco(seed, colours, bare):
    """Painted plaster of the fifties: stained by rain, with patches where it has come off the stone."""
    m = fbm(seed + 2, 3, 4) + (np.tile(BAYER, (N // 4, N // 4)) - .5) * .03; img = grime(ramp(.55 + .45 * (fbm(seed, 4, 4) - .5), colours), seed + 4, .55)
    img = blend(img, ramp(fbm(seed + 6, 8, 3), '4c4a40 5d5a4e 6e6a5b'), m > 1 - bare); return blend(img, np.broadcast_to(hexes('3a3932')[0], img.shape), (m > 1 - bare) & (m < 1 - bare + .018))


save('plaster_sand', grime(stucco(300, '756b55 877c63 968b70 a2977c', .42), 303, .55)); save('plaster_rose', grime(stucco(310, '684b42 78574b 876457 927263', .40), 313, .55)); save('plaster_sea', grime(stucco(320, '405850 4d675e 5b766c 69857a', .42), 323, .55))
save('setts', moss_over(blocks(330, 8, 8, '35372f 43443b 525248 605f53', '23251f'), 333, .30, 4))
y, x = np.mgrid[0:N, 0:N]; t = grime(blend(ramp(.5 + .5 * (fbm(341, 5, 3) - .5), '7c7764 8d8873 9d9882'), ramp(.5 + .5 * (fbm(342, 5, 3) - .5), '283f3b 334f49 3f655c 4c7a6e'), (x // 16) % 2 == 0), 343, .75); save('awning', t)


def words(im, text, y, size, colour, cx=None):
    from PIL import ImageDraw, ImageFont
    p = Image.fromarray(np.zeros(im.shape[:2], np.uint8)); d = ImageDraw.Draw(p); d.fontmode = '1'; f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Game/Assets/Fonts/Jersey15.ttf'), size); w = d.textlength(text, font=f); d.text(((im.shape[1] if cx is None else 2 * cx) / 2 - w / 2, y), text, fill=255, font=f); m = np.array(p) > 100; im[m, :3] = hexes(colour)[0]


def shield(s, field='3d655e'):
    """The city emblem at any size, as a mask of colours (rgba)."""
    k = s / 64; im = np.zeros((s, s, 4)); y, x = np.mgrid[0:s, 0:s]; y = y / k; dx = np.abs(x / k - 31.5)
    def sh(g): return (y >= 2 + g) & (y < 61 - g) & (dx <= np.where(y < 34, 27.0 - g, (27.0 - g) * np.sqrt(np.clip(1 - ((y - 34) / (27.0 - g)) ** 2, 0, 1))))
    for m, c in ((sh(0), '2f4f4b'), (sh(1.6), 'b0a78c'), (sh(3.6), field), ((y >= 12) & (y < 24) & (dx < 13 - np.abs(y - 17.5) * .35) | (y >= 24) & (y < 50) & (dx < 5.5) | (y >= 32) & (y < 50) & (dx < 7) & ((y + x / k / 5) % 4 < 2), 'c9c3ac'), ((y >= 22) & (y < 24) & (dx < 11.5), '6f6c5e')): im[m] = [*hexes(c)[0], 255]
    return im


def tatter(im, seed, amount=.5):
    """Holes and a torn lower edge."""
    h, w = im.shape[:2]; n = fbm(seed, 6, 3, 128)[:h, :w] if h <= 128 else fbm(seed, 6, 3, h)[:h, :w]; y = np.mgrid[0:h, 0:w][0] / h; im[(n > .93 - .10 * amount) | (n + y * 1.1 > 1.62 - .25 * amount)] = 0; return im


def banner(i, field, top, low):
    im = np.zeros((192, 64, 4)); im[...] = 255; im[..., :3] = ramp(.5 + .5 * (fbm(350 + i, 5, 3, 192)[:, :64] - .5), field); im[:4, :, :3] = im[:, :3, :3] = im[:, -3:, :3] = hexes('b0a78c')[0]
    e = shield(56); m = e[..., 3] > 0; im[66:122, 4:60][m] = e[m]; words(im, top, 18, 34, 'c9c3ac'); words(im, low, 128, 34, 'c9c3ac'); im[..., :3] *= (.80 + .30 * fbm(360 + i, 3, 4, 192)[:, :64])[..., None]; save(f'banner{i}', tatter(im, 370 + i))


def bunting():
    """A string of pennants, two metres long."""
    im = np.zeros((32, 64, 4)); y, x = np.mgrid[0:32, 0:64]; r = np.random.default_rng(380); im[:2] = [52, 50, 42, 255]
    for k, c in enumerate(('6b3731', '8f8a75', '3b5f57', '7f7b68')):
        d = np.abs(x - (8 + 16 * k)); m = (y >= 1) & (d < 7.2 * (1 - (y - 1) / (26 - 3 * (k % 2)))); col = hexes(c)[0] * (.78 + .3 * fbm(381 + k, 6, 3, 64)[:32, :, None]); im[m] = np.dstack([col, np.full((32, 64), 255.0)])[m]
    im[(fbm(386, 8, 2, 64)[:32] > .86) & (y > 4)] = 0; save('bunting', im)


def palm():
    """One frond, stem along the middle."""
    im = np.zeros((128, 64, 4)); c = hexes('26351f 34482b 466038 5b7546 738a58'); r = np.random.default_rng(390)
    for j in range(4, 126):
        s = j / 128; w = 30 * np.sin(np.pi * (.07 + .86 * s)) ** .7
        for q in (-1, 1):
            if j % 3 == 2 or r.random() < .10: continue
            tone = r.integers(0, 3)
            for k in np.arange(0, w * r.uniform(.8, 1), .5):
                Y, X = int(127 - j - k * .0 + k * .75), int(32 + q * k)
                if 0 <= X < 64 and 0 <= Y < 128: im[Y, X] = (*c[int(np.clip(tone + (q > 0) + (k > w * .6), 0, 4))], 255)
    im[:, 31:33] = [84, 88, 58, 255]; save('palm', im)


def sign(name, text, w, h, size, field, ink='c9c3ac'):
    im = ramp(.5 + .5 * (fbm(400 + w + h, 4, 3, 128)[:h, :w] - .5), field) if w <= 128 else np.tile(ramp(.5 + .5 * (fbm(400 + h, 4, 3, 128)[:h] - .5), field), (1, 2, 1))[:, :w]; im[[0, 1, h - 2, h - 1]] = im[:, [0, 1]] = im[:, [w - 2, w - 1]] = hexes('8a8673')[0]; words(im, text, (h - size) // 2 - 1, size, ink); g = fbm(430 + w, 6, 3, 128)[:h]; g = np.tile(g, (1, 2))[:, :w]; im = blend(im, np.broadcast_to(hexes('60402f')[0], im.shape), g > .87); save(name, im)


banner(0, '5f2f2c 6f3934 7c453d', '1945', '2045'); banner(1, '2f4f4b 3a5f58 476f67', '1945', '2045'); bunting(); palm(); im = shield(160); w_ = fbm(395, 7, 4, 160); im[..., :3] *= (.62 + .30 * fbm(396, 5, 4, 160))[..., None]; im[w_[..., None].repeat(4, 2) > .63] = 0; save('seal_decal', im)
sign('sign_tram', 'Harbor Works', 128, 24, 20, '1f2624 28312e 313c38'); sign('sign_yard', 'No. 4 Yard', 128, 24, 20, '3b3a33 47463d'); sign('sign_hall', 'City Hall', 128, 32, 30, '41423b 4b4c43 55564c'); sign('sign_stop', 'Centennial Square', 192, 24, 20, '2f4f4b 3a5f58'); sign('sign_toys', 'Toys', 64, 24, 20, '5f2f2c 6f3934'); sign('sign_photo', 'Photographs', 128, 24, 20, '3b3a33 47463d'); sign('sign_cakes', 'Ices', 64, 24, 20, '3d655e 4c7b70'); sign('sign_ice', 'Ice House', 128, 24, 20, '3d655e 4c7b70'); sign('sign_rope', 'Nets & Rope', 128, 24, 20, '3b3a33 47463d'); sign('sign_fruit', 'Fruit', 64, 24, 20, '2f4f4b 3a5f58'); sign('sign_soda', 'Sodas', 64, 24, 20, '5f2f2c 6f3934'); sign('sign_clay', 'Pottery', 96, 24, 20, '3b3a33 47463d'); sign('sign_gifts', 'Souvenirs', 128, 24, 20, '5f2f2c 6f3934'); sign('sign_heights', 'Cathedral Street', 192, 24, 20, '2f4f4b 3a5f58'); [sign(f'sign_bells{i}', t, 64, 20, 18, '2b2f2a 353a33') for i, t in enumerate(('1 2 3 4', '2 1 4 3', '2 4 1 3'))]; sign('sign_lift', 'Lift', 64, 24, 20, '3b3a33 47463d')


def glass():
    """Old shop and window glass: near black, with pale sky lying across it in steps, dust at the edges and a few cracks."""
    y, x = np.mgrid[0:N, 0:N]; d = (x + y * .6) % 64; v = .18 + .30 * ((d > 18) & (d < 30)) + .20 * ((d > 36) & (d < 40)) + .30 * (fbm(450, 4, 4) - .5) + .18 * (fbm(451, 10, 2) > .74); img = ramp(v, '151c1e 24302f 3a4d4d 587072 7a9292', .7); save('glass', img)


glass()


# ------------------------------------------------------------------ the home under City Hall
def mural():
    """The sky as people remember it, painted round the inside of a dome: sea and city at the foot, day on one side, night on the other. Wraps around once."""
    W, HH = 1024, 192; y, x = np.mgrid[0:HH, 0:W]; up = 1 - y / (HH - 1); n = lambda s, c, o=4: fbm(s, c * 4, o, 1024)[:HH]; day = .5 + .5 * np.cos((x - 300) / W * 2 * np.pi)
    v = .30 + .50 * (1 - up) + .16 * (n(500, 3) - .5); blue = ramp(v, '3f6470 4d7782 628c93 7da2a3 9db8b0 bccabb', .8); dusk = ramp(v, '16232d 1d2f3b 27404c 34525b 48676a 667f7b', .8); k = day + .10 * (n(501, 5) - .5); d = np.tile(BAYER, (HH // 4, W // 4)) - .5; im = np.where((k + d * .22 > .5)[..., None], blue, dusk)
    cloud = n(502, 4, 5) * (.55 + .8 * np.exp(-((up - .42) / .20) ** 2)); c = ramp(np.clip((cloud - .62) * 3.4, 0, .99), 'a9b9ae c3cabb d8d6c6'); im = blend(im, c, (cloud > .66) & (k > .45)); im = blend(im, ramp(np.clip((cloud - .6) * 3, 0, .99), '3b4f58 4b6067'), (cloud > .72) & (k <= .45))
    r = np.hypot(x - 300, (up - .60) * HH); a = np.arctan2((up - .60) * HH, x - 300); im = blend(im, np.broadcast_to(hexes('d9c48f')[0], im.shape), (r < 15) | (r > 19) & (r < 30 + 5 * (np.round(a / (np.pi / 8)) % 2)) & (np.abs((a / (np.pi / 8)) % 1 - .5) > .36)); im = blend(im, np.broadcast_to(hexes('e8dcb4')[0], im.shape), r < 11)
    m = np.hypot(x - 815, (up - .62) * HH); m2 = np.hypot(x - 823, (up - .66) * HH); im = blend(im, np.broadcast_to(hexes('cfd2c0')[0], im.shape), (m < 14) & (m2 > 12)); g = np.random.default_rng(503)
    for _ in range(190):
        sx, sy = int(g.normal(812, 120)) % W, int(g.uniform(8, 128))
        if k[sy, sx] > .40 or m[sy, sx] < 18: continue
        im[sy, sx] = hexes('d6d1bd')[0]
        if g.random() < .18: im[max(sy - 1, 0):sy + 2, sx] = im[sy, [sx - 1, (sx + 1) % W]] = hexes('b8c2b6')[0]
    for bx, by in ((420, 70), (436, 62), (452, 74), (150, 84), (166, 78)):
        for q in range(-4, 5): im[by - (4 - abs(abs(q) * 2 - 4)) // 2, bx + q] = hexes('2f3a3c')[0]
    sea = 20 + 2 * np.sin(x / W * 2 * np.pi * 24); low = (HH - y) < sea; im = blend(im, ramp(.45 + .5 * (n(504, 8, 3) - .5) + .18 * ((y + (3 * np.sin(x / 9.0)).astype(int)) % 6 < 1) + .2 * (day - .5), '23434a 2f5a5e 437271 6b9488'), low)
    for cx, side_ in ((480, 1), (965, -1)):          # the city they came from: towers, City Hall, palms
        for w, h, o in ((15, 32, -58), (20, 42, -36), (12, 27, -18), (26, 50, 4), (9, 74, 24), (9, 74, 40), (22, 40, 30), (17, 30, 58), (13, 36, 76)):
            b = (np.abs(x - cx - o) < w / 2) & (HH - y < h) ; im = blend(im, np.broadcast_to(hexes('54645f' if side_ > 0 else '243138')[0], im.shape), b); win = b & ((x - cx - o + 40) % 5 < 2) & (y % 7 < 3) & (HH - y > 22); im = blend(im, np.broadcast_to(hexes('93a096' if side_ > 0 else 'bda66d')[0], im.shape), win & (n(505 + side_, 64, 1) > (.3 if side_ > 0 else .62)))
            if h > 70: im = blend(im, np.broadcast_to(hexes('54645f' if side_ > 0 else '243138')[0], im.shape), (HH - y >= h) & (HH - y < h + 16) & (np.abs(x - cx - o) < (h + 16 - (HH - y)) * .28))
    brush = .90 + .20 * fbm(506, 96, 2, 1024)[:HH]; im = im * brush[..., None]; bare = n(507, 6) > .80; rim = (n(507, 6) > .775) & ~bare; im = blend(im, ramp(.4 + .6 * (n(508, 12, 3) - .5), LIME_D), bare); im = blend(im, np.broadcast_to(hexes('b8b29b')[0], im.shape), rim); damp = np.clip((up - .86) * 7 + n(509, 5) - .55, 0, 1); save('mural', im * (1 - .45 * damp[..., None]))


def quilt():
    """Patchwork from whatever cloth was left."""
    g = np.random.default_rng(520); cs = ['6b2f2c 7c3a34', '3d655e 4c7b70', '8f8265 a39676', '3b4f58 4b6067', '7f5a4e 936a5b', '5f5b48 74705a']; im = np.zeros((N, N, 3)); y, x = np.mgrid[0:N, 0:N]
    for j in range(8):
        for i in range(8):
            k = g.integers(len(cs)); s = 16; a = ramp(.5 + .6 * (fbm(521 + k, 8, 2)[:s, :s] - .5) + (.3 * ((x[:s, :s] + y[:s, :s]) % 6 < 2) if g.random() < .3 else 0), cs[k]); im[j * s:j * s + s, i * s:i * s + s] = a
    im[(x % 16 == 0) | (y % 16 == 0)] *= .70; im[((x % 16 == 1) & (y % 3 == 0)) | ((y % 16 == 1) & (x % 3 == 0))] = hexes('b8b29b')[0]; save('quilt', im)


def paper():
    """Writing paper with lines of ink too small to read."""
    y, x = np.mgrid[0:N, 0:N]; im = ramp(.5 + .5 * (fbm(530, 6, 3) - .5), 'b9ae90 cbc1a3 d9d0b5'); ink = (y % 4 == 1) & (fbm(531, 32, 1) > .33) & (x % 20 > 2) & (x % 20 < 18); im[ink] = hexes('4b5a5c')[0]; save('paper', im)


def chalkboard():
    """A lesson about something none of the pupils has seen."""
    w, h = 192, 96; f = np.tile(fbm(540, 4, 4, 192)[:h], (1, 1))[:, :w]; im = ramp(.45 + .5 * (f - .5), '1f2b2a 26362f 2e4038 3a4c42'); y, x = np.mgrid[0:h, 0:w]; c = hexes('c9c9b8')[0]; soft = hexes('8f9c8e')[0]; g = np.random.default_rng(541)
    words(im, 'The sky', -2, 32, 'd6d1bd', 46); r = np.hypot(x - 158, y - 24); a = np.arctan2(y - 24, x - 158); im[(np.abs(r - 11) < .8) | (r > 14) & (r < 19) & (np.abs((a / (np.pi / 6)) % 1 - .5) > .40)] = hexes('d9c48f')[0]
    for k, (t, yy) in enumerate((('high, and has no walls', 27), ('blue until evening', 41), ('water falls out of it', 55))): words(im, t, yy, 16, 'b8b29b', 64)
    words(im, 'who has seen it?', 74, 16, 'd9c48f', 54); hz = np.abs(y - (64 + 2 * np.sin(x / 7.0))) < .8; im[hz & (x > 128) & (x < 186)] = soft
    for q in range(3): cx, cy = 140 + q * 17, 44 + (q % 2) * 6; e = np.hypot((x - cx) / 1.8, y - cy); im[np.abs(e - 4.2) < .6] = c
    for q in range(14): sx = 130 + q * 4; im[82:84, sx:sx + (3 if q in (1, 2, 5, 9, 10, 12) else 1)] = c         # letters in Morse
    wipe = fbm(542, 5, 3, 192)[:h, :w] > .74; im[wipe] = im[wipe] * .8 + soft * .2; save('chalkboard', im)


def drawings():
    """Three children's drawings, side by side: the sun, a house with a door to the outside, a robot that waves."""
    im = np.tile(ramp(.5 + .5 * (fbm(550, 6, 3)[:32] - .5), 'b9ae90 cbc1a3 d9d0b5'), (1, 1, 1))[:, :96]; y, x = np.mgrid[0:32, 0:96]; put = lambda m, c: im.__setitem__(m, hexes(c)[0])
    r = np.hypot(x - 16, y - 12); a = np.arctan2(y - 12, x - 16); put((r < 6) | (r > 7.5) & (r < 11) & (np.abs((a / (np.pi / 4)) % 1 - .5) > .36), 'b38f4a'); put((y > 24) & (y < 27) & (x > 3) & (x < 29), '4c7b70'); put((x > 42) & (x < 56) & (y > 15) & (y < 27), '936a5b'); put((y > 7) & (y <= 15) & (np.abs(x - 49) < (y - 6) * 1.1), '6b2f2c'); put((x > 46) & (x < 51) & (y > 19) & (y < 27), '3b4f58'); put((y > 2) & (y < 6) & (x > 35) & (x < 62) & ((x + y) % 5 < 3), '4b6067')
    put((x > 75) & (x < 85) & (y > 12) & (y < 24), '54645f'); put((x > 77) & (x < 83) & (y > 5) & (y < 12), '54645f'); put((y == 8) & ((x == 78) | (x == 81)), 'd9d0b5'); put((np.abs(x - 85 - (16 - y) * .7) < 1) & (y > 7) & (y < 17), '54645f'); put(((x == 77) | (x == 82)) & (y > 23) & (y < 28), '54645f'); put((x % 32 < 1) | (x % 32 > 30), '5f5b48'); save('drawings', im)


def enamel_red():
    """The red of the city's post boxes after twenty-five summers in salt air: faded, streaked, and rust that creeps out of every old chip and runs down."""
    run = noise(566, 32)[:1].repeat(N, 0); img = ramp(.5 + .42 * (fbm(560, 4, 4) - .5) + .10 * (fbm(561, 2, 2) - .5) + .16 * (run - .5), '43201d 54282a 642f2a 733a33 7f463c'); chip = .72 * fbm(562, 5, 4) + .28 * fbm(565, 12, 2); below = np.max([np.roll(chip, k, 0) - .0045 * k for k in range(0, 30, 2)], 0)
    img = blend(img, ramp(fbm(564, 9, 3) * .6, '3a1f1b 4c2821 5c3227'), (below > .600) & (run > .46)); img = blend(img, np.broadcast_to(hexes('94685a')[0], img.shape), (chip > .610) & (chip <= .628)); return blend(img, ramp(fbm(563, 8, 3), RUST), chip > .628)


def parade_ochre():
    """The Drummer's shell: parade yellow that has seen forty summers outside."""
    img = ramp(.5 + .36 * (fbm(570, 4, 4) - .5) + .10 * (fbm(571, 2, 2) - .5), '43351c 574425 6c5630 82693d'); chip = fbm(572, 9, 3); img = blend(img, ramp(fbm(573, 8, 3), RUST), chip > .77); return blend(img, np.broadcast_to(hexes('9a8660')[0], img.shape), (chip > .752) & (chip <= .77))


def drumskin():
    """Parchment, browned by rain and mallets."""
    img = ramp(.5 + .42 * (fbm(580, 3, 4) - .5) + .12 * (fbm(581, 1, 2) - .5), '5d5340 746850 887b60 9a8d70'); return blend(img, ramp(fbm(583, 6, 3), '3b3226 4b4030 5a4d3a'), fbm(582, 5, 3) > .70)


mural(); quilt(); paper(); chalkboard(); drawings(); save('post_red', enamel_red()); save('parade_ochre', parade_ochre()); save('drumskin', drumskin())

def glassy(seed, colours, shine):
    """Old glass: dark, a little uneven, with upright streaks of light and dust in the lower half."""
    img = ramp(.42 + .45 * (fbm(seed, 6, 3) - .5), colours, .5); x = np.broadcast_to(np.arange(N)[None, :], (N, N)); w = noise(seed + 3, 8)
    img = blend(img, np.broadcast_to(hexes(shine)[0], img.shape), ((x % 16) == 4) & (w > .30)); img = blend(img, np.broadcast_to(hexes(shine)[1], img.shape), ((x % 16) == 5) & (w > .45)); return blend(img, ramp(fbm(seed + 5, 9, 2), '4a4a3a 5d5c49'), fbm(seed + 6, 10, 3) > .80)


def peel(seed, colours, rot=.74, cells=14, dots=None):
    """Fruit skin, left a day too long in the heat."""
    img = ramp(.55 + .5 * (fbm(seed, cells, 2) - .5), colours, .6)
    if dots: img = blend(img, np.broadcast_to(hexes(dots)[0], img.shape), np.random.default_rng(seed + 2).random((N, N)) > .90)
    return blend(img, ramp(fbm(seed + 4, 12, 2), '2a2018 3d2d1f 51402a'), fbm(seed + 7, 9, 3) > rot)


def rotten(img, seed, mould=.70, soft=.60):
    """Fruit nobody has sold for years: gone brown, with black soft spots and grey-green mould in patches."""
    img = np.asarray(img, float); grey = img.mean(-1, keepdims=True); img = (img * .45 + grey * .55) * np.array([.72, .60, .46]); img = blend(img, ramp(fbm(seed, 10, 2), '120d09 1d140d 2b1e13'), fbm(seed + 3, 5, 3) > soft)
    return blend(img, ramp(.5 + .9 * (fbm(seed + 6, 16, 2) - .5), '4c5646 6d7662 8f9684'), fbm(seed + 9, 6, 3) > mould)


def props_():
    x, y = np.meshgrid(np.arange(N), np.arange(N)); wob = (noise(611, 16) * 3).astype(int)
    for n, k, c, sh in (('glass_green', 600, '16261c 1e3526 284632 34573d', '7d9c7c 4f7257'), ('glass_amber', 620, '2a170c 3d2312 543218 6b4320', 'b08a54 805b32'), ('glass_aqua', 640, '35504c 446460 567873 698c86', 'b2c6ba 8aa79d')): save(n, glassy(k, c, sh))
    img = glassy(660, '4a1f14 65301a 7f4420 965c2b', 'c09a68 a06f42'); save('preserve', img)
    save('peel_orange', rotten(peel(670, '6e3a14 8d4f1a a96623 bb7c32', .80), 1300)); save('peel_mango', rotten(blend(peel(680, '7a5a1e 97752a ad8b38', .80), ramp(fbm(684, 6, 3), '6c2f1e 874127'), fbm(685, 4, 3) > .58), 1320)); save('peel_papaya', rotten(peel(690, '4d5a24 6d7230 918238 a98d3c', .78), 1340))
    m = ((x + wob) // 5) % 2; img = blend(ramp(.5 + .5 * (fbm(700, 12, 2) - .5), '1d3320 26422a 315234'), ramp(.5 + .5 * (fbm(703, 12, 2) - .5), '6f8350 82945e 93a46c'), m == 1); save('peel_melon', rotten(blend(img, ramp(fbm(705, 12, 2), '2a2018 3d2d1f'), fbm(706, 8, 3) > .84), 1360))
    d = ((x + y) % 6 == 0) | ((x - y) % 6 == 0); img = blend(ramp(.5 + .6 * (fbm(710, 12, 2) - .5), '6a4a1c 87602a a17a38'), np.broadcast_to(hexes('3d2a14')[0], (N, N, 3)), d); save('peel_pine', rotten(blend(img, np.broadcast_to(hexes('c2a05a')[0], img.shape), ((x + y) % 6 == 3) & ((x - y) % 6 == 3)), 1380))
    save('peel_banana', rotten(peel(720, '7d6a22 9c862e b39c3e', .70), 1400)); img = ramp(.5 + .9 * (noise(730, 64)[:, :1].repeat(N, 1) - .5) + .3 * (fbm(731, 16, 2) - .5), '2c1d13 3d291a 523824 66482f', .5); save('coco', rotten(img, 1420, .78, .66))
    save('pulp_orange', rotten(peel(740, '9a5a20 b9742c cd9040', .90), 1440, .74, .66)); save('pulp_red', rotten(peel(750, '7c2620 99362a ad4c38', 1.1, 14, '20140f'), 1460, .70, .62)); save('pulp_pale', rotten(peel(760, '9c9268 b4aa80 c8c09a', .92), 1480, .70, .62))
    b = (y // 2 + (noise(770, 8) * 5).astype(int)) ; img = ramp(.5 + .55 * (noise(771, 64)[:, :1].repeat(N, 1) - .5) + .45 * (fbm(772, 5, 3) - .5), '2e241a 423425 57452f 6d583d', .5); img = blend(img, np.broadcast_to(hexes('211911')[0], img.shape), (noise(773, 24)[:, :] > .88)); save('crate_wood', moss_over(img, 774, .16, 4))
    save('brass', metal(795, '3a2b18 5c4526 80633a a5834f c4a468', .10, .35)); save('terracotta', blend(peel(780, '4f2a1c 663826 7d4a32 8e5a3e', 1.1), ramp(fbm(783, 8, 2), '8b8266 9c9478'), fbm(784, 6, 3) > .80))
    save('label', blend(ramp(.5 + .6 * (fbm(790, 8, 3) - .5), '7d7353 91875f a89c74'), np.broadcast_to(hexes('5a2c22')[0], (N, N, 3)), (y % 8 < 2) | ((y % 8 == 5) & (x % 7 < 5))))


props_()


# ------------------------------------------------------------------ painted wood and boards, and twigs
def paint(seed, colours, under='2f261e 43362a 57483a'):
    """Oil paint on boards, twenty-four summers old: one even tone gone chalky, rain stains, flakes off at a few places only."""
    f = fbm(seed + 2, 13, 3) * .72 + fbm(seed + 3, 4, 2) * .28 + (np.tile(BAYER, (N // 4, N // 4)) - .5) * .02; img = ramp(.55 + .34 * (fbm(seed, 4, 3) - .5) + .10 * (noise(seed + 5, 64)[:1].repeat(N, 0) - .5), colours); img = blend(img, ramp(fbm(seed + 6, 8, 3), under), f > .665); return grime(img, seed + 8, .50)


def chipped(seed, colours, under, edge, keep=.63, cells=24):
    """Plating of old robots: paint in small flakes with a pale broken rim, rust under it. Fine enough for pieces the size of a hand."""
    f = fbm(seed + 2, cells, 2) * .62 + fbm(seed + 3, 9, 2) * .38 + (np.tile(BAYER, (N // 4, N // 4)) - .5) * .02; img = ramp(.5 + .62 * (fbm(seed, 10, 3) - .5) + .16 * (noise(seed + 5, 64) - .5), colours); img = blend(img, np.broadcast_to(hexes(edge)[0], img.shape), f > keep - .030); return blend(img, ramp(fbm(seed + 6, 16, 2), under), f > keep)


def oak():
    """Old oak boards: grain from top to bottom, gone grey and black where the rain runs."""
    img = ramp(.5 + .60 * (noise(801, 64)[:1].repeat(N, 0) - .5) + .42 * (fbm(802, 5, 3) - .5), '2a221b 3a2f25 4c3e31 5d4e3e 6d5d4b', .5); return blend(img, np.broadcast_to(hexes('17120e')[0], img.shape), (noise(804, 32)[:1].repeat(N, 0) > .80) & (fbm(805, 4, 3) > .48))


def leaves():
    """A spray of leaves on a twig, for the crown of a small tree. Its foot is in the middle of the lower edge."""
    im = np.zeros((64, 64, 4)); r = np.random.default_rng(820); g = hexes('1f2c1c 2b3d25 3a5130 4b653c 5d7848'); y, x = np.mgrid[0:64, 0:64]
    def twig(a, b): n = 40; [im.__setitem__((slice(int(py), int(py) + 1), slice(int(px), int(px) + 1)), [58, 44, 32, 255]) for px, py in ((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1))]
    ends = [((32, 63), (32, 20)), ((32, 50), (14, 34)), ((32, 46), (50, 32)), ((32, 34), (20, 14)), ((32, 32), (45, 12))]
    for a, b in ends: twig(a, b)
    for a, b in ends:
        for k in np.linspace(.30, 1.05, 8):
            px, py = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k; s = r.choice((-1, 1)); ang = math.atan2(b[1] - a[1], b[0] - a[0]) + s * r.uniform(.5, 1.2); L = r.uniform(7, 10); cx, cy = px + math.cos(ang) * L / 2, py + math.sin(ang) * L / 2; u = (x - cx) * math.cos(ang) + (y - cy) * math.sin(ang); v = -(x - cx) * math.sin(ang) + (y - cy) * math.cos(ang); m = np.abs(v) < 2.3 * np.sqrt(np.clip(1 - (2 * u / L) ** 2, 0, 1)); t = int(r.integers(1, 4)); im[m] = [*g[t], 255]; im[m & (v < -.6)] = [*g[min(4, t + 1)], 255]; im[m & (np.abs(v) < .5)] = [*g[t - 1], 255]
    save('leaves', im)


save('oak', oak()); save('paint_rose', paint(830, '6b4740 7a544b 866056 906a5f')); save('paint_cream', paint(840, '7d745c 8d8369 9a9076 a49b82')); save('paint_mint', paint(850, '435f55 4f6e63 5c7b6f 68877a')); save('paint_red', paint(860, '5a2d28 6a3630 794038 85493f')); leaves()


def porcelain():
    """Enamelled sheet metal of desks, lockers and lamp shades: ivory gone dull, and where it was knocked a small chip down to black iron, a rim of rust and a run of brown water under it."""
    img = grime(ramp(.5 + .40 * (fbm(891, 4, 3) - .5) + .10 * (noise(892, 64)[:1].repeat(N, 0) - .5), '7b7763 8c8871 9c977f aaa58d', .45), 893, .44); r = np.random.default_rng(894); y, x = np.mgrid[0:N, 0:N]; rough = fbm(895, 24, 2)
    for i in range(17):
        cx, cy, k = r.integers(0, N), r.integers(0, N), r.choice((1.3, 1.8, 2.6, 4.2), p=(.35, .3, .25, .10)); dx, dy = (x - cx + N // 2) % N - N // 2, (y - cy + N // 2) % N - N // 2; d = np.hypot(dx * r.uniform(.8, 1.3), dy) + (rough - .5) * k * 2.2
        L = k * r.uniform(3, 7); run = (np.abs(dx + .6 * np.sin(dy * .5)) < k * .55 * (1 - dy / L * .6)) & (dy > 0) & (dy < L) & ((dy / L) * .9 < np.tile(BAYER, (N // 4, N // 4)) + .25); img[run] = img[run] * .45 + hexes('6b4a30')[0] * .55
        img[d < k + 1.0] = hexes('6e4a31')[0]; img[d < k] = hexes('3a2c24')[0]; img[d < k - 1.3] = hexes('211d1a')[0]
    return img


def carton():
    """Brown board of packing boxes, damp at the bottom, with a strip of old paper tape."""
    img = ramp(.5 + .36 * (fbm(901, 4, 3) - .5) + .12 * (noise(902, 64)[:, :1].repeat(N, 1) - .5), '49392a 5b4835 6d5842 7e6850', .5); return grime(img, 903, .55)


def bark():
    """Trunk of a royal palm: smooth and grey, with a ring wherever a leaf once sat."""
    img = ramp(.5 + .46 * (fbm(871, 5, 3) - .5) + .30 * (noise(872, 40)[:1].repeat(N, 0) - .5), '37352f 45433b 545147 635f53 726d5f', .5); r = np.random.default_rng(873); y = 0
    while y < N - 4:
        k = (np.round(y + 1.4 * np.sin(np.arange(N) / N * 2 * np.pi * r.integers(1, 3) + r.uniform(0, 6)))).astype(int) % N; x = np.arange(N); img[k, x] = hexes('26241f')[0]; img[(k + 1) % N, x] = img[(k + 1) % N, x] * 1.16 + 5; y += int(r.integers(7, 12))
    return np.clip(blend(img, ramp(fbm(874, 4, 3), '28301f 353f28 434d32', .5), fbm(875, 4, 3) > .60), 0, 255)


def shaft():
    """The smooth green neck between trunk and leaves."""
    return ramp(.5 + .5 * (noise(881, 48)[:1].repeat(N, 0) - .5) + .4 * (fbm(882, 4, 3) - .5), '2a3a22 35492a 425833 50683d 5d7547', .5)


def poster(i):
    """Printed for the hundredth birthday, pasted up in frames and rained on ever since. 48 by 64 pixels, for a sheet of 90 by 120 cm."""
    h, w = 64, 48; y, x = np.mgrid[0:h, 0:w]; im = np.zeros((h, w, 3)); c = lambda k: hexes(k)[0]
    if i == 0:                   # rays behind the towers of the city
        a = np.arctan2(40 - y, x - 23.5); im[...] = c('a3946c'); im[(np.floor(a / .26) % 2) == 0] = c('93654a'); im[y > 41] = c('2f4f4b')
        for x0, x1, t in ((4, 11, 30), (11, 17, 24), (18, 29, 15), (30, 36, 26), (36, 44, 33)): im[(y >= t) & (y <= 46) & (x >= x0) & (x <= x1)] = c('26302d')
        im[(np.abs(x - 23.5) < 1) & (y >= 8) & (y < 16)] = c('26302d'); im[(y % 4 == 1) & (x % 3 == 1) & (y > 27) & (y < 45) & (x > 18) & (x < 29)] = c('b79a5c'); words(im, '100', 1, 16, '4a2723'); words(im, 'YEARS', 47, 16, 'b0a78c')
    else:                        # the tram along the sea
        im[:] = c('8d9a88'); im[y > 24] = c('3f655c'); im[(y > 24) & ((y * 3 + x // 4) % 7 == 0)] = c('5b766c'); im[y > 42] = c('746850'); b = (y > 20) & (y < 41) & (x > 5) & (x < 43); im[b] = c('6a2f2b'); im[b & (y < 30)] = c('a3946c'); im[b & (y > 22) & (y < 29) & (x % 6 > 1)] = c('26302d'); im[(np.hypot(x - 13.5, y - 41) < 3) | (np.hypot(x - 34.5, y - 41) < 3)] = c('1f2624'); words(im, 'TO THE', 0, 15, '2f2d26'); words(im, 'HARBOR', 46, 15, 'b0a78c')
    im = im * (.74 + .34 * fbm(870 + i, 4, 4, 64)[:h, :w])[..., None]; t = fbm(880 + i, 6, 3, 64)[:h, :w] + .10 * (y > 52) + .10 * (x > 42); im = blend(im, ramp(fbm(884, 7, 2, 64)[:h, :w], "4b4435 5d5543 6c6450"), t > .775); im[[0, h - 1]] = im[:, [0, w - 1]] = c('7d7353'); save(f'poster{i}', im)


poster(0); poster(1); save('bark', bark()); save('neck', shaft()); save('porcelain', porcelain()); save('carton', carton())
# ---- Armour (armour.py)
save('armour_teal', chipped(910, '35484a 465b59 566e69 678078', '33211a 4a2e21 633d29', '8c8a72', .56)); save('armour_cream', chipped(920, '6b6350 7c735c 8f856b a0967b', '3a2a20 54392a 6b4a34', 'b3a98d', .60)); save('armour_steel', chipped(930, '403d3a 4f4c47 5f5b54 6f6a61', '3b2a21 4a3428', '777268', .66))
save('armour_stone', chipped(940, '4b4941 5f5b50 737060 888371', '464b23 5a5f2e 6d7339', '9d9684', .68, 14)); save('armour_iron', chipped(950, '23242a 2f3136 3d4045 4f5256', '35241d 46301f 5a3d2a', '666762', .72))
save('armour_olive', chipped(960, '3d3519 4d4422 5d5229 6e6233', '35241a 47301f 593d29', '70643a', .75)); save('armour_hide', chipped(970, '6a5d48 7c6e56 8f8067 a29278', '4a3a2a 5b4835 6b5640', '75664e', .70, 10))
save('armour_maroon', chipped(980, '331a18 42221e 522b25 60352d', '261815 33221c 412c24', '6b4238', .68)); save('armour_red', chipped(990, '371416 48191b 591f21 6a282a', '211c1b 302a27 403733', '8a4f48', .66))
save('armour_bone', chipped(1000, '5b5444 6d6551 7f765f 918870', '3a241a 52331f 6b4429', '9c937a', .745)); save('armour_rubber', chipped(1010, '131416 1b1d1f 25272a 313438', '24211e 302b26 3c362f', '3d4043', .80))
save('armour_glass', ramp(.35 + .4 * (fbm(1020, 3, 2) - .5) + .9 * (fbm(1021, 2, 2) > .74), '0a0d0f 101619 182125 2a373c 445358')); save('armour_bristle', woven(1030, '3a1010 561718 74201f 8f2b27', 9, .5, .6))
