"""Films one camera of Data/cameras.json through the 24-hour day, picture by picture. Pictures already there are skipped, so a stopped run can go on.
python render_cycle.py outdir camera [--weather Sunny|Cloudy|Rain|Windy --from 0 --to 1440 --step 10 --res 960x540 --spp 12]
then: ffmpeg -framerate 12 -pattern_type glob -i 'outdir/*.jpg' -vf minterpolate=fps=24:mi_mode=blend -c:v libx264 -crf 18 -pix_fmt yuv420p day.mp4
--from, --to and --step count minutes of the day. Renders/day_cycle.mp4 was made with: roofs_golden --step 10 --spp 6"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
A = sys.argv; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend'); sc = bpy.data.scenes[f"D5_{arg('--weather', 'Sunny')}_24h"]
for s in [s for s in bpy.data.scenes if s != sc]: bpy.data.scenes.remove(s)
q = json.load(open(f'{ROOT}/Data/cameras.json'))[A[2]]; v = q['cam']; cam = sc.camera; cam.animation_data_clear(); cam.location = v[:3]; cam.rotation_euler = (Vector(v[3:6]) - Vector(v[:3])).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = v[6]; cam.data.clip_end = 4000; cam.data.clip_start = .05
C = bpy.data.collections; C['STATE_Clinic_Devastated'].hide_render = C['STATE_Bunkers_Finished'].hide_render = True; W, H = map(int, arg('--res', '960x540').split('x')); sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
c = sc.cycles; c.samples = int(arg('--spp', 12)); c.seed = 7; c.use_animated_seed = False; c.texture_limit_render = '1024'; sc.render.use_simplify = True; sc.render.use_persistent_data = True; sc.render.compositor_device = 'CPU'; f = sc.render.image_settings; f.file_format = 'JPEG'; f.quality = 94
for o in sc.objects:
    if o.type == 'LIGHT' and o.name.startswith('Light_'): o.hide_render = (o.location - cam.location).length > (60 if 'LanternLight' in o.data.name else 130)
    for k in o.modifiers:
        if k.name == 'Wind': k.show_render = k.show_viewport = arg('--weather', 'Sunny') in ('Windy', 'Rain') and (o.location - cam.location).length < 60
os.makedirs(A[1], exist_ok=True); t0 = time.time(); n = 0
for m in range(int(arg('--from', 0)), int(arg('--to', 1440)), int(arg('--step', 10))):
    p = os.path.join(os.path.abspath(A[1]), f'{m:04d}.jpg')
    if os.path.exists(p): continue
    sc.frame_set(m); sc.render.filepath = p + '.part.jpg'; bpy.ops.render.render(write_still=True, scene=sc.name); os.replace(p + '.part.jpg', p); n += 1; print('FRAME', m, round((time.time() - t0) / n, 1), 's each', flush=True)
