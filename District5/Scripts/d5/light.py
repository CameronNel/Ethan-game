"""Lighting for the map. Four scenes hold a complete, key-framed 24-hour day (sunny, cloudy, rain, windy): one frame is one minute, frame 0 is midnight, frame 720 is noon.
A fifth scene keeps the golden evening of the reference picture as a still set-up. All five show the same buildings."""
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
    pw = n.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = .75; dn = n.new('CompositorNodeDenoise'); l.new(rl.outputs['Mist'], dn.inputs['Image']); l.new(dn.outputs[0], pw.inputs[0]); sk = n.new('ShaderNodeMath'); sk.operation = 'LESS_THAN'; sk.inputs[1].default_value = 5000; l.new(rl.outputs['Depth'], sk.inputs[0]); ds = n.new('CompositorNodeDenoise'); l.new(sk.outputs[0], ds.inputs['Image']); m2 = n.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; l.new(pw.outputs[0], m2.inputs[0]); l.new(ds.outputs[0], m2.inputs[1]); l.new(m2.outputs[0], mm.inputs[0]); mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; ii = [i for i in mx.inputs if i.type == 'RGBA']; l.new(mm.outputs[0], mx.inputs[0]); l.new(rl.outputs['Image'], ii[0]); ii[1].default_value = (*lin(col)[:3], 1)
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


def lamps(root):
    """one real light per street and wall lamp; every lamp of a kind shares one light datablock, so a single key-frame dims them all"""
    c = bpy.data.collections.new('Lights_Lamps'); D = {}
    for n, e, col, sz in (('LampLight', 95, 'ff9d45', .15), ('TorchLight', 60, 'ff8a34', .12), ('CrystalLampLight', 70, 'ff8f56', .15), ('LanternLight', 9, 'ffab5c', .2)): d = bpy.data.lights.new(n, 'POINT'); d.color = lin(col)[:3]; d.energy = e; d.shadow_soft_size = sz; d['d5_full'] = float(e); D[n] = d
    top = dict(SM_Lamp_A=[(0, 0, 4.75, 'LampLight')], SM_Lamp_B=[(0, 0, 4.75, 'LampLight')], SM_Lamp_C=[(.7, 0, 2.5, 'LampLight')], SM_Lamp_F=[(0, 0, 4.9, 'CrystalLampLight')], SM_Lamp_D=[(0, -.72, -.1, 'LampLight')], SM_Lamp_E=[(0, -.5, .6, 'TorchLight')], SM_LanternString_5m=[(0, 0, -.8, 'LanternLight')], SM_LanternString_12m=[(-3, 0, -1.2, 'LanternLight'), (3, 0, -1.2, 'LanternLight')], SM_FloatLantern_A=[(0, 0, .55, 'LanternLight')], SM_FloatLantern_B=[(0, 0, .45, 'LanternLight')])
    for o in [o for k in root.children for o in k.objects if o.data and o.data.name in top]:
        for x, y, z, n in top[o.data.name]: a = o.rotation_euler[2]; q = bpy.data.objects.new('Light_' + o.name, D[n]); q.location = o.location + Vector((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z)); c.objects.link(q)
    return c, D


def rooms(root):
    """candle light inside every walk-in building, both set-ups"""
    c = bpy.data.collections.new('Lights_Interior'); root.children.link(c); d = bpy.data.lights.new('CandleLight', 'POINT'); d.color = lin('ffcf9a')[:3]; d.energy = 420; d.shadow_soft_size = .3
    for o in list(root.children['Interiors'].objects) + list(root.children['STATE_Clinic_Intact'].objects):
        if o.data.name == 'SM_CeilingLamp': q = bpy.data.objects.new('Light_' + o.name, d); q.location = o.location + Vector((0, 0, -1.0)); c.objects.link(q)


# ------------------------------------------------------------------ the 24-hour day
WEATHER = ('Sunny', 'Cloudy', 'Rain', 'Windy'); LAT, DECL = math.radians(44), math.radians(14)
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(max(0.0, min(1.0, x)))
mixc = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b))
WIN_ = ((0, .24), (1, .13), (2, .08), (4, .08), (4.8, .2), (5.8, .32), (6.8, .1), (7.6, 0), (17.6, 0), (18.6, .3), (19.6, .66), (21, .7), (22.5, .5), (24, .24))   # share of homes with a lamp lit


def body(h, decl=DECL):
    """elevation and compass bearing of the sun at hour h (x east, y north)"""
    H = math.radians(15 * (h - 12)); s = math.sin(LAT) * math.sin(decl) + math.cos(LAT) * math.cos(decl) * math.cos(H); return math.asin(s), math.atan2(math.sin(H), math.cos(H) * math.sin(LAT) - math.tan(decl) * math.cos(LAT)) + math.pi


def vec(el, az): return Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))


def state(h, w):
    """everything that changes with the clock, for one weather"""
    el, az = body(h % 24); e = math.degrees(el); mel, maz = body((h + 12.6) % 24, math.radians(8)); dull = dict(Sunny=0, Cloudy=.8, Rain=1, Windy=.25)[w]; day = sm((e + 5) / 14); gold = math.exp(-((e - 3) / 8) ** 2) * (1 - .75 * dull); night = 1 - sm((e + 13) / 13); dusk = 1 - sm((e + 9) / 12)
    win = next(p[1] + (q[1] - p[1]) * (h - p[0]) / (q[0] - p[0]) for p, q in zip(WIN_, WIN_[1:]) if p[0] <= h <= q[0])
    sunc = mixc(lin('ff7a2e')[:3], lin('fff0d8')[:3], sm((e - 1) / 22)); mk = sm(math.degrees(mel) / 12) * (1 - sm((e + 9) / 9))
    haze_c = mixc(mixc(lin('10182a')[:3], lin('b9c8d4')[:3], day), lin('3d4568')[:3], .85 * (1 - .8 * dull) * math.exp(-((e + 5.5) / 3.8) ** 2)); haze_c = mixc(haze_c, lin('e3a668')[:3], .75 * gold * sm((e + 5) / 7)); haze_c = mixc(haze_c, mixc(lin('0f1520')[:3], lin('a4adb3')[:3], day), dull * .8)
    lampf = max(1 - sm((e + 2) / 8), .0 if w != 'Rain' else .25)
    return dict(sun_dir=vec(el, az), sun_el=el, sun_az=az, sun_e=5.6 * sm((e + .5) / 9) * (1 - .97 * dull if dull > .5 else 1 - .3 * dull), sun_col=sunc, sun_size=math.radians(.6 + 14 * (dull > .5)), moon_dir=vec(mel, maz), moon_e=.34 * mk * (1 - .8 * dull), night=night * (1 - dull * .95), dusk=dusk,
                sky=.115 * (1 - .42 * dull) * (1 + 11 * math.exp(-((e + 7.5) / 5) ** 2)), moon_vis=mk * (1 - .9 * dull), cover=dict(Sunny=.34, Cloudy=1.0, Rain=1.12, Windy=.6)[w], cl_light=mixc(mixc((.012, .016, .026), (1.0, .98, .95), day), (1.15, .52, .22), gold * .8), cl_dark=mixc(mixc((.004, .006, .011), (.36, .4, .46) if dull < .5 else (.27, .3, .34), day), (.3, .15, .13), gold * .55),
                haze_col=haze_c, haze_amt=(.5 + .22 * gold) * (1 + .45 * dull), haze_start=dict(Sunny=50, Cloudy=35, Rain=12, Windy=45)[w], haze_depth=dict(Sunny=900, Cloudy=700, Rain=420, Windy=850)[w], ao=.12 + .43 * day, exposure=-.3 + .25 * gold + 1.55 * dusk + .35 * dull * day, lamps=lampf, windows=min(1, win + dull * .1 * day * (0 < win < .7 or w == 'Rain')))


def world24(name):
    """physical sky with stars, a moon and drifting clouds; every changing number is a named Value or RGB node"""
    w = bpy.data.worlds.new(name); w.use_nodes = True; g = G(w.node_tree); out = g.node('ShaderNodeOutputWorld'); d = g.node('ShaderNodeTexCoord').outputs['Generated']; sx = g.node('ShaderNodeSeparateXYZ', Vector=d); z = sx.outputs[2]; P = {}
    def val(n, v=0.0): k = g.node('ShaderNodeValue'); k.name = k.label = n; k.outputs[0].default_value = v; P[n] = k; return k.outputs[0]
    def rgb(n): k = g.node('ShaderNodeRGB'); k.name = k.label = n; P[n] = k; return k.outputs[0]
    def direction(n): k = g.node('ShaderNodeCombineXYZ'); k.name = k.label = n; P[n] = k; return k.outputs[0]
    def dot(a, b): k = g.node('ShaderNodeVectorMath', {'operation': 'DOT_PRODUCT'}); g.l.new(a, k.inputs[0]); g.l.new(b, k.inputs[1]); return k.outputs['Value']
    sk = g.node('ShaderNodeTexSky'); sk.sky_type = 'MULTIPLE_SCATTERING'; sk.sun_disc = False; sk.altitude = 60; sk.air_density = 1.0; sk.aerosol_density = 1.6; sk.ozone_density = 1.2; P['sky_tex'] = sk; g.l.new(g.node('ShaderNodeCombineXYZ', X=sx.outputs[0], Y=sx.outputs[1], Z=g.math('MAXIMUM', z, .012)).outputs[0], sk.inputs[0])     # below the horizon: carry on the horizon haze, not the dark underside
    base_ = g.mix(1.0, sk.outputs[0], g.node('ShaderNodeCombineXYZ', X=val('sky'), Y=P['sky'].outputs[0], Z=P['sky'].outputs[0]).outputs[0], 'MULTIPLY'); night = val('night')
    ng = g.mix(g.rng(z, 0, .7), (.0075, .0105, .018, 1), (.0022, .0036, .0085, 1)); col = g.mix(1.0, base_, g.mix(night, (0, 0, 0, 1), ng), 'ADD')
    vo = g.node('ShaderNodeTexVoronoi', Vector=d, Scale=150.0); br = g.node('ShaderNodeTexWhiteNoise', Vector=vo.outputs['Position']).outputs[0]; star = g.math('MULTIPLY', g.math('LESS_THAN', vo.outputs['Distance'], g.math('MULTIPLY', g.math('POWER', br, 7.0), .085)), g.math('POWER', br, 5.0)); mw = g.rng(g.node('ShaderNodeTexNoise', Vector=d, Scale=2.2, Detail=7.0, Roughness=.62).outputs[0], .5, .8)
    col = g.mix(1.0, col, g.mix(night, (0, 0, 0, 1), g.mix(1.0, g.mix(star, (0, 0, 0, 1), (.62, .68, .85, 1)), g.mix(mw, (0, 0, 0, 1), (.006, .0065, .011, 1)), 'ADD')), 'ADD')
    md = dot(d, direction('moon_dir')); disc = g.rng(md, .99984, .99988); cr = g.rng(g.node('ShaderNodeTexNoise', Vector=d, Scale=70.0, Detail=4.0).outputs[0], .35, .65, .55, 1.0); halo = g.math('MULTIPLY', g.math('POWER', g.math('MAXIMUM', md, 0.0), 420.0), .05); mv = val('moon_vis')
    col = g.mix(1.0, col, g.mix(g.math('MULTIPLY', mv, g.math('ADD', g.math('MULTIPLY', disc, cr), halo), clamp=True), (0, 0, 0, 1), (1.3, 1.25, 1.1, 1)), 'ADD')
    tm = val('time'); zz = g.math('MAXIMUM', z, .02); pl = g.node('ShaderNodeCombineXYZ', X=g.math('ADD', g.math('DIVIDE', sx.outputs[0], g.math('ADD', zz, .12)), g.math('MULTIPLY', tm, .016)), Y=g.math('DIVIDE', sx.outputs[1], g.math('ADD', zz, .12)), Z=g.math('MULTIPLY', tm, .006)).outputs[0]
    no = lambda v: g.node('ShaderNodeTexNoise', Vector=v, Scale=.55, Detail=9.0, Roughness=.56, Distortion=.35).outputs[0]; sund = direction('sun_dir'); n1, n2 = no(pl), no(g.vmath('ADD', pl, g.vmath('MULTIPLY', sund, (.12, .12, 0)))); cv = val('cover')
    lo = g.math('SUBTRACT', .7, g.math('MULTIPLY', cv, .47)); cover = g.node('ShaderNodeMapRange', Value=n1, From_Min=lo, From_Max=g.math('ADD', lo, .2)).outputs[0]; shade = g.rng(g.math('SUBTRACT', n1, n2), -.05, .06); thick = g.rng(n1, .35, .75)
    cl = g.mix(g.math('MULTIPLY', shade, g.math('SUBTRACT', 1.0, g.math('MULTIPLY', thick, .35))), rgb('cl_dark'), rgb('cl_light')); sil = g.math('MULTIPLY', g.math('POWER', g.math('MAXIMUM', dot(d, sund), 0.0), 9.0), .6); cl = g.mix(sil, cl, P['cl_light'].outputs[0], 'ADD')
    col = g.mix(g.math('MULTIPLY', cover, g.rng(z, -.01, .1, 0, .94)), col, cl)
    g.l.new(g.node('ShaderNodeBackground', Color=col, Strength=1.0).outputs[0], out.inputs[0]); return w, P


def wind_groups():
    """two shared geometry-node groups: hanging things ripple from the top, growing things bend from the root. One driver each reads d5_wind."""
    cloth_ = [bpy.data.materials[n] for n in ('Linen', 'Fabric', 'Fabric_Red', 'Fabric_Blue', 'Fabric_Ochre', 'Fabric_Green', 'SignGold') if n in bpy.data.materials]; res = []
    for name, hang in (('D5_Wind_Hang', True), ('D5_Wind_Grow', False)):
        t = bpy.data.node_groups.new(name, 'GeometryNodeTree'); t.is_modifier = True; t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); t.interface.new_socket('Whole object', in_out='INPUT', socket_type='NodeSocketBool'); t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        g = G(t); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput'); pos = g.node('GeometryNodeInputPosition').outputs[0]; sp = g.node('ShaderNodeSeparateXYZ', Vector=pos); wv = g.node('ShaderNodeValue'); wv.name = 'wind'
        so = g.node('GeometryNodeSelfObject'); oi = g.node('GeometryNodeObjectInfo'); g.l.new(so.outputs[0], oi.inputs['Object']); loc = oi.outputs['Location']; sec = g.node('GeometryNodeInputSceneTime').outputs['Seconds']; ph = g.vmath('MULTIPLY', loc, (.09, .06, 0)); ps = g.node('ShaderNodeSeparateXYZ', Vector=ph); phase = g.math('ADD', ps.outputs[0], ps.outputs[1])
        gust = g.math('ADD', .55, g.math('MULTIPLY', .45, g.math('SINE', g.math('ADD', g.math('MULTIPLY', sec, .9), phase)))); bb = g.node('GeometryNodeBoundBox'); g.l.new(gi.outputs[0], bb.inputs[0]); mx = g.node('ShaderNodeSeparateXYZ', Vector=bb.outputs['Max']).outputs[2]
        k = g.math('MAXIMUM', g.math('SUBTRACT', mx, sp.outputs[2]), 0.0) if hang else g.math('MAXIMUM', sp.outputs[2], 0.0); k = g.math('MULTIPLY', k, .34) if hang else g.math('MULTIPLY', g.math('POWER', k, 1.5), .022)
        rip = g.math('SINE', g.math('ADD', g.math('ADD', g.math('MULTIPLY', sp.outputs[0], 4.2), g.math('MULTIPLY', sp.outputs[2], 3.1)), g.math('ADD', g.math('MULTIPLY', sec, 6.5), g.math('MULTIPLY', phase, 9.0)))); nn = g.node('ShaderNodeTexNoise', Vector=g.vmath('ADD', pos, g.node('ShaderNodeCombineXYZ', X=g.math('MULTIPLY', sec, 1.7), Y=phase).outputs[0]), Scale=1.6, Detail=2.0); nc = g.vmath('SUBTRACT', nn.outputs[1], (.5, .5, .5))
        amp = g.math('MULTIPLY', g.math('MULTIPLY', k, wv.outputs[0]), gust); y = g.math('MULTIPLY', amp, g.math('ADD', 1.0, g.math('MULTIPLY', rip, .32 if hang else .1))); off = g.vmath('ADD', g.node('ShaderNodeCombineXYZ', X=g.math('MULTIPLY', amp, .15 if hang else .6), Y=y, Z=g.math('MULTIPLY', g.math('MULTIPLY', amp, amp), .5) if hang else 0.0).outputs[0], g.vmath('SCALE', nc, amp) if False else g.vmath('MULTIPLY', nc, g.node('ShaderNodeCombineXYZ', X=amp, Y=amp, Z=amp).outputs[0]))
        st = g.node('GeometryNodeSetPosition'); g.l.new(gi.outputs[0], st.inputs[0]); g.l.new(off, st.inputs['Offset'])
        if hang:
            sel = gi.outputs[1]
            for m in cloth_: ms = g.node('GeometryNodeMaterialSelection'); ms.inputs[0].default_value = m; o_ = g.node('FunctionNodeBooleanMath', {'operation': 'OR'}); g.l.new(sel, o_.inputs[0]); g.l.new(ms.outputs[0], o_.inputs[1]); sel = o_.outputs[0]
            g.l.new(sel, st.inputs['Selection'])
        g.l.new(st.outputs[0], go.inputs[0]); res.append((t, wv))
    return res


def wind(root):
    """hang the wind on everything that moves"""
    (hg, hv), (gg, gv) = wind_groups()
    for v in (hv, gv):
        dr = v.outputs[0].driver_add('default_value').driver; dr.type = 'SCRIPTED'; q = dr.variables.new(); q.name = 'w'; q.type = 'CONTEXT_PROP'; q.targets[0].context_property = 'ACTIVE_SCENE'; q.targets[0].data_path = '["d5_wind"]'; q.targets[0].use_fallback_value = True; q.targets[0].fallback_value = .1; dr.expression = 'w'
    n = 0
    for o in [o for c in root.children for o in c.objects if o.data]:
        m = o.data.name; h = m.startswith(('SM_Laundry_', 'SM_LaundryLine', 'SM_Banner_', 'SM_Bunting')); s = m.startswith('SM_LanternString'); t = m.startswith(('SM_Tree_', 'SM_Shrub'))
        if h or s or t: k = o.modifiers.new('Wind', 'NODES'); k.node_group = gg if t else hg; n += 1; (setattr(getattr(k.properties.inputs, [i for i in hg.interface.items_tree if i.name == 'Whole object'][0].identifier), 'value', True) if s else None)
    print('objects moved by the wind', n)


def rain(sc, cam):
    """falling streaks in a box that travels with the camera"""
    import numpy as np
    r = np.random.default_rng(4); n = 9000; P = np.c_[r.uniform(-16, 16, n), r.uniform(-16, 16, n), r.uniform(-7, 11, n)]; a = r.uniform(0, math.pi, n); L = r.uniform(.22, .5, n); W = .0016; dx, dy = np.cos(a) * W, np.sin(a) * W; o0 = np.zeros(n)
    V = np.stack([np.c_[P[:, 0] - dx, P[:, 1] - dy, P[:, 2]], np.c_[P[:, 0] + dx, P[:, 1] + dy, P[:, 2]], np.c_[P[:, 0] + dx + .02, P[:, 1] + dy, P[:, 2] + L], np.c_[P[:, 0] - dx + .02, P[:, 1] - dy, P[:, 2] + L]], 1).reshape(-1, 3); me = bpy.data.meshes.new('FX_Rain'); me.from_pydata(V.tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)])
    at_ = me.attributes.new('base', 'FLOAT', 'POINT'); at_.data.foreach_set('value', np.repeat(P[:, 2], 4)); m = bpy.data.materials.get('Rain') or bpy.data.materials.new('Rain'); m.use_nodes = True; g = G(m.node_tree); out = g.node('ShaderNodeOutputMaterial'); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, .3); g.l.new(g.node('ShaderNodeBsdfTransparent').outputs[0], mx.inputs[1]); g.l.new(g.node('ShaderNodeBsdfGlass', Color=(.9, .95, 1, 1), Roughness=.05, IOR=1.33).outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0]); me.materials.append(m)
    ob = bpy.data.objects.new('FX_Rain', me); sc.collection.objects.link(ob); c = ob.constraints.new('COPY_LOCATION'); c.target = cam; ob.visible_shadow = False
    t = bpy.data.node_groups.new('D5_RainFall', 'GeometryNodeTree'); t.is_modifier = True; t.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); t.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); g = G(t); gi, go = g.node('NodeGroupInput'), g.node('NodeGroupOutput'); na = g.node('GeometryNodeInputNamedAttribute'); na.inputs[0].default_value = 'base'; sec = g.node('GeometryNodeInputSceneTime').outputs['Seconds']
    z0 = na.outputs[0]; z1 = g.math('SUBTRACT', g.math('FLOORED_MODULO', g.math('ADD', g.math('SUBTRACT', z0, g.math('MULTIPLY', sec, 8.7)), 7.0), 18.0), 7.0); st = g.node('GeometryNodeSetPosition'); g.l.new(gi.outputs[0], st.inputs[0]); g.l.new(g.node('ShaderNodeCombineXYZ', Z=g.math('SUBTRACT', z1, z0)).outputs[0], st.inputs['Offset']); g.l.new(st.outputs[0], go.inputs[0]); ob.modifiers.new('Fall', 'NODES').node_group = t


def cycle(sc, w, lampc, D, step=10):
    """builds and key-frames one 24-hour scene"""
    base(sc); sc.world, P = world24('Sky_' + w); sc.frame_start, sc.frame_end, sc.render.fps = 0, 1439, 24; sc.view_settings.look = 'AgX - Medium High Contrast'; haze(sc, 'bccbd6', 50, 900, .6, .16); sc.cycles.use_fast_gi = True; sc.cycles.fast_gi_method = 'ADD'; sc.world.light_settings.distance = 4.0; sc.collection.children.link(lampc)
    L = {}
    for n in ('Sun', 'Moon'): d = bpy.data.lights.new(f'{n}_{w}', 'SUN'); d.angle = math.radians(.6); o = bpy.data.objects.new(f'{n}_{w}', d); o.rotation_mode = 'QUATERNION'; o.location = (0, 0, 120); sc.collection.objects.link(o); L[n] = o
    L['Moon'].data.color = lin('a9c0ea')[:3]; ct = sc.compositing_node_group; hz = next(n for n in ct.nodes if n.type == 'MIX'); amt = next(n for n in ct.nodes if n.type == 'MATH' and n.operation == 'MULTIPLY' and not n.inputs[1].is_linked); q0 = {}; az0 = None; ii = [i for i in hz.inputs if i.type == 'RGBA'][1]
    for k in ('d5_lamps', 'd5_windows', 'd5_wet', 'd5_wind', 'd5_time'): sc[k] = 0.0
    sc['d5_wet'] = 1.0 if w == 'Rain' else 0.0; sc['d5_wind'] = dict(Sunny=.12, Cloudy=.2, Rain=.35, Windy=1.0)[w]
    m = sc.world.mist_settings
    for f in range(0, 1441, step):
        s = state(f / 60, w)
        def key(o, path, v, idx=-1): setattr(o, path, v) if not path.startswith('[') else o.__setitem__(path[2:-2], v); o.keyframe_insert(path, frame=f)
        for n in ('sky', 'night', 'moon_vis', 'cover'): key(P[n].outputs[0], 'default_value', s[n])
        for n in ('cl_light', 'cl_dark'): key(P[n].outputs[0], 'default_value', (*s[n], 1))
        for n in ('sun_dir', 'moon_dir'): [key(P[n].inputs[i], 'default_value', s[n][i]) for i in range(3)]
        az = s['sun_az']; az = az if az0 is None else az + 2 * math.pi * round((az0 - az) / (2 * math.pi)); az0 = az; key(P['sky_tex'], 'sun_elevation', s['sun_el']); key(P['sky_tex'], 'sun_rotation', az)
        for n, dv in (('Sun', s['sun_dir']), ('Moon', s['moon_dir'])): q = (-dv).to_track_quat('-Z', 'Y'); q = -q if n in q0 and q.dot(q0[n]) < 0 else q; q0[n] = q; key(L[n], 'rotation_quaternion', q)
        key(L['Sun'].data, 'energy', s['sun_e']); key(L['Sun'].data, 'color', s['sun_col']); key(L['Moon'].data, 'energy', s['moon_e']); key(ii, 'default_value', (*s['haze_col'], 1)); key(amt.inputs[1], 'default_value', min(.95, s['haze_amt'])); key(sc.world.light_settings, 'ao_factor', s['ao']); key(sc.view_settings, 'exposure', s['exposure'])
        key(sc, '["d5_lamps"]', s['lamps']); key(sc, '["d5_windows"]', s['windows'])
    L['Sun'].data.angle = s['sun_size']; m.start, m.depth = s['haze_start'], s['haze_depth']
    for o, path in ((sc, '["d5_time"]'), (P['time'].outputs[0], 'default_value')):                  # playback seconds, moves water, smoke and clouds
        for f in (0, 1440): (sc.__setitem__('d5_time', f / 24) if o == sc else setattr(o, path, f / 24)); o.keyframe_insert(path, frame=f)
        for lay in o.id_data.animation_data.action.layers:
            for st in lay.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        if fc.data_path.endswith('"d5_time"]') or ('"time"' in fc.data_path): [setattr(kp, 'interpolation', 'LINEAR') for kp in fc.keyframe_points]
    for h, n in ((0, 'Midnight'), (5, 'Sunrise'), (8, 'Morning'), (12, 'Noon'), (18.6, 'Sunset'), (19.6, 'Lamps lit'), (22, 'Night')): sc.timeline_markers.new(f'{n} {int(h):02d}:{int(h % 1 * 60):02d}', frame=int(h * 60))
    sc.frame_set(690)


def setups(day, root):
    rooms(root); lampc, D = lamps(root); wind(root); day.name = 'D5_Sunny_24h'
    for w in WEATHER:
        sc = day if w == 'Sunny' else bpy.data.scenes.new(f'D5_{w}_24h')
        if sc != day: sc.collection.children.link(root)
        cycle(sc, w, lampc, D)
    for d in D.values():                                                    # lamp brightness follows the d5_lamps value of whichever scene is open
        dr = d.driver_add('energy').driver; dr.type = 'SCRIPTED'; q = dr.variables.new(); q.name = 'k'; q.type = 'CONTEXT_PROP'; q.targets[0].context_property = 'ACTIVE_SCENE'; q.targets[0].data_path = '["d5_lamps"]'; q.targets[0].use_fallback_value = True; q.targets[0].fallback_value = 1.0; dr.expression = f"k * {d['d5_full']}"
    gold = bpy.data.scenes.new('D5_GoldenHour'); gold.frame_end = 1439; gold.frame_current = 1065; gold.collection.children.link(root); base(gold); el, az = math.radians(25), math.radians(116); gold.world, sd = sky('Sky_GoldenHour', el, az, 1.15, True, (math.radians(14), math.radians(4))); sun(gold, 'Sun_GoldenHour', sd, 'ffb866', 7.5, 1.0); gold.view_settings.look = 'AgX - Medium High Contrast'; gold.view_settings.exposure = .1; haze(gold, 'e6bd7c', 26, 900, .82, .45); ambient(gold, .32); gold.collection.children.link(lampc)
    for k, v in (('d5_lamps', .9), ('d5_windows', .35), ('d5_wet', 0.0), ('d5_wind', .15), ('d5_time', 3.0)): gold[k] = v
    for sc in bpy.data.scenes: cam = bpy.data.objects.new('Camera_' + sc.name, bpy.data.cameras.new('Camera_' + sc.name)); cam.data.clip_end = 3000; cam.location = (-6, 30, 5); cam.rotation_euler = (math.radians(92), 0, math.radians(3)); sc.collection.objects.link(cam); sc.camera = cam; (rain(sc, cam) if 'Rain' in sc.name else None)
