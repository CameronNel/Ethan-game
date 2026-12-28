"""Shoots rays at every model from outside and reports surfaces that face the wrong way (they vanish in Unreal)."""
import sys, os, json, glob, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from collections import Counter
from mathutils.bvhtree import BVHTree
from d5.core import *
two_sided = ('Leaf', 'Petal', 'Fabric', 'Smoke', 'Straw', 'Paper', 'Glass_Clear', 'Glass_Pipe', 'PipeWater', 'Black', 'Rope')
shard, k = map(int, (sys.argv[1] if len(sys.argv) > 1 else '0/1').split('/')); bad = 0
for p in sorted(glob.glob(f'{ROOT}/Data/models/*.json'))[shard::k]:
    i = json.load(open(p)); n = i['name']; reset()
    with bpy.data.libraries.load(f"{BLEND}/Assets/{i['cat']}/{n}.blend", link=True) as (s, t): t.meshes = [n]
    me = bpy.data.meshes[n]; V = [v.co.copy() for v in me.vertices]; P = [tuple(q.vertices) for q in me.polygons]; bv = BVHTree.FromPolygons(V, P)
    mn, mx = map(np.array, i['bounds']); c = (mn + mx) / 2; R_ = np.linalg.norm(mx - mn) / 2 + 1; rng = np.random.default_rng(1); hit = 0; back = Counter(); ex = {}
    ground = n.startswith(('SM_Ground', 'SM_FarGround', 'SM_CanalWater')); mounted = n.startswith(('SM_Window_', 'SM_Sign_'))        # sheets have no underside, wall-mounted parts no back
    for _ in range(2500):
        d = rng.normal(size=3); d[2] = abs(d[2]) * .8 - .1; d[2] = abs(d[2]) + .15 if ground else d[2]; d[1] = -abs(d[1]) - .05 if mounted else d[1]; d /= np.linalg.norm(d); tg = mn + (mx - mn) * rng.random(3); o = tg + d * R_ * 2
        loc, nr, fi, _d = bv.ray_cast(Vector(o), Vector(-d))
        if fi is None: continue
        m = i['materials'][me.polygons[fi].material_index]
        if m.startswith(two_sided): continue
        hit += 1
        if nr.dot(Vector(-d)) > 1e-3: back[m] += 1; ex.setdefault(m, [round(x, 2) for x in loc])
    if hit and sum(back.values()) / hit > .004: bad += 1; print(f"{n}: {100 * sum(back.values()) / hit:.1f}% {dict(back)} e.g. {ex}")
print('shard', shard, 'models with reversed faces:', bad)
