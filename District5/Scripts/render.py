"""Render views of Blender/D5_Map.blend from Data/cameras.json.
python render.py outdir day|gold name,name|all [--res WxH --spp n --thr n --tex 1024|0]      (names whose set-up does not match are skipped)"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
A = sys.argv; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend')
SETS = dict(day=('Sunny', 11.5), dawn=('Sunny', 5.8), evening=('Sunny', 17.9), dusk=('Sunny', 19.25), night=('Sunny', 22.0), cloudy=('Cloudy', 13), rain=('Rain', 15), rainnight=('Rain', 20.5), windy=('Windy', 14))   # weather and clock time behind each set name
WX, HR = SETS.get(A[2], ('', 0)); HR = float(arg('--time', HR)); WX = arg('--weather', WX); sc = bpy.data.scenes[f'D5_{WX}_24h' if WX else 'D5_GoldenHour']; bpy.context.window.scene = sc if bpy.context.window else None
for s in [s for s in bpy.data.scenes if s != sc]: bpy.data.scenes.remove(s)
sc.frame_set(int(HR * 60)) if WX else None; sc.animation_data_clear()
C = bpy.data.collections; V = json.load(open(f'{ROOT}/Data/cameras.json')); cam = sc.camera; comp = sc.compositing_node_group; e0 = sc.view_settings.exposure; sc.render.compositor_device = 'CPU'
W, H = map(int, arg('--res', '1280x720').split('x')); k = float(arg('--scale', 1)); sc.cycles.samples = int(arg('--spp', 24)); sc.render.threads_mode = 'FIXED' if arg('--thr') else 'AUTO'; sc.render.threads = int(arg('--thr', 4))
sc.cycles.texture_limit_render = arg('--tex', '1024') if arg('--tex', '1024') != '0' else 'OFF'; sc.render.use_simplify = True; sc.render.use_persistent_data = True
f = sc.render.image_settings; f.file_format = 'JPEG'; f.quality = 92; pick = A[3].split(','); os.makedirs(A[1], exist_ok=True)
LAMPS = [o for o in sc.objects if o.type == 'LIGHT' and o.name.startswith('Light_')]
WINDY = [(o, k) for o in sc.objects for k in o.modifiers if k.name == 'Wind']
for name, q in V.items():
    if (q['set'] != A[2] and '--any' not in A) or (pick != ['all'] and name not in pick): continue
    v = q['cam']; cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = v[6]; cam.data.clip_end = 4000; cam.data.clip_start = .05; st = q.get('state', '')
    C['STATE_Clinic_Devastated'].hide_render = 'devastated' not in st; C['STATE_Clinic_Intact'].hide_render = 'devastated' in st; C['STATE_Bunkers_Finished'].hide_render = 'finished' not in st; C['STATE_Bunkers_Construction'].hide_render = 'finished' in st
    for o in LAMPS: o.hide_render = (o.location - cam.location).length > (60 if 'LanternLight' in o.data.name else 130)
    for o, k in WINDY: k.show_render = k.show_viewport = sc.get('d5_wind', 0) > .15 and (o.location - cam.location).length < 70   # an object that ripples needs its own copy in memory, so only the near ones do
    cam.data.type = 'ORTHO' if 'ortho' in q else 'PERSP'; cam.data.ortho_scale = q.get('ortho', 10); sc.compositing_node_group = None if 'ortho' in q or q.get('nohaze') else comp; sc.view_settings.exposure = e0 + q.get('exp', 0); L = []; sc.cycles.use_fast_gi = not q.get('inside')
    for x, y, z, e in q.get('light', []): l = bpy.data.lights.new('fill', 'AREA'); l.energy = e; l.size = 2.2; l.color = (1, .78, .55); o = bpy.data.objects.new('fill', l); o.location = (x, y, z); sc.collection.objects.link(o); L.append(o)
    w, h = q.get('res', (W, H)); m = W / 1600 if 'res' in q else 1; sc.render.resolution_x, sc.render.resolution_y = int(w * m), int(h * m); sc.render.filepath = os.path.join(os.path.abspath(A[1]), name + '.jpg'); bpy.ops.render.render(write_still=True, scene=sc.name); print('RENDERED', name, flush=True)
    for o in L: bpy.data.objects.remove(o)
