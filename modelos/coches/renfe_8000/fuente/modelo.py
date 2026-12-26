"""Coches Renfe de la serie 8000, de segunda (BB-8500) y de primera (AA-8000), con bogies Minden-Deutz: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril. Los dos costados son iguales girados: r = distancia al centro hacia la derecha de quien mira."""
import os, sys, math, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, co, geo; tx = co.cargar('texturas_8000', AQUI+'/texturas.py'); R, B = '@rojo', '@sucio'; RR = pl.RR
# ---- medidas publicadas
TOPES, PIVOTES, ANCHO, ALTO, EMPATE = 26.40, 19.00, 2.825, 4.05, 2.50
# ---- medidas tomadas de las fotos o supuestas (ver README)
W, YC, PISO, TECHO = ANCHO/2, 13.05, 1.25, 3.42; ZB, ZA, PU = tx.ZB, tx.ZA, tx.PU; XI = W-.07; V0, V1 = 2.06, 2.97; RC = .46; ESTRECHA = 11.72          # caja, suelo, cielo raso, ventanas, radio del hombro del techo y donde empieza a estrecharse
C = None                                                                       # el coche que se esta haciendo
ancho = lambda y: W-.055*max(0, abs(y)-ESTRECHA)/(YC-ESTRECHA)                   # los extremos se estrechan un poco
def ventanas():
    """(r, ancho, clase) de las ventanas de un costado: d departamento, t extrema, w retrete"""
    return [((i-(C.n-1)/2)*C.paso, C.vano, 'd') for i in range(C.n)]+[(-11.05, .80, 'w'), (11.05, .80, 't')]
def malla(P, G, U, col='#uv'):
    """superficie de puntos con sus vertices compartidos, para que el sombreado sea continuo; las normales miran a la izquierda del recorrido"""
    n, m = len(G), len(G[0]); f = [(i*m+j, i*m+j+1, (i+1)*m+j+1, (i+1)*m+j) for i in range(n-1) for j in range(m-1)]; P.ab.add(P.npr); P.add([p for q in G for p in q], f, col, U and [[(*U[k//m][k % m], 0) for k in q] for q in f])
def perfil(lv, W=W, RC=RC, ZA=ZA, ALTO=ALTO):
    """medio perfil del techo, del alero al eje: (x, z, desarrollo)"""
    na, nc = ((6, 9), (3, 4), (1, 2))[lv]; R2 = ((W-RC)**2+(ZA-ALTO)**2-RC**2)/(2*(ALTO-ZA-RC)); A1 = math.atan2(ZA-ALTO+R2, W-RC)
    Q = [(W-RC+RC*cos(A1*k/na), ZA+RC*sin(A1*k/na)) for k in range(na+1)]+[(R2*cos(a), ALTO-R2+R2*sin(a)) for a in (A1+(pi/2-A1)*k/nc for k in range(1, nc+1))]; L = [0]
    for a, b in zip(Q, Q[1:]): L.append(L[-1]+math.dist(a, b))
    return [(x, z, l) for (x, z), l in zip(Q, L)]
CAE = 1.35                                                                     # largo del tramo en que el techo baja hacia el testero
baja = lambda y: .10+.90*math.sqrt(max(0, 1-(max(0, abs(y)-(YC-CAE))/CAE)**2))
def zt(x, y=0):
    q = perfil(0); return ZA+(float(np.interp(abs(x), [p[0] for p in q][::-1], [p[1] for p in q][::-1]))-ZA)*baja(y)
def techo(P):
    K = perfil(P.lv); n = (9, 5, 3)[P.lv]; fin = [YC-CAE+CAE*sin(pi/2*k/n) for k in range(n+1)]; m = (8, 4, 1)[P.lv]; Y = [-y for y in fin[::-1]]+[-fin[0]+2*fin[0]*k/m for k in range(1, m)]+fin; Z = tex.Z['techo']; Lm = K[-1][2]
    perf = [(-x, z, l) for x, z, l in K]+[(x, z, 2*Lm-l) for x, z, l in K[-2::-1]]
    G = [[(x*ancho(y)/W, y, ZA+(z-ZA)*baja(y)) for y in Y] for x, z, _ in perf]; U = [[tex.uv_zona(Z, y+13.1, min(l, 2*Lm-l)*.72) for y in Y] for _, _, l in perf]; malla(P, [q[::-1] for q in G], [q[::-1] for q in U])
    for y, e in ((-YC, -1), (YC, 1)):                                            # testero, por debajo de la curva del techo
        x = ancho(YC); q = [(-x, PISO), (x, PISO)]+[(p[0]*x/W, ZA+(p[1]-ZA)*baja(YC)) for p in perf[::-1]]; c = V((0, y, 2.4)); P.ab.add(P.npr); N = len(q); k = [(N, i, (i+1) % N) for i in range(N)]
        P.add([(a, y, b) for a, b in q]+[tuple(c)], [t if e < 0 else t[::-1] for t in k], '#uv', [[(*tex.uv_zona(tex.ROJO, (q+[(0, 2.4)])[i][0]+4, ((q+[(0, 2.4)])[i][1]-1.2)*.28), 0) for i in (t if e < 0 else t[::-1])] for t in k])
    if P.lv < 2:                                                               # respiraderos, uno por departamento, y vierteaguas
        for i in range(C.n):
            x = -.22; y = (i-(C.n-1)/2)*C.paso; z = zt(x); P.loft([[(x+a*.13*k, y+b*.24*k, z+h) for a, b in ((-1, -.6), (-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6))] for k, h in ((1, -.03), (1, .014), (.82, .032), (.5, .040))], 'aluminio')
        for s in (1, -1): P.tube([(s*(ancho(y)+.004), y, ZA+.004) for y in (-YC+.02, -ESTRECHA, ESTRECHA, YC-.02)], .011, 5, 'aluminio')
def costado(P, s):
    """chapa del costado con los huecos de las ventanas, y su forro por dentro"""
    H = [(s*r, a, V0, V1) for r, a, _ in ventanas()]+[(s*e*(PU[0]+PU[1])/2, .36, 1.98, V1) for e in (1, -1)]; H = [(y-a/2, y+a/2, c, d) for y, a, c, d in H] if P.lv < 2 else []
    ys = sorted({-YC, -ESTRECHA, 0, ESTRECHA, YC, *(q for h in H for q in h[:2])}); zs = sorted({ZB, ZA, *(q for h in H for q in h[2:])})
    for a, b in zip(ys, ys[1:]):
        for c, d in zip(zs, zs[1:]):
            m, n = (a+b)/2, (c+d)/2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in H): continue
            nu, nv = (max(1, round((b-a)/.6)), max(1, round((d-c)/.5))); P.chapa((s*ancho(a), a, c), (s*ancho(b), b, c), (s*ancho(b), b, d), (s*ancho(a), a, d), nu, nv, '@lado', (s, 0, 0))
            if P.lv < 2: c_ = max(c, PISO); P.chapa((s*XI, a, c_), (s*XI, b, c_), (s*XI, b, d), (s*XI, a, d), 1, 1, 'forro', (-s, 0, 0))
def aro(P, S, y, z, w, h, g, r, col, o0=-.05, o1=.012, dentro=.012, paso=0, re=None):
    """marco de esquinas redondas: canto exterior, cara y derrame hacia dentro. paso: largo maximo de cada lado, si la pared es curva. re: radio de las esquinas de fuera, si no es r+g"""
    n = (4, 2, 1)[P.lv]; f = lambda d, k: geo.roundpoly([(y-w/2-d, z-h/2-d), (y+w/2+d, z-h/2-d), (y+w/2+d, z+h/2+d), (y-w/2-d, z+h/2+d)], k, n); E, I = f(g, re or r+g), f(-dentro, r)
    if paso: K = [max(1, math.ceil(math.dist(E[i], E[(i+1) % len(E)])/paso)) for i in range(len(E))]; E, I = [[tuple(V(q[i]).lerp(V(q[(i+1) % len(q)]), j/k)) for i, k in enumerate(K) for j in range(k)] for q in (E, I)]
    A = [[S(*p, -.004) for p in E], [S(*p, o1) for p in E], [S(*p, o1) for p in I], [S(*p, o0) for p in I]]; m = len(E); vs = [p for q in A for p in q]; fs = [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(3) for j in range(m)]
    q = [vs[i] for i in fs[m]]; no = (q[1]-q[0]).cross(q[2]-q[0]); fuera = S(y, z, 1)-S(y, z, 0); P.ab.add(P.npr); P.add(vs, fs if no.dot(fuera) > 0 else [t[::-1] for t in fs], col)
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; techo(P); P.chapa((-W+.01, -YC+.01, ZB+.02), (W-.01, -YC+.01, ZB+.02), (W-.01, YC-.01, ZB+.02), (-W+.01, YC-.01, ZB+.02), 2, 10, B, (0, 0, -1))
    for s in (1, -1):
        costado(P, s); S = lambda y, z, o=0.: V((s*(ancho(y)+o), y, z)); X = (s, 0, 0)
        for r, a, k in ventanas()+[(e*(PU[0]+PU[1])/2, .36, 'p') for e in (1, -1)]:
            y = s*r; z0 = 1.98 if k == 'p' else V0; z, h = (z0+V1)/2, V1-z0
            if d2: aro(P, S, y, z, a, h, .022, .07, 'laton')
            if not d2: P.chapa(*[S(p, q, .006) for p, q in ((y-a/2, z0), (y+a/2, z0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'lechoso' if k == 'w' else 'cristal', X)
            elif k == 'w': P.chapa(*[S(p, q, -.03) for p, q in ((y-a/2, z0), (y+a/2, z0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'lechoso', X)
            if d2 and k != 'p': P.box(S(y-a/2, z+.05, -.035), S(y+a/2, z+.085, -.004), 'laton', 0)
        for e in (1, -1):                                                        # puertas: asideros, manilla, umbral y estribos
            c = s*e*(PU[0]+PU[1])/2; dentro = -1 if c > 0 else 1; ya = c+dentro*.50
            if d2:
                for y in (ya, c-dentro*.32): P.tube([S(y, 1.36, -.01), S(y, 1.36, .055), S(y, 2.02, .055), S(y, 2.02, -.01)], .015, 7, 'laton', bend=.03)
                P.box(S(c+dentro*.30, 1.78, -.005), S(c+dentro*.36, 1.90, .012), 'laton', 0); P.viga(S(c+dentro*.33, 1.84, .035), S(c+dentro*.19, 1.83, .035), .025, .012, X, 'laton', 0)
            for z, w in ((.86, .20), (.52, .26)) if d2 else (): P.box((s*(W-.06-w), c-.36, z), (s*(W-.04), c+.36, z+.03), B, .004 if d1 else 0); [P.box((s*(W-.10), c+k*.34-.012, z), (s*(W-.05), c+k*.34+.012, ZB+.02), B, 0) for k in (1, -1)]
        P.box((s*(W-.13), -11.6, .93), (s*(W-.05), 11.6, ZB+.03), B, 0)                      # larguero
    for y, e in ((-YC, -1), (YC, 1)): testero(P, y, e)
    if d2: interior(P)
    return lambda o: o.__setitem__('liso', [1-tex.ROJO[0]/tex.H, 1.])
def testero(P, y, e):
    """puerta de paso entre los tres burletes de goma, faroles de cola, tomas y barandillas"""
    d1, d2 = P.lv == 0, P.lv < 2; f = lambda a, b: sorted((y+e*a, y+e*b)); T = TOPES/2-YC; n = (0, e, 0)
    for s in (1, -1): P.cyl((s*.63, y+e*(T-.145), PISO+.02), (s*.63, y+e*(T-.145), 3.40), .145, 16, 'goma', bev=.02 if d1 else 0)
    P.cyl((-.775, y+e*(T-.145), 3.42), (.775, y+e*(T-.145), 3.42), .1449, 16, 'goma', bev=.02 if d1 else 0); q = f(0, T-.03); P.box((-.50, q[0], 1.22), (.50, q[1], 1.25), 'hierro', 0)
    q = f(0, .012); P.box((-.40, q[0], PISO), (.40, q[1], 3.16), R, 0); q = f(.01, .018); P.box((-.21, q[0], 2.10), (.21, q[1], 2.95), 'cristal', 0)
    for s in (1, -1):
        q = f(0, .05); P.box((s*1.06, q[0], 2.35), (s*1.22, q[1], 2.52), 'negro', 0); q = f(.05, .056); P.box((s*1.08, q[0], 2.37), (s*1.20, q[1], 2.50), 'rojo', 0)
        if d2: q = f(0, .07); P.box((s*1.02-.06, q[0], 1.42), (s*1.02+.06, q[1], 1.62), 'negro', .01 if d1 else 0); P.tube([(s*1.18, y-e*.01, 1.50), (s*1.18, y+e*.06, 1.50), (s*1.18, y+e*.06, 2.15), (s*1.18, y-e*.01, 2.15)], .013, 6, 'laton', bend=.03); q = f(0, .05); P.box((s*1.0-.05, q[0], 2.72), (s*1.0+.05, q[1], 2.86), 'negro', 0)
def interior(P):
    """departamentos hacia -X y pasillo hacia +X"""
    d1 = P.lv == 0; L = C.n*C.paso/2; XT = .56; M = 'madera'; a = C.asiento; w = ESTRECHA
    P.chapa((-XI, -YC+.05, PISO), (XI, -YC+.05, PISO), (XI, YC-.05, PISO), (-XI, YC-.05, PISO), 4, 26, 'suelo', (0, 0, 1)); P.chapa((-XI, -w, TECHO), (XI, -w, TECHO), (XI, w, TECHO), (-XI, w, TECHO), 4, 26, 'forro', (0, 0, -1))
    for e in (1, -1): P.chapa((-XI, e*w, ZA-.03), (XI, e*w, ZA-.03), (XI, e*(YC-.05), ZA-.03), (-XI, e*(YC-.05), ZA-.03), 1, 1, 'forro', (0, 0, -1))
    for s in (1, -1): P.chapa((s*XI, -w, ZA-.02), (s*XI, w, ZA-.02), (s*(XI-.03), w, TECHO), (s*(XI-.03), -w, TECHO), 26, 1, 'forro', (-s, 0, 0))
    for y in (-w, w): P.box((-XI, y-.02, PISO), (-.40, y+.02, TECHO), M, 0); P.box((.40, y-.02, PISO), (XI, y+.02, TECHO), M, 0)          # mamparas de las plataformas
    for e in (1, -1): P.box((-XI, e*L-.02, PISO), (XT, e*L+.02, TECHO), M, 0)
    for i in range(C.n):
        y0 = -L+i*C.paso; y1 = y0+C.paso; ym = (y0+y1)/2
        if i: P.box((-XI, y0-.02, PISO), (XT, y0+.02, TECHO), M, 0)
        for p, q in ((y0+.02, ym-.36), (ym+.36, y1-.02)): P.box((XT-.03, p, PISO), (XT, q, TECHO), M, 0)          # mampara del pasillo; la puerta, acristalada, queda abierta
        P.box((XT-.03, ym-.36, 3.12), (XT, ym+.36, TECHO), M, 0)
        for y, e in ((y0+.02, 1), (y1-.02, -1)):
            f = lambda p, q: sorted((y+e*p, y+e*q)); p, q = f(0, .60); P.box((-XI+.03, p, PISO+.28), (XT-.10, q, PISO+.45), a, .03); p, q = f(.0, .14); P.box((-XI+.03, p, PISO+.45), (XT-.10, q, PISO+1.18), a, .03)
            if d1:
                n = C.banco; an = (XT-.13+XI)/n
                for k in range(n+1): x = -XI+.03+an*k; p, q = f(.13, .19 if 0 < k < n else .5); P.box((x-.02, p, PISO+(.62 if C.clase == 1 else .85)), (x+.02, q, PISO+(.68 if C.clase == 1 else 1.12)), a if C.clase == 2 else 'cabezal', 0) if C.clase == 1 or 0 < k < n else None
                for k in range(n): x = -XI+.03+an*(k+.5); p, q = f(.13, .150); P.box((x-an*.36, p, PISO+.93), (x+an*.36, q, PISO+1.15), 'cabezal', 0)
                p, q = f(.0, .42); P.box((-XI+.03, p, PISO+1.72), (XT-.06, q, PISO+1.745), 'aluminio', 0)          # portaequipajes
        if d1: P.box((-XI+.0, ym-.16, PISO+.62), (-XI+.26, ym+.16, PISO+.645), M, 0)
    if d1: P.tube([(XI-.05, -L, 2.12), (XI-.05, L, 2.12)], .012, 5, 'laton')
def cristales(P):
    if P.lv > 1: return
    for s in (1, -1):
        for r, a, k in ventanas()+[(e*(PU[0]+PU[1])/2, .36, 'p') for e in (1, -1)]:
            if k != 'w': y = s*r; z0 = 1.98 if k == 'p' else V0; P.chapa(*[(s*(ancho(p)-.026), p, q) for p, q in ((y-a/2, z0), (y+a/2, z0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'cristal', (s, 0, 0))
def detalles(P):
    """bajos: traviesas, topes, enganche, baterias, depositos y freno"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .015 if d1 else 0; YT = YC-.45
    for s in (1, -1):
        P.box((s*.30, -YT, .90), (s*.42, YT, ZB+.02), B, 0)
        for y0, y1, z, k in ((-6.15, -3.95, .58, 2), (-3.90, -1.75, .58, 2), (1.45, 2.05, .62, 1), (2.35, 3.55, .66, 2)):
            a, b = sorted((s*y0, s*y1)); P.box((s*.66, a, z), (s*(W-.12), b, ZB), B, bv)
            if d2:
                for i in range(k): p = a+(b-a)*(i+.5)/k; P.box((s*(W-.125), p-(b-a)/k*.44, z+.05), (s*(W-.105), p+(b-a)/k*.44, ZB-.10), B, .004 if d1 else 0); P.box((s*(W-.11), p-.05, z+.20), (s*(W-.09), p+.05, z+.23), 'hierro', 0)
        P.cyl((s*.95, s*4.0, .80), (s*.95, s*5.6, .80), .17, 16, B, bev=.03 if d1 else 0); P.cyl((-s*.10, s*1.0, .80), (-s*.10, s*1.7, .80), .15, 14, B, bev=.02 if d1 else 0)
        if d2: P.tube([(s*.52, -YT, .98), (s*.52, YT, .98)], .018, 6, 'negro')
    for y in (-YT+.1, -PIVOTES/2, -2.8, 2.8, PIVOTES/2, YT-.1): P.box((-W+.06, y-.10, .93), (W-.06, y+.10, ZB+.02), B, 0)
    P.box((-.25, -PIVOTES/2-.3, .84), (.25, -PIVOTES/2+.3, ZB), B, 0); P.box((-.25, PIVOTES/2-.3, .84), (.25, PIVOTES/2+.3, ZB), B, 0)
    for M in (pl.Matrix(), pl.ROT):
        P.M = M; P.box((-1.28, -YT-.02, .88), (1.28, -YT+.08, 1.23), B, bv); P.chapa((-1.33, -YC+.01, PISO+.001), (1.33, -YC+.01, PISO+.001), (1.33, -YT, PISO+.001), (-1.33, -YT, PISO+.001), 1, 1, B, (0, 0, -1)); pl.topes(P, -YT-.02, -TOPES/2, 1.06, col=B); pl.enganche(P, -YT-.02, 1.04, col=B)
    P.M = pl.Matrix()
def bogie(P):
    """Minden-Deutz: largueros altos, cajas guiadas por ballestas planas con un muelle a cada lado, y traviesa colgada sobre dos muelles grandes en el centro. El extremo exterior mira a -Y"""
    d1, d2 = P.lv == 0, P.lv < 2; h = EMPATE/2; bv = .010 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-h-.52, .70), (-h-.52, .84), (-.62, .84), (-.45, .72), (.45, .72), (.62, .84), (h+.52, .84), (h+.52, .70), (.74, .70), (.52, .56), (-.52, .56), (-.74, .70)], 'x', s*1.02, s*1.17, B, bv)
        P.box((s*.92, -.40, .30), (s*1.26, .40, .37), B, bv)                                    # bandeja de los muelles y soporte de la traviesa
        for y in (-.20, .20):
            if d1: P.coil((s*1.12, y, .37), (s*1.12, y, .80), .105, .021, 4.5, 'muelle', seg=10, n=5); P.cyl((s*1.12, y, .37), (s*1.12, y, .80), .06, 8, 'negro')
            else: P.cyl((s*1.12, y, .37), (s*1.12, y, .80), .115, 10, 'muelle')
        P.box((s*.70, -.36, .80), (s*1.30, .36, .92), B, bv)
        if d2:
            for y in (-.46, .46): P.viga((s*1.22, y, .90), (s*1.22, y, .33), .05, .03, X, B, 0)
            P.cyl((s*1.25, .0, .36), (s*1.25, .0, .62), .040, 9, 'negro'); P.cyl((s*1.25, 0, .62), (s*1.25, 0, .86), .024, 7, 'acero')          # amortiguador
        for e in (1, -1):
            y = e*h; P.box((s*1.02, y-.14, RR-.13), (s*1.24, y+.14, RR+.17), B, .02 if d1 else 0); P.lathe((s*1.23, y, RR), X, [(.125, 0), (.125, .035), (.10, .055), (.004, .062)], 16, B); P.box((s*1.03, y-.34, RR-.17), (s*1.23, y+.34, RR-.125), B, bv)
            for k in (1, -1):
                yy = y+k*.245
                if d1: P.coil((s*1.12, yy, RR-.125), (s*1.12, yy, .70), .082, .017, 4.6, 'muelle', seg=9, n=5); P.cyl((s*1.12, yy, RR-.12), (s*1.12, yy, .69), .045, 8, 'negro')
                else: P.cyl((s*1.12, yy, RR-.125), (s*1.12, yy, .70), .084, 10, 'muelle')
            if d2:
                a, b = sorted((y-e*.14, y-e*.72)); P.box((s*1.06, a, RR-.06), (s*1.20, b, RR-.045), 'acero', 0); P.box((s*1.06, a, RR+.045), (s*1.20, b, RR+.06), 'acero', 0); a, b = sorted((y-e*.66, y-e*.76)); P.box((s*1.05, a, RR-.10), (s*1.21, b, .72), B, bv)          # ballestas de guiado
                P.box((s*1.10, y-.03, RR+.17), (s*1.16, y+.03, .72), B, 0)
                for k in (1, -1): y_ = y+k*(RR+.03); a, b = sorted((y_, y_+k*.05)); P.box((s*.79, a, RR-.15), (s*.88, b, RR+.15), 'zapata', .006 if d1 else 0); P.viga((s*.835, y_+k*.05, RR), (s*.835, y_+k*.10, .80), .05, .03, X, B, 0)
    P.box((-1.10, -.24, .50), (1.10, .24, .80), B, bv); P.cyl((0, 0, .78), (0, 0, .92), .22, 16, B)
    for e in (1, -1):
        P.box((-1.10, e*(h+.50)-.05, .70), (1.10, e*(h+.50)+.05, .82), B, bv)
        if d2: [P.cyl((-.82, e*k, RR-.02), (.82, e*k, RR-.02), .028, 8, B) for k in (h-.54, h+.54)]
    P.cyl((-.30, .56, .62), (.30, .56, .62), .13, 14, B, bev=.02 if d1 else 0)                    # dinamo
pl.bogie, pl.EMPATE = bogie, EMPATE
def partes(k):
    """prepara el coche k y devuelve sus piezas"""
    global C, tex; C = tx.COCHES[k]; tex = C.tex; return {'Caja': caja, 'Detalles': detalles, 'Cristales': cristales}
if __name__ == '__main__':
    for k in sys.argv[1:] or tx.COCHES: p = partes(k); pl.generar(C.nombre, k, SAL, tex, PIVOTES, p, None)
