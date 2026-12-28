"""Climb test. Rebuilds the real geometry around each stair, basement and wall walk, finds every surface a player can stand on
(0.2 m grid, 1.8 m headroom) and walks it: steps up to 0.45 m, drops up to 1 m, blocked by anything solid at knee or chest height. Doors count as open.
Usage: python test_levels.py        Output: Data/level_test.json"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
from d5.plan import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = json.load(open(f'{ROOT}/Data/placements.json')); MESH = {}; C = .2; STEP, HEAD = .45, 1.8
SKIP = ('SM_Door_', 'SM_Decal', 'SM_Smoke', 'SM_Laundry', 'SM_Bunting', 'SM_CableRun', 'SM_Tree', 'SM_Airship', 'SM_Skyline', 'SM_FarRoofs', 'SM_CanalWater')


def mesh(n):
    if n not in MESH:
        i = json.load(open(f'{ROOT}/Data/models/{n}.json'))
        with bpy.data.libraries.load(f"{ROOT}/Blender/Assets/{i['cat']}/{n}.blend", link=True) as (s, t): t.meshes = [n]
        me = bpy.data.meshes[n]; V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); MESH[n] = (V.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons], i['bounds'])
    return MESH[n]


def region(x0, x1, y0, y1, state):
    V, F, k = [], [], 0
    for p in D['placements'] + [dict(model=f'SM_Ground_{a}{b}', loc=[0, 0, 0], rot=[0, 0, 0], scale=1, col='Ground') for a in 'ABCDEFGH' for b in '123456']:
        if p['model'].startswith(SKIP) or (p['col'].startswith('STATE') and p['col'] not in state): continue
        v, f, (mn, mx) = mesh(p['model']) if abs(p['loc'][0] - (x0 + x1) / 2) < 60 + x1 - x0 and abs(p['loc'][1] - (y0 + y1) / 2) < 60 + y1 - y0 or 'Ground' in p['model'] else (None, None, (None, None))
        if v is None: continue
        s = p.get('scale', 1); M = np.array((Matrix.Translation(p['loc']) @ Euler([math.radians(a) for a in p['rot']]).to_matrix().to_4x4() @ Matrix.Diagonal((*([s] * 3 if not isinstance(s, (list, tuple)) else s), 1)))); w = v @ M[:3, :3].T + M[:3, 3]
        if w[:, 0].max() < x0 or w[:, 0].min() > x1 or w[:, 1].max() < y0 or w[:, 1].min() > y1: continue
        for q in f:
            c = w[list(q)]
            if c[:, 0].max() >= x0 and c[:, 0].min() <= x1 and c[:, 1].max() >= y0 and c[:, 1].min() <= y1: F.append(tuple(a + k for a in q))
        V.append(w); k += len(w)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), F)


def walk(x0, x1, y0, y1, start, top, state=('STATE_Clinic_Intact', 'STATE_Bunkers_Finished')):
    """returns the set of reached points"""
    bv = region(x0, x1, y0, y1, state); nx, ny = int((x1 - x0) / C), int((y1 - y0) / C); S = {}
    def levels(i, j):
        if (i, j) in S: return S[i, j]
        x, y, z, out, prev = x0 + (i + .5) * C, y0 + (j + .5) * C, top, [], top + 9
        for _ in range(40):
            h, n, fi, d = bv.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))
            if fi is None: break
            if n.z > .6 and prev - h.z >= HEAD: out.append(h.z)
            prev = h.z; z = h.z - .02
        S[i, j] = out; return out
    i0, j0 = int((start[0] - x0) / C), int((start[1] - y0) / C); Q = []
    for r in range(0, 8):
        for i in range(i0 - r, i0 + r + 1):
            for j in range(j0 - r, j0 + r + 1):
                if 0 <= i < nx and 0 <= j < ny: Q += [(i, j, z) for z in levels(i, j) if abs(z - start[2]) < .7]
        if Q: break
    seen = set((i, j, round(z, 2)) for i, j, z in Q)
    while Q:
        i, j, z = Q.pop(); a = Vector((x0 + (i + .5) * C, y0 + (j + .5) * C, z))
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = i + di, j + dj
            if not (0 <= u < nx and 0 <= v < ny): continue
            for q in levels(u, v):
                if not -1.0 < q - z < STEP or (u, v, round(q, 2)) in seen: continue
                b = max(z, q); d_ = Vector((di, dj, 0))
                if any(bv.ray_cast(Vector((a.x, a.y, b + h)), d_, C)[2] is not None or bv.ray_cast(Vector((a.x + di * C, a.y + dj * C, b + h)), -d_, C)[2] is not None for h in (.5, 1.2)): continue
                seen.add((u, v, round(q, 2))); Q.append((u, v, q))
    return [(x0 + (i + .5) * C, y0 + (j + .5) * C, z) for i, j, z in seen]


near = lambda R, p, r=1.6, dz=1.4: any((a - p[0]) ** 2 + (b - p[1]) ** 2 < r * r and abs(c - p[2]) < dz for a, b, c in R)
A = lambda s: next(a['loc'] for a in D['anchors'] if s in a['name']); res = []
def check(name, box, start, targets, top, **k): R = walk(*box, start, top, **k); [res.append(dict(route=f'{name} -> {t}', ok=near(R, A(t) if isinstance(t, str) else t), reached_cells=len(R))) for t in targets]
only = sys.argv[1] if len(sys.argv) > 1 else ''
if only in ('', 'sites'):
    c = A('Treatment area'); check('Clinic ground floor', (c[0] - 14, c[0] + 20, c[1] - 13, c[1] + 14), c, ['Clinic stairway', 'Basement workshop', 'Basement concealment', 'boy hiding'], 9)
    c = A('Old Master house'); check('Old Master house', (c[0] - 9, c[0] + 11, c[1] - 10, c[1] + 12), c, ['Training basement'], 9)
    b = next(b for b in D['buildings'] if 'ConfiscatedWarehouse' in b['id']); q = json.load(open(f"{ROOT}/Data/models/{b['model']}.json"))['sockets']['door']; a = math.radians(b['rz']); f = lambda x, y: (b['x'] + math.cos(a) * x - math.sin(a) * y, b['y'] + math.sin(a) * x + math.cos(a) * y, b['z'])
    check('Confiscated-goods warehouse', (138, 176, -174, -136), f(q[0], q[1] - 2), ['point 1 of 4', 'point 2 of 4', 'point 3 of 4', 'point 4 of 4'], 12)
    c = A('Approach point north'); check('Checkpoint wall north', (214, 246, -4, 84), c, ['battlement N', 'Metal distraction', 'Research room', 'north stair'], 33)
    c = A('Approach point south'); check('Checkpoint wall south', (214, 246, -84, 4), c, ['battlement S', 'Research room', 'south stair'], 33)
if only in ('', 'stairs'):
    B = {b['id']: b for b in D['buildings']}
    for p in D['placements']:
        if p['model'] not in ('SM_Stair_A', 'SM_Stair_B', 'SM_Stair_C'): continue
        x, y, _z = p['loc']; a = math.radians(p['rot'][2]); R = walk(x - 9, x + 9, y - 9, y + 9, (x + 3.1 * math.sin(a), y - 3.1 * math.cos(a), height(y)), 21, state=());      # start in the street, 3.1 m out from the wall
        hi = max((q[2] for q in R), default=0); res.append(dict(route=f"{p['id']} street to roof", ok=hi > 10.5, highest_m=round(hi, 1), reached_cells=len(R)))
out = f'{ROOT}/Data/level_test{"_" + only if only else ""}.json'; json.dump(res, open(out, 'w'), indent=1); bad = [r for r in res if not r['ok']]; print('routes', len(res), 'ok', len(res) - len(bad)); [print(' FAIL', r) for r in bad]
