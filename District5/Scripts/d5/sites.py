# Third part of 04_layout.py: market, story sites, furnished interiors, decals, sky and story anchors.
def fur(b, L, col='Interiors', z0=.16, **k):
    for m, x, y, *r in L: b.add(m, x, y, z0 + (r[1] if len(r) > 1 else 0), r[0] if r else 0, col, **{**k, **(r[2] if len(r) > 2 else {})})


def door(b, kind, dbl=False):
    x, y, z = b.k['door']; b.add('Door_' + kind, x - (.62 if not dbl else .9), y + .22, .16, U(74, 88), 'Interiors')
    if dbl: b.add('Door_' + kind, x + .9, y + .22, .16, U(92, 104), 'Interiors')


# ------------------------------------------------------------------ central market beside the canal
at('Fountain', -33, 31, 0, 0, 'Market')
kinds = ['Fruit', 'Bread', 'Fish', 'Cloth', 'Pottery', 'Herbs', 'Lamps', 'Scrap']
spots = [(-51 + 4.4 * i, 21.0, 180) for i in range(8)] + [(-51 + 4.4 * i, 40.6, 0) for i in range(8)] + [(-1.6, 24 + 4.6 * i, 90) for i in range(3)] + [(10.4, 24 + 4.6 * i, -90) for i in range(3)]
for i, (u, v, r) in enumerate(spots):
    if abs(u + 33) < 1.6: continue
    at('Stall_' + kinds[(i * 3 + i // 8) % 8], u, v, 0, r, 'Market', hide='Market stalls')
    if i % 2: at(pick(['Crate_A', 'Barrel_A', 'Basket_Fruit', 'Sacks', 'Crate_C']), u + 1.9 * cosd(r), v + 1.9 * sind(r), 0, U(0, 90), 'Market')
for u, v, t in ((-52.4, 31, 'Tree_Rust'), (-43, 31.4, 'Tree_Green'), (-22, 31, 'Tree_Plum'), (4.4, 40, 'Tree_Green'), (4.6, 20.5, 'Tree_Rust')): at(t, u, v, 0, U(0, 360), 'Trees'); [at('Bench_A', u + 1.5 * cosd(q), v + 1.5 * sind(q), 0, q + 90, 'Market') for q in (0, 180)]
for i in range(8): q = i * 45 + 22; at(['Bench_A', 'Planter_A'][i % 2], -33 + 7.0 * cosd(q), 31 + 7.0 * sind(q), 0, q + 90, 'Market')
for u, v in ((-53.5, 17), (-42, 26), (-24, 26), (-42, 36), (-24, 36), (-16.4, 17), (-3.6, 17), (13.5, 17), (13.6, 44), (-16.6, 44), (-3.4, 44), (4.6, 31)): at('Lamp_A', u, v, 0, 0, 'Lamps')
at('Kiosk_Abandoned', 12.0, 41.5, 0, -90, 'Market', hide='Abandoned kiosks'); at('NoticeBoard', -18, 24.4, 0, 30, 'Market'); at('Cart_Hand', -19.5, 38.6, 0, 200, 'Vehicles', hide='Empty wagons'); at('Wagon_Open', 6.5, 34.5, 0, 82, 'Vehicles', hide='Empty wagons'); at('StreetCleaner', -14.6, 28.6, 0, 80, 'Vehicles'); at('Machine_Pump', -40.5, 34.6, 0, 45, 'Machinery')
at('SteamCarriage', -13.0, 46.0, 0, 95, 'Vehicles', tag='hero'); at('Cart_Hand', -16.4, 41.0, .0, 70, 'Vehicles')
for a, v, r, m in ((-130, 92, 90, 'Wagon_Open'), (-130, -70, -90, 'SteamCarriage'), (110, 70, 90, 'Wagon_Open'), (110, -60, -90, 'Cart_Hand'), (-10, -90, -90, 'Wagon_Open'), (-10, 126, 90, 'SteamCarriage'), (-10, -172, 90, 'Cart_Hand'), (110, 168, -90, 'SteamCarriage'), (-130, -180, 90, 'StreetCleaner'), (-10, 200, 90, 'Cart_Hand')): at(m, a + (1.2 if r > 0 else -1.2), v, 0, r, 'Vehicles', hide='Empty wagons' if 'agon' in m or 'Cart' in m else None)

# ------------------------------------------------------------------ shops and homes
GOODS = dict(Herbs=('Shelf_Herbs', 'BottleSet', 'StoneMortar', 'Planter_B'), Bread=('BreadRack', 'Basket_Bread', 'Basket_Fruit', 'Sacks'), Lamps=('Shelf_Goods', 'OilLamp', 'CandleStand', 'Crate_C'), Cloth=('ClothRack', 'Basket_Fruit', 'ClothRack', 'Crate_B'), Pots=('Shelf_Pots', 'PotSet', 'PotSet', 'Crate_A'), Goods=('Shelf_Goods', 'BottleSet', 'Barrel_A', 'Sacks'), Books=('Shelf_Books', 'BooksPile', 'PaperStack', 'BooksPile'), Gears=('Shelf_Goods', 'BottleSet', 'Workbench', 'Crate_C'))
for n, b in enumerate(shopsB):
    hx, hy = b.W / 2 - .27, b.D / 2 - .27; sh, tp, ex, cr = GOODS[b.tag['goods']]; door(b, 'GlazedShop'); cz = b.i.get('gf', 4.0) - .5; cx = U(-.6, .6); L = [('Counter', cx, 2.3, 0), ('CandleStand', cx + 1.7, 2.6, 0), ('CeilingLamp', -hx / 2, 0, 0, cz), ('CeilingLamp', hx / 2, 0, 0, cz), ('Rug', 0, -1.6, 90), ('WallClock', cx, hy - .03, 0, 2.5), (tp, cx - .7, 2.3, 20, 1.03), ('OilLamp', cx + .9, 2.3, 0, 1.03), ('Stool', cx + .4, 3.5, 0)]
    x = -hx + 1.05
    while x < hx - .9: L.append((sh if int(x) % 2 or sh != 'BreadRack' else 'Shelf_Goods', x, hy - .28, 0)); x += 2.0
    for s in (-1, 1): L += [(sh if j else 'Shelf_Goods', s * (hx - .3), -.9 + j * 2.0, -90 * s) for j in range(2)]
    L += [('Table', -hx / 2, -2.4, 90), (tp, -hx / 2, -2.4, 0, .78), (ex if ex in ('ClothRack', 'StoneMortar', 'Barrel_A', 'CandleStand') else 'Table_Round', hx / 2 + .2, -2.6, 0), (cr, hx - .9, -hy + 1.4, 0), ('Crate_A', -hx + .8, -hy + 1.2, 12), ('Basket_Fruit', -hx + 1.7, -hy + 1.1, 0)] + ([(ex, hx / 2 + .2, -2.6, 0, .78)] if ex not in ('ClothRack', 'StoneMortar', 'Barrel_A', 'CandleStand', 'Workbench') else [])
    L += [('Table_Round', -.2, -.2, 0), (tp, -.2, -.2, 0, .78), ('Barrel_A', hx - .7, -.2 - 3.0, 0), ('CandleStand', -hx + .5, .5 - 2.2, 0), ('Rug', cx, 3.6, 0), ('CeilingLamp', 0, 3.4, 0, cz), ('BooksPile', cx + 1.0, 2.3, 30, .55)] + ([('Shelf_Pots' if n % 2 else 'Shelf_Goods', -hx * .15 - 2.2, .4, 90), ('Shelf_Goods', -hx * .15 - 1.75, .4, -90)] if b.W >= 13 else [])
    if b.tag['sign'] in ('TeaAndSpice', 'TinkerAndSpring'): L.append(('Figurines', cx + .2, 2.35, 0, 1.03))
    fur(b, L)
for n, b in enumerate(homesB):
    hx, hy = b.W / 2 - .27, b.D / 2 - .27; door(b, pick(['Panel', 'Plank', 'Arched'])); m = -1 if n % 2 else 1; cz = b.i.get('gf', 4.0) - .5
    L = [('Bed', m * (hx - .9), hy - 1.25, 0), ('Cot', m * (hx - 2.5), hy - 1.25, 0), ('Wardrobe', m * (hx - 4.0), hy - .4, 0), ('Fireplace' if n % 3 == 0 else 'Stove', -m * (hx - .55), 1.6, 90 * m), ('Shelf_Pots', -m * (hx - .3), -.4, 90 * m), ('Cabinet', -m * (hx - .4), 3.7, 90 * m), ('Table', -m * .5, -.5, 0), ('Chair', -m * .5 - .5, -1.3, 180), ('Chair', -m * .5 + .5, .35, 0), ('PotSet', -m * .5, -.5, 0, .78), ('Rug', m * 1.2, 2.4, 90), ('FoldScreen', m * (hx - 2.0), 2.9, 0), ('CeilingLamp', 0, -.5, 0, cz), ('CandleStand', m * (hx - .4), 2.4, 0), ('ToyHorse', m * 1.6, .9, 40), ('Bucket', -m * (hx - .5), -2.2, 0), ('Shelf_Books' if n % 2 else 'Workbench', m * (hx - .4), -1.6, -90 * m), ('WallClock', 0, hy - .03, 0, 2.4), ('BooksPile', m * (hx - .5), -3.6, 0), ('Basket_Fruit', -m * (hx - .5), -3.4, 0)]
    if n == 4: L.append(('Portrait', 1.4, hy - .04, 0, 1.9))
    fur(b, L); b.add('Decal_HeightMarks', b.k['door'][0] + 1.1, -b.D / 2 + .275, .16, 180, 'Decals', rx=90)
for i, (e, q) in enumerate(RHOUSE):
    r = e['rot'][2]; o = lambda m, x, y, z=.05, rz=0: put(m, e['loc'][0] + cosd(r) * x - sind(r) * y, e['loc'][1] + sind(r) * x + cosd(r) * y, e['loc'][2] + z, r + rz, 'Interiors')
    o('Cot', 1.6, .75); o('Stool', .2, .2); o('Shelf_Goods', -1.0, 1.55); o('CandleStand', .7, 1.5); o('BooksPile', 1.5, -1.0); o('Rug', -.3, -.2, .06); o('Door_Plank', -1.4, -1.75, .05, 80); anc(f'ROOFHOUSE_{i + 1}', 'Accessible rooftop house', *e['loc'])
for i, b in enumerate(shopsB): anc_b(b, f'SHOP_{i + 1:02d}', b.tag['sign'], 0, 0)
for i, b in enumerate(homesB): anc_b(b, f'HOME_{i + 1:02d}', 'Enterable home', 0, 0)

# ------------------------------------------------------------------ opening: roof race, big gap, construction street
con, med = S['ConstructionHouse'], S['Story_MedicalShop']
for x in (-4.6, -1.2, 2.2, 5.6): con.add('Scaffold_Bay', x, -7.3, 0, 0, 'StreetProps', hide='Scaffolding'); con.add('Scaffold_Bay', x, -7.3, 6.15, 0, 'StreetProps', hide='Scaffolding')
fur(con, [('Machine_Crane', 6.4, 9.0, 90), ('BrickPile', -5.2, -8.6, 0), ('TimberPile', -2.0, -8.7, 0), ('Barricade', 3.4, -9.1, 0), ('Machine_Lift', 7.7, 0, 0)], 'StreetProps', 0, story='S03')
for u in (-181, -168, -141): at('Barricade', u, 45.4, 0, 80, 'StreetProps', story='S03')
at('Cart_Hand', -154, 44.6, 0, 10, 'Vehicles', story='S03'); at('LocalCheckpoint', -130, 20.6, 0, 0, 'Gate', story='S05'); at('GuardBooth', -122.6, 17, 0, 180, 'Gate', story='S05'); at('Barricade', -127, 17.6, 0, 10, 'Gate'); at('Barricade', -133, 24, 0, -10, 'Gate'); at('RecordsCart', -124, 25.6, 0, 60, 'Gate', story='S05'); at('Crate_B', -136.6, 17.5, 0, 0)
rz0 = 13.0; f1 = 36.0
for i, (n, u, note) in enumerate((('Roof race start', -80, 'Run west along the row 1 roofs'), ('Large gap take-off (east side)', -127.2, '9 m avenue: needs powers. Detour: arch bridge one block north, stairs, or street'), ('L landing and loose tile', -133.0, 'Loose tile prop at the roof edge'), ('E landing point', -136.5, ''), ('Descent alley', -152.5, 'Back alley north of the shop row'))): anc_uv(f'S0{1 if i < 2 else 2}', n, u, f1 if i < 4 else 61.7, rz0 if i < 4 else 0, 180)
for n, u, r in (('Lively street spawn', -176, 0), ('Guard confrontation', -156, 180), ('Arrest staging', -150, 0)): anc_uv('S03', n, u, 45, 0, r)
door(med, 'GlazedShop'); hx, hy = 6.23, 6.23
fur(med, [('Counter', -.4, 2.2, 0), ('BottleSet', -1.1, 2.2, 0, 1.03), ('OilLamp', .5, 2.2, 0, 1.03), ('StoneMortar', 2.0, 3.4, 0), ('Shelf_Herbs', -5.2, hy - .28, 0), ('Shelf_Herbs', -3.2, hy - .28, 0), ('Shelf_Goods', -1.2, hy - .28, 0), ('Shelf_Herbs', .8, hy - .28, 0), ('Cabinet', 2.6, hy - .4, 0), ('Shelf_Herbs', -hx + .3, 1.4, 90), ('Shelf_Pots', -hx + .3, -.6, 90), ('Shelf_Books', hx - .3, 1.4, -90), ('Shelf_Herbs', hx - .3, -.6, -90), ('Table', -2.8, -2.4, 90), ('PotSet', -2.8, -2.4, 0, .78), ('Bench_B', 3.4, -4.2, 180), ('Planter_B', 5.2, -5.2, 0), ('Planter_B', -5.2, -5.2, 0), ('Rug', 0, -1.8, 90), ('CeilingLamp', -2.6, 0, 0, 3.5), ('CeilingLamp', 2.6, 0, 0, 3.5), ('WallClock', 4.4, hy - .03, 0, 2.4), ('Stool', .2, 3.4, 0)], story='S04')
med.add('Sign_Apothecary' if False else 'HangSign_Bottle', 5.7, -6.55, 5.4, 0, 'Signs'); anc_b(med, 'S04', 'Medical-supply counter', 0, 1.2, .16, 180); anc_uv('S05', 'Local checkpoint', -130, 18, 0, 0); anc_uv('S05', 'Rooftop bypass', -140, 36, 13); anc_uv('S05', 'Cart assistance', -112, 10, .1); anc_uv('S05', 'Merchant encounter', -104, 11, .1); at('Wagon_Open', -108, 9.0, .0, 176, 'Vehicles', story='S05')

# ------------------------------------------------------------------ clinic: ground floor, basement, before and after
c = clinic; door(c, 'Double', True); I, D_ = 'STATE_Clinic_Intact', 'STATE_Clinic_Devastated'; c.add('Sign_Clinic', c.k['door'][0], -8.05, 3.65, 0, 'Signs')
fur(c, [('CeilingLamp', x, y, 0, 3.75) for x in (-7, -1, 5) for y in (-3, 3)] + [('Fireplace', -10.2, -3.6, 90), ('Shelf_Books', 10.4, -5.4, -90), ('WallClock', 1.7, 7.66, 0, 2.5), ('Cabinet', -9.2, 7.3, 0)], story='S06')
fur(c, [('TreatmentChair', -4.2, 1.2, 20), ('CrystalMedDevice', -2.7, 1.9, 0), ('FoldScreen', -5.0, 3.4, 0), ('FoldScreen', -2.2, 3.5, 0), ('Shelf_Herbs', -6.4, 7.4, 0), ('Shelf_Herbs', -4.4, 7.4, 0), ('Shelf_Goods', -2.4, 7.4, 0), ('Cot', -9.6, 5.2, 0), ('Cot', -9.6, 2.4, 0), ('Cot', -7.8, 5.2, 0), ('CandleStand', -8.8, 6.6, 0), ('Desk', 4.0, 6.6, 180), ('Chair', 4.0, 7.2, 0), ('PaperStack', 3.7, 6.6, 0, .8), ('Table', 6.4, -4.2, 0), ('Chair', 5.9, -5.0, 180), ('Chair', 6.9, -5.0, 180), ('Chair', 6.0, -3.3, 0), ('Chair', 6.9, -3.3, 0), ('PotSet', 6.4, -4.2, 0, .78), ('Stove', 10.2, -2.2, -90), ('Shelf_Pots', 10.45, -.2, -90), ('Bench_B', -3.4, -7.2, 180), ('Bench_B', -6.0, -7.2, 180), ('Rug', 6.4, -4.2, 0), ('Rug', -4.2, 1.0, 90), ('BottleSet', -2.6, -1.6, 0, .78), ('Table', -2.6, -1.6, 0), ('Shelf_Books', 6.9, 4.6, -90), ('ToyHorse', 3.2, -2.6, 30), ('Basket_Fruit', 9.7, -4.6, 0), ('StoneMortar', -8.4, -.4, 0), ('Cot', 1.6, 3.6, 90), ('FoldScreen', 1.4, 5.0, 0), ('FoldScreen', .2, 2.4, 90), ('Cot', 1.6, 6.6, 90), ('Shelf_Goods', -.4, 7.4, 0), ('Crate_A', -10.0, -6.6, 0), ('Crate_B', -8.8, -7.0, 0), ('Barrel_Water', -10.1, -5.5, 0), ('Table_Round', -7.4, -4.6, 0), ('Chair', -8.2, -4.6, 90), ('Chair', -6.6, -4.6, -90), ('BooksPile', -7.4, -4.6, 0, .76), ('Rug', -7.4, -4.6, 0), ('Planter_B', 3.6, -7.0, 180), ('Planter_B', -1.0, -7.0, 180), ('Workbench', 6.4, 7.2, 0), ('BottleSet', 6.4, 7.0, 0, .92), ('Basket_Bread', 6.9, -4.1, 0, .78), ('Wardrobe', 9.8, 1.0, -90)], I, story='S06')
bz = -3.9
fur(c, [('Workbench', -5.0, 7.0, 0), ('StoneMortar', -2.6, 6.2, 0), ('Bed', -8.6, -5.6, 0), ('Bed', -6.6, -5.6, 0), ('Cot', -4.6, -5.6, 0), ('Table', 1.0, -2.0, 0), ('Chair', .5, -2.8, 180), ('Chair', 1.5, -1.2, 0), ('BottleSet', 1.0, -2.0, 0, .78), ('Shelf_Herbs', 0, 7.2, 0), ('Shelf_Goods', 2.0, 7.2, 0), ('Shelf_Books', -9.1, 1.0, 90), ('Shelf_Goods', -9.1, 3.0, 90), ('CrystalMedDevice_Clinic', 5.4, 6.0, 0), ('Machine_CrystalCore', 4.4, -4.8, 0), ('Crate_A', 7.0, -5.8, 0), ('Crate_B', 8.2, -5.6, 90), ('Barrel_Water', 8.8, -4.4, 0), ('Rug', 1.0, -2.0, 0), ('CandleStand', -3.4, 6.6, 0), ('OilLamp', -4.6, 7.0, 0, .92), ('Stove', -1.6, -6.2, 180), ('FoldScreen', -3.6, -3.6, 0), ('CeilingLamp', -4, 2, 0, 3.4), ('CeilingLamp', 3, 2, 0, 3.4), ('CeilingLamp', -4, -4, 0, 3.4), ('Laundry_C', -7.5, 5.0, 0), ('Basket_Bread', 1.4, -2.0, 0, .78)], z0=bz, story='S09')
fur(c, [('DebrisWood', -3.6, 1.6, 30), ('DebrisWood', 5.6, -3.8, 100), ('DebrisBottles', -5.6, 6.0, 0), ('DebrisBottles', -2.8, 6.2, 60), ('DebrisBottles', -2.0, -1.0, 140), ('RubblePile', -8.6, 4.6, 0), ('RubblePile', 2.6, 7.0, 40), ('Decal_Soot', -6.0, 2.0, 0, .02), ('Decal_Soot', 5.8, -3.2, 60, .02), ('Decal_CrystalResidue', -4.2, 1.0, 20, .025), ('Decal_CrystalResidue', -1.0, -3.6, 80, .025), ('Decal_Scratches', 1.0, -5.0, 0, .02)], D_, story='S14')
for m, x, y, z, rx, ry, r in (('TreatmentChair', -4.4, 1.0, .75, 0, 78, 35), ('Table', 6.4, -4.4, .8, 0, 128, 15), ('Chair', 5.0, -5.4, .25, 88, 0, 40), ('Chair', 7.6, -2.6, .25, -90, 0, 130), ('Shelf_Herbs', -5.4, 6.3, .3, 68, 0, 0), ('Shelf_Goods', -2.2, 6.9, .16, 14, 0, 6), ('Cot', -8.8, 3.0, .75, 0, 96, 20), ('Desk', 4.0, 6.2, .9, 180, 0, 12), ('FoldScreen', -5.2, 3.8, .25, 86, 0, 25), ('Shelf_Books', 9.7, -.4, .3, -66, 0, 88)): c.add(m, x, y, z, r, D_, rx=rx, ry=ry, story='S14')
for x, y, r in ((-6, -10.4, 6), (3, -10.6, -4)): c.add('Decal_WagonTracks', x, y, .02, r, D_, story='S17')
c.add('Decal_CrystalResidue', 3.6, -9.0, .14, 0, D_, story='S17'); c.add('Decal_CrystalResidue', 13.6, -8.9, .14, 40, D_, story='S17', note='residue clue at the neighbour'); c.add('DebrisBottles', .4, -9.4, .12, 0, D_, story='S14')
for u, v, m in ((-228, 38, 'Tree_Plum'), (-214, 41, 'Tree_Green'), (-200, 38, 'Tree_Rust')): at(m, u, v, 0, U(0, 360), 'Trees')
for u, v, m, r in ((-222, 36, 'Laundry_B', 0), (-206.5, 40.5, 'WaterPump', 0), (-231, 41.8, 'Outhouse', 0), (-210, 36.5, 'Bench_A', 0), (-224, 41, 'Shrub', 0), (-196.5, 42, 'Shrub', 0), (-218, 34.4, 'Barrel_Water', 0), (-203.5, 34, 'CrateStack', 90)): at(m, u, v, 0, r, 'StreetProps', hide={'Laundry_B': 'Hanging fabrics', 'Outhouse': 'Outhouses'}.get(m))
for i_, n, x, y, z in (('S06', 'Treatment area', -4.2, 0, .2), ('S07', 'Family table', 6.4, -2.4, .2), ('S08', 'Large open stone roof', 3, -2, 11.25), ('S09', 'Concealed basement stair', 8.5, 1.4, .2), ('S09', 'Basement workshop', -3, 4.6, bz), ('S14', 'Clinic stairway', 8.5, 6.6, .2), ('S15', 'Basement concealment', -7.5, 2, bz), ('S16', 'Devastated treatment room', -3, -1.4, .2), ('S17', 'Transport wheel-track clue', -2, -10.5, .05), ('S18', 'Farewell and aftermath camera', 2, -5.6, .2), ('S25', 'Ruined clinic return, boy hiding', -8, -4, bz)): anc_b(c, i_, n, x, y, z)

# ------------------------------------------------------------------ checkpoint courtyard: fight and boss arena
_put, _anc, EX = put, anc, 25.0                                            # this end of the map was drawn with the gate at x = 225
def put(m, x, *a, **k): return _put(m, x + EX, *a, **k)
def anc(i, n, x, *a, **k): return _anc(i, n, x + EX, *a, **k)
for x0, y0, x1, y1 in ((189.5, 19.5, 189.5, 66), (189.5, 66.5, 225, 66.5), (189.5, 19.5, 225, 19.5)):
    n = max(1, round(math.hypot(x1 - x0, y1 - y0) / 10)); r = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for j in range(n):
        gate = (x0 == x1 and j == 2) or (y0 == 19.5 == y1 and j == 1); t = (j + .5) / n; put('CourtyardGate' if gate else 'CourtyardWall_10m', x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, height(y0 + (y1 - y0) * t), r + (180 if r > 45 or y0 < 30 else 0), 'Walls', s=(math.hypot(x1 - x0, y1 - y0) / n / 10, 1, 1), story='S12')
for i, (x, y, m, r) in enumerate(((197, 28, 'CrateStack', 0), (214, 30, 'CrateStack', 90), (199, 44, 'BarrelStack', 30), (217, 46, 'Machine_Generator', -90), (206, 60, 'CrateStack', 45), (194, 61, 'MetalContainer', 0), (218, 60, 'Wagon_Open', 90), (208, 25, 'Barricade', 20), (202, 52, 'Barricade', 80), (213, 53, 'Barricade', -20), (193, 36, 'Machine_Boiler', 90), (221, 38, 'Machine_CrystalCore', 0), (196, 53, 'TrainingDummy', 40), (221.5, 25, 'WeaponRack', -90))): put(m, x, y, height(y), r, 'StreetProps', story='S13', hide='Crates' if 'Crate' in m else None)
for x, y in ((191.6, 22), (191.6, 64), (222.6, 22.5), (222.6, 64), (206.5, 21.5), (206.5, 64.5)): put('Lamp_B', x, y, height(y), 0, 'Lamps')
anc('S12', 'Escape route A: north stair', EAST - EX - 3, 32.5, 0, 180); anc('S12', 'Escape route B: south stair and gate plaza', EAST - EX - 3, -42.5, 0, 180); anc('S13', 'Courtyard fight, boss arena centre', 206, 42, height(42)); anc('S13', 'Boss camera clearance', 206, 42, 12)

put('ArenaInlay', 206, 43, height(43) + .01, 0, 'Story', story='S13')
for x, y, m, r in ((198, 33, 'StonePier_A', 0), (214, 33.5, 'StonePier_Broken', 20), (197.5, 53, 'StonePier_Broken', 70), (214.5, 53, 'StonePier_A', 0), (206, 29.5, 'StonePier_Broken', 45), (206, 57, 'StonePier_A', 0), (194.5, 43, 'StoneWallLow', 90), (218.2, 43, 'StoneWallLow', 90), (201, 24.6, 'StoneWallLow', 0), (212, 61.6, 'StoneWallLow', 0)): put(m, x, y, height(y), r, 'Story', story='S13')
for x, y, m, r in ((192.6, 27.5, 'CrateStack', 0), (192.4, 31, 'Barrel_Water', 0), (192.4, 32, 'Barrel_A', 0), (192.6, 57, 'CargoStack', 90), (220.6, 28.5, 'CargoStack', 90), (221.6, 55, 'CrateStack', 0), (209, 64.4, 'Bench_A', 0), (203, 64.4, 'Bench_A', 0), (221.8, 47.6, 'WeaponRack', -90), (196, 22.4, 'TrainingDummy', 180), (199, 22.4, 'TrainingDummy', 160), (217, 22.6, 'NoticeBoard', 180), (192.2, 39, 'WaterPump', 90)): put(m, x, y, height(y), r, 'StreetProps', story='S13', hide='Crates' if 'C' == m[0] else None)

# ------------------------------------------------------------------ gate plaza and loading yard
for x, y, m, r in ((214, -139.4, 'LoadingDock', 180), (221.4, -96, 'LoadingDock', -90), (171.4, -118, 'LoadingDock', 90), (204, -122, 'CargoStack', 20), (186, -103, 'CargoStack', 0), (183, -98, 'CargoStack', 90), (208, -88, 'CargoStack', 0), (212.5, -88.6, 'CargoStack', 90), (178, -108, 'CargoStack', 10), (200, -136, 'CargoStack', 0), (192, -126, 'Wagon_Open', 30), (204, -112, 'BarrelStack', 60), (188, -112, 'BarrelStack', 0), (184, -86, 'Kiosk_Abandoned', 180), (214, -106, 'Crate_A', 10), (213, -105, 'Crate_B', 40), (180, -118, 'Sacks', 0), (181.4, -118.4, 'Sacks', 90), (206, -99, 'Barrel_A', 0), (206.8, -99.3, 'Barrel_A', 0), (199, -129, 'WheelBroken', 0), (175, -87, 'Bench_B', 0), (195, -90, 'Outhouse', 180) if False else (195, -90, 'Barrel_Water', 0)): put(m, x, y, height(y), r, 'StreetProps', story='S27', hide='Crates' if m[0] == 'C' else None)
for x, y, m, r in ((198.5, -46, 'CargoStack', 0), (195.4, -56, 'Planter_A', 0), (212, -62, 'Bench_A', 0), (204, -62, 'Bench_A', 0), (217.6, -41, 'CargoStack', 90), (208, -70, 'Planter_C', 0), (199, -68, 'Tree_Plum', 0), (216, -73, 'Shrub', 0), (190.5, -26, 'Planter_A', 90), (220, -28.4, 'Machine_CrystalCore', 0), (209, -47, 'Wagon_Open', 88), (209, -34, 'Cart_Hand', 100)): put(m, x, y, height(y), r, 'StreetProps', story='S19')

for i, x in enumerate((194, 200, 206, 212)): put('Barricade', x, -20.5, 0, 90, 'Gate', story='S19'); put('Bollard', x + 3, -18.6, 0, 0, 'Gate')
for m, x, y, r in (('PermitCounter', 212, -27, 180), ('PermitCounter', 206, -27, 180), ('NoticeBoard', 199, -24, 180), ('NoticeBoard', 216.6, 20 - 3.4, 0), ('GuardBooth', 216, -24, 180), ('Bench_A', 194, -30, 90), ('Bench_A', 194, -34, 90), ('Wagon_Open', 203, -36, 200), ('SteamCarriage', 212, -50, 90), ('CrateStack', 220, -58, 0), ('Machine_ValveStation', 222, -34, -90), ('Kiosk_Abandoned', 193, -62, 90), ('Tree_Rust', 194.5, -48, 0), ('Tree_Green', 208, -66, 0), ('Bench_B', 208, -63.6, 0), ('WaterPump', 219, -66, 0)): put(m, x, y, height(y), r, 'Gate' if 'Per' in m or 'Guard' in m else 'StreetProps', story='S19')
for x, y in ((191, -18), (191, -40), (191, -58), (208, -40), (221, -20), (221, -48), (221, -68), (206, -74)): put('Lamp_A', x, y, height(y), 0, 'Lamps')
put('Fountain', 205, -55, 0, 0, 'StreetProps') if False else None
for i, (m, x, y, r) in enumerate((('Wagon_Smuggler', 196, -104, 82), ('Wagon_Open', 212, -96, 60), ('Wagon_Open', 180, -92, 10), ('Cart_Hand', 187, -120, 200), ('Machine_Crane', 176, -122, 0), ('Machine_Lift', 171, -108, 0), ('CrateStack', 172, -96, 0), ('CrateStack', 174.5, -96.4, 90), ('CrateStack', 216, -118, 0), ('BarrelStack', 216, -122, 0), ('BarrelStack', 205, -132, 90), ('CrateStack', 190, -134, 0), ('TimberPile', 180, -132, 0), ('TimberPile', 180, -134, 0), ('GuardBooth', 219, -84, -90), ('NoticeBoard', 200, -83, 180), ('Sacks', 198.6, -109, 0), ('Crate_A', 194, -109.4, 10), ('Crate_B', 199.2, -101, 80), ('Machine_Boiler', 221, -104, -90), ('Machine_PressureEngine', 221, -112, -90), ('StreetCleaner', 208, -110, 140), ('Machine_Condenser', 220.6, -132, -90))): put(m, x, y, height(y), r, 'Vehicles' if 'agon' in m or 'Cart' in m else 'StreetProps', story='S27', hide='Empty wagons' if 'agon' in m else 'Crates' if 'Crate' in m else None)
for x, y in ((170, -84), (190, -84), (221, -90), (221, -125), (172, -140), (195, -141), (217, -141)): put('Lamp_F', x, y, height(y), 0, 'Lamps')
anc('S19', 'Permit check', 209, -24, 0); anc('S19', 'Commercial wagon route', 214, -11.9, 0, 0); anc('S19', 'Reconnaissance viewpoint', 180, -36, 13); anc('S27', 'Covered wagon loading', 196, -101, .8, 82); anc('S27', 'Smuggler farewell', 192, -106, .8); anc('S27', 'Scanner inspection and fade-out', 224, -11.9, 0); anc('CAM', 'Wagon loading and scanner crossing', 186, -78, 7, 40)
put, anc = _put, _anc

for k in range(12): at('Decal_Mud', 221 + 17.4 * math.cos(k * .524 + .2), -112 + 21.6 * math.sin(k * .524 + .2), .016, k * 47, 'Decals')      # mud trodden out over the cobbles
for u, v, r in ((214, -106, 78), (224, -118, 96), (229, -104, 60)): at('Decal_WagonTracks', u, v, .06, r, 'Decals')
# ------------------------------------------------------------------ quest hub interiors
co = S['Story_LastCoin']; door(co, 'GlazedShop'); co.add('Sign_TheLastCoin', co.k['fascia'][0], co.k['fascia'][1] - .03, co.k['fascia'][2], 0, 'Signs'); co.add('HangSign_Coin', 6.7, -6.55, 5.4, 0, 'Signs'); hx, hy = 7.23, 6.23
fur(co, [('Counter', -2.6, 1.4, 0), ('Counter', 0.1, 1.4, 0), ('Figurines', -2.4, 1.4, 0, 1.03), ('OilLamp', .6, 1.4, 0, 1.03), ('CandleStand', 1.9, 1.6, 0), ('Shelf_Goods', -6.2, hy - .28, 0), ('Shelf_Pots', -4.2, hy - .28, 0), ('Shelf_Books', -2.2, hy - .28, 0), ('Shelf_Goods', -.2, hy - .28, 0), ('FoldScreen', 2.6, 3.0, 90), ('FoldScreen', 2.6, 5.0, 90), ('Crate_A', 4.0, 5.4, 0), ('Crate_B', 5.4, 5.5, 0), ('Crate_C', 4.0, 5.4, 10, .84), ('MetalContainer', 6.4, 3.4, 90), ('Cabinet', 6.9, 4.8, -90), ('Desk', 5.0, 2.4, 0), ('Chair', 5.0, 3.1, 0), ('PaperStack', 5.2, 2.4, 0, .8), ('Table_Round', 4.6, -2.8, 0), ('Chair', 3.8, -2.8, 90), ('Chair', 5.4, -2.8, -90), ('Table_Round', -4.6, -3.0, 0), ('Chair', -5.4, -3, 90), ('Fireplace', -6.85, -.6, 90), ('Shelf_Pots', -6.95, 2.6, 90), ('Rug', 0, -2.2, 90), ('Table_Round', -1.6, -1.2, 0), ('Stool', -2.4, -1.2, 0), ('Stool', -.8, -1.2, 0), ('Stool', -1.6, -.4, 0), ('BottleSet', -1.6, -1.2, 20, .77), ('Table', 1.4, -3.6, 0), ('Bench_B', 1.4, -4.35, 180), ('Bench_B', 1.4, -2.85, 0), ('PotSet', 1.4, -3.6, 0, .78), ('Stool', -4.6, -2.2, 0), ('OilLamp', -4.6, -3.0, 0, .77), ('Barrel_A', -6.5, 1.2, 0), ('Stool', -1.6, .5, 0), ('Stool', -.4, .5, 0), ('Table', -4.8, -5.2, 0), ('Bench_B', -4.8, -4.5, 0), ('BooksPile', -4.8, -5.2, 15, .78), ('Portrait', 6.0, hy - .04, 0, 1.9), ('CeilingLamp', -3.6, -1.6, 0, 3.5), ('CeilingLamp', 3.6, -1.6, 0, 3.5), ('CeilingLamp', 0, 4, 0, 3.5), ('BarrelStack', 6.4, -5.2, 0), ('WallClock', 1.4, hy - .03, 0, 2.5)], story='S20')
anc_b(co, 'S20', 'The Last Coin hub', -1, 0); anc_b(co, 'S20', 'Private stock area', 5, 4.4)
om = S['Story_OldMasterHouse']; door(om, 'Lattice'); fur(om, [('Table', -1.8, -2.2, 0), ('PotSet', -1.8, -2.2, 0, .78), ('Rug', -1.8, -2.2, 0), ('Stool', -2.6, -2.2, 0), ('Stool', -1.0, -2.2, 0), ('FoldScreen', 1.2, 2.6, 90), ('FoldScreen', 1.2, 4.6, 90), ('Shelf_Books', -4.95, 1.0, 90), ('Shelf_Pots', -4.95, 3.0, 90), ('Cot', -1.0, 5.0, 0), ('Cabinet', -2.6, 5.85, 0), ('Stove', 4.6, -1.8, -90), ('Bucket', 4.6, -3.4, 0), ('CandleStand', .4, 5.8, 0), ('CeilingLamp', -1, -1, 0, 3.5), ('Planter_C', 4.3, -5.2, 0), ('Lattice_Screen', -4.0, -5.9, 0)], story='S21')
fur(om, [('TrainingDummy', -2.6, -2.8, 0), ('TrainingDummy', -.2, -3.6, 20), ('WeaponRack', -4.8, 0, 90), ('WeaponRack', -4.8, 2.0, 90), ('Cot', -4.2, 4.8, 0), ('Shelf_Goods', -2.2, 5.7, 0), ('Shelf_Books', -.2, 5.7, 0), ('Barrel_Water', 4.4, -5.2, 0), ('CandleStand', 4.5, -3.6, 0), ('CandleStand', -4.6, -5.4, 0), ('CeilingLamp', -1.4, -2, 0, 3.5), ('CeilingLamp', -2.4, 3.4, 0, 3.5), ('CeilingLamp', 3.0, -3.6, 0, 3.5), ('Bench_B', 1.6, -5.6, 180), ('Rug', -2.8, 4.0, 0)], z0=-4.0, story='S21')
anc_b(om, 'S21', 'Old Master house', -1.8, -1); anc_b(om, 'S21', 'Training basement, safehouse', -1.4, -2, -4.0); anc_b(om, 'S21', 'Rooftop observation', 0, 0, 13); anc_b(om, 'S21', 'Alley rescue staging', 0, 7.8, 0)
sg = S['Story_SickGirlHome']; door(sg, 'Plank'); fur(sg, [('Bed', 3.1, 4.8, 0), ('CrystalMedDevice', 1.9, 5.2, 0), ('Bucket', 1.8, 3.8, 0), ('Table', -2.0, -.4, 90), ('Chair', -2.9, -.4, 90), ('Stove', -3.7, 2.6, 90), ('Crate_A', -3.6, 5.6, 0), ('Shelf_Pots', -3.95, -2.6, 90), ('ToyHorse', 1.6, 2.4, 60), ('CandleStand', 2.0, 6.0, 0), ('Stool', 2.0, 4.6, 0), ('Decal_Damp_A', 1.0, -3.6, 0, .02)], story='S22'); anc_b(sg, 'S22', 'Sick girl bedside, inactive crystal device', 1.6, 3.6)
bh = S['Story_BoyHome']; door(bh, 'Plank'); fur(bh, [('Bed', -3.2, 4.8, 0), ('Cot', -1.4, 4.9, 0), ('Table_Round', 1.0, -.6, 0), ('Chair', .2, -.6, 90), ('Chair', 1.8, -.6, -90), ('PotSet', 1.0, -.6, 0, .78), ('Stove', 3.7, 2.4, -90), ('Shelf_Goods', 3.95, -.8, -90), ('Wardrobe', 1.2, 5.8, 0), ('ToyHorse', -1.2, 2.4, 20), ('Rug', 1.0, -.6, 0), ('CeilingLamp', 0, -.5, 0, 3.5), ('Shelf_Pots', -3.95, -1.4, 90), ('CandleStand', -2.3, 6.0, 0)], story='BOY_HOME'); bh.add('Decal_HeightMarks', 1.1, -6.225, .16, 180, 'Decals', rx=90); anc_b(bh, 'BOY_HOME', 'Boy’s home (mission use open)', 0, 0)
ah = S['Story_AssistantHouse']; door(ah, 'Panel'); fur(ah, [('Desk', -3.0, 5.4, 0), ('PaperStack', -2.7, 5.4, 20, .8), ('Decal_InkStain', -3.3, 5.35, 0, .82), ('Decal_InkStain', -2.4, 4.6, 40, .02), ('Shelf_Books', -4.95, 2.4, 90), ('Shelf_Books', -4.95, .4, 90), ('Bed', 4.2, 4.7, 0), ('Wardrobe', 2.4, 5.8, 0), ('Rug', 0, 1.0, 20), ('Stove', 4.7, -1.4, -90), ('CeilingLamp', 0, 0, 0, 3.5), ('DebrisWood', -1.6, 1.4, 0), ('BooksPile', -3.6, 3.6, 30), ('PaperStack', -1.2, 3.4, 70), ('PaperStack', .4, 2.6, 10), ('DebrisBottles', 2.4, -2.6, 0)], story='S24')
for m, x, y, z, rx, ry, r in (('Chair', -2.4, 3.6, .4, 90, 0, 60), ('Table', 1.8, -.6, .95, 0, 118, 30), ('Chair', 3.0, 1.0, .4, -90, 0, 10), ('Shelf_Pots', 3.4, 2.6, .4, 72, 0, 200)): ah.add(m, x, y, z, r, 'Interiors', rx=rx, ry=ry, story='S24')
anc_b(ah, 'S24', 'Assistant’s desk and ink stain', -3, 4.4)
to = S['Story_TransportOffice']; door(to, 'Double', True); to.add('Sign_TransportOffice', to.k['door'][0], -6.62, 4.15, 0, 'Signs'); fur(to, [('PermitCounter', -3.4, .6, 0), ('PermitCounter', 3.4, .6, 0), ('Desk', -5.6, 4.0, 180), ('Desk', -1.8, 4.0, 180), ('Desk', 2.0, 4.0, 180), ('Desk', 5.8, 4.0, 180)] + [('Chair', x, 4.8, 0) for x in (-5.6, -1.8, 2.0, 5.8)] + [('PaperStack', x + .3, 4.0, 15, .8) for x in (-5.6, -1.8, 2.0, 5.8)] + [('Shelf_Books', x, 5.95, 0) for x in (-7.6, -5.6, -3.6, 3.4, 5.4, 7.4)] + [('MapBoard', 0, 6.2, 0, 1.7), ('Bench_A', -7.6, -3.4, 90), ('Bench_A', 7.6, -3.4, -90), ('WallClock', 1.8, 6.2, 0, 2.6), ('Rug', 0, -3, 90), ('Cabinet', 8.4, 1.6, -90), ('Cabinet', -8.4, 1.6, 90), ('Planter_C', -8, -5.4, 0), ('Planter_C', 8, -5.4, 0)] + [('CeilingLamp', x, -1.5, 0, 3.5) for x in (-5, 0, 5)], story='S24'); anc_b(to, 'S24', 'Permit paperwork', 0, -1); anc_b(to, 'S25', 'Cooperative office investigation', 0, 5)
sm = smug; fur(sm, [('CrateStack', -9, 2, 0), ('CrateStack', -6.4, 3.2, 90), ('CrateStack', 8.6, 3.4, 0), ('BarrelStack', 5.6, 4.6, 0), ('BarrelStack', 9.4, -1, 90), ('Table', 0, 1.4, 0), ('OilLamp', 0, 1.4, 0, .78), ('Chair', -.6, .6, 180), ('Chair', .6, 2.2, 0), ('MapBoard', 0, 9.5, 0, 1.7), ('Wagon_Open', -6.0, -4.4, 90), ('Boat_A', 7.4, -5.6, 20), ('Shelf_Goods', 3, 6.2, 0), ('Shelf_Goods', 5, 6.2, 0), ('Sacks', -2.6, 5.4, 0), ('MetalContainer', 2.6, 3.6, 30), ('Cot', 10.4, 8.4, 0, 4.2), ('Crate_A', 7, 8.6, 0, 4.2), ('Stove', -11, 6.0, 90)], z0=.1, story='S23'); anc_b(sm, 'S23', 'Smuggler meeting', 0, 0)
cw = conf; fur(cw, [('Shelf_Goods', x, y, r) for x in (-8, -4, 4, 8) for y, r in ((1.0, 0), (1.5, 180))] + [('CrateStack', -10, -5, 0), ('CrateStack', -7.4, -6.2, 90), ('CrateStack', 9.6, -5.4, 0), ('CrateStack', 6.8, -7, 45), ('BarrelStack', -11, 4.6, 90), ('MetalContainer', 0, 4.8, 0), ('MetalContainer', 2, 5.0, 90), ('RecordsCart', -2.4, -4.6, 30), ('Desk', 10.8, 5.0, -90), ('PaperStack', 10.8, 5.2, 0, .8), ('Machine_CrystalCore', -5.6, 5.4, 0), ('Wagon_Open', 3.4, -4.6, 90), ('Portrait', 0, 10.6, 0, 6.2), ('Crate_A', -9, 9.2, 0, 4.2), ('Crate_B', 6, 9.2, 0, 4.2), ('Machine_Crane', 11.0, 1.0, 90)], z0=.1, story='S23')
for i, (x, y, z) in enumerate(((-8, 1.0, 1.02), (8.2, 1.5, 1.02), (10.7, 4.6, .9), (-9, 9.2, 4.3 + .84))): cw.add('PocketWatch', x, y, z, 0, 'Interiors', story='S23'); anc_b(cw, 'S23', f'Pocket-watch point {i + 1} of 4', x, y, z)
anc_b(cw, 'S24', 'Records cart', -2.4, -4.6)
dp = depot; dp.add('Sign_CollectionDepot', dp.k['fascia'][0], dp.k['fascia'][1], dp.k['fascia'][2], 0, 'Signs'); fur(dp, [('LaundryCart', 0, -6.2, 80), ('LaundryCart', -4.6, -2, 10), ('LaundryCart', -6.4, -2.2, -10), ('Laundry_B', 5.4, 1.4, 0), ('Laundry_A', 5.4, 3.0, 0), ('Table', -2, 3, 0), ('PaperStack', -2.2, 3, 0, .78), ('PaperStack', -1.4, 1.6, 40), ('Shelf_Goods', -9.8, 1, 90), ('Shelf_Goods', -9.8, 3, 90), ('CrateStack', 8.4, -4.4, 0), ('Barrel_Water', 3.0, 4.6, 0), ('Barrel_Water', 4.0, 4.6, 0), ('MapBoard', 2, 8.55, 0, 1.8), ('Cot', 7, 7.4, 90, 4.2), ('Sacks', -7.4, 5.0, 0), ('Desk', 9.6, 4.6, -90), ('Machine_Boiler', -8.6, -5.6, 90)], z0=.1, story='S25'); anc_b(dp, 'S25', 'Covered laundry cart entry', 0, -7.6); anc_b(dp, 'S25', 'Paper clues', -2, 2); anc_b(dp, 'S26', 'Depot escape route', 0, -9.6)
for b_, k_ in ((smug, 'S23'), (conf, 'S23'), (depot, 'S25')): fur(b_, [('CeilingLamp', x, 0, 0, b_.H - 1.2) for x in (-b_.W / 4, b_.W / 4)], z0=0)
for i in range(26): at(pick(['CrateStack', 'BarrelStack', 'TimberPile', 'Barrel_A', 'Crate_A', 'Cart_Hand']), U(118, 238), pick([-146.4, -194.8, -196.8, -220.4, -222.6]) + U(-.6, .6), 0, pick([0, 90, 180]), 'StreetProps', hide='Crates')
for u, v in ((118, -145), (142, -145), (170, -145), (196, -195), (150, -196), (120, -196), (175, -196), (214, -170), (214, -200), (140, -222), (180, -222), (222, -222), (240, -196), (240, -170), (222, -145)): at('Lamp_F', u, v, 0, 0, 'Lamps')

c.add('Basement_Clinic', 0, 0, 0, 0, 'Story', story='S09'); om.add('Basement_Training', 0, 0, 0, 0, 'Story', story='S21')
for i, b in enumerate(b for b in BLD if b.row > 0 and b.row % 2 == 0): (b.add('Drain', pick([-1, 1]) * (b.W / 2 - .3), -b.D / 2 - 1.55, .012, 0, 'StreetProps') if i % 2 == 0 else None)
for i, b in enumerate(b for b in BLD if b.m in ('Bld_A06', 'Bld_A14', 'Bld_Warehouse_A', 'Bld_Warehouse_B')): b.add('Machine_GearCluster', U(-1.5, 1.5), b.D / 2 + .42, 4.4, 180, 'Machinery'); b.add('Pipe_Elbow', -b.W / 2 + 1.2, b.D / 2 + .3, 2.0, 180, 'Pipes'); b.add('Pipe_EndCap', -b.W / 2 + 2.2, b.D / 2 + .3, 2.0, 0, 'Pipes')
for b in BLD:                                                              # ladders where one deck stands a full jump above its neighbour
    for q in BLD:
        if q is b or not 1.2 < (b.H + b.z) - (q.H + q.z) < 3.2 or b.half != q.half or b.row != q.row or b.row < 0: continue
        g = abs(b.u - q.u) - (b.W + q.W) / 2
        if g < 1.2: l = (1 if q.u > b.u else -1) * (1 if b.face == '-v' else -1); b.add('Ladder_3m', l * (b.W / 2 + .25), 2.5, q.H + q.z - b.z, -90 * l + 180, 'RoofRoutes')

# cloth lines and bunting strung across streets, alleys and the market
n = 0
for h in (1, -1):
    for k in range(ROWS - 1):
        f, back, _ = row(k); L = [b for b in BLD if b.half == h and b.row == k]; O = [b for b in BLD if b.half == h and b.row == (k + 1)]
        for b in L:
            q = [o for o in O if abs(o.u - b.u) < 5]; n += 1
            if not q or n % 3 == 0: continue
            wide = k % 2 == 1; v = h * (f + STREET / 2 if wide else back + ALLEY / 2); x, y = warp(b.u + U(-2, 2), v); put('LaundryLine_5m' if wide else 'LaundryLine_3m', x, y, height(v) + pick([5.6, 6.4, 8.8, 9.6]), theta(b.u, v) + 90 + U(-3, 3), 'StreetProps', hide='Hanging fabrics')
for i, (u, v, z, r) in enumerate([(-45, 27 + 0, 7.5, 0), (-24, 36, 7.6, 20), (-24, 26, 7.4, -20), (-45, 35, 7.5, 10), (-10, 17, 7.0, 0), (6, 27, 7.2, 90), (-10, 74, 8.0, 0), (-10, 90, 8.4, 0), (-10, 112, 8.2, 0), (-10, 58, 8.6, 0), (-130, 52, 8.0, 0), (-130, 46, 8.2, 0), (110, 47, 8.0, 0), (110, 30, 8.3, 0), (-10, -24, 8.0, 0), (-10, -45, 8.2, 0)]): at('Bunting_12m', u, v, z, r, 'Market', s=(.8 if abs(u) in (10, 130, 110) and v != 17 else 1.0, 1, 1))

# ------------------------------------------------------------------ perimeter trees, chalk, puddles, stains, posters
def on_roofless(x, y, g): return all(max(abs(cosd(b.rz) * (x - b.x) + sind(b.rz) * (y - b.y)) - b.W / 2, abs(-sind(b.rz) * (x - b.x) + cosd(b.rz) * (y - b.y)) - b.D / 2) > g for b in BLD if abs(b.x - x) < 25 and abs(b.y - y) < 25)
for s in (-1, 1):                                                          # the ground between the last houses and the aqueducts: gardens, sheds, wash lines and a perimeter street
    for i in range(80):
        u = -243 + 6.1 * i
        if (s < 0 and u > 110) or any(abs(u - q) < 6 for q in AVENUES) or any(abs(u - q) < 3.6 for q in LANES): continue
        y0 = abs(warp(u, s * 228)[1]); x = warp(u, s * 236)[0]; y = y0 + 3.2; j = 0
        while y < SIDE - 6.2:
            q = (i * 5 + j * 3) % 11; m = ['Tree_Green', 'Shrub', 'Laundry_A', 'Tree_Plum', 'Planter_A', 'Outhouse', 'Shrub', 'Tree_Rust', 'CrateStack', 'WaterPump', 'Bench_A'][q]
            if on_roofless(x, s * y, 2.6): put(m, x + U(-1, 1), s * (y + U(-.5, .5)), height(s * 236), U(0, 360) if 'Tree' in m or 'Sh' in m else 0 if s < 0 else 180, 'Trees' if 'Tree' in m or 'Sh' in m else 'StreetProps', hide={'Outhouse': 'Outhouses', 'Laundry_A': 'Hanging laundry', 'CrateStack': 'Crates'}.get(m))
            y += 5.2; j += 1
        if i % 3 == 0: put('Lamp_F', x, s * (SIDE - 2.2), height(s * 236), 90 if s < 0 else -90, 'Lamps')
        elif i % 3 == 1: put(pick(['CrateStack', 'BarrelStack', 'RubblePile', 'TimberPile', 'WheelBroken', 'Shrub', 'Bench_A']), x, s * (SIDE - 1.9), height(s * 236), 0 if s < 0 else 180, 'StreetProps')
for u, v, m, r in ((-242, 18, 'Tree_Green', 0), (-240, 26, 'Shrub', 0), (-243, 32, 'Outhouse', 90), (-236, 17, 'Bench_A', 0), (-234, 28, 'Planter_A', 90), (-240, 39, 'Tree_Rust', 40), (-233, 21, 'WaterPump', 90)): at(m, u, v, 0, r, 'StreetProps')
for i in range(42): v = -241 + 11.8 * i; put(pick(['RubblePile', 'Shrub', 'BarrelStack', 'Tree_Rust', 'Shrub']), WEST + 3.2 + U(-.8, 1.5), v, height(v), U(0, 360), 'Trees') if abs(v - 6) > 9 and rnd.random() < .6 else None
DEC = ['Puddle_A', 'Puddle_B', 'Mud', 'Damp_B', 'TrampledFlowers', 'PawPrints', 'Damp_A', 'Moss_A', 'Moss_B', 'Crack_A', 'Crack_B']
for i in range(150):
    if i % 3 == 0: u, v = pick(AVENUES) + U(-1.8, 1.8), U(-228, 228)
    else: k = rnd.randrange(0, 13, 2); u, v = U(-240, 234), pick([-1, 1]) * (row(k)[0] - U(1.4, 3.8) - (1.5 if k == 0 else 0))
    if any(z[0] < u < z[2] and z[1] < v < z[3] for n, z in ZONES.items() if n in ('hero_house', 'hero_tower')) : continue
    if ZONES['warehouses'][0] < u and v < -140 or abs(v) > 226: continue
    at('Decal_' + DEC[i % len(DEC)], u, v, .055 if ZONES['yard'][0] < u < ZONES['yard'][2] and ZONES['yard'][1] < v < ZONES['yard'][3] else .012, U(0, 360) if i % 3 else 90 + U(-8, 8), 'Decals')
for a in AVENUES: [at('Decal_WagonTracks', a + U(-.6, .6), s * v + U(-3, 3), .014, 90, 'Decals') for v in range(24, 230, 24) for s in (-1, 1) if not (a > 100 and s * v < -140)]
for i, (u, v, n, r) in enumerate(((-72, 78.5, 'Chalk_Hopscotch', 90), (-40, 78, 'Chalk_Sun', 0), (30, 45.4, 'Chalk_Creature', 0), (-160, 78.4, 'Chalk_Sun', 20), (70, -45.4, 'Chalk_Hopscotch', 90), (-100, -78, 'Chalk_Creature', 180), (140, 112, 'Chalk_Sun', 0), (20, -112, 'Chalk_Hopscotch', -90), (-48, 27, 'Chalk_Creature', 40), (-150, -112, 'Chalk_Sun', 0))): at('Decal_' + n, u, v, .014, r, 'Decals')
WD_ = ['RustStain', 'Leak', 'Damp_A', 'Soot', 'Moss_A', 'Leak', 'Crack_B', 'Scratches']; PO = ['Poster_Permit', 'Poster_Airship', 'Poster_Missing']
for i, b in enumerate(b for b in BLD if b.row >= 0):
    for s in (-1, 1):
        if (i + s) % 3: b.add('Decal_' + WD_[(i * 3 + s) % 8], s * (b.W / 2 + .015), U(-4.5, 4.5), 1.4 + U(0, .5), 90 * s, 'Decals', rx=90)
    if i % 3 == 0: b.add('Decal_' + PO[i // 3 % 3], pick([-1, 1]) * (b.W / 2 - .55), -b.D / 2 - .13, 1.75, U(-2, 2), 'Decals', rx=90)
    if i % 5 == 0: b.add('Decal_' + PO[i % 3], b.W / 2 + .03, -b.D / 2 + 1.0, 1.7, 90, 'Decals', rx=90)
for y in (-17.2, 17.2, -24, -30, 24): put('Decal_Restricted', EAST - 1.55 if abs(y) < 20 else EAST - .62, y, 2.2, -90, 'Decals', rx=90, story='S19')

# ------------------------------------------------------------------ weeds, litter, banners, lanterns, mended machines
for n, b in enumerate(b for b in BLD if b.m != 'Landmark_ClockTower'):
    dx = (b.k.get('door') or [0])[0]
    for j in range(3):
        w = 'Weeds_' + 'ABC'[(n + j) % 3]; q = (n * 7 + j * 5) % 9
        if q < 4: q = pick([-1, 1]); b.add(w, q * (b.W / 2 + .02), U(-b.D / 2 + 1.2, b.D / 2 - 1.2), 0, 90 * q, 'Plants')
        elif q < 7: b.add(w, U(-b.W / 2 + 1.2, b.W / 2 - 1.2), b.D / 2 + .02, 0, 180, 'Plants')
        elif b.row != 0:
            x = U(-b.W / 2 + 1.1, b.W / 2 - 1.1)
            if abs(x - dx) > 2.0: b.add(w, x, -b.D / 2 - .06, 0, 0, 'Plants')
    if n % 4 == 0: b.add('LeafLitter_' + 'AB'[n // 4 % 2], U(-b.W / 2, b.W / 2), pick([-b.D / 2 - .7, b.D / 2 + .8]), .012, U(0, 360), 'Plants')
    if b.row > 0 and n % 8 == 3: b.add('Machine_MendedRegulator', U(-b.W / 2 + 1.5, b.W / 2 - 1.5), b.D / 2 + .1, .35, 180, 'Machinery')
    av = [s for s in (-1, 1) if any(abs(b.u + (s if b.face == '-v' else -s) * (b.W / 2 + 4.5) - a) < .2 for a in AVENUES)]
    if b.row >= 0 and av:
        if n % 2 == 0: b.add('Banner_' + ['CogAndShard', 'TwoKeys', 'Heron'][n // 2 % 3], av[0] * (b.W / 2 + .03), -b.D / 2 + 1.0, 7.4, 90 * av[0], 'Signs')
        elif n % 5 == 0: b.add('GhostSign_' + pick(['LampOil', 'Boots', 'Loaves', 'Clocks']), av[0] * (b.W / 2 + .02), .6, 9.4, 90 * av[0], 'Signs')
for i, (g0, g1, vc) in enumerate(YARD):
    c = (g0 + g1) / 2; at('GrassPatch_' + 'AB'[i % 2], c, vc + U(-3, 3), .0, U(0, 360), 'Plants')
    if g1 - g0 > 4.5: at('GrassPatch_' + 'BA'[i % 2], c, vc + 4 * pick([-1, 1]), 0, U(0, 360), 'Plants'); at('Machine_MendedPump', c + (g1 - g0) / 2 - 1.1, vc + .4, 0, 90, 'Machinery')
for e in [e for e in OUT if 'SM_Tree_' in e['model']]: [put('LeafLitter_' + 'AB'[j], e['loc'][0] + U(-1.6, 1.6), e['loc'][1] + U(-1.6, 1.6), e['loc'][2] + .012 + .004 * j, U(0, 360), 'Plants') for j in (0, 1)]
for s in (-1, 1):
    for i in range(150):
        u = U(-243, 236 if s > 0 else 108); x, y0 = warp(u, s * 228); y = s * U(abs(y0) + 1.5, SIDE - 1.5)
        if min(abs(u - q) for q in AVENUES) > 6 and min(abs(u - q) for q in LANES) > 3.6 and abs(y) < SIDE - 5.6 and on_roofless(x, y, 1.6): put('GrassPatch_' + 'AB'[i % 2], x, y, height(s * 236), U(0, 360), 'Plants', s=round(U(.8, 1.25), 2))
for i in range(26): u, v = U(-243, -206), U(31.5, 43.5); at('GrassPatch_' + 'AB'[i % 2], u, v, 0, U(0, 360), 'Plants')
for i in range(46): u = (-46 + U(-14, 14)) if i < 16 else (4 + U(-12, 12)) if i < 24 else U(-235, 235); at('FloatLantern_' + 'AB'[i % 2], u, U(-3.4, 3.4), -1.8, U(0, 360), 'Canal', tag='float')
for i, (u, v, z, r) in enumerate([(-45, 24.2, 6.6, 0), (-45, 38, 6.6, 0), (-24, 31, 6.8, 90), (6, 22, 6.6, 0), (6, 38, 6.6, 0), (-10, 21, 7.2, 0), (-10, 40, 7.4, 0), (-10, 66, 7.4, 0), (-10, 82, 7.6, 0), (-10, 100, 7.4, 0), (-10, -36, 7.4, 0), (-10, -60, 7.4, 0), (-130, 64, 7.4, 0), (-130, -40, 7.4, 0), (110, 60, 7.4, 0), (110, -40, 7.4, 0)]): at('LanternString_12m', u, v, z, r, 'Lamps', s=(.78 if abs(u) in (10, 130, 110) else 1.0, 1, 1))
n = 0
for h in (1, -1):
    for k in range(1, ROWS - 1, 2):
        f = row(k)[0]
        for b in [b for b in BLD if b.half == h and b.row == k]:
            n += 1
            if n % 5 == 0: v = h * (f + STREET / 2); x, y = warp(b.u + U(2.2, 3.4), v); put('LanternString_5m', x, y, height(v) + 5.2, theta(b.u, v) + 90, 'Lamps')
put('CanalSwimVolume', 0, 0, 0, 0, 'VOL_CanalSwim')

# ------------------------------------------------------------------ airships and the world beyond the walls
put('Airship_Transport', -17, 196, 97, 10, 'Airships', tag='hero'); put('Airship_Patrol', 2, 345, 92, 6, 'Airships', tag='hero'); put('Airship_Patrol', 150, -120, 105, 20, 'Airships')
for i, (x, y, z) in enumerate(((-700, 40, 150), (-250, 30, 125), (0, 15, 112), (240, 0, 118), (800, -60, 170))): anc('AIRSHIP_ROUTE', f'Airship route point {i + 1} of 5', x, y, z, 0, 'Opening credits: from beyond the outer wall, over the players, toward the capital')
for i, (x, y, r) in enumerate([(-130, 312, 0), (80, 312, 180), (290, 312, 0), (-130, -312, 180), (80, -312, 0), (290, -312, 180), (320, 110, 90), (320, -110, 90), (-60, 420, 0), (160, 420, 180), (400, 220, 90), (400, -220, 90), (-60, -420, 0), (160, -420, 180), (425, 0, 90)]): put('FarRoofs', x, y, -1.5, r, 'Backdrop')
for i, (x, y, r, s) in enumerate(((-190, 540, 0, 1.0), (15, 470, 0, 1.2), (235, 540, 180, 1.05), (470, 470, -45, 1.1), (560, 260, -90, 1.0), (590, 40, -90, 1.15), (560, -190, -90, 1.0), (460, -420, -135, 1.05), (240, -570, 180, .95), (20, -600, 180, 1.05), (-190, -560, 180, .9), (-40, 760, 0, 1.5), (240, 760, 180, 1.45), (760, 120, -90, 1.6))): put('Skyline_' + 'ABC'[i % 3], x, y, -2, r, 'Backdrop', s=s)
anc('CAM', 'Opening wide shot', *warp(-60, 36), 24, 200); anc_uv('CAM', 'Rooftop race', -100, 36, 16, 180); anc_uv('CAM', 'Hero street view (reference picture)', -9.0, 30.0, 4.2, 90)
for e in OUT:
    if e.get('hide'): HIDE.append(dict(type=e['hide'], id=e['id'], loc=e['loc']))
for f, b_ in (('Sloping roofs', 'gable'), ('Recessed doorways', '')):
    for b in BLD[::9]: x, y, z = b.loc(*(b.k.get('door') or [0, 0, 0])) if b_ == '' else b.loc(0, 0, b.H); HIDE.append(dict(type=f, id=b.id, loc=[round(x, 2), round(y, 2), round(z, 2)]))
# hands of the two public clocks: separate models, so they can turn. Placed at 10:09; the 24-hour scenes in Blender drive them from the timeline
ct = next(b for b in BLD if b.m == 'Landmark_ClockTower')
for m, a in (('ClockHand_Hour', 304.5), ('ClockHand_Minute', 54.0)):
    for k in range(4): c, s_ = cosd(k * 90), sind(k * 90); ct.add(m, 3.42 * s_, -3.42 * c, 22.6, k * 90, 'ClockHands', ry=a, s=1.55)
    for x, r in ((-.75, -90), (20.75, 90)): put(m, EAST + x, 0, 29.6, r, 'ClockHands', ry=a, s=2.7)
