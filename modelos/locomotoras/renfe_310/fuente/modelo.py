"""Renfe 310-039: geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina (extremo 1) hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente'))
import comun as co; from mathutils import Vector as V, Matrix; from mathutils.geometry import tessellate_polygon
tex = co.cargar('texturas_310', AQUI+'/texturas.py'); P3, geo = co.P3, co.geo; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); R_, B, G = '@rojo', '@sucio', '@int'

# ---- medidas del manual de Renfe
PIVOTES, EMPATE, RR, TESTEROS, ALTO, ANCHO = 6.95, 2.438, .5335, 12.55, 4.305, 3.085
# ---- medidas tomadas del plano del manual y de fotos (ver README)
TOPES = 13.77; YB, YT, T2 = PIVOTES/2, TESTEROS/2, TOPES/2
ZP, ZB = 1.435, 1.22                            # pasarela y canto bajo del bastidor
WB, WC, WH = 1.50, ANCHO/2, .84                 # semianchos: bastidor, cabina y capo
YC0, YC1, YR = -5.42, -3.13, -5.79              # cabina: frente, fondo y repisa
ZR, ZQ, ZA = 2.20, 3.00, 3.72                   # repisa, quiebro del costado y alero
TECHO = [(1.405, ZA-.015), (1.145, 4.075), (.655, ALTO)]        # semiperfil del techo
HF, HZ = 5.80, 3.075                            # fin del capo y arranque de la capota
zcap = lambda y: float(np.interp(y, (YC1, -2.52, 3.5, HF), (3.40, 3.61, 3.61, 3.515)))

def caras(P, vs, fs, col, out):
    """caras sueltas orientadas hacia 'out'"""
    vs = [V(v) for v in vs]; o = V(out); L = []
    for f in fs: n = sum(((vs[f[i]]-vs[f[0]]).cross(vs[f[i+1]]-vs[f[0]]) for i in range(1, len(f)-1)), V()); L.append(tuple(f) if n.dot(o) > 0 else tuple(f[::-1]))
    P.ab.add(P.npr); P.add(vs, L, col)
def plano(P, pts, col, out): caras(P, pts, [tuple(range(len(pts)))], col, out)
def muro(P, S, f, cont, hol, col, out, esp=.045, dentro='interior'):
    """pared con ventanas: cara de fuera, cara de dentro, jambas, junta de goma y cristal. f(u, v, off) da el punto"""
    ho = [[tuple(p) for p in h] for h in hol]; pl = [q for l in [cont]+ho for q in l]; tr = tessellate_polygon([[V((*q, 0)) for q in l] for l in [cont]+ho]); o = V(out)
    caras(P, [f(*q, 0) for q in pl], tr, col, o)
    if P.lv < 2: caras(P, [f(*q, -esp) for q in pl], tr, dentro, -o)
    for h in ho:
        n = len(h); c = sum((f(*q, 0) for q in h), V())/n; e = geo.offpoly(h, .026); a = [f(*q, .010) for q in h]; b = [f(*q, .010) for q in e]; z = [f(*q, 0) for q in e]; g = [f(*q, -esp) for q in h]
        for i in range(n):
            j = (i+1) % n
            if P.lv < 2: plano(P, [a[i], a[j], b[j], b[i]], 'goma', o); plano(P, [b[i], b[j], z[j], z[i]], 'goma', b[i]-c)
            plano(P, [a[i], a[j], g[j], g[i]] if P.lv < 2 else [f(*h[i], 0), f(*h[j], 0), g[j], g[i]], 'goma', c-a[i])
        plano(S, [f(*q, -.018) for q in h], 'optica', o)
def redondo(P, p, r): return geo.roundpoly(p, r if P.lv < 2 else 0, (4, 2, 1)[P.lv])
rect = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]

# ================= CABINA =================
VL = [(-3.48, -3.85), (-3.91, -4.785), (-4.86, -5.22)]            # ventanas del costado
def cabina(P, S):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; W = WC; xt = 1.392
    for s in (1, -1):
        X = (s, 0, 0)
        plano(P, [(s*W, YC1, ZP), (s*W, YC0, ZP), (s*W, YC0, ZQ), (s*W, YC1, ZQ)], '@lado', X); plano(P, [(s*W, YC0, ZP), (s*W, YR, ZP), (s*W, YR, ZR), (s*W, YC0, ZR)], '@lado', X)
        plano(P, [(s*(W-.045), YC1, 2.08), (s*(W-.045), YC0, 2.08), (s*(W-.045), YC0, ZQ), (s*(W-.045), YC1, ZQ)], 'interior', (-s, 0, 0)) if d2 else None
        no = V((s*(ZA-ZQ), 0, W-xt)).normalized(); f = lambda y, z, o, s=s, no=no: V((s*(W-(W-xt)*(z-ZQ)/(ZA-ZQ)), y, z))+no*o
        muro(P, S, f, rect(YC0, YC1, ZQ, ZA), [redondo(P, rect(b, a, 3.13+(0, .006, -.003)[i], 3.63-(0, .006, -.003)[i]), .07 if i != 1 else .012) for i, (a, b) in enumerate(VL)], '@lado', no)
        if d2:                                                      # corredera: montante, carril y marco
            for y in (-4.345, -4.36): P.viga(f(y, 3.14, -.006), f(y, 3.62, -.006), .028, .02, X, 'acero', 0)
            P.viga(f(-3.89, 3.655, .012), f(-4.80, 3.655, .012), .02, .03, no, R_, 0); P.box((s*W-.004, -4.91, 2.158), (s*W+.018*s, -3.17, 2.178), R_, 0)
            for y in (-3.30, -4.02, -4.74): P.box((s*W, y-.028, 1.99), (s*(W+.010), y+.028, 2.10), 'negro', .004); P.box((s*W, y-.014, 2.0), (s*(W+.022), y+.014, 2.045), 'acero', .003) if d1 else None
            for y in (-3.40, -4.04, -4.68): P.cyl((s*(W+.004), y-.07, 1.452), (s*(W+.004), y+.07, 1.452), .013, 6, R_)
            # retrovisor
            p = f(-3.84, 3.42, .16)
            q = redondo(P, rect(-.075, .075, -.155, .155), .06); P.loft([[p+V((a, y, b)) for a, b in q] for y in (-.022, .022)], 'negro'); P.tube([f(-3.80, 3.66, 0), f(-3.80, 3.66, .15), p+V((0, 0, -.22)), f(-3.80, 3.18, .14), f(-3.80, 3.10, 0)], .009, 5, 'negro', bend=.03, seg=2)
            P.box((s*(W-.01), -5.36, 2.93), (s*(W+.02), -5.31, 2.985), 'farol', .004)
        # techo: vierteaguas y dos faldones por lado
    ye = lambda i, e: ((YC0-.015, YC0-.13, YC0-.17), (YC1+.015, YC1+.12, YC1+.16))[e][i]
    pr = TECHO+[(-x, z) for x, z in TECHO[::-1]]; ix = (0, 1, 2, 2, 1, 0); cl = (R_, '@techo', '@techo', '@techo', R_); k = .035
    for i in range(5):
        (xa, za), (xb, zb) = pr[i], pr[i+1]; n = V((zb-za, 0, -(xb-xa))); n = n if n.z > 0 else -n; n.normalize(); a0, a1, b0, b1 = V((xa, ye(ix[i], 0), za)), V((xa, ye(ix[i], 1), za)), V((xb, ye(ix[i+1], 0), zb)), V((xb, ye(ix[i+1], 1), zb))
        m = 6 if d1 else 1
        for j in range(m): u, v = j/m, (j+1)/m; plano(P, [a0.lerp(a1, u), b0.lerp(b1, u), b0.lerp(b1, v), a0.lerp(a1, v)], cl[i], n)
        q = [p-n*k for p in (a0, a1, b1, b0)]; plano(P, q, 'interior', -n)
        for p0, p1, e in ((a0, b0, -1), (a1, b1, 1)): plano(P, [p0, p1, p1-n*k, p0-n*k], R_, (0, e, 0))
    for s in (1, -1): x, z = TECHO[0]; P.box((s*(x-.05), YC0-.005, z-.045), (s*(x+.012), YC1+.005, z+.004), R_, 0)
    # ---- frente y fondo
    ar = [(W, ZQ), (xt, ZA), (1.13, 4.05), (.65, ALTO-.03)]; ar = ar+[(-x, z) for x, z in ar[::-1]]
    vf = lambda s: redondo(P, [(s*a, b) for a, b in ((.65, 3.24), (1.405, 3.21), (1.405, 3.57), (1.01, 3.99), (.65, 3.99))], .055)
    fr = lambda x, z, o: V((x, YC0-o, z)); muro(P, S, fr, [(W, ZR-.05), *ar, (-W, ZR-.05)], [vf(1), vf(-1), redondo(P, rect(-.21, .21, 3.26, 3.92), .08)], '@frente', (0, -1, 0))
    vb = lambda s: redondo(P, [(s*a, b) for a, b in ((.95, 3.08), (1.40, 3.08), (1.40, 3.52), (1.10, 3.93), (.95, 3.93))], .05)
    fb = lambda x, z, o: V((x, YC1+o, z)); muro(P, S, fb, [(W, ZP), *ar, (-W, ZP)], [vb(1), vb(-1)]+[redondo(P, rect(*sorted((s*.10, s*.72)), 3.66, 4.03), .05) for s in (1, -1)], R_, (0, 1, 0))
    for e, y0, y1 in ((-1, YC0-.150, YC0), (1, YC1+.14, YC1)):            # visera de delante y de detras
        q = [(1.17, 4.045), (.655, ALTO-.012), (-.655, ALTO-.012), (-1.17, 4.045)]; plano(P, [(x, y0, z) for x, z in q], '@frente' if e < 0 else R_, (0, e, 0)); plano(P, [(1.17, y0, 4.045), (-1.17, y0, 4.045), (-1.12, y1, 4.045), (1.12, y1, 4.045)], R_, (0, 0, -1))
    # ---- repisa delantera, con la caja que baja hasta la pasarela
    plano(P, [(-W, YR, ZP), (W, YR, ZP), (W, YR, ZR-.05), (-W, YR, ZR-.05)], '@frente', (0, -1, 0)); plano(P, [(-W, YR, ZR-.05), (W, YR, ZR-.05), (W, YC0, ZR), (-W, YC0, ZR)], R_, (0, 0, 1)); P.box((-.93, YR-.012, 2.10), (.93, YC0-.02, 2.185), R_, .004)
    if d2:
        P.box((-.34, YR-.11, 1.62), (.34, YR, 1.66), R_, .004); P.box((-.30, YR-.03, 1.66), (.30, YR, 1.86), R_, .004)           # peldano
        for s in (1, -1):
            for y in (YC0-.12,): P.lathe((s*1.22, y, ZR-.02), (0, 0, 1), [(.10, 0), (.10, .05), (.115, .055), (.115, .075), (0, .08)], 16, R_)           # bocas de los areneros
            P.cyl((s*.87, YC0, 2.40), (s*.87, YC0-.13, 2.40), .115, 18, R_); P.lathe((s*.87, YC0-.13, 2.40), (0, -1, 0), [(.105, 0), (.105, .02), (.075, .025), (.065, .005)], 18, 'cromo', False); P.lathe((s*.87, YC0-.133, 2.40), (0, -1, 0), [(.066, 0), (.04, .015), (0, .02)], 14, 'farol')
            P.tube([(s*.40, YC0, 3.07), (s*.40, YC0-.08, 3.07), (s*.42, YC0-.30, 2.52), (s*.42, YC0-.42, 2.40), (s*.42, YC0-.42, 1.80), (s*.42, YR, 1.80)], .016, 7, 'baranda', bend=.05, seg=3)                                # asideros de la puerta
            P.tube([(s*1.0, YR, 1.85), (s*1.0, YR-.06, 1.85), (s*1.0, YR-.06, 2.45), (s*1.02, YR-.10, 2.55), (s*1.30, YR-.12, 2.0), (s*1.52, YR-.10, 1.75), (s*1.52, YR-.10, 1.45), (s*1.52, YR+.05, 1.42)], .015, 7, 'baranda', bend=.05, seg=2)
            P.box((s*.53-.05, YC0-.015, 2.575), (s*.53+.05, YC0, 2.625), 'baranda', .003); P.box((s*1.43-.02, YC0-.03, 3.06), (s*1.43+.02, YC0, 3.10), 'farol', .004)
            a = V((s*.92, YC0-.05, 3.14)); P.cyl((s*.92, YC0, 3.14), a, .02, 7, 'negro'); P.tube([a, V((s*.70, YC0-.045, 3.72))], .007, 5, 'negro'); P.viga((s*.76, YC0-.03, 3.42), (s*.68, YC0-.03, 3.93), .018, .012, (0, 1, 0), 'goma', 0)          # limpiaparabrisas
        P.box((-.30, YC0-.05, 3.07), (-.22, YC0-.01, 3.12), 'acero', .008); P.cyl((-.27, YC0, 3.09), (-.27, YC0-.05, 3.09), .025, 10, 'acero')
        for x in (-.38, .38): P.box((x-.006, YC0-.012, 2.16), (x+.006, YC0+.001, 3.98), R_, 0)
        P.box((-.40, YC0-.02, 3.975), (.40, YC0, 3.995), R_, .003)
        for x in (.38,):
            for z in (2.4, 3.0, 3.7): P.cyl((x, YC0-.014, z-.05), (x, YC0-.014, z+.05), .013, 6, R_)
    focos(P, S, (0, YC0-.150, 4.175), -1)
    # bocinas sobre la visera
    if d2:
        for x, L, r in ((.46, .20, .055), (.66, .15, .045)): P.lathe((-x, YC0-.10, 4.16), (0, -1, 0), [(.022, 0), (.022, .05), (.028, L*.7), (r, L), (r*.8, L), (.02, L*.75)], 14, R_ if x < .5 else 'cromo'); P.lathe((-x, YC1+.10, 4.16), (0, 1, 0), [(.022, 0), (.022, .05), (.028, L*.7), (r, L), (r*.8, L), (.02, L*.75)], 14, R_)
        P.tube([(-.30, YC0-.16, 4.10), (-.30, YC0-.20, 4.02), (-.62, YC0-.20, 3.99), (-.62, YC0-.16, 4.10)], .011, 5, R_, bend=.03)
    # ---- arcones junto a la puerta de atras: rojo a la derecha, gris a la izquierda
    P.prism([(YC1, ZP), (YC1, ZR+.01), (-2.80, ZR+.01), (-2.60, 1.90), (-2.60, ZP)], 'x', -W+.002, -WH, '@lado')
    P.box((.98, YC1, ZP), (1.46, -2.95, 2.42), G, .006)
    if d2:
        for z in (1.66, 2.12): P.box((1.05, -2.955, z-.012), (1.09, -2.90, z+.012), 'acero', .003); P.box((1.05, -2.915, z-.02), (1.17, -2.90, z+.02), 'acero', .003)
        for x, a in ((.90, .10), (.95, .02)): P.cyl((x, -2.78, 1.75), (x-.02, -2.94+a, 2.85), .012, 6, 'acero')                     # pertigas
    # ---- interior
    if d2:
        P.box((-W+.05, YC0+.045, 2.02), (W-.05, YC1-.045, 2.08), 'suelo', 0)
        P.box((-1.30, -4.95, 2.08), (-.62, -4.42, 2.98), 'mesa', .02); P.prism([(-4.95, 2.98), (-4.42, 2.98), (-4.62, 3.16), (-4.95, 3.16)], 'x', -1.30, -.62, 'mesa'); plano(P, [(-1.26, -4.44, 2.995), (-.66, -4.44, 2.995), (-.66, -4.605, 3.147), (-1.26, -4.605, 3.147)], 'negro', (0, .7, .7))
        P.box((-.62, -4.90, 2.08), (-.34, -4.50, 2.90), 'mesa', .02); P.tube([(-.48, -4.50, 2.72), (-.48, -4.40, 2.72), (-.40, -4.36, 2.74)], .015, 6, 'negro')
        P.box((.55, YC1-.40, 2.08), (1.40, YC1-.05, 3.02), 'mesa', .02); P.box((-.55, YC1-.30, 2.08), (.45, YC1-.05, 3.35), 'mesa', .02)          # armarios electricos
        for x, y in ((-1.0, -3.95), (1.0, -4.55)): P.cyl((x, y, 2.08), (x, y, 2.52), .05, 10, 'hierro'); P.box((x-.23, y-.22, 2.52), (x+.23, y+.22, 2.62), 'asiento', .03); P.box((x-.22, y+.17, 2.62), (x+.22, y+.26, 3.10), 'asiento', .03)
        if d1:
            for i in range(5): P.cyl((-1.16+.10*i, -4.50, 3.047), (-1.16+.10*i, -4.485, 3.06), .028, 12, 'blanco' if i % 2 else 'cromo')
            for i, m in enumerate(('farol', 'amarillo', 'azul')): P.cyl((-.76+.05*i, -4.55, 3.09), (-.76+.05*i, -4.535, 3.105), .014, 8, m)

def focos(P, S, c, e):
    """caja de dos faros mirando hacia e*Y"""
    x, y, z = c; P.box((x-.215, min(y, y+e*.045), z-.105), (x+.215, max(y, y+e*.045), z+.105), 'negro' if P.lv else 'hierro', .02)
    for k in (-.1, .1): P.lathe((x+k, y+e*.045, z), (0, e, 0), [(.088, 0), (.088, .022), (.076, .026)], 18, 'cromo', False); P.lathe((x+k, y+e*.05, z), (0, e, 0), [(.077, .012), (.05, .022), (0, .028)], 16, 'optica', False)

# ================= CAPO =================
def capo(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; W = WH; wc = W+.016; r = .13; na = (5, 2, 1)[lv]
    per = lambda y, dz=0: [(wc, HZ)]+[(wc-r+r*cos(a), zcap(y)-r-dz+r*sin(a)) for a in np.linspace(0, pi/2, na+1)]+[(0, zcap(y)+.012-dz)]
    for s in (1, -1):
        X = (s, 0, 0); plano(P, [(s*W, YC1, ZP), (s*W, HF, ZP), (s*W, HF, HZ), (s*W, YC1, HZ)], '@lado', X); P.box((s*W, -2.50, ZP), (s*(W+.055), 4.35, ZP+.055), G, 0); plano(P, [(s*W, YC1, HZ), (s*W, HF, HZ), (s*wc, HF, HZ), (s*wc, YC1, HZ)], G, (0, 0, -1))
        for ys, dz in (((YC1, -2.52, .5, 3.52), 0), ((3.52, 5.23), .07), ((5.23, HF), 0)):
            for y0, y1 in zip(ys, ys[1:]):
                a, b = per(y0, dz), per(y1, dz)
                for i in range(len(a)-1):
                    q = [(s*a[i][0], y0, a[i][1]), (s*a[i+1][0], y0, a[i+1][1]), (s*b[i+1][0], y1, b[i+1][1]), (s*b[i][0], y1, b[i][1])]; n = V((s*(a[i+1][1]-a[i][1]), 0, a[i][0]-a[i+1][0])); lado = i < 1 or (lv and i < len(a)-2) or i < 3
                    plano(P, q, (B if i == len(a)-2 else 'negro') if dz else '@lado' if lado else '@techo', n)
        for y, e in ((3.52, 1), (5.23, -1)): a, b = per(y), per(y, .07); [plano(P, [(s*p[0], y, p[1]) for p in (a[i], a[i+1], b[i+1], b[i])], G, (0, e, 0)) for i in range(1, len(a)-1)]
        # testero: esquinas que se abren por abajo
        P.prism([(5.60, 2.45), (HF+.004, 2.45), (6.0, 1.80), (6.0, ZP), (5.44, ZP), (5.62, 1.66)], 'x', s*(W-.02), s*(W+.035), G); P.prism([(HF, 2.45), (6.0, 1.80), (6.0, ZP), (HF, ZP)], 'x', s*(W-.16), s*(W-.02), G)
        if d2: P.cyl((s*(W+.03), 5.74, 1.80), (s*(W+.042), 5.74, 1.80), .075, 16, G)
        # persianas
        for a, b in tex.PERS:
            for z0, z1 in tex.ZPER:
                n = 12 if d1 else 6 if d2 else 0; P.box((s*(W-.002), a-.012, z0-.012), (s*(W+.010), a, z1+.012), G, 0) if d1 else None; P.box((s*(W-.002), b, z0-.012), (s*(W+.010), b+.012, z1+.012), G, 0) if d1 else None
                for i in range(n): z = z0+(z1-z0)*(i+.35)/n; h = (z1-z0)/n*.62; plano(P, [(s*(W+.002), a, z+h), (s*(W+.002), b, z+h), (s*(W+.022), b, z), (s*(W+.022), a, z)], 'escape', (s, 0, .6)); plano(P, [(s*(W+.022), a, z), (s*(W+.022), b, z), (s*(W+.002), b, z-.002), (s*(W+.002), a, z-.002)], 'negro', (0, 0, -1)) if d1 else None
        # manillas y bisagras de las puertas
        if d2:
            for y in tex.MANILLAS:
                for z in (2.89, 1.625): P.box((s*(W-.002), y-.028, z-.05), (s*(W+.008), y+.028, z+.05), 'negro', .004); P.box((s*W, y-.013, z-.012), (s*(W+.022), y+.013, z+.032), 'acero', .003) if d1 else None
        if d1:
            for y in (4.30, 3.75, 2.75, 2.69, 1.95, 1.43, .49, .07, -.47, -1.02, -1.99):
                for z in (2.76, 2.25, 1.80): P.cyl((s*(W+.008), y, z-.05), (s*(W+.008), y, z+.05), .011, 6, G)
            for y in (4.72, 5.38):
                for z in (2.705, 2.50): P.cyl((s*(W+.006), y-.06, z), (s*(W+.006), y+.06, z), .012, 6, G)
        if d2:                                                           # malla del radiador: marco y varillas
            a, b, z0, z1 = tex.RAD; x = W+.018
            for p, q in (((a, z0), (b, z0)), ((b, z0), (b, z1)), ((b, z1), (a, z1)), ((a, z1), (a, z0))): P.viga((s*(W+.008), *p), (s*(W+.008), *q), .03, .024, X, G, 0)
            for i in range(1, 12 if d1 else 5): y = a+(b-a)*i/(12 if d1 else 5); P.box((s*(x-.004), y-.004, z0), (s*(x+.004), y+.004, z1), 'reja', 0)
            for i in range(1, 8 if d1 else 4): z = z0+(z1-z0)*i/(8 if d1 else 4); P.box((s*(x-.002), a, z-.004), (s*(x+.007), b, z+.004), 'reja', 0)
            for z in (2.99, 2.50): P.box((s*W, 4.35, z-.012), (s*(W+.025), 5.68, z+.010), G, .003)
            y = 5.66; P.tube([(s*wc, y, 3.44), (s*(wc+.05), y, 3.42), (s*(wc+.05), y-.03, 3.36), (s*(wc+.01), y-.06, 3.24)], .013, 6, G, bend=.02); P.tube([(s*wc, -2.36+.05*cos(t), 3.30+.05*sin(t)) for t in np.linspace(0, 2*pi, 10)], .010, 5, 'acero')
            P.tube([(s*(W+.03), y_, z_) for y_, z_ in ((.06, 1.48), (.06, 1.56), (.12, 1.60), (.18, 1.56), (.18, 1.48))], .018, 7, 'hierro', bend=.03)
        for k in range(12 if d1 else 6 if d2 else 0):                                # malla del techo, doblada sobre el canto
            y = 3.56+1.63*k/(11 if d1 else 5); P.tube([(s*(p[0]+.012), y, p[1]+.012) for p in [(wc, 3.14)]+per(y)[1:]], .006, 4, 'reja')
        for p in ((0, 3.18), (0, 3.28), (0, 3.38)) if d1 else (): P.cyl((s*(wc+.018), 3.50, p[1]), (s*(wc+.018), 5.25, p[1]-.02), .006, 4, 'reja')
        for x in (.70, .56, .42, .28, .14) if d1 else (.6, .2) if d2 else (): P.cyl((s*x, 3.50, zcap(3.5)+.022), (s*x, 5.25, zcap(5.25)+.022), .006, 4, 'reja')
    a = per(HF); q = [(W, ZP)]+[(W, HZ)]+a[:-1]; plano(P, [(x, HF, z) for x, z in q]+[(-x, HF, z) for x, z in q[::-1]], '@cola', (0, 1, 0))
    if d1:                                                                             # bajo la malla, la persiana del radiador
        for i in range(9): y = 3.66+.17*i; P.box((-.62, y-.055, zcap(y)-.055), (.62, y+.055, zcap(y)-.040), 'hierro', 0)
    if d2:
        for y in tex.CAPOTA[:-1]: z = zcap(y)+.004; P.box((-.72, y-.012, z-.02), (.72, y+.012, z+.010), '@techo', 0)
    # caja del colector y escape con su matachispas
    P.loft([[(x*k, y, z) for x, z in ((-.36, 3.60), (.36, 3.60), (.36, 3.70), (.28, 3.765), (-.28, 3.765), (-.36, 3.70))] for y, k in ((.09, .92), (.16, 1), (1.72, 1), (1.79, .92))], G)
    P.lathe((0, 1.57, 3.76), (0, 0, 1), [(.17, 0), (.17, .02), (.11, .03), (.11, .10), (.15, .11), (.15, .14), (.12, .145), (.12, .165), (.325, .17), (.335, .18), (.335, .50), (.325, .51), (.005, .512)] if d2 else [(.12, 0), (.12, .165), (.335, .17), (.335, .51), (0, .512)], 26, 'escape')
    if d2:
        for y in (.22, 1.70):
            for x in (-.30, .30): P.tube([(x, y+.03*cos(t), 3.775+.03*sin(t)) for t in np.linspace(0, 2*pi, 8)], .007, 4, 'hierro')
        P.cyl((.30, -2.25, 3.61), (.30, -2.25, 3.72), .035, 10, G)
        # equipo del testero
        P.box((-.21, HF, 2.80), (.21, HF+.012, 3.02), 'negro', 0); P.box((-.23, HF, 3.02), (.23, HF+.05, 3.045), G, .004); P.box((-.20, HF, 2.78), (.20, HF+.075, 2.80), G, .003)
        P.box((-.34, HF, 1.52), (.34, HF+.10, 2.12), G, .012)
        for i in range(9 if d1 else 5): x = -.28+.56*i/(8 if d1 else 4); P.box((x-.012, HF+.098, 1.56), (x+.012, HF+.118, 2.08), 'hierro', 0)
        for s in (1, -1): P.box((s*.58-.10, HF, 1.80), (s*.58+.10, HF+.10, 2.0), G, .012); P.lathe((s*.58, HF+.10, 1.90), (0, 1, 0), [(.095, 0), (.095, .02), (.07, .025), (.06, .008)], 16, 'cromo', False); P.lathe((s*.58, HF+.104, 1.90), (0, 1, 0), [(.062, 0), (.035, .014), (0, .018)], 12, 'farol')
    focos(P, None, (0, HF, 3.36), 1)

# ================= BASTIDOR, PASARELAS Y BAJOS =================
YE = (5.79, 5.62)                                                     # donde empieza la escalera en cada extremo
def bastidor(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; T = '@techo'
    for s in (1, -1):
        X = (s, 0, 0); a, b = -YE[0], YE[1]; P.chapa((s*WB, a, ZB), (s*WB, b, ZB), (s*WB, b, ZP), (s*WB, a, ZP), 1, 1, '@lado', X); P.chapa((s*(WH-.02), YC1, ZP), (s*WB, YC1, ZP), (s*WB, b, ZP), (s*(WH-.02), b, ZP), 3, 14, T, (0, 0, 1))
        P.chapa((s*1.30, a, ZB), (s*WB, a, ZB), (s*WB, b, ZB), (s*1.30, b, ZB), 1, 4, B, (0, 0, -1)); P.chapa((s*(WB-.012), a, ZB), (s*(WB-.012), b, ZB), (s*(WB-.012), b, ZP-.01), (s*(WB-.012), a, ZP-.01), 1, 1, B, (-s, 0, 0))
        P.box((s*.30, -YT+.03, 1.0), (s*.40, YT-.03, ZP-.01), B, 0)                                                                 # largueros centrales
        if d2:
            for x in (1.02, 1.19, 1.36): P.box((s*x-.006, -2.60 if s < 0 else -2.95, ZP), (s*x+.006, b, ZP+.004), 'polvo', 0)                       # tablones de la pasarela
            for y in (-YB, YB): P.box((s*(WB-.05), y-.07, 1.11), (s*(WB+.015), y+.07, ZB+.01), B, .008)                                 # apoyos de los gatos
            P.box((s*(WB-.03), -2.83, 1.08), (s*(WB+.012), -2.63, ZB+.05), 'hierro', .01); P.cyl((s*(WB+.01), -2.73, 1.15), (s*(WB+.02), -2.73, 1.15), .03, 10, 'negro')
    P.chapa((-WB+.02, -YE[0], ZP-.02), (WB-.02, -YE[0], ZP-.02), (WB-.02, YE[1], ZP-.02), (-WB+.02, YE[1], ZP-.02), 2, 4, B, (0, 0, -1))
    for y in (-4.7, -2.0, 1.9, 4.7) if d2 else (): P.box((-WB+.02, y-.05, 1.10), (WB-.02, y+.05, ZP-.02), B, 0)
    for y in (-YB, YB): P.box((-1.25, y-.30, 1.08), (1.25, y+.30, ZP-.02), B, .01); P.cyl((0, y, .80), (0, y, 1.10), .26, 16, B)
    # deposito de gasoil, con el costado abombado
    pf = [(-.95, 1.15), (.95, 1.15), (1.20, 1.10), (1.30, .95), (1.33, .75), (1.28, .55), (1.12, .38), (.85, .30), (-.85, .30), (-1.12, .38), (-1.28, .55), (-1.33, .75), (-1.30, .95), (-1.20, 1.10)]; P.prism(pf, 'y', -.10, 1.33, B, .02 if d1 else 0)
    for s in (1, -1):
        P.box((s*.75, .0, 1.12), (s*.95, 1.25, ZP-.02), B, 0)
        # deposito principal de aire, atravesado y de fondos bombeados
        P.lathe((s*.2, -.72, .67), (s, 0, 0), [(.345, 0), (.345, .82), (.325, .92), (.26, 1.0), (.14, 1.05), (.005, 1.065)] if d2 else [(.345, 0), (.345, .85), (0, 1.06)], 24, B)
        for y in (-1.17, -1.40) if d2 else (): P.cyl((s*1.12, y, .42), (s*1.12, y, 1.02), .095, 14, B, bev=.02 if d1 else 0); P.cyl((s*1.12, y, 1.0), (s*1.12, y, 1.22), .03, 6, B)
        if d2:
            P.viga((s*1.10, -.72, 1.0), (s*1.10, -.72, 1.24), .22, .03, (s, 0, 0), B); P.box((s*1.32, .28, .93), (s*1.345, .42, .99), 'blanco', .003); P.cyl((s*1.30, 1.05, .98), (s*1.42, 1.05, 1.08), .045, 10, B); P.cyl((s*1.40, 1.05, 1.065), (s*1.44, 1.05, 1.10), .055, 10, 'hierro')
            for y, z in ((.38, .68), (.38, .42)): P.cyl((s*1.25, y, z), (s*1.35, y, z), .03, 8, 'hierro')
            P.tube([(s*1.30, -1.62, 1.22), (s*1.30, -1.62, .60), (s*1.28, -1.80, .36), (s*1.20, -1.95, .30)], .026, 7, 'goma', bend=.15); P.tube([(s*1.30, 1.50, 1.22), (s*1.30, 1.52, .62), (s*1.26, 1.66, .38), (s*1.18, 1.80, .30)], .026, 7, 'goma', bend=.15)
            P.tube([(s*1.34, -.30, 1.22), (s*1.34, -.30, .60), (s*1.34, -.36, .56), (s*1.34, -.98, .56)], .018, 6, 'hierro', bend=.05); P.tube([(s*1.20, -1.05, 1.06), (s*1.36, -1.05, 1.06), (s*1.36, -.42, 1.06), (s*1.36, -.42, 1.22)], .02, 6, 'hierro', bend=.05)
            P.cyl((s*1.05, -1.62, 1.09), (s*1.05, -1.05, 1.09), .06, 10, B)
    # barandilla de las pasarelas, por fuera del bastidor
    x = WB+.024; zb = 2.40; ST = [5.33, 4.25, 3.17, 2.08, .96, -.19, -1.27, -2.42]
    for s in (1, -1):
        fin = [(s*x, -2.42, zb), (s*x, -2.88, zb), (s*x, -2.98, zb+.02), (s*(x-.02), YC1+.0, zb+.02)] if s > 0 else [(s*x, -2.42, zb), (s*x, -2.88, 3.12), (s*(x-.03), -3.02, 3.20), (s*(x-.06), -3.22, 3.20)]
        P.tube([(s*x, 5.70, 1.28), (s*x, 5.70, zb-.18), (s*x, 5.58, zb), (s*x, 3.0, zb), (s*x, 0, zb)]+fin, .021, 8, 'baranda', bend=.06, seg=2)
        for y in ST:
            P.viga((s*x, y, ZB+.16), (s*x, y, zb-.03), .036, .022, X := (s, 0, 0), 'baranda', .004)
            if d2: P.box((s*WB, y-.032, ZB+.01), (s*(WB+.042), y+.032, ZP+.05), B, .006); P.prism([(y-.020, zb-.10), (y+.020, zb-.10), (y+.036, zb-.01), (y-.036, zb-.01)], 'x', s*(x-.012), s*(x+.012), 'baranda')
        P.cyl((s*x, 2.08, 1.53), (s*x, -1.27, 1.53), .017, 7, 'baranda') if d2 else None

def extremo(P, cab):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; Y = -YT; ye = -YE[0 if cab else 1]; xe = .98; T = '@techo'; dy = V((0, -1, 0))
    P.box((-xe, Y+.01, ZB), (xe, ye if cab else -HF+.0, ZP), T, 0); P.box((-xe, Y+.02, .95), (xe, ye, ZB), B, 0)
    # placa testera y quitapiedras
    q = [(1.37, 1.64), (1.37, .50), (1.02, .16), (-1.02, .16), (-1.37, .50), (-1.37, 1.64)]; P.prism(q, 'y', Y-.018, Y+.012, B)
    q = [(-.98, .74), (.98, .74), (1.02, .14), (-1.02, .14)]; a, b = [(x, Y-.02 if z > .5 else Y-.21, z) for x, z in q], [(x, Y-.02, z) for x, z in q]; P.loft([a, b], B)
    for s in (1, -1):
        X = (s, 0, 0)
        # escalera
        P.box((s*xe, ye-.02, .42), (s*WB, ye+.10, ZP), B, .004); P.box((s*(xe-.03), Y+.012, .42), (s*xe, ye, ZB), B, 0)
        for z, w in ((.44, 0), (.83, .06), (1.21, .12)): P.box((s*(xe+w*.5), Y+.012, z-.018), (s*(WB-w), ye-.02, z), T if z < 1.2 else B, .003); P.box((s*(xe+w*.5), Y+.012, z), (s*(xe+w*.5+.02), ye-.02, z+.30), B, 0) if d2 else None
        if d2: P.box((s*(WB-.012), ye+.12, .93), (s*(WB+.03), ye+.34, 1.17), 'baranda', .008); P.box((s*(WB+.029), ye+.145, .955), (s*(WB+.036), ye+.315, 1.145), 'blanco', 0); P.box((s*1.14, ye-.026, 1.26), (s*1.34, ye-.018, 1.40), 'farol', 0)
        # topes: culatin y plato rectangular
        x = .975*s; z = 1.02; P.box((x-.19, Y-.045, z-.17), (x+.19, Y-.018, z+.17), B, .008); P.cyl((x, Y-.02, z), (x, Y-.33, z), .125, 20, B, bev=.012 if d1 else 0); P.cyl((x, Y-.30, z), (x, -T2+.05, z), .095, 18, 'grasa')
        q = redondo(P, [(x-.36, z-.17), (x+.36, z-.17), (x+.36, z+.17), (x-.36, z+.17)], .06); P.loft([[(x+(a-x)*k, y, z+(b-z)*k) for a, b in q] for y, k in ((-T2+.055, .97), (-T2+.045, 1.), (-T2+.012, 1.), (-T2, .96))], 'hierro')
        if d2:
            for a in (-.15, .15):
                for b in (-.13, .13): P.bolt((x+a, Y-.045, z+b), dy, .02, 'hierro')
            for k, m in ((.30, 'azul'), (.48, 'farol')):                                                    # mangas de freno
                x_ = k*s; P.cyl((x_, Y-.01, .92), (x_, Y-.14, .90), .028, 8, 'hierro'); P.box((x_-.012, Y-.12, .92), (x_+.012, Y-.095, 1.05), m, .003); P.tube([(x_, Y-.12, .90), (x_, Y-.27, .83), (x_+.03*s, Y-.29, .55), (x_+.10*s, Y-.24, .42), (x_+.17*s, Y-.12, .50), (x_+.17*s, Y-.03, .60)], .024, 8, 'goma', bend=.12)
        # barandilla del testero
        for x_ in (.35, .95): P.viga((s*x_, Y-.03, 1.50), (s*x_, Y-.03, 2.47), .034, .022, dy, 'baranda', .004); P.box((s*x_-.03, Y-.045, 1.52), (s*x_+.03, Y-.012, 1.74), 'baranda', .006) if d2 else None
        P.tube([(0, Y-.03, 2.50), (s*.90, Y-.03, 2.50), (s*1.0, Y-.03, 2.47), (s*1.42, Y-.03, 1.86), (s*1.44, Y-.03, 1.74), (s*1.44, Y-.03, .92), (s*1.36, Y-.02, .90)], .020, 8, 'baranda', bend=.05, seg=2)
    # enchufe de mando multiple, foco rojo de cola y manguera
    P.box((-.10, Y-.10, 1.40), (.10, Y-.018, 1.56), B, .015); P.box((-.62, Y-.13, 1.48), (-.40, Y-.018, 1.66), B, .015)
    if d2:
        P.lathe((-.51, Y-.13, 1.57), dy, [(.07, 0), (.07, .02), (.05, .03), (0, .035)], 14, 'farol'); P.tube([(-.36, Y-.02, 1.52), (-.30, Y-.09, 1.52), (.02, Y-.10, 1.40), (.10, Y-.08, 1.30)], .035, 8, 'goma', bend=.08)
        P.cyl((-.10, Y-.105, 1.555), (.10, Y-.105, 1.555), .012, 6, 'hierro')
        for x_ in (.70, -.70): P.tube([(x_-.10, Y-.02, .70), (x_-.10, Y-.07, .70), (x_+.10, Y-.07, .70), (x_+.10, Y-.02, .70)], .011, 5, 'hierro', bend=.02)
    # enganche
    P.box((-.17, Y-.04, .86), (.17, Y-.018, 1.18), B, .008); P.box((-.045, Y-.22, .97), (.045, Y, 1.08), 'hierro', .012); P.tube([(0, Y-.18, 1.04), (0, Y-.32, 1.09), (0, Y-.40, 1.05), (0, Y-.40, .97), (0, Y-.32, .94)], .034, 8, 'hierro', bend=.04)
    if d2:
        for x_ in (-.075, .075): P.box((x_-.012, Y-.26, .74), (x_+.012, Y-.18, 1.03), 'hierro', .005)
        P.cyl((-.10, Y-.22, .75), (.10, Y-.22, .75), .025, 8, 'hierro'); P.cyl((0, Y-.22, .82), (0, Y-.26, .46), .021, 8, 'hierro'); P.cyl((-.10, Y-.24, .60), (.10, Y-.24, .60), .02, 8, 'hierro'); P.tube([(-.06, Y-.245, .54), (-.07, Y-.26, .38), (0, Y-.265, .33), (.07, Y-.26, .38), (.06, Y-.245, .54)], .02, 7, 'hierro', bend=.05, seg=3)

# ================= BOGIE GB DE GENERAL MOTORS (z desde el carril; se baja al montarlo) =================
E2 = EMPATE/2
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; m = [(0, .435), (.62, .435), (.98, .76), (1.02, .30), (1.06, .30), (1.06, .735), (1.38, .735), (1.38, .30), (1.43, .30), (1.52, .70), (1.62, .84), (1.93, .86), (1.95, 1.01), (1.55, 1.06), (.92, 1.05), (.70, .98), (.50, .77), (0, .77)]
    if not d2: m = [(0, .435), (.62, .435), (.98, .76), (1.04, .30), (1.42, .30), (1.55, .80), (1.93, .86), (1.93, 1.03), (.92, 1.05), (.50, .77), (0, .77)]
    for s in (1, -1):
        X = (s, 0, 0); P.prism(m+[(-y, z) for y, z in m[::-1] if y], 'x', s*1.04, s*1.10, B)
        if d2:
            for e in (1, -1):                                                                                       # alas del larguero
                for L in (((0, .435), (.62, .435), (.98, .76)), ((0, .77), (.50, .77), (.70, .98), (.92, 1.05), (1.55, 1.06), (1.95, 1.01)), ((1.43, .30), (1.52, .70), (1.62, .84), (1.93, .86))):
                    for a, b in zip(L, L[1:]): P.viga((s*1.10, e*a[0], a[1]), (s*1.10, e*b[0], b[1]), .15, .022, (0, -(b[1]-a[1])*e, b[0]-a[0]), B, .004 if d1 else 0)
                for y, h in ((.20, .06), (.45, .07)): P.prism(redondo(P, rect(e*y-.045, e*y+.045, .605-h, .605+h), .035), 'x', s*1.098, s*1.103, 'negro')
            P.box((s*1.10, -.10, .575), (s*1.108, .10, .60), 'negro', 0)
        # suspension secundaria: tacos de goma entre cartelas
        P.box((s*.98, -.27, .90), (s*1.26, .27, 1.06), B, .012); P.lathe((s*1.12, 0, .775), (0, 0, 1), [(.19, 0), (.215, .03), (.215, .09), (.19, .125)], 20, 'goma')
        for e in (1, -1):
            P.prism([(e*.29, .77), (e*.33, .77), (e*.52, .90), (e*.40, 1.12), (e*.29, 1.12)], 'x', s*1.02, s*1.20, B); P.box((s*1.05, e*.60-.09, .98), (s*1.19, e*.60+.09, 1.07), B, .01) if d2 else None
            if d1: P.coil((s*1.12, e*.56, 1.005), (s*1.12, e*.74, 1.005), .05, .011, 4, 'muelle', seg=8, n=5)
            y = e*E2; yy = lambda a: y+e*a
            # caja de grasa, guarderas y tapa
            P.box((s*1.0, y-.155, .36), (s*1.19, y+.155, .72), B, .015); P.lathe((s*1.19, y, RR), X, [(.135, 0), (.135, .03), (.115, .045), (.075, .05), (.06, .075), (0, .08)] if d2 else [(.13, 0), (.11, .05), (0, .07)], 20, B)
            if d1:
                for k in range(3): t = k*2*pi/3+.5; P.bolt((s*1.24, y+.092*cos(t), RR+.092*sin(t)), X, .017, 'hierro')
                for a in (-.125, .125):
                    for b in (.40, .67): P.bolt((s*1.19, y+a, b), X, .016, 'hierro')
            for a in (-.225, .225): P.prism([(y+a-.055, .36), (y+a+.055, .36), (y+a*1.06+.045, .70), (y+a*.94-.045, .70)], 'x', s*1.09, s*1.17, B); P.box((s*1.12, y+a-.012, .34), (s*1.215, y+a+.012, .71), B, 0) if d1 else None
            P.box((s*1.05, y-.46, .255), (s*1.13, y+.46, .305), B, .006)                                                      # tirante bajo
            if d2: P.viga((s*1.09, yy(.44), .28), (s*1.09, yy(.66), .30), .05, .06, X, B, .005); P.viga((s*1.09, yy(-.44), .28), (s*1.09, yy(-.62), .30), .05, .06, X, B, .005)
            # cilindro de freno, vastago y palanca
            c = V((s*1.24, y, .955)); P.lathe(c+V((0, e*.20, 0)), (0, -e, 0), [(.0, 0), (.09, .01), (.125, .035), (.125, .30), (.135, .305), (.135, .335), (.08, .37), (.045, .39), (.04, .46), (.0, .465)] if d2 else [(.125, 0), (.125, .32), (0, .42)], 20, B); P.box((s*1.10, y-.10, .86), (s*1.24, y+.14, 1.05), B, .01)
            if d2:
                P.cyl(c+V((0, -e*.24, 0)), c+V((0, -e*.46, 0)), .018, 7, 'acero'); P.viga(c+V((.02*s, -e*.46, 0)), (s*.86, y-e*.50, .955), .09, .03, (0, 0, 1), B); P.cyl(c+V((0, -e*.46, -.06)), c+V((0, -e*.46, .06)), .022, 7, 'hierro')
                P.tube([c+V((0, e*.20, .03)), c+V((0, e*.27, .03)), c+V((0, e*.27, .15)), (s*1.22, e*.80, 1.11), (s*1.22, e*.45, 1.09), (s*1.22, e*.38, .74), (s*1.22, 0, .70)], .012, 5, 'hierro', bend=.05)
                for k in (1, -1):                                                                                             # zapatas
                    a = yy(k*(RR+.035)); P.box((s*.79, min(a, a+e*k*.06), RR-.20), (s*.90, max(a, a+e*k*.06), RR+.14), 'zapata', .006); P.viga((s*.845, a+e*k*.08, .30), (s*.845, a+e*k*.10, .98), .07, .035, X, B, .004)
                P.tube([(s*1.16, yy(.60), 1.0), (s*1.16, yy(.70), .80), (s*.98, yy(.66), .35), (s*.86, yy(.60), .12)], .018, 6, 'hierro', bend=.10)                                                        # tubo del arenero
    # travesano, motores de traccion y pivote
    P.box((-1.05, -.30, .52), (1.05, .30, .90), B, .03 if d1 else 0); P.cyl((0, 0, .88), (0, 0, 1.02), .33, 20, B)
    for e in (1, -1): P.box((-.55, min(e*.38, e*1.10), .24), (.45, max(e*.38, e*1.10), .82), B, .05 if d1 else 0); P.box((-1.04, min(e*1.86, e*1.93), .88), (1.04, max(e*1.86, e*1.93), 1.0), B, .006); P.box((.46, e*E2-.33, .20), (.64, e*E2+.40, .86), B, .05 if d1 else 0)

def eje(P):
    g = RR-.508; p = [(.09, .77), (.09, .955), (.14, .955), (.17, .925), (.37, .885), (.45, .905), (.467, .932), (.507+g, .925), (RR, .87), (RR+.0035, .842), (RR+.0125, .828), (RR+.028, .818), (RR+.028, .806), (RR+.0145, .797), (.465, .797), (.43, .82), (.20, .84), (.15, .77)]
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .92), (RR, .925), (RR+.0035, .842), (RR+.028, .81), (0, .797)], 44, 'rueda', False)
        P.cyl((s*.93, 0, 0), (s*1.02, 0, 0), .085, 12, 'acero')
    P.cyl((-.80, 0, 0), (.80, 0, 0), .095, 14, 'polvo')

# ================= MONTAJE =================
animar = co.cargar('modelo_tt5', os.path.join(co.RAIZ, 'vagones/renfe_tt5/fuente/modelo.py')).animar
def cristal():
    m = bpy.data.materials.new('M_Cristal'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .034, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .50; m.surface_render_method = 'BLENDED'; return m
def montar(lv, mat, cri):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = co.nodo('Renfe_310'); root.empty_display_size = 2; co.tt4.tex = tex
    def ob(P, n, m=mat):
        for i, c in enumerate(P.c):
            if c in ('@frente', '@cola', '@techo'): P.uvq[i] = [tex.uv_plano(c, P.v[j]) for j in P.f[i]]
        return co.tt4.objeto(P, n, {'tt4': m})
    P = P3(lv); S = P3(lv); cabina(P, S); capo(P); caja = ob(P, 'Caja'); cr = ob(S, 'Cristales', cri)
    P = P3(lv); bastidor(P); extremo(P, True); P.M = ROT; extremo(P, False); det = ob(P, 'Detalles')
    for o in (caja, det, cr): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); bogie(P); b1 = ob(P, 'Bogie_1'); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); eje(P); e0 = ob(P, 'Eje_1'); ejes = [e0]
    for i in (2, 3, 4): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-E2, E2, E2, -E2)): e.parent = b; e.location = (0, y, 0)
    for i, e in ((1, -1), (2, 1)): co.nodo(f'Enganche_{i}', root, (0, e*T2, 1.02)).empty_display_size = .2
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, cr); a = caja.data.color_attributes['AO'].data
    for p in caja.data.polygons:                                       # chapas grandes: un solo tono; las de fuera llevan la suciedad pintada
        if p.area > .02: m = max(.86, sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)) if p.area > .12 else sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices); [setattr(a[i], 'color', (m, m, m, 1)) for i in p.loop_indices]
    if lv == 0:
        sc.render.fps = 30; sc.frame_end = 31
        for i, e in enumerate(ejes): animar(e, 'Ruedas_avance', [(t, (1 if i < 2 else -1)*2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
    return co.nivel(objs, f'LOD{lv}', lv)
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, '310'); cri = cristal()
    for lv in (0, 1, 2):
        c = montar(lv, mat, cri); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_310_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_310.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
