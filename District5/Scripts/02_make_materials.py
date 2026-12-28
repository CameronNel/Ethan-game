"""Builds the shared Blender material library: one master shader group + every District 5 material."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, json
from d5.core import *
from d5.nodes import G, lin

reset()
IMG = {}


def img(n, data=False):
    k = f'T_{n}.jpg'
    if k not in IMG:
        i = bpy.data.images.load(f'{TEX}/{k}'); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        i.filepath = f'//../Textures/{k}'; IMG[k] = i
    return IMG[k]


# ---- master group: tint, world-scale variation, ground grime, per-object variation
gt = bpy.data.node_groups.new('D5_Master', 'ShaderNodeTree')
for n, t, d in (('Base', 'Color', (1, 1, 1, 1)), ('Tint', 'Color', (1, 1, 1, 1)), ('Variation', 'Float', 1.0), ('Grime', 'Float', 1.0), ('Rough', 'Float', .7), ('Metal', 'Float', 0.0)):
    s = gt.interface.new_socket(n, in_out='INPUT', socket_type=f'NodeSocket{t}'); s.default_value = d
gt.interface.new_socket('Color', in_out='OUTPUT', socket_type='NodeSocketColor'); gt.interface.new_socket('Rough', in_out='OUTPUT', socket_type='NodeSocketFloat')
gt.interface.new_socket('Metal', in_out='OUTPUT', socket_type='NodeSocketFloat')
g = G(gt); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput')
pos = g.node('ShaderNodeNewGeometry').outputs['Position']; oi = g.node('ShaderNodeObjectInfo')
wear = g.node('ShaderNodeSeparateColor', Color=g.node('ShaderNodeAttribute', {'attribute_name': 'Wear'}).outputs[0])
big = g.node('ShaderNodeTexNoise', Vector=pos, Scale=.35, Detail=3.0).outputs[0]
sp = g.node('ShaderNodeSeparateXYZ', Vector=pos)
st = g.node('ShaderNodeCombineXYZ', X=g.math('ADD', sp.outputs[0], sp.outputs[1]), Y=g.math('SUBTRACT', sp.outputs[0], sp.outputs[1]), Z=g.math('MULTIPLY', sp.outputs[2], .09))
streak = g.node('ShaderNodeTexNoise', Vector=st.outputs[0], Scale=2.4, Detail=4.0, Roughness=.65).outputs[0]
c = g.mix(1.0, gi.outputs['Base'], gi.outputs['Tint'], 'MULTIPLY')
vv = g.math('ADD', g.rng(big, .3, .7, .84, 1.12), g.math('MULTIPLY', g.math('SUBTRACT', oi.outputs['Random'], .5), .2))
vv = g.math('ADD', vv, g.math('MULTIPLY', g.math('SUBTRACT', wear.outputs[1], .5), .16))
vv = g.mixf(gi.outputs['Variation'], 1.0, vv)
hue = g.math('ADD', .5, g.math('MULTIPLY', g.math('MULTIPLY', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', oi.outputs['Random'], 17.3)), .5), .025), gi.outputs['Variation']))
c = g.node('ShaderNodeHueSaturation', Hue=hue, Value=vv, Color=c).outputs[0]
gr = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', g.math('MULTIPLY', wear.outputs[0], g.rng(big, .2, .55)), 1.0), g.math('MULTIPLY', g.rng(streak, .47, .72), .62)), gi.outputs['Grime'], clamp=True)
c = g.mix(gr, c, g.mix(1.0, c, lin('6e5d48'), 'MULTIPLY'))
g.set(go, 'Color', c); g.set(go, 'Rough', g.math('ADD', gi.outputs['Rough'], g.math('MULTIPLY', gr, .12), clamp=True)); g.set(go, 'Metal', g.math('MULTIPLY', gi.outputs['Metal'], g.math('SUBTRACT', 1.0, g.math('MULTIPLY', gr, .5))))

INFO = {}


def tex(name, src, tint='ffffff', var=1.0, grime=1.0, nstr=1.0, rough=0.0, tile=None, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True; g = G(m.node_tree)
    out = g.node('ShaderNodeOutputMaterial'); bs = g.node('ShaderNodeBsdfPrincipled'); g.l.new(bs.outputs[0], out.inputs[0])
    uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]
    t = lambda k, d=False: g.node('ShaderNodeTexImage', {'image': img(f'{src}_{k}', d)}, Vector=uv).outputs[0]
    orm = g.node('ShaderNodeSeparateColor', Color=t('ORM', True))
    k = g.node('ShaderNodeGroup', {'node_tree': gt}, Base=t('BC'), Tint=lin(tint), Variation=var, Grime=grime, Rough=g.math('ADD', orm.outputs[1], rough), Metal=orm.outputs[2])
    g.set(bs, 'Base Color', k.outputs[0]); g.set(bs, 'Roughness', k.outputs[1]); g.set(bs, 'Metallic', k.outputs[2])
    g.set(bs, 'Normal', g.node('ShaderNodeNormalMap', {'uv_map': 'UVMap'}, Strength=nstr, Color=t('N', True)).outputs[0])
    if emit:
        # only the red veins glow, so the mineral body stays grey (locked in the brief)
        c = g.node('ShaderNodeSeparateColor', Color=t('BC')); vein = g.math('MINIMUM', g.math('MAXIMUM', g.math('MULTIPLY', g.math('SUBTRACT', g.math('SUBTRACT', c.outputs[0], c.outputs[1]), .03), 12.0), 0.0), 1.0)
        g.set(bs, 'Emission Color', lin(emit[0])); g.set(bs, 'Emission Strength', g.math('MULTIPLY', vein, emit[1]))
    m.diffuse_color = lin(tint)
    INFO[name] = dict(texture=src, tint=tint, emissive=emit)
    return m


def plain(name, col, rough=.6, metal=0, emit=None, trans=0, alpha=1, ior=1.45, var=.6, build=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True; g = G(m.node_tree)
    out = g.node('ShaderNodeOutputMaterial'); bs = g.node('ShaderNodeBsdfPrincipled', Roughness=rough, Metallic=metal, IOR=ior, Transmission_Weight=trans, Alpha=alpha)
    g.l.new(bs.outputs[0], out.inputs[0])
    oi = g.node('ShaderNodeObjectInfo').outputs['Random']; pt = g.node('ShaderNodeSeparateColor', Color=g.node('ShaderNodeAttribute', {'attribute_name': 'Wear'}).outputs[0]).outputs[1]
    g.set(bs, 'Base Color', g.node('ShaderNodeHueSaturation', Color=lin(col), Value=g.math('ADD', 1.0, g.math('MULTIPLY', g.math('SUBTRACT', pt, .5), var))).outputs[0])
    if emit:
        g.set(bs, 'Emission Color', lin(emit[0])); g.set(bs, 'Emission Strength', emit[1])
    if build:
        build(g, bs, out, oi, pt)
    m.diffuse_color = lin(col)
    INFO[name] = dict(color=col, roughness=rough, metallic=metal, emissive=emit, translucent=bool(trans) or alpha < 1)
    return m


# ---- 8+ wall finishes
tex('Ashlar', 'Ashlar'); tex('AshlarWarm', 'Ashlar', 'ffe6bf'); tex('AshlarDark', 'Ashlar', 'b0aba6')
tex('Rubble', 'Rubble'); tex('Brick', 'Brick'); tex('BrickOchre', 'Brick', 'fff0b8', rough=.05); tex('BrickSoot', 'Brick', 'a3978f')
tex('Plaster', 'Plaster', 'efe2c8'); tex('PlasterOchre', 'Plaster', 'dcbc90'); tex('PlasterGrey', 'Plaster', 'b4bcbb'); tex('PlasterRose', 'Plaster', 'c99a80'); tex('PlasterSage', 'Plaster', 'b6bd9a')
tex('Trim', 'Trim'); tex('TrimDark', 'Trim', 'a39c92'); tex('CanalStone', 'CanalStone', grime=.4)
tex('Cobble', 'Cobble', grime=.3); tex('CobbleWarm', 'Cobble', 'f3dfc2', grime=.3); tex('Flagstone', 'Flagstone', grime=.3); tex('Dirt', 'Dirt', grime=0)
tex('Slate', 'Slate', grime=.4); tex('StoneTile', 'StoneTile', grime=.4); tex('StoneTileRust', 'StoneTile', 'd8a184', grime=.4)
tex('WoodPlank', 'Planks'); tex('WoodDark', 'Wood', 'c9b6a6'); tex('WoodPale', 'Planks', 'ffe9c9')
tex('WoodPainted_Green', 'Planks', '7f9a82'); tex('WoodPainted_Red', 'Planks', 'b0604a'); tex('WoodPainted_Blue', 'Planks', '7d93a8')
tex('IronPlate', 'IronPlate', 'c4b3a8', grime=.6); tex('Iron', 'Iron', grime=.4); tex('Rust', 'Rust', 'b39d8e', grime=.4); tex('Steel', 'Steel', grime=.6)
tex('Brass', 'Brass', grime=.5); tex('Copper', 'Copper', grime=.5)
tex('Fabric', 'Fabric', grime=.4); tex('Fabric_Red', 'Fabric', 'a5503f', grime=.4); tex('Fabric_Green', 'Fabric', '76805c', grime=.4); tex('Fabric_Ochre', 'Fabric', 'cf9a4f', grime=.4)
tex('Fabric_Blue', 'Fabric', '71879c', grime=.4); tex('Hull_Canvas', 'Fabric', 'b9ad98', grime=.3); tex('Leather', 'Fabric', '6d4630', grime=.4, rough=-.35)
tex('Crystal', 'Crystal', 'a4a8ac', grime=0, var=.3, emit=('ff1408', 1.1))


# ---- special surfaces
def window(lit):
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0])
        u, v = uv.outputs[0], uv.outputs[1]
        r = g.math('FRACT', g.math('ADD', g.math('MULTIPLY', oi, 13.7), g.math('MULTIPLY', pt, 7.9)))
        fu = g.math('FRACT', u); r2 = g.math('FRACT', g.math('MULTIPLY', r, 31.7)); cu = g.math('ABSOLUTE', g.math('SUBTRACT', fu, .5))
        cw = g.rng(cu, g.math('ADD', .3, g.math('MULTIPLY', r, .16)), g.math('ADD', .33, g.math('MULTIPLY', r, .16)))
        fold = g.math('ADD', .6, g.math('MULTIPLY', .4, g.math('SINE', g.math('MULTIPLY', u, 95.0))))
        # painted room: lamp glow falling off into a dark interior, shelf silhouettes low down
        dx = g.math('SUBTRACT', fu, g.math('ADD', .32, g.math('MULTIPLY', r, .36))); dy = g.math('MULTIPLY', g.math('SUBTRACT', v, g.math('ADD', .5, g.math('MULTIPLY', r2, .22))), 1.35)
        ds = g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy)))
        glow = g.math('POWER', g.rng(ds, .62, .02), 2.4)
        cell = g.node('ShaderNodeTexWhiteNoise', {'noise_dimensions': '2D'}, Vector=g.node('ShaderNodeCombineXYZ', X=g.math('ADD', g.math('FLOOR', g.math('MULTIPLY', u, 11.0)), g.math('MULTIPLY', r, 50.0)), Y=g.math('FLOOR', g.math('MULTIPLY', v, 5.0))).outputs[0]).outputs[0]
        top = g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', v, 5.0)), g.math('ADD', .35, g.math('MULTIPLY', cell, .5)))
        sil = g.math('MULTIPLY', g.math('LESS_THAN', top, 0.0), g.math('LESS_THAN', v, .42))
        room = g.mix(glow, lin('3a1607'), lin('ffb04a')); room = g.mix(g.math('MULTIPLY', sil, .72), room, lin('1c0d06')); cur = g.mix(fold, lin('2c1307'), lin('a8541a'))
        col = g.mix(cw, room, cur)
        g.set(bs, 'Base Color', lin('0f1112') if lit else g.mix(cw, lin('0b0e10'), g.mix(fold, lin('2a2620'), lin('6e6352')))); g.set(bs, 'Roughness', .1)
        g.set(bs, 'Emission Color', col); g.set(bs, 'Emission Strength', g.math('ADD', .55, g.math('MULTIPLY', glow, 2.6)) if lit else 0.0)
    return f


plain('Glass_Lit', '171a1b', .12, emit=('ffb45c', 2.0), build=window(True)); plain('Glass_Dark', '14181a', .1, build=window(False))


def thin(col, amt):
    def f(g, bs, out, oi, pt):
        t = g.node('ShaderNodeBsdfTransparent', Color=lin(col)); gl = g.node('ShaderNodeBsdfGlossy', Roughness=.05)
        fr = g.math('ADD', g.math('MULTIPLY', g.node('ShaderNodeFresnel', IOR=1.45).outputs[0], .9), amt)
        mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, fr); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(gl.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])
    return f


plain('Glass_Clear', 'dfe8e4', .05, trans=1, build=thin('e6eee9', .03)); plain('Glass_Pipe', 'cfe0dc', .05, trans=1, build=thin('cfe3df', .06))


def water(g, bs, out, oi, pt):
    p = g.node('ShaderNodeNewGeometry').outputs['Position']
    n = g.node('ShaderNodeTexNoise', Vector=g.vmath('MULTIPLY', p, (1, 1.8, 1)), Scale=1.6, Detail=5.0, Distortion=.6).outputs[0]
    g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.35, Distance=.12, Height=n).outputs[0])
    t = g.node('ShaderNodeBsdfTransparent', Color=lin('7fa39b')); mx = g.node('ShaderNodeMixShader')
    g.set(mx, 0, g.math('ADD', .62, g.math('MULTIPLY', g.node('ShaderNodeFresnel', IOR=1.33).outputs[0], .38))); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(bs.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])


def pipewater(g, bs, out, oi, pt):
    p = g.node('ShaderNodeNewGeometry').outputs['Position']; n = g.node('ShaderNodeTexNoise', Vector=g.vmath('MULTIPLY', p, (1, 1, .35)), Scale=9.0, Detail=5.0, Roughness=.7).outputs[0]
    g.set(bs, 'Base Color', g.mix(g.rng(n, .45, .7), lin('6f9da2'), lin('eef6f5'))); g.set(bs, 'Alpha', g.math('ADD', .38, g.math('MULTIPLY', g.rng(n, .45, .7), .5)))
    g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.4, Distance=.05, Height=n).outputs[0])


plain('Water', '33524e', .06, alpha=1, build=water, ior=1.33); INFO['Water']['translucent'] = True
plain('PipeWater', 'a3c4c6', .04, var=.1, emit=('7fb0b8', .1), alpha=1, build=pipewater)
plain('Flame', 'ff9a3c', .5, emit=('ff8a2a', 14)); plain('LampGlow', 'ffd08a', .3, emit=('ffb050', 9)); plain('CrystalAura', '8a1a12', .4, emit=('ff1408', 1.4)); plain('Ember', '4a1606', .9, emit=('ff3c02', .9))
plain('SignGold', 'd2a24c', .35, .8); plain('SignCream', 'eadfbf', .7); plain('SignRed', '8c2c20', .6); plain('Black', '1b1a19', .6); plain('Soot', '14110f', .95)
plain('Paper', 'e2d3ac', .9); plain('Wax', 'efe0bd', .5); plain('Terracotta', 'a75f3e', .85); plain('Ceramic', 'cfc5b0', .35); plain('CeramicBlue', '54758c', .3); plain('Bread', 'b87a3c', .85)
plain('Soil', '3d2c1d', 1); plain('Leaf_Green', '5d7238', .7, var=1.1); plain('Leaf_Rust', 'a35f2c', .7, var=1.1); plain('Leaf_Plum', '5f3a4a', .7, var=1.1); plain('Petal_Red', 'b8392b', .7); plain('Petal_Cream', 'efe0b0', .7)
plain('Bark', '4d3c2c', .95); plain('Fish_Orange', 'e8702a', .35); plain('Fish_White', 'efeae0', .35); plain('Fish_Blue', '2f5f9a', .35); plain('Bottle_Green', '3f6b46', .1, var=1.2); plain('Bottle_Amber', '8a4a18', .1, var=1.2); plain('Bottle_Blue', '35566f', .1, var=1.2)
plain('Linen', 'e6dcc6', .95, var=.3); plain('Rope', 'a5855a', .95); plain('Straw', 'c9a55a', .95); plain('Fruit_Red', 'a8321f', .4, var=1.2); plain('Fruit_Green', '7d8f3a', .5, var=1.0); plain('Fruit_Orange', 'cf7a24', .5, var=.8); plain('Smoke', '8f8778', 1)
def facade(g, bs, out, oi, pt):
    uv = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]); u, v = g.math('DIVIDE', uv.outputs[0], 2.7), g.math('DIVIDE', uv.outputs[1], 4.1); fu, fv = g.math('FRACT', u), g.math('FRACT', v)
    b_ = lambda x, a, c: g.math('MULTIPLY', g.math('GREATER_THAN', x, a), g.math('LESS_THAN', x, c)); wall = g.math('LESS_THAN', g.math('ABSOLUTE', g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]), .3)
    r = g.node('ShaderNodeTexWhiteNoise', {'noise_dimensions': '2D'}, Vector=g.node('ShaderNodeCombineXYZ', X=g.math('ADD', g.math('FLOOR', u), g.math('MULTIPLY', pt, 90.0)), Y=g.math('FLOOR', v)).outputs[0]).outputs[0]
    win = g.math('MULTIPLY', g.math('MULTIPLY', b_(fu, .33, .67), b_(fv, .25, .74)), g.math('MULTIPLY', wall, g.math('GREATER_THAN', r, .28))); band = g.math('MULTIPLY', b_(fv, .92, 1.0), wall)
    n = g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=.22, Detail=7.0, Roughness=.7).outputs[0]
    st = g.mix(g.rng(n, .3, .7), lin('6d6457'), lin('a59880')); st = g.mix(g.math('MULTIPLY', pt, .45), st, lin('7c5a45')); st = g.mix(g.math('MULTIPLY', band, .5), st, lin('c2b7a0')); lit = g.math('MULTIPLY', win, g.math('GREATER_THAN', r, .86))
    g.set(bs, 'Base Color', g.mix(win, st, lin('1b1d20'))); g.set(bs, 'Emission Color', lin('ffb45c')); g.set(bs, 'Emission Strength', g.math('MULTIPLY', lit, 1.4))


plain('BackdropHaze', '8f8573', 1, var=.4, build=facade); plain('BackdropRoof', '4a5058', .9, var=.5)


def smoke(m):
    g = G(m.node_tree); out = g.node('ShaderNodeOutputMaterial')
    tc = g.node('ShaderNodeTexCoord').outputs['Object']; sp = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeTexCoord').outputs['Generated'])
    n = g.node('ShaderNodeTexNoise', Vector=tc, Scale=.55, Detail=6.0, Roughness=.6, Distortion=.8).outputs[0]
    lw = g.node('ShaderNodeLayerWeight', Blend=.5).outputs[1]
    a = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(n, .38, .66), g.rng(lw, .75, .15)), g.math('MULTIPLY', g.rng(sp.outputs[2], 1.0, .35), .62))
    d = g.node('ShaderNodeBsdfDiffuse', Color=lin('b8ab95')); e = g.node('ShaderNodeEmission', Color=lin('9c8f7a'), Strength=.25); ad = g.node('ShaderNodeAddShader'); g.l.new(d.outputs[0], ad.inputs[0]); g.l.new(e.outputs[0], ad.inputs[1])
    t = g.node('ShaderNodeBsdfTransparent'); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, a); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(ad.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])


smoke(bpy.data.materials['Smoke']); INFO['Smoke']['translucent'] = True


def decal(col, a, rough=.9, soft=.5, sc=4.0, shiny=False):
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; c = g.vmath('LENGTH', g.vmath('SUBTRACT', uv, (.5, .5, 0)))
        n = g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=sc, Detail=6.0, Roughness=.65).outputs[0]
        e = g.math('ADD', g.math('MULTIPLY', c, 2.0), g.math('MULTIPLY', g.math('SUBTRACT', n, .5), 1.5)); al = g.math('MULTIPLY', g.rng(e, .95, .95 - soft), a)
        g.set(bs, 'Alpha', al); g.set(bs, 'Base Color', lin(col)); g.set(bs, 'Roughness', rough)
    return f


for n_, c_, a_, r_, s_, k_ in (('Decal_Damp', '3a3228', .55, .6, .7, 3.0), ('Decal_Rust', '6e3a1c', .7, .9, .7, 5.0), ('Decal_Soot', '14110f', .75, .95, .8, 2.5), ('Decal_Moss', '4f5d33', .95, 1, .3, 9.0), ('Decal_Mud', '5a4531', .7, .85, .55, 5.0), ('Decal_Residue', '8c1f18', .8, .3, .35, 8.0), ('Decal_Ink', '101820', .95, .25, .1, 5.0), ('Puddle', '2b2f2e', .92, .02, .12, 1.6)):
    plain(n_, c_, r_, alpha=a_, build=decal(c_, a_, r_, s_, k_))
plain('Chalk', 'e9e4d6', 1, var=.2); plain('Chalk_Pink', 'd99a8c', 1, var=.2); plain('Chalk_Blue', '9db4c4', 1, var=.2)
bpy.ops.wm.save_as_mainfile(filepath=MATLIB, compress=True, relative_remap=False)
for i in bpy.data.images:
    print(i.filepath) if not i.filepath.startswith('//') else None
json.dump(INFO, open(f'{ROOT}/Data/materials.json', 'w'), indent=1)
print('materials', len(INFO))
