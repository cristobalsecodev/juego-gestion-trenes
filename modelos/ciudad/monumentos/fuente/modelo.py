"""Monumentos y edificios historicos: lo que hace reconocible a una ciudad europea. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from ciu import *
MODELOS = {}; PI = '#fffaf0'; GO = '#d8cbb0'
def pon(n, fn, nombre, b, notas='', tipo='monumento', clase='gran_obra', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'zona': 'Europa', 'huella_m': [[b[0], b[2], b[1], b[3]]], 'niveles': 3, 'clase_': clase, **k, 'notas': notas})

# ================= PIEZAS =================
def pano(M, a, b, z0, z1, t='piedra', c=PI, paso=2.6):
    """pared de a a b (x, y), con la cara a la derecha; de cerca, en cuadros"""
    a, b = V((*a, 0)), V((*b, 0)); n, m = (max(1, round((b-a).length/paso)), max(1, round((z1-z0)/paso))) if M.lv == 0 else (1, 1); M.n += 1
    for i in range(n):
        for j in range(m): p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; y0, y1 = z0+(z1-z0)*j/m, z0+(z1-z0)*(j+1)/m; M.cara([p+Z*y0, q+Z*y0, q+Z*y1, p+Z*y1], t, c, mundo=True, nuevo=False)
def bloque4(M, b, z0, z1, t='piedra', c=PI, paso=2.6, tapa=True):
    x0, x1, y0, y1 = b; P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; [pano(M, p, q, z0, z1, t, c, paso) for p, q in zip(P, P[1:]+P[:1])]; tapa and M.cara([(*p, z1) for p in P], t, c, mundo=True)
def ojiva(x0, x1, z0, z1, n=5, medio=False):
    """contorno de una ventana con arco apuntado (o de medio punto)"""
    w = x1-x0; m = (x0+x1)/2; P = [(x0, z0), (x1, z0)]
    if medio: return P+[(m+w/2*cos(t), z1-w/2+w/2*sin(t)) for t in np.linspace(0, pi, 2*n+1)]
    h = w*.866; z = z1-h; return P+[(x0+w*cos(t), z+w*sin(t)) for t in np.linspace(0, pi/3, n+1)]+[(x1-w*cos(t), z+w*sin(t)) for t in np.linspace(pi/3, 0, n+1)[1:]]
def ventanal(M, W, a, u, x0, x1, z0, z1, medio=False, c=PI, marco=.22, traceria=True, fondo=.0, mat='M_Ventana', cc=None):
    """ventana de piedra con marco, montantes y roseton. a: origen de la pared; u: direccion"""
    n = V((u.y, -u.x, 0)); k = (6, 3, 2)[M.lv]; Q = ojiva(x0, x1, z0, z1, k, medio); P = lambda q, o: a+u*q[0]+Z*q[1]+n*o; p = [P(q, .03) for q in Q]; (W._cara(p, [(0, 0)]*len(p), mat, None, True) if mat in LISOS else W.poli(p, mat, cc))
    if M.lv == 2: return
    m = len(Q); cx = (x0+x1)/2; cz = (z0+z1)/2; ext = lambda q, s: (q[0]+(s if q[0] > cx else -s if q[0] < cx else 0), q[1]+(s*.8 if q[1] > z1-(x1-x0) else -s*.6 if q[1] <= z0 else 0)); A = [ext(q, marco) for q in Q]
    for i in range(m):
        j = (i+1) % m; f = lambda q, o: P(q, o); M.cara([f(A[i], .16), f(A[j], .16), f(Q[j], .10), f(Q[i], .10)], 'hormigon', c); M.cara([f(A[i], -.02), f(A[j], -.02), f(A[j], .16), f(A[i], .16)], 'hormigon', c); M.cara([f(Q[i], .10), f(Q[j], .10), f(Q[j], .0), f(Q[i], .0)], 'hormigon', c)
    if traceria and M.lv == 0:
        w = x1-x0; q = max(2, round(w/.8)); zt = z1-w*.80 if not medio else z1-w*.5; [M.viga(P((x0+w*i/q, z0), .05), P((x0+w*i/q, zt), .05), .09, .07, 'hormigon', c, n) for i in range(1, q)]
        for i in range(q): s = w/q; xa = x0+s*i; pts = [P((xa+s*.5+s*.5*cos(t), zt+s*.62*sin(t)), .05) for t in np.linspace(0, pi, 7)]; [M.viga(g, h, .07, .07, 'hormigon', c, n) for g, h in zip(pts, pts[1:])]
        r = w*.21; o = (cx, zt+w*.36) if not medio else (cx, zt+w*.22); r = r if not medio else w*.14; pts = [P((o[0]+r*cos(t), o[1]+r*sin(t)), .05) for t in np.linspace(0, 2*pi, 13)]; [M.viga(g, h, .08, .07, 'hormigon', c, n) for g, h in zip(pts, pts[1:])]
def roseton(M, W, a, u, x, z, r, c=PI):
    n = V((u.y, -u.x, 0)); P = lambda q, t, o: a+u*(x+q*cos(t))+Z*(z+q*sin(t))+n*o; k = (32, 16, 10)[M.lv]; T = [2*pi*i/k for i in range(k)]; p = [P(r, t, .03) for t in T]; W._cara(p, [(0, 0)]*k, 'M_Ventana', None, True)
    if M.lv == 2: return
    for r0, r1, o0, o1 in ((r*1.22, r*1.10, .10, .28), (r*1.10, r, .28, .12)): [M.cara([P(r0, t0, o0), P(r0, t1, o0), P(r1, t1, o1), P(r1, t0, o1)], 'hormigon', c) for t0, t1 in zip(T, T[1:]+T[:1])]
    [M.cara([P(r*1.22, t0, -.02), P(r*1.22, t1, -.02), P(r*1.22, t1, .10), P(r*1.22, t0, .10)], 'hormigon', c) for t0, t1 in zip(T, T[1:]+T[:1])]
    m = 12 if M.lv == 0 else 6; [M.viga(P(r*.24, 2*pi*i/m, .07), P(r, 2*pi*i/m, .07), .11, .09, 'hormigon', c, n) for i in range(m)]
    if M.lv == 0:
        for R_, q in ((r*.24, 14), (r*.62, 28)): L = [P(R_, 2*pi*i/q, .07) for i in range(q+1)]; [M.viga(g, h, .10, .09, 'hormigon', c, n) for g, h in zip(L, L[1:])]
        for i in range(m): L = [P(r*.80, 2*pi*(i+.5)/m, .07)+(u*cos(t)+Z*sin(t))*r*.15 for t in np.linspace(0, 2*pi, 9)]; [M.viga(g, h, .07, .08, 'hormigon', c, n) for g, h in zip(L, L[1:])]
def aguja(M, x, y, z, r, h, lados=8, t='pizarra', c=None, bolas=True, cc=PI):
    """chapitel con florones en las aristas y cruz"""
    A = [(x+r*cos(2*pi*(i+.5)/lados), y+r*sin(2*pi*(i+.5)/lados)) for i in range(lados)]; [M.cara([(*A[i], z), (*A[(i+1) % lados], z), (x, y, z+h)], t, c) for i in range(lados)]
    if M.lv == 0 and bolas:
        for i in range(lados):
            for k in np.arange(.08, .92, 1.75/h): p = V((*A[i], z)).lerp(V((x, y, z+h)), k); d = V((A[i][0]-x, A[i][1]-y, 0)).normalized(); M.piel([[p+Z*.12-d*.05, p-Z*.12-d*.05, p+Z*.02+d*.04], [p+d*.22+Z*.14, p+d*.20+Z*.04, p+d*.26+Z*.10]], 'hormigon', cc)
    M.lv < 2 and M.torno((x, y, z+h-.25), Z, [(.05, 0), (.14, .15), (.05, .32), (.04, 1.0)], 'metal', 'griso', 8)
def pinaculo(M, x, y, z, w=.5, h=2.6, c=PI):
    if M.lv == 2: q = w*.52; A = [(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q)]; [M.cara([(*A[i], z), (*A[(i+1) % 4], z), (x, y, z+h)], 'hormigon', c) for i in range(4)]; return
    M.caja((x-w/2, y-w/2, z), (x+w/2, y+w/2, z+h*.38), 'piedra', c); M.lv < 2 and M.caja((x-w*.62, y-w*.62, z+h*.38), (x+w*.62, y+w*.62, z+h*.44), 'hormigon', c); q = w*.52; A = [(x-q, y-q), (x+q, y-q), (x+q, y+q), (x-q, y+q)]; [M.cara([(*A[i], z+h*(.44 if M.lv < 2 else .38)), (*A[(i+1) % 4], z+h*(.44 if M.lv < 2 else .38)), (x, y, z+h)], 'hormigon', c) for i in range(4)]
def almenas(M, a, b, z, e=.55, w=.95, hueco=.75, h=1.0, c=PI):
    """merlones de a a b. e: grueso, hacia la izquierda"""
    a, b = V((*a, 0)), V((*b, 0)); L = (b-a).length; d = (b-a)/L; n = V((-d.y, d.x, 0)); k = max(1, round((L+hueco)/(w+hueco))); s = L/k
    if M.lv == 2: k = max(1, k//2); s = L/k
    for i in range(k): p = a+d*(s*(i+.5)-s*.29); q = a+d*(s*(i+.5)+s*.29); M.piel([[r+Z*zz for r in (p, q, q+n*e, p+n*e)] for zz in (z, z+h)], 'piedra', c); M.lv == 0 and M.piel([[r+Z*(z+h) for r in (p-d*.05-n*.05, q+d*.05-n*.05, q+d*.05+n*(e+.05), p-d*.05+n*(e+.05))], [r+Z*(z+h+.16) for r in (p+n*e*.5, q+n*e*.5, q+n*(e*.5+.01), p+n*(e*.5+.01))]], 'hormigon', c)
def torreon(M, x, y, r, z0, z1, c=PI, techo=0, vuelo=.45, h=1.0, saeteras=()):
    """torre redonda con matacan y almenas. techo: alto del cono, o 0"""
    k = (28, 16, 10)[M.lv]; pr = [(r*1.08, z0), (r, z0+3.0)]+([(r, z) for z in np.arange(z0+5.5, z1-2, 2.6)] if M.lv == 0 else [])+[(r, z1-1.1), (r+vuelo, z1-.35), (r+vuelo, z1+.25)]; M.ang = 40; M.torno((x, y, 0), Z, pr, 'piedra', c, k, tapas=False); R_ = r+vuelo; M.torno((x, y, 0), Z, [(R_, z1+.25), (R_-.5, z1+.25), (R_-.5, z1-.02), (0, z1-.02)], 'piedra', c, k, tapas=False)
    m = max(6, round(2*pi*R_/1.75)); m = m if M.lv < 2 else m//2
    if not techo or M.lv < 2:
        for i in range(m): t0, t1 = 2*pi*(i+.21)/m, 2*pi*(i+.79)/m; q = lambda rr, t: (x+rr*cos(t), y+rr*sin(t)); M.piel([[(*q(R_, t0), z), (*q(R_, t1), z), (*q(R_-.45, t1), z), (*q(R_-.45, t0), z)] for z in (z1+.24, z1+.25+h)], 'piedra', c)
    if M.lv == 0: [M.caja((x+(r+.12)*cos(t)-.11, y+(r+.12)*sin(t)-.11, z1-1.2), (x+(r+.12)*cos(t)+.11, y+(r+.12)*sin(t)+.11, z1-.55), 'hormigon', c) for t in np.linspace(0, 2*pi, m*2, endpoint=False)]
    if techo: M.torno((x, y, 0), Z, [(R_+.35, z1+h+.15), (0, z1+h+.15+techo)], 'pizarra', None, k, tapas=False); M.torno((x, y, 0), Z, [(0, z1+h+.14), (R_+.35, z1+h+.15)], 'madera', OSC, k, tapas=False); M.cil((x, y, z1+h+techo), (x, y, z1+h+techo+1.6), .05, 'metal', 'griso', n=5); M.torno((x, y, 0), Z, [(R_-.6, z1), (R_-.6, z1+h+.2)], 'piedra', c, k, tapas=False)
    for t, z in saeteras: d = V((cos(t), sin(t), 0)); s = V((-d.y, d.x, 0)); o = V((x, y, z))+d*(r+.02); M.lv < 2 and [M.piel([[o-s*a-d*.06+Z*z_, o+s*a-d*.06+Z*z_, o+s*a+d*.03+Z*z_, o-s*a+d*.03+Z*z_] for z_ in (z0_, z1_)], 'metal', 'negro') for a, z0_, z1_ in ((.07, 0, 1.5), (.28, .65, .82))]
def puerta_arco(M, a, u, x0, x1, z0, z1, medio=True, c=PI, hoja_=MAD, marco=.4, clavos=True, sal=.0, reja_=False):
    """porton de madera con arco de dovelas, sobre la pared"""
    n = V((u.y, -u.x, 0)); a = a+n*sal; k = (7, 4, 2)[M.lv]; Q = ojiva(x0, x1, z0, z1, k, medio); P = lambda q, o: a+u*q[0]+Z*q[1]+n*o; p = [P(q, .03) for q in Q]; M.poli(p, 'madera', hoja_, mundo=False, eje=Z)
    cx = (x0+x1)/2; zb = z1-(x1-x0)/2; B = Q[1:]+[Q[0]] if medio else Q[1:]+[Q[0]]
    for i in range(len(B)-1):
        f = lambda q, s: (q[0]+(q[0]-cx)/((x1-x0)/2)*s if q[1] < zb+.01 else q[0]+s*(q[0]-cx)/math.hypot(q[0]-cx, q[1]-zb+.001), q[1]+(0 if q[1] < zb+.01 else s*(q[1]-zb)/math.hypot(q[0]-cx, q[1]-zb+.001))); g_, h_ = B[i], B[i+1]; M.piel([[P(g_, .02), P(f(g_, marco), .02), P(f(g_, marco), .22), P(g_, .22)], [P(h_, .02), P(f(h_, marco), .02), P(f(h_, marco), .22), P(h_, .22)]], 'hormigon', c)
    if M.lv == 0: M.viga(P((cx, z0), .05), P((cx, z1-.05), .05), .05, .04, 'madera', OSC, n); [M.viga(P((x0, z), .05), P((x1, z), .05), .03, .12, 'metal', NEG_) for z in np.arange(z0+.5, zb, .9)]; clavos and [M.torno(P((x, z), .06), n, [(.05, 0), (.035, .03), (0, .04)], 'metal', NEG_, 6) for x in np.linspace(x0+.25, x1-.25, max(3, round((x1-x0)/.5))) for z in np.arange(z0+.5, zb, .9)]
NEG_ = '#232425'
def cupula(M, x, y, z, r, h, t='pizarra', c=None, nervios=8, linterna=True, cc=PI):
    k = (32, 18, 10)[M.lv]; A = np.linspace(0, pi/2, (9, 5, 3)[M.lv]); M.torno((x, y, z), Z, [(r*cos(a), h*sin(a)) for a in A], t, c, k, tapas=False)
    if M.lv < 2: [M.tubo([(x+r*1.01*cos(a)*cos(q), y+r*1.01*cos(a)*sin(q), z+h*1.01*sin(a)) for a in A[:-1]], .10, 'hormigon', cc, 5) for q in np.linspace(0, 2*pi, nervios, endpoint=False)]
    if linterna: w = r*.17; M.torno((x, y, z+h-.15), Z, [(w*1.3, 0), (w*1.3, .3), (w, .35), (w, .35+w*2.2), (w*1.25, .4+w*2.2), (w*1.25, .55+w*2.2), (w*.9, .6+w*2.9), (.12, .6+w*3.4), (.05, .6+w*4.2)], 'hormigon', cc, 14); M.viga((x-.35, y, z+h+1.35+w*3.6), (x+.35, y, z+h+1.35+w*3.6), .07, .07, 'metal', 'griso'); M.cil((x, y, z+h+.2+w*3.8), (x, y, z+h+1.75+w*3.8), .05, 'metal', 'griso', n=5)
def pila_c(M, x, y, z0, z1, r=.45, c=PI, estrias=True):
    """columna clasica con basa y capitel"""
    M.caja((x-r*1.4, y-r*1.4, z0), (x+r*1.4, y+r*1.4, z0+r*.5), 'hormigon', c); k = 20 if M.lv == 0 else 10; h = z1-z0-r*2.0
    if estrias and M.lv == 0: n = 40; M.piel([[(x+(rr-(.03*r/.45 if i % 2 else 0))*cos(2*pi*i/n), y+(rr-(.03*r/.45 if i % 2 else 0))*sin(2*pi*i/n), z0+r*.75+h*q) for i in range(n)] for q, rr in ((0, r), (.35, r*.98), (1, r*.84))], 'hormigon', c); M.torno((x, y, z0+r*.5), Z, [(r*1.3, 0), (r*1.36, r*.1), (r*1.15, r*.2), (r, r*.26)], 'hormigon', c, k, tapas=False)
    else: M.torno((x, y, z0+r*.5), Z, [(r*1.2, 0), (r, r*.25), (r*.84, h+r*.25)], 'hormigon', c, k, tapas=False)
    z = z0+r*.75+h; M.torno((x, y, z), Z, [(r*.84, 0), (r*.95, r*.08), (r*.86, r*.2), (r*1.05, r*.5), (r*1.25, r*.72)], 'hormigon', c, k, tapas=False); M.caja((x-r*1.35, y-r*1.35, z1-r*.55), (x+r*1.35, y+r*1.35, z1), 'hormigon', c)
def fronton(M, x0, x1, y0, y1, z, h, c=PI):
    """triangulo clasico con molduras; la cara mira a y0"""
    m = (x0+x1)/2; M.prisma([(x0, z), (x1, z), (m, z+h)], 'y', y0+.35, y1, 'hormigon', c); M.caja((x0-.35, y0, z-.3), (x1+.35, y1, z), 'hormigon', c); L = math.hypot(m-x0, h)
    for s in (-1, 1): a, b = V((m+s*((x1-x0)/2+.35), 0, z)), V((m, 0, z+h+.12)); M.viga(a+V((0, (y0+y1)/2, .1)), b+V((0, (y0+y1)/2, .1)), y1-y0, .32, 'hormigon', c)
def estatua(M, x, y, z, e=1., c='#5f7a6c', giro=0, brazo=True):
    """figura de bronce con manto"""
    with M.en((x, y, z), giro):
        k = M.lados(16); O = lambda zz, a, b, ox=0, oy=0: [((ox+a*cos(t))*e, (oy+b*sin(t))*e, zz*e) for t in (2*pi*(i+.5)/k for i in range(k))]; M.piel([O(0, .34, .28), O(.5, .30, .24), O(.95, .24, .19), O(1.15, .22, .16), O(1.4, .27, .17), O(1.52, .20, .13), O(1.56, .07, .07), O(1.62, .065, .07), O(1.66, .10, .11), O(1.76, .105, .125), O(1.86, .07, .08)], 'metal', c)
        M.lv < 2 and [M.tubo([(v[0]*e, v[1]*e, v[2]*e) for v in p], .065*e, 'metal', c, 7) for p in ([[(.25, 0, 1.44), (.36, -.12, 1.25), (.30, -.38, 1.38), (.30, -.56, 1.62)], [(-.25, 0, 1.44), (-.34, .02, 1.18), (-.22, -.20, 1.02)]] if brazo else [[(s*.25, 0, 1.44), (s*.34, .02, 1.18), (s*.12, -.24, 1.05)] for s in (1, -1)])]

# ================= CATEDRAL =================
def catedral(g):
    """catedral gotica: dos torres, roseton, arbotantes, crucero con cimborrio y girola"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); d = M.lv < 2; y0, yc, y1 = -30, 6, 26; hn = 23.; hl = 11.; w, wl = 5.6, 11.2; S_ = V((0, -1, 0))
    U = {'E': (V((0, 1, 0))), 'O': V((0, -1, 0)), 'S': V((1, 0, 0)), 'N': V((-1, 0, 0))}; O_ = lambda k, x, y: V((x, y, 0))
    bloque4(M, (-w, w, y0+6, y1), 8, hn, tapa=False); tejado(M, (-w, w, y0+6, y1), hn, 6.4, 'y', .5, t='pizarra', pinon=('piedra', PI)); bloque4(M, (-wl, wl, y0+6, y1), -.6, hl, tapa=False)
    for s in (1, -1): q = [(s*(wl+.4), y0+6, hl-.1), (s*(wl+.4), y1, hl-.1), (s*w, y1, hl+3.4), (s*w, y0+6, hl+3.4)]; losa(M, q if s > 0 else q[::-1], .12, 'pizarra', None, (0, 1, 3), 'hormigon', PI)
    # crucero
    bloque4(M, (-17, 17, yc-6, yc+6), -.6, hn, tapa=False); tejado(M, (-17, 17, yc-6, yc+6), hn, 6.4, 'x', .5, t='pizarra', pinon=('piedra', PI))
    for s, k in ((1, 'E'), (-1, 'O')): a = V((s*17, yc-6*s, 0)); u = U[k]; roseton(M, W, a, u, 6, 17.5, 3.0); [ventanal(M, W, a, u, x, x+1.7, 5.6, 12.2) for x in (1.6, 5.15, 8.7)]; puerta_arco(M, a, u, 4.6, 7.4, -.0, 4.4, False); [pinaculo(M, s*16.6, yc+q*5.6, hn-.4, 1.1, 7) for q in (1, -1)]; [M.caja((s*17-.1 if s > 0 else -18.4, yc+q*5.3-.6, -.6), (18.4 if s > 0 else -16.9, yc+q*5.3+.6, hn-3), 'piedra', PI) for q in (1, -1)]
    # cimborrio
    M.piel([[(r*cos(pi/8+pi/4*i), yc+r*sin(pi/8+pi/4*i), z) for i in range(8)] for r, z in ((5., hn+2), (5., hn+11.5), (5.4, hn+11.8), (5.4, hn+12.4))], 'piedra', PI)
    for i in range(8):
        t = pi/4*i; n = V((cos(t), sin(t), 0)); u = V((-n.y, n.x, 0)); a = V((0, yc, 0))+n*(5.*cos(pi/8))+u*0; ventanal(M, W, a, u, -.85, .85, hn+5.6, hn+10.4) if i not in () else None; q = pi/8+pi/4*i; d and pinaculo(M, 5.3*cos(q), yc+5.3*sin(q), hn+12, .7, 4.2)
    aguja(M, 0, yc, hn+12.4, 5.3, 19)
    # ventanas y contrafuertes de la nave
    ys = [-20.6, -15.4, -10.2, -5.0]; ys2 = [15.0, 20.2]
    for s, k in ((1, 'E'), (-1, 'O')):
        u = U[k]
        for y in ys+ys2:
            ventanal(M, W, V((s*wl, y, 0)), u, -1.35, 1.35, 3.0, 9.4); ventanal(M, W, V((s*w, y, 0)), u, -1.25, 1.25, hl+4.4, hn-1.4)
        for y in [-23.2, -18, -12.8, -7.6, -2.4, 12.6, 17.6, 23.2]:
            xa, xb = sorted((s*wl, s*(wl+2.3))); M.caja((xa, y-.55, -.6), (xb, y+.55, hl+1.2), 'piedra', PI); pinaculo(M, s*(wl+1.5), y, hl+1.1, 1.3, 6.8)
            if d: P = [(s*(wl+1.0), hl+4.0), (s*(wl-1.2), hl+7.0), (s*(wl-3.3), hl+8.8), (s*w, hl+9.8)]; [M.piel([[(p[0], y-.32, p[1]-.75), (p[0], y+.32, p[1]-.75), (p[0], y+.32, p[1]+.05), (p[0], y-.32, p[1]+.05)] for p in P], 'piedra', PI)]
            M.caja((s*w-.0 if s > 0 else -w-.5, y-.4, hl+3), (w+.5 if s > 0 else -w, y+.4, hn-.2), 'piedra', PI) if d else None
        if M.lv == 0: [M.caja((min(s*(wl+.0), s*(wl+.28)), ya, z), (max(s*wl, s*(wl+.28)), yb, z+.3), 'hormigon', PI) for z in (2.2, hl-.5) for ya, yb in ((y0+6, yc-6), (yc+6, y1))]; [M.viga((s*(w+.25), ya, hn+.55), (s*(w+.25), yb, hn+.55), .12, .18, 'hormigon', PI) for ya, yb in ((y0+6, yc-6), (yc+6, y1))]; [M.viga((s*(w+.25), y, hn-.1), (s*(w+.25), y, hn+.5), .10, .10, 'hormigon', PI, (0, 1, 0)) for y in np.arange(y0+6.4, y1, .8) if abs(y-yc) > 6.2]
    # girola
    m = 7; A = lambda r: [(r*cos(t), y1+r*sin(t)) for t in np.linspace(0, pi, m+1)]
    for r, z0, z1, zt, r2 in ((wl, -.6, 8.6, 11.6, w), (w, 8, hn-1.5, hn+5.4, .1)):
        q = A(r); [pano(M, a, b, z0, z1) for a, b in zip(q, q[1:])]; [losa(M, [(*a, z1), (*b, z1), (b[0]*r2/r, y1+(b[1]-y1)*r2/r, zt), (a[0]*r2/r, y1+(a[1]-y1)*r2/r, zt)], .12, 'pizarra', None, (0,), 'hormigon', PI) for a, b in zip([(x*1.03, y1+(y-y1)*1.03) for x, y in q], [(x*1.03, y1+(y-y1)*1.03) for x, y in q][1:])]
        for a, b in zip(q, q[1:]): a_, b_ = V((*a, 0)), V((*b, 0)); L = (b_-a_).length; ww = min(1.0, L*.28); ventanal(M, W, a_, (b_-a_).normalized(), L/2-ww, L/2+ww, *((2.6, 7.4) if r > 8 else (12.6, 20.4)))
        if r > 8: [M.caja((x*1.08-.6, y1+(y-y1)*1.08-.6, -.6), (x*1.08+.6, y1+(y-y1)*1.08+.6, 9.2), 'piedra', PI) for x, y in q[1:-1]]; [pinaculo(M, x*1.08, y1+(y-y1)*1.08, 9.1, 1.0, 5.0) for x, y in q[1:-1]]
    # fachada: cuerpo central y dos torres
    fy = y0; a = V((-12.4, fy, 0)); u = U['S']; bloque4(M, (-5.4, 5.4, fy+.6, y0+7), -.6, 27.5); am = V((-5.4, fy+.6, 0)); roseton(M, W, am, u, 5.4, 17.6, 3.7); puerta_arco(M, am, u, 3.2, 7.6, 0, 7.6, False, marco=.5)
    if d:
        for i, (o, e_) in enumerate(((.55, .55), (1.1, .55), (1.7, .6))[:3 if M.lv == 0 else 1]): Q = ojiva(3.2-o, 7.6+o, 0, 7.6+o*1.5, 7, False); [M.viga(am+u*p[0]+Z*p[1]+S_*(.25+.32*i), am+u*q[0]+Z*q[1]+S_*(.25+.32*i), .5, .42, 'hormigon', PI, S_) for p, q in zip(Q[1:], Q[2:]+Q[:1])]
        M.prisma([(-3.9, 8.4), (3.9, 8.4), (0, 13.4)], 'y', fy-.55, fy+.7, 'hormigon', PI); [estatua(M, x, fy-.05, 14.2, 1.25, PI, 0, False) for x in (np.linspace(-4.2, 4.2, 7) if M.lv == 0 else ())] if False else None; M.caja((-5.6, fy+.05, 13.4), (5.6, fy+.7, 13.75), 'hormigon', PI); M.caja((-5.6, fy+.05, 22.2), (5.6, fy+.7, 22.5), 'hormigon', PI)
        for i in range(9 if M.lv == 0 else 5): k = 9 if M.lv == 0 else 5; x = 10.8*(i+.5)/k; ventanal(M, W, am, u, x-.38, x+.38, 23.0, 26.6, marco=.12, traceria=False)
        [pinaculo(M, x, fy+1.0, 27.4, .8, 3.8) for x in (-4.6, -2.3, 0, 2.3, 4.6)]
    for s in (1, -1):
        b = (5.4, 12.4, fy, fy+7.4) if s > 0 else (-12.4, -5.4, fy, fy+7.4); bloque4(M, b, -.6, 40, tapa=True); cx = s*8.9; cy = fy+3.7
        for x, y in ((b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3])):
            M.caja((x-.75, y-.75, -.6), (x+.75, y+.75, 30), 'piedra', PI); M.caja((x-.6, y-.6, 30), (x+.6, y+.6, 40.6), 'piedra', PI); pinaculo(M, x, y, 40.6, 1.2, 8.2)
        for z in (8.4, 13.6, 22.3, 31, 40): d and [M.caja((b[0]-.22, b[2]-.22, z), (b[1]+.22, b[3]+.22, z+.42), 'hormigon', PI)]
        for k, (o, uu, L) in {'S': (V((b[0], b[2], 0)), U['S'], 7.0), 'E': (V((b[1], b[2], 0)), U['E'], 7.4), 'O': (V((b[0], b[3], 0)), U['O'], 7.4), 'N': (V((b[1], b[3], 0)), U['N'], 7.0)}.items():
            [ventanal(M, W, o, uu, L/2+q*1.45-.85, L/2+q*1.45+.85, 32.2, 39.0, marco=.2) for q in (-1, 1)]; ventanal(M, W, o, uu, L/2-1.1, L/2+1.1, 23.6, 30.0) if k != 'N' else None
            if k == 'S': ventanal(M, W, o, uu, L/2-1.1, L/2+1.1, 14.8, 21.4); puerta_arco(M, o, uu, L/2-1.35, L/2+1.35, 0, 5.4, False); d and M.prisma([(cx-2.3, 5.9), (cx+2.3, 5.9), (cx, 9.0)], 'y', fy-.4, fy+.1, 'hormigon', PI)
        reloj(M, (cx, fy-.05, 11.2), (0, -1, 0), 1.1) if s > 0 else None; aguja(M, cx, cy, 40.4, 4.1, 25.5)
    escalera(M, -13.4, 13.4, fy-.6, 0, .0, 5, .4)
def reloj(M, c, n, r=.9): n = V(n); x = Z.cross(n).normalized(); m = M.lados(20); p = [V(c)+x*r*cos(2*pi*i/m)+Z*r*sin(2*pi*i/m)+n*.06 for i in range(m)]; M.torno(V(c), n, [(r*1.1, 0), (r*1.1, .05)], 'hormigon', PI, 20, tapas=True); M._cara(p, [letreros2.uv('esfera', .5+.47*cos(2*pi*i/m), .5+.47*sin(2*pi*i/m)) for i in range(m)], 'letrero2', None, True)
def escalera(M, x0, x1, y, z1, z0, n, f, c=PI): [M.caja((x0-.0, y-f*(i+1), -.5), (x1, y-f*i, z1-(z1-z0)*i/n-(.002*i)), 'hormigon', c, caras='xXyYZ') for i in range(n)]
pon('Catedral', catedral, 'Catedral gótica', (-18.5, 18.5, -32.7, 38.5), 'Las torres llegan a 66 m: se ven desde todo el mapa.')

# ================= CASTILLO Y MURALLA =================
def lado_muro(M, a, b, z, e=2.2, c=PI, base=-.8, alm=True):
    """lienzo de muralla con adarve y almenas. La cara de fuera queda a la derecha"""
    A, B = V((*a, 0)), V((*b, 0)); d = (B-A).normalized(); n = V((-d.y, d.x, 0)); i0, i1 = A+n*e, B+n*e; pano(M, a, b, base, z, 'piedra', c); pano(M, i1[:2], i0[:2], base, z, 'piedra', c); M.cara([A+Z*z, B+Z*z, i1+Z*z, i0+Z*z], 'piedra', c); [M.cara([p+Z*base, q+Z*base, q+Z*z, p+Z*z], 'piedra', c) for p, q in ((i0, A), (B, i1))]; alm and almenas(M, a, b, z, .5, 1.0, .8, 1.1, c)
    if M.lv == 0: [M.piel([[A+d*x+Z*zz-n*o, A+d*(x+.35)+Z*zz-n*o, A+d*(x+.35)+Z*zz+n*.05, A+d*x+Z*zz+n*.05] for zz, o in ((z-.75, .02), (z-.2, .22), (z, .22))], 'hormigon', c) for x in np.arange(.6, (B-A).length-.5, 1.1)]
def castillo(g):
    """castillo de cuatro torres con patio, torre del homenaje y puerta con puente"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); c = '#fff2d8'; d = M.lv < 2; X, Y = 21, 17; h = 9.5
    for a, b in (((X, -Y), (X, Y)), ((X, Y), (-X, Y)), ((-X, Y), (-X, -Y)), ((-X, -Y), (-4.6, -Y)), ((4.6, -Y), (X, -Y))): lado_muro(M, a, b, h, 2.2, c)
    [torreon(M, sx*X, sy*Y, 4.0, -.8, 14.5, c, 0, .5, 1.1, [(t+(0 if sx > 0 else pi), z) for t in (-.5*sy*1.0, .3, -.9) for z in (3.5, 9)]) for sx in (1, -1) for sy in (1, -1)]
    # puerta entre dos torres
    [torreon(M, s*6.0, -Y-.3, 2.6, -.8, 13, c, 0, .4, 1.0, [(-pi/2, 3), (-pi/2, 8)]) for s in (1, -1)]; [pano(M, p, q, z0, 11.5, 'piedra', c) for p, q, z0 in (((-3.6, -Y-1.2), (-1.9, -Y-1.2), -.8), ((1.9, -Y-1.2), (3.6, -Y-1.2), -.8), ((-1.9, -Y-1.2), (1.9, -Y-1.2), 4.6))]; pano(M, (3.6, -Y+2.6), (1.9, -Y+2.6), -.8, 11.5, 'piedra', c); pano(M, (-1.9, -Y+2.6), (-3.6, -Y+2.6), -.8, 11.5, 'piedra', c); pano(M, (1.9, -Y+2.6), (-1.9, -Y+2.6), 4.6, 11.5, 'piedra', c); pano(M, (-1.9, -Y-1.2), (-1.9, -Y+2.6), -.8, 4.6, 'piedra', c); pano(M, (1.9, -Y+2.6), (1.9, -Y-1.2), -.8, 4.6, 'piedra', c); M.cara([(-1.9, -Y+2.6, 4.6), (1.9, -Y+2.6, 4.6), (1.9, -Y-1.2, 4.6), (-1.9, -Y-1.2, 4.6)], 'piedra', c); M.cara([(-3.7, -Y-1.2, 11.5), (3.7, -Y-1.2, 11.5), (3.7, -Y+2.6, 11.5), (-3.7, -Y+2.6, 11.5)], 'piedra', c); almenas(M, (-3.6, -Y-1.2), (3.6, -Y-1.2), 11.5, .5, .9, .7, 1.0, c)
    k = 9 if d else 5; q = [(1.9*cos(t), 2.7+1.9*sin(t)) for t in np.linspace(0, pi, k)]; [M.prisma([(-1.9, 4.61), (-1.9, 2.7)]+[p for p in q[::-1][:k//2+1]]+[(0, 4.61)], 'y', -Y-1.25, -Y-.6, 'piedra', c), M.prisma([(1.9, 4.61), (0, 4.61)]+[p for p in q[:k//2+1][::-1]]+[(1.9, 2.7)], 'y', -Y-1.25, -Y-.6, 'piedra', c)]; R_ = g.pieza('Rastrillo', (0, -Y+.2, 4.4)); [R_.viga((x, -Y+.2, 2.4), (x, -Y+.2, 4.5), .09, .09, 'madera', OSC, (0, 1, 0)) for x in (np.linspace(-1.7, 1.7, 8) if d else (-1, 0, 1))]; [R_.viga((-1.85, -Y+.2, z), (1.85, -Y+.2, z), .08, .10, 'madera', OSC) for z in (2.8, 3.5, 4.2)]; g.mueve('Rastrillo', 'Rastrillo_bajar', [(0, (0, 0, 0)), (4, (0, 0, -2.35)), (6, (0, 0, -2.35)), (11, (0, 0, 0))])
    M.caja((-1.8, -Y-7.6, -.12), (1.8, -Y-1.2, .06), 'madera', MAD); d and [M.tubo([(s*1.7, -Y-7.3, .06), (s*1.55, -Y-1.2, 7.0)], .05, 'metal', NEG_, 6) for s in (1, -1)]; escudo(M, (0, -Y-1.24, 7.6), c)
    # torre del homenaje
    b = (4, 15, 1.5, 12.5); bloque4(M, b, -.8, 21, 'piedra', c); P = [(b[0], b[2]), (b[1], b[2]), (b[1], b[3]), (b[0], b[3])]; o = .5; Q = [(b[0]-o, b[2]-o), (b[1]+o, b[2]-o), (b[1]+o, b[3]+o), (b[0]-o, b[3]+o)]; M.piel([[(*p, 20.2) for p in P], [(*p, 20.9) for p in Q], [(*p, 21.6) for p in Q]], 'piedra', c); [almenas(M, p, q, 21.6, .5, 1.0, .8, 1.1, c) for p, q in zip(Q, Q[1:]+Q[:1])]; [torreon(M, x, y, 1.25, 17.5, 23.8, c, 3.4, .25, .8) for x, y in Q]
    for k_, L in (('S', 11), ('E', 11), ('O', 11), ('N', 11)):
        a, u = LADO[k_](b); a, u = V((*a, 0)), V((*u, 0)); [ventanal(M, W, a, u, x-.55, x+.55, z, z+2.2, True, c, .22, False) for z in (6.5, 11.5, 16) for x in (3.2, 7.8)]
    puerta_arco(M, V((4, 1.5, 0)), V((1, 0, 0)), 4.4, 6.6, 0, 3.4, True, c); M.cil((9.5, 7, 21.6), (9.5, 7, 28.5), .06, 'metal', 'griso', n=6); F = g.pieza('Bandera', (9.5, 7, 28)); m = 8 if M.lv == 0 else 3; L = [(9.5+2.8*i/m, 7+.18*sin(i*1.4)) for i in range(m+1)]; [(F.cara([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], 'metal', cc), F.cara([(*q, z0+0), (*p, z0), (*p, z1), (*q, z1)], 'metal', cc)) for p, q in zip(L, L[1:]) for z0, z1, cc in ((26.6, 27.5, '#8a2a22'), (27.5, 28.4, '#e9dcbb'))]
    # palacio y dependencias del patio
    b2 = (-18.6, -9.6, 1, 14.4); bloque4(M, b2, -.5, 8.2, 'piedra', c, tapa=False); tejado(M, b2, 8.2, 3.4, 'y', .35, pinon=('piedra', c)); a, u = V((-9.6, 1, 0)), V((0, 1, 0)); [ventanal(M, W, a, u, x-.7, x+.7, 4.7, 7.2, True, c, .18, d) for x in (2.2, 5.2, 8.2, 11.2)]; puerta_arco(M, a, u, 5.6, 7.8, 0, 3.2, True, c); [ventanal(M, W, a, u, x-.5, x+.5, 1.2, 2.8, True, c, .15, False) for x in (2.2, 11.2)]; M.torno((0, -3.5, 0), Z, [(1.3, 0), (1.3, .95), (.95, .95), (.95, .2), (0, .2)], 'piedra', c, 20, tapas=False); [M.viga((s*1.1, -3.5, .9), (s*1.1, -3.5, 2.9), .14, .14, 'madera', OSC, (0, 1, 0)) for s in (1, -1)]; tejado(M, (-1.25, 1.25, -4.3, -2.7), 2.8, .8, 'x', .2, .06)
    M.cara([(-X, -Y, .02), (X, -Y, .02), (X, Y, .02), (-X, Y, .02)], 's_tierra', None, mundo=True); [escalon_m(M, -X+2.2, -14.6+i*.42, .32*(i+1), c) for i in range(29)] if d else None
def escalon_m(M, x, y, z, c): M.caja((x, y, -.2), (x+1.5, y+.43, z), 'piedra', c, caras='XyYZ')
def escudo(M, p, c):
    x, y, z = p; q = [(-.8, .9), (-.8, -.2), (0, -1.1), (.8, -.2), (.8, .9)]; M.prisma([(x+a, z+b) for a, b in q[::-1]], 'y', y-.14, y+.1, 'hormigon', c); M.lv < 2 and [M.prisma([(x+a*.8+dx, z+b*.8+dz) for a, b in ((-.45, .45), (-.45, -.1), (0, -.45), (.45, -.1), (.45, .45))[::-1]], 'y', y-.2, y-.1, 'metal', cc) for dx, dz, cc in ((0, .05, '#8a2a22'),)]
pon('Castillo', castillo, 'Castillo con torre del homenaje', (-25.6, 25.6, -25, 21.6), 'El patio es tierra; el foso, si se quiere, lo pone el terreno.', animaciones={'Rastrillo_bajar': 11.0})
def muralla(g): M = g.pieza('Muro'); lado_muro(M, (0, 0), (0, 12), 8.0, 2.2, '#fff2d8')
def muralla_t(g): M = g.pieza('Muro'); c = '#fff2d8'; lado_muro(M, (0, 0), (0, 12), 8.0, 2.2, c); torreon(M, -.6, 6, 3.2, -.8, 11.5, c, 0, .45, 1.1, [(0, 3.5), (0, 7.5)])
def muralla_p(g):
    M = g.pieza('Muro'); c = '#fff2d8'; h = 8.; lado_muro(M, (0, 0), (0, 3), h, 2.2, c); lado_muro(M, (0, 9), (0, 12), h, 2.2, c); [torreon(M, -.8, y, 2.3, -.8, 11.5, c, 0, .4, 1.0, [(0, 4)]) for y in (1.3, 10.7)]; k = (13, 7, 5)[M.lv]; A = [(6+3*cos(t), 3.2+3*sin(t)) for t in np.linspace(0, pi, k)]; q = [(9, 10)]+[(3, 10)]+[(3, 3.2)][:0]+[p for p in A[::-1]]; pf = [(3, 3.2)]+A[::-1][1:-1]+[(9, 3.2), (9, 9.4), (3, 9.4)]; M.prisma(pf, 'x', -2.2, 0, 'piedra', c); [M.piel([[(.12*s_, 6+r*cos(t), 3.2+r*sin(t)) for s_, r in ((-1, 3), (1, 3), (1, 3.5), (-1, 3.5))] for t in np.linspace(0, pi, k)], 'hormigon', c)]; almenas(M, (0, 3), (0, 9), 9.4, .5, 1., .8, 1.1, c)
MU = dict(clase='edificio', se_repite=True, largo_m=12.0); pon('Muralla', muralla, 'Muralla, 12 m', (-2.2, .3, 0, 12), 'Se repite cada 12 m, hacia el fondo. La cara de fuera mira a la derecha.', **MU); pon('Muralla_Torre', muralla_t, 'Muralla con torre, 12 m', (-4.1, 3.4, 0, 12), 'Encaja con `Muralla`.', **MU); pon('Muralla_Puerta', muralla_p, 'Puerta de la muralla, 12 m', (-3.5, 2.0, -1.2, 13.2), 'Encaja con `Muralla`. El paso tiene 6 m de ancho y 6,2 de alto: cabe una calle.', **MU)

# ================= ROMA =================
def acueducto(g):
    """dos pisos de arcos de granito, 10 m de largo"""
    M = g.pieza('Obra'); c = '#fff6e6'; k = (11, 6, 4)[M.lv]
    def arco_(y0, y1, z0, zi, r, z1, e):
        m = (y0+y1)/2; P = [(y0, z0), (m-r, z0), (m-r, zi)]+[(m-r*cos(t), zi+r*sin(t)) for t in np.linspace(0, pi, k)[1:-1]]+[(m+r, zi), (m+r, z0), (y1, z0), (y1, z1), (y0, z1)]
        for s in (1, -1): q = [V((s*e, a, b)) for a, b in P]; M.poli(q if s > 0 else q[::-1], 'piedra', c)
        I = P[1:-3]; M.n += 1; [M.cara([(e, *a), (-e, *a), (-e, *b), (e, *b)], 'piedra', c, nuevo=False) for a, b in zip(I, I[1:])]
        [M.cara(q_, 'piedra', c) for q_ in ([(-e, y0, z0), (e, y0, z0), (e, y0, z1), (-e, y0, z1)], [(e, y1, z0), (-e, y1, z0), (-e, y1, z1), (e, y1, z1)])]
        if M.lv == 0: [M.piel([[(s*(e-.02), m-q*cos(t), zi+q*sin(t)), (s*(e+.10), m-q*cos(t), zi+q*sin(t)), (s*(e+.10), m-(q+.62)*cos(t), zi+(q+.62)*sin(t)), (s*(e-.02), m-(q+.62)*cos(t), zi+(q+.62)*sin(t))] for t in (t0+.012, t1-.012)], 'hormigon', c) for s in (1, -1) for q in (r,) for t0, t1 in zip(np.linspace(0, pi, 16), np.linspace(0, pi, 16)[1:])]
    for y in (0, 5): arco_(y, y+5, -.8, 11.2, 1.55, 14.0, 1.25); arco_(y, y+5, 14.0, 18.6, 1.75, 21.2, 1.0); M.lv < 2 and [M.caja((-1.25-f, y-.95*0+(-.02 if y == 0 else 0)-f*0, z), (1.25+f, y+.95+f*0, z+.35), 'hormigon', c) for z, f in ((3.6, .16), (7.4, .13), (11.0, .12))]; M.lv < 2 and [M.caja((-1.25-f, y+4.05, z), (1.25+f, y+5, z+.35), 'hormigon', c) for z, f in ((3.6, .16), (7.4, .13), (11.0, .12))]
    [M.caja((-1.25-.15, 0, z), (1.4, 10, z+.4), 'hormigon', c, caras='xXZz') for z in (13.8,)]; M.caja((-1.12, 0, 21.2), (1.12, 10, 22.0), 'piedra', c, caras='xX'); M.cara([(-1.12, 0, 22.0), (-.55, 0, 22), (-.55, 10, 22), (-1.12, 10, 22)], 'piedra', c); M.cara([(.55, 0, 22.0), (1.12, 0, 22), (1.12, 10, 22), (.55, 10, 22)], 'piedra', c); M.cara([(-.55, 0, 21.4), (.55, 0, 21.4), (.55, 10, 21.4), (-.55, 10, 21.4)], 'hormigon', c); M.cara([(-.55, 0, 21.4), (-.55, 10, 21.4), (-.55, 10, 22), (-.55, 0, 22)], 'piedra', c); M.cara([(.55, 10, 21.4), (.55, 0, 21.4), (.55, 0, 22), (.55, 10, 22)], 'piedra', c)
pon('Acueducto', acueducto, 'Acueducto romano, 10 m', (-1.6, 1.6, 0, 10), 'Se repite cada 10 m, hacia el fondo. Entre los pilares hay 3,1 m libres.', clase='edificio', se_repite=True, largo_m=10.0)
def anfiteatro(g, toros=False):
    """plaza de toros de ladrillo, con arcos, gradas y arena"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); n = 36 if M.lv < 2 else 18; R, r = 31., 17.; h = 11.; P = lambda q, t, z: V((q*cos(t), q*sin(t), z)); T = [2*pi*i/n-pi/2-pi/n for i in range(n+1)]; c = None; al = '#e8dcc2'
    for t0, t1 in zip(T, T[1:]):
        a, b = P(R, t0, 0), P(R, t1, 0); u = (b-a).normalized(); L = (b-a).length; pano(M, a[:2], b[:2], -.4, h, 'ladrillo', c, 3.4)
        if M.lv < 2 or 1: puerta = abs((t0+t1)/2+pi/2) < .05; f = 1 if n == 36 else 2; [ventanal(M, W, a, u, L*(j+.5)/f-1.15, L*(j+.5)/f+1.15, z0, z1, True, al, .2, False) if not (puerta and z0 < 3) else puerta_arco(M, a, u, L*(j+.5)/f-1.35, L*(j+.5)/f+1.35, 0, 4.6, True, al, '#8a1f1c') for j in range(f) for z0, z1 in ((.9, 4.3), (6.2, 9.4))]
        M.lv == 0 and M.piel([[P(R+q, t0, z) for q, z in ((0, -.4), (.3, -.4), (.3, h), (0, h))], [P(R+q, t0+.02, z) for q, z in ((0, -.4), (.3, -.4), (.3, h), (0, h))]], 'ladrillo', '#e9d6c8')
    k = 72 if M.lv == 0 else 36 if M.lv == 1 else 18; M.torno((0, 0, 0), Z, [(R, 5.0), (R+.3, 5.05), (R+.3, 5.45), (R, 5.5)], 'hormigon', al, k, tapas=False); M.torno((0, 0, 0), Z, [(R, h-.2), (R+.45, h), (R+.45, h+.35), (R-.4, h+.35), (R-.4, h-.4)], 'hormigon', al, k, tapas=False)
    G = [(R-.4, h-.4)]; f = 12 if M.lv == 0 else 5 if M.lv == 1 else 2; q0, z = R-.4, 8.6; G = [(R-.4, h-.35), (R-.4, 8.6), (R-4, 8.6)]; r0 = R-4
    for i in range(f): zz = 8.6-(8.6-2.4)*(i+1)/f; rr = r0-(r0-r-2.0)*(i+1)/f; G += [(r0-(r0-r-2.0)*i/f, zz), (rr, zz)]
    G += [(r+2.0, 0)]; M.torno((0, 0, 0), Z, G, 'hormigon', '#d9d2c0', k, tapas=False); M.torno((0, 0, 0), Z, [(r+.12, 0), (r+.12, 1.35), (r, 1.35), (r, 0)][::1], 'madera', '#a3281e', k, tapas=False); M.lv < 2 and M.torno((0, 0, 0), Z, [(r-.02, .95), (r-.02, 1.1)][::-1], 'madera', 'blanco', k, tapas=False); m = k; A = [P(r+2, 2*pi*i/m, .03) for i in range(m)]; M.poli(A, 's_arena', '#e6c078')
    m = 36 if M.lv < 2 else 12; [M.cil(P(R-4.2, 2*pi*(i+.5)/m, 8.6), P(R-4.2, 2*pi*(i+.5)/m, 11.6), .13 if M.lv < 2 else .2, 'metal', al, n=8) for i in range(m)]; M.torno((0, 0, 0), Z, [(R-4.6, 11.55), (R-4.6, 11.75), (R-.2, 13.0), (R+.6, 11.2)][::-1], 'teja', None, k, tapas=False); M.torno((0, 0, 0), Z, [(R-4.6, 11.55), (R-.2, 12.8), (R+.5, 11.15)], 'madera', MAD, k, tapas=False)
pon('Plaza_Toros', anfiteatro, 'Plaza de toros', (-31.6, 31.6, -31.6, 31.6), 'También vale como circo o plaza de espectáculos.')
def arco_t(g):
    """arco de triunfo"""
    M = g.pieza('Edificio'); c = PI; k = (15, 8, 5)[M.lv]; X, D, H = 9., 3.4, 17.; r = 2.9; zi = 8.4
    for s in (1, -1):
        y = -D*s; P = [(-X, 0), (-r, 0), (-r, zi)]+[(-r*cos(t), zi+r*sin(t)) for t in np.linspace(0, pi, k)[1:-1]]+[(r, zi), (r, 0), (X, 0), (X, 13), (-X, 13)]; hs = [[(sx*6-1.25, 0.01) if 0 else (sx*6-1.25, .4), (sx*6+1.25, .4), (sx*6+1.25, 4.6)]+[(sx*6+1.25*cos(t), 4.6+1.25*sin(t)) for t in np.linspace(0, pi, k)[1:-1]]+[(sx*6-1.25, 4.6)] for sx in (1, -1)]; q = [V((a, y, b)) for a, b in P]; h_ = [[V((a, y, b)) for a, b in h] for h in hs]; M.poli(q if s > 0 else q[::-1], 'piedra', c, h_ if s > 0 else [h[::-1] for h in h_])
    I = P[1:-3]; [M.cara([(a[0], -D, a[1]), (a[0], D, a[1]), (b[0], D, b[1]), (b[0], -D, b[1])], 'piedra', c) for a, b in zip(I, I[1:])]
    for h in hs: [M.cara([(a[0], -D, a[1]), (b[0], -D, b[1]), (b[0], D, b[1]), (a[0], D, a[1])][::1], 'piedra', c) for a, b in zip(h, h[1:]+h[:1])]
    [M.cara(q, 'piedra', c) for q in ([(X, -D, 0), (X, D, 0), (X, D, 13), (X, -D, 13)], [(-X, D, 0), (-X, -D, 0), (-X, -D, 13), (-X, D, 13)])]; b = (-X, X, -D, D); cornisa(M, b, 12.6, .9, .7, 'hormigon', c); bloque4(M, (-X+.4, X-.4, -D+.3, D-.3), 13.4, 16.6, 'piedra', c); cornisa(M, (-X+.4, X-.4, -D+.3, D-.3), 16.4, .6, .4, 'hormigon', c)
    [pila_c(M, x, s*(D+.55), 0, 12.4, .5, c) for s in (1, -1) for x in (-8.3, -3.8, 3.8, 8.3)]; [M.caja((x-.75, min(s*D, s*(D+1.25)), 12.4), (x+.75, max(s*D, s*(D+1.25)), 13.3), 'hormigon', c) for s in (1, -1) for x in (-8.3, -3.8, 3.8, 8.3)]
    M.lv < 2 and [M.piel([[(-(q)*cos(t), s*(D-.02), zi+q*sin(t)), (-(q)*cos(t), s*(D+.2), zi+q*sin(t)), (-(q+.6)*cos(t), s*(D+.2), zi+(q+.6)*sin(t)), (-(q+.6)*cos(t), s*(D-.02), zi+(q+.6)*sin(t))] for t in np.linspace(0, pi, k)], 'hormigon', c) for s in (1, -1) for q in (r,)]; [estatua(M, x, s*2.0, 16.98, 1.7, '#5f7a6c', 0 if s < 0 else 180) for x in (-6.5, 6.5) for s in (-1, 1)]; M.caja((-2, -1.3, 16.98), (2, 1.3, 18.0), 'hormigon', c); estatua(M, 0, 0, 18, 2.6, '#5f7a6c')
    for s in (1, -1): q = [(-6.4, s*(D-.25), 14.0), (6.4, s*(D-.25), 14.0), (6.4, s*(D-.25), 15.9), (-6.4, s*(D-.25), 15.9)]; M.piel([[V(p)+V((0, s*o, 0)) for p in (q if 1 else q)] for o in (-.1, .02)], 'hormigon', '#cfc3a8')
pon('Arco_Triunfo', arco_t, 'Arco de triunfo', (-9.6, 9.6, -5, 5), 'El paso central tiene 5,8 m de ancho y 11,3 de alto.')

# ================= IGLESIAS DE OTROS SITIOS =================
def bulbo(M, x, y, z, r, c, k=1.):
    M.ang = 45; q = [(r*.72, 0), (r*.74, r*.10), (r*.92, r*.35), (r*1.0, r*.72), (r*.95, r*1.05), (r*.74, r*1.42), (r*.42, r*1.80), (r*.18, r*2.15), (r*.06, r*2.5)]; q = q if M.lv < 2 else q[::2]
    if M.lv == 0:
        n = 32; M.piel([[(x+rr*(1+.028*(i % 2))*cos(2*pi*i/n), y+rr*(1+.028*(i % 2))*sin(2*pi*i/n), z+zz) for i in range(n)] for rr, zz in q], 'metal', c)
    else: M.torno((x, y, z), Z, q, 'metal', c, 20, tapas=False)
    h = r*2.45; M.torno((x, y, z+h), Z, [(.05, 0), (.14, .12), (.05, .26)], 'metal', '#d9b45a', 8); M.cil((x, y, z+h+.2), (x, y, z+h+2.2*k), .05*k+.02, 'metal', '#d9b45a', n=6); [M.viga((x-w*k, y, z+h+zz*k), (x+w*k, y, z+h+zz*k+dz), .07, .07, 'metal', '#d9b45a') for w, zz, dz in ((.55, 1.45, 0), (.28, 1.85, 0), (.30, .95, -.18))[:3 if M.lv < 2 else 1]]
def ortodoxa(g):
    """iglesia ortodoxa de cinco cupulas y campanario"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); c = '#f4f1ea'; d = M.lv < 2; b = (-7, 7, -2, 13); bloque4(M, b, -.4, 10, 'revoco', c); k = (9, 5, 3)[M.lv]
    for kk in 'SENO':
        a, u, n = pared(kk, b); L = 14 if kk in 'SN' else 15
        for i in range(3): w = L/3; x = w*(i+.5); P = [(x-w/2+.1, 9.9)]+[(x-(w/2-.1)*cos(t), 10+1.7*sin(t)**.8 if sin(t) > 0 else 10) for t in np.linspace(0, pi, k)]+[(x+w/2-.1, 9.9)]; M.piel([[a+u*p[0]+Z*p[1]+n*o for p in P[1:-1]] for o in (-.7, .12)], 'revoco', c); d and M.tubo([a+u*p[0]+Z*(p[1]+.04)+n*.12 for p in P[1:-1]], .10, 'metal', '#3f7a5a', 6); (kk != 'N' or i != 1) and (ventanal(M, W, a, u, x-.45, x+.45, 5.2, 8.4, True, c, .2, False), i != 1 and ventanal(M, W, a, u, x-.45, x+.45, 1.4, 3.8, True, c, .2, False))
        d and [bloque(M, a, u, x-.28, x+.28, -.4, 10, 0, .22, 'revoco', c) for x in (.28, L/3, 2*L/3, L-.28)]; d and bloque(M, a, u, 0, L, 4.4, 4.7, 0, .16, 'hormigon', c)
    M.piel([[(x*q, 5.5+(y-5.5)*q, z) for x, y in ((-7, -2), (7, -2), (7, 13), (-7, 13))] for q, z in ((1.0, 10.3), (.55, 12.4), (.40, 12.8))], 'metal', '#3f7a5a')
    for x, y, r, z0, h in ((0, 5.5, 2.4, 12, 5.0), (-4.4, 1.2, 1.3, 10.6, 3.4), (4.4, 1.2, 1.3, 10.6, 3.4), (-4.4, 9.8, 1.3, 10.6, 3.4), (4.4, 9.8, 1.3, 10.6, 3.4)):
        M.torno((x, y, z0), Z, [(r*1.08, 0), (r, .2), (r, h-.35), (r*1.12, h-.2), (r*1.12, h)], 'revoco', c, 24); m = 8; [ventanal(M, W, V((x+r*cos(t), y+r*sin(t), 0)), V((-sin(t), cos(t), 0)), -r*.13, r*.13, z0+h*.3, z0+h*.82, True, c, .08, False) for t in np.linspace(0, 2*pi, m, endpoint=False)] if d else None; bulbo(M, x, y, z0+h, r*1.12, '#d2a63a' if r > 2 else '#2c5f9a', 1.2 if r > 2 else .75)
    A = [(3.2*cos(t), 13+3.2*sin(t)) for t in np.linspace(0, pi, (9, 6, 4)[M.lv])]; M.piel([[(*p, z) for p in A] for z in (-.4, 7)], 'revoco', c, tapas=False, abierto=True); M.piel([[(x*1.05, 13+(y-13)*1.05, 7) for x, y in A], [(x*.05, 13+(y-13)*.05, 9) for x, y in A]], 'metal', '#3f7a5a', tapas=False, abierto=True)
    bloque4(M, (-3.4, 3.4, -9, -2), -.4, 5.2, 'revoco', c); tejado(M, (-3.4, 3.4, -9, -2), 5.2, 1.8, 'y', .3, t='chapa', c='#3f7a5a', pinon=('revoco', c)); t_ = (-2.3, 2.3, -13.6, -9); bloque4(M, t_, -.4, 11, 'revoco', c); cornisa(M, t_, 10.8, .4, .3, 'hormigon', c); puerta_arco(M, V((-2.3, -13.6, 0)), V((1, 0, 0)), 1.4, 3.2, 0, 3.4, True, c); [ventanal(M, W, *pared(k_, t_)[:2], 1.85, 2.75, 5.6, 8.6, True, c, .2, False) for k_ in 'SEO']
    [M.caja((x-.45, y-.45, 11.2), (x+.45, y+.45, 14.4), 'revoco', c) for x in (-1.75, 1.75) for y in (-13.05, -9.55)]; M.caja((-2.3, -13.6, 14.4), (2.3, -9, 14.9), 'revoco', c); M.torno((0, -11.3, 13.9), (0, 0, -1), [(.05, -.4), (.3, 0), (.45, .7), (.75, 1.4)], 'metal', '#8a6f3a', 16); aguja(M, 0, -11.3, 14.9, 2.7, 5.2, 8, 'chapa', '#3f7a5a', False); bulbo(M, 0, -11.3, 19.4, .85, '#d2a63a', .8); escalera(M, -2.0, 2.0, -13.6, .3, 0, 2, .4)
pon('Iglesia_Ortodoxa', ortodoxa, 'Iglesia ortodoxa', (-7.3, 7.3, -14.6, 16.4), 'Para mapas del este de Europa y Siberia.', clase='edificio')
def basilica(g):
    """iglesia barroca con cupula, para Italia y Centroeuropa"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); c = '#e6cf9f'; bl = '#f2ede0'; d = M.lv < 2; N = (-6.5, 6.5, -14, 14); bloque4(M, N, -.4, 14, 'revoco', c, tapa=False); tejado(M, N, 14, 3.4, 'y', .4, pinon=('revoco', c)); bloque4(M, (-12, 12, 2, 13), -.4, 13.9, 'revoco', c, tapa=False); tejado(M, (-12, 12, 2, 13), 13.9, 3.0, 'x', .4, pinon=('revoco', c)); F = (-9, 9, -17, -14); bloque4(M, F, -.4, 15, 'revoco', c); cornisa(M, F, 14.6, .7, .5, 'hormigon', bl); cornisa(M, F, 8.0, .5, .35, 'hormigon', bl, 'SEO'); G = (-5.6, 5.6, -16.8, -14.2); bloque4(M, G, 15.2, 20.6, 'revoco', c); cornisa(M, G, 20.4, .5, .4, 'hormigon', bl); fronton(M, -5.8, 5.8, -17.3, -14.2, 21.0, 2.8, bl)
    a, u = V((-9, -17, 0)), V((1, 0, 0)); puerta_arco(M, a, u, 7.7, 10.3, .6, 5.4, True, bl, '#5a3a22'); [puerta_arco(M, a, u, x-.9, x+.9, .6, 4.0, True, bl, '#5a3a22') for x in (3.4, 14.6)]; [ventanal(M, W, a, u, x-w, x+w, 9.8, 13.6, True, bl, .28, False) for x, w in ((3.4, .8), (9, 1.3), (14.6, .8))]; roseton(M, W, V((-5.6, -16.8, 0)), u, 5.6, 17.9, 1.35, bl); [M.piel([[(x-w, -17, z), (x+w, -17, z), (x+w, -17.3, z), (x-w, -17.3, z)] for z, w in ((.4, .42), (.9, .36), (7.4, .33), (7.9, .45))], 'hormigon', bl) for x in (-8.4, -3.9, 3.9, 8.4)]; [M.piel([[(x-w, -17, z), (x+w, -17, z), (x+w, -17.26, z), (x-w, -17.26, z)] for z, w in ((8.5, .38), (9.0, .32), (14.0, .30), (14.5, .42))], 'hormigon', bl) for x in (-8.4, -3.9, 3.9, 8.4)]
    d and [M.piel([[(s*x, y, z) for x, z in ((5.8, 15.3), (8.8, 15.3), (8.6, 16.3), (7.4, 16.5), (6.4, 17.6), (5.8, 19.4))] for y in (-16.6, -16.0)], 'hormigon', bl) for s in (1, -1)]; [estatua(M, s*8.4, -16.3, 16.0 if 0 else 15.3, 1.2, bl, 0, False) for s in (1, -1)]
    for s, k in ((1, 'E'), (-1, 'O')): [ventanal(M, W, *pared(k, N)[:2], x-.8, x+.8, 7.4, 11.4, True, bl, .25, False) for x in ((3.5, 8.5) if s > 0 else (19.5, 24.5))]; [ventanal(M, W, *pared(k, (-12, 12, 2, 13))[:2], 5.5-1.1, 5.5+1.1, 6, 11.4, True, bl, .25, False)]
    x, y = 0, 7.5; M.torno((x, y, 14.5), Z, [(5.9, 0), (5.9, 2.4), (5.4, 2.5), (5.4, 7.6), (5.9, 7.8), (5.9, 8.4), (5.3, 8.5)], 'revoco', c, 32); [ventanal(M, W, V((x+5.42*cos(t), y+5.42*sin(t), 0)), V((-sin(t), cos(t), 0)), -.6, .6, 17.6, 21.2, True, bl, .22, False) for t in np.linspace(0, 2*pi, 8, endpoint=False)+pi/8]; d and [M.cil((x+5.55*cos(t), y+5.55*sin(t), 17.0), (x+5.55*cos(t), y+5.55*sin(t), 22.1), .26, 'hormigon', bl, n=10) for t in np.linspace(0, 2*pi, 8, endpoint=False)]; cupula(M, x, y, 23.0, 5.35, 6.0, 'metal', '#6f9a86', 8, True, bl)
    A = [(4.4*cos(t), 14+4.4*sin(t)) for t in np.linspace(0, pi, (11, 7, 4)[M.lv])]; M.piel([[(*p, z) for p in A] for z in (-.4, 11)], 'revoco', c, tapas=False, abierto=True); M.piel([[(q[0]*1.06, 14+(q[1]-14)*1.06, 11) for q in A], [(q[0]*.04, 14+(q[1]-14)*.04, 13.6) for q in A]], 'teja', None, tapas=False, abierto=True); escalera(M, -7, 7, -17.3, .6, 0, 4, .4)
    b = (9.2, 13.2, -14, -10); bloque4(M, b, -.4, 24, 'revoco', c); [cornisa(M, b, z, .4, .3, 'hormigon', bl) for z in (8, 16, 24)]; [ventanal(M, W, *pared(k, b)[:2], 1.25, 2.75, 18, 22.8, True, bl, .25, False) for k in 'SENO']; reloj(M, (11.2, -14.05, 13), (0, -1, 0), 1.0); cupula(M, 11.2, -12, 24.4, 2.0, 2.4, 'metal', '#6f9a86', 8, True, bl)
pon('Iglesia_Cupula', basilica, 'Iglesia barroca con cúpula', (-12.4, 13.6, -19.2, 18.6), 'Para Italia, Austria y el sur de Alemania.')

# ================= PLAZAS =================
def ecuestre(g):
    """estatua ecuestre sobre pedestal"""
    M = g.pieza('Estatua'); c = PI; b = '#4f6b5e'; [M.caja((-x, -y, z0), (x, y, z1), 'hormigon', c, bis=.03) for x, y, z0, z1 in ((2.0, 2.9, -.2, .30), (1.6, 2.5, .30, .60), (1.15, 1.95, .60, 3.3), (1.35, 2.15, 3.3, 3.65))]; M.caja((-.8, -1.97, 1.4), (.8, -1.94, 2.5), 'metal', '#7a6a3c'); z = 3.65; k = M.lados(14)
    O = lambda y, zz, a, h: [(a*cos(t), y, z+zz+h*sin(t)) for t in (2*pi*(i+.5)/k for i in range(k))]; M.ang = 60; M.piel([O(1.15, 1.75, .10, .12), O(1.05, 1.72, .30, .34), (O(.75, 1.68, .36, .42)), O(.2, 1.60, .35, .40), O(-.45, 1.66, .35, .44), O(-.80, 1.82, .28, .42), O(-.98, 1.98, .16, .28)], 'metal', b); C_ = lambda p, r: M.piel([[V(q)+V((r_*cos(t), 0, 0))+Z*(r_*sin(t)*.5)+V((0, r_*sin(t)*.86, 0)) for t in (2*pi*(i+.5)/k for i in range(k))] for q, r_ in zip(p, r)], 'metal', b); C_([(0, -.72, z+1.95), (0, -1.05, z+2.45), (0, -1.22, z+2.85), (0, -1.32, z+3.0)], [.32, .22, .16, .10]); M.piel([[(a*cos(t), y+h*.4*sin(t), zz+h*sin(t)) for t in (2*pi*(i+.5)/k for i in range(k))] for y, zz, a, h in ((-1.10, z+3.0, .12, .15), (-1.35, z+2.88, .13, .17), (-1.62, z+2.66, .09, .11), (-1.74, z+2.56, .08, .09))], 'metal', b); [M.piel([[(s*.06-.03, -1.14, z+3.1), (s*.06+.03, -1.14, z+3.1), (s*.06, -1.10, z+3.12)], [(s*.08, -1.16, z+3.28), (s*.08+.004, -1.16, z+3.28), (s*.08, -1.156, z+3.28)]], 'metal', b) for s in (1, -1)]
    P = [([(.2, .88, z+1.55), (.22, .98, z+1.0), (.22, 1.12, z+.62), (.22, 1.02, z+.08)]), ([(-.2, .88, z+1.55), (-.22, .80, z+1.0), (-.22, .92, z+.62), (-.22, .74, z+.08)]), ([(.18, -.62, z+1.5), (.18, -.66, z+.85), (.18, -.62, z+.08)]), ([(-.18, -.66, z+1.6), (-.18, -1.12, z+1.35), (-.18, -1.08, z+.92), (-.18, -.92, z+.78)])]; [M.tubo(p, .10, 'metal', b, 9, codo=.12) for p in P]; [M.torno((p[-1][0], p[-1][1], p[-1][2]-.09), Z, [(.13, 0), (.10, .16)], 'metal', b, 10) for p in P[:3]]; M.tubo([(0, 1.12, z+1.85), (0, 1.42, z+1.75), (0, 1.55, z+1.2), (0, 1.48, z+.75)], .09, 'metal', b, 8, codo=.2)
    q = lambda zz, a, h, oy=0: [(a*cos(t), oy+h*sin(t), z+zz) for t in (2*pi*(i+.5)/k for i in range(k))]; M.piel([q(1.95, .30, .26), q(2.2, .24, .19), q(2.6, .28, .19), q(2.75, .20, .14), q(2.80, .075, .08), q(2.88, .075, .08, -.02), q(2.93, .11, .13, -.03), q(3.06, .115, .14, -.03), q(3.16, .22, .30, -.02), q(3.20, .10, .13, -.02), q(3.32, .05, .10, -.02)], 'metal', b); [M.tubo([(s*.22, 0, z+2.05), (s*.42, -.28, z+1.65), (s*.42, -.18, z+1.15), (s*.42, -.36, z+1.08)], .095, 'metal', b, 8) for s in (1, -1)]; M.tubo([(.26, 0, z+2.66), (.46, -.18, z+2.6), (.50, -.52, z+2.95)], .07, 'metal', b, 8); M.tubo([(.50, -.50, z+2.92), (.52, -.95, z+3.55)], .022, 'metal', b, 6); M.tubo([(-.26, 0, z+2.66), (-.34, -.12, z+2.32), (-.10, -.50, z+2.25)], .07, 'metal', b, 8)
pon('Estatua_Ecuestre', ecuestre, 'Estatua ecuestre', (-2, 2, -2.9, 2.9), clase='otro')
def obelisco(g): M = g.pieza('Obelisco'); c = PI; [M.caja((-x, -x, z0), (x, x, z1), 'hormigon', c, bis=.03) for x, z0, z1 in ((3.2, -.2, .2), (2.8, .2, .4), (2.4, .4, .6), (1.5, .6, 2.8), (1.7, 2.8, 3.2))]; A = lambda w, z: [(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)]; M.piel([A(.95, 3.2)]+([A(.95-.3*i/6, 3.2+14.8*i/6) for i in range(1, 6)] if M.lv == 0 else [])+[A(.65, 18.0), A(.02, 19.4)], 'hormigon', '#c9a58a'); M.lv < 2 and [M.caja((-.95, s*1.5-.03, 1.1), (.95, s*1.5+.03, 2.3), 'metal', '#7a6a3c') for s in (1, -1)]
pon('Obelisco', obelisco, 'Obelisco', (-3.2, 3.2, -3.2, 3.2), clase='otro')
def musica(g):
    """templete de musica"""
    M = g.pieza('Templete'); c = '#f0ede2'; v = '#2f5b46'; n = 8; A = lambda r, z: [(r*cos(pi/8+pi/4*i), r*sin(pi/8+pi/4*i), z) for i in range(n)]; M.piel([A(3.9, -.2), A(3.9, 1.0), A(4.05, 1.02), A(4.05, 1.15)], 'piedra', PI); M.piel([A(3.85, 1.15), A(3.85, 1.17)], 'madera', MAD); P, Q = A(3.65, 1.15), A(3.65, 4.3)
    for i in range(n):
        p = P[i]; M.torno(p, Z, [(.13, 0), (.13, .25), (.06, .35), (.05, 2.7), (.11, 2.85), (.14, 3.15)], 'metal', v, 12); a, b = V(P[i]), V(P[(i+1) % n]); d = (b-a).normalized()
        if i != 5: M.viga(a+Z*.95, b+Z*.95, .06, .06, 'metal', v); M.viga(a+Z*.12, b+Z*.12, .04, .04, 'metal', v); M.lv == 0 and [M.viga(a.lerp(b, (j+.5)/16)+Z*.12, a.lerp(b, (j+.5)/16)+Z*.95, .022, .022, 'metal', v, d) for j in range(16)]
        m = 9 if M.lv == 0 else 5; M.lv < 2 and M.tubo([a.lerp(b, q)+Z*(2.55+.55*sin(pi*q)**.6 if 0 < q < 1 else 2.55) for q in np.linspace(0, 1, m)], .035, 'metal', v, 6)
    M.piel([A(3.75, 4.3), A(3.95, 4.35), A(3.95, 4.6), A(4.35, 4.66), A(4.30, 4.78), A(2.9, 5.35), A(1.5, 6.05), A(.55, 6.85), A(.40, 7.3), A(.12, 7.7)], 'chapa', '#8a2f2a'); M.torno((0, 0, 7.6), Z, [(.05, 0), (.16, .2), (.05, .4), (.03, 1.2)], 'metal', '#c9a24a', 10); [M.caja((-.9, -3.75-.32*(k+1), -.2), (.9, -3.55-.32*k, 1.0-.2*k), 'piedra', PI) for k in range(5)]
pon('Templete_Musica', musica, 'Templete de música', (-4.4, 4.4, -5.4, 4.4), clase='edificio')
def reloj_t(g):
    """torre del reloj de estilo ingles"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); c = '#ffe9bf'; b = (-4.2, 4.2, -4.2, 4.2); d = M.lv < 2; bloque4(M, b, -.4, 34, 'piedra', c); [M.caja((x-.7, y-.7, -.4), (x+.7, y+.7, 45.5), 'piedra', c) for x in (-4.2, 4.2) for y in (-4.2, 4.2)]
    for k in 'SENO':
        a, u, n = pared(k, b); [ventanal(M, W, a, u, x-.42, x+.42, z, z+4.2, False, c, .14, False) for z in (4, 10, 16, 22, 28) for x in (2.0, 4.2, 6.4)] if d else [ventanal(M, W, a, u, x-.5, x+.5, 4, 32, False, c) for x in (2.0, 4.2, 6.4)]; d and [bloque(M, a, u, x-.16, x+.16, 2, 34, 0, .3, 'hormigon', c) for x in (3.1, 5.3)]
    [cornisa(M, b, z, .5, .5, 'hormigon', c) for z in (2.4, 34)]; e = (-4.7, 4.7, -4.7, 4.7); bloque4(M, e, 34.5, 45, 'piedra', c); cornisa(M, e, 44.8, .6, .5, 'hormigon', c)
    for k, n in (('S', (0, -1, 0)), ('N', (0, 1, 0)), ('E', (1, 0, 0)), ('O', (-1, 0, 0))): reloj(M, V(n)*4.75+Z*39.8, n, 3.1); d and [M.torno(V(n)*4.72+Z*39.8, V(n), [(3.75, 0), (3.75, .22), (3.45, .30), (3.40, .06)], 'metal', '#c9a24a', 32, tapas=False)]
    A = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; M.piel([A(4.9, 45.5), A(3.2, 50.5)], 'pizarra', None); f = (-2.7, 2.7, -2.7, 2.7); bloque4(M, f, 50.4, 54, 'piedra', c); [ventanal(M, W, *pared(k, f)[:2], x-.4, x+.4, 50.9, 53.5, False, c, .12, False) for k in 'SENO' for x in (1.4, 2.7, 4.0)]; cornisa(M, f, 53.9, .4, .4, 'metal', '#c9a24a'); aguja(M, 0, 0, 54.3, 3.9, 12, 4, 'pizarra', None, False); [pinaculo(M, x, y, 45.4, 1.2, 6.5, c) for x in (-4.3, 4.3) for y in (-4.3, 4.3)]
    a, u, n = pared('S', b); puerta_arco(M, a, u, 3.2, 5.2, 0, 3.0, False, c)
pon('Torre_Reloj', reloj_t, 'Torre del reloj', (-5.2, 5.2, -5.2, 5.2), 'Para ciudades inglesas.')
if __name__ == '__main__': lanzar('monumentos', MODELOS)
