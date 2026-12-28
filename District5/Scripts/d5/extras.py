"""Small street life added for the detailed version: weeds, grass, leaf litter, banners, lanterns, mended machines, kerbs and the canal swim volume."""
from .story import *
from .detail import *
from .props import cloth

ST_ = 'Props/Street'


def blades(b, P, size, lean=.35, kind='Grass'):
    G_ = np.random.default_rng(b.rnd.randrange(1 << 30)); n = len(P); a = G_.uniform(0, 2 * PI, n); D = np.c_[np.cos(a) * lean * G_.uniform(.2, 1.4, n), np.sin(a) * lean * G_.uniform(.2, 1.4, n), np.ones(n)]; N = np.c_[-np.cos(a), -np.sin(a), np.full(n, .3)]; foliage(b, P, D, N, G_.uniform(.55, 1.25, n) * size, kind, bend=.35)


@variants(ST_, ['SM_Weeds_A', 'SM_Weeds_B', 'SM_Weeds_C', 'SM_GrassPatch_A', 'SM_GrassPatch_B', 'SM_LeafLitter_A', 'SM_LeafLitter_B'], grime=0)
def weeds(b, i):
    """A-C: tufts along two metres of wall foot (wall on +y). GrassPatch: rough grass three metres across. LeafLitter: fallen leaves."""
    G_ = np.random.default_rng(40 + i); r = b.rnd
    if i < 3:
        for _ in range((9, 6, 12)[i]):
            c = np.array((G_.uniform(-1, 1), -abs(G_.normal(0, .07)) - .015, 0)); n = int(G_.integers(9, 26)); blades(b, c + np.c_[G_.normal(0, .04, n), -np.abs(G_.normal(0, .03, n)), np.zeros(n)], G_.uniform(.12, .3))
        for _ in range((2, 3, 1)[i]): bush(b, (G_.uniform(-.9, .9), -.06, .06), (.13, .07, .08), 38, .07, ['LeafIvy', 'LeafBeech', 'LeafIvy'][i])
        n = 26; foliage(b, np.c_[G_.uniform(-1.1, 1.1, n), -np.abs(G_.normal(0, .14, n)) - .02, np.full(n, .012)], G_.normal(size=(n, 3)) * (1, 1, .06), np.tile((0, 0, 1.0), (n, 1)), G_.uniform(.06, .11, n), 'LeafAutumn')
    elif i < 5:
        n = (1500, 950)[i - 3]; q = np.sqrt(G_.uniform(0, 1, n)) * 1.6; a = G_.uniform(0, 2 * PI, n); c = G_.normal(0, .05, (n, 2)); P = np.c_[q * np.cos(a) + c[:, 0], q * np.sin(a) + c[:, 1], np.zeros(n)]; P = P[(np.sin(P[:, 0] * 3.1 + i) + np.sin(P[:, 1] * 2.7 + 1)) > -1.0]; blades(b, P, (.24, .34)[i - 3], .5)
        [bush(b, (G_.uniform(-1, 1), G_.uniform(-1, 1), .07), (.2, .2, .1), 60, .075, 'LeafBeech') for _ in range(3)]
        for _ in range(14): p = (G_.uniform(-1.2, 1.2), G_.uniform(-1.2, 1.2), G_.uniform(.16, .28)); b.sphere(p, .016, ['Petal_Cream', 'Petal_Red'][i - 3], 6, 4)
    else:
        n = (170, 90)[i - 5]; foliage(b, np.c_[G_.normal(0, .62, n), G_.normal(0, .42, n), G_.uniform(.008, .03, n)], G_.normal(size=(n, 3)) * (1, 1, .08), np.tile((0, 0, 1.0), (n, 1)) + G_.normal(size=(n, 3)) * .12, G_.uniform(.06, .13, n), 'LeafAutumn', bend=.1)


def emblem(b, k, y, s=1.0):
    """Three invented house marks: the cog and shard, the two keys, the heron on the water."""
    m = 'SignGold'; P = lambda pts: (b.poly([(p[0] * s, y, p[1] * s) for p in pts], m), b.poly([(p[0] * s, -y, p[1] * s) for p in pts][::-1], m))
    def ring_(r0, r1, n=28, cx=0, cz=0): [P([(cx + r1 * math.cos(a), cz + r1 * math.sin(a)), (cx + r1 * math.cos(c), cz + r1 * math.sin(c)), (cx + r0 * math.cos(c), cz + r0 * math.sin(c)), (cx + r0 * math.cos(a), cz + r0 * math.sin(a))][::-1]) for a, c in zip(np.linspace(0, 2 * PI, n + 1), np.linspace(0, 2 * PI, n + 1)[1:])]
    if k == 0:
        ring_(.2, .26); [P([(.25 * math.cos(a - .12), .25 * math.sin(a - .12)), (.32 * math.cos(a - .09), .32 * math.sin(a - .09)), (.32 * math.cos(a + .09), .32 * math.sin(a + .09)), (.25 * math.cos(a + .12), .25 * math.sin(a + .12))]) for a in np.linspace(0, 2 * PI, 11)[:-1]]; P([(0, -.16), (.07, -.02), (.05, .1), (0, .17), (-.05, .1), (-.07, -.02)])
    elif k == 1:
        for q in (-1, 1): c, n = math.cos(q * .7), math.sin(q * .7); t = lambda p: (p[0] * c - p[1] * n, p[0] * n + p[1] * c); [P([t(p) for p in L_]) for L_ in ([(-.022, -.3), (.022, -.3), (.022, .16), (-.022, .16)], [(.022, -.28), (.1, -.28), (.1, -.22), (.022, -.22)], [(.022, -.17), (.08, -.17), (.08, -.12), (.022, -.12)])]; o = t((0, .23)); ring_(.045, .085, 16, *o)
    else:
        P([(-.05, -.12), (.1, -.1), (.2, .02), (.06, .06), (-.06, .02)]); P([(-.06, .0), (-.02, .02), (-.05, .16), (-.09, .16)]); P([(-.09, .16), (-.05, .16), (-.06, .23), (-.1, .24)]); P([(-.1, .24), (-.09, .19), (-.27, .17)]); [P([(x, -.3), (x + .015, -.3), (x + .015, -.1), (x, -.1)]) for x in (0, .06)]; [P([(-.26, z), (.26, z), (.22, z + .022), (-.22, z + .022)]) for z in (-.34, -.4)]


@variants(ST_, ['SM_Banner_CogAndShard', 'SM_Banner_TwoKeys', 'SM_Banner_Heron'], grime=.6)
def banner(b, i):
    """Guild banner on an iron arm. Wall is at y = 0, cloth hangs in the street and reads from both sides. The marks are invented for District 5."""
    m, m2 = [('Fabric_Red', 'Fabric_Ochre'), ('Fabric_Green', 'Fabric'), ('Fabric_Blue', 'Fabric_Ochre')][i]; W, H = .95, 2.7
    b.box((0, -.02, 0), (.12, .04, .5), 'Iron', .01); b.tube([(0, 0, .12), (0, -.55, .14), (0, -1.2, .12)], .02, 'Iron', 7); b.tube([(0, 0, -.2), (0, -.22, -.12), (0, -.42, .1)], .013, 'Iron', 5); b.sphere((0, -1.24, .12), .04, 'Brass', 9, 6)
    with b.at(T(0, -.68, .06), R(90)):
        [b.tube([(x + .03 * math.cos(a), .03 * math.sin(a), .045) for a in np.linspace(0, 2 * PI, 9)[:-1]], .005, 'Iron', 4, closed=True) for x in np.linspace(-W / 2 + .06, W / 2 - .06, 5)]
        n, k = 14, 22; q = n + 1; yf = lambda s, t: .05 * math.sin(s * 2 * PI * 1.5 + t * 2) * (.15 + t) + .02 * math.sin(s * 11 + t * 9) * t; V = []
        for v in range(k + 1):
            for u in range(n + 1): s, t = u / n, v / k; V.append(((s - .5) * W, yf(s, t), -H * t - (.32 * (abs(s - .5) * 2) * max(0, t - .8) / .2)))
        F = [(v * q + u, (v + 1) * q + u, (v + 1) * q + u + 1, v * q + u + 1) for v in range(k) for u in range(n)]; bd = lambda f: (f % (n)) in (0, n - 1) or f // n in (0, k - 1)
        for sel, mm in ((False, m), (True, m2)): FF = [f for j, f in enumerate(F) if bd(j) == sel]; b.add(V, FF, mm, smooth=True); b.add([(a, c + .005, d) for a, c, d in V], [f[::-1] for f in FF], mm, smooth=True)
        with b.at(T(0, .0, -H * .42)): emblem(b, i, -.075, 1.15)


@variants(ST_, ['SM_LanternString_5m', 'SM_LanternString_12m', 'SM_FloatLantern_A', 'SM_FloatLantern_B'], grime=.3)
def lanterns(b, i):
    r = b.rnd
    def paper(s, m):
        with b.at(S(s)):
            pr = [(.07, 0), (.15, .05), (.19, .15), (.19, .23), (.15, .33), (.07, .38)]; b.lathe(pr, 14, m); [b.lathe([(q + .001, z - .004), (q + .006, z), (q + .001, z + .004)], 14, 'WoodPale') for q, z in ((.15, .05), (.19, .15), (.19, .23), (.15, .33))]
            for z in (0, .38): b.lathe([(.075, z - .012), (.082, z), (.075, z + .012), (.0, z + .012)], 12, 'WoodDark')
    if i < 2:
        L = (5.0, 12.0)[i]; sg = lambda x: -(.35, .8)[i] * (1 - (2 * x / L) ** 2); b.tube([(x, 0, sg(x)) for x in np.linspace(-L / 2, L / 2, 25)], .008, 'Rope', 5)
        for k in range((5, 11)[i]):
            x = -L / 2 + L * (k + .5) / (5, 11)[i]; s = r.uniform(.75, 1.1); d = r.uniform(.05, .16); b.cyl((x, 0, sg(x)), (x, 0, sg(x) - d), .004, 'Rope', 4)
            with b.at(T(x, 0, sg(x) - d - .39 * s), R(r.uniform(0, 90))): paper(s, ['Paper_Lantern', 'Paper_LanternRed'][k % 3 == 1])
    else:                                                  # raft lantern set on the canal
        b.box((0, 0, .02), (.36, .36, .04), 'WoodPale', .008); [b.box((q * .165, 0, .055), (.02, .36, .03), 'WoodDark') for q in (-1, 1)]
        if i == 2:
            with b.at(T(0, 0, .045)): paper(.8, 'Paper_Lantern')
        else:
            [b.box((sx * .12, sy * .12, .17), (.014, .014, .26), 'WoodDark') for sx in (-1, 1) for sy in (-1, 1)]
            for a in range(4):
                with b.at(R(a * 90)): b.quad((-.115, -.118, .05), (.115, -.118, .05), (.115, -.118, .29), (-.115, -.118, .29), 'Paper_Lantern')
        n = 5; [b.sphere((.15 * math.cos(a), .15 * math.sin(a), .06), .018, 'Petal_Cream', 6, 4) for a in np.linspace(.4, 6, n)]


@variants('Infrastructure/Machinery', ['SM_Machine_MendedRegulator', 'SM_Machine_MendedPump'])
def mended(b, i):
    """Crystal mechanisms that somebody has kept going: strapped crystal, odd plates, rope, a wedge."""
    IR_, BR_ = 'Iron', 'Brass'
    if i == 0:
        b.box((0, -.05, .7), (.95, .08, 1.35), 'IronPlate', .015); b.rivets((-.42, -.095, .1), (.42, -.095, .1), 6, .018, IR_, (0, -1, 0)); b.rivets((-.42, -.095, 1.3), (.42, -.095, 1.3), 6, .018, IR_, (0, -1, 0))
        with b.at(T(0, -.28, .42)): b.lathe([(.17, 0), (.2, .04), (.2, .08), (.15, .11)], 16, BR_, cap=True); b.lathe([(.09, .1), (.13, .32), (.055, .56), (0, .62)], 6, 'Crystal', smooth=False); [b.lathe([(k, z), (k + .014, z + .005), (k + .014, z + .04), (k, z + .045)], 6, 'Copper', smooth=False) for k, z in ((.122, .24), (.112, .37))]; b.lathe([(.15, .62), (.2, .66), (.2, .7), (.1, .78), (0, .8)], 16, BR_)
        for q in (-1, 1): b.bar((q * .17, -.28, .5), (q * .17, -.28, 1.06), .025, .025, IR_)
        with b.at(T(.27, -.1, .95), R(12, 'Y')): b.box((0, 0, 0), (.3, .012, .22), 'Copper', .003); [b.sphere((x, -.01, z), .012, IR_, 6, 4) for x in (-.12, .12) for z in (-.08, .08)]
        with b.at(T(-.28, -.1, .3), R(-8, 'Y')): b.box((0, 0, 0), (.26, .014, .3), 'IronRusty', .003); [b.sphere((x, -.01, z), .012, IR_, 6, 4) for x in (-.1, .1) for z in (-.12, .12)]
        with b.at(T(-.3, -.1, 1.02), R(90, 'X')): b.gear(.13, 12, .04, BR_)
        with b.at(T(-.12, -.12, 1.13), R(90, 'X'), R(12)): b.gear(.09, 9, .04, 'Copper')
        b.pipe([(-.3, -.1, .0), (-.3, -.24, .0), (-.3, -.24, .55), (-.12, -.28, .55)], .035, 'Copper', n=9); [b.tube([(-.3 + .045 * math.cos(a), -.24 + .045 * math.sin(a), .3 + k * .02) for a in np.linspace(0, 2 * PI, 9)[:-1]], .009, 'Rope', 4, closed=True) for k in range(5)]
    else:
        b.box((0, 0, .06), (1.3, .8, .12), 'WoodDark', .012); b.lathe([(.26, .12), (.28, .16), (.24, .2), (.24, .72), (.3, .76), (.3, .82), (.14, .96), (0, .98)], 20, 'IronRusty')
        with b.at(T(0, -.245, .47)): b.box((0, 0, 0), (.24, .03, .3), 'Brass', .006); [b.sphere((x, -.02, z), .013, IR_, 6, 4) for x in (-.09, .09) for z in (-.12, 0, .12)]
        with b.at(T(.45, 0, .12)): b.lathe([(.12, 0), (.14, .05), (.1, .08)], 12, BR_, cap=True); b.lathe([(.06, .06), (.09, .25), (.04, .45), (0, .5)], 6, 'Crystal', smooth=False); [b.tube([(.1 * math.cos(a), .1 * math.sin(a), .16 + k * .022) for a in np.linspace(0, 2 * PI, 9)[:-1]], .01, 'Rope', 4, closed=True) for k in range(4)]
        b.pipe([(.45, 0, .62), (.45, 0, .85), (.2, 0, .85)], .03, 'Copper', n=8); b.pipe([(-.24, 0, .3), (-.62, 0, .3), (-.62, 0, .0)], .055, 'Copper', n=10); b.bar((0, 0, 1.0), (-.6, .1, 1.35), .05, .06, 'WoodPlank', .008); b.box((.14, .28, .15), (.2, .1, .06), 'WoodPale', .01)
        with b.at(T(0, 0, .92)): b.cyl((0, 0, 0), (0, 0, .16), .03, 'Steel', 8)


@variants('Props/Signs', ['SM_GhostSign_LampOil', 'SM_GhostSign_Boots', 'SM_GhostSign_Loaves', 'SM_GhostSign_Clocks'], grime=0)
def ghost(b, i):
    """Old painted wall advert, almost worn away. Wall at y = 0, reads from -y."""
    A_, B_ = [('LAMP OIL', 'BY THE JUG'), ('BOOTS', 'SOLED & MENDED'), ('LOAVES', 'BAKED TWICE DAILY'), ('CLOCKS', 'KEYS & SPRINGS')][i]
    with b.at(T(0, -.012, .45)): b.text(A_, .85, .003, 'PaintFaded')
    with b.at(T(0, -.012, -.35)): b.text(B_, .36, .003, 'PaintFaded')
    for z in (1.05, -.72): b.box((0, -.012, z), (4.0, .004, .07), 'PaintFaded')


@asset('Infrastructure/Canal', 'SM_CanalSwimVolume', grime=0)
def swim(b):
    """Volume helper, not scenery: closed prism of the water, floor -5.0 m to surface -1.8 m, following the canal. Use it to size the Unreal water or physics volume."""
    from .plan import warp, WEST, EAST
    us = np.linspace(WEST, EAST + 20, 91); V = [(*warp(u, s * 4.95), z) for u in us for s, z in ((-1, -5), (1, -5), (1, -1.8), (-1, -1.8))]
    F = [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for k in range(90) for j in range(4)]; b.add(V, F + [(3, 2, 1, 0), tuple(360 + j for j in range(4))], 'Water')
