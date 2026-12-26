"""La envolvente aerodinamica de la A4: una sola superficie, de la punta a la cabina, descrita por estaciones.
Cada estacion es una curva de media seccion con cinco nudos: C (en el eje), K (el hombro, que en la punta es el borde de la puerta), S (el flanco), V (donde empieza a abrirse) y E (el canto de la plataforma). En la punta las estaciones van inclinadas, porque la chapa de la puerta lo esta; de la chimenea hacia atras son planos a distancia constante.
Distancias d desde el plano de topes delantero; x, semiancho; z, altura sobre el carril."""
import numpy as np
from scipy.interpolate import PchipInterpolator as pchip
tab = lambda *q: (lambda a: pchip(a[:, 0], a[:, 1]))(np.array(q, float))
FIN = 12.10                                                              # donde la envolvente llega a la cabina
canto = tab((.437, 1.217), (.568, 1.45), (.745, 1.62), (.91, 1.70), (1.19, 1.755), (1.67, 1.825), (2.19, 1.896), (2.78, 1.95), (3.34, 1.978), (4.2, 2.0), (5.2, 1.998), (6.2, 1.97), (7.03, 1.937), (7.8, 1.885), (8.8, 1.818), (9.8, 1.74), (10.87, 1.636), (11.78, 1.496), (12.63, 1.38), (13.27, 1.28), (13.71, 1.255), (13.95, 1.25))          # borde de la plataforma, que baja en arco hacia la cabina
vuelo = tab((.43, 1.10), (.60, 1.13), (.80, 1.19), (1.05, 1.25), (1.4, 1.285), (1.8, 1.30), (14, 1.30))
cumbre = tab((1.84, 3.24), (2.1, 3.375), (2.6, 3.58), (3.1, 3.745), (3.7, 3.865), (4.3, 3.91), (5.05, 3.935), (5.8, 3.95), (6.6, 3.96), (12.2, 3.96))
ancho = tab((2.0, .915), (2.6, .945), (3.2, .975), (4., .995), (5.8, 1.02), (7., 1.03), (9.5, 1.04), (12.2, 1.03))
centro = tab((2.0, 2.76), (2.6, 2.80), (3.2, 2.855), (4., 2.90), (5.8, 2.925), (12.2, 2.925))
grado = tab((2.0, 3.4), (2.6, 2.6), (3.2, 2.2), (4., 2.), (12.2, 2.))          # 2 es un circulo; mas alto, mas cuadrado
u = lambda *p: np.array(p, float)/np.linalg.norm(p)
def _fila(C, K, S, V, E, tK=None, tS=None, tV=None, tE=None, a=1.04):
    """nudos (x, d, z) y tangentes de una estacion"""
    P = np.array([C, K, S, V, E], float); c = np.linalg.norm(np.diff(P, axis=0), axis=1); T = np.zeros((5, 3)); T[0] = (1, 0, 0)
    for i, t in ((1, tK), (2, tS), (3, tV), (4, tE)):
        if t is not None: T[i] = u(*t)
        elif i < 4: q = (P[i]-P[i-1])/c[i-1]**2+(P[i+1]-P[i])/c[i]**2; T[i] = q/np.linalg.norm(q)
        else: T[i] = u(*(P[4]-P[3]-T[3]*c[3]*.5))
    return P, T*a, c
def _atras(d):
    """estacion a distancia constante: hombro redondo y falda concava hasta el canto"""
    W, zc, zt, n = float(ancho(d)), float(centro(d)), float(cumbre(d)), float(grado(d)); H = zt-zc; k = .5**(1/n); xe, ze = float(vuelo(d)), float(canto(d)); f = np.clip((d-10.9)/(FIN-10.9), 0, 1); f = f*f*(3-2*f); g = np.clip((d-9.6)/(FIN-9.6), 0, 1); g = g*g*(3-2*g)          # f, g: el flanco se abre hasta el ancho de la cabina
    S = (W+(1.285-W)*f, d, zc-.02*f); v = W-.055*np.clip((d-3.)/4, .25, 1); V = (v+(1.29-v)*g**1.5, d, ze+.27-.02*f); tV = (.05*(1-g), 0, -1)
    return _fila((0, d, zt), (W*k+.10*f, d, zc+H*k-.03*f), S, V, (xe, d, ze), (W, 0, -H), (.001, 0, -1), tV, (1, 0, -.18-6*g**2))
PUNTA = [  # C, K, S, V, E
    _fila((0, .520, .800), (.50, .545, .800), (.72, .570, .795), (.92, .60, .790), (1.075, .66, .785)),
    _fila((0, .400, .900), (.50, .430, .900), (.72, .435, .890), (.94, .455, .885), (1.09, .52, .880)),
    _fila((0, .352, 1.080), (.52, .385, 1.080), (.72, .390, 1.060), (.95, .400, 1.050), (1.10, .455, 1.030)),
    _fila((0, .385, 1.260), (.54, .425, 1.260), (.73, .440, 1.230), (.95, .420, 1.200), (1.105, .437, 1.217)),
    _fila((0, .450, 1.500), (.562, .490, 1.500), (.72, .535, 1.440), (.92, .520, 1.350), (1.115, .500, 1.340)),
    _fila((0, .540, 1.730), (.586, .575, 1.730), (.71, .640, 1.645), (.84, .640, 1.530), (1.130, .590, 1.480), (1, .15, -.30)),
    _fila((0, .814, 2.153), (.638, .850, 2.153), (.765, .960, 2.02), (.82, .980, 1.890), (1.205, .860, 1.680), (1, .25, -.45), (.10, .05, -1), (.35, -.05, -1), (1, -.3, -.25)),
    _fila((0, 1.250, 2.680), (.705, 1.325, 2.670), (.845, 1.440, 2.44), (.895, 1.420, 2.120), (1.270, 1.300, 1.774), (1, .25, -.55), (.06, .03, -1), (.10, -.03, -1), (1, -.2, -.22)),
    _fila((0, 1.713, 3.190), (.772, 1.841, 3.168), (.905, 1.930, 2.80), (.945, 1.880, 2.250), (1.299, 1.780, 1.841), (1, .20, -.75), (.03, .01, -1), (.05, -.02, -1), (1, -.1, -.2))]
DS = [2.15, 2.6, 3.1, 3.7, 4.4, 5.2, 6.2, 7.2, 8.2, 9.2, 10.2, 10.9, 11.2, 11.5, 11.8, FIN]; FILAS = PUNTA+[_atras(d) for d in DS]; NP = len(PUNTA)
s_ = np.r_[0, np.cumsum([np.mean([np.linalg.norm(b[0][i]-a[0][i]) for i in (0, 1, 4)]) for a, b in zip(FILAS, FILAS[1:])])]          # parametro a lo largo
_P = pchip(s_, np.array([f[0] for f in FILAS]), axis=0); _T = pchip(s_, np.array([f[1] for f in FILAS]), axis=0); _c = pchip(s_, np.array([f[2] for f in FILAS]), axis=0)
def punto(s, t):
    """(x, d, z) en la estacion s y t de 0 (eje) a 4 (canto)"""
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); P, T, c = _P(s), _T(s), _c(s); i = np.clip(t.astype(int), 0, 3); h = (t-i)[..., None]; g = lambda A, k: np.take_along_axis(A, (i+k)[..., None, None].repeat(3, -1), -2)[..., 0, :]; q = np.take_along_axis(c, i[..., None], -1); h2, h3 = h*h, h*h*h
    return g(P, 0)*(2*h3-3*h2+1)+g(T, 0)*q*(h3-2*h2+h)+g(P, 1)*(3*h2-2*h3)+g(T, 1)*q*(h3-h2)
def normal(s, t, e=2e-3):
    s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float)); a = punto(np.clip(s+e, 0, s_[-1]), t)-punto(np.clip(s-e, 0, s_[-1]), t); b = punto(s, np.clip(t+e, 0, 4))-punto(s, np.clip(t-e, 0, 4)); n = np.cross(b, a); return n/np.linalg.norm(n, axis=-1, keepdims=True)
S_D = pchip(np.r_[[f[0][0][1] for f in FILAS[NP-1:]]], s_[NP-1:])          # s de la estacion que pasa por d (de la chimenea hacia atras)
def en(d, z, a=0., b=3.999):
    """(s, t) del punto del flanco a distancia d y altura z"""
    s = np.interp(d, [f[0][2][1] for f in FILAS[2:]], s_[2:]); t = 1.8
    for _ in range(30):
        q = punto(s, t); e = 1e-3; js = (punto(min(s+e, s_[-1]), t)-punto(s-e, t)); js = js/(min(s+e, s_[-1])-s+e); jt = (punto(s, min(t+e, 4))-punto(s, max(t-e, 0)))/(min(t+e, 4)-max(t-e, 0)); r = np.array([d-q[1], z-q[2]]); J = np.array([[js[1], jt[1]], [js[2], jt[2]]]); w = np.linalg.lstsq(J, r, rcond=1e-6)[0]; s = float(np.clip(s+np.clip(w[0], -.3, .3), 0, s_[-1])); t = float(np.clip(t+np.clip(w[1], -.3, .3), a, b))
        if np.abs(r).max() < 1e-5: break
    return s, t
RIBETE = [(3.80, 3.868), (3.48, 3.78), (3.10, 3.64), (2.78, 3.48), (2.45, 3.30), (2.20, 3.13), (2.01, 2.98), (1.87, 2.83), (1.77, 2.68), (1.68, 2.55), (1.62, 2.42), (1.60, 2.31), (1.65, 2.18), (1.75, 2.10), (1.90, 2.055), (2.15, 2.03), (2.60, 2.018), (3.20, 2.015), (3.90, 2.022)]          # filete que separa el negro de la punta del azul, de arriba abajo
BANDAS = (3.90, 5.31, 6.74, 8.10, 9.48)
def largo(s, t, n=60):
    """desarrollo desde el eje hasta t en la estacion s"""
    q = punto(np.full(n, float(s)), np.linspace(0, t, n)); return float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
