"""Deposito de locomotoras: cochera, puente giratorio, surtidor, aguada, toma de fuel, deposito de agua, carbonera, arenero y fosos.
Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
from trazado import Linea
S0 = TIERRA; G = ANCHO/2; EC = EJE_CARRIL
def losa_via(M, x, y0, y1, ancho, h=-.03, foso=True, t='hormigon', c='grisc'):
    """suelo a ras de carril alrededor de una via, con las ranuras de las pestanas y, si se pide, un foso entre los carriles tapado con rejilla"""
    a = G-.10; b = EC+.045
    for s in (1, -1): p, q = sorted((x+s*b, x+s*ancho)); M.cara([(p, y0, h), (q, y0, h), (q, y1, h), (p, y1, h)], t, c, mundo=True); k = x+s*b; M.cara([(k, y0, -.17), (k, y1, -.17), (k, y1, h), (k, y0, h)] if s < 0 else [(k, y1, -.17), (k, y0, -.17), (k, y0, h), (k, y1, h)], t, c)
    if foso:
        for s in (1, -1): p, q = sorted((x+s*.50, x+s*a)); M.caja((p, y0, -.17), (q, y1, h), t, c, caras='xXyYZ', mundo=True)
        M.caja((x-.50, y0+.6, -.17), (x+.50, y1-.6, h-.01), 'rejilla', None, caras='xXyYZ', eje=(1, 0, 0)); [M.caja((x-.5, p, -.17), (x+.5, q, h), t, c, caras='yYZ') for p, q in ((y0, y0+.6), (y1-.6, y1))]
        for s in (1, -1): p, q = sorted((x+s*.50, x+s*.56)); M.cara([(p, y0+.6, h+.002), (q, y0+.6, h+.002), (q, y1-.6, h+.002), (p, y1-.6, h+.002)], 'metal', 'amarillo')
    else: M.caja((x-a, y0, -.17), (x+a, y1, h), t, c, caras='xXyYZ', mundo=True)
def cochera(g):
    """cochera de dos vias a 4,50 m y 30 m de fondo. Origen en el eje de la via de la izquierda, en el umbral; las locomotoras entran hacia +y"""
    M = g.pieza('Edificio'); d = M.lv < 2; E = ENTREVIA; x0, x1, L = -3.4, E+3.4, 30.; m = E/2; zp, zt = 5.35, 6.6; e = .35; b = (x0, x1, 0, L)
    M.caja((x0-.12, 0, S0-.4), (x0+e, L+.12, .0), 'piedra', caras='xXyYZ', mundo=True); M.caja((x1-e, 0, S0-.4), (x1+.12, L+.12, .0), 'piedra', caras='xXyYZ', mundo=True); M.caja((x0+e, L-e, S0-.4), (x1-e, L+.12, .0), 'piedra', caras='YZ', mundo=True)
    lado = [(u, u+2.4, 1.6, 4.7) for u in np.arange(1.5, 29, 4.92)]; hN = [(1.6, 3.8, 1.6, 4.7), (4.55, 6.75, 1.6, 4.7), (7.5, 9.7, 1.6, 4.7)]
    u0, u1, u2, u3 = -2.15-x0, m-.10-x0, m+.10-x0, E+2.15-x0; hu = {'S': [(u0, u1, 0., zp), (u2, u3, 0., zp)], 'E': lado, 'O': lado, 'N': hN}; caja_muros(M, *b, 0., zt, e, 'ladrillo', None, hu); W = g.pieza('Ventanas')
    for k in 'EON': [ventana(M, W, *LADO[k](b), *h, e, 'verde', 4, 5, .18) for h in hu[k]]
    for y in np.arange(0, 31, 4.92):                               # pilastras
        for x, s in ((x0, -1), (x1, 1)): M.caja((x+s*.14 if s < 0 else x-.02, y if y < 1 else y-.02, .0), (x+.02 if s < 0 else x+s*.14, min(y+.62, L), zt-.2), 'ladrillo', '#e8d8c8')
    M.perfil((x0+.6, .06, zp+.18), (x1-.6, .06, zp+.18), .36, .24, 'metal', 'griso'); M.caja((x0-.08, -.08, zt-.12), (x1+.08, .12, zt+.06), 'hormigon')
    dos_aguas(M, x0, x1, 0, L, zt, 2.6, .45, .10, 'chapa', 'gris', 'metal', 'griso', 'ladrillo', None, e)
    # linternon para que salga el humo
    zc = zt+2.6-.55; M.caja((m-1.1, 2.5, zc-.3), (m+1.1, L-2.5, zc+1.15), 'chapa', 'gris', caras='xXyY'); [M.caja((m+s*1.1-.03, 3+i*2.05, zc+.45), (m+s*1.1+.03, 3+i*2.05+1.7, zc+.95), 'metal', 'negro') for s in (1, -1) for i in range(12)] if d else None; dos_aguas(M, m-1.1, m+1.1, 2.5, L-2.5, zc+1.15, .45, .3, .06, 'chapa', 'gris', 'metal', 'griso', 'chapa', 'gris', .05)
    for y in np.arange(4.92, 29, 4.92) if d else ():               # cerchas
        M.perfil((x0+e, y, zt+.05), (x1-e, y, zt+.05), .16, .12, 'metal', 'griso'); [M.perfil((x, y, zt+.05), (m, y, zt+2.35), .14, .10, 'metal', 'griso') for x in (x0+e, x1-e)]; M.viga((m, y, zt+.05), (m, y, zt+2.3), .08, .08, 'metal', 'griso'); [M.viga((m+s*2.6, y, zt+.05), (m+s*2.6, y, zt+1.25), .07, .07, 'metal', 'griso') for s in (1, -1)]
    M.rot([(m-2.4, -.01, zt-1.02+.12), (m+2.4, -.01, zt-1.02+.12), (m+2.4, -.01, zt-.24), (m-2.4, -.01, zt-.24)], 'deposito')
    M.caja((x0+.01, -.89, S0-.35), (x1-.01, L-.01, -.165), 'hormigon', mundo=True)
    losa_via(M, 0, .02, L-e, 2.25); losa_via(M, E, .02, L-e, 2.25); [M.cara([(p, .02, -.03), (q, .02, -.03), (q, L-e, -.03), (p, L-e, -.03)], 'hormigon', 'grisc', mundo=True) for p, q in ((x0+e, -2.25), (E+2.25, x1-e))]
    M.caja((x0, -.9, S0-.2), (x1, .02, -.035), 'hormigon', 'grisc', caras='xXy'); [losa_via(M, x, -.9, .02, 2.25, -.035, False) for x in (0, E)]; [M.cara([(p, -.9, -.035), (q, -.9, -.035), (q, .02, -.035), (p, .02, -.035)], 'hormigon', 'grisc', mundo=True) for p, q in ((x0, -2.25), (E+2.25, x1))]
    # cuatro hojas que giran hacia fuera
    for i, (h, a) in enumerate(((-2.15, 90), (m-.10, -90), (m+.10, 90), (E+2.15, -90))):
        w = (m-.10+2.15)/2-.02; s = 1 if a > 0 else -1; P = g.pieza(f'Puerta_{i+1}', (h, .04, 0)); u = sorted((h, h+s*w)); hoja(P, (0, .02), (1, 0), u[0], u[1], .02, zp-.04, 0, .07, 'madera', 'verde', 'verdec'); g.gira(f'Puerta_{i+1}', 'Puertas_abrir', 'z', [(0, 0), (5., -a)])
        if d: P.caja((h+s*(w-.35), -.05, 1.0), (h+s*(w-.28), .0, 1.5), 'metal', 'griso')
    # calzos de final de via y bancos
    for x in (0, E):
        for s in (1, -1): M.prisma([(L-2.2, .0), (L-1.3, .0), (L-1.6, .42), (L-1.85, .42), (L-2.05, .2)], 'x', x+s*EC-.05, x+s*EC+.05, 'metal', 'amarillo')
    if d: M.caja((x0+e+.05, 18, .80), (x0+e+.75, 23, .88), 'madera', 'marron'); [M.caja((x0+e+.1, y, -.03), (x0+e+.7, y+.1, .80), 'madera', 'marron') for y in (18.1, 20.4, 22.8)]
    Lz = g.pieza('Lampara'); [pantalla(M, Lz, (x, y, zt-.15), .24) for x in (-1.0, m, E+1.0) for y in (7.4, 17.2, 27.)]; pantalla(M, Lz, (m, -.9, zp+.1), .24, brazo=(m, 0, zp+.35))
    [g.nodo(f'Via_{k}', (x, -.9, 0), 180) for k, x in (('A', 0), ('B', E))]
def puente_giratorio(g):
    """puente giratorio de 27 m con su foso. Origen en el centro. Las vias llegan al borde, a 13,92 m, desde cualquier direccion"""
    M = g.pieza('Foso'); lv = M.lv; d = lv < 2; R, L = 13.9, 13.85; zf = -1.95; n = 48
    M.torno((0, 0, zf), (0, 0, 1), [(R+.85, 0), (R+.85, S0-zf+.05)], 'hormigon', None, n, tapas=False); a = [2*pi*i/M.lados(n) for i in range(M.lados(n)+1)]; P = lambda r, t, z: (r*cos(t), r*sin(t), z); top = -.20
    M.torno((0, 0, S0+.05), (0, 0, 1), [(R+.85, 0), (R+.55, top-S0-.05)], 'hormigon', None, n, tapas=False); M.n += 1
    for t, u in zip(a, a[1:]): M.cara([P(R, t, top), P(R+.55, t, top), P(R+.55, u, top), P(R, u, top)], 'hormigon', nuevo=False)
    M.n += 1
    for t, u in zip(a, a[1:]): M.cara([P(R, u, zf), P(R, t, zf), P(R, t, top), P(R, u, top)], 'piedra', nuevo=False, des=t*R)
    M.n += 1
    for t, u in zip(a, a[1:]): M.cara([P(1.2, t, zf+.12), P(R-1.4, t, zf+.02), P(R-1.4, u, zf+.02), P(1.2, u, zf+.12)], 'hormigon', 'gris', nuevo=False); M.cara([P(R-1.4, t, zf+.16), P(R, t, zf+.16), P(R, u, zf+.16), P(R-1.4, u, zf+.16)], 'hormigon', nuevo=False); M.cara([P(R-1.4, t, zf+.02), P(R-1.4, t, zf+.16), P(R-1.4, u, zf+.16), P(R-1.4, u, zf+.02)][::-1], 'hormigon', nuevo=False)
    M.poli([P(R+.85, t, zf) for t in a[:-1]][::-1], 'hormigon'); r = R-.75; zr = zf+.16
    M.piel([[P(r-.07, t, zr), P(r+.07, t, zr), P(r+.035, t, zr+.14), P(r-.035, t, zr+.14)] for t in a[:-1]], ['oxido', 'oxido', 'metal', 'oxido'], cierra=True); M.torno((0, 0, zf), (0, 0, 1), [(1.2, 0), (1.2, .12), (.9, .35), (.9, .62)], 'hormigon', None, 20)
    # puente: dos vigas de alma llena de canto variable, traviesas, carriles y pasillos
    B = g.pieza('Puente', (0, 0, 0)); zv = -.32
    for s in (1, -1):
        x = s*.95; q = [(-L, zv), (-L, zv-.45), (-L*.55, zv-1.0), (L*.55, zv-1.0), (L, zv-.45), (L, zv)]; B.prisma(q, 'x', x-.012, x+.012, 'metal', 'griso')
        B.caja((x-.16, -L, zv), (x+.16, L, zv+.03), 'metal', 'griso'); B.piel([[(x-.16, y, z-.03), (x+.16, y, z-.03), (x+.16, y, z), (x-.16, y, z)] for y, z in q[1:5]], 'metal', 'griso'); d and [B.caja((x-.12, y-.01, zv-.45-min(.55, (L-abs(y))*.09)), (x+.12, y+.01, zv), 'metal', 'griso') for y in np.linspace(-L+.5, L-.5, 15)]
        lin_ = [(x_, z_) for x_, z_ in ((.070, -.159), (.070, -.147), (.009, -.128), (.009, -.045), (.035, -.036), (.035, 0))] if d else [(.045, -.159), (.034, 0)]; p = lin_+[(-u, v) for u, v in lin_[::-1]]; T = ['oxido']*len(p); B.piel([[(s*EC+u, y, v) for u, v in p] for y in (-L, L)], T); B.cara([(s*EC-.03, -L, .001), (s*EC+.03, -L, .001), (s*EC+.03, L, .001), (s*EC-.03, L, .001)], 'metal', 'grisc')
        B.caja((s*1.15 if s > 0 else s*2.05, .4-L, -.20), (s*2.05 if s > 0 else s*1.15, L-.4, -.15), 'madera', 'madera', eje=(0, 1, 0)); B.barandilla([(s*2.0, -L+.5, -.15), (s*2.0, L-.5, -.15)], 1.0, 'metal', 'amarillo', 2.0); [B.viga((s*.97, y, -.24), (s*2.05, y, -.22), .10, .12, 'metal', 'griso') for y in np.linspace(-L+.6, L-.6, 12)] if d else None
        for y in (-r, r): B.cil((x-.35*s-.10, y, zr+.14+.36), (x-.35*s+.10, y, zr+.14+.36), .36, 'metal', 'gris', n=22); B.caja((x-.35*s-.18, y-.45, zr+.62), (x-.35*s+.18, y+.45, zv-.35), 'metal', 'griso')
    N = 46 if d else 16; [B.caja((-1.3, y-.12, zv+.03), (1.3, y+.12, -.165), 'madera', 'marron', caras='xXyYZ') for y in np.linspace(-L+.2, L-.2, N)]
    B.torno((0, 0, zf+.62), (0, 0, 1), [(.8, 0), (.8, .12), (.45, .2), (.45, zv-.85-zf-.62)], 'metal', 'griso', 20); [B.viga((-.95, y, zv-.6), (.95, y, zv-.6), .10, .5, 'metal', 'griso') for y in (-9, -4.5, 0, 4.5, 9)]
    # garita del operador
    W = g.pieza('Ventanas', (0, 0, 0), 'Puente'); x0, x1, y0, y1 = 2.20, 3.55, -1.1, .9; B.caja((x0-.05, y0-.1, -.24), (x1+.1, y1+.1, -.12), 'metal', 'griso'); [B.viga((1.0, y, zv-.75), (x1, y, -.24), .10, .14, 'metal', 'griso') for y in (y0+.1, y1-.1)]; b = (x0, x1, y0, y1); hu = {'O': [(.3, 1.7, .95, 1.95)], 'S': [(.25, 1.1, .95, 1.95)], 'E': [(.3, 1.7, .95, 1.95)], 'N': [(.35, 1.05, -.10, 1.9)]}; caja_muros(B, *b, -.12, 2.15, .06, 'metal', 'verdec', hu); [ventana(B, W, *LADO[k](b), *hu[k][0], .06, 'verde', 2, 1, .0, None) for k in 'OSE']; hoja(B, *LADO['N'](b), *hu['N'][0], .02, .04, 'metal', 'verde', 'verde', False); B.caja((x0-.03, y0-.15, 2.15), (x1+.15, y1+.15, 2.24), 'metal', 'gris', bis=.02)
    g.gira('Puente', 'Puente_girar', 'z', [(0, 0), (10., -90), (20., -180)]); g.nodo('Via_A', (0, -13.92, 0), 180); g.nodo('Via_B', (0, 13.92, 0), 0); g.nodo('Puente_1', (0, L, 0), 0, 'Puente'); g.nodo('Puente_2', (0, -L, 0), 180, 'Puente')
def surtidor(g):
    """isla con dos surtidores de gasoleo bajo una marquesina; la manguera llega al deposito de la locomotora"""
    M = g.pieza('Estructura'); d = M.lv < 2; x = 3.3; M.caja((2.2, -5, S0-.2), (4.6, 5, -.10), 'hormigon', bis=.03); M.caja((2.2, -5, -.10), (2.35, 5, -.095), 'metal', 'amarillo', caras='Z')
    for y in (-3.6, 3.6): M.caja((3.75, y-.11, -.10), (3.97, y+.11, 5.25), 'metal', 'grisc'); M.viga((3.86, y, 5.35), (2.3, y, 5.52), .14, .22, 'metal', 'grisc', (0, 0, 1)); M.viga((3.86, y, 5.35), (5.2, y, 5.5), .14, .22, 'metal', 'grisc')
    M.piel([[(5.3, y, 5.62), (2.2, y, 5.62), (2.2, y, 5.90), (5.3, y, 5.90)] for y in (-5, 5)], 'metal', 'blanco'); M.cara([(2.195, 5, 5.63), (2.195, -5, 5.63), (2.195, -5, 5.89), (2.195, 5, 5.89)], 'metal', 'rojo'); M.rot([(2.19, 1.25, 5.62), (2.19, -1.25, 5.62), (2.19, -1.25, 6.22), (2.19, 1.25, 6.22)], 'gasoleo'); M.caja((2.195, -1.3, 5.6), (2.26, 1.3, 6.25), 'metal', 'grisc')
    for y in (-1.9, 1.9):
        M.caja((x-.32, y-.5, -.10), (x+.32, y+.5, 1.75), 'metal', 'rojo', bis=.03); M.caja((x-.335, y-.38, 1.05), (x-.31, y+.38, 1.55), 'metal', 'blanco'); M.cil((x-.60, y+.85, 1.2), (x+.10, y+.85, 1.2), .36, 'metal', 'gris', n=22); M.caja((x-.15, y+.5, .9), (x+.1, y+.95, 1.5), 'metal', 'griso')
        if d: [M.torno((x-.55+i*.15, y+.85, 1.2), (1, 0, 0), [(.36, 0), (.42, .03), (.42, .09), (.36, .12)], 'metal', 'gomma', 20, tapas=False) for i in range(4)]; M.tubo([(x-.55, y+.85, .80), (x-.62, y+.7, .25), (x-.66, y+.2, .12), (x-.58, y-.25, .45), (x-.42, y-.35, .80)], .035, 'metal', 'gomma', 8, codo=.2); M.cil((x-.46, y-.35, .78), (x-.36, y-.35, 1.05), .045, 'metal', 'aluminio', n=10)
    M.torno((4.25, -4.4, -.10), (0, 0, 1), [(.10, 0), (.10, .5), (.07, .58), (.0, .6)], 'metal', 'rojo', 12); M.caja((4.1, 4.0, -.10), (4.45, 4.5, .85), 'metal', 'rojo', bis=.02); L = g.pieza('Lampara'); [L.caja((2.9, y-.6, 5.585), (3.2, y+.6, 5.622), 'M_Lampara', caras='xXyYz') for y in (-3, 0, 3)]; g.nodo('Carga', (1.6, 0, .9))
def grua_agua(fuel):
    def f(g):
        """columna con brazo giratorio que echa agua (o fuel) en el deposito del tender. Origen en el eje de la via"""
        M = g.pieza('Columna'); d = M.lv < 2; X = 3.0; c = 'griso' if fuel else 'verde'; z = 4.75; M.caja((X-.7, -.7, S0-.3), (X+.7, .7, S0+.12), 'hormigon', bis=.03); r = .12 if fuel else .19; M.torno((X, 0, S0+.12), (0, 0, 1), [(r*1.9, 0), (r*1.9, .06), (r*1.35, .12), (r*1.2, .7), (r*1.45, .75), (r*1.45, .85), (r, .95), (r, z-S0-.75), (r*1.35, z-S0-.70), (r*1.35, z-S0-.55)], 'metal', c, 20)
        B = g.pieza('Brazo', (X, 0, z-.4)); B.torno((X, 0, z-.42), (0, 0, 1), [(r*1.2, 0), (r*1.2, .25), (r*.95, .30), (r*.95, .42)], 'metal', c, 20, tapas=True); B.tubo([(X, 0, z-.05), (X, 0, z+.18), (X, .35, z+.32), (X, X-.45, z+.30), (X, X, z+.12), (X, X, z-.10)], r*.82, 'metal', c, 14, codo=.3); B.cil((X, .1, z+.95), (X, X*.75, z+.45), .014, 'metal', 'griso', n=5); B.cil((X, 0, z+.1), (X, 0, z+1.0), .035, 'metal', c, n=8); B.torno((X, 0, z+1.0), (0, 0, 1), [(.035, 0), (.07, .06), (0, .16)], 'metal', c, 10)
        n = 7 if M.lv == 0 else 2; B.torno((X, X, z-.05), (0, 0, -1), [(r*(1.0 if i % 2 else .85), i*.38/(2*n)) for i in range(2*n+1)], 'metal', 'gomma' if fuel else 'marron', 12, tapas=True); B.cil((X, X*.45, z+.15), (X, X*.45, z-1.6), .010, 'metal', 'griso', n=4)
        # volante de la valvula
        w = V((X-.42, 0, .75)); M.cil((X-.15, 0, .75), w, .03, 'metal', 'griso', n=8); M.tubo([w+V((0, .20*cos(a), .20*sin(a))) for a in np.linspace(0, 2*pi, (16, 10, 6)[M.lv], endpoint=False)], .016, 'metal', 'rojo', 6, cierra=True); d and [M.cil(w-V((0, .19*cos(a), .19*sin(a))), w+V((0, .19*cos(a), .19*sin(a))), .010, 'metal', 'rojo', n=5) for a in (0, pi/3, 2*pi/3)]
        if fuel: T = M; T.caja((5.2, -3.4, S0-.2), (8.2, 3.4, S0+.15), 'hormigon'); T.torno((6.7, -3., 1.35), (0, 1, 0), [(.02, 0), (.9, .12), (1.25, .45), (1.25, 5.55), (.9, 5.88), (.02, 6.0)], 'metal', 'negro', 26); [T.prisma([(5.6, S0+.1), (7.8, S0+.1), (7.6, .9), (6.7, .2), (5.8, .9)], 'y', y-.12, y+.12, 'hormigon') for y in (-1.8, 1.8)]; T.tubo([(6.7, -2.2, 2.5), (6.7, -2.2, 3.0), (6.7, -2.9, 3.0)], .05, 'metal', 'griso', 8, codo=.1); T.tubo([(5.45, 0, 1.0), (4.4, 0, 1.0), (4.4, 0, -.35), (X+.2, 0, -.35)], .08, 'metal', 'griso', 10, codo=.2); T.escalera(6.7+1.25, 0, S0+.15, 2.4, (1, 0)); T.cil((6.7, .8, 2.55), (6.7, .8, 2.75), .3, 'metal', 'griso', n=16)
        else: M.caja((X-.55, 1.0, S0-.05), (X+.35, 1.9, S0+.02), 'rejilla'); L = g.pieza('Lampara', (X, 0, z-.4), 'Brazo'); B.caja((X-.12, -.24, z+.05), (X+.12, -.12, z+.30), 'metal', 'negro'); L.torno((X, -.24, z+.18), (0, -1, 0), [(.08, 0), (0, .02)], 'M_Lampara', n=10, tapas=False)
        g.gira('Brazo', 'Brazo_girar', 'z', [(0, 0), (4., 90)]); g.nodo('Carga', (0, 0, z-.45))
    return f
def deposito_agua(g):
    """deposito elevado: fuste de ladrillo con cuba de acero. Origen en su centro"""
    M = g.pieza('Estructura'); d = M.lv < 2; M.torno((0, 0, S0-.3), (0, 0, 1), [(3.0, 0), (3.0, .9), (2.8, 1.0)], 'piedra', None, 24); M.torno((0, 0, S0+.7), (0, 0, 1), [(2.75, 0), (2.55, 7.3)], 'ladrillo', None, 24, tapas=False); M.torno((0, 0, S0+8.0), (0, 0, 1), [(2.55, 0), (2.85, .15), (2.85, .35), (3.15, .55), (3.15, .75)], 'hormigon', None, 24)
    z = S0+8.75; M.torno((0, 0, z), (0, 0, 1), [(3.0, 0), (3.0, 3.0), (3.06, 3.0), (3.06, 3.1)], 'metal', 'verdec', 28, tapas=False); d and [M.torno((0, 0, z+k), (0, 0, 1), [(3.0, 0), (3.02, .01), (3.02, .08), (3.0, .09)], 'metal', 'verde', 28, tapas=False) for k in (.75, 1.5, 2.25)]; M.torno((0, 0, z+3.1), (0, 0, 1), [(3.2, 0), (3.2, .05), (.35, 1.1), (.35, 1.35), (0, 1.5)], 'chapa', 'gris', 24)
    W = g.pieza('Ventanas')
    for a in (0, 90, 180, 270):
        with M.en(giro=a): M.caja((-.35, -2.74, 3.2), (.35, -2.45, 4.7), 'metal', 'verde'); M.caja((-.5, -2.76, 3.05), (.5, -2.45, 3.2), 'hormigon'); M.caja((-.5, -2.76, 4.7), (.5, -2.45, 4.9), 'hormigon')
        with W.en(giro=a): W.cara([(-.28, -2.745, 3.28), (.28, -2.745, 3.28), (.28, -2.745, 4.62), (-.28, -2.745, 4.62)], 'M_Ventana')
    M.caja((-.5, -2.95, S0+.7), (.5, -2.5, S0+2.8), 'madera', 'verde'); M.caja((-.6, -3.45, S0-.1), (.6, -2.9, S0+.25), 'hormigon'); M.tubo([(1.95, 1.95, z+.1), (2.05, 2.05, z-.3), (2.05, 2.05, S0)], .12, 'metal', 'griso', 10, codo=.1); M.escalera(0, 2.72, S0+.8, z+3.1, (0, 1), aros=True); M.viga((2.5, -1.6, z+.2), (2.5, -1.6, z+2.9), .12, .04, 'metal', 'blanco')
def carbonera(g):
    """muelle elevado con tres cajones de carbon y una grua giratoria con su cuba. Origen en el eje de la via"""
    M = g.pieza('Estructura'); d = M.lv < 2; x0, x1, Y, h = 2.7, 8.2, 7.0, 2.2; M.muro((x0, -Y), (x1, -Y), S0-.3, h, .4, 'piedra'); M.muro((x1, -Y), (x1, Y), S0-.3, h, .4, 'piedra', puntas=False); M.muro((x1, Y), (x0, Y), S0-.3, h, .4, 'piedra'); M.muro((x0, Y), (x0, -Y), S0-.3, h, .4, 'piedra', puntas=False); M.cara([(x0, -Y, h+.01), (x1, -Y, h+.01), (x1, Y, h+.01), (x0, Y, h+.01)], 'hormigon'); M.cara([(x0, Y, S0-.3), (x1, Y, S0-.3), (x1, -Y, S0-.3), (x0, -Y, S0-.3)], 'hormigon')
    for y in (-2.2, 2.2, 6.6): M.caja((4.6, y-.15, h), (x1-.05, y+.15, h+1.5), 'madera', 'marron')
    M.caja((x1-.3, -6.8, h), (x1-.05, 6.75, h+1.5), 'madera', 'marron'); M.caja((4.6, -6.8, h), (x1-.05, -6.5, h+1.5), 'madera', 'marron'); [M.caja((4.55, y-.12, h), (4.75, y+.12, h+1.6), 'metal', 'griso') for y in (-6.65, -2.2, 2.2, 6.6)]
    for i, y in enumerate((-4.35, 0, 4.4)):
        with M.en((6.35, y, h+.01)): M.monton(1.75, 2.05, 1.5, 'grava', 'carbon', 18, 4, 7+i, .06)
    peldanos(M, (6.6, Y+3.6, S0), (6.6, Y, h), 1.0, 'metal', 'griso'); X, y0 = 3.5, 0.; M.torno((X, y0, h), (0, 0, 1), [(.42, 0), (.42, .08), (.26, .14), (.22, 1.3)], 'metal', 'verde', 18)
    B = g.pieza('Grua', (X, y0, h+1.3)); z = h+1.3; B.torno((X, y0, z), (0, 0, 1), [(.30, 0), (.30, .1), (.15, .2), (.12, 2.6)], 'metal', 'verde', 16); e = V((X, y0+3.5, z+2.75)); B.perfil((X, y0, z+.45), e, .18, .12, 'metal', 'verde'); B.cil((X, y0, z+2.55), e, .02, 'metal', 'griso', n=6); B.cil((X-.3, y0-.05, z+.7), (X+.3, y0-.05, z+.7), .14, 'metal', 'griso', n=14); B.caja((X-.3, y0-1.1, z+.2), (X+.3, y0-.25, z+.75), 'metal', 'griso', bis=.03); B.cil(e-V((.05, 0, 0)), e+V((.05, 0, 0)), .14, 'metal', 'griso', n=14)
    q = V((X, e.y+.10, z+.75)); C = g.pieza('Cuba', q+Z*1.8, 'Grua'); C.cil(q+Z*.55, V((q.x, q.y, e.z)), .010, 'metal', 'griso', n=4); C.torno(q-Z*.35, (0, 0, 1), [(.35, 0), (.52, .15), (.52, .85)], 'metal', 'griso', 18); C.torno(q+Z*.5, (0, 0, 1), [(.50, 0), (0, .12)], 'grava', 'carbon', 14, tapas=False); [C.cil(q+V((s*.5, 0, .45)), q+Z*1.0, .014, 'metal', 'griso', n=5) for s in (1, -1)]
    g.gira('Grua', 'Grua_girar', 'z', [(0, 0), (5., 90)]); L = g.pieza('Lampara'); [M.cil((x1-.15, y, h+1.5), (x1-.15, y, h+4.2), .05, 'metal', 'griso', n=8) for y in (-6.6, 6.6)]; [pantalla(M, L, (x1-1.0, y, h+4.0), .24, brazo=(x1-.15, y, h+4.2)) for y in (-6.6, 6.6)]; g.nodo('Carga', q-Z*.35, 0, 'Cuba')
def arenero(g):
    """torre de arena seca para los areneros de las locomotoras"""
    M = g.pieza('Estructura'); X = 3.9; [pata(M, X+sx*.75, sy*.75, S0, 5.2, .14, .14, c='gris', dado=.5) for sx in (1, -1) for sy in (1, -1)]; [M.viga(a, b, .08, .08, 'metal', 'gris') for z in (1.6, 4.0) for a, b in (((X-.75, -.75, z), (X+.75, -.75, z)), ((X+.75, -.75, z), (X+.75, .75, z)), ((X+.75, .75, z), (X-.75, .75, z)), ((X-.75, .75, z), (X-.75, -.75, z)))]; M.torno((X, 0, 4.0), (0, 0, 1), [(.15, 0), (1.05, 1.2), (1.05, 3.6), (.2, 4.2), (.2, 4.4), (0, 4.45)], 'metal', 'arena', 22); M.escalera(X+1.05, 0, S0, 7.4, (1, 0), aros=True); M.tubo([(X, 0, 4.05), (X, 0, 3.6), (X-1.0, 0, 3.2), (X-1.45, 0, 2.6), (X-1.5, 0, 1.5)], .055, 'metal', 'gomma', 9, codo=.25); M.cil((X-1.5, 0, 1.25), (X-1.5, 0, 1.52), .05, 'metal', 'aluminio', n=10); M.viga((X-.75, 0, 4.0), (X-1.45, 0, 2.9), .05, .05, 'metal', 'gris')
def foso_inspeccion(g):
    """foso de inspeccion de 12 m entre los carriles, al aire libre, tapado con rejilla. Se pone encima de dos modulos de via"""
    M = g.pieza('Foso'); losa_via(M, 0, 0, 12., 2.2); M.caja((-2.2, 0, S0), (2.2, 12, -.165), 'hormigon', mundo=True); [M.cara([(s*2.2, 0, -.17), (s*2.2, 12, -.17), (s*2.2, 12, -.03), (s*2.2, 0, -.03)][::s], 'hormigon') for s in (1, -1)]
    for y, r in ((0, 1), (12, -1)):
        for s in (1, -1): p, q = sorted((s*(EC+.045), s*2.2)); M.cara([(p, y, -.17), (q, y, -.17), (q, y, -.03), (p, y, -.03)][::r], 'hormigon')

F = lambda nombre, tipo, notas, **k: {'nombre': nombre, 'tipo': tipo, **k, 'notas': notas}; con = lambda i, x, y, a: {'id': i, 'posicion_m': [x, 0, y], 'giro_grados': a}
MODELOS = {
 'Cochera': (cochera, F('Cochera de locomotoras de dos vías', 'edificio', 'Dos vías a 4,50 m y 29 m útiles: cabe la 242F con su ténder. Las vías siguen por dentro, con los módulos normales. Puertas de 5,3 m de alto: no entra la catenaria. Medidas supuestas.', conexiones=[con('A', 0, -.9, 180), con('B', ENTREVIA, -.9, 180)], largo_util_m=27.8, animaciones={'Puertas_abrir': 5.0}, luces=['Lampara', 'Ventanas'])),
 'Puente_Giratorio': (puente_giratorio, F('Puente giratorio de 27 m', 'puente_giratorio', 'La pieza Puente gira sobre su centro. La animación da media vuelta en 20 s; para pararse en una vía, el juego gira la pieza a ese ángulo. Las vías pueden llegar desde cualquier dirección, y empiezan a 13,92 m del centro. El foso baja a 1,95 m por debajo del carril: hay que hacer un hueco en el terreno. Medidas supuestas; el largo sale de la 242F, de 26,83 m.', conexiones=[con('A', 0, -13.92, 180), con('B', 0, 13.92, 0)], lineas=[{'id': 'puente', 'de': 'A', 'a': 'B', 'largo_m': 27.84, 'tramos': Linea([('recta', 27.84)]).def_}], radio_m=13.92, largo_puente_m=27.7, animaciones={'Puente_girar': 20.0}, luces=['Ventanas'])),
 'Surtidor_Gasoleo': (surtidor, F('Surtidor de gasóleo', 'servicio', 'Para locomotoras y automotores diésel. Medidas supuestas.', lado='derecha', suministra=['gasoleo'], punto_carga_m=[1.6, .9, 0], luces=['Lampara'])),
 'Aguada': (grua_agua(False), F('Aguada', 'servicio', 'Llena de agua el ténder. En reposo, el brazo está paralelo a la vía. Boca a 4,30 m, por encima del ténder más alto. Medidas supuestas.', lado='derecha', suministra=['agua'], punto_carga_m=[0, 4.3, 0], animaciones={'Brazo_girar': 4.0}, luces=['Lampara'])),
 'Toma_Fuel': (grua_agua(True), F('Toma de fuel', 'servicio', 'Las tres locomotoras de vapor del juego queman fuel, no carbón. Misma forma de uso que la aguada. Medidas supuestas.', lado='derecha', suministra=['fuel'], punto_carga_m=[0, 4.3, 0], animaciones={'Brazo_girar': 4.0})),
 'Deposito_Agua': (deposito_agua, F('Depósito de agua', 'edificio', 'Alimenta las aguadas. Unos 80 m³. Medidas supuestas.', luces=['Ventanas'])),
 'Carbonera': (carbonera, F('Carbonera', 'servicio', 'Para locomotoras de carbón: hoy no hay ninguna en el juego. La grúa gira con su cuba. Medidas supuestas.', lado='derecha', suministra=['carbon'], animaciones={'Grua_girar': 5.0}, luces=['Lampara'])),
 'Arenero': (arenero, F('Torre de arena', 'servicio', 'La arena se echa delante de las ruedas para que no patinen. Medidas supuestas.', lado='derecha', suministra=['arena'])),
 'Foso_Inspeccion': (foso_inspeccion, F('Foso de inspección', 'servicio', 'Mide 12 m y se pone encima de dos módulos de vía recta. Medidas supuestas.', largo_m=12.0))}
if __name__ == '__main__': lanzar('deposito', MODELOS)
