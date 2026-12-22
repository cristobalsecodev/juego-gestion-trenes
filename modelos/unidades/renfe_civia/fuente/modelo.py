"""Civia 465-206: sus cinco coches (A1, A4, A3, A5 y A2), cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en A1 y A2), Z = 0 en la cabeza del carril. Izquierda del tren = +X.
Es un tren articulado: entre dos coches hay un solo bogie, que pertenece al coche de delante (ver docs/contrato_modelos.md)."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # se carga antes que la 440 para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440); r269 = r440.r269
from mathutils import Vector as V, Matrix                              # de la 440 y la 269: constructor, junquillos, rotulos, normales, oclusion, pistas y pantografo
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, rotulo, pista = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.rotulo, r440.pista
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix(); UVR = lambda R: [tex.uv_rect(R, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
assert r269.tex is tex

# ---- cotas publicadas: anchura 2,940, altura 4,265, rueda de 890 mm, puertas de 1,3 m de paso, y 22,40 y 17,75 m por coche (deducidos de los largos de las series)
W, LEXT, LINT, ALTM, RR, ZE = tex.W, tex.LEXT, tex.LINT, 4.265, .445, 1.05
# ---- medidas sobre el esquema lateral y las fotos (ver README)
UB, EMP = 5.05, 2.40                                                     # del morro al pivote del primer bogie, y empate
ALTO, Z1, R1 = 3.71, 3.46, .22                                           # cresta del techo, su arranque y radio de la esquina
ZF, ZB, ZBM = .94, .46, .34                                              # borde de la caja blanca, bajo del faldon y bajo del morro
YP, HOJA, ZU, ZD, ZUB = 4.18, .795, 1.19, 3.28, .80                      # puertas: centro, hoja, umbral, dintel y umbral bajo
ZV, ZVB, AV = (1.95, 2.81), (1.59, 2.43), 1.25                           # ventanas normales y bajas, y su ancho
ZS, ZSB, ZC = 1.19, .80, 3.24                                            # suelo, suelo bajo y cielo raso
HU, XI, GW, GZ = .15, W-.10, .72, 3.12                                   # medio hueco entre cajas, forro interior y paso entre coches (semiancho y alto)
CABS = ('A1', 'A2'); CAB = lambda t: t in CABS
EI = lambda t: (LEXT-UB)/2 if CAB(t) else LINT/2                         # del origen a la articulacion trasera
E1 = lambda t: LEXT-EI(t) if CAB(t) else LINT/2                          # del origen al plano de enganche delantero
YM = lambda t: EI(t)-LINT/2                                              # centro del modulo de 17,75 m, comun a todos los coches
UO = lambda t: LEXT-EI(t)                                                # u = y + UO: posicion dentro de la pintura del coche extremo
YCOR = lambda t: YM(t)+.03 if t == 'A3' else tex.YC-UO(t)                # donde se parten los costados
wf = lambda z: float(tex.semi(z)) if z < ZF else W                       # semiancho de los costados: el faldon se mete

# ================= CAJA =================
R2 = ((W-R1)**2+(Z1-ALTO)**2-R1**2)/(2*(ALTO-Z1-R1)); A1 = math.atan2(Z1-ALTO+R2, W-R1)
def arco(n1, n2, z1, r1, r2, a1, alt):
    """medio techo, de la arista del costado al eje: (x, z, nx, nz)"""
    P = [(W, z1, 1, 0)]+[(W-r1+r1*cos(a), z1+r1*sin(a), cos(a), sin(a)) for a in [a1*k/n1 for k in range(1, n1+1)]]; P += [(r2*cos(a), alt-r2+r2*sin(a), cos(a), sin(a)) for a in [a1+(pi/2-a1)*k/n2 for k in range(1, n2+1)]]
    P[-1] = (0, alt, 0, 1); return P
def techo_(lv): n = ((4, 5), (3, 3), (1, 1))[lv]; return arco(*n, Z1, R1, R2, A1, ALTO)
def ventanas(t):
    """(centro, ancho, z0, z1) de las ventanas de viajeros, iguales en los dos costados"""
    c = YM(t); L = [(c+e*y, AV, *ZV) for e in (1, -1) for y in (.78, 2.34, 5.925, 7.475)]
    if CAB(t): L.append((c-9.20, AV, *ZV))
    return [(y, a, *(ZVB if t == 'A3' and -6.7 < y < 0 else ZV)) for y, a, *_ in L]
PU = lambda t: [(YM(t)-YP, ZUB if t == 'A3' else ZU), (YM(t)+YP, ZU)]
VC = lambda t: [(2.13-UO(t), 2.21), (2.60-UO(t), 2.21), (2.60-UO(t), 3.17), (2.32-UO(t), 3.17), (2.13-UO(t), 2.86)]     # ventanilla de la puerta de cabina
hueco = lambda v, lv: rr((v[0]-v[1]/2, v[2]), (v[0]+v[1]/2, v[3]), .06, (3, 1, 1)[lv])
uvl = lambda t, y, z, tira: tex.uv_lado(y+LINT/2 if tira == 2 else y+UO(t), z, tira)
tira = lambda t, y: 1 if y >= YCOR(t) else (2 if t == 'A3' else 0)

# ---- morro: superficie y = F(x, z)
FY_ = lambda x, z: float(tex.F(x, z))
def nmorro(x, z):
    """normal hacia fuera del morro"""
    w = float(tex.semi(z)); r = abs(x)/max(w, 1e-6)
    if r > .996 or z > tex.ALTN-.004:                                   # en el borde coincide con la seccion
        a = 0 if z <= tex.Z1N else math.asin(min(1, (z-tex.Z1N)/tex.RN)) if z < tex.ZTN else math.asin(min(1, (z-tex.ALTN+tex.R2N)/tex.R2N)); return V((math.copysign(cos(a), x), 0, sin(a)))
    h = .003; x_ = min(abs(x), w*.99); gx = (FY_(x_+h, z)-FY_(x_-h, z))/(2*h) if x_ > h else 0; zz = min(z, tex.ALTN-.02); wz = lambda q: min(x_, float(tex.semi(q))*.995); gz = (FY_(wz(zz+h), zz+h)-FY_(wz(zz-h), zz-h))/(2*h); return V((math.copysign(gx, x), -1, gz)).normalized()
def M(t, x, z, o=0.): return V((x, FY_(x, z)-UO(t), z))+nmorro(x, z)*o   # punto del morro, a una distancia o de la chapa
YTR = float(tex.borde(tex.ALTN))+.40                                   # donde el techo ya tiene su seccion normal
R0 = .90                                                                # hasta aqui se malla visto de frente; el resto dobla hacia el costado
def niveles(lv):
    na, nc = ((5, 5), (3, 3), (2, 1))[lv]; A = [q[1] for q in arco(na, nc, tex.Z1N, tex.RN, tex.R2N, tex.A1N, tex.ALTN)][1:]; return [float(z) for z in np.r_[np.linspace(ZBM, ZF, (4, 3, 2)[lv]), np.linspace(ZF, tex.Z1N, (17, 9, 5)[lv])[1:], A]]
def malla_frente(lv, luna=False):
    """triangulos (x, z) de la mitad +X visto de frente: el morro sin la luna, o solo la luna"""
    zs = niveles(lv); zc = max(z for z in zs if z < 3.70); zs = [z for z in zs if z <= zc]; rs = ((0, .14, .28, .42, .55, .67, .78, R0), (0, .3, .6, R0), (0, .55, R0))[lv]; L = tex.luna((9, 5, 3)[lv]); sem = lambda z: float(tex.semi(z))
    if luna: lazo = L
    else: der = [(R0*sem(z), z) for z in zs]; arr = [(r*sem(zc), zc) for r in rs[-2:0:-1]]; aba = [(r*sem(zs[0]), zs[0]) for r in rs[1:-1]]; lazo = [(0, zs[0])]+aba+der+arr+[(0, zc)]+(L if lv < 2 else [])
    den = lambda x, z: tex.PZ0-.02 < z < tex.PZ1+.02 and x < float(np.interp(z, [p[1] for p in L[::-1]], [p[0] for p in L[::-1]]))+.03
    ins = [(r*sem(z), z) for z in zs[1:-1] for r in rs[1:-1] if (luna and tex.PZ0+.03 < z < tex.PZ1-.03 and den(r*sem(z)+.07, z)) or (not luna and (lv == 2 or not den(r*sem(z), z)))]
    if not luna: ins += [(0, z) for z in zs[1:-1] if lv == 2 or not den(0, z)]
    # los puntos sobre el eje parten el borde: se anaden al lazo
    eje_ = [p for p in ins if p[0] == 0]; ins = [p for p in ins if p[0] > 0]
    if eje_:
        q = []
        for a, b in zip(lazo, lazo[1:]+lazo[:1]):
            q.append(a)
            if a[0] == 0 and b[0] == 0: q += sorted([p for p in eje_ if min(a[1], b[1])+1e-4 < p[1] < max(a[1], b[1])-1e-4], key=lambda p: abs(p[1]-a[1]))
        lazo = q
    pts = [V(p) for p in lazo+ins]; n = len(lazo); vs, _, fs, *_ = delaunay_2d_cdt(pts, [], [list(range(n))], 1, 1e-6); return [[(vs[i].x, vs[i].y) for i in f] for f in fs], rs, zs
def morro(C, t, lv):
    fs, rs, zc = malla_frente(lv); zs = niveles(lv); re = ((R0, .945, .975, .99, 1.), (R0, .97, 1.), (R0, 1.))[lv]; u0 = UO(t)
    for s in (1, -1):
        for f in fs: C.cara([(s*x, FY_(x, z)-u0, z) for x, z in f], [nmorro(s*x if x else 1e-9, z) for x, z in f], [tex.uv_frente(s*x, z) for x, z in f])
        for a, b in zip(zs, zs[1:]):
            R = re if b <= zc[-1]+1e-6 else [*rs[:-1], *re]             # por encima de la malla frontal, el contorno entero
            for r0, r1 in zip(R, R[1:]):
                q = [(r0*float(tex.semi(a)), a, r0), (r1*float(tex.semi(a)), a, r1), (r1*float(tex.semi(b)), b, r1), (r0*float(tex.semi(b)), b, r0)]; p = [(s*x, FY_(x, z)-u0, z) for x, z, _ in q]
                uv = [tex.uv_lado(y+u0, z, 0) for _, y, z in p] if b <= tex.Z1N+1e-6 and r0 >= R0-1e-6 else [tex.uv_frente(s*x, z) if r1 <= R0+1e-6 else tex.sw('rojo') for x, z, _ in q]
                C.cara(p, [nmorro(s*max(x, 1e-9), z) for x, z, _ in q], uv)
            if b > tex.Z1N+1e-6:                                        # capota roja, recta hasta su borde trasero
                p = [(s*float(tex.semi(z)), y, z) for z, y in ((a, FY_(9, a)-u0), (a, tex.borde(a)-u0), (b, tex.borde(b)-u0), (b, FY_(9, b)-u0))]; C.cara(p, [nmorro(s*9, z) for z in (a, a, b, b)], [tex.sw('rojo')]*4)
        # de la capota al techo: una franja que pasa de una seccion a la otra
        N_ = arco(*((5, 5), (3, 3), (2, 1))[lv], tex.Z1N, tex.RN, tex.R2N, tex.A1N, tex.ALTN); n = len(N_); T = techo_(lv); L = np.r_[0, np.cumsum([math.hypot(p[0]-q[0], p[1]-q[1]) for p, q in zip(T, T[1:])])]; k0 = min(range(n), key=lambda k: abs(N_[k][1]-Z1)); ya, bo = YTR-u0, lambda z: tex.borde(z)-u0; B = []
        for k in range(n):
            if k <= k0: z = tex.Z1N+(Z1-tex.Z1N)*k/k0; B.append((W, bo(z)+.001, z, 1, 0))
            else: e = L[-1]*(k-k0)/(n-1-k0); g = [float(np.interp(e, L, [p[j] for p in T])) for j in range(4)]; B.append((g[0], ya, g[1], g[2], g[3]))
        for k in range(n-1):
            p, q = N_[k], N_[k+1]; f = [(s*p[0], bo(p[1]), p[1]), (s*q[0], bo(q[1]), q[1])]+[(s*B[j][0], B[j][1], B[j][2]) for j in (k+1, k)]; m = [(s*p[2], 0, p[3]), (s*q[2], 0, q[3])]+[(s*B[j][3], 0, B[j][4]) for j in (k+1, k)]
            C.cara(f, m, [tex.sw('techo' if k >= k0 else 'rojo')]*4)
        e = B[k0+1]; C.cara([(s*W, B[k0][1], Z1), (s*W, ya, Z1), (s*e[0], ya, e[2])], [(s, 0, 0), (s, 0, 0), (s*e[3], 0, e[4])], [tex.sw('techo')]*3)
    zb = ZBM; P = [(s*x, FY_(x, zb)-u0, zb) for s, X in ((1, np.linspace(0, 1, 8)), (-1, np.linspace(1, 0, 8)[:-1])) for x in X*float(tex.semi(zb))]; P += [(-wf(zb), 2.93-u0, zb), (wf(zb), 2.93-u0, zb)]; C.cara(P[7:8]+P[8:]+P[:7], [(0, 0, -1)]*len(P), [tex.sw('negro')]*len(P))

def caja(t, lv):
    C = Casco(); T = techo_(lv); ei = EI(t); yt = ei-HU; yd = -ei+HU; cab = CAB(t); u0 = UO(t); yc = YCOR(t); BI = .035
    zs = [z for z in niveles(lv) if ZF-1e-6 <= z <= tex.Z1N+1e-6]; zf = [z for z in niveles(lv) if z <= ZF+1e-6]
    if cab: morro(C, t, lv)
    for s in (1, -1):
        mp = lambda y, z: (s*wf(z), y, z)
        H = ([hueco(v, lv) for v in ventanas(t)]+([VC(t)] if cab else [])) if lv < 2 else []
        def puerta(e, sube):                                            # muesca de la puerta en el borde inferior del panel blanco, recorrida hacia atras o hacia delante
            y, z = PU(t)[e]; q = [(y-HOJA, ZF), (y-HOJA, ZD), (y+HOJA, ZD), (y+HOJA, ZF)]; return q[::-1] if sube else q
        # ---- panel blanco, delantero y trasero
        del_ = [(FY_(9, z)-u0, z) for z in zs]+[(tex.borde(tex.Z1N)-u0, tex.Z1N), (tex.borde(Z1)-u0, Z1)] if cab else [(yd+BI, ZF), (yd+BI, Z1)]
        for td, ext in ((0, del_+[(yc, Z1), (yc, ZF)]), (1, [(yc, ZF), (yc, Z1), (yt-BI, Z1), (yt-BI, ZF)])):
            k = tira(t, yc+.1 if td else yc-.1); h = [q for q in H if (sum(p[0] for p in q)/len(q) > yc) == (td == 1)]; e = td; y, z = PU(t)[e]
            if lv < 2:
                if z < ZF: ext = ext+puerta(e, True)                    # la puerta baja corta el borde del panel
                else: h.append([(y-HOJA, ZU), (y+HOJA, ZU), (y+HOJA, ZD), (y-HOJA, ZD)])
            C.panel(ext, h, mp, (s, 0, 0), lambda y, z: uvl(t, y, z, k))
        # ---- faldones: morro, y entre bogies
        n = V((s, 0, -.10/.6)).normalized(); F = lambda ext: C.panel(ext, [], mp, n, lambda y, z: uvl(t, y, z, tira(t, sum(p[0] for p in ext)/len(ext))))
        if cab: F([(FY_(9, z)-u0, z) for z in zf]+[(3.29-u0, ZF), (2.93-u0, ZBM)])
        a = (6.95-u0, 7.25-u0) if cab else (-ei+1.86, -ei+2.21); b = (ei-1.86, ei-2.21)
        F([(a[0], ZF), (a[1], ZB)]+([(yc, ZB), (yc, ZF)] if t != 'A3' or lv == 2 else [(yc, ZB), (yc, ZF)]+[(p, ZF if i in (0, 3) else ZUB) for i, p in enumerate((PU(t)[0][0]+HOJA, PU(t)[0][0]+HOJA, PU(t)[0][0]-HOJA, PU(t)[0][0]-HOJA))])); F([(yc, ZF), (yc, ZB), (b[1], ZB), (b[0], ZF)])
        # ---- techo
        ds = np.r_[0, np.cumsum([math.hypot(p[0]-q[0], p[1]-q[1]) for p, q in zip(T, T[1:])])]; ds = ds[-1]-ds; esp = lambda q: V((s*q[2], 0, q[3]))
        for i, (p, q) in enumerate(zip(T, T[1:])):
            f = [YTR-u0-.06 if cab else yd+BI]*2
            for y0, y1, y2, y3 in ((f[0], 0, 0, f[1]), (0, yt-BI, yt-BI, 0)): C.cara([(s*p[0], y0, p[1]), (s*p[0], y1, p[1]), (s*q[0], y2, q[1]), (s*q[0], y3, q[1])], [esp(p), esp(p), esp(q), esp(q)], [tex.uv_techo(y0, ds[i]), tex.uv_techo(y1, ds[i]), tex.uv_techo(y2, ds[i+1]), tex.uv_techo(y3, ds[i+1])])
        # ---- extremos articulados: canto achaflanado y testero con el paso
        for e in ((1,) if cab else (1, -1)):
            y0, y1 = e*(ei-HU-BI), e*(ei-HU); K = [(W, ZF, 1, 0)]+T; k = tira(t, y0); ins = [(p[0]-p[2]*BI, p[1]-(p[3]*BI if p[1] > Z1 else 0)) for p in K]
            for i in range(len(K)-1):
                p, q = K[i], K[i+1]; n0, n1 = [V((s*g[2], 0, g[3])) for g in (p, q)]; m0, m1 = [(g+V((0, e*1.2, 0))).normalized() for g in (n0, n1)]
                C.cara([(s*p[0], y0, p[1]), (s*q[0], y0, q[1]), (s*ins[i+1][0], y1, ins[i+1][1]), (s*ins[i][0], y1, ins[i][1])], [n0, n1, m1, m0], [uvl(t, y0, z, k) for z in (p[1], q[1], q[1], p[1])] if i == 0 else [tex.sw('techo')]*4)
            C.panel([(0, ZF), (0, ZS), (GW, ZS), (GW, GZ), (0, GZ)]+[p for p in ins[::-1]], [], lambda x, z: (s*x, y1, z), (0, e, 0), lambda x, z: tex.sw('negro')) if lv < 2 else C.panel([(0, ZF)]+ins, [], lambda x, z: (s*x, y1, z), (0, e, 0), lambda x, z: tex.sw('negro'))
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(C.uv): u.data[i].uv = q
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= COSTADOS =================
PEG = (.0015, .004, .008)                                               # separacion de los rotulos respecto a la chapa
def costados(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; ym = YM(t); ei = EI(t); u0 = UO(t)
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0); der = (0, s, 0)
        def canto(q, o0, x1, c):                                        # grueso de la pared alrededor de un hueco
            P.ab.add(P.npr); n = len(q); P.add([S(y, z, o0) for y, z in q]+[V((s*x1, y, z)) for y, z in q], [(i, (i+1) % n, n+(i+1) % n, n+i)[::s] for i in range(n)], c)
        for v in ventanas(t):
            q = hueco(v, lv)
            if not d2: lamina(P, [S(y, z, .004) for y, z in q], 'vidrio', X); continue
            canto(q, -.004, XI, 'negro'); lamina(G, [S(y, z, -.004) for y, z in q], '$cristal', X)
            if d1: marco(P, q, S, -.035, -.005, -.030, -.012, 'goma')
        for e, (y0, zu) in enumerate(PU(t)):                            # puertas: canto, umbral, estribo y pulsadores
            if d2:
                for y in (y0-HOJA, y0+HOJA): lamina(P, [S(y, zu), S(y, ZD), V((s*XI, y, ZD)), V((s*XI, y, zu))], 'negro', (0, 1 if y < y0 else -1, 0))
                lamina(P, [S(y0-HOJA, ZD), S(y0+HOJA, ZD), V((s*XI, y0+HOJA, ZD)), V((s*XI, y0-HOJA, ZD))], 'negro', (0, 0, -1)); lamina(P, [S(y0-HOJA, zu, -.03 if zu < ZF else 0), S(y0+HOJA, zu, -.03 if zu < ZF else 0), V((s*1.25, y0+HOJA, zu)), V((s*1.25, y0-HOJA, zu))], 'acero', (0, 0, 1))
                P.box(S(y0-.70, ZD+.03, -.01), S(y0+.70, ZD+.05, .012), 'blanco', .003)
            else:
                for y in (y0-HOJA, y0, y0+HOJA): lamina(P, [S(y-.012, zu, .003), S(y+.012, zu, .003), S(y+.012, ZD, .003), S(y-.012, ZD, .003)], 'negro', X)
            if zu > ZF:                                                 # estribo desplegable con sus dos soportes
                P.box(S(y0-.625, .80, -.06), S(y0+.625, 1.155, .055), 'blanco', .012)
                if d2: [P.box(S(y0+k*.735-.11, .78, -.06), S(y0+k*.735+.11, 1.06, .075), 'gris', .015) for k in (1, -1)]
                if d1: P.box(S(y0-.60, 1.155, -.03), S(y0+.60, 1.172, .045), 'acero', .003)
            else: P.box(S(y0-HOJA-.02, .715, -.10), S(y0+HOJA+.02, .785, .030), 'alu', .008)
        # ---- indicador de destino y rotulos
        y = ei-9.64; P.box(S(y-.46, 2.93, -.02), S(y+.46, 3.235, .012), 'negro', .01); rotulo(P, 'led', S(y, 3.08, .0145), der, (0, 0, 1), X)
        rotulo(P, 'logo_r', S(ei-9.0, 3.08, PEG[lv]), der, (0, 0, 1), X)
        if CAB(t):
            rotulo(P, 'num_'+t, S(3.86-u0, 3.07, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'renfe_p', S(5.05-u0, 3.07, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'logo_r', S(6.4-u0, 3.07, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'logo_r', S(ei-2.2, 3.07, PEG[lv]), der, (0, 0, 1), X)
            rotulo(P, 'renfe_g', S(1.50-u0, 1.87, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'logo_b', S(1.18-u0, 1.17, PEG[lv]), der, (0, 0, 1), X)
        else:
            k = 1 if t == 'A4' else -1; rotulo(P, 'num_'+t, S(k*(ei-.62), 3.07, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'renfe_p', S(k*(ei-1.9), 3.07, PEG[lv]), der, (0, 0, 1), X); rotulo(P, 'logo_r', S(-k*(ei-2.2), 3.07, PEG[lv]), der, (0, 0, 1), X)
        if d2: rotulo(P, 'dat_'+t, S((ei-1.1) if t != 'A3' else -(ei-1.1), 1.06, PEG[lv]), der, (0, 0, 1), X)
        # ---- tomas y registros junto a la articulacion, y rejillas del faldon
        if d2:
            for e in ((1,) if CAB(t) else (1, -1)): y = e*(ei-.45); P.box(S(y-.11, .97, -.01), S(y+.11, 1.13, .012), 'blanco', .02)
            for y in (ei-7.6, ei-10.4):
                x = wf(.70)+.004; lamina(P, [(s*x, y+a, z) for a, z in ((-.32, .58), (.32, .58), (.32, .82), (-.32, .82))], '#uv', X, UVR(tex.REJ))
        if CAB(t):                                                      # puerta de cabina, con ventanilla, tirador, pasamanos y pates
            U = lambda u, z, o=0.: S(u-u0, z, o); q = VC(t)
            if d2:
                canto(q, -.004, XI, 'negro'); lamina(G, [S(y, z, -.006) for y, z in q], '$cristal', X); marco(P, q, S, -.004, .030, -.006, .010, 'negro'); P.box(U(2.13, 2.64, -.012), U(2.60, 2.68, .006), 'negro', .003)
                for a, b in (((2.02, 1.02), (2.032, 3.27)), ((2.76, 1.02), (2.772, 3.27)), ((2.02, 1.02), (2.772, 1.032))): lamina(P, [U(u, z, .002) for u, z in rr(a, b, 0, 1)], 'negro', X)
                for u in (1.93, 2.86): P.tube([U(u, 1.10, -.01), U(u, 1.10, .045), U(u, 2.15, .045), U(u, 2.15, -.01)], .014, 7, 'alu', bend=.03, seg=2)
                P.box(U(2.62, 1.52, -.01), U(2.72, 1.60, .012), 'acero', .005); P.box(U(2.60, 1.55, .01), U(2.70, 1.57, .035), 'acero', .004)
                for z in (.86, .52): x = wf(z); P.box((s*(x-.05), 2.10-u0, z-.05), (s*(x+.012), 2.60-u0, z+.05), 'negro', .01); P.box((s*(x-.02), 2.14-u0, z-.045), (s*(x+.075), 2.56-u0, z-.022), 'gris', .004)
            else: lamina(P, [S(y, z, .004) for y, z in q], 'vidrio', X)
            P.prism([(1.44-u0, 2.27), (1.72-u0, 2.27), (1.72-u0, 2.72), (1.57-u0, 2.72), (1.44-u0, 2.60)], 'x', s*(W-.02), s*(W+.035), 'negro', .012 if d1 else 0)      # retrovision

def puertas(P, t, s, k):
    """las dos hojas del costado s que se abren hacia el extremo k (-1 o +1): primero salen y luego corren por fuera"""
    S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0)
    for y0, zu in PU(t):
        zv = ZVB if zu < ZF else ZV; a, b = sorted((y0+k*.004, y0+k*(HOJA-.006))); c = y0+k*.455; q = rr((c-.235, zv[0]), (c+.235, zv[1]), .05, (3, 1, 1)[P.lv]); ext = [(a, zu+.006), (b, zu+.006), (b, ZD-.006), (a, ZD-.006)]
        panel(P, ext, [q], S, None, X, lambda y, z: uvl(t, y, z, tira(t, y0))); panel(P, ext, [q], lambda y, z: S(y, z, -.045), 'interior', (-s, 0, 0))
        for i in range(4): p, r = ext[i], ext[(i+1) % 4]; lamina(P, [S(*p), S(*r), S(*r, -.045), S(*p, -.045)], 'goma', (0, (p[0]+r[0])/2-(a+b)/2, (p[1]+r[1])/2-(zu+ZD)/2))
        marco(P, q, S, -.012, .004, -.045, .002, 'goma'); lamina(P, [S(y, z, -.004) for y, z in q], '$cristal', X)
        if P.lv == 0 and k > 0: P.lathe(S(y0+.10, zu+.55, -.002), X, [(.035, 0), (.035, .010), (.022, .014), (0, .014)], 12, 'verde')
        if P.lv < 2: lamina(P, [S(y0+k*.03, zv[0]-.02, .002), S(y0+k*.075, zv[0]-.02, .002), S(y0+k*.075, zv[0]+.16, .002), S(y0+k*.03, zv[0]+.16, .002)], 'piloto', X)

# ================= CABINA =================
def cabina(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; u0 = UO(t); m = lambda x, z, o=0.: M(t, x, z, o); N = (0, -1, 0)
    def elipse(c, a, b, g, n):
        """elipse vista de frente, girada g, en coordenadas (x, z)"""
        return [(c[0]+a*cos(w)*cos(g)-b*sin(w)*sin(g), c[1]+a*cos(w)*sin(g)+b*sin(w)*cos(g)) for w in [2*pi*k/n for k in range(n)]]
    def bulto(c, a, b, g, capas, col, n):
        """tapa abombada que sigue la chapa. capas: (escala, saliente)"""
        n = P.sg(n); rs = [[m(*p, o) for p in elipse(c, a*k, b*k, g, n)] for k, o in capas]; P.loft(rs, col)
    if d2:                                                              # luna, junquillo y limpiaparabrisas
        fs, *_ = malla_frente(lv, True); vs = []; ix = {}; tr = []
        for s in (1, -1):
            for f in fs:
                r = []
                for x, z in f: k = (round(s*x, 5), round(z, 5)); r.append(ix.setdefault(k, len(vs))); vs += [m(s*x, z, -.010)] if ix[k] == len(vs) else []
                p = [vs[i] for i in r]; tr.append(r if (p[1]-p[0]).cross(p[2]-p[0]).y < 0 else r[::-1])
        G.ab.add(G.npr); G.add(vs, tr, '$cristal'); L = tex.luna((9, 5, 3)[lv]); q = L[:-1]+[(-x, z) for x, z in L[::-1]][:-1]; n = len(q)
        c = (0, 2.8); an = [[m(c[0]+(x-c[0])*k, c[1]+(z-c[1])*k, o) for x, z in q] for k, o in ((.985, -.02), (.985, .004), (1.012, .004), (1.012, -.02))]; P.add([v for r in an for v in r], [(i*n+j, i*n+(j+1) % n, ((i+1) % 4)*n+(j+1) % n, ((i+1) % 4)*n+j) for i in range(4) for j in range(n)], 'goma')
        for s in (1, -1): P.cyl(m(s*.90, 2.36, -.02), m(s*.90, 2.36, .05), .03, 10, 'negro'); P.tube([m(s*.90, 2.36, .045), m(s*.97, 2.62, .05), m(s*1.02, 2.80, .035)], .013, 6, 'negro'); P.tube([m(s*x, z, .022) for x, z in ((.93, 2.45), (.99, 2.62), (1.035, 2.80), (1.06, 2.98), (1.065, 3.14))], .010, 5, 'goma')
    # ---- faros: ovalo alto doble, dos pilotos rojos y, en las esquinas, blanco arriba y rojo abajo
    k = 26; bulto((0, 3.42), .275, .115, 0, ((1, -.01), (1, .012), (.93, .018), (.90, .008)), 'negro', k); bulto((0, 3.42), .235, .092, 0, ((1, -.01), (1, .012), (.75, .022)), 'optica', k)
    for x in (-.10, .10): bulto((x, 3.42), .070, .068, 0, ((1, .0), (1, .022), (.6, .034)), '$faro', 20)
    for s in (1, -1):
        bulto((s*.90, 3.41), .062, .060, 0, ((1, -.01), (1, .012), (.86, .018)), 'negro', 14); bulto((s*.90, 3.41), .046, .045, 0, ((1, 0), (1, .018), (.6, .028)), 'optroja', 12)
        for c, col, a, b in (((s*1.245, 2.10), '$faro', .155, .095), ((s*1.005, 1.845), 'optroja', .150, .095)):
            bulto(c, a+.012, b+.012, s*math.radians(52), ((1, -.01), (1, .008), (.95, .012)), 'negro', 22); bulto(c, a, b, s*math.radians(52), ((1, -.01), (1, .014), (.8, .026)), 'optica', 22); d = (c[0]-s*.012, c[1]-.02); bulto(d, .066, .066, 0, ((1, .0), (1, .034), (.6, .044)), col, 14)
    bulto((0, 1.965), .085, .075, 0, ((1, -.01), (1, .014), (.80, .020)), 'negro', 16); bulto((0, 1.965), .052, .050, 0, ((1, 0), (1, .024), (.6, .032)), 'optroja', 12)
    # ---- numero de la unidad, pegado a la malla del visor
    fs, *_ = malla_frente(lv); bv = BVHTree.FromPolygons([V((e*x, FY_(x, z)-u0, z)) for e in (1, -1) for f in fs for x, z in f], [[3*i, 3*i+1, 3*i+2] for i in range(2*len(fs))]); ym_ = lambda x, z: bv.ray_cast(V((x, -40, z)), V((0, 1, 0)))[0].y-PEG[lv]-.0025
    rf = 'fre_'+t; a, h = tex.ancho(rf)/2, tex.alto(rf)/2; cx, cz = -.57, 3.335; nx, nz = ((12, 5), (3, 2), (1, 1))[lv]; g = [(i/nx, j/nz) for j in range(nz+1) for i in range(nx+1)]; P.ab.add(P.npr)
    P.add([V((x, ym_(x, z), z)) for x, z in [(cx-a+2*a*p, cz-h+2*h*q) for p, q in g]], [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)], '#uv', [[tex.uv_rect(tex.RECT[rf], (i+p)/nx, (j+q)/nz) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(nz) for i in range(nx)])
    # ---- defensas laterales, blancas, a los lados de la tapa del enganche
    for s in (1, -1):
        def an(u, x0, x1, z0, z1, r): return [V((s*x, u-u0, z)) for x, z in rr((x0, z0), (x1, z1), r, (4, 2, 1)[lv])][::s]
        P.loft([an(.03, 1.06, 1.40, .915, 1.275, .05), an(.045, 1.02, 1.435, .88, 1.315, .07), an(.10, 1.0, 1.455, .865, 1.335, .08), an(.38, 1.0, 1.485, .865, 1.36, .08), an(.62, 1.0, 1.488, .875, 1.37, .08), an(1.0, 1.0, W-.02, .95, 1.30, .08)], 'blanco')
    if d2: P.tube([(0, .12-u0, .83), (.05, -.0-u0, .80), (.10, -.10+.11-u0, .74)], .018, 7, 'gris'); P.box((-.04, .02-u0, .80), (.04, .20-u0, .86), 'negro', .01)        # palanca que asoma por la muesca
    # ---- quitapiedras
    sec = lambda x: (.55+.22*(abs(x)/1.0)**2)-u0
    for a, b in zip(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7)[1:]): P.loft([[V((x, sec(x)+d, z)) for d, z in ((0, .14), (.03, .14), (.10, .40), (.05, .40))] for x in (a, b)], 'bastidor')
    if d2: [P.box((s*.80-.06, .75-u0, .30), (s*.80+.06, 1.5-u0, .42), 'bastidor', .01) for s in (1, -1)]
    # ---- interior: pupitre, asiento y mampara
    if d2:
        a, b = 1.05-u0, 1.75-u0; P.loft([[V((x, y, z)) for x, y, z in ((-w, a+da, 1.3), (w, a+da, 1.3), (w, b, 1.3), (-w, b, 1.3))] if z0 == 0 else [V((-w, a+da, z0)), V((w, a+da, z0)), V((w, b, z1)), V((-w, b, z1))] for w, da, z0, z1 in ((1.18, .0, 0, 0), (1.10, .0, 2.22, 2.12))], 'mesa')
        P.box((-.55, b-.42, 2.10), (.75, b-.14, 2.34), 'mesa', .04); P.box((-.05, 2.20-u0, 1.72), (.45, 2.68-u0, 1.84), 'asiento', .04); P.box((-.04, 2.62-u0, 1.82), (.44, 2.74-u0, 2.62), 'asiento', .04); P.cyl((.2, 2.44-u0, ZS), (.2, 2.44-u0, 1.74), .06, 8, 'negro')
        yb = 2.92-u0; lamina(P, [(-XI, yb, ZS), (XI, yb, ZS), (XI, yb, ZC), (-XI, yb, ZC)], 'mesa', N); lamina(P, [(-XI, yb+.04, ZS), (XI, yb+.04, ZS), (XI, yb+.04, ZC), (-XI, yb+.04, ZC)], 'interior', (0, 1, 0))
        lamina(P, [(-XI, 1.4-u0, ZS), (XI, 1.4-u0, ZS), (XI, yb, ZS), (-XI, yb, ZS)], 'suelo', (0, 0, 1)); lamina(P, [(-XI, 1.75-u0, ZC), (XI, 1.75-u0, ZC), (XI, yb, ZC), (-XI, yb, ZC)], 'mesa', (0, 0, -1))
        for s in (1, -1): panel(P, [(1.80-u0, ZS), (yb, ZS), (yb, ZC), (1.95-u0, ZC)], [VC(t)], lambda y, z: V((s*XI, y, z)), 'mesa', (-s, 0, 0))

# ================= INTERIOR DE VIAJEROS =================
def interior(P, t):
    ei = EI(t); ym = YM(t); y0 = 2.98-UO(t) if CAB(t) else -ei+HU+.02; y1 = ei-HU-.02; bajo = t == 'A3'; (pa, za), (pb, _) = PU(t)
    for s in (1, -1):                                                   # forro, con los huecos de ventanas y puertas
        ext = [(y0, ZS)]+([(-6.75, ZS), (-6.35, ZSB)] if bajo else [])+[(pa-HOJA, za), (pa-HOJA, ZC-.05), (pa+HOJA, ZC-.05), (pa+HOJA, za)]+([(-.40, ZSB), (0, ZS)] if bajo else [])+[(pb-HOJA, ZS), (pb-HOJA, ZC-.05), (pb+HOJA, ZC-.05), (pb+HOJA, ZS), (y1, ZS), (y1, ZC), (y0, ZC)]
        panel(P, ext, [hueco(v, P.lv) for v in ventanas(t)], lambda y, z: V((s*XI, y, z)), 'interior', (-s, 0, 0))
        for y in ((y1,) if CAB(t) else (y0, y1)): a, b = sorted((s*GW, s*XI)); lamina(P, [(a, y, ZS), (b, y, ZS), (b, y, ZC), (a, y, ZC)], 'interior', (0, 1 if y < 0 else -1, 0))
    suelo = [(y0, ZS), (-6.75, ZS), (-6.35, ZSB), (-.40, ZSB), (0, ZS), (y1, ZS)] if bajo else [(y0, ZS), (y1, ZS)]
    for (a, z), (b, z2) in zip(suelo, suelo[1:]): lamina(P, [(-XI, a, z), (XI, a, z), (XI, b, z2), (-XI, b, z2)], 'suelo', (0, 0, 1))
    lamina(P, [(-XI, y0, ZC), (XI, y0, ZC), (XI, y1, ZC), (-XI, y1, ZC)], 'interior', (0, 0, -1)); [P.box((x-.07, y0+.2, ZC-.03), (x+.07, y1-.2, ZC-.002), '$faro', 0) for x in (-.55, .55)]
    zs = lambda y: ZSB if bajo and -6.4 < y < -.3 else ZS
    def fila(y, caras, lados=(1, -1)):
        z = zs(y)
        for s in lados:
            for x in (.62, 1.09):
                P.box((s*x-.21, y-.035, z+.42), (s*x+.21, y+.035, z+1.10), 'gris', .03)
                for e in caras: q = sorted((y+e*.04, y+e*.48)); P.box((s*x-.21, q[0], z+.38), (s*x+.21, q[1], z+.47), 'asiento', .03); q = sorted((y+e*.03, y+e*.085)); P.box((s*x-.19, q[0], z+.47), (s*x+.19, q[1], z+1.06), 'asiento', .02)
    for y in (ym+1.56, ym+6.70, *(() if bajo else (ym-1.56, ym-6.70, ym+.0)), *((ym-8.4,) if CAB(t) else ())): fila(y, (1, -1))
    for y, e in ((ym+LINT/2-.35, -1), *(() if CAB(t) else ((ym-LINT/2+.35, 1),))): fila(y, (e,))
    if bajo:                                                            # aseo a un lado y sitio para sillas de ruedas y bicicletas al otro
        P.box((.25, -3.15, ZSB), (XI-.02, -.55, 3.05), 'interior', .06 if P.lv == 0 else 0); P.box((-1.33, -3.0, ZSB+.75), (-1.24, -.7, ZSB+1.10), 'asiento', .02)
    if P.lv < 2:
        for y in (pa, pb):
            for s in (1, -1):
                for k in (1, -1): P.tube([(s*.86, y+k*.93, zs(y)), (s*.86, y+k*.93, ZC)], .017, 6, 'barra')
            P.tube([(0, y, zs(y)), (0, y, ZC)], .019, 6, 'barra')

# ================= ARTICULACION =================
def fuelle(P, t):
    """medio fuelle de cada extremo articulado, hasta el eje de la articulacion"""
    ei = EI(t)
    for e in ((1,) if CAB(t) else (1, -1)):
        T = techo_(max(1, P.lv)); K = [(W, .985, 1, 0)]+T; n = (3, 2, 1)[P.lv]; a, b = ei-HU, ei-.003; pr = []
        for k in range(n): u = a+(b-a)*k/n; w = (b-a)/n; pr += [(u, .115), (u+w*.30, .055), (u+w*.70, .055)] if P.lv < 2 else [(u, .06)]
        pr.append((b, .115 if P.lv < 2 else .06)); med = lambda d: [(q[0]-q[2]*d, q[1]-(q[3]*d if q[1] > Z1 else 0)) for q in K]
        rg = [[V((x, e*y, z)) for x, z in med(d)]+[V((-x, e*y, z)) for x, z in med(d)[-2::-1]] for y, d in pr]; P.loft(rg, 'goma', caps=False)
        if P.lv == 2: lamina(P, rg[-1], 'negro', (0, e, 0)); continue
        m = med(.115); panel(P, m+[(-x, z) for x, z in m[-2::-1]], [[(-GW, ZS), (GW, ZS), (GW, GZ), (-GW, GZ)]], lambda x, z: V((x, e*b, z)), 'negro', (0, e, 0))
        q = [(-GW, ZS), (GW, ZS), (GW, GZ), (-GW, GZ)]
        for i in range(4): p, r = q[i], q[(i+1) % 4]; y0 = e*(ei-HU-.02); lamina(P, [(p[0], y0, p[1]), (r[0], y0, r[1]), (r[0], e*b, r[1]), (p[0], e*b, p[1])], 'suelo' if i == 0 else 'fuelle', (0 if i in (0, 2) else (-1 if i == 1 else 1), 0, 1 if i == 0 else -1 if i == 2 else 0))
        for x in (-.95, .95): P.tube([(x, e*(ei-HU-.02), 1.02), (x, e*(ei-.09), .86), (x*.97, e*(ei-.01), .84)], .026, 7, 'goma', bend=.08)

# ================= BAJOS =================
def bajos(P, t):
    lv = P.lv; ei = EI(t); u0 = UO(t); B = 'bastidor'; a = 7.02-u0 if CAB(t) else -ei+1.95; b = ei-1.95; y0 = 2.9-u0 if CAB(t) else -ei+HU; y1 = ei-HU; bajo = t == 'A3'
    lamina(P, [(-W+.01, y0, ZF+.02), (W-.01, y0, ZF+.02), (W-.01, y1, ZF+.02), (-W+.01, y1, ZF+.02)], 'negro', (0, 0, -1))
    for y, e in ((a, -1), (b, 1)): lamina(P, [(-1.45, y, ZF), (1.45, y, ZF), (1.38, y-e*.30, ZB), (-1.38, y-e*.30, ZB)], B, (0, e, 0))
    lamina(P, [(-1.37, a+.30, ZB+.01), (1.37, a+.30, ZB+.01), (1.37, b-.30, ZB+.01), (-1.37, b-.30, ZB+.01)], B, (0, 0, -1))
    if CAB(t): lamina(P, [(-1.45, y0, ZF), (1.45, y0, ZF), (1.37, y0-.0, ZBM), (-1.37, y0-.0, ZBM)], 'negro', (0, 1, 0))
    ym = YM(t); cof = [(-3.30, -2.35, .30), (-1.95, -.20, .33), (.15, 2.15, .33), (2.6, 5.2, .28)] if CAB(t) else [(-2.0, .75, .28)] if not bajo else [(1.0, 3.75, .28)]      # cofres que asoman por debajo
    for i, (p, q, z) in enumerate(cof):
        P.box((-1.18, ym+p, z), (1.18, ym+q, ZB+.03), 'cofre', .02)
        if lv < 2: [P.box((-1.20, ym+y-.02, z-.012), (1.20, ym+y+.02, z+.02), B, .003) for y in np.linspace(p+.15, q-.15, max(2, round((q-p)/.8)))]

# ================= TECHO =================
ztecho = lambda x: ALTO-R2+math.sqrt(R2*R2-x*x)
def techo(P, t):
    """artesa abierta: un carenado de lamas a cada lado y los equipos en medio"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; ei = EI(t); ym = YM(t); u0 = UO(t); T_ = 'techo'; XB, ZT = 1.27, 4.01; zb = ztecho(XB)-.02
    y0, y1 = (3.75-u0 if CAB(t) else -ei+.62), ei-.62
    for s in (1, -1):
        sec = lambda y, k=1., g=0.: [V((s*x, y, z)) for x, z in ((XB+g, zb), (XB-.25*k+g, zb+(ZT+g-zb)*k), (XB-.47*k, zb+(ZT+g-zb)*k), (XB-.47*k, zb))][::s]
        X = (s, 0, .6); MO = [(ym-2.35, ym-.55), (ym+6.0, ym+7.3)] if t != 'A3' else [(ym-2.35, ym-.55)]                                          # modulos con rejillas
        # ---- remates inclinados de los extremos
        P.loft([sec(y1, 1), sec(y1+.30, .12)], T_)
        if CAB(t):                                                      # tras el morro, el carenado es liso y cierra la artesa por delante
            P.loft([sec(3.02-u0, 1), sec(y0, 1)], T_)
        else: P.loft([sec(y0-.30, .12), sec(y0, 1)], T_)
        tr = [y0]+[y for q in MO for y in q]+[y1]
        for a, b in zip(tr[::2], tr[1::2]):                             # tramos de lamas
            if not d1: P.loft([sec(a), sec(b)], T_); u = UVR(tex.LAM); lamina(P, [V((s*(x+.004), y, z)) for y, x, z in ((a, XB-.02, zb+.02), (b, XB-.02, zb+.02), (b, XB-.235, ZT-.03), (a, XB-.235, ZT-.03))], '#uv', X, u) if d2 else None; continue
            P.loft([[V((v.x-s*.035, v.y, v.z-.012)) for v in sec(y)] for y in (a, b)], 'negro')
            for k in range(7): w = (k+.45)/7; x, z = XB-.25*w, zb+(ZT-zb)*w; P.viga((s*(x-.004), a, z), (s*(x-.004), b, z), .012, .034, (0, 0, 1), T_, 0); P.viga((s*x, a, z+.004), (s*x, b, z+.004), .026, .010, (s, 0, .55), T_, 0)
            P.box((s*(XB-.48), a, ZT-.025), (s*(XB-.24), b, ZT), T_, .006)
            for y in np.linspace(a, b, max(2, round((b-a)/1.7)+1)): P.loft([[V((v.x, y+d, v.z)) for v in sec(0)] for d in (-.018, .018)], T_)
        for a, b in MO:                                                 # modulo macizo, algo mas saliente, con dos rejillas
            P.loft([sec(a-.10, .97, .0), sec(a, 1, .035), sec(b, 1, .035), sec(b+.10, .97, .0)], T_); n = max(1, round((b-a)/.9))
            if d2:
                for k in range(n): p, q = a+.06+(b-a-.06)*k/n, a+(b-a-.06)*(k+1)/n; g = .040; lamina(P, [V((s*(x+g), y, z)) for y, x, z in ((p, XB-.045, zb+.07), (q, XB-.045, zb+.07), (q, XB-.215, ZT-.04), (p, XB-.215, ZT-.04))], '#uv', X, UVR(tex.REJ))
    if CAB(t):                                                          # tras la capota, el carenado cruza de lado a lado y sube hasta la altura de las lamas
        def an(u, zt, xt, r, f):                                        # f: flecha del centro
            q = [(XB, zb), (xt+.02, zt-r), (xt-.01, zt-r*.35), (xt-.05, zt)]+[(xt*k, zt+f*(1-k*k)) for k in ((.66, .33) if d1 else (.5,) if d2 else ())]; return [V((x, u-u0, z)) for x, z in q]+[V((0, u-u0, zt+f))]+[V((-x, u-u0, z)) for x, z in q[::-1]]
        P.loft([an(*q) for q in ((2.36, 3.70, 1.12, .06, .03), (2.52, 3.86, 1.09, .06, .045), (2.75, 3.955, 1.055, .05, .05), (2.98, 4.0, 1.03, .035, .05), (3.10, ZT, 1.02, .02, .045))], T_)
    # ---- equipos dentro de la artesa: climatizador, armarios y travesanos
    pan = t == 'A3'; Q = 'equipo'; a, b = ym-2.25, ym+1.70
    P.box((-.76, a, ALTO-.05), (.76, b, 4.20), Q, .03); P.box((-.72, a+.10, 4.18), (.72, b-.10, ALTM), Q, .02)
    for y in (a+.75, a+1.95, b-.75):
        z = ALTM+.003
        if d2: lamina(P, [(x, y+k, z) for x, k in ((-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42))], '#uv', (0, 0, 1), UVR(tex.VEN))
    arm = [(ym+2.3, ym+3.9, .22), (ym+4.4, ym+5.7, .16)]+([] if pan else [(ym+6.2, ym+7.7, .24)])+([(ym-4.4, ym-2.7, .20)] if not CAB(t) else [(ym-4.3, ym-2.7, .22), (ym-6.6, ym-4.8, .16), (ym-8.9, ym-7.1, .24)])+([(ym-7.6, ym-5.2, .22)] if t in ('A4', 'A5') else [])
    for i, (p, q, h) in enumerate(arm):
        P.box((-.70, p, ALTO-.06), (.70, q, ALTO+h), Q if i % 2 == 0 else 'cofre', .025)
        if d2: lamina(P, [(x, y, ALTO+h+.003) for x, y in ((-.55, p+.12), (.55, p+.12), (.55, q-.12), (-.55, q-.12))], '#uv', (0, 0, 1), UVR(tex.REJ)) if i % 2 else P.box((-.60, (p+q)/2-.03, ALTO+h-.01), (.60, (p+q)/2+.03, ALTO+h+.018), Q, .004)
        if d1: [P.box((x-.03, y-.05, ALTO+h-.02), (x+.03, y+.05, ALTO+h+.012), 'acero', .003) for x in (-.6, .6) for y in (p+.2, q-.2)]
    if d2:
        for y in [ym+k for k in (2.1, 4.15, 5.95)]+([] if pan else [ym+7.85, ym-2.55, ym-4.55]): P.box((-.82, y-.03, 3.93), (.82, y+.03, 3.985), T_, .004)
        for s in (1, -1): P.tube([(s*.77, (y0 if not pan else ym-4.6)+.2, ALTO+.05), (s*.77, (y1 if not pan else ym+5.0)-.2, ALTO+.05)], .022, 6, 'cable')
    if pan:                                                             # alta tension entre los dos pantografos
        for e in (1, -1):
            r269.aislador(P, .30, e*4.95, .30, .07, ALTO, 4)
            if d2: P.tube([(.05, e*5.5, ALTO+.25), (.30, e*4.95, ALTO+.31), (.55, e*4.2, ALTO+.33), (.55, e*2.6, ALTO+.33)], .014, 6, 'oxido', bend=.06)
        P.box((-.55, -5.05, ALTO-.05), (.10, -4.55, ALTO+.26), 'cofre', .02)

# ================= BOGIES (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P, motor):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'; h = EMP/2; r = RR
    for s in (1, -1):
        X = (s, 0, 0); q = [(-1.66, .72), (-1.60, .86), (-1.36, .92), (-1.02, .91), (-.66, .78), (.66, .78), (1.02, .91), (1.36, .92), (1.60, .86), (1.66, .72), (1.36, .77), (1.05, .76), (.80, .62), (.62, .43), (-.62, .43), (-.80, .62), (-1.05, .76), (-1.36, .77)]
        P.prism(q, 'x', s*1.02, s*1.17, B, .010 if d1 else 0)
        # suspension secundaria neumatica, con su consola
        P.lathe((s*1.03, 0, .78), (0, 0, 1), [(.24, 0), (.285, .03), (.295, .07), (.27, .10), (.22, .125), (.22, .15)] if d2 else [(.28, 0), (.28, .15)], 22, 'goma'); P.box((s*.78, -.34, .74), (s*1.30, .34, .785), B, .01)
        if d2:
            for y in (-.50, .50): P.cyl((s*1.25, y, .40), (s*1.25, y, .68), .040, 10, B); P.cyl((s*1.25, y, .68), (s*1.25, y, .93), .024, 8, 'acero'); P.box((s*1.15, y-.05, .38), (s*1.29, y+.05, .43), B, .004)       # amortiguadores verticales
            P.cyl((s*1.29, -.36, .60), (s*1.29, .10, .60), .040, 10, B); P.cyl((s*1.29, .08, .60), (s*1.29, .36, .60), .024, 8, 'acero'); P.box((s*1.15, .32, .54), (s*1.33, .40, .74), B, .006)                       # antilazo
        for y in (-h, h):
            e = 1 if y > 0 else -1; c = s*1.10
            P.box((s*1.0, y-.15, r-.14), (s*1.20, y+.15, r+.17), B, .03); P.lathe((s*1.19, y, r), X, [(.135, 0), (.135, .05), (.105, .07), (.06, .075), (.055, .10), (0, .105)], 18, B)                  # caja de grasa
            for k in (1, -1):                                           # resortes de caucho en cuna
                P.prism([(y+k*.15, r+.16), (y+k*.15, r-.13), (y+k*.25, r-.10), (y+k*.30, r+.26), (y+k*.20, r+.30)][::k], 'x', s*1.02, s*1.18, 'goma')
                if d2: P.prism([(y+k*.25, r-.12), (y+k*.30, r-.12), (y+k*.36, r+.33), (y+k*.30, r+.33)][::k], 'x', s*1.03, s*1.17, B)
            if d1: [P.bolt((s*1.264, y+.082*cos(j*pi/3), r+.082*sin(j*pi/3)), X, .012, 'acero') for j in range(6)]
            if d2: P.tube([(s*1.12, y+e*.44, .80), (s*.95, y+e*(r+.10), .42), (s*.82, y+e*(r+.03), .10)], .018, 6, 'acero', bend=.08); P.box((s*1.02, y+e*.40, .66), (s*1.24, y+e*.62, .90), 'cofre', .015)      # arenero
            if d2: P.box((s*.79, y-e*(r+.11), r-.10), (s*.91, y-e*(r-.10), r+.14), 'hierro', .015)                                           # pinza sobre el disco de la rueda
            if d1: P.tube([(s*1.25, y, r+.10), (s*1.27, y-e*.16, r+.28), (s*1.17, y-e*.34, .80)], .011, 5, 'cable', bend=.06)
    for y in (-.36, .36): P.box((-1.04, y-.10, .46), (1.04, y+.10, .74), B, .015)
    P.box((-1.02, -.18, .80), (1.02, .18, .95), B, .02); P.cyl((0, 0, .48), (0, 0, .94), .13, 14, B)
    for y in (-1.63, 1.63): P.box((-1.04, y-.03, .74), (1.04, y+.03, .83), B, .006)
    if motor:
        for e in (1, -1): P.cyl((-.52*e, e*.66, .50), (.38*e, e*.66, .50), .24, 18, 'negro', bev=.03 if d1 else 0); P.box((-.46*e, e*.46, .52), (.32*e, e*.88, .72), 'negro', .03); P.prism([(e*.50, .34), (e*1.42, .24), (e*1.42, .66), (e*.60, .72)], 'x', .42*e, .60*e, B)
def eje(P):
    r440.RR['M'] = RR; r440.eje(P, 'M')
    for s in (1, -1): P.lathe((s*.885, 0, 0), (s, 0, 0), [(.20, 0), (.335, 0), (.335, .024), (.20, .024)], 32, 'disco')          # disco de freno en la cara de la rueda

# ================= MATERIALES Y MONTAJE =================
def materiales():
    def img(n, cs): i = bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name = cs; return i
    m = bpy.data.materials.new('M_Civia'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = []
    for f, cs in (('T_Civia_Color.png', 'sRGB'), ('T_Civia_Normal.png', 'Non-Color'), ('T_Civia_ORM.png', 'Non-Color')): q = N.new('ShaderNodeTexImage'); q.image = img(f, cs); t.append(q)
    nm = N.new('ShaderNodeNormalMap'); sp = N.new('ShaderNodeSeparateColor'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    for a, c in ((t[0].outputs[0], mx.inputs[6]), (va.outputs[0], mx.inputs[7]), (mx.outputs[2], b.inputs['Base Color']), (t[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal']), (t[2].outputs[0], sp.inputs[0]), (sp.outputs[1], b.inputs['Roughness']), (sp.outputs[2], b.inputs['Metallic'])): L.new(a, c)
    g = bpy.data.materials.new('M_Cristal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.016, .022, .026, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .58; g.surface_render_method = 'BLENDED'
    f = bpy.data.materials.new('M_Faro'); f.use_nodes = True; b = f.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .95, .86, 1); b.inputs['Emission Color'].default_value = (1, .88, .70, 1); b.inputs['Emission Strength'].default_value = .5
    MAT.update({'m': m, '$cristal': g, '$faro': f})

YPAN = LINT/2-1.44                                                       # pivote de los pantografos; el codo mira al centro del coche
BOG = {'A1': (1, 2), 'A2': (1,), 'A3': (2,), 'A4': (2,), 'A5': (2,)}    # bogies propios de cada coche: el compartido es del de delante
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link; ei = EI(t)
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_Civia_'+t, 2); cj = caja(t, lv); P = P3(lv); G = P3(lv)
    costados(P, G, t); bajos(P, t); techo(P, t); fuelle(P, t)
    if CAB(t): cabina(P, G, t)
    if lv < 2: interior(P, t)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2: hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{1 if k < 0 else 2}', puertas, t, s, k), s, k) for s in (1, -1) for k in (-1, 1)]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1(t)), (2, ei)): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    ejes = []; e0 = None
    for i in BOG[t]:
        b = pieza(f'Bogie_{i}', bogie, i == 2, M=Matrix.Translation((0, 0, -RR))); b.location = (0, -ei if i == 1 else ei, RR); b.parent = root
        for j, y in ((2*i-1, -EMP/2), (2*i, EMP/2)): e = copia(f'Eje_{j}', e0) if e0 else pieza(f'Eje_{j}', eje); e0 = e0 or e; e.parent = b; e.location = (0, y, 0); ejes.append(e)
    pan = []
    if t == 'A3':                                                       # los de la 269, con la base corrida a su sitio
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i in (1, 2):
            rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in q0]; dy = -YPAN-r269.YPB; rz.location = (0, dy if i == 1 else -dy, .03); rz.rotation_euler = (0, 0, 0 if i == 1 else pi)
            a, lo, up, hd = q; a.parent = lo.parent = rz; up.parent = lo; hd.parent = up; lo.location = (0, r269.YPB, r269.ZP); up.location = (0, r269.L1, 0); hd.location = (0, -r269.L2, 0); pan.append((lo, up, hd))
            for o, g in zip((lo, up, hd), r269.giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g                          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data                            # chapas de muchos lados: un solo tono, sin sombras triangulares
    uvd = det.data.uv_layers[0].data; u0, v0, v1 = tex.ROT[0]/tex.N, 1-tex.RY/tex.N, 1-tex.PASO/tex.N; bl = tex.sw('blanco')
    for p in det.data.polygons:
        q = uvd[p.loop_indices[0]].uv
        if (q.x > u0 and v0 < q.y < v1) or (abs(q.x-bl[0]) < 1e-4 and abs(q.y-bl[1]) < 1e-4):      # rotulos y piezas blancas, como la pintura de la caja
            for i in p.loop_indices: a[i].color = (1, 1, 1, 1)
        elif len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    for o in [cj]+[h_[0] for h_ in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))        # la pintura lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for e in ejes: pista(e, 'Ruedas_avance', 'rotation_euler', [(f, (2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        su = lambda u: u*u*(3-2*u)
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.065*su(min(1, (f-1)/12)), k*.72*su(max(0, (f-7)/39)), 0)) for f in (1, 4, 7, 10, 13, 16, 21, 26, 31, 36, 41, 46)])
        for k in range(len(pan)):
            fr = [[], [], []]
            for f in range(1, 122, 6):
                for L, g in zip(fr, r269.giros(math.radians(3+28*su((f-1)/120)))): L.append((f, g))
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', 'rotation_euler', L)
    col = bpy.data.collections.new(f'{t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{t} LOD{lv}', sum(tri.values()), tri, flush=True); return col

COCHES = ('A1', 'A4', 'A3', 'A5', 'A2')                                  # en el orden de la 465
def main():
    """python modelo.py [coche...] [LODn...] [sin_blend]"""
    t0 = time.time(); OUT = SAL+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); materiales(); arg = sys.argv[1:]; solo = [a for a in arg if a in COCHES] or list(COCHES); nv = [int(a[3]) for a in arg if a.startswith('LOD')] or [0, 1, 2]
    for lv in (0, 1, 2):
        if lv:                                                          # texturas mas pequenas en los niveles lejanos
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for t in solo if lv in nv else ():
            c = montar(t, lv)
            for o in bpy.data.objects: o.select_set(o.name in c.objects)
            pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_Civia_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:                                         # libera los nombres para el coche siguiente
                if not o.name.startswith('Renfe_Civia'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    if 'sin_blend' in arg: return
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    for lv in ('', '_LOD1', '_LOD2'):                                   # en el .blend aparece formada la 465: A1, A4, A3, A5 y A2 girado
        y = 0
        for t in COCHES:
            o = bpy.data.objects.get(f'Renfe_Civia_{t}{lv}'); a, b = (E1(t), EI(t)) if t != 'A2' else (EI(t), E1(t)); y += a
            if o: o.location.y = y-E1('A1'); o.rotation_euler.z = pi if t == 'A2' else 0
            y += b
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_Civia.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
