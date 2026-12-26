"""AVE serie 102 (Talgo 350 «Pato»): cabeza motriz M y remolques PE, B, P, C, H, T y TE. Datos, textura y geometria; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)
Casi todas las cotas salen de los escaneos laterales de un 102 completo publicados por dllu en Wikimedia Commons (ver README). Distancias d desde la punta o el plano de enganche delantero."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_102', carpeta='modelos/unidades/renfe_102', sal=SAL)
LM, LE, LI, DX, D = 20.41, 13.89, 13.14, 3.25, 7.08                     # longitudes: publicadas, y la motriz es lo que falta hasta los 200 m; eje del rodal del extremo; largo del morro
MO, GR, PL = '#6d1b4c', '#8d9196', '#93a3b1'                            # morado, gris y plata azulada
# ================= MORRO =================
f_ = lambda *p: (lambda d, q=u.PchipInterpolator(*zip(*p)): q(np.clip(d, p[0][0], p[-1][0])).astype(np.float32))
# Forma y dibujo salen de seis fotos de 102 reales ajustadas a la vez, con los escaneos del costado como plano: cada seccion va de abajo arriba (panza, borde de la chapa, lo mas ancho, linea negra, hombro, pie de la cabina, costado de la cabina, canto de la luna y cresta)
SEC = {.03: ((.25, .86), (.29, .91), (.36, 1), (.33, 1.06), (.27, 1.1), (.21, 1.125), (.15, 1.14), (.08, 1.15), (0, 1.155)),
 .08: ((.44, .78), (.5, .85), (.62, 1), (.56, 1.09), (.46, 1.16), (.36, 1.195), (.26, 1.215), (.13, 1.225), (0, 1.23)),
 .16: ((.55, .725), (.65, .81), (.84, 1), (.76, 1.12), (.63, 1.205), (.5, 1.25), (.35, 1.275), (.18, 1.287), (0, 1.29)),
 .3: ((.66, .68), (.8, .79), (1.07, 1), (.98, 1.165), (.83, 1.255), (.68, 1.31), (.48, 1.34), (.24, 1.353), (0, 1.357)),
 .5: ((.76, .63), (.9, .765), (1.16, 1.02), (1.08, 1.21), (.95, 1.3), (.79, 1.375), (.56, 1.42), (.28, 1.438), (0, 1.443)),
 .8: ((.87, .55), (1, .76), (1.22, 1.06), (1.14, 1.285), (1.02, 1.365), (.84, 1.435), (.62, 1.51), (.31, 1.542), (0, 1.55)),
 1.2: ((.96, .45), (1.09, .76), (1.28, 1.1), (1.195, 1.385), (1.07, 1.475), (.9, 1.555), (.67, 1.645), (.34, 1.69), (0, 1.7)),
 1.7: ((1.04, .38), (1.155, .76), (1.32, 1.14), (1.255, 1.485), (1.14, 1.6), (.96, 1.69), (.7, 1.79), (.36, 1.845), (0, 1.857)),
 2.3: ((1.1, .35), (1.23, .765), (1.36, 1.17), (1.315, 1.605), (1.21, 1.78), (1.02, 1.895), (.74, 1.985), (.38, 2.03), (0, 2.045)),
 3: ((1.15, .335), (1.31, .77), (1.4, 1.2), (1.38, 1.73), (1.285, 1.98), (1.08, 2.105), (.78, 2.17), (.4, 2.215), (0, 2.235)),
 3.17: ((1.16, .33), (1.325, .77), (1.41, 1.2), (1.39, 1.765), (1.295, 2.015), (1.05, 2.14), (.72, 2.21), (.51, 2.25), (0, 2.275)),
 3.32: ((1.165, .33), (1.34, .77), (1.42, 1.2), (1.4, 1.79), (1.3, 2.05), (.9, 2.225), (.61, 2.3), (.545, 2.4), (0, 2.455)),
 3.6: ((1.175, .33), (1.37, .77), (1.435, 1.2), (1.415, 1.84), (1.315, 2.1), (.77, 2.3), (.665, 2.43), (.59, 2.66), (0, 2.735)),
 4.1: ((1.19, .33), (1.41, .77), (1.46, 1.2), (1.44, 1.93), (1.335, 2.18), (.84, 2.355), (.77, 2.65), (.62, 3), (0, 3.17)),
 4.6: ((1.2, .33), (1.44, .77), (1.475, 1.2), (1.455, 2.04), (1.355, 2.29), (1.03, 2.47), (.9, 2.94), (.64, 3.32), (0, 3.515)),
 5.1: ((1.21, .33), (1.458, .77), (1.48, 1.2), (1.465, 2.17), (1.375, 2.47), (1.18, 2.69), (1, 3.12), (.655, 3.585), (0, 3.735)),
 5.65: ((1.215, .33), (1.463, .77), (1.48, 1.2), (1.475, 2.37), (1.39, 2.77), (1.255, 3.07), (1.03, 3.46), (.66, 3.765), (0, 3.87)),
 6.2: ((1.22, .33), (1.465, .77), (1.48, 1.2), (1.48, 2.65), (1.39, 3.06), (1.26, 3.4), (1.02, 3.665), (.65, 3.88), (0, 3.96)),
 6.7: ((1.22, .33), (1.465, .77), (1.48, 1.2), (1.48, 2.96), (1.36, 3.33), (1.225, 3.64), (1, 3.8), (.62, 3.95), (0, 4.01)),
 D: ((1.22, .33), (1.465, .77), (1.48, 1.2), (1.48, 3.22), (1.34, 3.47), (1.2, 3.72), (1, 3.85), (.6, 3.98), (0, 4.03))}
LINEAS = [[(0, 0, .99), (.03, 0, .85), (.08, 0, .77), (.16, 0, .715), (.3, 0, .67), (.5, 0, .62), (.8, 0, .52), (1.2, 0, .41), (1.7, 0, .34), (2.3, 0, .32), (D, 0, .32)]]+[[(0, 0, z)]+[(d, *q[i]) for d, q in SEC.items()] for i, z in enumerate((.995, 1, 1.02, 1.03, 1.04, 1.045, 1.05, 1.05, 1.05))]
NEGRA = f_((2.13, 1.578), (2.56, 1.65), (3.0, 1.73), (3.63, 1.85), (4.41, 1.99), (5.28, 2.19), (5.8, 2.41), (6.4, 2.74), (6.93, 3.12))
G1, G0_ = (f_(*zip((0, .16, .3, .66, .96, 1.27, 1.57, 1.88, 2.19, 2.5, 3.0), z)) for z in ((1.02, 1.035, 1.06, 1.11, 1.16, 1.22, 1.27, 1.31, 1.33, 1.34, 1.34), (.97, .985, 1.01, 1.045, 1.09, 1.15, 1.20, 1.24, 1.26, 1.265, 1.26)))          # raya gris
M1, M0_ = f_((0, .93), (.16, .945), (.3, .965), (.66, 1.0), (.96, 1.04), (1.27, 1.085), (1.57, 1.13), (1.88, 1.16), (2.19, 1.18), (2.5, 1.19), (3.0, 1.19)), f_((0, .81), (.16, .825), (.3, .845), (.66, .87), (1.1, .89), (1.76, .925), (2.38, .95), (3.0, .98), (3.3, 1.0))          # franja morada
CANTO = f_((0, .70), (.3, .715), (.5, .73), (.8, .745), (1.3, .75), (2.7, .765), (3.0, .775))          # donde acaba la chapa pintada
CAPO = f_((1.90, 0), (1.92, .16), (1.95, .28), (1.99, .37), (2.05, .455), (2.14, .525), (2.25, .585), (2.46, .65), (2.76, .75), (2.98, .81), (3.23, .885), (3.46, .90), (3.75, .89), (4.0, .885), (4.3, .955))          # borde del azul delante de la luna
z_ = lambda *p: [('z', d, z) for d, z in p]; x_ = lambda *p: [('x', d, x) for d, x in p]; G0 = 4.40; caja = lambda a, b, c, d: z_((a, c), (b, c), (b, d), (a, d))
FARO = [(.785, 1.42), (.825, 1.695), (1.03, 1.682), (1.19, 1.65), (1.305, 1.574), (1.24, 1.45), (1.165, 1.352), (1.08, 1.398), (.935, 1.41)]          # visto de frente (x, z)
VENTANA = u.redonda(z_((3.85, 2.60), (4.37, 2.985), (4.90, 3.315), (5.10, 3.08), (4.90, 2.895), (4.65, 2.75), (4.37, 2.635), (4.10, 2.59)), (.04, .4, .05, .05, .2, .3, .3, .2), 6); CERCO = u.redonda(z_((3.43, 2.335), (4.23, 2.90), (5.03, 3.455), (5.29, 3.13), (5.09, 2.87), (4.77, 2.64), (4.41, 2.51), (3.95, 2.41)), (.02, .5, .03, .05, .2, .3, .4, .4), 6)
TOMA = x_((2.02, .185), (2.35, .125), (2.62, .06), (2.745, .042), (2.78, .335), (2.45, .245)); NACA = z_((3.30, 1.505), (3.55, 1.532), (3.80, 1.60), (3.80, 1.41), (3.55, 1.478)); PALA = [(0, .34), (.45, .38), (.80, .56), (1.0, .95), (1.07, 1.9)]; LX = .565          # medio ancho de la luna
MARCA = NS(x=.80, d=(.35, 1.13), poli=x_((.345, 0), (.375, .40), (.44, .80), (.62, .80), (.70, .752), (1.13, .752), (1.13, 0)), alto=lambda X: X[1]-.12*X[0]**2)          # donde van «renfe» y «AVE» en el capo
FORMA_ = u.Morro(D, LINEAS); AZUL = (lambda q: u.UnivariateSpline(q[:, 0], q[:, 1], s=6e-4))(FORMA_.param(x_((3.0, .815), (3.23, .885), (3.46, .90), (3.75, .89), (4.0, .885), (4.2, .92), (4.45, 1.01))+z_((4.75, 2.49), (5.05, 2.62), (5.35, 2.83), (5.65, 3.10), (5.9, 3.28), (6.15, 3.45), (6.4, 3.59), (6.63, 3.66), (6.86, 3.70), (7.08, 3.72))))          # y a los lados de la cabina, sobre la malla del morro
def pintura(X, D_, Z, A):
    k = 460; aa = lambda v: np.clip(v*k+.5, 0, 1); C = A.C; c = np.broadcast_to(C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .28, np.float32); dentro = lambda P, p, q: aa(u.dentro_a(np.c_[p.ravel(), q.ravel()], P).reshape(X.shape))
    c = mix(c, C['plata'], np.minimum(aa((CAPO(D_)-X)*np.clip((4.1-D_)/.4, 0, 1)+(np.linspace(0, 1, len(X))[:, None]-AZUL(np.sqrt(np.maximum(D_, 3.)/D)))*FORMA_.LV*np.clip((D_-3.7)/.4, 0, 1)), aa(D_-1.90))*(Z > 1.6)); c = mix(c, C['franja'], np.minimum(aa(Z-M0_(D_)), aa(M1(D_)-Z))); c = mix(c, C['gris'], np.minimum(aa(Z-G0_(D_)), aa(G1(D_)-Z))); q = aa(CANTO(D_)-Z); c = mix(c, C['faldon'], q); r = r+.25*q
    c = mix(c, C['negro'], np.minimum(aa(.013-np.abs(Z-NEGRA(D_))), np.minimum(aa(D_-2.10), aa(6.93-D_)))); c = mix(c, C['negro'], np.minimum(aa(.012-np.abs(D_-6.93)), aa(Z-3.11)))
    q = np.minimum(aa(LX+.012-X), np.minimum(aa(D_-3.215), aa(5.56-D_)))*(Z > 2.2); c = mix(c, C['bajoluna'], q); c = mix(c, C['visor'], q*(D_ > 4.8)); q = np.minimum(dentro([p[1:] for p in CERCO], D_, Z), aa(X-.60)); c = mix(c, C['bajoluna'], q); r = np.where(q > .5, .34, r)
    for d, z in ((1.68, 1.215), (2.02, 1.30), (2.13, 1.335), (3.42, 1.235)): c = mix(c, C['negro'], aa(.013-np.hypot(D_-d, Z-z))*(X > 1.2))          # cierres del registro
    q = (D_ > .5) & (D_ < 2.4) & (X > .7) & (Z > 1.25); m = np.zeros(X.shape, np.float32); m[q] = aa(u.dentro_a(np.c_[X[q], Z[q]], u.r269.offpoly(FARO, .014))); return mix(c, C['negro'], m), r
REG = dict(luna=u.redonda(x_((3.53, 0), (3.535, LX), (4.2, LX+.01), (4.86, LX), (4.865, 0)), (0, .05, 1.2, .05, 0), 5), ventana=VENTANA, faro=u.frontal(FORMA_, FARO, .12), luz=u.redonda(x_((5.03, 0), (5.03, .25), (5.26, .25), (5.26, 0)), (0, .06, .06, 0), 4), toma=TOMA, naca=NACA, marca=MARCA.poli, bogie=[('v', G0, 0)]+z_(*[(d, 1.0) for d in np.linspace(G0, D, 8)])+[('v', D, 0)])
M = u.Morro(D, LINEAS, REG, pintura, [(x_((.205, 0), (.215, .37), (.24, .53), (.36, .80), (.42, .865)), False, 5), (u.frontal(FORMA_, [(float(np.interp(z, (.72, .80, .90, 1.0, 1.30), (.755, .795, .83, .848, .865))), z) for z in np.linspace(1.303, .72, 60)], 0), False, 4), ([('v', .205, 1.), ('v', .1, 1.), ('v', .03, 1.), ('v', .001, 1.)], False, 7), ([('v', .001, 0.), ('v', .03, 0.), ('v', .16, 0.)], False, 7), (x_((.42, .865), (.47, .93))+z_((.60, 1.297), (.69, 1.25), (.765, 1.17), (.82, 1.04), (1.0, .87), (1.13, .75)), False, 4, True),
    (z_((1.60, 1.30), (2.46, 1.46), (2.46, 1.18), (1.70, 1.10)), True, 3), (z_((3.0, .35), (3.0, 1.0), (3.0, 1.7), (3.0, 1.9), (3.0, 1.99))+x_((3.0, 1.2), (3.0, .9), (3.0, .5), (3.0, 0)), False, 6), (caja(3.22, 3.54, 1.14, 1.34), True, 3), (z_((5.93, 1.72), (5.93, 2.24), (6.38, 2.50), (6.46, 2.44), (6.46, 1.72)), True, 3)])
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
def r_ave(im, D_, e):
    """rotulo AVE, calcado del de los costados: letras azul marino y el pajaro, azul y amarillo, posado en la V"""
    w, h = im.size; p = lambda L, col: poli(im, [((x-575)/343*(w-2)+1, (y-630)/160*(h-2)+1) for x, y in L], col); az, fo = '#2e3158', im.getpixel((1, 1))
    p([(575, 775), (628, 697), (655, 697), (703, 775), (670, 775), (661, 760), (612, 760), (602, 775)], az); poli(im, [((x-575)/343*(w-2)+1, (y-630)/160*(h-2)+1) for x, y in ((624, 744), (653, 744), (641, 722))], fo)
    p([(691, 700), (717, 700), (753, 751), (783, 700), (815, 700), (757, 790)], az); p([(832, 697), (918, 697), (918, 714), (861, 714), (861, 727), (911, 727), (911, 743), (861, 743), (861, 758), (918, 758), (918, 775), (832, 775)], az)
    p([(703, 698), (714, 698), (727, 714), (737, 731), (747, 718), (750, 726), (736, 744), (722, 729)], '#dda32e'); p([(667, 655), (700, 667), (722, 688), (735, 706), (752, 676), (780, 648), (810, 632), (797, 655), (770, 686), (750, 713), (739, 729), (725, 711), (703, 690)], '#2b5696')
def r_marca(im, D_, e):
    """«renfe» y «AVE» del capo, corridos hacia un lado como en el tren: «renfe» se lee de x = -0,71 a 0,43 y «AVE», delante, de 0,17 a 0,77"""
    w, h = im.size; a, b = MARCA.d; x = lambda v: (v/MARCA.x+1)/2*w; y = lambda v: (b-v)/(b-a)*h; at.renfe(im, x(-.715), y(1.085), x(.43)-x(-.715), y(.685)-y(1.085), MO); q = at.Image.new('RGB', (int(x(.77)-x(.17)), int(y(.385)-y(.645))), im.getpixel((2, 2))); r_ave(q, at.ImageDraw.Draw(q), e); im.paste(q, (int(x(.17)), int(y(.645))))
txt = lambda t, k=.62, col='#33373b': (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular'))
def r_panel(im, D_, e): D_.rounded_rectangle((0, 0, im.width-1, im.height-1), 8, fill=(18, 20, 24)); texto(im, 8, im.height*.42, 'COCHE 4', im.height*.185, '#d0a040'); texto(im, 8, im.height*.80, 'AVE  MADRID', im.height*.185, '#d0a040')
def r_wifi(im, D_, e):
    w, h = im.size
    for r in (.42, .28, .14): D_.arc((w/2-r*w, h*.80-r*w, w/2+r*w, h*.80+r*w), 220, 320, fill=at.T_(rgb(MO)), width=max(2, int(w*.055)))
    D_.ellipse((w*.45, h*.70, w*.55, h*.70+w*.10), fill=at.T_(rgb(MO)))
MAT_ = {'M': '96 71 91-02 002-3', 'PE': '90 71 71-02 101-3', 'B': '90 71 71-02 201-1', 'P': '90 71 71-02 301-9', 'C': '90 71 71-02 401-7', 'H': '90 71 71-02 501-4', 'T': '90 71 7-102 601-2', 'TE': '90 71 7-102 701-0'}
ROT = {'marca': (2*MARCA.x, MARCA.d[1]-MARCA.d[0], 'blanco', 400, r_marca), 'renfe': (2.58, 1.02, 'blanco', 330, r_renfe), 'ave': (1.36, .635, 'blanco', 330, r_ave), 'renfe2': (.74, .285, 'blanco', 420, r_renfe), 'ave2': (.36, .155, 'blanco', 480, r_ave), 'wifi': (.26, .24, 'blanco', 400, r_wifi), 'panel': (.48, .24, 'blanco', 420, r_panel), 'talgo': (.30, .12, 'blanco', 480, txt('Talgo', .5, '#3d6ea8')), 'num': (.16, .13, 'blanco', 480, txt('01', .6, '#3d6ea8')), **{'m_'+k: (1.05, .10, 'blanco', 420, txt(v)) for k, v in MAT_.items()}}
A = at.Atlas('T_102', SAL, [(1.0, 1.19, 'franja'), (1.26, 1.34, 'gris'), (0, .775, 'faldon')], ROT, z=(.28, 3.75), limpio=(1.47, 'blanco'), lineas=[(3.22, 2, -.5)], techo='techo', zonas={'morro': (2700, 1750, lambda A, w, h: M.pinta(A, w, h))},
    pal={'franja': (MO, .30, 0), 'gris': (GR, .32, 0), 'plata': ('#7e92a2', .28, .25), 'techo': ('#7f919f', .40, .10), 'bajoluna': ('#45494f', .34, 0), 'cubeta': ('#c4c9c9', .35, 0), 'blanco': ('#e6e5e1', .28, 0), 'faldon': ('#3f4245', .6, 0), 'azul': ('#262c36', .18, 0), 'asiento': ('#2f4a78', .85, 0), 'asiento1': ('#6b4a3a', .7, 0)})
# ================= COCHES =================
u.preparar(A); sys.modules['morro'] = mo = type(sys)('morro'); mo.PANOS = mo.LIN = {}; mo.linea = mo.arista = None; m130 = u.cargar('m130', AQUI+'/../../renfe_130/fuente/modelo.py'); V, lamina, sin, cos, pi = u.V, u.lamina, u.sin, u.cos, u.pi          # del 130 salen el rodal y su eje
def secM(lv): q = [(1.22, .33), (1.40, .52), (1.465, .77), (1.48, 1.0), (1.48, 1.2), (1.48, 3.22), (1.34, 3.47), (1.20, 3.72), (1.0, 3.85), (.60, 3.98), (.30, 4.02), (0, 4.03)]; return q if lv < 2 else [q[i] for i in (0, 2, 3, 4, 5, 7, 9, 11)]
def secR(lv): return [(1.26, .32), (1.40, .55), (1.44, .70), (1.462, .86), (1.471, .95)]+[(x, z) for x, z, _ in m130.alto_r(lv)]
def rejilla(o, s, a, b, z0, z1, paso, col='negro'):
    """lamas verticales de una rejilla; el fondo negro va en las placas de la chapa"""
    S = lambda d, z, k=0.: V((s*(o.xz(z)+k), o.Y(d), z))
    if o.P.lv < 2:
        n = max(2, int((b-a)/paso)); u.marco(o.P, [(a, z0), (b, z0), (b, z1), (a, z1)], S, -.004, .022, -.004, .008, col)
        for k in range(1, n): d = a+(b-a)*k/n; o.P.box(S(d-paso*.22, z0+.02, 0), S(d+paso*.22, z1-.02, .007), col, 0)
def vrej(c): return {'C': 11.80, 'TE': 5.15, 'H': 2.95}.get(c.t, 12.13+c.L-LI)          # donde va la rejilla del costado de un remolque
def pintado(c):
    """rotulos y placas que van enrasados en la chapa del coche c. Lo devuelve ya puesto"""
    r = lambda a, b, z0, z1, k, n=2: (0, [(a, z0), (b, z0), (b, z1), (a, z1)], k, n); t, L = c.t, c.L-LI; ca, ext = t == 'C', t in ('PE', 'TE'); c.enrasado = True
    if t == 'M':
        f, d = u.aro(u.rr((7.93, 1.50), (8.59, 3.17), .05, 3), -.004, .006); c.rotulos = [('renfe', 12.32, 2.46, 1), ('ave', 13.64, 1.87, 1), ('renfe', 12.98, 2.46, -1), ('ave', 11.66, 1.87, -1), ('m_M', 14.05, .885, 0), ('talgo', 9.05, .885, 0)]
        c.placas = [r(14.72, 16.30, 2.26, 3.06, 'negro'), (0, f, 'negro', 1), (0, d, '#lado', 1), (0, u.rr((7.98, 1.09), (8.52, 1.27), .08, 4), 'negro', 1)]+[r(d-.075, d+.075, 1.32, 3.20, 'lama', 1) for d in (7.78, 8.74)]          # puerta de la cabina, con el hueco del pie y los de los pasamanos
        for a, b in ((7.55, 8.05), (8.75, 14.75), (18.6, 20.1)): c.placas += [r(a, b, .775, .995, 'blanco')]+[r(d-.003, d+.003, .78, .99, 'negro', 1) for d in np.arange(a+1.2, b-.3, 1.4)]
        return c
    c.rotulos = [('renfe2', 11.95+L+.48*ca, 2.70, 0), ('ave2', 12.16+L+.48*ca, 2.465, 1), ('ave2', 11.74+L+.48*ca, 2.465, -1), ('m_'+t, 11.9+L-.10*ca, .87, 0)]+([('panel', .42, 2.22, 0)] if not ext else [])+([('wifi', 3.4 if ext else .50, 2.70, 0)] if t != 'TE' else [])
    v = vrej(c); c.placas = [r(d-.002, d+.002, .56, .69, 'negro', 1) for d in np.arange(1.6, c.L-1, 1.5)]+[r(d-.07, d+.07, .40, .54, 'negro', 1) for d in (2.0, 11.4+L)]          # juntas del faldon y apoyos de gato
    c.tapan = [r(v-.09, v+.09, 1.55 if ca else 1.62, 2.28 if ca else 2.34, 'negro')]+([r(12.417+L, 12.423+L, .56, 2.95, 'negro', 1)] if t != 'PE' and not ca else []); return c
def cable(o, a, b, z):
    """linea de alta tension del techo, que salta de coche a coche"""
    P, Y, L = o.P, o.Y, o.c.L; P.tube([(0, Y(a), z), (0, Y(b), z)], .022, 7, 'cable')
    for d, e in ((a, -1), (b, 1)):
        if (e < 0 and a > 1) or P.lv > 1: continue
        en = 0 if e < 0 else L; y = lambda k: Y(en-e*k); P.box((-.12, min(y(.40), y(.70)), z-.07), (.12, max(y(.40), y(.70)), z+.03), 'visor', .01); m130.r269.aislador(P, 0, y(.55), .15, .055, z+.02, 3)
        P.tube([(0, y(.55), z+.16), (.03, y(.36), z+.25), (.05, y(.14), z+.19), (.05, y(.004), z+.17)], .028, 8, 'aislador', bend=.10)
def extraM(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); rejilla(o, s, 14.72, 16.30, 2.26, 3.06, .045 if d1 else .12, 'lama')
        if d2:                                                          # puerta de la cabina, enrasada, con sus pasamanos y el hueco del pie
            for d in (7.78, 8.74): P.tube([S(d, 1.42, .0), S(d, 1.42, .045), S(d, 3.14, .045), S(d, 3.14, .0)], .016, 8 if d1 else 5, 'inox', bend=.03)
            for z in (2.32, 1.80): P.lathe(S(8.05, z, 0), X, [(.10, 0), (.10, .003), (0, .003)], 14, 'mampara'); P.box(S(8.0, z-.015, .003), S(8.16, z+.015, .03), 'inox', .004 if d1 else 0)
            P.box(S(8.09, 1.13, 0), S(8.41, 1.16, .025), 'acero', 0); P.box(S(7.18, 2.955, -.01), S(7.66, 3.05, .05), 'blanco', .02 if d1 else 0)          # estribo y camara
            u.r440.rotulo(P, 'num', S(6.2, 1.56, .008), (0, s, 0), (0, 0, 1), X)
            for b0 in (5.92, 16.92):                                    # amortiguadores de lazo, a la vista en el hueco
                for e in (1, -1): P.cyl((s*1.40, Y(b0+e*.22), .86), (s*1.40, Y(b0+e*.98), .88), .050, 12, 'amort'); P.cyl((s*1.40, Y(b0+e*.98), .88), (s*1.40, Y(b0+e*1.24), .885), .030, 8, 'acero'); P.box((s*1.30, Y(b0+e*1.30)-.10, .78), (s*1.45, Y(b0+e*1.30)+.10, .98), 'hierro', .01); P.box((s*1.30, Y(b0+e*.18)-.05, .80), (s*1.45, Y(b0+e*.18)+.05, .97), 'hierro', .01)
            fr = lambda x, z, k: (lambda w: V((M(*w)[0]+M.normal(*w)[0]*k)*[s, 1, 1])+V((0, -c.E1, 0)))(M.param(u.frontal(FORMA_, [(abs(x), z)], 0)).T)
            u.cubeta(P, M, [('f', *q) for q in FARO], fr, .17, 'cubeta'); u.foco_led(P, V((s*.948, Y(1.418), 1.525)), (0, -1, .06), .083); u.optica(P, V((s*1.122, Y(1.624), 1.525)), (0, -1, .06), .083)          # dentro del faro, un foco de LED (blanco o rojo) y otro redondo, a la misma altura
            for d, z in ((1.418, 1.525), (1.624, 1.525)): x = .948 if d < 1.5 else 1.122; P.cyl((s*x, Y(d+.012), z), (s*x, Y(d+.16), z-.01), .099, 16 if d1 else 9, 'lama')
        for k, h in (('toma', .10), ('naca', .07)): u.toma(P, M, k, s, c.E1, h, ('lama', 'negro') if k == 'toma' else ('blanco', 'negro'))
    u.pon_marca(o, M, 'marca', 2*MARCA.x, MARCA.d[1]-MARCA.d[0], sum(MARCA.d)/2, alto=MARCA.alto)
    if d2:                                                              # quitapiedras, gancho en la punta, limpiaparabrisas, antenas y registros del techo
        u.quitapiedras(P, Y, PALA, [(.66, .12), (.48, 0), (.27, .02), (.21, .06), (.20, .12)], 'faldon', 2.7)
        b = u.suaviza([(-x, d) for x, d in PALA[:0:-1]]+PALA, 49); fd = lambda x: float(np.interp(x, [p[0] for p in b], [p[1] for p in b]))
        for x, k in ((x, k) for x in (-.62, .62) for k in range(3 if d1 else 0)): z = .30+.05*k; m = (.02*(.48-z)/.21); W = np.linspace(x-.13, x+.13, 5); lamina(P, [(a, Y(fd(a)+m)-.004, z) for a in W]+[(a, Y(fd(a)+m-.003)-.004, z+.028) for a in W[::-1]], 'negro', (0, -1, 0))          # respiraderos del quitapiedras
        P.box((-.07, Y(.012), .845), (.16, Y(.10), .915), 'negro', .02 if d1 else 0); P.tube([(.0, Y(.10), .90), (.0, Y(.02), .885), (.03, Y(.016), .775)], .017, 7, 'hierro')          # hueco del enganche de socorro y su palanca
        q = lambda x, d, h: V((0, -c.E1, 0))+V(M(*M.param(x_((d, abs(x)))).T)[0]*[1 if x >= 0 else -1, 1, 1])+V((0, -.6, .8))*h; P.lathe(q(0, 3.36, 0), (0, -.65, .76), [(.05, -.01), (.05, .03), (.03, .045), (0, .05)], 12, 'negro')          # limpiaparabrisas: eje en el centro, dos brazos y escobilla
        for x in (-.02, .035): P.tube([q(x, 3.37, .045), q(x+.22, 3.62, .06), q(x+.40, 3.86, .05)], .010, 6, 'negro')
        P.tube([q(.17, 3.50, .024), q(.36, 3.78, .03), q(.53, 4.06, .024)], .011, 5, 'goma'); [u.optica(P, q(x, 5.145, -.02), (0, -.85, .50), .072) for x in (-.105, .105)]
        for d, h, r in ((7.2, .10, .05), (8.55, .07, .06), (9.85, .10, .05), (12.9, .07, .06)): P.cyl((0, Y(d), 4.0), (0, Y(d), 4.03+h), r, 10, 'blanco', r2=r*.7)
        P.box((-1.15, Y(c.fin-.02), .42), (1.15, Y(c.L-.03), .96), 'negro', .02 if d1 else 0); P.box((-.60, Y(13.2), 4.0), (.60, Y(15.1), 4.055), 'lama', .01); [P.box((-.52, Y(13.3+.16*k), 4.05), (.52, Y(13.39+.16*k), 4.062), 'negro', 0) for k in range(11 if d1 else 0)]
        for s in (1, -1): P.box((s*.92, Y(16.45), 3.80), (s*1.02, Y(20.1), 3.99), 'blanco', .02 if d1 else 0); [m130.r269.aislador(P, s*.55, Y(d), .17, .06, 4.0, 3) for d in (18.9, 19.5)]
        P.tube([(.55, Y(18.9), 4.19), (.55, Y(19.5), 4.19), (.20, Y(20.0), 4.12), (.06, Y(c.L)-.03, 3.98)], .026, 8, 'cable', bend=.10)
def extraR(o):
    P, Y, c, t = o.P, o.Y, o.c, o.c.t; d1, d2 = P.lv == 0, P.lv < 2; ext = t in ('PE', 'TE'); ca = t == 'C'
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); L = c.L-LI; v = vrej(c)
        rejilla(o, s, v-.09, v+.09, 1.55 if ca else 1.62, 2.28 if ca else 2.34, .035 if d1 else .07, 'blanco' if ca else 'visor')
        if d2:
            if t != 'PE': P.lathe(S(.18, 1.77, 0), X, [(.055, 0), (.055, .004), (0, .005)], 14, 'mampara') if not ext else None
            for d, z in ((12.55+L, 2.88), (12.80+L, 2.88), (12.55+L, 1.28), (12.80+L, 1.28)): P.lathe(S(d, z, 0), X, [(.022, 0), (.022, .003), (0, .003)], 8, 'negro')
    ZC = 3.365; a = .7 if not ext else 7.9; cable(o, a, c.L-.7, ZC+.03)
    if ca:                                                              # cupula de la antena del satelite
        P.box((-.75, Y(5.25), 3.30), (.75, Y(6.55), 3.44), 'blanco', .02 if d1 else 0); r = [(.66, 0), (.67, .10), (.60, .20), (.42, .28), (.2, .315), (0, .32)]; P.lathe((0, Y(5.95), 3.42), (0, 0, 1), r if d2 else r[::2]+[r[-1]], 28, 'blanco'); P.box((-.35, Y(6.5), 3.30), (.35, Y(7.0), 3.56), 'lama', .02 if d1 else 0)
        for d in ((8.3, 9.7, 11.2) if d2 else ()): P.box((-.20, Y(d-.15), 3.33), (.20, Y(d+.15), 3.42), 'lama', 0)
    if ext:                                                             # carenado que baja del techo de la motriz al de los coches
        lv = P.lv; se = secM(lv); ks = [q for q in se if q[1] >= 3.2]; zr = lambda x: float(np.interp(abs(x), [q[0] for q in secR(0)[4:]][::-1], [q[1] for q in secR(0)[4:]][::-1])); ds = {0: [.17, .30, 1.4, 2.8, 4.2, 5.0, 5.5, 5.9, 6.3, 6.7, 7.1, 7.4, 7.65, 7.85], 1: [.17, 2.5, 5.0, 5.8, 6.6, 7.3, 7.85], 2: [.17, 5.0, 6.6, 7.85]}[lv]; F = []; base = lambda d: float(np.interp(d, (0, 4.95, 5.3, 7.85), (3.0, 3.0, 3.12, 3.37)))
        for d in ds:
            k = max(0., (d-5.0)/2.85); f = max(0., 1-k**1.9); w = 1-.30*k**2.2; ce = .10 if d == .17 else 0; fila = []
            for x, z in [(1.471, 3.0)]+ks: x2 = max(0, x*w-ce*(.3 if x < .2 else .7)); z0 = zr(x2); z2 = max(z0-.012, z0+(z-ce-3.365)*f+(3.365-z0)*f) if x < 1.45 else 3.0; fila.append((x2, Y(d), max(z2, min(base(d), z0-.012)) if x > 1.45 else z2))
            F.append(fila)
        F = np.array(F)
        for s in (1, -1): u.malla(o.C, F*[s, 1, 1], lambda i, j, p: A.uv_coche(1.0+i, 2.6+.2*min(1, j/3)) if j < 3 else A.sw('blanco' if j < 5 else 'techo'))
        q = [tuple(p) for p in F[0]]; lamina(P, q+[(-x, y, z) for x, y, z in q[-2::-1]], 'visor', (0, -1, 0))
        u.fuelle(P, Y(.17), Y(0), [(1.18, .95), (1.18, 3.2), (1.05, 3.55), (.80, 3.72), (0, 3.78)])
        if d1: [P.box((-.80, Y(d-.004), F[1][:, 2].max()-.03), (.80, Y(d+.004), 4.034), 'negro', 0) for d in (1.45, 5.0)]
VZ = (1.575, 2.35); vv = lambda *q, z=VZ: [(a, b, *z) for a, b in q]; PUE = [(1.44, .54, .70, 2.97, 1, (.19, 1.60, 2.36))]; BA = lambda a, b: (a, b, 1.54, 2.38)
_t = vv((3.0, 4.5), (4.85, 6.35), (6.70, 8.20), (8.53, 10.03), (10.40, 11.88)); _c = vv((4.20, 5.77), (6.13, 7.70), (8.05, 9.63), (10.0, 11.57), z=(1.95, 2.72)); W2, W1 = (-.99, -.51, .51, .99), (-.95, .41, .97)
def coche(t, L, e1, **k):
    d = dict(E1=e1, E2=L-e1, piv=(DX-e1 if t in ('PE', 'TE') else -e1, L-e1), sec=secR, za=.95, zb=2.85, zt=2.97, ini=.12 if t not in ('PE', 'TE') else .17, fin=L-.12, unico=True, radio=.44, bogie=m130.rodal, eje=lambda P: m130.eje(P, False), gap=.60, zgap=.86, zs=.756, zc=3.08, pu=PUE, int0=.30, extra=extraR, r_ven=.11, marco='visor', bogies=(2,), corre=1.12, ze=1.0); d.update(k); return pintado(u.Coche(t, **d))
sill = lambda d0, d1, n, X, c, e, h: [(d0, d1, n, X, c, e, h)]; vent = lambda v, **k: dict(ven=(v, v), **k)
COCHES = [pintado(u.Coche('M', E1=11.42, E2=LM-11.42, piv=(-5.5, 5.5), sec=secM, za=1.2, zb=3.22, zt=3.72, ini=D, fin=LM-.20, motor=True, cabina=True, radio=.52, emp=2.65, bogie=lambda P: u.bogie(P, 2.65, .52, True), gap=1.52, zgap=1.0, cortes=[13.6], morro=M, vidrios=dict(luna='hueco', ventana='hueco', faro='abierto', luz='hueco', bogie='nada', toma='nada', naca='nada', marca='nada'), mando=4.35, mando_an=.70, int0=None, zcab=1.80, zc=3.75, punta='blanco', pantos=[(17.35, 3.93, False, False)], extra=extraM)),
 coche('PE', LE, (DX+LE)/2, bogies=(1, 2), **vent(vv((4.62, 5.66), (6.83, 8.33), (8.68, 10.18), (10.53, 12.03))), pu=[(1.02, .54, .70, 2.97, 1, (.19, 1.60, 2.40))], banda=BA(1.58, 13.35), cortes=[6.25], filas=sill(6.6, 13.0, 6, W1, 'asiento1', -1, .255)+sill(4.4, 5.9, 1, W1, 'asiento1', 0, .255), mamparas=[(4.2, .40, 'madera'), (6.3, .40, 'madera')]),
 coche('B', LI, LI/2, **vent(_t[:4]), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 10.4, 7, W1, 'asiento1', -1, .255), mamparas=[(2.75, .40, 'madera'), (10.7, .40, 'madera')]), coche('P', LI, LI/2, **vent(_t), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 12.2, 9, W1, 'asiento1', -1, .255), mamparas=[(2.75, .40, 'madera')]),
 coche('C', LI, LI/2, bogies=(), **vent(_c), banda=(4.08, 11.66, 1.925, 2.745), cortes=[5.95], mamparas=[(2.6, .40, 'madera')], muebles=[((-1.365, 3.1, .756), (-1.05, 7.9, 2.6), 'inox'), ((-.66, 3.3, .756), (-.24, 7.8, 1.80), 'madera'), ((-.72, 3.2, 1.80), (-.16, 7.9, 1.85), 'barra')]+[((s*1.06, a, 1.80), (s*1.365, b, 1.84), 'madera') for s, a, b in ((1, 2.9, 12.3), (-1, 8.6, 12.3))]+[((x-.02, y, .756), (x+.02, y+.04, 1.45), 'barra') for x in (.95, -.95) for y in (9.2, 10.4, 11.6)]+[((x-.16, y-.14, 1.45), (x+.16, y+.18, 1.52), 'asiento') for x in (.95, -.95) for y in (9.2, 10.4, 11.6)]),
 coche('H', LI, LI/2, **vent(vv((4.24, 5.74), (6.77, 8.25), (8.62, 10.10), (10.45, 11.95))), banda=BA(2.0, 12.42), cortes=[6.25], filas=sill(6.6, 12.2, 5, W2, 'asiento', -1, .225), mamparas=[(4.0, .45, 'madera')]), coche('T', LI, LI/2, **vent(_t), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 12.2, 9, W2, 'asiento', 1, .225), mamparas=[(2.75, .40, 'madera')]),
 coche('TE', LE, (DX+LE)/2, bogies=(1, 2), **vent(vv((5.43, 6.93), (7.32, 8.80), (9.13, 10.62), (10.98, 12.47))), pu=[], banda=BA(.85, 13.35), cortes=[7.12], filas=sill(5.2, 12.9, 7, W2, 'asiento', 1, .225), mamparas=[(5.0, .40, 'madera')])]
INFO = {'M': ('Cabeza motriz, con un pantógrafo', 68, 0), 'PE': ('Remolque extremo, Club, con sala de reuniones', 17, 24), 'B': ('Remolque intermedio, Club', 15, 21), 'P': ('Remolque intermedio, Preferente', 15, 26), 'C': ('Cafetería', 14, 0), 'H': ('Remolque intermedio, Turista, con plazas para sillas de ruedas', 15, 21), 'T': ('Remolque intermedio, Turista', 15, 36), 'TE': ('Remolque extremo, Turista', 16, 30)}
FORMA = [('M', 0), ('PE', 0), ('B', 0), ('P', 0), ('P', 0), ('P', 0), ('C', 0), ('H', 1)]+[('T', 1)]*4+[('TE', 1), ('M', 1)]
DATOS = dict(id='renfe_102', nombre='AVE serie 102', tipo='unidad_electrica', articulada=True, servicio=['alta_velocidad'], potencia_kw=8000, esfuerzo_arranque_kn=200, velocidad_max_kmh=330, ancho_variable=False, unidades_acoplables_max=2, notas='Talgo 350, «Pato». Publicado: 200 m, 8 000 kW, 200 kN, velocidad de proyecto de 330 km/h (circula a 300) y 316 plazas; aquí la preferente con cocina lleva las mismas 26 que las otras dos. Longitudes de los remolques publicadas; la de la motriz es lo que falta hasta los 200 m. El reparto de masas es supuesto. De la cafetería hacia atrás, los coches van girados 180°. Solo circula en ancho internacional.')
C_ = 100.0; R9, R5 = (1500, 900), (1900, 420)
VISTAS = {'tres_cuartos': ((-8.4, -7.6, 2.3), (-.4, 4.6, 2.0), 36, R9, FORMA[:3], 0), 'o_motriz': ((-60, 10.2, 2.2), (0, 10.2, 2.2), 21.6, R5, FORMA[:1], 0), 'o_extremo': ((-60, LM+7, 2.2), (0, LM+7, 2.2), 21.6, R5, FORMA[:3], 0), 'o_cafeteria': ((-60, 13.1, 2.2), (0, 13.1, 2.2), 27.5, (1900, 380), [('P', 0), ('C', 0)], 0), 'o_turista': ((-60, 13.5, 2.2), (0, 13.5, 2.2), 28.5, (1900, 380), [('H', 1), ('T', 1)], 0),
 'faro': ((-2.6, -1.6, 2.1), (-.95, 1.3, 1.45), 42, R9, FORMA[:1], 0), 'morro': ((-4.6, -4.2, 2.5), (-.1, 2.9, 1.8), 34, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.1), (0, 0, 2.1), 130, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.8, -3.6, 7.5), (0, 4.0, 2.2), 34, R9, FORMA[:1], 0), 'cabina': ((-4.4, 2.2, 3.4), (-.4, 4.4, 2.8), 38, R9, FORMA[:1], 0), 'union': ((-8.6, 13.6, 4.4), (0, 22.4, 2.5), 32, R9, FORMA[:3], 0), 'puertas': ((-5.6, 30.8, 2.1), (-1.0, 35.4, 1.6), 32, R9, FORMA[:4], 1), 'bogie': ((-5.2, 3.0, 1.1), (-1.0, 5.9, .7), 38, R9, FORMA[:1], 0), 'tren': ((-36, -30, 11), (0, 34, 0), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_102', dict(DATOS), INFO, [('Tren de catorce', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_102', lambda c: 2.96 if c.motor else 2.942, lambda c: 4.03 if c.t in ('M', 'PE', 'TE') else 3.365)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
