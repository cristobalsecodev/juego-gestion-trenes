"""Euro 4000 (serie 335): geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 269, que importa un modulo con el mismo nombre
sp_ = importlib.util.spec_from_file_location('r269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); r269 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r269)
r269.tex = tex; MAT = r269.MAT                                          # constructor de mallas, oclusion y pistas: compartidos con la 269, la TT4 y la 252
from mathutils import Vector as V, Matrix
from mathutils.geometry import delaunay_2d_cdt
P3, Casco, lamina, marco, objeto, pista, oclusion, UVR, roundpoly = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.objeto, r269.pista, r269.oclusion, r269.UVR, r269.roundpoly
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- medidas publicadas
TOPES, ALTO, RR, PIV, EMP, W = 23.02, 4.264, .5335, 14.0, 3.60, 2.85/2; YB, YT = PIV/2, TOPES/2
# ---- medidas tomadas de las fotos (ver README)
YC = 8.33                                                               # corte entre la caja recta y la cabina
ZB, ZN, ZL, ZT, ZO = 1.24, 1.42, 2.41, 4.05, 1.62                       # bajo de la caja, bajo del testero, junta negra, techo, faros bajos
PER = np.array([(0, 11.04), (1.42, 11.04), (2.0, 11.08), (2.41, 11.09), (2.69, 11.02), (2.97, 10.88), (3.2, 10.73), (3.47, 10.50), (3.69, 10.22), (3.85, 9.93), (3.98, 9.60), (4.05, 9.30), (4.2, 8.4), (4.6, 6.5)])   # perfil del testero en el eje
from scipy.interpolate import PchipInterpolator
YF = PchipInterpolator(*PER.T); DYF = YF.derivative()

# ================= SUPERFICIE DE LA CAJA =================
paso = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1))
rmax = r269.tt4.geo.rmax
ZP = lambda x: 2.06+.27*np.clip((x-.8)/.5, 0, 1)**1.5                    # linea del pliegue de las esquinas del testero
def f(x, y, z):
    """negativa dentro. Interseccion suavizada de costado, faldon del techo, testero y techo"""
    x, y, z = np.abs(np.asarray(x, float)), np.abs(np.asarray(y, float)), np.asarray(z, float)
    w = W-.09*np.maximum(0, y-9.4)-.075*np.clip(z-ZL, 0, 1)*np.clip((y-8.5)/.9, 0, 1)
    S = rmax(x-w, .777*(x+(W-w)*.6-1.33)+.629*(z-3.37), .06)
    foco = np.maximum(0, .305*(x*x-.5625)+.045)*np.exp(-np.abs((x-.93)/.33)**6-np.abs((z-ZO)/.185)**6); pod = .11*np.exp(-(x/.68)**6)*paso(3.62, 3.72, z)      # bultos de los faros bajos, con la cara plana, y del faro alto
    plie = .034*paso(.55, .95, x)*paso(-.02, .04, ZP(x)-z)      # pliegue de las esquinas, bajo la junta
    F = (y-YF(z)+.305*x*x-foco-pod+plie)/np.sqrt(1+DYF(z)**2)
    B = rmax(F, S, .03+.20*paso(2.43, 2.95, z)); return rmax(B, z-(ZT-.02*x*x), .07)
def bis(g, a, b):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float)); a = a.copy(); b = b.copy()
    for _ in range(36): m = (a+b)/2; q = g(m) < 0; a = np.where(q, m, a); b = np.where(q, b, m)
    return (a+b)/2
def F(x, z, o=0.): return V((x, -float(bis(lambda y: f(x, y, z)-o, 7.0, 11.6)), z))     # punto del testero de la cabina 1
def S(s, y, z, o=0.): return V((s*float(bis(lambda x: f(x, y, z)-o, 0, 1.8)), y, z))     # punto del costado
def T(x, y, o=0.): return V((x, y, float(bis(lambda z: f(x, y, z)-o, 3.0, 4.6))))        # punto del techo
def normales(p):
    e = 1e-3; g = np.stack([f(p[:, 0]+e*a, p[:, 1]+e*b, p[:, 2]+e*c)-f(p[:, 0]-e*a, p[:, 1]-e*b, p[:, 2]-e*c) for a, b, c in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], 1); return g/np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]
def NM(p): return V(normales(np.array([p]))[0])

def dentro(p, poly):
    c = np.zeros(len(p), bool); q = np.asarray(poly)
    for a, b in zip(q, np.roll(q, -1, 0)):
        k = (a[1] > p[:, 1]) != (b[1] > p[:, 1])
        with np.errstate(divide='ignore', invalid='ignore'): c ^= k & (p[:, 0] < (b[0]-a[0])*(p[:, 1]-a[1])/(b[1]-a[1])+a[0])
    return c
def dist(p, a, b): d = b-a; t = np.clip(((p-a)@d)/max(d@d, 1e-12), 0, 1); return np.linalg.norm(p-(a+t[:, None]*d), axis=1)
def piel(C, borde, lineas, huecos, rejilla, mapa, uvf, sep, vuelta=False):
    """malla una carta 2D con huecos (Delaunay con aristas fijas) y la lleva a la superficie"""
    vs, es, sg = [], [], []
    for L, cer in [(borde, True)]+[(h, True) for h in huecos]+[(l, False) for l in lineas]:
        b = len(vs); L = [np.asarray(p, float) for p in L]; vs += L; n = len(L)
        for i in range(n if cer else n-1): es.append((b+i, b+(i+1) % n)); sg.append((L[i], L[(i+1) % n]))
    g = np.asarray(rejilla, float).reshape(-1, 2)
    if len(g):
        k = dentro(g, borde)
        for h in huecos: k &= ~dentro(g, h)
        g = g[k]
        for a, b in sg: g = g[dist(g, a, b) > sep]
    R = delaunay_2d_cdt([V(p) for p in vs]+[V(p) for p in g], es, [], 1, 1e-6); q = np.array([tuple(p) for p in R[0]]); tr = np.array([t for t in R[2] if len(t) == 3]); c = q[tr].mean(1); k = dentro(c, borde)
    for h in huecos: k &= ~dentro(c, h)
    p, n = mapa(q)
    for t in tr[k]:
        N_ = -n[t] if vuelta else n[t]; C.cara(p[t], N_, uvf(p[t], n[t]))

# ================= CAJA =================
VS = [(-9.72, 3.28), (-8.84, 3.28), (-8.84, 3.00), (-9.15, 2.69), (-10.05, 2.69)]                    # ventanilla
PB = [(-.92, 2.80), (.92, 2.80), (.90, 3.49), (.81, 3.57), (-.81, 3.57), (-.90, 3.49)]              # parabrisas
FA = [(-.25, 3.745), (.25, 3.745), (.31, 3.80), (.24, 3.965), (-.24, 3.965), (-.31, 3.80)]          # faro alto
REJ = (4.92, 7.46, 1.55, 3.02); PUE = [(e*a, e*b) for e in (-1, 1) for a, b in ((7.66, 8.16),)]     # rejilla y puertas
LUM = ((-8.10, -5.46), (-5.04, -2.22))                                  # entradas de aire del faldon del techo
KU = 1.8; fi = lambda x, y: math.atan2(-y-YC, x)*KU                      # carta de la cabina: angulo alrededor de (0, -YC) y altura
def rr(y0, y1, z0, z1, r, n): return roundpoly([(y0, z0), (y1, z0), (y1, z1), (y0, z1)], r, n)
def densa(L, h):
    o = []
    for a, b in zip(L, L[1:]+L[:1]): n = max(1, math.ceil(math.dist(a, b)/h)); o += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    return o
def seccion(lv):
    """media seccion recta (x, z, t), con t = desarrollo desde el eje del techo hacia abajo"""
    zs = ((3.86, 3.42, 3.36, 3.33, 3.30, 3.27, 3.24, 3.20), (3.86, 3.40, 3.33, 3.27, 3.21), (3.86, 3.29, 3.20))[lv]; xs = ((0, .4, .70, .78, .83, .87), (0, .4, .74, .84), (0, .82))[lv]
    q = [(x, float(bis(lambda z: f(x, 0, z), 3, 4.6))) for x in xs]+[(float(bis(lambda x: f(x, 0, z), 0, 1.8)), z) for z in zs+(ZB,)]; t = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])]; return np.array([(x, z, k) for (x, z), k in zip(q, t)])

def nariz(C, lv, off=0., interior=False):
    """una cabina entera, dibujada hacia -Y. Con interior=True hace el forro"""
    h = (.062, .125, .36)[lv]; um = pi*KU
    def mapa(q):
        a, z = q[:, 0]/KU, q[:, 1]; t = bis(lambda t: f(t*np.cos(a), -YC-t*np.sin(a), z)-off, 0, 3.4); p = np.stack([t*np.cos(a), -YC-t*np.sin(a), z], 1); return p, normales(p)
    ue = fi(*F(1.315, 2.0)[:2])                                         # esquina del testero: frontera entre las texturas de costado y de frente
    def uvf(p, n):
        if interior: return [tex.sw('interior')]*3
        c = p.mean(0); return [tex.uv_frente(a[0], a[2]) for a in p] if ue < fi(c[0], c[1]) < um-ue else [tex.uv_lado(min(a[1], -1e-5), a[2], 0) if c[0] > 0 else tex.uv_lado(max(-a[1], 1e-5), a[2], 1) for a in p]      # la tira va siempre como la ve quien mira, para que se lea el rotulo
    l_ = lambda s, y, z: (fi(*S(s, y, z, off)[:2]), z); d2 = (.16, .25, .5)[lv]
    hv = [[l_(s, y, z) for y, z in densa(VS, d2)] for s in (1, -1)]; hp = [(fi(*F(x, z, off)[:2]), z) for x, z in densa(PB, d2)]; hf = [(fi(*F(x, z, off)[:2]), z) for x, z in densa(FA, d2)]; hue = hv+[hp]+([hf] if lv < 2 and not interior else [])
    if interior: top, bor = 3.66, [(.02, 1.80), (um-.02, 1.80), (um-.02, 3.66), (.02, 3.66)]
    else:
        top = 3.95; e = [l_(1, y, z) for y, z in ((-YC, ZB), (-9.36, ZB), (-9.80, .98), (-9.80, .70), (-10.20, .70), (-10.20, ZN))]; e2 = [(um-u, z) for u, z in e[::-1]]; a, b = e[-1][0], e2[0][0]; n = max(8, round((b-a)/h)); us = np.linspace(0, um, max(10, round(um/h)))
        zc = [z for z in seccion(lv)[:, 1] if ZB < z < top-.02]; bor = [(0, z) for z in zc]+e+[(a+(b-a)*k/n, ZN) for k in range(1, n)]+e2+[(um, z) for z in zc[::-1]]+[(u, top) for u in us[::-1]]
    gu = np.linspace(0, um, max(10, round(um/h))); gz = np.linspace(ZN if not interior else 1.8, top, max(6, round((top-ZN)/h/.9))); G = [(u, z) for z in gz[1:-1] for u in gu[1:-1]]
    if not interior and lv < 2: e3 = fi(*F(1.30, 2.0)[:2]); G += [(c, z) for c in np.linspace(e3-.10, e3+.10, 9 if lv == 0 else 4) for z in np.linspace(ZN+.03, ZL-.03, 7 if lv == 0 else 3)]+[(um-c, z) for c in np.linspace(e3-.10, e3+.10, 9 if lv == 0 else 4) for z in np.linspace(ZN+.03, ZL-.03, 7 if lv == 0 else 3)]
    if not interior and lv < 2:                                         # malla mas fina en los faros y en el pliegue
        q = .032 if lv == 0 else .085; g = [(fi(*F(x, ZO)[:2]), z) for x in np.arange(.56, 1.27, q) for z in np.arange(ZN+.02, 1.86, q)]+([(fi(*F(x, 2.1)[:2]), z) for x in np.arange(.58, 1.27, .05) for z in ZP(x)+np.array([-.055, -.035, -.018, -.002, .016, .034])] if lv == 0 else []); G = [(u, z) for u, z in G if min((abs(u-a)+abs(z-b) for a, b in g+[(um-a, b) for a, b in g]), default=9) > q*.8]+g+[(um-u, z) for u, z in g]
    piel(C, bor, [] if interior else [[(u, ZN+.001), (u, ZL)] for u in (ue, um-ue)], hue, G, mapa, uvf, h*(.42 if interior or lv == 2 else .22), interior)
    if interior: return
    A = np.array([0, -YC]); an = np.array([mapa(np.array([(u, top)]))[0][0] for u in us]); ks = ((1, .93, .84, .70, .45, 0), (1, .9, .7, .4, 0), (1, .75, 0))[lv]; rg = [an]     # tapa del techo
    for k in ks[1:]: q = A+(an[:, :2]-A)*k; rg.append(np.c_[q, bis(lambda z: f(q[:, 0], q[:, 1], z), 3.4, 4.7)])
    for a, b in zip(rg, rg[1:]):
        na, nb = normales(a), normales(b)
        for i in range(len(a)-1):
            for t, m in (((a[i], a[i+1], b[i+1]), (na[i], na[i+1], nb[i+1])), ((a[i], b[i+1], b[i]), (na[i], nb[i+1], nb[i]))): C.cara(t, m, uvf(np.array(t), np.array(m)*[1, .2, 0]))

def acanalado(C, lv, s):
    """panel de nervios horizontales"""
    y0, y1, z0, z1 = tex.CY0, tex.CY1, tex.CZ0, tex.CZ1; n = V((s, 0, 0)); uv = lambda y, z: tex.uv_acan(s, y, z)
    if lv == 2: C.cara([(s*W, y0, z0), (s*W, y1, z0), (s*W, y1, z1), (s*W, y0, z1)], [n]*4, [uv(y0, z0), uv(y1, z0), uv(y1, z1), uv(y0, z1)]); return
    pr = [(z0, 0.)]
    for i in range(12): c = 1.66+.1255*i; pr += [(c-.034, 0.), (c-.016, .024), (c+.014, .024), (c+.034, 0.)]
    pr.append((z1, 0.)); y0_, y1_ = y0+.05, y1-.05
    for (a, oa), (b, ob) in zip(pr, pr[1:]):
        m = V((s*(b-a), 0, -(ob-oa))).normalized(); C.cara([(s*(W+oa), y0_, a), (s*(W+oa), y1_, a), (s*(W+ob), y1_, b), (s*(W+ob), y0_, b)], [m]*4, [uv(y0_, a), uv(y1_, a), uv(y1_, b), uv(y0_, b)])
        for y, e in ((y0_, -1), (y1_, 1)):
            if oa+ob > 0: C.cara([(s*W, y, a), (s*(W+oa), y, a), (s*(W+ob), y, b), (s*W, y, b)], [(0, e, 0)]*4, [uv(y, a)]*2+[uv(y, b)]*2)
    for a, b in ((y0, y0_), (y1_, y1)): C.cara([(s*W, a, z0), (s*W, b, z0), (s*W, b, z1), (s*W, a, z1)], [n]*4, [uv(a, z0), uv(b, z0), uv(b, z1), uv(a, z1)])

def caja(lv):
    C = Casco(); sec = seccion(lv); tt, xx, zz = sec[:, 2], sec[:, 0], sec[:, 1]; tz = lambda z: float(np.interp(-z, -zz, tt)); nr = 3 if lv == 0 else 1
    for M in (I4, ROT): C.M = M; nariz(C, lv)
    C.M = I4
    for s in (1, -1):
        def mapa(q):
            p = np.stack([s*np.interp(q[:, 1], tt, xx), q[:, 0], np.interp(q[:, 1], tt, zz)], 1); return p, normales(p)
        def uvf(p, n):
            t = np.interp(-p[:, 2], -zz, tt)
            t = np.where(p[:, 2] > 3.99, np.interp(np.abs(p[:, 0]), xx, tt), t)
            if t.mean() < tz(3.31): return [tex.uv_techo(s*k, a[1]) for k, a in zip(t, p)]
            m = p[:, 1].mean() > 0; return [tex.uv_lado(max(a[1], 1e-5) if m else min(a[1], -1e-5), a[2], int(m)) for a in p]
        q = lambda P: [(y, tz(z)) for y, z in P]; hue = [q(rr(tex.CY0, tex.CY1, tex.CZ0, tex.CZ1, 0, 1))]
        if lv < 2: hue += [q(rr(min(a, b), max(a, b), 1.49, 3.17, .07, nr)) for a, b in PUE]+[q(rr(*REJ, 0, 1))]+[q(rr(a, b, 3.44, 3.84, 0, 1)) for a, b in LUM]
        piel(C, [(-YC, 0), (YC, 0), (YC, tt[-1]), (-YC, tt[-1])], [[(-YC, t), (YC, t)] for t in tt[1:-1]]+([[(0, 0), (0, tt[-1])]]), hue, [], mapa, uvf, .1); acanalado(C, lv, s)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= DETALLES =================
def rotulo(P, R, fn, a0, a1, z0, z1, out, n=4):
    """rotulo suelto pegado a la superficie: fn(a, z) da el punto; a va de izquierda a derecha de quien mira"""
    for k in range(n):
        u, v = k/n, (k+1)/n; a, b = a0+(a1-a0)*u, a0+(a1-a0)*v; lamina(P, [fn(a, z0), fn(b, z0), fn(b, z1), fn(a, z1)], '#uv', out, [tex.uv_rect(R, u, 0), tex.uv_rect(R, v, 0), tex.uv_rect(R, v, 1), tex.uv_rect(R, u, 1)])
def faro(P, o, r, col, aro='alu'):
    """faro redondo que mira hacia -Y, con su aro, encajado en el bulto"""
    o = V(o); d = V((0, -1, 0)); P.lathe(o, d, [(r*1.05, -.03), (r*1.05, .010), (r*.99, .020), (r*.90, .020), (r*.86, .008)], 24, aro, False); P.lathe(o, d, [(r*.88, .008), (r*.5, .017), (0, .020)], 20, col)

def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; DF = (0, -1, 0); h = (.16, .25, .5)[lv]
    # ---- lunas: parabrisas, ventanillas y faro alto
    def luna(poly, fn, w, out, o=-.018, col='$cristal'):
        q = densa(poly, h) if d2 else poly; marco(P, q, fn, -w, .012, -.045, .007, 'goma')
        c = [fn(a, b, o) for a, b in q]; m = V(sum(c, V())/len(c)); G.ab.add(G.npr); n = len(c); fs = []
        G.add(c+[m], [((i, (i+1) % n, n) if (c[i]-m).cross(c[(i+1) % n]-m).dot(V(out)) > 0 else ((i+1) % n, i, n)) for i in range(n)], col)
    # el centro de un parabrisas curvo se apoya en la superficie, asi que va por columnas
    xs = np.linspace(-1, 1, (9, 5, 3)[lv]); hw = lambda z: float(np.interp(z, [2.80, 3.49, 3.57], [.92, .90, .81])); zs = [2.80, 3.15, 3.49, 3.57] if d2 else [2.80, 3.57]
    G.ab.add(G.npr); vs = [F(x*hw(z), z, -.018) for z in zs for x in xs]; m = len(xs); G.add(vs, [(j*m+i, j*m+i+1, (j+1)*m+i+1, (j+1)*m+i) for j in range(len(zs)-1) for i in range(m-1)], '$cristal'); marco(P, densa(PB, h) if d2 else PB, F, -.055, .012, -.045, .007, 'goma')
    for s in (1, -1):
        X = (s, 0, 0); Sd = lambda y, z, o=0.: S(s, y, z, o); luna(VS, Sd, .045, X)
        if d2: P.tube([Sd(-9.36, 2.72, -.008), Sd(-9.10, 3.25, -.008)], .012, 5, 'goma')
        # espejo retrovisor sobre la ventanilla
        if d2:
            for z in (3.24, 2.73): P.tube([Sd(-9.62, z, -.01), Sd(-9.62, z, .10), Sd(-9.47, z+(.0 if z > 3 else .02), .17)], .012, 6, 'negro', bend=.03)
            P.tube([Sd(-9.47, 3.24, .17), Sd(-9.47, 2.75, .17)], .012, 6, 'negro')
        p = Sd(-9.45, 2.98, .16); P.box(p+V((-.075, -.05, -.21)), p+V((.075, .03, .21)), 'negro', .03); lamina(P, [p+V((a, .032, b)) for a, b in ((-.06, -.18), (.06, -.18), (.06, .18), (-.06, .18))], 'pulido', (0, 1, 0))
        # ---- faros bajos: dos por lado
        for x, c in ((1.06, '$faro'), (.83, 'optica')):
            p = F(.95, ZO); p.y -= .008; faro(P, (s*x, p.y, ZO), .106, c)
            if d1 and x < 1:
                for a, b in [(0, 0)]+[(.045*cos(k*pi/3), .045*sin(k*pi/3)) for k in range(6)]+[(.078*cos(k*pi/6), .078*sin(k*pi/6)) for k in range(12)]: P.lathe((s*x+a, p.y-.019, ZO+b), DF, [(.012, 0), (.008, .008), (0, .009)], 6, 'alu')
        p = F(s*.50, 1.555); P.box(p+V((-.075, -.05, -.045)), p+V((.075, .03, .045)), 'lima', .008); P.box(p+V((-.055, -.058, -.030)), p+V((.055, -.04, .030)), 'lima', .004)
        # luces rojas bajo el parabrisas y pasamanos del testero
        p = F(s*.49, 2.66); P.box(p+V((-.05, -.075, -.055)), p+V((.05, .02, .055)), 'rojo', .012)
        if d2:
            fr = lambda x, z, o: F(s*x, z, o); P.tube([fr(1.03, 1.78, -.01), fr(1.03, 1.80, .05), fr(1.03, 2.11, .05), fr(1.03, 2.13, -.01)], .011, 7, 'blanco', bend=.02, seg=2); P.tube([fr(1.03, 2.11, .0), fr(1.03, 2.11, .05), fr(.75, 2.045, .055), fr(.45, 2.0, .055), fr(.45, 2.0, -.01)], .011, 7, 'blanco', bend=.03, seg=3)
        # rejillas de ventilacion a los lados del faro alto
        if d2:
            lado = lambda u, v: (s*((.335+.265*u)*(1-v)+(.325+.195*u)*v), 3.775+(.175-.035*u)*v); G_ = lambda u, v, o: F(*lado(u, v), o); m = 5 if d1 else 2
            for i in range(m): lamina(P, [G_(i/m, 0, .006), G_((i+1)/m, 0, .006), G_((i+1)/m, 1, .006), G_(i/m, 1, .006)], 'reja', DF)
            for k in range(8 if d1 else 6): u = k/(7 if d1 else 5); P.viga(G_(u, -.02, .012), G_(u, 1.02, .012), .011 if d1 else .016, .012, DF, 'lima', 0)
            for v in (0, 1): P.tube([G_(u, v, .012) for u in np.linspace(-.04, 1.04, 5 if d1 else 3)], .012, 6, 'lima')
        # ---- pasamanos de la puerta, puerta y cierres
        for y in (-8.25, -7.55):
            if d2: P.tube([(s*(W-.01), y, 3.05), (s*(W+.028), y, 3.02), (s*(W+.055), y, 2.90), (s*(W+.055), y, 1.12), (s*(W-.03), y, 1.09)], .014, 7, 'blanco', bend=.05, seg=3)
            if d1: P.box((s*(W-.01), y-.03, 1.48), (s*(W+.05), y+.03, 1.505), 'blanco', .004)
        if d2:
            pu = rr(-8.16, -7.66, 1.49, 3.17, .07, 3 if d1 else 1); fn = lambda y, z, o=0.: V((s*(W+o), y, z)); lamina(P, [fn(y, z, -.022) for y, z in pu], 'blanco', X); marco(P, pu, fn, -.010, .010, -.03, .006, 'blanco')
            lamina(P, [fn(y, z, -.020) for y, z in rr(-8.12, -7.70, 1.515, 1.54, 0, 1)], 'goma', X)
            for z in (2.46, 1.93): P.box((s*(W-.021), -7.80, z-.04), (s*(W-.010), -7.67, z+.04), 'negro', .003); P.box((s*(W-.012), -7.77, z-.012), (s*(W+.012), -7.69, z+.012), 'acero', .004)
        # ---- piezas sueltas del bajo de la cabina
        if d2:
            P.box((s*(W-.02), -9.72, 1.36), (s*(W+.02), -9.60, 1.50), 'negro', .01)
            P.prism([(s*(W-.02), 1.16), (s*(W+.05), 1.20), (s*(W+.05), 1.36), (s*(W-.02), 1.42)], 'y', -8.92, -8.74, 'bastidor')
        # ---- viga de topes y topes
        x = .975*s; P.cyl((x, -10.90, 1.06), (x, -11.24, 1.06), .125, 18, 'viga', bev=.01 if d1 else 0); P.cyl((x, -11.22, 1.06), (x, -11.46, 1.06), .098, 16, 'hierro'); P.box((x-.19, -10.965, .89), (x+.19, -10.92, 1.23), 'viga', .01)
        if d1:
            for a in (-.155, .155):
                for b in (.93, 1.19): P.bolt((x+a, -10.965, b), DF, .020, 'acero')
        q = roundpoly([(.60, .885), (1.335, .885), (1.335, 1.245), (.705, 1.245)], [.05, .08, .09, .06], (4, 2, 1)[lv]); q = densa(q, .07) if d1 else q; m = len(q); per = [(-11.400, .97), (-11.455, 1.), (-11.468, .985), (-11.484, .80), (-11.498, .50), (-11.507, .22), (-YT, 0)] if d1 else [(-11.405, 1.), (-11.470, 1.), (-YT, 0)]      # plato abombado, con la marca de grasa en el centro
        ov = lambda a, b: (.99+.235*cos(math.atan2((b-1.06)/.18, (a-.99)/.34)), 1.06+.105*sin(math.atan2((b-1.06)/.18, (a-.99)/.34)))
        per = [(y, [(.99+(a-.99)*k, 1.06+(b-1.06)*k) for a, b in q] if k > .7 or not d1 else [(.99+(a-.99)*k*2, 1.06+(b-1.06)*k*2) for a, b in (ov(*w) for w in q)]) for y, k in per]; vs = [V((s*a, y, b)) for y, L in per for a, b in L]; k0 = len(P.c); P.add(vs, [tuple(range(m))]+[(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(per)-1) for j in range(m)], 'tope')
        if d1: P.c[k0+1+3*m:] = ['grasa']*(len(P.c)-k0-1-3*m); P.c[k0+1+3*m:k0+1+4*m] = ['tope']*m
        lamina(P, [V((s*a, b, 1.366)) for a, b in ((.62, -10.93), (1.38, -10.93), (1.38, -10.60), (.62, -10.60))], '#uv', (0, 0, 1), UVR(tex.EST))
        if d2:                                                          # estribo alto y toma electrica
            P.box((s*.46, -11.03, 1.325), (s*.92, -10.90, 1.385), 'viga', .006); lamina(P, [V((s*a, b, 1.389)) for a, b in ((.48, -11.02), (.90, -11.02), (.90, -10.91), (.48, -10.91))], '#uv', (0, 0, 1), UVR(tex.EST))
            P.box((s*.12, -11.035, 1.225), (s*.25, -10.93, 1.325), 'acero', .012); P.box((s*.115, -11.05, 1.315), (s*.255, -10.98, 1.335), 'viga', .004); P.box((s*1.33, -10.965, .90), (s*1.395, -10.93, 1.32), 'viga', .006)
        # peldanos colgados bajo los topes
        if d2:
            P.tube([(s*.72, -10.86, .92), (s*.72, -10.90, .47), (s*1.18, -10.90, .47), (s*1.18, -10.86, .92)], .022, 6, 'bastidor', bend=.02, seg=2); P.box((s*.72, -10.93, .455), (s*1.18, -10.78, .475), 'bastidor', .003)
        # mangas de freno, rojas y azules
        if d2:
            for x_, c in ((.30, 'rojo'), (.42, 'azul')):
                x_ *= s; P.cyl((x_, -10.92, 1.09), (x_, -11.03, 1.09), .030, 8, c); P.box((x_-.012, -11.03, 1.09), (x_+.012, -11.0, 1.20), c, .004); P.tube([(x_, -11.02, 1.08), (x_, -11.12, 1.02), (x_+.01*s, -11.14, .80), (x_+.07*s, -11.10, .64), (x_+.15*s, -11.02, .72), (x_+.16*s, -10.93, .88)], .021, 8, 'goma', bend=.10)
        # soporte inferior de la esquina, detras del faldon
        P.box((s*1.05, -10.62, .50), (s*1.395, -10.20, 1.40), 'bastidor', .01)
        if d2: P.tube([(s*1.40, -10.42, .74), (s*1.44, -10.44, .50), (s*1.38, -10.36, .36), (s*1.30, -10.30, .56)], .012, 6, 'cable', bend=.10)
    # ---- luces altas dentro de su hueco
    if d2:
        lamina(P, [F(x, z, -.10) for x, z in FA], 'negro', DF); L = [V((x, F(x, z).y+.10, z)) for x, z in FA]
        for x in (-.125, .125): c = F(x, 3.855, -.075); P.lathe(c+V((0, .03, 0)), (0, -1, .25), [(.095, 0), (.10, .05), (.088, .05), (.05, .015), (0, .012)], 18, 'optica'); P.lathe(c, (0, -1, .25), [(.045, .0), (.03, .022), (0, .028)], 12, '$faro')
    luna(FA, F, .022, DF, -.006) if d2 else lamina(P, [F(x, z, .006) for x, z in FA], 'pulido', DF)
    # ---- toma de mando multiple en su caja
    p = F(0, 2.22); P.box((-.215, p.y-.035, 2.10), (.215, p.y+.05, 2.34), 'blanco', .012); c = V((0, p.y-.03, 2.22)); P.lathe(c, DF, [(.098, 0), (.098, .055), (.085, .075), (0, .078)], 20, 'rojo'); P.box(c+V((-.09, -.05, .055)), c+V((.09, 0, .10)), 'rojo', .01)
    if d1:
        for a in (-.185, .185):
            for b in (2.13, 2.31): P.bolt((a, p.y-.035, b), DF, .012, 'acero')
    # ---- limpiaparabrisas
    if d2: P.cyl(F(.05, 2.765, -.02), F(.05, 2.765, .05), .026, 8, 'negro'); P.tube([F(.05, 2.765, .042), F(-.30, 2.89, .040), F(-.62, 2.99, .036)], .011, 5, 'negro'); P.tube([F(x, z, .020) for x, z in ((-.28, 2.855), (-.45, 2.925), (-.64, 2.995), (-.84, 3.07))], .012, 5, 'goma')
    # ---- viga delantera, enganche y husillo
    P.box((-1.40, -10.94, .86), (1.40, -10.20, 1.36), 'viga', .015); P.box((-1.15, -10.90, .56), (1.15, -10.30, .87), 'negro', .01); P.box((-.30, -10.99, .90), (.30, -10.92, 1.21), 'viga', .012); P.box((-.045, -11.26, .99), (.045, -10.95, 1.09), 'hierro', .012)
    P.tube([(0, -11.22, 1.06), (0, -11.34, 1.10), (0, -11.41, 1.06), (0, -11.41, .98), (0, -11.34, .96)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -11.27, .76), (x+.012, -11.19, 1.05), 'hierro', .006)
        P.cyl((-.10, -11.23, .77), (.10, -11.23, .77), .024, 8, 'hierro'); P.cyl((0, -11.23, .86), (0, -11.23, .50), .020, 8, 'hierro'); P.tube([(-.065, -11.23, .60), (-.07, -11.23, .43), (0, -11.23, .38), (.07, -11.23, .43), (.065, -11.23, .60)], .02, 7, 'hierro', bend=.05, seg=3)
        P.box((-.36, -11.0, 1.34), (.36, -10.88, 1.375), 'viga', .006)
    # ---- quitapiedras en V
    for s in (1, -1):
        rg = [[V((s*x, y, z)) for x, y, z in q] for q in (((0, -11.09, .23), (0, -10.95, .63), (0, -10.93, .63), (0, -11.07, .23)), ((.93, -10.86, .23), (1.22, -10.68, .63), (1.22, -10.66, .63), (.93, -10.84, .23)))]; P.loft(rg, 'bastidor')
        for x in (.45, .95): P.viga((s*x, -10.88+.1*x, .55), (s*x, -10.55, .75), .06, .02, (s, 0, 0), 'bastidor')
        if d1:
            for k in range(5): x = .12+.17*k; P.bolt((s*x, -11.08+.247*x, .29), (s*.25, -1, .3), .017, 'acero')
    # ---- interior: suelo, tabique, pupitre central y asiento
    lamina(P, [(-.80, -10.75, 1.80), (.80, -10.75, 1.80), (1.27, -10.45, 1.80), (1.36, -8.36, 1.80), (-1.36, -8.36, 1.80), (-1.27, -10.45, 1.80)], 'mesa', (0, 0, 1)); lamina(P, [(-1.38, -8.38, 1.8), (1.38, -8.38, 1.8), (1.32, -8.38, 3.35), (.92, -8.38, 3.80), (-.92, -8.38, 3.80), (-1.32, -8.38, 3.35)], 'interior', (0, -1, 0))
    if d2:
        P.box((-1.05, -10.62, 1.80), (1.05, -10.15, 2.62), 'mesa', .04); P.box((-.62, -10.30, 2.60), (.62, -9.98, 2.68), 'mesa', .02)
        for x in (-.4, 0, .4): P.box((x-.15, -10.36, 2.68), (x+.15, -10.30, 2.90), 'negro', .01); lamina(P, [(x+a, -10.298, b) for a, b in ((-.13, 2.70), (.13, 2.70), (.13, 2.88), (-.13, 2.88))], 'azul', (0, 1, 0))
        P.box((-.25, -9.62, 2.20), (.25, -9.16, 2.31), 'asiento', .03); P.box((-.24, -9.24, 2.30), (.24, -9.12, 2.92), 'asiento', .03); P.box((-.13, -9.22, 2.92), (.13, -9.13, 3.10), 'asiento', .02); P.cyl((0, -9.38, 1.80), (0, -9.38, 2.2), .06, 8, 'negro')
    # ---- unidad de aire acondicionado sobre la cabina
    P.box((-.52, -9.30, 4.02), (.52, -8.45, 4.115), 'hollin', .02); lamina(P, [(a, b, 4.120) for a, b in ((-.46, -9.22), (.46, -9.22), (.46, -8.53), (-.46, -8.53))], '#uv', (0, 0, 1), UVR(tex.MAL))

def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; y0, y1, z0, z1 = REJ
    for s in (1, -1):
        X = (s, 0, 0); fn = lambda y, z, o=0.: V((s*(W+o), y, z)); uy = (lambda y: (y-y0)/(y1-y0)) if s > 0 else (lambda y: (y1-y)/(y1-y0))
        # ---- rejilla de aire: chapa perforada con marco y montante
        o = -.02 if d2 else .004
        for a, b in ((y0, 6.18), (6.18, y1)): lamina(P, [fn(y, z, o) for y, z in rr(a, b, z0, z1, 0, 1)], '#uv', X, [tex.uv_rect(tex.REJ, u if s > 0 else 1-u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
        marco(P, rr(y0, y1, z0, z1, 0, 1), fn, -.03, .02, -.03, .012, 'blanco')
        P.box((s*(W-.02), 6.15, z0), (s*(W+.018), 6.21, z1), 'blanco', .003)
        if d2: P.tube([fn(4.13, 1.66, -.01), fn(4.13, 1.68, .03), fn(4.13, 2.82, .03), fn(4.13, 2.84, -.01)], .010, 6, 'blanco', bend=.02, seg=2); P.box(fn(4.06, 2.0, -.01), fn(4.10, 2.05, .01), 'acero', .003)
        # ---- faldon del techo: persianas y malla
        pt = lambda y, z, o=0.: S(s, y, z)+V((s*.777, 0, .629))*o
        for k, (a, b) in enumerate(LUM):
            q = [(a, 3.44), (b, 3.44), (b, 3.84), (a, 3.84)]
            if k == 0 and d2:
                lamina(P, [pt(y, z, -.09) for y, z in q], 'reja', (s, 0, 1)); n = 7
                for j in range(n+1): z = 3.44+.40*j/n; A, B = pt(a, z, .004), pt(b, z, .004); w = V((s*.25, 0, -.55)).normalized()*.03; lamina(P, [A-w*.2, B-w*.2, B-V((s*.07, 0, .025)), A-V((s*.07, 0, .025))], 'hollin', (s*.3, 0, 1))
                for j in range(1, 9) if d1 else (): y = a+(b-a)*j/9; P.viga(pt(y, 3.45, -.03), pt(y, 3.83, -.03), .012, .05, (s, 0, .8), 'hollin', 0)
            else:
                o = -.015 if d2 else .004; R = tex.MAL
                for j in range(2): u, v = a+(b-a)*j/2, a+(b-a)*(j+1)/2; lamina(P, [pt(u, 3.44, o), pt(v, 3.44, o), pt(v, 3.84, o), pt(u, 3.84, o)], '#uv', (s, 0, 1), UVR(R))
            if d2: marco(P, q, pt, -.012, .022, -.03, .008, 'techo')
        if d1:                                                          # cierres de las trampillas
            for y in (-1.45, -.62, -.18, .72, 1.4, 2.8): P.box(pt(y-.03, 3.50, .0), pt(y+.03, 3.545, .018), 'negro', .004)
        for y in (-8.27, -5.25, -2.0, 1.04, 3.25, 8.27) if d2 else (): P.viga(pt(y, 3.40, .003), pt(y, 3.94, .003), .035, .012, (s, 0, .8), 'techo', .002)
        # ---- textos del bastidor
        if d2:
            for R, c, w, h in ((tex.NLA, -.55, .42, .081), (tex.V12, 2.35, .165, .081), (tex.AVI, -4.4, .52, .10)): rotulo(P, R, lambda a, z: fn(c+s*a, z, .004), -w/2, w/2, 1.315, 1.315+h, X, 1)
            for e in (1, -1):
                P.box(fn(e*5.55, 1.18, -.02), fn(e*5.70, 1.36, .055), 'bastidor', .008); P.lathe(fn(e*6.0, 1.36, -.005), X, [(.05, 0), (.05, .012), (0, .014)], 12, 'acero')
                for y in (e*6.55, e*7.15): P.prism([(s*(W-.02), 1.22), (s*(W+.004), 1.22), (s*(W+.004), 1.44)], 'y', y-.012, y+.012, 'bastidor')
            P.tube([(s*1.375, -4.5, 1.215), (s*1.375, 4.5, 1.215)], .016, 6, 'bogie')
            for y in np.arange(-4.4, 4.5, 1.1) if d1 else (): P.box((s*1.33, y-.025, 1.10), (s*1.40, y+.025, 1.25), 'bastidor', 0)
        P.box((s*(W-.10), -9.36, ZB-.02), (s*(W-.004), 9.36, ZB+.02), 'bastidor', 0)
    P.box((-W+.01, -9.70, ZB), (W-.01, 9.70, ZB+.05), 'negro', 0)
    # ---- techo: extractor del freno, silencioso de escape, trampilla y dos ventiladores
    def ventilador(yc, r, z):
        """tambor con aspas, buje claro y rejilla; z = altura del borde"""
        P.lathe((0, yc, 3.98), (0, 0, 1), [(r+.05, 0), (r+.05, z-4.0), (r+.03, z-3.98), (r, z-3.98), (r-.01, .06)], 32, 'negro', False); n = 32 if d1 else 20 if d2 else 10; L = lambda h: [(r*cos(2*pi*k/n), yc+r*sin(2*pi*k/n), h) for k in range(n)]
        if not d1: lamina(P, L(z-.03), '#uv', (0, 0, 1), [tex.uv_rect(tex.VEN, .5+.49*cos(2*pi*k/n), .5+.49*sin(2*pi*k/n)) for k in range(n)])
        else:
            lamina(P, L(4.055), 'reja', (0, 0, 1))
            for k in range(9):
                t = 2*pi*k/9; q = lambda a, u, h: V((a*cos(t+u), yc+a*sin(t+u), h)); vs = [(q(.20, 0, z-.075), q(.20, .55, z-.03)), (q(r*.62, .06, z-.08), q(r*.62, .42, z-.04)), (q(r-.03, .10, z-.08), q(r-.03, .36, z-.05))]
                for (a, b), (c, d) in zip(vs, vs[1:]): lamina(P, [a, c, d, b], 'acero', (0, 0, 1))
            for a in (r*.55, r*.80): P.lathe((0, yc, z-.012), (0, 0, 1), [(a-.006, 0), (a-.006, .010), (a+.006, .010), (a+.006, 0)], 32, 'negro', False)
            for k in range(8): t = pi*(k+.5)/4; c, d = cos(t), sin(t); P.viga((.2*c, yc+.2*d, z-.010), ((r+.01)*c, yc+(r+.01)*d, z-.010), .012, .012, (0, 0, 1), 'negro', 0)
        if d2: P.lathe((0, yc, z-.05), (0, 0, 1), [(.27, 0), (.27, .050), (.255, .058), (.10, .062)], 24, 'tapa'); P.lathe((0, yc, z+.008), (0, 0, 1), [(.10, 0), (.10, .012), (0, .014)], 12, 'negro')
    def cajon(y0, y1, w, z, col='hollin'):
        P.loft([[V((x, y, h)) for x, h in ((-w-.05, 3.96), (w+.05, 3.96), (w, z), (-w, z))] for y in (y0, y1)], col)
    cajon(-4.70, -2.50, .74, 4.085); ventilador(-3.60, .60, 4.165)
    if d2: P.box((-.55, -5.30, 4.02), (.55, -5.06, 4.13), 'hollin', .015); cajon(-7.9, -5.5, .72, 4.085)
    for y in np.arange(-7.7, -5.6, .3) if d1 else (): P.box((-.70, y-.02, 4.08), (.70, y+.02, 4.10), 'negro', 0)
    m = (12, 8, 3)[lv]; arco = lambda w, t: [(w*cos(pi*k/m), 4.0+(t-4.0)*sin(pi*k/m)**.55) for k in range(m+1)]      # silencioso de escape, de lomo curvo
    P.loft([[V((x, y, z)) for x, z in arco(w, t)] for y, w, t in ((-2.10, .46, 4.04), (-1.92, .54, 4.17), (-1.70, .58, 4.225), (1.10, .58, 4.240), (1.62, .57, 4.240), (1.90, .52, 4.17), (2.10, .46, 4.04))], 'escape'); P.box((-.34, 1.08, 4.19), (.34, 1.58, ALTO-.004), 'escape', .012)
    for x in (-.17, .17): lamina(P, [(x+.115*cos(k*pi/6), 1.33+.115*sin(k*pi/6), ALTO) for k in range(12)], 'reja', (0, 0, 1)) if d2 else None
    for y in (-1.45, -.70, .05, .80) if d2 else (): P.loft([[V((x*1.02, b, 4.0+(z-4.0)*1.03)) for x, z in arco(.58, 4.236)] for b in (y-.022, y+.022)], 'hollin')
    cajon(3.05, 4.30, .74, 4.15)
    for k in range(9) if d1 else (): P.box((-.66, 3.16+k*.125, 4.145), (.66, 3.20+k*.125, 4.165), 'negro', 0)
    cajon(4.44, 7.76, .82, 4.075)
    for yc in (5.28, 6.92): ventilador(yc, .71, 4.175)
    for x, y in ((-.72, -8.2), (.72, -8.2), (-.72, 8.2), (.72, 8.2), (.6, 2.55), (-.6, 2.55), (.6, -2.3), (-.6, -2.3)) if d1 else (): P.tube([(x, y-.05, 4.02), (x, y-.05, 4.09), (x, y+.05, 4.09), (x, y+.05, 4.02)], .010, 6, 'acero', bend=.04, seg=3)
    if d2: P.cyl((.62, -2.30, 4.0), (.62, -2.30, 4.17), .025, 8, 'acero'); P.lathe((-.35, 2.62, 4.0), (0, 0, 1), [(.10, 0), (.10, .05), (.03, .08), (0, .09)], 12, 'tapa')
    # ---- deposito de gasoleo, con el hueco de los calderines en el lado +X
    P.prism([(-1.30, .40), (-1.12, .18), (1.12, .18), (1.24, .30), (1.24, .43), (.66, .43), (.66, 1.24), (-1.30, 1.24)], 'y', -2.90, 4.18, 'tanque', .012 if d1 else 0)
    for y, e in ((-2.90, -1), (4.18, 1)): P.box((-1.20, y, .52), (1.20, y+e*.03, 1.24), 'tanque', 0)
    P.prism([(-3.86, .22), (-2.88, .22), (-2.88, .86), (-3.30, .84)], 'x', .70, 1.18, 'tanque')
    for a, b in ((-3.23, -.90), (-.80, 1.49)):                            # calderines de aire principales
        P.lathe((1.02, a, .745), (0, 1, 0), [(.12, 0), (.24, .035), (.31, .12), (.31, b-a-.12), (.24, b-a-.035), (.12, b-a)], 26, 'deposito')
        for y in (a+.42, b-.42) if d2 else (): P.lathe((1.02, y-.02, .745), (0, 1, 0), [(.313, 0), (.318, 0), (.318, .04), (.313, .04)], 26, 'bastidor', False); P.box((1.30, y-.02, .80), (1.335, y+.02, 1.25), 'bastidor', .003)
    lamina(P, [(-1.350, a, b) for a, b in ((-2.80, .62), (2.70, .62), (2.70, 1.17), (-2.80, 1.17))], '#uv', (-1, 0, 0), [tex.uv_rect(tex.BAT, u, v) for u, v in ((1, 0), (0, 0), (0, 1), (1, 1))]); P.box((-1.343, -2.82, .60), (-1.25, 2.72, 1.19), 'tanque', .008)
    for y in (-2.1, -1.0, .1, 1.2, 2.3) if d1 else (): P.box((-1.385, y-.05, 1.13), (-1.34, y+.05, 1.20), 'bastidor', .004); P.tube([(-1.345, y-.10, .70), (-1.385, y-.10, .72), (-1.385, y+.10, .72), (-1.345, y+.10, .70)], .009, 5, 'acero')
    if d2:                                                              # tuberias, valvulas y cajas del bajo bastidor
        P.tube([(1.28, -3.6, 1.16), (1.28, 1.55, 1.16), (1.28, 1.92, 1.14), (1.28, 1.95, .78), (1.28, 1.60, .74)], .024, 8, 'tubo', bend=.12); P.cyl((1.28, -2.45, 1.16), (1.28, -1.72, 1.16), .045, 10, 'tubo'); P.cyl((1.28, .1, 1.16), (1.28, .75, 1.16), .045, 10, 'tubo')
        for y, z, w, h, c in ((2.18, .86, .13, .30, 'bastidor'), (2.48, .92, .10, .26, 'bastidor'), (2.95, .95, .15, .22, 'negro')): P.box((.95, y-w, z-h), (1.33, y+w, z+h), c, .012)
        P.cyl((1.34, 2.10, 1.0), (1.36, 2.10, 1.0), .05, 12, 'tapa'); P.cyl((1.34, 2.55, .98), (1.34, 2.55, 1.16), .035, 10, 'verde'); P.box((.80, 1.72, .29), (1.36, 2.52, .47), 'hierro', .015); P.box((1.30, 2.66, 1.02), (1.38, 2.76, 1.20), 'verde', .008)
        for s in (1, -1):
            P.box((s*1.10, 3.78, .92), (s*1.36, 4.12, 1.22), 'negro', .012); P.box((s*1.05, -4.12, .84), (s*1.36, -3.72, 1.22), 'negro', .012)
            if s < 0: P.cyl((-1.33, -3.3, .72), (-1.33, -3.3, 1.18), .055, 10, 'tubo'); P.box((-1.36, 3.1, .80), (-1.08, 3.55, 1.20), 'bastidor', .012)
    for e in (1, -1):
        for s in (1, -1):                                               # escalerilla de la puerta
            if d2:
                for y in (7.60, 7.97): P.box((s*1.28, e*y-.012, .42), (s*1.36, e*y+.012, 1.24), 'bastidor', .003)
                for z in (.46, .76, 1.08): P.box((s*1.16, e*7.60, z), (s*1.375, e*7.97, z+.028), 'acero', .004)
        P.cyl((0, e*YB, .95), (0, e*YB, ZB+.02), .22, 14, 'negro')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bogie'; h = EMP/2; bv = .012 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        med = [(.55, .775), (.66, .67), (1.14, .67), (1.25, .775), (2.45, .775), (2.72, .84), (2.72, .95), (2.40, 1.03), (1.32, 1.03), (1.16, .975), (.64, .975), (.48, 1.03)] if d2 else [(2.45, .75), (2.72, .84), (2.72, .94), (2.40, 1.02)]
        P.prism([(y, z) for y, z in med]+[(-y, z) for y, z in med[::-1]], 'x', s*1.02, s*1.20, B, 0)       # larguero, mas bajo entre ejes
        for y in (-2.25, -1.55, -.35, .35, 1.55, 2.25) if d1 else (): P.box((s*1.19, y-.012, .79), (s*1.235, y+.012, 1.02), B, 0)
        for e in (1, -1) if d2 else (): P.cyl((s*1.335, e*1.52, .905), (s*1.335, e*1.92, .905), .048, 12, 'hierro'); P.cyl((s*1.335, e*1.92, .905), (s*1.335, e*2.30, .905), .026, 8, 'acero'); P.box((s*1.19, e*1.44, .84), (s*1.375, e*1.53, .97), B, .006)      # amortiguadores de lazo
        for y in (-h, 0, h):
            # caja de grasa con alas, un muelle helicoidal a cada lado y tapa redonda
            P.box((s*.98, y-.17, .36), (s*1.20, y+.17, .72), B, .02); P.box((s*1.0, y-.53, .335), (s*1.22, y+.53, .395), B, .01); P.lathe((s*1.19, y, RR), X, [(.135, 0), (.135, .045), (.115, .065), (.075, .068), (.07, .10), (0, .105)], 20, 'polvo' if d2 else B)
            if d1:
                for k in range(6): a = k*pi/3+.3; P.bolt((s*1.25, y+.098*cos(a), RR+.098*sin(a)), X, .012, 'acero')
            for k in (1, -1):
                q = lambda z: V((s*1.11, y+k*.38, z))
                if d1: P.coil(q(.395), q(.77), .100, .021, 5.2, 'muelle', seg=9, n=5); P.cyl(q(.395), q(.77), .055, 10, 'negro')
                else: P.cyl(q(.395), q(.77), .115, 10, 'muelle')
                if d2:                                                   # zapata y portazapata
                    y_ = y+k*(RR+.03); P.box((s*.81, min(y_, y_+k*.05), RR-.15), (s*.92, max(y_, y_+k*.05), RR+.15), 'hierro', .008); P.viga((s*.865, y_+k*.06, RR), (s*.865, y_+k*.10, .90), .05, .035, X, B, .003)
            if d2:                                                       # amortiguador vertical y cable de toma de tierra
                c = y+.205; P.cyl((s*1.255, c, .44), (s*1.255, c, .70), .042, 12, B); P.cyl((s*1.255, c, .70), (s*1.255, c, .93), .026, 8, 'acero'); P.box((s*1.17, c-.05, .90), (s*1.29, c+.05, .97), B, .006)
                P.tube([(s*1.26, y-.02, RR+.10), (s*1.34, y-.10, .80), (s*1.26, y-.26, .98)], .012, 6, 'cable', bend=.10)
        for y in (-.90, .90):                                            # apoyos secundarios de goma y metal
            if d1: P.lathe((s*1.06, y, 1.02), (0, 0, 1), [p for k in range(5) for p in ((.155, .038*k), (.155, .038*k+.022), (.135, .038*k+.025), (.135, .038*k+.035))], 20, 'goma')
            else: P.cyl((s*1.06, y, 1.02), (s*1.06, y, 1.21), .155, 14, 'goma')
            if d2: P.box((s*.90, y-.20, .98), (s*1.24, y+.20, 1.025), B, .008); P.box((s*1.18, y-.14, .52), (s*1.27, y+.14, .80), B, .015); P.cyl((s*1.26, y, .60), (s*1.31, y, .60), .055, 12, 'hierro')       # articulacion de las bieletas
        if d2:
            # cilindros de freno, caja de bornas, panel atornillado y areneros
            for y in (-1.30, .45): P.cyl((s*1.18, y, .885), (s*1.36, y, .885), .085, 14, B, bev=.012 if d1 else 0); P.cyl((s*1.36, y, .885), (s*1.385, y, .885), .03, 8, 'acero')
            P.box((s*1.20, -1.12, .82), (s*1.33, -.94, 1.02), 'tubo', .012); P.box((s*1.20, .10, 1.03), (s*1.27, .66, 1.20), B, .006)
            if d1:
                for j in range(5):
                    for z in (1.07, 1.16): P.bolt((s*1.27, .16+.11*j, z), X, .015, 'acero')
            for e in (1, -1):
                P.prism([(e*2.36, .70), (e*2.70, .76), (e*2.72, 1.08), (e*2.36, 1.12)], 'x', s*1.12, s*1.36, B, .008 if d1 else 0); P.tube([(s*1.20, e*2.50, .74), (s*1.10, e*2.52, .40), (s*.90, e*2.46, .20), (s*.87, e*2.38, .10)], .018, 7, 'cable', bend=.10)
            P.tube([(s*1.225, -2.3, .985), (s*1.225, 2.3, .985)], .014, 6, 'cable'); P.tube([(s*1.225, -2.3, .955), (s*1.225, 1.2, .955)], .009, 5, 'tubo')
            P.tube([(s*1.24, -.60, .97), (s*1.36, -.50, .82), (s*1.36, -.30, .62), (s*1.22, -.18, .50)], .018, 7, 'cable', bend=.14)
            for y, k in ((-1.95, .30), (1.35, -.26), (2.05, -.30)) if d1 else (): P.tube([(s*1.21, y, .99), (s*1.33, y+k*.3, 1.10), (s*1.35, y+k, .86), (s*1.24, y+k*1.2, .60)], .015, 6, 'cable', bend=.12)
    for y in (-2.66, -.90, .90, 2.66): P.box((-1.04, y-.10, .80), (1.04, y+.10, 1.0), B, .012)      # traviesas
    P.box((-.45, -.95, .84), (.45, .95, 1.03), 'negro', .02)
    for y in (-h, 0, h):                                                 # un motor suspendido por la nariz en cada eje
        c = y+(.44 if y <= 0 else -.44); P.cyl((-.60, c, .60), (.60, c, .60), .335, 20, 'negro', bev=.03 if d1 else 0); P.box((-.62, min(y, c), .40), (.62, max(y, c), .76), 'negro', .03); P.box((.60, min(y, c)-.12, .27), (.76, max(y, c)+.12, .80), 'negro', .04)
def eje(P):
    p = [(.09, .77), (.09, .94), (.15, .94), (.18, .90), (.36, .885), (.45, .925), (.515, .932), (.5325, .925), (.5335, .87), (.537, .842), (.546, .828), (.5615, .818), (.5615, .806), (.548, .797), (.45, .797), (.42, .815), (.20, .83), (.15, .77)]
    for s in (1, -1):
        if P.lv < 2:
            k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n); P.c[k+3*n:k+4*n] = ['disco']*n       # el disco de freno va en la propia rueda
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .92), (.5335, .925), (.537, .842), (.5615, .81), (0, .797)], 44, 'rueda', False)
        P.cyl((s*.93, 0, 0), (s*1.03, 0, 0), .08, 12, 'acero')
        if P.lv == 0:
            for k in range(9): a = k*2*pi/9; P.cyl((s*.888, .30*cos(a), .30*sin(a)), (s*.896, .30*cos(a), .30*sin(a)), .016, 8, 'negro')
    P.cyl((-.80, 0, 0), (.80, 0, 0), .095, 14, 'polvo')

# ================= MATERIALES Y MONTAJE =================
def materiales():
    def img(n, cs): i = bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name = cs; return i
    m = bpy.data.materials.new('M_Euro4000'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = []
    for f_, cs in (('T_Euro4000_Color.png', 'sRGB'), ('T_Euro4000_Normal.png', 'Non-Color'), ('T_Euro4000_ORM.png', 'Non-Color')): q = N.new('ShaderNodeTexImage'); q.image = img(f_, cs); t.append(q)
    nm = N.new('ShaderNodeNormalMap'); sp = N.new('ShaderNodeSeparateColor'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    for a, c in ((t[0].outputs[0], mx.inputs[6]), (va.outputs[0], mx.inputs[7]), (mx.outputs[2], b.inputs['Base Color']), (t[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal']), (t[2].outputs[0], sp.inputs[0]), (sp.outputs[1], b.inputs['Roughness']), (sp.outputs[2], b.inputs['Metallic'])): L.new(a, c)
    g = bpy.data.materials.new('M_Cristal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .034, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .55; g.surface_render_method = 'BLENDED'
    f_ = bpy.data.materials.new('M_Faro'); f_.use_nodes = True; b = f_.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .92, .80, 1); b.inputs['Emission Color'].default_value = (1, .86, .66, 1); b.inputs['Emission Strength'].default_value = .5
    MAT.update({'m': m, '$cristal': g, '$faro': f_})

def forro(P):
    """forro interior de la cabina, con los mismos huecos de las ventanas"""
    C = Casco(); nariz(C, 1, -.05, True)
    for q, n in zip(C.f, range(len(C.f))): lamina(P, [C.v[i] for i in q], 'interior', C.n[3*n])

def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio('Euro_4000', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT):
        P.M = G.M = M; cabina(P, G)
        if lv < 2: forro(P)
    P.M = G.M = I4; centro(P, G); det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales')
    for o in (cj, det, cr): o.parent = root
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]; h = EMP/2
    for e, b, y in zip(ejes, (b1,)*3+(b2,)*3, (-h, 0, h, h, 0, -h)): e.parent = b; e.location = (0, y, 0)
    for i, e in ((1, -1), (2, 1)): o = vacio(f'Enganche_{i}', .2); o.parent = root; o.location = (0, e*YT, 1.06)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                          # chapas grandes o de muchos lados: un solo tono, sin sombras triangulares
        if (len(p.vertices) > 4 and p.area > .1) or p.area > 1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    uv = np.empty(len(det.data.loops)*2, np.float32); det.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; y0, y1 = tex.NLA[1], tex.NLA[1]+tex.NLA[3]
    for i in np.where((uv[:, 0] > tex.X2) & (tex.N-uv[:, 1] > y0) & (tex.N-uv[:, 1] < y1))[0]: a[int(i)].color = (1, 1, 1, 1)      # los rotulos no llevan sombra: su fondo es el de la pintura
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))     # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', [(t, ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri, flush=True); return col

def main():
    t0 = time.time(); OUT = SAL+'/'; nv = [int(a) for a in sys.argv[1:]] or [0, 1, 2]; bpy.ops.wm.read_factory_settings(use_empty=True); materiales()     # python modelo.py 0 = solo LOD0, para probar
    for lv in nv:
        c = montar(lv); print(f'  {time.time()-t0:.0f} s', flush=True)
        if lv:                                                          # texturas mas pequenas en los niveles lejanos
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for o in bpy.data.objects: o.select_set(o.name in c.objects)
        pose_ = {o: o.rotation_euler.copy() for o in c.objects}
        bpy.ops.export_scene.gltf(filepath=OUT+f'Euro_4000_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=91, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
        for o, g in pose_.items():
            if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(t, 'is_solo', False), setattr(t, 'mute', True)) for t in o.animation_data.nla_tracks]
            o.rotation_euler = g
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection
    for n in ('LOD1', 'LOD2'):
        if n in vl.children: vl.children[n].hide_viewport = True; bpy.data.collections[n].hide_render = True
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 31; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Euro_4000.blend', compress=True); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
