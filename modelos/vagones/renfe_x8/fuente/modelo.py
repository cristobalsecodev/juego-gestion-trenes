"""Vagon abierto de dos ejes Renfe X8 (Elos), de bordes altos, cargado de troncos: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente'))
import abierto as ab; from abierto import pl, V, sin, cos, pi, B, R; tx = pl.co.cargar('texturas_x8', AQUI+'/texturas.py'); tex = tx.tex
# ---- medidas de la ficha de Renfe
TOPES, LARGO, ANCHO, PISO, ALTO = 10.0, 8.76, 2.76, 1.235, 3.235
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
XI, YI = ANCHO/2, LARGO/2; XE, YE = XI+.012, YI+.012; ZF, ZC = 2.66, 2.735; ZT = ALTO-.06; S = .11           # faja, cordon de arriba y lo que salen los montantes
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .008 if d1 else 0; ab.paredes(P, tex, XI, YI, PISO, ZT); X = XE+S
    for s in (1, -1):
        P.box((s*(XI-.004), -YE-.06, ZT), (s*(XE+.075), YE+.06, ALTO), R, bv); M = sorted({e*t for t in tx.RIB for e in (1, -1)}); L = [-YE+.02, *M, YE-.02]          # cordon
        for a, b in zip(L, L[1:]):                                                # faja, en tramos algo abollados entre montantes
            if abs(a+b) < .1: P.box((s*(XE-.003), a, ZF), (s*(XE+.03), b, ZC), R, bv); continue
            q = [(0, 0), (.3, -.008), (.55, -.022), (.8, -.006), (1, 0)] if d1 else [(0, 0), (1, 0)]; P.loft([[(s*(XE-.003), a+(b-a)*u, ZF+w), (s*(XE+.062-abs(w)*.5), a+(b-a)*u, ZF+.01+w), (s*(XE+.062-abs(w)*.5), a+(b-a)*u, ZC-.01+w), (s*(XE-.003), a+(b-a)*u, ZC+w)] for u, w in q], R)
        for y in M:                                                               # montantes de perfil en U, con el pie en bisel
            for k in (1, -1) if d2 else (0,):
                P.prism([(s*(XE-.003), ZT+.01), (s*(X-.035), ZT+.01), (s*X, ZF-.12), (s*X, 1.02), (s*(X-.03), .96), (s*(XE-.10), .96), (s*(XE-.10), PISO-.06), (s*(XE-.003), PISO-.06)], 'y', y+k*.05-(.008 if k else .055), y+k*.05+(.008 if k else .055), R)
            if d2: P.loft([[(s*(x-.012), y-.063, z), (s*x, y-.063, z), (s*x, y+.063, z), (s*(x-.012), y+.063, z)] for x, z in ((X-.03, .955), (X+.002, 1.02), (X+.002, ZF-.12), (X-.033, ZT+.005))], R)
            if d1: ab.argolla(P, (s*(X-.02), y, 3.02), (s, 0)); P.prism([(s*(XE+.05), ZF+.01), (s*(X), ZF-.10), (s*(X), ZF-.30), (s*(XE+.05), ZF-.16)], 'y', y+.056, y+.066, R)
        P.box((s*(XE-.003), -YE, PISO-.075), (s*(XE+.02), YE, PISO-.03), R, 0)
        for e in (1, -1):
            P.box((s*(XE-.10), e*(YE-.002), .88), (s*(XE+.022), e*(YE+.022), ZT), R, bv); P.box((s*(XE-.002), e*(YE-.10), .88), (s*(XE+.022), e*(YE-.002), ZT), R, 0)          # esquina
            if d1: ab.argolla(P, (s*(XE+.022), e*(YE-.05), 2.50), (s, 0))
        puerta(P, s) if d2 else P.box((s*(XE-.002), -.86, PISO+.02), (s*(XE+.03), .86, ZF-.02), R, 0)
    for e in (1, -1):
        P.box((-XE-.07, e*(YI-.004), ZT+.002), (XE+.07, e*(YE+.065), ALTO-.002), R, bv); P.box((-XE+.01, e*(YE-.003), ZF+.002), (XE-.01, e*(YE+.055), ZC-.002), R, bv)
        for x in (-.46, .46):
            P.prism([(e*(YE-.003), ZT+.01), (e*(YE+.07), ZT+.01), (e*(YE+.10), ZF-.12), (e*(YE+.10), 1.25), (e*(YE-.003), 1.20)], 'x', x-.052, x+.052, R, bv)
            if d1: ab.argolla(P, (x, e*(YE+.075), 3.02), (0, e))
        P.box((-XE+.02, e*(YE-.003), 1.19), (XE-.02, e*(YE+.012), 1.24), R, 0)
        P.box((-XE+.10, e*(YE-.003), .885), (XE-.10, e*(YE+.023), 1.19), 'blanco', 0)          # traviesa, en gris claro como los topes
        if not d2: continue
        for s in (1, -1): P.box((s*1.03, e*YE, 1.52), (s*1.20, e*(YE+.05), 1.60), R, .004); P.box((s*1.05, e*(YE+.05), 1.525), (s*1.12, e*(YE+.075), 1.595), 'rojo', .004)          # piloto de cola
        x = -e*(XI-.12); P.tube([(x, e*(YE+.01), 2.50), (x, e*(YE+.11), 2.50), (x, e*(YE+.11), 1.40), (x, e*(YE+.01), 1.40)], .014, 6, R, bend=.05)
def puerta(P, s):
    """puerta central de dos hojas: marcos, largueros horizontales, tapajuntas, barra de cierre con palanca y bisagras"""
    d1 = P.lv == 0; x = XE; bv = .005 if d1 else 0
    for k in (1, -1):
        for y0, y1 in ((.80, .885), (.06, .13)): a, b = sorted((k*y0, k*y1)); P.box((s*(x-.002), a, PISO+.02), (s*(x+.045), b, ZF-.01), R, bv)
        for z in (1.30, 1.76, 2.20, 2.60): a, b = sorted((k*.12, k*.81)); P.box((s*(x-.002), a, z-.04), (s*(x+.040), b, z+.04), R, bv)
        for z in (1.44, 2.42): P.cyl((s*(x+.055), k*.905, z-.07), (s*(x+.055), k*.905, z+.07), .020, 8, 'hierro'); a, b = sorted((k*.80, k*.93)); P.box((s*(x+.01), a, z-.035), (s*(x+.055), b, z+.035), R, bv)
        P.box((s*(x+.02), k*.10-.025, 1.16), (s*(x+.075), k*.10+.025, 1.34), R, bv)
    P.box((s*(x+.030), -.055, PISO), (s*(x+.055), .055, ZF-.02), R, bv); P.box((s*(x+.056), -.42, 2.16), (s*(x+.082), .46, 2.235), R, bv)
    for y in (-.36, .36): P.box((s*(x+.03), y-.03, 2.13), (s*(x+.095), y+.03, 2.265), R, bv)
    q = [(s*(x+.095), s*.44, 2.20), (s*(x+.11), s*.46, 2.10), (s*(x+.075), s*.50, 1.80), (s*(x+.065), s*.58, 1.74), (s*(x+.065), s*.70, 1.74)]; P.tube(q, .015, 6, 'hierro', bend=.03)
def detalles(P):
    YT = YE+.022; ab.bastidor(P, XE, YT, sorted({e*t for t in (*tx.RIB, 4.0) for e in (1, -1)}), PISO-.055); ab.bajos(P, YT, TOPES, 'blanco')
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.estribo(P, XE-.02, -YT+.14, .93, 1)
    P.M = pl.Matrix(); d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        for e in (1, -1): pl.gancho(P, XE+.06, e*3.27, .96, s)
        pl.volante(P, (s*(XE+.03), s*3.88, .82), .21, s, 'amarillo', .40); P.box((s*1.05, s*3.88-.03, .80), (s*1.10, s*3.88+.03, .95), B, 0)
        v = -s*3.72; P.box((s*(XE-.03), v-.16, .80), (s*(XE-.022), v+.16, 1.14), R, 0); ab.aro(P, v-.16, v+.16, .80, 1.14, XE-.02, s, .010)          # rejilla de documentos
        for i in range(1, 6) if d1 else (): P.box((s*(XE-.024), v-.16+.053*i-.003, .81), (s*(XE-.016), v-.16+.053*i+.003, 1.13), 'negro', 0); P.box((s*(XE-.024), v-.15, .80+.057*i-.003), (s*(XE-.016), v+.15, .80+.057*i+.003), 'negro', 0)
        P.box((s*(XE-.015), -s*2.86-.05, .92), (s*(XE-.007), -s*2.86+.05, 1.17), 'blanco', 0)
        if d2: P.viga((s*1.12, -s*1.10, .64), (s*1.12, -s*.88, .74), .04, .012, (s, 0, 0), 'amarillo', .003); P.box((s*1.09, -s*.99-.05, .66), (s*1.112, -s*.99+.05, .95), B, 0)
if __name__ == '__main__': ab.generar('Renfe_X8', 'X8', SAL, tex, {'Caja': caja, 'Detalles': detalles}, XI, YI, PISO, 2.4)
