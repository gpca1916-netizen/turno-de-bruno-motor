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
    'cordon': mat('cordon', '#9C8A6E', 0.8),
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
box('cordon_l', (0.012, 0.012, 0.085), (-0.05, -0.170, 1.455), M['cordon'], 'chest', 0.004)
box('cordon_r', (0.012, 0.012, 0.085), (0.05, -0.170, 1.455), M['cordon'], 'chest', 0.004)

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
box('pelo_base', (0.455, 0.425, 0.135), (0, 0.005, HZ + 0.208), M['pelo'], 'head', 0.045)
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

# ================= ANIMACION (se anexa al build) =================
FPS = 24
DUR = 8.0
NFR = int(DUR * FPS)
scene.render.fps = FPS
scene.frame_start = 1
scene.frame_end = NFR

from math import sin, cos, radians, atan2, acos, hypot, pi

def clamp(x, a, b):
    return max(a, min(b, x))

def smooth(x):
    x = clamp(x, 0, 1); return x * x * (3 - 2 * x)

def ramp(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return smooth((t - t0) / (t1 - t0))

def lerp(a, b, k):
    return a + (b - a) * k

# --- caja y tarima ---
carton = mat('carton', '#A67C4E', 0.92)
cintaM = mat('cinta', '#C9A46A', 0.8)
madera = mat('madera', '#7A5A38', 0.9)
maderaS = mat('maderaS', '#5C4128', 0.9)

PALLET_Z = 0.14
BOX_H = 0.40
BOX_Y = -0.47
BOX_FLOOR_Z = PALLET_Z + BOX_H / 2  # centro de la caja sobre la tarima

for i in range(3):
    box(f'tarima_l_{i}', (0.92, 0.14, 0.035), (0, BOX_Y - 0.30 + i * 0.30, PALLET_Z - 0.017), madera, '', 0.006)
for i in range(3):
    box(f'tarima_t_{i}', (0.12, 0.78, 0.085), (-0.36 + i * 0.36, BOX_Y, 0.055), maderaS, '', 0.008)
for i in range(5):
    box(f'tarima_p_{i}', (0.155, 0.82, 0.028), (-0.36 + i * 0.18, BOX_Y, 0.014), maderaS, '', 0.005)
for p, _ in list(PARTS):
    if p.name.startswith('tarima'):
        p.parent = None
        PARTS.remove((p, _))

caja = box('caja', (0.36, 0.32, BOX_H), (0, BOX_Y, BOX_FLOOR_Z), carton, '', 0.012)
PARTS.pop(); caja.parent = None
cinta = box('cinta', (0.062, 0.322, 0.01), (0, 0, 0.201), cintaM, '', 0.002)
PARTS.pop(); cinta.parent = caja; cinta.matrix_parent_inverse = Matrix.Identity(4)
cinta.location = (0, 0, 0.201); cinta.rotation_euler = Euler((0, 0, 0), 'XYZ')
etq = box('etiqueta', (0.14, 0.012, 0.10), (0.08, -0.163, 0.06), mat('etiqueta', '#E6DCC4', 0.8), '', 0.003)
PARTS.pop(); etq.parent = caja; etq.matrix_parent_inverse = Matrix.Identity(4)
etq.location = (0.08, -0.162, 0.05); etq.rotation_euler = Euler((0, 0, 0), 'XYZ')

# --- constantes del rig ---
L1, L2 = 0.40, 0.39
UA, FA = 0.30, 0.27
HIPZ = 0.90
TORSOPIV = 1.06
TORSOLEN = 0.34

PB = arm.pose.bones
for pb in PB:
    pb.rotation_mode = 'XYZ'

def leg_solve(hy, hz, ay, az):
    df = hy - ay
    dd = hz - az
    d = clamp(hypot(df, dd), abs(L1 - L2) + 0.01, L1 + L2 - 0.004)
    alpha = atan2(df, dd)
    beta = acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1))
    delta = pi - acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1))
    return alpha + beta, delta

def arm_solve(sy, sz, wy, wz):
    df = sy - wy
    dd = sz - wz
    d = clamp(hypot(df, dd), abs(UA - FA) + 0.01, UA + FA - 0.004)
    alpha = atan2(df, dd)
    beta = acos(clamp((UA * UA + d * d - FA * FA) / (2 * UA * d), -1, 1))
    delta = pi - acos(clamp((UA * UA + FA * FA - d * d) / (2 * UA * FA), -1, 1))
    return alpha - beta, delta

# --- parametros de la accion ---
BEND_DZ = -0.36
BEND_FWD = 0.05
SPINE_A = 22.0
CHEST_A = 18.0

HANG = (0.30, -0.03, 0.842)
FLOOR = (0.205, BOX_Y, BOX_FLOOR_Z + 0.11)
HOLD = (0.235, -0.40, 1.08)

BLINKS = [0.45, 1.35, 2.55, 3.55, 4.55, 5.6, 6.45, 7.35]

def blink_factor(t):
    for bt in BLINKS:
        dt = t - bt
        if 0 <= dt < 5 / FPS:
            k = int(dt * FPS)
            return [0.35, 0.06, 0.10, 0.55, 1.0][k]
    return 1.0

eyes = [bpy.data.objects[n] for n in ('ojo.L', 'ojo.R', 'pupila.L', 'pupila.R', 'brillo.L', 'brillo.R')]

for fr in range(1, NFR + 1):
    t = (fr - 1) / FPS
    b_down = ramp(t, 0.95, 2.35)
    lift = ramp(t, 3.0, 4.35)
    b = b_down * (1 - lift)          # 1 = agachado
    breathe = sin(2 * pi * t / 3.4)
    n_b = int(t / 3.4)

    # --- torso / cadera ---
    h_dz = BEND_DZ * b + 0.004 * breathe * (1 - b)
    h_fwd = BEND_FWD * b
    spine_rx = radians(SPINE_A * b + 1.0 * breathe * (1 - b))
    chest_rx = radians(CHEST_A * b + 1.1 * sin(2 * pi * t / 3.4 + 0.6) * (1 - b))
    neck_rx = radians(-6.0 * b)
    # cabeza: mira la caja al agacharse; al final mira a camara
    look_r = ramp(t, 0.25, 0.55) * (1 - ramp(t, 1.15, 1.5))
    look_end = ramp(t, 4.7, 5.3)
    head_ry = radians(-13.0 * look_r - 7.0 * look_end)
    head_rx = radians(20.0 * b - 3.0 * look_end + 0.8 * breathe * (1 - b))
    head_rz = radians(2.5 * look_r)
    head_ry += radians(1.2 * sin(2 * pi * t / 5.1) * (1 - b))

    PB['root'].location = (0, 0, 0)
    PB['root'].rotation_euler = (0, 0, 0)
    PB['hips'].location = (0, h_dz, h_fwd)
    PB['hips'].rotation_euler = (0, 0, 0)
    PB['spine'].rotation_euler = (spine_rx, 0, 0)
    PB['chest'].rotation_euler = (chest_rx, 0, 0)
    PB['neck'].rotation_euler = (neck_rx, 0, 0)
    PB['head'].rotation_euler = (head_rx, head_ry, head_rz)

    # --- piernas (pies plantados) ---
    hip_y = -h_fwd
    hip_z = HIPZ + h_dz
    for s, n in ((-1, 'R'), (1, 'L')):
        th, de = leg_solve(hip_y, hip_z, 0.0, 0.11)
        PB[f'thigh.{n}'].rotation_euler = (-th, 0, 0)
        PB[f'shin.{n}'].rotation_euler = (de, 0, 0)
        PB[f'foot.{n}'].rotation_euler = (th - de, 0, 0)

    # --- brazos ---
    theta_torso = radians((SPINE_A + CHEST_A) * b)
    sh_y = -h_fwd - TORSOLEN * sin(theta_torso)
    sh_z = TORSOPIV + h_dz + TORSOLEN * cos(theta_torso)
    for s, n in ((-1, 'R'), (1, 'L')):
        wx = lerp(lerp(HANG[0], FLOOR[0], b_down), HOLD[0], lift)
        wy = lerp(lerp(HANG[1], FLOOR[1], b_down), HOLD[1], lift)
        wz = lerp(lerp(HANG[2], FLOOR[2], b_down), HOLD[2], lift)
        # respiracion: brazos apenas se separan
        wx += 0.004 * breathe
        ts, dfs = arm_solve(sh_y, sh_z, wy, wz)
        d_plan = hypot(sh_y - wy, sh_z - wz)
        inward = math.asin(clamp((0.30 - wx) / max(d_plan, 0.1), -0.6, 0.6))
        PB[f'upper_arm.{n}'].rotation_euler = (-ts, 0, s * inward)
        PB[f'forearm.{n}'].rotation_euler = (-dfs, 0, 0)
        PB[f'hand.{n}'].rotation_euler = (radians(4.0), 0, 0)

    # --- caja ---
    if t >= 2.35:
        wx = lerp(lerp(HANG[0], FLOOR[0], b_down), HOLD[0], lift)
        wy = lerp(lerp(HANG[1], FLOOR[1], b_down), HOLD[1], lift)
        wz = lerp(lerp(HANG[2], FLOOR[2], b_down), HOLD[2], lift)
        caja.location = (0, wy, wz - 0.11)
    else:
        caja.location = (0, BOX_Y, BOX_FLOOR_Z)

    # --- parpados ---
    e = blink_factor(t) if not (2.35 <= t <= 2.95) or True else 1.0
    for ob in eyes:
        ob.scale = (1, e, 1)

    # --- keyframes ---
    for pb in PB:
        pb.keyframe_insert('rotation_euler', frame=fr)
        pb.keyframe_insert('location', frame=fr)
    caja.keyframe_insert('location', frame=fr)
    for ob in eyes:
        ob.keyframe_insert('scale', frame=fr)

# --- camara ---
aim((1.05, -3.55, 1.45), (0, -0.22, 0.98), 45)
scene.render.resolution_x = 540
scene.render.resolution_y = 960
scene.render.image_settings.file_format = 'PNG'
blend = os.path.join(OUT, 'bruno3d_anim_v0.01.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend)

frames_dir = os.path.join(OUT, 'frames')
os.makedirs(frames_dir, exist_ok=True)
full = 'full' in argv
todo = list(range(1, NFR + 1)) if full else [1, 25, 45, 58, 70, 80, 92, 104, 118, 135, 160, 190]
for fr in todo:
    scene.frame_set(fr)
    scene.render.filepath = os.path.join(frames_dir, 'f_%04d.png' % fr)
    bpy.ops.render.render(write_still=True)
print('DONE anim', NFR, 'full' if full else 'preview')
