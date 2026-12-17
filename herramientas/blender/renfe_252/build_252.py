"""Genera un modelo 3D de la locomotora Renfe serie 252 (librea Renfe actual).

Versión 6 (alto detalle, unos 200 000 triángulos, sin el límite del contrato): caja, techo,
pantógrafos y equipos de techo medidos en el alzado y la planta acotados de wefer.com; frontal bajo,
bogies y bajos según los planos de Vía Libre (2005) y la presentación técnica de Renfe, y fotos
(ver FICHA.md, sección «Planos»).

Uso: blender -b --python build_252.py -- <carpeta_salida> [render|bake|all|stats|gif] [muestras]
  render: imágenes de presentación; bake: textura + exportación .glb; all: las dos cosas;
  stats: solo cuenta los triángulos de cada grupo de piezas;
  gif: fotogramas de la locomotora en marcha (luego `gif_252.py` los junta en un GIF).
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
M_RUST = make_mat('Rueda', (0.17, 0.15, 0.14), 0.6, 0.5)
M_LOUVRE = make_mat('Lama', (0.30, 0.31, 0.33), 0.55, 0.3)
M_PURPLE = make_mat('Morado', (0.47, 0.11, 0.32), 0.35)
M_TEXT = make_mat('Rotulo', (0.08, 0.08, 0.08), 0.4)
M_INSUL = make_mat('Aislador', (0.55, 0.30, 0.20), 0.3)
M_HATCH = make_mat('Escotilla', (0.48, 0.49, 0.53), 0.6)
M_PANTO = make_mat('Pantografo', (0.62, 0.62, 0.64), 0.4, 0.6)
M_HEAD = make_mat('Faro', (1, 0.95, 0.8), 0.1, 0, (1.0, 0.93, 0.75), 6.0)
M_TAIL = make_mat('Piloto', (0.5, 0.02, 0.02), 0.2, 0, (0.6, 0.02, 0.02), 0.6)
M_YELLOW = make_mat('Amarillo', (0.9, 0.7, 0.05), 0.5)
M_RED = make_mat('Rojo', (0.75, 0.06, 0.04), 0.45)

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


def boxes_mesh(name, items, mat, keep=True):
    """Muchas cajas en un solo objeto: items = [(centro, (u, v, w) ejes unitarios, (a, b, c) medidas)]."""
    bm = bmesh.new()
    for c, (u, v, w), (a, b, c_) in items:
        c, u, v, w = Vector(c), Vector(u), Vector(v), Vector(w)
        vs = []
        for sx, sy_, sz in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                            (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)):
            vs.append(bm.verts.new(c + u * (sx * a / 2) + v * (sy_ * b / 2) + w * (sz * c_ / 2)))
        for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, mat, name, keep)


def tube(name, pts, r, mat, res=6, bevel_res=2, keep=True, cyclic=False, poly=False):
    """Tubo liso a lo largo de una polilínea (mangueras, cables, asideros curvos, juntas)."""
    if poly:
        return _poly_tube(name, pts, r, mat, bevel_res, keep, cyclic)
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    sp.resolution_u = res
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    for poly in o.data.polygons:
        poly.use_smooth = True
    return finish(o, mat, name, keep)


def _poly_tube(name, pts, r, mat, bevel_res, keep, cyclic):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = r
    cu.bevel_resolution = bevel_res
    cu.use_fill_caps = not cyclic
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for pt, p in zip(sp.points, pts):
        pt.co = (*p, 1)
    sp.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    for poly in o.data.polygons:
        poly.use_smooth = True
    return finish(o, mat, name, keep)


def rrect(u0, u1, v0, v1, r, n=6):
    """Contorno de un rectángulo con esquinas redondeadas (puntos (u, v) en sentido antihorario)."""
    pts = []
    for cu_, cv, a0 in ((u1 - r, v0 + r, -90), (u1 - r, v1 - r, 0), (u0 + r, v1 - r, 90), (u0 + r, v0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cu_ + r * math.cos(a), cv + r * math.sin(a)))
    return pts


def lathe(name, prof, center, axis, mat, segs=48, keep=True, smooth=40):
    """Pieza de revolución. `prof` = [(r, a)]: radio y posición a lo largo del eje ('X', 'Y' o 'Z')."""
    bm = bmesh.new()
    rings = []
    for k in range(segs):
        t = 2 * math.pi * k / segs
        c, s_ = math.cos(t), math.sin(t)
        ring = []
        for r, a in prof:
            if axis == 'Y':
                co = (center[0] + r * c, center[1] + a, center[2] + r * s_)
            elif axis == 'X':
                co = (center[0] + a, center[1] + r * c, center[2] + r * s_)
            else:
                co = (center[0] + r * c, center[1] + r * s_, center[2] + a)
            ring.append(bm.verts.new(co))
        rings.append(ring)
    n = len(prof)
    for k in range(segs):
        ra, rb = rings[k], rings[(k + 1) % segs]
        for i in range(n - 1):
            bm.faces.new((ra[i], ra[i + 1], rb[i + 1], rb[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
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
PROFILE_BASE = HALF_PROFILE + [(-y, z) for (y, z) in reversed(HALF_PROFILE[1:-1])]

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


def densify(pts, step):
    """Añade puntos a una polilínea cerrada para que ningún tramo pase de `step` metros."""
    out = []
    n = len(pts)
    for i in range(n):
        (y0, z0), (y1, z1) = pts[i], pts[(i + 1) % n]
        k = max(1, int(math.ceil(math.hypot(y1 - y0, z1 - z0) / step)))
        out += [(y0 + (y1 - y0) * j / k, z0 + (z1 - z0) * j / k) for j in range(k)]
    return out


def build_shell():
    bm = bmesh.new()
    x0 = XB - 3.5
    PROFILE = densify(PROFILE_BASE, 0.05)
    mids = [-x0 + 2 * x0 * i / 72 for i in range(73)]
    end_t = [0.0] + [1 - (1 - i / 40) ** 1.6 for i in range(1, 41)]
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
    K = 40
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

# ---------------------------------------------------------------- rejillas del faldón del techo
# 10 paneles de 1,22 m cada 1,30 m entre X = ±6,50 y entre 3,30 y 3,77 m de altura (plano). Cada
# panel lleva marco y lamas verticales cada 4 cm, sobre el fondo oscuro que pinta la librea.
GR_Z0, GR_Z1 = 3.30, 3.77


def cant_y(z):
    """Distancia al eje del faldón inclinado de las rejillas a la altura z."""
    pts = [(1.46, 3.27), (1.38, 3.40), (1.30, 3.53), (1.22, 3.67), (1.14, 3.80)]
    for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
        if z0 <= z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    return pts[-1][0]


for sy in (1, -1):
    pa = Vector((0, sy * cant_y(GR_Z0), GR_Z0))
    pb = Vector((0, sy * cant_y(GR_Z1), GR_Z1))
    up = (pb - pa).normalized()                      # a lo largo de la pendiente
    nrm = Vector((0, sy * up.z, -sy * up.y * 1.0)).normalized()
    if nrm.z < 0:
        nrm = -nrm
    nrm = Vector((0, sy * abs(nrm.y), abs(nrm.z)))   # hacia fuera y arriba
    mid = (pa + pb) / 2
    ln = (pb - pa).length
    ex = Vector((1, 0, 0))
    items = []
    frame = []
    for i in range(10):
        x0 = -6.50 + 1.30 * i + 0.04
        x1 = x0 + 1.22
        for k in range(30):
            xs = x0 + 0.03 + k * (1.16 / 29)
            items.append((Vector((xs, mid.y, mid.z)) + nrm * 0.012, (ex, up, nrm), (0.010, ln - 0.04, 0.022)))
        for xe in (x0 + 0.01, x1 - 0.01):
            frame.append((Vector((xe, mid.y, mid.z)) + nrm * 0.014, (ex, up, nrm), (0.035, ln + 0.02, 0.03)))
        for e in (-1, 1):
            c = mid + up * (e * (ln / 2)) + nrm * 0.014
            frame.append(((x0 + x1) / 2 * ex + Vector((0, c.y, c.z)), (ex, up, nrm), (1.22, 0.035, 0.03)))
    boxes_mesh(f'Lamas_{sy}', items, M_LOUVRE)
    boxes_mesh(f'MarcoRejilla_{sy}', frame, M_HATCH)

# ---------------------------------------------------------------- bastidor y bajos
box('Bastidor', (2 * (XB - 0.3), 2.86, 0.16), (0, 0, FLOOR - 0.08), M_DARK)
# Bajos entre bogies (disposición de equipos de la presentación técnica de la 252 y alzado de wefer):
# transformador en el centro (X −1,55 a 1,45, baja hasta 0,31 m), cajas de batería a los lados y
# depósitos principales de aire transversales, cuyas tapas se ven en el alzado a X −2,37 y 2,20.
TR_X0, TR_X1, TR_Z0 = -1.55, 1.45, 0.31
prof = [(0.0, TR_Z0 + 0.10), (TR_X0 + 0.12, TR_Z0 + 0.10), (TR_X0, TR_Z0 + 0.25), (TR_X0, FLOOR - 0.16),
        (TR_X1, FLOOR - 0.16), (TR_X1, TR_Z0 + 0.25), (TR_X1 - 0.12, TR_Z0 + 0.10)]
prism('Transformador', [(x, z) for x, z in prof[1:]], -1.05, 1.05, M_DARK)
box('FondoTransformador', (TR_X1 - TR_X0 - 0.30, 1.9, 0.12), ((TR_X0 + TR_X1) / 2, 0, TR_Z0 + 0.04), M_DARK,
    bevel=0.03)
items = []
for sy in (1, -1):
    for k in range(26):
        x = TR_X0 + 0.15 + k * (TR_X1 - TR_X0 - 0.30) / 25
        items.append(((x, sy * 1.075, (TR_Z0 + 0.30 + FLOOR - 0.20) / 2), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                      (0.025, 0.05, FLOOR - 0.20 - TR_Z0 - 0.30)))
    for z in (TR_Z0 + 0.28, 0.80, FLOOR - 0.22):
        items.append((((TR_X0 + TR_X1) / 2, sy * 1.10, z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
                      (TR_X1 - TR_X0 - 0.2, 0.03, 0.05)))
boxes_mesh('AletasTransformador', items, M_DARK)
for x0, x1 in ((-2.42, -1.62), (1.52, 2.45)):
    for sy in (1, -1):
        box(f'Bateria_{x0}{sy}', (x1 - x0, 0.95, 0.52), ((x0 + x1) / 2, sy * 0.62, 0.72), M_DARK, bevel=0.03)
        for k in range(2):
            box(f'TapaBateria_{x0}{sy}{k}', ((x1 - x0) / 2 - 0.06, 0.02, 0.40),
                (x0 + (x1 - x0) * (0.25 + 0.5 * k), sy * 1.10, 0.72), M_DARK, bevel=0.01)
            box(f'CierreBateria_{x0}{sy}{k}', (0.06, 0.03, 0.04),
                (x0 + (x1 - x0) * (0.25 + 0.5 * k), sy * 1.115, 0.92), M_STEEL)
for xr in (-2.37, 2.20):
    lathe(f'Deposito_{xr}', [(0.0, -1.22), (0.10, -1.22), (0.15, -1.17), (0.16, -1.10), (0.16, 1.10), (0.15, 1.17),
                             (0.10, 1.22), (0.0, 1.22)], (xr, 0, 1.10), 'Y', M_DARK, segs=32)
    for sy in (1, -1):
        box(f'AbrazaderaDep_{xr}{sy}', (0.06, 0.05, 0.36), (xr, sy * 0.80, 1.16), M_DARK)
        cyl(f'TapaDep_{xr}{sy}', 0.05, 0.03, (xr, sy * 1.23, 1.10), M_STEEL, rot=(math.pi / 2, 0, 0), verts=12)
# tubería de freno a lo largo de los bajos, por los dos lados
for sy in (1, -1):
    tube(f'TuboFreno_{sy}', [(-8.6, sy * 1.25, 1.13), (-3.3, sy * 1.25, 1.13), (3.3, sy * 1.25, 1.13),
                            (8.6, sy * 1.25, 1.13)], 0.022, M_BLACK, poly=True, bevel_res=1)
    tube(f'Canaleta_{sy}', [(-2.9, sy * 1.30, 1.06), (2.9, sy * 1.30, 1.06)], 0.035, M_DARK, poly=True, bevel_res=1)
X_SKIRT = 7.72             # el faldón empieza delante del bogie
X_APRON = 9.86             # cara del frontal bajo (los platos de los topes llegan a 10,19)
XHOOK = 9.80               # el gancho sale de la viga de topes
M_BLUE = make_mat('Azul', (0.10, 0.25, 0.70), 0.45)
M_SKIRT = make_mat('Faldon', (0.42, 0.43, 0.45), 0.55)  # gris claro, sucio
M_BEAM = make_mat('Testero', (0.16, 0.16, 0.17), 0.55, 0.1)


# Faldón central entre bogies (fotos de 252-064 y 252-075): cuatro chapas gris claro con cierres de
# cuarto de vuelta que tapan el transformador y las baterías; abajo se doblan hacia dentro.
SK_X = (-2.55, -1.55, 0.0, 1.55, 2.55)
sec_sk = [(1.30, FLOOR + 0.01), (1.40, FLOOR - 0.05), (1.40, 0.64), (1.28, 0.50), (1.02, 0.44)]
for sy in (1, -1):
    for i in range(len(SK_X) - 1):
        xa_, xb_ = SK_X[i] + 0.008, SK_X[i + 1] - 0.008
        bm = bmesh.new()
        ra = [bm.verts.new((xa_, sy * y, z)) for y, z in sec_sk]
        rb = [bm.verts.new((xb_, sy * y, z)) for y, z in sec_sk]
        for j in range(len(sec_sk) - 1):
            bm.faces.new((ra[j], ra[j + 1], rb[j + 1], rb[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('FaldonCentral')
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(f'FaldonCentral_{sy}{i}', me)
        bpy.context.collection.objects.link(o)
        so = o.modifiers.new('grosor', 'SOLIDIFY')
        so.thickness = 0.02
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier='grosor')
        finish(o, M_SKIRT, f'FaldonCentral_{sy}{i}')
        for k in range(3):
            xk = xa_ + (xb_ - xa_) * (k + 1) / 4
            cyl(f'Cierre_{sy}{i}{k}', 0.018, 0.012, (xk, sy * 1.41, 1.02), M_DARK, rot=(math.pi / 2, 0, 0), verts=10)


def lower_end(sgn, tag):
    """Faldón y frontal bajo de una cabina, con hueco del gancho, carenados de topes y limpiavías."""
    sec = [(-1.47, FLOOR + 0.01), (1.47, FLOOR + 0.01), (1.47, 0.56), (1.40, 0.50), (0.97, 0.26), (-0.97, 0.26),
           (-1.40, 0.50), (-1.47, 0.56)]
    bm = bmesh.new()
    xa_, xb_ = sgn * X_SKIRT, sgn * X_APRON
    a = [bm.verts.new((xa_, y, z)) for y, z in sec]
    b = [bm.verts.new((xb_, y, z)) for y, z in sec]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(sec)):
        j = (i + 1) % len(sec)
        bm.faces.new((a[i], b[i], b[j], a[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'Faldon_{tag}')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(f'Faldon_{tag}', me)
    bpy.context.collection.objects.link(o)
    # el borde trasero del faldón sube en diagonal hacia el bogie (fotos)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-4,
                           plane_co=(sgn * X_SKIRT, 0, 0.95), plane_no=(-sgn * 0.69, 0, -0.58), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=bm.edges[:], sides=0)
    bm.to_mesh(me)
    bm.free()
    # hueco central del gancho
    cut = box('CorteGancho', (X_APRON - XHOOK + 0.2, 0.56, 0.86), (sgn * (XHOOK + (X_APRON - XHOOK + 0.2) / 2), 0, 0.82),
              M_DARK, keep=False)
    mod = o.modifiers.new('hueco', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cut
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier='hueco')
    bpy.data.objects.remove(cut, do_unlink=True)
    bv = o.modifiers.new('bisel', 'BEVEL')
    bv.width = 0.03
    bv.segments = 2
    bv.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='bisel')
    finish(o, M_SKIRT, f'Faldon_{tag}')
    # carenados de los topes (alzado frontal: de 0,63 a 1,34 m del eje y de 0,85 a 1,25 m de alto)
    xh_ = XB - lean(FLOOR)
    # viga de topes gris oscura a todo lo ancho (fotos: franja oscura bajo la caja blanca)
    box(f'VigaTopes_{tag}', (X_APRON + 0.06 - xh_ + 0.25, 2.96, 0.38), (sgn * ((X_APRON + 0.06 + xh_ - 0.25) / 2), 0, 1.05),
        M_BEAM, bevel=0.03)
    for sy in (1, -1):
        box(f'CarenadoTope_{tag}{sy}', (10.02 - xh_ + 0.25, 0.71, 0.40), (sgn * ((10.02 + xh_ - 0.25) / 2), sy * 0.985, 1.05),
            M_BEAM, bevel=0.06)
        # limpiavías delante de cada carril
        lg = [(0.0, 0.0), (0.24, 0.0), (0.30, 0.10), (0.30, 0.26), (0.0, 0.26)]
        prism(f'LimpiaviasF_{tag}{sy}', [(sgn * (X_APRON - 0.30 + u), 0.04 + v) for u, v in lg],
              sy * 0.85 - 0.02, sy * 0.85 + 0.02, M_DARK)
    # nervios verticales del frontal bajo
    for yy in (-1.10, -0.75, 0.75, 1.10):
        zb = 0.30 if abs(yy) < 0.97 else 0.30 + (abs(yy) - 0.97) * 0.55
        box(f'Nervio_{tag}{yy}', (0.03, 0.05, 0.84 - zb), (sgn * (X_APRON + 0.015), yy, (0.84 + zb) / 2), M_DARK)
    # puntos de apoyo de gatos en el faldón (discos en el costado)
    for sy in (1, -1):
        cyl(f'ApoyoGato_{tag}{sy}', 0.09, 0.02, (sgn * 8.65, sy * 1.48, 1.02), M_STEEL, rot=(math.pi / 2, 0, 0),
            verts=16)


for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    # traviesa de testero y topes
    xh = XB - lean(FLOOR)          # frontal de la caja a la altura del bastidor
    # Faldón bajo la cabina y frontal bajo (alzados de Vía Libre y fotos): bloque oscuro desde el
    # bogie hasta delante del morro, que baja a 0,26 m con las esquinas delanteras achaflanadas, con
    # un hueco central para el gancho y los topes metidos en dos carenados.
    lower_end(sgn, tag)
    # topes UIC: placa de anclaje atornillada, cuerpo, émbolo y plato
    for sy in (1, -1):
        yb = sy * BUFFER_Y
        L = XT - xh
        prof = [(0.0, 0.03), (0.13, 0.03), (0.13, 0.06), (0.115, 0.07), (0.115, L - 0.20), (0.122, L - 0.19),
                (0.122, L - 0.17), (0.09, L - 0.17), (0.09, L - 0.06), (0.10, L - 0.05), (0.19, L - 0.045),
                (0.195, L - 0.03), (0.17, L - 0.003), (0.0, L)]
        lathe(f'Tope_{tag}{sy}', [(r, sgn * a_) for r, a_ in prof], (sgn * xh, yb, BUFFER_Z), 'X', M_DARK, segs=40,
              smooth=35)
        # cara de contacto del plato, de acero brillante
        lathe(f'TopeCara_{tag}{sy}', [(0.0, sgn * (L + 0.001)), (0.17, sgn * (L - 0.002)), (0.185, sgn * (L - 0.012))],
              (sgn * xh, yb, BUFFER_Z), 'X', M_STEEL, segs=40, smooth=35)
    # gancho de tracción UIC con su guía, y enganche de husillo colgando
    box(f'GuiaGancho_{tag}', (0.05, 0.42, 0.30), (sgn * (X_APRON + 0.085), 0, BUFFER_Z), M_DARK, bevel=0.015)
    hook = [(0.0, 0.05), (0.26, 0.05), (0.33, 0.02), (0.36, -0.05), (0.34, -0.13), (0.29, -0.15), (0.27, -0.10),
            (0.29, -0.06), (0.28, -0.02), (0.22, -0.03), (0.0, -0.05)]
    bm = bmesh.new()
    va = [bm.verts.new((sgn * (XHOOK + hx), -0.025, BUFFER_Z + hz)) for hx, hz in hook]
    vb = [bm.verts.new((sgn * (XHOOK + hx), 0.025, BUFFER_Z + hz)) for hx, hz in hook]
    bm.faces.new(va)
    bm.faces.new(list(reversed(vb)))
    for i in range(len(hook)):
        j = (i + 1) % len(hook)
        bm.faces.new((va[i], vb[i], vb[j], va[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f'Gancho_{tag}')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(f'Gancho_{tag}', me)
    bpy.context.collection.objects.link(o)
    finish(o, M_DARK, f'Gancho_{tag}')
    # enganche de husillo: estribo sobre el gancho, dos bielas, husillo con manivela, colgando
    xc = sgn * (XHOOK + 0.30)
    for dy in (-0.07, 0.07):
        cyl_between(f'Biela_{tag}{dy}', (xc, dy, BUFFER_Z - 0.02), (xc + sgn * 0.02, dy, BUFFER_Z - 0.30), 0.016,
                    M_DARK, verts=8)
    cyl_between(f'Husillo_{tag}', (xc + sgn * 0.02, 0, BUFFER_Z - 0.30), (xc + sgn * 0.04, 0, BUFFER_Z - 0.62),
                0.03, M_STEEL, verts=10)
    cyl_between(f'Manivela_{tag}', (xc + sgn * 0.03, -0.16, BUFFER_Z - 0.46), (xc + sgn * 0.03, 0.16, BUFFER_Z - 0.46),
                0.012, M_DARK, verts=6)
    tube(f'Estribo_{tag}', [(xc + sgn * 0.04, -0.09, BUFFER_Z - 0.62), (xc + sgn * 0.05, 0, BUFFER_Z - 0.70),
                            (xc + sgn * 0.04, 0.09, BUFFER_Z - 0.62)], 0.018, M_DARK, res=4)
    # mangueras (esquema frontal de Renfe): TDP, tubería de freno, con llave roja por fuera, y TFA,
    # depósito principal, con llave azul por dentro; cuelgan por delante del frontal bajo
    for sy in (1, -1):
        for yy, col in ((0.42, M_BLUE), (0.58, M_RED)):
            y0 = sy * yy
            p0 = Vector((sgn * (X_APRON + 0.01), y0, 0.84))
            cyl_between(f'Llave_{tag}{sy}{yy}', p0, p0 + Vector((sgn * 0.10, 0, 0)), 0.028, M_STEEL, verts=10)
            box(f'Maneta_{tag}{sy}{yy}', (0.03, 0.025, 0.12), p0 + Vector((sgn * 0.06, 0, 0.07)), col)
            tube(f'Manga_{tag}{sy}{yy}', [p0 + Vector((sgn * 0.10, 0, 0)), p0 + Vector((sgn * 0.16, sy * 0.01, -0.10)),
                                         p0 + Vector((sgn * 0.15, sy * 0.02, -0.30)),
                                         p0 + Vector((sgn * 0.09, sy * 0.02, -0.40))], 0.032, M_BLACK, res=6)
            box(f'CabezaManga_{tag}{sy}{yy}', (0.08, 0.06, 0.10), p0 + Vector((sgn * 0.08, sy * 0.02, -0.45)), col,
                bevel=0.01)
            box(f'Gancho_Manga_{tag}{sy}{yy}', (0.04, 0.04, 0.06), (sgn * (X_APRON + 0.02), y0 + sy * 0.02, 0.36),
                M_DARK)
    # conector de la manga RED (izquierda, visto de frente) y manga RED de 3000 V en lazo (derecha)
    box(f'ConectorRED_{tag}', (0.10, 0.16, 0.22), (sgn * (X_APRON + 0.05), -sgn * 1.00, 0.66), M_DARK, bevel=0.015)
    tube(f'MangaRED_{tag}', [(sgn * (X_APRON + 0.02), sgn * 0.80, 0.80), (sgn * (X_APRON + 0.09), sgn * 0.86, 0.64),
                             (sgn * (X_APRON + 0.10), sgn * 0.98, 0.60), (sgn * (X_APRON + 0.09), sgn * 1.10, 0.66),
                             (sgn * (X_APRON + 0.02), sgn * 1.14, 0.80)], 0.03, M_BLACK, res=6)
    # caja del cable de mando múltiple (UIC) junto al tope izquierdo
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

# ---------------------------------------------------------------- juntas de goma de las ventanas
def side_y(z):
    """Distancia al eje del costado de la caja a la altura z (perfil de la sección)."""
    pts = [(yy, zz) for yy, zz in HALF_PROFILE if zz >= FLOOR + 0.2]
    for (y0, z0), (y1, z1) in zip(pts[:-1], pts[1:]):
        if z0 <= z <= z1:
            return y0 + (y1 - y0) * (z - z0) / (z1 - z0) if z1 > z0 else max(y0, y1)
    return HALF_W


for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    for sy in (1, -1):
        # ventanilla lateral (plano: X 7,96-8,64; Z 2,61-3,22) y ventanilla pequeña junto al frontal
        pts = [(sgn * u, sy * (side_y(v) + 0.006), v) for u, v in rrect(7.96, 8.64, 2.61, 3.22, 0.08)]
        tube(f'JuntaVent_{tag}{sy}', pts, 0.014, M_BLACK, cyclic=True, poly=True, bevel_res=1)
        small = []
        for k in range(9):
            z = 2.74 + (3.15 - 2.74) * k / 8
            small.append((XB - lean(z) - 0.44 - 0.04, z))
        small = [(8.73, 3.15), (8.73, 2.74)] + small
        pts = [(sgn * u, sy * (side_y(v) + 0.006), v) for u, v in small]
        tube(f'JuntaVentP_{tag}{sy}', pts, 0.012, M_BLACK, cyclic=True, poly=True, bevel_res=1)
        # puerta: junta perimetral fina, cerradura y asa
        pts = [(sgn * u, sy * (HALF_W + 0.003), v) for u, v in rrect(DOOR_X0 + 0.01, DOOR_X1 - 0.01, 1.59, 3.19, 0.05)]
        tube(f'JuntaPuerta_{tag}{sy}', pts, 0.008, M_BLACK, cyclic=True, poly=True, bevel_res=1)
        xl = sgn * (DOOR_X0 + 0.08)
        cyl(f'Cerradura_{tag}{sy}', 0.025, 0.015, (xl, sy * (HALF_W + 0.006), 2.20), M_STEEL, rot=(math.pi / 2, 0, 0),
            verts=12)
        tube(f'AsaPuerta_{tag}{sy}', [(xl, sy * (HALF_W + 0.002), 2.08), (xl, sy * (HALF_W + 0.04), 2.06),
                                     (xl, sy * (HALF_W + 0.04), 1.90), (xl, sy * (HALF_W + 0.002), 1.88)],
                 0.012, M_STEEL, res=4)
        for zz in (1.75, 2.95):
            box(f'Bisagra_{tag}{sy}{zz}', (0.03, 0.02, 0.10), (sgn * (DOOR_X1 - 0.02), sy * (HALF_W + 0.008), zz),
                M_DARK)
    # parabrisas: dos lunas con junta, siguiendo el frontal inclinado, y montante central
    for y0, y1 in ((0.035, 1.10), (-1.10, -0.035)):
        pts = []
        for u, v in rrect(y0, y1, 2.62, 3.30, 0.06, n=5):
            pts.append((sgn * (xnose(u, v) + 0.008), u, v))
        tube(f'JuntaParabrisas_{tag}{y0}', pts, 0.016, M_BLACK, cyclic=True, poly=True, bevel_res=1)
    pil = [(sgn * (xnose(0, v) + 0.012), 0, v) for v in (2.60, 2.75, 2.90, 3.05, 3.20, 3.32)]
    tube(f'Montante_{tag}', pil, 0.025, M_BLACK, poly=True, bevel_res=1)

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


PANTO_FOLDED_Z = 4.27      # altura del eje de la mesilla con el pantógrafo bajado (frotador a 4,31 m)


def build_pantograph(sgn, tag, base_x, head_z):
    """Pantógrafo monobrazo con la mesilla a `head_z`. El codo se calcula con las longitudes de
    los brazos medidas en el plano (bajado), así que vale igual para el pantógrafo subido."""
    pan = []
    hinge = Vector((base_x + sgn * 0.30, 0, PANTO_Z + 0.07))
    knee0 = Vector((sgn * 7.50, 0, PANTO_Z + 0.15))           # bajado: el codo apunta a la cabina
    head0 = Vector((sgn * 5.25, 0, PANTO_FOLDED_Z))
    l1, l2 = (knee0 - hinge).length, (head0 - knee0).length
    # subido, la mesilla se queda casi sobre la base
    head = head0 if head_z <= PANTO_FOLDED_Z + 1e-6 else Vector((sgn * 5.40, 0, head_z))
    d = head - hinge
    dl = d.length
    a_ = (l1 * l1 - l2 * l2 + dl * dl) / (2 * dl)
    h_ = math.sqrt(max(l1 * l1 - a_ * a_, 0.0))
    mid = hinge + d * (a_ / dl)
    perp = Vector((-d.z, 0, d.x)) / dl
    k1, k2 = mid + perp * h_, mid - perp * h_
    knee = k1 if k1.x * sgn > k2.x * sgn else k2
    # bastidor de la base y caja de muelles
    pan.append(box(f'PantoBase_{tag}', (0.95, 0.95, 0.04), (base_x, 0, PANTO_Z - 0.02), M_PANTO, keep=False))
    for dy in (-0.42, 0.42):
        pan.append(box(f'PantoLarguero_{tag}{dy}', (1.05, 0.08, 0.08), (base_x, dy, PANTO_Z + 0.02), M_PANTO,
                       keep=False))
    pan.append(box(f'PantoMuelles_{tag}', (0.30, 0.62, 0.12), (base_x + sgn * 0.30, 0, PANTO_Z + 0.04), M_DARK,
                   bevel=0.015, keep=False))
    pan.append(cyl_between(f'PantoCilindro_{tag}', (base_x - sgn * 0.35, 0.18, PANTO_Z + 0.06),
                           (base_x + sgn * 0.15, 0.18, PANTO_Z + 0.06), 0.05, M_DARK, verts=12, keep=False))
    # brazo inferior: dos tubos que se juntan en el codo
    for dy in (-0.24, 0.24):
        pan.append(cyl_between(f'BrazoInf_{tag}{dy}', hinge + Vector((0, dy, 0)), knee + Vector((0, dy * 0.25, 0)),
                               0.032, M_PANTO, verts=12, keep=False))
    pan.append(cyl_between(f'EjeBrazo_{tag}', hinge + Vector((0, -0.30, 0)), hinge + Vector((0, 0.30, 0)), 0.035,
                           M_PANTO, verts=12, keep=False))
    pan.append(cyl_between(f'RiostraInf_{tag}', hinge.lerp(knee, 0.5) + Vector((0, -0.17, 0)),
                           hinge.lerp(knee, 0.5) + Vector((0, 0.17, 0)), 0.018, M_PANTO, verts=8, keep=False))
    # barra de guiado (de la base al brazo superior) y amortiguador
    guide0 = Vector((base_x - sgn * 0.05, 0.0, PANTO_Z + 0.10))
    pan.append(cyl_between(f'Guia_{tag}', guide0, knee.lerp(head, 0.12) + Vector((0, 0, -0.04)), 0.012, M_PANTO,
                           verts=8, keep=False))
    pan.append(cyl_between(f'Amort_{tag}', hinge + Vector((0, 0.32, -0.02)), hinge.lerp(knee, 0.35)
                           + Vector((0, 0.12, 0)), 0.025, M_DARK, verts=10, keep=False))
    # brazo superior en V hasta los extremos del soporte de la mesilla
    for dy in (-0.26, 0.26):
        pan.append(cyl_between(f'BrazoSup_{tag}{dy}', knee, head + Vector((0, dy, -0.03)), 0.02, M_PANTO,
                               verts=10, keep=False))
    pan.append(cyl_between(f'Soporte_{tag}', head + Vector((0, -0.55, -0.03)), head + Vector((0, 0.55, -0.03)), 0.018,
                           M_PANTO, verts=8, keep=False))
    # mesilla: dos frotadores de carbón con sus cuernos
    for dx in (-0.12, 0.12):
        hx = head + Vector((dx, 0, 0.02))
        pan.append(box(f'Frotador_{tag}{dx}', (0.05, 1.50, 0.035), hx, M_DARK, keep=False))
        for sy in (-1, 1):
            pan.append(tube(f'Cuerno_{tag}{dx}{sy}', [hx + Vector((0, sy * 0.74, 0)), hx + Vector((0, sy * 0.88, -0.03)),
                                                      hx + Vector((0, sy * 0.99, -0.14))], 0.014, M_PANTO, res=4,
                            keep=False))
        for sy in (-1, 1):
            pan.append(cyl_between(f'Suspension_{tag}{dx}{sy}', hx + Vector((0, sy * 0.45, -0.01)),
                                   head + Vector((0, sy * 0.45, -0.04)), 0.012, M_STEEL, verts=6, keep=False))
    bpy.ops.object.select_all(action='DESELECT')
    for o in pan:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pan[0]
    bpy.ops.object.join()
    p = bpy.context.object
    p.name = f'Pantografo_{tag}'
    scene.cursor.location = (base_x, 0, PANTO_Z - 0.02)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    return p


for sgn in (1, -1):
    tag = 'A' if sgn > 0 else 'B'
    base_x = sgn * 5.65                                       # aisladores a ±5,24 y ±6,07
    # chapa desmontable del techo bajo el pantógrafo y sus equipos (planta: X 4,0–6,55)
    box(f'PanelPanto_{tag}', (2.56, 2.0, 0.03), (sgn * 5.28, 0.08, WELL_Z + 0.0), M_HATCH, bevel=0.01)
    for dx in (-0.415, 0.415):
        for dy in (-0.40, 0.40):
            insulator(f'Aisl_{tag}{dx}{dy}', base_x + dx, dy, WELL_Z + 0.015, PANTO_Z - 0.04, r=0.05, sheds=2,
                      shed_r=0.10)
    loco_parts.append(build_pantograph(sgn, tag, base_x, PANTO_FOLDED_Z))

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
SPRING_Y = 1.30            # flexicoil por fuera del larguero (planta del bogie)
M_SPRING = make_mat('Muelle', (0.20, 0.20, 0.21), 0.5, 0.4)
M_OLIVE = make_mat('Guiado', (0.22, 0.23, 0.20), 0.55, 0.3)


def damper(name, p1, p2, r, keep=True):
    """Amortiguador: cuerpo, vástago, guardapolvo y dos rótulas."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    parts = [cyl_between(name + '_c', p1 + d * 0.10, p1 + d * 0.62, r, M_YELLOW, verts=14, keep=False),
             cyl_between(name + '_g', p1 + d * 0.60, p1 + d * 0.80, r * 0.85, M_BLACK, verts=14, keep=False),
             cyl_between(name + '_v', p1 + d * 0.78, p1 + d * 0.92, r * 0.35, M_STEEL, verts=10, keep=False)]
    for e in (p1 + d * 0.05, p1 + d * 0.95):
        parts.append(cyl(name + '_r', r * 0.7, r * 1.6, e, M_DARK, rot=(math.pi / 2, 0, 0), verts=12, keep=False))
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    if keep:
        loco_parts.append(o)
    return o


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
        yo = sy * SPRING_Y
        # bastidor lateral con el vientre bajado entre ruedas
        bog.append(prism(f'Larguero_{tag}{sy}', [(bx + dx, z) for dx, z in FRAME_PROFILE],
                         y - 0.11, y + 0.11, M_DARK, keep=False))
        # asiento de los flexicoil por fuera del larguero (planta del bogie: los muelles van en voladizo)
        bog.append(box(f'AsientoFlexi_{tag}{sy}', (0.80, 0.42, 0.07), (bx, (y + yo) / 2 + sy * 0.10, 0.435), M_DARK,
                       bevel=0.015, keep=False))
        for dx in (-0.36, 0.36):
            bog.append(box(f'CartelaFlexi_{tag}{sy}{dx}', (0.03, 0.40, 0.30), (bx + dx, (y + yo) / 2 + sy * 0.08, 0.58),
                           M_DARK, keep=False))
        # dos muelles flexicoil por lado (secundaria), de su asiento a la traviesa de la caja
        for dx in (-0.165, 0.165):
            bog.append(coil(f'Flexicoil_{tag}{sy}{dx}', (bx + dx, yo), 0.12, 0.024, 0.47, 1.03, 5.5,
                            14, 8, M_SPRING, keep=False))
            bog.append(cyl(f'PlatoFlexi_{tag}{sy}{dx}', 0.15, 0.03, (bx + dx, yo, 1.045), M_DARK, verts=20,
                           keep=False))
        # amortiguador vertical de la secundaria junto a los muelles (09) y amortiguador antilazo (11),
        # este en esquinas opuestas del bogie
        bog.append(damper(f'AmortV_{tag}{sy}', (bx - sy * 0.45, yo, 0.48), (bx - sy * 0.45, yo, 1.12), 0.05,
                          keep=False))
        xs = -sy * sgn
        bog.append(damper(f'Antilazo_{tag}{sy}', (bx + xs * 1.30, sy * (FRAME_Y + 0.20), 0.93),
                          (bx + xs * 0.55, sy * (FRAME_Y + 0.20), 0.93), 0.055, keep=False))
        bog.append(box(f'SoporteAntilazo_{tag}{sy}', (0.10, 0.10, 0.16), (bx + xs * 1.36, sy * (FRAME_Y + 0.16), 0.93),
                       M_DARK, keep=False))
        for ax in (-AXLE_HALF, AXLE_HALF):
            inward = -1 if ax > 0 else 1          # hacia el centro del bogie
            # caja de grasa con tapa atornillada y brazo de guiado hacia el centro del bogie (02)
            bog.append(lathe(f'CajaGrasa_{tag}{sy}{ax}',
                             [(0.0, sy * 0.95), (0.16, sy * 0.95), (0.17, sy * 0.97), (0.17, sy * 1.10),
                              (0.13, sy * 1.12), (0.13, sy * 1.15), (0.0, sy * 1.15)][::sy],
                             (bx + ax, 0, WHEEL_R), 'Y', M_DARK, segs=24, keep=False))
            for j in range(6):
                t = 2 * math.pi * j / 6
                bog.append(cyl(f'TornilloTapa_{tag}{sy}{ax}{j}', 0.014, 0.02,
                               (bx + ax + 0.10 * math.cos(t), sy * 1.16, WHEEL_R + 0.10 * math.sin(t)), M_STEEL,
                               rot=(math.pi / 2, 0, 0), verts=6, keep=False))
            arm = [(0.0, 0.16), (0.10, 0.12), (0.52, -0.06), (0.60, -0.10), (0.62, -0.18), (0.54, -0.24),
                   (0.44, -0.21), (0.05, -0.12), (0.0, -0.14)]
            bog.append(prism(f'Brazo_{tag}{sy}{ax}', [(bx + ax + inward * u, WHEEL_R + v) for u, v in arm],
                             sy * 1.00 - 0.07, sy * 1.00 + 0.07, M_OLIVE, keep=False))
            bog.append(cyl(f'SilentBlock_{tag}{sy}{ax}', 0.07, 0.20, (bx + ax + inward * 0.55, sy * 1.00, WHEEL_R - 0.16),
                           M_BLACK, rot=(math.pi / 2, 0, 0), verts=16, keep=False))
            # dos muelles primarios a los lados de la caja de grasa (03) y su amortiguador vertical (08)
            for dx in (-0.25, 0.25):
                bog.append(box(f'Ala_{tag}{sy}{ax}{dx}', (0.17, 0.22, 0.04), (bx + ax + dx, y, 0.56), M_DARK,
                               bevel=0.01, keep=False))
                bog.append(coil(f'Primario_{tag}{sy}{ax}{dx}', (bx + ax + dx, y), 0.075, 0.018, 0.58, 0.88, 3.5,
                                12, 6, M_SPRING, keep=False))
            bog.append(damper(f'AmortP_{tag}{sy}{ax}', (bx + ax - inward * 0.40, sy * (FRAME_Y + 0.15), 0.50),
                              (bx + ax - inward * 0.40, sy * (FRAME_Y + 0.15), 0.86), 0.035, keep=False))
            # freno de zapatas (Vía Libre: dos zapatas por rueda), por fuera de la rueda: bloque de freno
            # con su cilindro y dos zapatas que abrazan la banda de rodadura
            xw, out = bx + ax, -inward
            for dz in (-1, 1):
                a0 = math.radians(dz * 24) - math.radians(9)
                pts = [(xw + out * (WHEEL_R + rr) * math.cos(a0 + math.radians(18) * t / 6),
                        WHEEL_R + (WHEEL_R + rr) * math.sin(a0 + math.radians(18) * t / 6))
                       for rr, rng in ((0.012, range(7)), (0.07, range(6, -1, -1))) for t in rng]
                if out < 0:
                    pts = pts[::-1]
                bog.append(prism(f'Zapata_{tag}{sy}{ax}{dz}', pts, sy * 0.80, sy * 0.93, M_BLACK, keep=False))
                bog.append(box(f'Portazapata_{tag}{sy}{ax}{dz}', (0.10, 0.08, 0.10),
                               (xw + out * (WHEEL_R + 0.11) * math.cos(math.radians(dz * 24)), sy * 0.865,
                                WHEEL_R + (WHEEL_R + 0.11) * math.sin(math.radians(dz * 24))), M_DARK, bevel=0.01,
                               keep=False))
            bog.append(box(f'UnidadFreno_{tag}{sy}{ax}', (0.16, 0.20, 0.42), (xw + out * (WHEEL_R + 0.22), sy * 0.865,
                           WHEEL_R), M_DARK, bevel=0.03, keep=False))
            bog.append(cyl(f'CilFreno_{tag}{sy}{ax}', 0.08, 0.10, (xw + out * (WHEEL_R + 0.24), sy * 1.0, WHEEL_R),
                           M_DARK, rot=(math.pi / 2, 0, 0), verts=16, keep=False))
            # extremos del bogie: caja de arena con su tubo hasta delante de la rueda (14) y limpiavías
            if True:
                xe = bx + ax - inward * 0.72
                bog.append(box(f'CajaArena_{tag}{sy}{ax}', (0.30, 0.34, 0.34), (xe - inward * 0.02, sy * 0.98, 0.70),
                               M_DARK, bevel=0.02, keep=False))
                bog.append(cyl(f'TapaArena_{tag}{sy}{ax}', 0.06, 0.03, (xe, sy * 0.98, 0.885), M_BLACK, verts=12,
                               keep=False))
                bog.append(tube(f'TuboArena_{tag}{sy}{ax}', [(xe, sy * 0.88, 0.55), (xe + inward * 0.02, sy * 0.86, 0.30),
                                                             (xe + inward * 0.18, sy * 0.86, 0.10)], 0.022, M_BLACK,
                                res=4, keep=False))
                bog.append(box(f'Limpiavia_{tag}{sy}{ax}', (0.04, 0.22, 0.40), (xe - inward * 0.10, sy * 0.86, 0.30),
                               M_DARK, rot=(0, 0, 0), keep=False))
    # traviesas: central bajo los motores y testeros cerrados en los extremos (planta: bastidor cerrado)
    bog.append(box(f'Travesano_{tag}', (0.9, 2 * FRAME_Y, 0.20), (bx, 0, 0.46), M_DARK, keep=False))
    bog.append(cyl(f'Pivote_{tag}', 0.16, 0.25, (bx, 0, 0.66), M_DARK, verts=20, keep=False))
    for dx in (-2.12, 2.12):
        bog.append(box(f'TesteroBogie_{tag}{dx}', (0.16, 2 * FRAME_Y + 0.2, 0.22), (bx + dx, 0, 0.86), M_DARK,
                       bevel=0.02, keep=False))
    # motores transversales con su reductora (05, 12) entre los ejes
    for ax in (-AXLE_HALF, AXLE_HALF):
        mx = bx + ax * 0.45
        bog.append(lathe(f'Motor_{tag}{ax}', [(0.0, -0.62), (0.30, -0.62), (0.36, -0.56), (0.38, -0.40),
                                              (0.38, 0.40), (0.33, 0.50), (0.20, 0.52), (0.0, 0.52)],
                         (mx, 0.05 * math.copysign(1, ax), 0.62), 'Y', M_DARK, segs=32, keep=False))
        for k in range(9):
            bog.append(box(f'AletaMotor_{tag}{ax}{k}', (0.79, 0.015, 0.03),
                           (mx, -0.35 + k * 0.09, 0.62 + 0.385), M_DARK, keep=False))
        bog.append(box(f'Reductora_{tag}{ax}', (0.62, 0.22, 0.75), (bx + ax * 0.78, -0.62 * math.copysign(1, ax), 0.58),
                       M_OLIVE, bevel=0.04, keep=False))
    # captador del ASFA (07) bajo el extremo delantero del bogie de cabeza
    if True:
        xa = bx + sgn * 2.05
        bog.append(box(f'ASFA_{tag}', (0.30, 0.42, 0.10), (xa, -0.30, 0.17), M_RED, bevel=0.015, keep=False))
        bog.append(box(f'SoporteASFA_{tag}', (0.06, 0.30, 0.55), (xa, -0.30, 0.47), M_DARK, keep=False))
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
        ws.append(lathe(f'Eje_{tag}{k}', [(0.0, -1.10), (0.085, -1.10), (0.085, -0.70), (0.10, -0.66),
                                           (0.10, 0.66), (0.085, 0.70), (0.085, 1.10), (0.0, 1.10)],
                        (bx + ax, 0, WHEEL_R), 'Y', M_STEEL, segs=24, keep=False))
        for sy in (1, -1):
            # perfil de rueda (r, |y|): cara interior a 0,797 m, pestaña de 30 mm, rodadura cónica
            # centrada en el carril y cara exterior a 0,932 m; velo curvo hasta el cubo
            R = WHEEL_R
            prof = [(0.105, 0.70), (0.19, 0.70), (0.21, 0.74), (0.26, 0.80), (0.50, 0.82), (R - 0.07, 0.80),
                    (R - 0.02, 0.797), (R + 0.020, 0.800), (R + 0.030, 0.812), (R + 0.022, 0.826),
                    (R + 0.004, 0.836), (R, 0.86), (R - 0.004, 0.905), (R - 0.008, 0.928), (R - 0.03, 0.932),
                    (R - 0.07, 0.932), (0.50, 0.905), (0.26, 0.89), (0.21, 0.95), (0.19, 0.97), (0.105, 0.97)]
            prof = [(r, sy * a) for r, a in prof]
            if sy < 0:
                prof = prof[::-1]
            ws.append(lathe(f'Rueda_{tag}{k}{sy}', prof, (bx + ax, 0, WHEEL_R), 'Y', M_RUST, segs=64,
                            keep=False, smooth=30))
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


def render_gif(frames=60, fps=15, x0=-20.0, x1=20.0, size=(640, 360)):
    """Animación corta: la locomotora avanza hacia +X con el pantógrafo trasero subido al hilo,
    las ruedas girando y la cámara siguiéndola desde el lado de la vía. Deja los fotogramas
    en OUT/gif/ y el GIF en OUT/renfe_252_movimiento.gif."""
    build_set()
    # pantógrafo B subido hasta el hilo de contacto (5,40 m): frotador apoyado en el hilo
    old_p = bpy.data.objects['Pantografo_B']
    bpy.data.objects.remove(old_p, do_unlink=True)
    pb = build_pantograph(-1, 'B', -5.65, 5.40 - 0.045)
    for c in list(pb.users_collection):
        c.objects.unlink(pb)
    loco_col.objects.link(pb)
    pb.parent = root
    scene.frame_start, scene.frame_end = 1, frames
    scene.render.fps = fps
    for f, x in ((1, x0), (frames, x1)):
        root.location = (x, 0, 0)
        root.keyframe_insert('location', index=0, frame=f)
        for w in wheelsets:
            w.rotation_euler = (0, -(x - x0) / WHEEL_R, 0)
            w.keyframe_insert('rotation_euler', index=1, frame=f)
    for o in [root] + wheelsets:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
    # cámara a pie de vía que sigue a un punto algo adelantado respecto al centro de la locomotora
    tgt = bpy.data.objects.new('Objetivo', None)
    scene.collection.objects.link(tgt)
    tgt.parent = root
    tgt.location = (2.5, 0, 1.9)
    cam_data = bpy.data.cameras.new('CamaraGif')
    cam_data.lens = 30
    cam = bpy.data.objects.new('CamaraGif', cam_data)
    scene.collection.objects.link(cam)
    cam.location = (4.0, 13.0, 2.0)
    con = cam.constraints.new('TRACK_TO')
    con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'
    con.up_axis = 'UP_Y'
    scene.camera = cam
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = min(SAMPLES, 24)
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = -0.35
    fdir = os.path.join(OUT, 'gif')
    os.makedirs(fdir, exist_ok=True)
    scene.render.filepath = os.path.join(fdir, 'f_')
    scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(animation=True)
    print('GIF_FRAMES', fdir, flush=True)


tris = sum(len(o.data.loop_triangles) if o.type == 'MESH' and (o.data.calc_loop_triangles() or True) else 0
           for o in loco_col.objects)
print('TRIANGULOS', tris, flush=True)
if MODE in ('render', 'all'):
    render_views()
if MODE in ('bake', 'all'):
    bake_and_export()
if MODE == 'gif':
    render_gif()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'renfe_252_{MODE}.blend'))
