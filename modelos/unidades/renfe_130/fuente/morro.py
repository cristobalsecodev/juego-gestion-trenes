"""Forma del morro del Talgo 250 «Patito»: siete panos que comparten aristas, medidos en seis fotografias con la camara reconstruida (ver README).
Coordenadas: x, distancia a la punta (d) y altura sobre el carril, en metros. Medio morro, con x >= 0. Cada pano es una rejilla densa de puntos que se malla sobre su proyeccion:
costados (d, z), tapa del enganche (x, z) y capo, parabrisas y labio (x, d)."""
import numpy as np
from scipy.interpolate import PchipInterpolator, LinearNDInterpolator, NearestNDInterpolator
# ---- aristas
AR = {'quilla': [(1.02, .55, 1.31), (1.07, .70, 1.325), (1.14, .90, 1.36), (1.23, 1.2, 1.42), (1.31, 1.5, 1.495), (1.37, 1.8, 1.60), (1.41, 2.1, 1.705), (1.45, 2.4, 1.80), (1.48, 2.70, 1.89)],
      'junta': [(1.48, 2.70, 1.89), (1.48, 3.1, 2.085), (1.48, 3.6, 2.34), (1.48, 4.1, 2.655), (1.48, 4.6, 3.015), (1.48, 5.07, 3.34)],                        # la junta negra entre la cabina y el costado
      'capo': [(.58, .525, 1.494), (.665, .95, 1.665), (.75, 1.4, 1.835), (.845, 1.85, 2.01), (.95, 2.40, 2.24)],
      'pilar': [(.95, 2.40, 2.24), (.955, 2.8, 2.475), (.96, 3.2, 2.745), (.965, 3.7, 3.125), (.98, 4.25, 3.53), (1.05, 4.76, 3.765), (1.13, 5.12, 3.815), (1.19, 5.42, 3.83)],
      'cierre': [(1.48, 5.07, 3.34), (1.3169, 5.37, 3.6155), (1.19, 5.42, 3.83)],              # borde trasero de la cabina
      'visera': [(0, 2.33, 2.333), (.42, 2.35, 2.313), (.77, 2.387, 2.268), (.95, 2.40, 2.24)], 'hombro': [(.95, 2.40, 2.24), (1.20, 2.50, 2.09), (1.48, 2.70, 1.89)],          # junta del capo con la cabina
      'tapa': [(0, .44, 1.52), (.30, .465, 1.515), (.58, .525, 1.494)], 'tapa2': [(.58, .525, 1.494), (.80, .545, 1.41), (1.02, .55, 1.31)],
      'labio': [(0, .015, 1.235), (.20, .065, 1.238), (.35, .15, 1.245), (.52, .245, 1.253), (.70, .345, 1.268), (.86, .445, 1.288), (1.02, .55, 1.31)],
      'boca': [(0, .40, .56), (.24, .43, .565), (.48, .478, .615), (.715, .515, .745), (.90, .54, .935), (.985, .55, 1.13), (1.02, .55, 1.31)],
      'bajo': [(.55, .49, .645), (.74, .80, .585), (.96, 1.35, .565), (1.23, 2.0, .575), (1.45, 2.70, .613)], 'testero': [(1.45, 2.70, .613), (1.475, 2.70, .95), (1.48, 2.70, 1.10), (1.48, 2.70, 1.62), (1.48, 2.70, 1.89)],
      'media': [(0, .07, 1.34), (.25, .15, 1.367), (.45, .33, 1.438), (.58, .525, 1.494)]}          # quiebro de la media luna en el labio
def arista(k, n):
    """n puntos de la arista, a intervalos iguales de cuerda"""
    p = np.array(AR[k], float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; f = PchipInterpolator(s/s[-1], p); t = np.linspace(0, 1, 400); q = f(t); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return f(np.interp(np.linspace(0, L[-1], n), L, t))
def coons(b, t, l, r):
    """superficie entre cuatro aristas: b y t van de delante a atras; l y r, de abajo arriba"""
    n, m = len(b), len(l); u, v = np.linspace(0, 1, n)[:, None, None], np.linspace(0, 1, m)[None, :, None]; b, t, l, r = b[:, None], t[:, None], l[None], r[None]
    return (1-v)*b+v*t+(1-u)*l+u*r-((1-u)*(1-v)*b[0, 0]+(1-u)*v*t[0, 0]+u*(1-v)*b[-1, 0]+u*v*t[-1, 0])
class Pano:
    """superficie densa S (n, m, 3), proyectada sobre los ejes ej; fu: hacia fuera"""
    def __init__(s, S, ej, fu):
        s.S, s.ej = S, ej; a, b = np.gradient(S, axis=0), np.gradient(S, axis=1); n = np.cross(a, b); l = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(l > 1e-10, n/np.maximum(l, 1e-10), 0); n *= np.where((n@np.array(fu)) < 0, -1, 1)[..., None]
        ok = l[..., 0].ravel() > 1e-10; q = S.reshape(-1, 3); a = q[:, ej]; a = a+np.random.default_rng(1).normal(0, 1e-7, a.shape); s.f = LinearNDInterpolator(a[ok], np.c_[q, n.reshape(-1, 3)][ok]); s.g = NearestNDInterpolator(a[ok], np.c_[q, n.reshape(-1, 3)][ok])
    def __call__(s, a, b):
        """punto y normal en la proyeccion (a, b)"""
        q = s.f(a, b); m = np.isnan(q[..., 0]); q[m] = s.g(np.asarray(a)[m], np.asarray(b)[m]); n = q[..., 3:]; return q[..., :3], n/np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
def _tapa():
    n, m = 121, 61; x = 1.02*np.sin(np.linspace(0, np.pi/2, n)); la, bo = [arista(k, 400) for k in ('labio', 'boca')]; S = np.zeros((n, m, 3))
    for i, a in enumerate(x): z1, d1 = [np.interp(a, la[:, 0], la[:, k]) for k in (2, 1)]; z0, d0 = [np.interp(a, bo[:, 0], bo[:, k]) for k in (2, 1)]; w = np.linspace(0, 1, m); S[i] = np.c_[np.full(m, a), d1+(d0-d1)*(1-np.sqrt(np.clip(1-w**3, 0, 1)))-.012*np.sin(np.pi*w)*(1-(a/1.02)**2), z1+(z0-z1)*w]
    return S
def _cabina():
    """parabrisas y techo de la cabina: d desde la junta del capo hasta el cierre; perfil del eje y del pilar, con bombeo parabolico entre ambos"""
    ej = PchipInterpolator((2.33, 2.6, 3.04, 3.6, 4.2, 4.53, 4.76, 5.1, 5.42), (2.333, 2.485, 2.745, 3.145, 3.55, 3.735, 3.835, 3.945, 4.0)); pi_ = np.array(AR['pilar']); xk, zk = [PchipInterpolator(pi_[:, 1], pi_[:, k]) for k in (0, 2)]; vi = arista('visera', 300); S = np.zeros((61, 121, 3))
    for i, u in enumerate(np.linspace(0, 1, 61)):
        for j, v in enumerate(np.linspace(0, 1, 121)): d0 = np.interp(u*.95, vi[:, 0], vi[:, 1]); d = d0+(5.42-d0)*v; dk = max(d, 2.40); de = 2.33+(d-d0)*(5.42-2.33)/(5.42-d0); S[i, j] = (u*xk(dk), d, ej(de)-(ej(de)-zk(2.40+(d-d0)*(5.42-2.40)/(5.42-d0)))*u**1.7)
    return S
L_ = np.linspace(0, 1, 101); _r = lambda a, b: a[:, None]*(1-L_[None, :, None])+b[:, None]*L_[None, :, None]
PANOS = {'morro': Pano(coons(arista('quilla', 101), arista('capo', 101), arista('tapa2', 61)[::-1], arista('hombro', 61)[::-1]), [1, 2], (1, 0, .5)), 'luna': Pano(coons(arista('junta', 101), arista('pilar', 101), arista('hombro', 61)[::-1], arista('cierre', 61)), [1, 2], (1, 0, .5))}
def _boca2(n):
    """la parte de la boca que toca el costado, de abajo arriba"""
    q = arista('boca', 600); q = q[q[:, 0] >= .53]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return np.array([np.interp(np.linspace(0, s[-1], n), s, q[:, k]) for k in range(3)]).T
AR['bajo'][0] = tuple(_boca2(3)[0])
PANOS['costado'] = Pano(coons(arista('bajo', 101), arista('quilla', 101), _boca2(61), arista('testero', 61)), [1, 2], (1, 0, 0))
PANOS['tapa'] = Pano(_tapa(), [0, 2], (0, -1, 0)); PANOS['cabina'] = Pano(_cabina(), [0, 1], (0, -.5, 1))
def _capo():
    a, b = arista('tapa', 61), arista('visera', 61); c = arista('capo', 101); S = np.zeros((61, 101, 3))
    for j, v in enumerate(np.linspace(0, 1, 101)): k = c[j]; e = a[0]*(1-v)+b[0]*v; u = np.linspace(0, 1, 61); p0, p1 = a-(a[0]*(1-u[:, None])+a[-1]*u[:, None]), b-(b[0]*(1-u[:, None])+b[-1]*u[:, None]); S[:, j] = e*(1-u[:, None])+k*u[:, None]+p0*(1-v)+p1*v+np.c_[0*u, 0*u, .02*u*(1-u)*np.sin(np.pi*v)]
    return S
PANOS['capo'] = Pano(_capo(), [0, 1], (0, -.5, 1))
PANOS['luna_labio'] = Pano(_r(arista('media', 101), arista('tapa', 101)), [0, 1], (0, -.5, 1))
def _labio():
    m = np.vstack([arista('media', 80), arista('tapa2', 60)[1:]]); la = arista('labio', 400); x = m[:, 0]; a = np.array([np.interp(x, la[:, 0], la[:, k]) for k in range(3)]).T; return _r(a, m)
PANOS['labio'] = Pano(_labio(), [0, 1], (0, -.5, 1))
# ---- lineas dibujadas y huecos, como puntos (x, d, z) de su pano
LIN = {'faro': [(.742, .835, 1.566), (.854, 1.264, 1.707), (.898, 1.557, 1.825), (.944, 1.785, 1.915), (1.09, 1.995, 1.922), (1.225, 2.19, 1.91), (1.305, 2.13, 1.815), (1.355, 1.995, 1.71), (1.35, 1.84, 1.635), (1.285, 1.655, 1.594), (1.12, 1.37, 1.575), (.93, 1.06, 1.562)],
       'ventana': [(1.055, 4.32, 3.452), (1.20, 4.57, 3.39), (1.38, 4.795, 3.265), (1.425, 4.75, 3.185), (1.435, 4.61, 3.07), (1.365, 4.19, 2.875), (1.235, 3.69, 2.72), (1.065, 3.29, 2.68), (1.025, 3.245, 2.70), (1.035, 3.60, 2.95), (1.045, 3.98, 3.225)],
       'parabrisas': [(0, 3.03, 2.73), (.35, 3.05, 2.73), (.62, 3.09, 2.728), (.672, 3.14, 2.755), (.745, 4.13, 3.47), (.70, 4.205, 3.52), (.40, 4.27, 3.55), (0, 4.30, 3.60)], 'luz': [(0, 4.37, 3.65), (.40, 4.34, 3.62), (.70, 4.27, 3.565), (.745, 4.33, 3.585), (.735, 4.87, 3.84), (.68, 4.935, 3.865), (.40, 4.90, 3.87), (0, 4.88, 3.87)],
       'gris': [(0, 2.375, 2.35), (.20, 2.39, 2.353), (.45, 2.45, 2.36), (.64, 2.525, 2.375), (.80, 2.60, 2.38), (.955, 2.675, 2.395)], 'gris2': [(.955, 2.675, 2.395), (1.08, 2.96, 2.445), (1.20, 3.32, 2.52), (1.30, 3.65, 2.61), (1.39, 4.0, 2.71), (1.455, 4.47, 2.96), (1.48, 4.95, 3.255)],
       'ovalo': [(0, 2.455, 2.40), (.23, 2.49, 2.41), (.46, 2.61, 2.45), (.60, 2.80, 2.54), (.70, 3.05, 2.69), (.775, 3.40, 2.93), (.80, 3.90, 3.29), (.815, 4.5, 3.66), (.79, 5.0, 3.87), (.70, 5.2, 3.92)], 'rejilla': [(-.433, 2.20, 2.246), (.433, 2.20, 2.246), (.43, 1.60, 1.97), (-.43, 1.60, 1.97)],
       'trampilla': [(1.433, 2.29, 1.70), (1.443, 2.36, 1.655), (1.436, 2.37, 1.27), (1.429, 2.325, 1.252), (1.361, 1.88, 1.252), (1.360, 1.853, 1.285), (1.377, 1.845, 1.52), (1.385, 1.895, 1.55)], 'registro': [(1.462, 2.668, 1.86), (1.444, 2.426, 1.77), (1.411, 2.45, .92), (1.419, 2.51, .892), (1.455, 2.695, .892)]}
def suaviza(p, c, n=2):
    """redondea los quiebros de una linea medida (Chaikin)"""
    p = np.array(p, float)
    for _ in range(n): a = p if c else p[:-1]; b = np.roll(p, -1, 0) if c else p[1:]; q = np.stack([.75*a+.25*b, .25*a+.75*b], 1).reshape(-1, 3); p = q if c else np.vstack([p[:1], q[1:-1], p[-1:]])
    return p
CERRADAS = ('faro', 'ventana', 'trampilla'); DE = {'faro': 'morro', 'ventana': 'luna', 'parabrisas': 'cabina', 'luz': 'cabina', 'gris': 'cabina', 'gris2': 'luna', 'ovalo': 'cabina', 'trampilla': 'costado', 'registro': 'costado', 'rejilla': 'capo'}
def linea(k, paso=.03):
    """puntos de la linea sobre su pano, separados unos 'paso' metros"""
    c = k in CERRADAS; p = np.array(LIN[k], float)
    if k == 'faro': p = np.vstack([p[:1], suaviza(p, False)[1:-1], p[-1:]])          # punta delantera viva
    elif k not in ('rejilla', 'registro'): p = suaviza(p, c)
    q = np.vstack([p, p[:1]]) if c else p; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(4, int(round(s[-1]/paso))); t = np.linspace(0, s[-1], n+1)[:-1 if c else None]; q = np.array([np.interp(t, s, q[:, j]) for j in range(3)]).T
    if k == 'faro': q[0] = LIN[k][0]
    P = PANOS[DE[k]]; return P(q[:, P.ej[0]], q[:, P.ej[1]])
def dentro(P, u, v):
    """que puntos (u, v) caen en el poligono P"""
    r = np.zeros(np.shape(u), bool)
    for (a, b), (c, d) in zip(P, np.roll(P, -1, 0)): r ^= ((b > v) != (d > v)) & (u < (c-a)*(v-b)/np.where(d == b, 1e-12, d-b)+a)
    return r
def malla(k, bordes, polis, h):
    """triangula el pano k: contorno 'bordes' (n, 3), que no se toca, y poligonos 'polis' [(n, 3)...]; h: paso de la rejilla. Devuelve puntos, normales, triangulos y poligono de cada uno (o -1)"""
    from mathutils.geometry import delaunay_2d_cdt
    from scipy.spatial import cKDTree
    P = PANOS[k]; a, b = P.ej; q = bordes[:, P.ej]; g = np.array(np.meshgrid(np.arange(q[:, 0].min()+h*.5, q[:, 0].max(), h), np.arange(q[:, 1].min()+h*.5, q[:, 1].max(), h))).reshape(2, -1).T; g = g[dentro(q, g[:, 0], g[:, 1])]; ps = [p[:, P.ej] for p in polis]
    lo = [np.vstack([x+(np.roll(x, -1, 0)-x)*t for t in (0, .25, .5, .75)]) for x in [q, *ps]]; g = g[cKDTree(np.vstack(lo)).query(g)[0] > .45*h] if len(g) else g
    V = [q, *ps, g]; E = []; i = 0
    for x in V[:-1]: n = len(x); E += [(i+j, i+(j+1) % n) for j in range(n)]; i += n
    v, _, f, orig, *_ = delaunay_2d_cdt([tuple(map(float, x)) for x in np.vstack(V)], E, [], 0, 1e-7); v = np.array([tuple(x) for x in v]); p, N = P(v[:, 0], v[:, 1])
    for i, o in enumerate(orig):
        o = [j for j in o if j < len(q)]
        if o: p[i] = bordes[o[0]]
    f = np.array([t for t in f if len(t) == 3]); c = v[f].mean(1); f = f[dentro(q, c[:, 0], c[:, 1])]; c = v[f].mean(1); t = np.full(len(f), -1)
    for i, x in enumerate(ps): t[dentro(x, c[:, 0], c[:, 1])] = i
    return p, N, f, t
for i, (x, d, z) in enumerate(LIN['rejilla']): z = PANOS['capo'](np.array([abs(x)]), np.array([d]))[0][0][2]; LIN['rejilla'][i] = (x, d, float(z))          # sobre la chapa
