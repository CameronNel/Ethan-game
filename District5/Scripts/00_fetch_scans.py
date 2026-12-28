"""Downloads the photo-scanned surfaces (all CC0) and converts them to Textures/T_<Set>_{BC,N,ORM}.jpg, then logs every source.
Needs Pillow, numpy and scipy.  python 00_fetch_scans.py cache_dir [Set,Set]      normals stay OpenGL (green up); ORM = occlusion, roughness, metal."""
import sys, os, json, csv, io, subprocess, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX = f'{ROOT}/Textures'; C = sys.argv[1]; os.makedirs(C, exist_ok=True); ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None
# set: (site, asset, size in px)
PH = dict(Ashlar='medieval_blocks_03', AshlarWarm='sandstone_blocks_05', AshlarDark='stone_wall_05', Rubble='rustic_stone_wall', Brick='church_bricks_03', BrickOchre='brown_brick_02', BrickSoot='brick_wall_001', BrickRed='red_bricks_04',
          Plaster='white_plaster_02', PlasterOchre='yellow_plaster', PlasterGrey='plaster_grey_04', PlasterRose='red_plaster_weathered', PlasterSage='grey_plaster', PlasterBroken='damaged_plaster', Trim='concrete_wall_003', TrimDark='concrete_wall_006', StoneRough='rock_surface',
          CanalStone='mossy_stone_wall', Cobble='cobblestone_floor_07', CobbleWarm='cobblestone_floor_02', Flagstone='red_sandstone_pavement', Paver='pavement_01', Dirt='brown_mud_leaves_01', Slate='roof_slates_02', StoneTile='grey_roof_tiles_02', TileClay='clay_roof_tiles_03', Clay='rust_coarse_01',
          Planks='weathered_brown_planks', PlanksPale='old_planks_02', Wood='wood_table_worn', Timber='rough_wood', PaintPeel='wood_peeling_paint_weathered', IronPlate='metal_plate_02', Rust='rusty_metal_05', Fabric='rough_linen', Canvas='hessian_230', Leather='brown_leather', Bark='bark_brown_02', Moss='mossy_rock')
AC = dict(Iron='Metal063', Steel='Metal055A', Brass='Metal008', Copper='Metal047B', Verdigris='Metal018', IronRusty='Metal053C')
AL = dict(LeafBeech='LeafSet024', LeafIvy='LeafSet017', LeafAutumn='LeafSet030', Grass='Foliage001', StainDrip='Leaking003', StainDark='Leaking001', StainRust='Leaking006', StainFoot='Leaking008', StainMoss='Leaking009')   # cut-outs with opacity
UA = 'D5-material-tool/1.0'


def get(url, f):
    f = f'{C}/{f}'
    if not os.path.exists(f) or os.path.getsize(f) < 100: subprocess.run(['curl', '-sSfL', '--retry', '4', '-m', '300', '-A', UA, '-o', f, url], check=True)
    return f


ROT = ('Planks', 'Wood', 'PaintPeel')                                       # scans with sideways grain: turned so grain always runs up the picture


def save(im, name, q=90, size=2048):
    if name.rsplit('_', 1)[0] in ROT:
        im = im.transpose(Image.ROTATE_90)
        if name.endswith('_N'): x, y, z = im.split(); im = Image.merge('RGB', (y.point(lambda v: 255 - v), x, z))
    if im.size[0] != size: im = im.resize((size, round(size * im.size[1] / im.size[0])), Image.LANCZOS)
    im.save(f'{TEX}/T_{name}.jpg', quality=q, subsampling=0 if name.endswith('_N') else 2, optimize=True)


def poly(k, a):
    j = json.load(open(get(f'https://api.polyhaven.com/files/{a}', a + '.json'))); i = json.load(open(get(f'https://api.polyhaven.com/info/{a}', a + '_info.json')))
    p = {}
    for want, keys in (('BC', ('Diffuse', 'diff', 'col_1', 'Color')), ('N', ('nor_gl',)), ('ORM', ('arm',)), ('AO', ('AO',)), ('R', ('Rough',)), ('H', ('Displacement',))):
        q = next((j[x] for x in keys if x in j), None)
        if q: u = q['2k'].get('jpg') or q['2k'].get('png'); p[want] = u['url']
    need = ['BC', 'N'] + (['ORM'] if 'ORM' in p else ['AO', 'R']) + ['H']; F = {w: get(p[w], f'{a}_{w}{os.path.splitext(p[w])[1]}') for w in need if w in p}
    save(Image.open(F['BC']).convert('RGB'), k + '_BC'); save(Image.open(F['N']).convert('RGB'), k + '_N')
    if 'ORM' in F: orm = Image.open(F['ORM']).convert('RGB')
    else: ao, ro = Image.open(F['AO']).convert('L'), Image.open(F['R']).convert('L'); orm = Image.merge('RGB', (ao, ro.resize(ao.size), Image.new('L', ao.size)))
    save(orm, k + '_ORM', 88); d = i.get('dimensions') or [2000, 2000]; h = 'H' in F
    if h: save(Image.fromarray((np.asarray(Image.open(F['H'])).astype(float) / (257 if Image.open(F['H']).mode.startswith('I') else 1)).clip(0, 255).astype('uint8')).convert('L'), k + '_H', 88, 1024)
    return dict(set=k, asset=i['name'], id=a, site='Poly Haven', page=f'https://polyhaven.com/a/{a}', authors='; '.join(i['authors']), licence='CC0 1.0', metres=round(d[0] / 1000, 3))


def acg(k, a, alpha=False):
    z = zipfile.ZipFile(get(f'https://ambientcg.com/get?file={a}_2K-JPG.zip', a + '.zip')); n = z.namelist(); o = lambda s, m: (lambda x: Image.open(io.BytesIO(z.read(x))).convert(m) if x else None)(next((q for q in n if q.endswith(f'_{s}.jpg')), None))
    bc = o('Color', 'RGB'); W, H = bc.size
    if alpha:
        op = o('Opacity', 'L'); nn = o('NormalGL', 'RGB')
        if k == 'LeafAutumn': bc, op, nn = (q.transpose(Image.ROTATE_270) for q in (bc, op, nn)); x, y, z = nn.split(); nn = Image.merge('RGB', (y, x.point(lambda v: 255 - v), z))      # stems down
        A = np.asarray(op).astype(float) / 255; col = np.asarray(bc).astype(float)             # bleed leaf colour outward so cut edges never go dark
        i = distance_transform_edt(A < .6, return_distances=False, return_indices=True); acc = col[i[0], i[1]]
        out = np.where(A[..., None] > .6, col, acc).clip(0, 255).astype('uint8'); Image.merge('RGBA', (*Image.fromarray(out).split(), op)).save(f'{TEX}/T_{k}_BCA.png', optimize=True)
        if nn and not k.startswith('Stain'): save(nn, k + '_N')
    else:
        save(bc, k + '_BC'); save(o('NormalGL', 'RGB'), k + '_N'); one = Image.new('L', (W, H), 255); save(Image.merge('RGB', (o('AmbientOcclusion', 'L') or one, o('Roughness', 'L') or one, o('Metalness', 'L') or one)), k + '_ORM', 88)
    return dict(set=k, asset=a, id=a, site='ambientCG', page=f'https://ambientcg.com/view?id={a}', authors='Lennart Demes (ambientCG)', licence='CC0 1.0', metres='')


jobs = [(poly, k, a) for k, a in PH.items()] + [(acg, k, a) for k, a in AC.items()] + [(lambda k, a: acg(k, a, True), k, a) for k, a in AL.items()]
log = f'{TEX}/SOURCES.csv'; old = {r['set']: r for r in csv.DictReader(open(log))} if os.path.exists(log) else {}


def run(j):
    try: return j[0](j[1], j[2])
    except Exception as e: print('FAILED', j[1], j[2], repr(e)[:200], flush=True)


with ThreadPoolExecutor(4) as ex:
    for r in ex.map(run, [j for j in jobs if not ONLY or j[1] in ONLY]):
        if r: old[r['set']] = r
# neutral linen, so it can be tinted to any colour
if not ONLY or 'Fabric' in ONLY: f = np.asarray(Image.open(f'{TEX}/T_Fabric_BC.jpg').convert('L')).astype(float); Image.fromarray((f / f.mean() * 200).clip(0, 255).astype('uint8')).convert('RGB').save(f'{TEX}/T_Fabric_BC.jpg', quality=90)
# painted joinery: keep the scanned chips and grain, swap the paint colour
if not ONLY or 'PaintPeel' in ONLY:
    p = np.asarray(Image.open(f'{TEX}/T_PaintPeel_BC.jpg')).astype(float) / 255; lum = p @ [.3, .6, .1]; chip = gaussian_filter(p[..., 0] - p[..., 2], 5); paint = np.clip((.2 - np.minimum(p[..., 0] - p[..., 2], chip * 1.25)) * 16 + .5, 0, 1)[..., None]; lp = lum / np.median(lum[paint[..., 0] > .9])
    for n, c in dict(Green=(.20, .27, .20), Red=(.36, .13, .09), Blue=(.17, .25, .31), Cream=(.62, .57, .45), Black=(.11, .11, .11)).items():
        q = np.array(c) * (.35 + .65 * lp[..., None]); wood = (p @ [.3, .6, .1])[..., None] * np.array([1.0, .9, .78]) * .95; Image.fromarray(((q * paint + wood * (1 - paint)).clip(0, 1) * 255).astype('uint8')).save(f'{TEX}/T_Paint{n}_BC.jpg', quality=90)
# leaf outlines: each leaf becomes a strip of quads that follows its edge, so no transparent cards are needed
if not ONLY or any(k.startswith(('Leaf', 'Grass')) for k in ONLY):
    from scipy.ndimage import label, find_objects
    S = {}
    for k in ('LeafIvy', 'LeafBeech', 'LeafAutumn', 'Grass'):
        a = np.asarray(Image.open(f'{TEX}/T_{k}_BCA.png').split()[3]) > 110; lb, n = label(a); S[k] = []; H, W = a.shape
        for i, sl in enumerate(find_objects(lb)):
            m = lb[sl] == i + 1; h, w = m.shape
            if m.sum() < H * W * .0025 and not (k == 'Grass' and h > H * .3): continue
            K = 9 if k == 'LeafIvy' else 7; rows = [min(h - 1, int(h * q)) for q in np.linspace(.004, .996, K)]; st = []
            for r in rows: x = np.nonzero(m[max(0, r - 2):r + 3].any(0))[0]; st.append([round(1 - (sl[0].start + r) / H, 4), round((sl[1].start + x.min()) / W, 4), round((sl[1].start + x.max() + 1) / W, 4)])
            S[k].append(st[::-1])                                                     # from stem to tip
    json.dump(S, open(f'{ROOT}/Scripts/d5/leafshapes.json', 'w')); print('leaf shapes', {k: len(v) for k, v in S.items()})
known = {j[1] for j in jobs}
with open(log, 'w', newline='') as f: w = csv.DictWriter(f, ['set', 'asset', 'id', 'site', 'page', 'authors', 'licence', 'metres']); w.writeheader(); [w.writerow(old[k]) for k in sorted(old) if k in known]
print('scans', len(old), 'of', len(jobs))
