"""Renders the key pictures of the cinematic, each with its depth and camera, so that cinematic_cut.py can compute the pictures in between.
python cinematic_render.py outdir [--shots dawn,run --keys 4 --res 1600x670 --spp 10]     pictures already there are skipped"""
import sys, os, glob, json, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, OpenEXR
from mathutils import Vector, Quaternion
from cinematic_shots import SHOTS, camera
A = sys.argv; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.abspath(A[1]); os.makedirs(OUT, exist_ok=True); W, H = map(int, arg('--res', '1600x670').split('x')); want = arg('--shots', '').split(',') if arg('--shots') else [s['name'] for s in SHOTS]
for weather in ('Sunny', 'Rain'):
    L = [s for s in SHOTS if s['weather'] == weather and s['name'] in want]; todo = [s for s in L if any(not os.path.exists(f"{OUT}/{s['name']}_{i:02d}.npz") for i in range(int(arg('--keys', s['keys']))))]
    if not todo: continue
    bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/Blender/D5_Map.blend'); sc = bpy.data.scenes[f'D5_{weather}_24h']; [bpy.data.scenes.remove(s) for s in list(bpy.data.scenes) if s != sc]
    cam = sc.camera; cam.animation_data_clear(); cam.data.clip_end = 4000; cam.data.clip_start = .05; cam.rotation_mode = 'QUATERNION'; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.dof.use_dof = False
    C = bpy.data.collections; C['STATE_Clinic_Devastated'].hide_render = C['STATE_Bunkers_Finished'].hide_render = True; r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
    c = sc.cycles; c.samples = int(arg('--spp', 10)); c.seed = 7; c.use_animated_seed = False; c.texture_limit_render = '2048'; r.use_simplify = True; r.use_persistent_data = True; r.compositor_device = 'CPU'; f = r.image_settings
    g = sc.compositing_node_group; fo = g.nodes.new('CompositorNodeOutputFile'); fo.file_output_items.new('FLOAT', 'Depth'); fo.format.media_type = 'MULTI_LAYER_IMAGE'; fo.format.file_format = 'OPEN_EXR_MULTILAYER'; fo.format.color_depth = '32'; fo.directory = OUT + '/'
    g.links.new(next(n for n in g.nodes if n.type == 'R_LAYERS').outputs['Depth'], fo.inputs['Depth'])                       # exact distance of every pixel, beside the picture
    hid = 0
    for o in sc.objects:
        for k in o.modifiers:
            if k.name == 'Wind': k.show_render = k.show_viewport = False                  # the scene stands still between two key pictures
        if o.name.startswith('FX_Rain') or (o.data and o.type == 'MESH' and [m.name for m in o.data.materials if m] == ['Smoke']): o.hide_render = True; hid += 1      # rain and smoke are added in the cut, where they can move
    print('hidden', hid)
    for s in todo:
        n = int(arg('--keys', s['keys'])); mid = Vector(camera(s, .5)[0])
        for o in sc.objects:
            if o.type == 'LIGHT' and o.name.startswith('Light_'): o.hide_render = (o.location - mid).length > (70 if 'LanternLight' in o.data.name else 135)
        for i in range(n):
            p = f"{OUT}/{s['name']}_{i:02d}"
            if os.path.exists(p + '.npz'): continue
            t0 = time.time(); u = i / (n - 1); h = s['time'][0] + (s['time'][1] - s['time'][0]) * u; m = h * 60; sc.frame_set(int(m), subframe=m - int(m)); sc.view_settings.exposure += s['exp']; pos, look, roll = camera(s, u); cam.location = pos
            q = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(roll)); cam.rotation_quaternion = q; cam.data.lens = s['lens']
            f.media_type = 'IMAGE'; f.file_format = 'PNG'; f.color_mode = 'RGB'; f.color_depth = '16'; f.compression = 15; r.filepath = p + '.png'; fo.file_name = os.path.basename(p) + '_z'; bpy.ops.render.render(write_still=True, scene=sc.name)
            e_ = glob.glob(p + '_z*.exr')[0]
            with OpenEXR.File(e_) as x: ch = {k: v.pixels for a in x.parts for k, v in a.channels.items()}
            z = next(v for k, v in ch.items() if 'Depth' in k); z = z[..., 0] if z.ndim == 3 else z; M = np.array(q.to_matrix())
            np.savez_compressed(p + '.npz', z=np.minimum(z, 1e5).astype(np.float32), pos=np.array(pos), rot=M, lens=s['lens'], u=u); os.remove(e_); print('KEY', s['name'], i, 'nearest %.2f m' % z.min(), '%.0f s' % (time.time() - t0), flush=True)
