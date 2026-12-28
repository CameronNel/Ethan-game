from .core import TILE
_t = dict(Ashlar=4, Rubble=3, Brick=2, Plaster=4, Trim=2, CanalStone=4, Cobble=3, Flagstone=4, Dirt=4, Slate=2, StoneTile=3, Planks=2, Wood=2, IronPlate=4, Iron=2, Rust=2, Steel=2, Brass=2, Copper=2, Fabric=1, Crystal=1)
_m = dict(AshlarWarm='Ashlar', AshlarDark='Ashlar', BrickOchre='Brick', BrickSoot='Brick', PlasterOchre='Plaster', PlasterGrey='Plaster', PlasterRose='Plaster', PlasterSage='Plaster', TrimDark='Trim', CobbleWarm='Cobble',
          StoneTileRust='StoneTile', WoodPlank='Planks', WoodDark='Wood', WoodPale='Planks', WoodPainted_Green='Planks', WoodPainted_Red='Planks', WoodPainted_Blue='Planks', Fabric_Red='Fabric', Fabric_Green='Fabric',
          Fabric_Ochre='Fabric', Fabric_Blue='Fabric', Leather='Fabric')
TILE.update(_t); TILE.update({k: _t[v] for k, v in _m.items()})
TILE.update(Glass_Lit=1, Glass_Dark=1)
TILE.update({k: 1 for k in ('Decal_Damp', 'Decal_Rust', 'Decal_Soot', 'Decal_Moss', 'Decal_Mud', 'Decal_Residue', 'Decal_Ink', 'Puddle')}); TILE.update(Hull_Canvas=2)
