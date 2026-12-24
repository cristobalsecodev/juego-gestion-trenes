"""Automotor diesel serie 594, TRD: coche M con el frente reformado y coche G con el frente de goma de origen. Datos, textura y piezas propias; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_594', carpeta='modelos/unidades/renfe_594', sal=SAL)
LC, P1, P2 = 23.674, 3.15, 20.75; E1 = (P1+P2)/2; PIV = P2-P1            # la mitad de los 47,348 m publicados; pivotes medidos en foto
NA, MO = '#e2662c', '#7c1c62'
SEC_ = [(1.36, .42), (1.42, .87), (1.455, 1.0), (1.465, 1.30), (1.4685, 2.95), (1.43, 3.20), (1.32, 3.44), (1.10, 3.64), (.78, 3.77), (.40, 3.86), (0, 3.888)]
SECF = u.afina(SEC_, 2.95)
def sec(lv): return SECF if lv == 0 else [SEC_[i] for i in ((0, 1, 3, 4, 5, 6, 7, 8, 10) if lv == 1 else (0, 1, 3, 4, 6, 8, 10))]
f_ = lambda *p: [('f', x, z) for x, z in p]; arco = lambda r, d: [(r*k/16, d*(1-math.sqrt(1-(1-k/16)**2))) for k in range(17)]
# ================= FRENTES =================
LUNA = u.redonda(f_((0, 2.20), (.95, 2.20), (.925, 3.30), (0, 3.31)), (0, .11, .13, 0), 6); FARO = u.redonda(f_((.655, 1.455), (1.045, 1.455), (1.035, 1.765), (.655, 1.765)), .03, 3); GANCHO = u.redonda(f_((0, .42), (.88, .42), (.80, .96), (0, .985)), (0, 0, .30, 0), 7); LUZ = u.redonda(f_((0, 3.42), (.235, 3.42), (.235, 3.665), (0, 3.665)), (0, .03, .03, 0), 3)
def pintura(X, D_, Z, A):
    k = 330; aa = lambda v: np.clip(v*k+.5, 0, 1); c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .28, np.float32)
    for a, b, q in ((1.195, 1.265, 'naranja'), (1.02, 1.12, 'franja')): c = mix(c, A.C[q], np.minimum(aa(Z-a), aa(b-Z)))
    for x, a, b, e in ((.94, 2.20, 3.31, .065), (.235, 3.42, 3.665, .035)): c = mix(c, A.C['negro'], np.minimum(np.minimum(aa(x+e-X), aa(b+e-Z)), aa(Z-a+e))*aa(.14-np.hypot(np.maximum(X-(x+e-.14), 0), np.maximum(np.abs(Z-(a+b)/2)-((b-a)/2+e-.14), 0))))
    q = np.minimum(np.minimum(aa(X-.625), aa(1.072-X)), np.minimum(aa(Z-1.425), aa(1.795-Z))); c = mix(c, A.C['negro'], q); q = aa(.87-Z); c = mix(c, A.C['faldon'], q); return c, r+.3*q
FM = u.Testero(SECF, arco(.46, .78), lambda x, z: .10*x*x+.09*np.maximum(z-1.7, 0), dict(luna=LUNA, faro=FARO, gancho=GANCHO, luz=LUZ), pintura, [(f_((0, 1.82), (.38, 1.82), (.38, 2.12), (0, 2.12)), False, 3)], zc=2.0, rotulos=[(lambda im, D_, e: at.renfe(im, 1, 1, im.width-2, im.height-2, MO), 0, 1.53, .80, .315)])
# De goma: detras del anillo hay una puerta con marco naranja, su luna, y debajo un panel negro con cuatro luces. Medido en las fotos de Vía Libre, abril de 2008
LUNA_G = u.redonda(f_((0, 2.31), (.62, 2.31), (.605, 3.29), (0, 3.31)), (0, .07, .16, 0), 6); GANCHO_G = f_((0, .42), (1.40, .42), (1.40, 1.22), (0, 1.22))
def goma(X, D_, Z, A):
    k = 420; aa = lambda v: np.clip(v*k+.5, 0, 1); caja = lambda a, z0, z1, q: aa(-(np.hypot(np.maximum(X-(a-q), 0), np.maximum(np.abs(Z-(z0+z1)/2)-((z1-z0)/2-q), 0))+np.minimum(np.maximum(X-(a-q), np.abs(Z-(z0+z1)/2)-((z1-z0)/2-q)), 0)-q)); c = np.broadcast_to(A.C['caucho'], X.shape+(3,)).copy(); r = np.full(X.shape, .55, np.float32)
    a = .74-.07*np.clip((Z-2.2)/1.2, 0, 1); q = caja(a, 1.70, 3.40, .17); c = mix(c, A.C['naranja'], q); c = mix(c, A.C['negro'], caja(a-.055, 2.27, 3.345, .13)); c = mix(c, A.C['panel'], caja(.70, 1.30, 2.165, .06)); return c, r-.2*q
FG = u.Testero(SECF, [(0, .62), (.02, .60), (.10, .585)], lambda x, z: 0*z, dict(luna=LUNA_G, gancho=GANCHO_G), goma, [(u.redonda(f_((0, 1.30), (.70, 1.30), (.70, 2.165), (0, 2.165)), (0, .06, .06, 0)), False, 3)], zc=2.0, rotulos=[(lambda im, D_, e: at.renfe(im, 1, 1, im.width-2, im.height-2, '#f0f0ee'), 0, 1.79, .82, .323)])
def anillo_goma(o):
    """anillo de goma: superficie lisa de seccion redonda entre el contorno del coche y la boca del frente"""
    P, Y = o.P, o.Y; lv = P.lv; na, nd = ((112, 15), (44, 7), (22, 4))[lv]; se = lambda v, n: math.copysign(abs(v)**(2/n), v)
    fuera = np.array([(x, z) for x, z in sec(0) if z > .78]+[(-x, z) for x, z in sec(0)[-2::-1] if z > .78]); fuera = np.vstack([[(.58, .93), (.70, .86), (1.30, .74), (1.40, .80)], fuera, [(-1.40, .80), (-1.30, .74), (-.70, .86), (-.58, .93)]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([fuera, fuera[:1]]), axis=0), axis=1))]; T = np.linspace(0, s[-1], na, endpoint=False); O = np.c_[[np.interp(T, s, np.r_[fuera[:, k], fuera[0, k]]) for k in (0, 1)]].T
    c = np.array([0, 2.33]); an = np.arctan2(O[:, 1]-c[1], O[:, 0]-c[0]); I = np.c_[[.90*se(math.cos(a), 5.5) for a in an], [c[1]+1.05*se(math.sin(a), 5.5) for a in an]]
    perfil = [(0, .66), (0, .30), (.012, .17), (.05, .075), (.12, .02), (.24, 0), (.45, 0), (.62, .012), (.76, .05), (.87, .12), (.95, .21), (1., .33), (1.02, .47), (1.02, .62)]; w = np.linspace(0, 1, nd); L = np.r_[0, np.cumsum([math.hypot((b[0]-a[0])*.5, b[1]-a[1]) for a, b in zip(perfil, perfil[1:])])]; L /= L[-1]
    f = [u.PchipInterpolator(L, [q[k] for q in perfil]) for k in (0, 1)]; anillos = [[(*(O[i]+(I[i]-O[i])*float(f[0](v))), Y(float(f[1](v))+.05)) for i in range(na)] for v in w]
    P.loft([[(x, y, z) for x, z, y in q] for q in anillos], 'caucho', caps=False)
# ================= TEXTURA =================
def r_renfe(col): return lambda im, D_, e: at.renfe(im, 3, 3, im.width-6, im.height-6, col)
txt = lambda t, k=.62, col='#33373b', **o: (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular', **o))
def r_md(im, D_, e): at.renfe(im, 3, 3, im.width*.52, im.width*.52/at.LOGO_AN, '#dfe2e4'); texto(im, im.width*.30, im.height*.93, 'Media Distancia', im.height*.20, '#dfe2e4', b='Sans-Regular')
ROT = {'renfe2': (.46, .18, 'blanco', 480, r_renfe(MO)), 'md': (.92, .42, 'azul', 420, r_md), 'm_M': (1.10, .09, 'blanco', 420, txt('95 71 9 594 011-5')), 'm_G': (1.10, .09, 'blanco', 420, txt('95 71 9 594 101-4')), 'uno': (.12, .14, 'blanco', 420, txt('1', .7)), 'gato': (.10, .10, 'faldon', 420, lambda im, D_, e: poli(im, [(4, 30), (38, 30), (21, 8)], '#d8d8d4'))}
A = at.Atlas('T_594', SAL, [(1.195, 1.265, 'naranja'), (1.02, 1.12, 'franja'), (0, .87, 'faldon')], ROT, z=(.40, 3.50), limpio=(1.45, 'blanco'), lineas=[(z, 2, -.35) for z in np.arange(1.40, 3.42, .105)]+[(.87, 3, -1.)], techo='techo', lados={'goma': [(1.00, 1.115, 'franja'), (0, .87, 'faldon')]}, zonas={'morro': (1250, 1350, lambda A, w, h: FM.pinta(A, w, h)), 'goma': (1000, 1100, lambda A, w, h: FG.pinta(A, w, h))},
    pal={'franja': (MO, .30, 0), 'naranja': (NA, .30, 0), 'blanco': ('#e4e2da', .32, 0), 'faldon': ('#4d5051', .65, 0), 'techo': ('#8b9094', .6, 0), 'azul': ('#161b21', .12, 0), 'caucho': ('#1b1b1c', .60, 0), 'panel': ('#111214', .35, 0), 'asiento': ('#2c6167', .88, 0), 'mampara': ('#d98a35', .5, 0), 'col_int': ('#e3e0d2', .6, 0), 'techo_i': ('#4b4468', .7, 0)}, mugre=1.25, mugre_techo=1.5)
u.preparar(A); V, lamina, sin, cos, pi, rr, marco = u.V, u.lamina, u.sin, u.cos, u.pi, u.rr, u.marco
# ================= PIEZAS PROPIAS =================
def extra(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; g = c.t == 'G'; M = c.morro; nr = 4 if d1 else 2; sw = 'cofre'
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); R = lambda k, d, z: u.r440.rotulo(P, k, S(d, z, .0016 if d2 else .008), (0, s, 0), (0, 0, 1), X); R('renfe2', 2.86, 2.62); R('md', 18.98, 2.44); R('m_'+c.t, 10.2, .945)
        # ---- puerta de la cabina, con pasamanos
        if d2:
            marco(P, rr((1.50, 1.24), (2.36, 3.12), .16, nr+2), S, -.005, .007, -.002, .0022, 'negro'); q = rr((1.74, 2.05), (2.12, 2.84), .04, nr); lamina(P, [S(d, z, .003) for d, z in q], 'vidrio', X); marco(P, q, S, -.004, .016, -.002, .006, 'goma'); marco(P, rr((1.40, 1.18), (2.46, 3.20), .22, nr+2), S, -.004, .004, -.002, .0016, 'gris') if d1 else None
            for d in (1.42, 2.44): P.tube([S(d, 1.24, 0), S(d, 1.24, .05), S(d, 2.42, .05), S(d, 2.42, 0)], .014, 7 if d1 else 5, 'visor', bend=.03)
            P.box(S(2.10, 1.86, 0), S(2.18, 1.92, .02), 'inox', 0); P.box(S(14.0, 3.02, -.01), S(14.5, 3.14, .004), 'azul', 0); P.box((s*.95, Y(1.62), .50), (s*1.32, Y(2.28), .53), 'hierro', 0); P.box((s*.95, Y(1.62), .82), (s*1.28, Y(2.28), .85), 'hierro', 0)
            for d in (17.6,): R('uno', 18.55, 1.72)
            for d in (5.2, 16.2): u.r440.rotulo(P, 'gato', S(d, .78, .004), (0, s, 0), (s*.13, 0, 1), X)
        if g and d2: [marco(P, rr((a, 2.03), (b, 2.80), .20, nr+1), S, -.004, .058, .0018, .0034, 'naranja') for a, b in ((3.28, 16.70), (18.50, 23.30))]
        # ---- faldon: paneles con rejilla de los dos motores y hueco del deposito
        for a, b, k in ((5.45, 8.15, 1), (8.35, 9.75, 1), (9.95, 12.55, 0), (12.75, 13.75, 1), (13.95, 16.45, 1)):
            q = rr((a, .455), (b, .835), .03, nr)
            if k:
                lamina(P, [S(d, z, .003 if d2 else .008) for d, z in q], 'negro', X)
                if d2: marco(P, q, S, -.004, .03, -.004, .012, 'faldon'); n = int((b-a)/(.07 if d1 else .2)); [lamina(P, [S(a+(b-a)*(i+.15)/n, .47, .005), S(a+(b-a)*(i+.6)/n, .47, .005), S(a+(b-a)*(i+.6)/n, .82, .011), S(a+(b-a)*(i+.15)/n, .82, .011)], 'visor', X) for i in range(n)]
            else: lamina(P, [S(d, z, .003 if d2 else .008) for d, z in q], 'negro', X); P.cyl(S(a+.25, .64, -.12), S(b-.25, .64, -.12), .165, 16, 'chapa', bev=.03 if d1 else 0)

    # ---- techo: rejillas de la cabina, climatizacion, ventiladores y escapes
    for a, b, w, z in ((.95, 3.0, .85, 3.93), (6.2, 9.8, .80, 3.96), (11.9, 15.9, .70, 3.95), (17.4, 20.2, .80, 3.94)):
        P.box((-w, Y(a), 3.70), (w, Y(b), z), sw, .03 if d1 else 0)
        for i in range(int((b-a-.2)/.16) if d1 else 0): P.box((-w+.08, Y(a+.12+.16*i), z-.004), (w-.08, Y(a+.20+.16*i), z+.008), 'negro', 0)
    for d in (12.75, 14.35): P.lathe((0, Y(d), 3.92), (0, 0, 1), [(.40, 0), (.40, .20), (.37, .22), (.35, .16), (0, .15)] if d2 else [(.40, 0), (.40, .22), (0, .22)], 24, 'hierro'); [P.viga((-.36*cos(k), Y(d)-.36*sin(k), 4.13), (.36*cos(k), Y(d)+.36*sin(k), 4.13), .02, .012, (0, 0, 1), 'negro', 0) for k in (np.arange(4)*pi/4 if d1 else ())]
    P.cyl((.42, Y(15.4), 3.85), (.42, Y(15.4), 4.10), .07, 10, 'oxido')
    for d in ((1.6, 2.2) if d2 else ()): P.cyl((0, Y(d), 3.92), (0, Y(d), 4.12), .035, 8, 'blanco', r2=.02)
    # ---- frente: enganche en su hueco, faros, limpiaparabrisas y quitapiedras
    f = lambda x, z, k=0.: (lambda q: V((x, Y(q[1]+c.morro0)-k, z)))(M(*M.param([('f', abs(x), z)]).T)[0]); W = .80 if not g else .55; z1 = .95 if not g else .92
    if not d2: P.box((-W, Y(.45), .44), (W, Y(.5), z1), 'negro', 0); return
    P.box((-W-.05, Y(1.3), .40), (W+.05, Y(1.35), z1+.05), 'negro', 0); [lamina(P, [f(s*W, z, -.01) for z in (.44, .52, .62, .74, .85, z1)]+[V((s*W, Y(1.3), z1)), V((s*W, Y(1.3), .44))], 'negro', (-s, 0, 0)) for s in (1, -1)]; lamina(P, [f(-W, z1, -.01), f(0, z1, -.01), f(W, z1, -.01), V((W, Y(1.3), z1)), V((-W, Y(1.3), z1))], 'negro', (0, 0, -1))
    u.enganche(P, Y, .115, .72)
    u.quitapiedras(P, Y, [(0, .33), (1.02, .35), (1.24, .62), (1.24, 1.2)], [(.40, .01), (.385, 0), (.19, .02), (.17, .05)], 'faldon', 1.4)
    if g: anillo_goma(o); [P.box((s*.47, Y(.16), .42), (s*1.33, Y(.24), .84), 'faldon', .015 if d1 else 0) for s in (1, -1)]
    for s in (1, -1):
        if g:
            for z, k in ((1.72, '$faro'), (1.96, 'optroja')): u.optica(P, f(s*.565, z)+V((0, -.022, 0)), (0, -1, 0), .058, k); P.lathe(f(s*.565, z), (0, -1, 0), [(.082, -.01), (.082, .006), (.07, .010), (.066, 0)], 18, 'visor', False) if d1 else None
        else:
            q = f(s*.85, 1.61); P.box(q+V((-.21, .10, -.17)), q+V((.21, .13, .17)), 'inox', 0); u.optica(P, q+V((s*-.045, .035, 0)), (0, -1, 0), .112, '$faro'); u.optica(P, q+V((s*.130, .035, -.02)), (0, -1, 0), .042, 'optroja')
    if not g:
        for x in (-.112, .112): u.optica(P, f(x, 3.545)+V((0, .035, -.01)), (0, -1, .1), .088)
        P.box((-.32, Y(.45), 3.42), (.32, Y(.50), 3.67), 'visor', 0)
    else: u.optica(P, f(.01, 3.20)+V((0, -.02, 0)), (0, -1, 0), .062); P.box((-.60, Y(.70), 3.10), (.60, Y(.74), 3.31), 'panel', 0)
    if g:                                                               # limpiaparabrisas colgado de arriba
        q = lambda x, z, k: f(x, z, k); P.cyl(q(.36, 3.22, -.01), q(.36, 3.22, .05), .03, 10, 'negro'); P.tube([q(.36, 3.22, .05), q(.40, 3.02, .055), q(.41, 2.88, .04)], .010, 6, 'negro'); P.tube([q(.42, 3.24, .045), q(.43, 3.02, .05), q(.41, 2.88, .04)], .007, 5, 'negro'); P.tube([q(.41, 3.12, .018), q(.415, 2.45, .018)], .010, 5, 'goma'); return
    a = (.06, 2.06); q = lambda x, z, k: f(x, z, k); P.cyl(q(*a, -.01), q(*a, .05), .035, 10, 'negro'); P.tube([q(*a, .05), q(a[0]-.12, a[1]+.45, .06), q(a[0]-.18, a[1]+.62, .04)], .012, 6, 'negro'); P.tube([q(a[0]-.03, a[1]+.02, .045), q(a[0]-.15, a[1]+.45, .055), q(a[0]-.20, a[1]+.62, .035)], .008, 5, 'negro'); P.tube([q(a[0]-.13, a[1]+.20, .02), q(a[0]-.22, a[1]+1.02, .02)], .010, 5, 'goma')
# ================= COCHES =================
VZ = (2.05, 2.785); _v = [(3.38+1.895*i, 3.38+1.895*i+1.60, *VZ) for i in range(7)]+[(19.65, 20.85, *VZ), (21.35, 22.55, *VZ)]; w = (.13, 1.92, 2.74); PU = [(17.175, .425, .42, 2.90, -1, w), (18.025, .425, .42, 2.90, 1, w)]; W2, H2 = (-.99, -.52, .52, .99), .22
def coche(t, M, D0, **k):
    d = dict(E1=E1, E2=LC-E1, piv=(-PIV/2, PIV/2), sec=sec, morro0=.06, za=1.30, zb=2.95, zt=3.44, ini=D0+.06, fin=LC-.26, motor=True, cabina=True, radio=.44, emp=2.65, gap=1.78, zgap=.87, zs=1.28, zc=3.42, ze=.72, int0=2.95, ven=(_v, _v), pu=PU, r_ven=.10, r_pu=.12, onda=3, corre=.86, r_banda=.20, banda=[(3.28, 16.70, 2.03, 2.80), (18.50, 23.30, 2.03, 2.80)], cortes=[5.13, 10.81, 16.62, 18.9], morro=M, vidrios=dict(luna='hueco', faro='hueco', gancho='nada', luz='hueco'), mando=1.05, zcab=1.55, bogie=lambda P: u.bogie(P, 2.65, .44, True), col_int='col_int', extra=extra,
      filas=[(3.25, 16.3, 14, W2, 'asiento', 0, H2), (19.7, 21.6, 2, W2, 'asiento', 0, H2)], mamparas=[(16.5, .45, 'mampara'), (18.75, .45, 'mampara'), (22.0, .45, 'mampara')]); d.update(k); return u.Coche(t, **d)
COCHES = [coche('M', FM, .78), coche('G', FG, .62, morro_zona='goma', lado='#lado_goma', forro=False, vidrios=dict(luna='hueco', gancho='nada'), mando=1.05)]
INFO = {'M': ('Coche motor con el frente reformado', 48.5, 63), 'G': ('Coche motor con el frente de goma de origen', 48.5, 63)}
DATOS = dict(id='renfe_594', nombre='Serie 594, TRD', tipo='unidad_diesel', servicio=['media_distancia', 'regional'], potencia_kw=1200, esfuerzo_arranque_kn=96, velocidad_max_kmh=160, ancho_variable=False, unidades_acoplables_max=5, notas='Publicado: 47,348 m, 97 t, 1 200 kW, 160 km/h y 126 plazas por unidad de dos coches. El esfuerzo de arranque es supuesto. Hay dos composiciones: reformada, con dos M, y de origen, con dos G. El segundo coche va girado 180°.')
R9 = (1500, 900); MM, GG = [('M', 0), ('M', 1)], [('G', 0), ('G', 1)]
VISTAS = {'tres_cuartos': ((-9.4, -8.6, 2.5), (-.2, 4.6, 1.9), 36, R9, MM, 0), 'goma': ((-9.4, -8.6, 2.5), (-.2, 4.6, 1.9), 36, R9, GG, 0), 'frente': ((-1.6, -7.2, 2.3), (0, 0, 2.0), 40, (1100, 1000), MM[:1], 0), 'frente_goma': ((-1.6, -7.2, 2.3), (0, 0, 2.0), 40, (1100, 1000), GG[:1], 0), 'o_lateral': ((-60, 11.8, 2.1), (0, 11.8, 2.1), 24.8, (1900, 420), MM[:1], 0), 'o_tren': ((-90, LC, 2.1), (0, LC, 2.1), 49, (1900, 260), MM, 0),
 'puertas': ((-5.6, 13.6, 2.2), (-1.0, 17.8, 1.6), 32, R9, MM[:1], 1), 'interior': ((-3.6, 7.2, 2.7), (-.2, 9.6, 2.0), 34, R9, MM[:1], 0), 'bogie': ((-5.0, .9, 1.1), (-1.0, 3.2, .7), 36, R9, MM[:1], 0), 'techo': ((-7, 4, 8.5), (0, 13.5, 3.4), 34, R9, MM, 0), 'enganche': ((-1.5, -2.2, 1.3), (0, .3, .85), 38, R9, MM[:1], 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_594', dict(DATOS), INFO, [('Reformada', MM), ('De origen', GG)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_594', 2.937, 3.888)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
