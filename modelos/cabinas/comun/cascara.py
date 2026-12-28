"""Paredes, techo y suelo de una cabina: se ajustan por dentro a la caja del tren y dejan los huecos de sus ventanas."""
import math, numpy as np, shapely
from mathutils import Vector as V
from mathutils.geometry import delaunay_2d_cdt
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.prepared import prep
from scipy.ndimage import median_filter, gaussian_filter
pi = math.pi; GR = .07                                                                  # grueso de la pared
K = 1.25                                                                                # escala del angulo en el plano (u = angulo * K)

class Cascara:
    """Superficie r(angulo, altura) alrededor de un eje vertical en (0, cy). Angulo 0 = delante (-Y), positivo hacia +X."""
    def __init__(s, ext, ven, zs, zt, yb, planta=None, estrecha=None, xw=None):
        s.zs, s.zt, s.yb, s.planta = zs, zt, yb, planta; s.ven = ven; s.estrecha = estrecha
        s.adentro = [[p-w.n*.05 for p in _densa(w.lazo, .05)] for w in ven]; frente = [w for w in ven if w.n.y < -.35]
        s.yf = min(p.y for w, L in zip(ven, s.adentro) if w in frente for p in L)
        s.cy = (s.yf+yb)/2 if planta or yb-s.yf < 3 else yb-1.35
        if not planta: s.cy = min(max(s.cy, max(w.hi.y for w in frente)+.30), yb-.25)         # el eje, por detras de todo el parabrisas
        plano = max(.8, max(w.n.z for w in frente)+.05)                                     # mas tumbado que esto ya es techo
        s.TH = np.linspace(-pi, pi, 721); s.Z = np.linspace(zs, zt, max(8, round((zt-zs)/.035))); R = np.zeros((len(s.Z), len(s.TH)))
        lados = [abs(w.c.x) for w in ven if abs(w.n.x) > .9]; s.xw = xw or (min(lados)-.06 if lados else 1.35)
        if planta:
            for i, z in enumerate(s.Z):
                g = Polygon([(x*s._k(z), y) for x, y in planta]+[(-x*s._k(z), y) for x, y in planta[::-1]]); R[i] = [_rayo(g, s.cy, t) for t in s.TH]
            s.U = R.copy()
        else:
            for i, z in enumerate(s.Z):
                for j, t in enumerate(s.TH):
                    d = V((math.sin(t), -math.cos(t), 0)); h = ext.piel.ray_cast(V((0, s.cy, z))+d*9, -d, 9); lim = s.xw/max(abs(d.x), 1e-4)
                    p = h[0]; malo = p is None or d.y > 0 and abs(p.x) < s.xw*.75 or 9-h[3] < .30                       # hacia atras solo valen los costados: lo demas es la sala de maquinas
                    R[i, j] = R[i-1, j] if i and d.y < .2 and (malo or h[1].z > plano) else lim if malo else 9-h[3]-min(.22, GR/max(.25, abs(h[1].dot(d))))
            R = gaussian_filter(median_filter(R, (5, 7), mode='nearest'), (1.2, 2.), mode='nearest'); s.U = R
            c = np.cos(s.TH); lf = np.where(c > .02, (s.cy-s.yf)/np.maximum(c, .02), 99); lb = np.where(c < -.02, (yb-s.cy)/np.maximum(-c, .02), 99); R = np.minimum(np.minimum(R, lf), lb)
        s.R = np.maximum(s._pega(R), .2)
    def _pega(s, R):
        """alrededor de cada ventana la pared sigue el plano del cristal: asi el marco asienta y no se cuela lo que lleve la chapa por fuera"""
        TT, ZZ = np.meshgrid(s.TH, s.Z); pts = shapely.points(TT*K, ZZ); num = np.zeros_like(R); den = np.zeros_like(R); W = np.zeros_like(R)
        for w, L in zip(s.ven, s.adentro):
            q = np.array(L); a = np.arctan2(q[:, 0], s.cy-q[:, 1])*K; g = Polygon(np.c_[a, q[:, 2]]).buffer(0); e = np.clip(1-(shapely.distance(g, pts)-.04)/.11, 0, 1); e = e*e*(3-2*e); k = e > 0
            if not k.any(): continue
            t, z = TT[k], ZZ[k]; n = np.array(w.n); d = np.c_[np.sin(t), -np.cos(t), 0*t]; c = np.argmin((t[:, None]*K-a)**2+(z[:, None]-q[:, 2])**2, 1); dn = d @ n
            r = np.einsum('ij,j->i', q[c]-np.c_[0*t, 0*t+s.cy, z], n)/np.maximum(dn, .1); v = e[k]*(dn > .2)*np.clip((r-R[k]+.40)/.10, 0, 1)*np.clip((.09-r+R[k])/.07, 0, 1); num[k] += v*r; den[k] += v; W[k] = np.maximum(W[k], v)
        return np.where(den > 0, W*num/np.maximum(den, 1e-9)+(1-W)*R, R)
    def _k(s, z): return 1 if not s.estrecha else float(np.interp(z, *zip(*s.estrecha)))
    def r(s, t, z, T=None):
        T = s.R if T is None else T; a = (t+pi)/(2*pi)*(len(s.TH)-1); b = (z-s.zs)/(s.zt-s.zs)*(len(s.Z)-1); a = min(max(a, 0), len(s.TH)-1.001); b = min(max(b, 0), len(s.Z)-1.001); i, j = int(b), int(a); f, g = b-i, a-j
        return (T[i, j]*(1-g)+T[i, j+1]*g)*(1-f)+(T[i+1, j]*(1-g)+T[i+1, j+1]*g)*f
    def p(s, t, z): r = s.r(t, z); return V((r*math.sin(t), s.cy-r*math.cos(t), z))
    def contorno(s, z):
        z = min(max(z, s.zs), s.zt); return Polygon([tuple(s.p(t, z))[:2] for t in s.TH[:-1:2]]).buffer(0)
    def lado(s, y, z, sg, off=0.):
        """punto de la pared lateral sg (+1 = +X) a esa y; off = separacion hacia dentro"""
        l = LineString([(0, y), (sg*4, y)]).intersection(s.contorno(z)); return V((sg*(max(map(abs, l.bounds[::2]))-off) if not l.is_empty else sg*s.xw, y, z))
    def dentro(s, q, m=.18):
        if not s.zs-.15 < q.z < s.zt+.35: return False
        t = math.atan2(q.x, s.cy-q.y); return math.hypot(q.x, q.y-s.cy) < s.r(t, min(max(q.z, s.zs), s.zt))+m
    def limites(s, m=.18):
        """esquinas de una caja en la que cabe todo lo que dentro(q, m) da por bueno"""
        r = s.R.max(0)+m; x = r*np.sin(s.TH); y = s.cy-r*np.cos(s.TH); return V((x.min(), y.min(), s.zs-.15)), V((x.max(), y.max(), s.zt+.35))

    def esquinas(s, z):
        """angulos donde la pared hace esquina a esa altura"""
        if s.planta: k = s._k(z); return sorted({round(e, 5) for x, y in s.planta if x > .01 for e in (math.atan2(x*k, s.cy-y), -math.atan2(x*k, s.cy-y))})
        out = []
        for lim in (s.yf, s.yb):
            g = [s.cy-s.r(t, z, s.U)*math.cos(t)-lim for t in s.TH]
            out += [s.TH[i]+(s.TH[i+1]-s.TH[i])*g[i]/(g[i]-g[i+1]) for i in range(len(g)-1) if g[i]*g[i+1] < 0 and abs(s.TH[i]) > .15]
        return sorted(out)
    def paredes(s, belt, abierta=False):
        """triangulos de las paredes. belt = altura a la que cambia el color; abierta = sin pared de atras"""
        lim = pi if not abierta else max(abs(math.atan2(x, s.cy-y)) for x, y in s.planta[-2:-1])
        zz = list(np.linspace(s.zs, s.zt, max(6, round((s.zt-s.zs)/.075)))); zz[min(range(1, len(zz)-1), key=lambda i: abs(zz[i]-belt))] = belt; us = np.linspace(-lim, lim, 2*round(lim/math.radians(3.2))+1); P3, P2, A, tapa = [], [], [], []
        def pon(p3, p2): P3.append(p3); P2.append(V(p2)); return len(P2)-1
        lazos = []
        for w, L in zip(s.ven, s.adentro):
            q = [(math.atan2(p.x, s.cy-p.y), p) for p in L]; b = [pon(p, (t*K, p.z)) for t, p in q]; A += [(b[i], b[(i+1) % len(b)]) for i in range(len(b))]; lazos.append(b)
        pol = [Polygon([tuple(P2[i]) for i in b]).buffer(0) for b in lazos]; gordo = [prep(g.buffer(.03)) for g in pol]; fino = [prep(g.buffer(.004)) for g in pol]
        fila, cad, cad0 = {}, {}, []                                                                  # cadenas de esquina: aristas exactas de abajo arriba
        for z in zz:
            for t in s.esquinas(z):
                if abs(t) > lim-.01 or any(g.contains(Point(t*K, z)) for g in fino): continue
                i = pon(s.p(t, z), (t*K, z)); ant = min((k for k in cad if abs(cad[k][1]-t) < .09), key=lambda k: abs(cad[k][1]-t), default=None)
                if ant is not None and not any(g.intersects(LineString([tuple(P2[cad[ant][0]]), (t*K, z)])) for g in fino): A.append((cad[ant][0], i)); del cad[ant]
                cad[i] = (i, t); cad0.append(i); fila.setdefault(z, []).append(t)
        for z in zz:
            fij = [i for i in cad0 if abs(P2[i].y-z) < 1e-9] if z == belt else []
            borde = z in (zz[0], zz[-1])
            for t in us:
                q = Point(t*K, z)
                if any(abs(t-e) < .018 for e in fila.get(z, ())) and abs(t) < lim-1e-6: continue
                if any(g.contains(q) for g in gordo) and not borde: continue
                fij.append(pon(s.p(t, z), (t*K, z)))
            if z == belt:                                                                   # la raya del zocalo, recta
                fij.sort(key=lambda i: P2[i].x); A += [(i, j) for i, j in zip(fij, fij[1:]) if not any(g.intersects(LineString([tuple(P2[i]), tuple(P2[j])])) for g in fino)]
        v, _, f, orig, _, _ = delaunay_2d_cdt(P2, A, [], 0, 1e-5); mapa = [P3[o[0]] if o else s.p(q.x/K, q.y) for q, o in zip(v, orig)]; T = []
        for t in f:
            c = (v[t[0]]+v[t[1]]+v[t[2]])/3
            if any(g.contains(Point(c)) for g in pol): continue
            T.append([mapa[i] for i in t])
        s.borde = [[mapa[i] for i in sorted((i for i in range(len(v)) if abs(v[i].y-z) < 1e-4), key=lambda i: v[i].x)] for z in (zz[0], zz[-1])]; return T

def _densa(L, paso):
    out = []
    for a, b in zip(L, L[1:]+L[:1]): n = max(1, math.ceil((b-a).length/paso)); out += [a.lerp(b, k/n) for k in range(n)]
    return out
def _rayo(g, cy, t):
    l = LineString([(0, cy), (9*math.sin(t), cy-9*math.cos(t))]).intersection(g.exterior); q = [l] if l.geom_type == 'Point' else list(getattr(l, 'geoms', []))
    d = [math.hypot(p.coords[0][0], p.coords[0][1]-cy) for p in q]; return max(d) if d else 1.
