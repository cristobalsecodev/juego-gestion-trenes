"""Furgon Renfe serie DV-340.000, para el jefe de tren y los paquetes, sobre el bastidor de los J-300.000: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el del jefe de tren), Z = 0 en la cabeza del carril. Los dos costados son iguales, en espejo: todo lo que hay en y, lo hay en los dos."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente'))
import abierto as ab; from abierto import pl, V, sin, cos, pi, B, R; co = pl.co; tx = co.cargar('texturas_dv', AQUI+'/texturas.py'); tex = tx.tex; VERDE = tex.ROJO
# ---- medidas publicadas
TOPES, EMPATE, ANCHO = 9.95, 6.0, 2.65
# ---- medidas de los J-300.000, de los que hereda el bastidor, o tomadas de las fotos (ver README)
YT = 4.375; ALTO, ZA, ZB, PISO = 3.706, 3.35, 1.17, 1.22; XE = ANCHO/2; XI = XE-.05; ALERO = XE+.08
POST = (-4.30, -3.27, -2.18, -.93, .93, 1.93, 3.02, 4.30); PJ = (-4.06, -3.46); MIR = (-2.97, -2.33); VT = (-2.02, -1.60); PUERTA = .87; LUV = (2.0, 2.95); PER = (3.58, 4.14)          # montantes, puerta del jefe de tren, mirador, ventanillas, media puerta, persiana y rejilla de la perrera
XP = XE+.045; XD = XP+.012; CORRE = 1.86; TAB = -1.30                            # cara de los montantes, dorso de la puerta, recorrido y mamparo
j = co.cargar('modelo_j3', co.RAIZ+'/vagones/renfe_j300000/fuente/modelo.py')
def arco(lv, d=0):
    n = (9, 4, 2)[lv]; q = [(ALERO*(1-(i/n)**1.25), 0) for i in range(n+1)]; q = [(x-d*(i == 0), ALTO-.356*(x/ALERO)**2.2-d) for i, (x, _) in enumerate(q)]; return q+[(-x, z) for x, z in q[-2::-1]]
j.arco, j.tex, j.TEC, j.Y1, j.Y2 = arco, tex, tex.Z['techo'], -YT, YT; zt = j.zt
def pared(P, s, huecos):
    """costado de chapa entre testeros, por fuera y por dentro, con los huecos (y0, y1, z0, z1) libres"""
    ys = sorted({-YT, YT, *(q for h in huecos for q in h[:2])}); zs = sorted({ZB, ZA, *(q for h in huecos for q in h[2:])})
    for a, b in zip(ys, ys[1:]):
        for c, d in zip(zs, zs[1:]):
            m, n = (a+b)/2, (c+d)/2; nu, nv = max(1, round((b-a)/.35)), max(1, round((d-c)/.35))
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in huecos): continue
            P.chapa((s*XE, a, c), (s*XE, b, c), (s*XE, b, d), (s*XE, a, d), nu, nv, '@lado', (s, 0, 0)); c_ = max(c, PISO); P.chapa((s*XI, a, c_), (s*XI, b, c_), (s*XI, b, d), (s*XI, a, d), nu, nv, '@int', (-s, 0, 0))
def marco(P, s, a, b, c, d, g=.045, t=.018, col=R):
    for q in (((s*(XE-.002), a-g, c-g), (s*(XE+t), b+g, c)), ((s*(XE-.002), a-g, d), (s*(XE+t), b+g, d+g)), ((s*(XE-.002), a-g, c), (s*(XE+t), a, d)), ((s*(XE-.002), b, c), (s*(XE+t), b+g, d))): P.box(*q, col, 0)
def lamas(P, s, a, b, c, d, n, vertical=False, x=XE, fondo='negro'):
    """hueco oscuro con laminas o barrotes"""
    P.box((s*(x-.03), a, c), (s*(x+.001), b, d), fondo, 0)
    if P.lv > 1: return
    for k in range(n):
        t = (k+.5)/n
        if vertical: y = a+(b-a)*t; P.box((s*x, y-.011, c), (s*(x+.012), y+.011, d), R, 0)
        else: z = c+(d-c)*t; h = (d-c)/n; P.viga((s*(x+.006), a, z), (s*(x+.006), b, z), h*.75, .008, (s, 0, .9), R, 0)
def testero(P, y, e):
    """testero de chapa con la puerta de paso condenada, sus montantes, la cruz de riostras y la repisa"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; X = [-XE, -.42, .42, XE] if P.lv == 2 else [-XE, -.9, -.42, 0, .42, .9, XE]; f = lambda a, b: sorted((y+e*a, y+e*b))
    for a, b in zip(X, X[1:]):
        q = [(a, ZB), (b, ZB), (b, zt(b, P.lv)), (a, zt(a, P.lv))]; P.chapa(*[(x, y, z) for x, z in q], 1, (6, 3, 1)[P.lv], '#uv', (0, e, 0), [(*tex.uv_frente(x, z, e), 0) for x, z in q]); a_, b_ = max(a, -XI), min(b, XI); w = y-e*.05; P.chapa((a_, w, PISO), (b_, w, PISO), (b_, w, zt(b_, P.lv)), (a_, w, zt(a_, P.lv)), 1, 2, '@int', (0, -e, 0))
    for s in (1, -1):
        q = f(-.075, .014); P.box((s*(XE-.075), q[0], .94), (s*(XE+.014), q[1], ZA-.02), R, bv); q = f(-.003, .055); P.box((s*.44-.03, q[0], .94), (s*.44+.03, q[1], zt(.47, P.lv)-.004), R, bv)
        if not d2: continue
        q = f(-.002, .012); P.box((s*.44-.062, q[0], .94), (s*.44+.062, q[1], zt(.51, P.lv)-.006), R, 0)
        for p, q in (((1.24, ZA-.10), (.50, 2.45)), ((.50, 1.95), (1.24, 1.26))): P.viga((s*p[0], y+e*.020, p[1]), (s*q[0], y+e*.020, q[1]), .055, .038, (0, e, 0), R, bv)
        P.viga((-s*.40, y+e*(.020-.004*s), 2.16), (s*.40, y+e*(.020-.004*s), 2.60), .055, .034, (0, e, 0), R, bv)
        if d1: [P.bolt((s*.44+k*.047, y+e*.012, z), (0, e, 0), .010, R) for z in np.arange(1.1, 3.3, .36) for k in (1, -1)]
        q = f(0, .10); P.box((s*1.10-.05, q[0], 1.80), (s*1.10+.05, q[1], 1.81), R, 0); q = f(0, .02); P.box((s*1.10-.035, q[0], 1.72), (s*1.10+.035, q[1], 1.81), R, 0); q = f(.0, .012); P.box((s*(XE-.10)-.03, q[0], 1.02), (s*(XE-.10)+.03, q[1], 1.14), 'amarillo', 0)
    if d2:
        q = f(.05, .24); P.box((-.50, q[0], 2.07), (.50, q[1], 2.10), R, bv); [P.viga((x, y+e*.055, 1.90), (x, y+e*.20, 2.07), .03, .012, (1, 0, 0), R, 0) for x in (-.40, .40)]          # repisa
        P.cyl((-.02*e, y+e*.01, 3.24), (-.02*e, y+e*.075, 3.24), .055, 10, 'rojo'); P.cyl((-.02*e, y+e*.075, 3.24), (-.02*e, y+e*.085, 3.24), .044, 10, 'hierro')          # farol de cola
        P.tube([(e*.98, y+e*.01, 2.75), (e*.98, y+e*.09, 2.75), (e*.98, y+e*.09, 1.42), (e*.98, y+e*.01, 1.42)], .013, 6, B, bend=.04)
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = VERDE; bv = .005 if d1 else 0; j.techo(P); testero(P, -YT, -1); testero(P, YT, 1)
    P.chapa((-XI, -YT+.05, PISO), (XI, -YT+.05, PISO), (XI, YT-.05, PISO), (-XI, YT-.05, PISO), 6, 20, '@int', (0, 0, 1))
    for w, e in ((TAB, 1), (TAB-.03, -1)): P.chapa((-XI, w, PISO), (XI, w, PISO), (XI, w, ZA), (-XI, w, ZA), 2, 2, '@int', (0, e, 0))          # mamparo del departamento del jefe de tren
    P.chapa((-XI, TAB, ZA), (XI, TAB, ZA), (XI*.5, TAB, zt(XI*.5, P.lv)), (-XI*.5, TAB, zt(XI*.5, P.lv)), 1, 1, '@int', (0, 1, 0))
    if d2:                                                                       # perreras, por dentro
        P.box((-XI+.01, 3.42, PISO), (XI-.01, YT-.06, PISO+.85), '@int', 0)
    for s in (1, -1):
        X = (s, 0, 0); pared(P, s, [(-PUERTA, PUERTA, PISO, 3.24)] if d2 else [])
        P.box((s*(XI-.02), -PUERTA-.01, 3.24), (s*(XE+.014), PUERTA+.01, ZA), R, 0) if d2 else None; P.box((s*(XI-.02), -PUERTA, ZB), (s*(XE+.012), PUERTA, PISO+.004), 'hierro', 0)
        for y in POST:
            if abs(y) > 4.2: continue
            P.box((s*(XE-.003), y-.028, .93), (s*(XP if d2 else XE+.04), y+.028, ZA), R, bv)
            if d2: P.box((s*(XE-.002), y-.060, .93), (s*(XE+.010), y+.060, ZA), R, 0)
            if d1: [P.bolt((s*(XE+.010), y+k*.044, z), X, .010, R) for z in np.arange(1.28, 3.3, .40) for k in (1, -1)]
        if d2:
            for (a, za), (b, zb) in (((-2.12, 2.18), (-.99, ZB+.06)), ((.99, ZA-.08), (1.87, ZB+.06)), ((3.08, ZB+.06), (3.52, 2.0)), ((3.52, 2.0), (4.24, ZA-.06))): P.viga((s*(XE+.014), a, za), (s*(XE+.014), b, zb), .055, .026, X, R, .004 if d1 else 0)
        # puerta del jefe de tren, con su ventana
        a, b = PJ; marco(P, s, a, b, 1.06, 3.16, .035, .022); P.box((s*(XE-.02), a, ZB-.10), (s*(XE+.004), b, ZB+.01), R, 0); P.box((s*(XE-.01), a+.09, 2.17), (s*(XE+.006), b-.09, 3.03), 'cristal', 0)
        if d2:
            marco(P, s, a+.10, b-.10, 2.18, 3.02, .035, .012); P.box((s*(XE-.002), a+.08, 1.28), (s*(XE+.010), b-.08, 1.32), R, 0); P.box((s*(XE-.002), a+.08, 1.80), (s*(XE+.010), b-.08, 1.84), R, 0)
            P.cyl((s*XE, b-.05, 1.98), (s*(XE+.05), b-.05, 1.98), .012, 6, 'hierro'); P.viga((s*(XE+.05), b-.04, 1.98), (s*(XE+.05), b-.17, 1.97), .025, .012, X, 'hierro', 0)
            for y in (a-.10, b+.09): P.tube([(s*XE, y, 1.35), (s*(XE+.06), y, 1.38), (s*(XE+.06), y, 2.25), (s*XE, y, 2.28)], .012, 6, 'hierro', bend=.03)
        # mirador: caja que sobresale, con cristal a los dos lados
        a, b = MIR; q = [(s*(XE-.002), 2.10), (s*(XE+.20), 2.16), (s*(XE+.20), 2.70), (s*(XE-.002), 2.86)]; P.prism(q, 'y', a, b, R)
        for y, e in ((a, -1), (b, 1)): P.box((s*(XE+.03), min(y, y+e*.006), 2.24), (s*(XE+.165), max(y, y+e*.006), 2.66), 'cristal', 0)
        if d2: P.viga((s*(XE+.12), a-.03, 2.785), (s*(XE+.12), b+.03, 2.785), .27, .014, (s*.62, 0, .78), R, 0)
        for z0, z1 in ((2.24, 2.62), (2.72, 3.10)):                               # ventanillas
            P.box((s*(XE-.01), VT[0], z0), (s*(XE+.004), VT[1], z1), 'cristal', 0)
            if d2: marco(P, s, *VT, z0, z1, .032, .016)
        lamas(P, s, *LUV, 2.72, 3.22, 5, x=XE+.004)
        for z0, z1 in ((1.42, 1.66), (1.72, 1.96)): lamas(P, s, *PER, z0, z1, 6, True, x=XE+.004)
        if d2:
            marco(P, s, *LUV, 2.72, 3.22, .03, .016); P.box((s*(XE-.002), PER[0]-.06, 1.34), (s*(XE+.008), PER[1]+.06, 1.38), R, 0); P.box((s*XE, 2.36, 2.24), (s*(XE+.022), 2.74, 2.27), 'hierro', 0); [P.box((s*XE, y-.035, 2.21), (s*(XE+.034), y+.035, 2.30), R, 0) for y in (2.42, 2.68)]
        a, b = -1.02, 2.88; P.box((s*(XE-.002), a, 3.292), (s*(XD+.070), b, 3.345), R, bv); P.box((s*(XD+.052), a, 3.235), (s*(XD+.070), b, 3.30), R, 0)          # guia de la puerta y carril
        P.box((s*(XP-.012), -.92, 1.115), (s*(XD+.050), 2.80, 1.135), 'hierro', 0); [P.box((s*(XE-.08), y-.03, 1.06), (s*(XD+.045), y+.03, 1.116), 'hierro', 0) for y in (-.8, 0, .8, 1.7, 2.6) if d2]
        for z, w in ((.80, .16), (.48, .24)) if d2 else (): P.box((s*(XE-.03)-s*w, PJ[0]+.02, z), (s*(XE+.02), PJ[1]-.02, z+.028), R, bv)          # peldanos del jefe de tren
        for y in (PJ[0]+.05, PJ[1]-.05) if d2 else (): P.box((s*(XE-.05), y-.02, .48), (s*(XE-.036), y+.02, 1.12), R, 0)
        P.box((s*(XE-.14), -1.08, .515), (s*(XE+.09), 1.08, .545), B, bv)
        if P.lv == 2: puerta(P, s)
    # chimeneas: la de la estufa, con caperuza, y un respiradero
    f = lambda x: zt(x, P.lv); y = -3.95; P.cyl((-.55, y, f(-.55)-.03), (-.55, y, 3.86), .045, 10, 'negro'); P.lathe((-.55, y, 3.84), (0, 0, 1), [(.10, 0), (.10, .01), (.004, .17)], 12, 'negro')
    P.cyl((.0, -1.75, f(0)-.03), (.0, -1.75, 3.83), .05, 10, 'negro'); P.lathe((0, -1.75, 3.80), (0, 0, 1), [(.05, 0), (.095, .02), (.095, .19), (.07, .21), (.004, .215)], 14, 'negro')
def puerta(P, s):
    """hoja de chapa con marco, montante central, riostras en V y respiraderos de barrotes arriba"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = VERDE; X = (s, 0, 0); w, z0, z1 = PUERTA+.03, 1.15, 3.285; x = XD+.020; bv = .004 if d1 else 0
    P.chapa((s*x, -w, z0), (s*x, w, z0), (s*x, w, z1), (s*x, -w, z1), 7, 8, '@lado', X); P.chapa((s*XD, -w, z0), (s*XD, w, z0), (s*XD, w, z1), (s*XD, -w, z1), 5, 6, '@int', (-s, 0, 0))
    for y in (w, -w): P.box((s*(XD-.001), y-.045 if y > 0 else y-.001, z0), (s*(x+.016), y+.001 if y > 0 else y+.045, z1), R, bv)
    for a, b in ((z0, z0+.06), (z1-.06, z1)): P.box((s*(XD-.001), -w+.04, a), (s*(x+.014), w-.04, b), R, 0)
    for k in (1, -1): a, b = sorted((k*.10, k*(w-.10))); lamas(P, s, a, b, 2.82, 3.17, 9, True, x=x+.002)
    if not d2: return
    P.box((s*(x-.002), -.028, z0+.05), (s*(x+.020), .028, z1-.05), R, bv); P.box((s*(x-.002), -w+.04, 2.75), (s*(x+.012), w-.04, 2.79), R, 0); [P.viga((s*(x+.008), k*.05, 2.74), (s*(x+.008), k*(w-.07), z0+.08), .045, .018, X, R, bv) for k in (1, -1)]
    if d1: [P.box((s*(XD+.004), y-.05, z0-.035), (s*(XD+.026), y+.05, z0+.01), 'hierro', .003) for y in (-.60, .60)]
    P.box((s*(x+.014), -w-.01, 1.86), (s*(x+.040), -w+.06, 1.95), 'hierro', bv); P.viga((s*(x+.036), -w+.02, 1.90), (s*(x+.036), -w+.24, 1.875), .035, .012, X, 'hierro', bv); P.tube([(s*(x+.012), w-.08, 1.86), (s*(x+.05), w-.08, 1.90), (s*(x+.05), w-.08, 2.10), (s*(x+.012), w-.08, 2.14)], .011, 6, 'hierro', bend=.02)
def detalles(P):
    """bastidor negro, topes, rodaje y freno"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = tex.SUCIO; ab.bastidor(P, XE-.01, YT, [y for y in POST if abs(y) < 4.2], ZB-.012); ab.bajos(P, YT, TOPES)
    P.chapa((-XE+.01, -YT, ZB-.004), (XE-.01, -YT, ZB-.004), (XE-.01, YT, ZB-.004), (-XE+.01, YT, ZB-.004), 2, 4, B, (0, 0, -1))
    for s in (1, -1):
        if d2: pl.estribo(P, XE-.02, YT-.16, .93, s)
        for q in (-.88, 0, .88) if d2 else (): P.viga((s*(XE-.03), q, .53), (s*1.07, q, .70), .05, .012, (0, 1, 0), B, 0)
def pistas(O):
    su = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))
    for l in ('izq', 'der'): pl.mover(O[f'Puertas_{l}_1'], f'Puertas_{l}_1_abrir', [(f, (0, CORRE*su((f-1)/60), 0)) for f in range(1, 62, 5)])
PARTES = {'Caja': caja, 'Detalles': detalles, **{f'Puertas_{l}_1': (lambda P, s=s: puerta(P, s) if P.lv < 2 else None) for s, l in ((1, 'izq'), (-1, 'der'))}}
if __name__ == '__main__': pl.generar('Renfe_DV', 'DV', SAL, tex, EMPATE, PARTES, PISO, ab.de.R2, pistas)
