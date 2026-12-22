"""Renfe 333-074: geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la Euro 4000, que importa un modulo con el mismo nombre
sp_ = importlib.util.spec_from_file_location('r335', os.path.join(AQUI, '../../euro_4000/fuente/modelo.py')); eu = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(eu)
MAT = eu.MAT                                                            # constructor de mallas, oclusion y pistas: compartidos con las demas maquinas
from mathutils import Vector as V, Matrix
from mathutils.geometry import delaunay_2d_cdt
from scipy.interpolate import PchipInterpolator
P3, Casco, lamina, marco, objeto, pista, oclusion, UVR, roundpoly, bis, densa, rr = eu.P3, eu.Casco, eu.lamina, eu.marco, eu.objeto, eu.pista, eu.oclusion, eu.UVR, eu.roundpoly, eu.bis, eu.densa, eu.rr
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- medidas publicadas
TOPES, ALTO, RR, PIV, EMP, W = 20.70, 4.28, .508, 12.40, 4.00, 3.06/2; YB, YT = PIV/2, TOPES/2
# ---- medidas tomadas de las fotos (ver README)
YC, ZC, ZT, TA, ES = 8.10, 2.80, 4.11, .313, .11                        # corte de la cabina, quiebro del costado, techo, inclinacion del costado alto, estrechamiento de la cabina
ZB, ZN, TOP = 1.25, .80, 3.70                                           # bajo de la caja, bajo del testero y altura donde empieza la tapa del techo
PER = np.array([(0, 9.70), (.80, 9.735), (1.29, 9.757), (1.60, 9.868), (1.66, 9.873), (2.0, 9.875), (2.80, 9.875), (2.83, 9.862), (2.975, 9.808), (3.655, 9.612), (3.76, 9.565), (3.86, 9.49), (3.94, 9.39), (4.01, 9.24), (4.07, 9.0), (4.11, 8.6), (4.4, 6.)])   # perfil del testero en el eje
YF = PchipInterpolator(*PER.T); DYF = YF.derivative()

# ================= SUPERFICIE DE LA CAJA =================
def suave(a, b, r): h = np.clip(r-np.abs(a-b), 0, None); return np.maximum(a, b)+h*h/(4*r)
def f(x, y, z):
    """negativa dentro. Costado con quiebro, testero abombado y techo en arco"""
    x, y, z = np.abs(np.asarray(x, float)), np.abs(np.asarray(y, float)), np.asarray(z, float); w = W-ES*np.maximum(0, y-YC)
    S_ = np.maximum(x-w, (x-w+TA*(z-ZC))/math.sqrt(1+TA*TA)); F_ = (y-YF(z)+.115*x*x)/np.sqrt(1+DYF(z)**2)
    return suave(suave(F_, S_, .42-.17*np.clip((z-2.75)/.1, 0, 1)), z-(ZT-.21*x*x-.025*x**4), .10)
eu.f = f; F, S, T, normales = eu.F, eu.S, eu.T, eu.normales             # puntos del testero, del costado y del techo sobre esta superficie
def SN(s, y, z, o=0.): p = S(s, y, z); return p+eu.NM(p)*o              # lo mismo, separado o metros hacia fuera

def piel(C, borde, lineas, huecos, rejilla, mapa, uvf, sep, vuelta=False, quiebro=ZC):
    """malla una carta 2D con huecos y la lleva a la superficie. La normal se mide un poco dentro de cada triangulo: asi los quiebros quedan vivos"""
    vs, es, sg = [], [], []
    for L, cer in [(borde, True)]+[(h, True) for h in huecos]+[(l, False) for l in lineas]:
        b = len(vs); L = [np.asarray(p, float) for p in L]; vs += L; n = len(L)
        for i in range(n if cer else n-1): es.append((b+i, b+(i+1) % n)); sg.append((L[i], L[(i+1) % n]))
    g = np.asarray(rejilla, float).reshape(-1, 2)
    if len(g):
        k = eu.dentro(g, borde)
        for h in huecos: k &= ~eu.dentro(g, h)
        g = g[k]
        for a, b in sg: g = g[eu.dist(g, a, b) > sep]
    R = delaunay_2d_cdt([V(p) for p in vs]+[V(p) for p in g], es, [], 1, 1e-6); q = np.array([tuple(p) for p in R[0]]); tr = np.array([t for t in R[2] if len(t) == 3]); c = q[tr].mean(1); k = eu.dentro(c, borde)
    for h in huecos: k &= ~eu.dentro(c, h)
    tr, c = tr[k], c[k]; p = mapa(q)[0]; d = c[:, None]-q[tr]; L = np.linalg.norm(d, axis=2, keepdims=True); m = q[tr]+d*np.minimum(.5, .006/np.maximum(L, 1e-9))
    k = np.abs(m[..., 1]-quiebro) < .006; m[..., 1] = np.where(k, quiebro+.006*np.sign(c[:, None, 1]-quiebro), m[..., 1]); n = mapa(m.reshape(-1, 2))[1].reshape(-1, 3, 3)      # cada lado del quiebro, con su normal
    for t, m in zip(tr, n): C.cara(p[t], -m if vuelta else m, uvf(p[t], m))

# ================= CAJA =================
PB = [(.079, 2.975), (1.150, 2.975), (.960, 3.660), (.079, 3.650)]; PBR = (.10, .05, .05, .10)                   # parabrisas del lado +X y radios de sus esquinas
VA = [(-9.52, 2.965), (-9.34, 2.965), (-9.09, 3.63), (-9.34, 3.63)]; VB = [(-9.25, 2.965), (-8.19, 2.985), (-8.14, 3.60), (-9.00, 3.63)]      # ventanilla: luna delantera y hoja corredera
REJ = [(-6.79, -4.65, 3.31, 3.65), (-4.01, -.55, 2.94, 3.65), (.39, 2.66, 2.94, 3.65), (3.47, 6.73, 2.94, 3.65)]  # la primera es la pequena, junto a la cabina 1
OVA = (-4.33, -.075, 3.09); OZ = (2.95, 3.615); VP = (-6.19, -5.84, 2.95, 3.21)                                   # ventanas ovaladas y ventanilla suelta
ACA = [(-6.82, -.44), (.45, 6.82)]; AZ = (1.63, 2.79); NER = 18                                                  # paneles acanalados
KU = 1.7; fi = lambda x, y: math.atan2(-y-YC, x)*KU                      # carta de la cabina: angulo alrededor de (0, -YC) y altura
KS = ((1, .985, .955, .92, .87, .80, .68, .52, .34, .17, 0), (1, .97, .90, .78, .55, .28, 0), (1, .90, .55, 0))   # anillos de la tapa del techo
def carta(q, off=0.):
    a, z = q[:, 0]/KU, q[:, 1]; t = bis(lambda t: f(t*np.cos(a), -YC-t*np.sin(a), z)-off, 0, 3.4); p = np.stack([t*np.cos(a), -YC-t*np.sin(a), z], 1); return p, normales(p)
def seccion(lv):
    """media seccion recta (x, z, t), con t = desarrollo desde el eje del techo hacia abajo; casa con el borde de la cabina"""
    xe = carta(np.array([(0., TOP)]))[0][0][0]; q = [(xe*k, T(xe*k, -YC).z) for k in KS[lv][::-1]]+[(S(1, 0, z).x, z) for z in ((3.67, ZC, ZB) if lv < 2 else (ZC, ZB))]
    t = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])]; return np.array([(x, z, k) for (x, z), k in zip(q, t)])

def nariz(C, lv, m, off=0., interior=False):
    """una cabina entera, dibujada hacia -Y; m = tira de textura del costado. Con interior=True hace el forro"""
    h = (.085, .15, .40)[lv]; um = pi*KU; mapa = lambda q: carta(q, off); ue = fi(*F(1.27, 2.0)[:2])      # ue: frontera entre las texturas de costado y de frente
    def uvf(p, n):
        if interior: return [tex.sw('interior')]*3
        c = p.mean(0); return [tex.uv_frente(a[0], a[2]) for a in p] if ue < fi(c[0], c[1]) < um-ue else [tex.uv_lado(a[1], a[2], m) for a in p]
    l_ = lambda s, y, z: (fi(*S(s, y, z, off)[:2]), z); d2 = (.16, .25, .6)[lv]; nr = (4, 2, 1)[lv]
    hue = [[l_(s, y, z) for y, z in densa(roundpoly(L, r if lv < 2 else 0, nr), d2)] for s in (1, -1) for L, r in ((VA, (.03, .05, .03, .03)), (VB, (.03, .12, .12, .03)))]+[[(fi(*F(s*x, z, off)[:2]), z) for x, z in densa(roundpoly(PB, PBR if lv < 2 else 0, nr), d2)] for s in (1, -1)]
    us = np.linspace(0, um, (49, 27, 11)[lv])
    recta = lambda a, b, n: [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n+1)]      # las lineas de costura siguen la curva: con solo dos puntos cortarian el morro
    nl = (48, 26, 10)[lv]
    if interior: top, bor, lin = 3.62, [(.02, 1.80), (um-.02, 1.80), (um-.02, 3.62), (.02, 3.62)], [recta((.03, ZC), (um-.03, ZC), nl)]
    else:
        ar = ((-8.68, 1.25), (-8.86, 1.225), (-9.02, 1.15), (-9.16, 1.05), (-9.27, .92), (-9.32, ZN)); ar = ar if lv == 0 else ar[::2]+ar[-1:] if lv == 1 else (ar[0], ar[2], ar[-1])      # paso de rueda
        top = TOP; e = [l_(1, y, z) for y, z in ((-YC, ZB),)+tuple(ar)]; e2 = [(um-u, z) for u, z in e[::-1]]; a, b = e[-1][0], e2[0][0]; n = max(8, round((b-a)/h)); zc = [z for z in seccion(lv)[:, 1] if ZB < z < top-.01]
        bor = [(0, z) for z in zc]+e+[(a+(b-a)*k/n, ZN) for k in range(1, n)]+e2+[(um, z) for z in zc[::-1]]+[(u, top) for u in us[::-1]]
        lin = [recta((0, ZC), (um, ZC), nl)]+[recta((u, ZN+.001), (u, ZC), (12, 7, 3)[lv]) for u in (ue, um-ue)]+([recta((a+.02, 1.625), (um-a-.02, 1.625), nl)] if lv < 2 else [])
    gu = np.linspace(0, um, max(10, round(um/h))); gz = np.linspace(ZN if not interior else 1.8, top, max(6, round((top-ZN)/h/.8))); G = [(u, z) for z in gz[1:-1] for u in gu[1:-1]]
    if not interior and lv < 2:                                         # mas columnas en la esquina
        c0, c1 = fi(1.45, -8.95), fi(1.08, -9.74); G += [(c, z) for q in np.linspace(c0, c1, (9, 5)[lv]) for c in (q, um-q) for z in np.linspace(ZN+.05, 3.66, (13, 6)[lv])]
    piel(C, bor, lin, hue, G, mapa, uvf, h*.42, interior)
    if interior: return
    A = np.array([0, -YC]); rg = [mapa(np.array([(u, top) for u in us]))[0]]      # tapa del techo
    for k in KS[lv][1:]: q = A+(rg[0][:, :2]-A)*k; rg.append(np.c_[q, bis(lambda z: f(q[:, 0], q[:, 1], z), 3.4, 4.7)])
    sg = -1 if m else 1
    for a, b in zip(rg, rg[1:]):
        na, nb = normales(a), normales(b)
        for i in range(len(a)-1):
            for t, n in (((a[i], a[i+1], b[i+1]), (na[i], na[i+1], nb[i+1])), ((a[i], b[i+1], b[i]), (na[i], nb[i+1], nb[i]))): C.cara(t, n, [tex.uv_techo(sg*p[0]*1.04, sg*p[1]) for p in t])

def acanalado(C, lv, s, y0, y1):
    """panel de nervios horizontales: la cresta queda a la anchura de la caja y el fondo, 20 mm por dentro"""
    z0, z1 = AZ; n = V((s, 0, 0)); uv = lambda y, z: tex.uv_lado(y, z, int(y > 0))
    if lv == 2: C.cara([(s*W, y0, z0), (s*W, y1, z0), (s*W, y1, z1), (s*W, y0, z1)], [n]*4, [uv(y0, z0), uv(y1, z0), uv(y1, z1), uv(y0, z1)]); return
    pr = [(z0, 0.)]; p = (z1-z0)/NER
    for i in range(NER): c = z0+p*(i+.5); pr += [(c-p*.42, -.020), (c-p*.10, -.020), (c+p*.06, 0.), (c+p*.40, 0.)] if lv == 0 else [(c-p*.26, -.020), (c+p*.23, 0.)]
    pr.append((z1, 0.))
    for (a, oa), (b, ob) in zip(pr, pr[1:]):
        m = V((s*(b-a), 0, -(ob-oa))).normalized(); m = (m+n*.25).normalized(); C.cara([(s*(W+oa), y0, a), (s*(W+oa), y1, a), (s*(W+ob), y1, b), (s*(W+ob), y0, b)], [m]*4, [uv(y0, a), uv(y1, a), uv(y1, b), uv(y0, b)])
    if lv == 0:
        for y, e in ((y0, 1), (y1, -1)): C.cara([(s*(W-.021), y, z0), (s*W, y, z0), (s*W, y, z1), (s*(W-.021), y, z1)], [(0, e, 0)]*4, [uv(y, z0)]*2+[uv(y, z1)]*2)

def caja(lv):
    C = Casco(); sec = seccion(lv); tt, xx, zz = sec[:, 2], sec[:, 0], sec[:, 1]; tz = lambda z: float(np.interp(-z, -zz, tt)); nr = (4, 2, 1)[lv]; r_ = lambda r: r if lv < 2 else 0
    for M, m in ((I4, 0), (ROT, 1)): C.M = M; nariz(C, lv, m)
    C.M = I4
    for s in (1, -1):
        def mapa(q): p = np.stack([s*np.interp(q[:, 1], tt, xx), q[:, 0], np.interp(q[:, 1], tt, zz)], 1); return p, normales(p)
        def uvf(p, n):
            if p[:, 2].mean() > 3.685: return [tex.uv_techo(s*np.interp(abs(a[0]), xx[:len(KS[lv])], tt[:len(KS[lv])]), a[1]) for a in p]
            m = int(p[:, 1].mean() > 0); return [tex.uv_lado(max(a[1], 0) if m else min(a[1], 0), a[2], m) for a in p]
        q = lambda P: [(y, tz(z)) for y, z in P]; hue = [q(rr(a, b, *AZ, 0, 1)) for a, b in ACA]
        if lv < 2: hue += [q(rr(*R, 0, 1)) for R in REJ]+[q(rr(y-.145, y+.145, *OZ, .143, nr+1)) for y in OVA]+[q(rr(*VP, .08, nr))]
        piel(C, [(-YC, 0), (YC, 0), (YC, tt[-1]), (-YC, tt[-1])], [[(-YC, t), (YC, t)] for t in tt[1:-1]]+[[(0, 0), (0, tt[-1])]], hue, [], mapa, uvf, .1, quiebro=tz(ZC))
        for a, b in ACA: acanalado(C, lv, s, a, b)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= DETALLES =================
def rotulo(P, R, fn, a0, a1, z0, z1, out): lamina(P, [fn(a0, z0), fn(a1, z0), fn(a1, z1), fn(a0, z1)], '#uv', out, UVR(R))       # a va de izquierda a derecha de quien mira
def luna(P, G, poly, fn, w, out, col='$cristal', o=-.016):
    """cristal con su junquillo de goma"""
    marco(P, poly, fn, -w, .014, -.045, .008, 'goma'); c = [fn(a, b, o) for a, b in poly]; m = V(sum(c, V())/len(c)); G.ab.add(G.npr); n = len(c)
    G.add(c+[m], [((i, (i+1) % n, n) if (c[i]-m).cross(c[(i+1) % n]-m).dot(V(out)) > 0 else ((i+1) % n, i, n)) for i in range(n)], col)
def peldano(P, s, y, z, w, h, fn):
    """hueco de apoyo para el pie, con su marco y su travesano"""
    X = (s, 0, 0); lamina(P, [fn(a, b, .004) for a, b in rr(y-w/2, y+w/2, z-h/2, z+h/2, 0, 1)], 'negro', X)
    if P.lv < 2: marco(P, rr(y-w/2, y+w/2, z-h/2, z+h/2, 0, 1), fn, -.022, .012, -.004, .020, 'gris'); P.viga(fn(y, z-h/2, .010), fn(y, z+h/2, .010), .03, .016, X, 'gris', 0); P.viga(fn(y-w/2, z, .010), fn(y+w/2, z, .010), .025, .016, X, 'gris', 0)

def cabina(P, G, uno):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; DF = V((0, -1, 0)); h = (.16, .25, .6)[lv]; nr = (4, 2, 1)[lv]; red = lambda L, r: densa(roundpoly(L, r if d2 else 0, nr), h)
    # ---- vierteaguas del quiebro, de lado a lado
    n = (40, 20, 10)[lv]; an = [pi*KU*k/n for k in range(n+1)]; A, B = (carta(np.array([(u, z) for u in an])) for z in (2.822, 2.868)); P.loft([[V(a[0]), V(a[0])+V(a[1])*.022, V(b[0])+V(a[1])*.022, V(b[0])] for a, b in zip(zip(*A), zip(*B))], 'gris')
    # ---- faro alto y su caja
    c = V((0, -9.675, 3.845)); P.lathe((0, -9.10, 3.845), DF, [(.172, 0), (.172, .56), (.160, .575), (.135, .575), (.128, .55)], 28, 'gris', False); P.lathe(c, DF, [(.132, -.03), (.06, -.055), (0, -.06)], 22, 'optica'); P.lathe(c, DF, [(.055, -.05), (.05, -.02), (0, -.008)], 14, '$faro')
    if d2: P.lathe(c, DF, [(.140, -.012), (.140, .004), (.122, .004), (.122, -.012)], 24, 'alu', False)
    for s in (1, -1):
        X = (s, 0, 0); Sd = lambda y, z, o=0.: SN(s, y, z, o); FS = lambda x, z, o=0.: F(s*x, z, o)
        # ---- parabrisas, luna lateral y hoja corredera
        luna(P, G, red(PB, PBR), FS, .020, DF); luna(P, G, red(VA, (.03, .05, .03, .03)), Sd, .018, X); luna(P, G, red(VB, (.03, .12, .12, .03)), Sd, .020, X)
        P.viga(Sd(-9.27, 2.93, .022), Sd(-9.02, 3.66, .022), .045, .030, X, 'negro', .004); P.viga(Sd(-8.61, 2.98, -.004), Sd(-8.50, 3.61, -.004), .035, .02, X, 'negro', 0)
        if d2: P.viga(Sd(-9.10, 2.925, .02), Sd(-8.45, 2.93, .02), .022, .05, X, 'gris', .003); P.viga(Sd(-9.30, 3.675, .012), Sd(-8.12, 3.665, .012), .018, .03, X, 'gris', .003)
        # ---- retrovisor: chapa grande delante de la hoja
        p = Sd(-9.03, 3.33, .17); q = roundpoly([(-.165, -.175), (.165, -.175), (.165, .175), (-.165, .175)], .06 if d2 else 0, 3 if d1 else 1); P.loft([[p+V((a*k, y, b*k)) for a, b in q] for y, k in ((-.03, .86), (-.018, 1.), (.018, 1.))], 'retro')
        lamina(P, [p+V((a*.88, .020, b*.88)) for a, b in q], 'espejo', (0, 1, 0))
        if d2:
            for z in (3.44, 3.22): P.tube([Sd(-9.18, z, .0), Sd(-9.12, z, .08), p+V((-s*.02, -.02, z-3.33))], .010, 5, 'negro')
        # ---- luces de galibo
        p = Sd(-9.44, 2.62, .0); P.box(p+V((-.03, -.035, -.035)), p+V((.03, .035, .035)), 'luzroja', .008); p = Sd(-9.46, 3.29, .02); P.box(p+V((-.045, -.03, -.025)), p+V((.045, .03, .025)), 'rojo', .006)
        # ---- faro bajo con su tambor y la luz de cola encima
        o = V((s*.972, -10.02, 1.526)); y0 = FS(.972, 1.526).y; q = y0-o.y; P.lathe(o, DF, [(.205, -q-.10), (.205, -.10), (.190, -.085), (.188, -.045), (.182, -.035)], 30, 'bastidor' if not d1 else 'negro', False); P.lathe(o, DF, [(.186, -.075), (.186, -.030), (.178, -.022), (.105, -.022)], 30, 'verde', False)
        P.lathe(o, DF, [(.106, -.024), (.102, -.002), (.072, .002), (.066, -.006)], 22, 'alu', False); P.lathe(o, DF, [(.068, -.008), (.045, .012), (0, .018)], 16, '$faro')
        if d1:
            for k in range(8): a = k*pi/4; P.bolt(o+V((.088*cos(a), -.001, .088*sin(a))), DF, .008, 'acero')
        P.box((s*.972-.115, -9.95, 1.735), (s*.972+.085, y0+.06, 1.85), 'negro', .010); P.box((s*.972-.035, -9.972, 1.755), (s*.972+.075, -9.94, 1.835), 'luzroja', .006)
        # ---- topes
        x = .975*s; P.box((x-.21, -9.80, .86), (x+.21, -9.62, 1.24), 'bastidor', .012); P.cyl((x, -9.78, 1.05), (x, -10.08, 1.05), .125, 18, 'bastidor'); P.cyl((x, -10.06, 1.05), (x, -10.31, 1.05), .098, 16, 'hierro')
        if d1:
            for a in (-.17, .17):
                for b in (.90, 1.20): P.bolt((x+a, -9.80, b), DF, .020, 'acero')
        q = roundpoly([(x-.27, .86), (x+.27, .86), (x+.27, 1.24), (x-.27, 1.24)], .05 if d2 else 0, 3 if d1 else 1); P.loft([[V((x+(a-x)*k, y, 1.05+(b-1.05)*k)) for a, b in q] for y, k in ((-10.285, 1.), (-10.325, 1.), (-10.338, .97), (-10.347, .55), (-YT, .0))], 'hierro')
        # ---- quitapiedras: chapa a franjas y aletas de esquina
        fr = [(0, ZN), (0, .27), (1.03, .27), (1.26, .57), (1.26, ZN)]; lamina(P, [V((s*a, -9.70, b)) for a, b in fr], '#uv', DF, [tex.uv_rect(tex.RAY, .5+s*a/2.6, (b-.27)/.54) for a, b in fr])
        for a, b in (((1.26, -9.70, ZN), (1.26, -9.70, .57)), ((1.26, -9.70, .57), (1.03, -9.70, .27))):
            q = [V((s*x_, y, z)) for x_, y, z in (a, b, (b[0]+.09, -9.34, b[2]+.05), (a[0]+.09, -9.34, a[2] if a[2] == ZN else a[2]+.05))]; lamina(P, q, 'amarillo', (s, -.4, -.3)); lamina(P, [v+V((-s*.012, .01, 0)) for v in q], 'negro', (-s, .4, .3))
        lamina(P, [V((s*a, -9.685, b)) for a, b in fr], 'negro', (0, 1, 0))
        # ---- mangas de freno, con sus llaves
        if d2:
            for x_, c in ((.37, 'azul'), (.55, 'rojo')):
                x_ *= s; P.cyl((x_, -9.70, .93), (x_, -9.83, .93), .032, 8, 'hierro'); P.box((x_-.012, -9.83, .94), (x_+.012, -9.805, 1.07), c, .004); P.tube([(x_, -9.82, .92), (x_, -9.94, .86), (x_+.02*s, -9.96, .62), (x_+.09*s, -9.90, .44), (x_+.17*s, -9.80, .50), (x_+.17*s, -9.72, .60)], .023, 8, 'goma', bend=.10)
        # ---- asideros de la esquina, puerta y pasamanos
        if d2:
            for y in (-9.24, -9.55):                                     # verticales; el pie de abajo busca la chapa, que ahi se mete hacia dentro
                q = Sd(y, 2.11, .055); g = Sd(y, 2.11)-q; P.tube([Sd(y, 2.12, -.01), q, V((q.x, q.y, 1.33)), next(V((q.x, q.y, 1.33))+g*t for t in np.arange(0, 6, .1) if f(q.x+g.x*t, q.y+g.y*t, 1.33) < -.008)], .011, 6, 'negro', bend=.03, seg=2)
            for y in (-7.60, -6.86): P.tube([Sd(y, 3.13, -.01), Sd(y, 3.11, .07), Sd(y, 2.86, .08), (s*(W+.075), y, 2.70), (s*(W+.075), y, 1.36), (s*(W-.01), y, 1.33)], .014, 7, 'negro', bend=.06, seg=3)
            P.viga(Sd(-7.62, 3.49, .012), Sd(-6.80, 3.49, .012), .022, .035, X, 'gris', .004); P.box((s*(W-.004), -7.46, 1.815), (s*(W+.022), -6.96, 1.835), 'acero', .003)
            P.box((s*(W-.01), -6.965, 2.43), (s*(W+.018), -6.93, 2.52), 'acero', .003); P.box((s*(W+.004), -7.02, 2.465), (s*(W+.032), -6.93, 2.485), 'acero', .003)
        lamina(P, [V((s*(W+.003), y, z)) for y, z in rr(-7.38, -7.04, 1.375, 1.515, .01, 1)], 'negro', X)
        # ---- estribos, placa de fabrica y numero de cabina
        peldano(P, s, -8.98, 2.065, .32, .27, Sd)
        if d2:
            if uno: rotulo(P, tex.PLA, lambda a, z: Sd(-8.45+s*a, z, .012), -.19, .19, 2.0, 2.25, X)
            rotulo(P, tex.UNO if uno else tex.DOS, lambda a, z: V((s*(W+.003), -7.21+s*a, z)), -.035, .035, 2.22, 2.325, X)
        # ---- limpiaparabrisas colgado del borde alto y surtidor
        if d2: P.cyl(FS(.80, 3.725, -.02), FS(.80, 3.725, .045), .022, 8, 'negro'); P.tube([FS(.80, 3.725, .04), FS(.36, 3.55, .03)], .009, 5, 'negro'); P.tube([FS(.62, 3.60, .012), FS(.12, 3.50, .012)], .010, 5, 'goma'); p = FS(.50, 2.925); P.box(p+V((-.022, -.06, -.02)), p+V((.022, .02, .035)), 'negro', .006)
        # ---- escalerilla colgada bajo la puerta
        if d2:
            for y in (-7.33, -6.86): P.tube([(s*(W-.16), y, 1.27), (s*(W-.05), y, 1.24), (s*(W-.03), y, 1.15), (s*(W-.03), y, .50)], .018, 7, 'tubo', bend=.05, seg=2)
            for z in (.52, .90): P.box((s*(W-.09), -7.33, z-.012), (s*(W-.01), -6.86, z+.012), 'tubo', .004)
            P.tube([(s*1.37, -9.36, .86), (s*1.40, -9.33, .60), (s*1.36, -9.20, .47), (s*1.22, -9.02, .45)], .013, 6, 'cable', bend=.08)
    # ---- piezas pequenas del testero
    p = F(0, 2.69); P.box(p+V((-.105, -.055, -.042)), p+V((-.01, .02, .042)), 'luzroja', .008); P.box(p+V((-.005, -.045, -.038)), p+V((.09, .02, .038)), 'gris', .008)
    if d2:
        for x, z in ((-.16, 2.60),): p = F(x, z); P.cyl(p+V((0, .02, 0)), p+V((0, -.06, 0)), .036, 10, 'negro'); P.box(p+V((-.03, -.085, -.06)), p+V((.03, -.04, .02)), 'acero', .008)
        P.tube([F(-.11, 1.81, -.01), F(-.11, 1.81, .05), F(.11, 1.81, .05), F(.11, 1.81, -.01)], .009, 6, 'negro', bend=.02, seg=2)
        q = [F(a, b, .004) for a, b in ((.30, 2.52), (.66, 2.52), (.66, 2.73), (.30, 2.73))]; lamina(P, q, 'verde', DF)
        for k in range(4): z = 2.535+.052*k; a, b = F(.33, z, .006), F(.63, z, .006); lamina(P, [a, b, b+V((0, 0, .022)), a+V((0, 0, .022))], 'negro', DF); lamina(P, [a+V((0, 0, .022)), b+V((0, 0, .022)), b+V((0, -.022, .010)), a+V((0, -.022, .010))], 'verde', (0, -.3, 1)); lamina(P, [a+V((0, -.022, .010)), b+V((0, -.022, .010)), b+V((0, 0, .022)), a+V((0, 0, .022))], 'verde', (0, -1, -.6))
        # tomas rojas del mando multiple y de la calefaccion
        p = F(.22, 1.49); P.box(p+V((-.10, -.075, -.055)), p+V((.09, .03, .055)), 'rojo', .012); P.cyl(p+V((-.15, -.045, 0)), p+V((.13, -.045, 0)), .013, 6, 'rojo'); p = F(.47, 1.485); P.lathe(p, DF, [(.085, -.03), (.085, .055), (.065, .085), (0, .09)], 18, 'rojo')
        # manguera gorda del lado izquierdo de quien conduce
        P.cyl((1.21, -9.79, 1.10), (1.21, -9.79, 1.42), .042, 12, 'negro'); P.box((1.17, -9.80, 1.18), (1.25, -9.58, 1.34), 'negro', .01); P.tube([(1.22, -9.80, 1.12), (1.23, -9.88, .80), (1.20, -9.93, .48), (1.05, -9.94, .33), (.88, -9.90, .42), (.84, -9.80, .72)], .020, 8, 'goma', bend=.14, seg=4)
        P.tube([(-.24, -9.72, .95), (-.24, -9.90, .92), (-.25, -9.95, .66), (-.27, -9.90, .42), (-.34, -9.74, .38)], .038, 9, 'tubo', bend=.12)
    # ---- gancho y husillo
    P.box((-.18, -9.80, .88), (.18, -9.66, 1.20), 'bastidor', .012); P.box((-.045, -10.10, .99), (.045, -9.75, 1.09), 'hierro', .012); P.tube([(0, -10.06, 1.05), (0, -10.18, 1.09), (0, -10.25, 1.05), (0, -10.25, .97), (0, -10.18, .95)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -10.11, .76), (x+.012, -10.03, 1.05), 'hierro', .006)
        P.cyl((-.10, -10.07, .77), (.10, -10.07, .77), .024, 8, 'hierro'); P.cyl((0, -10.07, .86), (0, -10.07, .50), .020, 8, 'hierro'); P.tube([(-.065, -10.07, .60), (-.07, -10.07, .43), (0, -10.07, .38), (.07, -10.07, .43), (.065, -10.07, .60)], .02, 7, 'hierro', bend=.05, seg=3)
    # ---- cierre del testero por detras y suelo del paso de rueda
    lamina(P, [(a, -9.26, b) for a, b in ((-1.36, ZN), (1.36, ZN), (1.36, 1.30), (-1.36, 1.30))], 'negro', (0, 1, 0)); lamina(P, [(x, y, ZN+.004) for x, y in ((-1.36, -9.26), (1.36, -9.26), (1.22, -9.46), (.7, -9.66), (-.7, -9.66), (-1.22, -9.46))], 'negro', (0, 0, -1))
    # ---- interior: suelo, tabique, pupitre y asientos
    lamina(P, [(-1.02, -9.66, 1.80), (1.02, -9.66, 1.80), (1.28, -9.35, 1.80), (1.44, -8.14, 1.80), (-1.44, -8.14, 1.80), (-1.28, -9.35, 1.80)], 'mesa', (0, 0, 1)); lamina(P, [(-1.46, -8.15, 1.8), (1.46, -8.15, 1.8), (1.46, -8.15, 2.8), (1.17, -8.15, 3.70), (.6, -8.15, 3.98), (-.6, -8.15, 3.98), (-1.17, -8.15, 3.70), (-1.46, -8.15, 2.8)], 'interior', DF)
    if d2:
        P.box((-1.12, -9.55, 1.80), (1.12, -9.15, 2.66), 'mesa', .04); P.box((-1.10, -9.20, 2.62), (-.12, -8.98, 2.72), 'mesa', .02)
        for x in (-.95, -.62, -.30): P.box((x-.12, -9.30, 2.70), (x+.12, -9.22, 2.88), 'negro', .01); lamina(P, [(x+a, -9.218, b) for a, b in ((-.09, 2.73), (.09, 2.73), (.09, 2.86), (-.09, 2.86))], 'marfil', (0, 1, 0))
        for x in (-.62, .62): P.box((x-.24, -8.78, 2.20), (x+.24, -8.36, 2.31), 'asiento', .03); P.box((x-.23, -8.44, 2.30), (x+.23, -8.32, 2.96), 'asiento', .03); P.cyl((x, -8.57, 1.80), (x, -8.57, 2.2), .06, 8, 'negro')
    # ---- bocina, del lado izquierdo de quien mira el testero, y ventilador redondo
    z = T(-.82, -8.25).z; P.lathe((-.82, -8.20, z+.115), DF, [(.0, 0), (.028, .005), (.030, .16), (.045, .27), (.090, .37), (.082, .37), (.02, .27)], 18, 'gris')
    if d2: P.cyl((-.82, -8.27, z-.03), (-.82, -8.27, z+.10), .022, 6, 'acero'); z = T(.42, -8.32).z; P.lathe((.42, -8.32, z-.03), (0, 0, 1), [(.10, 0), (.10, .055), (.085, .075), (0, .08)], 18, 'gris')

def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2
    for s in (1, -1):
        X = (s, 0, 0); Sd = lambda y, z, o=0.: S(s, y, z)+V((s, 0, TA)).normalized()*o; fn = lambda y, z, o=0.: V((s*(W+o), y, z))
        # ---- rejillas del costado alto
        for k, (y0, y1, z0, z1) in enumerate(REJ):
            o = -.030 if d2 else .006; R = tex.REJ if k else tex.MAL; m = max(1, round((y1-y0)/1.75)) if k else 1; L = y1-y0
            for j in range(m):
                a, b = y0+L*j/m, y0+L*(j+1)/m; q = [Sd(a, z0, o), Sd(b, z0, o), Sd(b, z1, o), Sd(a, z1, o)]; lamina(P, q, '#uv', X, UVR(R))
            if d2:
                marco(P, rr(y0, y1, z0, z1, 0, 1), Sd, -.018, .022, -.035, .012, 'gris')
                if k == 1: P.viga(Sd(-2.91, z0, .0), Sd(-2.91, z1, .0), .05, .03, X, 'gris', .003)
            if d1 and k:
                for j in range(1, m*3): y = y0+L*j/(m*3); P.viga(Sd(y, z0, -.018), Sd(y, z1, -.018), .014, .022, X, 'polvo', 0)
        # ---- ventanas ovaladas y ventanilla suelta: detras, chapa oscura de la sala de maquinas
        for q in [rr(y-.145, y+.145, *OZ, .143, (5, 3, 1)[lv]) for y in OVA]+[rr(*VP, .08, (4, 2, 1)[lv])]:
            if d2: luna(P, G, q, Sd, .014, X); lamina(P, [Sd(a, b, -.14) for a, b in q], 'interior', X)
            else: lamina(P, [Sd(a, b, .006) for a, b in q], 'mesa', X)
        # ---- panel central, estribos, tapones y marcas del bastidor
        if d2: rotulo(P, tex.CEN, lambda a, z: fn(s*a, z, .003), *((tex.CX0, tex.CX1) if s > 0 else (-tex.CX1, -tex.CX0)), tex.CZ0, tex.CZ1, X); rotulo(P, tex.NLA, lambda a, z: fn(4.85+s*a, z, .003), -.62, .62, 1.31, 1.595, X)
        for y in (-3.76, 3.76): peldano(P, s, y, 2.045, .32, .27, fn)
        if d2:
            for y in (-6.22, 6.22): P.lathe(fn(y, 1.315, -.02), X, [(.080, 0), (.080, .034), (.070, .044), (0, .046)], 16, 'gris')
            P.box(fn(-.41, 2.70, -.002), fn(-.36, 2.78, .014), 'negro', .003); P.box(fn(-.41, 1.79, -.002), fn(-.36, 1.85, .014), 'negro', .003)
        P.box((s*(W-.10), -8.05, ZB-.015), (s*(W-.003), 8.05, ZB+.03), 'bastidor', 0)
        # ---- cofres de baterias
        lamina(P, [(s*1.472, a, b) for a, b in ((-3.16, .55), (.04, .55), (.04, 1.25), (-3.16, 1.25))], '#uv', X, [tex.uv_rect(tex.BAT, u if s > 0 else 1-u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]); P.box((s*.70, -3.15, .555), (s*1.468, .03, 1.26), 'polvo', .006)
        # ---- argollas de izado
        for y in (-7.95, -7.12, -4.20, -2.0, 1.10, 2.72, 8.02) if d1 else (): z = T(.97, y).z; P.tube([(s*.97, y-.05, z-.02), (s*.97, y-.05, z+.05), (s*.97, y, z+.10), (s*.97, y+.05, z+.05), (s*.97, y+.05, z-.02)], .011, 6, 'gris', bend=.04, seg=3)
        if d2:                                                          # tuberias y equipo colgado entre los cofres y el bogie 2
            P.tube([(s*1.38, .10, 1.16), (s*1.38, 2.55, 1.16), (s*1.36, 2.75, 1.10), (s*1.30, 2.95, .95)], .022, 7, 'tubo', bend=.10); P.tube([(s*1.40, 1.55, 1.24), (s*1.40, 1.55, .42)], .028, 8, 'tubo'); P.tube([(s*1.34, -3.2, 1.02), (s*1.34, -3.45, .98), (s*1.34, -3.55, 1.27)], .02, 6, 'tubo', bend=.06)
            P.box((s*1.16, .55, .82), (s*1.40, .95, 1.22), 'bastidor', .012); P.box((s*1.18, 2.05, .92), (s*1.42, 2.40, 1.22), 'hierro', .012); P.cyl((s*1.30, 2.62, .72), (s*1.30, 2.62, 1.2), .09, 12, 'hierro'); P.cyl((s*1.28, .70, .62), (s*1.28, 1.30, .62), .11, 14, 'polvo', bev=.02 if d1 else 0)
    P.box((-W+.02, -8.08, ZB), (W-.02, 8.08, ZB+.05), 'negro', 0); P.box((-W+.12, -8.66, ZB+.01), (W-.12, 8.66, ZB+.05), 'negro', 0)
    # ---- deposito de gasoleo, bajo el centro
    P.prism([(-1.06, .42), (-.90, .27), (.90, .27), (1.06, .42), (1.06, 1.24), (-1.06, 1.24)], 'y', .02, 3.02, 'deposito', .015 if d1 else 0); P.box((-.72, -3.10, .42), (.72, .02, 1.24), 'deposito', 0)
    if d2:
        for y in (.75, 1.5, 2.25): P.box((-1.07, y-.03, .40), (1.07, y+.03, .46), 'bastidor', .004)
    # ---- techo, del extremo 1 al 2: resistencias del freno, carenado, escape, y los tres ventiladores en su carenado
    arco = lambda w, zc, ca, n: [(w*(2*k/n-1), zc-ca*(2*k/n-1)**2) for k in range(n+1)]; nt = (8, 4, 2)[lv]; UP = (0, 0, 1)
    def tapa(secs, col):
        """carenado: secciones (y, semiancho arriba, altura en el eje, caida en el borde, vuelo del pie)"""
        P.loft([[V((-w-e, y, T(w+e, y).z-.03)), *[V((x, y, z)) for x, z in arco(w, zc, ca, nt)], V((w+e, y, T(w+e, y).z-.03))] for y, w, zc, ca, e in secs], col)
    def ventilador(a):
        """marco arqueado con los extremos redondeados, y la rejilla con las aspas debajo"""
        b = a+1.25; cz = lambda x: ALTO-.003-.09*(x/.62)**2; ex = ((0, .60, .10), (.03, .61, .05), (.10, .62, .008), (.16, .62, 0)) if d1 else ((0, .60, .09), (.10, .62, 0)); X_ = np.linspace(-1, 1, nt+1)
        P.loft([[V((-w, y, 4.02)), *[V((x*w, y, cz(x*w)-dz)) for x in X_], V((w, y, 4.02))] for y, w, dz in [(a+u, w, dz) for u, w, dz in ex]+[(b-u, w, dz) for u, w, dz in ex[::-1]]], 'negro')
        for x0, x1 in zip(X_*.54, X_[1:]*.54): lamina(P, [(x0, a+.17, cz(x0)+.003), (x1, a+.17, cz(x1)+.003), (x1, b-.17, cz(x1)+.003), (x0, b-.17, cz(x0)+.003)], '#uv', UP, [tex.uv_rect(tex.VEN, (x+.54)/1.08, v) for x, v in ((x0, 0), (x1, 0), (x1, 1), (x0, 1))])
        if d2:
            for e in (1, -1): P.box((e*.63-.012, a+.60, 4.10), (e*.63+.012, a+.65, 4.20), 'bastidor', .003)
    CA = ((0, .84, 4.10, .12, .12), (.26, .88, 4.185, .16, .14)); tapa([(-6.98+u, *q) for u, *q in CA]+[(-4.36-u, *q) for u, *q in CA[::-1]], 'gris'); ventilador(-5.72)      # freno electrico: caja estrecha y ventilador
    P.box((-.74, -6.55, 4.0), (.74, -5.87, 4.20), 'negro', .012); lamina(P, [(a, -6.552, b) for a, b in ((-.70, 4.10), (.70, 4.10), (.70, 4.19), (-.70, 4.19))], 'reja', (0, -1, 0))
    if d1:
        for x in np.linspace(-.7, .7, 15): P.box((x-.006, -6.565, 4.06), (x+.006, -6.545, 4.195), 'bastidor', 0)
    P.box((-.32, -1.65, 4.02), (.32, -.55, 4.165), 'negro', .012)
    if d2: lamina(P, [(a, b, 4.167) for a, b in ((-.26, -1.58), (.26, -1.58), (.26, -.62), (-.26, -.62))], 'reja', UP); P.box((-.26, -1.13, 4.12), (.26, -1.07, 4.172), 'hierro', 0); P.cyl((0, -.46, 4.05), (0, -.46, 4.19), .055, 10, 'gris')
    tapa([(2.88+u, *q) for u, *q in CA]+[(7.90-u, *q) for u, *q in CA[::-1]], 'gris')      # radiadores, con sus tres ventiladores
    for k in range(3): ventilador(3.92+1.335*k)
    if d2: z = T(-.5, .9).z; P.lathe((-.5, .9, z-.02), UP, [(.09, 0), (.09, .05), (.03, .08), (0, .09)], 12, 'gris'); z = T(.45, 1.9).z; P.box((.25, 1.65, z-.05), (.65, 2.15, z+.035), 'techo', .01)
    for e in (1, -1): P.cyl((0, e*YB, .92), (0, e*YB, ZB+.02), .24, 14, 'negro')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bogie'; h = EMP/2; bv = .012 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        # larguero fundido: viga alta y placas que bajan entre los ejes
        P.prism([(-2.62, .80), (-2.36, .74), (2.36, .74), (2.62, .80), (2.62, .92), (2.45, .97), (-2.45, .97), (-2.62, .92)], 'x', s*1.05, s*1.20, B, bv)
        for a, b in ((-1.62, -.44), (.44, 1.62)): P.prism([(a, .75), (a+.05, .52), (a+.14, .475), (b-.14, .475), (b-.05, .52), (b, .75)], 'x', s*1.06, s*1.225, B, bv)
        if d2:
            for y in (-1.28, -.78, .78, 1.28): P.box((s*1.215, y-.16, .55), (s*1.245, y+.16, .84), B, .006)
        for y in (-h, 0, h):
            # caja de grasa redonda entre sus guias, dos muelles y tirante inferior
            P.box((s*1.0, y-.19, .33), (s*1.20, y+.19, .74), B, .02); P.lathe((s*1.18, y, RR), X, [(.165, 0), (.165, .06), (.150, .085), (.105, .092), (.10, .108), (0, .112)], 22, 'polvo')
            if d1:
                for k in range(6): a = k*pi/3+.3; P.bolt((s*1.268, y+.128*cos(a), RR+.128*sin(a)), X, .013, 'acero')
            for k in (1, -1):
                q = lambda z: V((s*1.13, y+k*.285, z))
                if d1: P.coil(q(.39), q(.75), .078, .017, 5.6, 'muelle', seg=11, n=5); P.cyl(q(.39), q(.75), .045, 8, 'negro')
                else: P.cyl(q(.39), q(.75), .088, 10, 'muelle')
                P.box((s*1.05, y+k*.285-.10, .345), (s*1.21, y+k*.285+.10, .395), B, .008)
                if d2:                                                   # zapata y su timoneria
                    y_ = y+k*(RR+.02); P.box((s*.81, min(y_, y_+k*.05), RR-.17), (s*.93, max(y_, y_+k*.05), RR+.13), 'hierro', .008); P.viga((s*.87, y_+k*.06, RR), (s*.87, y_+k*.10, .88), .05, .035, X, B, .003)
            if d2: P.tube([(s*1.27, y-.05, RR+.12), (s*1.31, y-.14, .74), (s*1.24, y-.28, .95)], .011, 5, 'cable', bend=.08)
        # cilindros de freno: tambor grande y vastago
        for a, b, c, z in ((-1.16, -1.52, -2.18, .90), (.20, -.17, .66, 1.0), (2.40, 1.96, 2.88, .935)):
            o = V((s*1.27, 0, z)); g = 1 if c > b else -1; a, b = (b, a) if abs(c-b) > abs(c-a) else (a, b)      # b: la cara de donde sale el vastago
            P.cyl(o+V((0, a, 0)), o+V((0, b, 0)), .152, 20, 'bogie', bev=.018 if d1 else 0); P.cyl(o+V((0, b, 0)), o+V((0, c, 0)), .092, 12, 'bogie')
            if d2: m = (a+b)/2+(b-a)*.35; P.cyl(o+V((0, m-.02, 0)), o+V((0, m+.02, 0)), .166, 20, 'polvo'); P.cyl(o+V((0, c, 0)), o+V((0, c+(.10 if c > b else -.10), 0)), .030, 8, 'acero'); P.box((s*1.10, min(a, b)+.05, z-.18), (s*1.24, max(a, b)-.05, z-.02), B, .006)
        if d2:
            P.viga((s*1.24, -2.25, .66), (s*1.24, -1.42, .70), .075, .06, X, 'polvo', .01); P.tube([(s*1.235, -2.3, .985), (s*1.235, 2.3, .985)], .013, 6, 'tubo'); P.tube([(s*1.30, 2.86, .93), (s*1.32, 3.02, .88), (s*1.30, 2.98, .62), (s*1.20, 2.55, .47)], .016, 6, 'cable', bend=.12)
            for e in (1, -1): P.tube([(s*1.16, e*2.56, .92), (s*1.10, e*2.74, .66), (s*.92, e*2.66, .30), (s*.87, e*2.58, .12)], .020, 6, 'cable', bend=.12); P.box((s*1.0, e*2.52-.05, .60), (s*1.2, e*2.52+.09, .84), B, .01)
            P.tube([(s*1.22, -2.50, .58), (s*1.22, -2.86, .56), (s*1.10, -2.98, .56)], .022, 6, 'polvo', bend=.06)
    for y in (-2.50, -1.0, 1.0, 2.50): P.box((-1.08, y-.10, .74), (1.08, y+.10, .93), B, .012)      # traviesas
    P.box((-.50, -.95, .80), (.50, .95, .98), 'negro', .02); P.box((-1.05, -.22, .93), (1.05, .22, 1.06), B, .015)
    for y in (-h, 0, h):                                                 # un motor suspendido por la nariz en cada eje
        c = y+(.46 if y <= 0 else -.46); P.cyl((-.60, c, .57), (.60, c, .57), .33, 20, 'negro', bev=.03 if d1 else 0); P.box((-.62, min(y, c), .38), (.62, max(y, c), .74), 'negro', .03); P.box((.60, min(y, c)-.12, .25), (.76, max(y, c)+.12, .78), 'negro', .04)
def eje(P):
    p = [(.09, .77), (.09, .955), (.14, .955), (.17, .925), (.36, .885), (.425, .905), (.442, .932), (.507, .925), (RR, .87), (RR+.0035, .842), (RR+.0125, .828), (RR+.028, .818), (RR+.028, .806), (RR+.0145, .797), (.44, .797), (.41, .82), (.20, .84), (.15, .77)]
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .92), (RR, .925), (RR+.0035, .842), (RR+.028, .81), (0, .797)], 44, 'rueda', False)
        P.cyl((s*.93, 0, 0), (s*1.05, 0, 0), .085, 12, 'acero')
        if P.lv == 0:                                                    # agujeros del velo, para que se note el giro
            for k in range(6): a = k*pi/3; P.cyl((s*.880, .27*cos(a), .27*sin(a)), (s*.905, .27*cos(a), .27*sin(a)), .035, 10, 'negro')
    P.cyl((-.80, 0, 0), (.80, 0, 0), .095, 14, 'polvo')

# ================= MATERIALES Y MONTAJE =================
def materiales():
    def img(n, cs): i = bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name = cs; return i
    m = bpy.data.materials.new('M_Renfe333'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = []
    for f_, cs in (('T_Renfe333_Color.png', 'sRGB'), ('T_Renfe333_Normal.png', 'Non-Color'), ('T_Renfe333_ORM.png', 'Non-Color')): q = N.new('ShaderNodeTexImage'); q.image = img(f_, cs); t.append(q)
    nm = N.new('ShaderNodeNormalMap'); sp = N.new('ShaderNodeSeparateColor'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    for a, c in ((t[0].outputs[0], mx.inputs[6]), (va.outputs[0], mx.inputs[7]), (mx.outputs[2], b.inputs['Base Color']), (t[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal']), (t[2].outputs[0], sp.inputs[0]), (sp.outputs[1], b.inputs['Roughness']), (sp.outputs[2], b.inputs['Metallic'])): L.new(a, c)
    g = bpy.data.materials.new('M_Cristal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .034, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .55; g.surface_render_method = 'BLENDED'
    f_ = bpy.data.materials.new('M_Faro'); f_.use_nodes = True; b = f_.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .92, .80, 1); b.inputs['Emission Color'].default_value = (1, .86, .66, 1); b.inputs['Emission Strength'].default_value = .5
    MAT.update({'m': m, '$cristal': g, '$faro': f_})

def forro(P):
    """forro interior de la cabina, con los mismos huecos de las ventanas"""
    C = Casco(); nariz(C, 1, 0, -.05, True)
    for n, q in enumerate(C.f): lamina(P, [C.v[i] for i in q], 'interior', C.n[3*n])

def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio('Renfe_333', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT):
        P.M = G.M = M; cabina(P, G, M is I4)
        if lv < 2: forro(P)
    P.M = G.M = I4; centro(P, G); det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales')
    for o in (cj, det, cr): o.parent = root
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]; h = EMP/2
    for e, b, y in zip(ejes, (b1,)*3+(b2,)*3, (-h, 0, h, h, 0, -h)): e.parent = b; e.location = (0, y, 0)
    for i, e in ((1, -1), (2, 1)): o = vacio(f'Enganche_{i}', .2); o.parent = root; o.location = (0, e*YT, 1.05)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                          # chapas grandes o de muchos lados: un solo tono, sin sombras triangulares
        if (len(p.vertices) > 4 and p.area > .1) or p.area > 1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    uv = np.empty(len(det.data.loops)*2, np.float32); det.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; uv[:, 1] = tex.N-uv[:, 1]
    for R in (tex.CEN, tex.NLA, tex.UNO, tex.DOS):                      # los rotulos no llevan sombra: su fondo es el de la pintura
        for i in np.where((uv[:, 0] > R[0]) & (uv[:, 0] < R[0]+R[2]) & (uv[:, 1] > R[1]) & (uv[:, 1] < R[1]+R[3]))[0]: a[int(i)].color = (1, 1, 1, 1)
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
        bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_333_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=91, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
        for o, g in pose_.items():
            if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(t, 'is_solo', False), setattr(t, 'mute', True)) for t in o.animation_data.nla_tracks]
            o.rotation_euler = g
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection
    for n in ('LOD1', 'LOD2'):
        if n in vl.children: vl.children[n].hide_viewport = True; bpy.data.collections[n].hide_render = True
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 31; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_333.blend', compress=True); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
