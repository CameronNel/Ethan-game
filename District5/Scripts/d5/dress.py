import re
# Second half of 04_layout.py: walls, water, bridges, street furniture, roofs, interiors, anchors. Runs in that script's namespace.
RM = json.load(open(f'{ROOT}/Data/roofmaps.json')); pick, U = rnd.choice, rnd.uniform


def uid(id_, name):                                                         # stable, unique ID: D5_<scene or place>_<Name>
    q = f"D5_{id_}_" + ''.join(w[0].upper() + w[1:] for w in re.sub(r"[^A-Za-z0-9 ]", ' ', name.replace('’', '')).split()); assert q not in {a['uid'] for a in ANC}, q; return q
def anc(id_, name, x, y, z, rz=0.0, note=''): ANC.append(dict(uid=uid(id_, name), id=id_, name=name, loc=[round(x, 2), round(y, 2), round(z, 2)], yaw=round(rz % 360, 1), note=note))
def anc_uv(id_, name, u, v, dz=0.0, rz=0.0, note=''): x, y = warp(u, v); anc(id_, name, x, y, height(v) + dz, rz + theta(u, v), note)
def anc_b(b, id_, name, x, y, z=0.2, rz=0.0, note=''): anc(id_, name, *b.loc(x, y, z), b.rz + rz, note)


# ------------------------------------------------------------------ boundary walls, gate and tower
for i in range(51): y = -250 + 10 * i; put('IronWall_Buttress' if i % 5 == 2 else 'IronWall_A' if i % 2 else 'IronWall_B', WEST, y, 0, 90, 'Walls')
for i in range(50):
    x = -245 + 10 * i
    put(['Aqueduct_A', 'Aqueduct_B'][i % 4 == 1], x, SIDE, 0, 0, 'Walls'); put(['Aqueduct_A', 'Aqueduct_B'][i % 4 == 3], x, -SIDE, 0, 180, 'Walls')
for s in (-1, 1):
    for i in range(23): y = 22.5 + 10 * i; put('CheckWall_Stair' if y in (72.5, 32.5 if s > 0 else 42.5) else 'CheckWall_10m', EAST, s * y, 0, -90, 'Walls')
put('ScannerTower', EAST, 0, 0, -90, 'Gate')
for s in (-1, 1):
    y = s * 11.9; put('ScannerGate', EAST - 1.6, y, .02, -90, 'Gate'); put('ScannerRing', EAST + 6, y, 2.75, -90, 'Gate'); put('ScannerRing', EAST + 12, y, 2.75, -90, 'Gate')
    put('ScannerConsole', EAST - 4.4, y + s * 4.6, .12, -90, 'Gate'); put('CheckpointArm', EAST - 6.2, y - 2.6, 0, 90, 'Gate'); put('GuardBooth', EAST - 7.0, y + s * 4.4, 0, -90, 'Gate')
put('CanalGrate', EAST + 1.0, 0, 0, 90, 'Gate'); put('CanalGrate', EAST + 18.5, 0, 0, 90, 'Gate'); x, y = warp(WEST + .5, 0); put('CanalGrate', WEST + .6, y, 0, 90, 'Gate')
# battlement cover, y -75..75, walkway z = 25
for s in (-1, 1):
    for j, y in enumerate(range(24, 74, 7)):
        m = ['CrateStack', 'BarrelStack', 'Sacks', 'GuardBooth', 'Crate_A', 'Machine_ValveStation', 'Crate_B', 'BarrelStack'][j]; put(m, EAST + (4.2 if j % 2 else 10.6), s * y, 25, 90 * j, 'Walls', hide='Crates' if 'Crate' in m else None)
        if j % 3 == 1: put('Lamp_F', EAST + 14.3, s * y + 2, 25, 0, 'Lamps')
    anc('S10', f'Guard position battlement {"N" if s > 0 else "S"}', EAST + 7, s * 48, 25, 180); anc('S10', f'Approach point {"north" if s > 0 else "south"} (outer edge)', EAST - 4, s * 72.5, 0, 0, 'Switchback stair up the wall face')
put('MetalContainer', EAST + 5, 26.5, 25, 20, 'Walls', story='S11'); anc('S11', 'Metal distraction container', EAST + 5, 26.5, 25)
for m, x, y, r in (('ScannerConsole', 16.8, 6, -90), ('ScannerConsole', 16.8, 0, -90), ('ScannerConsole', 16.8, -6, -90), ('Desk', 9, 11, 180), ('Desk', 9, -11, 0), ('Shelf_Books', 18.9, 11, -90), ('Shelf_Books', 18.9, 13.4, -90), ('Shelf_Books', 18.9, -11, -90), ('Table', 9, 0, 90), ('Chair', 7.6, 0, 90), ('MapBoard', 1.1, 8, 90), ('Cabinet', 18.8, -14, -90), ('Machine_CrystalCore', 13, 0, 0), ('Crate_A', 3, 14, 10), ('Crate_B', 3, 13, 0), ('Stool', 10.5, 3, 0), ('PaperStack', 9, .4, 30)):
    put(m, EAST + x, y, 25.02 + (.8 if m == 'PaperStack' else 1.6 if m == 'MapBoard' else 0), r, 'Interiors', story='S11')
anc('S11', 'Research room, scanner data', EAST + 14, 0, 25.02, 180); anc('CAM', 'Tower convergence shot', EAST - 34, 30, 22, -40)

# ------------------------------------------------------------------ canal: bridges, rails, steps, boats
BR = [(a, 'Stone', 4.9) for a in AVENUES] + [(-190, 'Iron', 2.8), (50, 'Iron', 2.8), (-70, 'Covered', 2.7), (165, 'Wood', 1.6), (190, 'Wood', 1.6), (-162, 'Wood', 1.6), (20, 'Wood', 1.6), (230, 'Iron', 2.8)]
for u, t, w in BR: at('Bridge_' + t, u, 0, 0, 0, 'Bridges', hide='Beneath bridges'); at('Jetty', u + .3, 3.8, -1.55, 0, 'Canal', hide='Beneath bridges')
for i, u in enumerate(VIAD): at('Viaduct_Canal', u, 0, 0, 0, 'RoofRoutes')
steps = [(-205, 1), (-150, -1), (-112, 1), (-52, 1), (-30, -1), (34, 1), (70, -1), (128, 1), (150, -1), (178, 1), (208, 1)]; block = [(u, w, s) for u, t, w in BR for s in (-1, 1)] + [(u, 2.4, s) for u in VIAD for s in (-1, 1)]
for u, s in steps: at('CanalSteps', u, s * 4.22, 0, 0 if s > 0 else 180, 'Canal'); block.append((u - s * 2.6, 1.0, s))
lad = [(u, s) for s in (-1, 1) for u in range(-232, 240, 38)]
lad = [(u + 7 * (s > 0), s) for u, s in lad]
for u, s in lad:
    if min(abs(u - q[0]) - q[1] for q in block if q[2] == s) > 1.5 and min([abs(u - q[0]) for q in steps if q[1] == s]) > 6: at('CanalLadder', u, s * 4.98, 0, 0 if s > 0 else 180, 'Canal'); block.append((u, .55, s))
for s in (-1, 1):
    u = -247.0
    while u < 244:
        if all(abs(u + 1.4 - q[0]) > q[1] + 1.55 for q in block if q[2] == s): at('CanalRail_3m', u + 1.5, s * 5.42, 0, 0, 'Canal'); u += 2.98
        else: u += .5
    for i, u in enumerate(range(-238, 240, 17)):
        if all(abs(u - q[0]) > q[1] + .8 for q in block if q[2] == s): at(['Lamp_A', 'Lamp_B', 'Lamp_C'][i // 9 % 3], u, s * 5.95, 0, 90 if s > 0 else -90, 'Lamps')
    for u in range(-238, 240, 23): at('MooringPost', u + 4 * s, s * 5.15, 0, 0, 'Canal'); at('SewerOutfall', u + 9, s * 5.05, -.95, 0 if s > 0 else 180, 'Canal') if u % 2 == 0 else None
for i, (u, s) in enumerate(((-198, 1), (-172, -1), (-141, 1), (-88, 1), (-60, -1), (-38, 1), (2, -1), (30, -1), (62, 1), (95, -1), (120, 1), (142, 1), (180, -1), (199, 1), (218, -1), (-226, -1))): at('Boat_Barge' if i % 4 == 2 else 'Boat_A', u, s * (3.4 if i % 4 == 2 else 4.0), -2.0 + (0 if i % 4 != 2 else -.15), U(-6, 6) + 180 * (i % 2), 'Canal', hide='Empty boats')
for i in range(26): at(pick(['Fish_OrangeWhite', 'Fish_Blue']), -45 + U(-6, 6) if i < 9 else U(-240, 238), U(-3.5, 3.5), U(-3.2, -2.3), U(0, 360), 'Canal', s=U(.8, 1.3))

# ------------------------------------------------------------------ roof crossings over the avenues
for h, a, k, t in CROSS:
    f, back, _ = row(k); v = h * (f + back) / 2 + (0 if t == 'arch' else h * 1.5); x, y = warp(a, v); z = 12.8 + height(h * f)
    e = put('ArchBridge_Avenue' if t == 'arch' else 'GantryBridge_12m', x, y, z + .5, theta(a, v), 'RoofRoutes')
for i, (a, v) in enumerate([(a, h * (28.25 + PERIOD * j)) for a in AVENUES for h in (1, -1) for j in range(6)]):
    if i % 2 == 0 and not (a > 100 and v < -60) and not (a == -130 and abs(v) < 40) and not (a == -10 and 0 < v < 70): at('PipeBridge_12m', a, v, U(8.2, 9.4), 0, 'Pipes')
    elif not (a == -10 and 0 < v < 60) and not (a == -130 and 0 < v < 40): at('CableRun_12m', a, v + U(-6, 6), U(9.5, 10.5), 0, 'Pipes', s=(.78, 1, 1))

# ------------------------------------------------------------------ avenue and plaza lamps, trees, benches
for ia, a in enumerate(AVENUES):
    for s in (-1, 1):
        for j, v in enumerate(range(20, 236, 11)):
            for h in (-1, 1):
                off = v + (5 if s > 0 else 0); sv = h * off; inzone = lambda n: ZONES[n][0] < a + s * 3 < ZONES[n][2] and ZONES[n][1] < sv < ZONES[n][3]
                if min(abs((off - 45) % PERIOD), PERIOD - abs((off - 45) % PERIOD)) < 2.6 or inzone('checksquare') or inzone('warehouses') or (inzone('plaza') and off < 44): continue
                at(['Lamp_F', 'Lamp_A', 'Lamp_B'][ia] if not (a == -10 and h > 0) else ['Lamp_A', 'Lamp_B'][j % 2], a + s * 2.85, sv, .12, 90 if s < 0 else -90, 'Lamps')
                if j % 3 == 1: at(pick(['Bench_A', 'Planter_A', 'Planter_C', 'Bench_B', 'Planter_B']), a + s * 4.0, sv + 3.4, .12, 90 if s < 0 else -90, 'StreetProps')
        for v in range(-232, 236, 6):
            if abs(v) > 16 and v % 12 == 0 and not (a == 110 and v < -140): at('Bollard', a + s * 2.62, v, .12, 0, 'StreetProps')

# ------------------------------------------------------------------ street fronts, alleys and yards
CL = dict(planter=[('Planter_A', 0, 0, 0)], planters=[('Planter_B', -.7, 0, 0), ('Planter_C', .9, 0, 0)], barrels=[('Barrel_A', -.45, 0, 0), ('Barrel_Water', .45, .05, 0), ('Barrel_A', 0, -.62, 40)], stack=[('CrateStack', 0, .1, 0)], crates=[('Crate_A', -.5, 0, 8), ('Crate_B', .6, 0, -5), ('Crate_C', .55, .02, 12, .62)],
          bench=[('Bench_A', 0, 0, 0)], sacks=[('Sacks', -.3, -.1, 0), ('Basket_Fruit', .9, .05, 0)], tun=[('BarrelStack', 0, 0, 0)], bricks=[('BrickPile', 0, 0, 0), ('Bucket', .9, 0, 0)], timber=[('TimberPile', 0, -.1, 0)], toys=[('ToyHorse', 0, -.2, 30), ('Bucket', .6, 0, 0)], pump=[('WaterPump', 0, .1, 0)],
          wheel=[('WheelBroken', 0, 0, 20), ('Crate_C', 1.0, 0, 0)], bread=[('Basket_Bread', -.35, 0, 0), ('Basket_Fruit', .35, 0, 0), ('Crate_B', 0, .0, 0)], notice=[('NoticeBoard', 0, 0, 0)], shrub=[('Planter_C', 0, 0, 0), ('Shrub', 1.3, .1, 0)])
hidet = dict(stack='Crates', crates='Crates', tun='Barrels', barrels='Barrels')
SH = ['Clock', 'Coin', 'Key', 'Loaf', 'Boot', 'Bottle', 'Fish', 'Gear']; ALL = [b for b in BLD if b.m != 'Landmark_ClockTower']
for n, b in enumerate(ALL):
    dx = (b.k.get('door') or [0])[0]; quay = b.row == 0; ware = 'arehouse' in b.m or 'Depot' in b.m; story = 'Story' in b.m
    for tries in range(2 if b.W < 14 else 3):
        x = U(-b.W / 2 + 1.3, b.W / 2 - 1.3)
        if abs(x - dx) < (4.2 if ware else 2.2) or any(abs(x - q) < 2.4 for q in b.used): continue
        nm = pick(['planter', 'planters', 'barrels', 'stack', 'crates', 'bench', 'sacks', 'tun', 'bricks', 'timber', 'toys', 'pump', 'wheel', 'shrub', 'bread'] if not ware else ['stack', 'crates', 'tun', 'barrels', 'timber', 'sacks', 'wheel']); b.used.append(x)
        for c in CL[nm]: b.add(c[0], x + c[1], -b.D / 2 - .72 + c[2], (.12 if quay else 0) + (c[4] if len(c) > 4 else 0), c[3], hide=hidet.get(nm))
    for l in b.k.get('lamp', []): b.add(pick(['Lamp_D', 'Lamp_E']), l[0], l[1] - .02, l[2] + .4, 0, 'Lamps')
    fa = b.k.get('fascia')
    if not b.k.get('lamp') and (not fa or ware): b.add('Lamp_E', dx + (2.6 if ware else 1.15) * (1 if dx < b.W / 2 - 2.8 else -1), -b.D / 2 - .06, 2.9, 0, 'Lamps')   # no house without a light
    if fa and not ware:
        for q in (-1, 1): b.add('Lamp_E', q * (b.W / 2 - .3), -b.D / 2 - .06, 2.9, 0, 'Lamps')
    sg = b.tag.get('sign')
    if sg: b.add('Sign_' + sg, fa[0], fa[1] - .03, fa[2], 0, 'Signs'); b.add('HangSign_' + b.tag['hang'], b.W / 2 - .75, -b.D / 2 - .05, 5.4, 0, 'Signs')
    elif fa and not ware and not story and n % 2 == 0: b.add('HangSign_' + ('Closed' if n % 8 == 0 else pick(SH)), pick([-1, 1]) * (b.W / 2 - .75), -b.D / 2 - .05, 5.4, 0, 'Signs')
    # back alley: only one side of each pair so a 1.5 m way through stays open
    if b.row >= 0 and b.row % 2 == 1:
        q = n % 7; x = U(-b.W / 2 + 1.6, b.W / 2 - 1.6); y = b.D / 2 + .55
        if q < 4: [b.add(c[0], x + c[1], y - c[2], c[4] if len(c) > 4 else 0, 180 + c[3], hide=hidet.get(w) or 'Narrow passages') for w in [pick(['barrels', 'crates', 'stack', 'wheel', 'bricks'])] for c in CL[w]]
        elif q == 4: b.add(pick(['Machine_Pump', 'Machine_ValveStation']), x, y, 0, 180, 'Machinery')
        elif q == 5: b.add('RubblePile', x, y + .3, 0, U(0, 90), s=.7)
    if b.row >= 0 and b.row % 2 == 1 or b.row < 0 and not ware and not quay:   # the other side of the alley: overhead run without a riser, so the way through stays open
        z = U(3.0, 3.5); xs = -b.W / 2 + .6; L = int((b.W - 1.4) // 2); y = b.D / 2 + .3
        for j in range(L): b.add(['Pipe_Straight', 'Pipe_Straight', 'Pipe_Repair', 'Pipe_Straight', 'Pipe_Straight', 'Pipe_Cracked', 'Pipe_Straight'][(n + j) % 7], xs + 2 * j, y, z, 0, 'Pipes'); b.add('Pipe_Support', xs + 2 * j + 1, y, z, 180, 'Pipes')
        b.add('Pipe_Elbow', xs + 2 * L, y, z, 0, 'Pipes'); b.add('Pipe_EndCap', xs, y, z, 180, 'Pipes')
    if b.row >= 0 and b.row % 2 == 0:                                        # exposed pipe run along the back wall
        z = U(2.7, 3.4); xs = -b.W / 2 + .6; L = int((b.W - 1.2) // 2)
        for j in range(L): b.add(['Pipe_Straight', 'Pipe_Repair', 'Pipe_Straight', 'Pipe_Cracked', 'Pipe_Straight'][(n + j) % 5], xs + 2 * j, b.D / 2 + .3, z, 0, 'Pipes'); b.add('Pipe_Support', xs + 2 * j + 1, b.D / 2 + .3, z, 180, 'Pipes')
        b.add(['Pipe_Valve', 'Pipe_Regulator', 'Pipe_Tee', 'Pipe_Cross'][n % 4], xs + 2 * L + .45, b.D / 2 + .3, z, 180 if n % 4 < 2 else 0, 'Pipes'); b.add('Pipe_Riser', xs - .1, b.D / 2 + .3, z - 2.95, 0, 'Pipes'); b.add('Pipe_Outlet', xs + 2 * L + .45, b.D / 2 + .32, 1.0, 180, 'Pipes')
ROWB = collections.defaultdict(list); [ROWB[b.half, b.row].append(b) for b in BLD if b.row >= 0]; YARD = []
for key, L in ROWB.items():
    L.sort(key=lambda b: b.u); f, back, _ = row(key[1]); vc = key[0] * (f + back) / 2
    for p, q in zip(L, L[1:]):
        g0, g1 = p.u + p.W / 2, q.u - q.W / 2
        if any(g0 - .2 < e < g1 + .2 for e in AVENUES + LANES) or g1 - g0 < 3.1 or any(z[0] < (g0 + g1) / 2 < z[2] and z[1] < vc < z[3] for z in ZONES.values()): continue
        YARD.append((g0, g1, vc)); c, w = (g0 + g1) / 2, g1 - g0
        if w > 5: at(pick(['Tree_Green', 'Tree_Plum', 'Tree_Rust']), c, vc + 1, 0, U(0, 360), 'Trees'); at('Shrub', c + w / 2 - 1.2, vc - 3, 0, U(0, 360), 'Trees'); at('Outhouse', c - w / 2 + 1.3, vc + 4.6, 0, 90, 'StreetProps', hide='Outhouses'); at('Bench_B', c, vc - 3.4, 0, 0)
        elif w > 3.6: at('Shrub', c, vc + 2, 0, U(0, 360), 'Trees'); at('WaterPump', c, vc - 2, 0, 0)

# external stairs up to roofs: on side walls that face an avenue or lane
STAIRS = []; hs = {11.2: 'A', 12.8: 'B', 13.6: 'C'}
for b in sorted((b for b in BLD if b.row >= 0 and b.H in hs), key=lambda b: (b.row, b.u)):
    for s in (-1, 1):
        ue = b.u + s * b.W / 2; rd = [e for e, w in [(a, 4.5) for a in AVENUES] + [(l, 2.25) for l in LANES] if abs(ue + s * w - e) < .1]
        if not rd or any(abs(b.v - q.v) < 60 and abs(b.u - q.u) < 40 for q in STAIRS) or any(abs(rd[0] - c[1]) < 1 and c[2] == b.row and c[0] == b.half for c in CROSS): continue
        loc = 1 if (s > 0) == (b.face == '-v') else -1; mb = b.i['bounds']
        if (mb[1][0] - b.W / 2 if loc > 0 else -mb[0][0] - b.W / 2) > .6: continue   # side carries pipes or gears
        b.add('Stair_' + hs[b.H], loc * (b.W / 2 + .02), 0, 0, 90 * loc, 'RoofRoutes', hide='External stairs'); STAIRS.append(b); break
# plank bridges tie roofs together over lanes where the decks nearly match
PL = 0
for l in LANES:
    for h in (1, -1):
        for k in range(2, 13, 3):
            f, back, _ = row(k); L = [b for b in BLD if b.half == h and b.row == k]; W_ = [b for b in L if abs(b.u + b.W / 2 + 2.25 - l) < .3]; E_ = [b for b in L if abs(b.u - b.W / 2 - 2.25 - l) < .3]
            if W_ and E_ and abs(W_[0].H - E_[0].H) < .9 and W_[0].i['bounds'] and PL < 14:
                v = h * (f + back) / 2 + 3; dz = E_[0].H - W_[0].H; x, y = warp(l, v); put('PlankBridge_5m', x, y, (W_[0].H + E_[0].H) / 2 + W_[0].z + .55, theta(l, v), 'RoofRoutes', ry=-math.degrees(math.atan2(dz, 4.9)), s=(1.0, 1, 1)); PL += 1

# ------------------------------------------------------------------ roofs
FOOT = {n: (i['bounds'][1][0] - i['bounds'][0][0], i['bounds'][1][1] - i['bounds'][0][1]) for n, i in M.items()}


class Roof:
    def __init__(s, b): s.b = b; s.g = [[abs(z - b.H) < .06 for z in r] for r in RM[b.m]]; s.ny, s.nx = len(s.g), len(s.g[0]); s.n = 0
    def free(s, x, y, w, d, pad=.35):
        a, c = (x - w / 2 - pad + s.b.W / 2) / .5, (x + w / 2 + pad + s.b.W / 2) / .5; e, f = (y - d / 2 - pad + s.b.D / 2) / .5, (y + d / 2 + pad + s.b.D / 2) / .5
        if a < 0 or e < 0 or c > s.nx or f > s.ny: return None
        cells = [(j, i) for j in range(int(e), min(s.ny, math.ceil(f))) for i in range(int(a), min(s.nx, math.ceil(c)))]; return cells if all(s.g[j][i] for j, i in cells) else None
    def put(s, m, rz=None, side=None, tries=40, dz=0.0, pad=.35, col='RoofProps', **k):
        w, d = FOOT[m]
        for _ in range(tries):
            r = rz if rz is not None else pick([0, 90, 180, 270]); ww, dd = (d, w) if r % 180 == 90 else (w, d); hx, hy = s.b.W / 2 - ww / 2 - .8, s.b.D / 2 - dd / 2 - .8
            if hx < 0 or hy < 0: continue
            x, y = U(-hx, hx), U(-hy, hy)
            if side == 'edge': (x, y) = pick([(pick([-1, 1]) * hx, y), (x, pick([-1, 1]) * hy)])
            if side == 'back': y = hy * U(.6, 1)
            c = s.free(x, y, ww, dd, pad)
            if c is None: continue
            for j, i in c: s.g[j][i] = False
            s.n += 1; return s.b.add(m, x, y, s.b.H + dz, r, col, **k)


crossed = {(c[0], c[2]) for c in CROSS}; RB = [(b, Roof(b)) for b in BLD if b.m not in ('Landmark_ClockTower',)]; RHOUSE = []; BUNK = []
RHN = [(b, r) for b, r in RB if b.m in ('Bld_A12', 'Bld_A08', 'Bld_A20') and b.row > 0]; rnd.shuffle(RHN)
for b, r in RHN:                                                            # four rooftop houses, one per quarter
    q = (b.u > 0, b.v > 0)
    if q in [t[1] for t in RHOUSE]: continue
    e = r.put('RoofHouse', rz=0, tries=300, use='roofhouse', col='Enterable', pad=.2)
    if e: RHOUSE.append((e, q))
for b, r in RB:
    if len(BUNK) < 9 and b.W >= 11 and b.row >= 1 and any(abs(abs(b.u - a) - 4.5 - b.W / 2) < .3 for a in AVENUES) and all(abs(b.u - q[0].u) + abs(b.v - q[0].v) > 55 for q in BUNK):
        e = r.put('Bunker_Construction', side='edge', tries=200, col='STATE_Bunkers_Construction')
        if e: put('Bunker_Finished', *e['loc'], e['rot'][2], 'STATE_Bunkers_Finished'); BUNK.append((b, e))
HT = {'WaterTank_A': 'Water tanks', 'WaterTank_B': 'Water tanks', 'Vent_A': 'Ventilation machinery', 'Vent_B': 'Ventilation machinery', 'Vent_C': 'Ventilation machinery', 'RoofMachine_A': 'Raised machinery', 'RoofMachine_B': 'Raised machinery', 'RoofMachine_C': 'Raised machinery', 'RoofShed': 'Storage sheds', 'RoofGarden_A': 'Rooftop gardens', 'RoofGarden_B': 'Rooftop gardens', 'Laundry_A': 'Hanging laundry', 'Laundry_B': 'Hanging laundry', 'Laundry_C': 'Hanging laundry', 'Statue_Lion': 'Stone decorations', 'Gargoyle': 'Stone decorations', 'Scaffold_Bay': 'Scaffolding',
      **{'Chimney_' + c: 'Chimneys' for c in 'ABCDE'}}
for n, (b, r) in enumerate(RB):
    big = pick([['WaterTank_A'], ['WaterTank_B'], ['RoofGarden_A'], ['RoofGarden_B'], ['RoofShed'], ['RoofMachine_A'], ['RoofMachine_B'], ['PigeonLoft'], ['Laundry_B'], ['Laundry_A']])[0]
    lst = [big, pick(['Laundry_A', 'Laundry_C', 'RoofMachine_C', 'Skylight', 'RoofGarden_A', 'RoofGarden_B', 'WaterTank_B', 'Vent_C']), 'Chimney_' + pick('ABCDE'), 'Vent_' + pick('ABC')]
    if b.W >= 15: lst += [pick(['RoofShed', 'WaterTank_A', 'Laundry_B', 'RoofMachine_B', 'RoofGarden_B']), 'Skylight', 'Chimney_' + pick('ABCDE')]
    if 'arehouse' in b.m or b.m == 'Story_Clinic': lst += ['Skylight', 'RoofMachine_A', 'Vent_C', 'Laundry_B' if 'Clinic' in b.m else 'RoofMachine_B']
    if b.m == 'ConstructionHouse': lst = ['BrickPile', 'TimberPile', 'Sacks', 'Crate_A']
    for m in lst: r.put(m, side='edge' if 'Chimney' in m or 'Vent' in m else ('back' if rnd.random() < .5 else None), hide=HT.get(m), pad=.45)
    if n % 6 == 0: r.put(pick(['Statue_Lion', 'Gargoyle']), side='edge', pad=.05, hide='Stone decorations')
    if n % 9 == 0: r.put('BirdNest', side='edge', pad=0)
    if n % 13 == 0: r.put('Weathervane', side='edge', pad=.05)
    if n % 11 == 5: r.put('Stool', pad=.1); r.put('Crate_C', pad=.1)
    if n % 14 == 3: r.put('Scaffold_Bay', side='back', hide='Scaffolding')
lt = [q for q in RB if q[0].half == 1 and q[0].row == 1 and -150 < q[0].u < -72]
[q[1].put('LooseTile', side='edge', pad=0, story='S02') for q in lt]
for i, (b, r) in enumerate(RB):                                            # smoke from a share of the chimneys
    if i % 9 == 4: put('SmokePlume', *b.loc(U(-2, 2), 4, b.H + 2.4), U(0, 360), 'FX', s=U(.7, 1.1))

exec(open(os.path.join(HERE, 'd5', 'sites.py')).read())
