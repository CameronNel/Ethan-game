"""Rooftop route test. Renders the finished map from straight above as a height map, then works out which roofs a player can
really reach by walking and jumping. Jump: 1.5 m high, 5.5 m across on the level (the size agreed for the project).
Usage: python test_roofs.py render | python test_roofs.py solve"""
import sys, os, math, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.environ.get('D5_TMP', '/tmp'); PX, N = .25, 2000                     # 500 m at 25 cm
G_, JH, REACH = 9.81, 1.5, 5.5
if sys.argv[1] == 'render':
    import bpy
    bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend'); sc = bpy.data.scenes['D5_Sunny_24h']; [bpy.data.scenes.remove(s) for s in list(bpy.data.scenes) if s != sc]; bpy.data.collections['VOL_CanalSwim'].hide_render = True; [o.modifiers.clear() for o in sc.objects if o.modifiers]
    for c in ('Airships', 'Backdrop', 'FX', 'Trees', 'Decals', 'Lamps', 'Signs', 'StoryAnchors'): bpy.data.collections[c].hide_render = True
    for o in bpy.data.collections['Pipes'].objects: o.hide_render = o.hide_render or 'CableRun' in o.name
    cam = sc.camera; cam.location = (0, 0, 200); cam.rotation_euler = (0, 0, 0); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 500; cam.data.clip_end = 400; vl = sc.view_layers[0]; vl.use_pass_position = True; vl.use_pass_normal = True; vl.use_pass_mist = False; sc.compositing_node_group = None
    m = bpy.data.materials.new('flat'); vl.material_override = m; c = sc.cycles; c.samples = 1; c.use_denoising = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.use_adaptive_sampling = False
    sc.render.resolution_x = sc.render.resolution_y = N; f = sc.render.image_settings; f.media_type = 'MULTI_LAYER_IMAGE'; f.file_format = 'OPEN_EXR_MULTILAYER'
    f.color_depth = '32'; sc.render.filepath = f'{TMP}/height.exr'; bpy.ops.render.render(write_still=True); print('HEIGHTMAP'); sys.exit()
import OpenEXR
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
with OpenEXR.File(f'{TMP}/height.exr') as f:
    ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}
Z, NZ = ch['ViewLayer.Position.Z'][::-1].astype(np.float32), ch['ViewLayer.Normal.Z'][::-1]                 # row 0 = south
D = json.load(open(f'{ROOT}/Data/placements.json')); B = D['buildings']; yy, xx = np.mgrid[0:N, 0:N]; WX, WY = (xx + .5) * PX - 250, (yy + .5) * PX - 250
own = np.full((N, N), -1, np.int32)
for i, b in enumerate(B):
    c, s = math.cos(math.radians(b['rz'])), math.sin(math.radians(b['rz'])); r = math.hypot(b['W'], b['D']) / 2 + 1; x0, x1, y0, y1 = [int(max(0, min(N, (q + 250) / PX))) for q in (b['x'] - r, b['x'] + r, b['y'] - r, b['y'] + r)]
    dx, dy = WX[y0:y1, x0:x1] - b['x'], WY[y0:y1, x0:x1] - b['y']; m = (abs(c * dx + s * dy) < b['W'] / 2 + .35) & (abs(-s * dx + c * dy) < b['D'] / 2 + .35); own[y0:y1, x0:x1][m] = i
top = np.zeros((N, N), np.float32); H = np.array([b['H'] + b['z'] for b in B] + [0]); high = Z > 8.5; walk = high & (NZ > .71) & (Z < 24)
near = sum((abs(np.roll(Z, s, a) - Z) < .3).astype(int) for a in (0, 1) for s in (-1, 1)); stand = walk & (near >= 3)          # room for feet, not a railing or a pole
# walking: 4-neighbours, steps up to 0.45 m (0.25 m grid: slopes to 45 degrees pass)
idx = np.arange(N * N).reshape(N, N); E = []
for a in (0, 1):
    p = [slice(None)] * 2; q = p.copy(); p[a] = slice(0, -1); q[a] = slice(1, None); p, q = tuple(p), tuple(q); ok = stand[p] & stand[q] & (abs(Z[p] - Z[q]) < .45); E.append((idx[p][ok], idx[q][ok]))
s_, d_ = np.concatenate([e[0] for e in E]), np.concatenate([e[1] for e in E]); n, lab = connected_components(coo_matrix((np.ones(len(s_), bool), (s_, d_)), (N * N, N * N)), directed=False); lab = lab.reshape(N, N)
cnt = np.bincount(lab.ravel()); area = cnt * PX * PX; keep = area > .6; lab = np.where(stand & keep[lab], lab, -1)
v0 = math.sqrt(2 * G_ * JH); hs = REACH / (2 * v0 / G_); J = set(); st = 2; L2, Z2 = lab[::st, ::st], Z[::st, ::st]; Hm = ndimage.maximum_filter(np.where(high | True, Z, Z), 3)[::st, ::st]; rad = int(7.0 / (PX * st)); M = L2.shape[0]
for oy in range(-rad, rad + 1):
    for ox in range(-rad, rad + 1):
        d = math.hypot(ox, oy) * PX * st
        if d < .4 or d > 7.0: continue
        a = (slice(max(0, -oy), M - max(0, oy)), slice(max(0, -ox), M - max(0, ox))); c = (slice(max(0, oy), M + min(0, oy)), slice(max(0, ox), M + min(0, ox))); la, lb = L2[a], L2[c]; ok = (la >= 0) & (lb >= 0) & (la != lb)
        if not ok.any(): continue
        za, dz = Z2[a], Z2[c] - Z2[a]; ok &= (dz < JH) & (dz > -4.5); disc = np.sqrt(np.clip(v0 * v0 - 2 * G_ * np.clip(dz, None, JH), 0, None)); T = (v0 + disc) / G_; ok &= d <= hs * T
        if not ok.any(): continue
        for f_ in (.2, .4, .6, .8):                                         # nothing in the way of the arc
            my, mx = round(oy * f_), round(ox * f_); w = Hm[a[0].start + my:a[0].stop + my, a[1].start + mx:a[1].stop + mx] if min(a[0].start + my, a[1].start + mx) >= 0 else None
            if w is not None and w.shape == ok.shape: t = f_ * T; ok &= w < za + v0 * t - .5 * G_ * t * t + .15
        if ok.any(): J |= set(np.unique(la[ok].astype(np.int64) * (N * N) + lb[ok]).tolist())
J = np.array(sorted(J)); ja, jb = J // (N * N), J % (N * N); ns, comp = connected_components(coo_matrix((np.ones(len(ja), bool), (ja, jb)), (n, n)), directed=True, connection='strong')
used = np.unique(lab[lab >= 0]); ca = np.zeros(ns); np.add.at(ca, comp[used], area[used]); main = ca.argmax(); on = np.where(lab >= 0, comp[np.maximum(lab, 0)] == main, False); roof = lab >= 0
rows = []
for i, b in enumerate(B): m = (own == i) & roof; a = m.sum() * PX * PX; rows.append((b['id'], b['model'], a, (on & (own == i)).sum() * PX * PX))
okb = [r for r in rows if r[3] > .35 * max(r[2], 1) and r[3] > 6]; bad = [r for r in rows if r not in okb]
stairs = [p for p in D['placements'] if p['model'][3:9] in ('Stair_', 'CheckW') and p['model'] in ('SM_Stair_A', 'SM_Stair_B', 'SM_Stair_C')]; sj = 0; sbad = []
for p in stairs:                                                            # the top landing must sit next to the main roof network
    x, y = int((p['loc'][0] + 250) / PX), int((p['loc'][1] + 250) / PX); w = on[max(0, y - 12):y + 13, max(0, x - 12):x + 13]; sj += w.any(); sbad += [] if w.any() else [p['id']]
from scipy.spatial import cKDTree                                         # real gaps between neighbouring roofs, edge to edge
pts = {}; edge = roof & ~ndimage.binary_erosion(roof); ys, xs = np.nonzero(edge & (own >= 0)); o = own[ys, xs]; order = np.argsort(o); ys, xs, o = ys[order], xs[order], o[order]; cut = np.searchsorted(o, np.arange(len(B) + 1))
for i in range(len(B)): pts[i] = np.stack([xs[cut[i]:cut[i + 1]], ys[cut[i]:cut[i + 1]]], 1) * PX
C = np.array([(b['x'], b['y']) for b in B]); near_ = [(i, j) for i in range(len(B)) for j in range(i + 1, len(B)) if abs(C[i] - C[j]).max() < 24 and len(pts[i]) and len(pts[j])]; gaps = []
for i, j in near_: dd, _ = cKDTree(pts[j]).query(pts[i]); gaps.append((float(dd.min()), abs(float(B[i]['H'] + B[i]['z'] - B[j]['H'] - B[j]['z'])), i, j))
ga = np.array([g_[:2] for g_ in gaps]); side = ga[ga[:, 0] < 6.2]; nearest = [min(g_[0] for g_ in gaps if i in g_[2:]) for i in range(len(B)) if any(i in g_[2:] for g_ in gaps)]
big = [g_ for g_ in gaps if B[g_[2]]['row'] == 1 == B[g_[3]]['row'] and B[g_[2]]['half'] == 1 == B[g_[3]]['half'] and min(B[g_[2]]['u'], B[g_[3]]['u']) < -130 < max(B[g_[2]]['u'], B[g_[3]]['u'])]
res = dict(jump_height_m=JH, jump_reach_m=REACH, roof_area_m2=round(float(roof.sum() * PX * PX)), connected_area_m2=round(float(on.sum() * PX * PX)), connected_pct=round(100 * float(on.sum() / roof.sum()), 1), buildings=len(B), buildings_on_network=len(okb), not_on_network=[r[0] for r in bad], neighbour_gaps_m=dict(pairs=len(side), median=round(float(np.median(side[:, 0])), 2), p90=round(float(np.percentile(side[:, 0], 90)), 2)), neighbour_height_difference_m=dict(median=round(float(np.median(side[:, 1])), 2), p90=round(float(np.percentile(side[:, 1], 90)), 2), max=round(float(side[:, 1].max()), 2)), widest_nearest_gap_m=round(max(nearest), 2), opening_big_gap_m=[round(g_[0], 2) for g_ in big][:1], stairs=len(stairs), stairs_reaching_network=int(sj), stairs_failing=sbad)
yy, xx = np.mgrid[0:on.shape[0], 0:on.shape[1]]; X_, Y_ = xx * PX - 250, yy * PX - 250; res['highest_point_reached_m'] = round(float(Z[on].max()), 1); res['outer_wall_cells_reached_by_jumping'] = {k: int((on & m).sum()) for k, m in (('iron_wall_west', (X_ < -249) & (Z > 30)), ('side_wall_north', (Y_ > 249) & (Z > 22)), ('side_wall_south', (Y_ < -249) & (Z > 22)), ('checkpoint_wall_east', (X_ > 249) & (Z > 22)))}; json.dump(res, open(f'{ROOT}/Data/roof_test.json', 'w'), indent=1); print(json.dumps(res, indent=1)); np.savez_compressed(f'{TMP}/roofs.npz', Z=Z, on=on, roof=roof, own=own, lab=lab, comp=comp, main=main)
for r in bad[:40]: print(r)
