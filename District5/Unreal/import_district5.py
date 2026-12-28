"""Imports District 5 into an open Unreal 5.6 project and builds the level /Game/Elementborn/District5/Maps/L_District5.

NOT YET RUN IN UNREAL. It was written without access to an Unreal editor; only its logic and the coordinate maths were tested (see Unreal/test_import_offline.py).
Do the small trial first.

Before you start: Edit > Plugins > enable "Python Editor Script Plugin" and "Editor Scripting Utilities", then restart. Work on a copy or a branch of the project.
In Unreal's Output Log choose "Python" and run, with your own path:
    import sys; sys.path.append(r"C:/path/to/Ethan-game/District5/Unreal"); import import_district5 as d5
    d5.trial()          # two models only: check that SM_Lamp_A is 470 cm tall and SM_Barrel_A looks right
    d5.assets()         # textures, materials, all models, solid and see-through parts (long)
    d5.level()          # builds the map (about 31,000 actors, so expect it to take a while); level(street_lamps=True) also lights the street lamps for night
    d5.markers()        # optional: patrol, idle, jump and canal markers
Nothing outside /Game/Elementborn/District5 is touched. Assets that already exist there are kept unless you pass replace=True."""
import json, math, os
import unreal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE = '/Game/Elementborn/District5'
J = lambda p: json.load(open(os.path.join(ROOT, 'Data', p), encoding='utf-8'))
EAL, MEL = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary
TWO_SIDED = ('Leaf', 'Grass', 'Curtain', 'Stain_', 'Petal', 'Fabric', 'Smoke', 'Straw', 'Paper', 'Glass_', 'PipeWater', 'Rope', 'Linen', 'Water', 'Black')
TINY = {'Glass_Lit': (1, 1), 'Glass_Dark': (1, 1), 'BackdropHaze': (1 / 21.6, 1 / 32.8)}


# ------------------------------------------------------------------ coordinates: Blender metres, right-handed -> Unreal centimetres, left-handed (Y flips)
def to_unreal(loc, rot_deg):
    """returns (x, y, z) in cm and a quaternion (x, y, z, w)"""
    a, b, c = (math.radians(v) / 2 for v in rot_deg); q = (0.0, 0.0, 0.0, 1.0)
    for ax in ((math.sin(c), 2, math.cos(c)), (math.sin(b), 1, math.cos(b)), (math.sin(a), 0, math.cos(a))):     # Rz * Ry * Rx, Blender's XYZ order
        v = [0.0, 0.0, 0.0]; v[ax[1]] = ax[0]; x1, y1, z1, w1 = q; x2, y2, z2, w2 = *v, ax[2]
        q = (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)
    return (loc[0] * 100, -loc[1] * 100, loc[2] * 100), (-q[0], q[1], -q[2], q[3])


def linear(hexcol):
    if not isinstance(hexcol, str): return unreal.LinearColor(*hexcol[:3], 1.0)                                  # scanned textures use plain numbers, which may be above 1
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return unreal.LinearColor(*[f(int(hexcol[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1.0)


def task(src, folder, name, options=None, replace=False):
    if EAL.does_asset_exist(f'{folder}/{name}') and not replace: return None
    t = unreal.AssetImportTask()
    for k, v in dict(filename=src, destination_path=folder, destination_name=name, automated=True, save=True, replace_existing=replace).items(): t.set_editor_property(k, v)
    if options: t.set_editor_property('options', options)
    return t


def run(tasks):
    tasks = [t for t in tasks if t]
    if tasks: unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)


# ------------------------------------------------------------------ textures and materials
def textures(replace=False):
    F = f'{BASE}/Materials/Textures'; T = os.path.join(ROOT, 'Textures'); L = [(os.path.join(T, f), os.path.splitext(f)[0]) for f in os.listdir(T) if f.endswith(('_BC.jpg', '_N.jpg', '_ORM.jpg', '_BCA.png'))] + [(os.path.join(T, 'Baked', f), os.path.splitext(f)[0]) for f in os.listdir(os.path.join(T, 'Baked')) if f.endswith('.png')]
    run([task(p, F, n, replace=replace) for p, n in L])
    for _p, n in L:
        t = unreal.load_asset(f'{F}/{n}')
        if n.endswith('_N'): t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_NORMALMAP); t.set_editor_property('srgb', False); t.set_editor_property('flip_green_channel', True)      # made for Blender (OpenGL normals)
        elif n.endswith('_ORM'): t.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_MASKS); t.set_editor_property('srgb', False)
        EAL.save_loaded_asset(t)


def _master(name, textured, blend):
    path = f'{BASE}/Materials/{name}'
    if EAL.does_asset_exist(path): return unreal.load_asset(path)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, f'{BASE}/Materials', unreal.Material, unreal.MaterialFactoryNew()); P = unreal.MaterialProperty
    if blend == 'leaf': m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_MASKED); m.set_editor_property('two_sided', True)
    elif blend != 'opaque': m.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
    E = lambda cls, x, y, **k: (lambda e: ([e.set_editor_property(a, v) for a, v in k.items()], e)[1])(MEL.create_material_expression(m, cls, x, y))
    def mul(a, ao, b, bo, x, y): e = E(unreal.MaterialExpressionMultiply, x, y); MEL.connect_material_expressions(a, ao, e, 'A'); MEL.connect_material_expressions(b, bo, e, 'B'); return e
    tint = E(unreal.MaterialExpressionVectorParameter, -900, -200, parameter_name='Tint', default_value=unreal.LinearColor(1, 1, 1, 1)); glow = E(unreal.MaterialExpressionVectorParameter, -900, 500, parameter_name='Glow', default_value=unreal.LinearColor(0, 0, 0, 1)); gs = E(unreal.MaterialExpressionScalarParameter, -900, 650, parameter_name='GlowStrength', default_value=0.0)
    wear = E(unreal.MaterialExpressionVertexColor, -1300, 150)                 # R = grime near the ground and under ledges, G = small shade difference from stone to stone
    lerp = E(unreal.MaterialExpressionLinearInterpolate, -900, 150, const_a=1.0, const_b=.62); MEL.connect_material_expressions(wear, 'R', lerp, 'Alpha')
    if textured:
        uv = E(unreal.MaterialExpressionTextureCoordinate, -1700, 0); us = E(unreal.MaterialExpressionVectorParameter, -1700, 150, parameter_name='UVScale', default_value=unreal.LinearColor(1, 1, 0, 0)); mask = E(unreal.MaterialExpressionComponentMask, -1500, 150, r=True, g=True, b=False, a=False); MEL.connect_material_expressions(us, '', mask, ''); suv = mul(uv, '', mask, '', -1300, 0)
        S = {}
        for i, (k, st) in enumerate((('BC', unreal.MaterialSamplerType.SAMPLERTYPE_COLOR), ('N', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL), ('ORM', unreal.MaterialSamplerType.SAMPLERTYPE_MASKS))[:3 if textured == 'full' else 1]):
            S[k] = E(unreal.MaterialExpressionTextureSampleParameter2D, -1100, -500 + i * 300, parameter_name=k, sampler_type=st, texture=unreal.load_asset(f"{BASE}/Materials/Textures/" + (f'T_Ashlar_{k}' if textured == 'full' else 'T_Glass_Dark'))); MEL.connect_material_expressions(suv, '', S[k], 'UVs')
        base = mul(mul(S['BC'], 'RGB', tint, '', -600, -300), '', lerp, '', -400, -200)
    else: base = mul(tint, '', lerp, '', -400, -200)
    MEL.connect_material_property(base, '', P.MP_BASE_COLOR)
    if textured == 'full': MEL.connect_material_property(S['N'], 'RGB', P.MP_NORMAL); MEL.connect_material_property(S['ORM'], 'R', P.MP_AMBIENT_OCCLUSION); MEL.connect_material_property(S['ORM'], 'G', P.MP_ROUGHNESS); MEL.connect_material_property(S['ORM'], 'B', P.MP_METALLIC)
    else:
        for k, d, pr in (('Roughness', .6, P.MP_ROUGHNESS), ('Metallic', 0.0, P.MP_METALLIC)): MEL.connect_material_property(E(unreal.MaterialExpressionScalarParameter, -400, 100 if k == 'Metallic' else 0, parameter_name=k, default_value=d), '', pr)
    em = mul(glow, '', gs, '', -600, 500)
    if textured == 'full':                                                  # crystal: only the red veins of the grey texture glow
        sub = E(unreal.MaterialExpressionSubtract, -800, 700); MEL.connect_material_expressions(S['BC'], 'R', sub, 'A'); MEL.connect_material_expressions(S['BC'], 'G', sub, 'B'); less = E(unreal.MaterialExpressionSubtract, -720, 700, const_b=.03); MEL.connect_material_expressions(sub, '', less, 'A'); twelve = E(unreal.MaterialExpressionConstant, -800, 800, r=12.0); sat = E(unreal.MaterialExpressionSaturate, -500, 700); MEL.connect_material_expressions(mul(less, '', twelve, '', -650, 700), '', sat, ''); em = mul(em, '', sat, '', -400, 600)
    if textured == 'baked': em = mul(em, '', S['BC'], 'RGB', -400, 500)
    MEL.connect_material_property(em, '', P.MP_EMISSIVE_COLOR)
    if blend == 'leaf': MEL.connect_material_property(S['BC'], 'A', P.MP_OPACITY_MASK)
    elif blend != 'opaque':
        o = E(unreal.MaterialExpressionScalarParameter, -600, 300, parameter_name='Opacity', default_value=1.0)
        MEL.connect_material_property(mul(o, '', S['BC'], 'A', -400, 300) if textured else o, '', P.MP_OPACITY)
    MEL.recompile_material(m); EAL.save_loaded_asset(m); return m


def materials():
    full, plain, baked = _master('M_D5_Textured', 'full', 'opaque'), _master('M_D5_Plain', None, 'opaque'), _master('M_D5_Baked', 'baked', 'opaque'); glass, stain = _master('M_D5_Clear', None, 'clear'), _master('M_D5_Stain', 'baked', 'clear'); leaf = _master('M_D5_Leaf', 'baked', 'leaf'); tools = unreal.AssetToolsHelpers.get_asset_tools(); F = f'{BASE}/Materials'; TX = f'{F}/Textures'
    for n, i in J('materials.json').items():
        name = f'MI_{n}'
        if EAL.does_asset_exist(f'{F}/{name}'): continue
        bakedtex = os.path.exists(os.path.join(ROOT, 'Textures', 'Baked', f'T_{n}.png')); see = i.get('translucent') or n == 'PipeWater'; cut = i.get('leaf') or i.get('decal'); parent = leaf if i.get('leaf') else stain if i.get('decal') else full if 'texture' in i else (stain if see else baked) if bakedtex else glass if see else plain
        mi = tools.create_asset(name, F, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(mi, parent); sc = lambda k, v: MEL.set_material_instance_scalar_parameter_value(mi, k, v); vec = lambda k, v: MEL.set_material_instance_vector_parameter_value(mi, k, v)
        if cut: vec('Tint', linear(i['tint'])); MEL.set_material_instance_texture_parameter_value(mi, 'BC', unreal.load_asset(f"{TX}/T_{i['texture']}_BCA")); sc('Roughness', i['roughness']); i.get('decal') and sc('Opacity', .7)
        elif 'texture' in i: vec('Tint', linear(i['tint'])); [MEL.set_material_instance_texture_parameter_value(mi, k, unreal.load_asset(f"{TX}/T_{i['base'] if k == 'BC' else i['texture']}_{k}")) for k in ('BC', 'N', 'ORM')]
        elif bakedtex: MEL.set_material_instance_texture_parameter_value(mi, 'BC', unreal.load_asset(f'{TX}/T_{n}')); sc('Roughness', i['roughness']); u, v = TINY.get(n, (1, 1)); vec('UVScale', unreal.LinearColor(u, v, 0, 0))
        else: vec('Tint', linear(i['color'])); sc('Roughness', i['roughness']); sc('Metallic', float(i['metallic'])); see and sc('Opacity', dict(Smoke=.12, Water=.75, PipeWater=.55).get(n, .18))
        if i.get('emissive'): vec('Glow', unreal.LinearColor(1, 1, 1, 1) if bakedtex else linear(i['emissive'][0])); sc('GlowStrength', float(i['emissive'][1]))
        if n.startswith(TWO_SIDED): o = mi.get_editor_property('base_property_overrides'); o.set_editor_property('override_two_sided', True); o.set_editor_property('two_sided', True); mi.set_editor_property('base_property_overrides', o)
        MEL.update_material_instance(mi); EAL.save_loaded_asset(mi)


# ------------------------------------------------------------------ models
def files(r): return [(r['fbx'], r['unreal_path'], True)] + ([(r['fbx_clear'], r['unreal_path'] + '_Clear', False)] if r.get('fbx_clear') else [])      # solid part, then the see-through part


def models(only=None, replace=False):
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0')      # use the classic FBX importer, which honours the options below
    R = [r for r in J('manifest.json') if not only or r['asset'] in only]; T = []
    for r, (fbx, path, solid) in [(r, f) for r in R for f in files(r)]:
        o = unreal.FbxImportUI()
        for k, v in dict(import_mesh=True, import_as_skeletal=False, import_animations=False, import_materials=False, import_textures=False, automated_import_should_detect_type=False, mesh_type_to_import=unreal.FBXImportType.FBXIT_STATIC_MESH).items(): o.set_editor_property(k, v)
        d = o.get_editor_property('static_mesh_import_data')
        for k, v in dict(combine_meshes=True, auto_generate_collision=False, generate_lightmap_u_vs=False, build_nanite=r['nanite'] and solid, vertex_color_import_option=unreal.VertexColorImportOption.REPLACE, normal_import_method=unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS).items(): d.set_editor_property(k, v)
        folder, name = path.rsplit('/', 1); T.append(task(os.path.join(ROOT, fbx), folder, name, o, replace))
    run(T); lib = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    for r, (_f, path, solid) in [(r, f) for r in R for f in files(r)]:
        m = unreal.load_asset(path)
        if not m: unreal.log_error(f'District 5: {path} did not import'); continue
        for k, s in enumerate(m.get_editor_property('static_materials')): mi = unreal.load_asset(f"{BASE}/Materials/MI_{s.get_editor_property('material_slot_name')}"); mi and m.set_material(k, mi)
        if not (r['nanite'] and solid):                                      # no Nanite here, so ordinary levels of detail: half the triangles at 30 % of screen height, a quarter at 10 %
            q = unreal.StaticMeshReductionOptions(); q.set_editor_property('auto_compute_lod_screen_size', False); q.set_editor_property('reduction_settings', [unreal.StaticMeshReductionSettings(a, b) for a, b in ((1.0, 1.0), (.5, .3), (.25, .1))]); lib.set_lods(m, q)
        if not solid: pass                                                   # the solid part carries the collision
        elif r['collision'] == 'box': lib.add_simple_collisions(m, unreal.ScriptingCollisionShapeType.BOX)
        elif r['collision'] == 'complex': m.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)      # exact walls, stairs and roofs
        EAL.save_loaded_asset(m)


def size_check():
    """every imported model must have the size it has in Blender"""
    bad = []
    for r in J('manifest.json'):
        m = unreal.load_asset(r['unreal_path'])
        if not m: bad.append((r['asset'], 'missing')); continue
        b = m.get_bounding_box(); s = [b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z]; w = [(q - p) * 100 for p, q in zip(r['solid_min_m'], r['solid_max_m'])]
        if max(abs(p - q) for p, q in zip(s, w)) > 1.5: bad.append((r['asset'], s, w))
    unreal.log(f'District 5 size check: {len(bad)} problems'); [unreal.log_error(str(b)) for b in bad[:20]]; return bad


# ------------------------------------------------------------------ level
LAMP_TOP = dict(SM_Lamp_A=(0, 4.75), SM_Lamp_B=(0, 4.75), SM_Lamp_C=(.6, 4.15), SM_Lamp_F=(0, 4.75))


def level(limit=None, street_lamps=False):
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).new_level(f'{BASE}/Maps/L_District5'); A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); D = J('placements.json'); M = {r['asset']: r for r in J('manifest.json')}
    ALL = D['placements'] + [dict(id=n, model=n, loc=[0, 0, 0], rot=[0, 0, 0], scale=1, col='Ground') for n in J('ground.json')]
    with unreal.ScopedSlowTask(len(ALL), 'Building District 5') as bar:
        bar.make_dialog(True)
        for p in ALL[:limit]:
            if bar.should_cancel(): break
            bar.enter_progress_frame(1); l, q = to_unreal(p['loc'], p['rot']); s = p.get('scale', 1); s = s if isinstance(s, list) else [s] * 3
            a = A.spawn_actor_from_object(unreal.load_asset(M[p['model']]['unreal_path']), unreal.Vector(*l), unreal.Quat(*q).rotator()); a.set_actor_scale3d(unreal.Vector(*s)); a.set_actor_label(p['id']); a.set_folder_path('District5/' + p['col'])
            c = a.get_editor_property('static_mesh_component'); moving = M[p['model']]['moving_part']; c.set_mobility(unreal.ComponentMobility.MOVABLE if moving else unreal.ComponentMobility.STATIC); tags = [p['col']] + [f'{k}:{p[k]}' for k in ('story', 'hide', 'use') if p.get(k)]; a.set_editor_property('tags', tags)
            both = [a]
            if M[p['model']].get('fbx_clear'):                               # glass and stains sit on the same spot and follow the solid part
                e = A.spawn_actor_from_object(unreal.load_asset(M[p['model']]['unreal_path'] + '_Clear'), unreal.Vector(*l), unreal.Quat(*q).rotator()); e.set_actor_scale3d(unreal.Vector(*s)); e.set_actor_label(p['id'] + '_Clear'); e.set_folder_path('District5/' + p['col']); e.set_actor_enable_collision(False); g = e.get_editor_property('static_mesh_component'); g.set_mobility(c.get_editor_property('mobility')); g.set_editor_property('cast_shadow', False); W = unreal.AttachmentRule.KEEP_WORLD; e.attach_to_actor(a, '', W, W, W, False); both.append(e)
            if p['col'] == 'VOL_CanalSwim': a.set_actor_hidden_in_game(True); c.set_collision_profile_name('Trigger'); a.set_editor_property('tags', ['SwimVolume'])      # shape of the canal water: use it as an overlap trigger, or size a water physics volume from it
            if p['col'] in ('STATE_Clinic_Devastated', 'STATE_Bunkers_Finished'): [(x.set_actor_hidden_in_game(True), x.set_is_temporarily_hidden_in_editor(True), x.set_actor_enable_collision(False)) for x in both]      # second world states start hidden
    for a_ in D['anchors']:
        l, q = to_unreal(a_['loc'], [0, 0, a_['yaw']]); a = A.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(*l), unreal.Quat(*q).rotator()); a.set_actor_label(a_['uid']); a.set_folder_path('District5/StoryAnchors'); a.set_editor_property('tags', [a_['uid'], a_['id']])
    lamps = [p for p in D['placements'] if p['model'] == 'SM_CeilingLamp'] + ([p for p in D['placements'] if p['model'] in LAMP_TOP] if street_lamps else [])
    for p in lamps:                                                         # candle light in every walk-in room; street lamps only when asked, there are over a thousand
        l, q = to_unreal(p['loc'], p['rot']); dx, dz = LAMP_TOP.get(p['model'], (0, -1.0)); c = math.radians(p['rot'][2]); a = A.spawn_actor_from_class(unreal.PointLight, unreal.Vector(l[0] + dx * 100 * math.cos(c), l[1] - dx * 100 * math.sin(c), l[2] + dz * 100)); a.set_actor_label('Light_' + p['id']); a.set_folder_path('District5/Lights'); b = a.get_editor_property('point_light_component')
        for k, v in dict(intensity=1200.0, attenuation_radius=900.0, light_color=unreal.Color(r=255, g=190, b=120), cast_shadows=False).items(): b.set_editor_property(k, v)
    sun = A.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 20000), unreal.Rotator(roll=0, pitch=-47, yaw=-74)); sun.set_actor_label('Sun_Daylight'); sun.get_editor_property('directional_light_component').set_editor_property('atmosphere_sun_light', True)
    for c, n in ((unreal.SkyAtmosphere, 'SkyAtmosphere'), (unreal.SkyLight, 'SkyLight'), (unreal.ExponentialHeightFog, 'Haze')): x = A.spawn_actor_from_class(c, unreal.Vector(0, 0, 0)); x.set_actor_label(n)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); unreal.log('District 5: level built')


def assets(replace=False): textures(replace); materials(); models(replace=replace); return size_check()


def trial(): textures(); materials(); models(only=('SM_Lamp_A', 'SM_Barrel_A')); b = unreal.load_asset(next(r for r in J('manifest.json') if r['asset'] == 'SM_Lamp_A')['unreal_path']).get_bounding_box(); unreal.log(f'SM_Lamp_A height {b.max.z - b.min.z:.0f} cm, expected 470')


def markers():
    """optional: patrol, idle, jump and canal markers from Data/gameplay_markers.csv, added to the open level as tagged target points"""
    import csv
    A = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for r in csv.DictReader(open(os.path.join(ROOT, 'Data', 'gameplay_markers.csv'), encoding='utf-8')):
        a = A.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(float(r['unreal_x_cm']), float(r['unreal_y_cm']), float(r['unreal_z_cm'])), unreal.Rotator(roll=0, pitch=0, yaw=float(r['unreal_yaw']))); a.set_actor_label(r['id']); a.set_folder_path('District5/Markers/' + r['kind']); a.set_editor_property('tags', [r['id'], r['kind'], r['group'], f"order:{r['order']}"])
