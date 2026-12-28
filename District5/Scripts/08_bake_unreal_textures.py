"""Bakes the materials whose look comes from Blender-only nodes (windows, stains, skyline facades) into plain textures for Unreal.
Output: Textures/Baked/T_<material>.png  (colour in RGB, opacity in A; for Glass_Lit the colour is the glow)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{ROOT}/Textures/Baked'; os.makedirs(OUT, exist_ok=True); TMP = os.environ.get('D5_TMP', '/tmp'); bpy.ops.wm.read_factory_settings(use_empty=True)
JOBS = [('Glass_Lit', 'Emission', 1, 1), ('Glass_Dark', 'Base', 1, 1), ('Ember', 'Emission', 1, 1), ('PaintFaded', 'Base', 1, 1), ('BackdropHaze', 'Base', 21.6, 32.8)] + [(n, 'Base', 1, 1) for n in ('Decal_Damp', 'Decal_Rust', 'Decal_Soot', 'Decal_Moss', 'Decal_Mud', 'Decal_Residue', 'Decal_Ink', 'Puddle')]
with bpy.data.libraries.load(f'{ROOT}/Blender/D5_Materials.blend') as (s, t): t.materials = [j[0] for j in JOBS]
sc = bpy.context.scene; sc['d5_lamps'] = sc['d5_windows'] = 1.0; sc['d5_wet'] = sc['d5_wind'] = sc['d5_time'] = 0.0      # evening: lamps and windows on
sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 16; c.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = 512; sc.render.threads_mode = 'FIXED'; sc.render.threads = 1; f = sc.render.image_settings; f.file_format = 'PNG'; f.color_mode = 'RGB'; f.color_depth = '8'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.6; cam.rotation_euler = (np.pi / 2, 0, 0); cam.location = (0, -5, 0)


def shot(m, kind, view, su, sv):
    m = m.copy(); t = m.node_tree; bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); e = t.nodes.new('ShaderNodeEmission'); src = bs.inputs[{'Base': 'Base Color', 'Emission': 'Emission Color', 'Alpha': 'Alpha'}[kind]]
    if src.links: t.links.new(src.links[0].from_socket, e.inputs[0])
    else: v = src.default_value; e.inputs[0].default_value = (v, v, v, 1) if isinstance(v, float) else v
    if kind == 'Emission' and bs.inputs['Emission Strength'].links: q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = .4; t.links.new(bs.inputs['Emission Strength'].links[0].from_socket, q.inputs[0]); t.links.new(q.outputs[0], e.inputs[1])
    t.links.new(e.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new('p'); me.from_pydata([(-.96, 0, -.96), (.96, 0, -.96), (.96, 0, .96), (-.96, 0, .96)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); [setattr(uv.data[i], 'uv', p) for i, p in enumerate(((-.1 * su, -.1 * sv), (1.1 * su, -.1 * sv), (1.1 * su, 1.1 * sv), (-.1 * su, 1.1 * sv)))]      # reaches past the picture, so no dark border
    w = me.color_attributes.new('Wear', 'FLOAT_COLOR', 'CORNER'); [setattr(d, 'color', (0, .5, 0, 1)) for d in w.data]; me.materials.append(m); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o)
    sc.view_settings.view_transform = view; sc.render.filepath = f'{TMP}/bake.png'; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(o); return np.array(Image.open(f'{TMP}/bake.png').convert('RGB'))


for n, kind, su, sv in JOBS:
    m = bpy.data.materials[n]; rgb = shot(m, kind, 'Standard', su, sv); a = shot(m, 'Alpha', 'Raw', su, sv)[..., 0]; Image.fromarray(np.dstack([rgb, a])).save(f'{OUT}/T_{n}.png', optimize=True); print('BAKED', n, rgb.mean((0, 1)).round(), 'alpha', a.min(), a.max(), flush=True)
