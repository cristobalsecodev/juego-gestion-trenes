"""Locomotora De 6/6 15301 de los ferrocarriles suizos, el «cocodrilo del Seetal», como se conserva en Hochdorf: datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, frente 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas de tres fotos, dos del costado derecho y una del izquierdo, ajustadas a la vez (error medio de 4,5 px), con las cotas publicadas: largo, pivotes, empates y rueda.
Cada grupo motor gira entero: el capo, la plataforma y los topes van con el bogie, y la caja se apoya en los dos pivotes."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
from mathutils import Matrix
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, RR, W = 14.060, 4.150, .520, 1.360
E1 = L/2; PV = E1-PIV/2; EJ = (-3.320, -.715, .730)                      # pivote del grupo de delante y sus tres ejes, respecto a el
C0, C1, C2 = 3.930, 4.500, 5.330; WF = 1.034; ZB, ZA, ZT = 1.287, 3.240, 3.735      # frente de la caja, principio de la parte recta y junta con el cuarto de maquinas; semiancho del frente; bajo, arranque del techo y cumbre
HW, H0, HR, H1, ZP, ZJ = .949, 1.070, 1.500, 3.867, 1.329, 1.950          # capo: semiancho, frente, junta de la punta, final; piso de la plataforma; junta de la tapa de la punta
J0, ZJE, RM = 2.930, .765, .300                                           # falso eje y radio de las manivelas
ROJO, NEG, AMA = '#9e1f22', '#2c2e30', '#e0b400'
KB = [(W, ZB), (W, ZA), (1.355, 3.335), (1.335, 3.410), (1.295, 3.470), (1.235, 3.522), (1.150, 3.566), (1.034, 3.602), (.800, 3.655), (.500, 3.699), (.250, 3.725), (0, ZT)]
KH = [(HW, 1.335), (HW, 2.220), (.935, 2.300), (.895, 2.375), (.830, 2.435), (.740, 2.475), (.500, 2.510), (0, 2.535)]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def redondo(q, r, n):
    """figura cerrada con las esquinas redondas"""
    a = tuple((np.array(q[-1])+q[0])/2); return m.arco([a]+list(q)+[a], [0]+[r]*len(q)+[0], n)[:-1]
def afila(d): e = max(C1-d, C1-(L-d), 0); return max(1-e*(W-WF)/(C1-C0-.045)/W, WF/W)
# ================= FRENTES =================
def pinta(X, D_, Z, A): return np.broadcast_to(m.rgb(ROJO), X.shape+(3,)).copy(), np.full(X.shape, .30, np.float32), None
def pinta_c(X, D_, Z, A):
    c, q, _ = pinta(X, D_, Z, A); t = lambda x, z: np.hypot(((x+.024) % .048)-.024, z); return c, q, (np.maximum.reduce([np.clip(1.6-t(X, Z-z)*260, 0, 1) for z in (ZJ+.028, ZJ-.028, 1.352)])).astype(np.float32)
LUZ = redondo([(.392, 2.728), (.886, 2.728), (.886, 3.362), (.392, 3.362)], .07, 4)
KF = [(WF, 1.335)]+KB[7:]
FA = m.Frente(KF, C0+.045, lambda x, z: C0+.0*np.asarray(x, float), radio=((.022, .022), (.018, .018)), regiones=dict(luna=LUZ), pintura=pinta, relieve=[([(0, 2.55), (0, 3.34)], False, 2)], paso=.2, zc=2.6)
FC = m.Frente(KH, HR, lambda x, z: H0+.10*(np.asarray(x, float)/HW)**2*.3, radio=((.240, .250), (.330, .330)), pintura=pinta_c, relieve=[([(0, ZJ), (HW, ZJ)], False, 3), ([(.42, ZJ), (.42, 2.50)], False, 2), ([(0, 2.13), (0, 2.52)], False, 2), ([(.40, 1.385), (.40, 1.90), (.76, 1.90), (.76, 1.385), (.40, 1.385)], False, 2)], paso=.11, zc=1.9)
# ================= TEXTURA =================
R1 = redondo([(1.673, 1.516), (1.999, 1.516), (1.999, 2.018), (1.673, 2.018)], .035, 3); T1 = redondo([(2.263, 1.434), (2.473, 1.434), (2.787, 2.119), (2.263, 2.119)], .055, 4); T2 = redondo([(3.537, 1.434), (3.739, 1.434), (3.739, 2.119), (3.215, 2.119)], .055, 4)
PUE, LUP, VEN, LUA, LUB = (4.020, 4.450, 1.490, 3.335), (4.115, 4.335, 2.530, 3.212), (4.615, 5.170, 2.395, 3.165), (4.040, 4.302, 2.543, 3.220), (4.670, 5.060, 2.420, 3.152)   # puerta y su luna; ventana de su lado; luna y ventana del otro lado
MA, MP, MC = (5.445, 6.800), (6.840, 7.390), (7.430, 8.710)               # cuarto de maquinas: rejas abiertas, chapa con las placas y rejas cerradas
def lado(A, i):
    A.rect(0, L, ZB-.02, 3.62, ROJO, r=.30)
    for e in (0, 1):
        f = (lambda d: d) if e == 0 else (lambda d: L-d); caja = lambda a, c, z0, z1, v=-1., g=2: A.linea([(f(a), z0), (f(c), z0), (f(c), z1), (f(a), z1)], g, v, True); raya = lambda a, z0, c, z1, g=2, v=-1.: A.linea([(f(a), z0), (f(c), z1)], g, v); rem = lambda a, z0, c, z1, s=.055: A.remaches((f(a), z0), (f(c), z1), s, 2, 1.)
        # ---- caja: puerta y ventana, o chapa con luna y ventana
        if (i == 1) == (e == 0):
            a, c, z0, z1 = PUE; caja(a, c, z0, z1, -1.4, 3); caja(a+.03, c-.03, z0+.03, z1-.03, .5, 2); rem(c+.022, 1.36, c+.022, 3.30, .062); rem(a-.018, 1.36, a-.018, 3.30, .062); caja(C1+.03, C2-.045, 1.36, 2.317, -.6, 2)
        else:
            raya(4.385, 1.34, 4.385, 3.42, 3, .9); raya(4.355, 1.34, 4.355, 3.42, 2, -1.); rem(C0+.10, 1.38, C0+.10, 3.30, .10); caja(4.590, 5.170, 1.552, 2.317, -.5, 2); raya(C0+.05, 2.35, 4.35, 2.35, 2, -.7)
        rem(C1+.028, 1.33, C1+.028, 3.20, .062); rem(C2-.045, 1.33, C2-.045, 3.20, .062); rem(C2+.045, 1.33, C2+.045, 3.20, .062); raya(C2, ZB, C2, 3.60, 3, -1.); raya(C0, 1.345, C2, 1.345, 1, -.5); A.chorro(*sorted((f(4.6), f(5.2))), 2.36, .35, .10)
        # ---- capo: junta de las tapas, puerta de la rejilla y remaches
        raya(HR, 2.213, H1, 2.213, 3, -1.2); raya(HR, 1.335, HR, 2.25, 3, -1.2); raya(2.139, 1.335, 2.139, 2.25, 2, -1.); raya(2.990, 1.95, 2.990, 2.213, 2, -.8); caja(1.565, 2.100, 1.410, 2.130, -1., 2); rem(HR+.035, 1.36, H1-.03, 1.36, .07); rem(HR+.03, 2.19, H1-.03, 2.19, .16); rem(3.825, 1.40, 3.825, 2.16, .075); rem(2.165, 1.42, 2.165, 2.16, .09); rem(HR+.03, 1.42, HR+.03, 2.16, .06)
        for a, c in ((1.68, 1.99), (2.27, 2.47), (3.54, 3.73)): A.chorro(*sorted((f(a), f(c))), 1.43, .09, .20)
    # ---- cuarto de maquinas
    f = lambda d: d; A.linea([(C2, ZA), (L-C2, ZA)], 3, -1.); A.remaches((C2+.06, ZA-.03), (L-C2-.06, ZA-.03), .13, 2, .8); A.linea([(C2+.05, 1.445), (L-C2-.05, 1.445)], 2, -.7); A.remaches((C2+.1, 1.315), (L-C2-.1, 1.315), .19, 2, 1.)
    a, c = MC; A.rect(a, c, 1.475, 2.885, '#8f1f22', h=-.5, r=.36)
    for d in np.linspace(a, c, 20): A.linea([(d, 1.475), (d, 2.885)], 2, -1.8); A.linea([(d+.012, 1.475), (d+.012, 2.885)], 2, .9)
    a, c = MP; A.linea([(a, 1.475), (c, 1.475), (c, 2.885), (a, 2.885)], 3, -1.2, True); A.linea([(a, 1.700), (c, 1.700)], 2, -1.); A.linea([(a, 2.55), (c, 2.55)], 2, -.7)
    for d in np.arange(5.6, 8.6, .41): A.chorro(d-.12, d+.12, 1.47, .13, .13)
def techo(A): A.rect(0, L, -3, 0, '#8f1e21', r=.42); [A.linea([(d, 0), (d, -1.9)], 3, -1.) for d in (C2, L-C2, C1, L-C1, 2.139, L-2.139)]; [A.remaches((d+k, -.1), (d+k, -1.7), .07, 2, .8) for d in (C2, L-C2) for k in (-.04, .04)]
def placa15(im, D, e):
    w, hh = im.size; q = max(2, int(hh*.045)); D.rectangle((q, q, w-q, hh-q), outline=(176, 148, 92), width=q); h.texto(im, w/2, hh*.82, '15301', hh*.64, '#d8cba0', an=.76, b='Sans-Bold', centro=True)
def fabrica(im, D, e):
    w, hh = im.size
    for k, T in enumerate((('SCHWEIZERISCHE', 'LOKOMOTIV- & MASCHINENFABRIK', 'WINTERTHUR'), ('AKTIENGESELLSCHAFT', 'BROWN, BOVERI & CIE.', 'BADEN · SCHWEIZ'))):
        y = hh*(.02+.5*k); D.rectangle((3, y, w-4, y+hh*.46), fill=(38, 37, 35), outline=(150, 130, 90), width=2)
        for j, t in enumerate(T): h.texto(im, w/2, y+hh*(.135+.135*j), t, hh*(.052 if len(t) > 24 else .070), '#cbbd92', an=.74 if len(t) > 24 else .88, b='Sans-Bold', centro=True)
def cuadro(im, D, e):
    w, hh = im.size; D.rectangle((3, 3, hh*.95, hh-4), outline=(214, 176, 40), width=3); D.line((3, hh/2, hh*.95, hh/2), fill=(214, 176, 40), width=3); h.texto(im, hh*.5, hh*.44, '73 t', hh*.26, '#dcb428', an=.8, centro=True); h.texto(im, hh*.5, hh*.90, '50', hh*.26, '#dcb428', centro=True)
    for j, t in enumerate(('R   40 t', 'P   40 t')): h.texto(im, hh*1.22, hh*(.40+.46*j), t, hh*.24, '#dcb428', an=.8)
ROT = {'num': (.480, .215, '#1b1b1c', 620, placa15), 'nuf': (.350, .130, '#1b1b1c', 760, placa15), 'fab': (.400, .310, ROJO, 760, fabrica), 'de': (.230, .105, ROJO, 640, letrero('De 6/6', AMA, .86, .90, 'Sans-Bold', .70)), 'oebb': (.190, .062, ROJO, 640, letrero('OeBB', AMA, .84, .90, 'Sans-Bold', .82)), 'cua': (.360, .115, ROJO, 640, cuadro), 'rev': (.360, .055, ROJO, 640, letrero('R1  Ba 04.06.08', AMA, .72, .88, 'Sans-Bold', .74)), 'hoch': (.340, .072, '#e6e5df', 640, letrero('HOCHDORF', '#33353a', .62, .82, 'Sans-Bold', .66)), 'ama': (.215, .042, '#d8b52a', 640, lineas(['— ——— —— ——', '—— — ———'], '#4a3c10'))}
H = h.Hoja('T_SBB_DE66', AQUI+'/salida', L, (1.27, 3.63), dict(caja=(ROJO, .32, 0), rojo_c=(ROJO, .32, 0), techo=('#8a1f22', .42, 0), visera=('#a92326', .34, 0), rojo_b=('#7c1b1e', .4, 0), rojo_o=('#5e1a1d', .6, 0), sombra=('#1a1314', .8, 0), marco=(NEG, .5, .05), pisa=('#54575a', .7, .15), panza=('#26272a', .75, .05), bogie=('#3b3834', .68, .12), rueda=('#3d3934', .6, .3), bajos=('#35322e', .72, .12), cofre=('#383a3c', .5, .1), tope=('#404244', .42, .3), caja_t=('#34373a', .45, .1), barra_a=(AMA, .35, 0), madera=('#8f5a30', .7, 0), tabla=('#74777a', .8, 0), peldano=('#6a5142', .8, 0), biela=('#77736a', .34, .75), canal=('#34322e', .6, .3), tapa=('#2e2c2a', .30, .55), laton=('#a5843a', .3, .85), plata=('#b9bcbd', .35, .6), roja=('#c4141c', .4, 0), naranja=('#cc4426', .4, 0), panto=('#8d918c', .45, .45), ais=('#4b241d', .3, 0), blanca=('#dcdad2', .35, 0), interior=('#a9b3a0', .7, 0), manguera=('#4a4038', .8, 0), cable=('#1f1f1f', .7, 0), junta_h=('#b9b4a6', .4, 0)), 'caja', lado, techo, semitecho=1.75, c_techo='techo', frentes=dict(cab=(FA, 220), capo=(FC, 330)), rotulos=ROT, mugre=.55, mugre_techo=.8)
m.preparar(H); tex = m.tex
# ================= CAJA =================
def reja(lv): return Hueco([(MA[0], 1.480), (MA[1], 1.480), (MA[1], 2.885), (MA[0], 2.885)], 'nicho', marco=None, hondo=.20, col='sombra' if lv < 2 else 'rojo_o', borde='rojo_o')
def vn(q, r=.05, **k): a, c, z0, z1 = q; return ventana(a, c, z0, z1, r, **{**dict(marco='rojo_c', ancho=.030, alto=.010, hondo=.012), **k})
esp = lambda q: (L-q[1], L-q[0], *q[2:])
CAJ = m.Cuerpo(KB, C1, L-C1, ZA, None, [[vn(LUB, .075), reja, vn(esp(VEN), .085)], [vn(VEN, .085), reja, vn(esp(LUB), .075)]], quiebros=(C2, L-C2), forros=((C1, C2, 1.5, 3.24), (L-C2, L-C1, 1.5, 3.24)), fondo='panza')
def punta_c(e):
    G = [LUA, LUP] if e == 0 else [LUP, LUA]; q = [[vn(v if e == 0 else esp(v), .05)] for v in G]; B_ = [(C0+.045, 1.335), (4.12, 1.335), (4.12, ZB), (C1, ZB)]; B_ = B_ if e == 0 else [(L-d, z) for d, z in B_[::-1]]
    return m.Cuerpo(KB, *((C0+.045, C1) if e == 0 else (L-C1, L-C0-.045)), ZA, B_, q, forros=((0, L, 1.5, 3.24),), fondo='panza', techo=False)
PUN = [punta_c(0), punta_c(1)]
def corte(x): return C1-(W-x)/(W-WF)*(C1-C0-.045)                       # donde la pared inclinada corta el techo
def tejado(o, i):
    """lo que falta del extremo: el techo, cortado por las paredes inclinadas, y la chapa de estas por encima del arranque"""
    C, Y = o.C, o.Y; T = m.seccion(KB); des = [0]; du = (lambda d: L-d) if i else (lambda d: d); g = (W-WF)/(C1-C0-.045)
    for a, c in zip(KB[::-1], KB[-2::-1]): des.append(des[-1]+math.dist(a, c))
    des = des[::-1]
    for s in (1, -1):
        k = (0 if s > 0 else 1) if i == 0 else (1 if s > 0 else 0); n_ = V((s, -g, 0)).normalized(); q = [(corte(x), x, z) for x, z in KB[1:8]]
        for (da, xa, za), (dc, xc, zc) in zip(q, q[1:]): w = [(da, xa, ZA), (dc, xc, ZA), (dc, xc, zc)]+([(da, xa, za)] if za > ZA+1e-5 else []); C.cara([(s*x, Y(d), z) for d, x, z in w], [n_]*len(w), [tex.uv_lado(du(d), z, k) for d, _, z in w])
        for j, ((x0, z0), (x1, z1), n0, n1) in enumerate(T):
            if j == 0: continue
            f = lambda x: max(corte(x), C0+.02) if x > WF else C0+.02; w = [(f(x0), x0, z0, n0, des[j]), (C1, x0, z0, n0, des[j]), (C1, x1, z1, n1, des[j+1]), (f(x1), x1, z1, n1, des[j+1])]; w = w[1:] if abs(f(x0)-C1) < 1e-6 else w
            C.cara([(s*x, Y(d), z) for d, x, z, *_ in w], [V((s*n[0], 0, n[1])) for *_, n, _ in w], [tex.uv_techo(du(d), t) for d, *_, t in w])
def visera(P, y, cx, d1, d2):
    """visera de chapa curvada sobre una ventana del frente, mas corta por abajo"""
    q = [(.345, 3.060, .020), (.347, 3.105, .070), (.348, 3.165, .125), (.348, 3.235, .165), (.340, 3.300, .185), (.315, 3.360, .195), (.270, 3.402, .200), (.205, 3.422, .200)]; q = q if d1 else [q[k] for k in (0, 3, 5, 7)]; q = [(-a, z, k) for a, z, k in q]+q[::-1]
    for (a, za, ka), (c, zc, kc) in zip(q, q[1:]):
        n = V((zc-za, 0, a-c)); n = n if n.x*(a+c)+n.z*.4 > 0 else -n
        for e, w, col in ((.004, n, 'visera'), (-.004, -n, 'rojo_o')): v = n.normalized()*e; m.lamina(P, [V((cx+a, y, za))+v, V((cx+a, y-ka, za-.01))+v, V((cx+c, y-kc, zc-.01))+v, V((cx+c, y, zc))+v], col, w)
def punta(o, i):
    """un extremo de la caja: frente, techo, viseras, faro alto, faldon sobre el capo y lo que se ve de la cabina"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; y = Y(C0); n = 24 if d1 else 12 if d2 else 6
    with o.recto(True):
        m.pon_frente(o, FA, dict(luna=dict(marco='rojo_c', ancho=.028, hondo=.010, alto=.012)), 'cab', 0, 3.42); tejado(o, i)
        # ---- alero
        q = [(1.092, 3.592), (.800, 3.660), (.500, 3.704), (.250, 3.730), (0, 3.740)]; q = q+[(-x, z) for x, z in q[-2::-1]]; q = q if d2 else q[::2]
        for (a, za), (c, zc) in zip(q, q[1:]): v = V((za-zc, 0, a-c)); m.lamina(P, [(a, Y(3.795), za), (c, Y(3.795), zc), (c, Y(3.965), zc+.002), (a, Y(3.965), za+.002)], 'techo', v); m.lamina(P, [(a, Y(3.795), za-.034), (c, Y(3.795), zc-.034), (c, Y(3.795), zc), (a, Y(3.795), za)], 'techo', (0, -1, 0)); m.lamina(P, [(a, Y(3.795), za-.034), (c, Y(3.795), zc-.034), (c, y+.004, zc-.034), (a, y+.004, za-.034)], 'rojo_o', -v)
        for s in (1, -1): m.lamina(P, [(s*1.092, Y(3.795), 3.592), (s*1.092, Y(3.965), 3.594), (s*1.080, Y(3.965), 3.55), (s*1.092, Y(3.795), 3.558)], 'techo', (s, 0, 0))
        [visera(P, y, s*.640, d1, d2) for s in (1, -1)]
        # ---- faro alto, casi a ras de la chapa, con su pantalla para que no deslumbre
        P.lathe((0, y+.004, 3.500), (0, -1, 0), [(.128, 0), (.128, .020), (.112, .024)], n, 'rojo_c', False); P.lathe((0, y+.004, 3.500), (0, -1, 0), [(.113, .014), (.07, .022), (0, .026)] if d1 else [(.113, .016), (0, .024)], n, '$faro')
        A = np.radians(np.linspace(168, 372, 13 if d1 else 7 if d2 else 4)); q = [(.158*cos(a), 3.500+.158*sin(a), .20) for a in A]; q = [(-.31, 3.470, .13), (-.24, 3.505, .17)]+q+[(.24, 3.505, .17), (.31, 3.470, .13)]
        for (a, za, ka), (c, zc, kc) in zip(q, q[1:]):
            w = V((-(za-zc), 0, a-c)); w = w if w.z < 0 or abs(w.z) < 1e-6 else -w
            for e in (1, -1): v = w.normalized()*.003*e; m.lamina(P, [V((a, y, za))+v, V((a, y-ka, za))+v, V((c, y-kc, zc))+v, V((c, y, zc))+v], 'visera', w*e)
        if d2:
            P.box((-.014, y-.006, 2.56), (.014, y+.002, 3.33), 'rojo_c', 0)
            for s in (1, -1): p.limpia(o, FA, 0, (s*.62, 2.665), (s*.60, 2.99), .50, s*14, 'cable', .030); [P.box((s*.905, y-.02, z-.018), (s*.94, y+.002, z+.018), 'rojo_c', 0) for z in (2.86, 3.24)]; P.box((s*.40, y-.012, 2.692), (s*.88, y+.002, 2.712), 'rojo_c', 0)
        # ---- faldon que cubre la junta con el capo
        q = [(1.120, 2.300), (1.105, 2.345), (1.062, 2.385), (1.030, 2.445), (.965, 2.520), (.860, 2.568), (.740, 2.590), (.45, 2.614), (0, 2.632)]; q = q if d2 else [q[k] for k in (0, 3, 5, 8)]; q = q+[(-x, z) for x, z in q[-2::-1]]
        for (a, za), (c, zc) in zip(q, q[1:]):
            v = V((za-zc, 0, a-c)); v = v if v.x*(a+c) > 0 or v.z > 0 else -v
            for e, col in ((1, 'rojo_c'), (-1, 'rojo_o')): k = v.normalized()*.006*(e > 0); m.lamina(P, [V((a, Y(3.785), za))+k, V((c, Y(3.785), zc))+k, V((c, y, zc+.012))+k, V((a, y, za+.012))+k], col, v*e)
        # ---- pararrayos
        if d2: x = -.46; P.lathe((x, Y(4.22), 3.69), (0, 0, 1), [(.030, 0), (.060, .03), (.034, .05), (.056, .085), (.032, .11), (.045, .14), (.018, .165), (0, .17)] if d1 else [(.05, 0), (.05, .13), (.018, .165), (0, .17)], 12 if d1 else 7, 'blanca'); P.tube([(x, Y(4.22), 3.86), (x, Y(4.22), 3.895), (x, Y(4.85), 3.910), (x, Y(4.85), 3.80)], .010, 6, 'cable', bend=.03)
    if d2: m.cabina(o, C0+.10, C2-.05, 1.50, w=W-.07, zc=3.34, kt=.80, dt=.25, asientos=(.62, -.62))
# ================= COSTADOS, TECHO Y BAJOS =================
def lateral(o, s, i, e):
    """lo que sobresale en un extremo de un costado: la puerta y la ventana con su pantalla, o la chapa con luna"""
    P = o.P; d1, d2 = o.d1, o.d2; f = (lambda d: d) if e == 0 else (lambda d: L-d); S0 = p.S_(o, s, CAJ); S = lambda d, z, k=0.: S0(f(d), z, k); X = (s, 0, 0); n = 8 if d1 else 5 if d2 else 3
    P.tube([S(C1-.01, ZB-.035, .012), S(C1-.01, 3.24, .012), S(C1-.02, 3.38, -.012), S(C1-.05, 3.47, -.075)], .020, n, 'rojo_c', bend=.05)          # bajante de la esquina
    if not d2: return
    def caja(a, c, z0, z1, k, col, bev=0., k0=0.): u_, v_ = S(a, z0, k0), S(c, z1, k); P.box([min(q) for q in zip(u_, v_)], [max(q) for q in zip(u_, v_)], col, bev)
    if (i == 1) == (e == 0):
        a, c, z0, z1 = PUE; P.tube([S(c+.010, 3.13, .02), S(c+.010, 3.31, .02), S(c-.05, 3.385, .02), S(a+.05, 3.385, .02), S(a-.010, 3.32, .02), S(a-.010, 3.22, .02)], .014, n, 'rojo_c', bend=.05)
        for z in (3.10, 2.30, 1.62): caja(c-.020, c+.022, z-.06, z+.06, .022, 'rojo_c'); P.cyl(S(c+.002, z-.065, .022), S(c+.002, z+.065, .022), .010, 6 if d1 else 4, 'rojo_c')
        caja(4.055, 4.085, 2.23, 2.45, .012, 'laton'); P.cyl(S(4.07, 2.42, 0), S(4.07, 2.42, .055), .014, n, 'laton'); P.viga(S(4.06, 2.42, .055), S(4.19, 2.415, .055), .024, .014, X, 'laton', .004 if d1 else 0); P.lathe(S(4.07, 2.275, .010), X, [(.022, 0), (.022, .008), (0, .010)], 10 if d1 else 6, 'plata')
        # ventana: medio cristal, cortavientos plegado sobre el otro medio, su barra y el canalon
        a, c, z0, z1 = VEN; caja(4.660, 4.850, z0-.01, z1+.01, .040, 'rojo_c', .006 if d1 else 0, .026); caja(4.875, 4.895, z0, z1, .008, 'junta_h', 0, -.010)
        P.cyl(S(4.605, 2.255, .055), S(4.605, 3.255, .055), .017, n, 'rojo_c'); caja(4.565, 4.650, 3.255, 3.370, .100, 'rojo_c', .012 if d1 else 0, .012); [caja(4.575, 4.640, z-.015, z+.015, .075, 'rojo_c') for z in (3.215, 2.335)]; caja(4.575, 4.635, 2.215, 2.275, .080, 'rojo_c')
        P.tube([S(4.52, 3.215, .025), S(4.60, 3.255, .030), S(5.20, 3.255, .030), S(5.285, 3.205, .025)], .015, n, 'rojo_c', bend=.05)
        p.rotulo(P, 'hoch', S(4.890, 1.262, .012), (0, s, 0), (0, 0, 1), X); caja(4.722, 5.058, 1.228, 1.297, .009, 'plata')
    else:
        a, c, z0, z1 = LUB; P.tube([S(4.515, 3.205, .025), S(4.59, 3.250, .030), S(5.12, 3.250, .030), S(5.200, 3.205, .025)], .015, n, 'rojo_c', bend=.05); caja(4.858, 4.874, z0, z1, .008, 'junta_h', 0, -.010); caja(4.60, 5.165, 1.535, 1.556, .026, 'rojo_c')
        caja(4.372, 4.400, 1.345, 3.300, .012, 'rojo_c'); caja(4.262, 4.332, 2.045, 2.155, .012, 'rojo_c'); P.cyl(S(4.297, 2.10, 0), S(4.297, 2.10, .05), .016, n, 'rojo_c'); P.viga(S(4.297, 2.165, .05), S(4.297, 2.03, .05), .022, .012, X, 'rojo_c', 0); P.lathe(S(4.395, 2.68, .010), X, [(.022, 0), (.022, .03), (0, .036)], n, 'rojo_c')
        p.rotulo(P, 'oebb', S(4.745, 1.405, .003), (0, s, 0), (0, 0, 1), X)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; [m.cuerpo(o, c) for c in (CAJ, *PUN)]
    for i, s in enumerate((1, -1)):
        S = p.S_(o, s, CAJ); X = (s, 0, 0); [lateral(o, s, i, e) for e in (0, 1)]
        # ---- barras de las rejas, con el travesano de detras
        a, c = MA; N = (19, 9)[P.lv] if d2 else 7
        for d in np.linspace(a+.035, c-.035, N): P.box(V((min(s*(W-.055), s*(W+.006)), Y(d)-.006, 1.480)), V((max(s*(W-.055), s*(W+.006)), Y(d)+.006, 2.885)), 'rojo_b', 0)
        if not d2: continue
        for z in (2.140, 1.60): P.box(S(a, z, -.10), S(c, z+.10, -.07), 'rojo_c', 0)
        P.box(S(C2+.025, 2.892, 0), S(L-C2-.045, 2.932, .034), 'rojo_c', .005 if d1 else 0); P.box(S(C2+.03, 1.452, 0), S(L-C2-.05, 1.476, .024), 'rojo_c', 0)
        for d in (MA[1]+.020, MC[0]-.020, MA[0]-.02, MC[1]+.02): P.box(S(d-.018, 1.476, 0), S(d+.018, 2.892, .014), 'rojo_c', 0)
        for d in (C2, L-C2): P.box(S(d-.062, ZB, 0), S(d+.062, ZA, .006), 'rojo_c', 0); P.tube([S(d, ZA, .008)]+[V((s*(x+.010*(x > 1)), Y(d), z+.010)) for x, z in KB[2:]], .013, 6 if d1 else 4, 'rojo_c')
        P.box(S(C2, ZA-.012, 0), S(L-C2, ZA+.012, .010), 'rojo_c', 0)
        # ---- placas y letreros
        u_ = sum(MP)/2; p.placa(o, 'num', S(u_, 2.330), (0, s, 0), (0, 0, 1), X, .014, 'laton', .006); p.rotulo(P, 'fab', S(u_, 1.920, .006), (0, s, 0), (0, 0, 1), X); p.rotulo(P, 'de', S(7.065, 1.365, .003), (0, s, 0), (0, 0, 1), X); r = lambda d: d if i else L-d
        p.rotulo(P, 'cua', S(r(8.530), 1.362, .003), (0, s, 0), (0, 0, 1), X); p.rotulo(P, 'rev', S(r(5.575), 1.340, .003), (0, s, 0), (0, 0, 1), X); P.box(S(u_-.02, 1.55, 0), S(u_+.02, 1.63, .008), 'negro', 0)
        # ---- pasarelas de tabla con sus apoyos
        for a, c in ((4.45, 5.40), (5.45, 8.61), (8.66, 9.61)):
            P.box((s*.760, Y(a), 3.712), (s*1.060, Y(c), 3.752), 'madera', .004 if d1 else 0); m.lamina(P, [(s*.760, Y(a), 3.754), (s*1.060, Y(a), 3.754), (s*1.060, Y(c), 3.754), (s*.760, Y(c), 3.754)], 'tabla', (0, 0, 1)); n = 2 if c-a < 2 else 5; [P.box((s*1.005, Y(d)-.018, 3.58), (s*1.040, Y(d)+.018, 3.712), 'rojo_c', 0) for d in np.linspace(a+.12, c-.12, n)]; [P.box((s*.775, Y(d)-.018, 3.65), (s*1.040, Y(d)+.018, 3.712), 'rojo_c', 0) for d in np.linspace(a+.12, c-.12, n)]
        for q in ((3.90, 5.52), (L-5.52, L-3.90)): P.tube([(s*1.125, Y(q[0]+(.10 if q[0] < 5 else 0)), 3.585), (s*1.125, Y(q[1]-(0 if q[0] < 5 else .10)), 3.585)], .013, 6 if d1 else 4, 'rojo_c')
def tejas_(o):
    """equipo de techo: aisladores tumbados del pantografo, conducto rojo y tubos"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    if not d2: return
    P.tube([(-.62, Y(5.72), 3.70), (-.62, Y(5.72), 3.93), (-.62, Y(6.03), 4.000), (-.62, Y(6.90), 3.985), (-.62, Y(6.90), 3.72)], .020, 8 if d1 else 5, 'naranja', bend=.07)
    for s, d in ((-1, 6.05), (-1, 8.02), (1, 6.05), (1, 8.02)):
        P.lathe((s*.70, Y(d)-.13, 3.865), (0, 1, 0), [(.035, 0)]+[q for k in range(4) for q in ((.040, .03+.052*k), (.078, .045+.052*k), (.078, .055+.052*k), (.040, .070+.052*k))]+[(.035, .26)] if d1 else [(.066, 0), (.066, .26)], 12 if d1 else 7, 'ais'); P.box((s*.655, Y(d)-.155, 3.64), (s*.745, Y(d)-.115, 3.92), 'plata', 0); P.box((s*.655, Y(d)+.115, 3.64), (s*.745, Y(d)+.155, 3.92), 'plata', 0)
    P.cyl((-.70, Y(6.18), 3.865), (-.70, Y(7.89), 3.865), .024, 8 if d1 else 5, 'panto'); P.cyl((.70, Y(6.18), 3.865), (.70, Y(7.89), 3.865), .024, 8 if d1 else 5, 'panto')
    p.disyuntor(P, .20, Y(8.62), 3.70, 'cofre', 'cobre'); P.tube([(.20, Y(8.50), 4.05), (.20, Y(8.15), 4.09), (.10, Y(7.75), 4.02)], .012, 6, 'cobre', bend=.05); P.box((-.42, Y(8.95), 3.68), (.05, Y(9.35), 3.80), 'techo', .012 if d1 else 0)
def bajos(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; bv = .008 if d1 else 0
    P.box((-1.18, Y(C1+.05), 1.195), (1.18, Y(L-C1-.05), ZB-.002), 'panza', 0); P.box((-.98, Y(6.32), .560), (.98, Y(L-6.32), 1.20), 'caja_t', bv)
    for d in (4.95, L-4.95): P.lathe((0, Y(d), 1.0), (0, 0, 1), [(.42, 0), (.42, .20)], 20 if d1 else 10 if d2 else 6, 'panza')
    # ---- derecha: cofre con su puerta; a los dos lados, el iman de las señales y los tubos
    s = -1; P.box((s*1.300, Y(6.720), .680), (s*.90, Y(7.527), 1.180), 'cofre', bv); P.box((s*1.315, Y(6.690), 1.175), (s*.90, Y(7.557), 1.245), 'cofre', bv)
    for s in (1, -1):
        P.prism([(Y(6.63), .115), (Y(7.43), .115), (Y(7.40), .165), (Y(7.18), .245), (Y(6.88), .245), (Y(6.66), .165)], 'x', *b.par(s*.42, s*.80), 'plata', bv); P.box((s*.44, Y(6.60), .098), (s*.82, Y(7.46), .118), 'plata', 0)
        if not d2: continue
        P.box((s*.79, Y(7.10), .150), (s*.835, Y(7.22), .270), 'roja', bv); P.box((s*.50, Y(6.92), .245), (s*.72, Y(7.14), .56), 'panza', 0); P.box((s*.55, Y(6.42), .22), (s*.80, Y(6.60), .30), 'barra_a', 0)
        P.tube([(s*1.19, Y(5.35), 1.13), (s*1.19, Y(6.05), 1.13), (s*1.16, Y(6.25), 1.16), (s*1.05, Y(6.45), 1.15)], .019, 8 if d1 else 5, 'cofre', bend=.05); P.cyl((s*1.18, Y(6.10), 1.13), (s*1.18, Y(6.10), .92), .022, 8, 'cofre'); P.lathe((s*1.16, Y(6.10), .92), (0, 0, -1), [(.03, 0), (.055, .03), (.055, .12), (.085, .13), (.085, .17), (.04, .20), (.04, .26), (0, .27)] if d1 else [(.05, 0), (.05, .26)], 12 if d1 else 6, 'cofre'); P.tube([(s*1.14, Y(6.20), 1.05), (s*1.15, Y(6.42), .92), (s*1.12, Y(6.40), .60), (s*1.02, Y(6.22), .40), (s*.95, Y(6.15), .22)], .012, 5, 'cable', bend=.12)
        P.box((s*1.00, Y(7.72), .90), (s*1.17, Y(8.06), 1.16), 'cofre', bv); P.box((s*1.172, Y(7.78), .97), (s*1.176, Y(8.00), 1.01), 'roja', 0); P.tube([(s*1.10, Y(8.06), 1.02), (s*1.10, Y(8.60), 1.02), (s*1.10, Y(8.75), 1.12)], .014, 6, 'cofre', bend=.05)
        for k in range(3): c = -1 if s > 0 else 1; b.tuberia(P, [(s*(1.13-.09*k), Y(5.25-.10*k), 1.20), (s*(1.13-.09*k), Y(5.14-.12*k), .97-.03*k), (s*(1.12-.09*k), Y(4.86-.05*k), .885), (s*(1.10-.08*k), Y(4.55), 1.02), (s*(1.10-.08*k), Y(4.35), 1.19)], .026, 'manguera', .12); b.tuberia(P, [(s*(1.13-.09*k), Y(L-5.25+.10*k), 1.20), (s*(1.13-.09*k), Y(L-5.14+.12*k), .97), (s*(1.12-.09*k), Y(L-4.86), .885), (s*(1.10-.08*k), Y(L-4.55), 1.02), (s*(1.10-.08*k), Y(L-4.35), 1.19)], .022, 'manguera', .12)
    if d2:
        s = -1; m.marco(P, m.rr((6.775, .715), (7.472, 1.150), .02, 2), lambda d, z, k=0.: V((s*(1.300+k), Y(d), z)), -.012, .006, -.002, .008, 'cofre'); P.box((s*1.300, Y(7.10), 1.085), (s*1.318, Y(7.16), 1.115), 'laton', 0); P.tube([(s*1.302, Y(7.08), 1.03), (s*1.335, Y(7.08), 1.00), (s*1.335, Y(7.18), 1.00), (s*1.302, Y(7.18), 1.03)], .008, 5, 'cofre', bend=.02); [P.box((s*1.30, Y(d)-.03, z-.02), (s*1.320, Y(d)+.03, z+.02), 'cofre', 0) for d in (6.76, 7.49) for z in (.74, 1.12)]
def dibuja(o): costados(o); tejas_(o); bajos(o); m.extremos(o, punta)
# ================= GRUPO MOTOR =================
CAPO = {}
def lamas_(P, Y, s, q, n):
    """lamas de una rejilla de cualquier forma, a lo ancho"""
    from shapely.geometry import Polygon, LineString; g = Polygon(q); z0, z1 = min(z for _, z in q), max(z for _, z in q)
    for k in range(n):
        z = z0+(z1-z0)*(k+.5)/n; c = g.intersection(LineString([(0, z), (9, z)])); c = [v[0] for v in c.coords]; a, e = min(c)+.004, max(c)-.004; t = (z1-z0)/n
        P.prism([(s*(HW-.018), z+t*.30), (s*(HW+.004), z-t*.28), (s*(HW+.002), z-t*.40), (s*(HW-.020), z+t*.18)][::s], 'y', *b.par(Y(a), Y(e)), 'rojo_c', 0)
def grupo(P):
    """grupo motor completo: bastidor, capo, plataforma, topes, escalas y barandillas. El mismo vale para los dos extremos"""
    o = m.contexto(U, P.lv); o.P, o.E1, o.C.M = P, PV, P.M.copy(); y = o.Y = lambda d: d-PV; CAPO[P.lv] = o.C; d1, d2 = o.d1, o.d2; bv = .008 if d1 else 0; n = 8 if d1 else 5 if d2 else 3; par = b.par
    # ---- capo
    g = lambda q, k: lambda lv: Hueco(q if lv < 2 else [q[j] for j in range(0, len(q), len(q)//4)][:4], 'nicho', marco='rojo_c', ancho=.016, alto=.008, hondo=.024, col='sombra' if lv < 2 else 'rojo_o', borde='rojo_c')
    hu = [g(R1, 0), g(T1, 0), g(T2, 0)]; m.cuerpo(o, m.Cuerpo(KH, HR, H1, 2.219, None, [hu, hu], fondo=None, tapas=(False, 'rojo_o'))); m.pon_frente(o, FC, {}, 'capo', 0, None)
    def tira(d, k=.008, r=.012, z0=1.335, col='rojo_c'): P.tube([(s_*(x+k), y(d), z+(k if x < .93 else 0)) for s_, L_ in ((1, KH), (-1, KH[-2::-1])) for x, z in L_ if z >= z0 or x == HW], r, 6 if d1 else 4, col)
    if d1: tira(HR); tira(2.139, .006, .009, 2.2); tira(H1-.03, .006, .010)
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(HW+k), y(d), z))
        if d2:
            nl = (15, 21, 21) if d1 else (5, 6, 6); [lamas_(P, y, s, q, k) for q, k in zip((R1, T1, T2), nl)]
            # tapa redonda del motor, con sus aprietes, la palanca y el asa
            P.lathe(S(3.005, 1.550), X, [(.335, 0), (.335, .012), (.300, .016), (.292, .034), (.275, .044), (.20, .050), (0, .052)] if d1 else [(.335, .012), (.29, .04), (0, .05)], 32 if d1 else 14, 'rojo_c', False)
            for a in np.radians(np.arange(-12, 193, 25.5)) if d1 else (): P.box(S(3.005+.322*cos(a)-.018, 1.550+.322*sin(a)-.018, .012), S(3.005+.322*cos(a)+.018, 1.550+.322*sin(a)+.018, .040), 'rojo_c', 0); P.cyl(S(3.005+.345*cos(a), 1.550+.345*sin(a), .02), S(3.005+.345*cos(a), 1.550+.345*sin(a), .055), .009, 6, 'rojo_c')
            P.box(S(2.93, 1.58, .05), S(3.03, 1.67, .105), 'rojo_c', bv); P.prism([(y(2.84), 1.70), (y(2.90), 1.70), (y(2.88), 1.58), (y(2.82), 1.60)], 'x', *par(s*(HW+.05), s*(HW+.10)), 'rojo_c', 0); P.cyl(S(2.94, 1.535, .05), S(2.94, 1.535, .11), .022, 8, 'laton'); P.cyl(S(2.90, 1.545, .10), S(2.99, 1.545, .10), .010, 6, 'barra_a'); P.lathe(S(3.155, 1.44, .045), (s, 0, .4), [(.030, 0), (.045, .02), (.045, .055), (0, .07)], 12 if d1 else 7, 'rojo_c'); P.cyl(S(3.14, 1.47, .09), S(3.04, 1.50, .10), .007, 5, 'plata')
            # pasamanos de las tapas, cierres, bisagras y manecillas amarillas
            for a, c in ((1.555, 2.105), (2.395, 3.630)): p.asa(P, S(a, 2.250, -.01), S(c, 2.250, -.01), X, .060, .017, 'rojo_c'); [P.lathe(S(d, 2.250, .035), X, [(.026, 0), (.030, .014), (.026, .030), (0, .034)], 10 if d1 else 6, 'rojo_c') for d in (a, c)]
            for d in (2.325, 3.580): P.tube([S(d, 2.235, .01), S(d, 2.20, .035), S(d, 2.10, .020), S(d+.02, 2.055, .035)], .010, 5, 'rojo_c', bend=.02); P.box(S(d-.022, 2.165, 0), S(d+.022, 2.235, .022), 'rojo_c', 0)
            for z in (1.56, 2.02): P.box(S(2.075, z-.055, 0), S(2.130, z+.055, .014), 'rojo_c', 0); P.cyl(S(2.102, z-.06, .016), S(2.102, z+.06, .016), .009, 6, 'rojo_c')
            P.tube([S(1.60, 1.62, 0), S(1.60, 1.62, .035), S(1.655, 1.62, .035)], .008, 5, 'rojo_c', bend=.01)
            for d, z in ((2.205, 1.735), (2.685, 1.715), (3.800, 1.715)): P.cyl(S(d+.02, z, 0), S(d+.02, z, .045), .012, 6, 'rojo_c'); P.viga(S(d-.045, z, .040), S(d+.050, z, .040), .022, .014, X, 'barra_a', 0)
            for d in (1.85, 2.45, 3.45, 3.75): P.box(S(d-.012, 1.345, 0), S(d+.012, 1.415, .030), 'rojo_c', 0)
            P.box(S(2.640, ZP, -.02), S(3.250, ZP+.045, .115), 'marco', bv)
            # asa acodada encima de la tapa
            P.tube([(s*.40, y(2.70), 2.51), (s*.40, y(2.78), 2.585), (s*.40, y(3.45), 2.590), (s*.40, y(3.56), 2.52)], .018, n, 'rojo_c', bend=.06); [P.cyl((s*.40, y(d), 2.585), (s*.40, y(d+.30), 2.586), .026, n, 'rojo_c') for d in (2.85, 3.15)]
            # persianas del frente, tapa de engrase y cierres de la punta
            for z in (1.795, 1.625, 1.455): P.prism([(y(H0+.020), z+.070), (y(H0-.066), z-.050), (y(H0-.066), z-.058), (y(H0+.020), z-.058)], 'x', *par(s*.415, s*.725), 'rojo_c', 0); m.lamina(P, [(s*.420, y(H0-.062), z-.0585), (s*.720, y(H0-.062), z-.0585), (s*.720, y(H0+.01), z-.0585), (s*.420, y(H0+.01), z-.0585)], 'sombra', (0, 0, -1))
            for x in (.36, .70): P.tube([(s*x, y(H0-.012), ZJ+.05), (s*x, y(H0-.05), ZJ+.01), (s*x, y(H0-.02), ZJ-.09)], .009, 5, 'rojo_c', bend=.02); P.box((s*x-.02, y(H0-.016), ZJ+.02), (s*x+.02, y(H0+.03), ZJ+.06), 'rojo_c', 0)
            for d, z in ((1.30, ZJ), ): P.tube([S(d, ZJ+.05, .005), S(d, ZJ+.01, .03), S(d, ZJ-.09, .012)], .009, 5, 'rojo_c', bend=.02)
        # ---- escala, con sus tres peldanos, y chapa quitapiedras
        for a, c in ((.655, .725), (1.205, 1.265)): P.prism([(y(a), ZP), (y(a)+.045, ZP), (y(c)+.045, .375), (y(c), .375)], 'x', *par(s*1.185, s*1.200), 'marco', 0)
        for z, a in ((1.045, .690), (.725, .720), (.410, .745)): P.box((s*1.000, y(a), z-.030), (s*1.205, y(a+.500), z), 'peldano', bv)
        q = [(.560, .445), (.640, .450), (.860, .520), (1.060, .700), (1.170, .930)]; zz = [(.150, .530), (.135, .530), (.125, .520), (.165, .470), (.300, .410)]; q, zz = (q, zz) if d2 else (q[::2], zz[::2])
        for (a, da), (c, dc), (z0, z1), (w0, w1) in zip(q, q[1:], zz, zz[1:]):
            v = V((s*(dc-da), a-c, 0)); [m.lamina(P, [V((s*a, y(da), z0))+v.normalized()*e*.005, V((s*c, y(dc), w0))+v.normalized()*e*.005, V((s*c, y(dc), w1))+v.normalized()*e*.005, V((s*a, y(da), z1))+v.normalized()*e*.005], 'marco' if e > 0 else 'panza', v*e) for e in (1, -1)]
        P.box((s*.600, y(.470), .45), (s*.660, y(.500), .95), 'marco', 0); P.box((s*.95, y(.60), .40), (s*1.02, y(.66), .95), 'marco', 0)
        # ---- arenero, en su soporte
        q = [(1.365, .985), (1.365, .720), (1.480, .560), (1.565, .540), (1.660, .560), (1.790, .760), (1.790, 1.010), (1.700, 1.090), (1.440, 1.090)]; P.prism([(y(d), z) for d, z in q], 'x', *par(s*1.130, s*1.215), 'caja_t', .02 if d1 else 0); P.box((s*.86, y(1.44), .98), (s*1.13, y(1.72), 1.23), 'marco', 0)
        if d2: P.box((s*1.11, y(1.43), 1.085), (s*1.225, y(1.71), 1.115), 'caja_t', bv); P.tube([(s*1.17, y(1.50), 1.11), (s*1.20, y(1.54), 1.155), (s*1.20, y(1.62), 1.13)], .008, 5, 'laton', bend=.02); P.tube([(s*1.17, y(1.57), .55), (s*1.15, y(1.55), .46), (s*1.00, y(1.35), .30), (s*.90, y(1.16), .10)], .020, n, 'bajos', bend=.06)
        # ---- topes, faros y barandillas de la punta
        P.box((s*.875-.150, y(.600), .885), (s*.875+.150, y(.640), 1.200), 'tope', bv); P.lathe((s*.875, y(.602), 1.040), (0, -1, 0), [(.128, 0), (.128, .020), (.112, .030), (.112, .330), (.098, .345)] if d2 else [(.112, 0), (.112, .34)], 18 if d1 else 10 if d2 else 6, 'tope'); P.cyl((s*.875, y(.300), 1.040), (s*.875, y(.235), 1.040), .097, 16 if d1 else 8 if d2 else 5, 'bajos'); P.cyl((s*.875, y(.26), 1.040), (s*.875, y(.02), 1.040), .090, 16 if d1 else 8 if d2 else 5, 'tope'); P.lathe((s*.875, y(.045), 1.040), (0, -1, 0), [(.09, -.03), (.212, 0), (.215, .018), (.20, .030), (.10, .042), (0, .045)] if d1 else [(.212, 0), (.215, .02), (0, .045)], 32 if d1 else 14 if d2 else 8, 'tope')
        d2 and [P.bolt((s*.875+a, y(.600), z), (0, -1, 0), .017, 'tope') for a in (-.118, .118) for z in ((.92, 1.04, 1.165) if d1 else ())]; d2 and P.tube([(s*.875-s*-.10, y(.60), .915), (s*.875+s*.10, y(.55), .84), (s*.875-s*.12, y(.55), .84), (s*.875-s*.12, y(.60), .915)], .012, 6, 'marco', bend=.03)
        x = s*.726; P.lathe((x, y(.735), 1.512), (0, -1, 0), [(0, 0), (.100, .004), (.118, .03), (.118, .180)] if d2 else [(.11, 0), (.118, .18)], 20 if d1 else 10 if d2 else 6, 'cofre', False); P.lathe((x, y(.557), 1.512), (0, -1, 0), [(.120, -.012), (.132, 0), (.132, .026), (.110, .032)] if d2 else [(.13, 0), (.112, .03)], 20 if d1 else 10 if d2 else 6, 'laton', False); P.lathe((x, y(.557), 1.512), (0, -1, 0), [(.111, .022), (.07, .040), (0, .046)] if d2 else [(.113, .028), (0, .04)], 20 if d1 else 10 if d2 else 6, '$faro')
        P.prism([(x-.085, ZP), (x+.085, ZP), (x+.060, 1.42), (x-.060, 1.42)], 'y', y(.700), y(.585), 'cofre', 0); d2 and P.box((x-.085, y(.755), ZP), (x+.085, y(.735), 1.62), 'cofre', 0); d2 and P.tube([(x-.045, y(.66), 1.615), (x-.045, y(.66), 1.70), (x, y(.66), 1.735), (x+.045, y(.66), 1.70), (x+.045, y(.66), 1.615)], .007, 5, 'cable', bend=.03)
        P.tube([(s*1.045, y(.665), 2.312), (s*1.135, y(.625), 2.318), (s*1.200, y(.640), 2.20), (s*1.215, y(.730), 1.60), (s*1.215, y(.775), 1.33), (s*1.215, y(.755), 1.17), (s*1.195, y(.650), 1.108)], .021, n+1, 'barra_a', bend=.09); P.cyl((s*1.120, y(1.380), ZP), (s*1.120, y(1.380), 2.095), .021, n+1, 'barra_a')
        for x in (1.045, .350): P.cyl((s*x, y(.665), ZP-.35), (s*x, y(.665), 2.312), .017, n, 'rojo_c')
        P.cyl((s*1.045, y(.665), 2.312), (s*.350, y(.665), 2.312), .017, n, 'rojo_c'); P.tube([(s*.350, y(.665), 2.312), (s*.350, y(.42), 2.335), (s*.350, y(.335), 2.290), (s*.350, y(.350), 2.235), (s*.350, y(.665), 2.075)], .016, n, 'rojo_c', bend=.05)
        if d2: P.box((s*1.055, y(1.315), ZP), (s*1.185, y(1.445), ZP+.030), 'barra_a', 0); P.lathe((s*1.120, y(1.380), 2.085), (0, 0, 1), [(.022, 0), (.028, .012), (.020, .032), (0, .036)], n+1, 'barra_a')
        # ---- bastidor: por dentro de las ruedas, con su viga de arriba
        q = [(.670, .40), (.670, 1.225), (6.250, 1.225), (6.250, .42), (5.95, .36), (5.42, .36), (5.36, .62), (5.05, .62), (4.95, .40), (4.52, .36), (3.97, .36), (3.60, .30), (2.25, .30), (1.95, .38), (1.30, .38), (1.10, .55), (.90, .40)]; P.prism([(y(d), z) for d, z in q], 'x', *par(s*.690, s*.722), 'bogie', 0)
        P.box((s*.72, y(2.23), .92), (s*.86, y(3.66), 1.225), 'bogie', 0); P.box((s*.70, y(4.60), 1.10), (s*1.02, y(6.10), 1.19), 'bogie', 0)
        if d2:
            for d in (2.29, 2.44, 3.42, 3.57): d1 and [P.bolt((s*.861, y(d), z), X, .014, 'bogie') for z in (.95, 1.02, 1.09, 1.16)]
            for d, z in ((6.13, .98), (6.13, .56), (4.98, .86)): P.cyl((s*.72, y(d), z), (s*.96, y(d), z), .030, n, 'bogie'); P.lathe((s*.93, y(d), z), X, [(.055, 0), (.055, .025), (.03, .03), (.03, .055), (0, .058)], n+2, 'bajos')
        # ---- carcasa del engranaje, con el alojamiento del falso eje
        P.lathe((s*.60, y(J0), ZJE), X, [(.690, 0), (.690, .200), (.670, .215), (.460, .215), (.460, .245), (.400, .250), (.385, .180), (.300, .175), (.290, .225), (.180, .240), (.170, .200), (0, .200)] if d1 else [(.69, 0), (.69, .21), (.46, .215), (.44, .25), (.39, .19), (0, .20)] if d2 else [(.69, 0), (.69, .22), (0, .22)], 40 if d1 else 18 if d2 else 9, 'bajos', False); d1 and [P.bolt((s*.846, y(J0)+.430*cos(a), ZJE+.430*sin(a)), X, .012, 'bajos') for a in np.linspace(0, 2*pi, 20, endpoint=False)]; P.box((s*.60, y(2.42), .10), (s*.80, y(3.40), .45), 'bajos', bv)
        # ---- tuberia bajo la plataforma, cilindro, filtro y valvulas
        if d2:
            P.cyl((s*1.145, y(1.86), 1.195), (s*1.145, y(3.92), 1.195), .026, n, 'cofre'); [P.box((s*1.10, y(d)-.012, 1.160), (s*1.18, y(d)+.012, 1.232), 'cofre', 0) for d in (2.05, 2.95, 3.85)]; P.lathe((s*1.145, y(1.96), 1.195), (0, -1, 0), [(.036, 0), (.040, .02), (.040, .16), (.028, .18), (.028, .26), (.014, .27), (.014, .34), (0, .345)], n+2, 'cofre'); P.tube([(s*1.145, y(3.90), 1.195), (s*1.10, y(4.05), 1.18), (s*1.05, y(4.25), 1.12)], .024, n, 'cofre', bend=.05)
            P.lathe((s*1.02, y(1.95), .800), (0, 0, 1), [(.030, 0), (.095, .02), (.105, .035), (.105, .41)], 16 if d1 else 8, 'cofre'); P.tube([(s*1.02, y(1.95), .80), (s*1.02, y(1.95), .755), (s*1.06, y(2.02), .755)], .014, 6, 'laton', bend=.015); P.box((s*1.05, y(1.95), .745), (s*1.07, y(2.09), .765), 'barra_a', 0)
            P.lathe((s*1.00, y(2.33), .955), (0, 0, 1), [(.012, -.07), (.030, -.05), (.052, 0), (.060, .03), (.060, .10), (.070, .105), (.070, .13), (.05, .135), (.05, .26)], n+3, 'cofre'); P.tube([(s*1.06, y(2.62), 1.12), (s*1.06, y(2.62), 1.02), (s*1.04, y(2.52), .98), (s*1.03, y(2.44), .98)], .020, n, 'cofre', bend=.04)
    # ---- ruedas: zapatas y muelles, y traviesas del bastidor
    b.zapatas(P, EJ, RR, techo=.44); [P.box((-.70, y(d)-w, z0), (.70, y(d)+w, z1), 'bogie', 0) for d, w, z0, z1 in ((.72, .05, .45, 1.22), (PV, .24, .62, 1.20), (6.20, .05, .45, 1.20), (3.68, .04, .5, 1.2), (2.15, .04, .7, 1.2))]; P.lathe((0, y(PV), .90), (0, 0, 1), [(.30, 0), (.30, .14)], 20 if d1 else 10 if d2 else 6, 'bajos')
    if d1: [b.ballesta(P, s, y(PV+e), RR+.36, .95, 7, .014, .625, .08, .05, 'bogie') for s in (1, -1) for e in EJ]
    # ---- plataforma, viga de topes y lo que cuelga de ella
    P.box((-1.210, y(.636), 1.228), (1.210, y(4.095), ZP), 'marco', bv); m.lamina(P, [(-1.20, y(.645), ZP+.002), (1.20, y(.645), ZP+.002), (1.20, y(4.085), ZP+.002), (-1.20, y(4.085), ZP+.002)], 'pisa', (0, 0, 1)); P.box((-1.215, y(.636), .893), (1.215, y(.672), ZP), 'marco', bv); P.box((-.66, y(.672), .95), (.66, y(4.0), 1.23), 'panza', 0)
    if d1: [P.bolt((x, y(.636), z), (0, -1, 0), .016, 'marco') for x in (-1.17, -1.06, -.60, -.44, .44, .60, 1.06, 1.17) for z in ((1.27, 1.17, 1.06, .93) if abs(x) > .7 else (1.27, .95))]
    q = [(.625, 1.175), (.618, 1.38), (.590, 1.58), (.535, 1.745), (.470, 1.845)]; q = q if d1 else q[::2]
    for (a, za), (c, zc) in zip(q, q[1:]):
        v = V((0, -(zc-za), c-a))
        for e in (1, -1): k = V((0, -.006*e, 0)); m.lamina(P, [V((-.335, y(a), za))+k, V((.335, y(a), za))+k, V((.335, y(c), zc))+k, V((-.335, y(c), zc))+k], 'marco', v*e)
    if d2:
        P.box((-.030, y(.590), 1.42), (-.012, y(.582), 1.60), 'blanca', 0); [P.box((s*.27, y(.628), 1.19), (s*.33, y(.60), 1.30), 'marco', 0) for s in (1, -1)]; P.tube([(-.350, y(.665), 2.27), (-.12, y(.665), 2.215), (.12, y(.665), 2.215), (.350, y(.665), 2.27)], .009, 5, 'cable', bend=.1)
        p.placa(o, 'nuf', V((0, y(H0-.022), 2.050)), (1, 0, 0), (0, 0, 1), (0, -1, 0), .016, 'laton', .005); p.rotulo(P, 'ama', V((-.10, y(H0-.003), 1.865)), (1, 0, 0), (0, 0, 1), (0, -1, 0)); P.box((-.045, y(H0+.02), 2.335), (.045, y(H0-.045), 2.42), 'rojo_c', bv); P.tube([(-.10, y(H0+.03), 2.34), (-.06, y(H0-.02), 2.36), (.06, y(H0-.02), 2.36), (.10, y(H0+.03), 2.34)], .009, 5, 'rojo_c', bend=.02)
        for s in (1, -1): p.manga(P, s*.42, y(.640), .86, .44, 'manguera', 'roja', s, .15, .030); P.tube([(s*.30, y(.64), .84), (s*.32, y(.50), .80), (s*.36, y(.45), .55), (s*.30, y(.44), .36), (s*.22, y(.46), .42)], .014, 6, 'cable', bend=.08)
        P.tube([(.30, y(.636), 1.24), (.33, y(.56), 1.20), (.44, y(.50), .95), (.52, y(.50), .80), (.60, y(.55), .95), (.60, y(.62), 1.05)], .010, 5, 'cable', bend=.09); P.viga((.55, y(.56), .90), (.60, y(.52), 1.02), .026, .014, (0, -1, 0), 'roja', 0)
    p.husillo(P, y(.640), 1.040)
# ================= RUEDAS, FALSO EJE Y BIELAS =================
FASE = {1: math.radians(-41.4), -1: math.radians(228.6)}                  # angulo de la manivela de cada costado, desde +Y; van a un cuarto de vuelta
def mani(s, r=RM): a = FASE[s]; return V((0, r*cos(a), r*sin(a)))
XB = 1.000                                                                # cara de dentro de las bielas
def eje(P):
    """eje de diez radios con el contrapeso en media luna y el muñon de la manivela"""
    b.eje_radios(RR, 10, .058, .150)(P); d1 = P.lv == 0
    for s in (1, -1):
        c = mani(s); a = FASE[s]
        if P.lv < 2:
            T = np.linspace(-1.27, 1.27, 13 if d1 else 7); R = RR-.095; P.prism([(-(R*cos(t)*cos(a)-R*sin(t)*sin(a)), -(R*cos(t)*sin(a)+R*sin(t)*cos(a))) for t in T][::1], 'x', *b.par(s*.800, s*.878), 'rueda', 0); u_ = c.normalized(); w = V((0, -u_.z, u_.y)); P.prism([(q.y, q.z) for q in (w*.11, c+w*.085, c+u_*.085, c-w*.085, w*-.11)], 'x', *b.par(s*.86, s*.925), 'rueda', .008 if d1 else 0)
            P.lathe((s*.925, 0, 0), (s, 0, 0), [(.085, 0), (.085, .012), (.06, .016), (0, .016)], 14 if d1 else 8, 'biela')
        P.cyl((s*.90, *c.yz), (s*(XB+.085), *c.yz), .052, 12 if d1 else 6, 'acero')
def falso(P):
    """falso eje: del engranaje a la biela motriz"""
    d1, d2 = P.lv == 0, P.lv < 2; P.cyl((-.92, 0, 0), (.92, 0, 0), .120, 18 if d1 else 9 if d2 else 6, 'bajos')
    for s in (1, -1):
        c = mani(s); u_ = c.normalized(); w = V((0, -u_.z, u_.y)); P.prism([(q.y, q.z) for q in (w*.135-u_*.06, w*.135, c+w*.105, c+u_*.10+w*.05, c+u_*.10-w*.05, c-w*.105, w*-.135, w*-.135-u_*.06, u_*-.135)], 'x', *b.par(s*.865, s*.945), 'biela', .010 if d1 else 0); P.cyl((s*.90, *c.yz), (s*(XB+.10), *c.yz), .060, 12 if d1 else 6, 'acero')
        if d2: P.lathe((s*.945, 0, 0), (s, 0, 0), [(.115, 0), (.115, .010), (.02, .012), (0, .004)], 18 if d1 else 9, 'biela')
def bielas(s):
    """las tres bielas de un costado, que van siempre paralelas: las dos de acoplamiento y la motriz, del falso eje a la cabeza del tercer eje. Origen: el centro del circulo que recorren"""
    def f(P):
        d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); n = 16 if d1 else 9 if d2 else 6; e1, e2, e3 = EJ; j = J0-PV; zj = ZJE-RR; K = (e3-.200, .130)
        def barra(a, c, h0, h1, x0=.010, x1=.060):
            A, C = V((0, *a)), V((0, *c)); t = (C-A).normalized(); w = V((0, -t.z, t.y)); L_ = (C-A).length; P.loft([[V((s*x, 0, 0))+A+t*l+w*k for x, k in ((XB+x0, -g/2), (XB+x1, -g/2), (XB+x1, g/2), (XB+x0, g/2))] for l, g in ((.07, h0), (L_-.07, h1))], 'biela')
            if d2: P.loft([[V((s*x, 0, 0))+A+t*l+w*k for x, k in ((XB+x1-.004, -g/2), (XB+x1+.0015, -g/2), (XB+x1+.0015, g/2), (XB+x1-.004, g/2))] for l, g in ((.16, h0*.56), (L_-.16, h1*.56))], 'canal')
        def ojo(q, r, tapa, x0=0., x1=.070, sale=.045): c = V((0, *q)); P.lathe(V((s*(XB+x0), 0, 0))+c, X, [(r, 0), (r, x1-x0)], n, 'biela'); P.lathe(V((s*(XB+x1), 0, 0))+c, X, [(tapa, 0), (tapa*1.02, sale*.5), (tapa*.80, sale*.88), (tapa*.4, sale), (0, sale)] if d1 else [(tapa, 0), (tapa*.85, sale), (0, sale)], n, 'tapa')
        barra((e1, 0), (e2, 0), .100, .100); barra((e2, 0), (e3, 0), .110, .150); barra((j, zj), K, .130, .115); ojo((e1, 0), .092, .068); ojo((e2, 0), .098, .070); ojo((e3, 0), .098, .070); ojo((j, zj), .115, .088, 0, .075, .055)
        P.prism([(e3+.075, -.045), (e3+.070, .050), (K[0]+.085, .175), (K[0], .220), (K[0]-.080, .170), (K[0]-.16, .04), (K[0]-.16, -.065), (e3-.05, -.085), (e3+.03, -.085)], 'x', *b.par(s*(XB+.004), s*(XB+.040)), 'biela', .006 if d1 else 0); P.lathe((s*(XB+.030), *K), X, [(.080, 0), (.080, .040), (.050, .044), (.042, .060), (0, .062)], n, 'biela')
        if d2: P.box((s*(XB+.002), j-.155, zj-.105), (s*(XB+.066), j+.02, zj+.105), 'biela', .02 if d1 else 0); P.box((s*(XB+.004), e2+.075, -.062), (s*(XB+.072), e2+.165, .062), 'biela', .012 if d1 else 0); P.lathe((s*(XB+.070), e2+.125, 0), X, [(.034, 0), (.034, .016), (.018, .02), (.018, .034), (0, .036)], 8, 'tapa')
    return f
def mas(o, T):
    """los capos, los falsos ejes y las bielas de los dos grupos"""
    lv = T.lv; c = m.malla_casco(CAPO[lv], 'Capo_1'); c2 = T.copia('Capo_2', c); T.cascos.append(c); fe = T.pieza('Falso_eje_1', falso); fe2 = T.copia('Falso_eje_2', fe); bi = {s: T.pieza('Acople_izq_1' if s > 0 else 'Acople_der_1', bielas(s)) for s in (1, -1)}; bi2 = {s: T.copia('Acople_der_2' if s > 0 else 'Acople_izq_2', bi[s]) for s in (1, -1)}
    for g, B, q, f, R in ((1, T.bogies[0], c, fe, bi), (-1, T.bogies[1], c2, fe2, bi2)):
        q.parent = f.parent = B; f.location = (0, J0-PV, ZJE-RR); T.ejes.append((f, g, 'Ruedas_avance'))
        for s, k in R.items(): k.parent = B; fr = [(t, tuple(Matrix.Rotation(g*2*pi*(t-1)/30, 3, 'X')@mani(s))) for t in range(1, 32)]; k.location = fr[0][1]; T.anima.append((k, 'Ruedas_avance', 'location', fr))
PANT = pt.Rombo(ab=.42, l1=1.30, l2=1.64, za=.30, w0=.50, w1=.49, w2=.47, col='panto', base=.88, ais=.13, plegado=4, rais=.07, tubo=1.1)
BO = [NS(fn=grupo, y=-PIV/2, ejes=EJ, r=RR, giro=False, eje=eje), NS(fn=grupo, y=PIV/2, ejes=EJ, r=RR, giro=True, eje=eje)]
U = m.Maquina('SBB_DE66', 'modelos/locomotoras/sbb_de66', AQUI+'/salida', H, L, W, ZT, BO, dibuja, afila=afila, mas=mas, pantos=[NS(tipo=PANT, d=L/2, z=3.70, giro=False, alzado=True)], ze=1.04)
DATOS = dict(id='sbb_de66', nombre='SBB De 6/6 «Seetalkrokodil»', tipo='electrica', potencia_kw=850, esfuerzo_arranque_kn=170, velocidad_max_kmh=50, masa_t=73, longitud_m=L, distancia_pivotes_m=PIV, apoyos_grupo_m=[-EJ[0], -EJ[2]], radio_rueda_m=RR, precio_compra=900000, alquiler_mensual=12000, mantenimiento_km=2.6, notas='El «cocodrilo del Seetal»: tres máquinas de 1926 para el tren de mercancías de la línea de Lucerna a Lenzburg, que va pegada a la carretera. Es la 15301 como se conserva en Hochdorf, roja y con los pasamanos amarillos. Cada grupo motor gira entero, con su capó, sus topes y sus bielas, y la caja se apoya en los dos: apoyos_grupo_m se explica en el contrato de los modelos. La longitud es con los topes que lleva ahora; al principio medía 14,00 m. Longitud, pivotes, rueda, masa, potencia y velocidad, publicados. El esfuerzo de arranque no se ha encontrado: es el que da su masa con una adherencia del 24 %. En el juego rueda por vía ibérica, así que las ruedas y las bielas van más separadas que las de verdad. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'trasera': ((7.4, L/2+6.0, 2.5), (.3, L/2-4.6, 1.7), 40, (1500, 900)), 'derecha': ((-8.0, -L/2-3.8, 2.9), (-.3, -L/2+5.0, 1.6), 40, (1500, 900))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/sbb_de66', DATOS, VISTAS, 80, cabinas=2)
