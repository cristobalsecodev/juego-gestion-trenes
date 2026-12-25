"""Molde de unidades de tren modernas: caja con ventanas y puertas, morro curvo, interior, bogies, techo, montaje, exportacion, comprobacion y vistas.
Cada tren aporta un atlas (atlas.py), una lista de Coche y, si lo tiene, un Morro. Metros, Z arriba, extremo 1 hacia -Y (la cabina, si la hay), Z = 0 en la cabeza del carril, izquierda del tren = +X.
Las distancias d se toman desde el plano de enganche delantero: Y = d - E1."""
import bpy, os, sys, math, time, json, importlib.util, inspect, numpy as np
from types import SimpleNamespace as NS
from scipy.interpolate import PchipInterpolator, RectBivariateSpline, UnivariateSpline
from scipy.spatial import Delaunay
from mathutils import Vector as V, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.abspath(AQUI+'/../../..'); sys.path.insert(0, AQUI); import atlas as at_; from atlas import ruido, mix, rgb; import cv2
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix(); tex = None
def cargar(nombre, ruta): sp = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
def preparar(atlas):
    """las piezas de la 440 y la 269 toman su textura del modulo 'texturas': aqui es el atlas del tren"""
    global tex, r440, r269, P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista, malla, canto
    tex = sys.modules['texturas'] = atlas
    for k, v in dict(YO=0., ZT=3.34, ZK=3.83, DC=12., YC=0.).items(): setattr(atlas, k, v) if not hasattr(atlas, k) else None
    r440 = cargar('r440', RAIZ+'/modelos/unidades/renfe_440/fuente/modelo.py'); r269 = r440.r269; P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista = (getattr(r440, k) for k in 'P3 Casco lamina marco objeto oclusion rr MAT panel pista'.split())
def malla(C, G, uvf, eje=2.4):
    """rejilla de puntos (n, m, 3) con normales suaves hacia fuera del eje del coche"""
    G = np.array(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); s = np.sign((n*(G-[0, 0, eje])*[1, 0, 1]).sum(2, keepdims=True)); n *= np.where(s == 0, 1, s); n[np.abs(G[..., 0]) < 1e-6, 0] = 0
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1): q = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); C.cara([G[k] for k in q], [n[k] for k in q], [uvf(*k, G[k]) for k in q])
def canto(P, pts, dx, col, o):
    """canto de un recorte: une una linea de puntos con la misma, metida dx hacia el eje"""
    for a, b in zip(pts, pts[1:]): lamina(P, [a, b, (b[0]-dx, b[1], b[2]), (a[0]-dx, a[1], a[2])], col, o)
def fuelle(P, y0, y1, pf, onda=1):
    """junta de goma entre el testero (y0) y el plano de enganche (y1); pf: medio contorno, de abajo al eje"""
    F = ((0, 0),)+tuple(((k+.5)/onda, .035) if j else (k/onda, .005) for k in range(onda) for j in (0, 1))[1:]+((1, .01),) if P.lv < 2 else ((0, 0), (1, 0)); y1 = y0+(y1-y0)*.985; R = [[V((s*max(x-d, 0), y0+(y1-y0)*k, z-(d if z > 2.6 else 0))) for s, L in ((1, pf), (-1, pf[-2::-1])) for x, z in L] for k, d in F]; P.loft(R, 'goma')
def enrasa(pon, e, capas, S, uv):
    """chapa plana de contorno e con placas incrustadas en su mismo plano, sin capas encima que parpadeen de lejos. capas: [(contorno, relleno)], la ultima manda: None es un hueco, un nombre es un color de la paleta y '#lado' la propia chapa; si no, una funcion (d, z) -> uv.
    pon(puntos, uvs): anade cada triangulo; S(d, z): su sitio"""
    from mathutils.geometry import delaunay_2d_cdt
    lo, hi = np.min(e, 0), np.max(e, 0); capas = [(q, r) for q, r in capas if (np.max(q, 0) > lo+1e-6).all() and (np.min(q, 0) < hi-1e-6).all()]; pts, fs = [], []
    for q in [e]+[q for q, _ in capas]: g = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, [*q[1:], q[0]])); fs.append(list(range(len(pts), len(pts)+len(q)))); pts += [V(p[:2]).to_2d() for p in (q if g > 0 else q[::-1])]
    v, _, f, _, _, de_ = delaunay_2d_cdt(pts, [], fs, 1, 1e-5)
    for t, o in zip(f, de_):
        r = capas[max(o)-1][1] if 0 in o and max(o) else '#lado'
        if 0 not in o or r is None: continue
        pon([S(*v[i]) for i in t], [uv(*v[i]) if r == '#lado' else tex.sw(r) if isinstance(r, str) else r(*v[i]) for i in t])
def aro(q, a, b):
    """un aro plano para enrasa, de a a b metros hacia fuera del contorno q: (contorno de fuera, contorno de dentro)"""
    return r269.offpoly(q, b), r269.offpoly(q, a)
def dentro(p, Q):
    """que puntos p (n, 2) caen dentro del poligono Q"""
    x, y = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool); a = np.asarray(Q); b = np.roll(a, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1: r ^= ((y0 > y) != (y1 > y)) & (x < (x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
def dentro_a(p, Q):
    """lo que cada punto p (n, 2) esta metido en el poligono Q: distancia al borde, negativa fuera. Para pintar sin dientes"""
    a = np.asarray(Q, float); e = np.roll(a, -1, 0)-a; d = np.full(len(p), 1e9)
    for o, v in zip(a, e): w = p-o; t = np.clip(w@v/max(v@v, 1e-12), 0, 1); d = np.minimum(d, np.hypot(*(w-t[:, None]*v).T))
    return np.where(dentro(p, a), d, -d)

# ================= CONTORNOS Y FAROS =================
def redonda(p, r=.06, n=5):
    """redondea las esquinas de un contorno [(tipo, a, b)]. r: radio, o uno por vertice (0 la deja viva). Los vertices que estan en el eje no se tocan"""
    m = len(p); r = [r]*m if isinstance(r, (int, float)) else list(r); q = []
    for i, (t, a, b) in enumerate(p):
        c = np.array((a, b), float); u, w = (np.array(p[j % m][1:], float)-c for j in (i-1, i+1)); lu, lw = np.linalg.norm(u), np.linalg.norm(w); en_eje = (t == 'x' and b == 0) or (t == 'f' and a == 0)
        if r[i] <= 0 or en_eje or t == 'v': q.append((t, a, b)); continue
        co = float(np.clip(u@w/(lu*lw), -1, 1)); g = min(r[i]/max(math.tan(math.acos(co)/2), .05), .48*lu, .48*lw); A, B = c+u/lu*g, c+w/lw*g
        q += [(t, *map(float, (1-k)**2*A+2*k*(1-k)*c+k*k*B)) for k in np.linspace(0, 1, n+1)]
    return q
def suaviza(p, n):
    """curva suave de n puntos por los de p, en el plano"""
    from scipy.interpolate import CubicSpline
    q = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)**.5)]; f = CubicSpline(s, q, bc_type='natural'); return [tuple(map(float, v)) for v in f(np.linspace(0, s[-1], n))]
def marca(M, w, h, z):
    """region para un letrero en la punta de un morro: el contorno, visto de frente, de un rectangulo de w x h centrado a la altura z. M: el morro sin regiones"""
    a, b = np.meshgrid(np.linspace(.02, .75, 200), np.linspace(.2, 1, 500), indexing='ij'); q = M(a, b).reshape(-1, 3); p = np.c_[a.ravel(), b.ravel()]; n = 9; X = [0]*n+list(np.linspace(0, w/2, n))+[w/2]*n+list(np.linspace(w/2, 0, n)); Z = list(np.linspace(z+h/2, z-h/2, n))+[z-h/2]*n+list(np.linspace(z-h/2, z+h/2, n))+[z+h/2]*n; r = []
    for x, y in zip(X, Z):
        k = p[np.argmin((q[:, 0]-x)**2+(q[:, 2]-y)**2)]; v = ('v', M.D*k[0]**2, 1. if x == 0 else k[1])
        if not r or abs(r[-1][1]-v[1])+abs(r[-1][2]-v[2]) > 1e-4: r.append(v)
    return r
def frontal(M, pts, paso=.06):
    """puntos dados como se ven de frente (x, z) -> vertices ('v', d, v) del morro M. paso: los lados se parten en tramos de este largo; 0, tal cual"""
    q = np.asarray(pts, float)
    if paso: q = np.vstack([a+(b-a)*np.linspace(0, 1, max(1, math.ceil(np.linalg.norm(b-a)/paso)), endpoint=False)[:, None] for a, b in zip(q, np.roll(q, -1, 0))])
    if not hasattr(M, '_red'): a, b = np.meshgrid(np.linspace(.03, 1, 150), np.linspace(.02, .999, 300), indexing='ij'); g = M(a, b).reshape(-1, 3); from scipy.spatial import cKDTree; M._red = np.c_[a.ravel(), b.ravel()], cKDTree(g[:, [0, 2]]); U = np.linspace(0, 1, 900); M._eje = U, M(U, 0*U)[:, 2], M(U, 0*U+1)[:, 2]
    p = M._red[0][M._red[1].query(q)[1]].copy(); h = 1e-4; f = lambda p: M(p[:, 0], p[:, 1])[:, [0, 2]]
    for _ in range(12): e = q-f(p); Ju = (f(p+[h, 0])-f(p-[h, 0]))/(2*h); Jv = (f(p+[0, h])-f(p-[0, h]))/(2*h); D = Ju[:, 0]*Jv[:, 1]-Ju[:, 1]*Jv[:, 0]; D = np.where(np.abs(D) < 1e-3, 1e-3, D); p = np.clip(p+np.clip(np.c_[e[:, 0]*Jv[:, 1]-e[:, 1]*Jv[:, 0], Ju[:, 0]*e[:, 1]-Ju[:, 1]*e[:, 0]]/D[:, None], -.05, .05), [.005, .0005], [1, .9995])
    U, zb, zt = M._eje
    for i in np.flatnonzero(q[:, 0] < 1e-6): alto = q[i, 1] > zt[0]; p[i] = (np.interp(q[i, 1], np.maximum.accumulate(zt), U), 1.) if alto else (np.interp(-q[i, 1], np.maximum.accumulate(-zb), U), 0.)
    return [('v', M.D*a*a, float(b)) for a, b in p]
def pon_marca(o, M, rotulo, w, h, z, region='marca', alto=lambda X: X[2]):
    """dibuja el letrero sobre la chapa curva de su region, con los mismos triangulos que el morro. alto(X): cuanto sube en el letrero el punto X de la chapa; en un capo tumbado, lo que va hacia atras"""
    p, t, r = M.triangulos((.085, .24, .60)[o.P.lv]); X = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1]); R = tex.RECT[rotulo]; u = lambda v, a, b: float(np.clip(.5+(v-a)/b, 0, 1))
    for s in (1, -1): [o.C.cara([V((s*X[i][0], X[i][1]-o.c.E1, X[i][2])) for i in f], [V((s*N[i][0], N[i][1], N[i][2])) for i in f], [tex.uv_rect(R, u(s*X[i][0], 0, w), u(alto(X[i]), z, h)) for i in f]) for f, k in zip(t, r) if k == region]
def pon_letrero(o, M, rotulo, d, z, region):
    """dibuja un letrero en el costado de un morro, sobre los mismos triangulos de su region. d, z: su centro. Se lee bien por los dos lados"""
    p, t, r = M.triangulos((.085, .24, .60)[o.P.lv]); X = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1]); R = tex.RECT[rotulo]; w, h = tex.ancho(rotulo), tex.alto(rotulo); q = lambda v: float(np.clip(v, 0, 1))
    for s in (1, -1): [o.C.cara([V((s*X[i][0], X[i][1]-o.c.E1, X[i][2])) for i in f], [V((s*N[i][0], N[i][1], N[i][2])) for i in f], [tex.uv_rect(R, q(.5+s*(X[i][1]-d)/w), q(.5+(X[i][2]-z)/h)) for i in f]) for f, k in zip(t, r) if k == region]
def curva(p, n=5):
    """curva suave que pasa por los vertices de medio contorno: [(tipo, a, b)] que empieza y acaba en el eje; la otra mitad es simetrica, asi que lo cruza recta"""
    t = p[0][0]; e = 1 if t == 'x' else 0; q = np.array([v[1:] for v in p], float); esp = lambda v: v*([1, -1] if e else [-1, 1]); q = np.vstack([esp(q[2]), esp(q[1]), q, esp(q[-2]), esp(q[-3])]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)**.5)]; f = [PchipInterpolator(s, q[:, k]) for k in (0, 1)]
    from scipy.interpolate import CubicSpline
    f = [CubicSpline(s, q[:, k]) for k in (0, 1)]; w = np.concatenate([np.linspace(s[i], s[i+1], n, endpoint=False) for i in range(2, len(q)-3)]+[[s[-3]]]); r = np.c_[f[0](w), f[1](w)]; r[[0, -1], e] = 0; r[:, e] = np.maximum(r[:, e], 0); return [(t, float(a), float(b)) for a, b in r]
def afina(s, z0, n=2):
    """perfil con n puntos mas entre cada dos por encima de z0, sobre una curva suave que acaba horizontal en el eje"""
    from scipy.interpolate import CubicSpline
    k = next(i for i, q in enumerate(s) if q[1] >= z0-1e-6); q = np.array(s[k:], float); q = np.vstack([q, q[-2::-1]*[-1, 1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; d = (q[1]-q[0])/l[1]; f = CubicSpline(l, q, bc_type=((1, d), (1, -d*[-1, 1]))); m = len(s)-k; r = []
    for i in range(m-1): r += [tuple(map(float, f(l[i]+(l[i+1]-l[i])*j/(n+1)))) if j else tuple(s[k+i]) for j in range(n+1)]
    return list(s[:k])+r+[tuple(s[-1])]
def optica(P, c, n, g, col='$faro', aro='alu', fondo=.6):
    """un faro redondo: aro, parabola pulida, bombilla y lente. c: centro, en la cara de la lente; n: hacia donde mira; g: radio"""
    c, n = V(c), V(n).normalized()
    if P.lv > 1: P.lathe(c, n, [(g, -.01), (g, .004), (0, .006)], 10, col); return
    k = 24 if P.lv == 0 else 14; P.lathe(c, n, [(g+.004, -g*fondo), (g+.016, -.004), (g+.016, .007), (g+.004, .010), (g, .004), (g*.86, -g*fondo*.35), (g*.55, -g*fondo*.75), (g*.2, -g*fondo*.95), (0, -g*fondo)], k, aro)
    P.lathe(c, n, [(g*.99, .002), (g*.9, .008), (g*.55, .014), (0, .017)], k, col)
def foco_led(P, c, n, g, giro=(1, 0, 0), aro='negro', rojos=True):
    """foco redondo de LED: aro, plato claro y los puntos en anillos. Entre ellos van los rojos de cola. En LOD1 y LOD2, un disco"""
    c, n = V(c), V(n).normalized()
    if P.lv > 0: P.lathe(c, n, [(g+.012, -.02), (g+.012, .004), (g, .008), (0, .012)], 14 if P.lv == 1 else 10, '$faro' if P.lv == 1 else 'optica'); return
    a = V(giro); a = (a-n*(a@n)).normalized(); b = n.cross(a); P.lathe(c, n, [(g+.016, -.05), (g+.016, .006), (g+.005, .010), (g, .002)], 28, aro, False); P.lathe(c, n, [(g+.002, .001), (g*.6, .006), (0, .008)], 24, 'cubeta'); k = 5
    for i in range(k+1):
        for j in range(max(1, 6*i)): t = 2*pi*(j+.5*(i % 2))/max(1, 6*i); q = c+a*(g*.93*i/k*cos(t))+b*(g*.93*i/k*sin(t))+n*.006; P.lathe(q, n, [(.0098, -.002), (.0076, .004), (0, .0055)], 6, 'optroja' if rojos and i == 2 and j % 2 == 0 else '$faro')
def cubeta(P, M, region, f, hondo, col, nr=2, entera=False):
    """caja de un faro: paredes que siguen el contorno de la region del morro y un fondo, hondo metros hacia dentro. f(x, z, k): punto de la chapa, sacado k; entera: la region llega al eje y la caja va de lado a lado"""
    q = [(a, b) for _, a, b in region]; q = q+[(-a, b) for a, b in q[::-1] if a > 1e-6] if entera else q; m = (sum(a for a, _ in q)/len(q), sum(b for _, b in q)/len(q)); A = [f(a, b, -.004) for a, b in q]; B = [f(m[0]+(a-m[0])*.90, m[1]+(b-m[1])*.90, -hondo) for a, b in q]; n = len(q); c = sum(B, V())/n; dn = (sum(A, V())/n-c).normalized()
    for i in range(n):
        j = (i+1) % n; w = [A[i], A[j], B[j], B[i]]; lamina(P, w, col, c-(w[0]+w[1])/2+dn*.0) if (A[i]-A[j]).length > 1e-5 else None
    lamina(P, B, col, dn)
def toma(P, M, region, s, E1, hondo, cols=('lama', 'negro')):
    """toma de aire hundida en la chapa: el fondo sale a ras de la punta y baja hasta hondo en la boca. cols: fondo junto a la punta y boca. En LOD2, una mancha"""
    b = M.densa(M.R[region], .05 if P.lv == 0 else .2); X = M(b[:, 0], b[:, 1]); N = M.normal(b[:, 0], b[:, 1]); d = X[:, 1]; t = np.clip((d-d.min())/(d.max()-d.min()), 0, 1); g = lambda p: V((s*p[0], p[1]-E1, p[2])); A = [g(p) for p in X]; m = V((s*N[:, 0].mean(), N[:, 1].mean(), N[:, 2].mean()))
    if P.lv > 1: lamina(P, A, cols[1], m); return
    B = [g(p) for p in X-N*(hondo*t)[:, None]]; c = sum(B, V())/len(B); n = len(A)
    for i in range(n): j = (i+1) % n; lamina(P, [A[i], A[j], B[j], B[i]], cols[1] if t[i]+t[j] > .5 else cols[0], c-(A[i]+A[j])/2+m*.02) if t[i]+t[j] > 1e-3 and (A[i]-A[j]).length > 1e-5 else None
    for col, a, z in ((cols[0], 0, .4), (cols[1], .4, 1.01)):            # el fondo, partido en dos tonos
        q = [B[i] for i in range(n) if a-.02 <= t[i] <= z+.02]; lamina(P, q, col, m) if len(q) > 2 else None
def quitapiedras(P, Y, borde, z, col, fondo=None):
    """pala curva bajo el morro. borde: medio contorno [(x, d)] del eje hacia fuera; z: [(altura, cuanto se mete)] de arriba abajo; fondo: d de la trasera"""
    b = suaviza([(-x, d) for x, d in borde[:0:-1]]+list(borde), 49 if P.lv == 0 else 21) if P.lv < 2 else borde; b = [(max(0., x), d) for x, d in b[len(b)//2:]] if P.lv < 2 else b; f = fondo or max(d for _, d in b)+.05; todo = [(-x, d) for x, d in b[:0:-1]]+b; xm = max(x for x, _ in b)
    P.loft([[(x*(1-k*.12), Y(d+k), h) for x, d in todo+[(xm*.96, f), (-xm*.96, f)]] for h, k in z], col)

def enganche(P, Y, d, z, manga=True):
    """enganche automatico Scharfenberg con la cara a d metros: placa con cono y boca, cajas electricas a los lados, bulon, barra, amortiguador y tirador rojo"""
    d1 = P.lv == 0; q = lambda x, e, h: V((x, Y(d+e), z+h)); bv = .012 if d1 else 0
    if P.lv > 1: P.box(q(-.30, 0, -.18), q(.30, .5, .18), 'cofre', 0); return
    P.loft([[q(x*k, e, h*k) for x, h in ((-.175, -.13), (-.13, -.175), (.13, -.175), (.175, -.13), (.175, .13), (.13, .175), (-.13, .175), (-.175, .13))] for e, k in ((.0, .94), (.012, 1), (.055, 1), (.07, .90), (.30, .78), (.42, .52))], 'cofre')
    P.lathe(q(.075, .01, .005), (0, -1, 0), [(.088, -.01), (.088, .0), (.070, .010), (.046, .075), (.034, .098), (0, .102)], 22 if d1 else 12, 'acero'); P.lathe(q(-.080, .004, .005), (0, -1, 0), [(.098, -.01), (.098, .010), (.086, .012), (.078, -.002), (0, -.003)], 22 if d1 else 12, 'negro'); P.lathe(q(-.080, .004, .005), (0, -1, 0), [(.100, 0), (.100, .012), (.088, .013)], 22, 'hierro', False)
    if d1: P.box(q(-.105, -.006, -.05), q(-.055, .02, .06), 'hierro', .006); P.lathe(q(0, .002, .135), (0, -1, 0), [(.026, 0), (.026, .010), (.014, .012), (0, .004)], 12, 'goma'); [P.bolt(q(x, .012, h), (0, -1, 0), .011, 'acero') for x in (-.145, .145) for h in (-.125, .125)]
    for s in (1, -1):                                                   # cajas de contactos, con su tapa abatible
        P.box(q(s*.205, .015, -.115), q(s*.305, .24, .125), 'chapa' if d1 else 'cofre', bv); P.box(q(s*.200, .005, -.105), q(s*.310, .020, .115), 'gris', bv*.6); P.viga(q(s*.255, .02, .14), q(s*.18, .16, .19), .03, .012, (0, 0, 1), 'hierro', 0) if d1 else None
        if manga: P.tube([q(s*.12, .14, -.13), q(s*.20, .05, -.24), q(s*.30, .10, -.30), q(s*.36, .30, -.20)], .020, 7 if d1 else 5, 'goma', bend=.06)
    P.box(q(-.24, .02, .185), q(.24, .20, .205), 'hierro', 0); P.cyl(q(0, .42, 0), q(0, 1.15, 0), .075, 14, 'hierro'); P.cyl(q(0, .55, 0), q(0, .92, 0), .105, 14, 'cofre', bev=bv); P.tube([q(.06, .06, -.17), q(.08, .0, -.26), q(.10, -.05, -.31)], .013, 6, 'rojo_p', bend=.03)

# ================= MORRO =================
class Morro:
    """superficie definida por lineas que corren de la punta a la seccion completa, de abajo (en el eje) a arriba (en el eje): cada una es [(d, x, z), ...] y todas empiezan en d = 0 y acaban en d = D.
    Parametros: u = raiz(d/D), v de abajo arriba. regiones: {nombre: poligono}, con vertices ('z', d, z) sobre el costado o ('x', d, x) sobre la parte alta. pintura(x, d, z) -> color, rugosidad"""
    def __init__(s, D, lineas, regiones=None, pintura=None, relieve=()):
        # relieve: [(vertices, cerrado, grosor en px[, True si se unen con una curva])]
        s.D, s.pintura, s.relieve = D, pintura, relieve; U = np.linspace(0, 1, 90); G = []
        for L in lineas: q = np.array(L, float); f = PchipInterpolator(np.sqrt(q[:, 0]/D), q[:, 1:]); G.append(f(U))
        G = np.array(G).transpose(1, 0, 2); c = np.linalg.norm(np.diff(G, axis=1), axis=2)[U > .35].mean(0); v = np.r_[0, np.cumsum(c)]; s.LV = v[-1]; v /= v[-1]; E = G[:, -2::-1]*[-1, 1]; g = np.concatenate([G, E], 1); vv = np.r_[v, 2-v[-2::-1]]; W = np.linspace(0, 1, 260); g = PchipInterpolator(vv, g, axis=1)(np.r_[W, 2-W[-2:-30:-1]]); s.f = [RectBivariateSpline(U, np.r_[W, 2-W[-2:-30:-1]], g[..., k], kx=3, ky=3, s=len(U)*len(W)*4e-6) for k in (0, 1)]; s.vmax = v[int(np.argmax(G[-1, :, 0]))]
        s.R = {k: s.param(p) for k, p in (regiones or {}).items()}
    def __call__(s, u, v): u, v = np.asarray(u, float), np.asarray(v, float); x, z = (f.ev(u.ravel(), v.ravel()).reshape(u.shape) for f in s.f); x = np.where((v < 1e-6) | (v > 1-1e-6), 0, np.maximum(x, 0)); return np.stack([x, s.D*u*u, z], -1)
    def normal(s, u, v):
        u, v = np.asarray(u, float), np.asarray(v, float); ue = np.maximum(u, .02); dx, dz = ([f.ev(ue.ravel(), v.ravel(), *k).reshape(u.shape) for k in ((1, 0), (0, 1))] for f in s.f); a = np.stack([dx[0], 2*s.D*ue, dz[0]], -1); b = np.stack([dx[1], 0*ue, dz[1]], -1); n = np.cross(b, a); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
        n *= np.where((n[..., 0:1]*1.+n[..., 2:3]*np.where(v > s.vmax, 1, -1)[..., None]*.6-n[..., 1:2]*.6) < 0, -1, 1); q = (v < 1e-6) | (v > 1-1e-6); n[q, 0] = 0; return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def param(s, pts):
        """vertices de un poligono -> (u, v), con los lados repartidos en tramos cortos"""
        P = []; W = np.linspace(0, 1, 800)
        for t, d, a in pts:
            u = math.sqrt(max(d, 0)/s.D); q = s(np.full(800, u), W); 
            if t == 'v': P.append((u, a)); continue
            if t == 'z': m = q[:, 2]; k = np.argmin(np.abs(m-a)+(np.gradient(q[:, 2]) <= 0)*9); P.append((u, W[k]))
            else: m = q[:, 0]; ok = W >= s.vmax; k = np.argmin(np.abs(m-a)+(~ok)*9); P.append((u, W[k]))
        return np.array(P)
    eje = staticmethod(lambda b: b[:, 1] > 1-1e-6)                      # que puntos caen en el plano de simetria
    def densa(s, p, h):
        q = np.vstack([p, p[:1]]); r = []
        for a, b in zip(q, q[1:]): L = math.hypot((b[0]-a[0])*s.D, (b[1]-a[1])*s.LV); k = max(1, int(round(L/h))); r += [a+(b-a)*i/k for i in range(k)]
        return np.array(r)
    def triangulos(s, h):
        """malla de medio morro: puntos (u, v), triangulos y, de cada uno, su region o None"""
        nu, nv = max(6, int(s.D*1.25/h)), max(6, int(s.LV/h)); U, W = np.meshgrid(np.linspace(0, 1, nu+1), np.linspace(0, 1, nv+1), indexing='ij'); borde = (U == 0) | (U == 1) | (W == 0) | (W == 1); p = np.c_[U.ravel(), W.ravel()]; e = np.array([s.D, s.LV]); B = [s.densa(q, h*.6) for q in s.R.values()]
        if B: b = np.vstack(B); dd = np.min(np.linalg.norm((p[:, None]-b[None])*e, axis=2), axis=1); p = np.vstack([p[(dd > h*.45) | borde.ravel()], b])
        p = np.unique(np.round(p, 7), axis=0); t = Delaunay(p*e+np.random.default_rng(1).normal(0, 1e-7, p.shape)).simplices; a = p[t]; f, g = a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]; ar = np.abs(f[:, 0]*g[:, 1]-f[:, 1]*g[:, 0]); t = t[ar > 1e-8]; c = p[t].mean(1); r = np.full(len(t), None, object)
        for k, q in s.R.items(): r[dentro(c, q)] = k
        return p, t, r
    def pinta(s, A, w, h):
        """zona del atlas: u a lo ancho, v hacia abajo"""
        U, W = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); q = s(U, W); X, D, Z = (q[..., k].astype(np.float32) for k in range(3)); c, r = s.pintura(X, D, Z, A); n = ruido(h, w, 60, 40, 91); f = ruido(h, w, 3, 3, 92); H = np.zeros((h, w), np.float32)
        for a in s.relieve: p = s.param(a[0]); p = np.array(suaviza(p*[w, h], 160))/[w, h] if len(a) > 3 else p; cv2.polylines(H, [np.int32(np.c_[p[:, 0]*(w-1), p[:, 1]*(h-1)]*16)], a[1], -1.4, a[2], cv2.LINE_AA, 4)
        c = c*(1-.6*np.clip(-H, 0, 1))[..., None]; d = np.clip(.018+.012*n+.12*np.clip((1.0-Z)/.6, 0, 1)**1.4*(1+.4*n)+.10*(f > 2.4)*np.clip(1-D/1.5, 0, 1), 0, .5)*A.mugre; return mix(c, A.SU, d), r+.03*n+.2*d, H, 0.
class Testero(Morro):
    """frente plano de bordes redondos (o con un anillo de goma): un punto se da por su sitio de frente (x, z). perfil: [(e, d)], la profundidad segun la distancia e al borde de la seccion, del borde hacia dentro; mas adentro manda fondo(x, z).
    rotulos: [(funcion(im, D, e), x, z, ancho, alto)], pintados sobre la chapa; con ellos la textura ocupa el frente entero, y si no, medio.
    radio(an): cuanto se abre el redondeo segun el angulo (0 abajo, pi/2 al costado, pi arriba), como fraccion del perfil; 1 en todas partes si no se da. Con el, el redondeo va del borde al fondo sin pasarse, aunque el fondo este muy inclinado.
    Parametros: (a, b), el frente desplegado, con el borde estirado para que la malla y la pintura no se aplasten en la esquina. regiones: vertices ('f', x, z)"""
    def __init__(s, sec, perfil, fondo=None, regiones=None, pintura=None, relieve=(), zc=None, rotulos=(), radio=None):
        s.pintura, s.relieve, s.rot, s.fondo = pintura, relieve, rotulos, fondo or (lambda x, z: 0*x); s.funde = radio is not None; s.radio = radio or (lambda an: 1+0*an); q = np.array([(0, sec[0][1])]+list(sec), float); q = np.vstack([q, [(0, sec[-1][1])]]) if q[-1, 0] > 0 else q; s.zc = zc or (q[0, 1]+q[-1, 1])/2; c = np.array([0, s.zc]); D = []
        for a, b in zip(q, q[1:]): D += [a+(b-a)*k/40 for k in range(40)]
        D = np.array(D+[q[-1]])-c; s.ang = np.unwrap(np.arctan2(D[:, 0], -D[:, 1])); s.lon = np.linalg.norm(D, axis=1); s.D = perfil[0][1]; e = np.array(perfil, float); w = np.linspace(e[0, 0], e[-1, 0], 400); d = PchipInterpolator(e[:, 0], e[:, 1])(w); l = np.r_[0, np.cumsum(np.hypot(np.diff(w), np.diff(d)))]; s.pe, s.pd, s.pl = w, d, l; s.x1 = l[-1]-w[-1]; s.W = q[:, 0].max()+s.x1; s.zb, s.zt = q[:, 1].min()-s.x1, q[:, 1].max()+s.x1; s.H = s.zt-s.zb; s.R = {k: s.param(v) for k, v in (regiones or {}).items()}
    def _borde(s, X, Z):
        """hacia ese punto: distancia al borde de la seccion, su escala de redondeo y donde cae el borde desplegado"""
        an = np.arctan2(X, -Z); L = np.interp(an, s.ang, s.lon); k = s.radio(an); return L, k, L+s.x1*k
    def _pt(s, a, b):
        X, Z = a*s.W, s.zb+b*s.H-s.zc; r = np.hypot(X, Z); L, k, T = s._borde(X, Z); l = np.clip(T-r, 0, None)/k; e = np.where(l < s.pl[-1], np.interp(l, s.pl, s.pe), l-s.pl[-1]+s.pe[-1]); d = np.interp(e, s.pe, s.pd); ro = np.maximum(L-e*k, 0); f = np.where(r > 1e-9, ro/np.maximum(r, 1e-9), 0); x, z = X*f, Z*f+s.zc; w = np.clip(e/s.pe[-1], 0, 1); w = 1-d/s.D if s.funde else w*w*(3-2*w); return np.stack([np.where(a < 1e-7, 0, x), d+s.fondo(x, z)*w, z], -1)
    def __call__(s, a, b): return s._pt(np.asarray(a, float), np.asarray(b, float))
    def normal(s, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float); h = .004; X, Z = a*s.W, s.zb+b*s.H-s.zc; r = np.hypot(X, Z); T = s._borde(X, Z)[2]; k = np.minimum(1, (T-h*1.5)/np.maximum(r, 1e-9)); a = X*k/s.W; b = (Z*k+s.zc-s.zb)/s.H; da, db = h/s.W, h/s.H; a0 = np.maximum(a-da, 0); n = np.cross(s._pt(a, b+db)-s._pt(a, b-db), s._pt(a+da, b)-s._pt(a0, b)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); n *= np.where(n[..., 1:2]-n[..., 0:1]*.02 > 0, -1, 1); q = np.asarray(X) < 1e-7; n[q, 0] = 0; return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    def param(s, pts):
        P = []
        for t, x, z in pts: X, Z = x, z-s.zc; ro = math.hypot(X, Z); L, k, T = (float(v) for v in s._borde(X, Z)); e = max(L-ro, 0)/k; l = float(np.interp(e, s.pe, s.pl)) if e < s.pe[-1] else e-s.pe[-1]+s.pl[-1]; f = (T-l*k)/max(ro, 1e-9); P.append((X*f/s.W, (Z*f+s.zc-s.zb)/s.H))
        return np.array(P)
    def densa(s, p, h):
        q = np.vstack([p, p[:1]]); r = []
        for a, b in zip(q, q[1:]): L = math.hypot((b[0]-a[0])*s.W, (b[1]-a[1])*s.H); k = max(1, int(round(L/h))); r += [a+(b-a)*i/k for i in range(k)]
        return np.array(r)
    def triangulos(s, h):
        an = np.interp(np.linspace(0, 1, max(14, int((s.W+s.H)*1.3/h))), np.linspace(0, 1, len(s.ang)), s.ang); esq = [s.ang[i] for i in range(0, len(s.ang), 40)]; an = np.unique(np.round(np.r_[an, esq], 6)); kr = s.radio(an); T = np.interp(an, s.ang, s.lon)+s.x1*kr; borde = np.c_[T*np.sin(an)/s.W, (s.zc-T*np.cos(an)-s.zb)/s.H]; e = np.array([s.W, s.H]); dr = [q for q in np.linspace(0, s.pl[-1], max(3, int(s.pl[-1]/(h*.55))))[1:]]
        an2 = [np.c_[(T-q*kr)*np.sin(an)/s.W, (s.zc-(T-q*kr)*np.cos(an)-s.zb)/s.H] for q in dr]; gx, gz = np.meshgrid(np.arange(0, s.W, h), np.arange(s.zb, s.zt, h)); g = np.c_[gx.ravel()/s.W, (gz.ravel()-s.zb)/s.H]; X, Z = g[:, 0]*s.W, s.zb+g[:, 1]*s.H-s.zc; L, kg, Tg = s._borde(X, Z); ok = np.hypot(X, Z) < Tg-s.pl[-1]*kg-h*.4; p = np.vstack([*an2, g[ok]]); B = [s.densa(q, h*.6) for q in s.R.values()]
        if B: b = np.vstack(B); dd = np.min(np.linalg.norm((p[:, None]-b[None])*e, axis=2), axis=1); p = np.vstack([p[(dd > h*.42) | ((p[:, 0] < 1e-9) & (dd > h*.15))], b])
        p = np.unique(np.round(np.vstack([p, borde]), 7), axis=0); p[np.abs(p[:, 0]) < 1e-6, 0] = 0; t = Delaunay(p*e+np.random.default_rng(1).normal(0, 1e-7, p.shape)).simplices; a = p[t]*e; f, g = a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]; ar = np.abs(f[:, 0]*g[:, 1]-f[:, 1]*g[:, 0]); c = p[t].mean(1); X, Z = c[:, 0]*s.W, s.zb+c[:, 1]*s.H-s.zc; t = t[(ar > 1e-6) & (np.hypot(X, Z) < s._borde(X, Z)[2]+1e-4)]; c = p[t].mean(1); r = np.full(len(t), None, object)
        for k, q in s.R.items(): r[dentro(c, q)] = k
        return p, t, r
    def pinta(s, A, w, h):
        a, b = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); q = s._pt(a, b); X, D, Z = (q[..., k].astype(np.float32) for k in range(3)); c, r = s.pintura(X, D, Z, A); n = ruido(h, w, 50, 50, 91); f = ruido(h, w, 3, 3, 92); H = np.zeros((h, w), np.float32)
        for g in s.relieve: p = s.param(g[0]); cv2.polylines(H, [np.int32(np.c_[p[:, 0]*(w-1), p[:, 1]*(h-1)]*16)], g[1], -1.4, g[2], cv2.LINE_AA, 4)
        c = c*(1-.6*np.clip(-H, 0, 1))[..., None]; d = np.clip(.02+.014*n+.13*np.clip((1.2-Z)/.7, 0, 1)**1.4*(1+.4*n)+.12*(f > 2.4), 0, .5)*A.mugre; c, r = mix(c, A.SU, d), r+.03*n+.2*d
        if not s.rot: return c, r, H, 0.
        c, r, H = (np.concatenate([v[:, ::-1], v], 1)[:, ::2] for v in (c, r, H)); im = at_.Image.fromarray(np.uint8(np.clip(c, 0, 255)))
        for fn, x, z, an, al in s.rot:
            q = [s.param([('f', abs(v), z)])[0]*[1 if v >= 0 else -1, 1] for v in (x-an/2, x+an/2)]; x0, x1 = (int((.5+.5*v[0])*w) for v in q); y0, y1 = (int(s.param([('f', abs(x), v)])[0][1]*h) for v in (z-al/2, z+al/2)); k = im.crop((x0, y0, x1, y1)).transpose(at_.Image.FLIP_TOP_BOTTOM); fn(k, at_.ImageDraw.Draw(k), (x1-x0)/an); im.paste(k.transpose(at_.Image.FLIP_TOP_BOTTOM), (x0, y0))
        return np.asarray(im, np.float32), r, H, 0.
    eje = staticmethod(lambda b: b[:, 0] < 1e-6)
def lineas_de(sec, D, w, T, B, cinta, redondo=2.5, ds=None, suelo=0.):
    """lineas de un morro redondeado: la seccion del coche encogida hacia la punta. w, T, B, cinta: tablas [(d, valor)] del semiancho, el alto, el bajo y la altura de la mayor anchura; hasta 'redondo' metros la seccion pasa de elipse a la del coche. suelo: parte del ancho que es plana por debajo desde la misma punta; sin ella los bajos nacen en pico"""
    ds = ds or [0, .04, .10, .2, .35, .55, .8, 1.1, 1.5, 2., 2.6, 3.3, 4.1, 5., 6., 7.]; ds = [d for d in ds if d < D-.2]+[D]; f = {k: PchipInterpolator(*zip(*t)) for k, t in dict(w=w, T=T, B=B, c=cinta).items()}; xm = max(x for x, _ in sec); zc = float(f['c'](D)); zt, zb = sec[-1][1], sec[0][1]; L = []
    for X, Z in [(0., zb)]+list(sec):
        l = []
        for d in ds:
            g = min(1., d/redondo); g = g*g*(3-2*g); a, t0, b, c = (float(f[k](d)) for k in 'wTBc'); t = (Z-zc)/(zt-zc) if Z >= zc else (zc-Z)/(zc-zb); e = X/xm*g+(1-g)*(max(suelo if Z < zc else 0., math.sqrt(max(0, 1-min(1, t)**2))) if X > 0 else 0); l.append((d, a*e, c+(t0-c)*t if Z >= zc else c-(c-b)*t))
        L.append(l)
    return L
def pon_morro(C, G, P, c, M, vidrios, zona='morro'):
    """morro del coche c. vidrios: {region: 'hueco' (se ve el interior), 'abierto' (solo el junquillo, sin cristal; en LOD2, una mancha clara), 'nada', un color de la paleta u otro '$material'}"""
    lv = P.lv; h = (.085, .24, .60)[lv]; p, t, r = M.triangulos(h); X = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1]); d0 = c.morro0; UV = [tex.uv_zona(zona, *q) for q in p]
    for s in (1, -1):
        S = X*[s, 1, 1]+[0, d0-c.E1, 0]; n = N*[s, 1, 1]
        if getattr(M, 'rot', None): UV = [tex.uv_zona(zona, .5+s*.5*a, b) for a, b in p]
        for f, k in zip(t, r):
            v = vidrios.get(k) if k else None
            v = 'optica' if v == 'abierto' and lv > 1 else v
            if v in ('nada', 'abierto'): continue
            q = [V(S[i]) for i in f]; m = [V(n[i]) for i in f]; o = sum(m, V())
            if v is None: C.cara(q, m, [UV[i] for i in f])
            elif v == 'hueco' and lv < 2: lamina(G, [a-b*.004 for a, b in zip(q, m)], '$cristal', o)
            else: lamina(P, q, 'vidrio' if v == 'hueco' else v, o) if v[0] != '$' else lamina(G if lv < 2 else P, q, v if lv < 2 else 'optica', o)
            if lv < 2 and v is None and c.forro and (X[f][:, 1].min() > .25*M.D or isinstance(M, Testero)) and X[f][:, 2].min() > c.zcab-.1: lamina(P, [a-b*.05 for a, b in zip(q, m)], 'forro', -o)
        if lv < 2:                                                      # junquillo de goma alrededor de cada hueco
            for k, v in vidrios.items():
                if v not in ('hueco', 'abierto'): continue
                b = M.densa(M.R[k], h*.6); a = M(b[:, 0], b[:, 1]); e = M.normal(b[:, 0], b[:, 1]); ctr = a.mean(0); m = len(b); ej = M.eje(b); rg = [[], [], [], []]
                for i in range(m):
                    tg = a[(i+1) % m]-a[i-1]; w = np.cross(tg, e[i]); w /= max(np.linalg.norm(w), 1e-9); w *= 1 if w@(a[i]-ctr) > 0 else -1
                    for L, u, z in zip(rg, (-.010, -.010, .014, .014), (-.02, .005, .005, -.004)): L.append(V((a[i]+w*u+e[i]*z)*[s, 1, 1]+[0, d0-c.E1, 0]))
                idx = [i for i in range(m) if not (ej[i] and ej[(i+1) % m])]; fs = [(j*m+i, j*m+(i+1) % m, (j+1)*m+(i+1) % m, (j+1)*m+i) for j in range(3) for i in idx]; vs = [z for L in rg for z in L]
                P.add(vs, fs+[(3*m+i, 3*m+(i+1) % m, (i+1) % m, i) for i in idx], 'goma')
    if isinstance(M, Testero): return
    b = [i for i in range(len(p)) if p[i, 0] < 1e-7]; b.sort(key=lambda i: p[i, 1]); q = [V(X[i]+[0, d0-c.E1, 0]) for i in b]; lamina(P, q+[V((-a.x, a.y, a.z)) for a in q[-2:0:-1]], c.punta, (0, -1, 0)) if len(q) > 2 and max(a.x for a in q) > .003 else None          # punta

# ================= COCHE =================
class Coche:
    """t: clave; E1, E2: del centro entre pivotes a los planos de enganche; piv: posicion Y de los dos pivotes; bogies: los que trae; sec(lv): medio perfil [(x, z)] de abajo al eje, con za y zb como puntos suyos (zona recta de ventanas y puertas); zt: altura en que empieza el techo.
    ini, fin: distancias donde empieza y acaba la chapa. ven: ventanas (d0, d1, z0, z1) de cada costado; pu: puertas (centro, media hoja, bajo, alto, sentido). cortes: tramos de textura, entre huecos. loco: locomotora de dos cabinas iguales (sin letra de coche; la comprueba locomotora.py). ejes: posicion de los ejes respecto al pivote, el exterior primero, si no son dos y centrados. r_banda: radio de las esquinas de la banda de ventanas. lado: dibujo del costado en el atlas. enrasado: la banda, los rotulos y las placas van incrustados en la chapa, no encima. placas: [(costado: 1, -1 o 0 los dos, contorno [(d, z)], color[, ultimo LOD])], por debajo de la banda y de los rotulos; tapan: las mismas, por encima de la banda. bajo: (d0, d1, z), tramo central con el piso mas bajo. paredes: si el hueco de un bogie compartido se cierra en el extremo de la chapa. gap: medio hueco del faldon en cada bogie; huecos: esos huecos, uno a uno [(d0, d1)], si no van centrados en el bogie; bogie y emp admiten una pareja, si los dos bogies no son iguales"""
    def __init__(s, t, **k): s.__dict__.update(dict(motor=False, cabina=False, ven=([], []), pu=[], cortes=[], gap=1.95, zgap=.98, unico=False, banda=None, mando=None, mando_an=.95, int0=None, emp=None, eje=None, ze=1.0, zs=1.25, zc=3.2, filas=[], mamparas=[], muebles=[], techos=[], pantos=[], rotulos=[], extra=None, morro=None, morro0=0., morro_zona='morro', forro=True, vidrios={}, zcab=1.8, punta='negro', bogies=(1, 2), r_ven=.10, r_pu=.08, marco='goma', onda=1, corre=1.1, sale=.075, fondo=.30, col_int='interior', cristal_corrido=None, simple=True, dibuja_puertas=True, paredes=True, huecos=None, loco=False, ejes=None, bajo=None, lado='#lado', r_banda=0., enrasado=False, placas=[], tapan=[]), **k); s.t = t; s.L = s.E1+s.E2
    def x(s, z, lv=0): q = s.sec(0); return float(np.interp(z, [a[1] for a in q], [a[0] for a in q]))
suelo_ = lambda c, d: c.bajo[2] if c.bajo and c.bajo[0] < d < c.bajo[1] else c.zs          # altura del piso a d metros
de = lambda v, i: v[i-1] if isinstance(v, tuple) else v              # valor del bogie i: uno para los dos, o una pareja (extremo, compartido)
def restar(a, b, huecos):
    T = [(a, b)]
    for u, w in huecos: T = [q for g0, g1 in T for q in ((g0, min(g1, u)), (max(g0, w), g1)) if q[1]-q[0] > .01]
    return T
def incrustado(c, s, lv, hv, bandas, D, nr):
    """capas del costado s para enrasa: placas, bandas, ventanas, puertas de lejos y rotulos"""
    d2 = lv < 2; pl = lambda L: [(q[1], q[2]) for q in L if q[0] in (0, s) and lv <= (q[3] if len(q) > 3 else 2)]; R = pl(c.placas)
    for a, b, z0, z1 in bandas: R.append((rr((a, z0), (b, z1), c.r_banda if d2 else c.r_banda*.7, nr+1 if d2 else 1) if c.r_banda else [(a, z0), (b, z0), (b, z1), (a, z1)], 'azul'))
    W = [hv(q) for q in c.ven[0 if s > 0 else 1]]; R += pl(c.tapan)+([(r269.offpoly(q, .014), c.marco) for q in W] if d2 else [])+[(q, None if d2 else 'vidrio') for q in W]
    if not d2 and c.dibuja_puertas:
        for q, p in zip(D, c.pu): w = p[5] if len(p) > 5 else (p[1]*.55, 1.75, 2.75); R += [([(d-.010, q[2]), (d+.010, q[2]), (d+.010, q[3]), (d-.010, q[3])], 'negro') for d in q[:2]]+[(rr((p[0]-w[0], w[1]), (p[0]+w[0], w[2]), 0 if c.r_pu < .1 else c.r_pu*.9, 1), 'vidrio')]
    for k, d, z, lado in c.rotulos:
        if lado in (0, s): w, h = tex.ancho(k), tex.alto(k); R.append(([(d-w/2, z-h/2), (d+w/2, z-h/2), (d+w/2, z+h/2), (d-w/2, z+h/2)], lambda x, y, r=tex.RECT[k], d=d, z=z, w=w, h=h: tex.uv_rect(r, min(1, max(0, .5+s*(x-d)/w)), min(1, max(0, .5+(y-z)/h)))))
    return R
def caja(C, G, P, c):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda d: d-c.E1; K = c.sec(lv); nr = (5, 2, 1)[lv]; ia = min(i for i, q in enumerate(K) if abs(q[1]-c.za) < 1e-6); ib = min(i for i, q in enumerate(K) if abs(q[1]-c.zb) < 1e-6); it = min(i for i, q in enumerate(K) if q[1] > c.zt-1e-6); des = [0]
    for a, b in zip(K[::-1], K[-2::-1]): des.append(des[-1]+math.dist(a, b))
    des = des[::-1]; xz = lambda z: float(np.interp(z, [q[1] for q in K], [q[0] for q in K])); cx = [c.ini, *c.cortes, c.fin]; bz = [y+c.E1 for i, y in enumerate(c.piv, 1) if c.gap]; GP = [(b-c.gap, b+c.gap) for b in bz] if c.huecos is None else c.huecos
    def U(a, b, k): return (lambda d, z: tex.uv_coche(d-a if k % 2 == 0 else b-d, z))
    hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), min(c.r_ven, (q[1]-q[0])*.3), nr); esp = [q for q in c.pu if len(q) > 5]
    for s in (1, -1):
        i_ = 0 if s > 0 else 1; S = lambda d, z, o=0.: V((s*(xz(z)+o), Y(d), z)); X = (s, 0, 0); der = (0, s, 0); up = (0, 0, 1); W = c.ven[i_]; D = [(p[0]-p[1], p[0]+p[1], p[2], p[3]) for p in c.pu]; bandas = ([c.banda[i_]] if isinstance(c.banda[0], tuple) and not isinstance(c.banda, list) else c.banda if isinstance(c.banda, list) else [c.banda]) if c.banda else []
        if c.enrasado: capas = incrustado(c, s, lv, hv, bandas, D, nr)
        for k, (a, b) in enumerate(zip(cx, cx[1:])):
            uv = U(a, b, k); H = [hv(q) for q in W if a < q[0] < b] if d2 else []; dd = [q for q in D if a < q[0] < b]; alta = [q for q in dd if d2 and c.enrasado and q[3] > c.zb-.002]; corta = [([(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])], None) for q in alta]          # alta: puertas que pasan del pano liso
            e = [(a, c.za)]+[p for q in dd if d2 and q not in alta for p in ((q[0], c.za), (q[0], q[3]), (q[1], q[3]), (q[1], c.za))]+[(b, c.za), (b, c.zb), (a, c.zb)]; enrasa(lambda q, w: C.cara(q, [X]*3, w), e, capas+corta, S, uv) if c.enrasado else C.panel(e, H, S, X, uv)
            for (x0, z0), (x1, z1) in zip(K[:ia], K[1:ia+1]):           # bajo, partido por las puertas y los bogies
                for u, w in restar(a, b, ([(q[0], q[1]) for q in dd if q[2] < z0+.02] if d2 else [])+(GP if z1 < c.zgap+.02 else [])): n = V((s*(z1-z0), 0, x0-x1)).normalized(); enrasa(lambda q, m: C.cara(q, [n]*3, m), [(u, z0), (w, z0), (w, z1)]+[p for q in sorted(dd, reverse=True) if d2 and u < q[0] and q[1] < w and z0+.02 <= q[2] < z1-.005 for p in ((q[1], z1), (q[1], q[2]), (q[0], q[2]), (q[0], z1))]+[(u, z1)], capas, S, uv) if c.enrasado else C.cara([S(u, z0), S(w, z0), S(w, z1), S(u, z1)], [n]*4, [uv(u, z0), uv(w, z0), uv(w, z1), uv(u, z1)])
            if c.enrasado and it > ib:                                  # de las ventanas al techo, con la normal suave de cada altura
                Q = np.array(K[ib:it+1], float); g = np.gradient(Q, axis=0); zq = Q[:, 1]
                for (x0, z0), (x1, z1) in zip(Q, Q[1:]): enrasa(lambda q, m: C.cara(q, [(s*np.interp(p.z, zq, g[:, 1]), 0, -np.interp(p.z, zq, g[:, 0])) for p in q], m), [(a, z0), (b, z0), (b, z1), (a, z1)], capas+corta, S, uv)
            elif it > ib: malla(C, [[(s*x, Y(d), z) for x, z in K[ib:it+1]] for d in (a, b)], lambda i, j, p: uv(p[1]+c.E1, p[2]))
            malla(C, [[(s*x, Y(d), z) for x, z in K[it:]] for d in np.linspace(a, b, 2)], lambda i, j, p: tex.uv_techo(p[1]+c.E1-a if k % 2 == 0 else b-p[1]-c.E1, des[it+j]))
        # ---- ventanas: junquillo y cristal; con cristal corrido, una banda oscura entre ellas
        for q in W:
            g = hv(q)
            if d2: marco(P, g, S, -.012, *((0, -.03, 0) if c.enrasado else (.014, -.03, .003)), c.marco); lamina(G, [S(d, z, -.003) for d, z in g], '$cristal', X)
            elif not c.enrasado: lamina(P, [S(d, z, .008) for d, z in g], 'vidrio', X)
        if c.banda and not c.enrasado:                                       # banda oscura de extremo a extremo, con las ventanas dentro
            o = .0016 if d2 else .005
            for a, b, z0, z1 in bandas: H = [rr((q[0]-.012, q[2]-.012), (q[1]+.012, q[3]+.012), c.r_ven, nr) for q in W if d2 and a < q[0] < b]; panel(P, rr((a, z0), (b, z1), c.r_banda, nr+1) if c.r_banda and d2 else [(a, z0), (b, z0), (b, z1), (a, z1)], H, lambda d, z: S(d, z, o), 'azul', X)
        if c.cristal_corrido:
            Q = sorted(q for q in W if q[1]-q[0] > .5)
            for q, r in zip(Q, Q[1:]):
                if r[0]-q[1] < c.cristal_corrido and abs(q[2]-r[2]) < .01: e = .012 if d2 else 0; o = .0015 if d2 else .006; lamina(P, [S(q[1]+e, q[2]+.004, o), S(r[0]-e, q[2]+.004, o), S(r[0]-e, q[3]-.004, o), S(q[1]+e, q[3]-.004, o)], 'azul', X)
        # ---- puertas: jambas, umbral, dintel y mando
        for q, p in zip(D, c.pu):
            zs = suelo_(c, p[0]); zz = [q[2]]+[z for _, z in K[:ia+1] if z > q[2]+.01]+([c.za] if q[2] < c.za else [])+[q[3]]; zz = sorted(set(zz))
            if d2:
                for d, o in ((q[0], 1), (q[1], -1)): canto(P, [S(d, z) for z in zz], s*.13, 'forro', (0, o, 0)) if not any(abs(d-v) < .01 for g in D if g != q for v in g[:2]) else None
                canto(P, [S(q[0], q[3]), S(q[1], q[3])], s*.13, 'forro', (0, 0, -1)); P.box(S(q[0], q[2]-.07, -.15), S(q[1], q[2]-.008, -.012), 'acero', 0); P.box((s*(xz(1.2)-.36), Y(q[0]), min(q[2], zs)-.06), (s*(xz(1.2)-.08), Y(q[1]), min(q[2]-.005, zs)), 'suelo', 0)
                if q[2] < zs-.1: P.box((s*(xz(1.2)-.62), Y(q[0]), zs-.05), (s*(xz(1.2)-.34), Y(q[1]), zs), 'suelo', 0); lamina(P, [(s*(xz(1.2)-.36), Y(q[0]), q[2]-.05), (s*(xz(1.2)-.36), Y(q[1]), q[2]-.05), (s*(xz(1.2)-.36), Y(q[1]), zs), (s*(xz(1.2)-.36), Y(q[0]), zs)], 'forro', X)
                P.box(S(q[0]-.06, q[3]+.05, -.01), S(q[1]+.06, q[3]+.062, .012), 'alu', 0); k = q[0]-.12 if (p[4] > 0) == (not any(abs(q[0]-g[1]) < .01 for g in D)) else q[1]+.12; P.box(S(k-.045, 1.62, -.01), S(k+.045, 1.80, .008), 'visor', .004 if d1 else 0); P.lathe(S(k, 1.71, .008), X, [(.026, 0), (.026, .006), (0, .008)], 12, 'verde')
            elif c.dibuja_puertas and not c.enrasado:
                for d in q[:2]: lamina(P, [S(d-.008, z, .004) for z in (c.za, q[3])]+[S(d+.008, z, .004) for z in (q[3], c.za)], 'negro', X)
                w = p[5] if len(p) > 5 else (p[1]*.55, 1.75, 2.75); lamina(P, [S(d, z, .007) for d, z in rr((p[0]-w[0], w[1]), (p[0]+w[0], w[2]), 0 if c.r_pu < .1 else c.r_pu*.9, 1)], 'vidrio', X)
        for k, d, z, lado in c.rotulos:
            if lado in (0, s) and not c.enrasado: r440.rotulo(P, k, S(d, z, (.0012 if d1 else .0024) if d2 else .007), der, V((s*(xz(z+.05)-xz(z-.05))*10, 0, 1)), X)
        # ---- fondo y mamparas de los bogies
        zl = K[0][1]; xl = K[0][0]
        for a, b in restar(c.ini if not c.morro else c.ini+.0, c.fin, GP): lamina(P, [S(a, zl), S(b, zl), (0, Y(b), zl), (0, Y(a), zl)], 'faldon', (0, 0, -1))
        if d2:
            for a, b in GP:
                a, b = max(a, c.ini if not c.morro else 0), min(b, c.fin)
                for d, o in ((a, 1), (b, -1)):
                    if not c.paredes and d in (c.ini, c.fin): continue
                    zz = [z for _, z in K if z < c.zgap]+[c.zgap]; e = d+o*.02 if c.enrasado and d in (c.ini, c.fin) else d; canto(P, [S(e, z) for z in zz], s*.12, 'negro', (0, o, 0)); lamina(P, [(0, Y(e), zl), S(e, zl), S(e, c.zgap), (0, Y(e), c.zgap)], 'negro', (0, o, 0))          # en el extremo, apartada de la chapa del testero
                canto(P, [S(a, c.zgap), S(b, c.zgap)], s*.12, 'negro', (0, 0, -1))
    d0 = c.ini if not c.morro else 0
    for a, b in GP: x = xz(c.zgap)-.02; lamina(P, [(-x, Y(max(a, d0)), c.zgap+.02), (x, Y(max(a, d0)), c.zgap+.02), (x, Y(min(b, c.fin)), c.zgap+.02), (-x, Y(min(b, c.fin)), c.zgap+.02)], 'negro', (0, 0, -1))
    # ---- testeros y fuelles
    kt = [q for q in K if c.paredes or q[1] > c.zgap-.01]; todo = kt+[(-x, z) for x, z in kt[-2::-1]]; w = xz(2.); mf = [(w-.32, .95), (w-.32, 2.75), (w-.42, 3.05), (w-.65, 3.25), (0, 3.30)]
    for e, d, en in ((-1, c.ini, 0.), (1, c.fin, c.L)):
        if e < 0 and c.morro or c.loco: continue
        C.panel(todo, [], lambda a, z: (a, Y(d), z), (0, e, 0), lambda a, z: tex.sw('visor')); fuelle(P, Y(d), Y(en), [(x, min(z, c.zt+.05)) for x, z in mf], c.onda)
    # ---- techo: cajas (d0, d1, semiancho, alto, color, rejilla)
    zr = lambda x: float(np.interp(abs(x), [q[0] for q in K[it:]][::-1], [q[1] for q in K[it:]][::-1]))
    for d0, d1_, w, z, col, rj in c.techos:
        P.box((-w, Y(d0), zr(w)-.06), (w, Y(d1_), z), col, .03 if d1 else 0)
        if d1 and rj:
            n = int((d1_-d0-.2)/rj)
            for k in range(n): y = Y(d0+.1+rj*(k+.5)); P.box((-w+.10, y-rj*.22, z-.004), (w-.10, y+rj*.22, z+.006), 'negro', 0)
    if c.extra: c.extra(NS(C=C, G=G, P=P, c=c, Y=Y, xz=xz, zr=zr))
def hoja(P, c, p, s):
    """hoja de puerta p del costado s, de abajo arriba siguiendo el perfil"""
    K = c.sec(0); xz = lambda z: float(np.interp(z, [q[1] for q in K], [q[0] for q in K])); S = lambda d, z, o=0.: V((s*(xz(z)-.002+o), d-c.E1, z)); X = (s, 0, 0); a, b = p[0]-p[1]+.006, p[0]+p[1]-.006; w = p[5] if len(p) > 5 else (p[1]*.55, 1.75, 2.75); nr = (5, 3, 1)[P.lv]; q = rr((p[0]-w[0], w[1]), (p[0]+w[0], w[2]), c.r_pu, nr); z0, z1 = p[2]+.006, p[3]-.006; za = max(c.za, z0); cx = [c.ini, *c.cortes, c.fin]; k = max(i for i, v in enumerate(cx) if v < p[0]); U = (lambda d, z: tex.uv_coche(d-cx[k] if k % 2 == 0 else cx[k+1]-d, z)); col = p[6] if len(p) > 6 else None
    e = [(a, za), (b, za), (b, z1), (a, z1)]; g = .016; negro = [([(x, z0), (y, z0), (y, z1), (x, z1)], 'negro') for x, y in ((a, a+g), (b-g, b))]+[([(a, y), (b, y), (b, z), (a, z)], 'negro') for y, z in ((z0, z0+g), (z1-g, z1))]; pega = lambda r, H: enrasa(lambda m, w: lamina(P, m, '#uv', X, w), r, negro+H, S, (lambda d, z: tex.sw(col)) if col else U)
    pega(e, [(r269.offpoly(q, .012), 'goma'), (q, None)]) if c.enrasado else panel(P, e, [q], S, col, X, None if col else U); panel(P, e, [q], lambda d, z: S(d, z, -.045), 'forro', (-s, 0, 0)); zz = sorted({z0, za, *(z for _, z in K if z0 < z < za)})
    for u, v in zip(zz, zz[1:]): r = [(a, u), (b, u), (b, v), (a, v)]; pega(r, []) if c.enrasado else lamina(P, [S(*g) for g in r], col or '#uv', X, None if col else [U(*g) for g in r]); lamina(P, [S(*g, -.045) for g in r], 'forro', (-s, 0, 0))
    for d, o in ((a, -1), (b, 1)):
        canto(P, [S(d, z) for z in zz+[z1]], s*.045, 'goma', (0, o, 0)); g = d-o*.016
        for u, v in zip(zz+[z1], zz[1:]+[z1]): lamina(P, [S(d, u, .0016), S(g, u, .0016), S(g, v, .0016), S(d, v, .0016)], 'negro', X) if v > u and not c.enrasado else None
    for z, h in ((z0, .016), (z1, -.016)) if not c.enrasado else (): lamina(P, [S(a, z, .0016), S(b, z, .0016), S(b, z+h, .0016), S(a, z+h, .0016)], 'negro', X)
    for z, o in ((z0, -1), (z1, 1)): canto(P, [S(a, z), S(b, z)], s*.045, 'goma', (0, 0, o))
    marco(P, q, S, -.012, *((0, -.03, 0) if c.enrasado else (.012, -.03, .004)), 'goma'); lamina(P, [S(d, z, -.004) for d, z in q], '$cristal', X)

# ================= INTERIOR =================
def interior(P, c):
    """forro, suelo, cielo raso, mamparas y butacas. filas: (d0, d1, n, xs, color, sentido, semiancho); mamparas: (d, medio paso, color); muebles: (caja a, caja b, color) con y como distancia"""
    d1 = P.lv == 0; Y = lambda d: d-c.E1; xi = lambda z: c.x(z)-.07; a, b = c.int0, c.fin-.05; zq = c.zb; hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), min(c.r_ven, (q[1]-q[0])*.3), (3, 1)[P.lv]); xc = xi(zq)-.30
    for s in (1, -1):
        S = lambda d, z: V((s*xi(z), Y(d), z)); D = sorted((p[0]-p[1], p[0]+p[1], min(p[3], zq-.01)) for p in c.pu if p[0] > a); pu = [q for d0, d1_, z in D for q in ((d0, suelo_(c, d0)), (d0, z), (d1_, z), (d1_, suelo_(c, d1_)))]; pu = sorted(pu+[(d, h) for d, h in ((c.bajo[0], c.zs), (c.bajo[0], c.bajo[2]), (c.bajo[1], c.bajo[2]), (c.bajo[1], c.zs))], key=lambda q: q[0]) if c.bajo else pu
        panel(P, [(a, c.zs)]+pu+[(b, c.zs), (b, zq), (a, zq)], [hv(q) for q in c.ven[0 if s > 0 else 1] if q[0] > a and q[2] > suelo_(c, q[0])], S, c.col_int, (-s, 0, 0)); lamina(P, [S(a, zq), S(b, zq), (s*xc, Y(b), c.zc), (s*xc, Y(a), c.zc)], c.col_int, (-s, 0, -1))
    x = xi(c.zs); B = c.bajo
    for a_, b_, h in ((a, B[0], c.zs), (B[0], B[1], B[2]), (B[1], b, c.zs)) if B else ((a, b, c.zs),): x_ = min(x, xi(h)); lamina(P, [(-x_, Y(a_), h), (x_, Y(a_), h), (x_, Y(b_), h), (-x_, Y(b_), h)], 'suelo', (0, 0, 1))
    for d, e in ((B[0], 1), (B[1], -1)) if B else (): lamina(P, [(-x, Y(d), B[2]), (x, Y(d), B[2]), (x, Y(d), c.zs), (-x, Y(d), c.zs)], 'forro', (0, e, 0)); [P.box((-.45, Y(d+e*.28*k), B[2]), (.45, Y(d+e*.28*(k+1)), c.zs-(c.zs-B[2])*(k+1)/3), 'suelo', 0) for k in range(2)]
    lamina(P, [(-xc, Y(a), c.zc), (xc, Y(a), c.zc), (xc, Y(b), c.zc), (-xc, Y(b), c.zc)], c.col_int, (0, 0, -1)); x = xi(2.0)
    def mampara(d, paso, col):
        for s in (1, -1): P.box((s*paso, Y(d)-.025, c.zs), (s*(x-(.03 if c.enrasado else .01)), Y(d)+.025, zq), col, 0)
        P.box((-xc, Y(d)-.02, zq-.02), (xc, Y(d)+.02, c.zc), col, 0); P.box((-paso, Y(d)-.02, c.zs+2.05), (paso, Y(d)+.02, zq), col, 0) if paso > .1 else None
    for d in (a+.03, b-.03): mampara(d, .001, c.col_int)
    for m in c.mamparas: mampara(*m)
    for d0, d1_, n, Xs, col, e, h in c.filas:
        p = (d1_-d0)/n; zs = suelo_(c, (d0+d1_)/2)
        if d1:
            P.box((-.09, Y(d0), c.zc-.03), (.09, Y(d1_), c.zc-.004), 'blanco', 0)
            for s in (1, -1): P.box((s*(x-.46), Y(d0), 2.62), (s*(x-.03), Y(d1_), 2.65), 'mampara', 0); P.tube([(s*(x-.46), Y(d0), 2.67), (s*(x-.46), Y(d1_), 2.67)], .012, 5, 'barra')
        for i in range(n):
            y = Y(d0+(i+.5)*p); g = e if e else (1 if i < n/2 else -1)
            for q in Xs if d1 else sorted({round(sum(z for z in Xs if (z > 0) == k)/max(1, sum((z > 0) == k for z in Xs)), 3) for k in (True, False)}):
                w = h if d1 else h*sum((z > 0) == (q > 0) for z in Xs); A, B = sorted((y+g*.24, y-g*.24)); E, F = sorted((y+g*.20, y+g*.31)); P.box((q-w, A, zs+.30), (q+w, B, zs+.45), col, .03 if d1 else 0); P.box((q-w, E, zs+.42), (q+w, F, zs+1.14), col, .03 if d1 else 0)
                if d1: P.box((q-w*.75, min(y+g*.185, y+g*.21), zs+.93), (q+w*.75, max(y+g*.185, y+g*.21), zs+1.12), 'cabecero', 0); P.box((q-w*.7, y-.10, zs), (q+w*.7, y+.10, zs+.31), 'mesa', 0)
    for q, r, col in c.muebles: P.box((q[0], Y(q[1]), q[2]), (r[0], Y(r[1]), r[2]), col, .02 if d1 else 0)
def puesto(P, c, d, zs, w=.95):
    """pupitre y asiento de conduccion a d metros de la punta"""
    if P.lv > 1: return
    Y = lambda q: q-c.E1; P.box((-w, Y(d), zs), (w, Y(d+.45), zs+.68), 'mesa', .04); P.box((-w*.9, Y(d-.05), zs+.68), (w*.9, Y(d+.40), zs+.78), 'mesa', .04); P.box((-.42, Y(d+.02), zs+.78), (.42, Y(d+.10), zs+.96), 'negro', .02)
    P.box((-.28, Y(d+.95), zs+.38), (.28, Y(d+1.45), zs+.52), 'asiento', .04); P.box((-.27, Y(d+1.40), zs+.50), (.27, Y(d+1.52), zs+1.18), 'asiento', .04); P.box((-.15, Y(d+1.40), zs+1.20), (.15, Y(d+1.50), zs+1.38), 'asiento', .04); P.cyl((0, Y(d+1.2), zs), (0, Y(d+1.2), zs+.38), .06, 10, 'negro')
    x = c.x(2.)-.10; f = c.int0 or d+2.2; D = [d-.3, f] if isinstance(c.morro, Testero) or not c.enrasado else np.linspace(d-.3, f, 9); X = [min(x, float(c.morro(*c.morro.param([('z', q, zs)]).T)[0, 0])-.08) if len(D) > 2 and q < c.morro.D else x for q in D]; lamina(P, [(-a, Y(q), zs) for a, q in zip(X, D)]+[(a, Y(q), zs) for a, q in zip(X[::-1], D[::-1])], 'suelo', (0, 0, 1)); P.box((-w*.95, Y(f)-.06, zs-.3), (w*.95, Y(f)-.02, c.zc-.2), 'interior', 0)

# ================= BOGIE =================
def bogie(P, emp, r, motor=False, aire=True, disco=False, largo=.62, faldon=None):
    """bogie moderno: bastidor en H, brazos guia con muelle sobre cada caja, balon de aire o muelles en el centro, amortiguador de lazo y, si es motor, motores y reductoras. Origen en el pivote, sobre el carril; el extremo exterior mira a -Y"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; h = emp/2; bv = .012 if d1 else 0; B, A = 'bastidor', 'amort'
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-h-.35, r+.24), (-h-.35, r+.38), (-.70, r+.38), (-.45, r+.18), (.45, r+.18), (.70, r+.38), (h+.35, r+.38), (h+.35, r+.24), (.74, r+.20), (.50, r), (-.50, r), (-.74, r+.20)], 'x', s*.98, s*1.14, B, bv)
        for e in (1, -1):
            y = e*h; P.prism([(y-e*largo, r-.02), (y-e*(largo-.04), r+.10), (y-e*.17, r+.16), (y+e*.18, r+.13), (y+e*.18, r-.16), (y-e*.16, r-.17), (y-e*.40, r-.08)], 'x', s*1.0, s*1.15, B, bv); P.lathe((s*1.15, y, r), X, [(.13, 0), (.13, .05), (.10, .07), (.05, .075), (0, .08)], 18, 'cofre')
            q = lambda z: V((s*1.07, y+e*.02, z))
            if d1: P.coil(q(r+.14), q(r+.40), .105, .021, 3.4, 'muelle', seg=10, n=5); P.cyl(q(r+.14), q(r+.40), .06, 8, 'negro'); [P.bolt((s*1.225, y+.085*cos(a*pi/3), r+.085*sin(a*pi/3)), X, .011, 'acero') for a in range(6)]; P.tube([(s*1.23, y, r), (s*1.26, y-e*.12, r+.14), (s*1.16, y-e*.35, r+.34)], .010, 5, 'cable', bend=.05)
            else: P.cyl(q(r+.14), q(r+.40), .11, 10, 'muelle')
            P.box((s*.99, y-.15, r+.38), (s*1.15, y+.17, r+.44), B, bv)
            if d2: P.cyl((s*1.20, y+e*.24, r-.06), (s*1.20, y+e*.24, r+.20), .036, 9, A); P.cyl((s*1.20, y+e*.24, r+.20), (s*1.20, y+e*.24, r+.38), .022, 7, 'acero')
        if aire: P.lathe((s*1.03, 0, r+.18), (0, 0, 1), [(.20, 0), (.24, .03), (.265, .12), (.24, .22), (.22, .26), (0, .27)], 20, 'goma')
        else:
            for y in (-.20, .20):
                q = lambda z: V((s*1.03, y, z)); P.coil(q(r+.18), q(r+.52), .125, .024, 3.6, 'muelle', seg=11, n=6) if d1 else P.cyl(q(r+.18), q(r+.52), .14, 11, 'muelle')
                if d1: P.cyl(q(r+.18), q(r+.52), .07, 9, 'negro')
        if d2:
            P.cyl((s*1.27, -.62, r+.34), (s*1.27, -.12, r+.34), .05, 12, A); P.cyl((s*1.27, -.12, r+.34), (s*1.27, .22, r+.34), .030, 8, 'acero'); P.box((s*1.08, -.70, r+.26), (s*1.30, -.58, r+.42), B, .01 if d1 else 0); P.prism([(.18, r+.55), (.46, r+.55), (.40, r+.26), (.22, r+.26)], 'x', s*1.22, s*1.31, 'cofre', .008 if d1 else 0)
            P.viga((s*1.19, -h+.30, r-.12), (s*1.19, -h+.30, r+.26), .04, .03, X, B, 0); P.box((s*1.14, .50, r+.20), (s*1.155, .70, r+.34), 'visor', 0)
    P.box((-1.02, -.30, r+.05), (1.02, .30, r+.24), B, bv); P.cyl((0, 0, r+.24), (0, 0, r+.46), .16, 14, 'hierro')
    for e in (1, -1):
        if motor: P.cyl((-.38, e*(h-.52), r+.02), (.40, e*(h-.52), r+.02), .26, 18, 'cofre', bev=.03 if d1 else 0); P.box((.42, min(e*(h-.60), e*(h+.16)), r-.20), (.62, max(e*(h-.60), e*(h+.16)), r+.22), 'cofre', .04 if d1 else 0)
        elif d2: [P.box((x-.09, min(e*(h-.36), e*(h-.22)), r-.10), (x+.09, max(e*(h-.36), e*(h-.22)), r+.14), 'cofre', 0) for x in (-.42, .42)]
        P.box((-.98, min(e*(h+.30), e*(h+.36)), r+.25), (.98, max(e*(h+.30), e*(h+.36)), r+.36), B, 0) if d2 else None

# ================= MONTAJE =================
def montar(U, c, lv):
    """U: la unidad (NS con nombre, sal, atlas). Devuelve la coleccion con las piezas del coche c"""
    tex.L = tex.RECT[c.lado] if hasattr(tex, 'RECT') else tex.L; sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link; d2 = lv < 2
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4, **k): P = P3(lv); P.M = M; fn(P, *a, **k); return objeto(P, n)
    root = vacio(U.nombre if c.loco else f'{U.nombre}_{c.t}', 2); P = P3(lv); G = P3(lv); C = Casco()
    if c.morro: pon_morro(C, G, P, c, c.morro, c.vidrios, c.morro_zona); puesto(P, c, c.mando, c.zcab, c.mando_an) if c.mando else None
    if c.loco:                                                          # locomotora: el otro frente es el mismo, girado
        C.M = P.M = G.M = Matrix.Rotation(pi, 4, 'Z'); pon_morro(C, G, P, c, c.morro, c.vidrios, c.morro_zona); puesto(P, c, c.mando, c.zcab, c.mando_an) if c.mando else None; C.M = P.M = G.M = I4
    caja(C, G, P, c)
    if d2 and c.int0 is not None: interior(P, c)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); cj = bpy.data.objects.new('Caja', me); link(cj); det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []; cu = {}
    for p in sorted(c.pu, key=lambda p: p[0]) if d2 else ():
        for s in (1, -1): L = 'izq' if s > 0 else 'der'; q = 1 if p[4] < 0 else 2; k = cu[L, q] = cu.get((L, q), 0)+1; hojas.append((pieza(f'Puertas_{L}_{q}'+(f'_{k}' if k > 1 else ''), hoja, c, p, s), s, p[4], L))
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -c.E1), (2, c.E2)): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, c.ze); e.parent = root
    ejes = []; b0 = e0 = None; r_ = c.radio; r440.RR.update(X=r_, M=r_)
    for i in c.bogies:
        fb = c.bogie[i-1] if isinstance(c.bogie, tuple) else c.bogie; b0 = None if isinstance(c.bogie, tuple) else b0; em = de(c.emp, i); b = copia(f'Bogie_{i}', b0) if b0 else pieza(f'Bogie_{i}', fb, M=Matrix.Translation((0, 0, -r_))); b0 = b0 or b; b.location = (0, c.piv[i-1], r_); b.rotation_euler = (0, 0, 0 if i == 1 else pi); b.parent = root; g = 1 if i == 1 else -1
        for j, y in ((i, 0.),) if c.unico else [(k+1 if i == 1 else 2*len(c.ejes)-k, v) for k, v in enumerate(c.ejes)] if c.ejes else ((2*i-1, -em/2*g), (2*i, em/2*g)): e = copia(f'Eje_{j}', e0) if e0 else pieza(f'Eje_{j}', c.eje or (lambda P: r440.eje(P, 'M' if c.motor else 'X'))); e0 = e0 or e; e.parent = b; e.location = (0, y, 0); ejes.append((e, g))
    pan = []; q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))] if c.pantos else []
    for i, (d, z, giro, toma) in enumerate(c.pantos, 1):                # d: eje del codo de abajo; giro: el codo mira hacia atras; toma: se deja subido
        rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', f'_{i}_'), o) for o in q0]; rz.location = (0, d-c.E1+(1 if giro else -1)*r269.YPB, z-r269.ALTO); rz.rotation_euler = (0, 0, pi if giro else 0); a, lo, up, hd = q
        a.parent = lo.parent = rz; up.parent = lo; hd.parent = up; lo.location = (0, r269.YPB, r269.ZP); up.location = (0, r269.L1, 0); hd.location = (0, -r269.L2, 0); pan.append((lo, up, hd))
        for o, g in zip((lo, up, hd), r269.giros(math.radians(24 if toma else 3))): o.rotation_euler = g
    objs = [o for o in bpy.data.objects if o not in antes]; bpy.context.view_layer.update(); oclusion(objs, cr)
    for d in [det]+[h[0] for h in hojas]:                               # chapas de muchos lados: un solo tono; rotulos, limpios
        a = d.data.color_attributes['AO'].data; uvd = d.data.uv_layers[0].data
        for p in d.data.polygons:
            q = uvd[p.loop_indices[0]].uv
            if tex.es_rotulo(q.x, q.y): [setattr(a[i], 'color', (1, 1, 1, 1)) for i in p.loop_indices]
            elif len(p.vertices) > 4 and p.area > .1: m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices); [setattr(a[i], 'color', (m, m, m, 1)) for i in p.loop_indices]
    for o in [cj]+[h[0] for h in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))
    if lv == 0:
        sc.render.fps = 30; sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
        for e, g in ejes: pista(e, 'Ruedas_avance', 'rotation_euler', [(f, (g*2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k, L in hojas: pista(o, f'Puertas_{L}_abrir', 'location', [(f, (s*c.sale*sm((f-1)/14), k*c.corre*sm((f-10)/51), 0)) for f in range(1, 62, 2)])
        for k in range(len(pan)):
            fr = [[], [], []]
            for f in range(1, 122, 6):
                w = (f-1)/120; w = w*w*(3-2*w)
                for L, g in zip(fr, r269.giros(math.radians(3+28*w))): L.append((f, g))
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', 'rotation_euler', L)
    col = bpy.data.collections.new(f'{c.t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{c.t} LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if v > 300}, flush=True); return col
def generar(U, coches, arg=()):
    """exporta los GLB de los coches (todos, o los que diga arg) en los niveles pedidos (LODn)"""
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); ns = dict(vars(r440), SAL=U.sal); exec(inspect.getsource(r440.materiales).replace("'T_440_", f"'{tex.base}_").replace('M_440', 'M_'+U.nombre), ns); ns['materiales'](); solo = [c for c in coches if c.t in arg] or coches; nv = [int(a[3]) for a in arg if a.startswith('LOD')] or [0, 1, 2]
    for lv in (0, 1, 2):
        if lv: [i.scale(i.size[0]//2, i.size[1]//2) for i in bpy.data.images]
        for c in solo if lv in nv else ():
            k = montar(U, c, lv); [o.select_set(o.name in k.objects) for o in bpy.data.objects]
            bpy.ops.export_scene.gltf(filepath=f'{U.sal}/{U.nombre}{"" if c.loco else "_"+c.t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False); [bpy.data.objects.remove(o) for o in list(k.objects)]; print('s', round(time.time()-t0, 1), flush=True)

# ================= COMPROBACION =================
def cotas(o): p = np.array([o.matrix_world @ v.co for v in o.data.vertices]); return np.c_[p.min(0), p.max(0)]
def sin_chapa(c, k):
    """en un coche enrasado, parte del costado (de 0 a 1) en la que se ve el forro de dentro porque falta la chapa de fuera. Mira entre el morro y la cola, a las alturas del pano liso; el cristal no cuenta"""
    from mathutils.bvhtree import BVHTree
    v, f, vi = [], [], []; peor = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('_')[0] in ('Caja', 'Detalles', 'Cristales', 'Puertas'): b = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; o.data.calc_loop_triangles(); f += [tuple(b+i for i in t.vertices) for t in o.data.loop_triangles]; vi += [o.name[:2] == 'Cr']*len(o.data.loop_triangles)
    T = BVHTree.FromPolygons(v, f); ds = np.arange(c.ini+.4, c.fin-.3, .06)
    for s in (1, -1):
        for z in np.arange(c.za+.04, c.zb, .15):
            x = []
            for d in ds:
                h = T.ray_cast(V((s*9, d-c.E1, z)), V((-s, 0, 0)))
                while h[0] is not None and h[1].x*s <= 0: h = T.ray_cast(h[0]-V((s*1e-4, 0, 0)), V((-s, 0, 0)))
                x.append(99 if h[0] is None or vi[h[2]] else abs(h[0].x))
            peor = max(peor, float((np.array(x) < np.interp(z, *zip(*[(q[1], q[0]) for q in c.sec(k)]))-.025).mean()))
    return peor
def verificar(U, coches, ficha, ancho, alto, maximo=((120000, 40000, 9000), (70000, 22000, 6000)), hueco=(0, .9), tol=.02):
    """reimporta los GLB, los compara con la ficha y con los datos del coche, y forma las composiciones"""
    F = json.load(open(f'{RAIZ}/datos/{ficha}.json', encoding='utf-8')); C = F['coches']; assert set(C) == {c.t for c in coches}, 'coches de la ficha'; imp = lambda t, k: (bpy.ops.import_scene.gltf(filepath=f'{U.sal}/{U.nombre}_{t}_LOD{k}.glb'), bpy.context.view_layer.update())
    for c in coches:
        f = C[c.t]; assert abs(f['longitud_m']-c.L) < .002 and abs(f['enganche_1_m']-c.E1) < .001 and abs(f['enganche_2_m']-c.E2) < .001 and abs(f['distancia_pivotes_m']-(c.piv[1]-c.piv[0])) < .001 and f['radio_rueda_m'] == c.radio and f['motor'] == c.motor and f['cabina'] == bool(c.morro) and f.get('bogies', [1, 2]) == list(c.bogies), 'ficha de '+c.t
        for k in (0, 1, 2):
            bpy.ops.wm.read_factory_settings(use_empty=True); imp(c.t, k); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; co = {}
            for o in O:
                if o.type != 'MESH' or o.name.startswith('Ico'): continue
                o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); co[o.name] = cotas(o)
            an, al = (v(c) if callable(v) else v for v in (ancho, alto)); cj, det = co['Caja'+q], co['Detalles'+q]; pis = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}; print(f'{c.t} LOD{k}: {n} triangulos, caja {cj[1, 1]-cj[1, 0]:.3f} x {cj[0, 1]-cj[0, 0]:.3f} m, techo a {cj[2, 1]:.3f}, {os.path.getsize(f"{U.sal}/{U.nombre}_{c.t}_LOD{k}.glb")/1e6:.1f} MB, {sorted(pis)}', flush=True)
            assert n <= maximo[0 if c.motor or c.morro else 1][k], 'demasiados triangulos'; assert f'{U.nombre}_{c.t}{q}' in O, 'raiz'; assert abs(cj[0, 1]-cj[0, 0]-an) < tol and abs(cj[2, 1]-al) < tol and max(det[0, 1], -det[0, 0]) < an/2+.09, 'medidas'; assert min(cj[1, 0], det[1, 0]) > -c.E1-.01 and max(cj[1, 1], det[1, 1]) < c.E2+.01, 'algo se sale del coche'
            assert not c.enrasado or sin_chapa(c, k) < .02, 'falta chapa en el costado'
            assert {i for i in (1, 2) if f'Bogie_{i}{q}' in O} == set(c.bogies), 'bogies'
            for i in c.bogies:
                b = O[f'Bogie_{i}{q}']; assert abs(b.matrix_world.translation.y-c.piv[i-1]) < .001, 'pivotes'
                for j, s in ((i, 0),) if c.unico else ((2*i-1, -1), (2*i, 1)): e = O[f'Eje_{j}{q}']; w = e.matrix_world.translation; assert e.parent == b and abs(w.z-c.radio) < .001 and abs(w.y-c.piv[i-1]-s*(de(c.emp, i) or 0)/2) < .001 and abs(co[e.name][2, 0]+.0285) < (.01, .012, .025)[k], 'ejes'
            for i, y in ((1, -c.E1), (2, c.E2)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-y) < .001 and abs(e.z-c.ze) < .001, 'enganches'
            hojas = [o for o in co if o.startswith('Puertas')]; assert len(hojas) == (2*len(c.pu) if k < 2 else 0), 'puertas'; assert all(f'Pantografo_{i}{q}' in O for i in range(1, len(c.pantos)+1)), 'pantografos'
            for i, p in enumerate(c.pantos, 1): z = co[f'Panto_{i}_mesilla{q}'][2, 1]; assert (4.9 < z < 5.9) if p[3] else (z < 4.75), f'pose del pantografo {z:.2f}'
            if k == 0:
                assert pis == ({'Ruedas_avance'} if c.bogies else set())|({'Puertas_izq_abrir', 'Puertas_der_abrir'} if c.pu else set())|{f'Pantografo_{i}_subir' for i in range(1, len(c.pantos)+1)}, 'animaciones'
                for o in O:
                    if o.animation_data: o.animation_data.action = None; [(setattr(p, 'mute', not o.name.startswith('Puertas')), setattr(p, 'is_solo', False)) for p in o.animation_data.nla_tracks]
                z = {(g, o): cotas(O[o]) for g in (1, 61) for _ in [bpy.context.scene.frame_set(g)] for o in hojas}
                for o in hojas: a, b = z[1, o], z[61, o]; s = 1 if 'izq' in o else -1; g = -1 if o.split('_')[2] == '1' else 1; assert abs(b[1, 0]-a[1, 0]-g*c.corre) < .003 and abs(b[0, 0]-a[0, 0]-s*c.sale) < .003, 'recorrido de las puertas'
    for m in F['composiciones']:
        bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; ca = []; bg = 0
        for p in m['coches']:
            f = C[p['coche']]; a, b = f['enganche_1_m'], f['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); imp(p['coche'], 2); nu = [o for o in bpy.data.objects if o not in antes]; r = next(o for o in nu if o.parent is None and o.name.startswith(U.nombre)); r.rotation_mode = 'XYZ'; r.location.y = y+a; r.rotation_euler = (0, 0, pi if p['girado'] else 0); bpy.context.view_layer.update(); q = np.vstack([cotas(o)[1] for o in nu if o.name.split('_')[0] == 'Caja']); ca.append((q.min(), q.max())); bg += sum(o.name.startswith('Bogie') for o in nu); y += a+b
        hu = [q[0]-p[1] for p, q in zip(ca, ca[1:])]; print(m['nombre'], round(y, 3), 'm; huecos', [round(float(h), 2) for h in hu], ';', bg, 'bogies'); assert abs(y-m['longitud_m']) < .002 and all(hueco[0] < h < hueco[1] for h in hu), 'composicion'; assert abs(sum(C[p['coche']]['masa_t'] for p in m['coches'])-m['masa_t']) < .05 and sum(C[p['coche']]['plazas'] for p in m['coches']) == m['plazas'], 'masa o plazas'
    print('CORRECTO')
def ficha(U, coches, ruta, datos, info, comps):
    """escribe la ficha. info: {coche: (nombre, masa, plazas)}; comps: [(nombre, [(coche, girado)...])]"""
    C = {}
    for c in coches: n, m, p = info[c.t]; C[c.t] = dict(nombre=n, motor=c.motor, cabina=bool(c.morro), masa_t=m, plazas=p, longitud_m=round(c.L, 3), distancia_pivotes_m=round(c.piv[1]-c.piv[0], 3), radio_rueda_m=c.radio, enganche_1_m=round(c.E1, 4), enganche_2_m=round(c.E2, 4), **({'bogies': list(c.bogies)} if len(c.bogies) < 2 or datos.get('articulada') else {}), **({'ejes_por_bogie': 1} if c.unico else {}), **({'pantografos': True} if c.pantos else {}), modelo=f'{U.carpeta}/{U.nombre}_{c.t}')
    no = datos.pop('notas'); d = dict(datos, coches=C, composiciones=[dict(nombre=n, coches=[dict(coche=k, girado=bool(g)) for k, g in L], longitud_m=round(sum(C[k]['longitud_m'] for k, _ in L), 3), masa_t=round(sum(C[k]['masa_t'] for k, _ in L), 1), plazas=sum(C[k]['plazas'] for k, _ in L)) for n, L in comps], notas=no); open(f'{RAIZ}/datos/{ruta}.json', 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2)+'\n')

# ================= VISTAS =================
def vistas(U, coches, VISTAS, arg):
    """VISTAS: {nombre: (camara, punto, focal o ancho ortografico si es menor de 60 y la vista empieza por 'o_', resolucion, [(coche, girado)...], abiertas)}. La punta del primer coche queda en y = 0"""
    r = cargar('r252', RAIZ+'/modelos/locomotoras/renfe_252/fuente/render.py'); K = {c.t: c for c in coches}; rap = 'rapido' in arg; niv = next((a for a in arg if a.startswith('LOD')), 'LOD0'); r.DEST = U.sal
    for v in [a for a in arg if a in VISTAS] or VISTAS:
        p, t, fl, res, tren, ab = VISTAS[v]; bpy.ops.wm.read_factory_settings(use_empty=True); y = 0
        for k, g in tren:
            c = K[k]; a, b = (c.E2, c.E1) if g else (c.E1, c.E2); n = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{U.sal}/{U.nombre}{"" if c.loco else "_"+k}_{niv}.glb'); e = bpy.data.objects.new('sitio', None); bpy.context.scene.collection.objects.link(e); e.location.y = y+a; e.rotation_euler.z = pi if g else 0; y += a+b
            for o in [o for o in bpy.data.objects if o not in n and o != e]:
                if o.parent is None: o.parent = e
                if o.name.startswith('Icosphere'): o.hide_render = True
                if o.animation_data: o.animation_data.action = None; [setattr(q, 'mute', True) for q in o.animation_data.nla_tracks]
                if ab and o.name.startswith('Puertas'): s = 1 if 'izq' in o.name else -1; o.location = (s*c.sale, (-1 if o.name.split('_')[2][0] == '1' else 1)*c.corre, 0)
        r.V = {}; r.shoot('x', []); s = bpy.context.scene; s.cycles.samples = 10 if rap else 40; q = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, q); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler(); q.clip_end = 800
        if v.startswith('o_'): q.type = 'ORTHO'; q.ortho_scale = fl
        else: q.lens = fl
        s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 65 if rap else 100; s.camera = ob; s.render.filepath = f'{U.sal}/{"" if niv == "LOD0" else niv+"_"}{v}.jpg'; bpy.ops.render.render(write_still=True)
