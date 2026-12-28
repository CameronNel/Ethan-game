"""Checks import_district5.py without Unreal: the coordinate maths against numpy, and a full dry run against a stand-in `unreal` module.
This proves the script reads the data and runs start to finish. It does NOT prove that Unreal accepts every call."""
import sys, os, math, json
from unittest.mock import MagicMock
import numpy as np
fake = MagicMock(name='unreal'); fake.EditorAssetLibrary.does_asset_exist.return_value = False; fake.ScopedSlowTask.return_value.__enter__.return_value.should_cancel.return_value = False; sys.modules['unreal'] = fake
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import import_district5 as d5
R = lambda ax, a: {'x': np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]), 'y': np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), 'z': np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])}[ax]
def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
F = np.diag([100, -100, 100]); worst = 0; rng = np.random.default_rng(1); PL = d5.J('placements.json')['placements']
for loc, rot in [(p['loc'], p['rot']) for p in PL] + [(rng.uniform(-200, 200, 3), rng.uniform(-180, 180, 3)) for _ in range(500)]:
    a, b, c = np.radians(rot); v = rng.uniform(-10, 10, 3); want = F @ (R('z', c) @ R('y', b) @ R('x', a) @ v + np.array(loc)); l, q = d5.to_unreal(loc, rot); worst = max(worst, np.abs(quat(q) @ (F @ v) + np.array(l) - want).max())
print('coordinate conversion: worst error', f'{worst:.2e} cm over', len(PL) + 500, 'transforms'); assert worst < 1e-6
MF = d5.J('manifest.json'); missing = [f for r in MF for f, _p, _s in d5.files(r) if not os.path.exists(os.path.join(d5.ROOT, f))]; assert not missing, missing[:3]
unknown = {m for r in d5.J('manifest.json') for m in r['materials']} - set(d5.J('materials.json')); assert not unknown, unknown
T = os.path.join(d5.ROOT, 'Textures'); M = d5.J('materials.json'); need = {f"T_{i['texture']}_BCA.png" if i.get('leaf') or i.get('decal') else f"T_{i['base'] if k == 'BC' else i['texture']}_{k}.jpg" for i in M.values() if 'texture' in i for k in ('BC', 'N', 'ORM')}; gone = [f for f in need if not os.path.exists(os.path.join(T, f))]; assert not gone, gone; print('textures used', len(need), 'all present')
d5.textures(); d5.materials(); d5.models(); A = fake.get_editor_subsystem.return_value; A.spawn_actor_from_object.reset_mock(); A.spawn_actor_from_class.reset_mock(); d5.level()
print('dry run finished: models placed', A.spawn_actor_from_object.call_count, '| other actors', A.spawn_actor_from_class.call_count); assert A.spawn_actor_from_object.call_count == len(PL) + len(d5.J('ground.json')) + sum(1 for p in PL + [dict(model=g) for g in d5.J('ground.json')] if p['model'] in {r['asset'] for r in MF if r['fbx_clear']})
A.spawn_actor_from_class.reset_mock(); d5.markers(); n = sum(1 for _ in open(os.path.join(d5.ROOT, 'Data', 'gameplay_markers.csv'))) - 1; print('markers placed', A.spawn_actor_from_class.call_count, 'of', n); assert A.spawn_actor_from_class.call_count == n
