"""Frigorifico de hielo Ibbs de Interfrigo (UIC 571-3), de dos ejes: geometria en tres niveles de detalle. El rodaje es el de la M1 y lo demas comun, el de la MMC3.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril.
r = posicion a lo largo hacia la derecha de quien mira cada costado: los dos son iguales, girados 180 grados."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente'))
import abierto as ab; from abierto import pl, de, V, sin, cos, pi, B, R; tex = pl.co.cargar('texturas_ibbs', AQUI+'/texturas.py').tex
# ---- medidas de la norma UIC 571-3 (ver README)
TOPES, EMPATE, LARGO, ANCHO, PUERTA, ALTOP = 14.02, 8.0, 10.5, 2.57, 2.70, 1.90
# ---- medidas supuestas
YT = TOPES/2-.62; YB = YT-.02; XI = ANCHO/2; XE = XI+.15; ZC, PISO, ZH, TI, ZA, ZR, ZD = 1.09, 1.30, 3.20, 3.34, 3.42, 3.64, 4.06          # caja: canto bajo, piso, dintel, techo de dentro, alero, techo y cajon del hielo
YI = LARGO/2; W = PUERTA/2; XO = XE+.024; FUERA, CORRE = .19, 2.86                # tabique del hielo; media puerta; cara de la hoja; lo que sale y lo que corre
def perfil(lv): q = [(XE, ZA), (XE-.03, ZA+.07), (XE-.17, ZA+.15)]+[(1.0-.25*i, ZR-.07*((1.0-.25*i)/1.26)**2) for i in range(4 if lv == 0 else 0)]+[(0, ZR)]; q = q if lv < 2 else [q[0], q[2], q[-1]]; return q+[(-x, z) for x, z in q[-2::-1]]
def panel(P, s, a, b, z0, z1, x, col, d): a, b = sorted((s*a, s*b)); P.chapa((s*x, a, z0), (s*x, b, z0), (s*x, b, z1), (s*x, a, z1), max(1, round((b-a)/(.8, 1.6, 9)[P.lv])), (4, 2, 1)[P.lv] if z1-z0 > 1 else 1, col, (s*d, 0, 0))
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; A = perfil(P.lv); ny = (12, 6, 1)[P.lv]
    for (a, za), (b, zb) in zip(A, A[1:]): n = V((zb-za, 0, a-b)); P.chapa((a, -YB, za), (a, YB, za), (b, YB, zb), (b, -YB, zb), ny, 1, R, n)
    for e in (1, -1):                                                            # testeros
        y = e*YB; P.chapa((-XE, y, ZC), (XE, y, ZC), (XE, y, ZA), (-XE, y, ZA), (4, 2, 1)[P.lv], (4, 2, 1)[P.lv], R, (0, e, 0)); P.add([(x, y, z) for x, z in (A if e < 0 else A[::-1])], [tuple(range(len(A)))], R)
    P.chapa((-XE, -YB, ZC), (XE, -YB, ZC), (XE, YB, ZC), (-XE, YB, ZC), (2, 1, 1)[P.lv], ny, B, (0, 0, -1))
    for s in (1, -1):
        if not d2: panel(P, s, -YB, YB, ZC, ZA, XE, '@lado', 1); puerta(P, s); continue
        for a, b, z0, z1 in ((-YB, -W, ZC, ZA), (W, YB, ZC, ZA), (-W, W, ZH, ZA), (-W, W, ZC, PISO)): panel(P, s, a, b, z0, z1, XE, '@lado', 1)
        for a, b, z0, z1 in ((-YI, -W, PISO, TI), (W, YI, PISO, TI), (-W, W, ZH, TI)): panel(P, s, a, b, z0, z1, XI, '@int', -1)
        for y in (W, -W): P.chapa((s*XI, y, PISO), (s*XE, y, PISO), (s*XE, y, ZH), (s*XI, y, ZH), 1, 1, 'goma', (0, -y, 0))          # hueco de la puerta, con su goma
        P.chapa((s*XI, -W, ZH), (s*XE, -W, ZH), (s*XE, W, ZH), (s*XI, W, ZH), 1, 1, 'goma', (0, 0, -1)); P.chapa((s*XI, -W, PISO), (s*XE, -W, PISO), (s*XE, W, PISO), (s*XI, W, PISO), 1, 1, 'acero', (0, 0, 1))
    if d2:                                                                       # interior: piso de rejilla, techo y tabiques del hielo
        P.chapa((-XI, -YI, PISO), (XI, -YI, PISO), (XI, YI, PISO), (-XI, YI, PISO), 2, (8, 4)[P.lv], '@rejilla', (0, 0, 1)); P.chapa((-XI, -YI, TI), (XI, -YI, TI), (XI, YI, TI), (-XI, YI, TI), 2, (8, 4)[P.lv], '@int', (0, 0, -1))
        for e in (1, -1):
            P.chapa((-XI, e*YI, PISO), (XI, e*YI, PISO), (XI, e*YI, TI), (-XI, e*YI, TI), 2, 3, '@int', (0, -e, 0))
            if d1: [P.box((-1.1, min(e*(YI-.004), e*(YI-.03)), z), (1.1, max(e*(YI-.004), e*(YI-.03)), z+.10), 'acero', 0) for z in (1.42, 1.60, 2.92, 3.10)]          # rejillas del aire
    for s in (1, -1):
        X = (s, 0, 0); a, b = sorted((-s*(W+.10), s*(W+CORRE-.10))); xa, xb = sorted((s*(XE-.002), s*(XE+.050)))
        P.box((xa, a, ZH+.085), (xb, b, ZH+.145), R, bv); P.box((xa, a, 1.125), (xb, b, 1.165), 'hierro', bv)          # guias de arriba y de abajo
        if d2:
            P.box((min(xa, s*(XE+.10)), a, ZH+.146), (max(xa, s*(XE+.10)), b, ZH+.160), R, 0)          # vierteaguas
            for e in (1, -1): y = e*(YB-.04); P.box((s*(XE-.05), y-.052, ZC+.01), (s*(XE+.010), y+.052, ZA-.01), R, bv); P.tube([(s*(XE+.004), y-e*.18, 1.35), (s*(XE+.075), y-e*.18, 1.35), (s*(XE+.075), y-e*.18, 2.05), (s*(XE+.004), y-e*.18, 2.05)], .013, 6, R, bend=.04)          # esquinas y asideros
    for e in (1, -1):
        y = e*YB; f = lambda a, b: sorted((y+e*a, y+e*b))
        if d2:
            for z in (ZC+.03, ZA-.06): a, b = f(-.002, .020); P.box((-XE+.02, a, z), (XE-.02, b, z+.06), R, bv)
            a, b = f(-.002, .016); P.box((-.16, a, 2.36), (.16, b, 2.52), R, bv); P.tube([(-.09, y+e*.014, 2.44), (-.09, y+e*.06, 2.44), (.09, y+e*.06, 2.44), (.09, y+e*.014, 2.44)], .010, 6, 'hierro', bend=.02)
            for x in (-1.05, -.35, .35, 1.05): a, b = f(-.002, .030); P.box((x-.05, a, 1.20), (x+.05, b, 1.29), 'hierro', bv)          # desagues del hielo
            for x in (1.24, -1.24): P.box((x-.05, *f(-.002, .05)[:1], 1.86), (x+.05, f(-.002, .05)[1], 1.875), 'hierro', 0)
            P.tube([(e*-1.18, y+e*.01, 3.30), (e*-1.18, y+e*.09, 3.30), (e*-1.18, y+e*.09, 1.38), (e*-1.18, y+e*.01, 1.38)], .012, 6, R, bend=.04)
        q = lambda k, x, a, b, z: [(-x, e*a, z), (x, e*a, z), (x, e*b, z), (-x, e*b, z)][::1 if e > 0 else -1]          # cajon de las trampillas del hielo
        l = [q(0, 1.16, YI-.72, YB-.10, ZA+.10), q(1, 1.16, YI-.72, YB-.10, ZR-.03), q(2, .84, YI-.36, YB-.36, ZD)]; P.loft(l, R); P.add([(x*.995, y_, z+.004) for x, y_, z in l[2]], [(0, 1, 2, 3)], '@chapa')
        if d2:
            for s in (1, -1): a, b = sorted((s*.03, s*.80)); P.box((a, min(e*(YI-.30), e*(YB-.42)), ZD-.01), (b, max(e*(YI-.30), e*(YB-.42)), ZD+.035), '@chapa', .008 if d1 else 0); P.tube([(s*.30, e*(YI+.02), ZD+.03), (s*.30, e*(YI+.02), ZD+.08), (s*.50, e*(YI+.02), ZD+.08), (s*.50, e*(YI+.02), ZD+.03)], .010, 6, 'hierro', bend=.02)
    if d1: [P.loft([[(x*1.0004, y-.02, z+.008), (x*1.0004, y+.02, z+.008), (x, y+.02, z-.01), (x, y-.02, z-.01)] for x, z in A[1:-1]], R) for y in (-3.6, -2.4, -1.2, 0, 1.2, 2.4, 3.6)]          # juntas del techo
def puerta(P, s):
    """hoja gruesa que encaja en su hueco: sale hacia fuera y corre a la derecha"""
    d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); bv = .004 if d1 else 0; w, z0, z1 = W+.05, PISO-.05, ZH+.05; xi = XE+.006
    P.chapa((s*XO, -w, z0), (s*XO, w, z0), (s*XO, w, z1), (s*XO, -w, z1), (3, 2, 1)[P.lv], (3, 2, 1)[P.lv], '@lado', X)
    for y in (w, -w): P.chapa((s*xi, y, z0), (s*XO, y, z0), (s*XO, y, z1), (s*xi, y, z1), 1, 1, R, (0, y, 0))
    for z, n in ((z0, -1), (z1, 1)): P.chapa((s*xi, -w, z), (s*XO, -w, z), (s*XO, w, z), (s*xi, w, z), 1, 1, R, (0, 0, n))
    if not d2: return
    P.chapa((s*xi, -w, z0), (s*xi, w, z0), (s*xi, w, z1), (s*xi, -w, z1), 1, 1, 'goma', (-s, 0, 0)); a, b = sorted((s*(XI+.008), s*(xi+.006))); P.box((a, -W+.018, PISO+.012), (b, W-.018, ZH-.018), '@int', .01 if d1 else 0)
    for r in (-W+.03, W-.03):                                                    # barras de cierre con sus soportes
        y = s*r; P.cyl((s*(XO+.028), y, z0-.03), (s*(XO+.028), y, z1+.03), .014, (10, 6, 4)[P.lv], 'hierro')
        for z in (z0+.10, 1.80, 2.55, z1-.10): P.box((min(s*(XO-.002), s*(XO+.046)), y-.035, z-.03), (max(s*(XO-.002), s*(XO+.046)), y+.035, z+.03), R if z != 1.80 else 'hierro', bv)
        P.viga((s*(XO+.036), y, 1.62), (s*(XO+.036), y-s*(.34 if r > 0 else -.34), 1.58), .036, .014, X, 'hierro', bv)
        for z in (z0-.02, z1+.02): P.box((min(s*(XE+.052), s*(XO+.05)), y-.05, z-.022), (max(s*(XE+.052), s*(XO+.05)), y+.05, z+.022), 'hierro', bv)          # patines
    P.box((min(s*(XO-.002), s*(XO+.05)), -.11, 1.52), (max(s*(XO-.002), s*(XO+.05)), .11, 1.68), 'hierro', .01 if d1 else 0); P.viga((s*(XO+.052), 0, 1.60), (s*(XO+.052), -s*.24, 1.72), .034, .014, X, 'hierro', bv)          # cerradura
    y = -s*(W-.30); P.tube([(s*XO, y, 1.95), (s*(XO+.06), y, 1.95), (s*(XO+.06), y, 2.30), (s*XO, y, 2.30)], .011, 6, 'hierro', bend=.02)
def detalles(P):
    """bastidor pardo con su viga armada, estribos, topes, enganche y rodaje"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; ZB = ab.ZB; zp = ZC-.012; xl = 1.04; ys = (-5.6, -2.7, -1.35, 0, 1.35, 2.7, 5.6)
    for s in (1, -1):
        X = (s, 0, 0); xt = s*(XE-.09)
        for z0, z1, a in ((ZB, ZB+.018, .055), (zp-.018, zp, .055), (ZB, zp, .008)): P.box((s*xl-a, -YT+.03, z0), (s*xl+a, YT-.03, z1), B, 0)
        P.box((s*(XE-.13), -YT+.02, zp-.10), (s*(XE-.015), YT-.02, zp), B, bv)
        for a, b in (((-3.0, .99), (-2.45, .60)), ((-2.45, .60), (2.45, .60)), ((2.45, .60), (3.0, .99))): P.viga((xt, *a), (xt, *b), .09, .07, (0, -(b[1]-a[1]), b[0]-a[0]), B, bv)          # viga armada, a la vista en el costado
        for y in (-1.35, 0, 1.35): P.box((xt-.03, y-.04, .62), (xt+.03, y+.04, zp-.08), B, bv)
        for y in ys if d2 else (): P.prism([(s*xl, .95), (s*(xl+.05), .95), (s*(XE-.03), zp-.06), (s*(XE-.03), zp), (s*xl, zp)], 'y', y-.012, y+.012, B)
        P.box((min(s*(XE-.10), s*(XE+.12)), -s*.75-.55, .52), (max(s*(XE-.10), s*(XE+.12)), -s*.75+.55, .55), B, bv) if d2 else None          # estribo bajo la puerta
        for y in (-s*.75-.5, -s*.75+.5) if d2 else (): P.viga((s*(XE-.02), y, .54), (s*(XE-.09), y, .62), .05, .012, (0, 1, 0), B, 0)
        for e in (1, -1): pl.gancho(P, XE-.012, e*5.35, 1.0, s)
    P.box((-.13, -YT+.04, .95), (.13, YT-.04, zp), B, 0)
    for y in ys if d2 else (-2.7, 2.7): P.box((-1.03, y-.045, .97), (1.03, y+.045, zp), B, 0)
    for e in (1, -1): a, b = sorted((e*YT, e*(YT-.05))); P.box((-XE+.01, a, .86), (XE-.01, b, zp), B, bv)
    if d2: P.tube([(.42, -YT+.03, .90), (.42, -5.0, .90), (.30, -4.7, .90), (.30, 4.7, .90), (.42, 5.0, .90), (.42, YT-.03, .90)], .02, 7, B, bend=.12)
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect', B); pl.enganche(P, -YT, 1.0, B); pl.estribo(P, XE, -YT+.16, .95, 1, B)
    P.M = pl.Matrix(); de.freno(P, .1, ZB+.05); [de.suspension(P, y, ZB, 1.0, B) for y in (-EMPATE/2, EMPATE/2)]; pl.volante(P, (XE-.02, 3.35, .82), .19, 1, 'amarillo', .3)
def pistas(O):
    su = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))
    for s, l in ((1, 'izq'), (-1, 'der')): pl.mover(O[f'Puertas_{l}_1'], f'Puertas_{l}_1_abrir', [(f, (s*FUERA*su((f-1)/15), s*CORRE*su((f-13)/48), 0)) for f in range(1, 62, 4)])
PARTES = {'Caja': pl.en_zonas(caja, tex), 'Detalles': detalles, **{f'Puertas_{l}_1': (lambda P, s=s: P.lv < 2 and puerta(P, s)) for s, l in ((1, 'izq'), (-1, 'der'))}}
if __name__ == '__main__': pl.generar('Interfrigo_Ibbs', 'Ibbs', SAL, tex, EMPATE, PARTES, PISO, de.R2, pistas)
