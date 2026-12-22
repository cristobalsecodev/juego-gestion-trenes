"""Plataforma portacontenedores Renfe MMC3 (Sgss): geometria en tres niveles de detalle. Lo comun con las otras plataformas esta en plataforma.py.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI)
import plataforma as pl; from plataforma import V, sin, cos, pi; tex = pl.co.cargar('texturas_mmc3', AQUI+'/texturas.py').tex
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, LARGO, ANCHO, APOYO = 19.90, 14.60, 18.66, 2.10, 1.21
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
YB, YT, W = PIVOTES/2, LARGO/2, ANCHO/2; ZL, ZT = .93, 1.195                      # largueros: canto bajo y alto
XV, YV = .31, (1.70, 5.95); ZV = .43                                              # vigas centrales en vientre de pez: semiseparacion, tramo recto y fin de la rampa, canto bajo
TR = (0, 3.048, 6.096); G2 = .1215                                                # traviesas de las clavijas dobles y media separacion entre sus dos clavijas
XC, YC = 2.259/2, 9.0215                                                           # centro de las cantoneras ISO: transversal, y extremo de los tres contenedores de 20 pies
B = '@sucio'

def bastidor(P):
    d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        X = (s, 0, 0)                                                              # larguero: canal con las alas hacia dentro
        P.chapa((s*W, -YT+.05, ZL), (s*W, YT-.05, ZL), (s*W, YT-.05, ZT), (s*W, -YT+.05, ZT), 20, 1, '@lado', X); P.box((s*(W-.014), -YT+.05, ZL), (s*(W-.001), YT-.05, ZT), '@rojo', 0)
        for z in (ZL, ZT-.016): P.box((s*(W-.09), -YT+.05, z), (s*(W+.003), YT-.05, z+.016), '@rojo', .003)
        a, b = YV; q = [(-YT+.1, 1.0), (-b, 1.0), (-a, ZV), (a, ZV), (b, 1.0), (YT-.1, 1.0), (YT-.1, 1.17), (-YT+.1, 1.17)]; P.prism(q, 'x', s*(XV-.006), s*(XV+.006), '@rojo')
        for u, v in zip(q[:5], q[1:6]): P.viga((s*XV, *u), (s*XV, *v), .20, .018, (0, -(v[1]-u[1]), v[0]-u[0]), '@rojo', 0)            # ala de abajo
        P.box((s*(XV-.09), -YT+.1, 1.165), (s*(XV+.09), YT-.1, 1.183), '@rojo', 0)
        for y in (0, 1.62, 3.048, 4.55) if d2 else (0, 3.048):                       # cartelas de las vigas centrales al larguero
            for e in (1, -1) if y else (1,): zz = 1.0-(1.0-ZV)*min(1, max(0, (b-y)/(b-a))); P.prism([(s*XV, ZT-.02), (s*(W-.02), ZT-.02), (s*(W-.02), ZL), (s*(XV+.10), zz+.02), (s*XV, zz+.02)], 'y', e*y-.006, e*y+.006, '@rojo'); P.viga((s*(W-.02), e*y, ZL), (s*(XV+.10), e*y, zz+.02), .09, .012, (s, 0, -1), '@rojo', 0)
        for e in (1, -1):
            P.viga((s*XV, e*(YB+.12), 1.09), (s*(W-.12), e*(YT-.10), 1.09), .15, .06, (0, 0, 1), '@rojo', 0)                         # riostras de los extremos
            pl.gancho(P, W+.045, e*8.05, 1.03, s); P.box((s*(W-.004), e*8.05-.07, 1.03), (s*(W+.08), e*8.05+.07, 1.075), '@rojo', .006)
            if d2: P.tube([(s*(W+.03), e*7.92, ZL-.045), (s*(W+.03), e*7.0, ZL-.045), (s*(W-.05), e*6.85, ZL-.02)], .017, 7, 'naranja', bend=.06)       # palanca de las clavijas
    for y in TR:
        for e in (1, -1) if y else (1,): P.box((-W+.015, e*y-.13, 1.01), (W-.015, e*y+.13, ZT-.004), '@rojo', .006); P.box((-W+.015, e*y-.17, 1.0), (W-.015, e*y+.17, 1.014), '@rojo', 0) if d2 else None
    for e in (1, -1):                                                              # traviesa del pivote y testero
        P.loft([[(x, e*YB+k*h, z) for x, k in ((-W+.015, 1.6), (-.62, 1), (.62, 1), (W-.015, 1.6))]+[(x, e*YB-k*h, z) for x, k in ((W-.015, 1.6), (.62, 1), (-.62, 1), (-W+.015, 1.6))] for z, h in ((.955, .16), (ZT-.004, .16))], '@rojo'); P.cyl((0, e*YB, .84), (0, e*YB, .97), .20, 16, B)
        P.box((-W-.02, e*(YT-.05) if e > 0 else -YT, .845), (W+.02, YT if e > 0 else -YT+.05, 1.205), '@rojo', .008); P.box((-W, e*(YT-.16) if e > 0 else e*(YT-.05), .85), (W, e*(YT-.05) if e > 0 else e*(YT-.16), .866), '@rojo', 0)
    # clavijas ISO: asiento abatible por fuera del larguero y pivote
    for s in (1, -1):
        for y in [e*(t+k*G2) for t in TR for e in ((1, -1) if t else (1,)) for k in (1, -1)]+[YC, -YC]:
            P.box((s*(W-.01), y-.075, ZT-.115), (s*(XC+.085), y+.075, APOYO), 'naranja', .010); P.lathe((s*XC, y, APOYO-.002), (0, 0, 1), [(.050, 0), (.050, .03), (.036, .035), (.044, .045), (.040, .075), (.012, .10)] if d1 else [(.045, 0), (.012, .10)], 12, 'naranja')
            if d2: P.cyl((s*(W+.02), y-.10, ZT-.09), (s*(W+.02), y+.10, ZT-.09), .022, 8, 'hierro'); P.prism([(s*(W-.004), ZL+.01), (s*(W+.10), ZT-.11), (s*(W-.004), ZT-.11)], 'y', y-.05, y+.05, '@rojo')

def detalles(P):
    lv = P.lv; d2 = lv < 2
    for e, M in ((1, pl.Matrix()), (-1, pl.ROT)):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.03, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, W+.04, -YT+.02, .90, 1)
        if d2: P.box((W-.02, -YT-.012, .98), (W+.035, -YT+.10, 1.13), 'blanco', .005)                      # soporte de la senal de cola
    P.M = pl.Matrix(); pl.freno(P, 2.35, -.68, .80)
    for s in (1, -1):                                                              # volante del freno de mano y mando del cambio
        pl.volante(P, (s*(W+.09), s*5.35, .87), .19, s, 'rojo', .8); P.box((s*(W-.06), s*5.35-.05, .80), (s*(W+.02), s*5.35+.05, ZL+.02), '@rojo', .006)
        if d2: P.box((s*(W-.02), s*-4.15-.10, .72), (s*(W+.005), s*-4.15+.10, ZL+.01), '@rojo', .005); P.viga((s*(W+.02), s*-4.15, .84), (s*(W+.02), s*-4.15-.09, .73), .035, .012, (s, 0, 0), 'amarillo', .003)
    if d2:
        P.tube([(.38, -YT+.03, .90), (.38, -8.6, .90), (.55, -8.2, .905), (.55, -6.3, .905), (.16, -5.9, .92), (.16, 5.9, .92), (.55, 6.3, .905), (.55, 8.2, .905), (.38, 8.6, .90), (.38, YT-.03, .90)], .02, 7, B, bend=.15)
        for e in (1, -1): P.viga((0, e*1.2, .72), (0, e*5.7, .60), .05, .025, (0, 0, 1), B, 0)

if __name__ == '__main__': pl.generar('Renfe_MMC3', 'MMC3', SAL, tex, PIVOTES, {'Caja': bastidor, 'Detalles': detalles}, APOYO)
