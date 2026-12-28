"""Looks around the finished map from places a player can stand (streets, roofs, a boat on the canal, inside buildings) and reports
every surface seen from its back. Those are holes in Unreal, where back faces are not drawn. Each look is a small 360 degree Cycles view.
Views that turn out to be inside something solid (most of the picture is backs) are thrown away.
Usage: check_map_faces.py i/n [views] [file listing models to look at closely]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, OpenEXR
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from d5.plan import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.environ.get('D5_TMP', '/tmp')
two_sided = ('Leaf', 'Grass', 'Curtain', 'Stain_', 'Linen', 'Petal', 'Fabric', 'Smoke', 'Straw', 'Paper', 'Glass_', 'PipeWater', 'Black', 'Rope', 'CanalWater', 'Water')
i, n = map(int, sys.argv[1].split('/')); K = int(sys.argv[2]) if len(sys.argv) > 2 else 60; rng = np.random.default_rng(i); t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend'); sc = bpy.data.scenes['D5_Sunny_24h']; [bpy.data.scenes.remove(s) for s in list(bpy.data.scenes) if s != sc]; bpy.data.collections['VOL_CanalSwim'].hide_render = True; [o.modifiers.clear() for o in sc.objects if o.modifiers]; vl = sc.view_layers[0]
OB = [o for o in sc.objects if o.type == 'MESH']
for k, o in enumerate(OB): o.pass_index = k + 1
for c in ('FX', 'Decals'): bpy.data.collections[c].hide_render = True
for o in sc.objects: o.hide_render = o.hide_render or o.type == 'LIGHT'
m = bpy.data.materials.new('Back'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g.outputs['Backfacing'], e.inputs['Color']); t.links.new(e.outputs[0], u.inputs[0]); m.cycles.emission_sampling = 'NONE'      # not a light source, or every look would rebuild a light tree of the whole map
vl.material_override = m; vl.use_pass_position = vl.use_pass_object_index = True; vl.use_pass_mist = False; sc.compositing_node_group = None; sc.world = None
cam = sc.camera; cam.data.type = 'PANO'; (cam.data if hasattr(cam.data, 'panorama_type') else cam.data.cycles).panorama_type = 'EQUIRECTANGULAR'; cam.data.clip_start = .05; cam.data.clip_end = 1500
c = sc.cycles; c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_adaptive_sampling = False; sc.render.use_persistent_data = True; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.resolution_x, sc.render.resolution_y = 384, 192; sc.render.resolution_percentage = 100; f = sc.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'; sc.render.filepath = f'{TMP}/look{i}.exr'
S = np.load(f'{TMP}/streets.npz')['R']; Z = np.load(f'{TMP}/roofs.npz'); px = 500 / Z['Z'].shape[0]; Q, R = np.argwhere(S), np.argwhere(Z['roof'] & (Z['own'] >= 0)); B = [b for b in json.load(open(f'{ROOT}/Data/placements.json'))['buildings'] if b['interior']]; eyes = []
for k in range(K):
    w = ('street', 'roof', 'street', 'canal', 'inside')[k % 5]
    if w == 'street': a, b = Q[rng.integers(len(Q))]; x, y = (b + .5) * .25 - 250, (a + .5) * .25 - 250; eyes.append((w, x, y, height(y) + 1.75))
    elif w == 'roof': a, b = R[rng.integers(len(R))]; eyes.append((w, (b + .5) * px - 250, (a + .5) * px - 250, float(Z['Z'][a, b]) + 1.7))
    elif w == 'canal': eyes.append((w, *warp(rng.uniform(-245, 245), rng.uniform(-3.5, 3.5)), -1.2))
    else: b = B[(k // 5 * n + i) % len(B)]; eyes.append((w, b['x'] + rng.uniform(-2, 2), b['y'] + rng.uniform(-2, 2), b['z'] + 1.8))
if len(sys.argv) > 3:                                                        # close-up views around one copy of each listed model
    eyes = []
    for q in open(sys.argv[3]).read().split()[i::n]:
        for o in [o for o in OB if o.data.name == q and not o.name.startswith('SM_Skyline')][:2]:
            W_ = [o.matrix_world @ Vector(v) for v in o.bound_box]; a, b = [Vector(f(v[k] for v in W_) for k in range(3)) for f in (min, max)]; c_, r_ = (a + b) / 2, (b - a).length / 2
            for k in range(6): t = (k + .5) * math.pi / 3; d_ = min(r_ * .8 + 1.2, 14); eyes.append(('close', c_.x + d_ * math.cos(t), c_.y + d_ * math.sin(t), c_.z + (-.25, .1, .45)[k % 3] * r_))
seen, back, ex, tree = Counter(), Counter(), {}, {}
for w, x, y, z in eyes:
    cam.location = (x, y, z); cam.rotation_euler = (math.pi / 2, 0, 0); bpy.ops.render.render(write_still=True)
    with OpenEXR.File(sc.render.filepath) as fl: ch = {k: v.pixels for p in fl.parts for k, v in p.channels.items()}
    if not seen: names = list(ch)
    ix = next(v for k, v in ch.items() if 'Object Index' in k or 'IndexOB' in k).squeeze().round().astype(int); bk = (lambda v: v[..., 0] if v.ndim > 2 else v)(next(v for k, v in ch.items() if 'Combined' in k)) > .5; P = np.stack([ch[f'ViewLayer.Position.{a}'].squeeze() for a in 'XYZ'], -1); bk &= ix > 0
    if bk.mean() > .3: seen['thrown away'] += 1; continue
    seen[w] += int((ix > 0).sum())
    for a, b in np.argwhere(bk & (ix > 0)):
        o = OB[ix[a, b] - 1]; me = o.data
        if (Vector(P[a, b]) - Vector((x, y, z))).length < .3: continue
        if me.name not in tree: tree[me.name] = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
        l = o.matrix_world.inverted() @ Vector(P[a, b]); fi = tree[me.name].find_nearest(l)[2]; mt = me.materials[me.polygons[fi].material_index].name
        if not mt.startswith(two_sided): k = (me.name, mt, w); back[k] += 1; ex.setdefault(k, ([round(v, 1) for v in (x, y, z)], [round(v, 2) for v in l]))
json.dump(dict(views=len(eyes), seen=dict(seen), back=[[*k, c, *ex[k]] for k, c in back.most_common()]), open(f'{TMP}/faces{i}.json', 'w')); print('looks', len(eyes), dict(seen), 'seen from behind', sum(back.values()), f'{time.time() - t0:.0f}s')
