"""Vagon abierto de dos ejes Renfe X7 (Ekklos), de bordes maximos, cargado de troncos: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI)
import abierto as ab; from abierto import pl, V, sin, cos, pi, B, R; tx = pl.co.cargar('texturas_x7', AQUI+'/texturas.py'); tex = tx.tex
# ---- medidas de la ficha de Renfe
TOPES, LARGO, ANCHO, PISO, ALTO = 9.95, 8.75, 2.94, 1.23, 3.23
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
XI, YI = ANCHO/2, LARGO/2; XE, YE = XI+.012, YI+.012; ZF, ZC = 2.34, 2.40; ZT = ALTO-.055; PU = 1.90          # faja de media altura, cordon de arriba y centro de las puertas
SAL_ = .095                                                                    # lo que salen los montantes
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; ab.paredes(P, tex, XI, YI, PISO, ZT); X = XE+SAL_
    for s in (1, -1):
        P.box((s*(XI-.004), -YE-.07, ZT), (s*(X+.012), YE+.07, ALTO-.012), R, bv); P.box((s*(XE-.003), -YE-.06, ZF), (s*(X-.008), YE+.06, ZC), R, bv)          # cordon y faja
        for y in sorted({e*t for t in (*tx.RIB, PU) for e in (1, -1)}):
            P.box((s*(XE-.003), y-.034, ZC-.01), (s*X, y+.034, ZT+.01), R, bv)
            if d1: P.box((s*(X-.012), y+.03, ZC), (s*X, y+.062, ZT), R, 0)      # ala del perfil en L
            if abs(abs(y)-PU) < .01: continue
            P.prism([(s*(XE-.003), ZF+.01), (s*X, ZF+.01), (s*X, 1.13), (s*(XE-.05), .93), (s*(XE-.13), .93), (s*(XE-.13), PISO-.06), (s*(XE-.003), PISO-.06)], 'y', y-.040, y+.040, R, bv)
            if d1: ab.argolla(P, (s*X, y, 1.98), (s, 0))
        P.box((s*(XE-.003), -YE, PISO-.075), (s*(XE+.03), YE, PISO-.035), R, 0)
        for e in (1, -1):
            P.box((s*(XE-.09), e*(YE-.002), .88), (s*(XE+.012), e*(YE+.012), ZT), R, 0); P.box((s*(XE-.002), e*(YE-.10), .88), (s*(XE+.012), e*(YE-.002), ZT), R, 0)          # esquina
            P.box((s*(XE-.02), e*(YE+.0), ALTO-.06), (s*(X+.035), e*(YE+.10), ALTO), R, bv)          # oreja del cordon
            if d2: puerta(P, s, e*PU)
        if d2: v = -s*3.90; ab.aro(P, v-.17, v+.17, 1.36, 1.78, XE+.035, s, .010, 'blanco'); P.box((s*(XE+.022), v-.17, 1.36), (s*(XE+.030), v+.17, 1.78), 'blanco', 0)          # tablero de documentos
    for e in (1, -1):
        P.box((-X+.005, e*(YI-.004), ZT+.002), (X-.005, e*(YE+.075), ALTO-.014), R, bv); P.box((-X+.02, e*(YE-.003), ZF+.002), (X-.02, e*(YE+.065), ZC-.002), R, bv)
        for x in (-.52, .52):
            P.box((x-.028, e*(YE-.003), ZC-.01), (x+.028, e*(YE+.07), ZT+.01), R, bv); P.prism([(e*(YE-.003), ZF+.01), (e*(YE+.02), ZF+.01), (e*(YE+.065), ZF-.10), (e*(YE+.065), 1.20), (e*(YE-.003), 1.20)], 'x', x-.045, x+.045, R, bv)
            ab.argolla(P, (x, e*(YE+.065), 1.98), (0, e))
        if not d2: continue
        x = -e*1.0; P.box((x-.10, e*YE, 1.74), (x+.10, e*(YE+.09), 1.752), R, 0); P.box((x-.05, e*YE, 1.66), (x+.05, e*(YE+.02), 1.75), R, 0)          # portasenales
        x = -e*(XI-.08); P.tube([(x, e*(YE+.01), 2.95), (x, e*(YE+.13), 2.95), (x, e*(YE+.13), 1.45), (x, e*(YE+.01), 1.45)], .014, 6, R, bend=.05); P.tube([(x, e*(YE+.13), 1.95), (x, e*(YE+.01), 1.95)], .012, 5, R)
def puerta(P, s, yc):
    """dos hojas con cordon, bisagras en los montantes, barra de cierre arriba con su palanca y pestillos abajo"""
    d1 = P.lv == 0; x = XE+.012
    for k in (1, -1):
        a, b = sorted((yc+k*.045, yc+k*.70)); ab.aro(P, a, b, PISO+.04, 2.22, x, s, .020)
        for z in (1.42, 2.06): P.box((s*(XE-.002), min(yc+k*.64, yc+k*.735), z-.03), (s*(XE+.05), max(yc+k*.64, yc+k*.735), z+.03), R, .006 if d1 else 0); P.cyl((s*(XE+.055), yc+k*.70, z-.06), (s*(XE+.055), yc+k*.70, z+.06), .018, 8, 'hierro')
        P.box((s*(XE-.002), yc+k*.10-.03, 1.17), (s*(XE+.06), yc+k*.10+.03, 1.30), R, .008 if d1 else 0)
    P.box((s*(XE-.002), yc-.05, PISO), (s*(XE+.014), yc+.05, 2.24), R, 0); P.tube([(s*(XE+.03), yc, 1.10), (s*(XE+.03), yc, 2.26)], .014, 6, R)
    P.cyl((s*(XE+.06), yc-.66, 2.275), (s*(XE+.06), yc+.66, 2.275), .022, 8, R); f = s
    for y in (-.55, 0, .55) if d1 else (): P.box((s*(XE-.002), yc+y-.02, 2.24), (s*(XE+.085), yc+y+.02, 2.31), R, .004)
    P.tube([(s*(XE+.06), yc+f*.50, 2.27), (s*(XE+.105), yc+f*.50, 2.24), (s*(XE+.09), yc+f*.50, 1.80), (s*(XE+.09), yc+f*.44, 1.70), (s*(XE+.09), yc+f*.36, 1.69)], .013, 6, R, bend=.04)
def detalles(P):
    YT = YE+.012; ab.bastidor(P, XE, YT, sorted({e*t for t in (*tx.RIB, PU, 4.1) for e in (1, -1)}), PISO-.055); ab.bajos(P, YT, TOPES)
    for M in (pl.Matrix(), pl.ROT): P.M = M; pl.estribo(P, XE-.02, -YT+.14, .93, 1)
    P.M = pl.Matrix()
    for s in (1, -1):
        for e in (1, -1): P.box((s*(XE-.05), e*4.02-.05, .93), (s*(XE-.02), e*4.02+.05, PISO-.05), R, 0); pl.gancho(P, XE-.02, e*4.02, .93, s)
        pl.volante(P, (s*(XE-.02), s*1.75, .72), .20, s, 'amarillo', .34); P.box((s*1.10, s*1.75-.03, .70), (s*1.14, s*1.75+.03, .95), B, 0)
        if P.lv < 2: P.viga((s*1.12, -s*1.45, .62), (s*1.12, -s*1.25, .74), .04, .012, (s, 0, 0), 'amarillo', .003); P.box((s*1.09, -s*1.35-.05, .66), (s*1.112, -s*1.35+.05, .95), B, 0)
if __name__ == '__main__': ab.generar('Renfe_X7', 'X7', SAL, tex, {'Caja': caja, 'Detalles': detalles}, XI, YI, PISO)
