"""Walls, gate, tower, bridges, canal parts, fountain, airships and distant backdrop."""
from .props import *

BRG, WAL, CAN, AIR, BKD = 'Infrastructure/Bridges', 'Infrastructure/Walls', 'Infrastructure/Canal', 'Hero/Airships', 'Backdrop'


def arch_curve(x0, x1, z0, rise, n=14):
    c = (x0 + x1) / 2; w = (x1 - x0) / 2; return [(c - w * math.cos(a), z0 + rise * math.sin(a)) for a in np.linspace(0, PI, n + 1)]


# ---------------------------------------------------------------- bridges: length along Y, deck 0 at the banks
def hump(y, half, rise): return rise * max(0, 1 - (y / half) ** 2) ** 1.2


@asset(BRG, 'SM_Bridge_Stone')
def br_stone(b):
    W, half, rise = 9.0, 8.4, 1.15; Y = np.linspace(-half, half, 25); dz = [hump(y, half, rise) for y in Y]
    for (y0, z0), (y1, z1) in zip(zip(Y, dz), list(zip(Y, dz))[1:]):
        b.quad((-W / 2 + 1.3, y0, z0 + .02), (W / 2 - 1.3, y0, z0 + .02), (W / 2 - 1.3, y1, z1 + .02), (-W / 2 + 1.3, y1, z1 + .02), 'Cobble')
        for s in (-1, 1):
            a, c = s * (W / 2 - 1.3), s * (W / 2 - .3); q = [(min(a, c), y0, z0 + .14), (max(a, c), y0, z0 + .14), (max(a, c), y1, z1 + .14), (min(a, c), y1, z1 + .14)]; b.poly(q, 'Flagstone'); e = [(a, y0, z0), (a, y1, z1), (a, y1, z1 + .14), (a, y0, z0 + .14)]; b.poly(e if s > 0 else e, 'Trim') if s < 0 else b.poly(e[::-1], 'Trim')
    A = arch_curve(-5.2, 5.2, -2.6, 3.0, 18)               # soffit leaves 2.2 m over the water
    for s in (-1, 1):
        x = s * W / 2
        for (y0, z0), (y1, z1) in zip(A, A[1:]):
            q = [(x, y0, z0), (x, y1, z1), (x, y1, hump(y1, half, rise) + .15), (x, y0, hump(y0, half, rise) + .15)]; b.poly(q if s > 0 else q[::-1], 'Ashlar')
        for y0, y1 in ((-half, -5.2), (5.2, half)): q = [(x, y0, -.3), (x, y1, -5), (x, y1, hump(y1, half, rise) + .15), (x, y0, .15)] if y0 < 0 else [(x, y0, -5), (x, y1, -.3), (x, y1, .15), (x, y0, hump(y0, half, rise) + .15)]; b.poly(q if s > 0 else q[::-1], 'Ashlar')
        with b.at(R(90 if s > 0 else -90), T(0, -W / 2, 0)):  # voussoirs
            for k in range(17):
                a0, a1 = PI * k / 17 + .012, PI * (k + 1) / 17 - .012; am = (a0 + a1) / 2; f = lambda a, r: (-(5.2 + r) * math.cos(a), -2.6 + (3.0 + r) * math.sin(a)); P = [f(a0, 0), f(a1, 0), f(a1, .5 + .15 * (k == 8)), f(a0, .5 + .15 * (k == 8))]
                b.add([(p[0], y, p[1]) for y in (.02, -.1) for p in P], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 'Trim')
        for (y0, z0), (y1, z1) in zip(zip(Y, dz), list(zip(Y, dz))[1:]):
            b.bar((x - s * .18, y0, z0 + .5), (x - s * .18, y1, z1 + .5), .3, .74, 'Ashlar'); b.bar((x - s * .15, y0, z0 + .93), (x - s * .15, y1, z1 + .93), .42, .12, 'Trim')
        for y in (-half + .1, -half / 3, half / 3, half - .1):
            z = hump(y, half, rise); b.box((x - s * .15, y, z + .6), (.5, .5, 1.2), 'Trim', .03); b.box((x - s * .15, y, z + 1.25), (.6, .6, .12), 'Trim', .03)
        for y in (-half / 3, half / 3):
            with b.at(T(x - s * .15, y, hump(y, half, rise) + 1.3)): b.cyl((0, 0, 0), (0, 0, .9), .05, IR, 8); lantern(b, .88, .9)
    for (y0, z0), (y1, z1) in zip(A, A[1:]): b.quad((W / 2, y0, z0), (-W / 2, y0, z0), (-W / 2, y1, z1), (W / 2, y1, z1), 'CanalStone')


@asset(BRG, 'SM_Bridge_Iron')
def br_iron(b):
    W, half, rise = 4.6, 7.4, .9; Y = np.linspace(-half, half, 31)
    for y0, y1 in zip(Y, Y[1:]): z0, z1 = hump(y0, half, rise), hump(y1, half, rise); b.bar((0, y0 + .01, z0 + .04), (0, y1 - .01, z1 + .04), W - .1, .08, WP)
    for s in (-1, 1):
        x = s * W / 2; b.tube([(x, y, hump(y, half, rise) + 1.0) for y in Y], .05, IR, 7); b.tube([(x, y, hump(y, half, rise) - .1) for y in Y], .11, IR, 7); lo = [(x, y, -1.5 + 1.75 * max(0, 1 - (y / 5.4) ** 2)) for y in np.linspace(-5.3, 5.3, 17)]; b.tube(lo, .09, IR, 7)
        for p in lo[1:-1]: b.bar(p, (x, p[1], hump(p[1], half, rise) - .1), .05, .05, IR); b.tube([(x, p[1] + .13 * math.cos(a), (p[2] + hump(p[1], half, rise)) / 2 + .13 * math.sin(a)) for a in np.linspace(0, 2 * PI, 11)[:-1]], .018, IR, 5, closed=True)
        for y in Y[::2]: z = hump(y, half, rise); b.cyl((x, y, z), (x, y, z + 1.08), .03, IR, 6); b.sphere((x, y, z + 1.12), .06, BR, 8, 5)
        for y0, y1 in zip(Y[::2], Y[2::2]): z0, z1 = hump(y0, half, rise), hump(y1, half, rise); b.bar((x, y0, z0 + .1), (x, y1, z1 + .95), .02, .025, IR); b.bar((x, y1, z1 + .1), (x, y0, z0 + .95), .02, .025, IR)
        with b.at(T(x, 0, rise + .9), R(90 * s), R(90, 'X')): b.gear(.42, 16, .07, BR)
    for y in np.linspace(-5, 5, 9): b.box((0, y, hump(y, half, rise) - .12), (W, .12, .2), IR)
    [b.box((0, s * (half - .2), -.4), (W + .6, .9, .9), 'Ashlar', .04) for s in (-1, 1)]


@asset(BRG, 'SM_Bridge_Wood')
def br_wood(b):
    W, half = 2.6, 7.0
    for k in range(48): b.box((b.rnd.uniform(-.05, .05), -half + (k + .5) * 2 * half / 48, .06), (W + b.rnd.uniform(-.1, .1), 2 * half / 48 - .02, .07), WP, .008)
    for s in (-1, 1):
        x = s * (W / 2 - .15); b.box((x, 0, -.13), (.22, 2 * half, .3), WD, .02); b.box((x, 0, 1.0), (.09, 2 * half, .1), WD, .01); b.box((x, 0, .55), (.05, 2 * half, .1), WD, .01)
        for y in np.linspace(-half + .1, half - .1, 10): b.box((x, y, .5), (.12, .12, 1.05), WD, .01)
        for y in (-2.0, 2.0): b.box((x, y, -2.6), (.26, .26, 5), WD, .02); b.bar((x, y, -1.6), (x, y + (2.2 if y > 0 else -2.2), -.25), .14, .16, WD); b.bar((x, y, -1.6), (x, y - (1.8 if y > 0 else -1.8), -.25), .14, .16, WD)
    for y in (-2.0, 2.0): b.bar((-1.2, y, -2.6), (1.2, y, -.6), .08, .16, WD); b.box((0, y, -.4), (W, .2, .22), WD, .015)


@asset(BRG, 'SM_Bridge_Covered')
def br_cov(b):
    W, half = 4.0, 7.6; b.box((0, 0, -.1), (W, 2 * half, .24), 'Trim', .02); b.quad((-W / 2, -half, .03), (W / 2, -half, .03), (W / 2, half, .03), (-W / 2, half, .03), 'Flagstone')
    A = arch_curve(-5.2, 5.2, -2.4, 2.1, 16)
    for s in (-1, 1):
        for (y0, z0), (y1, z1) in zip(A, A[1:]): q = [(s * W / 2, y0, z0), (s * W / 2, y1, z1), (s * W / 2, y1, -.2), (s * W / 2, y0, -.2)]; b.poly(q if s > 0 else q[::-1], 'Rubble')
        b.box((s * (W / 2 - .12), 0, .5), (.24, 2 * half, .95), 'Rubble'); b.box((s * (W / 2 - .12), 0, 1.0), (.36, 2 * half, .1), 'Trim', .02); b.box((s * (W / 2 - .12), 0, 2.75), (.2, 2 * half, .22), WD, .015)
        for y in np.linspace(-half + .15, half - .15, 9): b.box((s * (W / 2 - .12), y, 1.85), (.18, .18, 1.7), WD, .012); [b.bar((s * (W / 2 - .12), y, 2.25), (s * (W / 2 - .12), y + q * .55, 2.7), .09, .1, WD) for q in (-1, 1)]
    for (y0, z0), (y1, z1) in zip(A, A[1:]): b.quad((W / 2, y0, z0), (-W / 2, y0, z0), (-W / 2, y1, z1), (W / 2, y1, z1), 'CanalStone')
    gable_roof(b, -W / 2, W / 2, -half, half, 2.85, 27, 'Slate', 'y', .4, WP, timber=True)
    for y in (-3.5, 3.5):
        with b.at(T(0, y, 2.55)): lantern(b, -.55, .7); b.cyl((0, 0, .1), (0, 0, .8), .012, IR, 4)


@asset(BRG, 'SM_Viaduct_Canal')
def viaduct(b):
    """Roof-height crossing over the canal and both quays. Deck top z=12.8, spans y -14.2..14.2."""
    H, half, W = 12.8, 14.3, 3.4; b.quad((-W / 2, -half, H), (W / 2, -half, H), (W / 2, half, H), (-W / 2, half, H), 'Flagstone'); py = 6.9; r = [(-half + .1, -py - .8), (-py + .8, py - .8), (py + .8, half - .1)]
    for s in (-1, 1):                                      # piers on the quay edge
        b.box((0, s * py, 5.0), (W - .1, 1.6, 12), 'Ashlar', .04); b.box((0, s * py, .6), (W + .5, 2.1, 1.3), 'AshlarDark', .06); b.box((0, s * py, 7.9), (W + .3, 1.9, .35), 'Trim', .04)
        with b.at(T(W / 2, s * py, 5.2), R(90)): trim_path(b, circle(.55, 14)[::-1], .12, .06, 'Trim', closed=True); b.poly([(p[0], -.03, p[1]) for p in circle(.55, 14)], 'IronPlate')
    for y0, y1 in r:
        rise = min(3.6, (y1 - y0) / 2); z0 = 8.1; A = arch_curve(y0, y1, z0, rise if y1 - y0 > 8 else 3.6, 16)
        for (ya, za), (yb, zb) in zip(A, A[1:]):
            b.quad((W / 2, ya, za), (-W / 2, ya, za), (-W / 2, yb, zb), (W / 2, yb, zb), 'Ashlar')
            for s in (-1, 1): q = [(s * W / 2, ya, za), (s * W / 2, yb, zb), (s * W / 2, yb, H - .02), (s * W / 2, ya, H - .02)]; b.poly(q if s > 0 else q[::-1], 'Ashlar')
        for s in (-1, 1):
            with b.at(R(90 * s), T(0, -W / 2, 0)): trim_path(b, [(y, z) for y, z in (A if s > 0 else [(-y, z) for y, z in A[::-1]])], .35, .08, 'Trim')
    for s in (-1, 1):
        for p in (py, -py): q = [(s * W / 2, p - .8, 8.1), (s * W / 2, p + .8, 8.1), (s * W / 2, p + .8, H), (s * W / 2, p - .8, H)]; b.poly(q if s > 0 else q[::-1], 'Ashlar')
        b.box((s * (W / 2 + .02), 0, H - .15), (.34, 2 * half, .3), 'Trim', .03); b.railing((s * (W / 2 - .1), -half + .2, H), (s * (W / 2 - .1), half - .2, H), .75, IR, 1, post=2.4)
        for y in (-9.5, 0, 9.5):
            with b.at(T(s * (W / 2 - .1), y, H + .75)): lantern(b, 0, .8)
    glass_pipe(b, [(-W / 2 - .25, -half, H - .6), (-W / 2 - .25, half, H - .6)], .13, False)
    b.pipe([(W / 2 + .3, -half, H - .75), (W / 2 + .3, half, H - .75)], .2, CU, n=14); [b.box((W / 2 + .15, y, H - .75), (.4, .1, .5), IR) for y in np.linspace(-13, 13, 9)]


# ---------------------------------------------------------------- outer iron wall: 10 m modules, 45 m tall, no footholds
@variants(WAL, ['SM_IronWall_A', 'SM_IronWall_B', 'SM_IronWall_Buttress'])
def ironwall(b, i):
    """Runs along local X, playable side faces -Y."""
    r = b.rnd; tiers = [0, 8.5, 17.5, 26, 35, 45]; bt = i == 2
    for k, (z0, z1) in enumerate(zip(tiers, tiers[1:])):
        split = [-5, 5] if (k + i) % 2 else [-5, r.uniform(-1.5, 1.5), 5]
        for x0, x1 in zip(split, split[1:]):
            of = r.uniform(-.03, .03); b.box(((x0 + x1) / 2, 5 + of, (z0 + z1) / 2 - (.6 if k == 0 else 0)), (x1 - x0 - .03, 10, z1 - z0 - .03 + (1.2 if k == 0 else 0)), 'IronPlate', .02)
            for z in (z0 + .5, z1 - .5): b.rivets((x0 + .3, of, z), (x1 - .3, of, z), int((x1 - x0) / .62), .075, IR, (0, -1, 0))
            for x in (x0 + .32, x1 - .32): b.rivets((x, of, z0 + .9), (x, of, z1 - .9), 10, .075, IR, (0, -1, 0))
    for _ in range(3 - bt):                                                    # rusted repair plates, riveted on over the centuries; too thin to stand on
        w, h, x, z = r.uniform(1.2, 2.4), r.uniform(1.0, 2.2), r.uniform(-3.4, 3.4), r.uniform(4, 40); b.box((x, -.03, z), (w, .05, h), 'Rust', .01); [b.rivets((x - w / 2 + .12, -.055, z + q * (h / 2 - .12)), (x + w / 2 - .12, -.055, z + q * (h / 2 - .12)), 7, .04, IR, (0, -1, 0)) for q in (-1, 1)]
    for z in tiers[1:-1]: b.box((0, -.02, z), (9.98, .06, .34), IR, .01)
    # flush crystal seams, far too thin to stand on
    if i != 1: b.box((0, .0, 22), (.18, .08, 30), 'Crystal'); [b.box((q * .16, -.005, 22), (.12, .1, 30.4), IR) for q in (-1, 1)]
    if bt:
        b.box((0, -1.1, 22), (3.4, 2.3, 47), 'IronPlate', .12); [b.box((q * 1.45, -2.28, 22), (.35, .12, 47), 'Rust') for q in (-1, 1)]; [b.rivets((q * 1.45, -2.35, 1), (q * 1.45, -2.35, 44), 40, .09, IR, (0, -1, 0)) for q in (-1, 1)]; b.box((0, -1.1, 46), (4.0, 2.9, 1.2), IR, .15)
        with b.at(T(0, -2.3, 33), R(90, 'X')): b.gear(1.25, 22, .2, 'Rust', 6)
    b.box((0, 5, 45.4), (9.98, 11.2, .9), 'Rust', .15); b.box((0, -.55, 44.4), (9.98, .5, 1.2), IR, .1)
    for q in (-3.75, -1.25, 1.25, 3.75): b.box((q, .6, 46.7), (1.5, 1.0, 1.8), 'IronPlate', .08)


@variants(WAL, ['SM_Aqueduct_A', 'SM_Aqueduct_B'])
def aqueduct(b, i):
    """North/south boundary: two-tier bricked-up aqueduct, 27 m high, 10 m module, playable side -Y."""
    o = Op(5, .2, 6.6, 12.4, 'round'); o2 = Op(5, 13.6, 1.7, 1.7, 'circ')
    with b.at(T(-5, 0, 0)):
        wall(b, 10, -1.2, 18, [o, o2], 'Ashlar', 1.1); trim_path(b, [(o.x - 3.3, .2), (o.x - 3.3, o.zs)] + o.top[1:-1] + [(o.x + 3.3, o.zs), (o.x + 3.3, .2)], .5, .14, 'Trim'); trim_path(b, o2.loop()[::-1], .3, .1, 'Trim', closed=True); b.box((5, -.12, 12.9), (.8, .5, 1.1), 'Trim', .05)
        lp = o.loop(); b.poly([(p[0], 1.1, p[1]) for p in lp], ['BrickSoot', 'Rubble'][i]); b.poly([(p[0], 1.0, p[1]) for p in o2.loop()], 'IronPlate')
    b.box((5, -.3, 7.8), (1.3, 1.4, 18), 'AshlarDark', .06); b.box((5, -.3, 16.5), (1.7, 1.8, .5), 'Trim', .06)
    if i == 0:
        with b.at(T(-5, 1.08, 0)): w = Op(5, 3.2, 1.6, 2.6, 'seg'); window(b, w, 'Barred', False, th=.0); broken_plaster(b, 3.1, 7.6, .8, .6, 'Rubble')
        b.pipe([(-2.6, .8, 0), (-2.6, .8, 9.5), (-2.6, 1.2, 9.5)], .28, 'Rust', n=12)
    else:
        with b.at(T(-5, 1.08, 0)): d = Op(5, .2, 2.4, 3.4, 'seg'); doorway(b, d, 'Double', 'WoodPainted_Red', th=.0, hood=False); [b.bar((3.7, -.12, z), (6.3, -.12, z + .2), .05, .22, WP, up=(0, 1, 0)) for z in (.9, 1.8)]
    b.ring([(o_, 18 + h) for o_, h in CORNICE['heavy']], [(-5, 0), (5, 0), (5, 6), (-5, 6)], 'Trim'); T2 = 27.0                                                              # second tier: out of reach of any roof in the district
    b.quad((5, 6, -1.2), (-5, 6, -1.2), (-5, 6, T2), (5, 6, T2), 'Ashlar'); up = [Op(2.55, 18.9, 3.1, 6.6, 'round'), Op(7.45, 18.9, 3.1, 6.6, 'round')]
    with b.at(T(-5, .35, 0)):
        wall(b, 10, 18, T2, up, 'Ashlar', .8)
        for o in up: trim_path(b, [(o.x - 1.55, 18.9), (o.x - 1.55, o.zs)] + o.top[1:-1] + [(o.x + 1.55, o.zs), (o.x + 1.55, 18.9)], .3, .1, 'Trim'); b.poly([(p[0], .8, p[1]) for p in o.loop()], ['Rubble', 'BrickSoot'][i])
    b.quad((-5, -.02, 18.02), (5, -.02, 18.02), (5, .36, 18.3), (-5, .36, 18.3), 'Trim')
    for x in (-5, 0, 5): b.box((x + (.35 if x < 0 else -.35 if x > 0 else 0), .2, 22.4), (.7 if x else .9, .5, 8.6), 'AshlarDark', .04)
    b.ring([(o_ - .35, T2 + h) for o_, h in CORNICE['heavy']], [(-5, 0), (5, 0), (5, 6), (-5, 6)], 'Trim'); b.quad((-5, 0, T2 + .02), (5, 0, T2 + .02), (5, 6, T2 + .02), (-5, 6, T2 + .02), 'Flagstone')
    for y in (1.0, 4.4): b.box((0, y, T2 + .8), (10, .5, 1.6), 'Ashlar', .04)
    gp(b, [(-5, 2.7, T2 + .9), (5, 2.7, T2 + .9)], .75); [b.box((x, 2.7, T2 + .3), (.4, 1.8, .7), 'Trim', .03) for x in (-2.5, 2.5)]


# ---------------------------------------------------------------- internal checkpoint wall
@variants(WAL, ['SM_CheckWall_10m', 'SM_CheckWall_Stair', 'SM_CourtyardWall_10m', 'SM_CourtyardGate'])
def checkwall(b, i):
    """Local X along the wall, District 5 side faces -Y. Walkway z=25, 15 m deep (y 0..15)."""
    if i < 2:
        H = 25; b.ring([(0, -1.2), (0, H)], [(-5, 0), (5, 0), (5, 15), (-5, 15)], 'AshlarDark'); b.quad((-5, 0, H), (5, 0, H), (5, 15, H), (-5, 15, H), 'Flagstone')
        b.box((0, -.25, 2.2), (9.98, .6, 7), 'IronPlate', .05); b.box((0, -.2, 12.5), (9.98, .45, .5), 'Trim', .06); b.box((0, -.2, 19.5), (9.98, .45, .4), 'Trim', .06)
        for x in (-5 + .75, 5 - .75): b.box((x, -.5, 11.5), (1.4, 1.1, 25), 'AshlarDark', .05); b.box((x, -.55, 23.6), (1.7, 1.4, .6), 'Trim', .05)
        with b.at(T(-5, -.02, 0)):
            for x in (3.4, 6.6): window(b, Op(x, 15, .7, 2.4, 'round'), 'Barred', b.rnd.random() < .5, th=.05)
        for k in range(12): bracket(b, -4.6 + k * .84, 24.75, .75, .9, 'Trim', .3)
        for y, s in ((-.55, 1), (15.2, -1)):
            gap = i == 1 and s > 0; xa, xb = -4.99, 3.5 if gap else 4.99; xm, wd = (xa + xb) / 2, xb - xa      # the stair module leaves the parapet open where the stair arrives
            b.box((xm, y, 25.15), (wd, .9, .7), 'Trim', .04); b.box((xm, y, 25.85), (wd, .55, .8), 'AshlarDark', .03)
            for k in range(3 if gap else 4): b.box((-3.75 + k * 2.5, y, 26.75), (1.35, .55, 1.1), 'AshlarDark', .04); b.box((-3.75 + k * 2.5, y, 27.33), (1.5, .7, .12), 'Trim', .03)
        gp(b, [(-5, -.95, 8.6), (5, -.95, 8.6)], .16); [b.box((x, -.5, 8.6), (.1, .9, .1), IR) for x in (-3.4, 0, 3.4)]
        if i == 1:                                         # switchback assault stair, 125 steps up the outer face
            n = 5; f = 25.0 / n; L = 7.2
            for k in range(n):
                s = 1 if k % 2 == 0 else -1; y = -2.0 if k % 2 == 0 else -3.7; st = 25; z0 = k * f
                for j in range(st): t = (j + .5) / st; b.box((-s * L / 2 + s * L * t, y, z0 + f * (j + 1) / st - .06), (L / st + .06, 1.6, .12), 'Trim')
                for q in (-.8, .8): b.bar((-s * L / 2, y + q, z0 - .1), (s * L / 2, y + q, z0 + f - .1), .12, .35, IR)
                b.railing((-s * L / 2, y - .8 if k % 2 else y - .8, z0 + .1), (s * L / 2, y - .8, z0 + f), .95, IR, 2); b.box((s * (L / 2 + .85), -2.85, z0 + f - .08), (1.75, 3.35, .16), 'Trim', .02); b.railing((s * (L / 2 + 1.68), -4.5, z0 + f), (s * (L / 2 + 1.68), -1.2, z0 + f), .95, IR, 2); b.railing((s * (L / 2), -4.5, z0 + f), (s * (L / 2 + 1.68), -4.5, z0 + f), .95, IR, 2); b.box((s * (L / 2 + 1.5), -4.3, (z0 + f) / 2), (.3, .3, z0 + f), IR, .02)
            b.box((L / 2 + .85, -.9, 24.92), (1.75, 1.5, .16), 'Trim', .02)
    elif i == 2:
        b.box((0, .4, 2.4), (9.98, .8, 7.2), 'AshlarDark', .04); b.box((0, .4, 6.1), (9.98, 1.1, .25), 'Trim', .04); b.box((0, .4, .3), (9.98, 1.1, .8), 'Trim', .04); [b.box((x, .4, 3), (1.0, 1.2, 6.6), 'Ashlar', .05) for x in (-4.5,)]
        for k in range(14): x = -4.7 + k * .72; b.cyl((x, .4, 6.2), (x, .4, 7.0), .025, IR, 5)
        b.bar((-5, .4, 6.8), (5, .4, 6.8), .05, .05, IR)
    else:
        for q in (-1, 1): b.box((q * 3.4, .5, 3.6), (1.6, 1.6, 8.6), 'Ashlar', .06); b.box((q * 3.4, .5, 8.0), (2.0, 2.0, .4), 'Trim', .05); b.box((q * 4.6, .4, 2.4), (.8, .8, 7.2), 'AshlarDark')
        for q in (-1, 1):
            with b.at(T(q * 2.55, .5, .05), R(-q * 72)):   # leaves stand open
                for k in range(8): b.box((-q * (.15 + k * .33), 0, 2.5), (.09, .06, 4.8), IR); b.cyl((-q * (.15 + k * .33), 0, 4.9), (-q * (.15 + k * .33), 0, 5.35), .03, BR, 6, r1=.004)
                for z in (.4, 2.6, 4.6): b.box((-q * 1.3, 0, z), (2.6, .08, .16), IR)
                b.box((-q * 1.3, 0, 1.4), (2.5, .05, 1.7), 'IronPlate')
        b.bar((-2.7, .5, 7.2), (2.7, .5, 7.2), .3, .5, IR, .03); [b.sphere((q * 3.4, .5, 8.45), .32, 'Crystal', 6, 4) for q in (-1, 1)]


@asset('Hero/Gate', 'SM_ScannerTower', interior=True)
def tower(b):
    """35 m wide, 20 m deep, 55 m high. Canal arch in the middle, a scanner gate each side, research room at the wall walk."""
    W, D = 35, 20; ops = [Op(17.5, -5, 11, 7.2, 'seg'), Op(5.6, 0, 6.6, 7.6, 'round'), Op(29.4, 0, 6.6, 7.6, 'round')]
    for t, a in (((-W / 2, 0), 0), ((W / 2, D), 180)):
        with b.at(T(*t), R(a)):
            wall(b, W, -5, 13, ops, 'AshlarDark', 1.2, 'Ashlar')
            for o in ops: trim_path(b, ([(o.top[0][0], o.z)] if o.kind != 'seg' else []) + o.top + ([(o.top[-1][0], o.z)] if o.kind != 'seg' else []), .8, .3, 'Trim'); b.box((o.x, -.25, o.z + o.h + .5), (1.1, .8, 1.6), 'Trim', .06)
            wall(b, W, 13, 25, [Op(x, 15.5, 1.5, 6.5, 'round') for x in (5.6, 11.5, 17.5, 23.5, 29.4)], 'AshlarDark', .5)
            for x in (5.6, 11.5, 17.5, 23.5, 29.4): window(b, Op(x, 15.5, 1.5, 6.5, 'round'), 'Lancets', True, th=.5)
            b.box((W / 2, -.3, 13), (W + .8, .9, .7), 'Trim', .08)
            for x in (.9, 10.2, 24.8, W - .9): b.box((x, -.7, 10.2 if x in (.9, W - .9) else 10.2), (2.0, 1.6, 31), 'Ashlar', .08)
    for x0, x1 in ((-W / 2 + 2.3, -W / 2 + 8.9), (-5.5, 5.5), (W / 2 - 8.9, W / 2 - 2.3)):   # passage walls and vaults
        o = ops[1] if x0 < -9 else (ops[0] if x0 < 0 else ops[2]); off = -W / 2
        for (xa, za), (xb, zb) in zip(o.top, o.top[1:]): b.quad((xa + off, D - 1.2, za), (xb + off, D - 1.2, zb), (xb + off, 1.2, zb), (xa + off, 1.2, za), 'Ashlar')
        z = o.z; b.quad((x0, 1.2, z), (x0, D - 1.2, z), (x0, D - 1.2, o.zs), (x0, 1.2, o.zs), 'Ashlar'); b.quad((x1, D - 1.2, z), (x1, 1.2, z), (x1, 1.2, o.zs), (x1, D - 1.2, o.zs), 'Ashlar')
        if o.kind == 'round': b.quad((x0, 0, .02), (x1, 0, .02), (x1, D, .02), (x0, D, .02), 'Flagstone')
    for s in (-1, 1):                                      # side faces up to the wall walk, openings above it
        with b.at(T(s * W / 2, 0 if s > 0 else D), R(90 * s)):
            wall(b, D, -5, 25, [], 'AshlarDark'); d = Op(7.5 if s > 0 else 12.5, 25, 1.6, 2.9, 'round'); wall(b, D, 25, 34, [d], 'AshlarDark', .4); doorway(b, d, 'IronPlate', 'IronPlate', leaf=False, th=.4, hood=False, steps=0); b.box((D / 2, -.2, 34), (D + .8, .8, .6), 'Trim', .06)
    for t, a in (((-W / 2, 0), 0), ((W / 2, D), 180)):     # research-room storey
        with b.at(T(*t), R(a)):
            wo = [Op(x, 27, 2.4, 5, 'round') for x in (4.5, 9.7, 25.3, 30.5)]; wall(b, W, 25, 34, wo, 'AshlarDark', .4); [window(b, o, 'Industrial', True, th=.4, clear=True) for o in wo]; b.box((W / 2, -.3, 25), (W + .8, .9, .6), 'Trim', .08); b.box((W / 2, -.3, 34), (W + .8, .9, .7), 'Trim', .08)
            for k in range(24): bracket(b, .9 + k * 1.44, 33.7, .8, 1.1, 'Trim', .35)
            with b.at(T(W / 2, -.75, 29.6)): clockface(b, 2.7, (10.1, 2)); b.box((0, .5, 0), (6.6, .8, 7.0), 'Ashlar', .1)
    b.quad((-W / 2 + .4, .4, 25.02), (W / 2 - .4, .4, 25.02), (W / 2 - .4, D - .4, 25.02), (-W / 2 + .4, D - .4, 25.02), 'Flagstone'); b.quad((-W / 2 + .4, D - .4, 33.5), (W / 2 - .4, D - .4, 33.5), (W / 2 - .4, .4, 33.5), (-W / 2 + .4, .4, 33.5), WP)
    for t, a, L, oo in (((-W / 2, 0), 0, W, [Op(x, 27, 2.4, 5) for x in (4.5, 9.7, 25.3, 30.5)]), ((W / 2, D), 180, W, [Op(x, 27, 2.4, 5) for x in (4.5, 9.7, 25.3, 30.5)]), ((W / 2, 0), 90, D, [Op(7.5, 25, 1.6, 2.9)]), ((-W / 2, D), 270, D, [Op(12.5, 25, 1.6, 2.9)])):
        with b.at(T(*t), R(a)): wall_in(b, L, 25.02, 33.5, oo, 'Ashlar', .42)
    for x in np.linspace(-14, 14, 7): b.box((x, D / 2, 33.2), (.45, D - 1, .55), IR, .03)
    # stepped crown, crystal lantern
    F = [(-W / 2, 0), (W / 2, 0), (W / 2, D), (-W / 2, D)]; b.poly([(*p, 34.3) for p in F], 'Flagstone')
    for q in F: b.box((q[0] * .94, D / 2 + (q[1] - D / 2) * .9, 37), (3, 3, 6.4), 'Ashlar', .08)
    for q in F:
        with b.at(T(q[0] * .94, D / 2 + (q[1] - D / 2) * .9, 40.2)): b.lathe([(0, 0), (2.35, 0), (2.4, .3), (1.5, 2.0), (.35, 4.6), (.2, 5.2), (0, 5.4)], 8, CU, smooth=False)
    with b.at(T(0, D / 2, 34)):
        b.lathe([(8.2, 0), (8.2, 1.2), (7.2, 1.6), (7.0, 8.5), (7.7, 9.2), (7.7, 9.9), (6.8, 10.1)], 12, 'AshlarDark', smooth=False)
        for k in range(12):
            with b.at(R(k * 30 + 15), T(6.85, 0, 0), R(90)): window(b, Op(0, 2.6, 1.7, 4.8, 'round'), 'Lancets', True, th=.05)
        b.lathe([(6.9, 10), (6.6, 12), (5.4, 14.2), (3.6, 15.8), (2.2, 16.4)], 24, CU); [b.tube([((r_ + .08) * math.cos(a), (r_ + .08) * math.sin(a), z) for r_, z in ((6.9, 10), (6.6, 12), (5.4, 14.2), (3.6, 15.8), (2.2, 16.4))], .12, BR, 6) for a in np.linspace(0, 2 * PI, 13)[:-1]]
        b.lathe([(2.3, 16.3), (2.4, 16.8), (1.9, 17)], 12, BR); b.lathe([(.9, 16.8), (1.25, 18.4), (.6, 20), (0, 21)], 6, 'Crystal', smooth=False); [b.tube([(2.0 * math.cos(a), 2.0 * math.sin(a), 16.8), (1.9 * math.cos(a), 1.9 * math.sin(a), 19), (0, 0, 21)], .1, BR, 6) for a in np.linspace(0, 2 * PI, 7)[:-1]]
    for s in (-1, 1): b.pipe([(s * 7.3, -1.95, 0), (s * 7.3, -1.95, 24.4), (s * 7.3, -.6, 24.4)], .4, CU, n=14); [b.box((s * 7.3, -1.7, z), (1.3, .7, .22), IR, .03) for z in (3, 9, 15, 21)]
    return {}


@variants('Hero/Gate', ['SM_ScannerGate', 'SM_ScannerRing', 'SM_CanalGrate'])
def scanner(b, i):
    if i == 0:                                             # frame for a 6.6 m portal
        for q in (-1, 1): b.box((q * 2.9, 0, 2.6), (.7, 1.6, 5.2), 'IronPlate', .06); [b.box((q * 2.5, 0, z), (.16, .5, .5), 'Crystal', .05) for z in (1.0, 2.2, 3.4, 4.6)]; b.box((q * 2.9, 0, .2), (1.0, 2.0, .4), 'Trim', .04); b.pipe([(q * 3.1, .9, .3), (q * 3.1, .9, 4.2), (q * 3.1, .3, 4.2)], .1, CU, n=10)
        b.box((0, 0, 5.4), (6.5, 1.6, .7), 'IronPlate', .06); b.box((0, -.85, 5.4), (3.4, .1, .5), WD, .01)
        with b.at(T(0, -.92, 5.4)): b.text('PERMITS', .5, .04, 'SignGold')
        for q in (-1.9, 1.9):
            with b.at(T(q, -.82, 5.4), R(90, 'X')): b.gear(.3, 12, .08, BR)
    elif i == 1:
        with b.at(R(90, 'X')): b.tube([(2.2 * math.cos(a), 2.2 * math.sin(a), 0) for a in np.linspace(0, 2 * PI, 41)[:-1]], .14, SL, 10, closed=True); [b.box((2.2 * math.cos(a), 2.2 * math.sin(a), 0), (.34, .34, .42), BR, .04) for a in np.linspace(0, 2 * PI, 9)[:-1]]
        for a in np.linspace(0, 2 * PI, 9)[:-1]: b.sphere((2.0 * math.cos(a + .39), 0, 2.0 * math.sin(a + .39)), .13, 'Crystal', 6, 4)
    else:
        for k in range(23): b.cyl((-5.4 + k * .49, 0, -5), (-5.4 + k * .49, 0, 2.0), .05, 'Rust', 7)
        for z in (-3.8, -2, -.4, 1.2): b.box((0, 0, z), (11, .14, .16), 'Rust')


# ---------------------------------------------------------------- canal parts
@variants(CAN, ['SM_Boat_A', 'SM_Boat_Barge', 'SM_CanalLadder', 'SM_MooringPost', 'SM_CanalSteps', 'SM_Jetty', 'SM_Fish_OrangeWhite', 'SM_Fish_Blue', 'SM_SewerOutfall'])
def canal(b, i):
    if i < 2:
        L, W, h = ((4.2, 1.4, .55), (9.0, 2.6, .9))[i]; X = np.linspace(-1, 1, 15); f = lambda t: max(.04, (1 - abs(t) ** 2.6)) if i == 0 else max(.5, 1 - abs(t) ** 6 * .5)
        rows = [(-.0, .45), (.45, .82), (1.0, 1.0)]; V = []; sh = lambda t: .22 * abs(t) ** 2.5 * (1.4 if i == 0 else .8)
        for t in X:
            for s in (-1, 1):
                for z, k in (rows if s < 0 else rows[::-1]): V.append((t * L / 2, s * W / 2 * f(t) * k, z * h + sh(t)))
        for e, sg in ((1.0, 1), (.93, -1)):
            Q = [(x * (1 if e == 1 else .98), y * e, z + (0 if e == 1 else .04)) for x, y, z in V]; n = 6; F = [(a * n + k, (a + 1) * n + k, (a + 1) * n + k + 1, a * n + k + 1) for a in range(14) for k in (0, 1, 3, 4)]
            F += [(a * n + 5, (a + 1) * n + 5, (a + 1) * n, a * n) for a in range(14)]
            b.add(Q, [q if sg > 0 else q[::-1] for q in F], WP if sg < 0 else ['WoodPainted_Blue', 'WoodPainted_Red'][i], grain=(1, 0, 0))
        for t0, t1 in zip(X, X[1:]):
            for s in (-1, 1): b.bar((t0 * L / 2, s * W / 2 * f(t0) * .97, h + sh(t0)), (t1 * L / 2, s * W / 2 * f(t1) * .97, h + sh(t1)), .1, .06, WD)
        for q in (-1, 1): k = 0 if q < 0 else -1; t = X[k]; p = [(t * L / 2, s * W / 2 * f(t) * kk, z * h + sh(t)) for s in (-1, 1) for z, kk in (rows if s < 0 else rows[::-1])]; b.poly(p[::-1] if q > 0 else p, WD); p = [(x - q * .05, y, z) for x, y, z in p]; b.poly(p if q > 0 else p[::-1], WD)
        if i == 0: [b.box((x, 0, .38), (.28, 1.15, .05), WP, .01) for x in (-.9, .2, 1.1)]; b.bar((-1.4, .2, .6), (1.3, .55, .66), .05, .04, WP)
        else:
            b.box((0, 0, .12), (7.6, 1.8, .1), WP); [b.box((x, 0, .7), (1.2, 1.1, .9), 'Fabric_Green' if x else WP, .06) for x in (-1.6, 0, 1.5)]
            for t, a, LL in (((2.3, -.9), 0, 1.7), ((4.0, -.9), 90, 1.8), ((4.0, .9), 180, 1.7), ((2.3, .9), 270, 1.8)):
                with b.at(T(*t, .2), R(a)): o = Op(LL / 2, .9, .7, .6); wall(b, LL, 0, 1.9, [o], 'WoodPainted_Green', .06); window(b, o, 'Sash', True, trim=WP, th=.06)
            b.box((3.15, 0, 2.14), (2.0, 2.1, .1), CU, .03); b.cyl((3.5, .4, 2.1), (3.5, .4, 3.0), .1, IR, 10)
    elif i == 2:
        for q in (-1, 1): b.box((q * .25, 0, -2.0), (.06, .06, 4.6), IR, .01); b.tube([(q * .25, 0, .25), (q * .25, 0, .75), (q * .25, .3, .9), (q * .25, .6, .75), (q * .25, .6, 0)], .025, IR, 6)
        [b.cyl((-.25, 0, -4.1 + k * .3), (.25, 0, -4.1 + k * .3), .018, IR, 6) for k in range(15)]
    elif i == 3: b.lathe([(.13, 0), (.13, .55), (.2, .62), (.2, .72), (.1, .8), (0, .82)], 12, IR); [b.tube([(.16 * math.cos(a), .16 * math.sin(a), .22 + .07 * k) for a in np.linspace(0, 2 * PI, 13)[:-1]], .03, 'Rope', 5, closed=True) for k in range(3)]
    elif i == 4:                                           # stair cut along the canal wall down to the water
        for k in range(18): b.box((-2.7 + k * .32, 0, -2.6 + (2.6 - .145 * (k + 1)) / 2 + .0), (.33, 1.5, 2.6 - .145 * (k + 1)), 'CanalStone', .015)
        b.box((3.9, 0, -2.6), (2.0, 1.5, .3), 'CanalStone', .03); b.railing((-2.8, -.72, 0), (2.9, -.72, -2.6), .85, IR, 2)
    elif i == 5:
        for k in range(14): b.box((-1.95 + k * .3, 0, 0), (.28, 2.2, .06), WP, .006)
        for x in (-1.8, 1.8): [b.cyl((x, y, -3.4), (x, y, .8), .1, WD, 8) for y in (-.95, .95)]; b.box((x, 0, -.12), (.16, 2.2, .18), WD)
    elif i in (6, 7): fish(b, .3 if i == 6 else .36, 'Fish_Orange' if i == 6 else 'Fish_Blue', 'Fish_White' if i == 6 else None)
    else:
        b.pipe([(0, .6, 0), (0, -.25, 0)], .5, 'Rust', n=16); b.cyl((0, -.1, 0), (0, -.12, 0), .47, 'Black', 16); [b.box((x, -.27, 0), (.04, .04, .95), IR) for x in (-.3, -.1, .1, .3)]


@asset('Hero/Market', 'SM_Fountain')
def fountain(b):
    """Central market fountain with crystal regulator, on its own ring of cobbles."""
    b.ringplate(circle(8.0, 48), circle(4.5, 48), 0, .02, 'CobbleWarm'); b.ringplate(circle(8.35, 48), circle(8.0, 48), 0, .03, 'Trim')
    b.lathe([(4.6, 0), (4.6, .18), (4.1, .18), (4.1, .36), (3.6, .36)], 8, 'Trim', smooth=False); b.lathe([(3.5, .3), (3.5, .95), (3.75, 1.05), (3.75, 1.18), (3.3, 1.18), (3.25, 1.0), (3.2, .4)], 32, 'Ashlar'); b.lathe([(3.22, .92), (0, .92)], 32, 'Water')
    b.lathe([(1.1, .3), (1.1, 1.0), (.7, 1.2), (.55, 1.6), (.5, 2.3), (.75, 2.5), (1.6, 2.75), (1.95, 2.98), (1.95, 3.1), (1.75, 3.1), (1.4, 2.95), (0, 2.9)], 24, 'Trim'); b.lathe([(1.75, 3.04), (0, 3.04)], 24, 'Water')
    b.lathe([(.4, 2.9), (.3, 3.3), (.28, 3.9), (.45, 4.05), (.95, 4.25), (1.1, 4.4), (1.1, 4.5), (.95, 4.5), (0, 4.38)], 20, 'Trim'); b.lathe([(.25, 4.38), (.42, 4.55), (.36, 4.75), (.2, 4.8)], 14, BR); b.lathe([(.2, 4.75), (.34, 5.3), (.18, 5.9), (0, 6.3)], 6, 'Crystal', smooth=False)
    for a in np.linspace(0, 2 * PI, 4)[:-1]: b.tube([(.38 * math.cos(a), .38 * math.sin(a), 4.7), (.62 * math.cos(a), .62 * math.sin(a), 5.4), (.3 * math.cos(a), .3 * math.sin(a), 6.2), (0, 0, 6.45)], .035, BR, 6)
    for k in range(12):                                    # falling water
        a = k * PI / 6; c, s = math.cos(a), math.sin(a); b.tube([(1.93 * c, 1.93 * s, 3.05), (2.15 * c, 2.15 * s, 2.7), (2.28 * c, 2.28 * s, 1.9), (2.33 * c, 2.33 * s, .92)], [.05, .06, .07, .09], 'PipeWater', 6)
        if k % 2: b.tube([(1.08 * c, 1.08 * s, 4.45), (1.25 * c, 1.25 * s, 4.1), (1.32 * c, 1.32 * s, 3.04)], [.03, .04, .05], 'PipeWater', 6)
    for k in range(4):
        with b.at(R(k * 90 + 45), T(0, -3.4, .55)): b.sphere((0, -.08, .1), .24, 'Trim', 10, 7); b.pipe([(0, -.1, .1), (0, -.5, .1), (0, -.5, -.05)], .05, BR, n=8)
    for k in range(5):
        a = k * 1.3; q = 2.6
        with b.at(T(q * math.cos(a), q * math.sin(a), .8), R(math.degrees(a) + 80)): fish(b, .3, 'Fish_Orange' if k % 2 else 'Fish_Blue', 'Fish_White' if k % 2 else None)


# ---------------------------------------------------------------- airships
@variants(AIR, ['SM_Airship_Transport', 'SM_Airship_Patrol'], grime=0)
def airship(b, i):
    """Nose along +X, origin at hull centre."""
    L, r = ((72, 9.0), (42, 5.6))[i]; n = 26; hull = 'Fabric' if i else 'Leather'; pr = lambda t: r * (max(0, 1 - abs(t) ** 2.5)) ** .62; X = np.linspace(-1, 1, n + 1); prof = [(pr(t), (t + 1) * L / 2) for t in X]
    with b.at(T(-L / 2, 0, 0), R(90, 'Y')): b.lathe(prof, 32, 'Fabric' if i else 'Hull_Canvas'); [b.lathe([(pr(t) + .02, (t + 1) * L / 2 - .12), (pr(t) + .16, (t + 1) * L / 2 - .08), (pr(t) + .16, (t + 1) * L / 2 + .08), (pr(t) + .02, (t + 1) * L / 2 + .12)], 32, SL if i == 0 else BR) for t in X[2:-2:2]]
    for a in np.linspace(0, 2 * PI, 17)[:-1]: b.tube([(t * L / 2, (pr(t) + .05) * math.cos(a), (pr(t) + .05) * math.sin(a)) for t in X], .09, SL if i == 0 else CU, 5)
    for a in (0, 90, 180, 270):                            # tail fins
        with b.at(R(a, 'X')): b.sheet([(-L * .47, 0, r * .2), (-L * .33, 0, r * .72), (-L * .42, 0, r * 1.5), (-L * .53, 0, r * 1.35)], 'Hull_Canvas' if i == 0 else 'Fabric_Red', .25); [b.bar((-L * .47 + k * L * .035, 0, r * .3 + k * .3), (-L * .515 + k * L * .03, 0, r * 1.35 + k * .1), .32, .15, BR) for k in range(4)]
    gz = -r - 2.6; gl = L * (.46 if i == 0 else .38); gw = 5.2 if i == 0 else 3.2; hh = 3.4 if i == 0 else 2.6
    for x in np.linspace(-gl / 2, gl / 2, 7): [b.bar((x, q * gw / 2, gz + hh / 2), (x * 1.08, q * r * .55, -r * .78), .09, .09, IR) for q in (-1, 1)]
    P = [(-gl / 2, -gw / 2), (gl / 2 - 2, -gw / 2), (gl / 2 + 2.2, 0), (gl / 2 - 2, gw / 2), (-gl / 2, gw / 2)]
    with b.at(T(0, 0, gz)):
        b.ring([(-1.2, -hh / 2 - .9), (0, -hh / 2), (0, -hh / 2 + 1.0), (.12, -hh / 2 + 1.05), (.12, -hh / 2 + 1.2), (0, -hh / 2 + 1.25), (0, hh / 2), (.35, hh / 2 + .1), (.35, hh / 2 + .3), (-1.2, hh / 2 + .8)], P, 'WoodPainted_Red' if i else 'WoodDark'); b.poly([(x * .95, y * .54, -hh / 2 - .9) for x, y in P][::-1], IR); b.poly([(x * .95, y * .54, hh / 2 + .8) for x, y in P], CU)
        for q in (-1, 1):
            with b.at(T(-q * gl / 2 if q > 0 else gl / 2 - 2, -q * gw / 2 if q > 0 else gw / 2, 0), R(0 if q > 0 else 180)): m = int((gl - 2) / 1.9); [window(b, Op(1.2 + k * 1.9, -hh / 2 + 1.45, 1.0, 1.3, 'round'), 'RoundFan', k % 3 != 1, trim=BR, th=.06) for k in range(m)]
            b.railing((-gl / 2, q * (gw / 2 + .3), hh / 2 + .35), (gl / 2 - 2, q * (gw / 2 + .3), hh / 2 + .35), .9, BR, 0, post=2.5, r=.03)
        for q in (-1, 1):                                  # engine pods and propellers
            for x in (-gl * .38, gl * .22):
                b.bar((x, q * gw / 2, .4), (x, q * (gw / 2 + 2.6), .6), .3, .5, IR); b.cyl((x - 1.3, q * (gw / 2 + 2.8), .6), (x + 1.2, q * (gw / 2 + 2.8), .6), .62, CU, 16, r1=.4); b.cyl((x - 1.7, q * (gw / 2 + 2.8), .6), (x - 1.3, q * (gw / 2 + 2.8), .6), .2, BR, 10)
                for k in range(4):
                    a = k * PI / 2 + .3
                    with b.at(T(x - 1.6, q * (gw / 2 + 2.8), .6), R(math.degrees(a), 'X'), T(0, 0, .95), R(24)): b.box((0, 0, 0), (.06, .34, 1.7), BR, .02)
        if i == 0:                                         # reinforced cages under the hull, shuttered (contents undecided)
            for x in (-gl * .3, 0, gl * .3 - 1):
                b.box((x, 0, -hh / 2 - 3.1), (5.6, 4.2, 3.6), 'IronPlate', .1); [b.box((x + q * 2.75, s * 2.05, -hh / 2 - 3.1), (.4, .4, 4.2), IR, .05) for q in (-1, 1) for s in (-1, 1)]; [b.box((x - 2.2 + k * .55, s * 2.16, -hh / 2 - 3.1), (.12, .14, 3.4), SL) for k in range(9) for s in (-1, 1)]; [b.cyl((x + q * 2, 0, -hh / 2 - 1.3), (x + q * 2, 0, -hh / 2 - .6), .12, IR, 8) for q in (-1, 1)]; b.sphere((x, -2.2, -hh / 2 - 1.5), .32, 'Crystal', 6, 4); b.sphere((x, 2.2, -hh / 2 - 1.5), .32, 'Crystal', 6, 4)
        with b.at(T(gl / 2 + 1.2, 0, -hh / 2 - .5)): lantern(b, -.6, 1.6)
    b.cyl((L / 2 - .6, 0, 0), (L / 2 + 1.6, 0, 0), .5, BR, 14, r1=.05)


# ---------------------------------------------------------------- distant skyline (scenery only, not playable)
@variants(BKD, ['SM_Skyline_A', 'SM_Skyline_B', 'SM_Skyline_C', 'SM_FarRoofs'])
def skyline(b, i):
    r = b.rnd; m = 'BackdropHaze'
    def spire(x, y, w, h, st):
        with b.at(T(x, y, 0), R(r.uniform(0, 90))):
            if st == 0:
                b.box((0, 0, h * .4), (w, w, h * .8), m); b.box((0, 0, h * .8), (w * 1.18, w * 1.18, h * .025), m); b.box((0, 0, h * .86), (w * .8, w * .8, h * .12), m); b.lathe([(w * .62, h * .92), (w * .3, h * 1.06), (w * .06, h * 1.28), (0, h * 1.36)], 4, 'BackdropRoof', smooth=False, a0=45, a1=405); [b.box((sx * w * .5, sy * w * .5, h * .45), (w * .2, w * .2, h * .92), m) for sx in (-1, 1) for sy in (-1, 1)]
                for a in range(4):
                    with b.at(R(a * 90), T(0, -w * .52, h * .7)): b.poly([(p[0], 0, p[1]) for p in circle(w * .3, 16)], 'Paper')
            elif st == 1: b.lathe([(w * .55, 0), (w * .5, h * .7), (w * .62, h * .73), (w * .6, h * .78), (w * .45, h * .8), (w * .42, h * .9), (w * .3, h * .98), (w * .08, h * 1.05), (w * .04, h * 1.2), (0, h * 1.22)], 10, m, smooth=False)
            else: b.box((0, 0, h * .35), (w * 1.7, w * 1.1, h * .7), m); b.add([(-w * .85, -w * .6, h * .7), (w * .85, -w * .6, h * .7), (w * .85, w * .6, h * .7), (-w * .85, w * .6, h * .7), (-w * .85, 0, h * .95), (w * .85, 0, h * .95)], [(0, 1, 5, 4), (2, 3, 4, 5)], 'BackdropRoof'); b.add([(w * .85, -w * .6, h * .7), (w * .85, w * .6, h * .7), (w * .85, 0, h * .95), (-w * .85, w * .6, h * .7), (-w * .85, -w * .6, h * .7), (-w * .85, 0, h * .95)], [(0, 1, 2), (3, 4, 5)], m); b.cyl((w * .6, 0, h * .7), (w * .6, 0, h * 1.15), w * .08, m, 8)
            if st != 1:
                for _ in range(0):
                    with b.at(R(r.choice([0, 180]))): z = r.uniform(.12, .62) * h; x_ = r.uniform(-.38, .38) * w; y_ = -w * (.503 if st == 0 else .553); s = r.uniform(.8, 1.5); b.quad((x_ - s * .4, y_, z), (x_ + s * .4, y_, z), (x_ + s * .4, y_, z + s * 1.5), (x_ - s * .4, y_, z + s * 1.5), 'LampGlow')
    if i < 3:
        for k in range(30 if i < 2 else 22): spire(r.uniform(-110, 110), r.uniform(-45, 45), r.uniform(8, 17), r.uniform(28, 66) * (1.45 if k == 0 else 1), r.choice([0, 0, 1, 2, 2]))
    else:
        for k in range(60):
            x, y = -95 + (k % 12) * 17 + r.uniform(-3, 3), -40 + (k // 12) * 20 + r.uniform(-3, 3); w, d_, h = r.uniform(10, 15), r.uniform(10, 14), r.uniform(10, 17)
            with b.at(T(x, y, 0), R(r.uniform(-12, 12))): w1 = r.choice(['PlasterGrey', 'Plaster', 'Brick', 'BrickSoot', 'PlasterOchre']); b.box((0, 0, h / 2), (w, d_, h), w1); hd = d_ / 2 + .5; b.add([(-w / 2 - .5, -hd, h), (w / 2 + .5, -hd, h), (w / 2 + .5, hd, h), (-w / 2 - .5, hd, h), (-w / 2 - .5, 0, h + 4), (w / 2 + .5, 0, h + 4)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], 'Slate'); b.box((w * .3, 1, h + 3), (1.4, .9, 4), 'Brick')


@asset(BRG, 'SM_ArchBridge_Avenue', grime=.2)
def archbridge(b):
    """Stone arch between two roofs over a 9 m avenue. Deck top z=0, spans x -4.55..4.55, about 9 m of headroom under it."""
    W, h = 3.0, 4.55; A = arch_curve(-h, h, -4.2, 3.35, 18); b.quad((-h - .4, -W / 2, 0), (h + .4, -W / 2, 0), (h + .4, W / 2, 0), (-h - .4, W / 2, 0), 'Flagstone')
    for (xa, za), (xb, zb) in zip(A, A[1:]):
        b.quad((xb, W / 2, zb), (xb, -W / 2, zb), (xa, -W / 2, za), (xa, W / 2, za), 'Ashlar')
        for s in (-1, 1): q = [(xa, s * W / 2, za), (xb, s * W / 2, zb), (xb, s * W / 2, -.02), (xa, s * W / 2, -.02)]; b.poly(q if s < 0 else q[::-1], 'Ashlar')
    for s in (-1, 1):
        with b.at(R(0 if s < 0 else 180), T(0, -W / 2, 0)): trim_path(b, A, .5, .1, 'Trim'); b.box((0, -.12, -.55), (.7, .4, 1.0), 'Trim', .05)
        b.box((0, s * (W / 2 - .13), .3), (2 * h, .26, .8), 'Ashlar', .02); b.box((0, s * (W / 2 - .13), .74), (2 * h + .1, .4, .1), 'Trim', .02); b.box((0, s * (W / 2 + .03), -.12), (2 * h, .2, .24), 'Trim', .03)
        for x in (-h + .3, -1.5, 1.5, h - .3): b.box((x, s * (W / 2 - .13), .45), (.44, .42, 1.1), 'Trim', .03)
        for x in (-1.5, 1.5):
            with b.at(T(x, s * (W / 2 - .13), 1.0)): lantern(b, 0, .75)
        for x in (-h + .12, h - .12): b.box((x, s * (W / 2 - .5), -4.7), (.5, .8, 1.2), 'Trim', .06)
    [b.box((q * (h + .1), 0, .1), (.5, W - .6, .22), 'Trim', .02) for q in (-1, 1)]
