"""Builds the shared Blender material library from the scanned surfaces: one master shader group + every District 5 material.
Materials listen to four scene properties, so one file serves every hour and weather:
  d5_lamps  0 day .. 1 night (street lamps)     d5_windows  share of homes with a lamp lit, 0..1     d5_wet  0 dry .. 1 heavy rain     d5_wind  0..1 (used by the map's drivers)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, json
from d5.core import *
from d5.nodes import G, lin

reset()
IMG = {}


def img(k, data=False):
    if k not in IMG:
        i = bpy.data.images.load(f'{TEX}/{k}'); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.filepath = f'//../Textures/{k}'; IMG[k] = i
    return IMG[k]


prop = lambda g, n: g.node('ShaderNodeAttribute', {'attribute_type': 'VIEW_LAYER', 'attribute_name': n}).outputs['Fac']
wearc = lambda g: g.node('ShaderNodeSeparateColor', Color=g.node('ShaderNodeAttribute', {'attribute_name': 'Wear'}).outputs[0])

# ---- master group: tint, crevice shading, world-scale variation, streaks, ground splash, moss, rain
gt = bpy.data.node_groups.new('D5_Master', 'ShaderNodeTree')
for n, t, d in (('Base', 'Color', (1, 1, 1, 1)), ('Tint', 'Color', (1, 1, 1, 1)), ('Variation', 'Float', 1.0), ('Grime', 'Float', 1.0), ('Rough', 'Float', .7), ('Metal', 'Float', 0.0), ('AO', 'Float', 1.0), ('Moss', 'Float', 0.0), ('Porous', 'Float', 1.0), ('Puddle', 'Float', 0.0), ('Height', 'Float', .5)):
    s = gt.interface.new_socket(n, in_out='INPUT', socket_type=f'NodeSocket{t}'); s.default_value = d
for n, t in (('Color', 'Color'), ('Rough', 'Float'), ('Metal', 'Float'), ('Relief', 'Float')): gt.interface.new_socket(n, in_out='OUTPUT', socket_type=f'NodeSocket{t}')
g = G(gt); gi = g.node('NodeGroupInput'); go = g.node('NodeGroupOutput'); I = gi.outputs
geo = g.node('ShaderNodeNewGeometry'); pos = geo.outputs['Position']; oi = g.node('ShaderNodeObjectInfo').outputs['Random']; wear = wearc(g); up = g.math('MAXIMUM', g.node('ShaderNodeSeparateXYZ', Vector=geo.outputs['True Normal']).outputs[2], 0.0)
big = g.node('ShaderNodeTexNoise', Vector=pos, Scale=.35, Detail=4.0).outputs[0]; mid = g.node('ShaderNodeTexNoise', Vector=pos, Scale=1.7, Detail=6.0, Roughness=.62).outputs[0]
sp = g.node('ShaderNodeSeparateXYZ', Vector=pos)
st = g.node('ShaderNodeCombineXYZ', X=g.math('ADD', sp.outputs[0], sp.outputs[1]), Y=g.math('SUBTRACT', sp.outputs[0], sp.outputs[1]), Z=g.math('MULTIPLY', sp.outputs[2], .09))
streak = g.node('ShaderNodeTexNoise', Vector=st.outputs[0], Scale=2.4, Detail=6.0, Roughness=.68).outputs[0]
c = g.mix(1.0, I['Base'], I['Tint'], 'MULTIPLY')
vv = g.math('ADD', g.rng(big, .3, .7, .82, 1.14), g.math('MULTIPLY', g.math('SUBTRACT', oi, .5), .16))
vv = g.math('ADD', vv, g.math('MULTIPLY', g.math('SUBTRACT', wear.outputs[1], .5), .3))                       # every stone, slate and board a little different
vv = g.math('MULTIPLY', g.mixf(I['Variation'], 1.0, vv), g.mixf(.65, 1.0, I['AO']))
hue = g.math('ADD', .5, g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', oi, 17.3)), .5), .02), g.math('MULTIPLY', g.math('SUBTRACT', g.math('FRACT', g.math('MULTIPLY', wear.outputs[1], 23.7)), .5), .022)), I['Variation']))
c = g.node('ShaderNodeHueSaturation', Hue=hue, Value=vv, Color=c).outputs[0]
gr = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', wear.outputs[0], g.rng(mid, .25, .6, .35, 1.0)), g.math('MULTIPLY', g.math('MULTIPLY', g.rng(streak, .47, .74), g.rng(big, .35, .6, .4, 1.0)), .7)), I['Grime'], clamp=True)
c = g.mix(gr, c, g.mix(1.0, c, lin('75675a'), 'MULTIPLY'))
ms = g.math('MULTIPLY', g.rng(g.math('ADD', mid, g.math('ADD', g.math('MULTIPLY', wear.outputs[0], .2), g.math('MULTIPLY', up, .1))), .6, .74), I['Moss'], clamp=True)
c = g.mix(g.math('MULTIPLY', ms, .8), c, g.mix(mid, lin('2c331a'), lin('6d6f38')))
wet = prop(g, 'd5_wet'); film = g.math('MULTIPLY', wet, g.math('ADD', .45, g.math('MULTIPLY', up, .55)), clamp=True)
low = g.math('SUBTRACT', g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', 1.0, I['Height']), .28), g.rng(big, .35, .68)), g.math('SUBTRACT', 1.02, g.math('MULTIPLY', wet, .62)))
pud = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(low, 0.0, .07), g.math('GREATER_THAN', up, .9)), g.math('MULTIPLY', I['Puddle'], g.rng(wet, .05, .3)), clamp=True)
c = g.mix(g.math('MULTIPLY', film, I['Porous']), c, g.mix(1.0, c, lin('a9a39c'), 'MULTIPLY')); c = g.mix(g.math('MULTIPLY', pud, .55), c, lin('1f211e'))
ro = g.math('ADD', I['Rough'], g.math('MULTIPLY', gr, .1), clamp=True); ro = g.mixf(film, ro, g.math('MULTIPLY', ro, .42)); ro = g.mixf(pud, ro, .02)
g.set(go, 'Color', c); g.set(go, 'Rough', ro); g.set(go, 'Metal', g.math('MULTIPLY', I['Metal'], g.math('SUBTRACT', 1.0, g.math('MULTIPLY', gr, .5)))); g.set(go, 'Relief', g.math('SUBTRACT', 1.0, g.math('MULTIPLY', pud, .97)))

INFO = {}
hx = lambda c: lin(c) if isinstance(c, str) else (*c, 1)


def tex(name, src, tint='ffffff', var=1.0, grime=1.0, nstr=1.0, rough=0.0, moss=0.0, porous=1.0, puddle=0.0, emit=None, layer=None, bc=None, metal=None, soft=False):
    """soft: break up repeats of an unstructured surface with a second, turned sample.  layer=(set, amount): fallen render showing the wall beneath"""
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True; g = G(m.node_tree)
    out = g.node('ShaderNodeOutputMaterial'); bs = g.node('ShaderNodeBsdfPrincipled'); g.l.new(bs.outputs[0], out.inputs[0])
    uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; pos = g.node('ShaderNodeNewGeometry').outputs['Position']
    t = lambda s_, k, d=False, v=uv: g.node('ShaderNodeTexImage', {'image': img(f'T_{s_}_{k}.jpg', d)}, Vector=v).outputs[0]
    b_, o_, n_ = t(bc or src, 'BC'), t(src, 'ORM', True), t(src, 'N', True)
    if soft:
        v2 = g.node('ShaderNodeMapping', Vector=uv, Location=(.37, .61, 0), Rotation=(0, 0, 0), Scale=(.61, .61, 1)).outputs[0]; k = g.rng(g.node('ShaderNodeTexNoise', Vector=pos, Scale=.8, Detail=3.0).outputs[0], .42, .58)
        b_ = g.mix(k, b_, t(bc or src, 'BC', False, v2)); n_ = g.mix(k, n_, t(src, 'N', True, v2))
    tn = hx(tint)
    if layer:
        ls, amt = layer; n = g.node('ShaderNodeTexNoise', Vector=pos, Scale=.55, Detail=8.0, Roughness=.62).outputs[0]; oi = g.node('ShaderNodeObjectInfo').outputs['Random']; e = g.math('ADD', n, g.math('MULTIPLY', oi, .06)); k = g.rng(e, 1.0 - amt, 1.0 - amt + .012)
        sc = g.node('ShaderNodeMapping', Vector=uv, Scale=(1.0 / 1.85 * TILE.get(name, 2), 1.0 / 1.85 * TILE.get(name, 2), 1)).outputs[0]; rim = g.math('MULTIPLY', g.rng(e, 1.0 - amt - .012, 1.0 - amt), g.math('SUBTRACT', 1.0, k))
        db = g.mix(1.0, t(ls, 'BC', False, sc), (1.25, 1.25, 1.25, 1), 'MULTIPLY'); b_ = g.mix(k, b_, db); b_ = g.mix(g.math('MULTIPLY', rim, .5), b_, lin('8a7f70')); o_ = g.mix(k, o_, t(ls, 'ORM', True, sc)); n_ = g.mix(k, n_, t(ls, 'N', True, sc))
    orm = g.node('ShaderNodeSeparateColor', Color=o_); h = t(src, 'H', True) if puddle else .5
    k = g.node('ShaderNodeGroup', {'node_tree': gt}, Base=b_, Tint=tn, Variation=var, Grime=grime, Rough=g.math('ADD', orm.outputs[1], rough), Metal=orm.outputs[2] if metal is None else metal, AO=orm.outputs[0], Moss=moss, Porous=porous, Puddle=puddle, Height=h)
    g.set(bs, 'Base Color', k.outputs[0]); g.set(bs, 'Roughness', k.outputs[1]); g.set(bs, 'Metallic', k.outputs[2])
    g.set(bs, 'Normal', g.node('ShaderNodeNormalMap', {'uv_map': 'UVMap'}, Strength=g.math('MULTIPLY', k.outputs[3], nstr), Color=n_).outputs[0])
    if emit:                                                                # only the red veins glow, so the mineral body stays grey (locked in the brief)
        c = g.node('ShaderNodeSeparateColor', Color=t(src, 'BC')); vein = g.math('MINIMUM', g.math('MAXIMUM', g.math('MULTIPLY', g.math('SUBTRACT', g.math('SUBTRACT', c.outputs[0], c.outputs[1]), .03), 12.0), 0.0), 1.0)
        g.set(bs, 'Emission Color', lin(emit[0])); g.set(bs, 'Emission Strength', g.math('MULTIPLY', vein, emit[1]))
    m.diffuse_color = tn; INFO[name] = dict(texture=src, base=bc or src, tint=tint if isinstance(tint, str) else [round(q, 3) for q in tint], emissive=emit); return m


def plain(name, col, rough=.6, metal=0, emit=None, trans=0, alpha=1, ior=1.45, var=.6, build=None, bump=.12, scale=14.0, night=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_fake_user = True; g = G(m.node_tree)
    out = g.node('ShaderNodeOutputMaterial'); bs = g.node('ShaderNodeBsdfPrincipled', Metallic=metal, IOR=ior, Transmission_Weight=trans, Alpha=alpha); g.l.new(bs.outputs[0], out.inputs[0])
    oi = g.node('ShaderNodeObjectInfo').outputs['Random']; pt = wearc(g).outputs[1]; n = g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=scale, Detail=6.0, Roughness=.65).outputs[0]
    g.set(bs, 'Roughness', g.math('MULTIPLY', rough, g.mixf(prop(g, 'd5_wet'), g.rng(n, .3, .7, .8, 1.2), .55)))
    g.set(bs, 'Base Color', g.node('ShaderNodeHueSaturation', Color=lin(col), Value=g.math('MULTIPLY', g.math('ADD', 1.0, g.math('MULTIPLY', g.math('SUBTRACT', pt, .5), var)), g.rng(n, .3, .7, .82, 1.12))).outputs[0])
    if bump: g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=bump, Distance=.02, Height=n).outputs[0])
    if emit: g.set(bs, 'Emission Color', lin(emit[0])); g.set(bs, 'Emission Strength', g.math('MULTIPLY', prop(g, 'd5_lamps'), emit[1]) if night else emit[1])
    if build: build(g, bs, out, oi, pt)
    m.diffuse_color = lin(col); INFO[name] = dict(color=col, roughness=rough, metallic=metal, emissive=emit, night=night, translucent=bool(trans) or alpha < 1); return m


import d5.core_tiles
BR = 'PlasterBroken'
# ---- walls
tex('Ashlar', 'Ashlar', (1.25, 1.2, 1.12), moss=.25); tex('AshlarWarm', 'AshlarWarm', 'f2e6d2', moss=.2); tex('AshlarDark', 'AshlarDark', (1.5, 1.42, 1.32), moss=.35)
tex('Rubble', 'Rubble', 'fff4e6', moss=.4); tex('Brick', 'Brick'); tex('BrickOchre', 'BrickOchre', 'e0cdb4'); tex('BrickSoot', 'BrickSoot', 'd8cfc8'); tex('BrickRed', 'BrickRed', 'f0dcd0')
tex('StoneBlock', 'StoneRough', (1.5, 1.52, 1.5), moss=.35, soft=True); tex('StoneBlockWarm', 'StoneRough', (2.2, 1.95, 1.6), moss=.25, soft=True); tex('StoneBlockDark', 'StoneRough', (1.05, 1.03, 1.02), moss=.45, soft=True)
tex('Plaster', 'Plaster', (1.35, 1.27, 1.1), layer=(BR, .37), moss=.15, soft=True); tex('PlasterOchre', 'PlasterOchre', (1.25, 1.1, .95), layer=(BR, .36), moss=.12, soft=True); tex('PlasterGrey', 'PlasterGrey', (1.12, 1.1, 1.05), layer=(BR, .38), moss=.2, soft=True)
tex('PlasterRose', 'PlasterRose', (1.05, .98, .9), layer=(BR, .38), moss=.12, soft=True); tex('PlasterSage', 'PlasterSage', (1.05, 1.06, .95), layer=(BR, .37), moss=.2, soft=True); tex('PlasterIn', 'Plaster', (1.35, 1.25, 1.08), grime=.5, soft=True)
tex('Trim', 'Trim', 'c9c6bd', grime=1.1, moss=.12, soft=True); tex('TrimDark', 'TrimDark', (1.6, 1.52, 1.42), moss=.3, soft=True); tex('CanalStone', 'CanalStone', (1.2, 1.15, 1.05), grime=.4)
# ---- ground and roofs
tex('Cobble', 'Cobble', (1.15, 1.12, 1.05), grime=.25, puddle=1.0, var=.7, nstr=1.2); tex('CobbleWarm', 'CobbleWarm', (1.2, 1.12, 1.0), grime=.25, puddle=1.0, var=.7, nstr=1.2); tex('Flagstone', 'Flagstone', (1.45, 1.38, 1.28), grime=.25, puddle=.9, var=.8); tex('Paver', 'Paver', (1.0, .97, .92), grime=.3, puddle=.9, moss=.3)
tex('Dirt', 'Dirt', (1.35, 1.3, 1.2), grime=0, puddle=1.0, soft=True)
tex('Slate', 'Slate', (.85, .88, .94), grime=.4, moss=.35); tex('StoneTile', 'StoneTile', (.95, .95, .95), grime=.4, moss=.35); tex('StoneTileRust', 'TileClay', (.8, .82, .8), grime=.5, moss=.35)
tex('SlateTile', 'StoneRough', (.85, .98, 1.18), grime=.3, moss=.5, var=1.5, soft=True, rough=-.12); tex('ClayTile', 'Clay', (.95, .82, .72), grime=.4, moss=.4, var=1.5, soft=True); tex('RoofSlab', 'StoneRough', (1.5, 1.48, 1.45), grime=.4, moss=.55, puddle=.9, soft=True) if False else tex('RoofSlab', 'TrimDark', (1.75, 1.7, 1.6), grime=.4, moss=.6, puddle=0, soft=True); tex('Moss', 'Moss', (.7, .8, .5), grime=0)
# ---- wood
tex('WoodPlank', 'Planks', (1.1, 1.05, 1.0)); tex('Fascia', 'Wood', (.42, .34, .27)); tex('WoodDark', 'Timber', (.62, .52, .43)); tex('WoodPale', 'Timber', (1.35, 1.2, 1.0)); tex('WoodFine', 'Wood', (1.2, 1.1, 1.0), rough=-.05)
for q in ('Green', 'Red', 'Blue', 'Cream', 'Black'): tex('WoodPainted_' + q, 'PaintPeel', (1.15, 1.15, 1.15), bc='Paint' + q, grime=.8, rough=-.12)
# ---- metal
tex('IronPlate', 'IronPlate', (1.1, 1.05, 1.0), grime=.6, porous=.4, rough=-.05); tex('Iron', 'Iron', (.5, .48, .46), grime=.4, porous=.3, rough=.18, metal=.85); tex('Rust', 'Rust', (.9, .85, .8), grime=.4, porous=.5); tex('Steel', 'Steel', (.8, .78, .75), grime=.6, porous=.2, rough=.1)
tex('Brass', 'Brass', (.8, 1.0, .66), grime=.9, porous=.2, rough=.12); tex('Copper', 'Copper', (1.35, 1.1, .95), grime=.7, porous=.2, rough=.08); tex('Verdigris', 'Verdigris', (.62, 1.05, .88), grime=.7, porous=.3, metal=.25); tex('IronRusty', 'IronRusty', (.6, .57, .54), grime=.4, porous=.3)
# ---- cloth, leather, bark
for n_, c_ in (('Fabric', (1.1, 1.0, .84)), ('Fabric_Red', (.42, .1, .07)), ('Fabric_Green', (.2, .25, .14)), ('Fabric_Ochre', (.7, .4, .12)), ('Fabric_Blue', (.16, .24, .32)), ('Curtain', (.95, .88, .75))): tex(n_, 'Fabric', c_, grime=.6 if n_ != 'Curtain' else .3)
tex('Hull_Canvas', 'Canvas', (1.15, 1.08, 1.0), grime=.5); tex('Leather', 'Leather', (1.2, 1.1, 1.0), grime=.4); tex('Bark', 'Bark', (1.0, .95, .85), grime=.2)
tex('Crystal', 'Crystal', 'b4b8bc', grime=0, var=.3, emit=('ff1408', .75))


def translucent(name, k):
    """thin cloth: light comes through from behind"""
    g = G(bpy.data.materials[name].node_tree, False); out = next(n for n in g.n if n.type == 'OUTPUT_MATERIAL'); bs = next(n for n in g.n if n.type == 'BSDF_PRINCIPLED'); col = bs.inputs['Base Color'].links[0].from_socket
    t = g.node('ShaderNodeBsdfTranslucent', Color=col); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, k); g.l.new(bs.outputs[0], mx.inputs[1]); g.l.new(t.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])


for n_ in ('Fabric', 'Fabric_Red', 'Fabric_Green', 'Fabric_Ochre', 'Fabric_Blue', 'Curtain'): translucent(n_, .3)


# ---- windows: old glass in front of a small modelled room; every lamp keeps its own hours
def lit(g, oi, pt): return g.math('LESS_THAN', g.math('FRACT', g.math('ADD', g.math('MULTIPLY', oi, 13.7), g.math('MULTIPLY', pt, 7.9))), prop(g, 'd5_windows'))


def oldglass(tint, base=.03, dirt=1.0):
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; p = g.node('ShaderNodeTexCoord').outputs['Object']; s = g.node('ShaderNodeSeparateXYZ', Vector=uv)
        nb = g.node('ShaderNodeBump', Strength=.13, Distance=.02, Height=g.node('ShaderNodeTexNoise', Vector=g.vmath('ADD', p, g.node('ShaderNodeCombineXYZ', X=g.math('MULTIPLY', pt, 40.0)).outputs[0]), Scale=3.2, Detail=2.0).outputs[0]).outputs[0]
        t = g.node('ShaderNodeBsdfTransparent', Color=lin(tint)); gl = g.node('ShaderNodeBsdfGlossy', Roughness=.03, Normal=nb); fr = g.math('ADD', g.math('MULTIPLY', g.node('ShaderNodeFresnel', IOR=1.5, Normal=nb).outputs[0], 1.6), base, clamp=True)
        a = g.node('ShaderNodeMixShader'); g.set(a, 0, fr); g.l.new(t.outputs[0], a.inputs[1]); g.l.new(gl.outputs[0], a.inputs[2])
        eu = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', s.outputs[0]), .5)); ev = g.math('ABSOLUTE', g.math('SUBTRACT', g.math('FRACT', s.outputs[1]), .5)); ed = g.rng(g.math('MAXIMUM', eu, ev), .34, .5)
        n = g.node('ShaderNodeTexNoise', Vector=p, Scale=6.0, Detail=7.0, Roughness=.7).outputs[0]; dd = g.math('MULTIPLY', g.math('ADD', g.math('MULTIPLY', ed, g.rng(n, .3, .6)), g.math('ADD', .05, g.math('MULTIPLY', g.rng(n, .52, .75), .2))), .55 * dirt)
        df = g.node('ShaderNodeBsdfDiffuse', Color=lin('8d8372')); m = g.node('ShaderNodeMixShader'); g.set(m, 0, dd); g.l.new(a.outputs[0], m.inputs[1]); g.l.new(df.outputs[0], m.inputs[2]); g.l.new(m.outputs[0], out.inputs[0])
    return f


def painted(on):
    """picture of a room, for panes with nothing modelled behind them"""
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]); u, v = uv.outputs[0], uv.outputs[1]; r = g.math('FRACT', g.math('ADD', g.math('MULTIPLY', oi, 13.7), g.math('MULTIPLY', pt, 7.9))); fu = g.math('FRACT', u)
        cw = g.rng(g.math('ABSOLUTE', g.math('SUBTRACT', fu, .5)), g.math('ADD', .3, g.math('MULTIPLY', r, .16)), g.math('ADD', .33, g.math('MULTIPLY', r, .16))); fold = g.math('ADD', .6, g.math('MULTIPLY', .4, g.math('SINE', g.math('MULTIPLY', u, 95.0))))
        dx = g.math('SUBTRACT', fu, g.math('ADD', .32, g.math('MULTIPLY', r, .36))); dy = g.math('MULTIPLY', g.math('SUBTRACT', v, .6), 1.35); glow = g.math('POWER', g.rng(g.math('SQRT', g.math('ADD', g.math('MULTIPLY', dx, dx), g.math('MULTIPLY', dy, dy))), .62, .02), 2.4)
        col = g.mix(cw, g.mix(glow, lin('3a1607'), lin('ffb04a')), g.mix(fold, lin('2c1307'), lin('a8541a'))); g.set(bs, 'Base Color', g.mix(cw, lin('0b0e10'), g.mix(fold, lin('2a2620'), lin('6e6352')))); g.set(bs, 'Roughness', .08)
        g.set(bs, 'Emission Color', col); g.set(bs, 'Emission Strength', g.math('MULTIPLY', g.math('ADD', .55, g.math('MULTIPLY', glow, 2.6)), prop(g, 'd5_lamps')) if on else 0.0)
    return f


def room(cloth):
    def f(g, bs, out, oi, pt):
        glow = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]).outputs[0]; r = g.math('FRACT', g.math('MULTIPLY', pt, 37.7)); on = lit(g, oi, pt); base = bs.inputs['Base Color'].links[0].from_socket if cloth else g.mix(r, lin('8d7a5e'), g.mix(g.math('FRACT', g.math('MULTIPLY', r, 5.3)), lin('6f4d3c'), lin('5f6a55')))
        warm = g.mix(g.math('FRACT', g.math('MULTIPLY', pt, 91.0)), lin('ff9a3c'), lin('ffc27a')); g.set(bs, 'Base Color', base); g.set(bs, 'Roughness', .9); g.set(bs, 'Emission Color', g.mix(1.0, base, warm, 'MULTIPLY')); g.set(bs, 'Emission Strength', g.math('MULTIPLY', on, .9 if cloth else g.math('MULTIPLY', g.math('POWER', glow, 2.0), 7.0)))
    return f


plain('Glass_Window', 'dfe8e4', .05, trans=1, build=oldglass('dfe6df')); plain('Glass_Lit', '171a1b', .1, emit=('ffb45c', 2.0), build=painted(True), bump=0); plain('Glass_Dark', '14181a', .1, build=painted(False), bump=0); plain('Room', '8d7a5e', .9, build=room(False), emit=('ffb45c', 1.0), night=True); INFO['Glass_Window']['translucent'] = True
_c = G(bpy.data.materials['Curtain'].node_tree, False); _b = next(n for n in _c.n if n.type == 'BSDF_PRINCIPLED'); room(True)(_c, _b, None, _c.node('ShaderNodeObjectInfo').outputs['Random'], wearc(_c).outputs[1])


def thin(col, amt):
    def f(g, bs, out, oi, pt):
        t = g.node('ShaderNodeBsdfTransparent', Color=lin(col)); gl = g.node('ShaderNodeBsdfGlossy', Roughness=.05); fr = g.math('ADD', g.math('MULTIPLY', g.node('ShaderNodeFresnel', IOR=1.45).outputs[0], .9), amt)
        mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, fr); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(gl.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])
    return f


plain('Glass_Clear', 'dfe8e4', .05, trans=1, build=oldglass('e6eee9', .02, .35)); plain('Glass_Pipe', 'cfe0dc', .05, trans=1, build=thin('cfe3df', .06))


def water(g, bs, out, oi, pt):
    p = g.node('ShaderNodeNewGeometry').outputs['Position']; t_ = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeCombineXYZ', X=prop(g, 'd5_time')).outputs[0]).outputs[0]; q = g.vmath('ADD', p, g.node('ShaderNodeCombineXYZ', X=g.math('MULTIPLY', t_, 90.0), Z=g.math('MULTIPLY', t_, 25.0)).outputs[0])
    a = g.node('ShaderNodeTexNoise', Vector=g.vmath('MULTIPLY', q, (1, 1.8, 1)), Scale=1.3, Detail=6.0, Distortion=.5).outputs[0]; rain = g.node('ShaderNodeTexNoise', Vector=g.vmath('MULTIPLY', q, (1, 1, 6)), Scale=22.0, Detail=2.0).outputs[0]
    g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.3, Distance=.1, Height=g.math('ADD', a, g.math('MULTIPLY', rain, g.math('MULTIPLY', prop(g, 'd5_wet'), .25)))).outputs[0]); g.set(bs, 'Roughness', .03)
    t = g.node('ShaderNodeBsdfTransparent', Color=lin('6f8f80')); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, g.math('ADD', .6, g.math('MULTIPLY', g.node('ShaderNodeFresnel', IOR=1.33).outputs[0], .4))); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(bs.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])


def pipewater(g, bs, out, oi, pt):
    p = g.node('ShaderNodeNewGeometry').outputs['Position']; n = g.node('ShaderNodeTexNoise', Vector=g.vmath('MULTIPLY', p, (1, 1, .35)), Scale=9.0, Detail=5.0, Roughness=.7).outputs[0]
    g.set(bs, 'Base Color', g.mix(g.rng(n, .45, .7), lin('9fb0ae'), lin('f2f6f5'))); g.set(bs, 'Alpha', g.math('ADD', .16, g.math('MULTIPLY', g.rng(n, .45, .7), .5))); g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.4, Distance=.05, Height=n).outputs[0])


plain('Water', '2c4239', .04, alpha=1, build=water, ior=1.33); INFO['Water']['translucent'] = True
plain('PipeWater', 'b4c4c2', .04, var=.1, emit=('9fb4b4', .01), alpha=1, build=pipewater)
def coals(g, bs, out, oi, pt):
    o = g.node('ShaderNodeTexCoord').outputs['Object']; v = g.node('ShaderNodeTexVoronoi', {'feature': 'DISTANCE_TO_EDGE'}, Vector=o, Scale=16.0).outputs['Distance']; n = g.node('ShaderNodeTexNoise', Vector=o, Scale=7.0, Detail=4.0).outputs[0]
    hot = g.math('MULTIPLY', g.rng(v, .22, .0), g.rng(n, .35, .62)); g.set(bs, 'Base Color', lin('1a1210')); g.set(bs, 'Emission Color', g.mix(hot, lin('c81e02'), lin('ff8a24'))); g.set(bs, 'Emission Strength', g.math('ADD', .04, g.math('MULTIPLY', hot, 3.2))); g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.8, Distance=.03, Height=v).outputs[0])


plain('Flame', 'ff9a3c', .5, emit=('ff8a2a', 14)); plain('LampGlow', 'e8d3a8', .3, emit=('ffb050', 14), night=True); plain('CrystalAura', '8a1a12', .4, emit=('ff1408', 1.4)); plain('Ember', '4a1606', .9, emit=('ff3c02', .9), build=coals)
plain('SignGold', 'b98a3c', .38, .85, bump=.25); plain('SignCream', 'cfc3a2', .75, bump=.25); plain('SignRed', '6f261c', .65, bump=.25); plain('Black', '1b1a19', .6); plain('Soot', '14110f', .95)
plain('Paper', 'd6c8a2', .9); plain('Wax', 'efe0bd', .5); plain('Terracotta', '95563a', .88, bump=.3); plain('Ceramic', 'bfb5a1', .35); plain('CeramicBlue', '4b687c', .3); plain('Bread', 'a5692f', .9, bump=.5, scale=30)
plain('Soil', '33251a', 1, bump=.8, scale=30); plain('Leaf_Green', '4a5e2c', .55, var=1.1); plain('Leaf_Rust', '87501f', .6, var=1.1); plain('Leaf_Plum', '4f3440', .6, var=1.1); plain('Petal_Red', '9c2a20', .6); plain('Petal_Cream', 'e2d3a6', .6)
plain('Fish_Orange', 'e8702a', .35); plain('Fish_White', 'efeae0', .35); plain('Fish_Blue', '2f5f9a', .35); plain('Bottle_Green', '3f6b46', .1, var=1.2, bump=0); plain('Bottle_Amber', '8a4a18', .1, var=1.2, bump=0); plain('Bottle_Blue', '35566f', .1, var=1.2, bump=0)
tex('Linen', 'Fabric', (1.35, 1.3, 1.16), grime=.35); translucent('Linen', .3); plain('PaintFaded', 'cdbf9c', .9, var=.2, alpha=.5, build=lambda g, bs, out, oi, pt: g.set(bs, 'Alpha', g.rng(g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=3.2, Detail=9.0, Roughness=.72).outputs[0], .42, .62, .06, .8))); plain('Paper_Lantern', 'e6d3a4', .85, var=.3, emit=('ffa548', .75), night=True); plain('Paper_LanternRed', 'a8402c', .85, var=.3, emit=('ff3210', .5), night=True); plain('Rope', '8a6e48', .95, bump=.6, scale=60); plain('Straw', 'b3924f', .95, bump=.6, scale=50); plain('Fruit_Red', '9a2c1c', .4, var=1.2); plain('Fruit_Green', '6f8033', .5, var=1.0); plain('Fruit_Orange', 'c06f20', .5, var=.8); plain('Smoke', '8f8778', 1)


# ---- real leaves: scanned leaf pictures on leaf-shaped polygons, light shines through them
def leafmat(name, src, tint, back=.4):
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; c = g.node('ShaderNodeTexImage', {'image': img(f'T_{src}_BCA.png')}, Vector=uv).outputs[0]; n = g.node('ShaderNodeTexImage', {'image': img(f'T_{src}_N.jpg', True)}, Vector=uv).outputs[0]
        c = g.mix(1.0, c, hx(tint), 'MULTIPLY'); c = g.node('ShaderNodeHueSaturation', Color=c, Hue=g.math('ADD', .485, g.math('MULTIPLY', g.math('FRACT', g.math('MULTIPLY', pt, 9.7)), .03)), Value=g.math('ADD', .65, g.math('MULTIPLY', pt, .7))).outputs[0]; g.set(bs, 'Base Color', c); g.set(bs, 'Roughness', g.mixf(prop(g, 'd5_wet'), .5, .22))
        g.set(bs, 'Normal', g.node('ShaderNodeNormalMap', {'uv_map': 'UVMap'}, Color=n).outputs[0]); t = g.node('ShaderNodeBsdfTranslucent', Color=c); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, back); g.l.new(bs.outputs[0], mx.inputs[1]); g.l.new(t.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])
    m = plain(name, '55702f', .5, build=f, bump=0); INFO[name].update(texture=src, tint=[round(q, 3) for q in tint], leaf=True); return m


leafmat('LeafIvy', 'LeafIvy', (.62, .7, .45), .25); leafmat('LeafBeech', 'LeafBeech', (.62, .66, .5)); leafmat('LeafAutumn', 'LeafAutumn', (.75, .7, .62), .35); leafmat('Grass', 'Grass', (.65, .7, .45), .3)


# ---- scanned water, soot and rust streaks laid over walls
def stain(name, src, tint, a, rough=.85):
    def f(g, bs, out, oi, pt):
        uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; q = g.node('ShaderNodeTexImage', {'image': img(f'T_{src}_BCA.png')}, Vector=uv); q.extension = 'EXTEND' if src == 'StainRust' else 'REPEAT'; g.set(bs, 'Base Color', g.mix(1.0, q.outputs[0], hx(tint), 'MULTIPLY'))
        g.set(bs, 'Alpha', g.math('MULTIPLY', q.outputs[1], g.math('MULTIPLY', a, g.math('ADD', .45, g.math('MULTIPLY', pt, .75))), clamp=True)); g.set(bs, 'Roughness', rough); g.set(bs, 'Specular IOR Level', .2)
    plain(name, '3c362c', rough, alpha=.5, build=f, bump=0); INFO[name].update(texture=src, tint=[round(q, 3) for q in tint], decal=True)


stain('Stain_Drip', 'StainDrip', (.45, .42, .36), .85); stain('Stain_Dark', 'StainDark', (.38, .34, .3), .85); stain('Stain_Rust', 'StainRust', (.6, .36, .22), .8); stain('Stain_Foot', 'StainFoot', (.6, .55, .48), .9); stain('Stain_Moss', 'StainMoss', (.8, .85, .5), 1.0)


def facade(g, bs, out, oi, pt):
    uv = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]); u, v = g.math('DIVIDE', uv.outputs[0], 2.7), g.math('DIVIDE', uv.outputs[1], 4.1); fu, fv = g.math('FRACT', u), g.math('FRACT', v)
    b_ = lambda x, a, c: g.math('MULTIPLY', g.math('GREATER_THAN', x, a), g.math('LESS_THAN', x, c)); wall = g.math('LESS_THAN', g.math('ABSOLUTE', g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]), .3)
    r = g.node('ShaderNodeTexWhiteNoise', {'noise_dimensions': '2D'}, Vector=g.node('ShaderNodeCombineXYZ', X=g.math('ADD', g.math('FLOOR', u), g.math('MULTIPLY', pt, 90.0)), Y=g.math('FLOOR', v)).outputs[0]).outputs[0]
    win = g.math('MULTIPLY', g.math('MULTIPLY', b_(fu, .33, .67), b_(fv, .25, .74)), g.math('MULTIPLY', wall, g.math('GREATER_THAN', r, .28))); band = g.math('MULTIPLY', b_(fv, .92, 1.0), wall)
    n = g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=.22, Detail=7.0, Roughness=.7).outputs[0]
    st = g.mix(g.rng(n, .3, .7), lin('6d6457'), lin('a59880')); st = g.mix(g.math('MULTIPLY', pt, .45), st, lin('7c5a45')); st = g.mix(g.math('MULTIPLY', band, .5), st, lin('c2b7a0')); on = g.math('MULTIPLY', win, g.math('GREATER_THAN', r, g.math('SUBTRACT', 1.0, g.math('MULTIPLY', prop(g, 'd5_windows'), .8))))
    g.set(bs, 'Base Color', g.mix(win, st, lin('1b1d20'))); g.set(bs, 'Emission Color', lin('ffb45c')); g.set(bs, 'Emission Strength', g.math('MULTIPLY', on, 1.6)); g.set(bs, 'Roughness', g.mixf(win, .95, .15))


plain('BackdropHaze', '8f8573', 1, var=.4, build=facade); plain('BackdropRoof', '4a5058', .9, var=.5)


def smoke(m):
    g = G(m.node_tree); out = g.node('ShaderNodeOutputMaterial'); tc = g.node('ShaderNodeTexCoord').outputs['Object']; sp = g.node('ShaderNodeSeparateXYZ', Vector=g.node('ShaderNodeTexCoord').outputs['Generated'])
    n = g.node('ShaderNodeTexNoise', Vector=g.vmath('ADD', tc, g.node('ShaderNodeCombineXYZ', Z=g.math('MULTIPLY', prop(g, 'd5_time'), -60.0)).outputs[0]), Scale=.55, Detail=3.0, Roughness=.5, Distortion=.4).outputs[0]
    lw = g.node('ShaderNodeLayerWeight', Blend=.35).outputs[1]; a = g.math('MULTIPLY', g.math('MULTIPLY', g.rng(n, .3, .75), g.math('POWER', g.rng(lw, .95, .1), 1.6)), g.math('MULTIPLY', g.rng(sp.outputs[2], 1.0, .35), .5))
    d = g.node('ShaderNodeBsdfDiffuse', Color=lin('b8ab95')); tr = g.node('ShaderNodeBsdfTranslucent', Color=lin('b8ab95')); ad = g.node('ShaderNodeMixShader'); g.set(ad, 0, .5); g.l.new(d.outputs[0], ad.inputs[1]); g.l.new(tr.outputs[0], ad.inputs[2])
    t = g.node('ShaderNodeBsdfTransparent'); mx = g.node('ShaderNodeMixShader'); g.set(mx, 0, a); g.l.new(t.outputs[0], mx.inputs[1]); g.l.new(ad.outputs[0], mx.inputs[2]); g.l.new(mx.outputs[0], out.inputs[0])


smoke(bpy.data.materials['Smoke']); INFO['Smoke']['translucent'] = True


def decal(col, a, rough=.9, soft=.5, sc=4.0, scan=None):
    def f(g, bs, out, oi, pt):
        if scan:                                                             # living growth: a scanned surface that breaks up into islands toward the rim
            o = g.node('ShaderNodeTexCoord').outputs['Object']; uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; c = g.vmath('LENGTH', g.vmath('SUBTRACT', uv, (.5, .5, 0))); no = lambda s, dt: g.node('ShaderNodeTexNoise', Vector=o, Scale=s, Detail=dt, Roughness=.68).outputs[0]
            q = g.node('ShaderNodeTexImage', {'image': img(f'T_{scan}_BC.jpg')}, Vector=o); q.projection = 'BOX'; q.projection_blend = .2; h = g.node('ShaderNodeTexImage', {'image': img(f'T_{scan}_H.jpg', True)}, Vector=o); h.projection = 'BOX'; h.projection_blend = .2
            e = g.math('ADD', g.math('SUBTRACT', 1.0, g.math('MULTIPLY', c, 2.1)), g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', no(2.6, 3.0), .5), 3.2), g.math('ADD', g.math('MULTIPLY', g.math('SUBTRACT', no(17.0, 6.0), .5), 1.6), g.math('MULTIPLY', g.math('SUBTRACT', h.outputs[0], .5), .8))))
            rim = g.rng(c, .5, .4); g.set(bs, 'Alpha', g.math('MULTIPLY', g.math('MULTIPLY', g.rng(e, .32, .5), rim), a)); g.set(bs, 'Base Color', g.mix(1.0, q.outputs[0], hx(col), 'MULTIPLY')); g.set(bs, 'Roughness', rough); g.set(bs, 'Normal', g.node('ShaderNodeBump', Strength=.6, Distance=.02, Height=h.outputs[0]).outputs[0]); return
        uv = g.node('ShaderNodeUVMap', {'uv_map': 'UVMap'}).outputs[0]; c = g.vmath('LENGTH', g.vmath('SUBTRACT', uv, (.5, .5, 0))); n = g.node('ShaderNodeTexNoise', Vector=g.node('ShaderNodeTexCoord').outputs['Object'], Scale=sc, Detail=8.0, Roughness=.7).outputs[0]
        e = g.math('ADD', g.math('MULTIPLY', c, 2.0), g.math('MULTIPLY', g.math('SUBTRACT', n, .5), 1.7)); g.set(bs, 'Alpha', g.math('MULTIPLY', g.rng(e, .95, .95 - soft), a)); g.set(bs, 'Base Color', g.mix(n, lin(col), g.mix(.5, lin(col), (0, 0, 0, 1)))); g.set(bs, 'Roughness', rough)
    return f


for n_, c_, a_, r_, s_, k_ in (('Decal_Damp', '3a3228', .55, .5, .7, 3.0), ('Decal_Rust', '5e3018', .7, .9, .7, 5.0), ('Decal_Soot', '14110f', .75, .95, .8, 2.5), ('Decal_Moss', '4c5428', .9, 1, .35, 9.0), ('Decal_Mud', '4a3a2a', .7, .8, .55, 5.0), ('Decal_Residue', '7c1a14', .8, .3, .35, 8.0), ('Decal_Ink', '101820', .95, .25, .1, 5.0), ('Puddle', '23261f', .92, .02, .12, 1.6)): plain(n_, c_, r_, alpha=a_, build=decal((.8, .85, .55) if n_ == 'Decal_Moss' else c_, a_, r_, s_, k_, 'Moss' if n_ == 'Decal_Moss' else None), bump=0)
plain('Chalk', 'dcd6c6', 1, var=.2); plain('Chalk_Pink', 'c98f82', 1, var=.2); plain('Chalk_Blue', '94a9b8', 1, var=.2)
bpy.ops.wm.save_as_mainfile(filepath=MATLIB, compress=True, relative_remap=False)
for i in bpy.data.images: print(i.filepath) if not i.filepath.startswith('//') else None
json.dump(INFO, open(f'{ROOT}/Data/materials.json', 'w'), indent=1); print('materials', len(INFO))
