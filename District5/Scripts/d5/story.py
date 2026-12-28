"""Story-critical and landmark buildings."""
from .infra import *
from .buildings import STD, register, d, G_, R_, B_, AW

STO = 'Architecture/Story'
# walk-in shells with their own identity
register('Story_MedicalShop', d(13, 12.8, 4, 'AshlarWarm', 'PlasterSage', ['RoundFan', 'CasementShutter', 'Sash'], 'flat', shop=1, shopmat=G_, awning=AW['green'], interior=True, boxes=.7, balcony={(0, 1): 0, (0, 2): 0}, chim=0), STO, interior=True)
register('Story_LastCoin', d(15, 13.6, 4, 'Ashlar', 'BrickOchre', ['Hooded', 'SashArch', 'Sash'], 'half', shop=1, shopmat=R_, timber=1, awning=AW['ochre'], interior=True, gears=[(3, 9.6, 8.8, 1.2, 'Brass')], balcony={(0, 0): 1, (0, 4): 1}, chim=2), STO, interior=True)
register('Story_TransportOffice', d(18, 12.8, 4, 'Ashlar', 'AshlarWarm', ['RoundFan', 'Hooded', 'Sash'], 'flat', door='Double', door_w=1.8, interior=True, corn='heavy', balcony={(0, 2): 4, (0, 3): 4, (0, 4): 4}, shopmat=B_, infloor='Flagstone', par='AshlarWarm'), STO, interior=True)
register('Story_AssistantHouse', d(11, 12.0, 4, 'Rubble', 'PlasterGrey', ['CasementShutter', 'Sash', 'Attic'], 'mansard', drop=1.7, door='Panel', interior=True, shopmat=B_, chim=0), STO, interior=True)
register('Story_SickGirlHome', d(9, 11.2, 3, 'Rubble', 'Plaster', ['Leaded', 'Attic'], 'gable', drop=.9, timber=1, door='Plank', interior=True, shopmat=R_, corn='simple', wear=.8, chim=1), STO, interior=True)
register('Story_BoyHome', d(9, 11.2, 3, 'BrickSoot', 'PlasterOchre', ['Sash', 'Attic'], 'hip', drop=.9, door='Plank', interior=True, shopmat=G_, corn='simple', wear=.7), STO, interior=True)
register('Story_OldMasterHouse', d(11, 12.0, 4, 'Rubble', 'PlasterRose', ['Lattice', 'Lattice', 'Lattice'], 'hanok', drop=.9, door='Lattice', interior=True, shopmat=G_, corn='simple', stairhole=(2.2, 1.0, 3.6, 5.6), balcony={(0, 1): 5}), STO, interior=True, basement=True)
register('Story_Clinic', dict(d(22, 11.2, 3, 'Rubble', 'Plaster', ['SashArch', 'Sash'], 'flat', door='Double', door_w=1.9, interior=True, shopmat=G_, wear=.7, hatch=True, roofmat='Flagstone', stairhole=(7.8, 2.2, 9.2, 7.2), infloor='Flagstone', gf=4.2, boxes=.4, steam=[(1, 3.0, .24, 'Copper')], chim=1), D=16), STO, interior=True, basement=True)


def basement(b, x0, y0, x1, y1, zf, hole, wallm='Rubble', floor='Flagstone', ztop=.13):
    """Room below a building; hole=(x0,y0,x1,y1) is the stair opening, stairs run along +Y down to the floor."""
    hx0, hy0, hx1, hy1 = hole; zc = -.35
    b.quad((x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf), floor)
    for q in ((x0, y0, x1, hy0), (x0, hy1, x1, y1), (x0, hy0, hx0, hy1), (hx1, hy0, x1, hy1)):
        if q[2] - q[0] > .01 and q[3] - q[1] > .01: b.quad((q[0], q[3], zc), (q[2], q[3], zc), (q[2], q[1], zc), (q[0], q[1], zc), WP)
    b.quad((x1, y0, zf), (x0, y0, zf), (x0, y0, zc), (x1, y0, zc), wallm); b.quad((x0, y1, zf), (x1, y1, zf), (x1, y1, zc), (x0, y1, zc), wallm)
    b.quad((x0, y0, zf), (x0, y1, zf), (x0, y1, zc), (x0, y0, zc), wallm); b.quad((x1, y1, zf), (x1, y0, zf), (x1, y0, zc), (x1, y1, zc), wallm)
    for p, q in (((hx0, hy0), (hx1, hy0)), ((hx1, hy0), (hx1, hy1)), ((hx1, hy1), (hx0, hy1)), ((hx0, hy1), (hx0, hy0))): b.quad((*q, zc), (*p, zc), (*p, ztop), (*q, ztop), 'Trim')
    n = 18; L = hy1 - hy0 + .0
    for k in range(n): t = (k + .5) / n; z = ztop - (ztop - zf) * (k + 1) / n; b.box(((hx0 + hx1) / 2, hy0 + L * t, (z + zf) / 2), (hx1 - hx0 - .02, L / n + .02, z - zf), 'Trim', .012)
    for x in np.arange(x0 + 1.2, x1 - .5, 2.4):
        if not (hx0 - .2 < x < hx1 + .2): b.box((x, (y0 + y1) / 2, zc - .14), (.26, y1 - y0, .28), WD, .015)
    for x in (x0 + .25, x1 - .25):
        for y in np.linspace(y0 + .25, y1 - .25, 4): b.box((x, y, (zf + zc) / 2), (.5, .5, zc - zf), 'Ashlar', .04)
    b.railing((hx0 - .06, hy0, .16), (hx0 - .06, hy1, .16), .95, IR, 0) if ztop > 0 else None


@asset(STO, 'SM_Basement_Clinic', interior=True)
def bas1(b): basement(b, -9.5, -6.8, 9.6, 7.6, -3.9, (7.8, 2.2, 9.2, 7.2))


@asset(STO, 'SM_Basement_Training', interior=True)
def bas2(b): basement(b, -5.0, -6.0, 5.0, 6.0, -4.0, (2.2, 1.0, 3.6, 5.6), 'Ashlar', 'WoodPlank'); b.ringplate(circle(2.4, 32, -1.4, -2), circle(2.25, 32, -1.4, -2), -3.995, -3.98, 'SignRed')


def warehouse(b, W, D, H, wallm, rf, doors=1, inside=True):
    """Single tall hall, big sliding doors on the front, roof deck at H, gantry inside."""
    th = .35; F = rect(W, D); dw = 5.0; ops = [Op(W * (k + 1) / (doors + 1), .1, dw, 5.4, 'seg') for k in range(doors)]
    xs = [x for x in np.arange(2.2, W - 1.5, 3.4)]
    for i, (t, a, L) in enumerate((((-W / 2, -D / 2), 0, W), ((W / 2, -D / 2), 90, D), ((W / 2, D / 2), 180, W), ((-W / 2, D / 2), 270, D))):
        with b.at(T(*t), R(a)):
            n = max(2, round(L / 4.2)); hi = [Op(L * (k + .5) / n, H - 4.4, 2.1, 2.5, 'seg') for k in range(n)]; lo = ops if i == 0 else [Op(L * (k + .5) / n, 1.6, 1.9, 2.5, 'seg') for k in range(n) if k % 2]
            wall(b, L, -1.2, 6.4, lo, wallm, th); wall(b, L, 6.4, H, hi, wallm, th)
            for o in hi: window(b, o, 'Industrial', b.rnd.random() < .6, th=th, trim='Trim', clear=False)
            for o in lo if i else []: window(b, o, 'Barred', b.rnd.random() < .4, th=th)
            if inside: wall_in(b, L, .1, H - .5, sorted(lo, key=lambda o: o.x), wallm, th + .02) if i == 0 else wall_in(b, L, .1, H - .5, [], wallm, th + .02)
            for k in range(n + 1): x = min(max(L * k / n, .3), L - .3); b.box((x, -.12, H / 2 - .8), (.7, .3, H - .2), wallm, .03); b.box((x, -.14, .4), (.85, .4, 1.2), 'AshlarDark', .03)
            b.box((L / 2, -.08, 6.4), (L, .22, .3), 'Trim', .02); repairs(b, L, .6, 6.2, lo, False, .15)
            if i == 0:
                for o in ops:
                    trim_path(b, [(o.x - dw / 2, .1)] + o.top + [(o.x + dw / 2, .1)], .35, .1, 'Trim'); b.box((o.x + 1.2, -.36, 6.0), (dw * 2 + 1.0, .1, .16), IR); y = -.3
                    for q, off in ((-1, -2.3), (1, 2.3)):      # sliding leaves parked open
                        cx = o.x + q * dw / 4 + (off if inside else 0)
                        for k in range(8): b.box((cx - dw / 4 + dw / 2 * (k + .5) / 8, y, 2.9), (dw / 16 - .012, .07, 5.6), 'WoodPainted_Red' if doors == 1 else 'WoodPainted_Green', .006, grain=(0, 0, 1))
                        for z in (.5, 2.9, 5.3): b.box((cx, y - .05, z), (dw / 2, .05, .2), WD, .008)
                        b.bar((cx - dw / 4 + .1, y - .05, .6), (cx + dw / 4 - .1, y - .05, 2.8), .05, .18, WD, up=(0, 1, 0)); [b.cyl((cx + s * .8, y - .05, 5.9), (cx + s * .8, y + .02, 5.9), .14, IR, 10) for s in (-1, 1)]
    if inside:
        t = th + .02; b.quad((-W / 2 + t, -D / 2, .1), (W / 2 - t, -D / 2, .1), (W / 2 - t, D / 2 - t, .1), (-W / 2 + t, D / 2 - t, .1), 'Flagstone'); b.quad((-W / 2, D / 2, H - .5), (W / 2, D / 2, H - .5), (W / 2, -D / 2, H - .5), (-W / 2, -D / 2, H - .5), WP)
        for x in np.linspace(-W / 2 + 3, W / 2 - 3, max(3, round(W / 5))): b.bar((x, -D / 2 + .4, H - .85), (x, D / 2 - .4, H - .85), .3, .5, WD, .02); [(b.box((x, y, (H - 1) / 2), (.34, .34, H - 1), WD, .02), [b.bar((x, y, H - 2.6), (x, y + q * 1.6, H - 1.1), .16, .2, WD) for q in (-1, 1)]) for y in (-D / 6, D / 6)]
        for y0, y1 in ((D / 2 - 3.2, D / 2 - .4),):        # rear gallery with stairs
            b.box((0, (y0 + y1) / 2, 4.2), (W - 1, y1 - y0, .14), WP); b.railing((-W / 2 + 2.0, y0, 4.27), (W / 2 - .5, y0, 4.27), 1.0, IR, 2)
            for k in range(20): b.box((-W / 2 + 1.25, y0 - .15 - k * .27, 4.05 - k * .2), (1.3, .29, .06), WP, .006)
            for q in (.6, 1.9): b.bar((-W / 2 + q, y0, 4.1), (-W / 2 + q, y0 - 5.5, .1), .07, .24, WD); b.bar((-W / 2 + q, y0, 5.1), (-W / 2 + q, y0 - 5.5, 1.1), .05, .06, WD)
            [b.box((x, y0 + .1, 2.1), (.2, .2, 4.2), WD) for x in np.linspace(-W / 2 + 3, W / 2 - 1, 5)]
    cornice(b, F, H, 'heavy', 'Trim', dentil=True, sides=(0, 2)); sk = dict(roof=[], lamp=[], hang=[], door=(ops[0].x - W / 2, -D / 2, .1), fascia=(ops[0].x - W / 2, -D / 2 - .2, 6.95, 6))
    roof(b, dict(roof=rf, wall1=wallm, par=wallm, roofmat='StoneTile', hatch=True), W, D, H, H, F, 0, sk); return sk


for n_, a_ in dict(Story_ConfiscatedWarehouse=(26, 22, 11.8, 'Brick', 'saw', 1, True), Story_CollectionDepot=(22, 18, 11.2, 'BrickSoot', 'barrel', 1, True), Story_SmugglerWarehouse=(24, 20, 12.4, 'Rubble', 'flat', 1, True), Bld_Warehouse_A=(24, 18, 11.8, 'BrickOchre', 'steps', 2, False), Bld_Warehouse_B=(20, 20, 12.4, 'Brick', 'saw', 1, False)).items():
    ASSETS['SM_' + n_] = dict(cat=STO if 'Story' in n_ else 'Architecture/Buildings', fn=(lambda b, a_=a_: warehouse(b, *a_)), W=a_[0], D=a_[1], H=a_[2], kind='warehouse', interior=a_[6])


# ---------------------------------------------------------------- landmarks from the reference picture
@asset('Architecture/Landmarks', 'SM_Landmark_ClockworkHouse', W=15, D=13, H=12.8, kind='building')
def clockwork(b):
    sp = d(15, 12.8, 4, 'AshlarDark', 'Plaster', ['SashArch', 'RoundFan', 'Sash'], 'half', shop=1, shopmat='WoodDark', timber=1, chim=1, wear=.6, balcony={(0, 3): 1}, lit=.75, corn='heavy',
           gears=[(3, 8.2, 7.9, 1.55, 'Brass'), (3, 4.2, 5.2, 1.0, 'Copper')], steam=[(3, 10.6, .42, 'Copper')])
    sk = building(b, sp); x, y, r = -4.3, 3.2, 2.9; z = 12.8
    b.box((x, y, z + 1.9), (6.0, 6.0, 4.4), 'PlasterGrey'); b.ring([(0, z - .1), (.15, z), (.15, z + .35), (0, z + .45)], rect(6, 6, x, y), WD); b.ring([(o, z + 4.1 + h) for o, h in CORNICE['classic']], rect(6, 6, x, y), WD)
    for a in range(4):
        with b.at(T(x, y, 0), R(a * 90), T(-3, -3.0, z)):
            for q in (.15, 2.05, 3.95, 5.85): b.box((q, -.04, 1.9), (.24, .12, 4.0), WD, .015)
            window(b, Op(3, .9, 1.1, 2.1, 'round'), 'Lancets', True, th=.02, trim=BR); [b.pipe([(q, -.22, .3), (q, -.22, 1.6), (q, -.22, 3.2)], .17, CU, n=12) for q in (1.1, 4.9)]; [b.cyl((q, -.22, 3.2), (q, -.22, 3.45), .26, BR, 12) for q in (1.1, 4.9)]
    top = dome(b, x, y, z + 4.1, r, BR, 1.5)
    b.pipe([(-7.9, 1.0, 1.0), (-7.9, 1.0, 20.5)], .42, 'Rust', n=16)
    with b.at(T(-7.9, 1.0, 20.3)): b.lathe([(.42, 0), (.44, .3), (.62, .6), (.66, .9), (.5, .9), (.42, .5), (0, .5)], 16, 'Rust')
    b.pipe([(-7.9, 1.0, 13.6), (-9.0, 1.0, 13.6), (-9.0, 1.0, 9.2), (-7.4, 1.0, 9.2)], .34, CU, n=14); b.pipe([(-1.2, 5.4, 12.9), (-1.2, 5.4, 18.4), (-2.6, 4.6, 18.4)], .24, CU, n=12)
    with b.at(T(-7.95, -3.2, 10.6), R(-90), R(90, 'X')): b.gear(1.35, 26, .2, BR, 6); b.cyl((0, 0, -.5), (0, 0, .3), .16, IR, 10)
    for z_ in (3, 6.5, 11, 16): b.cyl((-7.9, 1.0, z_), (-7.9, 1.0, z_ + .2), .52, IR, 16); b.box((-7.6, 1.0, z_ + .1), (.6, .25, .16), IR)
    return sk


@asset('Architecture/Landmarks', 'SM_Landmark_ClockTower', W=9, D=9, H=12.8, kind='tower')
def clocktower(b):
    """Round brick clock tower with copper cap and big rust pipes; ledge at 12.8 m joins the roof routes."""
    b.lathe([(4.6, -1), (4.6, .9), (4.2, 1.2), (4.0, 12.3)], 28, 'Rubble'); b.lathe([(4.0, 12.2), (4.35, 12.5), (4.9, 12.7), (4.9, 12.8), (3.2, 12.8)], 28, 'Trim'); b.lathe([(3.1, 12.7), (3.0, 20.0)], 24, 'Brick')
    for k in range(18):
        with b.at(R(k * 20), T(0, -4.0, 0)): bracket(b, 0, 12.6, .75, .9, 'Trim', .3)
    b.lathe([(3.0, 19.7), (3.3, 20), (3.75, 20.2), (3.75, 20.6), (3.45, 20.7), (3.4, 24.6), (3.9, 24.9), (4.3, 25.1), (4.3, 25.4)], 24, 'Trim'); b.lathe([(4.35, 25.3), (4.3, 25.6), (3.9, 27), (3.0, 28.3), (1.7, 29.1), (.7, 29.4)], 24, CU); b.lathe([(.7, 29.2), (.75, 33.4), (1.0, 33.8), (1.05, 34.3), (.8, 34.3), (.7, 33.6), (0, 33.6)], 16, 'Rust')
    for a in range(4):
        with b.at(R(a * 90), T(0, -3.42, 22.6)): clockface(b, 1.55, (1.9, 2.2 * 6 / 12 + 1)); b.box((0, .3, 0), (3.7, .5, 3.7), 'Trim', .05)
        with b.at(R(a * 90 + 45), T(0, -3.02, 0)): window(b, Op(0, 14.3, 1.0, 2.6, 'round'), 'RoundFan', True, th=.02)
        if a: 
            with b.at(R(a * 90), T(0, -4.12, 0)): window(b, Op(0, 5.4, 1.1, 2.2, 'round'), 'RoundFan', a == 1, th=.02)
    with b.at(T(0, -4.16, 0)): doorway(b, Op(0, .2, 1.4, 2.9, 'round'), 'Studded', WP, th=.02, hood=False, steps=2)
    b.pipe([(-4.6, -1.2, 0), (-4.6, -1.2, 7.0), (-4.9, -1.2, 9.0), (-4.3, -1.2, 11.2), (-4.3, -1.2, 11.9)], .5, 'Rust', n=16); b.pipe([(4.5, -.8, 0), (4.5, -.8, 11), (3.5, -.8, 13.8), (3.5, -.8, 19.4)], .34, CU, n=14)
    for a in np.linspace(0, 360, 13)[:-1]:
        with b.at(R(a)): b.railing((4.65, -1.24, 12.8), (4.65, 1.24, 12.8), .5, IR, 2, post=2.4) if 60 < a < 300 else None
    return dict(roof=[], lamp=[(1.4, -4.2, 2.6)], hang=[], door=(0, -4.2, .2))


@asset(STO, 'SM_ConstructionHouse', W=13, D=13, H=12.0, kind='building')
def construction(b):
    """Opening-street building site: brick shell, floors, timber frame, usable top deck at 12 m."""
    W, D = 13, 13; r = b.rnd
    for i, (t, a, L) in enumerate((((-W / 2, -D / 2), 0, W), ((W / 2, -D / 2), 90, D), ((W / 2, D / 2), 180, W), ((-W / 2, D / 2), 270, D))):
        with b.at(T(*t), R(a)):
            xs = [2.2, 6.5, 10.8]; wall(b, L, -1.2, 4, [Op(x, .1 if (i == 0 and k == 1) else 1, 1.6, 3.0 if (i == 0 and k == 1) else 2.0, 'seg') for k, x in enumerate(xs)], 'Brick', .35); wall_in(b, L, .1, 4, [Op(x, .1 if (i == 0 and k == 1) else 1, 1.6, 3.0 if (i == 0 and k == 1) else 2.0) for k, x in enumerate(xs)], 'Brick', .37)
            if i in (1, 2, 3): wall(b, L, 4, 7.4, [Op(x, 5, 1.3, 1.8, 'seg') for x in xs], 'Brick', .35); wall_in(b, L, 4, 7.4, [Op(x, 5, 1.3, 1.8) for x in xs], 'Brick', .37)
            if i == 2: wall(b, L, 7.4, 11.8, [Op(x, 8.4, 1.3, 1.8, 'seg') for x in xs], 'Brick', .35); wall_in(b, L, 7.4, 11.8, [Op(x, 8.4, 1.3, 1.8) for x in xs], 'Brick', .37)
            b.box((L / 2, .15, 4), (L, .5, .2), 'Trim', .02)
            top = (4, 7.4, 11.8, 7.4)[i]                        # broken-off wall ends and tops are solid masonry
            if i:
                b.quad((0, 0, top), (L, 0, top), (L, .37, top), (0, .37, top), 'Brick')
                for z0, z1 in ((4, 7.4), (7.4, 11.8))[:2 if i == 2 else 1]: b.quad((0, .37, z0), (0, 0, z0), (0, 0, z1), (0, .37, z1), 'Brick'); b.quad((L, 0, z0), (L, .37, z0), (L, .37, z1), (L, 0, z1), 'Brick')
    for z in (.1, 4.1, 7.5): b.box((0, 0, z - .08), (W - .7, D - .7, .16), WP if z > 1 else 'Dirt', grain=(0, 1, 0))
    for x in (-6.2, -2.1, 2.1, 6.2):
        for y in (-6.2, 0, 6.2): b.box((x, y, 8 if y < 3 else 9.6), (.3, .3, 7.8 if y < 3 else 4.6), WD, .02)
    b.box((0, 0, 11.92), (W, D, .16), WP, grain=(0, 1, 0)); [b.box((0, y, 11.7), (W, .24, .3), WD) for y in (-6.2, -3.1, 0, 3.1, 6.2)]
    for x in np.linspace(-5, 5, 6): b.bar((x, -6.5, 11.7), (x, 6.5, 11.7), .15, .22, WD)
    for x in (-4.4, 0, 4.4):
        with b.at(T(x, -D / 2 - .75, 0)): spans(b, 5); b.box((0, 0, 8.0), (3.4, 1.0, .05), WP); [b.cyl((sx * 1.5, sy * .5, 6), (sx * 1.5, sy * .5, 9), .045, WD, 7) for sx in (-1, 1) for sy in (-1, 1)]
    with b.at(T(3.5, 2.0, 12.0), S(.55)): machines(b, 6)
    with b.at(T(-3.6, 3.4, 12.0)): misc(b, 5)
    with b.at(T(-3, -2, 12.0)): misc(b, 4)
    return dict(roof=[], lamp=[], hang=[], door=(0, -D / 2, .1))


@asset(STO, 'SM_LocalCheckpoint')
def localcheck(b):
    """Street checkpoint, separate from the main gate: arch over a 9 m street with guard room and scanner posts."""
    for q in (-1, 1): b.box((q * 5.3, 0, 3), (2.0, 3.2, 8), 'AshlarDark', .06); b.box((q * 5.3, 0, 7.1), (2.4, 3.6, .4), 'Trim', .05); b.box((q * 5.3, 0, .4), (2.4, 3.6, 1.0), 'Trim', .05); [b.box((q * 4.25, -.6 + k * .6, 2.2), (.12, .3, 1.6), 'Crystal' if k % 2 else IR, .03) for k in range(3)]
    b.bar((-4.6, 0, 7.6), (4.6, 0, 7.6), 1.6, .5, IR, .04); [b.bar((-4.4 + k * 1.1, .7 * s, 7.35), (-3.3 + k * 1.1, .7 * s, 7.85), .05, .06, BR) for k in range(8) for s in (-1, 1)]; b.box((0, -.9, 7.6), (5.2, .12, .8), WD, .02)
    with b.at(T(0, -.98, 7.6)): b.text('CHECKPOINT', .75, .05, 'SignGold')
    for q in (-1, 1):
        with b.at(T(q * 5.3, -1.7, 4.6)): lantern(b, 0, .9); iron_bracket(b, 0, .95, .1, .3)
        b.sphere((q * 5.3, 0, 7.7), .45, 'Crystal', 6, 4)


# ---------------------------------------------------------------- cloth over the streets, arena and yard set pieces
def cloths(b, L, sag, z=0.0, dens=1.0):
    r = b.rnd; sg = lambda x: z - sag * (1 - (2 * x / L) ** 2); b.tube([(x, 0, sg(x)) for x in np.linspace(-L / 2, L / 2, 15)], .01, 'Rope', 4); x = -L / 2 + .5
    while x < L / 2 - 1.0:
        w, h = r.uniform(.45, 1.05), r.uniform(.6, 1.35); m = r.choice(['Linen', 'Linen', 'Fabric', 'Fabric_Red', 'Fabric_Blue', 'Fabric_Ochre', 'Fabric_Green']); n, k, ph = 7, 5, r.uniform(0, 6); q = n + 1
        V = [(x + w * u / n, .07 * math.sin(ph + u * 1.3) * v / k + .04 * v / k, sg(x + w * u / n) - h * v / k) for v in range(k + 1) for u in range(n + 1)]; F = [(v * q + u, (v + 1) * q + u, (v + 1) * q + u + 1, v * q + u + 1) for v in range(k) for u in range(n)]
        b.add(V, F, m, smooth=True); b.add([(a, c + .008, d_) for a, c, d_ in V], [f[::-1] for f in F], m, smooth=True); x += w + r.uniform(.1, .5) / dens


@variants('Props/Street', ['SM_LaundryLine_5m', 'SM_LaundryLine_3m', 'SM_Bunting_12m'], grime=0)
def lines_(b, i):
    if i < 2: L = (5.0, 2.5)[i]; cloths(b, L, .28 if i == 0 else .12); [b.cyl((q * L / 2, 0, 0), (q * (L / 2 + .12), 0, 0), .05, IR, 8) for q in (-1, 1)]
    else:
        L = 12.0; sg = lambda x: -.7 * (1 - (2 * x / L) ** 2); b.tube([(x, 0, sg(x)) for x in np.linspace(-6, 6, 25)], .012, 'Rope', 4)
        for k in range(26): x = -5.8 + k * .45; b.sheet([(x, 0, sg(x)), (x + .13, .02, (sg(x) + sg(x + .3)) / 2 - .42), (x + .28, 0, sg(x + .28))], ['Fabric_Red', 'Fabric_Ochre', 'Linen', 'Fabric_Blue', 'Fabric_Green'][k % 5], .006)


@variants(STO, ['SM_ArenaInlay', 'SM_StonePier_A', 'SM_StonePier_Broken', 'SM_LoadingDock', 'SM_CargoStack', 'SM_StoneWallLow'])
def setpieces(b, i):
    r = b.rnd
    if i == 0:                                             # flat floor inlay: marks the boss arena without blocking anyone
        for r0, r1, m, z in ((9.2, 8.7, BR, .03), (8.7, 6.6, 'AshlarDark', .02), (6.6, 6.3, IR, .03), (6.3, 3.0, 'Flagstone', .02), (3.0, 2.7, BR, .03), (2.7, .9, 'AshlarDark', .02)): b.ringplate(circle(r0, 48), circle(r1, 48), 0, z, m)
        b.cyl((0, 0, 0), (0, 0, .035), .9, 'Crystal', 12)
        for k in range(12): a = k * PI / 6; b.bar((3.1 * math.cos(a), 3.1 * math.sin(a), .015), (6.2 * math.cos(a), 6.2 * math.sin(a), .015), .16, .035, BR); b.cyl((7.65 * math.cos(a), 7.65 * math.sin(a), 0), (7.65 * math.cos(a), 7.65 * math.sin(a), .04), .3, 'Crystal', 6)
    elif i in (1, 2):                                      # cover: 1.4 m square, tall enough to break line of sight
        b.box((0, 0, .35), (2.0, 2.0, .7), 'Trim', .05); H = 5.2 if i == 1 else 2.6; b.box((0, 0, .7 + H / 2), (1.4, 1.4, H), 'AshlarDark', .06); b.box((0, 0, 1.9), (1.52, 1.52, .22), 'Trim', .03)
        if i == 1:
            b.box((0, 0, 6.05), (1.9, 1.9, .4), 'Trim', .05)
            with b.at(T(0, 0, 6.25)): lantern(b, 0, 1.2)
            [b.box((q * .72, 0, 3.6), (.05, .5, 1.6), 'IronPlate', .01) for q in (-1, 1)]
        else:
            for k in range(7): a = r.uniform(0, 6.28); b.box((.5 * math.cos(a), .5 * math.sin(a), 3.3 + r.uniform(0, .3)), (r.uniform(.4, .8), r.uniform(.3, .6), r.uniform(.3, .6)), 'AshlarDark', .05)
            for k in range(9):
                a = r.uniform(0, 6.28); d_ = r.uniform(1.3, 2.2); s_ = r.uniform(.25, .7)
                with b.at(T(d_ * math.cos(a), d_ * math.sin(a), s_ * .3), R(r.uniform(0, 90)), R(r.uniform(-20, 20), 'X')): b.box((0, 0, 0), (s_, s_ * .8, s_ * .7), 'AshlarDark', .05)
    elif i == 3:
        b.box((0, 1.6, .55), (9.0, 3.2, 1.1), 'Rubble', .04); b.box((0, 1.6, 1.13), (9.2, 3.4, .1), WP, .02); [b.box((x, -.06, .55), (.25, .2, 1.0), 'WoodDark', .02) for x in np.arange(-4, 4.1, 1.6)]
        for k in range(5): b.box((-4.7 - .3 * (4 - k), 1.6, .11 * (k + 1)), (.32, 1.8, .22 * (k + 1)), 'Trim', .02)
        for x in (-4.2, 0, 4.2): b.box((x, 3.0, 2.8), (.18, .18, 3.4), WD, .02); b.box((x, .3, 2.6), (.18, .18, 3.0), WD, .02); b.bar((x, 3.1, 4.5), (x, -.3, 3.95), .14, .2, WD)
        for k in range(12): y0, y1 = -.5 + k * .32, -.5 + (k + 1) * .32; b.bar((-4.7, (y0 + y1) / 2, 4.14 + (y0 + .3) * .162), (4.7, (y0 + y1) / 2, 4.14 + (y0 + .3) * .162), .34, .04, WP)
        with b.at(T(2.6, 2.2, 1.18)): b.box((0, 0, .4), (1.1, .8, .8), WP, .02); b.box((-1.3, .1, .3), (.9, .7, .6), WP, .02); b.box((0, 0, 1.05), (.8, .6, .5), WP, .02)
    elif i == 4:
        for x in range(3):
            for y in range(2):
                for z in range(3 if (x + y) % 2 else 2): b.box((-1.25 + x * 1.25 + r.uniform(-.04, .04), -.55 + y * 1.15, .55 + z * 1.08), (1.15, 1.05, 1.04), WP, .03); [b.box((-1.25 + x * 1.25, -.55 + y * 1.15 + q * .535, .55 + z * 1.08 + s * .44), (1.17, .05, .12), WD, .01) for q in (-1, 1) for s in (-1, 1)]
        for x in (-.62, .62): b.tube([(x, -1.15, 0), (x, -1.14, 2.2), (x, -.9, 3.3), (x, .9, 3.3), (x, 1.18, 2.2), (x, 1.19, 0)], .025, 'Rope', 5)
    else: b.box((0, 0, .55), (4.0, .7, 1.1), 'Rubble', .05); b.box((0, 0, 1.15), (4.1, .85, .14), 'Trim', .03)
