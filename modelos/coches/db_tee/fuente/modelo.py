"""Coches alemanes de los TEE e Intercity de la DB: Avmz 111 de departamentos, Apmz 121 de salon, WRmz 135 restaurante y AD4um-62, con el mirador del Rheingold.
Uso: python modelo.py   (ver comun/hacer.py)"""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import coche as k, interiores as i, hacer; from coche import pl, V, plana
BEIS, ROJO, TECHO, FALDON = '#dccb9f', '#7a1428', '#a3a6a7', '#3a3c3d'; ORO = (222, 200, 140); NE = (58, 52, 44); CL = (222, 214, 190)          # el beis y el rojo son los de la 103
pl.PAL.update({'asiento_db': ('#7a2f35', .9, 0), 'asiento_dv': ('#4f6272', .9, 0), 'mantel': ('#e9e4d6', .7, 0), 'pantalla': ('#e2b36a', .5, 0), 'techo_x': (TECHO, .45, .4), 'gris_p': ('#a4a6a4', .4, .3), 'panto': ('#7d2a26', .45, .1), 'aislador': ('#4a2320', .25, 0)})
TOPES, PIVOTES, V0, V1 = 26.40, 19.00, 2.03, 2.98                               # las dos primeras, publicadas
SECCION = [(.52, 1.395), (1.02, 1.4125), (3.22, 1.4125)]; BANDAS = [(0, FALDON), (1.065, '#ddd5bb'), (1.095, ROJO), (1.98, BEIS), (3.165, '#25282c')]
def rotulos(serie, uic, tara, kmh, letras, clase='1', dx=0.):
    def f(c, T, R):
        for r0, r1, z, t, h, col in letras: k.letrero(T, r0, r1, z, t, h, col, 1.5)
        R(dx-3.05, dx-2.66, 1.66, 1.90, CL, 3); T(dx-2.98, 1.86, 'DB', .15, CL); u = uic; T(dx-3.6, 1.50, f'{u[:2]} {u[2:4]} {u[4:6]}-{u[6:8]} {u[8:]}-{pl.digito(u)}', .062, CL); T(dx-3.2, 1.40, serie, .062, CL)
        for r, t in ((-6.2, f'{kmh} km/h'), (-4.9, 'Mst'), (1.4, f'{tara} t'), (2.4, '26,4 m'), (4.6, 'REV')): T(r, 1.00, t, .055, CL)
        for e in (1, -1):
            if clase: T(e*11.62-.05, 2.86, clase, .19, NE)
    return f
def fila(n, paso, ancho, c0=0., t='c'): return [(c0+(j-(n-1)/2)*paso, ancho, V0, V1, t) for j in range(n)]
WC = [(e*11.03, .72, V0, V1, 'w') for e in (1, -1)]; FALDONES = ((-6.0, -3.6, .50, 3, 'cofre'), (3.7, 5.9, .50, 2, 'cofre'))
comun = dict(puerta=dict(r=(11.95, 12.72), z=(.98, 3.10), v=(.36, 2.02, 2.96), tipo='gira'), bandas=BANDAS, techo=TECHO, marco=dict(col='aluminio', g=.020, r=.07, o=.008, d=.012), fondo='#9a8f6e', bajo=[(0, 7.15, .52), (7.15, 99, .98)], zb=.98, bogie='minden', hombro=.46, caida=(1.35, .90, 'curva'), estrecha=(.055, 11.90), mugre=.035)
def dep(P): i.departamentos(P, -4.5*2.33, 9, 2.33, 3, 'asiento_db')
def sal(P): i.salon(P, -10.2, 10.2, 16, 'asiento_dv')
def res(P): i.comedor(P, -11.7, .5, 7, 'asiento_db'); k.mampara(P, .6); i.barra(P, .9, 2.6); i.salon(P, 2.8, 5.8, 2, 'asiento_db', modo='frente'); k.mampara(P, 5.9); i.cocina(P, 6.0, 11.0)
# ---- restaurante: techo rebajado sobre el primer extremo, con el pantografo que lo alimenta parado
R0, R1, RA, RZ = -11.60, -6.55, .98, 3.60
def pantografo(P):
    """foso del techo y pantografo de rombo plegado, sobre cuatro aisladores"""
    c = k.C; d2 = P.lv < 2; T = 'techo_x'; za = c.zt(RA)
    P.chapa((-RA, R0, RZ), (RA, R0, RZ), (RA, R1, RZ), (-RA, R1, RZ), 1, 2, T, (0, 0, 1))
    for s in (1, -1): plana(P, [(s*RA, R0, RZ), (s*RA, R1, RZ), (s*RA, R1, za), (s*RA, R0, c.zt(RA, R0))], (-s, 0, 0), col=T)
    q = c.perfil(P.lv); q = [p for p in q if p[0] < RA-.001]
    for y, o in ((R0, 1), (R1, -1)): t = [(-RA, y, c.zt(RA, y))]+[(-p[0], y, c.ZA+(p[1]-c.ZA)*c.baja(y)) for p in q]+[(p[0], y, c.ZA+(p[1]-c.ZA)*c.baja(y)) for p in q[-2::-1]]+[(RA, y, c.zt(RA, y))]; plana(P, [(RA, y, RZ), (-RA, y, RZ), *t], (0, o, 0), col=T)
    y = (R0+R1)/2; z = RZ+.30; m = lambda a, b, g=.022, col='panto': P.tube([a, b], g, 6 if P.lv == 0 else 4, col)
    for s in (1, -1):
        for e in (1, -1): P.cyl((s*.55, y+e*.80, RZ-.01), (s*.55, y+e*.80, z-.02), .055, 10 if d2 else 6, 'aislador'); d2 and [P.cyl((s*.55, y+e*.80, RZ+.05+j*.07), (s*.55, y+e*.80, RZ+.075+j*.07), .085, 10, 'aislador') for j in range(3)]
        P.box((s*.55-.03, y-.95, z-.03), (s*.55+.03, y+.95, z+.03), 'panto', 0)
        for e in (1, -1): m((s*.50, y+e*.28, z+.05), (s*.62, y+e*1.55, z+.10)); m((s*.62, y+e*1.55, z+.12), (s*.42, y+e*.10, z+.20), .016)
    for e in (1, -1): P.box((-.58, y+e*.80-.03, z-.028), (.58, y+e*.80+.03, z+.028), 'panto', 0); m((-.64, y+e*1.55, z+.11), (.64, y+e*1.55, z+.11), .026); P.tube([(-.90, y+e*.13, z+.12), (-.62, y+e*.13, z+.25), (.62, y+e*.13, z+.25), (.90, y+e*.13, z+.12)], .020, 6 if d2 else 4, 'hierro')
    d2 and P.box((-.30, R1-.75, RZ-.01), (.30, R1-.15, RZ+.22), 'cofre', .015 if P.lv == 0 else 0)
# ---- mirador: cristal de lado a lado sobre dos pisos
D0, D1, DZ, DN = -4.206, 4.206, 3.00, 8                                          # largo publicado de la cupula; ocho lunas por costado
CUP = [(1.4125, DZ), (1.355, 3.52), (1.01, 4.09), (.42, 4.425), (0, 4.45)]       # medio perfil; el alto, publicado
VUELO = lambda z: .75*max(0, z-3.35)/1.1                                         # las puntas se inclinan
def marcos(P):
    c = k.C; d2 = P.lv < 2; Y = [D0+(D1-D0)*j/DN for j in range(DN+1)]; m = lambda a, b, w=.045: P.tube([a, b], w/2, 5 if d2 else 3, 'aluminio'); f = lambda s, p, y, e=0: (s*p[0], y-e*VUELO(p[1]), p[1])
    for j, y in enumerate(Y):
        e = 1 if j == DN else -1 if j == 0 else 0
        if d2 or e: [m(f(s, a, y, e), f(s, b, y, e)) for s in (1, -1) for a, b in zip(CUP, CUP[1:])]
    for p in CUP[:-1] if d2 else CUP[1:3]: [m(f(s, p, D0, -1), f(s, p, D1, 1)) for s in (1, -1)]
    for s in (1, -1): P.box((s*1.4125-.02, D0, DZ-.05), (s*1.4125+.010, D1, DZ+.02), 'negro', 0)
    for y, e in ((D0, -1), (D1, 1)):                                            # mampara maciza bajo la curva del techo, por donde asoma el piso alto
        q = c.perfil(P.lv); t = [(-p[0], y, p[1]) for p in q]+[(p[0], y, p[1]) for p in q[-2::-1]]; [plana(P, [(1.41, y+o*.004, DZ), (-1.41, y+o*.004, DZ), *[(a, y+o*.004, b) for a, _, b in t]], (0, o, 0), col='forro' if o == -e else 'techo_x') for o in (1, -1)]
    if not d2: lunas(P)
def lunas(P):
    c = k.C; n = DN if P.lv < 2 else 1; f = lambda s, p, y, e: (s*(p[0]-.006), y-e*VUELO(p[1]), p[1]-.004)
    for s in (1, -1):
        for a, b in zip(CUP, CUP[1:]): plana(P, [f(s, a, D0, -1), f(s, a, D1, 1), f(s, b, D1, 1), f(s, b, D0, -1)], (s*(b[1]-a[1]), 0, a[0]-b[0]), col='cristal')
        for y, e in ((D0, -1), (D1, 1)):                                       # luna de la punta, entre la curva del techo y la de la cupula
            K = lambda x: float(np.interp(x, [p[0] for p in CUP][::-1], [p[1] for p in CUP][::-1])); X = [1.40, 1.30, 1.01, .70, .42, 0]
            for a, b in zip(X, X[1:]): plana(P, [(s*a, y, min(c.zt(a), K(a))-.01), (s*a, y-e*VUELO(K(a)), K(a)-.004), (s*b, y-e*VUELO(K(b)), K(b)-.004), (s*b, y, c.zt(b)-.01)], (0, e, .6), col='cristal')
def mira(P):
    """piso alto con sus 22 butacas y la escalera; a un lado, el bar, y al otro, dos departamentos y la secretaria"""
    c = k.C; zp = 2.38; w = 1.335; P.box((-w, D0+.02, zp-.05), (w, D1-.02, zp), 'suelo', 0); [k.mampara(P, y) for y in (D0-.03, D1+.03)]; pz = c.piso; c.piso = zp-.06; p = (D1-D0-.6)/8
    for j in range(8):
        for q in ([(.26, 1.24, 2), (-1.24, -.74, 1)] if 0 < j < 7 else [(.70, 1.20, 1), (-1.20, -.70, 1)]): i.asiento(P, q[0], q[1], D0+.35+j*p, 1, 'asiento_dv', .49, 1.02, fondo=.55)
    c.piso = pz; i.departamentos(P, -11.75+.75, 2, 1.80, 3, 'asiento_db', mesita=False); i.departamentos(P, -7.40, 1, 1.75, 1, 'asiento_db'); i.barra(P, 4.6, 6.6); i.salon(P, 6.9, 11.5, 4, 'asiento_db', modo='frente')
def bajas(s): return [(y, .42, 1.30, 1.74, 'w') for y in (-3.55, -1.95, 1.55, 2.32, 3.10)]
def junta(r, z):
    """las dos hojas del equipaje, en el centro, bajo el mirador"""
    g = lambda d: np.exp(-(d/.006)**2); return -3.*(g(r-.45)+g(r+.45)+g(r))*(z < 2.6)-3.*g(z-2.6)*(r < .45)
C = lambda n, uic, tara, kmh, v, interior, letras, serie, clase='1', dx=0., **o: k.Coche(n, 'DB_'+n, TOPES, PIVOTES, SECCION, 4.05, ventanas=v, rotulos=rotulos(serie, uic, tara, kmh, letras, clase, dx), interior=interior, **{**comun, **o})
TEE = lambda a, b: (a, b, 1.86, 'TRANS EUROP EXPRESS', .13, ORO)
COCHES = {
 'Avmz111': C('Avmz111', '61801990011', 44, 200, lambda s: fila(9, 2.33, 1.40, t='h')+WC, dep, [TEE(-1.6, 3.8)], 'Avmz 111.1'),
 'Apmz121': C('Apmz121', '61801890025', 43, 200, lambda s: fila(16, 1.275, .80)+WC, sal, [TEE(-1.6, 3.8)], 'Apmz 121.0'),
 'WRmz135': C('WRmz135', '61808895001', 53, 200, lambda s: [(y, 1.35, V0, V1, 'c') for y in ((-11.15, -9.45, -7.70, -5.95, -4.18, -2.42, -.68, 1.60, 3.34, 5.05, 9.69) if s > 0 else (-11.15, -9.45, -7.70, -5.95, -4.18, -2.42, -.68, 1.60, 3.34, 5.05, 7.2, 9.69))], res, [TEE(-2.35, 3.32), (-9.8, -7.3, 1.70, 'SPEISEWAGEN', .12, ORO), (8.5, 10.9, 1.70, 'SPEISEWAGEN', .12, ORO)], 'WRmz 135.0', '', cubierta=pantografo, techo_abierto=(R0, R1, RA, 9)),
 'AD4um62': C('AD4um62', '61801891101', 50, 160, lambda s: [(4.89, .85, V0, V1, 'c'), (6.81, 1.35, V0, V1, 'c'), (9.10, 1.35, V0, V1, 'c'), (11.0, .75, V0, V1, 'c')]+[(y, 1.25, V0, V1, 'c') for y in (-10.1, -8.3, -6.52)]+[(-4.95, .60, V0, V1, 'c'), (-11.32, .60, V0, V1, 'w')]+bajas(s), mira, [(-1.4, 1.8, 2.84, 'RHEINGOLD', .22, (122, 92, 44)), TEE(4.9, 10.3)], 'ADmh 101', dx=2.15, cubierta=marcos, techo_abierto=(D0, D1, 9, DZ), junta=junta, liso=-9.)}
COCHES['AD4um62'].lunas = lunas
if __name__ == '__main__': hacer.main(COCHES, AQUI, {q: 'db_'+q.lower() for q in COCHES}, {'AD4um62': 4.475, 'WRmz135': 4.167}, {'tren': ((-10.5, -21.5, 3.6), (0, -1.5, 2.2), 32, (1600, 900), hacer.tren('db_103', 'db_ad4um62', 'db_wrmz135'))})
