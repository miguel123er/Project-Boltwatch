"""Turns keyed poses into a performance: weight, overlap and real footwork.

Keys say where the body is and when a blow lands. This pass, run on every one-shot clip before it is baked, adds what keys alone lack:
hips that lead and a head that follows, soft corners, springy settling, holds that stay alive, and feet that plant and step instead of sliding."""
import numpy as np
from math import sin, cos, pi, sqrt, exp

LEAD = {'py': 1, 'pp': .8, 'pf': .6, 'px': .6, 'pu': .5, 'cy': .35, 'cp': .2, 'cr': .2, 'hy': -.9, 'hp': -.9, 'lp': -.15, 'ly': -.15}
SPRING = {'cp': (3.6, .42), 'cr': (3.2, .38), 'cy': (4.2, .5), 'pu': (3.4, .5), 'pp': (3.6, .5), 'pr': (3.2, .45), 'hp': (3.0, .36), 'hy': (3.2, .42), 'rp': (5.5, .5), 'lp': (4.2, .42), 'ly': (4.2, .45), 'wp': (6.0, .42), 'rd': (6, .55), 'ld': (5, .5)}
FEET = [s + c for s in 'LR' for c in 'rfuyp']
LIFE = (('cp', .7, .9, 0), ('cr', .6, .55, 1), ('hy', 1.1, .7, 2), ('hp', .7, 1.1, 4), ('wp', 1.0, 1.3, 3), ('px', .004, .6, 5), ('lp', .8, .9, 1.5))


def smooth(x, sigma):
    if sigma < .2: return x
    r = int(sigma * 3) + 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum(); return np.convolve(np.pad(x, r, 'edge'), k, 'valid')


def spring(x, f, z, dt):
    """Follows x without falling behind while it moves, then overshoots a little and settles when it stops."""
    w = 2 * pi * f; y, v = x[0], 0.0; out = np.empty_like(x); sub = 4; h = dt / sub; prev = x[0]
    for i, target in enumerate(x):
        vt = (target - prev) / dt
        for s in range(sub): goal = prev + (target - prev) * (s + 1) / sub; v += h * (w * w * (goal - y) + 2 * z * w * (vt - v)); y += h * v
        out[i] = y; prev = target
    return out


def perform(rig, clip, fps, weight=1.0):
    """List of poses at fps. weight 1 is the hero; a heavy robot leads, settles and steps more slowly."""
    n = round(clip.length * fps); dt = 1 / fps; ts = [min(i * dt, clip.length) for i in range(n + 1)]
    if clip.loop or clip.events.get('plain'): return [clip.sample(rig, t) for t in ts]
    keys = list(clip.sample(rig, 0)); raw = {k: np.array([clip.sample(rig, t)[k] for t in ts], float) for k in keys}; lead = .034 * weight; q = {}
    for k in keys:
        x = raw[k]
        if k in FEET or k in ('tp', 'tu', 'lg'): q[k] = x.copy(); continue
        if k in LEAD: x = np.interp(np.array(ts) + lead * LEAD[k], ts, x)
        x = smooth(x, .011 * fps * sqrt(weight))
        if k in SPRING and np.ptp(x) > 1e-6:
            f, z = SPRING[k]; y = spring(x, f / sqrt(weight), z, dt); m = .035 * weight if k in ('pu', 'rd', 'ld') else 6 if k[0] in 'cp' else 10; x = x + m * np.tanh((y - x) / m)
        q[k] = x
    # Starts and ends exactly on its keys, so one move flows into the next
    T = np.array(ts); a = np.clip(T / .05, 0, 1); b = np.clip((clip.length - T) / (.16 * weight), 0, 1); b = b * b * (3 - 2 * b)
    for k in keys:
        if k not in FEET and k not in ('tp', 'tu', 'lg'): q[k] = raw[k] + (q[k] - raw[k]) * a * b
    for k, amp, f, ph in LIFE: q[k] = q[k] + amp * np.sin(2 * pi * f / sqrt(weight) * T + ph) * a * b
    if not (np.ptp(raw['tp']) > 1 or np.ptp(raw['tu']) > .02): footwork(rig, clip, q, raw, T, dt, weight)
    elif clip.events.get('tumble'): tumble(rig, q, keys, n, dt)
    out = [{k: float(q[k][i]) for k in keys} for i in range(n + 1)]
    # The weapon never dips further into the floor than its keys ask for: it stops, and the bounce goes upwards
    def tip(p): R, o, l = rig.solve(p)['weapon']; return o[2] + R[2, 1] * l * clip.events.get('reach', 1.0)
    floor = min(tip({k: float(raw[k][i]) for k in keys}) for i in range(0, n + 1, 2))
    for p in out:
        for _ in range(30):
            if tip(p) >= floor - .004: break
            p['wp'] += 1.0 if cos(np.radians(p['wp'])) > 0 else -1.0; p['rp'] += .25
    return out


def tumble(rig, q, keys, n, dt):
    """Keeps a rolling body in touch with the floor: whatever is lowest rests on it, and the weapon is held clear."""
    R = {'pelvis': .13, 'spine': .13, 'chest': .14, 'head': .10, 'thigh': .07, 'shin': .065, 'foot': .05, 'upperarm': .07, 'forearm': .06, 'hand': .05}; fix = np.zeros(n + 1); tilt = np.zeros(n + 1)
    for i in range(n + 1):
        p = {k: float(q[k][i]) for k in keys}; on = min(1, max(0, min(p['tp'] - 15, 352 - p['tp']) / 20))
        if on <= 0: continue
        s = rig.solve(p); low = min(min(o[2], (o + B[:, 1] * l * (.45 if b == 'head' else 1))[2]) - R[b.split('.')[0]] for b, (B, o, l) in s.items() if b.split('.')[0] in R); fix[i] = -low * on
        for d in range(0, 90, 3):
            hit = False
            for sign in (1, -1):
                W, g, l = rig.solve({**p, 'tu': p['tu'] + fix[i], 'wp': p['wp'] + d * sign})['weapon']
                if min((g + W[:, 1] * .86)[2], (g - W[:, 1] * .38)[2]) > .05: tilt[i] = d * sign; hit = True; break
            if hit: break
    q['tu'] = q['tu'] + smooth(fix, .022 / dt); q['wp'] = q['wp'] + smooth(tilt, .03 / dt)


def footwork(rig, clip, q, raw, T, dt, weight):
    d = rig.d; scale = d['hip'] / .9; n = len(T); mv = clip.events.get('move') or [0, 0, 0]
    root = np.clip((T - mv[0]) / (mv[1] - mv[0]), 0, 1) * mv[2] * rig.d.get('stride', 1) ** (1 if clip.events.get('active') else 0) if mv[1] > mv[0] else np.zeros(n); D = max(4, int(round(.15 * sqrt(weight * scale) / dt))); need = .075 * scale
    st = {}
    for s in 'LR':
        own = np.ptp(raw[s + 'u']) > .03          # a foot the keys lift themselves keeps its keyed path
        wf = raw[s + 'f'] + root; wr = raw[s + 'r']; st[s] = dict(own=own, wf=wf, wr=wr, yaw=raw[s + 'y'], p=np.array([wr[0], wf[0]]), a=raw[s + 'y'][0], step=-1, air=0)
    # In a lunge the front foot is already on its way when the body starts to move, and lands with the blow
    if clip.events.get('active') and mv[1] > mv[0] and mv[0] < .10 and not st['L']['own']: st['L'].update(step=0, a0=st['L']['a'], len=max(D, int(mv[1] / dt))); st['L']['from'] = st['L']['p'].copy()
    out = {s: dict(r=np.zeros(n), f=np.zeros(n), u=np.zeros(n), y=np.zeros(n), p=np.zeros(n)) for s in 'LR'}
    for i in range(n):
        at = lambda s, j: np.array([st[s]['wr'][min(j, n - 1)], st[s]['wf'][min(j, n - 1)]])
        # Who wants to step most?
        want = []
        for s in 'LR':
            z = st[s]
            if z['own'] or z['step'] >= 0: continue
            goal = at(s, i + D); e = np.linalg.norm(goal - z['p']) + abs(z['yaw'][min(i + D, n - 1)] - z['a']) * .003 * scale; late = i + 2 * D + 2 >= n
            if e > (need if not late else .02 * scale): want.append((e, s))
        for e, s in sorted(want, reverse=True):
            other = 'R' if s == 'L' else 'L'; busy = st[other]['step'] >= 0 and i - st[other]['step'] < D * .62 or st[other]['own'] and raw[other + 'u'][i] > .02
            if not busy and i + 3 < n: z = st[s]; z['step'] = i; z['from'] = z['p'].copy(); z['a0'] = z['a']; z['len'] = min(D, n - 1 - i); break
        for s in 'LR':
            z, o = st[s], out[s]
            if z['own']:
                for c in 'rfuyp': o[c][i] = raw[s + c][i]
                continue
            u = p = 0
            if z['step'] >= 0:
                k = (i - z['step']) / z['len']; end = z['step'] + z['len']; goal = at(s, end); e = k * k * (3 - 2 * k); z['p'] = z['from'] + (goal - z['from']) * e; z['a'] = z['a0'] + (z['yaw'][min(end, n - 1)] - z['a0']) * e
                far = np.linalg.norm(goal - z['from']); u = (.03 * scale + .17 * min(far, .6 * scale)) * sin(pi * k ** .8); p = (26 * sin(pi * min(k * 1.7, 1)) - 16 * sin(pi * max(0, (k - .45) / .55))) * min(1, far / (.25 * scale))
                if k >= 1: z['step'] = -1
            o['r'][i], o['f'][i] = z['p'][0], z['p'][1] - root[i]; o['u'][i] = u + raw[s + 'u'][i]; o['y'][i] = z['a']; o['p'][i] = p + raw[s + 'p'][i]
    # The heel comes up when the leg runs out of length, as it does when you drive off the back foot
    ball = d['foot'] * .6; L = (d['thigh'] + d['shin']) * .985
    for s, side in (('L', -1), ('R', 1)):
        o = out[s]
        if st[s]['own']: pass
        else:
            heel = np.zeros(n)
            for i in range(n):
                h = np.array([q['px'][i] + side * d['hipw'] * cos(np.radians(q['py'][i])), q['pf'][i] - side * d['hipw'] * sin(np.radians(q['py'][i])), d['hip'] + q['pu'][i]]); y = np.radians(o['y'][i]); fwd = np.array([sin(y), cos(y)])
                for deg in range(0, 58, 3):
                    a = np.radians(deg); g = np.array([side * d['hipw'] * 1.1 + o['r'][i] + fwd[0] * ball * (1 - cos(a)), o['f'][i] + fwd[1] * ball * (1 - cos(a)), d['ankle'] + o['u'][i] + ball * sin(a)])
                    if np.linalg.norm(g - h) <= L: break
                heel[i] = deg
            heel = smooth(heel, .02 / dt); a = np.radians(heel); y = np.radians(o['y']); o['r'] += np.sin(y) * ball * (1 - np.cos(a)); o['f'] += np.cos(y) * ball * (1 - np.cos(a)); o['u'] += ball * np.sin(a); o['p'] += heel
        for c in 'rfuyp': q[s + c] = o[c]
    # Weight goes over the foot that stays down
    lift = smooth(np.minimum(out['L']['u'], .1 * scale) - np.minimum(out['R']['u'], .1 * scale), .035 / dt); q['px'] = q['px'] + np.clip(lift * .38, -.04 * scale, .04 * scale); q['pr'] = q['pr'] - lift / scale * 22
