"""Renfe 1920 (319-020-4): geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y (el extremo de las lumbreras; el radiador queda en el otro), Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
Las herramientas de mallas y la exportacion son las de la 269; lo demas es propio."""
import bpy, os, sys, math, importlib.util, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
def cargar(n, f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
r9 = cargar('modelo_269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); tex = cargar('texturas_319', AQUI+'/texturas.py'); r9.tex = tex
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, Casco, lamina, marco, UVR, rr, MAT = r9.P3, r9.oclusion, r9.roundpoly, r9.Casco, r9.lamina, r9.marco, r9.UVR, r9.rr, r9.MAT; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- datos publicados
TOPES, PIV, W, RR = 19.55, 11.552, 1.40, .508
# ---- cotas medidas en las fotos, con las camaras reconstruidas (ver README)
EJES = (-2.554, -.728, 1.433)                                  # ejes respecto al pivote; fuera, hacia -Y
XF, RY, W_R = 1.325, .075, .75; ZP, ZT, ZB = 2.93, 3.71, 1.30  # esquina; quiebro del frente, arranque del techo y del canto de abajo
Y0Z = ([1.20, 2.93, 3.71, 3.86, 4.10], [9.434, 9.450, 9.232, 9.190, 9.120]); MZ = ([2.93, 3.70], [.226, .172])          # quilla del morro y su apertura
YA, MA = 9.255, .11                                            # faldon rojo: |y| en el eje y apertura
PERF = [(1.400, 3.71), (1.396, 3.750), (1.375, 3.800), (1.335, 3.842), (1.26, 3.875), (1.0, 3.945), (.70, 4.020), (.45, 4.065), (.20, 4.090), (0, 4.100)]
PARAB = [(.075, 3.0), (1.300, 3.0), (1.285, 3.665), (.085, 3.665)]
VENTAN = [(-8.05, 2.83), (-8.05, 3.60), (-8.83, 3.60), (-8.985, 3.07), (-8.955, 2.955), (-8.83, 2.83)]; VPUERTA = ((-7.955, 2.80), (-7.60, 3.50))
YL = -8.15                                                     # donde el entrante de los lados del foco se funde con el techo

y0 = lambda z: float(np.interp(z, *Y0Z)); mz = lambda z: float(np.interp(z, *MZ))
def yf(x, z): return y0(z)-mz(z)*abs(x)
F = lambda x, z, o=0.: V((x, -yf(x, z)-o, z)); A_ = lambda x, z, o=0.: V((x, -(YA-MA*abs(x))-o, z))
def esquina(z, t, f=F):
    """contorno de la esquina +X a la altura z: punto y normal; t = 0 en el frente, 1 en el costado"""
    A = f(XF, z); E = f(W, z); B = V((W, E.y+RY, z)); a, b, c = (1-t)**2, 2*t*(1-t)*W_R, t*t; p = (A*a+E*b+B*c)/(a+b+c); d = ((E-A).normalized()*(1-t)+(B-E).normalized()*t).normalized(); return p, V((d.y, -d.x, 0))
yb = lambda z: esquina(z, 1)[0].y if z > tex.zq(1.4)+.001 else esquina(z, 1, A_)[0].y
zv = lambda x: tex.zq(x)+.012+.115*(1-min(abs(x), XF)/1.40)            # canto de abajo de la cara verde
def redondo(q, r, n): return roundpoly(q, r, n) if r else q
def huecos(lv):
    n = (5, 2, 1)[lv]; r = lambda q: q if lv < 2 else 0; m = (28, 16, 12)[lv]
    return {'ojo': [(RO_*cos(2*pi*k/m), tex.ZO+RO_*sin(2*pi*k/m)) for RO_ in (tex.RO,) for k in range(m)], 'par': redondo(PARAB, r(.085), n), 'cab': redondo(VENTAN, r(.06), n) if lv < 2 else VENTAN, 'pta': redondo([(VPUERTA[0][0], VPUERTA[0][1]), (VPUERTA[1][0], VPUERTA[0][1]), VPUERTA[1], (VPUERTA[0][0], VPUERTA[1][1])], r(.05), n)}
def ordena(q):          # sentido antihorario
    a = sum(p[0]*r[1]-r[0]*p[1] for p, r in zip(q, q[1:]+q[:1])); return q if a > 0 else q[::-1]

def caja(lv):
    C = Casco(); H = huecos(lv); na = (6, 3, 1)[lv]; T = [k/na for k in range(na+1)]; pf = PERF if lv < 2 else [PERF[i] for i in (0, 3, 5, 7, 9)]
    # ---- costados, cada mitad con su tira
    for s in (1, -1):
        for a in (True, False):
            e = 1 if a else -1; ul = lambda y, z: tex.uv_lado(s, y, z, a); hu = [[(y+b, z) for b, z in H['ojo']] for y in tex.OJOS[s] if (y < tex.SP) == a]+[ordena([(e*y, z) for y, z in H[k]]) for k in ('cab', 'pta')]
            C.panel([(tex.SP, ZB), (tex.SP, ZT)]+[(e*yb(z), z) for z in (ZT, ZP, zv(XF), tex.zq(XF), ZB)], hu, lambda y, z: (s*W, y, z), (s, 0, 0), ul)
            G = [(0, ZB, 0), (.012, 1.255, .35), (.045, 1.226, .8), (.10, 1.214, 1.4)]; G = G if lv < 2 else G[::3]; L = (tex.SP, e*yb(ZB))
            for (d0, z0, a0), (d1, z1, a1) in zip(G, G[1:]): C.cara([(s*(W-d0), L[0], z0), (s*(W-d0), L[1], z0), (s*(W-d1), L[1], z1), (s*(W-d1), L[0], z1)], [(s*cos(q), 0, -sin(q)) for q in (a0, a0, a1, a1)], [ul(y, max(1.16, z-.03*(z < 1.25))) for y, z in ((L[0], z0), (L[1], z0), (L[1], z1), (L[0], z1))])
            C.cara([(s*(W-.10), L[0], 1.214), (s*(W-.10), L[1], 1.214), (0, L[1], 1.214), (0, L[0], 1.214)], [(0, 0, -1)]*4, [tex.sw('bastidor')]*4)
    # ---- extremos y techo
    for M in (I4, ROT):
        C.M = M
        for s in (1, -1):
            esp = lambda v: V((s*v[0], v[1], v[2])); uf = lambda p: tex.uv_frente(s*p[0], p[2])
            def us(p): q = M @ esp(p); return tex.uv_lado(1 if q.x > 0 else -1, q.y, q.z, M is I4)
            ut = lambda p: tex.uv_zona('techo', p[1], abs(p[0]))
            def cara(ps, ns, u): C.cara([esp(p) for p in ps], [esp(n) for n in ns], [(u(p) if callable(u) else u) for p in ps])
            nf = lambda z: V((mz(z), -1, 0 if z < ZP else .28)).normalized(); xs = (0, .10, .27, .58, 1.0, XF) if lv < 2 else (0, .27, 1.0, XF)
            C.panel([(x, zv(x)) for x in xs]+[(XF, ZP), (0, ZP)], [], lambda x, z: esp(F(x, z)), esp(nf(2)), lambda x, z: tex.uv_frente(s*x, z))
            C.panel([(0, ZP), (XF, ZP), (XF, ZT), (0, ZT)], [ordena(H['par'])], lambda x, z: esp(F(x, z)), esp(nf(3.3)), lambda x, z: tex.uv_frente(s*x, z))
            for a, b, n_ in ((None, ZP, 0), (ZP, ZT, .28)):
                for t0, t1 in zip(T, T[1:]):
                    za = lambda t: zv(XF) if a is None else a; q = [esquina(za(t0), t0), esquina(za(t1), t1), esquina(b, t1), esquina(b, t0)]; cara([p for p, _ in q], [V((m.x, m.y, n_*(1-t))).normalized() for (_, m), t in zip(q, (t0, t1, t1, t0))], uf if t0 < .5 else us)
            # vientre: la cara se mete hacia el faldon
            pr = [(0, 0), (.45, .75), (1, 1)] if lv < 2 else [(0, 0), (1, 1)]; col = [('f', x) for x in xs]+[('e', t) for t in T[1:]]; R_ = []
            for k, a in col:
                p = F(a, zv(a)) if k == 'f' else esquina(zv(XF), a)[0]; q = A_(a, tex.zq(a)) if k == 'f' else esquina(tex.zq(XF), a, A_)[0]; n = nf(2) if k == 'f' else esquina(2, a)[1]; dn = V((n.x*.25, n.y*.25, -1)).normalized(); R_.append([(V((p.x+(q.x-p.x)*v, p.y+(q.y-p.y)*v, p.z+(q.z-p.z)*u)), n.lerp(dn, v).normalized()) for v, u in ((v, u) for u, v in pr)])
            for A, B in zip(R_, R_[1:]): [cara([A[i][0], B[i][0], B[i+1][0], A[i+1][0]], [A[i][1], B[i][1], B[i+1][1], A[i+1][1]], uf) for i in range(len(pr)-1)]
            # faldon rojo, con la traviesa mas estrecha debajo
            na_ = V((MA, -1, 0)).normalized(); C.panel([(0, 1.22), (XF, 1.22)]+[(x, tex.zq(x)) for x in xs[::-1]], [], lambda x, z: esp(A_(x, z)), esp(na_), lambda x, z: tex.uv_frente(s*x, z)); C.panel([(0, .50), (1.12, .50), (1.30, .78), (1.30, 1.22), (0, 1.22)], [], lambda x, z: esp(A_(x, z)), esp(na_), lambda x, z: tex.uv_frente(s*x, z))
            for t0, t1 in zip(T, T[1:]): q = [esquina(z, t, A_) for z, t in ((1.22, t0), (1.22, t1), (tex.zq(XF), t1), (tex.zq(XF), t0))]; cara([p for p, _ in q], [m for _, m in q], uf if t0 < .5 else us)
            cara([(1.28, -9.115, 1.22), (1.39, -9.075, 1.22), (1.39, -9.0, 1.22), (1.28, -9.0, 1.22)], [(0, 0, -1)]*4, tex.sw('rojo'))
            for a, b in (((1.12, .50), (1.30, .78)), ((1.30, .78), (1.30, 1.22))): cara([A_(*a), A_(*a)+V((0, .30, 0)), A_(*b)+V((0, .30, 0)), A_(*b)], [V((b[1]-a[1], 0, a[0]-b[0])).normalized()]*4, tex.sw('rojo'))
            # ---- techo: seccion rebajada sobre el parabrisas, que sube hasta la normal en y = YL
            zf = lambda x, z: z-.028*min(1, (1.40-x)/.06) if x > 1.25 else min(z-.028, 3.848+.022*(1-x/1.26))
            def frente(x, z): return F(x, z) if x <= XF else esquina(z, next(t for t in np.linspace(0, 1, 60) if esquina(z, t)[0].x >= x-1e-3))[0]
            def fila(i):
                out = []
                for x, z in pf:
                    b = frente(x, ZT); z1 = zf(x, z)
                    if i < 3: k = (0, .72, 1)[i]; zz = ZT+(z1-ZT)*k; g = b.y+(ZT-zz)*-.28*(1 if x < 1.3 else max(0, (W-x)/.1)); out.append(V((x, g+(0, .004, .035)[i], zz)))
                    else: k = (.5, 1, 1)[i-3]; y = (b.y+.05+YL)/2 if i == 3 else YL if i == 4 else tex.SP*(1 if M is I4 else -1); out.append(V((x, y, z1+(z-z1)*k)))
                return out
            G = [fila(i) for i in (range(6) if lv < 2 else (0, 2, 4, 5))]; n, m = len(G), len(pf); g = lambda i, j: G[max(0, min(n-1, i))][max(0, min(m-1, j))]
            def nn(i, j):
                if i == 0: return V((1, 0, 0)) if j == 0 else nf(3.3) if pf[j][0] <= XF else esquina(ZT, .5)[1]
                if j == 0: return V((1, 0, 0)) if i > 2 else V((1, -.4, .1)).normalized()
                a = g(i+1, j)-g(i-1, j) if i != n-2 else g(n-1, j)-g(n-2, j); b = g(i, j+1)-g(i, j-1); v = b.cross(a); v = v if v.z > 0 else -v
                if j == m-1: v.x = 0
                return v.normalized()
            for i in range(n-1):
                for j in range(m-1):
                    q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; ps = [G[a][b] for a, b in q]; ns = [nn(a, b) for a, b in q]; cara(ps, ns, uf if i < (2 if lv < 2 else 1) else us if j == 0 else ut)
            # ---- joroba del foco: frente a ras del morro, muere en el techo
            f0 = [(.49, 3.84), (.42, 4.085), (0, 4.105)]; a = [F(x, z, .004) for x, z in f0]; b = [V((.49, YL, 4.02)), V((.42, YL, 4.072)), V((0, YL, 4.103))]; cara([V((0, a[0].y-.49*mz(4), 3.80)), V((.49, a[0].y, 3.80)), a[0], a[1], a[2]], [nf(3.8)]*5, uf)
            cara([a[0], V((.49, YL, 3.95)), b[0], b[1], a[1]], [V((1, 0, .28)).normalized()]*5, ut); cara([a[1], b[1], b[2], a[2]], [V((.05, 0, 1)).normalized(), V((.05, 0, 1)).normalized(), V((0, 0, 1)), V((0, 0, 1))], ut)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= AYUDAS =================
def zona(P, q, out, k='techo'):
    """chapa sucia, con la textura en metros"""
    q = [V(p) for p in q]; lamina(P, q, '#uv', out, [tex.uv_zona(k, p.y, abs(p.x)) for p in q])
def placa(P, c, u, v, R, t=.006, col='negro'):
    """placa con rotulo: centro, semiejes horizontal y vertical, y rectangulo de la textura"""
    c, u, v = V(c), V(u), V(v); n = u.cross(v).normalized(); q = [c-u-v, c+u-v, c+u+v, c-u+v]; P.loft([[p-n*.004 for p in q], [p+n*t for p in q]], col); lamina(P, [p+n*(t+.0008) for p in q], '#uv', n, UVR(R))
def letras(P, t, alto, an, mapa, o0, o1, col, b='Sans-Bold'):
    """letras de chapa: contorno de la tipografia, con canto. mapa(x, z, o) las coloca; x centrada, z desde la base"""
    k = 200/alto; f = ImageFont.truetype(f'/usr/share/fonts/truetype/liberation/Liberation{b}.ttf', 276); w = int(f.getlength(t))+10; im = Image.new('L', (w, 480), 0); ImageDraw.Draw(im).text((4, 340), t, font=f, fill=255, anchor='ls')
    cs, h = cv2.findContours(np.asarray(im), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); g = lambda c: [((p[0][0]-w/2)/k*an, (340-p[0][1])/k) for p in cv2.approxPolyDP(c, 1.5, True)]
    for i, c in enumerate(cs):
        if h[0][i][3] >= 0: continue
        L = [g(c)]; j = h[0][i][2]
        while j >= 0: L.append(g(cs[j])); j = h[0][j][0]
        L = [q for q in L if len(q) > 2]; pts = [p for q in L for p in q]; n = len(pts); vs = [V(mapa(*p, o0)) for p in pts]+[V(mapa(*p, o1)) for p in pts]; fs = [tuple(i+n for i in t_) for t_ in tessellate_polygon([[V((*p, 0)) for p in q] for q in L])]+[tuple(t_) for t_ in tessellate_polygon([[V((*p, 0)) for p in q] for q in L])]; a = 0
        for q in L: fs += [(a+i, a+(i+1) % len(q), a+(i+1) % len(q)+n, a+i+n) for i in range(len(q))]; a += len(q)
        P.add(vs, fs, col)

# ================= CABINA Y TESTERO =================
def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); bv = lambda q: q if d1 else 0; FN = V((0, -1, 0))
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); FS = lambda x, z, o=0.: F(s*x, z, o); X = (s, 0, 0)
        # ---- parabrisas con junta de goma, y limpiaparabrisas colgado de su cajita
        marco(P, H['par'], FS, -.006, .020, -.05, .008, 'goma'); lamina(G, [FS(a, b, -.018) for a, b in H['par']], '$cristal', FN)
        if d2:
            a = FS(.79, 3.735, .012); P.box(a+V((-.055, -.02, -.030)), a+V((.055, .05, .028)), 'oscuro', bv(.010)); P.cyl(a+V((0, -.01, 0)), a+V((0, -.045, 0)), .016, 8, 'negro'); b = FS(.60 if s < 0 else .73, 3.30, .038)
            for k in (-.012, .012): P.tube([a+V((k, -.035, 0)), b+V((k, 0, 0))], .006, 5, 'negro')
            P.tube([b+V((-s*.05, .010, .17)), b+V((s*.05, .012, -.17))], .009, 5, 'goma'); P.box(b-V((.02, .008, .02)), b+V((.02, .012, .02)), 'negro', 0)
        # ---- piloto rojo en la esquina de abajo de cada luna
        if d2: q = FS(1.352, 2.955); P.lathe(q+V((0, .02, 0)), (s*.35, -1, 0), [(.024, 0), (.024, .045), (.016, .056), (0, .058)], 9, 'optroja')
        # ---- ventanilla de marco claro, con su cristal fijo delantero, vierteaguas y retrovisor
        marco(P, H['cab'], S, -.012, .032, -.05, .012, 'alu'); lamina(G, [S(a, b, -.02) for a, b in H['cab']], '$cristal', X); marco(P, H['pta'], S, -.008, .018, -.05, .008, 'goma'); lamina(G, [S(a, b, -.02) for a, b in H['pta']], '$cristal', X)
        if d2:
            P.box(S(-8.790, 2.85, -.035), S(-8.752, 3.585, .004), 'alu', 0); P.tube([S(y, z, .013) for y, z in ((-8.90, 3.640), (-8.86, 3.678), (-7.40, 3.678), (-7.345, 3.640))], .011, 5, 'verde')
            P.tube([S(-8.93, 3.19, 0), S(-8.955, 3.19, .10), S(-8.93, 3.17, .17), S(-8.90, 3.06, .19)], .009, 5, 'negro'); P.tube([S(-8.96, 2.80, 0), S(-8.96, 2.79, .10), S(-8.90, 2.84, .19)], .009, 5, 'negro'); c = S(-8.90, 2.95, .19); P.loft([[c+V((s*a*k, y_, b*k)) for a, b in roundpoly([(-.075, -.14), (.075, -.14), (.075, .14), (-.075, .14)], .05, 3 if d1 else 1)] for y_, k in ((-.035, .75), (-.02, 1), (.016, 1))], 'negro')
            P.box(S(-8.80, 3.335, .0), S(-8.66, 3.352, .03), 'alu', 0)
        # ---- numero iluminado del costado
        q = roundpoly([(-8.955, 1.385), (-8.50, 1.385), (-8.50, 1.575), (-8.955, 1.575)], .055 if d2 else 0, (4, 2, 1)[lv]); P.box(S(-9.005, 1.345, -.004), S(-8.45, 1.615, .006), 'verde', bv(.003)); marco(P, q, S, -.004, .014, .004, .016, 'negro') if d2 else None
        a, b = zip(*q); lamina(P, [S(y, z, .008) for y, z in q], '#uv', X, [tex.uv_rect(tex.LUZ, (y+8.955)/.455 if s > 0 else (-8.50-y)/.455, (z-1.385)/.19) for y, z in q])
        if d1: [P.bolt(S(y, z, .006), X, .007, 'acero') for y in (-8.985, -8.7275, -8.47) for z in (1.362, 1.598)]
        # ---- faros: carcasa cilindrica verde que sale recta del morro, aro claro y optica
        x, z = 1.04, 2.278; y = -yf(x, z); o = V((s*x, y, z)); k = 28
        P.lathe(o, FN, [(.128, -.06), (.124, .075), (.116, .095)] if d1 else [(.128, -.06), (.118, .095)], k, 'verde', False); P.lathe(o, FN, [(.112, .070), (.112, .118), (.104, .128), (.084, .128), (.078, .112)] if d2 else [(.12, .09), (.10, .128), (.078, .112)], k, 'cromo', False); P.lathe(o, FN, [(.081, .110), (.055, .124), (0, .132)], 28, '$faro')
        # ---- 1920 y sus letras de chapa
        if d1: letras(P, '1920', .200, .72, lambda a, b, o_: F(s*1.035+a, 1.888+b, o_), -.002, .013, 'blanco')
        # ---- topes: plato rectangular con chaflan en la esquina de abajo y afuera
        x = .985*s; zt = 1.03; P.cyl((x, -9.12, zt), (x, -9.42, zt), .118, 18, 'negro', bev=bv(.01)); P.cyl((x, -9.40, zt), (x, -9.72, zt), .090, 16, 'acero')
        if d2: P.box((x-.17, -9.20, zt-.165), (x+.17, -9.10, zt+.165), 'negro', bv(.010)); d1 and P.lathe((x, -9.36, zt), FN, [(.118, 0), (.134, .006), (.134, .050), (.118, .056)], 18, 'negro', False); d1 and [P.bolt((x+a*.135, -9.20, zt+b*.13), FN, .018, 'acero') for a in (1, -1) for b in (1, -1)]
        q = roundpoly([(s*a, b) for a, b in ((.755, .862), (1.255, .862), (1.410, 1.005), (1.410, 1.190), (.755, 1.190))][::s], .032 if d2 else 0, (4, 2, 1)[lv]); P.loft([[V((x+(a-x)*k, y_, zt+(b-zt)*k)) for a, b in q] for y_, k in ((-9.705, 1.), (-9.752, 1.), (-9.764, .97), (-9.7745, .55), (-9.775, .0))], 'plato'); d2 and P.lathe((x, -9.7735, zt), FN, [(.11, 0), (0, .0011)], 14, 'grasa')
        # ---- portafaroles, asideros de la traviesa y placas
        x = s*1.0; y = -(YA-MA)
        if d2:
            P.prism([(y+.01, 1.33), (y-.065, 1.33), (y-.065, 1.39), (y+.01, 1.56)], 'x', x-.012, x+.012, 'rojo'); P.box((x-.085, y-.075, 1.345), (x-.05, y+.01, 1.43), 'rojo', bv(.004)); P.box((x+.05, y-.075, 1.345), (x+.085, y+.01, 1.43), 'rojo', bv(.004)); P.box((x-.085, y-.080, 1.335), (x+.085, y-.055, 1.365), 'rojo', bv(.004))
            y = -(YA-MA*.41); P.box((s*.32, y-.022, 1.215), (s*.50, y+.01, 1.245), 'acero', bv(.004))
        # ---- tres mangas de freno a cada lado
            for i, x_ in enumerate((.41, .50, .59)):
                x_ *= s; y = -(YA-MA*abs(x_)); P.cyl((x_, y+.02, 1.135), (x_, y-.06, 1.135), .032, 9, 'hierro'); P.tube([(x_, y-.05, 1.135), (x_, y-.11, 1.10), (x_+s*.01, y-.14, .85), (x_+s*(.05-.02*i), y-.13, .55), (x_+s*(.02-.05*i), y-.09, .40), (x_-s*.05*i, y-.03, .47)], .021, 8, ('goma', 'goma', 'negro')[i], bend=.08, seg=3 if d1 else 1); d1 and P.box((x_-.03, y-.095, 1.09), (x_+.03, y-.045, 1.12), 'hierro', .004)
        if d1: [P.bolt((s*a, -(YA-MA*a), b), FN, .011, 'acero') for a, b in ((1.24, .82), (1.24, 1.17), (.70, .82), (.70, 1.17))]
        # ---- puerta de la cabina: manilla, los dos pasamanos largos y el estribo de caja
        if d1: P.box(S(-7.95, 2.60, .004), S(-7.93, 2.68, .03), 'cromo', .003); P.box(S(-7.95, 2.60, .03), S(-7.82, 2.622, .042), 'cromo', .004)
        for y in (-8.075, -7.425): pasamanos(P, s, y, 1.24, 3.555)
        estribo(P, s, -7.75)
        # ---- alas de chapa a los lados del foco
        for z, a, b, h in ((4.052, .150, .400, .013), (4.012, .146, .345, .012), (3.972, .162, .290, .011)): P.loft([[FS(a, z-h, o_), FS(b, z+.012-h*.4, o_), FS(b-.014, z+.012+h*.8, o_), FS(a, z+h, o_)] for o_ in (0, .022)], 'blanco')
        if d2: P.loft([[FS(.146, 4.060, o_), FS(.120, 3.935, o_), FS(.143, 3.928, o_), FS(.172, 4.060, o_)] for o_ in (0, .024)], 'blanco')
    # ---- tejadillo del foco: carcasa y optica
    c = V((0, -y0(3.99), 3.99)); k = 30; P.lathe(c, FN, [(.138, -.05), (.138, .075), (.128, .095)], k, 'oscuro', False); P.lathe(c, FN, [(.126, .060), (.128, .110), (.118, .122), (.106, .118), (.102, .090)] if d2 else [(.138, .06), (.12, .122), (.10, .10)], k, 'cromo', False); P.lathe(c, FN, [(.105, .088), (.065, .108), (0, .118)], 30, '$faro')
    if d1: P.lathe(c, FN, [(.103, .105), (.099, .110), (.094, .106)], 22, 'cromo', False); P.box((-.018, c.y-.11, 3.835), (.018, c.y-.02, 3.865), 'acero', .003); P.cyl((0, c.y-.05, 4.125), (0, c.y-.05, 4.155), .012, 6, 'acero')
    # ---- piloto rojo del centro, RENFE en chapa y su liston
    if d2:
        P.box(F(-.098, 2.905)+V((0, -.016, 0)), F(.098, 2.965)+V((0, .03, 0)), 'oscuro', bv(.012)); P.box((-.030, -y0(2.93)-.052, 2.900), (.030, -y0(2.93)+.02, 2.968), 'optroja', bv(.006)); P.loft([[F(x, z, o) for x, o in ((-.14, -.004), (-.14, .018), (0, .030), (.14, .018), (.14, -.004), (0, -.004))] for z in (1.770, 1.790)], 'negro')
    if d1: letras(P, 'RENFE', .155, .70, lambda a, b, o_: F(a, 1.800+b, o_), -.002, .013, 'blanco')
    # ---- tapa redonda del faldon, traviesa, gancho y husillo
    if d2: x = -.71; P.cyl((x, -(YA-MA*.71)+.01, 1.415), (x, -(YA-MA*.71)-.065, 1.415), .072, 14, 'rojo', bev=bv(.01))
    y = -YA; P.box((-.22, y-.03, .93), (.22, y+.08, 1.10), 'negro', bv(.02)); P.box((-.032, y-.16, .955), (.032, y, 1.065), 'hierro', bv(.010)); P.tube([(0, y-.14, 1.03), (0, y-.27, 1.075), (0, y-.35, 1.03), (0, y-.35, .95), (0, y-.27, .925)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, y-.20, .72), (x+.012, y-.11, 1.03), 'acero', bv(.006))
        P.cyl((-.10, y-.16, .73), (.10, y-.16, .73), .024, 8, 'hierro'); P.cyl((0, y-.16, .82), (0, y-.16, .44), .020, 8, 'hierro'); P.cyl((-.10, y-.16, .58), (.10, y-.16, .58), .02, 8, 'hierro'); P.tube([(-.065, y-.16, .53), (-.07, y-.16, .37), (0, y-.16, .32), (.07, y-.16, .37), (.065, y-.16, .53)], .02, 7, 'acero', bend=.05, seg=3)
        h = [(-.245, y+.02, 1.0), (-.245, y-.07, .99), (-.275, y-.13, .82), (-.31, y-.12, .58), (-.29, y-.06, .42)]; P.tube(h, .031, 10, 'manga', bend=.08, seg=4)          # manguera clara de calefaccion
        for i in range(12) if d1 else (): t = 1+(i+.5)/12*2; j = int(t); a = V(h[j]).lerp(V(h[j+1]), t-j); e = (V(h[j+1])-V(h[j])).normalized(); P.lathe(a-e*.005, e, [(.030, 0), (.0355, .006), (.030, .012)], 10, 'manga', False)
        P.cyl((-.20, y+.02, .74), (-.20, y-.06, .74), .05, 12, 'hierro', bev=bv(.008))
    # ---- quitapiedras en V, con franjas
    q = [(-1.04, -9.10, .53), (0, -9.31, .53), (1.04, -9.10, .53)]; r = [(-1.02, -9.16, .155), (0, -9.42, .155), (1.02, -9.16, .155)]
    for i in (0, 1): lamina(P, [r[i], r[i+1], q[i+1], q[i]], '#uv', (0, -1, 0), [tex.uv_rect(tex.QUI, a, b) for a, b in ((i/2, 0), ((i+1)/2, 0), ((i+1)/2, 1), (i/2, 1))]); lamina(P, [V(p)+V((0, .012, 0)) for p in (r[i], r[i+1], q[i+1], q[i])], 'negro', (0, 1, 0))
    if d2: P.tube([V(p)+V((0, -.004, 0)) for p in q], .010, 5, 'negro'); [P.viga((s*.80, -9.16, .40), (s*.80, -8.80, .62), .06, .012, (0, 0, 1), 'negro', 0) for s in (1, -1)]
    # ---- bocinas en el techo, a la derecha de la marcha
    for x, r, l in ((-.70, .085, .30), (-.90, .055, .22)) if d2 else ():
        z = 4.02+(.127 if x > -.8 else .09); y = -7.95; P.lathe((x, y, z), FN, [(.030, -.06), (.030, 0), (.018, .012), (.022, l*.5), (.042, l*.78), (r, l), (r-.008, l), (.02, l*.6)] if d1 else [(.03, -.06), (.02, .01), (.03, l*.6), (r, l), (.02, l*.7)], 14, 'negro'); P.cyl((x, y-.03, z-.20), (x, y-.03, z), .016, 6, 'negro')
    # ---- fondo oscuro e interior de cabina
    P.box((-1.24, -9.0, .55), (1.24, -8.93, 1.214), 'negro', 0)
    if d2:
        for s in (1, -1):
            for ext, hue, mp, out in (([(-8.90, 1.80), (-7.35, 1.80), (-7.35, 3.70), (-8.84, 3.70)], [H['cab'], H['pta']], lambda y, z: V((s*(W-.05), y, z)), (-s, 0, 0)), ([(0, 2.55), (1.32, 2.55), (1.32, 3.70), (0, 3.70)], [H['par']], lambda x, z: F(s*x, z, -.05), (0, 1, 0))):
                L = [ext]+hue; pts = [p for q in L for p in q]; [lamina(P, [mp(*pts[i]) for i in t], 'interior', out) for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in L])]
        P.box((-1.30, -9.02, 1.80), (1.30, -8.62, 2.62), 'mesa', bv(.03)); P.box((.25, -8.98, 2.62), (1.20, -8.80, 2.86), 'mesa', bv(.02)); lamina(P, [(x, -8.798, z) for x, z in ((1.18, 2.625), (.27, 2.625), (.27, 2.855), (1.18, 2.855))], '#uv', (0, 1, 0), UVR(tex.PAN))
        for x in (.68, -.68): P.box((x-.20, -8.12, 2.28), (x+.20, -7.74, 2.36), 'asiento', .03); P.box((x-.19, -7.78, 2.36), (x+.19, -7.71, 2.80), 'asiento', .025); P.cyl((x, -7.92, 1.80), (x, -7.92, 2.28), .04, 8, 'negro')
    lamina(P, [(-1.35, -9.0, 1.81), (1.35, -9.0, 1.81), (1.35, -7.30, 1.81), (-1.35, -7.30, 1.81)], 'mesa', (0, 0, 1)); lamina(P, [(-1.36, -7.35, 1.80), (1.36, -7.35, 1.80), (1.36, -7.35, 3.74), (.6, -7.35, 3.98), (-.6, -7.35, 3.98), (-1.36, -7.35, 3.74)], 'interior', (0, -1, 0))
def pasamanos(P, s, y, z0, z1):
    """tubo largo separado de la chapa, con las puntas vueltas"""
    f = lambda z, o: (s*(W+o), y, z); d1 = P.lv == 0; P.tube([f(z0, .0), f(z0, .055), f(z1, .055), f(z1, .0)] if P.lv < 2 else [f(z0, .05), f(z1, .05)], .0145, (8, 6, 5)[P.lv], 'negro', bend=.035 if d1 else 0, seg=3)
    if P.lv < 2: [P.box((s*(W-.004), y-.022, z-.022), (s*(W+.010), y+.022, z+.022), 'negro', .004 if d1 else 0) for z in (z0, z1)]
def estribo(P, s, y):
    """estribo de caja bajo cada puerta: hueco en el faldon y peldaño saliente"""
    f = lambda a, b, o: (s*(W+o), y+a, b); lamina(P, [f(-.24, 1.245, .003), f(.24, 1.245, .003), f(.24, 1.70, .003), f(-.24, 1.70, .003)], 'hueco', (s, 0, 0))
    q = [(W-.01, 1.68), (W+.055, 1.68), (W+.135, 1.60), (W+.135, 1.47), (W-.01, 1.44)]; P.prism([(s*a, b) for a, b in q], 'y', y-.17, y+.17, 'hollin' if P.lv else 'negro', .008 if P.lv == 0 else 0); P.lv < 2 and P.box(f(-.20, 1.250, .0), f(.20, 1.272, .075), 'hierro', .004 if P.lv == 0 else 0)

# ================= COSTADOS, TECHO Y BAJOS =================
zt = lambda x: float(np.interp(abs(x), [p[0] for p in PERF[::-1]], [p[1] for p in PERF[::-1]]))
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; H = huecos(lv); cu = lambda *q: [(0, 0, 1)]
    for s in (1, -1):
        X = (s, 0, 0); S = lambda y, z, o=0.: V((s*(W+o), y, z))
        for y in tex.OJOS[s]:                                   # ojos de buey con junta de goma
            q = [(y+a, z) for a, z in H['ojo']]; marco(P, q, S, -.006, .026, -.045, .010, 'goma') if d2 else None; lamina(G, [S(a, b, -.020 if d2 else .006) for a, b in q], '$cristal', X); lamina(P, [S(y+a, tex.ZO+b, -.13) for a, b in ((-.36, -.36), (.36, -.36), (.36, .36), (-.36, .36))], 'hueco', X)
        # ---- nervios embutidos entre las dos franjas
        for zc, h in tex.RENV if d2 else ():
            for a, b in tex.NERV[s]: P.loft([[S(a+k*.03, zc-h/2+k*.012, o), S(b-k*.03, zc-h/2+k*.012, o), S(b-k*.03, zc+h/2-k*.012, o), S(a+k*.03, zc+h/2-k*.012, o)] for k, o in ((0, -.002), (1, .014))], 'verde')
        # ---- lumbreras: lamas inclinadas en dos filas
        z0, z1 = tex.LZ
        for a, b, n in tex.LUM[s]:
            w = (b-a-.05*(n-1))/n
            for i in range(n):
                for j in (0, 1):
                    y0_ = a+i*(w+.05); za = z0+j*(z1-z0+.045)/2; h = (z1-z0-.045)/2
                    if d1: lamina(P, [S(y0_, za, .002), S(y0_+w, za, .002), S(y0_+w, za+h, .002), S(y0_, za+h, .002)], 'hueco', X); [P.prism([(s*(W+.001), q+.004), (s*(W+.022), q), (s*(W+.022), q+.005), (s*(W+.001), q+.031)], 'y', y0_+.006, y0_+w-.006, 'verde', 0) for q in [za+k*h/9 for k in range(9)]]
                    else: lamina(P, [S(y0_, za, .004), S(y0_+w, za, .004), S(y0_+w, za+h, .004), S(y0_, za+h, .004)], '#uv', X, UVR(tex.LAM))
                    if d1: [P.box(S(y0_-.022, za-.012, 0), S(y0_, za+h+.012, .012), 'verde', 0), P.box(S(y0_+w, za-.012, 0), S(y0_+w+.022, za+h+.012, .012), 'verde', 0)]
        # ---- toma de aire en el canto del techo
        a, b, za, zb = tex.TOMA; P.box((s*1.24, a, za), (s*(W+.030), b, zb+.022), 'toma', bv(.012)); lamina(P, [S(a+.05, za+.04, .032), S(b-.05, za+.04, .032), S(b-.05, zb-.02, .032), S(a+.05, zb-.02, .032)], '#uv', X, [tex.uv_rect(tex.MAL, p, q) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))])
        if d1: [P.box(S(y-.012, za, .030), S(y+.012, zb, .040), 'toma', .002) for y in (a+.5, b-.5)]; [P.bolt(S(y, za-.018, .0), X, .007, 'acero') for y in np.linspace(a, b, 13)]
        # ---- rejilla del radiador, solo en el costado izquierdo
        if s > 0:
            a, b, za, zb = tex.REJI; lamina(P, [S(a, za, .004), S(b, za, .004), S(b, zb, .004), S(a, zb, .004)], 'hueco' if d1 else '#uv', X, None if d1 else [tex.uv_rect(tex.REJ, p, q) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]); ym, zm = (a+b)/2, (za+zb)/2
            for p, q in (((a-.03, za-.03), (b+.03, za+.015)), ((a-.03, zb-.015), (b+.03, zb+.03)), ((a-.03, za), (a+.015, zb)), ((b-.015, za), (b+.03, zb)), ((ym-.03, za), (ym+.03, zb)), ((a, zm-.02), (b, zm+.02))): P.box(S(*p, 0), S(*q, .034), 'verde' if p[1] > zb-.1 or p[1] < za else 'toma', bv(.004))
            if d1: [P.prism([(s*(W+.004), z+.006), (s*(W+.024), z), (s*(W+.024), z+.004), (s*(W+.004), z+.040)], 'y', y0_, y1_, 'toma', 0) for y0_, y1_ in ((a+.015, ym-.03), (ym+.03, b-.015)) for z in np.arange(za+.02, zb-.05, .048)]
            if d1: [P.bolt(S(y, zb+.05, 0), X, .007, 'acero') for y in np.linspace(a, b, 19)]
        # ---- puerta central con sus pasamanos y su estribo
        for y in (1.995, 2.665): pasamanos(P, s, y, 1.24, 3.60)
        estribo(P, s, 2.33); d1 and P.box(S(2.10, 2.50, .004), S(2.12, 2.62, .035), 'cromo', .003); d1 and P.box(S(2.10, 2.50, .03), S(2.22, 2.522, .042), 'cromo', .004)
        # ---- orejas de izado bajo la caja, sobre cada bogie
        for y in (-6.42, 6.42): P.box((s*1.30, y-.07, 1.13), (s*1.415, y+.07, 1.27), 'verde', bv(.012)); d2 and P.cyl((s*1.30, y, 1.12), (s*1.43, y, 1.12), .055, 10, 'verde')
        if d1: placa(P, S(-6.55, 1.95, .001), (0, s*.10, 0), (0, 0, .058), tex.ESC, .004, 'acero')
        # ---- depositos y cofres entre bogies
        L = ((-1.84, .87, .36, 'bastidor'), (1.10, 2.62, .33, 'cofre'), (2.70, 3.42, .42, 'bastidor')) if s > 0 else ((-1.63, .78, .36, 'bastidor'), (1.11, 2.15, .40, 'cofre'), (2.54, 3.41, .40, 'cofre'))
        for a, b, z, c in L:
            q = [(s*.10, z), (s*1.20, z), (s*1.31, z+.09), (s*1.31, 1.10), (s*.10, 1.10)]; P.prism(q, 'y', a, b, c, bv(.014))
            if d2: [P.box((s*1.30, y-.022, z+.09), (s*1.325, y+.022, 1.09), c, bv(.004)) for y in (np.linspace(a+.03, b-.03, 4) if b-a > 2 else (a+.03, b-.03))]
            if d1 and b-a < 2: P.box((s*1.305, a+.10, z+.14), (s*1.322, b-.10, 1.02), c, .006); P.cyl((s*1.32, b-.18, .72), (s*1.345, b-.18, .72), .028, 8, 'acero'); [P.box((s*1.305, a+.10+k*.9*(b-a-.2)-.0, z_-.04), (s*1.33, a+.16+k*.9*(b-a-.2), z_+.04), 'hierro', .003) for k in (0, 1) for z_ in (z+.24, .92)]
        if d2: y = -.40; P.cyl((s*1.30, y, .88), (s*1.375, y, .88), .055, 12, 'rojo' if s > 0 else 'hierro', bev=bv(.006)); P.cyl((s*1.30, y+.5, .80), (s*1.34, y+.5, .80), .035, 10, 'acero')
        P.cyl((s*.55, -2.62, .80), (s*1.28, -2.62, .80), .185, 18, 'bastidor', bev=bv(.03)) if d2 else P.box((s*.5, -2.80, .62), (s*1.28, -2.44, .98), 'bastidor', 0)
        if d2:
            for e in (1, -1): P.tube([(s*1.18, e*3.52, 1.0), (s*1.18, e*3.2, 1.12), (s*1.12, e*2.95, 1.15)], .024, 6, 'hierro', bend=.05); P.box((s*1.02, e*9.0-.0 if e < 0 else 8.62, .98), (s*1.10, -8.62 if e < 0 else 9.0, 1.21), 'bastidor', 0)
            P.tube([(s*1.24, -8.4, 1.165), (s*1.24, 8.4, 1.165)], .020, 6, 'hierro')
    # ---- techo: juntas entre tramos, con sus argollas
    for y in tex.JUNTAS:
        q = [p for p in PERF[1:]]; P.loft([[V((s*x, y+a, z+b)) for s, L in ((1, q), (-1, q[-2::-1])) for x, z in L]+[V((s*x, y+a, z-.03)) for s, L in ((-1, q), (1, q[-2::-1])) for x, z in L] for a, b in ((-.018, .006), (.018, .006))], 'hollin') if d2 else None
        if d1: [P.tube([(s*1.02+dx*k, y+.12, zt(1.02)+h) for k, h in ((-1, -.01), (-1, .05), (0, .075), (1, .05), (1, -.01))], .009, 6, 'verde', bend=.02) for s in (1, -1) for dx in (.035,)]
    if d1: [P.tube([(s*1.02, y+.035*k, zt(1.02)+h) for k, h in ((-1, -.01), (-1, .05), (0, .075), (1, .05), (1, -.01))], .009, 6, 'verde', bend=.02) for s in (1, -1) for y in (.45, 3.2, -4.62, -2.80)]
    # ---- ventilador del generador, bajo una tapa bombeada, y salida del freno dinamico
    def disco(x, y, z, pf, n, c): P.lathe((x, y, z), (0, 0, 1), pf, n, c)
    disco(0, -3.715, 4.02, [(.76, 0), (.76, .100), (.72, .118), (.50, .165), (.22, .198), (0, .211)] if d2 else [(.76, 0), (.76, .10), (.40, .18), (0, .211)], 32, 'toma')
    if d1: [P.tube([(r*cos(a), -3.715+r*sin(a), 4.02+h) for r, h in ((.755, .106), (.50, .170), (.22, .203))], .008, 5, 'hollin') for a in [k*pi/8 for k in range(16)]]; [P.lathe((0, -3.715, 4.02), (0, 0, 1), [(r-.007, h-.004), (r, h+.005), (r+.007, h-.004)], 32, 'hollin', False) for r, h in ((.62, .142), (.36, .188))]
    disco(0, -5.03, 4.05, [(.42, 0), (.42, .065), (.38, .085), (0, .095)], 24, 'oscuro'); disco(.35, -5.86, 4.02, [(.09, 0), (.09, .07), (.145, .075), (.145, .105), (0, .125)], 16, 'negro')
    P.box((-.42, -5.72, 4.02), (-.05, -5.45, 4.19), 'negro', bv(.03))
    # ---- escapes del motor y respiradero
    for y, r in ((-.78, .16), (1.62, .175)): P.box((-.30, y-r-.07, 4.03), (.30, y+r+.07, 4.112), 'hollin', bv(.010)); P.loft([[V((a, b, z)) for a, b in roundpoly([(-.22*k, y-r*k), (.22*k, y-r*k), (.22*k, y+r*k), (-.22*k, y+r*k)], .05 if d2 else 0, 3)] for z, k in ((4.09, 1), (4.185, 1), (4.185, .86), (4.10, .86))], 'hollin')
    # ---- trampillas del motor
    for y0_, y1_ in ((-1.30, -1.08), (-.45, .45), (.55, 1.30), (2.0, 3.0), (3.1, 4.25)):
        for s in (1, -1) if y1_-y0_ > .5 else (): zona(P, [(s*.10, y0_, zt(.10)+.012), (s*.68, y0_, zt(.68)+.012), (s*.68, y1_, zt(.68)+.012), (s*.10, y1_, zt(.10)+.012)], (0, 0, 1)); [P.viga((s*.10, y, zt(.10)+.006), (s*.68, y, zt(.68)+.006), .018, .014, (0, 0, 1), 'oscuro', 0) for y in (y0_, y1_)] if d2 else None; [P.viga((s*x, y0_, zt(x)+.006), (s*x, y1_, zt(x)+.006), .018, .014, (0, 0, 1), 'oscuro', 0) for x in (.10, .68)] if d2 else None
    # ---- radiador: malla que sigue el techo, su marco y los dos ventiladores con sus aros
    a, b, w = 4.62, 7.30, .92; xs = (0, .45, .70, w) if d2 else (0, .45, w); f = lambda x, o: zt(x)+o; mm = [(s*x, f(x, 0)) for s, L in ((-1, xs[::-1]), (1, xs[1:])) for x in L]
    for (x0, z0), (x1, z1) in zip(mm, mm[1:]): lamina(P, [(x0, a, z0+.012), (x1, a, z1+.012), (x1, b, z1+.012), (x0, b, z0+.012)], '#uv', (0, 0, 1), [tex.uv_rect(tex.MAL, (x+w)/2/w, v) for x, v in ((x0, 0), (x1, 0), (x1, 1), (x0, 1))])
    for y, h in ((a, .022), ((a+b)/2, .022), (b, .022)): P.loft([[V((x, y+e, z-.03)) for x, z in mm]+[V((x, y+e, z+.034)) for x, z in mm[::-1]] for e in (-h, h)], 'verde')
    for s in (1, -1): P.viga((s*w, a-.022, f(w, .010)), (s*w, b+.022, f(w, .010)), .05, .05, (0, 0, 1), 'verde', bv(.005))
    for y in ((3*a+b)/4, (a+3*b)/4) if d2 else (): P.lathe((0, y, 4.0), (0, 0, 1), [(.56, 0), (.56, .140), (.53, .143), (.53, .118)], 30, 'toma', False); lamina(P, [(.54*cos(2*pi*k/P.sg(30)), y+.54*sin(2*pi*k/P.sg(30)), 4.120) for k in range(P.sg(30))], 'hueco', (0, 0, 1)); disco(0, y, 4.10, [(.13, 0), (.13, .037), (0, .043)], 16, 'toma'); [P.viga((.12*cos(q), y+.12*sin(q), 4.133), (.54*cos(q), y+.54*sin(q), 4.133), .020, .010, (0, 0, 1), 'toma', 0) for q in [k*pi/(4 if d1 else 2)+.3 for k in range(8 if d1 else 4)]]; d1 and [P.lathe((0, y, 4.0), (0, 0, 1), [(q-.006, .133), (q, .140), (q+.006, .133)], 30, 'toma', False) for q in (.25, .39)]
    # ---- bastidor y tabique central, para que no se vea el cielo sobre los bogies
    P.box((-1.15, -8.95, 1.12), (1.15, 8.95, 1.216), 'negro', 0); P.box((-.02, -8.95, .72), (.02, 8.95, 1.13), 'negro', 0); P.box((-.70, -3.0, .55), (.70, 3.3, 1.13), 'negro', 0)

# ================= BOGIE DE TRES EJES (origen en el pivote; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bastidor'; bv = lambda q: q if d1 else 0; y1, y2, y3 = EJES
    for s in (1, -1):
        X = (s, 0, 0); xa, xb = s*1.00, s*1.115
        # ---- larguero de acero moldeado: baja entre los ejes y hace arco sobre cada caja
        q = [(-2.98, .735), (-2.90, .705), (-2.16, .705), (-2.05, .60), (-1.90, .565), (-1.26, .565), (-1.10, .620), (-1.00, .690), (-.46, .690), (-.34, .610), (-.18, .515), (.82, .510), (.98, .550), (1.13, .690), (1.74, .690), (1.90, .735), (1.90, .800), (-.18, .795), (-.36, .880), (-.52, .985), (-.94, .985), (-1.14, .845), (-1.40, .805), (-2.98, .815)]
        q = q if d2 else [q[i] for i in (0, 2, 4, 5, 7, 8, 10, 11, 13, 15, 16, 23)]; P.prism(q, 'x', *sorted((xa, xb)), B, bv(.012))
        if d2:
            for a, b in ((-2.96, 1.88),): P.box((s*1.0, a, .780), (s*1.150, b, .806), B, bv(.006))                       # pestaña de arriba
            for y, r in ((-1.80, .062), (-1.50, .062), (-.10, .035), (.21, .060), (.47, .060), (.785, .032), (-.83, .040), (-.62, .040)): z = .668 if y > -.5 or y < -1 else .905; P.loft([[V((s*o, y+r*1.18*cos(t)*k, z+r*sin(t)*k)) for t in [2*pi*i/P.sg(16) for i in range(P.sg(16))]] for o, k in ((1.113, 1.12), (1.121, 1.10), (1.1215, .94))], B); lamina(P, [(s*1.1222, y+r*1.18*cos(t)*.94, z+r*sin(t)*.94) for t in [2*pi*i/P.sg(16) for i in range(P.sg(16))]], 'hueco', X)
        # ---- guias, caja de grasa y bulon de cada eje
        for y in (y1, y2, y3):
            for k in (1, -1): P.prism([(y+k*.215, .72), (y+k*.345, .72), (y+k*.300, .175), (y+k*.205, .175)], 'x', s*1.0, s*1.135, B, bv(.010))
            P.box((s*1.01, y-.31, .150), (s*1.125, y+.31, .195), B, bv(.006))
            P.box((s*.96, y-.195, RR-.17), (s*1.150, y+.195, RR+.165), 'cofre', bv(.020)); P.lathe((s*1.150, y, RR), X, [(.165, 0), (.165, .030), (.145, .055), (.095, .062), (.088, .085), (0, .092)] if d1 else [(.165, 0), (.15, .05), (0, .09)], 22, 'cofre')
            if d1: [P.bolt((s*1.20, y+.128*cos(t), RR+.128*sin(t)), X, .018, 'acero') for t in [pi/6+k*pi/3 for k in range(6)]]; P.box((s*1.0, y-.12, .665), (s*1.12, y+.12, .700), 'muelle', .006)
        # ---- apoyo de la caja: traviesa oscilante con sus tacos de goma entre dos montantes
        a, b = -.03, .75; P.box((s*.92, a+.04, 1.035), (s*1.26, b-.04, 1.075), B, bv(.006)); P.box((s*.92, a+.04, .825), (s*1.26, b-.04, .865), B, bv(.006))
        for i in range(3 if d1 else 1): h = (1.035-.865)/(3 if d1 else 1); P.box((s*.96, a+.10, .865+i*h+.008), (s*1.235, b-.10, .865+(i+1)*h-.008), 'muelle', bv(.008))
        for y in (a, b): P.box((s*1.0, y-.03, .79), (s*1.20, y+.03, 1.09), B, bv(.006))
        # ---- cilindros de freno, tumbados, con la palanca y sus tirantes
        for y0_, k in ((-2.30, -1), (1.36, -1)):
            P.lathe((s*1.16, y0_, .965), (0, k, 0), [(.150, 0), (.158, .010), (.158, .045), (.146, .055), (.146, .30), (.120, .38), (.060, .42), (0, .425)] if d1 else [(.155, 0), (.148, .30), (.06, .42), (0, .425)], 20, 'cofre'); d1 and P.lathe((s*1.16, y0_, .965), (0, 1, 0), [(.06, 0), (.045, .05), (.02, .055), (.02, .20), (0, .20)], 10, 'acero')
            if d2: P.viga((s*1.16, y0_+.19, 1.03), (s*1.16, y0_+.23, .52), .055, .022, X, B, bv(.003)); P.box((s*1.04, y0_-.16, .79), (s*1.18, y0_-.02, .84), B, 0)
        if d2:
            P.cyl((s*1.18, -2.10, 1.045), (s*1.18, -1.78, 1.045), .016, 7, 'acero'); P.tube([(s*1.17, -2.10, .52), (s*1.17, -1.80, .50), (s*1.15, -1.30, .34)], .016, 7, 'acero', bend=0)
            for y in (y1, y2, y3):                              # zapatas y sus colgantes
                for k in (1, -1): y_ = y+k*(RR+.03); P.box((s*.79, min(y_, y_+k*.055), RR-.17), (s*.89, max(y_, y_+k*.055), RR+.15), 'hierro', bv(.008)); P.viga((s*.92, y_+k*.05, RR-.14), (s*.92, y_+k*.05, .92), .045, .03, X, B, 0); P.cyl((s*.86, y_+k*.06, RR-.14), (s*1.02, y_+k*.06, RR-.14), .018, 6, 'acero')
            P.tube([(s*1.06, y1+.42, .245), (s*1.06, y2-.42, .245)], .017, 6, 'hierro'); P.tube([(s*1.06, y2+.42, .245), (s*1.06, y3-.42, .245)], .017, 6, 'hierro')
        # ---- areneros en las dos puntas, claros, con su tubo hasta la rueda
        for a, b, k in ((-3.35, -2.905, 1), (1.79, 2.235, -1)):
            P.box((s*1.08, a, .415), (s*1.425, b, .815), 'cofre', bv(.016)); d2 and P.box((s*1.07, a-.012, .800), (s*1.437, b+.012, .838), 'cofre', bv(.008)); P.box((s*.98, a+.08, .70), (s*1.10, b-.08, .80), B, 0)
            if d1: P.box((s*1.17, a+.10, .835), (s*1.35, b-.10, .860), 'hierro', .006); [P.bolt((s*1.425, y, z), X, .012, 'acero') for y in (a+.05, b-.05) for z in (.46, .76)]
            if d2: c = (a+b)/2; P.tube([(s*1.20, c, .42), (s*1.20, c, .32), (s*1.02, c+k*.18, .20), (s*.84, c+k*.30, .075)], .020, 6, 'hierro', bend=.06)
        if d1: P.tube([(s*1.13, -2.85, .845), (s*1.13, -1.20, .86), (s*1.13, -.95, 1.01), (s*1.13, -.50, 1.01), (s*1.13, -.10, .84), (s*1.13, 1.80, .84)], .010, 6, 'cobre', bend=.03)
    # ---- por dentro: traviesas y un motor por eje, los tres hacia el mismo lado
    for y in (-3.02, -1.62, .36, 1.98): P.box((-1.02, y-.11, .60), (1.02, y+.11, .80), B, bv(.015))
    P.cyl((0, 0, .72), (0, 0, 1.12), .30, 20, B); P.box((-.98, .10, .80), (.98, .62, .96), B, bv(.02))
    for y in (y1, y2, y3) if d2 else ():
        c = y+.46*(1 if y < 1 else -1); P.cyl((-.60, c, .56), (.52, c, .56), .34, 18, 'negro', bev=bv(.04)); P.box((-.55, min(c, y), .34), (.45, max(c, y), .74), 'negro', bv(.03)); P.cyl((.54, y, RR), (.70, y, RR), .36, 18, B, bev=bv(.02))
def eje(P):
    p = [(.077, .72), (.077, .92), (.14, .92), (.165, .885), (.34, .872), (.425, .90), (.482, .905), (.5055, .90), (.508, .834), (.5115, .80), (.521, .782), (.5365, .772), (.5365, .757), (.523, .747), (.43, .747), (.39, .765), (.18, .79), (.14, .72)]
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(38); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 38, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (.5055, .90), (.511, .80), (.5365, .757), (0, .747)], 38, 'rueda', False)
        P.cyl((s*.90, 0, 0), (s*1.02, 0, 0), .080, 12, 'acero')
    P.cyl((-.76, 0, 0), (.76, 0, 0), .088, 14, 'polvo')

# ================= MONTAJE =================
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return r9.objeto(P, n)
    root = vacio('Renfe_319', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = r9.objeto(P, 'Detalles'); cr = r9.objeto(G, 'Cristales')
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -PIV/2, RR); b2.location = (0, PIV/2, RR); b2.rotation_euler = (0, 0, pi)
    for o in (cj, det, cr, b1, b2): o.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for e, b, y in zip(ejes, (b1, b1, b1, b2, b2, b2), EJES+EJES[::-1]): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                         # chapas grandes: un solo tono, sin sombras triangulares
        if len(p.vertices) > 4 and p.area > .1:
            t = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (t, t, t, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): r9.pista(e, 'Ruedas_avance', [(t, ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col
if __name__ == '__main__': r9.generar('Renfe_319', '319', SAL+'/', montar)
