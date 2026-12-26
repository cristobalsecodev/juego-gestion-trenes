"""Tolva basculante Fans-x 6769 de Rail Cargo (OBB) para mineral de hierro: geometria en tres niveles de detalle. Lo comun esta en renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el de la plataforma), Z = 0 en la cabeza del carril. Vuelca hacia -X."""
import os, sys, math; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi, np; from mathutils import noise; tx = pl.co.cargar('texturas_fansx', AQUI+'/texturas.py'); tex = tx.tex; B, R, A, I = '@sucio', '@rojo', '@amarilla', '@int'
# ---- medidas de la ficha de Rail Cargo
TOPES, PIVOTES, ALTO, LBAST, ANCHO, EMP = 11.94, 6.30, 3.63, 10.70, 3.03, 1.80; ZB = 1.415          # ZB: cara de arriba del bastidor
# ---- medidas tomadas del plano de la ficha (ver README)
YT = LBAST/2; ZW, XW = .945, .95                                                 # largueros: canto bajo y alma
XF, XC, C, YR, YH = 1.46, -1.43, .28, 4.66, 4.87; XR = .63; PISO = 2.03          # costado fijo, costado que se abre, chaflan de las esquinas, testero remetido, testero saliente y donde cambian
RIB = (-3.16, -1.05, 1.07, 3.15); PIE = (-4.04, -2.08, .02, 2.14, 4.07)          # nervios de la cuba y apoyos
NIV = [(PISO-.01, 1.29, 4.53), (2.36, XF, YH), (3.28, XF, YH), (3.49, 1.35, 4.79), (3.58, 1.35, 4.79)]          # seccion por fuera: z, costado, testero
DEN = [(PISO, 1.24, 4.38, -1.38), (2.34, 1.41, 4.60, -1.38), (3.20, 1.41, 4.60, -1.38), (3.50, 1.31, 4.60, -1.27), (3.60, 1.31, 4.60, -1.24)]          # y por dentro
GIRO, BIS, ANC, LEV = V((-.67, 0, 1.50)), V((.05, 0, 2.87)), V((-1.0, 0, 1.30)), V((-.56, 0, 3.05))          # eje del vuelco, bisagra del costado, y las dos puntas de la biela que lo abre
VUELCO = 45

def tira(P, a, b, za, zb, col, n, nu=1):
    """cuadrilatero entre dos segmentos horizontales: a y b son los puntos (x, y) abajo y arriba"""
    P.chapa((*a[0], za), (*a[1], za), (*b[1], zb), (*b[0], zb), nu, max(1, round(abs(zb-za)/.3)), col, n)
def caja(P):
    """la cuba, menos el costado que se abre"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; xl = lambda z: float(np.interp(z, [3.20, 3.50], [-1.38, -1.24]))
    for (z0, x0, y0), (z1, x1, y1) in zip(NIV, NIV[1:]):
        c = C; tira(P, ((x0, -y0+c), (x0, y0-c)), ((x1, -y1+c), (x1, y1-c)), z0, z1, '@lado', (1, 0, 0), 12)
        for e in (1, -1):
            tira(P, ((x0, e*(y0-c)), (x0-c, e*y0)), ((x1, e*(y1-c)), (x1-c, e*y1)), z0, z1, A, (1, e, 0)); tira(P, ((x0-c, e*y0), (XR, e*y0)), ((x1-c, e*y1), (XR, e*y1)), z0, z1, A, (0, e, 0), 2)
            r0, r1 = min(YR, y0), min(YR, y1); tira(P, ((XR, e*y0), (XR, e*r0)), ((XR, e*y1), (XR, e*r1)), z0, z1, A, (-1, 0, 0)); tira(P, ((XR, e*r0), (xl(z0), e*r0)), ((XR, e*r1), (xl(z1), e*r1)), z0, z1, A, (0, e, 0), 4)
    for (z0, x0, y0, l0), (z1, x1, y1, l1) in zip(DEN, DEN[1:]):
        c = C-.04; tira(P, ((x0, -y0+c), (x0, y0-c)), ((x1, -y1+c), (x1, y1-c)), z0, z1, I, (-1, 0, 0), 12)
        for e in (1, -1): tira(P, ((x0, e*(y0-c)), (x0-c, e*y0)), ((x1, e*(y1-c)), (x1-c, e*y1)), z0, z1, I, (-1, -e, 0)); tira(P, ((x0-c, e*y0), (l0, e*y0)), ((x1-c, e*y1), (l1, e*y1)), z0, z1, I, (0, -e, 0), 4); tira(P, ((l0-.001, e*y0), (xl(z0)-.001, e*YR)), ((l1-.001, e*y1), (xl(z1)-.001, e*YR)), z0, z1, A, (-1, 0, 0))
    z, x, y, l = DEN[0]; c = C-.04; P.chapa((l, -y, z), (x-c, -y, z), (x-c, y, z), (l, y, z), 5, 14, I, (0, 0, 1)); P.chapa((x-c, -y+c, z), (x, -y+c, z), (x, y-c, z), (x-c, y-c, z), 1, 12, I, (0, 0, 1))
    for e in (1, -1): P.add([(x-c, e*(y-c), z), (x, e*(y-c), z), (x-c, e*y, z)][::e], [(0, 1, 2)], I)
    # borde de arriba
    zt = ALTO-.075; xo, xi, yi, yo = 1.40, 1.29, 4.58, YH; k = .24
    P.box((xi, -yo+k+.04, zt), (xo, yo-k-.04, ALTO), A, bv)
    for e in (1, -1): a, b = sorted((e*yi, e*yo)); P.box((-1.10, a, zt), (xo-k-.02, b, ALTO), A, bv); P.prism([(xo, e*(yo-k-.06)), (xo-k-.04, e*yo), (xo-k-.04, e*yi), (xi-.06, e*yi), (xi, e*(yi-.06)), (xi, e*(yo-k-.06))], 'z', zt+.001, ALTO-.001, A)
    # nervios del costado fijo y bajos de la cuba
    for y in RIB if d2 else ():
        for w, a, b in ((.085, 1.86, 3.56), (.115, 1.86, 2.62)):
            q = [(z, x) for z, x, _ in NIV if a <= z <= b]; q = [(a, 1.27), *q]+([(b, XF)] if b < 3 else [(b, 1.35)]); s = .07 if w < .1 else .045; P.prism([(x+s, z) for z, x in q]+[(x-.02, z) for z, x in q[::-1]], 'y', y-w, y+w, A, .005 if d1 else 0)
        P.box((-1.36, y-.06, 1.86), (1.25, y+.06, PISO-.012), A, 0)
    P.box((1.12, -4.45, 1.84), (1.26, 4.45, PISO-.012), A, bv); P.box((-1.37, -4.45, 1.84), (-1.23, 4.45, PISO-.012), A, bv); P.box((-1.24, -4.43, 1.90), (1.13, 4.43, PISO-.014), A, 0)
    for e in (1, -1): a, b = sorted((e*4.36, e*4.52)); P.box((-1.36, a, 1.842), (1.25, b, PISO-.013), A, bv)
    for y in PIE:                                                                 # orejas por las que se apoya y gira
        for s in (1, -1): P.prism([(s*.67-.19, 1.90), (s*.67+.19, 1.90), (s*.67+.07, 1.47), (s*.67-.07, 1.47)], 'y', y-.05, y+.05, A, .008 if d1 else 0)
    # testeros: visera que tapa la palanca del costado
    for e in (1, -1):
        a, b = sorted((e*(YH-.018), e*YH)); P.prism([(-1.08, zt-.002), (XR+.01, zt-.002), (XR+.01, 2.92), (XR-.10, 2.76), (-.22, 2.42), (-.34, 2.46), (-.34, 2.80), (-1.08, 3.25)], 'y', a, b, A); a, b = sorted((e*(YR-.01), e*(YH-.024))); P.box((-1.075, a, zt-.012), (XR+.01, b, zt+.004), A, 0)
        for x in (-.9, .12, .52) if d2 else (): P.box((x-.03, a, 2.84 if x > -.5 else 3.18), (x+.03, b, zt-.02), A, 0) if x != .12 else P.cyl((x-.07, e*(YR-.01), BIS.z), (x-.07, e*(YH+.02), BIS.z), .075, 14, A)
    for y in (-2.1, 0, 2.1) if d1 else (): P.box((1.255, y-.05, 1.86), (1.275, y+.05, 1.99), 'negro', 0)
def costado(P):
    """el costado que se abre: chapa con sus nervios, colgada de dos palancas a los testeros"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; Y = YR+.02; pf = [(XC, 1.97), (XC, 3.22), (XC+.14, 3.52), (XC+.17, 3.62)]; g = .045
    for (x0, z0), (x1, z1) in zip(pf, pf[1:]):
        n = V((z0-z1, 0, x1-x0)); tira(P, ((x0, -Y), (x0, Y)), ((x1, -Y), (x1, Y)), z0, z1, '@lado', n, 12); tira(P, ((x0+g, -Y), (x0+g, Y)), ((x1+g, -Y), (x1+g, Y)), z0, z1, I, -n, 12)
        for e in (1, -1): P.chapa((x0, e*Y, z0), (x0+g, e*Y, z0), (x1+g, e*Y, z1), (x1, e*Y, z1), 1, 1, A, (0, e, 0))
    P.box((XC-.03, -Y-.012, 1.945), (XC+g+.01, Y+.012, 1.985), A, bv); P.box((XC+.13, -Y-.012, 3.565), (XC+.235, Y+.012, ALTO), A, bv)
    for y in RIB if d2 else ():
        for w, b, s in ((.085, 9, .07), (.115, 2.62, .045)): q = [(x, min(z, b)) for x, z in pf if z < b or b > 9]; q = [(x, z) for x, z in pf] if b == 9 else [(XC, 1.97), (XC, b)]; P.prism([(x-s, z) for x, z in q]+[(x+.02, z) for x, z in q[::-1]], 'y', y-w, y+w, A, .005 if d1 else 0)
    for z in (2.45, 2.95) if d2 else (): P.box((XC-.035, -Y, z-.03), (XC+.01, Y, z+.03), A, 0)
    for e in (1, -1):                                                            # palanca: bisagra, anclaje de la biela y union con la chapa
        y = e*(YR+.075); P.viga((BIS.x, y, BIS.z), (LEV.x, y, LEV.z), .17, .05, (0, e, 0), A, .01 if d1 else 0); P.viga((LEV.x, y, LEV.z), (XC+.10, y, 3.16), .17, .05, (0, e, 0), A, .01 if d1 else 0); P.viga((LEV.x+.05, y, LEV.z-.02), (XC+.05, y, 2.40), .12, .045, (0, e, 0), A, 0)
        a, b = sorted((e*(YR+.026), e*(YR+.115))); P.box((XC+.004, a, 2.0), (XC+.16, b, 3.24), A, bv)
        for p in (BIS, LEV) if d2 else (): P.cyl((p.x, e*(YR+.02), p.z), (p.x, e*(YR+.19), p.z), .055, 12, 'hierro')
def bielas(P):
    """una en cada testero: sujeta la palanca al bastidor, y al volcar la cuba tira del costado"""
    for e in (1, -1):
        y = e*(YR+.145); u = (LEV-ANC).normalized(); a = V((ANC.x, y, ANC.z)); b = V((LEV.x, y, LEV.z)); P.cyl(a, a+u*.95, .055, 14, B); P.cyl(a+u*.95, b, .034, 10, 'acero'); P.lathe(a+u*.90, u, [(.056, 0), (.075, .01), (.075, .09), (.036, .10)], 14, B) if P.lv < 2 else None
        for p in (a, b) if P.lv < 2 else (): P.cyl(p-V((0, .035, 0)), p+V((0, .035, 0)), .075, 14, B)

def detalles(P):
    """bastidor y todo lo que no vuelca"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; ye = YT-.10
    for s in (1, -1):
        X = (s, 0, 0); P.chapa((s*XW, -ye, ZW), (s*XW, ye, ZW), (s*XW, ye, ZB), (s*XW, -ye, ZB), 14, 1, '@lado', X); P.box((s*(XW-.018), -ye, ZW), (s*(XW-.005), ye, ZB), R, 0)
        for z in (ZW, ZB-.02): P.box((s*(XW-.12), -ye, z), (s*(XW+.10), ye, z+.02), R, bv)
        for y in (-4.86, -3.55, -2.75, 2.75, 3.55, 4.86) if d2 else (): P.prism([(s*(XW-.002), ZW+.01), (s*(XW+.05), ZW+.01), (s*(XW+.095), ZB-.01), (s*(XW-.002), ZB-.01)], 'y', y-.006, y+.006, R)
        for e in (1, -1):                                                        # caja de apoyo sobre el bogie, en trapecio
            y = e*PIVOTES/2; P.prism([(y-.17, ZB-.01), (y+.17, ZB-.01), (y+.27, ZW-.05), (y-.27, ZW-.05)], 'x', s*(XW-.05), s*(XW+.115), R, .01 if d1 else 0); pl.gancho(P, XW+.09, e*4.55, .97, s)
        for y in PIE: P.prism([(s*.67-.13, ZB-.01), (s*.67+.13, ZB-.01), (s*.67+.06, 1.60), (s*.67-.06, 1.60)], 'y', y+.055, y+.085, R); P.prism([(s*.67-.13, ZB-.01), (s*.67+.13, ZB-.01), (s*.67+.06, 1.60), (s*.67-.06, 1.60)], 'y', y-.085, y-.055, R); P.cyl((s*.67, y-.11, 1.50), (s*.67, y+.11, 1.50), .045, 12, 'hierro')
        z = 1.53                                                                 # barra de los cerrojos, con sus palancas: solo en el lado que no vuelca
        if s > 0: P.cyl((s*1.05, -3.30, z), (s*1.05, 3.30, z), .04, 12, B)
        for y in RIB if d2 and s > 0 else (): P.box((s*1.05-.055, y-.05, ZB-.01), (s*1.05+.055, y+.05, z+.055), R, .008 if d1 else 0); P.viga((s*1.05, y+.10, z), (s*1.15, y+.10, z+.27), .07, .03, (0, 1, 0), B, .004)
        P.viga((s*1.10, .35, z), (s*1.10, .35, 1.02), .06, .02, X, 'amarillo', .003) if d2 and s > 0 else None
        P.prism([(-.92, ZB-.02), (-.45, ZB-.02), (-.55, ZW-.12), (-.62, ZW-.12), (-.64, 1.20), (-.73, 1.20), (-.75, ZW-.12), (-.82, ZW-.12)], 'x', s*(XW+.10), s*(XW+.12), R)          # soporte y peldano del centro
        P.box((s*(XW+.02), -.86, .60), (s*(XW+.26), -.50, .625), B, .004)
        for y in (-.80, -.56) if d2 else (): P.box((s*(XW+.10), y-.02, .60), (s*(XW+.12), y+.02, ZW-.10), R, 0)
        if d2: P.box((s*(XW+.01), .72, .66), (s*(XW+.05), 1.02, .92), R, bv); P.viga((s*(XW+.07), .88, .82), (s*(XW+.07), .98, .70), .035, .012, X, 'amarillo', .003); P.viga((s*(XW+.05), .62, 1.30), (s*(XW+.05), .62, .55), .035, .016, X, 'amarillo', .003)
    P.lathe((XW+.27, 1.10, 1.20), (0, 1, 0), [(.004, 0), (.13, .02), (.20, .08), (.20, 1.24), (.13, 1.30), (.004, 1.32)] if d2 else [(.19, 0), (.19, 1.32)], 20, B)          # deposito para volcar
    for y in (1.42, 2.10) if d2 else (): P.lathe((XW+.27, y-.025, 1.20), (0, 1, 0), [(.202, 0), (.212, 0), (.212, .05), (.202, .05)], 20, R, False); P.box((XW-.01, y-.025, ZB-.03), (XW+.27, y+.025, ZB-.008), R, 0)
    for y in (-1.7, 0, 1.7) if d2 else (0,): P.box((-XW+.01, y-.05, ZW+.02), (XW-.01, y+.05, ZB-.02), R, 0)
    for e in (1, -1):
        P.box((-XW+.012, e*PIVOTES/2-.22, ZW-.03), (XW-.012, e*PIVOTES/2+.22, ZB-.02), R, 0); P.cyl((0, e*PIVOTES/2, .80), (0, e*PIVOTES/2, .93), .20, 16, B); a, b = sorted((e*YT, e*(YT-.12))); P.box((-1.10, a, .90), (1.10, b, ZB+.002), R, .01 if d1 else 0)
        P.box((-.16, min(e*3.3, e*5.2), ZW+.03), (.16, max(e*3.3, e*5.2), ZB-.025), B, 0)
        for y in (e*4.95,): P.box((-XW, y-.17, ZB-.004), (XW, y+.17, ZB+.012), B, 0)
        P.box((ANC.x-.07, e*(YR+.05), ANC.z-.10), (ANC.x+.07, e*(YR+.10), ANC.z+.12), R, 0) if d2 else None
    for x in (-.30, .30): P.cyl((x, -1.3, 1.15), (x, 1.3, 1.15), .13, 16, B)                      # cilindros de volcar, entre los largueros
    for i, M in enumerate((pl.Matrix(), pl.ROT)):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.06, 'redondo'); pl.enganche(P, -YT, 1.04); pl.estribo(P, 1.36, -YT+.18, .98, 1)
        if d2: P.tube([(1.06, -YT+.03, ZB-.02), (1.06, -YT+.03, 2.05), (1.06, -YT+.30, 2.05), (1.06, -YT+.30, ZB-.02)], .018, 8, R, bend=.08) if i else None
    P.M = pl.Matrix(); y = -YT+.03                                               # plataforma del extremo 1, con barandilla y manivela del freno
    P.tube([(-1.05, y, ZB-.02), (-1.05, y, 2.36), (1.05, y, 2.36), (1.05, y, ZB-.02)], .021, 8, R, bend=.12)
    for s in (1, -1): P.tube([(s*1.05, y, 2.36-.16), (s*1.05, -4.98, 2.20), (s*1.05, -4.98, ZB-.02)], .019, 8, R, bend=.08)
    if d2:
        P.cyl((-1.05, y, 1.76), (1.05, y, 1.76), .015, 6, R); P.cyl((.56, y, ZB), (.56, y, 2.36), .017, 6, R)
        for s in (1, -1): P.cyl((s*1.05, y, 1.76), (s*1.05, -4.98, 1.76), .015, 6, R)
        P.box((-.73, y-.02, ZB), (-.63, y+.07, 2.45), R, bv); P.cyl((-.68, y+.03, 2.45), (-.68, y+.03, 2.60), .02, 8, 'acero'); P.viga((-.68, y+.03, 2.60), (-.50, y+.03, 2.60), .035, .014, (0, 0, 1), 'hierro', .003); P.cyl((-.51, y+.03, 2.60), (-.51, y+.03, 2.73), .016, 8, 'hierro')
        P.tube([(.38, -YT+.03, .92), (.38, -4.9, .88), (.55, -4.5, .885), (.55, 4.5, .885), (.38, 4.9, .88), (.38, YT-.03, .92)], .02, 7, B, bend=.15)
        P.cyl((-.45, .5, .78), (-.45, 1.1, .78), .15, 16, B); P.cyl((-.45, 1.1, .78), (-.45, 1.5, .78), .025, 8, 'acero'); P.box((-.60, .55, .85), (-.30, 1.0, ZW+.02), B, 0)
        for e in (1, -1): P.viga((0, e*.6, .72), (0, e*2.2, .62), .05, .025, (0, 0, 1), B, 0)

def bogie(P):
    """bogie de chapa estampada con ventanas ovaladas y ballestas a la vista; origen en el pivote"""
    d1, d2 = P.lv == 0, P.lv < 2; RR = pl.RR
    for s in (1, -1):
        X = (s, 0, 0); q = [(-1.55, .87), (-1.69, .76), (-1.69, .42), (-1.56, .29), (-.30, .27), (0, .24), (.30, .27), (1.56, .29), (1.69, .42), (1.69, .76), (1.55, .87), (.34, .87), (.22, .82), (-.22, .82), (-.34, .87)]; P.prism(q, 'x', s*1.0, s*1.022, B)
        for a, b in zip(q, q[1:]+q[:1]) if d2 else (): P.viga((s*1.045, *a), (s*1.045, *b), .11, .016, (0, -(b[1]-a[1]), b[0]-a[0]), B, 0)          # pestana estampada
        for y in (-EMP/2, EMP/2):
            for k in (-1, 1):                                                    # ventanas, a los lados de la caja
                c = y+k*.43
                if d2: n = 14 if d1 else 8; o = [(c+.115*cos(2*pi*i/n), .52+.15*sin(2*pi*i/n)) for i in range(n)]; P.prism(o, 'x', s*1.020, s*1.026, 'negro'); [P.viga((s*1.03, *o[i]), (s*1.03, *o[(i+1) % n]), .022, .014, (0, o[i][0]-c, o[i][1]-.52), B, 0) for i in range(n) if d1]
            P.box((s*1.0, y-.13, RR-.14), (s*1.20, y+.13, RR+.13), B, .02); P.lathe((s*1.195, y, RR), X, [(.115, 0), (.115, .035), (.09, .055), (.045, .06), (.004, .062)] if d2 else [(.115, 0), (.004, .06)], 16, B)
            if d1: [P.bolt((s*1.235, y+.085*cos(a), RR+.085*sin(a)), X, .013, 'hierro') for a in (pi/4+pi/2*k for k in range(4))]
            n = 7 if d1 else 1; L = .56; h = lambda t: -.10*(t/L)**2                # ballesta, con las puntas caidas
            for i in range(n):
                g = .015 if d1 else .10; z = RR+.15+g*i; l = L*(.30+.70*(i+1)/n) if d1 else L; w = [-l, -l*.6, 0, l*.6, l]; P.prism([(y+t, z+h(t)) for t in w]+[(y+t, z+h(t)+g-.002) for t in w[::-1]], 'x', s*1.06, s*1.16, 'muelle')
            P.box((s*1.045, y-.05, RR+.12), (s*1.175, y+.05, RR+.285), B, .006)
            for k in (-1, 1) if d2 else (): P.viga((s*1.11, y+k*(L-.01), RR+.17), (s*1.11, y+k*(L+.10), RR+.33), .10, .05, (0, 1, 0), B, .004); P.box((s*1.02, y+k*(L+.10)-.05, RR+.29), (s*1.17, y+k*(L+.10)+.05, RR+.40), B, .005)
            for k in (1, -1) if d2 else (): c = y+k*(RR+.03); P.box((s*.79, min(c, c+k*.05), RR-.16), (s*.88, max(c, c+k*.05), RR+.14), 'zapata', .006); P.viga((s*.835, c+k*.05, RR), (s*.835, c+k*.10, .80), .05, .03, X, B, .003)
        P.box((s*.72, -.15, .80), (s*.95, .15, .915), B, .012)
    P.box((-1.0, -.24, .46), (1.0, .24, .80), B, .02); P.cyl((0, 0, .78), (0, 0, .84), .24, 18, B)
    for e in (1, -1):
        P.box((-1.0, e*1.60-.03, .62), (1.0, e*1.60+.03, .84), B, .006)
        if d2: [P.cyl((-.80, e*k, RR-.02), (.80, e*k, RR-.02), .028, 8, B) for k in (.37, 1.44)]
# ================= CARGA Y VUELCO =================
def alto(x, y): return 3.50-.20*abs(x-.02)**1.5+.13*math.exp(-((y-1.7)/1.3)**2)+.16*math.exp(-((y+1.9)/1.2)**2)-.16*max(0, abs(y)-3.7)
def carga(lv):
    nx, ny = ((22, 74), (10, 34), (4, 14))[lv]; vs, v0, uv = [], [], []; m = .02
    lado = lambda z: float(np.interp(z, [d[0] for d in DEN], [d[1] for d in DEN])); f = lambda x, y: alto(x, y)+(.10*noise.fractal(V((x*1.6, y*1.3, 5.)), .8, 2., 4) if lv < 2 else 0)
    for j in range(ny+1):
        y = (j/ny*2-1)*(4.60-m); c = max(0, abs(y)-(4.60-C+.04))
        for i in range(nx+1): u = i/nx; z = min(f(-1.38+u*2.7, y), 3.57+.22*min(1, 6*u*(1-u), (4.6-abs(y))/.5)); a, b = -1.38+m+max(0, z-3.2)*.45, lado(z)-m-c; x = a+u*(b-a); vs.append((x, y, z)); y_ = y*4.36/4.60; v0.append((-1.36+u*(1.20-max(0, abs(y_)-4.13)+1.36), y_, PISO-.012)); uv.append((x/1.2, y/1.2))
    W = nx+1; fs = [(j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i) for j in range(ny) for i in range(nx)]; plano = set()
    if lv == 0:                                                                  # pedruscos sueltos
        g = np.random.default_rng(3); q = [V(p).normalized() for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (.6, .6, .5), (-.6, .5, .6), (.5, -.6, .6), (-.6, -.6, -.4))]; from scipy.spatial import ConvexHull
        for _ in range(260):
            k = int(g.integers(2, ny-1))*W+int(g.integers(1, nx)); r = g.uniform(.035, .10); R_ = pl.Matrix.Rotation(g.uniform(0, 6.28), 3, V(g.normal(size=3)).normalized()); p = [R_ @ a*r*g.uniform(.7, 1.15) for a in q]; H = ConvexHull(np.array([a[:] for a in p])); b = len(vs); o = V(vs[k])+V((0, 0, r*.25))
            for a in p: vs.append(tuple(o+a)); v0.append((v0[k][0]+a.x*.5, v0[k][1]+a.y*.5, PISO-.03+a.z*.05)); uv.append(((o.x+a.x)/1.2+a.z, (o.y+a.y)/1.2+a.z))
            for t, n in zip(H.simplices, H.equations): t = [int(i) for i in t]; e = (p[t[1]]-p[t[0]]).cross(p[t[2]]-p[t[0]]).dot(V(n[:3])); plano.add(len(fs)); fs.append(tuple(b+i for i in (t if e > 0 else t[::-1])))
    return pl.malla_carga(vs, v0, fs, uv, pl.mat_granel(SAL, 'Mineral'), plano)
def postura(t):
    """angulos, en sentido contrario a las agujas mirando desde -Y, con la cuba volcada t (de 0 a 1): cuba, costado respecto de ella y biela. La biela mide siempre lo mismo, y de ahi sale lo que se abre el costado"""
    r = lambda p, a: V((p.x*cos(a)-p.z*sin(a), 0, p.x*sin(a)+p.z*cos(a))); g = math.radians(VUELCO)*t; h = GIRO+r(BIS-GIRO, g); d = ANC-h; b, L = (LEV-BIS).length, (LEV-ANC).length; k = math.acos((d.length_squared+b*b-L*L)/(2*d.length*b))
    an = lambda v: math.atan2(v.z, v.x) % (2*pi); w = an(d)-k; q = h+V((b*cos(w), 0, b*sin(w))); return g, w-an(LEV-BIS)-g, an(q-ANC)-an(LEV-ANC)
def pistas(O):
    n = 'Caja_abrir'; K = [(f, postura((lambda v: v*v*(3-2*v))((f-1)/90))) for f in range(1, 92, 6)]; C_ = [O['Costado'].location.copy(), O['Bielas'].location.copy()]          # un giro positivo alrededor de Y lleva Z hacia X
    pl.girar(O['Caja'], n, [(f, GIRO, (0, -g, 0)) for f, (g, _, _) in K]); pl.girar(O['Costado'], n, [(f, C_[0], (0, -c, 0)) for f, (_, c, _) in K]); pl.girar(O['Bielas'], n, [(f, C_[1], (0, -b, 0)) for f, (_, _, b) in K])
    pl.girar(O['Carga'], n, [(f, GIRO-pl.Matrix.Rotation(-g, 3, 'Y') @ GIRO, (0, -g, 0)) for f, (g, _, _) in K])          # el mineral acompana a la cuba
def pintada(f):
    """las caras grandes de testeros y esquinas toman la pintura del costado, por donde no hay rotulos: asi los churretes caen de arriba abajo sin repetirse"""
    def g(P):
        fin = f(P)
        for i, c in enumerate(P.c):
            if c != A: continue
            q = [V(P.v[k]) for k in P.f[i]]; n = sum(((q[k]-q[0]).cross(q[k+1]-q[0]) for k in range(1, len(q)-1)), V())/2; l = n.length
            if l > .05 and abs(n.z) < .6*l and abs(n.x) < .9*l: P.uvq[i] = [tex.uv_lado(3.0+(v.x+1.5)*.8, v.z, 1) for v in q]; P.c[i] = '#uv'
        return fin
    return g
def colgar(o): o.parent = next(c for c in o.parent.children if c.name.split('.')[0] == 'Caja'); o.location = BIS-GIRO
PARTES = {'Caja': pl.en_zonas(pintada(caja), tex), 'Costado': pl.en_zonas(pintada(lambda P: costado(P) or colgar), tex), 'Bielas': bielas, 'Detalles': pl.en_zonas(detalles, tex)}
if __name__ == '__main__': pl.generar('OBB_Fansx', 'Fansx', SAL, tex, PIVOTES, PARTES, carga, pistas=pistas, giros={'Caja': GIRO, 'Costado': BIS, 'Bielas': ANC}, rodaje=(bogie, (-EMP/2, EMP/2)))
