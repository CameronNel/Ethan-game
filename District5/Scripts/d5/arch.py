"""Architectural parts and the building generator. Facade space: x along wall, -y outside, z up."""
from .core import *
from . import core_tiles
from .detail import *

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


def wall(b, L, z0, z1, ops, mat, th=.24, rmat=None, x0=0.0, rock=0.0, course=.4):
    ops = sorted(ops, key=lambda o: o.x); x = x0; blk = BLOCK.get(mat); amp = .009 if mat.startswith('Plaster') else .004 if mat.startswith('Brick') else 0.0; bk = .012 if blk else 0.0; fm = 'TrimDark' if blk else mat
    if blk: blockwork(b, L, max(z0, -.2), z1, ops, blk, x0, course, rock)
    q = lambda xa, za, xb, zb, zc, zd: b.quad((xa, bk, za), (xb, bk, zb), (xb, bk, zc), (xa, bk, zd), fm, tint=.5)
    s = (lambda xa, xb, za, zb: sheetwall(b, xa, xb, za, zb, mat, amp)) if amp else (lambda xa, xb, za, zb: q(xa, za, xb, za, zb, zb))
    for o in ops:
        a, c = o.x - o.w / 2, o.x + o.w / 2; dp = o.k.get('depth', th)
        if a - x > 1e-4: s(x, a, z0, z1)
        if o.kind != 'circ' and o.z - z0 > 1e-4: s(a, c, z0, o.z)
        elif o.kind == 'circ':
            for (xa, za), (xb, zb) in zip(o.bot, o.bot[1:]):
                if max(za, zb) - z0 > 1e-4: q(xa, z0, xb, z0, zb, za)
        zt = max(p[1] for p in o.top)
        if o.kind != 'rect':
            for (xa, za), (xb, zb) in zip(o.top, o.top[1:]):
                if zt - min(za, zb) > 1e-4: q(xa, za, xb, zb, zt, zt)
        if z1 - zt > 1e-4: s(a, c, zt, z1)
        lp = o.loop(); rm = rmat or (blk if blk else mat if not mat.startswith('Brick') else 'Trim')
        for i, p in enumerate(lp):
            r = lp[(i + 1) % len(lp)]; b.quad((p[0], 0, p[1]), (r[0], 0, r[1]), (r[0], dp, r[1]), (p[0], dp, p[1]), rm, tint=.4)
        if th > .25 and len(o.top) > 2:                       # arched head: close the corners on the room side too
            zt = max(p[1] for p in o.top) + .06
            for (xa, za), (xb, zb) in zip(o.top, o.top[1:]): b.quad((xb, th, zb), (xa, th, za), (xa, th, zt), (xb, th, zt), mat, tint=.5)
        x = c
    if L - x > 1e-4: s(x, L, z0, z1)


def wall_in(b, L, z0, z1, ops, mat, off):
    """Inside face of a wall: same openings, seen from the room side."""
    x = 0; q = lambda xa, za, xb, zb: b.quad((xb, off, za), (xa, off, za), (xa, off, zb), (xb, off, zb), mat) if xb - xa > 1e-3 and zb - za > 1e-3 else None
    for o in sorted(ops, key=lambda o: o.x):
        a, c = o.x - o.w / 2, o.x + o.w / 2; q(x, z0, a, z1); q(a, z0, c, o.z); q(a, o.z + o.h, c, z1); x = c
    q(x, z0, L, z1)


def trim_path(b, pts, tw, proj, mat, y=0.0, closed=False, side=1):
    """Moulded band beside a 2D path; the band sits on the left of travel."""
    if tw < 0: tw, side = -tw, -side
    pr = ARCHI(tw, proj) if tw >= .09 else [(0, 0), (0, proj * .7), (tw * .28, proj), (tw, proj), (tw, 0)]
    moulding(b, pts, pr, mat, y, closed, side)


# ------------------------------------------------------------------ windows
WIN = [
    dict(n='Sash', kind='rect', nx=2, nz=3, sur='flat'), dict(n='SashArch', kind='seg', nx=2, nz=3, sur='key'),
    dict(n='RoundFan', kind='round', nx=2, nz=3, sur='key', fan=1), dict(n='CasementShutter', kind='rect', nx=2, nz=4, sur='flat', shut=1),
    dict(n='Attic', kind='rect', nx=2, nz=2, sur='wood'), dict(n='Industrial', kind='seg', nx=5, nz=5, sur='none', frame='Iron'),
    dict(n='Oculus', kind='circ', nx=0, nz=0, sur='ringstone', spokes=8, frame='Brass'), dict(n='Lancets', kind='round', nx=2, nz=4, sur='key', col=1),
    dict(n='Leaded', kind='rect', nx=4, nz=5, sur='wood'), dict(n='Hooded', kind='rect', nx=2, nz=3, sur='hood'),
    dict(n='Lattice', kind='rect', nx=6, nz=7, sur='wood', frame='WoodDark'), dict(n='Barred', kind='seg', nx=2, nz=2, sur='flat', bars=1)]
WI = {w['n']: i for i, w in enumerate(WIN)}


def window(b, o, style, lit=False, frame='WoodPale', trim='Trim', th=.24, clear=False, flat=False):
    if th <= .1:                                          # mounted on a solid face: bring the glass in front of it
        with b.at(T(0, -(th * .72 + .05), 0)): return _window(b, o, style, lit, frame, trim, th, clear)
    return _window(b, o, style, lit, frame, trim, th, clear, flat)


def _window(b, o, style, lit, frame, trim, th, clear, flat=False):
    w = WIN[WI[style]] if isinstance(style, str) else WIN[style]; fm = w.get('frame', frame); y = th * .72; fw = .055; r = b.rnd; t = r.random(); solid = th <= .1 or flat; br = str(o.k.get('wallmat', '')).startswith('Brick')
    glass = 'Glass_Clear' if clear else ('Glass_Lit' if lit else 'Glass_Dark') if solid else 'Glass_Window'
    lp = o.loop(); x0, x1 = o.x - o.w / 2, o.x + o.w / 2; H = o.z + o.h; lim = o.zs if o.kind != 'rect' else H
    glazing(b, o, y + .02, w['nx'], w['nz'], glass)
    if not clear and not solid: room(b, o, max(th, y + .06), t); dressing(b, o, y + .06, t)
    trim_path(b, lp, fw, .07, fm, y + .05, closed=True); m = .026 if w['nx'] < 5 else .018; bb = lambda c, d: b.box(c, d, fm, .005)
    for i in range(1, w['nx']):
        x = x0 + o.w * i / w['nx']; mm = m * (1.8 if i * 2 == w['nx'] and w['nx'] < 5 else 1); bb((x, y, (o.z + o.ztop(x)) / 2), (mm, .045, o.ztop(x) - o.z))
    for i in range(1, w['nz'] + (o.kind != 'rect')):
        z = o.z + (lim - o.z) * i / w['nz']; mid = w['nz'] > 2 and i == (w['nz'] + 1) // 2; bb((o.x, y - (.012 if mid else 0), z), (o.w - .04, .06 if mid else .04, m * (2.0 if i == w['nz'] or mid else 1)))
    if o.kind != 'circ' and w['nx'] and w['nx'] < 5: bb((o.x, y, o.z + .075), (o.w - .08, .05, .06))
    if w.get('fan'):
        for a in (45, 90, 135): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); b.bar((o.x, y, o.zs), (o.x + c * o.w * .48, y, o.zs + s * o.w * .48), .028, .028, fm, .005, up=(0, 1, 0))
    if w.get('spokes'):
        zc = o.zs
        for i in range(w['spokes']): a = 2 * PI * i / w['spokes']; b.bar((o.x, y, zc), (o.x + math.cos(a) * o.w / 2, y, zc + math.sin(a) * o.w / 2), .03, .035, fm, .005, up=(0, 1, 0))
        with b.at(T(o.x, y - .02, zc), R(90, 'X')): b.lathe([(o.w * .12, -.05), (o.w * .12, .02), (o.w * .08, .05), (o.w * .04, .07), (0, .075)], 14, fm)
    if w.get('col'):
        with b.at(T(o.x, .06, o.z)): b.lathe([(.075, 0), (.075, .05), (.05, .09), (.045, .12), (.042, o.zs - o.z - .12), (.055, o.zs - o.z - .09), (.08, o.zs - o.z - .02), (.085, o.zs - o.z + .05)], 12, trim)
    if w.get('bars'):
        for i in range(1, 6): x = x0 + o.w * i / 6; b.cyl((x, .03, o.z), (x, .03, o.ztop(x)), .012, 'Iron', 6, cap=False)
        for q in (.25, .75): b.box((o.x, .03, o.z + o.h * q), (o.w, .022, .035), 'Iron', .004)
    if solid and o.kind == 'circ': trim_path(b, lp[::-1], .17, .07, trim, closed=True); return
    if o.kind != 'circ': sill(b, o, trim if trim != 'WoodDark' else 'WoodDark')
    sur = w['sur']; jamb = [(x0, o.z)] + o.top + [(x1, o.z)]; bm = {'BrickSoot': 'BrickSoot', 'BrickOchre': 'BrickOchre'}.get(o.k.get('wallmat'), 'BrickRed')
    if sur == 'wood' or trim == 'WoodDark':
        for q in (-1, 1): b.box((o.x + q * (o.w / 2 + .06), -.025, o.z + o.h / 2), (.12, .08, o.h + .02), 'WoodDark', .012)
        b.box((o.x, -.035, H + .07), (o.w + .34, .11, .15), 'WoodDark', .015)
    elif sur == 'ringstone': voussoirs(b, o, .2, trim, .05, full=True, sz=.26)
    elif sur == 'none' or (br and sur in ('key', 'flat')):          # brick openings: soldier bricks with a stone key
        if o.kind == 'rect': jack_arch(b, o, bm, .22, .006, n=round(o.w / .078) // 2 * 2 + 1, key=False); jack_arch(b, o, trim, .22, .03, n=1, key=False, over=-.42 * o.w) if sur != 'none' else None
        else:
            voussoirs(b, o, .23, bm, .006, .078, key=False)
            if sur != 'none': cx, cz, ra, a0, a1 = arch_of(o); pstone(b, [(o.x - .085, H - .03), (o.x + .085, H - .03), (o.x + .12, H + .3), (o.x - .12, H + .3)], trim, proj=.06, ch=.016)
    elif sur == 'flat': trim_path(b, jamb, .15, .055, trim); prism_x(b, [(.02, H + .15), (-.075, H + .15), (-.11, H + .19), (-.11, H + .225), (.02, H + .245)], x0 - .2, x1 + .2, trim)
    elif sur == 'hood':
        trim_path(b, jamb, .14, .05, trim); prism_x(b, [(.02, H + .2), (-.06, H + .2), (-.13, H + .27), (-.2, H + .29), (-.22, H + .3), (-.22, H + .35), (.02, H + .4)], x0 - .28, x1 + .28, trim)
        for q in (-1, 1): bracket(b, o.x + q * (o.w / 2 + .19), H + .24, .16, .34, trim, .1)
    elif sur == 'key': jambs(b, o, trim, w=(.16, .27)); voussoirs(b, o, .25, trim, .032, .2)
    if o.kind != 'circ' and not o.k.get('nostain'):                 # what decades of rain leave under a sill
        for q in (-1, 1): streak(b, o.x + q * (o.w / 2 + .02), o.z - .1, r.uniform(.25, .5), r.uniform(.5, 1.25), r.choice(('Stain_Drip', 'Stain_Dark')), -.026)
        if r.random() < .5: streak(b, o.x, o.z - .1, o.w, r.uniform(.3, .8), 'Stain_Drip', -.0255)
    if w.get('shut'):
        sm = o.k.get('shutter', 'WoodPainted_Green')
        for q in (-1, 1):
            sw = o.w * .48; an = r.choice((0, 0, r.uniform(4, 16))); hx_ = o.x + q * (o.w / 2 + .15)
            with b.at(T(hx_, -.07, o.z), R(-q * an), S(q, 1, 1)):
                h = o.h if o.kind == 'rect' else o.zs - o.z
                for x_, d_ in ((.035, .07), (sw - .035, .07)): b.box((x_, 0, h / 2), (d_, .042, h), sm, .006)
                for k in (.03, .5, .97): b.box((sw / 2, 0, h * k), (sw - .12, .038, .085), sm, .005)
                n = max(5, round(h / .085)); gone = r.randrange(n) if r.random() < .25 else -1
                for k in range(n):
                    z = h * (.055 + .89 * (k + .5) / n)
                    if abs(z - h / 2) < .06 or k == gone: continue
                    with b.at(T(sw / 2, 0, z), R(-32, 'X')): b.box((0, 0, 0), (sw - .13, .055, .011), sm)
                for k in (.12, .88): b.box((.05, -.026, h * k), (.16, .012, .035), 'Iron'); b.cyl((0, -.005, h * k - .05), (0, -.005, h * k + .05), .013, 'Iron', 6)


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
    x0, x1 = o.x - o.w / 2, o.x + o.w / 2; H = o.z + o.h; dp = o.k.get('depth', th); r = b.rnd; yl = dp - .06 if dp > th + .01 else th * .7; k = r.random()
    if o.kind == 'round': jambs(b, o, trim, w=(.26, .42), proj=.045, h=.36); voussoirs(b, o, .36, trim, .06, .28); [prism_x(b, [(.02, o.zs - .09), (-.07, o.zs - .09), (-.1, o.zs - .03), (-.1, o.zs + .05), (.02, o.zs + .06)], *sorted((o.x + s * o.w / 2, o.x + s * (o.w / 2 + .46))), trim) for s in (-1, 1)]
    elif o.kind == 'seg': jambs(b, o, trim, w=(.22, .36), proj=.04); voussoirs(b, o, .32, trim, .05, .24)
    else: trim_path(b, [(x0, o.z)] + o.top + [(x1, o.z)], .19, .075, trim)
    dh = o.zs - o.z if o.kind != 'rect' else o.h * .82
    if o.kind != 'rect' or o.h > 2.4:
        b.box((o.x, yl, o.z + dh + .045), (o.w, .11, .09), 'WoodPale' if mat != 'WoodPale' else mat, .012)
        pts = [(x0, o.z + dh + .08)] + [(x1, o.z + dh + .08)] + [(p[0], p[1]) for p in o.top[::-1]]
        b.add([(p[0], yl + .02, p[1]) for p in pts], [tuple(range(len(pts)))], 'Glass_Lit', uvs=[[((p[0] - x0) / o.w, .4) for p in pts]])
        if o.kind == 'round':
            for a in np.linspace(0, 180, 7)[1:-1]: c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); b.bar((o.x + c * .16, yl, o.zs + .09 + s * .1), (o.x + c * o.w * .5, yl, o.zs + s * o.w * .5), .022, .035, 'WoodPale', .004, up=(0, 1, 0))
            moulding(b, [(o.x + .2 * math.cos(a), o.zs + .09 + .13 * math.sin(a)) for a in np.linspace(PI, 0, 9)], [(0, 0), (0, .03), (.025, .03), (.025, 0)], 'WoodPale', yl)
        else:
            for i in range(1, 4): x = x0 + o.w * i / 4; b.box((x, yl, (o.z + dh + o.ztop(x)) / 2), (.025, .04, o.ztop(x) - o.z - dh), 'WoodPale')
        trim_path(b, [(x0, o.z + dh + .09)] + o.top + [(x1, o.z + dh + .09)], -.045, .05, 'WoodPale', yl + .02)
    else: dh = o.h
    if leaf:
        if style == 'Double':
            with b.at(T(x0 + .01, yl, o.z)): door_leaf(b, o.w / 2 - .015, dh, style, mat)
            with b.at(T(x1 - .01, yl, o.z), S(-1, 1, 1)): door_leaf(b, o.w / 2 - .015, dh, style, mat)
        else:
            with b.at(T(x0 + .01, yl, o.z)): door_leaf(b, o.w - .02, dh, style, mat)
    if dp > .4:                                                      # panelled sides and a stone floor: deep enough to hide in
        for s in (-1, 1):
            xx = o.x + s * o.w / 2
            for za, zb in ((.12, dh * .42), (dh * .5, dh * .97)):
                with b.at(T(xx, dp / 2 - .02, o.z + (za + zb) / 2), R(90 if s < 0 else -90)): trim_path(b, [(-dp * .3, -(zb - za) / 2), (-dp * .3, (zb - za) / 2), (dp * .3, (zb - za) / 2), (dp * .3, -(zb - za) / 2)], -.05, .02, mat, 0, closed=True)
        b.box((o.x, dp / 2, o.z - .03), (o.w, dp, .07), trim, .008)
        b.cyl((x1 - .17, dp - .1, o.z + 1.42), (x1 - .17, dp - .1, o.z + 1.43), .01, 'Brass', 6)
    for i in range(steps): worn_step(b, o.x, -.42 - .3 * i, .02, o.z - .0 - .16 * i, o.w + .5 + .3 * i, .2, trim)
    if hood:
        if k < .45:                                                  # pediment on brackets
            hw = o.w / 2 + .42; z = H + .3; prism_x(b, [(.02, z), (-.1, z), (-.2, z + .07), (-.32, z + .09), (-.34, z + .1), (-.34, z + .15), (.02, z + .16)], o.x - hw, o.x + hw, trim)
            for s in (-1, 1): b.bar((o.x + s * hw, -.15, z + .18), (o.x + s * .02, -.15, z + .18 + hw * .42), .34, .1, trim, .015)
            b.add([(o.x - hw + .1, -.06, z + .16), (o.x + hw - .1, -.06, z + .16), (o.x, -.06, z + .16 + hw * .4)], [(0, 1, 2)], trim)
            with b.at(T(o.x, -.08, z + .3), R(90, 'X')): b.lathe([(.11, 0), (.12, .02), (.08, .03), (.05, .05), (0, .06)], 12, trim)
        else:
            z = H + .24; prism_x(b, [(.02, z), (-.12, z), (-.2, z + .06), (-.36, z + .08), (-.4, z + .1), (-.4, z + .16), (-.36, z + .18), (.02, z + .24)], o.x - o.w / 2 - .36, o.x + o.w / 2 + .36, trim); streak(b, o.x, z, o.w + .5, .3, 'Stain_Dark', -.03)
        for q in (-1, 1): bracket(b, o.x + q * (o.w / 2 + .27), H + .3 if k < .45 else H + .25, .26, .46, trim, .13)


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
    stone_ring(b, [(o, z + h) for o, h in CORNICE[kind]], poly, mat)
    if dentil:
        o, zz, s = {'classic': (.17, -.28, .24), 'simple': (.1, -.12, .22), 'heavy': (.3, -.36, .6)}[kind]
        for i in range(len(poly)):
            a, c = Vector(poly[i]), Vector(poly[(i + 1) % len(poly)]); d = c - a; L = d.length; n = int(L / s); d.normalize()
            with b.at(T(a.x, a.y, 0), R(math.degrees(math.atan2(d.y, d.x)))):
                if sides is None or i in sides:
                    for k in range(n):
                        x = L * (k + .5) / n
                        if kind == 'heavy': bracket(b, x, z - .24, .38, .5, mat, .16)
                        elif b.rnd.random() > .03: b.box((x, -o * .6, z + zz), (s * .55, o * 1.2, .13), mat, .008)
                x = 0
                while x < L - .6:                                    # soot and rain marks in the shelter of the ledge
                    w = b.rnd.uniform(.8, 2.2); b.rnd.random() < .7 and x + w < L and streak(b, x + w / 2, z + CORNICE[kind][0][1] + .02, w, b.rnd.uniform(.5, 1.6), b.rnd.choice(('Stain_Dark', 'Stain_Drip')), -.027); x += w * .9


def quoins(b, x, y, z0, z1, sx, sy, mat='Trim', s=.36):
    z = z0; i = 0; r = b.rnd
    while z + s * .6 < z1:
        h = min(s * r.uniform(.92, 1.08), z1 - z); a, c = (.54, .32) if i % 2 else (.32, .54); g = r.uniform(-.006, .006)
        b.box((x - sx * (a / 2 - .035 - g), y - sy * (c / 2 - .035 - g), z + h / 2), (a, c, h - .01), mat, .02 if r.random() < .8 else .045); z += h; i += 1


def blob(b, x, z, rx, rz, n=15, j=.28):
    a0 = b.rnd.uniform(0, 6); return [(x + rx * math.cos(a) * k, z + rz * math.sin(a) * k) for a in np.linspace(0, 2 * PI, n + 1)[:-1] for k in (1 + b.rnd.uniform(-j, j),)]


def broken_plaster(b, x, z, rx, rz, under='Brick'):
    """Fallen render: the brick beneath, laid a course at a time, with a raised torn edge."""
    P = blob(b, x, z, rx, rz, 22, .22); b.add([(x, -.016, z)] + [(p[0], -.016, p[1]) for p in P], [(0, 1 + i, 1 + (i + 1) % len(P)) for i in range(len(P))], 'TrimDark'); moulding(b, P[::-1], [(-.01, 0), (-.006, .024), (.01, .026), (.035, .012), (.05, 0)], 'Plaster', 0, closed=True); bh = .075; bw = .225; r = b.rnd
    def inside(px, pz):
        c = False
        for (xa, za), (xb, zb) in zip(P, P[1:] + P[:1]):
            if (za > pz) != (zb > pz) and px < (xb - xa) * (pz - za) / (zb - za) + xa: c = not c
        return c
    for k in range(int(-rz * 1.3 / bh) - 1, int(rz * 1.3 / bh) + 2):
        for j in range(int(-rx * 1.3 / bw) - 1, int(rx * 1.3 / bw) + 2):
            cx, cz = x + (j + .5 * (k % 2)) * bw, z + k * bh
            if all(inside(cx + p, cz + q) for p in (-bw * .45, bw * .45) for q in (-bh * .45, bh * .45)): stone(b, cx - bw / 2, cx + bw / 2, cz - bh / 2, cz + bh / 2, 'BrickRed' if under == 'Brick' else 'StoneBlockDark', -.014, proj=r.uniform(.0, .008), ch=.006, back=.01, chip=.2)


def repairs(b, L, z0, z1, ops, plaster, amt):
    """Wear pass for one facade band: torn plaster, board patches, iron ties, stains stay clear of openings."""
    r = b.rnd
    sh = 0 if not any(o.k.get('wide') for o in ops) else .62
    free = lambda x, z, rx, rz: rx < x < L - rx and z0 + rz + .15 < z < z1 - rz - .15 and not any(abs(x - o.x) < o.w / 2 * (1 + sh * 1.6) + rx + .22 and o.z - rz - .2 < z < o.z + o.h + rz + .25 for o in ops)
    for _ in range(int(L * amt)):
        for t in range(12):
            rx, rz = r.uniform(.2, .55), r.uniform(.15, .45); x, z = r.uniform(0, L), r.uniform(z0, z1)
            if not free(x, z, rx * 1.25, rz * 1.25): continue
            k = r.random()
            if plaster and k < .45: broken_plaster(b, x, z, rx, rz, r.choice(['Brick', 'Brick', 'Rubble']))
            elif k < .87:
                for i in range(3): b.box((x + r.uniform(-.04, .04), -.02, z - .17 + i * .17), (rx * 1.6 + r.uniform(-.1, .1), .035, .15), 'WoodPlank', .004)
            else:
                with b.at(T(x, -.03, z), R(r.choice([20, -25, 0]), 'Y')): b.bar((0, 0, -.32), (0, 0, .32), .03, .08, 'Iron', up=(0, 1, 0)); b.cyl((0, -.035, 0), (0, .02, 0), .06, 'Iron', 8)
            break


def downpipe(b, x, z0, z1, mat='Iron', r=.055):
    b.pipe([(x, -.12, z1), (x, -.12, z0 + .25), (x, -.35, z0 + .08)], r, mat, n=10, bend=.12)
    with b.at(T(x, -.13, z1)): loft(b, [[(-.08, -.07, 0), (.08, -.07, 0), (.08, .07, 0), (-.08, .07, 0)], [(-.17, -.12, .16), (.17, -.12, .16), (.17, .1, .16), (-.17, .1, .16)], [(-.19, -.14, .18), (.19, -.14, .18), (.19, .1, .18), (-.19, .1, .18)], [(-.19, -.14, .27), (.19, -.14, .27), (.19, .1, .27), (-.19, .1, .27)]], mat)
    for z in np.arange(z0 + 1, z1, 1.9): b.box((x, -.06, z), (r * 3.4, .16, .05), mat, .006); b.cyl((x, -.12, z - .06), (x, -.12, z + .06), r * 1.28, mat, 12); b.rnd.random() < .5 and streak(b, x + .04, z, .3, b.rnd.uniform(.5, 1.0), 'Stain_Rust', -.028)


def glass_pipe(b, pts, r=.06, supports=True):
    """Clean-water main: clear glass with visible water, brass collars, wall brackets."""
    b.pipe(pts, r, 'Glass_Pipe', n=10, fmat='Brass', bend=r * 3); b.pipe(pts, r * .62, 'PipeWater', n=8, flange=False, bend=r * 3)
    for p, q in zip(pts, pts[1:]):
        p, q = Vector(p), Vector(q); L = (q - p).length; k = int(L / 1.5)
        for i in range(k):
            c = p.lerp(q, (i + .5) / k); d = (q - p).normalized(); b.cyl(c - d * .05, c + d * .05, r * 1.35, 'Brass', 10)
            if supports and abs(d.z) < .5: b.box((c.x, c.y / 2, c.z), (.05, abs(c.y), .05), 'Iron')


def shopfront(b, L, h, mat, x0=0.0, lit=True, door_x=None, clear=False, awning=None, leaf=True, th=.24, style=0, wallmat='Ashlar'):
    """One of fifteen shopfronts filling wall x0..x0+L, 0..h. Returns the wall openings (door first) and sockets."""
    dpos, bay, (pn, nz), top, rk, pk, fk, aw = SHOPS[style % 15]; dw = 1.15 if style != 11 else 1.9; r = b.rnd; sk = {}; fz = h - .78; ge = .55; gl = 'Glass_Clear' if clear else 'Glass_Window'; twin = dpos == 't'
    dx = door_x if door_x is not None else {'c': x0 + L / 2, 'l': x0 + .32 + dw / 2 + .25, 'r': x0 + L - .32 - dw / 2 - .25, 't': x0 + .32 + dw / 2 + .25}[dpos]; doors = [dx] + ([x0 + L - .32 - dw / 2 - .25] if twin and not clear else []); deep = .95 if bay == 'lobby' and not clear else (.62 if not clear else th)
    ops = [Op(q, .16, dw, 2.55, depth=deep) for q in doors]; ed = sorted(doors); lim = [x0 + .32] + [e for q in ed for e in (q - dw / 2 - .3, q + dw / 2 + .3)] + [x0 + L - .32]; bays = [(a, c) for a, c in zip(lim[::2], lim[1::2]) if c - a > .7]; z0 = .75 if rk != 'grille' else .5; z1 = fz - .2; trim_ = 'WoodDark' if pk == 'post' else mat
    if style == 12: z0 = .9
    out = []
    for a, c in bays:
        w = c - a
        if bay in ('arch', 'seg', 'round') and w > 1.0:
            n = max(1, round(w / (1.35 if bay != 'seg' else 1.8))); s = w / n; kd = 'seg' if bay == 'seg' else 'round'
            for i in range(n): out.append((Op(a + s * (i + .5), z0, s - (.34 if bay != 'round' else .22), z1 - z0, kd), a + s * i, a + s * (i + 1)))
        elif bay == 'moon': q = min(w - .3, z1 - z0 - .05); out.append((Op((a + c) / 2, (z0 + z1 - q) / 2 + .02, q, q, 'circ'), a, c))
        else: out.append((Op((a + c) / 2, z0, w, z1 - z0), a, c))
    ops += [q[0] for q in out]; t = r.random()
    for o, a, c in out:
        w = o.w; A, C = o.x - w / 2, o.x + w / 2; nx = max(1, round(w * pn)) if pn else 1; y = .1; tl = z1 - .5 if top and o.kind == 'rect' else z1
        if o.kind == 'circ':
            glazing(b, o, y, 0, 0, gl); trim_path(b, o.loop()[::-1], .16, .07, trim_, -.01, closed=True)
            for q in (-.32, 0, .32): b.box((o.x + q * w, y - .02, o.zs), (.03, .04, w * math.sqrt(1 - 4 * q * q)), 'WoodDark', .004); b.box((o.x, y - .02, o.zs + q * w), (w * math.sqrt(1 - 4 * q * q), .04, .03), 'WoodDark', .004)
            b.box((o.x, y - .02, o.zs), (.32 * w, .05, .32 * w), 'WoodDark') if False else None
        elif o.kind in ('round', 'seg'):
            glazing(b, o, y, nx, nz, gl); trim_path(b, o.loop(), .06, .08, mat, y + .04, closed=True)
            for i in range(1, nx): x = A + w * i / nx; b.box((x, y - .01, (o.z + o.ztop(x)) / 2), (.03, .05, o.ztop(x) - o.z), mat, .005)
            for i in range(1, nz + 1): b.box((o.x, y - .01, o.z + (o.zs - o.z) * i / nz), (w - .06, .05, .035), mat, .005)
            if o.kind == 'round': [b.bar((o.x, y, o.zs), (o.x + math.cos(q) * w * .48, y, o.zs + math.sin(q) * w * .48), .026, .03, mat, .004, up=(0, 1, 0)) for q in (PI / 4, PI / 2, 3 * PI / 4)]
            if rk == 'stone': voussoirs(b, o, .26, 'Trim', .05, .2); jambs(b, o, 'Trim', w=(.12, .17), proj=.03)
            else: trim_path(b, [(A, o.z)] + o.top + [(C, o.z)], .1, .06, mat)
        elif bay in ('bow', 'cant'):
            d = .42 if bay == 'bow' else .5; K = max(4, round(w * 2)) if bay == 'bow' else 3; P = [(A + w * i / K, -d * math.sin(PI * i / K) ** .8) for i in range(K + 1)] if bay == 'bow' else [(A, 0), (A + .35, -d), (C - .35, -d), (C, 0)]
            for (xa, ya), (xb, yb) in zip(P, P[1:]):
                q = math.hypot(xb - xa, yb - ya); m = max(1, round(q * pn)) if bay == 'cant' else 2
                with b.at(T(xa, ya, 0), R(math.degrees(math.atan2(yb - ya, xb - xa)))): pane_field(b, 0, q, z0, z1, .02, m, nz, gl); bars_grid(b, 0, q, z0, z1, 0, m, nz, mat, .026); b.box((q / 2, .0, z0 / 2), (q, .05, z0), mat); trim_path(b, [(.09, .14), (.09, z0 - .12), (q - .09, z0 - .12), (q - .09, .14)], -.04, .02, mat, -.025, closed=True) if q > .4 else None
            b.ring([(0, z0 - .05), (.05, z0 - .04), (.07, z0 + .01), (.02, z0 + .03), (0, z0 + .03)], P, mat, closed=False); b.ring([(0, z1 - .06), (.05, z1), (.1, z1 + .04), (.12, z1 + .1), (0, z1 + .13)], P, mat, closed=False)
            b.poly([(p[0], p[1] - (.1 if 0 < i < len(P) - 1 else 0), z1 + .12) for i, p in enumerate(P)], 'Steel'); b.poly([(p[0], p[1], .02) for p in P][::-1], mat)
            if not clear: goods(b, A + .1, C - .1, -.02, z0, t); continue
        else:
            pane_field(b, A, C, z0, tl, y, nx, nz, gl); bars_grid(b, A, C, z0, tl, y - .01, nx, nz, trim_ if pk != 'iron' else 'Iron', .03 if pn < 5 else .014)
            if top:
                k = max(2, round(w / (.28 if top == 'small' else .62))); pane_field(b, A, C, tl, z1, y, k, 1, gl); bars_grid(b, A, C, tl, z1, y - .01, k, 1, trim_ if pk != 'iron' else 'Iron', .026); b.box((o.x, y - .03, tl), (w, .1, .07), trim_ if pk != 'iron' else 'Iron', .01)
        if bay == 'counter':                                       # drop-leaf counter below, shutter propped up above
            b.box((o.x, -.32, z0 + .02), (w, .62, .06), 'WoodPlank', .008); [iron_bracket(b, o.x + s * w * .4, z0 - .02, .5, .4) for s in (-1, 1)]
            with b.at(T(o.x, -.06, z1 + .02), R(-14, 'X')): [b.box((-w / 2 + w * (i + .5) / 7, -.5, 0), (w / 7 - .01, 1.0, .035), mat, .005) for i in range(7)]; [b.box((0, q, .03), (w - .1, .08, .03), 'WoodDark', .004) for q in (-.2, -.8)]
            [b.cyl((o.x + s * w * .42, -.3, z0 + .05), (o.x + s * w * .42, -.95, z1 - .2), .014, 'Iron', 6) for s in (-1, 1)]
            for _ in range(5):
                with b.at(T(r.uniform(A + .2, C - .2), -.35 + r.uniform(-.12, .12), z0 + .05)): b.lathe([(.08, 0), (.12, .05), (.13, .12), (.12, .12), (.1, .05), (0, .03)], 12, r.choice(('Ceramic', 'Terracotta', 'Copper')))
        if o.kind != 'circ': riser(b, a, c, z0 - .08, rk, mat); b.box(((a + c) / 2, -.06, z0 - .03), (c - a + .04, .26, .09), mat if rk != 'stone' else 'Trim', .015)
        else: riser(b, a, c, .5, rk, mat)
        if not clear: goods(b, A + .02, C - .02, .17, o.z + (.1 if o.kind == 'circ' else 0), t, 2 if o.kind != 'circ' else 1)
    # doors
    for q in doors:
        yl = deep - .1 if not clear else .16
        if leaf:
            for s in ((1, -1) if dw > 1.5 else (1,)):
                with b.at(T(q - s * (dw / 2 - .01), yl, .16), S(s, 1, 1)): door_leaf(b, dw / (2 if dw > 1.5 else 1) - .02, 2.12, 'Plank' if style in (5, 11) else 'Lattice' if style == 12 else 'GlazedShop', mat)
        b.box((q, yl, 2.34), (dw, .08, .09), mat, .01); b.quad((q - dw / 2, yl + .01, 2.38), (q + dw / 2, yl + .01, 2.38), (q + dw / 2, yl + .01, 2.71), (q - dw / 2, yl + .01, 2.71), 'Glass_Lit', uvs=[[(0, .3), (1, .3), (1, .6), (0, .6)]])
        for s in (-1, 1): b.box((q + s * (dw / 2 + .16), -.03, fz / 2), (.3, .12, fz), mat if pk not in ('stone', 'post') else 'Trim' if pk == 'stone' else 'WoodDark', .012)
        worn_step(b, q, -.42, .02, .16, dw + .5, .24, 'Trim'); b.box((q, deep / 2, .13), (dw, deep, .07), 'Trim', .006)
        if deep > .4: [riser_side(b, q + s * dw / 2, deep, s, mat) for s in (-1, 1)]
        if fz > 2.86: b.box((q, -.02, (2.71 + fz) / 2 + .03), (dw + .1, .1, fz - 2.66), mat if pk != 'stone' else 'Trim', .01)
    ps = sorted({round(v, 3) for v in [x0 + .14, x0 + L - .14] + [q + s * (dw / 2 + .16) for q in doors for s in (-1, 1)]})
    for x in ps: pilaster(b, x, fz, pk, mat)
    if pk == 'post':
        for x in (x0 + .14, x0 + L - .14): s = 1 if x < x0 + L / 2 else -1; b.tube([(x + s * .1, -.1, fz - .75), (x + s * .2, -.1, fz - .35), (x + s * .55, -.1, fz - .06)], .06, 'WoodDark', 6)
    # fascia
    X = x0 + L / 2; fm = {'stone': 'Trim', 'pent': 'WoodDark'}.get(fk, mat); b.box((X, -.1, fz + .29), (L, .2, .58), fm, .015); b.box((X, -.205, fz + .29), (L - .5, .03, .42), 'Fascia', .008); trim_path(b, [(x0 + .22, fz + .06), (x0 + .22, fz + .52), (x0 + L - .22, fz + .52), (x0 + L - .22, fz + .06)], -.045, .03, 'SignGold' if fk in ('curve', 'crest') else fm, -.2, closed=True)
    b.box((X, -.14, fz), (L + .04, .28, .05), fm, .01); prism_x(b, [(.0, fz + .56), (-.22, fz + .56), (-.27, fz + .6), (-.34, fz + .62), (-.38, fz + .66), (-.4, fz + .67), (-.4, fz + .71), (0, fz + .74)], x0 - .06, x0 + L + .06, fm)
    for x in (x0 + .14, x0 + L - .14): bracket(b, x, fz + .57, .36, .58, fm, .2)
    zt = fz + .72
    if fk == 'peds': [(b.bar((p + s * .95, -.2, zt), (p + s * .02, -.2, zt + .3), .3, .09, fm, .012), b.add([(p - .8, -.12, zt), (p + .8, -.12, zt), (p, -.12, zt + .26)], [(0, 1, 2)], fm)) for p in doors for s in (-1, 1)]
    elif fk == 'pedc': [b.bar((X + s * L * .5, -.2, zt), (X + s * .02, -.2, zt + .5), .34, .1, fm, .015) for s in (-1, 1)]; b.add([(X - L * .47, -.1, zt), (X + L * .47, -.1, zt), (X, -.1, zt + .44)], [(0, 1, 2)], fm)
    elif fk == 'curve': rr = L * .22; pts = [(X + rr * math.cos(a), zt + rr * .55 * math.sin(a)) for a in np.linspace(PI, 0, 15)]; b.add([(p, -.13, q) for p, q in pts[::-1]], [tuple(range(15))], fm); trim_path(b, pts, .1, .2, fm, -.08); b.sphere((X, -.18, zt + rr * .25), .11, 'SignGold', 14, 8, .9)
    elif fk == 'crest':
        for i in range(round(L / .34)): x = x0 + L * (i + .5) / round(L / .34); b.tube([(x + .11 * math.cos(a), -.32, zt + .1 + .11 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)[:-1]], .011, 'Iron', 5, closed=True); b.cyl((x + .17, -.32, zt), (x + .17, -.32, zt + .3), .011, 'Iron', 5); b.sphere((x + .17, -.32, zt + .31), .022, 'Brass', 6, 4)
    elif fk == 'pent': tiles(b, (x0 - .1, -.95, fz + .4), (x0 + L + .1, -.95, fz + .4), (x0 + L + .1, -.02, fz + .95), (x0 - .1, -.02, fz + .95), 'ClayTile', .22, .28, .018, .03); b.poly([(x0 - .1, -.95, fz + .39), (x0 - .1, -.02, fz + .94), (x0 + L + .1, -.02, fz + .94), (x0 + L + .1, -.95, fz + .39)], 'WoodDark'); [b.bar((x, -.02, fz - .1), (x, -.85, fz + .38), .08, .1, 'WoodDark', .01) for x in np.linspace(x0 + .1, x0 + L - .1, max(3, round(L / 1.6)))]
    sk['fascia'] = (X, -.226, fz + .29, L - .6)
    if aw == 'glass':
        for i in range(max(3, round(L / .8))): n = max(3, round(L / .8)); xa, xb = x0 + L * i / n, x0 + L * (i + 1) / n; b.sheet([(xa, -1.25, fz - .18), (xb, -1.25, fz - .18), (xb, -.05, fz + .1), (xa, -.05, fz + .1)], 'Glass_Clear', .008); b.bar((xa, -.03, fz + .1), (xa, -1.27, fz - .18), .03, .045, 'Iron', .005); i % 2 == 0 and b.tube([(xa, -.05, fz - .5), (xa, -.45, fz - .32), (xa, -.9, fz - .13)], .014, 'Iron', 5)
        b.bar((x0, -1.26, fz - .18), (x0 + L, -1.26, fz - .18), .04, .06, 'Iron', .006); [b.sphere((x, -1.27, fz - .23), .022, 'Iron', 6, 4) for x in np.linspace(x0 + .1, x0 + L - .1, round(L / .25))]
    elif awning and aw: awn(b, x0 + .35, x0 + L - .35, fz - .06, awning)
    return ops, sk


def awn(b, x0, x1, z, cols, d=1.25, drop=.62):
    """canvas awning that sags a little between its arms"""
    n = max(3, round((x1 - x0) / .36)); w = (x1 - x0) / n; K = 5; r = b.rnd; ph = r.uniform(0, 6); pr = lambda x, t: (-.05 - (d - .05) * t, z - drop * t ** 1.12 - .05 * math.sin(PI * t) * (1 + .5 * math.sin(x * 2.1 + ph)) + .012 * math.sin(x * 9 + ph) * t)
    for i in range(n):
        m = cols[i % 2]; a, c = x0 + i * w, x0 + (i + 1) * w
        for off, fl in ((0, 1), (-.008, 0)):
            V = [(x, pr(x, k / K)[0], pr(x, k / K)[1] + off) for k in range(K + 1) for x in (a, c)]; b.add(V, [((2 * k + 2, 2 * k + 3, 2 * k + 1, 2 * k) if fl else (2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2)) for k in range(K)], m, smooth=True, tint=.4 + .2 * (i % 2))
        y, _ = pr(a, 1); za, zc = pr(a, 1)[1], pr(c, 1)[1]; e = [(a, za), (a, za - .14), (a + w * .25, za - .2), (a + w * .5, za - .225), (a + w * .75, zc - .2), (c, zc - .14), (c, zc)]; b.poly([(p, y, q) for p, q in e], m); b.poly([(p, y + .008, q) for p, q in e][::-1], m)
    b.cyl((x0, -d + .02, z - drop - .02), (x1, -d + .02, z - drop - .02), .022, 'Iron', 8)
    for x in (x0 + .05, x1 - .05): b.bar((x, -.02, z - drop - .25), (x, -d + .03, z - drop - .03), .025, .025, 'Iron', .004); b.sphere((x, -d + .02, z - drop - .02), .035, 'Brass', 8, 5)


def hang_sign(b, z, mat='WoodDark'):
    b.bar((0, 0, z), (0, -1.05, z), .035, .035, 'Iron'); iron_bracket(b, 0, z - .02, .7, .5)


# ------------------------------------------------------------------ chimneys / roof pieces
def chimney(b, x, y, z, style=0, h=1.9):
    with b.at(T(x, y, z)):
        if style in (0, 1, 2):
            m = ('BrickRed', 'StoneBlockDark', 'BrickSoot')[style]; w, d = ((.95, .6), (.8, .8), (1.5, .6))[style]
            if style == 1:
                b.box((0, 0, h / 2 - .3), (w - .02, d - .02, h + .58), 'TrimDark')
                for t, ro, L in ((T(-w / 2, -d / 2), R(0), w), (T(w / 2, -d / 2), R(90), d), (T(w / 2, d / 2), R(180), w), (T(-w / 2, d / 2), R(270), d)):
                    with b.at(t, ro): blockwork(b, L, -.6, h, [], m, course=.27, lo=.25, hi=.5, rock=.012)
            else: bricks(b, w, d, -.6, h, m)
            stone_ring(b, [(0, h - .32), (.07, h - .26), (.07, h - .16), (.12, h - .1), (.12, h), (0, h + .01)], rect(w, d), 'Trim', .5); b.box((0, 0, h - .02), (w, d, .06), 'TrimDark', .01)
            b.ring([(.0, -.02), (.05, -.02), (.05, .015), (.012, .03), (.012, .16), (0, .165)], rect(w, d), 'Steel')          # lead flashing
            for q in np.linspace(-w / 2 + .24, w / 2 - .24, max(1, round(w / .45))):
                g = b.rnd.uniform(.85, 1.15)
                with b.at(T(q, 0, h), R(b.rnd.uniform(-2.5, 2.5), 'X')): b.lathe([(.13, 0), (.15, .06), (.11, .1), (.1, .42 * g), (.14, .47 * g), (.14, .52 * g), (.09, .52 * g), (.08, .3 * g)], 14, 'Terracotta'); b.cyl((0, 0, .28), (0, 0, .3), .085, 'Soot', 10)
        elif style == 3:                               # tall iron stack
            H = h * 1.9; b.lathe([(.34, -.3), (.34, .12), (.27, .2), (.24, H - .5), (.24, H - .3), (.34, H - .2), (.36, H), (.3, H), (.22, H - .3)], 20, 'Rust'); b.cyl((0, 0, H - .32), (0, 0, H - .3), .23, 'Soot', 12)
            for q in (.3, .6, .85): b.lathe([(.25, H * q - .04), (.285, H * q - .04), (.285, H * q + .04), (.25, H * q + .04)], 20, 'Iron'); [b.sphere((.29 * math.cos(a), .29 * math.sin(a), H * q), .014, 'Iron', 6, 4) for a in np.linspace(0, 2 * PI, 13)[:-1]]
            for a in (0, 2.1, 4.2): b.cyl((.25 * math.cos(a), .25 * math.sin(a), H * .85), (1.0 * math.cos(a), 1.0 * math.sin(a), .02), .006, 'Iron', 4)
        else:                                          # copper cowl
            b.lathe([(.22, -.2), (.22, h * .6), (.18, h * .65), (.18, h * .8), (0, h * .8)], 16, 'Copper')
            for i in range(4): a = i * PI / 2; b.cyl((.16 * math.cos(a), .16 * math.sin(a), h * .78), (.16 * math.cos(a), .16 * math.sin(a), h), .015, 'Iron', 5)
            b.lathe([(0, h * .97), (.34, h * .97), (.36, h), (.2, h + .14), (.05, h + .22), (.03, h + .34), (0, h + .36)], 16, 'Verdigris')


CUTS = []                                                                    # broken parapet corners made so far, for checking


def parapet(b, poly, z, h=.42, mat='Ashlar', cap='Trim', t=.26, open_sides=()):
    n = len(poly); blk = BLOCK.get(mat)
    for i in range(n):
        if i in open_sides: continue
        a, c = Vector(poly[i]), Vector(poly[(i + 1) % n]); d = (c - a); L = d.length; an = math.degrees(math.atan2(d.y, d.x))
        with b.at(T(a.x, a.y, z), R(an)):
            e = i % 2; k = 2 * t if e else 0; g = .012 if blk else 0.0; q_ = random.Random(int(L * 977 + abs(a.x) * 131 + i * 7 + b.nv % 1009)); cut = q_.uniform(.5, .85) if blk and not e and L > 6 and q_.random() < .4 else 0; full, L = L, L - cut
            b.box((L / 2, t / 2, h / 2 - .1), (L - k - (0 if e else 2 * g), t - 2 * g, h + .2), 'TrimDark' if blk else mat)
            if cut:                                                          # a corner that has come down: stump, loose stones still up there, the rest on the roof
                CUTS.append((round(L, 1), i)); b.box((L + cut / 2, t / 2, h * .13 - .1), (cut - .01, t - .02, h * .26 + .2), blk, .02)
                for q in range(3):
                    w_ = q_.uniform(.14, .24)
                    with b.at(T(L + cut * (q + .5) / 3, t / 2 + q_.uniform(-.02, .02), h * .26 + (.2 - .06 * q) * .5), R(q_.uniform(-14, 14)), R(q_.uniform(-7, 7), 'Y')): b.box((0, 0, 0), (w_, t * q_.uniform(.7, .95), .2 - .06 * q), blk, .025)
                for q in range(5):
                    with b.at(T(L + cut - t - q_.uniform(.1, 1.0), t + q_.uniform(.15, .8), .06), R(q_.uniform(0, 180)), R(q_.uniform(-12, 12), 'X')): b.box((0, 0, 0), (q_.uniform(.1, .3), q_.uniform(.1, .2), q_.uniform(.08, .15)), blk if q % 2 else cap, .02)
            if blk:
                blockwork(b, L, -.2, h, [], blk, course=.3, lo=.4, hi=.8)
                with b.at(T(L, t), R(180)): blockwork(b, L - t, -.02, h, [], blk, x0=0 if cut else t, course=.22, lo=.4, hi=.8)
            run_x(b, [(-.07, h - .0), (-.075, h + .055), (-.06, h + .07), (t * .5, h + .095), (t + .06, h + .07), (t + .075, h + .055), (t + .07, h - .0)], -.06 if not e else t + .06, L + (0 if cut else .06) if not e else L - t - .06, cap, .9, .05)
            for x in np.arange(2.2, L - 1.5, 2.6): b.box((x, t / 2, h / 2 + .03), (.32, t + .07, h + .14), cap, .02); b.box((x, t / 2, h + .13), (.4, t + .15, .07), cap, .018)


def deck(b, poly, z, mat='StoneTile'):
    xs, ys = sorted({round(p[0], 4) for p in poly}), sorted({round(p[1], 4) for p in poly})
    if len(poly) == 4 and len(xs) == 2 and len(ys) == 2 and mat in DECK: m, w, d = DECK[mat]; slabs(b, xs[0], ys[0], xs[1], ys[1], z, m, w, d)
    else: b.poly([(p[0], p[1], z) for p in poly], mat if mat not in DECK else 'Paver')


def gable_roof(b, x0, x1, y0, y1, ze, pitch, mat='StoneTile', axis='x', over=.35, wallmat='Plaster', gable=(True, True), timber=False, win=None):
    """Pitched roof of separate tiles, ridge along axis. Gable ends are closed."""
    if axis == 'y':
        with b.at(R(90)): return gable_roof(b, y0, y1, -x1, -x0, ze, pitch, mat, 'x', over, wallmat, gable, timber, win)
    ym = (y0 + y1) / 2; hd = (y1 - y0) / 2; t = math.tan(math.radians(pitch)); zr = ze + hd * t; th = .14; ex = over * .6; xa, xb = x0 - ex, x1 + ex; rf = ROOF.get(mat, ROOF['StoneTile'])
    for s in (-1, 1):
        ey = ym + s * (hd + over); ez = ze - over * t; q = [(xa, ey, ez), (xb, ey, ez), (xb, ym, zr), (xa, ym, zr)]; up = [(p[0], p[1], p[2] + th - .02) for p in q]
        tiles(b, *(up if s < 0 else (up[1], up[0], up[3], up[2])), **rf); b.poly((q if s > 0 else q[::-1]), 'WoodDark')
        b.box(((xa + xb) / 2, ey, ez + th / 2 - .03), (xb - xa, .05, th), 'WoodDark', .008); gutter(b, (xa, ey + s * .1, ez + .05), (xb, ey + s * .1, ez + .05), 'Copper')
        for k in np.arange(xa + .3, xb - .1, .55): b.bar((k, ey - s * .02, ez - .05), (k, ym + s * hd * .96, ze + hd * .04 * t - .06), .07, .11, 'WoodDark', .008)       # rafter feet
        for x in (xa, xb): b.bar((x, ey, ez + th / 2 - .02), (x, ym, zr + th / 2 - .02), .05, th + .1, 'WoodDark', .01)
    ridge(b, (xa, ym, zr + th - .02), (xb, ym, zr + th - .02), 'ClayTile' if mat != 'StoneTile' else 'StoneBlock')
    for x, on, sg in ((x0, gable[0], -1), (x1, gable[1], 1)):
        if not on: continue
        with b.at(T(x, ym, 0), R(-90 if sg < 0 else 90)):
            b.poly([(-hd, 0, ze), (hd, 0, ze), (0, 0, zr)], wallmat)
            if timber:
                hh = zr - ze; b.box((0, -.03, ze + .06), (2 * hd, .1, .2), 'WoodDark', .012); b.box((0, -.03, ze + hh * .5), (hd, .09, .14), 'WoodDark', .012)
                for x_ in (-hd * .5, hd * .5): b.box((x_, -.025, ze + hh * .25), (.14, .08, hh * .5), 'WoodDark', .012)
                for q in (-1, 1): b.bar((q * hd * .95, -.02, ze + .1), (0, -.02, zr - .1), .09, .16, 'WoodDark', .012, up=(0, 1, 0)); b.bar((q * hd * .46, -.02, ze + .1), (q * hd * .12, -.02, ze + hh * .5), .08, .12, 'WoodDark', .012, up=(0, 1, 0))
            if win:
                o = Op(0, ze + (zr - ze) * .12, min(1.0, hd * .4), min(1.25, (zr - ze) * .5), 'round', nostain=1)
                with b.at(T(0, -.18, 0)): window(b, o, 'RoundFan', win == 'lit', th=.1)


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
    GO = [[], [], [], []]
    for i, (t, ro, L) in enumerate(frames):
        with b.at(t, ro):
            if i == 0 and shop:
                xo = .5; ops, s2 = shopfront(b, L - 2 * xo, min(gf - .1, 3.9), smat, xo, True, sp.get('doorx', L / 2 if inside else None), bool(inside), sp.get('awning'), leaf=not inside, th=th, style=sp.get('front', 0), wallmat=m0)
                sp['_front'] = ops; wall(b, L, -1.2, gf, ops, m0, th); f = s2['fascia']; sk['fascia'] = (f[0] - W / 2, f[1] - D / 2, f[2], f[3]); sk['door'] = (ops[0].x - W / 2, -D / 2, .16)
            else:
                xs, s = _bays(L, 3.0 if i in (0, 2) else 4.2); ops = []; dr = None
                if i == 0: dr = sp.get('door_bay', len(xs) // 2) % len(xs)
                if i == 2: dr = 0
                for j, x in enumerate(xs):
                    if j == dr:
                        dw = 1.15 if i == 2 else sp.get('door_w', 1.25); o = Op(x, .16, dw, 2.15 if i == 2 else 2.75, 'rect' if i == 2 else sp.get('door_kind', 'round'), depth=.78 if i == 0 and not inside else .5 if i == 2 and not inside else th)
                        doorway(b, o, 'Plank' if i == 2 else sp.get('door', 'Panel'), smat, tr, th, leaf=not (inside and i == 0), hood=i == 0 and o.kind == 'rect')
                        if i == 0: sk['door'] = (x - W / 2, -D / 2, .16); sk['lamp'].append((x - W / 2 + dw / 2 + .55, -D / 2, 2.6))
                    elif i in (0, 2) or (j % 2 == 0 and not sp.get('party')):
                        ww = min(1.25, s * .5); st = sp.get('win0', 'SashArch'); o = Op(x, 1.05, ww, min(1.85, gf - 1.9), WIN[WI[st]]['kind'], wallmat=m0); window(b, o, st, r.random() < lit and not inside, fr, tr, th, clear=bool(inside) and i == 0, flat=bool(inside) and i != 0)
                    else: continue
                    ops.append(o)
                if i == 0: sp['_front'] = ops
                wall(b, L, -1.2, gf, ops, m0, th, rock=sp.get('rock', 0))
            GO[i] = list(ops); pp = [(.03, -1.2), (-.1, -1.2), (-.1, .4), (-.085, .44), (-.05, .47), (-.02, .5), (.03, .5)]; ds = [q for q in ops if q.z < .3]; cuts = [0] + [e_ for q in ds for e_ in (q.x - q.w / 2 - .2, q.x + q.w / 2 + .2)] + [L]
            if not (i == 0 and shop): [run_x(b, pp, a_, c_, {'Ashlar': 'StoneBlockDark', 'AshlarWarm': 'StoneBlock'}.get(m0, 'StoneBlockDark'), .85) for a_, c_ in zip(cuts[::2], cuts[1::2]) if c_ - a_ > .06]
            y_ = -.107 if not (i == 0 and shop) else -.027; [(foot(b, a_, c_, .0, b.rnd.uniform(.9, 1.6), 'Stain_Foot', -.0265), foot(b, a_, c_, 0, .5, 'Stain_Moss', y_)) for a_, c_ in zip(cuts[::2], cuts[1::2]) if c_ - a_ > .3 and not (i == 0 and shop)]
    if jet:
        b.poly([(-W / 2, -D / 2 - jet, gf), (-W / 2, -D / 2, gf), (W / 2, -D / 2, gf), (W / 2, -D / 2 - jet, gf)], 'WoodDark')
        for x in np.linspace(-W / 2 + .15, W / 2 - .15, round(W / 1.1)): b.bar((x, -D / 2 + .1, gf - .1), (x, -D / 2 - jet - .06, gf - .1), .16, .2, 'WoodDark', .015)
    # -- upper floors
    FO = [list(q) for q in GO]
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
                    o = Op(x, zz, ww, wh + (.6 if bal else 0), wk['kind'], shutter=smat, wide=wk.get('shut'), wallmat=wm, nostain=bal or timb); window(b, o, st, r.random() < lit, fr, 'WoodDark' if timb else tr, th); ops.append(o)
                    if bal: balcony(b, x, z0 + .1, s * sp.get('balw', 1.0) * .92, sp['balcony'][(f, j)])
                    elif i == 0 and r.random() < sp.get('boxes', .15): flowerbox(b, x, zz - .02, ww)
                FO[i] += ops; wall(b, L, z0, z1, ops, wm, th)
                if not timb: repairs(b, L, z0 + .1, z1 - .1, ops, wm.startswith('Plaster'), sp.get('wear', .3))
                if timb:
                    tb = lambda c, d: b.box((c[0] + r.uniform(-.008, .008), c[1] - r.uniform(0, .012), c[2] + r.uniform(-.008, .008)), d, 'WoodDark', .016)
                    tb((L / 2, -.03, z0 + .1), (L + .1, .12, .22)); tb((L / 2, -.03, z1 - .1), (L + .1, .12, .22)); tb((L / 2, -.025, z0 + .66), (L, .09, .13))
                    ed = [0.1] + [(a + c) / 2 for a, c in zip(xs, xs[1:])] + [L - .1]
                    for x in ed: tb((x, -.03, (z0 + z1) / 2), (.19, .11, fh))
                    for a, c in zip(ed, ed[1:]):
                        w_ = c - a
                        if w_ > 1.2 and i in (0, 2, 1, 3):
                            q = .5 if r.random() < .5 else -.5
                            b.bar((a + w_ * (.5 - q), -.02, z0 + .2), (a + w_ * (.5 - q * .2), -.02, z0 + .62), .07, .12, 'WoodDark', up=(0, 1, 0)); b.bar((a + w_ * (.5 + q), -.02, z0 + .2), (a + w_ * (.5 + q * .2), -.02, z0 + .62), .07, .12, 'WoodDark', up=(0, 1, 0))
        if f == 0 or sp.get('bands', True): stone_ring(b, [(o_, z0 + h) for o_, h in BAND], F1, tr, 1.1) if not timb else b.ring([(o_, z0 + h) for o_, h in BAND], F1, 'WoodDark')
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
    for iv in sp.get('ivy', ()):                          # (side, x, top height)
        with b.at(up[iv[0]][0], up[iv[0]][1]): ivy(b, iv[1], .1, up[iv[0]][2], iv[2], FO[iv[0]], iv[3] if len(iv) > 3 else 5)
    if sp.get('tap', True) and 'door' in sk:
        with b.at(T(sk['door'][0], sk['door'][1])):
            q = -1 if sk['door'][0] > 0 else 1; x_ = q * (sp.get('door_w', 1.25) / 2 + .62); x_ = max(-W / 2 + .3 - sk['door'][0], min(W / 2 - .3 - sk['door'][0], x_)); glass_pipe(b, [(x_, -.2, gf + .25), (x_, -.2, 1.15), (x_, -.34, 1.02)], .035); b.cyl((x_, -.34, .9), (x_, -.34, 1.03), .02, 'Brass', 8); b.cyl((x_ - .06, -.34, 1.06), (x_ + .06, -.34, 1.06), .012, 'Brass', 6); b.box((x_, -.27, .42), (.5, .42, .1), tr, .02); b.box((x_, -.27, .2), (.3, .3, .4), tr, .02)
    # -- roof
    top = cornice(b, F1, eave if sp['roof'] not in ('gable', 'gablefront', 'hip', 'hanok') else eave - .05, sp.get('corn', 'classic'), tr, sides=(0,) if sp.get('party') else (0, 2))
    roof(b, sp, W, D, H, eave, F1, jet, sk)
    if inside: interior_shell(b, W, D, gf, th, sp)
    return sk


def flowerbox(b, x, z, w):
    b.box((x, -.24, z - .02), (w + .1, .22, .2), 'WoodPainted_Red' if b.rnd.random() < .5 else 'WoodPale', .01); b.box((x, -.24, z + .07), (w, .17, .03), 'Soil')
    for q in (-1, 1): iron_bracket(b, x + q * w * .38, z - .13, .3, .22)
    leaves(b, (x, -.26, z + .16), (w * .5, .15, .13), 90, .1, 'Leaf_Green'); r = b.rnd; m = r.choice(('Petal_Red', 'Petal_Cream', 'Petal_Red'))
    for _ in range(max(4, int(w * 9))):
        c = Vector((x + r.uniform(-.48, .48) * w, -.28 - r.random() * .12, z + r.uniform(.16, .32))); q = r.uniform(.022, .036)
        for k in range(5): a = k * 2 * PI / 5 + r.random() * .3; u = Vector((math.cos(a), -.35, math.sin(a))); v = Vector((-math.sin(a), 0, math.cos(a))); b.add([c, c + u * q + v * q * .55, c + u * q * 1.7, c + u * q - v * q * .55], [(0, 1, 2, 3), (3, 2, 1, 0)], m)


def leaves(b, c, rad, n, size, mat, droop=0.0):
    """Leafy clump with real leaf outlines."""
    k = {'Leaf_Green': 'LeafBeech', 'Leaf_Rust': 'LeafAutumn', 'Leaf_Plum': 'LeafAutumn'}.get(mat)
    if k: bush(b, c, rad, n, size * 1.15, k); return
    r = b.rnd
    for _ in range(n):
        p = Vector(c) + Vector([r.uniform(-1, 1) * q for q in rad]); q = size * r.uniform(.3, .55)
        for j in range(5): a = j * 2 * PI / 5 + r.random() * .3; u = Vector((math.cos(a), math.sin(a), .35)); v = Vector((-math.sin(a), math.cos(a), 0)); b.add([p, p + u * q + v * q * .55, p + u * q * 1.6, p + u * q - v * q * .55], [(0, 1, 2, 3), (3, 2, 1, 0)], mat)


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
        MP = [(.2, eave + .06), (-.12, eave + .5), (-.45, H - .1)]
        for i in range(4):
            p, q = Vector(F1[i]), Vector(F1[(i + 1) % 4]); u = (q - p).normalized(); n_ = Vector((u.y, -u.x)); pt = lambda w_, e, o, z: (*(w_ + n_ * o - u * (o if e else -o)), z) if False else (*(w_ + n_ * o + u * (o if e else -o)), z)
            for (oa, za), (oc, zc) in zip(MP, MP[1:]): tiles(b, pt(p, 0, oa, za), pt(q, 1, oa, za), pt(q, 1, oc, zc), pt(p, 0, oc, zc), 'SlateTile', .24, .19)
        b.ring([(.22, eave + .02), (.22, eave + .07), (.0, eave + .1)], F1, 'Steel'); b.ring([(-.45, H - .1), (-.36, H - .06), (-.36, H + .06), (-.62, H + .08), (-.62, H)], F1, 'Copper')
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
            tiles(b, (*a[i], za - .02), (*a[j], za - .02), (*c[j], eave + hz + .12), (*c[i], eave + hz + .12), **ROOF.get(rm, ROOF['StoneTile'])); ridge(b, (*a[i], za), (*c[i], eave + hz + .13), 'ClayTile' if rm != 'StoneTile' else 'StoneBlock', .11)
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
            gable_roof(b, gx - gw / 2, gx + gw / 2, y0, y0 + gd, H + wl, 44, 'Slate' if rm != 'StoneTileRust' else rm, 'y', .32, wm, timber=True, win='lit')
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
            tiles(b, (xa, ya, H + .02), (xb, ya, H + .02), (xb, yb, H + hh), (xa, yb, H + hh), 'SlateTile', .3, .24); b.poly([(xa, ya, H), (xa, yb, H + hh), (xa, yb, H)], wm); b.poly([(xb, ya, H), (xb, yb, H), (xb, yb, H + hh)], wm)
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
        for n_, q in enumerate(F): p = [V[a] for a in q]; tiles(b, *(p if n_ // nx < ny / 2 else (p[2], p[3], p[0], p[1])), **ROOF.get(rm, ROOF['StoneTile']))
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
    t = th + .02; x0, x1, y0, y1 = -W / 2 + t, W / 2 - t, -D / 2 + t, D / 2 - t; h = gf - .35; z = .16; pm = sp.get('inwall', 'PlasterIn')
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


DECK = {'StoneTile': ('RoofSlab', .85, .62), 'StoneTileRust': ('ClayTile', .42, .42), 'Slate': ('SlateTile', .62, .5), 'Flagstone': ('RoofSlab', 1.05, .8)}


def sheetwall(b, xa, xb, za, zb, mat, amp=.008, step=.55):
    """wall face with the slight unevenness of real render or brickwork"""
    if xb - xa < 1e-3 or zb - za < 1e-3: return
    nx, nz = max(1, math.ceil((xb - xa) / step)), max(1, math.ceil((zb - za) / step)); n = nx + 1
    V = [(xa + (xb - xa) * i / nx, wob(b, xa + (xb - xa) * i / nx, 0, za + (zb - za) * j / nz, amp), za + (zb - za) * j / nz) for j in range(nz + 1) for i in range(n)]
    b.add(V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(nz) for i in range(nx)], mat, tint=.5, smooth=True)


def worn_step(b, x, y0, y1, z, w, h, mat='Trim'):
    """stone step hollowed by feet"""
    K = 8; S_ = []
    for i in range(K + 1):
        u = -1 + 2 * i / K; q = x + u * w / 2; d = .022 * math.exp(-(u / .42) ** 2) * b.rnd.uniform(.8, 1.1); S_.append([(q, y1, z - h), (q, y0, z - h), (q, y0, z - .03 - d), (q, y0 + .02, z - .006 - d * 1.2), (q, (y0 + y1) / 2, z - d * .7), (q, y1, z)])
    loft(b, [s[::-1] for s in S_], mat)


def run_x(b, prof, x0, x1, mat, seg=.95, miss=0.0):
    """moulded course along x in separate lengths"""
    n = max(1, round((x1 - x0) / seg)); r = b.rnd; cut = [x0] + [x0 + (x1 - x0) * (i + r.uniform(-.15, .15)) / n for i in range(1, n)] + [x1]
    for i, (a, c) in enumerate(zip(cut, cut[1:])):
        if miss and 0 < i < n - 1 and r.random() < miss: continue
        j, k = r.uniform(-.004, .004), r.uniform(-.003, .003); prism_x(b, [(p + j, q + k) for p, q in prof], a + .004, c - .004, mat)


SHOPS = [('c', 'flat', (1.5, 1), 'plain', 'panel', 'flat', 'flat', True), ('c', 'arch', (1.4, 2), 'fan', 'stone', 'stone', 'stone', False), ('l', 'bow', (4.0, 5), None, 'panel', 'flat', 'flat', False), ('c', 'cant', (2.2, 3), 'small', 'panel', 'flat', 'peds', False),
         ('c', 'flat', (1.1, 1), 'plain', 'grille', 'iron', 'crest', 'glass'), ('r', 'flat', (6.5, 8), None, 'brick', 'post', 'pent', False), ('c', 'seg', (2.0, 2), None, 'stone', 'stone', 'flat', True), ('l', 'counter', (2.2, 2), None, 'brick', 'post', 'flat', False),
         ('r', 'flat', (1.2, 1), 'small', 'tile', 'flat', 'curve', True), ('c', 'lobby', (1.3, 1), 'plain', 'tile', 'column', 'flat', False), ('c', 'flat', (2.0, 2), 'small', 'panel', 'column', 'pedc', False), ('l', 'flat', (3.0, 3), None, 'stone', 'post', 'flat', False),
         ('r', 'moon', (0, 0), None, 'panel', 'post', 'pent', False), ('t', 'flat', (1.5, 1), 'small', 'panel', 'flat', 'flat', True), ('c', 'round', (2.6, 4), None, 'panel', 'column', 'curve', False)]


def goods(b, a, c, y, z, t, tiers=2):
    """stock on stepped shelves behind a shop window, with a lit back wall"""
    r = b.rnd; o = Op((a + c) / 2, z, c - a, 1.7); room(b, o, y, t, .06, .95); kind = r.randrange(6)
    for k in range(tiers):
        zz, yy = z + .04 + .34 * k, y + .16 + .3 * k; b.box(((a + c) / 2, yy, zz), (c - a - .04, .3, .035), 'WoodFine', .006); b.box(((a + c) / 2, yy + .13, zz - .17), (c - a - .04, .02, .32), 'WoodDark'); x = a + .1
        while x < c - .12:
            q = r.uniform(.75, 1.2); w = .16
            with b.at(T(x, yy + r.uniform(-.05, .05), zz + .018), R(r.uniform(-25, 25))):
                if kind == 0: b.lathe([(.045 * q, 0), (.05 * q, .02), (.05 * q, .13 * q), (.025 * q, .17 * q), (.03 * q, .21 * q)], 10, r.choice(('Bottle_Green', 'Bottle_Amber', 'Bottle_Blue', 'Ceramic')))
                elif kind == 1: b.sphere((0, 0, .055 * q), .085 * q, 'Bread', 10, 6, .62)
                elif kind == 2: b.box((0, 0, .1 * q), (.045 * q, .15, .2 * q), r.choice(('Leather', 'Fabric_Red', 'Fabric_Green', 'Fabric_Blue')), .006); w = .07
                elif kind == 3:
                    with b.at(T(0, 0, .11 * q), R(90, 'X')): b.gear(.1 * q, 14, .03, r.choice(('Brass', 'Copper', 'Steel')))
                    w = .24
                elif kind == 4: b.lathe([(.05 * q, 0), (.09 * q, .06 * q), (.095 * q, .1 * q), (.05 * q, .17 * q), (.06 * q, .2 * q)], 12, r.choice(('Ceramic', 'CeramicBlue', 'Terracotta')))
                else: b.box((0, 0, .05 * q), (.17 * q, .13, .1 * q), r.choice(('Fabric', 'Fabric_Ochre', 'Fabric_Red', 'Fabric_Blue')), .02)
            x += w * q + .06


def bars_grid(b, a, c, z0, z1, y, nx, nz, mat, m=.03):
    for i in range(nx + 1): b.box((a + (c - a) * i / nx, y, (z0 + z1) / 2), (m * (1.7 if i in (0, nx) else 1), .055, z1 - z0), mat, .005)
    for j in range(nz + 1): b.box(((a + c) / 2, y, z0 + (z1 - z0) * j / nz), (c - a, .05, m * (1.7 if j in (0, nz) else 1)), mat, .005)


def pane_field(b, a, c, z0, z1, y, nx, nz, glass): glazing(b, Op((a + c) / 2, z0, c - a, z1 - z0), y, nx, nz, glass)


def riser(b, a, c, z1, kind, mat, y=0.0):
    """panel, tile, brick, iron grille or stone under a shop window"""
    m = (a + c) / 2; w = c - a; r = b.rnd
    if kind == 'panel':
        n = max(1, round(w / .7)); b.box((m, y - .015, z1 / 2 + .05), (w, .05, z1 - .1), mat, .006)
        for i in range(n): x = a + w * (i + .5) / n; ww, hh = w / n - .16, z1 - .34; trim_path(b, [(x - ww / 2, z1 / 2 - hh / 2 + .05), (x - ww / 2, z1 / 2 + hh / 2 + .05), (x + ww / 2, z1 / 2 + hh / 2 + .05), (x + ww / 2, z1 / 2 - hh / 2 + .05)], -.055, .028, mat, y - .04, closed=True); b.box((x, y - .045, z1 / 2 + .05), (ww - .15, .02, hh - .14), mat, .012)
    elif kind == 'tile':
        n = max(1, round(w / .15)); k = round((z1 - .08) / .15); s = w / n; h = (z1 - .08) / k
        for i in range(n):
            for j in range(k): b.box((a + s * (i + .5), y - .02 - r.uniform(0, .003), .08 + h * (j + .5)), (s - .006, .03, h - .006), 'CeramicBlue' if (i + j) % 2 or j == k - 1 else 'Ceramic', .004)
    elif kind == 'brick':
        for j in range(round(z1 / .075)):
            x = a - (.11 if j % 2 else 0)
            while x < c - .02: x0_, x1_ = max(a, x), min(c, x + .225); x1_ - x0_ > .03 and stone(b, x0_, x1_, j * .075, j * .075 + .075, 'BrickRed', y - .005, proj=r.uniform(0, .005), ch=.005, back=.02); x += .225
    elif kind == 'stone': blockwork(b, c, 0, z1, [], 'StoneBlockDark', x0=a, course=z1 / 2, y=y - .02, rock=.02)
    else:
        b.box((m, y + .06, z1 / 2), (w, .02, z1), 'Black'); b.box((m, y - .01, .05), (w, .06, .1), 'Iron', .01); b.box((m, y - .01, z1 - .05), (w, .06, .06), 'Iron', .01)
        for i in range(round(w / .1)): x = a + w * (i + .5) / round(w / .1); b.cyl((x, y - .01, .08), (x, y - .01, z1 - .08), .009, 'Iron', 6, cap=False)
        for i in range(max(1, round(w / .5))): x = a + w * (i + .5) / max(1, round(w / .5)); b.tube([(x + .15 * math.cos(q), y - .02, z1 / 2 + .15 * math.sin(q)) for q in np.linspace(0, 2 * PI, 15)[:-1]], .012, 'Iron', 5, closed=True)


def pilaster(b, x, z1, kind, mat, w=.26):
    p = .1
    if kind == 'stone': jj = Op(x + w, 0, .02, z1); blockwork(b, x + w / 2 + .06, 0, z1, [], 'StoneBlock', x0=x - w / 2 - .06, course=.36, y=-.07, rock=.0, lo=.9, hi=1); b.box((x, -.03, z1 / 2), (w + .1, .09, z1), 'TrimDark'); return
    if kind == 'column':
        with b.at(T(x, -.14, 0)): b.box((0, 0, .1), (.3, .3, .2), 'Trim', .015); b.lathe([(.15, .2), (.16, .24), (.13, .3), (.115, .34), (.11, z1 * .5), (.095, z1 - .32), (.11, z1 - .29), (.1, z1 - .26), (.15, z1 - .14), (.16, z1 - .1)], 18, 'Trim' if mat != 'Iron' else 'Iron'); b.box((0, 0, z1 - .05), (.34, .3, .1), 'Trim', .012)
        return
    if kind == 'iron':
        with b.at(T(x, -.1, 0)): b.box((0, 0, .06), (.22, .2, .12), 'Iron', .01); b.lathe([(.075, .12), (.08, .2), (.05, .26), (.045, z1 * .33), (.06, z1 * .34), (.045, z1 * .36), (.04, z1 - .3), (.06, z1 - .27), (.045, z1 - .24), (.1, z1 - .08)], 14, 'Iron'); b.box((0, 0, z1 - .04), (.24, .2, .08), 'Iron', .01)
        return
    if kind == 'post': b.bar((x, -.07, 0), (x, -.07, z1), w * .8, .2, 'WoodDark', .02, up=(0, 1, 0)); [b.cyl((x, -.19, z), (x, -.15, z), .016, 'WoodPale', 6) for z in (.3, z1 - .25)]; return
    b.box((x, -p * .5, z1 / 2), (w, p + .06, z1), mat, .01); b.box((x, -.09, .19), (w + .08, .2, .38), mat, .018); b.box((x, -.09, .4), (w + .04, .17, .05), mat, .012); b.box((x, -.09, z1 - .07), (w + .08, .2, .14), mat, .015); b.box((x, -.09, z1 - .2), (w + .03, .16, .035), mat, .008)
    for k in (-1, 0, 1): b.box((x + k * w * .27, -p - .035, z1 * .5 + .06), (w * .13, .03, z1 - .95), mat, .012)                                 # reeded face


def riser_side(b, x, deep, s, mat):
    """boarded side of a recessed shop doorway"""
    for za, zb in ((.28, 1.0), (1.15, 2.2)):
        with b.at(T(x, deep / 2 - .03, (za + zb) / 2), R(90 if s < 0 else -90)): w, h = deep * .3, (zb - za) / 2; trim_path(b, [(-w, -h), (-w, h), (w, h), (w, -h)], -.05, .022, mat, 0, closed=True)
