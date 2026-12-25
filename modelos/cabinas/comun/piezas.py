"""Materiales, constructor de piezas, animaciones y exportacion de las cabinas."""
import bpy, bmesh, os, sys, json, math, struct, io, importlib.util, numpy as np
from mathutils import Vector as V, Matrix
from PIL import Image
AQUI = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(AQUI, '../..')
def _carga(n, r): sp = importlib.util.spec_from_file_location(n, os.path.join(MOD, r)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
tt4 = _carga('tt4', 'vagones/renfe_tt4/fuente/modelo.py'); kit = _carga('kit', 'escenario/comun/kit.py')      # constructor de mallas, oclusion y compactado: los mismos que en el resto de modelos
geo = tt4.geo; roundpoly, offpoly = geo.roundpoly, geo.offpoly; sin, cos, pi = math.sin, math.cos, math.pi; X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

# nombre: (color sRGB, aspereza, metal, dibujo que se repite)
MATS = {'negro': ((28, 28, 30), .55, 0, 'grano'), 'goma': ((22, 22, 23), .85, 0, 'grano'), 'acero': ((176, 178, 180), .32, .9, 'grano'), 'hierro': ((70, 72, 75), .5, .7, 'grano'), 'laton': ((190, 148, 72), .3, .9, 'grano'), 'cobre': ((178, 100, 62), .34, .9, 'grano'),
        'rojo': ((178, 32, 26), .45, 0, 'grano'), 'amarillo': ((222, 172, 38), .5, 0, 'grano'), 'verde': ((38, 120, 62), .5, 0, 'grano'), 'blanco': ((222, 222, 216), .5, 0, 'grano'), 'madera': ((134, 88, 48), .6, 0, 'veta'), 'marca': ((240, 240, 235), .6, 0, None), 'aguja': ((236, 90, 30), .5, 0, None)}

class Pieza(tt4.P3):
    def __init__(s): super().__init__(0)
    def cara(s, pts, col, out, uvs=None):
        p = [V(q) for q in pts]; n = V()
        for i in range(1, len(p)-1): n += (p[i]-p[0]).cross(p[i+1]-p[0])
        f = list(range(len(p))); f = f[::-1] if n.dot(V(out)) < 0 else f; s.ab.add(s.npr); s.add(p, [f], col, [[uvs[i] for i in f]] if uvs else None)
    def losa(s, g, z0, z1, col, canto=None, bajo=True):
        """poligono de shapely (sin huecos) extruido entre dos alturas"""
        for h in getattr(g, 'geoms', [g]):
            if h.geom_type != 'Polygon' or h.area < 1e-4: continue
            q = [(x, y) for x, y in h.exterior.simplify(.003).coords[:-1]]; A = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])); q = q if A > 0 else q[::-1]; n = len(q)
            s.cara([(x, y, z1) for x, y in q], col, Z)
            if bajo: s.cara([(x, y, z0) for x, y in q], col, -Z)
            for (a, b) in zip(q, q[1:]+q[:1]): d = V((b[1]-a[1], a[0]-b[0], 0)); s.cara([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], canto or col, d)
    def blando(s, c, d, r, col, R=None, n=4):
        """cojin: caja de medidas d con los cantos muy redondos"""
        c, R = V(c), R or Matrix.Identity(3); w, l, h = (k/2 for k in d); r = min(r, h*.95); an = []
        for k in range(2*n+2):
            a = -pi/2+pi/2*k/n if k <= n else pi/2*(k-n-1)/n; z = (-h+r if k <= n else h-r)+r*sin(a); q = r*(1-cos(a)); an.append([c+R @ V((x, y, z)) for x, y in roundpoly([(-w+q, -l+q), (w-q, -l+q), (w-q, l-q), (-w+q, l-q)], max(.012, r*1.3-q*.6), 3)])
        s.loft(an, col)
    def rueda(s, c, eje, R, r, col, radios=3, cubo='hierro', n=22):
        """volante: aro, radios y cubo"""
        c, d = V(c), V(eje).normalized(); u, w = s.frame(d); s.tube([c+(u*cos(2*pi*k/n)+w*sin(2*pi*k/n))*R for k in range(n+1)], r, 8, col); s.cyl(c-d*r*1.6, c+d*r*1.6, R*.16, 12, cubo)
        for k in range(radios): a = 2*pi*k/radios+pi/2; s.cyl(c, c+(u*cos(a)+w*sin(a))*R, r*.6, 6, cubo)
    def aplica(s, M, desde):
        for i in range(desde, len(s.v)): s.v[i] = M @ s.v[i]

def _dibujos():
    """texturas pequenas que se repiten, casi blancas: multiplican el color del material"""
    a = np.random.default_rng(4); from scipy.ndimage import gaussian_filter as gf
    def cubre(m): m = (m-m.mean())/m.std(); return m
    g = .95+.018*cubre(gf(a.normal(size=(256, 256)), 1, mode='wrap'))+.022*cubre(gf(a.normal(size=(256, 256)), 22, mode='wrap'))
    y, x = np.mgrid[0:256, 0:256]; v = .86+.06*np.sin(y/256*2*pi*9+2.2*np.sin(x/256*2*pi)+cubre(gf(a.normal(size=(256, 256)), (3, 40), mode='wrap'))*.9)+.02*cubre(gf(a.normal(size=(256, 256)), (1, 18), mode='wrap'))
    t = .88+.07*(((x//4+y//4) % 2)*2-1)+.03*a.normal(size=(256, 256)); e = np.full((256, 256), .74)                                   # tela, y chapa de lagrima
    for i in range(8):
        for j in range(8):
            cx, cy = i*32+16, j*32+16; s = 1 if (i+j) % 2 else -1; u, w = (x-cx+(y-cy)*s)/1.414, (-(x-cx)*s+(y-cy))/1.414; m = np.clip(1.4-((u/11)**2+(w/3.4)**2), 0, 1); e = np.maximum(e, .74+.26*m)
    e += .02*cubre(gf(a.normal(size=(256, 256)), 9, mode='wrap')); r = .90+.05*np.sign(np.sin(y/256*2*pi*16))+.012*a.normal(size=(256, 256)); out = {}
    for n, m in (('grano', g), ('veta', v), ('tela', t), ('lagrima', e), ('estriado', r)): c = (np.clip(m, 0, 1)*255).astype(np.uint8); out[n] = Image.fromarray(np.dstack([c]*3))
    return out
DIB = _dibujos()
def _img(nombre, pil):
    pil = pil.convert('RGB'); i = bpy.data.images.new(nombre, *pil.size); a = np.ones((pil.size[1], pil.size[0], 4), np.float32); a[..., :3] = np.asarray(pil)[::-1]/255.; i.pixels.foreach_set(a.ravel()); i.pack(); return i
lin = lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4

class Taller:
    """crea los materiales a medida que hacen falta y convierte cada Pieza en un objeto"""
    def __init__(s, colores, instr): s.col = {**MATS, **colores}; s.instr = instr; s.mat = {}; s.im = {}; s.factor = {}
    def imagen(s, n):
        if n not in s.im: s.im[n] = _img('T_Cab_'+n, s.instr if n == 'instrumentos' else DIB[n])
        return s.im[n]
    def material(s, c, imagen=None):
        if c in s.mat: return s.mat[c]
        esp = {'#uv': 'M_Instrumentos', '#luz': 'M_Pantallas', '$cristal': 'M_Cristal', '$parabrisas': 'M_Parabrisas', '$fuera': 'M_Exterior'}; m = bpy.data.materials.new(esp.get(c, 'M_Cab_'+c)); s.mat[c] = m; m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
        if c in ('$cristal', '$parabrisas'): b.inputs['Base Color'].default_value = (.75, .82, .80, 1); b.inputs['Alpha'].default_value = .10; b.inputs['Roughness'].default_value = .05; m.surface_render_method = 'BLENDED'; return m
        col, asp, met, dib = {'#uv': (None, .5, 0, 'instrumentos'), '#luz': (None, .35, 0, 'instrumentos'), '$fuera': (None, .7, 0, None)}.get(c) or s.col[c]; b.inputs['Roughness'].default_value = asp; b.inputs['Metallic'].default_value = met; im = imagen or (s.imagen(dib) if dib else None); sal = None
        if im: t = N.new('ShaderNodeTexImage'); t.image = im; sal = t.outputs[0]
        if col:
            f = [lin(k/255) for k in col]; s.factor[m.name] = f
            if sal: q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; L.new(sal, q.inputs[6]); q.inputs[7].default_value = (*f, 1); sal = q.outputs[2]
            else: r = N.new('ShaderNodeRGB'); r.outputs[0].default_value = (*f, 1); sal = r.outputs[0]
        va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs[0].default_value = 1; L.new(sal, q.inputs[6]); L.new(va.outputs[0], q.inputs[7]); L.new(q.outputs[2], b.inputs['Base Color'])
        if c == '#luz': L.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .8
        return m
    def objeto(s, P, nombre, padre=None, M=None, angulo=34, liso=False):
        me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in P.v], [], P.f); U = me.uv_layers.new(name='UVMap'); ran = {}
        for p, c in zip(me.polygons, P.c):
            if c not in ran: ran[c] = len(ran); me.materials.append(s.material(c))
            p.material_index = ran[c]; p.use_smooth = True; q = P.uvq.get(p.index); n = p.normal; ax = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != ax]; e = .5 if c != 'asiento' else .25
            for j, li in enumerate(p.loop_indices): k = me.vertices[p.vertices[j]].co; U.data[li].uv = q[j][:2] if q else (k[r[0]]/e, k[r[1]]/e)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); por = {}
        for i, k in enumerate(P.pr):
            if k not in P.ab: por.setdefault(k, []).append(bm.faces[i])
        if por: bmesh.ops.recalc_face_normals(bm, faces=[f for v in por.values() for f in v])
        for fc in por.values():
            c0 = sum((f.calc_center_median() for f in fc), V())/len(fc)
            if sum((f.calc_center_median()-c0).dot(f.normal)*f.calc_area() for f in fc) < 0: bmesh.ops.reverse_faces(bm, faces=fc)
        if liso: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4)
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(4) < math.radians(angulo) and e.link_faces[0].material_index == e.link_faces[1].material_index
        if liso: bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.6), verts=bm.verts, edges=[e for e in bm.edges], delimit={'MATERIAL'})
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bm.to_mesh(me); bm.free(); me.validate()
        o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); o.parent = padre
        if M is not None: o.matrix_local = M
        return o
def vacio(n, padre, M):
    o = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.matrix_local = M; o.empty_display_size = .1; return o

def anima(o, pista, eje, g0, g1, dur=1., vuelta=False):
    """giro local de g0 a g1 grados en 'dur' segundos (y de vuelta si 'vuelta'). El juego coloca el mando en el punto de la animacion que toque"""
    o.rotation_mode = 'QUATERNION'; q0 = o.rotation_quaternion.copy(); act = bpy.data.actions.new(f'{pista}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; n = max(4, math.ceil(abs(g1-g0)/30)); N = round(dur*30); F = []
    for k in range(n+1): F.append((k/n*(N/2 if vuelta else N), g0+(g1-g0)*(k/n if not vuelta else .5-.5*cos(pi*k/n))))
    if vuelta: F += [(N-t, g) for t, g in F[-2::-1]]
    from mathutils import Quaternion as Q
    for t, g in F: o.rotation_quaternion = q0 @ Q(eje, math.radians(g)); o.keyframe_insert('rotation_quaternion', frame=t)
    for l in act.layers:
        for st in l.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = pista; st = tr.strips.new(pista, 0, act); st.action_slot = slot; tr.mute = True; o.rotation_quaternion = q0 @ Q(eje, math.radians(0 if pista.startswith(('Inversor', 'Bocina')) and g0*g1 < 0 else g0))

def exporta(ruta):
    bpy.context.scene.render.fps = 30; bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=88, export_animations=True, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = b[28+n:]; T = []                            # compacta() rehace los datos: las texturas se apartan y se vuelven a meter
    for i in j.get('images', ()): v = j['bufferViews'][i.pop('bufferView')]; o = v.get('byteOffset', 0); T.append(bn[o:o+v['byteLength']]); i['uri'] = 'x'
    _escribe(ruta, j, bn); kit.compacta(ruta); b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bn = bytearray(b[28+n:28+n+j['buffers'][0]['byteLength']])
    for i, t in zip(j.get('images', ()), T): i.pop('uri'); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(bn), 'byteLength': len(t)}); i['bufferView'] = len(j['bufferViews'])-1; bn += t+b'\0'*(-len(t) % 4)
    j['buffers'] = [{'byteLength': len(bn)}]; _escribe(ruta, j, bytes(bn))
def _escribe(ruta, j, bn): t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4); bn += b'\0'*(-len(bn) % 4); open(ruta, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(bn))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(bn), b'BIN\0')+bn)
def lee(ruta): b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20+n])
