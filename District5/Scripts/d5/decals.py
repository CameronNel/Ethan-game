"""Thin overlay meshes for weathering and small stories. Lie flat in XY, 6 mm above the surface (wall decals: rotate 90 about X)."""
from .infra import *
DE = 'Props/Decals'
DN = ['Damp_A', 'Damp_B', 'RustStain', 'Soot', 'Moss_A', 'Moss_B', 'Mud', 'Puddle_A', 'Puddle_B', 'WagonTracks', 'Crack_A', 'Crack_B', 'Chalk_Sun', 'Chalk_Hopscotch', 'Chalk_Creature', 'Poster_Permit', 'Poster_Airship', 'Poster_Missing', 'PawPrints', 'HeightMarks', 'Leak', 'InkStain', 'CrystalResidue', 'Scratches', 'TrampledFlowers', 'Restricted']


def stain(b, w, h, m, z=.006): b.add([(-w / 2, -h / 2, z), (w / 2, -h / 2, z), (w / 2, h / 2, z), (-w / 2, h / 2, z)], [(0, 1, 2, 3)], m, uvs=[[(0, 0), (1, 0), (1, 1), (0, 1)]])


def stroke(b, pts, w, m, z=.006, close=False):
    P = [Vector((p[0], p[1])) for p in pts]; P = P + [P[0]] if close else P
    for p, q in zip(P, P[1:]): d = (q - p); n = Vector((-d.y, d.x)).normalized() * w / 2; e = d.normalized() * w * .3; b.quad((p.x - n.x - e.x, p.y - n.y - e.y, z), (q.x - n.x + e.x, q.y - n.y + e.y, z), (q.x + n.x + e.x, q.y + n.y + e.y, z), (p.x + n.x - e.x, p.y + n.y - e.y, z), m)


@variants(DE, ['SM_Decal_' + n for n in DN], grime=0)
def decal(b, i):
    r = b.rnd; n = DN[i]
    simple = dict(Damp_A=(1.6, 2.2, 'Decal_Damp'), Damp_B=(2.6, 1.2, 'Decal_Damp'), RustStain=(.6, 1.8, 'Decal_Rust'), Soot=(1.8, 1.8, 'Decal_Soot'), Moss_A=(1.6, 1.2, 'Decal_Moss'), Moss_B=(3.0, .7, 'Decal_Moss'), Mud=(2.6, 1.8, 'Decal_Mud'), Puddle_A=(2.4, 1.7, 'Puddle'), Puddle_B=(3.8, 2.2, 'Puddle'), InkStain=(.5, .4, 'Decal_Ink'), CrystalResidue=(.9, .7, 'Decal_Residue'), Leak=(.9, 2.6, 'Decal_Damp'))
    if n in simple: stain(b, *simple[n]); return
    circ = lambda x, y, q, k=14: [(x + q * math.cos(a), y + q * math.sin(a)) for a in np.linspace(0, 2 * PI, k + 1)[:-1]]
    if n == 'WagonTracks':
        for s in (-.8, .8): [stain_at(b, x, s + .05 * math.sin(x), 2.4, .3, 'Decal_Mud') for x in np.arange(-3.6, 3.7, .6)]
    elif n.startswith('Crack'):
        def cr(p, a, L, w):
            for _ in range(int(L / .12)): q = (p[0] + .12 * math.cos(a), p[1] + .12 * math.sin(a)); stroke(b, [p, q], w, 'Black'); p = q; a += r.uniform(-.55, .55); w = max(.003, w * .9); (cr(p, a + r.choice([-.9, .9]), L * .4, w * .7) if r.random() < .16 and L > .5 else None)
        for k in range(1 if n[-1] == 'A' else 3): cr((0, 0), k * 2.1 + .4, 1.4, .018)
    elif n == 'Chalk_Sun': stroke(b, circ(0, 0, .3), .03, 'Chalk', close=True); [stroke(b, [(.38 * math.cos(a), .38 * math.sin(a)), (.58 * math.cos(a), .58 * math.sin(a))], .03, 'Chalk') for a in np.linspace(0, 2 * PI, 10)[:-1]]; stroke(b, [(-.12, -.05), (0, -.12), (.12, -.05)], .025, 'Chalk_Pink'); [stroke(b, circ(s * .1, .08, .025, 6), .02, 'Chalk_Blue', close=True) for s in (-1, 1)]
    elif n == 'Chalk_Hopscotch':
        y = 0
        for k in range(6):
            for x in ((0,) if k % 2 == 0 else (-.25, .25)): stroke(b, [(x - .24, y), (x + .24, y), (x + .24, y + .46), (x - .24, y + .46)], .025, ['Chalk', 'Chalk_Pink', 'Chalk_Blue'][k % 3], close=True)
            y += .48
    elif n == 'Chalk_Creature': stroke(b, [(-.6, 0), (-.4, .25), (.1, .3), (.45, .2), (.7, .35), (.62, .1), (.4, 0), (.3, -.25), (.2, 0), (-.2, 0), (-.3, -.25), (-.4, 0)], .03, 'Chalk_Blue', close=True); [stroke(b, [(-.15 + k * .15, .3), (-.08 + k * .15, .45), (0 + k * .15, .3)], .025, 'Chalk_Pink') for k in range(3)]; stroke(b, circ(.52, .2, .025, 6), .02, 'Chalk', close=True)
    elif n.startswith('Poster') or n == 'Restricted':
        w, h = (.6, .85) if n != 'Restricted' else (.9, .5); b.add([(-w / 2, -h / 2, .008), (w / 2, -h / 2, .008), (w / 2, h / 2, .008), (-w / 2, h / 2, .008)], [(0, 1, 2, 3)], 'Paper')
        with b.at(T(0, h * .33 if n != 'Restricted' else .1, .012), R(-90, 'X')): b.text(dict(Poster_Permit='PERMITS', Poster_Airship='SKY FREIGHT', Poster_Missing='MISSING', Restricted='NO CIVILIANS')[n], .12 if n != 'Restricted' else .13, .002, 'SignRed')
        if n == 'Poster_Airship': b.poly([(.2 * math.cos(a), .02 + .08 * math.sin(a), .012) for a in np.linspace(0, 2 * PI, 17)[:-1]], 'Fish_Blue'); b.box((0, -.09, .012), (.16, .03, .002), 'Black')
        elif n == 'Poster_Missing': b.poly([(.1 * math.cos(a), .03 + .13 * math.sin(a), .012) for a in np.linspace(0, 2 * PI, 15)[:-1]], 'Soil')
        [b.box((0, (-.14 - k * .06) if n != 'Restricted' else (-.06 - k * .06), .012), (w * .7 * r.uniform(.7, 1), .014, .001), 'Black') for k in range(4 if n != 'Restricted' else 2)]
    elif n == 'PawPrints':
        for k in range(7): x, y = k * .38, (.09 if k % 2 else -.09); b.poly([(*p, .006) for p in circ(x, y, .04, 9)], 'Decal_Mud'); [b.poly([(*p, .006) for p in circ(x + .055, y + q, .016, 7)], 'Decal_Mud') for q in (-.035, 0, .035)]
    elif n == 'HeightMarks': [stroke(b, [(-.1, .7 + k * .13 + r.uniform(-.02, .02)), (.1, .7 + k * .13)], .012, ['Black', 'SignRed'][k % 2]) for k in range(6)]
    elif n == 'Scratches': [stroke(b, [(x, -.3 + r.uniform(-.1, .1)), (x + .06, .3 + r.uniform(-.1, .1))], .008, 'Black') for x in np.arange(-.15, .2, .07)]
    else: leaves(b, (0, 0, .02), (.8, .6, .012), 70, .12, 'Leaf_Green'); leaves(b, (0, 0, .025), (.8, .6, .012), 45, .07, 'Petal_Red'); leaves(b, (0, 0, .025), (.7, .6, .012), 25, .07, 'Petal_Cream')


def stain_at(b, x, y, w, h, m):
    with b.at(T(x, y, 0)): stain(b, w, h, m)
