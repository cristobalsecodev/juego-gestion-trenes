"""AVE serie 100: cabeza motriz M y remolques R1, RP, RT, RC y R8, cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en la M; la puerta en los remolques), Z = 0 en la cabeza del carril. Izquierda del tren = +X.
Las medidas se toman desde el plano de enganche delantero (en la M, la punta del morro): Y = medida - E1. Es un tren articulado (ver docs/contrato_modelos.md)."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex, morro                                           # se cargan antes que la 440 para que sus funciones usen este atlas
from morro import SA, SB, linea, teja
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440); r269 = r440.r269
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista, UVR = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.pista, r440.UVR
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix()
assert r440.tex is tex and r269.tex is tex

# ---- longitudes publicadas: 22,130 la motriz, 21,845 los remolques extremos y 18,700 los intermedios
ART, EMP, RR, ZE = 18.70, 3.00, .46, 1.00; EXT = 21.845-ART              # distancia entre articulaciones, empate y saliente del remolque extremo
E1 = {'M': tex.YO, 'R1': EXT+ART/2, 'R8': EXT+ART/2, 'RP': ART/2, 'RT': ART/2, 'RC': ART/2}; E2 = {t: (22.130-tex.YO if t == 'M' else ART/2) for t in E1}
PIV = {'M': (-7., 7.), **{t: (-ART/2, ART/2) for t in E1 if t != 'M'}}; BOG = {'M': (1, 2), 'R1': (1, 2), 'R8': (1, 2), 'RP': (2,), 'RT': (2,), 'RC': ()}      # bogies que trae cada modelo
r440.RR.update(M=RR, R=RR); FU = .15                                    # del testero al plano de enganche
W = {'M': 2.814/2, 'R': 2.904/2}; INC = {'M': .1635, 'R': .084}; ZQ, ZF, ZT = tex.ZQ, tex.ZF, {'M': 3.37, 'R': tex.ZT}      # semiancho, inclinacion del costado sobre el quiebro y borde del techo
R_ = lambda t: 'M' if t == 'M' else 'R'
xs = lambda t, z: W[R_(t)]-max(0, z-ZQ)*INC[R_(t)]
ALTO_R = 3.50; ZS, ZC, FO = 1.25, 3.22, .075                            # techo de los remolques, suelo, cielo raso y grueso del costado
ZPA = 3.66                                                              # suelo del foso de los pantografos
# ---- costados de los remolques. d: centro desde el enganche delantero
GR = [(4.85+2.13*k, 1.43, 1.87, 2.50) for k in range(6)]; GE = [(9.75+2.10*k, 1.43, 1.87, 2.50) for k in range(5)]
VEN = {'RT': GR, 'RP': GR, 'R8': GE, 'R1': GE+[(8.05, .56, 1.87, 2.50), (3.05, .96, 2.20, 2.50), (4.22, .49, 2.20, 2.50), (3.05, .96, 2.75, 3.00), (4.22, .49, 2.75, 3.00)],
       'RC': [(15.30, 1.40, 1.89, 2.50), (13.10, 1.20, 1.89, 2.50), (10.95, 1.30, 1.89, 2.50)]+[(18.70-a, w, 2.73, 3.02) for a, w in ((3.58, 1.45), (5.85, 1.30), (7.92, 1.45), (10.15, 1.50), (12.20, 1.40))]}
PU = {'RT': ((3.0, -1),), 'RP': ((3.0, -1),), 'RC': ((2.7, -1),), 'R1': ((6.10, 1),), 'R8': ((1.20, 1), (5.65, 1))}; HOJA, ZU, ZD, CORRE = .57, 1.18, 3.15, 1.12          # puertas y hacia donde corren
CORTE = {'RT': 10.20, 'RP': 10.20, 'RC': 9.70, 'R1': 10.80, 'R8': 10.80}          # donde se refleja la textura del costado: un tramo sin huecos
INFO = {'RT': 1.80, 'RP': 1.80, 'RC': 1.45, 'R1': 4.98, 'R8': 4.72}; LOGO = {'RT': 17.55, 'RP': 17.55, 'RC': 17.55, 'R1': 20.65, 'R8': 20.65}
def uvl(t, y, z, tira=2): return tex.uv_lado(y, z, tira) if t == 'M' else tex.uv_lado(y+E1[t]-CORTE[t], z, 2)
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.001 if P.lv == 0 else 0), der, up, n)

# ================= CHAPA =================
def malla(C, G, uvf, eje=2.4):
    """rejilla de puntos (n, m, 3) con normales suaves hacia fuera del eje del coche"""
    G = np.array(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); s = np.sign((n*(G-[0, 0, eje])*[1, 0, 1]).sum(2, keepdims=True)); n *= np.where(s == 0, 1, s)
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1): q = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); C.cara([G[k] for k in q], [n[k] for k in q], [uvf(*k, G[k]) for k in q])
def costado(C, t, s, d0, d1, H, zt, tira, ini=None):
    """costado s entre las medidas d0 y d1, en dos paneles: recto hasta el quiebro e inclinado hasta zt. H: huecos en (d, z)"""
    y = lambda d: d-E1[t]; al = INC[R_(t)]
    for sup in (0, 1):
        za, zb = (ZQ, zt) if sup else (ZF, ZQ); ext = [(d0, za)]; hu = []
        for h in sorted(H, key=lambda h: h[0][0]):
            z0, z1 = min(p[1] for p in h), max(p[1] for p in h); a, b = min(p[0] for p in h), max(p[0] for p in h)
            if z1 <= za+1e-6 or z0 >= zb-1e-6: continue
            if z0 < ZQ < z1:                                            # el hueco cruza el quiebro
                if sup: ext += [(a, za)]+[(a, z1), (b, z1)]+[(b, za)]
                else: hu.append(('t', a, b, z0))
            else: hu.append(h)
        top = [(d1, zb)]
        for q in sorted([q for q in hu if q[0] == 't'], key=lambda q: -q[1]): top += [(q[2], zb), (q[2], q[3]), (q[1], q[3]), (q[1], zb)]
        ext += [(d1, za)]+top; ext += ini if sup and ini else [(d0, zb)]
        C.panel(ext, [q for q in hu if q[0] != 't'], lambda d, z: (s*xs(t, z), y(d), z), (s, 0, al if sup else 0), lambda d, z: uvl(t, y(d), z, tira))
def perfil_techo(lv):
    """medio techo de un remolque, del borde al eje: (x, z, desarrollo desde el eje)"""
    x0 = xs('RT', ZT['R']); n, m = ((5, 5), (3, 3), (1, 2))[lv]; r = .075; P = [(x0, ZT['R'])]+[(x0-r+r*cos(a), ZT['R']+.030*sin(a)) for a in [pi/2*k/n for k in range(1, n+1)]]; x1, z1 = P[-1]
    P += [(x1*(1-k/m), z1+(ALTO_R-z1)*(1-(1-k/m)**2)) for k in range(1, m+1)]; d = 0; Q = []
    for i in range(len(P)-1, -1, -1):
        d += math.dist(P[i], P[i+1]) if i < len(P)-1 else 0; Q.append((*P[i], d))
    return Q[::-1]
def fuelle(C, t, e, pf):
    """junta de goma negra del extremo e, hasta el plano de enganche; pf: medio contorno, de abajo al eje"""
    ye = e*(E1[t] if e < 0 else E2[t]); y0 = ye-e*FU; m = lambda q, d: (max(q[0]-d, 0), q[1]-(d if q[1] > 3.3 else 0)); F = ((0, .012), (.35, .05), (.65, .05), (1, .035))
    for s in (1, -1):
        for (ka, da), (kb, db) in zip(F, F[1:]):
            for p, q in zip(pf, pf[1:]):
                a, b, c, d = [V((s*r[0], y, r[1])) for r, y in ((m(p, da), y0+(ye-y0)*ka*.985), (m(p, db), y0+(ye-y0)*kb*.985), (m(q, db), y0+(ye-y0)*kb*.985), (m(q, da), y0+(ye-y0)*ka*.985))]; g = (b-a).cross(d-a); g = -g if g.dot(V((s*(1 if p[1] < 3.3 else .3), 0, 1 if q[1] > 3.3 else 0))) < 0 else g; C.cara([a, b, c, d], [g]*4, [tex.sw('goma')]*4)
        for y, d, o in ((y0, 0, 'visor'), (y0+(ye-y0)*.985, .035, 'negro')): C.panel([(0, pf[0][1])]+[m(q, d) for q in pf], [], lambda x, z: (s*x, y, z), (0, e, 0), lambda x, z: tex.sw(o))
def falda(P, t, s, sup, inf):
    """faldon curvado entre las medidas de su borde alto y las del bajo, con cantos y fondo"""
    w = W[R_(t)]; F = ((ZF, w), (.70, w-.035), (.46, w-.105), (.27, w-.195)) if P.lv < 2 else ((ZF, w), (.27, w-.195)); z0, z1 = ZF, .27; k = lambda z: (z0-z)/(z0-z1); y = lambda i, z: sup[i]+(inf[i]-sup[i])*k(z)-E1[t]
    for (za, xa), (zb, xb) in zip(F, F[1:]):
        q = [(s*xa, y(0, za), za), (s*xa, y(1, za), za), (s*xb, y(1, zb), zb), (s*xb, y(0, zb), zb)]
        for s1 in ((sup[0], CORTE[t]), (CORTE[t], sup[1])) if t != 'M' and sup[0] < CORTE[t] < sup[1] else (sup,):
            c0, c1 = s1[0]-E1[t], s1[1]-E1[t]; q = [(s*x_, y(0, z_) if i_ == 0 and s1[0] == sup[0] else y(1, z_) if i_ and s1[1] == sup[1] else (c0, c1)[i_], z_) for i_, x_, z_ in ((0, xa, za), (1, xa, za), (1, xb, zb), (0, xb, zb))]; lamina(P, q, '#uv', (s, 0, -.2), [uvl(t, p[1], p[2], 0 if s1[1]-E1[t] < tex.YC else 1) for p in q])
            if P.lv < 2: lamina(P, [(p[0]-s*.03, p[1], p[2]) for p in q], 'negro', (-s, 0, .2))
    for i, o in ((0, -1), (1, 1)): lamina(P, [(s*x, y(i, z), z) for z, x in F]+[(s*(x-.12), y(i, z), z) for z, x in F[::-1]], 'faldon', (0, o, 0))
def panza(P, t, sup, inf):
    """bajos carenados: fondo plano entre los faldones y mamparas inclinadas en sus extremos"""
    w = W[R_(t)]-.20; y = lambda d: d-E1[t]; lamina(P, [(-w, y(inf[0]), .275), (w, y(inf[0]), .275), (w, y(inf[1]), .275), (-w, y(inf[1]), .275)], 'faldon', (0, 0, -1)); w += .06
    for i, o in ((0, -1), (1, 1)): lamina(P, [(-w, y(inf[i]), .275), (w, y(inf[i]), .275), (w, y(sup[i]), ZF), (-w, y(sup[i]), ZF)], 'negro', (0, o, 0))

# ================= MORRO =================
BOCA = [(1.407, 3.62, .925), (1.395, 3.559, .909), (1.383, 3.388, .847), (1.365, 3.237, .771), (1.338, 3.107, .662), (1.306, 3.003, .55), (1.245, 2.872, .386), (1.191, 2.786, .256), (1.179, 2.757, .225)]          # borde delantero del hueco del bogie
def pared(s, S, uv, o=0.): p = S(uv[:, 0], uv[:, 1])+o*S.nor(uv[:, 0], uv[:, 1]) if o else S(uv[:, 0], uv[:, 1]); return [V((s*a, b-tex.YO, c)) for a, b, c in p]
def junquillo(P, s, S, uv, w, h, col):
    """marco que sigue la superficie alrededor de un hueco: w hacia dentro y hacia fuera, h de resalte"""
    p = pared(s, S, uv); n = [V((s*a, b, c)) for a, b, c in S.nor(uv[:, 0], uv[:, 1])]; c = sum(p, V())/len(p); L = len(p); r = [[], [], [], []]
    for i in range(L): d = (p[(i+1) % L]-p[i-1]).cross(n[i]).normalized(); d = d if d.dot(p[i]-c) > 0 else -d; [q.append(p[i]+d*a+n[i]*b) for q, a, b in zip(r, (-w[0], -w[0], w[1], w[1]), (-.02, h, h, -.004))]
    P.add([v for q in r for v in q], [(i*L+j, i*L+(j+1) % L, ((i+1) % 4)*L+(j+1) % L, ((i+1) % 4)*L+j) for i in range(4) for j in range(L)], col)
def nariz(C, G, P):
    lv = P.lv; d2 = lv < 2; pa = (.05, .12, .3)[lv]; bo = SA.inv(BOCA); bo[0, 0] = 1; bo[-1, 1] = 0; bo = np.vstack([bo, [(1, 0)]]); fa = linea('faro', SA, pa); lu = linea('luz', SB, pa); lu[[0, -1], 0] = 0; pb, ve = linea('parabrisas', SB, pa*2), linea('ventana', SB, pa)
    for S, n, polis, uvf in ((SA, ((36, 28), (16, 13), (9, 8))[lv], [bo]+([fa] if d2 else []), None), (SB, ((20, 24), (10, 11), (5, 6))[lv], [pb, ve, lu] if d2 else [], 1)):
        uv, tri, tag = teja(S, *n, polis); p, N = S(*uv.T), S.nor(*uv.T); N[uv[:, 0] < 1e-6, 0] = 0
        for s in (1, -1):
            q = [V((s*a, b-tex.YO, c)) for a, b, c in p]; m = [V((s*a, b, c)) for a, b, c in N]; U = [tex.uv_cabina(a, b) if uvf else tex.uv_morro(a, b, s) for a, b in uv]
            for f, k in zip(tri, tag):
                if S is SA and k == 0: continue
                if k >= 0: lamina(G, [q[i]-m[i]*.004 for i in f], '$cristal', sum((m[i] for i in f), V())); continue
                C.cara([q[i] for i in f], [m[i] for i in f], [U[i] for i in f])
                if S is SB and d2: lamina(P, [q[i]-m[i]*.05 for i in f], 'forro', -m[f[0]])          # forro de la cabina
    for s in (1, -1):
        if d2:                                                          # opticas: caja negra, faro blanco y piloto rojo
            p = pared(s, SA, fa); c = sum(p, V())/len(p); b = [c+(v-c)*.96+V((0, .13, -.005)) for v in p]; lamina(P, b, 'negro', (0, -1, 0))
            for i in range(len(p)): j = (i+1) % len(p); lamina(P, [p[i], p[j], b[j], b[i]], 'negro', c-p[i])
            for x, y, z, r, k in ((.835, .885, 1.705, .072, '$faro'), (.615, .725, 1.700, .064, 'optroja')):
                o = V((s*x, y-tex.YO+.055, z)); d = V((s*.10, -1, .10)).normalized(); P.lathe(o, d, [(r+.012, -.03), (r+.012, .012), (r, .016), (r-.006, .004)], 20, 'alu', False); P.lathe(o, d, [(r, -.005), (r*.6, .010), (0, .016)], 18, k)
            junquillo(P, s, SA, fa, (.006, .010), .003, 'visor'); junquillo(P, s, SB, pb, (.012, .022), .010, 'alu'); junquillo(P, s, SB, ve, (.006, .014), .006, 'goma')
    e = SA(np.linspace(0, .86, 12 if lv == 0 else 6), np.zeros(12 if lv == 0 else 6)); L = [V((-a, b-tex.YO, c)) for a, b, c in e[::-1]]+[V((a, b-tex.YO, c)) for a, b, c in e[1:]]; P.tube([v+V((0, .03, -.005)) for v in L], .030, 8, 'negro')          # labio inferior
    w = [V((v.x*.97, v.y+.05, .235)) for v in L]; lamina(P, w, 'negro', (0, 0, -1)); lamina(P, [(-1.18, 2.80-tex.YO, .24), (1.18, 2.80-tex.YO, .24), (1.38, 3.60-tex.YO, .93), (-1.38, 3.60-tex.YO, .93)], 'negro', (0, 1, -.5))
    # ---- rejilla de agujeros entre los faros
    a, b, c, d = [V(q) for q in morro.LIN['rejilla']]; nx, nz = (8, 4) if lv == 0 else (4, 2) if lv == 1 else (2, 1)
    def pt(i, j): p = (a*(1-i)+b*i)*(1-j)+(d*(1-i)+c*i)*j; q = SA.inv([(abs(p.x), p.y, p.z)]); o = (SA(*q.T)+(.004 if d2 else .008)*SA.nor(*q.T))[0]; return V((-o[0] if p.x > 0 else o[0], o[1]-tex.YO, o[2]))          # de izquierda a derecha segun se mira
    for i in range(nx):
        for j in range(nz): k = [(i/nx, (j+1)/nz), ((i+1)/nx, (j+1)/nz), ((i+1)/nx, j/nz), (i/nx, j/nz)]; lamina(P, [pt(*q) for q in k], '#uv', (0, -1, .5), [tex.uv_rect(tex.REJ, q[0], 1-q[1]) for q in k])
    # ---- toma de aire bajo el parabrisas
    X = np.linspace(-1.255, 1.255, 21 if lv == 0 else 11 if lv == 1 else 7); vi = np.array(morro.LIN['visera']); Bz = lambda x, z: next(p for p in [SB(*SB.inv([(abs(x), yy, z)]).T)[0] for yy in (np.interp(abs(x), (0, 1.055, 1.25), (2.63, 2.93, 3.12)),)])
    lo = [V((x, np.interp(abs(x), vi[:, 0], vi[:, 1])-tex.YO, np.interp(abs(x), vi[:, 0], vi[:, 2]))) for x in X]; hi = []
    for x in X: p = Bz(x, 2.70-.05*max(0, abs(x)-1.05)/.2); hi.append(V((x, p[1]-tex.YO+.01, p[2]+.004)))
    fr = [a+(b-a)*.22+V((0, -.075*(1-(abs(a.x)/1.255)**6)-.01, .055)) for a, b in zip(lo, hi)]; f0 = [a+V((0, -.012, .012)) for a in lo]; f1 = [a.lerp(b, .80) for a, b in zip(f0, fr)]
    for i in range(len(X)-1):
        ce = abs(X[i]+X[i+1])/2 < .82 and d2
        for A, B, k in ((fr, hi, 'visor'), (f0, f1, 'negro' if ce else 'visor'), (f1, fr, 'visor'), (lo, f0, 'visor')):
            o = V((0, .10, 0)) if k == 'negro' else V(); lamina(P, [A[i]+o, A[i+1]+o, B[i+1]+o, B[i]+o], k, (0, -1, .8))
        if ce: lamina(P, [f1[i], f1[i+1], f1[i+1]+V((0, .1, 0)), f1[i]+V((0, .1, 0))], 'negro', (0, 0, -1)); lamina(P, [f0[i], f0[i+1], f0[i+1]+V((0, .1, 0)), f0[i]+V((0, .1, 0))], 'visor', (0, 0, 1))
    if d2:
        at = lambda L, x: V([np.interp(x, X, [v[k] for v in L]) for k in range(3)])
        for x in (-.83, -.50, -.20, .20, .50, .83): a, b = at(f0, x), at(f1, x); P.prism([(a.y, a.z), (a.y+.10, a.z), (b.y+.10, b.z), (b.y, b.z)], 'x', x-.008, x+.008, 'visor')
        for s in (1, -1):                                               # limpiaparabrisas
            f = lambda x, z, o: (lambda q: V((s*q[0], q[1]-tex.YO, q[2])))((lambda uv: (SB(*uv.T)+o*SB.nor(*uv.T))[0])(SB.inv([(x, np.interp(z, (2.70, 3.19), (2.62, 3.30))+.32*max(0, x-.15), z)])))
            P.cyl(f(.62, 2.72, -.01), f(.62, 2.72, .045), .020, 8, 'negro'); P.tube([f(.62, 2.72, .04), f(.93, 2.96, .035)], .011, 6, 'negro'); P.tube([f(.98, 2.76, .018), f(.90, 3.14, .018)], .009, 5, 'goma')
    # ---- tirador de la boca del enganche
    P.box((-.05, .075-tex.YO, .70), (.05, .16-tex.YO, .80), 'negro', 0); P.viga((.01, .10-tex.YO, .755), (.13, .02-tex.YO, .70), .035, .020, (0, -1, 0), 'acero', .003) if d2 else None
def cabina(P):
    """interior del puesto de conduccion y faro alto"""
    if P.lv > 1: return
    Y = lambda d: d-tex.YO; P.box((-1.12, Y(3.05), 1.45), (1.12, Y(3.55), 2.30), 'mesa', .04); P.box((-1.0, Y(2.80), 2.30), (1.0, Y(3.40), 2.44), 'mesa', .04); P.box((-.45, Y(3.0), 2.42), (.45, Y(3.10), 2.60), 'negro', .02)
    P.box((-.28, Y(4.05), 1.75), (.28, Y(4.55), 1.90), 'asiento', .04); P.box((-.27, Y(4.50), 1.88), (.27, Y(4.62), 2.62), 'asiento', .04); P.box((-.15, Y(4.50), 2.64), (.15, Y(4.60), 2.84), 'asiento', .04); P.cyl((0, Y(4.3), 1.30), (0, Y(4.3), 1.76), .06, 10, 'negro')
    lamina(P, [(-1.36, Y(4.95), 1.3), (1.36, Y(4.95), 1.3), (1.36, Y(4.95), 2.60), (1.20, Y(4.95), 3.40), (.6, Y(4.95), 3.72), (-.6, Y(4.95), 3.72), (-1.20, Y(4.95), 3.40), (-1.36, Y(4.95), 2.60)], 'amarillo', (0, -1, 0)); P.box((-.35, Y(4.90), 1.3), (.35, Y(4.94), 3.2), 'forro', .01)
    lamina(P, [(-1.36, Y(2.9), 1.30), (1.36, Y(2.9), 1.30), (1.36, Y(4.95), 1.30), (-1.36, Y(4.95), 1.30)], 'suelo', (0, 0, 1))
    for s in (1, -1): lamina(P, [(s*1.36, Y(3.4), 1.3), (s*1.36, Y(4.95), 1.3), (s*1.34, Y(4.95), 2.6), (s*1.34, Y(3.62), 2.6)], 'forro', (-s, 0, 0)); lamina(P, [(s*1.33, Y(3.65), 2.6), (s*1.33, Y(4.95), 2.6), (s*1.21, Y(4.95), 3.35), (s*1.21, Y(4.19), 3.35)], 'forro', (-s, 0, 0))
    P.box((-.38, Y(3.96), 3.42), (.38, Y(4.22), 3.50), 'forro', 0)
    for x in (-.12, .12): P.lathe((x, Y(4.03), 3.50), (0, -.75, .66), [(.085, -.02), (.085, .02), (.06, .03), (0, .035)], 16, '$faro')

# ================= CABEZA MOTRIZ =================
SEC = lambda D, lv: [(1.286, 3.37), (1.12, 3.95)]+[(x, z+.07*min(1, max(0, (D-13.25)/3.3))) for x, z in (((1.085, 4.005), (1.035, 4.040), (.94, 4.065), (.80, 4.080), (.40, 4.096), (0, 4.10)) if lv < 2 else ((1.02, 4.05), (.80, 4.08), (0, 4.10)))]          # medio techo tras la cabina: costado inclinado, canto y cubierta
def caja_m(C, G, P):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda d: d-tex.YO; DF = 22.13-FU; nariz(C, G, P); cabina(P); UT = lambda y, k: tex.uv_techo(y, k, True)
    puerta = [[(5.50, 1.24), (6.15, 1.24), (6.15, 3.08), (5.50, 3.08)]] if d2 else []
    for s in (1, -1):
        costado(C, 'M', s, 3.62, 18.23, puerta, ZT['M'], 0, ini=[(p[1], p[2]) for p in SB(np.ones(9), np.linspace(1, 0, 9))[:-1]]); costado(C, 'M', s, 18.23, DF, [], ZT['M'], 1); X = (s, 0, 0)
        if d2:                                                          # puerta de la cabina, algo metida, con sus pasamanos
            S = lambda d, z, o=0.: V((s*(xs('M', z)+o), Y(d), z))
            for a, b in ((1.24, ZQ), (ZQ, 3.08)): q = [(5.50, a), (6.15, a), (6.15, b), (5.50, b)]; lamina(P, [S(*p, -.015) for p in q], '#uv', X, [tex.uv_lado(Y(5.60 if p[0] < 5.8 else 6.05), min(p[1], 3.0), 0) for p in q])
            for d, o in ((5.50, 1), (6.15, -1)): lamina(P, [S(d, 1.24), S(d, ZQ), S(d, 3.08), S(d, 3.08, -.015), S(d, ZQ, -.015), S(d, 1.24, -.015)], 'goma', (0, o, 0))
            for z, o in ((1.24, 1), (3.08, -1)): lamina(P, [S(5.5, z), S(6.15, z), S(6.15, z, -.015), S(5.5, z, -.015)], 'goma', (0, 0, o))
            for d in (5.43, 6.22): P.box(S(d-.035, 1.32, -.02), S(d+.035, 2.56, .0015), 'inox', 0); P.tube([S(d, 1.36, 0), S(d, 1.36, .022), S(d, 2.52, .022), S(d, 2.52, 0)], .011, 7, 'acero', bend=.02, seg=2)
            P.box(S(6.02, 1.98, -.02), S(6.10, 2.02, .004), 'acero', .003); P.box(S(5.55, ZF-.06, -.10), S(6.10, ZF-.02, .015), 'acero', .003)
        # ---- transicion de la cabina al techo de los ventiladores
        n = (10, 5, 3)[lv]; u = np.linspace(0, 1, 60); bt = SB(u, np.ones(60)); m = len(SEC(7, lv)); xq = [1.286, 1.215, 1.13, 1.06, .97, .82, .42, 0] if d2 else [1.286, 1.215, 1.08, .82, 0]; r0 = np.array([[np.interp(x, bt[:, 0], bt[:, k]) if 0 < x < 1.286 else bt[0 if x == 0 else -1, k] for k in range(3)] for x in xq]); r0[1:, 1] -= .02; r0[1:, 2] -= .003; r1 = np.array([(x, 6.70, z) for x, z in SEC(6.7, lv)]); g = []
        for t in np.linspace(0, 1, n+1): w = t*(1.25-.25*t); q = r0*(1-w)+r1*w; q[:, 1] = r0[:, 1]*(1-t)+r1[:, 1]*t; q[0, 0] = xs('M', q[0, 2]); g.append(q)
        g = np.array(g); malla(C, g*[s, 1, 1]-[0, tex.YO, 0], lambda i, j, p: UT(p[1], min(1.6, abs(p[0])*1.02+(m-1 == 0))))
        lamina(P, [V((s*p[0], p[1]-tex.YO, p[2])) for p in g[:, 0]]+[V((s*xs('M', 3.35), Y(6.70), 3.35)), V((s*xs('M', 3.335), Y(4.157), 3.335))], 'carena', X)          # remate con el blanco
        # ---- ventiladores: ocho huecos con lamas entre montantes
        F = lambda d, k, o=0.: V((s*(1.286-.166*k+o*.96), Y(d), 3.37+.58*k+o*.27)); bor = (6.73, 7.45, 8.20, 8.90, 9.63, 10.40, 11.30, 12.22, 13.20)
        if d2:
            lamina(P, [F(6.72, .02, -.10), F(13.22, .02, -.10), F(13.22, .99, -.10), F(6.72, .99, -.10)], 'negro', X)
            for k in range(9 if d1 else 5): h = .06+.88*k/(8 if d1 else 4); P.viga(F(6.74, h, -.045), F(13.18, h, -.045), .030, .016, (s*.7, 0, .7), 'rejaleta', 0)
            for d in bor: P.viga(F(d, .0, -.035), F(d, .985, -.035), .085, .075, X, 'rejaleta', .004)
            for k in (.015, .985): P.viga(F(6.70, k, -.03), F(13.25, k, -.03), .035, .06, X, 'carena', 0)
        else: q = [F(6.70, 0), F(13.25, 0), F(13.25, 1), F(6.70, 1)]; lamina(P, q, 'lama', X); lamina(P, [F(6.75, .05, .008), F(13.2, .05, .008), F(13.2, .95, .008), F(6.75, .95, .008)], 'negro', X)
        for d, o in ((6.70, 1), (13.25, -1)): lamina(P, [F(d, 0), F(d, 1), F(d, 1, -.12), F(d, 0, -.12)], 'carena', (0, o, 0))
        # ---- costado alto de atras, con la ranura y la muesca de los pantografos
        nz = .73; k = lambda z: (z-3.37)/.58; ext = [(13.25, 0), (DF, 0), (DF, 1)]+([(19.50, 1), (19.40, nz), (18.30, nz), (18.20, 1)] if d2 else [])+[(13.25, 1)]; ra = [[(13.62, .72), (16.48, .72), (16.48, .95), (13.62, .95)]] if d2 else []
        C.panel(ext, ra, lambda d, h: F(d, h), (s*.96, 0, .27), lambda d, h: UT(Y(d), 1.30-.28*h)); 
        if d2:
            panel(P, ext, ra, lambda d, h: F(d, h, -.012), 'negro', (-s, 0, -.2)); lamina(P, [F(13.6, .66, -.14), F(16.5, .66, -.14), F(16.5, .99, -.14), F(13.6, .99, -.14)], 'negro', X)
            for d in (13.9, 14.55, 15.2, 15.85): P.box(F(d, .74, -.10), F(d+.34, .93, -.06), 'aislador' if d < 14.5 else 'hierro', .01)
        # ---- canto y cubierta
        for a, b, hasta in ((6.70, 13.25, 0), (13.25, 16.55, 0), *(((16.55, 18.20, 1), (19.50, 21.80, 1)) if d2 else ((16.55, 21.80, 1),)), (21.80, DF, 0)):
            sa, sb = SEC(a, lv), SEC(b, lv); q = range(1, len(sa)-(2 if d2 and hasta else 1 if hasta else 0)); malla(C, [[(s*sc[i][0], Y(d), sc[i][1]) for i in q] for d, sc in ((a, sa), (b, sb))], lambda i, j, p: UT(p[1], abs(p[0])*1.02))
            if hasta: x, z = sa[q[-1]]; z2 = sb[q[-1]][1]; lamina(P, [(s*x, Y(a), z), (s*x, Y(b), z2), (s*x, Y(b), ZPA), (s*x, Y(a), ZPA)], 'negro', (-s, 0, 0)); [lamina(P, [(s*(1.286-.166*k), Y(e), 3.37+.58*k) for k in (.73, 1)]+[(s*c[0], Y(e), c[1]) for c in SEC(e, lv)[2:q[-1]+1]]+[(s*x, Y(e), 3.79)], 'carena', (0, o, 0)) for e, o in ((18.20, 1), (19.50, -1)) if e in (a, b) and d2]
    lamina(P, [(-1.19, Y(16.55), ZPA), (1.19, Y(16.55), ZPA), (1.19, Y(21.80), ZPA), (-1.19, Y(21.80), ZPA)], 'visor', (0, 0, 1))
    for e, o in ((16.55, 1), (21.80, -1)): lamina(P, [(-.94, Y(e), ZPA), (.94, Y(e), ZPA)]+[(x, Y(e), z) for x, z in SEC(e, lv)[-3 if d2 else -2:]]+[(-x, Y(e), z) for x, z in SEC(e, lv)[-2:(-4 if d2 else -3):-1]], 'negro', (0, o, 0))
    pf = [(W['M'], .40), (W['M'], ZQ)]+SEC(22, lv); fuelle(C, 'M', 1, pf)
    if d2:                                                              # antena, registros y aisladores del techo
        P.cyl((.05, Y(6.1), 4.0), (.05, Y(6.1), 4.17), .035, 10, 'negro', r2=.022)
        for y in (17.2, 19.7, 21.45): [r269.aislador(P, x, Y(y), .20, .07, ZPA, 4) for x in (-.62, .62)]
        P.tube([(.62, Y(17.2), ZPA+.21), (.66, Y(18.4), ZPA+.24), (.62, Y(19.7), ZPA+.21), (.62, Y(21.45), ZPA+.21)], .018, 7, 'cable', bend=.1); P.tube([(-.62, Y(17.2), ZPA+.21), (-.62, Y(21.45), ZPA+.21)], .016, 7, 'oxido')
        P.box((-1.02, Y(18.45), ZPA), (-.78, Y(19.25), ZPA+.22), 'hierro', .02); P.box((.80, Y(18.5), ZPA), (1.02, Y(19.2), ZPA+.18), 'cofre', .02)
    # ---- faldones y bajos
    sup, inf = (7.20, 17.05), (6.80, 15.75)
    for s in (1, -1): falda(P, 'M', s, sup, inf); falda(P, 'M', s, (20.85, DF), (20.45, 21.45))
    panza(P, 'M', sup, inf); lamina(P, [(-1.39, Y(3.4), ZF+.012), (1.39, Y(3.4), ZF+.012), (1.39, Y(DF), ZF+.012), (-1.39, Y(DF), ZF+.012)], 'negro', (0, 0, -1))

# ================= REMOLQUES =================
def caja_r(C, G, P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Lg = E1[t]+E2[t]; Y = lambda d: d-E1[t]; K = perfil_techo(lv); ext = t in ('R1', 'R8'); nr = (5, 2, 1)[lv]
    hv = lambda v: rr((v[0]-v[1]/2, v[2]), (v[0]+v[1]/2, v[3]), .075 if v[1] > .6 else .06, (4, 2, 1)[lv]); hp = lambda c: [(c-HOJA, ZU), (c+HOJA, ZU), (c+HOJA, ZD), (c-HOJA, ZD)]; HV = [hv(v) for v in VEN[t]] if d2 else []; HP = [hp(c) for c, _ in PU[t]] if d2 else []
    for s in (1, -1):
        S = lambda d, z, o=0.: V((s*(xs(t, z)+o), Y(d), z)); X = (s, 0, 0); der = (0, s, 0); up = lambda z: (-s*INC['R'], 0, 1) if z > ZQ else (0, 0, 1); nm = lambda z: (s, 0, INC['R']) if z > ZQ else X
        for a, b in ((FU, CORTE[t]), (CORTE[t], Lg-FU)): f = lambda h: a < sum(p[0] for p in h)/len(h) < b; assert all(min(p[0] for p in h) > a and max(p[0] for p in h) < b or not f(h) for h in HV+HP), t; costado(C, t, s, a, b, [h for h in HV+HP if f(h)], ZT['R'], 2)
        for a, b in ((FU, CORTE[t]), (CORTE[t], Lg-FU)): malla(C, [[(s*x, Y(d), z) for x, z, _ in K] for d in (a, b)], lambda i, j, p: tex.uv_techo(p[1]+E1[t]-CORTE[t], K[j][2]))
        for v, h in zip(VEN[t], [hv(v) for v in VEN[t]]):               # ventanas enrasadas, con su junta negra
            if d2: marco(P, h, S, -.014, .010, -.03, .002, 'goma'); lamina(G, [S(d, z, -.003) for d, z in h], '$cristal', nm(v[2]))
            else: lamina(P, [S(d, z, .006) for d, z in h], 'vidrio', nm(v[2]))
        for c, k in PU[t]:                                              # jambas, peldano y dintel
            if d2:
                for d, o in ((c-HOJA, 1), (c+HOJA, -1)): lamina(P, [S(d, ZU), S(d, ZQ), S(d, ZD), S(d, ZD, -.10), S(d, ZQ, -.10), S(d, ZU, -.10)], 'forro', (0, o, 0))
                for z, o, m in ((ZU, 1, 'acero'), (ZD, -1, 'forro')): lamina(P, [S(c-HOJA, z), S(c+HOJA, z), S(c+HOJA, z, -.10), S(c-HOJA, z, -.10)], m, (0, 0, o))
                a = c-k*(HOJA+.10); P.box(S(a-.10, 1.555, -.01), S(a+.10, 1.585, .012), 'gris', .003); P.box(S(c-HOJA-.05, ZD+.085, -.01), S(c+HOJA+.05, ZD+.10, .010), 'gris', 0)          # tirador y vierteaguas
            else:
                for d in (c-HOJA, c+HOJA): lamina(P, [S(d-.008, ZU, .004), S(d+.008, ZU, .004), S(d+.008, ZD-.4, .004), S(d-.008, ZD-.4, .004)], 'negro', X)
                lamina(P, [S(d, z, .006) for d, z in rr((c-.13, 1.86), (c+.13, 2.47), 0, 1)], 'vidrio', X)
        L = LOGO[t]; rotulo(P, 'renfe', S(L, 3.02, .002), der, up(3), nm(3)); rotulo(P, 'ave', S(L+(.05 if s > 0 else -.05), 2.745, .002), der, up(3), nm(3))
        if d2: rotulo(P, 'panel', S(INFO[t], 2.27, .002), der, up(0), X); rotulo(P, 'registro', S(Lg-1.25, 1.42, .002), der, up(0), X); rotulo(P, 'mandos', S(Lg-.42, 1.33, .002), der, up(0), X); rotulo(P, 'mandos', S(.40, 1.33, .002), der, up(0), X)
        # ---- faldones: entre bogies y las aletas junto a los enganches
        a, b = ((5.15, 5.50) if ext else (2.10, 2.45)), (Lg-2.10, Lg-2.45); sup, inf = (a[0], b[0]), (a[1], b[1]); falda(P, t, s, sup, inf)
        w = W['R']
        for q in ((Lg-.62, Lg-.20),)+(() if ext else ((.20, .62),)): P.box((s*(w-.05), Y(q[0]), .50), (s*(w-.004), Y(q[1]), ZF+.004), 'faldon', .008)
        if ext: falda(P, t, s, (FU, 1.10), (-.45, .72))
    panza(P, t, sup, inf); lamina(P, [(-1.43, Y(FU), ZF+.012), (1.43, Y(FU), ZF+.012), (1.43, Y(Lg-FU), ZF+.012), (-1.43, Y(Lg-FU), ZF+.012)], 'negro', (0, 0, -1))
    pf = [(W['R'], .62), (W['R'], ZQ)]+[(x, z) for x, z, _ in K]
    for e in (-1, 1): fuelle(C, t, e, pf)
    # ---- techo: canaleta central y conexion de alta tension de coche a coche
    f0 = 6.55 if ext else .30
    if d2: P.prism([(.10, ALTO_R-.03), (.26, ALTO_R-.03), (.24, ALTO_R+.030), (.12, ALTO_R+.030)], 'y', Y(f0), Y(Lg-.95), 'techo')
    for e, d in ((1, Lg),)+(() if ext else ((-1, 0.),)):
        q = lambda a: Y(d-e*a)
        if d2:
            P.box((.02, min(q(.62), q(.98)), ALTO_R-.02), (.36, max(q(.62), q(.98)), ALTO_R+.05), 'visor', .01); r269.aislador(P, .18, q(.80), .12, .06, ALTO_R+.04, 3); P.tube([(.18, q(.80), ALTO_R+.17), (.18, q(.45), ALTO_R+.22), (.18, q(.12), ALTO_R+.17), (.18, q(.004), ALTO_R+.165)], .030, 8, 'piloto', bend=.12)
            for x in (-.75, .75): P.box((x-.10, min(q(.35), q(.55)), ALTO_R-.05), (x+.10, max(q(.35), q(.55)), ALTO_R+.012), 'lama', .01)
        else: P.box((.08, min(q(.1), q(.9)), ALTO_R-.02), (.28, max(q(.1), q(.9)), ALTO_R+.14), 'aislador', 0)
    if ext:                                                             # carenado que prolonga el de la motriz
        n = (12, 7, 4)[lv]; se = [(1.31, 3.40), *SEC(22, lv)[1:]]; ds = [FU, 1.5, 3.1]+[3.1+3.45*sin(pi/2*k/n) for k in range(1, n+1)]; g = []
        for d in ds: k = max(0., (d-3.1)/3.45); h = math.sqrt(max(0, 1-k**2.4)); g.append([(x*(1-.42*k**3), Y(d-(.0 if x > 1.2 else 0)), 3.40+(z-3.40)*h) for x, z in se])
        for s in (1, -1): malla(C, np.array([[(s*x, y, z) for x, y, z in q[:2]] for q in g]), lambda i, j, p: tex.sw('carena')); malla(C, np.array([[(s*x, y, z) for x, y, z in q[1:]] for q in g]), lambda i, j, p: tex.sw('carena'))
        ye = Y(FU); lamina(P, [(x, ye, z) for x, z in se]+[(-x, ye, z) for x, z in se[-2::-1]], 'visor', (0, -1, 0)); m = [(max(x-.05, 0), z-.05) for x, z in se]; P.loft([[V((x, y, z)) for x, z in m]+[V((-x, y, z)) for x, z in m[-2::-1]] for y in (ye, Y(.003))], 'goma')
def puertas(P, t, s, k):
    """hojas del costado s que corren hacia el extremo k: salen y se deslizan por fuera"""
    S = lambda d, z, o=0.: V((s*(xs(t, z)-.002+o), d-E1[t], z)); X = (s, 0, 0)
    for c, kk in PU[t]:
        if kk != k: continue
        a, b = c-HOJA+.006, c+HOJA-.006; q = rr((c-.13, 1.86), (c+.13, 2.47), .125, (5, 3, 1)[P.lv])
        for za, zb, H in ((ZU+.006, ZQ, [q]), (ZQ, ZD-.006, [])): e = [(a, za), (b, za), (b, zb), (a, zb)]; panel(P, e, H, S, None, (s, 0, INC['R'] if za > 2 else 0), lambda d, z: uvl(t, d-E1[t], z)); panel(P, e, H, lambda d, z: S(d, z, -.045), 'forro', (-s, 0, 0))
        for d, o in ((a, -1), (b, 1)): lamina(P, [S(d, ZU+.006), S(d, ZQ), S(d, ZD-.006), S(d, ZD-.006, -.045), S(d, ZQ, -.045), S(d, ZU+.006, -.045)], 'goma', (0, o, 0))
        for z, o in ((ZU+.006, -1), (ZD-.006, 1)): lamina(P, [S(a, z), S(b, z), S(b, z, -.045), S(a, z, -.045)], 'goma', (0, 0, o))
        marco(P, q, S, -.012, .010, -.03, .003, 'goma'); lamina(P, [S(d, z, -.004) for d, z in q], '$cristal', X)
        P.box(S(c-k*(HOJA-.10)-.03, 1.50, -.01), S(c-k*(HOJA-.10)+.03, 1.64, .006), 'visor', .003)
FILAS = {'RT': (4.12, 16.35, 14, 2), 'RP': (4.12, 16.35, 13, 1), 'R8': (9.00, 19.10, 11, 2), 'R1': (8.35, 19.10, 11, 1)}
def interior(P, t):
    lv = P.lv; Lg = E1[t]+E2[t]; Y = lambda d: d-E1[t]; a, b = FU+.03, Lg-FU-.03; hv = lambda v: rr((v[0]-v[1]/2, v[2]), (v[0]+v[1]/2, v[3]), .07, (3, 1)[lv]); d1 = lv == 0
    for s in (1, -1):
        S = lambda d, z: V((s*(xs(t, z)-FO), Y(d), z))
        for za, zb in ((ZS, ZQ), (ZQ, ZC)):
            ext = [(a, za)]+[p for c, _ in sorted(PU[t]) for p in ((c-HOJA, za), (c-HOJA, min(zb, ZD)), (c+HOJA, min(zb, ZD)), (c+HOJA, za))]+[(b, za), (b, zb), (a, zb)]
            if za < 2:                                                  # las puertas parten en trozos la mitad baja
                L = [a]+[v for c, _ in sorted(PU[t]) for v in (c-HOJA, c+HOJA)]+[b]
                for u, v in zip(L[::2], L[1::2]): panel(P, [(u, za), (v, za), (v, zb), (u, zb)], [hv(q) for q in VEN[t] if q[2] < ZQ and u < q[0] < v], S, 'interior', (-s, 0, 0))
            else: panel(P, ext, [hv(q) for q in VEN[t] if q[2] > ZQ], S, 'interior', (-s, 0, 0))
        if d1 and t in FILAS: u, v = FILAS[t][:2]; P.box((s*1.0, Y(u), 2.72), (s*1.34, Y(v), 2.75), 'forro', 0)
    x = 1.375; lamina(P, [(-x, Y(a), ZS), (x, Y(a), ZS), (x, Y(b), ZS), (-x, Y(b), ZS)], 'suelo', (0, 0, 1)); lamina(P, [(-x, Y(a), ZC), (x, Y(a), ZC), (x, Y(b), ZC), (-x, Y(b), ZC)], 'interior', (0, 0, -1))
    def mampara(d, paso=.40, col='madera'):
        for s in (1, -1): P.box((s*paso, Y(d)-.025, ZS), (s*1.36, Y(d)+.025, ZC), col, 0)
        P.box((-paso, Y(d)-.02, 3.1), (paso, Y(d)+.02, ZC), col, 0)
    for d in (a+.03, b-.03): mampara(d, .001, 'interior')
    if t in FILAS:
        u, v, n, m = FILAS[t]; mampara(u-.10); mampara(v+.10); p = (v-u)/n; X = (-.99, -.51, .51, .99) if m == 2 else (-.95, .41, .97); col = 'asiento' if m == 2 else 'asiento1'; w = .225 if m == 2 else .255
        for i in range(n):
            y = Y(u+(i+.5)*p); e = 1 if i < n/2 else -1                 # mitad del coche mira a cada lado
            for x in X if d1 else ((-.75, .75) if m == 2 else (-.95, .69)):
                h = w if d1 else (.47 if m == 2 or x > 0 else w); q = sorted((y-e*.16, y+e*.30)); r = sorted((y-e*.14, y-e*.26)); P.box((x-h, q[0], ZS+.30), (x+h, q[1], ZS+.45), col, .03); P.box((x-h, r[0], ZS+.42), (x+h, r[1], ZS+1.12), col, .03)
                if d1: P.box((x-h*.75, min(y-e*.13, y-e*.15), ZS+.92), (x+h*.75, max(y-e*.13, y-e*.15), ZS+1.10), 'cabecero', 0); P.box((x-h*.8, y-.10, ZS), (x+h*.8, y+.10, ZS+.31), 'mesa', 0)
        if t == 'R1':                                                   # sala club: ocho butacas y mesas
            for y in (2.45, 4.45):
                for x in (-.98, -.42, .42, .98): e = 1 if y < 3 else -1; P.box((x-.25, Y(y)-.28, ZS), (x+.25, Y(y)+.28, ZS+.45), col, .04); P.box((x-.25, Y(y)-e*.30-.07, ZS+.4), (x+.25, Y(y)-e*.30+.07, ZS+1.1), col, .04)
            for x in (-.85, .85): P.box((x-.40, Y(3.10), ZS+.68), (x+.40, Y(3.80), ZS+.71), 'madera', .01)
            mampara(1.75); mampara(5.35)
    else:                                                               # cafeteria: barra, vitrinas y mesas altas junto a las ventanas
        mampara(3.5); mampara(17.2); P.box((-1.30, Y(4.6), ZS), (-.72, Y(9.4), ZS+1.05), 'madera', .03); P.box((-1.33, Y(4.6), ZS+1.05), (-.62, Y(9.4), ZS+1.09), 'forro', .01); P.box((-1.34, Y(3.6), ZS), (-1.05, Y(9.6), 2.65), 'mesa', .02)
        for y in (10.9, 13.1, 15.3):
            for s in (1, -1): P.box((s*.92, Y(y)-.55, ZS+1.02), (s*1.36, Y(y)+.55, ZS+1.06), 'madera', .01); P.cyl((s*1.05, Y(y), ZS), (s*1.05, Y(y), ZS+1.02), .035, 8, 'barra')
        P.box((1.0, Y(4.6), ZS+1.02), (1.36, Y(9.4), ZS+1.06), 'madera', .01)

# ================= BOGIES (origen en el pivote, a la altura de los ejes) =================
def bogie(P, motor):
    """bastidor exterior de 3,00 m de empate. El motor lleva muelles helicoidales; el portador, dos grandes balones de aire bajo la articulacion"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'; h = EMP/2
    for s in (1, -1):
        X = (s, 0, 0); xa, xb = s*1.00, s*1.17
        P.prism([(-.95, .60), (-.62, .47), (.62, .47), (.95, .60), (1.62, .60), (1.62, .72), (.95, .74), (.60, .66), (-.60, .66), (-.95, .74), (-1.62, .72), (-1.62, .60)], 'x', xa, xb, B, .010 if d1 else 0)
        for y in (-h, h):
            e = 1 if y > 0 else -1; P.box((s*.98, y-.15, RR-.13), (s*1.20, y+.15, RR+.13), B, .03); P.lathe((s*1.19, y, RR), X, [(.135, 0), (.135, .045), (.11, .06), (.07, .062), (0, .065)], 18, 'hierro')
            if d1: [P.bolt((s*1.25, y+.10*cos(a*pi/3), RR+.10*sin(a*pi/3)), X, .012, 'acero') for a in range(6)]
            P.viga((s*1.09, y-e*.12, RR), (s*1.09, y-e*.72, .50), .13, .10, X, B, .01)              # brazo de guiado
            for k in (.27,) if not motor else (-.27, .27):               # suspension primaria
                q = lambda z: V((s*1.085, y+e*k, z)); P.box((s*1.0, y+e*k-.13, .33), (s*1.17, y+e*k+.13, .375), B, .008)
                if d1: P.coil(q(.375), q(.61), .098, .019, 4.2, 'muelle', seg=10, n=5); P.cyl(q(.375), q(.60), .055, 9, 'negro')
                elif d2: P.cyl(q(.375), q(.61), .11, 10, 'muelle')
            if d2: P.cyl((s*1.215, y-e*.36, .40), (s*1.215, y-e*.36, .60), .040, 9, 'cofre'); P.cyl((s*1.215, y-e*.36, .60), (s*1.215, y-e*.36, .74), .022, 8, 'acero')          # amortiguador vertical
        if motor:
            for y in (-.25, .25):
                q = lambda z: V((s*1.085, y, z)); P.box((s*.92, y-.19, .64), (s*1.25, y+.19, .675), B, .008)
                if d1: P.coil(q(.675), q(.925), .135, .026, 3.6, 'muelle', seg=12, n=6); P.cyl(q(.675), q(.92), .075, 10, 'negro')
                else: P.cyl(q(.675), q(.925), .155, 12, 'muelle')
        else:
            P.cyl((s*.98, 0, .64), (s*.98, 0, .74), .30, 24, B, bev=.02 if d1 else 0); P.lathe((s*.98, 0, .74), (0, 0, 1), [(.24, 0), (.33, .06), (.35, .16), (.33, .27), (.27, .32), (.27, .36), (0, .36)], 26, 'goma'); P.lathe((s*.98, 0, 1.10), (0, 0, 1), [(.29, 0), (.29, .035), (.12, .05), (0, .05)], 24, 'cofre') if d2 else None
        if d2:                                                          # amortiguador de lazo y barra de torsion
            y0 = .52 if motor else .62; P.cyl((s*1.265, -y0, .80), (s*1.265, .10, .80), .050, 12, 'cofre'); P.cyl((s*1.265, .10, .80), (s*1.265, y0, .80), .028, 8, 'acero'); [P.box((s*1.16, k*y0-.06, .60), (s*1.30, k*y0+.06, .86), B, .01) for k in (-1, 1)]
            P.tube([(s*1.18, -1.55, .69), (s*1.20, -.6, .62), (s*1.20, .6, .62), (s*1.18, 1.55, .69)], .012, 5, 'oxido')
    P.box((-1.02, -.34, .46), (1.02, .34, .66), B, .02)
    for y in (-1.60, 1.60): P.box((-1.02, y-.05, .60), (1.02, y+.05, .72), B, .01)
    if motor:
        for e in (1, -1): P.box((-.55, min(e*.38, e*1.05), .46), (.42, max(e*.38, e*1.05), .90), 'negro', .05); P.cyl((.30, e*h, RR), (.62, e*h, RR), .30, 20, 'cofre', bev=.03 if d1 else 0)
    elif d2:
        for e in (1, -1):
            for x in (-.52, -.18, .18, .52): P.box((x-.09, min(e*.95, e*1.20), .42), (x+.09, max(e*.95, e*1.20), .60), 'cofre', .015)
def eje(P, motor):
    r440.eje(P, 'M')
    if motor or P.lv == 2: return
    for x in (-.52, -.18, .18, .52): P.cyl((x-.045, 0, 0), (x+.045, 0, 0), .32, 24, 'disco'); P.cyl((x-.06, 0, 0), (x+.06, 0, 0), .15, 14, 'polvo')

# ================= MONTAJE =================
TREN = [('M', 0), ('R1', 0), ('RP', 0), ('RT', 0), ('RC', 0), ('RT', 1), ('RT', 1), ('RT', 1), ('R8', 1), ('M', 1)]
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_100_'+t, 2); P = P3(lv); G = P3(lv); C = Casco(); caja_m(C, G, P) if t == 'M' else caja_r(C, G, P, t)
    if lv < 2 and t != 'M': interior(P, t)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); cj = bpy.data.objects.new('Caja', me); link(cj)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2 and t != 'M': hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{1 if k < 0 else 2}', puertas, t, s, k), s, k) for s in (1, -1) for k in (-1, 1) if any(q[1] == k for q in PU[t])]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1[t]), (2, E2[t])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    ejes = []; b0 = e0 = None
    for i in BOG[t]:
        mo = t == 'M'; b = copia(f'Bogie_{i}', b0) if b0 else pieza(f'Bogie_{i}', bogie, mo, M=Matrix.Translation((0, 0, -RR))); b0 = b0 or b; b.location = (0, PIV[t][i-1], RR); b.parent = root
        for j, y in ((2*i-1, -EMP/2), (2*i, EMP/2)): e = copia(f'Eje_{j}', e0) if e0 else pieza(f'Eje_{j}', eje, mo); e0 = e0 or e; e.parent = b; e.location = (0, y, 0); ejes.append(e)
    pan = []
    if t == 'M':                                                        # los de la 269, en el foso del techo y con los codos enfrentados
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i, yp in ((1, 17.38), (2, 20.98)):
            rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in q0]; rz.location = (0, yp-tex.YO+(-1 if i == 1 else 1)*r269.YPB, ZPA-r269.ALTO); rz.rotation_euler = (0, 0, 0 if i == 1 else pi)
            a, lo, up, hd = q; a.parent = lo.parent = rz; up.parent = lo; hd.parent = up; lo.location = (0, r269.YPB, r269.ZP); up.location = (0, r269.L1, 0); hd.location = (0, -r269.L2, 0); pan.append((lo, up, hd))
            for o, g in zip((lo, up, hd), r269.giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g                          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data; uvd = det.data.uv_layers[0].data; R = tex.ROT; u0, v0, v1 = R[0]/tex.N, 1-max(q[1]+q[3] for q in tex.RECT.values())/tex.N, 1-R[1]/tex.N; g = tex.REJ; ro = (g[0]/tex.N, 1-(g[1]+g[3])/tex.N)
    for p in det.data.polygons:                                         # chapas de muchos lados: un solo tono; rotulos y rejilla del morro, limpios
        q = uvd[p.loop_indices[0]].uv
        if (q.x > u0 and v0 < q.y < v1) or (q.x > ro[0] and ro[1] < q.y < ro[1]+g[3]/tex.N):
            for i in p.loop_indices: a[i].color = (1, 1, 1, 1)
        elif len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    for o in [cj]+[h_[0] for h_ in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))
    if lv == 0:
        sc.render.fps = 30; sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
        for e in ejes: pista(e, 'Ruedas_avance', 'rotation_euler', [(f, (2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.070*sm((f-1)/14), k*CORRE*sm((f-10)/51), 0)) for f in range(1, 62, 2)])
        for k in range(len(pan)):
            fr = [[], [], []]
            for f in range(1, 122, 6):
                u = (f-1)/120; u = u*u*(3-2*u)
                for L, g in zip(fr, r269.giros(math.radians(3+28*u))): L.append((f, g))
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', 'rotation_euler', L)
    col = bpy.data.collections.new(f'{t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{t} LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if 'Panto_2' not in k and k[:5] not in ('Eje_2', 'Eje_3', 'Eje_4')}, flush=True); return col

def materiales():
    """los de la 440 con las texturas de este tren"""
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace('_440', '_100'), ns); ns['materiales']()
def main():
    """python modelo.py [coche...] [LODn...]: sin argumentos, todos los coches y niveles"""
    t0 = time.time(); OUT = SAL+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); materiales(); arg = sys.argv[1:]; solo = [a for a in arg if a in E1] or list(E1); nv = [int(a[3]) for a in arg if a.startswith('LOD')] or [0, 1, 2]
    for lv in (0, 1, 2):
        if lv:
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for t in solo if lv in nv else ():
            c = montar(t, lv)
            for o in bpy.data.objects: o.select_set(o.name in c.objects)
            pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_100_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:
                if not o.name.startswith('Renfe_100'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection; O = bpy.data.objects
    for lv in ('', '_LOD1', '_LOD2'):                                   # en el .blend aparece formado el tren; los coches repetidos son copias enlazadas
        y = 0; hecho = set()
        for n, (t, g) in enumerate(TREN):
            a, b = (E2[t], E1[t]) if g else (E1[t], E2[t]); y += a; r = O.get(f'Renfe_100_{t}{lv}')
            if r and t in hecho:
                cs = bpy.data.collections[f'{t}{lv or "_LOD0"}']; q = {}
                for o in [r, *r.children_recursive]: k = o.copy(); k.animation_data_clear(); k.name = f'C{n}.'+o.name; cs.objects.link(k); q[o] = k
                for o, k in q.items(): k.parent = q.get(o.parent)
                r = q[r]
            if r: r.location.y = y-E1['M']; r.rotation_euler.z = pi if g else 0; hecho.add(t)
            y += b
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_100.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
