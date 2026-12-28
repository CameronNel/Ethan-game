"""Building designs. Roof decks sit at 12.0-14.4 m so neighbours stay within one jump."""
from .arch import *
from .registry import asset, ASSETS

G_, R_, B_, K_, C_ = 'WoodPainted_Green', 'WoodPainted_Red', 'WoodPainted_Blue', 'WoodPainted_Black', 'WoodPainted_Cream'
AW = {'red': ('Fabric_Red', 'Fabric'), 'green': ('Fabric_Green', 'Fabric'), 'ochre': ('Fabric_Ochre', 'Fabric'), 'blue': ('Fabric_Blue', 'Fabric'), 'plain': ('Fabric_Green', 'Fabric_Green')}
Dp = 13.0


def d(W, H, floors, w0, w1, win, roof, **k):
    return dict(W=W, D=Dp, H=H, floors=floors, wall0=w0, wall1=w1, win=win, roof=roof, **k)


STD = {
 # tall terraces, shops, half-timber houses and workshops. front = which of the fifteen shopfronts; ivy = (side, x, top); rock = rough-faced ground floor
 'Bld_A01': d(11, 12.8, 4, 'Ashlar', 'Plaster', ['SashArch', 'Sash', 'Sash'], 'flat', shop=1, front=0, shopmat=G_, awning=AW['green'], balcony={(0, 1): 0}, gears=[(3, 9.5, 8.6, 1.1, 'Brass')]),
 'Bld_A02': d(13, 13.6, 4, 'AshlarWarm', 'PlasterOchre', ['RoundFan', 'CasementShutter', 'Sash'], 'half', shop=1, front=1, shopmat=R_, timber=1, awning=AW['red'], steam=[(1, 2.5, .26, 'Copper')], chim=2),
 'Bld_A03': d(9, 12.0, 4, 'Brick', 'Brick', ['SashArch', 'SashArch', 'SashArch'], 'mansard', drop=1.7, door='Panel', shopmat=B_, chim=0, roofmat='StoneTileRust', trim='Trim', ivy=[(0, 8.2, 8.5)]),
 'Bld_A04': d(15, 12.8, 4, 'Ashlar', 'BrickOchre', ['Hooded', 'Sash', 'SashArch'], 'dome', shop=1, front=4, shopmat=K_, dome_r=2.6, corn='heavy', gears=[(1, 9.8, 8.4, 1.3, 'Copper')], steam=[(1, 2.0, .3, 'Copper')]),
 'Bld_A05': d(11, 12.8, 4, 'Rubble', 'Plaster', ['Leaded', 'Leaded', 'Leaded'], 'gable', drop=.9, timber=2, jetty=.45, shopmat=G_, corn='simple', quoin=False, door='Arched', boxes=.4, roofmat='Slate', ivy=[(1, 6, 7.5)]),
 'Bld_A06': d(13, 12.0, 3, 'BrickSoot', 'BrickSoot', ['Industrial', 'Industrial'], 'saw', ww=1.7, wh=2.3, bay=2.9, gf=4.4, door='Double', door_w=1.9, win0='Industrial', shopmat=K_, chim=3, steam=[(3, 3.0, .32, 'Rust')], corn='simple'),
 'Bld_A07': d(9, 13.6, 4, 'AshlarWarm', 'PlasterRose', ['CasementShutter', 'CasementShutter', 'Attic'], 'steps', shop=1, front=2, shopmat=B_, awning=AW['blue'], balcony={(1, 1): 1}, boxes=.3, roofmat='StoneTileRust'),
 'Bld_A08': d(15, 13.6, 4, 'Ashlar', 'AshlarWarm', ['RoundFan', 'Hooded', 'Sash'], 'flat', door='Double', door_w=1.7, balcony={(0, 2): 4, (0, 1): 4, (0, 3): 4}, shopmat=G_, corn='heavy', par='AshlarWarm', rock=.02),
 'Bld_A09': d(11, 12.0, 4, 'Rubble', 'PlasterSage', ['CasementShutter', 'Leaded', 'Leaded'], 'gablefront', gf=3.6, drop=.9, timber=1, shopmat=R_, corn='simple', boxes=.4, chim=1, oriel=(0, 1), roofmat='Slate', ivy=[(0, .9, 6.5), (3, 4, 8)]),
 'Bld_A10': d(13, 12.8, 4, 'Ashlar', 'Brick', ['Lancets', 'SashArch', 'SashArch'], 'mansard', drop=1.8, shop=1, front=6, shopmat=G_, awning=AW['green'], balcony={(0, 0): 2, (0, 3): 2}, chim=2, gears=[(3, 9.4, 7.6, 1.0, 'Copper')]),
 'Bld_A11': d(9, 12.0, 4, 'Rubble', 'Plaster', ['Sash', 'Sash', 'Attic'], 'hip', gf=3.6, drop=.9, shopmat=B_, door='Plank', corn='simple', boxes=.4, ivy=[(0, 7.9, 9.5)]),
 'Bld_A12': d(18, 12.8, 4, 'AshlarDark', 'BrickOchre', ['SashArch', 'Sash', 'Sash'], 'flat', shop=1, front=13, shopmat=R_, awning=AW['ochre'], balcony={(0, 1): 6, (0, 5): 6}, steam=[(1, 2.4, .3, 'Rust')], chim=2, roofmat='Slate'),
 'Bld_A13': d(13, 14.4, 5, 'Ashlar', 'PlasterGrey', ['Hooded', 'RoundFan', 'Sash', 'Oculus'], 'flat', gf=3.9, shop=1, front=3, shopmat=B_, corn='heavy', wh=1.55, balcony={(0, 1): 3, (0, 2): 3, (1, 0): 0}, gears=[(3, 9.6, 9.6, 1.2, 'Brass')], roofmat='StoneTileRust'),
 'Bld_A14': d(11, 13.6, 4, 'BrickSoot', 'Brick', ['Industrial', 'SashArch', 'SashArch'], 'barrel', ww=1.4, shop=1, front=11, shopmat=G_, door='Studded', steam=[(1, 2.6, .28, 'Copper')], corn='simple'),
 'Bld_A15': d(9, 12.8, 4, 'Ashlar', 'PlasterOchre', ['Sash', 'CasementShutter', 'Sash'], 'half', shop=1, front=8, shopmat=R_, timber=1, awning=AW['red'], boxes=.3, roofmat='Slate'),
 'Bld_A16': d(15, 12.0, 4, 'Rubble', 'Plaster', ['Leaded', 'Leaded', 'Leaded'], 'gable', gf=3.8, drop=.9, timber=2, jetty=.5, shop=1, front=5, shopmat=K_, corn='simple', quoin=False, chim=1, boxes=.4, roofmat='StoneTileRust'),
 'Bld_A17': d(11, 14.4, 5, 'AshlarWarm', 'Ashlar', ['RoundFan', 'RoundFan', 'Sash', 'Sash'], 'steps', gf=3.9, wh=1.55, door='Double', door_w=1.7, balcony={(1, 1): 4, (0, 1): 4}, shopmat=B_, corn='heavy', roofmat='Flagstone', rock=.018),
 'Bld_A18': d(13, 12.8, 4, 'Rubble', 'PlasterRose', ['Lattice', 'Lattice', 'Lattice'], 'hanok', drop=.9, shop=1, front=12, shopmat=G_, door='Lattice', corn='simple', balcony={(0, 1): 5, (0, 2): 5}, boxes=.3, roofmat='Slate'),
 'Bld_A19': d(9, 13.6, 5, 'BrickOchre', 'BrickOchre', ['Sash', 'Sash', 'Sash', 'Barred'], 'flat', gf=3.7, wh=1.5, shopmat=R_, door='Panel', chim=0, balcony={(0, 0): 7}, gears=[(1, 9.8, 7.5, .9, 'Brass')], ivy=[(3, 9, 8.5)]),
 'Bld_A20': d(15, 13.6, 4, 'Ashlar', 'PlasterSage', ['Sash', 'CasementShutter', 'CasementShutter'], 'mansard', drop=1.8, shop=1, front=14, shopmat=G_, awning=AW['green'], chim=0, oriel=(0, 1), roofmat='StoneTileRust'),
 'Bld_A21': d(11, 12.8, 4, 'Brick', 'PlasterGrey', ['SashArch', 'SashArch', 'Attic'], 'dome', dome_r=2.2, dome_mat='Verdigris', shopmat=B_, steam=[(3, 2.2, .26, 'Copper')], gears=[(1, 9.6, 8.6, 1.0, 'Brass')]),
 'Bld_A22': d(13, 12.8, 4, 'AshlarDark', 'Rubble', ['Barred', 'SashArch', 'Sash'], 'hip', drop=.9, shopmat=R_, door='Studded', corn='simple', chim=1, roofmat='StoneTileRust', rock=.025, ivy=[(0, 11.8, 9), (2, 3, 10)]),
 'Bld_A23': d(9, 12.0, 4, 'Ashlar', 'BrickSoot', ['Hooded', 'Sash', 'Sash'], 'flat', gf=3.7, wh=1.6, shop=1, front=9, shopmat=G_, awning=AW['ochre'], chim=2),
 'Bld_A24': d(18, 12.8, 4, 'Ashlar', 'Plaster', ['RoundFan', 'Sash', 'Sash'], 'half', shop=1, front=10, shopmat=B_, timber=1, awning=AW['blue'], balcony={(0, 4): 0, (0, 5): 0}, steam=[(3, 2.4, .3, 'Copper')], gears=[(1, 9.4, 8.5, 1.3, 'Brass')], chim=2, roofmat='StoneTileRust'),
}


def register(name, sp, cat='Architecture/Buildings', **meta):
    def fn(b):
        return building(b, dict(sp))
    ASSETS['SM_' + name] = dict(cat=cat, fn=fn, W=sp['W'], D=sp['D'], H=sp['H'], kind='building', **meta)


for n, sp in STD.items():
    register(n, sp)

# walk-in versions: same outside language, real ground-floor room
ENT = {'Shop_A': ('Bld_A01', 'shop'), 'Shop_B': ('Bld_A02', 'shop'), 'Shop_C': ('Bld_A07', 'shop'), 'Shop_D': ('Bld_A13', 'shop'), 'Shop_E': ('Bld_A16', 'shop'),
       'Home_A': ('Bld_A05', 'home'), 'Home_B': ('Bld_A11', 'home'), 'Home_C': ('Bld_A19', 'home'), 'Home_D': ('Bld_A22', 'home')}
EF = dict(Shop_E=7)
for n, (src, use) in ENT.items():
    sp = dict(STD[src], interior=True, lit=.5, **({'front': EF[n]} if n in EF else {}))
    register('Enter_' + n, sp, 'Architecture/Enterable', use=use, interior=True)
