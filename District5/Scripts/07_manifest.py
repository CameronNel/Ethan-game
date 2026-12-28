"""Writes the hand-over lists: Data/manifest.csv + manifest.json (every model), Data/story_anchors.csv (every story point, with Unreal coordinates) and Data/hiding_places.csv."""
import json, csv, glob, os, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda p: json.load(open(f'{ROOT}/Data/{p}')); P = J('placements.json'); FBX = {q['name']: q for q in J('fbx_check.json')}; MAT = J('materials.json'); GROUND = J('ground.json')
by = collections.defaultdict(list)
for p in P['placements']: by[p['model']].append(p)
UE = {'Architecture': 'Architecture', 'Props': 'Props', 'Interiors': 'Interiors', 'Infrastructure': 'Infrastructure', 'Hero': 'Architecture/Hero', 'Ground': 'Infrastructure/Ground', 'Backdrop': 'Architecture/Backdrop'}
NOHIT = ('SM_Decal', 'SM_Smoke', 'SM_Laundry_', 'SM_LaundryLine', 'SM_Bunting', 'SM_CableRun', 'SM_CanalWater', 'SM_Skyline', 'SM_FarRoofs', 'SM_Fish', 'SM_BirdNest', 'SM_Airship', 'SM_Sign_', 'SM_HangSign', 'SM_Window_')
SIMPLE = ('SM_Crate', 'SM_Barrel', 'SM_Basket', 'SM_Bucket', 'SM_Sacks', 'SM_PotSet', 'SM_BottleSet', 'SM_BooksPile', 'SM_PaperStack', 'SM_ToyHorse', 'SM_OilLamp', 'SM_Figurines', 'SM_PocketWatch')
BREAK = ('SM_Crate', 'SM_Barrel', 'SM_Stall_', 'SM_PotSet', 'SM_BottleSet', 'SM_Window_', 'SM_StonePier_Broken', 'SM_LooseTile', 'SM_Basket', 'SM_CargoStack', 'SM_Kiosk')
MOVES = ('SM_Door_', 'SM_ScannerRing', 'SM_CheckpointArm', 'SM_Airship', 'SM_Wagon', 'SM_Boat', 'SM_StreetCleaner', 'SM_SteamCarriage', 'SM_LooseTile', 'SM_PocketWatch', 'SM_RecordsCart', 'SM_LaundryCart', 'SM_Cart_Hand', 'SM_Fish', 'SM_Weathervane')
ELEM = (('water', ('SM_Barrel_Water', 'SM_WaterTank', 'SM_Pipe_', 'SM_WaterPump', 'SM_Fountain', 'SM_CanalWater', 'SM_PipeBridge', 'SM_Bucket')), ('fire', ('SM_Lamp_', 'SM_Stove', 'SM_Fireplace', 'SM_CandleStand', 'SM_OilLamp', 'SM_CeilingLamp', 'SM_Stall_Lamps')), ('earth', ('SM_LooseTile', 'SM_StonePier', 'SM_StoneWallLow', 'SM_RubblePile', 'SM_BrickPile')))
LETTERS = ('SM_Sign_', 'SM_HangSign_Closed', 'SM_Decal_Poster', 'SM_Decal_Restricted', 'SM_NoticeBoard', 'SM_Landmark_ClockTower', 'SM_WallClock', 'SM_ScannerGate', 'SM_ScannerTower')
KNOWN = {'SM_SmokePlume': 'Smoke mesh uses a flat see-through material in Unreal; replace with Niagara', 'SM_CanalWater': 'Still surface; animate with an Unreal water material', 'SM_ScannerTower': 'Upper tower floors are not furnished',
         'SM_Airship_Transport': 'Cages are closed on purpose: creature visibility is an open decision'}
rows = []
for f in sorted(glob.glob(f'{ROOT}/Data/models/*.json')):
    i = json.load(open(f)); n = i['name']; U = by[n]; top, *rest = i['cat'].split('/'); mn, mx = i['bounds']; mats = i['materials']; ground = n in GROUND
    col = 'none' if n.startswith(NOHIT) else 'box' if n.startswith(SIMPLE) else 'complex'; clear = any(MAT.get(m, {}).get('translucent') for m in mats)
    kit = not U and not ground; rows.append(dict(asset=n, unreal_path='/Game/Elementborn/District5/' + '/'.join([UE[top], *rest, n]), fbx=f"Export/FBX/{i['cat']}/{n}.fbx", source_blend=f"Blender/Assets/{i['cat']}/{n}.blend", category=i['cat'], licence='Original work made for this project' + ('; lettering shaped with the font Liberation Serif Bold (SIL Open Font License 1.1, commercial use allowed)' if n.startswith(LETTERS) else ''),
        size_m=' x '.join(f'{b - a:.2f}' for a, b in zip(mn, mx)), bounds_min_m=mn, bounds_max_m=mx, triangles=i['tris'], collision=col, nanite=not clear, materials=mats, sockets=i.get('sockets') or {}, placed=1 if ground else len(U), hiding_type=sorted({p['hide'] for p in U if p.get('hide')}), story_ids=sorted({p['story'] for p in U if p.get('story')}),
        breakable=n.startswith(BREAK), moving_part=n.startswith(MOVES), element=next((e for e, k in ELEM if n.startswith(k)), ''), fbx_read_back='ok' if FBX[n]['ok'] else 'FAILED', status='SPARE KIT PART: ready to use, not placed on the map' if kit else 'DONE in Blender; not tested in Unreal', known_issues=KNOWN.get(n, '')))
json.dump(rows, open(f'{ROOT}/Data/manifest.json', 'w'), indent=1)
flat = lambda v: ('; '.join(map(str, v)) if isinstance(v, list) else json.dumps(v) if isinstance(v, dict) else v)
with open(f'{ROOT}/Data/manifest.csv', 'w', newline='') as h: w = csv.DictWriter(h, rows[0]); w.writeheader(); [w.writerow({k: flat(v) for k, v in r.items()}) for r in rows]
with open(f'{ROOT}/Data/story_anchors.csv', 'w', newline='') as h:
    w = csv.writer(h); w.writerow(['unique_id', 'scene', 'name', 'x_m', 'y_m', 'z_m', 'unreal_x_cm', 'unreal_y_cm', 'unreal_z_cm', 'unreal_yaw', 'note']); [w.writerow([a['uid'], a['id'], a['name'], *a['loc'], *[round(v * s) for v, s in zip(a['loc'], (100, -100, 100))], round(-a['yaw'], 1), a['note']]) for a in P['anchors']]
with open(f'{ROOT}/Data/hiding_places.csv', 'w', newline='') as h:
    w = csv.writer(h); w.writerow(['type', 'object_id', 'x_m', 'y_m', 'z_m']); [w.writerow([q['type'], q['id'], *q['loc']]) for q in sorted(P['hiding'], key=lambda q: (q['type'], q['id']))]
c = collections.Counter(r['collision'] for r in rows); print('models', len(rows), 'collision', dict(c), 'nanite', sum(r['nanite'] for r in rows), 'kit only', sum('SPARE' in r['status'] for r in rows), 'anchors', len(P['anchors']), 'hiding', len(P['hiding']), len({q['type'] for q in P['hiding']}), 'types', 'unplaced', [r['asset'] for r in rows if 'SPARE' in r['status']]); print('triangles in all models', sum(r['triangles'] for r in rows), 'placed', sum(r['triangles'] * r['placed'] for r in rows))
