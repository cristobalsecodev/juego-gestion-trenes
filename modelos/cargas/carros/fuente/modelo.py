"""Carros de combate y blindados del Ejercito espanol: AMX-30E, M-47 y M-41 para la plataforma MM1; Leopardo 2E y Pizarro para la PMM.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, morro hacia -Y, Z = 0 en el suelo (el piso del vagon). Origen en el centro del casco: el canon sobresale por delante (en el Leopardo, por detras: viaja con la torre vuelta)."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente'))
import comun as co; from mathutils import Vector as V, Matrix; from mathutils.bvhtree import BVHTree; from scipy.interpolate import PchipInterpolator
tex = co.cargar('texturas_carros', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; G, B, A = '@rojo', '@sucio', '@int'     # verde, bajos, acero de cadena

# ================= PIEZAS COMUNES =================
def cara(P, vs, fs, k, uv): P.ab.add(P.npr); R = tex.CARA[k]; P.add(vs, fs, '#uv', [[tex.uv_rect(R, *uv[i]) for i in f] for f in fs])
def disco(P, o, s, prof, n, k):
    """cara de rueda vista desde el lado s; prof = [(radio, saliente)], de fuera adentro, con la textura k proyectada de frente"""
    n = P.sg(n); R0 = prof[0][0]*1.02; vs = []; uv = []
    for r, h in prof:
        for i in range(n if r > 0 else 1): a = 2*pi*i/n; vs.append(V(o)+V((s*h, r*cos(a), r*sin(a)))); uv.append((.5+.5*r/R0*cos(a), .5+.5*r/R0*sin(a)))
    fs = []
    for j in range(len(prof)-1):
        for i in range(n):
            b = j*n; q = (b+i, b+(i+1) % n, b+n+(i+1) % n, b+n+i) if prof[j+1][0] > 0 else (b+i, b+(i+1) % n, b+n); fs.append(q if s > 0 else q[::-1])
    cara(P, vs, fs, k, uv)
def reja(P, a, b, c, d, k, out, nu=1, nv=1):
    """rejilla de a-b-c-d repetida nu x nv veces"""
    for i in range(nu):
        for j in range(nv):
            q = [V(a).lerp(V(b), u).lerp(V(d).lerp(V(c), u), v) for u, v in ((i/nu, j/nv), ((i+1)/nu, j/nv), ((i+1)/nu, (j+1)/nv), (i/nu, (j+1)/nv))]; P.chapa(*q, 1, 1, '#uv', out, [(*tex.uv_rect(tex.CARA[k], *t), 0) for t in ((0, 0), (1, 0), (1, 1), (0, 1))])
def rotulo(P, k, a, b, c, d, out): P.chapa(a, b, c, d, 1, 1, '#uv', out, [(*tex.uv_rect(tex.ROT[k][1], u, v), 0) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
def camino(circ):
    """recorrido interior de la cadena: envolvente de ruedas y rodillos, en el plano YZ y en sentido antihorario visto con +Y a la derecha"""
    p = sorted({(round(y+r*cos(2*pi*i/72), 5), round(z+r*sin(2*pi*i/72), 5)) for y, z, r in circ for i in range(72)}); med = []
    for q in (p, p[::-1]):
        h = []
        for t in q:
            while len(h) > 1 and (h[-1][0]-h[-2][0])*(t[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(t[0]-h[-2][0]) <= 0: h.pop()
            h.append(t)
        med += h[:-1]
    return np.array(med)
def eslabones(circ, n):
    h = camino(circ); h = np.vstack([h, h[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(h, axis=0).T))]; t = np.linspace(0, s[-1], n+1)[:-1]; return np.c_[np.interp(t, s, h[:, 0]), np.interp(t, s, h[:, 1])], s[-1]/n
def cadena(P, C):
    lv = P.lv; n = (C['nl'], C['nl'], 30)[lv]; E, paso = eslabones(C['circ'], n); w = C['wc']/2; e1, e2 = C['e1'], C['e']; tris = []
    if lv == 0: print(C['n'], 'paso de cadena', round(paso, 3))
    for s in (1, -1):
        xc = s*C['xc']
        for i in range(n):
            a = V((0, *E[i])); b = V((0, *E[(i+1) % n])); t = b-a; L = t.length; t.normalize(); o = V((0, t.z, -t.y)); X = V((1, 0, 0)); g = lambda x, u, v: X*(xc+x)+a+t*(u*L)+o*v      # u a lo largo, v hacia fuera
            def q(vs, fs, m):                                                    # bloque convexo: cada cara mira hacia fuera de su centro
                w_ = [g(*p) for p in vs]; m0 = sum(w_, V())/len(w_); fuera = lambda f: (w_[f[1]]-w_[f[0]]).cross(w_[f[2]]-w_[f[1]]).dot(w_[f[0]]-m0) > 0
                P.ab.add(P.npr); P.add(w_, [f if fuera(f) else f[::-1] for f in fs], m)
            def tapa(x0, x1, u0, u1, v0, v1, m, k=0, bis=.0, sin=-1):           # bloque sin cara interior (sin = otra cara que no se ve); k = esviaje a lo largo de la cadena
                c = [(x0, u0, v0), (x1, u0+k, v0), (x1, u1+k, v0), (x0, u1, v0), (x0+bis, u0+bis*3, v1), (x1-bis, u0+k+bis*3, v1), (x1-bis, u1+k-bis*3, v1), (x0+bis, u1-bis*3, v1)]; q(c, [f for j, f in enumerate(((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))) if j != sin], m)
            if lv == 2: q([(-w, 0, 0), (w, 0, 0), (w, 1, 0), (-w, 1, 0), (-w, 0, e2), (w, 0, e2), (w, 1, e2), (-w, 1, e2)], [(3, 2, 1, 0), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)], 'zapata' if i % 2 else A); continue
            junta = lv or C is M47 or C is AMX; j0, j1 = (0, 1) if junta else (.05, .95); u0, v0 = (-.14, e1-.004) if junta else (j0, e1)      # eslabones pegados, sin caras en la junta: a media distancia, y en los dos que van justos de triangulos
            q([(-w, j0, 0), (w, j0, 0), (w, j1, 0), (-w, j1, 0), (-w, u0, v0), (w, u0, v0), (w, j1, e1), (-w, j1, e1)], [(3, 2, 1, 0), (4, 5, 6, 7), (1, 2, 6, 5), (3, 0, 4, 7)]+([] if junta else [(0, 1, 5, 4), (2, 3, 7, 6)]), A)
            if lv: tapa(-w*.8, w*.8, .2, .8, e1, e2, 'zapata') if i % 2 == 0 else None; continue
            if C['tipo'] == 'amx':
                tapa(-w*.74, w*.74, .22, .80, e1, e2, 'zapata', 0, .012); tapa(-w, -w*.80, .30, .70, e1, e2-.008, A, 0, 0, 2); tapa(w*.80, w, .30, .70, e1, e2-.008, A, 0, 0, 4)
            elif C['tipo'] == 'leo':                                    # dos zapatas rectas de goma por eslabon
                tapa(-w*.92, -.035, .16, .84, e1, e2, 'zapata'); tapa(.035, w*.92, .16, .84, e1, e2, 'zapata')
                tapa(*((w-.006, w+.020) if s > 0 else (-w-.020, -w+.006)), .74, 1.26, -.010, e1+.012, A, 0, 0, 4 if s > 0 else 2)
            else:
                k = .34; h = 0 if junta else .012; tapa(-w*.90, -h, .08, .52, e1, e2, 'zapata', k, 0, 2 if junta else -1); tapa(h, w*.90, .08+k, .52+k, e1, e2, 'zapata', -k, 0, 4 if junta else -1)
                tapa(*((w-.006, w+.022) if s > 0 else (-w-.022, -w+.006)), .72, 1.28, -.012, e1+.016, A, 0, 0, 4 if s > 0 else 2)          # conectores: solo los de fuera
            q([(-.022, .25, 0), (.022, .25, 0), (.022, .75, 0), (-.022, .75, 0), (0, .38, -.085), (0, .62, -.085)], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5)][::1], A)
def rueda(P, C, y, z, r, k='US', doble=True, w=None, fondo=.07):
    """rueda doble de rodaje: dos llantas de goma con el hueco de los dientes guia en medio"""
    lv = P.lv; w = w or C['wr']; xc = C['xc']; g = .045
    for s in (1, -1):
        xo = xc+g+w; n = (18, 12, 9)[lv]; m = 'goma'; ri = r-(.055 if r > .25 else .03); o = lambda x: (s*x, y, z)
        if lv == 2: P.lathe(o(xc-w), (s, 0, 0), [(r, 0), (r, 2*w+g)], round(n/.34), m, False); disco(P, o(xo), s, [(r, 0), (0, 0)], round(n/.34), k); disco(P, o(xc-w), -s, [(r, 0), (0, 0)], round(n/.34), k); continue
        ll = [(ri, 0), (r, .008), (r, w-.008), (ri, w)]; P.lathe(o(xc+g), (s, 0, 0), ([(0, 0), (r, 0)] if doble and lv == 0 else [])+ll[(2 if doble and lv == 0 else 1):], n if lv == 0 else 20, m, False)
        if doble: P.lathe(o(xc-g-w), (s, 0, 0), [(r, 0), (r, w), (0, w)][:3-lv], n if lv == 0 else 20, m, False)          # la gemela de dentro: goma lisa por el hueco y disco por la espalda
        disco(P, o(xc-g-w if doble else xc+g), -s, [(r, 0), (0, 0)], n if lv == 0 else 20, k)
        disco(P, o(xo), s, [(ri, -.006)]+([] if C is M47 else [(ri*.92, -.02)])+[(ri*.62, -fondo), (ri*.30, -fondo+.02), (ri*.26, .02), (0, .03)] if lv == 0 else [(ri, -.006), (ri*.62, -fondo), (0, .02)], n if lv == 0 else 20, k)
def pinon(P, C, y, z, r, dientes, k='PIN'):
    lv = P.lv; xc = C['xc']; w = C['wc']/2-.03
    for s in (1, -1):
        for x, s2 in ((xc+w-.05, 1), (xc-w+.05, -1)):
            if lv == 2 and s2 < 0: continue
            P.lathe((s*x-.02, y, z), (1, 0, 0), [(r-.07, 0), (r-.012, 0), (r-.012, .04), (r-.07, .04)], 24, A, False)
            for i in range(dientes if lv == 0 else 0): t = 2*pi*i/dientes; d = V((0, cos(t), sin(t))); u = V((0, -sin(t), cos(t))); c = V((s*x, y, z)); P.viga(c+d*(r-.03), c+d*(r+.045), .055, .034, (1, 0, 0), A, 0)
        disco(P, (s*(xc+w-.03), y, z), s, [(r-.012, 0), (r*.60, -.03), (r*.42, -.03), (r*.36, .035), (0, .045)] if lv == 0 else [(r-.012, 0), (0, .03)], 20, k)
        if lv < 2: P.cyl((s*(xc-w-.12), y, z), (s*(xc+w-.05), y, z), r*.62, 14, B)
def rodillo(P, C, y, z, r):
    for s in (1, -1):
        if P.lv == 2: continue
        x = C['xc']; P.lathe((s*(x+.04), y, z), (s, 0, 0), [(0, 0), (r, 0), (r, .10), (r-.03, .104)], 12, 'goma', False); disco(P, (s*(x+.142), y, z), s, [(r-.02, 0), (0, .02)], 12, 'US')
        if P.lv == 0: P.lathe((s*(x-.14), y, z), (s, 0, 0), [(r, 0), (r, .10), (0, .10)], 12, 'goma', False); disco(P, (s*(x-.14), y, z), -s, [(r, 0), (0, 0)], 12, 'US')
        P.cyl((s*C['xh'], y, z), (s*(x+.05), y, z), .045, 8, B)
def calzos(P, C):
    """cunas de madera que siguen la cadena por delante y por detras, y un madero que las traba por fuera"""
    E, _ = eslabones(C['circ'], 240); e = C['e']+.006; t = np.roll(E, -1, 0)-np.roll(E, 1, 0); t /= np.hypot(*t.T)[:, None]; O = E+np.c_[t[:, 1], -t[:, 0]]*e; zb = E[:, 1].min(); y0, y1 = E[E[:, 1] < zb+.004][:, 0].min(), E[E[:, 1] < zb+.004][:, 0].max()
    for s in (1, -1):
        for e_, ya in ((-1, y0), (1, y1)):
            yb = ya+e_*.52; bajo = O[(O[:, 1] < .8)]; bajo = bajo[np.argsort(bajo[:, 0])]; f = lambda y: float(np.interp(y, bajo[:, 0], bajo[:, 1]))
            P.prism([(ya+e_*.10, 0), (yb, 0), (yb, f(yb)), (ya+e_*.30, f(ya+e_*.30))], 'x', s*(C['xc']-.24), s*(C['xc']+.24), C.get('calzo', 'madera'))
class Torre:
    """torre fundida: secciones (y, semiancho de base, semiancho de techo, z base, z techo) unidas con curvas suaves; p da el perfil del costado (1 recto, mas de 1 concavo)"""
    def __init__(s, est, p, comba=.02): s.e = np.array(est); s.f = [PchipInterpolator(s.e[:, 0], s.e[:, i]) for i in range(1, 5)]; s.p = p; s.c = comba
    def pt(s, y, h, l, d=0):
        wb, wt, z0, z1 = [float(f(y)) for f in s.f]; x = wt+(wb-wt)*max(0, 1-h)**s.p; x *= 1-.10*max(0, 1-h/.09)**2-.10*max(0, (h-.90)/.10)**2; return V((l*(x+d), y, z0+(z1-z0)*h))
    def malla(s, P, col, n):
        lv = P.lv; hs = ([0, .03, .09, .25, .45, .65, .80, .90, .96, 1], [0, .09, .45, .85, 1], [0, .12, .85, 1])[lv]; y0, y1 = s.e[0, 0], s.e[-1, 0]; ys = [y0+(y1-y0)*(.5-.5*cos(pi*i/(n-1)))*1. for i in range(n)]; R = []
        for y in ys: L = [s.pt(y, h, 1) for h in hs]; t = L[-1]; R.append(L+[V((0, y, t.z+s.c))]+[V((-p.x, p.y, p.z)) for p in L[::-1]])
        P.loft(R, col); m = len(R[0]); s.bvh = BVHTree.FromPolygons([p for q in R for p in q], [(i*m+j, i*m+(j+1) % m, (i+1)*m+(j+1) % m, (i+1)*m+j) for i in range(len(R)-1) for j in range(m)])
    def numero(s, P, k, y0, y1, h0, h1, l, d=.007):
        """rotulo proyectado sobre la malla de la torre; l = 1 a la izquierda del carro (+X), -1 a la derecha"""
        nu, nv = ((12, 5), (6, 3), (3, 1))[P.lv]; a, b = (y0, y1) if l > 0 else (y1, y0); za, zb = s.pt((a+b)/2, h0, l).z, s.pt((a+b)/2, h1, l).z; vs = []; uv = []
        for j in range(nv+1):
            for i in range(nu+1):
                u, v = i/nu, j/nv; h = s.bvh.ray_cast(V((3*l, a+(b-a)*u, za+(zb-za)*v)), V((-l, 0, 0))); vs.append(h[0]+h[1]*math.copysign(d, h[1].x*l)); uv.append((u, v))
        W = nu+1; fs = [(j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i) for j in range(nv) for i in range(nu)]; P.ab.add(P.npr); P.add(vs, fs, '#uv', [[tex.uv_rect(tex.ROT[k][1], *uv[i]) for i in f] for f in fs])
def boca(P, o, r):
    """corona y anima del canon: superficie abierta, orientada a mano hacia -Y"""
    i = len(P.f); P.lathe(o, (0, -1, 0), [(r, 0), (r*.62, .001), (r*.60, -.10), (0, -.10)], 18, 'negro', False); a, b, c = (V(P.v[k]) for k in P.f[i][:3]); P.ab.add(P.pr[i])
    if ((b-a).cross(c-b)).dot(P.M.to_3x3() @ V((0, -1, 0))) < 0: P.f[i:] = [f[::-1] for f in P.f[i:]]
def tubo(P, y, z, tramos, col=G):
    """canon horizontal hacia -Y: tramos = [(distancia a la torre, radio)]; acaba con el anima negra"""
    P.lathe((0, y, z), (0, -1, 0), [(r, d) for d, r in tramos], 18, col, False); d, r = tramos[-1]; boca(P, (0, y-d, z), r) if P.lv == 0 else P.cyl((0, y-d+.02, z), (0, y-d+.001, z), r*.98, 14, 'negro')
def asa(P, a, b, h, out, r=.010, col=G):
    if P.lv == 0: a = V(a); b = V(b); o = V(out)*h; P.tube([a, a+o*.75, a.lerp(b, .22)+o, a.lerp(b, .78)+o, b+o*.75, b], r, 4, col)
def cable(P, pts, r=.016, col='cable'):
    if P.lv == 0: P.tube(pts, r, 5, col, bend=.12, seg=3)
def faros(P, x, y, z, d=.17, guarda=True):
    """pareja de faros con su defensa de tubo"""
    for e in (-.5, .5):
        c = V((x+e*d, y, z)); P.cyl(c+V((0, .10, 0)), c, .072, 12, G); P.cyl(c+V((0, .001, 0)), c+V((0, -.006, 0)), .062, 12, 'faro')
    if P.lv == 0 and guarda:
        for yy in (y-.07, y+.05): P.tube([(x-d-.03, yy, z-.13), (x-d-.03, yy, z+.12), (x+d+.03, yy, z+.12), (x+d+.03, yy, z-.13)], .013, 5, G, bend=.05, seg=1)
def cable_gancho(P, x, y, z, s):
    if P.lv < 2: P.box((x-.06, y-.03, z-.05), (x+.06, y+.03, z+.05), G, .008); P.tube([(x-.045, y, z), (x-.045, y+s*.12, z-.02), (x+.045, y+s*.12, z-.02), (x+.045, y, z)], .020, 6, 'hierro', bend=.04, seg=2)
def tapas(P, x, y, z, a, b, n=(1, 1)): reja(P, (x-a, y-b, z), (x+a, y-b, z), (x+a, y+b, z), (x-a, y+b, z), 'REJA', (0, 0, 1), *n)

# ================= AMX-30E (medido en planos del AMX-30 y en fotos del carro del museo de El Goloso) =================
AMX = dict(n='AMX-30E', tipo='amx', xc=1.265, wc=.57, wr=.16, e1=.035, e=.075, nl=83, xh=.95, circ=[(-2.76, .76, .29), (-1.95, .445, .37), (-1.05, .445, .37), (-.055, .445, .37), (.845, .445, .37), (1.84, .445, .37), (2.72, .77, .29), (-1.46, .945, .105), (1.96, .945, .105)])
def amx(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; C = AMX; c = C['circ']; cadena(P, C)
    for y, z, r in c[1:6]: rueda(P, C, y, z, r, 'AMX', d2, fondo=.10)
    rueda(P, C, *c[0], 'TEN', d2, fondo=.03); pinon(P, C, *c[6], 12)
    for y in (-1.46, -.60, .35, 1.22, 1.96): rodillo(P, C, y, .945, .105)
    # casco: morro fundido, panza y techo
    P.prism([(-2.05, .45), (-2.72, .60), (-2.98, .80), (-3.04, .93), (-2.98, 1.03), (-2.70, 1.12), (-1.70, 1.44), (-1.55, 1.46), (1.2, 1.46), (1.3, 1.50), (2.96, 1.50), (3.04, 1.42), (3.04, .92), (2.70, .47), (2.5, .45)], 'x', -.95, .95, G)
    for s in (1, -1):
        b = lambda x: s*x; se = lambda y, x1, zt, xt: [(b(.94), y, 1.19), (b(x1), y, 1.19), (b(x1), y, 1.24), (b(xt), y, zt), (b(.94), y, zt)]
        P.loft([se(-2.35, 1.40, 1.25, 1.30), se(-1.72, 1.50, 1.44, 1.22), se(-1.30, 1.52, 1.48, 1.22), se(1.40, 1.52, 1.48, 1.22)], G)          # costado inclinado sobre las cadenas
        P.prism([(-3.22, 1.02), (-3.17, 1.10), (-3.03, 1.17), (-2.85, 1.195), (2.90, 1.195), (3.06, 1.17), (3.17, 1.07), (3.20, .95), (3.185, .95), (3.15, 1.06), (3.05, 1.15), (2.90, 1.175), (-2.85, 1.175), (-3.02, 1.15), (-3.155, 1.085), (-3.205, 1.01)], 'x', b(.95), b(1.55), G)           # guardabarros
        if d2: P.prism([(-3.21, 1.02), (-3.0, 1.17), (-2.4, 1.18), (-2.4, 1.10), (-2.9, 1.05), (-3.1, .80)], 'x', b(.955), b(.975), G)
        # escape: silencioso bajo una jaula de malla
        P.prism([(b(1.0), 1.19), (b(1.53), 1.19), (b(1.53), 1.24), (b(1.30), 1.52), (b(1.0), 1.52)], 'y', 1.50, 2.78, G); y0, y1 = 1.56, 2.72
        reja(P, (b(1.531), y0, 1.255), (b(1.531), y1, 1.255), (b(1.318), y1, 1.514), (b(1.318), y0, 1.514), 'MALLA', (s, 0, .8), 1 if lv == 2 else 4, 1); reja(P, (b(1.04), y0, 1.524), (b(1.29), y0, 1.524), (b(1.29), y1, 1.524), (b(1.04), y1, 1.524), 'MALLA', (0, 0, 1), 1, 1 if lv == 2 else 4)
        P.cyl((b(1.42), 1.62, 1.255), (b(1.42), 2.92, 1.255), .075, 12, B); P.cyl((b(1.42), 2.90, 1.255), (b(1.42), 3.02, 1.255), .035, 8, 'negro')
        # eslabones de repuesto en el costado
        for i in range((8, 4, 0)[lv]):
            y = -.88+i*.27*(1 if d1 else 2); q = lambda x, z, y=y: V((b(x), y, z)); P.viga(V((b(1.44), y, 1.345)), V((b(1.44), y+(.24 if d1 else .5), 1.345)), .17, .05, (s*.62, 0, .78), A, .006)
            for e in (.06, .18) if d1 else (): P.bolt((b(1.475), y+e, 1.375), (s*.62, 0, .78), .022, 'hierro')
        faros(P, b(1.13), -2.60, 1.31); P.box((b(1.32), -2.50, 1.19), (b(1.44), -2.42, 1.26), 'negro', .005) if d2 else None
        cable_gancho(P, b(.62), -3.0, .84, -1); cable_gancho(P, b(.62), 3.06, .80, 1)
        if d2:
            P.box((b(1.05), 3.02, 1.24), (b(1.22), 3.05, 1.33), 'negro', .004); P.box((b(1.07), 3.049, 1.255), (b(1.13), 3.056, 1.315), 'piloto', 0); P.box((b(1.14), 3.049, 1.255), (b(1.20), 3.056, 1.315), 'faro', 0)
            for y in (-1.95, -1.05, -.055, .845, 1.84): P.viga((b(.93), y-.32, .60), (b(1.0), y, .445), .13, .10, (s, 0, 0), B, .01)                                                   # brazos de suspension
            for y in (-1.62, 1.50): P.cyl((b(1.02), y, .72), (b(1.02), y+.18, 1.02), .055, 8, B)
            for y in (-1.66, -1.46): P.cyl((b(1.30), y, 1.40), (b(1.30), y+.02, 1.40+.001), .05, 10, G)
        if d1: P.tube([(b(1.49), .95, 1.30), (b(1.49), 1.42, 1.30)], .014, 5, 'madera'); P.cyl((b(1.21), -2.38, 1.24), (b(1.21), -1.96, 1.40), .055, 10, G)
    cable(P, [(-.62, -2.98, .98), (-.80, -2.55, 1.20), (-.45, -2.10, 1.335), (.45, -2.10, 1.335), (.80, -2.55, 1.20), (.62, -2.98, .98)])
    # puesto del conductor, a la izquierda
    P.cyl((.56, -1.52, 1.44), (.56, -1.52, 1.50), .34, 20, G, bev=.012 if d1 else 0)
    for x, a in ((.30, .5), (.56, 0), (.82, -.5)) if d2 else (): c0 = V((x, -1.86+abs(a)*.10, 1.47)); R = Matrix.Rotation(-a*.8, 3, 'Z'); P.box(c0-V((.10, .05, .05)), c0+V((.10, .05, .05)), G, .008, R=R); d = R @ V((0, -1, 0)); P.box(c0+d*.052-V((.075, .004, .025)), c0+d*.052+V((.075, .004, .025)), 'vidrio', 0, R=R)
    if d1:
        for x in (-.55, -.15): P.box((x-.14, -1.78, 1.415), (x+.14, -1.55, 1.468), G, .01)
        P.box((-.75, -2.36, 1.235), (-.25, -2.05, 1.245), G, 0, R=Matrix.Rotation(math.atan(.32), 3, 'X'))
    # cubierta del motor
    for x in (-.5, .5): tapas(P, x, 1.58, 1.506, .36, .20, (3, 1) if d2 else (1, 1)); P.box((x-.40, 1.34, 1.48), (x+.40, 1.37, 1.53), G, .004) if d2 else None
    P.cyl((0, 2.38, 1.49), (0, 2.38, 1.545), .37, 22, G); tapas(P, 0, 2.38, 1.549, .24, .24, (2, 1)); P.cyl((0, 2.38, 1.545), (0, 2.38, 1.575), .07, 10, G) if d2 else None
    for x in (-.70, .70): tapas(P, x, 2.38, 1.506, .20, .44, (2, 2) if d2 else (1, 1))
    for y in (1.86, 2.88) if d2 else (): P.box((-.92, y-.015, 1.49), (.92, y+.015, 1.525), G, .004)
    # trasera: telefono, caja, bidones y enganche
    if d2:
        P.box((-.90, 3.03, 1.05), (-.52, 3.20, 1.42), G, .03); P.box((.50, 3.03, 1.10), (.88, 3.22, 1.44), G, .03); P.box((-.30, 3.03, 1.12), (.30, 3.07, 1.40), G, .008); P.box((-.16, 3.03, .66), (.16, 3.16, .86), G, .02)
        P.tube([(0, 3.14, .76), (0, 3.30, .78), (0, 3.34, .86), (0, 3.27, .92)], .034, 8, 'hierro', bend=.05); P.box((-.42, 3.06, .95), (-.08, 3.075, 1.03), 'blanco', 0)
    else: P.box((-.9, 3.03, .9), (.9, 3.18, 1.42), G)
    rotulo(P, 'P30', (-.25, 3.079 if d2 else 3.185, .95), (-.60, 3.079 if d2 else 3.185, .95), (-.60, 3.079 if d2 else 3.185, 1.025), (-.25, 3.079 if d2 else 3.185, 1.025), (0, 1, 0)) if not d2 else rotulo(P, 'P30', (-.09, 3.078, .955), (-.41, 3.078, .955), (-.41, 3.078, 1.025), (-.09, 3.078, 1.025), (0, 1, 0))
    rotulo(P, 'P30', (-.17, -3.047, .885), (.17, -3.047, .885), (.17, -3.040, .955), (-.17, -3.040, .955), (0, -1, 0))
    # torre
    P.cyl((0, -.05, 1.45), (0, -.05, 1.54), 1.02, 30, B)
    T = Torre([(-1.52, .72, .52, 1.55, 1.92), (-1.36, .90, .57, 1.51, 1.98), (-.92, 1.10, .72, 1.50, 2.10), (-.37, 1.19, .82, 1.50, 2.17), (.46, 1.17, .80, 1.50, 2.17), (1.01, 1.0, .68, 1.54, 2.09), (1.40, .74, .52, 1.62, 2.0), (1.62, .54, .40, 1.68, 1.97)], 1.15); T.malla(P, G, (17, 9, 6)[lv])
    mz = 1.70; n = (20, 14, 8)[lv]; se = lambda y, w, h, zc, k=3.2: [(w*math.copysign(abs(cos(t))**(2/k), cos(t)), y, zc+h*math.copysign(abs(sin(t))**(2/k), sin(t))) for t in [2*pi*i/n for i in range(n)]]
    P.loft([se(-2.10, .15, .13, mz, 2), se(-2.02, .30, .19, mz, 2.4), se(-1.86, .50, .225, mz), se(-1.66, .60, .235, mz+.005), se(-1.44, .62, .235, mz+.01)], G)                 # mantelete
    if d2: P.loft([se(-1.545, .635, .25, mz+.01), se(-1.50, .645, .26, mz+.01), se(-1.42, .645, .26, mz+.02)], 'lona'); P.lathe((.36, -1.87, mz+.02), (0, -1, 0), [(.075, 0), (.075, .05), (.05, .055), (.045, .02), (0, .02)], 12, G, False)
    tubo(P, -2.05, mz, [(0, .125), (.05, .150), (.12, .135), (.45, .128), (.52, .112), (1.42, .108), (1.43, .114), (1.46, .114), (1.47, .106), (2.22, .102), (2.23, .108), (2.26, .108), (2.27, .100), (3.12, .096), (3.13, .102), (3.16, .102), (3.17, .094), (3.82, .092), (3.84, .080), (3.96, .078)] if d2 else [(0, .13), (.5, .115), (3.82, .094), (3.96, .078)])
    if d2: P.lathe((0, -2.10, mz), (0, -1, 0), [(.150, 0), (.158, .05), (.145, .12), (.150, .19), (.138, .26), (.142, .33), (.122, .42)], 16, 'lona', False)
    for y in (-5.22, -5.32) if d1 else (): P.lathe((0, y, mz), (0, -1, 0), [(.095, 0), (.0985, .002), (.0985, .055), (.095, .057)], 18, 'amarillo', False)
    # torreta TOP-7 del jefe, a la derecha
    cx, cy = -.46, .06; m = 10 if d2 else 8; r = lambda R, z, ph=.31: [(cx+R*cos(2*pi*i/m+ph), cy+R*sin(2*pi*i/m+ph), z) for i in range(m)]
    P.cyl((cx, cy, 2.05), (cx, cy, 2.22), .55, 22, G, r2=.50); P.loft([r(.50, 2.21), r(.50, 2.26), r(.45, 2.43), r(.41, 2.47)], G); P.cyl((cx, cy, 2.46), (cx, cy, 2.51), .34, 18, G)
    for i in range(m if d2 else 0):
        a = 2*pi*(i+.5)/m+.31; d = V((cos(a), sin(a), 0)); u = V((-sin(a), cos(a), 0)); f = lambda t, z: V((cx, cy, 0))+d*((.50-(z-2.26)*.294)*cos(pi/m)+.004)+u*t+V((0, 0, z)); P.chapa(f(-.105, 2.285), f(.105, 2.285), f(.095, 2.395), f(-.095, 2.395), 1, 1, 'vidrio', d)
    P.box((cx-.13, cy-.44, 2.44), (cx+.13, cy-.24, 2.64), G, .015); P.box((cx-.095, cy-.447, 2.50), (cx+.095, cy-.438, 2.61), 'vidrio', 0)
    if d2:                                                          # proyector y ametralladora MG
        P.box((cx-.36, cy-.42, 2.50), (cx-.13, cy-.30, 2.58), G, .01); P.lathe((cx-.27, cy-.34, 2.72), (0, -1, 0), [(.05, 0), (.105, .06), (.12, .14), (.12, .18), (.105, .185)], 16, G); P.cyl((cx-.27, cy-.524, 2.72), (cx-.27, cy-.53, 2.72), .10, 16, 'faro')
        P.box((cx-.41, cy-.62, 2.51), (cx-.34, cy-.16, 2.60), 'arma', .008); P.cyl((cx-.375, cy-.60, 2.565), (cx-.375, cy-1.10, 2.565), .022, 8, 'arma'); P.cyl((cx-.375, cy-1.09, 2.565), (cx-.375, cy-1.16, 2.565), .014, 6, 'arma')
    # techo: escotilla del cargador, periscopios, telemetro, ganchos
    P.cyl((.45, -.02, 2.16), (.45, -.02, 2.22), .29, 18, G, bev=.012 if d1 else 0); P.box((.34, -.52, 2.13), (.60, -.34, 2.27), G, .015) if d2 else None; P.box((.37, -.527, 2.19), (.57, -.518, 2.255), 'vidrio', 0) if d2 else None
    if d2: P.box((-.66, -.86, 2.08), (-.44, -.68, 2.24), G, .015); P.box((-.63, -.867, 2.15), (-.47, -.858, 2.225), 'vidrio', 0); P.cyl((.12, -.42, 2.17), (.12, -.42, 2.23), .10, 12, G)
    for s in (1, -1):
        P.cyl((s*.72, -.80, 2.0), (s*1.02, -.80, 2.0), .125, 14, G); P.box((s*1.0, -.93, 1.88), (s*1.10, -.67, 2.12), G, .03) if d2 else None; P.box((s*1.06, -.935, 1.95), (s*1.02, -.928, 2.05), 'vidrio', 0) if d1 else None
        for y, a in ((1.20, .2), (1.36, .2)) if d2 else (): b0 = T.pt(y, .62, s, .05); P.cyl(b0+V((0, -.10, -.06)), b0+V((s*.05, .13, .13)), .048, 10, G)                                 # lanzafumigenos
        if d2:                                                      # barandilla portaequipo
            L = [T.pt(y, .60, s, .20) for y in ((-.45, .0, .45, .85, 1.25) if d1 else (-.45, .45, 1.25))]; P.tube([T.pt(-.52, .6, s)]+L+[T.pt(1.42, .55, s)], .011, 5, G)
            for y in np.linspace(-.35, 1.2, 6) if d1 else (): P.tube([T.pt(y, .60, s, .20), T.pt(y, .36, s, .17), T.pt(y, .22, s, .0)], .010, 4, G)
        T.numero(P, 'N30', -1.12, -.70, .26, .56, s)
        for y in (-1.05, .95) if d1 else (): asa(P, T.pt(y-.05, .97, s), T.pt(y+.05, .97, s), .06, (s*.4, 0, 1), .014)
    # cesto trasero
    P.box((-.50, 1.45, 1.70), (.50, 2.06, 1.95), G, .02); reja(P, (.42, 2.062, 1.74), (-.42, 2.062, 1.74), (-.42, 2.062, 1.91), (.42, 2.062, 1.91), 'MALLA', (0, 1, 0), 3 if d2 else 1, 1)
    if d2: P.cyl((.62, 1.20, 2.03), (.62, 1.20, 2.12), .04, 8, G); P.cyl((-.10, 1.30, 2.02), (-.10, 1.30, 2.11), .04, 8, G); P.cyl((.62, 1.20, 2.12), (.62, 1.20, 2.40), .010, 5, 'negro')

# ================= CARROS NORTEAMERICANOS =================
def torreta_us(P, cx, cy, z, r):
    """cupula del jefe con visores de vidrio y el soporte de la ametralladora, desmontada para viajar"""
    lv = P.lv; d2 = lv < 2; P.lathe((cx, cy, z-.06), (0, 0, 1), [(r*1.08, 0), (r*1.04, .09), (r*.98, .11), (r*.80, .19), (r*.66, .22), (r*.60, .26), (0, .28)] if d2 else [(r*1.06, 0), (r*.98, .11), (r*.62, .25), (0, .27)], 24, G)
    for i in range(5 if d2 else 0):
        a = pi/2+.75+(2*pi-1.5)*i/4; d = V((cos(a), sin(a), .75)).normalized(); u = V((-sin(a), cos(a), 0)); w = d.cross(u); c = V((cx+r*.90*cos(a), cy+r*.90*sin(a), z+.098)); P.chapa(*[c+d*.006+u*p*.12*r/.45+w*q*.034 for p, q in ((-1, -1), (1, -1), (.85, 1), (-.85, 1))], 1, 1, 'vidrio', d)
    if d2:
        P.box((cx-.13, cy-r*.62-.08, z+.14), (cx+.13, cy-r*.62+.09, z+.27), G, .015); P.box((cx-.10, cy-r*.62-.087, z+.18), (cx+.10, cy-r*.62-.078, z+.25), 'vidrio', 0)
        for e in (-.12, .12): P.box((cx+e-.025, cy+r*.35, z+.17), (cx+e+.025, cy+r*1.12, z+.21), G, .006)
        P.cyl((cx-.20, cy+r*1.08, z+.17), (cx+.20, cy+r*1.08, z+.17), .035, 8, G)
def rejillas_us(P, y0, y1, w, z, n, m=2):
    for i in range(n):
        a = y0+(y1-y0)*i/n; b = y0+(y1-y0)*(i+1)/n
        for s in (1, -1): tapas(P, s*w/2, (a+b)/2, z, w/2-.03, (b-a)/2-.02, (3 if P.lv < 2 else 1, 1)); P.box((s*.02, b-.03, z-.02), (s*w, b-.005, z+.02), G, 0) if P.lv < 2 else None
def bajos_us(P, C, ys, am):
    for s in (1, -1):
        for y in ys: P.viga((s*(C['xh']-.02), y-.30, C['circ'][1][1]+.10), (s*(C['xc']-.25), y, C['circ'][1][1]), .13, .10, (s, 0, 0), B, .01); P.box((s*(C['xh']-.01), y-.10, .78), (s*(C['xh']+.10), y+.10, .92), B, .01)
        for y, e in am: P.cyl((s*(C['xc']-.24), y, .55), (s*(C['xc']-.24), y+e*.24, C['zg']-.28), .05, 8, B)
M47 = dict(n='M-47', tipo='us', xc=1.397, wc=.58, wr=.135, e1=.045, e=.091, nl=86, xh=1.04, zg=1.40, circ=[(-2.62, .92, .345)]+[(y, .434, .343) for y in (-2.058, -1.273, -.528, .21, .962, 1.695)]+[(2.71, .92, .31), (2.26, .583, .19), (-1.604, 1.08, .185), (-.107, 1.08, .185), (1.37, 1.08, .185)])
def m47(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; C = M47; c = C['circ']; cadena(P, C)
    for y, z, r in c[:7]: rueda(P, C, y, z, r, 'US', d2)
    pinon(P, C, *c[7], 13); rueda(P, C, *c[8], 'US', d1, .10, .03)
    for y, z, r in c[9:]: rodillo(P, C, y, z, r)
    if d2: bajos_us(P, C, (-2.058, -1.273, -.528, .21, .962, 1.695), ((-2.15, -1), (-1.45, -1), (.80, -1), (1.55, -1)))
    # casco fundido
    n = (12, 8, 4)[lv]; se = lambda y, w, z0, z1, b, f=.55: [(-w*.78, y, z0), (w*.78, y, z0), (w, y, z0+.10), (w, y, z1-b*1.6), (w*(.70+f*.3), y, z1-b*.5), (w*f, y, z1), (-w*f, y, z1), (-w*(.70+f*.3), y, z1-b*.5), (-w, y, z1-b*1.6), (-w, y, z0+.10)]
    P.loft([se(-3.03, .90, .97, 1.13, .03), se(-2.95, 1.00, .86, 1.23, .05), se(-2.60, 1.04, .64, 1.42, .07), se(-2.25, 1.04, .50, 1.58, .08), se(-1.95, 1.04, .48, 1.68, .08), se(-1.60, 1.04, .48, 1.70, .06), se(.80, 1.04, .48, 1.70, .03, .75), se(1.0, 1.04, .48, 1.70, .02, .93), se(2.25, 1.04, .50, 1.70, .02, .93), se(2.68, .97, .60, 1.69, .03, .93), se(2.97, .76, .82, 1.60, .05, .85)], G)
    P.cyl((0, -.42, 1.68), (0, -.42, 1.76), 1.03, 30, G)
    for s in (1, -1):
        b = lambda x: s*x; zg = C['zg']
        P.prism([(-3.20, 1.03), (-3.17, 1.18), (-3.05, 1.31), (-2.86, 1.385), (-2.60, zg), (2.60, zg), (2.95, 1.36), (3.19, 1.17), (3.18, 1.155), (2.94, 1.34), (2.60, zg-.02), (-2.60, zg-.02), (-2.85, 1.365), (-3.035, 1.29), (-3.15, 1.17), (-3.18, 1.03)], 'x', b(1.04), b(1.756), G)
        # cofres de herramientas y silenciosos
        for y0, y1, z1 in ((-1.72, -.96, 1.575), (-.92, .90, 1.595), (.94, 2.36, 1.60)):
            P.prism([(b(1.06), zg), (b(1.735), zg), (b(1.735), z1-.06), (b(1.62), z1), (b(1.06), z1)], 'y', y0, y1, G)
            for y in (y0+.15, y1-.15) if d1 else (): P.box((b(1.728), y-.03, z1-.13), (b(1.745), y+.03, z1-.05), G, .004); asa(P, (b(1.40), y-.05, z1), (b(1.40), y+.05, z1), .03, (0, 0, 1), .008) if y < (y0+y1)/2 else None
            if d1: P.box((b(1.10), y0+.06, z1-.001), (b(1.60), y1-.06, z1+.008), G, 0)
        P.cyl((b(1.36), 2.36, 1.50), (b(1.36), 2.54, 1.50), .05, 10, 'hierro'); P.cyl((b(1.36), 2.541, 1.50), (b(1.36), 2.545, 1.50), .04, 10, 'negro')
        faros(P, b(.84), -2.80, 1.46, .16); cable_gancho(P, b(.36), -2.93, 1.24, -1); cable_gancho(P, b(.45), 2.96, .92, 1)
        if d2:
            c0 = V((b(.58), -1.66, 1.68)); P.cyl(c0, c0+V((0, 0, .045)), .27, 18, G, bev=.01 if d1 else 0); P.box(c0+V((-.10, -.12, .03)), c0+V((.10, .02, .12)), G, .012); P.box(c0+V((-.08, -.127, .06)), c0+V((.08, -.118, .11)), 'vidrio', 0)
            P.box((b(.66), 2.93, 1.30), (b(.80), 2.99, 1.38), 'negro', .004); P.box((b(.69), 2.989, 1.315), (b(.77), 2.996, 1.365), 'piloto', 0)
        if d1: P.cyl((b(1.70), -.85, 1.46), (b(1.70), .85, 1.46), .016, 6, 'madera' if s > 0 else 'cable')
    if d2: P.lathe((.55, -2.86, 1.33), (0, -1, .1), [(.12, -.06), (.12, .02), (.09, .05), (.05, .06)], 14, G); P.cyl((-.42, -2.72, 1.44), (-.42, -2.72, 1.52), .035, 8, G)
    rejillas_us(P, 1.04, 2.60, .92, 1.704, 3 if d2 else 1)
    if d2:
        P.box((-.11, 2.45, 1.70), (-.05, 2.75, 1.86), G, .006); P.box((.05, 2.45, 1.70), (.11, 2.75, 1.86), G, .006); P.box((-.14, 2.60, 1.84), (.14, 2.72, 1.92), G, .01)                                        # cuna del canon para marcha
        P.box((-.52, 2.95, 1.18), (.10, 3.03, 1.50), G, .012); P.box((-.12, 2.96, .82), (.12, 3.10, 1.02), G, .02); P.tube([(0, 3.08, .92), (0, 3.20, .93), (0, 3.24, 1.0), (0, 3.17, 1.05)], .032, 8, 'hierro', bend=.05)
        cable(P, [(-.45, 3.0, .95), (-.62, 3.02, 1.42), (.30, 3.04, 1.53), (.62, 3.0, 1.30), (.45, 3.0, .95)])
    rotulo(P, 'P47', (.50, 3.003, 1.06), (.16, 3.003, 1.06), (.16, 3.003, 1.13), (.50, 3.003, 1.13), (0, 1, 0)); P.box((.14, 2.93, 1.045), (.52, 3.0, 1.145), G, .004); rotulo(P, 'P47', (-.17, -3.034, 1.03), (.17, -3.034, 1.03), (.17, -3.034, 1.10), (-.17, -3.034, 1.10), (0, -1, 0))
    # torre
    T = Torre([(-1.84, .56, .42, 1.80, 2.36), (-1.70, .74, .48, 1.76, 2.50), (-1.55, .86, .54, 1.75, 2.60), (-1.37, .97, .61, 1.74, 2.67), (-.80, 1.14, .73, 1.73, 2.70), (.05, 1.13, .75, 1.73, 2.70), (.45, .96, .71, 1.80, 2.69), (.75, .82, .67, 1.97, 2.67), (1.05, .71, .62, 2.08, 2.63), (1.27, .60, .56, 2.13, 2.58)], 1.45); T.malla(P, G, (17, 9, 6)[lv]); mz = 2.054
    n = (20, 12, 8)[lv]; se = lambda y, k, z: [(k*.45*math.copysign(abs(cos(t))**.85, cos(t))*(1.08 if sin(t) > 0 else .92), y, z+k*math.copysign(abs(sin(t))**.85, sin(t))*(.40 if sin(t) > 0 else .34)) for t in [2*pi*i/n for i in range(n)]]
    P.loft([se(-2.20, .32, mz), se(-2.16, .50, mz+.005), se(-2.06, .76, mz+.03), se(-1.93, .94, mz+.07), se(-1.78, 1.03, mz+.095), se(-1.60, 1.06, mz+.10)], G)                                                                                    # mantelete
    if d2: P.cyl((-.24, -1.90, 2.22), (-.24, -2.12, 2.22), .045, 10, G); [P.lathe((e, -1.80, 2.46), (0, -1, 0), [(.07, 0), (.07, .06), (.04, .06)], 10, G) for e in (-.25, .25)]
    for a in np.linspace(-1.0, 4.14, 9) if d1 else (): P.bolt((.56*cos(a), -1.75+.12*abs(cos(a)), mz+.12+.42*sin(a)), (.5*cos(a), -1, .4*sin(a)), .020, G)
    tubo(P, -2.10, mz, [(0, .125), (.10, .115), (.60, .088), (.62, .078), (2.10, .070), (2.11, .100), (2.80, .100), (2.81, .070), (2.86, .070), (2.88, .085), (2.93, .085)] if d2 else [(0, .12), (.6, .085), (2.10, .072), (2.11, .10), (2.80, .10), (2.81, .07), (2.93, .08)])
    P.cyl((-.17, -5.12, mz), (.17, -5.12, mz), .098, 14, G) if d2 else P.box((-.16, -5.2, mz-.09), (.16, -5.03, mz+.09), G)                                                                # deflector en T
    if d2: [P.cyl((e*.168, -5.12, mz), (e*.173, -5.12, mz), .080, 12, 'negro') for e in (1, -1)]; P.cyl((0, -5.20, mz), (0, -5.222, mz), .07, 12, 'negro')
    P.lathe((0, -4.60, mz), (0, -1, 0), [(.100, 0), (.103, .002), (.103, .07), (.100, .072)], 18, 'amarillo', False) if d1 else None
    torreta_us(P, -.46, -.10, 2.70, .46); P.cyl((.42, -.42, 2.69), (.42, -.42, 2.75), .33, 18, G, bev=.012 if d1 else 0); P.lathe((0, .92, 2.62), (0, 0, 1), [(.24, 0), (.24, .07), (.20, .10), (0, .11)], 20, G)
    if d2:
        P.box((.10, -1.02, 2.68), (.34, -.80, 2.79), G, .012); P.box((.13, -1.027, 2.72), (.31, -1.018, 2.775), 'vidrio', 0); P.box((-.58, -1.02, 2.66), (-.34, -.80, 2.80), G, .012); P.box((-.55, -1.027, 2.72), (-.37, -1.018, 2.785), 'vidrio', 0)
        P.cyl((-.05, -.48, 2.71), (-.05, -.48, 2.93), .035, 8, G); P.box((-.10, -.53, 2.92), (.0, -.43, 3.0), 'hierro', .008)                                                               # soporte de la 12,70
        for x, y in ((-.36, .98), (.36, .98)): P.cyl((x, y, 2.62), (x, y, 2.71), .035, 8, G)
        P.cyl((.36, .98, 2.71), (.36, .98, 2.95), .009, 5, 'negro')
    for s in (1, -1):
        P.lathe((s*.66, -1.16, 2.50), (s, 0, 0), [(.13, 0), (.13, .20), (.10, .26), (.055, .27)], 14, G); P.cyl((s*.925, -1.16, 2.50), (s*.934, -1.16, 2.50), .055, 10, 'vidrio') if d2 else None         # telemetro
        for h, y0, y1 in ((.80, -.70, 1.05), (.62, -.85, 1.05)) if d2 else ():
            P.tube([T.pt(y0-.08, h, s)]+[T.pt(y, h, s, .10) for y in np.linspace(y0, y1, 4 if d1 else 2)]+[T.pt(y1+.08, h, s)], .012, 5, G)
            for y in np.linspace(y0+.2, y1-.2, 3) if d1 else (): P.cyl(T.pt(y, h, s), T.pt(y, h, s, .10), .010, 4, G)
        T.numero(P, 'N47', -.35, .12, .30, .53, s)
        for y in (-1.25, .85) if d1 else (): asa(P, T.pt(y-.05, .98, s), T.pt(y+.05, .98, s), .07, (s*.4, 0, 1), .016)
        if d2: P.box((s*.36, 1.24, 2.16), (s*.60, 1.50, 2.56), G, .015); P.box((s*.38, 1.50, 2.20), (s*.58, 1.508, 2.52), 'lona', 0)                                                          # bidones
    P.box((-.34, 1.24, 2.14), (.34, 1.66, 2.50), G, .02); P.box((-.58, 1.24, 2.10), (.58, 1.68, 2.13), G, .004)
M41 = dict(n='M-41', tipo='us', xc=1.302, wc=.533, wr=.12, e1=.040, e=.087, nl=75, xh=.98, zg=1.36, circ=[(-2.353, .84, .30)]+[(y, .407, .32) for y in (-1.707, -.90, -.093, .713, 1.513)]+[(2.32, .92, .27), (-1.18, 1.06, .13), (.20, 1.06, .13), (1.287, 1.06, .13)])
def m41(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; C = M41; c = C['circ']; cadena(P, C)
    for y, z, r in c[:6]: rueda(P, C, y, z, r, 'US', d2)
    pinon(P, C, *c[6], 12)
    for y, z, r in c[7:]: rodillo(P, C, y, z, r)
    if d2: bajos_us(P, C, (-1.707, -.90, -.093, .713, 1.513), ((-1.62, 1), (-.80, 1), (1.62, 1)))
    # casco soldado, de chapas planas
    P.prism([(-2.05, .42), (-2.72, 1.02), (-2.70, 1.06), (-1.62, 1.60), (1.45, 1.60), (1.75, 1.56), (2.70, 1.48), (2.74, 1.40), (2.74, .95), (2.35, .44)], 'x', -.98, .98, G); P.cyl((0, -.42, 1.58), (0, -.42, 1.72), .98, 28, G)
    for s in (1, -1):
        b = lambda x: s*x; zg = C['zg']
        P.prism([(-2.90, 1.10), (-2.80, 1.22), (-2.60, 1.32), (-2.40, zg), (2.35, zg), (2.65, 1.30), (2.84, 1.14), (2.83, 1.125), (2.64, 1.28), (2.35, zg-.02), (-2.40, zg-.02), (-2.59, 1.30), (-2.785, 1.205), (-2.885, 1.09)], 'x', b(.98), b(1.599), G)
        for y0, y1, z0, z1 in ((-1.62, -.46, 1.50, 1.60), (-.42, 1.16, 1.60, 1.60), (1.20, 2.25, 1.60, 1.53)):                                                                        # cofres con aspas de refuerzo
            P.loft([[(b(1.0), y, zg), (b(1.58), y, zg), (b(1.58), y, z-.03), (b(1.55), y, z), (b(1.0), y, z)] for y, z in ((y0, z0), (y1, z1))], G)
            if d1:
                for a, d in (((y0+.10, zg+.03), (y1-.10, z1-.05)), ((y0+.10, z0-.05), (y1-.10, zg+.03))): P.viga((b(1.582), *a), (b(1.582), *d), .022, .012, (s, 0, 0), G, 0)
                for y in (y0+.18, y1-.18): P.box((b(1.576), y-.025, zg+.13 if y0 > -1.6 else zg+.08), (b(1.594), y+.025, zg+.19 if y0 > -1.6 else zg+.13), G, .003)
        P.cyl((b(1.28), 2.24, 1.44), (b(1.28), 2.46, 1.44), .05, 10, 'hierro'); P.cyl((b(1.28), 2.461, 1.44), (b(1.28), 2.465, 1.44), .04, 10, 'negro')
        faros(P, b(.70), -2.52, 1.38, .16); P.box((b(.52), -2.50, 1.16), (b(.88), -2.42, 1.26), G, .006); cable_gancho(P, b(.40), -2.66, .92, -1); cable_gancho(P, b(.42), 2.76, .84, 1)
        if d2: P.box((b(.66), 2.72, 1.16), (b(.84), 2.77, 1.25), 'negro', .004); P.box((b(.70), 2.769, 1.175), (b(.80), 2.776, 1.235), 'piloto', 0); reja(P, (b(.95), 2.744, 1.28), (b(.55), 2.744, 1.28), (b(.55), 2.744, 1.40), (b(.95), 2.744, 1.40), 'REJA', (0, 1, 0))
        if d1: P.tube([(b(1.585), -1.5, 1.42), (b(1.592), -.6, 1.40), (b(1.592), .5, 1.42), (b(1.585), 1.1, 1.41)], .014, 5, 'cable')
    P.cyl((.52, -1.62, 1.585), (.52, -1.62, 1.65), .33, 18, G, bev=.012 if d1 else 0)                                                                                                   # conductor
    for x, a in ((.26, .6), (.52, 0), (.78, -.6)) if d2 else (): c0 = V((x, -1.90+abs(a)*.12, 1.58)); R = Matrix.Rotation(-a, 3, 'Z'); P.box(c0-V((.09, .05, .06)), c0+V((.09, .05, .06)), G, .008, R=R); d = R @ V((0, -1, 0)); P.box(c0+d*.052-V((.07, .004, .0)), c0+d*.052+V((.07, .004, .045)), 'vidrio', 0, R=R)
    rejillas_us(P, .75, 1.72, .92, 1.612, 2 if d2 else 1); P.box((-.56, 1.86, 1.50), (.56, 2.66, 1.53), G, .006, R=Matrix.Rotation(-math.atan(.084), 3, 'X'))
    if d2: P.tube([(-.10, 2.1, 1.53), (-.10, 2.1, 1.64), (.10, 2.1, 1.64), (.10, 2.1, 1.53)], .02, 6, G, bend=.03); P.box((-.12, 2.72, .72), (.12, 2.86, .92), G, .02); P.tube([(0, 2.84, .82), (0, 2.94, .83), (0, 2.98, .90), (0, 2.92, .95)], .03, 8, 'hierro', bend=.05); P.viga((-.75, 2.76, 1.08), (.55, 2.76, 1.14), .05, .04, (0, 1, 0), 'hierro', .006)
    P.box((-.19, 2.73, 1.255), (.19, 2.755, 1.355), G, .004); rotulo(P, 'P41', (.17, 2.758, 1.27), (-.17, 2.758, 1.27), (-.17, 2.758, 1.34), (.17, 2.758, 1.34), (0, 1, 0)); u = V((0, 1.10, .54)).normalized(); q = V((0, -2.66, 1.08)); o = V((0, -.54, 1.10)).normalized()*.004; rotulo(P, 'P41', q+o+V((-.17, 0, 0)), q+o+V((.17, 0, 0)), q+o+u*.075+V((.17, 0, 0)), q+o+u*.075+V((-.17, 0, 0)), (0, -.4, 1))
    # torre alargada
    T = Torre([(-1.80, .60, .48, 1.80, 2.18), (-1.60, .70, .52, 1.74, 2.24), (-1.25, .84, .58, 1.70, 2.34), (-.42, 1.13, .76, 1.70, 2.47), (.18, 1.03, .76, 1.70, 2.48), (.71, .84, .69, 1.82, 2.47), (1.0, .74, .62, 1.89, 2.46), (1.55, .50, .44, 1.92, 2.43)], 1.0); T.malla(P, G, (19, 9, 6)[lv]); mz = 1.99
    n = (20, 12, 8)[lv]; se = lambda y, w, h, z, k=4: [(w*math.copysign(abs(cos(t))**(2/k), cos(t)), y, z+h*math.copysign(abs(sin(t))**(2/k), sin(t))) for t in [2*pi*i/n+pi/n for i in range(n)]]
    P.loft([se(-2.0, .36, .15, mz), se(-1.95, .46, .195, mz), se(-1.82, .54, .225, mz), se(-1.66, .57, .235, mz+.005)], G)
    if d2: P.cyl((-.30, -1.95, mz+.06), (-.30, -2.03, mz+.06), .04, 10, G); P.lathe((.30, -1.97, mz+.05), (0, -1, 0), [(.05, 0), (.05, .04), (.03, .04), (.03, .0)], 10, G, False)
    tubo(P, -1.96, mz, [(0, .110), (.10, .105), (.12, .074), (2.64, .060), (2.65, .092), (2.95, .092), (2.96, .062), (3.02, .062), (3.04, .075), (3.10, .075)] if d2 else [(0, .10), (.12, .074), (2.64, .06), (2.65, .092), (2.95, .092), (2.96, .062), (3.10, .07)])
    P.cyl((-.15, -5.12, mz), (.15, -5.12, mz), .088, 14, G) if d2 else P.box((-.14, -5.2, mz-.08), (.14, -5.04, mz+.08), G)
    if d2: [P.cyl((e*.148, -5.12, mz), (e*.153, -5.12, mz), .072, 12, 'negro') for e in (1, -1)]; P.cyl((0, -5.19, mz), (0, -5.212, mz), .06, 12, 'negro')
    torreta_us(P, -.40, .16, 2.48, .40); P.cyl((.40, -.10, 2.47), (.40, -.10, 2.52), .28, 18, G, bev=.012 if d1 else 0); P.lathe((0, 1.24, 2.43), (0, 0, 1), [(.22, 0), (.22, .06), (.18, .09), (0, .10)], 18, G)
    if d2:
        P.box((-.52, -.72, 2.40), (-.28, -.48, 2.57), G, .012); P.box((-.49, -.727, 2.48), (-.31, -.718, 2.555), 'vidrio', 0); P.cyl((-.05, -.42, 2.47), (-.05, -.42, 2.70), .032, 8, G); P.box((-.10, -.47, 2.69), (.0, -.37, 2.76), 'hierro', .008)
        for x in (-.30, .30): P.cyl((x, 1.0, 2.44), (x, 1.0, 2.52), .032, 8, G)
        P.cyl((.30, 1.0, 2.52), (.30, 1.0, 2.78), .009, 5, 'negro'); None
    P.box((-.40, 1.53, 1.94), (.40, 1.98, 2.32), G, .015)
    for s in (1, -1):
        T.numero(P, 'N41', -.50, .34, .56, .84, s)
        for y in (-.75, -.20, .75) if d1 else ():
            for h in (.30, .86): asa(P, T.pt(y-.10, h, s), T.pt(y+.10, h, s), .05, (s, 0, .2), .010) if not (h > .8 and -.6 < y < .4) else None
        for y in (-1.45,) if d1 else (): asa(P, T.pt(y-.05, .98, s), T.pt(y+.05, .98, s), .06, (s*.4, 0, 1), .014)
        if d2: P.box((s*.42, 1.50, 1.98), (s*.62, 1.76, 2.34), G, .015); P.tube([T.pt(.45, .72, s), T.pt(.55, .72, s, .08), T.pt(1.35, .72, s, .08), T.pt(1.45, .72, s)], .012, 5, G)

# ================= VEHICULOS ACTUALES: LEOPARDO 2E Y PIZARRO =================
def espejo(L): return L+[(-x, y, z) for x, y, z in L[::-1] if x]
def losas(P, a, b, c, d, out, nu, nv): reja(P, a, b, c, d, 'ERA', out, *((nu, nv) if P.lv < 2 else (max(1, nu//3), max(1, nv//2))))
LEO = dict(n='Leopardo 2E', ang=21, tipo='leo', xc=1.39, wc=.635, wr=.165, e1=.036, e=.08, nl=82, xh=1.07, calzo=G, circ=[(-3.33, .80, .285)]+[(y, .43, .35) for y in (-2.41, -1.55, -.74, .05, .87, 1.71, 2.55)]+[(3.21, .86, .27), (-1.9, 1.02, .08), (0, 1.02, .08), (1.9, 1.02, .08)])
CT = -.585                                       # centro de la torre: sale de comparar el largo con el canon delante y detras
def leopardo(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; C = LEO; c = C['circ']; cadena(P, C)
    for y, z, r in c[1:8]: rueda(P, C, y, z, r, 'LEO', d2, fondo=.09)
    rueda(P, C, *c[0], 'TEN', False, .14, .03); pinon(P, C, *c[8], 11, 'PLE')
    # casco: barcaza entre cadenas y, encima, el cajon que vuela sobre ellas
    P.prism([(-3.05, .52), (-3.72, .84), (-3.90, 1.06), (-3.86, 1.19), (-3.50, 1.30), (-2.83, 1.40), (-1.98, 1.58), (1.30, 1.60), (1.42, 1.66), (3.70, 1.82), (3.84, 1.79), (3.72, 1.14), (3.60, .80), (3.30, .52)], 'x', -C['xh'], C['xh'], G)
    for s in (1, -1):
        X = lambda x: s*x; se = lambda y, zt, xe=1.70, zb=1.24: [(X(1.0), y, zb), (X(xe), y, zb), (X(xe), y, zt-.05), (X(xe-.05), y, zt), (X(1.0), y, zt)]
        P.loft([se(-3.50, 1.31, 1.66), se(-2.83, 1.41), se(-1.98, 1.59), se(1.05, 1.61)], G); P.loft([se(1.06, 1.66, 1.70), se(1.42, 1.67), se(3.70, 1.82), se(3.84, 1.78, 1.70, 1.30)], G)
        # faldones ligeros y los tres bloques pesados de delante
        P.prism([(-1.34, .96), (2.62, .96), (2.92, 1.24), (3.84, 1.24), (3.84, 1.42), (-1.34, 1.42)], 'x', X(1.745), X(1.76), G)
        for y in (-.62, .13, .88, 1.63, 2.36) if d1 else (): P.box((X(1.7585), y-.004, .97), (X(1.7615), y+.004, 1.41), 'negro', 0)
        P.box((X(1.69), -1.34, 1.415), (X(1.765), 3.84, 1.435), G, 0)
        for i in range(3):
            y0 = -1.36-.725*(i+1)+.012; y1 = -1.36-.725*i; t = lambda y: float(np.interp(y, (-3.53, -1.36), (1.40, 1.69))); P.box((X(1.725), y0, .985), (X(1.855), y1, 1.36), G, .006); P.box((X(1.80), y0, .63), (X(1.85), y1, .975), G, .005)
            P.prism([(y0, 1.363), (y1, 1.363), (y1, t(y1)), (y0, max(1.372, t(y0)))], 'x', X(1.70), X(1.845), G)
            if d1:
                for y in (y0+.10, y1-.10): P.bolt((X(1.855), y, 1.31), (s, 0, 0), .022, G); P.bolt((X(1.845), y, 1.40), (s, 0, 0), .022, G) if t(y) > 1.45 else None
                P.box((X(1.853), (y0+y1)/2-.012, 1.03), (X(1.866), (y0+y1)/2+.012, 1.10), G, 0); P.box((X(1.848), y0+.12, .90), (X(1.856), y0+.20, .915), 'negro', 0)
        for y in (.30, 1.62) if d1 else (): P.tube([(X(1.75), y-.42, .955), (X(1.75), y-.42, .93), (X(1.76), y-.20, .74), (X(1.76), y+.16, .74), (X(1.75), y+.38, .93), (X(1.75), y+.38, .955)], .013, 5, G); [P.cyl((X(1.75), y+e, .955), (X(1.76), y+e, .74), .012, 4, G) for e in (-.18, .14)]     # estribos
        # aletas delanteras, levantadas para el viaje, faros y enganches
        a, b = V((X(1.05), -3.56, 1.33)), V((X(1.72), -3.52, 1.36)); f = V((0, -.17, .46)); P.loft([[a, b, b+f*.55, b+f+V((X(-.16), 0, 0)), a+f*.9] , [q+V((0, .02, .01)) for q in (a, b, b+f*.55, b+f+V((X(-.16), 0, 0)), a+f*.9)]], G)
        P.prism([(-3.52, 1.30), (-3.92, 1.10), (-3.90, 1.07), (-3.50, 1.24)], 'x', X(1.07), X(1.71), G)
        if d2: P.box((X(.72), -3.86, 1.225), (X(.98), -3.70, 1.33), G, .01); P.box((X(.75), -3.868, 1.245), (X(.95), -3.859, 1.315), 'faro', 0); cable_gancho(P, X(.62), -3.80, .82, -1); cable_gancho(P, X(.66), 3.66, .78, 1)
        # costado del cajon: rejilla de ventilacion, tapas y herramientas
        reja(P, (X(1.703), .62, 1.46), (X(1.703), .92, 1.46), (X(1.703), .92, 1.58), (X(1.703), .62, 1.58), 'REJA', (s, 0, 0)) if d2 else None
        if d1:
            P.box((X(1.70), 1.10, 1.45), (X(1.712), 1.62, 1.63), G, .004); P.box((X(1.70), 2.75, 1.47), (X(1.712), 3.35, 1.72), G, .004); P.box((X(1.70), 1.98, 1.66), (X(1.715), 2.35, 1.675), G, 0)
            P.tube([(X(1.56), -1.2, 1.615), (X(1.56), .3, 1.625), (X(1.50), .9, 1.63)], .016, 5, 'cable'); P.tube([(X(1.45), 1.60, 1.70), (X(1.45), 2.7, 1.77)], .014, 5, 'madera' if s > 0 else 'cable')
        # luces traseras y guardabarros
        P.box((X(1.10), 3.70, 1.12), (X(1.70), 3.86, 1.235), G, .01) if d2 else None
        if d2: P.box((X(1.34), 3.85, 1.15), (X(1.66), 3.885, 1.225), 'negro', .004); P.box((X(1.40), 3.884, 1.165), (X(1.48), 3.892, 1.21), 'piloto', 0); P.box((X(1.56), 3.884, 1.165), (X(1.63), 3.892, 1.21), 'naranja', 0)
        P.cyl((X(.78), 3.66, 1.03), (X(.78), 3.80, 1.03), .13, 14, 'negro') if d2 else None
        if d2:
            for y, _, _ in c[1:8]: P.viga((X(1.05), y-.34, .66), (X(1.14), y, .43), .14, .10, (s, 0, 0), B, .01)
    # rejilla del radiador, que ocupa toda la trasera
    P.box((-1.70, 3.76, 1.30), (1.70, 3.80, 1.76), 'negro', 0); n = 11 if d1 else 5 if d2 else 0
    for i in range(n): z = 1.315+.44*i/(n-1); y = 3.80+.055*i/(n-1); P.box((-1.70, y-.02, z-.012), (1.70, y+.045, z+(.010 if d1 else .03)), G, 0)
    if not d2: P.chapa((-1.70, 3.85, 1.30), (1.70, 3.85, 1.30), (1.70, 3.88, 1.77), (-1.70, 3.88, 1.77), 1, 1, B, (0, 1, 0))
    for x in (-1.70, 1.70): P.prism([(3.74, 1.29), (3.86, 1.29), (3.93, 1.78), (3.74, 1.80)], 'x', x-.015, x+.015, G)
    if d2: P.box((-.16, 3.62, .66), (.16, 3.78, .88), G, .02); P.lathe((-.36, 3.70, 1.02), (0, 1, 0), [(.13, 0), (.13, .03), (0, .032)], 14, 'blanco'); P.box((.10, 3.66, .94), (.52, 3.735, 1.04), G, .004)
    rotulo(P, 'PLE', (.48, 3.738, .955), (.14, 3.738, .955), (.14, 3.738, 1.025), (.48, 3.738, 1.025), (0, 1, 0)); rotulo(P, 'PLE', (-.17, -3.915, 1.085), (.17, -3.915, 1.085), (.17, -3.898, 1.155), (-.17, -3.898, 1.155), (0, -1, 0))
    # cubierta del motor: los dos ventiladores y las juntas
    for x in (-.55, .55): P.M = Matrix.Translation((x, 3.02, 1.763)) @ Matrix.Rotation(.0697, 4, 'X'); P.cyl((0, 0, -.02), (0, 0, .012), .47, 24, G); tapas(P, 0, 0, .0135, .32, .32, (2, 1) if d2 else (1, 1)); P.M = Matrix()
    if d1:
        for y, z in ((1.75, 1.692), (2.45, 1.741)): P.box((-1.0, y-.006, z-.03), (1.0, y+.006, z+.003), 'negro', 0)
        P.cyl((-.62, -2.28, 1.50), (-.62, -2.28, 1.53), .30, 18, G)
        for x, a in ((-.86, .5), (-.62, 0), (-.38, -.5)): P.box((x-.09, -2.72, 1.42), (x+.09, -2.60, 1.50), G, .01); P.box((x-.075, -2.727, 1.44), (x+.075, -2.718, 1.485), 'vidrio', 0)
    P.cyl((0, CT, 1.56), (0, CT, 1.63), 1.05, 30, B)
    # ---- torre, dibujada mirando a -Y y girada media vuelta: el carro viaja con el canon hacia atras
    P.M = Matrix.Translation((0, CT, 0)) @ Matrix.Rotation(pi, 4, 'Z')
    se = lambda y, xb, zb, x1, z1, x2, z2, xt, zt, zc=None: espejo([(xb, y, zb), (x1, y, z1), (x2, y, z2), (xt, y, zt)]); mz = 1.93
    P.loft([se(-2.52, .24, 1.87, .27, 1.90, .27, 1.94, .24, 1.99), se(-1.81, .78, 1.63, 1.25, 1.91, 1.25, 1.95, .66, 2.32), se(-.80, 1.22, 1.58, 1.30, 1.66, 1.30, 2.36, 1.22, 2.42), se(.42, 1.20, 1.58, 1.30, 1.66, 1.30, 2.38, 1.22, 2.44)], G)
    P.loft([se(.40, 1.10, 1.585, 1.18, 1.62, 1.20, 2.36, 1.16, 2.42), se(.62, 1.10, 1.585, 1.18, 1.63, 1.20, 2.36, 1.16, 2.42), se(1.42, 1.08, 1.78, 1.16, 1.82, 1.17, 2.34, 1.12, 2.40), se(3.10, 1.04, 1.81, 1.10, 1.85, 1.10, 2.28, 1.06, 2.33)], G)
    P.box((-.215, -2.60, 1.80), (.215, -2.30, 2.06), G, .02)                                   # mascara del canon, entre las dos cunas
    if d2:
        P.box((-.23, -1.80, 2.30), (.23, -.95, 2.39), G, .01)
    # bandas del canon: la evacuadora, el espejo de colimacion y las cintas de aviso de la boca
    tubo(P, -2.58, mz, [(0, .15), (.10, .135), (.16, .105), (.22, .105), (.26, .148), (.62, .150), (.68, .108), (.72, .108), (1.90, .098), (1.91, .104), (1.95, .104), (1.96, .096), (3.20, .088), (3.94, .084)] if d2 else [(0, .15), (.2, .11), (.26, .15), (.62, .15), (.68, .105), (3.94, .085)])
    for i, m in enumerate(('crema', 'negro', 'crema', 'negro', 'crema')) if d2 else (): y = -5.90-.125*i; P.lathe((0, y, mz), (0, -1, 0), [(.086, 0), (.098, .004), (.098, .119), (.086, .123)], 18, m, False)
    P.cyl((0, -6.515, mz), (0, -6.522, mz), .075, 12, 'piloto') if d2 else P.lathe((0, -5.9, mz), (0, -1, 0), [(.090, 0), (.096, .01), (.096, .60), (.09, .61)], 12, 'crema', False)
    # techo: resalte de las escotillas, periscopio del jefe con funda, visor del tirador
    rs = lambda y, w0, z0, w1, z1: espejo([(w0, y, z0-.04), (w0, y, z0), (w1, y, z1)]); P.loft([rs(-.32, .98, 2.40, .95, 2.405), rs(.20, 1.02, 2.42, .82, 2.63), rs(1.70, 1.0, 2.40, .82, 2.63), rs(1.98, .98, 2.36, .92, 2.38)], G)
    for x, y, r in ((-.52, .62, .34), (.50, .70, .33)): P.cyl((x, y, 2.62), (x, y, 2.665), r, 22, G, bev=.012 if d1 else 0); P.cyl((x, y, 2.66), (x, y, 2.70), r*.78, 18, G) if d2 else None
    P.lathe((-.20, 1.16, 2.62), (0, 0, 1), [(.25, 0), (.25, .06), (.235, .08), (.275, .15), (.29, .22), (.27, .30), (.20, .36), (0, .385)] if d2 else [(.25, 0), (.28, .28), (0, .385)], 16, 'lona')
    P.loft([[(-.92, y, 2.34), (-.46, y, 2.34), (-.46, y, z), (-.92, y, z)] for y, z in ((-1.06, 2.46), (-1.0, 2.53), (-.52, 2.55), (-.42, 2.46))], G)
    if d2:
        P.box((-.88, -1.07, 2.40), (-.50, -1.055, 2.50), 'vidrio', 0)
        for x, y, r in ((-.52, .62, .34), (.50, .70, .33)):
            for a in (-2.3, -1.57, -.84, .3, 2.84) if d1 else (): d = V((cos(a), sin(a), 0)); u = V((-sin(a), cos(a), 0)); q = V((x, y, 2.64))+d*(r+.012); P.chapa(*[q+u*e*.085+V((0, 0, h)) for e, h in ((-1, -.015), (1, -.015), (1, .035), (-1, .035))], 1, 1, 'vidrio', d)
        for x, w in ((.56, .30), (-.62, .26)): P.prism([(1.86, 2.36), (1.86, 2.52), (2.02, 2.56), (2.42, 2.52), (2.46, 2.34)], 'x', x-w, x+w, G); reja(P, (x-w+.03, 1.99, 2.565), (x+w-.03, 1.99, 2.565), (x+w-.03, 2.40, 2.532), (x-w+.03, 2.40, 2.532), 'REJA', (0, 0, 1), 2, 1)
        P.box((.42, 2.52, 2.30), (.86, 3.02, 2.46), G, .015); P.tube([(.82, .70, 2.66), (.82, .48, 2.78), (.70, .40, 2.80)], .016, 6, G)                                                               # soporte de la ametralladora, desmontada
        for x in (-.96, .96): P.lathe((x, 2.86, 2.30), (0, 0, 1), [(.05, 0), (.05, .08), (.025, .12), (.015, .34), (0, .35)], 8, 'negro')
    for s in (1, -1):
        X = lambda x: s*x
        if d1:
            for i in range(6): t = (i+.6)/6.6; q = V((X(.27+.98*t), -2.52+.71*t, 1.90+.01*t)); P.bolt(q+V((X(.004), -.012, -.02)), V((s*.6, -.7, -.35)), .020, G)
            P.prism([(-.815, 1.60), (-.795, 1.60), (-.795, 2.42), (-.815, 2.42)], 'x', X(1.292), X(1.304), 'negro')
            for y0, y1 in ((-1.50, -.95), (-.45, .12)): P.tube([(X(1.29), y0, 2.0), (X(1.34), y0+.03, 2.0), (X(1.34), y1-.03, 2.0), (X(1.29), y1, 2.0)], .013, 5, G)
            for z in (1.78, 2.17): P.box((X(1.295), -1.18, z-.022), (X(1.306), -.86, z+.022), G, .003)
            for y in (-1.02, -.72): P.tube([(X(1.05), y+.052*sin(a), 2.465+.052*cos(a)) for a in np.linspace(0, 2*pi, 10)], .017, 5, G)
        # lanzafumigenos: seis arriba y dos abajo, inclinados hacia delante
        P.viga((X(1.21), .98, 2.02), (X(1.19), 2.50, 2.03), .05, .06, (s, 0, 0), G, .004) if d2 else P.box((X(1.15), 1.05, 2.02), (X(1.30), 2.45, 2.26), G)
        for i in range(8 if d2 else 0):
            y, z = (1.12+.235*i, 2.12) if i < 6 else (1.98+.28*(i-6), 1.90); q = V((X(1.215), y, z)); u = V((X(.42), -.42, .60)).normalized(); P.cyl(q-u*.05, q+u*.12, .046, 10 if d1 else 6, G); P.cyl(q+u*.119, q+u*.123, .039, 8, 'negro') if d1 else None
        P.box((X(1.09), 2.62, 1.92), (X(1.16), 2.88, 2.24), G, .008) if d2 else None
        a = [(X(1.206), y, z) for y, z in ((.46, 2.06), (.98, 2.06), (.98, 2.26), (.46, 2.26))]; a = a if s > 0 else [a[1], a[0], a[3], a[2]]; rotulo(P, 'NLE', *a, (s, 0, 0))
        w = lambda t, h: V((X(.27+.98*t), -2.52+.71*t, 1.945)).lerp(V((X(.25+.41*t), -2.52+.71*t, 1.99+.33*t)), h)+V((X(.5), -.5, .7)).normalized()*.006
        q = [w(.80, .16), w(.92, .16), w(.92, .30), w(.80, .30)]; rotulo(P, 'BAN', *(q if s < 0 else [q[1], q[0], q[3], q[2]]), (s*.5, -.5, .7))
    # cestos traseros de la torre
    P.box((-1.08, 3.09, 1.85), (1.08, 3.12, 2.30), G, .004)
    for x0, x1 in ((-1.10, -.38), (-.36, .36), (.38, 1.10)):
        P.box((x0, 3.12, 1.86), (x1, 3.36, 2.28), G, .01); reja(P, (x1-.03, 3.363, 1.89), (x0+.03, 3.363, 1.89), (x0+.03, 3.363, 2.25), (x1-.03, 3.363, 2.25), 'MALLA', (0, 1, 0), 2 if d2 else 1, 1)
        for x in np.linspace(x0+.02, x1-.02, 4) if d1 else (): P.box((x-.012, 3.355, 1.86), (x+.012, 3.385, 2.28), G, 0)
    for s in (1, -1): reja(P, (s*1.103, 3.14, 1.88), (s*1.103, 3.34, 1.88), (s*1.103, 3.34, 2.26), (s*1.103, 3.14, 2.26), 'MALLA', (s, 0, 0))
    P.M = Matrix()

PIZ = dict(n='Pizarro', ang=21, tipo='leo', xc=1.195, wc=.50, wr=.125, e1=.032, e=.075, nl=78, xh=.91, calzo=G, circ=[(-2.865, .735, .27)]+[(y, .365, .29) for y in (-2.23, -1.555, -.90, -.24, .425, 1.09, 1.76)]+[(2.36, .735, .235), (-1.6, .93, .07), (0, .93, .07), (1.5, .93, .07)])
def pizarro(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; C = PIZ; c = C['circ']; cadena(P, C)
    for y, z, r in c[1:8]: rueda(P, C, y, z, r, 'PIZ', d2, fondo=.05)
    pinon(P, C, *c[0], 12); rueda(P, C, *c[8], 'TEN', False, .11, .03)
    # casco: barcaza y cajon superior, con el morro en rampa
    P.prism([(-2.55, .45), (-3.05, .60), (-3.28, .92), (-3.36, 1.15), (-3.33, 1.19), (-2.55, 1.47), (-1.19, 1.79), (2.70, 1.80), (2.70, .60), (2.45, .45)], 'x', -.91, .91, G)
    for s in (1, -1):
        X = lambda x: s*x; se = lambda y, z: [(X(.88), y, 1.10), (X(1.43), y, 1.10), (X(1.43), y, min(1.17, z-.01)), (X(1.40), y, z-.03 if z > 1.25 else z-.004), (X(1.37), y, z), (X(.88), y, z)]
        P.loft([se(-3.30, 1.20), se(-2.55, 1.47), se(-1.19, 1.79), se(-.8, 1.80), se(2.70, 1.80)], G)
        P.prism([(-3.15, 1.17), (-3.15, .885), (-2.55, .60), (2.08, .60), (2.36, .90), (2.63, .92), (2.63, 1.17)], 'x', X(1.480), X(1.495), G)                                   # faldon
        P.cyl((X(1.475), -3.12, 1.185), (X(1.475), 2.62, 1.185), .020, 8 if d1 else 5, G)
        P.prism([(-3.44, .86), (-3.36, 1.165), (-3.14, 1.175), (-3.14, 1.15), (-3.33, 1.14), (-3.42, .86)], 'x', X(.93), X(1.49), G); P.prism([(-3.44, .86), (-3.36, 1.165), (-3.14, 1.17), (-3.14, .90)], 'x', X(1.476), X(1.49), G)      # guardabarros
        if d2:
            for y in (-1.62, -.08, 1.46): P.box((X(1.49), y-.09, 1.02), (X(1.515), y+.09, 1.13), G, .006); P.box((X(1.494), y-.004, .61), (X(1.4965), y+.004, 1.02), 'negro', 0); [P.cyl((X(1.505), y+e, .97), (X(1.505), y+e, 1.03), .012, 5, 'hierro') for e in (-.045, .045)] if d1 else None
            P.box((X(1.494), -2.47, .64), (X(1.4965), -2.32, .74), 'negro', 0)
            for y, _, _ in c[1:8]: P.viga((X(.90), y-.28, .56), (X(.98), y, .365), .11, .08, (s, 0, 0), B, .01)
        # faros, espejo y enganches
        q = V((X(1.18), -3.20, 1.36)); P.cyl(q+V((0, .10, 0)), q, .085, 14, G); P.cyl(q, q+V((0, -.008, 0)), .073, 14, 'faro')
        if d1: P.tube([q+V((-.12, -.06, -.14)), q+V((-.12, -.07, .11)), q+V((.12, -.07, .11)), q+V((.12, -.06, -.14))], .012, 5, G, bend=.04, seg=2)
        P.box((X(1.36), -3.26, 1.36), (X(1.47), -3.215, 1.60), 'negro', .02) if d2 else None; P.cyl((X(1.40), -3.10, 1.22), (X(1.415), -3.22, 1.40), .012, 5, G) if d1 else None
        if d2: P.box((X(.72), -3.37, 1.0), (X(.84), -3.28, 1.12), G, .01); P.tube([(X(.78), -3.36, 1.06), (X(.78), -3.52, 1.04), (X(.78), -3.56, 1.11), (X(.78), -3.52, 1.17)], .026, 7, 'hierro', bend=.03); cable_gancho(P, X(.78), 2.72, .72, 1)
        P.box((X(.66), -3.25, .60), (X(.90), -3.13, .98), B, .02) if d2 else None
        # arcones de los lados de la puerta trasera, con bidones y luces
        P.prism([(2.68, 1.79), (3.32, 1.79), (3.33, 1.20), (2.95, .92), (2.76, .92)], 'x', X(.70), X(1.40), G)
        for x in (.92, 1.20) if d2 else (): P.box((X(x-.125), 3.34, 1.33), (X(x+.125), 3.53, 1.83), G, .035); P.box((X(x-.13), 3.42, 1.55), (X(x+.13), 3.545, 1.575), 'hierro', .003)
        if d2: P.box((X(.98), 3.27, 1.18), (X(1.30), 3.35, 1.27), 'negro', .004); P.box((X(1.02), 3.349, 1.20), (X(1.10), 3.356, 1.25), 'piloto', 0); P.box((X(1.17), 3.349, 1.20), (X(1.24), 3.356, 1.25), 'naranja', 0)
        else: P.box((X(.80), 3.33, 1.33), (X(1.33), 3.545, 1.83), G)
    # rampa delantera con las losas del blindaje anadido
    n = V((0, -.62, 1.65)).normalized(); y0, z0, y1, z1 = -3.22, 1.232, -2.50, 1.486; m = (9, 3) if d2 else (3, 1); k = V((0, z0-z1, y1-y0)).normalized()*.028
    for (ya, za), (yb, zb), nv in (((-3.24, 1.225), (-2.55, 1.472), 3), ((-2.53, 1.478), (-1.52, 1.715), 4)):
        k = V((0, za-zb, yb-ya)).normalized()*.028; W = 1.06; A_, B_ = V((0, ya, za)), V((0, yb, zb)); x = V((W, 0, 0)); P.loft([[A_-x-k, A_+x-k, A_+x+k*.96, A_-x+k*.96], [B_-x-k, B_+x-k, B_+x+k*.96, B_-x+k*.96]], G); losas(P, A_-x+k, A_+x+k, B_+x+k, B_-x+k, k, 9, nv)
    if d2: P.box((-1.0, -1.46, 1.74), (-.10, -1.0, 1.815), G, .012); tapas(P, -.55, -1.22, 1.818, .40, .18, (3, 1)); P.cyl((.62, -1.10, 1.78), (.62, -1.10, 1.86), .30, 18, G, bev=.012 if d1 else 0); [P.box((x-.085, -1.50, 1.74), (x+.085, -1.40, 1.83), G, .01) or P.box((x-.07, -1.507, 1.765), (x+.07, -1.498, 1.815), 'vidrio', 0) for x in (.38, .62, .86)]
    if d2:                                                          # soporte del canon para marcha
        for x in (-.52, -.14): P.viga((x, -2.94, 1.36), (-.33+(x+.33)*.35, -2.86, 2.06), .05, .03, (0, 1, 0), G, .004)
        P.lathe((-.33, -2.89, 2.11), (0, 1, 0), [(.04, 0), (.055, 0), (.055, .06), (.04, .06), (.04, 0)], 12, G, False)
    rotulo(P, 'PPZ', (-.62, -3.372, 1.04), (-.28, -3.372, 1.04), (-.28, -3.372, 1.11), (-.62, -3.372, 1.11), (0, -1, 0)); P.box((-.64, -3.37, 1.03), (-.26, -3.32, 1.12), G, .004)
    P.box((-.20, -3.366, 1.0), (.60, -3.31, 1.12), G, .01) if d2 else None
    # costado izquierdo: puerta y panel de herramientas; derecho: rejilla del radiador, panel y cajon acanalado
    if d2:
        P.box((1.405, -.60, 1.27), (1.432, .46, 1.67), G, .03 if d1 else 0); P.box((1.405, 1.42, 1.25), (1.430, 2.58, 1.76), G, .008)
        if d1:
            for z in (1.31, 1.62): P.box((1.425, -.68, z-.018), (1.445, -.42, z+.018), G, .004)
            P.tube([(1.44, 1.56, 1.32), (1.44, 1.72, 1.50), (1.44, 2.26, 1.50), (1.44, 2.42, 1.32)], .013, 5, 'negro'); P.cyl((1.445, 1.60, 1.66), (1.445, 2.20, 1.62), .016, 6, 'madera'); P.box((1.43, 2.12, 1.58), (1.455, 2.34, 1.68), 'negro', .006); P.cyl((1.445, 1.66, 1.40), (1.445, 2.30, 1.40), .014, 5, 'hierro')
            P.tube([(1.40, -2.9, 1.40), (1.40, -2.4, 1.56), (1.40, -1.3, 1.80)], .014, 5, 'cable')
        q = [(-1.436, y, z) for y, z in ((-.52, 1.26), (-2.36, 1.26), (-1.30, 1.70), (-.52, 1.70))]; P.prism([(y, z) for _, y, z in q], 'x', -1.432, -1.38, G); u = lambda t, z: V((-1.4365, -.56+t*(-(1.66-(z-1.30)*2.35)), z))
        for i in range(4): a, b = i/4, (i+1)/4; reja(P, u(a, 1.30), u(b, 1.30), u(b, 1.67), u(a, 1.67), 'MALLA', (-1, 0, 0))
        P.box((-1.44, -.40, 1.24), (-1.39, .62, 1.72), G, .01)
        for z in (1.36, 1.48, 1.60) if d1 else (): P.cyl((-1.455, -.30, z), (-1.455, .52, z), .016, 6, 'madera' if z > 1.5 else 'hierro')
        P.box((-1.50, .82, 1.22), (-1.38, 2.36, 1.80), G, .012)
        for z in (1.36, 1.50, 1.64) if d1 else (): P.box((-1.512, .88, z-.02), (-1.495, 2.30, z+.02), G, .006)
    # puerta trasera
    P.box((-.62, 2.70, .72), (.62, 2.76, 1.70), G, .03 if d1 else 0); P.box((-.45, 2.76, .78), (.45, 2.95, 1.12), G, .04 if d1 else 0) if d2 else None
    if d2: P.box((-.60, 2.76, 1.42), (-.10, 2.90, 1.66), G, .015); P.box((.16, 2.76, 1.30), (.42, 2.80, 1.55), 'negro', .004); P.cyl((.05, 2.76, 1.26), (.05, 2.80, 1.26), .09, 14, G)
    rotulo(P, 'PPZ', (.17, 2.955, .92), (-.17, 2.955, .92), (-.17, 2.955, .99), (.17, 2.955, .99), (0, 1, 0)) if d2 else None
    # techo de la camara: escotilla doble y caja
    P.box((-.72, 1.62, 1.79), (.62, 2.30, 1.85), G, .012)
    if d2: P.box((-.04, 1.64, 1.85), (-.03, 2.28, 1.853), 'negro', 0); P.box((-.66, 1.80, 1.85), (.40, 1.88, 1.90), G, .006); [P.box((x-.09, 2.36, 1.79), (x+.09, 2.48, 1.90), G, .01) for x in (-.5, .0, .5)]
    # ---- torre, corrida a la derecha
    X0 = -.31; mz = 2.11; P.cyl((X0, .30, 1.78), (X0, .30, 1.88), .88, 28, B)
    P.loft([espejo_x(X0, L) for L in ([(.62, -.24, 1.87), (.90, -.24, 1.90), (.90, -.24, 2.30), (.72, -.24, 2.42)], [(.70, .06, 1.87), (.96, .06, 1.90), (.95, .06, 2.40), (.80, .06, 2.52)], [(.70, 1.05, 1.87), (.96, 1.05, 1.90), (.95, 1.05, 2.42), (.80, 1.05, 2.52)], [(.58, 1.30, 1.90), (.80, 1.30, 1.93), (.79, 1.30, 2.42), (.66, 1.30, 2.50)])], G)
    for a, b in ((-1.28, -.54), (-.08, .65)):                        # cunas del frente, a los lados del canon
        e = 1 if a > -.5 else -1; o = b if e > 0 else a; i = a if e > 0 else b
        P.loft([[(i, y, z0), (o-e*c_, y, z0), (o-e*c_, y, z1), (i, y, z1)] for y, z0, z1, c_ in ((-1.18, 2.17, 2.215, .16), (-.80, 1.875, 2.305, .04), (-.22, 1.865, 2.45, .0))], G)
        r = lambda y, z: V((o+e*.004, y, z)); q = [r(-.80, 1.885), r(-.22, 1.875), r(-.22, 2.33), r(-.80, 2.29)]; q[0].x = q[3].x = o-e*.036
        rotulo(P, 'NPZ', *[v+V((e*.006, 0, 0)) for v in ((q[0].lerp(q[3], .30), q[1].lerp(q[2], .30), q[1].lerp(q[2], .74), q[0].lerp(q[3], .74)) if e > 0 else (q[1].lerp(q[2], .30), q[0].lerp(q[3], .30), q[0].lerp(q[3], .74), q[1].lerp(q[2], .74)))], (e, 0, 0))
        f = lambda x, t: V((x, -1.18, 2.215)).lerp(V((x, -.80, 2.305)), t)+V((0, -.002, .006)); g = lambda x, t: V((x, -.79, 2.312)).lerp(V((x, -.24, 2.452)), t)+V((0, -.002, .006)); x0, x1 = sorted((i, o-e*.17)); losas(P, f(x0, 0), f(x1, 0), f(x1, 1), f(x0, 1), (0, -.3, 1), 3, 1); x0, x1 = sorted((i, o-e*.05)); losas(P, g(x0, 0), g(x1, 0), g(x1, 1), g(x0, 1), (0, -.3, 1), 3, 2)
        h = lambda x, t: V((x, -.80, 1.875)).lerp(V((x, -1.18, 2.17)), t)+V((0, -.006, -.006)); x0, x1 = sorted((i, o-e*.17)); losas(P, h(x0, 0), h(x1, 0), h(x1, 1), h(x0, 1), (0, -1, -1), 3, 1)
    P.box((-.53, -.95, 1.90), (-.09, -.20, 2.36), G, .02); P.box((-.50, -1.06, 1.96), (-.16, -.90, 2.26), G, .03) if d2 else None
    y0 = -1.02; XG = -.33; P.M = Matrix.Translation((XG, 0, 0)); tubo(P, y0, mz, [(0, .085), (.20, .082), (.46, .076), (.48, .064), (.55, .070), (.60, .058), (.68, .050), (.74, .034), (1.86, .027), (1.87, .045), (1.89, .045), (1.90, .034), (1.93, .034), (1.94, .045), (1.98, .045)] if d2 else [(0, .085), (.48, .072), (.72, .04), (1.98, .032)])
    for i in range(9 if d1 else 0): a = 2*pi*i/9; P.viga((.081*cos(a), y0-.02, mz+.081*sin(a)), (.076*cos(a), y0-.45, mz+.076*sin(a)), .016, .012, (cos(a), 0, sin(a)), G, 0)
    P.M = Matrix(); P.cyl((-.16, -.90, 2.09), (-.16, -1.14, 2.09), .025, 8, 'arma') if d2 else None
    # techo: visor del tirador con tapa, cupula del jefe, ganchos
    P.box((-.99, -.02, 2.50), (-.43, .26, 2.67), G, .012); P.box((-.36, .22, 2.51), (.50, .92, 2.57), G, .012); P.cyl((.10, .60, 2.56), (.10, .60, 2.62), .30, 20, G, bev=.012 if d1 else 0); P.box((-.12, .04, 2.51), (.22, .24, 2.72), G, .012)
    if d2:
        P.box((-.09, .032, 2.56), (.19, .041, 2.68), 'vidrio', 0); P.cyl((-.62, .62, 2.51), (-.62, .62, 2.57), .29, 18, G, bev=.012 if d1 else 0)
        for a in np.linspace(-.6, 3.74, 6) if d1 else (): d = V((cos(a), sin(a), 0)); q = V((.10, .60, 2.60))+d*.33; u = V((-sin(a), cos(a), 0)); P.chapa(*[q+u*e*.07+V((0, 0, h)) for e, h in ((-1, -.02), (1, -.02), (1, .04), (-1, .04))], 1, 1, 'vidrio', d); P.box(q-V((.055, .055, .03)), q+V((.055, .055, .05))-d*.02, G, .008)
        P.tube([(-.26, .30, 2.56), (-.26, .30, 2.77), (-.26, .92, 2.77), (.46, .92, 2.77), (.46, .30, 2.77), (.46, .30, 2.56)], .013, 5, G, bend=.03, seg=2)
        for x in (-1.02, .40): P.lathe((x, 1.20, 2.50), (0, 0, 1), [(.05, 0), (.05, .05), (.028, .09), (.022, .22), (.008, .24), (.006, .27)], 8, 'negro')
    # lado derecho: lanzafumigenos; izquierdo: cesto con petates; detras, el cesto grande
    for i in range(6 if d2 else 0): y = .02+.19*i; q = V((-1.27, y, 2.22)); u = V((-.62, -.30, .52)).normalized(); P.cyl(q-u*.04, q+u*.16, .042, 10 if d1 else 6, G); P.cyl(q+u*.159, q+u*.163, .036, 8, 'negro') if d1 else None
    P.box((-1.31, -.06, 2.12), (-1.255, 1.06, 2.20), G, .006)
    r = .013; bx = lambda y, z, x: (x, y, z)
    P.box((.68, .00, 1.98), (1.03, 1.24, 2.36), 'lona', .06 if d1 else 0)
    for z, x in ((2.46, 1.10), (2.18, 1.10), (1.95, .98)) if d2 else (): P.tube([(.64, -.10, z), (x, -.10, z), (x, 1.29, z), (.64, 1.29, z)], r, 5, G, bend=.05, seg=1)
    for y in np.linspace(-.08, 1.27, 5) if d1 else (): P.tube([(1.10, y, 2.46), (1.10, y, 2.12), (.98, y, 1.95), (.66, y, 1.95)], r, 4, G)
    P.box((-1.02, 1.36, 2.02), (.44, 1.60, 2.36), 'lona', .06 if d1 else 0)
    for z, y1, x0 in ((2.50, 1.89, -1.755), (2.24, 1.80, -1.755), (2.06, 1.68, -1.62)) if d2 else (): P.tube([(-1.24, 1.0, z), (x0, 1.0, z), (x0, y1, z), (.60, y1, z), (.60, 1.30, z)], r, 5, G, bend=.08, seg=2)
    for x in np.linspace(-1.60, .56, 7) if d1 else (): P.tube([(x, 1.89, 2.50), (x, 1.80, 2.24), (x, 1.68, 2.06), (x, 1.34, 2.04)], r, 4, G)
    for y in (1.12, 1.45, 1.75) if d1 else (): P.tube([(-1.755, y, 2.50), (-1.755, y, 2.24), (-1.62, min(y, 1.66), 2.06), (-1.10, min(y, 1.66), 2.04)], r, 4, G)
    if not d2: P.box((-1.755, 1.0, 2.05), (.60, 1.85, 2.10), G); P.box((-1.755, 1.0, 2.44), (-1.70, 1.89, 2.50), G); P.box((-1.755, 1.84, 2.44), (.60, 1.89, 2.50), G)
def espejo_x(x0, L): return [(x0+x, y, z) for x, y, z in L]+[(x0-x, y, z) for x, y, z in L[::-1]]

# ================= MONTAJE =================
CARROS = {'AMX_30E': (amx, AMX), 'M_47': (m47, M47), 'M_41': (m41, M41), 'Leopard_2E': (leopardo, LEO), 'Pizarro': (pizarro, PIZ)}
def main():
    t0 = time.time(); pide = sys.argv[1:] or list(CARROS); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'Carros'); ocultas = []
    for lv in (0, 1, 2):
        co.mitad() if lv else None
        for n in pide:
            f, c = CARROS[n]; antes = set(bpy.data.objects); root = co.nodo(n); P = P3(lv); f(P); co.tt4.tex = tex; v = co.tt4.objeto(P, 'Vehiculo', {'tt4': mat}, c.get('ang', 32)); v.parent = root
            if lv < 2: P = P3(lv); calzos(P, c); co.objeto(P, 'Calzos', mat, tex).parent = root          # a lo lejos no se ven
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv or n != pide[0] else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name                       # deja libres los nombres de pieza para el siguiente
    co.guardar_blend(SAL+'/Carros_combate.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
