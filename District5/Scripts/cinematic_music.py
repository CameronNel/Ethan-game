"""Original music and sound for the cinematic, made from nothing but arithmetic: no samples, no recordings. python cinematic_music.py out.wav"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
from cinematic_shots import SHOTS, BEAT, RUN, GAPS
SR = 48000; START = {}; b0 = 0
for s in SHOTS: START[s['name']] = b0; b0 += s['beats']
TOTAL = b0; N = int((TOTAL * BEAT + 1.0) * SR); rng = np.random.default_rng(5); DRY, WET = np.zeros((N, 2)), np.zeros((N, 2)); BAR = 3
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
filt = lambda x, f, kind='low', o=2: sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)


def put(x, beat, gain=1.0, pan=0.0, wet=.3, sec=None):
    i = int((beat * BEAT if sec is None else sec) * SR); i = max(i, 0); x = x[:max(0, N - i)]; l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    for B, g in ((DRY, gain * (1 - wet)), (WET, gain * wet)): B[i:i + len(x), 0] += x * g * l * 1.41; B[i:i + len(x), 1] += x * g * r * 1.41


def tt(sec): return np.arange(int(sec * SR)) / SR
def env(t, a, r, L): return np.clip(t / a, 0, 1) ** 1.5 * np.clip((L - t) / r, 0, 1) ** 1.2


def strings(notes, beat, beats, gain, bright=1400, a=.5, r=.7):
    L = beats * BEAT + r * .8; t = tt(L)
    for k, m in enumerate(notes):
        for v in range(4):
            f = hz(m) * 2 ** ((rng.uniform(-7, 7)) / 1200); vib = 1 + .0022 * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * t + rng.uniform(0, 6)) * np.clip(t / 1.0, 0, 1); ph = np.cumsum(f * vib) / SR + rng.uniform(); x = 2 * (ph % 1) - 1
            put(filt(filt(x, bright), 90, 'high') * env(t, a, r, L), beat, gain * .09, (v - 1.5) / 2.0, .45)


def brass(notes, beat, beats, gain):
    L = beats * BEAT + .35; t = tt(L); e = env(t, .16, .4, L)
    for m in notes:
        for v in (-4, 4):
            ph = np.cumsum(np.full(len(t), hz(m) * 2 ** (v / 1200))) / SR; x = 2 * (ph % 1) - 1; lo, hi = filt(x, 420), filt(x, 1900); w = np.clip(t / (L * .7), 0, 1); put((lo * (1 - w) + hi * w) * e, beat, gain * .11, v / 10, .4)


def box(m, beat, gain, pan=0.0):
    t = tt(2.6); f = hz(m); x = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 2.2), (2.01, .35, 3.6), (5.42, .22, 9), (8.9, .08, 16))); x[:60] *= np.linspace(0, 1, 60); put(x, beat, gain * .16, pan, .5)


def pluck(m, beat, gain, pan=0.0, damp=.994):
    f = hz(m); n = int(SR / f); L = int(.9 * SR); y = np.zeros(L + n); y[:n] = filt(rng.uniform(-1, 1, n), min(5200, f * 10)); a = y
    for i in range(n, L + n, n): j = min(n, L + n - i); p = a[i - n:i - n + j]; q = np.r_[a[max(0, i - n - 1)], p[:-1]]; a[i:i + j] = damp * .5 * (p + q)
    x = a[:L] * np.linspace(1, 0, L) ** .5; put(x, beat, gain * .5, pan, .28)


def drum(beat, gain, f0=120, f1=46, d=5.0, sec=None):
    t = tt(1.1); f = f1 + (f0 - f1) * np.exp(-t * 26); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * d) + .35 * filt(rng.normal(0, 1, len(t)), 700) * np.exp(-t * 32); put(x, beat, gain * .75, 0, .25, sec)


def tick(beat, gain, tock=False):
    t = tt(.09); x = filt(rng.normal(0, 1, len(t)), [2100, 3600] if tock else [3000, 5200], 'band') * np.exp(-t * 95) + .5 * np.sin(2 * np.pi * (1350 if tock else 1900) * t) * np.exp(-t * 120); put(x, beat, gain * .3, .25 if tock else -.25, .35)


def bell(m, beat, gain):
    t = tt(7); f = hz(m); x = sum(a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t * d) for k, a, d in ((.5, .7, .45), (1, 1, .6), (1.19, .6, .9), (1.5, .35, 1.1), (2, .6, 1.2), (2.52, .3, 1.8), (2.98, .25, 2.4), (4.1, .15, 4), (5.4, .1, 6))); x[:90] *= np.linspace(0, 1, 90); put(x, beat, gain * .22, 0, .5)


def air(beat, beats, gain, band, a=.6, r=.8, shape=None, wet=.15):
    L = beats * BEAT; t = tt(L); e = env(t, a, r, L) if shape is None else shape(t / L)
    for p in (-.8, .8): put(filt(rng.normal(0, 1, len(t)), band, 'band') * e, beat, gain, p, wet)


Dm, F, Gm, Bb, C, A_, D = (50, 57, 62, 65), (53, 57, 60, 65), (55, 58, 62, 67), (53, 58, 62, 65), (52, 55, 60, 64), (52, 57, 61, 64), (50, 57, 62, 66)
ROOT_ = {Dm: 38, F: 41, Gm: 43, Bb: 34, C: 36, A_: 33, D: 38}
PROG = [Dm, Dm, Bb, Dm, F, Gm, Bb, Gm, A_, Bb, C, Dm, A_, Bb, F, C, Bb, C, D, D]                    # one chord to a bar of three
FORCE = [.35, .45, .6, .75, .8, .75, .85, .45, .6, 1.0, 1.15, 1.0, 1.15, .75, .9, 1.05, 1.0, 1.15, 1.1, .8]
assert len(PROG) * BAR == TOTAL, (len(PROG) * BAR, TOTAL); bar = lambda n: START[n] // BAR
for i, (c, g) in enumerate(zip(PROG, FORCE)):
    b = i * BAR; last = i >= len(PROG) - 2
    if i != len(PROG) - 1: strings([n for n in c] + ([c[2] + 12, c[3] + 12] if g > .7 else []), b, 6 if last else 3, .55 * g, 800 + 1500 * g, .9 if i < 3 else .35, 2.6 if last else .7)
    t = tt((6 if last else 3) * BEAT + .3); L = t[-1]
    if i != len(PROG) - 1: put((np.sin(2 * np.pi * hz(ROOT_[c]) * t) + .35 * np.sin(4 * np.pi * hz(ROOT_[c]) * t)) * env(t, .12 if i > 2 else 1.2, .5, L), b, .2 * min(g, 1) + .04, 0, .08)
for b in range(TOTAL - 6): tick(b, .62 if b < 9 else .3 if START['run'] > b or b >= START['dusk'] else 0, b % 2 == 1)     # the tower clock
TUNE = {'dawn': [(1, 74), (2, 77), (3, 81), (5, 79), (6, 77), (7, 74), (8, 70)], 'market': [(0, 81), (1, 77), (2, 74), (3, 77), (4, 81), (5, 84)], 'canal': [(0, 82), (1, 79), (2, 74), (3, 82), (4, 77), (5, 74)], 'rain': [(0, 79), (2, 74), (3, 76), (5, 73)],
        'dusk': [(0, 82), (1, 86), (2, 89), (3, 84), (4, 81), (5, 84), (6, 88), (7, 84), (8, 79)], 'finale': [(0, 86), (1, 82), (2, 89), (3, 88), (4, 84), (5, 91), (6, 90)]}
for n, T in TUNE.items():
    for o, m in T: box(m, START[n] + o, .85 if n in ('dawn', 'rain') else 1.0, rng.uniform(-.4, .4))
for i in list(range(bar('market'), bar('rain'))) + list(range(bar('dusk'), bar('finale') + 2)):               # plucked waltz: low, high, high
    c = PROG[i]; pluck(ROOT_[c] + 12, i * 3, 1.0, -.2); [pluck(m, i * 3 + k, .5, .3) for k in (1, 2) for m in c[1:]]
for i in (bar('gate'), bar('gate') + 1): brass([ROOT_[PROG[i]] + 12, *PROG[i][1:]], i * 3, 3, 1.0); [drum(i * 3 + o, g) for o, g in ((0, 1), (1.5, .45), (2, .6), (2.5, .5))]
for i in (bar('run'), bar('run') + 1):                                                             # the run: racing figure and drums
    c = PROG[i]; fig = [c[0], c[2], c[1], c[2], c[3], c[2]]
    for k in range(12): pluck(fig[k % 6] + (12 if k % 2 else 0), i * 3 + k / 4, .85, -.5 + k / 12, .99)
    [drum(i * 3 + o, g) for o, g in ((0, 1.0), (.75, .5), (1.5, .8), (2, .5), (2.5, .7))]; brass([ROOT_[c] + 12, c[1]], i * 3, 3, .6)
for n in ('market', 'canal', 'dusk', 'finale'): drum(START[n], .7)
for i in (bar('finale'), bar('finale') + 1): brass([ROOT_[PROG[i]] + 12, *PROG[i][1:]], i * 3, 3, .75); drum(i * 3 + 2, .5)
f6 = START['finale'] + 6; drum(f6, 1.2, 130, 38, 3.2); bell(50, f6, 1.3); bell(50, f6 + 3, .7); brass([50, 57, 62, 66], f6, 3, .8); box(93, f6 + 1, .6); box(98, f6 + 2, .5)
air(START['gate'] - 1.5, 1.5, .10, [500, 5000], shape=lambda u: u ** 3); air(START['run'] - 1.5, 1.5, .12, [700, 7000], shape=lambda u: u ** 3); air(START['finale'] + 4, 2, .10, [500, 6000], shape=lambda u: u ** 3)     # risers into the cuts
air(0, 9, .035, [180, 700], 1.5, 1.0); air(START['canal'], 6, .03, [300, 1100], .3, .6); air(START['rain'] - .3, 6.6, .13, [900, 9000], .35, .5); air(START['rain'] - .3, 6.6, .07, [180, 700], .35, .5); air(START['run'], 6, .08, [350, 1600], .2, .3); air(START['finale'], 12, .03, [160, 600], .8, 2)
U = np.linspace(0, 1, 6000); P = [RUN(u) for u in U]; s0 = START['run'] * BEAT; T6 = 6 * BEAT; ph = np.floor([p[0] / 1.6 for p in P])
for k in np.nonzero(np.diff(ph))[0]:                                                              # a footstep for every stride, none in the air
    d = P[k][0]
    if not any(a - .95 < d < b + .7 for a, b, *_ in GAPS): x = tt(.16); put(filt(rng.normal(0, 1, len(x)), [140, 1500], 'band') * np.exp(-x * 42), 0, .5, .2 * (-1) ** int(ph[k]), .15, s0 + U[k] * T6)
for a, b, *_ in GAPS:
    up, dn = [s0 + float(np.interp(q, [p[0] for p in P], U)) * T6 for q in (a - .95, b + .75)]; L = dn - up; x = tt(L + .15); put(filt(rng.normal(0, 1, len(x)), [500, 3200], 'band') * np.sin(np.pi * np.clip(x / (L + .15), 0, 1)) ** 2, 0, .42, 0, .2, up); drum(0, .55, 95, 60, 16, dn)
ir_t = tt(3.0); IR = np.stack([filt(rng.normal(0, 1, len(ir_t)), 5200) * np.exp(-ir_t * 2.3) * np.clip(ir_t / .012, 0, 1) for _ in (0, 1)], 1); IR /= np.sqrt((IR ** 2).sum(0)); mix = DRY + .85 * np.stack([fftconvolve(WET[:, c], IR[:, c])[:N] for c in (0, 1)], 1)
mix = np.stack([filt(mix[:, c], 28, 'high') for c in (0, 1)], 1); mix /= np.percentile(abs(mix), 99.7) / .62; mix = np.tanh(mix * 1.05); fade = np.ones(N); n = int(2.2 * SR); fade[-n:] = np.linspace(1, 0, n) ** 1.5; fade[:SR // 10] = np.linspace(0, 1, SR // 10); mix *= fade[:, None] * .89 / abs(mix).max()
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16)); print('music %.1f s' % (N / SR), 'peak %.2f' % abs(mix).max(), 'loudness by bar', [round(20 * math.log10(1e-6 + float(np.sqrt((mix[int(i * 3 * BEAT * SR):int((i + 1) * 3 * BEAT * SR)] ** 2).mean()))), 1) for i in range(len(PROG))])
