"""Alvia serie 130 «Patito» (Talgo 250): cabeza motriz M y remolques PE, PP, P, C, T y TE, cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en la M; el lado de la motriz en los remolques extremos; la puerta en los intermedios), Z = 0 en la cabeza del carril. Izquierda del tren = +X.
Las medidas se toman desde el plano de enganche delantero (en la M, la punta del morro): Y = medida - E1. Tren articulado con rodales de un solo eje (ver docs/contrato_modelos.md)."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex, morro                                           # se cargan antes que la 440 para que sus funciones usen este atlas
from morro import PANOS, LIN, linea, arista
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440); r269 = r440.r269
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.pista
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix()
assert r440.tex is tex and r269.tex is tex

# ---- longitudes publicadas: 20,749 la motriz, 12,140 los remolques extremos y 13,140 los intermedios
LM, LE, LI, YO = 20.749, 12.14, 13.14, tex.YO; EMP, RR, RT = 2.80, .505, .440; ZE = 1.00; DX = 3.45          # empate y radio de la motriz, radio del remolque; eje del rodal extremo
E1 = {'M': YO, 'PE': (DX+LE)/2, 'PP': LI/2, 'P': LI/2, 'C': LI/2, 'T': LI/2, 'TE': (DX+LE)/2}; E2 = {t: (LM if t == 'M' else LE if t in ('PE', 'TE') else LI)-a for t, a in E1.items()}
PIV = {'M': (-5.5, 5.5), **{t: (DX-E1[t] if t in ('PE', 'TE') else -E1[t], E2[t]) for t in E1 if t != 'M'}}; BOG = {'M': (1, 2), 'PE': (1, 2), 'TE': (1, 2), 'PP': (2,), 'P': (2,), 'T': (2,), 'C': ()}          # bogies o rodales que trae cada modelo
r440.RR.update(M=RR); FM, FU = .149, .12                                # del testero al plano de enganche
WM, WR = 1.48, 1.471; ZT, ZK, ZB = tex.ZT, tex.ZK, 1.05; xk = lambda z: WM-max(0, z-ZT)*.5918          # motriz: semiancho, borde del costado, canto del techo y bajo de la caja
FT = 20.60                                                              # testero trasero de la motriz
ZPA, F0, F1 = 3.62, 10.0, 17.6                                          # foso de los pantografos
ZS, ZC, ALTO_R = .76, 3.10, 3.365                                       # suelo, cielo raso y techo de los remolques
# ---- costados de los remolques: huecos (d0, d1, z0, z1) a la izquierda (+X) y a la derecha
VA, VC = (1.51, 2.28), (2.00, 2.77); v = lambda z, *q: [(a, b, *z) for a, b in q]
_pp, _p, _t, _te = v(VA, (3.48, 4.97), (5.39, 6.91), (7.31, 8.86), (9.28, 10.79), (11.19, 12.73)), v(VA, (4.85, 6.34), (6.78, 8.25), (8.67, 10.17), (10.67, 12.05)), v(VA, (3.16, 4.62), (5.01, 6.49), (6.93, 8.36), (8.74, 10.20), (10.56, 12.0)), v(VA, (5.55, 6.80), (7.13, 8.38), (8.71, 9.96), (10.29, 11.54)); _pe = v(VA, (5.95, 7.50), (7.95, 9.45), (9.85, 11.30))
VEN = {'PP': (_pp, _pp), 'P': (_p, _p), 'T': (_t, _t), 'TE': (_te+v((1.56, 2.25), (3.32, 3.98)), _te), 'PE': (_pe+v((1.56, 2.25), (4.55, 5.22)), _pe), 'C': (v(VC, (3.19, 4.73), (5.05, 6.58), (6.88, 8.47), (8.81, 10.41), (10.70, 12.24)), v(VC, (9.10, 10.50), (10.90, 12.20)))}
PU, HOJA, ZU, ZD, CORRE = 1.77, .53, .62, 2.74, 1.10; PUE = ('PP', 'P', 'C', 'T')          # puerta: centro, media hoja, bajo, alto y recorrido hacia el centro del coche
CORTE = {'PP': (7.11, 7.11), 'P': (6.56, 6.56), 'T': (6.71, 6.71), 'C': (6.73, 6.57), 'PE': (7.72, 7.72), 'TE': (6.96, 6.96)}          # donde se refleja la textura del costado: un tramo sin huecos
REJ = {('PE', 1): (1.30, 1.99, 1.84, 2.87), ('PE', -1): (4.20, 4.62, 1.84, 2.60), ('TE', 1): (2.10, 2.75, 1.84, 2.87), ('TE', -1): (4.20, 4.62, 1.84, 2.60)}; LOGO = {('PE', 1): 2.78, ('PE', -1): 3.0, ('TE', 1): 1.45, ('TE', -1): 3.0, ('C', -1): 5.6}
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.001 if P.lv == 0 else 0), der, up, n)

# ================= CHAPA =================
def malla(C, G, uvf, eje=2.4):
    """rejilla de puntos (n, m, 3) con normales suaves hacia fuera del eje del coche"""
    G = np.array(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); s = np.sign((n*(G-[0, 0, eje])*[1, 0, 1]).sum(2, keepdims=True)); n *= np.where(s == 0, 1, s); n[np.abs(G[..., 0]) < 1e-6, 0] = 0
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1): q = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); C.cara([G[k] for k in q], [n[k] for k in q], [uvf(*k, G[k]) for k in q])
def canto(P, pts, dx, col, o):
    """canto de un recorte: une una linea de puntos con la misma, metida dx hacia el eje"""
    for a, b in zip(pts, pts[1:]): lamina(P, [a, b, (b[0]-dx, b[1], b[2]), (a[0]-dx, a[1], a[2])], col, o)
def fuelle(P, y0, y1, pf, e):
    """junta de goma negra entre el testero (y0) y el plano de enganche (y1); pf: medio contorno, de abajo al eje"""
    F = ((0, 0), (.3, .035), (.6, .035), (1, .01)) if P.lv < 2 else ((0, 0), (1, 0)); y1 = y0+(y1-y0)*.985; R = [[V((s*(max(x-d, 0)), y0+(y1-y0)*k, z-(d if z > 2.6 else 0))) for s, L in ((1, pf), (-1, pf[-2::-1])) for x, z in L] for k, d in F]; P.loft(R, 'goma')

# ================= MORRO =================
def borde(q, lv):
    """contorno de un pano a partir de sus aristas ('-' = recorrida al reves)"""
    h = (.10, .20, .48)[lv]; r = []
    for k in q:
        if isinstance(k, str):
            m = k[0] == '-'; k = k.lstrip('-')
            if k == 'boca0': p = arista('boca', 200); p = p[p[:, 0] < .5][::(12, 24, 60)[lv]]
            elif k == 'boca2': p = morro._boca2((10, 6, 3)[lv])
            else: L = np.linalg.norm(np.diff(arista(k, 60), axis=0), axis=1).sum(); p = arista(k, max(3, int(round(L/h))+1))
            p = p[::-1] if m else p
        else: p = k
        r += list(p if k is q[0] or (isinstance(k, str) and q[0].lstrip('-') == k) else p[1:] if r and np.allclose(r[-1], p[0]) else p)
    return np.array(r[:-1] if np.allclose(r[0], r[-1]) else r)
SECM = lambda lv: [(1.19, 3.83), (1.10, 3.88), (.90, 3.96), (.60, 4.01), (.30, 4.026), (0, 4.03)] if lv < 2 else [(1.19, 3.83), (.60, 4.01), (0, 4.03)]
def nariz(C, G, P):
    lv = P.lv; d2 = lv < 2; h = (.12, .24, .6)[lv]; pa = (.045, .10, .3)[lv]; Y = lambda d: d-YO; UA = lambda s: lambda p: tex.uv_alto(s*p[0], p[1]); UL = lambda s: lambda p: tex.uv_lado(p[1], p[2], 0)
    eje_ = lambda k, d0, d1, ex=(): np.array([PANOS[k](np.zeros(1), np.array([d]))[0][0] for d in sorted([*np.linspace(d0, d1, max(2, int(round(abs(d1-d0)/(h*1.3)))+1))]+list(ex), reverse=d1 < d0)])*[0, 1, 1]
    pb, lu = (linea('parabrisas', pa*2), linea('luz', pa*2)) if d2 else (None, None)
    for q in (pb, lu):
        if q is not None: q[0][[0, -1], 0] = 0; q[1][[0, -1], 0] = 0
    tras = np.array([PANOS['cabina'](np.array([x]), np.array([5.42]))[0][0] for x, _ in SECM(lv)]); tras[0] = (1.19, 5.42, 3.83); tras[-1, 0] = 0
    fa, ve = (linea('faro', pa), linea('ventana', pa)) if d2 else (None, None); nada = []
    T = (('morro', ('quilla', '-hombro', '-capo', 'tapa2'), [fa] if d2 else nada, UL), ('luna', ('hombro', 'junta', 'cierre', '-pilar'), [ve] if d2 else nada, UL), ('costado', ('bajo', 'testero', '-quilla', '-boca2'), nada, UL),
         ('tapa', ('boca0', 'boca2', '-labio', np.array([(0, .015, 1.235), (0, .02, .92), (0, .12, .75), (0, .40, .56)])[:4 if d2 else 1]), nada, lambda s: lambda p: tex.uv_frente(p[0], p[2])), ('labio', ('labio', '-tapa2', '-media'), nada, UA), ('luna_labio', ('media', '-tapa'), nada, UA),
         ('capo', ('tapa', 'capo', '-visera', eje_('capo', 2.33, .44)), nada, UA), ('cabina', ('visera', 'pilar', tras, eje_('cabina', 5.42, 2.33, [q[0][i, 1] for q in (pb, lu) if q for i in (0, -1)])), [pb, lu] if d2 else nada, UA))
    F3 = lambda s, p: V((s*p[0], p[1]-YO, p[2])); N3 = lambda s, n: V((s*n[0], n[1], n[2]))
    for k, bo, hu, uf in T:
        p, N, tri, tag = morro.malla(k, borde(bo, lv), [q[0] for q in hu], h); N[np.abs(p[:, 0]) < 1e-6, 0] = 0
        if k == 'luna': w = np.clip((p[:, 1:2]-4.7)/.35, 0, 1); N = N*(1-w)+np.array([.86, 0, .51])*w; N /= np.linalg.norm(N, axis=1, keepdims=True)          # la esquina de atras enlaza con el faldon del techo
        for s in (1, -1):
            U = uf(s)
            for f, t in zip(tri, tag):
                q = [F3(s, p[i]) for i in f]; n = [N3(s, N[i]) for i in f]
                if t >= 0: lamina(G, [a-b*.004 for a, b in zip(q, n)], '$cristal', sum(n, V())); continue
                C.cara(q, n, [U(p[i]) for i in f])
                if d2 and k in ('luna', 'cabina') and p[f][:, 1].min() > 2.9: lamina(P, [a-(b*.05 if k == 'cabina' else V((s*.05, 0, .01))) for a, b in zip(q, n)], 'forro', -n[0])
    def aro(s, k, w, a, col, cer=True, abajo=-.02):
        """junquillo que sigue la linea k: w hacia dentro y hacia fuera, a de resalte"""
        p, n = linea(k, pa) if k not in ('parabrisas', 'luz') else (pb if k == 'parabrisas' else lu)
        if not cer: p, n = np.vstack([p, p[-2::-1]*[-1, 1, 1]]), np.vstack([n, n[-2::-1]*[-1, 1, 1]]); p, n = p[:-1], n[:-1]
        p = [F3(s, q) for q in p]; n = [N3(s, q) for q in n]; c = sum(p, V())/len(p); L = len(p); r = [[], [], [], []]
        for i in range(L):
            d = (p[(i+1) % L]-p[i-1]).cross(n[i]).normalized(); d = d if d.dot(p[i]-c) > 0 else -d
            for q, u, z in zip(r, (-w[0], -w[0], w[1], w[1]), (abajo, a, a, -.004)): q.append(p[i]+d*u+n[i]*z)
        P.add([q for z in r for q in z], [(i*L+j, i*L+(j+1) % L, ((i+1) % 4)*L+(j+1) % L, ((i+1) % 4)*L+j) for i in range(4) for j in range(L)], col)
    if d2:
        aro(1, 'parabrisas', (.012, .020), .004, 'goma', False); aro(1, 'luz', (.008, .012), .003, 'goma', False)
        for s in (1, -1):
            aro(s, 'faro', (.004, .010), .003, 'visor'); aro(s, 'ventana', (.008, .016), .005, 'goma'); p = [F3(s, q) for q in fa[0]]; c = sum(p, V())/len(p); b = [c+(q-c)*.94+V((-s*.13, .10, -.05)) for q in p]; lamina(P, b, 'alu', (s, -.4, .4))
            for i in range(len(p)): j = (i+1) % len(p); lamina(P, [p[i], p[j], b[j], b[i]], 'gris', c-p[i])
            for x, y, z, r, k in ((1.135, 2.01, 1.735, .078, '$faro'), (.985, 1.70, 1.72, .078, 'optroja')):          # caja negra con el faro blanco y el piloto rojo
                o = V((s*x, Y(y), z)); d = V((s*.30, -.92, .22)).normalized(); P.lathe(o, d, [(r+.012, -.05), (r+.012, .012), (r, .016), (r-.006, .004)], 20, 'alu', False); P.lathe(o, d, [(r, -.005), (r*.6, .010), (0, .016)], 18, k)
            for x, y, z, r in ((.875, 1.33, 1.65, .040), (.80, 1.06, 1.61, .030)): o = V((s*x, Y(y), z)); d = V((s*.4, -.85, .3)).normalized(); P.lathe(o, d, [(r+.008, -.03), (r+.008, .008), (r, .008), (0, .012)], 12, 'visor')
    # ---- rejilla del capo: lamas transversales dentro de un marco
    (xa, da, _), (xb, db, _) = LIN['rejilla'][1:3]; n = V((0, -.42, .91)).normalized()
    def pt(u, w, o=0.): d = db+(da-db)*w; x = (2*u-1)*(xb+(xa-xb)*w); return V(PANOS['capo'](np.array([abs(x)]), np.array([d]))[0][0]*[-1 if x < 0 else 1, 1, 1])-V((0, YO, 0))+n*o          # sigue el bombeo de la chapa
    if d2:
        us = (0, .33, .67, 1); m = 6 if lv == 0 else 4
        for a, b in zip(us, us[1:]):
            lamina(P, [pt(a, 0, .004), pt(b, 0, .004), pt(b, 1, .004), pt(a, 1, .004)], 'negro', n)
            for k in range(m): w = (k+.5)/m; P.viga(pt(a, w, .010), pt(b, w, .010), .048, .012, n, 'gris', 0)
            for w in (0, 1): P.viga(pt(a, w, .008), pt(b, w, .008), .022, .022, n, 'visor', 0)
        for u in us: P.viga(pt(u, 0, .010), pt(u, 1, .010), .022, .018, n, 'visor' if u in (0, 1) else 'gris', 0)
    # ---- banda oscura y parachoques con ranuras
    B = [(.50, .47), (.62, .60), (.75, .74), (.95, 1.10), (1.09, 1.60), (1.28, 2.20), (1.37, 2.74)] if d2 else [(.50, .47), (.95, 1.10), (1.36, 2.74)]; bj = arista('bajo', len(B)*2)
    for s in (1, -1):
        su = [(.55, .485, .640), *[(np.interp(y+.02, bj[:, 1], bj[:, 0])-.004, y+.02, np.interp(y+.02, bj[:, 1], bj[:, 2])+.004) for _, y in B[1:]]]
        for (u, v_), (p, q) in zip(zip(su, su[1:]), zip(B, B[1:])): lamina(P, [F3(s, u), F3(s, v_), F3(s, (*q, .37)), F3(s, (*p, .37))], 'faldon', (s, -.6, -.2))
        lamina(P, [F3(s, (x, y, .37)) for x, y in B]+[(0, Y(2.74), .37), (0, Y(.45), .37)], 'faldon', (0, 0, -1)); lamina(P, [F3(s, (1.36, 2.74, .37)), F3(s, (1.45, 2.74, .62)), (0, Y(2.74), .62), (0, Y(2.74), .37)], 'negro', (0, 1, 0))
        q = [(0, .40, .562), *[tuple(z) for z in arista('boca', 60) if 0 < z[0] < .56 and z[2] < .66][::(6, 12, 30)[lv]], (.55, .485, .640)]; lamina(P, [F3(s, z) for z in q]+[F3(s, (.50, .50, .36)), (0, Y(.46), .36)], 'negro', (0, -1, 0))
        co = [(0, .40), (.30, .415), (.50, .475), (.62, .60), (.70, .76)] if d2 else [(0, .40), (.50, .475), (.70, .76)]; dn = [(x*.94, y+.07) for x, y in co]; F = lambda L, k, z, o=0.: V((s*L[k][0], Y(L[k][1]-o), z))
        for k in range(len(co)-1):
            n = V((s*(co[k+1][1]-co[k][1]), -(co[k+1][0]-co[k][0]), 0)).normalized(); zz = ((.545, .50), (.475, .44), (.415, .38), (.355, .315)) if d2 else ((.545, .315),)
            for a, b in zz: lamina(P, [F(co, k, a), F(co, k+1, a), F(co, k+1, b), F(co, k, b)], 'hierro', n); [lamina(P, [F(co, k, z), F(co, k+1, z), F(co, k+1, z)-n*.05, F(co, k, z)-n*.05], 'hierro', (0, 0, o)) for z, o in ((a, 1), (b, -1))]
            if d2: lamina(P, [F(co, k, .55)-n*.05, F(co, k+1, .55)-n*.05, F(co, k+1, .32)-n*.05, F(co, k, .32)-n*.05], 'negro', n); q = F(co, k, .43); P.box(q+V((-.02, -.002, -.115)), q+V((.02, .04, .115)), 'hierro', 0)
            lamina(P, [F(co, k, .315), F(co, k+1, .315), F(dn, k+1, .28), F(dn, k, .28)], 'hierro', n+V((0, 0, -.8)))
        lamina(P, [F(dn, k, .28) for k in range(len(dn))]+[(0, Y(dn[-1][1]), .28)], 'negro', (0, 0, -1))
    if d2:
        P.cyl((0, Y(.02), .872), (0, Y(.10), .872), .045, 12, 'negro'); P.box((-.05, Y(.03)-.02, .858), (.05, Y(.06), .886), 'acero', .003)          # gancho de remolque en la tapa
        q = lambda x, d, o: V(PANOS['cabina'](np.array([abs(x)]), np.array([d]))[0][0]*[1 if x >= 0 else -1, 1, 1])+V((0, -YO, 0))+V((0, -.6, .8))*o          # limpiaparabrisas de un solo brazo
        P.cyl(q(.02, 2.68, -.02), q(.02, 2.68, .045), .035, 10, 'negro'); P.tube([q(.02, 2.68, .045), q(-.16, 3.1, .05), q(-.30, 3.45, .04)], .014, 6, 'negro'); P.tube([q(-.30, 3.02, .02), q(-.31, 3.45, .03), q(-.28, 3.90, .02)], .010, 5, 'goma')
def cabina(P):
    """interior del puesto de conduccion y faros altos"""
    if P.lv > 1: return
    Y = lambda d: d-YO; P.box((-.95, Y(3.35), 1.76), (.95, Y(3.85), 2.42), 'mesa', .04); P.box((-.88, Y(3.30), 2.42), (.88, Y(3.80), 2.54), 'mesa', .04); P.box((-.42, Y(3.42), 2.54), (.42, Y(3.50), 2.70), 'negro', .02)
    P.box((-.28, Y(4.35), 2.12), (.28, Y(4.85), 2.26), 'asiento', .04); P.box((-.27, Y(4.80), 2.24), (.27, Y(4.92), 2.92), 'asiento', .04); P.box((-.15, Y(4.80), 2.94), (.15, Y(4.90), 3.12), 'asiento', .04); P.cyl((0, Y(4.6), 1.76), (0, Y(4.6), 2.13), .06, 10, 'negro')
    lamina(P, [(-1.42, Y(5.30), 1.76), (1.42, Y(5.30), 1.76), (1.42, Y(5.30), 3.30), (1.17, Y(5.30), 3.72), (.6, Y(5.30), 3.90), (-.6, Y(5.30), 3.90), (-1.17, Y(5.30), 3.72), (-1.42, Y(5.30), 3.30)], 'interior', (0, -1, 0)); P.box((-.35, Y(5.25), 1.76), (.35, Y(5.29), 3.6), 'forro', .01)
    lamina(P, [(-1.36, Y(2.8), 1.76), (1.36, Y(2.8), 1.76), (1.42, Y(5.30), 1.76), (-1.42, Y(5.30), 1.76)], 'suelo', (0, 0, 1)); lamina(P, [(-1.36, Y(2.8), 1.76), (1.36, Y(2.8), 1.76), (.85, Y(2.8), 2.40), (-.85, Y(2.8), 2.40)], 'negro', (0, 1, 0))
    for s in (1, -1): lamina(P, [(s*1.40, Y(2.8), 1.76), (s*1.42, Y(5.30), 1.76), (s*1.42, Y(5.30), 3.30), (s*1.42, Y(4.8), 3.05), (s*1.42, Y(4.1), 2.60), (s*1.40, Y(3.2), 2.06)], 'forro', (-s, 0, 0))
    lamina(P, [(-.80, Y(4.22), 3.44), (.80, Y(4.22), 3.44), (.80, Y(5.0), 3.72), (-.80, Y(5.0), 3.72)], 'forro', (0, 0, 1)); lamina(P, [(-.80, Y(4.22), 3.43), (.80, Y(4.22), 3.43), (.80, Y(5.0), 3.71), (-.80, Y(5.0), 3.71)], 'forro', (0, 0, -1))
    for x in (-.22, -.095, .095, .22): P.lathe((x, Y(4.60), 3.70), (0, -.62, .78), [(.055, -.06), (.055, .02), (.04, .03), (0, .035)], 16, '$faro')
    P.box((-.30, Y(4.50), 3.56), (.30, Y(4.78), 3.66), 'gris', .01)

# ================= CABEZA MOTRIZ =================
RJ = ((7.13, 8.20), (14.90, 15.90), (18.45, 19.55)); RZ = (3.53, 3.80)
def caja_m(C, G, P):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda d: d-YO; nariz(C, G, P); cabina(P); DC = tex.DC; UT = lambda d, x: tex.uv_techo(d, min(1.38, abs(x)*1.03), True); h = (.10, .20, .48)[lv]; sj = [tuple(p[1:]) for p in borde(('junta',), lv)]; te = [tuple(p[1:]) for p in borde(('testero',), lv) if p[2] > .9]
    tr = [(3.01, 1.64), (3.59, 1.53), (3.59, 1.73)]; pu = [(5.60, 1.76), (6.34, 1.76), (6.34, 3.31), (5.60, 3.31)]
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, o=0.: V((s*(xk(z)+o), Y(d), z)); NK = (s*.86, 0, .51)
        C.panel([(2.70, .885), (3.83, .972), (4.80, ZB), (DC, ZB), (DC, ZT)]+sj[::-1][:-1]+te[::-1], [pu, tr] if d2 else [], S, X, lambda d, z: tex.uv_lado(d, z, 0)); C.panel([(DC, ZB), (FT, ZB), (FT, ZT), (DC, ZT)], [], S, X, lambda d, z: tex.uv_lado(d, z, 1))
        # ---- faldon inclinado del techo, con las rejillas y la muesca de los pantografos
        ci = [tuple(p[1:]) for p in borde(('cierre',), lv)]; hr = lambda a, b: [(a, RZ[0]), (b, RZ[0]), (b, RZ[1]), (a, RZ[1])]; H = [hr(*q) for q in RJ] if d2 else []
        for t, (a, b) in enumerate(((0, DC), (DC, FT))):
            ext = [(5.07, ZT), (DC, ZT), (DC, ZK)]+ci[::-1][:-1] if not t else [(DC, ZT), (FT, ZT), (FT, ZK)]+([(17.6, ZK), (17.5, 3.62), (16.8, 3.62), (16.7, ZK)] if d2 else [])+[(DC, ZK)]; hh = [q for q in H if a < q[0][0] < b]; C.panel(ext, hh, S, NK, lambda d, z: tex.uv_lado(d, z, t)); a2 = max(a, F0)
            if d2: panel(P, [(a2, 3.60), (min(b, F1), 3.60)]+([(min(b, F1), ZK)] if not t else [(17.6, ZK), (17.5, 3.62), (16.8, 3.62), (16.7, ZK)])+[(a2, ZK)], [], lambda d, z: S(d, z, -.02), 'carena', (-s*.86, 0, -.51))
        for q in (hr(*q) for q in RJ):
            if d2:
                lamina(P, [S(d, z, -.07) for d, z in q], 'negro', NK); marco(P, q, S, -.012, .012, -.07, .005, 'carena'); a, b = q[0][0], q[1][0]
                for k in range(6 if d1 else 4): z = RZ[0]+.025+(RZ[1]-RZ[0]-.05)*k/(5 if d1 else 3); P.viga(S(a+.01, z, -.02), S(b-.01, z, -.02), .026, .012, (s*.7, 0, -.4), 'lama', 0)
            else: lamina(P, [S(d, z, .008) for d, z in q], 'negro', NK)
        # ---- puerta de la cabina, algo metida, con pasamanos y estribo
        if d2:
            lamina(P, [S(3.01, 1.64), S(3.59, 1.53, -.11), S(3.59, 1.73, -.11)], 'negro', X); lamina(P, [S(3.59, 1.53), S(3.59, 1.73), S(3.59, 1.73, -.11), S(3.59, 1.53, -.11)], 'visor', (0, -1, 0)); [lamina(P, [S(3.01, 1.64), S(3.59, z), S(3.59, z, -.11)], 'negro', (0, 0, o)) for z, o in ((1.53, 1), (1.73, -1))]
            lamina(P, [S(*q, -.014) for q in pu], '#uv', X, [tex.uv_lado(q[0]+(.12 if q[0] < 6 else -.12), q[1]+.02, 0) for q in pu]); q = pu+pu[:1]
            for (a, z), (b, w) in zip(q, q[1:]): lamina(P, [S(a, z), S(b, w), S(b, w, -.014), S(a, z, -.014)], 'goma', (0, 1 if a == b == 5.60 else -1 if a == b else 0, 0 if a == b else 1 if z < 2 else -1))
            for a, b in ((5.72, 5.68), (6.50, 6.54)): P.tube([S(a, 3.06, 0), S(a, 3.06, .05), S(b, 2.6, .055), S(b, 1.5, .055), S(a, 1.14, .05), S(a, 1.14, 0)], .013, 8, 'acero', bend=.04, seg=3)
            for z, w in ((2.74, 2.45), (2.18, 1.87)): lamina(P, [S(d, h_, -.012) for d, h_ in rr((5.70, w), (5.84, z), .065, 4)], 'gris', X); P.box(S(5.755, w+.02, -.014), S(5.775, z-.02, .004), 'acero', .003)
            P.box(S(5.62, 1.725, -.01), S(6.32, 1.745, .035), 'acero', .003); panel(P, [(5.83, 1.13), (6.29, 1.13), (6.29, 1.40), (5.83, 1.40)], [], lambda d, z: S(d, z, .002), 'negro', X); P.box(S(5.86, 1.15, -.01), S(6.26, 1.18, .012), 'acero', .003)
            P.box(S(6.52, 2.99, -.01), S(7.02, 3.10, .035), 'blanco', .015); lamina(P, [S(6.54, 3.0, .037), S(6.70, 3.0, .037), S(6.70, 3.09, .037), S(6.54, 3.09, .037)], 'visor', X)          # camara retrovisora
            rotulo(P, 'n17', S(6.02, 1.565, .002), (0, s, 0), (0, 0, 1), X); rotulo(P, 'uic', S(11.80, 1.142, .002), (0, s, 0), (0, 0, 1), X); rotulo(P, 'picto', S(6.75, 1.142, .002), (0, s, 0), (0, 0, 1), X); rotulo(P, 'v250', S(15.6, 1.64, .002), (0, s, 0), (0, 0, 1), X); rotulo(P, 'aviso', S(20.2, 2.95, .002), (0, s, 0), (0, 0, 1), X)
        rotulo(P, 'renfe', S(12.48, 2.40, .002 if d2 else .006), (0, s, 0), (0, 0, 1), X)
        # ---- pieza baja delantera, faldon entre bogies y remate trasero
        xb = lambda z: WM-max(0, 1.05-z)*.07; B = lambda d, z: V((s*xb(z), Y(d), z)); U = lambda q: [tex.uv_lado(d, z, 0 if max(p[0] for p in q) <= DC else 1) for d, z in q]; piel = lambda q: (lamina(P, [B(*p) for p in q], '#uv', X, U(q)), lamina(P, [B(*p)-V((s*.03, 0, 0)) for p in q], 'negro', (-s, 0, 0)) if d2 else None)
        piel([(2.70, .613), (3.46, .613), (3.83, .972), (2.70, .885)]); piel([(18.10, 1.01), (19.04, .76), (FT, .61), (FT, ZB), (18.10, ZB)]); piel([(8.33, ZB), (8.33, .66), (8.42, .57), (DC, .57), (DC, ZB)]); piel([(DC, ZB), (DC, .57), (14.61, .57), (14.61, ZB)])
        lamina(P, [B(8.42, .57), B(14.61, .57), (s*1.30, Y(14.5), .30), (s*1.30, Y(8.6), .30)], 'faldon', (s, 0, -.5)); lamina(P, [B(2.70, .613), B(3.46, .613), (s*1.38, Y(3.3), .39), (s*1.36, Y(2.74), .37)], 'faldon', (s, 0, -.3))
        if d2:
            for d in (9.5, 10.8, 13.2): lamina(P, [B(d-.004, 1.045)+V((s*.0015, 0, 0)), B(d+.004, 1.045)+V((s*.0015, 0, 0)), B(d+.004, .575)+V((s*.0015, 0, 0)), B(d-.004, .575)+V((s*.0015, 0, 0))], 'negro', X)
        # ---- cubierta
        se = SECM(lv); bt = np.array([PANOS['cabina'](np.array([x]), np.array([5.42]))[0][0] for x, _ in se]); bt[0] = (1.19, 5.42, 3.83); r0 = [(x, z) for x, z in bt[:, [0, 2]]]
        for a, b, ra, rb, hasta in ((5.42, 6.10, r0, se, 0), (6.10, F0, se, se, 0), (F0, F1, se, se, 1), (F1, FT, se, se, 0)):
            q = range(0, len(se)-(len(se)-2 if hasta else 0)); malla(C, [[(s*r[i][0], Y(d), r[i][1]) for i in q] for d, r in ((a, ra), (b, rb))], lambda i, j, p: UT(p[1]+YO, p[0]))
            if hasta: x, z = se[q[-1]]; lamina(P, [(s*x, Y(a), z), (s*x, Y(b), z), (s*x, Y(b), ZPA), (s*x, Y(a), ZPA)], 'negro', (-s, 0, 0))
    x = SECM(lv)[1][0]; lamina(P, [(-x, Y(F0), ZPA), (x, Y(F0), ZPA), (x, Y(F1), ZPA), (-x, Y(F1), ZPA)], 'hierro', (0, 0, 1)); so = SECM(lv)[1:]
    for d, o in ((F0, 1), (F1, -1)): lamina(P, [(-x, Y(d), ZPA), (x, Y(d), ZPA)]+[(a, Y(d), z) for a, z in so]+[(-a, Y(d), z) for a, z in so[-2::-1]], 'carena', (0, o, 0))
    pf = [(1.45, .62), (WM, ZB), (WM, ZT)]+SECM(lv); C.panel([p for p in pf]+[(-a, z) for a, z in pf[-2::-1]], [], lambda a, z: (a, Y(FT), z), (0, 1, 0), lambda a, z: tex.sw('visor')); m = [(max(a-.10, 0), z-(.10 if z > 2 else 0)) for a, z in pf[1:]]; fuelle(P, Y(FT), Y(LM), m, 1)
    if d2:                                                              # antenas, registros, aisladores y cables del techo
        P.box((-.16, Y(5.75), 4.0), (.16, Y(6.05), 4.06), 'negro', .02); P.cyl((.0, Y(6.5), 4.0), (.0, Y(6.5), 4.15), .035, 10, 'blanco', r2=.022)
        for a, b in ((6.3, 7.9), (8.1, 9.8)): P.box((-.85, Y(a), 3.99), (.85, Y(b), 4.045), 'chapa', .012)
        for y in (13.45, 14.35, 17.25): [r269.aislador(P, a, Y(y), .20, .07, ZPA, 4) for a in (-.72, .72)]
        P.tube([(.72, Y(13.45), ZPA+.21), (.76, Y(13.9), ZPA+.25), (.72, Y(14.35), ZPA+.21), (.74, Y(17.25), ZPA+.21)], .018, 7, 'cable', bend=.1); P.tube([(-.72, Y(13.45), ZPA+.21), (-.72, Y(17.25), ZPA+.21)], .016, 7, 'oxido')
        P.box((-1.0, Y(13.6), ZPA), (-.80, Y(14.2), ZPA+.20), 'hierro', .02); P.box((-.35, Y(13.55), ZPA), (.35, Y(14.25), ZPA+.16), 'cofre', .02)
        for y in (18.0, 19.3): P.box((-.55, Y(y), 4.0), (.55, Y(y)+1.0, 4.045), 'carena', .012)
        r269.aislador(P, .18, Y(20.2), .12, .06, 4.02, 3); P.tube([(.18, Y(17.5), ZPA+.30), (.18, Y(17.75), 4.16), (.18, Y(20.2), 4.15), (.18, Y(20.45), 4.17), (.18, Y(LM)-.004, 4.12)], .028, 8, 'cable', bend=.10)
    else: P.box((-.85, Y(6.3), 3.99), (.85, Y(9.8), 4.045), 'chapa', 0)
    # ---- bajos
    for a, b in ((2.74, 8.33), (14.61, FT)): lamina(P, [(-1.45, Y(a), ZB-.03), (1.45, Y(a), ZB-.03), (1.45, Y(b), ZB-.03), (-1.45, Y(b), ZB-.03)], 'negro', (0, 0, -1))
    lamina(P, [(-1.30, Y(8.6), .30), (1.30, Y(8.6), .30), (1.30, Y(14.5), .30), (-1.30, Y(14.5), .30)], 'faldon', (0, 0, -1)); lamina(P, [(-1.36, Y(2.74), .37), (1.36, Y(2.74), .37), (1.38, Y(3.3), .39), (-1.38, Y(3.3), .39)], 'faldon', (0, 0, -1))
    for a, b, o in ((8.33, 8.6, -1), (14.61, 14.5, 1), (3.55, 3.3, 1)): lamina(P, [(-1.44, Y(a), ZB-.03), (1.44, Y(a), ZB-.03), (1.44, Y(a), .60), (1.30, Y(b), .30 if a > 5 else .39), (-1.30, Y(b), .30 if a > 5 else .39), (-1.44, Y(a), .60)], 'negro', (0, o, 0))
    if d2: P.box((-.12, Y(20.3), .55), (.12, Y(FT+.10), .80), 'negro', .02)

# ================= REMOLQUES =================
BAJ = [(1.40, .55), (1.44, .70), (1.462, .86), (WR, .95)]
def alto_r(lv):
    """medio perfil alto, del costado al eje: (x, z, desarrollo desde el eje)"""
    P = [(WR, 2.85), (1.468, 2.91), (1.452, 2.97), (1.43, 3.04), (1.395, 3.11), (1.34, 3.18), (1.27, 3.23), (1.15, 3.275), (1.0, 3.31), (.75, 3.34), (.5, 3.355), (.25, 3.363), (0, ALTO_R)]; P = P if lv == 0 else [P[i] for i in ((0, 2, 4, 6, 8, 10, 12) if lv == 1 else (0, 2, 6, 12))]; d = 0; Q = []
    for i in range(len(P)-1, -1, -1): d += math.dist(P[i], P[i+1]) if i < len(P)-1 else 0; Q.append((*P[i], d))
    return Q[::-1]
def caja_r(C, G, P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Lg = E1[t]+E2[t]; Y = lambda d: d-E1[t]; K = alto_r(lv); ext = t in ('PE', 'TE'); nr = (5, 2, 1)[lv]; xb = lambda z: float(np.interp(z, [q[1] for q in BAJ], [q[0] for q in BAJ])); con = t in PUE
    hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .085, nr); hp = [(PU-HOJA, .95), (PU-HOJA, ZD), (PU+HOJA, ZD), (PU+HOJA, .95)]; ini = FU if not ext else .42; N0, N1 = (.60 if not ext else ini), Lg-.20
    for s in (1, -1):
        S = lambda d, z, o=0.: V((s*(xb(z)+o), Y(d), z)); X = (s, 0, 0); der = (0, s, 0); up = (0, 0, 1); W_ = VEN[t][0 if s > 0 else 1]; co = CORTE[t][0 if s > 0 else 1]; UC = lambda d, z: tex.uv_coche(d-co, z)
        for a, b in ((ini, co), (co, Lg-FU)):
            H = [hv(q) for q in W_ if a < q[0] < b] if d2 else []; e = [(a, .95)]+(hp if con and d2 and a < PU < b else [])+[(b, .95), (b, 2.85), (a, 2.85)]; C.panel(e, H, S, X, UC)
            # bajo curvado, partido por la puerta, los rodales y el paso de rueda
            for (x0, z0), (x1, z1) in zip(BAJ, BAJ[1:]) if d2 else ((BAJ[0], BAJ[2]), (BAJ[2], BAJ[3])):
                c0, c1 = (a, b) if z1 > .9 else (max(a, N0), min(b, N1)); T = [(c0, c1)]
                for u, w in ([(PU-HOJA, PU+HOJA)] if con and d2 else [])+([(2.96, 4.10)] if ext and z1 < .9 else []): T = [q for g0, g1 in T for q in ((g0, min(g1, u)), (max(g0, w), g1)) if q[1]-q[0] > .01]
                for u, w in T: n0, n1 = [V((s, 0, -.27*k)) for k in ((.95-z0)/.4, (.95-z1)/.4)]; C.cara([S(u, z0), S(w, z0), S(w, z1), S(u, z1)], [n0, n0, n1, n1], [UC(u, z0), UC(w, z0), UC(w, z1), UC(u, z1)])
            m = [q for q in K if q[1] < 2.975]; j = len(m)-1; malla(C, [[(s*x, Y(d), z) for x, z, _ in m] for d in (a, b)], lambda i, j, p: UC(p[1]+E1[t], p[2])); malla(C, [[(s*x, Y(d), z) for x, z, _ in K[j:]] for d in (a, b)], lambda i, k, p: tex.uv_techo(p[1]+E1[t]-co, K[j+k][2]))
        if d2:                                                          # cantos de los recortes de los rodales y la rueda
            L = [(N1, .55), (N1, .86), (Lg-FU, .86)]; canto(P, [S(*q) for q in L[:2]], s*.10, 'negro', (0, 1, 0)); canto(P, [S(*q) for q in L[1:]], s*.10, 'negro', (0, 0, -1))
            for a, b, z in ((FU, .60, .86),) if not ext else ((2.96, 4.10, .86),): canto(P, [S(b, .55), S(b, z)], s*.10, 'negro', (0, -1, 0)); canto(P, [S(a, z), S(b, z)], s*.10, 'negro', (0, 0, -1)); canto(P, [S(a, .55), S(a, z)], s*.10, 'negro', (0, 1, 0)) if ext else None
        # ---- ventanas enrasadas en una banda oscura
        zs = lambda q: q[2] == W_[0][2]; F_ = sorted(q for q in W_ if zs(q) and q[1]-q[0] > 1)
        for q in W_:
            if d2: marco(P, hv(q), S, -.012, .012, -.03, .002, 'goma'); lamina(G, [S(d, z, -.003) for d, z in hv(q)], '$cristal', X)
            else: lamina(P, [S(d, z, .007) for d, z in hv(q)], 'vidrio', X)
        for q, r in zip(F_, F_[1:]): lamina(P, [S(q[1]-(.0 if not d2 else -.010), q[2]+.004, .0015 if d2 else .005), S(r[0]-.010, q[2]+.004, .0015 if d2 else .005), S(r[0]-.010, q[3]-.004, .0015 if d2 else .005), S(q[1]+.010, q[3]-.004, .0015 if d2 else .005)], 'azul', X)
        # ---- puerta: jambas, peldano y dintel
        if con:
            if d2:
                for d, o in ((PU-HOJA, 1), (PU+HOJA, -1)): canto(P, [S(d, z) for z in (ZU-.07, .70, .86, .95, ZD)], s*.12, 'forro', (0, o, 0))
                canto(P, [S(PU-HOJA, ZD), S(PU+HOJA, ZD)], s*.12, 'forro', (0, 0, -1)); P.box(S(PU-HOJA, .54, -.14), S(PU+HOJA, ZU-.008, -.012), 'acero', 0); P.box((s*1.10, Y(PU-HOJA), .60), (s*1.36, Y(PU+HOJA), ZS), 'suelo', 0); P.box(S(PU-HOJA-.10, ZD+.10, -.01), S(PU+HOJA+.10, ZD+.115, .014), 'blanco', 0)
                lamina(P, [S(d, z, .002) for d, z in rr((.68, 2.09), (1.06, 2.33), .05, nr)], 'negro', X); rotulo(P, 'panel', S(.87, 2.21, .004), der, up, X); rotulo(P, 'mandos', S(1.06, 1.72, .002), der, up, X); rotulo(P, 'talgo', S(.95, .99, .002), der, up, X); P.cyl(S(.72, 1.78, -.01), S(.72, 1.78, .004), .045, 14, 'visor'); P.box(S(2.755, .98, -.01), S(2.763, 2.82, .0015), 'negro', 0)
            else:
                for d in (PU-HOJA, PU+HOJA): lamina(P, [S(d-.008, .96, .004), S(d+.008, .96, .004), S(d+.008, ZD, .004), S(d-.008, ZD, .004)], 'negro', X)
                lamina(P, [S(d, z, .006) for d, z in rr((PU-.17, 1.72), (PU+.17, 2.32), 0, 1)], 'vidrio', X)
        if (t, s) in LOGO: rotulo(P, 'renfe2', S(LOGO[t, s], 2.62, .002 if d2 else .006), der, up, X)
        if (t, s) in REJ:                                               # rejilla vertical con su marco
            a, b, z0, z1 = REJ[t, s]; q = rr((a, z0), (b, z1), .04, nr)
            if d2:
                lamina(P, [S(d, z, .002) for d, z in q], 'visor', X); marco(P, q, S, -.018, .012, -.004, .010, 'blanco'); n = int((b-a)/(.045 if d1 else .09))
                for k in range(1, n): P.box(S(a+(b-a)*k/n-.010, z0+.02, 0), S(a+(b-a)*k/n+.010, z1-.02, .008), 'blanco', 0)
                P.box(S(a+.02, (z0+z1)/2-.02, 0), S(b-.02, (z0+z1)/2+.02, .009), 'blanco', 0)
            else: lamina(P, [S(d, z, .005) for d, z in q], 'gris', X)
        if d2:
            rotulo(P, 'uicr', S(Lg-1.35, .985, .002), der, up, X); rotulo(P, 'eje', S(.42, 1.01, .002), der, up, X) if not ext else None; rotulo(P, 'gato', S(Lg-.62, .72, .003), der, (s*.137, 0, 1), X); rotulo(P, 'gato', S(4.45 if ext else 2.9, .72, .003), der, (s*.137, 0, 1), X)
            if ext: rotulo(P, 'v250', S(1.75, .78, .004), der, (s*.137, 0, 1), X); P.box(S(.92, .585, -.02), S(2.32, .592, .004), 'negro', 0); P.box(S(.92, .60, -.02), S(.928, .83, .004), 'negro', 0); P.box(S(2.312, .60, -.02), S(2.32, .83, .004), 'negro', 0); P.box(S(5.12, .98, -.01), S(5.127, 2.82, .0015), 'negro', 0) if s < 0 else None
        # ---- bajos oscuros
        lamina(P, [S(max(N0, 4.10 if ext else 0), .55), S(N1, .55), (s*1.26, Y(N1-.12), .30), (s*1.26, Y((4.10 if ext else N0)+.12), .30)], 'faldon', (s, 0, -.6))
        if ext: lamina(P, [S(.42, .55), S(2.96, .55), (s*1.26, Y(2.84), .30), (s*1.26, Y(.60), .30)], 'faldon', (s, 0, -.6))
    # ---- fondo, y mamparas de los pasos de rueda
    for a, b in (((N0, N1),) if not ext else ((.42, 2.96), (4.10, N1))):
        lamina(P, [(-1.26, Y(a+.12), .30), (1.26, Y(a+.12), .30), (1.26, Y(b-.12), .30), (-1.26, Y(b-.12), .30)], 'faldon', (0, 0, -1))
        for d, e, o in ((a, a+.12, -1), (b, b-.12, 1)): lamina(P, [(-1.39, Y(d), .56), (1.39, Y(d), .56), (1.26, Y(e), .30), (-1.26, Y(e), .30)], 'negro', (0, o, -.3)); lamina(P, [(-1.39, Y(d), .56), (1.39, Y(d), .56), (1.39, Y(d), .92), (-1.39, Y(d), .92)], 'negro', (0, o, 0))
    for a, b in ((FU, .60), (Lg-.20, Lg-FU)) if not ext else ((2.96, 4.10), (Lg-.20, Lg-FU)): lamina(P, [(-1.42, Y(a), .92), (1.42, Y(a), .92), (1.42, Y(b), .92), (-1.42, Y(b), .92)], 'negro', (0, 0, -1)); [lamina(P, [(s*.42, Y(a), .36), (s*.42, Y(b), .36), (s*.42, Y(b), .92), (s*.42, Y(a), .92)], 'negro', (s, 0, 0)) for s in (1, -1)]          # y un fondo negro tras las ruedas
    # ---- testeros y fuelles
    pf = [(1.462, .86), (WR, .95)]+[(x, z) for x, z, _ in K]; todo = lambda q: q+[(-a, z) for a, z in q[-2::-1]]; mf = [(1.12, .95), (1.12, 2.75), (1.04, 3.0), (.8, 3.12), (0, 3.16)]
    for e, d in ((-1, FU), (1, Lg-FU)):
        if e < 0 and ext: continue
        C.panel(todo(pf), [], lambda a, z: (a, Y(d), z), (0, e, 0), lambda a, z: tex.sw('visor')); fuelle(P, Y(d), Y(d+e*FU), mf, e)
        if d2:
            for s in (1, -1): P.box((s*1.40, min(Y(d), Y(d+e*.05)), 1.05), (s*1.455, max(Y(d), Y(d+e*.05)), 2.95), 'goma', .01)
    # ---- techo: nervios, ranuras y la linea de alta tension, que salta de coche a coche
    f0 = 3.70 if ext else .95; ZH = ALTO_R
    if d2:
        for x in (-.62, -.24, .24, .62): P.box((x-.018, Y(f0+.2), 3.33), (x+.018, Y(Lg-1.0), ZH+.022), 'visor', 0)
        for d in ((1.25, Lg-1.05, Lg-.85, Lg-.65) if not ext else (Lg-1.05, Lg-.85, Lg-.65)):
            for x in (-.95, -.43, .43, .95) if d1 else (): P.box((x-.13, Y(d)-.03, 3.27 if abs(x) > .9 else 3.32), (x+.13, Y(d)+.03, float(np.interp(abs(x), (0, .5, 1), (ZH, 3.355, 3.31)))+.010), 'negro', 0)
        P.tube([(0, Y(f0), ZH+.03), (0, Y(Lg-.8), ZH+.03)], .022, 7, 'cable')
        for e, d in ((1, Lg),)+(() if ext else ((-1, 0.),)):
            q = lambda a: Y(d-e*a); P.box((-.14, min(q(.45), q(.85)), 3.34), (.14, max(q(.45), q(.85)), ZH+.05), 'visor', .01); [r269.aislador(P, x, q(.62), .15, .055, ZH+.04, 3) for x in (-.07, .07)]
            for x in (-.07, .07): P.tube([(x, q(.62), ZH+.18), (x*1.3, q(.42), ZH+.27), (x*1.6, q(.16), ZH+.19), (x*1.6, q(.004), ZH+.17)], .026, 8, 'aislador' if x > 0 else 'cable', bend=.10)
    else: P.box((-.10, Y(f0), 3.34), (.10, Y(Lg-.2), ZH+.05), 'visor', 0)
    if ext: carenado(C, P, t)
def carenado(C, P, t):
    """collar del remolque extremo y carenado que baja desde el techo de la motriz al de los coches"""
    lv = P.lv; d2 = lv < 2; Y = lambda d: d-E1[t]; K = alto_r(lv); n = (5, 3, 1)[lv]; g = []; pc = [(1.40, .55), (1.44, .70), (1.462, .86), (WR, .95), (WR, 2.85)]+[(1.462, 2.95)]
    for k in range(n+1): a = pi/2*k/n; ins = .13*(1-sin(a)); g.append([(x-ins, .42-.298*cos(a), z) for x, z in pc])
    for s in (1, -1): malla(C, np.array([[(s*x, Y(d), z) for x, d, z in q] for q in g]), lambda i, j, p: tex.uv_coche(p[1]+E1[t]-CORTE[t][0], p[2])); lamina(P, [(s*g[0][0][0], Y(g[0][0][1]), .55), (s*1.40, Y(.42), .55), (s*1.26, Y(.60), .30), (s*1.12, Y(.30), .30)], 'faldon', (s, -1, -.5))
    y0 = g[0][0][1]; lamina(P, [(-1.12, Y(.30), .30), (1.12, Y(.30), .30), (1.27, Y(y0), .55), (-1.27, Y(y0), .55)], 'faldon', (0, -1, -.3)); lamina(P, [(-1.12, Y(.30), .30), (1.12, Y(.30), .30), (1.26, Y(.60), .30), (-1.26, Y(.60), .30)], 'faldon', (0, 0, -1))
    # ---- carenado: del perfil de la motriz (3,95) al techo, con la punta redondeada
    H = [(1.452, 2.95), (1.40, 3.08), (1.33, 3.24), (1.24, 3.50), (1.16, 3.70), (1.05, 3.82), (.90, 3.89), (.60, 3.935), (.30, 3.948), (0, 3.95)] if d2 else [(1.452, 2.95), (1.24, 3.50), (.90, 3.89), (0, 3.95)]
    zr = lambda x: float(np.interp(abs(x), [q[0] for q in K][::-1], [q[1] for q in K][::-1])); ds = [y0, y0+.03, .30, .9, 1.6, 2.1, 2.5, 2.85, 3.1, 3.3, 3.45, 3.56] if lv == 0 else [y0, .30, 1.6, 2.4, 3.0, 3.35, 3.56] if d2 else [y0, 1.8, 2.9, 3.56]; G_ = []
    for d in ds:
        k = max(0., (d-1.0)/2.56); f = 1-k*k*(3-2*k); ce = .06 if d == y0 and d2 else 0; fila = []
        for x, z in H: u = min(1., x/1.452); x2 = max(0, x-ce*(.4+u)); z2 = z-ce*max(0, 1-u*.8); fila.append((x2, Y(d), zr(x2)+(z2-zr(x2))*f if k < 1 else zr(x2)-.012))
        G_.append(fila)
    G_ = np.array(G_)
    for s in (1, -1): malla(C, G_*[s, 1, 1], lambda i, j, p: tex.sw('carena'))
    q = [tuple(p) for p in G_[0]]; lamina(P, q+[(-x, y, z) for x, y, z in q[-2::-1]], 'visor', (0, -1, 0)); lamina(P, [(-1.34, Y(y0), .55), (1.34, Y(y0), .55), (1.341, Y(y0), 2.95), (-1.341, Y(y0), 2.95)], 'visor', (0, -1, 0)); lamina(P, [(-1.45, Y(y0), 2.95), (1.45, Y(y0), 2.95), (1.45, Y(.42), 2.95), (-1.45, Y(.42), 2.95)], 'visor', (0, 0, -1)); fuelle(P, Y(y0), Y(0), [(1.18, .95), (1.18, 3.2), (1.05, 3.62), (.85, 3.75), (0, 3.80)], -1)
    for s in (1, -1):                                                   # rejilla del costado del carenado
        a, b = V((s*1.318, 0, 3.27)), V((s*1.19, 0, 3.63)); n = V((s*.94, 0, .34)); q = lambda d, k, o=0.: a.lerp(b, k)+V((0, Y(d), 0))+n*o
        if d2:
            lamina(P, [q(.75, 0, .004), q(1.55, 0, .004), q(1.55, 1, .004), q(.75, 1, .004)], 'negro', n)
            for k in np.linspace(0, 1, 8 if lv == 0 else 5): P.viga(q(.74, k, .010), q(1.56, k, .010), .020, .012, n, 'carena', 0)
            for d in (.74, 1.56): P.viga(q(d, 0, .010), q(d, 1, .010), .025, .014, n, 'carena', 0)
        else: lamina(P, [q(.75, 0, .02), q(1.55, 0, .02), q(1.55, 1, .02), q(.75, 1, .02)], 'negro', n)
def puertas(P, t, s):
    """hoja del costado s: sale y corre hacia el centro del coche"""
    xb = lambda z: float(np.interp(z, [q[1] for q in BAJ], [q[0] for q in BAJ])); S = lambda d, z, o=0.: V((s*(xb(z)-.002+o), d-E1[t], z)); X = (s, 0, 0); a, b = PU-HOJA+.006, PU+HOJA-.006; q = rr((PU-.17, 1.72), (PU+.17, 2.32), .08, (5, 3, 1)[P.lv]); U = lambda d, z: tex.uv_coche(d-CORTE[t][0], z)
    e = [(a, .95), (b, .95), (b, ZD-.006), (a, ZD-.006)]; panel(P, e, [q], S, None, X, U); panel(P, e, [q], lambda d, z: S(d, z, -.045), 'forro', (-s, 0, 0)); zz = [ZU, .70, .86, .95]
    for u, w in zip(zz, zz[1:]): r = [(a, u), (b, u), (b, w), (a, w)]; lamina(P, [S(*p) for p in r], '#uv', X, [U(*p) for p in r]); lamina(P, [S(*p, -.045) for p in r], 'forro', (-s, 0, 0))
    for d, o in ((a, -1), (b, 1)): canto(P, [S(d, z) for z in zz+[ZD-.006]], s*.045, 'goma', (0, o, 0))
    for z, o in ((ZU, -1), (ZD-.006, 1)): canto(P, [S(a, z), S(b, z)], s*.045, 'goma', (0, 0, o))
    marco(P, q, S, -.012, .010, -.03, .003, 'goma'); lamina(P, [S(d, z, -.004) for d, z in q], '$cristal', X); P.box(S(PU-HOJA+.12, 1.42, -.01), S(PU-HOJA+.18, 1.58, .006), 'visor', .003)
FILAS = {'T': (3.12, 12.12, 9, 2), 'P': (4.55, 12.35, 9, 1), 'PP': (3.45, 12.75, 8, 1), 'PE': (5.80, 11.35, 5, 1), 'TE': (5.40, 11.65, 5, 2)}
def interior(P, t):
    lv = P.lv; d1 = lv == 0; Lg = E1[t]+E2[t]; Y = lambda d: d-E1[t]; ext = t in ('PE', 'TE'); a, b = (4.20 if ext else .64), Lg-.24; hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .08, (3, 1)[lv]); x = 1.395; col, w = ('asiento', .225) if t in FILAS and FILAS[t][3] == 2 else ('asiento1', .255); a = 2.99 if ext and any(q[0] < a for q in VEN[t][0]) else a; a = 4.20 if t == 'PE' else a
    for s in (1, -1):
        S = lambda d, z: V((s*x, Y(d), z)); pu = [(PU-HOJA, ZS), (PU-HOJA, ZD), (PU+HOJA, ZD), (PU+HOJA, ZS)] if t in PUE else []; panel(P, [(a, ZS)]+pu+[(b, ZS), (b, 2.80), (a, 2.80)], [hv(q) for q in VEN[t][0 if s > 0 else 1]], S, 'interior', (-s, 0, 0)); lamina(P, [S(a, 2.80), S(b, 2.80), (s*1.05, Y(b), ZC), (s*1.05, Y(a), ZC)], 'interior', (-s, 0, -1))
        if d1 and t in FILAS: u, v_ = FILAS[t][:2]; P.box((s*.92, Y(u), 2.50), (s*1.36, Y(v_), 2.53), 'forro', 0)
    lamina(P, [(-x, Y(a), ZS), (x, Y(a), ZS), (x, Y(b), ZS), (-x, Y(b), ZS)], 'suelo', (0, 0, 1)); lamina(P, [(-1.05, Y(a), ZC), (1.05, Y(a), ZC), (1.05, Y(b), ZC), (-1.05, Y(b), ZC)], 'interior', (0, 0, -1))
    def mampara(d, paso=.40, c='interior'):
        for s in (1, -1): P.box((s*paso, Y(d)-.025, ZS), (s*1.385, Y(d)+.025, 2.80), c, 0)
        P.box((-1.05, Y(d)-.02, 2.80), (1.05, Y(d)+.02, ZC), c, 0)
    for d in (a+.03, b-.03): mampara(d, .001)
    if ext: P.box((-x, Y(max(a, 2.99)), ZS), (x, Y(4.16), 1.02), 'interior', 0) if a < 4 else None
    if t in FILAS:
        u, v_, n, m = FILAS[t]; mampara(u-.10, c='madera'); mampara(v_+.10, c='madera') if v_+.2 < b else None; p = (v_-u)/n; Xs = (-.99, -.51, .51, .99) if m == 2 else (-.95, .41, .97)
        for i in range(n):
            y = Y(u+(i+.5)*p); e = 1 if t in ('T', 'TE') else -1          # todas las plazas miran en el sentido de la marcha
            for q_ in Xs if d1 else ((-.75, .75) if m == 2 else (-.95, .69)):
                h = w if d1 else (.47 if m == 2 or q_ > 0 else w); q = sorted((y+e*.24, y-e*.24)); r = sorted((y-e*.20, y-e*.32)); P.box((q_-h, q[0], ZS+.30), (q_+h, q[1], ZS+.45), col, .03); P.box((q_-h, r[0], ZS+.42), (q_+h, r[1], ZS+1.12), col, .03)
                if d1: P.box((q_-h*.75, min(y-e*.185, y-e*.21), ZS+.92), (q_+h*.75, max(y-e*.185, y-e*.21), ZS+1.10), 'cabecero', 0); P.box((q_-h*.8, y-.10, ZS), (q_+h*.8, y+.10, ZS+.31), 'mesa', 0)
        if t == 'P': mampara(2.75, c='madera')
    else:                                                               # cafeteria: barra, muebles y repisa junto a las ventanas altas
        mampara(2.75, c='madera'); P.box((-1.0, Y(4.2), ZS), (-.42, Y(8.6), ZS+1.05), 'madera', .03); P.box((-1.03, Y(4.1), ZS+1.05), (-.32, Y(8.7), ZS+1.09), 'forro', .01); P.box((-1.38, Y(3.4), ZS), (-1.12, Y(8.8), 2.65), 'mesa', .02); P.box((1.08, Y(3.1), ZS+1.02), (1.385, Y(12.3), ZS+1.06), 'madera', .01); P.box((-1.385, Y(9.1), ZS+1.02), (-1.08, Y(12.3), ZS+1.06), 'madera', .01)
        for y in np.arange(3.7, 12.2, 1.4 if d1 else 2.8): P.cyl((1.0, Y(y), ZS), (1.0, Y(y), ZS+.72), .03, 8, 'barra'); P.cyl((1.0, Y(y), ZS+.72), (1.0, Y(y), ZS+.78), .17, 12, 'asiento1')

# ================= BOGIES Y RODALES (origen en el pivote, a la altura de los ejes) =================
def bogie(P):
    """bogie motor de 2,80 m de empate y ancho de via variable: bastidor hundido en el centro, balancin con dos muelles por caja y amortiguadores a la vista"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B, A = 'bastidor', 'amort'; h = EMP/2
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-2.02, .86), (-1.95, .74), (-.82, .74), (-.52, .42), (.52, .42), (.82, .74), (1.95, .74), (2.02, .86), (1.90, .99), (-1.90, .99)] if d2 else [(-2.0, .74), (-.6, .42), (.6, .42), (2.0, .74), (1.9, .99), (-1.9, .99)], 'x', s*.98, s*1.16, B, .012 if d1 else 0)
        for y in (-h, h):
            e = 1 if y > 0 else -1; P.prism([(y-.62, .40), (y-.24, .33), (y+.24, .33), (y+.62, .40), (y+.62, .47), (y+.22, .60), (y-.22, .60), (y-.62, .47)], 'x', s*1.0, s*1.17, 'hierro', .010 if d1 else 0)          # balancin
            P.box((s*1.0, y-.17, RR-.15), (s*1.24, y+.17, RR+.15), B, .03); P.lathe((s*1.23, y, RR), X, [(.135, 0), (.135, .045), (.115, .06), (.07, .062), (0, .065)], 20, 'oxido')
            if d1: [P.bolt((s*1.288, y+.10*cos(a*pi/3), RR+.10*sin(a*pi/3)), X, .012, 'acero') for a in range(6)]
            for k in (-.40, .40):                                       # suspension primaria
                q = lambda z: V((s*1.075, y+k, z)); P.cyl(q(.46), q(.485), .13, 14, B)
                if d1: P.coil(q(.485), q(.735), .098, .020, 4.0, 'muelle', seg=10, n=5); P.cyl(q(.485), q(.73), .055, 9, 'negro')
                else: P.cyl(q(.485), q(.735), .115, 10, 'muelle')
                if d2: z = lambda a: V((s*1.25, y+k*.62, a)); P.cyl(z(.44), z(.68), .040, 10, A); P.cyl(z(.68), z(.86), .026, 8, 'acero'); P.box((s*1.12, y+k*.62-.045, .84), (s*1.29, y+k*.62+.045, .90), A, .01); P.box((s*1.12, y+k*.62-.045, .40), (s*1.29, y+k*.62+.045, .45), A, .01)
            if d2: P.tube([(s*1.20, y+e*.60, .42), (s*1.20, y+e*.78, .36), (s*.95, y+e*.80, .22)], .030, 7, 'hierro'); P.box((s*.74, y+e*.68, .14), (s*.90, y+e*.86, .30), 'hierro', .01)
        for y in (-.30, .30):                                           # suspension secundaria
            q = lambda z: V((s*1.03, y, z)); P.cyl(q(.60), q(.66), .19, 16, B)
            if d1: P.coil(q(.66), q(1.0), .145, .026, 4.0, 'muelle', seg=12, n=6); P.cyl(q(.66), q(1.0), .08, 10, 'negro')
            else: P.cyl(q(.66), q(1.0), .165, 12, 'muelle')
        if d2:                                                          # amortiguadores de lazo y vertical, cartela, cables y placa
            P.cyl((s*1.30, -.78, .86), (s*1.30, -.28, .86), .055, 12, A); P.cyl((s*1.30, -.28, .86), (s*1.30, -.02, .86), .032, 8, 'acero'); P.prism([(-.98, 1.02), (-.66, 1.02), (-.74, .80), (-.90, .80)], 'x', s*1.27, s*1.33, A, .008 if d1 else 0); P.box((s*1.16, -.06, .72), (s*1.34, .03, .96), A, .01)
            P.cyl((s*1.27, .22, .46), (s*1.27, .22, .76), .046, 12, A); P.cyl((s*1.27, .22, .76), (s*1.27, .22, 1.0), .028, 8, 'acero'); P.box((s*1.15, .16, .42), (s*1.32, .28, .48), A, .01); P.box((s*1.155, .42, .62), (s*1.168, .60, .76), 'visor', .002); P.box((s*1.16, .44, .64), (s*1.171, .58, .74), 'ocre', 0)
            for y in (-h, h): e = 1 if y > 0 else -1; P.tube([(s*1.22, y-e*.05, RR+.12), (s*1.25, y-e*.45, .50), (s*1.22, y-e*.75, .62), (s*1.18, y-e*.82, .88)], .011, 5, 'ocre', bend=.08)
    P.box((-1.02, -.36, .50), (1.02, .36, .72), B, .02)
    for y in (-1.95, 1.95): P.box((-1.02, y-.05, .78), (1.02, y+.05, .92), B, .01)
    for e in (1, -1): P.box((-.55, min(e*.40, e*1.05), .42), (.42, max(e*.40, e*1.05), .86), 'negro', .05); P.cyl((.30, e*h, RR), (.62, e*h, RR), .27, 20, 'cofre', bev=.03 if d1 else 0)
def rodal(P):
    """rodal Talgo: dos ruedas independientes en un bastidor de portico, con las columnas de la suspension entre los dos coches"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'
    P.prism([(-.17, .22), (.17, .22), (.13, .34), (-.13, .34)], 'x', -1.12, 1.12, B, .008 if d1 else 0)
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-.30, .36), (-.12, .22), (.12, .22), (.30, .36), (.24, .62), (.12, .90), (-.12, .90), (-.24, .62)], 'x', s*1.0, s*1.10, B, .010 if d1 else 0); P.lathe((s*1.10, 0, RT), X, [(.13, 0), (.13, .05), (.10, .07), (0, .075)], 18, 'hierro')
        P.box((s*.60, -.12, .30), (s*.70, .12, .62), B, .01); P.box((s*1.10, -.09, .84), (s*1.30, .09, .92), B, .01)
        P.cyl((s*1.27, 0, .90), (s*1.27, 0, 2.30), .055, 12, 'hierro'); P.lathe((s*1.27, 0, 2.30), (0, 0, 1), [(.075, 0), (.10, .02), (.105, .10), (.105, .22), (.09, .30), (0, .31)], 18, 'goma')          # columna y balon de aire
        if d2:
            P.cyl((s*1.33, -.40, .80), (s*1.33, .30, .80), .035, 10, 'cofre'); P.cyl((s*1.33, .30, .80), (s*1.33, .48, .80), .020, 8, 'acero'); P.tube([(s*1.20, -.52, .46), (s*1.20, .52, .56)], .024, 7, 'hierro'); P.box((s*1.10, -.05, .74), (s*1.36, .05, .86), B, .01)
            for y in (-.34, .34): P.box((s*.78, y-.07, .34), (s*.96, y+.07, .56), 'cofre', .015); P.cyl((s*1.14, y, .40), (s*1.24, y, .40), .05, 10, 'cofre')
            P.tube([(s*1.15, .10, RT+.12), (s*1.22, .28, .66), (s*1.18, .40, .84)], .010, 5, 'cable', bend=.05)
def eje(P, motor):
    if motor: r440.eje(P, 'M'); return
    r = RT; q = [(.09, .72), (.09, .92), (.15, .92), (.18, .885), (r-.17, .872), (r-.085, .90), (r-.025, .905), (r-.0025, .90), (r, .834), (r+.0035, .80), (r+.013, .782), (r+.0285, .772), (r+.0285, .757), (r+.015, .747), (r-.08, .747), (r-.12, .765), (.20, .79), (.15, .72)]; i0, i1 = 7, 12
    if P.lv == 1: q = [(.09, .92), (.18, .885), (r-.17, .872), (r-.025, .905), (r-.0025, .90), (r+.0035, .80), (r+.0285, .765), (r-.08, .747), (.15, .72)]; i0, i1 = 4, 5
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(a, x*s) for a, x in q+q[:1]], 40, 'rueda', False); P.c[k+i0*n:k+i1*n] = ['pulido']*((i1-i0)*n); P.cyl((s*.715, 0, 0), (s*.755, 0, 0), .29, 26, 'disco'); P.cyl((s*.915, 0, 0), (s*.955, 0, 0), .29, 26, 'disco')
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (r-.0025, .90), (r+.003, .80), (r+.0285, .757), (0, .747)], 40, 'rueda', False)
        P.cyl((s*.66, 0, 0), (s*1.05, 0, 0), .075, 12, 'acero')

# ================= MONTAJE =================
TREN = [('M', 0), ('PE', 0), ('PP', 0), ('P', 0), ('C', 0)]+[('T', 1)]*6+[('TE', 1), ('M', 1)]
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_130_'+t, 2); P = P3(lv); G = P3(lv); C = Casco(); caja_m(C, G, P) if t == 'M' else caja_r(C, G, P, t)
    if lv < 2 and t != 'M': interior(P, t)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); cj = bpy.data.objects.new('Caja', me); link(cj)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2 and t in PUE: hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_2', puertas, t, s), s, 1) for s in (1, -1)]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1[t]), (2, E2[t])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    ejes = []; b0 = e0 = None; mo = t == 'M'; r_ = RR if mo else RT
    for i in BOG[t]:
        b = copia(f'Bogie_{i}', b0) if b0 else pieza(f'Bogie_{i}', bogie if mo else rodal, M=Matrix.Translation((0, 0, -r_))); b0 = b0 or b; b.location = (0, PIV[t][i-1], r_); b.parent = root
        for j, y in ((2*i-1, -EMP/2), (2*i, EMP/2)) if mo else ((i, 0.),): e = copia(f'Eje_{j}', e0) if e0 else pieza(f'Eje_{j}', eje, mo); e0 = e0 or e; e.parent = b; e.location = (0, y, 0); ejes.append(e)
    pan = []
    if t == 'M':                                                        # los de la 269, en el foso del techo y con los codos enfrentados
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i, yp in ((1, 11.70), (2, 15.95)):
            rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in q0]; rz.location = (0, yp-YO+(-1 if i == 1 else 1)*r269.YPB, ZPA-r269.ALTO); rz.rotation_euler = (0, 0, 0 if i == 1 else pi)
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
        for e in ejes: pista(e, 'Ruedas_avance', 'rotation_euler', [(f, (2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.075*sm((f-1)/14), k*CORRE*sm((f-10)/51), 0)) for f in range(1, 62, 2)])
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
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace('_440', '_130'), ns); ns['materiales']()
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
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_130_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:
                if not o.name.startswith('Renfe_130'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection; O = bpy.data.objects
    for lv in ('', '_LOD1', '_LOD2'):                                   # en el .blend aparece formado el tren; los coches repetidos son copias enlazadas
        y = 0; hecho = set()
        for n, (t, g) in enumerate(TREN):
            a, b = (E2[t], E1[t]) if g else (E1[t], E2[t]); y += a; r = O.get(f'Renfe_130_{t}{lv}')
            if r and t in hecho:
                cs = bpy.data.collections[f'{t}{lv or "_LOD0"}']; q = {}
                for o in [r, *r.children_recursive]: k = o.copy(); k.animation_data_clear(); k.name = f'C{n}.'+o.name; cs.objects.link(k); q[o] = k
                for o, k in q.items(): k.parent = q.get(o.parent)
                r = q[r]
            if r: r.location.y = y-E1['M']; r.rotation_euler.z = pi if g else 0; hecho.add(t)
            y += b
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_130.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
