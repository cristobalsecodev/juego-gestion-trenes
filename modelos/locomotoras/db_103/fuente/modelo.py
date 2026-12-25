"""DB serie 103.1 de caja corta (103 113-7 en crema y rojo): datos, textura y piezas propias. Lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Casi todo esta medido en una foto de costado de la 103 113-7."""
import os, sys, math, numpy as np
from scipy.interpolate import PchipInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, F, W, PIV, EMP, RR = 19.500, .52, 1.545, 9.60, 2.25, .625           # publicado: longitud, anchura, pivotes, paso entre ejes y ruedas
D, ZB, ZL, ZR, ZC = 1.95, .89, 1.19, 1.77, 3.44                         # fin del frente (junta de la cabina); bajo; filete; borde del rojo; arranque del techo
K = [(1.525, ZB), (W, 1.15)]+m.arco([(W, 1.15), (W, 1.95), (1.50, 2.80), (1.435, 3.30), (1.30, 3.62), (.98, 3.79), (.50, 3.85), (0, 3.862)], .55, 4)[1:]
PU = 3.24                                                               # centro de la puerta
CREMA, ROJO = '#dccb9f', '#7a1428'
# ================= FRENTE =================
f0 = PchipInterpolator([.1, .89, 1.2, 1.5, 1.77, 2.11, 2.335, 2.56, 2.857, 3.06, 3.24, 3.425, 3.6, 4.0], [.11, .10, .10, .05, 0, .02, .07, .145, .30, .39, .48, .60, .72, 1.02])
fondo = lambda x, z: f0(np.clip(z, .1, 4.0))+.155*np.abs(x)**2.2
LUNA = m.arco([(.55, 2.935), (.022, 2.93), (.022, 3.22), (.022, 3.485), (.55, 3.475), (.93, 3.44), (.985, 3.18), (1.0, 2.955), (.55, 2.935)], [0, .03, 0, .03, 0, .10, .3, .08, 0], 5)[:-1]
LAT = [('l', d-F, z) for d, z in m.arco([(1.85, 2.90), (1.385, 2.90), (1.53, 3.44), (2.24, 3.44), (2.26, 2.90), (1.85, 2.90)], [0, .10, .13, .09, .09, 0], 5)[:-1]]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def pinta_frente(X, D_, Z, A):
    c = np.broadcast_to(A.C['crema'], X.shape+(3,)).copy(); r = np.full(X.shape, .30, np.float32); R, C = A.C['rojo'], A.C['crema']; c = m.mix(c, R, aa(ZR-Z)); c = m.mix(c, R, aa(Z-1.83)*aa(1.94-Z)*aa(2.36-F-(1.94-Z)*.8-D_, 120)); lat = aa(np.abs(X)-1.28, 90); c = m.mix(c, C, aa(Z-ZL+.016)*aa(ZL+.016-Z)*lat); c = m.mix(c, A.C['techo'], aa(Z-3.74, 6)); return c, r, None
FR = m.Frente(K, D, fondo, radio=((.34, .52), (.31, .72)), regiones=dict(luna=LUNA, lat=LAT), pintura=pinta_frente, paso=.09)
# ================= TEXTURA =================
def lado(A, i):
    A.banda(0, ZR, h.PAL['negro'][0], r=.42); A.banda(0, ZR, ROJO, r=.30); A.banda(ZL-.016, ZL+.016, CREMA); A.banda(ZC+.02, 9, '#d3c39a', r=.38)
    for d in (6.51, L-6.51): A.rect(d-.020, d-.006, ZR, 9, '#24221f'); A.rect(d+.006, d+.020, ZR, 9, '#24221f'); A.linea([(d, ZR), (d, 4)], 3, -1.)
    for d in (F+D+.012, L-F-D-.012): A.linea([(d, ZR), (d, 4)], 5, -1.); A.chorro(d-.02, d+.02, ZR+1.2, 1.1, .12)
    for c in CG: A.chorro(c-.98, c+.98, 2.10, .30, .16); A.chorro(c-.98, c+.98, 2.84, .10, .12)
    for q in (4.65, 5.35, L-4.65, L-5.35):                               # tapas redondas de los amortiguadores
        A.linea([(q+.10*cos(t), 1.46+.10*sin(t)) for t in np.linspace(0, 2*pi, 22)], 1, -.7)
    A.linea([(F+D, ZR-.012), (L-F-D, ZR-.012)], 2, -.8)
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); A.linea([(f(PU+a), z) for a, z in ((-.275, 1.80), (-.275, 2.55), (-.15, 3.36), (-.09, 3.42), (.05, 3.42), (.12, 3.36), (.275, 2.55), (.275, 1.80))], 3, -1.)
def techo(A):
    for d in (6.51, L-6.51): A.rect(d-.020, d-.006, -2, 0, '#24221f'); A.rect(d+.006, d+.020, -2, 0, '#24221f')
    for d in (F+D+.012, L-F-D-.012): A.linea([(d, 0), (d, -2)], 4, -1.)
    for d in (9.75, 4.4, L-4.4): A.linea([(d, 0), (d, -1.9)], 1, -.6)
    A.chorro(2.6, 6.2, 0, 1.4, .30); A.chorro(L-6.2, L-2.6, 0, 1.4, .30)
def emblema(fondo_, tinta):
    def f(im, Dr, e):
        w, t = im.size; q = m.u.atlas.T_(m.rgb(tinta)) if hasattr(m.u, 'atlas') else tuple(int(tinta[i:i+2], 16) for i in (1, 3, 5)); Dr.rounded_rectangle((2, 2, w-3, t-3), int(t*.24), fill=q); Dr.rounded_rectangle((int(t*.13), int(t*.13), w-int(t*.13), t-int(t*.13)), int(t*.15), outline=tuple(int(fondo_[i:i+2], 16) for i in (1, 3, 5)), width=max(3, int(t*.045))); h.texto(im, w/2, t*.71, 'DB', t*.43, fondo_, b='Sans-Bold', an=.98, centro=True)
    return f
def emblema_hueco(tinta):
    def f(im, Dr, e): w, t = im.size; q = tuple(int(tinta[i:i+2], 16) for i in (1, 3, 5)); Dr.rounded_rectangle((3, 3, w-4, t-4), int(t*.24), outline=q, width=int(t*.085)); h.texto(im, w/2, t*.70, 'DB', t*.42, tinta, b='Sans-Bold', an=.98, centro=True)
    return f
T = '#e6d9b4'
ROT = {'dbf': (.60, .42, 'crema', 420, emblema(CREMA, ROJO)), 'db': (.57, .43, 'rojo', 380, emblema_hueco(T)), 'num': (.80, .165, 'rojo', 460, letrero('103 113-7', T, .74, .87)), 'numl': (.70, .115, 'rojo', 460, letrero('103 113-7', T, .80, .90)), 'c1': (.09, .15, 'crema', 460, letrero('1', '#26231f', .86, .92, 'Sans-Regular')), 'c2': (.11, .15, 'crema', 460, letrero('2', '#26231f', .86, .92, 'Sans-Regular')),
    'pesos': (.42, .52, 'rojo', 400, lineas(('KE-GPR·E  mZ', 'R+E160  P2 185 t', 'R     135 t', 'P       90 t', 'G       85 t', 'fest  2 x 13 t'), T, .60)), 'datos': (1.0, .12, 'rojo', 420, lineas(('LüP 19,50 m   114 t   KE-GPR-E mZ', 'REV  LD X   11.05.12'), T, .66)), 'bw': (.42, .12, 'rojo', 420, lineas(('BD Frankfurt (M)', 'Bw Frankfurt (M) 1'), T, .66)), 'dbf_': (.50, .055, 'rojo', 420, letrero('DB Fernverkehr AG', T, .74, .86, 'Sans-Regular'))}
CG = [L/2+2.175*k for k in (-2, -1, 0, 1, 2)]; ZG = ((2.125, 2.725), (2.850, 3.450))
H = h.Hoja('T_DB_103', AQUI+'/salida', L, (.80, 3.56), dict(crema=(CREMA, .30, 0), rojo=(ROJO, .30, 0), techo=('#cfbf96', .42, 0), panto=('#8e2024', .42, .1), bastidor=('#2f2f2f', .7, .1), cofre=('#444545', .6, .2), faldon=('#1f2021', .7, 0), interior=('#a8b0a0', .7, 0), lama=('#b4b6b2', .38, .55), marcor=('#c2c4c0', .35, .6), aislador=('#4a2320', .25, 0), carenado=('#53575a', .5, .1), nichoc=('#b8a87f', .5, 0)), 'crema', lado, techo, frentes=dict(morro=(FR, 300)), rotulos=ROT, mugre=.6, mugre_techo=1.0, polvo='#54493c')
m.preparar(H); lamina, marco, rr = m.lamina, m.marco, m.rr
# ================= CAJA =================
def hueco(c, a, z0, z1, r, hondo, col, mar=None): return lambda lv: Hueco(rr((c-a, z0), (c+a, z1), r if lv == 0 else r*.7 if lv == 1 else 0, 3), 'nicho', mar, .014, .006, hondo, col)
HU = []
for e in (0, 1):
    q = lambda d: L-d if e else d
    HU += [hueco(q(PU), .27, 1.405, 1.545, .065, .14, 'negro', 'rojo'), hueco(q(PU), .26, .985, 1.105, .055, .14, 'negro', 'rojo'), hueco(q(PU-.43), .062, 1.88, 2.80, .02, .055, 'nichoc'), hueco(q(PU+.35), .062, 1.88, 2.80, .02, .055, 'nichoc')]
HU += [(lambda c, z: lambda lv: Hueco(rr((c-.965, z[0]+.02), (c+.965, z[1]-.02), .01 if lv < 2 else 0, 1), 'nicho', 'marcor', .030, .012, .045, 'lama' if lv == 2 else 'reja_o', 'marcor'))(c, z) for c in CG for z in ZG]
CAJA = m.Cuerpo(K, F+D, L-F-D, ZC+.10, None, (HU, HU))
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; m.pon_frente(o, FR, dict(luna=dict(marco='alu', ancho=.030, hondo=.010, alto=.008), lat=dict(marco='alu', ancho=.030, hondo=.010, alto=.008, junta=False)), 'morro', F, 1.9); m.cabina(o, F+.80, 2.95, 1.80, w=1.36, zc=3.46, dt=.45, kt=.88); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, F-o.E1, 0))
    if d2: P.viga(en(0, 2.94, .004), en(0, 3.475, .004), .046, .020, FR.nor(0, 3.2), 'alu', .003)          # montante central
    if d2:
        for s in (1, -1): P.viga((s*(CAJA.x(2.91)+.004), y(1.80), 2.91), (s*(CAJA.x(3.43)+.004), y(1.80), 3.43), .034, .018, (s, 0, .25), 'alu', .002)          # division de la ventanilla
    for s in (1, -1):
        c = en(s*.90, 1.62, 0); n = V((s*.03, -1, .0)); p.faro(o, c+V((0, .02, 0)), n, .088, .10, 'alu', 'rojo')
        if d2: P.loft([[c+V((s*a+cos(t)*g*(1.0), b_, sin(t)*g*k)) for t in np.linspace(0, 2*pi, 14 if d1 else 8, endpoint=False)] for a, b_, g, k in ((0, -.075, .108, 1.), (.02, -.02, .122, 1.), (.12, .06, .115, .92), (.26, .20, .075, .75), (.36, .34, .02, .5))], 'rojo')          # carenado del faro
        p.limpia(o, FR, F, (s*.36, 2.80), (s*.60, 3.06), .50, s*-52, e=.026)
    p.faro(o, en(0, 2.70, -.02), (0, -1, .16), .100, .055, 'alu', 'crema'); p.r_frente(o, FR, 'dbf', 0, 2.225, F, n=(8, 5)); p.placa(o, 'num', en(0, 1.62, .004), (1, 0, 0), (0, .02, 1), (0, -1, .02), .010, 'rojo', .02)
    if d2:
        P.box(en(-.23*1, 2.72)-V((.04, .03, .045)), en(-.23, 2.72)+V((.04, .02, .045)), 'crema', .008); p.asa(P, en(-.62, 2.42), en(-.50, 2.60), FR.nor(-.56, 2.5), .05, .012, 'crema'); p.asa(P, en(.44, 2.42), en(.32, 2.60), FR.nor(.4, 2.5), .05, .012, 'crema') if False else None
        for s in (1, -1): P.tube([(s*(1.44+.012), y(2.34), 3.30+.05), (s*1.375, y(2.30), 3.505), (s*1.375, y(1.62), 3.505), (s*1.33, y(1.50), 3.43)], .014, 6 if d1 else 4, 'negro', bend=.08)          # vierteaguas de la ventanilla
    # ---- traviesa, topes, enganche y mangas
    P.box((-1.36, y(F+.30), .58), (1.36, y(F+.55), .92), 'negro', .012 if d1 else 0); P.box((-.42, y(F-.02), .84), (.42, y(F+.35), 1.24), 'negro', .02 if d1 else 0); P.prism([(y(F+.05), .86), (y(F+.05), .48), (y(F+.40), .42), (y(F+.9), .88)], 'x', -.42, .42, 'bastidor')
    for s in (1, -1):
        P.lathe((s*.875, y(F+.32), 1.05), (0, -1, 0), [(.19, 0), (.19, .30), (.165, .33), (.15, .335)] if d2 else [(.18, 0), (.17, .33)], 20, 'negro', False); p.tope(P, s*.875, y(F+.03), y(0), 1.05, .235, 'negro', base=.13)
        for x, g in ((.34, 'rojo_p'), (.52, 'rojo_p')) if d2 else (): p.manga(P, s*x, y(F+.02), .80, .44, lado=s, grifo=g)
        p.quitapiedras(P, y(1.02), 1.02, .12, .80, 'negro', .12, s > 0)
        if d2: p.estribo(P, s, y(.95), y(.60), (.36, .72), 1.16, 1.46, 'negro', 'blanco_p', .92); P.prism([(y(1.0), .92), (y(1.0), .30), (y(1.10), .22), (y(1.18), .30), (y(1.22), .92)], 'x', *b.par(s*1.0, s*1.42), 'negro', .01 if d1 else 0)
    p.husillo(P, y(F-.02), 1.04); p.toma_calefaccion(P, 1.10, y(F+.04), .72, .50, -1); p.silbato(P, .5, y(2.55), 3.80, 'laton'); p.antena(P, -.35, y(2.25), 3.82, .18)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s, CAJA)
        for e in (0, 1):
            q = (lambda d: L-d) if e else (lambda d: d); ee = -1 if e else 1
            if d2:
                for k in (-.43, .35): p.asa(P, S(q(PU+k), 1.95, -.052), S(q(PU+k), 2.73, -.052), X, .062, .015, 'inox', False); p.asa(P, S(q(PU+k*1.02), 1.27), S(q(PU+k*1.02), 1.74), X, .045, .013, 'marcor')
                P.box(S(q(PU)-.24, 1.408, -.12), S(q(PU)+.24, 1.424, .004), 'inox', 0); P.box(S(q(PU)-.23, .988, -.12), S(q(PU)+.23, 1.004, .004), 'inox', 0)
                P.tube([S(q(PU-.52), 3.42, .012), S(q(PU-.46), 3.515, .010), S(q(PU+.42), 3.515, .010), S(q(PU+.48), 3.42, .012)], .014, 6 if d1 else 4, 'negro', bend=.07)
                for z in (2.62, 2.10) if d1 else (): P.lathe(S(q(PU-.16), z, -.002), X, [(.10, 0), (.10, .004), (.085, .005), (.08, .001), (0, .001)], 20, 'nichoc'); P.box(S(q(PU-.16)-.07, z-.012, 0), S(q(PU-.16)+.05, z+.012, .03), 'inox', .004)
            p.r_lado(o, s, 'c2' if e else 'c1', q(2.72), 1.875, CAJA)
        for c in CG:
            for z0, z1 in ZG: p.lamas(o, s, c-.955, c+.955, z0+.03, z1-.03, 34, 'lama', CAJA, vuelo=.022, vertical=True, hondo=.042, ancho=.72) if d2 else None
        p.r_lado(o, s, 'db', L/2+.04, 1.49); p.r_lado(o, s, 'numl', L/2+.04, 1.055, CAJA)
        if d2: p.r_lado(o, s, 'pesos', L-4.35 if s > 0 else 4.35, 1.48); p.r_lado(o, s, 'datos', L/2+2.9*s, 1.05, CAJA); p.r_lado(o, s, 'bw', L-4.45 if s > 0 else 4.45, 1.05, CAJA); p.r_lado(o, s, 'dbf_', L-5.6 if s > 0 else 5.6, 1.06, CAJA)
    # ---- bajo la caja: transformador, depositos de aire y cofres
    P.box((-1.30, Y(F+D-1.2), .84), (1.30, Y(L-F-D+1.2), .93), 'bastidor', 0); p.cofre(P, (-1.18, Y(8.75), .30), (1.18, Y(10.75), .92), 'cofre', (.45, .75))
    if d2:
        p.deposito(P, (-1.22, Y(8.55), .62), (-1.22, Y(10.95), .62), .22, 'cofre'); P.box((1.18, Y(8.62), .34), (1.36, Y(9.55), .84), 'cofre', .015); P.box((1.18, Y(9.95), .34), (1.36, Y(10.85), .84), 'cofre', .015); P.cyl((1.24, Y(9.60), .62), (1.24, Y(9.92), .62), .13, 14, 'bastidor'); P.box((1.05, Y(8.2), .74), (1.34, Y(8.36), .90), 'rojo_p', .01)
def equipo_techo(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; zt = 3.80; p.cajon(P, Y(6.78), Y(12.73), .92, zt-.03, 4.17, 'carenado', .66, .20, .20)
    if not d2: return
    for s in (1, -1):
        for a, c in ((7.10, 8.43), (8.60, 9.68), (9.86, 10.92), (11.08, 12.42)):          # ventanas alargadas del carenado
            q = rr((a, 0), (c, 1), .5, 4 if d1 else 1); f = lambda d, k, e=0.: V((s*(.92+(.66-.92)*k+e*.8), Y(d), zt-.03+(4.17-zt+.03)*k+e*.6)); q = [(a+(c-a)*(.5+.5*cos(t)*abs(cos(t))**-.5 if abs(cos(t)) > 1e-6 else .5), .5+.27*math.copysign(abs(sin(t))**.6, sin(t))) for t in np.linspace(0, 2*pi, 14 if d1 else 8, endpoint=False)]; lamina(P, [f(d, k, .006) for d, k in q], 'vidrio', (s, 0, .7)); d1 and P.tube([f(d, k, .008) for d, k in q+q[:1]], .011, 5, 'carenado')
    p.barra_techo(P, [(.42, Y(d)) for d in (6.98, 8.65, 10.7, 12.43)], 4.15, .24, 'panto', .017, .062); p.barra_techo(P, [(.42, Y(6.30)), (.42, Y(5.65))], zt+.02, .32, 'panto', .017, .07); p.barra_techo(P, [(.42, Y(L-6.30)), (.42, Y(L-5.65))], zt+.02, .32, 'panto', .017, .07)
    for d0, d1_ in ((6.30, 6.98), (L-6.30, 12.43)): p.cable(P, [(.42, Y(d0), 4.15), (.42, Y((d0+d1_)/2), 4.30), (.42, Y(d1_), 4.40)], .014, 'panto')
    p.disyuntor(P, -.30, Y(5.95), zt+.02, 'cofre', 'panto'); p.cable(P, [(.42, Y(5.65), 4.15), (.05, Y(5.45), 4.22), (-.30, Y(5.55), 4.20)], .014); p.cable(P, [(.42, Y(5.65), 4.14), (.42, Y(5.2), 4.16), (.36, Y(4.7), 4.10)], .014); p.cable(P, [(.42, Y(L-5.65), 4.14), (.42, Y(L-5.2), 4.16), (.36, Y(L-4.7), 4.10)], .014)
    for x, d in ((-.35, 6.25), (-.35, L-6.0), (-.05, L-5.75)): p.aislador(P, x, Y(d), zt+.02, .30, .085, 4)
    P.cyl((-.35, Y(L-6.0), 4.16), (-.05, Y(L-5.75), 4.16), .018, 7, 'cobre'); P.cyl((-.38, Y(L-5.55), 3.98), (-.38, Y(L-5.0), 3.98), .09, 12, 'cofre', bev=.012)
    for s in (1, -1): [P.tube([(s*.98, Y(q-.05), 3.785), (s*.98, Y(q-.05), 3.85), (s*.98, Y(q+.05), 3.85), (s*.98, Y(q+.05), 3.785)], .009, 5, 'inox', bend=.035) for q in (4.6, 7.6, 9.75, 11.9, L-4.6)] if d1 else None
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo_techo(o)
# ================= BOGIE =================
def bogie(P):
    d1, d2 = P.lv == 0, P.lv < 2; r = RR; bv = .012 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); par = b.par; b.larguero(P, s, [(-3.05, .74), (-3.05, .92), (-2.6, .98), (2.6, .98), (3.05, .92), (3.05, .74), (2.6, .70), (-2.6, .70)], .96, 1.06, 'bastidor', .014)
        for k, y in enumerate((-EMP, 0, EMP)):
            # ---- caja de grasa sobre su balancin, con un muelle a cada lado
            P.prism([(y-.88, .245), (y-.82, .195), (y+.82, .195), (y+.88, .245), (y+.82, .305), (y+.28, .43), (y-.28, .43), (y-.82, .305)], 'x', *par(s*1.07, s*1.15), 'bastidor', bv); P.box((s*1.05, y-.15, .40), (s*1.17, y+.15, r), 'bastidor', bv); b.caja_grasa(P, s, y, r, 1.05, .20, .150, 'bastidor', ancho=.17)
            if d2:
                [P.lathe((s*1.15, y+e*.82, .25), X, [(.050, 0), (.050, .03), (.03, .035), (0, .037)], 12, 'hierro') for e in (1, -1)]; d1 and P.prism([(y-.55, .225), (y-.12, .225), (y-.12, .36), (y-.22, .36)], 'x', *par(s*1.149, s*1.158), 'cofre') is None and P.prism([(y+.55, .225), (y+.12, .225), (y+.12, .36), (y+.22, .36)], 'x', *par(s*1.149, s*1.158), 'cofre')
                for e in (1, -1): b.muelle(P, s*1.12, y+e*.60, .36, .72, .082, .020, 4, platos=False); P.box((s*1.02, y+e*.60-.12, .72), (s*1.22, y+e*.60+.12, .86), 'bastidor', bv)
        # ---- de fuera a dentro: arenero, cilindro de freno, amortiguadores y patin de freno magnetico
        b.arenero(P, s, -3.62, -2.88, .56, .88, 1.05, 1.42, 'cofre', -2.95, corte=.3); b.arenero(P, s, 2.95, 3.45, .58, .88, 1.05, 1.40, 'cofre', 2.90)
        if d2:
            for y0 in (-1.12, 1.12):
                b.cilindro_freno(P, (s*1.24, y0-.20, .70), (s*1.24, y0+.14, .70), .105, 'cofre', .22); P.box((s*1.10, y0-.26, .545), (s*1.36, y0+.20, .565), 'inox', 0); b.amortiguador(P, (s*1.26, y0+.36, .74), (s*1.26, y0-.62 if y0 > 0 else y0+.95, .76), .042, 'cofre')
                P.prism([(y0-.50, .115), (y0+.50, .115), (y0+.44, .20), (y0+.30, .27), (y0-.30, .27), (y0-.44, .20)], 'x', *par(s*.76, s*.92), 'cofre', bv)          # freno magnetico de carril
            P.prism([(-.95, .92), (-.55, .92), (-.62, .74), (-.80, .68), (-.95, .72)], 'x', *par(s*1.10, s*1.40), 'cofre', bv); P.prism([(.55, .92), (1.0, .92), (.92, .70), (.62, .70)], 'x', *par(s*1.10, s*1.38), 'cofre', bv)
            for q in (0, .07) if d1 else (0,): b.tuberia(P, [(s*1.30, -.62-q, .82), (s*1.40, -.50-q, .42), (s*1.40, -.30, .32-q*.5), (s*1.40, -.08+q, .42), (s*1.28, -.02+q, .84)], .020, 'goma', .14)
            b.tuberia(P, [(s*1.20, -EMP+.10, r+.12), (s*1.34, -EMP+.30, r+.16), (s*1.30, -EMP+.52, .84), (s*1.10, -EMP+.6, .9)], .014)
    b.traviesas(P, (-2.98, 0, 2.98), .70, .92, 1.0, .10); P.cyl((0, 0, .5), (0, 0, .92), .24, 18, 'hierro'); b.zapatas(P, (-EMP, 0, EMP), r); b.motores(P, (-EMP, 0, EMP), r, (1, 1, -1), .34)
PANT = pt.Brazo(l1=1.88, l2=2.12, yh=.24, za=.42, w0=.46, w2=.38, col='panto', ais=.28, plegado=3, base=(-.66, 1.10), rais=.10)
E = (-EMP, 0, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('DB_103', 'modelos/locomotoras/db_103', AQUI+'/salida', H, L, W, 3.862, BO, dibuja, pantos=[NS(tipo=PANT, d=4.02, z=3.84, giro=True, alzado=False), NS(tipo=PANT, d=L-4.02, z=3.84, giro=False, alzado=True)], ze=1.04)
DATOS = dict(id='db_103', nombre='DB serie 103.1', tipo='electrica', potencia_kw=7440, esfuerzo_arranque_kn=312, velocidad_max_kmh=200, masa_t=114, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=2600000, alquiler_mensual=39000, mantenimiento_km=3.2, notas='Locomotora alemana de los trenes TEE e Intercity, 145 unidades de serie entre 1970 y 1974; el modelo es la 103 113-7, de las de caja corta. Publicado: 19,50 m, 114 t, 7 440 kW en continuo, 312 kN, ruedas de 1 250 mm y 200 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/db_103', DATOS, VISTAS, 250)
