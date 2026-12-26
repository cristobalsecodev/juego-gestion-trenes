"""Molde de los coches de viajeros sueltos de otros paises: caja de costados rectos o inclinados, techo con su caida en las puntas, puertas que corren o que giran, testero con burletes, bajos e interior. Tres niveles de detalle.
Lo que cambia de un coche a otro son los datos de Coche; el interior se arma con las piezas de interiores.py. Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril.
La textura es la misma en los dos costados: r = s*y es la distancia al centro hacia la derecha de quien mira. Las ventanas, en cambio, van por costado (s = 1 es +X), asi que pueden ser distintas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); COCHES = os.path.join(AQUI, '..'); sys.path[:0] = [AQUI, os.path.join(AQUI, '../../vagones/renfe_mmc3/fuente')]
import plataforma as pl; from plataforma import V, sin, cos, pi, co, geo
b8 = co.cargar('modelo_8000', COCHES+'/renfe_8000/fuente/modelo.py'); m10 = co.cargar('modelo_10000', COCHES+'/renfe_10000/fuente/modelo.py'); ESQ = 3.1; B = '@sucio'
BOGIES = {'minden': (b8.bogie, b8.EMPATE, b8.RR), 'gran_confort': (m10.bogie, m10.EMPATE, m10.RR)}
v3 = m10.tx.v3; rgb = m10.tx.rgb
def aro(P, S, y, z, w, h, g, r, col, **k):
    """el marco de los 8000, con las esquinas de fuera lo bastante cerradas para tapar las del hueco de la chapa"""
    b8.aro(P, S, y, z, w, h, g, r, col, re=min(r+g, ESQ*g), **k)
C = None                                                                       # el coche que se esta haciendo

class Coche:
    """Medidas en metros. seccion: [(altura, semiancho)] del costado, de abajo arriba; la ultima altura es el alero. caida: (largo, cuanto, forma) de la punta del techo: 'recta' es una rampa y 'curva', un cuarto de elipse.
    bajo: [(desde, hasta, altura)] del borde inferior del costado segun la distancia al centro. puerta: dict(r=(dentro, fuera), z=(bajo, alto), v=(ancho, z0, z1) de su ventana, tipo='corre' o 'gira').
    ventanas(s): [(y, ancho, z0, z1, clase)] del costado s: c clara, w opaca, h con hoja que se abate. bandas: [(altura desde la que manda, color)]. rotulos(coche, T, R): escribe en el costado.
    liso: distancia al centro del trozo de costado sin rotulos que se repite en los testeros. zb: altura del piso del bastidor, si los faldones bajan mas. interior, cubierta y bajos: funciones(P). techo_abierto: (y0, y1, semiancho, altura), hueco en el techo; si la altura es menor que el alero, tambien se quita el costado por encima de ella, para una cupula de lado a lado"""
    def __init__(s, k, nombre, topes, pivotes, seccion, alto, puerta, ventanas, bandas, rotulos, interior, *, hombro=.45, caida=(.30, .10, 'recta'), estrecha=(0, 99), bajo=None, piso=1.25, cielo=3.42, bogie='minden', techo='#5f5f5e', col_techo='techo_x', fondo='#8d7c5c', paso='gris_p', marco=dict(col='aluminio', g=.022, r=.08, o=.010, d=.012), nervios=(), cubierta=None, bajos=None, armarios=(), cola='uic', techo_abierto=None, mugre=.05, dano=.02, hoja='@lado', zonas=None, junta=None, chaflan=.06, zb=None, liso=7.):
        s.__dict__.update({a: b for a, b in locals().items() if a not in 's'}); s.YC = topes/2-.15; s.ZA = seccion[-1][0]; s.WA = seccion[-1][1]; s.W = max(x for _, x in seccion); s.bajo = bajo or [(0, 99, seccion[0][0])]; s.Z0 = min(puerta['z'][0], *(z for *_, z in s.bajo)); s.PU = puerta['r']; s.PC = sum(s.PU)/2; s.CH = chaflan
        s.tex = pl.Atlas(s.Z0-.02, s.ZA+.03, 260, largo=topes/2, iguales=True, relieve=s._relieve, lado=[(z, v3(c)) for z, c in bandas], zonas={'techo': (420, v3(techo)), **(zonas or {})}, altos=(200, 200))
    def _relieve(s, r, z): return np.zeros(np.broadcast_shapes(r.shape, z.shape), np.float32)+(s.junta(np.abs(r), z) if s.junta else 0)
    def color(s, z): return [c for h, c in s.bandas if h <= z][-1]
    def est(s, y): e, d = s.estrecha; return e*max(0, abs(y)-d)/(s.YC-d) if d < s.YC else 0
    def x(s, y, z): return float(np.interp(z, [a for a, _ in s.seccion], [b for _, b in s.seccion]))-s.est(y)
    def abajo(s, y): return next(z for a, b, z in s.bajo if a <= abs(y) < b)
    def baja(s, y): L, k, f = s.caida; d = max(0, abs(y)-(s.YC-L))/L; return 1-k*(d if f == 'recta' else 1-math.sqrt(max(0, 1-d*d)))
    def perfil(s, lv): return b8.perfil(lv, s.WA, s.hombro, s.ZA, s.alto)
    def zt(s, x, y=0): q = s.perfil(0); return s.ZA+(float(np.interp(abs(x), [p[0] for p in q][::-1], [p[1] for p in q][::-1]))-s.ZA)*s.baja(y)
    def S(s, lado): return lambda y, z, o=0.: V((lado*(s.x(y, z)+o), y, z))
    def pintar(s, sal): L = s.tex; L.pintar(sal, s.k, v3(s.color(s.ZA-.1)), ('#34332f', '#403e3a', '#282725'), '#4a3324', lambda T, R, sd: s.rotulos(s, T, R), None, fondo=s.fondo, mugre=s.mugre, dano=s.dano)
    def partes(s): return {'Caja': caja, 'Detalles': detalles, 'Cristales': cristales, **{n: hoja(*q) for n, q in HOJAS.items()}}
    def preparar(s): global C; C = s; pl.bogie, pl.EMPATE, pl.RR = BOGIES[s.bogie]; import interiores; interiores.C = s
HOJAS = {f'Puertas_{"izq" if s > 0 else "der"}_{1 if e < 0 else 2}': (s, e) for s in (1, -1) for e in (-1, 1)}

def letrero(T, r0, r1, z, t, h, col, est=1.):
    """texto repartido entre r0 y r1, letra a letra, para que pueda cruzar el centro del coche, donde se parte la textura"""
    n = max(1, len(t)-1); [q != ' ' and T(r0+(r1-r0)*i/n-h*.36*est, z, q, h, col, est=est) for i, q in enumerate(t)]
def plana(P, q, out, uv=None, col=None):
    """cara suelta, orientada hacia 'out'; uv(p) da su sitio en la textura, y si no, col"""
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[2]-q[0]); q = q if n.dot(V(out)) > 0 else q[::-1]; P.ab.add(P.npr); P.add(q, [list(range(len(q)))], '#uv' if uv else col, uv and [[(*uv(p), 0) for p in q]])
def tiras(c, *extra):
    """alturas en que cambia la pendiente del costado, mas las que se pidan"""
    return sorted({*(z for z, _ in c.seccion), *extra})
def techo(P):
    c = C; Kp = c.perfil(P.lv); L = c.caida[0]; n = (6, 3, 2)[P.lv] if c.caida[2] == 'curva' else (2 if P.lv < 2 else 1); fin = [c.YC-L+L*(sin(pi/2*k/n) if c.caida[2] == 'curva' else k/n) for k in range(n+1)]; m = (6, 3, 1)[P.lv]; Y = {*fin, *(-y for y in fin), *(-fin[0]+2*fin[0]*k/m for k in range(1, m))}; ab = c.techo_abierto
    if ab: Y |= {ab[0], ab[1]}
    if ab and ab[2] < c.WA: xs = [p[0] for p in Kp]; k = min(range(1, len(xs)-1), key=lambda i: abs(xs[i]-ab[2])); Kp[k] = (ab[2], float(np.interp(ab[2], xs[::-1], [p[1] for p in Kp][::-1])), float(np.interp(ab[2], xs[::-1], [p[2] for p in Kp][::-1])))
    Y = sorted(Y); Z = c.tex.Z['techo']; Lm = Kp[-1][2]; pf = [(-x, z, l) for x, z, l in Kp]+[(x, z, l) for x, z, l in Kp[-2::-1]]; mete = lambda y: 1-(c.est(y)+c.CH*max(0, abs(y)-(c.YC-c.CH))/c.CH)/c.WA
    if ab: Y = [y for y in Y if not any(0 < abs(y-t) < .12 for t in ab[:2])]
    vs = [(x*mete(y), y, c.ZA+(z-c.ZA)*c.baja(y)) for x, z, _ in pf for y in Y]; uv = [c.tex.uv_zona(Z, y+13.1, l*.72) for _, _, l in pf for y in Y]; N = len(Y); fs = [(i*N+j, i*N+j+1, (i+1)*N+j+1, (i+1)*N+j) for i in range(len(pf)-1) for j in range(N-1) if not (ab and ab[0]-.01 < (Y[j]+Y[j+1])/2 < ab[1]+.01 and abs(pf[i][0]+pf[i+1][0])/2 < ab[2])]
    fs = [f[::-1] for f in fs]; P.ab.add(P.npr); P.add(vs, fs, '#uv', [[(*uv[i], 0) for i in f] for f in fs])
    for y, e in ((-c.YC, -1), (c.YC, 1)):                                          # tapa del testero, bajo la curva del techo
        q = [(p[0]*mete(y), c.ZA+(p[1]-c.ZA)*c.baja(y)) for p in pf]; N = len(q); q.append((0, c.ZA+.25*(q[N//2][1]-c.ZA))); P.ab.add(P.npr); k = [(N, i, (i+1) % N) for i in range(N)]; P.add([(a, y, b) for a, b in q], [t if e > 0 else t[::-1] for t in k], '#uv', [[(*c.tex.uv_zona(Z, 6+q[i][0], (q[i][1]-3.2)*.9), 0) for i in (t if e > 0 else t[::-1])] for t in k])
    if P.lv < 2:
        for s, a, b in [(s, *t) for s in (1, -1) for t in (((-99, 99),) if not ab or ab[3] > c.ZA else ((-99, ab[0]), (ab[1], 99)))]: P.tube([(s*(c.x(y, c.ZA)+.004), y, c.ZA+.004) for y in sorted({*(q for q in (a, b) if abs(q) < 99), -c.YC+c.CH, *(t for t in (-c.estrecha[1], c.estrecha[1]) if abs(t) < c.YC), c.YC-c.CH}) if a <= y <= b], .012, 5, 'aluminio')          # vierteaguas
        yr = c.YC-L-.1
        for x in c.nervios: z = c.zt(x); a = math.atan((c.zt(x+.02)-c.zt(x-.02))/.04); o = V((-sin(a), 0, cos(a))); u = V((cos(a), 0, sin(a))); [P.loft([[V((x, y, z))+u*p+o*h for p, h in ((-.03, -.01), (-.016, .016), (.016, .016), (.03, -.01))] for y in (y0, y1)], c.col_techo) for y0, y1 in (((-yr, yr),) if not ab else ((-yr, ab[0]-.1), (ab[1]+.1, yr)))]
    if c.cubierta: c.cubierta(P)
def bulto(P, y, L, an, h, col='cofre', rejas=False):
    """toma de aire o extractor sobre el techo, centrado: largo L, ancho an y alto h sobre lo mas alto"""
    z = C.zt(an/2, y); P.box((-an/2, y-L/2, z-.05), (an/2, y+L/2, C.zt(0, y)+h), col, .02 if P.lv == 0 else 0)
    if rejas and P.lv == 0: [P.box((s*an/2-.006, y-L/2+.05+k*.06, z+.02), (s*an/2+.006, y-L/2+.075+k*.06, C.zt(0, y)+h-.03), 'negro', 0) for s in (1, -1) for k in range(int((L-.1)/.06))]
def costado(P, s):
    """chapa del costado con los huecos de las ventanas y de las puertas, y su forro por dentro"""
    c = C; d2 = P.lv < 2; H = [(y-a/2, y+a/2, z0, z1) for y, a, z0, z1, _ in c.ventanas(s)] if d2 else []; D = [tuple(sorted((e*c.PU[0], e*c.PU[1]))) for e in (1, -1)]; pz0, pz1 = c.puerta['z']; F = c.YC-c.CH; cup = c.techo_abierto and c.techo_abierto[3] < c.ZA
    ys = sorted({*(c.techo_abierto[:2] if cup else ()), -F, 0, F, *(t for t in (-c.estrecha[1], c.estrecha[1]) if abs(t) < F), *(q for h in H for q in h[:2]), *(q for d in D for q in d), *(t*k for a, b, _ in c.bajo for t in (a, b) for k in (1, -1) if t < F)}); zs = tiras(c, pz0, pz1, *(z for *_, z in c.bajo), c.ZB+.05, *([c.techo_abierto[3]] if cup else []), *(q for h in H for q in h[2:]))
    for a, b in zip(ys, ys[1:]):
        for z, w in zip(zs, zs[1:]):
            m, n = (a+b)/2, (z+w)/2; pu = any(q[0] < m < q[1] for q in D)
            if cup and c.techo_abierto[0] < m < c.techo_abierto[1] and n > c.techo_abierto[3]: continue
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in H) or (n < c.abajo(m) and not (pu and n > pz0 and not d2)) or (d2 and pu and pz0 < n < pz1): continue
            P.chapa(*[(s*c.x(p, q), p, q) for p, q in ((a, z), (b, z), (b, w), (a, w))], 1, 1, '@lado', (s, 0, 0))
            if w <= c.ZB+.1 and not pu: P.chapa(*[(s*(c.x(p, q)-.012), p, q) for p, q in ((a, z), (b, z), (b, w), (a, w))], 1, 1, B, (-s, 0, 0))          # el faldon, por detras
            if d2 and w > c.piso: t = max(z, c.piso); P.chapa(*[(s*(c.x(p, q)-.07), p, q) for p, q in ((a, t), (b, t), (b, w), (a, w))], 1, 1, 'forro', (-s, 0, 0))
    for e in (1, -1):                                                            # esquina achaflanada
        zb = c.abajo(e*F)
        for z, w in zip(tiras(c, zb), tiras(c, zb)[1:]):
            if w > zb: plana(P, [(s*c.x(e*F, z), e*F, z), (s*(c.x(e*F, z)-c.CH), e*c.YC, z), (s*(c.x(e*F, w)-c.CH), e*c.YC, w), (s*c.x(e*F, w), e*F, w)], (s, e, 0), lambda p: c.tex.uv_lado(s*(c.YC-.1), p[2], s, 1))
        if d2 and c.abajo(e*(c.PU[0]-.05)) > pz0+.05: zc = c.abajo(e*(c.PU[0]-.05)); y = e*c.PU[0]; plana(P, [(s*c.x(y, pz0), y, pz0+.02), (s*c.x(y, zc), y, zc), (s*c.x(y, zc), y-e*.30, zc)], (s, 0, 0), lambda p: c.tex.uv_lado(p[1], p[2], s))
def caja(P):
    c = C; d1, d2 = P.lv == 0, P.lv < 2; ZB = c.zb or c.abajo(c.PU[0]-.05); c.ZB = ZB; techo(P); W = c.W-.02; P.chapa((-W, -c.PU[0], ZB+.02), (W, -c.PU[0], ZB+.02), (W, c.PU[0], ZB+.02), (-W, c.PU[0], ZB+.02), 2, 10, B, (0, 0, -1)); mz = c.marco; pz0, pz1 = c.puerta['z']; prof = c.PU[1]-c.PU[0]-.02 if c.puerta['tipo'] == 'gira' else .62
    for e in (1, -1): x = W-prof-.02 if d2 else W; P.chapa((-x, e*c.PU[0], ZB+.02), (x, e*c.PU[0], ZB+.02), (x, e*(c.YC-.5), ZB+.02), (-x, e*(c.YC-.5), ZB+.02), 1, 1, B, (0, 0, -1))
    for s in (1, -1):
        costado(P, s); S = c.S(s); X = (s, 0, 0)
        for y, a, z0, z1, k in c.ventanas(s):
            z, h = (z0+z1)/2, z1-z0; esq = lambda o: [S(p, q, o) for p, q in ((y-a/2, z0), (y+a/2, z0), (y+a/2, z1), (y-a/2, z1))]
            if d2: aro(P, S, y, z, a, h, mz['g'], mz['r'], mz['col'], o1=mz['o'], dentro=mz['d']); d1 and mz.get('goma') and aro(P, S, y, z, a-.02, h-.02, .012, mz['r']-.01, 'goma', o1=mz['o']-.004)
            if not d2: P.chapa(*esq(.006), 1, 1, 'lechoso' if k == 'w' else 'cristal', X)
            elif k == 'w': P.chapa(*esq(-.03), 1, 1, 'lechoso', X)
            if d2 and k == 'h': P.box(S(y-a/2, z1-.33, -.03), S(y+a/2, z1-.30, -.002), mz['col'], 0)
            if d1 and k in 'ch' and a > .9 and c.__dict__.get('cortina'): [P.box((s*(c.x(y, z)-.11), y+e*a/2-.07*(e > 0)-.01, z0-.03), (s*(c.x(y, z)-.082), y+e*a/2+.07*(e < 0)+.01, z1+.03), c.cortina, .008) for e in (1, -1)]
        for e in (1, -1):
            y0 = e*c.PC; h = (c.PU[1]-c.PU[0])/2; va, v0, v1 = c.puerta['v']; a, b = y0-h, y0+h
            if not d2:
                P.chapa(*[S(p, q, .006) for p, q in ((y0-va/2, v0), (y0+va/2, v0), (y0+va/2, v1), (y0-va/2, v1))], 1, 1, 'cristal', X); [P.chapa(*[S(p, q, .005) for p, q in ((y-.01, pz0), (y+.01, pz0), (y+.01, pz1), (y-.01, pz1))], 1, 1, 'negro', X) for y in (a, b)]; continue
            for y, o in ((a, 1), (b, -1)): [P.chapa(S(y, z), S(y, w), S(y, w, -.16), S(y, z, -.16), 1, 1, 'forro', (0, o, 0)) for z, w in zip(tiras(c, pz0, pz1), tiras(c, pz0, pz1)[1:]) if pz0 <= z < pz1]
            P.chapa(S(a, pz1), S(b, pz1), S(b, pz1, -.16), S(a, pz1, -.16), 1, 1, 'forro', (0, 0, -1)); P.box(S(a, pz1+.015, -.004), S(b, pz1+.040, .020), 'aluminio', 0); n = max(1, round((c.piso-pz0)/.30)); alt = (c.piso-pz0)/n
            for i in range(n):                                                 # escalera: huella y tabica
                z = pz0+alt*(i+1); f = .06+(prof-.06)*i/n; P.box(S(a, z-.03, -prof), S(b, z, -f), 'acero', 0); P.chapa(S(a, z-alt, -f), S(b, z-alt, -f), S(b, z, -f), S(a, z, -f), 1, 1, 'suelo', X)
            P.chapa(*[(s*(c.W-q), y, pz0+.004) for q, y in ((.02, a), (.02, b), (prof, b), (prof, a))], 1, 1, B, (0, 0, -1)); P.chapa(*[(s*(c.W-q), y, pz0+.012) for q, y in ((.02, a), (.02, b), (prof, b), (prof, a))], 1, 1, 'acero', (0, 0, 1))
            for y, o in ((a, 1), (b, -1)): P.chapa(*[(s*(c.W-q), y, z) for q, z in ((prof, pz0+.01), (prof, c.piso), (.04, c.piso), (.04, pz0+.01))], 1, 1, 'suelo', (0, o, 0)); P.chapa(*[(s*(c.W-q), y-o*.012, z) for q, z in ((prof, pz0+.01), (prof, c.piso-.02), (.06, c.piso-.02), (.06, pz0+.01))], 1, 1, B, (0, -o, 0)); d1 and P.tube([S(y+o*.05, 1.45, -.17), S(y+o*.09, 1.45, -.17), S(y+o*.09, 2.35, -.17), S(y+o*.05, 2.35, -.17)], .014, 6, 'inox', bend=.03)
            P.chapa(*[(s*(c.W-prof-.012), y, z) for y, z in ((a, pz0+.01), (b, pz0+.01), (b, c.piso-.02), (a, c.piso-.02))], 1, 1, B, (-s, 0, 0))
            P.box((s*(c.W-.30), y0-.40, .44), (s*(c.W+.02), y0+.40, .47), 'acero', 0); [P.box((s*(c.W-.10), y0+k*.36-.015, .46), (s*(c.W-.07), y0+k*.36+.015, pz0+.03), B, 0) for k in (1, -1)]          # estribo
            if c.puerta['tipo'] == 'gira': [P.tube([S(y, 1.50, -.01), S(y, 1.50, .05), S(y, 2.30, .05), S(y, 2.30, -.01)], .013, 6, 'inox', bend=.03) for y in (a-.10, b+.10) if abs(y) < c.YC-.06]
        P.box((s*(c.W-.15), -c.PU[0]+.5, ZB-.08), (s*(c.W-.07), c.PU[0]-.5, ZB+.03), B, 0)          # larguero
    for y, e in ((-c.YC, -1), (c.YC, 1)): testero(P, y, e)
    if d2: armazon(P); c.interior(P)
    return lambda o: o.__setitem__('liso', [1-c.tex.ROJO[0]/c.tex.H, 1.])
def testero(P, y, e):
    """chapa del testero, con las franjas del costado; puerta doble de paso entre los tres burletes, faroles, tomas y barandillas"""
    c = C; d1, d2 = P.lv == 0, P.lv < 2; f = lambda a, b: sorted((y+e*a, y+e*b)); T = c.topes/2-c.YC; n = (0, e, 0); hp = .50; F = .20; za = max(.80, c.abajo(e*(c.YC-.1))); zh = c.piso+1.95; uv = lambda p: c.tex.uv_lado(c.liso+p[0], p[2], 1, 1); X = lambda z: c.x(y, z)-c.CH
    for z, w in zip(tiras(c, za), tiras(c, za)[1:]):
        if w > za:
            for s in (1, -1): plana(P, [(s*hp, y, z), (s*X(z), y, z), (s*X(w), y, w), (s*hp, y, w)], n, uv)
    plana(P, [(-hp, y, zh-.02), (hp, y, zh-.02), (hp, y, c.ZA), (-hp, y, c.ZA)], n, uv); plana(P, [(-hp, y, za), (hp, y, za), (hp, y, c.piso), (-hp, y, c.piso)], n, uv); q = X(za); P.chapa((-q, y, za), (q, y, za), (q, y-e*.5, za), (-q, y-e*.5, za), 1, 1, B, (0, 0, -1)); za < c.ZB and P.chapa((-q, y-e*.5, za), (q, y-e*.5, za), (q, y-e*.5, c.ZB+.03), (-q, y-e*.5, c.ZB+.03), 1, 1, B, (0, -e, 0))
    for s in (1, -1): P.chapa((s*hp, y, c.piso), (s*hp, y-e*F, c.piso), (s*hp, y-e*F, zh), (s*hp, y, zh), 1, 1, 'forro', (-s, 0, 0))
    P.chapa((-hp, y, zh), (hp, y, zh), (hp, y-e*F, zh), (-hp, y-e*F, zh), 1, 1, 'forro', (0, 0, -1)); q = f(-F, T-.03); P.box((-.48, q[0], c.piso-.03), (.48, q[1], c.piso), 'hierro', 0)
    for s in (1, -1):
        q = f(-F, -F+.03); P.box((min(s*.008, s*hp), q[0], c.piso), (max(s*.008, s*hp), q[1], zh), c.paso, 0); r = geo.roundpoly([(s*.25-.12, 1.75), (s*.25+.12, 1.75), (s*.25+.12, 2.90), (s*.25-.12, 2.90)], .06, (4, 2, 1)[P.lv]); m = len(r)
        for g, k, col in ((.018, .004, 'goma'), (0, .008, 'cristal')): plana(P, [((a-s*.25)*(1+g/.12)+s*.25, y-e*(F-.03-k), 2.325+(b-2.325)*(1+g/.575)) for a, b in r], n, col=col)
        if d2: x = s*.06; P.tube([(x, y-e*(F-.03), 1.85), (x, y-e*(F-.09), 1.85), (x, y-e*(F-.09), 2.25), (x, y-e*(F-.03), 2.25)], .012, 6, 'inox', bend=.02)
        P.cyl((s*.645, y+e*(T-.145), c.piso+.02), (s*.645, y+e*(T-.145), zh+.12), .143, 16, 'goma', bev=.02 if d1 else 0)
    P.cyl((-.78, y+e*(T-.135), zh+.14), (.78, y+e*(T-.135), zh+.14), .1349, 16, 'goma', bev=.02 if d1 else 0); q = f(0, T-.16); P.box((-.78, q[0], zh+.05), (.78, q[1], zh+.20), 'goma', 0)
    for s in (1, -1):
        x = s*1.08
        for z, r_, col in ((2.62, .062, 'rojo'), (1.52, .062, 'rojo')) if c.cola == 'uic' else ((1.62, .095, 'rojo'),): q = f(-.005, .016); P.box((x-r_-.03, q[0], z-r_-.03), (x+r_+.03, q[1], z+r_+.03), 'negro', .015 if d1 else 0); P.lathe((x, y+e*.016, z), n, [(r_, 0), (r_, .014), (r_*.7, .026), (0, .03)] if d2 else [(r_, 0), (0, .02)], 16, col)
        if d2: P.tube([(s*.88, y, 1.30), (s*.88, y+e*.10, 1.28), (s*.86, y+e*.13, .95), (s*.80, y+e*.07, .70)], .022, 7, 'goma', bend=.08); q = f(0, .06); P.box((s*1.10-.05, q[0], 1.26), (s*1.10+.05, q[1], 1.38), 'negro', 0); P.tube([(s*1.24, y-e*.01, 1.55), (s*1.24, y+e*.06, 1.55), (s*1.24, y+e*.06, 2.25), (s*1.24, y-e*.01, 2.25)], .013, 6, 'inox', bend=.03)
def armazon(P):
    """suelo, cielo raso y mamparas de los vestibulos. pasillo: x del centro del paso en las mamparas"""
    c = C; w = c.PU[0]-.15; XI = c.W-.07; XC = c.WA-.07; Zv = c.ZA-.03; hueco = c.techo_abierto if c.techo_abierto and c.techo_abierto[3] < c.ZA else None; L = c.YC-.05; prof = c.PU[1]-c.PU[0]-.02 if c.puerta['tipo'] == 'gira' else .62; xs = c.W-prof
    P.chapa((-XI, -c.PU[0], c.piso), (XI, -c.PU[0], c.piso), (XI, c.PU[0], c.piso), (-XI, c.PU[0], c.piso), 1, 6, 'suelo', (0, 0, 1))
    for e in (1, -1): P.chapa((-xs, e*c.PU[0], c.piso), (xs, e*c.PU[0], c.piso), (xs, e*L, c.piso), (-xs, e*L, c.piso), 1, 1, 'suelo', (0, 0, 1)); c.PU[1] < L and [P.chapa((s*xs, e*c.PU[1], c.piso), (s*XI, e*c.PU[1], c.piso), (s*XI, e*L, c.piso), (s*xs, e*L, c.piso), 1, 1, 'suelo', (0, 0, 1)) for s in (1, -1)]
    for a, b in ((-w, w),) if not hueco else ((-w, hueco[0]), (hueco[1], w)): P.chapa((-XC, a, c.cielo), (XC, a, c.cielo), (XC, b, c.cielo), (-XC, b, c.cielo), 1, 4, 'forro', (0, 0, -1)); [P.chapa((s*XC, a, c.ZA-.02), (s*XC, b, c.ZA-.02), (s*(XC-.03), b, c.cielo), (s*(XC-.03), a, c.cielo), 1, 1, 'forro', (-s, 0, 0)) for s in (1, -1)]
    for e in (1, -1): P.chapa((-XC, e*w, Zv), (XC, e*w, Zv), (XC, e*L, Zv), (-XC, e*L, Zv), 1, 1, 'forro', (0, 0, -1)); mampara(P, e*w, an=c.__dict__.get('paso_int', .80))
def mampara(P, y, x=0., an=.80, col='madera', g=.02):
    """pared de lado a lado con un paso de ancho 'an' centrado en x; an = 0, sin paso"""
    c = C; zs = [z for z in tiras(c, c.piso) if z >= c.piso]
    for z, w in zip(zs, zs[1:]):
        for s in (1, -1):
            i = x+s*an/2; P.loft([[(j, y+k, t) for j, k in ((i, -g), (s*(c.x(y, t)-.071), -g), (s*(c.x(y, t)-.071), g), (i, g))] for t in (z, w)], col)
    xa = c.WA-.071; P.box((-xa, y-g, c.ZA), (xa, y+g, c.cielo), col, 0)
    if an: P.box((x-an/2, y-g, c.piso+2.0), (x+an/2, y+g, c.ZA), col, 0)
def cristales(P):
    if P.lv > 1: return
    c = C
    for s in (1, -1):
        S = c.S(s)
        for y, a, z0, z1, k in c.ventanas(s):
            if k != 'w': P.chapa(*[S(p, q, -.026) for p, q in ((y-a/2, z0), (y+a/2, z0), (y+a/2, z1), (y-a/2, z1))], 1, 1, 'cristal', (s, 0, 0))
    c.__dict__.get('lunas') and c.lunas(P)
def hoja(s, e):
    """hoja del costado s: e = -1, la del extremo 1"""
    def f(P):
        if P.lv > 1: return
        c = C; y0 = e*c.PC; h = (c.PU[1]-c.PU[0])/2-.008; S_ = c.S(s); S = lambda y, z, o=0.: S_(y, z, o-.004); X = (s, 0, 0); a, b = y0-h, y0+h; z0, z1 = c.puerta['z'][0]+.01, c.puerta['z'][1]-.008; va, w0, w1 = c.puerta['v']; p, q = y0-va/2, y0+va/2; zs = [z for z in tiras(c, z0, z1, w0, w1) if z0 <= z <= z1]
        for i, j in ((a, p), (p, q), (q, b)):
            for z, w in zip(zs, zs[1:]):
                if i == p and w0 <= z < w1: continue
                P.chapa(S(i, z), S(j, z), S(j, w), S(i, w), 1, 1, c.hoja, X); P.chapa(S(i, z, -.045), S(j, z, -.045), S(j, w, -.045), S(i, w, -.045), 1, 1, 'forro', (-s, 0, 0))
        for y, o in ((a, -1), (b, 1)): [P.chapa(S(y, z), S(y, w), S(y, w, -.045), S(y, z, -.045), 1, 1, 'goma', (0, o, 0)) for z, w in zip(zs, zs[1:])]
        for z, o in ((z0, -1), (z1, 1)): P.chapa(S(a, z), S(b, z), S(b, z, -.045), S(a, z, -.045), 1, 1, 'goma', (0, 0, o))
        z, H = (w0+w1)/2, w1-w0; aro(P, S, y0, z, va, H, .024, .08, 'goma' if c.puerta['tipo'] == 'corre' else 'aluminio', o1=.010); [P.chapa(*[S(i, j, o) for i, j in ((p, w0), (q, w0), (q, w1), (p, w1))], 1, 1, 'cristal', (s*k, 0, 0)) for o, k in ((-.02, 1), (-.026, -1))]
        k = y0+e*(h-.12); P.box(S(k-.035, 1.42, -.02), S(k+.035, 1.66, .010), 'negro', .004 if P.lv == 0 else 0); P.box(S(k-.016, 1.45, .008), S(k+.016, 1.63, .026), 'inox', .004 if P.lv == 0 else 0)
    return f
CORRE, FUERA, GIRO = .98, .075, math.radians(86)
def bisagras(c): return {n: (s*(c.x(e*c.PC, c.piso)-.05), e*(c.PU[0]+.01), 0) for n, (s, e) in HOJAS.items()} if c.puerta['tipo'] == 'gira' else None
def pistas(O):
    """las puertas que corren salen y van hacia el centro del coche; las que giran se meten en el vestibulo"""
    sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
    for n, (s, e) in HOJAS.items():
        if C.puerta['tipo'] == 'corre': pl.mover(O[n], n[:-2]+'_abrir', [(t, (s*FUERA*sm((t-1)/14), -e*CORRE*sm((t-10)/51), 0)) for t in range(1, 62, 3)])
        else: pl.animar(O[n], n[:-2]+'_abrir', [(t, s*e*GIRO*sm((t-1)/44)) for t in range(1, 47, 3)], 2)
def detalles(P):
    """bajos: largueros, armarios, depositos, freno, topes y enganche"""
    c = C; d1, d2 = P.lv == 0, P.lv < 2; bv = .015 if d1 else 0; YT = c.YC-.45; ZB = c.ZB; W = c.W; bz = c.pivotes/2
    for s in (1, -1):
        P.box((s*.30, -YT, ZB-.08), (s*.42, YT, ZB+.02), B, 0)
        for y0, y1, z, k, col in c.armarios:
            a, b = sorted((s*y0, s*y1)); P.box((s*.60, a, z), (s*(W-.12), b, ZB+.01), col, bv)
            if d2:
                for i in range(k): p = a+(b-a)*(i+.5)/k; P.box((s*(W-.125), p-(b-a)/k*.45, z+.05), (s*(W-.108), p+(b-a)/k*.45, ZB-.06), col, .004 if d1 else 0); P.box((s*(W-.11), p-.05, z+.22), (s*(W-.095), p+.05, z+.25), 'hierro', 0)
        P.cyl((s*.25, s*(bz-2.6), .66), (s*.25, s*(bz-1.6), .66), .15, 14, B, bev=.03 if d1 else 0)
        if d2: P.tube([(s*.52, -YT, ZB+.0), (s*.52, YT, ZB+.0)], .018, 6, 'negro')
    for y in (-YT+.1, -bz, -2.8, 2.8, bz, YT-.1): P.box((-W+.09, y-.10, ZB-.04), (W-.09, y+.10, ZB+.02), B, 0)
    for y in (-bz, bz): P.box((-.25, y-.3, .84), (.25, y+.3, ZB+.01), B, 0)
    for M in (pl.Matrix(), pl.ROT):
        P.M = M; P.box((-1.26, -YT-.02, .88), (1.26, -YT+.08, min(1.23, c.piso-.02)), B, bv); topes(P, -YT-.02); pl.enganche(P, -YT-.02, 1.04, col=B)
        for x in (.72, .86, -.72) if d2 else (): P.box((x-.02, -c.YC-.06, .84), (x+.02, -c.YC+.02, .92), 'rojo' if x > .8 else 'hierro', 0)
    P.M = pl.Matrix(); c.bajos and c.bajos(P)
def topes(P, yt):
    """topes de plato rectangular ancho; yt: cara de la traviesa"""
    L = C.topes/2; k = L-13.2
    for s in (1, -1):
        x = s*.985; P.box((x-.19, yt-.022, .90), (x+.19, yt+.004, 1.21), B, .006 if P.lv == 0 else 0); P.lathe((x, yt-.02, 1.06), (0, -1, 0), [(.155, 0), (.155, .02), (.125, .05), (.125, .33), (.115, .345)] if P.lv < 2 else [(.14, 0), (.125, .34)], 20, B); P.cyl((x, yt-.32, 1.06), (x, -L+.04, 1.06), .10, 18, 'grasa'); q = geo.roundpoly([(x-.30, .89), (x+.30, .89), (x+.30, 1.23), (x-.30, 1.23)], .06 if P.lv < 2 else 0, (4, 2, 1)[P.lv]); P.loft([[(a, -L+d, b) for a, b in q] for d in (.045, 0)], 'tope')
