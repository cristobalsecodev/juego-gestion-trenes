"""AVE serie 103 (Siemens Velaro E): coche extremo E e intermedios R, S, C y T. Datos, textura y piezas propias; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_103', carpeta='modelos/unidades/renfe_103', sal=SAL)
LE, LI, PIV, D = 25.675, 24.775, 17.375, 7.50; EI = LI/2; EE = LE-EI     # publicadas; del centro a la junta y a la punta; largo del morro
MO, GR = '#6d1b4c', '#8d9196'
SEC_ = [(1.10, .30), (1.30, .42), (1.42, .66), (1.468, .98), (1.475, 1.10), (1.368, 3.20), (1.28, 3.41), (1.14, 3.575), (.90, 3.72), (.50, 3.845), (0, 3.89)]
def sec(lv): return SEC_ if lv < 2 else [SEC_[i] for i in (0, 2, 3, 4, 5, 7, 8, 10)]
# ================= MORRO =================
# medido en cinco fotos a la vez (se resolvio donde estaba cada camara): error medio de 3 cm. d: distancia a la punta
z_ = lambda *p: [('z', d, z) for d, z in p]; x_ = lambda *p: [('x', d, x) for d, x in p]; f_ = lambda *p: u.PchipInterpolator(*zip(*p)); fr = lambda *p: (lambda f: lambda d: f(np.sqrt(d)))(u.PchipInterpolator([math.sqrt(d) for d, _ in p], [v for _, v in p]))
ANCHO = fr((0, 0), (.02, .183), (.06, .311), (.15, .53), (.3, .647), (.6, .835), (1., .95), (1.6, 1.149), (2.3, 1.304), (3.2, 1.441), (4.4, 1.462), (D, 1.475))
ALTO = fr((0, .83), (.02, .876), (.06, .979), (.15, 1.118), (.3, 1.265), (.6, 1.491), (.9, 1.825), (1.2, 2.114), (1.6, 2.362), (2.2, 2.741), (3., 3.105), (4., 3.484), (5.2, 3.733), (D, 3.89))
BAJO = fr((0, .83), (.02, .793), (.06, .686), (.15, .546), (.3, .487), (.6, .43), (1., .40), (1.8, .37), (3., .33), (D, .30)); CINTA = fr((0, .83), (.3, .86), (.8, .92), (1.6, 1.), (2.6, 1.06), (4., 1.09), (D, 1.10))
CUR, REC = fr((0, 3.34), (.5, 2.443), (1.2, 2.066), (2., 1.947), (3.5, 2.399), (D, 2.572)), fr((0, 2.645), (.5, 2.256), (1.2, 2.567), (2., 2.794), (3.5, 3.166), (D, 1.953)); FUNDE = fr((0, 0), (1.2, 0), (2.5, 0), (4., .294), (5.5, 1.), (D, 1.))          # curvatura de la seccion por arriba (1-t^REC)^(1/CUR) y cuanto tiene ya de la del coche
def lineas():
    """de cada punto de la seccion del coche, y de alguno mas, la linea que lo lleva a la punta"""
    L = []; zc = 1.10; zt, zb = SEC_[-1][1], SEC_[0][1]; xs = lambda z: float(np.interp(z, [q[1] for q in SEC_], [q[0] for q in SEC_]))
    for X, Z in [(0., zb)]+SEC_[:5]+[(xs(z), z) for z in (1.62, 2.15, 2.72)]+SEC_[5:]:
        l = [(0, 0, .83)]
        for d in (.005, .02, .045, .08, .13, .2, .3, .42, .55, .7, .9, 1.1, 1.35, 1.6, 1.9, 2.3, 2.8, 3.4, 4.1, 4.9, 5.7, 6.6, D):
            w, T, B, c, g = (float(f(d)) for f in (ANCHO, ALTO, BAJO, CINTA, FUNDE)); t = (Z-zc)/(zt-zc) if Z >= zc else (Z-zc)/(zc-zb); t = t if t > -1 or not X else -1+.015*(1-g); e = (1-t**float(REC(d)))**(1/float(CUR(d))) if t >= 0 else (1-min(1, -t)**2.2)**(1/2.4)
            l.append((d, w*(e*(1-g)+X/1.475*g), c+t*(T-c) if t >= 0 else c+t*(c-B)))
        L.append(l)
    return L
FORMA_ = u.Morro(D, lineas()); de_frente = lambda *p, paso=0: u.frontal(FORMA_, p, paso)
VISOR = [(2.255, 0), (2.29, .27), (2.35, .50), (2.41, .68), (2.46, .84)]          # donde acaba el cristal claro de la luna y empieza la visera oscura
_l = u.curva(x_((1.18, 0), (1.32, .22), (1.45, .37), (1.59, .52), (1.75, .65), (1.96, .74), (2.17, .815), (2.33, .86), (2.49, .90), (2.72, .935), (2.95, .945), (3.14, .925), (3.31, .87), (3.48, .75), (3.62, .55), (3.72, .30), (3.77, 0)), 3); _k = min(range(len(_l)), key=lambda i: abs(_l[i][1]-2.49)+9*(_l[i][2] < .8)); LUNA, VISERA = _l[:_k+1]+x_(*VISOR[::-1]), x_(*VISOR)+_l[_k:]
SALON = u.redonda(z_((1.984, 1.968), (2.19, 2.064), (2.43, 2.166), (2.756, 2.279), (3.12, 2.387), (3.565, 2.482), (4.135, 2.58), (5.04, 2.697), (6.06, 2.771), (7.29, 2.812), (7.29, 1.982), (5.13, 1.915), (4.35, 1.878), (3.66, 1.83), (3.07, 1.765), (2.62, 1.71), (2.255, 1.636)), [.02]+[0]*8+[.05, .05]+[0]*5+[.03], 4)
FARO = [(.684, 1.658), (.552, 1.256), (.385, 1.260), (.478, 1.633)]; REJA = [(.462, 1.630), (.372, 1.260), (.235, 1.263), (.390, 1.622)]          # visto de frente (x, z): el cristal de los focos y, por dentro, las lamas
PALA = [(0, .60), (.45, .68), (.72, .82), (.95, 1.02), (1.06, 1.40), (1.10, 1.9)]          # borde de la pala del bajo (x, d)
ARCO = [(2.38, .36), (2.42, .47), (2.50, .575), (2.60, .65), (2.72, .697), (3.74, .724), (5.3, .755), (6.5, .780), (6.90, .79), (6.80, .60), (6.68, .42)]          # hueco del bogie, bajo la tapa blanca
caja_ = lambda a, b, z0, z1, e=0.: z_((a, z0), (b, z0+e), (b, z1+e), (a, z1)); MARCA = NS(x=.26, d=(.40, .64), alto=lambda X: X[1])          # «renfe» y «AVE», entre los faros
REG = dict(luna=LUNA, visera=VISERA, salon=SALON, faro=de_frente(*FARO, paso=.12), reja=de_frente(*REJA, paso=.12), marca=x_((.40, 0), (.40, .205), (.64, .27), (.64, 0)), bogie=[('v', 2.36, 0)]+z_(*ARCO)+[('v', 6.62, 0)], uic=caja_(3.88, 5.02, 1.018, 1.112), num=caja_(2.03, 2.23, 1.525, 1.675))
CAPO = f_((0, .862), (.12, .865), (.25, .878), (.35, .91), (.45, .97), (.55, 1.07), (.64, 1.21), (.72, 1.40), (.79, 1.62), (.855, 1.86), (.90, 2.08), (.927, 2.237), (.96, 2.6), (1.5, 9.)); AZUL2 = (lambda q: u.UnivariateSpline(q[:, 0], q[:, 1], s=3e-4))(FORMA_.param(x_((2.237, .927), (2.43, .94), (2.6, .96), (2.95, 1.0), (3.5, 1.05))+z_((4.16, 3.13), (4.9, 3.30), (5.7, 3.42), (6.6, 3.51), (D, 3.575))))          # medio ancho de la capota azulada
M1, M0 = f_((0, .871), (.10, .90), (.34, .97), (.61, 1.02), (.89, 1.07), (1.28, 1.13), (1.66, 1.20), (2.05, 1.27), (2.55, 1.34), (3.13, 1.39), (3.85, 1.42), (4.6, 1.445), (5.5, 1.47), (6.5, 1.483), (D, 1.486)), f_((0, .781), (.10, .825), (.26, .872), (.78, .93), (1.16, .965), (1.53, 1.01), (1.95, 1.05), (2.41, 1.10), (3.01, 1.145), (3.69, 1.17), (4.42, 1.195), (5.5, 1.225), (6.5, 1.243), (D, 1.25))          # franja morada
ENTRE = f_((0, .058), (1.5, .07), (D, .084))          # de la franja a la raya gris
def pintura(X, D_, Z, A):
    k = 460; aa = lambda v: np.clip(v*k+.5, 0, 1); C = A.C; c = np.broadcast_to(C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .26, np.float32); W = np.linspace(0, 1, len(X))[:, None]; dentro = lambda P, p, q: aa(u.dentro_a(np.c_[p.ravel(), q.ravel()], P).reshape(X.shape))
    q = np.where(D_ < 2.35, aa(D_-CAPO(np.clip(X, 0, 1.5))), aa((W-AZUL2(np.sqrt(np.maximum(D_, 2.2)/D)))*FORMA_.LV))*(Z > 1.7); t = np.clip((D_-4.4)/1.6, 0, 1); c = mix(c, C['plata'], q*(1-t)); c = mix(c, C['techo'], q*t)
    m1 = M1(D_); g0 = m1+ENTRE(D_); c = mix(c, C['franja'], np.minimum(aa(Z-M0(D_)), aa(m1-Z))); c = mix(c, C['gris'], np.minimum(aa(Z-g0), aa(g0+.03+.016*np.clip(D_/3, 0, 1)-Z))); q = aa(.79-Z)*aa(D_-6.7); c = mix(c, C['faldon'], q); r = r+.25*q
    q = aa(.022-np.abs(D_-.868))*aa(.118-X)*(Z > 1.6); q = np.maximum(q, dentro([p[1:] for p in _l], D_, X)*(Z > 1.9)*(X < 1.0)); c = mix(c, C['visor'], q)          # canto negro del panel de la luz y de la luna
    q = (D_ < 1.3) & (X > .15) & (X < .8) & (Z > 1.15); m = np.zeros(X.shape, np.float32); m[q] = aa(u.dentro_a(np.c_[X[q], Z[q]], u.r269.offpoly([(.684, 1.658), (.552, 1.256), (.235, 1.263), (.390, 1.622)], .010))); c = mix(c, C['negro'], m)
    for d, z in ((1.09, 1.76), (2.55, .815), (1.31, .79), (1.86, .80), (3.05, .82), (3.4, .82), (4.6, .85), (5.1, .87), (6.2, .88)): c = mix(c, C['negro'], aa(.012-np.hypot(D_-d, Z-z))*(X > .6))          # cierres de las tapas
    for a, b, z in ((1.44, 1.62, .872), (1.90, 2.07, .888)): c = mix(c, C['negro'], np.minimum(aa(.045-np.abs(D_-(a+b)/2)), aa(.011-np.abs(Z-z+.012))))
    return mix(c, C['franja2'], np.minimum(aa(.045-np.abs(D_-6.89)), aa(.020-np.abs(Z-1.835)))), r
_t = [(0, 1.240), (.20, 1.243), (.35, 1.243), (.55, 1.225), (.71, 1.18), (.80, 1.12), (.85, 1.05), (.88, .97), (.885, .88), (.86, .765), (.78, .65), (.70, .59), (.61, .54), (.50, .51), (.38, .49), (.19, .478), (0, .475)]          # tapa del enganche, vista de frente
M = u.Morro(D, lineas(), REG, pintura, [(de_frente(*_t), False, 5), ([('v', d, 1.) for d in (.272, .1, .03, .001)], False, 5), ([('v', d, 0.) for d in (.001, .03, .1, .2, .33)], False, 5), (z_((1.206, 1.885), (1.213, 1.75), (1.217, 1.51), (1.205, 1.205), (1.21, .99), (1.21, .91), (1.19, .75), (1.13, .60), (1.0, .47)), False, 4, True),
    (z_((1.21, .91), (2.54, .935), (3.5, .945), (5.5, .975), (D, 1.0)), False, 4), (z_((2.54, .935), (2.54, .67)), False, 4), (z_((3.52, .73), (3.52, .945)), False, 3), (z_((5.70, .765), (5.70, .978)), False, 3), (caja_(1.44, 1.62, .725, .875, .008), True, 3), (caja_(1.90, 2.07, .735, .888, .008), True, 3), (x_((.868, .118), (1.157, .142)), False, 3), (x_((6.85, 0), (6.85, .5), (6.85, .9), (6.85, 1.12)), False, 4)])
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
def r_ave(im, D_, e):
    """rotulo AVE: letras grises y el pajaro, azul y amarillo, posado en la V"""
    w, h = im.size; p = lambda L, col: poli(im, [((x-575)/343*(w-2)+1, (y-630)/160*(h-2)+1) for x, y in L], col); az, fo = '#5c6a78', im.getpixel((1, 1))
    p([(575, 775), (628, 697), (655, 697), (703, 775), (670, 775), (661, 760), (612, 760), (602, 775)], az); poli(im, [((x-575)/343*(w-2)+1, (y-630)/160*(h-2)+1) for x, y in ((624, 744), (653, 744), (641, 722))], fo)
    p([(691, 700), (717, 700), (753, 751), (783, 700), (815, 700), (757, 790)], az); p([(832, 697), (918, 697), (918, 714), (861, 714), (861, 727), (911, 727), (911, 743), (861, 743), (861, 758), (918, 758), (918, 775), (832, 775)], az)
    p([(703, 698), (714, 698), (727, 714), (737, 731), (747, 718), (750, 726), (736, 744), (722, 729)], '#dda32e'); p([(667, 655), (700, 667), (722, 688), (735, 706), (752, 676), (780, 648), (810, 632), (797, 655), (770, 686), (750, 713), (739, 729), (725, 711), (703, 690)], '#2b5696')
def r_marca(im, D_, e):
    """los dos letreros del capo, visto de frente: «renfe» de x = -0,23 a 0,08 y «AVE», debajo, de 0,03 a 0,19"""
    w, h = im.size; a, b = MARCA.d; x = lambda v: (v/MARCA.x+1)/2*w; y = lambda v: (b-v)/(b-a)*h; at.renfe(im, x(-.232), y(.605), x(.076)-x(-.232), y(.505)-y(.605), MO); q = at.Image.new('RGB', (int(x(.190)-x(.030)), int(y(.430)-y(.492))), im.getpixel((2, 2))); r_ave(q, at.ImageDraw.Draw(q), e); im.paste(q, (int(x(.030)), int(y(.492))))
txt = lambda t, k=.62, col='#33373b': (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular'))
MAT_ = {'E': '96 71 9-103 017-7', 'R': '93 71 0-103 217-3', 'S': '93 71 0-103 317-1', 'C': '93 71 0-103 417-9', 'T': '93 71 0-103 517-6'}
ROT = {'marca': (2*MARCA.x, MARCA.d[1]-MARCA.d[0], 'blanco', 900, r_marca), 'renfe': (1.10, .43, 'blanco', 380, r_renfe), 'ave': (.62, .29, 'blanco', 420, r_ave), 'num': (.20, .15, 'blanco', 480, lambda im, D_, e: texto(im, im.width*.18, im.height*.80, '17', im.height*.62, '#33373b', b='Sans-Regular')), **{'m_'+k: (1.15, .10, 'blanco', 420, txt(v)) for k, v in MAT_.items()}}
A = at.Atlas('T_103', SAL, [(1.25, 1.486, 'franja'), (1.57, 1.616, 'gris'), (0, .79, 'faldon')], ROT, z=(.28, 3.60), limpio=(1.64, 'blanco'), lineas=[(1.0, 4, -1.), (.79, 2, -.8)], techo='techo', zonas={'morro': (2900, 1750, lambda A, w, h: M.pinta(A, w, h))},
    pal={'franja': (MO, .28, 0), 'franja2': ('#b3202c', .4, 0), 'gris': (GR, .32, 0), 'plata': ('#7f98a9', .24, .35), 'blanco': ('#e8e8e5', .26, 0), 'faldon': ('#54575a', .6, 0), 'techo': ('#8b9aa7', .42, .12), 'azul': ('#15191e', .12, 0), 'cubeta': ('#c4c9c9', .35, 0), 'asiento': ('#2f4a78', .85, 0), 'asiento1': ('#4b3a35', .7, 0), 'asiento2': ('#5a2f49', .8, 0)})
u.preparar(A); V, lamina, sin, cos, pi, r269 = u.V, u.lamina, u.sin, u.cos, u.pi, u.r269
# ================= PIEZAS PROPIAS =================
def juntas(c): return np.arange(c.tapa[0]+.6, c.tapa[1], 1.35)          # donde se unen las tapas del faldon
def pintado(c):
    """rotulos, juntas, rejillas y marcos de las puertas del coche c, enrasados en la chapa. Lo devuelve ya puesto"""
    L = c.L; q = lambda a, b, z0, z1: [(a, z0), (b, z0), (b, z1), (a, z1)]; c.rotulos = [r for a in c.logo for s in (1, -1) for r in (('renfe', a-s*.36, 2.55, s), ('ave', a+s*.36, 2.18, s))]+([] if c.morro else [('m_'+c.t, 9.4, 1.115, 0)])
    c.placas = [(0, q(a, b, .80, .985), 'faldon') for a, b in ((c.tapa[1], c.fin),)+(() if c.morro else ((c.ini, c.tapa[0]),))]+[(0, q(d-.003, d+.003, .79, .99), 'negro', 1) for d in juntas(c)]+[(0, q(a, b, .44, .765), 'negro') for a, b in c.rejas]+[(0, q(d-.045, d+.045, 1.81, 1.85), 'franja2', 0) for d in c.avisos]
    c.placas += [(0, q(a, b, *z), 'negro', 1) for p in c.pu for a, b, *z in ((p[0]-p[1]-.004, p[0]-p[1]+.004, p[3], 3.50), (p[0]+p[1]-.004, p[0]+p[1]+.004, p[3], 3.50), (p[0]-p[1], p[0]+p[1], 3.494, 3.502))]; c.enrasado = True; return c          # la hoja se ve hasta el canalon, aunque la que se mueve sea mas baja
def comunes(o):
    """cierres del faldon, canalon, carenados del techo y equipos de debajo"""
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; L = c.L
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        for d in juntas(c) if d1 else (): P.lathe(S(d+.35, .90, 0), X, [(.016, 0), (.016, .004), (0, .004)], 8, 'negro')
        if d2: P.viga(V((s*1.142, Y(D+.11 if c.morro else c.ini+.01), 3.588)), V((s*1.142, Y(c.fin-.01), 3.588)), .035, .022, V((s*.7, 0, .7)), 'techo', 0)
    for d in c.carenas:                                                 # climatizacion: caja baja carenada, con rejilla
        q = [(-1.0, d-2.4), (-.8, d-3.1), (.8, d-3.1), (1.0, d-2.4), (1.0, d+2.4), (.8, d+3.1), (-.8, d+3.1), (-1.0, d+2.4)]; P.loft([[(x*g, Y(d+(y-d)*g), z) for x, y in q] for z, g in ((3.50, 1.0), (3.80, .97), (3.965, .84), (3.985, .74))], 'techo')
        if d1: [P.box((-.62, Y(d-1.7+.17*k), 3.98), (.62, Y(d-1.7+.17*k+.09), 3.995), 'negro', 0) for k in range(8)]; [P.box((-.62, Y(d+.45+.17*k), 3.98), (.62, Y(d+.45+.17*k+.09), 3.995), 'negro', 0) for k in range(8)]
    if d2: P.box((-1.0, Y(c.fin-.02), .45), (1.0, Y(L-.02), 1.0), 'negro', 0)
def extraE(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; E = V((0, -c.E1, 0)); pt = lambda d, x, k=0.: (lambda w: V((M(*w)[0]+M.normal(*w)[0]*k)*[1 if x >= 0 else -1, 1, 1])+E)(M.param(x_((d, abs(x)))).T)
    u.pon_marca(o, M, 'marca', 2*MARCA.x, MARCA.d[1]-MARCA.d[0], sum(MARCA.d)/2, alto=MARCA.alto); u.pon_letrero(o, M, 'm_E', 4.45, 1.065, 'uic'); u.pon_letrero(o, M, 'num', 2.13, 1.60, 'num')
    lz = lambda d, z, s, k=0.: (lambda w: V((M(*w)[0]+M.normal(*w)[0]*k)*[s, 1, 1])+E)(M.param(z_((d, z))).T)          # punto del costado, sacado k
    bf = lambda x, z, k: (lambda w: V((M(*w)[0]+M.normal(*w)[0]*k)*[1 if x >= 0 else -1, 1, 1])+E)(M.param(u.frontal(FORMA_, [(abs(x), z)], 0)).T)          # punto visto de frente
    a = np.array(ARCO); q = [(2.40, .79)]+[(float(d), .79) for d in np.linspace(3.2, 6.88, 6)]; lados = [[lz(d, z, s) for d, z in q] for s in (1, -1)]; lamina(P, [p+V((-.015, 0, 0)) for p in lados[0]]+[p+V((.015, 0, 0)) for p in lados[1][::-1]], 'negro', (0, 0, -1))          # techo y paredes del hueco del primer bogie
    for d, o_ in ((2.40, 1), (6.86, -1)): zz = np.linspace(BAJO(d)+.02, .79, 5); lamina(P, [lz(d, z, 1)+V((-.02, 0, 0)) for z in zz]+[lz(d, z, -1)+V((.02, 0, 0)) for z in zz[::-1]], 'negro', (0, o_, 0))
    if not d2: return
    for s in (1, -1):
        b = [lz(d, z, s, -.003) for d, z in ARCO]
        for p, q in zip(b, b[1:]): m = V((-s*.10, 0, 0)); lamina(P, [p, q, q+m, p+m], 'negro', V((0, 0, -1)) if abs(q.z-p.z) < abs(q.y-p.y) else V((0, 1 if p.y < Y(4) else -1, 0)))
    W = [(2.32, .72), (2.60, .84), (2.95, .86), (3.25, .80), (3.55, .56), (3.74, .20)]; X = np.linspace(-1, 1, 7)          # cielo oscuro de la cabina: la visera se ve casi negra desde fuera
    for (d, a), (e, b) in zip(W, W[1:]): [lamina(P, [pt(d, a*x, -.16), pt(d, a*y, -.16), pt(e, b*y, -.16), pt(e, b*x, -.16)], 'negro', (0, -.5, 1)) for x, y in zip(X, X[1:])]
    n = V((0, -.62, .78)); u.optica(P, pt(.985, 0)+n*.006, n, .078, 'mampara')          # luz alta, en su panel
    q = lambda x, d, h: pt(d, x)+V((0, -.6, .8))*h; P.cyl(q(0, 1.235, -.02), q(0, 1.235, .055), .042, 10, 'negro'); P.cyl(q(.075, 1.25, -.02), q(.075, 1.25, .045), .028, 8, 'negro')          # limpiaparabrisas, recogido en el centro
    for x in (0, .05): P.tube([q(x*1.5, 1.24, .045), q(x+.03, 1.50, .075), q(x+.02, 1.78, .06)], .010, 6, 'negro')
    P.tube([q(-.055, 1.45, .022), q(.02, 1.75, .040), q(.03, 2.05, .034), q(-.02, 2.36, .02)], .011, 5, 'goma')
    u.quitapiedras(P, Y, PALA, [(.50, .11), (.42, .10), (.36, .075), (.325, .025), (.30, .003), (.24, 0), (.215, .02), (.21, .08)], 'blanco', 2.38)
    b = np.array(u.suaviza([(-x, d) for x, d in PALA[:0:-1]]+PALA, 121)); e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(b, axis=0), axis=1))]          # tornillos del labio de la pala
    for k in np.linspace(.25, e[-1]-.25, 12) if d1 else (): i = int(np.searchsorted(e, k)); t = b[i]-b[i-1]; n = V((t[1], -t[0], 0)).normalized(); P.lathe(V((b[i][0], Y(b[i][1]), .27))-n*.004, n, [(.013, 0), (.013, .006), (0, .007)], 8, 'negro')
    lamina(P, [bf(x, z, .008) for x, z in ((.002, .735), (.10, .735), (.115, .72), (.115, .64), (.10, .625), (.002, .625))], 'negro', (0, -1, -.3)); P.tube([(.05, Y(.12), .69), (.055, Y(.045), .665), (.062, Y(.012), .60)], .017, 7, 'hierro')          # hueco del enganche de socorro y su palanca
    P.cyl((0, Y(6.65), 3.84), (0, Y(6.65), 4.03), .040, 10, 'negro', r2=.012); [P.cyl((0, Y(d), 3.88), (0, Y(d), 3.88+h), .045, 10, 'techo', r2=.02) for d, h in ((9.1, .12), (12.6, .10))]
    cu = [('f', *q) for q in FARO]; mez = lambda a, b, t: tuple(np.array(a)+(np.array(b)-a)*t)
    for s in (1, -1):                                                   # faros: cubeta clara con el foco blanco y el rojo, mirando al frente, y las lamas por dentro
        g = lambda x, z, k, s=s: bf(s*x, z, k); u.cubeta(P, M, cu, g, .23, 'cubeta')
        for t, rg, col in ((.33, .080, '$faro'), (.76, .074, 'optroja')): (x0, z0), (x1, z1) = mez(FARO[0], FARO[1], t), mez(FARO[3], FARO[2], t); p = g((x0+x1)/2, (z0+z1)/2, 0)+V((0, .165, -.01)); u.optica(P, p, (s*.08, -1, .10), rg, col)
        for k in range(9 if d1 else 5): t = (k+.02)/(8.04 if d1 else 4.04); a, b = g(*mez(REJA[0], REJA[1], t), .001), g(*mez(REJA[3], REJA[2], t), .001); P.viga(a, b, .017 if d1 else .03, .016, V((0, -.6, .8)), 'blanco', 0)
        for a, b in ((REJA[0], REJA[1]), (REJA[3], REJA[2])): P.viga(g(*a, .001), g(*b, .001), .014, .014, V((0, -.6, .8)), 'blanco', 0)
        for (a, b), w in zip((((2.795, 2.275), (2.97, 1.775)), ((3.72, 2.49), (3.66, 1.84)), ((4.27, 2.585), (4.22, 1.885)), ((5.02, 2.68), (5.0, 1.92)), ((5.78, 2.74), (5.77, 1.945)), ((6.54, 2.775), (6.54, 1.97))), (.10, .05, .05, .035, .035, .035)): p, r = lz(*a, s, -.035), lz(*b, s, -.035); P.viga(p, r, w, .03, V((s, 0, 0)), 'negro', 0)          # montantes del ventanal
    for d0 in (4.55, 5.45, 6.35):                                       # salon tras la cabina
        for x in (-.95, .42, .96): P.box((x-.25, Y(d0-.24), 1.56), (x+.25, Y(d0+.24), 1.71), 'asiento1', .03 if d1 else 0); P.box((x-.25, Y(d0+.20), 1.68), (x+.25, Y(d0+.31), 2.42), 'asiento1', .03 if d1 else 0); P.box((x-.18, Y(d0+.18), 2.20), (x+.18, Y(d0+.21), 2.40), 'cabecero', 0) if d1 else None
def panto(o):
    comunes(o); P, Y = o.P, o.Y
    if P.lv > 1: return
    d = o.c.pantos[0][0]
    for s in (1, -1): P.box((s*.95, Y(d-1.9), 3.55), (s*1.02, Y(d+2.6), 3.86), 'techo', .02 if P.lv == 0 else 0); [r269.aislador(P, s*.55, Y(k), .20, .06, 3.84, 3) for k in (d+1.7, d+2.4)]
    P.tube([(.55, Y(d+1.7), 4.06), (.55, Y(d+2.4), 4.06), (0, Y(d+3.2), 3.97), (0, Y(o.c.L-.6), 3.94)], .026, 7, 'cable', bend=.1)
# ================= COCHES =================
# puertas, ventanas y letreros, medidos en una foto lateral del tren entero y en dos de cerca; el segundo ovalo de R y S se toma por otra puerta
VZ = (2.01, 2.79); BZ = (1.98, 2.82); tira = lambda a, b, n, h=.07: [(a+(b-a)*i/n+h/2, a+(b-a)*(i+1)/n-h/2, *VZ) for i in range(n)]; pu = lambda d, g: (d, .51, 1.02, 3.17, g, (.265, 2.03, 3.07)); W2, W1 = (-1.0, -.53, .53, 1.0), (-.97, .44, .99); X2, X1 = .222, .255
def coche(t, a, b, n, **k):
    """a, b, n: donde empieza y acaba el ventanal y cuantas ventanas lleva"""
    d = dict(E1=EI, E2=EI, piv=(-PIV/2, PIV/2), sec=sec, za=1.10, zb=3.20, zt=3.575, ini=.33, fin=LI-.33, radio=.46, emp=2.50, huecos=[(1.80, 6.60), (18.17, 22.97)], tapa=(8.3, 16.4), zgap=.98, zs=1.26, zc=3.45, ze=1.0, int0=.45, r_ven=.05, r_pu=.26, marco='visor', onda=4, corre=1.06, pu=[pu(1.52, 1), pu(LI-1.02, -1)], banda=(a, b, *BZ), ven=(tira(a+.03, b-.03, n),)*2, bogie=None, extra=comunes, carenas=[LI/2+5.4], logo=[], rejas=[(9.3, 10.0), (10.3, 10.7), (11.0, 11.7)], avisos=[a+1.3, b-1.3])
    d['cortes'] = [(a+2.03)/2, a+(b-a)*(n//3)/n, a+(b-a)*(2*n//3)/n, (b+LI-1.53)/2]; d.update(k); d['bogie'] = lambda P, m=d.get('motor', False): u.bogie(P, 2.50, .46, m); return pintado(u.Coche(t, **d))
filas = lambda *q: [(a, b, n, x, c, e, h) for a, b, n, x, c, e, h in q]; vestib = lambda a, b: [(a, .42, 'mampara'), (b, .42, 'mampara')]
COCHES = [coche('E', 10.17, 22.17, 9, E1=EE, E2=EI, ini=D, fin=LE-.33, motor=True, cabina=True, int0=D-.05, pu=[pu(8.19, 1)], cortes=[9.40, 14.17, 18.17, 22.70], morro=M, vidrios=dict(luna='hueco', visera='hueco', salon='hueco', faro='abierto', reja='negro', **dict.fromkeys(('bogie', 'marca', 'uic', 'num'), 'nada')), mando=1.95, mando_an=.76, zcab=1.45, punta='blanco', extra=extraE, huecos=[(19.05, 23.90)], tapa=(D, 17.0), carenas=[LE-6.0], logo=[LE-1.80], rejas=[(9.95, 10.65), (10.95, 11.35), (11.65, 12.35)], filas=filas((10.3, 22.0, 13, W2, 'asiento', 0, X2)), mamparas=vestib(9.75, 22.40)),
 coche('R', 6.03, 22.40, 12, extra=panto, pantos=[(20.6, 3.62, False, False)], carenas=[15.5], logo=[4.45], filas=filas((6.2, 22.2, 17, W1, 'asiento2', 0, X1)), mamparas=vestib(5.80, 22.65)), coche('S', 3.50, 21.10, 13, motor=True, logo=[22.35], filas=filas((3.7, 20.9, 18, W1, 'asiento2', 0, X1)), mamparas=vestib(3.10, 21.35)),
 coche('C', 9.60, 21.30, 9, pu=[pu(5.90, 1)], logo=[2.10, 22.70], cortes=[3.6, 7.5, 12.2, 17.4, 21.8], banda=((14.80, 21.30, *BZ), (9.60, 21.30, *BZ)), ven=(tira(9.63, 21.27, 9)[4:], tira(9.63, 21.27, 9)), avisos=[], mamparas=vestib(2.6, 21.8)+[(8.9, .42, 'madera')], muebles=[((1.0, 9.2, 1.26), (1.33, 14.4, 3.05), 'inox'), ((.20, 9.4, 1.26), (.62, 14.2, 2.30), 'madera'), ((.12, 9.3, 2.30), (.68, 14.3, 2.35), 'barra')]+[((min(s*1.02, s*1.33), a, 2.24), (max(s*1.02, s*1.33), b, 2.28), 'madera') for s, a, b in ((-1, 9.6, 21.2), (1, 15.0, 21.2))]+[((x-.02, y, 1.26), (x+.02, y+.04, 1.95), 'barra') for x in (.92, -.92) for y in (16.0, 17.4, 18.8, 20.2)]+[((x-.16, y-.14, 1.95), (x+.16, y+.18, 2.02), 'asiento2') for x in (.92, -.92) for y in (16.0, 17.4, 18.8, 20.2)]),
 coche('T', 4.00, 21.50, 13, pu=[pu(1.02, 1)], logo=[LI-2.23], cortes=[2.75, 9.38, 14.77, 22.0], filas=filas((4.2, 21.3, 18, W2, 'asiento', 0, X2)), mamparas=vestib(3.70, 21.75))]
INFO = {'E': ('Coche extremo, motor, con salón tras la cabina', 56, 50), 'R': ('Remolque con pantógrafo', 52, 48), 'S': ('Intermedio motor', 54, 53), 'C': ('Remolque cafetería', 50, 0), 'T': ('Remolque, Turista', 51, 72)}
FORMA = [('E', 0), ('R', 0), ('S', 0), ('C', 0), ('T', 0), ('S', 1), ('R', 1), ('E', 1)]
DATOS = dict(id='renfe_103', nombre='AVE serie 103', tipo='unidad_electrica', servicio=['alta_velocidad'], potencia_kw=8800, esfuerzo_arranque_kn=283, velocidad_max_kmh=350, ancho_variable=False, unidades_acoplables_max=2, notas='Siemens Velaro E. Publicado: 25,675 m los coches extremos y 24,775 los intermedios, 425 t, 8 800 kW, 283 kN y 350 km/h (circula a 300 o 310). Son motores los coches 1, 3, 6 y 8. El reparto de masas y de plazas entre coches es supuesto; el tren real tiene 404. Los coches que hacen de espejo van girados 180°. Solo circula en ancho internacional.')
R9 = (1500, 900); TR = LE*2+LI*6
VISTAS = {'faro': ((-1.5, -1.2, 1.95), (-.42, .6, 1.42), 34, R9, FORMA[:1], 0), 'tres_cuartos': ((-8.2, -7.0, 2.2), (-.2, 5.0, 1.9), 34, R9, FORMA[:2], 0), 'morro': ((-4.4, -4.6, 2.3), (-.1, 2.3, 1.95), 36, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.0), (0, 0, 2.0), 135, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.4, -3.4, 7.4), (0, 4.0, 2.2), 34, R9, FORMA[:1], 0), 'o_extremo': ((-60, 12.8, 2.1), (0, 12.8, 2.1), 26.6, (1900, 380), FORMA[:1], 0), 'o_pantografo': ((-60, 12.4, 2.3), (0, 12.4, 2.3), 26, (1900, 400), [('R', 0)], 0), 'o_cafeteria': ((-60, 12.4, 2.1), (0, 12.4, 2.1), 26, (1900, 380), [('C', 0)], 0), 'o_turista': ((-60, 12.4, 2.1), (0, 12.4, 2.1), 26, (1900, 380), [('T', 0)], 0),
 'salon': ((-5.0, 2.2, 2.7), (-.3, 5.6, 2.1), 34, R9, FORMA[:1], 0), 'puertas': ((-5.8, 21.6, 2.2), (-1.0, 26.6, 1.8), 30, R9, FORMA[:2], 1), 'bogie': ((-5.0, 2.6, 1.1), (-1.0, 4.9, .7), 36, R9, FORMA[:1], 0), 'techo': ((-9, 34, 9.5), (0, 47, 3.2), 34, R9, FORMA[:3], 0), 'tren': ((-36, -30, 11), (0, 34, 0), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_103', dict(DATOS), INFO, [('Tren de ocho', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_103', 2.95, 3.89)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
