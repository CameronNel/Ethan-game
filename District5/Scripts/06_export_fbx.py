"""Writes one FBX per model for Unreal and reads each one back to prove that size, polygon count, UVs and material slots survived.
Usage: 06_export_fbx.py i/n [name pattern]     Output: Export/FBX/<category>/<name>.fbx and Data/fbx_check_<i>.json"""
import sys, os, json, glob, fnmatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); shard, k = map(int, sys.argv[1].split('/')); pat = sys.argv[2] if len(sys.argv) > 2 else '*'; out = []


def stats(me, M=None):
    n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    if M is not None: M = np.array(M); V = V @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles(); return V.min(0), V.max(0), len(me.loop_triangles)


for p in [p for p in sorted(glob.glob(f'{ROOT}/Data/models/*.json')) if fnmatch.fnmatch(os.path.basename(p)[:-5], pat)][shard::k]:
    i = json.load(open(p)); n = i['name']; bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f"{ROOT}/Blender/Assets/{i['cat']}/{n}.blend", link=False) as (s, t): t.meshes = [n]
    me = bpy.data.meshes[n]; o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o
    f = f"{ROOT}/Export/FBX/{i['cat']}/{n}.fbx"; os.makedirs(os.path.dirname(f), exist_ok=True); a = stats(me)
    for im in bpy.data.images: im.filepath = f'{ROOT}/Textures/' + os.path.basename(im.filepath.replace('\\', '/')) if im.filepath else ''      # FBX then points at ../Textures
    slots = [m.name for m in me.materials]
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=False, colors_type='LINEAR', path_mode='RELATIVE', embed_textures=False, bake_anim=False, add_leaf_bones=False)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); q = [x for x in bpy.data.objects if x.type == 'MESH']; b = stats(q[0].data, q[0].matrix_world)
    err = float(max(np.abs(a[0] - b[0]).max(), np.abs(a[1] - b[1]).max())); ok = len(q) == 1 and err < .005 and a[2] == b[2] and [m.name for m in q[0].data.materials] == slots and len(q[0].data.uv_layers) > 0
    out.append(dict(name=n, ok=ok, size_error_m=round(err, 5), tris=a[2], tris_back=b[2], slots=len(slots), uv=len(q[0].data.uv_layers), colour=len(q[0].data.color_attributes), kb=os.path.getsize(f) // 1024))
json.dump(out, open(f'{ROOT}/Data/fbx_check_{shard}.json', 'w'), indent=0); print('exported', len(out), 'failed', [q['name'] for q in out if not q['ok']], 'MB', round(sum(q['kb'] for q in out) / 1024, 1))
