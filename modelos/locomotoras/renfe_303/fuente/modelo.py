"""Renfe 303-032, antes 10332: locomotora diesel de maniobras con tres ejes acoplados por bielas. Geometria en tres niveles de detalle, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, morro hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
El origen esta en el centro de los ejes extremos. No hay bogies: ejes y bielas cuelgan de la raiz."""
import os, sys, math, time, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, Matrix, P3, sin, cos, pi, co, geo, ROT; from mathutils.geometry import tessellate_polygon; tx = co.cargar('texturas_303', AQUI+'/texturas.py'); tex = tx.tex
aro = co.cargar('modelo_8000', co.RAIZ+'/coches/renfe_8000/fuente/modelo.py').aro; I4 = Matrix(); B, C = '@sucio', '@rojo'          # B, bajos; C, chapa verde sin rotulos
# ---- plano acotado
YV, YB = 4.30, 4.90; EJES = (-2.10, -.10, 2.10); YH, YC0, YC1, YR = -3.70, .60, 3.10, 3.70          # traviesa, topes, ejes; frente del capo, cabina y fin de la caja de atras
# ---- medido en el plano y en las fotos (ver README)
RR, RM = .60, .25; ZP0, ZP = 1.19, 1.30; A, RC, ZH, ZHT = tx.A, tx.RC, 3.06, 3.19; W, WE = 1.42, 1.515; ZE, ZC, ZALTO = 3.61, 4.12, 4.187; XB = 1.10          # rueda, manivela, piso; capo; semianchos; alero, cumbre y chimenea; plano de las bielas
VENT, PU = tx.VENT, tx.PU; ZV, ZD = (2.76, 3.52), (1.70, 3.54); RA = (W*W+(ZC-ZE)**2)/(2*(ZC-ZE)); arco = lambda x: ZC-RA+math.sqrt(RA*RA-x*x)          # arco de las viseras
LUNA = [(1.33, 3.12), (1.33, 3.50), (1.08, 3.76), (.66, 3.76), (.56, 3.66), (.56, 3.40), (.84, 3.12)]          # parabrisas del lado +X

def panel(P, fuera, S, col, out, huecos=(), uv=None):
    """poligono plano con huecos; S(a, b) lo lleva a su sitio y out dice hacia donde mira"""
    q = [fuera, *huecos]; pts = [p for c in q for p in c]; vs = [V(S(*p)) for p in pts]; fs = []
    for f in tessellate_polygon([[V((*p, 0)) for p in c] for c in q]):
        n = (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]])
        if n.length > 1e-7: fs.append(f if n.dot(V(out)) > 0 else f[::-1])
    P.ab.add(P.npr); P.add(vs, fs, col, [[(*uv(*pts[i]), 0) for i in f] for f in fs] if uv else None)
def malla(P, G, col='#uv', U=None, vuelta=False):
    m = len(G[0]); fs = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(len(G)-1) for j in range(m-1)]; fs = [f[::-1] for f in fs] if vuelta else fs; P.ab.add(P.npr); P.add([p for q in G for p in q], fs, col, U and [[(*U[k//m][k % m], 0) for k in f] for f in fs])
def rect(a, b, c, d, r=0, n=2): q = [(a, c), (b, c), (b, d), (a, d)]; return geo.roundpoly(q, r, n) if r else q
def marco(P, Q, S, g, col, o0, o1):
    """junquillo alrededor de un hueco cualquiera: Q, contorno del hueco; S(a, b, o)"""
    E = geo.offpoly(Q, g); m = len(Q); vs = [S(*p, o) for q, o in ((E, 0), (E, o1), (Q, o1), (Q, o0)) for p in q]; fs = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(3) for j in range(m)]
    q = [vs[i] for i in fs[m]]; n = (q[1]-q[0]).cross(q[2]-q[0]); fuera = S(*Q[0], 1.)-S(*Q[0], 0.); P.ab.add(P.npr); P.add(vs, fs if n.dot(fuera) > 0 else [f[::-1] for f in fs], col)
uvf = lambda u, z: tex.uv_zona(tex.Z['frentes'], u, tx.F1-z)
def persiana(P, S, a, b, z0, z1, col='@lado', paso=tx.PASO, o=.022):
    """lamas estampadas: S(y, z, separacion)"""
    if P.lv > 1: return
    p = paso*(1 if P.lv == 0 else 3); n = max(1, round((z1-z0)/p)); q = []
    for k in range(n): z = z0+k*(z1-z0)/n; q += [(z, .001), (z+.004, o), (z+(z1-z0)/n, .001)]
    for (za, oa), (zb, ob) in zip(q, q[1:]):
        if za < zb: P.ab.add(P.npr); v = [S(a, za, oa), S(b, za, oa), S(b, zb, ob), S(a, zb, ob)]; f = (v[1]-v[0]).cross(v[2]-v[0]).dot(S(a, za, 1)-S(a, za, 0)) > 0; P.add(v, [(0, 1, 2, 3) if f else (3, 2, 1, 0)], col)

# ================= CAPO =================
def contorno(o, lv):
    """planta del capo metida o: de la cabina en +X, por el morro, a la cabina en -X"""
    r = max(RC-o, .012); n = (5, 3, 1)[lv]; a = A-o; y = YH+o; c = [(a-r+r*cos(t), y+r-r*sin(t)) for t in np.linspace(0, pi/2, n+1)]; return [(a, YC0), *c]+[(-x, y_) for x, y_ in c[::-1]]+[(-a, YC0)]
def capo(P):
    d1, d2 = P.lv == 0, P.lv < 2; Q = contorno(0, P.lv); m = len(Q)//2; t = [0]
    for a, b in zip(Q[m-1::-1], Q[m-2::-1]): t.append(t[-1]+math.dist(a, b))
    x0 = Q[m-1][0]; T = [x0+k for k in t]                                         # desarrollo desde el centro del morro
    for s in (1, -1):                                                          # costado con sus rotulos, esquina y medio morro
        P.chapa((s*A, YH+RC, ZP), (s*A, YC0, ZP), (s*A, YC0, ZH), (s*A, YH+RC, ZH), 8, 2, '@lado', (s, 0, 0))
        G = [[V((s*x, y, z)) for x, y in [(0, YH)]+Q[m-1:0:-1]] for z in (ZP, ZH)]; us = [0]+T[:-1]; malla(P, G, '#uv', [[uvf(tx.U_MORRO+s*u, z) for u in us] for z in (ZP, ZH)], s < 0)
    R = [(0, ZH), (.008, ZH+.04), (.035, ZH+.075), (.10, ZH+.10), (.30, ZHT-.012)] if d2 else [(0, ZH), (.05, ZH+.08), (.30, ZHT-.012)]
    malla(P, [[V((*p, z)) for p in contorno(o, P.lv)] for o, z in R], C, vuelta=True); c = contorno(.30, P.lv); P.ab.add(P.npr); P.add([V((*p, ZHT-.012)) for p in c], [tuple(range(len(c)))[::-1]], C)
    P.box((-.42, -2.80, ZHT-.02), (.42, -.18, ZHT+.075), C, .02)
    if d2:
        g = contorno(-.028, P.lv); malla(P, [[V((*p, z)) for p in k] for k, z in ((contorno(-.001, P.lv), ZH-.03), (g, ZH-.03), (g, ZH-.008), (contorno(-.001, P.lv), ZH-.002))], 'verdeosc', vuelta=True)          # vierteaguas
        for y in np.linspace(-2.6, -.4, 4): P.box((-.45, y-.02, ZHT+.07), (.45, y+.02, ZHT+.088), C, 0)
        for x in (-.55, .55): P.tube([(x, YH+.30, ZHT-.03), (x, YH+.30, ZHT+.07), (x, YH+.36, ZHT+.10), (x, YH+.40, ZHT+.06)], .010, 6, 'negro', bend=.03)          # ganchos de izado
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(A+o), y, z)); cols = tx.COLS if s > 0 else tx.COLS[:4]
        for a, b in cols: persiana(P, S, a, b, 2.16, 2.96)
        if not d1: continue
        for a, b in tx.PUERTAS[:3 if s > 0 else 2]:
            z0 = 1.50 if a < -.7 else 1.80; P.box(S((a+b)/2-.012, z0+.02, 0), S((a+b)/2+.012, 2.96, .010), C, .003); P.box(S((a+b)/2+.03, 1.98, 0), S((a+b)/2+.055, 2.10, .035), 'acero', .004)
            for y in (a+.012, b-.012):
                for z in (z0+.15, 2.10, 2.85): P.cyl(S(y, z-.045, .008), S(y, z+.045, .008), .011, 6, 'verdeosc')
        P.lathe(S(-3.05, 1.46, 0), (s, 0, 0), [(.10, 0), (.10, .10), (.07, .13), (.004, .13)], 14, C); P.box(S(-3.42, 1.55, 0), S(-3.12, 1.80, .012), C, .003)          # tapa redonda del costado
    # ---- rejilla del radiador
    a, z0, z1 = .60, 2.07, 3.03; Y = YH; f = (0, -1, 0); P.chapa((-a, Y-.006, z0), (a, Y-.006, z0), (a, Y-.006, z1), (-a, Y-.006, z1), 1, 1, 'radiador', f)
    for q in ((-a-.03, z0-.03, a+.03, z0+.015), (-a-.03, z1-.015, a+.03, z1+.02), (-a-.03, z0, -a+.02, z1), (a-.02, z0, a+.03, z1)): P.box((q[0], Y-.045, q[1]), (q[2], Y+.002, q[3]), 'gris', .005)
    for q in ((-.014, z0, .014, z1), (-a, 2.535, a, 2.565)) if d2 else (): P.box((q[0], Y-.036, q[1]), (q[2], Y-.004, q[3]), 'gris', 0)
    if d1:
        for x in np.linspace(-a+.03, a-.03, 27): P.box((x-.004, Y-.022, z0), (x+.004, Y-.008, z1), 'negro', 0)
        for z in np.linspace(z0+.05, z1-.05, 13): P.box((-a, Y-.026, z-.004), (a, Y-.018, z+.004), 'negro', 0)
        for x in np.linspace(-a, a, 9): [P.bolt((x, Y-.045, z), f, .010, 'hierro') for z in (z0-.008, z1+.003)]
    if d2: P.box((-.20, Y-.035, 1.83), (.20, Y+.002, 1.855), 'negro', .004)
    foco(P, (0, YH+.10, 3.385), -1, .125)
def foco(P, c, s, r):
    """faro grande con su soporte; s = hacia donde alumbra"""
    c = V(c); D = (0, s, 0); P.lathe(c, D, [(r*.55, -.15), (r*.9, -.11), (r, -.04), (r, .06), (r*1.06, .06), (r*1.06, .085), (r*.86, .085), (r*.86, .06)] if P.lv < 2 else [(r*.7, -.14), (r, .07)], 20, 'gris'); P.lathe(c+V((0, s*.055, 0)), D, [(r*.88, 0), (r*.6, .02), (.004, .03)], 20, 'optica')
    if P.lv < 2: P.viga(c+V((0, 0, -r+.01)), c+V((0, 0, -r-.09)), .10, .03, D, 'negro', .004)
def armario(P):
    """armario con persianas, solo en el lado derecho, delante de la cabina"""
    x, y = -W, -.16; P.chapa((x, y, ZP), (x, YC0, ZP), (x, YC0, 3.02), (x, y, 3.02), 1, 1, '@lado', (-1, 0, 0)); P.chapa((x, y, ZP), (-A, y, ZP), (-A, y, 3.02), (x, y, 3.02), 1, 1, '#uv', (0, -1, 0), [(*uvl(q, z), 0) for q, z in ((W, ZP), (A, ZP), (A, 3.02), (W, 3.02))]); P.box((x-.02, y-.02, 3.015), (-A+.02, YC0, 3.045), C, .008)
    persiana(P, lambda y_, z, o=0.: V((x-o, y_, z)), .05, .42, 2.16, 2.96)
    if P.lv == 0: P.box((x-.012, -.10, 1.50), (x, .02, 2.98), C, .003)
# ================= CABINA =================
uvl = lambda x, z: tex.uv_lado(2.98+(abs(x)-A), z, 1)                          # chapas de frente: el trozo del costado de detras de la puerta, para que siga la franja
def cabina(P):
    d1, d2 = P.lv == 0, P.lv < 2; k = (3, 2, 1)[P.lv]; xs = np.linspace(-W, W, (15, 9, 7)[P.lv]); LU = [geo.roundpoly(LUNA, .07, k), geo.roundpoly([(-x, z) for x, z in LUNA], .07, k)]; VE, HU = rect(*VENT, *ZV, .06, k), rect(*PU, *ZD)
    alto = [(W, 3.05), *[(x, arco(x)) for x in xs[::-1]], (-W, 3.05)]
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0); hu = (VE, HU) if d2 else (); L = rect(YC0, YC1, ZP, ZE); panel(P, L, S, '#uv', X, hu, lambda y, z: tex.uv_lado(y, z, s))
        if d2:
            panel(P, L, lambda y, z: S(y, z, -.05), 'forro', (-s, 0, 0), hu); marco(P, VE, S, .022, 'gris', -.05, .012); marco(P, HU, S, .001, 'verdeosc', -.05, .002)
            h = rect(PU[0]+.10, PU[1]-.10, ZV[0], 3.44, .05, k); D = lambda y, z, o=0.: S(y, z, o-.03); q = rect(PU[0]-.005, PU[1]+.005, ZD[0]-.005, ZD[1]+.005); panel(P, q, D, '#uv', X, (h,), lambda y, z: tex.uv_lado(y, z, s)); panel(P, q, lambda y, z: D(y, z, -.025), 'forro', (-s, 0, 0), (h,)); marco(P, h, D, .018, 'goma', -.025, .008)
            P.box(S(PU[1]-.10, 2.22, -.03), S(PU[1]-.05, 2.34, .012), 'acero', .006); P.box(S(PU[0]-.02, 3.555, 0), S(PU[1]+.02, 3.575, .035), 'verdeosc', 0)
            for y, z1 in ((PU[0]-.045, 3.0), (PU[1]+.045, 3.0)): P.tube([S(y, z1, 0), S(y, z1, .06), S(y, 1.50, .06), S(y, 1.50, 0)], .014, 7, 'negro', bend=.04)          # asideros de la puerta
            P.box(S(PU[0]+.10, 1.42, -.001), S(PU[1]-.10, 1.58, .004), 'negro', 0); persiana(P, S, 2.55, 2.92, 2.07, 2.39)
        else: P.chapa(*[S(y, z, .004) for y, z in ((VENT[0], ZV[0]), (VENT[1], ZV[0]), (VENT[1], ZV[1]), (VENT[0], ZV[1]))], 1, 1, 'cristal', X); P.chapa(*[S(y, z, .004) for y, z in ((PU[0]+.1, ZV[0]), (PU[1]-.1, ZV[0]), (PU[1]-.1, 3.44), (PU[0]+.1, 3.44))], 1, 1, 'cristal', X)
        if d1:
            for z0, z1 in ((2.295, 2.495), (1.795, 1.995)): [P.bolt(S(1.37+a*.25, z), X, .008, 'acero') for a in (1, -1) for z in (z0+.02, z1-.02)]
    for y, e in ((YC0, -1), (YC1, 1)):                                          # frente y fondo
        S = lambda x, z, o=0.: V((x, y+e*o, z)); f = (0, e, 0)
        for s in (1, -1): x1 = A-.02 if e < 0 else 1.20; P.chapa(*[S(s*x, z) for x, z in ((x1, ZP), (W, ZP), (W, 3.05), (x1, 3.05))], 1, 1, '#uv', f, [(*uvl(x, z), 0) for x, z in ((x1, ZP), (W, ZP), (W, 3.05), (x1, 3.05))])
        panel(P, alto, S, C, f, LU if d2 else ())
        if d2:
            panel(P, [(W-.03, 1.71), *[(max(-W+.03, min(W-.03, x)), arco(x)-.04) for x in xs[::-1]], (-W+.03, 1.71)], lambda x, z: S(x, z, -.05), 'forro', (0, -e, 0), LU)
            for q, s in zip(LU, (1, -1)): marco(P, q, S, .025, 'goma', -.05, .014); P.viga(S(s*1.02, 3.10, .03), S(s*.90, 3.58, .03), .014, .012, f, 'negro', 0); P.box(S(s*1.02-.04, 3.06, 0), S(s*1.02+.04, 3.12, .05), 'negro', .006) if d1 else None
        else: [P.chapa(*[S(s*x, z, .006) for x, z in ((.60, 3.16), (1.31, 3.16), (1.31, 3.56), (.60, 3.74))], 1, 1, 'cristal', f) for s in (1, -1)]
    # ---- techo: faldon, persiana y tapa
    q = [(W, ZE), (1.03, 3.80), (.985, 3.955), (.55, 4.05), (0, 4.09)]; q = q if d2 else q[:3]+q[4:]; pe = q+[(-x, z) for x, z in q[-2::-1]]; ro = [(W-.01, ZE-.035), (W+.035, ZE-.035)]+pe+[(-W-.035, ZE-.035), (-W+.01, ZE-.035)]; malla(P, [[V((x, y, z)) for x, z in ro] for y in (YC0-.01, YC1+.01)], C, vuelta=True)
    malla(P, [[V((max(-W+.03, min(W-.03, x)), y, z-.04)) for x, z in pe] for y in (YC0+.03, YC1-.03)], 'forro') if d2 else None
    for s in (1, -1) if d2 else ():
        for i in range(3): persiana(P, lambda y, z, o=0.: V((s*(1.03-(z-3.80)*.29+o), y, z)), .72+.78*i, 1.44+.78*i, 3.825, 3.94, 'verdeosc', .03, .018)
    visera(P, YC0, -1, xs); visera(P, YC1, 1, xs)
    # ---- detras: columna con persiana y faro
    if d2: P.box((-.38, YC1-.01, 3.0), (.38, YC1+.06, 3.93), C, .012); persiana(P, lambda x, z, o=0.: V((x, YC1+.061+o, z)), -.33, .33, 3.12, 3.90, 'verdeosc', .045); foco(P, (0, YC1+.24, 3.44), 1, .125); P.box((-.05, YC1+.05, 3.30), (.05, YC1+.26, 3.33), 'negro', .004)
def visera(P, y, e, xs):
    """visera en arco: sale mas cuanto mas alta"""
    ex = lambda x: .03+.57*max(0., (arco(x)-ZE)/(ZC-ZE))**.62
    ar = [[V((x, y-e*.16, arco(x)+.028)) for x in xs], [V((x, y+e*ex(x), arco(x)+.028)) for x in xs], [V((x, y+e*ex(x), arco(x))) for x in xs], [V((x, y-e*.001, arco(x))) for x in xs]]
    malla(P, ar, C, vuelta=e < 0); q = ar[0]+[V((x, y-e*.16, max(ZE-.05, arco(x)-.20))) for x in xs[::-1]]; P.ab.add(P.npr); P.add(q, [tuple(range(len(q)))[::e]], C)
def chimenea(P):
    """funda de aluminio del escape, pegada a la cabina; va cerrandose hacia arriba"""
    n = (12, 8, 4)[P.lv]; G = [[V((-a*cos(t), YC0+.005-d*sin(t)**.8 if 0 < t < pi else YC0, z)) for t in np.linspace(0, pi, n+1)] for z, a, d in ((ZHT-.03, .40, .60), (3.60, .335, .545), (4.14, .265, .49))]
    malla(P, G, 'aluminio'); P.ab.add(P.npr); P.add(G[-1], [tuple(range(n+1))], 'negro'); P.lathe((0, YC0-.28, 4.10), (0, 0, 1), [(.17, 0), (.17, .055), (.20, .06), (.20, .08), (.15, ZALTO-4.10), (.12, ZALTO-4.10), (.11, .03)] if P.lv < 2 else [(.19, 0), (.17, ZALTO-4.10)], 18, 'negro')
    if P.lv == 0:
        for s in (1, -1):
            for i in range(9): z = ZHT+.06+.105*i; a = float(np.interp(z, [ZHT, 3.6, 4.14], [.40, .335, .265])); P.bolt((s*a*.985, YC0-.055, z), (s, -.3, 0), .008, 'acero')
def caja_atras(P):
    """armario de baterias: cuatro puertas y un cuerpo central mas salido"""
    d1, d2 = P.lv == 0, P.lv < 2; b, r, z1 = tx.BR, .07, 2.98; n = (4, 2, 1)[P.lv]; c = [(b-r+r*cos(t), YR-r+r*sin(t)) for t in np.linspace(0, pi/2, n+1)]; u = b-r+r*np.linspace(0, pi/2, n+1)
    for s in (1, -1):
        P.chapa((s*b, YC1, ZP), (s*b, YR-r, ZP), (s*b, YR-r, z1), (s*b, YC1, z1), 1, 1, '@lado', (s, 0, 0)); Q = [(0, YR)]+c[::-1]; us = [0]+list(u[::-1]); malla(P, [[V((s*x, y, z)) for x, y in Q] for z in (ZP, z1)], '#uv', [[uvf(tx.U_TRAS-s*a, z) for a in us] for z in (ZP, z1)], s > 0)
    P.box((-b-.025, YC1, z1-.01), (b+.025, YR+.03, z1+.045), C, .018)
    if d2:
        w, o = .44, .075; m = 4 if d1 else 2; q = [(w-o*(1-cos(t)), YR+o*sin(t)) for t in np.linspace(0, pi/2, m+1)]; q = q+[(-x, y) for x, y in q[::-1]]; malla(P, [[V((x, y, z)) for x, y in q] for z in (ZP, z1)], '#uv', [[uvf(tx.U_TRAS-x, z) for x, y in q] for z in (ZP, z1)]); P.box((-w-.02, YR-.02, z1-.012), (w+.02, YR+o+.025, z1+.043), C, .012)
        for s in (1, -1): P.box((s*.52, YR, 2.10), (s*.56, YR+.03, 2.22), 'acero', .005)
        P.tube([(-.16, YR+o, 1.98), (-.16, YR+o+.04, 1.98), (.16, YR+o+.04, 1.98), (.16, YR+o, 1.98)], .010, 6, 'negro', bend=.02); [P.lathe((x, 3.42, z1+.04), (0, 0, 1), [(.11, 0), (.11, .02), (.06, .05), (.004, .055)], 14, C) for x in (-.55, .55)]
    if d1:
        for s in (1, -1):
            for x in (.47, 1.24): [P.cyl((s*x, YR+.004, z-.05), (s*x, YR+.004, z+.05), .011, 6, 'verdeosc') for z in (1.70, 2.35, 2.88)]
def interior(P):
    d1 = P.lv == 0; X = W-.05; P.chapa((-X, YC0+.05, 1.71), (X, YC0+.05, 1.71), (X, YC1-.05, 1.71), (-X, YC1-.05, 1.71), 1, 1, 'suelo', (0, 0, 1))
    n = 8 if d1 else 5; q = [(-.62*cos(t), 1.10+.62*sin(t)) for t in np.linspace(0, pi, n)]; P.prism([(-.62, YC0+.05)]+q+[(.62, YC0+.05)], 'z', 1.71, 2.86, 'forro', .01 if d1 else 0); P.box((-.70, YC0+.05, 2.86), (.70, 1.28, 2.90), 'mesa', 0)          # armario redondo de los mandos
    P.prism([(YC0+.05, 2.90), (1.24, 2.90), (.98, 3.32), (.86, 4.0), (YC0+.05, 4.0)], 'x', -.27, .27, 'forro'); P.viga((0, 1.235, 2.93), (0, 1.0, 3.31), .46, .012, (0, .8, .5), 'negro', 0)
    if d1: [P.lathe((x, 1.20-(z-2.98)*.62+.012, z), (0, .84, .54), [(.045, 0), (.045, .012), (.004, .014)], 12, 'blanco') for x, z in ((-.13, 3.02), (0, 3.02), (.13, 3.02), (0, 3.20))]
    for s in (1, -1):
        P.box((min(s*.70, s*X), YC0+.05, 1.71), (max(s*.70, s*X), .98, 2.72), 'forro', 0); [P.cyl((s*x, .84, 2.72), (s*x, .92, 2.95), .012, 6, 'negro') for x in (.95, 1.12, 1.27)] if d1 else None
        P.box((s*1.0-.20, 2.42, 2.12), (s*1.0+.20, 2.78, 2.20), 'asiento', .02 if d1 else 0); P.box((s*1.0-.20, 2.76, 2.20), (s*1.0+.20, 2.82, 2.62), 'asiento', .02 if d1 else 0); P.cyl((s*1.0, 2.6, 1.71), (s*1.0, 2.6, 2.12), .045, 8, 'hierro')
def cristales(P):
    if P.lv > 1: return
    k = (3, 2, 1)[P.lv]
    for s in (1, -1):
        X = (s, 0, 0); panel(P, rect(*VENT, *ZV, .06, k), lambda y, z: V((s*(W-.03), y, z)), 'cristal', X); panel(P, rect(PU[0]+.10, PU[1]-.10, ZV[0], 3.44, .05, k), lambda y, z: V((s*(W-.045), y, z)), 'cristal', X)
        for y, e in ((YC0, -1), (YC1, 1)): panel(P, geo.roundpoly(LUNA, .07, k), lambda x, z: V((s*x, y-e*.03, z)), 'cristal', (0, e, 0))
def caja(P): capo(P); armario(P); cabina(P); chimenea(P); caja_atras(P)
# ================= BASTIDOR =================
def testero(P, k):
    """extremo hacia -Y: traviesa a rayas, topes, enganche, focos, barandilla y peldanos"""
    d1, d2 = P.lv == 0, P.lv < 2; Y = -YV; bw = tx.BR-.01; q = [(bw, ZP-.02), (bw, .64), (1.08, .33), (-1.08, .33), (-bw, .64), (-bw, ZP-.02)]
    panel(P, q, lambda x, z: V((x, Y, z)), '#uv', (0, -1, 0), (), lambda x, z: uvf(tx.U_VIGA+x, z+1.70)); panel(P, q, lambda x, z: V((x, Y+.03, z)), 'negro', (0, 1, 0)); n = len(q); P.ab.add(P.npr); P.add([V((x, y, z)) for y in (Y, Y+.03) for x, z in q], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], 'negro')
    P.box((-WE, Y-.012, ZP-.065), (WE, Y+.60, ZP), B, .006)
    pl.topes(P, Y, -YB, 1.02, 'rect', B); pl.enganche(P, Y, 1.0, B)
    for s in (1, -1):
        c = V((s*1.12, Y+.03, 1.415)); e = [(c.x+.17*cos(t), c.z+.085*sin(t)) for t in np.linspace(0, 2*pi, (17, 11, 7)[P.lv])[:-1]]; P.prism(e, 'y', c.y-.10, c.y+.06, 'gris', .012 if d1 else 0); [P.lathe(c+V((x, -.10, 0)), (0, -1, 0), [(.060, 0), (.060, .012), (.035, .024), (.004, .028)] if d2 else [(.06, 0), (.03, .02)], 14, m) for x, m in ((s*.075, 'optroja'), (-s*.075, 'optica'))]; P.box((c.x-.03, c.y-.03, ZP), (c.x+.03, c.y+.03, 1.34), 'negro', 0)
        # ---- escalerilla de esquina
        y0, y1 = Y+.03, -YR+.02
        for z in (.95, .66, .37): P.box((min(s*1.16, s*WE), y0, z-.018), (max(s*1.16, s*WE), y1, z), B, .004)
        for y in (y0, y1): P.viga((s*(WE-.02), y, ZP-.06), (s*(WE-.02), y, .34), .05, .016, (0, 1, 0), B, .003); d2 and P.viga((s*1.18, y, ZP-.06), (s*1.18, y, .34), .05, .016, (0, 1, 0), B, .003)
        if d2: P.cyl((s*(WE-.05), -YR+.03, ZP), (s*(WE-.05), -YR+.03, 2.26), .014, 7, 'negro')          # poste junto al capo
    # ---- barandilla
    x = 1.36; y = Y+.04; P.tube([(-x, y+.42, 2.24), (-x, y, 2.24), (x, y, 2.24), (x, y+.42, 2.24)], .015, 7, 'negro', bend=.08)
    if k < 0: P.tube([(-x, y+.42, 1.76), (-x, y, 1.76), (x, y, 1.76), (x, y+.42, 1.76)], .013, 7, 'negro', bend=.08)
    for x_ in (-x, 0, x) if k < 0 else (-x, x): P.cyl((x_, y, ZP), (x_, y, 2.24), .014, 7, 'negro')
    for s in (1, -1): P.cyl((s*x, y+.42, ZP), (s*x, y+.42, 2.24), .014, 7, 'negro')
    if d2:                                                                    # manga blanca del freno
        for s, z in ((.33, 1.08), (-.42, 1.05)): P.cyl((s, Y+.02, z), (s, Y-.10, z), .028, 8, 'hierro'); P.tube([(s, Y-.08, z), (s+.04, Y-.17, z-.06), (s+.13, Y-.17, z-.40), (s+.05, Y-.09, z-.58), (s-.04, Y-.04, z-.50)], .024, 8, 'manga' if s > 0 else 'goma', bend=.10)
    # ---- arenero de la esquina, detras de la escalerilla
    for s in (1, -1) if d2 else (): P.loft([[(s*x_, y_, z) for x_, y_ in ((a, -3.66), (b, -3.66), (b, c), (a, c))][::s] for z, a, b, c in ((.62, .92, 1.08, -3.42), (.86, .86, 1.12, -3.22), (ZP0, .86, 1.12, -3.12))], B); P.tube([(s*1.0, -3.52, .64), (s*1.0, -3.40, .40), (s*.80, -2.80, .12)], .020, 7, 'hierro', bend=.10); P.box((s*.70, -3.62, .22), (s*.80, -3.56, .72), B, .004)          # y quitapiedras
def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2; P.box((-W, -YV+.55, ZP-.03), (W, YV-.55, ZP), B, 0)
    for s in (1, -1):
        X = (s, 0, 0); P.box((s*(W-.03), -YV+.55, ZP0), (s*W, YV-.55, ZP-.002), B, .004)
        q = [(-YV+.05, ZP-.04), (-YV+.05, .72), (-3.2, .52)]+[p for y in EJES for p in ((y-.55, .46), (y-.16, .38), (y+.16, .38), (y+.55, .46))]+[(3.2, .52), (YV-.05, .72), (YV-.05, ZP-.04)]; P.prism(q, 'x', s*.60, s*.635, 'negro' if not d2 else B)          # bastidor interior, por dentro de las ruedas
        for y in EJES:                                                         # zapatas a los dos lados de cada rueda
            for e in (1, -1):
                y_ = y+e*(RR+.045); P.box((s*.785, y_-.028, RR-.02), (s*.885, y_+.028, RR+.26), 'zapata', .008); d2 and P.viga((s*.93, y_+e*.02, ZP0-.04), (s*.93, y_+e*.035, .30), .06, .025, X, B, .004)
                if d1: P.cyl((s*.90, y_+e*.02, RR+.12), (s*.965, y_+e*.02, RR+.12), .026, 8, 'hierro'); P.cyl((s*.90, y_+e*.035, .33), (s*.965, y_+e*.035, .33), .022, 8, 'hierro')
            if d2: P.cyl((s*.94, y-RR-.08, .33), (s*.94, y+RR+.08, .33), .016, 6, 'hierro')
        # ---- escalerilla de la cabina
        a, b = PU[0]-.02, PU[1]+.02
        for z in (.95, .66, .37): P.box((min(s*1.24, s*WE), a, z-.018), (max(s*1.24, s*WE), b, z), B, .004)
        for y in (a, b): P.viga((s*(W+.035), y, 1.62), (s*(WE-.03), y, .34), .055, .016, (0, 1, 0), B, .003)
        if d2:
            P.box((s*.95, .55, .945), (s*1.22, 1.30, ZP0), B, .02) if s > 0 else P.cyl((s*1.08, .35, 1.065), (s*1.08, 1.45, 1.065), .115, 16, B, bev=.02 if d1 else 0)          # caja y deposito de aire
            P.tube([(s*1.30, -3.6, 1.12), (s*1.30, 3.6, 1.12)], .018, 6, 'hierro'); P.box((s*1.0, -1.24, .95), (s*1.10, -.96, ZP0), B, .008)
    P.box((-.60, -3.0, .62), (.60, -.8, 1.10), 'negro', 0) if d2 else P.box((-.6, -3.6, .5), (.6, 3.6, ZP-.04), 'negro', 0)
    for y in (-.10, 2.10) if d2 else (): P.box((-.56, y+.14, .36), (.56, y+.95 if y < 0 else y+.86, .98), 'negro', .03)          # motores de traccion, en los ejes 2 y 3
    for y in (-3.3, -1.1, 1.15, 3.3): P.box((-.60, y-.02, .60), (.60, y+.02, ZP-.03), B, 0)
def detalles(P):
    for M, k in ((I4, 1), (ROT, -1)): P.M = M; testero(P, k)
    P.M = I4; bastidor(P)
    if P.lv < 2: interior(P)
# ================= RODAJE =================
def eje(P):
    """rueda de doce radios, con manivela y contrapeso. La manivela del lado derecho va un cuarto de vuelta por delante"""
    d1, d2 = P.lv == 0, P.lv < 2; r = RR
    for s in (1, -1):
        G = Matrix.Rotation(0 if s > 0 else pi/2, 4, 'X'); P.M = G; n = P.sg(36); l = len(P.c)
        pf = [(r-.065, .765), (r-.02, .757), (r+.013, .748), (r+.028, .757), (r+.028, .772), (r+.013, .782), (r+.003, .800), (r-.0005, .834), (r-.003, .892), (r-.065, .892)]; P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in pf+pf[:1]], 36, 'rueda', False)
        if d2:
            P.c[l+5*n:l+8*n] = ['pulido']*(3*n); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((r-.105, .775), (r-.06, .770), (r-.06, .886), (r-.105, .880), (r-.105, .775))], 36, 'rueda', False); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((.09, .75), (.145, .76), (.145, .925), (.09, .94), (.09, .75))], 18, 'rueda', False)
            for i in range(12): a = 2*pi*(i+.5)/12; u = V((0, sin(a), -cos(a))); P.viga(u*.13+V((s*.84, 0, 0)), u*(r-.09)+V((s*.83, 0, 0)), .055, .045, (1, 0, 0), 'rueda', .010 if d1 else 0)
            m = 7 if d1 else 4; T = np.linspace(-.62, .62, m); w = [((r-.09)*sin(t), (r-.09)*cos(t)) for t in T]; w += [(.45*sin(.55*t), .335) for t in T[::-1]]; P.prism(w, 'x', s*.79, s*.885, 'rueda', .006 if d1 else 0)          # contrapeso, frente a la manivela
            if d1: [P.lathe((s*.8855, .40*sin(t)*1.05, .425*cos(t)), (s, 0, 0), [(.038, 0), (.004, .001)], 10, 'negro') for t in (-.32, 0, .32)]
            P.prism(geo.roundpoly([(-.085, .06), (.085, .06), (.075, -RM-.075), (-.075, -RM-.075)], .05, 3 if d1 else 1), 'x', s*.87, s*.935, 'rueda', .006 if d1 else 0)          # manivela
        else: P.lathe((s*.80, 0, 0), (s, 0, 0), [(.004, .06), (r-.06, .05)], 20, 'rueda', False)
        P.cyl((s*.80, 0, 0), (s*.955, 0, 0), .075, 14, 'rojo' if d2 else 'hierro'); P.cyl((s*.92, 0, -RM), (s*(XB+.055), 0, -RM), .045, 12, 'acero')
    P.M = I4; P.cyl((-.78, 0, 0), (.78, 0, 0), .095, 12, 'polvo')
def biela(P, s):
    """biela de acoplamiento de los tres ejes, con la articulacion detras del segundo. Origen en el munon del primero"""
    d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); ys = [y-EJES[0] for y in EJES]
    for a, b in zip(ys, ys[1:]): P.viga((s*XB, a+.05, 0), (s*XB, b-.05, 0), .085, .038, X, 'bielaroja', .006); d2 and P.viga((s*(XB+.0195), a+.17, 0), (s*(XB+.0195), b-.17, 0), .038, .004, X, 'rueda', 0)
    for y in ys:
        P.prism(geo.roundpoly([(y-.085, -.095), (y+.085, -.095), (y+.085, .12), (y-.085, .12)], .04 if d2 else 0, (3, 2, 1)[P.lv]), 'x', s*(XB-.045), s*(XB+.045), 'pulido', .008 if d1 else 0)
        if d2: P.lathe((s*(XB+.045), y, 0), X, [(.062, 0), (.062, .018), (.045, .03), (.004, .032)], 14, 'acero'); P.cyl((s*XB, y, .115), (s*XB, y, .165), .030, 10, 'pulido')          # engrasador
    if d2: y = ys[1]+.20; P.box((s*(XB-.03), y-.06, -.055), (s*(XB+.03), y+.06, .055), 'acero', .008); P.lathe((s*(XB+.03), y, 0), X, [(.028, 0), (.028, .012), (.004, .014)], 10, 'hierro')
def lugar(s, a):
    """sitio de la biela del lado s cuando el eje ha girado a"""
    a += 0 if s > 0 else pi/2; return V((0, EJES[0]+RM*sin(a), RR-RM*cos(a)))
# ================= MONTAJE =================
def montar(lv, mat):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_303'); root.empty_display_size = 2
    for n, y in (('Enganche_1', -YB), ('Enganche_2', YB)): co.nodo(n, root, (0, y, 1.0)).empty_display_size = .5
    for n, f in (('Caja', caja), ('Detalles', detalles), ('Cristales', cristales)):
        P = P3(lv); f(P)
        if P.f:
            o = pl.malla(P, n, mat, tex); o.parent = root
            if n == 'Cristales': o.data.materials[0] = pl.vidrio()
    P = P3(lv); eje(P); e0 = pl.malla(P, 'Eje_1', mat, tex); ejes = [e0]
    for i in (2, 3): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for e, y in zip(ejes, EJES): e.parent = root; e.location = (0, y, RR)
    bi = {}
    for s, n in ((1, 'Acople_izq'), (-1, 'Acople_der')): P = P3(lv); biela(P, s); o = pl.malla(P, n, mat, tex); o.parent = root; o.location = lugar(s, 0); bi[s] = o
    def pistas(_):
        pl.animar(ejes[2], 'Ruedas_avance', [(t, 2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)          # los tres ejes giran hacia el mismo lado
        for s, o in bi.items(): pl.mover(o, 'Ruedas_avance', [(t, lugar(s, 2*pi*(t-1)/30)) for t in range(1, 32)]); o.location = lugar(s, 0)
    return pl.acabar(lv, antes, ejes[:2], None, pistas)
if __name__ == '__main__':
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, '303')
    for lv in (0, 1, 2):
        c = montar(lv, mat); g = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}; co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_303_LOD{lv}.glb', lv == 0)
        for o, (l, e) in g.items():                                             # el exportador deja las piezas donde acabo su animacion
            d = o.animation_data
            if d: d.action = None; d.use_nla = True; [(setattr(t, 'is_solo', False), setattr(t, 'mute', True)) for t in d.nla_tracks]
            o.location, o.rotation_euler = l, e
    co.guardar_blend(f'{SAL}/Renfe_303.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
