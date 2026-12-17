"""Genera un modelo 3D de la locomotora Renfe serie 252 (librea Renfe actual).

Versión 5: perfil del frontal, sección y foso del techo, puerta, ventanillas, faros, topes,
pantógrafos, equipos de techo y bogies medidos en el alzado y la planta acotados de wefer.com
(ver FICHA.md, sección «Planos»).

Uso: blender -b --python build_252.py -- <carpeta_salida> [render|bake|all] [muestras]
  render: imágenes de presentación; bake: textura + exportación .glb; all: las dos cosas;
  stats: solo cuenta los triángulos de cada grupo de piezas.
Probado con Blender 4.2 LTS (Cycles en CPU; la librea es un shader OSL que se hornea a textura).
Ejes: X a lo largo de la locomotora, Y transversal, Z vertical (Z=0 cabeza de carril).
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(argv[0] if argv else '.')
MODE = argv[1] if len(argv) > 1 else 'all'
SAMPLES = int(argv[2]) if len(argv) > 2 else 128
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'

# ---------------------------------------------------------------- medidas
L_BUFFERS = 20.38          # longitud entre topes (plano)
XT = L_BUFFERS / 2         # cara de los topes
XB = 9.78                  # punto más adelantado del frontal, a 2,0 m de altura (plano)
HALF_W = 1.50              # media anchura de caja (3,0 m, plano)
FLOOR = 1.34               # bajo de caja en el centro (cota 1340 del plano)
BOGIE_X = 5.25             # 10,5 m entre pivotes (plano)
AXLE_HALF = 1.50           # 3,0 m de empate de bogie (plano)
WHEEL_R = 0.625            # rueda de 1250 mm (supuesto; en el plano mide unos 1,25 m)
GAUGE = 1.668              # ancho ibérico
RAIL_Y = GAUGE / 2 + 0.035
BUFFER_Y = 0.925           # 1850 mm entre centros de topes (plano)
BUFFER_Z = 1.06            # altura de topes (cota 1060 del plano)
PILOT_Z = 0.165            # bajo del quitapiedras (cota 165 del plano)
ROOF_Z = 4.10              # cumbrera del techo (plano)
DOOR_X0, DOOR_X1 = 7.05, 7.72   # puerta de cabina (plano)


def srgb(r, g, b):
    return tuple(pow(c, 2.2) for c in (r, g, b))


def make_mat(name, rgb, rough=0.5, metal=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(*rgb), 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if emit:
        p.inputs['Emission Color'].default_value = (*srgb(*emit), 1)
        p.inputs['Emission Strength'].default_value = strength
    return m


M_DARK = make_mat('Bastidor', (0.13, 0.13, 0.14), 0.6, 0.2)
M_BLACK = make_mat('Negro', (0.04, 0.04, 0.04), 0.5)
M_STEEL = make_mat('Acero', (0.38, 0.38, 0.39), 0.4, 1.0)
M_RUST = make_mat('Rueda', (0.28, 0.22, 0.18), 0.7, 0.3)
M_PURPLE = make_mat('Morado', (0.47, 0.11, 0.32), 0.35)
M_TEXT = make_mat('Rotulo', (0.08, 0.08, 0.08), 0.4)
M_INSUL = make_mat('Aislador', (0.55, 0.30, 0.20), 0.3)
M_HATCH = make_mat('Escotilla', (0.48, 0.49, 0.53), 0.6)
M_PANTO = make_mat('Pantografo', (0.62, 0.62, 0.64), 0.4, 0.6)
M_HEAD = make_mat('Faro', (1, 0.95, 0.8), 0.1, 0, (1.0, 0.93, 0.75), 6.0)
M_TAIL = make_mat('Piloto', (0.5, 0.02, 0.02), 0.2, 0, (0.6, 0.02, 0.02), 0.6)
M_YELLOW = make_mat('Amarillo', (0.9, 0.7, 0.05), 0.5)

loco_parts = []


def finish(o, mat, name, keep=True):
    o.name = name
    o.data.materials.clear()
    o.data.materials.append(mat)
    if keep:
        loco_parts.append(o)
    return o


def box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0, keep=True):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return finish(o, mat, name, keep)


def cyl(name, r, depth, loc, mat, rot=(0, 0, 0), verts=24, keep=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return finish(o, mat, name, keep)


def cyl_between(name, p1, p2, r, mat, verts=12, keep=True):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(p1 + p2) / 2, vertices=verts)
    o = bpy.context.object
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    bpy.ops.object.transform_apply(rotation=True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    return finish(o, mat, name, keep)


def text_mesh(name, body, size, loc, rot, mat, extrude=0.0, keep=True, res=2):
    """Texto en malla. Los números pequeños van planos y con curvas simples: con relieve y la
    resolución por defecto costaban casi 2000 triángulos cada uno."""
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.size = size
    t.data.extrude = extrude
    t.data.resolution_u = res
    t.data.align_x = 'CENTER'
    t.data.align_y = 'CENTER'
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    return finish(o, mat, name, keep)


def _text_object(body, size, extrude=0.0, res=4):
    bpy.ops.object.text_add(location=(0, 0, 0))
    t = bpy.context.object
    t.data.body = body
    t.data.size = size
    t.data.extrude = extrude
    t.data.resolution_u = res
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object


def _bounds(o):
    xs = [v.co.x for v in o.data.vertices]
    ys = [v.co.y for v in o.data.vertices]
    return min(xs), max(xs), min(ys), max(ys)


def make_logo(name, body, width, mat, extrude=0.004, descender=False, yscale=0.80):
    """Logotipo en el plano XY (mirando a +Z) centrado en el origen y con la anchura pedida."""
    probe = _text_object(body, 1.0)
    b = _bounds(probe)
    bpy.data.objects.remove(probe, do_unlink=True)
    k = width / (b[1] - b[0])
    parts = [_text_object(body, k, extrude)]
    if descender and 'f' in body:
        i = body.index('f')
        prev = _text_object(body[:i], k)
        left = _bounds(prev)[1]
        bpy.data.objects.remove(prev, do_unlink=True)
        upto = _text_object(body[:i + 1], k)
        stem = [v.co.x for v in upto.data.vertices if v.co.x > left and v.co.y < 0.03 * k]
        bpy.data.objects.remove(upto, do_unlink=True)
        x0, x1 = min(stem), max(stem)
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, -0.06 * k, 0))
        c = bpy.context.object
        c.scale = (x1 - x0, 0.16 * k, 2 * extrude)
        bpy.ops.object.transform_apply(scale=True)
        parts.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    o = bpy.context.object
    bx = _bounds(o)
    cx, cy = (bx[0] + bx[1]) / 2, (bx[2] + bx[3]) / 2
    for v in o.data.vertices:
        v.co.x -= cx
        v.co.y = (v.co.y - cy) * yscale  # el logotipo real es más ancho que alto
    return finish(o, mat, name)


# ---------------------------------------------------------------- caja
# Perfil del frontal en el eje (alzado lateral del plano): retroceso respecto a XB por altura.
# Casi vertical hasta 2,0 m, parabrisas recto inclinado unos 27°, esquina del techo a 3,88 m
# y el techo de la cabina sube hasta la cumbrera unos 2,9 m más atrás.
LEAN_Z = [1.34, 1.62, 1.84, 2.01, 2.31, 2.80, 3.30, 3.77, 3.84, 3.90, 3.96, 4.02, 4.07, ROOF_Z]
LEAN_L = [0.11, 0.06, 0.04, 0.00, 0.11, 0.36, 0.62, 0.86, 0.93, 1.07, 1.40, 1.85, 2.40, 2.90]


def lean(z):
    """Retroceso del frontal respecto a XB según la altura (Catmull-Rom sobre la tabla)."""
    Z, L = LEAN_Z, LEAN_L
    if z <= Z[0]:
        return L[0]
    if z >= Z[-1]:
        return L[-1]
    i = max(k for k in range(len(Z) - 1) if Z[k] <= z)
    t = (z - Z[i]) / (Z[i + 1] - Z[i])
    h = Z[i + 1] - Z[i]

    def slope(k):
        a, b = max(k - 1, 0), min(k + 1, len(Z) - 1)
        return (L[b] - L[a]) / (Z[b] - Z[a])
    m0, m1 = slope(i) * h, slope(i + 1) * h
    t2, t3 = t * t, t * t * t
    return ((2 * t3 - 3 * t2 + 1) * L[i] + (t3 - 2 * t2 + t) * m0
            + (-2 * t3 + 3 * t2) * L[i + 1] + (t3 - t2) * m1)


def plan(y):
    """Redondeo en planta de las esquinas del frontal."""
    ay = abs(y)
    r = 0.34
    d = ay - (HALF_W - r)
    c = 0.0 if d <= 0 else r - math.sqrt(max(0.0, r * r - d * d))
    return c + 0.08 * (ay / HALF_W) ** 2


def xnose(y, z):
    return XB - lean(z) - plan(y)


# Media sección de la caja (alzado frontal del plano): costado vertical hasta 3,12 m,
# faldón inclinado de las rejillas entre 3,27 y 3,80 m y techo curvo hasta la cumbrera.
HALF_PROFILE = (
    [(0.0, FLOOR), (0.8, FLOOR), (1.36, FLOOR), (1.44, FLOOR + 0.04), (1.49, FLOOR + 0.12),
     (1.50, FLOOR + 0.22)]
    + [(HALF_W, z) for z in (1.70, 1.85, 2.0, 2.2, 2.4, 2.6, 2.8, 3.0, 3.12)]
    + [(1.49, 3.20), (1.46, 3.27), (1.38, 3.40), (1.30, 3.53), (1.22, 3.67), (1.14, 3.80),
       (1.02, 3.91), (0.88, 3.98), (0.70, 4.04), (0.45, 4.08), (0.20, 4.095), (0.0, ROOF_Z)]
)
PROFILE = HALF_PROFILE + [(-y, z) for (y, z) in reversed(HALF_PROFILE[1:-1])]

# Entre las cabinas el techo está rebajado (alzado y planta del plano): entre los faldones de
# las rejillas queda un foso casi plano a 3,82 m donde van los pantógrafos y la alta tensión.
# Termina en una pared a 45° desde X = ±7,03; detrás, el techo de la cabina sigue el perfil
# completo hasta la cumbrera.
WELL_X = 7.03              # fin del foso del techo (pie de la pared)
WELL_Z = 3.82              # suelo del foso
WELL_Y = 1.14              # borde del foso: arranque del faldón de las rejillas


def cut_roof_well(o):
    """Vacía el foso del techo con un prisma de paredes a 45° (resta booleana exacta)."""
    bm = bmesh.new()
    h = 1.0
    pts = [(-WELL_X, WELL_Z), (WELL_X, WELL_Z), (WELL_X + h, WELL_Z + h), (-WELL_X - h, WELL_Z + h)]
    a = [bm.verts.new((x, -WELL_Y, z)) for x, z in pts]
    b = [bm.verts.new((x, WELL_Y, z)) for x, z in pts]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('CorteFoso')
    bm.to_mesh(me)
    bm.free()
    cut = bpy.data.objects.new('CorteFoso', me)
    bpy.context.collection.objects.link(cut)
    mod = o.modifiers.new('foso', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cut
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='foso')
    bpy.data.objects.remove(cut, do_unlink=True)


def build_shell():
    bm = bmesh.new()
    x0 = XB - 3.5
    mids = [-x0 + 2 * x0 * i / 24 for i in range(25)]
    end_t = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.68, 0.76, 0.83, 0.89, 0.94, 0.97, 0.99, 1.0]
    rings = []
    # extremo -X (de nariz hacia dentro), tramo central, extremo +X
    for t in reversed(end_t[1:]):
        rings.append([bm.verts.new((-(x0 + t * (xnose(y, z) - x0)), y, z)) for (y, z) in PROFILE])
    for x in mids:
        rings.append([bm.verts.new((x, y, z)) for (y, z) in PROFILE])
    for t in end_t[1:]:
        rings.append([bm.verts.new((x0 + t * (xnose(y, z) - x0), y, z)) for (y, z) in PROFILE])
    n = len(PROFILE)
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    # tapas frontales: anillos concéntricos proyectados sobre la superficie del frontal
    zc = 2.6
    K = 18
    for sgn, outer in ((1, rings[-1]), (-1, rings[0])):
        prev = outer
        for k in range(1, K):
            f = 1 - k / K
            ring = []
            for (y, z) in PROFILE:
                yy, zz = f * y, zc + f * (z - zc)
                ring.append(bm.verts.new((sgn * xnose(yy, zz), yy, zz)))
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((prev[i], prev[j], ring[j], ring[i]))
            prev = ring
        c = bm.verts.new((sgn * xnose(0, zc), 0, zc))
        for i in range(n):
            bm.faces.new((prev[i], prev[(i + 1) % n], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('Caja')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('Caja', me)
    bpy.context.collection.objects.link(o)
    cut_roof_well(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    o.select_set(False)
    return o


def livery_material():
    scene.render.engine = 'CYCLES'
    scene.cycles.shading_system = True
    txt = bpy.data.texts.new('livery_252.osl')
    with open(os.path.join(HERE, 'livery_252.osl')) as fh:
        src = fh.read()
    # el shader usa las mismas medidas que la geometría
    src = (src.replace('@N@', str(len(LEAN_Z)))
              .replace('@LEAN_Z@', ', '.join(f'{v:.3f}' for v in LEAN_Z))
              .replace('@LEAN_L@', ', '.join(f'{v:.3f}' for v in LEAN_L))
              .replace('@XB@', f'{XB:.3f}').replace('@FLOOR@', f'{FLOOR:.3f}')
              .replace('@DOOR_X0@', f'{DOOR_X0:.3f}').replace('@DOOR_X1@', f'{DOOR_X1:.3f}'))
    txt.write(src)
    m = bpy.data.materials.new('Librea_252')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sc = nt.nodes.new('ShaderNodeScript')
    sc.mode = 'INTERNAL'
    sc.script = txt
    nt.links.new(tc.outputs['Object'], sc.inputs['Po'])
    nt.links.new(tc.outputs['Normal'], sc.inputs['No'])
    nt.links.new(sc.outputs['Col'], p.inputs['Base Color'])
    nt.links.new(sc.outputs['Rough'], p.inputs['Roughness'])
    p.inputs['Coat Weight'].default_value = 0.25
    return m


shell = build_shell()
shell_mat = livery_material()
shell.data.materials.append(shell_mat)

# ---------------------------------------------------------------- bastidor y bajos
box('Bastidor', (2 * (XB - 0.3), 2.86, 0.16), (0, 0, FLOOR - 0.08), M_DARK)
box('Equipos', (5.6, 2.3, 0.62), (0, 0, FLOOR - 0.47), M_DARK, bevel=0.03)
for sx in (-1, 1):
    # traviesa de pivote: baja de la caja hasta la cara superior de los flexicoil (1,03 m)
    box(f'TraviesaPivote_{sx}', (0.9, 2.45, FLOOR - 0.16 - 1.03), (sx * BOGIE_X, 0, (FLOOR - 0.16 + 1.03) / 2),
        M_DARK, bevel=0.02)
for sx in (-1, 1):
    box(f'Deposito_{sx}', (1.2, 0.5, 0.45), (sx * 1.2, 1.05, FLOOR - 0.38), M_DARK, bevel=0.02)
    box(f'Deposito2_{sx}', (1.2, 0.5, 0.45), (sx * 1.2, -1.05, FLOOR - 0.38), M_DARK, bevel=0.02)

for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    # traviesa de testero y topes
    xh = XB - lean(FLOOR)          # frontal de la caja a la altura del bastidor
    # faldón bajo la cabina, entre el testero y el bogie (plano: baja hasta 0,87 m)
    box(f'Faldon_{tag}', (1.45, 2.9, FLOOR - 0.87), (sgn * 8.45, 0, (FLOOR + 0.87) / 2), M_DARK, bevel=0.03)
    box(f'Testero_{tag}', (0.32, 2.8, 0.48), (sgn * (xh - 0.16), 0, 1.04), M_DARK, bevel=0.02)
    for sy in (1, -1):
        cyl(f'TopeCuerpo_{tag}{sy}', 0.10, XT - xh, (sgn * (xh + XT) / 2, sy * BUFFER_Y, BUFFER_Z), M_DARK,
            rot=(0, math.pi / 2, 0))
        cyl(f'TopePlato_{tag}{sy}', 0.19, 0.05, (sgn * (XT - 0.025), sy * BUFFER_Y, BUFFER_Z), M_STEEL,
            rot=(0, math.pi / 2, 0), verts=32)
    # gancho y mangueras
    box(f'Gancho_{tag}', (XT - xh - 0.06, 0.1, 0.12), (sgn * (xh + XT - 0.06) / 2, 0, 1.0), M_DARK)  # tras los topes
    cyl_between(f'Manga1_{tag}', (sgn * (xh + 0.05), 0.35, 0.95), (sgn * (xh + 0.30), 0.38, 0.72), 0.035, M_BLACK)
    cyl_between(f'Manga2_{tag}', (sgn * (xh + 0.05), -0.35, 0.95), (sgn * (xh + 0.30), -0.38, 0.72), 0.035, M_YELLOW)
    # quitapiedras (rejilla inclinada)
    bm = bmesh.new()
    xa, xb = sgn * (xh - 0.05), sgn * (xh + 0.30)
    v = [bm.verts.new(p) for p in ((xa, -1.30, 0.74), (xa, 1.30, 0.74), (xb, 1.05, PILOT_Z),
                                   (xb, -1.05, PILOT_Z))]
    bm.faces.new(v)
    me = bpy.data.meshes.new('Quitapiedras')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('Quitapiedras', me)
    bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    sol = o.modifiers.new('s', 'SOLIDIFY')
    sol.thickness = 0.03
    finish(o, M_DARK, f'Quitapiedras_{tag}')
    # estribos y asideros de la puerta de cabina (plano: puerta entre X = 7,05 y 7,72 m)
    xd = (DOOR_X0 + DOOR_X1) / 2
    for sy in (1, -1):
        for k, zz in enumerate((0.95, 1.22)):
            box(f'Estribo_{tag}{sy}{k}', (0.6, 0.22, 0.03), (sgn * xd, sy * 1.40, zz), M_DARK)
        for xe in (DOOR_X0 - 0.10, DOOR_X1 + 0.09):
            cyl_between(f'Asidero_{tag}{sy}{xe}', (sgn * xe, sy * 1.545, 1.30), (sgn * xe, sy * 1.545, 2.74),
                        0.016, M_STEEL, verts=8)
        # dos luces redondas en la puerta
        for zz in (1.84, 2.27):
            cyl(f'Galibo_{tag}{sy}{zz}', 0.045, 0.02, (sgn * (DOOR_X1 - 0.13), sy * 1.505, zz), M_STEEL,
                rot=(math.pi / 2, 0, 0), verts=16)

    # faros inferiores: proyector exterior, piloto rojo y rejilla interior
    rz = math.pi / 2 if sgn > 0 else -math.pi / 2
    # plano (alzado frontal): caja de faros entre 0,39 y 1,05 m del eje y entre 1,56 y 1,80 m de altura
    for sy in (1, -1):
        zf, yf = 1.68, sy * 0.72
        xf = sgn * (xnose(yf, zf) + 0.012)
        box(f'CajaFaro_{tag}{sy}', (0.05, 0.66, 0.24), (xf, yf, zf), M_BLACK, bevel=0.015)
        cyl(f'Faro_{tag}{sy}', 0.09, 0.03, (xf + sgn * 0.026, sy * 0.88, zf), M_HEAD, rot=(0, math.pi / 2, 0))
        cyl(f'Piloto_{tag}{sy}', 0.045, 0.03, (xf + sgn * 0.026, sy * 0.68, zf), M_TAIL, rot=(0, math.pi / 2, 0))
        for k in range(5):
            box(f'Raya_{tag}{sy}{k}', (0.01, 0.16, 0.018), (xf + sgn * 0.027, sy * 0.49, zf - 0.07 + k * 0.035), M_DARK)
    # faro superior doble, apoyado en el frontal inclinado por encima del parabrisas
    zt = 3.62
    lp = (lean(zt + 0.01) - lean(zt - 0.01)) / 0.02
    nrm = Vector((sgn, 0, lp)).normalized()
    ps = Vector((sgn * xnose(0, zt), 0, zt))
    box(f'CajaFaroAlto_{tag}', (0.05, 0.44, 0.17), ps + nrm * 0.02, M_BLACK, rot=(0, -sgn * math.atan(lp), 0),
        bevel=0.01)
    for sy in (1, -1):
        c = ps + nrm * 0.045 + Vector((0, sy * 0.10, 0))
        cyl_between(f'FaroAlto_{tag}{sy}', c - nrm * 0.01, c + nrm * 0.01, 0.06, M_HEAD, verts=20)
    # limpiaparabrisas sobre el cristal inclinado
    for y0 in (0.42, -0.68):
        p1 = Vector((sgn * (xnose(y0, 2.68) + 0.02), y0, 2.68))
        p2 = Vector((sgn * (xnose(y0 - 0.28, 3.20) + 0.02), y0 - 0.28, 3.20))
        cyl_between(f'Limpia_{tag}{y0}', p1, p2, 0.013, M_BLACK, verts=6)
    # rótulos del frontal
    lg = make_logo(f'LogoFrontal_{tag}', 'renfe', 0.56, M_PURPLE, extrude=0.003, descender=True)
    lg.location = (sgn * (xnose(0, 1.66) + 0.006), 0, 1.66)
    lg.rotation_euler = (math.pi / 2, 0, rz)
    num_y = -0.93 * sgn  # bajo el faro izquierdo, visto de frente
    text_mesh(f'Numero_{tag}', '252-016-1', 0.075, (sgn * (xnose(num_y, 1.43) + 0.01), num_y, 1.43),
              (math.pi / 2, 0, rz), M_TEXT)

# logo lateral grande y centrado (unos 4,4 m de ancho), en los dos costados
for sy in (1, -1):
    lg = make_logo(f'LogoLateral_{sy}', 'renfe', 4.4, M_PURPLE, extrude=0.004, descender=True)
    lg.location = (0, sy * (HALF_W + 0.004), 2.42)
    lg.rotation_euler = (math.pi / 2, 0, math.pi if sy > 0 else 0)
    # número bajo el extremo derecho del logo (visto desde fuera), sobre los filetes
    xr = -sy * 2.75
    text_mesh(f'NumLat_{sy}', '252-016-1', 0.12, (xr, sy * (HALF_W + 0.003), 1.86),
              (math.pi / 2, 0, math.pi if sy > 0 else 0), M_TEXT)

# ---------------------------------------------------------------- techo
# Medido en el alzado y en la planta del plano (X desde el centro, Y hacia arriba en la planta).
# Todo apoya en el suelo del foso (WELL_Z). Pantógrafo bajado: el frotador queda a 4,31 m.
PANTO_Z = 4.04             # cara superior del bastidor del pantógrafo, sobre sus aisladores
BUS_Z = 4.07               # barra de alta tensión


def insulator(name, x, y, z0, z1, r=0.045, sheds=2, shed_r=0.095, cap=True):
    """Aislador de techo: núcleo, faldas y casquillo metálico arriba."""
    cyl(f'{name}_n', r, z1 - z0, (x, y, (z0 + z1) / 2), M_INSUL, verts=8)
    for k in range(sheds):
        zk = z0 + (z1 - z0) * (k + 1) / (sheds + 1)
        cyl(f'{name}_f{k}', shed_r, 0.018, (x, y, zk), M_INSUL, verts=10)
    if cap:
        cyl(f'{name}_c', r * 1.35, 0.025, (x, y, z1 - 0.0125), M_STEEL, verts=8)


for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    base_x = sgn * 5.65                                       # aisladores a ±5,24 y ±6,07
    # chapa desmontable del techo bajo el pantógrafo y sus equipos (planta: X 4,0–6,55)
    box(f'PanelPanto_{tag}', (2.56, 2.0, 0.03), (sgn * 5.28, 0.08, WELL_Z + 0.0), M_HATCH, bevel=0.01)
    for dx in (-0.415, 0.415):
        for dy in (-0.40, 0.40):
            insulator(f'Aisl_{tag}{dx}{dy}', base_x + dx, dy, WELL_Z + 0.015, PANTO_Z - 0.04, r=0.05, sheds=2,
                      shed_r=0.10)
    pan = []
    pan.append(box(f'PantoBase_{tag}', (0.95, 0.95, 0.04), (base_x, 0, PANTO_Z - 0.02), M_PANTO, keep=False))
    pan.append(box(f'PantoMuelles_{tag}', (0.30, 0.55, 0.10), (base_x + sgn * 0.30, 0, PANTO_Z + 0.03), M_DARK,
                   bevel=0.01, keep=False))
    hinge = Vector((base_x + sgn * 0.30, 0, PANTO_Z + 0.07))
    knee = Vector((sgn * 7.50, 0, PANTO_Z + 0.15))           # el codo apunta a la cabina
    head = Vector((sgn * 5.25, 0, PANTO_Z + 0.23))
    for dy in (-0.22, 0.22):
        pan.append(cyl_between(f'BrazoInf_{tag}{dy}', hinge + Vector((0, dy, 0)), knee + Vector((0, dy * 0.3, 0)),
                               0.03, M_PANTO, keep=False))
    pan.append(cyl_between(f'BrazoSup_{tag}', knee, head, 0.022, M_PANTO, keep=False))
    pan.append(cyl_between(f'Amort_{tag}', hinge + Vector((0, 0.3, -0.03)), (hinge + knee) / 2 + Vector((0, 0.1, 0)),
                           0.025, M_DARK, keep=False))
    for dx in (-0.12, 0.12):
        hx = head + Vector((dx, 0, 0.02))
        pan.append(cyl_between(f'Mesilla_{tag}{dx}', hx + Vector((0, -0.8, 0)), hx + Vector((0, 0.8, 0)),
                               0.02, M_DARK, verts=8, keep=False))
        for sy in (-1, 1):
            pan.append(cyl_between(f'Cuerno_{tag}{dx}{sy}', hx + Vector((0, sy * 0.8, 0)),
                                   hx + Vector((0, sy * 0.98, -0.12)), 0.016, M_PANTO, verts=8, keep=False))
    pan.append(cyl_between(f'Soporte_{tag}', head + Vector((0, -0.5, 0)), head + Vector((0, 0.5, 0)), 0.018,
                           M_PANTO, verts=8, keep=False))
    bpy.ops.object.select_all(action='DESELECT')
    for o in pan:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pan[0]
    bpy.ops.object.join()
    p = bpy.context.object
    p.name = f'Pantografo_{tag}'
    scene.cursor.location = (base_x, 0, PANTO_Z - 0.02)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    loco_parts.append(p)

# Equipos junto al pantógrafo B (planta: X −4,9 a −4,3): seccionador con su disco, pararrayos y
# una caja pequeña. Junto al pantógrafo A (X 4,1 a 4,9): caja del seccionador y aisladores.
box('BaseEquiposB', (0.55, 0.85, 0.06), (-4.60, 0.02, WELL_Z + 0.03), M_DARK, bevel=0.01)
insulator('AislSecB', -4.62, 0.55, WELL_Z + 0.06, 3.98, sheds=1)
cyl('DiscoSecB', 0.135, 0.035, (-4.62, 0.55, 4.08), M_STEEL, rot=(math.pi / 2, 0, 0), verts=20)
insulator('PararrayosB', -4.40, -0.34, WELL_Z + 0.06, 4.08, r=0.055, sheds=4, shed_r=0.10)
box('CajaTecho', (0.26, 0.26, 0.12), (-4.30, 0.87, WELL_Z + 0.06), M_DARK, bevel=0.01)
box('SeccionadorA', (0.43, 0.95, 0.12), (4.62, 0.15, WELL_Z + 0.075), M_DARK, bevel=0.015)
box('TapaSeccionadorA', (0.22, 0.34, 0.05), (4.64, 0.25, WELL_Z + 0.16), M_BLACK, bevel=0.01)
insulator('AislFinA', 4.18, 0.70, WELL_Z + 0.015, BUS_Z - 0.03, sheds=2)
for k, yy in enumerate((0.39, 0.23)):
    insulator(f'AislPeqA{k}', 4.29, yy, WELL_Z + 0.015, 3.97, r=0.035, sheds=1, shed_r=0.07)
insulator('PararrayosA', 4.59, -0.50, WELL_Z + 0.015, 4.05, r=0.055, sheds=3, shed_r=0.10)
insulator('AislPeqA2', 4.21, -0.28, WELL_Z + 0.015, 3.95, r=0.035, sheds=1, shed_r=0.07)

# Barra de alta tensión: de un pantógrafo a otro por el eje, con dos quiebros en S (planta)
BUS = [(-5.25, -0.40), (-4.40, -0.34), (-3.60, -0.36), (-3.30, -0.36), (-3.05, -0.25), (-2.85, -0.08),
       (-2.62, 0.0), (2.50, 0.0), (2.75, 0.10), (3.00, 0.30), (3.25, 0.47), (3.54, 0.60), (4.18, 0.70),
       (5.25, 0.40)]
for i, ((xa, ya), (xb_, yb)) in enumerate(zip(BUS[:-1], BUS[1:])):
    za = PANTO_Z if i == 0 else BUS_Z
    zb_ = PANTO_Z if i == len(BUS) - 2 else BUS_Z
    cyl_between(f'BarraAT_{i}', (xa, ya, za), (xb_, yb, zb_), 0.02, M_STEEL, verts=8)
for k, (x, y) in enumerate([(-3.60, -0.36), (-2.39, 0.0), (-1.42, 0.0), (-0.40, 0.0), (0.31, 0.0), (1.33, 0.0),
                            (2.35, 0.0), (3.54, 0.60)]):
    insulator(f'AislBarra_{k}', x, y, WELL_Z + 0.0, BUS_Z - 0.03, sheds=2)

# Disyuntor principal (planta: círculos de 0,54 m en X 1,87, colgado de la barra)
cyl('BaseDisyuntor', 0.27, 0.03, (1.87, -0.34, WELL_Z + 0.01), M_DARK, verts=24)
insulator('Disyuntor', 1.87, -0.34, WELL_Z + 0.02, 3.99, r=0.08, sheds=2, shed_r=0.13, cap=False)
cyl('CamaraDisyuntor', 0.11, 0.17, (1.87, -0.34, 4.075), M_STEEL, verts=16)
cyl_between('BarraDisyuntor', (1.87, 0.0, BUS_Z), (1.87, -0.34, BUS_Z), 0.02, M_STEEL, verts=8)

# Rejillas de ventilación del techo (planta: dos cuadros oscuros a un lado y otro del eje)
for name, (xc, yc) in (('RejTechoB', (-3.32, 0.71)), ('RejTechoA', (3.30, -0.52))):
    box(name, (1.0, 0.64, 0.05), (xc, yc, WELL_Z + 0.015), M_BLACK, bevel=0.01)
    for k in range(7):
        box(f'{name}_l{k}', (0.03, 0.60, 0.02), (xc - 0.42 + k * 0.14, yc, WELL_Z + 0.05), M_DARK)
# junta transversal del techo en el centro
box('JuntaTecho', (0.05, 2.1, 0.03), (-0.03, 0.05, WELL_Z - 0.005), M_DARK)


# ---------------------------------------------------------------- bogies y ejes
# Medido en el alzado del plano (bogie de la izquierda, centro en x = 253,5 px):
# bastidor lateral de 4,4 m con la cara superior a 1,03 m; entre las ruedas baja en U hasta
# 0,38 m para alojar dos muelles flexicoil por lado (de 0,47 a 1,03 m); sobre cada caja de
# grasa el bastidor queda a 0,88 m y apoya en dos muelles primarios.
FRAME_Y = 1.02             # eje del larguero, por fuera de las ruedas
FRAME_PROFILE = [          # (dx desde el pivote, z), contorno del larguero visto de lado
    (-2.20, 1.03), (-0.62, 1.03), (-0.50, 0.47), (0.50, 0.47), (0.62, 1.03), (2.20, 1.03),
    (2.20, 0.80), (1.90, 0.80), (1.84, 0.88), (1.16, 0.88), (1.06, 0.80), (0.72, 0.42),
    (0.58, 0.38), (-0.58, 0.38), (-0.72, 0.42), (-1.06, 0.80), (-1.16, 0.88), (-1.84, 0.88),
    (-1.90, 0.80), (-2.20, 0.80)]
M_SPRING = make_mat('Muelle', (0.20, 0.20, 0.21), 0.5, 0.4)
M_DISC = make_mat('Disco', (0.30, 0.30, 0.31), 0.35, 0.8)


def prism(name, pts_xz, y0, y1, mat, keep=True):
    """Prisma de contorno `pts_xz` (en el plano XZ) entre y0 e y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts_xz]
    b = [bm.verts.new((x, y1, z)) for x, z in pts_xz]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(a)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, mat, name, keep)


def coil(name, center_xy, r, wire, z0, z1, turns, seg, sides, mat, keep=True):
    """Muelle helicoidal: tubo de radio `wire` sobre una hélice de radio `r` entre z0 y z1."""
    cx, cy = center_xy
    bm = bmesh.new()
    rings = []
    n = int(turns * seg) + 1
    for i in range(n):
        t = i / (n - 1)
        ang = 2 * math.pi * turns * t
        c = Vector((cx + r * math.cos(ang), cy + r * math.sin(ang), z0 + wire + t * (z1 - z0 - 2 * wire)))
        radial = Vector((math.cos(ang), math.sin(ang), 0))
        ring = []
        for k in range(sides):
            phi = 2 * math.pi * k / sides
            ring.append(bm.verts.new(c + wire * (math.cos(phi) * radial + math.sin(phi) * Vector((0, 0, 1)))))
        rings.append(ring)
    for ra, rb in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            m = (k + 1) % sides
            bm.faces.new((ra[k], ra[m], rb[m], rb[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, mat, name, keep)


wheelsets = []
for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    bx = sgn * BOGIE_X
    bog = []
    for sy in (1, -1):
        y = sy * FRAME_Y
        # bastidor lateral con el vientre bajado entre ruedas (asiento de los flexicoil)
        bog.append(prism(f'Larguero_{tag}{sy}', [(bx + dx, z) for dx, z in FRAME_PROFILE],
                         y - 0.11, y + 0.11, M_DARK, keep=False))
        # dos muelles flexicoil por lado, del vientre del bastidor a la traviesa de la caja
        for dx in (-0.165, 0.165):
            bog.append(coil(f'Flexicoil_{tag}{sy}{dx}', (bx + dx, y), 0.12, 0.024, 0.47, 1.03, 5.5,
                            10, 4, M_SPRING, keep=False))
        for ax in (-AXLE_HALF, AXLE_HALF):
            inward = -1 if ax > 0 else 1          # hacia el centro del bogie
            # caja de grasa con tapa y sus dos muelles primarios
            bog.append(box(f'CajaGrasa_{tag}{sy}{ax}', (0.30, 0.22, 0.30), (bx + ax, y, WHEEL_R), M_DARK,
                           bevel=0.03, keep=False))
            bog.append(cyl(f'TapaGrasa_{tag}{sy}{ax}', 0.10, 0.06, (bx + ax, sy * (FRAME_Y + 0.13), WHEEL_R),
                           M_STEEL, rot=(math.pi / 2, 0, 0), verts=12, keep=False))
            for dx in (-0.25, 0.25):
                bog.append(box(f'Ala_{tag}{sy}{ax}{dx}', (0.16, 0.20, 0.04), (bx + ax + dx, y, 0.56), M_DARK,
                               keep=False))
                bog.append(coil(f'Primario_{tag}{sy}{ax}{dx}', (bx + ax + dx, y), 0.075, 0.018, 0.58, 0.88, 3.5,
                                8, 4, M_SPRING, keep=False))
            # pinza del freno de disco, hacia el centro del bogie
            bog.append(box(f'Pinza_{tag}{sy}{ax}', (0.14, 0.12, 0.22), (bx + ax + inward * 0.40, sy * 0.89, 0.86),
                           M_BLACK, bevel=0.02, keep=False))
            # quitapiedras de rueda en los extremos del bogie
            if (ax > 0) == (sgn > 0):
                bog.append(box(f'Limpiavia_{tag}{sy}', (0.04, 0.22, 0.42), (bx + ax - inward * 0.72, sy * 0.80, 0.33),
                               M_DARK, keep=False))
        # amortiguador vertical secundario y amortiguador de lazo (horizontal)
        bog.append(cyl_between(f'AmortV_{tag}{sy}', (bx - 0.72, sy * (FRAME_Y + 0.16), 0.50),
                               (bx - 0.72, sy * (FRAME_Y + 0.16), 1.12), 0.05, M_YELLOW, verts=10, keep=False))
        bog.append(cyl_between(f'AmortL_{tag}{sy}', (bx + 0.60, sy * (FRAME_Y + 0.17), 0.95),
                               (bx + 1.20, sy * (FRAME_Y + 0.17), 0.95), 0.055, M_YELLOW, verts=10, keep=False))
    # traviesa central (une los vientres de los largueros) y testeros del bogie
    bog.append(box(f'Travesano_{tag}', (0.9, 2 * FRAME_Y, 0.20), (bx, 0, 0.46), M_DARK, keep=False))
    for dx in (-2.12, 2.12):
        bog.append(box(f'TesteroBogie_{tag}{dx}', (0.12, 2 * FRAME_Y + 0.2, 0.16), (bx + dx, 0, 0.88), M_DARK,
                       keep=False))
    for ax in (-AXLE_HALF, AXLE_HALF):
        bog.append(cyl(f'Motor_{tag}{ax}', 0.38, 1.0, (bx + ax * 0.45, 0, 0.62), M_DARK,
                       rot=(math.pi / 2, 0, 0), keep=False))
    bpy.ops.object.select_all(action='DESELECT')
    for o in bog:
        o.select_set(True)
    bpy.context.view_layer.objects.active = bog[0]
    bpy.ops.object.join()
    b = bpy.context.object
    b.name = f'Bogie_{tag}'
    # origen del bogie en su pivote (centro, a la altura de los ejes) para poder girarlo en curva
    scene.cursor.location = (bx, 0, WHEEL_R)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    loco_parts.append(b)
    for k, ax in enumerate((-AXLE_HALF, AXLE_HALF)):
        ws = []
        ws.append(cyl(f'Eje_{tag}{k}', 0.08, 2.3, (bx + ax, 0, WHEEL_R), M_STEEL, rot=(math.pi / 2, 0, 0), keep=False))
        for sy in (1, -1):
            ws.append(cyl(f'Rueda_{tag}{k}{sy}', WHEEL_R, 0.14, (bx + ax, sy * 0.80, WHEEL_R), M_RUST,
                          rot=(math.pi / 2, 0, 0), verts=40, keep=False))
            ws.append(cyl(f'Pestana_{tag}{k}{sy}', WHEEL_R + 0.03, 0.03, (bx + ax, sy * 0.725, WHEEL_R), M_RUST,
                          rot=(math.pi / 2, 0, 0), verts=40, keep=False))
            ws.append(cyl(f'Llanta_{tag}{k}{sy}', WHEEL_R + 0.001, 0.08, (bx + ax, sy * 0.835, WHEEL_R), M_STEEL,
                          rot=(math.pi / 2, 0, 0), verts=40, keep=False))
            ws.append(cyl(f'Cubo_{tag}{k}{sy}', 0.2, 0.18, (bx + ax, sy * 0.86, WHEEL_R), M_DARK,
                          rot=(math.pi / 2, 0, 0), verts=20, keep=False))
            ws.append(cyl(f'Disco_{tag}{k}{sy}', 0.46, 0.03, (bx + ax, sy * 0.885, WHEEL_R), M_DISC,
                          rot=(math.pi / 2, 0, 0), verts=28, keep=False))
        bpy.ops.object.select_all(action='DESELECT')
        for o in ws:
            o.select_set(True)
        bpy.context.view_layer.objects.active = ws[0]
        bpy.ops.object.join()
        w = bpy.context.object
        w.name = f'Eje_{tag}{k + 1}'
        scene.cursor.location = (bx + ax, 0, WHEEL_R)
        bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
        # los ejes cuelgan del bogie: giran con él en las curvas
        w.parent = b
        w.matrix_parent_inverse = b.matrix_world.inverted()
        loco_parts.append(w)
        wheelsets.append(w)

# ---------------------------------------------------------------- unir la parte fija
def alive(o):
    try:
        o.name
        return True
    except ReferenceError:
        return False


loco_parts = [o for o in loco_parts if alive(o)]
if MODE == 'stats':
    # triángulos por grupo de piezas (prefijo del nombre), sin generar nada
    import collections
    cuenta = collections.Counter()
    for o in loco_parts + [shell]:
        if o.type == 'MESH':
            dg = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
            me = dg.to_mesh()
            me.calc_loop_triangles()
            cuenta[o.name.rstrip('0123456789.-_AB').split('_')[0]] += len(me.loop_triangles)
            dg.to_mesh_clear()
    for k, v in cuenta.most_common():
        print(f'STATS {k:20s} {v:7d}')
    print('STATS TOTAL', sum(cuenta.values()))
    sys.exit(0)
movers = [o for o in loco_parts if o.name.startswith(('Bogie_', 'Eje_', 'Pantografo_'))]
static = [o for o in loco_parts if o not in movers]
bpy.ops.object.select_all(action='DESELECT')
for o in static:
    o.select_set(True)
bpy.context.view_layer.objects.active = static[0]
bpy.ops.object.convert(target='MESH')
bpy.ops.object.join()
details = bpy.context.object
details.name = 'Detalles'

loco_col = bpy.data.collections.new('Renfe_252')
scene.collection.children.link(loco_col)
root = bpy.data.objects.new('Renfe_252', None)
loco_col.objects.link(root)
for o in [shell, details] + movers:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    loco_col.objects.link(o)
    if o.parent is None:
        o.parent = root

# ---------------------------------------------------------------- escenario de render
def build_set():
    env = bpy.data.collections.new('Escenario')
    scene.collection.children.link(env)
    objs = []
    m_rail = make_mat('Carril', (0.35, 0.33, 0.31), 0.45, 0.9)
    m_sleeper = make_mat('Traviesa', (0.52, 0.50, 0.47), 0.85)
    m_ballast = bpy.data.materials.new('Balasto')
    m_ballast.use_nodes = True
    nt = m_ballast.node_tree
    p = nt.nodes['Principled BSDF']
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 60
    noise.inputs['Detail'].default_value = 8
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*srgb(0.30, 0.28, 0.26), 1)
    ramp.color_ramp.elements[1].color = (*srgb(0.62, 0.59, 0.55), 1)
    nt.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.6
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.95
    m_grass = make_mat('Hierba', (0.33, 0.40, 0.20), 0.9)

    objs.append(box('Balasto', (160, 4.6, 0.4), (0, 0, -0.42), m_ballast, keep=False))
    objs.append(box('Terreno', (400, 400, 0.1), (0, 0, -0.62), m_grass, keep=False))
    for sy in (1, -1):
        objs.append(box(f'CarrilCabeza{sy}', (160, 0.07, 0.05), (0, sy * RAIL_Y, -0.025), m_rail, keep=False))
        objs.append(box(f'CarrilAlma{sy}', (160, 0.02, 0.10), (0, sy * RAIL_Y, -0.10), m_rail, keep=False))
        objs.append(box(f'CarrilPatin{sy}', (160, 0.15, 0.02), (0, sy * RAIL_Y, -0.16), m_rail, keep=False))
    sl = box('Traviesa', (0.30, 2.6, 0.2), (-80, 0, -0.27), m_sleeper, keep=False)
    arr = sl.modifiers.new('arr', 'ARRAY')
    arr.count = 268
    arr.relative_offset_displace = (2.0, 0, 0)
    objs.append(sl)
    # catenaria sencilla: postes y cable
    m_post = make_mat('Poste', (0.45, 0.47, 0.45), 0.6, 0.7)
    for x in range(-60, 61, 30):
        objs.append(box(f'Poste{x}', (0.25, 0.25, 7.5), (x, -3.6, 3.3), m_post, keep=False))
        objs.append(cyl_between(f'Mensula{x}', (x, -3.5, 6.2), (x, 0.3, 6.2), 0.04, m_post, keep=False))
    objs.append(cyl_between('HiloContacto', (-80, 0, 5.4), (80, 0, 5.4), 0.008, m_post, keep=False))
    objs.append(cyl_between('Sustentador', (-80, 0, 6.2), (80, 0, 6.2), 0.008, m_post, keep=False))
    for o in objs:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        env.objects.link(o)

    world = bpy.data.worlds.new('Cielo')
    scene.world = world
    world.use_nodes = True
    wn = world.node_tree
    sky = wn.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'NISHITA'
    sky.sun_elevation = math.radians(28)
    sky.sun_rotation = math.radians(215)
    sky.air_density = 1.2
    sky.dust_density = 2.0
    wn.links.new(sky.outputs['Color'], wn.nodes['Background'].inputs['Color'])
    wn.nodes['Background'].inputs['Strength'].default_value = 0.18
    sun = bpy.data.lights.new('Sol', 'SUN')
    sun.energy = 2.2
    sun.angle = math.radians(1.5)
    so = bpy.data.objects.new('Sol', sun)
    so.rotation_euler = (math.radians(62), 0, math.radians(215 + 90))
    env.objects.link(so)


def look_at(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def render_views():
    build_set()
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 900
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.35
    views = {
        '01_tres_cuartos': ((16.5, 8.5, 2.4), (3.0, 0, 2.0), 38),
        '02_lateral': ((0, 25, 2.3), (0, 0, 2.0), 35),
        '03_frontal_bajo': ((-15.5, -6.2, 1.3), (-6.0, 0, 2.2), 40),
        '04_vista_juego': ((22, 18, 17), (0, 0, 1.0), 45),
    }
    cam_data = bpy.data.cameras.new('Camara')
    cam = bpy.data.objects.new('Camara', cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    for name, (loc, tgt, lens) in views.items():
        cam.location = loc
        cam_data.lens = lens
        look_at(cam, tgt)
        scene.render.filepath = os.path.join(OUT, f'renfe_252_{name}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', scene.render.filepath, flush=True)


def bake_and_export():
    """Hornea la librea procedimental a una textura y exporta GLB para el motor del juego."""
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 16
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = shell
    shell.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('Librea_252_color', 4096, 4096)
    nt = shell_mat.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    nt.nodes.active = tex
    scene.render.bake.use_pass_direct = False
    scene.render.bake.use_pass_indirect = False
    scene.render.bake.margin = 8
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'})
    img.filepath_raw = os.path.join(OUT, 'renfe_252_librea.png')
    img.file_format = 'PNG'
    img.save()
    # material exportable: textura horneada
    em = bpy.data.materials.new('Librea_252')
    em.use_nodes = True
    ep = em.node_tree.nodes['Principled BSDF']
    et = em.node_tree.nodes.new('ShaderNodeTexImage')
    et.image = img
    em.node_tree.links.new(et.outputs['Color'], ep.inputs['Base Color'])
    ep.inputs['Roughness'].default_value = 0.32
    shell.data.materials[0] = em
    # exportar solo la colección de la locomotora
    layer_col = bpy.context.view_layer.layer_collection.children['Renfe_252']
    bpy.context.view_layer.active_layer_collection = layer_col
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'renfe_252.glb'), export_format='GLB',
                              use_active_collection=True, export_apply=True)
    print('EXPORTED', flush=True)


tris = sum(len(o.data.loop_triangles) if o.type == 'MESH' and (o.data.calc_loop_triangles() or True) else 0
           for o in loco_col.objects)
print('TRIANGULOS', tris, flush=True)
if MODE in ('render', 'all'):
    render_views()
if MODE in ('bake', 'all'):
    bake_and_export()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'renfe_252_{MODE}.blend'))
