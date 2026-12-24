"""Coches Talgo Pendular (serie 4) con la decoracion azul y crema: extremo de segunda E, segunda T, primera P, cafeteria C y extremo generador G, cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (el testero en los extremos; la puerta en los demas), Z = 0 en la cabeza del carril. Izquierda del tren = +X.
Las distancias d se toman desde la chapa del testero (extremos) o desde el plano de enganche delantero (los demas): Y = d - E1. Tren articulado con rodales de un solo eje, como el Alvia 130, del que salen el rodal, el eje y los fuelles."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # se carga antes que el 130 para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('m130', os.path.join(AQUI, '../../../unidades/renfe_130/fuente/modelo.py')); sys.modules.setdefault('morro', type(sys)('morro')); mo = sys.modules['morro']; mo.PANOS = mo.LIN = {}; mo.linea = mo.arista = None
m130 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(m130); r440 = m130.r440; assert m130.tex is tex
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista, malla, canto, fuelle, alto_r, rodal, eje = (getattr(m130, k) for k in 'P3 Casco lamina marco objeto oclusion rr MAT panel pista malla canto fuelle alto_r rodal eje'.split())
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix(); BAJ, WR, FU, RT, ALTO_R = m130.BAJ, m130.WR, m130.FU, m130.RT, m130.ALTO_R; MZ0, MZ1 = tex.MEDIA
# ---- longitudes publicadas: 13,140 los intermedios y 12,140 los extremos, sin contar los topes
LE, LI, TP, DX, ZE = 12.14, 13.14, .35, 2.80, 1.00                      # TP: lo que sobresalen los topes; DX: eje del rodal del extremo; ZE: altura del enganche
EXT = ('E', 'G'); LARGO = {t: LE if t in EXT else LI for t in 'ETPCG'}; E1 = {t: (DX+LE)/2 if t in EXT else LI/2 for t in LARGO}; E2 = {t: LARGO[t]-E1[t] for t in LARGO}; ENG = {t: (E1[t]+(TP if t in EXT else 0), E2[t]) for t in LARGO}
PIV = {t: (DX-E1[t] if t in EXT else -E1[t], E2[t]) for t in LARGO}; BOG = {'E': (1, 2), 'T': (2,), 'P': (2,), 'C': (2,), 'G': (1,)}          # rodales que trae cada modelo; el G cierra el tren girado
ZS, ZC, ZU, ZD, HOJA = .76, 3.10, .62, 2.76, .375                       # suelo, cielo raso, bajo y alto de la puerta y media hoja
PU = {'E': 10.17, 'T': 1.0, 'P': 1.0, 'C': 1.0, 'G': 10.75}
VZ = (1.35, 2.33); fila = lambda d0, n, w=1.50, p=1.89: [(d0+p*i, d0+p*i+w, *VZ) for i in range(n)]; WC = [(11.42, 11.62, 1.88, 2.34)]
VEN = {'E': (fila(3.95, 3)+WC,)*2, 'T': (fila(2.65, 5),)*2, 'P': (fila(2.65, 5),)*2, 'C': (fila(2.65, 5), fila(2.65, 1, .70)+fila(8.32, 2)), 'G': ([(.42, .86, 2.05, 2.72)], [(.42, .86, 2.05, 2.72)])}          # ventanas a la izquierda (+X) y a la derecha
CORTE = {'E': (5.64,)*2, 'T': (6.235,)*2, 'P': (6.235,)*2, 'C': (6.235,)*2, 'G': (6.07,)*2}          # donde se refleja la textura: un tramo sin huecos
REJ = {'E': [(.98, 1.42, 1.37, 2.24), (1.48, 1.92, 1.37, 2.24)], 'G': [(1.15, 1.50, 1.95, 2.80)]+[(3.45+.62*i, 3.80+.62*i, 1.95, 2.72) for i in range(4)], 'C': [(4.75, 5.95, 1.45, 2.25)]}
CREMA = {'E': [(.10, .86, 'r', ''), (2.00, 3.72, '', 't'), (9.44, 12.0, 'r', '')], 'T': [(.14, 2.45, '', 't'), (11.95, 12.9, 'r', '')], 'P': [(.14, 2.45, '', 't'), (11.95, 12.9, 'r', '')], 'C': [(.14, 2.45, '', 't'), (11.95, 12.9, 'r', '')], 'G': [(.10, 3.10, 'r', 't'), (8.60, 12.0, 'r', '')]}          # franja media: desde, hasta y remate de cada punta
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.001 if P.lv == 0 else 0), der, up, n)
xb = lambda z: float(np.interp(z, [q[1] for q in BAJ], [q[0] for q in BAJ])); INS = .075; DI = .12          # la chapa se mete INS en los ultimos DI metros del testero
def franja(P, S, s, a, b, ca, cb, o=.0016):
    """tramo de la franja crema media, con sus puntas redondas; a < b, y ca, cb dicen que emblema lleva cada una"""
    X = (s, 0, 0); w = tex.ancho('cabo_r'); d2 = P.lv < 2
    for d, c, e in ((a, ca, 1), (b, cb, -1)):
        if c and d2:                                                    # el remate esta dibujado abierto hacia la derecha de quien mira
            der = V((0, e, 0)); q = [S(d, MZ0, o), S(d+e*w, MZ0, o), S(d+e*w, MZ1, o), S(d, MZ1, o)]; lamina(P, q, '#uv', X, [tex.uv_rect(tex.RECT['cabo_'+c], *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))])
    a += w-.004 if ca and d2 else 0; b -= w-.004 if cb and d2 else 0; lamina(P, [S(a, MZ0, o), S(b, MZ0, o), S(b, MZ1, o), S(a, MZ1, o)], 'crema', X)

# ================= CAJA =================
def caja(C, G, P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Lg = LARGO[t]; Y = lambda d: d-E1[t]; K = alto_r(lv); ext = t in EXT; nr = (5, 2, 1)[lv]; pu = PU[t]; a0, b0 = pu-HOJA, pu+HOJA
    hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .10 if q[1]-q[0] > .5 else .06, nr); hp = [(a0, .95), (a0, ZD), (b0, ZD), (b0, .95)]; ini = DI if ext else FU; N0, N1 = DI if ext else .60, Lg-.20; W0, W1 = DX-.55, DX+.55; oe = .0016 if d2 else .006
    for s in (1, -1):
        i = 0 if s > 0 else 1; S = lambda d, z, o=0.: V((s*(xb(z)+o), Y(d), z)); X = (s, 0, 0); der = (0, s, 0); up = (0, 0, 1); W_ = VEN[t][i]; co = CORTE[t][i]; UC = lambda d, z: tex.uv_coche(d-co, z)
        for a, b in ((ini, co), (co, Lg-FU)):
            H = [hv(q) for q in W_ if a < q[0] < b] if d2 else []; C.panel([(a, .95)]+(hp if d2 and a < pu < b else [])+[(b, .95), (b, 2.85), (a, 2.85)], H, S, X, UC)
            for (x0, z0), (x1, z1) in zip(BAJ, BAJ[1:]) if d2 else ((BAJ[0], BAJ[2]), (BAJ[2], BAJ[3])):          # bajo curvado, partido por la puerta y los rodales
                c0, c1 = (a, b) if z1 > .9 else (max(a, N0), min(b, N1)); T = [(c0, c1)]
                for u, w in ([(a0, b0)] if d2 else [])+([(W0, W1)] if ext and z1 < .9 else []): T = [q for g0, g1 in T for q in ((g0, min(g1, u)), (max(g0, w), g1)) if q[1]-q[0] > .01]
                for u, w in T: n0, n1 = [V((s, 0, -.27*k)) for k in ((.95-z0)/.4, (.95-z1)/.4)]; C.cara([S(u, z0), S(w, z0), S(w, z1), S(u, z1)], [n0, n0, n1, n1], [UC(u, z0), UC(w, z0), UC(w, z1), UC(u, z1)])
            m = [q for q in K if q[1] < 2.975]; j = len(m)-1; malla(C, [[(s*x, Y(d), z) for x, z, _ in m] for d in (a, b)], lambda i, j, p: UC(p[1]+E1[t], p[2])); malla(C, [[(s*x, Y(d), z) for x, z, _ in K[j:]] for d in (a, b)], lambda i, k, p: tex.uv_techo(p[1]+E1[t]-co, K[j+k][2]))
        if d2:                                                          # cantos de los recortes de los rodales
            L = [(N1, .55), (N1, .86), (Lg-FU, .86)]; canto(P, [S(*q) for q in L[:2]], s*.10, 'negro', (0, 1, 0)); canto(P, [S(*q) for q in L[1:]], s*.10, 'negro', (0, 0, -1)); a, b = (W0, W1) if ext else (FU, .60)
            canto(P, [S(b, .55), S(b, .86)], s*.10, 'negro', (0, -1, 0)); canto(P, [S(a, .86), S(b, .86)], s*.10, 'negro', (0, 0, -1))
            if ext: canto(P, [S(a, .55), S(a, .86)], s*.10, 'negro', (0, 1, 0))
        # ---- ventanas con marco de aluminio oscuro y, en las grandes, el travesano de la hoja que se abate
        for q in W_:
            if d2:
                g = hv(q); marco(P, g, S, -.004, .030, -.03, .006, 'visor'); marco(P, g, S, -.014, -.002, -.03, .003, 'goma'); lamina(G, [S(d, z, -.004) for d, z in g], '$cristal', X)
                if q[1]-q[0] > 1 and d1: P.box(S(q[0]+.01, 2.052, -.02), S(q[1]-.01, 2.066, .001), 'visor', 0)
            else: lamina(P, [S(d, z, .007) for d, z in hv(q)], 'vidrio', X)
        if d2:                                                          # cortinas recogidas a los lados
            for q in W_:
                if q[1]-q[0] < 1 or not d1 or t == 'C': continue
                for a, b in ((q[0]-.03, q[0]+.10), (q[1]-.10, q[1]+.03)): P.box((s*1.40, Y(a), 1.38), (s*1.425, Y(b), 2.45), 'cortina', .01)
        # ---- franja crema media, cortada por la puerta (la hoja lleva su trozo)
        for a, b, ca, cb in CREMA[t]:
            if a < pu < b: franja(P, S, s, a, a0-.012, ca, '', oe); franja(P, S, s, b0+.012, b, '', cb, oe)
            else: franja(P, S, s, a, b, ca, cb, oe)
        # ---- puerta: jambas, peldano, pasamanos y dintel
        if d2:
            for d, o in ((a0, 1), (b0, -1)): canto(P, [S(d, z) for z in (ZU-.07, .70, .86, .95, ZD)], s*.12, 'forro', (0, o, 0))
            canto(P, [S(a0, ZD), S(b0, ZD)], s*.12, 'forro', (0, 0, -1)); P.box(S(a0, .54, -.14), S(b0, ZU-.008, -.012), 'acero', 0); P.box((s*1.10, Y(a0), .60), (s*1.36, Y(b0), ZS), 'suelo', 0); P.box(S(a0-.08, ZD+.05, -.01), S(b0+.08, ZD+.065, .016), 'alu', 0)
            for d in (a0-.075, b0+.075): P.tube([S(d, 1.05, -.005), S(d, 1.05, .045), S(d, 2.30, .045), S(d, 2.30, -.005)], .013, 7 if d1 else 5, 'crema', bend=.03)
            P.box(S(a0+.02, .40, -.16), S(b0-.02, .43, .01), 'hierro', 0); [P.box(S(d-.012, .40, -.10), S(d+.012, .56, -.07), 'hierro', 0) for d in (a0+.06, b0-.06)]          # estribo
            k = pu+(.56 if t != 'E' else -.56); rotulo(P, 'mando', S(k, 1.42, .002), der, up, X)
        else:
            for d in (a0, b0): lamina(P, [S(d-.008, .96, .008), S(d+.008, .96, .008), S(d+.008, ZD, .008), S(d-.008, ZD, .008)], 'negro', X)
            lamina(P, [S(d, z, .009) for d, z in rr((pu-.19, 1.80), (pu+.19, 2.34), 0, 1)], 'vidrio', X)
        # ---- rejillas con lamas y su tapa
        for a, b, z0, z1 in REJ.get(t, []):
            if t == 'C' and s > 0: continue
            q = rr((a, z0), (b, z1), .03, nr)
            if d2:
                lamina(P, [S(d, z, .002) for d, z in q], 'negro', X); marco(P, q, S, -.004, .022, -.004, .010, 'azul'); n = int((z1-z0)/(.045 if d1 else .10))
                for k in range(n): z = z0+(k+.5)*(z1-z0)/n; h = (z1-z0)/n*.42; lamina(P, [S(a+.006, z-h, .010), S(b-.006, z-h, .010), S(b-.006, z+h, .003), S(a+.006, z+h, .003)], 'faldon', (s, 0, .4))
            else: lamina(P, [S(d, z, .005) for d, z in q], 'negro', X)
        if d2 and t in EXT:                                             # registro alto con sus ranuras, en la banda crema
            for a, b in ((.80, 2.02),) if t == 'E' else ((2.10, 3.22), (6.90, 8.10)):
                for d in (a, b): P.box(S(d-.004, .97, -.01), S(d+.004, 2.86, .0022), 'negro', 0)
                P.box(S(a, 2.335, -.01), S(b, 2.343, .0022), 'negro', 0)
                for m in range(2 if t == 'E' else 0):
                    c = a+(b-a)*(.28+.44*m)
                    for k in range(4): P.box(S(c-.17, 2.50+.045*k, -.01), S(c+.17, 2.518+.045*k, .0025), 'negro', 0)
            if t == 'G':                                                # porton de equipajes, tapas de gasoleo
                q = rr((9.05, 1.0), (10.05, 2.74), .05, nr); marco(P, q, S, -.004, .004, -.01, .0025, 'negro'); P.tube([S(9.55, 1.42, 0), S(9.55, 1.42, .035), S(9.75, 1.42, .035), S(9.75, 1.42, 0)], .010, 6, 'inox', bend=.01); P.lathe(S(6.05, 1.12, 0), X, [(.085, 0), (.085, .014), (.06, .02), (0, .02)], 16, 'rojo')
        # ---- rotulos
        kt = {'E': 11.02, 'T': 1.88, 'P': 1.88, 'C': 1.88, 'G': 11.62}[t]; rotulo(P, 'talgo', S(kt, 2.06, oe), der, up, X); kr = {'E': 2.45, 'G': 6.05}.get(t, 12.35)
        if t == 'G': kr = 6.05
        rotulo(P, 'renfe', S(kr, 2.17, oe), der, up, X); rotulo(P, 'm_'+t, S(kr, 1.98, oe), der, up, X); rotulo(P, 'bar', S(5.35 if s < 0 else 4.34, 2.05, oe) if s < 0 else S(12.35, 1.40, oe), der, up, X) if t == 'C' and s > 0 else None
        if t not in 'CG': rotulo(P, 'n1' if t == 'P' else 'n2', S(kt, 1.40, oe), der, up, X)
        cu = (s*.137, 0, 1); rotulo(P, 'simbolo', S({'E': 6.6, 'G': 6.07}.get(t, 6.235), .750, .004 if d2 else .012), der, cu, X)
        if d2:
            rotulo(P, 'tara', S(Lg-.72 if t not in EXT else 4.35, .845, .004), der, cu, X); rotulo(P, 'gato', S(Lg-1.35, .74, .004), der, cu, X); rotulo(P, 'gato', S(3.9 if ext else 1.75, .74, .004), der, cu, X)
        # ---- bajos oscuros
        for a, b, e, f in (((N0, N1, .12, .12),) if not ext else ((.10, W0, .16, .12), (W1, N1, .12, .12))): lamina(P, [S(a, .55), S(b, .55), (s*1.26, Y(b-f), .30), (s*1.26, Y(a+e), .30)], 'faldon', (s, 0, -.6))
    # ---- fondo y mamparas de los pasos de rueda
    for a, b in (((N0, N1),) if not ext else ((.10, W0), (W1, N1))):
        lamina(P, [(-1.26, Y(a+.12), .30), (1.26, Y(a+.12), .30), (1.26, Y(b-.12), .30), (-1.26, Y(b-.12), .30)], 'faldon', (0, 0, -1))
        for d, e, o in ((a, a+.12, -1), (b, b-.12, 1)): lamina(P, [(-1.39, Y(d), .56), (1.39, Y(d), .56), (1.26, Y(e), .30), (-1.26, Y(e), .30)], 'negro', (0, o, -.3)); lamina(P, [(-1.39, Y(d), .56), (1.39, Y(d), .56), (1.39, Y(d), .92), (-1.39, Y(d), .92)], 'negro', (0, o, 0)) if d > .2 else None
    for a, b in ((FU, .60), (Lg-.20, Lg-FU)) if not ext else ((W0, W1), (Lg-.20, Lg-FU)): lamina(P, [(-1.42, Y(a), .92), (1.42, Y(a), .92), (1.42, Y(b), .92), (-1.42, Y(b), .92)], 'negro', (0, 0, -1)); [lamina(P, [(s*.42, Y(a), .36), (s*.42, Y(b), .36), (s*.42, Y(b), .92), (s*.42, Y(a), .92)], 'negro', (s, 0, 0)) for s in (1, -1)]
    # ---- testeros interiores y fuelles
    pf = [(1.462, .86), (WR, .95)]+[(x, z) for x, z, _ in K]; todo = lambda q: q+[(-a, z) for a, z in q[-2::-1]]; mf = [(1.12, .95), (1.12, 2.75), (1.04, 3.0), (.8, 3.12), (0, 3.16)]
    for e, d in ((-1, FU), (1, Lg-FU)):
        if e < 0 and ext: continue
        C.panel(todo(pf), [], lambda a, z: (a, Y(d), z), (0, e, 0), lambda a, z: tex.sw('visor')); fuelle(P, Y(d), Y(d+e*FU), mf, e)
        if d2:
            for s in (1, -1): P.box((s*1.40, min(Y(d), Y(d+e*.05)), 1.05), (s*1.455, max(Y(d), Y(d+e*.05)), 2.95), 'goma', .01)
    if d2: techo(P, t)
    elif t == 'G': [P.box((-.62, Y(d-.5), 3.33), (.62, Y(d+.5), 3.42), 'uso', 0) for d in (1.65, 4.48, 7.55)]
    if ext: testero(C, G, P, t)
def techo(P, t):
    """respiraderos, canalon y, en el generador, los ventiladores y los escapes"""
    d1 = P.lv == 0; Y = lambda d: d-E1[t]; Lg = LARGO[t]; a, b = (.5 if t in EXT else .35), Lg-.35; zr = lambda x: float(np.interp(abs(x), (0, .5, 1.0), (ALTO_R, 3.355, 3.31)))
    for s in (1, -1): P.tube([(s*1.462, Y(a), 2.962), (s*1.462, Y(b), 2.962)], .011, 5, 'azul')          # canalon
    if t == 'G':
        for d in (1.65, 4.48, 7.55):                                    # radiadores con sus ventiladores
            P.box((-.70, Y(d-.72), 3.30), (.70, Y(d+.72), 3.40), 'uso', .015 if d1 else 0)
            for y in (d-.34, d+.34): P.lathe((0, Y(y), 3.40), (0, 0, 1), [(.30, 0), (.30, .035), (.275, .035), (.27, .004), (0, .004)], 24 if d1 else 14, 'negro'); [P.viga((-.275*cos(k), Y(y)-.275*sin(k), 3.425), (.275*cos(k), Y(y)+.275*sin(k), 3.425), .012, .008, (0, 0, 1), 'uso', 0) for k in (np.arange(6)*pi/6 if d1 else (0, pi/2))]
        for d in (3.05, 6.05):
            for x in (-.30, .30): P.cyl((x, Y(d), 3.33), (x, Y(d), 3.47), .055, 14, 'oxido'); P.box((x-.09, Y(d)-.09, 3.33), (x+.09, Y(d)+.09, 3.375), 'hierro', 0)
        return
    for d in (np.arange(1.9, Lg-1.0, 1.89) if d1 else ()):              # extractores bajos
        for x in (-.55, .55): z = zr(x); P.loft([[(x+u*.15*k, Y(d)+v*.10*k, z+h) for u, v in ((-1, -.5), (-.6, -1), (.6, -1), (1, -.5), (1, .5), (.6, 1), (-.6, 1), (-1, .5))] for k, h in ((1, -.02), (1, .012), (.8, .026), (.5, .030))], 'techo')
    d = {'E': 1.45, 'C': 5.35}.get(t, 12.1); P.box((-.55, Y(d-.42), 3.32), (.55, Y(d+.42), 3.395), 'uso', .015 if d1 else 0)          # toma del aire acondicionado
    for k in range(5 if d1 else 0): P.box((-.50, Y(d-.34+k*.17)-.02, 3.395), (.50, Y(d-.34+k*.17)+.02, 3.402), 'negro', 0)
def testero(C, G, P, t):
    """testero plano con la puerta de paso entre dos ventanas, topes, gancho y mangueras"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda d: d-E1[t]; K = alto_r(lv); sec = [(1.40, .55), (1.44, .70), (1.462, .86), (WR, .95), (WR, 2.85)]+[(x, z) for x, z, _ in K[1:]]; f = lambda x, z: (x*(1-INS/WR), z if z < 1 else z-(z-.95)/(ALTO_R-.95)*INS); X = (0, -1, 0)
    pr = ((0, 0), (.4, .10), (.72, .38), (.93, .72), (1, 1)) if d1 else ((0, 0), (.6, .3), (1, 1)) if d2 else ((0, 0), (1, 1)); pr = [(k, 1-a) for a, k in pr]; g = []          # (distancia relativa, parte ya metida): esquina redondeada
    for k, a in [(1-u, 1-v) for u, v in ((q[0], q[1]) for q in pr)]: g.append([(x+(f(x, z)[0]-x)*k, DI*(a), z+(f(x, z)[1]-z)*k) for x, z in sec])
    j = next(i for i, q in enumerate(sec) if q[1] > 2.96)
    for s in (1, -1):
        Q = np.array([[(s*x, Y(d), z) for x, d, z in q] for q in g]); malla(C, Q[:, :j+1], lambda i, k, p: tex.uv_coche(6.0+p[1]+E1[t], p[2] if not 1.23 < p[2] < 2.36 else 1.9)); malla(C, Q[:, j:], lambda i, k, p: tex.uv_techo(6.4, K[min(j+k-4, len(K)-1)][2]))
    ex = [f(*q) for q in sec]; ex = ex+[(-x, z) for x, z in ex[-2::-1]]; M = lambda x, z, o=0.: V((x, Y(0)-o, z)); nr = (6, 3, 1)[lv]; 
    ven = lambda s: rr((min(s*.47, s*1.29), 2.20), (max(s*.47, s*1.29), 2.92), .09, nr); pt = rr((-.385, 1.28), (.385, 3.17), .05, nr); bo = [(-.42, .74), (.42, .74), (.42, 1.16), (-.42, 1.16)]
    C.panel(ex, ([ven(1), ven(-1), pt, bo]) if d2 else [], M, X, lambda x, z: tex.uv_frente(x, z))          # visto desde fuera, +X queda a la derecha
    for s in (1, -1):
        q = ven(s)
        if d2: marco(P, q, M, -.004, .032, -.02, .010, 'visor'); lamina(G, [M(*p, -.006) for p in q], '$cristal', X)
        else: lamina(P, [M(*p, .006) for p in q], 'vidrio', X)
        # ---- pilotos: arriba, en su caja, y abajo, junto a la franja
        q = sorted((s*.80, s*1.14)); P.box(M(q[0], 2.965, -.01), M(q[1], 3.125, .018), 'visor', .02 if d1 else 0); P.lathe(M(s*.92, 3.045, .018), X, [(.062, -.01), (.062, .010), (.05, .018), (0, .022)] if d2 else [(.062, .004), (0, .004)], 16, 'optroja')
        if d2: P.lathe(M(s*1.06, 3.045, .018), X, [(.045, -.01), (.045, .006), (.035, .010), (0, .012)], 14, 'optica'); q = sorted((s*1.20, s*1.34)); P.box(M(q[0], 1.27, -.01), M(q[1], 1.42, .020), 'optroja', .008 if d1 else 0)
        # ---- topes de plato rectangular
        x = s*.98; P.box(M(x-.21, .85, -.02), M(x+.21, 1.25, .03), 'faldon', .02 if d1 else 0); P.cyl(M(x, 1.05, .02), M(x, 1.05, .20), .125, 18, 'cofre'); P.cyl(M(x, 1.05, .19), M(x, 1.05, TP-.05), .095, 16, 'acero')
        pl = rr((x-.38, .865), (x+.38, 1.235), .05, nr); n = len(pl); A = [M(*p, TP-.055) for p in pl]; B = [M(*p, TP-.012) for p in pl]; c = M(x, 1.05, TP); D = [c+(b+V((0, -.012, 0))-c)*.9 for b in B]; [setattr(v, 'y', Y(0)-TP) for v in D]; P.loft([A, B, D], 'negro')
        if d2:                                                          # mangueras de freno y de calefaccion, y pasamanos de la esquina
            for x0, col in ((.52, 'rojo'), (.64, 'negro')): x = s*x0; P.cyl(M(x, .80, -.02), M(x, .80, .09), .024, 8, 'hierro'); P.box(M(x-.028, .77, .06), M(x+.028, .85, .11), col, 0); P.tube([M(x, .80, .09), M(x, .74, .17), M(x*1.04, .50, .19), M(x*1.02, .42, .12), M(x, .52, .05)], .021, 7, 'goma', bend=.06, seg=4)
            P.tube([M(s*1.375, 1.45, -.01), M(s*1.375, 1.45, .05), M(s*1.375, 2.05, .05), M(s*1.375, 2.05, -.01)], .012, 6, 'inox', bend=.03)
    if not d2: lamina(P, [M(*p, .008) for p in pt], 'visor', X); lamina(P, [M(*p, .006) for p in bo], 'negro', X)
    else:
        canto_ = lambda q, h, col: [lamina(P, [M(*a), M(*b), M(*b, -h), M(*a, -h)], col, (c := V((sum(p[0] for p in q)/len(q), 0, sum(p[1] for p in q)/len(q))))-V(((a[0]+b[0])/2, 0, (a[1]+b[1])/2))) for a, b in zip(q, q[1:]+q[:1])]
        canto_(pt, .14, 'visor'); marco(P, pt, M, -.004, .045, -.01, .035, 'visor'); vp = rr((-.15, 2.05), (.15, 2.92), .06, nr); panel(P, pt, [vp], lambda x, z: M(x, z, -.11), 'azul', X); marco(P, vp, lambda x, z, o: M(x, z, o-.11), -.004, .022, -.01, .008, 'goma'); lamina(G, [M(*p, -.115) for p in vp], '$cristal', X)
        P.box(M(.24, 1.98, -.11), M(.29, 2.10, -.085), 'inox', 0); P.box(M(-.385, 1.20, -.10), M(.385, 1.27, .16), 'hierro', .01 if d1 else 0)          # manilla y pisadera
        for z in (2.38, 1.88, 1.55): P.tube([M(-.40, z, .03), M(-.40, z, .075), M(.40, z, .075), M(.40, z, .03)], .017, 8 if d1 else 6, 'inox', bend=.03)
        canto_(bo, .45, 'negro'); lamina(P, [M(*p, -.45) for p in bo], 'negro', X); P.box(M(-.09, .86, -.40), M(.09, 1.06, .02), 'hierro', .01 if d1 else 0)
        P.prism([(Y(0)-.02, 1.05), (Y(0)-.17, 1.04), (Y(0)-.23, 1.10), (Y(0)-.27, 1.08), (Y(0)-.26, .96), (Y(0)-.18, .90), (Y(0)-.02, .90)], 'x', -.032, .032, 'hierro', .006 if d1 else 0)          # gancho
        for x in (-.075, .075): P.tube([M(x, .97, .06), M(x, .80, .14), M(x*.9, .62, .16)], .016, 7, 'hierro', bend=.04)
        P.cyl(M(-.12, .62, .16), M(.12, .62, .16), .026, 8, 'hierro'); P.cyl(M(0, .64, .16), M(0, .46, .16), .020, 8, 'acero'); P.cyl(M(-.10, .46, .16), M(.10, .46, .16), .024, 8, 'hierro')
    a = [(x, z) for x, z in ex if z < .56][:1][0][0]; lamina(P, [M(-a, .55), M(a, .55), (1.20, Y(.26), .30), (-1.20, Y(.26), .30)], 'faldon', (0, -1, -.4)); [lamina(P, [M(s*a, .55), (s*1.40, Y(DI), .55), (s*1.26, Y(.26), .30), (s*1.20, Y(.26), .30)], 'faldon', (s, -1, -.4)) for s in (1, -1)]
def puerta(P, t, s):
    """hoja del costado s, girada sobre su canto: se abre hacia dentro. El origen queda en la bisagra"""
    pu = PU[t]; S = lambda d, z, o=0.: V((s*(xb(z)-.002+o), d-E1[t], z)); X = (s, 0, 0); a, b = pu-HOJA+.006, pu+HOJA-.006; q = rr((pu-.19, 1.80), (pu+.19, 2.34), .08, (5, 3, 1)[P.lv]); U = lambda d, z: tex.uv_coche(d-CORTE[t][0], z); e = [(a, .95), (b, .95), (b, ZD-.006), (a, ZD-.006)]; zz = [ZU, .70, .86, .95]
    panel(P, e, [q], S, None, X, U); panel(P, e, [q], lambda d, z: S(d, z, -.045), 'forro', (-s, 0, 0))
    for u, w in zip(zz, zz[1:]): r = [(a, u), (b, u), (b, w), (a, w)]; lamina(P, [S(*p) for p in r], '#uv', X, [U(*p) for p in r]); lamina(P, [S(*p, -.045) for p in r], 'forro', (-s, 0, 0))
    for d, o in ((a, -1), (b, 1)): canto(P, [S(d, z) for z in zz+[ZD-.006]], s*.045, 'goma', (0, o, 0))
    for z, o in ((ZU, -1), (ZD-.006, 1)): canto(P, [S(a, z), S(b, z)], s*.045, 'goma', (0, 0, o))
    marco(P, q, S, -.012, .012, -.03, .004, 'goma'); lamina(P, [S(d, z, -.004) for d, z in q], '$cristal', X); lamina(P, [S(a, MZ0, .0016), S(b, MZ0, .0016), S(b, MZ1, .0016), S(a, MZ1, .0016)], 'crema', X); P.box(S(a+.05, 1.40, -.01), S(a+.17, 1.44, .022), 'inox', .003)
def bisagra(t, s): return V((s*(WR-.03), PU[t]+(HOJA-.006)*(1 if t not in EXT else -1)-E1[t], 0))          # hacia el salon, para no tapar el paso

# ================= INTERIOR =================
FILAS = {'E': (3.85, 9.25, 6, 2), 'T': (2.55, 11.95, 10, 2), 'P': (2.55, 11.95, 9, 1)}          # desde, hasta, filas y butacas a cada lado (1: dos y una)
def interior(P, t):
    lv = P.lv; d1 = lv == 0; Lg = LARGO[t]; Y = lambda d: d-E1[t]; ext = t in EXT; a, b = (.17 if ext else .64), Lg-.24; hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .10 if q[1]-q[0] > .5 else .06, (3, 1)[lv]); x = 1.395; pu = PU[t]; dp = [(pu-HOJA, ZS), (pu-HOJA, ZD), (pu+HOJA, ZD), (pu+HOJA, ZS)]
    a = 3.40 if ext else a; b = Lg-.24
    for s in (1, -1):
        S = lambda d, z: V((s*x, Y(d), z)); panel(P, [(a, ZS)]+dp+[(b, ZS), (b, 2.80), (a, 2.80)], [hv(q) for q in VEN[t][0 if s > 0 else 1]], S, 'interior', (-s, 0, 0)); lamina(P, [S(a, 2.80), S(b, 2.80), (s*1.05, Y(b), ZC), (s*1.05, Y(a), ZC)], 'interior', (-s, 0, -1))
        if d1 and t in FILAS: u, v = FILAS[t][:2]; P.box((s*.92, Y(u), 2.50), (s*1.36, Y(v), 2.53), 'forro', 0); P.tube([(s*.92, Y(u), 2.56), (s*.92, Y(v), 2.56)], .012, 5, 'barra')
    lamina(P, [(-x, Y(a), ZS), (x, Y(a), ZS), (x, Y(b), ZS), (-x, Y(b), ZS)], 'suelo', (0, 0, 1)); lamina(P, [(-1.05, Y(a), ZC), (1.05, Y(a), ZC), (1.05, Y(b), ZC), (-1.05, Y(b), ZC)], 'interior', (0, 0, -1))
    def mampara(d, paso=.40, c='interior'):
        for s in (1, -1): P.box((s*paso, Y(d)-.025, ZS), (s*1.385, Y(d)+.025, 2.80), c, 0)
        P.box((-1.05, Y(d)-.02, 2.80), (1.05, Y(d)+.02, ZC), c, 0)
    mampara(a+.03, .001); mampara(b-.03, .001)
    if d1: P.box((-.26, Y(a+.4), ZC-.03), (.26, Y(b-.4), ZC-.004), 'blanco', 0)          # luz central
    if t in FILAS:
        u, v, n, m = FILAS[t]; mampara(u-.05, c='madera'); mampara(v+.05, c='madera'); p = (v-u)/n; col, w = ('asiento', .225) if m == 2 else ('asiento1', .255); Xs = (-.99, -.51, .51, .99) if m == 2 else (-.95, .41, .97)
        for i in range(n):
            y = Y(u+(i+.5)*p)
            for q_ in Xs if d1 else ((-.75, .75) if m == 2 else (-.95, .69)):
                h = w if d1 else (.47 if m == 2 or q_ > 0 else w); P.box((q_-h, y-.24, ZS+.30), (q_+h, y+.24, ZS+.45), col, .03 if d1 else 0); P.box((q_-h, y+.20, ZS+.42), (q_+h, y+.28, ZS+1.12), col, .03 if d1 else 0); P.box((q_-h, y+.275, ZS+.40), (q_+h, y+.33, ZS+1.09), 'cabecero', .02 if d1 else 0)
                if d1: P.box((q_-h*.75, y+.185, ZS+.92), (q_+h*.75, y+.21, ZS+1.10), 'cabecero', 0); P.box((q_-h*.8, y-.10, ZS), (q_+h*.8, y+.10, ZS+.31), 'mesa', 0)
    elif t == 'C':                                                      # cafeteria: cocina, barra, repisa junto a las ventanas y taburetes
        mampara(2.5, c='madera'); P.box((-1.385, Y(3.6), ZS), (-1.00, Y(7.9), 2.62), 'inox', .01); P.box((-.62, Y(3.6), ZS), (-.22, Y(7.8), ZS+1.05), 'madera', .03 if d1 else 0); P.box((-.66, Y(3.5), ZS+1.05), (-.14, Y(7.9), ZS+1.09), 'barra', .01 if d1 else 0); P.box((1.08, Y(2.7), ZS+1.0), (1.385, Y(11.8), ZS+1.04), 'madera', 0); P.box((-1.385, Y(8.2), ZS+1.0), (-1.08, Y(11.8), ZS+1.04), 'madera', 0)
        for k, y in enumerate(np.arange(3.2, 11.6, 1.2 if d1 else 2.4)): P.cyl((.92, Y(y), ZS), (.92, Y(y), ZS+.72), .03, 8, 'barra'); P.cyl((.92, Y(y), ZS+.72), (.92, Y(y), ZS+.78), .17, 12, 'asiento')
        for y in (4.4, 6.6) if d1 else (): P.box((-.55, Y(y), ZS+1.09), (-.25, Y(y+.45), ZS+1.45), 'inox', .02)          # cafetera y vitrina

def cuarto(P, t):
    """el hueco que se ve tras las ventanas del testero"""
    Y = lambda d: d-E1[t]; f = .55 if t == 'E' else 1.10; lamina(P, [(-1.30, Y(f), 1.2), (1.30, Y(f), 1.2), (1.30, Y(f), 3.05), (-1.30, Y(f), 3.05)], 'forro', (0, -1, 0)); lamina(P, [(-1.30, Y(.02), 1.9), (1.30, Y(.02), 1.9), (1.30, Y(f), 1.9), (-1.30, Y(f), 1.9)], 'suelo', (0, 0, 1)); lamina(P, [(-1.30, Y(.02), 3.08), (1.30, Y(.02), 3.08), (1.30, Y(f), 3.08), (-1.30, Y(f), 3.08)], 'interior', (0, 0, -1))
    if t == 'E': [lamina(P, [(s*1.32, Y(.02), 1.9), (s*1.32, Y(f), 1.9), (s*1.32, Y(f), 3.05), (s*1.32, Y(.02), 3.05)], 'interior', (-s, 0, 0)) for s in (1, -1)]

# ================= MONTAJE =================
TREN = [('E', 0), ('T', 0), ('T', 0), ('C', 0), ('P', 0), ('P', 0), ('G', 1)]
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link; d2 = lv < 2
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Talgo_Pendular_'+t, 2); P = P3(lv); G = P3(lv); C = Casco(); caja(C, G, P, t)
    if d2 and t != 'G': interior(P, t)
    if d2 and t in EXT: cuarto(P, t)
    if d2 and t == 'G':                                                 # el vestibulo del generador, tras la puerta
        a, b = PU[t]-HOJA-.25, PU[t]+HOJA+.25; Y = lambda d: d-E1[t]; lamina(P, [(-1.39, Y(a), ZS), (1.39, Y(a), ZS), (1.39, Y(b), ZS), (-1.39, Y(b), ZS)], 'suelo', (0, 0, 1)); [lamina(P, [(-1.39, Y(d), ZS), (1.39, Y(d), ZS), (1.39, Y(d), 2.85), (-1.39, Y(d), 2.85)], 'interior', (0, o, 0)) for d, o in ((a, 1), (b, -1))]; lamina(P, [(-1.39, Y(a), 2.85), (1.39, Y(a), 2.85), (1.39, Y(b), 2.85), (-1.39, Y(b), 2.85)], 'interior', (0, 0, -1))
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); cj = bpy.data.objects.new('Caja', me); link(cj)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    for s in (1, -1) if d2 else (): b = bisagra(t, s); o = pieza(f'Puertas_{"izq" if s > 0 else "der"}_1', puerta, t, s, M=Matrix.Translation(-b)); o.location = b; hojas.append((o, s))
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -ENG[t][0]), (2, ENG[t][1])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    ejes = []; b0 = e0 = None
    for i in BOG[t]:
        b = copia(f'Bogie_{i}', b0) if b0 else pieza(f'Bogie_{i}', rodal, M=Matrix.Translation((0, 0, -RT))); b0 = b0 or b; b.location = (0, PIV[t][i-1], RT); b.parent = root
        e = copia(f'Eje_{i}', e0) if e0 else pieza(f'Eje_{i}', eje, False); e0 = e0 or e; e.parent = b; ejes.append(e)
    objs = [o for o in bpy.data.objects if o not in antes]; bpy.context.view_layer.update(); oclusion(objs, cr); R = tex.ROT; v1 = 1-R[1]/tex.N; u1 = 2050/tex.N
    for d in [det]+[h[0] for h in hojas]:                               # chapas de muchos lados: un solo tono; rotulos, limpios
        a = d.data.color_attributes['AO'].data; uvd = d.data.uv_layers[0].data
        for p in d.data.polygons:
            q = uvd[p.loop_indices[0]].uv
            if q.x < u1 and q.y < v1: [setattr(a[i], 'color', (1, 1, 1, 1)) for i in p.loop_indices]
            elif len(p.vertices) > 4 and p.area > .1: m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices); [setattr(a[i], 'color', (m, m, m, 1)) for i in p.loop_indices]
    for o in [cj]+[h[0] for h in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))
    if lv == 0:
        sc.render.fps = 30; sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u))); k = 1 if t not in EXT else -1
        for e in ejes: pista(e, 'Ruedas_avance', 'rotation_euler', [(f, (2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'rotation_euler', [(f, (0, 0, -s*k*math.radians(88)*sm((f-1)/45))) for f in range(1, 47, 3)])
    col = bpy.data.collections.new(f'{t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{t} LOD{lv}', sum(tri.values()), tri, flush=True); return col
def materiales():
    """los de la 440 con las texturas de estos coches"""
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace("'T_440_", f"'{tex.BASE}_").replace('M_440', 'M_Talgo'), ns); ns['materiales']()
def main():
    """python modelo.py [coche...] [LODn...]: sin argumentos, todos los coches y niveles"""
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); materiales(); arg = sys.argv[1:]; solo = [a for a in arg if a in E1] or list(E1); nv = [int(a[3]) for a in arg if a.startswith('LOD')] or [0, 1, 2]
    for lv in (0, 1, 2):
        if lv: [i.scale(i.size[0]//2, i.size[1]//2) for i in bpy.data.images]
        for t in solo if lv in nv else ():
            c = montar(t, lv); [o.select_set(o.name in c.objects) for o in bpy.data.objects]
            bpy.ops.export_scene.gltf(filepath=f'{SAL}/Talgo_Pendular_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o in list(c.objects): bpy.data.objects.remove(o)
            print('s', round(time.time()-t0, 1), flush=True)
if __name__ == '__main__': main()
