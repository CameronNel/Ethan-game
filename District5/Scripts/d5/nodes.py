"""Tiny helper for writing shader graphs compactly."""
import bpy


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


class G:
    def __init__(s, tree, clear=True):
        s.t = tree; s.n = tree.nodes; s.l = tree.links
        if clear:
            s.n.clear()

    def node(s, typ, props=None, **ins):
        k = s.n.new(typ)
        for a, b in (props or {}).items():
            setattr(k, a, b)
        for a, b in ins.items():
            s.set(k, a.replace('_', ' '), b)
        return k

    def set(s, k, name, val):
        i = k.inputs[name] if isinstance(name, (str, int)) else name
        if isinstance(val, bpy.types.NodeSocket):
            s.l.new(val, i)
        elif val is not None:
            if hasattr(i, 'default_value'):
                try:
                    i.default_value = val
                except TypeError:
                    i.default_value = tuple(val)[:len(i.default_value)]

    def math(s, op, a, b=0.0, c=0.0, clamp=False):
        k = s.n.new('ShaderNodeMath'); k.operation = op; k.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if i < len(k.inputs):
                s.set(k, i, v)
        return k.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        k = s.n.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = mode
        k.clamp_factor = True
        s.set(k, k.inputs[0], f); s.set(k, k.inputs[6], a); s.set(k, k.inputs[7], b)
        return k.outputs[2]

    def mixf(s, f, a, b):
        k = s.n.new('ShaderNodeMix'); k.data_type = 'FLOAT'
        s.set(k, k.inputs[0], f); s.set(k, k.inputs[2], a); s.set(k, k.inputs[3], b)
        return k.outputs[0]

    def ramp(s, f, stops, interp='LINEAR'):
        k = s.n.new('ShaderNodeValToRGB'); r = k.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops):
            r.elements.new(0.5)
        for e, (p, c) in zip(r.elements, stops):
            e.position = p
            e.color = lin(c) if isinstance(c, str) else ((c, c, c, 1) if isinstance(c, (int, float)) else c)
        s.set(k, 0, f)
        return k.outputs[0]

    def rng(s, v, a, b, c=0.0, d=1.0):
        k = s.n.new('ShaderNodeMapRange'); k.interpolation_type = 'SMOOTHSTEP'
        s.set(k, 0, v); s.set(k, 1, a); s.set(k, 2, b); s.set(k, 3, c); s.set(k, 4, d)
        return k.outputs[0]

    def vmath(s, op, a, b=None):
        k = s.n.new('ShaderNodeVectorMath'); k.operation = op
        s.set(k, 0, a)
        if b is not None:
            s.set(k, 1, b)
        return k.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH') else k.outputs[0]
