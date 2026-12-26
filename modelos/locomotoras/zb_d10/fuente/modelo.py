"""Locomotora D 10 del ferrocarril del Zillertal (antes 740-007 yugoslava), como en 2007: datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, capo corto hacia -Y. Distancias d desde el plano del enganche delantero. Medidas de dos fotos, una de cada lado, ajustadas a la vez (error medio de 3,5 px), con las cotas publicadas y las que la maquina lleva pintadas en el costado."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
from PIL import Image; from shapely.geometry import Polygon
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, RR, W = 12.000, 5.400, 1.100, .425, 1.115
E1 = L/2; WC, ZP, Z0, ZE, ZT = .822, 1.332, 1.158, 3.128, 3.350           # semiancho de los capos; plataforma, bajo de la cabina, alero y techo
F0, F1, C1, C2 = .600, .634, 2.822, 4.757                                # testero, frente del capo y las dos paredes de la cabina
S0, S1 = 1.488, 1.635                                                    # franja
ROJO, CRE, GRIS, NEG, TEC = '#d01b10', '#efe5c2', '#4b4842', '#1a1b1c', '#3a3c3f'
KC = m.arco([(WC, 1.345), (WC, 2.52), (.792, 2.600), (.71, 2.632), (0, 2.645)], [0, .10, .05, .06, 0], 3)
KB = [(W, Z0), (W, ZE), (.690, 3.336), (0, 3.350)]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
# ================= FRENTES =================
def pinta(X, D_, Z, A): c = np.broadcast_to(m.rgb(ROJO), X.shape+(3,)).copy(); c = m.mix(c, m.rgb(CRE), aa(Z-S0)*aa(S1-Z)); return c, np.full(X.shape, .36, np.float32), None
NUM = Image.new('RGB', (400, 170)); h.texto(NUM, 200, 150, 'D 10', 120, '#ffffff', an=.92, b='Sans-Bold', centro=True); NUM = np.asarray(NUM.convert('L'), np.float32)/255  # el numero, medio borrado, va pintado en las puertas del frente
def pinta_c(X, D_, Z, A):
    c, q, _ = pinta(X, D_, Z, A); i = np.clip(((X-.02)*1000+200).astype(int), 0, 399); j = np.clip(((2.215-Z)*1000+85).astype(int), 0, 169); return m.mix(c, m.rgb('#9a8a60'), NUM[j, i]), q, None
def dentro(K, *ks):
    """el contorno del frente metido k hacia dentro: la malla lo sigue y la esquina redonda sale lisa"""
    p_ = Polygon(list(K)+[(-x, z) for x, z in K[::-1] if x > 0]); r = []
    for k in ks: q = sorted([v for v in p_.buffer(-k, join_style=2).exterior.coords[:-1] if v[0] > .02], key=lambda v: math.atan2(v[0], 2.2-v[1])); r.append(u_fino([(.02, q[0][1])]+q+[(.02, q[-1][1])]))
    return r
def u_fino(q, paso=.09): return [tuple(np.add(a, np.subtract(c, a)*k/n)) for a, c in zip(q, q[1:]) for n in [max(1, int(math.dist(a, c)/paso))] for k in range(n)]+[q[-1]]
PU = [([(-.531, 1.372), (-.531, 2.330), (.531, 2.330), (.531, 1.372), (-.531, 1.372)], False, 1), ([(0, 1.372), (0, 2.330)], False, 1)]
FC = m.Frente(KC, F1+.095, lambda x, z: F1+.0*np.asarray(x, float), radio=((.070, .070), (.080, .080)), regiones={}, aristas=[[(0, S0), (WC, S0)], [(0, S1), (WC, S1)]], pintura=pinta_c, relieve=PU, guia=dentro(KC, .035, .080), paso=.2, zc=2.0)
LUNA = m.arco([(.6, 2.660), (1.005, 2.660), (1.005, 3.085), (.655, 3.250), (.205, 3.250), (.205, 2.700), (.6, 2.660)], [0, .09, .07, .06, .07, .06, 0], 4)[:-1]
def pared(d0): return lambda x, z: d0+.0*np.asarray(x, float)
G_ = dict(radio=((.025, .025), (.025, .025)), guia=dentro(KB, .032), regiones=dict(luna=LUNA), pintura=pinta, paso=.2, zc=2.6, aristas=[[(0, S0), (W, S0)], [(0, S1), (W, S1)]])
FA = m.Frente(KB, C1+.045, pared(C1), **G_); FB = m.Frente(KB, L-C2+.045, pared(L-C2), **G_)
# ================= TEXTURA =================
MOD = [(4.80, 5.985), (6.04, 7.140), (7.185, 8.285), (8.335, 9.455)]     # pares de puertas del capo largo
def lado(A, i):
    A.rect(0, L, Z0-.05, ZE+.05, ROJO, r=.36); A.rect(0, L, S0, S1, CRE, r=.38)
    def puerta(a, c, z0=1.363, z1=2.335): A.linea([(a, z0), (c, z0), (c, z1), (a, z1)], 3, -1., True)
    def rejilla(a, c, z0=1.415, z1=1.640):
        [A.linea([(a, z), (c, z)], 1, -1.) for z in np.arange(z0, z1, .014)]; A.linea([(a, z0), (c, z0), (c, z1), (a, z1)], 2, .7, True)
    # ---- capo corto
    if i: [puerta(a, c) for a, c in ((.828, 1.734), (1.815, 2.745))]
    else: [puerta(a, c) for a, c in ((.835, 1.291), (1.291, 1.750), (1.816, 2.290), (2.290, 2.746))]; [rejilla(a, c) for a, c in ((1.873, 2.215), (2.359, 2.694))]
    # ---- capo largo: tres pares de puertas con rejillas, la tapa estrecha y la del radiador, con su persiana negra
    for k, (a, c) in enumerate(MOD):
        q = (a+c)/2 if k else None; puerta(a, c) if q is None else (puerta(a, q-.004), puerta(q+.004, c))
    [rejilla(a, c) for a, c in ((6.154, 6.518), (6.718, 7.081), (7.296, 7.662), (7.866, 8.219))]
    puerta(9.600, 9.950, 1.740, 2.270); A.linea([(9.655, 1.80), (9.895, 1.80), (9.895, 2.21), (9.655, 2.21)], 2, -.6, True); A.linea([(9.49, 1.363), (10.17, 1.363)], 2, -.7); puerta(10.190, 11.170, 1.800, 2.285); A.rect(10.215, 11.075, 1.405, 1.760, '#2b2320', h=-1.2)
    for a, c in ((10.24, 10.63), (10.66, 11.05)): [A.linea([(a, z), (c, z)], 2, .8) for z in np.arange(1.44, 1.75, .036)]
    # ---- cabina: puerta y junta de abajo
    A.linea([(2.866, 1.20), (2.866, 3.052), (3.376, 3.052), (3.376, 1.20)], 3, -1.1); A.linea([(2.866, 1.212), (3.376, 1.212)], 3, -1.1); A.linea([(3.415, 1.17), (3.415, 3.10)], 1, -.4)
    for d in np.arange(4.9, 11.2, .57): A.chorro(d-.1, d+.1, 1.40, .12, .07)
def techo(A): A.rect(0, L, -3, 0, '#c21a10', r=.4); [A.linea([(d, 0), (d, -.85)], 2, -.8) for d in (6.087, 9.862)]
def oxido(im, D, e):
    w, hh = im.size; h.texto(im, w*.02, hh*.42, 'Lü P 12.00 m   33.1 t', hh*.33, '#b5352a', an=.62, b='Sans-Regular'); h.texto(im, w*.02, hh*.90, 'v max 70 km/h  5.40 m', hh*.33, '#b5352a', an=.62, b='Sans-Regular')
ROT = {'zil': (1.00, .110, ROJO, 520, letrero('ZILLERTALBAHN', CRE, .72, .97, 'Sans-Bold')), 'd10': (.33, .135, ROJO, 520, letrero('D 10', CRE, .78, .88, 'Sans-Bold')), 'lack': (.27, .06, ROJO, 520, letrero('Lack. 10.03', CRE, .70, .82, 'Sans-Regular')), 'dat': (.80, .125, GRIS, 420, oxido)}
H = h.Hoja('T_ZB_D10', AQUI+'/salida', L, (1.12, 3.17), dict(caja=(ROJO, .36, 0), rojo_c=(ROJO, .36, 0), crema=(CRE, .4, 0), techo=(TEC, .55, .1), marco=(GRIS, .6, .05), raya_c=('#b8a878', .6, 0), raya_n=('#45433e', .6, 0), falda=('#45423c', .65, .05), panza=('#2c2b29', .75, 0), pisa=('#8a8a84', .6, .4), barra=('#5a5b5a', .45, .5), inox=('#b9bcbc', .25, .85), alu_v=('#c3c6c6', .3, .8), filo=('#a9c4bf', .15, .1), espejo=('#1c1d1e', .5, .05), espejo_l=('#aab4bb', .05, .95), bogie=('#4a463f', .75, .1), bajos=('#33312d', .75, .1), cofre=('#5b574f', .65, .1), dep=('#57534b', .55, .15), azul=('#3fa3cf', .4, 0), rojo_f=('#9a1210', .18, 0), rojo_d=('#b5241c', .5, 0), negro_b=(NEG, .6, .05), corru=('#4e4e4c', .7, .1), lila=('#5d4a56', .6, 0), interior=('#a7a79c', .7, 0), pupitre=('#3e4247', .6, 0), cable=('#1f1f1f', .7, 0)), 'caja', lado, techo, semitecho=1.0, c_techo='techo', frentes=dict(capo=(FC, 330), pared1=(FA, 200), pared2=(FB, 200)), rotulos=ROT, mugre=.8, mugre_techo=.9)
m.preparar(H); tex = m.tex
VP = lambda i: [ventana(2.930, 3.305, 2.348, 3.008, .13, marco='goma', ancho=.030, alto=.012), ventana(3.560, 4.615, 2.355, 3.030, .10, marco='alu_v', ancho=.022, alto=.016, borde='goma')]
CAJAS = [m.Cuerpo(KC, FC.D, C1+.02, 2.60, None, ((), ()), techo=True), m.Cuerpo(KC, C2-.02, L-FC.D, 2.60, None, ((), ()), techo=True)]
CAB = m.Cuerpo(KB, FA.D, L-FB.D, ZE, None, [VP(0), VP(1)], forros=((FA.D, L-FB.D, 1.5, 3.1),), techo=False, fondo='panza')
# ================= CAPOS =================
def contorno(k, dfin, n=3, r=.070):
    """planta de un capo por fuera, de un costado al otro, separada k"""
    a = WC+k; f = F1-k; rr = r+k; q = [(a-rr+rr*sin(t), f+rr-rr*cos(t)) for t in np.linspace(pi/2, 0, n+1)]; q = [(a, dfin)]+q; return q+[(-x, d) for x, d in q[::-1]]
def ceja(P, Y, dfin, z0, z1, k, col, n):
    """el reborde de la tapa del capo, que da la vuelta por el frente"""
    A, B = contorno(k, dfin, n), contorno(-.004, dfin, n)
    for (a, c), (e, f), (g, i), (j, l) in zip(A, A[1:], B, B[1:]):
        nn = V(((a+e)/2, 0, 0)) if abs(c-f) > abs(a-e)*2 else V(((a+e)*.5 if abs(a-e) < .3 else 0, -abs(a-e), 0)); m.lamina(P, [(a, Y(c), z0), (e, Y(f), z0), (e, Y(f), z1), (a, Y(c), z1)], col, nn); m.lamina(P, [(a, Y(c), z1), (e, Y(f), z1), (j, Y(l), z1+.012), (g, Y(i), z1+.012)], col, (0, 0, 1)); m.lamina(P, [(a, Y(c), z0), (e, Y(f), z0), (j, Y(l), z0-.004), (g, Y(i), z0-.004)], col, (0, 0, -1))
def luz(o, x, z, d, lente, r=.083):
    P = o.P; y = d-E1; P.lathe((x, y, z), (0, -1, 0), [(r, 0), (r, .022), (r*.90, .034)], 20 if o.d1 else 10 if o.d2 else 6, 'rojo_c', False);
    P.lathe((x, y-.026, z), (0, -1, 0), [(r*.90, 0), (r*.90, .022), (r*.76, .028)], 20 if o.d1 else 10 if o.d2 else 6, 'inox', False); P.lathe((x, y-.026, z), (0, -1, 0), [(r*.77, .022), (r*.45, .034), (0, .038)] if o.d1 else [(r*.77, .024), (0, .034)], 18 if o.d1 else 9 if o.d2 else 6, lente)
def punta(o, i):
    """un extremo entero: frente del capo, luces, viga, chapa rayada, enganche, mangueras, estribos y barandillas"""
    P = o.P; d1, d2 = o.d1, o.d2; y = lambda d: d-E1; m.pon_frente(o, FC, {}, 'capo', 0, None)
    for s in (1, -1): luz(o, s*.664, 1.757, F1, '$faro'); luz(o, s*.660, 1.556, F1, 'rojo_f', .080)
    # ---- faro alto en su caja, empotrado en la tapa
    n = 24 if d1 else 12 if d2 else 7; x = -.075; P.lathe((x, y(.80), 2.520), (0, -1, 0), [(.092, 0), (.092, .315), (.084, .328)], n, 'rojo_c', False); P.lathe((x, y(.473), 2.520), (0, -1, 0), [(.084, 0), (.084, .016), (.072, .022)], n, 'inox', False); P.lathe((x, y(.473), 2.520), (0, -1, 0), [(.073, .016), (.045, .028), (0, .033)] if d1 else [(.073, .018), (0, .030)], n, '$faro')
    if d2:
        P.box((.02, y(F1)-.045, 2.075), (.17, y(F1)-.012, 2.105), 'rojo_c', 0); P.box((.02, y(F1)-.02, 2.07), (.05, y(F1), 2.11), 'rojo_c', 0)
        for x, z in ((-.531, 2.18), (.531, 2.18), (-.531, 1.51), (.531, 1.51)): P.cyl((x, y(F1)-.010, z-.045), (x, y(F1)-.010, z+.045), .013, 7 if d1 else 4, 'rojo_c')
        # barra que cruza bajo la tapa, y las de los costados
        w = C1-.04 if i == 0 else L-C2-.04; P.tube([(-WC-.08, y(w), 2.375), (-WC-.08, y(.565), 2.375), (WC+.08, y(.565), 2.375), (WC+.08, y(w), 2.375)], .016, 8 if d1 else 5, 'barra', bend=.09); [P.cyl((s*WC, y(d), 2.375), (s*(WC+.08), y(d), 2.375), .008, 5, 'barra') for s in (1, -1) for d in np.linspace(1.15, w-.15, 3 if i == 0 else 7)]; [P.cyl((x, y(.565), 2.375), (x, y(F1)+.01, 2.375), .008, 5, 'barra') for x in (-.68, 0, .68)]
        
    # ---- viga con las esquinas redondas y su pestana
    q = [(-1.178, .90), (-1.178, F0+.055), (-1.162, F0+.016), (-1.123, F0), (1.123, F0), (1.162, F0+.016), (1.178, F0+.055), (1.178, .90)]; q = q if d2 else [q[0], q[1], q[3], q[4], q[6], q[7]]
    for (a, c), (e, f) in zip(q, q[1:]):
        nn = V(((a+e)/2 if abs(e-a) < 1 else 0, -abs(e-a)*3 if abs(e-a) > .001 else 0, 0)); m.lamina(P, [(a, y(c), 1.112), (e, y(f), 1.112), (e, y(f), 1.337), (a, y(c), 1.337)], 'marco', nn)
        if d2: k = 1.010; m.lamina(P, [(a*k, y(c)-.012, 1.112), (e*k, y(f)-.012, 1.112), (e*k, y(f)-.012, 1.140), (a*k, y(c)-.012, 1.140)], 'marco', nn); m.lamina(P, [(a*k, y(c)-.012, 1.140), (e*k, y(f)-.012, 1.140), (e, y(f), 1.143), (a, y(c), 1.143)], 'marco', (0, 0, 1))
    m.lamina(P, [(a, y(c), 1.337) for a, c in q], 'pisa', (0, 0, 1)); m.lamina(P, [(a, y(c), 1.112) for a, c in q], 'panza', (0, 0, -1))
    for s in (1, -1): m.lamina(P, [(s*1.178, y(.90), 1.112), (s*1.0, y(.90), 1.112), (s*1.0, y(.90), 1.337), (s*1.178, y(.90), 1.337)], 'marco', (0, 1, 0))
    # ---- chapa del testero, con las rayas de aviso
    G = [(-1.170, 1.115), (-1.168, 1.020), (-.980, .335), (.980, .335), (1.168, 1.020), (1.170, 1.115)]; yt = y(.644); P.prism(G[::-1], 'y', yt, yt+.020, 'falda', 0); pol = Polygon(G).buffer(-.004)
    for s in (1, -1):
        for k in range(7):
            z = 1.62-.262*k; g = pol.intersection(Polygon([(s*1.25, z), (s*.475, z-.80), (s*.475, z-.80-.140), (s*1.25, z-.140)]))
            if g.geom_type == 'Polygon' and g.area > .002: m.lamina(P, [(x, yt-.003, c) for x, c in list(g.exterior.coords)[:-1]], 'raya_c', (0, -1, 0))
        # quitapiedras, estribo de rejilla y chapas del costado de la punta
        P.box((s*.93, y(.644), .345), (s*1.125, y(1.13), .385), 'pisa', 0)
        q = [(.66, .86), (.66, 1.112), (.90, 1.112), (.90, 1.332), (1.245, 1.332), (1.245, .985), (1.20, .95)]; m.lamina(P, [(s*1.045, y(a), c) for a, c in q], 'marco', (s, 0, 0)); m.lamina(P, [(s*1.040, y(a), c) for a, c in q], 'panza', (-s, 0, 0))
        q = [(.955, .885), (1.205, .955), (1.205, .385), (.955, .385), (.925, .60)]; m.lamina(P, [(s*1.052, y(a), c) for a, c in q], 'cofre', (s, 0, 0)); m.lamina(P, [(s*1.046, y(a), c) for a, c in q], 'panza', (-s, 0, 0))
        if d2:
            P.lathe((s*1.047, y(1.030), 1.018), (s, 0, 0), [(.060, .004), (.050, .004), (.050, 0), (0, 0)], 14 if d1 else 8, 'negro_b'); q = [(.98, .772), (1.17, .772)]+[(1.075+.095*cos(t), .80+.075*sin(t)) for t in np.linspace(0, pi, 7)]; m.lamina(P, [(s*1.054, y(a), c) for a, c in q], 'negro_b', (s, 0, 0))
        P.box((s*.86, y(.665), .40), (s*1.04, y(1.20), 1.10), 'panza', 0); P.box((s*.78, y(.89), 1.318), (s*1.045, y(1.25), 1.332), 'pisa', 0)
    q = [(y(.700), .315), (y(.640), .225), (y(.610), .125), (y(.630), .125), (y(.665), .225), (y(.725), .315)]; P.prism(q, 'x', -.93, .93, 'falda', 0); [P.box((x-.04, y(.70), .28), (x+.04, y(.80), .60), 'panza', 0) for x in (-.62, .62)]
    # ---- enganche de aro, con su caja y el eslabon colgado
    z = .560; ro = m.rr((-.150, z-.116), (.150, z+.116), .062, 4 if d1 else 2 if d2 else 1); ri = m.rr((-.088, z-.056), (.088, z+.056), .025, 4 if d1 else 2 if d2 else 1); N = len(ro)
    for ya, nn in ((y(0), -1), (y(.085), 1)): [m.lamina(P, [(ro[j][0], ya, ro[j][1]), (ro[(j+1) % N][0], ya, ro[(j+1) % N][1]), (ri[(j+1) % N][0], ya, ri[(j+1) % N][1]), (ri[j][0], ya, ri[j][1])], 'cofre', (0, nn, 0)) for j in range(N)]
    for R, e in ((ro, 1), (ri, -1)):
        for j in range(N): a, c = R[j], R[(j+1) % N]; m.lamina(P, [(a[0], y(0), a[1]), (c[0], y(0), c[1]), (c[0], y(.085), c[1]), (a[0], y(.085), a[1])], 'cofre', (e*(a[0]+c[0]), 0, e*(a[1]+c[1]-2*z)))
    for s in (1, -1): P.box((s*.085, y(.085), z-.085), (s*.125, y(.46), z+.085), 'cofre', 0)
    P.box((-.14, y(.44), z-.10), (.14, yt, z+.10), 'cofre', .01 if d1 else 0); P.box((-.30, y(.615), z-.09), (.30, yt, z+.095), 'cofre', 0); P.box((-.36, y(.56), z+.10), (.02, yt, z+.115), 'cofre', 0)
    if d2:
        [P.cyl((x, y(.60), z+e), (x, y(.585), z+e), .022, 6, 'hierro') for x in (-.24, .24) for e in (-.045, .055)]; P.cyl((0, y(.30), z-.13), (0, y(.30), z+.16), .022, 8, 'hierro')
        for zz in (.515, .395): P.lathe((-.10, y(.425), zz), (0, -1, 0), [(.030, 0), (.055, 0), (.055, .025), (.030, .025), (.030, 0)], 12 if d1 else 7, 'hierro')
        # ---- toma azul, cerradura, placa roja y tubos porta banderas
        P.box((-.665, y(F0)-.02, 1.205), (-.535, y(F0), 1.325), 'azul', .006 if d1 else 0); P.cyl((-.60, y(F0)-.01, 1.275), (-.575, y(F0)-.125, 1.225), .045, 12 if d1 else 7, 'inox'); P.cyl((-.578, y(F0)-.105, 1.232), (-.572, y(F0)-.135, 1.219), .055, 12 if d1 else 7, 'azul')
        P.box((-.90, y(F0)-.02, 1.255), (-.78, y(F0), 1.275), 'barra', 0); P.box((-.015, y(F0)-.03, 1.165), (.045, y(F0), 1.215), 'rojo_d', 0); [P.cyl((x, y(.60), .69), (x, y(.60), .97), .022, 8 if d1 else 5, 'cofre') for x in (-.945, -.862)]; P.box((-.985, y(.62), .72), (-.84, yt, .93), 'falda', 0)
        # ---- manguera de vacio, dos de freno con grifos rojos y los cables del telemando
        n = 9 if d1 else 5; P.tube([(-.46, yt, 1.075), (-.41, y(.52), 1.065), (-.30, y(.44), .92), (-.235, y(.40), .76), (-.27, y(.41), .64), (-.44, y(.44), .600), (-.56, y(.45), .600)], .036, n, 'corru', bend=.07); P.cyl((-.52, y(.445), .600), (-.585, y(.45), .600), .046, n, 'cofre')
        if d1: [P.lathe((a, e, c), g, [(.036, -.005), (.041, 0), (.036, .005)], 9, 'corru', False) for a, e, c, g in [(-.41+(.11)*t, y(.52-.08*t), 1.065-.145*t, (.55, .3, -.75)) for t in np.linspace(.1, 1, 6)]+[(-.30+.065*t, y(.44-.04*t), .92-.16*t, (.35, .2, -.9)) for t in np.linspace(.1, .9, 6)]]
        for x0, x1, zl, k in ((-.04, .46, .62, 0), (.09, .64, .68, 1)):
            P.cyl((x0, yt, 1.0), (x0, y(.57), 1.0), .026, 7, 'rojo_d'); P.cyl((x1, yt, 1.035), (x1, y(.55), 1.035), .032, 7, 'rojo_d'); P.viga((x1, y(.56), 1.05), (x1-.05, y(.54), 1.17), .022, .010, (0, -1, 0), 'rojo_d', 0)
            P.tube([(x0, y(.58), 1.0), (x0+.04, y(.49), .98), (x0+.22, y(.42), zl+.09), ((x0+x1)/2+.10, y(.40), zl), (x1-.01, y(.43), zl+.10), (x1+.01, y(.50), .93), (x1, y(.555), 1.025)], .020, n, 'lila' if k == 0 else 'corru', bend=.10)
        P.box((.62, y(F0)-.045, 1.20), (.77, y(F0), 1.345), 'barra', .012 if d1 else 0); P.box((.90, y(F0)-.05, 1.195), (1.03, y(F0), 1.335), 'barra', .012 if d1 else 0); P.cyl((.695, y(F0)-.045, 1.255), (.695, y(F0)-.09, 1.20), .042, n, 'cofre'); P.tube([(.76, y(.55), 1.30), (.83, y(.53), 1.285), (.91, y(.55), 1.32)], .016, 6, 'barra', bend=.03)
        P.tube([(.90, y(.56), 1.22), (.86, y(.52), 1.10), (.84, y(.47), .80), (.86, y(.45), .56), (.94, y(.45), .485), (1.03, y(.45), .56), (1.055, y(.46), .72), (1.02, y(.50), .96), (.965, y(.54), 1.12), (.965, y(.56), 1.21)], .021, n, 'cable', bend=.09)
    # ---- barras de mano de las esquinas y de la plataforma
    for s in (1, -1):
        r = .019; n = 8 if d1 else 5 if d2 else 3; P.tube([(s*1.055, y(.555), 2.062), (s*1.055, y(.555), 1.21), (s*1.055, y(F0+.01), 1.175)], r, n, 'barra', bend=.03); P.tube([(s*1.125, y(1.40), 2.062), (s*1.125, y(1.40), 1.27), (s*1.125, y(1.30), 1.205)], r, n, 'barra', bend=.06)
        if d2: P.box((s*1.115, y(1.27), 1.17), (s*1.135, y(1.34), 1.24), 'marco', 0); P.box((s*1.02, y(F0)-.012, 1.15), (s*1.09, y(F0), 1.20), 'marco', 0)
# ================= CABINA, TECHO Y COSTADOS =================
def tejado(o):
    """chapa del techo, con los aleros y las viseras que vuelan sobre los parabrisas"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; PX = [(1.154, 3.112), (.690, 3.340), (0, 3.352), (-.690, 3.340), (-1.154, 3.112)]; DA, DB = (2.690, 2.396, 2.396, 2.396, 2.690), (C2+.055, C2+.40, C2+.40, C2+.40, C2+.055)
    for j in range(4):
        a, c = PX[j], PX[j+1]; nn = V((c[1]-a[1], 0, a[0]-c[0])); nn = nn if nn.z > 0 else -nn; q = [(a[0], Y(DA[j]), a[1]), (c[0], Y(DA[j+1]), c[1]), (c[0], Y(DB[j+1]), c[1]), (a[0], Y(DB[j]), a[1])]; m.lamina(P, [V(v) for v in q], 'techo', nn)
        for D_, e, w in ((DA, -1, C1), (DB, 1, C2)): z = -.018; m.lamina(P, [(a[0], Y(D_[j]), a[1]), (c[0], Y(D_[j+1]), c[1]), (c[0], Y(D_[j+1]), c[1]+z), (a[0], Y(D_[j]), a[1]+z)], 'techo', (0, e, 0)); m.lamina(P, [(a[0], Y(D_[j]), a[1]+z), (c[0], Y(D_[j+1]), c[1]+z), (c[0], Y(w), c[1]+z), (a[0], Y(w), a[1]+z)], 'rojo_c', -nn)
    for s in (1, -1): x = 1.154; m.lamina(P, [(s*x, Y(DA[0]), 3.112), (s*x, Y(DB[0]), 3.112), (s*x, Y(DB[0]), 3.094), (s*x, Y(DA[0]), 3.094)], 'techo', (s, 0, 0)); m.lamina(P, [(s*x, Y(DA[0]), 3.094), (s*x, Y(DB[0]), 3.094), (s*(W-.002), Y(DB[0]), 3.106), (s*(W-.002), Y(DA[0]), 3.106)], 'rojo_c', (0, 0, -1))
    [m.lamina(P, [(a, Y(C1+.03), za), (c, Y(C1+.03), zc), (c, Y(C2-.03), zc), (a, Y(C2-.03), za)], 'forro', (0, 0, -1)) for a, za, c, zc in ((-1.07, 3.10, -.68, 3.285), (-.68, 3.285, .68, 3.285), (.68, 3.285, 1.07, 3.10))]
    # ---- conducto entre los parabrisas, con la rejilla arriba a los lados
    for e, w, f in ((1, C1, 2.400), (-1, C2, C2+.42)):
        a, c = sorted((Y(w), Y(f))); P.box((-.185, a, 2.62), (.185, c, 3.330), 'rojo_c', 0)
        if d2: [P.box((s*.183, (a+c)/2-.10, 3.235), (s*.187, (a+c)/2+.10, 3.305), 'negro_b', 0) for s in (1, -1)]; P.box((-.20, a-.004, 2.625), (.20, c+.004, 2.655), 'rojo_c', 0)
    if not d2: return
    for x, d in ((-.50, 3.05), (.50, 3.05), (-.55, 4.45), (.55, 4.45)): P.tube([(x, Y(d)-.05, 3.33), (x, Y(d)-.05, 3.40), (x, Y(d)+.05, 3.40), (x, Y(d)+.05, 3.33)], .011, 6 if d1 else 4, 'negro_b', bend=.045)
    P.box((-.70, Y(3.92), 3.32), (-.58, Y(4.06), 3.41), 'negro_b', .01 if d1 else 0); P.box((.25, Y(3.45), 3.34), (.62, Y(3.95), 3.41), 'negro_b', .02 if d1 else 0); p.antena(P, -.62, Y(3.65), 3.33, .42)
def espejo(P, s, y, z, d1, cara):
    """retrovisor grande en su brazo"""
    P.box((s*1.015, y-.045, z-.200), (s*1.225, y+.045, z+.200), 'espejo', .022 if d1 else 0); m.lamina(P, [(s*x, y+cara*.047, c) for x, c in m.rr((1.035, z-.180), (1.205, z+.180), .02, 2)], 'espejo_l', (0, cara, 0)); P.tube([(s*1.12, y, z-.19), (s*1.12, y, z-.26), (s*1.07, y+cara*.05, z-.29), (s*1.06, y+cara*.36, z-.31)], .012, 6, 'inox', bend=.03)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; n = 8 if d1 else 5 if d2 else 3; [m.cuerpo(o, c) for c in CAJAS]; m.cuerpo(o, CAB); g = dict(marco='goma', ancho=.032, hondo=.008, alto=.014)
    for i, F in enumerate((FA, FB)): o.P.M = o.G.M = o.C.M = m.ROT if i else m.I4; m.pon_frente(o, F, dict(luna=g), f'pared{i+1}', 0, 1.5)
    o.P.M = o.G.M = o.C.M = m.I4; tejado(o)
    ceja(P, Y, C1, 2.392, 2.424, .034, 'rojo_c', 3 if d1 else 1); ceja(P, lambda d: -Y(d), L-C2, 2.392, 2.424, .034, 'rojo_c', 3 if d1 else 1)
    if d2:                                                               # por dentro: suelo, un pupitre a cada lado y los asientos
        P.box((-1.07, Y(C1+.04), 1.50), (1.07, Y(C2-.04), 1.53), 'suelo', 0)
        for y0, e, s in ((Y(C1+.05), 1, -1), (Y(C2-.05), -1, 1)): P.box((-1.04, y0, 1.53), (1.04, y0+e*.30, 2.38), 'pupitre', 0); P.box((s*.18, y0, 2.36), (s*1.04, y0+e*.42, 2.46), 'pupitre', .02 if d1 else 0); P.box((s*.36, y0+e*.02, 2.44), (s*.86, y0+e*.16, 2.60), 'negro_b', .02 if d1 else 0)
        for x, d, e in ((-.62, 3.72, 1), (.62, 3.86, -1)): P.box((x-.21, Y(d)-.21, 2.03), (x+.21, Y(d)+.21, 2.14), 'asiento', .04 if d1 else 0); P.box((x-.21, Y(d)+e*.17, 2.12), (x+.21, Y(d)+e*.27, 2.80), 'asiento', .04 if d1 else 0); P.cyl((x, Y(d), 1.53), (x, Y(d), 2.03), .05, 8, 'negro')
    for i, s in enumerate((1, -1)):
        S = p.S_(o, s, CAB); X = (s, 0, 0); C = lambda d, z, k=0.: V((s*(WC+k), Y(d), z))
        # ---- plataforma: chapa rayada, faldon del capo y bandas del bastidor
        for a, c in ((1.245, C1+.012), (C2-.012, L-1.245)):
            P.box((s*(WC-.02), Y(a), ZP-.012), (s*(W+.004), Y(c), ZP), 'pisa', 0); m.lamina(P, [(s*W, Y(a), Z0), (s*W, Y(c), Z0), (s*W, Y(c), ZP-.012), (s*W, Y(a), ZP-.012)], 'marco', X)
        for d, e in ((1.245, -1), (L-1.245, 1)): m.lamina(P, [(s*W, Y(d), .985), (s*1.04, Y(d), .985), (s*1.04, Y(d), ZP), (s*W, Y(d), ZP)], 'marco', (0, e, 0))
        m.lamina(P, [(s*W, Y(1.245), .985), (s*W, Y(L-1.245), .985), (s*W, Y(L-1.245), Z0), (s*W, Y(1.245), Z0)], 'marco', X); m.lamina(P, [(s*W, Y(1.245), .985), (s*W, Y(L-1.245), .985), (s*1.04, Y(L-1.245), .985), (s*1.04, Y(1.245), .985)], 'marco', (0, 0, -1)); m.lamina(P, [(s*1.04, Y(1.245), .985), (s*1.04, Y(L-1.245), .985), (s*1.04, Y(L-1.245), ZP-.02), (s*1.04, Y(1.245), ZP-.02)], 'panza', (-s, 0, 0))
        P.box((s*(W-.005), Y(1.245), Z0-.012), (s*(W+.012), Y(L-1.245), Z0+.004), 'marco', 0)
        p.r_lado(o, s, 'zil', 4.12, 1.872, x=W); p.r_lado(o, s, 'd10', 4.13, 2.112, x=W)
        # ---- escalera de la puerta
        for d in (2.60, 3.385): P.box((s*1.02, Y(d)-.010, .385), (s*1.10, Y(d)+.010, .985), 'cofre', 0)
        for z in (.755, .440): P.box((s*.93, Y(2.605), z-.035), (s*1.155, Y(3.38), z), 'pisa', 0)
        if not d2: continue
        p.rotulo(P, 'dat', V((s*(W+.003), Y(5.36), 1.243)), (0, s, 0), (0, 0, 1), X)
        for d, e, w in ((1.55, 1, C1), (L-1.55, -1, C2)):                 # letrero de la pintura, en la pared de la cabina
            if s < 0 and e > 0: p.rotulo(P, 'lack', V((-.965, Y(C1)-.004, 1.425)), (1, 0, 0), (0, 0, 1), (0, -1, 0))
        # ---- barra bajo la ventana y asas de la puerta
        p.asa(P, S(3.565, 2.262), S(4.62, 2.262), X, .055, .017, 'barra')
        for d in (2.845, 3.410): p.asa(P, S(d, 1.243), S(d, 2.222), X, .075, .017, 'barra')
        P.box(S(3.335, 1.98, 0), S(3.372, 2.24, .012), 'inox', 0); P.viga(S(3.355, 2.13, .035), S(3.27, 2.13, .035), .028, .020, X, 'inox', .004 if d1 else 0); P.box(S(3.35, 1.40, 0), S(3.375, 1.50, .015), 'inox', 0)
        P.lathe(S(3.13, 1.375, 0), X, [(.052, .002), (.045, .004), (0, .002)], 12 if d1 else 7, 'rojo_d')
        P.viga(S(4.14, 2.375, .004), S(4.14, 3.01, .004), .030, .020, X, 'alu_v', 0)
        for d in (4.105, 4.675):                                         # cristales cortavientos, a los lados de la ventana corredera
            for z, e in ((3.055, -1), (2.330, 1)): P.prism([(s*W, z), (s*(W+.075), z+e*.05), (s*W, z+e*.09)] if (s > 0) == (e < 0) else [(s*W, z), (s*W, z+e*.09), (s*(W+.075), z+e*.05)], 'y', Y(d)-.008, Y(d)+.008, 'rojo_d', 0)
            q = [S(d, 3.03, .025), S(d, 2.96, .055), S(d, 2.70, .135), S(d, 2.42, .055), S(d, 2.35, .025)]; P.tube(q, .0065, 4, 'filo')
        espejo(P, s, Y(2.52), 2.875, d1, 1); espejo(P, s, Y(C2+.27), 2.880, d1, -1)
        # ---- manillas, bisagras y argollas de los capos
        for d in ((1.02, 2.55) if s > 0 else (1.221, 2.217))+(5.438, 6.564, 7.700, 8.853): P.box(C(d-.055, 2.055, .012), C(d+.055, 2.083, .034), 'rojo_c', 0); P.box(C(d+.03, 2.05, 0), C(d+.055, 2.088, .02), 'rojo_c', 0)
        for d in (1.774, .815, 6.012, 7.162, 8.310, 9.475)+((2.76,) if s < 0 else ()): [P.cyl(C(d, z-.045, .008), C(d, z+.045, .008), .012, 6 if d1 else 4, 'rojo_c') for z in (2.17, 1.50)]
        for d in (1.25, 2.55, 5.40, 6.842, 8.344, 9.454, 11.02): P.tube([(s*.70, Y(d)-.055, 2.615), (s*.70, Y(d)-.055, 2.705), (s*.70, Y(d)+.055, 2.705), (s*.70, Y(d)+.055, 2.615)], .013, 6 if d1 else 4, 'rojo_d', bend=.04)
        # ---- gatos y sus topes en el bastidor, y ganchos de las cadenas
        for d in (3.342, 8.720): P.lathe(V((s*(W+.001), Y(d), 1.045)), X, [(.042, .008), (.034, .008), (.034, -.02), (0, -.02)] if d1 else [(.042, .004), (0, .003)], 12 if d1 else 7, 'negro_b'); P.prism([(Y(d)-.10, .985), (Y(d)+.10, .985), (Y(d)+.05, .915), (Y(d)-.05, .915)], 'x', *b.par(s*.90, s*1.09), 'cofre', 0)
        for d in ((9.25, 7.95, 6.75) if s < 0 else (8.4, 7.3)): P.tube([(s*1.06, Y(d), .985), (s*1.06, Y(d), .84), (s*1.11, Y(d), .81), (s*1.14, Y(d), .87)], .014, 5, 'cofre', bend=.03)
    # ---- limpiaparabrisas, tapas de los capos y el tubo blanco del deposito
    if d2:
        for k, F in enumerate((FA, FB)):
            o.P.M = m.ROT if k else m.I4; [p.limpia(o, F, 0, (s*.36, 3.275), (s*.50, 3.02), .46, s*24, 'negro_b', .03) for s in (1, -1)]; o.P.M = m.I4
        for a, c, w, e in ((10.05, 11.20, .52, .018), (6.62, 8.10, .55, .030), (1.15, 2.30, .50, .012)): P.box((-w, Y(a), 2.630), (w, Y(c), 2.645+e), 'rojo_c', .006 if d1 else 0)
        P.cyl((.66, Y(1.72), 2.60), (.66, Y(1.72), 2.83), .046, 10 if d1 else 6, 'blanco_p'); [P.box((.36, Y(2.05+.05*k), 2.65), (.62, Y(2.075+.05*k), 2.76), 'negro_b', 0) for k in range(4)]
        P.cyl((-.18, Y(7.35), 2.65), (-.18, Y(7.35), 2.78), .085, 14 if d1 else 7, 'negro_b')
def bajos(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; P.box((-.70, Y(1.0), .80), (.70, Y(L-1.0), 1.32), 'panza', 0); [P.box((-1.04, Y(d)-.03, 1.02), (1.04, Y(d)+.03, 1.31), 'panza', 0) for d in (1.3, 3.0, 4.6, 6.0, 7.4, 9.0, 10.7)]
    for s in (1, -1): P.box((s*.72, Y(1.25), 1.20), (s*1.04, Y(L-1.25), 1.315), 'panza', 0); [P.cyl((s*.80, Y(a), .775), (s*.80, Y(c), .775), .068, 12 if d1 else 6, 'bajos') for a, c in ((1.30, 4.50), (7.50, 10.70))]
    # ---- a la derecha, los dos depositos de aire; a la izquierda, el cofre de las baterias
    p.deposito(P, (-.905, Y(4.93), .595), (-.905, Y(6.63), .595), .192, 'dep', 24, 2); p.deposito(P, (-.52, Y(5.0), .400), (-.52, Y(6.45), .400), .170, 'dep', 18, 2); p.cofre(P, (.55, Y(5.076), .475), (1.055, Y(6.367), .82), 'marco', (), .012)
    if d2:
        P.box((1.056, Y(5.70), .49), (1.062, Y(5.72), .81), 'panza', 0); [P.box((1.055, Y(d)-.04, .455), (1.085, Y(d)+.04, .53), 'cofre', 0) for d in (5.24, 5.58, 5.88, 6.22)]; P.box((1.075, Y(4.25), .638), (1.095, Y(4.77), .92), 'inox', 0)
        for d in (5.35, 6.25): P.box((-1.02, Y(d)-.03, .75), (-.80, Y(d)+.03, 1.0), 'panza', 0)
        [p.deposito(P, (-.93, Y(a), .90), (-.93, Y(c), .90), .075, 'dep', 12, 2) for a, c in ((7.72, 8.52), (10.32, 11.0))]; P.cyl((-.98, Y(10.32), .32), (-.98, Y(10.32), .96), .025, 8, 'cofre')
        for s in (1, -1): b.tuberia(P, [(s*1.0, Y(1.5), .93), (s*1.02, Y(1.7), .90), (s*1.02, Y(L-1.7), .90)], .014); b.tuberia(P, [(s*1.02, Y(4.5), .90), (s*1.0, Y(4.6), .6), (s*.95, Y(4.75), .5)], .012)
def bogie(P):
    """bogie de brazos: cada eje va en un brazo de chapa que gira en el soporte de en medio, con el muelle encima y un amortiguador"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; par = b.par; e_ = EMP; r = RR
    for s in (1, -1):
        X = (s, 0, 0); xa, xb = s*.935, s*1.040
        for e in (1, -1):
            f = lambda q: [(e*a, c) for a, c in q][::e]
            q = f([(.33, .33), (.62, .30), (1.40, .30), (1.53, .32), (1.53, .53), (1.42, .545), (.80, .545), (.62, .50), (.33, .50)]); P.prism(q, 'x', *par(xa, xb), 'bogie', bv)
            if d2:
                m.lamina(P, [(s*1.043, a, c) for a, c in f([(.60, .36), (.74, .355), (.74, .485), (.60, .455)])], 'negro_b', X); y = e*e_
                P.lathe((s*1.035, y, r), X, [(.122, 0), (.122, .022), (.085, .03), (.080, .018), (0, .02)], 20 if d1 else 9, 'cofre'); d1 and [P.bolt((s*1.056, y+.104*cos(a), r+.104*sin(a)), X, .009, 'inox') for a in np.arange(.2, 2*pi, pi/4)]
                P.box((s*.94, e*1.50, .34), (s*1.055, e*1.56, .52), 'cofre', 0); d1 and [P.bolt((s*1.04, e*1.48, z), X, .010, 'inox') for z in (.36, .43, .50)]
                b.muelle(P, s*.985, e*.95, .555, .70, .075, .020, 2, 'cofre', False, True); P.box((s*.90, e*.62, .70), (s*1.05, e*1.30, .725), 'bogie', 0)
        # soporte de en medio, con el bulon, y el amortiguador
        P.prism([(-.60, .70), (.60, .70), (.42, .615), (.36, .36), (.14, .275), (-.14, .275), (-.36, .36), (-.42, .615)], 'x', *par(s*.925, s*1.055), 'bogie', bv)
        if d2:
            [P.lathe((s*1.050, y, .42), X, [(.052, 0), (.052, .022), (.03, .03), (.03, .042), (0, .044)], 12 if d1 else 7, 'cofre') for y in (-.33, .33)]; b.amortiguador(P, (s*1.10, -.10, .78), (s*1.10, -.10, .36), .040, 'cofre', 'inox'); P.box((s*1.05, -.15, .33), (s*1.13, -.05, .385), 'cofre', 0); P.box((s*1.05, -.15, .76), (s*1.13, -.05, .80), 'cofre', 0); P.box((s*1.09, -.02, .385), (s*1.15, .06, .475), 'cofre', 0)
            P.viga((s*.955, -1.42, .205), (s*.955, -.20, .215), .05, .018, X, 'cofre', 0); P.viga((s*.955, 1.42, .205), (s*.955, .20, .215), .05, .018, X, 'cofre', 0); [P.box((s*.93, y-.03, .19), (s*.985, y+.03, .31), 'cofre', 0) for y in (-1.25, -.35, .35, 1.25)]
            P.tube([(s*1.045, -1.20, .40), (s*1.09, -.92, .38), (s*1.08, -.72, .52), (s*1.02, -.66, .88)], .010, 5, 'goma', bend=.10)
            P.box((s*.90, -1.93, .40), (s*1.03, -1.66, .68), 'cofre', .01 if d1 else 0); P.tube([(s*.95, -1.70, .40), (s*.88, -1.62, .20), (s*.835, -1.53, .09)], .014, 5, 'hierro', bend=.05)
    b.traviesas(P, (-1.50, 1.50), .36, .52, .94, .04); b.traviesas(P, (0,), .34, .68, .93, .20); P.cyl((0, 0, .40), (0, 0, .85), .20, 14, 'hierro'); b.zapatas(P, (-e_, e_), r); b.motores(P, (-e_, e_), r, (1, -1), .24)
def dibuja(o): costados(o); bajos(o); m.extremos(o, punta)
E_ = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E_, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E_, r=RR, giro=True)]
U = m.Maquina('ZB_D10', 'modelos/locomotoras/zb_d10', AQUI+'/salida', H, L, W, ZT, BO, dibuja, ze=1.05, ancho_total=2.56)
DATOS = dict(id='zb_d10', nombre='Zillertalbahn D 10', tipo='diesel', potencia_kw=470, esfuerzo_arranque_kn=110, velocidad_max_kmh=70, masa_t=33.1, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=420000, alquiler_mensual=6500, mantenimiento_km=1.1, notas='Diésel hidráulica de vía estrecha del ferrocarril del Zillertal, en el Tirol. La construyó Đuro Đaković en 1970 para las líneas de 760 mm de Yugoslavia, donde era la 740-007, y llegó a Austria en 1980. Es como iba hacia 2007, con el motor Jenbacher de 470 kW. La longitud, la masa y la velocidad son las que lleva pintadas; el esfuerzo de arranque es el de la serie 740. En el juego rueda por vía ibérica, así que las ruedas van más separadas que las de verdad. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'trasera': ((7.4, L/2+6.0, 2.5), (.3, L/2-4.6, 1.7), 40, (1500, 900)), 'derecha': ((-8.0, -L/2-3.8, 2.9), (-.3, -L/2+5.0, 1.6), 40, (1500, 900))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/zb_d10', DATOS, VISTAS, 100, cabinas=1)
