"""Escenas de comprobacion: coloca GLB ya exportados y los fotografia con Cycles. Coordenadas como en kit.py: x derecha, y avance, z altura."""
import bpy, json, math, os; from mathutils import Matrix, Vector as V
from kit import GIRO, ESC, RAIZ, TIERRA
class Vista:
    def __init__(s, suelo=TIERRA, color=(.23, .20, .14)):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.cache = {}; s.n = 0
        if suelo is not None:
            me = bpy.data.meshes.new('suelo'); me.from_pydata([(-900, -900, suelo), (900, -900, suelo), (900, 900, suelo), (-900, 900, suelo)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('suelo', me); s.sc.collection.objects.link(o); m = bpy.data.materials.new('suelo'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; me.materials.append(m)
            N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.2; t.inputs['Detail'].default_value = 8; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = (*[c*.65 for c in color], 1); r.color_ramp.elements[1].color = (*[c*1.25 for c in color], 1); g = N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], t.inputs['Vector']); L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    def pon(s, ruta, x=0, y=0, giro=0, z=0, padre=None, pose=None):
        """ruta: 'via/Via_Madera_6' (nivel 0), con _LOD1, o la de un tren desde la raiz del repositorio. giro: grados a la derecha. pose: {pieza: (eje, grados) o (dx, dy, dz)}"""
        r = ruta if '_LOD' in ruta else ruta+'_LOD0'; r = os.path.join(RAIZ if r.startswith('modelos/') else ESC, r+'.glb')
        if r not in s.cache:
            a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=r); n = [o for o in bpy.data.objects if o not in a]
            for o in n:
                if o.animation_data: o.animation_data_clear()
            s.cache[r] = [o for o in n if o.name.split('.')[0] not in ('Icosphere',)]; [o.hide_set(True) for o in n]
            for o in n: o.hide_render = True
        m = {}; s.n += 1
        for o in s.cache[r]: k = o.copy(); m[o] = k; s.sc.collection.objects.link(k); k.hide_render = False; k.name = f'{s.n}|{o.name}'
        for o, k in m.items():
            if o.parent in m: k.parent = m[o.parent]; k.matrix_parent_inverse = o.matrix_parent_inverse
        raiz = next(k for o, k in m.items() if o.parent is None)
        if padre: raiz.parent = padre; raiz.location = (x, y, z)
        else: raiz.location = (-x, -y, z)
        raiz.rotation_mode = 'XYZ'; raiz.rotation_euler = (0, 0, -math.radians(giro)); s.piezas = {o.name.split('.')[0].split('_LOD')[0]: k for o, k in m.items()}
        for p, v in (pose or {}).items():
            k = s.piezas[p]
            if len(v) == 2: k.rotation_mode = 'XYZ'; i = 'xyz'.index(v[0]); e = list(k.rotation_euler); e[i] += math.radians(v[1])*(-1 if i < 2 else 1); k.rotation_euler = e
            else: k.location = k.location+V((-v[0], -v[1], v[2]))
        return raiz
    def luz(s, e=3.4, alt=46, az=-48):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.60, .72, .88, 1); b.inputs[1].default_value = .75; l = bpy.data.lights.new('sol', 'SUN'); l.energy = e; l.angle = .02; l.color = (1, .95, .87); o = bpy.data.objects.new('sol', l); s.sc.collection.objects.link(o); o.rotation_euler = (math.radians(alt), 0, math.radians(az))
    def foto(s, sal, de, a, lente=35, tam=(1500, 850), muestras=14, orto=None):
        sc = s.sc
        if not sc.world: s.luz()
        c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); p, q = GIRO @ V(de), GIRO @ V(a); o.location = p; o.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 2000; c.lens = lente
        if orto: c.type = 'ORTHO'; c.ortho_scale = orto
        sc.camera = o; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.resolution_x, r.resolution_y = tam; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 85; r.filepath = sal; os.makedirs(os.path.dirname(sal), exist_ok=True); bpy.ops.render.render(write_still=True); print('foto', sal, flush=True)
