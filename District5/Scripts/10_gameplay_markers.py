"""Writes Data/gameplay_markers.csv: patrol routes, idle spots, roof jump links, stairs, canal exits, loose tiles and bunkers for Codex.
Street markers are snapped to ground the street test proved a player can reach; roof links come from the tested roof surfaces. Needs roofs.npz and streets.npz from the two tests."""
import json, os, csv, math, collections, numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from d5.plan import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TMP = os.environ.get('D5_TMP', '/tmp'); D = json.load(open(f'{ROOT}/Data/placements.json')); P, B = D['placements'], D['buildings']; Z = np.load(f'{TMP}/roofs.npz'); S = np.load(f'{TMP}/streets.npz'); R = S['R']; PX = 500 / R.shape[0]; ROWS_ = []
clear = ndimage.distance_transform_edt(R) * PX; yy, xx = np.nonzero((clear >= .35) & R); T = cKDTree(np.c_[xx * PX - 250, yy * PX - 250]); INV = lambda x, y: min(((abs(warp(x + a, y + b)[0] - x) + abs(warp(x + a, y + b)[1] - y), x + a, y + b) for a in np.arange(-5, 5.1, .5) for b in np.arange(-9, 9.1, .5)))[1:]


def add(kind, group, order, loc, yaw=0, note='', link=None):
    n = sum(r[1] == kind for r in ROWS_) + 1; e = link or ['', '', '']; ROWS_.append([f'D5_{kind}_{n:04d}', kind, group, order, *[round(float(v), 2) for v in loc], *[round(float(v) * s) for v, s in zip(loc, (100, -100, 100))], round(-yaw, 1), *[('' if v == '' else round(float(v) * s)) for v, s in zip(e, (100, -100, 100))], note])


def ground(x, y, far=2.5):
    """nearest reachable standing point, or None"""
    d, i = T.query((x, y)); q = T.data[i]; return None if d > far else (q[0], q[1], height(INV(*q)[1]))


# one patrol route per street, the quays and avenues included
STREETS = [(f'Street_{"N" if s > 0 else "S"}{j + 1}', [(u, s * (QUAY + PERIOD * j + 2 * DEPTH + ALLEY + STREET / 2)) for u in range(-238, 236, 20)]) for s in (1, -1) for j in range(6)] + [(f'Quay_{"North" if s > 0 else "South"}', [(u, s * 9) for u in range(-238, 236, 20)]) for s in (1, -1)]
STREETS += [(f'Avenue_{i + 1}', [(u, v) for v in range(-240, 241, 20)]) for i, u in enumerate(AVENUES)] + [(f'Lane_{i + 1}', [(u, v) for v in range(-240, 241, 20)]) for i, u in enumerate(LANES)]; short = []
for n, L in STREETS:
    k = 0
    for u, v in L:
        g = ground(*warp(u, v))
        if g: k += 1; add('Patrol', n, k, g, note='One patrol per street after capture')
    if k < 8: short.append((n, k))
# places for people to stand, sit and work
for p in P:
    c, s = math.cos(math.radians(p['rot'][2])), math.sin(math.radians(p['rot'][2])); m = p['model']; kind = 'Sit' if m.startswith('SM_Bench') else 'Vendor' if m.startswith('SM_Stall_') else 'Worker' if m in ('SM_Machine_ValveStation', 'SM_Machine_Pump') else None
    if not kind: continue
    g = ground(p['loc'][0], p['loc'][1], 3.0)
    if g: add(kind, p['id'], 1, g, math.degrees(math.atan2(p['loc'][1] - g[1], p['loc'][0] - g[0])), {'Sit': 'Stand here, then sit on the bench', 'Vendor': 'Nearest clear spot beside the stall', 'Worker': 'Faces the machine'}[kind])
rng = np.random.default_rng(5); open_ = np.argwhere((clear > 1.2) & R); rng.shuffle(open_); got = np.zeros((0, 2))
for i, j in open_:
    q = np.array([j * PX - 250, i * PX - 250])
    if len(got) and np.min(np.hypot(*(got - q).T)) < 24: continue
    got = np.vstack([got, q]); add('Civilian', 'Street', len(got), (*q, height(INV(*q)[1])), rng.uniform(0, 360), 'Spawn or idle spot, 1.2 m clear all round; room for two players')
    if len(got) == 150: break
# roofs
def best(t, pts, up=1.5, reach=5.5):
    """shortest jump from pts to tree t that is also low enough: (distance, point on t, point) or None"""
    for k in (1, 40, 400):
        k = min(k, t.n); d, i = t.query(pts, k=k, distance_upper_bound=reach); d, i = d.reshape(len(pts), -1), i.reshape(len(pts), -1); hit = np.isfinite(d)
        if not hit.any(): return None
        zp = H[np.round((pts[:, 1] + 250) / qx).astype(int), np.round((pts[:, 0] + 250) / qx).astype(int)][:, None]; q = t.data[np.minimum(i, t.n - 1)]; zq = H[np.round((q[..., 1] + 250) / qx).astype(int), np.round((q[..., 0] + 250) / qx).astype(int)]; d = np.where(hit & (np.abs(zp - zq) <= up), d, 99); a, b = np.unravel_index(d.argmin(), d.shape)
        if d[a, b] < 99: return d[a, b], q[a, b], pts[a]
    return None


own, on, H = Z['own'], Z['on'], Z['Z']; qx = 500 / on.shape[0]; edge = on & ~ndimage.binary_erosion(on & (own == ndimage.grey_erosion(own, 3)) & (own == ndimage.grey_dilation(own, 3)), iterations=1); I, J_ = np.nonzero(edge); O = own[I, J_]; XY = np.c_[J_ * qx - 250, I * qx - 250]; by = {o: cKDTree(XY[O == o]) for o in np.unique(O) if o >= 0 and 'ClockTower' not in B[o]['id']}; ids = sorted(by); cen = np.array([(B[o]['x'], B[o]['y']) for o in ids]); zat = lambda q: float(H[int(round((q[1] + 250) / qx)), int(round((q[0] + 250) / qx))]); far = 0
for a, b in sorted(cKDTree(cen).query_pairs(32)):
    a, b = ids[a], ids[b]; hit = best(by[a], by[b].data)
    if not hit: far += 1; continue
    d, p, q = hit; z0, z1 = zat(p), zat(q); add('RoofJump', f"{B[a]['id']} > {B[b]['id']}", 1, (*p, z0), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), f'{d:.1f} m across, {z1 - z0:+.1f} m; both directions', (*q, z1))
# arches, gantries and viaducts carry the roof network over the avenues, lanes and canal: link each one to the roofs it touches
comp, nc = ndimage.label(on & (own < 0) & (H > 7), np.ones((3, 3))); size = ndimage.sum_labels(np.ones_like(comp), comp, range(nc + 1)); bridges = 0
span = {k: cKDTree(np.c_[np.nonzero(comp == k)[1] * qx - 250, np.nonzero(comp == k)[0] * qx - 250]) for k in range(1, nc + 1) if size[k] * qx * qx >= 1.5}
for k, t in span.items():
    bridges += 1
    for o in ids:
        if np.min(np.hypot(*(t.data[::4] - (B[o]['x'], B[o]['y'])).T)) > 16: continue
        hit = best(t, by[o].data)
        if hit: d, q, p = hit; z0, z1 = zat(p), zat(q); add('RoofBridge', f"{B[o]['id']} > Span_{bridges:03d}", 1, (*p, z0), math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), f'Roof to arch, gantry, viaduct or other raised walkway; {d:.1f} m, {z1 - z0:+.1f} m', (*q, z1))
par = {}
def root(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
for r in ROWS_:
    if r[1] in ('RoofJump', 'RoofBridge'): u, v = r[2].split(' > '); par[root(u)] = root(v)
grp = collections.Counter(root(b['id']) for b in B); print('roofs joined by the listed links:', sorted(grp.values(), reverse=True)[:6], 'left out:', [b['id'] for b in B if root(b['id']) != grp.most_common(1)[0][0]][:8])
S01 = next(a for a in D['anchors'] if 'gap take-off' in a['name']); add('PowerGap', 'S01', 1, S01['loc'], S01['yaw'], f"{json.load(open(f'{ROOT}/Data/roof_test.json'))['opening_big_gap_m'][0]} m across: needs a power. A longer way round exists without one")
for p in P:
    m = p['model']
    if m in ('SM_Stair_A', 'SM_Stair_B', 'SM_Stair_C'): add('StairToRoof', p['id'], 1, p['loc'], p['rot'][2], 'Outside stair, street to roof')
    elif m in ('SM_CanalSteps', 'SM_CanalLadder'): add('CanalExit', p['id'], 1, p['loc'], p['rot'][2], 'Steps' if 'Steps' in m else 'Ladder')
    elif m == 'SM_LooseTile': 
        t = min(B.values() if isinstance(B, dict) else B, key=lambda b: math.hypot(b['x'] - p['loc'][0], b['y'] - p['loc'][1])); a = math.radians(t['rz']); dx, dy = p['loc'][0] - t['x'], p['loc'][1] - t['y']; lx, ly = math.cos(a) * dx + math.sin(a) * dy, -math.sin(a) * dx + math.cos(a) * dy
        # it slides off the nearer of the front and back eaves (never into a side gap) and lands .7 m out from the wall
        s_ = -1 if ly < 0 else 1; ey = s_ * (t['D'] / 2 + .7); end = (t['x'] + math.cos(a) * lx - math.sin(a) * ey, t['y'] + math.sin(a) * lx + math.cos(a) * ey, t['z'] + .03)
        add('LooseTile', p['id'], 1, p['loc'], p['rot'][2], 'Start on the roof; the link is where it lands', end); add('LooseTileEnd', p['id'], 2, end, (p['rot'][2] + 37) % 360, 'Resting place on the ground')
    elif m == 'SM_Bunker_Finished': add('RoofGuard', p['id'], 1, p['loc'], p['rot'][2], 'Only after capture, with the finished bunker')
with open(f'{ROOT}/Data/gameplay_markers.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow('id kind group order x_m y_m z_m unreal_x_cm unreal_y_cm unreal_z_cm unreal_yaw link_x_cm link_y_cm link_z_cm note'.split()); w.writerows(ROWS_)
print(collections.Counter(r[1] for r in ROWS_)); print('streets', len(STREETS), 'with too few points:', short, '| unique ids', len({r[0] for r in ROWS_}) == len(ROWS_))
st = [r for r in ROWS_ if r[1] in ('Patrol', 'Sit', 'Vendor', 'Worker', 'Civilian')]; print('street markers on reachable ground', sum(bool(R[int(round((r[5] + 250) / PX)), int(round((r[4] + 250) / PX))]) for r in st), 'of', len(st))
