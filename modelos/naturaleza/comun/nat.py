"""Lo que comparten los modelos de naturaleza. Usa el constructor de mallas del escenario (kit.py) y le anade hojas con transparencia, normales de copa, cuatro niveles de detalle y arboles que crecen solos.
Se dibuja en metros, con x = derecha, y = fondo y z = altura; el suelo esta en z = 0."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.abspath(os.path.join(AQUI, '..')); sys.path[:0] = [AQUI, os.path.join(BASE, '..', 'escenario', 'comun')]
import hojas, tierra, follaje, kit; from kit import *; from scipy.spatial import cKDTree
NDATOS = os.path.join(RAIZ, 'datos', 'naturaleza'); NIVELES = 4; SALIDA, PREFIJO = BASE, 'modelos/naturaleza'      # donde se guarda; los modelos de ciudad lo cambian
_y = 0
for _n, (_p, _k) in tierra.NAT.items(): TIRAS[_n] = ('Naturaleza', _y+8, _p, _k, 2048, 4096); _y += _p+16
for _n, _m in tierra.SUELOS.items(): TIRAS['s_'+_n] = (f'Suelo_{_n.capitalize()}', 0, 2048, 2048/_m, 2048, 2048)
TIRAS['montes'] = ('Montes', 0, 2048, 1., 4096, 2048)
CARPETA = lambda h: os.path.join(BASE, 'suelos') if h.startswith('Suelo_') else os.path.join(BASE, 'texturas') if h in ('Naturaleza', 'Hojas', 'Lejanos', 'Montes') else hojas.TEX

class Hojas:
    """tarjetas con una celda del atlas de hojas. Se ven por las dos caras y su normal apunta hacia fuera de la copa, para que el arbol se ilumine como un volumen"""
    def __init__(s, lv): s.lv = lv; s.v = []; s.n = []; s.uv = []; s.c = []
    def cara(s, p, celda, normales, c=(1, 1, 1), ab=((0, 0), (1, 0), (1, 1), (0, 1))):
        p = [V(q) for q in p]; nm = sum((V(q) for q in normales), V((0, 0, 0)))
        if (p[1]-p[0]).cross(p[3]-p[0]).dot(nm) < 0: p, normales, ab = p[::-1], normales[::-1], ab[::-1]        # el derecho, hacia fuera de la copa
        s.v += [V(q) for q in p]; s.n += [V(q).normalized() for q in normales]; s.uv += [follaje.uv(celda, *q) for q in ab]; s.c.append(c)
    def tarjeta(s, o, d, lado, w, h, celda, centro, c=(1, 1, 1), comba=0., mezcla=.8, base=0.):
        """rectangulo que nace en o y crece hacia d, con el ancho hacia 'lado'. centro: hacia donde no miran las normales. comba: doblado hacia abajo en la punta"""
        o, d, l = V(o), V(d).normalized(), V(lado).normalized(); l = (l-d*l.dot(d)).normalized(); nc = d.cross(l); q = [o-d*base-l*w/2, o-d*base+l*w/2, o+d*(h-base)+l*w/2, o+d*(h-base)-l*w/2]; g = lambda p: ((p-V(centro)).normalized()*mezcla+(nc if nc.z >= 0 else -nc)*(1-mezcla)+Z*.15) if centro is not None else Z
        if comba and s.lv < 2: m0, m1 = (q[0]+q[3])/2, (q[1]+q[2])/2; q[2], q[3] = q[2]-Z*comba*h, q[3]-Z*comba*h; s.cara([q[0], q[1], m1, m0], celda, [g(p) for p in (q[0], q[1], m1, m0)], c, ((0, 0), (1, 0), (1, .5), (0, .5))); s.cara([m0, m1, q[2], q[3]], celda, [g(p) for p in (m0, m1, q[2], q[3])], c, ((0, .5), (1, .5), (1, 1), (0, 1)))
        else: s.cara(q, celda, [g(p) for p in q], c)

def _mat_hojas(n='M_Hojas'):
    m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_backface_culling = False; m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; q = n[2:]+'_Color'; i = bpy.data.images.get(q)
    if not i: i = bpy.data.images.new(q, 8, 8, alpha=True); i.pack()
    k = N.new('ShaderNodeTexImage'); k.image = i; va = N.new('ShaderNodeVertexColor'); va.layer_name = 'Color'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(k.outputs[0], mx.inputs[6]); L.new(va.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); r = N.new('ShaderNodeMath'); r.operation = 'ROUND'; L.new(k.outputs[1], r.inputs[0]); L.new(r.outputs[0], b.inputs['Alpha']); b.inputs['Roughness'].default_value = .75; b.inputs['Specular IOR Level'].default_value = .25; return m
def objeto_hojas(H, nombre, mat='M_Hojas'):
    me = bpy.data.meshes.new(nombre); n = len(H.v)//4; me.from_pydata([GIRO @ v for v in H.v], [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)]); me.materials.append(_mat_hojas(mat)); me.polygons.foreach_set('use_smooth', [True]*n); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(H.uv, np.float32).ravel()); at = me.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER'); at.data.foreach_set('color', np.repeat(np.array([(*c, 1) for c in H.c], np.float32), 4, 0).ravel()); me.color_attributes.active_color = at; me.update(); me.normals_split_custom_set([GIRO.to_3x3() @ q for q in H.n]); o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o); return o

# ================= CRECIMIENTO =================
def crece(forma, n, paso=.45, alcance=3.2, mata=.9, tronco=((0, 0, 0), (0, 0, 2)), sem=1, caida=0., tope=900):
    """colonizacion del espacio: las ramas crecen hacia puntos repartidos por la copa. forma(r) da puntos de la copa. Devuelve nudos y padres"""
    r = np.random.default_rng(sem); A = np.array([forma(r) for _ in range(n)]); N = [np.array(p, float) for p in tronco]; P = [-1]+list(range(len(N)-1)); viva = np.ones(len(A), bool)
    for _ in range(170):
        if not viva.any() or len(N) > tope: break
        d, i = cKDTree(np.array(N)).query(A[viva]); idx = np.nonzero(viva)[0]; cerca = d < alcance
        if not cerca.any(): alcance *= 1.35; continue
        D = {}
        for a, j in zip(idx[cerca], i[cerca]): D.setdefault(j, []).append(a)
        nuevos = []
        for j, k in D.items():
            v = (A[k]-N[j]); v = (v/np.linalg.norm(v, axis=1, keepdims=True)).sum(0)+r.normal(0, .22, 3)*math.sqrt(len(k)); v[2] -= caida*len(k); q = N[j]+v/max(np.linalg.norm(v), 1e-6)*paso; nuevos.append((q, j))
        antes = len(N); T = cKDTree(np.array(N))
        for q, j in nuevos:
            if T.query(q)[0] > paso*.45: N.append(q); P.append(j)
        d, _ = cKDTree(np.array(N)).query(A); viva &= d > mata
        if len(N) == antes: alcance *= .8; mata *= 1.15; viva &= d > mata
        if alcance < paso: break
    return np.array(N), np.array(P)
def grosores(P, r0, r1, e=2.3):
    """regla de Leonardo: el grueso de una rama es la suma de las que salen de ella"""
    n = len(P); h = [[] for _ in range(n)]; [h[p].append(i) for i, p in enumerate(P) if p >= 0]; R = np.zeros(n); hojas_ = np.zeros(n)
    for i in range(n-1, -1, -1): R[i] = 1 if not h[i] else sum(R[j]**e for j in h[i])**(1/e)
    k = (r0-r1)/max(R[0]-1, 1e-6); return r1+(R-1)*k, h
def ramas(M, N, R, hijos, corteza, rmin, lados=12, c=None, raiz=0):
    """convierte el esqueleto en tubos: cada uno sigue por el hijo mas grueso y de los demas salen otros"""
    pend = [(None, raiz)]
    while pend:
        p, i = pend.pop(); L = ([p] if p is not None else [])+[i]
        while hijos[i]:
            k = max(hijos[i], key=lambda q: R[q]); pend += [(i, q) for q in hijos[i] if q != k and R[q] >= rmin]
            if R[k] < rmin: break
            L.append(k); i = k
        if len(L) < 2: continue
        q = [V(N[j]) for j in L]; r = [R[j] for j in L]; r[0] = min(r[0], r[1]*1.25) if p is not None else r[0]
        if M.lv and len(q) > 4: s = [0, *range(2 if M.lv == 1 else 3, len(q)-1, 2 if M.lv == 1 else 4), len(q)-1]; q, r = [q[j] for j in s], [r[j] for j in s]
        n = max(3, round(lados*min(1, max(.30, r[1]/R[raiz])**.5)*(1, .6, .4, .4)[M.lv])); x = V((1, 0, 0)); an = []
        for j in range(len(q)):
            d = (q[min(j+1, len(q)-1)]-q[max(j-1, 0)]).normalized(); x = (x-d*x.dot(d)); x = x.normalized() if x.length > .05 else d.orthogonal().normalized(); y = d.cross(x); an.append([q[j]+(x*cos(2*pi*k/n)+y*sin(2*pi*k/n))*r[j] for k in range(n)])
        M.piel(an, corteza, c, tapas=False)
def pie(M, r, corteza, sem=1, h=.9, vuelo=1.9, n=14):
    """arranque del tronco, ensanchado en raices"""
    n = max(5, round(n*(1, .6, .4, .4)[M.lv])); f = lambda a, k: 1+k*(.55+.45*sin(5*a+sem)+.25*sin(3*a+2*sem)); zs = (-.35, 0, .18, .45, 1) if M.lv < 2 else (-.35, .2, 1); M.piel([[(r*cos(2*pi*i/n)*f(2*pi*i/n, (vuelo-1)*(1-max(0, z))**3), r*sin(2*pi*i/n)*f(2*pi*i/n, (vuelo-1)*(1-max(0, z))**3), z*h) for i in range(n)] for z in zs], corteza, tapas=False)

PERFIL = {'redonda': lambda t: sin(pi*min(1, .08+.92*t))**.62, 'huevo': lambda t: sin(pi*t**.72)**.75, 'ancha': lambda t: (1-t**2.6)**.5*(.72+.28*min(1, t*5)), 'parasol': lambda t: (1-t**2)**.5, 'columna': lambda t: min(1, 3.5*t+.25)*(1-t**3)**.6, 'llama': lambda t: sin(pi*min(1, t**.6))**.8, 'abierta': lambda t: (.35+.65*t)*(1-t**6)**.5}
def frondoso(g, H, z0, R, perfil, corteza, celdas, w, n, r0, sem, puntos=520, inclina=.0, tronco_dobla=.12, caida=0., huecos=.25, color=(1, 1, 1), var=.10, h_=None, ramas_ver=(.018, .05, .12, .2), mezcla=.8, pie_=1.9, paso=None, colgante=0., achata=1., tronco_n=None):
    """arbol o arbusto de hoja ancha (o pino): esqueleto que crece solo y tarjetas en las ramas finas. El esqueleto es el mismo en todos los niveles"""
    M = g.pieza('Tronco'); lv = g.lv; r = np.random.default_rng(sem); f = PERFIL[perfil]; fa = r.uniform(0, 6.28, 4)
    def forma(q):
        while True:
            t, a = q.random(), q.uniform(0, 2*pi); m = f(t)*(1+huecos*(.6*sin(2*a+fa[0]+3*t)+.5*sin(3*a+fa[1]-5*t)+.4*sin(5*a+fa[2]+7*t)))
            if q.random() < m: break
        d = R*m*math.sqrt(q.uniform(.12, 1.)); return d*cos(a)+inclina*t, d*sin(a)*achata, z0+(H-z0)*t
    k = tronco_n or max(3, int((z0+(H-z0)*.22)/.55)); T = [(0, 0, 0)]; an = r.uniform(0, 6.28)
    for i in range(k): T.append((T[-1][0]+r.normal(0, .05)*tronco_dobla*6*.5+cos(an)*tronco_dobla*.10*i/k, T[-1][1]+r.normal(0, .05)*tronco_dobla*6*.5+sin(an)*tronco_dobla*.10*i/k, (z0+(H-z0)*.22)*(i+1)/k))
    p = paso or max(.16, H*.034); N, P = crece(forma, puntos, p, p*8, p*2.1, T, sem, caida); G, hijos = grosores(P, r0, .008+.0006*H)
    if lv < 3:
        ramas(M, N, G, hijos, corteza, ramas_ver[lv]*H/10+.004, 12); pie_ and pie(M, r0, corteza, sem, min(1.2, r0*2.6), pie_)
    # tarjetas: donde la rama ya es fina
    fina = np.nonzero(G < max(.03*H/10+.012, np.quantile(G, .72)))[0]; r = np.random.default_rng(sem+7); m = (n, int(n*.40), int(n*.12), 0)[lv]; es = (1, 1.42, 2.25, 1)[lv]; B = g.hojas('Hojas'); cen = np.array([inclina*.5, 0, z0+(H-z0)*.42]); prof = np.linalg.norm((N[fina]-cen)/np.array([R, R*achata, (H-z0)*.55]), axis=1); peso = .15+np.clip(prof, 0, 1.2)**2; peso /= peso.sum(); el = r.choice(len(fina), m, p=peso) if m else []
    for j in el:
        i = fina[j]; o = V(N[i])+V(r.normal(0, p*.55, 3)); pa = V(N[P[i]]) if P[i] >= 0 else o-Z; d = (V(N[i])-pa).normalized()*.7+(o-V(cen)).normalized()*.8+V(r.normal(0, .5, 3))+Z*(.25-colgante); d.normalize(); e = es*float(r.uniform(.8, 1.2)); s = min(1, .64+.36*prof[j])*(.88+.12*min(1, max(0, (o.z-z0)/(H-z0))))*float(r.uniform(1-var, 1+var*.4)); ti = float(r.normal(0, var*.5)); B.tarjeta(o, d, V(r.normal(0, 1, 3)), w*e, (h_ or w)*e, celdas[int(r.integers(len(celdas)))], cen, (min(1, color[0]*s*(1+ti)), min(1, color[1]*s), min(1, color[2]*s*(1-ti))), .10, mezcla, w*e*.12)
    g.copa = (N, G)
def conifera(g, H, z0, R, corteza, celda, r0, sem, verticilos=38, por=8, potencia=1., caida=.10, alza=.38, w=.42, color=(1, 1, 1), claros=.0, ancho_min=.35, punta=True, comba=.16):
    """abeto, picea, alerce o cipres: tronco recto y pisos de ramas planas que caen un poco"""
    M = g.pieza('Tronco'); lv = g.lv; r = np.random.default_rng(sem); dob = r.uniform(-1, 1, 2)*.012*H; X = lambda t: V((dob[0]*sin(pi*t), dob[1]*sin(pi*t*.8), H*t))
    if lv < 3: k = (12, 6, 3)[lv]; n = (11, 7, 4)[lv]; M.piel([[X(i/k)+V((cos(2*pi*j/n), sin(2*pi*j/n), 0))*(r0*(1-i/k)**.85+.008) for j in range(n)] for i in range(k+1)], corteza, tapas=False); pie(M, r0*1.02, corteza, sem, r0*2.2, 1.6)
    if lv == 3: return
    B = g.hojas('Hojas'); q = np.random.default_rng(sem+3); vs = (verticilos, int(verticilos*.62), int(verticilos*.5))[lv]; np_ = (por, por-1, max(4, por-3))[lv]; gr = (1, 1.35, 2.0)[lv]; D = {}
    for i in range(vs):
        t = (i+.5)/vs; z = z0+(H-z0)*t*.985; L = R*(.93*(1-t)**potencia+.07)*(1 if t > .10 else .80+2*t); g0 = q.uniform(0, 6.28)
        for j in range(max(3, round(np_*(1 if t < .7 else .75)))):
            if q.random() < claros: continue
            a = g0+2*pi*j/np_+q.normal(0, .16); l = L*q.uniform(.78, 1.12); el = (t-.45)*alza*1.6-caida*(1-t)+q.normal(0, .07); d = V((cos(a)*cos(el), sin(a)*cos(el), sin(el))); o = X(z/H); s = (.80+.20*t)*q.uniform(.86, 1.05); ti = q.normal(0, .04); c = (min(1, color[0]*s*(1+ti)), min(1, color[1]*s), min(1, color[2]*s*(1-ti))); lad = V((-sin(a), cos(a), 0)); cen = V((0, 0, z-l*.55)); an = max(l*w*2*gr*.80, ancho_min*gr*.6)
            B.tarjeta(o+d*l*.04, d, lad+Z*q.normal(0, .22), an, l*1.02, celda, cen, c, comba, .62)
            if t < .9 and (lv < 2 or j % 2): B.tarjeta(o+d*l*.08-Z*.10*l, d-Z*.16, Z+lad*q.normal(0, .3), an*.42, l*.9, celda, cen, tuple(x*.82 for x in c), comba*.6, .62)
    if punta:
        for a in ((0, pi/2) if lv < 2 else (0,)): h = max(.5, (H-z0)*.12); B.tarjeta(X(1)-Z*h*.90, Z, V((cos(a), sin(a), 0)), h*.46*gr**.5, h, celda, X(.9), color, 0, .6)
def mata(g, R, H, celdas, w, n, sem, color=(1, 1, 1), var=.12, hueco=.25, alza=.9, nombre='Hojas', centro=(0, 0), base=0., h_=None, abre=1.):
    """matorral sin tronco: tarjetas que salen del suelo hacia fuera"""
    lv = g.lv; B = g.hojas(nombre); r = np.random.default_rng(sem); m = max(3, int(n*(1, .5, .22, 0)[lv])) if lv < 3 else 0; es = (1, 1.28, 1.7, 1)[lv]; cx, cy = centro
    for i in range(m):
        a, q = r.uniform(0, 6.28), math.sqrt(r.uniform(hueco*hueco, 1)); o = V((cx+R*.62*q*cos(a), cy+R*.62*q*sin(a), base+max(0, (H-w)*r.uniform(0, 1)*(1-.55*q*q)))); d = V((cos(a)*q*abre, sin(a)*q*abre, alza+r.normal(0, .15))); s = (.80+.20*min(1, (o.z+w*.5)/max(H, .01)))*r.uniform(1-var, 1.02); ti = r.normal(0, var*.4); e = es*r.uniform(.82, 1.15); l = V((-sin(a), cos(a), 0))+V(r.normal(0, .55, 3)); l.z *= .3; B.tarjeta(o, d, l, w*e, (h_ or w)*e, celdas[int(r.integers(len(celdas)))], (cx, cy, base-R*.3), (min(1, color[0]*s*(1+ti)), min(1, color[1]*s), min(1, color[2]*s*(1-ti))), .06, .75, .03*w)

# ================= MODELO Y EXPORTACION =================
class _Modelo(kit.Modelo):
    def __init__(s, *a): super().__init__(*a); s.h = {}; s.lejos = None; kit._ultimo = s
    def hojas(s, n):
        if n not in s.h: s.h[n] = Hojas(s.lv)
        return s.h[n]
kit.Modelo = _Modelo
kit.RUTA = lambda n: os.path.join(CARPETA(n.rsplit('_', 1)[0]), n+('.png' if n in ('Hojas_Color', 'Lejanos_Color') else '.jpg'))
def monta(nombre, fn, lv):
    ob = kit.montar(nombre, fn, lv); g = kit._ultimo; q = f'_LOD{lv}' if lv else ''
    if lv in (1, 2) and g.h and not g.p:                            # matas: con menos tarjetas y mas grandes, se ajusta el conjunto a lo que mide de cerca
        a = _Modelo(nombre, 0); fn(a); C = lambda m: np.array([v[:] for H in m.h.values() for v in H.v]); A, B = C(a), C(g); a0, a1, b0, b1 = A.min(0), A.max(0), B.min(0), B.max(0); e = (a1-a0)/np.maximum(b1-b0, 1e-6)
        for H in g.h.values(): H.v = [V((np.array(v[:])-b0)*e+a0) for v in H.v]
    for n, H in g.h.items():
        if H.v: o = objeto_hojas(H, n+q, getattr(H, 'mat', 'M_Hojas')); o.parent = ob[0]; ob.append(o)
    return ob
def lejano(g, celda, ancho, alto, x0=0., planos=2, z0=0.):
    """ultimo nivel: planos cruzados con la foto del modelo de cerca (atlas Lejanos)"""
    m = json.load(open(os.path.join(BASE, 'texturas', 'Lejanos.json'))); x, y, w, h, an, al = m[celda]; H = g.hojas('Lejos'); H.mat = 'M_Lejanos'; uvs = [((x+a*w)/4096, 1-(y+(1-b)*h)/4096) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    for k in range(planos): a = pi*k/planos; d = V((cos(a), sin(a), 0)); p = [d*-an/2, d*an/2, d*an/2+Z*al, d*-an/2+Z*al]; H.v += p; n = [V((p_.x, p_.y, .0)).normalized()*.22+Z for p_ in p]; H.n += [q.normalized() for q in n]; H.uv += uvs; H.c.append((1, 1, 1))
def exporta(ob, r):
    bpy.context.view_layer.update(); bpy.ops.export_scene.gltf(filepath=r, export_format='GLB', export_yup=True, export_apply=False, export_image_format='AUTO', export_animations=any(o.animation_data for o in ob), export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False); kit._enlazar(r); kit.compacta(r)
def generar(grupo, modelos, solo=None):
    os.makedirs(NDATOS, exist_ok=True); D = os.path.join(SALIDA, grupo); P = os.path.join(BASE, 'texturas', 'Lejanos.json')
    for n, (fn, ficha) in modelos.items():
        if solo and not any(n == s or (s.endswith('*') and n.startswith(s[:-1])) for s in solo): continue
        T = []; niv = ficha.get('niveles', 3)
        for lv in range(niv):
            r = f'{D}/{n}_LOD{lv}.glb'
            if lv == 3 and (not os.path.exists(P) or n not in json.load(open(P))): continue      # sin foto todavia: ver lejanos.py
            bpy.ops.wm.read_factory_settings(use_empty=True); f = fn if lv < 3 else (lambda g: lejano(g, n, 0, 0)); ob = monta(n, f, lv)
            if lv == 0 and n != 'Carambanos': ficha = {**ficha, 'altura_m': round(max((o.matrix_world @ v.co).z for o in ob if o.type == 'MESH' for v in o.data.vertices), 2)}      # la medida de verdad
            exporta(ob, r); T.append(tris(ob))
        q = {'id': n.lower(), **ficha, 'modelo': f'{PREFIJO}/{grupo}/{n}'}; open(f'{NDATOS}/{n.lower()}.json', 'w').write(json.dumps(q, ensure_ascii=False, indent=2)+'\n'); print('#', n, T, [round(os.path.getsize(f'{D}/{n}_LOD{k}.glb')/1e3) for k in range(len(T))], 'kB', flush=True)
def lanzar(grupo, modelos):
    a = sys.argv[1:]
    if a: return generar(grupo, modelos, a)
    import subprocess; ns = list(modelos); k = min(4, len(ns)); ps = [subprocess.Popen([sys.executable, sys.argv[0], *ns[i::k]]) for i in range(k)]; sys.exit(any([p.wait() for p in ps]))
