"""Vagon cerrado Renfe J-300.000, de tablas, con plataforma para el freno de mano: geometria en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y (el de la plataforma), Z = 0 en la cabeza del carril.
r = posicion a lo largo hacia la derecha de quien mira cada costado: los dos son iguales, girados 180 grados."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente'))
import abierto as ab; from abierto import pl, V, sin, cos, pi, B, R; tx = pl.co.cargar('texturas_j300000', AQUI+'/texturas.py'); tex = tx.tex; GRIS = tex.ROJO; TEC = tex.Z['techo']
# ---- medidas acotadas en el plano (ver README)
TOPES, EMPATE, BASTIDOR, ALTO, LARGO, ANCHO, ESP, ZT = 9.95, 6.0, 8.75, 3.706, 8.05, 2.804, .023, 1.06
# ---- medidas tomadas del plano y las fotos
PISO, ZB = 1.22, 1.185; XI = ANCHO/2; XE = XI+ESP; YT = BASTIDOR/2; Y2 = YT; Y1 = Y2-LARGO-2*ESP; ZA = 3.35          # piso, canto de las tablas, caras del costado y de los testeros (Y1, el de la plataforma), alero
POST, VENT, PUERTA = (.87, 1.965, 2.965), (2.69, 3.31), .87; XP = XE+.060; XD = XP+.012; CORRE = 1.82                 # montantes, ventana, media puerta; cara de los montantes, dorso de la puerta y lo que corre
def arco(lv, d=0):
    n = (9, 4, 2)[lv]; q = [(1.505*(1-(i/n)**1.25), 0) for i in range(n+1)]; q = [(x-d*(i == 0), ALTO-.371*(x/1.505)**2.2-d) for i, (x, _) in enumerate(q)]; return q+[(-x, z) for x, z in q[-2::-1]]
def zt(x, lv):
    """altura de la cara de abajo del techo en x"""
    q = arco(lv, .02)[::-1]
    for (a, b), (c, d) in zip(q, q[1:]):
        if a <= x <= c: return b+(d-b)*(x-a)/(c-a)
    return q[0][1]
def panel(P, s, r0, r1, z0, z1):
    """tablas por fuera y por dentro, entre r0 y r1"""
    a, b = sorted((s*r0, s*r1)); n = max(1, round((b-a)/(.5, 1, 9)[P.lv])); m = max(1, round((z1-z0)/(.45, .9, 9)[P.lv]))
    P.chapa((s*XE, a, z0), (s*XE, b, z0), (s*XE, b, z1), (s*XE, a, z1), n, m, '@lado', (s, 0, 0)); a, b = max(a, Y1+ESP), min(b, Y2-ESP); P.chapa((s*XI, a, max(z0, PISO)), (s*XI, b, max(z0, PISO)), (s*XI, b, z1), (s*XI, a, z1), n, m, '@int', (-s, 0, 0))
def techo(P):
    A, L = arco(P.lv), [0]; ny = (12, 6, 1)[P.lv]; a, b = Y1-.10, Y2+.10
    for p, q in zip(A, A[1:]): L.append(L[-1]+((p[0]-q[0])**2+(p[1]-q[1])**2)**.5)
    for d, Q in ((0, A), (.02, arco(P.lv, .02))):
        for i, (p, q) in enumerate(zip(Q, Q[1:])):
            n = V((-(q[1]-p[1]), 0, q[0]-p[0])); n = n if n.z > 0 else -n; P.chapa((p[0], a, p[1]), (p[0], b, p[1]), (q[0], b, q[1]), (q[0], a, q[1]), ny, 1, '#uv', n if d == 0 else -n, [(*tex.uv_zona(TEC, *u), 0) for u in ((a+5, L[i]), (b+5, L[i]), (b+5, L[i+1]), (a+5, L[i+1]))])
    for y, e in ((a, -1), (b, 1)):                                               # canto del techo
        for p, q, u, v in zip(A, A[1:], arco(P.lv, .02), arco(P.lv, .02)[1:]): P.chapa((p[0], y, p[1]), (q[0], y, q[1]), (v[0], y, v[1]), (u[0], y, u[1]), 1, 1, 'negro', (0, e, 0))
    for s in (1, -1): P.chapa((s*A[0][0], a, A[0][1]), (s*A[0][0], b, A[0][1]), (s*(A[0][0]-.02), b, A[0][1]-.02), (s*(A[0][0]-.02), a, A[0][1]-.02), 1, 1, 'negro', (s, 0, -1))
    if P.lv == 0:                                                                # juntas de la lona y cerchas
        for y in [a+.9+1.29*k for k in range(6)]: P.loft([[(x*1.001, y-.03, z+.005), (x*1.001, y+.03, z+.005), (x, y+.03, z-.01), (x, y-.03, z-.01)] for x, z in A], 'polvo')
        for y in (-2.965, -.95, .95, 2.965): P.loft([[(x*.93, y-.025, z-.022), (x*.93, y+.025, z-.022), (x*.90, y+.025, z-.075), (x*.90, y-.025, z-.075)] for x, z in A], 'hierro')
def testero(P, y, e, diag):
    """testero de tablas con sus montantes; diag: con las riostras en cruz que lleva el de la plataforma"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .005 if d1 else 0; X = [-XE, -.42, .42, XE] if P.lv == 2 else [-XE, -1.0, -.42, 0, .42, 1.0, XE]
    for a, b in zip(X, X[1:]):
        for w, col, n in ((y, '#uv', e), (y-e*ESP, '@int', -e)):
            if col == '#uv': q = [(a, ZB), (b, ZB), (b, zt(b, P.lv)), (a, zt(a, P.lv))]; P.chapa(*[(x, w, z) for x, z in q], 1, (6, 3, 1)[P.lv], '#uv', (0, n, 0), [(*tex.uv_frente(x, z, e), 0) for x, z in q])
            else: a_, b_ = max(a, -XI), min(b, XI); P.chapa((a_, w, PISO), (b_, w, PISO), (b_, w, zt(b_, P.lv)), (a_, w, zt(a_, P.lv)), 1, (4, 2, 1)[P.lv], '@int', (0, n, 0))
    f = lambda a, b: sorted((y+e*a, y+e*b))
    for s in (1, -1):
        q = f(-.09, .012); P.box((s*(XE-.075), q[0], .94), (s*(XE+.012), q[1], ZA-.03), R, bv)          # esquina
        q = f(-.003, .065); P.box((s*.42-.028, q[0], .92), (s*.42+.028, q[1], zt(.45, P.lv)), R, bv)
        if d2: q = f(-.002, .02); P.box((s*.42-.055, q[0], .92), (s*.42+.055, q[1], zt(.48, P.lv)-.005), R, 0)
        if d2 and diag:
            for p, q in (((1.36, ZA-.12), (.46, 2.45)), ((.46, 2.10), (1.36, 1.24))): P.viga((s*p[0], y+e*.022, p[1]), (s*q[0], y+e*.022, q[1]), .055, .042, (0, e, 0), R, bv)
            P.viga((-s*.39, y+e*(.022-.003*s), 2.12), (s*.39, y+e*(.022-.003*s), 2.43), .055, .040, (0, e, 0), R, bv)
        if d2: q = f(0, .10); P.box((s*1.22-.05, q[0], 1.96), (s*1.22+.05, q[1], 1.97), R, 0); P.box((s*1.22-.03, q[0], 1.89), (s*1.22+.03, q[0]+.02 if e > 0 else q[1], 1.97), R, 0)          # portasenales
def ventana(P, s, r0, r1, abierta):
    """hueco con su reja y la trampilla de chapa, que sube y baja por el montante"""
    d1, d2 = P.lv == 0, P.lv < 2; z0, z1 = VENT; m = (r0+r1)/2; h = z1-z0; zc = z0-.66 if abierta else z0; a, b = sorted((s*(r0+.045), s*(r1-.045))); x = XE+.012; X = (s, 0, 0)
    P.box((s*(XE-.002), a, zc), (s*x, b, zc+h), R, 0)
    if abierta:
        for z in (z0, z0+h/3, z0+2*h/3): P.box((s*(XI+.004), a-.04, z-.012), (s*(XE+.006), b+.04, z+.012), R, 0) if d2 else None
        P.box((s*(XI+.004), s*m-.015, z0), (s*(XE+.008), s*m+.015, z1), R, 0)
    if not d2: return
    e = .028
    for p, q, t in (((a+.05, zc+e), (b-.05, zc+e), 0), ((a+.05, zc+h-e), (b-.05, zc+h-e), 0), ((a+e, zc), (a+e, zc+h), .002), ((b-e, zc), (b-e, zc+h), .002), ((a+.06, zc+.06), (b-.06, zc+h-.06), -.004), ((a+.06, zc+h-.06), (b-.06, zc+.06), -.007)): P.viga((s*(x+.004+t), *p), (s*(x+.004+t), *q), .042, .018, X, R, .003 if d1 else 0)
    zb = zc-.02; P.prism([(s*m-.16, zb+.02), (s*m+.16, zb+.02), (s*m+.16, zb-.01), (s*m+.022, zb-.15), (s*m-.022, zb-.15), (s*m-.16, zb-.01)], 'x', s*(XE-.002), s*(XE+.026), R); P.box((s*(XE-.002), s*m-.018, ZB+.01), (s*(XE+.022), s*m+.018, zb-.14), R, 0)          # guia
    if d1: [P.box((s*(XE-.002), y-.03, 2.02), (s*(XE+.05), y+.03, 2.08), R, .004) for y in (a, b)]          # pestillos
def caja(P):
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = GRIS; bv = .006 if d1 else 0; techo(P); testero(P, Y1, -1, True); testero(P, Y2, 1, False)
    P.chapa((-XI, Y1+ESP, PISO), (XI, Y1+ESP, PISO), (XI, Y2-ESP, PISO), (-XI, Y2-ESP, PISO), (3, 2, 1)[P.lv], (10, 5, 1)[P.lv], '@int', (0, 0, 1))
    for s in (1, -1):
        ri, rd = (Y1, Y2) if s > 0 else (-Y2, -Y1); X = (s, 0, 0); g = P.lv < 2
        panel(P, s, ri, -POST[2], ZB, ZA); panel(P, s, -POST[2], -POST[1], ZB, VENT[0]); panel(P, s, -POST[1], -POST[0], ZB, ZA); panel(P, s, POST[0], rd, ZB, ZA)          # el hueco de la puerta queda libre
        P.box((s*(XI-.03), -PUERTA-.02, 3.24), (s*(XE+.02), PUERTA+.02, ZA), R, 0); P.box((s*(XI-.03), s*(-POST[2]) if s < 0 else -POST[2], VENT[1]), (s*(XE+.004), s*(-POST[1]) if s < 0 else -POST[1], ZA), R, 0) if s > 0 else P.box((s*(XI-.03), POST[1], VENT[1]), (s*(XE+.004), POST[2], ZA), R, 0)
        P.box((s*(XI-.02), -PUERTA, ZB), (s*(XE+.015), PUERTA, PISO+.004), 'hierro', 0)          # umbral
        for r in [k*t for t in POST for k in (1, -1)]:
            y = s*r; P.box((s*(XE-.003), y-.030, .93), (s*XP, y+.030, ZA), R, bv)
            if d2: P.box((s*(XE-.002), y-.062, .93), (s*(XE+.012), y+.062, ZA), R, 0)          # alas del perfil
            if d1: [P.bolt((s*(XE+.012), y+k*.046, z), X, .010, R) for z in [1.28+.43*i for i in range(5)] for k in (1, -1)]
        if d2:                                                                   # diagonales
            for (a, za), (b, zb) in (((ri+.07, ZA-.06), (-POST[2]-.06, ZB+.05)), ((-POST[1]+.06, ZB+.05), (-POST[0]-.06, ZA-.08)), ((POST[0]+.06, ZA-.08), (POST[1]-.06, ZB+.05)), ((POST[2]+.06, ZB+.05), (rd-.07, ZA-.06))): P.viga((s*(XE+.018), s*a, za), (s*(XE+.018), s*b, zb), .060, .034, X, R, .004 if d1 else 0)
        ventana(P, s, -POST[2], -POST[1], True); ventana(P, s, POST[1], POST[2], False)
        a, b = sorted((-s*1.02, s*2.88)); P.box((s*(XE-.002), a, 3.292), (s*(XD+.075), b, 3.36), R, bv); P.box((s*(XD+.055), a, 3.235), (s*(XD+.075), b, 3.30), R, 0)          # guia de la puerta con su vierteaguas
        a, b = sorted((-s*.92, s*2.80)); P.box((s*(XP-.02), a, 1.115), (s*(XD+.055), b, 1.135), 'hierro', 0); [P.box((s*(XE-.10), s*r-.03, 1.06), (s*(XD+.05), s*r+.03, 1.116), 'hierro', 0) for r in (-.8, 0, .8, 1.7, 2.6) if d2]          # carril de abajo
        for z, w in ((.78, .22), (.45, .26)) if d2 else (): P.box((s*(XE-.02)-s*w, -YT+.06, z), (s*(XE-.02), Y1-.06, z+.028), R, bv)          # peldanos de la plataforma
        P.box((s*(XE-.14), -1.08, .515), (s*(XE+.10), 1.08, .545), R, bv)          # estribo corrido
        if P.lv == 2: puerta(P, s)
    n = (4, 4, 1)[P.lv]; a = (Y1+YT-.015)/n                                       # tablas de la plataforma
    for i in range(n): q = -YT+i*a; P.box((-XE+.03, q+.005, ZB-.02), (XE-.03, q+a-.005, ZB+.028), R, bv)
def puerta(P, s):
    """hoja de tablas con marco, montante en el centro y dos diagonales"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = GRIS; X = (s, 0, 0); w, z0, z1 = PUERTA+.03, 1.15, 3.285; x = XD+.022; bv = .004 if d1 else 0
    P.chapa((s*x, -w, z0), (s*x, w, z0), (s*x, w, z1), (s*x, -w, z1), (4, 2, 1)[P.lv], (5, 3, 1)[P.lv], '@lado', X); P.chapa((s*XD, -w, z0), (s*XD, w, z0), (s*XD, w, z1), (s*XD, -w, z1), (4, 2, 1)[P.lv], (4, 2, 1)[P.lv], '@int', (-s, 0, 0))
    for y in (w, -w): P.box((s*(XD-.001), y-.045 if y > 0 else y-.001, z0), (s*(x+.016), y+.001 if y > 0 else y+.045, z1), R, bv)
    for a, b in ((z0, z0+.07), (z1-.06, z1)): P.box((s*(XD-.001), -w+.04, a), (s*(x+.014), w-.04, b), R, 0)
    if not d2: return
    P.box((s*(x-.002), -.026, z0+.06), (s*(x+.016), .026, z1-.05), R, bv); [P.viga((s*(x+.006), k*.04, z1-.09), (s*(x+.006), k*(w-.07), z0+.09), .045, .018, X, R, bv) for k in (1, -1)]
    if d1:
        for y in (-w+.022, 0, w-.022): [P.bolt((s*(x+.016), y, z), X, .010, R) for z in [1.30+.27*i for i in range(8)]]
        for y in (-.60, .60): P.box((s*(XD+.004), y-.05, z0-.035), (s*(XD+.030), y+.05, z0+.01), 'hierro', .003)          # ruedas
    y = -s*(w-.02); P.box((s*(x+.014), y-.03, 1.86), (s*(x+.045), y+.03, 1.93), 'hierro', bv); P.viga((s*(x+.040), y+s*.03, 1.90), (s*(x+.040), y-s*.20, 1.875), .035, .012, X, 'hierro', bv)          # cierre
    y = s*(w-.08); P.tube([(s*(x+.012), y, 1.90), (s*(x+.055), y, 1.94), (s*(x+.055), y, 2.10), (s*(x+.012), y, 2.14)], .011, 6, 'hierro', bend=.02)          # tirador
def detalles(P):
    """bastidor negro, plataforma del freno de mano, estribos y rodaje"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = tex.SUCIO; bv = .005 if d1 else 0; ys = sorted(k*t for t in (*POST, 3.75) for k in (1, -1)); ab.bastidor(P, XE, YT, ys, ZB-.02); ab.bajos(P, YT, TOPES)
    P.chapa((-XE+.01, Y1, ZB-.015), (XE-.01, Y1, ZB-.015), (XE-.01, Y2, ZB-.015), (-XE+.01, Y2, ZB-.015), (4, 2, 1)[P.lv], (8, 4, 1)[P.lv], B, (0, 0, -1))
    y = -YT+.035                                                                 # barandilla y freno de mano
    for x in (-1.30, -.45, .45, 1.30) if d2 else (-1.30, 1.30): P.box((x-.030, y-.012, .95), (x+.030, y+.012, 2.02 if abs(x) > 1 else 1.98), B, bv)
    P.box((-1.30, y-.008, 1.93), (1.30, y+.008, 1.975), B, 0)
    P.cyl((.72, y+.10, ZB), (.72, y+.10, 2.02), .034, (12, 8, 4)[P.lv], B); P.cyl((.72, y+.10, 2.02), (.72, y+.10, 2.10), .018, 8, 'acero')
    if d2:
        P.box((.64, y-.01, 1.60), (.80, y+.13, 1.66), B, bv); P.viga((.72, y+.10, 2.085), (.50, y+.10, 2.085), .040, .016, (0, 0, 1), 'hierro', bv); P.cyl((.52, y+.10, 2.08), (.52, y+.10, 2.21), .016, 8, 'hierro'); P.cyl((.72, y+.10, .60), (.72, y+.10, ZB), .022, 8, B); P.viga((.72, y+.10, .62), (.45, -3.3, .66), .05, .02, (0, 0, 1), B, bv)          # manivela y transmision
        for s in (1, -1):
            for q in (-YT+.075, Y1-.075): P.box((s*(XE-.05)-.012, q-.025, .45), (s*(XE-.05)+.012, q+.025, ZB-.02), B, 0)
            P.tube([(s*1.30, y, 2.0), (s*1.36, y, 2.14), (s*1.33, y, 2.30)], .012, 6, B, bend=.05); pl.estribo(P, XE-.02, YT-.16, .93, s)
            x = s*(XE-.13); P.tube([(x, Y2+.01, 2.62), (x, Y2+.10, 2.62), (x, Y2+.10, 1.42), (x, Y2+.01, 1.42)], .013, 6, B, bend=.04)          # asidero del otro testero
    for s in (1, -1):                                                            # estribo corrido bajo la puerta
        for q in (-.88, 0, .88) if d2 else (): P.viga((s*(XE-.03), q, .53), (s*1.07, q, .70), .05, .012, (0, 1, 0), B, bv)
def pistas(O):
    su = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))
    for s, l in ((1, 'izq'), (-1, 'der')): pl.mover(O[f'Puertas_{l}_1'], f'Puertas_{l}_1_abrir', [(f, (0, s*CORRE*su((f-1)/60), 0)) for f in range(1, 62, 5)])
PARTES = {'Caja': caja, 'Detalles': detalles, **{f'Puertas_{l}_1': (lambda P, s=s: P.lv < 2 and puerta(P, s)) for s, l in ((1, 'izq'), (-1, 'der'))}}
if __name__ == '__main__': pl.generar('Renfe_J300000', 'J300000', SAL, tex, EMPATE, PARTES, PISO, ab.de.R2, pistas)
