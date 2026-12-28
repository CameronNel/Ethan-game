"""Builds the ground, canal and water for the street plan, then assembles Blender/D5_Map.blend from linked models.
Usage: python 05_assemble_map.py [--ground] [--map]   (both when no flag is given)"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from d5.core import *
import d5.core_tiles
from d5.nodes import G, lin
from d5.plan import *
A = sys.argv; ALL = '--ground' not in A and '--map' not in A
P = json.load(open(f'{ROOT}/Data/placements.json')); GD = f'{BLEND}/Assets/Ground'; os.makedirs(GD, exist_ok=True)


def save(name, b, cat='Ground', grime=0):
    me = b.mesh(name, grime); ob = bpy.data.objects.new(name, me); co = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(co); co.objects.link(ob); ob['d5_category'] = cat; ob.asset_mark()
    V = np.concatenate(b.V); json.dump(dict(name=name, cat=cat, bounds=[V.min(0).round(3).tolist(), V.max(0).round(3).tolist()], tris=sum(len(f) - 2 for f in b.F), materials=b.mats, sockets={}, kind='ground'), open(f'{ROOT}/Data/models/{name}.json', 'w'))
    os.makedirs(f'{BLEND}/Assets/{cat}', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{BLEND}/Assets/{cat}/{name}.blend', compress=True, relative_remap=True); return ob


def lines(brk, step):
    b = sorted(set(round(x, 3) for x in brk)); b = [x for i, x in enumerate(b) if i == 0 or x - b[i - 1] > .04]; out = []
    for p, q in zip(b, b[1:]): n = max(1, math.ceil((q - p) / step)); out += [p + (q - p) * i / n for i in range(n)]
    return out + [b[-1]]


def ground():
    ub = [WEST, EAST] + [x for q in BLOCKS for x in q] + [a + s * 2.5 for a in AVENUES for s in (-1, 1)] + [a + s * 4.5 for a in AVENUES for s in (-1, 1)] + [l + s * 2.25 for l in LANES for s in (-1, 1)] + [-54.75, 15, 191, 212]
    half = [CANAL, 6.2, 11.2, QUAY, SIDE]
    for k in range(ROWS): f, bk, d = row(k); half += [f, bk, f + d * .7]
    U_ = lines(ub, 2.3); V_ = lines([s * x for s in (-1, 1) for x in half] + [-146, -78.5, 78.5], 2.3); nu, nv = len(U_), len(V_)
    X = np.zeros((nu, nv)); Y = X.copy(); Z = X.copy()
    for i, u in enumerate(U_):
        for j, v in enumerate(V_):
            x, y = warp(u, v); x = WEST - .3 if i == 0 else EAST + .3 if i == nu - 1 else x; y = -SIDE - .3 if j == 0 else SIDE + .3 if j == nv - 1 else y; X[i, j], Y[i, j], Z[i, j] = x, y, height(v)
    inside = np.zeros((nu, nv), int) - 1; soft = np.zeros((nu, nv), bool)
    for n, q in enumerate(P['buildings']):
        c, s = math.cos(math.radians(q['rz'])), math.sin(math.radians(q['rz'])); dx, dy = X - q['x'], Y - q['y']; lx, ly = c * dx + s * dy, -s * dx + c * dy
        m = (abs(lx) < q['W'] / 2 - .12) & (abs(ly) < q['D'] / 2 - .12); inside[m] = n
    dz = np.zeros((nu - 1, nv - 1)); mat = np.empty((nu - 1, nv - 1), object)
    inz = lambda n, u, v: ZONES[n][0] < u < ZONES[n][2] and ZONES[n][1] < v < ZONES[n][3]
    streets = [(QUAY + PERIOD * j + 2 * DEPTH + ALLEY, QUAY + PERIOD * (j + 1)) for j in range(6)]; alleys = [(QUAY + PERIOD * j + DEPTH, QUAY + PERIOD * j + DEPTH + ALLEY) for j in range(7)]
    for i in range(nu - 1):
        for j in range(nv - 1):
            u, v = (U_[i] + U_[i + 1]) / 2, (V_[j] + V_[j + 1]) / 2; a = abs(v); h = 0.0
            if a < CANAL: mat[i, j] = None; continue
            av = min(AVENUES, key=lambda q: abs(q - u)); da = abs(u - av); st = next((q for q in streets if q[0] < a < q[1]), None); al = any(p < a < q for p, q in alleys)
            if u > 237 or a > 228 or u < -244: m = 'Cobble' if a < 40 or u > 237 or a > 242.5 or (v < 0 and u > 113) or da < 4.5 or any(abs(u - q) < 2.25 for q in LANES) else 'Dirt'
            elif inz('clinic', u, v): m = 'Dirt' if a > 32 and (int(u * .7) + int(v * .6)) % 5 else 'Flagstone'
            elif inz('court', u, v): m = 'Flagstone'
            elif inz('yard', u, v): m = 'Cobble'                         # the trodden earth lies on top, see SM_Ground_YardEarth
            elif inz('scanner', u, v): m = 'CobbleWarm' if 222 < u < 240 else 'Flagstone'
            elif PLAZA[0] < u < PLAZA[2] and PLAZA[1] < v < PLAZA[3]: m = 'CobbleWarm' if da < 4.5 else 'Flagstone'
            elif da < 4.5 and not (a > 146 and u > 100 and v < 0):
                m = 'CobbleWarm'
                if da > 2.5 and not st and not inz('checksquare', u, v): m, h = 'Flagstone', .12
            elif st: m = 'Flagstone' if a < st[0] + .7 or a > st[1] - .7 else 'Cobble'
            elif al: m = 'Dirt' if (int((u + 240) / 53) + int(a / 33) + (v > 0)) % 3 == 0 else 'Cobble'
            else: m = 'Cobble'
            if a < QUAY:
                m, h = ('Trim', 0.0) if a < 6.2 else ('CobbleWarm', 0.0) if a < 11.2 else ('Flagstone', .12)
                if h and any(abs(u - q) < 4.5 for q in AVENUES) or (h and (u > 212 or inz('checksquare', u, v))): m, h = 'CobbleWarm', 0.0
            c = [inside[i, j], inside[i + 1, j], inside[i + 1, j + 1], inside[i, j + 1]]
            if c[0] >= 0 and all(q == c[0] for q in c): m = None
            mat[i, j], dz[i, j] = m, h
    cu = [0] + [min(range(nu), key=lambda i: abs(U_[i] - x)) for x in (-190, -130, -70, -10, 50, 110, 165)] + [nu - 1]; cv = [0] + [min(range(nv), key=lambda j: abs(V_[j] - x)) for x in (-162, -78.5, 0, 78.5, 162)] + [nv - 1]; names = []
    for ci, (i0, i1) in enumerate(zip(cu, cu[1:])):
        for cj, (j0, j1) in enumerate(zip(cv, cv[1:])):
            reset(); b = MB(ci * 9 + cj); n = f'SM_Ground_{"ABCDEFGH"[ci]}{cj + 1}'
            for i in range(i0, i1):
                for j in range(j0, j1):
                    m = mat[i, j]
                    if m is None: continue
                    h = dz[i, j]; q = [(X[a, c], Y[a, c], Z[a, c] + h) for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; b.poly(q, m, tint=.5)       # one even shade: random shades would show up as squares
                    if h:                                     # kerb faces toward every lower neighbour
                        for (a, c), (p, r) in zip(((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)), ((0, 1), (1, 2), (2, 3), (3, 0))):
                            if 0 <= a < nu - 1 and 0 <= c < nv - 1 and dz[a, c] < h and (mat[a, c] is not None): b.poly([(q[p][0], q[p][1], q[p][2] - h), (q[r][0], q[r][1], q[r][2] - h), q[r], q[p]], 'Trim')
            # kerb stones: every edge where paving meets another surface or drops a step
            rk = np.random.default_rng(ci * 9 + cj)
            def kerb(p, q, mt='Trim', w=.24, up=.022):
                p, q = np.array(p), np.array(q); L = np.linalg.norm(q - p); k = max(1, round(L / .85)); d = (q - p) / L; e = np.array((-d[1], d[0], 0)) * w
                for t in range(k):
                    a, c = p + (q - p) * (t / k) + d * .006, p + (q - p) * ((t + 1) / k) - d * .006; h = up + rk.uniform(-.006, .008); bv = .012; lo = np.array((0, 0, -.05)); hi = np.array((0, 0, h)); hb = np.array((0, 0, h - bv)); o = [a, c, c + e, a + e]; i_ = [a + d * bv + e / w * bv, c - d * bv + e / w * bv, c - d * bv + e * (1 - bv / w), a + d * bv + e * (1 - bv / w)]
                    b.add([tuple(x + lo) for x in o] + [tuple(x + hb) for x in o] + [tuple(x + hi) for x in i_], [(8, 9, 10, 11)] + [(4 + j, 4 + (j + 1) % 4, 8 + (j + 1) % 4, 8 + j) for j in range(4)] + [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)], mt)
            for i in range(i0, i1):
                for j in range(j0, j1):
                    if mat[i, j] != 'Flagstone' or abs((V_[j] + V_[j + 1]) / 2) < 6.2: continue
                    h = dz[i, j]; q = [(X[a, c], Y[a, c], Z[a, c] + h) for a, c in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                    for (a, c), (p, r) in zip(((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j)), ((0, 1), (1, 2), (2, 3), (3, 0))):
                        if 0 <= a < nu - 1 and 0 <= c < nv - 1 and mat[a, c] in ('Cobble', 'CobbleWarm', 'Dirt') and dz[a, c] <= h: kerb(q[p], q[r])
            save(n, b); names.append(n)
    # wagon yard: trodden earth spilled over the cobbles, highest in the middle, thinning out in an uneven edge with muddy tongues
    reset(); b = MB(77); r_ = np.random.default_rng(77); T_ = np.linspace(0, 2 * PI, 97)[:-1]; ph = r_.uniform(0, 6.3, 6); lobe = 1 + sum(a_ * np.sin(k_ * T_ + ph[i_]) for i_, (k_, a_) in enumerate(((2, .07), (3, .06), (5, .05), (9, .035), (17, .025), (29, .018))))
    ring = []
    for f_, h_ in ((1.0, -.02), (.97, .012), (.93, .022), (.86, .03), (.78, .032), (.7, .034), (.6, .036), (.5, .04), (.4, .042), (.3, .044), (.2, .046)):
        q_ = [(221 + 17 * f_ * (1 + (l_ - 1) * f_) * math.cos(t_), -112 + 21 * f_ * (1 + (l_ - 1) * f_) * math.sin(t_)) for t_, l_ in zip(T_, lobe)]; ring.append([(*warp(*p_), height(p_[1]) + h_ + (0 if f_ > .95 else r_.uniform(-.005, .005))) for p_ in q_])
    for a_, c_ in zip(ring, ring[1:]): [b.poly([a_[k_], a_[(k_ + 1) % 96], c_[(k_ + 1) % 96], c_[k_]], 'Dirt', smooth=True, tint=.5) for k_ in range(96)]
    b.poly(ring[-1], 'Dirt', smooth=True, tint=.5); save('SM_Ground_YardEarth', b); names.append('SM_Ground_YardEarth')
    # canal: walls, floor, coping, then the water sheet
    for ci, (i0, i1) in enumerate(zip(cu, cu[1:])):
        reset(); b = MB(ci); us = U_[i0:i1 + 1] + ([275, 300, 325, 355] if ci == 7 else [])
        for ua, uc in zip(us, us[1:]):
            for s in (-1, 1):
                pa, pc = [warp(q, s * CANAL) if q > WEST else (WEST - .3, warp(q, s * CANAL)[1]) for q in (ua, uc)]; w = [(pa[0], pa[1], -5), (pc[0], pc[1], -5), (pc[0], pc[1], .0), (pa[0], pa[1], .0)]; b.poly(w[::-1] if s < 0 else w, 'CanalStone', tint=.5)
                c0, c1 = [(q[0], q[1] - s * .12) for q in (pa, pc)]; e = [(c0[0], c0[1], .05), (c1[0], c1[1], .05), (pc[0], pc[1] + s * .5, .05), (pa[0], pa[1] + s * .5, .05)]; b.poly(e if s > 0 else e[::-1], 'Trim'); e = [(c0[0], c0[1], -.2), (c1[0], c1[1], -.2), (c1[0], c1[1], .05), (c0[0], c0[1], .05)]; b.poly(e if s > 0 else e[::-1], 'Trim')
            a0, a1, c0, c1 = warp(ua, -5), warp(ua, 5), warp(uc, -5), warp(uc, 5); b.poly([(*a0, -5), (*c0, -5), (*c1, -5), (*a1, -5)], 'CanalStone', tint=.5)
        if ci == 0: a0, a1 = warp(WEST, -5), warp(WEST, 5); b.poly([(WEST - .28, a0[1], -5), (WEST - .28, a1[1], -5), (WEST - .28, a1[1], .1), (WEST - .28, a0[1], .1)], 'CanalStone', tint=.5)
        save(f'SM_CanalBed_{"ABCDEFGH"[ci]}', b, 'Infrastructure/Canal'); names.append(f'SM_CanalBed_{"ABCDEFGH"[ci]}')
    reset(); b = MB(1); us = U_ + [275, 300, 325, 355]
    for ua, uc in zip(us, us[1:]):
        for va, vc in ((-5, -1.7), (-1.7, 1.7), (1.7, 5)): b.poly([(*warp(ua, va), -1.8), (*warp(uc, va), -1.8), (*warp(uc, vc), -1.8), (*warp(ua, vc), -1.8)], 'Water', tint=.5)
    save('SM_CanalWater', b, 'Infrastructure/Canal'); names.append('SM_CanalWater')
    reset(); b = MB(2)
    for x0, y0, x1, y1 in ((-900, 249, 1100, 1100), (-900, -1100, 1100, -249), (-900, -249, -260.4, 249), (249, 5, 1100, 249), (249, -249, 1100, -5), (355, -5, 1100, 5)):
        for x in np.linspace(x0, x1, 9)[:-1]: w = (x1 - x0) / 8; b.quad((x, y0, -.35), (x + w, y0, -.35), (x + w, y1, -.35), (x, y1, -.35), 'Dirt', tint=.5)
    b.quad((EAST, 5, .01), (EAST + 60, 5, .01), (EAST + 60, 40, .01), (EAST, 40, .01), 'Flagstone'); b.quad((EAST, -40, .01), (EAST + 60, -40, .01), (EAST + 60, -5, .01), (EAST, -5, .01), 'Flagstone')
    save('SM_FarGround', b); names.append('SM_FarGround'); json.dump(names, open(f'{ROOT}/Data/ground.json', 'w')); print('ground pieces', len(names), 'grid', nu, nv)


def build_map():
    from d5.light import setups
    reset(); sc = bpy.context.scene; sc.name = 'D5_Sunny_24h'; root = bpy.data.collections.new('D5_District5'); sc.collection.children.link(root)
    items = [dict(id=n, model=n, loc=[0, 0, 0], rot=[0, 0, 0], scale=1, col='Ground' if 'Canal' not in n else 'Canal') for n in json.load(open(f'{ROOT}/Data/ground.json'))] + P['placements']; cols = {}; mesh = {}
    info = lambda n: json.load(open(f'{ROOT}/Data/models/{n}.json'))
    for n in sorted({e['model'] for e in items}):
        f = f"{BLEND}/Assets/{info(n)['cat']}/{n}.blend"
        with bpy.data.libraries.load(f, link=True, relative=False) as (s, t): t.meshes = [n]
        mesh[n] = t.meshes[0]; assert mesh[n], n
    for e in items:
        c = e['col']
        if c not in cols: cols[c] = bpy.data.collections.new(c); root.children.link(cols[c])
        o = bpy.data.objects.new(e['id'], mesh[e['model']]); o.location = e['loc']; o.rotation_euler = [math.radians(a) for a in e['rot']]; o.scale = [e['scale']] * 3 if isinstance(e['scale'], (int, float)) else e['scale']; cols[c].objects.link(o)
        for k in ('story', 'hide', 'use', 'tag'):
            if e.get(k): o['d5_' + k] = e[k]
    ac = bpy.data.collections.new('StoryAnchors'); root.children.link(ac)
    for i, a in enumerate(P['anchors']): o = bpy.data.objects.new(f"ANC_{a['id']}_{i:03d}", None); o.empty_display_type = 'ARROWS'; o.empty_display_size = .6; o.location = a['loc']; o.rotation_euler[2] = math.radians(a['yaw']); o['d5_story'] = a['id']; o['d5_name'] = a['name']; o['d5_note'] = a['note']; ac.objects.link(o)
    for o in cols['ClockHands'].objects:                                     # one frame is one minute of the day
        d = o.driver_add('rotation_euler', 1).driver; d.type = 'SCRIPTED'; d.expression = 'frame * 0.0087266463' if 'Hour' in o.name else 'frame * 0.1047197551'
    for c in ('STATE_Clinic_Devastated', 'STATE_Bunkers_Finished', 'VOL_CanalSwim'): cols[c].hide_render = True; cols[c].hide_viewport = True
    setups(sc, root); bpy.ops.wm.save_as_mainfile(filepath=f'{BLEND}/D5_Map.blend', compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    print('map objects', len(items), 'models', len(mesh), 'size %.1f MB' % (os.path.getsize(f'{BLEND}/D5_Map.blend') / 1e6))


if ALL or '--ground' in A: ground()
if ALL or '--map' in A: build_map()
