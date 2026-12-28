"""Models each surface as real geometry on a repeating tile, then renders the tile straight
down in Blender to BaseColor / Normal / ORM (occlusion, roughness, metallic) texture maps."""
import sys, os, math, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, OpenEXR
from scipy.spatial import Voronoi
from scipy.ndimage import gaussian_filter
from PIL import Image
from d5.core import *
from d5.nodes import G, lin

TMP = os.environ.get('D5_TMP', '/tmp') + '/tile.exr'
only = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []


class Tile:
    def __init__(s, size, seed=1):
        s.T = size; s.b = MB(seed); s.r = random.Random(seed)

    def pillow(s, poly, h, bev, jit=0.004, z=0.0, tilt=(0, 0), seg=0.05, dome=0.15, wrap=True):
        """Raised rounded slab with a chipped irregular outline."""
        r = s.r; P = np.array(poly, float); c = P.mean(0); out = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]
            n = max(1, int(np.linalg.norm(b - a) / seg))
            for k in range(n):
                q = a + (b - a) * k / n
                if k == 0:                                   # knock corners off
                    pa = P[i - 1]; q = q + ((pa - a) / np.linalg.norm(pa - a) + (b - a) / np.linalg.norm(b - a)) * bev * 0.7
                out.append(q + np.array([r.uniform(-jit, jit), r.uniform(-jit, jit)]))
        O = np.array(out); n = len(O); rad = np.linalg.norm(O - c, axis=1)[:, None]
        rings = [(0, -0.02), (0, h * 0.62), (bev * 0.45, h * 0.9), (bev, h), (None, h * (1 + dome))]
        V = []
        for ins, zz in rings:
            Q = c + (O - c) * (0.5 if ins is None else np.maximum(1 - ins / np.maximum(rad, 1e-6), 0.05))
            zj = np.array([r.uniform(-1, 1) for _ in range(n)]) * jit * (0.5 if zz > h * 0.7 else 0)
            zt = zz + (Q[:, 0] - c[0]) * tilt[0] + (Q[:, 1] - c[1]) * tilt[1] + zj
            V.append(np.column_stack([Q, z + zt]))
        V.append(np.array([[c[0], c[1], z + h * (1 + dome)]]))
        V = np.concatenate(V); F = []
        for k in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        k = len(rings) - 1
        F += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n) for i in range(n)]
        t = r.random()
        T_ = s.T
        for dx in ((-T_, 0, T_) if wrap else (0,)):
            for dy in ((-T_, 0, T_) if wrap else (0,)):
                mn = O.min(0) + (dx, dy); mx = O.max(0) + (dx, dy)
                if mx[0] < -0.05 or mx[1] < -0.05 or mn[0] > T_ + 0.05 or mn[1] > T_ + 0.05:
                    continue
                s.b.add(V + np.array([dx, dy, 0]), F, 'EL', smooth=True, tint=t)

    def base(s, z=0.0):
        T_ = s.T
        s.b.quad((-1, -1, z), (T_ + 1, -1, z), (T_ + 1, T_ + 1, z), (-1, T_ + 1, z), 'BASE', tint=0.5)


def courses(t, hs, wmin, wmax, gap, h, bev, **k):
    """Rows of blocks with staggered joints."""
    y = 0
    for hh in hs:
        n = max(2, round(t.T / t.r.uniform(wmin, wmax)))
        w = [t.r.uniform(wmin, wmax) for _ in range(n)]; f = t.T / sum(w); x = t.r.uniform(0, wmax)
        for q in w:
            q *= f
            t.pillow([(x + gap, y + gap), (x + q - gap, y + gap), (x + q - gap, y + hh - gap), (x + gap, y + hh - gap)],
                     h * t.r.uniform(0.75, 1.15), bev, **k)
            x += q
        y += hh


def split(total, a, b, r):
    o = []
    while sum(o) < total:
        o.append(r.uniform(a, b))
    f = total / sum(o)
    return [x * f for x in o]


def voro(t, n, gap, h, bev, relax=2, **k):
    P = np.array([(t.r.uniform(0, t.T), t.r.uniform(0, t.T)) for _ in range(n)])
    off = np.array([(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]) * t.T
    for it in range(relax + 1):
        Q = np.concatenate([P + o for o in off]); vo = Voronoi(Q); cells = []
        for i in range(n):
            q = i + 4 * n
            cells.append(vo.vertices[vo.regions[vo.point_region[q]]])
        if it < relax:
            P = np.array([c.mean(0) for c in cells])
    for c in cells:
        m = c.mean(0); a = np.arctan2(c[:, 1] - m[1], c[:, 0] - m[0]); c = c[np.argsort(a)]
        # drop tiny edges
        c = np.array([p for i, p in enumerate(c) if np.linalg.norm(p - c[i - 1]) > 0.02])
        d = np.linalg.norm(c - m, axis=1)[:, None]; c = m + (c - m) * (1 - gap / d)
        t.pillow(c, h * t.r.uniform(0.7, 1.2), bev, **k)


# ---------------------------------------------------------------- shader for tiles
def tile_material(name, T_, p):
    """p: ramp (stops by per-part value), mottle, mottle_col, stain, stain_col, rough, rvar, metal, bump, nscale, extra"""
    m = bpy.data.materials.new(name); m.use_nodes = True; g = G(m.node_tree)
    out = g.node('ShaderNodeOutputMaterial'); em = g.node('ShaderNodeEmission'); g.l.new(em.outputs[0], out.inputs[0])
    geo = g.node('ShaderNodeNewGeometry'); sep = g.node('ShaderNodeSeparateXYZ', Vector=geo.outputs['Position'])
    k = 2 * math.pi / T_; rad = T_ / (2 * math.pi)
    ax = g.math('MULTIPLY', sep.outputs[0], k); ay = g.math('MULTIPLY', sep.outputs[1], k)
    att = g.node('ShaderNodeAttribute', {'attribute_name': 'Wear'}); sc = g.node('ShaderNodeSeparateColor', Color=att.outputs[0])
    part = sc.outputs[1]

    def coords(sx=1, sy=1, shift=None):
        c = [g.math('MULTIPLY', g.math(f, a), rad * q) for f, a, q in (('COSINE', ax, sx), ('SINE', ax, sx), ('COSINE', ay, sy), ('SINE', ay, sy))]
        if shift is not None:
            c = [g.math('ADD', c[0], g.math('MULTIPLY', shift, 37.0)), g.math('ADD', c[1], g.math('MULTIPLY', shift, 11.0)), c[2], c[3]]
        v = g.node('ShaderNodeCombineXYZ', X=c[0], Y=c[1], Z=c[2])
        return v.outputs[0], c[3]

    def noise(scale, detail=6, rough=0.55, sx=1, sy=1, shift=None, dist=0.0):
        v, w = coords(sx, sy, shift)
        return g.node('ShaderNodeTexNoise', {'noise_dimensions': '4D'}, Vector=v, W=w, Scale=scale, Detail=detail, Roughness=rough, Distortion=dist).outputs[0]

    ctx = dict(g=g, noise=noise, part=part, sep=sep, coords=coords, geo=geo)
    s = p.get('scale', 1.0)
    col = g.ramp(part, p['ramp'])
    n1 = noise(2.2 * s, 7, 0.62)
    n2 = noise(9 * s, 6, 0.6)
    n3 = noise(38 * s, 4, 0.6)
    col = g.mix(g.math('MULTIPLY', g.rng(n1, 0.42, 0.66), p.get('mottle', 0.5)), col, lin(p['mottle_col']))
    col = g.mix(g.math('MULTIPLY', g.rng(n2, 0.5, 0.72), p.get('stain', 0.4)), col, lin(p['stain_col']))
    v = g.rng(n3, 0.3, 0.7, 0.86, 1.12)
    col = g.mix(1.0, col, g.ramp(v, [(0, 0.0), (1, 1.0)]), 'MULTIPLY') if False else g.node('ShaderNodeHueSaturation', Value=v, Color=col).outputs[0]
    rough = g.math('ADD', p.get('rough', 0.75), g.math('MULTIPLY', g.math('SUBTRACT', n2, 0.5), p.get('rvar', 0.35)))
    metal = p.get('metal', 0.0)
    h = g.math('ADD', g.math('MULTIPLY', n2, 0.6), g.math('MULTIPLY', n3, 0.4))
    if 'extra' in p:
        col, rough, metal, h = p['extra'](ctx, col, rough, metal, h)
    nrm = g.node('ShaderNodeBump', Strength=p.get('bstr', 0.6), Distance=p.get('bump', 0.01), Height=h).outputs[0]
    ao = g.node('ShaderNodeAmbientOcclusion', {'samples': 8}, Distance=p.get('ao', 0.12), Normal=nrm)
    for nm, val, sock in (('col', col, 0), ('nrm', nrm, 0), ('rough', rough, 1), ('metal', metal, 1), ('hgt', sep.outputs[2], 1), ('ao', ao.outputs['AO'], 1)):
        o = g.node('ShaderNodeOutputAOV', {'aov_name': nm}); g.set(o, sock, val)
    return m


def forge(name, T_, N, build, el, base=None, spp=5):
    if only and name not in only:
        return
    t0 = time.time(); reset(); sc = bpy.context.scene
    t = Tile(T_, sum(map(ord, name)))
    build(t)
    me_mats = {'EL': tile_material('EL', T_, el), 'BASE': tile_material('BASE', T_, base or el)}
    ob = bpy.data.objects.new('tile', t.b.mesh('tile')); sc.collection.objects.link(ob)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = T_; cam.location = (T_ / 2, T_ / 2, 5)
    sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.cycles.use_adaptive_sampling = False; sc.cycles.filter_width = 0.8
    sc.render.resolution_x = sc.render.resolution_y = N
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    vl = sc.view_layers[0]
    for a, k in (('col', 'COLOR'), ('nrm', 'COLOR'), ('rough', 'VALUE'), ('metal', 'VALUE'), ('hgt', 'VALUE'), ('ao', 'VALUE')):
        q = vl.aovs.add(); q.name = a; q.type = k
    sc.render.filepath = TMP; bpy.ops.render.render(write_still=True)
    P = {}
    with OpenEXR.File(TMP, separate_channels=True) as f:
        for part in f.parts:
            for cn, ch in part.channels.items():
                P[cn] = np.array(ch.pixels, dtype=np.float32)
    get = lambda a, c: next(v for k, v in P.items() if k.endswith(f'{a}.{c}'))
    one = lambda a: next(v for k, v in P.items() if f'.{a}.' in '.' + k or k.endswith('.' + a))
    col = np.stack([get('col', c) for c in 'RGB'], -1); nr = np.stack([get('nrm', c) for c in 'RGB'], -1)
    rough, metal, h, ao = one('rough'), one('metal'), one('hgt'), gaussian_filter(one('ao'), 1.2, mode='wrap')
    # hand-painted read: light the raised edges, darken the crevices
    px = N / T_
    w = lambda s: gaussian_filter(h, s, mode='wrap')
    curv = h - w(0.018 * px); sd = np.std(curv) + 1e-6
    edge = np.clip(curv / (2.2 * sd), 0, 1); cav = np.clip(-curv / (2.2 * sd), 0, 1)
    es = el.get('edge', 0.35)
    col = np.clip(col, 0, 1)
    col = col * (1 - 0.55 * es * cav[..., None] * 1.6) * (0.55 + 0.45 * ao[..., None])
    col = col + (1 - col) * (edge[..., None] * es * 0.28)
    srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - 0.055)
    nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-9
    sv = lambda a, n, q=91: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{TEX}/T_{name}_{n}.jpg', quality=q, subsampling=0)
    sv(srgb, 'BC', 90); sv(nr * 0.5 + 0.5, 'N', 93)
    sv(np.stack([np.clip(ao, 0, 1), np.clip(rough, 0.04, 1), np.clip(metal, 0, 1)], -1), 'ORM', 88)
    print(f'TILE {name} {time.time() - t0:.1f}s  mean {srgb.mean((0, 1)).round(2)}', flush=True)


# ---------------------------------------------------------------- extras
def x_moss(amount, c='5d6440'):
    def f(k, col, rough, metal, h):
        g = k['g']; z = k['sep'].outputs[2]; n = k['noise'](3.1, 7, 0.65)
        m = g.math('MULTIPLY', g.rng(n, 0.52, 0.64), amount)
        return g.mix(m, col, lin(c)), g.mixf(m, rough, 0.95), metal, h
    return f


def x_plaster(k, col, rough, metal, h):
    g = k['g']; v, w = k['coords']()
    n = k['noise'](1.3, 8, 0.68)
    vo = g.node('ShaderNodeTexVoronoi', {'voronoi_dimensions': '4D', 'feature': 'DISTANCE_TO_EDGE'}, Vector=g.vmath('ADD', v, g.node('ShaderNodeTexNoise', Vector=v, Scale=3.0).outputs[1]), W=w, Scale=1.7)
    crack = g.math('MULTIPLY', g.rng(vo.outputs[0], 0.0, 0.012, 1, 0), g.rng(n, 0.5, 0.6))
    col = g.mix(g.math('MULTIPLY', crack, 0.7), col, lin('4a443c'))
    st = k['noise'](2.0, 6, 0.6, sx=3.2, sy=0.35)
    col = g.mix(g.math('MULTIPLY', g.rng(st, 0.5, 0.75), 0.35), col, lin('8a7d68'))
    h = g.math('SUBTRACT', g.math('ADD', g.math('MULTIPLY', n, 1.6), g.math('MULTIPLY', h, 0.45)), g.math('MULTIPLY', crack, 1.2))
    return col, rough, metal, h


def x_grain(dark, sx=14.0, sy=0.55, amt=0.6, ring=0.35):
    def f(k, col, rough, metal, h):
        g = k['g']
        a = k['noise'](1.6, 7, 0.65, sx=sx, sy=sy, shift=k['part'])
        b = k['noise'](4.5, 5, 0.7, sx=sx * 1.6, sy=sy, shift=k['part'])
        col = g.mix(g.math('MULTIPLY', g.rng(a, 0.42, 0.62), amt), col, lin(dark))
        col = g.mix(g.math('MULTIPLY', g.rng(b, 0.56, 0.68), ring), col, lin(dark))
        return col, g.math('ADD', rough, g.math('MULTIPLY', a, 0.12)), metal, g.math('SUBTRACT', 1.0, g.math('ADD', g.math('MULTIPLY', a, 0.7), g.math('MULTIPLY', b, 0.5)))
    return f


def x_metal(rust, rust_amt, lo=0.5, hi=0.62, scratch=0.5, patina=None):
    def f(k, col, rough, metal, h):
        g = k['g']; n = k['noise'](1.9, 9, 0.68); f2 = k['noise'](7, 7, 0.65)
        m = g.math('MULTIPLY', g.rng(g.math('ADD', g.math('MULTIPLY', n, 0.72), g.math('MULTIPLY', f2, 0.28)), lo, hi), rust_amt)
        s = k['noise'](6, 3, 0.6, sx=0.3, sy=9)
        col = g.mix(g.math('MULTIPLY', g.rng(s, 0.6, 0.7), 0.25 * scratch), col, lin('e8dcc4'))
        rc = g.ramp(f2, [(0.3, rust[0]), (0.52, rust[1]), (0.72, rust[2])])
        col = g.mix(m, col, rc); rough = g.mixf(m, rough, 0.88); metal = g.mixf(m, metal, 0.08)
        if patina:
            q = g.math('MULTIPLY', g.rng(k['noise'](2.7, 8, 0.7), 0.55, 0.66), patina[1])
            col = g.mix(q, col, lin(patina[0])); rough = g.mixf(q, rough, 0.8); metal = g.mixf(q, metal, 0.15)
        return col, rough, metal, g.math('ADD', g.math('MULTIPLY', h, 0.5), g.math('MULTIPLY', g.math('MULTIPLY', m, f2), 1.4))
    return f


def x_weave(k, col, rough, metal, h):
    g = k['g']; x, y = k['sep'].outputs[0], k['sep'].outputs[1]
    f = 2 * math.pi * 110
    a = g.math('MULTIPLY', g.math('SINE', g.math('MULTIPLY', x, f)), g.math('SINE', g.math('MULTIPLY', y, f)))
    fold = k['noise'](2.4, 4, 0.5, sx=2.6, sy=0.4)
    col = g.mix(g.math('MULTIPLY', g.rng(fold, 0.45, 0.65), 0.35), col, lin('a89c86'))
    return col, rough, metal, g.math('ADD', g.math('MULTIPLY', a, 0.25), g.math('MULTIPLY', fold, 2.0))


def x_crystal(k, col, rough, metal, h):
    g = k['g']; v, w = k['coords']()
    vo = g.node('ShaderNodeTexVoronoi', {'voronoi_dimensions': '4D'}, Vector=v, W=w, Scale=5.0)
    ed = g.node('ShaderNodeTexVoronoi', {'voronoi_dimensions': '4D', 'feature': 'DISTANCE_TO_EDGE'}, Vector=v, W=w, Scale=5.0)
    c = g.node('ShaderNodeSeparateColor', Color=vo.outputs[1]).outputs[0]
    col = g.mix(0.55, col, g.ramp(c, [(0, '55585c'), (1, 'a9adb0')]))
    e = g.rng(ed.outputs[0], 0.0, 0.05, 1, 0)
    col = g.mix(g.math('MULTIPLY', e, 0.6), col, lin('8c2f2a'))
    return col, g.math('ADD', 0.18, g.math('MULTIPLY', c, 0.2)), 0.0, g.math('MULTIPLY', c, 2.0)


STONE = dict(mottle=0.45, mottle_col='7d776b', stain=0.4, stain_col='5f594f', rough=0.8, rvar=0.3, bump=0.012)


def b_ashlar(t):
    t.base(0.0); courses(t, split(t.T, 0.36, 0.5, t.r), 0.6, 1.15, 0.007, 0.03, 0.022, jit=0.003, dome=0.05)
def b_rubble(t):
    t.base(0.0); voro(t, 95, 0.014, 0.05, 0.05, 1, jit=0.006, dome=0.2)
def b_brick(t):
    t.base(0.0)
    n = 26; hh = t.T / n
    for i in range(n):
        for j in range(8):
            w = t.T / 8; x = j * w + (i % 2) * w / 2 + t.r.uniform(-.003, .003)
            t.pillow([(x + .006, i * hh + .006), (x + w - .006, i * hh + .006), (x + w - .006, (i + 1) * hh - .006), (x + .006, (i + 1) * hh - .006)],
                     0.016 * t.r.uniform(0.6, 1.25), 0.008, 0.0022, seg=0.03, dome=0.05, tilt=(t.r.uniform(-.02, .02), t.r.uniform(-.04, .04)))
def b_cobble(t):
    t.base(0.0)
    n = 22; hh = t.T / n
    for i in range(n):
        k = 17; w = [t.r.uniform(.8, 1.25) for _ in range(k)]; f = t.T / sum(w); x = t.r.uniform(0, .2)
        for q in w:
            q *= f; g = 0.007
            t.pillow([(x + g, i * hh + g), (x + q - g, i * hh + g), (x + q - g, (i + 1) * hh - g), (x + g, (i + 1) * hh - g)], 0.045 * t.r.uniform(.7, 1.2), 0.034,
                     0.004, seg=0.035, dome=0.3, tilt=(t.r.uniform(-.06, .06), t.r.uniform(-.06, .06)))
            x += q
def b_flag(t):
    t.base(0.0)
    courses(t, split(t.T, 0.55, 0.9, t.r), 0.6, 1.4, 0.009, 0.03, 0.02, jit=0.004, dome=0.03, tilt=(0.004, -0.004))
def b_slate(t):
    t.base(0.03)
    n = 12; hh = t.T / n
    for i in range(-1, n + 2):
        k = 9; w = t.T / k
        for j in range(k):
            x = j * w + (i % 2) * w / 2 + t.r.uniform(-.005, .005); L = hh * 1.9; y = i * hh + t.r.uniform(-.008, .008)
            t.pillow([(x + .003, y), (x + w - .003, y), (x + w - .003, y + L), (x + .003, y + L)], 0.012, 0.006, 0.003, z=0.055, tilt=(t.r.uniform(-.01, .01), -0.16), seg=0.04, dome=0.02, wrap=False)
            if j == k - 1 or j == 0:
                d = -t.T if j == k - 1 else t.T
                t.pillow([(x + d + .003, y), (x + d + w - .003, y), (x + d + w - .003, y + L), (x + d + .003, y + L)], 0.012, 0.006, 0.0, z=0.055, tilt=(0, -0.16), seg=0.04, dome=0.02, wrap=False)
def b_stonetile(t):
    t.base(0.05)
    n = 9; hh = t.T / n
    for i in range(-1, n + 2):
        k = 8; w = t.T / k
        for j in range(-1, k + 1):
            r = random.Random((i % n) * 100 + (j % k)); x = j * w + (i % 2) * w / 2; L = hh * 1.7; y = i * hh
            st = t.r; t.r = r
            t.pillow([(x + .005, y), (x + w - .005, y), (x + w - .005, y + L), (x + .005, y + L)], 0.03, 0.014, 0.005, z=0.08, tilt=(0, -0.15), seg=0.05, dome=0.04, wrap=False); t.r = st
def b_planks(t):
    n = 10; w = t.T / n; t.base(-0.01)
    for i in range(n):
        y0 = t.r.uniform(0, t.T); L = t.T
        t.pillow([(i * w + .003, y0), ((i + 1) * w - .003, y0), ((i + 1) * w - .003, y0 + L - .006), (i * w + .003, y0 + L - .006)], 0.02 * t.r.uniform(.8, 1.2), 0.006, 0.0015, seg=0.08, dome=0.0)
def b_plate(t):
    t.base(0.0); n = 2; w = t.T / n
    for i in range(n):
        for j in range(n):
            x, y = i * w, j * w + (i % 2) * w / 2
            t.pillow([(x + .006, y + .006), (x + w - .006, y + .006), (x + w - .006, y + w - .006), (x + .006, y + w - .006)], 0.022, 0.008, 0.001, dome=0.0, seg=.2)
            for k in range(8):
                q = (k + .5) / 8 * w
                for px, py in ((x + .07, y + q), (x + w - .07, y + q), (x + q, y + .07), (x + q, y + w - .07)):
                    t.pillow([(px + .022 * math.cos(a), py + .022 * math.sin(a)) for a in np.linspace(0, 2 * PI, 9)[:-1]], 0.018, 0.014, 0, z=0.02, dome=.25)
def b_flat(t):
    t.base(0.0)


if __name__ == '__main__':
    BR = ('6b3a1e', '8a4b22', 'a8683a')
    forge('Ashlar', 4, 2048, b_ashlar, dict(STONE, ramp=[(0, '9c9484'), (.35, 'aaa290'), (.7, 'b8af9b'), (1, '928b7e')]), dict(STONE, ramp=[(0, '6d665a'), (1, '6d665a')], bump=.02))
    forge('Rubble', 3, 2048, b_rubble, dict(STONE, ramp=[(0, '7f7a70'), (.4, '96907f'), (.75, 'a59a83'), (1, '77736c')], edge=.45), dict(STONE, ramp=[(0, '5b5449'), (1, '5b5449')], bump=.03))
    forge('Brick', 2, 2048, b_brick, dict(STONE, ramp=[(0, '7a4230'), (.3, '94523a'), (.6, 'a3654a'), (.85, '6d3a2d'), (1, 'b07c5a')], mottle_col='5e4338', stain_col='4a3a33', stain=.45, edge=.3), dict(STONE, ramp=[(0, '8d8271'), (1, '8d8271')], bump=.02))
    forge('Plaster', 4, 2048, b_flat, dict(ramp=[(0, 'd8cbb0'), (1, 'd8cbb0')], mottle=.55, mottle_col='c0b092', stain=.3, stain_col='a3937a', rough=.88, rvar=.15, bump=.02, bstr=.7, extra=x_plaster, edge=.15))
    forge('Cobble', 3, 2048, b_cobble, dict(STONE, ramp=[(0, '6f6a62'), (.4, '827b70'), (.75, '938a7b'), (1, '665f5a')], rough=.62, rvar=.4, edge=.5), dict(STONE, ramp=[(0, '4a4339'), (1, '4a4339')], bump=.03))
    forge('Flagstone', 4, 2048, b_flag, dict(STONE, ramp=[(0, '8b8577'), (.5, 'a09887'), (1, '7f7a70')], rough=.72, edge=.4), dict(STONE, ramp=[(0, '554e43'), (1, '554e43')], bump=.03, extra=x_moss(.8)))
    forge('Slate', 2, 1024, b_slate, dict(STONE, ramp=[(0, '565a5c'), (.4, '666867'), (.75, '74716a'), (1, '4d5054')], mottle_col='6e6455', stain_col='474540', rough=.6, extra=x_moss(.35, '6a6b4c'), edge=.45))
    forge('StoneTile', 3, 2048, b_stonetile, dict(STONE, ramp=[(0, '8a8272'), (.5, '9c927e'), (1, '7a7467')], extra=x_moss(.5), edge=.45))
    forge('Planks', 2, 1024, b_planks, dict(ramp=[(0, '7a5a3c'), (.5, '8c6946'), (1, '6b4d33')], mottle=.35, mottle_col='6e655a', stain=.25, stain_col='3e2f22', rough=.72, bump=.008, extra=x_grain('4b3422'), edge=.35))
    forge('Wood', 2, 1024, b_flat, dict(ramp=[(0, '5e412a'), (1, '5e412a')], mottle=.4, mottle_col='4b3524', stain=.3, stain_col='33251a', rough=.66, bump=.01, extra=x_grain('2f2016', 9, .45, .7, .5), edge=.2))
    forge('IronPlate', 4, 2048, b_plate, dict(ramp=[(0, '4f4a46'), (1, '5d5650')], mottle=.4, mottle_col='3d3936', stain=.3, stain_col='2c2927', rough=.55, metal=.85, bump=.012, extra=x_metal(BR, .95, .42, .56), edge=.4))
    forge('Iron', 2, 1024, b_flat, dict(ramp=[(0, '4a4846'), (1, '4a4846')], mottle=.4, mottle_col='3a3836', stain=.3, stain_col='2a2827', rough=.48, metal=.9, bump=.004, extra=x_metal(BR, .5, .54, .66), edge=.1))
    forge('Rust', 2, 1024, b_flat, dict(ramp=[(0, '6b4a35'), (1, '6b4a35')], mottle=.5, mottle_col='4a3529', stain=.4, stain_col='332823', rough=.75, metal=.5, bump=.01, extra=x_metal(BR, 1, .36, .52), edge=.1))
    forge('Steel', 2, 1024, b_flat, dict(ramp=[(0, '8b8d8e'), (1, '8b8d8e')], mottle=.45, mottle_col='6f7070', stain=.35, stain_col='565554', rough=.4, metal=.92, bump=.003, extra=x_metal(BR, .35, .57, .68), edge=.1))
    forge('Brass', 2, 1024, b_flat, dict(ramp=[(0, 'b98a45'), (1, 'b98a45')], mottle=.55, mottle_col='8f6530', stain=.45, stain_col='5a3f20', rough=.36, rvar=.45, metal=.95, bump=.003, extra=x_metal(('4a3018', '5b3d1f', '6f4d28'), .55, .52, .66), edge=.1))
    forge('Copper', 2, 1024, b_flat, dict(ramp=[(0, 'b06a42'), (1, 'b06a42')], mottle=.5, mottle_col='7e4527', stain=.45, stain_col='4e2c1c', rough=.38, rvar=.4, metal=.95, bump=.003, extra=x_metal(('4a2818', '5e3420', '74452a'), .45, .54, .67, patina=('6f9584', .75)), edge=.1))
    forge('CanalStone', 4, 2048, b_ashlar, dict(STONE, ramp=[(0, '777468'), (.5, '868273'), (1, '6b695f')], extra=x_moss(.85, '4d5a38'), rough=.7), dict(STONE, ramp=[(0, '3f3d33'), (1, '3f3d33')], extra=x_moss(1, '39452a'), bump=.03))
    forge('Trim', 2, 1024, b_flat, dict(STONE, ramp=[(0, 'b5ab96'), (1, 'b5ab96')], mottle=.4, mottle_col='978d7a', stain=.35, stain_col='7a705f', bump=.012, edge=.2))
    forge('Fabric', 1, 1024, b_flat, dict(ramp=[(0, 'd9cfba'), (1, 'd9cfba')], mottle=.3, mottle_col='bfb39a', stain=.2, stain_col='9a8c72', rough=.92, rvar=.08, bump=.006, extra=x_weave, edge=.05))
    forge('Dirt', 4, 1024, b_rubble if False else (lambda t: (t.base(0.012), voro(t, 160, .06, .03, .02, 0, jit=.006))), dict(STONE, ramp=[(0, '7a705f'), (1, '8f846f')], scale=2), dict(STONE, ramp=[(0, '6b5a43'), (1, '6b5a43')], mottle_col='56482f', stain_col='7d6b50', rough=.95, bump=.05, scale=1.6, extra=x_moss(.4)))
    forge('Crystal', 1, 512, b_flat, dict(ramp=[(0, '7f8386'), (1, '7f8386')], mottle=.4, mottle_col='5f6366', stain=.2, stain_col='a8abad', rough=.2, bump=.01, extra=x_crystal, edge=.05))
