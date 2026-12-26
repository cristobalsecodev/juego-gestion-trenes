"""NS serie 1100 (la 1110 con el «morro de choque», gris y amarilla): datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de una foto de costado de la 1134, una de frente de la 1119 y otra de tres cuartos de la 1153, ajustando las tres camaras a la vez con las cotas publicadas (error medio de 2 px, unos 2 cm)."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
from shapely.geometry import LineString
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, W, D, RR = 14.110, 6.00, 1.475, 1.390, 1.86, .625           # publicado: longitud con los morros, empate 2,95, rueda de 1 250; pivotes, los de la BB 8100 de la SNCF
GRIS, AMAR, TECHO, NEG = '#36404a', '#e3a90c', '#3b4043', '#17181a'
ZB, ZN, ZM, ZT = 1.18, 1.30, 2.545, 3.69                                 # bajo de la caja; bajo del morro; donde el morro deja ver la caja; techo
RK = m.arco([(W+.018, 3.270), (1.345, 3.375), (1.16, 3.53), (.56, 3.655), (0, ZT)], [0, .10, .16, .9, 0], 3)[1:]
K = [(W, ZB), (W, 3.250), (W+.018, 3.270)]+RK
# ================= FRENTE =================
AL, DE = [2.0, 3.250, 3.270, 3.300, 3.44, 3.70], [1.108, 1.108, 1.086, 1.095, 1.155, 1.30]
fondo = lambda x, z: np.interp(z, AL, DE)+.072*np.abs(np.asarray(x, float))
VID = m.arco([(.5, 2.700), (.965, 2.700), (.965, 3.215), (.055, 3.215), (.055, 2.700), (.5, 2.700)], [0, .06, .10, .012, .012, 0], 4)[:-1]
sm = lambda a, c, e: (a+c+np.sqrt((a-c)**2+e*e))/2
zf = lambda x: 2.365-.045*x                                              # el pliegue del morro, a dos aguas
xc = lambda z: 1.247-.025*(z-ZN)                                         # la esquina de delante
def planos(x, z):
    fr = .740-.165*(z-1.319); a = np.where(z < 2.12, fr, np.where(z < zf(x), .608+.149*(z-2.12)/(zf(x)-2.12), .757+(z-zf(x))*(1.36+.46*x)+4.*np.clip(x-1.2, 0, None)**2)); return a, fr+4.2*(x-xc(z))
def fondo_m(x, z):
    """morro de choque: testero vertical, dos faldones inclinados y los costados achaflanados hasta la caja"""
    x, z = np.abs(np.asarray(x, float)), np.asarray(z, float); return sm(*planos(x, z), .03)-.004
def esquina(z): x = np.linspace(1.0, W, 400); a, c = planos(x, np.full(400, z)); return float(x[np.argmin(np.abs(a-c))])
EZ = [ZN, 1.7, 2.12, 2.20, 2.28, 2.33, 2.40, 2.47, 2.53]; ESQ = [(esquina(z), z) for z in EZ]
KM = [(W, ZN), (W, ZM), (1.2, 2.60), (0, 2.66)]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); c = m.mix(c, m.rgb(TECHO), aa(Z-3.262)); s = np.clip((Z-3.40)/.25, 0, 1)*.5; return m.mix(c, m.rgb('#5a4a3c'), (s*np.clip(.5+.5*np.sin(X*9)*np.sin(X*23+1), 0, 1)).astype(np.float32)), np.full(X.shape, .5, np.float32), None
def pinta_m(X, D_, Z, A):
    q = np.maximum(np.abs(D_-.9)-.871, np.abs(Z-1.921)-.556); k = np.hypot(np.maximum(np.abs(D_-.9)-.811, 0), np.maximum(np.abs(Z-1.918)-.559, 0))-.06; c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); lat = D_ > 1.45; c = m.mix(c, m.rgb(AMAR), np.where(lat, aa(-k), 1.).astype(np.float32))
    s = np.clip((1.62-Z)/.34, 0, 1)**1.6*.45*(D_ < .9)+.5*np.exp(-((np.abs(X)-.60)/.10)**2-((Z-1.44)/.14)**2)*(D_ < .9); return m.mix(c, m.rgb('#2e2820'), s.astype(np.float32)), np.full(X.shape, .42, np.float32), None
FR = m.Frente(K[:0]+[(W, ZM)]+K[1:], D, fondo, radio=((.30, .36), (.25, .50)), regiones=dict(luna=VID), aristas=[[(0, z), (1.09, z), ('l', 1.45, z), ('l', D, z)] for z in (3.250, 3.270)], pintura=pinta, zc=3.0, paso=.095)
FM = m.Frente(KM, D, fondo_m, radio=((.02, .05), (.03, .08)), aristas=[[(0, 2.12), (ESQ[2][0], 2.12)], [(0, zf(0)), (esquina(zf(1.22)), zf(1.22))], ESQ], guia=[[(x+k, z) for x, z in ESQ if x+k < W-.03] for k in (-.04, -.018, .012, .030)], pintura=pinta_m, zc=1.95, paso=.13)
# ================= TEXTURA =================
def enlace():
    """emblema de los ferrocarriles neerlandeses: dos flechas que se enlazan. Trazos en metros respecto a su centro"""
    e = .0043; T = [((424, 332), (466, 286), (536, 286), (586, 331), (700, 331)), ((688, 332), (644, 379), (566, 379), (516, 334), (412, 334)), ((416, 326), (484, 397)), ((696, 338), (624, 268))]
    from shapely.geometry import box; return [LineString([((x-556)*e, (332-y)*e) for x, y in q]).buffer(.037, cap_style='flat', join_style='mitre').intersection(box(-.62, -.247, .62, .247)) for q in T]
def lado(A, i):
    e = 1 if i == 0 else -1; r = m.arco([(L/2, 2.547), (L-2.629, 2.547), (L-2.629, 3.225), (2.629, 3.225), (2.629, 2.547), (L/2, 2.547)], [0, .07, .07, .07, .07, 0], 5)[:-1]; A.poli(r, AMAR, r=.42)
    for c in (3.655, L-3.655):
        for g in enlace(): A.poli([(c+e*x, 2.886+z) for x, z in g.exterior.coords[:-1]], '#1d1c1a', r=.45)
    if i: A.c = A.c[:, ::-1].copy()
    h_ = L/2; A.texto(h_, 1.585, '1110', .50, '#e4e4de', b='Sans-Bold', an=.94, centro=True)
    if i: A.c = A.c[:, ::-1].copy()
    A.rect(2.66, L-2.66, 1.541, 1.549, '#8d969a')
    for d in (1.905, 2.60, L-1.905, L-2.60): A.linea([(d, ZB), (d, 3.24)], 2, -.7)
    A.linea([(D, 3.247), (L-D, 3.247)], 2, -.8); A.linea([(2.60, 1.52), (L-2.60, 1.52)], 1, -.3)
    for d in (1.55+.2, L-1.55-.2, 4.75, 8.4): A.rect(d-.05, d+.05, 1.195, 1.235, '#d9d9d2')
    for d, z in ((5.3, 1.24), (6.4, 1.24), (7.0, 1.24), (9.6, 1.24)): A.rect(d-.02, d+.02, z-.02, z+.02, '#b9bdbd')
    for d in (4.953, 6.352, L-6.352, L-4.953): A.chorro(d-.16, d+.16, 2.64, .9, .22)
    for d in np.arange(3.0, L-2.9, .74): A.chorro(d-.10, d+.10, 3.24, .5, .16)
def techo(A):
    for d in (2.20, 5.2, 8.9, L-2.20): A.linea([(d, 0), (d, -1.5)], 3, -.9)
    A.rect(1.8, L-1.8, -.70, 0, '#46423d')
    for d in (3.3, L-3.3): A.rect(d-1.0, d+1.0, -.6, 0, '#524537')
def banda(im, D_, e): D_.rectangle((0, 0, im.size[0], im.size[1]), fill=(232, 232, 226))
ROT = {'num': (.42, .18, AMAR, 420, letrero('1110', '#1b1a17', .86, .97, 'Sans-Bold')), 'tara': (.46, .27, GRIS, 420, lineas(('Alsthom 1951   83 t', 'Rem.gew. R  92 t', 'P 68 t   135 km/h', 'rev. TB  12-88'), '#c9cccb', .70, 'Sans-Regular')), 'placa': (.30, .15, '#6d6a62', 420, lineas(('ALSTHOM', 'BELFORT 1951'), '#d5d2c6', .62, 'Sans-Bold', ('#3a3834', 3)))}
H = h.Hoja('T_NS_1100', AQUI+'/salida', L, (1.14, 3.42), dict(caja=(GRIS, .45, .05), techo=(TECHO, .65, .1), amarillo=(AMAR, .42, 0), negro_b=(NEG, .6, .05), bogie=('#38352f', .75, .1), bajos=('#2a2825', .78, .1), cofre=('#474540', .7, .1), arena=('#42464a', .6, .1), escala=('#77787a', .5, .4), aro=('#c4c6c0', .35, .6), faro_n=('#1f2022', .4, .4), junta=('#262b30', .6, 0), inox=('#a9adae', .3, .8), cromo=('#8f9294', .3, .8), rojo_f=('#a02020', .4, 0), panto=('#3f3d3a', .55, .4), interior=('#8f9a94', .7, 0), oxido=('#55463a', .8, .1)), 'caja', lado, techo, semitecho=1.72, c_techo='techo', frentes=dict(cara=(FR, 290), morro=(FM, 300)), rotulos=ROT, mugre=1.15, mugre_techo=1.5)
m.preparar(H); pt.preparar(m)
redonda = lambda d, z, r=.200: lambda lv: Hueco([(d+r*cos(2*pi*k/n), z+r*sin(2*pi*k/n)) for n in ((26, 14, 8)[lv],) for k in range(n)], clase='ciega', marco='aro', ancho=.046, alto=.022, hondo=.022)
def huecos(i): return [ventana(*sorted((f(2.010), f(2.432))), 2.384, 3.145, .05, marco='junta', ancho=.022) for f in (lambda d: d, lambda d: L-d)]+[redonda(d, 2.889) for d in (4.953, 6.352, L-6.352, L-4.953)]
CAJA = m.Cuerpo(K, D, L-D, 3.262, None, [huecos(0), huecos(1)], forros=((D, 2.75, 1.9, 3.2), (L-2.75, L-D, 1.9, 3.2)))
# ================= EXTREMOS =================
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; B = V((0, -o.E1, 0)); em = lambda x, z, k=0.: FM.en(x, z, k)+B; ec = lambda x, z, k=0.: FR.en(x, z, k)+B
    m.pon_frente(o, FR, dict(luna=dict(marco='junta', ancho=.042, hondo=.012, alto=.012)), 'cara', 0, 2.6); m.pon_frente(o, FM, {}, 'morro', 0); m.cabina(o, 1.36, 2.74, 1.84, w=1.32, zc=3.45, dt=.02, kt=.93)
    p.r_frente(o, FM, 'num', 0, 1.795, 0); xs = [(-1, D-.03), (-1, 1.4), -1.24, 1.24, (1, 1.4), (1, D-.03)]; p.cinta(o, FM, 0, xs, ZN-.001, 1.328, .030, 'escala')
    # ---- traviesa, topes y enganche
    P.box((-1.24, y(.64), .87), (1.24, y(.76), 1.20), 'bajos', .012 if d1 else 0); P.box((-1.30, y(.76), .95), (1.30, y(D+.4), 1.29), 'bajos', 0); P.box((-W+.004, y(1.40), ZB), (W-.004, y(D), ZN+.002), 'caja', 0)
    for s in (1, -1): p.tope(P, s*.875, y(.64), y(0), 1.04, .212, 'cofre', ancho=.24, base=.17, cesta=.115, plato='negro_b')
    p.husillo(P, y(.64), 1.02, 'hierro'); d2 and P.box((-.24, y(.60), .93), (.24, y(.65), 1.12), 'negro_b', .008 if d1 else 0)
    for s in (1, -1): P.prism([(y(1.14), .12), (y(1.20), .12), (y(1.24), .98), (y(1.10), .98)], 'x', *b.par(s*.70, s*.84), 'bajos', 0)
    P.box((-1.20, y(1.15), .34), (1.20, y(1.21), .41), 'bajos', 0)
    # ---- areneros de las esquinas
    for s in (1, -1): b.arenero(P, s, y(1.80), y(1.25), .64, .95, 1.02, 1.375, 'arena', None, corte=.4); d2 and P.tube([(s*1.18, y(1.52), .66), (s*1.18, y(1.52), .50), (s*1.0, y(1.75), .34)], .022, 6 if d1 else 4, 'hierro', bend=.06)
    # ---- faros
    for s in (1, -1): p.faro(o, em(s*.638, 1.725), (0, -1, 0), .098, .095, 'faro_n', 'amarillo'); c = ec(s*.874, 3.413); p.faro(o, V((c.x, c.y-.004, c.z)), (0, -1, .0), .066, .050, 'faro_n', 'techo')
    c = em(0, 2.28); c.y = y(.60); P.cyl(V((0, y(.475), 2.292)), V((0, y(.98), 2.292)), .155, (24, 12, 8)[o.lv], 'amarillo'); p.faro(o, V((0, y(.475), 2.292)), (0, -1, 0), .105, .02, 'faro_n', 'faro_n')
    if not d2: return
    # ---- mangueras: dos llaves amarillas a cada lado
    for s in (1, -1):
        P.box((s*.60-.12, y(.70), 1.04), (s*.60+.12, y(.665), 1.31), 'cofre', 0)
        for k in (-.062, .062): x = s*.60+k; q = em(x, 1.375); P.cyl(q+V((0, .02, 0)), q+V((0, -.10, .0)), .024, 10, 'cofre'); P.tube([q+V((0, -.08, 0)), (x, y(.50), 1.33), (x, y(.52), 1.12)], .020, 7 if d1 else 5, 'amarillo', bend=.06); P.tube([(x, y(.52), 1.13), (x+k*.3, y(.47), .86), (x+k*.6, y(.50), .52)], .021, 7 if d1 else 5, 'goma', bend=.12); P.tube([q+V((0, -.05, .01)), q+V((0, -.06, .13))], .007, 5, 'rojo_f')
        P.tube([(s*1.12, y(.70), 1.02), (s*1.14, y(.50), .90), (s*1.12, y(.48), .45), (s*.98, y(.52), .30), (s*.86, y(.62), .46)], .022, 7 if d1 else 5, 'goma', bend=.13)
    # ---- barandillas amarillas del morro
    zr = lambda x: 2.435-.045*abs(x)
    for s in (1, -1):
        q = [em(s*x, zr(x), .055) for x in np.linspace(.15, 1.10, 5)]; P.tube([em(s*.15, zr(.15), 0), *q, em(s*1.10, zr(1.10), 0)], .010, 6 if d1 else 4, 'amarillo', bend=.02); P.tube([V((s*1.335, y(1.40), 2.60)), V((s*1.30, y(1.32), 2.635)), V((s*1.17, y(.93), 2.52)), em(s*1.155, 2.40, 0)], .012, 6 if d1 else 4, 'amarillo', bend=.03)
        a = y(1.43); P.tube([V((s*(W-.02), a, 3.05)), V((s*(W+.055), a-.03, 3.05)), V((s*(W+.055), a-.03, 2.76)), V((s*(W-.02), a, 2.76))], .010, 6 if d1 else 4, 'negro_b', bend=.02)
        for d in (1.70,): P.tube([(s*1.10, y(d), 3.55), (s*1.17, y(d), 3.66), (s*1.17, y(d+.24), 3.66), (s*1.10, y(d+.24), 3.55)], .010, 5, 'negro_b', bend=.03) if d1 else None
    for a, c in (((-.62, 3.305), (-.95, 2.91)), ((.42, 3.305), (.70, 2.89))): p.limpia(o, FR, 0, a, c, .36, 14 if a[0] < 0 else -14, e=.030)
    P.box((-.045, ec(0, 2.97).y-.020, 2.66), (.045, ec(0, 2.97).y+.01, 3.245), 'junta', 0)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        S = p.S_(o, s); X = (s, 0, 0)
        for e in (0, 1):
            f = (lambda d: L-d) if e else (lambda d: d); sg = -1 if e else 1
            p.puerta(o, s, f(2.225), .60, 1.24, 3.215, None, None, .05, 'junta', True, umbral=None, sentido=sg)
            if d2:
                a, c = sorted((f(1.95), f(2.50))); P.box(S(a, 1.585, 0), S(c, 1.612, .012), 'inox', 0)
                for d in (1.885, 2.575): P.tube([S(f(d), 2.90, -.002), S(f(d), 2.88, .065), S(f(d), 1.22, .065), S(f(d), 1.10, .03), S(f(d), 1.08, -.06)], .015, 7 if d1 else 4, 'negro_b', bend=.05)
                for k in (Y(f(1.97)), Y(f(2.48))): P.tube([(s*1.30, k, 1.17), (s*1.345, k, 1.06), (s*1.345, k, .50)], .017, 6 if d1 else 4, 'negro_b', bend=.05)
                a, c = sorted((Y(f(1.95)), Y(f(2.50)))); [P.box((s*1.18, a, z), (s*1.375, c, z+.022), 'escala', 0) for z in (.50, 1.00)]
        r = lambda k, d, z: p.r_lado(o, s, k, d if s < 0 else L-d, z); d2 and r('tara', 3.02, 1.37)
        if d2: p.placa(o, 'placa', V((s*(W+.001), Y(L-3.1 if s < 0 else 3.1), 1.36)), (0, s, 0), (0, 0, 1), X, .008, 'cofre', .004)
        # ---- areneros del centro y calderines
        for a, c in ((6.31, 6.86), (L-6.86, L-6.31)): b.arenero(P, s, Y(a), Y(c), .60, .97, 1.02, 1.375, 'arena', None, corte=.4)
        # ---- galeria de ventilacion a lo largo del borde del techo, con sus tablas
        a, c = Y(2.18), Y(L-2.18); q = lambda x, z, k: [(s*x, a+k, z), (s*x, c-k, z)]
        P.loft([[V(v) for v in (q(x, z, k)[j] for x, z, k in ((.80, 3.56, 0), (1.165, 3.50, 0), (1.165, 3.640, .10), (.80, 3.660, .10)))] for j in (0, 1)], 'negro_b'); P.box((s*.76, a+.10, 3.640), (s*1.205, c-.10, 3.662), 'techo', 0)
        if d2:
            [P.box((s*1.15, Y(d)-.010, 3.49), (s*1.200, Y(d)+.010, 3.645), 'escala', 0) for d in np.arange(2.45, L-2.4, .765)]
            for a, c in ((2.77, 5.36), (L-5.36, L-2.77)): P.box((s*.80, Y(a), 3.690), (s*1.12, Y(c), 3.712), 'techo', 0); [P.box((s*.84, Y(d)-.02, 3.66), (s*1.08, Y(d)+.02, 3.692), 'cofre', 0) for d in np.linspace(a+.1, c-.1, 5)]
    P.box((-1.30, Y(D+.3), 1.06), (1.30, Y(L-D-.3), 1.178), 'bajos', 0); P.box((-.90, Y(6.35), .50), (.90, Y(L-6.35), 1.10), 'bajos', .02 if d1 else 0)
def equipo(o):
    """techo: capota de la ventilacion con sus bocas laterales, aisladores y barra de alta tension"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; n = (7, 4, 2)[o.lv]; za = lambda k: [(.60*k, 3.66), (.60*k, 3.66+.20*k), *[(.60*k*cos(t), 3.66+.20*k+.20*k*sin(t)) for t in np.linspace(0, pi/2, n+1)[1:]]]
    def arco_(d, k): q = za(k); return [V((x, Y(d), z)) for x, z in q]+[V((-x, Y(d), z)) for x, z in q[::-1][1:]]
    P.loft([arco_(d, k) for d, k in ((5.28, .30), (5.45, .72), (5.75, .95), (6.1, 1.0), (8.45, 1.0), (8.72, .92), (8.80, .62))], 'techo')
    if d2:
        for s in (1, -1):
            m.lamina(P, [(s*.604, Y(6.15), 3.70), (s*.604, Y(8.42), 3.70), (s*.604, Y(8.42), 3.87), (s*.604, Y(6.15), 3.87)], 'negro_b', (s, 0, 0)); [P.prism([(Y(d), 3.68), (Y(d)+.05, 3.68), (Y(d)+.05, 3.88), (Y(d), 3.88)], 'x', *b.par(s*.60, s*.68), 'techo', 0) for d in np.linspace(6.13, 8.40, 7)]; P.box((s*.60, Y(6.12), 3.87), (s*.70, Y(8.46), 3.89), 'techo', 0)
            for d in (5.80, 6.16, 7.14, 8.12, 9.05): p.aislador(P, s*.98, Y(d), 3.66 if 5.4 < d < 8.7 else 3.71, .13, .085, 2)
            p.cable(P, [(s*.98, Y(5.80), 3.80), (s*.98, Y(9.05), 3.84)], .016, 'cobre')
        for d in (2.62, L-2.62): P.prism([(Y(d)-.10, 3.68), (Y(d)+.10, 3.68), (Y(d)+.03, 3.98), (Y(d)-.03, 3.98)], 'x', -.06, .06, 'techo', 0)
        p.cable(P, [(.98, Y(5.80), 3.80), (.80, Y(5.3), 3.86), (.55, Y(4.4), 4.0)], .014, 'cobre'); p.cable(P, [(-.98, Y(9.05), 3.84), (-.80, Y(9.3), 3.90), (-.55, Y(L-4.4), 4.0)], .014, 'cobre'); p.silbato(P, .42, Y(1.82), 3.64); p.silbato(P, -.42, Y(L-1.82), 3.64)
def bogie(P):
    """bogie Alsthom: bastidor de chapa cerrado, cajas con bielas entre dos muelles, balancin bajo cada caja y la ballesta grande en medio, colgada de dos tacos de goma"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; r = RR; par = b.par; e_ = EMP
    for s in (1, -1):
        X = (s, 0, 0); g = par(s*.95, s*1.05)
        for q in ([(-1.10, .47), (1.10, .47), (1.10, .97), (-1.10, .97)], [(-2.02, .80), (-1.05, .80), (-1.05, .97), (-2.02, .97)], [(1.05, .80), (2.02, .80), (2.02, .97), (1.05, .97)], [(-2.16, .60), (-1.86, .50), (-1.86, .97), (-2.16, .97)], [(1.86, .50), (2.16, .60), (2.16, .97), (1.86, .97)]): P.prism(q, 'x', *g, 'bogie', bv)
        for y in (-e_, e_):
            b.caja_grasa(P, s, y, r, 1.0, .24, .170, 'bogie', 'cofre', ancho=.17, alto=.20, pernos=8)
            P.prism([(y-.46, .38), (y-.38, .26), (y+.38, .26), (y+.46, .38), (y+.36, .40), (y-.36, .40)], 'x', *par(s*1.02, s*1.12), 'bogie', bv)
            for e in (1, -1):
                if d2: b.muelle(P, s*1.075, y+e*.275, .41, .80, .082, .022, 5, 'bogie', platos=False); P.box((s*1.0, y+e*.275-.09, .785), (s*1.16, y+e*.275+.09, .81), 'bogie', 0)
                P.box((s*1.0, y+e*.47-.07, .36), (s*1.14, y+e*.47+.07, .50), 'bogie', bv); d1 and P.lathe((s*1.14, y+e*.47, .43), X, [(.055, 0), (.055, .03), (.035, .035), (.03, .06), (0, .06)], 8, 'cofre')
        # ---- ballesta central, piramidal, con su brida y sus colgantes
        n = 9 if d1 else 4 if d2 else 2
        for j in range(n): l = .72*(1-j*.86/n); P.box((s*1.06, -l, .61+j*.155/n), (s*1.17, l, .61+(j+.86)*.155/n), 'cofre', 0)
        P.box((s*1.05, -.055, .57), (s*1.19, .055, .98), 'bogie', bv)
        if d2:
            P.lathe((s*1.19, 0, .90), X, [(.06, 0), (.06, .02), (.03, .025), (.03, .05), (0, .05)], 10, 'cofre'); m.marco(P, m.rr((-.42, .50), (.02, .60), .03, 2), lambda a, z, k=0.: V((s*(1.05+k), a, z)), 0, .018, -.004, .008, 'bogie')
            for e in (1, -1): k = e*.70; P.cyl((s*1.115, k, .52), (s*1.115, k, .98), .017, 8, 'acero'); P.box((s*1.06, k-.06, .545), (s*1.17, k+.06, .605), 'bogie', bv); P.lathe((s*1.115, k, .93), (0, 0, 1), [(.10, 0), (.115, .02), (.10, .04), (.115, .06), (.10, .085)], 14 if d1 else 8, 'goma'); P.prism([(k-.12, .925), (k+.12, .925), (k+e*.0, .80)] if e > 0 else [(k-.12, .925), (k+.12, .925), (k, .80)], 'x', *par(s*1.03, s*1.08), 'bogie', 0)
            for e in (1, -1): P.viga((s*1.0, e*.30, .48), (s*1.0, e*.42, .28), .05, .02, X, 'bogie', 0); P.viga((s*1.0, e*.42, .28), (s*1.0, e*.95, .28), .03, .03, X, 'bogie', 0)
            P.cyl((s*.98, -.26, .36), (s*.98, .20, .36), .085, 14 if d1 else 8, 'bogie', bev=.012 if d1 else 0)
    b.traviesas(P, (-2.08, 2.08), .66, .94, .95, .06); b.traviesas(P, (0,), .46, .92, .95, .22); P.cyl((0, 0, .6), (0, 0, 1.08), .28, 18, 'hierro'); b.zapatas(P, (-e_, e_), r); b.motores(P, (-e_, e_), r, (1, -1), .36)
PANT = pt.Rombo(ab=.55, l1=1.42, l2=1.66, za=.36, w0=.56, w1=.62, w2=.36, col='panto', base=.98, ais=.17, plegado=4, rais=.12, tubo=1.3)
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo(o)
E = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('NS_1100', 'modelos/locomotoras/ns_1100', AQUI+'/salida', H, L, W, ZT, BO, dibuja, pantos=[NS(tipo=PANT, d=3.30, z=3.69, giro=False, alzado=True), NS(tipo=PANT, d=L-3.30, z=3.69, giro=True, alzado=False)], ze=1.02, W_cornisa=W+.018)
DATOS = dict(id='ns_1100', nombre='NS serie 1100', tipo='electrica', potencia_kw=2030, esfuerzo_arranque_kn=152, velocidad_max_kmh=135, masa_t=83, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=950000, alquiler_mensual=14500, mantenimiento_km=1.9, notas='Locomotora neerlandesa: sesenta unidades que Alsthom construyó en Belfort de 1950 a 1956, hermanas de las BB 8100 francesas. El modelo es la 1110 en su último estado, gris y amarilla, con los «morros de choque» que se les añadieron a finales de los setenta para proteger al maquinista. Publicado: 14,11 m con los morros, 83 t, 2 030 kW, 152 kN, ruedas de 1 250 mm y 135 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/ns_1100', DATOS, VISTAS, 150)
