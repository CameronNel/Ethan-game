"""Street-level test. Slices the finished map 2 m above the ground and looks straight down for the floor, then looks straight up from 0.9 m:
where the first surface overhead is seen from its back, that spot is inside a wall or a closed building and is blocked. Then checks that a player (0.35 m radius)
can walk from the market to every enterable door and every ground-level story point, and that a wagon (1.3 m radius) can drive from the
loading yard to the gate.  Usage: python test_streets.py render | solve"""
import sys, os, math, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ROOT = os.path.dirname(HERE); TMP = os.environ.get('D5_TMP', '/tmp'); PX, N = .25, 2000
from d5.plan import *
BANDS = [0, .3, .6, .9, 1.2, 1.5, 1.8]
if sys.argv[1] in ('render', 'down', 'up'):                                # 'down' and 'up' are the two halves of 'render', so they can run side by side
    import bpy
    bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend'); sc = bpy.data.scenes['D5_Sunny_24h']; [bpy.data.scenes.remove(s) for s in list(bpy.data.scenes) if s != sc]; bpy.data.collections['VOL_CanalSwim'].hide_render = True; [o.modifiers.clear() for o in sc.objects if o.modifiers]
    for c in ('Airships', 'Backdrop', 'FX', 'Decals'): bpy.data.collections[c].hide_render = True
    for o in bpy.data.collections['Canal'].objects: o.hide_render = o.name == 'SM_CanalWater'
    cam = sc.camera; cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 500; cam.data.clip_start = .001; cam.data.clip_end = 400; vl = sc.view_layers[0]; vl.use_pass_position = True; vl.use_pass_normal = True; vl.use_pass_mist = False; sc.compositing_node_group = None
    m = bpy.data.materials.new('flat'); vl.material_override = m; c = sc.cycles; c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_adaptive_sampling = False; sc.render.use_persistent_data = True
    sc.render.resolution_x = sc.render.resolution_y = N; f = sc.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.file_format = 'OPEN_EXR_MULTILAYER'; f.color_depth = '32'
    for o in sc.objects:                                                     # doors are left out because the player opens them
        if o.type == 'LIGHT' or (o.type == 'MESH' and o.data.name.startswith('SM_Door_')): o.hide_render = True
    for i, h in enumerate(BANDS if sys.argv[1] != 'up' else []): cam.location = (0, 0, h + 2.0); sc.render.filepath = f'{TMP}/slice{i}.exr'; bpy.ops.render.render(write_still=True)
    # looking up: what is solid. Doors are left out because the player opens them
    g = bpy.data.materials.new('back'); g.use_nodes = True; t = g.node_tree; t.nodes.clear(); a, e, u = (t.nodes.new(k) for k in ('ShaderNodeNewGeometry', 'ShaderNodeEmission', 'ShaderNodeOutputMaterial')); t.links.new(a.outputs['Backfacing'], e.inputs['Color']); t.links.new(e.outputs[0], u.inputs[0]); vl.material_override = g; sc.world = None
    g.cycles.emission_sampling = 'NONE'; cam.rotation_euler = (math.pi, 0, 0)                 # not a light source: keeps memory and time down
    for i, h in enumerate(BANDS if sys.argv[1] != 'down' else []): cam.location = (0, 0, h + .9); sc.render.filepath = f'{TMP}/up{i}.exr'; bpy.ops.render.render(write_still=True)
    print('SLICES'); sys.exit()
import OpenEXR
from scipy import ndimage
yy, xx = np.mgrid[0:N, 0:N]; WX, WY = (xx + .5) * PX - 250, (yy + .5) * PX - 250; U_ = WX - 4 * np.sin(2 * PI * WY / 300); fd = 1 - np.clip((U_ - 175) / 65, 0, 1) ** 2 * (3 - 2 * np.clip((U_ - 175) / 65, 0, 1)); V_ = np.abs(WY - 8 * np.sin(2 * PI * U_ / 380) * fd)
hv = np.zeros((N, N))
for j in range(6): t = np.clip((V_ - (28.25 + PERIOD * j) + 2.5) / 5, 0, 1); hv += .3 * t * t * (3 - 2 * t)
band = np.clip(np.ceil(hv / .3 - .05), 0, 6).astype(int); Z = np.zeros((N, N), np.float32); NZ = Z.copy(); solid = np.zeros((N, N), bool)
for i in range(7):
    with OpenEXR.File(f'{TMP}/slice{i}.exr') as f: ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}
    z, n = ch['ViewLayer.Position.Z'][::-1], ch['ViewLayer.Normal.Z'][::-1]; hit = np.abs(ch['ViewLayer.Normal.X'][::-1]) + np.abs(n) + np.abs(ch['ViewLayer.Normal.Y'][::-1]) > 0; z = np.where(hit, z, -99); m = band == i; Z[m] = z[m]; NZ[m] = n[m]
    with OpenEXR.File(f'{TMP}/up{i}.exr') as f: ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}
    solid[m] = (ch['ViewLayer.Combined'][..., 0] > .5)[m]                    # rotated 180 degrees about X, so rows already run south to north
D = json.load(open(f'{ROOT}/Data/placements.json')); P = D['placements']
for b in D['buildings']:                                                     # a building nobody can enter blocks its whole footprint
    if b['interior']: continue
    r_ = math.hypot(b['W'], b['D']) / 2 + 1; i0, i1, j0, j1 = [int(np.clip((v + 250) / PX, 0, N)) for v in (b['y'] - r_, b['y'] + r_, b['x'] - r_, b['x'] + r_)]; dx, dy = WX[i0:i1, j0:j1] - b['x'], WY[i0:i1, j0:j1] - b['y']; c, s = math.cos(math.radians(b['rz'])), math.sin(math.radians(b['rz']))
    solid[i0:i1, j0:j1] |= (np.abs(c * dx + s * dy) <= b['W'] / 2) & (np.abs(-s * dx + c * dy) <= b['D'] / 2)
floor = (Z > hv - .5) & (Z < hv + .42) & ~solid                                      # ground, kerbs, steps, ground floors
def reach(rad, start, extra=None):
    k = int(round(rad / PX)); gy, gx = np.mgrid[-k:k + 1, -k:k + 1]; disk = gy ** 2 + gx ** 2 <= (rad / PX) ** 2 + .5; ok = ndimage.binary_erosion(floor, disk)
    lab, n = ndimage.label(ok); i, j = int((start[1] + 250) / PX), int((start[0] + 250) / PX); w = lab[max(0, i - 6):i + 7, max(0, j - 6):j + 7]; l = np.bincount(w[w > 0]).argmax() if (w > 0).any() else 0; return (lab == l) & (l > 0)
def hitp(R, x, y, r=1.5): i, j, k = int((y + 250) / PX), int((x + 250) / PX), int(r / PX); return bool(R[max(0, i - k):i + k + 1, max(0, j - k):j + k + 1].any())
x0, y0 = warp(-10, 34); R = reach(.35, (x0, y0)); rows = []
for b in D['buildings']:
    if not b['interior']: continue
    s = json.load(open(f"{ROOT}/Data/models/{b['model']}.json"))['sockets']['door']; c, q = math.cos(math.radians(b['rz'])), math.sin(math.radians(b['rz'])); f = lambda x, y: (b['x'] + c * x - q * y, b['y'] + q * x + c * y); rows.append((b['id'], hitp(R, *f(s[0], s[1] - 1.2), .6), hitp(R, *f(s[0], s[1] + 1.8), .6)))
bad = [r for r in rows if not (r[1] and r[2])]; A = [a for a in D['anchors'] if abs(a['loc'][2] - 1) < 2.2 and a['id'][0] in 'SB' and a['loc'][2] > -1]; ab = [a for a in A if not hitp(R, *a['loc'][:2])]
st = [p for p in P if p['model'] in ('SM_Stair_A', 'SM_Stair_B', 'SM_Stair_C')]; sb = [p['id'] for p in st if not hitp(R, *p['loc'][:2], 4.0)]
yard, gate = next(a for a in D['anchors'] if 'wagon loading' in a['name']), next(a for a in D['anchors'] if 'fade-out' in a['name']); W = reach(1.3, (yard['loc'][0] - 4, yard['loc'][1] + 6)); wag = hitp(W, gate['loc'][0] - 5, gate['loc'][1], 1.2)
# footprints must never overlap
def quad(b): c, s = math.cos(math.radians(b['rz'])), math.sin(math.radians(b['rz'])); return np.array([(b['x'] + c * x * b['W'] / 2 - s * y * b['D'] / 2, b['y'] + s * x * b['W'] / 2 + c * y * b['D'] / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
def overlap(p, q):
    d = 1e9
    for a in (p, q):
        for i in range(2): e = a[i + 1] - a[i]; e = np.array([-e[1], e[0]]) / np.hypot(*e); u, v = p @ e, q @ e; d = min(d, min(u.max(), v.max()) - max(u.min(), v.min()))
    return d
Q = [quad(b) for b in D['buildings']]; C = np.array([(b['x'], b['y']) for b in D['buildings']]); ov = [(D['buildings'][i]['id'], D['buildings'][j]['id'], round(overlap(Q[i], Q[j]), 2)) for i in range(len(Q)) for j in range(i + 1, len(Q)) if abs(C[i] - C[j]).max() < 28 and overlap(Q[i], Q[j]) > .05]
ex = [p for p in P if p['model'] in ('SM_CanalSteps', 'SM_CanalLadder')]; bank = {s: [p['id'] for p in ex if (p['loc'][1] > warp(p['loc'][0], 0)[1]) == (s > 0) and hitp(R, *p['loc'][:2], 3.5)] for s in (-1, 1)}
res = dict(player_radius_m=.35, walkable_from_market_m2=round(float(R.sum() * PX * PX)), enterable_buildings=len(rows), enterable_reached=len(rows) - len(bad), not_reached=[r[0] for r in bad], ground_story_points=len(A), ground_story_points_reached=len(A) - len(ab), story_points_not_reached=[(a['id'], a['name']) for a in ab], roof_stairs=len(st), roof_stairs_reached=len(st) - len(sb), stairs_not_reached=sb, wagon_radius_m=1.3, wagon_route_yard_to_gate=wag, overlapping_buildings=ov, canal_exits_north=len(bank[1]), canal_exits_south=len(bank[-1]))
json.dump(res, open(f'{ROOT}/Data/street_test.json', 'w'), indent=1); print(json.dumps(res, indent=1)); np.savez_compressed(f'{TMP}/streets.npz', R=R, W=W, floor=floor, solid=solid)
