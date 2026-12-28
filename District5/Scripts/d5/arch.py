"""Architectural parts and the building generator. Facade space: x along wall, -y outside, z up."""
from .core import *
from . import core_tiles

RISE = {'rect': 0, 'seg': .13, 'round': .5, 'circ': .5}


class Op:
    """Wall opening: x centre, z sill, w, h to apex."""
    def __init__(s, x, z, w, h, kind='rect', **k):
        s.x, s.z, s.w, s.h, s.kind = x, z, w, h, kind; s.k = k
        x0, x1 = x - w / 2, x + w / 2; n = {'rect': 1, 'seg': 6, 'round': 10, 'circ': 10}[kind]
        r = RISE[kind] * w; s.zs = z + h - r
        if kind == 'rect':
            s.top = [(x0, z + h), (x1, z + h)]
        elif kind == 'seg':
            rad = (r * r + w * w / 4) / (2 * r); a = math.asin(w / 2 / rad)
            s.top = [(x + rad * math.sin(q), z + h - rad + rad * math.cos(q)) for q in np.linspace(-a, a, n + 1)]
        else:
            s.top = [(x - w / 2 * math.cos(q), s.zs + w / 2 * math.sin(q)) for q in np.linspace(0, PI, n + 1)]
        s.bot = [(x0, z), (x1, z)] if kind != 'circ' else [(x - w / 2 * math.cos(q), s.zs - w / 2 * math.sin(q)) for q in np.linspace(0, PI, n + 1)]

    def ztop(s, x):
        for (a, za), (b, zb) in zip(s.top, s.top[1:]):
            if a - 1e-6 <= x <= b + 1e-6:
                return za + (zb - za) * (x - a) / max(b - a, 1e-6)
        return s.top[0][1]

    def loop(s):
        """CCW outline seen from outside."""
        o = list(s.bot) + s.top[::-1]
        return [p for i, p in enumerate(o) if math.dist(p, o[i - 1]) > 1e-4]


def wall(b, L, z0, z1, ops, mat, th=.24, rmat=None, x0=0.0):
    ops = sorted(ops, key=lambda o: o.x); x = x0
    q = lambda xa, za, xb, zb, zc, zd: b.quad((xa, 0, za), (xb, 0, zb), (xb, 0, zc), (xa, 0, zd), mat, tint=.5)
    for o in ops:
        a, c = o.x - o.w / 2, o.x + o.w / 2
        if a - x > 1e-4: q(x, z0, a, z0, z1, z1)
        for (xa, za), (xb, zb) in zip(o.bot, o.bot[1:]):
            if max(za, zb) - z0 > 1e-4: q(xa, z0, xb, z0, zb, za)
        for (xa, za), (xb, zb) in zip(o.top, o.top[1:]):
            if z1 - min(za, zb) > 1e-4: q(xa, za, xb, zb, z1, z1)
        lp = o.loop()
        for i, p in enumerate(lp):
            r = lp[(i + 1) % len(lp)]
            b.quad((p[0], 0, p[1]), (r[0], 0, r[1]), (r[0], th, r[1]), (p[0], th, p[1]), rmat or mat, tint=.4)
        if th > .25 and len(o.top) > 2:                       # arched head: close the corners on the room side too
            zt = max(p[1] for p in o.top) + .06
            for (xa, za), (xb, zb) in zip(o.top, o.top[1:]): b.quad((xb, th, zb), (xa, th, za), (xa, th, zt), (xb, th, zt), mat, tint=.5)
        x = c
    if L - x > 1e-4: q(x, z0, L, z0, z1, z1)


def wall_in(b, L, z0, z1, ops, mat, off):
    """Inside face of a wall: same openings, seen from the room side."""
    x = 0; q = lambda xa, za, xb, zb: b.quad((xb, off, za), (xa, off, za), (xa, off, zb), (xb, off, zb), mat) if xb - xa > 1e-3 and zb - za > 1e-3 else None
    for o in sorted(ops, key=lambda o: o.x):
        a, c = o.x - o.w / 2, o.x + o.w / 2; q(x, z0, a, z1); q(a, z0, c, o.z); q(a, o.z + o.h, c, z1); x = c
    q(x, z0, L, z1)


def trim_path(b, pts, tw, proj, mat, y=0.0, closed=False, side=1):
    """Raised band beside a 2D path; the band sits on the left of travel."""
    if tw < 0: tw, side = -tw, -side
    n = len(pts); P = [Vector(p) for p in pts]; off = []
    for i in range(n):
        a = P[i - 1] if (i or closed) else P[0] - (P[1] - P[0]); c = P[(i + 1) % n] if (i < n - 1 or closed) else P[-1] + (P[-1] - P[-2])
        d0 = (P[i] - a).normalized(); d1 = (c - P[i]).normalized()
        n0 = Vector((-d0.y, d0.x)) * side; n1 = Vector((-d1.y, d1.x)) * side; m = n0 + n1; m = m / max(.3, m.dot(n0)); off.append(m * tw)
    v = []
    for p, o in zip(P, off):
        q = p + o; v += [(p.x, y, p.y), (p.x, y - proj, p.y), (q.x, y - proj, q.y), (q.x, y, q.y)]
    f = []
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        for k in range(3):
            q = (i * 4 + k, i * 4 + k + 1, j * 4 + k + 1, j * 4 + k); f.append(q[::-1] if side > 0 else q)
    if not closed:
        f += [(0, 1, 2, 3)[::-1] if side < 0 else (0, 1, 2, 3), tuple(4 * (n - 1) + k for k in ((0, 1, 2, 3) if side < 0 else (3, 2, 1, 0)))]
    b.add(v, f, mat)


# ------------------------------------------------------------------ windows
WIN = [
    dict(n='Sash', kind='rect', nx=2, nz=3, sur='flat'), dict(n='SashArch', kind='seg', nx=2, nz=3, sur='key'),
    dict(n='RoundFan', kind='round', nx=2, nz=3, sur='key', fan=1), dict(n='CasementShutter', kind='rect', nx=2, nz=4, sur='flat', shut=1),
    dict(n='Attic', kind='rect', nx=2, nz=2, sur='wood'), dict(n='Industrial', kind='seg', nx=5, nz=5, sur='none', frame='Iron'),
    dict(n='Oculus', kind='circ', nx=0, nz=0, sur='ringstone', spokes=8, frame='Brass'), dict(n='Lancets', kind='round', nx=2, nz=4, sur='key', col=1),
    dict(n='Leaded', kind='rect', nx=4, nz=5, sur='wood'), dict(n='Hooded', kind='rect', nx=2, nz=3, sur='hood'),
    dict(n='Lattice', kind='rect', nx=6, nz=7, sur='wood', frame='WoodDark'), dict(n='Barred', kind='seg', nx=2, nz=2, sur='flat', bars=1)]
WI = {w['n']: i for i, w in enumerate(WIN)}


def window(b, o, style, lit=False, frame='WoodPale', trim='Trim', th=.24, clear=False):
    if th <= .1:                                          # mounted on a solid face: bring the glass in front of it
        with b.at(T(0, -(th * .72 + .05), 0)): return _window(b, o, style, lit, frame, trim, th, clear)
    return _window(b, o, style, lit, frame, trim, th, clear)


def _window(b, o, style, lit, frame, trim, th, clear):
    w = WIN[WI[style]] if isinstance(style, str) else WIN[style]
    fm = w.get('frame', frame); y = th * .72; fw = .055
    glass = 'Glass_Clear' if clear else ('Glass_Lit' if lit else 'Glass_Dark')
    lp = o.loop(); x0, x1 = o.x - o.w / 2, o.x + o.w / 2; H = o.z + o.h
    b.add([(p[0], y + .03, p[1]) for p in lp], [tuple(range(len(lp)))], glass, uvs=[[((p[0] - x0) / o.w, (p[1] - o.z) / o.h) for p in lp]])
    trim_path(b, lp, fw, .06, fm, y + .04, closed=True)
    m = .032 if w['nx'] < 5 else .02
    for i in range(1, w['nx']):
        x = x0 + o.w * i / w['nx']; mm = m * (1.7 if i * 2 == w['nx'] else 1)
        b.box((x, y + .005, (o.z + o.ztop(x)) / 2), (mm, .045, o.ztop(x) - o.z), fm)
    lim = o.zs if o.kind != 'rect' else H
    for i in range(1, w['nz'] + (o.kind != 'rect')):
        z = o.z + (lim - o.z) * i / w['nz']
        b.box((o.x, y + .005, z), (o.w - .04, .04, m * (1.6 if i == w['nz'] else 1)), fm)
    if w.get('fan'):
        for a in (45, 90, 135):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); b.bar((o.x, y, o.zs), (o.x + c * o.w * .48, y, o.zs + s * o.w * .48), .03, .03, fm, up=(0, 1, 0))
    if w.get('spokes'):
        zc = o.zs
        for i in range(w['spokes']):
            a = 2 * PI * i / w['spokes']; b.bar((o.x, y, zc), (o.x + math.cos(a) * o.w / 2, y, zc + math.sin(a) * o.w / 2), .035, .04, fm, up=(0, 1, 0))
        with b.at(T(o.x, y - .02, zc), R(90, 'X')):
            b.cyl((0, 0, -.05), (0, 0, .05), o.w * .11, fm, 12)
    if w.get('col'):
        b.cyl((o.x, .06, o.z), (o.x, .06, o.zs), .045, trim, 8); b.box((o.x, .06, o.zs), (.16, .14, .1), trim)
    if w.get('bars'):
        for i in range(1, 6):
            x = x0 + o.w * i / 6; b.cyl((x, .03, o.z), (x, .03, o.ztop(x)), .012, 'Iron', 5, cap=False)
        for q in (.25, .75): b.box((o.x, .03, o.z + o.h * q), (o.w, .02, .035), 'Iron')
    # sill
    if o.kind != 'circ':
        b.box((o.x, -.02, o.z - .055), (o.w + .3, .24, .11), trim, .015)
    sur = w['sur']; jamb = [(x0, o.z)] + o.top + [(x1, o.z)]
    if sur == 'flat': trim_path(b, jamb, .13, .045, trim)
    elif sur == 'wood': trim_path(b, jamb, .1, .05, 'WoodDark')
    elif sur == 'ringstone': trim_path(b, lp[::-1], .17, .07, trim, closed=True)
    elif sur == 'hood':
        trim_path(b, jamb, .12, .045, trim); b.box((o.x, -.1, H + .19), (o.w + .5, .22, .09), trim, .02); b.box((o.x, -.05, H + .1), (o.w + .3, .12, .1), trim)
        for q in (-1, 1): b.box((o.x + q * (o.w / 2 + .12), -.07, H + .02), (.1, .14, .2), trim, .02)
    elif sur == 'key':
        trim_path(b, [(x0, o.zs)] + o.top[1:-1] + [(x1, o.zs)], .2, .05, trim); b.box((o.x, -.05, H + .1), (.17, .12, .32), trim, .02)
        for q in (x0, x1): b.box((q + (.1 if q == x1 else -.1), -.035, o.zs), (.24, .09, .1), trim, .015)
    if w.get('shut'):
        sm = o.k.get('shutter', 'WoodPainted_Green')
        for q in (-1, 1):
            sw = o.w * .48; cx = o.x + q * (o.w / 2 + .15 + sw / 2)
            b.box((cx, -.045, o.z + o.h / 2), (sw, .035, o.h), sm)
            for k in (.12, .5, .88): b.box((cx, -.075, o.z + o.h * k), (sw, .03, .09), sm)
            for k in (-1, 1): b.box((cx + k * (sw / 2 - .03), -.075, o.z + o.h / 2), (.06, .028, o.h), sm)
            for k in range(7): b.box((cx, -.07, o.z + o.h * (.18 + .1 * k)), (sw - .1, .02, .035), sm)


# ------------------------------------------------------------------ doors
DOORS = ['Panel', 'Plank', 'Studded', 'GlazedShop', 'Arched', 'IronPlate', 'Double', 'Lattice', 'Hatch', 'Crystal']


def door_leaf(b, w, h, style, mat='WoodPainted_Green'):
    """Leaf with hinge at x=0, bottom z=0, outer face -y."""
    c = w / 2
    if style in ('Panel', 'GlazedShop', 'Crystal', 'Double'):
        b.box((c, 0, h / 2), (w, .05, h), mat, .006, grain=(0, 0, 1))
        rows = [(.08, .4), (.48, .92)] if style != 'Double' else [(.07, .3), (.36, .62), (.68, .93)]
        for i, (a, e) in enumerate(rows):
            for sx in (-1, 1):
                if style == 'GlazedShop' and i == 1:
                    continue
                cx, cz, pw, ph = c + sx * w * .22, h * (a + e) / 2, w * .32, h * (e - a)
                for q in (-1, 1): b.box((cx, q * .028, cz), (pw, .02, ph), mat, .009); b.box((cx, q * .04, cz), (pw * .72, .014, ph * .8), mat, .006)
        if style == 'GlazedShop':
            for q in (-1, 1):
                with b.at(S(1, -q, 1)): trim_path(b, [(w * .13, h * .48), (w * .13, h * .92), (w * .87, h * .92), (w * .87, h * .48)], .04, .02, 'Brass', -.025, closed=True)
            for q in (-1, 1): b.quad(*[(x, q * .027, z) for x, z in ((w * .13, h * .48), (w * .87, h * .48), (w * .87, h * .92), (w * .13, h * .92))][::-q], 'Glass_Lit', uvs=[[(0, 0), (1, 0), (1, 1), (0, 1)][::-q]])
        if style == 'Crystal':
            b.sphere((c, -.05, h * .7), .07, 'Crystal', 6, 4)
    elif style in ('Plank', 'Studded', 'Arched', 'Hatch', 'Lattice'):
        n = max(4, round(w / .16))
        for i in range(n): b.box((w * (i + .5) / n, 0, h / 2), (w / n - .006, .045, h), mat, .005, grain=(0, 0, 1))
        for z in (.14, .5, .86):
            for q in (-1, 1): b.box((c, q * .032, h * z), (w * .94, .025, .11 if style != 'Studded' else .06), 'WoodDark' if style != 'Studded' else 'Iron', .004)
        if style == 'Studded':
            for z in np.linspace(.08, .92, 7): b.rivets((.05, -.024, h * z), (w - .05, -.024, h * z), 5, .018, 'Iron', (0, -1, 0))
    else:
        b.box((c, 0, h / 2), (w, .05, h), 'IronPlate', .006)
        for q in (-1, 1):
            b.box((c, q * .03, h * .5), (w, .02, .1), 'Iron')
            for z in (.03, .47, .53, .97): b.rivets((.04, q * .028, h * z), (w - .04, q * .028, h * z), 7, .013, 'Iron', (0, q, 0))
    for q in (-1, 1): b.sphere((w - .09, q * .065, h * .47), .034, 'Brass', 8, 5); b.box((w - .09, q * .03, h * .47), (.06, .02, .18), 'Brass', .004)
    for z in (.15, .85): b.cyl((0, -.02, h * z - .07), (0, -.02, h * z + .07), .016, 'Iron', 6)


def doorway(b, o, style='Panel', mat='WoodPainted_Green', trim='Trim', th=.24, leaf=True, hood=True, steps=1):
    x0, x1 = o.x - o.w / 2, o.x + o.w / 2; H = o.z + o.h
    trim_path(b, [(x0, o.z)] + o.top + [(x1, o.z)], .17, .07, trim)
    if o.kind == 'round': b.box((o.x, -.06, H + .12), (.2, .15, .38), trim, .02)
    dh = o.zs - o.z if o.kind != 'rect' else o.h * .82
    if o.kind != 'rect' or o.h > 2.4:
        b.box((o.x, th * .7, o.z + dh + .04), (o.w, .1, .08), 'WoodPale')
        pts = [(x0, o.z + dh + .08)] + [(x1, o.z + dh + .08)] + [(p[0], p[1]) for p in o.top[::-1]]
        b.add([(p[0], th * .75, p[1]) for p in pts], [tuple(range(len(pts)))], 'Glass_Lit', uvs=[[((p[0] - x0) / o.w, .4) for p in pts]])
        for i in range(1, 4):
            x = x0 + o.w * i / 4; b.box((x, th * .7, (o.z + dh + o.ztop(x)) / 2), (.025, .04, o.ztop(x) - o.z - dh), 'WoodPale')
    else:
        dh = o.h
    if leaf:
        if style == 'Double':
            with b.at(T(x0 + .01, th * .7, o.z)): door_leaf(b, o.w / 2 - .015, dh, style, mat)
            with b.at(T(x1 - .01, th * .7, o.z), S(-1, 1, 1)): door_leaf(b, o.w / 2 - .015, dh, style, mat)
        else:
            with b.at(T(x0 + .01, th * .7, o.z)): door_leaf(b, o.w - .02, dh, style, mat)
    for i in range(steps):
        b.box((o.x, -.16 - .28 * i + .1, o.z - .08 - .16 * i), (o.w + .5 + .3 * i, .56 + .1 * i, .16), trim, .02)
    if hood:
        b.box((o.x, -.2, H + .34), (o.w + .7, .42, .08), trim, .02); b.box((o.x, -.13, H + .27), (o.w + .55, .28, .08), trim, .015)
        for q in (-1, 1): bracket(b, o.x + q * (o.w / 2 + .2), H + .23, .26, .42, trim)


def bracket(b, x, z, d, h, mat, w=.12):
    """Scrolled corbel under a ledge at height z."""
    pts = [(0, 0), (-d, 0), (-d, -h * .18), (-d * .72, -h * .34), (-d * .42, -h * .5), (-d * .3, -h * .78), (-d * .12, -h), (0, -h)]
    v = [(x - w / 2, p[0], z + p[1]) for p in pts] + [(x + w / 2, p[0], z + p[1]) for p in pts]; n = len(pts)
    b.add(v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [((i + 1) % n, n + (i + 1) % n, n + i, i) for i in range(n)], mat)


def iron_bracket(b, x, z, d, h, mat='Iron'):
    b.bar((x, 0, z), (x, -d, z), .03, .03, mat); b.bar((x, 0, z), (x, 0, z - h), .03, .03, mat)
    b.tube([(x, -d * math.sin(a), z - h + h * (1 - math.cos(a))) for a in np.linspace(0, PI / 2, 7)], .013, mat, 5)
    b.tube([(x, -d * .3 + d * .16 * math.cos(a) * (1 - a / 14), z - h * .3 + d * .16 * math.sin(a) * (1 - a / 14)) for a in np.linspace(0, 9, 15)], .009, mat, 4)


# ------------------------------------------------------------------ balconies
def balcony(b, x, z, w, style=0, d=.95):
    fl = 'Trim' if style in (0, 1, 4) else 'Iron'
    b.box((x, -d / 2, z - .07), (w, d, .14), fl if style != 5 else 'WoodDark', .02)
    if style in (0, 4):
        for q in np.linspace(-w / 2 + .2, w / 2 - .2, max(2, round(w / 1.1))): bracket(b, x + q, z - .14, d * .8, .5, 'Trim', .15)
    else:
        for q in (-1, 1): iron_bracket(b, x + q * (w / 2 - .12), z - .15, d * .85, .6)
    P = [(x - w / 2 + .05, -.02, z), (x - w / 2 + .05, -d + .06, z), (x + w / 2 - .05, -d + .06, z), (x + w / 2 - .05, -.02, z)]
    if style == 4:
        for p, q in zip(P, P[1:]):
            p, q = Vector(p), Vector(q); k = max(2, round((q - p).length / .24))
            for i in range(k):
                with b.at(T(*p.lerp(q, (i + .5) / k))): b.lathe([(.05, 0), (.05, .08), (.03, .13), (.065, .3), (.035, .5), (.05, .62), (.05, .72)], 8, 'Trim')
            b.bar(p + Vector((0, 0, .78)), q + Vector((0, 0, .78)), .18, .12, 'Trim', .02)
    elif style == 5:
        for p, q in zip(P, P[1:]):
            for zz in (.95, .5, .12): b.bar(Vector(p) + Vector((0, 0, zz)), Vector(q) + Vector((0, 0, zz)), .06, .07, 'WoodDark')
            k = max(2, round((Vector(q) - Vector(p)).length / .5))
            for i in range(k + 1):
                u = Vector(p).lerp(Vector(q), i / k); b.box((u.x, u.y, u.z + .48), (.06, .06, .96), 'WoodDark')
    else:
        for p, q in zip(P, P[1:]): b.railing(p, q, .92, 'Iron' if style != 6 else 'Brass', {0: 0, 1: 1, 2: 0, 3: 1, 6: 1, 7: 2}[style])
    if style == 7:
        b.box((x, -d * .5, z + 2.35), (w + .2, d + .15, .06), 'Copper')
        for p in P[1:3]: b.cyl(p, (p[0], p[1], z + 2.35), .03, 'Iron', 8)


def oriel(b, x, z, w, h, mat='WoodPainted_Green', lit=True):
    """Bay window hung off the wall."""
    d = .75; P = [(-w / 2, 0), (-w / 2 + .35, -d), (w / 2 - .35, -d), (w / 2, 0)]
    with b.at(T(x, 0, z)):
        poly = P
        b.ring([(0, .55), (0, h - .1)], poly, 'Glass_Lit' if lit else 'Glass_Dark', closed=False)
        for i in range(3):
            a, c = Vector(P[i]), Vector(P[i + 1]); k = 2 if i != 1 else max(2, round((c - a).length / .5))
            b.quad((a.x, a.y, 0), (c.x, c.y, 0), (c.x, c.y, .6), (a.x, a.y, .6), mat)
            for j in range(k + 1):
                p = a.lerp(c, j / k); b.box((p.x, p.y, h / 2), (.09, .09, h), mat)
            for zz in (.6, .6 + (h - .7) * .66): b.bar((a.x, a.y, zz), (c.x, c.y, zz), .1, .08, mat)
        b.ring([(0, h - .16), (.06, h - .1), (.14, h - .06), (.14, h), (0, h + .02)], poly, mat, closed=False)
        b.poly([(p[0] * 1.06, p[1] * 1.12, h) for p in P], 'Copper'); b.add([(p[0] * 1.06, p[1] * 1.12, h) for p in P] + [(-w * .3, 0, h + .45), (w * .3, 0, h + .45)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5)], 'Copper')
        b.add([(p[0], p[1], 0) for p in P] + [(p[0] * .5, p[1] * .4, -.35) for p in P] + [(0, 0, -.75)], [(1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (5, 4, 8), (6, 5, 8), (7, 6, 8)], mat)


# ------------------------------------------------------------------ mouldings
CORNICE = {
    'classic': [(0, -.62), (.05, -.6), (.05, -.5), (.12, -.44), (.12, -.36), (.3, -.2), (.34, -.2), (.34, -.08), (.4, -.04), (.4, 0), (0, .02)],
    'simple': [(0, -.3), (.08, -.24), (.08, -.16), (.2, -.08), (.24, -.08), (.24, 0), (0, .02)],
    'heavy': [(0, -.85), (.07, -.82), (.07, -.7), (.2, -.55), (.2, -.42), (.42, -.24), (.48, -.24), (.48, -.1), (.55, -.05), (.55, 0), (0, .02)]}
BAND = [(0, -.1), (.07, -.08), (.09, -.02), (.09, .05), (.05, .09), (0, .1)]


def cornice(b, poly, z, kind='classic', mat='Trim', dentil=True, sides=None):
    b.ring([(o, z + h) for o, h in CORNICE[kind]], poly, mat)
    if dentil:
        o, zz, s = {'classic': (.17, -.28, .34), 'simple': (.1, -.12, .3), 'heavy': (.3, -.36, .55)}[kind]
        for i in range(len(poly)):
            if sides is not None and i not in sides: continue
            a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)]); d = c - a; L = d.length; n = int(L / s); d.normalize(); nn = Vector((d.y, -d.x))
            with b.at(T(a.x, a.y, 0), R(math.degrees(math.atan2(d.y, d.x)))):
                for k in range(n):
                    x = L * (k + .5) / n
                    if kind == 'heavy': bracket(b, x, z - .24, .38, .5, mat, .14)
                    else: b.box((x, -o * .6, z + zz), (s * .48, o * 1.2, .13), mat)


def quoins(b, x, y, z0, z1, sx, sy, mat='Trim', s=.36):
    z = z0; i = 0
    while z + s * .6 < z1:
        h = min(s, z1 - z); a, c = (.52, .3) if i % 2 else (.3, .52)
        b.box((x - sx * (a / 2 - .035), y - sy * (c / 2 - .035), z + h / 2), (a, c, h - .018), mat, .018); z += h; i += 1


def blob(b, x, z, rx, rz, n=15, j=.28):
    a0 = b.rnd.uniform(0, 6); return [(x + rx * math.cos(a) * k, z + rz * math.sin(a) * k) for a in np.linspace(0, 2 * PI, n + 1)[:-1] for k in (1 + b.rnd.uniform(-j, j),)]


def broken_plaster(b, x, z, rx, rz, under='Brick'):
    """Fallen render exposing the brick beneath, with a raised torn edge."""
    P = blob(b, x, z, rx, rz); b.poly([(p[0], -.006, p[1]) for p in P], under); trim_path(b, P[::-1], .035, .02, 'PlasterGrey', 0, closed=True)


def repairs(b, L, z0, z1, ops, plaster, amt):
    """Wear pass for one facade band: torn plaster, board patches, iron ties, stains stay clear of openings."""
    r = b.rnd
    sh = 0 if not any(o.k.get('wide') for o in ops) else .62
    free = lambda x, z, rx, rz: rx < x < L - rx and z0 + rz + .15 < z < z1 - rz - .15 and not any(abs(x - o.x) < o.w / 2 * (1 + sh * 1.6) + rx + .22 and o.z - rz - .2 < z < o.z + o.h + rz + .25 for o in ops)
    for _ in range(int(L * amt)):
        for t in range(12):
            rx, rz = r.uniform(.25, .75), r.uniform(.2, .6); x, z = r.uniform(0, L), r.uniform(z0, z1)
            if not free(x, z, rx * 1.25, rz * 1.25): continue
            k = r.random()
            if plaster and k < .75: broken_plaster(b, x, z, rx, rz, r.choice(['Brick', 'Brick', 'Rubble']))
            elif k < .87:
                for i in range(3): b.box((x + r.uniform(-.04, .04), -.02, z - .17 + i * .17), (rx * 1.6 + r.uniform(-.1, .1), .035, .15), 'WoodPlank', .004)
            else:
                with b.at(T(x, -.03, z), R(r.choice([20, -25, 0]), 'Y')): b.bar((0, 0, -.32), (0, 0, .32), .03, .08, 'Iron', up=(0, 1, 0)); b.cyl((0, -.035, 0), (0, .02, 0), .06, 'Iron', 8)
            break


def downpipe(b, x, z0, z1, mat='Iron', r=.055):
    b.pipe([(x, -.12, z1), (x, -.12, z0 + .25), (x, -.35, z0 + .08)], r, mat, n=8, bend=.12)
    b.box((x, -.12, z1 + .1), (.3, .22, .24), mat, .03)
    for z in np.arange(z0 + 1, z1, 1.9): b.box((x, -.06, z), (r * 3.4, .16, .05), mat); b.cyl((x, -.12, z - .05), (x, -.12, z + .05), r * 1.25, mat, 8)


def glass_pipe(b, pts, r=.06, supports=True):
    """Clean-water main: clear glass with visible water, brass collars, wall brackets."""
    b.pipe(pts, r, 'Glass_Pipe', n=10, fmat='Brass', bend=r * 3); b.pipe(pts, r * .62, 'PipeWater', n=8, flange=False, bend=r * 3)
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q); L = (q - p).length; k = int(L / 1.5)
        for i in range(k):
            c = p.lerp(q, (i + .5) / k); d = (q - p).normalized(); b.cyl(c - d * .05, c + d * .05, r * 1.35, 'Brass', 10)
            if supports and abs(d.z) < .5: b.box((c.x, c.y / 2, c.z), (.05, abs(c.y), .05), 'Iron')


def shopfront(b, L, h, mat, x0=0.0, lit=True, door_x=None, clear=False, awning=None, leaf=True, th=.24):
    """Timber shopfront filling wall x0..x0+L, 0..h. Returns the wall openings and sockets."""
    dw = 1.15; dx = door_x if door_x is not None else x0 + L / 2; fz = h - .78; sk = {}
    ops = [Op(dx, .16, dw, 2.55)]; bays = []
    for a, c in ((x0 + .32, dx - dw / 2 - .3), (dx + dw / 2 + .3, x0 + L - .32)):
        if c - a > .7: bays.append((a, c)); ops.append(Op((a + c) / 2, .75, c - a, fz - .95))
    for a, c in bays:                                     # glazing + stall riser
        o = Op((a + c) / 2, .75, c - a, fz - .95); W = c - a; n = max(2, round(W / .62)); y = .1
        b.quad((a, y, .75), (c, y, .75), (c, y, fz - .2), (a, y, fz - .2), 'Glass_Clear' if clear else ('Glass_Lit' if lit else 'Glass_Dark'), uvs=[[(0, 0), (round(W / 1.6) or 1, 0), (round(W / 1.6) or 1, 1), (0, 1)]])
        for i in range(n + 1): b.box((a + W * i / n, y - .02, (.75 + fz - .2) / 2), (.05, .07, fz - .95), mat)
        zt = fz - .2 - .5
        b.box(((a + c) / 2, y - .02, zt), (W, .07, .05), mat); b.box(((a + c) / 2, -.06, .73), (W + .1, .26, .09), mat, .015)
        for i in range(n): b.box((a + W * (i + .5) / n, -.035, .4), (W / n - .1, .04, .42), mat, .015)
        b.box(((a + c) / 2, -.012, .4), (W, .03, .62), mat)
    for x in [x0 + .14, x0 + L - .14] + [dx - dw / 2 - .16, dx + dw / 2 + .16]:
        b.box((x, -.07, fz / 2), (.24, .16, fz), mat, .015); b.box((x, -.09, .2), (.3, .22, .4), mat, .02); b.box((x, -.09, fz - .08), (.3, .22, .16), mat, .02); b.box((x, -.155, fz * .52), (.12, .02, fz * .62), mat, .008)
    if leaf:
        with b.at(T(dx - dw / 2 + .01, .16, .16)): door_leaf(b, dw - .02, 2.12, 'GlazedShop', mat)
    b.box((dx, .16, 2.34), (dw, .08, .09), mat)
    b.quad((dx - dw / 2, .17, 2.38), (dx + dw / 2, .17, 2.38), (dx + dw / 2, .17, 2.71), (dx - dw / 2, .17, 2.71), 'Glass_Lit', uvs=[[(0, .3), (1, .3), (1, .6), (0, .6)]])
    b.box((dx, -.05, .08), (dw + .3, .5, .16), 'Trim', .02)
    # fascia
    b.box((x0 + L / 2, -.1, fz + .29), (L, .2, .58), mat, .02); b.box((x0 + L / 2, -.21, fz + .29), (L - .5, .03, .42), 'WoodDark', .01)
    b.box((x0 + L / 2, -.2, fz + .62), (L + .12, .42, .09), mat, .02); b.box((x0 + L / 2, -.15, fz + .55), (L + .06, .3, .07), mat, .015); b.box((x0 + L / 2, -.14, fz), (L + .04, .28, .05), mat, .01)
    for x in (x0 + .14, x0 + L - .14): bracket(b, x, fz + .57, .36, .58, mat, .2)
    sk['fascia'] = (x0 + L / 2, -.226, fz + .29, L - .6)
    if awning: awn(b, x0 + .35, x0 + L - .35, fz - .06, awning)
    return ops, sk


def awn(b, x0, x1, z, cols, d=1.25, drop=.62):
    n = max(3, round((x1 - x0) / .42)); w = (x1 - x0) / n; pr = [(-.05, 0), (-d * .5, -drop * .42), (-d, -drop)]
    for i in range(n):
        m = cols[i % 2]; a, c = x0 + i * w, x0 + (i + 1) * w
        for (y0, za), (y1, zb) in zip(pr, pr[1:]):
            b.quad((a, y1, z + zb), (c, y1, z + zb), (c, y0, z + za), (a, y0, z + za), m); b.quad((a, y0, z + za - .012), (c, y0, z + za - .012), (c, y1, z + zb - .012), (a, y1, z + zb - .012), m)
        y, zz = pr[-1]; e = [(a, 0), (a, -.14), (a + w * .25, -.2), (a + w * .5, -.225), (a + w * .75, -.2), (c, -.14), (c, 0)]
        b.poly([(p, y, z + zz + q) for p, q in e], m); b.poly([(p, y + .01, z + zz + q) for p, q in e][::-1], m)
    b.cyl((x0, -d + .02, z - drop - .01), (x1, -d + .02, z - drop - .01), .022, 'Iron', 6)
    for x in (x0 + .05, x1 - .05): b.bar((x, -.02, z - drop - .25), (x, -d + .03, z - drop - .02), .025, .025, 'Iron')


def hang_sign(b, z, mat='WoodDark'):
    b.bar((0, 0, z), (0, -1.05, z), .035, .035, 'Iron'); iron_bracket(b, 0, z - .02, .7, .5)


# ------------------------------------------------------------------ chimneys / roof pieces
def chimney(b, x, y, z, style=0, h=1.9):
    with b.at(T(x, y, z)):
        if style in (0, 1, 2):
            m = ('Brick', 'Rubble', 'BrickSoot')[style]; w, d = ((.95, .6), (.8, .8), (1.5, .6))[style]
            b.box((0, 0, h / 2 - .3), (w, d, h + .6), m); b.ring([(0, h - .32), (.07, h - .26), (.07, h - .16), (.12, h - .1), (.12, h), (0, h + .01)], rect(w, d), 'Trim'); b.box((0, 0, h - .02), (w, d, .05), 'Trim')
            for q in np.linspace(-w / 2 + .24, w / 2 - .24, max(1, round(w / .45))):
                with b.at(T(q, 0, h)): b.lathe([(.13, 0), (.15, .06), (.11, .1), (.1, .42), (.14, .47), (.14, .52), (.09, .52), (.08, .3)], 10, 'Terracotta'); b.cyl((0, 0, .28), (0, 0, .3), .085, 'Soot', 10)
        elif style == 3:                               # tall iron stack
            H = h * 1.9; b.lathe([(.34, -.3), (.34, .12), (.27, .2), (.24, H - .5), (.24, H - .3), (.34, H - .2), (.36, H), (.3, H), (.22, H - .3)], 14, 'Rust'); b.cyl((0, 0, H - .32), (0, 0, H - .3), .23, 'Soot', 12)
            for q in (.3, .6, .85): b.cyl((0, 0, H * q - .04), (0, 0, H * q + .04), .28, 'Iron', 14)
        else:                                          # copper cowl
            b.lathe([(.22, -.2), (.22, h * .6), (.18, h * .65), (.18, h * .8), (0, h * .8)], 12, 'Copper')
            for i in range(4): a = i * PI / 2; b.cyl((.16 * math.cos(a), .16 * math.sin(a), h * .78), (.16 * math.cos(a), .16 * math.sin(a), h), .015, 'Iron', 5)
            b.lathe([(0, h * .97), (.34, h * .97), (.36, h), (.2, h + .14), (.05, h + .22), (.03, h + .34), (0, h + .36)], 12, 'Copper')


def parapet(b, poly, z, h=.42, mat='Ashlar', cap='Trim', t=.26, open_sides=()):
    n = len(poly)
    for i in range(n):
        if i in open_sides: continue
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % n]); d = (c - a); L = d.length; an = math.degrees(math.atan2(d.y, d.x))
        with b.at(T(a.x, a.y, z), R(an)):
            e = i % 2; k = 2 * t if e else 0          # alternate sides butt against each other instead of overlapping
            b.box((L / 2, t / 2, h / 2 - .1), (L - k, t, h + .2), mat); b.box((L / 2, t / 2, h + .035), (L - k - .12 if e else L + .12, t + .12, .09), cap, .02)
            for x in np.arange(2.2, L - 1.5, 2.6): b.box((x, t / 2, h / 2 + .03), (.3, t + .07, h + .14), cap, .02)


def deck(b, poly, z, mat='StoneTile'):
    b.poly([(p[0], p[1], z) for p in poly], mat)


def gable_roof(b, x0, x1, y0, y1, ze, pitch, mat='StoneTile', axis='x', over=.35, wallmat='Plaster', gable=(True, True), timber=False, win=None):
    """Pitched roof, ridge along axis. Slabs have thickness; gable ends are closed."""
    if axis == 'y':
        with b.at(R(90)): return gable_roof(b, y0, y1, -x1, -x0, ze, pitch, mat, 'x', over, wallmat, gable, timber, win)
    ym = (y0 + y1) / 2; hd = (y1 - y0) / 2; t = math.tan(math.radians(pitch)); zr = ze + hd * t; th = .14; ex = over * .6
    xa, xb = x0 - ex, x1 + ex
    for s in (-1, 1):
        ey = ym + s * (hd + over); ez = ze - over * t
        q = [(xa, ey, ez), (xb, ey, ez), (xb, ym, zr), (xa, ym, zr)]; up = [(p[0], p[1], p[2] + th) for p in q]
        if s > 0: q, up = q[::-1], up[::-1]
        b.poly(up, mat, tint=.5); b.poly(q[::-1], 'WoodDark')
        b.box(((xa + xb) / 2, ey, ez + th / 2), (xb - xa, .06, th + .06), 'WoodDark')
        b.pipe([(xa, ey + s * .07, ez + .02), (xb, ey + s * .07, ez + .02)], .06, 'Copper', n=8, flange=False)
        for x in (xa, xb): b.bar((x, ey, ez + th / 2), (x, ym, zr + th / 2), .07, th + .14, 'WoodDark')
    n = max(2, round((xb - xa) / .45))
    for i in range(n): b.box((xa + (xb - xa) * (i + .5) / n, ym, zr + th + .02), ((xb - xa) / n - .02, .3, .12), 'TrimDark', .03)
    for x, on, sg in ((x0, gable[0], -1), (x1, gable[1], 1)):
        if not on: continue
        with b.at(T(x, ym, 0), R(-90 if sg < 0 else 90)):
            v = [(-hd, 0, ze), (hd, 0, ze), (0, 0, zr)]; b.poly(v, wallmat)
            if timber:
                hh = zr - ze; b.box((0, -.03, ze + .06), (2 * hd, .1, .2), 'WoodDark'); b.box((0, -.03, ze + hh * .5), (hd, .09, .14), 'WoodDark')
                for x_ in (-hd * .5, hd * .5): b.box((x_, -.025, ze + hh * .25), (.14, .08, hh * .5), 'WoodDark')
                for q in (-1, 1): b.bar((q * hd * .95, -.02, ze + .1), (0, -.02, zr - .1), .09, .16, 'WoodDark', up=(0, 1, 0)); b.bar((q * hd * .46, -.02, ze + .1), (q * hd * .12, -.02, ze + hh * .5), .08, .12, 'WoodDark', up=(0, 1, 0))
            if win:
                o = Op(0, ze + (zr - ze) * .12, min(1.0, hd * .4), min(1.25, (zr - ze) * .5), 'round')
                with b.at(T(0, -.18, 0)): window(b, o, 'RoundFan', win == 'lit')


def dome(b, x, y, z, r, mat='Brass', drum=1.6, lantern=True, pipes=True):
    """Riveted observatory dome with cupola, port holes and steam pipes."""
    with b.at(T(x, y, z)):
        b.lathe([(r * 1.04, -.2), (r * 1.04, .18), (r, .25), (r, drum - .2), (r * 1.09, drum - .1), (r * 1.12, drum + .05), (r, drum + .1)], 28, 'Ashlar')
        for i in range(8):
            a = i * 45 + 22.5
            with b.at(R(a), T(r, 0, drum * .5), R(90)):
                with b.at(T(0, -.02, 0)):
                    o = Op(0, -.36, .72, .72, 'circ'); window(b, o, 'Oculus', i % 2 == 0, th=.1, trim='Brass')
        dp = [(r * math.cos(a), drum + .08 + r * .86 * math.sin(a)) for a in np.linspace(0, PI / 2 * .9, 10)]; b.lathe(dp, 32, mat)
        for i in range(12):
            a = 2 * PI * i / 12; b.tube([((p[0] + .02) * math.cos(a), (p[0] + .02) * math.sin(a), p[1]) for p in dp], .035, 'Copper', 5)
            for p in dp[1:-1:2]: b.sphere(((p[0] + .05) * math.cos(a), (p[0] + .05) * math.sin(a), p[1]), .04, 'Brass', 6, 4)
        zt = dp[-1][1]
        if lantern:
            rl = r * .3
            b.lathe([(rl * 1.25, zt - .15), (rl * 1.3, zt + .12), (rl, zt + .16)], 16, 'Copper')
            for i in range(8): a = i * PI / 4; b.cyl((rl * .9 * math.cos(a), rl * .9 * math.sin(a), zt), (rl * .9 * math.cos(a), rl * .9 * math.sin(a), zt + r * .42), .045, 'Brass', 6)
            b.cyl((0, 0, zt), (0, 0, zt + r * .42), rl * .6, 'LampGlow', 10)
            zz = zt + r * .42; b.lathe([(0, zz), (rl * 1.2, zz), (rl * 1.25, zz + .1), (rl * .9, zz + .28), (rl * .35, zz + .46), (.07, zz + .55), (.09, zz + .68), (.03, zz + .78), (.02, zz + 1.2), (0, zz + 1.22)], 16, mat)
        if pipes:
            for a, h in ((200, .75), (320, .6)):
                with b.at(R(a)): b.pipe([(r * 1.12, 0, -.1), (r * 1.12, 0, drum + r * h), (r * .62, 0, drum + r * h + .25), (r * .55, 0, drum + r * .72)], .15, 'Copper', bend=.35, n=12)
    return z + drum + r * .86


def rail_iron(b, poly, z, h=.6, sides=(0, 1, 2, 3)):
    for i in sides:
        a, c = poly[i], poly[(i + 1) % len(poly)]; b.railing((*a, z), (*c, z), h, 'Iron', 2, post=2.0)


def hatch_house(b, x, y, z, ang=0, mat='Plaster'):
    """Stair-head with door so roofs can be reached from inside."""
    with b.at(T(x, y, z), R(ang)):
        o = Op(1.0, .02, .9, 2.0)
        wall(b, 2.0, 0, 2.3, [o], mat, .2); doorway(b, o, 'Plank', 'WoodPainted_Blue', hood=False, steps=0, th=.2)
        with b.at(T(2, 0, 0), R(90)): wall(b, 2.4, 0, 2.3, [], mat)
        with b.at(T(2, 2.4, 0), R(180)): wall(b, 2.0, 0, 2.3, [], mat)
        with b.at(T(0, 2.4, 0), R(270)): wall(b, 2.4, 0, 2.3, [], mat)
        b.box((1, 1.2, 2.36), (2.4, 2.8, .14), 'StoneTile', .03)


# ------------------------------------------------------------------ building generator
def _bays(L, bw, margin=.55):
    n = max(1, int((L - 2 * margin) / bw)); s = (L - 2 * margin) / n
    return [margin + s * (i + .5) for i in range(n)], s


def building(b, sp):
    """sp: W D H floors gf wall0 wall1 win roof + options. Origin: ground centre, front -Y. Roof deck height is exactly H.
    Returns sockets used by the map assembly."""
    r = b.rnd; W, D, H = sp['W'], sp['D'], sp['H']; gf = sp.get('gf', 4.0); nf = sp['floors'] - 1; eave = H - sp.get('drop', 0.0)
    fh = (eave - gf) / nf; m0, m1 = sp['wall0'], sp['wall1']; tr = sp.get('trim', 'Trim'); fr = sp.get('frame', 'WoodPale'); jet = sp.get('jetty', 0); lit = sp.get('lit', .4)
    th = .24; sk = dict(roof=[], lamp=[], hang=[]); inside = sp.get('interior'); basement = sp.get('basement')
    shop = sp.get('shop'); smat = sp.get('shopmat', 'WoodPainted_Green'); F0 = rect(W, D); F1 = [(-W / 2, -D / 2 - jet), (W / 2, -D / 2 - jet), (W / 2, D / 2), (-W / 2, D / 2)]
    frames = [(T(-W / 2, -D / 2), R(0), W), (T(W / 2, -D / 2), R(90), D), (T(W / 2, D / 2), R(180), W), (T(-W / 2, D / 2), R(270), D)]
    up = [(T(-W / 2, -D / 2 - jet), R(0), W), (T(W / 2, -D / 2 - jet), R(90), D + jet), (T(W / 2, D / 2), R(180), W), (T(-W / 2, D / 2), R(270), D + jet)]
    # -- ground floor
    for i, (t, ro, L) in enumerate(frames):
        with b.at(t, ro):
            if i == 0 and shop:
                xo = .5; ops, s2 = shopfront(b, L - 2 * xo, min(gf - .1, 3.9), smat, xo, True, sp.get('doorx'), bool(inside), sp.get('awning'), leaf=not inside, th=th)
                sp['_front'] = ops; wall(b, L, -1.2, gf, ops, m0, th); f = s2['fascia']; sk['fascia'] = (f[0] - W / 2, f[1] - D / 2, f[2], f[3]); sk['door'] = (ops[0].x - W / 2, -D / 2, .16)
            else:
                xs, s = _bays(L, 3.0 if i in (0, 2) else 4.2); ops = []; dr = None
                if i == 0: dr = sp.get('door_bay', len(xs) // 2) % len(xs)
                if i == 2: dr = 0
                for j, x in enumerate(xs):
                    if j == dr:
                        dw = 1.15 if i == 2 else sp.get('door_w', 1.25); o = Op(x, .16, dw, 2.15 if i == 2 else 2.75, 'rect' if i == 2 else sp.get('door_kind', 'round'))
                        doorway(b, o, 'Plank' if i == 2 else sp.get('door', 'Panel'), smat, tr, th, leaf=not (inside and i == 0), hood=i == 0 and o.kind == 'rect')
                        if i == 0: sk['door'] = (x - W / 2, -D / 2, .16); sk['lamp'].append((x - W / 2 + dw / 2 + .55, -D / 2, 2.6))
                    elif i in (0, 2) or (j % 2 == 0 and not sp.get('party')):
                        ww = min(1.25, s * .5); st = sp.get('win0', 'SashArch'); o = Op(x, 1.05, ww, min(1.85, gf - 1.9), WIN[WI[st]]['kind']); window(b, o, st, r.random() < lit and not inside, fr, tr, th, clear=bool(inside) and i == 0)
                    else: continue
                    ops.append(o)
                if i == 0: sp['_front'] = ops
                wall(b, L, -1.2, gf, ops, m0, th)
            if not (i == 0 and shop): b.box((L / 2, -.03, -.35), (L + .06, .12, 1.7), sp.get('plinth', 'AshlarDark'), .02) if i != 0 else [b.box(((a + c) / 2, -.03, -.35), (c - a, .12, 1.7), sp.get('plinth', 'AshlarDark'), .02) for a, c in ((0, ops[dr].x - ops[dr].w / 2 - .17), (ops[dr].x + ops[dr].w / 2 + .17, L)) if c - a > .05] if i == 0 else None
    if jet:
        b.poly([(-W / 2, -D / 2 - jet, gf), (-W / 2, -D / 2, gf), (W / 2, -D / 2, gf), (W / 2, -D / 2 - jet, gf)], 'WoodDark')
        for x in np.linspace(-W / 2 + .15, W / 2 - .15, round(W / 1.1)): b.bar((x, -D / 2 + .1, gf - .1), (x, -D / 2 - jet - .06, gf - .1), .16, .2, 'WoodDark', .015)
    # -- upper floors
    tim = sp.get('timber', 0)
    for f in range(nf):
        z0 = gf + fh * f; z1 = z0 + fh; st = sp['win'][f % len(sp['win'])]; wk = WIN[WI[st]]; timb = f >= nf - tim; wm = sp.get('wall2', 'Plaster') if timb else m1
        for i, (t, ro, L) in enumerate(up):
            with b.at(t, ro):
                xs, s = _bays(L, sp.get('bay', 2.5) if i in (0, 2) else 3.6); ops = []; wh = min(sp.get('wh', 1.8), fh - 1.15); ww = min(sp.get('ww', 1.1), s * .55)
                if wk.get('shut'): ww = min(ww, s * .42)
                if wk['kind'] == 'circ': ww = wh = min(1.3, ww * 1.2)
                blank = sp.get('blank', ())
                for j, x in enumerate(xs):
                    if i in (1, 3) and ((j + f) % 2 or sp.get('party')): continue
                    if i == 0 and (f, j) in blank: continue
                    if i == 0 and sp.get('oriel') is not None and sp['oriel'] == (f, j):
                        oriel(b, x, z0 + .35, min(2.3, s * .95), min(2.4, fh - .7), smat); continue
                    bal = i == 0 and (f, j) in sp.get('balcony', {}); zz = z0 + (.12 if bal else .72)
                    o = Op(x, zz, ww, wh + (.6 if bal else 0), wk['kind'], shutter=smat, wide=wk.get('shut')); window(b, o, st, r.random() < lit, fr, 'WoodDark' if timb else tr, th); ops.append(o)
                    if bal: balcony(b, x, z0 + .1, s * sp.get('balw', 1.0) * .92, sp['balcony'][(f, j)])
                    elif i == 0 and r.random() < sp.get('boxes', .15): flowerbox(b, x, zz - .02, ww)
                wall(b, L, z0, z1, ops, wm, th)
                if not timb: repairs(b, L, z0 + .1, z1 - .1, ops, wm.startswith('Plaster'), sp.get('wear', .3))
                if timb:
                    tb = lambda c, d: b.box(c, d, 'WoodDark', .012)
                    tb((L / 2, -.03, z0 + .1), (L + .1, .12, .22)); tb((L / 2, -.03, z1 - .1), (L + .1, .12, .22)); tb((L / 2, -.025, z0 + .66), (L, .09, .13))
                    ed = [0.1] + [(a + c) / 2 for a, c in zip(xs, xs[1:])] + [L - .1]
                    for x in ed: tb((x, -.03, (z0 + z1) / 2), (.19, .11, fh))
                    for a, c in zip(ed, ed[1:]):
                        w_ = c - a
                        if w_ > 1.2 and i in (0, 2, 1, 3):
                            q = .5 if r.random() < .5 else -.5
                            b.bar((a + w_ * (.5 - q), -.02, z0 + .2), (a + w_ * (.5 - q * .2), -.02, z0 + .62), .07, .12, 'WoodDark', up=(0, 1, 0)); b.bar((a + w_ * (.5 + q), -.02, z0 + .2), (a + w_ * (.5 + q * .2), -.02, z0 + .62), .07, .12, 'WoodDark', up=(0, 1, 0))
        if f == 0 or sp.get('bands', True): b.ring([(o_, z0 + h) for o_, h in BAND], F1, tr if not timb else 'WoodDark')
    # -- corners, pipes
    if sp.get('quoin', True):
        zt = H - .7 - fh * tim if tim else eave - .65
        for sx in (-1, 1):
            quoins(b, sx * W / 2, -D / 2 - (jet if jet else 0), gf + .15 if (jet or shop) else .55, zt, sx, -1, tr)
            quoins(b, sx * W / 2, D / 2, .55, zt, sx, 1, tr)
    with b.at(up[0][0]): downpipe(b, W - .75 if sp.get('quoin', True) else W - .3, 0.0 if not jet else gf, eave - .75)
    with b.at(up[2][0], R(180)): downpipe(b, .8, 0, eave - .75, 'Copper'); downpipe(b, W - .85, 0, eave - .75)
    if sp.get('gpipe', True):
        with b.at(frames[0][0]):
            zg = gf + .32 if not jet else gf - .32; y = -.17 - jet if not jet else -.17
            glass_pipe(b, [(0, y, zg), (W, y, zg)], .06)
        with b.at(frames[2][0], R(180)): glass_pipe(b, [(.35, -.16, gf + .35), (.35, -.16, .9), (.35, -.4, .7)], .05)
    for g in sp.get('steam', ()):                         # bold copper/rust runs on side walls
        side, x, rr, mat = g
        with b.at(up[side][0], up[side][1]):
            b.pipe([(x, .05, 1.2), (x, -rr * 1.7, 1.2), (x, -rr * 1.7, H * .55), (x + 1.7, -rr * 1.7, H * .55), (x + 1.7, -rr * 1.7, H - 1.1), (x + 1.7, .05, H - 1.1)], rr, mat, n=14, bend=rr * 2.6)
            for z in (2.4, H * .4, H * .75): b.box((x if z < H * .55 else x + 1.7, -rr * .9, z), (rr * 3, rr * 1.8, .09), 'Iron')
    for g in sp.get('gears', ()):
        side, x, z, rr, mat = g
        with b.at(up[side][0], up[side][1], T(x, -.28, z), R(90, 'X')):
            b.gear(rr, int(rr * 18) + 8, .16, mat); b.cyl((0, 0, -.28), (0, 0, .1), rr * .1, 'Iron', 10)
            with b.at(T(rr * 1.35, -rr * .75, .02), R(9)): b.gear(rr * .55, int(rr * 10) + 7, .14, 'Copper' if mat != 'Copper' else 'Brass', 4)
    # -- roof
    top = cornice(b, F1, eave if sp['roof'] not in ('gable', 'gablefront', 'hip', 'hanok') else eave - .05, sp.get('corn', 'classic'), tr, sides=(0,) if sp.get('party') else (0, 2))
    roof(b, sp, W, D, H, eave, F1, jet, sk)
    if inside: interior_shell(b, W, D, gf, th, sp)
    return sk


def flowerbox(b, x, z, w):
    b.box((x, -.2, z - .02), (w + .1, .22, .2), 'WoodPainted_Red', .01)
    b.box((x, -.2, z + .07), (w, .17, .03), 'Soil')
    leaves(b, (x, -.22, z + .16), (w * .5, .13, .12), 46, .085, 'Leaf_Green'); leaves(b, (x, -.27, z + .2), (w * .5, .12, .1), 12, .06, b.rnd.choice(['Petal_Red', 'Petal_Cream']))


def leaves(b, c, rad, n, size, mat, droop=0.0):
    """Scatter small folded leaves inside an ellipsoid."""
    r = b.rnd; v = []; f = []
    for i in range(n):
        while True:
            p = np.array([r.uniform(-1, 1) for _ in range(3)])
            if p @ p <= 1: break
        p = p / max(.35, np.linalg.norm(p)) * r.uniform(.55, 1) if r.random() < .7 else p
        q = np.array(c) + p * np.array(rad); a = r.uniform(0, 2 * PI); e = r.uniform(-.9, .6) - droop; s = size * r.uniform(.6, 1.35)
        d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); sd = np.array([-math.sin(a), math.cos(a), 0]); n_ = np.cross(d, sd)
        k = len(v); v += [q, q + d * s * .5 + sd * s * .32 + n_ * s * .12, q + d * s, q + d * s * .5 - sd * s * .32 + n_ * s * .12]; f += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    for i in range(0, len(v), 4 * 40): pass
    # split into tinted batches so foliage has colour variation
    g = max(1, n // 6)
    for i in range(0, n, g):
        vv = v[i * 4:(i + g) * 4]; ff = [tuple(a - i * 4 for a in q) for q in f[i * 2:(i + g) * 2]]
        b.add(vv, ff, mat)


def roof(b, sp, W, D, H, eave, F1, jet, sk):
    k = sp['roof']; wm = sp.get('wall2', 'Plaster') if sp.get('timber') else sp['wall1']; rm = sp.get('roofmat', 'StoneTile'); r = b.rnd
    y0, y1 = -D / 2 - jet, D / 2; lit = 'lit' if r.random() < .6 else 'dark'
    inner = lambda o: rect(W - 2 * o, D + jet - 2 * o, 0, -jet / 2)
    if k == 'flat':
        deck(b, F1, H, rm); parapet(b, F1, H, .42, sp.get('par', 'Ashlar'), sp.get('trim', 'Trim'))
        if sp.get('hatch', True): hatch_house(b, W / 2 - 2.6, y1 - 3.1, H, 0, wm)
        sk['roof'] += [(-W / 2 + 1.3, y1 - 1.2, H, 'big'), (-W / 2 + 1.2, -1.0, H, 'small'), (W / 2 - 1.3, y0 + 2.2, H, 'small')] + ([(0, 1.2, H, 'big')] if W > 12 else [])
        for x in (-W / 2 + 1.0,): chimney(b, x, y0 + 1.4, H, sp.get('chim', 0))
    elif k == 'mansard':
        i0, zz = .62, H - eave
        b.ring([(.18, eave + .02), (.2, eave + .1), (-.12, eave + .5), (-.45, H - .12), (-.5, H - .04)], F1, 'Slate'); b.ring([(-.45, H - .1), (-.36, H - .06), (-.36, H + .06), (-.62, H + .08), (-.62, H)], F1, 'Copper')
        deck(b, inner(i0 - .05), H, rm); rail_iron(b, inner(.75), H, .5, (0, 2))
        n = max(2, round(W / 3.2))
        for i in range(n):                                # dormers
            x = -W / 2 + W * (i + .5) / n
            with b.at(T(x, y0 + .1, eave)):
                o = Op(0, .28, .85, max(.9, zz - .75), 'seg'); wall(b, .65, .05, zz - .15, [Op(0, .28, .85, max(.9, zz - .75), 'seg')], 'WoodPainted_Green' if sp.get('shopmat') is None else sp['shopmat'], .2, x0=-.65); window(b, o, 'SashArch', i % 2 == 0, trim='WoodPale', th=.2)
                for q in (-1, 1): b.quad(*[(q * .65, a, c) for a, c in ((0, .05), (.6, .05), (.6, zz - .15), (0, zz - .15))][::q], 'Slate')
                b.box((0, .25, zz - .1), (1.55, 1.0, .1), 'Copper', .02)
        for x in (-W / 2 + .9, W / 2 - .9): chimney(b, x, .8 if x < 0 else y1 - 1.6, H, sp.get('chim', 0), 1.6)
        sk['roof'] += [(0, 1.5, H, 'big'), (-W / 4, y1 - 1.8, H, 'small'), (W / 4, y0 + 2.4, H, 'small')]
    elif k in ('gable', 'gablefront'):
        ax = 'x' if k == 'gable' else 'y'; p = sp.get('pitch', 21)
        gable_roof(b, -W / 2, W / 2, y0, y1, eave, p, rm, ax, .38, wm, timber=bool(sp.get('timber')), win=lit)
        hr = ((D + jet) / 2 if ax == 'x' else W / 2) * math.tan(math.radians(p))
        if ax == 'x': chimney(b, -W / 2 + .8, 1.4, eave + hr * .6, sp.get('chim', 0), 1.9); chimney(b, W / 2 - .9, -1.2, eave + hr * .6, sp.get('chim2', sp.get('chim', 0)), 1.7)
        else: chimney(b, W / 4 + .4, y1 - 1.4, eave + hr * .35, sp.get('chim', 0), 2.2)
    elif k == 'hip':
        p = math.tan(math.radians(20)); hw = min(W, D + jet) / 2; run = min(hw - 1.2, 4.2); hz = run * p; o = .38
        a = [(-W / 2 - o, y0 - o), (W / 2 + o, y0 - o), (W / 2 + o, y1 + o), (-W / 2 - o, y1 + o)]; c = inner(run)
        for i in range(4):
            j = (i + 1) % 4; za = eave - o * p + .14
            b.poly([(*a[i], za), (*a[j], za), (*c[j], eave + hz + .14), (*c[i], eave + hz + .14)], rm, tint=.5); b.bar((*a[i], za + .02), (*c[i], eave + hz + .17), .24, .12, 'TrimDark')
            b.poly([(*a[i], za - .16), (*F1[i], za - .16), (*F1[j], za - .16), (*a[j], za - .16)], 'WoodDark'); b.bar((*a[i], za - .05), (*a[j], za - .05), .08, .2, 'WoodDark')
        deck(b, c, eave + hz + .14, 'Flagstone'); rail_iron(b, inner(run + .15), eave + hz + .14, .45)
        sk['roof'] += [(0, -jet / 2, eave + hz + .14, 'big')]; chimney(b, -W / 2 + 1.6, y1 - 1.6, eave + .4, sp.get('chim', 0), 2.0)
    elif k == 'half':                                      # steep timber gable at the front, terrace behind and beside
        gw = W * .58; gx = -W / 2 + gw / 2; gd = (D + jet) * .5
        deck(b, F1, H, rm); parapet(b, F1, H, .42, sp.get('par', 'Ashlar'), sp.get('trim', 'Trim'), open_sides=(0,))
        with b.at(T(0, 0, 0)):
            wl = 1.0
            for t_, ro, L in ((T(gx - gw / 2, y0), R(0), gw), (T(gx + gw / 2, y0), R(90), gd), (T(gx + gw / 2, y0 + gd), R(180), gw), (T(gx - gw / 2, y0 + gd), R(270), gd)):
                with b.at(t_, ro): wall(b, L, H - .02, H + wl, [], wm); b.box((L / 2, -.03, H + .08), (L, .1, .18), 'WoodDark')
            gable_roof(b, gx - gw / 2, gx + gw / 2, y0, y0 + gd, H + wl, 44, 'Slate', 'y', .32, wm, timber=True, win='lit')
        a = Vector((gx + gw / 2, y0)); L = W / 2 - a.x
        b.railing((a.x + .1, y0 + .12, H), (W / 2, y0 + .12, H), .5, 'Iron', 1)
        chimney(b, W / 2 - .9, y1 - 1.3, H, sp.get('chim', 1), 2.1); sk['roof'] += [(-W / 4, y1 - 2.0, H, 'big'), (W / 2 - 1.4, 0.3, H, 'small')]
    elif k == 'dome':
        deck(b, F1, H, rm); parapet(b, F1, H, .42, sp.get('par', 'Ashlar'), sp.get('trim', 'Trim')); rr = sp.get('dome_r', 2.7)
        dx, dy = sp.get('dome_at', (-W / 2 + rr + .5, y0 + rr + .6)); dome(b, dx, dy, H, rr, sp.get('dome_mat', 'Brass'))
        chimney(b, W / 2 - .9, y1 - 1.2, H, 3, 2.4); sk['roof'] += [(W / 2 - 1.6, y0 + 1.8, H, 'small'), (-W / 4, y1 - 1.7, H, 'small')]
    elif k == 'steps':
        h2 = 1.05; ym = 0.6; deck(b, [(-W / 2, y0), (W / 2, y0), (W / 2, ym), (-W / 2, ym)], H, rm); P2 = rect(W, y1 - ym, 0, (y1 + ym) / 2)
        b.ring([(0, H - .2), (0, H + h2)], P2, wm); deck(b, P2, H + h2, 'Flagstone'); parapet(b, F1, H, .42, sp.get('par', 'Ashlar'), sp.get('trim', 'Trim'), open_sides=(1, 2, 3))
        b.ring([(0, H + h2 - .16), (.07, H + h2 - .1), (.07, H + h2 + .05), (-.2, H + h2 + .06)], P2, 'Trim')
        for i in range(4): b.box((W / 2 - 1.2, ym - .15 - .3 * i, H + (h2 - .21 * (i + 1)) / 2 + .0), (1.5, .3, h2 - .21 * (i + 1)), 'Trim', .02)
        chimney(b, -W / 2 + .9, y1 - 1.0, H + h2, sp.get('chim', 0)); sk['roof'] += [(0, (y1 + ym) / 2, H + h2, 'big'), (-W / 2 + 1.6, y0 + 2, H, 'small'), (W / 4, y0 + 2, H, 'small')]
    elif k == 'saw':
        n = max(2, round((D + jet) / 4.2)); L = (D + jet) / n; hh = 1.35; deck(b, F1, H, rm)
        for i in range(n):
            ya, yb = y0 + i * L + .5, y0 + (i + 1) * L - .15; xa, xb = -W / 2 + 1.3, W / 2 - 1.3
            b.poly([(xa, ya, H + .02), (xb, ya, H + .02), (xb, yb, H + hh), (xa, yb, H + hh)], 'Slate'); b.poly([(xa, ya, H), (xa, yb, H + hh), (xa, yb, H)], wm); b.poly([(xb, ya, H), (xb, yb, H), (xb, yb, H + hh)], wm)
            m = round((xb - xa) / 1.4)
            for j in range(m):
                p, q = xa + (xb - xa) * j / m, xa + (xb - xa) * (j + 1) / m; b.quad((q, yb, H + .15), (p, yb, H + .15), (p, yb, H + hh - .1), (q, yb, H + hh - .1), 'Glass_Lit', uvs=[[(0, 0), (1, 0), (1, 1), (0, 1)]]); b.box((q, yb + .02, H + hh / 2), (.07, .08, hh), 'Iron')
            b.box((0, yb + .02, H + hh), (xb - xa + .1, .16, .1), 'Iron'); b.box((0, yb + .02, H + .08), (xb - xa, .1, .16), 'Iron')
        parapet(b, F1, H, .42, sp.get('par', 'Brick'), sp.get('trim', 'Trim')); chimney(b, W / 2 - .65, y1 - .8, H, 3, 2.6)
        sk['roof'] += [(-W / 2 + .75, 0, H, 'edge')]
    elif k == 'barrel':
        deck(b, F1, H, rm); parapet(b, F1, H, .35, sp.get('par', 'Brick'), sp.get('trim', 'Trim')); rw = W / 2 - 1.5; rise = 1.35
        R_ = (rise ** 2 + rw ** 2) / (2 * rise); a0 = math.asin(rw / R_); ya, yb = y0 + 1.2, y1 - 1.2; P = [(R_ * math.sin(a), H + .1 + rise - R_ + R_ * math.cos(a)) for a in np.linspace(-a0, a0, 13)]
        for (xa, za), (xb, zb) in zip(P, P[1:]): b.add([(xa, ya, za), (xb, ya, zb), (xb, yb, zb), (xa, yb, za)], [(0, 1, 2, 3)], 'Copper', smooth=False)
        for y, s in ((ya, 1), (yb, -1)):
            q = [(P[0][0], y, H)] + [(x, y, z) for x, z in P] + [(P[-1][0], y, H)]; b.poly(q[::-1] if s > 0 else q, wm)
        for y in np.linspace(ya, yb, 6): b.tube([(x, y, z + .03) for x, z in P], .05, 'Iron', 5)
        with b.at(T(0, ya - .02, H - .35)): window(b, Op(0, .5, 1.1, 1.1, 'circ'), 'Oculus', True, th=.1)
        sk['roof'] += [(-W / 2 + .8, 0, H, 'edge')]
    elif k == 'hanok':                                     # low stone-tiled roof with lifted corners
        o = .7; nx, ny = 14, 12; X0, X1, Y0, Y1 = -W / 2 - o, W / 2 + o, y0 - o, y1 + o; ze = eave + .02; hd = (Y1 - Y0) / 2; ym = (Y0 + Y1) / 2
        def z_(x, y):
            u = abs(x) / (W / 2 + o); v = abs(y - ym) / hd; return ze + 2.5 * (1 - v) ** 1.18 * (1 - max(0, u - .72) / .28 * .35) + .55 * (u ** 6) * v ** 1.5
        G_ = [[(X0 + (X1 - X0) * i / nx, Y0 + (Y1 - Y0) * j / ny) for i in range(nx + 1)] for j in range(ny + 1)]
        V = [(x, y, z_(x, y) + .12) for row in G_ for x, y in row]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
        for q in F: b.add([V[a] for a in q], [(0, 1, 2, 3)], rm, tint=.5)
        b.add([(x, y, z - .14) for x, y, z in V], [f[::-1] for f in F], 'WoodDark')
        nn = nx + 1; edge = [i for i in range(nx)] + [nx + j * nn for j in range(ny)] + [ny * nn + i for i in range(nx, 0, -1)] + [j * nn for j in range(ny, 0, -1)]
        for a, c in zip(edge, edge[1:] + edge[:1]):
            p, q = V[a], V[c]; b.quad((p[0], p[1], p[2] - .14), (q[0], q[1], q[2] - .14), q, p, 'TrimDark')
        for i in range(nx * 2 + 1):
            x = X0 + (X1 - X0) * i / (nx * 2); b.tube([(x, y, z_(x, y) + .15) for y in np.linspace(Y0, Y1, 13)], .055, rm, 5)
        b.tube([(x, ym, z_(x, ym) + .24 + .25 * (abs(x) / W * 2) ** 4) for x in np.linspace(X0, X1, 15)], .15, 'TrimDark', 8)
        for s in (-1, 1):
            b.poly([(s * W / 2, y0, eave - .1), (s * W / 2, y1, eave - .1), (s * W / 2, y1, z_(W / 2, y1)), (s * W / 2, ym, z_(W / 2, ym)), (s * W / 2, y0, z_(W / 2, y0))][::s], wm); b.tube([(s * X1, y, z_(X1, y) + .1) for y in np.linspace(Y0, Y1, 13)], .1, 'TrimDark', 6)
            for x in np.linspace(-W / 2, W / 2, round(W / .6)): b.bar((x, ym + s * (hd - o - .1), eave - .05), (x, ym + s * (hd - .08), z_(x, ym + s * hd) - .1), .1, .12, 'WoodDark')


def interior_shell(b, W, D, gf, th, sp):
    """Walk-in ground floor: floor, inner walls with openings left clear, beamed ceiling."""
    t = th + .02; x0, x1, y0, y1 = -W / 2 + t, W / 2 - t, -D / 2 + t, D / 2 - t; h = gf - .35; z = .16; pm = sp.get('inwall', 'Plaster')
    hole = sp.get('stairhole')                            # (x0,y0,x1,y1) opening down to a basement
    if hole:
        a, c, e, f = hole
        for q in ((x0, y0, x1, c), (x0, f, x1, y1), (x0, c, a, f), (e, c, x1, f)):
            if q[2] - q[0] > .01 and q[3] - q[1] > .01: b.quad((q[0], q[1], z), (q[2], q[1], z), (q[2], q[3], z), (q[0], q[3], z), 'WoodPlank', grain=(0, 1, 0))
    else: b.quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), sp.get('infloor', 'WoodPlank'), grain=(0, 1, 0))
    b.quad((x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h), 'WoodPlank')
    # inner faces reuse the outer openings, mirrored
    door = sp.get('_ops')
    for t_, ro, L, i in ((T(x0, y0), R(0), x1 - x0, 0), (T(x1, y0), R(90), y1 - y0, 1), (T(x1, y1), R(180), x1 - x0, 2), (T(x0, y1), R(270), y1 - y0, 3)):
        ops = [Op(o.x - t, o.z, o.w, o.h - .001 if o.z + o.h < h else h - o.z - .02, 'rect') for o in (sp.get('_front', []) if i == 0 else [])]
        with b.at(t_, ro):
            q = lambda xa, za, xb, zb: b.quad((xb, 0, za), (xa, 0, za), (xa, 0, zb), (xb, 0, zb), pm)
            x = 0
            for o in sorted(ops, key=lambda o: o.x):
                a, c = o.x - o.w / 2, o.x + o.w / 2; q(x, z, a, h)
                if o.z > z + .02: q(a, z, c, o.z)
                q(a, o.z + o.h, c, h); x = c
            q(x, z, L, h); b.box((L / 2, .03, z + .5), (L, .05, 1.0), 'WoodPainted_Green') if i in (1, 3) else None
            if i in (1, 3): b.box((L / 2, .04, z + 1.03), (L, .09, .07), 'WoodDark', .01)
            b.box((L / 2, .04, h - .08), (L, .1, .16), 'WoodDark')
    for x in np.linspace(x0 + .8, x1 - .8, max(3, round((x1 - x0) / 1.5))): b.box((x, (y0 + y1) / 2, h - .13), (.2, y1 - y0, .24), 'WoodDark', .012)
