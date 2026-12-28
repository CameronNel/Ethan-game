"""Writes the FBX files for Unreal and reads each one back to prove that size, polygon count, UVs and material slots survived.
Nanite cannot draw see-through materials, so a model that has both kinds becomes two files with the same origin: <name>.fbx (solid, for Nanite)
and <name>_Clear.fbx (glass, water and stain layers). Place both at the same spot. The .blend keeps the model whole.
Usage: 06_export_fbx.py i/n [name pattern]     Output: Export/FBX/<category>/<name>.fbx and Data/fbx_check_<i>.json"""
import sys, os, json, glob, fnmatch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); shard, k = map(int, sys.argv[1].split('/')); pat = sys.argv[2] if len(sys.argv) > 2 else '*'; out = []
MAT = json.load(open(f'{ROOT}/Data/materials.json')); see = lambda n: bool(MAT.get(n.split('.')[0], {}).get('translucent'))


def stats(me, M=None):
    n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    if M is not None: M = np.array(M); V = V @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles(); return V.min(0), V.max(0), len(me.loop_triangles)


def part(me, name, keep):
    """copy of the mesh with only the faces whose material is wanted, and only their slots"""
    q = me.copy(); q.name = name; use = [see(m.name) == keep for m in q.materials]; b = bmesh.new(); b.from_mesh(q); bmesh.ops.delete(b, geom=[f for f in b.faces if not use[f.material_index]], context='FACES'); new = np.cumsum(use) - 1
    for f in b.faces: f.material_index = int(new[f.material_index])
    b.to_mesh(q); b.free(); M = [m for m, u in zip(q.materials, use) if u]; idx = np.empty(len(q.polygons), np.int32); q.polygons.foreach_get('material_index', idx); q.materials.clear(); [q.materials.append(m) for m in M]; q.polygons.foreach_set('material_index', idx); q.update(); return q


def write(me, f):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', use_tspace=False, colors_type='LINEAR', path_mode='RELATIVE', bake_anim=False)
    r = (*stats(me), [m.name for m in me.materials]); bpy.data.objects.remove(o); return r


for p in [p for p in sorted(glob.glob(f'{ROOT}/Data/models/*.json')) if fnmatch.fnmatch(os.path.basename(p)[:-5], pat)][shard::k]:
    i = json.load(open(p)); n = i['name']; bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f"{ROOT}/Blender/Assets/{i['cat']}/{n}.blend", link=False) as (s, t): t.meshes = [n]
    me = bpy.data.meshes[n]; d = f"{ROOT}/Export/FBX/{i['cat']}"; os.makedirs(d, exist_ok=True); whole = stats(me)[2]; kinds = {see(m.name) for m in me.materials}; mixed = len(kinds) == 2
    for im in bpy.data.images: im.filepath = f'{ROOT}/Textures/' + os.path.basename(im.filepath.replace('\\', '/')) if im.filepath else ''      # FBX then points at ../Textures
    jobs = []
    if mixed: me.name = n + '_whole'; jobs = [(n, part(me, n, False)), (n + '_Clear', part(me, n + '_Clear', True))]
    else: jobs = [(n, me)]; old = f'{d}/{n}_Clear.fbx'; os.path.exists(old) and os.remove(old)
    made = [(m, f'{d}/{m}.fbx', write(q, f'{d}/{m}.fbx')) for m, q in jobs]
    for j, (m, f, a) in enumerate(made):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f); q = [x for x in bpy.data.objects if x.type == 'MESH']; b = stats(q[0].data, q[0].matrix_world); err = float(max(np.abs(a[0] - b[0]).max(), np.abs(a[1] - b[1]).max()))
        ok = len(q) == 1 and err < .005 and a[2] == b[2] and a[2] > 0 and [x.name for x in q[0].data.materials] == a[3] and len(q[0].data.uv_layers) > 0 and sum(x[2][2] for x in made) == whole
        out.append(dict(name=m, model=n, part='whole' if not mixed else 'clear' if j else 'solid', ok=ok, size_error_m=round(err, 5), min=[round(float(v), 4) for v in a[0]], max=[round(float(v), 4) for v in a[1]], tris=a[2], tris_back=b[2], materials=a[3], uv=len(q[0].data.uv_layers), colour=len(q[0].data.color_attributes), kb=os.path.getsize(f) // 1024))
json.dump(out, open(f'{ROOT}/Data/fbx_check_{shard}.json', 'w'), indent=0); print('exported', len(out), 'failed', [q['name'] for q in out if not q['ok']], 'MB', round(sum(q['kb'] for q in out) / 1024, 1))
