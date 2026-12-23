"""Renfe 256-101 (Stadler Euro 6000): geometria en tres niveles de detalle, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 269, para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); r269 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r269)
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, Casco, lamina, marco, objeto, oclusion, rr, roundpoly, UVR, pista = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.objeto, r269.oclusion, r269.rr, r269.roundpoly, r269.UVR, r269.pista
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix(); UP = V((0, 0, 1)); assert r269.tex is tex

# ---- medidas publicadas; el empate de 3,60 m esta rotulado en el propio bogie
TOPES, W, ALTO, EMP, RR = 23.02, 1.45, 4.23, 3.60, .55
PIV = 14.00                                                             # medida en la foto de fabrica: 13,9-14,0; es la de su pariente, la Euro 4000
# ---- medidas sacadas de esa foto, con la camara reconstruida (ver README)
YB, YT, H = PIV/2, TOPES/2, EMP/2
ZC0, ZCA, YM, YJ = 1.26, 3.31, 8.45, 9.88                               # bajo de la caja, canto del costado, arranque del modulo de cabina y junta del morro
SEC = [(1.45, 3.31), (1.435, 3.355), (1.405, 3.395)]; PT = (.985, 3.965)          # seccion transversal: redondeo del canto y borde alto del faldon del techo
ZP0, ZTE = 3.86, 3.60                                                   # borde del faldon entre cabinas y suelo del techo, hundido entre los dos faldones
xf = lambda z: PT[0]+(PT[1]-z)*(1.405-PT[0])/(PT[1]-3.395)              # el faldon es plano: x a la altura z
borde = lambda a: float(np.interp(a, [8.70, 9.25], [ZP0, PT[1]]))       # sube junto a la cabina
tz = lambda z: .062+(z-3.395)*hypot(1.405-PT[0], PT[1]-3.395)/(PT[1]-3.395)          # desarrollo desde el canto
# ---- testero de la cabina, por filas de abajo arriba: (y, z) en el eje; (x, y, z) en la arista con el morado; punto del costado donde acaba la curva
FIL = [((11.170, 1.55), (.915, 11.180, 1.55), (W, 10.80, 1.55)), ((11.170, 1.80), (.917, 11.195, 1.85), (W, 10.80, 1.85)), ((11.165, 2.02), (.918, 11.195, 2.07), (W, 10.79, 2.07)), ((11.225, 2.05), (.919, 11.200, 2.10), (W, 10.79, 2.10)),
 ((11.215, 2.33), (.927, 11.145, 2.49), (W, 10.73, 2.47)), ((11.050, 2.68), (.930, 11.045, 2.69), (W, 10.65, 2.66)), ((10.905, 2.94), (.945, 10.890, 2.95), (W, 10.50, 2.88)), ((10.762, 3.20), (.955, 10.745, 3.20), (W, 10.32, 3.06)),
 ((10.605, 3.46), (.966, 10.585, 3.46), (W, 10.10, 3.24)), ((10.440, 3.72), (.977, 10.420, 3.71), (W, YJ, ZCA)), ((10.330, 3.845), (.981, 10.320, 3.815), (1.405, YJ, 3.395)), ((10.190, 3.95), (.984, 10.180, 3.905), (1.265, YJ, 3.585)), ((YJ, 4.02), (.985, YJ, 3.965), (1.125, YJ, 3.775))]
CRE = (2, 3, 4)                                                         # filas con arista viva: la ceja sobre la rejilla y el pliegue en uve
FC = [0, .30, .62, .93, 1.]; XL = 3; L0, L1 = 5, 9                      # columnas de la chapa gris; el parabrisas va de la fila 5 a la 9 y hasta la columna 3
VEN = [(9.962, 2.642), (10.468, 2.632), (10.535, 2.735), (10.35, 3.00), (10.165, 3.175), (10.06, 3.235), (9.962, 3.240)]; VPU = (8.775, 9.165, 2.64, 3.225)          # ventanilla y luna de la puerta: |y|, z
LGA = (tex.LG0[0], tex.LG0[0]+tex.LGW), (tex.LG0[1], tex.LG0[1]+tex.LGW)          # tramo con el logotipo, segun se mira: costado +X y costado -X

def rejilla_morro(lv):
    """puntos del cuarto derecho del morro (x > 0, cabina 1): la chapa gris del testero y la capota morada que la une al costado"""
    fc = FC if lv < 2 else [0, .93, 1.]; nh = (9, 5, 3)[lv]; fil = FIL if lv < 2 else [FIL[i] for i in (0, 2, 4, 5, 9, 12)]; A, B = [], []
    for i, ((y0, z0), e, q) in enumerate(fil):
        uve = fil[i] in FIL[3:5]; E, Q = V((e[0], -e[1], e[2])), V((q[0], -q[1], q[2])); C = V((0, -y0, z0)); A.append([C.lerp(E, u if uve else u*u) if 0 < u < 1 else (E.copy() if u else C.copy()) for u in fc])
        for u, p in zip(fc, A[-1]): p.x = u*e[0]
        X = V((Q.x, E.y+.10*(E.x < Q.x), Q.z)); a, b = E.lerp(X, .60), Q.lerp(X, .62); B.append([E*(1-t)**3+a*3*t*(1-t)**2+b*3*t*t*(1-t)+Q*t**3 for t in [k/nh for k in range(nh+1)]])
    return A, B, fil
def normales(G, fuera):
    """normales suaves de una malla de puntos, con diferencias centrales"""
    n, m = len(G), len(G[0]); R = []
    for i in range(n):
        f = []
        for j in range(m):
            a = G[i][min(m-1, j+1)]-G[i][max(0, j-1)]; b = G[min(n-1, i+1)][j]-G[max(0, i-1)][j]; v = a.cross(b); f.append((-v if v.dot(fuera) < 0 else v).normalized())
        R.append(f)
    return R
def capota(u, z, o=0.):
    """punto de la capota morada: u de 0 (chapa gris) a 1 (costado), a la altura z, separado o"""
    G = capota.G; nr, nc = len(G), len(G[0])-1; c = u*nc; j = min(nc-1, int(c)); t = c-j; col = [r[j].lerp(r[j+1], t) for r in G[:9]]; i = max(k for k in range(8) if col[k].z <= z+1e-6 or k == 0); s = (z-col[i].z)/(col[i+1].z-col[i].z); p = col[i].lerp(col[i+1], s)
    N = capota.N; n = (N[i][j].lerp(N[i][j+1], t)).lerp(N[i+1][j].lerp(N[i+1][j+1], t), s).normalized(); return p+n*o, n
_, capota.G, _ = rejilla_morro(0); capota.N = normales(capota.G, V((.6, -.7, .3)))
def frente(x, k, o=0.):
    """punto de la chapa gris: x, fila (con decimales) y separacion"""
    A = frente.A; i = min(len(A)-2, int(k)); t = k-i; f = []
    for r in A[i:i+2]: j = max(0, min(len(FC)-2, sum(p.x <= abs(x)+1e-9 for p in r)-1)); f.append(r[j].lerp(r[j+1], (abs(x)-r[j].x)/(r[j+1].x-r[j].x)))
    p = f[0].lerp(f[1], t); d = f[1]-f[0]; n = V((0, -d.z, d.y)).normalized(); n = -n if n.dot(V((0, -1, .1))) < 0 else n; p.x = x; return p+n*o
frente.A = rejilla_morro(0)[0]

# ================= CAJA =================
def caja(lv):
    C = Casco(); A, B, fil = rejilla_morro(lv); FU = V((.1, -1, .3)); cre = [i for i in range(1, len(fil)) if fil[i] in [FIL[j] for j in CRE]]; bl = [0]+cre+[len(fil)-1]; nA = {}
    for a, b in zip(bl, bl[1:]):
        for i, f in enumerate(normales(A[a:b+1], FU)): nA[a, a+i] = f
    for f in nA.values(): f[0].x = 0; f[0].normalize()
    nB = normales(B, V((.6, -.7, .3))); S_ = [tex.s_de(f[0][1]) for f in fil]; i0, i1 = fil.index(FIL[L0]), fil.index(FIL[L1]); xl = (XL if lv < 2 else 1)
    for f, q in zip(nB, fil): f[-1] = V((1, 0, 0)) if q[2][0] == W else V((.805, 0, .593))
    for M in (I4, ROT):
        C.M = M
        for s in (1, -1):
            es = lambda v: V((s*v[0], v[1], v[2])); der = s < 0; am = lambda y: -y if der else y          # en la cabina 1, el costado -X queda a la derecha de quien mira
            for a, b in zip(bl, bl[1:]):
                for i in range(a, b):
                    for j in range(len(A[0])-1):
                        if i0 <= i < i1 and j < xl: continue            # hueco del parabrisas
                        ix = ((i, j), (i, j+1), (i+1, j+1), (i+1, j)); C.cara([es(A[k][l]) for k, l in ix], [es(nA[a, k][l]) for k, l in ix], [tex.uv_frente(s*A[k][l].x, S_[k]) for k, l in ix])
            for i in range(len(B)-1):
                for j in range(len(B[0])-1): ix = ((i, j), (i, j+1), (i+1, j+1), (i+1, j)); C.cara([es(B[k][l]) for k, l in ix], [es(nB[k][l]) for k, l in ix], [tex.sw('morado')]*4)
            # ---- costado del modulo de cabina, con el faldon que baja por delante del bogie
            la = [f[2] for f in fil if f[2][0] == W]; ext = [(-YM, ZC0), (-9.10, ZC0), (-9.26, 1.235), (-9.42, 1.15), (-10.06, .735), (-10.46, .735), (-10.46, 1.55)] if lv < 2 else [(-YM, ZC0), (-9.10, ZC0), (-9.42, 1.15), (-10.06, .735), (-10.46, .735), (-10.46, 1.55)]
            ext += [(-y, z) for _, y, z in la]+[(-YM, ZCA)]; hu = []
            if lv < 2: hu = [[(-a, b) for a, b in roundpoly(VEN, .03, (3, 1)[lv])], [(-a, b) for a, b in rr((VPU[0], VPU[2]), (VPU[1], VPU[3]), .09, (5, 2)[lv])]]
            C.panel(ext, hu, lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: tex.uv_lado(am(y), z, der))
            # ---- medio costado central; el tramo del logotipo sale de su propia textura
            izq = (s > 0) == (M is I4); g0, g1 = LGA[0 if izq else 1]; cs = sorted({0., YM, *(v for v in ((g0, g1) if der else (-g0, -g1)) if 0 < v < YM)})          # |y| de los cortes en este extremo
            for a, b in zip(cs, cs[1:]):
                m = (a+b)/2*(1 if der else -1); lg = g0 < m < g1; zz = (ZC0, tex.LGZ[0], tex.LGZ[1], ZCA) if lg else (ZC0, ZCA); sg = 1 if der else -1
                for z0, z1 in zip(zz, zz[1:]):
                    uv = (lambda y, z: tex.uv_logo(sg*y, z, izq)) if lg and z0 == tex.LGZ[0] else (lambda y, z: tex.uv_lado(sg*y, z, der)); C.cara([(s*W, -y, z) for y, z in ((a, z0), (b, z0), (b, z1), (a, z1))], [(s, 0, 0)]*4, [uv(y, z) for y, z in ((a, z0), (b, z0), (b, z1), (a, z1))])
            # ---- canto redondeado, faldon del techo y su cara interior
            nf = V((.805, 0, .593)); nn = [V((1, 0, .0)), V((.93, 0, .36)).normalized(), nf]; pt = [(*SEC[0], .0), (*SEC[1], .031), (*SEC[2], .062)]; pt = pt if lv < 2 else [pt[0], pt[2]]; nn = nn if lv < 2 else [nn[0], nn[2]]
            ys = [0, YM, 8.70, 9.25, YJ]
            for a, b in zip(ys, ys[1:]):
                for (x0, z0, t0), (x1, z1, t1), n0, n1 in zip(pt, pt[1:], nn, nn[1:]): C.cara([es((x, -y, z)) for x, y, z in ((x0, a, z0), (x0, b, z0), (x1, b, z1), (x1, a, z1))], [es(n) for n in (n0, n0, n1, n1)], [tex.uv_techo(y, t) for y, t in ((a, t0), (b, t0), (b, t1), (a, t1))])
                za, zb = borde(a), borde(b); q = [(1.405, a, 3.395), (1.405, b, 3.395), (xf(zb), b, zb), (xf(za), a, za)]; C.cara([es((x, -y, z)) for x, y, z in q], [es(nf)]*4, [tex.uv_techo(y, tz(z)) for _, y, z in q])
                d = .035; C.cara([es((x, -y, z)) for x, y, z in ((xf(za), a, za), (xf(zb), b, zb), (xf(zb)-d, b, zb), (xf(za)-d, a, za))], [(0, 0, 1)]*4, [tex.uv_techo(y, .79) for y in (a, b, b, a)])
                b_ = min(b, 9.60); zb = borde(b_)
                if a < b_: C.cara([es((x, -y, z)) for x, y, z in ((xf(za)-d, a, za), (xf(zb)-d, b_, zb), (xf(zb)-d, b_, ZTE), (xf(za)-d, a, ZTE))], [es((-1, 0, 0))]*4, [tex.uv_techo(y, .70) for y in (a, b_, b_, a)])
            # ---- techo de la cabina: del morro al escalon, y su cara trasera
            r = A[-1]
            for j in range(len(r)-1): C.cara([es(r[j]), es(r[j+1]), es(r[j+1]+V((0, .28, 0))), es(r[j]+V((0, .28, 0)))], [(0, 0, 1)]*4, [tex.sw('bastidor')]*4)
            C.cara([es(p+V((0, .28, 0))) for p in r]+[es((r[-1].x, -9.60, ZTE)), es((0, -9.60, ZTE))], [(0, 1, 0)]*(len(r)+2), [tex.sw('bastidor')]*(len(r)+2))
            C.cara([es(p) for p in ((0, -11.17, 1.552), (.915, -11.18, 1.552), (W, -10.80, 1.552), (W, -10.46, 1.552), (0, -10.46, 1.552))], [(0, 0, -1)]*5, [tex.sw('negro')]*5)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(r269.MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= CABINA =================
def rotulo(P, k, fn, a, z, out):
    """rotulo de su tamano real, pegado a la chapa; a y z, su centro. 'a' va hacia la derecha de quien mira"""
    w, h = tex.ancho(k)/2, tex.alto(k)/2; lamina(P, [fn(a-w, z-h), fn(a+w, z-h), fn(a+w, z+h), fn(a-w, z+h)], '#uv', out, UVR(tex.RECT[k]))
def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; DF = V((0, -1, 0)); e = 1 if P.M == I4 else 2; nl = V((0, -1, .57)).normalized(); F = frente; re = .002 if d1 else .005; BA = 'bastidor'
    XG = lambda k: FC[XL]*float(np.interp(k, range(len(FIL)), [f[1][0] for f in FIL]))-.004
    # ---- parabrisas de una pieza: el cristal, el cerco negro pintado por detras y el junquillo
    ks = range(L0, L1+1) if d2 else (L0, L1)
    for k0, k1 in zip(ks, ks[1:]):
        for a, b in zip((-1, -.33, .33), (-.33, .33, 1)) if d2 else ((-1, 1),): lamina(G if d2 else P, [F(a*XG(k0), k0, -.012 if d2 else -.004), F(b*XG(k0), k0, -.012 if d2 else -.004), F(b*XG(k1), k1, -.012 if d2 else -.004), F(a*XG(k1), k1, -.012 if d2 else -.004)], '$cristal' if d2 else 'vidrio', nl)
        if d2:
            for s in (1, -1): lamina(P, [F(s*x, k, -.018) for x, k in ((XG(k0), k0), (XG(k1), k1), (XG(k1)-.085, k1), (XG(k0)-.085, k0))], 'negro', nl); P.viga(F(s*XG(k0), k0, -.004), F(s*XG(k1), k1, -.004), .016, .014, nl, 'goma', 0)
    if d2:
        for k0, k1 in ((L0, L0+.35), (L1-.72, L1)):                     # franja negra de abajo y de arriba
            for a, b in zip((-1, -.33, .33), (-.33, .33, 1)): lamina(P, [F(a*XG(k0), k0, -.017), F(b*XG(k0), k0, -.017), F(b*XG(k1), k1, -.017), F(a*XG(k1), k1, -.017)], 'negro', nl)
        for k in (L0, L1): P.tube([F(x*XG(k), k, -.002) for x in (-1, -.5, 0, .5, 1)], .007, 5, 'goma')
        # ---- limpiaparabrisas de brazo doble, y las asas bajo la luna
        c = F(.0, 4.62, 0); P.box(c+V((-.10, -.05, -.05)), c+V((.10, .03, .05)), 'negro', .012); a, b = F(.03, 4.72, .06), F(-.20, 7.0, .055)
        P.tube([a, b], .013, 6, 'negro'); P.tube([a+V((-.07, 0, 0)), b+V((-.035, 0, -.10))], .010, 5, 'negro'); P.tube([F(-.10, 5.5, .02), F(-.20, 7.0, .024), F(-.285, 8.35, .02)], .012, 5, 'goma'); P.cyl(b, F(-.20, 7.0, .02), .014, 6, 'negro')
        for s in (1, -1):
            q = [F(s*.24, 4.86, -.01), F(s*.24, 5.10, .06), F(s*.24, 5.32, .065), F(s*.72, 5.32, .065), F(s*.72, 5.10, .06), F(s*.72, 4.86, -.01)]; P.tube(q, .012, 7, 'acero', bend=.05, seg=3)
            c = F(s*.42, 4.60, .0); P.box(c+V((-.045, -.045, -.045)), c+V((.045, .03, .045)), 'alu', .012); P.box(c+V((-.035, -.052, -.012)), c+V((.035, -.03, .012)), 'rojo', .004); P.lathe(F(s*.66, 4.55, -.004), nl, [(.028, 0), (.026, .018), (0, .022)], 10, 'negro')
    for s in (1, -1):
        X = V((s, 0, 0)); es = lambda v: V((s*v.x, v.y, v.z)); S = lambda y, z, o=0.: V((s*(W+o), y, z)); H_ = lambda u, z, o=0.: es(capota(u, z, o)[0]); Hn = lambda u, z: es(capota(u, z)[1])
        # ---- faros: cristal negro que dobla la esquina, con dos opticas de cuatro diodos
        us = [.02+.60*i/(6 if d1 else 3 if d2 else 1) for i in range(7 if d1 else 4 if d2 else 2)]; zf = lambda u: (1.868+.012*u, 2.075+.05*u)
        for a, b in zip(us, us[1:]): lamina(P, [H_(a, zf(a)[0], .004), H_(b, zf(b)[0], .004), H_(b, zf(b)[1], .004), H_(a, zf(a)[1], .004)], 'negro', Hn((a+b)/2, 1.97))
        nf = (6, 3, 1)[lv]
        for i in range(nf):                                             # las opticas siguen la curva
            a, b = .05+.40*i/nf, .05+.40*(i+1)/nf; lamina(P, [H_(a, 1.89, .008), H_(b, 1.89, .008), H_(b, 2.07, .008), H_(a, 2.07, .008)], '#uv', Hn((a+b)/2, 1.97), [tex.uv_rect(tex.FAR, p, q) for p, q in ((i/nf, 0), ((i+1)/nf, 0), ((i+1)/nf, 1), (i/nf, 1))])
        if d2:
            for i in range(4): c, n = H_(.05+.40*(46+32*(i % 2))/220, 1.89+.18*(38+44*(i//2))/120, .010), Hn(.12, 1.98); P.lathe(c, n, [(.017, 0), (.014, .004), (0, .005)], 8, '$faro')
        if d2: P.lathe(H_(.53, 1.98, .008), Hn(.53, 1.98), [(.036, 0), (.030, .008), (0, .010)], 10, 'luzroja')
        if d2:
            for z, w in ((1.868, .010), (2.10, .010)): P.tube([H_(u, zf(u)[0 if z < 2 else 1], .002) for u in us], .006, 5, 'negro')
            # ---- pasamanos largo que sigue la curva de la capota
            zz = np.linspace(1.64, 2.66, 9 if d1 else 5); P.tube([H_(.74, zz[0], -.005)]+[H_(.74, z, .055*(1-abs(2*i/(len(zz)-1)-1)**4)+.012) for i, z in enumerate(zz)]+[H_(.74, zz[-1], -.005)], .015, 8, 'acero')
            if d1: [P.lathe(H_(.74, z), Hn(.74, z), [(.032, 0), (.030, .010), (0, .012)], 10, 'acero') for z in (1.65, 2.65)]
        # ---- ventanilla con su cerco negro, y puerta: luna, manillas, vierteaguas, numero de cabina y pasamanos
        ve = [(-a, b) for a, b in VEN]; vp = [(-a, b) for a, b in rr((VPU[0], VPU[2]), (VPU[1], VPU[3]), .09, (5, 2, 1)[lv])]
        if d2:
            q = [(-a, b) for a, b in roundpoly(VEN, .03, (3, 1)[lv])]; marco(P, q, S, -.030, .006, -.05, .004, 'negro'); lamina(G, [S(a, b, -.012) for a, b in q], '$cristal', X); marco(P, vp, S, -.030, .014, -.05, .008, 'negro'); lamina(G, [S(a, b, -.014) for a, b in vp], '$cristal', X); P.box(S(-10.0, 2.66, -.05), S(-10.06, 3.2, -.03), 'claro', 0)
            for z in (2.52, 1.98): P.box(S(-8.74, z-.09, -.002), S(-8.70, z+.09, .012), 'acero', .004); P.tube([S(-8.72, z+.03, .005), S(-8.72, z+.03, .055), S(-8.90, z, .055)], .013, 6, 'acero', bend=.03)
            P.viga(S(-8.56, 3.325, .012), S(-9.34, 3.325, .012), .030, .022, X, 'negro', bv(.004)); P.box(S(-8.80, 1.565, -.01), S(-9.10, 1.60, .004), 'negro', 0)
            for y in (-8.55, -9.35): P.tube([S(y, 1.29, .0), S(y, 1.33, .03), S(y, 1.40, .066), S(y, 3.02, .066), S(y, 3.10, .03), S(y, 3.14, .0)], .016, 8, 'acero', bend=.05, seg=3); [P.box(S(y-.022, z-.045, -.002), S(y+.022, z+.045, .010), 'acero', .003) for z in (1.29, 3.14)]
            # ---- camara de retrovision en su placa, toma de mando multiple, aldabas y canto del faldon
            y = -7.97; P.box(S(y-.13, 2.875, -.002), S(y+.13, 3.125, .008), 'blanco', .003); P.lathe(S(y, 3.0, .006), X, [(.075, 0), (.072, .05), (.05, .075), (0, .08)], 14, 'blanco'); P.box(S(y-.02, 2.95, .04), S(y+.085, 3.04, .115), 'blanco', bv(.012))
            if d1: [P.bolt(S(y+a, 3.0+b, .008), X, .010, 'acero') for a in (-.105, 0, .105) for b in (-.10, .10)]
            P.lathe(S(-10.08, 1.385, -.002), X, [(.085, 0), (.085, .035), (.070, .045), (.070, .085), (0, .09)], 16, BA); P.box(S(-10.13, 1.36, .08), S(-10.03, 1.41, .11), BA, bv(.008))
            c = roundpoly([(-10.27, .80), (-10.19, .80), (-10.19, 1.12), (-10.27, 1.12)], .04, 3); marco(P, c, S, -.004, .014, -.004, .008, 'alu'); lamina(P, [S(a, b, .003) for a, b in c], 'polvo', X)
            q = [(-8.45, 1.262), (-9.10, 1.262), (-9.26, 1.237), (-9.42, 1.152), (-10.06, .737), (-10.46, .737)]
            for a, b in zip(q, q[1:]): P.viga(S(*a, .0), S(*b, .0), .022, .030, X, 'plata', 0)
        else:
            lamina(P, [S(a, b, .006) for a, b in ve], 'vidrio', X); lamina(P, [S(a, b, .006) for a, b in vp], 'vidrio', X)
        rotulo(P, f'c{e}', lambda a, z: S(-9.04+(a if s > 0 else -a), z, re), 0, 1.93, X)
        # ---- plataforma de cabeza: cajon gris con el hueco central, estriado por arriba, y la escalera del costado
        x0, x1 = sorted((s*.50, s*1.44)); P.prism([(-10.46, 1.27), (-11.36, 1.27), (-11.43, 1.40), (-11.43, 1.55), (-10.46, 1.55)], 'x', x0, x1, BA, bv(.008)); lamina(P, [(x0+.02, -11.42, 1.5515), (x1-.02, -11.42, 1.5515), (x1-.02, -11.19, 1.5515), (x0+.02, -11.19, 1.5515)], '#uv', UP, UVR(tex.PEL))
        P.prism([(-10.46, .54), (-10.86, .54), (-10.86, 1.28), (-10.46, 1.28)], 'x', s*1.385, s*1.44, BA, bv(.006)); P.prism([(-11.12, .52), (-11.18, .52), (-11.40, 1.29), (-11.27, 1.29), (-11.27, 1.18)], 'x', s*1.12, s*1.44, BA, bv(.006)); P.prism([(-10.46, .54), (-11.15, .54), (-11.36, 1.28), (-10.46, 1.28)], 'x', s*1.10, s*1.125, BA, 0)
        for z, y in ((1.02, -11.29), (.775, -11.22), (.53, -11.16)): P.box((s*1.12, y, z), (s*1.44, -10.84, z+.035), BA, bv(.005)); lamina(P, [(s*1.13, y+.01, z+.0365), (s*1.43, y+.01, z+.0365), (s*1.43, -10.86, z+.0365), (s*1.13, -10.86, z+.0365)], '#uv', UP, UVR(tex.PEL)) if d2 else None
        if d2: P.tube([(s*1.12, -11.40, 1.54), (s*1.12, -11.40, 1.79), (s*1.33, -11.40, 1.79), (s*1.33, -11.40, 1.54)], .014, 7, BA, bend=.03, seg=2); P.box((s*1.10, -11.43, 1.53), (s*1.35, -11.36, 1.575), BA, 0)
        # ---- topes: placa, tubo y plato rectangular
        x = .975*s; P.box((x-.19, -10.62, .86), (x+.19, -10.50, 1.24), BA, bv(.012)); P.cyl((x, -10.60, 1.05), (x, -11.18, 1.05), .125, 20, BA); P.cyl((x, -11.12, 1.05), (x, -11.46, 1.05), .098, 18, 'hierro')
        q = roundpoly([(x-.355, .875), (x+.355, .875), (x+.355, 1.225), (x-.355, 1.225)], .05 if d2 else 0, 3 if d1 else 1); P.loft([[V((x+(a-x)*k, y, 1.05+(b-1.05)*k)) for a, b in q] for y, k in ((-11.445, 1.), (-11.480, 1.), (-11.497, .97), (-11.506, .55), (-YT, .02))], 'hierro')
        if d1: [P.bolt((x+a, -10.62, b), DF, .018, 'acero') for a in (-.15, .15) for b in (.90, 1.20)]
        if d2:
            P.tube([(s*.58, -10.60, .84), (s*.58, -10.88, .80), (s*.98, -10.88, .80), (s*.98, -10.60, .84)], .014, 7, 'amarillo', bend=.04)          # asidero del enganchador
            for x_, k in ((.26, 'azul'), (.40, 'rojo')):                # mangas de aire con sus llaves
                x_ *= s; P.box((x_-.030, -10.74, 1.10), (x_+.030, -10.54, 1.17), 'hierro', .008); P.box((x_-.024, -10.80, 1.10), (x_+.024, -10.70, 1.165), k, .008); P.tube([(x_, -10.76, 1.13), (x_, -10.98, 1.05), (x_+.06*s, -11.02, .78), (x_+.02*s, -10.96, .60), (x_-.04*s, -10.86, .58)], .024, 9 if d1 else 6, 'goma', bend=.13, seg=5 if d1 else 2)
            P.tube([(s*.50, -10.60, 1.18), (s*.62, -10.82, 1.10), (s*.60, -10.86, .72), (s*.46, -10.66, .60)], .020, 8, 'cable', bend=.12)
            for z in (1.17, 1.07, .97, .87): P.bolt((s*.50, -10.54, z), DF, .020, 'acero') if d1 else None
        P.box((s*.62, -9.94, .30), (s*1.10, -10.40, .95), 'negro', bv(.02))          # areneros tras el quitapiedras
        P.box((s*1.22, -10.42, .46), (s*1.36, -10.24, .66), 'amarillo', bv(.006)) if d2 else None
    # ---- frente bajo: traviesa negra, caja central, gancho y husillo
    P.box((-1.40, -10.54, .60), (1.40, -10.30, 1.275), 'negro', bv(.01)); P.prism([(-.29, 1.55), (.29, 1.55), (.22, 1.33), (-.22, 1.33)], 'y', -11.33, -10.5, BA, bv(.008)); P.box((-.52, -11.24, 1.45), (.52, -10.5, 1.549), BA, 0)
    P.box((-.20, -10.62, .90), (.20, -10.52, 1.22), BA, bv(.012)); P.box((-.045, -10.98, .99), (.045, -10.54, 1.09), 'hierro', bv(.012)); P.tube([(0, -10.94, 1.05), (0, -11.08, 1.09), (0, -11.15, 1.05), (0, -11.15, .97), (0, -11.08, .95)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -10.98, .76), (x+.012, -10.90, 1.05), 'hierro', .006)
        P.cyl((-.10, -10.94, .77), (.10, -10.94, .77), .024, 8, 'hierro'); P.cyl((0, -10.94, .86), (0, -10.94, .50), .020, 8, 'hierro'); P.tube([(-.065, -10.94, .62), (-.07, -10.96, .43), (0, -10.96, .38), (.07, -10.96, .43), (.065, -10.94, .62)], .02, 7, 'hierro', bend=.05, seg=3)
    # ---- quitapiedras: chapa azulada en cuna, con la fila de tornillos abajo
    pq = [(1.24, 10.62), (.62, 10.96), (0, 11.04), (-.62, 10.96), (-1.24, 10.62)]
    for (xa, ya), (xb, yb) in zip(pq, pq[1:]):
        P.loft([[V((xa, -ya+.10+o, .62)), V((xb, -yb+.10+o, .62)), V((xb, -yb+o, .19)), V((xa, -ya+o, .19))] for o in (0, .025)], 'cofre')
        n = V((0, 0, 0)); n = V((ya-yb, -(xa-xb), 0)).normalized(); n = -n if n.y > 0 else n
        if d1: [P.bolt(V((xa+(xb-xa)*t, -(ya+(yb-ya)*t)+.012, .245)), n, .014, 'acero') for t in (.12, .38, .64, .90)]
    P.box((-.50, -10.94, .60), (.50, -10.40, .64), 'negro', 0)
    # ---- techo de la cabina: bocinas y antenas
    if d2:
        for x in (.12, .26): P.lathe((x, -9.68, 4.045+.02), DF, [(0, 0), (.014, .002), (.016, .08), (.026, .13), (.040, .16), (.034, .162), (.01, .10)], 12, 'cofre')
        P.box((.06, -9.70, 4.0), (.32, -9.63, 4.05), 'cofre', .004); P.lathe((-.45, -9.78, 4.0), UP, [(.05, 0), (.045, .05), (.02, .085), (0, .088)], 12, 'blanco'); P.lathe((-.62, -9.70, 4.0), UP, [(.025, 0), (.012, .10), (0, .102)], 8, 'negro')
    # ---- interior: suelo, tabique, techo, pupitre central con pantallas y asiento
    lamina(P, [(-1.38, -9.42, 1.64), (1.38, -9.42, 1.64), (1.38, -10.72, 1.64), (.88, -11.12, 1.64), (-.88, -11.12, 1.64), (-1.38, -10.72, 1.64)], 'mesa', UP)
    if d2:
        lamina(P, [(-1.40, -9.44, 1.64), (1.40, -9.44, 1.64), (1.40, -9.44, 3.30), (.98, -9.44, 3.86), (-.98, -9.44, 3.86), (-1.40, -9.44, 3.30)], 'interior', DF); lamina(P, [(-.93, -9.44, 3.84), (.93, -9.44, 3.84), (.92, -10.36, 3.70), (-.92, -10.36, 3.70)], 'interior', (0, 0, -1))
        for s in (1, -1):
            ext = [(-9.44, 1.66), (-10.66, 1.66), (-10.70, 2.60), (-10.46, 3.02), (-10.12, 3.30), (-9.44, 3.30)]; hue = [(-a, b) for a, b in VEN]; pts = ext+hue
            for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in (ext, hue)]): lamina(P, [(s*(W-.055), *pts[i]) for i in t], 'interior', (-s, 0, 0))
            P.box((s*(W-.16), -9.25, 2.55), (s*(W-.12), -8.70, 3.30), 'negro', 0)          # fondo oscuro tras la luna de la puerta
        P.box((-1.05, -10.96, 1.64), (1.05, -10.42, 2.44), 'mesa', .04); P.prism([(-11.0, 2.40), (-10.30, 2.40), (-10.34, 2.47), (-10.66, 2.66), (-11.0, 2.66)], 'x', -1.06, 1.06, 'negro', bv(.01)); lamina(P, [(x, y, z) for x, y, z in ((-.52, -10.345, 2.478), (.52, -10.345, 2.478), (.52, -10.655, 2.662), (-.52, -10.655, 2.662))], '#uv', (0, .5, 1), [tex.uv_rect(tex.PAN, *q) for q in ((1, 0), (0, 0), (0, 1), (1, 1))])
        for x in (0, .86): P.box((x-.25, -10.10, 2.06), (x+.25, -9.64, 2.18), 'asiento', .03); P.box((x-.24, -9.72, 2.17), (x+.24, -9.60, 2.88), 'asiento', .03); P.cyl((x, -9.87, 1.64), (x, -9.87, 2.07), .06, 8, 'negro')

# ================= COSTADOS, TECHO Y BAJOS =================
def aisl(P, x, y, h, r=.08, n=5, c='aislador', z=ZTE):
    pr = [(r*.6, 0)]; n = (n, min(n, 3), 0)[P.lv]
    for k in range(n): a = .02+(h-.04)*k/n; b = (h-.04)/n; pr += [(r*.6, a+b*.1), (r, a+b*.45), (r*.6, a+b*.85)][:(3, 2, 0)[P.lv]]
    P.lathe((x, y, z), UP, pr+[(r*.55, h)], (12, 12, 8)[P.lv], c)
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; re = .002 if d1 else .005; BA = 'bastidor'
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda a, z, o=0.: V((s*(W+o), s*a, z))      # a: hacia la derecha de quien mira
        def caja_(a0, a1, z0, z1, x0, x1, c='cofre', b=.012): P.box((s*x0, min(s*a0, s*a1), z0), (s*x1, max(s*a0, s*a1), z1), c, bv(b))
        # ---- rejillas: el filtro claro del costado +X y las dos oscuras del -X, con marco y tornillos
        for a0, a1, z0, z1, R, c in ((5.09, 6.20, 1.585, 3.10, tex.FIL, 'alu'),) if s > 0 else ((2.87, 3.99, 1.60, 3.12, tex.LAR, 'bastidor'), (4.31, 5.40, 1.60, 3.12, tex.LAR, 'bastidor')):
            lamina(P, [S(a, z, .004) for a, z in ((a0, z0), (a1, z0), (a1, z1), (a0, z1))], '#uv', X, UVR(R))
            if d2: marco(P, rr((a0, z0), (a1, z1), 0, 1), S, -.055, .0, -.004, .016, c)
            if d1: [P.bolt(S(a, z, .015), X, .010, 'acero') for a in (a0+.028, a1-.028) for z in np.linspace(z0+.10, z1-.10, 6)]; [P.bolt(S(a, z, .015), X, .010, 'acero') for z in (z0+.028, z1-.028) for a in np.linspace(a0+.18, a1-.18, 5)]
        # ---- registro de dos chapas con roblones, y placas lisas del panel blanco
        a0, am, a1 = (2.33, 3.40, 4.47) if s > 0 else (-4.70, -3.58, -2.45); z0, z1 = 1.60, 3.15
        if d2:
            for a, b in ((a0, am-.012), (am+.012, a1)): marco(P, rr((a, z0), (b, z1), 0, 1), S, -.006, .0, -.002, .004, 'gris')
        if d1:
            for a in (a0+.05, am-.05, am+.05, a1-.05): [P.bolt(S(a, z, .002), X, .009, 'acero') for z in np.linspace(z0+.05, z1-.05, 9)]
            for z in (z0+.05, z1-.05): [P.bolt(S(a, z, .002), X, .009, 'acero') for a in (*np.linspace(a0+.22, am-.22, 4), *np.linspace(am+.22, a1-.22, 4))]
        # ---- rotulos del bastidor
        if d2:
            rotulo(P, 'num_b', lambda a, z: S(a, z, re), .68, 1.415, X); rotulo(P, 'datos', lambda a, z: S(a, z, re), -4.55 if s > 0 else 4.6, 1.415, X); rotulo(P, 'rev', lambda a, z: S(a, z, re), 3.35 if s > 0 else -1.6, 1.415, X)
            for a in (-3.6, -1.35) if s > 0 else (2.4, 3.1):             # etiquetas de las tomas
                for u in (-.045, .045): [lamina(P, [S(a+u+p, z+q, re) for p, q in ((-.03, -.025), (.03, -.025), (.03, .025), (-.03, .025))], 'placa', X) for z in (1.38, 1.45)] if d1 else None
        # ---- larguero, ganchos de izado y topes de giro sobre los bogies
        P.box((s*(W-.12), -8.45, ZC0-.05), (s*(W-.012), 8.45, ZC0+.01), BA, 0)
        for e in (1, -1):
            for y in (e*(YB-.45), e*(YB+.20)): P.prism([(y-.035, 1.44), (y+.035, 1.44), (y+.055, 1.14), (y-.055, 1.14)], 'x', s*(W-.02), s*(W+.07), BA, bv(.006))
            P.prism([(e*(YB-.50), 1.22), (e*(YB+.25), 1.22), (e*(YB+.16), 1.03), (e*(YB+.02), 1.10), (e*(YB-.27), 1.10), (e*(YB-.41), 1.03)][::e], 'x', s*(W-.03), s*(W+.05), BA, bv(.006))
            if d2: P.lathe((s*(W-.02), e*(YB-1.02), 1.40), X, [(.105, 0), (.105, .055), (.085, .07), (0, .07)], 16, BA); P.prism([(e*(YB-1.12), 1.24), (e*(YB-.92), 1.24), (e*(YB-.95), 1.50), (e*(YB-1.09), 1.50)][::e], 'x', s*(W-.02), s*(W+.045), BA, bv(.006)); P.bolt((s*(W+.05), e*(YB-1.02), 1.40), X, .03, 'placa') if d1 else None
        # ---- equipos bajo el bastidor, cada costado con los suyos
        if s > 0:
            caja_(3.72, 4.20, .54, 1.06, .95, 1.36); caja_(-2.42, -1.22, .43, 1.10, .90, 1.38); caja_(-4.50, -3.80, .52, 1.08, .95, 1.36); caja_(2.55, 3.10, .55, .98, .80, 1.24); caja_(-.70, .55, .60, 1.12, .90, 1.10, 'negro')
            if d2:
                for z in (.62, .72, .82, .92): caja_(3.98, 4.14, z, z+.04, 1.36, 1.375, 'polvo', 0)
                P.cyl((s*1.20, 1.72, .72), (s*1.20, 2.34, .72), .15, 18, 'alu', bev=bv(.02)); P.lathe((s*1.20, 1.74, .72), (0, -1, 0), [(.19, 0), (.19, .05), (.13, .09), (0, .10)], 18, 'alu'); P.lathe((s*1.20, 2.36, .72), (0, 1, 0), [(.19, -.04), (.19, .02), (.10, .10), (0, .12)], 18, 'alu'); P.cyl((s*1.20, 2.02, .72), (s*1.38, 2.02, .72), .09, 14, 'alu'); caja_(1.82, 2.30, .50, .56, 1.05, 1.34, 'cofre'); caja_(1.86, 2.18, .88, 1.10, 1.0, 1.24, 'alu')
                for y0, c in ((1.02, 'alu'), (1.22, 'claro'), (-2.72, 'polvo'), (-2.92, 'alu')): P.tube([(s*1.26, y0, 1.20), (s*1.34, y0-.05, .96), (s*1.30, y0+.10, .62), (s*1.14, y0+.34, .56)], .055, 10, c, bend=.16, seg=5)
                for a, z in ((-2.33, 1.0), (-1.31, 1.0), (-1.84, 1.0), (-2.33, .52), (-1.84, .52), (-1.31, .52)): P.bolt((s*1.38, a, z), X, .016, 'acero') if d1 else None
                for a in (-2.10, -1.55): P.box((s*1.378, a-.05, .93), (s*1.392, a+.05, 1.03), 'acero', .003)
                P.tube([(s*1.28, 3.86, .56), (s*1.36, 3.80, .38), (s*1.34, 4.10, .22), (s*1.24, 4.34, .30)], .020, 7, 'goma', bend=.12)
        else:
            caja_(3.62, 4.75, .50, 1.02, .95, 1.38); caja_(-.10, 2.44, .52, 1.08, .90, 1.40); caja_(-4.92, -3.80, .58, 1.02, .95, 1.36); caja_(-3.60, -2.60, .60, 1.05, .80, 1.20)
            if d2:
                for a in np.linspace(.02, 2.32, 9): [P.bolt((s*1.40, s*a, z), X, .012, 'acero') for z in (.57, 1.03)] if d1 else None
                caja_(1.15, 1.19, .53, 1.07, 1.40, 1.408, 'polvo', 0); caja_(.30, .52, .72, .82, 1.40, 1.415, 'acero', .003); caja_(1.75, 1.97, .72, .82, 1.40, 1.415, 'acero', .003); caja_(4.05, 4.12, .68, .90, 1.38, 1.40, 'alu', .004)
                P.cyl((s*1.18, s*-.45, .74), (s*1.18, s*-1.15, .74), .16, 18, 'alu', bev=bv(.02)); P.cyl((s*1.18, s*-1.35, .72), (s*1.18, s*-1.95, .72), .19, 18, 'claro', bev=bv(.03)); P.cyl((s*1.18, s*-1.65, .72), (s*1.40, s*-1.65, .72), .10, 14, 'alu'); caja_(-2.05, -.40, .48, .54, 1.0, 1.34, 'cofre'); caja_(-1.0, -.55, .92, 1.12, 1.0, 1.24, 'alu')
                for a0, c in ((2.62, 'alu'), (2.84, 'claro'), (3.06, 'polvo'), (-2.30, 'alu')): P.tube([(s*1.26, s*a0, 1.20), (s*1.36, s*(a0-.04), .94), (s*1.32, s*(a0+.12), .62), (s*1.14, s*(a0+.38), .58)], .052, 10, c, bend=.16, seg=5)
                P.tube([(s*1.28, s*-4.3, .60), (s*1.36, s*-4.1, .38), (s*1.34, s*-3.6, .24), (s*1.24, s*-3.2, .40)], .022, 7, 'goma', bend=.14)
        if d2: P.tube([(s*1.30, -4.4, 1.17), (s*1.30, 4.4, 1.17)], .028, 8, 'hierro'); P.tube([(s*1.22, -4.4, 1.12), (s*1.22, 4.4, 1.12)], .018, 6, 'cable')
    P.box((-1.33, -10.35, ZC0-.07), (1.33, 10.35, ZC0-.02), 'negro', 0); P.box((-.88, -2.55, .32), (.88, 2.55, 1.22), 'negro', bv(.03))          # transformador, entre los bogies
    for e in (1, -1): P.cyl((0, e*YB, .85), (0, e*YB, ZC0-.02), .24, 16, 'negro')
    # ---- techo hundido, con las pasarelas amarillas
    lamina(P, [(-1.02, -9.60, ZTE), (1.02, -9.60, ZTE), (1.02, 9.60, ZTE), (-1.02, 9.60, ZTE)], 'techo', UP)
    if d2:
        for s in (1, -1): lamina(P, [(s*.985, -9.4, ZTE+.004), (s*.90, -9.4, ZTE+.004), (s*.90, 9.4, ZTE+.004), (s*.985, 9.4, ZTE+.004)], 'amarillo', UP)
        for y in np.arange(-8.8, 9.0, 1.1): lamina(P, [(-.88, y, ZTE+.004), (-.80, y, ZTE+.004), (-.80, y+.55, ZTE+.004), (-.88, y+.55, ZTE+.004)], 'amarillo', UP) if d1 else None
    # ---- caja de alta tension del centro: paredes de malla, techo azulado y los tres cilindros dentro
    y0, y1, x0, z0, z1 = -1.95, 2.35, .48, ZTE+.06, 4.16; cz = 'alu'
    if d2:
        for y in (-1.05, .15, 1.35): P.cyl((0, y, z0), (0, y, z1-.10), .24, 18, 'caja', bev=bv(.02))
    for s in (1, -1):
        for a, b in zip(np.linspace(y0, y1, 4), np.linspace(y0, y1, 4)[1:]): lamina(P, [(s*x0, a, z0), (s*x0, b, z0), (s*x0, b, z1), (s*x0, a, z1)], '#uv', (s, 0, 0), UVR(tex.REJ))
        lamina(P, [(-x0, (y0, y1)[s > 0], z0), (x0, (y0, y1)[s > 0], z0), (x0, (y0, y1)[s > 0], z1), (-x0, (y0, y1)[s > 0], z1)], '#uv', (0, s, 0), UVR(tex.REJ))
        if d2: [P.box((s*x0-.02, y-.02, z0-.06), (s*x0+.02, y+.02, z1), cz, 0) for y in np.linspace(y0, y1, 4)]
    P.prism([(-x0-.04, z1), (x0+.04, z1), (x0+.04, z1+.025), (0, z1+.05), (-x0-.04, z1+.025)], 'y', y0-.05, y1+.05, 'tapa', 0); P.box((-x0, y0, z0-.05), (x0, y1, z0), 'cofre', 0)
    # ---- alta tension: linea de aisladores con su pletina, disyuntores, pararrayos y transformadores de medida
    for y in ((-5.35, -4.3, -3.4, -2.5, -1.3, 0, 1.3, 2.7, 3.7, 4.6) if d2 else (-4.3, -2.5, 0, 2.5, 4.3)): aisl(P, -.74, y, .26, .070, 5)
    P.box((-.755, -5.45, ZTE+.29), (-.725, 4.75, ZTE+.335), 'acero', 0)
    for e in (1, -1):
        for x, y, h, r, n in ((.62, 4.30, .34, .13, 6), (.30, 3.35, .30, .12, 5), (-.30, 3.10, .24, .08, 4), (.74, 5.30, .26, .07, 5), (-.80, 5.75, .42, .085, 7), (.80, 5.95, .42, .085, 7)): aisl(P, e*x, e*y, h, r, n if d2 else 2)
        P.box((e*.62-.16, e*4.30-.16, ZTE), (e*.62+.16, e*4.30+.16, ZTE+.05), 'cofre', bv(.01)); P.lathe((e*.62, e*4.30, ZTE+.36), UP, [(.075, 0), (.075, .04), (.05, .055), (0, .056)], 14, 'acero')
        c = 'oxido' if e > 0 else 'rojo'; P.cyl((e*.60, e*4.52, ZTE+.29), (e*.60, e*4.92, ZTE+.29), .06, 12, c); P.box((e*.10, e*2.75-.30, ZTE), (e*.75, e*2.75+.30, ZTE+.16), 'cofre', bv(.015))
        if d2:
            for k in range(5): P.lathe((e*.60, e*(4.56+.07*k), ZTE+.29), (0, e, 0), [(.06, 0), (.085, .008), (.085, .018), (.06, .026)], 12, c, False)
            P.tube([(e*.62, e*4.30, ZTE+.40), (e*.60, e*4.52, ZTE+.29)], .014, 6, 'acero'); P.tube([(e*.60, e*4.92, ZTE+.29), (e*.40, e*5.2, ZTE+.32), (e*.20, e*5.45, ZTE+.28)], .012, 6, 'cable', bend=.08); P.tube([(e*.62, e*4.30, ZTE+.40), (e*.30, e*3.75, ZTE+.42), (e*.30, e*3.35, ZTE+.32), (e*.05, e*2.45, ZTE+.40)], .012, 6, 'acero', bend=.10)
            P.tube([(-e*.74, e*3.4, ZTE+.32), (-e*.50, e*3.2, ZTE+.36), (-e*.30, e*3.10, ZTE+.26)], .011, 6, 'cable', bend=.08); P.tube([(e*.80, e*5.95, ZTE+.44), (e*.60, e*6.05, ZTE+.40), (e*.45, e*6.15, ZTE+.30)], .010, 5, 'cable', bend=.06)
            P.box((-e*.30-.20, e*4.35-.35, ZTE), (-e*.30+.20, e*4.35+.35, ZTE+.13), 'cofre', .012); P.tube([(-e*.35, e*4.8, ZTE+.10), (-e*.15, e*5.1, ZTE+.12), (0, e*5.3, ZTE+.08)], .030, 8, 'rojo', bend=.08)
        for y in (8.35, 9.0): P.box((-.70, e*y-.18, ZTE), (.70, e*y+.18, ZTE+.09), 'cofre', bv(.012))

# ================= PANTOGRAFOS =================
r269.L1, r269.L2, r269.YH = 1.80, 1.95, .147; ZR = .125; LL1, LL2 = r269.L1, r269.L2          # brazos y alto de los frotadores sobre su eje
hcab = lambda t: LL1*sin(math.radians(t))+LL2*sin(r269.pose(math.radians(t)))+ZR; PLEG, TOMA = 3., 22.; ZPA = ALTO-hcab(PLEG)          # asi, plegados, dan el alto publicado
def pbase(P):                                                           # origen en el pivote; el codo hacia +Y
    zs = ZTE-ZPA; y0, y1 = -.62, .55
    for x in (-.46, .46):
        for y in (y0+.07, y1-.07): aisl(P, x, y, -zs-.12, .075, 3, z=zs)
        P.box((x-.035, y0, -.13), (x+.035, y1, -.075), 'negro', .008)
    for y in (y0+.07, 0, y1-.07): P.box((-.46, y-.035, -.125), (.46, y+.035, -.08), 'negro', .006)
    for x in (-.21, .21): P.prism([(-.10, -.10), (.10, -.10), (.04, .045), (-.04, .045)], 'x', x-.015, x+.015, 'negro')
    P.cyl((-.25, 0, 0), (.25, 0, 0), .028, 10, 'acero'); P.cyl((.12, -.08, -.03), (.12, -.44, -.03), .055, 12, 'cofre'); P.box((-.36, y0-.10, zs), (-.05, y0+.14, zs+.16), 'cofre', .012)
def plow(P):
    q = lambda y, w, h: [V((x, y, z)) for x, z in ((-w, -h), (w, -h), (w, h), (-w, h))]; P.loft([q(-.04, .060, .035), q(.12, .075, .042), q(LL1-.10, .050, .032), q(LL1, .040, .030)], 'panto'); P.cyl((-.22, 0, 0), (.22, 0, 0), .042, 12, 'panto'); P.cyl((-.14, LL1, 0), (.14, LL1, 0), .050, 12, 'panto')
    if P.lv < 2:
        P.tube([(.115, .12, -.03), (.115, LL1-.04, -.03)], .012, 6, 'acero')
        for s in (1, -1): P.tube([(s*.19, 0, 0), (s*.17, .10, 0), (s*.05, .42, 0)], .020, 7, 'panto', bend=.04)
def pup(P):
    P.cyl((-.12, 0, 0), (.12, 0, 0), .035, 10, 'acero')
    for s in (1, -1): P.tube([(.09*s, .02, 0), (.09*s, -.14, 0), (.34*s, -LL2+.05, 0), (.34*s, -LL2, 0)], .020, 8, 'panto', bend=.05, seg=2)
    if P.lv < 2:
        for a, b, c, d in ((-.13, -.42, .13, -.42), (-.31, -LL2+.24, .31, -LL2+.24), (-.14, -.5, .30, -LL2+.28), (.14, -.5, -.30, -LL2+.28)): P.tube([(a, b, 0), (c, d, 0)], .010, 5, 'panto')
    P.cyl((-.37, -LL2, 0), (.37, -LL2, 0), .017, 8, 'acero')
def phead(P):
    for y in (-.20, .20):
        q = [(-.975, -.20), (-.95, -.11), (-.86, .01), (-.60, .095), (.60, .095), (.86, .01), (.95, -.11), (.975, -.20)]; P.tube([(x, y, z-.015) for x, z in q], .016, 7, 'acero', bend=.07, seg=3); P.box((-.58, y-.024, .080), (.58, y+.024, ZR), 'carbon', .004)
    for x in (-.34, .34): P.box((x-.016, -.21, .035), (x+.016, .21, .065), 'panto', .005); P.cyl((x, 0, -.02), (x, 0, .05), .02, 8, 'acero')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bogie'; bv = lambda q: q if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        # ---- larguero de cajon, casi recto, con las chapas donde apoyan los muelles
        P.prism([(-H-.66, .86), (-H-.40, .80), (H+.40, .80), (H+.62, .86), (H+.62, 1.0), (H+.45, 1.06), (-H-.50, 1.06), (-H-.66, 1.0)], 'x', s*1.0, s*1.21, B, bv(.012))
        for y in (-H, 0, H):
            ym = y-.27                                                  # muelle primario, por delante de cada caja; la caja cuelga de un brazo
            P.prism([(y+.16, .74), (y-.10, .74), (y-.18, .52), (y-.44, .40), (y-.44, .30), (y+.10, .32), (y+.24, .44)], 'x', s*1.02, s*1.20, B, bv(.012)); P.lathe((s*1.19, y, RR), X, [(.150, 0), (.150, .07), (.130, .085), (.115, .12), (0, .125)] if d2 else [(.15, 0), (.12, .12), (0, .125)], 20, 'alu')
            if d1:
                P.coil((s*1.14, ym, .43), (s*1.14, ym, .80), .105, .021, 5.0, 'muelle', seg=13, n=5); P.cyl((s*1.14, ym, .42), (s*1.14, ym, .80), .060, 10, 'negro'); [P.bolt((s*1.262, y+.118*cos(a), RR+.118*sin(a)), X, .012, 'acero') for a in np.arange(6)*pi/3+.3]
            elif d2: P.lathe((s*1.14, ym, .43), UP, [p for k in range(3) for p in ((.092, .123*k), (.125, .123*k+.06), (.092, .123*k+.12))], 10, 'muelle')
            else: P.cyl((s*1.14, ym, .43), (s*1.14, ym, .80), .11, 8, 'muelle')
            P.cyl((s*1.14, ym, .395), (s*1.14, ym, .435), .140, 16, B, bev=bv(.006)); P.cyl((s*1.14, ym, .775), (s*1.14, ym, .83), .135, 14, B)
            if d2:
                # ---- amortiguador vertical sobre la caja, biela del brazo, cable y zapata
                a, b = V((s*1.31, y+.02, .70)), V((s*1.31, y+.02, 1.12)); m = a.lerp(b, .5); P.cyl(a, m, .030, 12, 'acero'); P.cyl(m, b, .042, 12, B); P.cyl((s*1.18, y+.02, .69), (s*1.34, y+.02, .69), .030, 8, 'acero'); P.box((s*1.18, y-.04, 1.09), (s*1.36, y+.08, 1.13), B, .006)
                P.viga((s*1.24, y+.10, .47), (s*1.24, y+.52, .52), .07, .05, X, B, bv(.008)); P.cyl((s*1.18, y+.54, .52), (s*1.29, y+.54, .52), .055, 12, 'acero'); P.box((s*1.03, y+.45, .48), (s*1.19, y+.63, .82), B, bv(.01))
                if d1: P.tube([(s*1.31, y-.05, RR+.05), (s*1.36, y-.16, .80), (s*1.33, y-.10, .98), (s*1.22, y-.02, 1.04)], .010, 6, 'cable', bend=.07); P.tube([(s*1.26, y-.02, .44), (s*1.32, y-.20, .30), (s*1.33, y-.42, .42), (s*1.24, y-.44, .82)], .013, 6, 'goma', bend=.10)
                y_ = y+RR+.05; P.box((s*.83, y_, RR-.14), (s*.96, y_+.06, RR+.14), 'hierro', .008); P.viga((s*.89, y_+.07, RR), (s*.89, y_+.12, .92), .05, .04, X, B, .003)
        if d2:
            # ---- apoyos secundarios de goma y metal, amortiguador contra el lazo, placa y tuberias
            for y in (-.95, .95):
                P.cyl((s*1.10, y, 1.05), (s*1.10, y, 1.20), .17, 16, 'goma'); [P.cyl((s*1.10, y, z), (s*1.10, y, z+.012), .185, 16, 'hierro') for z in (1.075, 1.115, 1.155)] if d1 else None
            P.cyl((s*1.33, .30, .93), (s*1.33, .72, .93), .050, 14, B, bev=bv(.008)); P.cyl((s*1.33, .72, .93), (s*1.33, 1.12, .93), .032, 12, 'acero'); P.box((s*1.20, .24, .87), (s*1.37, .33, .99), B, .006); P.box((s*1.20, 1.10, .87), (s*1.37, 1.19, .99), B, .006)
            P.box((s*1.208, -.96, .87), (s*1.216, -.68, .99), 'placa', 0); P.box((s*1.216, -.94, .885), (s*1.219, -.70, .975), 'negro', 0)
            P.tube([(s*1.225, -H-.5, 1.03), (s*1.225, H+.5, 1.03)], .013, 6, 'cable'); P.tube([(s*1.225, -H-.4, .985), (s*1.225, H+.2, .985)], .010, 5, 'hierro')
            # ---- arenero con su tubo y engrase de pestana en el extremo exterior
            P.box((s*1.04, -H-.95, .62), (s*1.24, -H-.68, 1.0), 'negro', bv(.02)); P.tube([(s*1.12, -H-.80, .62), (s*1.10, -H-.76, .32), (s*.86, -H-.66, .12)], .022, 7, 'acero', bend=.09); P.tube([(s*1.12, H+.55, .82), (s*1.10, H+.70, .40), (s*.86, H+.64, .12)], .020, 7, 'acero', bend=.09)
    for y in (-H-.52, -.90, .90, H+.52): P.box((-1.04, y-.11, .82), (1.04, y+.11, 1.02), B, bv(.012))
    P.box((-.50, -.95, .84), (.50, .95, 1.03), 'negro', bv(.02))
    for y in (-H, 0, H): P.cyl((-.58, y+.50, .60), (.58, y+.50, .60), .32, (20, 14, 8)[lv], 'negro', bev=bv(.03)); P.box((-.62, y, .42), (.62, y+.50, .78), 'negro', bv(.03)); P.box((.56, y-.16, .27), (.74, y+.62, .82), 'negro', bv(.04))
def eje(P):
    """rueda monobloque con discos de freno atornillados a los dos lados del velo"""
    p = [(.09, .77), (.09, .955), (.14, .955), (.17, .92), (.20, .915), (.205, .935), (.445, .935), (.455, .915), (.462, .928), (.543, .928), (RR, .915), (RR+.002, .842), (RR+.0125, .828), (RR+.028, .818), (RR+.028, .806), (RR+.0145, .797), (.47, .797), (.44, .80), (.20, .80), (.15, .77)]
    for s in (1, -1):
        if P.lv == 1: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in ((.10, .77), (.10, .955), (.205, .93), (.445, .93), (RR, .915), (RR+.0035, .842), (RR+.028, .815), (RR+.0145, .797), (.44, .797), (.10, .77))], 40, 'rueda', False); P.c[k+4*n:k+7*n] = ['pulido']*(3*n)
        elif P.lv == 0: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+10*n:k+15*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .92), (RR, .925), (RR+.0035, .842), (RR+.028, .81), (0, .797)], 44, 'rueda', False)
        P.cyl((s*.93, 0, 0), (s*1.06, 0, 0), .085, 12, 'acero')
        if P.lv == 0:
            for k in range(12): a = k*pi/6; P.lathe((s*.935, .385*cos(a), .385*sin(a)), (s, 0, 0), [(.019, 0), (.019, .005), (0, .005)], 8, 'negro')      # para que se note el giro
    P.cyl((-.80, 0, 0), (.80, 0, 0), .095, 14, 'polvo')

# ================= MONTAJE =================
PAN = [(-6.30, 0), (-7.65, pi), (6.30, pi), (7.65, 0)]                  # pivotes: en cada extremo, uno pliega hacia el centro y otro hacia la cabina
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio('Renfe_256', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = objeto(P, 'Detalles'); cr = [objeto(G, 'Cristales')] if G.f else []
    for o in (cj, det, *cr): o.parent = root
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for e, b, y in zip(ejes, (b1,)*3+(b2,)*3, (-H, 0, H, H, 0, -H)): e.parent = b; e.location = (0, y, 0)
    pan = []; base = [pieza(f, f'Panto_1_{n}') for f, n in ((pbase, 'base'), (plow, 'brazo_inferior'), (pup, 'brazo_superior'), (phead, 'mesilla'))]
    for i, (y, g) in enumerate(PAN, 1):
        r = vacio(f'Pantografo_{i}'); r.parent = root; r.location = (0, y, ZPA); r.rotation_euler = (0, 0, g); q = base if i == 1 else [copia(o.name.replace('_1_', f'_{i}_'), o) for o in base]
        a, lo, up, hd = q; a.parent = lo.parent = r; up.parent = lo; hd.parent = up; up.location = (0, LL1, 0); hd.location = (0, -LL2, 0); pan.append((lo, up, hd))
        for o, t in zip((lo, up, hd), r269.giros(math.radians(TOMA if i == 3 else PLEG))): o.rotation_euler = t          # el 3 en toma, los demas plegados
    for i, e in ((1, -1), (2, 1)): o = vacio(f'Enganche_{i}', .2); o.parent = root; o.location = (0, e*YT, 1.05)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr[0] if cr else None); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                          # chapas grandes o de muchos lados: un solo tono, sin sombras triangulares
        if (len(p.vertices) > 4 and p.area > .1) or p.area > 1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    uv = np.empty(len(det.data.loops)*2, np.float32); det.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; uv[:, 1] = tex.N-uv[:, 1]
    for R in (*tex.RECT.values(), tex.FIL, tex.LAR, tex.FAR):            # los rotulos y las rejillas a ras no llevan sombra: su fondo es el de la pintura
        for i in np.where((uv[:, 0] > R[0]) & (uv[:, 0] < R[0]+R[2]) & (uv[:, 1] > R[1]) & (uv[:, 1] < R[1]+R[3]))[0]: a[int(i)].color = (1, 1, 1, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))     # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', [(t, ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
        for k in range(4):
            fr = [[], [], []]
            for t in range(1, 122, 6): u = (t-1)/120; u = u*u*(3-2*u); [L.append((t, g)) for L, g in zip(fr, r269.giros(math.radians(PLEG+27*u)))]
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri, flush=True); return col
if __name__ == '__main__': r269.generar('Renfe_256', '256', SAL+'/', montar)
