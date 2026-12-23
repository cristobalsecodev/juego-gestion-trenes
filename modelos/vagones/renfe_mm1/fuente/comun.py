"""Lo que comparten la plataforma MM1 y sus cargas: pintura envejecida, material, niveles de detalle y exportacion.
El constructor de mallas (P3), las UV y la oclusion son los de la tolva TT4."""
import bpy, cv2, importlib.util, json, os, numpy as np
from mathutils import Matrix, Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '../../..')

def cargar(nombre, ruta):
    sp = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
tt4 = cargar('modelo_tt4', os.path.join(RAIZ, 'vagones/renfe_tt4/fuente/modelo.py')); geo, P3 = tt4.geo, tt4.P3

# ================= TEXTURAS =================
rgb = lambda h: np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)
mix = lambda a, b, m: a*(1-m[..., None])+b*m[..., None]
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def ruido(h, w, sx, sy, seed):
    q = max(1, int(min(sx, sy)/3)); a = np.random.default_rng(seed).normal(size=(h//q+2, w//q+2)).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), sigmaX=sx/q, sigmaY=sy/q); return cv2.resize((a-a.mean())/a.std(), (w, h), interpolation=cv2.INTER_CUBIC)
def pintura(h, w, tonos, oxido, seed, dano=1.):
    """pintura vieja: tres tonos, churretes verticales y desconchones. Devuelve color, rugosidad, relieve y ruidos"""
    g = ruido(h, w, 160, 90, seed); m = ruido(h, w, 26, 22, seed+1); f = ruido(h, w, 3, 3, seed+2); st = ruido(h, w, 3.5, 110, seed+3)
    c = mix(np.broadcast_to(tonos[0], (h, w, 3)), tonos[1], np.clip(.38+.22*g+.10*m, 0, 1)); c = mix(c, tonos[2], np.clip(.16*st+.10*m, 0, .55))
    d = sm(1.75, 2.15, m*.75+f*.35+g*.45)*dano; c = mix(c, oxido, d*.8); return c*(1+.022*f)[..., None], .56+.06*m+.2*d, -.35*d+.05*f, st, m
def guardar(sal, nombre, col, rough, metal, hgt):
    rng = np.random.default_rng(7); H = cv2.GaussianBlur(hgt, (0, 0), .8); gx = cv2.Sobel(H, cv2.CV_32F, 1, 0, ksize=3)/8; gy = cv2.Sobel(H, cv2.CV_32F, 0, 1, ksize=3)/8
    n = np.dstack([-gx*1.6, gy*1.6, np.ones_like(gx)]); n = np.uint8(np.round((n/np.linalg.norm(n, axis=2, keepdims=True)*.5+.5)*255))
    cv2.imwrite(f'{sal}/T_{nombre}_Color.png', np.uint8(np.clip(col+rng.normal(0, 1, col.shape[:2]+(1,)), 0, 255))[..., ::-1]); cv2.imwrite(f'{sal}/T_{nombre}_Normal.png', n[..., ::-1])
    orm = np.dstack([metal, np.clip(rough, .05, 1), np.ones_like(rough)]); cv2.imwrite(f'{sal}/T_{nombre}_ORM.png', np.uint8(cv2.resize(orm, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)*255))

# ================= MATERIAL Y MONTAJE =================
def material(sal, nombre):
    m = bpy.data.materials.new('M_'+nombre); m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']
    def tx(t, cs): n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{sal}/T_{nombre}_{t}.png'); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = N.new('ShaderNodeNormalMap'); L.new(tx('Normal', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], b.inputs['Normal'])
    va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L.new(tx('Color', 'sRGB'), mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    sp = N.new('ShaderNodeSeparateColor'); L.new(tx('ORM', 'Non-Color'), sp.inputs[0]); L.new(sp.outputs[1], b.inputs['Roughness']); L.new(sp.outputs[2], b.inputs['Metallic']); return m
def objeto(P, nombre, mat, tex): tt4.tex = tex; return tt4.objeto(P, nombre, {'tt4': mat})
def nodo(nombre, padre=None, pos=(0, 0, 0)): o = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(o); o.parent = padre; o.location = pos; return o
def nivel(objs, nombre, lv):
    """mueve los objetos a su coleccion y les pone el sufijo del nivel"""
    c = bpy.data.collections.new(nombre); bpy.context.scene.collection.children.link(c); n = 0
    for o in objs:
        c.objects.link(o); bpy.context.scene.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    print(nombre, n, {o.name: len(o.data.loop_triangles) for o in objs if o.type == 'MESH'}); return c
def exportar(col, ruta, anim=False):
    for o in bpy.data.objects: o.select_set(o.name in col.objects)
    # Blender no rehace su grafo al quitar el silencio a una pista: hay que tocar la accion. El exportador lo hace con los objetos, pero no con las claves de forma, y las muestrea quietas si llegan silenciadas
    ad = [k.animation_data for k in {o.data.shape_keys for o in col.objects if o.type == 'MESH'} if k and k.animation_data] if anim else []; mudas = [t for a in ad for t in a.nla_tracks if t.mute]
    for t in mudas: t.mute = False
    for a in ad: a.action = None
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=ruta, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=anim, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
    for t in mudas: t.mute = True
def comprobar_abrir(ruta):
    """lee en el GLB los valores de cada animacion _abrir, sin pasar por Blender: una clave de forma tiene que ir de 0 a 1 sin retroceder, y una pieza que se desplaza o gira, moverse"""
    b = open(ruta, 'rb').read(); n = int.from_bytes(b[12:16], 'little'); j = json.loads(b[20:20+n]); dat = b[28+n:]
    def valores(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(dat, np.float32, a['count']*{'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']], v.get('byteOffset', 0)+a.get('byteOffset', 0))
    for a in j.get('animations', []):
        if not a['name'].endswith('_abrir'): continue
        mueve = False
        for c in a['channels']:
            s = a['samplers'][c['sampler']]; v = valores(s['output']).reshape(j['accessors'][s['input']]['count'], -1); mueve |= np.ptp(v, axis=0).max() > 1e-3
            if c['target']['path'] == 'weights': assert np.abs(v[0]).max() < 1e-3 and np.abs(v[-1]-1).max() < 1e-3 and np.diff(v, axis=0).min() > -1e-4, f'{a["name"]}: la clave de forma va de {v[0]} a {v[-1]}, no de 0 a 1'
        assert mueve, f'{a["name"]}: la animacion no mueve nada'
def mitad():
    for i in bpy.data.images: i.scale(max(256, i.size[0]//2), max(256, i.size[1]//2))
def guardar_blend(ruta, ocultas):
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:       # texturas a tamano completo, en JPEG para que pese menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    for n in ocultas: bpy.context.view_layer.layer_collection.children[n].hide_viewport = True; bpy.data.collections[n].hide_render = True
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.ops.wm.save_as_mainfile(filepath=ruta, compress=True)
