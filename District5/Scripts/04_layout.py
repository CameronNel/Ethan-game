"""Places every model in District 5. Pure layout: writes Data/placements.json, which the Blender map, the FBX hand-over and the tests all read."""
import json, glob, os, math, random, collections
from d5.plan import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
M = {os.path.basename(p)[3:-5]: json.load(open(p)) for p in glob.glob(f'{ROOT}/Data/models/*.json')}
rnd = random.Random(5); OUT = []; NUM = collections.Counter(); BLD = []; ANC = []; HIDE = []
cosd, sind = lambda a: math.cos(math.radians(a)), lambda a: math.sin(math.radians(a))


def put(model, x, y, z, rz=0.0, col='StreetProps', rx=0.0, ry=0.0, s=1.0, **tag):
    assert model in M, model
    NUM[model] += 1; e = dict(id=f'{model}_{NUM[model]:03d}', model='SM_' + model, loc=[round(x, 3), round(y, 3), round(z, 3)], rot=[round(rx, 2), round(ry, 2), round(rz % 360, 2)], scale=s if isinstance(s, (int, float)) else list(s), col=col, **tag); OUT.append(e); return e


def at(model, u, v, dz=0.0, rz=0.0, col='StreetProps', free=False, **k):
    """place by street-plan coordinates; rz is relative to the local street direction"""
    x, y = warp(u, v); return put(model, x, y, height(v) + dz, (0 if free else theta(u, v)) + rz, col, **k)


class B:
    """a placed building; loc() turns its own coordinates into world ones"""
    def __init__(s, model, u, v, face, id_=None, col='Buildings', rz=None, z=None, **tag):
        s.m = model; s.i = M[model]; s.W, s.D, s.H = s.i['W'], s.i['D'], s.i['H']; s.u, s.v = u, v; s.x, s.y = warp(u, v)
        s.rz = theta(u, v) + {'-v': 0, '+v': 180, '+u': 90, '-u': 270}[face] if rz is None else rz
        fv = v + {'-v': -s.D / 2, '+v': s.D / 2}.get(face, 0); s.z = height(fv) if z is None else z; s.face = face; s.k = s.i['sockets'] or {}
        s.e = put(model, s.x, s.y, s.z, s.rz, col, **tag); s.id = s.e['id']; s.used = []; BLD.append(s)
    def loc(s, x, y, z=0.0): c, n = cosd(s.rz), sind(s.rz); return s.x + c * x - n * y, s.y + n * x + c * y, s.z + z
    def add(me, model, x, y, z=0.0, rz=0.0, col='StreetProps', **k): return put(model, *me.loc(x, y, z), me.rz + rz, col, **k)
    def corners(s, g=0.0): return [s.loc(a * (s.W / 2 + g), b * (s.D / 2 + g))[:2] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


# ------------------------------------------------------------------ terraces
STD = {n: M[n] for n in M if n.startswith('Bld_A')}; BYW = collections.defaultdict(list); [BYW[i['W']].append(n) for n, i in STD.items()]
ends = [n for n in ('Bld_A01', 'Bld_A04', 'Bld_A21')]                       # flat 12.8 m decks right up to the side walls


def ext(n):                                                                 # pipes and gears that stick out past the usual cornice
    i = M[n]; return max(0, -i['bounds'][0][0] - i['W'] / 2 - .45), max(0, i['bounds'][1][0] - i['W'] / 2 - .45)


def target(u, v): return 12.65 + .85 * math.sin(u / 47 + 1.1) * math.cos(v / 39 - .6) + .5 * math.sin(u / 21 - v / 28)


def near(u, v, r): return [b for b in BLD if abs(b.u - u) < r and abs(b.v - v) < r]


def choose(w, u, v, face):
    z = height(v); best = None
    for n in BYW[w]:
        c = abs(M[n]['H'] - target(u, v)) * .9 + rnd.random() * .7
        for b in near(u, v, 70):
            d = math.hypot(b.u - u, b.v - v)
            if b.m == n: c += 3.2 * (1 - d / 100) + (3 if d < 30 else 0)
            if abs(b.u - u) - (b.W + w) / 2 < 6 and abs(b.v - v) < 23 and abs(b.H + b.z - M[n]['H'] - z) > 1.25: c += 6
        if best is None or c < best[0]: best = (c, n)
    return best[1]


def fit(L):
    """widths and the leftover to share out as gaps"""
    best = None
    for _ in range(400):
        ws = []; rest = L
        while True:
            opt = [w for w in (9, 11, 13, 15, 18) if w <= rest + 1e-6]
            if not opt: break
            w = rnd.choice(opt); ws.append(w); rest -= w + 1.0
        gap = (L - sum(ws)) / max(1, len(ws) - 1); c = abs(gap - 1.7) + (.6 if len(set(ws)) < len(ws) else 0) + (5 if gap < .9 else 0)
        if best is None or c < best[0]: best = (c, ws)
    return best[1]


PINS = collections.defaultdict(list)                                        # (half, row) -> [(u, model, collection, tags)]
def pin(h, k, u, model, col='Buildings', **tag): PINS[h, k].append((u, model, col, tag))


def edge(h, k, a, side): m = ends[(k + AVENUES.index(a) + (side > 0)) % 3]; pin(h, k, a + side * (4.5 + M[m]['W'] / 2), m); return m


# story buildings, shops and homes -------------------------------------------------------------
N, S_ = 1, -1; SHOP = {}; HOME = []
pin(N, 2, -146, 'Story_MedicalShop', 'Story', story='S04'); pin(N, 1, -163, 'ConstructionHouse', 'Story', story='S03'); pin(N, 0, 65.5, 'Story_LastCoin', 'Story', story='S20'); pin(N, 5, -98, 'Story_BoyHome', 'Story', story='BOY_HOME')
pin(S_, 5, -158, 'Story_OldMasterHouse', 'Story', story='S21'); pin(S_, 8, 96, 'Story_SickGirlHome', 'Story', story='S22'); pin(S_, 3, 78, 'Story_AssistantHouse', 'Story', story='S24'); pin(S_, 2, 137, 'Story_TransportOffice', 'Story', story='S24')
shops = [(N, 2, -60, 'E', 'Apothecary', 'Bottle', 'Herbs'), (N, 2, -45.5, 'A', 'HearthAndCrust', 'Loaf', 'Bread'), (N, 2, -34.3, 'C', 'Lampwright', 'Gear', 'Lamps'), (N, 2, 12.4, 'A', 'Bootmaker', 'Boot', 'Cloth'), (N, 2, 24, 'C', 'Glazier', 'Bottle', 'Pots'),
         (S_, 0, -60, 'E', 'Fishmonger', 'Fish', 'Goods'), (S_, 0, -44, 'A', 'TeaAndSpice', 'Bottle', 'Herbs'), (S_, 0, -30, 'C', 'Bookbinder', 'Key', 'Books'), (S_, 0, 2.5, 'E', 'Clockmaker', 'Clock', 'Gears'), (S_, 0, 19, 'D', 'Draper', 'Boot', 'Cloth'), (S_, 0, 34, 'B', 'Ironmonger', 'Key', 'Gears')]
for h, k, u, t, sign, hs, use in shops: pin(h, k, u, 'Enter_Shop_' + t, 'Enterable', use='shop', sign=sign, hang=hs, goods=use)
for h, k, u, t in ((N, 4, -160, 'A'), (N, 3, 66, 'B'), (N, 6, -40, 'C'), (N, 5, 84, 'D'), (N, 1, 136, 'A'), (S_, 2, -166, 'C'), (S_, 4, -45, 'C'), (S_, 3, 22, 'D'), (S_, 6, 82, 'A'), (S_, 7, -98, 'B')): pin(h, k, u, 'Enter_Home_' + t, 'Enterable', use='home')
# roof crossings: matching decks on both sides of the avenues and of the canal
CROSS = []
for h, a, ks in ((N, -130, (4, 7, 10)), (S_, -130, (1, 4, 7, 10)), (N, -10, (5, 8, 11)), (S_, -10, (2, 5, 8, 11)), (N, 110, (1, 4, 7, 10)), (S_, 110, (1, 4))):
    for j, k in enumerate(ks): edge(h, k, a, -1); edge(h, k, a, 1); CROSS.append((h, a, k, 'arch' if (j + AVENUES.index(a)) % 2 == 0 else 'gantry'))
pin(N, 1, -118, 'Bld_A08'); pin(N, 1, -140, 'Bld_A01')                        # the big jump of the opening race: flat decks, 0.8 m drop to the west
pin(N, 0, -146.10, 'Bld_A04')                                               # level step from the quay row up to the race's landing roof
VIAD = (-96.0, 82.0)
for u in VIAD:
    for h in (N, S_): pin(h, 0, u, 'Bld_A04' if h > 0 else 'Bld_A01')


def cut(u0, u1, v0, v1):
    segs = [(u0, u1)]
    for a, b, c, d in ZONES.values():
        if v1 > b + .01 and v0 < d - .01: segs = [q for s, t in segs for q in ((s, min(t, a)), (max(s, c), t)) if q[1] - q[0] > 8.9]
    return segs


order = sorted(((h, k) for h in (N, S_) for k in range(ROWS)), key=lambda q: (q[1], -q[0]))
for h, k in order:
    f, back, face = row(k); vc = h * (f + back) / 2; fc = ('-v' if face * h < 0 else '+v')
    v0, v1 = sorted((h * f, h * back))
    for (bu0, bu1) in BLOCKS:
        for u0, u1 in cut(bu0, bu1, v0, v1):
            P = sorted(p for p in PINS[h, k] if u0 - .5 <= p[0] <= u1 + .5); cur = u0; todo = []
            for u, m, col, tag in P: w = M[m]['W']; todo.append((cur, u - w / 2, True)); todo.append((u, m, col, tag)); cur = u + w / 2
            todo.append((cur, u1, False)); first = True
            for i, t in enumerate(todo):
                if len(t) == 4:
                    u, m, col, tag = t; b = B(m, u, vc, fc, col=col, **{q: w for q, w in tag.items() if q in ('story', 'use')}); b.tag = tag; b.row, b.half = k, h
            for i, t in enumerate(todo):
                if len(t) != 3: continue
                a, c = t[0], t[1]; lp, rp = i > 0, i < len(todo) - 1            # is there a pinned neighbour on either side
                L = c - a - (1.1 if lp else 0) - (1.1 if rp else 0)
                if L < 9: continue
                ws = fit(L); n = len(ws); slots = n - 1 + lp + rp; g = (L - sum(ws)) / max(1, slots); gs = [g] * (n - 1)
                x = a + (1.1 + g if lp else 0)
                for j in range(0, len(gs) - 1, 2): q = rnd.uniform(-1, 1) * max(0, min(gs[j] - .95, 2.9 - gs[j])); gs[j] += q; gs[j + 1] -= q
                for j, w in enumerate(ws):
                    if k == ROWS - 1 and max(abs(warp(x + q, h * f)[1]) for q in (0, w)) > SIDE - 4.4: x += w + (gs[j] if j < len(gs) else 0); continue   # the wall is too close here: gardens instead
                    b = B(choose(w, x + w / 2, vc, fc), x + w / 2, vc, fc); b.tag = {}; b.row, b.half = k, h; x += w + (gs[j] if j < len(gs) else 0)


def special(m, u, v, face, col='Story', half=None, **tag): b = B(m, u, v, face, col=col, **{k: w for k, w in tag.items() if k in ('story', 'use')}); b.tag = tag; b.row, b.half = -1, 1 if v > 0 else -1; return b


clinic = special('Story_Clinic', -217.5, 23.0, '-v', story='S06'); special('Bld_A05', -198.6, 21.5, '-v', 'Buildings')
house = special('Landmark_ClockworkHouse', -21.0, 54.6, '+u', 'Landmarks'); tower = special('Landmark_ClockTower', -.6, 52.6, '-v', 'Landmarks')
for u, v, f, t, sign, hs, use in ((-61.25, 21, '+u', 'B', 'Chandler', 'Key', 'Lamps'), (-61.25, 35.7, '+u', 'D', 'Pipewright', 'Gear', 'Gears'), (21.5, 21, '-u', 'D', 'TinkerAndSpring', 'Gear', 'Gears'), (21.5, 35.7, '-u', 'B', 'Cooper', 'Key', 'Goods')): special('Enter_Shop_' + t, u, v, f, 'Enterable', use='shop', sign=sign, hang=hs, goods=use)
smug = special('Story_SmugglerWarehouse', 128.0, -158, '+v', story='S23'); conf = special('Story_ConfiscatedWarehouse', 156.0, -159, '+v', story='S23'); depot = special('Story_CollectionDepot', 183.0, -157, '+v', story='S25')
for u, v, f, t in ((207.0, -158, '+v', 'B'), (232.0, -157, '+v', 'A'), (227, -182, '-v', 'A'), (225.5, -209, '+v', 'B'), (135.0, -233, '+v', 'A'), (161.0, -232.5, '+v', 'B'), (187.0, -230.5, '+v', 'A'), (212.0, -230.5, '+v', 'B'), (127, -182, '-v', 'A'), (152, -183, '-v', 'B'), (177, -182, '-v', 'A'), (202, -183, '-v', 'B'), (125.5, -209, '+v', 'B'), (150.5, -208, '+v', 'A'), (175.5, -209, '+v', 'B'), (200.5, -208, '+v', 'A')): special('Bld_Warehouse_' + t, u, v, f, 'Buildings')


# second pass: with every neighbour known, swap any terrace that would leave a roof more than a jump away
def deck(b, n=None): return (M[n]['H'] if n else b.H) + b.z
def around(b):                                                              # edge-to-edge gaps, in street-plan metres
    out = []
    for q in BLD:
        if q is b or abs(q.u - b.u) > 26 or abs(q.v - b.v) > 26 or q.m == 'Landmark_ClockTower': continue
        gu, gv = abs(q.u - b.u) - (b.W + q.W) / 2, abs(q.v - b.v) - (b.D + q.D) / 2
        if max(gu, gv) < 5.1 and min(gu, gv) < -2.5: out.append((q, max(gu, gv)))
    return out
EASY = lambda g: 1.2 if g < 3.2 else .65                                    # height step that is still comfortable across a gap of g metres, parapets included
def links(b, n=None): return sum(abs(deck(b, n) - deck(q)) < EASY(g) for q, g in around(b))
SWAP = 0
for _ in range(4):
    for b in BLD:
        if b.row < 0 or b.m not in STD or any(p[0] == b.u for p in PINS[b.half, b.row]): continue
        A_ = around(b)
        if links(b) >= min(3, len(A_)) and all(links(q) >= 2 for q, _g in A_): continue
        best = max(BYW[b.W], key=lambda n: 3 * min(3, links(b, n)) + sum(min(2, sum(abs((deck(b, n) if w is b else deck(w)) - deck(q)) < EASY(_g) for w, _g in around(q))) for q, _h in A_) + .8 * (n == b.m) - .6 * sum(q.m == n for q in near(b.u, b.v, 30)))
        if best != b.m: b.m = best; b.i = M[best]; b.H = b.i['H']; b.k = b.i['sockets'] or {}; NUM[best] += 1; b.id = f'{best}_{NUM[best]:03d}'; b.e.update(id=b.id, model='SM_' + best); SWAP += 1
print('terraces swapped for reachability:', SWAP, '| roofs with fewer than 2 easy links:', [(b.id, links(b)) for b in BLD if links(b) < 2])
S = {b.m: b for b in BLD if b.m.startswith(('Story', 'Land', 'Constr'))}
shopsB = [b for b in BLD if b.tag.get('use') == 'shop']; homesB = [b for b in BLD if b.tag.get('use') == 'home']
exec(open(os.path.join(HERE, 'd5', 'dress.py')).read())
# moss grows in damp corners: drop any flat patch that ended up out in the open street
def edge_dist(x, y): return min(math.hypot(max(abs(c * (x - b.x) + s_ * (y - b.y)) - b.W / 2, 0), max(abs(-s_ * (x - b.x) + c * (y - b.y)) - b.D / 2, 0)) for b in near2(x, y) for c, s_ in [(math.cos(math.radians(b.rz)), math.sin(math.radians(b.rz)))]) if near2(x, y) else 99
def near2(x, y): return [b for b in BLD if abs(b.x - x) < 25 and abs(b.y - y) < 25]
n0 = len(OUT); OUT = [e for e in OUT if not ('Decal_Moss' in e['model'] and abs(e['rot'][0]) < 1 and e['loc'][2] < 3 and edge_dist(*e['loc'][:2]) > .9)]; print('moss patches removed from open streets:', n0 - len(OUT))
json.dump(dict(placements=OUT, buildings=[dict(id=b.id, model='SM_' + b.m, u=b.u, v=b.v, x=b.x, y=b.y, z=b.z, rz=b.rz, W=b.W, D=b.D, H=b.H, row=b.row, half=b.half, basement=bool(b.i.get('basement')), interior=bool(b.i.get('interior'))) for b in BLD], anchors=ANC, hiding=HIDE, crossings=CROSS), open(f'{ROOT}/Data/placements.json', 'w'), indent=0)
print('placements', len(OUT), 'buildings', len(BLD), 'shops', len(shopsB), 'homes', len(homesB), 'anchors', len(ANC)); print(collections.Counter(e['col'] for e in OUT))
used = {e['model'] for e in OUT}; print('unused:', sorted(n for n in M if 'SM_' + n not in used))
