"""Vias: rectas, curvas, desvios, travesias, accionamientos, toperas y paso a nivel.
Uso: python modelo.py [nombre | Prefijo*]...   sin nombres, todo el grupo"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun'))
from kit import *; from trazado import Linea; from math import degrees, radians
G, RA, EC, XT = ANCHO/2, R_DESVIO, EJE_CARRIL, 1.30              # cara activa del carril, radio, eje del carril, media traviesa
GAR = .09                                                       # garganta: el hueco para la pestana. La real es de unos 45 mm; las ruedas de los modelos piden 87
TOP = {'Madera': -.172, 'Hormigon': -.170}; BAL = -.195; BX, BP = 2.20, 2.97       # cara alta de la traviesa, balasto, borde de arriba y pie del talud
ENT, SAL_ = 14.25, 20.25; TG = RA*tan(ALFA/2); GA = degrees(ALFA)                    # desvio: de la entrada al centro, del centro a la salida
PUNTA, TALON, TIRO = ENT-TG, 8.7, .175                             # punta de la aguja, largo de la aguja y recorrido
RAMA = SAL_/cos(ALFA)                                            # 20,374 m: del centro a la salida desviada
DESV = lambda: Linea([('recta', PUNTA), ('curva', RA, GA), ('recta', RAMA-TG)])
CARRIL = {0: [(.070, -.159), (.070, -.148), (.022, -.132), (.008, -.117), (.008, -.050), (.035, -.037), (.035, -.009), (.026, 0)], 1: [(.070, -.159), (.070, -.146), (.009, -.128), (.009, -.045), (.035, -.036), (.035, 0)], 2: [(.045, -.159), (.034, 0)]}

def carril(M, ln, o, a, b, paso=.6):
    """carril a lo largo de una linea, a o metros de su eje, entre las distancias a y b"""
    h = CARRIL[M.lv]; p = h+[(-x, z) for x, z in h[::-1]]; T = ['carril']*len(p); T[len(h)-1] = 'rodadura'; n = max(1, round((b-a)/paso)); an = []
    for i in range(n+1): d = a+(b-a)*i/n; an.append([V((*ln.lado(d, o+x), z)) for x, z in p])
    M.piel(an, T)
PASO = (.6, 1.5, 3.)
def sujecion(M, x, tipo, izq=1):
    """placa de asiento, clips o tirafondos, en el centro de la traviesa"""
    z = TOP[tipo]
    if M.lv == 2: return
    if M.lv == 1: return M.caja((x-.13, -.07, z), (x+.13, .07, z+.012), 'v_oxido', caras='xXyYZ')
    if tipo == 'Madera':
        M.caja((x-.17, -.08, z), (x+.17, .08, z+.013), 'v_oxido', caras='xXyYZ')
        for a, b in ((-.12, .045), (-.12, -.045), (.12, .045), (.12, -.045)): M.cil((x+a, b, z+.012), (x+a, b, z+.034), .017, 'v_oxido', n=6)
    else:
        M.caja((x-.075, -.09, z), (x+.075, .09, z+.010), 'v_metal', 'gomma', caras='xXyY')
        for s in (1, -1):
            M.prisma([(x+s*.075, z), (x+s*.155, z), (x+s*.155, z+.02), (x+s*.10, z+.030), (x+s*.075, z+.030)], 'y', -.075, .075, 'v_metal', 'griso'); M.tubo([(x+s*.045, -.055, z+.031), (x+s*.14, -.05, z+.040), (x+s*.14, .05, z+.040), (x+s*.045, .055, z+.031)], .009, 'v_oxido', n=3); M.cil((x+s*.105, 0, z+.02), (x+s*.105, 0, z+.062), .015, 'v_oxido', n=6)
def traviesa(M, tipo, x0, x1, carriles, sem=0):
    """traviesa cruzada en y = 0, de x0 a x1"""
    r = np.random.default_rng(sem); z = TOP[tipo]; t = float(r.uniform(.84, 1.0)); c = (t, t, t*.98)
    if M.lv == 2: w = .12 if tipo == 'Madera' else .13; M.cara([(x0, -w, z), (x1, -w, z), (x1, w, z), (x0, w, z)], 'trav_'+tipo.lower(), c)
    elif tipo == 'Madera': M.caja((x0+float(r.uniform(-.015, .015)), -.12, z-.10), (x1+float(r.uniform(-.015, .015)), .12, z), 'trav_madera', c, bis=.012, caras='xXyYZ')
    elif x1-x0 > 2.7 or M.lv == 1: M.caja((x0, -.13, z-.10), (x1, .13, z), 'trav_hormigon', c, bis=.015, caras='xXyYZ')
    else:                                                       # monobloque: mas baja y estrecha en el centro, con los asientos planos
        S = [(-1.30, .13, -.055, .115), (-1.27, .145, -.006, .11), (-1.03, .145, 0, .11), (-.68, .145, 0, .11), (-.42, .125, -.018, .095), (.42, .125, -.018, .095), (.68, .145, 0, .11), (1.03, .145, 0, .11), (1.27, .145, -.006, .11), (1.30, .13, -.055, .115)]
        M.piel([[(x, -w, z-.10), (x, -w*.98, z+h-.05), (x, -t_, z+h), (x, t_, z+h), (x, w*.98, z+h-.05), (x, w, z-.10)] for x, w, h, t_ in S], 'trav_hormigon', c)
    for x in carriles: sujecion(M, x, tipo)
def piedras(M, n, f, sem):
    """piedras sueltas encima del balasto; f(r) da el sitio (x, y, z) o None"""
    r = np.random.default_rng(sem)
    for _ in range(n if M.lv == 0 else 0):
        q = f(r)
        if q is None: continue
        a = float(r.uniform(.016, .034)); g = float(r.uniform(0, 6)); t = float(r.uniform(.72, 1.)); P = [V((q[0]+a*k*cos(g+i*1.57+float(r.uniform(-.3, .3))), q[1]+a*k*sin(g+i*1.57), q[2]+h)) for k, h in ((1, -.012), (.75, a*.75)) for i in range(4)]; c = (t, t*.97, t*.92); M.piel([P[:4], P[4:]], 'trav_hormigon', c, tapas=False); M.cara(P[4:], 'trav_hormigon', c)
def lecho(M, ys, bi, bd, ruido=.014, baja=0., sem=1):
    """cama de balasto entre los bordes bi(y) y bd(y), que son las medidas del borde de arriba; el pie sale .77 m mas"""
    e = BP-BX; r = np.random.default_rng(sem); n = 13 if M.lv == 0 else 1; k = {}
    def fila(i, y):
        a, b = bi(y), bd(y); xs = [a+(b-a)*j/n for j in range(n+1)]; fin = i in (0, len(ys)-1); h = lambda: 0 if fin or M.lv else float(r.normal())*ruido
        q = [(x, y, BAL-baja+h()) for x in xs]; return [(a-e, y, TIERRA)]+([(a-e*.45, y, BAL-.22+h()*1.5)] if M.lv == 0 else [])+q+([(b+e*.45, y, BAL-.22+h()*1.5)] if M.lv == 0 else [])+[(b+e, y, TIERRA)]
    F = [fila(i, y) for i, y in enumerate(ys)]; M.n += 1; g = M.n
    for a, b in zip(F, F[1:]):
        for j in range(len(a)-1): M.cara([a[j], a[j+1], b[j+1], b[j]], 'balasto', eje=(0, 1, 0), mundo=True, nuevo=False)
    a, b = F[0], F[-1]; q = [a[0]]+[(x, a[0][1], BAL-baja) for x in (bi(ys[0]), bd(ys[0]))]+[a[-1]]; M.poli([q[0], q[3], q[2], q[1]], 'balasto', (.6, .6, .6)); q = [b[0]]+[(x, b[0][1], BAL-baja) for x in (bi(ys[-1]), bd(ys[-1]))]+[b[-1]]; M.poli(q, 'balasto', (.6, .6, .6))
    M.poli([f[0] for f in F]+[f[-1] for f in F[::-1]], 'balasto', (.4, .4, .4), mundo=False) if len(F) < 3 else [M._cara([c[0], d[0], d[-1], c[-1]], [uv('balasto', 0, 0)]*4, 'balasto', (.4, .4, .4)) for c, d in zip(F, F[1:])]
def filas(M, L, p=(.3, 1.5, 3.)): n = max(1, round(L/p[M.lv])); return [L*i/n for i in range(n+1)]

def claro(g, M):
    """de lejos no se calculan sombras de rincon, que en caras tan grandes manchan: un tono parejo, el medio de LOD0"""
    if g.lv: g.sin_ao.add('Via'); M.c = [tuple(x*.88 for x in c) for c in M.c]
def tramo(tipo, L, linea=None, D=None):
    """via sencilla. Se dibuja recta y, si hay linea, se dobla vertice a vertice: lo mismo que hara el juego"""
    recta = Linea([('recta', L)])
    def f(g):
        M = g.pieza('Via'); lecho(M, filas(M, L), lambda y: -BX, lambda y: BX, sem=int(L*10)); n = round(L/TRAVIESA); p = L/n; sm = int(L*10)
        for i in range(n):
            with M.en((0, p*(i+.5), 0)): traviesa(M, tipo, -XT, XT, (-EC, EC), sm+i)
        for s in (1, -1): carril(M, recta, s*EC, 0, L, PASO[M.lv])
        def sitio(r):
            x, y = float(r.uniform(-2.3, 2.3)), float(r.uniform(.05, L-.05)); d = abs((y/p) % 1-.5)*p
            if abs(abs(x)-EC) < .10 or (abs(x) < 1.33 and d < .15 and r.random() > .04): return None
            return x, y, (TOP[tipo] if abs(x) < 1.3 and d < .15 else BAL-(max(0, abs(x)-BX)*.8))
        piedras(M, int(26*L), sitio, sm)
        claro(g, M)
        if linea: M.v = [V((*linea.lado(v.y, v.x), v.z)) for v in M.v]
        else: g.vecinos = [Matrix.Translation((0, L, 0)), Matrix.Translation((0, -L, 0))]
        g.nodo('Via_A', (0, 0, 0), 180); x, y, a = (linea or recta).en(L); g.nodo('Via_B', (x, y, 0), degrees(a))
    return f

# ================= APARATOS DE VIA =================
def franja(p, d, a, b, y0=-80., y1=80.):
    """rectangulo largo a la derecha de una recta (punto p, rumbo d), entre a y b metros"""
    from shapely.geometry import Polygon; u, n = (sin(d), cos(d)), (cos(d), -sin(d)); return Polygon([(p[0]+u[0]*t+n[0]*o, p[1]+u[1]*t+n[1]*o) for t, o in ((y0, a), (y1, a), (y1, b), (y0, b))])
def cruce(M, A, sa, B, sb, y0, y1, punta=None):
    """corazon de cruzamiento: las cabezas de dos carriles que se cruzan, con sus gargantas abiertas y sus patas de liebre. A y B: (punto, rumbo); sa, sb: carril derecho (1) o izquierdo (-1). punta: relleno macizo de la punta"""
    from shapely.geometry import box; from shapely.ops import unary_union, triangulate
    W = box(-9, y0, 9, y1); W2 = box(-9, y0+.35, 9, y1-.35); K = .07; F = lambda L, s, a, b: franja(*L, *sorted((s*a, s*b)))
    cab = [F(A, sa, G, G+K) & W, F(B, sb, G, G+K) & W, F(A, sa, G-GAR-K, G-GAR) & W2, F(B, sb, G-GAR-K, G-GAR) & W2]
    if punta: cab.append(punta)
    r = unary_union(cab)-F(A, sa, G-GAR, G)-F(B, sb, G-GAR, G)
    macizo(M, r)
def macizo(M, r, z0=-.155, z1=0, trozo=None):
    """acero de una pieza con la planta que tenga r. Si llega arriba del todo, es superficie de rodadura. trozo: lo mas largo que puede ser un lado, si luego se va a doblar"""
    for q in (r.geoms if hasattr(r, 'geoms') else [r]):
        q = q.simplify(.002)
        if q.area < .004: continue
        if trozo: q = q.segmentize(trozo)
        p = list(q.exterior.coords)[:-1]; hs = [list(h.coords)[:-1] for h in q.interiors]; p = p if q.exterior.is_ccw else p[::-1]; H = alto('rodadura'); M.n += 1
        L = [[V((*a, z1)) for a in p]]+[[V((*a, z1)) for a in h] for h in hs]; t = [a for l in L for a in l]
        for f in geometry.tessellate_polygon(L):
            f = [t[i] for i in f]; f = f if (f[1]-f[0]).cross(f[2]-f[0]).z > 0 else f[::-1]; M._cara(f, [uv('rodadura', a.y, H/2+max(-.02, min(.02, (a.x-f[0].x)*.1))) for a in f], 'rodadura', None) if z1 == 0 else M.cara(f, 'carril', nuevo=False)
        for l in [p]+hs:
            ccw = sum(l[i-1][0]*l[i][1]-l[i][0]*l[i-1][1] for i in range(len(l))) > 0; l = l if ccw == (l is p) else l[::-1]
            for i in range(len(l)): a, b = l[i-1], l[i]; M.cara([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], 'carril')
def contracarril(M, ln, s, a, b):
    """carril guia por dentro del carril s (1 derecho, -1 izquierdo), con los extremos abiertos"""
    p = [(a, .06), (a+.5, 0), (b-.5, 0), (b, .06)]; M.piel([[V((*ln.lado(d, s*(G-GAR-e-w)), z)) for w, z in ((0, .012), (.065, .012), (.065, -.15), (0, -.15))] for d, e in p], ['rodadura', 'carril', 'carril', 'carril'])
    for i in range(int((b-a)/.6)) if M.lv == 0 else ():
        d = a+.5+.6*i; x, y = ln.lado(d, s*(G-GAR-.075)); M.caja((x-.04 if s > 0 else x-.03, y-.05, -.16), (x+.03 if s > 0 else x+.04, y+.05, -.06), 'v_oxido')
def desvio(tipo, espejo):
    R, D = Linea([('recta', ENT+SAL_)]), DESV(); L = ENT+SAL_
    # punto donde se cruzan la cara activa derecha de la directa y la izquierda de la desviada
    c, s_ = cos(ALFA), sin(ALFA); yf = ENT+(G+G*c)/tan(ALFA)+G*s_; XR = lambda y, o: next_x(D, y, o)
    def f(g):
        g.esp = espejo; M = g.pieza('Via'); lv = M.lv; n = 58; p = L/n
        lecho(M, filas(M, L, (.6, 3., 6.)), lambda y: -BX, lambda y: max(BX, XR(y, 0)+BX), baja=.006, sem=3)
        a0 = PUNTA+TALON
        for i in range(n):
            y = p*(i+.5); xd = XR(y, 0); x1 = max(XT, round((xd+XT)/.2+.49)*.2 if xd > .02 else XT); x0 = -XT
            if abs(y-PUNTA-.45) < .62: x0 = -2.75                                     # las dos traviesas que llevan el accionamiento
            if y > L-.7: x1 = xd+XT-.05
            c = [-EC, XR(y, EC)]+([EC, XR(y, -EC)] if a0 < y and not yf-1.3 < y < yf+1.7 else [])
            with M.en((0, y, 0)):
                traviesa(M, tipo, x0, x1, c, 900+i)
                if lv < 2 and yf-1.3 < y < yf+1.7: M.caja((G-.30, -.08, TOP[tipo]), (XR(y, -G)+.30, .08, TOP[tipo]+.014), 'v_oxido', caras='xXyYZ')
                if lv == 0 and PUNTA < y < a0: [M.caja((min(x, x-q*.34), -.07, TOP[tipo]), (max(x, x-q*.34), .07, TOP[tipo]+.016), 'v_metal', 'griso', caras='xXyYZ') for x, q in ((-G, -1), (XR(y, G), 1))]       # resbaladeras
        q = PASO[lv]; carril(M, R, -EC, 0, L, q*2 if lv else q); carril(M, D, EC, 0, D.L, q); carril(M, R, EC, a0, yf-1.2, q); carril(M, R, EC, yf+1.6, L, q)
        db = lambda y: next_d(D, y, -EC); carril(M, D, -EC, PUNTA+TALON, db(yf-1.2), q); carril(M, D, -EC, db(yf+1.6), D.L, q)
        if lv < 2:
            from shapely.geometry import Polygon; y1 = yf+1.3; cruce(M, ((0, 0), 0), 1, ((0, ENT), ALFA), -1, yf-1.2, yf+1.6, Polygon([(G, yf), (G, y1), (XR(y1, -G), y1)])); contracarril(M, R, -1, yf-2.4, yf+1.6); contracarril(M, D, 1, next_d(D, yf-2.4, EC), next_d(D, yf+1.6, EC))
        else: carril(M, R, EC, yf-1.2, yf+1.6, 3); carril(M, D, -EC, db(yf-1.2), db(yf+1.6), 3)
        # agujas: cada una sigue la cara activa de su via; el lomo se apoya en la contraaguja y se afila hacia la punta
        ang = degrees(math.asin(TIRO/TALON))
        for nom, ln, s in (('Aguja_der', R, 1), ('Aguja_izq', D, -1)):
            A = g.pieza(nom, (*ln.lado(PUNTA+TALON, s*EC), -.05)); an = []; ds = [0, 1.2, 2.4, 3.3, 4.1, 5., 6., 7.3, TALON] if lv == 0 else [0, 2.4, 4.1, 6., TALON] if lv == 1 else [0, 4.1, TALON]
            for d in ds: w = max(min(.045, max(.004, RA-math.sqrt(RA*RA-d*d))), .045+.025*(d-6)/(TALON-6)); z = -.014*max(0, 1-d/3); an.append([V((*ln.lado(PUNTA+d, s*(G+o)), h)) for o, h in ((0, z), (w, z), (w, -.05), (w*.65, -.055), (w*.65, -.145), (w*.3, -.145), (w*.3, -.055), (0, -.05))])
            A.piel(an, ['rodadura']+['carril']*7)
            if lv == 0:
                for d in (.35, 1.4, 2.6): x, y = ln.lado(PUNTA+d, s*G); A.caja((x-.03-(.06 if s > 0 else 0), y-.04, -.13), (x+.03+(0 if s > 0 else .06), y+.04, -.075), 'v_oxido')
            if s < 0: o = V((*ln.lado(PUNTA+TALON, s*EC), 0)); m = Matrix.Translation(o) @ Matrix.Rotation(radians(ang), 4, 'Z') @ Matrix.Translation(-o); A.v = [m @ v for v in A.v]           # en reposo, via directa: la izquierda esta abierta
            g.gira(nom, 'Agujas_cambiar', 'z', [(0, 0), (1.5, -ang)])
        T = g.pieza('Tirante', (0, PUNTA+.45, -.12)); y = PUNTA+.45
        if lv < 2: T.viga((-2.0, y, -.125), (G+.02, y, -.125), .045, .03, 'v_oxido'); T.viga((-G+.10, y+.42, -.125), (G+.02, y+.42, -.125), .04, .025, 'v_oxido')
        g.mueve('Tirante', 'Agujas_cambiar', [(0, (0, 0, 0)), (1.5, (-TIRO, 0, 0))])
        claro(g, M); g.nodo('Via_A', (0, 0, 0), 180); g.nodo('Via_B', (0, L, 0), 0); x, y, a = D.en(D.L); g.nodo('Via_C', (x, y, 0), degrees(a)); g.nodo('Accionamiento', (-2.35, PUNTA+.45, TOP[tipo]), 0)
        piedras(M, 700, lambda r: (lambda x, y: None if min(abs(x+EC), abs(x-XR(y, EC)), abs(x-EC), abs(x-XR(y, -EC))) < .13 or abs((y/p) % 1-.5)*p < .16 else (x, y, BAL-.006))(float(r.uniform(-2.1, 2.1+XR(5, 0))), float(r.uniform(.1, L-.1))), 5)
    return f
def next_d(D, y, o):                                             # distancia sobre la linea donde el punto desplazado o metros queda a la altura y
    a, b = 0., D.L+3
    for _ in range(40): m = (a+b)/2; a, b = (m, b) if D.lado(m, o)[1] < y else (a, m)
    return a
def next_x(D, y, o): return D.lado(next_d(D, y, o), o)[0]
CT = SAL_                                                        # la travesia va de -CT a +CT
def travesia(tipo, espejo):
    L = 2*CT; R = Linea([('recta', L)]); dx = CT*tan(ALFA); D = Linea([('recta', 2*RAMA)], -dx, 0, ALFA); xd = lambda y: (y-CT)*tan(ALFA)
    c, s_ = cos(ALFA), sin(ALFA); ya = (G+G*c)/tan(ALFA)+G*s_; yo = (G-G*c)/tan(ALFA)-G*s_   # del centro al corazon agudo y al obtuso
    def f(g):
        g.esp = espejo; M = g.pieza('Via'); lv = M.lv; n = 68; p = L/n; lecho(M, filas(M, L, (.6, 3., 6.)), lambda y: min(0, xd(y))-BX, lambda y: max(0, xd(y))+BX, baja=.006, sem=4); q = PASO[lv]
        for i in range(n):
            y = p*(i+.5); e = xd(y); r = [-EC, EC, e-EC/c, e+EC/c]; v = lambda s: abs(y-CT-s*ya) < 1.9 or abs(y-CT) < 2.8
            with M.en((0, y, 0)):
                traviesa(M, tipo, min(0, e)-XT, max(0, e)+XT, [x for x, s in zip(r, (-1, 1, 1, -1)) if not v(s)], 700+i)
                if lv < 2:
                    for s in (1, -1):
                        if abs(y-CT-s*ya) < 1.9 or abs(y-CT) < 2.8: x = s*G; M.caja((min(x, x+s*abs(e))-.25, -.08, TOP[tipo]), (max(x, x+s*abs(e))+.25 if abs(y-CT) > 2.8 else x+.25, .08, TOP[tipo]+.014), 'v_oxido', caras='xXyYZ')
        W = (1.6, 1.2, 2.6)                                        # medias ventanas: detras y delante del corazon agudo, y el obtuso
        dd = lambda y, o: (y+o*s_)/c
        for s in (1, -1):
            f_ = CT+s*ya; co = CT; aa = sorted((f_+s*W[0], f_-s*W[1])); lim = [0, *sorted([aa[0], aa[1], co-W[2], co+W[2]]), L]
            for a, b in ((lim[0], lim[1]), (lim[2], lim[3]), (lim[4], lim[5])): carril(M, R, s*EC, a, b, q); o = -s*EC; carril(M, D, o, max(0, dd(a, o)) if a > 0 else 0, dd(b, o) if b < L else D.L, q)
            if lv < 2:
                from shapely.geometry import Polygon; y1 = f_+s*1.3; cruce(M, ((0, 0), 0), s, ((0, CT), ALFA), -s, *aa, Polygon([(s*G, f_), (s*G, y1), (xd(y1)-s*G/c, y1)])); cruce(M, ((0, 0), 0), s, ((0, CT), ALFA), s, co-W[2], co+W[2])
                contracarril(M, R, -s, f_-2., f_+2.); contracarril(M, D, s, dd(f_-2, 0), dd(f_+2, 0))
            else: [(carril(M, R, s*EC, a, b, 6), carril(M, D, -s*EC, dd(a, 0), dd(b, 0), 6)) for a, b in (aa, (co-W[2], co+W[2]))]
        piedras(M, 700, lambda r: (lambda x, y: None if min(abs(abs(x)-EC), abs(abs(x-xd(y))-EC)) < .13 or abs((y/p) % 1-.5)*p < .16 else (x, y, BAL-.006))(float(r.uniform(-1.6, 1.6)), float(r.uniform(.1, L-.1))), 6)
        claro(g, M); g.nodo('Via_A', (0, 0, 0), 180); g.nodo('Via_B', (0, L, 0), 0); g.nodo('Via_C', (-dx, 0, 0), 180+GA); g.nodo('Via_D', (dx, L, 0), GA)
    return f

MEDIA = 2.25                                                     # hasta donde llega un cruce: media separacion entre vias, medida desde la otra
def oblicuo(gr):
    """dos vias que se cruzan con un angulo grande. El origen es el punto de corte y A va por el eje y; B, girada gr grados a la derecha. El juego lo ajusta a otros angulos y a las curvas (contrato, Cruces): por eso cada cosa se
    dibuja a su distancia de los dos ejes, y las puntas de los carriles quedan a MEDIA de la otra via, para que casen dos cruces seguidos en vias paralelas"""
    from shapely.geometry import box; from shapely.ops import unary_union
    w = radians(gr); c, s_ = cos(w), sin(w); H = MEDIA/s_; A = Linea([('recta', 2*H)], 0, -H, 0); B = Linea([('recta', 2*H)], -H*s_, -H*c, w); O = (((0, 0), 0), ((0, 0), w))
    y1, y2 = EC*(c-1)/s_, EC*(c+1)/s_                          # el carril derecho de A corta a los dos de B en y1 e y2; el izquierdo, en -y2 y -y1. Los de B, al reves
    tira = lambda L, a, b, y0, y3: franja(*L, *sorted((a, b)), y0, y3); K = .07; U = []
    for L, g in zip(O, (1, -1)):
        for s in (1, -1):
            a, b = (y1, y2) if s*g > 0 else (-y2, -y1); U.append(tira(L, s*G, s*(G+K), a-.35, b+.35)); a, b = a-.42, b+.42; U.append(tira(L, s*(G-GAR), s*(G-GAR-K), a, b))
            for e, d in ((a, -.45), (b, .45)):                 # las puntas de los contracarriles se abren
                from shapely.geometry import Polygon; q = tira(L, s*(G-GAR), s*(G-GAR-K), e, e+d); x = list(q.exterior.coords)[:-1]; n = (cos(L[1])*-s*.06, sin(L[1])*s*.06); U.append(Polygon([(px+(n[0] if i in (1, 2) else 0), py+(n[1] if i in (1, 2) else 0)) for i, (px, py) in enumerate(x)]))
    U = unary_union(U)-unary_union([tira(L, s*(G-GAR), s*G, -9, 9) for L in O for s in (1, -1)])
    def f(g):
        M = g.pieza('Via'); lv = M.lv; q = PASO[lv]; ys = filas(M, 2*H, (.3, 1.5, 3.))
        with M.en((0, -H, 0)): lecho(M, ys, lambda y: -BX, lambda y: BX, .01, .004, sem=11)
        with M.en((-H*s_, -H*c, 0), -gr): lecho(M, ys, lambda y: -BX, lambda y: BX, .01, .009, sem=12)
        n = round(2*H/TRAVIESA); p = 2*H/n; s0 = (1.4+1.3*c)/s_+.12       # a partir de s0 cabe una traviesa de B sin pisar las de A
        def derecha(y):                                         # hasta donde llega una traviesa de A: si puede, tambien debajo del carril de B que se aleja
            x, tope = (EC+y*s_)/c+.3 if c > .3 else 9, (s0-.36-abs(y)*c)/s_; return x if XT < x < tope else XT
        for i in range(n):
            y = p*(i+.5)-H; a, b = -derecha(-y), derecha(y); en = lambda x: U.distance(box(x-.02, y-.02, x+.02, y+.02)) > .12
            with M.en((0, y, 0)): traviesa(M, 'Madera', a, b, [x for x in (-EC, EC) if en(x)]+[x for x in ((o+y*s_)/c for o in (-EC, EC)) if c > .3 and a+.2 < x < b-.2 and en(x) and min(abs(x-EC), abs(x+EC)) > .4], 900+i)
            if lv < 2:                                          # placas debajo del acero macizo
                r = U.buffer(.05).intersection(box(a+.05, y-.08, b-.05, y+.08)); iv = sorted(k.bounds[::2] for k in (r.geoms if hasattr(r, 'geoms') else [r]) if not k.is_empty); j = []
                for k in iv:
                    if j and k[0] < j[-1][1]+.12: j[-1][1] = max(j[-1][1], k[1])
                    else: j.append([*k])
                for x0, x1 in j: M.caja((x0, y-.08, TOP['Madera']), (x1, y+.08, TOP['Madera']+.014), 'v_oxido', caras='xXyYZ')
        for i in range(n):
            y = p*(i+.5)-H
            if abs(y) > s0:                                     # las de B, donde caben
                with M.en((y*s_, y*c, 0), -gr): traviesa(M, 'Madera', -XT, XT, (-EC, EC), 950+i)
        for L, k in ((A, 1), (B, -1)):
            for s in (1, -1):
                a, b = (y1, y2) if s*k > 0 else (-y2, -y1)
                if lv == 2: carril(M, L, s*EC, 0, 2*H, q)
                else: carril(M, L, s*EC, 0, H+a-.33, q); carril(M, L, s*EC, H+b+.33, 2*H, q)
        if lv < 2: macizo(M, U, trozo=(.6, 1.5)[lv])
        if lv == 0: macizo(M, U.buffer(.032, join_style=2).simplify(.004), -.159, -.146, .6)
        def sitio(r):
            x, y = float(r.uniform(-H-1, H+1)), float(r.uniform(-H, H)); b = x*c-y*s_; t = x*s_+y*c
            if min(abs(x), abs(b)) > 2.1 or abs(t) > H and abs(x) > 2.1 or min(abs(abs(x)-EC), abs(abs(b)-EC)) < .13 or abs(((y+H)/p) % 1-.5)*p < .17 and x < 2.9 or U.distance(box(x, y, x+.01, y+.01)) < .06: return None
            return x, y, BAL-.006
        piedras(M, int(330*H), sitio, 21); claro(g, M)
        for i, L, y, a in (('A', A, 0, 180), ('B', A, 2*H, 0), ('C', B, 0, 180+gr), ('D', B, 2*H, gr)): g.nodo('Via_'+i, (*L.lado(y, 0), 0), a)
    return f

# ================= ACCIONAMIENTOS =================
def base_acc(M):
    M.caja((-.42, -.42, 0), (.40, -.18, .02), 'v_metal', 'griso'); M.caja((-.42, .18, 0), (.40, .42, .02), 'v_metal', 'griso')
def palanca(g):
    """palanca de contrapeso con su marmita. Se coloca sobre el nodo Accionamiento del desvio"""
    M = g.pieza('Base'); d = M.lv < 2; base_acc(M); M.torno((0, 0, .0), (0, 0, 1), [(.21, 0), (.21, .13), (.17, .20), (.09, .23), (.09, .26), (0, .27)], 'v_metal', 'negro', n=18); M.viga((-.35, 0, .05), (.40, 0, .05), .16, .05, 'v_metal', 'griso')
    if d: M.viga((.15, 0, .045), (.42, 0, .045), .05, .03, 'v_oxido'); [M.tornillo((x, y, .02), (0, 0, 1)) for x in (-.35, .33) for y in (-.3, .3)]; M.caja((-.05, -.27, .10), (.05, -.19, .32), 'v_metal', 'griso'); M.caja((-.05, .19, .10), (.05, .27, .32), 'v_metal', 'griso')
    P = g.pieza('Palanca', (0, 0, .27)); a = math.radians(38); D = V((sin(a), 0, cos(a))); o = V((0, 0, .27)); P.cil(o-V((0, .29, 0)), o+V((0, .29, 0)), .025, 'v_oxido', n=8); P.viga(o-D*.05, o+D*1.05, .035, .02, 'v_metal', 'blanco', (0, 1, 0)); P.cil(o+D*1.0, o+D*1.18, .018, 'v_metal', 'negro', n=8)
    C = o+D*.62; P.cil(C-V((0, .075, 0)), C+V((0, .075, 0)), .15, 'v_metal', 'blanco', n=20); P.caja((C.x-.15, -.076, C.z-.012), (C.x+.15, .076, C.z+.012), 'v_metal', 'negro') if d else None
    g.gira('Palanca', 'Cambiar', 'y', [(0, 0), (1.0, -76)])
def motor(g):
    """motor electrico de aguja con su caja, tapa y timoneria"""
    M = g.pieza('Base'); base_acc(M); M.caja((-.38, -.36, .02), (.22, .36, .26), 'v_metal', 'gris', bis=.02); M.caja((-.40, -.38, .26), (.24, .38, .30), 'v_metal', 'grisc', bis=.012); M.cil((-.08, .36, .15), (-.08, .56, .15), .09, 'v_metal', 'gris', n=14)
    if M.lv < 2: M.caja((.20, -.09, .03), (.30, .09, .12), 'v_metal', 'griso'); M.tubo([(-.30, -.36, .12), (-.30, -.50, .12), (-.30, -.60, -.02)], .022, 'v_metal', 'negro', 7, codo=.08); [M.tornillo((x, y, .30), (0, 0, 1)) for x in (-.34, .18) for y in (-.32, .32)]; M.caja((-.12, -.10, .30), (.0, .10, .315), 'v_metal', 'amarillo')
    B = g.pieza('Barra', (0, 0, .05)); B.viga((.12, 0, .05), (.42, 0, .05), .05, .03, 'v_oxido'); g.mueve('Barra', 'Cambiar', [(0, (0, 0, 0)), (1.5, (-TIRO, 0, 0))])

# ================= FINAL DE VIA =================
def topera_carril(g):
    """topera de carriles doblados con traviesa de madera. Origen en el eje, en el plano que tocan los topes"""
    M = g.pieza('Topera'); d = M.lv < 2; zt = 1.03
    for s in (1, -1):
        x = s*.80; M.perfil((x, .34, -.13), (x, .34, 1.30), .12, .10, 'oxido', arriba=(0, 1, 0), e=.02); M.perfil((x, .36, 1.18), (x, 2.35, -.13), .12, .10, 'oxido', arriba=(1, 0, 0), e=.02); M.perfil((x, .20, -.10), (x, 2.5, -.10), .10, .12, 'oxido', e=.02)
        if d: M.caja((x-.10, .24, -.17), (x+.10, 2.45, -.15), 'oxido')
        M.torno((s*.975, .16, zt), (0, -1, 0), [(.10, 0), (.10, .09), (.21, .10), (.22, .13), (.20, .16)], 'metal', 'negro', n=20)
    M.caja((-1.35, .16, zt-.17), (1.35, .30, zt+.17), 'madera', 'rojo', bis=.015); M.rot([(-.55, .155, zt-.14), (.55, .155, zt-.14), (.55, .155, zt+.14), (-.55, .155, zt+.14)], 'caballete'); M.perfil((-.8, 1.35, .53), (.8, 1.35, .53), .10, .08, 'oxido')
    if d: M.perfil((-.8, 2.30, -.08), (.8, 2.30, -.08), .10, .08, 'oxido'); [M.tornillo((s*.80+k*.03, .16, zt+q), (0, -1, 0), .02, .03) for s in (1, -1) for k in (-1, 1) for q in (-.1, .1)]
    g.nodo('Via_A', (0, 0, 0), 180)
def topera_hormigon(g):
    """macizo de hormigon con dos topes, como los de los finales de anden"""
    M = g.pieza('Topera'); zt = 1.03; M.prisma([(.45, TIERRA), (2.4, TIERRA), (2.4, .55), (1.5, 1.45), (.45, 1.45)], 'x', -1.45, 1.45, 'hormigon'); M.caja((-1.47, .42, 1.45), (1.47, 1.52, 1.51), 'hormigon'); M.rot([(-1.2, .447, .36), (1.2, .447, .36), (1.2, .447, .62), (-1.2, .447, .62)], 'franjas')
    for s in (1, -1): M.torno((s*.975, .45, zt), (0, -1, 0), [(.19, 0), (.19, .05), (.12, .06), (.12, .32), (.215, .33), (.22, .39), (.20, .45)] if M.lv < 2 else [(.13, 0), (.21, .45)], 'metal', 'griso', n=20)
    L = g.pieza('Foco_rojo'); L.torno((0, .45, 1.25), (0, -1, 0), [(.07, 0), (.07, .03), (.0, .045)], 'M_Foco_rojo', n=14); g.nodo('Via_A', (0, 0, 0), 180)
def final_nave(g):
    """calzos fijos de fin de via, para dentro de una nave. Origen donde tocan las ruedas de 1 m, a la altura del carril"""
    M = g.pieza('Topera')
    for s in (1, -1):
        x = s*EC; M.prisma([(.10, .015), (1.05, .015), (.70, .42), (.44, .42), (.24, .20)], 'x', x-.05, x+.05, 'metal', 'amarillo'); M.caja((x-.10, .08, 0), (x+.10, 1.1, .018), 'metal', 'amarillo')
        if M.lv < 2: [M.caja((x+a-.02, y-.05, -.05), (x+a+.02, y+.05, .03), 'metal', 'griso') for a in (-.06, .06) for y in (.25, .85)]
    g.nodo('Via_A', (0, 0, 0), 180)

# ================= PASO A NIVEL =================
def tablero(g):
    """piso de un paso a nivel para una via y una calzada de 6 m; se pone encima de un modulo de via de 6 m y casa con el de la via de al lado"""
    M = g.pieza('Tablero'); h = -.004; a = G-GAR; b = EC+.05
    M.caja((-a, .15, -.15), (a, 5.85, h), 'v_asfalto', mundo=True, eje=(0, 1, 0))
    for s in (1, -1): M.prisma([(s*b, -.15), (s*(b+.12), TIERRA), (s*ENTREVIA/2, TIERRA), (s*ENTREVIA/2, h), (s*b, h)], 'y', .15, 5.85, 'v_asfalto'); [M.caja((s*x-.05, .15, h), (s*x+.05, 5.85, h+.003), 'v_metal', 'grisc', caras='Z') for x in ((a-.05, b+.05) if M.lv < 2 else ())]
def rampa(g):
    """acceso de la calzada: 9 m que bajan de la altura del carril al terreno. Origen en el borde del tablero; corre hacia +y"""
    M = g.pieza('Rampa'); n = 6 if M.lv < 2 else 2; ys = [9*i/n for i in range(n+1)]; f = lambda x, y: -.004+(TIERRA+.03)*(lambda t: t*t*(3-2*t))(y/9); M.suelo([-3, 0, 3] if M.lv < 2 else [-3, 3], ys, f, 'v_asfalto')
    for s in (1, -1):
        for a, b in zip(ys, ys[1:]): q = [(s*3, a, TIERRA), (s*3, b, TIERRA), (s*3, b, f(0, b)), (s*3, a, f(0, a))]; M.cara(q if s > 0 else q[::-1], 'v_asfalto'); M.cara([(s*2.9-.06, a, f(0, a)+.004), (s*2.9+.06, a, f(0, a)+.004), (s*2.9+.06, b, f(0, b)+.004), (s*2.9-.06, b, f(0, b)+.004)], 'v_metal', 'blanco') if M.lv < 2 else None
    M.cara([(-3, 0, TIERRA), (3, 0, TIERRA), (3, 0, -.004), (-3, 0, -.004)], 'v_asfalto'); M.cara([(3, 9, TIERRA), (-3, 9, TIERRA), (-3, 9, f(0, 9)), (3, 9, f(0, 9))], 'v_asfalto'); M.cara([(-3, 9, TIERRA), (3, 9, TIERRA), (3, 0, TIERRA), (-3, 0, TIERRA)], 'v_asfalto')
    if M.lv < 2: y = 4.4; M.caja((-2.8, y, f(0, y)-.05), (-.1, y+.4, f(0, y)+.004), 'v_metal', 'blanco', caras='Z')
def barrera(L):
    def f(g):
        """barrera con su cruz de San Andres y luces. Origen al pie, a la altura de la calzada; se mira desde -y, como el conductor que llega, y la pluma cruza hacia su izquierda"""
        g.esp = True; M = g.pieza('Poste'); d = M.lv < 2; M.caja((-.35, -.30, -.72), (.35, .75, .04), 'hormigon'); M.caja((-.20, .22, .04), (.20, .62, 1.18), 'metal', 'grisc', bis=.02); M.caja((-.23, .19, 1.18), (.23, .65, 1.22), 'metal', 'gris', bis=.01)
        M.cil((0, -.05, .04), (0, -.05, 3.35), .055, 'metal', 'grisc', n=10); c = V((0, -.13, 2.95))
        for s in (1, -1):
            u = V((cos(.6), 0, s*sin(.6))); w = V((-u.z, 0, u.x))*.075; q = c+V((0, -.012*(s+1), 0)); M.rot([q-u*.6-w, q+u*.6-w, q+u*.6+w, q-u*.6+w], 'cruz_andres'); M.cara([q-u*.6-w+V((0, .008, 0)), q-u*.6+w+V((0, .008, 0)), q+u*.6+w+V((0, .008, 0)), q+u*.6-w+V((0, .008, 0))], 'metal', 'gris')
        M.caja((-.42, -.12, 2.02), (.42, -.07, 2.42), 'metal', 'negro'); M.viga((0, -.05, 2.5), (0, -.13, 2.95), .04, .04, 'metal', 'gris')
        for i, s in enumerate((-1, 1)):
            if d: M.torno((s*.22, -.12, 2.22), (0, -1, 0), [(.12, 0), (.12, .16)], 'metal', 'negro', n=14, tapas=False); M.torno((s*.22, -.28, 2.22), (0, 1, 0), [(.112, 0), (.112, .16)], 'metal', 'negro', n=14, tapas=False)
            F = g.pieza(f'Foco_rojo_{i+1}'); F.torno((s*.22, -.12, 2.22), (0, -1, 0), [(.105, 0), (.09, .02), (0, .035)], 'M_Foco_rojo', n=16)
        B = g.pieza('Barrera', (0, .42, 1.0)); B.viga((-.9, .12, 1.0), (.35, .12, 1.0), .05, .10, 'metal', 'griso'); B.viga((-.9, .72, 1.0), (.35, .72, 1.0), .05, .10, 'metal', 'griso'); B.caja((-1.15, .05, .82), (-.75, .79, 1.12), 'metal', 'griso', bis=.02); B.viga((.35, .10, 1.0), (.35, .74, 1.0), .06, .12, 'metal', 'griso'); B.cil((0, .10, 1.0), (0, .74, 1.0), .04, 'metal', 'negro', n=10)
        n = 9; e = (L-.35)/n
        for i in range(n): B.viga((.35+e*i, .42, 1.0), (.35+e*(i+1), .42, 1.0), .05, .11-.004*i, 'metal', 'rojo' if i % 2 else 'blanco')
        g.gira('Barrera', 'Barrera_subir', 'y', [(0, 0), (6., -84)])
        F = g.pieza('Foco_rojo_3', (L-.1, .42, 1.09), 'Barrera'); F.cil((L-.1, .42, 1.05), (L-.1, .42, 1.13), .04, 'M_Foco_rojo', n=10)
    return f

# ================= FICHAS =================
def con(i, x, y, a): return {'id': i, 'posicion_m': [round(x, 4), 0, round(y, 4)], 'giro_grados': round(a, 4)}
def fv(nombre, tipo, L, lineas, cons, notas='', **k): return {'nombre': nombre, 'tipo': tipo, **k, 'conexiones': cons, 'lineas': lineas, 'notas': notas}
def ln(i, a, b, L): return {'id': i, 'de': a, 'a': b, 'largo_m': round(L.L, 4), 'tramos': L.def_}
MODELOS = {}; NT = {'Madera': 'traviesa de madera', 'Hormigon': 'traviesa de hormigón'}
for t in ('Madera', 'Hormigon'):
    for L, s in ((6., '6'), (1.2, '1_2')):
        R = Linea([('recta', L)]); MODELOS[f'Via_{t}_{s}'] = (tramo(t, L), fv(f'Vía recta de {str(L).replace(".", ",")} m, {NT[t]}', 'via', L, [ln('via', 'A', 'B', R)], [con('A', 0, 0, 180), con('B', 0, L, 0)], 'Módulo que se repite y se dobla a lo largo de cualquier línea. Se puede estirar hasta un 7 %.', traviesa=t.lower(), traviesas=round(L/TRAVIESA), doblable=True))
    for sg, l, n in ((1, 'D', 'derecha'), (-1, 'I', 'izquierda')):
        C = Linea([('curva', RA, sg*GA)]); x, y, a = C.en(C.L); MODELOS[f'Curva_{t}_R190_{l}'] = (tramo(t, C.L, C), fv(f'Curva a la {n} de radio 190 m, {NT[t]}', 'curva', C.L, [ln('via', 'A', 'B', C)], [con('A', 0, 0, 180), con('B', x, y, degrees(a))], 'Deshace el giro de un desvío: después de ella la vía vuelve a ser paralela.', traviesa=t.lower()))
        D = Linea([('recta', PUNTA), ('curva', RA, sg*GA), ('recta', RAMA-TG)]); R = Linea([('recta', ENT+SAL_)]); x, y, a = D.en(D.L)
        MODELOS[f'Desvio_{t}_{l}'] = (desvio(t, sg < 0), fv(f'Desvío a la {n}, {NT[t]}', 'desvio', R.L, [ln('directa', 'A', 'B', R), ln('desviada', 'A', 'C', D)], [con('A', 0, 0, 180), con('B', 0, R.L, 0), con('C', x, y, degrees(a))], 'En reposo está para la vía directa. La animación Agujas_cambiar lo pone para la desviada; al revés, lo devuelve. Radio y tangente, como los desvíos normales de estación; el reparto de longitudes está elegido para que las piezas cierren entre sí. La garganta de 90 mm es mayor que la real porque las ruedas de los modelos la necesitan.', traviesa=t.lower(), radio_m=RA, tangente='1:9', velocidad_max_desviada_kmh=40, accionamiento={'posicion_m': [round(-sg*2.35, 3), TOP[t], round(PUNTA+.45, 3)], 'espejo': sg < 0}, animaciones={'Agujas_cambiar': 1.5}))
        a2 = CT*tan(ALFA); T = Linea([('recta', 2*RAMA)], -sg*a2, 0, sg*ALFA); MODELOS[f'Travesia_{t}_{l}'] = (travesia(t, sg < 0), fv(f'Travesía 1:9 hacia la {n}, {NT[t]}', 'travesia', 2*CT, [ln('recta', 'A', 'B', Linea([('recta', 2*CT)])), ln('diagonal', 'C', 'D', T)], [con('A', 0, 0, 180), con('B', 0, 2*CT, 0), con('C', -sg*a2, 0, 180+sg*GA), con('D', sg*a2, 2*CT, sg*GA)], 'Dos vías que se cruzan sin poder pasar de una a otra. No tiene piezas móviles.', traviesa=t.lower(), tangente='1:9'))
for gr in (30, 45, 60, 80):
    H = MEDIA/sin(radians(gr)); A = Linea([('recta', 2*H)], 0, -H, 0); B = Linea([('recta', 2*H)], -H*sin(radians(gr)), -H*cos(radians(gr)), radians(gr)); MODELOS[f'Cruce_{gr}'] = (oblicuo(gr), fv(f'Cruce de dos vías a {gr} grados', 'cruce', 2*H, [ln('una', 'A', 'B', A), ln('otra', 'C', 'D', B)],
        [con('A', 0, -H, 180), con('B', 0, H, 0), con('C', *B.lado(0, 0), 180+gr), con('D', *B.lado(2*H, 0), gr)], 'El origen es el punto donde se cortan. Se ajusta a cualquier ángulo parecido y a vías en curva: cada vértice conserva su distancia al eje de las dos vías. No tiene piezas móviles.', traviesa='madera', angulo_grados=gr, hasta_la_otra_via_m=MEDIA))
MODELOS |= {
 'Palanca_Marmita': (palanca, {'nombre': 'Palanca de contrapeso con marmita', 'tipo': 'accionamiento', 'animaciones': {'Cambiar': 1.0}, 'notas': 'Se cuelga del nodo Accionamiento de un desvío. En uno a la izquierda se coloca girada 180°. Medidas supuestas.'}),
 'Motor_Aguja': (motor, {'nombre': 'Motor eléctrico de aguja', 'tipo': 'accionamiento', 'animaciones': {'Cambiar': 1.5}, 'notas': 'Se cuelga del nodo Accionamiento de un desvío. En uno a la izquierda se coloca girado 180°. Medidas supuestas.'}),
 'Topera_Carril': (topera_carril, {'nombre': 'Topera de carriles', 'tipo': 'topera', 'conexiones': [con('A', 0, 0, 180)], 'altura_topes_m': 1.03, 'sobre_via_m': 2.6, 'notas': 'El origen es el plano que tocan los topes. Va encima de los últimos 2,6 m de vía. Medidas supuestas, salvo los topes, que son los de los vagones.'}),
 'Topera_Hormigon': (topera_hormigon, {'nombre': 'Topera de hormigón', 'tipo': 'topera', 'conexiones': [con('A', 0, 0, 180)], 'altura_topes_m': 1.03, 'sobre_via_m': 0.4, 'luces': ['Foco_rojo'], 'notas': 'El origen es el plano que tocan los topes. La vía tiene que acabar 0,4 m más allá. Medidas supuestas.'}),
 'Final_Nave': (final_nave, {'nombre': 'Calzos fijos de final de vía', 'tipo': 'topera', 'conexiones': [con('A', 0, 0, 180)], 'sobre_via_m': 1.1, 'notas': 'Para el fondo de una nave o de la cochera. El origen es el punto donde está el eje cuando la rueda toca. Medidas supuestas.'}),
 'Paso_Nivel_Tablero': (tablero, {'nombre': 'Piso de paso a nivel', 'tipo': 'paso_a_nivel', 'largo_m': 6.0, 'ancho_calzada_m': 5.7, 'notas': 'Se pone encima de un módulo de vía recta de 6 m. Mide 4,50 m a lo ancho de la vía, así que en vías paralelas uno casa con el siguiente.'}),
 'Paso_Nivel_Rampa': (rampa, {'nombre': 'Rampa de paso a nivel', 'tipo': 'paso_a_nivel', 'largo_m': 9.0, 'ancho_calzada_m': 6.0, 'notas': 'Baja de la altura del carril a la del terreno. Se coloca a 2,25 m del eje de la vía.'}),
 'Barrera': (barrera(5.6), {'nombre': 'Barrera de paso a nivel', 'tipo': 'paso_a_nivel', 'largo_pluma_m': 5.6, 'luces': ['Foco_rojo_1', 'Foco_rojo_2', 'Foco_rojo_3'], 'animaciones': {'Barrera_subir': 6.0}, 'notas': 'En reposo está bajada. Se pone a la derecha de la calzada, una para cada sentido. Medidas supuestas.'})}
if __name__ == '__main__': lanzar('via', MODELOS)
