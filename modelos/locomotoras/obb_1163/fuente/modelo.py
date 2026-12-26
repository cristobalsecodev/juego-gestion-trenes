"""Serie 1163 de los ferrocarriles austriacos, la 016: datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, capo corto (el de los radiadores) hacia -Y. Distancias d desde el plano de topes delantero. Medidas de cinco fotos de los cuatro lados ajustadas a la vez (error medio de 2 px), con las cotas de la hoja de datos de la OBB."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, RR, W = 16.400, 8.100, 1.400, .5725, 1.450
E1 = L/2; WC, ZP, ZC, ZE, ZT = .950, 1.440, 1.915, 3.620, 4.000          # semiancho de los capos; plataforma, cinta roja, alero y techo de la cabina
F0, F1, N0, N1 = .390, 1.290, 1.545, 1.545                               # caja de los faros, frente del capo y donde acaba su chaflan
ROJO, GRIS, HUM, HUM2, NEG, AMA = '#c9251c', '#cdceca', '#4b4d50', '#63686d', '#1a1b1c', '#e8c22a'
KC = [(WC, 1.455), (WC, 2.775), (.900, 2.845), (.60, 2.862), (0, 2.868)]
KB = [(1.405, 1.470), (W, ZC), (W, 2.75), (1.405, ZE), (0, ZE+.001)]
# ================= TESTEROS DE LA CABINA =================
D1, D2 = 6.520, L-9.100
def muro(d0, k): return lambda x, z: d0-(np.maximum(np.asarray(z, float), 1.47)-2.87)*k+.040*np.clip(np.abs(np.asarray(x, float)), 0, 1.45)**2
f1, f2 = muro(5.865, .262), muro(6.795, .245)
LUNA = m.arco([(.8, 2.875), (1.318, 2.875), (1.285, 3.625-.01), (.285, 3.625-.01), (.250, 2.875), (.8, 2.875)], [0, .07, .05, .05, .07, 0], 4)[:-1]; LUNA = [(x, z*.985+.045) if False else (x, z) for x, z in LUNA]
OJO = m.arco([(1.18, 2.43), (1.350, 2.43), (1.350, 2.805), (1.030, 2.805), (1.030, 2.43), (1.18, 2.43)], [0, .09, .09, .09, .09, 0], 4)[:-1]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def pinta(X, D_, Z, A):
    r = m.rgb; ax = np.abs(X); c = np.broadcast_to(r(GRIS), X.shape+(3,)).copy(); c = m.mix(c, r(ROJO), aa(ZC-Z)); g = 6.230+(3.56-Z)*.255; c = m.mix(c, r(HUM), aa(Z-2.752)*aa(D_-g)); c = m.mix(c, r('#46464b'), aa(1.352-ax)*aa(Z-2.845)*aa(6.35-D_)); return c, np.where(Z > 2.845, .5, .4).astype(np.float32), None
def pinta2(X, D_, Z, A):
    r = m.rgb; ax = np.abs(X); c = np.broadcast_to(r(GRIS), X.shape+(3,)).copy(); c = m.mix(c, r(ROJO), aa(ZC-Z)); g = 6.975+(3.56-Z)*.385; c = m.mix(c, r(HUM), aa(Z-2.752)*aa(D_-g)); c = m.mix(c, r('#46464b'), aa(1.352-ax)*aa(Z-2.845)*aa(7.05-D_)); return c, np.where(Z > 2.845, .5, .4).astype(np.float32), None
G_ = dict(aristas=[[(0, ZC), (1.33, ZC), ('l', 6.45, ZC)]], relieve=[([(-.215, 2.86), (-.215, 3.6)], False, 1), ([(.215, 2.86), (.215, 3.6)], False, 1)], zc=2.7, paso=.16, radio=lambda x, z: (.004, .004) if z > 3.60 and abs(x) < 1.36 else (.062, .062))
FR1 = m.Frente(KB, D1, f1, regiones=dict(luna=LUNA, ojo=OJO), pintura=pinta, **G_); FR2 = m.Frente(KB, D2, f2, regiones=dict(luna=LUNA), pintura=pinta2, **{**G_, 'aristas': [[(0, ZC), (1.33, ZC), ('l', 7.2, ZC)]]})
# ================= TEXTURA =================
rayo = lambda A, d, z, k=1.: [A.poli([(d+a*k, z+c*k) for a, c in q], AMA) for q in ([(.035, .125), (-.035, .01), (.002, .01)], [(-.012, .02), (.035, .02), (-.02, -.09)], [(-.045, -.06), (-.028, -.135), (.012, -.07)])]
LIZQ = (10.094, 10.770, 11.147, 12.010, 12.842, 13.926, 14.05, 14.741); LDER = (10.16, 11.30, 12.08, 12.25, 12.91, 13.95, 14.67)
def nariz(A, f):
    """el gris de la punta de los capos y el final en cuna de la franja; f pasa de la distancia a la punta a d"""
    A.poli([(f(1.0), 2.70), (f(2.186), 2.70), (f(1.811), 1.662), (f(1.31), 1.880), (f(1.0), 1.880)], GRIS, r=.4)
def lado(A, i):
    A.rect(0, L, ZP, ZE+.05, ROJO, r=.38)
    A.rect(2.05, 6.6, 1.668, 1.918, GRIS); A.rect(9.0, L-2.05, 1.668, 1.918, GRIS)
    for f in (lambda d: d, lambda d: L-d): A.poli([(f(1.99), 1.60), (f(2.03), 1.925), (f(1.8), 1.925), (f(1.8), 1.60)], ROJO); A.poli([(f(1.935), 1.668), (f(2.025), 1.918), (f(2.2), 1.918), (f(2.2), 1.668)], GRIS); nariz(A, f)
    # ---- cabina: gris claro, rojo abajo y humo alrededor de las ventanas
    A.rect(D1-.12, L-D2+.12, 1.46, ZE+.05, GRIS, r=.4); A.rect(D1-.12, L-D2+.12, 1.46, ZC, ROJO, r=.38); A.poli([(6.23, 3.56), (6.435, 2.752), (L-7.286, 2.752), (L-6.975, 3.56), (L-6.95, 3.7), (6.20, 3.7)], HUM, r=.5)
    A.linea([(6.405, 3.60), (6.405, 1.775), (7.10, 1.775), (7.10, 3.60)], 3, -1.); A.linea([(7.10, 1.80), (7.10, 1.47)], 2, -.6); A.linea([(6.42, 1.60), (9.2, 1.60)], 2, -.6)
    A.rect(6.66, 6.86, 1.93, 1.99, '#55585a', h=-.4); A.rect(6.66, 6.86, 1.835, 1.915, '#8e1a14', h=-.4)
    for d in (7.20, 9.40-.09): rayo(A, d, 3.40, 1.05)
    rayo(A, 6.16+.02, 3.40, 1.05)
    # ---- capo largo: puertas, tapas de arriba y manetas
    q = LDER if i else LIZQ; zt = 2.625 if i else 2.580; A.linea([(L-D2, 1.497), (L-1.7, 1.497)], 2, -.8); A.linea([(L-6.9, zt), (L-1.75, zt)], 2, -.8); A.linea([(L-6.9, 2.765), (L-1.56, 2.765)], 2, -.6)
    for d in q: A.linea([(d, 1.497), (d, 2.765)], 2, -.8)
    for d in ((13.72, 13.02, 12.43, 11.72, 10.23) if i else (9.70, 10.47, 11.04, 11.87, 12.72, 13.80)): rayo(A, d, 2.27)
    rayo(A, L-2.06, 2.27)
    for a, c, z in (((9.86, 10.06, 2.10), (14.35, 14.55, 2.12)) if i else ((9.776, 9.983, 2.128), (10.195, 10.396, 2.129), (14.444, 14.638, 2.119))): A.rect(a, c, z, z+.29, GRIS if a > 14.4 else ROJO, h=-1.4); A.linea([(a, z), (c, z), (c, z+.29), (a, z+.29)], 3, -1., True)
    # ---- capo corto
    A.linea([(1.55, 1.497), (6.3, 1.497)], 2, -.8); A.linea([(1.56, 2.74), (6.0, 2.765)], 2, -.6)
    for d in ((1.53, 2.22, 2.95, 4.12) if i else (1.53, 2.19, 2.245, 2.87)): A.linea([(d, 1.497), (d, 2.74)], 2, -.8)
    for a, c in (((3.72, 3.94), (2.34, 2.50), (1.96, 2.12)) if i else ((1.93, 2.14), (2.28, 2.49))): A.rect(a, c, 2.10, 2.39, GRIS if a < 2.0 else ROJO, h=-1.4); A.linea([(a, 2.10), (c, 2.10), (c, 2.39), (a, 2.39)], 3, -1., True)
    if i: rayo(A, 3.66, 2.25); rayo(A, 2.57, 2.55)
    for d in np.arange(1.7, L-1.6, .83): A.chorro(d-.1, d+.1, 1.60, .14, .06)
def techo(A):
    A.rect(0, L, -1.25, 0, '#b3261e'); A.rect(0, L, -3., -1.25, HUM2, r=.5); A.rect(6.2, 9.6, -1.72, -1.25, '#4f5357', r=.6)
def pflatsch(fondo):
    def f(im, D, e):
        w, hh = im.size; k = hh/187*.98; cx, cy = w/2, hh/2; c = m_(ROJO); a = [(cx+(x-908)*k, cy+(y-811)*k) for x, y in [(1060, 718), (890, 718)]+[(890-72*sin(t), 790-72*cos(t)) for t in np.linspace(0, pi/2, 14)]+[(818, 823), (883, 823)]+[(907+24*cos(t), 813+24*sin(t)) for t in np.linspace(pi*.86, pi*1.5, 9)]+[(988, 788)]]
        D.polygon(a, fill=c); D.polygon([(2*cx-x, 2*cy-y) for x, y in a], fill=c)
    return f
m_ = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5))
NUM = '1163 016-7'
def topera(im, D, e):
    w, hh = im.size; h.texto(im, w/2, hh*.80, NUM, hh*.70, GRIS, an=1.16, b='Sans-Bold', centro=True)
ROT = {'num': (.95, .185, ROJO, 420, topera), 'numl': (.93, .175, ROJO, 380, letrero(NUM, GRIS, .74, .80, 'Sans-Bold')), 'pf': (.665, .415, GRIS, 420, pflatsch(GRIS)), 'pfl': (.60, .395, GRIS, 380, pflatsch(GRIS)), 'E': (.085, .11, ROJO, 380, letrero('E', GRIS, .9, .95, 'Sans-Bold')), 'med': (.62, .20, '#4e4f4b', 380, lineas(('|-16.40m-|     ÖBB', '-> 8.10m <-    80 t'), '#d9dad6', .72, 'Sans-Regular')), 'freno': (.95, .15, '#4e4f4b', 380, lineas(('1163   R 80   P 70   G 56   KE-GPR-E mZ', 'REV Lz 12.09.02      100  A'), '#d9dad6', .70, 'Sans-Regular')), 'sgp': (.42, .20, '#34406e', 380, letrero('SGP ABB', '#c9ccd6', .55, .9, 'Sans-Bold'))}
H = h.Hoja('T_OBB_1163', AQUI+'/salida', L, (1.42, 3.67), dict(caja=(ROJO, .38, 0), gris_c=(GRIS, .4, 0), rojo_c=(ROJO, .38, 0), rojo_t=('#b3261e', .45, 0), humo=(HUM, .5, .05), techo=(HUM2, .5, .1), visera=('#565a5f', .5, .1), panza=('#3a3b3e', .7, 0), basti=('#bdbcb2', .5, .05), falda=('#4e4f4b', .6, .05), reji=('#8f9493', .5, .4), rej_n=('#2a2b2b', .8, .1), rad=('#5a5e5e', .7, .2), alu_r=('#c2c6c4', .4, .45), pisa=('#8d8e88', .75, .3), inox=('#b9bdbd', .28, .85), bogie=('#4a4b47', .75, .1), bajos=('#363735', .75, .1), cofre=('#5b5d59', .65, .1), cil=('#a8a593', .5, .3), negro_b=(NEG, .6, .05), interior=('#8b9188', .7, 0), pupitre=('#3e4247', .6, 0), dep=('#5e605d', .5, .2), aislador=('#463a36', .35, .1), panto=('#5b5f62', .5, .4), rojo_f=('#a31512', .2, 0), cable=('#1f1f1f', .7, 0)), 'caja', lado, techo, semitecho=2.85, c_techo='techo', frentes=dict(muro1=(FR1, 230), muro2=(FR2, 230)), rotulos=ROT, mugre=.9, mugre_techo=1.0)
m.preparar(H); tex = m.tex
def huecos(i):
    r = [ventana(6.570, 6.992, 2.900, 3.487, .07, marco='negro_b', ancho=.03), ventana(7.350, 9.065, 2.760, 3.575, .11, marco='negro_b', ancho=.035, alto=.012)]
    return r
CAJAS = [m.Cuerpo(KC, N0, 6.300, 2.775, None, ((), ()), (5.79,)), m.Cuerpo(KC, L-7.200, L-N1, 2.775, None, ((), ()), (L-6.72,))]
CAB = m.Cuerpo(KB, D1, L-D2, ZE, None, [huecos(0), huecos(1)], forros=((D1, L-D2, 1.9, 3.6),), techo=False, fondo='panza')
# ================= CAPOS =================
def chapa(o, q, n, uv, ns=None):
    """poligono de la caja con la textura del costado o del techo, proyectada"""
    q = [V(a) for a in q]; n = V(n).normalized(); c = sum(((q[k]-q[0]).cross(q[k+1]-q[0]) for k in range(1, len(q)-1)), V()); ns = ns or [n]*len(q); q, ns = (q, ns) if c.dot(n) > 0 else (q[::-1], ns[::-1]); o.C.cara(q, ns, [uv(a) for a in q])
def punta(o, i):
    """frente de un capo: cara gris y roja, chaflanes a los lados y arriba, el emblema, el faro alto y la tapa del enganche"""
    P = o.P; d1, d2 = o.d1, o.d2; y = lambda d: d-E1; a, za, z0 = .907, 2.590, 1.455; L_ = (lambda d: L-d) if i else (lambda d: d); lat = lambda s: (lambda q: tex.uv_lado(L_(q.y+E1), q.z, (0 if s > 0 else 1) ^ i)); te = lambda q: tex.uv_techo(L_(q.y+E1), 1.1)
    for s in (1, -1):
        chapa(o, [(s*a, y(F1), z0), (s*WC, y(N0), z0), (s*WC, y(N0), 2.700), (s*a, y(F1), za)], (s*1, -.17, 0), lat(s)); chapa(o, [(s*a, y(F1), za), (s*WC, y(N0), 2.700), (s*WC, y(N0), 2.775), (s*.900, y(N0+.0), 2.845)], (s*.9, -.5, .5), te)
    chapa(o, [(-a, y(F1), za), (a, y(F1), za), (.900, y(N0), 2.845), (.60, y(N0), 2.862), (0, y(N0), 2.868), (-.60, y(N0), 2.862), (-.900, y(N0), 2.845)], (0, -.7, .7), te)
    m.lamina(P, [(-a, y(F1), ZC), (a, y(F1), ZC), (a, y(F1), za), (-a, y(F1), za)], 'gris_c', (0, -1, 0)); m.lamina(P, [(-a, y(F1), z0), (a, y(F1), z0), (a, y(F1), ZC), (-a, y(F1), ZC)], 'rojo_c', (0, -1, 0)); p.rotulo(P, 'pf', V((.02, y(F1)-.004, 2.268)), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    # faro alto en su caja
    if d2: P.prism([(y(F1-.02), 2.585), (y(F1-.02), 2.785), (y(N0+.05), 2.845), (y(N0+.05), 2.70)], 'x', -.135, .215, 'rojo_t', .006 if d1 else 0); foco(o, .04, 2.680, y(F1-.022), .205, .135)
    else: P.box((-.06, y(F1)-.02, 2.61), (.14, y(F1), 2.75), '$faro', 0)
    if d1: [P.viga((x0, y(F1)-.002, z0_), (x1, y(F1)-.002, z1_), .006, .004, (0, -1, 0), 'negro_b', 0) for x0, z0_, x1, z1_ in ((-.10, 1.93, -.10, 2.125), (.19, 1.93, .19, 2.125), (-.10, 2.125, .19, 2.125))]
def foco(o, x, z, y, w, hh, col=None):
    """faro o piloto rectangular"""
    P = o.P; q = m.rr((x-w/2, z-hh/2), (x+w/2, z+hh/2), .02, 2 if o.d1 else 1); m.lamina(P, [V((a, y-.004, c)) for a, c in q], col or '$faro', (0, -1, 0)); o.d2 and m.marco(P, q, lambda u, v, k=0.: V((u, y-.004-k, v)), -.004, .014, -.004, .012, 'negro_b')
def cabeza(o, i):
    """lo que lleva cada punta bajo el capo: caja roja con el numero y las luces, topera, topes, enganche, escalones y barandillas"""
    punta(o, i); P = o.P; d1, d2 = o.d1, o.d2; y = lambda d: d-E1; bv = .02 if d1 else 0
    P.box((-.873, y(F0), 1.412), (.873, y(F0+.17), 1.900), 'rojo_c', bv); P.box((-.873, y(F0-.004), 1.385), (.873, y(F0+.17), 1.415), 'gris_c', 0); p.rotulo(P, 'num', V((0, y(F0)-.004, 1.755)), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    for s in (1, -1): foco(o, s*.700, 1.758, y(F0), .19, .125); foco(o, s*.535, 1.758, y(F0), .10, .10, 'rojo_f')
    d2 and P.box((-.035, y(F0-.035), 1.455), (.045, y(F0), 1.585), 'alu_r', .008 if d1 else 0)
    # ---- plataforma, traviesa clara con sus cartelas y testero oscuro
    P.box((-.905, y(F0+.03), 1.405), (.905, y(1.62), ZP), 'pisa', 0); P.prism([(y(F0+.02), 1.385), (y(F0+.20), 1.215), (y(1.55), 1.185), (y(1.55), 1.405), (y(F0+.02), 1.405)], 'x', -.87, .87, 'basti', 0)
    if d2: [P.prism([(y(F0+.005), 1.385), (y(F0+.17), 1.19), (y(F0+.25), 1.19), (y(F0+.25), 1.385)], 'x', x-.012, x+.012, 'gris_c', 0) for x in (-.86, -.24, .24, .86)]
    q = [(-1.32, 1.070), (-1.18, 1.212), (1.18, 1.212), (1.32, 1.070), (1.32, .600), (1.08, .455), (-1.08, .455), (-1.32, .600)]; yt = y(.60); P.prism(q[::-1], 'y', yt, yt+.035, 'falda', 0)
    P.box((-.90, y(.64), .50), (.90, y(1.6), 1.20), 'bajos', 0)
    for s in (1, -1):
        P.box((s*.318, y(.40), .245), (s*1.080, y(.64), .455), 'falda', .012 if d1 else 0); d2 and P.lathe((s*.70, y(.398), .345), (0, -1, 0), [(.035, .0), (0, .003)], 12 if d1 else 7, 'negro_b')
        P.box((s*.68, yt-.05, .84), (s*1.07, yt, 1.25), 'cofre', .01 if d1 else 0); p.tope(P, s*.875, yt-.04, y(0), 1.050, .175, 'cofre', ancho=.235, base=.15, plato='negro_b', cesta=.145)
        if d2:
            m.lamina(P, [V((s*a, yt-.003, c)) for a, c in m.rr((.79, .555), (1.09, .82), .04, 2)], 'negro_b', (0, -1, 0)); P.cyl((s*.94, yt-.01, .70), (s*.94, yt-.09, .70), .055, 9, 'hierro'); P.tube([(s*1.17, yt, .86), (s*1.17, yt-.09, .84), (s*.98, yt-.09, .80), (s*.94, yt-.05, .74)], .012, 5, 'hierro', bend=.03)
            for x, g in ((.36, .50), (.48, .44)): p.manga(P, s*x, yt-.02, 1.12, g, lado=s)
            # ---- escalones de rejilla y sus costados
            for z, a, c, x0, x1 in ((1.180, .72, 1.42, .90, 1.16), (.850, .70, 1.40, 1.06, 1.36), (.520, .69, 1.39, 1.14, 1.40)): P.box((s*x0, y(a), z-.03), (s*x1, y(c), z), 'pisa', 0); P.box((s*(x1-.014), y(a), z-.045), (s*x1, y(c), z+.004), 'cofre', 0)
            P.box((s*.90, y(1.40), .49), (s*1.40, y(1.46), 1.18), 'falda', 0); P.box((s*1.36, y(1.40), .49), (s*1.42, y(1.66), 1.19), 'falda', 0); P.box((s*.88, y(.64), .52), (s*.91, y(1.42), 1.40), 'bajos', 0); P.prism([(y(.63), .60), (y(.63), 1.06), (y(.76), .90), (y(.72), .56)], 'x', *b.par(s*1.29, s*1.32), 'falda', 0); P.box((s*.88, y(F0+.2), 1.19), (s*.915, y(1.50), ZP-.02), 'basti', 0)
            P.lathe((s*1.02, y(1.05), .22), (0, 1, 0), [(0, 0), (.10, .0), (.13, .35), (.13, .55), (0, .55)], 10 if d1 else 6, 'bajos')
            # ---- arco de mano del costado
            P.tube([(s*1.405, y(1.462), 1.17), (s*1.405, y(1.462), 2.38), (s*1.405, y(1.640), 2.38), (s*1.405, y(1.640), 1.30)], .019, 8 if d1 else 5, 'inox', bend=.088); [P.box((s*1.37, y(e)-.03, z-.04), (s*1.43, y(e)+.03, z+.02), 'inox', 0) for e, z in ((1.462, 1.19), (1.640, 1.31))]
        else: P.box((s*1.36, y(1.40), .49), (s*1.42, y(1.66), 1.19), 'falda', 0); P.box((s*1.0, y(.7), .49), (s*1.38, y(1.4), .52), 'pisa', 0)
    # enganche: placa redonda atornillada, gancho y husillo
    P.lathe((0, yt, 1.055), (0, -1, 0), [(.235, 0), (.235, .03), (.175, .035), (.165, .01), (0, .01)], 22 if d1 else 10, 'hierro'); d1 and [P.bolt((.205*cos(t), yt-.03, 1.055+.205*sin(t)), (0, -1, 0), .016, 'cofre') for t in np.arange(0, 2*pi-.1, pi/7)]; p.husillo(P, yt-.02, 1.055, 'hierro')
    # ---- barandilla de delante: baja al testero por los dos lados
    r = .021; yb = y(.545); T = lambda *q: P.tube([V((a, yb-e, c)) for a, e, c in q], r, 8 if d1 else 5 if d2 else 3, 'inox', bend=.07 if d2 else 0)
    T((-1.235, -.03, 1.06), (-1.332, .0, 1.24), (-1.332, 0, 2.215), (-.90, 0, 2.532), (.90, 0, 2.532), (1.332, 0, 2.215), (1.332, 0, 1.24), (1.235, -.03, 1.06))
    if d2:
        for x in (-.754, .018, .754): P.cyl((x, yb, 1.90), (x, yb, 2.532), .017, 8 if d1 else 5, 'inox'); P.box((x-.075, yb-.05, 1.895), (x+.075, yb+.05, 1.918), 'inox', 0)
        for s in (1, -1): P.cyl((s*.86, yb, 1.770), (s*1.332, yb, 1.770), .017, 8 if d1 else 5, 'inox'); P.box((s*.868, yb-.05, 1.70), (s*.890, yb+.05, 1.84), 'inox', 0); P.box((s*1.18, yt-.02, 1.02), (s*1.30, yt, 1.10), 'inox', 0)
        P.box((-.02, yb-.06, 2.31), (.075, yb-.02, 2.44), 'alu_r', .008 if d1 else 0)
def capos(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for c in CAJAS: m.cuerpo(o, c)
    # ---- barandillas del borde de los capos
    for s in (1, -1):
        for pts in ([(1.52, 2.80), (2.35, 2.845), (4.5, 2.885), (5.70, 2.89)], [(L-1.52, 2.80), (L-2.35, 2.875), (L-4.5, 2.895), (9.80, 2.895)]):
            P.tube([V((s*.885, Y(d), z)) for d, z in pts], .017, 7 if d1 else 4 if d2 else 3, 'rojo_t'); d1 and [P.viga(V((s*.885, Y(d), 2.885)), V((s*.86, Y(d), 2.835)), .03, .014, (0, 1, 0), 'rojo_t', 0) for d in np.linspace(min(pts[0][0], pts[-1][0])+.85, max(pts[0][0], pts[-1][0])-.85, 4)]
        S = lambda d, z, k=0.: V((s*(WC+k), Y(d), z)); X = (s, 0, 0)
        def rejilla(d0, d3, z0, z1, n, col='alu_r', fondo='rej_n', vert=True, g=.045, k=.022):
            m.lamina(P, [S(d0, z0, .004), S(d3, z0, .004), S(d3, z1, .004), S(d0, z1, .004)], fondo if d2 else 'reji', X)
            if not d2: return
            m.marco(P, [(d0, z0), (d3, z0), (d3, z1), (d0, z1)], S, -g, .0, -.002, k, col); n = n if d1 else 0
            for t in (np.arange(n)+.5)/max(n, 1): P.box(S(d0+(d3-d0)*t-.011, z0+.02, .002), S(d0+(d3-d0)*t+.011, z1-.02, k-.004), 'alu_r', 0) if vert else P.box(S(d0+.03, z0+(z1-z0)*t-.010, .002), S(d3-.03, z0+(z1-z0)*t+.010, k-.004), 'alu_r', 0)
            if not n: m.lamina(P, [S(d0+g, z0+g, .008), S(d3-g, z0+g, .008), S(d3-g, z1-g, .008), S(d0+g, z1-g, .008)], 'reji', X)
        for a, c in ((1.576, 1.882), (2.531, 2.842)): rejilla(a, c, 1.631, 2.567, 5)
        if s > 0:                                                        # tres radiadores a la izquierda
            ra, rc = 2.931, 5.794; t = (rc-ra)/3
            for k in range(3): rejilla(ra+k*t+.008, ra+(k+1)*t-.008, 1.499, 2.742, 22, g=.03, k=.036, fondo='rad')
            if d2: [P.box(S(d-.022, z-.05, .03), S(d+.022, z+.05, .055), 'alu_r', 0) for d in (ra+t, ra+2*t, rc) for z in (1.62, 2.60)]
            for a, c in ((9.633, 10.071), (10.126, 11.123), (11.182, 11.977)): m.lamina(P, [S(a, 2.638, .003), S(c, 2.638, .003), S(c, 2.768, .003), S(a, 2.768, .003)], 'rej_n', X); d1 and [P.box(S(a, z, .003), S(c, z+.006, .008), 'cofre', 0) for z in (2.67, 2.70, 2.73)]
            p.r_lado(o, 1, 'E', 10.33, 2.50, x=WC)
        else:                                                            # persianas de lamas a la derecha
            rejilla(4.22, 4.85, 1.505, 2.690, 30, vert=False); rejilla(10.352, 10.801, 1.549, 2.537, 26, vert=False); m.lamina(P, [S(11.29, 2.64, .003), S(12.04, 2.64, .003), S(12.04, 2.765, .003), S(11.29, 2.765, .003)], 'rej_n', X)
        if d2:                                                           # manetas y bisagras
            for d, z, k in ((9.88, 2.26, 1), (10.30, 2.26, -1), (14.54, 2.26, 1), (2.03, 2.24, -1), (2.38, 2.24, 1)) if s > 0 else ((9.96, 2.25, 1), (14.45, 2.26, -1), (3.83, 2.24, 1), (2.42, 2.24, 1), (2.04, 2.24, -1)): P.viga(S(d-.05*k, z-.06, .018), S(d+.05*k, z+.03, .018), .03, .025, X, 'rojo_c', 0); P.cyl(S(d+.04*k, z+.02, -.004), S(d+.04*k, z+.02, .03), .022, 8 if d1 else 5, 'cofre')
            for d in LIZQ[2:6] if s > 0 else LDER[2:6]: d1 and [P.bolt(S(d+e, z, 0), X, .012, 'rojo_t') for e in (-.04, .04) for z in (1.53, 2.54)]
# ================= CABINA =================
def tejado(o):
    """alero volado, curvo en los testeros, faldon inclinado, techo y las dos tapas largas de los lados"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; n = 9 if d1 else 5 if d2 else 3; xs = np.linspace(-1, 1, n)
    def anillo(w, a, c, k, z, dz, e=0):
        A = [(w*t, a+k*t*t, z-dz*t*t) for t in xs]; B = [(w*t, c-k*t*t, z-dz*t*t) for t in xs[::-1]]; return [V((x, Y(d), zz)) for x, d, zz in A+B]
    R = [anillo(1.448, 5.385, 10.075, .30, 3.690, .075), anillo(1.450, 5.375, 10.085, .30, 3.735, .080), anillo(1.300, 5.625, 9.815, .245, 3.985, .105), anillo(.66, 5.95, 9.49, .06, 3.999, .018)]; uv = lambda q: tex.uv_techo(q.y+E1, 1.30+min(abs(q.x), 1.5))
    for A, B in zip(R[1:], R[2:]):
        N = len(A)
        nn = [(A[(j+1) % N]-A[j]).cross(B[j]-A[j]).normalized() for j in range(N)]; nn = [a if a.z > 0 else -a for a in nn]
        for j in range(N): a = nn[j] if j in (0, n) else (nn[j]+nn[j-1]).normalized(); c = nn[j] if (j+1) % N in (0, n-1, n, N-1) else (nn[j]+nn[(j+1) % N]).normalized(); a = nn[j] if j in (0, n-1, n, N-1) else a; chapa(o, [A[j], A[(j+1) % N], B[(j+1) % N], B[j]], nn[j], uv, [a, c, c, a])
    chapa(o, [v for v in R[-1]], (0, 0, 1), uv); N = len(R[0])
    for j in range(N): q = [R[0][j], R[0][(j+1) % N], R[1][(j+1) % N], R[1][j]]; c = (q[0]+q[1])/2-V((0, Y(7.7), q[0].z)); m.lamina(P, q, 'visera', (c.x, c.y, 0))
    f = lambda t, i: (V((1.40*t, Y((L-float(f2(1.40*t, 3.6))) if i else float(f1(1.40*t, 3.6))), 3.612)))
    for i, (A, sg) in enumerate(((R[0][:n], 1), (R[0][n:][::-1], 1))):
        for j in range(n-1): m.lamina(P, [A[j], A[j+1], f(xs[j+1], i), f(xs[j], i)], 'panza', (0, 0, -1))
    for s in (1, -1): m.lamina(P, [(s*1.448, Y(5.70), 3.615), (s*1.448, Y(9.76), 3.615), (s*1.39, Y(9.76), 3.612), (s*1.39, Y(5.70), 3.612)], 'panza', (0, 0, -1))
    m.lamina(P, [(-1.36, Y(5.95), 3.585), (1.36, Y(5.95), 3.585), (1.36, Y(9.5), 3.585), (-1.36, Y(9.5), 3.585)], 'forro', (0, 0, -1))
    z_ = lambda d: float(np.interp(d, [6.03, 6.25, 6.55, 7.0, 7.75, 8.5, 8.95, 9.25, 9.45], [3.955, 4.045, 4.110, 4.150, 4.165, 4.150, 4.110, 4.045, 3.955])); ds = [6.03, 6.25, 6.55, 7.0, 7.75, 8.5, 8.95, 9.25, 9.45] if d2 else [6.03, 6.55, 8.95, 9.45]
    for s in (1, -1): P.loft([[V((s*x, Y(d), z)) for x, z in ((1.225, 3.90), (1.215, max(3.905, z_(d)-.055)), (1.12, z_(d)), (.50, z_(d)+.012), (.44, 3.96))] for d in ds], 'techo'); d1 and P.box((s*1.20, Y(6.1), 3.895), (s*1.255, Y(9.4), 3.925), 'visera', 0)
    if not d2: return
    # ---- aparatos: aislador, disyuntor, transformador de tension y pararrayos
    p.aislador(P, .56, Y(6.13), 4.12, .32, .075, 6); P.box((-.42, Y(6.35), 3.99), (.42, Y(8.55), 4.03), 'visera', 0)
    for x in (-.20, .32): p.aislador(P, x, Y(6.70), 4.02, .34, .10, 6)
    P.box((.16, Y(6.60), 4.33), (.50, Y(6.82), 4.56), 'cofre', .03 if d1 else 0); P.lathe((.18, Y(6.71), 4.45), (-1, 0, 0), [(.07, 0)]+[(r, .03+.045*k+e) for k in range(8 if d1 else 4) for r, e in ((.075, 0), (.105, .022))]+[(.075, .42), (.05, .46), (0, .47)], 14 if d1 else 7, 'aislador'); P.cyl((.05, Y(7.02), 4.02), (.05, Y(7.02), 4.27), .10, 14 if d1 else 8, 'dep')
    P.lathe((-.05, Y(7.55), 4.02), (0, 0, 1), [(.17, 0), (.17, .05)]+[(r, .05+.045*k+e) for k in range(6 if d1 else 3) for r, e in ((.15, 0), (.195, .02))]+[(.16, .33), (.19, .34), (.19, .37), (0, .38)], 18 if d1 else 9, 'aislador'); d1 and [P.box((-.05+.16*cos(t)-.012, Y(7.55)+.16*sin(t)-.012, 4.39), (-.05+.16*cos(t)+.012, Y(7.55)+.16*sin(t)+.012, 4.45), 'alu_r', 0) for t in np.arange(0, 2*pi-.1, pi/4)]
    p.cable(P, [(.56, Y(6.13), 4.44), (.55, Y(6.35), 4.40), (.45, Y(6.60), 4.52)], .012, 'cobre'); p.cable(P, [(-.26, Y(6.71), 4.45), (-.32, Y(7.1), 4.46), (-.10, Y(7.55), 4.41), (-.05, Y(8.2), 4.42), (0, Y(8.7), 4.38)], .012, 'cobre')
    for s, i in ((1, 0), (-1, 1)): y0 = Y(5.60 if not i else 9.86); [P.lathe((x, y0, 3.665), (0, s*-1, -.2), [(.045, -.06), (.05, .06), (.042, .065), (.03, .0)], 10 if d1 else 6, 'cofre', False) for x in (-.09, .09)]
def cabina(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; m.cuerpo(o, CAB); g = dict(marco='negro_b', ancho=.035, hondo=.008, alto=.012)
    for i, F in enumerate((FR1, FR2)): o.P.M = o.G.M = o.C.M = m.ROT if i else m.I4; m.pon_frente(o, F, dict(luna=g, ojo=g), f'muro{i+1}', 0, 1.9)
    o.P.M = o.G.M = o.C.M = m.I4; tejado(o)
    if d2:                                                               # por dentro: suelo, un pupitre a cada lado y los asientos, sin pared que tape la vista
        P.box((-1.33, Y(6.45), 1.80), (1.33, Y(9.15), 1.84), 'suelo', 0)
        for y0, e, s in ((Y(6.0), 1, -1), (Y(9.46), -1, 1)): P.box((-1.25, y0+e*.48, 1.84), (1.25, y0+e*.62, 2.62), 'pupitre', 0); P.box((s*.05, y0+e*.06, 2.60), (s*1.25, y0+e*.68, 2.72), 'pupitre', .02 if d1 else 0); P.box((s*.45, y0+e*.10, 2.70), (s*1.05, y0+e*.28, 2.84), 'negro_b', .02 if d1 else 0); P.box((s*.52, y0+e*.98, 2.24), (s*.98, y0+e*1.40, 2.36), 'asiento', .04 if d1 else 0); P.box((s*.52, y0+e*1.34, 2.34), (s*.98, y0+e*1.45, 2.95), 'asiento', .04 if d1 else 0); P.cyl((s*.75, y0+e*1.18, 1.84), (s*.75, y0+e*1.18, 2.24), .05, 8, 'negro')
    for i, s in enumerate((1, -1)):
        S = p.S_(o, s, CAB); X = (s, 0, 0); p.r_lado(o, s, 'numl', 8.18, 1.775, x=CAB); p.r_lado(o, s, 'pfl', 8.20, 2.255, x=W)
        if not d2: continue
        for d in (7.78, 8.655): P.viga(S(d, 2.77, .004), S(d, 3.565, .004), .045, .028, X, 'negro_b', 0)
        P.viga(S(7.76, 2.80, .012), S(8.68, 2.80, .012), .04, .022, X, 'negro_b', 0); P.viga(S(7.76, 3.555, .012), S(8.68, 3.555, .012), .05, .030, X, 'negro_b', 0)
        p.asa(P, S(7.18, 2.700), S(9.16, 2.700), X, .05, .014, 'inox'); P.box(S(6.43, 2.68, .0), S(6.53, 2.735, .04), 'inox', 0)
        for d in (6.345, 7.155): P.tube([S(d, 2.94, 0), S(d, 2.94, .075), S(d, 1.95, .075), (s*(W+.055), Y(d), 1.50), (s*(W+.055), Y(d), 1.22)], .018, 8 if d1 else 4, 'inox', bend=.06); P.box((s*(W-.01), Y(d)-.03, 1.19), (s*(W+.075), Y(d)+.03, 1.25), 'inox', 0)
        for k, F in enumerate((FR1, FR2)):
            o.P.M = m.ROT if k else m.I4; p.limpia(o, F, 0, (s*.62, 3.60), (s*.78, 3.30), .62, s*-38, 'negro_b', .03); o.P.M = m.I4
# ================= BASTIDOR =================
def bastidor(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; g = .03; FK = ((2.50, 2.746, 5.144, 5.518), (10.783, 10.953, 13.596, 13.80)); A, B = 1.44, L-1.44
    P.box((-1.40, Y(A), 1.15), (1.40, Y(B), 1.41), 'bajos', 0); P.box((-1.0, Y(1.6), .93), (1.0, Y(L-1.6), 1.16), 'bajos', 0) if False else None
    for s in (1, -1):
        X = (s, 0, 0); e = s*W; q = lambda d, z: V((e, Y(d), z)); dr = s < 0
        def pared(v, col): m.lamina(P, [q(*a) for a in v], col, X); d2 and m.lamina(P, [q(*a)-V((s*g, 0, 0)) for a in v], 'bajos', (-s, 0, 0)); d2 and [m.lamina(P, [q(*a), q(*c), q(*c)-V((s*g, 0, 0)), q(*a)-V((s*g, 0, 0))], col, V((0, c[1]-a[1], -(c[0]-a[0])))) for a, c in zip(v, v[1:]+v[:1])]
        pared([(A, 1.180), (6.52, 1.180), (6.52, 1.410), (A, 1.410)], 'basti'); pared([(6.98, 1.180), (B, 1.180), (B, 1.410), (6.98, 1.410)], 'basti'); P.box((s*.93, Y(A), 1.408), (s*(W+.012), Y(B), ZP), 'pisa', 0)
        for a, b_, c, d in FK: pared([(b_, .923), (c, .923), (d, 1.179), (a, 1.179)], 'falda')
        pared([(6.99, .945), (9.42, .945), (9.52, 1.179), (6.99, 1.179)], 'falda')
        for d in (3.348, 13.001): P.lathe(q(d, 1.292)+V((s*.002, 0, 0)), X, [(.048, .006), (.048, 0), (0, -.004)] if d2 else [(.045, 0), (0, .001)], 14 if d1 else 8, 'negro_b')
        # ---- escalerilla de la cabina
        for d in (6.55, 6.95): P.box((s*(W-.10), Y(d)-.018, .47), (s*(W-.03), Y(d)+.018, 1.41), 'basti', 0)
        for z in (1.13, .81, .49): P.box((s*(W-.16), Y(6.55), z-.03), (s*(W-.03), Y(6.95), z), 'pisa', 0)
        P.box((s*(W-.55), Y(6.50), .47), (s*(W-.18), Y(7.0), 1.40), 'bajos', 0)
        if d2:
            # ---- traviesa de los muelles y rotulos
            p.rotulo(P, 'med', q(4.05 if not dr else 4.05, 1.045)+V((s*.003, 0, 0)), (0, s, 0), (0, 0, 1), X); p.rotulo(P, 'freno', q(12.0, 1.045)+V((s*.003, 0, 0)), (0, s, 0), (0, 0, 1), X)
            if not dr: p.rotulo(P, 'sgp', q(13.05, 1.045)+V((s*.003, 0, 0)), (0, s, 0), (0, 0, 1), X)
            m.marco(P, [(8.70, .975), (9.40, .975), (9.40, 1.375), (8.70, 1.375)], lambda u, v, k=0.: q(u, v)+V((s*k, 0, 0)), -.006, .0, 0, .004, 'cofre'); [P.cyl(q(d, 1.31), q(d, 1.31)+V((s*.02, 0, 0)), .025, 7, 'cofre') for d in (8.80, 9.30)]
            d1 and [P.box(q(d, 1.182), q(d+.006, 1.408)+V((s*.002, 0, 0)), 'cofre', 0) for d in (4.31, 5.9, 8.2, 11.6)]
            if not dr: P.box(q(2.98, 1.26), q(3.14, 1.35)+V((s*.02, 0, 0)), 'cofre', 0)
        # ---- deposito principal y, a la derecha, el cofre de baterias
        if not dr: p.deposito(P, (1.04, Y(7.00), .590), (1.04, Y(9.54), .590), .335, 'dep', 26, 2)
        else:
            P.prism([(-1.28, .93), (-1.05, .93), (-.40, .93), (-.40, .56), (-1.02, .56), (-1.30, .74)][::1], 'y', Y(7.15), Y(9.35), 'falda', .012 if d1 else 0); p.deposito(P, (-.95, Y(7.35), .36), (-.95, Y(9.45), .36), .19, 'dep', 18, 2)
            if d2: [P.box((-1.315, Y(a), .75), (-1.29, Y(c), .92), 'cofre', 0) for a, c in ((7.25, 8.2), (8.3, 9.25))]
def bogie(P):
    """bogie de chapa soldada: larguero alto, cajas de grasa entre muelles de goma en uve, el apoyo de la caja en medio y, hacia la punta, la caja de arena y el cilindro de freno"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; par = b.par; r = RR; e_ = EMP
    for s in (1, -1):
        X = (s, 0, 0); q = [(-2.05, .86), (-1.98, .62), (-1.86, .62), (-1.80, .30), (-1.74, .30), (-1.70, .70), (-1.10, .70), (-1.02, .30), (-.50, .30), (-.42, .36), (.42, .36), (.50, .30), (1.02, .30), (1.10, .70), (1.70, .70), (1.74, .30), (1.80, .30), (1.88, .62), (2.12, .70), (2.30, .74), (2.30, .92), (-2.05, .92)]
        P.prism(q, 'x', *par(s*.98, s*1.10), 'bogie', bv)
        for y in (-e_, e_):
            P.box((s*1.00, y-.50, .195), (s*1.12, y+.50, .275), 'bogie', bv)
            if d2:
                for e in (1, -1): [P.prism([(y+e*(.16+.032*k), .70), (y+e*(.182+.032*k), .70), (y+e*(.232+.032*k), .335), (y+e*(.21+.032*k), .335)], 'x', *par(s*1.0, s*(1.13+.006*(k % 2))), 'cofre' if k % 2 else 'negro_b', 0) for k in range(5 if d1 else 2)]
                P.lathe((s*.98, y, r), X, [(.165, 0), (.165, .10), (.145, .13), (.125, .16), (.085, .165), (.08, .19), (0, .195)], 20 if d1 else 9, 'cofre'); d1 and [P.bolt((s*1.13, y+.125*cos(a), r+.125*sin(a)), X, .013, 'bogie') for a in np.arange(0, 2*pi-.1, pi/3)]
                P.prism([(y-.20, .30), (y+.20, .30), (y+.13, .50), (y-.13, .50)], 'x', *par(s*1.0, s*1.10), 'cofre', bv)
            else: P.cyl((s*.98, y, r), (s*1.15, y, r), .16, 8, 'cofre')
            d2 and P.tube([(s*1.12, y+.10, .50), (s*1.17, y+.22, .36), (s*1.15, y+.48, .34), (s*1.12, y+.55, .52)], .011, 5, 'goma', bend=.06)
        # apoyo de la caja: repisa y bandeja con su nervio
        P.prism([(-.29, .84), (.29, .84), (.23, .62), (-.23, .62)], 'x', *par(s*1.09, s*1.36), 'bogie', bv); P.box((s*1.07, -.33, .835), (s*1.38, .33, .865), 'bogie', 0); d2 and (P.box((s*1.07, -.21, .60), (s*1.36, .21, .625), 'bogie', 0), P.prism([(s*1.36, .625), (s*1.40, .83), (s*1.36, .83)] if s > 0 else [(s*1.36, .625), (s*1.36, .83), (s*1.40, .83)], 'y', -.008, .008, 'bogie', 0), P.box((s*1.07, -.20, .36), (s*1.16, .20, .60), 'bogie', bv), P.cyl((s*1.20, 0, .86), (s*1.20, 0, .96), .13, 16 if d1 else 8, 'negro_b'))
        if d2: [P.lathe((s*1.10, y, .56), X, [(.055, .004), (.042, .004), (.042, -.01), (0, -.01)], 12 if d1 else 7, 'negro_b') for y in (-.70, .70)]
        # caja de arena y cilindros
        P.prism([(-2.62, .545), (-2.20, .545), (-2.17, .80), (-2.28, .885), (-2.55, .885), (-2.62, .80)], 'x', *par(s*1.02, s*1.36), 'cofre', .014 if d1 else 0); b.cilindro_freno(P, (s*1.22, -1.60, .955), (s*1.22, -2.02, .955), .150, 'cil', .26); b.cilindro_freno(P, (s*1.18, 1.82, .965), (s*1.18, 1.62, .965), .160, 'cofre', .42)
        if d2: P.box((s*1.05, -2.25, .92), (s*1.18, -1.2, .97), 'bogie', 0); P.cyl((s*1.24, -2.45, .88), (s*1.26, -2.45, .915), .05, 9, 'negro_b'); P.box((s*1.36, -2.40, .67), (s*1.365, -2.34, .76), 'gris_c', 0); P.tube([(s*1.26, -1.70, .82), (s*1.32, -1.95, .74), (s*1.30, -2.10, .84)], .013, 5, 'goma', bend=.05); [P.tube([(s*1.12, a, .90), (s*1.22, a+.05, .66), (s*1.20, a+.30, .60), (s*1.12, a+.38, .88)], .013, 5, 'goma', bend=.09) for a in (-.95, .50)]
        P.tube([(s*1.0, 2.24, .74), (s*.93, 2.24, .45), (s*.84, 2.10, .12)], .02, 5, 'hierro', bend=.06) if d2 else None
    b.traviesas(P, (-2.0, 1.95), .55, .88, .98, .06); b.traviesas(P, (0,), .42, .84, .98, .26); P.cyl((0, 0, .5), (0, 0, 1.16), .22, 16, 'hierro'); b.zapatas(P, (-e_, e_), r); b.motores(P, (-e_, e_), r, (1, -1), .34)
PANT = pt.Brazo(l1=1.70, l2=1.90, yh=.12, za=.36, w0=.40, w2=.36, col='panto', ais=.24, plegado=3, base=(-.52, .50), rais=.085)
def dibuja(o):
    capos(o); cabina(o); bastidor(o); m.extremos(o, cabeza)
E = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('OBB_1163', 'modelos/locomotoras/obb_1163', AQUI+'/salida', H, L, W, ZT, BO, dibuja, pantos=[NS(tipo=PANT, d=9.28, z=ZT-.01, giro=False, alzado=True)], ze=1.05, ancho_total=3.20)
DATOS = dict(id='obb_1163', nombre='ÖBB serie 1163', tipo='electrica', potencia_kw=1600, esfuerzo_arranque_kn=260, velocidad_max_kmh=100, masa_t=80, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=1500000, alquiler_mensual=22000, mantenimiento_km=1.9, notas='Eléctrica austríaca de maniobras y trenes ligeros, con la cabina en el centro: veinte máquinas de 1994 y 1995. Es la 1163 016 con los colores y el emblema de sus primeros años. Las medidas principales, la masa, la potencia y el esfuerzo son los de la hoja de datos de la ÖBB. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'trasera': ((8.8, L/2+7.6, 2.7), (.3, L/2-5.8, 2.1), 40, (1500, 900)), 'derecha': ((-9.8, -L/2-4.6, 3.2), (-.3, -L/2+6.8, 2.0), 40, (1500, 900))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/obb_1163', DATOS, VISTAS, 120, cabinas=1)
