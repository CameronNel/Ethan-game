"""Two lighting set-ups for the same map: clear daylight, and the golden evening of the reference picture."""
import bpy, math
from mathutils import Vector
from .nodes import G, lin
CAMS = {}                                                                   # filled from Data/cameras.json by render.py


def sky(name, sun_el, sun_az, strength, golden, glow=None):
    w = bpy.data.worlds.new(name); w.use_nodes = True; g = G(w.node_tree); out = g.node('ShaderNodeOutputWorld'); d = g.node('ShaderNodeTexCoord').outputs['Generated']; sx = g.node('ShaderNodeSeparateXYZ', Vector=d); z = sx.outputs[2]
    sd = Vector((math.sin(sun_az) * math.cos(sun_el), math.cos(sun_az) * math.cos(sun_el), math.sin(sun_el)))
    gd = Vector((math.sin(glow[1]) * math.cos(glow[0]), math.cos(glow[1]) * math.cos(glow[0]), math.sin(glow[0]))) if glow else sd   # brightest part of the hazy sky
    dot = g.node('ShaderNodeVectorMath', {'operation': 'DOT_PRODUCT'}); g.l.new(d, dot.inputs[0]); dot.inputs[1].default_value = gd; dt = g.math('MAXIMUM', dot.outputs['Value'], 0.0)
    zz = g.math('MAXIMUM', z, .02); pl = g.node('ShaderNodeCombineXYZ', X=g.math('DIVIDE', sx.outputs[0], g.math('ADD', zz, .12)), Y=g.math('DIVIDE', sx.outputs[1], g.math('ADD', zz, .12))).outputs[0]
    n1 = g.node('ShaderNodeTexNoise', Vector=pl, Scale=.62 if golden else .55, Detail=9.0, Roughness=.56, Distortion=.35).outputs[0]; n2 = g.node('ShaderNodeTexNoise', Vector=g.vmath('ADD', pl, (.1 * sd.x, .1 * sd.y, 0)), Scale=.62 if golden else .55, Detail=9.0, Roughness=.56, Distortion=.35).outputs[0]
    cover = g.rng(n1, .47 if golden else .53, .66 if golden else .72); shade = g.rng(g.math('SUBTRACT', n1, n2), -.05, .06)
    if golden:
        base = g.mix(g.rng(z, 0, .5), lin('f3cb87'), lin('8f7650')); base = g.mix(g.math('POWER', dt, 6.0), base, lin('ffe2a6')); cl = g.mix(shade, lin('6b5233'), lin('ffe6b8'))
    else:
        base = g.mix(g.math('POWER', g.rng(z, -.02, .6), .55), lin('d3dfe6'), lin('4f86bd')); base = g.mix(g.math('POWER', dt, 12.0), base, lin('eef0ea')); cl = g.mix(shade, lin('a9b3bd'), lin('fbf8f0'))
    col = g.mix(g.math('MULTIPLY', cover, g.rng(z, .02, .12)), base, cl); col = g.mix(g.math('MULTIPLY', g.math('POWER', dt, 180.0 if golden else 900.0), .8), col, lin('fff6dc'))
    g.l.new(g.node('ShaderNodeBackground', Color=col, Strength=strength).outputs[0], out.inputs[0]); return w, sd


def haze(sc, col, start, depth, amount, glow):
    """depth haze and a soft bloom, done in the compositor so the 3D scene stays clean"""
    sc.view_layers[0].use_pass_mist = True; sc.view_layers[0].use_pass_z = True; sc.world.mist_settings.start = start; sc.world.mist_settings.depth = depth; sc.world.mist_settings.falloff = 'LINEAR'
    t = bpy.data.node_groups.new('Haze_' + sc.name, 'CompositorNodeTree'); sc.compositing_node_group = t; t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n = t.nodes; l = t.links; rl = n.new('CompositorNodeRLayers'); rl.scene = sc; out = n.new('NodeGroupOutput'); mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = amount
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .75; dn = n.new('CompositorNodeDenoise'); l.new(rl.outputs['Mist'], dn.inputs['Image']); l.new(dn.outputs[0], pw.inputs[0]); sk = n.new('ShaderNodeMath'); sk.operation = 'LESS_THAN'; sk.inputs[1].default_value = 5000; l.new(rl.outputs['Depth'], sk.inputs[0]); m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(pw.outputs[0], m2.inputs[0]); l.new(sk.outputs[0], m2.inputs[1]); l.new(m2.outputs[0], mm.inputs[0]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ii = [i for i in mx.inputs if i.type == 'RGBA']; l.new(mm.outputs[0], mx.inputs[0]); l.new(rl.outputs['Image'], ii[0]); ii[1].default_value = (*lin(col)[:3], 1)
    res = [o for o in mx.outputs if o.type == 'RGBA'][0]
    gl = n.new('CompositorNodeGlare')
    for k, v in (('Type', 'Fog Glow'), ('Quality', 'Medium'), ('Threshold', 1.2), ('Strength', glow), ('Size', .55)):
        if k in gl.inputs: gl.inputs[k].default_value = v
    l.new(res, gl.inputs['Image']); l.new(gl.outputs['Image'], out.inputs[0])


def base(sc):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = 96; c.use_denoising = True; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 6; c.use_adaptive_sampling = True; c.adaptive_threshold = .03
    sc.render.compositor_device = 'CPU'; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.unit_settings.system = 'METRIC'


def ambient(sc, f): sc.cycles.use_fast_gi = True; sc.cycles.fast_gi_method = 'ADD'; sc.world.light_settings.ao_factor = f; sc.world.light_settings.distance = 4.0   # keeps narrow streets readable


def sun(sc, name, sd, col, e, size): d = bpy.data.lights.new(name, 'SUN'); d.color = lin(col)[:3]; d.energy = e; d.angle = math.radians(size); o = bpy.data.objects.new(name, d); o.rotation_euler = (-sd).to_track_quat('-Z', 'Y').to_euler(); o.location = (0, 0, 120); sc.collection.objects.link(o)


def lamps(sc, root):
    """real lights in the street lamps, evening set-up only"""
    c = bpy.data.collections.new('Lights_Evening'); sc.collection.children.link(c); d = bpy.data.lights.new('LampLight', 'POINT'); d.color = lin('ff9d45')[:3]; d.energy = 110; d.shadow_soft_size = .15
    top = dict(SM_Lamp_A=[(0, 0, 4.0)], SM_Lamp_B=[(0, 0, 4.0)], SM_Lamp_C=[(.6, 0, 3.4)], SM_Lamp_F=[(0, 0, 4.0)])
    for o in root.children['Lamps'].objects:
        for p in top.get(o.data.name, []): q = bpy.data.objects.new('Light_' + o.name, d); q.location = o.location + Vector((p[0] * math.cos(o.rotation_euler[2]), p[0] * math.sin(o.rotation_euler[2]), p[2] + .75)); c.objects.link(q)


def rooms(root):
    """candle light inside every walk-in building, both set-ups"""
    c = bpy.data.collections.new('Lights_Interior'); root.children.link(c); d = bpy.data.lights.new('CandleLight', 'POINT'); d.color = lin('ffcf9a')[:3]; d.energy = 420; d.shadow_soft_size = .3
    for o in list(root.children['Interiors'].objects) + list(root.children['STATE_Clinic_Intact'].objects):
        if o.data.name == 'SM_CeilingLamp': q = bpy.data.objects.new('Light_' + o.name, d); q.location = o.location + Vector((0, 0, -1.0)); c.objects.link(q)


def setups(day, root):
    rooms(root)
    base(day); el, az = math.radians(47), math.radians(196); day.world, sd = sky('Sky_Daylight', el, az, 2.3, False); sun(day, 'Sun_Daylight', sd, 'ffeccc', 6.2, .6); day.view_settings.look = 'AgX - Medium High Contrast'; day.view_settings.exposure = -.35; haze(day, 'bccbd6', 60, 900, .62, .12); ambient(day, .6)
    gold = bpy.data.scenes.new('D5_GoldenHour'); gold.collection.children.link(root); base(gold); el, az = math.radians(25), math.radians(116); gold.world, sd = sky('Sky_GoldenHour', el, az, 1.15, True, (math.radians(14), math.radians(4))); sun(gold, 'Sun_GoldenHour', sd, 'ffb866', 7.5, 1.0); gold.view_settings.look = 'AgX - Medium High Contrast'; gold.view_settings.exposure = .1; haze(gold, 'e6bd7c', 26, 900, .82, .45); ambient(gold, .32)
    lamps(gold, root)
    for sc in (day, gold): cam = bpy.data.objects.new('Camera_' + sc.name, bpy.data.cameras.new('Camera_' + sc.name)); cam.data.clip_end = 3000; cam.location = (-6, 30, 5); cam.rotation_euler = (math.radians(92), 0, math.radians(3)); sc.collection.objects.link(cam); sc.camera = cam
