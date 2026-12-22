"""Vagon cerrado Renfe JJ2 (Habiss) de paredes deslizantes, cuatro puertas por costado: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente'))
import plataforma as pl; from plataforma import V, sin, cos, pi; tx = pl.co.cargar('texturas_jj2', AQUI+'/texturas.py'); tex = tx.tex; B = '@sucio'; R = '@rojo'; GRAN, TEC = tex.ROJO, tex.Z['techo']
# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, PISO, ALTO, LARGO, ANCHO, PUERTA = 21.70, 16.66, 1.20, 4.10, 19.76, 2.60, 9.67
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
W, YI = ANCHO/2, LARGO/2; YE = YI+.10; YT = 10.21; XD = 1.40; ZP, ZA = 1.27, 3.54          # media caja, testero por fuera, traviesa, cara de las puertas y sus alturas
HOJAS = ((.21, 4.98), (5.02, 9.86)); SALE, CORRE = .16, YI-.02                       # las dos hojas de cada mitad, y lo que salen y corren al abrir
ARCO = [(1.475, 3.52), (1.47, 3.63), (1.40, 3.755), (1.24, 3.86), (1.0, 3.95), (.68, 4.03), (.34, 4.082), (0, ALTO)]
def arco(lv, d=0): q = [ARCO[i] for i in ((0, 1, 2, 3, 4, 5, 6, 7), (0, 1, 2, 4, 5, 7), (0, 2, 4, 7))[lv]]; q = [(x-d*(x > 1.3), z-d*(x < 1.3)) for x, z in q]; return q+[(-x, z) for x, z in q[-2::-1]]
def forro(P, a, b, z1, n):
    """chapa interior clara, con sus juntas, de a a b y hasta z1"""
    r = 0 if abs(n[1]) else 1; u = lambda p: p[r]+(3 if r == 0 else 10.3); L = abs(b[r]-a[r]); d = tex.Z['dentro']
    P.chapa(a, b, (b[0], b[1], z1), (a[0], a[1], z1), max(1, int(L/(.6, 1.2, 9)[P.lv])), (4, 2, 1)[P.lv], '#uv', n, [(*tex.uv_zona(d, u(p), z), 0) for p, z in ((a, .05), (b, .05), (b, z1-a[2]), (a, z1-a[2]))])
def caja(P):
    """techo, piso, forro de los testeros y tabique del centro"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = TEC; A = arco(P.lv); L = [0]; ny = (28, 14, 4)[P.lv]; ye = YE+.05
    for a, b in zip(A, A[1:]): L.append(L[-1]+((a[0]-b[0])**2+(a[1]-b[1])**2)**.5)
    for d, Q in ((0, A), (.035, arco(P.lv, .035))):                              # por fuera y por dentro
        for i, (a, b) in enumerate(zip(Q, Q[1:])):
            for y0, y1, e in ((-ye, 0, -1), (0, ye, 1)): n = V((-(b[1]-a[1]), 0, b[0]-a[0])); n = n if n.dot(V((a[0]+b[0], 0, a[1]+b[1]-7))) > 0 else -n; P.chapa((a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), ny//2, 1, '#uv', n if d == 0 else -n, [(*tex.uv_zona(TEC, *q), 0) for q in ((y0, L[i]), (y1, L[i]), (y1, L[i+1]), (y0, L[i+1]))])
    for s in (1, -1): P.box((s*1.437, -ye, 3.50), (s*1.478, ye, 3.535), R, 0)      # vierteaguas
    if d2:                                                                       # juntas de las chapas del techo
        for y in [k*1.41 for k in range(-6, 7)]: P.loft([[(x*1.004, y-.025, z+.004), (x*1.004, y+.025, z+.004), (x, y+.025, z-.02), (x, y-.025, z-.02)] for x, z in A], R)
        for y in [k*1.41+.705 for k in range(-7, 7)] if d1 else (): P.loft([[(x*1.002, y-.008, z+.003), (x*1.002, y+.008, z+.003), (x, y+.008, z-.02), (x, y-.008, z-.02)] for x, z in A], R)
    for e in (1, -1):
        q = [(-W, 0, PISO), (W, 0, PISO), (W, e*YI, PISO), (-W, e*YI, PISO)]; q = q if e > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.uv_zona(tex.INT, abs(y)+.02, e*x+W) for x, y, z in q]; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@int')
        forro(P, (-1.42, e*YI, PISO), (1.42, e*YI, PISO), 3.6, (0, -e, 0)); G = arco(P.lv, .03); k = len(P.v)          # testero por dentro, con su arco
        P.ab.add(P.npr); q = [(x, e*YI, z) for x, z in G]; P.add(q[::-1] if e < 0 else q, [tuple(range(len(q)))], 'blanco')
    for e in (1, -1):                                                            # paredes de separacion, hasta el techo
        forro(P, (-W, e*.18, PISO), (W, e*.18, PISO), 3.52, (0, e, 0)); P.ab.add(P.npr); q = [(x, e*.18, z) for x, z in arco(P.lv, .03) if z > 3.5]; P.add(q[::-1] if e > 0 else q, [tuple(range(len(q)))], 'blanco')
    for s in (1, -1):
        for y in (-.165, .165): P.box((s*(W-.02), y-.03, PISO), (s*(XD-.03), y+.03, 3.55), R, .008 if d1 else 0)
        P.box((s*(W-.02), -.16, PISO), (s*(W+.02), .16, 3.55), R, 0); P.box((s*(W-.03), -YI, 3.475), (s*(XD+.02), YI, 3.53), R, 0) if d2 else None          # guia de arriba
        for z in [1.62+.36*k for k in range(5)] if d1 else (): P.cyl((s*(XD-.05), -.17, z), (s*(XD-.05), .17, z), .012, 6, R)          # peldanos
        if P.lv == 2: [puerta(P, s, e) for e in (1, -1)]
def puerta(P, s, e):
    """media pared: dos hojas de cuatro panos, con marco, nervios, esquinas redondeadas y tiradores"""
    d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); L = '@lado'
    P.box((s*(XD-.062), min(e*4.95, e*5.05), ZP+.01), (s*(XD-.028), max(e*4.95, e*5.05), ZA-.04), 'hierro', 0); P.box((s*(XD-.075), min(e*.19, e*9.88), 1.248), (s*(XD-.055), max(e*.19, e*9.88), 1.32), 'hierro', 0)          # junta entre hojas y burlete de abajo
    for a, b in HOJAS:
        ya, yb = sorted((e*a, e*b)); x = XD-.02; P.box((s*(XD-.062), ya, ZP+.005), (s*(x-.001), yb, ZA-.035), L, 0); forro(P, (s*(XD-.065), ya-.03, ZP), (s*(XD-.065), yb+.03, ZP), ZA-.03, (-s, 0, 0))
        P.chapa((s*x, ya, ZP), (s*x, yb, ZP), (s*x, yb, ZA-.03), (s*x, ya, ZA-.03), (12, 8, 2)[P.lv], (6, 3, 1)[P.lv], L, X); bv = .005 if d1 else 0; p = (yb-ya)/4
        P.box((s*(x-.002), ya, ZP), (s*(XD+.006), yb, ZP+.20), L, bv)
        if not d2: continue
        P.box((s*(x-.002), ya, ZA-.10), (s*(XD+.006), yb, ZA-.03), L, bv)
        for y in (ya+.035, yb-.035): P.box((s*(x-.002), y-.035, ZP+.19), (s*(XD+.005), y+.035, ZA-.09), L, bv)
        for k in (1, 2, 3): P.box((s*(x-.002), ya+k*p-.016, ZP+.19), (s*(XD+.008), ya+k*p+.016, ZA-.09), L, 0)
        if d1:
            for y, k in ((ya+.07, 1), (yb-.07, -1)): P.prism([(y-k*.002, ZA-.098), (y+k*.12, ZA-.098), (y+k*.055, ZA-.118), (y+k*.02, ZA-.155), (y-k*.002, ZA-.22)], 'x', s*(x-.002), s*(XD+.004), L)
            for y in (ya+.45, yb-.45): P.box((s*(XD-.05), y-.09, ZP-.035), (s*(XD-.01), y+.09, ZP+.005), 'hierro', .004)          # carretones
            y = ya+.11 if s > 0 else yb-.11; P.tube([(s*(XD+.004), y, 1.62), (s*(XD+.05), y, 1.62), (s*(XD+.05), y, 1.92), (s*(XD+.004), y, 1.92)], .010, 6, 'hierro', bend=.02)          # tirador
def testero(P, e):
    """testero de chapa con montantes, mando de las puertas y escalera"""
    d1, d2 = P.lv == 0, P.lv < 2; G = arco(P.lv, .01); Y = lambda a, b: sorted((e*(YE+a), e*(YE+b)))
    P.chapa((-1.42, e*YE, .95), (1.42, e*YE, .95), (1.42, e*YE, 3.53), (-1.42, e*YE, 3.53), (8, 4, 1)[P.lv], (7, 4, 1)[P.lv], R, (0, e, 0)); P.ab.add(P.npr); q = [(x, e*YE, z) for x, z in G]; P.add(q if e < 0 else q[::-1], [tuple(range(len(q)))], R)
    for s in (1, -1):
        q = Y(-.11, .02); P.box((s*1.30, q[0], PISO-.02), (s*1.43, q[1], 3.53), R, .012 if d1 else 0)          # esquina
        if not d2: continue
        q = Y(-.003, .07); P.box((s*.50-.05, q[0], 1.18), (s*.50+.05, q[1], 3.92), R, .008 if d1 else 0); P.box((s*1.06-.03, q[0], 1.18), (s*1.06+.03, q[1], 3.80), R, .006 if d1 else 0)
        P.cyl((s*1.20, e*(YE+.08), 1.30), (s*1.20, e*(YE+.08), 3.45), .020, 8, 'hierro')          # arbol del mando de las puertas y su palanca
        for z in (1.45, 2.35, 3.30): q = Y(-.003, .11); P.box((s*1.20-.04, q[0], z-.03), (s*1.20+.04, q[1], z+.03), R, .005 if d1 else 0)
        P.viga((s*1.20, e*(YE+.12), 2.02), (s*.82, e*(YE+.12), 1.98), .05, .016, (0, e, 0), 'amarillo', .004)
        if d1: P.box((s*.78-.03, Y(-.003, .13)[0], 1.94), (s*.78+.03, Y(-.003, .13)[1], 2.0), R, .004)
    q = Y(-.003, .05); P.box((-1.36, q[0], 3.48), (1.36, q[1], 3.56), R, 0); P.box((-1.36, q[0], 2.30), (1.36, q[1], 2.36), R, 0) if d2 else None
    if d2:
        for x in (-.20, .20): P.tube([(x, e*YE, 3.30), (x, e*(YE+.12), 3.30), (x, e*(YE+.12), 1.45), (x, e*YE, 1.45)], .014, 6, R, bend=.04)
        for z in [1.60+.32*k for k in range(6)]: P.cyl((-.20, e*(YE+.12), z), (.20, e*(YE+.12), z), .011, 6, R)
        for s in (1, -1): q = Y(.0, .03); P.box((s*.80-.06, q[0], 1.40), (s*.80+.06, q[1], 1.52), 'rojo', 0)
def detalles(P):
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = GRAN; yb = YT-.02; bv = .006 if d1 else 0
    P.chapa((-1.40, -YE, PISO-.05), (1.40, -YE, PISO-.05), (1.40, YE, PISO-.05), (-1.40, YE, PISO-.05), (14, 8, 2)[P.lv], (4, 2, 1)[P.lv], B, (0, 0, -1))
    for s in (1, -1):
        X = (s, 0, 0); P.box((s*(W-.01), -yb, 1.115), (s*1.50, yb, 1.215), R, bv); P.box((s*(XD-.045), -YE, 1.21), (s*(XD-.015), YE, 1.245), 'hierro', 0)          # carril de las puertas
        P.box((s*1.455, -yb, 1.06), (s*1.495, yb, 1.12), R, 0)
        x = 1.17; pf = [(-yb, .93), (-6.6, .93), (-4.75, .60), (4.75, .60), (6.6, .93), (yb, .93)]          # larguero de panza
        P.prism([(-yb, 1.115), *pf, (yb, 1.115)], 'x', s*(x-.012), s*(x-.001), B); tr = [-yb, -8.3, -6.6, -4.75, -2.4, 0, 2.4, 4.75, 6.6, 8.3, yb]
        zb = lambda y: .93 if abs(y) > 6.6 else .60 if abs(y) < 4.75 else .60+(abs(y)-4.75)/1.85*.33
        for a, b in zip(tr, tr[1:]) if d2 else zip(pf, pf[1:]): a, b = (a, b) if d2 else (a[0], b[0]); P.chapa((s*x, a, zb(a)), (s*x, b, zb(b)), (s*x, b, 1.12), (s*x, a, 1.12), 1, 1, '@lado', X)
        for a, b in zip(pf, pf[1:]): P.viga((s*(x-.01), *a), (s*(x-.01), *b), .13, .018, (0, -(b[1]-a[1]), b[0]-a[0]), R, 0)
        for y in [e*t for t in (.8, 2.4, 4.0, 5.4, 7.0, 9.6) for e in (1, -1)] if d2 else (): P.prism([(s*x, 1.115), (s*x, .97 if abs(y) > 5 else .80), (s*(x+.03), .97 if abs(y) > 5 else .80), (s*1.44, 1.07), (s*1.44, 1.115)], 'y', y-.008, y+.008, R)          # cartelas
        for e in (1, -1):
            pl.gancho(P, 1.19, e*7.55, 1.08, s)
            for y in (.32, 4.90, 5.12, 9.65) if d2 else (): c = e*y; P.prism([(c-.10, 1.150), (c+.02, 1.150), (c+.10, 1.185), (c+.02, 1.20), (c-.10, 1.18)], 'x', s*1.498, s*1.525, 'amarillo', .003 if d1 else 0)          # trinquetes de las puertas
        pl.volante(P, (s*1.54, -s*7.0, 1.03), .22, s, 'amarillo', .36)
        for y in (-1.3, .5) if d2 else (): c = s*y; P.box((s*(x-.002), c-.09, .72), (s*(x+.03), c+.09, .90), R, bv); P.viga((s*(x+.04), c, .80), (s*(x+.04), c+.05, .66), .035, .012, X, 'amarillo', .003)          # mandos del freno
    P.box((-.16, -yb, .90), (.16, yb, 1.14), B, 0)
    for y in [k*1.6 for k in range(-6, 7)] if d2 else (-4.8, 0, 4.8): P.box((-1.16, y-.05, .94), (1.16, y+.05, 1.14), B, 0)
    for y in (-PIVOTES/2, PIVOTES/2): P.box((-1.16, y-.26, .88), (1.16, y+.26, 1.14), B, .01 if d1 else 0)
    for e in (1, -1): a, b = sorted((e*YT, e*(YT-.12))); P.box((-1.46, a, .86), (1.46, b, 1.215), R, bv or 0); testero(P, e)
    for M in (pl.Matrix(), pl.ROT):
        P.M = M; pl.topes(P, -YT, -TOPES/2, 1.04, 'rect'); pl.enganche(P, -YT, 1.0); pl.estribo(P, 1.44, -YT+.16, .90, 1)
        if d2: P.tube([(1.22, -YT+.02, 1.10), (1.22, -YT-.06, 1.25), (1.22, -YT-.06, 1.60), (1.22, -YE, 1.68)], .013, 6, 'amarillo', bend=.05)
    P.M = pl.Matrix(); pl.freno(P, 1.6, z=.80)
    if d2: P.tube([(.62, -9.9, .92), (.62, -6.4, .92), (.95, -5.6, .84), (.95, 5.6, .84), (.62, 6.4, .92), (.62, 9.9, .92)], .02, 7, B, bend=.2)
def pistas(O):
    su = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))
    for s, l in ((1, 'izq'), (-1, 'der')):
        for e, n in ((-1, 1), (1, 2)): pl.mover(O[f'Puertas_{l}_{n}'], f'Puertas_{l}_{n}_abrir', [(f, (s*SALE*su((f-1)/20), -e*CORRE*su((f-17)/74), 0)) for f in (*range(1, 26, 3), *range(26, 92, 5))])
PARTES = {'Caja': caja, 'Detalles': detalles, **{f'Puertas_{l}_{n}': (lambda P, s=s, e=e: P.lv < 2 and puerta(P, s, e)) for s, l in ((1, 'izq'), (-1, 'der')) for e, n in ((-1, 1), (1, 2))}}
if __name__ == '__main__': pl.generar('Renfe_JJ2', 'JJ2', SAL, tex, PIVOTES, PARTES, PISO, pistas=pistas)
