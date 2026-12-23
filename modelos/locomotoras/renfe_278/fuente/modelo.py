"""Renfe 278-007, antes 7807 («Panchorga»): locomotora electrica de tres bogies de dos ejes. Geometria en tres niveles de detalle, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
La segunda mitad es la primera girada media vuelta. d = distancia al frente, medida hacia dentro. El pantografo es el de la 276."""
import os, sys, math, time, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, Matrix, P3, sin, cos, pi, co, geo, ROT; from mathutils.geometry import tessellate_polygon; tx = co.cargar('texturas_278', AQUI+'/texturas.py'); tex = tx.tex; L, W, en_d = tx.L, tx.W, tx.en_d
p6 = co.cargar('modelo_276', AQUI+'/../../renfe_276/fuente/modelo.py'); c8 = co.cargar('modelo_8000', co.RAIZ+'/coches/renfe_8000/fuente/modelo.py'); aro = c8.aro; I4 = Matrix(); B, R = '@sucio', '@rojo'
# ---- plano acotado
TOPE, PIV, EMP = .60, 5.817, 2.82                                              # del frente al plano de los topes, entre pivotes seguidos, entre ejes del bogie
# ---- medido en el plano y en las fotos (ver README)
RR = .559; ZB, ZS, ZH, ZT, ZCAB, ZBOX, ZF = 1.32, 3.0, 3.40, 3.81, 4.10, 1.66, .845          # rueda; bajo del costado, junta del morro, canto del techo, techo, techo de la cabina, caja de los topes y faldon
PU = (3.27, 3.87); FC = 3.24; YP = 4.20; TH = 4.70                              # puerta; fin de la cabina; centro del pantografo; desarrollo hasta la puerta
HP = [(1.475, 3.0), (1.470, 3.07), (1.440, 3.135), (1.37, 3.20), (1.20, 3.265), (.90, 3.34), (.60, 3.41), (.30, 3.47), (0, 3.50)]          # medio perfil de la tapa del morro
CP = [(1.475, 3.70), (1.505, 3.715), (1.495, 3.745), (1.43, 3.785), (1.20, 3.86), (.90, 3.94), (.60, 4.01), (.30, 4.065), (0, 4.10)]          # y del techo de la cabina
BP = [(1.475, 0), (1.465, .16), (1.425, .36), (1.34, .575), (1.20, .77), (.95, .90), (.50, .976), (0, 1)]          # techo del cuerpo: x y parte de la altura
interp = lambda Q, x: float(np.interp(abs(x), [q[0] for q in Q if q[0] <= 1.4751][::-1], [q[1] for q in Q if q[0] <= 1.4751][::-1]))
zl = lambda d: ZH if d >= 3.89 else 3.74-(d-3.02)*.3908                         # donde el costado se convierte en techo
dv = lambda x, z: (1.59+.72*(z-3.50))*(1-abs(x)/W)+(1.80+.52*(z-3.0))*abs(x)/W          # parabrisas: d en x, z
def F(t, z, o=0.):
    """punto del contorno: t = desarrollo desde el centro (+X), o = separacion"""
    def p(t): a = abs(t); return V((math.copysign(np.interp(a, tx.PS, tx.PL[:, 0]), t), -L+np.interp(a, tx.PS, tx.PL[:, 1]), z))
    if not o: return p(t)
    a, b = p(t-.01), p(t+.01); n = V((b.y-a.y, a.x-b.x, 0)).normalized(); return p(t)+n*o
uvm = lambda t, z: tex.uv_zona(tex.Z['morro'], t+tx.TM, tx.ZM1-z)
def rejilla(P, S, us, vs, col, huecos=(), uv=None, dentro=False):
    """superficie S(u, v) sin los huecos (u0, u1, v0, v1). Comparte vertices"""
    vs_, ix, fs, U = [], {}, [], []
    def k(i, j):
        if (i, j) not in ix: ix[i, j] = len(vs_); vs_.append(S(us[i], vs[j]))
        return ix[i, j]
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            m, n = (us[i]+us[i+1])/2, (vs[j]+vs[j+1])/2
            if any(a < m < b and c < n < d for a, b, c, d in huecos): continue
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; q = q[::-1] if dentro else q; fs.append([k(*p) for p in q]); U.append([(*uv(us[a], vs[b]), 0) for a, b in q] if uv else None)
    P.ab.add(P.npr); P.add(vs_, fs, col, U if uv else None)
def panel(P, fuera, S, col, out, huecos=(), uv=None):
    """poligono plano con huecos; S(a, b) lo lleva a su sitio y out dice hacia donde mira"""
    q = [fuera, *huecos]; pts = [p for c in q for p in c]; vs = [V(S(*p)) for p in pts]; fs = []
    for f in tessellate_polygon([[V((*p, 0)) for p in c] for c in q]):
        n = (vs[f[1]]-vs[f[0]]).cross(vs[f[2]]-vs[f[0]])
        if n.length > 1e-7: fs.append(f if n.dot(V(out)) > 0 else f[::-1])
    P.ab.add(P.npr); P.add(vs, fs, col, [[(*uv(*pts[i]), 0) for i in f] for f in fs] if uv else None)
def malla(P, G, col='#uv', U=None, vuelta=False):
    """superficie de filas de puntos, con sus vertices compartidos"""
    m = len(G[0]); fs = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(len(G)-1) for j in range(m-1)]; fs = [f[::-1] for f in fs] if vuelta else fs; P.ab.add(P.npr); P.add([p for q in G for p in q], fs, col, U and [[(*U[k//m][k % m], 0) for k in f] for f in fs])
def perfil(Q, lv): return Q if lv == 0 else [Q[i] for i in (0, 2, 3, 4, 6, 8)] if lv == 1 else [Q[i] for i in (0, 3, 5, 8)]
entero = lambda Q: [(-a, b) for a, b in Q]+[(a, b) for a, b in Q[-2::-1]]
def des(Q):
    l = [0]
    for a, b in zip(Q, Q[1:]): l.append(l[-1]+math.dist(a, b))
    return l
# ================= CHAPA DE UNA MITAD (de la cabina al centro) =================
LUNA = (.105, 1.335, .075, .545); HW = .62                                      # parabrisas, en la superficie desarrollada
VENT = [(1.945, 3.05), (2.965, 3.05), (2.965, 3.655), (2.275, 3.655)]          # ventanilla de la cabina
def LV(u, v, o=0.):
    """superficie del parabrisas: v de 0, en la tapa del morro, a HW, en el techo"""
    def p(u, v): x = max(-W, min(W, u)); a, b = interp(HP, x), interp(CP, x)-.01; z = a+(b-a)*v/HW; return V((x, -L+dv(x, z), z))
    q = p(u, v)
    if not o: return q
    n = (p(u+.02, v)-p(u-.02, v)).cross(p(u, v+.02)-p(u, v-.02)); return q+n.normalized()*o
def chapa(P, k):
    lv = P.lv; d2 = lv < 2; n = (4, 2, 1)[lv]; m = (12, 6, 3)[lv]; t7, tb = en_d(.70), en_d(tx.D_PUERTA)
    # ---- costado seguido, de puerta a puerta, por debajo de la junta
    te = [*np.linspace(0, 1, n+1), *np.linspace(1, en_d(tx.DR), m+1)[1:], en_d(1.80), tb]; te = sorted({t7, *(t for t in te if abs(t-t7) > .03 )}); ts = [-t for t in te[:0:-1]]+te
    rejilla(P, F, ts, [ZB, ZBOX, ZS], '#uv', [(-t7, t7, 0, ZBOX)], uvm)
    for s in (1, -1):
        lat = lambda d, z: V((s*W, d-L, z)); uvl = lambda d, z: tex.uv_lado(k*(d-L), z, s*k); X = (s, 0, 0)
        rejilla(P, lat, [tx.D_PUERTA, *PU, 3.89, L], [ZB, ZS, 3.33, ZH], '#uv', [(*PU, 0, 3.33)] if d2 else [], uvl, dentro=s < 0)
        panel(P, [(tx.D_PUERTA, ZH), (3.89, ZH), (tx.D_PUERTA, zl(tx.D_PUERTA))], lat, '#uv', X, uv=uvl)
        r = geo.roundpoly(VENT, .07 if d2 else 0, (4, 2, 1)[lv]); f = [(1.80, ZS), (tx.D_PUERTA, ZS), (tx.D_PUERTA, zl(tx.D_PUERTA)), (3.07, 3.72), (dv(W, 3.70), 3.70)]
        panel(P, f, lat, '#uv', X, [r] if d2 else (), lambda d, z: uvm(s*en_d(d), z))
        if d2:
            panel(P, f, lambda d, z: V((s*(W-.05), d-L, z)), 'forro', (-s, 0, 0), [r]); q = r[::-1]; M = len(r)
            for a, b, c, w in ((0, .012, 'cromo', .030), (-.05, .012, 'goma', 0)):       # marco de la ventanilla
                e = geo.offpoly(r, w) if w else r; P.ab.add(P.npr); vs = [V((s*(W+(b if w else a)), p[0]-L, p[1])) for p in (e if w else r)]+[V((s*(W+b), p[0]-L, p[1])) for p in r]+([V((s*(W-.002), p[0]-L, p[1])) for p in e] if w else [])
                fs = [(i, (i+1) % M, M+(i+1) % M, M+i) for i in range(M)]+([(2*M+i, 2*M+(i+1) % M, (i+1) % M, i) for i in range(M)] if w else []); P.add(vs, fs if s > 0 else [t[::-1] for t in fs], c)
            for y in (2.42, 2.70): P.box((s*(W-.03), y-.012-L, 3.05), (s*(W-.006), y+.012-L, 3.655), 'cromo', 0)
        else: panel(P, [(a+(2.5-a)*.04, b+(3.35-b)*.08) for a, b in r], lambda d, z: V((s*(W+.008), d-L, z)), 'cristal', X)
    # ---- tapa del morro: sube redondeada desde la junta y sigue llana hasta el parabrisas
    na = (7, 4, 2)[lv]; G, U = [], []; ld = des(HP); lc = ld[-1]; Td = en_d(tx.DR)
    for t in [t for t in te if t < Td+.001][::-1]:                              # las mismas divisiones que el contorno, para que casen
        l = lc-(t if t <= 1 else 1+(t-1)*(lc-1)/(Td-1)); x, z = np.interp(l, ld, [q[0] for q in HP]), np.interp(l, ld, [q[1] for q in HP]); E = F(t, ZS); y1 = -L+.21+(tx.DR-.21)*(x/W)**4; fila = []
        for i in range(na+1): a = pi/2*i/na; fila.append(V((E.x+(x-E.x)*(1-cos(a)), E.y+(y1-E.y)*(1-cos(a)), ZS+(z-ZS)*sin(a))))
        fila.append(V((x, -L+dv(x, z)+.02, z))); G.append(fila); U.append([(p.y+L+p.z-ZS, l*.9) for p in fila])
    G = [[V((-p.x, p.y, p.z)) for p in q] for q in G]+[[V(p) for p in q] for q in G[-2::-1]]; U = U+U[-2::-1]; malla(P, G, '#uv', [[tex.uv_zona(tex.ROJO, a+4, b) for a, b in q] for q in U], True)
    # ---- parabrisas en quilla
    us = sorted({0, *(e*a for e in (1, -1) for a in (*LUNA[:2], *(np.linspace(*LUNA[:2], (4, 3, 2)[lv])), W))}); H = [(a, b, *LUNA[2:]) for a, b in (LUNA[:2], (-LUNA[1], -LUNA[0]))]; vs = [0, *LUNA[2:], HW]
    rejilla(P, LV, us, vs, '#uv', H if d2 else (), lambda u, v: tex.uv_zona(tex.ROJO, u+7, v+.1))
    if d2:
        rejilla(P, lambda u, v: LV(u, v, -.05), us, vs, 'forro', H, dentro=True)
        for e in (1, -1): aro(P, LV, e*(LUNA[0]+LUNA[1])/2, (LUNA[2]+LUNA[3])/2, LUNA[1]-LUNA[0], LUNA[3]-LUNA[2], .022, .085, 'goma', o1=.010, dentro=.012, paso=.2)
    else: [rejilla(P, lambda u, v: LV(u, v, .008), sorted((e*LUNA[0], e*LUNA[1])), LUNA[2:], 'cristal') for e in (1, -1)]
    # ---- techo de la cabina, con su visera, y el escalon de detras
    Q = perfil(CP, lv); ld = des(Q); G = []; U = []
    for s, js in ((-1, range(len(Q))), (1, range(len(Q)-2, -1, -1))):
        for j in js: x, z = Q[j]; d = dv(min(W, x), z)-.055; G.append([V((s*x, -L+d+.03, z-.045)), V((s*x, -L+d, z-.012)), V((s*x, -L+d+.02, z)), V((s*x, -L+FC, z))]); U.append([tex.uv_zona(tex.ROJO, a+2.5, ld[j]*.9) for a in (0, .03, .05, .9)])
    malla(P, G, '#uv', U, True); q = entero(Q); P.ab.add(P.npr); P.add([V((x, -L+FC, z)) for x, z in q]+[V((-W+.02, -L+FC, 3.66)), V((W-.02, -L+FC, 3.66))], [(*range(len(q)), len(q)+1, len(q))], R)
    # ---- techo del cuerpo
    Q = BP if lv == 0 else [BP[i] for i in ((0, 2, 3, 4, 5, 7) if lv == 1 else (0, 3, 5, 7))]; dd = [3.02, 3.89, *([5.6, 7.17] if d2 else []), L]; G, U = [], []; ld = des([(x, .41*f) for x, f in Q])
    for s, js in ((-1, range(len(Q))), (1, range(len(Q)-2, -1, -1))):
        for j in js: x, f = Q[j]; G.append([V((s*x, d-L, zl(d)+(ZT-zl(d))*f)) for d in dd]); U.append([tex.uv_zona(tex.Z['techo'], d+(8 if s > 0 else 0), ld[j]*.86) for d in dd])
    malla(P, G, '#uv', U, True)
    # ---- caja de los topes y faldones
    C = [(-1.485, .70), (-1.485, .54), (-1.19, 0), (1.19, 0), (1.485, .54), (1.485, .70)]; tt = [-t7, -en_d(.54), -1.19, 1.19, en_d(.54), t7]
    r = geo.roundpoly([(-1.19, .60), (1.19, .60), (1.19, ZBOX), (-1.19, ZBOX)], [.10, .10, 0, 0] if d2 else 0, (4, 2, 1)[lv]); panel(P, r, lambda x, z: V((x, -L, z)), '#uv', (0, -1, 0), uv=uvm); panel(P, r, lambda x, z: V((x, -L+.02, z)), 'negro', (0, 1, 0))
    for i in (0, 1, 3, 4):
        (a, b), (c, d) = C[i], C[i+1]; g = [V((a, b-L, ZF)), V((c, d-L, ZF)), V((c, d-L, ZBOX)), V((a, b-L, ZBOX))]; P.ab.add(P.npr); P.add(g, [(0, 1, 2, 3)], '#uv', [[(*uvm(t, z), 0) for t, z in ((tt[i], ZF), (tt[i+1], ZF), (tt[i+1], ZBOX), (tt[i], ZBOX))]])
        P.ab.add(P.npr); P.add([p+V((-.02*math.copysign(1, a), .02, 0)) for p in g], [(3, 2, 1, 0)], 'negro')
    panel(P, C, lambda x, d: V((x, d-L, ZBOX)), R, (0, 0, 1))
    for s in (1, -1):
        f = [(.70, ZF), (.83, ZF), (1.19, ZB+.02), (.70, ZB+.02)]; panel(P, f, lambda d, z: V((s*1.485, d-L, z)), '#uv', (s, 0, 0), uv=lambda d, z: uvm(s*en_d(d), z)); panel(P, f, lambda d, z: V((s*1.465, d-L, z)), 'negro', (-s, 0, 0))
        P.box((s*1.47, .70-L-.004, ZB), (s*1.485, .70-L, ZBOX), 'verdeosc', 0)
    P.chapa((-W+.01, -L+.80, ZB+.005), (W-.01, -L+.80, ZB+.005), (W-.01, 0, ZB+.005), (-W+.01, 0, ZB+.005), 1, 1, 'negro', (0, 0, -1)); panel(P, [(-1.18, .02), (1.18, .02), (1.45, .55), (1.45, .80), (-1.45, .80), (-1.45, .55)], lambda x, d: V((x, d-L, ZB)), 'negro', (0, 0, -1))
    if not d2: return
    for s in (1, -1):                                                           # puerta metida en su hueco, y el estribo del bajo
        a, b = PU[0]-L, PU[1]-L; g = lambda y, z, o=0.: V((s*(W-.06+o), y, z)); X = (s, 0, 0)
        for y, e in ((a, 1), (b, -1)): P.chapa((s*W, y, ZB), (s*(W-.06), y, ZB), (s*(W-.06), y, 3.33), (s*W, y, 3.33), 1, 1, 'verde', (0, e, 0))
        P.chapa((s*W, a, 3.33), (s*(W-.06), a, 3.33), (s*(W-.06), b, 3.33), (s*W, b, 3.33), 1, 1, 'verde', (0, 0, -1)); uv = lambda y, z: (*tex.uv_lado(k*y, z, s*k), 0)
        P.chapa(g(a, 1.52), g(b, 1.52), g(b, 3.33), g(a, 3.33), 1, 1, '#uv', X, [uv(y, z) for y, z in ((a+.03, 1.52), (b-.03, 1.52), (b-.03, 3.30), (a+.03, 3.30))])
        P.box(g(a+.02, 1.62, -.02), g(b-.02, 3.30, .012), 'verde', .008); aro(P, g, (a+b)/2, 2.905, .36, .56, .025, .05, 'goma', o0=.0, o1=.026); P.box(g(a+.12, 2.625, .0), g(b-.12, 3.185, .014), 'cristal', 0)
        P.box((s*(W-.42), a, ZB-.03), (s*(W-.40), b, 1.53), 'negro', 0); P.box((s*(W-.41), a, 1.50), (s*(W-.05), b, 1.53), 'negro', 0); P.box((s*(W-.41), a-.02, ZB-.05), (s*(W+.03), b+.02, ZB-.005), 'hierro', .006); P.box(g(a+.07, 2.26, .01), g(a+.10, 2.44, .05), 'cromo', .004)
def caja(P):
    for M, k in ((I4, 1), (ROT, -1)): P.M = M; chapa(P, k)
    P.M = I4; cupula(P); z = lambda n: [1-(tex.Z[n][0]+tex.Z[n][1])/tex.H, 1-tex.Z[n][0]/tex.H]; return lambda o: o.__setitem__('liso', [1-(tex.ROJO[0]+tex.ROJO[1])/tex.H, 1., *z('morro'), *z('techo')])
def cupula(P):
    """caperuza central de las resistencias, con las mallas a los lados"""
    lv = P.lv; d2 = lv < 2; Q = [(1.478, 3.385), (1.40, 3.565), (1.195, 3.95), (1.10, 4.03), (.92, 4.065), (0, 4.08)]; fz = lambda x: ZH+(ZT-ZH)*float(np.interp(x, [q[0] for q in BP][::-1], [q[1] for q in BP][::-1])); ys = [(2.36, 0), (2.22, .30), (2.13, .72), (2.10, 1)] if d2 else [(2.3, 0), (2.10, 1)]; YS = [(-y, k) for y, k in ys]+ys[::-1]; G, U = [], []; ld = des(Q)
    for s, js in ((-1, range(6)), (1, range(4, -1, -1))):
        for j in js: x, z = Q[j]; G.append([V((s*x, y, (fz(x)-.004)*(1-k)+z*k)) for y, k in YS]); U.append([tex.uv_zona(tex.Z['techo'], y+6.4, ld[j]*.7) for y, _ in YS])
    malla(P, G, '#uv', U, True)
    for s in (1, -1):
        A, C = V((s*1.462, 0, 3.425)), V((s*1.212, 0, 3.925)); n = V((s*.89, 0, .45)); S = lambda u, v, o=0.: A.lerp(C, v)+V((0, u, 0))+n*o; P.chapa(S(-1.95, 0, .012), S(1.95, 0, .012), S(1.95, 1, .012), S(-1.95, 1, .012), 1, 1, 'malla', n)
        for u in np.linspace(-1.95, 1.95, 5 if d2 else 2): P.viga(S(u, 0, .016), S(u, 1, .016), .04, .02, n, 'verdeosc', 0)
        for v in (0, .34, .67, 1) if d2 else (0, 1): P.viga(S(-1.97, v, .018), S(1.97, v, .018), .035, .018, n, 'verdeosc', 0)
        if lv == 0: [P.viga(S(u+a, 0, .013), S(u-a, 1, .013), .010, .006, n, 'hierro', 0) for u in np.linspace(-1.78, 1.78, 25) for a in (.14, -.14)]
# ================= DETALLES =================
def lampara(P, t, z, r):
    """faro de brazo: placa, aro negro con su cierre y lente"""
    d1, d2 = P.lv == 0, P.lv < 2; c = F(t, z, .002); n = (F(t, z, 1)-F(t, z)).normalized(); u = V((-n.y, n.x, 0))
    if d2: P.viga(c+V((0, 0, -.145)), c+V((0, 0, .145)), .185, .012, n, 'verde', 0)
    P.lathe(c, n, [(r*.9, 0), (r, .02), (r, .055), (r*.93, .075), (r*.76, .078)] if d2 else [(r, 0), (r*.9, .075), (r*.76, .078)], 20, 'negro', False); P.lathe(c, n, [(r*.80, .066), (r*.5, .080), (.004, .086)] if d2 else [(r*.8, .07), (.004, .08)], 18, 'optica')
    if d1: P.box(c+V((-.05, 0, r-.01))+n*.03-V((0, .03, 0)), c+V((.05, 0, r+.035))+n*.03+V((0, .02, 0)), 'negro', .006); P.cyl(c+n*.05+V((0, 0, -r)), c+n*.05+V((0, 0, -r-.045)), .022, 8, 'negro')
def asa(P, p, q, n, o=.07, r=.013, col='negro'): P.tube([p, V(p)+V(n)*o, V(q)+V(n)*o, q], r, 7, col, bend=.03)
def frente(P, k):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .008 if d1 else 0; N = (0, -1, 0); Y = lambda d: d-L
    # ---- foco grande, faros, puerta central
    c = V((0, Y(.16), 3.29)); P.lathe(c, N, [(.215, -.30), (.215, .10), (.205, .135), (.19, .20), (.165, .205)] if d2 else [(.215, -.3), (.205, .13), (.165, .20)], 28, 'verde', False); P.lathe(c, N, [(.198, .13), (.212, .15), (.212, .20), (.19, .222), (.165, .215)] if d2 else [(.205, .13), (.165, .215)], 28, 'negro', False); P.lathe(c, N, [(.172, .195), (.11, .215), (.004, .225)] if d2 else [(.17, .20), (.004, .21)], 26, 'optica')
    if d1: P.box((-.05, Y(-.05), 3.485), (.05, Y(.0), 3.525), 'negro', bv); P.cyl((0, Y(-.03), 3.085), (0, Y(-.03), 3.02), .024, 8, 'negro')
    for t in (-.665, .665): lampara(P, t, 2.845, .088); lampara(P, t, 1.905, .088)
    if d2:
        S = lambda x, z, o=0.: V((x, Y(-o), z))
        for a, b in (((-.245, 1.69), (-.229, 2.93)), ((.229, 1.69), (.245, 2.93)), ((-.245, 2.914), (.245, 2.93)), ((-.245, 1.69), (.245, 1.706))): P.box(S(*a, -.01), S(*b, .010), 'verdeosc', 0)
        for i in range(5): P.viga(S(-.115, 2.68+.043*i, .006), S(.115, 2.68+.043*i, .006), .020, .014, (0, -1, .5), 'verdeosc', 0)
        P.box(S(-.20, 2.025, -.004), S(.20, 2.135, .007), 'negro', bv); asa(P, S(.19, 2.38), S(.19, 2.54), N, .045, .010, 'verdeosc')
        P.box(S(-.285, ZBOX+.01, -.02), S(.285, ZBOX+.035, .11), 'hierro', bv); [P.viga(S(x, ZBOX-.13, .01), S(x, ZBOX+.01, .08), .05, .012, (1, 0, 0), 'hierro', 0) for x in (-.24, .24)]
        for x in (-.325, .325): asa(P, F(x, 3.0), F(x, 1.71), N, .075, .014); [P.lathe(F(x, z, .0), N, [(.028, 0), (.028, .012), (.016, .02), (.016, .06)], 10, 'negro') for z in (3.0, 1.71)]
        for z in (2.73, 2.24): a, b = F(-1.27, z), F(-.93, z); P.tube([a, a+V((-.01, -.07, 0)), a+V((-.01, -.09, -.14)), b+V((.0, -.09, -.14)), b+V((0, -.07, 0)), b], .013, 7, 'negro', bend=.03)          # peldanos de la esquina
        for s in (1, -1): P.tube([(s*1.40, Y(.41), ZBOX-.13), (s*1.45, Y(.36), ZBOX-.13), (s*1.40, Y(.33), ZBOX+.09), (s*1.215, Y(-.005), ZBOX+.09), (s*.93, Y(-.02), ZBOX+.09), (s*.92, Y(.04), ZBOX)], .013, 7, 'negro', bend=.04)
        # ---- barandilla de la tapa, junto al parabrisas, y limpiaparabrisas
        for s in (1, -1):
            q = [LV(s*u, .10, .10) for u in np.linspace(.10, 1.40, 7 if d1 else 4)]; P.tube(q, .011, 6, 'negro'); [P.cyl(LV(s*u, -.02, .06), LV(s*u, .10, .10), .010, 6, 'negro') for u in (.25, .70, 1.15)]
            P.viga(LV(s*1.02, LUNA[2]+.03, .028), LV(s*.90, LUNA[3]-.02, .028), .016, .010, N, 'negro', 0); P.viga(LV(s*.90, LUNA[3]+.05, .02), LV(s*.90, LUNA[3]-.06, .035), .02, .012, N, 'negro', 0)
    # ---- caja de numero, tapas y retrovisor
    for s in (1, -1):
        if d2:
            P.box((s*(W-.02), Y(.42), 2.60), (s*(W+.055), Y(.96), 2.82), 'verde', bv); P.box((s*(W+.05), Y(.47), 2.635), (s*(W+.060), Y(.91), 2.785), 'cofre', 0); P.box((s*W, Y(1.13), 2.60), (s*(W+.006), Y(1.33), 2.83), 'verdeosc', 0)
            P.viga((s*(W+.02), Y(1.86), 3.02), (s*(W+.02), Y(2.20), 3.68), .05, .04, (s, 0, 0), 'verde', bv); P.tube([(s*W, Y(2.03), 3.62), (s*(W+.17), Y(1.95), 3.62), (s*(W+.17), Y(1.95), 3.08), (s*W, Y(1.90), 3.08)], .009, 6, 'cromo', bend=.03); q = geo.roundpoly([(-.065, 3.18), (.065, 3.18), (.065, 3.52), (-.065, 3.52)], .06, (4, 2, 1)[P.lv]); P.loft([[(s*(W+.17)+a*g, Y(1.95)+o, 3.35+(b-3.35)*g) for a, b in q] for o, g in ((-.03, .75), (-.015, 1), (.015, 1), (.018, .9))], 'negro')
            for y in (PU[0]-.055, PU[1]+.055): asa(P, (s*W, Y(y), 3.20), (s*W, Y(y), 1.36), (s, 0, 0), .06, .014)
        # ---- estribo colgado de la esquina
        P.viga((s*1.24, Y(.05), 1.12), (s*1.30, Y(.10), .44), .07, .016, (-s*.4, -1, 0), 'negro', 0); P.box((s*1.16, Y(-.02), .41), (s*1.46, Y(.20), .44), 'hierro', bv)
        # ---- topes de plato ancho
        x = s*.975; z = 1.02; P.box((x-.20, Y(-.03), z-.17), (x+.20, Y(.0), z+.17), 'negro', bv); P.lathe((x, Y(-.02), z), N, [(.150, 0), (.150, .03), (.125, .06), (.125, .30), (.112, .31)] if d2 else [(.14, 0), (.12, .30)], 20, 'negro'); P.cyl((x, Y(-.28), z), (x, Y(-TOPE+.04), z), .095, 16, 'grasa')
        q = geo.roundpoly([(x-.285, z-.185), (x+.285, z-.185), (x+.285, z+.185), (x-.285, z+.185)], .05 if d2 else 0, (4, 2, 1)[P.lv]); P.loft([[(x+(a-x)*g, Y(-TOPE+o), z+(b-z)*g) for a, b in q] for o, g in ((.045, .96), (.038, 1), (.010, 1), (0, .96))], 'tope')
        if d1: [P.bolt((x+a*.165, Y(-.03), z+b*.13), N, .02, 'hierro') for a in (-1, 1) for b in (-1, 1)]
    # ---- gancho, husillo y las dos mangueras claras
    P.prism([(-.27, 1.02), (-.10, 1.17), (.10, 1.17), (.27, 1.02), (.10, .86), (-.10, .86)], 'y', Y(-.03), Y(0), 'negro', bv); P.box((-.05, Y(-.22), .955), (.05, Y(0), 1.065), 'negro', bv); P.tube([(0, Y(-.18), 1.03), (0, Y(-.32), 1.08), (0, Y(-.40), 1.03), (0, Y(-.40), .95), (0, Y(-.32), .93)], .034, 8, 'negro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, Y(-.27), .73), (x+.012, Y(-.19), 1.03), 'hierro', 0)
        P.cyl((-.10, Y(-.23), .74), (.10, Y(-.23), .74), .025, 8, 'hierro'); P.cyl((0, Y(-.23), .80), (0, Y(-.26), .46), .021, 8, 'hierro'); P.tube([(-.06, Y(-.25), .53), (-.07, Y(-.26), .38), (0, Y(-.265), .33), (.07, Y(-.26), .38), (.06, Y(-.25), .53)], .02, 7, 'hierro', bend=.05, seg=3); P.cyl((-.10, Y(-.25), .58), (.10, Y(-.25), .58), .018, 7, 'hierro')
        for x, m in ((-.30, 1), (.33, -1)): P.cyl((x, Y(0), 1.02), (x, Y(-.09), 1.02), .045, 10, 'negro'); P.tube([(x, Y(-.08), 1.02), (x+m*.03, Y(-.20), 1.0), (x+m*.05, Y(-.30), .80), (x+m*.12, Y(-.30), .56), (x+m*.26, Y(-.24), .43)], .032, 9, 'manga', bend=.12); P.cyl((x+m*.24, Y(-.245), .44), (x+m*.33, Y(-.22), .41), .038, 8, 'negro'); P.cyl((x-m*.05, Y(0), .92), (x-m*.05, Y(-.08), .92), .04, 9, 'negro')
    # ---- quitapiedras con su cuna central
    P.box((-.87, Y(.005), .26), (.87, Y(.02), .66), 'negro', 0); g = [(0, Y(0), .60), (-.90, Y(0), .27), (.90, Y(0), .27), (0, Y(-.27), .25), (-.96, Y(0), .20), (.96, Y(0), .20), (0, Y(-.29), .17)]; P.ab.add(P.npr); P.add([V(p) for p in g]+[V((0, Y(.02), .20))], [(0, 1, 3), (0, 3, 2), (1, 4, 6, 3), (3, 6, 5, 2), (4, 7, 6), (6, 7, 5)], 'negro')
def interior(P):
    """lo que se ve de la cabina por los cristales"""
    d1 = P.lv == 0; Y = lambda d: d-L; X = W-.05
    P.chapa((-X, Y(1.4), 2.25), (X, Y(1.4), 2.25), (X, Y(3.15), 2.25), (-X, Y(3.15), 2.25), 1, 1, 'suelo', (0, 0, 1)); P.chapa((-X, Y(3.15), 2.25), (X, Y(3.15), 2.25), (X, Y(3.15), 3.70), (-X, Y(3.15), 3.70), 1, 1, 'forro', (0, -1, 0))
    for s in (1, -1): P.chapa((s*X, Y(1.4), 2.25), (s*X, Y(3.15), 2.25), (s*X, Y(3.15), 3.0), (s*X, Y(1.4), 3.0), 1, 1, 'forro', (-s, 0, 0))
    q = entero([(min(x, X), z-.05) for x, z in perfil(CP, 1)]); malla(P, [[V((x, Y(dv(x, z)), z)), V((x, Y(3.15), z))] for x, z in q], 'forro'); P.ab.add(P.npr); m = len(q); P.add([V((x, Y(3.15), z)) for x, z in q], [tuple(range(m))], 'forro')
    P.box((-X, Y(1.45), 2.25), (X, Y(1.98), 2.98), 'mesa', 0); P.box((-1.25, Y(1.66), 2.98), (-.25, Y(1.98), 3.10), 'negro', .015 if d1 else 0); P.box((.5, Y(1.70), 2.98), (1.1, Y(1.96), 3.06), 'negro', 0)
    for x in (-.75, .78): P.box((x-.23, Y(2.45), 2.62), (x+.23, Y(2.86), 2.72), 'asiento', .02 if d1 else 0); P.box((x-.22, Y(2.82), 2.72), (x+.22, Y(2.90), 3.22), 'asiento', .02 if d1 else 0); P.cyl((x, Y(2.65), 2.25), (x, Y(2.65), 2.62), .05, 8, 'hierro')
def rejas(P):
    """persianas del costado: una junto a cada cabina y tres seguidas en el centro"""
    d1, d2 = P.lv == 0, P.lv < 2; Z0, Z1 = 2.345, 3.36
    for s in (1, -1):
        X = (s, 0, 0); S = lambda y, z, o=0.: V((s*(W+o), y, z))
        for y0, y1, n in [(e*4.325-.63, e*4.325+.63, 2) for e in (1, -1)]+[(1.80*i-.80, 1.80*i+.80, 2) for i in (-1, 0, 1)]:
            P.box(S(y0, Z0, -.004), S(y1, Z1, .004), 'negro' if d2 else 'lamaosc', 0)
            if not d2: continue
            for a, b in (((y0-.03, Z0-.03), (y0+.03, Z1+.02)), ((y1-.03, Z0-.03), (y1+.03, Z1+.02)), ((y0+.03, Z0-.03), (y1-.03, Z0+.03)), ((y0+.03, Z1-.04), (y1-.03, Z1+.02))): P.box(S(*a, -.002), S(*b, .032), 'verde', .004 if d1 else 0)
            for i in range(1, n): y = y0+(y1-y0)*i/n; P.box(S(y-.015, Z0+.03, 0), S(y+.015, Z1-.04, .030), 'lama', 0)
            m = 19 if d1 else 10; h = (Z1-Z0-.07)/m
            for i in range(m): z = Z0+.03+h*(i+.5); P.chapa(S(y0+.03, z-h*.42, .026), S(y1-.03, z-h*.42, .026), S(y1-.03, z+h*.34, .008), S(y0+.03, z+h*.34, .008), 1, 1, 'lama', (s, 0, .5))
        if d2:
            for y, w in ((-4.10, .33), (4.10, .33), (0, .33)): P.box(S(y-w, 2.12, 0), S(y+w, 2.305, .012), 'verdeosc', .004 if d1 else 0)
            for y in (3.42, -3.42, 5.38, -5.38): P.box(S(y-.09, 2.62, 0), S(y+.09, 2.82, .008), 'verdeosc', 0)
            for y in (-6.02, .48, 6.4): P.tube([S(y-.045, 1.42), S(y-.045, 1.42, .04), S(y+.045, 1.42, .04), S(y+.045, 1.42)], .009, 6, 'negro', bend=.02)
def bajos(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .015 if d1 else 0
    for x in (-.55, .55): P.box((x-.10, -L+.1, 1.06), (x+.10, L-.1, ZB), B, 0)
    for y in (-PIV, 0, PIV):
        for s in (1, -1): P.box((s*1.0, y-.28, 1.10), (s*1.40, y+.28, ZB+.01), B, bv)
    for e in (1, -1):                                                           # depositos de aire atravesados entre los bogies
        y = e*2.88
        for z, r, l in ((1.02, .22, 1.22), (.56, .165 if e < 0 else .20, 1.10)): P.lathe((-l, y, z), (1, 0, 0), [(.004, -.05), (r*.6, -.035), (r, .02), (r, 2*l-.02), (r*.6, 2*l+.035), (.004, 2*l+.05)] if d2 else [(r, 0), (r, 2*l)], 18, B)
        for s in (1, -1):
            if d2: P.tube([(s*.95, y-.27, ZB), (s*.95, y-.24, .85), (s*.95, y-.18, .45), (s*.95, y, .33), (s*.95, y+.18, .45), (s*.95, y+.24, .85), (s*.95, y+.27, ZB)], .016, 6, 'hierro', bend=.08)
            P.box((s*1.10, y+e*.34-.10, .82), (s*1.36, y+e*.34+.10, ZB), B, bv)
    for s in (1, -1):                                                           # estribos de las puertas, delante de los bogies de los extremos
        for e in (1, -1):
            y = e*(L-3.57); a, b = y-.30, y+.30
            for z in (.98, .60): P.box((s*1.27, a, z-.02), (s*1.46, b, z+.01), 'hierro', .005 if d1 else 0)
            for q in (a, b): P.box((s*1.27, q-.012, .58), (s*1.45, q+.012, ZB), B, 0)
def techo(P):
    d1, d2 = P.lv == 0, P.lv < 2
    for x in (-.62, 0, .62):                                                    # pasarela de tablas de la caperuza
        for a, b in ((-.17, -.015), (.015, .17)): P.box((x+a, -2.07, 4.145), (x+b, 2.07, 4.172), 'gris', 0)
        for y in np.linspace(-1.95, 1.95, 6 if d2 else 2): P.box((x-.17, y-.02, 4.06), (x+.17, y+.02, 4.147), 'hierro', 0)
    for M in (I4, ROT):
        P.M = M
        for x in (-.38, .38): p6.r9.aislador(P, x, -2.62, .20, .07, ZT, (3, 1, 1)[P.lv]); p6.r9.aislador(P, x, -5.92, .16, .06, ZT, (3, 1, 1)[P.lv]) if d2 else None
        if d2: P.box((-.42, -2.66, ZT+.165), (.42, -2.58, ZT+.19), 'cobre', 0); P.tube([(.90, YP*-1+1.35, ZT+.16), (.60, -2.9, ZT+.20), (.38, -2.62, ZT+.18)], .012, 6, 'cobre', bend=.06); P.tube([(.38, -2.62, ZT+.18), (.38, -2.2, ZT+.42), (.30, -1.9, 4.14)], .012, 6, 'cobre', bend=.06); P.viga((-.42, -5.92, ZT+.14), (.50, -5.92, ZT+.14), .06, .03, (0, 0, 1), 'panto', 0); P.box((-1.0, -5.75, ZT-.03), (-.66, -5.45, ZT+.10), 'cofre', .01 if d1 else 0)
        if d2: P.cyl((.55, -L+2.55, 4.0), (.55, -L+2.55, 4.13), .05, 10, 'cromo'); P.lathe((.55, -L+2.62, 4.13), (0, -1, 0), [(.03, 0), (.035, .30), (.055, .42), (.085, .48)], 14, 'cromo')          # bocina
        if d2: [P.box((x-.03, -L+2.3, z-.03), (x+.03, -L+3.1, z+.02), 'verdeosc', 0) for x, z in ((-.9, 3.96), (.9, 3.96))]
    P.M = I4
def detalles(P):
    for M, k in ((I4, 1), (ROT, -1)): P.M = M; frente(P, k); interior(P) if P.lv < 2 else None; escala(P)
    P.M = I4; rejas(P); bajos(P); techo(P)
def escala(P):
    """peldanos del costado, junto a la puerta: solo en uno de los lados de cada extremo"""
    if P.lv < 2:
        for z in (3.12, 2.74, 2.36, 1.96, 1.575): a, b = 4.03-L, 4.42-L; P.tube([(W, a, z+.07), (W+.09, a, z+.07), (W+.09, a, z-.06), (W+.09, b, z-.06), (W+.09, b, z+.07), (W, b, z+.07)], .013, 7, 'negro', bend=.03)
def cristales(P):
    if P.lv > 1: return
    for M in (I4, ROT):
        P.M = M; us = np.linspace(*LUNA[:2], 4)
        for e in (1, -1): rejilla(P, lambda u, v: LV(u, v, -.022), sorted(e*u for u in us), LUNA[2:], 'cristal'); panel(P, geo.roundpoly(VENT, .07, 2), lambda d, z: V((e*(W-.024), d-L, z)), 'cristal', (e, 0, 0))
# ================= BOGIE (origen en el pivote; exterior hacia -Y) =================
def bogie(P, medio=False):
    """bastidor de acero moldeado con barra compensadora por fuera. medio: el del centro, con los cilindros de freno cruzados"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = lambda q: q if d1 else 0; E = EMP/2
    up = [(0, .955), (1.0, .955), (1.70, 1.0), (2.12, 1.0)]; lo = [(2.12, .87), (1.95, .85), (1.86, .80), (1.77, .36), (1.59, .36), (1.57, .80), (1.25, .80), (1.23, .40), (1.07, .40), (1.03, .71), (.27, .71), (.11, .44)]
    if not d2: lo = [(2.12, .87), (1.86, .80), (1.77, .36), (1.07, .36), (1.03, .71)]
    H = up[1:]+lo; q = H+[(-a, b) for a, b in H[::-1]]
    eq = [(1.50, .66), (1.50, .755), (1.42, .81), (1.20, .81), (1.08, .74), (1.045, .50), (.95, .405), (-.95, .405)]; eq = [(.98, .215), (1.15, .27), (1.225, .37), (1.245, .60), (1.32, .66)]+eq[:-1]; Q = eq+[(-a, b) for a, b in eq[::-1]]
    for s in (1, -1):
        X = (s, 0, 0); P.prism(q, 'x', s*1.02, s*1.11, B, bv(.010)); P.prism(Q, 'x', s*1.135, s*1.195, B, bv(.010))
        if d2: P.prism([(-2.10, .955), (2.10, .955), (2.10, .985), (-2.10, .985)], 'x', s*.98, s*1.15, B, 0)
        for y in (-E, E):
            P.box((s*1.0, y-.165, RR-.16), (s*1.22, y+.165, RR+.17), B, bv(.015))
            if d2: P.viga((s*1.245, y-.02, RR-.20), (s*1.215, y-.02, RR+.17), .25, .035, X, B, bv(.008)); P.box((s*1.225, y-.05, RR+.02), (s*1.262, y+.03, RR+.16), 'hierro', bv(.006)); d1 and [P.bolt((s*1.262, y+a, RR-.12), X, .016, 'hierro') for a in (-.09, .05)]
            e = 1 if y > 0 else -1; y_ = y+e*(RR+.03); P.box((s*.79, min(y_, y_+e*.05), RR-.17), (s*.90, max(y_, y_+e*.05), RR+.17), 'zapata', bv(.006)); P.viga((s*.95, y_+e*.03, .97), (s*.95, y_+e*.09, .24), .06, .03, X, B, 0) if d2 else None
            for z0, z1, r in ((.425, .71, .100),):
                c = e*.66
                if d1: P.coil((s*1.12, c-.0, z0), (s*1.12, c, z1), .095, .019, 5.4, 'muelle', seg=10, n=5); P.cyl((s*1.12, c, z0), (s*1.12, c, z1), .055, 10, 'negro')
                else: P.cyl((s*1.12, c, z0), (s*1.12, c, z1), .105, 12, 'muelle')
                if d2: P.box((s*1.02, c-.13, .395), (s*1.22, c+.13, .43), B, bv(.006))
            if d1: [P.bolt((s*1.195, e*a, .31), X, .022, 'hierro') for a in (.95, .76)]
        # ---- cilindro de freno, con su tirante hasta el tensor del otro extremo, y el tirante de abajo
        e = (-s if medio else -1); c = V((s*1.20, e*1.27, 1.08)); D = (0, e, 0); P.lathe(c, D, [(.05, -.03), (.15, -.02), (.172, .02), (.172, .27), (.14, .33), (.085, .42), (.06, .46), (.004, .47)] if d2 else [(.17, 0), (.17, .28), (.05, .46)], 18, 'cofre'); P.box((s*1.05, min(c.y, c.y+e*.3), .955), (s*1.30, max(c.y, c.y+e*.3), .99), B, 0)
        P.cyl(c, (s*1.20, -e*1.05, 1.06), .020, 7, 'acero')
        if d2: P.lathe((s*1.20, -e*1.05, 1.06), (0, -e, 0), [(.035, 0), (.075, .05), (.075, .30), (.05, .36), (.004, .38)], 12, B); P.box((s*1.08, min(-e*1.42, -e*1.95), .985), (s*1.26, max(-e*1.42, -e*1.95), 1.03), B, bv(.006)); P.cyl(c+V((0, e*.46, 0)), c+V((0, e*.80, 0)), .024, 7, 'acero'); P.viga((s*1.02, -2.32, .24), (s*1.02, 2.32, .24), .055, .028, X, B, 0)
        for f in (1, -1) if d2 else (): P.box((s*.97, f*2.12-.10, .20), (s*1.07, f*2.12+.14, .28), B, bv(.01)); P.tube([(s*1.0, f*1.95, .95), (s*1.0, f*2.30, .88), (s*1.0, f*2.33, .62), (s*.98, f*2.12, .36), (s*.88, f*2.0, .16)], .020, 6, 'goma', bend=.12)
    # ---- por dentro
    for y in (-2.05, 2.05): P.box((-1.03, y-.07, .84), (1.03, y+.07, .99), B, bv(.01))
    P.box((-1.03, -.26, .60), (1.03, .26, .97), B, bv(.02)); P.cyl((0, 0, .95), (0, 0, 1.20), .30, 18, B)
    if d2:
        for e in (1, -1): P.cyl((-.62, e*.78, .62), (.50, e*.78, .62), .36, 18, 'negro', bev=bv(.04)); P.box((-.55, min(e*.78, e*1.35), .44), (.45, max(e*.78, e*1.35), .82), 'negro', bv(.03)); P.prism([(e*a, b) for a, b in ((.52, .42), (.78, .27), (1.41, .24), (1.72, .45), (1.72, .70), (1.41, .87), (.78, .96), (.52, .80))], 'x', .52, .68, B, bv(.02))
def eje(P):
    """rueda de radios de 1,118 m"""
    d2 = P.lv < 2; r = RR; k = r-.46
    for s in (1, -1):
        pf = [(.50, .765), (.545, .757), (r+.013, .748), (r+.028, .757), (r+.028, .772), (r+.013, .782), (r+.003, .800), (r-.0005, .834), (r-.003, .900), (.50, .895)]; l = len(P.c); n = P.sg(34); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in pf+pf[:1]], 34, 'rueda', False)
        if P.lv < 2: P.c[l+5*n:l+8*n] = ['pulido']*(3*n)
        if d2:
            P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((.44, .785), (.505, .775), (.505, .885), (.44, .875), (.44, .785))], 34, 'rueda', False); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((.10, .75), (.17, .76), (.17, .92), (.10, .935), (.10, .75))], 18, 'rueda', False)
            for i in range(11): a = 2*pi*i/11; u = V((0, cos(a), sin(a))); P.viga(u*.15+V((s*.84, 0, 0)), u*.46+V((s*.83, 0, 0)), .085, .06, (1, 0, 0), 'rueda', .012 if P.lv == 0 else 0)
        else: P.lathe((s*.80, 0, 0), (s, 0, 0), [(.004, .05), (.5, .05)], 20, 'rueda', False)
        P.cyl((s*.90, 0, 0), (s*1.06, 0, 0), .08, 10, 'acero')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .095, 12, 'polvo')
# ================= MONTAJE =================
def montar(lv, mat):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_278'); root.empty_display_size = 2; mk = lambda P, n: pl.malla(P, n, mat, tex)
    def copia(n, o): q = bpy.data.objects.new(n, o.data); sc.collection.objects.link(q); return q
    for n, y in (('Enganche_1', -L-TOPE), ('Enganche_2', L+TOPE)): co.nodo(n, root, (0, y, 1.02)).empty_display_size = .5
    for n, f in (('Caja', caja), ('Detalles', detalles), ('Cristales', cristales)):
        P = P3(lv); fin = f(P)
        if P.f:
            o = mk(P, n); o.parent = root
            if n == 'Cristales': o.data.materials[0] = pl.vidrio()
            if fin: fin(o)
    def pieza(f, n): P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); f(P); return mk(P, n)
    b1 = pieza(bogie, 'Bogie_1'); b2 = pieza(lambda P: bogie(P, True), 'Bogie_2'); b3 = copia('Bogie_3', b1); P = P3(lv); eje(P); e0 = mk(P, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for b, y in ((b1, -PIV), (b2, 0), (b3, PIV)): b.parent = root; b.location = (0, y, RR); b.rotation_euler = (0, 0, 0 if b is b1 else pi)
    for i, e in enumerate(ejes): e.parent = (b1, b2, b3)[i//2]; e.location = (0, (1 if i < 2 else -1)*(-EMP/2 if i % 2 == 0 else EMP/2), 0)
    p6.YP, p6.ZD = -YP, ZT-.10; p6.ZP = p6.ZD+.085+.235; pan = []; m = []
    for f, n in ((p6.pbase, 'base'), (p6.pinf, 'inferior_a'), (p6.psup, 'superior_a'), (p6.pmesa, 'mesilla')): P = P3(lv); f(P); m.append(mk(P, 'Panto_1_'+n))
    for i in (1, 2):
        r = co.nodo(f'Pantografo_{i}', root); r.empty_display_size = .4; ba, ia, sa, me = m if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in m]; ib, sb = copia(f'Panto_{i}_inferior_b', ia), copia(f'Panto_{i}_superior_b', sa); r.rotation_euler = (0, 0, 0 if i == 1 else pi)
        jb = co.nodo(f'Panto_{i}_lado_b', r, (0, -YP+p6.AB, p6.ZP)); jb.empty_display_size = .2; jb.rotation_euler = (0, 0, pi); ba.parent = ia.parent = r; ia.location = (0, -YP-p6.AB, p6.ZP); ib.parent = jb; sa.parent = ia; sb.parent = ib; sa.location = sb.location = (0, -p6.L1, 0); me.parent = sa; me.location = (0, p6.L2, 0)
        j = (ia, sa, ib, sb, me); pan.append(j)
        for o, g in zip(j, p6.giros(math.radians(4 if i == 1 else 34))): o.rotation_euler = g          # el 1 plegado, el 2 en toma
    def pistas(_):
        for k in (0, 1):
            fr = [[] for _ in range(5)]
            for t in range(1, 122, 6):
                u = (t-1)/120; u = u*u*(3-2*u); [l.append((t, g)) for l, g in zip(fr, p6.giros(math.radians(4+34*u)))]
            for o, l in zip(pan[k], fr): p6.r9.pista(o, f'Pantografo_{k+1}_subir', l)
    return pl.acabar(lv, antes, ejes, None, pistas)
if __name__ == '__main__':
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, '278')
    for lv in (0, 1, 2):
        c = montar(lv, mat); g = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}; co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_278_LOD{lv}.glb', lv == 0)
        for o, (l, e) in g.items():                                             # el exportador deja las piezas donde acabo su animacion
            d = o.animation_data
            if d: d.action = None; d.use_nla = True; [(setattr(t, 'is_solo', False), setattr(t, 'mute', True)) for t in d.nla_tracks]
            o.location, o.rotation_euler = l, e
    co.guardar_blend(f'{SAL}/Renfe_278.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
