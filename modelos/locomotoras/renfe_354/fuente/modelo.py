"""Renfe 354-005 "Virgen del Pilar": geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
Las herramientas de mallas y la exportacion son las de la 269; lo demas es propio."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
def cargar(n, f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
r9 = cargar('modelo_269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); tex = cargar('texturas_354', AQUI+'/texturas.py'); r9.tex = tex
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, Casco, lamina, marco, UVR, rr, MAT = r9.P3, r9.oclusion, r9.roundpoly, r9.Casco, r9.lamina, r9.marco, r9.UVR, r9.rr, r9.MAT; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- plano acotado del album de Renfe (1984)
TOPES, PIV, EMP, RR, W = 19.92, 11.0, 3.20, .575, 3.040/2
# ---- cotas medidas en el mismo plano y en sus fotos (ver README)
YN, ZP, ZT = 9.41, .994, 2.72                       # punta del testero, bajo del bastidor y arranque del techo
B1, B2, B3 = (W, -8.12), (1.185, -9.115), (.36, -YN)          # quiebros de la planta: costado, esquina y puerta frontal
TD = [0, .02, .07, .14, .26, .46, .777, 1.1, W]; TZ_ = [ZT, 2.80, 2.87, 2.94, 3.03, 3.125, 3.18, 3.21, 3.235]          # techo: altura segun la distancia al borde
def bajo(y): return float(np.interp(-y, [8.18, 8.90, 9.0], [ZP, .80, .745]))          # borde inferior de la caja
def redondeo(A, E, B, t, n):
    """puntos (x, y) y normales del redondeo del quiebro A-E-B"""
    A, E, B = V((*A, 0)), V((*E, 0)), V((*B, 0)); d0 = (E-A).normalized(); d1 = (B-E).normalized(); a, b = E-d0*t, E+d1*t; R = []
    for i in range(n+1): u = i/n; p = a*(1-u)**2+E*2*u*(1-u)+b*u*u; d = d0.lerp(d1, u).normalized(); R.append((p, V((-d.y, d.x, 0))))
    return R
def planta(lv):
    n = (5, 3, 1)[lv]; f1 = redondeo((W, 0), B1, B2, .08, (3, 2, 1)[lv]); f2 = redondeo(B1, B2, B3, .06, n); f3 = redondeo(B2, B3, (0, -YN), .015, (2, 1, 1)[lv]); return f1, f2, f3
_L = [V((*q, 0)) for q in ((W, 9), (W, -8.12), (1.185, -9.115), (.36, -YN), (-.36, -YN), (-1.185, -9.115), (-W, -8.12), (-W, 9))]
def dist(p):
    """distancia de un punto de la planta al contorno de la caja"""
    m = 9.
    for a, b in zip(_L, _L[1:]): d = b-a; t = max(0, min(1, (p-a).dot(d)/d.dot(d))); m = min(m, (p-a-d*t).length)
    return m
def techo(x, y): return float(np.interp(dist(V((x, y, 0))), TD, TZ_))
def ty(x):                                                             # |y| del testero en x
    x = abs(x); return YN if x <= .36 else YN-(x-.36)*(YN-9.115)/(1.185-.36)
NF = V((YN-9.115, -(1.185-.36), 0)).normalized(); ND = V((9.115-8.12, -(W-1.185), 0)).normalized(); LD = math.hypot(9.115-8.12, W-1.185)          # normales del paño frontal y del lateral de cabina
def F(x, z, o=0.): n = V((0, -1, 0)) if abs(x) <= .36 else V((math.copysign(NF.x, x), NF.y, 0)); return V((x, -ty(x), z))+n*o          # punto del testero
def D(y, z, o=0.): return V((W-(-y-8.12)*(W-1.185)/(9.115-8.12), y, z))+ND*o          # punto del paño lateral de cabina, lado +X
VF_ = (.385, 1.095, 2.07, 2.66); VP_ = (-.257, .257, 2.08, 2.69); VL_ = (-9.005, -8.33, 2.07, 2.67); VD_ = (-7.93, -7.55, 2.10, 2.63)          # ventanas: frontal, puerta frontal, lateral, puerta lateral
BOCA = [(-.325, .775), (.325, .775), (.325, 1.21), (-.325, 1.21)]
def huecos(lv):
    n = (8, 3, 1)[lv]; r = lambda q: q if lv < 2 else .001; H = {'puerta': rr((VD_[0], VD_[2]), (VD_[1], VD_[3]), r(.06), n)}
    if lv < 2:
        H['ranura'] = rr((-7.93, 1.09), (-7.52, 1.20), .035, n)
        for i, a in enumerate(tex.ALTAS): H[f'a{i}'] = [(-a-.35, 2.096), (-a+.35, 2.096), (-a+.35, 2.615), (-a-.35, 2.615)]
        for i, a in enumerate(tex.BAJAS): H[f'b{i}'] = [(-a-.35, 1.43), (-a+.35, 1.43), (-a+.35, 1.97), (-a-.35, 1.97)]
    return H
def vent(lv): n = (10, 4, 2)[lv]; r = .13; return rr((VF_[0], VF_[2]), (VF_[1], VF_[3]), r, n), rr((VP_[0], VP_[2]), (VP_[1], VP_[3]), .15, n), rr((VL_[0], VL_[2]), (VL_[1], VL_[3]), r, n)

# ---- lomo del techo: trapecio de punta a punta, asentado sobre la caja
YL, XB, XT, ZL = 9.30, .627, .305, 3.45; PL = (XB-XT)/(ZL-2.93)
def pie(y):
    a, b = 2.5, 3.4
    for _ in range(30):
        m = (a+b)/2; a, b = (m, b) if techo(XT+(ZL-m)*PL, y) > m else (a, m)
    return XT+(ZL-a)*PL, a

def caja(lv):
    C = Casco(); H = huecos(lv); vf, vp, vl = vent(lv); f1, f2, f3 = planta(lv)
    for M in (I4, ROT):
        C.M = M
        for s in (1, -1):
            esp = lambda v: V((s*v[0], v[1], v[2])); der = s < 0; ul = lambda u, z: tex.uv_lado(s*u, z, der); ye = f1[0][0].y
            C.panel([(0, ZP), (0, ZT), (ye, ZT), (ye, ZP)], list(H.values()), lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: ul(y, z))
            # ---- tiras de los redondeos: u se mide a lo largo del contorno
            def tira(R, u0, cola):
                u = u0
                for (p, n), (q, m) in zip(R, R[1:]):
                    L = (q-p).length; C.cara([esp((*p.xy, bajo(p.y))), esp((*q.xy, bajo(q.y))), esp((*q.xy, ZT)), esp((*p.xy, ZT))], [esp(n), esp(m), esp(m), esp(n)], [ul(-u, bajo(p.y)), ul(-u-L, bajo(q.y)), ul(-u-L, ZT), ul(-u, ZT)] if not cola else [tex.uv_frente(s*a.x, b) for a, b in ((p, bajo(p.y)), (q, bajo(q.y)), (q, ZT), (p, ZT))]); u += L
                return u
            u1 = tira(f1, -ye, 0); a, b = f1[-1][0], f2[0][0]; k = lambda y: u1+(-y+a.y)*LD/(9.115-8.12)          # recorrido en el paño lateral
            pts = [(a.y, bajo(a.y)), (a.y, ZT), (b.y, ZT), (b.y, bajo(b.y)), (-8.90, .80), (-8.18-.001, ZP)]; C.panel(pts, [vl], lambda y, z: esp(D(y, z)), esp(ND), lambda y, z: ul(-k(y), z)); tira(f2, k(b.y), 0)
            a, b = f2[-1][0], f3[0][0]; C.panel([(b.x, .745), (a.x, .745), (a.x, ZT), (b.x, ZT)], [vf], lambda x, z: (s*x, -ty(x), z), esp(NF), lambda x, z: tex.uv_frente(s*x, z)); tira(f3, 0, 1)
            # ---- techo: del contorno hacia el eje
            q0 = [(V((W, y, 0)), V((1, 0, 0))) for y in ((0, -2.42, -5.3, -7.27, ye) if lv < 2 else (0, -7.27, ye))]; n2 = 3 if lv < 2 else 1; lin = lambda A, B, N: [(A.lerp(B, i/N), None) for i in range(1, N)]
            col = q0[:-1]+f1+lin(f1[-1][0], f2[0][0], n2+1)+f2+lin(f2[-1][0], f3[0][0], n2)+f3+[(V((0, -YN, 0)), V((0, -1, 0)))]; ps = [p for p, _ in col]; ac = [0]
            for p, q in zip(ps, ps[1:]): ac.append(ac[-1]+(q-p).length)
            rampa = lambda t, a, b: (lambda q: q*q*(3-2*q))(max(0., min(1., (t-a)/(b-a)))); vuelo = [rampa(-p.y, 8.22, 8.62)*rampa(p.x, .40, .74) for p in ps]          # visera sobre las ventanas
            nc = []
            for i, (p, n) in enumerate(col): q = n if n is not None else ((ps[i+1]-ps[i-1]).normalized()); nc.append(n if n is not None else V((-q.y, q.x, 0)))
            i0 = next(i for i, p in enumerate(ps) if p.y <= -7.27+1e-6); ds = (TD, [0, .02, .07, .14, .26, .46, .777, 1.2], [0, .05, .14, .30, .60, 1.2])[lv]; G = []
            for i, p in enumerate(ps):
                c = V((0, p.y if i <= i0 else -7.27-(YN-W-7.27)*(ac[i]-ac[i0])/(ac[-1]-ac[i0]), 0)); L = (c-p).length; fila = []
                for d in ds:
                    q = p+(c-p)*min(1, d/W); h = d if i <= i0 else max(0., dist(q)-dist(p)*max(0, 1-d/.3)); k = vuelo[i]*max(0, 1-d/.42)**1.6; q = q+nc[i]*(.062*k); fila.append(V((q.x, q.y, float(np.interp(h, TD, TZ_))-.022*vuelo[i]*(d == 0)+.012*k*(d > 0))))
                G.append(fila)
            ni, nj = len(G), len(ds); N = []
            for i in range(ni):
                fila = []
                for j in range(nj):
                    a = G[min(ni-1, i+1)][j]-G[max(0, i-1)][j]; b = G[i][min(nj-1, j+1)]-G[i][max(0, j-1)]; n = a.cross(b); n = -n if n.dot(V((G[i][j].x*.3+.01, -.05, 1))) < 0 else n; n = n.normalized() if n.length > 1e-9 else V((0, 0, 1)); n.x = 0 if i == ni-1 else n.x; n.y = 0 if i == 0 else n.y; fila.append(n)
                N.append(fila)
            for i in range(ni-1):                                       # bajo de la visera
                if max(vuelo[i], vuelo[i+1]) > 1e-3: C.cara([esp(G[i][0]), esp(G[i+1][0]), esp(V((*(ps[i+1]-nc[i+1]*.01).xy, ZT-.002))), esp(V((*(ps[i]-nc[i]*.01).xy, ZT-.002)))], [(0, 0, -1)]*4, [tex.sw('faldon')]*4)
            for i in range(ni-1):
                for j in range(nj-1):
                    ix = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); C.cara([esp(G[a][b]) for a, b in ix], [esp(N[a][b]) for a, b in ix], [tex.uv_zona('techo', ac[a]+3, ds[b]+.1) for a, b in ix])
            # ---- panza bajo el frente
            C.cara([esp(p) for p in (V((0, -8.8, .80)), V((0, -YN, .745)), V((f3[0][0].x, f3[0][0].y, .745)), V((*f2[-1][0].xy, .745)), V((*f2[0][0].xy, .745)), V((*D(-8.90, 0).xy, .80)))], [(0, 0, -1)]*6, [tex.sw('bastidor')]*6)
        n = [(-.345, .745), (.345, .745), (.345, ZT), (-.345, ZT)]; C.panel(n, [vp, BOCA], lambda x, z: (x, -YN, z), (0, -1, 0), tex.uv_frente)
        # ---- lomo del techo
        ys = [-2.42, -5.3, -7.27, -8.0, -8.5, -8.8, -9.05, -YL] if lv < 2 else [-2.42, -7.27, -8.4, -YL]; R = [(y, *pie(y)) for y in ys]; yt = lambda y: -9.24 if y == -YL else y; zo = lambda a, b: tex.uv_zona('techo', a, b)
        for s in (1, -1):
            n = V((s, 0, PL)).normalized()
            for (y0, x0, z0), (y1, x1, z1) in zip(R, R[1:]): C.cara([(s*x0, y0, z0-.01), (s*x1, y1, z1-.01), (s*XT, yt(y1), ZL), (s*XT, yt(y0), ZL)], [n]*4, [zo(-y0+5, 0), zo(-y1+5, 0), zo(-y1+5, .5), zo(-y0+5, .5)])
        C.cara([(-XT, -2.42, ZL), (XT, -2.42, ZL), (XT, -9.24, ZL), (-XT, -9.24, ZL)], [(0, 0, 1)]*4, [zo(2.4, 1), zo(2.4, 1.6), zo(9.24, 1.6), zo(9.24, 1)])
        x0, z0 = R[-1][1:]; q = [(-x0, -YL, z0-.02), (x0, -YL, z0-.02), (XT, -9.24, ZL), (-XT, -9.24, ZL)]; C.cara(q, [V((0, -1, .12)).normalized()]*4, [zo(a[0]+1, a[2]-2.5) for a in q])
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= CABINA Y TESTERO =================
def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); vf, vp, vl = vent(lv); bv = lambda q: q if d1 else 0; zo = lambda k, a, b: tex.uv_zona(k, a, b)
    # ---- puerta frontal: ventana, manilla y barra de encima
    FC = lambda x, z, o=0.: V((x, -YN-o, z)); marco(P, vp, FC, -.004, .040, -.05, .014, 'inox'); lamina(G, [FC(a, b, -.014) for a, b in vp], '$cristal', (0, -1, 0))
    if d2:
        P.tube([FC(-.34, 2.735, -.01), FC(-.34, 2.735, .055), FC(-.32, 2.80, .06), FC(.32, 2.80, .06), FC(.34, 2.735, .055), FC(.34, 2.735, -.01)], .013, 8, 'inox', bend=.04, seg=3)
        P.box(FC(-.285, 1.905, 0), FC(-.245, 2.065, .012)+V((0, 0, 0)), 'inox', .004); P.cyl(FC(-.265, 1.975, .005), FC(-.265, 1.975, .05), .014, 8, 'inox'); P.box(FC(-.275, 1.963, .038), FC(-.145, 1.987, .054), 'inox', .004)
        P.tube([FC(.02, 2.10, .03), FC(-.05, 2.40, .05), FC(.02, 2.73, .03)], .008, 5, 'negro'); P.tube([FC(-.10, 2.18, .03), FC(-.035, 2.58, .03)], .010, 5, 'goma'); P.cyl(FC(.02, 2.735, -.01), FC(.02, 2.735, .045), .018, 8, 'negro')
    for s in (1, -1):
        esp = lambda v: V((s*v[0], v[1], v[2])); FS = lambda x, z, o=0.: esp(F(x, z, o)); DS = lambda y, z, o=0.: esp(D(y, z, o)); S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0); nf, nd = esp(NF), esp(ND)
        # ---- parabrisas y ventana lateral con sus aros claros, y ventanilla de la puerta
        marco(P, vf, FS, -.004, .042, -.05, .014, 'inox'); lamina(G, [FS(a, b, -.014) for a, b in vf], '$cristal', nf)
        marco(P, vl, DS, -.004, .042, -.05, .014, 'aro'); lamina(G, [DS(a, b, -.014) for a, b in vl], '$cristal', nd)
        marco(P, H['puerta'], S, -.004, .020, -.05, .006, 'negro'); lamina(G, [S(a, b, -.018) for a, b in H['puerta']], '$cristal', X)
        # ---- limpiaparabrisas
        if d2:
            a = FS(.57, 1.985, .03); b = FS(.86, 2.16, .05); P.cyl(FS(.57, 1.985, -.01), FS(.57, 1.985, .045), .022, 10, 'negro'); P.viga(a, a.lerp(b, .55), .026, .018, nf, 'negro', .003); P.tube([a, b], .008, 5, 'negro'); P.tube([FS(.70, 2.13, .025), b-nf*.02, FS(1.02, 2.20, .025)], .010, 5, 'goma')
        # ---- cajetin del faro: casi a ras por dentro, sobresale hacia la esquina
        z0, z1 = tex.CIN_Z; q = [(s*x, y) for x, y in ((.862, -9.15), (.862, -9.272), (1.150, -9.272), (1.168, -9.262), (1.199, -9.10), (1.10, -9.05))]; P.loft([[V((*p, z)) for p in q] for z in (z0-.004, z1+.004)], 'azul')
        yf = -9.272; f = lambda x, z, o=0.: V((x, yf-o, z)); c = [(s*1.008-.112, 1.480), (s*1.008+.112, 1.480), (s*1.008+.112, 1.704), (s*1.008-.112, 1.704)]; lamina(P, [f(*p, .002) for p in c], 'cofre', (0, -1, 0))
        if d2: marco(P, c, f, -.001, .013, 0, .007, 'azul')
        if d1: [P.bolt((s*1.008+i*.130, yf, 1.592+j*.126), (0, -1, 0), .006, 'acero') for i in (-1, 1) for j in (-1, 1)]
        o = f(s*1.008, 1.592, .002); P.lathe(o, (0, -1, 0), [(.103, 0), (.103, .012), (.094, .018), (.084, .010), (.05, .002), (0, 0)] if d2 else [(.103, 0), (.094, .015), (0, .004)], 24, 'inox'); P.lathe(o+V((0, -.008, 0)), (0, -1, 0), [(.083, 0), (.055, .012), (0, .017)], 18, '$faro')
        # ---- puerta: junta, manilla, pasamanos rehundidos, barra de encima y umbral
        if d2:
            P.box(S(-7.955, 1.93, 0), S(-7.915, 2.09, .010), 'inox', .003); P.cyl(S(-7.935, 2.04, 0), S(-7.935, 2.04, .055), .014, 8, 'inox'); P.box(S(-7.95, 2.028, .042), S(-7.80, 2.052, .058), 'inox', .004)
            for y in (-8.10, -7.355):
                m = (lambda z, o: S(y, z, o)) if y > -8.04 else (lambda z, o: esp(V((W-.006+o, y, z)))); P.box(m(1.37, -.02)-V((0, .055, 0)), m(2.61, .004)+V((0, .055, 0)), 'negro', 0); P.tube([m(1.40, 0), m(1.40, .040), m(2.58, .040), m(2.58, 0)], .015, 8, 'inox', bend=.03, seg=2)
            t = [(W-.01, 2.70), (W+.045, 2.73), (W+.02, 2.845)]; P.tube([V((s*t[0][0], -8.03, t[0][1])), V((s*t[1][0], -8.03, t[1][1])), V((s*t[2][0], -7.99, t[2][1])), V((s*t[2][0], -7.47, t[2][1])), V((s*t[1][0], -7.43, t[1][1])), V((s*t[0][0], -7.43, t[0][1]))], .014, 8, 'inox', bend=.05, seg=3)
            P.box(S(-8.02, 1.36, -.01), S(-7.44, 1.378, .022), 'inox', .003)
            q = H['ranura']; marco(P, q, S, -.004, .010, -.09, .005, 'crema'); lamina(P, [S(a, b, -.08) for a, b in ((-7.93, 1.09), (-7.52, 1.09), (-7.52, 1.20), (-7.93, 1.20))], 'cofre', X); P.box(S(-7.92, 1.085, -.08), S(-7.53, 1.10, .008), 'acero', 0)
            P.box(DS(-8.76, 1.265, -.004), DS(-8.755, 1.275, .012), 'crema', 0); P.lathe(DS(-8.65, 1.235, -.002), nd, [(.016, 0), (.016, .006), (0, .008)], 10, 'acero')
            P.box(V((s*1.255-.03, -8.36, 3.03)), V((s*1.255+.03, -8.20, 3.085)), 'cofre', .006)          # taco de izado del techo
        # ---- cajon y tope: vastago y plato de cinco lados
        a, b = sorted((s*.69, s*1.175)); y1 = -8.95; P.box((a, -9.46, .825), (b, y1, 1.24), 'crema', bv(.008)); c = s*.935; P.lathe((c, -9.455, 1.06), (0, -1, 0), [(.165, 0), (.165, .02), (.128, .03), (.122, .24), (.135, .245), (.135, .275), (.105, .28), (.105, .40)] if d2 else [(.125, 0), (.125, .28), (.105, .40)], 20, 'negro', True)
        if d1: [P.bolt((c+x, -9.46, 1.06+z), (0, -1, 0), .015, 'crema') for x in (-.20, .20) for z in (-.175, .15)]
        q = roundpoly([(.60, 1.06), (.74, .865), (1.33, .865), (1.37, .95), (1.37, 1.17), (1.33, 1.255), (.74, 1.255)], .025 if d2 else .001, (3, 2, 1)[lv]); P.loft([[V((s*(.985+(x-.985)*k), y, 1.06+(z-1.06)*k)) for x, z in q] for y, k in ((-9.835, .97), (-9.85, 1.), (-9.925, 1.), (-9.945, .985), (-9.957, .55), (-TOPES/2, .02))], 'negro')
        # ---- mangas de freno, con sus llaves
        if d2:
            for x in (.45, .60):
                x *= s; P.box((x-.028, -YN-.05, .79), (x+.028, -YN+.05, .85), 'acero', .008); P.cyl((x, -YN-.03, .84), (x, -YN-.03, .90), .018, 8, 'acero'); P.viga((x+.035, -YN-.045, .82), (x+.035, -YN-.045, .97), .012, .010, (0, -1, 0), 'rojo' if abs(x) > .5 else 'negro', 0)
                P.tube([(x, -YN-.04, .80), (x, -YN-.14, .74), (x-.03*s, -YN-.17, .50), (x-.12*s, -YN-.12, .40), (x-.20*s, -YN-.05, .50), (x-.20*s, -YN+.0, .66)], .024, 8, 'goma', bend=.12)
    # ---- hueco del enganche, gancho y husillo
    y0, y1 = -YN, -9.0; x, a, b = .325, .775, 1.21
    for q, o in (([(-x, y1, a), (x, y1, a), (x, y1, b), (-x, y1, b)], (0, -1, 0)), ([(-x, y0, a), (-x, y1, a), (-x, y1, b), (-x, y0, b)], X_), ([(x, y0, a), (x, y1, a), (x, y1, b), (x, y0, b)], (-1, 0, 0)), ([(-x, y0, b), (x, y0, b), (x, y1, b), (-x, y1, b)], (0, 0, -1)), ([(-x, y0, a), (x, y0, a), (x, y1, a), (-x, y1, a)], (0, 0, 1))): lamina(P, q, 'negro', o)
    P.box((-.06, -9.40, .99), (.06, -9.0, 1.10), 'hierro', bv(.012)); P.tube([(0, -9.36, 1.06), (0, -9.50, 1.10), (0, -9.57, 1.05), (0, -9.57, .97), (0, -9.50, .95)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.07, .07): P.box((x-.011, -9.42, .72), (x+.011, -9.34, 1.05), 'hierro', .005)
        P.cyl((-.10, -9.38, .74), (.10, -9.38, .74), .022, 8, 'hierro'); P.cyl((0, -9.38, .84), (0, -9.38, .50), .018, 8, 'acero'); P.cyl((-.10, -9.38, .61), (.10, -9.38, .61), .020, 8, 'hierro')
    # ---- faldon delantero: sigue la planta y se mete hacia abajo
    n1 = (4, 3, 1)[lv]; f1, f2, f3 = planta(min(lv+1, 2)); pt = [(V((0, -YN, 0)), V((0, -1, 0))), (V((.36, -YN, 0)), V((NF.x*.5, -1, 0)).normalized())]+[(F(.36+(1.12-.36)*i/2, 0), NF) for i in (1,)]+f2[::-1]+[(D(-8.75, 0), ND), (D(-8.35, 0), ND), (V((W, -8.08, 0)), V((1, 0, 0))), None]
    FI = ((.755, .030), (.62, .045), (.50, .085), (.40, .165), (.32, .290)) if d2 else ((.755, .03), (.52, .07), (.32, .29))
    MI = (NF+ND)/(1+NF.dot(ND))                                         # inglete de la esquina
    for s in (1, -1):
        esp = lambda v: V((s*v[0], v[1], v[2])); RR_ = []
        for i, q in enumerate(pt):
            fila = []
            for z, k in FI:
                if q is None: y = -7.79+(z-.32)/.67*.43; p, n = V((W, y, 0)), V((1, 0, 0))
                else: p, n = q
                zz = z if z < .70 else min(bajo(p.y)+.02, 1.0) if q else ZP+.01; p = V((W, -7.79+(zz-.32)/.67*.43, 0)) if q is None else p; w = p-n*k; w = w.lerp(V((*B2, 0))-MI*k, min(1, k/.16)) if 3 <= i < 3+len(f2) else w; fila.append(V((w.x, w.y, zz)))
            RR_.append(fila)
        ac = [0]
        for a, b in zip(RR_, RR_[1:]): ac.append(ac[-1]+(b[1]-a[1]).length)
        vs = [esp(p) for f_ in RR_ for p in f_]; m = len(FI); fs = []; uv = []
        for i in range(len(RR_)-1):
            for j in range(m-1):
                f_ = [i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1]; q = [vs[k] for k in f_]; n = (q[2]-q[0]).cross(q[3]-q[1]); o = esp(pt[i][1]); f_ = f_[::-1] if n.dot(o) < 0 else f_; fs.append(f_); uv.append([zo('bajo', ac[k//m]*.9+1, RR_[k//m][k % m].z) for k in f_])
        P.ab.add(P.npr); P.add(vs, fs, '#uv', uv)
        P.ab.add(P.npr); P.add([v+V((-s*.012, .012, 0)) for v in vs], [f_[::-1] for f_ in fs], 'bastidor')          # cara interior
        if d2:
            for a, b, c in ((-7.98, -7.58, .90), (-8.02, -7.74, .52)):          # escalones en el faldon
                k = np.interp(c, [.32, .40, .50, .62, .755], [.29, .165, .085, .045, .03]); P.box((s*(W-k-.04), a, c-.055), (s*(W-k+.008), b, c+.055), 'negro', .006); P.box((s*(W-k-.03), a+.02, c-.05), (s*(W-k+.016), b-.02, c-.035), 'acero', 0)
        # rejilla del quitapiedras junto a la rueda y soporte de la hoja
        P.viga((s*.55, -8.9, .45), (s*.55, -9.12, .24), .10, .03, X_, 'bastidor')
    n = (8, 6, 3)[lv]; R = []
    for i in range(-n, n+1):
        u = i/n; a = abs(u); x = 1.05*u; y = -9.42+.42*a**2.2; R.append([V((x, y, .195)), V((x, y+.03, .165)), V((x, y+.30, .275)), V((x, y+.30, .30)), V((x, y+.02, .215))])
    P.loft(R, 'bastidor')
    # ---- frente del lomo: foco tras un cristal cuadrado y dos rejillas triangulares
    L = lambda x, z, o=0.: V((x, -YL+(z-2.92)*.06/.53-o, z)); nn = V((0, -1, .11)).normalized(); marco(P, [(-.215, 3.0), (.215, 3.0), (.215, 3.40), (-.215, 3.40)], L, -.004, .022, -.004, .014, 'cofre')
    lamina(P, [L(-.215, 3.0, .003), L(.215, 3.0, .003), L(.215, 3.40, .003), L(-.215, 3.40, .003)], 'negro', nn); P.lathe(L(0, 3.205, .004), nn, [(.150, 0), (.150, .012), (.135, .018), (.09, .008), (0, .003)], 24, 'optica'); P.lathe(L(0, 3.205, .012), nn, [(.120, 0), (.07, .016), (0, .022)], 18, '$faro')
    for s in (1, -1):
        q = [(s*.262, 3.02), (s*.505, 3.02), (s*.262, 3.38)]; lamina(P, [L(a, b, .004) for a, b in q], 'negro', nn)
        if d2:
            q = q if s > 0 else q[::-1]; marco(P, q, L, 0, .014, 0, .010, 'cofre')
            for z in (3.07, 3.12, 3.17, 3.22, 3.27): P.viga(L(s*.27, z, .008), L(s*(.500-(z-3.02)*.675), z, .008), .016, .006, nn, 'cofre', 0)
        # costado del lomo: tres registros, junta y cancamo
        m = V((s, 0, PL)).normalized(); LL = lambda y, z, o=0.: V((s*(XT+(ZL-z)*PL), y, z))+m*o
        if d2:
            for y in (-8.55, -8.20, -7.85): lamina(P, [LL(y-.05, 3.27, .003), LL(y+.05, 3.27, .003), LL(y+.05, 3.36, .003), LL(y-.05, 3.36, .003)], 'negro', m)
            for y in (-7.27, -5.32): P.viga(LL(y, pie(y)[1]+.005, .004), LL(y, 3.445, .004), .045, .018, m, 'azul', 0)
            for y in (-9.0, -6.9, -5.0, -2.9): P.box((s*.33-.02, y-.03, 3.42), (s*.33+.02, y+.03, 3.50), 'cofre', .006)
    if d2:
        for y in (-7.27, -5.32): P.box((-XT, y-.022, 3.448), (XT, y+.022, 3.462), 'azul', 0)
    P.box((-.24, -9.05, 3.445), (.24, -7.60, 3.47), 'azul', bv(.006))
    # ---- interior de la cabina
    if d2:
        zz = lambda q: [V((*p, 0)) for p in q]
        for s in (1, -1):
            for ext, hue, f, n in (([(-9.07, 1.36), (-8.12, 1.36), (-8.12, 2.74), (-9.07, 2.74)], vl, lambda y, z: D(y, z, -.05), (-ND.x*s, -ND.y, 0)), ([(.36, 1.36), (1.15, 1.36), (1.15, 2.74), (.36, 2.74)], vf, lambda x, z: F(x, z, -.05), (-NF.x*s, -NF.y, 0)), ([(-8.12, 1.36), (-7.30, 1.36), (-7.30, 2.74), (-8.12, 2.74)], H['puerta'], lambda y, z: V((W-.05, y, z)), (-s, 0, 0))):
                pts = ext+hue
                for t in tessellate_polygon([zz(ext), zz(hue)]): lamina(P, [V((s*f(*pts[i]).x, *f(*pts[i]).yz)) for i in t], 'interior', n)
        ext = [(-.36, 1.36), (.36, 1.36), (.36, 2.74), (-.36, 2.74)]; pts = ext+vp
        for t in tessellate_polygon([zz(ext), zz(vp)]): lamina(P, [(pts[i][0], -YN+.05, pts[i][1]) for i in t], 'interior', (0, 1, 0))
        for s in (1, -1):                                               # pupitre partido por el paso a la puerta frontal
            a, b = sorted((s*.40, s*1.02)); P.box((a, -9.0, 1.36), (b, -8.62, 1.96), 'mesa', .02); P.prism([(-8.98, 1.96), (-8.58, 1.96), (-8.62, 2.0), (-8.90, 2.12), (-8.98, 2.12)], 'x', a, b, 'mesa'); lamina(P, [(a+.03, -8.635, 2.008), (b-.03, -8.635, 2.008), (b-.03, -8.885, 2.115), (a+.03, -8.885, 2.115)][::1 if True else -1], '#uv', (0, .5, 1), [tex.uv_rect(tex.PAN, i, j) for i, j in ((1, 0), (0, 0), (0, 1), (1, 1))])
            x = s*.72; P.box((x-.23, -8.28, 1.78), (x+.23, -7.86, 1.88), 'asiento', .03); P.box((x-.22, -7.92, 1.86), (x+.22, -7.82, 2.42), 'asiento', .03); P.cyl((x, -8.07, 1.36), (x, -8.07, 1.80), .05, 8, 'negro')
            lamina(P, [F(s*.40, 2.45, -.07), F(s*1.08, 2.45, -.07), F(s*1.08, 2.69, -.07), F(s*.40, 2.69, -.07)] if s < 0 else [F(.40, 2.58, -.07), F(1.08, 2.58, -.07), F(1.08, 2.69, -.07), F(.40, 2.69, -.07)], 'cortina', (0, -1, 0))
        P.tube([(-.62, -8.62, 2.10), (-.62, -8.55, 2.16), (-.55, -8.52, 2.18)], .012, 5, 'negro')
        q = [(-1.14, -9.05), (-.36, -9.33), (.36, -9.33), (1.14, -9.05), (1.44, -8.14), (1.44, -7.32), (-1.44, -7.32), (-1.44, -8.14)]; lamina(P, [(*p, 2.745) for p in q], 'interior', (0, 0, -1))
    q = [(-1.13, -9.02), (-.36, -9.30), (.36, -9.30), (1.13, -9.02), (1.43, -8.14), (1.43, -7.32), (-1.43, -7.32), (-1.43, -8.14)]; lamina(P, [(*p, 1.36) for p in q], 'mesa', (0, 0, 1)); lamina(P, [(-1.45, -7.32, 1.35), (1.45, -7.32, 1.35), (1.45, -7.32, 2.80), (-1.45, -7.32, 2.80)], 'interior', (0, -1, 0))
X_ = (1, 0, 0)

# ================= CUERPO CENTRAL =================
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; H = huecos(lv); X = X_
    for M in (I4, ROT):
        P.M = M
        for s in (1, -1):
            S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0)
            # ---- rejillas de lamas verticales, rehundidas
            for L, z0, z1, k in ((tex.ALTAS, 2.096, 2.615, 'a'), (tex.BAJAS, 1.43, 1.97, 'b')):
                for i, a in enumerate(L):
                    y0, y1 = -a-.35, -a+.35
                    if not d2: lamina(P, [S(y0-.03, z0-.02, .004), S(y1+.03, z0-.02, .004), S(y1+.03, z1+.02, .004), S(y0-.03, z1+.02, .004)], '#uv', X, UVR(tex.REJ)); continue
                    q = H[f'{k}{i}']; marco(P, q, S, -.012, .010, -.05, .005, 'azul'); lamina(P, [S(*p, -.048) for p in q], 'negro' if d1 else '#uv', X, None if d1 else UVR(tex.REJ))
                    if d1:
                        for j in range(9): y = y0+.012+(y1-y0-.024)*j/9; w = (y1-y0-.024)/9; lamina(P, [S(y, z0+.01, -.008), S(y+w*.72, z0+.01, -.040), S(y+w*.72, z1-.01, -.040), S(y, z1-.01, -.008)], 'azul', (s, .5, 0)); P.box(S(y-.004, z0+.01, -.03), S(y+.004, z1-.01, -.004), 'azul', 0)
            if d2:
                # ---- registros del techo: ranuras de ventilacion, tacos de izado y juntas
                nt = V((.055, 0, .28)); zr = 3.186; dr = .81; xr = W-dr; T = lambda y, d, o=0.: V((s*(W-d), y, float(np.interp(d, TD, TZ_))+o))
                for y in (-6.75, -5.95, -4.9, -4.05, -3.2): P.box(T(y-.27, .82, -.012), T(y+.27, .77, .010), 'negro', .004)
                for y in (-7.05, -5.52, -5.12, -2.66): P.box(T(y-.10, .72, -.01), T(y+.10, .62, .035), 'cofre', .008)
                for y in (-7.27, -5.32, -2.42):
                    for a, b in zip((.44, .60, .777, .98), (.60, .777, .98, 1.02)): P.viga(T(y, a, .002), T(y, b, .002), .035, .012, (0, 0, 1), 'azul', 0)
                for a, b in ((-7.25, -5.34), (-5.30, -2.44)): P.viga(T(a, .45, .003), T(b, .45, .003), .02, .012, (s*.4, 0, 1), 'azul', 0)
        # ---- radiadores: tramo central oscuro del lomo, con la pieza clara en medio
        for s in (1, -1):
            m = V((s, 0, PL)).normalized(); xb, zb = pie(-1.); LL = lambda y, z, o=0.: V((s*(XT+(ZL-z)*PL), y, z))+m*o
            for a, b in ((-2.42, -1.27), (-1.27, -.14)): lamina(P, [LL(a, zb-.02, -.03), LL(b, zb-.02, -.03), LL(b, ZL, -.03), LL(a, ZL, -.03)], '#uv', m, UVR(tex.RAD))
            for y in (-2.40, -1.27, -.16): P.viga(LL(y, zb, -.015), LL(y, ZL, -.015), .05, .05, m, 'azul', 0)
            P.viga(LL(-2.42, zb+.01, -.01), LL(0, zb+.01, -.01), .04, .05, m, 'azul', 0); P.viga(LL(-2.42, ZL-.01, -.01), LL(0, ZL-.01, -.01), .04, .05, m, 'azul', 0)
        P.box((-XT-.005, -2.42, 3.40), (XT+.005, 0, 3.425), 'negro', 0)
        for a, b in ((-2.38, -1.29), (-1.25, -.16)): lamina(P, [(-XT+.03, a, 3.43), (XT-.03, a, 3.43), (XT-.03, b, 3.43), (-XT+.03, b, 3.43)], '#uv', (0, 0, 1), UVR(tex.RAD))
        for y in (-2.40, -1.27, -.09): P.box((-XT, y-(.02 if y < -.1 else .06), 3.42), (XT, y+(.02 if y < -.1 else .09), 3.455), 'azul' if y < -.1 else 'crema', 0)
        # ---- escape sobre el motor
        P.box((-.22, -3.36, 3.445), (.22, -2.96, 3.475), 'hollin', bv(.008)); P.loft([[V((x*k, -3.16+(y+3.16)*k, z)) for x, y in ((-.17, -3.32), (.17, -3.32), (.17, -3.0), (-.17, -3.0))] for z, k in ((3.47, 1.), (3.50, 1.), (3.50, .86), (3.44, .84))], 'hollin') if d2 else None
        P.lathe((0, -6.05, 3.445), (0, 0, 1), [(.26, 0), (.26, .012), (.20, .020), (0, .020)], 20, 'azul')
    P.M = I4
    # ---- faldon central: chapa que se mete por abajo, con el simbolo de Renfe
    FI = ((ZP+.01, .035, 0), (.80, .040, .20), (.62, .060, .38), (.45, .125, .56), (.35, .215, .69), (.28, .320, .79)) if d2 else ((ZP+.01, .035, 0), (.62, .06, .38), (.28, .32, .79))
    ym = lambda z: 3.16+(z-.28)/.71*.48
    for s in (1, -1):
        ks = [-1, -.6, -.2, .2, .6, 1] if d2 else [-1, 1]; vs = [V((s*(W-k), t*ym(z), z)) for t in ks for z, k, _ in FI]; m = len(FI); fs = []; uv = []
        for i in range(len(ks)-1):
            for j in range(m-1):
                f = [i*m+j, (i+1)*m+j, (i+1)*m+j+1, i*m+j+1]; q = [vs[k] for k in f]; f = f[::-1] if (q[2]-q[0]).cross(q[3]-q[1]).x*s < 0 else f; fs.append(f); uv.append([tex.uv_fal(s*ks[k//m]*ym(FI[k % m][0]), FI[k % m][2]) for k in f])
        P.ab.add(P.npr); P.add(vs, fs, '#uv', uv)
        for e in (1, -1): q = [V((s*(W-k), e*ym(z), z)) for z, k, _ in FI]; lamina(P, q+[V((s*.6, e*ym(.28), .28)), V((s*.6, e*ym(ZP), ZP+.01))], 'bastidor', (0, e, 0))
        P.box((s*(W-.09), -8.1, ZP-.012), (s*(W-.003), 8.1, ZP+.02), 'bastidor', 0)
        if d2:
            for y in (-2.55, 2.55): P.box((s*(W-.32), y-.05, .235), (s*(W-.22), y+.05, .30), 'cofre', .005)
    P.box((-1.20, -3.15, .27), (1.20, 3.15, .30), 'bastidor', 0); P.box((-1.44, -8.1, 1.0), (1.44, 8.1, 1.05), 'negro', 0); [P.box((-1.1, min(e*8.1, e*8.95), 1.0), (1.1, max(e*8.1, e*8.95), 1.05), 'negro', 0) for e in (1, -1)]
    for y in (-5.5, 5.5): P.box((-.55, y-.9, .80), (.55, y+.9, 1.02), 'negro', bv(.02))

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    """bastidor y cajas de grasa por dentro de las ruedas; entre ellas asoman la viga central, los muelles y los frenos"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bastidor'; h = EMP/2; bv = lambda q: q if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        P.prism([(-2.05, .60), (-1.0, .60), (-.55, .44), (.55, .44), (1.0, .60), (2.05, .60), (2.05, .82), (1.2, .84), (.6, .70), (-.6, .70), (-1.2, .84), (-2.05, .82)], 'x', s*.50, s*.66, B, bv(.012))          # larguero interior
        for y in (-h, h): P.box((s*.46, y-.17, RR-.17), (s*.68, y+.17, RR+.17), 'cofre', bv(.02))
        # viga central en forma de barca y su bajo
        P.prism([(-.80, .26), (.80, .26), (.80, .30), (.42, .41), (.42, .52), (-.42, .52), (-.42, .41), (-.80, .30)], 'x', s*.62, s*1.16, B, bv(.010))
        # columna central: biela de arrastre y amortiguador
        P.cyl((s*1.10, 0, .60), (s*1.10, 0, .99), .085, 16, 'cofre'); P.lathe((s*1.10, 0, .62), (0, 0, 1), [(.12, 0), (.14, .03), (.14, .07), (.10, .10)], 16, B, True) if d2 else None; P.box((s*1.0, -.15, .30), (s*1.20, .15, .62), B, bv(.012)); P.box((s*1.02, -.10, .165), (s*1.19, .10, .30), 'cofre', bv(.01))
        if d2: P.box((s*1.19, -.115, .33), (s*1.207, .115, .56), 'cofre', .004); [P.bolt((s*1.205, y, z), X, .014, 'acero') for y in (-.09, .09) for z in (.355, .535)] if d1 else None
        for e in (1, -1):
            # muelle secundario con su vaso, y horquilla que lo abraza
            y = e*.60; c = lambda z: V((s*1.06, y, z)); P.lathe(c(.52), (0, 0, 1), [(.10, 0), (.165, .02), (.175, .05), (.175, .24), (.16, .26), (.12, .27)] if d2 else [(.17, 0), (.17, .26)], 18, 'cofre', True)
            if d1: P.coil(c(.78), c(.99), .125, .022, 3.0, 'muelle', seg=12, n=6)
            P.cyl(c(.76), c(.985), .085 if d1 else .13, 12, 'goma')
            if d2:
                P.box(c(.60)+V((s*.172, -.075, -.03)), c(.66)+V((s*.180, .075, .02)), 'aro', 0)          # chapa de caracteristicas
                for k in (1, -1): P.viga((s*1.20, y+k*.20, .30), (s*1.20, y+k*.215, .70), .055, .035, X, B, .005)
                P.viga((s*1.10, e*.42, .47), (s*1.10, e*.78, .34), .08, .05, X, B, .006); P.cyl((s*1.10, y, .33), (s*1.10, y, .52), .055, 10, 'cofre'); P.lathe((s*1.17, e*.76, .335), X, [(.055, 0), (.055, .05), (.03, .06), (0, .06)], 12, 'acero')
                P.tube([(s*1.12, e*.92, .72), (s*1.16, e*.98, .60), (s*1.14, e*.94, .42), (s*1.08, e*.84, .32)], .020, 7, 'cable', bend=.08)
            # mordaza del disco: cilindro redondo junto a la rueda, por fuera, y brazo
            y = e*(h+.39); P.cyl((s*.86, y, RR-.02), (s*1.06, y, RR-.02), .115, 18, 'cofre', bev=bv(.012)); P.lathe((s*1.06, y, RR-.02), X, [(.118, 0), (.128, .008), (.128, .028), (.10, .036), (.05, .040), (0, .040)] if d2 else [(.12, 0), (0, .04)], 20, B, True)
            if d1: [P.bolt((s*1.094, y+.098*cos(k*pi/4), RR-.02+.098*sin(k*pi/4)), X, .011, 'acero') for k in range(8)]
            P.viga((s*.90, y, RR+.05), (s*.90, y-e*.02, .86), .12, .10, X, B, bv(.008))
            if d2: P.tube([(s*1.0, y, RR+.09), (s*1.05, y+e*.05, RR+.22), (s*.98, y+e*.02, .90)], .014, 6, 'cable', bend=.06); P.box((s*.90, min(e*(h+.12), e*(h+.33)), RR+.02), (s*1.035, max(e*(h+.12), e*(h+.33)), RR+.10), 'hierro', .01)
            # quitapiedras con rejilla y tubo de arena
            P.box((s*.72, min(e*(h+.52), e*(h+1.02)), .245), (s*1.02, max(e*(h+.52), e*(h+1.02)), .275), B, bv(.004)); lamina(P, [(s*.73, e*(h+.54), .2765), (s*1.01, e*(h+.54), .2765), (s*1.01, e*(h+1.0), .2765), (s*.73, e*(h+1.0), .2765)], '#uv', (0, 0, 1), UVR(tex.EST))
            P.viga((s*.87, e*(h+.54), .255), (s*.87, e*(h+.36), .10), .16, .02, (0, e, 1), B, 0); P.viga((s*.80, e*(h+.70), .27), (s*.62, e*(h+.45), .66), .07, .03, (0, 1, 0), B, 0)
            if d2: P.tube([(s*.95, e*(h+.80), .30), (s*.90, e*(h+.60), .24), (s*.83, e*(h+.38), .09)], .018, 7, 'acero', bend=.08)
        if d1: P.tube([(s*.70, -2.0, .86), (s*.70, 0, .74), (s*.70, 2.0, .86)], .014, 5, 'cable'); P.tube([(s*1.12, -.95, .80), (s*1.0, -.4, .74), (s*1.0, .4, .74), (s*1.12, .95, .80)], .011, 5, 'oxido', bend=.05)
    P.box((-.62, -.30, .42), (.62, .30, .72), B, bv(.02))
    for y in (-2.0, 2.0): P.box((-.94, y-.05, .74), (.94, y+.05, .86), B, bv(.006))
    for e in (1, -1): P.lathe((-.24, e*h, RR), X_, [(.15, 0), (.29, .04), (.31, .12), (.31, .36), (.29, .44), (.15, .48)], 18, 'cofre', True); P.cyl((0, e*(h-.28), RR), (0, e*.28, .62), .06, 12, 'hierro')          # reductoras y cardan
def eje(P):
    """rueda monobloque con el disco de freno atornillado a la cara y tapa oscura con agujeros"""
    lv = P.lv; p = [(.10, .72), (.10, .905), (.345, .905), (.350, .925), (.505, .925), (.510, .905), (.535, .912), (.5725, .912), (.575, .834), (.5785, .80), (.588, .782), (.6035, .772), (.6035, .757), (.590, .747), (.50, .747), (.49, .735), (.28, .735), (.27, .72)]
    for s in (1, -1):
        X = (s, 0, 0)
        if lv < 2:
            k = len(P.c); n = P.sg(44); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 44, 'rueda', False); P.c[k+3*n:k+4*n] = ['disco']*n; P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
            P.lathe((s*.905, 0, 0), X, [(.340, 0), (.340, .030), (.330, .038), (.13, .038), (.12, .055), (.09, .060), (0, .060)], 32, 'cofre', False)
            for j in range(12):
                a = j*pi/6+.13; c = (s*.9435, .262*cos(a), .262*sin(a)); P.lathe(c, X, [(.048, 0), (.040, .001), (0, .001)], 12, 'negro', False)
                if lv == 0: P.bolt((s*.943, .315*cos(a+pi/12), .315*sin(a+pi/12)), X, .012, 'acero')
            P.viga((s*.967, -.03, -.022), (s*.967, .03, .022), .018, .004, X, 'aro', 0)          # trazo blanco del cubo
        else: k = len(P.c); n = P.sg(36); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in ((.005, .74), (.005, .93), (.34, .93), (.505, .925), (.5725, .912), (.578, .80), (.6035, .757), (.6035, .747), (.005, .74))], 36, 'rueda', False); P.c[k+n:k+2*n] = ['cofre']*n; P.c[k+2*n:k+3*n] = ['disco']*n
    P.cyl((-.74, 0, 0), (.74, 0, 0), .10, 14, 'polvo')

# ================= MONTAJE =================
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return r9.objeto(P, n)
    root = bpy.data.objects.new('Renfe_354', None); root.empty_display_size = 2; link(root); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = r9.objeto(P, 'Detalles'); cr = r9.objeto(G, 'Cristales')
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -PIV/2, RR); b2.location = (0, PIV/2, RR); b2.rotation_euler = (0, 0, pi)
    for o in (cj, det, cr, b1, b2): o.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-1, 1, 1, -1)): e.parent = b; e.location = (0, y*EMP/2, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                         # chapas grandes: un solo tono, sin sombras triangulares
        if len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): r9.pista(e, 'Ruedas_avance', [(t, ((1 if i < 2 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col
if __name__ == '__main__': r9.generar('Renfe_354', '354', SAL+'/', montar)
