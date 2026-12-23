"""Unidad de cercanias Renfe 447: sus coches M (motor con cabina) y R (remolque intermedio, con los pantografos), en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en el M), Z = 0 en la cabeza del carril. Izquierda del tren = +X."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # se carga antes que la 440 para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440); r269 = r440.r269
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista, UVR = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.pista, r440.UVR
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix()
assert r440.tex is tex and r269.tex is tex

# ---- longitudes (ver README): dos M y un R suman los 75,993 m publicados
LARGO = {'M': 25.409, 'R': 25.175}; PIV, EMP, RR, ZE = 17.40, 2.50, .445, 1.02; YB = PIV/2; YJ = tex.YJ
E1 = {'M': 1.362+YJ, 'R': LARGO['R']/2}; E2 = {t: LARGO[t]-E1[t] for t in LARGO}; FU = .35; FIN = {t: E2[t]-FU for t in LARGO}          # planos de enganche, medio fuelle y testero interior
W, ALTO, HMAX = 2.900/2, 3.740, 4.185; ZF, ZG, ZQ, Z1, R1 = tex.ZF, tex.ZG, tex.ZQ, tex.ZT, .22
VL0, VL1, ZV0, ZV1, HOJA, PU, YC = tex.VL0, tex.VL1, tex.ZV0, tex.ZV1, tex.HOJA, tex.PUERTAS, tex.YC
ZU, ZD, ZS, ZC, XI = .665, 3.145, 1.10, 3.22, W-.09                     # umbral, dintel, suelo, cielo raso y forro interior
r440.RR.update(M=RR, R=RR); r440.EMP.update(M=EMP, R=EMP); CAB = lambda t: t == 'M'
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.002 if P.lv == 0 else 0), der, up, n)          # de cerca, a 2 mm de la chapa
R2 = ((W-R1)**2+(Z1-ALTO)**2-R1**2)/(2*(ALTO-Z1-R1)); A1 = math.atan2(Z1-ALTO+R2, W-R1); ztecho = lambda x: ALTO-R2+math.sqrt(R2*R2-x*x)
PF = ((ZF, W), (.72, W-.012), (.56, W-.055), (.42, W-.13), (.30, W-.24))          # faldones: se meten hacia abajo
def curva(lv):
    """medio perfil del techo, del canalon al eje: (x, z, nx, nz, desarrollo desde el eje)"""
    na, nc = ((5, 7), (3, 4), (2, 2))[lv]; P = [(W, Z1, 1, 0)]+[(W-R1+R1*cos(a), Z1+R1*sin(a), cos(a), sin(a)) for a in [A1*k/na for k in range(1, na+1)]]
    P += [(R2*cos(a), ALTO-R2+R2*sin(a), cos(a), sin(a)) for a in [A1+(pi/2-A1)*k/nc for k in range(1, nc+1)]]; P[-1] = (0, ALTO, 0, 1); d = 0; Q = []
    for i in range(len(P)-1, -1, -1):
        if i < len(P)-1: d += math.hypot(P[i][0]-P[i+1][0], P[i][1]-P[i+1][1])
        Q.append((*P[i], d))
    return Q[::-1]

# ---- ventanas: la franja es un cristal negro seguido; los huecos van entre los montantes
def tramos(t): c = PU[t]; a, b = tex.BANDA[t]; return [(a, c[0]-HOJA), (c[0]+HOJA, c[1]-HOJA), (c[1]+HOJA, c[2]-HOJA), (c[2]+HOJA, b)]
NV = {'M': (3, 3, 3, 4), 'R': (4, 3, 3, 4)}; ABRE = {'M': ((0, 0), (1, 2), (3, 3)), 'R': ((1, 2), (3, 2))}          # ventanas por tramo y cuales llevan la parte alta practicable
def ventanas(t):
    L = []
    for i, (a, b) in enumerate(tramos(t)):
        n = NV[t][i]; w = (b-a)/n; L += [(a+(k+.5)*w, w-.15, (i, k) in ABRE[t]) for k in range(n)]
    return L
def hueco(v, lv): return rr((v[0]-v[1]/2, ZV0+.06), (v[0]+v[1]/2, ZV1-.05), .07, (3, 2, 1)[lv])
def vcab(s, lv): return rr((.15-YJ, 2.21), (.665-YJ, 3.02), .07, (4, 2, 1)[lv]) if s > 0 else rr((.05-YJ, 2.25), (.62-YJ, 3.06), .02, 1)          # ventanilla: a la izquierda, en la puerta
tira = lambda t, y: 2 if t == 'R' else 0 if y < YC else 1

# ================= TESTERO =================
# Es una cuna: el frente va inclinado y a los lados sigue un pano en angulo hasta el costado. Cada altura es una planta (media, del eje a la junta).
def planta(z, w, lv, zona):
    """zona: 'baja' (faldon), 'goma' (paragolpes), 'faro' o 'alta'. Devuelve (x, y) de cada columna, la ultima vista de frente y el final del redondeo"""
    if zona == 'alta': yc, xc, xg = -1.14+.336*(z-ZQ), 1.225-.018*(z-ZQ), .07
    elif zona == 'faro': yc, xc, xg = -1.125, 1.235, .06
    elif zona == 'goma': yc, xc, xg = -1.175, 1.275, .07
    else: k = max(0, (ZF-z)/(ZF-.30)); yc, xc, xg = -1.145+.92*k**1.5, 1.26-.20*k, .07
    f = lambda x: yc-xg*(1-(x/xc)**2); c = V((xc, yc)); e = V((w, 0)); u = (e-c).normalized(); v = V((-xc, -.0)).normalized(); r = (.13, .12, .10)[lv]
    t = r*math.tan((pi-u.angle(v))/2); a = c+v*t; b = c+u*t; na = (4, 2, 1)[lv]; Q = [(x, f(x)) for x in ((0, .29, .58, .85), (0, .58), (0, .58))[lv]]
    Q += [tuple(a*(1-s)**2+c*2*s*(1-s)+b*s*s) for s in [i/na for i in range(na+1)]]; Q[-na-1] = (a.x, f(a.x)); n = len(Q)
    yb = max(min((tex.atras(min(max(z, VL0), VL1))+YJ), -.02), b.y+.05) if zona == 'alta' else b.y*.35
    for q in ((yb+(b.y-yb)*.45, yb), (yb,), (yb,))[lv]: Q.append(tuple(b+(e-b)*((q-b.y)/(e.y-b.y))))
    q = V(Q[-1]); Q += [tuple(q.lerp(e, h)) for h in ((.35, .65, .85), (.6,), ())[lv]]          # mas columnas donde el techo se curva
    Q.append((w, 0)); return [(x, y-YJ) for x, y in Q], n-1-na//2, n-1
_cu = [(W, Z1, 1., 0.)]+[(W-R1+R1*cos(a), Z1+R1*sin(a), cos(a), sin(a)) for a in np.linspace(0, A1, 40)[1:]]+[(R2*cos(a), ALTO-R2+R2*sin(a), cos(a), sin(a)) for a in np.linspace(A1, pi/2, 80)[1:]]
RT = .13; _in = np.array([(x-nx*nz*RT, z-nz*nz*RT, x, z, nx, nz) for x, z, nx, nz in _cu])[::-1]          # borde redondeado entre el frente y el techo: contorno metido y el de fuera
_ot = np.array(_cu)[::-1]; borde = lambda x, w=1.: [float(np.interp(x, _in[:, 0]*w+_ot[:, 0]*(1-w), q)) for q in (_in[:, 1]*w+_ot[:, 1]*(1-w), *_in.T[2:])]          # w: cuanto redondeo
def malla_alta(lv):
    """filas de la parte alta, del quiebro al techo: frente inclinado, redondeo del borde y techo hasta la junta"""
    nc = len(planta(2., W, lv, 'alta')[0]); jm, jf = planta(2., W, lv, 'alta')[1:]; nr, na = ((3, 5), (1, 3), (1, 1))[lv]; F = [[(*q, z) for q in planta(z, W, lv, 'alta')[0]] for z in (ZQ, VL0, VL1)]; tope = []; peso = [max(0., min(1., (jf-j)/max(1, jf-jm))) for j in range(nc)]
    for j in range(nc):
        z = 3.5
        for _ in range(8): z = borde(planta(z, W, lv, 'alta')[0][j][0], peso[j])[0]
        tope.append((*planta(z, W, lv, 'alta')[0][j], z))
    for k in range(1, nr+1): F.append([(*planta(VL1+(t[2]-VL1)*k/nr, W, lv, 'alta')[0][j], VL1+(t[2]-VL1)*k/nr) for j, t in enumerate(tope)])
    ini = len(F)-1
    for k in range(1, na+1):
        f = pi/2*k/na; L = []
        for (x, y, z), w in zip(tope, peso): _, xo, zo, nx, nz = borde(x, w); r = RT*nz*w; L.append((x+(xo-x)*sin(f), min(y+r*(1-cos(f)), -YJ), z+(zo-z)*sin(f)))
        F.append(L)
    F.append([(p[0], -YJ, p[2]) for p in F[-1]]); return np.array(F), jm, jf, ini
def testero(C, G, P, lv):
    d2 = lv < 2; zonas = [('baja', [(z, w) for z, w in ((.30, PF[4][1]), (.42, PF[3][1]), (.56, PF[2][1]), (.72, PF[1][1]), (.80, W-.006), (ZF, W))]), ('goma', [(ZF, W), (ZG, W)]), ('faro', [(ZG, W), (1.385, W), (ZQ, W)]), ('alta', None)]
    if lv: zonas[0] = ('baja', [q for q in zonas[0][1] if q[0] in ((.30, .56, .80, ZF) if lv == 1 else (.30, .80, ZF))])
    ant = None; nb = 2 if lv == 0 else 1                                # nb: columnas que ocupa el hueco del enganche
    for zona, filas in zonas:
        if zona == 'alta': pt, jm, jf, ini = malla_alta(lv)
        else: g = [planta(z, w, lv, zona) for z, w in filas]; jm, jf = g[0][1:]; pt = np.array([[(*q, z) for q in a[0]] for a, (z, _) in zip(g, filas)])
        nf, nc = pt.shape[:2]; du = np.gradient(pt, axis=1); du[:, 0] = (1, 0, 0); dv = np.gradient(pt, axis=0) if nf > 2 else np.repeat((pt[-1:]-pt[:1]), nf, 0)
        if zona == 'alta': dv[:ini] = (pt[1:ini+1]-pt[:ini]); dv[ini] = pt[ini]-pt[ini-1]; dv[-2:] = (0, 1, 0)
        n = np.cross(du, dv); L = np.linalg.norm(n, axis=2, keepdims=True); n = np.where(L > 1e-9, n/np.maximum(L, 1e-9), (1, 0, 0)); hq = [.80, ZF, ZG, 1.385]
        for s in (1, -1):
            esp = lambda p: (s*p[0], p[1], p[2])
            for i in range(nf-1):
                for j in range(nc-1):
                    zm = (pt[i, j, 2]+pt[i+1, j, 2])/2
                    if d2 and j < nb and .80 < zm < 1.385: continue     # hueco del enganche
                    q = [(i, j), (i, j+1), (i+1, j+1), (i+1, j)]; ps = [esp(pt[a]) for a in q]; ns = [esp(n[a]) for a in q]
                    if zona == 'alta' and i == 1 and d2 and (j < jm-(1 if lv == 0 else 0) or jf <= j < nc-(5, 3, 2)[lv]): lamina(G, ps, '$cristal', ns[0]); continue
                    if zona == 'alta' and (i >= ini if j >= jm else i > ini): u = [tex.sw('rojo')]*4
                    elif zona == 'baja': u = [tex.sw('faldon')]*4
                    elif j < jm: u = [tex.uv_frente(p[0], p[2]) for p in ps]
                    else: u = [tex.uv_morro(p[1], p[2], s) if zona == 'alta' else tex.uv_lado(p[1], p[2], 0) for p in ps]
                    C.cara(ps, ns, u)
                    if zona == 'alta' and i < ini and lv == 0: lamina(P, [V(p)-V(m)*.04 for p, m in zip(ps, ns)], 'mesa', -V(ns[0]))      # forro de la cabina
            if ant is not None:                                         # escalones entre zonas
                for j in range(nc-1):
                    if d2 and j < nb and .80 < pt[0][0][2] < 1.385: continue
                    q = [esp(ant[j]), esp(ant[j+1]), esp(pt[0][j+1]), esp(pt[0][j])]; up = 1 if ant[0][1] < pt[0][0][1] else -1; C.cara(q, [(0, 0, up)]*4, [tex.sw('goma2' if zona != 'alta' else 'blanco')]*4)
        ant = pt[-1]
    a = [q for q in planta(.30, PF[4][1], lv, 'baja')[0]]; lamina(P, [(x, y, .30) for x, y in a]+[(-x, y, .30) for x, y in a[:0:-1]], 'negro', (0, 0, -1))
YFR = lambda x, z: planta(z, W, 0, 'alta')[0][0][1]+.07*(min(abs(x), 1.2)/1.21)**2          # y del frente inclinado

# ================= CAJA =================
def caja(t, lv, G, P):
    C = Casco(); K = curva(lv); y0 = -YJ if CAB(t) else -FIN[t]; y1 = FIN[t]; cab = CAB(t); ym = YC if cab else 0.
    for s in (1, -1):
        H = [hueco(v, lv) for v in ventanas(t)] if lv < 2 else []; H += [vcab(s, lv)] if lv < 2 and cab else []; esp = lambda p: V((s*p[0], p[1], p[2]))
        for a, b in ((y0, ym), (ym, y1)):
            ext = [(a, ZF)]                                             # las puertas son muescas abiertas por abajo
            for c in PU[t]:
                q, r = max(c-HOJA, a), min(c+HOJA, b)
                if lv < 2 and q < r-.01: ext = (ext[:-1] if q == a else ext+[(q, ZF)])+[(q, ZD), (r, ZD)]+([(r, ZF)] if r < b else [])
            ext += ([(b, ZF)] if ext[-1][0] < b-1e-6 else [])+[(b, Z1), (a, Z1)]
            C.panel(ext, [h for h in H if a < sum(p[0] for p in h)/len(h) < b], lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: tex.uv_lado(y, z, 2 if not cab else 0 if a < -5 else 1))
        rojo = -YJ+1.25
        for p, q in zip(K, K[1:]):
            na, nb = esp((p[2], 0, p[3])), esp((q[2], 0, q[3])); r = lambda k: -YJ+1.12+.34*min(1, (W-k[0])/.5)          # el rojo de la cabina acaba en diagonal
            for a, b, ro in (((None, r, 1), (r, 0., 0), (0., y1, 0)) if cab else ((y0, 0., 0), (0., y1, 0))):
                a_ = [y0]*2 if a is None else [a(p), a(q)] if callable(a) else [a]*2; b_ = [b(p), b(q)] if callable(b) else [b]*2
                f = [esp((p[0], a_[0], p[1])), esp((p[0], b_[0], p[1])), esp((q[0], b_[1], q[1])), esp((q[0], a_[1], q[1]))]; C.cara(f, [na, na, nb, nb], [tex.sw('rojo')]*4 if ro else [tex.uv_techo(v.y, k[4]) for v, k in zip(f, (p, p, q, q))])
        # ---- extremos interiores: tapa metida y fuelle negro con sus pliegues
        for e in ((1,) if cab else (1, -1)):
            pf = [(W, ZF)]+[(q[0], q[1]) for q in K]; ye = e*FIN[t]; C.panel([(0, ZF)]+pf, [], lambda x, z: (s*x, ye, z), (0, e, 0), lambda x, z: tex.sw('blanco' if False else 'visor'))
            m = lambda q, d: esp((max(q[0]-d, 0), 0, q[1]-(d if q[1] > 3 else 0))); n = (5, 2, 1)[lv]; F = [(0, .10)]+[((k+1)/(2*n+1), (.05, .13)[k % 2]) for k in range(2*n)]+[(1, .06)]
            for (ka, da), (kb, db) in zip(F, F[1:]):
                ya, yb = ye+e*ka*(FU-.004), ye+e*kb*(FU-.004)
                for p, q in zip([(W, .36)]+pf[1:], pf[1:]):
                    a, b, c, d = (m(p, da)+V((0, ya, 0)), m(p, db)+V((0, yb, 0)), m(q, db)+V((0, yb, 0)), m(q, da)+V((0, ya, 0))); g = (b-a).cross(d-a); o = V((s*(1 if p[1] < Z1+.1 else .3), 0, 0 if p[1] < Z1 else 1)); g = g if g.dot(o) > 0 else -g; C.cara([a, b, c, d], [g]*4, [tex.sw('goma')]*4)
            C.panel([(0, .36)]+[(m(p, .06).x*s, m(p, .06).z) for p in [(W, .36)]+pf[1:]], [], lambda x, z: (s*x, ye+e*(FU-.004), z), (0, e, 0), lambda x, z: tex.sw('goma'))
    if cab: testero(C, G, P, lv)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(C.uv): u.data[i].uv = q
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

def falda(P, s, sup, inf, uv=False, col='faldon', filas=PF):
    """faldon curvado del costado s entre los bordes (y0, y1) de arriba y los de abajo, con canto y cara interior"""
    F = filas if P.lv < 2 else (filas[0], filas[-1]); z0, z1 = F[0][0], F[-1][0]; k = lambda z: (z0-z)/(z0-z1); ya = lambda z: sup[0]+(inf[0]-sup[0])*k(z); yb = lambda z: sup[1]+(inf[1]-sup[1])*k(z)
    for (za, xa), (zb, xb) in zip(F, F[1:]):
        q = [(s*xa, ya(za), za), (s*xa, yb(za), za), (s*xb, yb(zb), zb), (s*xb, ya(zb), zb)]; lamina(P, q, '#uv' if uv else col, (s, 0, -.2), [tex.uv_lado(p[1], p[2], 0) for p in q] if uv else None)
        if P.lv < 2: lamina(P, [(p[0]-s*.03, p[1], p[2]) for p in q], 'negro', (-s, 0, .2))
    for f, o in ((ya, -1), (yb, 1)):
        if P.lv < 2: lamina(P, [(s*x, f(z), z) for z, x in F]+[(s*(x-.20), f(z), z) for z, x in F[::-1]], col, (0, o, 0))
    lamina(P, [(s*F[-1][1], ya(z1), z1), (s*F[-1][1], yb(z1), z1), (s*(F[-1][1]-.20), yb(z1), z1), (s*(F[-1][1]-.20), ya(z1), z1)], 'negro', (0, 0, -1))

# ================= COSTADOS =================
def costados(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; cab = CAB(t)
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0); der = (0, s, 0); UPZ = (0, 0, 1)
        for v in ventanas(t):
            q = hueco(v, lv); a, b = v[0]-v[1]/2, v[0]+v[1]/2
            if d2:
                lamina(G, [S(y, z, -.003) for y, z in q], '$cristal', X)
                if v[2]: r = rr((a-.03, 2.465), (b+.03, ZV1-.02), .05, (3, 1)[lv]); marco(P, r, S, -.055, .0, -.002, .012, 'visor'); P.box(S(v[0]-.05, 2.485, .005), S(v[0]+.05, 2.505, .022), 'negro', 0) if d1 else None
        for c in PU[t]:
            if d2:                                                      # jambas, dintel y peldano
                for y, o in ((c-HOJA, 1), (c+HOJA, -1)): lamina(P, [S(y, ZU), S(y, ZD), V((s*XI, y, ZD)), V((s*XI, y, ZU))], 'interior', (0, o, 0))
                lamina(P, [S(c-HOJA, ZD), S(c+HOJA, ZD), V((s*XI, c+HOJA, ZD)), V((s*XI, c-HOJA, ZD))], 'interior', (0, 0, -1)); lamina(P, [V((s*(W-.05), c+k*HOJA, ZU+.02)) for k in (-1, 1)]+[V((s*1.08, c+k*HOJA, ZU+.02)) for k in (1, -1)], 'acero', UPZ)
                lamina(P, [V((s*1.08, y, z)) for y, z in ((c-HOJA, ZU), (c+HOJA, ZU), (c+HOJA, ZS), (c-HOJA, ZS))], 'suelo', X)
                P.box(S(c-HOJA+.02, ZU-.055, -.10), S(c+HOJA-.02, ZU-.005, .028), 'blanco', .006)
                for k in (1, -1): P.box(S(c+k*(HOJA+.045)-.055, ZF-.10, -.06), S(c+k*(HOJA+.045)+.055, ZF-.01, .022), 'blanco', .006)          # guias de la puerta
                P.box(S(c-HOJA-.03, ZD+.012, -.01), S(c+HOJA+.03, ZD+.032, .014), 'blanco', .004)
            else:
                lamina(P, [S(c-HOJA, ZU, 0), S(c+HOJA, ZU, 0), S(c+HOJA, ZF, 0), S(c-HOJA, ZF, 0)], 'blanco', X)
                for y in (c-HOJA, c, c+HOJA): lamina(P, [S(y-.010, ZU, .003), S(y+.010, ZU, .003), S(y+.010, ZD, .003), S(y-.010, ZD, .003)], 'negro', X)
            falda(P, s, (c-HOJA-.10, c+HOJA+.10), (c-HOJA-.02, c+HOJA+.02), filas=((ZU-.05, W-.02), (.50, W-.05), (.40, W-.12), (.31, W-.24)))          # cajon de los peldanos
        for e in ((1,) if cab else (1, -1)): a, b = e*FIN[t], e*(FIN[t]-1.36); a2, b2 = e*FIN[t], e*(FIN[t]-1.20); falda(P, s, (min(a, b), max(a, b)), (min(a2, b2), max(a2, b2)))
        if cab: falda(P, s, (-YJ, 1.15-YJ), (-YJ, .84-YJ), uv=True)
        # ---- rotulos
        if cab:
            rotulo(P, 'num_M', S(.42-YJ if s < 0 else .40-YJ, 3.215, .004), der, UPZ, X); rotulo(P, 'renfe_l', S(1.98-YJ, 2.985, .004), der, UPZ, X); rotulo(P, 'logo_b', S(.60-YJ, 1.36, .004), der, UPZ, X); rotulo(P, 'logo_r', S(-3.1, 3.03, .004), der, UPZ, X); rotulo(P, 'logo_r', S(9.0, 3.03, .004), der, UPZ, X); rotulo(P, 'dat_M', S(3.0, 1.02, .004), der, UPZ, X) if d2 else None
        else: rotulo(P, 'renfe_l', S(-9.6, 2.985, .004), der, UPZ, X); rotulo(P, 'num_R', S(10.9, 3.05, .004), der, UPZ, X); rotulo(P, 'logo_r', S(-3.1, 3.03, .004), der, UPZ, X); rotulo(P, 'logo_r', S(3.1, 3.03, .004), der, UPZ, X); rotulo(P, 'dat_R', S(-2.6, 1.02, .004), der, UPZ, X) if d2 else None
        if d2:                                                          # tapas de tomas y testigo de puertas
            for y in ((9.6, 11.0) if cab else (-11.0, 11.4)): P.box(S(y-.09, 3.09, -.01), S(y+.09, 3.15, .006), 'negro', 0)
            for c in PU[t]: P.box(S(c+HOJA+.10, 3.10, -.01), S(c+HOJA+.16, 3.17, .012), 'piloto', .003)
        if cab and d2:                                                  # puerta o ventanilla del maquinista
            q = vcab(s, lv); marco(P, q, S, -.006, .030, -.02, .009, 'goma'); lamina(G, [S(y, z, -.012) for y, z in q], '$cristal', X); P.box(S(q[0][0], 2.60, -.02), S(q[len(q)//2][0], 2.625, .006), 'goma', 0)
            if s > 0:
                marco(P, rr((.065-YJ, 1.285), (.79-YJ, 3.125), .10, (4, 2)[lv]), S, -.004, .012, -.004, .005, 'goma2'); P.box(S(.60-YJ, 1.60, -.01), S(.72-YJ, 1.66, .010), 'negro', .003); P.tube([S(.61-YJ, 1.635, .008), S(.61-YJ, 1.635, .035), S(.71-YJ, 1.635, .035)], .009, 6, 'acero')
            P.tube([S(.98-YJ, 1.55, -.01), S(.98-YJ, 1.55, .022), S(.98-YJ, 2.13, .022), S(.98-YJ, 2.13, -.01)], .012, 6, 'alu')

def puertas(P, t, s, k):
    """las hojas del costado s que corren hacia el extremo k (-1 o +1): primero salen y luego se deslizan por fuera"""
    S = lambda y, z, o=0.: V((s*(W-.001+o), y, z)); X = (s, 0, 0)
    for y0 in PU[t]:
        a, b = sorted((y0+k*.004, y0+k*(HOJA-.006))); c = y0+k*.375; q = rr((c-.245, 1.93), (c+.245, 2.76), .06, (4, 2, 1)[P.lv]); ext = [(a, ZU+.005), (b, ZU+.005), (b, ZD-.006), (a, ZD-.006)]
        panel(P, ext, [q], S, None, X, lambda y, z: tex.uv_lado(y, max(z, ZU), tira(t, y0+k*.1 if t == 'R' else y0))); panel(P, ext, [q], lambda y, z: S(y, z, -.045), 'interior', (-s, 0, 0))
        for p, r, o in ((ext[0], ext[3], (0, -1, 0)), (ext[1], ext[2], (0, 1, 0)), (ext[3], ext[2], (0, 0, 1)), (ext[0], ext[1], (0, 0, -1))): lamina(P, [S(*p), S(*r), S(*r, -.045), S(*p, -.045)], 'goma', o)
        marco(P, q, S, -.004, .022, -.02, .006, 'goma'); lamina(P, [S(y, z, -.006) for y, z in q], '$cristal', X); y = y0+k*.010; P.box(S(y-.008, ZU+.01, -.03), S(y+.008, ZD-.012, .003), 'goma', 0)
        if k > 0 and P.lv == 0: P.cyl(S(y0+.055, 1.62, -.002), S(y0+.055, 1.62, .012), .028, 12, 'amarillo')          # pulsador

# ================= CABINA Y ENGANCHE =================
def cabina(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda y: y-YJ; F = lambda x, z, o=0.: V((x, YFR(x, z)-o, z)); N = V((0, -1, .336)).normalized()
    # ---- luces: carcasa doble de faros altos, luces de posicion y pilotas bajas
    r = lambda o, e=0.: [F(a, b, o) for a, b in rr((-.250+e, 3.350+e), (.250-e, 3.585-e), .035 if d2 else 0, (3, 1, 1)[lv])]; P.loft([r(-.03), r(.020), r(.030, .010)], 'negro')
    for x in (-.115, .115): P.lathe(F(x, 3.465, .024), N, [(.100, 0), (.100, .016), (.088, .020), (.080, .010)], 18, 'alu', False); P.lathe(F(x, 3.465, .028), N, [(.086, 0), (.06, .012), (0, .018)], 16, '$faro')
    for s in (1, -1):
        X = lambda x, z, o: F(s*x, z, o); q = [(1.165, 3.305), (.885, 3.305), (.905, 3.480), (1.145, 3.480)]; c = [X(a, b, .010) for a, b in q]
        P.loft([[X(a, b, -.03) for a, b in q][::s], c[::s]], 'negro'); lamina(P, [X(a*.94+.063, b*.90+.34, .013) for a, b in q], 'optroja', N)
        pf = planta(1.35, W, 0, 'faro')[0]; yf = lambda x: float(np.interp(x, [p[0] for p in pf[:8]], [p[1] for p in pf[:8]])); B = lambda x, z, o=0.: V((s*x, yf(x)-o, z))
        xs = (.77, .90, 1.05, 1.14, 1.19, 1.225) if d2 else (.77, 1.14); n = lambda x: (s*.5, -1, 0) if x > 1.15 else (0, -1, 0)
        for a, b in zip(xs, xs[1:]): lamina(P, [B(a, 1.235, .006), B(b, 1.235, .006), B(b, 1.465, .006), B(a, 1.465, .006)], 'negro', n(a))
        for a, b in zip(xs[1:-1], xs[2:]) if d2 else (): lamina(P, [B(a, 1.265, .010), B(b, 1.265, .010), B(b, 1.435, .010), B(a, 1.435, .010)], '$faro' if a > 1.0 else 'optroja', n(a))
        if not d2: lamina(P, [B(.95, 1.27, .012), B(1.13, 1.27, .012), B(1.13, 1.43, .012), B(.95, 1.43, .012)], '$faro', (0, -1, 0))
        # ---- placas de los paragolpes con su nervio
        yp = planta(1.05, W, 0, 'goma')[0]; g = lambda x: float(np.interp(x, [p[0] for p in yp[:8]], [p[1] for p in yp[:8]])); a, b = .74, 1.18; r = lambda e, o: [V((s*x, g(x)-o, z)) for x, z in rr((a+e, ZF+.012+e), (b-e, ZG-.012-e), .045 if d2 else 0, (3, 1, 1)[lv])][::s]
        P.loft([r(0, -.02), r(0, .022), r(.02, .034)], 'goma2')
        # ---- limpiaparabrisas y retrovisor
        if d2:
            x0 = {1: .16, -1: -.67}[s]; P.cyl(F(x0, 2.115, -.01), F(x0, 2.115, .05), .022, 8, 'negro'); P.tube([F(x0, 2.115, .045), F(x0+.52, 2.275, .032)], .010, 5, 'negro'); P.tube([F(x0+.24, 2.292, .020), F(x0+.80, 2.262, .020)], .010, 5, 'goma')
        e = planta(2.55, W, 0, 'alta')[0]; a, b = V((e[-1][0]*s, e[-1][1], 0)), V((e[-6][0]*s, e[-6][1], 0)); u = (b-a).normalized(); o = V((-u.y, u.x, 0)); o = o if o.x*s > 0 else -o; m = lambda d, h, z: a+u*d+o*h+V((0, 0, z)); r = lambda h, e=0.: [m(d, h, z) for d, z in rr((.36+e, 2.31+e), (.66-e, 2.80-e), .04 if d2 else 0, (3, 1, 1)[lv])]
        P.loft([q[::s] for q in ([r(.085, .012), r(.095), r(.135), r(.145, .012)] if d2 else [r(.095), r(.14)])], 'visor')
        if d2:
            for z in (2.42, 2.70): P.cyl(m(.52, -.01, z), m(.52, .10, z), .014, 6, 'negro')
            P.tube([m(.46, .115, 2.32), m(.47, .06, 2.15), m(.50, .0, 2.10)], .006, 5, 'cable', bend=.04)
        # ---- bocina bajo su capota, en el techo
        z = ztecho(.86); P.loft([[V((s*(.86+a*w), Y(y), z-.04+h)) for a, h in ((-1, 0), (1, 0), (.85, .07*k), (0, .125*k), (-.85, .07*k))][::s] for y, w, k in ((-.16, .10, .75), (-.12, .13, 1.), (.10, .13, 1.), (.17, .10, .55))], 'rojo')
    P.prism([(-.40, ALTO-.06), (-.11, ALTO-.06), (-.18, ALTO+.195), (-.325, ALTO+.195)], 'y', Y(.02), Y(.30), 'rojo', .012 if d1 else 0); P.cyl((.62, Y(.10), ALTO-.08), (.62, Y(.10), ALTO+.10), .035, 10, 'gris'); P.lathe((.22, Y(.25), ALTO-.02), (0, 0, 1), [(.11, 0), (.10, .05), (.06, .085), (0, .095)], 14, 'gris')
    # ---- hueco del enganche
    x, z0, z1, yb = .58, .80, 1.385, Y(-.45); yp = lambda z, zona, x=.58: float(np.interp(x, *zip(*planta(z, W, lv, zona)[0][:4 if d1 else 3])))
    if d2:
        L = [(yp(.80, 'baja'), .80), (yp(ZF, 'baja'), ZF), (yp(ZF, 'goma'), ZF), (yp(ZG, 'goma'), ZG), (yp(ZG, 'faro'), ZG), (yp(z1, 'faro'), z1)]
        for s in (1, -1):
            lamina(P, [(s*x, y, z) for y, z in L]+[(s*x, yb, z1), (s*x, yb, z0)], 'negro', (-s, 0, 0)); T = [(x, z1), (x-.13, z1), (x-.045, z1-.025), (x-.012, z1-.06), (x, z1-.14)]; lamina(P, [(s*a, yp(1.35, 'faro', a)-.001, b) for a, b in T], 'blanco', (0, -1, 0)); lamina(P, [(s*a, yp(1.35, 'faro', a)+.006, b) for a, b in T], 'negro', (0, 1, 0))
        for z, zona, o in ((z1, 'faro', -1), (z0, 'baja', 1)): y = yp(z, zona, 0); y2 = yp(z, zona); lamina(P, [(-x, y2, z), (0, y, z), (x, y2, z), (x, yb, z), (-x, yb, z)], 'negro', (0, 0, o))
        lamina(P, [(-x, yb, z0), (x, yb, z0), (x, yb, z1), (-x, yb, z1)], 'negro', (0, -1, 0))
    else: lamina(P, [(a, Y(-1.262), b) for a, b in ((-x, .84), (x, .84), (x, 1.37), (-x, 1.37))], 'negro', (0, -1, 0))
    y = -E1['M']; P.cyl((0, y+.12, ZE), (0, Y(-.42), ZE), .085, 12, 'hierro'); P.box((-.235, y, ZE-.175), (.235, y+.09, ZE+.165), 'hierro', .015); P.box((-.17, y+.06, ZE-.14), (.17, y+.32, ZE+.14), 'hierro', .03)
    P.lathe((-.110, y-.0005, ZE), (0, 1, 0), [(.090, 0), (.090, .003), (.074, .003), (.074, 0)], 18, 'acero', False); P.cyl((.110, y-.0005, ZE), (.110, y+.02, ZE), .088, 18, 'negro'); P.lathe((-.110, y+.05, ZE), (0, -1, 0), [(.072, 0), (.060, .045), (.030, .0495), (0, .05)], 14, 'acero')
    P.cyl((-.26, y+.13, ZE+.265), (.26, y+.13, ZE+.265), .072, 14, 'visor', bev=.01 if d1 else 0); P.box((-.27, y+.12, ZE+.14), (.27, y+.28, ZE+.22), 'negro', .015)
    if d2:
        P.tube([(.05, y+.10, ZE-.17), (.09, y+.06, ZE-.24), (.20, y-.0+.02, ZE-.40)], .017, 7, 'piloto'); P.tube([(.27, y+.14, ZE+.23), (.35, y+.16, ZE+.18), (.36, y+.22, ZE-.05), (.25, y+.30, ZE-.12)], .026, 8, 'goma', bend=.08); P.tube([(-.24, y+.16, ZE+.05), (-.33, y+.20, ZE), (-.33, y+.30, ZE-.12), (-.2, y+.5, ZE-.1)], .020, 7, 'cable', bend=.08)
        for x in (-.18, .18): [P.bolt((x, y-.0, z), (0, -1, 0), .0, 'acero') for z in ()] ; P.cyl((x, y-.001, ZE-.13), (x, y+.01, ZE-.13), .017, 8, 'negro')
        P.box((-.25, Y(1.0), .16), (.25, Y(1.35), .30), 'cofre', .02); P.box((-.03, Y(1.12), .28), (.03, Y(1.22), .90), 'negro', 0)          # captador ASFA
    # ---- interior de la cabina
    if d2:
        P.box((-1.22, Y(-.78), ZS), (1.22, Y(-.30), 1.86), 'mesa', .04); P.box((-1.18, Y(-.66), 1.86), (1.18, Y(-.42), 2.02), 'mesa', .03); P.box((-1.0, Y(-.80), 2.22), (-.98, Y(-.79), 2.23), 'mesa', 0)
        for x in (-.52, .52): P.box((x-.25, Y(.10), 1.55), (x+.25, Y(.58), 1.68), 'asiento', .04); P.box((x-.24, Y(.52), 1.66), (x+.24, Y(.62), 2.28), 'asiento', .04); P.cyl((x, Y(.34), ZS), (x, Y(.34), 1.56), .05, 8, 'negro')
        lamina(P, [(-XI, Y(1.24), ZS), (XI, Y(1.24), ZS), (XI, Y(1.24), ZC), (-XI, Y(1.24), ZC)], 'mesa', (0, -1, 0)); P.box((-1.05, YFR(0, 2.9)+.10, 2.74), (1.05, YFR(0, 2.9)+.115, 2.97), 'gris', 0)          # parasol bajado

# ================= INTERIOR DE VIAJEROS =================
def interior(P, t):
    lv = P.lv; y0 = 1.28-YJ if CAB(t) else -FIN[t]+.03; y1 = FIN[t]-.03; h = ZS
    for s in (1, -1):
        ext = [(-YJ+.02 if CAB(t) else y0, h)]
        for c in PU[t]: ext += [(c-HOJA, h), (c-HOJA, ZD), (c+HOJA, ZD), (c+HOJA, h)]
        ext += [(y1, h), (y1, ZC), (ext[0][0], ZC)]; panel(P, ext, [hueco(v, lv) for v in ventanas(t)]+([vcab(s, lv)] if CAB(t) else []), lambda y, z: V((s*XI, y, z)), 'interior', (-s, 0, 0))
    for y in (y0, y1): lamina(P, [(-XI, y, ZS), (XI, y, ZS), (XI, y, ZC), (-XI, y, ZC)], 'interior', (0, 1 if y < 0 else -1, 0))
    yc = -YJ if CAB(t) else y0; lamina(P, [(-XI, yc, ZC), (XI, yc, ZC), (XI, y1, ZC), (-XI, y1, ZC)], 'interior', (0, 0, -1)); lamina(P, [(-1.08, -YJ-.7 if CAB(t) else y0, h), (1.08, -YJ-.7 if CAB(t) else y0, h), (1.08, y1, h), (-1.08, y1, h)], 'suelo', (0, 0, 1))
    for s in (1, -1):                                                   # el suelo llega a la pared salvo en los peldanos
        L = [-YJ if CAB(t) else y0]+[v for c in PU[t] for v in (c-HOJA, c+HOJA)]+[y1]
        for a, b in zip(L[::2], L[1::2]): lamina(P, [(s*1.08, a, h), (s*XI, a, h), (s*XI, b, h), (s*1.08, b, h)], 'suelo', (0, 0, 1))
        P.box((s*1.02, y0, 2.86), (s*1.32, y1, 2.90), 'interior', 0) if lv == 0 else None                                                              # portaequipajes
        if lv == 0: P.tube([(s*.42, y0+.2, 2.95), (s*.42, y1-.2, 2.95)], .016, 6, 'barra')
    for c in PU[t]:
        for k in (-1, 1):
            for s in (1, -1): a, b = sorted((s*.52, s*(XI-.01))); y = c+k*(HOJA+.09); P.box((a, y-.018, ZS), (b, y+.018, 1.95), 'mesa', 0); P.cyl((s*.52, y, ZS), (s*.52, y, ZC), .018, 7, 'barra') if lv == 0 else None
    # ---- asientos 2+2, enfrentados o espalda con espalda
    for a, b in tramos(t):
        a, b = max(a, y0)+(.24 if a > y0+.5 else .05), min(b, y1)-(.24 if b < y1-.5 else .05); n = max(2, int((b-a+.12)/.86)); p = (b-a)/n
        for i in range(n):
            y = a+(i+.5)*p; e = 1 if i % 2 else -1                      # e: hacia donde mira
            for s in (1, -1):
                for x in (.60, 1.08) if lv == 0 else (.84,):
                    w = .215 if lv == 0 else .455; q = sorted((y-e*.14, y+e*.30)); r = sorted((y-e*.14, y-e*.24)); P.box((s*x-w, q[0], h+.34), (s*x+w, q[1], h+.45), 'asiento', .03 if lv == 0 else 0); P.box((s*x-w, r[0], h+.40), (s*x+w, r[1], h+.93), 'asiento', .03 if lv == 0 else 0)
                    if lv == 0: P.box((s*x-.17, r[0]-.005, h+.95), (s*x+.17, r[1]+.005, h+1.17), 'cabecero', .03)
                P.box((s*.84-.40, y-.10, h), (s*.84+.40, y+.12, h+.34), 'mesa', 0) if lv == 0 else None

# ================= BAJOS =================
def bajos(P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'negro'; cab = CAB(t); y0 = -YJ if cab else -FIN[t]
    L = [y0]+[v for c in PU[t] for v in (c-HOJA, c+HOJA)]+[FIN[t]]
    lamina(P, [(-1.08, y0, ZF+.02), (1.08, y0, ZF+.02), (1.08, FIN[t], ZF+.02), (-1.08, FIN[t], ZF+.02)], B, (0, 0, -1))
    for s in (1, -1):
        for a, b in zip(L[::2], L[1::2]): lamina(P, [(s*1.08, a, ZF+.002), (s*W, a, ZF+.002), (s*W, b, ZF+.002), (s*1.08, b, ZF+.002)], B, (0, 0, -1))
        for c in PU[t]: lamina(P, [(s*1.08, c-HOJA, ZU-.01), (s*(W-.03), c-HOJA, ZU-.01), (s*(W-.03), c+HOJA, ZU-.01), (s*1.08, c+HOJA, ZU-.01)], B, (0, 0, -1)); lamina(P, [(s*1.08, c-HOJA, ZU-.01), (s*1.08, c+HOJA, ZU-.01), (s*1.08, c+HOJA, ZF+.02), (s*1.08, c-HOJA, ZF+.02)], B, (-s, 0, 0))
        P.box((s*.86, -6.3, .80), (s*.98, 6.3, ZF+.03), B, 0)
    def armario(a, b, z=.36, x=1.385, uv='l'):
        """caja de equipos a lo ancho del coche, con tapas y rejillas"""
        P.prism([(-x, .86), (-x, z+.13), (-x+.10, z), (x-.10, z), (x, z+.13), (x, .86)], 'y', a, b, 'cofre', .008 if d1 else 0); n = max(1, round((b-a)/.85)); w = (b-a)/n
        if not d2: return
        for s in (1, -1):
            for k in range(n):
                ya, yb = a+k*w+.04, a+(k+1)*w-.04; q = [(s*(x+.004), y, h_) for y, h_ in ((ya, z+.17), (yb, z+.17), (yb, .83), (ya, .83))]
                if (k+(s > 0)) % 2: lamina(P, q, '#uv', (s, 0, 0), UVR(tex.LAM))
                else: P.box((s*(x-.01), ya, z+.16), (s*(x+.010), yb, .835), 'cofre', .004); [P.box((s*(x+.008), y-.03, .76), (s*(x+.022), y+.03, .79), 'acero', 0) for y in (ya+.12, yb-.12)]
    def deposito(y, x, r, L, z=.62, c='polvo'):
        P.cyl((x, y-L/2, z), (x, y+L/2, z), r, 18, c, bev=.04 if d1 else 0)
        if d2: [P.box((x-.02, y+k*L*.3-.025, z), (x+.02, y+k*L*.3+.025, .92), B, 0) for k in (1, -1)]
    c = PU[t]; H = HOJA+.14
    if cab: armario(c[0]+H, c[1]-H); armario(c[1]+H, c[1]+H+2.55); [deposito(4.15, x, .19, 1.0) for x in (-.95, .95)]
    else:                                                               # convertidor auxiliar, compresor, baterias y depositos
        armario(c[0]+H, c[0]+H+2.35, .42); [deposito(-1.75, x, .20, 1.3) for x in (-.95, -.45, .45, .95)]; armario(c[2]-H-1.75, c[2]-H, .42); P.cyl((-.5, 1.55, .58), (.5, 1.55, .58), .25, 16, 'polvo', bev=.04 if d1 else 0); P.box((-.9, 1.95, .38), (.9, 2.75, .88), 'cofre', .02)
    if d2:
        for s in (1, -1): P.tube([(s*.76, -YB+1.9, .84), (s*.76, YB-1.9, .84)], .022, 6, 'cable'); P.tube([(s*.68, -YB+1.9, .82), (s*.68, YB-1.9, .82)], .016, 6, 'oxido')
    for e in ((1,) if cab else (1, -1)):                                # barra de enganche corta y mangas
        P.cyl((0, e*(FIN[t]-.9), ZE-.42), (0, e*E2[t], ZE-.42), .075, 12, 'hierro'); P.box((-.16, e*(E2[t]-.09), ZE-.54), (.16, e*(E2[t]-.004), ZE-.30), 'hierro', .01)
        if d2:
            for x in (-.62, .62): P.tube([(x, e*(FIN[t]-.05), .62), (x, e*(FIN[t]+.12), .50), (x*.96, e*(E2[t]-.02), .42)], .026, 7, 'goma', bend=.08)

# ================= TECHOS =================
def techo_motor(P):
    """carenado largo de las resistencias y los equipos, con lamas a los lados y rejilla encima"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; y0, y1 = 2.60-YJ, 20.10-YJ; nm = 10; w = (y1-y0)/nm; T = 'lama'; zb = 3.885
    sec = [(.800, zb), (.845, zb+.012), (.775, 4.055), (.745, 4.115), (.690, 4.155), (.600, 4.178), (.52, HMAX)]
    P.loft([[V((x, y, z)) for x, z in sec[2:]]+[V((-x, y, z)) for x, z in sec[2:][::-1]] for y in (y0+.10, y1-.10)], T, caps=False)          # capo de arriba
    for y, o in ((y0+.10, -1), (y1-.10, 1)): lamina(P, [(x, y, z) for x, z in sec[2:]]+[(-x, y, z) for x, z in sec[2:][::-1]], T, (0, o, 0))
    xs = lambda z: .845-(z-zb)*.07/.17
    ns = 6
    for s in (1, -1):
        if not d2: q = [(s*.835, y0+.02, zb), (s*.835, y1-.02, zb), (s*.775, y1-.10, 4.055), (s*.775, y0+.10, 4.055)]; lamina(P, q, '#uv', (s, 0, .3), [tex.uv_rect(tex.LAM, *a) for a in ((.1, .05), (.9, .05), (.9, .95), (.1, .95))]); continue
        lamina(P, [(s*.80, y0+.06, zb), (s*.80, y1-.06, zb), (s*.74, y1-.12, 4.06), (s*.74, y0+.12, 4.06)], 'negro', (s, 0, .3))
        for k in range(ns if d1 else 3):
            z = zb+.004+k*(.0285 if d1 else .057); x = xs(z); g = .0165 if d1 else .036
            for i in range(nm if d1 else 1): a, b = (y0+i*w+(.02 if i else .03+.05*(z-zb)/.17), y0+(i+1)*w-(.02 if i < nm-1 else .03+.05*(z-zb)/.17)) if d1 else (y0+.05, y1-.05); P.prism([(s*(x-.035), z+.010), (s*x, z), (s*(x-.004), z+g), (s*(x-.035), z+g+.006)][::s], 'y', a, b, T)
        if d1:
            for i in range(1, nm): y = y0+i*w; P.prism([(s*.80, zb-.02), (s*.862, zb-.01), (s*.795, 4.06), (s*.762, 4.12), (s*.75, 4.10), (s*.775, 4.05)], 'y', y-.018, y+.018, 'visor')          # abrazaderas
        for i in range(nm+1) if d2 else (): y = min(max(y0+i*w, y0+.08), y1-.08); P.box((s*.70, y-.03, ztecho(.75)-.03), (s*.78, y+.03, zb+.02), 'negro', 0)      # patas
    for y, o in ((y0, -1), (y1, 1)):                                    # testeros
        if d2:
            for k in range(ns if d1 else 3): z = zb+.004+k*(.0285 if d1 else .057); f = (z-zb)/.17; ya = y-o*(.02+.08*f); x = xs(z)-.03; g = .0165 if d1 else .036; P.prism([(ya-o*.035, z+.010), (ya, z), (ya-o*.004, z+g), (ya-o*.035, z+g+.006)][::o], 'x', -x, x, T)
        lamina(P, [(-.80, y-o*.05, zb), (.80, y-o*.05, zb), (.74, y-o*.13, 4.06), (-.74, y-o*.13, 4.06)], 'negro' if d2 else T, (0, o, .3))
    lamina(P, [(-.80, y0+.05, zb), (.80, y0+.05, zb), (.80, y1-.05, zb), (-.80, y1-.05, zb)], 'negro', (0, 0, -1))
    for i in range(nm if d2 else 0):
        a, b = y0+i*w+.12 if not i else y0+i*w+.03, y0+(i+1)*w-(.12 if i == nm-1 else .03)
        for u, v in ((a, (a+b)/2-.012), ((a+b)/2+.012, b)): lamina(P, [(-.49, u, HMAX+.001), (.49, u, HMAX+.001), (.49, v, HMAX+.001), (-.49, v, HMAX+.001)], '#uv', (0, 0, 1), UVR(tex.REJ))
        if d1 and i: P.box((-.60, y0+i*w-.015, HMAX-.02), (.60, y0+i*w+.015, HMAX+.004), T, 0)
    for s in (1, -1):                                                   # tomas de aire en cuna junto al carenado
        y = 3.75-YJ; z = ztecho(1.05); P.prism([(y-.16, z-.05), (y+.20, z-.05), (y+.20, z+.17), (y+.14, z+.18)], 'x', s*.92, s*1.18, 'gris', .006 if d1 else 0)
    if d2: [P.lathe((x, FIN['M']-.45, ztecho(x)-.02), (0, 0, 1), [(.10, 0), (.09, .05), (0, .075)], 12, 'gris') for x in (-.9, .9)]
def techo_remolque(P):
    """linea de alta tension entre los dos pantografos, sobre aisladores, y sus aparatos"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; x = -1.02; z = ztecho(1.02); N_ = 21 if d1 else 11
    if d2:
        for k in range(N_): y = -6.4+12.8*k/(N_-1); r269.aislador(P, x, y, .13, .045, z, 2)
        for d in (-.035, .035): P.tube([(-.30, -7.95, ALTO+.15), (-.45, -7.40, ALTO+.20), (x+.2+d, -6.75, ALTO+.16), (x+d, -6.4, z+.12), (x+d, 6.4, z+.12), (x+.2+d, 6.75, ALTO+.16), (-.45, 7.40, ALTO+.20), (-.30, 7.95, ALTO+.15)], .020, 7, 'cable', bend=.2)
    for e in (1, -1):
        r269.aislador(P, .55, e*6.95, .34, .075, ALTO-.01, 5); P.box((-.80, e*7.10, ALTO-.08), (-.42, e*6.80, ALTO+.24), 'gris', .012)
        if d2: P.tube([(.55, e*6.95, ALTO+.33), (.45, e*7.2, ALTO+.30), (.30, e*7.55, ALTO+.18)], .011, 6, 'oxido', bend=.05)
        for s in (1, -1): zz = ztecho(.86); P.lathe((s*.86, e*(FIN['R']-.42), zz-.02), (0, 0, 1), [(.11, 0), (.10, .055), (.05, .085), (0, .09)], 12, 'gris')
    for y in (-3.4, 0, 3.4): P.box((-.24, y-.28, ALTO-.05), (.24, y+.28, ALTO+.035), 'techo', .02)

# ================= BOGIE: el de la 440 con el empate de este, mas el balon de aire y las bielas de guiado que se ven en las fotos =================
def bogie(P, t):
    r440.bogie(P, 'M' if t == 'M' else 'R'); lv = P.lv
    if lv == 2: return
    for s in (1, -1):
        P.cyl((s*1.20, -.36, .86), (s*1.20, .30, .86), .105, 16, 'polvo', bev=.03 if lv == 0 else 0); P.viga((s*1.30, -EMP/2-.62, .20), (s*1.30, -EMP/2+.36, .80), .045, .045, (s, 0, 0), 'gris', .004); P.box((s*1.05, -EMP/2-.70, .13), (s*1.33, -EMP/2-.56, .27), 'bastidor', .01); P.viga((s*1.10, -EMP/2-.63, .25), (s*1.06, -EMP/2-.42, .86), .07, .04, (s, 0, 0), 'bastidor', .004)
        P.tube([(s*1.28, EMP/2-.05, .55), (s*1.31, EMP/2-.35, .72), (s*1.22, EMP/2-.60, .92)], .014, 6, 'cable', bend=.08)

# ================= MONTAJE =================
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_447_'+t, 2); P = P3(lv); G = P3(lv); cj = caja(t, lv, G, P); costados(P, G, t); bajos(P, t); techo_motor(P) if t == 'M' else techo_remolque(P)
    if CAB(t): cabina(P, G)
    if lv < 2: interior(P, t)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2: hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{1 if k < 0 else 2}', puertas, t, s, k), s, k) for s in (1, -1) for k in (-1, 1)]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1[t]), (2, E2[t])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    h = EMP/2; b1 = pieza('Bogie_1', bogie, t, M=Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza('Eje_1', r440.eje, t); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-h, h, h, -h)): e.parent = b; e.location = (0, y, 0)
    pan = []
    if t == 'R':                                                        # los de la 269, sobre los bogies del remolque
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i in (1, 2):
            rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in q0]; dy = -YB-r269.YPB-.30; rz.location = (0, dy if i == 1 else -dy, ALTO-r269.ALTO); rz.rotation_euler = (0, 0, 0 if i == 1 else pi)
            a, lo, up, hd = q; a.parent = lo.parent = rz; up.parent = lo; hd.parent = up; lo.location = (0, r269.YPB, r269.ZP); up.location = (0, r269.L1, 0); hd.location = (0, -r269.L2, 0); pan.append((lo, up, hd))
            for o, g in zip((lo, up, hd), r269.giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g                          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data; uvd = det.data.uv_layers[0].data; R = tex.ROT; u0, v0, v1 = R[0]/tex.N, 1-max(q[1]+q[3] for q in tex.RECT.values())/tex.N, 1-R[1]/tex.N
    for p in det.data.polygons:                                         # chapas de muchos lados: un solo tono; rotulos, limpios
        q = uvd[p.loop_indices[0]].uv
        if q.x > u0 and v0 < q.y < v1:
            for i in p.loop_indices: a[i].color = (1, 1, 1, 1)
        elif len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    for o in [cj]+[h_[0] for h_ in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))
    if lv == 0:
        sc.render.fps = 30; sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', 'rotation_euler', [(f, ((1 if i < 2 else -1)*2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.062*sm((f-1)/12), k*.76*sm((f-9)/42), 0)) for f in range(1, 52, 2)])          # primero salen y luego corren por fuera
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
    print(f'{t} LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if '_2' not in k or 'Puertas' in k}, flush=True); return col

def materiales():
    """los de la 440 con las texturas de este tren"""
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace('_440', '_447'), ns); ns['materiales']()
def main():
    t0 = time.time(); OUT = SAL+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); materiales()
    for lv in (0, 1, 2):
        if lv:
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for t in ('M', 'R'):
            c = montar(t, lv)
            for o in bpy.data.objects: o.select_set(o.name in c.objects)
            pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_447_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:
                if not o.name.startswith('Renfe_447'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection                        # en el .blend la unidad aparece formada; el segundo M es una copia enlazada y girada
    for lv in ('', '_LOD1', '_LOD2'):
        O = bpy.data.objects; O['Renfe_447_R'+lv].location.y = E2['M']+E1['R']; cs = bpy.data.collections[f'M{lv or "_LOD0"}']; q = {}
        for o in list(cs.objects): n = o.copy(); n.animation_data_clear(); n.name = 'B.'+o.name; cs.objects.link(n); q[o] = n
        for o, n in q.items(): n.parent = q.get(o.parent)
        b = q[O['Renfe_447_M'+lv]]; b.location.y = 2*E2['M']+LARGO['R']; b.rotation_euler.z = pi
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_447.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
