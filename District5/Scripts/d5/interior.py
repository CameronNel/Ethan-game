"""Furniture and story objects."""
from .infra import *
FU, SO = 'Interiors/Furniture', 'Interiors/Story'


def shelf_fill(b, x0, x1, y, z, kind, hmax=.3):
    r = b.rnd; x = x0
    while x < x1 - .08:
        if kind == 'herbs':
            if r.random() < .6: bottle(b, x + .05, y, z, r.uniform(.13, hmax * .8), r.uniform(.03, .05)); x += r.uniform(.1, .16)
            else: b.cyl((x + .07, y, z), (x + .07, y, z + .14), .055, 'Ceramic', 9); leaves(b, (x + .07, y, z + .2), (.07, .07, .07), 12, .07, r.choice(['Leaf_Green', 'Leaf_Rust'])); x += .18
        elif kind == 'books': w = r.uniform(.03, .07); h = r.uniform(.18, hmax * .9); b.box((x + w / 2, y, z + h / 2), (w - .004, .17, h), r.choice(['WoodPainted_Red', 'WoodPainted_Blue', 'WoodPainted_Green', 'Leather', 'Fabric_Ochre']), .003); x += w
        elif kind == 'goods':
            k = r.randrange(4)
            if k == 0: b.box((x + .12, y, z + .09), (.22, .2, .18), WP, .01); x += .28
            elif k == 1: b.cyl((x + .08, y, z), (x + .08, y, z + .2), .075, r.choice([CU, BR, 'Ceramic']), 10); x += .2
            elif k == 2: b.cyl((x + .12, y - .1, z + .07), (x + .12, y + .1, z + .07), .07, r.choice(['Fabric_Red', 'Fabric_Blue', 'Fabric']), 9); x += .24
            else: bottle(b, x + .05, y, z, .22); x += .14
        else: b.cyl((x + .08, y, z), (x + .08, y, z + r.uniform(.1, .2)), .07, r.choice(['Terracotta', 'Ceramic', 'CeramicBlue']), 10); x += .2


@variants(FU, ['SM_Shelf_Herbs', 'SM_Shelf_Books', 'SM_Shelf_Goods', 'SM_Shelf_Pots'])
def shelves(b, i):
    W, H, D = 1.8, 2.2, .34
    for q in (-1, 1): b.box((q * (W / 2 - .025), 0, H / 2), (.05, D, H), WD, .008)
    b.box((0, D / 2 - .01, H / 2), (W, .02, H), WP); b.box((0, 0, H + .03), (W + .1, D + .06, .06), WD, .01)
    for k in range(5): z = .1 + k * .42; b.box((0, 0, z), (W - .06, D, .035), WP, .004); shelf_fill(b, -W / 2 + .07, W / 2 - .07, -.02, z + .018, ['herbs', 'books', 'goods', 'pots'][i])


@variants(FU, ['SM_Counter', 'SM_Table', 'SM_Table_Round', 'SM_Chair', 'SM_Stool', 'SM_Bed', 'SM_Cot', 'SM_Cabinet', 'SM_Desk', 'SM_Wardrobe', 'SM_Rug', 'SM_Workbench'])
def furn(b, i):
    r = b.rnd
    if i == 0:
        b.box((0, 0, .5), (2.4, .6, 1.0), 'WoodPainted_Green', .01, grain=(0, 0, 1)); b.box((0, 0, 1.03), (2.55, .75, .06), WD, .015); [b.box((-.9 + k * .6, -.31, .5), (.48, .02, .75), 'WoodPainted_Green', .008) for k in range(4)]; b.box((0, 0, .05), (2.45, .66, .1), WD, .01)
        with b.at(T(.75, 0, 1.06)): b.lathe([(.1, 0), (.1, .02), (.015, .04), (.015, .35)], 10, BR); b.bar((-.2, 0, .34), (.2, 0, .34), .015, .02, BR); [b.cyl((q * .19, 0, .12), (q * .19, 0, .14), .08, BR, 10) for q in (-1, 1)]; [b.cyl((q * .19, 0, .14), (q * .19, 0, .34), .004, BR, 4) for q in (-1, 1)]
        b.box((-.7, 0, 1.1), (.3, .22, .06), 'Leather', .01)
    elif i in (1, 2):
        if i == 1: b.box((0, 0, .75), (1.6, .85, .06), WP, .012); [b.box((sx * .7, sy * .33, .36), (.08, .08, .72), WD, .01) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .2), (1.3, .06, .06), WD)
        else: b.cyl((0, 0, .72), (0, 0, .77), .52, WP, 24, smooth=False); b.cyl((0, 0, .05), (0, 0, .72), .06, WD, 10); [b.bar((0, 0, .2), (.35 * math.cos(a), .35 * math.sin(a), .02), .06, .07, WD) for a in (0, 2.1, 4.2)]
        bottle(b, .2, .1, .78); b.cyl((-.25, -.1, .78), (-.25, -.1, .85), .04, 'Ceramic', 9); b.sphere((-.05, .12, .8), .06, 'Bread', 8, 5)
    elif i == 3: b.box((0, 0, .45), (.44, .44, .04), WP, .01); [b.box((sx * .19, sy * .19, .22 if sy < 0 else .5), (.04, .04, .44 if sy < 0 else 1.0), WD, .005) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((0, .19, z), (.38, .02, .09), WP, .005) for z in (.65, .82, .95)]
    elif i == 4: b.cyl((0, 0, .46), (0, 0, .5), .18, WP, 14, smooth=False); [b.bar((.1 * math.cos(a), .1 * math.sin(a), .46), (.19 * math.cos(a), .19 * math.sin(a), 0), .035, .035, WD) for a in (0, PI / 2, PI, PI * 1.5)]
    elif i in (5, 6):
        W, L = (1.35, 2.05) if i == 5 else (.8, 1.95); [b.box((sx * (W / 2 - .04), sy * (L / 2 - .04), .45 if sy > 0 else .3), (.08, .08, .9 if sy > 0 else .6), WD if i == 5 else IR, .01) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .3), (W, L, .1), WD if i == 5 else IR, .01); b.box((0, 0, .43), (W - .06, L - .06, .18), 'Linen', .05); b.box((0, -.25, .5), (W, L * .7, .1), ['Fabric_Red', 'Fabric'][i - 5], .04); b.box((0, L / 2 - .28, .56), (W * .75, .36, .13), 'Linen', .055)
        b.box((0, L / 2 - .02, .68), (W, .05, .42), WP if i == 5 else IR, .01)
    elif i == 7: b.box((0, 0, .9), (1.1, .45, 1.8), 'WoodPainted_Blue', .012, grain=(0, 0, 1)); [b.box((q * .27, -.23, 1.25), (.48, .02, .9), 'WoodPainted_Blue', .008) for q in (-1, 1)]; [b.box((0, -.23, .2 + k * .27), (1.0, .02, .22), 'WoodPainted_Blue', .008) for k in range(2)]; [b.sphere((q * .06, -.26, 1.2), .02, BR, 6, 4) for q in (-1, 1)]; b.box((0, 0, 1.84), (1.2, .52, .08), WD, .015)
    elif i == 8:
        b.box((0, 0, .77), (1.7, .8, .05), WD, .012); [b.box((q * .6, 0, .37), (.42, .7, .74), WD, .01, grain=(0, 0, 1)) for q in (-1, 1)]; [b.box((q * .6, -.36, .15 + k * .23), (.36, .02, .19), WP, .006) for q in (-1, 1) for k in range(3)]; b.box((-.1, -.05, .8), (.32, .42, .015), 'Paper'); b.box((.35, .1, .82), (.25, .33, .05), 'Leather', .006); b.cyl((.6, -.1, .795), (.6, -.1, .86), .03, 'Bottle_Blue', 8); b.bar((.6, -.1, .85), (.66, -.06, 1.05), .006, .012, 'Linen')
        with b.at(T(-.6, .15, .795)): b.lathe([(.08, 0), (.03, .03), (.025, .2)], 10, BR); b.lathe([(.12, .2), (.1, .3), (.05, .34), (0, .34)], 12, 'Bottle_Green'); b.sphere((0, 0, .23), .03, 'LampGlow', 8, 5)
    elif i == 9: b.box((0, 0, 1.0), (1.3, .6, 2.0), WD, .015, grain=(0, 0, 1)); [b.box((q * .31, -.31, 1.05), (.55, .02, 1.7), WP, .01) for q in (-1, 1)]; b.box((0, 0, 2.05), (1.45, .7, .1), WD, .03); [b.sphere((q * .05, -.34, 1.0), .022, BR, 6, 4) for q in (-1, 1)]
    elif i == 10: b.box((0, 0, .008), (2.4, 1.6, .016), 'Fabric_Red', .004); b.box((0, 0, .017), (2.05, 1.25, .006), 'Fabric_Ochre'); b.box((0, 0, .021), (1.85, 1.05, .006), 'Fabric_Blue'); b.box((0, 0, .025), (.7, .7, .006), 'Fabric_Red')
    else:
        b.box((0, 0, .86), (2.2, .8, .1), WP, .02); [b.box((sx * .95, sy * .3, .4), (.12, .12, .8), WD, .012) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .25), (2.0, .7, .05), WP); b.box((0, .42, 1.35), (2.2, .04, .9), WP)
        [b.bar((-.9 + k * .28, .38, 1.2 + .1 * (k % 2)), (-.9 + k * .28, .38, 1.6), .03, .05, [IR, BR, WD][k % 3]) for k in range(7)]
        for k in range(4):
            with b.at(T(-.7 + k * .3, -.1 + .1 * (k % 2), .94)): b.gear(.07 + .03 * k, 10, .025, [BR, CU][k % 2])
        b.box((.75, 0, 1.0), (.2, .3, .16), IR, .02); b.cyl((.75, -.25, 1.0), (.75, .2, 1.0), .02, SL, 6)


@variants(FU, ['SM_Stove', 'SM_Fireplace', 'SM_CandleStand', 'SM_OilLamp', 'SM_CeilingLamp', 'SM_BottleSet', 'SM_PotSet', 'SM_BreadRack', 'SM_ClothRack', 'SM_WallClock', 'SM_Portrait', 'SM_Figurines', 'SM_FoldScreen', 'SM_PaperStack', 'SM_MapBoard', 'SM_BooksPile'])
def decor(b, i):
    r = b.rnd
    if i == 0: b.box((0, 0, .55), (.8, .6, .8), IR, .03); [b.box((sx * .33, sy * .23, .08), (.06, .06, .16), IR) for sx in (-1, 1) for sy in (-1, 1)]; b.box((0, 0, .97), (.9, .7, .05), IR, .01); b.box((0, -.31, .6), (.4, .03, .3), BR, .01); b.box((0, -.33, .6), (.3, .01, .06), 'Ember'); b.pipe([(.2, .15, .97), (.2, .15, 2.6), (.2, .6, 2.6)], .08, IR, n=10); b.cyl((-.15, -.05, 1.0), (-.15, -.05, 1.18), .13, CU, 12)
    elif i == 1:
        [b.box((q * .75, 0, .65), (.35, .5, 1.3), 'Rubble', .02) for q in (-1, 1)]; b.box((0, 0, 1.4), (1.95, .6, .22), 'Trim', .03); b.box((0, .05, 2.3), (1.5, .4, 1.7), 'Rubble', .02); b.box((0, .2, .65), (1.2, .06, 1.3), 'Soot'); b.box((0, -.05, .04), (1.9, .8, .08), 'Trim', .02); [b.cyl((-.3, .02 + .1 * k, .14 + .05 * k), (.3, .02 + .08 * k, .16), .06, 'Bark', 7) for k in range(3)]
        for k in range(5):
            with b.at(T(-.25 + k * .12, .06, .18)): b.lathe([(.05, 0), (.07, .08), (.03, .22), (0, .34 - .04 * abs(k - 2))], 6, 'Flame')
    elif i == 2: b.lathe([(.12, 0), (.03, .04), (.02, .9), (.06, .95), (.06, .98), (.045, .96), (0, .96)], 10, BR); b.cyl((0, 0, .97), (0, 0, 1.15), .025, 'Wax', 8); b.lathe([(.008, 1.15), (.018, 1.19), (0, 1.25)], 6, 'Flame')
    elif i == 3: b.lathe([(.07, 0), (.08, .05), (.03, .08), (.03, .1)], 10, BR); b.lathe([(.035, .1), (.055, .16), (.03, .28)], 10, 'Glass_Clear'); b.lathe([(.012, .1), (.02, .14), (0, .2)], 6, 'Flame')
    elif i == 4:
        b.cyl((0, 0, -.9), (0, 0, 0), .012, IR, 5); b.tube([(.45 * math.cos(a), .45 * math.sin(a), -.9) for a in np.linspace(0, 2 * PI, 19)[:-1]], .022, IR, 6, closed=True)
        for k in range(6): a = k * PI / 3; c, s = .45 * math.cos(a), .45 * math.sin(a); b.bar((0, 0, -.45), (c, s, -.9), .012, .012, IR); b.cyl((c, s, -.88), (c, s, -.76), .025, 'Wax', 7); b.sphere((c, s, -.72), .03, 'Flame', 6, 5, 1.6)
    elif i == 5: [bottle(b, r.uniform(-.25, .25), r.uniform(-.15, .15), 0, r.uniform(.14, .3), r.uniform(.03, .05)) for _ in range(9)]
    elif i == 6: [b.cyl((x, y, 0), (x, y, h), rr, m, 12) for x, y, h, rr, m in ((0, 0, .22, .16, CU), (.32, .05, .16, .12, 'Ceramic'), (-.28, .08, .26, .1, IR), (.1, -.26, .1, .13, 'Terracotta'))]
    elif i == 7:
        [b.box((q * .6, 0, .85), (.05, .45, 1.7), WP, .006) for q in (-1, 1)]
        for k in range(4):
            z = .3 + k * .42; b.box((0, 0, z), (1.2, .45, .03), WP)
            for m in range(5):
                with b.at(T(-.45 + m * .22, r.uniform(-.04, .04), z + .02), R(90 + r.uniform(-12, 12)), S(1.9, 1, .85)): b.sphere((0, 0, .06), .075, 'Bread', 9, 5)
    elif i == 8: [b.box((q * .8, 0, .9), (.06, .5, 1.8), WP, .008) for q in (-1, 1)]; [b.cyl((-.78, 0, .4 + k * .4), (.78, 0, .4 + k * .4), .14, ['Fabric_Red', 'Fabric_Blue', 'Fabric_Ochre', 'Fabric_Green'][k], 14) for k in range(4)]
    elif i == 9:
        clockface(b, .24); b.box((0, .06, -.35), (.4, .12, .75), WD, .02); b.box((0, -.005, -.42), (.24, .01, .4), 'Glass_Dark'); b.bar((0, -.012, -.25), (.03, -.012, -.52), .006, .012, BR); b.cyl((.03, -.03, -.54), (.03, -.005, -.54), .045, BR, 12)
    elif i == 10:                                          # original group portrait: four young men, period dress
        b.box((0, .02, 0), (1.3, .05, .95), 'SignGold', .02); b.box((0, -.01, 0), (1.14, .02, .8), 'Soil')
        for k, x in enumerate((-.38, -.13, .13, .38)): m = ['Fabric_Blue', 'Leather', 'Fabric_Green', 'Fabric_Red'][k]; b.box((x, -.025, -.24), (.22, .015, .32), m, .006); b.box((x, -.025, -.03), (.05, .012, .08), 'Bread'); [b.poly([(x + p[0], -.034, .07 + p[1]) for p in circle(.065, 12)], 'Bread')]; b.poly([(x + p[0], -.036, .105 + p[1] * .55) for p in circle(.075, 12)], ['Bark', 'Soot', 'WoodDark', 'Soil'][k]); b.box((x, -.035, -.12), (.05, .008, .06), 'Linen')
    elif i == 11: [(b.cyl((-.3 + k * .15, 0, 0), (-.3 + k * .15, 0, .02), .045, WD, 10), b.cyl((-.3 + k * .15, 0, .02), (-.3 + k * .15, 0, .13), .032, m, 8, r1=.022), b.sphere((-.3 + k * .15, 0, .155), .028, m, 8, 6), b.bar((-.3 + k * .15 - .045, 0, .09), (-.3 + k * .15 + .045, 0, .12), .012, .014, m)) for k, m in enumerate(['SignRed', 'Fish_Blue', 'SignGold', 'Petal_Red', 'Bottle_Green'])]
    elif i == 12:
        for k in range(3):
            with b.at(T(-.6 + k * .6, .0, 0), R(18 if k % 2 else -18)): b.box((0, 0, .9), (.62, .02, 1.7), 'Paper'); [b.box((q * .3, 0, .92), (.035, .04, 1.8), WD) for q in (-1, 1)]; [b.box((0, 0, z), (.6, .035, .03), WD) for z in np.linspace(.08, 1.75, 7)]
    elif i == 13:
        for k in range(14):
            with b.at(T(r.uniform(-.03, .03), r.uniform(-.03, .03), .008 * k), R(r.uniform(-14, 14))): b.box((0, 0, .004), (.22, .3, .007), 'Paper')
    elif i == 14: b.box((0, 0, 0), (1.8, .05, 1.2), WP, .01); b.box((0, -.03, 0), (1.6, .01, 1.0), 'Paper'); [b.bar((r.uniform(-.7, .7), -.037, r.uniform(-.4, .4)), (r.uniform(-.7, .7), -.037, r.uniform(-.4, .4)), .003, .012, r.choice(['Black', 'SignRed'])) for _ in range(12)]; b.box((0, -.038, .0), (1.5, .003, .03), 'Fish_Blue')
    else:
        for k in range(6):
            with b.at(T(0, 0, .05 * k), R(r.uniform(-25, 25))): b.box((0, 0, .025), (.22, .3, .046), r.choice(['WoodPainted_Red', 'WoodPainted_Blue', 'Leather', 'WoodPainted_Green']), .004); b.box((.004, 0, .025), (.218, .285, .036), 'Paper')


@variants(SO, ['SM_TreatmentChair', 'SM_StoneMortar', 'SM_CrystalMedDevice', 'SM_CrystalMedDevice_Clinic', 'SM_PocketWatch', 'SM_ScannerConsole', 'SM_LaundryCart', 'SM_RecordsCart', 'SM_MetalContainer', 'SM_TrainingDummy', 'SM_WeaponRack', 'SM_DebrisBottles', 'SM_DebrisWood', 'SM_PermitCounter'])
def story(b, i):
    r = b.rnd
    if i == 0:
        b.box((0, 0, .1), (.7, .9, .2), IR, .04); b.cyl((0, 0, .2), (0, 0, .5), .12, SL, 14); b.box((0, -.05, .58), (.62, .62, .14), 'Leather', .05)
        with b.at(T(0, .3, .62), R(-28, 'X')): b.box((0, 0, .45), (.6, .12, .9), 'Leather', .05); b.box((0, 0, 1.02), (.34, .12, .22), 'Leather', .05)
        with b.at(T(0, -.36, .55), R(30, 'X')): b.box((0, 0, -.28), (.5, .1, .55), 'Leather', .04)
        [b.box((q * .37, .0, .82), (.09, .55, .06), WD, .02) for q in (-1, 1)]; [b.bar((q * .37, .1, .6), (q * .37, .1, .8), .04, .05, BR) for q in (-1, 1)]; b.pipe([(.45, .4, .1), (.45, .4, 1.9), (.1, .1, 2.0)], .025, BR, n=7); b.sphere((.1, .1, 1.93), .08, 'Crystal', 6, 4); b.tube([(.45, .4, .4), (.7, .3, .5), (.6, -.1, .7)], .012, CU, 6)
    elif i == 1: b.lathe([(.32, 0), (.34, .1), (.24, .2), (.28, .4), (.42, .62), (.44, .7), (.36, .7), (.26, .46), (0, .38)], 18, 'Trim'); b.bar((.05, 0, .45), (.3, .1, 1.05), .09, .09, 'TrimDark', .03); b.box((0, 0, .03), (.8, .8, .06), 'TrimDark', .02)
    elif i in (2, 3):
        s = 1 if i == 2 else 1.7
        with b.at(S(s)): b.box((0, 0, .1), (.6, .42, .2), 'Steel', .03); b.lathe([(.14, .2), (.16, .26), (.13, .3)], 12, BR); b.lathe([(.07, .24), (.1, .4), (.05, .58), (0, .64)], 6, 'Crystal', smooth=False); b.lathe([(.14, .3), (.15, .5), (.1, .7), (0, .75)], 12, 'Glass_Clear'); [b.pipe([(q * .22, 0, .2), (q * .22, 0, .45), (q * .1, 0, .45)], .025, CU, n=7) for q in (-1, 1)]; valve(b, (-.2, -.21, .1), .05); b.box((.12, -.215, .1), (.18, .02, .1), BR, .006); b.tube([(.3, 0, .1), (.55, -.1, .06), (.7, .1, .03)], .014, 'Leather', 6)
    elif i == 4:
        with b.at(T(0, 0, .035), R(90, 'X'), R(0)): pass
        b.cyl((0, 0, 0), (0, 0, .016), .034, 'SignGold', 20); b.cyl((0, 0, .016), (0, 0, .018), .029, 'Paper', 20, smooth=False); b.bar((0, 0, .019), (.012, .014, .019), .002, .001, 'Black'); b.bar((0, 0, .019), (-.004, .024, .019), .0015, .001, 'Black'); b.cyl((0, .034, .008), (0, .046, .008), .005, 'SignGold', 8); b.tube([(.05 * math.cos(a) * .6 + .02, .075 + .04 * math.sin(a), .004) for a in np.linspace(-1.2, 4.5, 16)], .0022, 'SignGold', 5)
    elif i == 5:
        b.box((0, 0, .5), (1.8, .8, 1.0), 'IronPlate', .03)
        with b.at(T(0, -.12, 1.02), R(-24, 'X')): b.box((0, 0, .05), (1.75, .7, .1), SL, .02); [b.cyl((-.7 + k * .2, -.15, .1), (-.7 + k * .2, -.15, .13), .045, [BR, 'SignRed'][k % 2], 10) for k in range(8)]; [b.box((-.6 + k * .4, .15, .11), (.3, .2, .02), 'Glass_Dark' if k % 2 else 'CrystalAura', .004) for k in range(4)]
        b.box((0, .3, 1.7), (1.7, .2, 1.1), 'IronPlate', .03); [valve(b, (-.55 + k * .55, .19, 1.45), .1) for k in range(3)]
        for k in range(3):
            with b.at(T(-.55 + k * .55, .19, 1.95)): clockface(b, .16)
        for q in (-.7, .7):
            with b.at(T(q, .3, 2.25)): b.lathe([(.08, 0), (.11, .25), (.05, .45), (0, .55)], 6, 'Crystal', smooth=False)
    elif i == 6: b.box((0, 0, .75), (1.5, .85, .8), 'Straw', .03); [b.box((0, q * .43, .75), (1.5, .02, .8), WP) for q in (-1, 1)]; [wheel(b, (x, q * .4, .16), .16, .05, 6) for x in (-.55, .55) for q in (-1, 1)]; [b.box((r.uniform(-.4, .4), r.uniform(-.2, .2), 1.2 + r.uniform(0, .1)), (.6, .4, .18), r.choice(['Linen', 'Fabric', 'Fabric_Blue']), .07) for _ in range(6)]; b.sheet([(-.75, -.46, .9), (.75, -.46, .9), (.8, -.45, 1.3), (-.8, -.45, 1.3)], 'Linen')
    elif i == 7: b.box((0, 0, .3), (1.3, .7, .06), WP, .01); [wheel(b, (x, q * .33, .13), .13, .04, 6) for x in (-.5, .5) for q in (-1, 1)]; b.tube([(-.65, -.3, .3), (-.75, -.3, 1.1), (-.75, .3, 1.1), (-.65, .3, .3)], .02, IR, 6); [b.box((-.4 + k * .27, 0, .52), (.24, .6, .38), 'Leather' if k % 2 else 'WoodPainted_Blue', .01) for k in range(4)]; [b.box((-.4 + k * .27, .0, .73), (.18, .5, .06), 'Paper') for k in range(4)]
    elif i == 8: b.box((0, 0, .45), (1.2, .8, .9), 'IronPlate', .04); b.box((0, 0, .93), (1.28, .88, .08), IR, .03); [b.box((q * .45, -.42, .5), (.08, .05, .85), BR, .01) for q in (-1, 1)]; [b.tube([(q * .62, -.12, .6), (q * .72, -.12, .6), (q * .72, .12, .6), (q * .62, .12, .6)], .02, IR, 6) for q in (-1, 1)]
    elif i == 9: b.cyl((0, 0, 0), (0, 0, 1.1), .06, WD, 8); b.box((0, 0, .03), (.8, .8, .06), WD, .01); b.lathe([(.12, .75), (.22, .9), (.24, 1.3), (.12, 1.45)], 12, 'Fabric'); b.sphere((0, 0, 1.62), .15, 'Fabric', 10, 7); b.cyl((-.55, 0, 1.3), (.55, 0, 1.3), .045, WD, 7); [b.tube([(.235 * math.cos(a), .235 * math.sin(a), z) for a in np.linspace(0, 2 * PI, 13)[:-1]], .015, 'Rope', 4, closed=True) for z in (.95, 1.15)]
    elif i == 10: [b.box((q * .8, 0, .8), (.08, .3, 1.6), WD, .01) for q in (-1, 1)]; [b.box((0, 0, z), (1.6, .1, .08), WD, .01) for z in (.4, 1.3)]; [b.cyl((-.6 + k * .24, -.08, .1), (-.6 + k * .24, .02, 1.75), .02, WP, 7) for k in range(6)]
    elif i == 11:
        for _ in range(40): a = r.uniform(0, 6.3); q = r.uniform(0, .8); s = r.uniform(.02, .07); x, y = q * math.cos(a), q * math.sin(a); t = r.uniform(0, 6.3); b.sheet([(x, y, .008), (x + s * math.cos(t), y + s * math.sin(t), .008), (x + s * math.cos(t + 1), y + s * math.sin(t + 1), .015)], r.choice(['Bottle_Green', 'Bottle_Amber', 'Bottle_Blue']), .004)
        for _ in range(3):
            with b.at(T(r.uniform(-.5, .5), r.uniform(-.5, .5), .05), R(r.uniform(0, 360)), R(90, 'X')): bottle(b, 0, 0, 0)
    elif i == 12:
        for _ in range(16):
            with b.at(T(r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(.03, .18)), R(r.uniform(0, 180)), R(r.uniform(-22, 22), 'Y')): b.box((0, 0, 0), (r.uniform(.3, 1.2), r.uniform(.06, .2), .035), r.choice([WP, WD]), .004)
        [b.box((r.uniform(-.8, .8), r.uniform(-.8, .8), .05), (.16, .12, .1), 'Plaster', .015) for _ in range(12)]
    else:
        b.box((0, 0, .55), (3.6, .6, 1.1), WD, .015, grain=(0, 0, 1)); b.box((0, 0, 1.13), (3.75, .75, .06), WP, .015); [b.box((-1.35 + k * .9, -.31, .55), (.75, .02, .85), WP, .01) for k in range(4)]; [b.box((-1.8 + k * 1.2, 0, 1.85), (.08, .08, 1.4), WD, .01) for k in range(4)]; b.box((0, 0, 2.55), (3.75, .15, .15), WD, .015); [b.cyl((-1.75 + k * .125, 0, 1.45), (-1.75 + k * .125, 0, 2.5), .009, BR, 5) for k in range(29)]
