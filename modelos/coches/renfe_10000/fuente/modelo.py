"""Coches Renfe de la serie 10000: primera (A10x), segunda (B11x), segunda con cafeteria (BR4x) y literas (Bc10x), en dos decoraciones y con bogies Gran Confort. Tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy; admite nombres de coche). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril. Los dos costados son iguales girados: r = distancia al centro hacia la derecha de quien mira.
Varias piezas (superficies, marcos, perfil del techo y departamentos) vienen de los coches 8000."""
import os, sys, math, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, co, geo; tx = co.cargar('texturas_10000', AQUI+'/texturas.py'); b8 = co.cargar('modelo_8000', AQUI+'/../../renfe_8000/fuente/modelo.py'); B = '@sucio'
# ---- medidas publicadas: longitud, ancho y alto. Las demas, medidas en las fotos o supuestas (ver README)
TOPES, PIVOTES, ANCHO, ALTO, EMPATE = 26.40, 18.40, 2.870, 4.05, 2.56; pl.RR = RR = .46
W, YC, PISO, TECHO = ANCHO/2, 13.05, 1.25, 3.42; Z0, ZB, ZA, PU = tx.Z0, tx.ZB, tx.ZA, tx.PU; XI = W-.07; V0, V1 = 1.96, 2.96; CH = .09          # CH: chaflan de las esquinas del testero
PC, PV, ZPV, ZPA = (PU[0]+PU[1])/2, .58, (1.93, 2.90), 3.07; EE, CORRE = 10.94, 1.04          # puerta: centro, ancho y alturas de su ventana y dintel; mampara del vestibulo y recorrido de la hoja
C = tex = None; b8.W, b8.YC, b8.XI, b8.ESTRECHA, b8.PU, b8.ancho = W, YC, XI, 11.30, PU, lambda y: W; malla, aro = b8.malla, b8.aro
perfil = lambda lv: b8.perfil(lv, W, .50, ZA, ALTO)
baja = lambda y: 1-.10*max(0, (abs(y)-(YC-.30))/.30)**2                          # el techo cae un poco en la punta
def zt(x, y=0): q = perfil(0); return ZA+(float(np.interp(abs(x), [p[0] for p in q][::-1], [p[1] for p in q][::-1]))-ZA)*baja(y)
mete = lambda y: CH*max(0, abs(y)-(YC-CH))/CH                                    # lo que se mete el costado en la esquina
def techo(P):
    d1, d2 = P.lv == 0, P.lv < 2; K = perfil(P.lv); fin = (YC-.30, YC-.15, YC) if d1 else (YC-.30, YC) if d2 else (YC-.30, YC); m = (6, 3, 1)[P.lv]; Y = [-y for y in fin[::-1]]+[-fin[0]+2*fin[0]*k/m for k in range(1, m)]+list(fin); Z = tex.Z['techo']; Lm = K[-1][2]
    perf = [(-x, z, l) for x, z, l in K]+[(x, z, 2*Lm-l) for x, z, l in K[-2::-1]]
    G = [[(x*(1-mete(y)/W), y, ZA+(z-ZA)*baja(y)) for y in Y] for x, z, _ in perf]; U = [[tex.uv_zona(Z, y+13.1, min(l, 2*Lm-l)*.72) for y in Y] for _, _, l in perf]; malla(P, [q[::-1] for q in G], [q[::-1] for q in U])
    for y, e in ((-YC, -1), (YC, 1)):                                            # tapa del testero, bajo la curva del techo
        q = [(-W+CH, ZA), (W-CH, ZA)]+[(p[0]*(1-CH/W), ZA+(p[1]-ZA)*baja(YC)) for p in perf[::-1]][1:-1]; N = len(q); q.append((0, 3.45)); P.ab.add(P.npr); k = [(N, i, (i+1) % N) for i in range(N)]; P.add([(a, y, b) for a, b in q], [t if e < 0 else t[::-1] for t in k], '#uv', [[(*tex.uv_zona(Z, 6+q[i][0], (q[i][1]-3.2)*.9), 0) for i in (t if e < 0 else t[::-1])] for t in k])
    if not d2: return
    yr = 10.55
    for x in ((-1.05, -.80, -.55, -.30, .30, .55, .80, 1.05) if d1 else (-.92, -.42, .42, .92)):          # nervios largos del techo
        z = zt(x); a = math.atan((zt(x+.02)-zt(x-.02))/.04); n = V((-sin(a), 0, cos(a))); c = V((x, 0, z)); u = V((cos(a), 0, sin(a))); P.loft([[c+V((0, y, 0))+u*p+n*h for p, h in ((-.035, -.01), (-.018, .018), (.018, .018), (.035, -.01))] for y in (-yr, yr)], co_techo())
    for s in (1, -1): P.tube([(s*(W+.004), -YC+CH, ZA+.004), (s*(W+.004), YC-CH, ZA+.004)], .012, 5, 'aluminio')          # canalon
    for y, L, an, h in ((-9.75, .85, 1.0, .085), (9.55, .60, .55, .07), (3.1, .40, .45, .05), (-3.4, .40, .45, .05)):          # tomas y extractores
        z = zt(an/2); a, b = y-L/2, y+L/2; P.box((-an/2, a, z-.05), (an/2, b, ALTO+h-.03), 'cofre', .02 if d1 else 0)
        if d1 and L > .5: [P.box((-an/2+.05, a-.004, z+.04+k*.03), (an/2-.05, a+.01, z+.055+k*.03), 'negro', 0) for k in range(int((ALTO+h-.03-z-.06)/.03))]
co_techo = lambda: 'techo_e' if C.librea == 'estrella' else 'techo_b'
def costado(P, s):
    """chapa del costado con los huecos de las ventanas y de las puertas, y su forro por dentro. La hoja va aparte"""
    d2 = P.lv < 2; H = [(s*r-a/2, s*r+a/2, V0, V1) for r, a, _ in C.ventanas()] if d2 else []; D = [tuple(sorted((s*e*PU[0], s*e*PU[1]))) for e in (1, -1)]
    ys = sorted({-YC+CH, 0, YC-CH, *(q for h in H for q in h[:2]), *(q for d in D for q in d)}); zs = sorted({Z0, ZB, ZPA, ZA, *(q for h in H for q in h[2:])})
    for a, b in zip(ys, ys[1:]):
        for c, d in zip(zs, zs[1:]):
            m, n = (a+b)/2, (c+d)/2; pu = any(q[0] < m < q[1] for q in D)
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in H) or (n < ZB and abs(m) < PU[0]) or (d2 and pu and n < ZPA): continue
            P.chapa((s*W, a, c), (s*W, b, c), (s*W, b, d), (s*W, a, d), max(1, round((b-a)/1.2)) if not d2 else max(1, round((b-a)/.8)), 1, '@lado', (s, 0, 0))
            if d2 and d > PISO: P.chapa((s*XI, a, max(c, PISO)), (s*XI, b, max(c, PISO)), (s*XI, b, d), (s*XI, a, d), 1, 1, 'forro', (-s, 0, 0))
    for e in (1, -1):                                                          # esquina achaflanada, y la chapa que baja hacia la puerta
        y = e*YC; q = [(s*W, y-e*CH, Z0), (s*(W-CH), y, Z0), (s*(W-CH), y, ZA), (s*W, y-e*CH, ZA)]; plana(P, q, (s, e, 0), lambda p: tex.uv_lado(s*12.9, p[2], s, 1))
        if d2: a = s*e*PU[0]; g = -1 if a > 0 else 1; q = [(s*W, a, Z0+.02), (s*W, a, ZB), (s*W, a+g*.36, ZB)]; plana(P, q, (s, 0, 0), lambda p: tex.uv_lado(p[1], p[2], s))
def plana(P, q, out, uv):
    """cara suelta con su textura, orientada hacia 'out'"""
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[2]-q[0]); q = q if n.dot(V(out)) > 0 else q[::-1]; P.ab.add(P.npr); P.add(q, [list(range(len(q)))], '#uv', [[(*uv(p), 0) for p in q]])
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; techo(P); P.chapa((-W+.01, -PU[0], ZB+.02), (W-.01, -PU[0], ZB+.02), (W-.01, PU[0], ZB+.02), (-W+.01, PU[0], ZB+.02), 2, 10, B, (0, 0, -1))
    for e in (1, -1): x = W-.64 if d2 else W-.02; P.chapa((-x, e*PU[0], ZB+.02), (x, e*PU[0], ZB+.02), (x, e*(YC-.5), ZB+.02), (-x, e*(YC-.5), ZB+.02), 1, 1, B, (0, 0, -1))          # bajo los vestibulos
    for s in (1, -1):
        costado(P, s); S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0)
        for r, a, k in C.ventanas():
            y = s*r; z, h = (V0+V1)/2, V1-V0
            if d2: aro(P, S, y, z, a, h, .026, .085, 'aluminio', o1=.010); d1 and aro(P, S, y, z, a-.02, h-.02, .012, .075, 'goma', o1=.006)
            if not d2: P.chapa(*[S(p, q, .006) for p, q in ((y-a/2, V0), (y+a/2, V0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'cristal', X)
            elif k == 'w': P.chapa(*[S(p, q, -.03) for p, q in ((y-a/2, V0), (y+a/2, V0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'lechoso', X)
            if d2 and k in 'db': P.box(S(y-a/2, 2.615, -.03), S(y+a/2, 2.645, -.002), 'aluminio', 0)          # hoja de arriba, que se abate
            if d1 and k == 'd': [P.box((s*(XI-.035), y+e*a/2-.07*(e > 0)-.01, 1.92), (s*(XI-.008), y+e*a/2+.07*(e < 0)+.01, 3.0), 'cortina', .008) for e in (1, -1)]
        for e in (1, -1):
            c = s*e*PC; dentro = -1 if c > 0 else 1; h = (PU[1]-PU[0])/2
            if not d2:
                P.chapa(*[S(p, q, .006) for p, q in ((c-PV/2, ZPV[0]), (c+PV/2, ZPV[0]), (c+PV/2, ZPV[1]), (c-PV/2, ZPV[1]))], 1, 1, 'cristal', X)
                for y in (c-h, c+h): P.chapa(*[S(p, q, .005) for p, q in ((y-.01, Z0), (y+.01, Z0), (y+.01, ZPA), (y-.01, ZPA))], 1, 1, 'negro', X)
                continue
            for y, o in ((c-h, 1), (c+h, -1)): P.chapa(S(y, Z0), S(y, ZPA), S(y, ZPA, -.16), S(y, Z0, -.16), 1, 1, 'forro', (0, o, 0))          # jambas, dintel y escalera
            P.chapa(S(c-h, ZPA), S(c+h, ZPA), S(c+h, ZPA, -.16), S(c-h, ZPA, -.16), 1, 1, 'forro', (0, 0, -1)); P.box(S(c-h, ZPA+.015, -.004), S(c+h, ZPA+.045, .022), 'aluminio', 0)
            for z, f in ((.62, .16), (.93, .40), (PISO, .62)): P.box(S(c-h, z-.03, -f), S(c+h, z, -.05 if z > .7 else -.02), 'acero', 0); P.chapa(S(c-h, z-.30, -f), S(c+h, z-.30, -f), S(c+h, z, -f), S(c-h, z, -f), 1, 1, 'suelo', X) if z > .7 else None
            for y, o in ((c-h, 1), (c+h, -1)): P.chapa(S(y, Z0+.02, -.62), S(y, PISO, -.62), S(y, PISO, -.03), S(y, Z0+.02, -.03), 1, 1, 'suelo', (0, o, 0)); P.tube([S(y+o*.05, 1.45, -.17), S(y+o*.09, 1.45, -.17), S(y+o*.09, 2.35, -.17), S(y+o*.05, 2.35, -.17)], .014, 6, 'inox', bend=.03)
            P.box(S(c-.48, .40, -.24), S(c+.48, .43, .04), 'acero', 0); [P.cyl(S(c+k*.50, .43, -.02), S(c+k*.56, .43, -.02), .045, 10, 'cofre') for k in (1, -1)]; [P.box(S(c+k*.44-.015, .42, -.20), S(c+k*.44+.015, Z0+.05, -.17), B, 0) for k in (1, -1)]          # estribo plegable
            k = c-dentro*(h+.16); P.box(S(k-.055, 1.20, -.004), S(k+.055, 1.44, .012), 'inox', .004 if d1 else 0); P.box(S(k-.02, 1.28, .01), S(k+.02, 1.36, .018), 'verde_p', 0)          # mando de la puerta
            a, b = sorted((c+dentro*(h+.12), c+dentro*(h+.72))); P.box(S(a, .985, -.01), S(b, 1.045, .035), 'inox', .006 if d1 else 0); P.lathe(S(s*e*10.27, 2.87, 0), X, [(.045, 0), (.045, .012), (.03, .022), (0, .026)], 12, 'rojo')          # luz del estribo y piloto
        P.box((s*(W-.13), -PU[0]+.5, .85), (s*(W-.05), PU[0]-.5, ZB+.03), B, 0)          # larguero
    for y, e in ((-YC, -1), (YC, 1)): testero(P, y, e)
    if d2: interior(P)
    return lambda o: o.__setitem__('liso', [1-tex.ROJO[0]/tex.H, 1.])
def testero(P, y, e):
    """chapa del testero, con sus franjas; puerta doble de paso entre los tres burletes, pilotos, tomas y pasarela"""
    d1, d2 = P.lv == 0, P.lv < 2; f = lambda a, b: sorted((y+e*a, y+e*b)); T = TOPES/2-YC; n = (0, e, 0); pu = C.L['puerta']; X2 = W-CH; hp = .52
    for x0, x1 in ((-X2, -hp), (hp, X2)): plana(P, [(x0, y, Z0+.16), (x1, y, Z0+.16), (x1, y, ZA), (x0, y, ZA)], n, lambda p: tex.uv_lado(5+p[0], p[2], 1, 1))
    plana(P, [(-hp, y, 3.22-.02), (hp, y, 3.22-.02), (hp, y, ZA), (-hp, y, ZA)], n, lambda p: tex.uv_lado(5+p[0], p[2], 1, 1)); plana(P, [(-hp, y, Z0+.16), (hp, y, Z0+.16), (hp, y, PISO), (-hp, y, PISO)], n, lambda p: tex.uv_lado(5+p[0], .75, 1, 1))
    P.chapa((-X2, y, Z0+.16), (X2, y, Z0+.16), (X2, y-e*.5, Z0+.16), (-X2, y-e*.5, Z0+.16), 1, 1, B, (0, 0, -1)); P.chapa((-X2, y-e*.5, Z0+.16), (X2, y-e*.5, Z0+.16), (X2, y-e*.5, ZB+.03), (-X2, y-e*.5, ZB+.03), 1, 1, B, (0, -e, 0))
    # ---- hueco de paso: jambas, puertas de dos hojas con ventana ovalada
    F = .22
    for s in (1, -1): P.chapa((s*hp, y, PISO), (s*hp, y-e*F, PISO), (s*hp, y-e*F, 3.20), (s*hp, y, 3.20), 1, 1, 'forro', (-s, 0, 0))
    P.chapa((-hp, y, 3.20), (hp, y, 3.20), (hp, y-e*F, 3.20), (-hp, y-e*F, 3.20), 1, 1, 'forro', (0, 0, -1)); q = f(-F, T-.03); P.box((-.50, q[0], 1.22), (.50, q[1], 1.25), 'hierro', 0)
    for s in (1, -1):
        q = f(-F, -F+.03); P.box((min(s*.008, s*hp), q[0], PISO), (max(s*.008, s*hp), q[1], 3.20), pu, 0); r = geo.roundpoly([(s*.265-.13, 1.72), (s*.265+.13, 1.72), (s*.265+.13, 2.92), (s*.265-.13, 2.92)], .125, (6, 3, 1)[P.lv]); m = len(r)
        for g, k, col in ((.022, .004, 'goma'), (0, .008, 'cristal')): c = [((a-s*.265)*(1+g/.13)+s*.265, y-e*(F-.03-k), 2.32+(b-2.32)*(1+g/.6)) for a, b in r]; o = sum((V(p) for p in c), V())/m; P.ab.add(P.npr); no = (V(c[1])-V(c[0])).cross(V(c[2])-V(c[0])); P.add(c, [list(range(m)) if no.dot(V(n)) > 0 else list(range(m))[::-1]], col)
        if d2: x = s*.075; P.tube([(x, y-e*(F-.03), 1.85), (x, y-e*(F-.09), 1.85), (x, y-e*(F-.09), 2.25), (x, y-e*(F-.03), 2.25)], .012, 6, 'inox', bend=.02)
    if d2: q = f(-F+.03, -F+.04); P.box((-.46, q[0], PISO), (.46, q[1], 1.62), 'negro', 0)
    for s in (1, -1): P.cyl((s*.665, y+e*(T-.145), PISO+.02), (s*.665, y+e*(T-.145), 3.30), .145, 16, 'goma', bev=.02 if d1 else 0)
    P.cyl((-.80, y+e*(T-.135), 3.33), (.80, y+e*(T-.135), 3.33), .1349, 16, 'goma', bev=.02 if d1 else 0); q = f(0, T-.16); P.box((-.82, q[0], 3.24), (.82, q[1], 3.42), 'goma', 0)
    for s in (1, -1):                                                          # pilotos altos dobles, pilotos bajos grandes, reflectante y toma
        x = s*1.07; nr = 4 if d1 else 2; r = geo.roundpoly([(x-.085, 2.68), (x+.085, 2.68), (x+.085, 3.0), (x-.085, 3.0)], .08, nr); P.loft([[(a, y-e*.01, b) for a, b in r], [(a, y+e*.018, b) for a, b in r]], 'negro')
        for z in (2.765, 2.915): P.lathe((x, y+e*.018, z), n, [(.055, 0), (.055, .008), (.045, .016), (0, .020)] if d2 else [(.055, 0), (0, .004)], 14, 'optica')
        q = f(-.005, .015); P.box((x-.17, q[0], 1.17), (x+.13, q[1], 1.50), 'negro', .02 if d1 else 0); P.lathe((x-.02, y+e*.015, 1.335), n, [(.125, 0), (.125, .02), (.105, .035)]+([(.095, .02), (.06, .045), (0, .055)] if d2 else [(0, .04)]), 18, 'rojo'); q = f(0, .015); P.box((x-.10, q[0], 1.545), (x+.05, q[1], 1.60), 'rojo', 0)
        if d2: q = f(0, .07); P.box((s*1.27-.03, q[0], 1.33), (s*1.27+.03, q[1], 1.39), 'inox', 0); P.tube([(s*.86, y, 1.30), (s*.86, y+e*.10, 1.28), (s*.85, y+e*.13, .95), (s*.80, y+e*.07, .70)], .022, 7, 'goma', bend=.08)
def interior(P):
    """departamentos de los 8000, con el pasillo; en el BR4x, la mitad es cafeteria"""
    if C.literas: literas(P); return
    if not C.bar: b8.C = C; b8.interior(P); return
    d1 = P.lv == 0; M = 'madera'; w = b8.ESTRECHA; P.chapa((-XI, -YC+.05, PISO), (XI, -YC+.05, PISO), (XI, YC-.05, PISO), (-XI, YC-.05, PISO), 4, 26, 'suelo', (0, 0, 1)); P.chapa((-XI, -w, TECHO), (XI, -w, TECHO), (XI, w, TECHO), (-XI, w, TECHO), 4, 26, 'forro', (0, 0, -1))
    for e in (1, -1): P.chapa((-XI, e*w, ZA-.03), (XI, e*w, ZA-.03), (XI, e*(YC-.05), ZA-.03), (-XI, e*(YC-.05), ZA-.03), 1, 1, 'forro', (0, 0, -1)); P.box((-XI, e*w-.02, PISO), (-.40, e*w+.02, TECHO), M, 0); P.box((.40, e*w-.02, PISO), (XI, e*w+.02, TECHO), M, 0); P.chapa((e*XI, -w, ZA-.02), (e*XI, w, ZA-.02), (e*(XI-.03), w, TECHO), (e*(XI-.03), -w, TECHO), 26, 1, 'forro', (-e, 0, 0))
    p = C.paso; Y0 = -5.5*p; XT = .56; a = C.asiento                              # departamentos hacia -Y, vistos desde +X al reves: r = s*y
    for i in range(5):
        y0 = Y0+i*p; P.box((-XI, y0-.02, PISO), (XT, y0+.02, TECHO), M, 0)
        if i == 4: break
        for c, d in ((y0+.02, y0+p/2-.36), (y0+p/2+.36, y0+p-.02)): P.box((XT-.03, c, PISO), (XT, d, TECHO), M, 0)
        for y, e in ((y0+.02, 1), (y0+p-.02, -1)):
            f = lambda q, r: sorted((y+e*q, y+e*r)); q, r = f(0, .60); P.box((-XI+.03, q, PISO+.28), (XT-.10, r, PISO+.45), a, .03 if d1 else 0); q, r = f(0, .14); P.box((-XI+.03, q, PISO+.45), (XT-.10, r, PISO+1.18), a, .03 if d1 else 0)
            for k in range(4) if d1 else (): x = -XI+.03+(XT-.13+XI)/4*(k+.5); q, r = f(.13, .15); P.box((x-.15, q, PISO+.93), (x+.15, r, PISO+1.15), 'cabezal', 0)
    yb = Y0+4*p;
    P.box((-XI+.14, yb+.3, PISO), (-.90, yb+4.6, 2.75), 'inox', .01 if d1 else 0); P.box((-.55, yb+.3, PISO), (-.12, yb+4.4, PISO+1.05), M, .02 if d1 else 0); P.box((-.60, yb+.2, PISO+1.05), (-.05, yb+4.5, PISO+1.09), 'aluminio', 0)
    for s in (1, -1): P.box((min(s*1.05, s*XI), yb+(.4 if s > 0 else 5.2), PISO+.98), (max(s*1.05, s*XI), w-1.0, PISO+1.02), M, 0)
    for k, y in enumerate(np.arange(yb+.8, w-1.4, 1.3 if d1 else 2.6)): P.cyl((.86, y, PISO), (.86, y, PISO+.72), .028, 8, 'inox'); P.cyl((.86, y, PISO+.72), (.86, y, PISO+.78), .16, 12, a)
def literas(P):
    """diez departamentos hechos para la noche: tres camas a cada lado, con su manta y su almohada, y la escalerilla"""
    d1 = P.lv == 0; M = 'madera'; w = b8.ESTRECHA; p = C.paso; L = C.n*p/2; XT = .56; P.chapa((-XI, -YC+.05, PISO), (XI, -YC+.05, PISO), (XI, YC-.05, PISO), (-XI, YC-.05, PISO), 4, 26, 'suelo', (0, 0, 1)); P.chapa((-XI, -w, TECHO), (XI, -w, TECHO), (XI, w, TECHO), (-XI, w, TECHO), 4, 26, 'forro', (0, 0, -1))
    for e in (1, -1): P.chapa((-XI, e*w, ZA-.03), (XI, e*w, ZA-.03), (XI, e*(YC-.05), ZA-.03), (-XI, e*(YC-.05), ZA-.03), 1, 1, 'forro', (0, 0, -1)); P.box((-XI, e*w-.02, PISO), (-.40, e*w+.02, TECHO), M, 0); P.box((.40, e*w-.02, PISO), (XI, e*w+.02, TECHO), M, 0); P.chapa((e*XI, -w, ZA-.02), (e*XI, w, ZA-.02), (e*(XI-.03), w, TECHO), (e*(XI-.03), -w, TECHO), 26, 1, 'forro', (-e, 0, 0)); P.box((-XI, e*L-.02, PISO), (XT, e*L+.02, TECHO), M, 0)
    for i in range(C.n):
        y0 = -L+i*p; m = y0+p/2; i and P.box((-XI, y0-.02, PISO), (XT, y0+.02, TECHO), M, 0); P.box((XT-.03, m-.36, 3.12), (XT, m+.36, TECHO), M, 0)
        for c, d in ((y0+.02, m-.36), (m+.36, y0+p-.02)): P.box((XT-.03, c, PISO), (XT, d, TECHO), M, 0)
        for y, e in ((y0+.02, 1), (y0+p-.02, -1)):
            f = lambda a, b: sorted((y+e*a, y+e*b))
            for h in (.42, 1.05, 1.68): a, b = f(0, .62); P.box((-XI+.03, a, PISO+h-.10), (XT-.08, b, PISO+h), C.asiento, 0); a, b = f(.08, .52); P.box((-XI+.06, a, PISO+h), (-XI+.38, b, PISO+h+.09), 'almohada', .02 if d1 else 0); a, b = f(.02, .64); d1 and P.box((-XI+.44, a, PISO+h), (XT-.10, b, PISO+h+.05), 'manta', 0)
        if d1: [P.tube([(.30, m+k, PISO+.02), (.30, m+k, PISO+1.95)], .012, 5, 'inox') for k in (-.15, .15)]; [P.tube([(.30, m-.15, PISO+.3*j), (.30, m+.15, PISO+.3*j)], .010, 5, 'inox') for j in range(1, 7)]
    if d1: P.tube([(XI-.05, -L, 2.12), (XI-.05, L, 2.12)], .012, 5, 'laton')
def cristales(P):
    if P.lv > 1: return
    for s in (1, -1):
        for r, a, k in C.ventanas():
            if k != 'w': y = s*r; P.chapa(*[(s*(W-.026), p, q) for p, q in ((y-a/2, V0), (y+a/2, V0), (y+a/2, V1), (y-a/2, V1))], 1, 1, 'cristal', (s, 0, 0))
def hoja(s, e):
    """hoja del costado s: e = -1, la del extremo 1. Sale y corre por fuera hacia el centro"""
    def f(P):
        if P.lv > 1: return
        c = e*PC; h = (PU[1]-PU[0])/2-.008; S = lambda y, z, o=0.: V((s*(W-.004+o), y, z)); X = (s, 0, 0); a, b = c-h, c+h; z0, z1 = Z0+.01, ZPA-.008; va, vb = c-PV/2, c+PV/2; col = '@lado' if C.librea == 'estrella' else 'blanco_p'
        for ya, yb, q0, q1 in ((a, va, z0, z1), (vb, b, z0, z1), (va, vb, z0, ZPV[0]), (va, vb, ZPV[1], z1)): P.chapa(S(ya, q0), S(yb, q0), S(yb, q1), S(ya, q1), 1, 1, col, X); P.chapa(S(ya, q0, -.045), S(yb, q0, -.045), S(yb, q1, -.045), S(ya, q1, -.045), 1, 1, 'forro', (-s, 0, 0))
        for y, o in ((a, -1), (b, 1)): P.chapa(S(y, z0), S(y, z1), S(y, z1, -.045), S(y, z0, -.045), 1, 1, 'goma', (0, o, 0)); P.box(S(y-.007, z0, -.002), S(y+.007, z1, .003), 'goma', 0)
        for z, o in ((z0, -1), (z1, 1)): P.chapa(S(a, z), S(b, z), S(b, z, -.045), S(a, z, -.045), 1, 1, 'goma', (0, 0, o))
        z, H = sum(ZPV)/2, ZPV[1]-ZPV[0]; aro(P, S, c, z, PV, H, .028, .09, 'goma', o1=.010); P.chapa(S(va, ZPV[0], -.02), S(vb, ZPV[0], -.02), S(vb, ZPV[1], -.02), S(va, ZPV[1], -.02), 1, 1, 'cristal', X); P.chapa(S(va, ZPV[0], -.026), S(vb, ZPV[0], -.026), S(vb, ZPV[1], -.026), S(va, ZPV[1], -.026), 1, 1, 'cristal', (-s, 0, 0))
        k = c+e*(h-.13); P.box(S(k-.04, 1.33, -.02), S(k+.04, 1.62, .010), 'negro', .004 if P.lv == 0 else 0); P.box(S(k-.018, 1.36, .008), S(k+.018, 1.59, .026), 'inox', .004 if P.lv == 0 else 0)
    return f
HOJAS = {f'Puertas_{"izq" if s > 0 else "der"}_{1 if e < 0 else 2}': (s, e) for s in (1, -1) for e in (-1, 1)}
def pistas(O):
    """las cuatro hojas: primero salen y luego corren hacia el centro"""
    sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
    for n, (s, e) in HOJAS.items(): pl.mover(O[n], n[:-2]+'_abrir', [(t, (s*.075*sm((t-1)/14), -e*CORRE*sm((t-10)/51), 0)) for t in range(1, 62, 3)])
def detalles(P):
    """bajos: armarios de la climatizacion y de las baterias, depositos, freno, topes y enganche"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .015 if d1 else 0; YT = YC-.45
    for s in (1, -1):
        P.box((s*.30, -YT, .90), (s*.42, YT, ZB+.02), B, 0)
        for y0, y1, z, k, c in ((-6.6, -4.9, .42, 2, 'cofre'), (-4.7, -2.2, .36, 3, 'cofre'), (-1.2, .3, .50, 2, B), (.7, 2.9, .36, 3, 'cofre'), (3.4, 4.5, .46, 1, B), (5.1, 6.5, .40, 2, 'cofre')):
            a, b = sorted((s*y0, s*y1)); P.box((s*.60, a, z), (s*(W-.10), b, ZB), c, bv)
            if d2:
                for i in range(k): p = a+(b-a)*(i+.5)/k; P.box((s*(W-.105), p-(b-a)/k*.45, z+.05), (s*(W-.088), p+(b-a)/k*.45, ZB-.06), c, .004 if d1 else 0); P.box((s*(W-.09), p-.05, z+.22), (s*(W-.075), p+.05, z+.25), 'hierro', 0)
                if k == 3 and d1: [P.box((s*(W-.09), a+.12+j*.07, z+.12), (s*(W-.080), a+.15+j*.07, ZB-.14), 'negro', 0) for j in range(9)]          # rejilla del condensador
        P.cyl((s*.25, s*6.8, .62), (s*.25, s*8.0, .62), .16, 14, B, bev=.03 if d1 else 0)
        if d2: P.tube([(s*.52, -YT, .98), (s*.52, YT, .98)], .018, 6, 'negro')
    for y in (-YT+.1, -PIVOTES/2, -2.8, 2.8, PIVOTES/2, YT-.1): P.box((-W+.06, y-.10, .93), (W-.06, y+.10, ZB+.02), B, 0)
    for y in (-PIVOTES/2, PIVOTES/2): P.box((-.25, y-.3, .84), (.25, y+.3, ZB), B, 0)
    for M in (pl.Matrix(), pl.ROT):
        P.M = M; P.box((-1.28, -YT-.02, .88), (1.28, -YT+.08, 1.23), B, bv); topes(P, -YT-.02); pl.enganche(P, -YT-.02, 1.04, col=B)
        for x in (.72, .86, -.72) if d2 else (): P.box((x-.02, -YC-.06, .88), (x+.02, -YC+.02, .96), 'rojo' if x > .8 else 'hierro', 0)
    P.M = pl.Matrix()
def topes(P, yt):
    """topes de plato ancho, con la esquina de arriba y de fuera cortada; yt: cara de la traviesa"""
    for s in (1, -1):
        x = s*.99; P.box((x-.19, yt-.022, .90), (x+.19, yt+.004, 1.21), B, .006 if P.lv == 0 else 0); P.lathe((x, yt-.02, 1.06), (0, -1, 0), [(.155, 0), (.155, .02), (.125, .05), (.125, .33), (.115, .345)] if P.lv < 2 else [(.14, 0), (.125, .34)], 20, B); P.cyl((x, yt-.32, 1.06), (x, -TOPES/2+.04, 1.06), .10, 18, 'grasa'); q = geo.roundpoly([(x-s*.33, .87), (x+s*.33, .87), (x+s*.33, 1.16), (x+s*.20, 1.24), (x-s*.33, 1.24)][::s], .04 if P.lv < 2 else 0, (4, 2, 1)[P.lv]); P.loft([[(a, -TOPES/2+d, b) for a, b in q] for d in (.045, 0)], 'tope')
def bogie(P):
    """Gran Confort: bastidor soldado en H, suspension primaria con muelles junto a cada caja, secundaria de muelles altos, amortiguador de lazo a la vista y frenos de disco. El extremo exterior mira a -Y"""
    d1, d2 = P.lv == 0, P.lv < 2; h = EMPATE/2; bv = .012 if d1 else 0; A = 'bastidor10'
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-h-.55, .72), (-h-.55, .86), (-.75, .86), (-.50, .66), (.50, .66), (.75, .86), (h+.55, .86), (h+.55, .72), (.80, .68), (.55, .48), (-.55, .48), (-.80, .68)], 'x', s*.98, s*1.14, A, bv)
        for y in (-.17, .17):                                                  # secundaria: dos muelles altos por lado
            q = lambda z: V((s*1.06, y*1.2, z))
            if d1: P.coil(q(.66), q(.99), .125, .024, 3.6, 'muelle', seg=11, n=6); P.cyl(q(.66), q(.99), .07, 9, 'negro')
            else: P.cyl(q(.66), q(.99), .14, 11, 'muelle')
        if d2:                                                                 # amortiguador de lazo con su cartela, el vertical y la barra
            P.cyl((s*1.31, .15, .74), (s*1.31, .72, .74), .055, 12, 'inox'); P.cyl((s*1.31, .72, .74), (s*1.31, 1.02, .74), .034, 8, 'acero'); P.box((s*1.10, .02, .62), (s*1.36, .18, .86), A, bv); P.prism([(1.00, 1.02), (1.42, 1.02), (1.34, .66), (1.04, .66)], 'x', s*1.24, s*1.36, 'cofre', bv)
            P.cyl((s*1.24, -.42, .48), (s*1.24, -.42, .76), .042, 10, 'negro'); P.cyl((s*1.24, -.42, .76), (s*1.24, -.42, 1.0), .025, 8, 'acero'); P.box((s*1.12, -.48, .44), (s*1.29, -.36, .50), A, 0); P.viga((s*1.22, -.05, .52), (s*1.22, -.05, .95), .05, .03, X, A, 0)
        for e in (1, -1):
            y = e*h; P.prism([(y-e*.52, .58), (y-e*.46, .66), (y-e*.16, .64), (y+e*.17, .62), (y+e*.17, .30), (y-e*.17, .30), (y-e*.40, .44)], 'x', s*1.0, s*1.16, A, bv)          # brazo de la caja de grasa
            P.lathe((s*1.16, y, RR), X, [(.145, 0), (.145, .05), (.115, .075), (.06, .08), (0, .085)], 18, 'cofre')
            if d1: [P.bolt((s*1.238, y+.095*cos(a*pi/3), RR+.095*sin(a*pi/3)), X, .012, 'acero') for a in range(6)]; P.tube([(s*1.24, y, RR), (s*1.27, y-e*.10, RR+.12), (s*1.18, y-e*.30, .80)], .010, 5, 'negro', bend=.05)
            yy = y+e*.30
            P.box((s*1.0, yy-.12, RR-.10), (s*1.17, yy+.12, RR-.05), A, bv); P.box((s*1.02, min(y, yy), RR-.10), (s*1.14, max(y, yy), RR-.02), A, 0)
            for k, c in ((e*.30, yy),):
                if d1: P.coil((s*1.085, c, RR-.05), (s*1.085, c, .73), .088, .018, 4.0, 'muelle', seg=10, n=5); P.cyl((s*1.085, c, RR-.05), (s*1.085, c, .73), .05, 8, 'negro')
                else: P.cyl((s*1.085, c, RR-.05), (s*1.085, c, .73), .09, 10, 'muelle')
            if d2: P.cyl((s*1.20, y+e*.50, RR-.02), (s*1.20, y+e*.50, .66), .034, 9, 'negro'); P.cyl((s*1.20, y+e*.50, .66), (s*1.20, y+e*.50, .82), .020, 7, 'acero')
    P.box((-1.10, -.26, .50), (1.10, .26, .80), A, bv); P.cyl((0, 0, .78), (0, 0, .92), .20, 16, B)
    for e in (1, -1):
        P.box((-1.02, e*(h+.50)-.05, .74), (1.02, e*(h+.50)+.05, .85), A, bv)
        if d2: [(P.lathe((x, e*h, RR), (1, 0, 0), [(.30, -.045), (.30, -.02), (.10, -.02), (.10, .02), (.30, .02), (.30, .045)], 24 if d1 else 14, 'acero'), P.box((x-.09, min(e*(h-.38), e*(h-.24)), RR-.10), (x+.09, max(e*(h-.38), e*(h-.24)), RR+.12), 'cofre', 0)) for x in (-.36, .36)]
def partes(k):
    """prepara el coche k y devuelve sus piezas"""
    global C, tex; C = tx.COCHES[k]; tex = C.tex; b8.C, b8.tex = C, tex; pl.bogie, pl.EMPATE = bogie, EMPATE; return {'Caja': caja, 'Detalles': detalles, 'Cristales': cristales, **{n: hoja(*q) for n, q in HOJAS.items()}}
if __name__ == '__main__':
    for k in sys.argv[1:] or tx.COCHES: p = partes(k); pl.generar(C.nombre, k, SAL, tex, PIVOTES, p, None, pistas=pistas)
