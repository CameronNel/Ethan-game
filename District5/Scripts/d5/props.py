"""Street, roof, pipe, machine and vehicle props."""
from .arch import *
from .registry import asset, variants, ASSETS

ST, RF, PI_, MA, VE = 'Props/Street', 'Props/Roof', 'Infrastructure/Pipes', 'Infrastructure/Machinery', 'Props/Vehicles'
WD, WP, IR, BR, CU, RU, SL = 'WoodDark', 'WoodPlank', 'Iron', 'Brass', 'Copper', 'Rust', 'Steel'


def wheel(b, c, r, w=.09, n=12, wood=WP, tyre=IR, hub=BR, ax='Y'):
    """Spoked cart wheel, axle along local Y."""
    with b.at(T(*c), R(90, 'X')):
        b.ringplate(circle(r, 28), circle(r * .955, 28), -w / 2, w / 2, tyre); b.ringplate(circle(r * .955, 28), circle(r * .85, 28), -w * .42, w * .42, wood)
        for i in range(n):
            a = 2 * PI * i / n; b.bar((r * .12 * math.cos(a), r * .12 * math.sin(a), 0), (r * .86 * math.cos(a), r * .86 * math.sin(a), 0), .04, .045, wood)
        b.lathe([(r * .09, -w), (r * .15, -w * .7), (r * .15, w * .7), (r * .09, w)], 12, wood, cap=True); b.cyl((0, 0, -w * 1.25), (0, 0, w * 1.25), r * .06, hub, 8)


def bottle(b, x, y, z, h=.26, r=.045, m=None):
    m = m or b.rnd.choice(['Bottle_Green', 'Bottle_Amber', 'Bottle_Blue', 'Ceramic'])
    with b.at(T(x, y, z)): b.lathe([(r * .9, 0), (r, .01), (r, h * .55), (r * .35, h * .74), (r * .35, h * .92), (r * .45, h * .93), (r * .45, h), (0, h)], 9, m)


def lantern(b, z, s=1.0, glow='LampGlow'):
    """Glazed lantern head, base at z."""
    with b.at(T(0, 0, z), S(s)):
        b.lathe([(0, 0), (.05, 0), (.13, .05), (.15, .09), (0, .09)], 8, IR); b.lathe([(.125, .09), (.2, .5)], 6, 'Glass_Clear', smooth=False)
        b.lathe([(.03, .1), (.055, .16), (.045, .28), (.0, .38)], 8, glow)
        for i in range(6): a = i * PI / 3; b.bar((.13 * math.cos(a), .13 * math.sin(a), .09), (.205 * math.cos(a), .205 * math.sin(a), .5), .018, .018, IR)
        b.lathe([(0, .49), (.23, .49), (.25, .53), (.17, .62), (.08, .7), (.05, .78), (.075, .82), (.03, .87), (0, .96)], 12, IR)


@variants(ST, ['SM_Lamp_' + c for c in 'ABCDEF'])
def lamp(b, i):
    if i in (0, 1, 2, 5):
        H = (3.6, 4.2, 3.4, 3.8)[(0, 1, 2, 5).index(i)]
        b.lathe([(.24, 0), (.24, .1), (.17, .16), (.15, .5), (.18, .56), (.1, .66), (.07, .8), (.06, H * .55), (.085, H * .56), (.085, H * .58), (.05, H * .6), (.045, H)], 12, IR)
        for k in range(8): a = k * PI / 4; b.box((.16 * math.cos(a), .16 * math.sin(a), .32), (.035, .035, .3), IR)
        if i == 0:
            lantern(b, H, 1.15)
            for q in (-1, 1): b.tube([(q * (.05 + .28 * math.sin(a)), 0, H - .75 + .42 * (1 - math.cos(a)) * .9) for a in np.linspace(0, PI * .9, 9)], .014, IR, 5); b.tube([(q * (.2 + .1 * math.cos(a) * (1 - a / 12)), 0, H - .5 + .1 * math.sin(a) * (1 - a / 12)) for a in np.linspace(0, 9, 14)], .01, IR, 4)
        elif i == 1:
            b.bar((-.55, 0, H - .5), (.55, 0, H - .5), .035, .035, IR); b.sphere((0, 0, H), .06, BR, 8, 5)
            for q in (-1, 1):
                with b.at(T(q * .55, 0, 0)): lantern(b, H - .48, .95)
                b.tube([(q * .55 * t, 0, H - .5 - .3 * math.sin(PI * t)) for t in np.linspace(0, 1, 8)], .014, IR, 5)
        elif i == 2:
            b.tube([(.0, 0, H)] + [(.35 - .35 * math.cos(a), 0, H + .45 * math.sin(a)) for a in np.linspace(.2, PI, 9)], .035, IR, 6)
            with b.at(T(.7, 0, H - .85)): lantern(b, 0, .9); b.cyl((0, 0, .85), (0, 0, .9), .015, IR, 5)
        else:
            b.lathe([(.12, H), (.2, H + .06), (.2, H + .1), (0, H + .1)], 8, BR)
            for k in range(3):
                with b.at(R(k * 120), T(.05, 0, H + .1), R(14, 'Y')): b.lathe([(.075, 0), (.09, .25), (.05, .42), (0, .55)], 5, 'Crystal', smooth=False)
            for k in range(4): a = k * PI / 2 + .4; b.tube([(.19 * math.cos(a), .19 * math.sin(a), H + .1), (.24 * math.cos(a), .24 * math.sin(a), H + .4), (.04 * math.cos(a), .04 * math.sin(a), H + .75)], .014, BR, 5)
            b.sphere((0, 0, H + .78), .05, BR, 8, 5)
    elif i == 3:                                           # wall bracket lamp (mount on -y facing wall)
        b.box((0, -.03, 0), (.16, .06, .5), IR, .015); iron_bracket(b, 0, .18, .55, .42)
        with b.at(T(0, -.52, -.42)): lantern(b, 0, .75)
        b.cyl((0, -.52, .16), (0, -.52, .28), .012, IR, 5)
    else:                                                  # wall torch bowl
        b.box((0, -.03, 0), (.14, .06, .4), IR, .015); b.bar((0, 0, -.05), (0, -.35, .08), .04, .04, IR)
        with b.at(T(0, -.38, .08)): b.lathe([(.04, 0), (.15, .1), (.19, .22), (.17, .22), (.1, .12)], 10, IR); b.lathe([(.1, .15), (.12, .24), (.07, .38), (.0, .58)], 7, 'Flame')


@variants(ST, ['SM_Bench_A', 'SM_Bench_B'])
def bench(b, i):
    if i == 0:
        for q in np.linspace(-.2, .2, 4): b.box((0, q, .46), (1.7, .11, .05), WP, .01)
        for z in (.68, .84): b.box((0, .27 + (z - .68) * .2, z), (1.7, .04, .12), WP, .01)
        for x in (-.7, .7): b.tube([(x, -.24, 0), (x, -.22, .4), (x, .2, .43), (x, .24, .5), (x, .32, .92)], .025, IR, 6); b.tube([(x, .24, 0), (x, .2, .43)], .025, IR, 6)
    else:
        b.box((0, 0, .44), (1.9, .5, .14), 'Trim', .03)
        for x in (-.7, .7): b.box((x, 0, .19), (.28, .42, .4), 'TrimDark', .03)


def crate(b, s=(.8, .8, .8), z=0, open_=False):
    w, d, h = s; n = max(3, round(h / .19))
    with b.at(T(0, 0, z)):
        b.box((0, 0, h / 2), (w - .07, d - .07, h - .04), WD)
        for k in range(n):
            zz = h * (k + .5) / n
            for q in (-1, 1): b.box((0, q * (d / 2 - .018), zz), (w - .02, .03, h / n - .015), WP, .004); b.box((q * (w / 2 - .018), 0, zz), (.03, d - .02, h / n - .015), WP, .004)
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((sx * (w / 2 - .03), sy * (d / 2 - .03), h / 2), (.09, .09, h), WP, .008)
        for q in (-1, 1): b.bar((-w / 2 + .08, q * d / 2, .08), (w / 2 - .08, q * d / 2, h - .08), .03, .09, WP, .004, up=(0, 1, 0))
        if not open_:
            for k in range(4): b.box((0, -d / 2 + d * (k + .5) / 4, h), (w, d / 4 - .012, .035), WP, .005)


@variants(ST, ['SM_Crate_A', 'SM_Crate_B', 'SM_Crate_C', 'SM_CrateStack'])
def crates(b, i):
    if i == 0: crate(b)
    elif i == 1: crate(b, (1.25, .75, .62))
    elif i == 2:
        crate(b, (.7, .55, .4), 0, True); b.box((0, 0, .36), (.6, .45, .05), 'Straw')
        for k in range(14): b.sphere((b.rnd.uniform(-.24, .24), b.rnd.uniform(-.17, .17), .42), .055, b.rnd.choice(['Fruit_Red', 'Fruit_Green', 'Fruit_Orange']), 8, 5)
    else:
        crate(b)
        with b.at(T(.95, .05, 0), R(8)): crate(b, (.9, .8, .7))
        with b.at(T(.35, .02, .8), R(-14)): crate(b, (.75, .7, .6))
        with b.at(T(-.1, -.75, 0), R(20)): crate(b, (.6, .5, .45))


def barrel(b, h=1.0, r=.36, lid=True, m=WP):
    """Coopered barrel: separate staves, iron hoops with rivets, recessed head."""
    pr = [(r * .8, 0), (r * .9, h * .16), (r * .97, h * .33), (r, h * .5), (r * .97, h * .67), (r * .9, h * .84), (r * .8, h)]; n = 16; rn = b.rnd
    for i in range(n):
        a0, a1 = 2 * PI * i / n + .012, 2 * PI * (i + 1) / n - .012; o = rn.uniform(-.004, .003); V = []; F = []
        for q, z in pr:
            for a in (a0, (a0 + a1) / 2, a1): V.append(((q + o) * math.cos(a), (q + o) * math.sin(a), z + (rn.uniform(-.006, .006) if z in (0, h) else 0)))
            for a in (a1, a0): V.append(((q - .03) * math.cos(a), (q - .03) * math.sin(a), z))
        for k in range(len(pr) - 1):
            for j in range(5): p, q = k * 5 + j, k * 5 + (j + 1) % 5; F.append((p, q, q + 5, p + 5))
        t = (len(pr) - 1) * 5; F += [tuple(t + j for j in range(5)), tuple(4 - j for j in range(5))]; b.add(V, F, m, grain=(0, 0, 1))
    for q, k in ((.06, .845), (.25, .945), (.75, .945), (.94, .845)):
        b.lathe([(r * k, h * q - .026), (r * k + .009, h * q - .024), (r * k + .009, h * q + .024), (r * k, h * q + .026)], 24, IR); b.sphere(((r * k + .012) * math.cos(.4), (r * k + .012) * math.sin(.4), h * q), .009, IR, 5, 3)
    for z, up in ((h - .06, 1), (.03, 0)):
        if up and not lid: b.poly([(*p, z) for p in circle(r * .8, 18)], 'PipeWater'); continue
        for k in range(5): x0, x1 = -r * .78 + k * r * .312, -r * .78 + (k + 1) * r * .312 - .004; y = min(math.sqrt(max(.0001, (r * .8) ** 2 - x0 ** 2)), math.sqrt(max(.0001, (r * .8) ** 2 - x1 ** 2))) + .01; b.box(((x0 + x1) / 2, 0, z), (x1 - x0, 2 * y, .022), m, .003)


@variants(ST, ['SM_Barrel_A', 'SM_Barrel_Water', 'SM_BarrelStack'])
def barrels(b, i):
    if i == 0: barrel(b)
    elif i == 1: barrel(b, .9, .42, False)
    else:
        for x in (-.75, 0, .75):
            with b.at(T(x, 0, .36), R(90, 'X'), T(0, 0, -.5)): barrel(b)
        for x in (-.375, .375):
            with b.at(T(x, 0, 1.0), R(90, 'X'), T(0, 0, -.5), R(30)): barrel(b)
        for x in (-1.15, 1.15): b.box((x, 0, .09), (.18, .9, .18), WD, .02)


def basket(b, r=.26, h=.24, m='Straw'):
    for k in range(6): z = h * k / 5; rr = r * (.78 + .22 * k / 5); b.tube([(rr * math.cos(a), rr * math.sin(a), z + .02) for a in np.linspace(0, 2 * PI, 17)[:-1]], .024, m, 5, closed=True)
    b.lathe([(0, .02), (r * .75, .02)], 12, m)


@variants(ST, ['SM_Basket_Fruit', 'SM_Basket_Bread', 'SM_Sacks'])
def baskets(b, i):
    r = b.rnd
    if i < 2:
        basket(b, .3 if i else .28, .26)
        for k in range(16 if i == 0 else 9):
            a = r.uniform(0, 6.3); q = r.uniform(0, .17); p = (q * math.cos(a), q * math.sin(a), .22 + (.17 - q) * .4)
            if i == 0: b.sphere(p, .055, r.choice(['Fruit_Red', 'Fruit_Green', 'Fruit_Orange']), 8, 5)
            else:
                with b.at(T(*p), R(math.degrees(a)), S(1.9, 1, .8)): b.sphere((0, 0, .02), .065, 'Bread', 9, 5)
    else:
        for x, y, s, m in ((0, 0, 1, 'Fabric'), (.5, .1, .9, 'Fabric_Ochre'), (.2, .45, .85, 'Fabric')):
            with b.at(T(x, y, 0), R(r.uniform(0, 90)), S(s)): b.lathe([(.2, 0), (.27, .08), (.29, .3), (.25, .5), (.1, .62), (.07, .66), (.12, .74), (.1, .76), (0, .7)], 12, m); b.tube([(.085 * math.cos(a), .085 * math.sin(a), .65) for a in np.linspace(0, 2 * PI, 11)[:-1]], .015, 'Rope', 5, closed=True)


# ---------------------------------------------------------------- market stalls
STN = ['Fruit', 'Bread', 'Fish', 'Cloth', 'Pottery', 'Lamps', 'Herbs', 'Scrap']


@variants(ST, ['SM_Stall_' + n for n in STN])
def stall(b, i):
    r = b.rnd; cm = [('Fabric_Red', 'Fabric'), ('Fabric_Ochre', 'Fabric'), ('Fabric_Blue', 'Fabric'), ('Fabric_Green', 'Fabric_Ochre'), ('Fabric', 'Fabric_Blue'), ('Fabric_Red', 'Fabric_Ochre'), ('Fabric_Green', 'Fabric'), ('Leather', 'Fabric')][i]; W, D = 2.7, 1.5
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (W / 2 - .06), sy * (D / 2 - .06), 1.2 if sy < 0 else 1.35), (.1, .1, 2.4 if sy < 0 else 2.7), WD, .012)
    n = 9; w = (W + .3) / n
    for k in range(n):                                     # striped cloth roof
        x0 = -W / 2 - .15 + k * w; m = cm[k % 2]; pts = [(-D / 2 - .45, 2.12), (-D / 2, 2.42), (0, 2.52), (D / 2 + .15, 2.74)]
        for (y0, z0), (y1, z1) in zip(pts, pts[1:]): b.quad((x0, y0, z0), (x0 + w, y0, z0), (x0 + w, y1, z1), (x0, y1, z1), m); b.quad((x0, y1, z1 - .012), (x0 + w, y1, z1 - .012), (x0 + w, y0, z0 - .012), (x0, y0, z0 - .012), m)
        y, z = pts[0]; e = [(x0, z), (x0, z - .16), (x0 + w / 2, z - .25), (x0 + w, z - .16), (x0 + w, z)]; b.poly([(p, y, q) for p, q in e], m); b.poly([(p, y + .01, q) for p, q in e][::-1], m)
    b.box((0, 0, .86), (W, D - .1, .07), WP, .01); b.box((0, -D / 2 + .08, .45), (W - .1, .04, .75), WP, grain=(0, 0, 1)); b.box((0, .1, .25), (W - .15, D - .4, .04), WP)
    for k in range(3): b.box((-W / 3 + k * W / 3, -D / 2 + .05, .45), (.08, .04, .75), WD)
    top = .9
    def tray(x, y, fn, tilt=16):
        with b.at(T(x, y, top + .1), R(tilt, 'X')):
            b.box((0, 0, 0), (.78, .55, .05), WP); [b.box((0, q * .27, .05), (.8, .03, .12), WP) for q in (-1, 1)]; [b.box((q * .39, 0, .05), (.03, .55, .12), WP) for q in (-1, 1)]; fn()
    if i in (0, 6):
        for k in range(6):
            m = ['Fruit_Red', 'Fruit_Orange', 'Fruit_Green', 'Fruit_Orange', 'Fruit_Green', 'Fruit_Red'][k]
            def f():
                for u in range(7):
                    for v in range(4):
                        if i == 0: b.sphere((-.32 + u * .107 + r.uniform(-.01, .01), -.2 + v * .13, .08), .052, m, 8, 5)
                        elif (u + v) % 2 == 0: leaves(b, (-.32 + u * .107, -.2 + v * .13, .1), (.07, .07, .07), 10, .07, 'Leaf_Green' if k % 2 else 'Leaf_Rust')
            tray(-.88 + (k % 3) * .88, -.32 + (k // 3) * .62, f)
        if i == 6:
            for k in range(8): leaves(b, (-1.1 + k * .32, .35, 2.2), (.07, .07, .2), 26, .09, ['Leaf_Green', 'Leaf_Rust', 'Leaf_Plum'][k % 3], .6)
    elif i == 1:
        for k in range(26):
            with b.at(T(r.uniform(-1.2, 1.2), r.uniform(-.5, .5), top + .05 + r.uniform(0, .06)), R(r.uniform(0, 180)), S(2.2 if k % 3 else 1.1, 1, .8)): b.sphere((0, 0, .03), .085, 'Bread', 10, 5)
    elif i == 2:
        b.box((0, 0, top + .04), (W - .15, D - .3, .08), 'Linen', .02)
        for k in range(20):
            with b.at(T(-1.15 + (k % 10) * .25, -.3 + (k // 10) * .55, top + .12), R(r.uniform(70, 110))): fish(b, .34, r.choice(['Steel', 'Fish_Blue', 'Steel']))
    elif i == 3:
        for k in range(12): b.cyl((-1.15 + (k % 6) * .46, -.5, top + .12 + (k // 6) * .22), (-1.15 + (k % 6) * .46, .5, top + .12 + (k // 6) * .22), .11, ['Fabric_Red', 'Fabric_Blue', 'Fabric_Green', 'Fabric_Ochre', 'Fabric', 'Linen'][(k * 5) % 6], 10)
    elif i == 4:
        for k in range(18):
            s = r.uniform(.7, 1.3)
            with b.at(T(-1.15 + (k % 6) * .46, -.42 + (k // 6) * .42, top), S(s)): b.lathe(r.choice([[(.07, 0), (.13, .1), (.14, .18), (.07, .28), (.09, .33), (.07, .33), (.05, .28)], [(.06, 0), (.15, .12), (.17, .14), (.14, .14), (.05, .03)], [(.08, 0), (.1, .15), (.05, .3), (.06, .36), (.04, .36)]]), 12, r.choice(['Terracotta', 'Ceramic', 'CeramicBlue', 'Terracotta']))
    elif i == 5:
        for k in range(5):
            with b.at(T(-1.1 + k * .55, -.1, 0)): lantern(b, top, .55 + .1 * (k % 2))
        for k in range(4):
            with b.at(T(-.9 + k * .6, -.55, 1.55)): lantern(b, 0, .5); b.cyl((0, 0, .46), (0, 0, .75), .008, IR, 4)
    else:
        for k in range(9):
            with b.at(T(-1.1 + (k % 5) * .55, -.3 + (k // 5) * .6, top + .06), R(r.uniform(-15, 15), 'X'), R(r.uniform(0, 60))): b.gear(r.uniform(.12, .26), r.choice([9, 12, 15]), .05, r.choice([BR, CU, IR, SL]))
        b.pipe([(-1.2, .5, top + .08), (-.2, .5, top + .08), (-.2, .5, top + .5)], .06, CU, n=8)
    if i in (0, 3, 7): b.tube([(-W / 2 + .1, -D / 2, 2.2), (0, -D / 2 - .05, 2.05), (W / 2 - .1, -D / 2, 2.2)], .01, 'Rope', 4)


def fish(b, L, m, m2=None):
    pr = [(0, 0), (L * .1, L * .13), (L * .16, L * .33), (L * .12, L * .6), (L * .04, L * .85)]
    with b.at(S(1, 1, 1), R(90, 'Y'), S(1, .5, 1)):
        b.lathe(pr, 9, m)
        if m2:
            for q in (.25, .55): b.lathe([(L * .163, L * q), (L * .17, L * (q + .03)), (L * .15, L * (q + .09))], 9, m2)
    b.sheet([(L * .8, 0, 0), (L, 0, L * .14), (L * .95, 0, 0), (L, 0, -L * .14)], m2 or m, L * .02)


@asset(ST, 'SM_Kiosk_Abandoned')
def kiosk(b):
    P = circle(1.15, 6, a0=PI / 6); b.extrude(P, 0, .14, 'TrimDark')
    for i in range(6):
        p, q = Vector(P[i]), Vector(P[(i + 1) % 6]); d = q - p
        with b.at(T(p.x, p.y, 0), R(math.degrees(math.atan2(d.y, d.x)))):
            b.box((0, .03, 1.35), (.12, .12, 2.5), 'WoodPainted_Green', .01); b.box((d.length / 2, .04, .6), (d.length, .06, .95), 'WoodPainted_Green', .01, grain=(0, 0, 1)); b.box((d.length / 2, .02, 1.1), (d.length, .2, .06), WP, .01); b.box((d.length / 2, .03, 2.45), (d.length, .1, .25), 'WoodPainted_Green', .01)
            if i % 2 == 0: [b.box((d.length / 2, .0, 1.35 + k * .27), (d.length * 1.02, .035, .16), WP, .004, grain=(1, 0, 0)) for k in range(4)]
    b.lathe([(1.45, 2.5), (1.5, 2.58), (.9, 2.95), (.35, 3.45), (.12, 3.75), (.14, 3.85), (0, 4.1)], 6, 'Copper', smooth=False)


@asset(ST, 'SM_NoticeBoard')
def notice(b):
    for x in (-.8, .8): b.box((x, 0, 1.1), (.12, .12, 2.2), WD, .015)
    b.box((0, 0, 1.45), (1.6, .06, 1.05), WP); b.box((0, 0, 2.1), (1.95, .45, .06), 'Slate', .01)
    for k in range(9):
        with b.at(T(b.rnd.uniform(-.6, .6), -.035 - k * .001, b.rnd.uniform(1.15, 1.75)), R(b.rnd.uniform(-7, 7), 'Y')): b.quad((-.12, 0, -.16), (.12, 0, -.16), (.12, 0, .16), (-.12, 0, .16), 'Paper'); [b.box((0, -.002, .11 - q * .045), (.17 if q else .1, .001, .012), 'Black') for q in range(5)]


@variants(ST, ['SM_Planter_A', 'SM_Planter_B', 'SM_Planter_C', 'SM_Shrub'])
def planter(b, i):
    r = b.rnd
    def bloom(c, rad, n, m): [(lambda p: [b.add([p, p + Vector((math.cos(a + .5), math.sin(a + .5), .25)) * .022, p + Vector((math.cos(a), math.sin(a), .5)) * .042, p + Vector((math.cos(a - .5), math.sin(a - .5), .25)) * .022], [(0, 3, 2, 1), (1, 2, 3, 0)], m) for a in np.linspace(0, 2 * PI, 6)[:-1]] + [b.sphere(tuple(p + Vector((0, 0, .008))), .01, 'Straw', 5, 3)])(Vector(c) + Vector((r.uniform(-1, 1) * rad[0], r.uniform(-1, 1) * rad[1], r.uniform(.4, 1) * rad[2]))) for _ in range(n)]
    if i == 0:
        b.ring([(0, 0), (.03, .02), (.03, .1), (0, .13), (0, .47), (.05, .5), (.05, .57), (-.06, .57), (-.06, .5)], [(-.75, -.28), (.75, -.28), (.75, .28), (-.75, .28)], 'Trim'); b.box((0, 0, .53), (1.4, .46, .04), 'Soil'); bush(b, (0, 0, .72), (.7, .3, .26), 420, .1, 'LeafBeech'); bush(b, (0, -.3, .5), (.65, .12, .2), 130, .09, 'LeafIvy'); bloom((0, 0, .78), (.66, .27, .22), 34, 'Petal_Red')
    elif i == 1:
        for k in (-1, 0, 1):
            with b.at(T(k * .45, (k % 2) * .2, 0), S(1 - .15 * abs(k))): b.lathe([(0, .0), (.15, 0), (.22, .32), (.25, .33), (.255, .4), (.215, .405), (.2, .36)], 20, 'Terracotta'); b.poly([(*p, .36) for p in circle(.205, 16)], 'Soil'); bush(b, (0, 0, .56), (.27, .27, .24), 170, .1, ['LeafBeech', 'LeafAutumn', 'LeafIvy'][k + 1]); bloom((0, 0, .6), (.2, .2, .2), 7 if k else 0, 'Petal_Cream')
    elif i == 2:
        b.lathe([(0, 0), (.3, 0), (.3, .07), (.27, .09), (.16, .16), (.135, .26), (.14, .4), (.2, .46), (.3, .53), (.44, .7), (.49, .8), (.53, .83), (.53, .87), (.42, .87), (.4, .8)], 28, 'Trim'); b.poly([(*p, .81) for p in circle(.41, 20)], 'Soil'); bush(b, (0, 0, 1.08), (.52, .52, .38), 520, .11, 'LeafBeech'); bush(b, (0, 0, .84), (.56, .56, .16), 150, .09, 'LeafIvy'); bloom((0, 0, 1.1), (.42, .42, .38), 34, 'Petal_Cream')
    else:
        for _ in range(7): a = r.uniform(0, 6.3); b.tube([(0, 0, -.05), (.25 * math.cos(a), .25 * math.sin(a), .3), (.5 * math.cos(a), .5 * math.sin(a), r.uniform(.5, .8))], [.02, .014, .006], 'Bark', 5)
        bush(b, (0, 0, .5), (.75, .7, .52), 900, .115, 'LeafBeech')


@variants(ST, ['SM_Tree_Green', 'SM_Tree_Rust', 'SM_Tree_Plum'])
def tree(b, i):
    r = b.rnd; H = 3.0 + i * .3; tips = []; kind = ['LeafBeech', 'LeafAutumn', 'LeafAutumn'][i]
    def limb(p, d, L, rad, lv):
        pts = [p]; q = Vector(p); d = Vector(d); m = 7 if lv < 2 else 4
        for _ in range(m): d = (d + Vector((r.uniform(-.2, .2), r.uniform(-.2, .2), r.uniform(-.04, .15)))).normalized(); q = q + d * L / m; pts.append(tuple(q))
        b.tube(pts, [rad * (1 - .5 * k / m) * (1 + (.5 * math.exp(-k * 1.6) if lv == 0 else 0)) * r.uniform(.94, 1.06) for k in range(m + 1)], 'Bark', (12, 8, 6, 4)[lv], cap=False)
        if lv >= 3: tips.extend((Vector(pts[k]), d.copy()) for k in range(1, m + 1)); return
        if lv == 2: tips.append((q, d.copy()))
        for _ in range((5, 4, 3)[lv]):
            a = r.uniform(0, 6.3); limb(tuple(q), (d + Vector((math.cos(a), math.sin(a), r.uniform(-.1, .4))) * .85).normalized(), L * r.uniform(.56, .72), rad * (.5 if lv else .42), lv + 1)
    limb((0, 0, -.1), (r.uniform(-.12, .12), r.uniform(-.12, .12), 1), H, .2, 0); G_ = np.random.default_rng(i + 3); P, D, N = [], [], []
    for t, d in tips:
        for _ in range(9 if i else 11): v = G_.normal(size=3); v /= np.linalg.norm(v); P.append(np.array(t) + v * G_.uniform(.03, .46)); D.append(np.array(d) * .5 + v + (0, 0, -.25)); N.append(np.array((0, 0, 1.0)) + G_.normal(size=3) * .45)
    foliage(b, P, D, N, G_.uniform(.13, .25, len(P)), kind, bend=.25)
    with b.at(R(45)): b.ring([(0, 0), (0, .15), (-.02, .17), (-.13, .17), (-.13, .05)], [(-.62, -.62), (.62, -.62), (.62, .62), (-.62, .62)], 'Trim')
    b.poly([(*p, .09) for p in circle(.74, 4, a0=0)], 'Soil'); q = G_.uniform(0, 2 * PI, 60), G_.uniform(.2, .6, 60); foliage(b, np.c_[q[1] * np.cos(q[0]) * .8, q[1] * np.sin(q[0]) * .8, np.full(60, .1)], G_.normal(size=(60, 3)) * (1, 1, .05), np.tile((0, 0, 1.0), (60, 1)), G_.uniform(.07, .13, 60), kind)


@asset(ST, 'SM_Bollard')
def bollard(b): b.lathe([(.16, 0), (.16, .08), (.11, .14), (.095, .62), (.13, .68), (.13, .73), (.1, .78), (.06, .87), (0, .9)], 12, IR)


@asset(ST, 'SM_CanalRail_3m')
def canalrail(b):
    b.box((-1.5, 0, .5), (.24, .24, 1.0), 'Trim', .03); b.box((-1.5, 0, 1.03), (.3, .3, .08), 'Trim', .02); b.railing((-1.38, 0, .02), (1.38, 0, .02), .88, IR, 1)


@asset(ST, 'SM_Barricade')
def barricade(b):
    for x in (-.85, .85):
        for q in (-1, 1): b.bar((x, q * .32, 0), (x, 0, 1.0), .07, .07, WD)
    for z in (.55, .9): b.box((0, -.02, z), (2.2, .05, .18), WP, .008); [b.box((-.88 + k * .44, -.05, z), (.2, .012, .17), 'SignRed') for k in range(5)]


@asset(ST, 'SM_GuardBooth')
def booth(b):
    b.box((0, 0, .08), (1.5, 1.5, .16), 'Trim', .02)
    with b.at(T(-.65, -.65, 0)): wall(b, 1.3, .16, 2.6, [Op(.65, .16, .85, 2.1)], 'WoodPainted_Red', .06); wall_in(b, 1.3, .16, 2.6, [Op(.65, .16, .85, 2.1)], 'WoodPainted_Red', .07)
    for a, t in ((90, (.65, -.65)), (180, (.65, .65)), (270, (-.65, .65))):
        with b.at(T(*t), R(a)): o = Op(.65, 1.2, .6, .8); wall_in(b, 1.3, .16, 2.6, [o], 'WoodPainted_Red', .07); wall(b, 1.3, .16, 2.6, [o], 'WoodPainted_Red', .06); trim_path(b, [(.35, 1.2), (.35, 2.0), (.95, 2.0), (.95, 1.2)], .06, .03, 'SignCream')
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * .65, sy * .65, 1.38), (.13, .13, 2.5), WD, .012)
    b.lathe([(1.15, 2.58), (1.18, 2.66), (.55, 3.1), (.1, 3.4), (.12, 3.5), (0, 3.7)], 4, 'Slate', smooth=False, a0=45, a1=405)


@asset(ST, 'SM_CheckpointArm')
def arm(b):
    b.box((0, 0, .55), (.5, .5, 1.1), 'IronPlate', .02); b.box((0, 0, 1.14), (.6, .6, .1), IR, .02); b.cyl((0, -.32, .95), (0, .32, .95), .12, BR, 12)
    for k in range(10): b.box((.45 + k * .5, 0, .95), (.5, .12, .12), 'SignRed' if k % 2 else 'SignCream')
    b.box((-.55, 0, .95), (.5, .3, .35), IR, .03); b.sphere((0, 0, 1.28), .1, 'Crystal', 6, 4); b.box((5.5, 0, .45), (.12, .12, .9), IR, .01)


@variants(ST, ['SM_ToyHorse', 'SM_Bucket', 'SM_Outhouse', 'SM_RubblePile', 'SM_TimberPile', 'SM_BrickPile', 'SM_WheelBroken', 'SM_Drain', 'SM_WaterPump', 'SM_Lattice_Screen'])
def misc(b, i):
    r = b.rnd
    if i == 0:
        b.box((0, 0, .2), (.26, .09, .11), WP, .03); b.bar((.1, 0, .22), (.2, 0, .37), .06, .08, WP, .02); b.box((.24, 0, .38), (.12, .05, .06), WP, .015)
        for x in (-.09, .09): b.box((x, 0, .1), (.03, .08, .14), WP)
        for x in (-.1, .1): wheel(b, (x, -.06, .05), .05, .02, 6); wheel(b, (x, .06, .05), .05, .02, 6)
    elif i == 1:
        b.lathe([(0, .01), (.13, .01), (.13, 0), (.17, .3), (.155, .3), (.12, .03), (0, .03)], 14, WP); b.lathe([(.152, .13), (.158, .13), (.162, .17), (.156, .17)], 14, IR); b.tube([(.17 * math.cos(a), 0, .3 + .17 * math.sin(a)) for a in np.linspace(0, PI, 9)], .009, IR, 5)
    elif i == 2:
        for t, a in (((-.55, -.6), 0), ((.55, -.6), 90), ((.55, .6), 180), ((-.55, .6), 270)):
            with b.at(T(*t), R(a)):
                L = 1.1 if a % 180 == 0 else 1.2
                for k in range(7): b.box((L * (k + .5) / 7, 0, 1.05 + r.uniform(-.03, .03)), (L / 7 - .008, .04, 2.1), WP, .004, grain=(0, 0, 1))
        with b.at(T(0, -.64, 1.55), R(90, 'X')): b.ringplate(circle(.12, 14), circle(.06, 14), -.02, .02, WD)
        b.box((.42, -.65, 1.0), (.05, .06, .18), IR); b.bar((0, -.85, 2.05), (0, .85, 2.4), 1.45, .07, 'WoodDark', up=(0, 0, 1)); leaves(b, (-.75, .2, .35), (.3, .5, .35), 90, .16, 'Leaf_Green'); leaves(b, (0, .3, 2.45), (.5, .4, .07), 40, .12, 'Leaf_Green')
    elif i == 3:
        for k in range(46):
            q = r.random() ** .6 * 1.2; a = r.uniform(0, 6.3); s = r.uniform(.12, .36)
            with b.at(T(q * math.cos(a), q * math.sin(a), max(.03, (1.2 - q) * .42 - .02)), R(r.uniform(0, 90)), R(r.uniform(-35, 35), 'X')): b.box((0, 0, 0), (s, s * .7, s * .55), r.choice(['Ashlar', 'Rubble', 'Brick', 'Trim']), .02)
        b.lathe([(1.25, -.02), (.7, .2), (0, .48)], 12, 'Dirt')
    elif i == 4:
        for k in range(4):
            for j in range(5 - k): b.box((r.uniform(-.1, .1), -.5 + j * .26 + k * .13, .11 + k * .2), (3.2 + r.uniform(-.3, .3), .23, .18), 'WoodPale', .012)
    elif i == 5:
        for k in range(6):
            for j in range(5):
                for m in range(4 if k < 5 else 2): b.box((-.4 + m * .245 + r.uniform(-.008, .008), -.28 + j * .125, .045 + k * .08), (.23, .11, .072), 'Brick', .006)
    elif i == 6:
        with b.at(T(0, 0, .1), R(78, 'X')): wheel(b, (0, 0, 0), .62, .09, 10)
        b.bar((.2, .3, .05), (.8, .55, .04), .04, .045, WP)
    elif i == 7:
        b.box((0, 0, .0), (.8, .5, .03), IR); [b.box((-.33 + k * .083, 0, .018), (.035, .42, .02), 'Black') for k in range(9)]
    elif i == 8:                                           # public water outlet
        b.lathe([(.3, 0), (.3, .12), (.18, .2), (.16, 1.05), (.22, 1.12), (.22, 1.2), (.1, 1.35), (0, 1.42)], 8, IR, smooth=False); b.pipe([(0, -.1, .85), (0, -.42, .85), (0, -.42, .68)], .045, BR, n=10); b.tube([(.16, 0, 1.0), (.38, 0, 1.15), (.42, 0, .75)], .022, BR, 6)
        with b.at(T(0, -.45, 0)): b.box((0, 0, .15), (.75, .6, .3), 'Trim', .03); b.box((0, 0, .301), (.6, .45, .01), 'PipeWater')
        b.pipe([(.25, .1, 0), (.25, .1, .7), (.12, .1, .7)], .06, 'Glass_Pipe', fmat=BR, n=10); b.pipe([(.25, .1, 0), (.25, .1, .7), (.12, .1, .7)], .035, 'PipeWater', flange=False, n=8)
    else:
        b.box((0, 0, 1.0), (1.5, .03, 1.9), 'Paper'); [b.box((-.72 + k * .16, 0, 1.0), (.025, .06, 1.9), WD) for k in range(10)]; [b.box((0, 0, .1 + k * .2), (1.5, .055, .025), WD) for k in range(10)]


FN = ['THE LAST COIN', 'APOTHECARY', 'HEARTH & CRUST', 'TINKER & SPRING', 'LAMPWRIGHT', 'CHANDLER', 'DRAPER', 'BOOTMAKER', 'FISHMONGER', 'TEA & SPICE', 'IRONMONGER', 'CLOCKMAKER', 'BOOKBINDER', 'PIPEWRIGHT', 'GLAZIER', 'COOPER', 'TRANSPORT OFFICE', 'CLINIC', 'COLLECTION DEPOT']
for n_ in FN:
    def f_(b, n_=n_):
        b.text(n_, .5 if len(n_) < 15 else .42, .03, 'SignGold'); w = len(n_) * .19 + .5; trim_path(b, [(-w, -.22), (-w, .22), (w, .22), (w, -.22)], -.025, .015, 'SignGold', closed=True)
    ASSETS['SM_Sign_' + n_.title().replace(' ', '').replace('&', 'And')] = dict(cat='Props/Signs', fn=f_, sign=n_)
HS = ['Bottle', 'Loaf', 'Boot', 'Gear', 'Coin', 'Fish', 'Key', 'Clock', 'Closed']


@variants('Props/Signs', ['SM_HangSign_' + n for n in HS])
def hsign(b, i):
    hang_sign(b, 0); y = -.62
    with b.at(T(0, y, -.52), R(90)):
        P = circle(.36, 18) if i in (3, 4, 7) else [(-.42, -.28), (.42, -.28), (.42, .28), (-.42, .28)]
        with b.at(R(90, 'X')): b.extrude(P, -.03, .03, 'WoodPainted_Green' if i % 2 else 'WoodPainted_Red', bottom=True)
        for q in (-.25, .25): b.cyl((q, 0, .25), (q, 0, .5), .008, IR, 4)
        for s in (0, 180):
            with b.at(R(s), T(0, -.035, 0)):
                m = 'SignGold'; e = lambda pts: b.poly([(p[0], 0, p[1]) for p in pts], m)
                if i == 0: e([(-.09, -.2), (.09, -.2), (.09, .05), (.035, .1), (.035, .2), (-.035, .2), (-.035, .1), (-.09, .05)])
                elif i == 1: e([(-.26 * math.cos(a) * -1, -.1 + .26 * math.sin(a)) for a in np.linspace(0, PI, 10)])
                elif i == 2: e([(-.12, .2), (-.12, -.18), (.22, -.18), (.22, -.06), (.05, .0), (.05, .2)])
                elif i == 3:
                    with b.at(R(90, 'X')): b.gear(.26, 10, .02, m)
                elif i == 4: e(circle(.24, 16)); b.text('1', .3, .02, WD)
                elif i == 5: e([(-.28, 0), (-.1, -.12), (.12, -.05), (.28, -.13), (.24, 0), (.28, .13), (.12, .05), (-.1, .12)])
                elif i == 6: b.box((.05, 0, 0), (.34, .01, .05), m); e([(-.16 + .09 * math.cos(a), .09 * math.sin(a)) for a in np.linspace(0, 2 * PI, 13)[:-1]]); b.box((.18, 0, -.06), (.05, .01, .1), m)
                elif i == 7: clockface(b, .3)
                else: b.text('CLOSED', .2, .015, m)


def clockface(b, r, hands=(2.3, 11)):
    """Dial facing -y at origin."""
    with b.at(R(90, 'X')): b.lathe([(0, .02), (r, .02)], 32, 'Paper', smooth=False); b.ringplate(circle(r * 1.12, 32), circle(r * .96, 32), 0, .05 + r * .05, BR)
    for k in range(12):
        a = k * PI / 6; b.bar((r * .72 * math.sin(a), -.028, r * .72 * math.cos(a)), (r * .9 * math.sin(a), -.028, r * .9 * math.cos(a)), .008, r * (.07 if k % 3 == 0 else .035), 'Black', up=(0, 1, 0))
    for h, L, w in ((hands[0] / 12, .5, .06), (hands[1] / 12, .8, .04)) if hands else (): a = h * 2 * PI; b.bar((-r * .12 * math.sin(a), -.045, -r * .12 * math.cos(a)), (r * L * math.sin(a), -.045, r * L * math.cos(a)), .012, r * w, 'Black', up=(0, 1, 0))
    with b.at(R(90, 'X')): b.cyl((0, 0, .02), (0, 0, .07), r * .06, BR, 10)


@variants('Hero/Clock', ['SM_ClockHand_Hour', 'SM_ClockHand_Minute'], grime=0)
def clockhand(b, i):
    """Separate hand for a dial of radius 1 m that faces -y; turn it about its own Y axis, 0 = twelve o'clock."""
    L, w, y = ((.52, .06, -.045), (.8, .042, -.062))[i]; b.bar((0, y, -.16), (0, y, L * .78), .012, w, 'Black', up=(0, 1, 0)); b.poly([(-w * 1.15, y - .006, L * .74), (w * 1.15, y - .006, L * .74), (0, y - .006, L)], 'Black'); b.poly([(-w * 1.15, y + .006, L * .74), (0, y + .006, L), (w * 1.15, y + .006, L * .74)], 'Black')
    for p, q in (((-w * 1.15, L * .74), (w * 1.15, L * .74)), ((w * 1.15, L * .74), (0, L)), ((0, L), (-w * 1.15, L * .74))): b.poly([(p[0], y + .006, p[1]), (q[0], y + .006, q[1]), (q[0], y - .006, q[1]), (p[0], y - .006, p[1])], 'Black')
    with b.at(R(90, 'X')): b.cyl((0, 0, -y - .01), (0, 0, -y + .012), .075, BR, 12)


# ---------------------------------------------------------------- vehicles
@asset(VE, 'SM_Cart_Hand')
def handcart(b):
    b.box((0, 0, .62), (1.7, .95, .06), WP); wheel(b, (0, -.58, .48), .48, .07, 10); wheel(b, (0, .58, .48), .48, .07, 10); b.cyl((0, -.6, .48), (0, .6, .48), .03, IR, 8)
    for q in (-1, 1): b.box((0, q * .47, .82), (1.7, .04, .36), WP, .006); b.bar((-.8, q * .36, .6), (-2.0, q * .3, .85), .06, .06, WD, .01); b.box((q * .84, 0, .82), (.04, .95, .36), WP, .006)
    b.box((.7, 0, .28), (.07, .07, .56), WD)
    for k in range(3):
        with b.at(T(-.5 + k * .5, 0, .66), S(.8)): barrel(b, .62, .24)


def wagon_base(b, L=3.4, W=1.6, r1=.62, r2=.78, h=1.0):
    b.box((0, 0, h), (L, W, .09), WP)
    for x, r in ((-L / 2 + .5, r2), (L / 2 - .5, r1)):
        for q in (-1, 1): wheel(b, (x, q * (W / 2 + .1), r), r, .1, 12)
        b.box((x, 0, r), (.14, W + .1, .14), WD, .02); b.box((x, 0, (r + h) / 2), (.3, W * .6, h - r), WD)
        for q in (-1, 1): b.tube([(x - .5, q * .55, h - .06), (x, q * .55, h - .22), (x + .5, q * .55, h - .06)], .03, IR, 5)
    b.box((0, 0, h - .1), (L, .14, .14), WD)


@asset(VE, 'SM_Wagon_Open')
def wagon(b):
    wagon_base(b)
    for q in (-1, 1):
        for z in (1.18, 1.4, 1.62): b.box((0, q * .8, z), (3.4, .04, .19), WP, .006)
        for x in (-1.5, -.5, .5, 1.5): b.box((x, q * .84, 1.4), (.09, .06, .75), WD)
        b.box((q * 1.7, 0, 1.4), (.05, 1.6, .65), WP, .006)
    b.bar((1.7, -.4, .8), (3.6, -.35, .7), .08, .08, WD); b.bar((1.7, .4, .8), (3.6, .35, .7), .08, .08, WD); b.bar((3.6, -.35, .7), (3.6, .35, .7), .08, .08, WD)


@asset(VE, 'SM_Wagon_Smuggler')
def covered(b):
    wagon_base(b, 4.0, 1.75, .66, .85, 1.08)
    for q in (-1, 1): b.box((0, q * .87, 1.35), (4.0, .05, .5), 'WoodPainted_Green', .008); b.box((0, q * .9, 1.6), (4.05, .07, .07), WD)
    n = 10; P = [(.9 * math.cos(a), 1.58 + 1.25 * math.sin(a)) for a in np.linspace(0, PI, n + 1)]; X = np.linspace(-2.0, 2.0, 9)
    V = [(x, y, z - (.05 if i % 2 else 0) * math.sin(PI * j / n)) for i, x in enumerate(X) for j, (y, z) in enumerate(P)]; m = n + 1
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(8) for j in range(n)]; b.add(V, F, 'Fabric', smooth=True); b.add([(x, y * .985, z - .015) for x, y, z in V], [f[::-1] for f in F], 'Fabric', smooth=True)
    for x in X[::2]: b.tube([(x, y * 1.01, z + .01) for y, z in P], .022, WD, 5)
    b.poly([(-1.98, y, z) for y, z in P][::-1], 'Fabric_Ochre'); b.poly([(-1.97, y, z) for y, z in P], 'Fabric_Ochre')
    b.box((2.35, 0, 1.45), (.45, 1.5, .07), WP, .01); b.box((2.15, 0, 1.7), (.06, 1.5, .4), WP, .01)
    for q in (-.4, .4): b.bar((2.0, q, .85), (4.3, q * .9, .72), .08, .08, WD)
    with b.at(T(2.1, .95, 1.75)): lantern(b, 0, .5)


@asset(VE, 'SM_SteamCarriage')
def carriage(b):
    """Self-driving steam carriage echoing the reference picture."""
    for x, r in ((-1.1, .85), (1.15, .62)):
        for q in (-1, 1): wheel(b, (x, q * .86, r), r, .1, 14, 'WoodDark', IR, BR)
        b.cyl((x, -.9, r), (x, .9, r), .05, IR, 8); [b.tube([(x - .55, q * .5, .98), (x, q * .5, .8), (x + .55, q * .5, .98)], .035, BR, 6) for q in (-1, 1)]
    b.box((0, 0, 1.0), (3.1, .75, .12), WD, .03)
    side = [(-.95, 1.05), (.55, 1.05), (.72, 1.35), (.72, 1.75), (.5, 1.8), (.45, 1.55), (-.55, 1.5), (-.8, 1.62), (-1.15, 2.05), (-1.35, 2.0), (-1.2, 1.4)]
    with b.at(T(0, .62, 0), R(90, 'X')): b.extrude(side, 0, 1.24, 'WoodPainted_Red', 'WoodPainted_Red')
    for q in (-1, 1):
        with b.at(S(1, -q, 1)): trim_path(b, side, -.04, .02, BR, -.62, closed=True)
    b.box((-.5, 0, 1.62), (.75, 1.1, .16), 'Leather', .05); b.box((-.95, 0, 1.95), (.16, 1.1, .55), 'Leather', .05)
    with b.at(T(-1.55, 0, 1.55)):                           # boiler at the back
        b.lathe([(.42, -.5), (.44, -.45), (.44, .5), (.36, .72), (.2, .82), (.2, .9)], 18, CU, cap=True); [b.lathe([(.445, z), (.47, z), (.47, z + .06), (.445, z + .06)], 18, BR) for z in (-.4, 0, .4)]
        b.cyl((-.1, 0, .85), (-.1, 0, 1.6), .1, IR, 12)
        b.pipe([(.3, .3, .3), (.75, .3, .3), (.75, .3, -.4)], .05, BR, n=8); b.box((-.43, 0, -.2), (.08, .35, .35), IR, .02); b.box((-.47, 0, -.2), (.02, .22, .2), 'Ember')
    b.cyl((1.05, 0, 1.1), (.75, 0, 1.75), .025, BR, 8)
    with b.at(T(.74, 0, 1.78), R(65, 'Y')): b.tube([(.2 * math.cos(a), .2 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 17)[:-1]], .018, WD, 6, closed=True); [b.bar((0, 0, 0), (.2 * math.cos(a), .2 * math.sin(a), 0), .015, .015, BR) for a in (0, 2.1, 4.2)]
    for q in (-1, 1):
        with b.at(T(1.2, q * .55, 1.05)): lantern(b, 0, .55)
    with b.at(T(-1.1, -.66, 1.15), R(90, 'X')): b.gear(.3, 14, .06, BR)
    b.box((1.55, 0, .95), (.5, 1.0, .08), WD, .02)


@asset(VE, 'SM_StreetCleaner')
def cleaner(b):
    b.box((0, 0, .75), (2.2, 1.2, .5), 'IronPlate', .05)
    with b.at(T(-.3, 0, 1.0)): b.lathe([(.5, 0), (.52, .05), (.52, .7), (.4, .92), (.15, 1.0), (.15, 1.15), (0, 1.15)], 20, SL); [b.lathe([(.525, z), (.55, z), (.55, z + .05), (.525, z + .05)], 20, BR) for z in (.15, .55)]
    for x in (-.75, .75):
        for q in (-1, 1): wheel(b, (x, q * .7, .4), .4, .12, 8, IR, IR)
    with b.at(T(1.35, 0, .35), R(90, 'X')): b.cyl((0, 0, -.7), (0, 0, .7), .12, WD, 10); [b.bar((.1 * math.cos(a), .1 * math.sin(a), z), (.34 * math.cos(a + .3), .34 * math.sin(a + .3), z), .03, .1, 'Straw') for z in np.linspace(-.65, .65, 9) for a in np.linspace(0, 2 * PI, 11)[:-1]]
    for q in (-1, 1): b.bar((.9, q * .72, .6), (1.4, q * .75, .36), .05, .1, IR)
    with b.at(T(.65, 0, 1.02)): b.lathe([(.16, 0), (.2, .1), (.2, .16), (0, .16)], 10, BR); b.lathe([(.1, .1), (.13, .35), (.07, .55), (0, .7)], 6, 'Crystal', smooth=False); [b.tube([(.18 * math.cos(a), .18 * math.sin(a), .14), (.21 * math.cos(a), .21 * math.sin(a), .5), (0, 0, .85)], .015, BR, 5) for a in (0, 2.1, 4.2)]
    b.pipe([(.15, .35, 1.5), (.45, .35, 1.5), (.45, .35, 1.0)], .06, CU, n=10); b.pipe([(-.8, -.4, 1.2), (-1.25, -.4, 1.2), (-1.25, -.4, .35)], .07, CU, n=10); b.cyl((-1.1, .4, 1.0), (-1.1, .4, 2.0), .08, IR, 10)


# ---------------------------------------------------------------- roof furniture
@variants(RF, ['SM_Chimney_' + c for c in 'ABCDE'])
def chims(b, i): chimney(b, 0, 0, 0, i, 1.9)


@variants(RF, ['SM_Vent_A', 'SM_Vent_B', 'SM_Vent_C'])
def vents(b, i):
    if i == 0: b.lathe([(.22, 0), (.22, .1), (.15, .16), (.15, .8)], 14, SL); b.lathe([(.15, .8), (.34, .86), (.36, .98), (.26, 1.14), (.08, 1.24), (0, 1.26)], 14, SL)
    elif i == 1: b.pipe([(0, 0, -.1), (0, 0, 1.0), (.55, 0, 1.0)], .2, CU, n=14, bend=.35); b.lathe([(.3, 0), (.3, .08), (.21, .12)], 14, IR); b.cyl((.5, 0, 1.0), (.56, 0, 1.0), .18, 'Soot', 12)
    else:
        b.box((0, 0, .4), (1.2, .9, .8), 'IronPlate', .03); b.box((0, 0, .84), (1.35, 1.05, .1), IR, .02)
        for s in (-1, 1): [b.box((0, s * .46, .18 + k * .11), (.95, .05, .04), SL) for k in range(6)]


@variants(RF, ['SM_WaterTank_A', 'SM_WaterTank_B'])
def tanks(b, i):
    if i == 0:
        for sx in (-1, 1):
            for sy in (-1, 1): b.bar((sx * .85, sy * .85, 0), (sx * .65, sy * .65, 1.5), .13, .13, WD, .015)
        for s in (-1, 1): b.bar((s * .8, -.8, .3), (s * .7, .7, 1.3), .06, .1, WD); b.bar((-.8, s * .8, .3), (.7, s * .7, 1.3), .06, .1, WD); b.box((0, s * .68, 1.5), (1.7, .14, .14), WD, .01)
        for k in range(7): b.box((0, -.75 + k * .25, 1.61), (1.75, .23, .06), WP, .006)
        with b.at(T(0, 0, 1.64)): b.lathe([(.85, 0), (.88, .05), (.84, 1.5)], 24, WP); [b.lathe([(.86, z), (.885, z), (.885, z + .05), (.86, z + .05)], 24, IR) for z in (.12, .5, .9, 1.3)]; b.lathe([(0, 1.48), (1.0, 1.48), (1.02, 1.54), (.5, 1.95), (.08, 2.2), (.08, 2.32), (0, 2.36)], 24, CU)
        b.pipe([(.5, 0, 1.6), (.5, 0, .3), (1.2, 0, .3), (1.2, 0, 0)], .07, 'Glass_Pipe', fmat=BR, n=10); b.pipe([(.5, 0, 1.6), (.5, 0, .3), (1.2, 0, .3), (1.2, 0, 0)], .045, 'PipeWater', flange=False, n=8)
    else:
        for x in (-.8, .8): b.box((x, 0, .25), (.2, 1.1, .5), 'IronPlate', .02)
        with b.at(T(-1.25, 0, 1.0), R(90, 'Y')): b.lathe([(0, -.22), (.4, -.12), (.62, .1), (.64, .2), (.64, 2.3), (.62, 2.4), (.4, 2.62), (0, 2.72)], 22, SL); [b.lathe([(.645, z), (.67, z), (.67, z + .07), (.645, z + .07)], 22, BR) for z in (.3, .95, 1.55, 2.15)]
        b.cyl((0, 0, 1.6), (0, 0, 1.8), .2, BR, 12); b.pipe([(.9, 0, 1.6), (.9, 0, 1.95), (1.7, 0, 1.95), (1.7, 0, 0)], .08, CU, n=10); valve(b, (1.7, 0, .9), .16)


def valve(b, c, r, ax='Y', m='SignRed'):
    with b.at(T(*c), R(90, 'X')):
        b.cyl((0, 0, 0), (0, 0, r * 1.1), r * .12, BR, 8); b.tube([(r * math.cos(a), r * math.sin(a), r * 1.1) for a in np.linspace(0, 2 * PI, 17)[:-1]], r * .12, m, 6, closed=True)
        for k in range(4): a = k * PI / 2; b.bar((0, 0, r * 1.1), (r * math.cos(a), r * math.sin(a), r * 1.1), r * .12, r * .12, m)


@variants(RF, ['SM_RoofMachine_A', 'SM_RoofMachine_B', 'SM_RoofMachine_C'])
def rmach(b, i):
    if i == 0:
        b.box((0, 0, .15), (2.4, 1.4, .3), 'IronPlate', .03)
        with b.at(T(-.5, 0, .3)): b.lathe([(.55, 0), (.57, .1), (.57, 1.0), (.4, 1.3), (.14, 1.4), (.14, 1.7), (.2, 1.75), (.2, 1.82), (0, 1.82)], 20, CU); [b.lathe([(.575, z), (.6, z), (.6, z + .06), (.575, z + .06)], 20, BR) for z in (.2, .8)]
        with b.at(T(.65, -.45, .95), R(90, 'X')): b.gear(.5, 18, .1, BR); b.cyl((0, 0, -.7), (0, 0, .1), .06, IR, 8)
        with b.at(T(1.12, -.45, .5), R(90, 'X'), R(7)): b.gear(.27, 10, .1, CU, 4)
        b.box((.65, .2, .65), (.7, .5, .7), IR, .03); b.pipe([(-.1, .3, .9), (.35, .3, 1.35), (.65, .3, 1.35), (.65, .3, 1.0)], .07, BR, n=10); valve(b, (-.5, -.6, .7), .14)
    elif i == 1:
        b.box((0, 0, .1), (2.0, 2.0, .2), 'TrimDark', .03); b.lathe([(.85, .2), (.85, .9), (.95, .95), (.95, 1.05), (.8, 1.05), (.8, .7), (0, .7)], 24, SL)
        for k in range(6):
            with b.at(R(k * 60), R(24, 'X')): b.box((.38, 0, .82), (.68, .3, .03), BR)
        b.cyl((0, 0, .5), (0, 0, 1.0), .12, IR, 10); [b.tube([(.95 * math.cos(a), .95 * math.sin(a), 1.02), (.4 * math.cos(a), .4 * math.sin(a), 1.18), (0, 0, 1.2)], .02, IR, 5) for a in np.linspace(0, 2 * PI, 9)[:-1]]; b.pipe([(.8, 0, .45), (1.4, 0, .45), (1.4, 0, 0)], .12, CU, n=12)
    else:
        b.box((0, 0, .2), (1.6, 1.2, .4), 'IronPlate', .03)
        for x in (-.45, 0, .45):
            with b.at(T(x, 0, .4)): b.lathe([(.16, 0), (.16, .7), (.12, .8), (.05, .84), (.05, 1.0)], 12, BR if x else 'Glass_Pipe')
        with b.at(T(0, 0, .45)): b.lathe([(.08, 0), (.11, .3), (.06, .55), (0, .7)], 6, 'Crystal', smooth=False)
        b.pipe([(-.45, 0, 1.35), (-.45, 0, 1.6), (.45, 0, 1.6), (.45, 0, 1.35)], .05, CU, n=8); b.box((0, -.62, .45), (.5, .08, .3), BR, .02)


def cloth(b, x, w, h, sg, y=0.0, m='Linen'):
    """One pegged piece of washing: folds from the pegs, a hem, wooden pegs and sometimes a stitched patch."""
    r = b.rnd; n, k = max(8, int(w / .055)), max(7, int(h / .11)); ph, f = r.uniform(0, 6), r.choice([2, 3, 3, 4]); q = n + 1; am = r.uniform(.025, .055); cut = r.random(); V = []
    for v in range(k + 1):
        for u in range(n + 1):
            s, t = u / n, v / k; g = .035 * abs(math.sin(PI * s * 2)) * (1 - t) ** 2; sl = (.06 * math.sin(ph + 7 * s)) * t if cut < .3 else 0
            V.append((x + w * (s + (.5 - s) * .05 * math.sin(PI * t)), y + am * math.sin(ph + s * f * 2 * PI + t * .8) * (.25 + .9 * t) + .02 * math.sin(ph * 2 + s * 17 + t * 5) * t, sg(x + w * s) - g - h * t + sl))
    F = [(v * q + u, (v + 1) * q + u, (v + 1) * q + u + 1, v * q + u + 1) for v in range(k) for u in range(n)]; b.add(V, F, m, smooth=True); B_ = [(a, c + .006, d) for a, c, d in V]; b.add(B_, [e[::-1] for e in F], m, smooth=True)
    b.tube([V[k * q + u] for u in range(0, n + 1, 2)], .006, m, 4)
    for u in ([0, n // 2, n] if w > .7 else [0, n]): p = V[u]; [b.box((p[0], y + e, sg(p[0]) - .012), (.012, .008, .075), 'WoodPale') for e in (-.012, .016)]
    if r.random() < .4:                                    # mended with whatever was to hand
        u0, v0, du, dv = r.randrange(1, max(2, n - 5)), r.randrange(2, max(3, k - 3)), 4, 2; m2 = r.choice([c for c in ('Fabric', 'Fabric_Red', 'Fabric_Blue', 'Fabric_Ochre', 'Fabric_Green') if c != m]); W_ = [V[v * q + u] for v in range(v0, v0 + dv + 1) for u in range(u0, u0 + du + 1)]
        b.add([(a, c - .006, d) for a, c, d in W_], [(v * 5 + u, (v + 1) * 5 + u, (v + 1) * 5 + u + 1, v * 5 + u + 1) for v in range(dv) for u in range(du)], m2, smooth=True)


WASH = ['Linen', 'Linen', 'Linen', 'Fabric', 'Fabric', 'Fabric_Red', 'Fabric_Blue', 'Fabric_Ochre', 'Fabric_Green']


@variants(RF, ['SM_Laundry_A', 'SM_Laundry_B', 'SM_Laundry_C'])
def laundry(b, i):
    r = b.rnd; L = (4.0, 5.5, 3.2)[i]
    for q in (-1, 1): b.box((q * L / 2, 0, 1.05), (.09, .09, 2.1), WD, .01); b.box((q * L / 2, 0, 2.0), (.07, .8, .07), WD, .008); [b.bar((q * L / 2, s * .35, 0), (q * L / 2, 0, .5), .06, .06, WD, .006) for s in (-1, 1)]
    for y in ((-.33, .33) if i < 2 else (0,)):
        sg = lambda x: 2.0 - .18 * (1 - (2 * x / L) ** 2); b.tube([(x, y, sg(x)) for x in np.linspace(-L / 2, L / 2, 13)], .007, 'Rope', 5); x = -L / 2 + .3
        while x < L / 2 - .7: w = r.uniform(.45, 1.0); cloth(b, x, w, r.uniform(.6, 1.25), sg, y, r.choice(WASH)); x += w + r.uniform(.05, .25)


@variants(RF, ['SM_RoofShed', 'SM_RoofGarden_A', 'SM_RoofGarden_B', 'SM_PigeonLoft', 'SM_Skylight', 'SM_BirdNest', 'SM_Weathervane'])
def rmisc(b, i):
    r = b.rnd
    if i == 0:
        for t, a, L in (((-1, -.75), 0, 2.0), ((1, -.75), 90, 1.5), ((1, .75), 180, 2.0), ((-1, .75), 270, 1.5)):
            with b.at(T(*t), R(a)): [b.box((L * (k + .5) / 10, 0, 1.0), (L / 10 - .008, .05, 2.0), WP, .004, grain=(0, 0, 1)) for k in range(10)]
        with b.at(T(-.3, -.79, .02)): door_leaf(b, .8, 1.8, 'Plank', 'WoodPainted_Blue')
        b.bar((0, -1.0, 2.0), (0, 1.0, 2.35), 2.3, .08, 'WoodDark'); [b.bar((-1.05 + k * .3, -1.02, 2.06), (-1.05 + k * .3, 1.0, 2.41), .27, .03, 'Slate') for k in range(8)]
    elif i == 1:
        for y in (-.75, .75): b.box((0, y, .22), (2.8, .9, .44), WP, .02); b.box((0, y, .44), (2.65, .75, .04), 'Soil'); [leaves(b, (-1.1 + k * .37, y + r.uniform(-.15, .15), .66), (.18, .22, .2), 34, .15, r.choice(['Leaf_Green', 'Leaf_Green', 'Leaf_Rust']), .2) for k in range(7)]; [b.sphere((r.uniform(-1.2, 1.2), y + r.uniform(-.25, .25), .56), .05, 'Fruit_Red', 7, 4) for _ in range(6)]
        for k in range(4): b.cyl((-1.2 + k * .8, .75, .4), (-1.2 + k * .8, .75, 1.5), .015, WD, 5); leaves(b, (-1.2 + k * .8, .75, 1.05), (.12, .12, .4), 40, .13, 'Leaf_Green')
    elif i == 2:
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((sx * 1.2, sy * .9, 1.1), (.09, .09, 2.2), WD, .01)
        for k in range(7): b.box((-1.3 + k * .43, 0, 2.24), (.06, 2.1, .08), WD)
        for sy in (-1, 1): b.box((0, sy * .9, 2.16), (2.7, .08, .1), WD)
        leaves(b, (0, 0, 2.35), (1.4, 1.0, .16), 420, .18, 'Leaf_Green'); leaves(b, (0, 0, 2.2), (1.3, .95, .2), 60, .12, 'Petal_Cream'); leaves(b, (1.2, .9, 1.2), (.15, .15, 1.0), 110, .15, 'Leaf_Green'); b.box((0, .3, .42), (1.4, .4, .06), WP, .01); [b.box((q * .55, .3, .2), (.08, .35, .4), WD) for q in (-1, 1)]
    elif i == 3:
        [b.box((sx * .7, sy * .4, .3), (.09, .09, .6), WD) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, 1.0), (1.6, 1.0, .85), WP, .02, grain=(0, 0, 1)); gable_roof(b, -.8, .8, -.5, .5, 1.42, 32, 'Slate', 'x', .15, WP)
        for x in (-.5, 0, .5):
            for z in (.82, 1.15): b.box((x, -.505, z), (.2, .02, .2), 'Black'); b.box((x, -.56, z - .12), (.3, .12, .02), WD)
    elif i == 4:
        b.box((0, 0, .18), (1.9, 1.3, .36), 'Trim', .02)
        for s in (-1, 1):
            q = [(-.9, s * .6, .36), (.9, s * .6, .36), (.9, 0, .85), (-.9, 0, .85)]; b.poly(q if s < 0 else q[::-1], 'Glass_Lit', uvs=[[(0, 0), (2, 0), (2, 1), (0, 1)][::-s if s < 0 else -1]]); [b.bar((-.9 + k * .45, s * .6, .37), (-.9 + k * .45, 0, .87), .04, .05, IR) for k in range(5)]
            t = [(s * .9, -.6, .36), (s * .9, .6, .36), (s * .9, 0, .85)]; b.poly(t if s > 0 else t[::-1], 'Glass_Dark')
        b.box((0, 0, .88), (1.9, .08, .06), CU, .01)
    elif i == 5:
        for k in range(30): a = r.uniform(0, 6.3); q = r.uniform(.1, .17); b.bar((q * math.cos(a), q * math.sin(a), .02 + r.uniform(0, .08)), (q * math.cos(a + 1.5), q * math.sin(a + 1.5), .03 + r.uniform(0, .08)), .012, .012, 'Straw')
        [b.sphere((x, y, .06), .028, 'Ceramic', 7, 5, 1.25) for x, y in ((0, .03), (.05, -.02), (-.04, -.03))]
    else:
        b.cyl((0, 0, 0), (0, 0, 1.6), .025, IR, 6); b.bar((-.4, 0, 1.15), (.4, 0, 1.15), .02, .02, IR); b.bar((0, -.4, 1.15), (0, .4, 1.15), .02, .02, IR); b.bar((-.5, 0, 1.55), (.45, 0, 1.55), .02, .03, BR); b.sheet([(.45, 0, 1.42), (.72, 0, 1.55), (.45, 0, 1.68)], BR); b.sheet([(-.5, 0, 1.55), (-.72, 0, 1.75), (-.72, 0, 1.35)], BR); b.sphere((0, 0, 1.62), .06, BR, 8, 5)


@variants(RF, ['SM_Statue_Lion', 'SM_Gargoyle'])
def statue(b, i):
    m = 'Trim'
    if i == 0:                                             # recumbent lion on plinth
        b.box((0, 0, .15), (1.7, .7, .3), 'TrimDark', .03)
        for c, s, rr in (((-.25, 0, .58), (1.7, .9, .95), .33), ((.32, 0, .82), (1.0, 1.0, 1.05), .33), ((.55, 0, 1.12), (1.05, .95, 1.0), .2), ((-.6, .17, .5), (1.2, .7, 1.1), .24), ((-.6, -.17, .5), (1.2, .7, 1.1), .24)):
            with b.at(T(*c), S(*s)): b.sphere((0, 0, 0), rr, m, 14, 9)
        for q in (-1, 1): b.bar((.35, q * .2, .37), (.85, q * .2, .37), .16, .15, m, .05); b.sphere((.48, q * .13, 1.32), .06, m, 8, 5)
        for a in np.linspace(0, 2 * PI, 13)[:-1]:
            with b.at(T(.42 + .02, .26 * math.cos(a), 1.08 + .27 * math.sin(a))): b.sphere((0, 0, 0), .11, m, 8, 5)
        b.box((.76, 0, 1.06), (.16, .17, .13), m, .04); b.box((.84, 0, 1.12), (.04, .08, .05), 'TrimDark', .012); b.tube([(-.85, 0, .5), (-1.0, .2, .4), (-.9, .4, .36), (-.6, .42, .36)], .045, m, 7); b.sphere((-.55, .42, .37), .08, m, 8, 5)
    else:
        b.box((0, 0, .1), (.55, .55, .2), 'TrimDark', .02)
        for c, s, rr in (((0, 0, .45), (.9, 1.0, 1.1), .26), ((0, -.2, .82), (.95, 1.15, .95), .19)):
            with b.at(T(*c), S(*s)): b.sphere((0, 0, 0), rr, m, 12, 8)
        for q in (-1, 1): b.sheet([(q * .12, .1, .7), (q * .75, .25, 1.05), (q * .68, .25, .55), (q * .35, .2, .42)][::-q], m, .05); b.bar((q * .1, -.15, .95), (q * .16, -.05, 1.15), .05, .05, m); b.bar((q * .13, -.2, .55), (q * .13, -.32, .22), .09, .09, m, .02)
        b.box((0, -.42, .78), (.14, .16, .1), m, .03)


@asset(RF, 'SM_RoofHouse', use='roofhouse', interior=True)
def roofhouse(b):
    """Small walk-in house that stands on a flat roof."""
    W, D, h = 4.4, 3.8, 2.6; o = [Op(1.25, .05, .95, 2.05), Op(3.1, .95, 1.0, 1.1)]
    with b.at(T(-W / 2, -D / 2)): wall(b, W, 0, h, o, 'Plaster', .16); doorway(b, o[0], 'Plank', leaf=False, hood=False, steps=0, th=.16); window(b, o[1], 'Leaded', trim='WoodDark', th=.16, clear=True); repairs(b, W, .1, h, o, True, .4)
    for t, a, L in (((W / 2, -D / 2), 90, D), ((W / 2, D / 2), 180, W), ((-W / 2, D / 2), 270, D)):
        with b.at(T(*t), R(a)): q = Op(L / 2, 1.0, .9, 1.0); wall(b, L, 0, h, [q] if a != 180 else [], 'Plaster', .16); window(b, q, 'Leaded', trim='WoodDark', th=.16, clear=True) if a != 180 else None
    x0, x1, y0, y1 = -W / 2 + .17, W / 2 - .17, -D / 2 + .17, D / 2 - .17
    b.quad((x0, y0, .05), (x1, y0, .05), (x1, y1, .05), (x0, y1, .05), WP, grain=(1, 0, 0)); b.quad((x0, y1, h - .02), (x1, y1, h - .02), (x1, y0, h - .02), (x0, y0, h - .02), WP)
    def inner(t, a, L, ops):
        with b.at(T(*t), R(a)):
            x = 0
            for p in ops:
                A, C = p[0], p[1]; b.quad((A, 0, .05), (x, 0, .05), (x, 0, h - .02), (A, 0, h - .02), 'Plaster'); b.quad((C, 0, p[3]), (A, 0, p[3]), (A, 0, h - .02), (C, 0, h - .02), 'Plaster')
                if p[2] > .1: b.quad((C, 0, .05), (A, 0, .05), (A, 0, p[2]), (C, 0, p[2]), 'Plaster')
                x = C
            b.quad((L, 0, .05), (x, 0, .05), (x, 0, h - .02), (L, 0, h - .02), 'Plaster')
    inner((x0, y0), 0, x1 - x0, [(1.25 - .475 - .17, 1.25 + .475 - .17, .05, 2.1), (3.1 - .5 - .17, 3.1 + .5 - .17, .95, 2.05)]); m = D / 2 - .17
    inner((x1, y0), 90, y1 - y0, [(m - .45, m + .45, 1.0, 2.0)]); inner((x1, y1), 180, x1 - x0, []); inner((x0, y1), 270, y1 - y0, [(m - .45, m + .45, 1.0, 2.0)])
    for x in (-W / 2, W / 2):
        for y in (-D / 2, D / 2): b.box((x, y, h / 2), (.18, .18, h), WD, .012)
    gable_roof(b, -W / 2, W / 2, -D / 2, D / 2, h, 24, 'StoneTile', 'x', .3, 'Plaster', timber=True); chimney(b, W / 2 - .7, .9, h + .3, 4, 1.4)
    return dict(door=(1.25 - W / 2, -D / 2, .05))


@variants(RF, ['SM_Bunker_Construction', 'SM_Bunker_Finished'])
def bunker(b, i):
    """Corner rooftop guard post: renovation state and completed state."""
    P = circle(1.9, 8, a0=PI / 8); H = 1.4 if i == 0 else 2.7
    for k in range(8):
        p, q = Vector(P[k]), Vector(P[(k + 1) % 8]); d = q - p; L = d.length; hh = H if i else H * b.rnd.uniform(.5, 1.1)
        if k == 5: continue                                 # doorway side
        with b.at(T(p.x, p.y, 0), R(math.degrees(math.atan2(d.y, d.x)))):
            if i: wall(b, L, 0, H, [Op(L / 2, 1.35, .75, .32)], 'AshlarDark', .3)
            else: wall(b, L, 0, hh, [], 'Brick', .3); b.box((L / 2, .15, hh), (L, .3, .06), 'Trim', .01)
            with b.at(T(L, .3), R(180)): wall(b, L, 0, H if i else hh, [Op(L / 2, 1.35, .75, .32)] if i else [], 'AshlarDark', .0 if False else .01)
            b.box((0, .12, (H if i else hh) / 2), (.35, .35, H if i else hh), 'TrimDark', .02)
    if i:
        b.lathe([(2.0, H - .02), (2.2, H + .04), (2.2, H + .2), (1.2, H + .7), (.3, H + 1.0), (.3, H + 1.12), (0, H + 1.15)], 8, 'IronPlate', smooth=False, a0=22.5, a1=382.5); b.poly([(*p, H - .01) for p in circle(2.0, 8, a0=PI / 8)][::-1], WD); b.cyl((0, 0, H + 1.1), (0, 0, H + 2.6), .03, IR, 6); b.sheet([(0, 0, H + 2.5), (.75, .03, H + 2.35), (0, 0, H + 2.1)], 'Fabric_Red')
    else:
        for sx in (-1, 1):
            for sy in (-1, 1): b.cyl((sx * 2.0, sy * 2.0, 0), (sx * 2.0, sy * 2.0, 3.2), .045, WD, 7)
        for z in (1.4, 2.6): [b.cyl((-2.2, s * 2.0, z), (2.2, s * 2.0, z), .035, WD, 6) for s in (-1, 1)]; [b.cyl((s * 2.0, -2.2, z), (s * 2.0, 2.2, z), .035, WD, 6) for s in (-1, 1)]
        for k in range(3): b.box((0, -2.15 + k * .22, 1.47), (4.2, .2, .04), WP, .004)
        with b.at(T(-.4, .3, 0), S(.8)): misc(b, 5)


@variants(RF, ['SM_PlankBridge_5m', 'SM_GantryBridge_12m', 'SM_PipeBridge_12m', 'SM_Ladder_3m', 'SM_LooseTile', 'SM_Scaffold_Bay', 'SM_CableRun_12m'])
def spans(b, i):
    r = b.rnd
    if i == 0:
        for k in range(3): b.box((r.uniform(-.1, .1), -.3 + k * .3, .04 + .01 * k), (5.6 + r.uniform(-.2, .2), .28, .055), WP, .008)
        for x in (-2.0, 0, 2.0): b.box((x, 0, .0), (.1, .95, .05), WD)
        [b.box((q * 2.4, 0, .12), (.35, .9, .1), 'Ashlar', .02) for q in (-1, 1)]
    elif i == 1:                                           # iron rooftop footbridge, deck top at z=0
        L = 12.6; b.box((0, 0, -.05), (L, 1.7, .1), IR); [b.box((-L / 2 + (k + .5) * L / 42, 0, .005), (L / 42 - .02, 1.6, .03), WP, .004, grain=(0, 1, 0)) for k in range(42)]
        for q in (-1, 1):
            y = q * .85; b.box((0, y, -.16), (L, .1, .3), IR, .01); ar = [(x, y, -.95 - .0 + .8 * (2 * x / L) ** 2) for x in np.linspace(-L / 2, L / 2, 15)]; b.tube(ar, .05, IR, 6)
            for x, _, z in ar[1:-1]: b.bar((x, y, z), (x, y, -.2), .04, .05, IR)
            b.railing((-L / 2 + .4, y, 0), (L / 2 - .4, y, 0), .95, IR, 1); b.rivets((-L / 2, y + q * .055, -.16), (L / 2, y + q * .055, -.16), 40, .018, IR, (0, q, 0))
    elif i == 2:
        for y, rr, m in ((0, .34, CU), (.55, .2, RU), (-.5, .16, BR)): b.pipe([(-6.4, y, -1.2), (-6.4, y, .4), (6.4, y, .4), (6.4, y, -1.2)], rr, m, n=14, bend=rr * 2.5); [b.cyl((x, y, .4), (x + .12, y, .4), rr * 1.2, IR, 14) for x in np.arange(-5, 5.5, 2)]
        for x in (-4, 0, 4): b.box((x, 0, .02), (.12, 1.7, .1), IR)
    elif i == 3:
        for q in (-1, 1): b.box((q * .24, 0, 1.5), (.05, .07, 3.0), IR, .008); [b.box((q * .24, .12, z), (.05, .24, .05), IR) for z in (.3, 1.5, 2.8)]
        [b.cyl((-.24, 0, .25 + k * .3), (.24, 0, .25 + k * .3), .018, IR, 6) for k in range(10)]
    elif i == 4: b.box((0, 0, .06), (.95, .7, .12), 'StoneTile', .025); b.box((.1, .05, .125), (.5, .02, .012), 'Black')
    elif i == 5:
        for x in (-1.5, 1.5):
            for y in (-.5, .5): b.cyl((x, y, 0), (x, y, 6.2), .045, WD, 7)
        for z in (2.0, 4.0, 6.0):
            [b.cyl((-1.7, y, z - .08), (1.7, y, z - .08), .035, WD, 6) for y in (-.5, .5)]; [b.box((0, -.45 + k * .23, z), (3.4, .21, .045), WP, .004) for k in range(5)]; b.cyl((-1.7, -.5, z + 1.0), (1.7, -.5, z + 1.0), .03, WD, 6)
        for z in (0, 2, 4): b.bar((-1.5, -.52, z + .1), (1.5, -.52, z + 1.9), .05, .05, WD)
        with b.at(T(.9, .15, 2.0), S(1, 1, .68)): spans(b, 3)
    else:
        for y, s in ((0, .5), (.25, .7), (-.2, .35)): b.tube([(x, y, -s * (1 - (x / 6) ** 2)) for x in np.linspace(-6, 6, 13)], .02, 'Black', 5)


@variants('Architecture/Stairs', ['SM_Stair_' + c for c in 'ABCDE'])
def stairs(b, i):
    """External stairs to a 12.8 m deck (A-C), 2.4 m step-up (D) and street steps (E). Origin at wall face, stair projects to -y."""
    if i < 3:
        H = (11.2, 12.8, 13.6)[i]; n = 4; f = H / n; run = 3.0; m = IR if i < 2 else WD; tr = SL if i < 2 else WP; w = .95
        for k in range(n):
            s = 1 if k % 2 == 0 else -1; z0 = k * f; y = -.55 if k % 2 == 0 else -1.55; st = round(f / .2)
            for q in (-w / 2, w / 2): b.bar((-s * run / 2, y + q, z0), (s * run / 2, y + q, z0 + f), .05, .2, m)
            for j in range(st): t = (j + .5) / st; b.box((-s * run / 2 + s * run * t, y, z0 + f * (j + 1) / st - .02), (run / st + .04, w, .04), tr)
            for q in (-w / 2,):
                b.bar((-s * run / 2, y + q, z0 + .95), (s * run / 2, y + q, z0 + f + .95), .035, .035, m); [b.cyl((-s * run / 2 + s * run * t, y + q, z0 + f * t), (-s * run / 2 + s * run * t, y + q, z0 + f * t + .95), .014, m, 5) for t in np.linspace(0, 1, 9)]
            b.box((s * (run / 2 + .55), -1.05, z0 + f - .05), (1.1, 2.0, .08), tr); P = [(s * (run / 2 + .05), -2.03), (s * (run / 2 + 1.08), -2.03), (s * (run / 2 + 1.08), -.1)]
            if k < n - 1: b.railing((*P[0], z0 + f), (*P[1], z0 + f), .95, m, 0)
            b.railing((*P[1], z0 + f), (*P[2], z0 + f), .95, m, 0)
            for x, y_ in P[1:]: b.box((x, y_, (z0 + f) / 2), (.08, .08, z0 + f), m)
            with b.at(T(s * (run / 2 + .55), 0, z0 + f - .1)): iron_bracket(b, 0, 0, 1.6, .9)
    elif i == 3:
        for k in range(12): b.box((0, -.15 - k * .28, 2.4 - .2 * k - .02), (1.1, .3, .05), WP, .006)
        for q in (-.55, .55): b.bar((q, 0, 2.4), (q, -3.4, 0), .06, .22, WD); b.bar((q, 0, 3.3), (q, -3.4, .95), .05, .06, WD); [b.box((q, -.2 - k * 1.0, 2.75 - k * .7), (.05, .05, .95), WD) for k in range(4)]
    else:
        for k in range(6): b.box((0, -.15 - k * .32, (1.02 - .17 * k) / 2), (1.8, .34, 1.02 - .17 * k), 'Trim', .02)
        for q in (-1, 1): b.railing((q * .85, -.1, 1.0), (q * .85, -1.85, .1), .85, IR, 0)


@variants('Architecture/Kit', ['SM_Balcony_' + c for c in 'ABCDEFGH'])
def bal(b, i): balcony(b, 0, 0, 2.4, i)


@variants('Architecture/Kit', ['SM_Window_' + w['n'] for w in WIN])
def wins(b, i):
    w = WIN[i]; o = Op(0, 0, 1.2, 1.2 if w['kind'] == 'circ' else 1.9, w['kind']); window(b, o, i, i % 2 == 0)


@variants('Architecture/Kit', ['SM_Door_' + n for n in DOORS])
def doors(b, i): door_leaf(b, (1.13, 1.0, 1.1, 1.13, 1.1, 1.3, .9, 1.0, 1.0, 1.2)[i], 2.12, DOORS[i], ['WoodPainted_Green', 'WoodPainted_Blue', 'WoodPlank', 'WoodPainted_Red', 'WoodPlank', 'IronPlate', 'WoodPainted_Green', 'WoodDark', 'WoodPlank', 'IronPlate'][i])


@variants('Architecture/Kit', ['SM_Awning_Red', 'SM_Awning_Green', 'SM_Awning_Patched'])
def awns(b, i): awn(b, -1.5, 1.5, 0, [('Fabric_Red', 'Fabric'), ('Fabric_Green', 'Fabric'), ('Fabric_Ochre', 'Leather')][i])


# ---------------------------------------------------------------- pipes (12 connectable parts, 0.24 m bore, ends on whole metres)
def gp(b, pts, r=.12): b.pipe(pts, r, 'Glass_Pipe', fmat=BR, n=14); b.pipe(pts, r * .66, 'PipeWater', flange=False, n=10)


@variants(PI_, ['SM_Pipe_' + n for n in ['Straight', 'Elbow', 'Tee', 'Valve', 'Support', 'Regulator', 'Outlet', 'Repair', 'Cross', 'EndCap', 'Riser', 'Cracked']])
def pipes(b, i):
    if i == 0: gp(b, [(0, 0, 0), (2, 0, 0)])
    elif i == 1: gp(b, [(0, 0, 0), (.5, 0, 0), (.5, 0, .5)])
    elif i in (2, 8): gp(b, [(-.5, 0, 0), (.5, 0, 0)]); gp(b, [(0, 0, 0), (0, 0, .5)]); b.sphere((0, 0, 0), .18, BR, 12, 8); gp(b, [(0, 0, 0), (0, 0, -.5)]) if i == 8 else None
    elif i == 3: gp(b, [(-.5, 0, 0), (.5, 0, 0)]); b.cyl((-.16, 0, 0), (.16, 0, 0), .19, BR, 14); valve(b, (0, -.16, 0), .2)
    elif i == 4: b.box((0, .3, -.1), (.35, .06, .7), IR, .01); b.bar((0, .3, -.3), (0, -.12, -.15), .06, .06, IR); b.tube([(0, .145 * math.cos(a), .145 * math.sin(a)) for a in np.linspace(0, 2 * PI, 15)[:-1]], .025, IR, 6, closed=True)
    elif i == 5:
        gp(b, [(-.75, 0, 0), (.75, 0, 0)])
        with b.at(T(0, 0, -.32)): b.lathe([(.26, 0), (.3, .06), (.3, .12), (.22, .16)], 14, BR, cap=True); b.lathe([(.23, .15), (.26, .5), (.2, .72)], 14, 'Glass_Clear'); b.lathe([(.1, .14), (.14, .42), (.06, .68), (0, .74)], 6, 'Crystal', smooth=False); b.lathe([(.25, .7), (.25, .78), (.1, .9), (0, .92)], 14, BR)
        b.box((0, -.24, -.2), (.14, .05, .14), SL, .01)
    elif i == 6: gp(b, [(0, .4, 0), (0, 0, 0)]); b.cyl((0, .02, 0), (0, -.16, 0), .15, BR, 12); b.pipe([(0, -.14, 0), (0, -.34, 0), (0, -.34, -.22)], .06, BR, n=10); valve(b, (0, -.05, .14), .1)
    elif i == 7:
        gp(b, [(0, 0, 0), (2, 0, 0)]); [b.cyl((.8 + k * .11, 0, 0), (.9 + k * .11, 0, 0), .135 + .008 * (k % 2), 'Leather', 12) for k in range(4)]; [b.tube([(x, .15 * math.cos(a), .15 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)[:-1]], .012, 'Rope', 4, closed=True) for x in (.82, 1.0, 1.2)]
    elif i == 9: gp(b, [(0, 0, 0), (.4, 0, 0)]); b.cyl((.38, 0, 0), (.48, 0, 0), .16, BR, 14); b.rivets((.485, -.1, 0), (.485, .1, 0), 3, .02, IR, (1, 0, 0))
    elif i == 10: gp(b, [(0, 0, 0), (0, 0, 3)]); [b.box((0, .16, z), (.08, .3, .06), IR) for z in (.6, 1.6, 2.6)]
    else:
        gp(b, [(0, 0, 0), (2, 0, 0)]); r = b.rnd
        for k in range(4): a = r.uniform(3.5, 5.5); b.tube([(1 + r.uniform(-.25, .25) * q, .124 * math.cos(a + q * .5), .124 * math.sin(a + q * .5)) for q in np.linspace(-1, 1, 5)], .004, 'Black', 4)
        b.tube([(1.0, -.02, -.12), (1.0, -.04, -.5), (1.02, -.05, -1.0)], [.01, .014, .02], 'PipeWater', 6)


# ---------------------------------------------------------------- machinery (10)
@variants(MA, ['SM_Machine_' + n for n in ['GearCluster', 'Boiler', 'Pump', 'ValveStation', 'CrystalCore', 'PressureEngine', 'Crane', 'Lift', 'Generator', 'Condenser']])
def machines(b, i):
    if i == 0:                                             # wall-mounted gear train, faces -y
        for x, z, r, m, t, a in ((0, 1.6, 1.2, BR, 26, 0), (1.62, 2.15, .55, CU, 12, 8), (-1.35, .75, .5, IR, 11, 4), (.95, .35, .62, RU, 14, 6), (1.75, .95, .42, BR, 10, 0)):
            with b.at(T(x, -.25, z), R(90, 'X'), R(a)): b.gear(r, t, .13, m)
            b.cyl((x, 0, z), (x, -.4, z), r * .1, IR, 8)
        b.bar((-1.6, -.05, 0), (-1.6, -.05, 3), .2, .1, IR); b.bar((2.2, -.05, 0), (2.2, -.05, 3), .2, .1, IR); b.bar((-1.7, -.05, 1.6), (2.3, -.05, 1.6), .1, .2, IR)
    elif i == 1:
        b.box((0, 0, .15), (3.2, 1.7, .3), 'TrimDark', .03); [b.box((x, 0, .45), (.25, 1.3, .5), 'IronPlate', .02) for x in (-.9, .9)]
        with b.at(T(-1.4, 0, 1.25), R(90, 'Y')): b.lathe([(0, -.1), (.65, -.05), (.75, .05), (.75, 2.7), (.6, 2.85), (0, 2.95)], 26, 'IronPlate'); [b.lathe([(.755, z), (.79, z), (.79, z + .09), (.755, z + .09)], 26, BR) for z in (.2, 1.0, 1.8, 2.5)]
        b.cyl((-1.52, 0, 1.0), (-1.45, 0, 1.0), .32, IR, 16); b.box((-1.54, 0, 1.0), (.04, .25, .25), 'Ember'); b.cyl((.8, 0, 1.9), (.8, 0, 3.6), .2, RU, 14); b.sphere((-.3, 0, 2.05), .28, CU, 14, 8); b.pipe([(-.3, 0, 2.3), (-.3, 0, 2.7), (-.3, .95, 2.7), (-.3, .95, 0)], .09, CU, n=10); valve(b, (-.9, -.78, 1.3), .16)
        with b.at(T(.1, -.8, 1.55)): clockface(b, .14)
    elif i == 2:
        b.box((0, 0, .12), (1.8, 1.0, .24), IR, .03); b.lathe([(.32, .24), (.32, .9), (.4, .95), (.4, 1.05), (.2, 1.25), (0, 1.3)], 18, SL); b.pipe([(-.9, 0, .55), (.0, 0, .55)], .16, CU, n=12); b.pipe([(.0, 0, .6), (.9, 0, .6)], .14, 'Glass_Pipe', fmat=BR, n=12); b.pipe([(.0, 0, .6), (.9, 0, .6)], .09, 'PipeWater', flange=False, n=10)
        with b.at(T(.55, -.42, .75), R(90, 'X')): wheel_ = b.gear(.48, 1 + 23, .08, IR, 6)
        b.bar((.55, -.4, 1.1), (0, 0, 1.35), .06, .08, BR); b.cyl((0, 0, 1.2), (0, 0, 1.5), .05, BR, 8)
    elif i == 3:
        b.box((0, 0, 1.0), (2.2, .35, 2.0), 'IronPlate', .03); [valve(b, (-.75 + k * .5, -.18, 1.35), .17, m=['SignRed', BR, 'SignRed', BR][k]) for k in range(4)]; [b.pipe([(-.75 + k * .5, 0, 2.0), (-.75 + k * .5, 0, 2.6)], .09, [CU, BR, 'Glass_Pipe', RU][k], n=10) for k in range(4)]
        for k in range(3):
            with b.at(T(-.5 + k * .5, -.18, .75)): clockface(b, .15)
    elif i == 4:                                           # crystal core reactor
        b.lathe([(1.0, 0), (1.05, .1), (1.05, .25), (.8, .35), (.75, .6)], 16, 'IronPlate', cap=True)
        for k, (h, r, t) in enumerate(((2.0, .24, 0), (1.3, .16, 18), (1.1, .15, -20), (1.0, .13, 14), (1.2, .14, -15))):
            with b.at(T(0, 0, .5), R(k * 77), T(0 if k == 0 else .28, 0, 0), R(t, 'Y')): b.lathe([(r * .7, 0), (r, h * .6), (r * .7, h * .85), (0, h)], 6, 'Crystal', smooth=False)
        for k in range(4): a = k * PI / 2 + .4; b.tube([(.95 * math.cos(a), .95 * math.sin(a), .3), (1.05 * math.cos(a), 1.05 * math.sin(a), 1.5), (.55 * math.cos(a), .55 * math.sin(a), 2.6), (0, 0, 2.9)], .06, SL, 8)
        b.tube([(1.03 * math.cos(a), 1.03 * math.sin(a), 1.45) for a in np.linspace(0, 2 * PI, 25)[:-1]], .05, BR, 7, closed=True); b.sphere((0, 0, 2.92), .18, BR, 10, 7)
    elif i == 5:
        b.box((0, 0, .15), (3.0, 1.3, .3), 'IronPlate', .03); b.cyl((-1.2, 0, .8), (.1, 0, .8), .38, CU, 18); [b.cyl((x, 0, .8), (x + .1, 0, .8), .43, BR, 18) for x in (-1.25, -.6, .05)]; b.cyl((.1, 0, .8), (.8, 0, .8), .07, SL, 10)
        with b.at(T(1.15, -.35, 1.0), R(90, 'X')): b.ringplate(circle(.85, 30), circle(.7, 30), -.08, .08, IR); [b.bar((0, 0, 0), (.72 * math.cos(a), .72 * math.sin(a), 0), .08, .08, IR) for a in np.linspace(0, 2 * PI, 7)[:-1]]; b.cyl((0, 0, -.7), (0, 0, .12), .08, BR, 10)
        b.bar((.75, -.12, .8), (1.15, -.15, 1.35), .07, .1, SL); b.pipe([(-.6, 0, 1.15), (-.6, 0, 1.7), (-1.3, 0, 1.7), (-1.3, .5, 1.7), (-1.3, .5, 0)], .08, CU, n=10); b.sphere((-.25, 0, 1.3), .15, BR, 10, 6); b.cyl((-.25, 0, 1.4), (-.25, 0, 1.75), .02, BR, 6)
    elif i == 6:                                           # construction crane
        b.box((0, 0, .2), (1.9, 1.9, .4), WD, .03); [b.bar((sx * .8, sy * .8, .3), (0, 0, 3.4), .14, .14, WD) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, 3.4), (.35, .35, 6.4), WD, .03); b.bar((0, 0, 4.2), (4.6, 0, 7.4), .2, .24, WD, .02); b.bar((0, 0, 6.6), (4.6, 0, 7.4), .06, .06, IR); b.bar((-1.4, 0, 5.4), (0, 0, 6.6), .06, .06, IR); b.bar((-1.4, 0, 5.4), (0, 0, 4.4), .16, .2, WD)
        b.box((-1.4, 0, 5.0), (.7, .8, .7), 'IronPlate', .03); b.cyl((4.5, 0, 7.35), (4.5, 0, 3.4), .015, 'Rope', 5); [b.cyl((0, -.35, 1.6), (0, .35, 1.6), .28, WP, 14)]
        with b.at(T(.0, -.45, 1.6), R(90, 'X')): b.gear(.5, 18, .08, IR)
        with b.at(T(4.6, 0, 7.4), R(90, 'X')): b.cyl((0, 0, -.1), (0, 0, .1), .2, IR, 14)
        with b.at(T(4.5, 0, 2.75)): b.box((0, 0, 0), (1.0, .6, .5), 'Ashlar', .02); [b.tube([(q * .5, 0, .25), (0, 0, .7)], .015, 'Rope', 4) for q in (-1, 1)]
    elif i == 7:                                           # crystal-powered lift frame 12.8 m
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((sx * .9, sy * .9, 6.9), (.14, .14, 13.8), IR, .01)
        for k in range(7):
            z = .3 + k * 2.1; [b.box((0, s * .9, z), (1.8, .08, .1), IR) for s in (-1, 1)]; [b.box((s * .9, 0, z), (.08, 1.8, .1), IR) for s in (-1, 1)]
            if k < 6: b.bar((-.9, .9, z), (.9, .9, z + 2.1), .05, .05, IR); b.bar((.9, .9, z), (-.9, .9, z + 2.1), .05, .05, IR)
        b.box((0, 0, .12), (1.7, 1.7, .14), 'IronPlate', .02); [b.railing((s * .78, -.78, .2), (s * .78, .78, .2), 1.0, BR, 0) for s in (-1, 1)]; b.box((0, 0, 13.95), (2.2, 2.2, .3), 'IronPlate', .03); b.cyl((0, 0, .2), (0, 0, 13.8), .02, IR, 5)
        with b.at(T(0, -.3, 14.6), R(90, 'X')): b.gear(.55, 18, .14, BR)
        with b.at(T(.6, .4, 14.1)): b.lathe([(.14, 0), (.18, .35), (.08, .6), (0, .7)], 6, 'Crystal', smooth=False)
    elif i == 8:
        b.box((0, 0, .1), (2.0, 1.3, .2), IR, .02); b.cyl((-.8, 0, .85), (.8, 0, .85), .6, SL, 24); [b.cyl((x, 0, .85), (x + .1, 0, .85), .66, CU, 24) for x in (-.85, -.4, .0, .35, .75)]; b.cyl((-1.1, 0, .85), (1.1, 0, .85), .12, BR, 12)
        for x in (-.35, .35):
            with b.at(T(x, 0, 1.4)): b.lathe([(.12, 0), (.15, .06), (.1, .1), (.12, .4), (.05, .55), (0, .6)], 6, 'Crystal', smooth=False)
        b.pipe([(.9, .3, .85), (1.35, .3, .85), (1.35, .3, 0)], .07, CU, n=10)
    else:
        b.box((0, 0, .1), (2.2, 1.4, .2), 'TrimDark', .02)
        for x in (-.6, .2):
            with b.at(T(x, 0, .2)): b.lathe([(.34, 0), (.34, 1.5), (.24, 1.75), (.1, 1.85), (.1, 2.0)], 18, 'Glass_Clear'); [b.lathe([(.345, z), (.38, z), (.38, z + .08), (.345, z + .08)], 18, BR) for z in (.0, .75, 1.45)]; b.tube([(.2 * math.cos(a), .2 * math.sin(a), .1 + a * .055) for a in np.linspace(0, 24, 60)], .03, CU, 6)
        b.pipe([(-.6, 0, 2.15), (-.6, 0, 2.5), (.2, 0, 2.5), (.2, 0, 2.15)], .08, CU, n=10); b.pipe([(.2, 0, .3), (.95, 0, .3), (.95, 0, 1.4), (1.3, 0, 1.4), (1.3, 0, 0)], .07, BR, n=10)


@asset('Props/FX', 'SM_SmokePlume')
def plume(b):
    for k in range(3): b.lathe([(.12, 0), (.35, .8), (.7, 2.2), (1.3, 4.6), (1.9, 7.5), (2.2, 9.5), (1.2, 10.6), (0, 11)], 16, 'Smoke') if k == 0 else None
