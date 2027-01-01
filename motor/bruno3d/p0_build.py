# Turno de Bruno - muneco 3D low-poly v0.01
# Construye a Bruno en bloques con bisel, armature simple y renderiza 6 vistas.
# Uso: blender -b -P p0_build.py -- <carpeta_salida>
import bpy, bmesh, math, sys, json, os
from mathutils import Vector, Matrix, Euler

argv = sys.argv
OUT = argv[argv.index("--") + 1] if "--" in argv else "."
os.makedirs(OUT, exist_ok=True)

# ---------- limpiar escena ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------- utilidades ----------
def srgb(h):
    h = h.lstrip('#')
    r, g, b = [int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4)]
    def l(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (l(r), l(g), l(b), 1.0)

_mats = {}
def mat(name, hexcol, rough=0.75, metal=0.0, emit=0.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    c = srgb(hexcol)
    bsdf.inputs["Base Color"].default_value = c
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit > 0:
        bsdf.inputs["Emission Color"].default_value = c
        bsdf.inputs["Emission Strength"].default_value = emit
    _mats[name] = m
    return m

coll = bpy.data.collections.new("Bruno")
scene.collection.children.link(coll)
PARTS = []  # (obj, bone)

def _finish(bm, name, material, loc, rot):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    coll.objects.link(obj)
    obj.location = Vector(loc)
    obj.rotation_euler = Euler(rot, 'XYZ')
    obj.data.materials.append(material)
    return obj

def box(name, size, loc, material, bone, bevel=0.018, seg=1, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, offset_type='OFFSET',
                        segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    obj = _finish(bm, name, material, loc, rot)
    PARTS.append((obj, bone))
    return obj

def cyl(name, r, depth, loc, material, bone, segments=16, rot=(0, 0, 0), r2=None, bevel=0.0):
    bm = bmesh.new()
    kw = dict(cap_ends=True, cap_tris=False, segments=segments, depth=depth)
    try:
        bmesh.ops.create_cone(bm, radius1=r, radius2=(r if r2 is None else r2), **kw)
    except TypeError:
        bmesh.ops.create_cone(bm, diameter1=r * 2, diameter2=(r if r2 is None else r2) * 2, **kw)
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, offset_type='OFFSET',
                        segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
    obj = _finish(bm, name, material, loc, rot)
    PARTS.append((obj, bone))
    return obj

def sph(name, r, loc, material, bone, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    obj = _finish(bm, name, material, loc, (0, 0, 0))
    PARTS.append((obj, bone))
    return obj

# ---------- materiales ----------
M = {
    'piel':   mat('piel', '#D8BF97', 0.65),
    'pielS':  mat('pielS', '#B99A72', 0.65),
    'pelo':   mat('pelo', '#241C16', 0.6),
    'peloL':  mat('peloL', '#3A2E24', 0.6),
    'sud':    mat('sudadera', '#6B4B2A', 0.85),
    'sudS':   mat('sudaderaOsc', '#4A331C', 0.85),
    'chal':   mat('chaleco', '#2F3C26', 0.85),
    'chalS':  mat('chalecoOsc', '#222C1B', 0.85),
    'pant':   mat('pantalon', '#25201A', 0.85),
    'pantS':  mat('pantalonOsc', '#191511', 0.85),
    'zap':    mat('zapato', '#12100D', 0.55),
    'suela':  mat('suela', '#C98F35', 0.6),
    'ojoB':   mat('ojoBlanco', '#F4EAD2', 0.35, emit=0.25),
    'pupila': mat('pupila', '#14110E', 0.3),
    'boca':   mat('boca', '#2A1410', 0.7),
    'cordon': mat('cordon', '#D9C7A3', 0.8),
    'cielo':  mat('cielo', '#0B0E14', 0.9),
    'piso':   mat('piso', '#2B2B2E', 0.9),
}

# ---------- medidas (metros, personaje mira hacia -Y) ----------
# alturas: zapato 0..0.11 | espinilla 0.11..0.50 | muslo 0.50..0.90 | pelvis 0.90..1.06
# abdomen 1.06..1.22 | pecho 1.22..1.52 | cuello 1.52..1.57 | cabeza 1.57..1.93 (+pelo)
LEG_X = 0.12
ARM_X = 0.30

# pies
for s, n in ((-1, 'R'), (1, 'L')):
    box(f'zapato.{n}', (0.185, 0.33, 0.10), (s * LEG_X, -0.06, 0.062), M['zap'], f'foot.{n}', 0.02)
    box(f'suela.{n}', (0.192, 0.342, 0.024), (s * LEG_X, -0.06, 0.012), M['suela'], f'foot.{n}', 0.006)
    box(f'pantalla.{n}', (0.168, 0.20, 0.05), (s * LEG_X, -0.11, 0.088), M['zap'], f'foot.{n}', 0.015)
    # espinilla
    box(f'espinilla.{n}', (0.16, 0.17, 0.38), (s * LEG_X, 0, 0.305), M['pant'], f'shin.{n}', 0.022)
    box(f'rodillera.{n}', (0.166, 0.176, 0.075), (s * LEG_X, -0.004, 0.48), M['pantS'], f'shin.{n}', 0.016)
    # muslo
    sph(f'rodilla.{n}', 0.082, (s * LEG_X, 0, 0.50), M['pantS'], f'shin.{n}')
    box(f'muslo.{n}', (0.178, 0.19, 0.39), (s * LEG_X, 0, 0.70), M['pant'], f'thigh.{n}', 0.022)

# pelvis
box('pelvis', (0.40, 0.26, 0.17), (0, 0, 0.975), M['pant'], 'hips', 0.025)
box('cinturon', (0.415, 0.275, 0.05), (0, 0, 1.055), M['pantS'], 'hips', 0.012)

# abdomen (sudadera)
box('abdomen', (0.44, 0.27, 0.17), (0, 0, 1.145), M['sud'], 'spine', 0.025)
box('bolsillo', (0.28, 0.03, 0.10), (0, -0.138, 1.13), M['sudS'], 'spine', 0.012)

# pecho
box('pecho', (0.47, 0.285, 0.31), (0, 0, 1.375), M['sud'], 'chest', 0.03)
# chaleco envolvente (caja un poco mayor que el pecho, abierto al frente)
box('chaleco', (0.50, 0.315, 0.29), (0, 0, 1.365), M['chal'], 'chest', 0.035)
box('chaleco_abertura', (0.105, 0.03, 0.30), (0, -0.150, 1.375), M['sud'], 'chest', 0.012)
box('chaleco_solapa_l', (0.035, 0.03, 0.295), (-0.068, -0.158, 1.375), M['chalS'], 'chest', 0.01)
box('chaleco_solapa_r', (0.035, 0.03, 0.295), (0.068, -0.158, 1.375), M['chalS'], 'chest', 0.01)
box('chaleco_bols_l', (0.115, 0.026, 0.075), (-0.125, -0.162, 1.29), M['chalS'], 'chest', 0.008)
box('chaleco_bols_r', (0.115, 0.026, 0.075), (0.125, -0.162, 1.29), M['chalS'], 'chest', 0.008)
box('cremallera', (0.022, 0.026, 0.27), (0, -0.170, 1.375), M['sudS'], 'chest', 0.006)
# capucha
box('capucha', (0.38, 0.16, 0.16), (0, 0.135, 1.53), M['sud'], 'chest', 0.035)
box('capucha_borde', (0.32, 0.055, 0.065), (0, 0.185, 1.59), M['sudS'], 'chest', 0.018)
# cordones
box('cordon_l', (0.014, 0.014, 0.115), (-0.052, -0.168, 1.455), M['cordon'], 'chest', 0.004)
box('cordon_r', (0.014, 0.014, 0.115), (0.052, -0.168, 1.455), M['cordon'], 'chest', 0.004)

# cuello
cyl('cuello', 0.088, 0.09, (0, 0.01, 1.545), M['pielS'], 'neck', segments=14)

# cabeza
HZ = 1.765  # centro de la cabeza
box('cabeza', (0.39, 0.36, 0.385), (0, 0, HZ), M['piel'], 'head', 0.06, seg=2)
# orejas
box('oreja.L', (0.048, 0.078, 0.11), (0.208, 0.01, HZ - 0.02), M['piel'], 'head', 0.02)
box('oreja.R', (0.048, 0.078, 0.11), (-0.208, 0.01, HZ - 0.02), M['piel'], 'head', 0.02)

# ojos grandes (discos hacia -Y)
EX, EZ = 0.086, HZ + 0.022
for s, n in ((-1, 'R'), (1, 'L')):
    cyl(f'ojo.{n}', 0.062, 0.035, (s * EX, -0.178, EZ), M['ojoB'], 'head', segments=20, rot=(math.radians(90), 0, 0), bevel=0.006)
    cyl(f'pupila.{n}', 0.028, 0.02, (s * (EX - 0.006), -0.201, EZ - 0.004), M['pupila'], 'head', segments=16, rot=(math.radians(90), 0, 0))
    cyl(f'brillo.{n}', 0.008, 0.006, (s * (EX - 0.006) + 0.010, -0.212, EZ + 0.011), M['ojoB'], 'head', segments=8, rot=(math.radians(90), 0, 0))
    # cejas
    box(f'ceja.{n}', (0.125, 0.04, 0.034), (s * 0.086, -0.180, HZ + 0.118), M['pelo'], 'head', 0.01,
        rot=(0, s * math.radians(-9), 0))

# nariz
box('nariz', (0.058, 0.065, 0.072), (0, -0.195, HZ - 0.045), M['pielS'], 'head', 0.018)
# boca
box('boca', (0.12, 0.024, 0.028), (0, -0.181, HZ - 0.115), M['boca'], 'head', 0.01)

# pelo: casquete bajo + flequillo en bloques + copete
box('pelo_base', (0.435, 0.405, 0.11), (0, 0.005, HZ + 0.185), M['pelo'], 'head', 0.04)
box('pelo_atras', (0.41, 0.075, 0.21), (0, 0.18, HZ + 0.085), M['pelo'], 'head', 0.028)
box('pelo_lado.L', (0.05, 0.27, 0.14), (0.20, 0.03, HZ + 0.115), M['pelo'], 'head', 0.022)
box('pelo_lado.R', (0.05, 0.27, 0.14), (-0.20, 0.03, HZ + 0.115), M['pelo'], 'head', 0.022)
box('flequillo1', (0.17, 0.075, 0.085), (-0.085, -0.168, HZ + 0.168), M['peloL'], 'head', 0.024, rot=(math.radians(15), 0, math.radians(-6)))
box('flequillo2', (0.15, 0.075, 0.08), (0.06, -0.172, HZ + 0.176), M['pelo'], 'head', 0.024, rot=(math.radians(13), 0, math.radians(6)))
box('flequillo3', (0.105, 0.07, 0.072), (0.163, -0.155, HZ + 0.158), M['peloL'], 'head', 0.02, rot=(math.radians(11), 0, math.radians(15)))
box('copete1', (0.13, 0.14, 0.10), (-0.09, -0.03, HZ + 0.245), M['peloL'], 'head', 0.035, rot=(math.radians(-6), math.radians(-14), 0))
box('copete2', (0.15, 0.15, 0.105), (0.03, 0.0, HZ + 0.255), M['pelo'], 'head', 0.035, rot=(math.radians(-4), math.radians(6), 0))
box('copete3', (0.10, 0.12, 0.085), (0.14, 0.03, HZ + 0.235), M['peloL'], 'head', 0.03, rot=(0, math.radians(18), 0))
box('patilla.L', (0.03, 0.075, 0.115), (0.193, -0.085, HZ + 0.06), M['pelo'], 'head', 0.01)
box('patilla.R', (0.03, 0.075, 0.115), (-0.193, -0.085, HZ + 0.06), M['pelo'], 'head', 0.01)

# brazos
for s, n in ((-1, 'R'), (1, 'L')):
    ax = s * ARM_X
    sph(f'hombro.{n}', 0.095, (ax, 0, 1.40), M['sud'], f'upper_arm.{n}')
    box(f'brazo_sup.{n}', (0.15, 0.165, 0.30), (ax, 0, 1.255), M['sud'], f'upper_arm.{n}', 0.028)
    sph(f'codo.{n}', 0.08, (ax, 0, 1.10), M['sudS'], f'forearm.{n}')
    box(f'brazo_inf.{n}', (0.135, 0.148, 0.25), (ax, 0, 0.965), M['sud'], f'forearm.{n}', 0.026)
    box(f'puño.{n}', (0.146, 0.158, 0.055), (ax, 0, 0.848), M['sudS'], f'forearm.{n}', 0.016)
    box(f'mano.{n}', (0.12, 0.14, 0.135), (ax, 0, 0.755), M['piel'], f'hand.{n}', 0.03)
    box(f'pulgar.{n}', (0.048, 0.06, 0.08), (ax - s * 0.072, -0.04, 0.755), M['piel'], f'hand.{n}', 0.015)

# ---------- armature ----------
arm_data = bpy.data.armatures.new('RigBruno')
arm = bpy.data.objects.new('RigBruno', arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def bone(name, head, tail, parent=None):
    b = eb.new(name)
    b.head = Vector(head); b.tail = Vector(tail); b.roll = 0.0
    if parent:
        b.parent = eb[parent]; b.use_connect = False
    return b

bone('root', (0, 0, 0), (0, 0.20, 0))
bone('hips', (0, 0, 0.93), (0, 0, 1.06), 'root')
bone('spine', (0, 0, 1.06), (0, 0, 1.24), 'hips')
bone('chest', (0, 0, 1.24), (0, 0, 1.52), 'spine')
bone('neck', (0, 0, 1.52), (0, 0, 1.58), 'chest')
bone('head', (0, 0, 1.58), (0, 0, 1.93), 'neck')
for s, n in ((-1, 'R'), (1, 'L')):
    bone(f'upper_arm.{n}', (s * ARM_X, 0, 1.40), (s * ARM_X, 0, 1.10), 'chest')
    bone(f'forearm.{n}', (s * ARM_X, 0, 1.10), (s * ARM_X, 0, 0.83), f'upper_arm.{n}')
    bone(f'hand.{n}', (s * ARM_X, 0, 0.83), (s * ARM_X, 0, 0.67), f'forearm.{n}')
    bone(f'thigh.{n}', (s * LEG_X, 0, 0.90), (s * LEG_X, 0, 0.50), 'hips')
    bone(f'shin.{n}', (s * LEG_X, 0, 0.50), (s * LEG_X, 0, 0.11), f'thigh.{n}')
    bone(f'foot.{n}', (s * LEG_X, 0, 0.11), (s * LEG_X, -0.24, 0.06), f'shin.{n}')

# guardar ejes locales para depurar
axes = {}
for b in eb:
    axes[b.name] = {'x': [round(v, 3) for v in b.x_axis], 'y': [round(v, 3) for v in b.y_axis], 'z': [round(v, 3) for v in b.z_axis]}
bpy.ops.object.mode_set(mode='OBJECT')

for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'

# ---------- emparentar partes a huesos ----------
bpy.context.view_layer.update()
for obj, bn in PARTS:
    mw = obj.matrix_world.copy()
    obj.parent = arm
    obj.parent_type = 'BONE'
    obj.parent_bone = bn
    obj.matrix_world = mw
bpy.context.view_layer.update()

# ---------- escena de estudio ----------
piso = box('piso', (14, 14, 0.1), (0, 0, -0.05), M['piso'], '', 0.0)
piso.parent = None
PARTS.pop()
# el piso es objeto normal
piso.location = (0, 0, -0.05)

world = bpy.data.worlds.new('World'); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.012, 0.016, 0.026, 1)
bg.inputs[1].default_value = 1.0

def light(name, typ, loc, target, energy, color=(1, 1, 1), size=1.0):
    ld = bpy.data.lights.new(name, typ)
    ld.energy = energy; ld.color = color
    if typ == 'AREA':
        ld.size = size
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    d = (Vector(target) - Vector(loc)).normalized()
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

light('key', 'AREA', (-2.6, -3.4, 3.4), (0, 0, 1.3), 520, (1.0, 0.93, 0.82), 2.6)
light('fill', 'AREA', (3.2, -2.4, 1.8), (0, 0, 1.1), 130, (0.72, 0.82, 1.0), 3.0)
light('rim', 'AREA', (0.9, 3.2, 2.9), (0, 0, 1.4), 420, (1.0, 0.80, 0.58), 1.8)

# camara
cam_d = bpy.data.cameras.new('Cam'); cam_d.lens = 55
cam = bpy.data.objects.new('Cam', cam_d); scene.collection.objects.link(cam)
scene.camera = cam

def aim(loc, target, lens=55):
    cam.location = Vector(loc); cam_d.lens = lens
    d = (Vector(target) - Vector(loc)).normalized()
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

# motor de render
engines = []
for e in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        scene.render.engine = e
        if scene.render.engine == e:
            engines.append(e); break
    except Exception as ex:
        pass
if not engines:
    scene.render.engine = 'CYCLES'
print('ENGINE', scene.render.engine)
if hasattr(scene, 'eevee'):
    try: scene.eevee.taa_render_samples = 24
    except Exception: pass
scene.render.image_settings.file_format = 'PNG'
scene.render.film_transparent = False
scene.view_settings.view_transform = 'Standard'
try:
    scene.view_settings.look = 'None'
except Exception:
    pass
scene.view_settings.exposure = 0.0

# ---------- guardar blend ----------
blend = os.path.join(OUT, 'bruno3d_v0.02.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend)

# ---------- 6 vistas ----------
scene.render.resolution_x = 540; scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
views = [
    ('s1_front', (0.0, -4.1, 1.15), (0, 0, 0.99), 55),
    ('s2_34', (2.9, -3.0, 1.25), (0, 0, 0.99), 55),
    ('s3_side', (4.1, 0.0, 1.15), (0, 0, 0.99), 55),
    ('s4_back', (-0.6, 4.0, 1.25), (0, 0, 0.99), 55),
    ('s5_face', (0.55, -1.35, 1.80), (0, -0.05, 1.75), 70),
    ('s6_face34', (-0.95, -1.15, 1.82), (0, -0.03, 1.74), 70),
]
info = {'engine': scene.render.engine, 'axes': axes, 'verts': sum(len(o.data.vertices) for o, _ in PARTS)}
with open(os.path.join(OUT, 'p0_info.json'), 'w') as f:
    json.dump(info, f)

for name, loc, tgt, lens in views:
    aim(loc, tgt, lens)
    scene.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)

print('DONE p0b')
