"""Cuts the cinematic: computes every frame between two key pictures from their exact depth, adds rain, grade, title and fades, and joins the music.
python cinematic_cut.py keydir out.mp4 [--size 1920x804 --shots dawn,run --audio music.wav] | --check a,b,c   (rebuild key b from its neighbours a and c and compare)"""
import sys, os, glob, math, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, cv2                                              # bpy only for its vector maths
from numba import njit, prange
from mathutils import Vector, Quaternion
from cinematic_shots import SHOTS, camera, BEAT, FPS
FAR = 6000.0


def basis(sh, u):
    p, l, r = camera(sh, u); return np.array(p), np.array(((Vector(l) - Vector(p)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(r))).to_matrix())


@njit(parallel=False, cache=True)
def splat(z, K, R, t, W, H, out):
    """push the depth of one key picture into the new view; nearest surface wins"""
    f, cx, cy = K
    for y in range(H):
        for x in range(W):
            d = z[y, x]; X, Y, Z = (x + .5 - cx) / f * d, -(y + .5 - cy) / f * d, -d
            a = R[0, 0] * X + R[0, 1] * Y + R[0, 2] * Z + t[0]; b = R[1, 0] * X + R[1, 1] * Y + R[1, 2] * Z + t[1]; c = -(R[2, 0] * X + R[2, 1] * Y + R[2, 2] * Z + t[2])
            if c < .05: continue
            u, v = f * a / c + cx - .5, cy - f * b / c - .5; m = min(max(d / c, 1.0), 6.0); e = (m - 1) / 2                      # a surface that comes closer covers more pixels
            for j in range(int(math.floor(v - e)), int(math.floor(v + 1 + e)) + 1):
                for i in range(int(math.floor(u - e)), int(math.floor(u + 1 + e)) + 1):
                    if 0 <= i < W and 0 <= j < H and c < out[j, i]: out[j, i] = c


@njit(parallel=True, cache=True)
def gather(zt, zs, col, ed, K, R, t, W, H, acc, wsum, raw, wk):
    """colour of every new pixel from one key picture, where that picture really saw the same point"""
    f, cx, cy = K
    for y in prange(H):
        for x in range(W):
            d = zt[y, x]; X, Y, Z = (x + .5 - cx) / f * d, -(y + .5 - cy) / f * d, -d
            a = R[0, 0] * X + R[0, 1] * Y + R[0, 2] * Z + t[0]; b = R[1, 0] * X + R[1, 1] * Y + R[1, 2] * Z + t[1]; c = -(R[2, 0] * X + R[2, 1] * Y + R[2, 2] * Z + t[2])
            if c < .05: continue
            u, v = f * a / c + cx - .5, cy - f * b / c - .5
            if u < -.5 or v < -.5 or u > W - .5 or v > H - .5: continue
            rim = max(.002, min(1.0, min(u + .5, v + .5, W - .5 - u, H - .5 - v) / (.07 * W)))                      # fade out towards the border of the key picture, so no seam shows
            u = min(max(u, 0.0), W - 1.001); v = min(max(v, 0.0), H - 1.001); i, j = int(u), int(v); fu, fv = u - i, v - j; tol = .02 * c + .04; ws = 0.0; r0 = r1 = r2 = 0.0
            for jj in (0, 1):
                for ii in (0, 1):
                    q = (fu if ii else 1 - fu) * (fv if jj else 1 - fv); e = abs(zs[j + jj, i + ii] - c)
                    if e < tol * 2.5: q *= 1.0 if e < tol else (2.5 - e / tol) / 1.5; ws += q; r0 += q * col[j + jj, i + ii, 0]; r1 += q * col[j + jj, i + ii, 1]; r2 += q * col[j + jj, i + ii, 2]
            if ws > .02: m = min(1.0, ws * 1.5) * wk * rim * ed[j, i] / ws; acc[y, x, 0] += m * r0; acc[y, x, 1] += m * r1; acc[y, x, 2] += m * r2; wsum[y, x] += m * ws; raw[y, x] += m * ws / ed[j, i]


def border(z, n=3):
    """pixels on the outline of a nearer object: they hold a mix of two colours"""
    k = np.ones((n, n), np.uint8); return cv2.dilate(z, k) > cv2.erode(z, k) * 1.06 + .05


def load(p):
    q = np.load(p + '.npz'); im = cv2.imread(p + '.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535; z = np.minimum(q['z'], FAR).astype(np.float32); return dict(im=im, z=z, ed=np.where(border(z), .06, 1).astype(np.float32), pos=q['pos'], rot=q['rot'], lens=float(q['lens']), u=float(q['u']))


def even(parts, sky):
    """time passes between two key pictures: bring each to the brightness of the blend, so that places only one of them saw do not stand out"""
    H, W = sky.shape; q = (W // 4, H // 4); lo = lambda x: cv2.GaussianBlur(cv2.resize(x.astype(np.float32), q, interpolation=cv2.INTER_AREA), (0, 0), 12); v = [p[1] > 1e-9 for p in parts]; both = v[0] & v[1]
    B = (parts[0][0] + parts[1][0]) / np.maximum(parts[0][1] + parts[1][1], 1e-9)[..., None]
    for (a, b, c), ok in zip(parts, v):
        I = a / np.maximum(b, 1e-9)[..., None]; gain = np.ones((H, W, 3), np.float32)
        for zone in (sky, ~sky):
            m = both & ok & zone
            if m.any(): m3 = m[..., None].astype(np.float32); n = lo(m3); g = np.where(n[..., None] > .004, (lo(B * m3) + 1e-5) / (lo(I * m3) + 1e-5), 1).astype(np.float32); gain[zone] = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[zone]
        a *= gain.clip(.25, 4)


def between(keys, u, pos, rot, match=False):
    """one new view at share u, seen from pos/rot, out of the surrounding key pictures"""
    H, W = keys[0]['z'].shape; K = np.array((keys[0]['lens'] / 36 * W, W / 2, H / 2), np.float64); step = keys[1]['u'] - keys[0]['u']; near = sorted(keys, key=lambda k: abs(k['u'] - u))[:4]; zt = np.full((H, W), 1e9, np.float32)
    if abs(near[0]['u'] - u) < 1e-6: return near[0]['im'].copy(), 0.0, near[0]['z']
    for k in near: R = rot.T @ k['rot']; splat(k['z'], K, R, rot.T @ (k['pos'] - pos), W, H, zt)
    miss = zt > 1e8; far = cv2.dilate(np.where(miss, 0, zt).astype(np.float32), np.ones((3, 3), np.uint8)); zt = np.where(miss, far, zt)
    for _ in range(40):                                                    # places no key picture saw: carry on the surface behind
        m = zt <= 0
        if not m.any(): break
        zt = np.where(m, cv2.dilate(zt, np.ones((3, 3), np.uint8)), zt)
    zt[zt <= 0] = FAR; med = cv2.medianBlur(zt, 5); zt = np.where(zt > med * 1.02, med, zt); med = cv2.medianBlur(zt, 3); zt = np.where(zt > med * 1.02, med, zt)                       # pinholes in near surfaces
    zt = zt.astype(np.float32); parts = []
    for n, k in enumerate(near):
        w = max(0.0, 1 - abs(k['u'] - u) / step); w = w * w * (3 - 2 * w); a, b, c = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
        gather(zt, k['z'], k['im'], k['ed'], K, k['rot'].T @ rot, k['rot'].T @ (pos - k['pos']), W, H, a, b, c, w + (.002 if n < 2 else .0005)); parts.append((a, b, c))
    if match: even(parts, zt > FAR * .9)
    acc = sum(p[0] for p in parts); ws = sum(p[1] for p in parts); raw = sum(p[2] for p in parts)
    im = acc / np.maximum(ws, 1e-9)[..., None]; hole = ws < 1e-9
    if hole.any():
        z32 = zt.astype(np.float32); K5 = np.ones((5, 5), np.uint8); fill = lambda im, m: cv2.inpaint((im * 255).clip(0, 255).astype(np.uint8), m.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32) / 255
        big = cv2.dilate(cv2.morphologyEx(hole.astype(np.uint8), cv2.MORPH_OPEN, K5), np.ones((19, 19), np.uint8)) > 0       # around large hidden patches: fill from what lies behind, never from the object in front
        wide = big & (hole | ((ws < .15 * raw) & ~border(z32, 5))); front = big & (z32 < .85 * cv2.dilate(np.where(wide, z32, 0).astype(np.float32), np.ones((25, 25), np.uint8)))
        if wide.any(): b = fill(im, wide | front | hole); im[wide] = b[wide]
        rest = hole & ~wide
        if rest.any(): b = fill(im, rest); im[rest] = b[rest]
    im = im.astype(np.float32); zt = zt.astype(np.float32); e = cv2.GaussianBlur(border(zt).astype(np.float32), (0, 0), .7)[..., None]; im = im * (1 - e) + cv2.GaussianBlur(im, (0, 0), .75) * e      # smooth the outlines again
    return im, float(hole.mean()), zt


A = sys.argv; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d


# ------------------------------------------------------------------ clock hands: taken out of the key pictures and drawn again at the exact time of each frame
import json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PLACED = json.load(open(f'{ROOT}/Data/placements.json'))['placements']; HAND = {}; CLOCKS = {}
for n in ('Hour', 'Minute'):
    with bpy.data.libraries.load(f'{ROOT}/Blender/Assets/Hero/Clock/SM_ClockHand_{n}.blend') as (a, b): b.meshes = a.meshes
    me = b.meshes[0]; HAND[n] = [np.array([me.vertices[i].co for i in p.vertices]) for p in me.polygons]
for p in PLACED:
    if p['model'] == 'SM_ClockHand_Hour': CLOCKS[tuple(p['loc'])] = (math.radians(p['rot'][2]), p['scale'])
hours = lambda sh, u: sh['time'][0] + (sh['time'][1] - sh['time'][0]) * u


def hands(h, pos, rot, lens, z):
    """for every clock in view: its corner of the picture, and how much of each pixel the two hands cover at h o'clock"""
    H, W = z.shape; f = lens / 36 * W; pr = lambda q: (lambda c: np.stack([f * c[..., 0] / -c[..., 2] + W / 2, H / 2 - f * c[..., 1] / -c[..., 2]], -1))((q - pos) @ rot)
    for loc, (yaw, sc) in CLOCKS.items():
        L = np.array(loc); to = pos - L; d = float(-((L - pos) @ rot)[2]); c, s = math.cos(yaw), math.sin(yaw)
        if d < 2 or (to[0] * s - to[1] * c) < .15 * np.linalg.norm(to): continue
        rad = .95 * sc * f / d; x, y = pr(L)
        if rad < 6 or not (-rad < x < W + rad and -rad < y < H + rad): continue
        x0, x1, y0, y1 = max(0, int(x - rad)), min(W, int(x + rad) + 2), max(0, int(y - rad)), min(H, int(y + rad) + 2)
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        M = np.zeros(((y1 - y0) * 8, (x1 - x0) * 8), np.uint8)
        for n, a in (('Hour', h * math.pi / 6), ('Minute', h * 2 * math.pi)):
            R = np.array(((c, -s, 0), (s, c, 0), (0, 0, 1))) @ np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
            for face in HAND[n]: cv2.fillPoly(M, [((pr(face * sc @ R.T + L) - (x0, y0)) * 8).round().astype(np.int32)], 255)
        yield (slice(y0, y1), slice(x0, x1)), cv2.resize(M, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * (np.abs(z[y0:y1, x0:x1] - d) < .6 * sc)


def shot_keys(d, name):
    keys = [load(p[:-4]) for p in sorted(glob.glob(f'{d}/{name}_[0-9][0-9].npz'))]; sh = [s for s in SHOTS if s['name'] == name][0]
    for k in keys:
        for box, m in hands(hours(sh, k['u']), k['pos'], k['rot'], k['lens'], k['z']):
            im = k['im'][box]; w = cv2.dilate((m > .02).astype(np.uint8), np.ones((3, 3), np.uint8)); b = cv2.inpaint((im * 255).clip(0, 255).astype(np.uint8), w, 3, cv2.INPAINT_TELEA).astype(np.float32) / 255; im[w > 0] = b[w > 0]
    return keys


if '--check' in A:                                                          # how close is a computed frame to a real one? leave one key out and rebuild it (twice the real spacing)
    for sh in SHOTS:
        K = shot_keys(A[1], sh['name'])
        for i in range(1, len(K) - 1, max(1, len(K) // 3)):
            L = [dict(k) for j, k in enumerate(K) if j % 2 != i % 2]; im, ho, _z = between(L, K[i]['u'], K[i]['pos'], K[i]['rot']); e = np.abs(im - K[i]['im']); print(sh['name'], i, 'mean difference %.1f of 255' % (e.mean() * 255), 'PSNR %.1f dB' % (-10 * math.log10(float((e ** 2).mean()))), 'unseen %.2f %%' % (ho * 100), flush=True)
            cv2.imwrite(f"{A[1]}/chk_{sh['name']}_{i}.jpg", np.vstack([K[i]['im'], im]) * 255)
    sys.exit()

# ------------------------------------------------------------------ rain, grade, title, fades
from PIL import Image, ImageDraw, ImageFont
W, H = map(int, arg('--size', '1920x804').split('x')); want = arg('--shots', '').split(',') if arg('--shots') else [s['name'] for s in SHOTS]; rng = np.random.default_rng(3); START = {}; b0 = 0
for s in SHOTS: START[s['name']] = b0; b0 += s['beats']
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .30 * (((xx - W / 2) / (W / 2)) ** 2 * .75 + ((yy - H / 2) / (H / 2)) ** 2 * .25) ** 1.3)[..., None]; GR = [cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .7) for _ in range(8)]
DROPS = [(rng.uniform(-.1, 1.1, n), rng.uniform(0, 1, n), sp, ln, a) for n, sp, ln, a in ((420, 2.3, .05, .10), (190, 3.3, .09, .15), (60, 4.8, .16, .20))]      # three depths of rain


def rainfall(im, t):
    L = np.zeros((H, W), np.float32)
    for x, y, sp, ln, a in DROPS:
        M = np.zeros((H, W), np.uint8)
        for px, py in zip(x, (y + sp * t) % 1.25 - .15): p = (int((px + .035 * py) * W * 8), int(py * H * 8)); q = (int((px + .035 * (py + ln)) * W * 8), int((py + ln) * H * 8)); cv2.line(M, p, q, 255, 1 + (ln > .1), cv2.LINE_AA, 3)
        L += cv2.GaussianBlur(M, (0, 0), .8).astype(np.float32) / 255 * a
    return im + L[..., None] * (np.array((.92, .86, .8), np.float32) - im * .4)


def lettering(text, size, track):
    f = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', size); w = sum(f.getlength(c) + track for c in text) - track; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); x = (W - w) / 2
    return m, d, f, x, w


def title():
    out = np.zeros((H, W), np.float32); s = W / 1920
    for text, size, track, y in (('ELEMENTBORN', int(118 * s), 34 * s, .235), ('DISTRICT 5', int(44 * s), 30 * s, .405)):
        m, d, f, x, w = lettering(text, size, track)
        for c in text: d.text((x, y * H), c, font=f, fill=255, anchor='lm'); x += f.getlength(c) + track
        if size < 60 * s:
            for q in (-1, 1): a = W / 2 + q * (w / 2 + 26 * s); d.line((a, y * H, a + q * 170 * s, y * H), fill=190, width=max(1, int(2 * s)))
        out = np.maximum(out, np.asarray(m, np.float32) / 255)
    return out


PL = [(np.array(p['loc']), p['scale'], i) for i, p in enumerate(q for q in PLACED if q['model'] == 'SM_SmokePlume')]


def tile(h, w, cells, seed):
    """soft noise that repeats upwards without a seam"""
    g = np.random.default_rng(seed); out = np.zeros((h, w), np.float32)
    for k, a in enumerate((1, .55, .3, .16)): c = g.uniform(0, 1, (cells * 2 ** k, max(2, cells * 2 ** k * w // h))).astype(np.float32); c = np.vstack([c, c, c]); q = cv2.resize(c, (w, h * 3), interpolation=cv2.INTER_CUBIC)[h:2 * h]; out += a * q
    return out / 2.01


T1, T2 = tile(512, 128, 8, 1), tile(512, 128, 5, 2); py, px = np.mgrid[0:256, 0:128].astype(np.float32); py = 1 - py / 256; px = px / 64 - 1     # py: 0 at the chimney, 1 at the top


def plume(t, i):
    """how thick the smoke of chimney i is at time t: rises, widens, leans and breaks up"""
    a, b = int((t * 62 + i * 97) % 512), int((t * 41 + i * 53) % 512); n = np.roll(T1, -a, 0)[:256] * .6 + np.roll(T2, -b, 0)[:256] * .4; sway = .30 * py ** 1.4 * math.sin(i * 2.1 + t * .35) + .10 * np.sin(py * 7 - t * 1.5 + i); w = .10 + .52 * py ** .8
    return (np.exp(-((px - sway) / w) ** 2 * 1.6) * np.clip((n - .28 - .16 * py) * 3.2, 0, 1) * np.clip(py * 14, 0, 1) * np.clip((1 - py) * 1.7, 0, 1)).astype(np.float32)


def smoke(im, zt, sh, pos, rot, lens, t):
    """draws every chimney's smoke at its true place, behind whatever stands in front of it"""
    h, w = zt.shape; f = lens / 36 * w; L = []
    for loc, sc_, i in PL:
        c = rot.T @ (loc - pos); d = -c[2]
        if d > 9: L.append((d, c, sc_, i))
    for d, c, sc_, i in sorted(L, key=lambda q: -q[0]):
        x, y = f * c[0] / d + w / 2, h / 2 - f * c[1] / d; hh, ww = 11 * sc_ * f / d, 5.6 * sc_ * f / d; x0, x1, y0, y1 = int(x - ww / 2), int(x + ww / 2) + 1, int(y - hh), int(y) + 1; a0, a1, b0_, b1 = max(0, x0), min(w, x1), max(0, y0), min(h, y1)
        if a1 - a0 < 2 or b1 - b0_ < 2 or hh < 5: continue
        a = cv2.resize(plume(t, i), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA if hh < 256 else cv2.INTER_LINEAR)[b0_ - y0:b1 - y0, a0 - x0:a1 - x0]; zz = zt[b0_:b1, a0:a1]; a = a * np.clip((zz - d + 1.0) / 2.0, 0, 1) * .62 * min(1, (d - 9) / 8); reg = im[b0_:b1, a0:a1]
        far = zz > d + 1; light = SMOKE[sh['name']]; hz_ = min(.75, d / 420); back = reg[far].mean(0) if far.any() else reg.reshape(-1, 3).mean(0); col = np.array(light, np.float32) * (1 - hz_) + back * hz_; im[b0_:b1, a0:a1] = reg * (1 - a[..., None]) + col * a[..., None]
    return im


SMOKE = dict(dawn=(.62, .60, .66), market=(.80, .78, .76), canal=(.80, .78, .75), rain=(.42, .42, .42), gate=(.62, .70, .82), run=(.52, .62, .76), dusk=(.30, .27, .27), finale=(.20, .17, .16))      # blue, green, red
LIFT = dict(run=.86, canal=.90, rain=.90, dusk=.94, finale=.90)                      # brighter mid-tones where the foreground is in shade
TITLE = title(); GLOW = cv2.GaussianBlur(TITLE, (0, 0), 14 * W / 1920); sm = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1.0, max(0.0, x))); out = A[2]
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-'] + (['-i', arg('--audio')] if arg('--audio') else []) + ['-c:v', 'libx264', '-preset', 'slow', '-crf', arg('--crf', '19'), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart'] + (['-c:a', 'aac', '-b:a', '256k', '-shortest'] if arg('--audio') else []) + [out]
pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE); total = 0; worst = {}
for sh in [s for s in SHOTS if s['name'] in want]:
    K = shot_keys(A[1], sh['name']); f0, f1 = round(START[sh['name']] * BEAT * FPS), round((START[sh['name']] + sh['beats']) * BEAT * FPS)
    for n in range(f0, f1):
        u = (n - f0 + .5) / (f1 - f0)
        if '--test' in A and u > K[-1]['u']: break
        P_, R_ = basis(sh, u); im, ho, zt = between(K, u, P_, R_, abs(sh['time'][1] - sh['time'][0]) > .3)
        for box, m in hands(hours(sh, u), P_, R_, sh['lens'], zt): im[box] *= 1 - .88 * m[..., None]
        im = smoke(im, zt, sh, P_, R_, sh['lens'], n / FPS); worst[sh['name']] = max(worst.get(sh['name'], 0), ho); t = n / FPS; cy, cx = im.shape[0] // 50, im.shape[1] // 50; im = cv2.resize(im[cy:-cy, cx:-cx], (W, H), interpolation=cv2.INTER_CUBIC); im = im + .35 * (im - cv2.GaussianBlur(im, (0, 0), 1.3))
        if sh['weather'] == 'Rain': im = rainfall(im, t)
        im = im.clip(0, 1) ** LIFT.get(sh['name'], 1.0); y = im.mean(2, keepdims=True); im = im + (np.array((.012, .002, -.004), np.float32) * (1 - y) + np.array((-.014, .004, .016), np.float32) * y); im = (im + .10 * (im - .5) * (1 - abs(2 * im - 1))) * VIG           # cool shadows, warm lights, a touch of contrast
        if sh['name'] == 'finale':
            a = sm((u * sh['beats'] - 5.9) / 1.6); g = .55 + .45 * sm((u * sh['beats'] - 5.9) / 5); im = im * (1 - .28 * a) + GLOW[..., None] * a * .55 * np.array((.32, .62, 1.0), np.float32); q = (TITLE * a)[..., None] * (.9 + .1 * g); im = im * (1 - q) + q * np.array((.70, .88, .98), np.float32)
        im = im + (GR[n % 8] * .011)[..., None]; k = sm(t / 1.4) * (1 - sm((t - (b0 * BEAT - 1.3)) / 1.25)); edge = min(n - f0, f1 - 1 - n)
        if edge < 2 and n > 2 and sh['name'] in ('run', 'gate') and n - f0 < 2: im = im + (.16 if n == f0 else .06)                                       # a flash on the beat into the two big cuts
        pipe.stdin.write((im * k).clip(0, 1).__mul__(255).round().astype(np.uint8).tobytes()); total += 1
    print('CUT', sh['name'], f1 - f0, 'frames, unseen at worst %.2f %%' % (worst[sh['name']] * 100), flush=True)
pipe.stdin.close(); pipe.wait(); print('frames', total, 'seconds', round(total / FPS, 2), 'exit', pipe.returncode)
