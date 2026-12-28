"""Builds every registered model into its own .blend. Usage: python 03_build_models.py [--only a,b] [--shard i/n]"""
import sys, os, json, time, fnmatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from d5.core import *
import d5.core_tiles
import importlib
from d5.registry import ASSETS
for m in ('buildings', 'props', 'infra', 'story', 'interior', 'decals', 'extras'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'd5', m + '.py')):
        importlib.import_module('d5.' + m)


def arg(k, d=None):
    return sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d


def path(n):
    return os.path.join(BLEND, 'Assets', ASSETS[n]['cat'], n + '.blend')


if __name__ == '__main__':
    names = list(ASSETS); only = arg('--only')
    if only: names = [n for n in names if any(fnmatch.fnmatch(n, p) for p in only.split(','))]
    if arg('--shard'):
        i, k = map(int, arg('--shard').split('/')); names = names[i::k]
    for n in names:
        t = time.time(); reset(); bpy.context.preferences.filepaths.save_version = 0; a = ASSETS[n]; b = MB(sum(map(ord, n)))
        sk = a['fn'](b) or {}
        me = b.mesh(n, a.get('grime', 1.0)); ob = bpy.data.objects.new(n, me)
        co = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(co); co.objects.link(ob)
        bpy.context.scene.unit_settings.system = 'METRIC'
        ob['d5_category'] = a['cat']; ob.asset_mark(); ob.asset_data.catalog_id if False else None
        import numpy as np
        V = np.concatenate(b.V); mn, mx = V.min(0), V.max(0); tris = sum(len(f) - 2 for f in b.F)
        info = dict(name=n, cat=a['cat'], bounds=[mn.round(3).tolist(), mx.round(3).tolist()], tris=tris, materials=b.mats, sockets=sk, **{k: v for k, v in a.items() if k not in ('fn', 'cat')})
        os.makedirs(os.path.dirname(path(n)), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=path(n), compress=True, relative_remap=True)
        os.makedirs(f'{ROOT}/Data/models', exist_ok=True); json.dump(info, open(f'{ROOT}/Data/models/{n}.json', 'w'), default=lambda o: float(o) if hasattr(o, '__float__') else list(o))
        print(f'BUILT {n} tris={tris} {time.time() - t:.1f}s {os.path.getsize(path(n)) / 1e6:.1f}MB', flush=True)
