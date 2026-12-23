"""Plataforma polivalente Renfe MM2 (Rs) con teleros: geometria en tres niveles de detalle. Lo comun con las otras plataformas esta en renfe_mmc3/fuente/plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi; tex = pl.co.cargar('texturas_mm2', AQUI+'/texturas.py').tex
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, LARGO, ANCHO, PISO, ZTEL = 19.90, 14.86, 18.50, 2.74, 1.28, 2.47
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
YB, YT, W = PIVOTES/2, 9.30, ANCHO/2; XA = 1.13                                    # alma de la viga lateral, remetida
ZE, ZB, Y1, Y2 = .92, .47, 3.28, 5.35                                              # vientre de pez: canto bajo en los extremos y en el centro, fin del tramo recto y de la rampa
TEL = (7.02, 5.06, 3.02, .92); MEN = (0, 2.02, 4.03, 6.05, 8.05)                   # teleros y mensulas intermedias
REJ = (-2.60, -.53, .51, 2.56, 4.58)                                               # rejillas del piso
B = '@sucio'
def fondo(y): y = abs(y); return ZB if y < Y1 else ZE if y > Y2 else ZB+(ZE-ZB)*(y-Y1)/(Y2-Y1)

def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2; LF = [(-YT+.05, ZE), (-Y2, ZE), (-Y1, ZB), (Y1, ZB), (Y2, ZE), (YT-.05, ZE)]
    # piso: tablones y sus rejillas
    P.box((-W+.045, -YT+.06, PISO-.05), (W-.045, YT-.06, PISO-.003), '@rojo', 0)
    for e in (1, -1):                                                              # dos mitades, cada una con su trozo de la textura de tablones
        q = [(-W+.045, 0, PISO), (W-.045, 0, PISO), (W-.045, e*(YT-.06), PISO), (-W+.045, e*(YT-.06), PISO)]; q = q if e > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_zona(tex.INT, abs(y)+.02, e*x+W) for x, y, z in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@int')
    for y in REJ if d2 else ():
        for a, b in ((-1.02, -.36), (-.30, -.04), (.04, .30), (.36, 1.02)):
            P.box((a, y-.19, PISO-.002), (b, y+.19, PISO+.005), B, 0)
            if d1:
                n = max(2, round((b-a)/.075)); [P.box((a+(b-a)*(i+.5)/n-.007, y-.185, PISO+.005), (a+(b-a)*(i+.5)/n+.007, y+.185, PISO+.012), 'hierro', 0) for i in range(n)]
    for s in (1, -1):
        X = (s, 0, 0)
        for (a, za), (b, zb) in zip(LF, LF[1:]):                                   # alma con los rotulos, alma por dentro y ala de abajo
            nv = 1; P.chapa((s*XA, a, za), (s*XA, b, zb), (s*XA, b, 1.215), (s*XA, a, 1.215), 6 if d2 else 2, nv, '@lado', X); P.chapa((s*(XA-.012), a, za), (s*(XA-.012), b, zb), (s*(XA-.012), b, 1.215), (s*(XA-.012), a, 1.215), 1, 1, '@rojo', (-s, 0, 0))
            P.viga((s*(XA+.02), a, za), (s*(XA+.02), b, zb), .25, .020, (0, -(zb-za), b-a), '@rojo', .003 if d1 else 0)
        P.box((s*(XA-.06), -YT+.05, 1.205), (s*W, YT-.05, 1.222), '@rojo', 0)              # ala de arriba y canto del piso
        P.box((s*(W-.012), -YT+.05, 1.165), (s*W, YT-.05, 1.222), '@rojo', .003); P.box((s*(W-.05), -YT+.05, 1.222), (s*(W-.004), YT-.05, PISO+.004), '@rojo', .004)
        for y in [e*t for t in TEL for e in (1, -1)]:
            zf = fondo(y)                                                          # cartela y telero: perfil en H ahusado, con gancho y asa
            P.box((s*XA, y-.055, zf), (s*(W+.005), y-.043, 1.21), '@rojo', 0) if d2 and zf > .8 else None
            for k in (-.075, .075) if d2 else (): P.prism([(s*XA, .87), (s*(W+.015), .87), (s*(W+.015), 1.21), (s*XA, 1.21)], 'y', y+k-.006, y+k+.006, '@rojo')
            P.box((s*(W-.02), y-.115, .855), (s*(W+.105), y+.115, .925), '@rojo', .012); zs = (.90, 1.24, ZTEL-.05)
            an = lambda z: (.070 if z < 1.25 else .070-.038*(z-1.24)/(ZTEL-1.29)); ho = lambda z: (.095 if z < 1.25 else .095-.040*(z-1.24)/(ZTEL-1.29)); x0 = W+.012
            if d2:
                for u, v in ((0, .012), (None, 0)): P.loft([[(s*(x0+(ho(z)-.012 if u is None else u)), y-an(z), z), (s*(x0+(ho(z) if u is None else v)), y-an(z), z), (s*(x0+(ho(z) if u is None else v)), y+an(z), z), (s*(x0+(ho(z)-.012 if u is None else u)), y+an(z), z)] for z in zs], '@rojo')
                P.loft([[(s*(x0+.01), y-.006, z), (s*(x0+ho(z)-.01), y-.006, z), (s*(x0+ho(z)-.01), y+.006, z), (s*(x0+.01), y+.006, z)] for z in zs], '@rojo'); P.cyl((s*(W+.055), y-.085, 1.02), (s*(W+.055), y+.085, 1.02), .02, 8, 'hierro')
                zt = ZTEL-.09; P.tube([(s*(x0+.03), y, zt), (s*(x0+.03), y, ZTEL-.02), (s*(x0+.055), y, ZTEL-.011), (s*(x0+.08), y, ZTEL-.03), (s*(x0+.08), y, ZTEL-.07)], .011, 6, '@rojo', bend=.02)
                if d1: P.tube([(s*(x0+.05), y+.055, 1.84), (s*(x0+.05), y+.105, 1.84), (s*(x0+.05), y+.105, 1.64), (s*(x0+.05), y+.06, 1.64)], .007, 5, '@rojo', bend=.02)
            else: P.loft([[(s*x0, y-an(z), z), (s*(x0+ho(z)), y-an(z), z), (s*(x0+ho(z)), y+an(z), z), (s*x0, y+an(z), z)] for z in (.90, 1.24, ZTEL)], '@rojo')
        for y in sorted({e*t for t in MEN for e in (1, -1)}) if d2 else ():          # mensulas
            P.prism([(s*XA, 1.0), (s*(XA+.05), 1.0), (s*(W-.01), 1.12), (s*(W-.01), 1.21), (s*XA, 1.21)], 'y', y-.05, y+.05, '@rojo', .004 if d1 else 0); P.box((s*(W-.03), y-.045, 1.03), (s*(W+.035), y+.045, 1.12), '@rojo', .008) if d1 else None
            if d1 and abs(y) > 5: P.tube(pl.anillo([(s*(XA+.155+.02*sin(2*pi*k/8)), y+.2+.05*cos(2*pi*k/8), ZE-.01+.05*sin(2*pi*k/8)) for k in range(8)]), .010, 6, 'blanco')          # argollas de amarre
        for e in (1, -1):
            pl.gancho(P, XA+.14, e*7.42, ZE-.0, s)
            P.prism([(e*(YT-.01), .84), (e*(YT-.01), 1.222), (e*(YT-.30), 1.222), (e*(YT-.62), .92), (e*(YT-.58), .84)], 'x', s*(W-.014), s*W, '@rojo', .003 if d1 else 0)          # chapa de esquina
            P.box((s*(W-.001), e*(YT-.22)-.045, .98), (s*(W+.002), e*(YT-.22)+.045, 1.09), 'amarillo', 0)
    for y in [e*t for t in TEL[1:] for e in (1, -1)]+([0] if d2 else []): P.box((-XA+.01, y-.06, max(fondo(y)+.05, .80)), (XA-.01, y+.06, 1.22), '@rojo', 0)                  # traviesas
    P.box((-.16, -YT+.06, .97), (.16, YT-.06, 1.22), '@rojo', 0)
    for e in (1, -1):
        P.loft([[(x, e*YB+k*.17, z) for x, k in ((-XA+.02, 1.5), (-.62, 1), (.62, 1), (XA-.02, 1.5))]+[(x, e*YB-k*.17, z) for x, k in ((XA-.02, 1.5), (.62, 1), (-.62, 1), (-XA+.02, 1.5))] for z in (.955, 1.22)], '@rojo'); P.cyl((0, e*YB, .84), (0, e*YB, .97), .20, 16, B)
        a, b = sorted((e*YT, e*(YT-.06))); P.box((-W, a, .84), (W, b, 1.245), '@rojo', .008)       # traviesa de topes
        testero(P, e)
def testero(P, e):
    """testero abatible, levantado: chapa plegada con sus dos montantes de cierre"""
    d1, d2 = P.lv == 0, P.lv < 2; y = e*(YT-.012); z0, z1 = PISO+.012, 1.61; h = lambda a, b: sorted((y+e*a, y+e*b))
    a, b = h(-.012, 0); P.prism([(-W+.02, z0), (W-.02, z0), (W-.02, z1-.05), (W-.16, z1), (-W+.16, z1), (-W+.02, z1-.05)], 'y', a, b, '@rojo')
    if not d2: return
    a, b = h(0, .045); P.box((-W+.05, a, z0), (W-.05, b, z0+.075), '@rojo', .006); P.box((-W+.17, a, z1-.055), (W-.17, b, z1-.004), '@rojo', .006)
    n = 14
    for i in range(n+1): x = (-W+.16)+(2*W-.32)*i/n; P.box((x-.028, a, z0+.07), (x+.028, b-.008 if e > 0 else b, z1-.05), '@rojo', 0) if d1 or i % 2 == 0 else None
    for s in (1, -1):
        a, b = h(0, .075); P.box((s*(W-.10), a, 1.15), (s*(W-.03), b, z1-.06), '@rojo', .008)
        a, b = h(.02, .10); P.box((s*.60-.05, a, 1.12), (s*.60+.05, b, 1.52), '@rojo', .008); P.viga((s*.60, y+e*.105, 1.34), (s*.86, y+e*.115, 1.56), .045, .014, (0, e, 0), '@rojo', .003); P.cyl((s*.60, y+e*.08, 1.34), (s*.60, y+e*.125, 1.34), .028, 10, 'hierro')
        P.tube([(s*(W-.05), y+e*.05, 1.47), (s*(W-.05), y+e*.12, 1.47), (s*(W-.05), y+e*.12, 1.22), (s*(W-.05), y+e*.05, 1.22)], .010, 6, '@rojo', bend=.03) if d1 else None
def detalles(P):
    d2 = P.lv < 2
    for M in (pl.Matrix(), pl.ROT):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W+.0, -YT+.12, .90, 1)
    P.M = pl.Matrix(); pl.freno(P, 2.35, -.58, .80)
    for s in (1, -1):                                                              # volante del freno de mano
        pl.volante(P, (s*(W+.03), s*-1.53, .84), .23, s, 'amarillo', .3)
        if d2: P.box((s*XA, s*2.02-.045, .66), (s*(XA+.05), s*2.02+.045, .80), B, .006); P.viga((s*(XA+.06), s*2.02, .72), (s*(XA+.06), s*2.02+.10, .62), .035, .012, (s, 0, 0), 'amarillo', .003)          # mando del cambio
        if d2: P.box((s*(XA+.001), s*-2.55-.17, .82), (s*(XA+.02), s*-2.55+.17, .835), '@rojo', 0)
    if d2:
        P.tube([(.38, -YT+.03, .90), (.38, -8.6, .90), (.55, -8.2, .905), (.55, -6.3, .905), (.35, -5.9, .92), (.35, 5.9, .92), (.55, 6.3, .905), (.55, 8.2, .905), (.38, 8.6, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.15)
        for e in (1, -1): P.viga((0, e*1.2, .72), (0, e*5.9, .60), .05, .025, (0, 0, 1), B, 0)
if __name__ == '__main__': pl.generar('Renfe_MM2', 'MM2', SAL, tex, PIVOTES, {'Caja': bastidor, 'Detalles': detalles}, PISO)
