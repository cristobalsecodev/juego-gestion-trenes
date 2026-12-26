"""Escenas de comprobacion: coloca GLB ya exportados y los fotografia con Cycles. Coordenadas como en kit.py: x derecha, y avance, z altura."""
import bpy, json, math, os; from mathutils import Matrix, Vector as V
from kit import GIRO, ESC, RAIZ, TIERRA, HILO
def _padres(o):
    while o: yield o; o = o.parent
class Vista:
    def __init__(s, suelo=TIERRA, color=(.17, .15, .095), hueco=None):
        """hueco: (x, y, radio) de un agujero redondo en el terreno"""
        bpy.ops.wm.read_factory_settings(use_empty=True); s.sc = bpy.context.scene; s.cache = {}; s.n = 0
        if suelo is not None:
            me = bpy.data.meshes.new('suelo'); me.from_pydata([(-900, -900, suelo), (900, -900, suelo), (900, 900, suelo), (-900, 900, suelo)], [], [(0, 1, 2, 3)])
            if hueco:
                from mathutils.geometry import tessellate_polygon; hx, hy, hr = hueco; P = [V((a, b, suelo)) for a, b in ((-900, -900), (900, -900), (900, 900), (-900, 900))]; Q = [V((-hx+hr*math.cos(k*math.pi/36), -hy-hr*math.sin(k*math.pi/36), suelo)) for k in range(72)]; me.clear_geometry(); T = [t if ((P+Q)[t[1]]-(P+Q)[t[0]]).cross((P+Q)[t[2]]-(P+Q)[t[0]]).z > 0 else t[::-1] for t in tessellate_polygon([P, Q])]; me.from_pydata(P+Q, [], T)
            o = bpy.data.objects.new('suelo', me); s.sc.collection.objects.link(o); m = bpy.data.materials.new('suelo'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; me.materials.append(m)
            N, L = m.node_tree.nodes, m.node_tree.links; t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.2; t.inputs['Detail'].default_value = 8; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = (*[c*.65 for c in color], 1); r.color_ramp.elements[1].color = (*[c*1.25 for c in color], 1); g = N.new('ShaderNodeNewGeometry'); L.new(g.outputs['Position'], t.inputs['Vector']); L.new(t.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs['Base Color'])
    def pon(s, ruta, x=0, y=0, giro=0, z=0, padre=None, pose=None):
        """ruta: 'via/Via_Madera_6' (nivel 0), con _LOD1, o la de un tren desde la raiz del repositorio. giro: grados a la derecha. pose: {pieza: (eje, grados) o (dx, dy, dz)}"""
        r = ruta if '_LOD' in ruta else ruta+'_LOD0'; r = os.path.join(RAIZ if r.startswith('modelos/') else ESC, r+'.glb')
        if r not in s.cache:
            a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=r); n = [o for o in bpy.data.objects if o not in a]
            s._alza(n); s._hojas(n)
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
    panto = 0                                                     # numero del pantografo que se sube hasta el hilo en los trenes electricos; 0, ninguno
    def _alza(s, n):
        """congela los objetos importados sin animacion; si toca, con un pantografo a la altura del hilo"""
        A = [(o, t) for o in n if o.animation_data for t in o.animation_data.nla_tracks if s.panto and t.name.startswith(f'Pantografo_{s.panto}_subir')]
        if A:
            for o, t in A: d = o.animation_data; d.action = t.strips[0].action; d.action_slot = t.strips[0].action_slot
            def alto(f): s.sc.frame_set(int(f), subframe=f % 1); bpy.context.view_layer.update(); return max((o.matrix_world @ v.co).z for o in n if o.type == 'MESH' and any(p.name.startswith(f'Pantografo_{s.panto}') for p in _padres(o)) for v in o.data.vertices)
            a, b = 1., max(t.strips[0].action.frame_range[1] for _, t in A)
            if alto(b) > HILO:
                for _ in range(12): m = (a+b)/2; a, b = (m, b) if alto(m) < HILO else (a, m)
            print('pantografo a', round(alto(b), 3)); G = [(o, o.matrix_basis.copy()) for o, _ in A]
        for o in n:
            if o.animation_data: o.animation_data_clear()
        for o, m in G if A else (): o.matrix_basis = m
    def _hojas(s, n):
        """las hojas dejan pasar parte de la luz"""
        for m in {k.material for o in n if o.type == 'MESH' for k in o.material_slots if k.material and k.material.name.split('.')[0] in ('M_Hojas', 'M_Lejanos')}:
            N, L = m.node_tree.nodes, m.node_tree.links
            if 'paso' in N: continue
            b = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); sal = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); c = b.inputs['Base Color'].links[0].from_socket; a = b.inputs['Alpha'].links[0].from_socket; L.remove(b.inputs['Alpha'].links[0]); b.inputs['Alpha'].default_value = 1; t = N.new('ShaderNodeBsdfTranslucent'); L.new(c, t.inputs[0]); x = N.new('ShaderNodeMixShader'); x.name = 'paso'; x.inputs[0].default_value = .5; L.new(b.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); tr = N.new('ShaderNodeBsdfTransparent'); y = N.new('ShaderNodeMixShader'); L.new(a, y.inputs[0]); L.new(tr.outputs[0], y.inputs[1]); L.new(x.outputs[0], y.inputs[2]); L.new(y.outputs[0], sal.inputs[0])
    def luz(s, e=3.4, alt=50, az=38):
        w = bpy.data.worlds.new('w'); s.sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.60, .72, .88, 1); b.inputs[1].default_value = .75; l = bpy.data.lights.new('sol', 'SUN'); l.energy = e; l.angle = .02; l.color = (1, .95, .87); o = bpy.data.objects.new('sol', l); s.sc.collection.objects.link(o); o.rotation_euler = (math.radians(alt), 0, math.radians(az))
    def foto(s, sal, de, a, lente=35, tam=(1500, 850), muestras=14, orto=None):
        sc = s.sc
        if not sc.world: s.luz()
        c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); p, q = GIRO @ V(de), GIRO @ V(a); o.location = p; o.rotation_euler = (q-p).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = max(20000, 4*(q-p).length); c.lens = lente
        if orto: c.type = 'ORTHO'; c.ortho_scale = orto
        sc.camera = o; r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 40; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; r.resolution_x, r.resolution_y = tam; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 85; r.filepath = sal; os.makedirs(os.path.dirname(sal), exist_ok=True); bpy.ops.render.render(write_still=True); print('foto', sal, flush=True)

class Playa(Vista):
    """monta vias encadenando piezas por sus conexiones. Un punto de via es (x, y, rumbo en grados)"""
    def ficha(s, n): return json.load(open(f'{RAIZ}/datos/escenario/{n.lower()}.json'))
    def pieza(s, n, p, de='A', lv=0):
        """pone una pieza con su conexion 'de' en p y devuelve donde quedan las demas"""
        q = {k['id']: k for k in s.ficha(n)['conexiones']}; A = q[de]; g = p[2]-(A['giro_grados']+180); r = math.radians(g); c, z = math.cos(r), math.sin(r); f = lambda k: (p[0]+(k[0]-A['posicion_m'][0])*c+(k[2]-A['posicion_m'][2])*z, p[1]-(k[0]-A['posicion_m'][0])*z+(k[2]-A['posicion_m'][2])*c); x, y = f((0, 0, 0)); s.pon(f'via/{n}_LOD{lv}', x, y, g); return {i: (*f(k['posicion_m']), (g+k['giro_grados']+180) % 360-180) for i, k in q.items() if i != de}
    def recta(s, p, L, t='Hormigon', lv=0):
        """rellena L metros con modulos de 6 y 1,2 m, estirados para que cierren"""
        a = int((L+.3)//6); b = round((L-6*a)/1.2); k = L/(6*a+1.2*b); x, y, r = p; c, z = math.cos(math.radians(r)), math.sin(math.radians(r)); d = 0
        for n, m in ((a, '6'), (b, '1_2')):
            for _ in range(n): o = s.pon(f'via/Via_{t}_{m}_LOD{lv}', x+d*z, y+d*c, r); o.scale = (1, k, 1); d += (6 if m == '6' else 1.2)*k
        return x+L*z, y+L*c, r
    def tren(s, x, y, coches, lv=0):
        """fila de vehiculos en una via recta (x), el primero con el extremo de delante en y + algo; cada uno detras del anterior hacia -y. coches: [(tipo/ficha, {carga: [(ruta, posicion, altura)]})]"""
        for c in coches:
            n, cargas = c if isinstance(c, tuple) else (c, ()); f = json.load(open(f'{RAIZ}/datos/{n}.json')); L = f['longitud_m']; mit = f.get('mitades') or f.get('secciones')
            for m in mit or [{'centro_m': 0, 'girado': False}]:
                o = s.pon(f"{f['modelo']}_LOD{lv}", x, y-L/2-m['centro_m'], 180 if m['girado'] else 0); piezas = s.piezas
                for ruta, py, pz in cargas: s.pon(f'modelos/cargas/{ruta}_LOD{lv}', 0, py, 0, pz, padre=piezas['Carga'])
            y -= L
        return y

LUZ = {'rojo': (1, .03, .02), 'verde': (.05, 1, .35), 'amarillo': (1, .5, .03), 'blanco': (1, .95, .85), 'azul': (.05, .2, 1), 'lampara': (1, .85, .6), 'ventanas': (1, .75, .4)}
def enciende(v, *piezas, fuerza=2.2):
    """enciende luces del ultimo objeto puesto en la vista v: el mismo material, con emision"""
    for n in piezas:
        o = v.piezas[n]; o.data = o.data.copy(); c = LUZ[next(k for k in LUZ if k in n.lower())]; m = bpy.data.materials.new('luz'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = fuerza; o.data.materials[0] = m
