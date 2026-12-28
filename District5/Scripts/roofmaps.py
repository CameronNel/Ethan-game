"""Samples every building from above so the layout knows where roofs are flat. Writes Data/roofmaps.json (0.5 m grid)."""
import os, sys, json, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from d5.core import *
out = {}
for p in sorted(glob.glob(f'{ROOT}/Data/models/*.json')):
    i = json.load(open(p))
    if i.get('kind') not in ('building', 'warehouse', 'tower'): continue
    with bpy.data.libraries.load(f"{BLEND}/Assets/{i['cat']}/{i['name']}.blend", link=True) as (s, t): t.objects = [i['name']]
    me = bpy.data.objects[i['name']].data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    bv = BVHTree.FromPolygons([tuple(c) for c in co.reshape(-1, 3)], [tuple(q.vertices) for q in me.polygons]); W, D = i['W'], i['D']; g = []
    for iy in range(int(D / .5)):
        r = []
        for ix in range(int(W / .5)):
            h = bv.ray_cast(Vector((-W / 2 + .25 + ix * .5 + .003, -D / 2 + .25 + iy * .5 + .002, 60)), Vector((0, 0, -1))); r.append(round(h[0].z, 2) if h[0] else -9)
        g.append(r)
    out[i['name'][3:]] = g; a = np.array(g); print(i['name'], 'flat at deck %.0f%%' % (100 * (abs(a - i['H']) < .08).mean()), 'max', a.max())
json.dump(out, open(f'{ROOT}/Data/roofmaps.json', 'w'))
