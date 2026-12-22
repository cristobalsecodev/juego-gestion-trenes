"""Plataforma portabobinas Renfe MMB (Shhmms): geometria en tres niveles de detalle. Lo comun con las otras plataformas esta en renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, math; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi; tex = pl.co.cargar('texturas_mmb', AQUI+'/texturas.py').tex
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, KC = 12.04, 7.00, 1.83, 2.40/2                               # KC = media anchura de las cunas
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
YB, YT, W, XA = PIVOTES/2, 5.32, 1.51, 1.30                                        # medio cuerpo, borde del ala y alma de la viga lateral
ZL, ZE, ZB, Y1, Y2 = 1.377, .91, .52, 1.28, 2.03                                   # ala de arriba, canto bajo en los extremos y en el vientre
CR = ((-YT, -4.95), (-3.42, -3.0), (-1.66, -1.24), (1.24, 1.66), (3.0, 3.42), (4.95, YT))            # crestas entre cunas
CUNAS = ((-4.185, .765, 42), (-2.33, .67, 48), (0, 1.24, 43), (2.33, .67, 48), (4.185, .765, 42))      # centro, media boca e inclinacion de sus chapas
APOYO = 1.20                                                                       # fondo de las cunas 1, 2, 4 y 5: altura del nodo Carga
B = '@sucio'
def reposo(cuna, R):
    """altura a la que queda el punto mas bajo de una bobina de radio R en una cuna"""
    y, b, g = CUNAS[cuna-1]; g = math.radians(g); assert R*sin(g) < b, 'la bobina se apoya en el canto'; return ALTO-b*math.tan(g)+R/cos(g)-R
def fondo(y): y = abs(y); return ZB if y < Y1 else ZE if y > Y2 else ZB+(ZE-ZB)*(y-Y1)/(Y2-Y1)

def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2; LF = [(-YT+.03, ZE), (-Y2, ZE), (-Y1, ZB), (0, ZB), (Y1, ZB), (Y2, ZE), (YT-.03, ZE)]
    tan = [math.tan(math.radians(c[2])) for c in CUNAS]; Z0 = [1.20, 1.18, .86, 1.18, 1.20]
    for i, (a, b) in enumerate(CR):                                                # crestas: por encima del ala, con los costados inclinados; por debajo, las chapas de las cunas
        ia, ib = i-1, i; ca = lambda z: a-(ALTO-z)/tan[ia] if i else a; cb = lambda z: b+(ALTO-z)/tan[ib] if i < 5 else b
        x = lambda z: KC+.01+(ALTO-z)*.27/(ALTO-ZL)
        for s in (1, -1): q = [(s*x(ZL), ca(ZL), ZL), (s*x(ZL), cb(ZL), ZL), (s*x(ALTO), cb(ALTO), ALTO), (s*x(ALTO), ca(ALTO), ALTO)]; q = q if s > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_lado(v[1], v[2], s, int(s*(a+b) > 0)) for v in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@lado')
        X0, X1, xi = x(ALTO), x(ZL), XA-.02; P.chapa((-X0, a, ALTO), (X0, a, ALTO), (X0, b, ALTO), (-X0, b, ALTO), 1, 1, '@rojo', (0, 0, 1))
        for y, f, e, k in ((a, ca, -1, ia), (b, cb, 1, ib)):
            if (e < 0 and i == 0) or (e > 0 and i == 5): P.chapa((-X1, y, ZL), (X1, y, ZL), (X0, y, ALTO), (-X0, y, ALTO), 1, 1, '@rojo', (0, e, 0)); continue
            n = (0, e*tan[k], 1); P.chapa((-X1, f(ZL), ZL), (X1, f(ZL), ZL), (X0, y, ALTO), (-X0, y, ALTO), 4 if d1 else 1, 1, '@int', n); P.chapa((-xi, f(Z0[k]), Z0[k]), (xi, f(Z0[k]), Z0[k]), (xi, f(ZL), ZL), (-xi, f(ZL), ZL), 4 if d1 else 1, 1, '@int', n)
        y0, z0 = (a, .98) if i == 0 else (ca(Z0[ia]), Z0[ia]-.02); y1, z1 = (b, .98) if i == 5 else (cb(Z0[ib]), Z0[ib]-.02); P.chapa((-xi, y0, z0), (xi, y0, z0), (xi, y1, z1), (-xi, y1, z1), 1, 1, B, (0, 0, -1))          # cierre por debajo
        if d2:                                                                     # nervios de la cresta y tapa hueca del centro
            for s in (1, -1): P.box((s*.565-.012, a+.03, ALTO), (s*.565+.012, b-.03, ALTO+.035), '@rojo', 0)
    for i, (y, b, g) in enumerate(CUNAS):
        z = Z0[i]; h = b-(ALTO-z)/tan[i]; P.box((-XA+.02, y-h-.01, z-.03), (XA-.02, y+h+.01, z), '@rojo', 0)
        if d2: P.box((-XA+.02, y-.05, z), (XA-.02, y+.05, z+.035), B, .006)          # madero del fondo
        yb = b-(ALTO-1.46)/tan[i]
        for s in (1, -1) if d2 else (): P.box((s*1.40, y-yb-.05, 1.42), (s*1.49, y+yb+.05, 1.435), '@rojo', 0); P.box((s*1.478, y-yb-.05, 1.375), (s*1.49, y+yb+.05, 1.435), '@rojo', 0)      # angular que cierra la cuna por el costado
        brazos(P, y, b)
    for s in (1, -1):
        X = (s, 0, 0)
        for (a, za), (b, zb) in zip(LF, LF[1:]):
            P.chapa((s*XA, a, za), (s*XA, b, zb), (s*XA, b, ZL), (s*XA, a, ZL), 3 if d2 else 1, 1, '@lado', X); P.chapa((s*(XA-.012), a, za), (s*(XA-.012), b, zb), (s*(XA-.012), b, ZL), (s*(XA-.012), a, ZL), 1, 1, '@rojo', (-s, 0, 0))
            P.viga((s*(XA+.03), a, za), (s*(XA+.03), b, zb), .24, .020, (0, -(zb-za), b-a), '@rojo', .003 if d1 else 0)
        P.box((s*(XA-.05), -YT+.02, ZL-.018), (s*W, YT-.02, ZL+.004), '@rojo', .003 if d1 else 0)
        for y in (.56, 1.52, 2.36, 3.46, 4.98) if d2 else (1.52, 3.46):              # nervios del alma
            for e in (1, -1): zf = fondo(y); P.prism([(s*XA, zf), (s*(XA+.13), zf), (s*(W-.05), ZL-.01), (s*XA, ZL-.01)], 'y', e*y-.006, e*y+.006, '@rojo')
        if d2:
            for y, z in ((s*.28, .73), (s*-.95, .74)): P.lathe((s*(XA-.002), y, z), X, [(.115, 0), (.115, .008), (.085, .009), (.004, .009)], 18, 'negro')
            a, b = sorted((s*3.98, s*4.42)); P.box((s*(W-.045), a-.01, .935), (s*(W-.032), b+.01, 1.375), '@rojo', 0); q = [(s*(W-.030), a, .945), (s*(W-.030), b, .945), (s*(W-.030), b, 1.365), (s*(W-.030), a, 1.365)]; q = q if s > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_lado(v[1], v[2]+.455, s, 1) for v in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@lado')          # letrero azul
        for e in (1, -1):
            yg = e*3.72 if s*e > 0 else e*4.25; pl.gancho(P, XA+.14, yg, ZE+.02, s)
            if d1: P.tube(pl.anillo([(s*(XA+.165), e*4.86+.06*cos(2*pi*k/8), ZE-.02+.05*sin(2*pi*k/8)) for k in range(8)]), .012, 6, '@rojo')
    for y in (-3.2, -1.45, 1.45, 3.2): P.box((-XA+.012, y-.05, max(fondo(y)+.03, .80)), (XA-.012, y+.05, 1.30), '@rojo', 0)
    for e in (1, -1):                                                              # viga central, traviesa del pivote y testero
        P.loft([[(x, e*YB+k*.17, z) for x, k in ((-XA+.02, 1.4), (-.62, 1), (.62, 1), (XA-.02, 1.4))]+[(x, e*YB-k*.17, z) for x, k in ((XA-.02, 1.4), (.62, 1), (-.62, 1), (-XA+.02, 1.4))] for z in (.955, 1.17)], '@rojo'); P.cyl((0, e*YB, .84), (0, e*YB, .97), .20, 16, B)
        a, b = sorted((e*YT, e*(YT-.03))); P.prism([(-1.46, .85), (1.46, .85), (1.485, ZL), (-1.485, ZL)], 'y', a, b, '@rojo'); a, b = sorted((e*(YT-.03), e*(YT-.4))); P.box((-.2, a, .9), (.2, b, 1.17), '@rojo', 0)
        if d2:
            for s in (1, -1): P.box((s*1.36-.05, e*(YT-.02) if e > 0 else -YT-.012, .86), (s*1.36+.05, YT+.012 if e > 0 else e*(YT-.02), ZL-.03), '@rojo', .003); P.cyl((s*1.08, e*YT, 1.63), (s*1.08, e*(YT+.03), 1.63), .035, 10, 'rojo')
    [P.box((-.16, min(e*1.6, e*(YT-.3)), .95), (.16, max(e*1.6, e*(YT-.3)), 1.15), '@rojo', 0) for e in (1, -1)]
def brazos(P, y, b):
    """brazos que sujetan la bobina por los lados: corren por un eje y van levantados hacia el centro de la cuna"""
    d1, d2 = P.lv == 0, P.lv < 2; L, g = (.98, .56) if b > 1 else (.60, .66); xb = .64; zh = ALTO+.055
    for e in (1, -1):
        yh = y+e*(b+.07); u = V((0, -e*cos(g), sin(g)))
        for s in (1, -1):
            p = V((s*xb, yh, zh)); P.viga(p-u*.06, p+u*L, .155, .11, (s, 0, 0), '@rojo', .006 if d1 else 0)
            if d2:
                P.cyl((s*.55, yh, zh), (s*(KC-.02), yh, zh), .042, 12 if d1 else 6, '@rojo')
                for x in (.56, KC-.04): P.prism([(yh-.075, ALTO-.005), (yh+.075, ALTO-.005), (yh+.045, zh+.05), (yh-.045, zh+.05)], 'x', s*x-.009, s*x+.009, '@rojo')
                if d1: P.cyl((s*(KC-.032), yh, zh), (s*(KC-.026), yh, zh), .026, 10, 'negro')
def detalles(P):
    d2 = P.lv < 2
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'redondo'); pl.enganche(P, -YT, 1.0); pl.estribo(P, XA+.09, -YT+.12, .92, 1)
    P.M = pl.Matrix(); pl.freno(P, .75, -.55, .68)
    if d2:
        for s in (1, -1): P.viga((s*(XA+.05), s*1.36, 1.02), (s*(XA+.05), s*1.36+.05, .86), .04, .014, (s, 0, 0), 'amarillo', .003); P.viga((s*(XA+.05), s*-1.40, 1.12), (s*(XA+.05), s*-1.36, .98), .04, .014, (s, 0, 0), 'amarillo', .003)
        P.tube([(.38, -YT+.03, .90), (.38, -4.9, .90), (.5, -4.6, .905), (.5, 4.6, .905), (.38, 4.9, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.12)
        for e in (1, -1): P.viga((0, e*.9, .62), (0, e*2.0, .58), .05, .025, (0, 0, 1), B, 0)
if __name__ == '__main__': pl.generar('Renfe_MMB', 'MMB', SAL, tex, PIVOTES, {'Caja': bastidor, 'Detalles': detalles}, APOYO)
