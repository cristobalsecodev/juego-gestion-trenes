"""Superficie del morro de la motriz del 106: secciones de superelipse que van cambiando desde la punta hasta la seccion de la caja.
Ajustada a siluetas, tornillos y juntas medidos en seis fotos con la camara reconstruida. Coordenadas (x, d, z), con d desde la punta hacia atras.
Se recorre con (u, v): u, metros a lo largo de la chapa desde la punta; v, de 0 (canto bajo) a 1 (eje, arriba)."""
import numpy as np
from scipy.interpolate import PchipInterpolator as I, RectBivariateSpline
DF = 5.97                                            # aqui acaba el morro y empieza la seccion constante
KD = np.array([0, .04, .12, .28, .55, 1, 1.6, 2.2, 3, 4, 5, 6.])
Q = np.array([[0.77, 0.985, 1.21, 1.405, 1.596, 1.876, 2.243, 2.516, 2.883, 3.345, 3.678, 3.763],
              [0.69, 0.65, 0.568, 0.52, 0.488, 0.47, 0.445, 0.431, 0.431, 0.42, 0.409, 0.412],
              [0, 0.205, 0.38, 0.675, 0.861, 1.057, 1.225, 1.335, 1.403, 1.507, 1.484, 1.484],
              [0.73, 0.66, 0.6, 0.62, 0.72, 0.78, 1.28, 1.671, 2.275, 2.474, 2.06, 1.597],
              [2.3, 2.3, 2.4, 2.689, 3.578, 4.253, 3.55, 3.522, 3.393, 3.532, 3.961, 4.965],
              [2.661, 2.712, 2.779, 2.926, 3.188, 3.691, 4.727, 5.262, 5.187, 4.903, 4.944, 5.485]])          # alto, bajo, semiancho, altura del punto mas ancho y exponentes de arriba y de abajo
SEC = np.array([(.95, .42), (1.25, .50), (1.42, .72), (1.475, 1.0), (1.478, 1.6), (1.478, 2.3), (1.475, 2.85), (1.455, 3.08), (1.40, 3.30), (1.30, 3.46), (1.10, 3.60), (.80, 3.70), (.40, 3.765), (0, 3.78)])          # caja: (x, z)
XB = .80                                             # la chapa se corta por abajo a esta fraccion del semiancho
def _largo(p): return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
def _remuestra(p, n): s = _largo(p); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, j]) for j in range(p.shape[1])], 1)
_f = [I(np.sqrt(KD), q) for q in Q]; NV = 161; _ks = _largo(SEC); _c = np.linspace(0, _ks[-1], 1200); CAJA = _remuestra(np.stack([I(_ks, SEC[:, 0])(_c), I(_ks, SEC[:, 1])(_c)], 1), NV)
def _seccion(d):
    t, b, w, z0, nu, nl = [float(g(np.sqrt(d))) for g in _f]; a = np.linspace(-np.pi/2, np.pi/2, 4001); c, s = np.maximum(np.cos(a), 0), np.sin(a); e = np.where(s > 0, 2/nu, 2/nl); w = max(w, .002)
    p = np.stack([w*c**e, np.where(s > 0, z0+(t-z0)*np.abs(s)**e, z0-(z0-b)*np.abs(s)**e)], 1); i = np.argmax(p[:, 0] >= XB*w) if d > .001 else 0; p = _remuestra(p[i:], NV); k = np.clip((d-4.2)/(DF-4.2), 0, 1); k = k*k*(3-2*k); return p*(1-k)+CAJA*k
_d = DF*np.linspace(0, 1, 181)**2.2; _G = np.array([np.c_[s[:, 0], np.full(NV, d), s[:, 1]] for d, s in ((d, _seccion(d)) for d in _d)]); _u = _largo(np.array([g[int(NV*.62)] for g in _G])); LU = _u[-1]
for g in _G: g[:, 0] *= min(1, CAJA[:, 0].max()/g[:, 0].max())          # el ajuste se abombaba 2 cm por lado sobre la anchura publicada
LV = float(_ks[-1])                                  # desarrollo de media seccion de la caja
_s = [RectBivariateSpline(_u, np.linspace(0, 1, NV), _G[..., j], kx=2, ky=2, s=0) for j in range(3)]
def S(u, v):
    """puntos (n, 3) de la chapa"""
    u, v = np.clip(np.asarray(u, float), 0, LU), np.clip(np.asarray(v, float), 0, 1); q = np.stack([s(u, v, grid=False) for s in _s], -1); q[..., 0] = np.where(v >= 1, 0, np.maximum(q[..., 0], 0)); return q
def N(u, v, e=.012):
    """normales hacia fuera"""
    u, v = np.clip(np.asarray(u, float), .03, LU), np.asarray(v, float); a = S(u+e, v)-S(u-e, v); w0, w1 = np.clip(v-e/2, 0, 1), np.clip(v+e/2, 0, 1); b = S(u, w1)-S(u, w0); n = np.cross(a, b); n[..., 0] = np.where(v >= .9999, 0, n[..., 0]); return n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def largo_v(v): return np.asarray(v)*LV
_gu, _gv = np.meshgrid(np.linspace(0, LU, 420), np.linspace(0, 1, 260), indexing='ij'); _gp = S(_gu.ravel(), _gv.ravel()); _arbol = None
def uv_de(d, z, x=None):
    """(u, v) del punto de la chapa que tiene esa distancia y altura (y x, si se da)"""
    global _arbol
    if _arbol is None: from scipy.spatial import cKDTree; _arbol = [cKDTree(_gp[:, 1:]), cKDTree(_gp)]
    q = np.stack(np.broadcast_arrays(*[np.asarray(a, float) for a in ((d, z) if x is None else (x, d, z))]), -1); i = _arbol[0 if x is None else 1].query(q)[1]; return np.stack([_gu.ravel()[i], _gv.ravel()[i]], -1)

# ---- lineas trazadas en las fotos, en (u, v)
SP = lambda *q: np.array(q, float)
LIN = {
 'mascara': SP((1.405, 1), (1.405, .90), (1.42, .83), (1.46, .77), (1.55, .715), (1.72, .69), (1.96, .675), (2.2, .669), (2.5, .670), (2.86, .684), (3.3, .696), (3.8, .715), (4.4, .729), (5.0, .735), (5.6, .727), (6.05, .726), (6.40, .755), (6.66, .82), (6.80, .90), (6.84, 1)),
 'franja': SP((1.80, .686), (2.0, .664), (2.2, .651), (2.5, .649), (2.86, .660), (3.3, .667), (3.8, .668), (4.5, .667), (5.2, .667), (5.8, .673), (6.2, .681), (6.8, .692), (7.06, .693)),
 'tapa': SP((1.15, 0), (1.15, .25), (1.145, .5), (1.15, .75), (1.15, 1)),
 'junta': SP((3.10, 1), (3.01, .90), (2.94, .80), (2.875, .70), (2.86, .66), (2.885, .60), (2.875, .555), (2.85, .50), (2.845, .40), (2.855, .30), (2.855, .12), (2.93, .055), (3.12, 0)),
 'oscuro': SP((5.95, .10), (5.69, .136), (5.16, .185), (4.48, .318), (4.22, .379), (3.83, .473), (3.49, .587), (3.40, .614), (3.24, .675)),
 'negra': SP((2.86, .305), (3.83, .2465), (4.81, .218), (5.9, .229), (7.06, .262)),
 'labio': SP((3.115, 1), (3.12, .955), (3.09, .88), (3.095, .82), (3.18, .78), (3.46, .772), (4.03, .768), (4.6, .775), (5.05, .80), (5.30, .85), (5.38, .92), (5.39, 1)),
 'faro': SP((2.31, .640), (2.27, .650), (2.14, .657), (1.96, .676), (1.79, .688), (1.66, .686), (1.54, .668), (1.42, .659), (1.28, .650), (1.235, .630), (1.235, .597), (1.32, .535), (1.43, .507), (1.62, .487), (1.80, .482), (1.93, .486), (2.03, .510), (2.15, .545), (2.26, .585), (2.32, .618)),
 'altoplaca': SP((2.235, 1), (2.215, .955), (2.225, .918), (2.27, .897), (2.34, .892), (2.55, .896), (2.72, .897), (2.83, .905), (2.885, .925), (2.90, .96), (2.90, 1)),
 'alto': SP((2.31, 1), (2.31, .958), (2.34, .941), (2.42, .935), (2.70, .929), (2.775, .935), (2.805, .955), (2.81, 1)),
 'rejilla': SP((1.45, 1), (1.45, .90), (1.47, .875), (1.53, .866), (1.75, .862), (1.92, .860), (1.985, .870), (2.0, .885), (2.01, 1)),
 'luna': SP((3.44, 1), (3.455, .955), (3.42, .895), (3.42, .870), (3.47, .858), (3.85, .8515), (4.32, .853), (4.77, .857), (4.99, .868), (5.09, .895), (5.155, .945), (5.17, 1)),
 'cinta': SP((2.76, .612), (2.55, .608), (2.47, .599), (2.462, .588), (2.49, .555), (2.48, .520), (2.45, .46), (2.45, .35), (2.455, .235), (2.48, .128), (2.52, .110), (2.60, .107), (2.73, .106), (2.79, .116), (2.78, .173), (2.775, .29), (2.775, .42), (2.78, .52), (2.795, .57), (2.785, .602)),
 'panel': SP((2.45, .480), (2.33, .474), (2.06, .467), (1.70, .455), (1.665, .443), (1.66, .35), (1.67, .27), (1.71, .252), (2.45, .196)),
 'cajita': SP((2.27, .375), (1.84, .418), (1.80, .410), (1.795, .310), (1.83, .298), (2.23, .262), (2.28, .272), (2.30, .36)),
 'trampilla': SP((3.73, .243), (3.63, .243), (3.61, .232), (3.61, .195), (3.64, .182), (3.80, .177), (3.835, .188), (3.835, .228)),
 'registro': SP((4.29, .145), (4.12, .150), (3.99, .141), (3.72, .117), (2.86, .150)),
 'puerta': SP((6.44, .2869), (6.44, .4586), (6.46, .625), (6.45, .6485), (6.40, .660), (6.085, .6565), (5.80, .639), (5.755, .60), (5.755, .54), (5.755, .30), (5.755, .2705), (5.80, .2675)),
 'vierteaguas': SP((6.626, .6735), (6.122, .6695), (5.786, .651)),
 'bajo_paso': SP((7.06, .1735), (6.4, .158), (5.7, .124), (5.2, .105), (4.70, .104), (4.60, .101), (4.52, .072), (4.51, .035), (4.55, 0))}
TOR = {'cinta': SP((2.764, .598), (2.768, .554), (2.495, .588), (2.753, .510), (2.505, .531), (2.742, .456), (2.488, .475), (2.748, .400), (2.482, .418), (2.753, .346), (2.488, .359), (2.754, .287), (2.493, .302), (2.754, .233), (2.494, .245), (2.76, .177), (2.499, .186), (2.765, .122), (2.507, .128)),
 'panel': SP((2.423, .469), (2.186, .457), (1.948, .448), (1.706, .436), (2.417, .382), (2.421, .295), (1.699, .351), (2.426, .208), (2.186, .222), (1.948, .241), (1.714, .265)),
 'bajo': SP((4.15, .041), (3.67, .023), (3.01, .055), (3.55, .06)), 'mascara': SP((1.952, .868), (1.95, .955), (1.497, .885), (1.50, .955), (2.762, .912), (2.306, .905), (3.72, .807), (3.62, .8075), (3.27, .81), (3.20, .812)), 'caja': SP((2.155, .353), (1.919, .380))}
CERRADAS = ('faro', 'cinta', 'panel', 'cajita', 'trampilla', 'puerta'); ESQUINA = ('panel', 'vierteaguas', 'negra')
def linea(k, paso=.04):
    """linea k remuestreada, suave; (n, 2) en (u, v)"""
    p = LIN[k]; c = k in CERRADAS; m = np.array([1, LV]); q = p*m
    if k in ESQUINA: L = _largo(np.vstack([q, q[:1]]) if c else q); q2 = np.vstack([q, q[:1]]) if c else q; t = np.linspace(0, L[-1], max(3, int(L[-1]/paso))+1); r = np.c_[np.interp(t, L, q2[:, 0]), np.interp(t, L, q2[:, 1])]; return (r[:-1] if c else r)/m
    if c: q = np.vstack([q[-3:], q, q[:4]]); L = _largo(q); a, b = L[3], L[-4]
    else: L = _largo(q); a, b = 0, L[-1]
    t = np.linspace(a, b, max(4, int((b-a)/paso))+1); r = np.c_[I(L, q[:, 0])(t), I(L, q[:, 1])(t)]/m; return r[:-1] if c else r

def encoge(p, e):
    """mete e metros el contorno cerrado p, en (u, v)"""
    q = p*[1, LV]; g = np.roll(q, -1, 0)-np.roll(q, 1, 0); g /= np.linalg.norm(g, axis=1, keepdims=True); a = np.sum(q[:, 0]*np.roll(q[:, 1], -1)-q[:, 1]*np.roll(q[:, 0], -1)); n = np.c_[-g[:, 1], g[:, 0]]*np.sign(a); return (q+n*e)/[1, LV]
def dentro(q, x, y):
    """puntos dentro del poligono q"""
    x, y = np.asarray(x, float), np.asarray(y, float); r = np.zeros(x.shape, bool)
    for (a, b), (c, d) in zip(q, np.roll(q, -1, 0)):
        k = (b > y) != (d > y); r ^= k & (x < (c-a)*(y-b)/np.where(d == b, 1e-12, d-b)+a)
    return r
def malla(ext, zonas, puntos=(), rayas=()):
    """triangula el contorno 'ext' (n, 2) con los contornos 'zonas' y las lineas abiertas 'rayas' como aristas, y 'puntos' sueltos. Devuelve puntos, triangulos y, de cada uno, la ultima zona que lo contiene (o -1)"""
    from mathutils.geometry import delaunay_2d_cdt
    from scipy.spatial import cKDTree
    B = [np.asarray(ext, float), *[np.asarray(z, float) for z in zonas]]; g = np.asarray(puntos, float).reshape(-1, 2)
    if len(g):
        lo = np.vstack([x+(np.roll(x, -1, 0)-x)*t for x in B for t in (0, .25, .5, .75)]); r = cKDTree(g).query(g, 2)[0][:, 1] if len(g) > 1 else np.ones(1); g = g[dentro(B[0], *g.T)]; g = g[cKDTree(lo).query(g)[0] > .4*np.median(r)] if len(g) else g
    V, E, i = [], [], 0
    for x in B: n = len(x); E += [(i+j, i+(j+1) % n) for j in range(n)]; V.append(x); i += n
    for x in rayas: x = np.asarray(x, float); n = len(x); E += [(i+j, i+j+1) for j in range(n-1)]; V.append(x); i += n
    V.append(g); v, _, f, *_ = delaunay_2d_cdt([tuple(map(float, x)) for x in np.vstack(V)], E, [], 0, 1e-6); v = np.array([tuple(x) for x in v]); f = np.array([t for t in f if len(t) == 3]); c = v[f].mean(1); f = f[dentro(B[0], *c.T)]; c = v[f].mean(1); t = np.full(len(f), -1)
    for i, x in enumerate(B[1:]): t[dentro(x, *c.T)] = i
    return v, f, t
