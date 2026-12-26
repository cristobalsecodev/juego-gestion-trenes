"""Bultos para los vagones cerrados y las plataformas: bidones, depositos de 1 000 litros, cajones, palets con lona, sacas y bobinas de cable.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, Z = 0 en la superficie de apoyo.
Cada bulto cabe en los huecos del JJ2 y del J-300.000 (2,5 x 3,22 m) y seis no pasan del tope de triangulos del JJ2 lleno."""
import bpy, os, sys, time, numpy as np
from math import cos, sin, pi
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
tex = co.cargar('texturas_bultos', AQUI+'/texturas.py'); P3, uv, pal, mad = co.P3, tex.uv, tex.pal, tex.mad; H0 = .144

# ================= PIEZAS =================
def pon(P, vs, fs, us):
    """malla suelta con las UV de cada cara, que se dan ya orientadas hacia fuera"""
    for i, u in enumerate(us): P.uvq[len(P.f)+i] = u
    P.ab.add(P.npr); P.add(vs, fs, '@x')
def suelo(P, x, y, a, b):
    """en LOD2, que no lleva palet, el fondo que cierra el bulto por debajo"""
    if P.lv == 2: pon(P, [(x-a, y-b, 0), (x-a, y+b, 0), (x+a, y+b, 0), (x+a, y-b, 0)], [(0, 1, 2, 3)], [[pal('hueco')]*4])
def color(P, b, c): P.uvq.update({i: [pal(c)]*len(P.f[i]) for i in range(b, len(P.f))})
def tabla(P, lo, hi, s=0., bev=0):
    """madera con la veta a lo largo"""
    b = len(P.f); P.box(lo, hi, '@x', bev); d = [q-p for p, q in zip(lo, hi)]; k = max(range(3), key=lambda i: d[i])
    for i in range(b, len(P.f)): P.uvq[i] = [mad(s*1.37+v[k]-lo[k], s*.31+sum(v[j]-lo[j] for j in range(3) if j != k)) for v in (P.v[j] for j in P.f[i])]
def paleta(W, x, y, a, b, s=0):
    """palet de 2a x 2b m, con las tablas de abajo a lo ancho del vagon. LOD2 no lo lleva"""
    if W.lv == 2: return
    tabla(W, (x-a, y-b, .10), (x+a, y+b, H0), s)
    for i, c in enumerate((.05-b, 0, b-.05)):
        if W.lv: tabla(W, (x-a, y+c-.05, 0), (x+a, y+c+.05, .101), s+i); continue
        tabla(W, (x-a, y+c-.05, 0), (x+a, y+c+.05, .022), s+i)
        for e in (.0725-a, 0, a-.0725):                                        # tacos, sin las caras que no se ven
            q = [(x+e+i_*.0725, y+c+j_*.05) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; pon(W, [(*p, z) for z in (.021, .101) for p in q], [(k, (k+1) % 4, (k+1) % 4+4, k+4) for k in range(4)], [[mad(s+e+u, v) for u, v in ((0, 0), (.145, 0), (.145, .08), (0, .08))]]*4)
def caja(P, lo, hi, zonas, tapa='LIS', base=True):
    """caja con una zona de textura entera en cada cara. zonas: +x, -x, +y, -y"""
    (a, b, c), (d, e, f) = lo, hi; vs = [(d, b, c), (d, e, c), (a, e, c), (a, b, c), (d, b, f), (d, e, f), (a, e, f), (a, b, f)]; q = ((0, 0), (1, 0), (1, 1), (0, 1)); Z = (zonas[0], zonas[2], zonas[1], zonas[3])
    fs = [(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]+[(7, 4, 5, 6)]+([(3, 2, 1, 0)] if base else []); pon(P, vs, fs, [[uv(z, *t) for t in q] for z in Z]+[[uv(tapa, *t) for t in q]]+([[pal('hueco')]*4] if base else []))
def cinta(P, pts, w, c='naranja', cerrada=False, fuera=(0, 0, 0)):
    """cincha: pasa por los puntos, con su ancho en la direccion w; mira hacia fuera del punto 'fuera'"""
    w = np.array(w)/2; pts = [np.array(p, float) for p in pts]; n = len(pts); vs = [p+s*w for p in pts for s in (-1, 1)]; fs = []
    for i in range(n if cerrada else n-1):
        f = (2*i, 2*((i+1) % n), 2*((i+1) % n)+1, 2*i+1); p = [vs[k] for k in f]; fs.append(f if np.cross(p[1]-p[0], p[2]-p[1]).dot(sum(p)/4-np.array(fuera)) > 0 else f[::-1])
    pon(P, vs, fs, [[pal(c)]*4]*len(fs))
def barra(P, a, b, r, c='zinc'):
    """tubo de la jaula: cuatro caras, sin tapas"""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); q = [u, v, -u, -v]
    pon(P, [p+r*k for p in (a, b) for k in q], [(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)], [[pal(c)]*4]*4)

# ================= BULTOS =================
def bidones(P, W):
    """dieciseis bidones de 200 litros en cuatro palets de 1,2 x 1,2 m, con una cincha por palet"""
    rn = np.random.default_rng(3); n = (15, 9, 6)[P.lv]; R, H = .292, .88
    for k in range(4):
        x, y = (-.605, .605)[k % 2], (-.605, .605)[k//2]; paleta(W, x, y, .6, .6, k); suelo(P, x, y, .59, .59)
        for m in range(4):
            cx, cy, i, g = x+(-.297, .297)[m % 2], y+(-.297, .297)[m//2], (0, 2, 1, 3)[k], rn.uniform(0, 2*pi); z0 = H0 if P.lv < 2 else 0; z1 = H0+H; c = [(cos(2*pi*j/n+g), sin(2*pi*j/n+g)) for j in range(n)]
            an = [(R, z0), (R, z1)] if P.lv else [(R-.012, z0), (R, z0+.03), (R, z1-.03), (R+.002, z1-.008), (R-.010, z1), (R-.018, z1-.018)]; vs = [(cx+r*a, cy+r*b, z) for r, z in an for a, b in c]; fs = []; us = []
            for r in range(len(an)-1):
                for j in range(n): l = (j+1) % n; fs.append((r*n+j, r*n+l, r*n+n+l, r*n+n+j)); v0, v1 = [(z-z0)/(z1-z0) for z in (an[r][1], an[r+1][1])] if r < 4 else (.98, .94); us.append([uv(f'BID{i}', a, b) for a, b in ((j/n, v0), ((j+1)/n, v0), ((j+1)/n, v1), (j/n, v1))])
            fs.append(tuple(range(len(vs)-n, len(vs)))); us.append([uv(f'TAP{i}', .5+.47*a, .5+.47*b) for a, b in c]); pon(P, vs, fs, us)
        if P.lv == 0:
            q = [(cos(t), sin(t)) for t in np.linspace(0, pi/2, 5)]; L = [(sx*.297+(R+.012)*(a if sx*sy > 0 else b)*sx, sy*.297+(R+.012)*(b if sx*sy > 0 else a)*sy) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)) for a, b in q]; cinta(P, [(x+a, y+b, H0+.60) for a, b in L], (0, 0, .045), cerrada=True, fuera=(x, y, H0+.6))
def depositos(P, W):
    """seis depositos de 1 000 litros con su jaula de tubo"""
    for k in range(6):
        x, y, s = (-.605, .605)[k % 2], (k//2-1)*1.03, (-1, 1)[k % 2]; paleta(W, x, y, .6, .5, k); z0, z1 = H0+.012, 1.12
        if P.lv: caja(P, (x-.59, y-.49, H0 if P.lv == 1 else 0), (x+.59, y+.49, 1.15), ['JAU']*4, 'JAUT'); continue
        b = len(P.f); P.box((x-.565, y-.465, z0), (x+.565, y+.465, z1), '@x', .06)
        for i in range(b, len(P.f)):                                           # el plastico, por dentro de la jaula
            p = np.array([P.v[j] for j in P.f[i]])-(x, y, 0); f = np.cross(p[1]-p[0], p[2]-p[1]); c = p.mean(0); up = abs(f[2]) > max(abs(f[0]), abs(f[1])); P.uvq[i] = [uv('DEP', .5+a*.8, .93+.05*b_) if up else uv('DEP', .5+(b_*np.sign(c[0]) if abs(f[0]) > abs(f[1]) else -a*np.sign(c[1]))*.85, (h-z0)/(z1-z0)) for a, b_, h in p]
        A, B, r = .59, .49, .011
        for z in (H0+.03, .42, .66, .90, 1.14): [barra(P, (x+a*A, y+b*B, z), (x+c*A, y+d*B, z), r) for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
        for a in (-1, -.33, .33, 1): [barra(P, (x+a*A, y+b*B, H0), (x+a*A, y+b*B, 1.145), r) for b in (-1, 1)]
        for b in (-.5, 0, .5): [barra(P, (x+a*A, y+b*B, H0), (x+a*A, y+b*B, 1.145), r) for a in (-1, 1)]
        for a in (-.36, .36): barra(P, (x+a*A, y-B, 1.145), (x+a*A, y+B, 1.145), r)
        f = len(P.f); co.geo.Part.cyl(P, (x, y, z1-.01), (x, y, z1+.035), .10, 10, '@x'); color(P, f, 'rojo')
        f = len(P.f); co.geo.Part.cyl(P, (x+s*.55, y, H0+.10), (x+s*.60, y, H0+.10), .045, 6, '@x'); color(P, f, 'negro')
        q = [(x+s*.604, y+j*.13, z) for j, z in ((-.5, .70), (1.5, .70), (1.5, .87), (-.5, .87))]; pon(P, q if s > 0 else q[::-1], [(0, 1, 2, 3)], [[pal('blanco')]*4])
def cajones(P, W):
    """cinco cajones de embalaje de distinto tamano, con listones, patines y flejes"""
    def cajon(x, y, z, a, b, h, za, s, pat=.09):
        lo, hi = (x-a/2, y-b/2, z+pat), (x+a/2, y+b/2, z+h)
        if P.lv == 2: caja(P, lo if z else (*lo[:2], 0), hi, ['LIS']*4)
        elif P.lv == 1:                                                         # los rotulos, y listones solo en las esquinas
            caja(P, [v+.02 for v in lo], (hi[0]-.02, hi[1]-.02, hi[2]), za, 'LIS'); [tabla(P, (x+i*(a/2-.045)-.045, y+j*(b/2-.045)-.045, z+pat), (x+i*(a/2-.045)+.045, y+j*(b/2-.045)+.045, z+h-.003), s+i+j) for i in (-1, 1) for j in (-1, 1)]
        else:
            t, w = .022, .085; caja(P, [v+t for v in lo], [v-t for v in hi], za, 'CAJ1')
            for k, L, D in ((0, a, b), (1, b, a)):                              # k: eje a lo largo de la cara
                for e in (-1, 1):
                    zc = z+pat+(h-pat)*(.605 if za[(2 if k == 0 else 0)+(e < 0)] == 'CAJ0' else .355)      # travesano entre los rotulos
                    def lis(u0, u1, z0, z1, n):                                # en metros desde la esquina
                        p = [0, 0, z0]; q = [0, 0, z1]; c = (x, y); p[k], q[k] = c[k]-L/2+u0, c[k]-L/2+u1; f = c[1-k]+e*D/2; p[1-k], q[1-k] = sorted((f, f-e*t)); tabla(P, p, q, s+n+e)
                    o = 0 if k == 0 else t; lis(o, L-o, z+pat, z+pat+w, 0); lis(o, L-o, z+h-w, z+h, 1); [lis(u, u+w, z+pat+w, z+h-w, 2+u) for u in (o, L-w-o)]; lis(o+w, L-w-o, zc-w/2, zc+w/2, 5) if h > 1.2 else None
            for v in (y-b/2+t, y+b/2-w-t)+((y-w/2,) if b > 1.3 else ()): tabla(P, (x-a/2+t, v, z+h-t), (x+a/2-t, v+w, z+h+.001), s+v)
            for v in (-.27*b, .27*b): cinta(P, [(x+i*(a/2+.004), y+v, z+j) for i, j in ((-1, pat), (-1, h+.004), (1, h+.004), (1, pat))], (0, .03, 0), 'fleje', fuera=(x, y+v, z+h/2))
        if P.lv < 2:
            for v in ((-.42, 0, .42) if P.lv == 0 else (-.42, .42)): tabla(W, (x-a/2+.02, y+v*b-.045, z), (x+a/2-.02, y+v*b+.045, z+pat), s+v)
    cajon(0, -.82, 0, 2.34, 1.52, 1.62, ['CAJ1', 'CAJ1', 'CAJ0', 'CAJ0'], 1); cajon(-.61, .79, 0, 1.12, 1.58, 1.10, ['CAJ0', 'CAJ0', 'CAJ1', 'CAJ1'], 4); cajon(.60, .50, 0, 1.12, 1.00, 1.24, ['CAJ0', 'CAJ1', 'CAJ1', 'CAJ1'], 7); cajon(.60, 1.31, 0, 1.12, .54, .80, ['CAJ1', 'CAJ1', 'CAJ0', 'CAJ1'], 10); cajon(-.61, .70, 1.10, .92, 1.16, .62, ['CAJ0', 'CAJ0', 'CAJ1', 'CAJ1'], 13)
def lonas(P, W):
    """ocho europalets tapados de dos en dos, cada pareja con su lona y sus cinchas"""
    nx, ny, nz = ((6, 8, 6), (2, 2, 2), (1, 1, 1))[P.lv]
    for k, (h, col) in enumerate(((1.74, 0), (1.32, 1), (1.18, 3), (1.56, 2))):
        x, y = (-.612, .612)[k % 2], (-.805, .805)[k//2]; [paleta(W, x, y+e, .6, .4, 3*k+e) for e in (-.4025, .4025)]; suelo(P, x, y, .595, .785); rn = np.random.default_rng(20+k); f1, f2, f3 = rn.uniform(0, 6, 3); A, B = .575, .765; ond = P.lv == 0
        def techo(a, b): return h+(.022*sin(3.1*a+f1)*cos(2.3*b+f2)-.03*max(abs(a), abs(b))**6 if ond else 0)      # a, b: de -1 a 1
        bo = [(i, 0) for i in range(nx)]+[(nx, j) for j in range(ny)]+[(i, ny) for i in range(nx, 0, -1)]+[(0, j) for j in range(ny, 0, -1)]; n = len(bo); vs = [(x+A*(2*i/nx-1), y+B*(2*j/ny-1), techo(2*i/nx-1, 2*j/ny-1)) for j in range(ny+1) for i in range(nx+1)]; C = nx+1; T = 1.6
        fs = [(j*C+i, j*C+i+1, j*C+C+i+1, j*C+C+i) for j in range(ny) for i in range(nx)]; us = [[uv(f'LON{col}', tex.espejo((vs[m][0]-x+A)/T), .15+.8*tex.espejo((vs[m][1]-y+B)/T)) for m in f] for f in fs]; b0 = len(vs); per = [0]
        for m in range(n): (i, j), (p, q) = bo[m], bo[(m+1) % n]; per.append(per[-1]+abs(p-i)*2*A/nx+abs(q-j)*2*B/ny)
        z0 = .17 if P.lv < 2 else 0
        for r in range(1, nz+1):                                                # la caida: pliegues que crecen hacia abajo y esquinas recogidas
            t = r/nz
            for m, (i, j) in enumerate(bo):
                a, b = 2*i/nx-1, 2*j/ny-1; esq = abs(a) == 1 and abs(b) == 1; o = .010+.012*t+(.013*t*sin(per[m]*9+f3)+.006*sin(per[m]*23+5*t+f1) if ond else 0)+(.010*t if esq else 0); zt = techo(a, b); vs.append((x+a*A+o*(a if abs(a) == 1 else 0), y+b*B+o*(b if abs(b) == 1 else 0), zt+(z0+(.022*sin(per[m]*6+f2) if ond else 0)-zt)*t))
        idx = lambda r, m: (bo[m % n][1]*C+bo[m % n][0]) if r == 0 else b0+(r-1)*n+m % n
        for r in range(nz):
            for m in range(n): fs.append((idx(r+1, m), idx(r+1, m+1), idx(r, m+1), idx(r, m))); us.append([uv(f'LON{col}', tex.espejo(per[q]/T), min(1, (h-z0)*(1-c/nz)/T)) for q, c in ((m, r+1), (m+1, r+1), (m+1, r), (m, r))])
        pon(P, vs, fs, us)
        if P.lv == 0:
            for j in (2, 6):                                                    # dos cinchas cruzan por encima y bajan por los costados
                d, i_ = nx+j, n-j; g = [vs[idx(r, i_)] for r in range(nz, 0, -1)]+[vs[j*C+i] for i in range(nx+1)]+[vs[idx(r, d)] for r in range(1, nz+1)]; l = nz; q = [(p[0]-(.012 if m <= l else 0)+(.012 if m >= len(g)-1-l else 0), p[1], p[2]+(.012 if l <= m <= len(g)-1-l else 0)) for m, p in enumerate(g)]; cinta(P, q, (0, .05, 0), fuera=(x, q[0][1], h/2))
def sacas(P, W):
    """seis sacas de rafia de 1 000 kg, cada una en su palet, con las cuatro asas y la boca atada"""
    n = (16, 8, 4)[P.lv]; per = [(1, .0)]; rn = np.random.default_rng(8)
    for k in range(6):
        x, y, z = (-.60, .60)[k % 2], (k//2-1)*1.07, 'SAC0' if k in (0, 1, 4) else 'SAC1'; paleta(W, x, y, .55, .525, k); suelo(P, x, y, .48, .48); lad, ale = .455, rn.uniform(-.03, .03, 3); z0 = H0 if P.lv < 2 else 0
        an = {0: [(.90, 0), (1.03, .10), (1.12, .33), (1.13, .58), (1.07, .84), (.97, 1.0)], 1: [(.95, 0), (1.12, .45), (.97, 1.0)], 2: [(1.06, 0), (1.06, 1.0)]}[P.lv]; H = 1.06+ale[0]; e = {0: 5, 1: 5, 2: 99}[P.lv]
        def punto(j, r, h):                                                     # planta cuadrada de esquinas redondas, mas redonda donde abomba
            t = 2*pi*(j+(.5 if P.lv == 2 else 0))/n; c, s = cos(t), sin(t); q = (abs(c)**e+abs(s)**e)**(-1/e); g = r*lad*(1+(.012*sin(3*t+k+5*h) if P.lv == 0 else 0)); return x+g*q*c, y+g*q*s, z0+(H0-z0+H if h == 1 else h*H)+(.02*sin(2*t+k) if P.lv == 0 and h > .8 else 0)
        vs = [punto(j, r, h) for r, h in an for j in range(n)]; fs = []; us = []
        for r in range(len(an)-1):
            for j in range(n):
                l = (j+1) % n; fs.append((r*n+j, r*n+l, r*n+n+l, r*n+n+j)); U = []                 # cada cuarto de vuelta, una cara entera del rotulo
                q = n//4; j0 = (j+q//2) % n if P.lv < 2 else j; a0 = (j0 % q)/q; U = [(a0, an[r][1]), (a0+1/q, an[r][1]), (a0+1/q, an[r+1][1]), (a0, an[r+1][1])]; us.append([uv(z, *u) for u in U])
        m = len(vs)-n; zt = z0+(H0-z0)+H
        if P.lv == 0:
            for r, d in ((.62, .035), (.16, .02), (.10, .10), (.17, .17)): vs += [(x+r*lad*cos(2*pi*j/n)*1.05, y+r*lad*sin(2*pi*j/n)*1.05, zt+d+.008*sin(5*pi*j/n+k)) for j in range(n)]
            for r in range(4):
                for j in range(n): l = (j+1) % n; fs.append((m+r*n+j, m+r*n+l, m+r*n+n+l, m+r*n+n+j)); us.append([uv('SACT', .5+.5*g*cos(2*pi*w/n), .5+.5*g*sin(2*pi*w/n)) for g, w in (((.95, .6, .3, .2, .1)[r], j), ((.95, .6, .3, .2, .1)[r], j+1), ((.6, .3, .2, .1, .3)[r], j+1), ((.6, .3, .2, .1, .3)[r], j))])
            m = len(vs)-n
        fs.append(tuple(range(m, m+n))); us.append([uv('SACT', .5+(.45 if P.lv else .1)*(vs[j][0]-x)/lad, .5+(.45 if P.lv else .1)*(vs[j][1]-y)/lad) for j in fs[-1]]); pon(P, vs, fs, us)
        if P.lv == 0:
            for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):                   # asas: triangulares, para que se vean por los dos lados
                f = len(P.f); q = [(x+a*.44, y+b*.27, zt-.12), (x+a*.42, y+b*.30, zt+.10+ale[1]), (x+a*.31, y+b*.42, zt+.10+ale[1]), (x+a*.28, y+b*.44, zt-.12)]; co.geo.Part.tube(P, q, .017, 3, '@x'); color(P, f, 'azul' if z == 'SAC0' else 'rojo')
def cables(P, W):
    """cuatro bobinas de cable con el eje a traves del vagon, sobre dos vigas y con cunas"""
    n = (36, 12, 6)[P.lv]; R, L, g = .775, 1.10, .055; cs = [(cos(2*pi*(j+.5)/n), sin(2*pi*(j+.5)/n)) for j in range(n)]
    for k in range(4):
        x, y, r0 = (-.60, .60)[k % 2], (-.80, .80)[k//2], (.62, .56, .58, .64)[k]; gi = (0, .7, 2.2, 1.1)[k]
        anillo = lambda X, r: [(x+X, y+r*c, R+r*s) for c, s in cs]; q = L/2; disco = lambda c, s, r, e: uv('DIS', .5+.5*r*(c*cos(gi)-s*sin(gi))*e, .5+.5*r*(s*cos(gi)+c*sin(gi)))
        for e in (-1, 1):                                                       # cada disco: cara de fuera, canto y cara de dentro
            r_ = (1, r0/R-.03); vs = anillo(e*q, R)+anillo(e*(q-g), R)+anillo(e*(q-g), r0-.02); fs = [tuple(range(n))]; us = [[disco(c, s, .99, e) for c, s in cs]]
            for j in range(n): l = (j+1) % n; fs += [(j, n+j, n+l, l), (n+j, 2*n+j, 2*n+l, n+l)]; us += [[mad(j*.19, .1), mad(j*.19, .1+g), mad(j*.19+.19, .1+g), mad(j*.19+.19, .1)], [disco(*cs[a], b, e) for a, b in ((j, .99), (j, r_[1]), (l, r_[1]), (l, .99))]]
            if e < 0: fs, us = [f[::-1] for f in fs], [u[::-1] for u in us]
            pon(P, vs, fs, us)
        z = f'CAB{int(k in (1, 2))}'; vs = anillo(-(q-g), r0)+anillo(q-g, r0); pon(P, vs, [(j, (j+1) % n, n+(j+1) % n, n+j) for j in range(n)], [[uv(z, a, tex.espejo(b*4/n)) for a, b in ((0, j), (0, j+1), (1, j+1), (1, j))] for j in range(n)])
        if P.lv == 0: cinta(P, [(x, y+(r0+.006)*c, R+(r0+.006)*s) for c, s in cs], (.05, 0, 0), 'fleje', cerrada=True, fuera=(x, y, R))
        if P.lv < 2:
            for e in (-1, 1):                                                   # cunas contra los discos
                b = len(W.f); a0, a1 = y+e*.34, y+e*.62; W.prism([(a0, 0), (a1, 0), (a1, .17), (a0+e*.06, .085)] if P.lv == 0 else [(a0, 0), (a1, 0), (a1, .17)], 'x', x-.56, x+.56, '@x'); [W.uvq.__setitem__(i, [mad(W.v[j][0]-x+k, W.v[j][1]-y+W.v[j][2]) for j in W.f[i]]) for i in range(b, len(W.f))]
MODELOS = {'Bidones': bidones, 'Depositos_1000': depositos, 'Cajones_madera': cajones, 'Palets_lona': lonas, 'Sacas': sacas, 'Bobinas_cable': cables}
SITIO = {'Bidones': (-4.4, 2.2), 'Depositos_1000': (-1.3, 2.2), 'Cajones_madera': (1.8, 2.2), 'Palets_lona': (-3.2, -2.2), 'Sacas': (0, -2.2), 'Bobinas_cable': (3.2, -2.2)}
class T: ROJO = SUCIO = INT = (0, 10); LM = 10; sw = staticmethod(lambda c: (0, 0))
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'Bultos'); ocultas = []
    for lv in (0, 1, 2):
        if lv: co.mitad()
        for n, f in MODELOS.items():
            antes = set(bpy.data.objects); root = co.nodo(n); P, W = P3(lv), P3(lv); f(P, W)
            for q, m in ((P, 'Mercancia'), (W, 'Palets')):
                if q.f: co.objeto(q, m, mat, T).parent = root
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name
            root.location.x, root.location.y = SITIO[n]
    co.guardar_blend(SAL+'/Bultos.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
