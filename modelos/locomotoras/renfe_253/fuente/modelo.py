"""Renfe 253-094: geometria en tres niveles de detalle, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
La caja, el testero y los bogies son propios; el pantografo y la exportacion son los de la 269."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
def cargar(n, f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
r9 = cargar('modelo_269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); tex = cargar('texturas_253', AQUI+'/texturas.py'); r9.tex = tex
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, Casco, lamina, marco, UVR, rr, MAT = r9.P3, r9.oclusion, r9.roundpoly, r9.Casco, r9.lamina, r9.marco, r9.UVR, r9.rr, r9.MAT; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- ficha de Renfe; los 10,44 m entre pivotes estan rotulados en la propia locomotora
TOPES, PIV, EMP, RR, W = 18.90, 10.44, 2.60, .625, 2.977/2
# ---- cotas leidas en el alzado de la E 483, su gemela italiana (ver README)
XE, BOM, ZB, YC, ZA, ZP_ = 1.08, .03, 1.355, 6.10, 3.275, .955          # canto del testero, su bombeo, bajo del testero, fin de la cabina, canto alto y bajo del costado
PERF = tex.PERF; ARC = tex._s; CB = [(3.175, 7.868), (2.85, 8.09), (2.45, 8.30), (2.20, 8.40), (1.84, 8.497), (1.70, 8.505), (1.355, 8.505)]          # arista entre el chaflan y el costado: (z, y)
INI = [(7.77, 3.275), (7.80, 3.262), (7.825, 3.24), (7.848, 3.21)]
def arista(k):
    if k < 4: return INI[k]
    z = float(np.interp(PERF[k][1], [1.355, 1.70, 1.90, 3.535], [1.355, 1.70, 1.84, 3.175])); return float(np.interp(-z, [-a for a, _ in CB], [b for _, b in CB])), z
VENT = [(-7.865, 2.58), (-7.285, 2.58), (-7.285, 3.235), (-7.67, 3.235), (-7.865, 2.93)]; FILAS = (range(17), (0, 2, 4, 5, 7, 9, 11, 13, 15, 16), (0, 4, 5, 9, 13, 16)); VI, VF = 5, 9          # filas donde empieza y acaba el parabrisas
XV = (.05, .965)
def huecos(lv):
    n = (4, 2, 1)[lv]; r = lambda q: q if lv < 2 else 0
    H = {'cab': roundpoly(VENT, r(.09), n)}
    if lv < 2: H.update({'estribo': rr((-7.0, 1.07), (-6.50, 1.275), .045, n), 'uic': rr((-8.27, 1.095), (-7.94, 1.30), .008, 1), 'uic2': rr((-2.63, 1.09), (-2.46, 1.30), .02, 1), 'r1': rr((-6.375, 1.225), (-6.245, 3.255), .003, 1), 'r2': rr((-7.245, 1.225), (-7.115, 3.255), .003, 1)})
    return H
def filete(A, E, B, t, n):                                             # redondeo del quiebro A-E-B
    a, b = E+(A-E).normalized()*t, E+(B-E).normalized()*t; return [a*(1-u)**2+E*2*u*(1-u)+b*u*u for u in [i/n for i in range(n+1)]]
def anillo(k, lv):
    """contorno +X de la fila k, del centro al costado; k = -1 es el final del techo de la cabina. Devuelve puntos y nº de los que van al testero"""
    na = (4, 2, 1)[lv]; xs = [0, XV[0], .5, XV[1]] if lv < 2 else [0, XV[0], XV[1]]
    if k < 0: y, z, (yb, zb), xe, bz = YC, 3.79, (YC, ZA), 1.12, .02
    else: y, z = PERF[k]; yb, zb = arista(k); xe, bz = XE, .02 if k == 0 else .012 if k == 1 else 0
    f = lambda x: V((x, -(y-BOM*(x/xe)**2*(k > 0)), z+bz*(1-(x/xe)**2))); E, B = f(xe), V((W, -yb, zb)); p = [f(x) for x in xs]+filete(f(xe-.2), E, B, .055, na)
    if k <= 0: return p+[B]*(na+1), len(xs)+na//2
    y0, z0 = arista(max(0, k-1)); y1, z1 = arista(min(16, k+1)); T = V((0, -(y1-y0), z1-z0)).normalized(); d = V((0, -T.z, T.y)); return p+filete(E, B, B+d, .07*min(1, k/5), na), len(xs)+na//2
def yf(x, z): return float(np.interp(-z, [-p[1] for p in PERF], [p[0] for p in PERF]))-BOM*(x/XE)**2
def nf(x, z): d = .03; return V((2*BOM*x/XE**2, -1, (yf(x, z-d)-yf(x, z+d))/(2*d))).normalized()
def F(x, z, o=0.): return V((x, -yf(x, z), z))+nf(x, z)*o

def caja(lv):
    C = Casco(); H = huecos(lv); K = [-1]+list(FILAS[lv])
    for M in (I4, ROT):
        C.M = M
        for s in (1, -1):
            esp = lambda v: V((s*v[0], v[1], v[2])); ul = lambda y, z: tex.uv_lado(s*y, z, s < 0); R = [anillo(k, lv) for k in K]; nT = R[0][1]; G = [r for r, _ in R]; nc = len(G[0])
            fin = [g[-1] for g in G[1:]]; ext = [(0, ZP_), (0, ZA)]+[(p.y, p.z) for p in fin]+[(-8.79, ZB), (-8.82, ZB-.03), (-8.82, .83), (-8.78, .79), (-7.80, .79), (-7.755, .83), (-7.64, .90), (-7.46, .945), (-7.36, ZP_)]
            C.panel(ext, list(H.values()), lambda y, z: (s*W, y, z), (s, 0, 0), ul)
            # ---- normales de la malla del testero, el chaflan y el techo de la cabina
            def dif(L, i):
                a = i; b = i
                while a > 0 and (L[a]-L[i]).length < 1e-6: a -= 1
                while b < len(L)-1 and (L[b]-L[i]).length < 1e-6: b += 1
                return L[b]-L[a]
            N = []
            for r in range(len(G)):
                fila = []
                for c in range(nc):
                    n = dif(G[r], c).cross(dif([g[c] for g in G], r)); n = -n if n.dot(V((.3, -1, .6))) < 0 else n; n = n.normalized()
                    if c == 0: n.x = 0
                    if c == nc-1 and r > 1: n = n.lerp(V((1, 0, 0)), min(1, K[r]/5)).normalized()
                    fila.append(n)
                N.append(fila)
            aa_ = [[(p-g[nT]).length for p in g] for g in G]
            for r in range(len(G)-1):
                for c in range(nc-1):
                    if VI <= K[r] < VF and XV[0]-1e-6 <= G[r][c].x and G[r][c+1].x <= XV[1]+1e-6: continue          # hueco del parabrisas
                    ix = ((r, c), (r, c+1), (r+1, c+1), (r+1, c)); q = [G[a][b] for a, b in ix]
                    uv = [tex.uv_zona('blanco', p.y+10, s*(p.x+(p.z < 3.7)*(3.7-p.z))+2) for p in q] if r == 0 else [tex.uv_frente(s*G[a][b].x, ARC[K[a]]) for a, b in ix] if c < nT else [tex.uv_cham(aa_[a][b], ARC[K[a]]) for a, b in ix]
                    C.cara([esp(p) for p in q], [esp(N[a][b]) for a, b in ix], uv)
            C.cara([esp(p) for p in (V((0, -8.0, ZB)), G[-1][0], G[-1][nT], G[-1][-1], V((W, -8.0, ZB)))], [(0, 0, -1)]*5, [tex.sw('bastidor')]*5)          # panza del testero
            pt = [V((0, -YC, 3.0))]+G[0][:-1]+[V((W, -YC, 3.0))]; pt = [p for i, p in enumerate(pt) if i == 0 or (p-pt[i-1]).length > 1e-6]; C.cara([esp(p) for p in pt], [(0, 1, 0)]*len(pt), [tex.sw('blanco')]*len(pt))          # pared trasera de la cabina
            # ---- cubiertas inclinadas y techo entre cabinas
            for y0, y1, h in ((0, YJ, HM), (YJ, YC, HE)):
                q = [(CUX, -y0, CUZ), (CUX, -y1, CUZ), (CUX-h*PEN, -y1, CUZ+h), (CUX-h*PEN, -y0, CUZ+h)]; L = math.hypot(h, h*PEN); C.cara([esp(p) for p in q], [(s, 0, PEN)]*4, [tex.uv_cub(a, b) for a, b in ((y0, 0), (y1, 0), (y1, L), (y0, L))]); xt = CUX-h*PEN
                C.cara([esp(p) for p in ((0, -y0, CUZ+h), (0, -y1, CUZ+h), (xt, -y1, CUZ+h), (xt, -y0, CUZ+h))], [(0, 0, 1)]*4, [tex.uv_zona('techo', a+20, s*b+2) for a, b in ((y0, 0), (y1, 0), (y1, xt), (y0, xt))])
            C.cara([esp(p) for p in ((0, -YJ, CUZ+HE), (CUX-HE*PEN, -YJ, CUZ+HE), (CUX-HM*PEN, -YJ, CUZ+HM), (0, -YJ, CUZ+HM))], [(0, -1, 0)]*4, [tex.uv_zona('techo', s*a+2, b) for a, b in ((0, 0), (1.25, 0), (1.13, .2), (0, .2))])
            C.cara([esp(p) for p in ((W, 0, ZA), (W, -YC, ZA), (CUX, -YC, CUZ), (CUX, 0, CUZ))], [(s*.3, 0, 1)]*4, [tex.sw('gris')]*4)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o
CUX, CUZ, PEN, HE, HM, YJ = 1.45, 3.30, .20/.34, .34, .55, 2.07          # cubierta: arranque, pendiente, alturas de los tramos de extremo y central, y junta

# ================= CABINA Y TESTERO =================
def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); bv = lambda q: q if d1 else 0; e = 1 if P.M == I4 else 2; ZZ = [PERF[k][1] for k in FILAS[lv] if VI <= k <= VF]
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); FS = lambda x, z, o=0.: F(s*x, z, o); X = (s, 0, 0); fr = (0, -1, .4)
        # ---- parabrisas: un cristal por lado, con su junquillo
        xs = (XV[0], .5, XV[1]) if d2 else XV
        for z1, z0 in zip(ZZ, ZZ[1:]):
            for a, b in zip(xs, xs[1:]): lamina(G, [FS(a, z0, -.008), FS(b, z0, -.008), FS(b, z1, -.008), FS(a, z1, -.008)], '$cristal', fr)
            if d2:
                for x in XV: P.viga(FS(x, z0, .002), FS(x, z1, .002), .022, .022, fr, 'negro', 0)
        if d2:
            for z in (ZZ[0], ZZ[-1]): P.viga(FS(XV[0], z, .002), FS(.5, z, .002), .022, .022, fr, 'negro', 0); P.viga(FS(.5, z, .002), FS(XV[1], z, .002), .022, .022, fr, 'negro', 0)
        # ---- limpiaparabrisas aparcados junto al montante, y sus motores
        if d2:
            a = V(FS(.55, 2.475, .02)); b = FS(.10, 2.95, .065); P.lathe(FS(.55, 2.475, -.005), nf(s*.55, 2.475), [(.030, 0), (.026, .05), (0, .055)], 10, 'negro')
            for o in (-.018, .018): P.tube([a+V((s*o, 0, .02)), b+V((s*o*.4, 0, 0))], .008, 5, 'negro')
            P.tube([FS(.085, 2.70, .03), FS(.10, 2.95, .035), FS(.115, 3.30, .03)], .011, 5, 'goma'); P.cyl(b, FS(.10, 2.95, .03), .012, 6, 'negro')
            q = [FS(.68, 2.555, 0), FS(.68, 2.555, .045), FS(.99, 2.555, .045), FS(.99, 2.555, 0)]; P.tube(q, .011, 6, 'negro', bend=.03, seg=2); P.box(V((s*.27-.045, -yf(.27, 2.42)-.065, 2.37)), V((s*.27+.045, -yf(.27, 2.42)+.02, 2.47)), 'negro', .008)
            P.tube([FS(.47, 1.88, -.005), FS(.47, 1.88, .05), FS(.47, 1.72, .05), FS(.47, 1.72, -.005)], .009, 6, 'blanco', bend=.02, seg=2)          # asas del testero
            R = [anillo(k, 0) for k in (11, 12, 13)]; pa = [V((s*r[n+1].x, r[n+1].y, r[n+1].z)) for r, n in R]; n_ = V((s*.55, -.8, .15)).normalized(); P.tube([pa[0]-n_*.01, pa[0]+n_*.055, pa[2]+n_*.055, pa[2]-n_*.01], .013, 7, 'blanco', bend=.03, seg=2)
            m = []                                                      # pasamanos largo sobre el chaflan
            for k in (10, 12, 14, 16): r, n = anillo(k, 0); a, b = r[n+2], r[n+3]; q = a.lerp(b, .42); m.append(V((s*q.x, q.y, q.z)))
            n_ = V((s*.78, -.62, .1)).normalized(); P.tube([m[0]-n_*.01, m[0]+n_*.045]+[q+n_*.045 for q in m[1:]]+[V((m[3].x, m[3].y, ZB))+n_*.045], .012, 7, 'blanco', bend=.02, seg=2)
            P.cyl(m[2]-n_*.01, m[2]+n_*.045, .010, 6, 'blanco')
        # ---- faros: cristal con su marco, foco blanco y piloto rojo detras
        q = [FS(.53, 1.405, .006), FS(1.045, 1.405, .006), FS(1.045, 1.69, .006), FS(.53, 1.69, .006)]; q = q if s > 0 else [q[1], q[0], q[3], q[2]]; lamina(P, q, '#uv', (0, -1, 0), UVR(tex.FAR))
        n_ = nf(s*.88, 1.545); P.lathe(FS(.88, 1.548, .004), n_, [(.092, 0), (.092, .010), (.080, .014), (.05, .006), (0, .004)], 20, 'optica'); P.lathe(FS(.88, 1.548, .010), n_, [(.070, 0), (.045, .010), (0, .014)], 16, '$faro')
        if d2: P.lathe(FS(.68, 1.548, .004), n_, [(.032, 0), (.028, .008), (0, .011)], 12, 'optroja')
        n_ = nf(s*.115, 3.545); P.lathe(FS(.115, 3.545, -.002), n_, [(.105, 0), (.105, .012), (.090, .016), (.06, .008), (0, .004)], 20, 'optica'); P.lathe(FS(.115, 3.545, .010), n_, [(.080, 0), (.05, .012), (0, .016)], 16, '$faro')
        # ---- ventanilla, puerta, numero de cabina y camara de retrovision
        marco(P, H['cab'], S, -.022, .018, -.05, .012, 'negro'); lamina(G, [S(a, b, -.018) for a, b in H['cab']], '$cristal', X)
        q = [S(-7.42, tex.FRANJA[0]+.004, .002), S(-7.285, tex.FRANJA[0]+.004, .002), S(-7.285, tex.FRANJA[1]-.004, .002), S(-7.42, tex.FRANJA[1]-.004, .002)]; q = q if s > 0 else [q[1], q[0], q[3], q[2]]; lamina(P, q, '#uv', X, UVR(tex.CIF[str(e)]))
        P.lathe(S(-6.18, 2.91, -.01), X, [(.080, 0), (.080, .05), (.070, .085), (.03, .095), (0, .095)], 16, 'blanco')
        if d2:
            P.box(S(-6.245, 2.875, .02), S(-6.18, 2.945, .10), 'blanco', .01)
            for z in (2.33, 1.80):                                       # cerradura y manilla
                P.prism(roundpoly([(-7.055, z-.12), (-7.0, z-.12), (-7.0, z+.08), (-7.055, z+.08)], .025, 3), 'x', s*(W-.002), s*(W+.010), 'acero'); P.cyl(S(-7.028, z+.03, 0), S(-7.028, z+.03, .05), .014, 8, 'acero'); P.box(S(-7.04, z+.018, .035), S(-6.86, z+.042, .052), 'acero', .004)
            for y in (-6.31, -7.18):                                    # canal rehundido con el pasamanos de acero
                a, b, c, d = y-.065, y+.065, 1.225, 3.255
                for q, o in (([S(a, c, -.045), S(b, c, -.045), S(b, d, -.045), S(a, d, -.045)], X), ([S(a, c, 0), S(a, c, -.045), S(a, d, -.045), S(a, d, 0)], (0, 1, 0)), ([S(b, c, 0), S(b, c, -.045), S(b, d, -.045), S(b, d, 0)], (0, -1, 0))): lamina(P, q, 'blanco', o)
                P.cyl(S(y, 1.25, -.005), S(y, 3.20, -.005), .017, 10, 'pulido'); P.box(S(y-.055, 1.225, -.045), S(y+.055, 1.255, .012), 'inox', .004); P.box(S(y-.05, 3.185, -.045), S(y+.05, 3.25, .012), 'inox', .004)
                if d1: [P.bolt(S(y+k, 3.23, .012), X, .010, 'acero') for k in (-.03, .03)]
            for k, col in (('estribo', 'negro'), ('uic', 'bastidor')):
                q = H[k]; (a, c), (b, d) = (min(p[0] for p in q), min(p[1] for p in q)), (max(p[0] for p in q), max(p[1] for p in q)); marco(P, q, S, -.006, .012, -.11, .006, 'gris'); lamina(P, [S(a, c, -.10), S(b, c, -.10), S(b, d, -.10), S(a, d, -.10)], col, X)
            P.box(S(-6.97, 1.085, -.10), S(-6.53, 1.115, .025), 'acero', .006)
        # ---- enchufe de mando multiple: tapa redonda con su brida
        if d2: P.lathe(S(-8.105, 1.20, -.10), X, [(.078, 0), (.078, .05), (.068, .062), (0, .066)], 16, 'cofre'); P.box(S(-8.19, 1.188, -.05), S(-8.04, 1.212, -.02), 'acero', .003); [P.bolt(S(-8.105+a, 1.20+b, -.10), X, .010, 'acero') for a in (-.065, .065) for b in (-.065, .065)] if d1 else None
        # ---- estribo colgado delante del bogie y arenero visto por fuera
        if d2:
            for y in (-6.47, -6.98): P.box((s*1.405, y-.018, .50), (s*1.44, y+.018, .97), 'bastidor', .003); P.box((s*1.36, y-.03, .93), (s*1.475, y+.03, .965), 'bastidor', 0)
            for z in (.50, .79): P.box((s*1.35, -6.98, z), (s*1.48, -6.47, z+.024), 'bastidor', .003)
        # ---- escalon de cabeza: chapa estriada, montantes y dos peldaños
        a, b = s*.50, s*(W-.005); P.box((min(a, b), -9.26, 1.31), (max(a, b), -8.80, 1.352), 'negro', bv(.006)); lamina(P, [(min(a, b)+.01, -9.25, 1.3535), (max(a, b)-.01, -9.25, 1.3535), (max(a, b)-.01, -9.03, 1.3535), (min(a, b)+.01, -9.03, 1.3535)], '#uv', (0, 0, 1), UVR(tex.EST))
        for x in (1.20, 1.462): P.prism([(-8.80, 1.32), (-9.15, 1.32), (-9.17, 1.22), (-9.17, .505), (-9.135, .505), (-9.135, 1.18), (-8.85, 1.22)] if d2 else [(-8.80, 1.32), (-9.17, 1.32), (-9.17, .505), (-9.12, .505), (-9.12, 1.2)], 'x', s*x-.012, s*x+.012, 'bastidor')
        for z in (.905, .52): P.box((s*1.20, -9.16, z), (s*1.462, -8.82, z+.065), 'bastidor', bv(.005)); lamina(P, [(s*1.21, -9.15, z+.0665), (s*1.452, -9.15, z+.0665), (s*1.452, -8.83, z+.0665), (s*1.21, -8.83, z+.0665)], '#uv', (0, 0, 1), UVR(tex.EST))
        P.box((s*1.44, -8.86, .505), (s*1.475, -8.80, 1.32), 'bastidor', 0)
        # ---- topes de placa rectangular
        x = s*.875; z = 1.045; P.box((x-.20, -8.90, z-.17), (x+.20, -8.80, z+.17), 'bastidor', bv(.01)); P.cyl((x, -8.86, z), (x, -9.17, z), .135, 18, 'bastidor', bev=bv(.01)); P.cyl((x, -9.15, z), (x, -9.42, z), .110, 16, 'acero')
        if d2: P.lathe((x, -9.16, z), (0, -1, 0), [(.120, 0), (.140, .006), (.140, .055), (.120, .062)], 18, 'bastidor', False)
        q = roundpoly([(-.31, -.165), (.31, -.165), (.31, .17), (-.31, .17)], .05 if d2 else 0, (4, 2, 1)[lv]); P.loft([[V((x+a*k, y, z+b*k)) for a, b in q] for y, k in ((-9.40, 1.), (-9.425, 1.), (-9.44, .96), (-9.449, .60), (-9.45, .02))], 'negro')
        if d2:
            P.tube([(s*.66, -8.92, .86), (s*.66, -9.12, .80), (s*1.06, -9.12, .80), (s*1.06, -8.92, .86)], .014, 7, 'amarillo', bend=.04)          # asidero del enganchador
            for x_, c in ((.30, 'cable'), (.44, 'cable'), (.60, 'azul')):          # mangas de aire
                x_ *= s; P.box((x_-.03, -8.98, .93), (x_+.03, -8.80, 1.01), 'hierro', .008); P.box((x_-.012, -8.97, 1.0), (x_+.012, -8.90, 1.09), 'rojo' if c == 'cable' else c, .003); P.tube([(x_, -8.96, .97), (x_, -9.10, .92), (x_-.02*s, -9.12, .66), (x_-.08*s, -9.06, .55), (x_-.14*s, -8.94, .62), (x_-.14*s, -8.86, .78)], .024, 8, 'goma', bend=.12)
            P.tube([(s*.92, -8.84, 1.27), (s*.74, -9.02, 1.24), (s*.56, -9.04, .90), (s*.44, -8.86, .82)], .022, 8, 'cable', bend=.12)
            P.box((s*.60-.09, -8.90, 1.13), (s*.60+.09, -8.80, 1.29), 'cofre', .012)
        # ---- bocina, antena y chaflan negro bajo el testero
        if d2:
            x = s*.62; P.lathe((x, -7.22, 3.835), (0, -1, 0), [(.018, 0), (.022, .15), (.035, .30), (.075, .42), (.080, .43)], 12, 'acero', True); P.box((x-.05, -7.27, 3.76), (x+.05, -7.21, 3.86), 'cofre', .006); P.lathe((s*.42, -7.45, 3.75), (0, 0, 1), [(.045, 0), (.04, .06), (.02, .10), (0, .105)], 10, 'blanco')
    if d2: P.tube([F(-.32, 2.555, 0), F(-.32, 2.555, .045), F(0, 2.555, .047), F(.32, 2.555, .045), F(.32, 2.555, 0)], .011, 6, 'negro', bend=.03, seg=2)
    # ---- traviesa de cabeza, gancho, husillo y caja azul
    P.box((-1.46, -8.82, .80), (1.46, -8.60, ZB-.005), 'bastidor', bv(.01)); P.box((-.36, -8.90, .84), (.36, -8.80, 1.28), 'negro', bv(.01)); P.box((-.19, -9.10, 1.255), (.19, -8.86, 1.345), 'azul', bv(.008)); P.box((-.50, -9.02, 1.30), (.50, -8.70, 1.354), 'negro', 0)
    P.box((-.06, -9.06, .99), (.06, -8.75, 1.10), 'hierro', bv(.012)); P.tube([(0, -9.03, 1.06), (0, -9.17, 1.10), (0, -9.24, 1.05), (0, -9.24, .97), (0, -9.17, .95)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.07, .07): P.box((x-.011, -9.07, .74), (x+.011, -9.0, 1.05), 'hierro', .005)
        P.cyl((-.10, -9.035, .75), (.10, -9.035, .75), .022, 8, 'hierro'); P.cyl((0, -9.035, .84), (0, -9.035, .48), .018, 8, 'acero'); P.cyl((-.10, -9.035, .61), (.10, -9.035, .61), .020, 8, 'hierro'); P.tube([(-.06, -9.035, .57), (-.065, -9.035, .43), (0, -9.035, .39), (.065, -9.035, .43), (.06, -9.035, .57)], .018, 7, 'hierro', bend=.05, seg=3)
    # ---- quitanieves: hoja concava que se abre hacia atras por los lados
    n = (12, 8, 4)[lv]; R = []
    for i in range(-n, n+1):
        u = i/n; a = abs(u); x = 1.40*(u if a < .001 else math.copysign(1-(1-a)**1.25, u)); g = a**2.4; zt = .52+.14*g-.06*max(0, a-.85)/.15; zb = .165+.02*a+.20*max(0, (a-.62)/.38)**2; y0 = -9.0+.93*g; R.append([V((x, y0-.015*(1-g), zt)), V((x*.99, y0+.055*(1-g), zt*.62+zb*.38)), V((x*.985, y0+.02*(1-g), zt*.25+zb*.75)), V((x*.98, y0-.085*(1-g*.5), zb)), V((x*.98, y0-.070*(1-g*.5), zb)), V((x*.985, y0+.04*(1-g), zt*.25+zb*.75)), V((x*.99, y0+.075*(1-g), zt*.62+zb*.38)), V((x, y0+.008, zt))])
    P.loft(R, 'faldon')
    for x in (-.95, -.35, .35, .95): P.viga((x, -8.86, .42), (x, -8.62, .82), .10, .03, (1, 0, 0), 'bastidor')
    # ---- climatizador del techo de la cabina
    q = lambda k, z: [V((x*(1-.0), y, z)) for x, y in ((-.86+.22*k, -7.08+.05*k), (-.70+.10*k, -7.16+.05*k), (.70-.10*k, -7.16+.05*k), (.86-.22*k, -7.08+.05*k), (.86-.22*k, -6.22-.03*k), (-.86+.22*k, -6.22-.03*k))]; a, b = q(0, 3.75), q(1, 4.02); P.loft([a, b], 'clima')
    ce = lambda q, n_, k=.94: [sum(q, V())/4+(p-sum(q, V())/4)*k+V(n_).normalized()*.004 for p in q]
    for i, j, n_ in ((1, 2, (0, -1, .2)), (3, 4, (1, 0, .8)), (5, 0, (-1, 0, .8))): lamina(P, ce([a[i], a[j], b[j], b[i]], n_), '#uv', n_, UVR(tex.AIRE))
    lamina(P, ce([b[0].lerp(b[5], .0), b[3], b[4], b[5]], (0, 0, 1), .97), '#uv', (0, 0, 1), [tex.uv_zona('techo', x*2+3, y*2+1) for x, y in ((0, 0), (.8, 0), (.8, .5), (0, .5))])
    if d2:
        for x in (-.55, .55): P.box((x-.03, -7.15, 4.0), (x+.03, -7.09, 4.045), 'negro', 0); P.box((x-.03, -6.30, 4.0), (x+.03, -6.24, 4.045), 'negro', 0)
        P.tube([(-.2, -7.14, 3.92), (-.02, -7.19, 3.87), (.12, -7.19, 3.85), (.12, -7.12, 3.80)], .016, 6, 'acero', bend=.04)
    # ---- interior de cabina
    if d2:
        for s in (1, -1):
            hue = H['cab']; ext = [(-8.02, 1.55), (-7.10, 1.55), (-7.10, 3.24), (-7.74, 3.24), (-8.02, 2.88)]; pts = ext+hue
            for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in (ext, hue)]): lamina(P, [(s*(W-.05), *pts[i]) for i in t], 'interior', (-s, 0, 0))
        P.box((-1.02, -8.62, 1.55), (1.02, -8.10, 2.42), 'mesa', .03); P.prism([(-8.60, 2.42), (-8.18, 2.42), (-8.42, 2.60), (-8.58, 2.60)], 'x', -.95, .95, 'mesa'); lamina(P, [(-1.0, -7.95, 3.66), (1.0, -7.95, 3.66), (1.0, -6.3, 3.70), (-1.0, -6.3, 3.70)], 'interior', (0, 0, -1))
        for x in (-.35, 0, .35): lamina(P, [(x-.14, -8.225, 2.455), (x+.14, -8.225, 2.455), (x+.14, -8.38, 2.575), (x-.14, -8.38, 2.575)], 'cable', (0, 1, .8))
        for x in (0, -.80): P.box((x-.24, -7.78, 1.98), (x+.24, -7.32, 2.10), 'asiento', .03); P.box((x-.23, -7.40, 2.08), (x+.23, -7.28, 2.78), 'asiento', .03); P.cyl((x, -7.55, 1.56), (x, -7.55, 1.99), .05, 8, 'negro')
    lamina(P, [(-.98, -8.72, 1.56), (.98, -8.72, 1.56), (1.42, -8.25, 1.56), (1.42, -6.45, 1.56), (-1.42, -6.45, 1.56), (-1.42, -8.25, 1.56)], 'mesa', (0, 0, 1)); lamina(P, [(-1.43, -6.46, 1.55), (1.43, -6.46, 1.55), (1.43, -6.46, 3.27), (1.10, -6.46, 3.72), (-1.10, -6.46, 3.72), (-1.43, -6.46, 3.27)], 'interior', (0, -1, 0))

# ================= TECHO Y BAJOS =================
def aisl(P, x, y, h, r=.08, z0=3.64, n=5): r9.aislador(P, x, y, h, r, z0+.03, n)
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; HL = math.hypot(HE, HE*PEN); un = V((-PEN, 0, 1)).normalized()
    for M in (I4, ROT):
        P.M = M
        for s in (1, -1):
            C_ = lambda y, v, o=0.: V((s*(CUX+un.x*v+un.z*o), -y, CUZ+un.z*v-un.x*o)); X = (s, 0, PEN); N_ = V(X).normalized()
            if d1:                                                      # laminas verticales de las rejillas y sus marcos
                for a0, a1 in ((3.45, 4.665), (4.755, 5.905)):
                    n = 31; da = (a1-a0)/n
                    for i in range(n): y = a0+da*i; lamina(P, [C_(y, .095, .004), C_(y, .345, .004), C_(y+da*.62, .345, .018), C_(y+da*.62, .095, .018)], 'cubierta', X)
            if d2:
                for a0, a1 in ((3.45, 4.665), (4.755, 5.905)):
                    for v in (.082, .358): P.viga(C_(a0-.03, v, .008), C_(a1+.03, v, .008), .026, .026, N_, 'cubierta', 0)
                    for y in (a0-.018, a1+.018): P.viga(C_(y, .095, .007), C_(y, .345, .007), .036, .024, N_, 'cubierta', 0)
                P.viga(C_(YJ-.012, .01, .003), C_(YJ-.012, .63, .003), .02, .014, N_, 'cubierta', 0)
                for y in (2.6, 5.98): P.prism([(-y-.05, 3.63), (-y+.05, 3.63), (-y+.03, 3.70), (-y-.03, 3.70)], 'x', s*1.18-.012, s*1.18+.012, 'cubierta')          # cancamos
                q = huecos(lv)['uic2']; S = lambda y, z, o=0.: V((s*(W+o), y, z)); marco(P, q, S, -.006, .012, -.11, .006, 'gris'); lamina(P, [S(-2.63, 1.09, -.10), S(-2.46, 1.09, -.10), S(-2.46, 1.30, -.10), S(-2.63, 1.30, -.10)], 'bastidor', (s, 0, 0)); P.box(S(-2.60, 1.13, -.10), S(-2.49, 1.25, -.03), 'cofre', .01); P.box(S(-2.61, 1.18, -.04), S(-2.48, 1.20, -.015), 'acero', .003)
            P.box((s*(W-.10), -7.40, ZP_-.005), (s*(W-.004), 0, ZP_+.02), 'bastidor', 0)
        # ---- escalon del techo entre la cabina y la cubierta, y equipo del extremo
        P.box((-1.20, -6.09, 3.62), (1.20, -6.03, 3.72), 'negro', 0); P.box((-1.0, -5.95, 3.63), (-.55, -5.55, 3.72), 'cofre', bv(.01))
        for x in (-.52, .52): [P.box((x-.10, y-.10, 3.64), (x+.10, y+.10, 3.685), 'cofre', bv(.008)) for y in (YP-.47, YP+1.02)]
        # ---- alta tension: del pantografo a la barra
        for y in (-3.05, -1.55): aisl(P, -.72, y, .22 if y < -2.07 else .13, .055, 3.64 if y < -2.07 else 3.85, 4)
        P.tube([(-.72, -3.55, 3.86), (-.72, -3.05, 3.87), (-.72, -2.35, 3.87), (-.72, -2.05, 3.99), (-.72, 0, 3.99)], .017, 7, 'oxido', bend=.05); P.tube([(-.52, -3.58, 3.88), (-.62, -3.60, 3.92), (-.72, -3.52, 3.87)], .012, 6, 'cable', bend=.03)
        aisl(P, .55, -1.15, .34, .095, 3.85, 6); P.box((.47, -1.23, 4.19), (.63, -1.07, 4.215), 'acero', 0)          # pararrayos y disyuntor
        if d2: P.tube([(.55, -1.15, 4.22), (.2, -1.10, 4.20), (-.4, -.9, 4.12), (-.72, -.9, 4.0)], .012, 6, 'cable', bend=.10)
    P.M = I4; aisl(P, -.72, 0, .13, .055, 3.85, 4)
    P.box((.15, -.60, 3.84), (.95, .60, 3.93), 'cofre', bv(.012)); P.cyl((.55, -.42, 4.02), (.55, .42, 4.02), .085, 14, 'aislador', bev=bv(.02)); [P.box((.47, y-.04, 3.92), (.63, y+.04, 4.09), 'acero', bv(.006)) for y in (-.44, .44)]
    P.box((-.45, -.75, 3.84), (0, -.15, 3.90), 'cofre', bv(.01)); P.box((-.45, .25, 3.84), (.0, 1.1, 3.89), 'cofre', bv(.01))
    # ---- bajos: el bastidor y los equipos entre bogies, vistos igual desde los dos costados
    P.box((-1.44, -8.62, 1.0), (1.44, 8.62, 1.06), 'negro', 0)
    for M in (I4, ROT):
        P.M = M; f = lambda x, a, b, z0, z1, x0=.70, c='cofre', bb=.010: P.box((-x, a, z0), (-x0, b, z1), c, bv(bb))          # orden visto desde el costado -X, de +Y a -Y
        f(1.36, .76, 2.07, .44, .97); lamina(P, [(-1.363, 2.04, .47), (-1.363, .79, .47), (-1.363, .79, .93), (-1.363, 2.04, .93)], '#uv', (-1, 0, 0), UVR(tex.REJ)); f(1.30, 2.12, 2.50, .52, .97); f(1.20, -.15, 1.37, .24, .70, .1, 'bastidor'); f(1.38, -2.95, -1.80, .52, .97); f(1.20, -2.75, -1.95, .34, .56, .7, 'bastidor')
        if d2:
            P.box((-1.385, .98, .66), (-1.36, 1.16, .90), 'cofre', .004); P.box((-1.392, 1.03, .72), (-1.38, 1.11, .84), 'rojo', 0); P.box((-1.395, -2.42, .62), (-1.378, -2.34, .82), 'acero', .003)
            P.cyl((-1.02, -.30, .74), (-1.02, -1.05, .74), .15, 16, 'bastidor', bev=bv(.02)); P.cyl((-1.02, -1.05, .74), (-1.02, -1.20, .74), .11, 14, 'hierro'); P.cyl((-1.22, -.55, .50), (-1.22, -1.02, .50), .085, 14, 'bastidor', bev=bv(.015)); P.tube([(-1.15, -.24, .86), (-1.24, -.40, .66), (-1.24, -.52, .50)], .035, 8, 'bastidor', bend=.06)
            for y in (-.45, -.60, -.75, -.90): P.lathe((-1.02, y, .74), (0, -1, 0), [(.15, 0), (.175, .008), (.175, .022), (.15, .03)], 16, 'bastidor', False)
            P.tube([(-1.33, 2.55, .95), (-1.33, 2.58, .60), (-1.28, 2.82, .50), (-1.24, 3.30, .56)], .016, 6, 'cable', bend=.10); P.tube([(-1.30, -3.0, .90), (-1.34, -3.05, .62), (-1.28, -3.25, .52)], .016, 6, 'cable', bend=.08)
    P.M = I4; P.box((-.66, -1.75, .30), (.66, 1.75, 1.02), 'negro', bv(.02))
    if d1:
        for s in (1, -1): P.tube([(s*1.30, -3.6, .93), (s*1.30, 0, .93), (s*1.30, 3.6, .93)], .014, 5, 'cable')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bastidor'; h = EMP/2; bv = lambda q: q if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        # larguero: baja en el centro y sube sobre las cajas de grasa
        P.prism([(-1.98, .90), (-.92, .88), (-.50, .79), (-.40, .60), (.40, .60), (.50, .79), (.92, .88), (1.98, .90), (1.98, 1.02), (-1.98, 1.02)], 'x', s*1.0, s*1.17, B, bv(.010))
        P.box((s*1.0, -.40, .43), (s*1.22, .40, .56), B, bv(.01))
        for y in (-.22, .22):                                           # suspension secundaria, medio tapada por el faldon
            if d1: P.coil((s*1.12, y, .60), (s*1.12, y, .98), .115, .024, 5, 'muelle', seg=11, n=5)
            elif d2: P.cyl((s*1.12, y, .56), (s*1.12, y, .98), .13, 10, 'muelle')
        for y in (-h, h):
            e = 1 if y > 0 else -1
            # caja de grasa: cuerpo triangular con apoyo para un muelle a cada lado y biela hacia el centro
            P.prism([(y-.40, .66), (y-.28, .56), (y-.14, .40), (y+.14, .40), (y+.28, .56), (y+.40, .66), (y+.38, .70), (y+.17, .72), (y+.12, .80), (y-.12, .80), (y-.17, .72), (y-.38, .70)], 'x', s*1.02, s*1.20, B, bv(.010))
            P.lathe((s*1.20, y, RR), X, [(.160, 0), (.160, .04), (.135, .050), (.130, .085), (.110, .095), (0, .100)] if d2 else [(.15, 0), (.13, .09), (0, .1)], 20, 'cofre')
            if d1:
                for k in range(6): a = k*pi/3+pi/6; P.bolt((s*1.24, y+.148*cos(a), RR+.148*sin(a)), X, .013, 'acero')
                P.box((s*1.299, y-.075, RR-.008), (s*1.303, y+.075, RR+.008), 'blanco', 0); P.box((s*1.299, y-.008, RR-.075), (s*1.303, y+.008, RR+.075), 'blanco', 0)
            for k in (-.29, .29):
                f = lambda z: V((s*1.10, y+k, z))
                if d1: P.coil(f(.70), f(.895), .098, .021, 3.4, 'muelle', seg=11, n=5); P.cyl(f(.70), f(.89), .060, 10, 'negro')
                elif d2: P.cyl(f(.70), f(.89), .110, 10, 'muelle')
            P.viga((s*1.10, y-e*.16, .60), (s*1.10, y-e*.76, .62), .13, .09, X, B, bv(.01))
            if d2:
                P.cyl((s*1.02, y-e*.76, .62), (s*1.19, y-e*.76, .62), .075, 14, 'hierro'); P.cyl((s*1.29, y+e*.02, .83), (s*1.29, y+e*.02, .98), .030, 8, 'acero'); P.cyl((s*1.29, y+e*.02, .68), (s*1.29, y+e*.02, .86), .045, 10, B)          # amortiguador primario
                P.tube([(s*1.26, y-e*.11, .55), (s*1.32, y-e*.22, .47), (s*1.34, y-e*.40, .56), (s*1.32, y-e*.46, .74), (s*1.26, y-e*.46, .95)], .017, 7, 'amarillo' if e < 0 else 'cable', bend=.10, seg=3)          # retorno de corriente
                for z in (.66, .78): P.box((s*.80, min(y+e*(RR+.03), y+e*(RR+.10)), z), (s*1.0, max(y+e*(RR+.03), y+e*(RR+.10)), z+.05), B, 0)
        # amortiguador contra el lazo, horizontal, y amortiguador vertical
        P.cyl((s*1.345, -.44, .690), (s*1.345, -.72, .698), .062, 14, B); P.cyl((s*1.345, -.70, .697), (s*1.345, -.94, .704), .055, 14, 'cofre')
        if d2:
            P.box((s*1.30, -.45, .665), (s*1.39, -.33, .715), 'hierro', .006); P.cyl((s*1.345, -.92, .703), (s*1.345, -1.03, .706), .025, 8, 'acero'); P.box((s*1.18, -1.03, .64), (s*1.39, -.97, .78), B, .006); P.box((s*1.18, -.38, .60), (s*1.39, -.31, .80), B, .006)
            P.cyl((s*1.30, -.21, .52), (s*1.30, -.21, .70), .038, 12, B); P.cyl((s*1.30, -.21, .68), (s*1.30, -.21, .93), .050, 12, B); P.box((s*1.15, -.29, .46), (s*1.35, -.13, .54), B, .006)
            P.prism([(-1.03, .50), (-.10, .58), (-.10, .42), (.15, .42), (.15, .33), (-.28, .33), (-.30, .41), (-.88, .41), (-.90, .33), (-1.02, .33)], 'x', s*.99, s*1.015, B)          # chapa baja entre las ruedas
        # arenero delante de cada rueda exterior y tubos de arena
        P.box((s*.92, -2.16, .15), (s*1.08, -1.99, .86), B, bv(.012)); P.prism([(-2.22, .86), (-1.93, .86), (-1.97, .70), (-2.18, .70)], 'x', s*.90, s*1.12, B, 0)
        if d2:
            P.tube([(s*1.0, -2.0, .24), (s*.86, -1.96, .20), (s*.76, -1.86, .09)], .022, 7, 'acero', bend=.04); P.tube([(s*1.0, 2.0, .78), (s*.92, 2.06, .40), (s*.76, 1.90, .10)], .022, 7, 'acero', bend=.08); P.box((s*.95, 1.92, .74), (s*1.12, 2.10, .92), B, .008); P.box((s*.84, -2.17, .12), (s*1.11, -1.98, .18), B, 0)
        if d1: P.tube([(s*1.185, -1.9, .955), (s*1.185, 0, .93), (s*1.185, 1.9, .955)], .012, 5, 'cable')
    # travesaños, un motor por eje y las barras de traccion bajas
    P.box((-1.02, -.32, .56), (1.02, .32, .95), B, bv(.02))
    for y in (-1.93, 1.93): P.box((-1.02, y-.05, .90), (1.02, y+.05, 1.01), B, 0)
    for e in (1, -1):
        P.cyl((-.42, e*.72, .60), (.56, e*.72, .60), .33, (22, 16, 8)[lv], 'negro', bev=bv(.03)); P.cyl((-.62, e*h, RR), (-.40, e*h, RR), .40, (22, 14, 8)[lv], 'cofre', bev=bv(.03)); P.box((-.60, min(e*.55, e*h), .36), (-.42, max(e*.55, e*h), .88), 'cofre', bv(.03))
    for x in (-.30, .30) if d2 else (): P.cyl((x, -.30, .30), (x, 1.75, .42), .045, 10, B)
def eje(P):
    """rueda monobloque con discos de freno a los dos lados del velo"""
    lv = P.lv; p = [(.10, .72), (.10, .92), (.19, .92), (.22, .895), (.30, .888), (.305, .915), (.535, .915), (.545, .893), (.6225, .893), (.625, .834), (.6285, .80), (.638, .782), (.6535, .772), (.6535, .757), (.640, .747), (.55, .747), (.545, .725), (.305, .725), (.30, .75), (.17, .72)]
    for s in (1, -1):
        if lv < 2:
            k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+9*n:k+14*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (.6225, .893), (.628, .80), (.6535, .757), (0, .747)], 40, 'rueda', False)
        P.cyl((s*.90, 0, 0), (s*1.06, 0, 0), .085, 12, 'acero')
        if lv == 0:
            for k in range(12): a = k*pi/6+.13; P.lathe((s*.914, .475*cos(a), .475*sin(a)), (s, 0, 0), [(.019, 0), (.019, .006), (.009, .006), (.009, .003), (0, .003)], 8, 'hierro')
    P.cyl((-.76, 0, 0), (.76, 0, 0), .095, 14, 'polvo')

# ================= MONTAJE =================
YP, DZP = -4.62, .07; r9.L2, r9.YH = 1.80, .30                          # pivote del pantografo, altura extra sobre el de la 269 y brazo superior mas corto
ZP = r9.ZP+DZP
def pbase(P): M = P.M; P.M = M @ Matrix.Translation((0, YP-r9.YPB, DZP)); r9.pbase(P); P.M = M
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return r9.objeto(P, n)
    root = vacio('Renfe_253', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = r9.objeto(P, 'Detalles'); cr = r9.objeto(G, 'Cristales')
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -PIV/2, RR); b2.location = (0, PIV/2, RR); b2.rotation_euler = (0, 0, pi)
    for o in (cj, det, cr, b1, b2): o.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-1, 1, 1, -1)): e.parent = b; e.location = (0, y*EMP/2, 0)
    pan = []; base = [pieza(f, f'Panto_1_{n}') for f, n in ((pbase, 'base'), (r9.plow, 'brazo_inferior'), (r9.pup, 'brazo_superior'), (r9.phead, 'mesilla'))]
    for i in (1, 2):
        r = vacio(f'Pantografo_{i}'); r.parent = root; q = base if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in base]
        if i == 2: r.rotation_euler = (0, 0, pi)
        a, lo, up, hd = q; a.parent = lo.parent = r; up.parent = lo; hd.parent = up; lo.location = (0, YP, ZP); up.location = (0, r9.L1, 0); hd.location = (0, -r9.L2, 0); pan.append((lo, up, hd))
        for o, g in zip((lo, up, hd), r9.giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                         # chapas grandes: un solo tono, sin sombras triangulares
        if len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): r9.pista(e, 'Ruedas_avance', [(t, ((1 if i < 2 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
        for k in (0, 1):
            fr = [[], [], []]
            for t in range(1, 122, 6):
                u = (t-1)/120; u = u*u*(3-2*u); [L.append((t, g)) for L, g in zip(fr, r9.giros(math.radians(3+27*u)))]
            for o, L in zip(pan[k], fr): r9.pista(o, f'Pantografo_{k+1}_subir', L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col
if __name__ == '__main__': r9.generar('Renfe_253', '253', SAL+'/', montar)
