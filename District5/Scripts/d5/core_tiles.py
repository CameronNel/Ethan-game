"""Metres covered by one repeat of each surface: the real size of the scan, except thin wood and cloth, which are stretched slightly."""
from .core import TILE, GRAIN
TILE.update(Ashlar=2.4, AshlarWarm=3, AshlarDark=2.4, Rubble=2, Brick=1.6, BrickOchre=.8, BrickSoot=1.4, BrickRed=2.4, Plaster=1.6, PlasterIn=1.6, PlasterOchre=2, PlasterGrey=1.8, PlasterRose=2, PlasterSage=1.6, Trim=3, TrimDark=2, StoneBlock=2, StoneBlockWarm=2, StoneBlockDark=2, CanalStone=2.4,
            Cobble=2, CobbleWarm=2, Flagstone=2.6, Paver=1.8, Dirt=1.8, Slate=2.4, StoneTile=1.8, StoneTileRust=2.6, SlateTile=2, ClayTile=2.2, RoofSlab=2, Moss=2, WoodPlank=1.8, WoodDark=.9, WoodPale=.9, WoodFine=.8, Fascia=1.6, IronPlate=2, Iron=1, Rust=1.25, Steel=1, Brass=1, Copper=1, Verdigris=1, IronRusty=1,
            Fabric=.5, Fabric_Red=.5, Fabric_Green=.5, Fabric_Ochre=.5, Fabric_Blue=.5, Curtain=1, Hull_Canvas=.6, Leather=.4, Bark=1, Crystal=2.6)
for _n in ('Green', 'Red', 'Blue', 'Cream', 'Black'): TILE['WoodPainted_' + _n] = 1.0; GRAIN.add('WoodPainted_' + _n); GRAIN.add('Fascia')
GRAIN.add('WoodFine')
TILE.update({k: 1 for k in ('Glass_Lit', 'Glass_Dark', 'Glass_Window', 'Glass_Clear', 'Room', 'LeafIvy', 'LeafBeech', 'LeafAutumn', 'Grass', 'Stain_Drip', 'Stain_Dark', 'Stain_Rust', 'Stain_Foot', 'Stain_Moss', 'Decal_Damp', 'Decal_Rust', 'Decal_Soot', 'Decal_Moss', 'Decal_Mud', 'Decal_Residue', 'Decal_Ink', 'Puddle')})
