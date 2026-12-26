"""2TE116 (2ТЭ116) de los ferrocarriles rusos, la 1406: datos, textura y piezas propias de una seccion. La locomotora son dos secciones iguales, la segunda girada. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina hacia -Y. Distancias d desde el eje de enganche delantero. Largo, ruedas y empate publicados; lo demas, de tres fotos ajustadas a la vez (error medio de 2 px)."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas, sello
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, W, D, RR = 18.150, 10.100, 1.850, 1.522, 2.02, .525
E1 = 9.350; FIN, MED = 17.62, 4.24                                       # del enganche al centro de los pivotes; final de la caja y salto del techo
VERDE, VERDE2, CREMA, NARANJA, GRIS, TECHO, NEG = '#3f8c37', '#48843f', '#e3d3a0', '#ee5f1c', '#8f9296', '#5d5650', '#17181a'
ZB, ZC, ZE = 1.503, 1.70, 3.780                                          # bastidor, faldon de la caja y borde del techo
PB = [(1.541, 3.790), (1.50, 3.95), (1.456, 4.063), (1.353, 4.20), (1.182, 4.31), (.94, 4.395), (.46, 4.472), (0, 4.487)]     # techo bajo, el de la cabina
PA = [(1.541, 3.790), (1.51, 3.97), (1.415, 4.20), (1.22, 4.45), (.95, 4.635), (.6, 4.725), (0, 4.757)]                       # techo alto
KF = [(W, ZB), (W, 3.15), (1.487, 3.24), (1.487, 3.80), (1.480, 3.95), *PB[2:]]
KB = [(W, ZB), (W, ZE), *PB]; KA = [(W, ZB), (W, ZE), *PA]
# ================= FRENTE =================
AL, DE = [ZB-.8, 3.100, 3.158, 3.250, 3.29, 4.04, 4.10, 4.30, 4.42, 4.487], [.145, .145, .152, .305, .322, .222, .225, .285, .36, .46]
COMBA = .105
def fondo(x, z): return np.interp(z, AL, DE)+COMBA*np.asarray(x, float)**2
VID = m.arco([(.7, 3.31), (1.286, 3.31), (1.286, 4.014), (.137, 4.014), (.137, 3.31), (.7, 3.31)], [0, .09, .09, .09, .09, 0], 5)[:-1]
ld = lambda q: [('l', *v) for v in q]
LAT1, LAT2 = ld([(.72, 3.305), (1.125, 3.30), (1.125, 3.795), (.72, 3.785)]), ld([(1.165, 3.30), (1.665, 3.295), (1.665, 3.80), (1.165, 3.795)])
SN, SA = sello('16868119', .165, 'Sans-Regular', .70), sello('A', .10, 'Sans-Bold')
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
alero = lambda d: np.interp(d, [.42, 2.0], [4.06, 3.790])
def pinta(X, D_, Z, A):
    ax = np.abs(X); r = m.rgb; lat = aa(D_-.62, 60); c = np.broadcast_to(r(VERDE), X.shape+(3,)).copy(); c = m.mix(c, r(VERDE2), lat)
    fr = (D_ < .47); c = m.mix(c, r(CREMA), aa(Z-2.617)*aa(2.685-Z)*np.where(fr, aa(ax-.29), 1)); c = m.mix(c, r(CREMA), aa(Z-1.697)*aa(1.712-Z)*.9)
    ze = np.where(D_ > .43, alero(D_), 4.068); c = m.mix(c, r('#6e5f55'), aa(Z-3.162)*aa(3.256-Z)*(D_ < .52)*.75); tec = aa(D_-fondo(X, Z)-.10, 60); c = m.mix(c, r('#969a9c'), aa(Z-ze)); c = m.mix(c, r(TECHO), aa(Z-ze)*tec)
    u = np.where(X > 0, D_, -D_); q = lambda f, d, z: f(u-np.where(X > 0, d, -d), Z-z)*(D_ > .55); c = m.mix(c, r('#e4e2d6'), q(SN, 1.15, 3.030)); c = m.mix(c, r('#e4e2d6'), q(SA, .665, 1.785))
    man = np.exp(-((ax-.75)/.5)**2)*np.clip((3.15-Z)/1.2, 0, 1)*(D_ < .5)*.10; c = c*(1-man[..., None])
    return c.astype(np.float32), np.where(Z > ze, .62, .45).astype(np.float32), None
FR = m.Frente(KF, D, fondo, radio=lambda x, z: (.10, .13) if z < 3.15 else (.045, .06) if z < 4.05 else (.05, .07), regiones=dict(luna=VID, lat1=LAT1, lat2=LAT2), aristas=[[(0, 3.158), (1.45, 3.158)], [(0, 3.250), (1.42, 3.250)], [(0, 4.068), (1.44, 4.068)]], guia=[[(0, z), (1.36, z), ('l', .8, z), ('l', D, z)] for z in (1.705, 2.617, 2.685)]+[[(0, 4.42), (.7, 4.36)]], pintura=pinta, relieve=[([('l', 2.0, 1.55), ('l', 2.0, 3.75)], False, 2)], zc=2.8, paso=.13)
# ================= TEXTURA =================
NER = (2.830, 2.515, 2.275, 2.034, 1.778)                                # nervios del costado
VENT = ((6.75, 7.40), (9.01, 9.655), (10.10, 10.78)); REJ = ((5.52, 6.495), (7.783, 8.735), (12.773, 13.755)); CHI = (11.51, 12.27); BAJAS = ((7.87, 8.576), (13.19, 14.05))
PUE = ((4.673, 5.449), (3.498, 4.301)); TRAS = ((2.762, 3.452), (2.282, 2.988)); EXTRA = (4.474, 5.186); CAJ = (14.367, 17.605)
def lado(A, i):
    A.rect(D-.1, FIN+.1, ZB-.1, ZE+.1, VERDE2, r=.45); A.rect(D-.1, CAJ[0], 2.617, 2.685, CREMA, r=.45); A.rect(D-.1, CAJ[0], 1.697, 1.712, '#cfc290', r=.45)
    for d in (4.258+(.17 if i else 0), 12.593): A.linea([(d, ZC), (d, ZE)], 2, -.7)
    A.texto(9.4, 2.93, 'ПРИПИСКА  МОСК Ж.Д.', .06, '#cfd3c8', an=.8, centro=True)
    for a, c in VENT+REJ+(CHI,)+((EXTRA,) if i else ()): A.chorro(a, c, 3.15, 1.1, .20); A.chorro((a+c)/2-.1, (a+c)/2+.1, 3.15, 1.4, .18)
    A.chorro(9.2, 9.5, 1.84, .3, .6)
def techo(A):
    A.rect(D, FIN, -1.0, 0, '#4d4641'); A.rect(13.9, FIN, -1.25, 0, '#3b3734')
    for d in (15.4, 16.5): A.linea([(d, 0), (d, -1.9)], 2, -.7)
    A.linea([(14.4, -1.25), (FIN, -1.25)], 2, -.7)
    for d in np.arange(5.4, 14, 1.25): A.linea([(d, -.9), (d, -2.3)], 1, -.4)
def marco_b(im, D_, e): D_.rectangle((1, 1, im.size[0]-2, im.size[1]-2), outline=(222, 220, 210), width=max(4, im.size[1]//16))
ROT = {'numero': (.716, .196, '#1b1c1e', 380, lambda im, D_, e: (letrero('2ТЭ116-1406', '#e6e3d6', .54, .77, 'Sans-Bold', .74)(im, D_, e), marco_b(im, D_, e))),
       'nar1': (1.142, .255, NARANJA, 90, lambda im, D_, e: None), 'nar2': (1.135, .217, '#ea5316', 90, lambda im, D_, e: None)}
H = h.Hoja('T_RZD_2TE116', AQUI+'/salida', L, (1.45, 3.82), dict(caja=(VERDE2, .45, .05), verde_f=(VERDE, .45, .05), crema=(CREMA, .45, 0), techo=(TECHO, .65, .1), negro_b=(NEG, .7, .05), visera=('#969a9c', .5, .2), bogie=('#857f73', .75, .1), bajos=('#35322e', .8, .1), cofre=('#918b7f', .7, .1), gris_c=('#8d8d88', .6, .2), junta=('#1b1d1e', .6, 0), inox=('#b4b9ba', .3, .8), lama=('#55574f', .7, .1), rojo_f=('#a02020', .4, 0), quita=('#a13a41', .55, .05), ac=('#827f77', .55, .2), interior=('#a9b3ac', .7, 0), enganche=('#4a3b30', .75, .3), muelle=('#8c7f66', .6, .2), vid_c=('#6f7f86', .25, .2)), 'caja', lado, techo, semitecho=2.25, c_techo='techo', frentes=dict(cara=(FR, 260)), rotulos=ROT, mugre=1.15, mugre_techo=1.3)
m.preparar(H)
vt = lambda a, c, z0=3.182, z1=3.694: ventana(a, c, z0, z1, .09, clase='ciega', marco='caja', ancho=.030, alto=.016, hondo=.020)
CAJA1 = lambda: m.Cuerpo(KB, D, MED+.02, ZE, [(D, ZB), (MED+.02, ZB)], [[vt(*TRAS[0])], [vt(*TRAS[1]), ], ], tapas=(False, False))
C1, C2 = CAJA1(), m.Cuerpo(KA, MED, FIN, ZE, [(MED, ZB), (FIN, ZB)], [[vt(*q) for q in VENT+((13.88, 14.12),)], [vt(*q) for q in (EXTRA,)+VENT+((13.88, 14.12),)]], tapas=('visera', 'caja'))
# ================= CAJA =================
de = lambda x, z=2.: float(fondo(x, z))
def morro(o, i):
    if i: return
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; B = V((0, -o.E1, 0)); en = lambda x, z, k=0.: FR.en(x, z, k)+B; S = lambda s, d, z, k=0.: FR.ed(s, d, z, k)+B
    mc = dict(marco='junta', ancho=.036, hondo=.012, alto=.020); ml = dict(marco='junta', ancho=.024, hondo=.012, alto=.012); m.pon_frente(o, FR, dict(luna=mc, lat1=ml, lat2=ml), 'cara', 0, 2.8); m.cabina(o, .95, 1.96, 2.15, w=1.42, zc=3.95, dt=-.10, kt=.92)
    # ---- alero que rodea la cabina, rejillas, rotulos y paneles
    za = lambda x: float(alero(x[1])) if isinstance(x, tuple) else 4.068
    p.cinta(o, FR, 0, [(-1, 2.0), (-1, 1.3), (-1, .75), -1.44, -1.2, -.6, 0, .6, 1.2, 1.44, (1, .75), (1, 1.3), (1, 2.0)], lambda x: za(x)-.014, lambda x: za(x)+.016, .045, 'techo'); p.cinta(o, FR, 0, [(-1, .55), -1.40, -1.0, -.5, 0, .5, 1.0, 1.40, (1, .55)], 1.635, 1.690, .022, 'verde_f')
    for s in (1, -1): p.r_frente(o, FR, 'nar1', s*.818, 2.4275, 0, .006); p.r_frente(o, FR, 'nar2', s*.818, 1.8335, 0, .006)
    p.r_frente(o, FR, 'numero', 0, 2.048, 0, .014)
    if d2: q = m.rr((-.365, 1.943), (.365, 2.153), .01, 1); m.marco(P, q, lambda u, v, k=0.: en(u, v, k), -.012, .022, -.004, .012, 'crema')
    m.lamina(P, [en(x, z, .005) for x, z in ((-.205, 2.31), (.205, 2.31), (.205, 2.525), (-.205, 2.525))], 'negro_b', (0, -1, 0)); m.lamina(P, [en(x, z, .005) for x, z in ((-.12, 1.805), (.12, 1.805), (.12, 1.925), (-.12, 1.925))], 'negro_b', (0, -1, 0))
    if d2:
        for x in np.linspace(-.195, .195, 16 if d1 else 6): P.box(en(x, 2.31, .004)+V((-.006, 0, 0)), en(x, 2.525, .014)+V((.006, 0, 0)), 'lama', 0)
        for z in (2.31, 2.42, 2.525): P.box(en(-.21, z-.008, .002), en(.21, z+.008, .018), 'verde_f', 0)
        for z in np.linspace(1.815, 1.915, 5): P.box(en(-.12, z-.007, .004), en(.12, z+.007, .016), 'verde_f', 0)
        for z in (2.614, 1.749): P.tube([en(-.235, z, 0), en(-.235, z, .045), en(.235, z, .045), en(.235, z, 0)], .013, 6 if d1 else 4, 'verde_f', bend=.02)
        for s in (1, -1):
            p.baranda(o, FR, 0, (s*.31, s*1.44), 3.097, .050, .014, 'verde_f', (s*.60, s*1.05)); P.box(en(s*.40, 2.030, .0) if s > 0 else en(-1.06, 2.030, .0), (en(s*1.06, 2.052, .0) if s > 0 else en(-.40, 2.052, 0))+V((0, -.085, 0)), 'verde_f', .004 if d1 else 0)
            P.box(en(s*.70-.10, 3.20, -.02), en(s*.70+.10, 3.215, .03), 'techo', 0); P.viga(en(s*.70, 3.12, .03), en(s*.70, 2.96, .03), .030, .025, (0, -1, 0), 'verde_f', 0)
            a = (s*.70+.03 if s > 0 else -.92, 4.025); q = (s*.47 if s > 0 else -.60, 3.66); p.limpia(o, FR, 0, a, q, .44, 28 if s > 0 else -40, 'inox', .040)
    # ---- faro alto y tapa del de la visera
    P.lathe(en(0, 2.903, -.02), (0, -1, 0), [(.185, 0), (.185, .055), (.168, .070), (.150, .064), (.150, .02)], 28 if d1 else 14, 'verde_f', False); p.faro(o, en(0, 2.903, .0), (0, -1, 0), .150, .0, 'junta', None, '$faro'); q = m.rr((-.14, 4.115), (.14, 4.305), .012, 1); m.marco(P, q, lambda u, v, k=0.: en(u, v, k), -.012, .012, -.003, .008, 'visera') if d2 else None
    # ---- faldon con sus faros rectangulares
    pl = [(0, .145), (.6, .183), (1.0, .250), (1.30, .322), (1.42, .362), (1.49, .415), (W, .50), (W, .89), (W, 1.13)]; p.falda(P, -o.E1, pl, (ZB+.002, 1.36, 1.205), lambda x, d: 1.205 if d < .9 else 1.46, lambda x, d, z: 'verde_f' if d < .5 else 'caja')
    for s in (1, -1):
        c = lambda x, z, d: V((s*x, y(d), z)); f = .160; out = (0, -1, 0); P.box((s*.956, y(f+.012), 1.328), (s*1.519, y(.42), 1.649), 'crema', .010 if d1 else 0)
        if o.lv == 2: m.lamina(P, [c(1.02, 1.38, f+.008), c(1.24, 1.38, f+.008), c(1.24, 1.60, f+.008), c(1.02, 1.60, f+.008)], '$faro', out); m.lamina(P, [c(1.24, 1.38, f+.008), c(1.46, 1.38, f+.008), c(1.46, 1.60, f+.008), c(1.24, 1.60, f+.008)], 'optroja', out); continue
        q = m.rr((.956, 1.328), (1.519, 1.649), .03, 3 if d1 else 1); q2 = m.rr((1.015, 1.385), (1.462, 1.597), .045, 4 if d1 else 2); n = len(q2)
        m.lamina(P, [c(x, z, f+.006) for x, z in q2], 'junta', out); m.marco(P, q2, lambda u, v, k=0.: V((s*u, y(f)-k, v)), .002, .056, -.004, .010, 'crema'); m.marco(P, q2, lambda u, v, k=0.: V((s*u, y(f)-k, v)), -.014, .004, -.004, .014, 'junta')
        for x, le in ((1.135, '$faro'), (1.345, 'optroja')): P.lathe(c(x, 1.491, f+.004), out, [(.098, 0), (.098, .004), (.06, .012), (0, .015)], 20 if d1 else 10, le)
        [P.bolt(c(x, z, f), out, .010, 'junta') for x in (.985, 1.492) for z in (1.355, 1.622)] if d1 else None
        # ---- costado de la cabina: nervios, rejilla, retrovisor
        for z in NER: P.loft([[S(s, d, z-.022, -.004), S(s, d, z-.008, .014), S(s, d, z+.008, .014), S(s, d, z+.022, -.004)] for d in (.63, 1.2, 1.95)], 'caja')
        m.lamina(P, [S(s, d, z, .004) for d, z in ((.70, 1.825), (.865, 1.825), (.865, 1.99), (.70, 1.99))], 'negro_b', (s, 0, 0)); [P.box(S(s, .70, z, 0), S(s, .865, z+.012, .014), 'caja', 0) for z in np.linspace(1.83, 1.98, 5)] if d1 else None
        P.tube([S(s, .64, 3.40, 0), S(s, .60, 3.40, .06), S(s, .60, 3.86, .06), S(s, .64, 3.86, 0)], .012, 6 if d1 else 4, 'junta', bend=.02); a = S(s, .60, 3.68, .06); P.tube([a, a+V((s*.16, .02, 0))], .010, 5, 'junta'); P.box(a+V((s*.08, .02, -.09)), a+V((s*.24, .05, .08)), 'cofre', .008 if d1 else 0); m.lamina(P, [a+V((s*x, .053, z)) for x, z in ((.095, -.075), (.225, -.075), (.225, .065), (.095, .065))], 'inox', (0, 1, 0))
        m.lamina(P, [V((s*x, y(D), z)) for x, z in ((1.40, 3.12), (W, 3.12), (1.541, 3.79), (1.40, 4.05))], 'caja', (0, -1, 0))
        P.box(S(s, 1.125, 3.29, -.01), S(s, 1.165, 3.80, .014), 'junta', 0); P.box(S(s, 1.47, 3.30, 0), S(s, 1.49, 3.80, .010), 'junta', 0)
    m.lamina(P, [V((x, y(de(x))-.004, z)) for x, z in m.rr((-.15, 1.322), (.17, 1.445), .03, 2)], 'negro_b', (0, -1, 0)); m.lamina(P, [V((x, y(de(x))-.004, z)) for x, z in ((-.31, 1.204), (.36, 1.204), (.36, 1.24), (.31, 1.284), (-.26, 1.284), (-.31, 1.24))], 'negro_b', (0, -1, 0)); d2 and [P.box((s*.62-.008, y(de(.62))-.006, 1.21), (s*.62+.008, y(de(.62)), 1.62), 'caja', 0) for s in (1, -1)]
def pechera(o):
    """chapa de abajo, con el hueco del enganche y el paso de las mangueras; quitapiedras y enganche"""
    P, y = o.P, o.Y; d1, d2 = o.d1, o.d2; bo = lambda z: 1.241+(z-.55)*.367; dd = lambda x, z: .225+COMBA*x*x+(1.2-z)*.07; pt_ = lambda x, z, k=0.: V((x, y(dd(x, z)+k), z))
    def chapa(s, x0, x1, z0, z1):
        n = 3 if d2 else 1; fx = lambda t, z: s*(x0+((bo(z) if x1 is None else x1)-x0)*t)
        for j in range(n):
            q = [(fx(j/n, z0), z0), (fx((j+1)/n, z0), z0), (fx((j+1)/n, z1), z1), (fx(j/n, z1), z1)]; m.lamina(P, [pt_(*v) for v in q], 'verde_f', (0, -1, 0)); d2 and m.lamina(P, [pt_(*v, .02) for v in q], 'bajos', (0, 1, 0))
    for s, xa, xb, xc in ((1, .35, .70, .05), (-1, .31, .66, .28)):
        chapa(s, xa, None, .845, 1.207); chapa(s, xb, None, .700, .845); chapa(s, xc, None, .55, .700)
        w = lambda d, z, k=0.: V((s*(bo(z)-k), y(d), z)); q = [w(dd(1.47, 1.2), 1.207), w(1.06, 1.207), w(.72, .585), w(dd(1.24, .55), .55)]; m.lamina(P, q, 'verde_f', (s, 0, 0)); d2 and m.lamina(P, [v-V((s*.02, 0, 0)) for v in q], 'bajos', (-s, 0, 0))
        m.lamina(P, [pt_(s*x, z, -.004) for x, z in ((.71, .91), (.86, .91), (.86, 1.04), (.71, 1.04))], 'negro_b', (0, -1, 0)); d2 and P.box(pt_(s*.71, .90, -.03), pt_(s*.86, .915, 0), 'rojo_f', 0)
        # ---- mangueras y quitapiedras
        if d2:
            g = 'rojo_f' if s > 0 else 'cofre'; P.cyl((s*.57, y(.40), .815), (s*.57, y(.16), .815), .034, 9, g); P.tube([(s*.57, y(.19), .82), (s*.57, y(.10), .76), (s*(.57-.02), y(.06), .50), (s*(.57+.09), y(.14), .26), (s*(.57+.13), y(.24), .20)], .030, 8 if d1 else 5, 'goma', bend=.12); P.cyl((s*.57, y(.20), .82), (s*.57, y(.20), .98), .010, 6, g)
            P.box((s*.55, y(.60), .36), (s*.70, y(.50), .62), 'bajos', 0)
        xf, xl, z0, z1 = 1.02, 1.24, .105, .385; a = [V((s*xf, y(.27), z0)), V((s*xf, y(.35), z1)), V((s*xl, y(.72), z1)), V((s*(xl-.03), y(.62), z0))]; m.lamina(P, a, 'quita', (s, -.6, .2)); d2 and m.lamina(P, [v+V((-s*.012, .012, 0)) for v in a], 'bajos', (-s, .6, 0))
    f = [V((-1.02, y(.27), .105)), V((1.02, y(.27), .105)), V((1.02, y(.35), .385)), V((-1.02, y(.35), .385))]; m.lamina(P, f, 'quita', (0, -1, .3)); d2 and (m.lamina(P, [v+V((0, .014, 0)) for v in f], 'bajos', (0, 1, -.3)), P.box((-1.04, y(.35)-.02, .375), (1.04, y(.52), .392), 'quita', 0))
    P.box((-.45, y(.62), .70), (.45, y(1.9), 1.30), 'bajos', 0); P.box((-1.2, y(.9), .95), (1.2, y(1.0), 1.5), 'bajos', 0); p.sa3(P, y(.62), y(0), 1.055, 'enganche', .66, 1.14)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for i, s in enumerate((1, -1)):
        S = p.S_(o, s); X = (s, 0, 0); X2 = p.S_(NS(W=1.547, Y=Y), s)
        P.box((s*1.40, Y(.47), ZB), (s*1.547, Y(FIN), 1.650), 'caja', .006 if d1 else 0)
        # ---- nervios
        if d2:
            h1, h2 = PUE[i]; tr = [(z, a, c) for z in NER for a, c in ([(D+.09, (4.235 if not i else 3.42)), (h2+.09, 7.72), (8.88, 12.55)] if z < 2.8 else [(D+.09, (4.235 if not i else 3.42)), (h2+.08, 12.55), (12.65, 14.30)])]
            for z, a, c in tr: P.loft([[S(d, z-.022, -.003), S(d, z-.008, .016), S(d, z+.008, .016), S(d, z+.022, -.003)] for d in (a, c)], 'caja')
        # ---- rejillas de la fila alta y las dos bajas
        for a, c in REJ: p.lamas(o, s, a+.02, c-.02, 3.165, 3.690, 13 if d1 else 6, 'lama', None, 'negro_b', 0., .022, 'caja')
        a, c = CHI; m.marco(P, m.rr((a, 3.182), (c, 3.694), .09, 3 if d1 else 1), S, -.016, .014, -.004, .014, 'caja') if d2 else None; p.lamas(o, s, a+.06, c-.05, 3.27, 3.63, 9 if d1 else 4, 'lama', None, 'negro_b', 0., .018)
        for a, c in BAJAS:
            m.marco(P, m.rr((a, 1.965), (c, 2.495), .09, 3 if d1 else 1), S, -.016, .014, -.004, .014, 'caja') if d2 else None; p.lamas(o, s, a+.10, c-.06, 2.04, 2.43, 9 if d1 else 4, 'lama', None, 'negro_b', 0., .018); d2 and P.box(S((a+c)/2+.02-.008, 2.04, 0), S((a+c)/2+.02+.008, 2.43, .024), 'lama', 0)
        # ---- puerta
        h1, h2 = PUE[i]; hc = (h1+h2)/2; q = m.rr((h1+.07, 1.72), (h2-.07, 3.70), .03, 2); m.marco(P, q, S, -.008, .014, -.005, .004, 'junta') if d2 else None
        v = m.rr((hc-.17, 3.13), (hc+.17, 3.62), .07, 4 if d1 else 1); m.lamina(P, [S(d, z, .006) for d, z in v], 'vid_c', X); d2 and m.marco(P, v, S, -.006, .022, -.004, .014, 'junta'); m.lamina(P, [S(hc+x, z, .006) for x, z in ((-.12, 1.76), (.12, 1.76), (.12, 1.95), (-.12, 1.95))], 'negro_b', X)
        if d2:
            m.marco(P, m.rr((hc-.13, 1.75), (hc+.13, 1.96), .05, 3 if d1 else 1), S, 0, .018, -.003, .012, 'caja'); P.box(S(hc-.20, 2.06, 0), S(hc+.20, 2.085, .05), 'caja', 0); P.cyl(S(h2-.17, 2.86, 0), S(h2-.17, 2.86, .06), .016, 8, 'inox'); P.box(S(h2-.29, 2.85, .05), S(h2-.15, 2.875, .068), 'inox', 0)
            for d in (h1, h2): P.box(S(d-.05, 1.70, -.01), S(d+.05, 3.70, .012), 'junta', 0); P.tube([S(d, 3.66, 0), S(d, 3.64, .070), S(d, 1.76, .070), S(d, 1.73, 0)], .021, 8 if d1 else 4, 'inox', bend=.03)
            P.box(S(h1-.09, 3.70, -.01), S(h2+.09, 3.735, .05), 'caja', 0)
            for d in (hc-.24, hc+.24): P.box((s*1.36, Y(d)-.014, .42), (s*1.40, Y(d)+.014, 1.50), 'cofre', 0)
            for z in (.44, .86, 1.24): P.box((s*1.18, Y(hc-.24), z), (s*1.42, Y(hc+.24), z+.022), 'cofre', 0)
        d2 and P.cyl(S(9.363, 1.856, -.01), S(9.363, 1.84, .09), .042, 12 if d1 else 7, 'bajos')
        # ---- caja de las persianas del radiador
        a, c = CAJ; x = 1.578; Q = lambda d, z, k=0.: V((s*(x+k), Y(d), z)); md = (a+c)/2; P.box((s*1.50, Y(a), 3.27), (s*x, Y(c), 3.785), 'caja', .006 if d1 else 0); P.box((s*1.50, Y(a), 1.718), (s*x, Y(c), 2.55), 'caja', .006 if d1 else 0)
        for d in (a+.02, c-.02): P.box((s*1.50, Y(d-.02), 2.55), (s*x, Y(d+.02), 3.27), 'caja', 0)
        for d0, d3 in ((a+.04, md-.02), (md+.02, c-.04)):
            m.lamina(P, [(s*1.530, Y(d), z) for d, z in ((d0, 2.55), (d3, 2.55), (d3, 3.27), (d0, 3.27))], 'negro_b', X)
            if d2: [P.viga((s*1.545, Y(d0), z), (s*1.545, Y(d3), z), .040 if d1 else .06, .010, (s*.8, 0, .6), 'lama', 0) for z in np.linspace(2.59, 3.23, 12 if d1 else 6)]; [P.box((s*1.535, Y(d)-.016, 2.55), (s*(x-.004), Y(d)+.016, 3.27), 'caja', 0) for d in (d0+(d3-d0)*k for k in (.34, .67, 1.02))]
        if d2:
            for d in (a+.40, a+.80, md, md+.40, md+.80, md+1.2): P.box(Q(d-.012, 1.74, -.002), Q(d+.012, 2.53, .014), 'caja', 0)
            for z in (1.80, 2.02, 2.20, 2.42): P.box(Q(a+.01, z-.011, -.002), Q(c-.01, z+.011, .012), 'caja', 0)
            P.box(Q(md-.012, 3.28, -.002), Q(md+.012, 3.78, .010), 'caja', 0); [P.bolt(Q(d, 3.76), X, .010, 'caja') for d in np.linspace(a+.1, c-.1, 13)] if d1 else None
        # ---- canto del techo, con sus arcos en relieve
        P.box((s*1.525, Y(D), 3.765), (s*1.556, Y(FIN), 3.800), 'techo', 0)
        # ---- depositos de aire, cofre de baterias con sus cartelas y deposito de combustible
        for a, c in ((1.80, 3.38), (14.75, 16.45)): p.deposito(P, (s*1.20, Y(a), 1.275), (s*1.20, Y(c), 1.275), .205, 'gris_c', 18, 2)
        P.box((s*.95, Y(7.50), .79), (s*1.547, Y(11.15), 1.505), 'gris_c', .012 if d1 else 0)
        if d2:
            for j in range(3): d0 = 7.52+j*1.21; P.box((s*1.545, Y(d0+.01), .80), (s*1.562, Y(d0+1.19), 1.47), 'gris_c', .006 if d1 else 0); [P.box((s*1.56, Y(d0+.03), z-.012), (s*1.574, Y(d0+1.17), z+.012), 'gris_c', 0) for z in ((.93, 1.06, 1.20, 1.33) if d1 else ())]; [P.box((s*1.56, Y(d0+k)-.025, 1.42), (s*1.585, Y(d0+k)+.025, 1.50), 'bajos', 0) for k in (.25, .92)] if d1 else None
        for a, c, k in ((6.45, 7.52, 1), (12.10, 11.13, -1)): P.prism([(Y(a), 1.50), (Y(a), 1.38), (Y(c), .80), (Y(c), 1.50)], 'x', *b.par(s*1.44, s*1.475), 'gris_c', 0); d2 and m.lamina(P, [(s*1.478, Y(c-k*x_), z) for x_, z in ((.10, 1.05), (.28, 1.20), (.28, 1.36), (.10, 1.36))], 'negro_b', X)
        [P.lathe((s*1.545, Y(d), .60), X, [(.095, 0), (.095, .018), (.07, .022), (.06, .008), (0, .008)], 16 if d1 else 8, 'gris_c') for d in (7.75, 8.75, 9.75, 10.75)] if d2 else None
        if d2: P.tube([(s*1.25, Y(3.5), 1.35), (s*1.30, Y(3.8), 1.10), (s*1.28, Y(4.1), 1.30), (s*1.25, Y(4.4), 1.30)], .030, 7 if d1 else 5, 'cofre', bend=.10); P.tube([(s*1.30, Y(12.9), 1.45), (s*1.40, Y(12.9), 1.15), (s*1.36, Y(12.75), .55), (s*1.15, Y(12.5), .40)], .055, 8 if d1 else 5, 'cofre', bend=.16); [P.box((s*.9, Y(d), 1.18), (s*1.40, Y(d+.42), 1.48), 'cofre', .01 if d1 else 0) for d in (4.0, 13.4)]
    an = lambda w, z0, z1: [(-w, z1), (-w, z0+.06), (-w+.18, z0), (w-.18, z0), (w, z0+.06), (w, z1)]; P.loft([[V((x, Y(d), z)) for x, z in an(w, z0, .745)] for d, w, z0 in ((6.60, 1.15, .52), (7.22, 1.55, .30), (11.10, 1.55, .30), (11.72, 1.15, .52))], 'gris_c')
    P.box((-1.30, Y(1.0), 1.30), (1.30, Y(FIN-.05), ZB+.001), 'bajos', 0); P.box((-.95, Y(6.7), .74), (.95, Y(11.6), 1.32), 'bajos', 0)
    for s in (1, -1): P.prism([(Y(FIN-.02), ZB+.01), (Y(FIN-.02), 1.02), (Y(FIN-.10), 1.02), (Y(FIN-.30), ZB+.01)], 'x', *b.par(s*1.40, s*1.47), 'gris_c', 0)
def fuelle(o):
    """paso cubierto y barra de union con la otra seccion"""
    P, Y = o.P, o.Y; a, c = Y(FIN-.01), Y(L); n = 5 if o.d1 else 1; ys = np.linspace(a, c, 2*n+1); q = lambda w: [(-w, 1.62), (w, 1.62), (w, 3.55+w*.12), (w-.10, 3.70), (-w+.10, 3.70), (-w, 3.55+w*.12)]
    P.loft([[V((x, y_, z)) for x, z in q(.56 if j % 2 == 0 else .49)] for j, y_ in enumerate(ys)], 'junta'); P.box((-.11, Y(FIN-.4), .97), (.11, Y(L), 1.15), 'hierro', 0); P.box((-.45, Y(FIN-1.2), .75), (.45, Y(FIN), 1.30), 'bajos', 0)
    if o.d2: [P.tube([(s*.85, Y(FIN), 1.85), (s*.85, Y(FIN+.30), 1.55), (s*.85, Y(L), 1.48)], .030, 6, 'goma', bend=.15) for s in (1, -1)]
def tejado(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    # ---- costillas de los tramos
    if d2:
        for d, K in ((2.02, PB), (4.24, PA), (6.73, PA), (9.24, PA), (12.62, PA), (14.34, PA), (17.55, PA)):
            k = [(1.530, 3.77)]+K[:-1]; q = [(x, z) for x, z in k]+[(0, K[-1][1])]+[(-x, z) for x, z in k[::-1]]; nr = lambda j: V((q[min(j+1, len(q)-1)][1]-q[max(j-1, 0)][1], 0, -(q[min(j+1, len(q)-1)][0]-q[max(j-1, 0)][0]))).normalized(); w = .035
            P.loft([[V((x, Y(d)+a, z))+nr(j)*e for a, e in ((-w, -.01), (-w*.7, .030), (w*.7, .030), (w, -.01))] for j, (x, z) in enumerate(q)], 'techo')
    # ---- climatizadores sobre la cabina
    for x0 in (-.76, .10):
        x1 = x0+.66; P.box((x0-.02, Y(.88), 4.36), (x1+.02, Y(1.80), 4.585), 'ac', .008 if d1 else 0); P.prism([(Y(.90), 4.585), (Y(1.84), 4.585), (Y(1.84), 4.84), (Y(1.76), 4.905), (Y(1.02), 4.905), (Y(.90), 4.80)], 'x', x0, x1, 'ac', .010 if d1 else 0)
        if d2: [m.lamina(P, [(x, Y(d), z) for d, z in ((1.0, z0), (1.72, z0), (1.72, z0+.07), (1.0, z0+.07))], 'negro_b', (e, 0, 0)) for x, e in ((x0-.003, -1), (x1+.003, 1)) for z0 in (4.64, 4.76)]
    if d2: P.tube([(-.55, Y(2.30), 4.44), (-.55, Y(2.30), 4.98)], .010, 5, 'negro_b'); p.bocina(P, -.62, Y(2.75), 4.45, .42, .075); p.bocina(P, .62, Y(2.75), 4.45, .34, .065); P.box((-.95, Y(2.55), 4.36), (-.62, Y(2.25), 4.43), 'negro_b', 0)
    # ---- caperuza del ventilador, silenciador y registros
    P.lathe((0, Y(7.05), 4.72), (0, 0, 1), [(.55, 0), (.55, .10), (.86, .13), (.90, .17), (.86, .27), (.62, .345), (0, .365)] if d2 else [(.86, .05), (.86, .27), (.5, .36), (0, .365)], 28 if d1 else 14, 'negro_b')
    P.box((-.36, Y(8.70), 4.73), (.36, Y(9.75), 5.060), 'negro_b', .01 if d1 else 0); P.box((-.24, Y(8.82), 5.05), (.24, Y(9.63), 5.075), 'bajos', 0); P.box((-.62, Y(10.55), 4.70), (.62, Y(13.35), 4.86), 'negro_b', .01 if d1 else 0); P.box((-.42, Y(11.05), 4.85), (.42, Y(12.10), 4.985), 'negro_b', .01 if d1 else 0); P.box((-.75, Y(4.9), 4.69), (.75, Y(5.9), 4.79), 'negro_b', .01 if d1 else 0)
    for a in (14.55, 15.55, 16.55): P.box((-.92, Y(a), 4.60), (.92, Y(a+.92), 4.80), 'negro_b', .008 if d1 else 0); d1 and [P.box((-.86, Y(a+k)-.03, 4.795), (.86, Y(a+k)+.03, 4.818), 'bajos', 0) for k in np.linspace(.12, .80, 6)]
    if d2:
        for s in (1, -1):
            for a, c in ((4.9, 6.4), (10.0, 11.4), (12.8, 14.2)): P.tube([(s*.98, Y(a), 4.60), (s*.98, Y(a), 4.80), (s*.98, Y(c), 4.80), (s*.98, Y(c), 4.60)], .014, 6 if d1 else 4, 'negro_b', bend=.05)
            for d in (5.0, 7.9, 10.4, 13.6, 16.9): P.tube([(s*1.06, Y(d)-.06, 4.54), (s*1.06, Y(d)-.05, 4.63), (s*1.06, Y(d)+.05, 4.63), (s*1.06, Y(d)+.06, 4.54)], .012, 5, 'techo', bend=.03) if d1 else None
# ================= BOGIE =================
def bogie(P):
    """bogie sin placas de guarda: cada caja lleva un muelle grande delante, colgado del bastidor, y detras el brazo de arrastre; encima, el cilindro de freno de cada rueda"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; r = RR; par = b.par; AX = (-EMP, 0., EMP)
    for s in (1, -1):
        X = (s, 0, 0); g = par(s*.96, s*1.10); P.prism([(-2.74, .765), (-2.62, .755), (2.52, .755), (2.68, .80), (2.68, .985), (-2.74, .985)], 'x', *g, 'bogie', bv); d2 and P.box((s*1.09, -2.70, .955), (s*1.125, 2.64, .985), 'bogie', 0)
        for e in AX:
            ys = e-.54
            # caja y sus dos orejas
            P.lathe((s*.90, e, r), X, [(.19, 0), (.19, .14), (.165, .15), (.165, .25), (.13, .255), (.12, .30), (0, .31)] if d2 else [(.18, 0), (.16, .29), (0, .30)], 22 if d1 else 10, 'cofre'); d1 and [P.bolt((s*1.155, e+.145*cos(a), r+.145*sin(a)), X, .012, 'bogie') for a in np.linspace(0, 2*pi, 6, endpoint=False)]
            P.prism([(ys-.17, .185), (ys-.17, .235), (e-.22, .30), (e-.16, .62), (e+.16, .62), (e+.30, .52), (e+.30, .40), (e, .30), (ys+.20, .15), (ys+.02, .13)], 'x', *par(s*.97, s*1.10), 'cofre', bv)
            if d2: b.muelle(P, s*1.13, ys, .245, .585, .115, .027, 5, 'muelle', platos=False); P.cyl((s*1.13, ys-.20, .665), (s*1.13, ys+.12, .665), .085, 12 if d1 else 7, 'bajos'); P.box((s*1.0, ys+.09, .575), (s*1.24, ys+.23, .765), 'bogie', bv); P.box((s*1.0, ys-.26, .60), (s*1.20, ys-.19, .765), 'bogie', 0)
            else: P.cyl((s*1.13, ys, .23), (s*1.13, ys, .76), .13, 6, 'muelle')
            # brazo de arrastre
            P.prism([(e+.34, .77), (e+.56, .77), (e+.47, .52), (e+.52, .42), (e+.50, .27), (e+.36, .27), (e+.34, .42)], 'x', *par(s*1.02, s*1.15), 'bogie', bv); d2 and P.cyl((s*1.02, e+.24, .47), (s*1.16, e+.24, .47), .055, 10, 'bogie')
            # freno: cilindro a lo ancho y tambor a lo largo
            P.lathe((s*1.08, e+.02, .872), X, [(.13, 0), (.13, .10), (.112, .11), (.112, .30), (.095, .315), (0, .32)] if d2 else [(.12, 0), (.11, .31), (0, .32)], 18 if d1 else 8, 'cofre'); P.box((s*1.08, e-.13, .76), (s*1.20, e+.13, 1.0), 'cofre', bv)
            P.lathe((s*1.26, e+.17, .885), (0, 1, 0), [(.09, 0), (.145, .015), (.150, .05), (.150, .26), (.16, .265), (.16, .285), (.13, .31), (0, .32)] if d2 else [(.14, 0), (.15, .29), (0, .32)], 20 if d1 else 8, 'cofre'); d1 and P.cyl((s*1.16, e+.02, .99), (s*1.16, e+.02, 1.045), .055, 9, 'rojo_f')
            if d1: P.tube([(s*1.16, e+.05, 1.0), (s*1.22, e+.12, 1.07), (s*1.26, e+.32, 1.05)], .012, 6, 'goma', bend=.05); P.viga((s*1.0, e+.62, .70), (s*1.0, e+.52, .22), .05, .03, X, 'hierro', 0)
        d2 and P.tube([(s*1.07, -2.70, 1.02), (s*1.07, 2.60, 1.02)], .016, 6 if d1 else 4, 'hierro')
        for y_ in (-1.15, 1.20): d2 and P.lathe((s*.98, y_, .98), (0, 0, 1), [(.20, 0), (.20, .05), (.15, .06), (.15, .28), (.2, .29), (.2, .33)], 16 if d1 else 8, 'cofre')
    b.traviesas(P, (-2.68, 2.60), .76, .97, .97, .06); b.traviesas(P, (-.95, .95), .66, .97, .97, .16); P.cyl((0, 0, .62), (0, 0, 1.2), .22, 16, 'hierro'); b.zapatas(P, AX, r); b.motores(P, AX, r, (1, 1, -1), .32)
def dibuja(o):
    m.cuerpo(o, C1); m.cuerpo(o, C2); m.extremos(o, morro, (0,)); pechera(o); costados(o); tejado(o); fuelle(o)
E = (-EMP, 0., EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=False)]
U = m.Maquina('RZD_2TE116', 'modelos/locomotoras/rzd_2te116', AQUI+'/salida', H, L, W, PA[-1][1], BO, dibuja, ze=1.055, E1=E1, E2=L-E1, ancho_total=3.65, W_cornisa=1.541, maximo=(85000, 26000, 6000), doble=True)
DATOS = dict(id='rzd_2te116', nombre='RZD 2ТЭ116', tipo='diesel', potencia_kw=4500, esfuerzo_arranque_kn=797, velocidad_max_kmh=100, masa_t=276, longitud_m=2*L, distancia_pivotes_m=PIV, radio_rueda_m=RR, secciones=[dict(centro_m=round(E1-L, 3), girado=False), dict(centro_m=round(L-E1, 3), girado=True)], longitud_seccion_m=L, precio_compra=2100000, alquiler_mensual=32000, mantenimiento_km=4.6, notas='')
VISTAS = m.vistas_de(L, {'o_lateral': ((-60, L-E1, 2.62), (0, L-E1, 2.62), 2*L+.9, (2400, 420)), 'o_planta': ((0, L-E1, 40), (0, L-E1, 0), 2*L+.9, (2400, 380))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/rzd_2te116', DATOS, VISTAS, 120)
