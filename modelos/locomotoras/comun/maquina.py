"""Molde de locomotoras: caja con chapa recortada de verdad, frentes con aristas, techo, montaje, exportacion, comprobacion y vistas.
Cada maquina aporta su hoja de texturas (hoja.py), su seccion, sus frentes y sus piezas (piezas.py, bogies.py, pantografos.py). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril, izquierda del tren = +X.
Las distancias d se toman desde el plano de topes delantero: Y = d - E1."""
import bpy, os, sys, math, time, json, numpy as np
from types import SimpleNamespace as NS
from shapely.geometry import Polygon, box as rect_, MultiPolygon
from shapely.ops import unary_union
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(AQUI+'/../../..'); sys.path[:0] = [AQUI, RAIZ+'/modelos/unidades/comun']
import unidad as u; from atlas import rgb, mix, texto, ruido
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix(); ROT = Matrix.Rotation(pi, 4, 'Z'); tex = None; suave = lambda q: (lambda k: k*k*(3-2*k))(max(0., min(1., q)))
def preparar(hoja):
    """las piezas prestadas de otros trenes toman la textura del modulo 'texturas': aqui es la hoja de la maquina"""
    global tex, P3, Casco, lamina, marco, rr, MAT, panel, pista, r269, r440, objeto, oclusion
    u.preparar(hoja); tex = hoja; P3, Casco, lamina, marco, rr, MAT, panel, pista, r269, r440, objeto, oclusion = (getattr(u, k) for k in 'P3 Casco lamina marco rr MAT panel pista r269 r440 objeto oclusion'.split())
    for m in ('piezas', 'bogies', 'pantografos', 'vapor'):
        if m in sys.modules: sys.modules[m].preparar(sys.modules[__name__])
def arco(p, r, n=4):
    """redondea los vertices de una linea abierta [(a, b), ...]; r: un radio, o uno por vertice"""
    r = [r]*len(p) if isinstance(r, (int, float)) else r; q = [tuple(p[0])]
    for i in range(1, len(p)-1):
        c = np.array(p[i], float); a, b = np.array(p[i-1])-c, np.array(p[i+1])-c; la, lb = np.linalg.norm(a), np.linalg.norm(b)
        if r[i] <= 0: q.append(tuple(map(float, c))); continue
        g = min(r[i]/max(math.tan(math.acos(max(-1, min(1, a@b/(la*lb))))/2), .02), .49*la, .49*lb); A, B = c+a/la*g, c+b/lb*g; q += [tuple(map(float, (1-k)**2*A+2*k*(1-k)*c+k*k*B)) for k in np.linspace(0, 1, n+1)]
    return q+[tuple(p[-1])]
def aclara(K, lv):
    """perfil con menos puntos en los niveles lejanos: quita los que menos cambian la forma, con tolerancia de 4 y 12 mm"""
    from shapely.geometry import LineString
    return K if lv == 0 else [tuple(p) for p in LineString(K).simplify((0, .005, .018)[lv]).coords]

# ================= FRENTES =================
class Frente:
    """frente visto de cara: d = fondo(x, z), con las esquinas redondeadas hasta el costado, que empieza en d = D.
    radio: (costado, techo), cada uno (cuanto se mete hacia el eje, cuanto hacia atras), o una funcion(x, z) que da los dos valores a lo largo del contorno. guia: lineas [(x, z), ...] que la malla sigue sin que haya arista, para las zonas muy tendidas. aristas: lineas [(x, z), ...] donde la chapa quiebra. regiones: {nombre: [(x, z), ...]} con x >= 0, o ('l', d, z) si el vertice cae en el costado. quilla: hay arista en el eje.
    pintura(X, D, Z, hoja) -> color, rugosidad, relieve o None. relieve: [(puntos, cerrado, grosor en px)], juntas dibujadas"""
    def __init__(s, K, D, fondo, radio=((.22, .22), (.12, .12)), regiones=None, aristas=(), pintura=None, relieve=(), zc=None, paso=.10, quilla=False, mezcla=.07, sigue=.7, guia=()):
        s.zb = K[0][1]; zc = zc or (K[0][1]+K[-1][1])/2; K = [(K[0][0], K[0][1]-sigue)]+list(K)          # por abajo sigue recto y luego se corta en zb
        s.D, s.fondo, s.pintura, s.relieve, s.paso, s.quilla, s.ar, s.guia = D, fondo, pintura, relieve, paso, quilla, aristas, guia; q = np.array(([(0, K[0][1])] if K[0][0] > 0 else [])+list(K)+([(0, K[-1][1])] if K[-1][0] > 0 else []), float); s.zc = zc; P = []; N = []
        for a, b in zip(q, q[1:]):
            n = max(2, int(np.linalg.norm(b-a)/.012)); t = (b-a)/np.linalg.norm(b-a); P += [a+(b-a)*k/n for k in range(n)]; N += [(t[1], -t[0])]*n
        P = np.array(P+[q[-1]]); N = np.array(N+[N[-1]]); c = P-[0, s.zc]; s.ang = np.unwrap(np.arctan2(c[:, 0], -c[:, 1])); s.lon = np.linalg.norm(c, axis=1); s.esq = [float(np.unwrap([0, math.atan2(x, -(z-s.zc))])[1]) for x, z in q]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        R = np.array([[.012]*2 if n[1] < -.55 else list(radio(*p)) if callable(radio) else [a*n[0]**2+b*n[1]**2 for a, b in zip(*radio)] for n, p in zip(N, P)], float); w = np.exp(-.5*((l[:, None]-l[None])/mezcla)**2); s.R0 = (w@R)/w.sum(1, keepdims=True); f = fondo(P[:, 0], P[:, 1])*np.ones(len(P)); s.a0 = D-f-s.R0[:, 1]; assert s.a0.min() > -.02, f'el frente se pasa del costado: {s.a0.min():.3f} en {P[s.a0.argmin()]}'
        s.a0 = np.maximum(s.a0, .004); s.La = s.R0.sum(1)*.785; s.T0 = s.lon+s.a0+s.La-s.R0[:, 0]; B = np.c_[s.T0*np.sin(s.ang), s.zc-s.T0*np.cos(s.ang)]; s.A = B[:, 0].max(); s.b0, s.b1 = B[:, 1].min(), B[:, 1].max(); s._con = q; x = K[0][0]; e = float(fondo(np.array(x), np.array(s.zb)))+(radio(x, s.zb) if callable(radio) else radio[0])[1]; s.corte = s.plano([(v, s.zb) for v in np.linspace(0, x-1e-4, 25)]+[('l', d, s.zb) for d in np.linspace(e, D, 4)]); s.b0 = s.corte[:, 1].min()-.02; s.LU, s.LV = 2*s.A, s.b1-s.b0; s.R = {k: s.plano(v) for k, v in (regiones or {}).items()}
    def _tab(s, an): return [np.interp(an, s.ang, v) for v in (s.lon, s.a0, s.La, s.R0[:, 0], s.R0[:, 1], s.T0)]
    def X(s, p):
        """puntos (x, d, z) de unos puntos del frente desplegado"""
        p = np.asarray(p, float); X, Z = p[..., 0], p[..., 1]-s.zc; r = np.hypot(X, Z); L, a, La, Re, Rd, T = s._tab(np.arctan2(X, -Z)); l = np.maximum(T-r, 0); t = np.clip((l-a)/La, 0, 1)*pi/2; e = np.where(l <= a, 0, np.where(l < a+La, Re*(1-np.cos(t)), Re+l-a-La)); f = np.where(r > 1e-9, np.maximum(L-e, 0)/np.maximum(r, 1e-9), 0); x, z = np.where(X < 1e-7, 0, X*f), Z*f+s.zc; d = np.where(l <= a, s.D-l, s.fondo(x, z)+Rd*(1-np.sin(t))); return np.stack([x, d, z], -1)
    def _nor(s, p):
        p = np.asarray(p, float); h = .003; X, Z = p[..., 0], p[..., 1]-s.zc; r = np.hypot(X, Z); k = np.minimum(1, (np.interp(np.arctan2(X, -Z), s.ang, s.T0)-1.6*h)/np.maximum(r, 1e-9)); q = np.stack([X*k, Z*k+s.zc], -1); a = np.stack([np.maximum(q[..., 0]-h, 0), q[..., 1]], -1); n = np.cross(s.X(q+[0, h])-s.X(q-[0, h]), s.X(q+[h, 0])-s.X(a)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); n *= np.where(n[..., 1:2]-.02*n[..., 0:1] > 0, -1, 1)
        if not s.quilla: n = np.where((X < 1e-6)[..., None], n*[0, 1, 1], n)
        return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
    def plano(s, pts):
        """de puntos vistos de cara al frente desplegado"""
        r = []
        for v in pts:
            if v[0] == 'l': _, d, z = v; x = float(np.interp(z, s._con[1:-1, 1], s._con[1:-1, 0])); l = s.D-d
            else: x, z = v; l = None
            X, Z = abs(x), z-s.zc; ro = math.hypot(X, Z); L, a, La, Re, Rd, T = (float(q) for q in s._tab(math.atan2(X, -Z)))
            if l is None: e = max(L-ro, 0); l = e-Re+a+La if e >= Re else a+La*math.acos(1-e/Re)/(pi/2)
            k = (T-l)/max(ro, 1e-9); r.append((X*k*(1 if x >= 0 else -1), Z*k+s.zc))
        return np.array(r)
    def param(s, pts, cerrado=False):
        l = pts[0][0] == 'l'; q = np.array([v[1:] if l else v for v in list(pts)+([pts[0]] if cerrado else [])], float); q = np.vstack([q[i]+(q[i+1]-q[i])*k/8 for i in range(len(q)-1) for k in range(8)]+[q[-1:]]); p = s.plano([('l', *v) for v in q] if l else q); return np.c_[.5+p[:, 0]/s.LU, 1-(p[:, 1]-s.b0)/s.LV]
    def uv(s, p, lado): p = np.asarray(p); return np.c_[.5+lado*p[:, 0]/s.LU, 1-(p[:, 1]-s.b0)/s.LV]
    def campo(s, w, h): a, b = np.meshgrid(((np.arange(w)+.5)/w*2-1)*s.A, s.b1-(np.arange(h)+.5)/h*s.LV); q = s.X(np.stack([np.abs(a), b], -1)); return (q[..., 0]*np.sign(a)).astype(np.float32), q[..., 1].astype(np.float32), q[..., 2].astype(np.float32)
    def en(s, x, z, k=0.):
        """punto de la chapa, separado k hacia fuera"""
        p = s.plano([(x, z)])*[1 if x >= 0 else -1, 1]; q, n = s.X(p)[0], s._nor(p)[0]; m = 1 if x >= 0 else -1; return V((m*(q[0]+n[0]*k), q[1]+n[1]*k, q[2]+n[2]*k))
    def ed(s, lado, d, z, k=0.):
        """punto del costado del frente, a la distancia d de su origen"""
        p = s.plano([('l', d, z)]); q, n = s.X(p)[0], s._nor(p)[0]; return V((lado*(q[0]+n[0]*k), q[1]+n[1]*k, q[2]+n[2]*k))
    def nor(s, x, z): n = s._nor(s.plano([(abs(x), z)]))[0]; return V((n[0]*(1 if x >= 0 else -1), n[1], n[2]))
    def _trozos(s, q, h, cerrado):
        q = np.vstack([q, q[:1]]) if cerrado else q; r = []
        for a, b in zip(q, q[1:]): k = max(1, int(round(np.linalg.norm(b-a)/h))); r += [a+(b-a)*i/k for i in range(k)]
        return np.array(r if cerrado else r+[q[-1]])
    def lazo(s, k, lv): return s._trozos(s.R[k], (.8, 1.6, 4)[lv]*s.paso, True)
    def malla(s, lv):
        """medio frente: puntos del desplegado, triangulos y region de cada uno"""
        h = s.paso*(1, 2.2, 5)[lv]; m = max(8, int((s.LV+s.A)*1.25/h)); an = np.unique(np.round(np.r_[np.linspace(s.ang[0], s.ang[-1], m), s.esq], 6)); an = an[np.r_[True, np.diff(an) > .004]]; L, a, La, Re, Rd, T = s._tab(an); pol = lambda r: np.c_[r*np.sin(an), s.zc-r*np.cos(an)]; pts = []; ed = []
        def linea(q, cerrado=False): b = len(pts); pts.extend(map(tuple, q)); n = len(q); ed.extend((b+i, b+(i+1) % n) for i in range(n if cerrado else n-1))
        borde = pol(T); borde[[0, -1], 0] = 0; linea(borde); n = (5, 2, 1)[lv]; sueltos = [pol(T-a)]+[pol(T-a-La*k/n) for k in range(1, n+1)]+([pol(T-a*.5)] if s.a0.max() > .5 and lv == 0 else [])
        gx, gz = np.meshgrid(np.arange(0, s.A+h, h), np.arange(s.b0+.02, s.b1, h)); g = np.c_[gx.ravel(), gz.ravel()]; r = np.hypot(g[:, 0], g[:, 1]-s.zc); La_ = np.interp(np.arctan2(g[:, 0], -(g[:, 1]-s.zc)), s.ang, s.T0-s.a0-s.La); sueltos.append(g[r < La_-h*.35]); todo = np.vstack(sueltos); fijos = [s._trozos(q, h*.8, True) for q in s.R.values()]+[s._trozos(s.plano(q), h*.9, False) for q in [*s.ar, *(s.guia if lv < 2 else ())]]+[s.corte]
        if fijos: f = np.vstack(fijos); dd = np.min(np.linalg.norm(todo[:, None]-f[None], axis=2), axis=1); todo = todo[dd > h*.33]
        todo = todo[(np.hypot(todo[:, 0], todo[:, 1]-s.zc) < np.interp(np.arctan2(todo[:, 0], -(todo[:, 1]-s.zc)), s.ang, s.T0)-1e-4)]; todo[np.abs(todo[:, 0]) < 1e-5, 0] = 0; pts.extend(map(tuple, todo)); nr = len(s.R); [linea(q, i < nr) for i, q in enumerate(fijos)]
        v, _, t, *_ = delaunay_2d_cdt([V(p) for p in pts], ed, [], 0, 1e-5); p = np.array([tuple(q) for q in v]); t = np.array([f for f in t if len(f) == 3]); p[np.abs(p[:, 0]) < 1e-5, 0] = 0; c = p[t].mean(1); ok = np.hypot(c[:, 0], c[:, 1]-s.zc) < np.interp(np.arctan2(c[:, 0], -(c[:, 1]-s.zc)), s.ang, s.T0)+1e-4; A = p[t]; g1, g2 = A[:, 1]-A[:, 0], A[:, 2]-A[:, 0]; ar = np.abs(g1[:, 0]*g2[:, 1]-g1[:, 1]*g2[:, 0]); t = t[ok & (ar > 1e-7)]; c = p[t].mean(1); t = t[s.X(c)[:, 2] > s.zb+1e-5]; c = p[t].mean(1); r = np.full(len(t), None, object)
        for k, q in s.R.items(): r[u.dentro(c, q)] = k
        return p, t, r
    def normales(s, p, t):
        """una normal por esquina de triangulo: en las aristas, la de su lado"""
        n = s._nor(p)[t]; viva = np.zeros(len(p), bool)
        for q in s.ar: q = s.plano(q); [viva.__ior__(np.abs(np.linalg.norm(p-(a+np.clip(((p-a)@(b-a))/max((b-a)@(b-a), 1e-12), 0, 1)[:, None]*(b-a)), axis=1)) < 2e-3) for a, b in zip(q, q[1:])]
        if s.quilla: viva |= p[:, 0] < 1e-6
        c = p[t].mean(1)
        for j in range(3): k = viva[t[:, j]]; a = p[t[k, j]]; w = c[k]-a; n[k, j] = s._nor(a+w/np.linalg.norm(w, axis=1, keepdims=True)*np.minimum(.45*np.linalg.norm(w, axis=1, keepdims=True), .02))
        return n
class Nariz:
    """morro largo hecho con lineas que van de la punta a la seccion completa (ver unidad.Morro), con las mismas funciones que un Frente. regiones con vertices ('z', d, z), ('x', d, x) o ('v', d, v)"""
    def __init__(s, D, lineas, regiones=None, pintura=None, relieve=(), paso=.10):
        s.M = u.Morro(D, lineas, regiones); s.D, s.pintura, s.relieve, s.paso, s.R = D, pintura, relieve, paso, s.M.R; s.LU, s.LV = D*1.15, 2*s.M.LV
    def X(s, p): p = np.asarray(p, float); return s.M(p[..., 0], p[..., 1])
    def param(s, pts, cerrado=False): p = s.M.param(pts) if isinstance(pts[0][0], str) else np.array(pts); return np.c_[p[:, 0], p[:, 1]*.5]
    def uv(s, p, lado): p = np.asarray(p); return np.c_[p[:, 0], .5+(p[:, 1]-1)*.5*lado]
    def campo(s, w, h): a, b = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h*2-1); q = s.M(a, 1-np.abs(b)); return (q[..., 0]*np.where(b < 0, 1, -1)).astype(np.float32), q[..., 1].astype(np.float32), q[..., 2].astype(np.float32)
    def lazo(s, k, lv): return s.M.densa(s.R[k], s.paso*(.7, 1.5, 4)[lv])
    def malla(s, lv): return s.M.triangulos(s.paso*(1, 2.2, 5)[lv])
    def normales(s, p, t): return s.M.normal(p[:, 0], p[:, 1])[t]
    _nor = lambda s, p: s.M.normal(np.asarray(p)[..., 0], np.asarray(p)[..., 1])
    def busca(s, x, z):
        if not hasattr(s, '_t'): a, b = np.meshgrid(np.linspace(0, 1, 260), np.linspace(0, 1, 700), indexing='ij'); s._t = np.c_[a.ravel(), b.ravel()]; s._q = s.M(a, b).reshape(-1, 3)
        k = (s._q[:, 0]-abs(x))**2+(s._q[:, 2]-z)**2; i = np.where(k < k.min()+3e-5)[0]; return s._t[i[np.argmin(s._q[i, 1])]]
    def en(s, x, z, k=0.): p = s.busca(x, z); q, n = s.X(p), s._nor(p[None])[0]; m = 1 if x >= 0 else -1; return V((x+m*n[0]*k, q[1]+n[1]*k, z+n[2]*k))
    def nor(s, x, z): n = s._nor(s.busca(x, z)[None])[0]; return V((n[0]*(1 if x >= 0 else -1), n[1], n[2]))
def pon_frente(o, F, vidrios, zona='morro', d0=0., zforro=None):
    """dibuja un frente en el extremo que marque o.C.M. d0: distancia de los topes al origen del frente. vidrios: {region: NS o dict(col, marco, ancho, hondo, alto)}; col None deja ver el interior; 'nada' deja el hueco"""
    C, G, P = o.C, o.G, o.P; lv = P.lv; p, t, r = F.malla(lv); X = F.X(p); N = F.normales(p, t); y0 = d0-o.E1
    if hasattr(F, 'corte'): q = F.X(F.corte)+[0, y0, 0]; lamina(P, [V(a) for a in q]+[V((-a[0], a[1], a[2])) for a in q[:0:-1]], 'faldon', (0, 0, -1))          # cierre por abajo
    for s in (1, -1):
        S = X*[s, 1, 1]+[0, y0, 0]; UV = [tex.uv_zona(zona, *q) for q in F.uv(p, s)]
        for f, k, n in zip(t, r, N*[s, 1, 1]):
            v = vidrios.get(k) if k else None; q = [V(S[i]) for i in f]; m = [V(a) for a in n]; w = sum(m, V())
            if v == 'nada': continue
            if v is None: C.cara(q, m, [UV[i] for i in f])
            else: hz = -v.get('hondo', .004); col = v.get('col'); lamina(G if lv < 2 and not col else P, [a+b*(hz if lv < 2 else .004) for a, b in zip(q, m)], '$cristal' if lv < 2 and not col else col or 'vidrio', w)
            if lv < 2 and v is None and zforro and X[f][:, 2].min() > zforro: lamina(P, [a-b*.05 for a, b in zip(q, m)], 'forro', -w)
        if lv < 2:
            for k, v in vidrios.items():
                if v == 'nada' or k not in F.R: continue
                b = F.lazo(k, lv); a = F.X(b); e = F._nor(b); ctr = a.mean(0); m = len(b); w_ = v.get('ancho', .022); al = v.get('alto', .006); hz = v.get('hondo', .004); rg = [[], [], [], []]; ej = np.abs(a[:, 0]) < 1e-5
                for i in range(m):
                    tg = a[(i+1) % m]-a[i-1]; w = np.cross(tg, e[i]); w /= max(np.linalg.norm(w), 1e-9); w *= 1 if w@(a[i]-ctr) > 0 else -1; w = w*[0, 1, 1]/max(np.linalg.norm(w*[0, 1, 1]), 1e-9) if ej[i] and v.get('junta', True) else w
                    for L, q, z in zip(rg, (-.006, -.006, w_, w_), (-hz-.012, al, al, -.004)): L.append(V((a[i]+w*q+e[i]*z)*[s, 1, 1]+[0, y0, 0]))
                idx = [i for i in range(m) if not (ej[i] and ej[(i+1) % m])]; fs = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(3) for i in idx]; P.add([z for L in rg for z in L], fs+[(3*m+i, 3*m+(i+1) % m, (i+1) % m, i) for i in idx], v.get('marco', 'goma'))

# ================= CAJA =================
def tejas(g, n=None):
    """triangulos de una figura de shapely"""
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.area < 1e-6: continue
        L = [list(q.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in q.interiors]; pts = [p for l in L for p in l]
        if len(L) == 1 and len(L[0]) == 4 and abs(q.convex_hull.area-q.area) < 1e-9: yield [pts[i] for i in range(4)]; continue
        for t in tessellate_polygon([[V((*p, 0)) for p in l] for l in L]): yield [pts[i] for i in t]
def seccion(K):
    """tramos del perfil con la normal de cada punta: suave entre tramos casi alineados, viva en las esquinas"""
    T = [((b[1]-a[1]), -(b[0]-a[0]), math.dist(a, b)) for a, b in zip(K, K[1:])]; T = [(a/l, b/l, l) for a, b, l in T]; r = []
    for i, (a, b, l) in enumerate(T):
        n = []
        for j in (i-1, i+1):
            if 0 <= j < len(T) and a*T[j][0]+b*T[j][1] > .72: q = np.array((a*l+T[j][0]*T[j][2], b*l+T[j][1]*T[j][2])); n.append(tuple(q/np.linalg.norm(q)))
            else: n.append((0., 1.) if j == len(T) and b > .9 else (a, b))
        r.append((K[i], K[i+1], *n))
    return r
class Cuerpo:
    """caja entre d0 y d1. K: medio perfil [(x, z)] de abajo al eje. zt: desde aqui se pinta con la textura del techo. borde: linea del canto de abajo [(d, z), ...] de d0 a d1, si no es recta. huecos: (izquierda, derecha), listas de Hueco. quiebros: distancias donde se parte la chapa (cambios de anchura)"""
    def __init__(s, K, d0, d1, zt, borde=None, huecos=((), ()), quiebros=(), forros=(), fondo='faldon', tapas=(False, False), techo=True, lados=(1, -1)): s.__dict__.update(K=K, d0=d0, d1=d1, zt=zt, borde=borde, huecos=huecos, quiebros=quiebros, forros=forros, fondo=fondo, tapas=tapas, techo=techo, lados=lados); s._z = [q[1] for q in K]; s._x = [q[0] for q in K]
    def x(s, z): return float(np.interp(z, s._z, s._x))
class Hueco:
    """hueco en un costado. poly: [(d, z), ...]. clase: 'luna' (se ve el interior), 'ciega' (cristal oscuro) o 'nicho' (rehundido 'hondo' metros, con fondo de color col)"""
    def __init__(s, poly, clase='luna', marco='goma', ancho=.022, alto=.006, hondo=.004, col='negro', borde=None): s.__dict__.update(poly=poly, clase=clase, marco=marco, ancho=ancho, alto=alto, hondo=hondo, col=col, borde=borde)
def rejas(lv): return (4, 2, 1)[lv]
def ventana(d0, d1, z0, z1, r=.06, **k): return lambda lv: Hueco(rr((d0, z0), (d1, z1), r if lv < 2 else 0, rejas(lv)), **k)
def costado(o, c, s):
    """un costado de la caja"""
    C, G, P = o.C, o.G, o.P; lv = P.lv; i = 0 if s > 0 else 1; K = aclara(c.K, lv); H = [h(lv) if callable(h) else h for h in c.huecos[i]]; X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(c.x(z)+k), o.Y(d), z)); it = next(j for j, q in enumerate(K) if q[1] > c.zt-1e-6); b = c.borde or [(c.d0, K[0][1]), (c.d1, K[0][1])]; reg = Polygon(list(b)+[(c.d1, K[-1][1]+1), (c.d0, K[-1][1]+1)]).buffer(0)
    hue = [Polygon(h.poly) for h in H] if lv < 2 else []; reg = reg.difference(unary_union(hue)) if hue else reg; cx = [c.d0, *sorted(q for q in c.quiebros if c.d0 < q < c.d1), c.d1]; T = seccion(K); des = [0]
    for a, b_ in zip(K[::-1], K[-2::-1]): des.append(des[-1]+math.dist(a, b_))
    des = des[::-1]
    for j, ((x0, z0), (x1, z1), n0, n1) in enumerate(T):
        alto = j >= it
        if alto and not c.techo: continue
        for d0, d1 in zip(cx, cx[1:]):
            if z1-z0 < 1e-4 or alto: q = [(d0, x0, z0, n0, des[j]), (d1, x0, z0, n0, des[j]), (d1, x1, z1, n1, des[j+1]), (d0, x1, z1, n1, des[j+1])]; C.cara([(s*x, o.Y(d), z) for d, x, z, *_ in q], [V((s*n[0], 0, n[1])) for *_, n, _ in q], [tex.uv_techo(d, t) if alto else tex.uv_lado(d, z, i) for d, x, z, _, t in q]); continue
            for f in tejas(reg.intersection(rect_(d0, z0, d1, z1))):
                w = [(z-z0)/(z1-z0) for _, z in f]; C.cara([(s*(x0+(x1-x0)*k), o.Y(d), z) for (d, z), k in zip(f, w)], [V((s*(n0[0]*(1-k)+n1[0]*k), 0, n0[1]*(1-k)+n1[1]*k)) for k in w], [tex.uv_lado(d, z, i) for d, z in f])
            if lv < 2:                                                  # forro por dentro de las cabinas, con los mismos huecos
                for a, b_, za, zb in c.forros:
                    for f in tejas(reg.intersection(rect_(max(d0, a), max(z0, za), min(d1, b_), min(z1, zb))) if min(d1, b_) > max(d0, a) and min(z1, zb) > max(z0, za) else Polygon()): lamina(P, [S(d, z, -.05) for d, z in f], 'forro', (-s, 0, 0))
    for h in H:
        if lv == 2: lamina(P, [S(d, z, .007) for d, z in h.poly], h.col if h.clase == 'nicho' else 'vidrio', X); continue
        if h.marco: marco(P, h.poly, S, -.006, h.ancho, -h.hondo-.012, h.alto, h.marco)
        if h.clase == 'nicho':
            q = h.poly+h.poly[:1]; [lamina(P, [S(*a), S(*b_), S(*b_, -h.hondo), S(*a, -h.hondo)], h.borde or h.col, V((0, -(b_[1]-a[1]), b_[0]-a[0]))*(1 if Polygon(h.poly).exterior.is_ccw else -1)) for a, b_ in zip(q, q[1:])]; lamina(P, [S(d, z, -h.hondo) for d, z in h.poly], h.col, X)
        else: lamina(G if h.clase == 'luna' else P, [S(d, z, -h.hondo) for d, z in h.poly], '$cristal' if h.clase == 'luna' else 'vidrio', X)
def cuerpo(o, c):
    """caja completa: los dos costados, el techo, el fondo y, si se piden, las tapas de los extremos"""
    [costado(o, c, s) for s in c.lados]; P = o.P; b = c.borde or [(c.d0, c.K[0][1]), (c.d1, c.K[0][1])]
    if c.fondo:
        for (d0, z0), (d1, z1) in zip(b, b[1:]):
            if abs(d1-d0) < 1e-4: lamina(P, [(-c.x(z0), o.Y(d0), z0), (c.x(z0), o.Y(d0), z0), (c.x(z1), o.Y(d0), z1), (-c.x(z1), o.Y(d0), z1)], c.fondo, (0, 1 if z1 > z0 else -1, 0)); continue
            lamina(P, [(-c.x(z0), o.Y(d0), z0), (c.x(z0), o.Y(d0), z0), (c.x(z1), o.Y(d1), z1), (-c.x(z1), o.Y(d1), z1)], c.fondo, (0, 0, -1))
    K = aclara(c.K, P.lv)
    for k, (d, e) in enumerate(((c.d0, -1), (c.d1, 1))):
        if c.tapas[k]: lamina(P, [(x, o.Y(d), z) for x, z in K]+[(-x, o.Y(d), z) for x, z in K[::-1] if x > 0], c.tapas[k], (0, e, 0))
def cabina(o, d0, d1, zs, F=None, w=None, zc=None, col='interior', mesa=None, asientos=(.75, -.75), dt=0., kt=.9):
    """lo que se ve de la cabina por los cristales: piso, pared de atras, pupitre y asientos. d0: donde empieza el pupitre; d1: pared de atras; w: semiancho; dt, kt: lo que se retrasa y se estrecha el techo, para que no asome por las esquinas"""
    P, Y = o.P, o.Y
    if P.lv > 1: return
    d1_ = P.lv == 0; w = w or o.W-.06; zc = zc or zs+2.05; lamina(P, [(-w, Y(d0-.25), zs), (w, Y(d0-.25), zs), (w, Y(d1), zs), (-w, Y(d1), zs)], 'suelo', (0, 0, 1)); lamina(P, [(-w, Y(d1), zs), (w, Y(d1), zs), (w*.98, Y(d1), zc), (-w*.98, Y(d1), zc)], col, (0, -1, 0)); lamina(P, [(-w*kt, Y(d0+dt), zc), (w*kt, Y(d0+dt), zc), (w*kt, Y(d1), zc), (-w*kt, Y(d1), zc)], 'forro', (0, 0, -1)); m = mesa or 'mesa'; a = w-.14
    P.box((-a, Y(d0), zs), (a, Y(d0+.42), zs+.78), m, .03); P.prism([(Y(d0-.04), zs+.78), (Y(d0+.50), zs+.76), (Y(d0+.50), zs+.82), (Y(d0+.12), zs+.96), (Y(d0-.04), zs+.96)], 'x', -a, a, m)
    if d1_:
        for x in asientos: [P.lathe((x+k, Y(d0+.31), zs+.888), (0, .35, 1), [(.055, 0), (.055, .012), (.045, .014), (0, .006)], 12, 'negro') for k in (-.26, -.12, .02, .16)]; P.cyl((x+.32, Y(d0+.40), zs+.84), (x+.32, Y(d0+.44), zs+.98), .016, 8, 'acero'); P.lathe((x-.02, Y(d0+.52), zs+.86), (0, .6, 1), [(.15, 0), (.165, .012), (.15, .024), (.135, .012), (.15, 0)], 18, 'negro', False)
    for x in asientos: P.box((x-.24, Y(d0+.92), zs+.42), (x+.24, Y(d0+1.36), zs+.54), 'asiento', .04); P.box((x-.23, Y(d0+1.30), zs+.52), (x+.23, Y(d0+1.42), zs+1.08), 'asiento', .04); P.cyl((x, Y(d0+1.12), zs), (x, Y(d0+1.12), zs+.42), .05, 8, 'negro')

# ================= MAQUINA =================
class Maquina:
    """L: longitud entre topes. bogies: [NS(fn, y, ejes, r, giro, [eje])]: pieza, posicion del pivote, posiciones de los ejes respecto al pivote y radio de las ruedas; los que comparten fn comparten malla. pantos: [NS(tipo, d, z, giro, alzado)]. dibuja(o): la caja y sus detalles. afila(d): por cuanto se multiplica el ancho a cada distancia; las piezas dibujadas dentro de 'with o.recto()' no lo notan, y con recto(True), la chapa tampoco. mas(U, o, root, pieza, vacio, copia): piezas con nombre propio. doble: la locomotora son dos secciones iguales, esta y otra girada, unidas por el extremo 2; aqui solo cuenta para las vistas. detras: [(nombre, y)], modelos que van enganchados a este, como el tender, para sacarlos en las vistas"""
    def __init__(s, nombre, carpeta, sal, hoja, L, W, alto, bogies, dibuja, **k): s.__dict__.update(dict(nombre=nombre, carpeta=carpeta, sal=sal, hoja=hoja, L=L, W=W, alto=alto, bogies=bogies, dibuja=dibuja, pantos=[], afila=None, ze=1.04, E1=L/2, E2=L/2, mas=None, maximo=(120000, 40000, 9000), animas=set(), ancho_total=None, W_cornisa=None, doble=False, detras=())); s.__dict__.update(k)
class _Recto:
    def __init__(s, o, chapa): s.o, s.chapa = o, chapa
    def __enter__(s): s.a = (len(s.o.P.v), len(s.o.G.v), len(s.o.C.v))
    def __exit__(s, *e): [L.append((a, len(P.v))) for L, a, P in ((s.o._rp, s.a[0], s.o.P), (s.o._rg, s.a[1], s.o.G), *(((s.o._rc, s.a[2], s.o.C),) if s.chapa else ()))]
def _estrecha(U, o):
    if not U.afila: return
    f = np.vectorize(U.afila); h = .01
    for B, L in ((o.P, o._rp), (o.G, o._rg), (o.C, o._rc)):
        if not B.v: continue
        A = np.array([tuple(p) for p in B.v]); d = A[:, 1]+U.E1; k = f(d); fijo = np.zeros(len(A), bool)
        for a, b in L: fijo[a:b] = True
        k[fijo] = 1
        if B is o.C: g = np.where(fijo, 0, (f(d+h)-f(d-h))/(2*h)); N = np.array([tuple(n) for n in B.n]); N = np.c_[N[:, 0]/k, N[:, 1]-N[:, 0]*A[:, 0]*g/k, N[:, 2]]; N /= np.linalg.norm(N, axis=1, keepdims=True); B.n = [V(n) for n in N]
        A[:, 0] *= k; B.v = [V(p) for p in A]
def contexto(U, lv): o = NS(U=U, P=P3(lv), G=P3(lv), C=Casco(), lv=lv, d1=lv == 0, d2=lv < 2, Y=lambda d: d-U.E1, E1=U.E1, L=U.L, W=U.W, _rp=[], _rg=[], _rc=[]); o.recto = lambda chapa=False: _Recto(o, chapa); return o
def extremos(o, fn, cuales=(0, 1)):
    """dibuja fn(o, i) en los extremos, el segundo girado media vuelta"""
    for i in cuales: o.P.M = o.G.M = o.C.M = ROT if i else I4; fn(o, i)
    o.P.M = o.G.M = o.C.M = I4
def malla_casco(C, nombre):
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(v) for v in C.v], [], C.f); q = me.uv_layers.new(name='UVMap'); q.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); ob = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(ob); return ob
def tono(obs):
    """chapas de muchos lados: un solo tono; rotulos: la sombra de la chapa que tienen detras, para que no se note su recuadro"""
    from mathutils.bvhtree import BVHTree; from mathutils.interpolate import poly_3d_calc; R = []; B = []
    for ob in obs:
        a = ob.data.color_attributes['AO'].data; uv = ob.data.uv_layers[0].data; W = ob.matrix_world; ps = []
        for p in ob.data.polygons:
            q = uv[p.loop_indices[0]].uv
            if tex.es_rotulo(q.x, q.y): R.append((ob, a, p)); continue
            if len(p.vertices) > 4 and p.area > .1: m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices); [setattr(a[i], 'color', (m, m, m, 1)) for i in p.loop_indices]
            ps.append(p)
        ps and B.append((BVHTree.FromPolygons([W@v.co for v in ob.data.vertices], [tuple(p.vertices) for p in ps]), ps, a, [W@v.co for v in ob.data.vertices]))
    for ob, a, p in R:
        W = ob.matrix_world; c = W@p.center; n = (W.to_3x3()@p.normal).normalized()
        for i in p.loop_indices:
            v = (W@ob.data.vertices[ob.data.loops[i].vertex_index].co).lerp(c, .12); best = (.03, 1.)
            for t, ps, a_, co in B:
                h, _, k, d = t.ray_cast(v-n*.0004, -n, .03)
                if h is not None and d < best[0]: q = ps[k]; best = (d, sum(w*a_[l].color[0] for w, l in zip(poly_3d_calc([co[x] for x in q.vertices], h), q.loop_indices)))
            g = best[1]; a[i].color = (g, g, g, 1)
def montar(U, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4, padre=None, loc=(0, 0, 0), giro=(0, 0, 0)): e = bpy.data.objects.new(n, None); e.empty_display_size = d; link(e); e.parent = padre; e.location = loc; e.rotation_euler = giro; return e
    def copia(n, q): e = bpy.data.objects.new(n, q.data); link(e); return e
    def pieza(n, fn, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio(U.nombre, 2); o = contexto(U, lv); U.dibuja(o); _estrecha(U, o); cj = malla_casco(o.C, 'Caja'); det = objeto(o.P, 'Detalles'); cr = objeto(o.G, 'Cristales') if o.G.f else None; ejes = []; hechos = {}; limpias = [det]; cascos = [cj]
    for q in [cj, det]+([cr] if cr else []): q.parent = root
    for i, y in ((1, -U.E1), (2, U.E2)): vacio(f'Enganche_{i}', .3, root, (0, y, U.ze))
    n = 0; T = NS(U=U, lv=lv, root=root, vacio=vacio, copia=copia, pieza=pieza, objeto=objeto, ejes=ejes, limpias=limpias, cascos=cascos, bogies=[], anima=[], omite=[cr] if cr else [])
    for i, b in enumerate(U.bogies, 1):
        g = -1 if b.giro else 1; k = (b.fn, b.r); q = copia(f'Bogie_{i}', hechos[k]) if k in hechos else pieza(f'Bogie_{i}', b.fn, Matrix.Translation((0, 0, -b.r))); hechos.setdefault(k, q); q.parent = root; q.location = (0, b.y, b.r); q.rotation_euler = (0, 0, pi if b.giro else 0); T.bogies.append(q); E = list(b.ejes); fe = getattr(b, 'eje', None) or eje_liso(b.r)
        for j in (range(len(E)) if g > 0 else range(len(E)-1, -1, -1)): n += 1; e = copia(f'Eje_{n}', hechos[fe]) if fe in hechos else pieza(f'Eje_{n}', fe); hechos.setdefault(fe, e); e.parent = q; e.location = (0, E[j], 0); ejes.append((e, g, 'Ruedas_avance'))
    pan = []
    for i, p in enumerate(U.pantos, 1): e = vacio(f'Pantografo_{i}', .4, root, (0, p.d-U.E1, p.z), (0, 0, pi if p.giro else 0)); pan.append((p, p.tipo.monta(i, e, T, hechos))); [setattr(a, 'rotation_euler', g) for a, g in zip(pan[-1][1], p.tipo.giros(angulo(p, HILO) if p.alzado else math.radians(p.tipo.plegado)))]
    if U.mas: U.mas(o, T)
    objs = [q for q in bpy.data.objects if q not in antes]; bpy.context.view_layer.update(); oclusion([q for q in objs if q not in T.omite], cr)
    for q in T.omite:
        if q is not cr and 'AO' not in q.data.color_attributes: a = q.data.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER'); a.data.foreach_set('color', np.ones(len(q.data.loops)*4, np.float32))
    tono(limpias); [c.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(c.data.loops)*4, np.float32)) for c in cascos]
    if lv == 0:
        sc.render.fps = 30
        for e, g, n_ in ejes: pista(e, n_, 'rotation_euler', [(f, (g*2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for i, (p, J) in enumerate(pan, 1):
            t = p.tipo; fr = [[] for _ in J]; cu = range(1, 122, 6); a0, a1 = math.radians(t.plegado), angulo(p, 5.75); [[L.append((f, g)) for L, g in zip(fr, t.giros(a0+(a1-a0)*suave((f-1)/120)))] for f in cu]; [pista(a, f'Pantografo_{i}_subir', 'rotation_euler', L) for a, L in zip(J, fr)]
        for q, n_, canal, L in T.anima: pista(q, n_, canal, L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for q in objs:
        col.objects.link(q); sc.collection.objects.unlink(q)
        if lv: q.name = f'{q.name.split(".")[0]}_LOD{lv}'
        if q.type == 'MESH': q.data.calc_loop_triangles(); tri[q.name] = len(q.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if v > 200}, flush=True); return col
HILO = 5.30                                                             # altura del hilo de contacto en el juego
def angulo(p, z):
    """angulo del brazo de abajo con el que los frotadores llegan a la altura z"""
    a, b = math.radians(p.tipo.plegado), math.radians(70)
    for _ in range(40): c = (a+b)/2; a, b = (c, b) if p.z+p.tipo.alto(c)+.146 < z else (a, c)
    return a
_lisos = {}
def eje_liso(r):
    def f(P): r440.RR.update(M=r); r440.eje(P, 'M')
    return _lisos.setdefault(r, f)
def materiales(U):
    import inspect; ns = dict(vars(r440), SAL=U.sal); exec(inspect.getsource(r440.materiales).replace("'T_440_", f"'{tex.base}_").replace('M_440', 'M_'+U.nombre), ns); ns['materiales']()
def generar(U, arg=()):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); materiales(U); nv = [int(a[3]) for a in arg if a.startswith('LOD')] or [0, 1, 2]
    for lv in (0, 1, 2):
        if lv: [i.scale(i.size[0]//2, i.size[1]//2) for i in bpy.data.images]
        if lv not in nv: continue
        k = montar(U, lv); [q.select_set(q.name in k.objects) for q in bpy.data.objects]
        bpy.ops.export_scene.gltf(filepath=f'{U.sal}/{U.nombre}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False); [bpy.data.objects.remove(q) for q in list(k.objects)]; print('s', round(time.time()-t0, 1), flush=True)
def ficha(U, ruta, d, velocimetro, cabinas=2):
    """escribe la ficha en datos/. velocimetro: fondo de escala del de la cabina"""
    open(f'{RAIZ}/datos/{ruta}.json', 'w', encoding='utf-8').write(json.dumps(dict(d, modelo=f'{U.carpeta}/{U.nombre}', modelo_cabina=f'{U.carpeta}/{U.nombre}_Cabina', velocimetro_kmh=velocimetro, cabinas=cabinas), ensure_ascii=False, indent=2)+'\n')
def verificar(U, ruta, tol=.02, topes=True):
    """reimporta los tres GLB y los compara con la ficha y con los datos de la maquina"""
    f = json.load(open(f'{RAIZ}/datos/{ruta}.json', encoding='utf-8')); lar = f.get('longitud_seccion_m', f['longitud_m']); assert abs(lar-U.L) < .002 and abs(f['distancia_pivotes_m']-(U.bogies[-1].y-U.bogies[0].y)) < .001 and f['radio_rueda_m'] == U.bogies[0].r and f['modelo'] == f'{U.carpeta}/{U.nombre}', 'ficha'
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); g = f'{U.sal}/{U.nombre}_LOD{k}.glb'; bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; co = {}
        for e in O:
            if e.type != 'MESH' or e.name.startswith('Ico'): continue
            e.data.calc_loop_triangles(); n += len(e.data.loop_triangles); co[e.name] = u.cotas(e)
        t = np.array(list(co.values())); lo, hi = t[..., 0].min(0), t[..., 1].max(0); cj = co['Caja'+q]; pis = {p.name.split('.')[0] for e in O if e.animation_data for p in e.animation_data.nla_tracks}
        print(f'LOD{k}: {n} triangulos, {hi[1]-lo[1]:.3f} m entre topes, caja {cj[1, 1]-cj[1, 0]:.3f} x {cj[0, 1]-cj[0, 0]:.3f} m, techo a {cj[2, 1]:.3f}, todo {hi[0]-lo[0]:.3f} x {hi[2]:.3f}, {os.path.getsize(g)/1e6:.1f} MB, {sorted(pis)}', flush=True)
        assert n <= U.maximo[k], 'demasiados triangulos'; assert U.nombre+q in O, 'raiz'; assert abs(lo[1]+U.E1) < .012 and abs(hi[1]-U.E2) < .012, f'longitud {lo[1]:.3f} {hi[1]:.3f}'; assert abs(cj[0, 1]-cj[0, 0]-2*(U.W_cornisa or U.W)) < tol and abs(cj[2, 1]-U.alto) < tol, 'medidas de la caja'; assert hi[0]-lo[0] < (U.ancho_total or 2*U.W+.24), 'algo sobresale'; m = 0
        for i, b in enumerate(U.bogies, 1):
            B = O[f'Bogie_{i}{q}']; assert abs(B.matrix_world.translation.y-b.y) < .001, 'pivotes'
            for y in (b.ejes if not b.giro else [y for y in b.ejes[::-1]]): m += 1; e = O[f'Eje_{m}{q}']; w = e.matrix_world.translation; assert e.parent == B and abs(w.z-b.r) < .001 and abs(w.y-b.y-y*(-1 if b.giro else 1)) < .001 and abs(co[e.name][2, 0]+.0285) < (.01, .012, .025)[k], f'eje {m}: {co[e.name][2, 0]}'
        for i, y in ((1, -U.E1), (2, U.E2)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-y) < .001 and abs(e.z-U.ze) < .001, 'enganches'
        for i, p in enumerate(U.pantos, 1): z = co[f'Panto_{i}_mesilla{q}'][2, 1]; assert abs(z-HILO) < .02 if p.alzado else z < 4.85, f'pantografo a {z:.2f}'
        assert pis == (({'Ruedas_avance'}|{f'Pantografo_{i}_subir' for i in range(1, len(U.pantos)+1)}|set(U.animas)) if k == 0 else set()), f'animaciones {pis}'
    print('CORRECTO')

# ================= VISTAS =================
def vistas_de(L, extra=None):
    """camaras de siempre: la maquina, con la punta del frente 1 en y = -L/2"""
    h = L/2; R = (1500, 900); return {'tres_cuartos': ((-8.8, -h-7.6, 2.7), (-.3, -h+5.8, 2.1), 40, R), 'morro': ((-4.6, -h-4.4, 2.6), (-.1, -h+.9, 2.25), 36, R), 'frente': ((0, -h-30, 2.3), (0, -h, 2.75), 180, (1000, 1000)), 'o_lateral': ((-60, 0, 2.62), (0, 0, 2.62), L+.9, (1900, 560)), 'bogie': ((-5.6, -h+1.6, 1.3), (-1.0, -h+4.4, .95), 36, R), 'techo': ((-7.5, -h-3, 9.5), (0, -h+7.5, 3.4), 36, R), 'o_planta': ((0, 0, 40), (0, 0, 0), L+.9, (1900, 480)), **(extra or {})}
def trae(U, niv='LOD0'):
    """importa el modelo; si son dos secciones, tambien la segunda, girada"""
    for k in range(2 if U.doble else 1):
        ya = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{U.sal}/{U.nombre}_{niv}.glb')
        if k: raiz = next(q for q in bpy.data.objects if q not in ya and q.parent is None and not q.name.startswith('Icosphere')); raiz.rotation_mode = 'XYZ'; raiz.rotation_euler = (0, 0, pi); raiz.location = (0, 2*U.E2, 0)
    for n, y in U.detras: ya = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{U.sal}/{n}_{niv}.glb'); next(q for q in bpy.data.objects if q not in ya and q.parent is None and not q.name.startswith('Icosphere')).location = (0, y, 0)
def vistas(U, VISTAS, arg):
    r = u.cargar('r252', RAIZ+'/modelos/locomotoras/renfe_252/fuente/render.py'); rap = 'rapido' in arg; niv = next((a for a in arg if a.startswith('LOD')), 'LOD0'); bpy.ops.wm.read_factory_settings(use_empty=True); trae(U, niv)
    for q in bpy.data.objects:
        if q.name.startswith('Icosphere'): q.hide_render = True
        if q.animation_data: q.animation_data.action = None; [setattr(t, 'mute', True) for t in q.animation_data.nla_tracks]
    r.DEST = U.sal; r.V = {}; r.shoot('x', []); s = bpy.context.scene; s.cycles.samples = 12 if rap else 24; s.view_settings.view_transform = 'AgX'
    for v in [a for a in arg if a in VISTAS] or VISTAS:
        p, t, fl, res = VISTAS[v]; q = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, q); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler() if v != 'o_planta' else (0, 0, pi/2); q.clip_end = 800
        if v.startswith('o_'): q.type = 'ORTHO'; q.ortho_scale = fl
        else: q.lens = fl
        s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 70 if rap else 100; s.camera = ob; s.render.filepath = f'{U.sal}/{"" if niv == "LOD0" else niv+"_"}{v}.jpg'; bpy.ops.render.render(write_still=True)
def principal(U, H, ruta, DATOS, VISTAS, velocimetro, cabinas=2):
    """ordenes: [textura] [ficha] [modelo [LODn]] [verificar] [render [rapido] [vista...]]; sin ninguna, todo menos las vistas"""
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: H.pintar()
    if todo or 'ficha' in a: ficha(U, ruta, DATOS, velocimetro, cabinas)
    if todo or 'modelo' in a: generar(U, a)
    if todo or 'verificar' in a: verificar(U, ruta)
    if 'render' in a: vistas(U, VISTAS, a)
