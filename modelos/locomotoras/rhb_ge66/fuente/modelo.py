"""Locomotora Ge 6/6 I 414 del Ferrocarril Rético (RhB), el «cocodrilo rético», como circula en los trenes históricos: datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, frente 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas de varias fotos de los dos extremos, ajustadas a la vez (error medio de 3,5 px), con las cotas publicadas: largo, ancho, rueda y empate de cada grupo.
Los dos extremos son iguales girados media vuelta, asi que cada costado se describe una sola vez, con d desde el extremo que queda a su izquierda (el 1 en el costado izquierdo y el 2 en el derecho).
Cada grupo motor gira entero: el capo, la plataforma, los faros y el quitanieves van con el bogie, y la caja se apoya en los dos pivotes."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
from mathutils import Matrix
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, RR, W = 13.300, 6.600, .535, 1.347
E1 = L/2; PV = E1-PIV/2; EJ = tuple(a-PV for a in (1.475, 3.475, 4.750))        # pivote del grupo de delante y sus tres ejes, respecto a el
C0, C1, C2 = 3.314, 3.830, 4.630; W1, WF = 1.280, .930                    # frente de la cabina, principio de su parte recta y junta con el cuarto de maquinas; semianchos de la cabina y de su frente
ZB, ZC, ZA, ZT = 1.125, 3.143, 2.915, 3.311                                 # canto de abajo, alero de la cabina, arranque del chaflan del centro y cumbre
HN, HR_, H0, HJ, H1 = .875, .900, .610, 1.700, 3.240; ZP, ZS = 1.200, 2.030      # capo: semianchos de la punta y de atras, frente, junta y final; piso de la plataforma; junta de la tapa de la punta
J0, ZJE, RM = 2.465, .785, .180                                           # falso eje y radio de las manivelas
MAR, NEG, AMA = '#865424', '#232322', '#e8b300'
KB = [(W, ZB), (W, ZA), (1.235, 3.170), (1.205, 3.212), (1.150, 3.232), (.900, 3.258), (.500, 3.290), (0, ZT)]
KC = [(W1, ZB), (W1, ZC), (1.262, 3.180), (1.205, 3.206), (1.150, 3.224), (.930, 3.250), (.500, 3.288), (0, ZT)]
KN = [(HN, 1.235), (.853, 2.140), (.840, 2.195), (.800, 2.240), (.728, 2.272), (.450, 2.312), (0, 2.334)]
KR = [(HR_, 1.235), (.893, 2.170), (.880, 2.245), (.845, 2.308), (.780, 2.350), (.450, 2.386), (0, 2.402)]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def redondo(q, r, n):
    """figura cerrada con las esquinas redondas"""
    a = tuple((np.array(q[-1])+q[0])/2); return m.arco([a]+list(q)+[a], [0]+[r]*len(q)+[0], n)[:-1]
def afila(d): e = max(C1-d, C1-(L-d), 0); return max(1-e*(W1-WF)/(C1-C0-.025)/W1, WF/W1)
# ================= FRENTES =================
def pinta(X, D_, Z, A): return np.broadcast_to(m.rgb(MAR), X.shape+(3,)).copy(), np.full(X.shape, .30, np.float32), None
def pinta_n(X, D_, Z, A):
    c, q, _ = pinta(X, D_, Z, A); t = lambda x, z: np.hypot(((x+.045) % .09)-.045, z); return c, q, np.clip(1.6-t(X, Z-1.262)*260, 0, 1).astype(np.float32)
LUZ = redondo([(.093, 2.573), (.799, 2.573), (.799, 3.132), (.093, 3.132)], .06, 4)
FA = m.Frente([(WF, 1.235), (WF, 3.150), (.900, 3.180), (.500, 3.225), (0, 3.250)], C0+.025, lambda x, z: C0+.0*np.asarray(x, float), radio=((.018, .020), (.012, .012)), regiones=dict(luna=LUZ), pintura=pinta, paso=.2, zc=2.7)
FC = m.Frente(KN, 1.000, lambda x, z: H0+.030*(np.asarray(x, float)/HN)**2, radio=((.150, .165), (.150, .185)), pintura=pinta_n, relieve=[([(0, ZS+.019), (HN, ZS+.019)], False, 3), ([(0, ZS-.019), (HN, ZS-.019)], False, 3), ([(0, 1.258), (.415, 1.258), (.415, 1.943), (0, 1.943)], False, 3), ([(0, 1.287), (.382, 1.287), (.382, 1.917), (0, 1.917)], False, 2)], paso=.11, zc=1.8)
# ================= TEXTURA =================
PUE, LUP, VEN, LUV = (3.345, 3.790, 1.250, 3.110), (3.420, 3.700, 2.320, 3.010), (4.030, 4.440, 2.200, 2.995), (4.056, 4.425, 2.237, 2.978)      # extremo de la izquierda: puerta de la pared inclinada, su luna y la ventana de la parte recta
LUQ, PUR, LUR = (3.420, 3.670, 2.315, 3.004), (3.935, 4.510, 1.150, 3.050), (4.040, 4.420, 2.199, 2.986)                      # extremo de la derecha: ventana de la pared inclinada, y puerta de la parte recta con su luna
OPA = (4.885, 5.211, 2.215, 2.763); REJ = ((5.499, 6.370), (6.539, 7.422)); FIL = ((1.222, 1.573), (1.616, 1.973), (2.016, 2.370))      # ventanas opacas y rejas del cuarto de maquinas, en tres filas
G1 = redondo([(1.860, 1.370), (2.040, 1.370), (2.135, 1.500), (2.135, 1.820), (1.860, 1.820)], .012, 1); G2 = redondo([(2.870, 1.370), (3.110, 1.370), (3.110, 1.820), (2.790, 1.820), (2.790, 1.500)], .012, 1)      # rejillas de abajo del capo: lado de las lamas
M1 = redondo([(1.822, 1.362), (1.990, 1.362), (2.083, 1.480), (2.083, 1.792), (1.822, 1.792)], .012, 1); M2 = redondo([(2.935, 1.362), (3.113, 1.362), (3.113, 1.792), (2.846, 1.792), (2.846, 1.480)], .012, 1)      # y lado de la malla
SUP = ((1.904, 2.149), (2.193, 2.439), (2.551, 2.795), (2.843, 3.080)); TRA = (.781, 1.544, 1.293, 1.921)      # rejillas de arriba, y trampilla de la punta
def malla_(A, q, celda=(.046, .024), col='#5b3d28', fondo='#1c120c'):
    """chapa desplegada: rombos finos sobre fondo oscuro"""
    (a, c), (z0, z1) = [(min(v), max(v)) for v in zip(*q)]; A.poli(q, fondo, r=.8, h=-1.2); Q, k = A.mascara(q)
    if not k.size: return
    zz, aa_ = np.mgrid[Q[0], Q[1]].astype(np.float32); d, z = aa_/A.K+A.a0, A.z1-zz/A.K; u_, v_ = d/celda[0], z/celda[1]; t = np.minimum(np.abs((u_+v_+.5) % 1-.5), np.abs((u_-v_+.5) % 1-.5)); w = np.clip((.20-t)*7, 0, 1)*k; A.c[Q] = h.mix(A.c[Q], m.rgb(col), w); A.H[Q] += w*1.1; A.r[Q] = A.r[Q]*(1-w)+.5*w
def lado(A, i):
    A.rect(0, L, ZB-.02, 3.20, MAR, r=.30)
    f = (lambda d: d) if i == 0 else (lambda d: L-d)
    def en(g): return g
    def dib(g):
        caja = lambda a, c, z0, z1, v=-1., w=2: A.linea([(g(a), z0), (g(c), z0), (g(c), z1), (g(a), z1)], w, v, True); raya = lambda a, z0, c, z1, w=2, v=-1.: A.linea([(g(a), z0), (g(c), z1)], w, v); rem = lambda a, z0, c, z1, s=.09, v=1.: A.remaches((g(a), z0), (g(c), z1), s, 2, v); return caja, raya, rem
    # ---- extremo de la izquierda del costado
    caja, raya, rem = dib(f); a, c, z0, z1 = PUE; caja(a, c, z0, z1, -1.3, 3); caja(a+.05, c-.06, z0+.05, 2.06, -.8, 2); raya(a, 2.155, c, 2.155, 2, .8); rem(C1+.03, 1.20, C1+.03, 3.08, .11); rem(C2-.03, 1.18, C2-.03, 3.10, .13); raya(C1, 2.13, C2, 2.13, 3, -1.); raya(C1, 2.19, C2, 2.19, 2, -.5); caja(3.955, 4.51, 1.32, 2.06, -.5, 2); raya(C1, 1.20, C2, 1.20, 1, -.6); A.chorro(*sorted((f(4.03), f(4.44))), 2.19, .4, .10)
    # ---- extremo de la derecha
    e = lambda d: f(L-d); caja, raya, rem = dib(e); a, c, z0, z1 = PUR; caja(a, c, z0, z1, -1.4, 3); caja(a+.045, c-.045, 1.235, 1.92, -.9, 2); raya(a+.02, 2.155, c-.02, 2.155, 2, .8); rem(c+.045, 1.18, c+.045, 3.08, .14); raya(C0+.05, 2.165, C1, 2.165, 3, -1.); raya(C0+.05, 1.20, C1, 1.20, 1, -.5); rem(3.80, 1.2, 3.80, 3.08, .12); rem(C0+.06, 1.25, C0+.06, 3.10, .2); [A.remaches((e(3.45), z), (e(3.75), z), .15, 2, .8) for z in (1.35, 1.62, 1.90)]
    # ---- cuarto de maquinas
    caja, raya, rem = dib(f); raya(C2, 2.165, 5.426, 2.165, 3, -1.); raya(7.458, 2.165, L-C2, 2.165, 3, -1.); raya(C2, ZA, L-C2, ZA, 3, -1.)
    for d in (4.66, 5.35, 7.52, 8.64): raya(d, ZB, d, ZA, 2, -.9)
    for d in (4.700, 5.310, 7.560, 8.600): rem(d, 1.18, d, 2.88, .19)
    rem(4.72, ZA-.035, 8.58, ZA-.035, .22); rem(4.72, 1.165, 5.35, 1.165, .16); rem(7.55, 1.165, 8.58, 1.165, .16); rem(4.72, 1.98, 5.3, 1.98, .19); raya(C2, 1.205, 5.42, 1.205, 1, -.5); raya(7.46, 1.205, L-C2, 1.205, 1, -.5)
    for a, c in ((5.559, 6.346), (6.552, 7.337)): caja(a, c, 2.445, 2.830, -.9, 2)
    A.rect(*sorted((f(5.426), f(7.458))), 1.115, 2.415, '#7b4d21', r=.34); caja(5.426, 7.458, 1.115, 2.415, -1.2, 3); raya(6.445, 1.115, 6.445, 2.415, 3, -1.2)
    for a, c in REJ:
        for z0, z1 in FIL: malla_(A, redondo([(f(a), z0), (f(c), z0), (f(c), z1), (f(a), z1)], .012, 1)); A.chorro(*sorted((f(a), f(c))), z0, .06, .3)
    for d in (4.665, 5.86, 7.44, 8.635): raya(d-.03, ZA, d-.03, 3.19, 2, -1.); raya(d+.03, ZA, d+.03, 3.19, 2, -1.); rem(d-.045, ZA+.03, d-.045, 3.15, .07); rem(d+.045, ZA+.03, d+.045, 3.15, .07)
    # ---- capo: va en d de 0 a 3,24 de cada costado; las lamas a la izquierda y la malla a la derecha
    caja, raya, rem = dib(lambda d: d); raya(HJ, 1.235, HJ, 2.36, 3, -1.3); rem(HJ+.035, 1.28, HJ+.035, 2.12, .10); rem(H1-.035, 1.28, H1-.035, 2.12, .10); rem(HJ+.05, 1.262, H1-.05, 1.262, .12); rem(1.02, 1.262, HJ-.05, 1.262, .13); raya(.70, 1.90, HJ, 1.90, 1, -.0)
    if i == 0:
        raya(HJ, 1.900, H1, 1.900, 3, -1.2); raya(HJ, 2.19, H1, 2.19, 2, -.7); [A.poli(q, '#4a2712', r=.6, h=-.6) for q in (G1, G2)]; [A.rect(a, c, 1.975, 2.170, '#6b3818', h=-.3) for a, c in SUP]; [caja(a-.02, c+.02, 1.955, 2.185, .5, 2) for a, c in SUP]
        for q in (G1, G2): A.linea(redondo([(a+(.02 if a > np.mean([v[0] for v in q]) else -.02), z+(.02 if z > 1.6 else -.02)) for a, z in q], .01, 1), 2, .7, True)
    else:
        raya(HJ, 1.884, H1, 1.884, 3, -1.2); raya(HJ, 2.19, H1, 2.19, 2, -.7); [malla_(A, q, (.030, .017), '#4d3524', '#150e0a') for q in (M1, M2)]; [A.linea(q, 4, 1., True) for q in (M1, M2)]; [rem(a, 1.345, c, 1.345, .06) for a, c in ((1.80, 2.0), (2.93, 3.13))]; [rem(d, 1.36, d, 1.80, .073) for d in (1.800, 2.108, 2.822, 3.136)]
        a, c, z0, z1 = TRA; caja(a, c, z0, z1, -1.4, 3); caja(a-.02, c+.02, z0-.02, z1+.02, .7, 2); caja(a+.02, c-.02, z0+.02, z1-.02, -.5, 1); raya((a+c)/2, z0, (a+c)/2, z1, 2, -1.1)
    for a, c in ((1.90, 2.10), (2.85, 3.08)): A.chorro(a, c, 1.37, .10, .22)
def techo(A):
    A.rect(0, L, -3, 0, '#77746e', r=.55); [A.linea([(d, 0), (d, -1.9)], 3, -1.) for d in (C2, L-C2, C1, L-C1, 5.86, 7.44)]; A.rect(0, C2, -1.9, 0, '#7f7c76', r=.5); A.rect(L-C2, L, -1.9, 0, '#7f7c76', r=.5); [A.remaches((d+k, -.1), (d+k, -1.25), .08, 2, .8) for d in (C2, L-C2) for k in (-.04, .04)]
    A.rect(0, 1.000, -3, 0, MAR, r=.30); A.rect(1.0, H1, -3, 0, MAR, r=.30); A.rect(L-1, L, -3, 0, MAR, r=.30); A.linea([(HJ, 0), (HJ, -1.4)], 3, -1.3); A.remaches((HJ+.05, -.05), (HJ+.05, -1.1), .10, 2, .8)
def placa(t, an):
    """placa negra con cifras de latón, de palo grueso y remate fino"""
    def f(im, D, e):
        w, hh = im.size; q = max(2, int(hh*.03)); D.rectangle((q, q, w-q, hh-q), outline=(70, 66, 58), width=q); h.texto(im, w/2, hh*.86, t, hh*.735, '#e3c48c', an=an, b='Serif-Bold', centro=True)
    return f
def fabrica(im, D, e):
    w, hh = im.size; D.rectangle((3, 3, w-4, hh-4), outline=(150, 140, 120), width=2)
    for y, t, k, c in ((.17, 'A.G. BROWN BOVERI & Cie', .095, 1), (.27, 'BADEN', .060, 1), (.41, 'SCHWEIZERISCHE LOKOMOTIV & MASCHINENFABRIK', .062, 1), (.57, 'WINTERTHUR', .110, 1), (.72, 'MASCHINENFABRIK OERLIKON', .062, 1), (.84, 'OERLIKON', .058, 1)): h.texto(im, w/2, hh*y, t, hh*k, '#d9d2c2', an=.80 if len(t) > 40 else 1., b='Sans-Bold', centro=True)
    for x in (.09, .91):
        for y in (.255, .545): D.line((w*(x-.04), hh*y, w*(x+.04), hh*y), fill=(150, 140, 120), width=2)
def datos(im, D, e):
    w, hh = im.size; T = lambda x, y, t, k, b='Sans-Bold', an=.90: h.texto(im, w*x, hh*y, t, hh*k, '#f1ede4', an=an, b=b); T(.01, .35, 'Ge', .32); T(.165, .22, '6', .17); T(.192, .34, '/', .26); T(.212, .36, '6', .17); T(.262, .35, 'I', .32); D.line((w*.30, hh*.39, w*.96, hh*.39), fill=(241, 237, 228), width=3); D.rectangle((w*.01, hh*.47, w*.165, hh*.76), outline=(241, 237, 228), width=3); T(.030, .71, '66 t', .19); T(.200, .72, 'Br.G 60 t', .22, an=.86); T(.555, .72, 'H 2×24 t', .22, an=.86); D.ellipse((w*.885, hh*.46, w*.885+hh*.31, hh*.77), outline=(241, 237, 228), width=3); T(.900, .67, '80', .13); T(.02, .96, '–13,20 m–', .14); T(.36, .96, 'R¹ 05 12 86', .14); T(.70, .96, 'R¹ 09 03 07', .14)
ROT = {'num': (.400, .215, '#161616', 640, placa('414', .98)), 'nuf': (.410, .205, '#161616', 680, placa('414', 1.02)), 'rhb': (.415, .205, '#161616', 640, placa('Rh.B.', .84)), 'fab': (.555, .280, '#191817', 1000, fabrica), 'dat': (.830, .235, MAR, 520, datos)}
H = h.Hoja('T_RHB_GE66', AQUI+'/salida', L, (1.10, 3.20), dict(caja=(MAR, .32, 0), marron=(MAR, .32, 0), marron_o=('#4a2712', .6, 0), marron_c=('#935f2c', .30, 0), techo=('#7c7973', .5, 0), visera=('#85827b', .5, .05), alero=('#4b3a2c', .7, 0), sombra=('#130e0b', .85, 0), marco=(NEG, .5, .05), pisa=('#4b4c4b', .7, .15), panza=('#222221', .75, .05), bogie=('#3a3835', .62, .15), rueda=('#3b3936', .6, .3), bajos=('#32312f', .65, .15), cofre=('#2f2f2f', .5, .1), tope=('#3c3b39', .5, .3), pala=('#343433', .62, .12), tabla=('#3a332c', .85, 0), biela=('#8d8980', .36, .75), contra=('#8b877d', .42, .55), canal=('#26241f', .6, .3), tapa=('#1d1e20', .30, .35), laton=('#a5843a', .3, .85), laton_o=('#6b5530', .5, .6), plata=('#b9bcbd', .35, .6), roja=('#b7351d', .4, 0), barra_a=(AMA, .35, 0), panto=('#b9bab7', .45, .35), viga_t=('#c3c4c1', .5, .15), ais=('#3f1f1b', .28, 0), aisv=('#2c463a', .25, 0), bus=('#a0402c', .4, .2), opaca=('#dfe3e4', .5, 0), interior=('#b1b4b0', .7, 0), manguera=('#2a2826', .75, 0), cable=('#1c1c1c', .7, 0)), 'caja', lado, techo, semitecho=1.75, c_techo='techo', frentes=dict(cab=(FA, 220), capo=(FC, 330)), rotulos=ROT, mugre=.45, mugre_techo=.8)
m.preparar(H); tex = m.tex
# ================= CAJA =================
def vn(q, r=.05, **k): a, c, z0, z1 = q; return ventana(a, c, z0, z1, r, **{**dict(marco='marron', ancho=.024, alto=.010, hondo=.012), **k})
esp = lambda q: (L-q[1], L-q[0], *q[2:])
goma = dict(marco='cable', ancho=.012)
op = vn(OPA, .045, clase='ciega', marco='cable', ancho=.012, hondo=.010, alto=.008); op2 = vn(esp(OPA), .045, clase='ciega', marco='cable', ancho=.012, hondo=.010, alto=.008)
CAJ = m.Cuerpo(KB, C2, L-C2, 3.169, None, [[], []], fondo='panza', tapas=('marron', 'marron'))
CAB = [m.Cuerpo(KC, C1, C2, ZC, None, [[vn(LUV)], [vn(LUR, .035)]], forros=((C1, C2, 1.5, 3.1),), fondo='panza'), m.Cuerpo(KC, L-C2, L-C1, ZC, None, [[vn(esp(LUR), .035)], [vn(esp(LUV))]], forros=((L-C2, L-C1, 1.5, 3.1),), fondo='panza')]
PUN = [m.Cuerpo(KC, C0+.025, C1, ZC, None, [[vn(LUP, .035, **goma)], [vn(LUQ, .035, **goma)]], forros=((0, L, 1.5, 3.1),), fondo='panza', techo=False), m.Cuerpo(KC, L-C1, L-C0-.025, ZC, None, [[vn(esp(LUQ), .035, **goma)], [vn(esp(LUP), .035, **goma)]], forros=((0, L, 1.5, 3.1),), fondo='panza', techo=False)]
corte = lambda x: C1-(W1-x)/(W1-WF)*(C1-C0-.025)                       # donde la pared inclinada corta el techo
D0 = 2.420                                                                # borde de la visera
semi = lambda d: float(np.interp(d, (D0, C1), (1.145, 1.268)))
def alt(d, u_): return float(np.interp(u_, (0, .39, .73, .92, 1), (3.311, 3.288, 3.252, 3.232, 3.222)))-(.010 if d < D0+.01 else 0)
def tejado(o, i):
    """lo que falta del extremo: la chapa de las paredes inclinadas por encima del alero y el techo, que sigue en visera sobre el capo"""
    C, P, Y = o.C, o.P, o.Y; g = (W1-WF)/(C1-C0-.025); du = (lambda d: L-d) if i else (lambda d: d)
    for s in (1, -1):
        k = (0 if s > 0 else 1) if i == 0 else (1 if s > 0 else 0); n_ = V((s, -g, 0)).normalized(); q = [(corte(x), x, z-.012) for x, z in KC[1:6]]
        for (da, xa, za), (dc, xc, zc) in zip(q, q[1:]): w = [(da, xa, ZC), (dc, xc, ZC), (dc, xc, zc)]+([(da, xa, za)] if za > ZC+1e-5 else []); C.cara([(s*x, Y(d), z) for d, x, z in w], [n_]*len(w), [tex.uv_lado(du(d), min(z, 3.19), k) for d, _, z in w])
    U_ = (-1, -.92, -.73, -.39, 0, .39, .73, .92, 1) if o.d1 else (-1, -.73, 0, .73, 1); D_ = (D0, 3.10, C1+.012)
    for d0, d1 in zip(D_, D_[1:]):
        for a, c in zip(U_, U_[1:]):
            q = [(a*semi(d0), d0, alt(d0, abs(a))), (c*semi(d0), d0, alt(d0, abs(c))), (c*semi(d1), d1, alt(d1, abs(c))), (a*semi(d1), d1, alt(d1, abs(a)))]; v = V((q[0][2]-q[1][2], 0, q[1][0]-q[0][0])).normalized(); C.cara([(x, Y(d), z+.003) for x, d, z in q], [v]*4, [tex.uv_techo(du(3.4+(d-D0)*.3), abs(x)) for x, d, _ in q]); m.lamina(P, [(x, Y(d), z-.030) for x, d, z in q], 'alero', -v)
    q = [(a*semi(D0), Y(D0), alt(D0, abs(a))) for a in U_]
    for a, c in zip(q, q[1:]): m.lamina(P, [V(a)-V((0, 0, .032)), V(c)-V((0, 0, .032)), V(c)+V((0, 0, .004)), V(a)+V((0, 0, .004))], 'visera', (0, -1, 0))
    for s in (1, -1): m.lamina(P, [(s*semi(D0), Y(D0), alt(D0, 1)-.032), (s*semi(C1+.012), Y(C1+.012), alt(4, 1)-.032), (s*semi(C1+.012), Y(C1+.012), alt(4, 1)+.004), (s*semi(D0), Y(D0), alt(D0, 1)+.004)], 'visera', (s, 0, 0))
def punta(o, i):
    """un extremo de la caja: frente, techo con su visera, luz alta, moldura del capo y lo que se ve de la cabina"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; y = Y(C0); n = 24 if d1 else 12 if d2 else 6
    with o.recto(True):
        m.pon_frente(o, FA, dict(luna=dict(marco='cable', ancho=.018, hondo=.006, alto=.012)), 'cab', 0, 3.2); tejado(o, i)
        # ---- moldura que abraza el capo
        for k0, k1, col in ((.012, .055, 'marron'),):
            q = [(HR_+.035, 1.24), (.930, 2.20), (.912, 2.29), (.868, 2.355), (.790, 2.395), (.450, 2.434), (0, 2.450)]; q = q if d2 else [q[j] for j in (0, 2, 4, 6)]; q = q+[(-x, z) for x, z in q[-2::-1]]
            for (a, za), (c, zc) in zip(q, q[1:]): v = V((za-zc, 0, a-c)).normalized(); v = v if v.x*(a+c)+v.z*.3 > 0 else -v; m.lamina(P, [V((a, Y(3.250), za)), V((c, Y(3.250), zc)), V((c, y, zc)), V((a, y, za))], col, v); m.lamina(P, [V((a, Y(3.250), za)), V((c, Y(3.250), zc)), V((c, Y(3.250), zc))-v*.030, V((a, Y(3.250), za))-v*.030], 'marron_o', (0, -1, 0)); m.lamina(P, [V((a, Y(3.250), za))-v*.030, V((c, Y(3.250), zc))-v*.030, V((c, y, zc))-v*.030, V((a, y, za))-v*.030], 'sombra', -v)
        # ---- luz roja alta, colgada del centro de la visera
        P.lathe((0, y-.010, 2.965), (0, -1, 0), [(.060, 0), (.092, .015), (.100, .06), (.112, .065), (.112, .090), (.098, .094)] if d1 else [(.09, 0), (.112, .09)], n, 'cofre', False); P.lathe((0, y-.010, 2.965), (0, -1, 0), [(.099, .080), (.06, .094), (0, .10)] if d1 else [(.10, .088), (0, .098)], n, 'optroja' if 'optroja' in h.PAL else 'roja')
        if d2:
            P.box((-.040, y-.018, 2.50), (.040, y+.002, 3.24), 'marron', 0); P.prism([(y, 3.02), (y, 3.22), (y-.03, 3.22), (y-.06, 3.06)], 'x', -.030, .030, 'cofre', 0); A = np.radians(np.linspace(20, 160, 7 if d1 else 4)); q = [(.120*cos(a), 2.965+.120*sin(a)) for a in A]
            for (a, za), (c, zc) in zip(q, q[1:]): v = V(((za+zc)/2-2.965, 0, 0)); w = V(((a+c)/2, 0, (za+zc)/2-2.965)); m.lamina(P, [(a, y-.09, za), (c, y-.09, zc), (c, y-.165, zc), (a, y-.165, za)], 'cofre', w); m.lamina(P, [(a, y-.09, za-.004), (c, y-.09, zc-.004), (c, y-.165, zc-.004), (a, y-.165, za-.004)], 'cofre', -w)
            p.limpia(o, FA, 0, (.52, 2.55), (.30, 2.84), .46, 38, 'cable', .030)
            for s in (1, -1):
                [P.box((s*(x-.022), y-.010, z-.022), (s*(x+.022), y+.002, z+.022), 'marron', 0) for x in (.25, .62) for z in (3.158,)]
                P.box((s*.86, y-.006, 2.20), (s*.905, y+.002, 3.16), 'marron', 0)
    if d2: m.cabina(o, C0+.10, C2-.05, 1.50, w=W1-.07, zc=3.15, kt=.74, dt=.28, asientos=())
# ================= COSTADOS, TECHO Y BAJOS =================
def costado_(o, i, s):
    """lo que sobresale en un costado. d: desde el extremo que queda a su izquierda"""
    P = o.P; d1, d2 = o.d1, o.d2; f = (lambda d: d) if s > 0 else (lambda d: L-d); X = (s, 0, 0); n = 8 if d1 else 5 if d2 else 3
    S = lambda d, z, k=0.: V((s*(float(np.interp(z, [q[1] for q in KB], [q[0] for q in KB]))+k), o.Y(f(d)), z)); K = lambda d, z, k=0.: V((s*(W1+k), o.Y(f(d)), z)); r = lambda k, d, z, e=.004, T=S: p.rotulo(P, k, T(d, z, e), (0, s, 0), (0, 0, 1), X)
    def caja(T, a, c, z0, z1, k, col, bev=0., k0=0.): u_, v_ = T(a, z0, k0), T(c, z1, k); P.box([min(q) for q in zip(u_, v_)], [max(q) for q in zip(u_, v_)], col, bev)
    # ---- ventanas opacas y tapa: la chapa blanca va detras del marco
    for a, c, z0, z1 in (OPA, esp(OPA)):
        caja(S, a, c, z0, z1, .004, 'opaca')
        if d2: m.marco(P, m.rr((a, z0), (c, z1), .045, 3 if d1 else 1), lambda d, z, k=0.: S(d, z, k), -.002, .012, -.002, .012, 'cable'); m.marco(P, m.rr((a-.036, z0-.012), (c+.036, z1+.055), .04, 3 if d1 else 1), lambda d, z, k=0.: S(d, z, k), -.022, .0, -.002, .014, 'marron'); caja(S, a-.052, c+.052, z1+.060, z1+.075, .030, 'marron')
    p.placa(o, 'rhb', S(5.048, 1.676), (0, s, 0), (0, 0, 1), X, .012, 'cofre', .006); p.placa(o, 'num', S(8.253, 1.661), (0, s, 0), (0, 0, 1), X, .012, 'cofre', .006); p.placa(o, 'fab', K(4.252, 1.716), (0, s, 0), (0, 0, 1), X, .008, 'cofre', .004); r('dat', 8.160, 1.330)
    # ---- barandillas amarillas y bajantes
    q = [K(3.250, 2.240, .025), K(3.250, 1.480, .025), K(3.350, 1.330, .025), K(3.350, 1.215, .025)]; P.tube([V((v.x, v.y, v.z)) for v in q], .019, n, 'barra_a', bend=.06); P.lathe(q[0], (0, 0, 1), [(.019, 0), (.024, .008), (.018, .024), (0, .028)], n, 'barra_a')
    P.cyl(K(3.862, 1.150, .035), K(3.862, 2.440, .035), .018, n, 'barra_a'); P.tube([K(3.862, 2.440, .035), K(3.862, 3.06, .035), K(3.850, 3.135, .025), K(3.80, 3.185, -.03)], .015, n, 'marron', bend=.05)
    for d in (3.900, 4.540): P.tube([K(L-d, 1.150, .005), K(L-d, 1.185, .045), K(L-d, 2.405, .045), K(L-d, 2.440, .005)], .018, n, 'barra_a', bend=.03)
    P.tube([K(L-3.862, 2.44, .030), K(L-3.862, 3.06, .030), K(L-3.850, 3.135, .020), K(L-3.80, 3.185, -.03)], .015, n, 'marron', bend=.05)
    if not d2: return
    # ---- extremo de la izquierda: ventana con su canalon, manecilla de la puerta y goznes
    P.tube([K(4.00, 2.99, .012), K(4.03, 3.030, .014), K(4.44, 3.030, .014), K(4.47, 2.99, .012)], .010, n, 'marron', bend=.03); caja(K, 4.045, 4.435, 2.200, 2.222, .024, 'marron'); caja(K, 4.075, 4.41, 2.335, 2.350, -.004, 'plata', 0, -.012)
    ob = lambda d, z, k=0.: (lambda w, nn: V((s*(w+nn.x*k), o.Y(f(d))+(nn.y*k if s > 0 else -nn.y*k), z)))(W1*afila(d), V((1, -(W1-WF)/(C1-C0-.025), 0)).normalized())
    P.box(ob(3.735, 2.02, .012)-V((.016, .016, .06)), ob(3.735, 2.02, .012)+V((.016, .016, .06)), 'cofre', 0); P.cyl(ob(3.735, 2.08, .0), ob(3.735, 2.08, .05), .010, n, 'cofre'); P.tube([ob(3.735, 2.08, .05), ob(3.665, 2.075, .055)], .009, n, 'cofre')
    # ---- extremo de la derecha: puerta con su canalon, tirador y goznes
    P.tube([K(L-3.90, 3.03, .012), K(L-3.95, 3.075, .014), K(L-4.50, 3.075, .014), K(L-4.55, 3.03, .012)], .010, n, 'marron', bend=.03); caja(K, L-4.12, L-4.09, 1.93, 2.10, .012, 'cofre'); P.cyl(K(L-4.105, 2.05, 0), K(L-4.105, 2.05, .055), .010, n, 'cofre'); P.tube([K(L-4.105, 2.05, .055), K(L-4.19, 2.045, .058)], .009, n, 'cofre'); caja(K, L-4.42, L-4.04, 2.335, 2.350, -.004, 'plata', 0, -.012); caja(K, L-4.475, L-3.970, 1.205, 1.228, .022, 'marron_c'); caja(K, L-4.475, L-3.970, 1.925, 1.945, .010, 'marron_c')
    # ---- rejas: bastidores y travesanos, trampillas de arriba con sus goznes, tapajuntas del chaflan
    for d in (5.426+.034, 6.396, 6.496, 7.458-.018): caja(S, d-.020, d+.020, 1.118, 2.412, .014, 'marron')
    for z in (1.150, 1.594, 1.994, 2.394): caja(S, 5.43, 7.455, z-.020, z+.020, .017, 'marron')
    caja(S, 5.40, 7.48, 2.412, 2.432, .034, 'marron')
    for a, c in ((5.559, 6.346), (6.552, 7.337)):
        for d in np.linspace(a+.10, c-.10, 3): caja(S, d-.024, d+.024, 2.800, 2.862, .012, 'marron'); P.cyl(S(d-.03, 2.835, .014), S(d+.03, 2.835, .014), .009, 6 if d1 else 4, 'marron')
        for d in (a+.06, c-.06): P.lathe(S(d, 2.475, 0), X, [(.016, 0), (.016, .012), (0, .016)], 8 if d1 else 5, 'cofre')
    for d in (4.665, 5.86, 7.44, 8.635): q = [S(d, ZA-.01, .006), S(d, ZA, .006), S(d, 3.165, .006)]; P.viga(q[1], q[2], .085, .010, (s*.9, 0, .4), 'marron', 0)
    caja(S, C2+.01, L-C2-.01, ZA-.014, ZA+.010, .010, 'marron')
    for d in (4.72, 5.26, 7.60, 8.56): P.box(S(d-.03, ZB-.055, -.02), S(d+.03, ZB+.005, .006), 'marco', 0)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for i, s in enumerate((1, -1)):
        costado_(o, i, s)
        # ---- pasarela de tablas del borde del techo, con sus apoyos y el tubo de los cables
        P.box((s*.900, Y(C2-.45), 3.285), (s*1.140, Y(L-C2+.45), 3.312), 'tabla', 0); P.box((s*1.150, Y(C2-.45), 3.262), (s*1.190, Y(L-C2+.45), 3.300), 'marco', 0)
        if d2: [P.box((s*.93, Y(d)-.02, 3.235), (s*1.20, Y(d)+.02, 3.288), 'marco', 0) for d in np.linspace(C2-.35, L-C2+.35, 9)]; P.cyl((s*1.215, Y(C2), 3.245), (s*1.215, Y(L-C2), 3.245), .012, 6 if d1 else 4, 'marco')
def tejas_(o):
    """equipo de techo: vigas de los pantografos, barras de alta tension con sus aisladores, pararrayos y silbatos"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; n = 8 if d1 else 5; bv = .006 if d1 else 0
    for g in (0, 1):
        f = (lambda d: d) if g == 0 else (lambda d: L-d)
        for s in (1, -1):
            a, c = sorted((Y(f(2.530)), Y(f(4.215)))); P.box((s*.690, a, 3.262), (s*.755, c, 3.420), 'viga_t', bv); P.box((s*.660, a, 3.405), (s*.800, c, 3.422), 'viga_t', 0)
            if d2: P.box((s*.62, Y(f(3.42))-.05, 3.24), (s*.82, Y(f(3.42))+.05, 3.27), 'viga_t', 0); P.box((s*.62, Y(f(4.05))-.05, 3.24), (s*.82, Y(f(4.05))+.05, 3.27), 'viga_t', 0)
        if d2: s = -1 if g == 0 else 1; P.lathe((s*1.11, Y(f(3.55)), 3.25), (0, 0, 1), [(.030, 0), (.030, .06), (.016, .07), (.016, .13), (.040, .14), (.050, .18), (.040, .215), (.016, .22), (.034, .24), (.034, .31), (.02, .335), (0, .34)], n+2, 'laton_o')
    if not d2: P.box((-.60, Y(5.0), 3.30), (.60, Y(L-5.0), 3.46), 'ais', 0); return
    P.lathe((-1.0, Y(L-3.05), 3.24), (0, 0, 1), [(.05, 0), (.05, .20), (.03, .225), (0, .23)], n+3, 'opaca')
    # ---- barras rojas: del pantografo de delante al de atras, pasando por el disyuntor
    ais = lambda x, d, hh=.24, col='ais', r=.086: pt.aislador(P, x, Y(d), 3.285, hh, r, 3, col)
    for x, d, c in ((.46, 4.62, 'ais'), (.46, 5.00, 'aisv'), (.46, 6.05, 'ais'), (.46, 6.62, 'ais'), (.46, 7.20, 'ais'), (.46, 8.05, 'aisv'), (-.46, 5.20, 'ais'), (-.46, 6.30, 'aisv'), (-.46, 7.40, 'ais'), (-.46, 8.45, 'ais'), (.05, 5.35, 'aisv'), (.05, 7.85, 'aisv')): ais(x, d, col=c)
    P.tube([(.40, Y(4.25), 3.60), (.46, Y(4.60), 3.550), (.46, Y(6.05), 3.545), (.46, Y(6.62), 3.545), (.46, Y(8.05), 3.545)], .013, n, 'bus', bend=.05); P.tube([(-.46, Y(5.20), 3.545), (-.46, Y(8.45), 3.545), (-.40, Y(L-4.25), 3.60)], .013, n, 'bus', bend=.05); P.tube([(.46, Y(5.00), 3.55), (.25, Y(5.20), 3.59), (.05, Y(5.35), 3.55), (-.20, Y(5.30), 3.59), (-.46, Y(5.20), 3.55)], .011, n, 'bus', bend=.05); P.tube([(.46, Y(8.05), 3.55), (.05, Y(7.85), 3.59), (-.46, Y(7.40), 3.55)], .011, n, 'bus', bend=.05)
    for d in (6.05, 6.62): P.tube([(.46, Y(d), 3.54), (.47, Y(d+.06*(1 if d < 6.3 else -1)), 3.64), (.48, Y(d-.10*(1 if d < 6.3 else -1)), 3.79)], .010, 5, 'cofre', bend=.05)
    P.lathe((-.05, Y(6.62), 3.28), (0, 0, 1), [(.16, 0), (.16, .03), (.11, .05), (.075, .06)]+[q for k in range(4) for q in ((.075, .07+.045*k), (.115, .085+.045*k), (.075, .105+.045*k))]+[(.06, .26), (.06, .30), (0, .31)] if d1 else [(.15, 0), (.10, .06), (.10, .28), (0, .30)], n+6, 'aisv'); P.tube([(-.05, Y(6.62), 3.585), (-.46, Y(6.30), 3.55)], .010, 5, 'bus')
    P.box((-.62, Y(8.70), 3.27), (.62, Y(9.10), 3.33), 'techo', bv); P.box((-.30, Y(4.45), 3.28), (.30, Y(4.75), 3.34), 'techo', bv)
def bajos(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; bv = .008 if d1 else 0; n = 8 if d1 else 5 if d2 else 3
    P.box((-1.20, Y(C2-.10), 1.02), (1.20, Y(L-C2+.10), ZB-.002), 'panza', 0); P.cyl((-.10, Y(5.72), .66), (-.10, Y(7.58), .66), .300, 24 if d1 else 12 if d2 else 6, 'bajos', bev=.03 if d1 else 0)
    for d in (PV, L-PV): P.lathe((0, Y(d), 1.0), (0, 0, 1), [(.34, 0), (.34, .15)], 20 if d1 else 10 if d2 else 6, 'panza')
    for g, s in ((0, 1), (1, -1)):
        f = (lambda d: d) if g == 0 else (lambda d: L-d); B = lambda a, c, x0, x1, z0, z1, col, bev=0.: P.box((s*x0, *sorted((Y(f(a)), Y(f(c))))[:1], z0), (s*x1, max(Y(f(a)), Y(f(c))), z1), col, bev)
        # ---- cofre de resistencias bajo las rejas, de dos puertas
        B(6.258, 7.043, .66, 1.100, .607, 1.057, 'cofre', bv); B(6.235, 7.066, .64, 1.130, 1.040, 1.075, 'cofre', 0)
        if d2:
            for a, c in ((6.285, 6.640), (6.660, 7.015)): B(a, c, 1.10, 1.110, .640, 1.015, 'cofre', bv); [B(q-.03, q+.03, 1.11, 1.122, .985, 1.045, 'cofre', 0) for q in (a+.07, c-.07)]
            for d in (5.05, 5.50, 7.62, 8.25): B(d-.03, d+.03, .70, .78, .60 if 5.2 < d < 8 else .85, 1.05, 'panza', 0)
            P.lathe((s*.86, Y(f(7.82)), .800), (0, 1, 0), [(.130, 0), (.150, .02), (.150, .50), (.130, .52), (0, .53)] if g == 0 else [(.130, 0), (.150, -.02), (.150, -.50), (.130, -.52), (0, -.53)], 14 if d1 else 8, 'bajos'); P.lathe((s*1.02, Y(f(5.18)), .99), (0, 0, -1), [(.05, 0), (.05, .03), (.022, .05), (.022, .13), (.035, .14), (.035, .20), (0, .21)], n, 'bajos'); P.lathe((s*1.02, Y(f(5.18)), .78), (0, 0, -1), [(.018, 0), (.018, .06), (0, .065)], n, 'roja')
            for k in range(3): b.tuberia(P, [(s*(1.10-.07*k), Y(f(4.98+.05*k)), 1.05), (s*(1.10-.07*k), Y(f(5.45)), .98-.05*k), (s*(1.08-.07*k), Y(f(6.10)), .96-.05*k), (s*(1.0-.07*k), Y(f(6.24)), .93-.05*k)], .013, 'bajos', .08)
            b.tuberia(P, [(s*1.12, Y(f(7.07)), 1.0), (s*1.12, Y(f(7.6)), .98), (s*1.12, Y(f(8.35)), .98), (s*1.10, Y(f(8.50)), 1.10)], .016, 'bajos', .08)
    # ---- escala de cada esquina de la cabina, con su chapa perforada
    for g in (0, 1):
        for s in (1, -1):
            f = (lambda d: d) if g == 0 else (lambda d: L-d); y0, y1 = sorted((Y(f(3.390)), Y(f(3.860)))); ya, yb = sorted((Y(f(3.170)), Y(f(C2))))
            P.box((s*.93, ya, 1.120), (s*1.318, yb, ZB+.028), 'marco', bv)
            for q in (y0, y1): P.box((s*1.206, q-.008, .455), (s*1.275, q+.008, 1.13), 'marco', 0)
            for z, x in ((.875, 1.206), (.490, 1.206)): P.box((s*x, y0, z-.012), (s*1.345, y1, z+.004), 'marco', 0); P.box((s*1.335, y0, z-.045), (s*1.345, y1, z+.004), 'marco', 0); d2 and P.box((s*x, y0, z), (s*(x+.010), y1, z+.07), 'marco', 0)
            P.box((s*1.212, y0+.01, .495), (s*1.220, y1-.01, .865), 'cofre', 0)
            if d1: [m.lamina(P, [(s*1.2212, y0+.070+.047*j+(.0235 if k % 2 else 0)+.014*cos(t), .53+.041*k+.014*sin(t)) for t in np.linspace(0, 2*pi, 6, endpoint=False)], 'sombra', (s, 0, 0)) for k in range(8) for j in range(7 if k % 2 else 8)]
def dibuja(o):
    [m.cuerpo(o, c) for c in (CAJ, *CAB, *PUN)]
    with o.recto(False): costados(o); tejas_(o); bajos(o)
    m.extremos(o, punta)
# ================= GRUPO MOTOR =================
CAPO = {}
def lamas_(P, Y, s, q, n, w, e=.010):
    """lamas de una rejilla de cualquier forma, a lo ancho"""
    from shapely.geometry import Polygon, LineString; g = Polygon(q); z0, z1 = min(z for _, z in q), max(z for _, z in q)
    for k in range(n):
        z = z0+(z1-z0)*(k+.5)/n; c = g.intersection(LineString([(0, z), (9, z)])); c = [v[0] for v in c.coords]; a, c_ = min(c)+.004, max(c)-.004; t = (z1-z0)/n
        P.prism([(s*(w-.004), z+t*.42), (s*(w+e), z-t*.18), (s*(w+e-.002), z-t*.34), (s*(w-.006), z-t*.34)][::s], 'y', *b.par(Y(a), Y(c_)), 'marron_c', 0)
XF = .965                                                                 # cara de fuera de las placas del bastidor: por fuera de las ruedas
def grupo(P):
    """grupo motor completo: bastidor exterior, capo, plataforma, faros, tope central y quitanieves. El mismo vale para los dos extremos: +X es el lado de las lamas y -X el de la malla"""
    o = m.contexto(U, P.lv); o.P, o.E1, o.C.M = P, PV, P.M.copy(); y = o.Y = lambda d: d-PV; CAPO[P.lv] = o.C; d1, d2 = o.d1, o.d2; bv = .008 if d1 else 0; n = 8 if d1 else 5 if d2 else 3; par = b.par
    # ---- capo
    m.cuerpo(o, m.Cuerpo(KN, 1.000, HJ, 2.139, None, [[], []], fondo=None)); m.cuerpo(o, m.Cuerpo(KR, HJ, H1, 2.169, None, [[], []], fondo=None, tapas=('marron', 'marron_o'))); P.box((-.862, y(.665), ZP-.02), (.862, y(H1-.012), 1.242), 'marco', 0); m.pon_frente(o, FC, {}, 'capo', 0, None)
    for s in (1, -1):
        X = (s, 0, 0); kr = lambda z: float(np.interp(z, [q[1] for q in KR[:3]], [q[0] for q in KR[:3]])); S = lambda d, z, k=0.: V((s*(kr(z)+k), y(d), z)); N = lambda d, z, k=0.: V((s*(float(np.interp(z, [q[1] for q in KN[:3]], [q[0] for q in KN[:3]]))+k), y(d), z))
        def bx(T, a, c, z0, z1, k, col, bev=0., k0=0.): u_, v_ = T(a, z0, k0), T(c, z1, k); P.box([min(q) for q in zip(u_, v_)], [max(q) for q in zip(u_, v_)], col, bev)
        # tapa del motor: brida, campana y casquete con sus tres mordazas, apoyada en su cuna
        cz, cd, x0 = 1.512, 2.454, kr(1.5); P.lathe((s*x0, y(cd), cz), X, [(.308, 0), (.308, .014), (.262, .018), (.258, .070), (.246, .125), (.218, .172), (.175, .205), (.120, .222), (.112, .226), (.108, .262), (.085, .292), (.045, .308), (0, .312)] if d1 else [(.305, .012), (.258, .03), (.235, .15), (.12, .225), (.10, .27), (0, .31)] if d2 else [(.28, .01), (.23, .15), (0, .30)], 32 if d1 else 14 if d2 else 8, 'marron', False)
        P.box((s*(x0-.01), y(cd-.150), 1.200), (s*(x0+.185), y(cd+.150), 1.330), 'marron_o', 0)
        if d2:
            if s > 0:
                [lamas_(P, y, s, [(a, 1.975), (c, 1.975), (c, 2.170), (a, 2.170)], 5 if d1 else 2, x0, .014) for a, c in SUP]; [lamas_(P, y, s, q, 11 if d1 else 4, x0, .014) for q in (G1, G2)]
            else: [m.marco(P, q, lambda d, z, k=0.: S(d, z, k), -.004, .024, -.002, .010, 'marron') for q in (M1, M2)] if d1 else None
            if d1: [P.bolt((s*(x0+.014), y(cd+.284*cos(a)), cz+.284*sin(a)), X, .013, 'marron') for a in np.linspace(0, 2*pi, 22, endpoint=False)]
            for a in np.radians((90, 210, 330)): u_ = V((0, cos(a), sin(a))); c = V((s*(x0+.235), y(cd), cz)); P.viga(c+u_*.085, c+u_*.190+V((-s*.035, 0, 0)), .030, .022, X, 'marron', 0); P.cyl(c+u_*.135, c+u_*.135+V((s*.045, 0, 0)), .010, 6, 'cofre'); P.lathe(c+u_*.135+V((s*.03, 0, 0)), X, [(.020, 0), (.020, .016), (0, .02)], 6, 'cofre')
            P.box((s*(x0+.265), y(cd-.03), 1.345), (s*(x0+.300), y(cd+.03), 1.415), 'laton', bv); P.viga(S(2.215 if s > 0 else 2.72, 1.80, .010), S(2.13 if s > 0 else 2.80, 1.86, .010), .022, .012, X, 'roja', 0)
            # nervios en diagonal de la cuna, tiradores de la tapa y pestillos
            for e in (1, -1): P.viga(S(cd+e*.235, 1.330, .012), S(cd+e*.43, 1.235, .030), .024, .012, X, 'marco', 0); P.box((s*(x0-.005), y(cd+e*.185)-.012, 1.20), (s*(x0+.12), y(cd+e*.185)+.012, 1.36), 'marron', 0)
            for d in (2.10, 2.90): P.tube([S(d-.07, 1.920, 0), S(d-.07, 1.920, .040), S(d+.07, 1.920, .040), S(d+.07, 1.920, 0)], .009, 6 if d1 else 4, 'cofre', bend=.015); P.box((s*(x0-.004), y(d)-.018, 1.845), (s*(x0+.020), y(d)+.018, 1.905), 'cofre', 0)
            # pasamanos largo de las tapas
            for T, a, c, z in ((N, .86, HJ-.005, 2.185), (S, 1.860, 3.100, 2.200)): P.cyl(T(a, z, .055), T(c, z, .055), .013, n, 'cofre'); [P.cyl(T(d, z, -.01), T(d, z, .055), .011, 6 if d1 else 4, 'cofre') for d in np.linspace(max(a+.18, .98), c-.03, 3)]; [P.lathe(T(d, z, .04), X, [(.018, 0), (.022, .012), (.018, .026), (0, .03)], n, 'cofre') for d in (np.linspace(max(a+.18, .98), c-.03, 3) if d1 else ())]
            if d1: P.tube([(s*(x+.004), y(HJ+.012), z+.004) for x, z in KR[:-1]]+[(0, y(HJ+.012), KR[-1][1]+.005)], .010, 5, 'marron'); P.tube([(s*(x+.004), y(H1-.03), z+.004) for x, z in KR[:-1]]+[(0, y(H1-.03), KR[-1][1]+.005)], .010, 5, 'marron')
            if s < 0:
                a, c, z0, z1 = TRA; u_ = (a+c)/2; bx(N, u_-.016, u_+.016, z0+.02, z1-.02, .018, 'marron'); bx(N, u_-.030, u_+.030, 1.565, 1.655, .026, 'marron', bv); P.cyl(N(u_, 1.632, .02), N(u_, 1.632, .06), .015, n, 'cofre'); P.viga(N(u_, 1.635, .058), N(u_, 1.525, .062), .022, .012, X, 'cofre', 0); [bx(N, u_-.040, u_+.040, z-.018, z+.018, .024, 'marron') for z in (z0+.03, z1-.03)]
                for d in (a-.004, c+.004): [(bx(N, d-.032, d+.032, z-.040, z+.040, .012, 'marron'), P.cyl(N(d, z-.042, .014), N(d, z+.042, .014), .009, 6 if d1 else 4, 'marron')) for z in (1.42, 1.80)]
            for d in (1.10, 1.66, 2.02, 2.92): T = N if d < HJ else S; bx(T, d-.010, d+.010, 1.20, 1.285, .040, 'marco')
        # ---- plataforma: lado, con la esquina redonda
        q = [(.560, .98), (.500, 1.10)] if not d2 else [(.482, .90), (.488, 1.05), (.520, 1.17), (.585, 1.265), (.680, 1.318)]
        for (a, xa), (c, xc) in zip(q, q[1:]): v = V((s*(c-a), a-c if False else -(xc-xa), 0)); m.lamina(P, [(s*xa, y(a), 1.130), (s*xc, y(c), 1.130), (s*xc, y(c), ZP), (s*xa, y(a), ZP)], 'marco', V((s*(c-a), -(xc-xa), 0)))
        a, xa = q[-1]; q2 = q+[(H1-.075, xa), (H1-.075, .60), (q[0][0], .60)]; [m.lamina(P, [(s*x, y(d), z) for d, x in q2], col, (0, 0, k)) for z, col, k in ((ZP, 'pisa', 1), (1.130, 'panza', -1))]; m.lamina(P, [(s*xa, y(a), 1.130), (s*xa, y(H1-.075), 1.130), (s*xa, y(H1-.075), ZP), (s*xa, y(a), ZP)], 'marco', X); m.lamina(P, [(s*xa, y(H1-.075), 1.130), (s*.6, y(H1-.075), 1.130), (s*.6, y(H1-.075), ZP), (s*xa, y(H1-.075), ZP)], 'marco', (0, 1, 0))
        if d2: P.box((s*1.300, y(.95), ZP-.002), (s*(xa+.004), y(H1-.09), ZP+.014), 'marco', 0)
        # ---- faro de cada esquina, en su soporte
        x = s*1.036; P.lathe((x, y(.475), 1.468), (0, -1, 0), [(0, 0), (.105, .004), (.128, .025), (.136, .170)] if d2 else [(.12, 0), (.136, .17)], 20 if d1 else 10 if d2 else 6, 'cofre', False); P.lathe((x, y(.305), 1.468), (0, -1, 0), [(.137, -.022), (.152, -.012), (.154, .018), (.140, .030), (.130, .030)] if d2 else [(.152, 0), (.135, .03)], 22 if d1 else 12 if d2 else 6, 'cromo' if 'cromo' in h.PAL else 'plata', False); P.lathe((x, y(.305), 1.468), (0, -1, 0), [(.131, .022), (.085, .042), (0, .052)] if d2 else [(.136, .028), (0, .045)], 22 if d1 else 12 if d2 else 6, '$faro')
        P.prism([(x-.120, ZP), (x+.120, ZP), (x+.120, 1.25), (x+.075, 1.345), (x-.075, 1.345), (x-.120, 1.25)], 'y', y(.495), y(.375), 'cofre', 0)
        if d2: P.box((s*(1.036-.150), y(.500), ZP), (s*(1.036-.120), y(.478), 1.55), 'cofre', 0); P.tube([(x-.045, y(.40), 1.595), (x-.045, y(.40), 1.665), (x, y(.40), 1.700), (x+.045, y(.40), 1.665), (x+.045, y(.40), 1.595)], .007, 5, 'cable', bend=.03); P.tube([(x-s*.03, y(.42), 1.34), (x-s*.04, y(.42), 1.10), (x-s*.12, y(.44), .97), (x-s*.26, y(.47), .96), (x-s*.30, y(.48), 1.05)], .009, 5, 'cable', bend=.08)
        # ---- placas del bastidor, por fuera de las ruedas, con los recortes de las cajas de grasa
        q = [(1.115, 1.128), (1.115, .43)]
        for a in (1.475, 3.475, 4.750): q += [(a-.215, .43), (a-.150, .43), (a-.150, .72), (a+.150, .72), (a+.150, .43), (a+.215, .43)] if a != 1.475 else [(1.235, .43), (1.320, .43), (1.320, .72), (1.625, .72), (1.625, .43), (1.720, .43)]
        q += [(5.045, .43), (5.120, .56), (5.420, .60), (5.440, .98), (5.360, 1.095), (3.60, 1.095), (3.24, 1.128)]; P.prism([(y(d), z) for d, z in q], 'x', *par(s*.922, s*XF), 'bogie', 0)
        # caja de engranajes, a ras de la placa, con su tapa de cojinete
        q = [(1.835, 1.120), (1.835, .62), (1.865, .40)]+[(2.465-.625*cos(t), .700-.600*sin(t)) for t in np.radians(np.linspace(20, 160, 13 if d1 else 7 if d2 else 4))]+[(3.075, .40), (3.095, .62), (3.095, 1.120)]; P.prism([(y(d), z) for d, z in q], 'x', *par(s*.915, s*.985), 'bogie', bv)
        P.lathe((s*.985, y(J0), ZJE), X, [(.375, 0), (.375, .016), (.325, .020), (.300, .010), (.205, .010), (.195, .030), (.13, .032), (0, .032)] if d2 else [(.375, 0), (.36, .018), (0, .02)], 36 if d1 else 16 if d2 else 9, 'bogie', False); d1 and [P.bolt((s*1.001, y(J0)+.350*cos(a), ZJE+.350*sin(a)), X, .010, 'bogie') for a in np.linspace(0, 2*pi, 24, endpoint=False)]
        for a in (1.475, 3.475, 4.750):
            P.box((s*.910, y(a)-.145, .405), (s*(XF+.012), y(a)+.145, .690), 'bajos', bv)
            if d2: b.ballesta(P, s, y(a), .305, .86, 8, .014, .955, .080, -.045, 'muelle'); [P.viga((s*.955, y(a)+e*.405, .275), (s*.955, y(a)+e*.385, .47), .040, .030, X, 'bajos', 0) for e in (1, -1)]; P.box((s*.912, y(a)-.045, .160), (s*1.003, y(a)+.045, .42), 'bajos', bv); P.box((s*(XF), y(a)-.075, .735), (s*(XF+.050), y(a)+.075, .775), 'bajos', 0); P.box((s*(XF+.01), y(a)-.045, .775), (s*(XF+.045), y(a)+.045, .835), 'bajos', bv)
            else: P.box((s*.92, y(a)-.42, .22), (s*1.00, y(a)+.42, .30), 'muelle', 0)
        if d1: [P.bolt((s*XF, y(d), z), X, .012, 'bogie') for d, zz in ((1.175, (.52, .66, .80, .94, 1.07)), (1.770, (.52, .66, .80, .94, 1.07)), (3.170, (.50, .64, .78, .92, 1.05)), (3.86, (.52, .66, .92, 1.04)), (4.36, (.52, .66, .92, 1.04)), (5.36, (.66, .78, .90, 1.02))) for z in zz]; [P.bolt((s*XF, y(d), 1.045), X, .012, 'bogie') for d in np.arange(3.98, 5.3, .16)]
        if d2: P.cyl((s*XF, y(5.26), .82), (s*(XF+.10), y(5.26), .82), .050, n+2, 'bajos'); P.lathe((s*(XF+.10), y(5.26), .82), X, [(.075, 0), (.075, .02), (.04, .03), (0, .03)], n+2, 'bajos'); P.box((s*.60, y(5.38), .58), (s*XF, y(5.44), 1.08), 'bogie', 0)
        def chapa(q, col):
            t = np.linspace(0, len(q)-1, (len(q)-1)*(3 if d1 else 1)+1); from scipy.interpolate import PchipInterpolator; a = np.array(q); F = PchipInterpolator(np.arange(len(q)), a); G = [F(k) for k in t]; R = []
            for k, g in zip(t, G): w = F(min(k+.05, len(q)-1))-F(max(k-.05, 0)); w = V((s*w[1], -w[0], 0)).normalized()*.006; R.append([V((s*g[0], y(g[1]), z))+w*e for z, e in ((g[2], 1), (g[3], 1), (g[3], -1), (g[2], -1))])
            P.loft(R, col, flip=s < 0)
        # ---- quitanieves: la pala, su punta doblada y la chapa que sube a la plataforma
        q = [(0, .125, .055, .455), (.46, .385, .062, .465), (.50, .408, .063, .550), (.64, .487, .068, .700), (.90, .634, .080, .730), (1.14, .770, .098, .757), (1.265, .862, .112, .778), (1.325, .980, .128, .795), (1.318, 1.110, .140, .800)]; q = q if d2 else [q[k] for k in (0, 2, 4, 7, 8)]
        chapa(q, 'pala')
        q = [(.620, .500, .70, 1.128), (.86, .530, .71, 1.128), (1.05, .620, .74, 1.128), (1.18, .760, .80, 1.128), (1.245, .930, .90, 1.128), (1.265, 1.100, 1.06, 1.128)]; q = q if d2 else q[::2]
        chapa(q, 'marco')
        if d2: P.viga((s*.60, y(.55), .60), (s*.60, y(.47), .40), .05, .03, X, 'bajos', 0); P.viga((s*1.02, y(1.12), .62), (s*1.02, y(.71), .45), .05, .03, X, 'bajos', 0)
        # ---- enganche de husillo de cada lado, y mangueras
        if d2:
            x = s*.545; P.box((x-.105, y(.285), .575), (x+.105, y(.46), .665), 'bajos', bv); P.box((x-.13, y(.44), .54), (x+.13, y(.49), .70), 'bajos', 0); P.cyl((x-.12, y(.31), .62), (x+.12, y(.31), .62), .020, 7, 'tope')
            for e in (-.045, .045): P.viga((x+e, y(.30), .63), (x+e*1.5, y(.25), .430), .022, .016, X, 'tope', 0)
            P.cyl((x-.095, y(.25), .425), (x+.095, y(.25), .425), .019, 7, 'tope'); P.cyl((x, y(.25), .47), (x+s*.02, y(.24), .33), .014, 6, 'tope'); P.box((x-.05, y(.265), .395), (x+.05, y(.232), .455), 'tope', bv)
            x = s*.665; P.lathe((x, y(.455), 1.080), (0, 0, 1), [(.030, 0), (.030, .10), (.042, .105), (.042, .15), (.022, .16), (.022, .22), (.035, .225), (.03, .255), (0, .26)], n, 'cofre'); P.tube([(x, y(.45), 1.12), (x-s*.02, y(.40), 1.06), (x+s*.02, y(.36), .93), (x+s*.03, y(.35), .78), (x-s*.02, y(.36), .70)], .024, n, 'manguera', bend=.08); P.lathe((x-s*.02, y(.36), .70), (0, 0, -1), [(.030, -.02), (.030, .05), (.02, .06), (0, .06)], n, 'bajos')
        else: P.box((s*.545-.10, y(.25), .40), (s*.545+.10, y(.46), .68), 'bajos', 0)
    # ---- traviesa y frente del bastidor, tope central en H con su cilindro
    P.box((-.93, y(.498), .420), (.93, y(.545), 1.130), 'marco', bv); P.box((-.90, y(.545), .50), (.90, y(1.12), 1.12), 'panza', 0); [P.box((-.94, y(d)-.03, .45), (.94, y(d)+.03, 1.08), 'bogie', 0) for d in (1.13, 5.10)]; P.box((-.72, y(3.05), .62), (.72, y(4.20), 1.05), 'bogie', 0); P.lathe((0, y(PV), .90), (0, 0, 1), [(.26, 0), (.26, .14)], 20 if d1 else 10 if d2 else 6, 'bajos')
    P.prism([(-.33, .925), (.33, .925), (.33, 1.235), (.29, 1.268), (-.29, 1.268), (-.33, 1.235)], 'y', y(.470), y(.500), 'marco', bv)
    if d2:
        for s in (1, -1): P.box((s*.235, y(.440), .960), (s*.345, y(.475), 1.040), 'cofre', bv); P.cyl((s*.34, y(.448), .955), (s*.34, y(.448), 1.045), .018, 7, 'cofre'); d1 and [P.bolt((s*x, y(.470), z), (0, -1, 0), .013, 'cofre') for x, z in ((.19, .98), (.19, 1.02), (.27, 1.10), (.27, 1.20))]; d1 and [P.bolt((s*x, y(.498), z), (0, -1, 0), .015, 'marco') for x, z in ((.42, .95), (.42, 1.07), (.52, .86), (.80, 1.05), (.80, .90), (.86, .60), (.74, .52))]
        P.cyl((-.610, y(.435), .800), (.650, y(.435), .800), .015, n, 'bajos'); [P.box((x-.02, y(.42), .775), (x+.02, y(.50), .825), 'bajos', 0) for x in (-.55, -.20, .25, .58)]
    q = [(-.277, .455), (-.255, .425), (-.075, .425), (0, .435), (.075, .425), (.255, .425), (.277, .455), (.277, .540), (.215, .555), (.200, .600), (.215, .645), (.277, .660), (.277, .745), (.255, .777), (-.255, .777), (-.277, .745), (-.277, .660), (-.215, .645), (-.200, .600), (-.215, .555), (-.277, .540)]
    q = q if d2 else [(-.277, .425), (.277, .425), (.277, .777), (-.277, .777)]; P.prism(q, 'y', y(0), y(.050), 'tope', .010 if d1 else 0); P.lathe((0, y(.500), .600), (0, -1, 0), [(.165, 0), (.165, .030), (.135, .035), (.135, .270), (.115, .280), (.105, .285), (.105, .45)] if d2 else [(.135, 0), (.11, .45)], 20 if d1 else 10 if d2 else 6, 'bajos')
    # ---- frente del capo: trampilla, placa, faro alto con su cable, pasamanos y cables de calefaccion
    fr = lambda x, z, k=0.: V((x, y(H0+.030*(x/HN)**2)-k, z)); p.placa(o, 'nuf', fr(0, 1.770, .012), (1, 0, 0), (0, 0, 1), (0, -1, 0), .014, 'cofre', .005)
    P.lathe((0, y(.500), 2.205), (0, -1, 0), [(0, -.02), (.070, -.015), (.092, .01), (.096, .085)] if d2 else [(.08, 0), (.096, .085)], 18 if d1 else 9 if d2 else 6, 'cofre', False); P.lathe((0, y(.415), 2.205), (0, -1, 0), [(.097, -.01), (.106, 0), (.106, .022), (.092, .026)] if d2 else [(.105, 0), (.09, .026)], 18 if d1 else 9 if d2 else 6, 'plata', False); P.lathe((0, y(.415), 2.205), (0, -1, 0), [(.093, .018), (.05, .034), (0, .040)] if d2 else [(.095, .024), (0, .036)], 18 if d1 else 9 if d2 else 6, '$faro')
    if d2:
        P.box((-.045, y(.52), 2.075), (.045, y(H0+.03), 2.115), 'cofre', bv); P.box((-.028, y(.545), 2.05), (.028, y(.485), 2.12), 'cofre', bv)
        m.marco(P, m.rr((-.400, 1.270), (.400, 1.930), .02, 2), lambda x, z, k=0.: fr(x, z, k), -.018, .010, -.002, .010, 'marron'); P.box((-.028, y(H0)-.016, 1.28), (.028, y(H0)+.01, 1.665), 'marron', bv); P.lathe(fr(0, 1.620, .012), (0, -1, 0), [(.040, 0), (.040, .014), (.020, .018), (.020, .050), (0, .054)], n+2, 'cofre'); P.viga(fr(0, 1.632, .055), fr(0, 1.480, .062), .024, .013, (0, -1, 0), 'cofre', 0); [P.box((-.045, y(H0)-.024, z-.016), (.045, y(H0)+.01, z+.016), 'marron', 0) for z in (1.305, 1.645)]
        for s in (1, -1):
            for z in (1.44, 1.80): P.box((s*.352, y(H0)-.012, z-.034), (s*.452, y(H0)+.02, z+.034), 'marron', 0); P.cyl(fr(s*.402, z-.038, .014), fr(s*.402, z+.038, .014), .010, 6 if d1 else 4, 'marron')
        x = -.180; P.box((x-.055, y(H0)-.022, 2.02), (x+.055, y(H0)+.02, 2.075), 'cofre', bv); P.lathe((x, y(.575), 2.04), (0, 0, 1), [(.026, 0), (.026, .05), (.034, .055), (.034, .09), (.018, .10), (.018, .14), (.026, .145), (0, .165)], n, 'cofre'); P.tube([(x, y(.572), 2.045), (x+.005, y(.555), 1.96), (x+.075, y(.545), 1.895), (x+.150, y(.545), 1.93), (0, y(.535), 2.06)], .008, 5, 'cable', bend=.06)
        # pasamanos que rodea la punta por arriba
        q = [(-.853-.055, y(.86), 2.185), (-.940, y(.70), 2.180), (-.925, y(.585), 2.225), (-.800, y(.545), 2.285), (.800, y(.545), 2.285), (.925, y(.585), 2.225), (.940, y(.70), 2.180), (.853+.055, y(.86), 2.185)]; P.tube(q, .014, n, 'cofre', bend=.07); [(P.cyl((x, y(.545), 2.285), (x, y(.690), 2.262), .011, 6 if d1 else 4, 'cofre'), d1 and P.lathe((x, y(.555), 2.283), (0, -1, 0), [(.018, 0), (.021, .010), (.016, .026), (0, .03)], 8, 'cofre')) for x in (-.41, .41)]
        # tubo negro acodado y cable de calefaccion con su clavija
        P.tube([(.410, y(.480), 1.130), (.410, y(.480), 1.55), (.410, y(.440), 1.80), (.410, y(.420), 1.935), (.410, y(.300), 1.950), (.410, y(.260), 1.880)], .016, n, 'cofre', bend=.05); P.box((.650, y(H0)-.03, 1.665), (.775, y(H0)+.03, 1.720), 'cofre', bv); P.lathe((.712, y(.555), 1.640), (0, 0, 1), [(.026, -.06), (.034, -.05), (.034, .02), (.040, .03), (.040, .12), (.030, .15), (0, .155)], n+2, 'bus'); P.tube([(.712, y(.555), 1.585), (.715, y(.545), 1.35), (.755, y(.42), 1.00), (.800, y(.30), .74), (.850, y(.30), .655), (.865, y(.36), .74), (.840, y(.47), .92)], .021, n, 'manguera', bend=.10)
        x = -.800; P.box((x-.075, y(.42), 1.035), (x+.075, y(.50), 1.125), 'roja', bv); P.lathe((x, y(.44), 1.07), (0, -1, -.3), [(.050, 0), (.050, .05), (.030, .055), (.030, .09), (0, .095)], n+1, 'roja'); P.tube([(x-.03, y(.455), 1.04), (x-.03, y(.44), .84), (x-.07, y(.43), .76), (x-.12, y(.46), .84), (x-.11, y(.52), 1.05)], .022, n, 'manguera', bend=.07)
        # tapas y registros encima del capo
        P.box((-.200, y(1.76), 2.385), (.200, y(3.05), 2.430), 'marron', .015 if d1 else 0); P.box((-.16, y(.86), 2.320), (.16, y(1.20), 2.352), 'marron', .012 if d1 else 0); P.box((.28, y(1.38), 2.300), (.52, y(1.60), 2.340), 'marron', bv); P.lathe((-.36, y(1.02), 2.30), (0, 0, 1), [(.05, 0), (.05, .04), (.035, .05), (.035, .07), (0, .075)], n+1, 'cofre')
        # bajo la plataforma: tuberias y mangueras que van a la caja
        for s in (1, -1):
            for k in range(2): b.tuberia(P, [(s*(1.27-.042*k), y(2.60+.06*k), 1.12), (s*(1.278-.042*k), y(2.70+.02*k), .97), (s*(1.278-.042*k), y(2.88+.03*k), .905), (s*(1.27-.042*k), y(3.07), .97), (s*(1.25-.042*k), y(3.14), 1.12)], .024, 'manguera', .10)
            P.tube([(s*1.10, y(.98), 1.09), (s*1.10, y(2.6), 1.09)], .018, n, 'bajos')
    b.zapatas(P, EJ, RR, techo=.42) if d1 else None
# ================= RUEDAS, FALSO EJE Y BIELAS =================
FASE = {1: math.radians(212), -1: math.radians(302)}                      # angulo de la manivela de cada costado, desde +Y; van a un cuarto de vuelta
def mani(s, r=RM): a = FASE[s]; return V((0, r*cos(a), r*sin(a)))
XB = 1.070                                                                # cara de dentro de las bielas
def disco(P, s, r, x0, x1):
    """manivela con contrapeso: un disco descentrado hacia el lado contrario, con el muñon"""
    d1, d2 = P.lv == 0, P.lv < 2; c = mani(s); u_ = c.normalized(); w = V((0, -u_.z, u_.y)); X = (s, 0, 0); q = [u_*(-.035)+(u_*cos(t)+w*sin(t))*r for t in np.linspace(.95, 2*pi-.95, 20 if d1 else 10 if d2 else 6)]+[c+(u_*cos(t)+w*sin(t))*.082 for t in np.linspace(-1.2, 1.2, 7 if d1 else 4 if d2 else 3)]; P.prism([(v.y, v.z) for v in q], 'x', *b.par(s*x0, s*x1), 'contra', .008 if d1 else 0)
    if d2: P.lathe((s*x1, 0, 0), X, [(.052, 0), (.052, .010), (.020, .012), (0, .006)], 14 if d1 else 8, 'biela')
    P.cyl((s*(x1-.01), *c.yz), (s*(XB+.075), *c.yz), .050, 12 if d1 else 6, 'acero')
def eje(P):
    """eje de radios, entre las placas del bastidor, con el disco de la manivela por fuera"""
    b.eje_radios(RR, 10, .058, .150)(P)
    for s in (1, -1): P.cyl((s*.90, 0, 0), (s*1.02, 0, 0), .085, 12 if P.lv == 0 else 6, 'acero'); disco(P, s, .172, 1.010, 1.060)
def falso(P):
    """falso eje: del engranaje a la biela motriz"""
    P.cyl((-1.02, 0, 0), (1.02, 0, 0), .110, 18 if P.lv == 0 else 9 if P.lv < 2 else 6, 'bajos'); [disco(P, s, .180, 1.012, 1.062) for s in (1, -1)]
def bielas(s):
    """las tres bielas de un costado, que van siempre paralelas: las dos de acoplamiento y la motriz, del falso eje a la cabeza del tercer eje. Origen: el centro del circulo que recorren"""
    def f(P):
        d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); n = 16 if d1 else 9 if d2 else 6; e1, e2, e3 = EJ; j = J0-PV; zj = ZJE-RR; K = (e3-.185, .108)
        def barra(a, c, h0, h1, x0=.008, x1=.058):
            A, C = V((0, *a)), V((0, *c)); t = (C-A).normalized(); w = V((0, -t.z, t.y)); L_ = (C-A).length; P.loft([[V((s*x, 0, 0))+A+t*l+w*k for x, k in ((XB+x0, -g/2), (XB+x1, -g/2), (XB+x1, g/2), (XB+x0, g/2))] for l, g in ((.07, h0), (L_-.07, h1))], 'biela')
            if d2: P.loft([[V((s*x, 0, 0))+A+t*l+w*k for x, k in ((XB+x1-.004, -g/2), (XB+x1+.0015, -g/2), (XB+x1+.0015, g/2), (XB+x1-.004, g/2))] for l, g in ((.15, h0*.60), (L_-.15, h1*.60))], 'canal')
        def ojo(q, r, tapa, x0=0., x1=.066, sale=.062): c = V((0, *q)); P.lathe(V((s*(XB+x0), 0, 0))+c, X, [(r, 0), (r, x1-x0)], n, 'biela'); P.lathe(V((s*(XB+x1), 0, 0))+c, X, [(tapa, 0), (tapa*1.02, sale*.45), (tapa*.86, sale*.80), (tapa*.5, sale*.97), (0, sale)] if d1 else [(tapa, 0), (tapa*.85, sale), (0, sale)], n, 'tapa')
        barra((e1, 0), (e2, 0), .098, .098); barra((e2, 0), (e3, 0), .105, .125); barra((j, zj), K, .118, .100); ojo((e1, 0), .088, .064); ojo((e2, 0), .092, .070); ojo((e3, 0), .092, .070); ojo((j, zj), .100, .074, 0, .072, .066)
        P.prism([(e3+.070, -.050), (e3+.070, .045), (K[0]+.080, .150), (K[0], .188), (K[0]-.075, .150), (K[0]-.135, .035), (K[0]-.14, -.058), (e3-.05, -.080), (e3+.03, -.080)], 'x', *b.par(s*(XB+.004), s*(XB+.040)), 'biela', .006 if d1 else 0); P.lathe((s*(XB+.030), *K), X, [(.068, 0), (.068, .036), (.044, .040), (.030, .050), (0, .052)], n, 'biela')
        if d2: P.box((s*(XB+.001), j-.125, zj-.115), (s*(XB+.068), j+.085, zj+.125), 'biela', .012 if d1 else 0); P.box((s*(XB+.012), j-.075, zj+.12), (s*(XB+.052), j+.045, zj+.165), 'biela', .004 if d1 else 0); P.box((s*(XB+.002), e2-.215, -.058), (s*(XB+.070), e2-.095, .058), 'biela', .012 if d1 else 0); P.lathe((s*(XB+.068), e2-.165, 0), X, [(.036, 0), (.036, .012), (.018, .016), (.018, .030), (0, .032)], 8, 'biela')
    return f
def mas(o, T):
    """los capos, los falsos ejes y las bielas de los dos grupos"""
    lv = T.lv; c = m.malla_casco(CAPO[lv], 'Capo_1'); c2 = T.copia('Capo_2', c); T.cascos.append(c); fe = T.pieza('Falso_eje_1', falso); fe2 = T.copia('Falso_eje_2', fe); bi = {s: T.pieza('Acople_izq_1' if s > 0 else 'Acople_der_1', bielas(s)) for s in (1, -1)}; bi2 = {s: T.copia('Acople_der_2' if s > 0 else 'Acople_izq_2', bi[s]) for s in (1, -1)}
    for g, B, q, f, R in ((1, T.bogies[0], c, fe, bi), (-1, T.bogies[1], c2, fe2, bi2)):
        q.parent = f.parent = B; f.location = (0, J0-PV, ZJE-RR); T.ejes.append((f, g, 'Ruedas_avance'))
        for s, k in R.items(): k.parent = B; fr = [(t, tuple(Matrix.Rotation(g*2*pi*(t-1)/30, 3, 'X')@mani(s))) for t in range(1, 32)]; k.location = fr[0][1]; T.anima.append((k, 'Ruedas_avance', 'location', fr))
class RomboRetico(pt.Rombo):
    """rombo con los ejes sobre aisladores tumbados a los lados, los muelles dentro de una caja de chapa y brazos de abajo de perfil ancho que se afina. Los aisladores van mas juntos (iy) que los ejes (ab)"""
    iy = .375
    def _base(s, P):
        d1, d2 = P.lv == 0, P.lv < 2; z = s.za
        for y in (-s.ab, s.ab): P.cyl((-s.w0-.05, y, z), (s.w0+.05, y, z), .042, 14 if d1 else 6, s.col); d2 and [P.lathe((e*(s.w0+.045), y, z), (e, 0, 0), [(.056, -.02), (.056, .012), (.03, .018), (0, .018)], 10, 'bajos') for e in (1, -1)]
        for y in (-s.iy, s.iy):
            for e in (1, -1):
                x0 = s.w0+.09; P.cyl((e*.40, y, z), (e*(x0+.01), y, z), .030, 8 if d1 else 5, s.col); P.lathe((e*x0, y, z), (e, 0, 0), [(.036, 0)]+[q for k in range(5) for q in ((.040, .010+.042*k), (.084, .022+.042*k), (.082, .030+.042*k), (.040, .042+.042*k))]+[(.036, .235)] if d1 else [(.074, .01), (.074, .225)], 14 if d1 else 7, 'ais'); P.lathe((e*(x0+.235), y, z), (e, 0, 0), [(.040, 0), (.040, .02), (.024, .03), (.024, .06), (0, .065)], 8, s.col)
                P.prism([(e*(x0+.075), 0), (e*(x0+.165), 0), (e*(x0+.150), z+.02), (e*(x0+.090), z+.02)][::e], 'y', y-.018, y+.018, 'viga_t', 0) if d2 else None
        for e in (1, -1): P.box((e*.395, -s.ab-.05, z-.055), (e*.425, s.ab+.05, z+.045), s.col, 0)
        if d2:
            q = m.arco([(-.235, z-.05), (-.235, z+.10), (-.13, z+.205), (.13, z+.205), (.235, z+.10), (.235, z-.05)], .09, 3 if d1 else 1); P.loft([[V((x*k, y, z-.05+(zz-z+.05)*g)) for x, zz in q] for y, k, g in ((-.66, .60, .30), (-.63, .84, .68), (-.55, .97, .93), (-.42, 1., 1.), (.40, 1., 1.), (.53, .97, .93), (.61, .84, .68), (.64, .60, .30))], s.col); P.cyl((.33, -s.ab+.10, z-.02), (.33, .05, z-.02), .045, 10, 'cofre'); P.cyl((.33, .05, z-.02), (.33, s.ab, z-.01), .014, 6, 'acero')
        else: P.box((-.22, -.6, z-.05), (.22, .6, z+.18), s.col, 0)
    def _inf(s, P):
        c = s.col; n = V((0, 0, 1))
        for e in (1, -1): x = lambda y: e*(s.w0+(s.w1-s.w0)*(-y/s.l1)); P.loft([[(x(y)-a, y, -g), (x(y)+a, y, -g), (x(y)+a, y, g), (x(y)-a, y, g)] for y, a, g in ((.03, .046, .058), (-.10, .044, .058), (-s.l1+.02, .026, .026))], c); P.lathe((x(-s.l1)-.045, -s.l1, 0), (1, 0, 0), [(.034, 0), (.034, .09)], 10 if P.lv == 0 else 6, c)
    def _sup(s, P):
        c = s.col; l = s.l2
        for e in (1, -1):
            P.tube([(e*(s.w1-.01), 0, 0), (e*s.w2, l, 0)], .0195, 8, c)
            if P.lv < 2: P.tube([(e*(s.w1+(s.w2-s.w1)*.62-.004), l*.62, .012), (e*(s.w2-.03), l*.74, -.035), (e*(s.w2-.03), l-.07, -.045)], .014, 6 if P.lv == 0 else 4, c)
        P.cyl((-s.w2-.04, l, 0), (s.w2+.04, l, 0), .016, 8, 'acero'); P.tube([(s.w1-.03, .05, 0), (-s.w2+.02, l-.16, 0)], .017, 7 if P.lv == 0 else 5, c)
        if P.lv < 2: P.cyl((-s.w2-.03, l-.16, 0), (s.w2+.03, l-.16, 0), .011, 6, c)
PANT = RomboRetico(ab=.56, l1=1.19, l2=1.72, za=.118, w0=.53, w1=.533, w2=.50, col='panto', base=.55, plegado=4, mesa=1.62, tubo=1.25)
BO = [NS(fn=grupo, y=-PIV/2, ejes=EJ, r=RR, giro=False, eje=eje), NS(fn=grupo, y=PIV/2, ejes=EJ, r=RR, giro=True, eje=eje)]
U = m.Maquina('RHB_GE66', 'modelos/locomotoras/rhb_ge66', AQUI+'/salida', H, L, W, ZT, BO, dibuja, afila=afila, mas=mas, pantos=[NS(tipo=PANT, d=3.503, z=3.422, giro=False, alzado=True), NS(tipo=PANT, d=L-3.503, z=3.422, giro=True, alzado=False)], ze=1.04)
DATOS = dict(id='rhb_ge66', nombre='RhB Ge 6/6 I «cocodrilo rético»', tipo='electrica', potencia_kw=840, esfuerzo_arranque_kn=195, velocidad_max_kmh=55, masa_t=66, longitud_m=L, distancia_pivotes_m=PIV, apoyos_grupo_m=[round(-EJ[0], 3), round(-EJ[2], 3)], radio_rueda_m=RR, precio_compra=900000, alquiler_mensual=12000, mantenimiento_km=2.6, notas='El «cocodrilo rético»: quince máquinas de 1921 a 1929 para las rampas del Albula y del Engadina, con dos motores que mueven los tres ejes de cada grupo por medio de un falso eje y bielas. Es la 414, que sigue en los trenes históricos. Cada grupo motor gira entero, con su capó, su quitanieves y sus bielas, y la caja se apoya en los dos: apoyos_grupo_m se explica en el contrato de los modelos. Longitud, anchura, rueda, masa, potencia, esfuerzo y velocidad, publicados; la posición de los pivotes no se ha encontrado y está estimada. La de verdad es de vía métrica: en el juego rueda por vía ibérica, así que las ruedas, el bastidor y las bielas van más separados, y se engancha a la altura de los demás trenes. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'trasera': ((7.4, L/2+6.0, 2.5), (.3, L/2-4.6, 1.7), 40, (1500, 900)), 'izquierda': ((8.0, -L/2-3.8, 2.9), (.3, -L/2+5.0, 1.6), 40, (1500, 900))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/rhb_ge66', DATOS, VISTAS, 80, cabinas=2)
