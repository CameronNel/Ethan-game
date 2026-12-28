"""Contact-sheet renders for checking models. python preview.py out.png name1,name2 [--az 35 --el 18 --gap 2 --back --cam x,y,z,tx,ty,tz,lens --res 1600x900 --spp 32]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, json, fnmatch, glob
from d5.core import *
from d5.nodes import G, lin
A = sys.argv; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
reset(); sc = bpy.context.scene
info = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(f'{ROOT}/Data/models/*.json')}
names = [n for pat in A[2].split(',') for n in sorted(info) if fnmatch.fnmatch(n, pat)]
gap = float(arg('--gap', 2)); cols = int(arg('--cols', 99)); x = 0; y = 0; rowd = 0; X = 0; objs = []
rows = [names[i:i + cols] for i in range(0, len(names), cols)]
for row in rows:
    x = 0; dep = max(info[n]['bounds'][1][1] - info[n]['bounds'][0][1] for n in row)
    for n in row:
        i = info[n]; (a, b0, c), (d, e, f) = i['bounds']
        with bpy.data.libraries.load(f"{BLEND}/Assets/{i['cat']}/{n}.blend", link=True) as (s, t): t.objects = [n]
        o = bpy.data.objects.new('i', bpy.data.objects[n].data); sc.collection.objects.link(o); o.location = (x - a, y - b0, 0); x += d - a + gap; X = max(X, x)
    y += dep + gap
back = '--back' in A
if back:
    for m in bpy.data.materials:
        pass
    ov = bpy.data.materials.new('ov'); ov.use_nodes = True; g = G(ov.node_tree); out = g.node('ShaderNodeOutputMaterial'); geo = g.node('ShaderNodeNewGeometry')
    d1 = g.node('ShaderNodeBsdfDiffuse'); e1 = g.node('ShaderNodeEmission', Color=(1, 0, 0, 1), Strength=1.0); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, geo.outputs['Backfacing']); g.l.new(d1.outputs[0], mx.inputs[1]); g.l.new(e1.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0]); sc.view_layers[0].material_override = ov
X -= gap; H = max(info[n]['bounds'][1][2] for n in names); Y = y - gap
if '--floor' not in A or arg('--floor') != '0':
    fl = MB(); fl.quad((-60, -60, 0), (X + 60, -60, 0), (X + 60, Y + 60, 0), (-60, Y + 60, 0), 'Cobble'); o = bpy.data.objects.new('fl', fl.mesh('fl')); sc.collection.objects.link(o)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; g = G(w.node_tree); sk = g.node('ShaderNodeTexSky', {'sky_type': 'MULTIPLE_SCATTERING', 'sun_elevation': math.radians(float(arg('--sun', 38))), 'sun_rotation': math.radians(float(arg('--sunaz', 215))), 'sun_disc': True, 'sun_intensity': .5, 'sun_size': math.radians(1.5)})
g.l.new(g.node('ShaderNodeBackground', Color=sk.outputs[0], Strength=.16).outputs[0], g.node('ShaderNodeOutputWorld').inputs[0])
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
rx, ry = map(int, arg('--res', '1600x900').split('x')); sc.render.resolution_x, sc.render.resolution_y = rx, ry
if arg('--cam'):
    v = list(map(float, arg('--cam').split(','))); cam.location = v[:3]; cam.data.lens = v[6] if len(v) > 6 else 35; tgt = Vector(v[3:6])
else:
    az, el = math.radians(float(arg('--az', 25))), math.radians(float(arg('--el', 14))); tgt = Vector((X / 2, Y / 2, H * .47)); cam.data.lens = 60; asp = rx / ry; hf = 18 / 60
    need = max((X * math.cos(az) + Y * math.sin(abs(az))) / 2 / hf, (H * math.cos(el) + Y * math.sin(el)) / 2 / (hf / asp)) * .8
    cam.location = tgt + Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * need
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.clip_end = 2000
for k_, v_ in (('d5_lamps', '--lamps'), ('d5_windows', '--windows'), ('d5_wet', '--wet'), ('d5_wind', '--wind'), ('d5_time', '--time')): sc[k_] = float(arg(v_, 0))
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(arg('--spp', 24)); sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.cycles.transparent_max_bounces = 12; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; sc.render.use_simplify = True; sc.cycles.texture_limit_render = '1024'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(arg('--exp', 0)); sc.render.filepath = os.path.abspath(A[1]); sc.render.image_settings.file_format = 'JPEG' if A[1].endswith('jpg') else 'PNG'; bpy.ops.render.render(write_still=True)
print('OK', len(names), 'models', X, Y, H)
