"""AVE serie 103 (Siemens Velaro E): coche extremo E e intermedios R, S, C y T. Datos, textura y piezas propias; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_103', carpeta='modelos/unidades/renfe_103', sal=SAL)
LE, LI, PIV, D = 25.675, 24.775, 17.375, 6.30; EI = LI/2; EE = LE-EI     # publicadas; del centro a la junta y a la punta; largo del morro
MO, GR, PL = '#7d1a55', '#8d9196', '#7f95a8'
SEC_ = [(1.10, .30), (1.30, .42), (1.42, .66), (1.46, .90), (1.475, 1.10), (1.368, 3.0), (1.29, 3.18), (1.17, 3.37), (.98, 3.55), (.72, 3.71), (.40, 3.83), (0, 3.89)]
def sec(lv): return SEC_ if lv == 0 else [SEC_[i] for i in ((0, 2, 3, 4, 5, 7, 8, 9, 10, 11) if lv == 1 else (0, 3, 4, 5, 7, 9, 11))]
# ================= MORRO =================
z_ = lambda *p: [('z', d, z) for d, z in p]; x_ = lambda *p: [('x', d, x) for d, x in p]
ANCHO = [(0, 0), (.04, .34), (.10, .52), (.2, .70), (.35, .85), (.55, .98), (.8, 1.09), (1.1, 1.17), (1.5, 1.25), (2., 1.32), (2.6, 1.38), (3.3, 1.425), (4.1, 1.455), (5., 1.47), (D, 1.475)]
ALTO = [(0, 1.30), (.04, 1.44), (.10, 1.54), (.2, 1.66), (.35, 1.80), (.55, 1.98), (.8, 2.20), (1.1, 2.45), (1.5, 2.74), (2., 3.02), (2.6, 3.30), (3.3, 3.55), (4.1, 3.73), (5., 3.84), (D, 3.89)]
BAJO = [(0, 1.12), (.04, .98), (.10, .86), (.2, .74), (.35, .64), (.55, .57), (.8, .52), (1.1, .49), (1.5, .47), (2.2, .44), (3.2, .34), (D, .30)]; CINTA = [(0, 1.20), (1., 1.14), (3., 1.11), (D, 1.10)]
G0, G1 = 3.38, D
REG = dict(luna=x_((1.40, 0), (1.44, .30), (1.58, .62), (1.85, .86), (2.25, .98), (2.70, .97), (3.10, .82), (3.38, .58), (3.52, .30), (3.56, 0)), salon=z_((2.00, 1.96), (2.20, 2.20), (2.60, 2.42), (3.2, 2.58), (4.0, 2.68), (5.0, 2.72), (6.16, 2.72), (6.16, 1.96)), faro=z_((.27, 1.63), (.50, 1.86), (.71, 2.04), (.95, 1.98), (.76, 1.78), (.60, 1.60)), bogie=[('v', G0, 0)]+z_(*[(d, .95) for d in np.linspace(G0, D, 7)])+[('v', D, 0)])
BANDA = u.PchipInterpolator((0, .40, .78, 1.03, 1.15, 1.175), (.98, 1.04, 1.26, 1.66, 2.25, 3.0))          # d a la que empieza la banda azulada, segun x
def pintura(X, D_, Z, A):
    k = 430; aa = lambda v: np.clip(v*k+.5, 0, 1); c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .26, np.float32); t = np.clip(D_/2.6, 0, 1); t = t*t*(3-2*t)
    q = aa(D_-BANDA(np.clip(X, 0, 1.175)))*aa(1.172-X)*(Z > 1.9); c = mix(c, A.C['plata'], q*np.clip(1-(D_-4.6)/1.2, 0, 1)); c = mix(c, A.C['techo'], q*np.clip((D_-4.6)/1.2, 0, 1))
    c = mix(c, A.C['franja'], np.minimum(aa(Z-1.08-.14*t), aa(1.21+.25*t-Z))); c = mix(c, A.C['gris'], np.minimum(aa(Z-1.275-.255*t), aa(1.31+.28*t-Z))); q = aa(.70-Z)*aa(D_-3.0); c = mix(c, A.C['faldon'], q); return c, r+.25*q
M = u.Morro(D, u.lineas_de(SEC_, D, ANCHO, ALTO, BAJO, CINTA), REG, pintura, [(z_((.30, 1.58), (.62, 1.56), (.95, 1.40), (1.12, 1.15), (1.08, .85), (.90, .60)), False, 4), (z_((1.32, 1.95), (1.75, 1.55), (1.80, 1.1), (1.80, .80)), False, 3), (z_((2.0, .92), (6.2, .92)), False, 4), (z_((2.4, .55), (2.4, .90)), False, 3)])
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
def r_ave(im, D_, e):
    h, w = im.height, im.width; a = h*.46; az = '#3f5f78'; texto(im, 0, h-3, 'A', a*.98, az, an=1.5); texto(im, w*.73, h-3, 'E', a*.98, az, an=1.4); c = w*.53
    for s in (1, -1): poli(im, [(c, h-2), (c+s*w*.07, h-2-a*.25), (c+s*w*.17, h-2-a), (c+s*w*.09, h-2-a)], az); poli(im, [(c, h*.62), (c+s*w*.05, h*.36), (c+s*w*.16, h*.10), (c+s*w*.23, h*.02), (c+s*w*.17, h*.24), (c+s*w*.08, h*.44)], '#2a5590' if s > 0 else '#4f86c0')
    poli(im, [(c, h*.80), (c-w*.03, h*.60), (c+w*.03, h*.60)], '#e2b13a')
txt = lambda t, k=.62, col='#33373b': (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular'))
def r_panel(im, D_, e): D_.rounded_rectangle((0, 0, im.width-1, im.height-1), 8, fill=(18, 20, 24)); texto(im, 8, im.height*.42, 'COCHE 3', im.height*.20, '#d0a040'); texto(im, 8, im.height*.80, 'AVE  MADRID', im.height*.20, '#d0a040')
MAT_ = {'E': '93 71 0-103 017-7', 'R': '93 71 0-103 217-3', 'S': '93 71 0-103 317-1', 'C': '93 71 0-103 417-9', 'T': '93 71 0-103 517-6'}
ROT = {'renfe': (1.30, .51, 'blanco', 380, r_renfe), 'ave': (.64, .30, 'blanco', 420, r_ave), 'renfe2': (.44, .17, 'blanco', 480, r_renfe), 'ave2': (.24, .11, 'blanco', 480, r_ave), 'panel': (.42, .19, 'blanco', 480, r_panel), 'num': (.17, .13, 'blanco', 480, txt('17', .7)), **{'m_'+k: (1.15, .10, 'blanco', 420, txt(v)) for k, v in MAT_.items()}}
A = at.Atlas('T_103', SAL, [(1.22, 1.46, 'franja'), (1.53, 1.59, 'gris'), (0, .70, 'faldon')], ROT, z=(.28, 3.40), limpio=(1.62, 'blanco'), lineas=[(.915, 4, -1.), (.70, 2, -.8)], techo='techo', zonas={'morro': (2700, 1750, lambda A, w, h: M.pinta(A, w, h))},
    pal={'franja': (MO, .28, 0), 'gris': (GR, .32, 0), 'plata': (PL, .30, .3), 'blanco': ('#e8e8e5', .26, 0), 'faldon': ('#54575a', .6, 0), 'techo': ('#9aa1a7', .45, .1), 'azul': ('#15191e', .12, 0), 'asiento': ('#2f4a78', .85, 0), 'asiento1': ('#4b3a35', .7, 0), 'asiento2': ('#5a2f49', .8, 0)})
u.preparar(A); V, lamina, sin, cos, pi, r269 = u.V, u.lamina, u.sin, u.cos, u.pi, u.r269
# ================= PIEZAS PROPIAS =================
def comunes(o):
    """rotulos, registros del faldon, carenados del techo y equipos de debajo"""
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; L = c.L
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); cu = (s*-.0563, 0, 1); R = lambda k, d, z: u.r440.rotulo(P, k, S(d, z, (.0014 if d2 else .008) if z > 1.1 else .006), (0, s, 0), cu, X)
        a = L-3.05 if c.t == 'E' else 3.16; R('renfe', a, 2.42); R('ave', a+.42, 2.02); R('m_'+c.t, L-4.3 if c.t != 'E' else 9.6, 1.08)
        if d2:
            for p in c.pu: R('panel', p[0]+(.80 if p[0] < L/2 else -.80), 2.35)
            a, b = (D, L-.25) if c.t == 'E' else (.25, L-.25)
            for d in np.arange(a+.6, b, 1.35): lamina(P, [S(d-.003, .71, .002), S(d+.003, .71, .002), S(d+.003, .90, .002), S(d-.003, .90, .002)], 'negro', X); P.lathe(S(d+.35, .82, 0), X, [(.016, 0), (.016, .003), (0, .003)], 8, 'negro') if d1 else None
    zr = o.zr
    for d in c.carenas:                                                 # climatizacion: caja baja carenada, con rejilla
        for e, k in ((1, 0),): q = [(-1.0, d-2.4), (-.8, d-3.1), (.8, d-3.1), (1.0, d-2.4), (1.0, d+2.4), (.8, d+3.1), (-.8, d+3.1), (-1.0, d+2.4)]; P.loft([[(x*g, Y(d+(y-d)*g), z) for x, y in q] for z, g in ((3.50, 1.0), (3.80, .97), (3.965, .84), (3.985, .74))], 'techo')
        if d1: [P.box((-.62, Y(d-1.7+.17*k), 3.98), (.62, Y(d-1.7+.17*k+.09), 3.995), 'negro', 0) for k in range(8)]; [P.box((-.62, Y(d+.45+.17*k), 3.98), (.62, Y(d+.45+.17*k+.09), 3.995), 'negro', 0) for k in range(8)]
    if d2: P.box((-1.0, Y(c.fin-.02), .45), (1.0, Y(L-.02), 1.0), 'negro', 0)
def extraE(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; pt = lambda d, x: V(M(*M.param(x_((d, abs(x)))).T)[0]*[1 if x >= 0 else -1, 1, 1])+V((0, -c.E1, 0))
    if not d2: return
    n = V((0, -.80, .60))
    if d1: P.lathe(pt(1.17, 0)-n*.02, n, [(.125, 0), (.125, .026), (.105, .030), (.10, .022), (0, .026)], 22, 'visor'); P.lathe(pt(1.17, 0)-n*.02, n, [(.098, .0), (.098, .028), (0, .032)], 20, '$faro')
    q = lambda x, d, h: pt(d, x)+V((0, -.6, .8))*h; P.cyl(q(.0, 1.36, -.02), q(0, 1.36, .05), .05, 10, 'negro'); P.tube([q(0, 1.36, .05), q(.12, 1.6, .10), q(.10, 1.95, .07)], .016, 6, 'negro', bend=.05); P.tube([q(.18, 1.55, .02), q(.12, 1.95, .035), q(-.02, 2.35, .02)], .011, 5, 'goma')
    P.loft([[(x*(1-k*.04), Y(d+k*.03), z) for x, d in [(-1.12, 2.5), (-1.08, 1.5), (-.90, .95), (-.60, .66), (-.30, .55), (0, .52), (.30, .55), (.60, .66), (.90, .95), (1.08, 1.5), (1.12, 2.5), (1.0, 3.2), (-1.0, 3.2)]] for k, z in ((0, .50), (.6, .24), (1, .18))], 'blanco')          # quitapiedras
    P.cyl((0, Y(.10), .93), (0, Y(.02), .93), .055, 12, 'negro'); P.tube([(0, Y(.08), .93), (0, Y(.01), .93)], .02, 8, 'hierro')
    p, t, r = M.triangulos(.13 if d1 else .26); X3 = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1])
    for s in (1, -1):                                                   # faros: cuenco claro, lamas y tres opticas
        for f, k in zip(t, r):
            if k == 'faro': lamina(P, [V((s*(X3[i][0]-N[i][0]*.09), X3[i][1]-c.E1-N[i][1]*.09, X3[i][2]-N[i][2]*.09)) for i in f], 'mampara', V((s*N[f[0]][0], N[f[0]][1], N[f[0]][2])))
        for d, z, g, k in ((.80, 1.93, .070, '$faro'), (.66, 1.80, .060, '$faro'), (.55, 1.70, .055, 'optroja')): w = M.param(z_((d, z))); a = M(*w.T)[0]; m = M.normal(*w.T)[0]; b = V((s*(a[0]-m[0]*.05), a[1]-c.E1-m[1]*.05, a[2]-m[2]*.05)); P.lathe(b, V((s*m[0]*.6, m[1]-.4, m[2]*.4)).normalized(), [(g+.012, -.04), (g+.012, .008), (g, .010), (0, .018)], 16, k)
        for k in range(6 if d1 else 0):                                 # lamas negras del lado interior
            z = 1.655+.062*k; d = .285+.074*k; w = M.param(z_((d, z), (d+.12, z-.012))); a, b = (M(*w.T)+M.normal(*w.T)*-.004)[:]; P.viga(V((s*a[0], a[1]-c.E1, a[2])), V((s*b[0], b[1]-c.E1, b[2])), .030, .012, V((s*.3, -.8, .5)), 'negro', 0)
        w = M.param(z_((.24, 1.50))); u.r440.rotulo(P, 'num', V((s*(c.x(1.86)+.0015), Y(6.9), 1.86)), (0, s, 0), (s*-.0563, 0, 1), (s, 0, 0))
    a = pt(.40, .02); b = pt(.62, .02); up = (b-a).normalized(); nn = V((1, 0, 0)).cross(up); nn = nn if nn.y < 0 else -nn; m = pt(.50, 0); u.r440.rotulo(P, 'renfe2', m+nn*.007+up*.02, (1, 0, 0), up, nn)
    for k, d0 in enumerate((4.3, 5.4)):                                 # salon tras la cabina: suelo, asientos y mampara de cristal
        for x in (-.95, .42, .96): P.box((x-.25, Y(d0-.24), 1.56), (x+.25, Y(d0+.24), 1.71), 'asiento1', .03 if d1 else 0); P.box((x-.25, Y(d0+.20), 1.68), (x+.25, Y(d0+.31), 2.42), 'asiento1', .03 if d1 else 0); P.box((x-.18, Y(d0+.18), 2.20), (x+.18, Y(d0+.21), 2.40), 'cabecero', 0) if d1 else None
def panto(o):
    comunes(o); P, Y = o.P, o.Y
    if P.lv > 1: return
    d = o.c.pantos[0][0]
    for s in (1, -1): P.box((s*.95, Y(d-1.9), 3.55), (s*1.02, Y(d+2.6), 3.86), 'techo', .02 if P.lv == 0 else 0); [r269.aislador(P, s*.55, Y(k), .20, .06, 3.84, 3) for k in (d+1.7, d+2.4)]
    P.tube([(.55, Y(d+1.7), 4.06), (.55, Y(d+2.4), 4.06), (0, Y(d+3.2), 3.97), (0, Y(o.c.L-.6), 3.94)], .026, 7, 'cable', bend=.1)
# ================= COCHES =================
VZ = (1.98, 2.71); tira = lambda a, b, n, h=.10: [(a+(b-a)*i/n+h/2, a+(b-a)*(i+1)/n-h/2, *VZ) for i in range(n)]; pu = lambda d, g: (d, .50, .90, 2.985, g, (.21, 1.78, 2.74)); W2, W1 = (-1.0, -.53, .53, 1.0), (-.97, .44, .99); X2, X1 = .222, .255
def coche(t, a, b, n, **k):
    d = dict(E1=EI, E2=EI, piv=(-PIV/2, PIV/2), sec=sec, za=1.10, zb=3.0, zt=3.37, ini=.33, fin=LI-.33, radio=.46, emp=2.50, gap=1.66, zgap=.95, zs=1.26, zc=3.45, ze=1.0, int0=.45, r_ven=.09, r_pu=.20, marco='visor', onda=4, corre=1.06, pu=[pu(1.25, 1), pu(LI-1.25, -1)], banda=(a, b, 1.94, 2.75), ven=(tira(a+.03, b-.03, n),)*2, bogie=None, extra=comunes, carenas=[LI/2+5.4])
    d['cortes'] = [2.6, a+(b-a)*(n//3)/n, a+(b-a)*(2*n//3)/n, LI-2.6]; d.update(k); d['bogie'] = lambda P, m=d.get('motor', False): u.bogie(P, 2.50, .46, m); return u.Coche(t, **d)
filas = lambda *q: [(a, b, n, x, c, e, h) for a, b, n, x, c, e, h in q]; vestib = [(2.35, .42, 'mampara'), (LI-2.35, .42, 'mampara')]
CE = [7.4, 10.15+(20.2-10.15)*2/6, 10.15+(20.2-10.15)*4/6, 21.0]
COCHES = [coche('E', 10.15, 20.2, 6, E1=EE, E2=EI, ini=D, fin=LE-.33, motor=True, cabina=True, int0=6.6, pu=[pu(8.10, 1)], banda=(10.15, 20.2, 1.94, 2.75), ven=(tira(10.18, 20.17, 6),)*2, cortes=CE, morro=M, vidrios=dict(luna='hueco', salon='hueco', faro='hueco', bogie='nada'), mando=2.05, zcab=1.45, punta='blanco', extra=extraE, carenas=[LE-5.6], filas=filas((10.3, 20.6, 11, W2, 'asiento', 0, X2)), mamparas=[(9.3, .42, 'mampara'), (20.9, .42, 'mampara')]),
 coche('R', 4.0, 17.0, 7, extra=panto, pantos=[(20.6, 3.62, False, False)], carenas=[7.5], filas=filas((4.1, 19.6, 16, W1, 'asiento2', 0, X1)), mamparas=vestib), coche('S', 4.0, 20.8, 9, motor=True, filas=filas((4.1, 20.7, 17, W1, 'asiento2', 0, X1)), mamparas=vestib),
 coche('C', 9.6, 20.8, 6, mamparas=vestib+[(8.9, .42, 'madera')], muebles=[((-1.33, 9.2, 1.26), (-1.0, 14.6, 3.05), 'inox'), ((-.62, 9.4, 1.26), (-.20, 14.4, 2.30), 'madera'), ((-.68, 9.3, 2.30), (-.12, 14.5, 2.35), 'barra')]+[((s*1.02, a, 2.24), (s*1.34, b, 2.28), 'madera') for s, a, b in ((1, 9.4, 20.4), (-1, 15.4, 20.4))]+[((x-.02, y, 1.26), (x+.02, y+.04, 1.95), 'barra') for x in (.92, -.92) for y in (16.0, 17.4, 18.8)]+[((x-.16, y-.14, 1.95), (x+.16, y+.18, 2.02), 'asiento2') for x in (.92, -.92) for y in (16.0, 17.4, 18.8)]),
 coche('T', 4.0, 20.8, 9, filas=filas((4.1, 20.7, 18, W2, 'asiento', 0, X2)), mamparas=vestib)]
INFO = {'E': ('Coche extremo, motor, con salón tras la cabina', 56, 50), 'R': ('Remolque con pantógrafo', 52, 48), 'S': ('Intermedio motor', 54, 53), 'C': ('Remolque cafetería', 50, 0), 'T': ('Remolque, Turista', 51, 72)}
FORMA = [('E', 0), ('R', 0), ('S', 0), ('C', 0), ('T', 0), ('S', 1), ('R', 1), ('E', 1)]
DATOS = dict(id='renfe_103', nombre='AVE serie 103', tipo='unidad_electrica', servicio=['alta_velocidad'], potencia_kw=8800, esfuerzo_arranque_kn=283, velocidad_max_kmh=350, ancho_variable=False, unidades_acoplables_max=2, notas='Siemens Velaro E. Publicado: 25,675 m los coches extremos y 24,775 los intermedios, 425 t, 8 800 kW, 283 kN y 350 km/h (circula a 300 o 310). Son motores los coches 1, 3, 6 y 8. El reparto de masas y de plazas entre coches es supuesto; el tren real tiene 404. Los coches que hacen de espejo van girados 180°. Solo circula en ancho internacional.')
R9 = (1500, 900); TR = LE*2+LI*6
VISTAS = {'tres_cuartos': ((-8.2, -7.0, 2.2), (-.2, 5.0, 1.9), 34, R9, FORMA[:2], 0), 'morro': ((-4.4, -4.6, 2.3), (-.1, 2.3, 1.95), 36, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.0), (0, 0, 2.0), 135, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.4, -3.4, 7.4), (0, 4.0, 2.2), 34, R9, FORMA[:1], 0), 'o_extremo': ((-60, 12.8, 2.1), (0, 12.8, 2.1), 26.6, (1900, 380), FORMA[:1], 0), 'o_pantografo': ((-60, 12.4, 2.3), (0, 12.4, 2.3), 26, (1900, 400), [('R', 0)], 0), 'o_cafeteria': ((-60, 12.4, 2.1), (0, 12.4, 2.1), 26, (1900, 380), [('C', 0)], 0), 'o_turista': ((-60, 12.4, 2.1), (0, 12.4, 2.1), 26, (1900, 380), [('T', 0)], 0),
 'salon': ((-5.0, 2.2, 2.7), (-.3, 5.6, 2.1), 34, R9, FORMA[:1], 0), 'puertas': ((-5.8, 21.6, 2.2), (-1.0, 26.6, 1.8), 30, R9, FORMA[:2], 1), 'bogie': ((-5.0, 2.6, 1.1), (-1.0, 4.9, .7), 36, R9, FORMA[:1], 0), 'techo': ((-9, 34, 9.5), (0, 47, 3.2), 34, R9, FORMA[:3], 0), 'tren': ((-36, -30, 11), (0, 34, 0), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_103', dict(DATOS), INFO, [('Tren de ocho', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_103', 2.95, 3.89)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
