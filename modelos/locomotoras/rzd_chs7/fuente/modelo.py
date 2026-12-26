"""ČS7 (ЧС7) de los ferrocarriles rusos, la 014: datos, textura y piezas propias de una seccion. La locomotora son dos secciones iguales, la segunda girada. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina hacia -Y. Distancias d desde el eje de enganche delantero. Cotas del plano acotado del fabricante; lo demas, de cuatro fotos ajustadas a la vez con esas cotas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas, sello
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, W, D, RR = 17.020, 7.900, 1.600, 1.490, 2.50, .625          # plano: 34,04 m las dos secciones, pivotes 7,90, empate 3,20, ruedas de 1 250, 3,00 m de ancho con los nervios
E1 = 8.560; FIN, FINB = 16.870, 16.410                                   # del enganche al centro de los pivotes; donde acaba la caja arriba y abajo
CLARO, OSC, BLANCO, ROJO, GRIS, TECHO, NEG = '#2f7ca4', '#0b4274', '#dcdcd2', '#c01f25', '#6f8391', '#55524e', '#17181a'
ZB, ZA, ZT = .945, 3.685, 4.455                                          # bajo de la caja, borde del techo y techo
AF = lambda d: 1-.05*np.clip((2.5-d)/1.7, 0, 1); A95 = .95               # los costados de la cabina se cierran 7 cm por lado
KF = m.arco([(W, ZB), (W, 3.88), (1.485, 3.93), (1.44, 4.10), (1.25, 4.31), (.95, 4.415), (0, ZT)], [0, 0, .06, .3, .4, .8, 0], 4)
K = [(W, ZB), (W, ZA), (W-.012, 3.70), (W-.02, 3.80), (1.335, 4.43), (1.28, 4.448), (0, ZT)]
# ================= FRENTE =================
AL, DE = [ZB-.8, ZB, 1.80, 1.86, 2.90, 2.96, 3.87, 3.95, 4.05, 4.15, 4.24, 4.32, 4.38, 4.42, 4.445, ZT], [1.61, 1.0, .362, .350, .350, .372, .835, .862, .908, .98, 1.08, 1.22, 1.38, 1.57, 1.80, 2.10]
sm = lambda a, c, e: (a+c+np.sqrt((a-c)**2+e*e))/2
xc = lambda z: np.interp(z, [3.87, ZT], [1.263, .72])
def fondo(x, z):
    """testero plano que se quiebra a la altura de los faros y de las lunas, y los costados achaflanados; por encima de las lunas, la boveda"""
    x, z = np.abs(np.asarray(x, float)), np.asarray(z, float); a = np.interp(z, AL, DE); k = np.clip((z-3.87)/.45, 0, 1); return sm(a, a+(2.03-1.25*k)*(x-xc(z)), .05+.35*k)-.004
VID = m.arco([(.6, 3.12), (1.203, 3.12), (1.203, 3.81), (.118, 3.81), (.118, 3.12), (.6, 3.12)], [0, .07, .07, .07, .07, 0], 4)[:-1]
ld = lambda q: [('l', *v) for v in q]
LAT1 = ld(m.arco([(1.35, 3.11), (1.535, 3.11), (1.535, 3.79), (1.405, 3.79), (1.300, 3.70), (1.045, 3.11), (1.35, 3.11)], [0, .02, .02, .05, .10, .04, 0], 4)[:-1])
LAT2 = ld([(1.60, 3.11), (2.115, 3.11), (2.115, 3.79), (1.60, 3.79)])
esc = lambda ax, pts: np.interp(ax, *zip(*pts))
S7, S7L, SN, S2 = sello('ЧС7-014', .148, 'Sans-Bold', .80), sello('ЧС7-014', .125, 'Sans-Bold', .85), sello('12020285', .155, 'Sans-Regular', .82), sello('1', .16, 'Sans-Regular')
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def pinta(X, D_, Z, A):
    ax = np.abs(X)*A95; r = lambda c: m.rgb(c); lat = aa(D_-.815)
    rt, rb, wb = esc(ax, [(0, 2.52), (.43, 2.52), (.745, 2.91), (2, 2.91)]), esc(ax, [(0, 2.33), (.475, 2.33), (.87, 2.722), (2, 2.722)]), esc(ax, [(0, 2.117), (.60, 2.117), (.87, 2.403), (2, 2.403)])
    c = np.broadcast_to(r(OSC), X.shape+(3,)).copy(); c = m.mix(c, r(BLANCO), aa(Z-wb)); c = m.mix(c, r(ROJO), aa(Z-rb)*(1-lat)); c = m.mix(c, r(CLARO), aa(Z-np.where(D_ > .815, rb, rt))); c = m.mix(c, r(TECHO), aa(Z-3.872))
    fr = D_ < .6; lado_ = np.where(X > 0, 1, -1)*(D_ > 1.2); c = m.mix(c, r('#c3c9cb'), S7(X*A95-.03, Z-2.01)*fr)
    u = np.where(X > 0, D_, -D_); q = lambda f, d, z: f(u-np.where(X > 0, d, -d), Z-z)*(lado_ != 0)
    c = m.mix(c, r('#5f686d'), q(S7L, 1.78, 2.575)); c = m.mix(c, r('#dfe3e2'), q(SN, 1.85, 1.175)); c = m.mix(c, r('#dfe3e2'), q(S2, 2.36, 3.16))
    for zz in np.arange(2.170, 2.90, .1348): c = c*(1-.16*(np.abs(Z-zz+.022) < .006)*(D_ > .92)*(D_ < 2.44))[..., None]
    return c.astype(np.float32), np.where(Z > 3.872, .62, .42).astype(np.float32), None
FR = m.Frente(KF, D, fondo, radio=((.03, .06), (.03, .08)), regiones=dict(luna=VID, lat1=LAT1, lat2=LAT2), aristas=[[(0, 1.80), (1.263, 1.80)], [(0, 3.872), (1.263, 3.872), ('l', 1.45, 3.872), ('l', 2.0, 3.872), ('l', D, 3.872)], [(1.263, ZB), (1.263, 1.80), (1.263, 2.92), (1.263, 3.872)]], guia=[[(0, z), (1.0, z)] for z in (1.86, 2.90, 2.96, 3.95, 4.02, 4.10, 4.17, 4.24, 4.30, 4.35, 4.40)]+[[(x, 1.86), (x, 3.86)] for x in (1.225, 1.30, 1.38)]+[[(1.263, z), ('l', 1.2, z), ('l', D, z)] for z in (2.403, 2.722)], pintura=pinta, relieve=[([('l', 2.47, 1.0), ('l', 2.47, 3.86)], False, 2)], zc=2.9, paso=.10)
# ================= TEXTURA =================
NER = 1.361+.1348*np.arange(18)                                          # los nervios del costado
DIA = lambda d: ((13.48, 3.73), (12.98, ZA-.95), (13.61, 3.44), (13.13, 2.403))
def lado(A, i):
    A.rect(D-.1, FIN+.1, ZB-.1, ZA+.1, OSC, r=.42); A.poli([(D-.1, 2.722), (12.975, 2.722), (13.46, ZA+.02), (D-.1, ZA+.02)], CLARO, r=.42)
    A.poli([(D-.1, 2.403), (13.13, 2.403), (13.60, 3.44), (FIN+.1, 3.44), (FIN+.1, ZA+.02), (13.46, ZA+.02), (12.975, 2.722), (D-.1, 2.722)], BLANCO, r=.42); A.rect(3.93, FINB+.02, 1.224, 1.457, '#97283a', r=.45)
    A.rect(13.33, 13.53, 2.50, 2.66, '#b04a56'); A.linea([(D, 1.215), (FINB, 1.215)], 2, -.7)
    for z in NER: A.linea([(3.93, z-.022), (FIN, z-.022)], 1, -.5)
    for d in (5.9, 10.45, 14.25): A.linea([(d, 1.2), (d, ZA)], 1, -.5)
    for d in (3.05, 3.86): A.linea([(d, 1.02), (d, 3.62)], 2, -.6)
    for d in (7.2, 9.4, 11.5, 15.3): A.rect(d-.03, d+.03, 1.09, 1.12, '#c9ccc8')
    for d in np.arange(4.3, FIN, .83): A.chorro(d-.12, d+.12, 3.60, .7, .16)
    for d in (4.87, 7.40, 9.95, 12.18, 15.11): A.chorro(d-.36, d+.36, 2.91, .8, .16)
def techo(A):
    for d in (3.2, 5.82, 6.45, 10.1, 11.2, 14.2): A.linea([(d, 0), (d, -2.2)], 2, -.7)
    A.rect(D, FIN, -2.3, -1.31, GRIS); A.rect(D, FIN, -1.31, 0, '#5f5a52'); A.rect(D, 6.3, -1.0, 0, '#574c44')
ROT = {'bandera': (.68, .34, '#d8dbd8', 260, lambda im, D_, e: (D_.rectangle((0, im.size[1]*.36, im.size[0], im.size[1]*.68), fill=(38, 92, 150)), D_.rectangle((0, im.size[1]*.68, im.size[0], im.size[1]), fill=(190, 38, 42)))),
       'aviso': (.80, .20, '#f0261c', 120, lambda im, D_, e: D_.rectangle((0, 0, im.size[0], 2), fill=(190, 40, 30))), 'placa': (.50, .20, '#8d9294', 340, lineas(('ŠKODA  ПЛЬЗЕНЬ', 'ЧССР 1983'), '#2a2c2e', .66, 'Sans-Bold', ('#4a4d4f', 3)))}
H = h.Hoja('T_RZD_ChS7', AQUI+'/salida', L, (.90, 3.78), dict(caja=(OSC, .42, .05), claro=(CLARO, .42, .05), blanco_c=(BLANCO, .42, 0), rojo_c=(ROJO, .42, 0), techo=(TECHO, .65, .1), gris_t=(GRIS, .5, .2), marco_g=('#98a3aa', .45, .3), malla=('#3d362b', .8, .1), naranja=('#e5432f', .5, 0), negro_b=(NEG, .6, .05), bogie=('#37352f', .75, .1), bajos=('#2a2825', .78, .1), cofre=('#4a4843', .7, .1), arena=('#565a5a', .6, .1), aro=('#8f9698', .4, .6), junta=('#20262b', .6, 0), inox=('#b4b9ba', .3, .8), rojo_f=('#a02020', .4, 0), panto=('#8e2630', .5, .2), interior=('#a9b3ac', .7, 0), dep=('#77828a', .5, .3), oxido=('#55463a', .8, .1), enganche=('#3b3027', .75, .3), estrella=('#a51f26', .35, .1)), 'caja', lado, techo, semitecho=2.16, c_techo='techo', frentes=dict(cara=(FR, 300)), rotulos=ROT, mugre=1.0, mugre_techo=1.4)
m.preparar(H); pt.preparar(m)
VEN = ((4.444, 5.294), (6.965, 7.840), (9.524, 10.385), (11.765, 12.598), (14.68, 15.544))
def huecos(i): return [ventana(a, c, 2.925, 3.400, .08, clase='ciega', marco='junta', ancho=.026, alto=.010, hondo=.008) for a, c in VEN]+[lambda lv, z=z: Hueco(m.rr((3.27, z), (3.65, z+.18), .05 if lv < 2 else 0, m.rejas(lv)), clase='nicho', marco='caja', ancho=.018, alto=.010, hondo=.13, col='negro_b', borde='bajos') for z in (1.06, 1.42)]
CAJA = m.Cuerpo(K, D, FIN, 3.692, [(D, ZB), (FINB, ZB), (FINB, 1.83), (FIN, 1.83)], [huecos(0), huecos(1)], tapas=('gris_t', False))
# ================= CAJA =================
FE = lambda z: float(np.interp(z, AL, DE))
def morro(o, i):
    if i: return
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; B = V((0, -o.E1, 0)); en = lambda x, z, k=0.: FR.en(x/A95, z, k)+B; q_ = 1/A95
    mc = dict(marco='claro', ancho=.050, hondo=.014, alto=.016); ml = dict(marco='junta', ancho=.018, hondo=.010, alto=.006)
    m.pon_frente(o, FR, dict(luna=mc, lat1=ml, lat2=dict(ml, ancho=.03)), 'cara', 0, 2.9); m.cabina(o, 1.02, 2.44, 1.95, w=1.42, zc=3.86, dt=.05, kt=.92)
    side = [(-1, 2.3), (-1, 1.6), -1.30, -1.263, -.6, .6, 1.263, 1.30, (1, 1.6), (1, 2.3)]; p.cinta(o, FR, 0, side, 3.862, 3.892, .030, 'techo')
    # ---- viga de los avisos y centro donde va el enganche
    P.prism([(y(.61), ZB), (y(.61), 1.335), (y(FE(1.335)+.03), 1.335), (y(1.02), ZB)], 'x', -1.165*q_, 1.165*q_, 'caja', 0); P.box((-1.05, y(.64), .80), (1.05, y(2.3), ZB+.002), 'bajos', 0)
    P.prism([(-.62, .95), (-.45, .82), (.45, .82), (.62, .95)], 'y', y(.632), y(.608), 'caja', 0); P.box((-.64*q_, y(.605), 1.325), (.64*q_, y(.64), 1.345), 'caja', 0) if d2 else None
    for s in (1, -1): p.rotulo(P, 'aviso', V((s*.737*q_, y(.606), 1.187)), V((q_, 0, 0)), (0, 0, 1), (0, -1, 0))
    with o.recto(): p.sa3(P, y(.61), y(0), 1.055, 'enganche')
    p.r_frente(o, FR, 'bandera', 0, 1.585, 0)
    # ---- faros, molduras y estrella
    for s in (1, -1):
        for x, le in ((1.011, 'optroja'), (.711, '$faro')): p.faro(o, en(s*x, 2.005), (0, -1, 0), .098, .010, 'aro', 'aro', le)
    # faro alto: caja que sale de la boveda, con el cristal inclinado
    f0, f1, g0, g1 = (.93, 4.085), (1.085, 4.385), .245*q_, .215*q_; n = V((0, -(f1[1]-f0[1]), f1[0]-f0[0])).normalized(); q = [V((-g0, y(f0[0]), f0[1])), V((g0, y(f0[0]), f0[1])), V((g1, y(f1[0]), f1[1])), V((-g1, y(f1[0]), f1[1]))]; a0, a1 = y(1.32), y(2.0)
    tp = [V((g1*1.03, y(1.09), 4.445)), V((-g1*1.03, y(1.09), 4.445))]; tr = [V((g1*.9, a1, 4.435)), V((-g1*.9, a1, 4.435))]; m.lamina(P, [q[3], q[2], tp[0], tp[1]], 'techo', n); m.lamina(P, [tp[1], tp[0], tr[0], tr[1]], 'techo', (0, 0, 1))
    for s in (1, -1): k = 0 if s < 0 else 1; m.lamina(P, [q[0 if k == 0 else 1], q[3 if k == 0 else 2], tp[1 if k == 0 else 0], tr[1 if k == 0 else 0], V((s*g0*1.15, a0, 4.15))], 'techo', (s, 0, 0))
    m.lamina(P, [q[0], q[1], V((g0*1.12, y(1.0), 3.99)), V((-g0*1.12, y(1.0), 3.99))][::1], 'techo', n); m.lamina(o.G if d2 else P, [v+n*.004 for v in q], '$cristal' if d2 else 'vidrio', n)
    if d2:
        ct = sum(q, V())/4; ho = [ct+(v-ct)*.93 for v in q]; hd = [v-n*.10 for v in ho]; m.lamina(P, hd, 'junta', n); [P.viga(q[j]+n*.006, q[(j+1) % 4]+n*.006, .022, .016, n, 'junta', 0) for j in range(4)]; P.lathe(ct-n*.095, n, [(0, .0), (.07, .012), (.115, .05), (.125, .085), (.110, .085), (.0, .02)], 18 if d1 else 10, 'inox', False); P.lathe(ct-n*.07, n, [(.03, 0), (.03, .04), (0, .06)], 8, '$faro')
    p.baranda(o, FR, 0, (-1.20, .82), 2.965, .030, .013, 'gris_t'); d2 and p.baranda(o, FR, 0, (-.95, .95), 1.805, .035, .012, 'gris_t', (-.5, 0, .5))
    if not d2: return
    P.tube([en(-1.172, 2.965, .03), en(-1.172, 2.4, .035), en(-1.172, 1.84, .035), en(-1.172, 1.80, .0)], .012, 6 if d1 else 4, 'gris_t', bend=.02)
    c = en(0, 2.545, .004); est = [V((r*sin(pi*k/5), 0, r*cos(pi*k/5))) for k, r in ((k, .135 if k % 2 == 0 else .056) for k in range(10))]
    for k in range(10): a, e = c+est[k], c+est[(k+1) % 10]; m.lamina(P, [a, e, c+V((0, -.035, 0))], 'estrella', V((0, -1, 0))+(est[k]+est[(k+1) % 10])*2)
    for s in (1, -1):
        P.tube([en(s*1.13, 1.42, 0), en(s*1.13, 1.42, .06), en(s*.78, 1.42, .06), en(s*.78, 1.42, 0)], .012, 6 if d1 else 4, 'caja', bend=.02); P.tube([(s*1.12*q_, y(.61), 1.02), (s*1.12*q_, y(.55), 1.02), (s*.78*q_, y(.55), 1.02), (s*.78*q_, y(.61), 1.02)], .012, 6 if d1 else 4, 'caja', bend=.02)
        k = s*.625+.15; p.limpia(o, FR, 0, (k, 3.075), (k-.36, 3.27), .52, -62, e=.034)
        # ---- mangueras de freno, tomas y su barra de desenganche
        P.cyl((s*.42, y(.63), 1.00), (s*.42, y(.50), .98), .030, 8, 'rojo_f'); P.tube([(s*.42, y(.52), .99), (s*.42, y(.40), .93), (s*.44, y(.40), .55), (s*.40, y(.50), .40), (s*.34, y(.60), .50)], .025, 7 if d1 else 5, 'goma', bend=.12)
        P.tube([(s*1.02, y(.72), .93), (s*1.03, y(.60), .84), (s*1.03, y(.56), .55), (s*.96, y(.64), .42), (s*.86, y(.70), .60)], .022, 7 if d1 else 5, 'goma', bend=.12); P.box((s*1.02-.05, y(.80), .80), (s*1.02+.05, y(.66), .93), 'rojo_f' if s > 0 else 'cofre', .01 if d1 else 0)
        P.box((s*.72-.10, y(.95), .68), (s*.72+.10, y(.70), .92), 'bajos', .01 if d1 else 0)
        S = lambda d, z, k=0.: FR.ed(s, d, z, k)+B
        # ---- nervios y rejilla del costado de la cabina, espejo
        for k, z in enumerate(2.170+.1348*np.arange(6)):
            if d1: P.loft([[S(d, z-.020, -.004), S(d, z-.007, .012), S(d, z+.007, .012), S(d, z+.020, -.004)] for d in (.94, 1.2, 2.43)], 'caja' if z < 2.40 else 'blanco_c' if z < 2.72 else 'claro')
        r = m.rr((1.20, 1.36), (2.13, 1.94), .02, 2); m.marco(P, r, S, 0, .030, -.004, .012, 'caja')
        if d1:
            for z in (1.49, 1.65, 1.81): P.loft([[S(d, z-.018, -.002), S(d, z-.006, .012), S(d, z+.006, .012), S(d, z+.018, -.002)] for d in (1.28, 1.67, 2.05)], 'caja')
        P.box(S(1.545, 3.09, -.01), S(1.592, 3.82, .016), 'junta', 0); a = S(1.30, 3.40, 0); w = V((s, 0, 0)); P.tube([S(1.28, 3.62, 0), a+w*.20+V((0, -.02, .16))], .009, 5, 'negro_b'); P.tube([S(1.26, 3.30, 0), a+w*.20+V((0, -.02, -.06))], .009, 5, 'negro_b'); P.box(a+V((s*.10-.02*s, -.045, -.12)), a+V((s*.29, -.005, .20)), 'negro_b', .02 if d1 else 0); m.lamina(P, [a+V((s*x, -.003, z)) for x, z in ((.10, -.10), (.27, -.10), (.27, .18), (.10, .18))], 'inox', (0, 1, 0))
        P.tube([S(2.30, 3.955, .0), S(2.30, 3.955, .035), S(1.55, 3.955, .035), S(1.55, 3.955, 0)], .010, 5, 'techo', bend=.02) if d1 else None
def quita(o):
    """quitapiedras: dos aletas que bajan de la caja y el frente inclinado, con el canto negro"""
    P, y = o.P, o.Y; X = lambda d: (1.10+(d-.75)*.295)/A95; f = lambda z: float(np.interp(z, [.12, .86], [.76, 1.10])); q = lambda s, v, k=0.: [V((s*(X(d)-k), y(d), z)) for d, z in v]
    for s in (1, -1):
        for v in ([(f(.86), .86), (1.79, .86), (1.79, .74), (1.53, .60), (f(.58), .58)], [(f(.58), .58), (1.53, .60), (1.33, .52), (1.32, .34), (f(.34), .34)], [(f(.34), .34), (1.32, .34), (.98, .12), (f(.12), .12)]):
            m.lamina(P, q(s, v), 'claro', (s, -.3, 0)); o.d2 and m.lamina(P, q(s, v, .015), 'bajos', (-s, .3, 0))
        P.box((s*1.05, y(1.75), .80), (s*1.44, y(1.12), .95), 'bajos', 0)
    for z1, z0, c in ((.62, .27, 'claro'), (.27, .12, 'negro_b')):
        v = [V((s*X(f(z)), y(f(z)), z)) for s, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))]; m.lamina(P, v, c, (0, -1, .4)); o.d2 and m.lamina(P, [a+V((0, .02, 0)) for a in v], 'bajos', (0, 1, -.4))
    if o.d2: P.box((-1.0, y(.93), .60), (1.0, y(1.02), .66), 'bajos', 0); [P.viga((s*.6, y(.90), .50), (s*.6, y(1.4), .92), .05, .05, (s, 0, 0), 'bajos', 0) for s in (1, -1)]
def nervios(o):
    """nervios del costado; llevan el color de la chapa que tienen debajo, que sale de la misma textura"""
    C = o.C; pr = [(-.020, .001, -.6), (-.008, .012, -.35), (.008, .012, .35), (.020, .001, .6)]
    for i, s in enumerate((1, -1)):
        for z in NER:
            q = [3.93]+([v for a, c in VEN for v in (a-.05, c+.05)] if 2.88 < z < 3.45 else [])+[FINB-.02 if z < 1.84 else FIN-.02]
            for d0, d1 in zip(q[::2], q[1::2]):
                for (z0, x0, n0), (z1, x1, n1) in zip(pr, pr[1:]):
                    v = [(d0, z0, x0, n0), (d1, z0, x0, n0), (d1, z1, x1, n1), (d0, z1, x1, n1)]; C.cara([(s*(W+x), o.Y(d), z+a) for d, a, x, _ in v], [V((s, 0, n)).normalized() for *_, n in v], [H.uv_lado(d, z+a, i) for d, a, *_ in v])
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    if d2: nervios(o)
    for s in (1, -1):
        S = p.S_(o, s); X = (s, 0, 0)
        # ---- puerta con sus pasamanos, estribos y escalerilla
        p.puerta(o, s, 3.455, .70, 1.86, 3.60, None, None, .03, 'junta', False, umbral=None); P.box(S(2.96, 3.60, -.02), S(3.95, 3.655, .055), 'techo', 0)
        if d2:
            for d in (3.045, 3.865): P.box(S(d-.022, 1.02, -.01), S(d+.022, 3.60, .010), 'junta', 0); P.tube([S(d, 3.34, 0), S(d, 3.32, .060), S(d, 1.30, .060), S(d, 1.24, .0)], .017, 8 if d1 else 4, 'inox', bend=.03)
            m.marco(P, m.rr((3.17, 1.87), (3.74, 2.21), .02, 2), S, 0, .010, -.003, .004, 'junta'); P.tube([S(3.24, 2.10, 0), S(3.24, 2.10, .035), S(3.24, 2.02, .035)], .010, 6, 'inox') if d1 else None
            p.estribo(P, s, Y(3.62), Y(3.18), (.36, .66), 1.10, 1.38, 'bogie', None, .95)
        for d in (4.30, 13.2):
            if d2: P.lathe(S(d, 1.055, 0), X, [(.062, 0), (.062, .055), (.050, .065), (0, .066)], 14 if d1 else 8, 'gris_t')
        # ---- filtros inclinados del techo: dos bandejas de seis paneles
        q = lambda d, t, k=0.: V((s*(1.482-.145*t+.976*k), Y(d), 3.815+.665*t+.218*k)); N = V((s*.976, 0, .218))
        for a, c in ((3.23, 5.80), (11.28, 14.15)):
            P.loft([[q(d, -.02, -.02), q(d, 0, .035), q(d, 1, .035), q(d, 1.02, -.10), q(d, .9, -.25)] for d in (a, c)], 'gris_t'); n = 3; g = (c-a)/n
            for j in range(n):
                for e in (0, 1): u0, u1 = a+g*j+.05+e*(g-.07)/2, a+g*j+.02+(e+1)*(g-.07)/2; m.lamina(P, [q(u0, .10, .037), q(u1, .10, .037), q(u1, .93, .037), q(u0, .93, .037)], 'malla', N)
                if d2: P.viga(q(a+g*j+.015, .03, .040), q(a+g*j+.015, .97, .040), .035, .020, N, 'marco_g', 0)
            if d2: P.viga(q(c-.015, .03, .040), q(c-.015, .97, .040), .035, .020, N, 'marco_g', 0); P.viga(q(a, .045, .040), q(c, .045, .040), .05, .020, N, 'marco_g', 0); P.viga(q(a, .96, .040), q(c, .96, .040), .035, .020, N, 'marco_g', 0)
        # ---- chapa lisa del final, con cuatro nervios y su rejilla
        ql = lambda d, t, k=0.: V((s*(1.470-.135*t+.976*k), Y(d), 3.80+.63*t+.218*k)); m.lamina(P, [ql(14.22, .02, .006), ql(FIN, .02, .006), ql(FIN, .97, .006), ql(14.22, .97, .006)], 'gris_t', N)
        if d2: [P.viga(ql(15.0 if d1 else 14.9, t, .008), ql(FIN-.05, t, .008), .03, .012, N, 'marco_g', 0) for t in (.2, .4, .6, .8)]; [m.lamina(P, [ql(14.45, t, .008), ql(14.68, t, .008), ql(14.68, t+.05, .008), ql(14.45, t+.05, .008)], 'negro_b', N) for t in np.linspace(.12, .84, 9)] if d1 else None
        # ---- caseta de las resistencias de freno: dos bocas de lamas por costado
        r = lambda d, t, k=0.: V((s*(1.488-.200*t+.976*k), Y(d), 3.80+.915*t+.218*k)); N = V((s*.976, 0, .218))
        for a, c in ((6.70, 8.12), (8.42, 9.90)):
            m.lamina(P, [r(a, .10, .004), r(c, .10, .004), r(c, .93, .004), r(a, .93, .004)], 'negro', N)
            if d2:
                for t in np.linspace(.16, .88, 9 if d1 else 4): P.viga(r(a, t, .014), r(c, t, .014), .013 if d1 else .03, .012, N, 'gris_t', 0)
                for d in (a+(c-a)/3, a+(c-a)*2/3): d1 and P.viga(r(d, .10, .010), r(d, .93, .010), .016, .010, N, 'gris_t', 0)
                for d in (a, c): P.viga(r(d, .06, .008), r(d, .97, .008), .040, .026, N, 'gris_t', 0)
                for t in (.085, .945): P.viga(r(a, t, .008), r(c, t, .008), .045, .026, N, 'gris_t', 0)
    # ---- caseta: seccion que sube sobre la del techo, con los testeros en rampa
    sec = lambda k: [(1.470+.018*k, 3.80), (1.335-.047*k, 4.43+.285*k), (1.20-.12*k, 4.45+.415*k), (0, 4.455+.44*k)]; ani = lambda d, k: [V((x, Y(d), z)) for x, z in sec(k)]+[V((-x, Y(d), z)) for x, z in sec(k)[::-1][1:]]
    P.loft([ani(6.12, 0), ani(6.52, 1), ani(10.06, 1), ani(10.46, 0)], 'gris_t')
    if d2:
        for a, c in ((6.75, 8.15), (8.35, 9.8)): [P.box((s*.12, Y(a), 4.885), (s*.92, Y(c), 4.910), 'techo', .006 if d1 else 0) for s in (1, -1)]
    # ---- bajo el bastidor
    P.box((-1.36, Y(2.3), .80), (1.36, Y(FINB-.02), ZB+.001), 'bajos', 0); p.cofre(P, (-1.34, Y(7.78), .44), (1.34, Y(9.28), .93), 'cofre', (.56, .68, .80)); P.box((-.9, Y(6.9), .55), (.9, Y(7.7), .92), 'bajos', 0); P.box((-.9, Y(9.36), .55), (.9, Y(10.1), .92), 'bajos', 0)
    if d2: [P.box(p.S_(o, s)(14.95, .985, -.02), p.S_(o, s)(15.5, 1.10, .006), 'cofre', 0) for s in (1, -1)]
def fuelle(o):
    """union con la otra seccion: medio fuelle, la placa que tapa el hueco del enganche y el enganche corto"""
    P, Y = o.P, o.Y; k = [(1.44, 1.83), (1.44, 3.66), (1.42, 3.80), (1.29, 4.38), (1.24, 4.40), (0, 4.405)]; q = k+[(-x, z) for x, z in k[::-1][1:]]; a, c = Y(FIN-.03), Y(L)
    for (x0, z0), (x1, z1) in zip(q, q[1:]): m.lamina(P, [(x0, a, z0), (x0, c, z0), (x1, c, z1), (x1, a, z1)], 'caja', (z1-z0, 0, x0-x1))
    kk = [(x, z) for x, z in K if z > 1.83]; kk = [(W, 1.83)]+kk; m.lamina(P, [(x, Y(FIN), z) for x, z in kk]+[(-x, Y(FIN), z) for x, z in kk[::-1] if x > 0], 'caja', (0, 1, 0)); m.lamina(P, [(-1.44, a, 1.83), (1.44, a, 1.83), (1.44, c, 1.83), (-1.44, c, 1.83)], 'bajos', (0, 0, -1))
    P.box((-.12, Y(FINB), .96), (.12, Y(L-.02), 1.15), 'hierro', 0)
    for s in (1, -1): P.prism([(Y(FINB+.03), 1.84), (Y(L-.02), 1.84), (Y(L-.02), 1.02), (Y(L-.10), 1.02), (Y(FINB+.10), 1.55)], 'x', *b.par(s*1.40, s*1.42), 'caja', 0)
def equipo(o):
    """techo: caperuza de los muelles del pantografo, linea de alta tension sobre aisladores y los dos depositos de aire"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; c = V((0, Y(4.255), 4.74)); n = 14 if d1 else 8; R = (.165, .125)
    P.loft([[c+V((x, R[0]*k*cos(t), R[1]*k*sin(t))) for t in np.linspace(0, 2*pi, n, endpoint=False)] for x, k in ((-.96, .25), (-.90, .70), (-.74, .94), (-.5, 1), (.5, 1), (.74, .94), (.90, .70), (.96, .25))], 'panto'); P.box((-.5, Y(4.255)-.05, 4.44), (.5, Y(4.255)+.05, 4.66), 'panto', 0)
    for x in (.31, -.31):
        for a in (15.20, 15.94): p.deposito(P, (x, Y(a), 4.90), (x, Y(a+.70), 4.90), .285, 'dep', 20, 2)
    for s in (1, -1): P.viga((s*.30, Y(15.42), 5.205), (s*.30, Y(16.45), 5.205), .62, .012, (s*.22, 0, 1), 'dep', 0) if d2 else None
    if not d2: return
    P.box((-.62, Y(15.30), 4.50), (.62, Y(15.40), 4.63), 'cofre', 0); P.box((-.62, Y(16.40), 4.50), (.62, Y(16.50), 4.63), 'cofre', 0); [P.box((s*.55, Y(15.0), 4.46), (s*.60, Y(16.6), 4.52), 'cofre', 0) for s in (1, -1)]; P.box((.72, Y(16.15), 4.455), (1.02, Y(16.6), 4.60), 'cofre', .01 if d1 else 0)
    for x, d, z in ((.10, 6.75, 4.91), (.10, 8.5, 4.91), (.10, 9.85, 4.91), (.10, 11.35, 4.455), (.10, 12.48, 4.455), (.10, 13.65, 4.455), (.55, 14.15, 4.455), (.80, 14.63, 4.455), (.80, 16.3, 4.455)): p.aislador(P, x, Y(d), z, .15, .055, 3)
    for x, d in ((.25, 6.08), (.5, 6.08), (-.25, 6.08), (-.5, 6.08)): p.aislador(P, x, Y(d), 4.455, .20, .06, 3)
    p.cable(P, [(.10, Y(6.70), 5.07), (.10, Y(9.9), 5.07), (.10, Y(10.45), 4.72), (.10, Y(11.3), 4.62), (.10, Y(13.7), 4.62), (.55, Y(14.15), 4.63), (.80, Y(14.63), 4.62), (.80, Y(16.9), 4.62)], .014, 'cobre'); P.box((-.6, Y(6.10), 4.655), (.6, Y(6.06), 4.68), 'cobre', 0); p.cable(P, [(.25, Y(6.08), 4.68), (.15, Y(6.3), 4.95), (.10, Y(6.72), 5.07)], .012, 'cobre'); p.cable(P, [(-.4, Y(6.08), 4.69), (-.45, Y(5.6), 4.80), (-.5, Y(5.0), 4.76)], .012, 'cobre')
    for d in (2.75, 5.95, 10.7, 14.18): [P.tube([(s*.98, Y(d)-.06, 4.44), (s*.98, Y(d)-.06, 4.50), (s*.98, Y(d)+.06, 4.50), (s*.98, Y(d)+.06, 4.44)], .009, 5, 'techo') for s in (1, -1)] if d1 else None
    p.bocina(P, .95, Y(2.95), 4.45, .42, .07); p.bocina(P, 1.12, Y(2.95), 4.45, .32, .06)
# ================= BOGIE =================
def bogie(P):
    """bogie Skoda: cajas redondas con un muelle a cada lado y su amortiguador, y en medio, bajo el apoyo de la caja, dos muelles grandes con otro amortiguador; el bastidor va por dentro"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; r = RR; e_ = EMP; par = b.par
    for s in (1, -1):
        X = (s, 0, 0); g = par(s*.93, s*1.04)
        P.prism([(-2.42, .84), (-2.42, .96), (2.42, .96), (2.42, .84), (1.05, .84), (.72, .62), (.62, .24), (-.62, .24), (-.72, .62), (-1.05, .84)], 'x', *g, 'bogie', bv) if P.lv else [P.prism(q, 'x', *g, 'bogie', bv) for q in ([(-2.42, .84), (-1.0, .84), (-1.0, .96), (-2.42, .96)], [(1.0, .84), (2.42, .84), (2.42, .96), (1.0, .96)], [(-1.02, .84), (-.60, .22), (-.50, .22), (-.50, .40), (-.78, .96), (-1.02, .96)], [(.60, .22), (1.02, .84), (1.02, .96), (.78, .96), (.50, .40), (.50, .22)], [(-.52, .22), (.52, .22), (.52, .34), (-.52, .34)])]
        for y in (-e_, e_):
            P.lathe((s*.90, y, r), X, [(.20, 0), (.20, .16), (.235, .165), (.235, .225), (.19, .235), (.175, .29), (0, .30)] if d2 else [(.22, 0), (.20, .29), (0, .30)], 24 if d1 else 12, 'cofre')
            if d1: [P.bolt((s*1.125, y+.205*cos(a), r+.205*sin(a)), X, .014, 'bogie') for a in np.linspace(0, 2*pi, 8, endpoint=False)+.2]
            P.prism([(y-.46, .60), (y-.20, .50), (y+.20, .50), (y+.46, .60), (y+.46, .70), (y-.46, .70)], 'x', *par(s*.96, s*1.10), 'bogie', bv)
            for e in (1, -1):
                if d2: b.muelle(P, s*1.03, y+e*.335, .72, .93, .105, .024, 3, 'bogie', platos=False); P.box((s*.93, y+e*.335-.12, .69), (s*1.14, y+e*.335+.12, .72), 'bogie', 0)
                if d1: P.tube([(s*1.12, y+e*.50, .92), (s*1.12, y+e*.50, .52)], .012, 5, 'hierro'); P.box((s*1.09, y+e*.50-.03, .50), (s*1.15, y+e*.50+.03, .66), 'bogie', .008)
            if d2: q = 1 if y > 0 else -1; b.amortiguador(P, (s*1.20, y-q*.26, .40), (s*1.18, y-q*.26, .94), .045, 'cofre'); P.box((s*1.05, y-q*.26-.05, .36), (s*1.22, y-q*.26+.05, .46), 'bogie', bv)
        # ---- apoyo de la caja con sus dos muelles y el amortiguador
        P.box((s*1.0, -.44, .70), (s*1.40, .44, .93), 'arena', .015 if d1 else 0); P.box((s*.98, -.50, .22), (s*1.36, .50, .28), 'bogie', bv)
        for e in (1, -1): b.muelle(P, s*1.18, e*.26, .29, .70, .145, .032, 4, 'cofre', platos=False) if d2 else P.cyl((s*1.18, e*.26, .28), (s*1.18, e*.26, .70), .16, 6, 'cofre')
        if d2: b.amortiguador(P, (s*1.33, 0, .26), (s*1.33, 0, .72), .05, 'cofre'); d1 and [P.bolt((s*1.40, y, z), X, .018, 'cofre') for y in (-.34, 0, .34) for z in (.76, .87)]
        # ---- timoneria del freno, arena y tubos
        if d2:
            P.tube([(s*1.02, -2.30, .34), (s*1.02, 2.30, .34)], .018, 6 if d1 else 4, 'hierro')
            for y in (-e_, e_):
                for e in (1, -1): P.viga((s*1.0, y+e*.80, .92), (s*1.0, y+e*.72, .30), .06, .03, X, 'bogie', 0)
            for y in (-2.33, 2.33): P.tube([(s*1.0, y, .90), (s*1.05, y, .55), (s*.86, y-.05*np.sign(y), .18)], .022, 6 if d1 else 4, 'hierro', bend=.08)
            if d1: P.tube([(s*1.12, -1.15, .94), (s*1.24, -1.12, .78), (s*1.24, -.95, .45), (s*1.12, -.72, .40), (s*1.0, -.66, .60)], .020, 7, 'goma', bend=.12); P.tube([(s*1.12, 1.0, .94), (s*1.2, .98, .7), (s*1.1, .80, .5)], .018, 6, 'goma', bend=.10)
    b.traviesas(P, (-2.36, 2.36), .66, .94, .95, .06); b.traviesas(P, (0,), .30, .80, .95, .30); P.cyl((0, 0, .6), (0, 0, .95), .25, 16, 'hierro'); b.zapatas(P, (-e_, e_), r); b.motores(P, (-e_, e_), r, (1, -1), .36)
PANT = pt.Rombo(ab=.55, l1=1.27, l2=1.55, za=.38, w0=.62, w1=.70, w2=.42, col='panto', base=.80, ais=.20, plegado=5, rais=.075, tubo=1.25)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, morro, (0,)); quita(o); costados(o); equipo(o); fuelle(o)
E = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('RZD_ChS7', 'modelos/locomotoras/rzd_chs7', AQUI+'/salida', H, L, W, ZT, BO, dibuja, pantos=[NS(tipo=PANT, d=4.255, z=ZT-.005, giro=False, alzado=True)], ze=1.055, E1=E1, E2=L-E1, afila=AF, ancho_total=3.60, W_cornisa=1.496, maximo=(85000, 26000, 6000), doble=True)
DATOS = dict(id='rzd_chs7', nombre='RZD ЧС7 (ČS7)', tipo='electrica', potencia_kw=6160, esfuerzo_arranque_kn=320.2, velocidad_max_kmh=180, masa_t=172, longitud_m=2*L, distancia_pivotes_m=PIV, radio_rueda_m=RR, secciones=[dict(centro_m=round(E1-L, 3), girado=False), dict(centro_m=round(L-E1, 3), girado=True)], longitud_seccion_m=L, precio_compra=2400000, alquiler_mensual=36000, mantenimiento_km=3.9, notas='')
VISTAS = m.vistas_de(L, {'o_lateral': ((-60, L-E1, 2.62), (0, L-E1, 2.62), 2*L+.9, (2400, 420)), 'o_planta': ((0, L-E1, 40), (0, L-E1, 0), 2*L+.9, (2400, 380))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/rzd_chs7', DATOS, VISTAS, 200)
