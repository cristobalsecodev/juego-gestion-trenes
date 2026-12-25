"""Automotor diesel serie 594, TRD: coche M con el frente reformado y coche G con el frente de goma de origen. Datos, textura y piezas propias; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_594', carpeta='modelos/unidades/renfe_594', sal=SAL)
LC, P1, P2 = 23.674, 3.15, 20.75; E1 = (P1+P2)/2; PIV = P2-P1            # la mitad de los 47,348 m publicados; pivotes medidos en foto
NA, MO = '#e2662c', '#7c1c62'
SEC_ = [(1.36, .42), (1.415, .80), (1.455, 1.0), (1.465, 1.30), (1.4685, 2.95), (1.43, 3.20), (1.32, 3.44), (1.10, 3.64), (.78, 3.77), (.40, 3.86), (0, 3.888)]
SECF = u.afina(SEC_, 2.95)
def sec(lv): return SECF if lv == 0 else [SEC_[i] for i in ((0, 1, 3, 4, 5, 6, 7, 8, 10) if lv == 1 else (0, 1, 3, 4, 6, 8, 10))]
f_ = lambda *p: [('f', x, z) for x, z in p]; arco = lambda r, d: [(r*k/16, d*(1-math.sqrt(1-(1-k/16)**2))) for k in range(17)]
# ================= FRENTES =================
# Reformado: caja de fibra sobre la cabina de origen. Los bajos van a plomo y de la luna para arriba se inclina hacia atras; la luna queda en un plano algo hundido entre dos montantes blandos. Medido en fotos de Medina, Gomecello, Zaragoza y del taller
rampa = lambda v, r=.10: r*np.logaddexp(0, np.asarray(v, float)/r)                       # recta que arranca sin arista
def fondo_m(x, z):
    x = np.abs(x); m = np.clip((x-.93)/.26, 0, 1); m = m*m*(3-2*m); c = rampa(z-2.02); return .055*x*x+c*(.255-.095*m)+.22*rampa(.86-z, .05)
def radio_m(an): k = np.clip((np.abs(an)-1.75)/.95, 0, 1); return 1-.52*k*k*(3-2*k)      # arriba el canto es mas vivo que a los lados
LUNA = u.redonda(f_((0, 2.235), (.825, 2.235), (.868, 3.315), (0, 3.345)), (0, .085, .10, 0), 6); FARO = u.redonda(f_((.612, 1.402), (1.062, 1.402), (1.062, 1.642), (.612, 1.642)), .055, 5); GANCHO = u.redonda(f_((0, .42), (.95, .42), (.90, 1.02), (0, 1.045)), (0, 0, .34, 0), 8); LUZ = u.redonda(f_((0, 3.495), (.275, 3.495), (.275, 3.765), (0, 3.765)), (0, .04, .04, 0), 4)
def marcos(X, Z, k):
    aa = lambda v: np.clip(v*k+.5, 0, 1)
    def caja(x0, x1, z0, z1, q): a, b = np.abs(X-(x0+x1)/2)-((x1-x0)/2-q), np.abs(Z-(z0+z1)/2)-((z1-z0)/2-q); return aa(q-np.hypot(np.maximum(a, 0), np.maximum(b, 0))-np.minimum(np.maximum(a, b), 0))
    return aa, caja
def pintura(X, D_, Z, A):
    k = 330; aa, caja = marcos(X, Z, k); c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .28, np.float32)
    for a, b, q in ((1.185, 1.265, 'naranja'), (1.005, 1.135, 'franja')): c = mix(c, A.C[q], np.minimum(aa(Z-a), aa(b-Z)))
    q = aa(.80-Z); c = mix(c, A.C['faldon'], q); r = r+.3*q
    for m in (caja(-2, .33, 3.44, 3.82, .055), caja(.557, 1.117, 1.347, 1.697, .035)): c = mix(c, A.C['negro'], m); r = r*(1-m)+.45*m
    e = .07+.043*np.clip((Z-2.235)/1.08, 0, 1); m = caja(-2, .825+e, 2.165, 3.39+.03*np.clip(1-X/.8, 0, 1), .13); c = mix(c, A.C['negro'], m); m = aa(D_-(.78-.016)); return mix(c, A.C['negro'], m), r
PLACA = u.redonda(f_((0, 1.51), (.47, 1.51), (.47, 1.905), (0, 1.905)), (0, .02, .02, 0), 3)
FM = u.Testero(SECF, arco(.42, .78), fondo_m, dict(luna=LUNA, faro=FARO, gancho=GANCHO, luz=LUZ), pintura, [(PLACA, False, 3)], zc=2.0, radio=radio_m, rotulos=[(lambda im, D_, e: at.renfe(im, 1, 1, im.width-2, im.height-2, MO), 0, 1.70, .69, .272)])
# De goma: detras del anillo hay una puerta con marco naranja, su luna, y debajo un panel negro con cuatro luces. Medido en las fotos de Vía Libre, abril de 2008, y en una de frente de Valladolid
LUNA_G = u.redonda(f_((0, 2.365), (.628, 2.365), (.605, 3.31), (0, 3.33)), (0, .05, .12, 0), 6); GANCHO_G = f_((0, .42), (1.40, .42), (1.40, 1.22), (0, 1.22)); PANEL_G = u.redonda(f_((0, 1.465), (.70, 1.465), (.71, 2.185), (0, 2.185)), (0, .15, .07, 0), 6)
def goma(X, D_, Z, A):
    aa, caja = marcos(X, Z, 420); c = np.broadcast_to(A.C['caucho'], X.shape+(3,)).copy(); r = np.full(X.shape, .55, np.float32); w = .772-.05*np.clip((Z-2.2)/1.2, 0, 1)
    q = np.maximum(caja(-2, w, 1.70, 3.46, .19)*aa(Z-1.75), 0); c = mix(c, A.C['naranja'], q); m = caja(-2, w-.066, 2.295, 3.40, .14); c = mix(c, A.C['negro'], m); c = mix(c, A.C['junquillo'], caja(-2, .655, 2.34, 3.355, .10)*(1-caja(-2, .640, 2.353, 3.342, .09))); p = caja(-2, .725, 1.445, 2.20, .13); c = mix(c, A.C['negro'], p); c = mix(c, A.C['panel'], caja(-2, .70, 1.468, 2.182, .11))
    for x0, x1 in ((.36, .49), (.20, .30)): c = mix(c, A.C['negro'], caja(x0, x1, 2.225, 2.262, .008))                                     # pestillos de la puerta
    return c, r-.2*q
FG = u.Testero(SECF, [(0, .62), (.035, .60), (.07, .37), (.12, .265), (.20, .23)], lambda x, z: 0*z, dict(luna=LUNA_G, gancho=GANCHO_G), goma, [(PANEL_G, False, 3)], zc=2.0, rotulos=[(lambda im, D_, e: at.renfe(im, 1, 1, im.width-2, im.height-2, '#f0f0ee'), 0, 1.86, .80, .315)])
def anillo_goma(o):
    """anillo de goma: superficie lisa de seccion redonda entre el contorno del coche y la boca del frente"""
    P, Y = o.P, o.Y; lv = P.lv; na, nd = ((112, 15), (44, 7), (22, 4))[lv]; se = lambda v, n: math.copysign(abs(v)**(2/n), v)
    fuera = np.array([(x, z) for x, z in sec(0) if z > .78]+[(-x, z) for x, z in sec(0)[-2::-1] if z > .78]); PATA = [(.30, 1.165), (.60, 1.150), (.69, 1.07), (.74, .90), (.80, .835), (.92, .80), (1.28, .755), (1.385, .80)]; fuera = np.vstack([PATA, fuera, [(-x, z) for x, z in PATA[::-1]]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([fuera, fuera[:1]]), axis=0), axis=1))]; T = np.linspace(0, s[-1], na, endpoint=False); O = np.c_[[np.interp(T, s, np.r_[fuera[:, k], fuera[0, k]]) for k in (0, 1)]].T
    c = np.array([0, 2.455]); an = np.arctan2(O[:, 1]-c[1], O[:, 0]-c[0]); I = np.c_[[.795*se(math.cos(a), 6.5)*(1-.035*math.sin(a)) for a in an], [c[1]+1.035*se(math.sin(a), 6.5) for a in an]]
    perfil = [(0, .622), (-.014, .59), (-.014, .34), (.003, .20), (.045, .10), (.11, .035), (.21, .004), (.34, 0), (.52, .006), (.68, .028), (.80, .065), (.90, .115), (.96, .165), (.99, .21), (1.005, .26)]; w = np.linspace(0, 1, nd); L = np.r_[0, np.cumsum([math.hypot((b[0]-a[0])*.5, b[1]-a[1]) for a, b in zip(perfil, perfil[1:])])]; L /= L[-1]
    f = [u.PchipInterpolator(L, [q[k] for q in perfil]) for k in (0, 1)]; anillos = [[(*(O[i]+(I[i]-O[i])*float(f[0](v))), Y(float(f[1](v))+.05)) for i in range(na)] for v in w]
    P.loft([[(x, y, z) for x, z, y in q] for q in anillos], 'caucho', caps=False)
# ================= TEXTURA =================
def r_renfe(col): return lambda im, D_, e: at.renfe(im, 3, 3, im.width-6, im.height-6, col)
txt = lambda t, k=.62, col='#33373b', **o: (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular', **o))
def r_md(im, D_, e): at.renfe(im, 3, 3, im.width*.52, im.width*.52/at.LOGO_AN, '#dfe2e4'); texto(im, im.width*.27, im.height*.91, 'Media Distancia', im.height*.15, '#dfe2e4', b='Sans-Regular')
ROT = {'caf': (.26, .075, 'blanco', 420, lambda im, D_, e: texto(im, 4, im.height*.84, 'CAF', im.height*.80, '#3a3d40', an=1.15)), 'renfe2': (.46, .18, 'blanco', 480, r_renfe(MO)), 'md': (.92, .42, 'azul', 420, r_md), 'm_M': (1.10, .09, 'blanco', 420, txt('95 71 9 594 011-5')), 'm_G': (1.10, .09, 'blanco', 420, txt('95 71 9 594 101-4')), 'uno': (.12, .14, 'blanco', 420, txt('1', .7)), 'gato': (.10, .10, 'faldon', 420, lambda im, D_, e: poli(im, [(4, 30), (38, 30), (21, 8)], '#d8d8d4'))}
A = at.Atlas('T_594', SAL, [(1.185, 1.265, 'naranja'), (1.005, 1.135, 'franja'), (0, .80, 'faldon')], ROT, z=(.40, 3.50), limpio=(1.45, 'blanco'), lineas=[(z, 2, -.35) for z in np.arange(1.40, 3.42, .105)]+[(.80, 3, -1.)], techo='techo', lados={'goma': [(1.00, 1.115, 'franja'), (0, .80, 'faldon')]}, zonas={'morro': (1250, 1350, lambda A, w, h: FM.pinta(A, w, h)), 'goma': (1000, 1100, lambda A, w, h: FG.pinta(A, w, h))},
    pal={'franja': (MO, .30, 0), 'naranja': (NA, .30, 0), 'blanco': ('#e4e2da', .32, 0), 'faldon': ('#4d5051', .65, 0), 'techo': ('#8b9094', .6, 0), 'azul': ('#161b21', .12, 0), 'caucho': ('#1b1b1c', .60, 0), 'panel': ('#111214', .35, 0), 'junquillo': ('#8d9296', .4, .3), 'cubeta': ('#b9bcba', .3, .2), 'asiento': ('#2c6167', .88, 0), 'mampara': ('#d98a35', .5, 0), 'col_int': ('#e3e0d2', .6, 0), 'techo_i': ('#4b4468', .7, 0)}, mugre=1.25, mugre_techo=1.5)
u.preparar(A); V, lamina, sin, cos, pi, rr, marco = u.V, u.lamina, u.sin, u.cos, u.pi, u.rr, u.marco
# ================= PIEZAS PROPIAS =================
VCAB = ((1.74, 2.05), (2.12, 2.84)); FALDON = ((5.45, 8.15, 1), (8.35, 9.75, 1), (9.95, 12.55, 0), (12.75, 13.75, 1), (13.95, 16.45, 1))          # luna de la puerta de la cabina; paneles del faldon: de, a, si llevan rejilla
def extra(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; g = c.t == 'G'; M = c.morro; nr = 4 if d1 else 2; sw = 'cofre'
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        # ---- puerta de la cabina, con pasamanos
        if d2:
            marco(P, rr(*VCAB, .04, nr), S, -.004, .016, -.002, .008, 'goma')
            for d in (1.42, 2.44): P.tube([S(d, 1.24, 0), S(d, 1.24, .05), S(d, 2.42, .05), S(d, 2.42, 0)], .014, 7 if d1 else 5, 'visor', bend=.03)
            P.box(S(2.10, 1.86, 0), S(2.18, 1.92, .02), 'inox', 0); P.box((s*.95, Y(1.62), .50), (s*1.32, Y(2.28), .53), 'hierro', 0); P.box((s*.95, Y(1.62), .82), (s*1.28, Y(2.28), .85), 'hierro', 0)
        if d2: P.tube([S(1.66, 3.02, -.005), S(1.66, 3.02, .04), S(1.70, 2.80, .06)], .012, 6, 'visor'); P.box(S(1.62, 2.48, .012), S(1.80, 2.82, .088), 'negro', .03 if d1 else 0); P.box(S(1.60, 2.96, 0), S(1.72, 3.07, .045), 'gris', .008 if d1 else 0)
        # ---- faldon: paneles con rejilla de los dos motores y hueco del deposito
        for a, b, k in FALDON:
            q = rr((a, .455), (b, .765), .03, nr)
            if k:
                if d2: marco(P, q, S, -.004, .03, -.004, .012, 'faldon'); n = int((b-a)/(.07 if d1 else .2)); [lamina(P, [S(a+(b-a)*(i+.15)/n, .47, .005), S(a+(b-a)*(i+.6)/n, .47, .005), S(a+(b-a)*(i+.6)/n, .75, .011), S(a+(b-a)*(i+.15)/n, .75, .011)], 'visor', X) for i in range(n)]
            else: P.cyl(S(a+.25, .61, -.12), S(b-.25, .61, -.12), .150, 16, 'chapa', bev=.03 if d1 else 0)

    # ---- techo: rejillas de la cabina, climatizacion, ventiladores y escapes
    for a, b, w, z in ((.95, 3.0, .85, 3.93), (6.2, 9.8, .80, 3.96), (11.9, 15.9, .70, 3.95), (17.4, 20.2, .80, 3.94)):
        P.box((-w, Y(a), 3.70), (w, Y(b), z), sw, .03 if d1 else 0)
        for i in range(int((b-a-.2)/.16) if d1 else 0): P.box((-w+.08, Y(a+.12+.16*i), z-.004), (w-.08, Y(a+.20+.16*i), z+.008), 'negro', 0)
    for d in (12.75, 14.35): P.lathe((0, Y(d), 3.92), (0, 0, 1), [(.40, 0), (.40, .20), (.37, .22), (.35, .16), (0, .15)] if d2 else [(.40, 0), (.40, .22), (0, .22)], 24, 'hierro'); [P.viga((-.36*cos(k), Y(d)-.36*sin(k), 4.13), (.36*cos(k), Y(d)+.36*sin(k), 4.13), .02, .012, (0, 0, 1), 'negro', 0) for k in (np.arange(4)*pi/4 if d1 else ())]
    P.cyl((.42, Y(15.4), 3.85), (.42, Y(15.4), 4.10), .07, 10, 'oxido')
    for d in ((1.6, 2.2) if d2 else ()): P.cyl((0, Y(d), 3.92), (0, Y(d), 4.12), .035, 8, 'blanco', r2=.02)
    # ---- frente: enganche en su hueco, faros, limpiaparabrisas y quitapiedras
    f = lambda x, z, k=0.: (lambda q: V((x, Y(q[1]+c.morro0)-k, z)))(M(*M.param([('f', abs(x), z)]).T)[0]); W = .86 if not g else .75; z1 = 1.03 if not g else 1.20
    if not d2: P.box((-W, Y(.45), .44), (W, Y(.5), z1), 'negro', 0); P.box((-1.38, Y(.66), .50), (1.38, Y(.70), 1.26), 'negro', 0) if g else None; return
    P.box((-W-.05, Y(1.3), .40), (W+.05, Y(1.35), z1+.05), 'negro', 0); [lamina(P, [f(s*W, z, -.01) for z in (.44, .52, .62, .74, .85, z1-.2)]+[V((s*W, Y(1.3), z1)), V((s*W, Y(1.3), .44))], 'negro', (-s, 0, 0)) for s in (1, -1)]; lamina(P, [f(-W*.7, z1+.01, -.01), f(0, z1+.01, -.01), f(W*.7, z1+.01, -.01), V((W, Y(1.3), z1)), V((-W, Y(1.3), z1))], 'negro', (0, 0, -1))
    u.enganche(P, Y, .115, .74)
    u.quitapiedras(P, Y, [(0, .30), (.62, .31), (1.02, .38), (1.22, .62), (1.22, 1.2)], [(.40, .01), (.385, 0), (.17, .03), (.15, .06)], 'faldon', 1.4)
    [P.box((x-.085, Y(.92), 3.86), (x+.085, Y(.80), 4.02), 'gris', .012 if d1 else 0) for x in (-.20, .20)]; P.tube([V((-.12, Y(.86), 3.98)), V((-.05, Y(.86), 4.03)), V((.05, Y(.86), 4.03)), V((.12, Y(.86), 3.98))], .009, 5, 'inox')          # antenas y bocinas del borde del techo
    if g:                                                               # anillo, cantoneras de los bajos, luces y limpiaparabrisas colgado de arriba
        anillo_goma(o); [P.loft([[V((s*x, Y(d), z)) for x, z in ((.62, .47), (1.27, .47), (1.36, .90), (.62, .98))] for d in (.13, .60)], 'faldon') for s in (1, -1)]
        for s in (1, -1):
            for z, k in ((1.842, '$faro'), (2.045, 'optroja')): u.optica(P, f(s*.572, z)+V((0, -.016, 0)), (0, -1, 0), .066, k); P.lathe(f(s*.572, z), (0, -1, 0), [(.092, -.01), (.092, .006), (.080, .010), (.072, 0)], 20, 'negro', False) if d1 else None
        u.optica(P, f(0, 3.255)+V((0, -.018, 0)), (0, -1, 0), .074); q = f
        P.cyl(q(.06, 3.375, -.01), q(.06, 3.375, .055), .032, 10, 'negro'); [P.tube([q(.06+e, 3.375, .05), q(.30+e*.8, 3.10, .06), q(.455, 2.90+e*.6, .045)], .009, 6, 'negro') for e in (0, .055)]; P.tube([q(.440, 3.215, .020), q(.458, 2.90, .030), q(.468, 2.52, .020)], .011, 5, 'goma'); P.box(q(.435, 2.86, .022), q(.48, 2.94, .052), 'negro', 0); return
    for s in (1, -1):                                                   # faros: cubeta clara con dos opticas iguales, una junto a otra; la de fuera es ademas la roja de cola
        u.cubeta(P, M, FARO, lambda x, z, k, s=s: f(s*x, z, k), .085, 'cubeta', nr)
        for x, k, rg in ((.735, '$faro', .098), (.943, 'optroja', .098)): u.optica(P, f(s*x, 1.522, -.040), (s*.05, -1, 0), rg, k, 'visor')
    nl = V((0, -1, .30)); u.cubeta(P, M, LUZ, lambda x, z, k: f(x, z, k), .10, 'negro', nr, True)
    for x in (-.130, .130): u.optica(P, f(x, 3.63, -.055), nl, .105, '$faro', 'alu')
    q = f; P.box(q(-.09, 1.915, -.02), q(.09, 1.975, .035), 'negro', .008 if d1 else 0)                                                      # limpiaparabrisas de dos brazos: nace bajo la luna y para a un lado
    for e in (-.045, .045): P.cyl(q(e, 1.945, .0), q(e, 1.945, .06), .022, 8, 'negro'); P.tube([q(e, 1.945, .055), q(.21+e, 2.31, .075), q(.475+e*.5, 2.70+e, .050)], .011, 6, 'negro')
    P.tube([q(.425, 3.07, .020), q(.475, 2.70, .032), q(.525, 2.27, .020)], .012, 5, 'goma'); P.box(q(.452, 2.655, .022), q(.50, 2.745, .058), 'negro', 0)
# ================= COCHES =================
VZ = (2.05, 2.785); _v = [(3.38+1.895*i, 3.38+1.895*i+1.60, *VZ) for i in range(7)]+[(19.65, 20.85, *VZ), (21.35, 22.55, *VZ)]; w = (.13, 1.92, 2.74); PU = [(17.175, .425, .42, 2.90, -1, w), (18.025, .425, .42, 2.90, 1, w)]; W2, H2 = (-.99, -.52, .52, .99), .22
BANDAS = [(3.28, 16.70, 2.03, 2.80), (18.50, 23.30, 2.03, 2.80)]
def placas(t):
    """lo que va pintado o enrasado en la chapa: puerta de la cabina, letrero, rejillas del faldon y, en el de goma, el marco naranja de las bandas"""
    L = [(0, rr((a, .455), (b, .765), .03, 2), 'negro') for a, b, _ in FALDON]+[(0, rr((14.0, 3.02), (14.5, 3.14), 0, 1), 'azul', 1)]
    for q, a, b, k in ((rr((1.40, 1.18), (2.46, 3.20), .22, 5), -.004, .004, 'gris'), (rr((1.50, 1.24), (2.36, 3.12), .16, 5), -.005, .007, 'negro')): f, d = u.aro(q, a, b); L += [(0, f, k, 1), (0, d, '#lado', 1)]
    return L+[(0, rr(*VCAB, .04, 3), 'vidrio')]+([(0, rr((a-.058, z0-.058), (b+.058, z1+.058), .258, 5), 'naranja') for a, b, z0, z1 in BANDAS] if t == 'G' else [])
def coche(t, M, D0, **k):
    d = dict(E1=E1, E2=LC-E1, piv=(-PIV/2, PIV/2), sec=sec, morro0=.06, za=1.30, zb=2.95, zt=3.44, ini=D0+.06, fin=LC-.26, motor=True, cabina=True, radio=.44, emp=2.65, gap=1.78, zgap=.80, zs=1.28, zc=3.42, ze=.72, int0=2.95, ven=(_v, _v), pu=PU, r_ven=.10, r_pu=.12, onda=3, corre=.86, r_banda=.20, banda=BANDAS, enrasado=True, placas=placas(t), rotulos=[('caf', 1.12, .905, 0), ('renfe2', 2.86, 2.62, 0), ('md', 19.06, 2.44, 0), ('m_'+t, 10.2, .945, 0), ('uno', 18.55, 1.72, 0), ('gato', 5.2, .71, 0), ('gato', 16.2, .71, 0)], cortes=[5.13, 10.81, 16.62, 18.9], morro=M, vidrios=dict(luna='hueco', faro='hueco', gancho='nada', luz='hueco'), mando=1.05, zcab=1.55, bogie=lambda P: u.bogie(P, 2.65, .44, True), col_int='col_int', extra=extra,
      filas=[(3.25, 16.3, 14, W2, 'asiento', 0, H2), (19.7, 21.6, 2, W2, 'asiento', 0, H2)], mamparas=[(16.5, .45, 'mampara'), (18.75, .45, 'mampara'), (22.0, .45, 'mampara')]); d.update(k); return u.Coche(t, **d)
COCHES = [coche('M', FM, .78), coche('G', FG, .62, morro_zona='goma', lado='#lado_goma', forro=False, vidrios=dict(luna='hueco', gancho='nada'), mando=1.05)]
INFO = {'M': ('Coche motor con el frente reformado', 48.5, 63), 'G': ('Coche motor con el frente de goma de origen', 48.5, 63)}
DATOS = dict(id='renfe_594', nombre='Serie 594, TRD', tipo='unidad_diesel', servicio=['media_distancia', 'regional'], potencia_kw=1200, esfuerzo_arranque_kn=96, velocidad_max_kmh=160, ancho_variable=False, unidades_acoplables_max=5, notas='Publicado: 47,348 m, 97 t, 1 200 kW, 160 km/h y 126 plazas por unidad de dos coches. El esfuerzo de arranque es supuesto. Hay dos composiciones: reformada, con dos M, y de origen, con dos G. El segundo coche va girado 180°.')
R9 = (1500, 900); MM, GG = [('M', 0), ('M', 1)], [('G', 0), ('G', 1)]
VISTAS = {'tres_cuartos': ((-9.4, -8.6, 2.5), (-.2, 4.6, 1.9), 36, R9, MM, 0), 'goma': ((-9.4, -8.6, 2.5), (-.2, 4.6, 1.9), 36, R9, GG, 0), 'frente': ((-1.6, -7.2, 2.3), (0, 0, 2.0), 40, (1100, 1000), MM[:1], 0), 'frente_goma': ((-1.6, -7.2, 2.3), (0, 0, 2.0), 40, (1100, 1000), GG[:1], 0), 'perfil': ((-14, .9, 2.0), (0, .9, 2.0), 60, R9, MM[:1], 0), 'perfil_goma': ((-5.0, -6.2, 2.0), (-.4, .5, 1.9), 44, R9, GG[:1], 0), 'o_lateral': ((-60, 11.8, 2.1), (0, 11.8, 2.1), 24.8, (1900, 420), MM[:1], 0), 'o_tren': ((-90, LC, 2.1), (0, LC, 2.1), 49, (1900, 260), MM, 0),
 'puertas': ((-5.6, 13.6, 2.2), (-1.0, 17.8, 1.6), 32, R9, MM[:1], 1), 'interior': ((-3.6, 7.2, 2.7), (-.2, 9.6, 2.0), 34, R9, MM[:1], 0), 'bogie': ((-5.0, .9, 1.1), (-1.0, 3.2, .7), 36, R9, MM[:1], 0), 'techo': ((-7, 4, 8.5), (0, 13.5, 3.4), 34, R9, MM, 0), 'enganche': ((-1.5, -2.2, 1.3), (0, .3, .85), 38, R9, MM[:1], 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_594', dict(DATOS), INFO, [('Reformada', MM), ('De origen', GG)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_594', 2.937, 3.888)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
