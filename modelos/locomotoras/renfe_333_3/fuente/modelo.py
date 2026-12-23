"""Renfe 333-301 (333.3): geometria en tres niveles de detalle, UV, oclusion, animacion y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X."""
import bpy, os, sys, math, importlib.util, itertools, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 269, para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); r269 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r269)
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, roundpoly, UVR, pista = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.objeto, r269.oclusion, r269.rr, r269.roundpoly, r269.UVR, r269.pista
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix(); assert r269.tex is tex

# ---- medidas publicadas
TOPES, ALTO, ANCHO, RR = 22.33, 4.307, 3.16, .508                       # la anchura maxima la dan los amortiguadores de los bogies
# ---- medidas sacadas de cuatro fotos a la vez (ver README)
PIV, EMP, W = 14.40, 3.90, 1.42; YB, YT, H = PIV/2, TOPES/2, EMP/2
ZP, YP, KA, KB = 2.38, 10.74, .53, .25                                  # pliegue del testero: altura, distancia al centro e inclinacion por encima y por debajo
ZQ, ZT, ZC0, RC = 3.44, 4.07, 1.32, .13                                 # canto del costado, techo, bajo de la caja y redondeo de las aristas
YE, KE = 9.80, .10                                                      # desde ahi el costado se cierra hacia el testero
TC = (ZT-ZQ)*math.sqrt(2); XT = W-(ZT-ZQ); ZS = 1.24                    # ancho del faldon inclinado del techo, medio techo plano y bajo del larguero
LUN = (.955, 2.69, 3.53); VEN = (-9.75, -9.05, 2.085, 3.25); LZ = tex.LGZ      # parabrisas, ventanilla de cabina y altura de los paneles acanalados
LAM = [(-7.67, 3.62), (4.84, 7.67)]; NER, LC = 17, -.05                 # paneles acanalados y centro del logotipo
RAD = [(5.34, 7.46), (3.02, 5.14)]; FRE = (-5.45, -3.15); MAL = (-7.60, -5.72); TR = (.10, .80)      # en el faldon del techo: radiadores, rejilla del freno y malla; el alto, medido sobre el faldon
VT = (6.40, 4.36)                                                       # ventiladores
F = lambda x, z, o=0.: V((x, -(YP-KA*(z-ZP) if z > ZP else YP+KB*(z-ZP))-o, z))          # testero de la cabina 1
ancho = lambda y: W-KE*max(0, abs(y)-YE)
S = lambda s, y, z, o=0.: V((s*(ancho(y)+o), y, z))
Q2 = math.sqrt(.5); C_ = lambda s, y, t, o=0.: V((s*(W-t*Q2+o*Q2), y, ZQ+t*Q2+o*Q2))     # faldon del techo; t desde el canto del costado

# ================= CAJA: poliedro de caras planas con las aristas redondeadas =================
def planos():
    L = [('techo', (0, 0, 1), ZT), ('bajo', (0, 0, -1), -ZC0)]
    for s in (1, -1): L += [('lado', (s, 0, 0), W), ('punta', (s, KE, 0), W+KE*YE), ('punta', (s, -KE, 0), W+KE*YE), ('faldon', (s, 0, 1), W+ZQ), ('luna', (0, s, KA), YP+KA*ZP), ('morro', (0, s, -KB), YP-KB*ZP)]
    return [(k, V(n).normalized(), d/V(n).length) for k, n, d in L]
def uv_de(k, p, m=99.):
    """m: la y del centro de la cara, que decide de que trozo de la textura sale"""
    if k in ('lado', 'punta'): return tex.uv_lado(p.y, p.z, p.x < 0 and abs(m) > tex.YA+.01)
    if k in ('luna', 'morro'): return tex.uv_frente(p.x*(1 if p.y < 0 else -1), p.z)
    return tex.uv_techo(p.y, abs(p.x) if k == 'techo' else XT+max(0, abs(p.x)-XT)*math.sqrt(2))
def corta(poly, i, v, mayor):
    """recorta un poligono convexo (puntos 3D) por la coordenada i"""
    R = []; g = 1 if mayor else -1
    for a, b in zip(poly, poly[1:]+poly[:1]):
        da, db = g*(a[i]-v), g*(b[i]-v)
        if da >= 0: R.append(a)
        if da*db < 0: R.append(a+(b-a)*(da/(da-db)))
    return R
def franjas(poly, i, cortes):
    cortes = sorted(cortes); L = []
    for a, b in zip([None]+cortes, cortes+[None]):
        q = poly if a is None else corta(poly, i, a, True); q = q if b is None else corta(q, i, b, False)
        if len(q) > 2 and max(p[i] for p in q)-min(p[i] for p in q) > 1e-6: L.append((a, b, q))
    return L
def caja(lv):
    C = Casco(); PL = planos(); r = RC; ng = (4, 2, 1)[lv]; d = [q[2]-(0 if q[0] == 'bajo' else r) for q in PL]; nm = [q[1] for q in PL]; vs = []
    for t in itertools.combinations(range(len(PL)), 3):
        A = np.array([nm[i] for i in t])
        if abs(np.linalg.det(A)) < 1e-6: continue
        p = V(np.linalg.solve(A, [d[i] for i in t]))
        if all(n.dot(p) < e+1e-6 for n, e in zip(nm, d)) and all((p-q).length > 1e-5 for q, _ in vs): vs.append((p, None))
    vs = [(p, [i for i, (n, e) in enumerate(zip(nm, d)) if abs(n.dot(p)-e) < 1e-5]) for p, _ in vs]
    def pie(c, n, i, j):                                                # punto de la caja sobre un vertice; los de abajo se corren por la arista hasta quedar a ras
        p = c+n*r
        if abs(c.z-ZC0) < 1e-6: e = nm[i].cross(nm[j]); p = p+e*((ZC0-p.z)/e.z)
        return p
    def otro(f, idx): return next(i for i in idx if i != f and PL[i][0] != 'bajo')
    lej = lambda y, m: max(y, 1e-5) if m > 0 else min(y, -1e-5)
    def cara(k, n, q, hue=()):
        """poligono de la caja, partido en y = 0 porque alli cambia la textura"""
        for _, _, p in (franjas(q, 1, [0.]) if k not in ('luna', 'morro') else [(0, 0, q)]):
            m = sum(a.y for a in p)/len(p); uv = lambda a: uv_de(k, V((a[0], lej(a[1], m), a[2])), m)
            if not hue: C.cara(p, [n]*len(p), [uv(a) for a in p]); continue
            fr = k == 'luna'; e2 = lambda a: (a[0], a[2]) if fr else (a[1], a[2]); inv = (lambda x, z: V((x, a0.y+(-n.x*(x-a0.x)-n.z*(z-a0.z))/n.y, z))) if fr else (lambda y, z: V((a0.x+(-n.y*(y-a0.y)-n.z*(z-a0.z))/n.x, y, z))); a0 = p[0]
            C.panel([e2(a) for a in p], list(hue), inv, n, lambda a, b: uv(inv(a, b)))
    for f, (k, n, _) in enumerate(PL):
        if k == 'bajo': continue
        q = [pie(p, n, f, otro(f, idx)) if abs(p.z-ZC0) < 1e-6 else p+n*r for p, idx in vs if f in idx]; c = sum(q, V())/len(q); u = (q[0]-c).normalized(); w = n.cross(u); q = sorted(q, key=lambda p: math.atan2((p-c).dot(w), (p-c).dot(u)))
        nr = (4, 2, 1)[lv]
        if k == 'luna': cara(k, n, q, [rr((-LUN[0], LUN[1]), (LUN[0], LUN[2]), .045 if lv < 2 else 0, nr)] if lv < 2 else [])
        elif k == 'lado':
            for a, b, p in franjas(q, 1, [v for L in LAM for v in L]):
                if (a, b) in LAM:
                    for z0, z1, t in franjas(p, 2, list(LZ)):
                        if (z0, z1) != LZ: cara(k, n, t)
                else:
                    e = -1 if a is None else 1 if b is None else 0; v = [(e*abs(y), z) for y, z in rr((VEN[0], VEN[2]), (VEN[1], VEN[3]), .05 if lv < 2 else 0, nr)]; cara(k, n, p, [v] if e and lv < 2 else [])
        elif k == 'faldon' and lv < 2:
            zt = tuple(ZQ+t*Q2 for t in TR); hu = [*RAD, FRE, MAL]
            for a, b, p in franjas(q, 1, [v for L in hu for v in L]):
                if (a, b) in hu:
                    for z0, z1, t in franjas(p, 2, list(zt)):
                        if (z0, z1) != zt: cara(k, n, t)
                else: cara(k, n, p)
        else: cara(k, n, q)
    # ---- aristas: tiras de cilindro; vertices: casquetes de esfera
    giro = lambda a, b, t: (a*sin((1-t)*(w := a.angle(b)))+b*sin(t*w))/sin(w)
    arco = {}
    for (p, ip), (q, iq) in itertools.combinations(vs, 2):
        co = [i for i in ip if i in iq]
        if len(co) < 2 or any(PL[i][0] == 'bajo' for i in co): continue
        i, j = co[:2]; na, nb = nm[i], nm[j]; g = ng if na.angle(nb) > .3 else max(1, ng//2); ns = [giro(na, nb, t/g).normalized() for t in range(g+1)]; arco.setdefault(tuple(p), []).append((i, j, ns)); arco.setdefault(tuple(q), []).append((i, j, ns)); ct = sorted(t for t in ((v-p.y)/(q.y-p.y) for v in (-tex.YA-.01, 0, tex.YA+.01)) if 0 < t < 1) if abs(q.y-p.y) > 8 else []; q_ = [p, *(p+(q-p)*t for t in ct), q]; tr = list(zip(q_, q_[1:]))      # partidas donde cambia la textura
        for a, b in tr:
            my = (a.y+b.y)/2
            for t in range(g):
                k = PL[i if t < g/2 else j][0]; P_ = [pie(c, v, i, j) for c, v in ((a, ns[t]), (b, ns[t]), (b, ns[t+1]), (a, ns[t+1]))]; C.cara(P_, [ns[t], ns[t], ns[t+1], ns[t+1]], [uv_de(k, V((c.x, lej(c.y, my), c.z)), my) for c in P_])
    for p, idx in vs:
        if abs(p.z-ZC0) < 1e-6: continue
        c = sum((nm[i] for i in idx), V()).normalized(); k = next((PL[i][0] for i in idx if PL[i][0] in ('luna', 'morro')), 'techo')
        for i, j, ns in arco[tuple(p)]:
            for a, b in zip(ns, ns[1:]): t = [p+c*r, p+a*r, p+b*r]; C.cara(t, [c, a, b], [uv_de(k, v) for v in t])
    # ---- paneles acanalados
    for s in (1, -1):
        for a, b in LAM:
            q = [a, *(c for c in (LC-tex.LGX, LC+tex.LGX) if a < c < b), b]; [acanalado(C, lv, s, y0, y1) for y0, y1 in zip(q, q[1:])]
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(r269.MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o
def acanalado(C, lv, s, y0, y1):
    """nervios horizontales: la cresta queda a ras de la caja y el fondo, 22 mm por dentro. El tramo del centro lleva el logotipo"""
    z0, z1 = LZ; n = V((s, 0, 0)); lg = abs((y0+y1)/2-LC) < .1; my = (y0+y1)/2
    uv = (lambda y, z: tex.uv_logo(s*(y-LC), z)) if lg else (lambda y, z: tex.uv_lado(max(y, 1e-5) if my > 0 else min(y, -1e-5), z)); f = .022
    if lv == 2: C.cara([(s*W, y0, z0), (s*W, y1, z0), (s*W, y1, z1), (s*W, y0, z1)], [n]*4, [uv(y0, z0), uv(y1, z0), uv(y1, z1), uv(y0, z1)]); return
    pr = [(z0, 0.)]; p = (z1-z0)/NER
    for i in range(NER): c = z0+p*(i+.5); pr += [(c-p*.44, -f), (c-p*.14, -f), (c+p*.10, -.002), (c+p*.38, 0.)] if lv == 0 else [(c-p*.30, -f), (c+p*.24, 0.)]
    pr.append((z1, 0.))
    for (a, oa), (b, ob) in zip(pr, pr[1:]):
        m = (V((s*(b-a), 0, -(ob-oa))).normalized()+n*.2).normalized(); C.cara([(s*(W+oa), y0, a), (s*(W+oa), y1, a), (s*(W+ob), y1, b), (s*(W+ob), y0, b)], [m]*4, [uv(y0, a), uv(y1, a), uv(y1, b), uv(y0, b)])
    for y, e in ((y0, 1), (y1, -1)):
        if lv == 0 and min(abs(y-v) for L in LAM for v in L) < 1e-6: C.cara([(s*(W-f), y, z0), (s*W, y, z0), (s*W, y, z1), (s*(W-f), y, z1)], [(0, e, 0)]*4, [uv(y, z0)]*2+[uv(y, z1)]*2)

# ================= DETALLES =================
def rotulo(P, k, fn, a, z, out):
    """rotulo de su tamano real, pegado a la chapa; a y z, su centro. 'a' va hacia la derecha de quien mira"""
    w, h = tex.ancho(k)/2, tex.alto(k)/2; lamina(P, [fn(a-w, z-h), fn(a+w, z-h), fn(a+w, z+h), fn(a-w, z+h)], '#uv', out, UVR(tex.RECT[k]))
def luna(P, G, poly, fn, w, out, o=-.018):
    """cristal con su junquillo de goma"""
    marco(P, poly, fn, -w, .016, -.045, .006, 'goma'); lamina(G, [fn(a, b, o) for a, b in poly], '$cristal', out)

def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; DF = V((0, -1, 0)); nr = (4, 2, 1)[lv]
    nu = V((0, -1, KA)).normalized(); nb = V((0, -1, -KB)).normalized(); Fo = lambda x, z, o=0.: F(x, z)+(nu if z > ZP else nb)*o      # separado en perpendicular a la chapa
    # ---- parabrisas: luna de lado a lado, con su cerco negro
    q = rr((-LUN[0], LUN[1]), (LUN[0], LUN[2]), .045 if d2 else 0, nr)
    if d2:
        luna(P, G, q, Fo, .024, nu); I = rr((-LUN[0]+.06, LUN[1]+.055), (LUN[0]-.06, LUN[2]-.05), .03, nr); marco(P, I, lambda a, b, o: Fo(a, b, o-.024), 0, .075, -.004, .0, 'negro')
        P.tube([Fo(.10, 2.63, .0), Fo(.10, 2.63, .05)], .016, 7, 'negro'); P.tube([Fo(.10, 2.63, .045), Fo(.42, 2.93, .035)], .010, 5, 'negro'); P.tube([Fo(.10, 2.64, .055), Fo(.40, 2.92, .045)], .006, 4, 'negro'); P.viga(Fo(.16, 2.72, .010), Fo(.74, 3.14, .010), .020, .022, nu, 'goma', 0)
    else: lamina(P, [Fo(a, b, .006) for a, b in q], 'vidrio', nu)
    # ---- caja del faro alto: dos opticas tras un cristal, y las dos rejillas redondas
    a = [(-.235, 3.665), (.235, 3.665), (.235, 3.985), (-.235, 3.985)]; fr = lambda x, z, o=0.: V((x, -(10.095-.30*(z-3.665))-o, z)); nf = V((0, -1, .30)).normalized()
    P.loft([[Fo(x*1.12, z+(.02 if z > 3.8 else -.02), -.02) for x, z in a], [fr(x*1.12, z+(.02 if z > 3.8 else -.02)) for x, z in a], [fr(x, z) for x, z in a], [fr(x, z, -.05) for x, z in a]], 'blanco', False); lamina(P, [fr(x, z, -.05) for x, z in a], 'negro', nf)
    for x in (-.105, .105): c = fr(x, 3.81, -.045); P.lathe(c, nf, [(.090, 0), (.090, .016), (.078, .022), (.074, .008), (.04, -.004), (0, -.006)], 20, 'optica'); P.lathe(c, nf, [(.040, .0), (.036, .012), (0, .018)], 12, '$faro')
    if d2: lamina(G, [fr(x, z, -.008) for x, z in a], '$cristal', nf); marco(P, a, fr, 0, .018, -.02, .008, 'goma')
    if d1:
        for x in (-.285, .285):
            for z in (3.67, 3.95): P.bolt(Fo(x, z, .0), nu, .012, 'acero')
    for s in (1, -1):
        X = (s, 0, 0); Sd = lambda y, z, o=0.: S(s, y, z, o)
        c = Fo(s*.60, 3.835); P.lathe(c, nu, [(.155, 0), (.155, .006), (.145, .010), (0, .010)], 24, 'disco')
        if d1:
            for j in range(-3, 4): h = math.sqrt(.145**2-(j*.036)**2); t = V((0, KA, 1)).normalized()*h; c = Fo(s*.60+j*.036, 3.835, .012); P.viga(c-t, c+t, .008, .006, nu, 'polvo', 0)
        if d2: P.box(Fo(s*.86, 3.60)+V((-.045, -.02, -.012)), Fo(s*.86, 3.60)+V((.045, .03, .022)), 'negro', .004)
        # ---- faros bajos: caja blanca con la luz blanca fuera y la roja dentro, y el cubo de galibo
        z = 1.605; y0 = F(0, z).y; P.prism([(s*.77, z-.105), (s*1.215, z-.105), (s*1.215, z+.105), (s*.77, z+.105)], 'y', y0-.055, y0+.10, 'blanco', .012 if d1 else 0)
        for x, k in ((1.115, '$faro'), (.905, 'luzroja')):
            c = V((s*x, y0-.055, z)); P.lathe(c, DF, [(.092, -.01), (.092, .040), (.082, .048), (.074, .040), (.072, .012), (0, .010)] if d2 else [(.092, 0), (.088, .046), (.072, .030), (0, .030)], 24, 'negro')
            if k == '$faro': P.lathe(c, DF, [(.070, .012), (.066, .030), (.040, .040), (0, .043)], 20, 'optica'); P.lathe(c, DF, [(.034, .038), (.028, .048), (0, .050)], 12, k)
            else: P.lathe(c, DF, [(.072, .012), (.066, .032), (.040, .042), (0, .045)], 20, k)
        P.box((s*1.225-.032, y0-.045, z+.02), (s*1.225+.032, y0+.03, z+.085), 'rojo', .006); lamina(P, [(s*1.225+a_, y0-.047, z+b_) for a_, b_ in ((-.028, .024), (.028, .024), (.028, .05), (-.028, .05))], 'blanco', DF) if d1 else None
        # ---- asidero doblado bajo el pliegue
        if d2:
            q = [Fo(s*.49, 2.245, -.01), Fo(s*.49, 2.245, .075), Fo(s*1.12, 2.245, .075), Fo(s*1.135, 1.80, .075), Fo(s*1.135, 1.80, -.01)]; P.tube(q, .014, 8, 'blanco', bend=.045, seg=4)
            if d1: [P.lathe(Fo(a_, b_), nb, [(.030, 0), (.030, .008), (0, .010)], 10, 'blanco') for a_, b_ in ((s*.49, 2.245), (s*1.135, 1.80))]
        # ---- ventanilla: luna arriba, chapa blanca abajo, y el retrovisor dentro del mismo cerco
        y0, y1, z0, z1 = VEN; v = rr((y0, z0), (y1, z1), .05 if d2 else 0, nr); zm = 2.66
        if d2:
            marco(P, v, Sd, -.045, .018, -.04, .014, 'negro'); lamina(G, [Sd(a_, b_, -.02) for a_, b_ in rr((y0+.03, zm), (y1-.03, z1-.03), .02, nr)], '$cristal', X); lamina(P, [Sd(a_, b_, -.012) for a_, b_ in rr((y0+.03, z0+.03), (y1-.03, zm), .02, nr)], 'blanco', X)
            P.box((s*(W-.03), y0+.02, zm-.022), (s*(W+.012), y1-.02, zm+.022), 'negro', .003); P.box((s*(W-.03), y0+.02, 2.78), (s*(W-.008), y1-.02, 2.80), 'negro', 0)
        else: lamina(P, [Sd(a_, b_, .006) for a_, b_ in rr((y0, zm), (y1, z1), 0, 1)], 'vidrio', X); lamina(P, [Sd(a_, b_, .006) for a_, b_ in rr((y0, z0), (y1, zm), 0, 1)], 'negro', X); lamina(P, [Sd(a_, b_, .010) for a_, b_ in rr((y0+.06, z0+.06), (y1-.06, zm-.03), 0, 1)], 'blanco', X)
        c = V((s*(W+.085), -9.46, 2.99)); e = roundpoly([(-.085, -.19), (.085, -.19), (.085, .19), (-.085, .19)], .07 if d2 else 0, 4 if d1 else 2); P.loft([[c+V((s*b_, a_*k*.62+b_*.4, h*k)) for a_, h in e] for b_, k in ((-.045, .80), (-.030, 1.), (.030, 1.), (.045, .85))], 'negro')
        if d2:
            for h in (.215, -.215): P.tube([Sd(-9.72, 2.99+h*.95, .0), Sd(-9.70, 2.99+h, .06), c+V((0, 0, h*.8))], .010, 6, 'negro')
            # ---- montantes de la puerta, con los asideros hundidos y sus cazoletas
            for y in (tex.SP0, tex.SP1): P.prism([(-y-.026, 1.50), (-y+.026, 1.50), (-y+.026, 3.27), (-y-.026, 3.27)], 'x', s*(W-.01), s*(W+.030), 'blanco', .008 if d1 else 0); lamina(P, [(s*(W+.031), -y+a_, b_) for a_, b_ in ((-.008, 1.55), (.008, 1.55), (.008, 3.22), (-.008, 3.22))], 'polvo', X) if d1 else None
            for z in (2.36, 1.84): P.box((s*(W-.03), -8.70, z-.085), (s*(W+.006), -8.60, z+.085), 'negro', .004); P.box((s*(W-.02), -8.665, z-.03), (s*(W+.022), -8.635, z+.06), 'acero', .004)
            P.viga(C_(s, -8.12, .30, .008), C_(s, -9.84, .30, .008), .020, .022, (s, 0, 1), 'blanco', .003)          # vierteaguas del techo
            # ---- rotulos junto a la ventanilla
        # ---- faldon del bastidor que baja por delante del primer eje, con la caja y su tapa
        pf = [(-9.02, ZC0+.02), (-9.02, 1.30), (-9.30, 1.265), (-9.55, 1.17), (-9.80, .98), (-9.97, .74), (-10.05, .64), (-10.44, .60), (-10.46, ZC0+.02)]; pf = pf if d1 else [pf[i] for i in (0, 1, 3, 4, 5, 7, 8)]
        P.loft([[Sd(y, z, o) for y, z in pf] for o in (-.13, -.018)], 'bastidor')
        if d2:
            P.box(Sd(-10.36, 1.02, -.02), Sd(-10.08, 1.24, .035), 'bastidor', .008); lamina(P, [Sd(a_, b_, .038) for a_, b_ in ((-10.33, 1.09), (-10.11, 1.09), (-10.11, 1.17), (-10.33, 1.17))], 'negro', X)
            if d1:
                for y, z in ((-10.34, 1.04), (-10.10, 1.04), (-10.34, 1.22), (-10.10, 1.22)): P.bolt(Sd(y, z, .034), X, .010, 'acero')
        # ---- topes: placa de base, tubo y plato rectangular de esquinas cortadas
        x = .975*s; P.box((x-.20, -10.40, .86), (x+.20, -10.30, 1.25), 'bastidor', .012); P.cyl((x, -10.38, 1.05), (x, -10.86, 1.05), .118, 20, 'bastidor'); P.cyl((x, -10.80, 1.05), (x, -11.11, 1.05), .092, 18, 'hierro')
        if d1:
            for a_ in (-.16, .16):
                for b_ in (.90, 1.20): P.bolt((x+a_, -10.40, b_), DF, .018, 'acero')
            P.box((x-.03, -10.70, 1.16), (x+.03, -10.42, 1.22), 'bastidor', .008)
        q = roundpoly([(x-.31, .87), (x+.31, .87), (x+.31, 1.23), (x-.31, 1.23)], .075 if d2 else 0, 3 if d1 else 1); P.loft([[V((x+(a_-x)*k, y, 1.05+(b_-1.05)*k)) for a_, b_ in q] for y, k in ((-11.095, 1.), (-11.135, 1.), (-11.150, .97), (-11.160, .55), (-YT, .0))], 'hierro')
        # ---- aletas que sujetan el quitapiedras, con el estribo de chapa perforada
        P.prism([(-10.30, ZC0), (-10.30, .30), (-10.42, .17), (-10.66, .13), (-10.62, .34), (-10.50, .58), (-10.44, .86), (-10.43, ZC0)], 'x', s*1.19, s*1.225, 'bastidor', 0)
        P.box((s*1.10, -10.62, .60), (s*1.33, -10.36, .635), 'bastidor', .004)
        if d2:                                                          # areneros y su tubo
            P.tube([(s*1.30, -10.02, .92), (s*1.36, -9.96, .70), (s*1.33, -9.86, .46), (s*1.05, -9.78, .34), (s*.80, -9.70, .14)], .022, 8, 'polvo', bend=.12)
            # ---- mangas de freno con sus llaves y la de depositos principales
            for x_, k in ((.40, 'azul'), (.56, 'rojo')):
                x_ *= s; P.cyl((x_, -10.30, .90), (x_, -10.46, .90), .030, 10, 'hierro'); P.box((x_-.030, -10.50, .87), (x_+.030, -10.44, .94), k, .008); P.box((x_-.010, -10.48, .93), (x_+.010, -10.455, 1.08), k, .003)
                P.tube([(x_, -10.48, .88), (x_, -10.68, .84), (x_+.05*s, -10.74, .60), (x_+.10*s, -10.68, .40), (x_+.12*s, -10.62, .44)], .024, 9, 'goma', bend=.11, seg=5); P.box((x_+.12*s-.03, -10.66, .42), (x_+.12*s+.03, -10.60, .50), k, .008)
    # ---- mando multiple: tomas con tapa, y el cable en bucle entre ellas
    for x, k in ((-.37, 1), (-.19, 0), (.17, 1), (.39, 1)):
        c = Fo(x, 2.13)
        if not d2: P.box(c+V((-.06, -.10, -.06)), c+V((.06, .02, .06)), 'blanco')
        elif k: P.lathe(c, nb, [(.075, -.01), (.075, .020), (.055, .030), (.055, .085), (.066, .090), (.066, .115), (0, .118)], 16, 'blanco')
        else: P.box(c+V((-.045, -.06, -.05)), c+V((.045, .03, .05)), 'blanco', .008)
    if d2:
        P.tube([Fo(-.37, 2.13, .10), Fo(-.37, 2.06, .15), Fo(-.345, 1.72, .13), Fo(-.22, 1.545, .09), Fo(.02, 1.545, .09), Fo(.15, 1.72, .13), Fo(.17, 2.06, .15), Fo(.17, 2.13, .10)], .021, 9, 'cable', bend=.12, seg=5); P.box(Fo(-.10, 1.545)+V((-.03, -.12, -.035)), Fo(-.10, 1.545)+V((.03, .02, .035)), 'blanco', .006)
        P.prism([(-.235, 1.415), (.235, 1.415), (.20, 1.385), (.10, 1.31), (-.10, 1.31), (-.20, 1.385)], 'y', F(0, 1.36).y-.075, F(0, 1.36).y+.06, 'bastidor', .006 if d1 else 0)
    # ---- traviesa de choque y quitapiedras inclinado
    P.box((-1.27, -10.32, .56), (1.27, -10.22, ZC0+.02), 'bastidor', .006); lamina(P, [(-1.27, -10.30, ZC0+.01), (1.27, -10.30, ZC0+.01), (1.27, -10.47, ZC0+.01), (-1.27, -10.47, ZC0+.01)], 'negro', (0, 0, -1))
    pq = [(-1.16, .13), (1.16, .13), (1.16, .30), (.86, .56), (.18, .72), (-.18, .72), (-.86, .56), (-1.16, .30)]; py = lambda z: -10.66+.26*(z-.13); P.loft([[V((x, py(z)+o, z)) for x, z in pq] for o in (0, .022)], 'polvo')
    if d2:
        for x in (-.62, .62): P.viga((x, -10.30, .62), (x, py(.40)+.03, .40), .06, .05, (0, -1, 0), 'bastidor', .004)
    # ---- gancho, husillo y estribo
    P.box((-.17, -10.40, .90), (.17, -10.28, 1.20), 'bastidor', .012); P.box((-.045, -10.74, .99), (.045, -10.34, 1.09), 'hierro', .012); P.tube([(0, -10.70, 1.05), (0, -10.82, 1.09), (0, -10.89, 1.05), (0, -10.89, .97), (0, -10.82, .95)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -10.74, .76), (x+.012, -10.66, 1.05), 'hierro', .006)
        P.cyl((-.10, -10.70, .77), (.10, -10.70, .77), .024, 8, 'hierro'); P.cyl((0, -10.70, .86), (0, -10.70, .50), .020, 8, 'hierro'); P.tube([(-.065, -10.70, .62), (-.07, -10.72, .43), (0, -10.72, .38), (.07, -10.72, .43), (.065, -10.70, .62)], .02, 7, 'hierro', bend=.05, seg=3)
    # ---- bocinas, antena y piloto sobre el canto del techo
    if d2:
        for x in (-.13, .02): P.lathe((x, -9.52, ZT+.05), DF, [(0, 0), (.016, .002), (.018, .13), (.028, .20), (.050, .26), (.042, .262), (.01, .18)], 14, 'negro')
        P.box((-.20, -9.56, ZT-.01), (.12, -9.46, ZT+.035), 'negro', .005); P.cyl((.33, -9.45, ZT-.01), (.33, -9.45, ZT+.05), .045, 12, 'disco')
    P.cyl((-.42, -9.22, ZT-.01), (-.42, -9.22, ALTO), .022, 10, 'blanco', r2=.012)
    # ---- interior: suelo, tabique, techo, pupitre con pantallas y asientos
    lamina(P, [(-1.36, -8.05, 1.62), (1.36, -8.05, 1.62), (1.36, -9.85, 1.62), (1.24, -10.44, 1.62), (-1.24, -10.44, 1.62), (-1.36, -9.85, 1.62)], 'mesa', (0, 0, 1))
    if d2:
        lamina(P, [(-1.38, -8.90, 1.62), (1.38, -8.90, 1.62), (1.38, -8.90, 3.42), (.77, -8.90, 4.02), (-.77, -8.90, 4.02), (-1.38, -8.90, 3.42)], 'interior', DF); lamina(P, [(-1.33, -8.9, 3.40), (1.33, -8.9, 3.40), (1.20, -10.05, 3.53), (-1.20, -10.05, 3.53)], 'interior', (0, 0, -1))
        for s in (1, -1): lamina(P, [(s*1.34, y, z) for y, z in ((-8.9, 1.62), (-9.04, 1.62), (-9.04, 3.4), (-8.9, 3.4))], 'interior', (-s, 0, 0)); lamina(P, [(s*x, y, z) for x, y, z in ((1.34, -9.77, 1.62), (1.27, -10.38, 1.62), (1.27, -10.50, 2.4), (1.27, -10.05, 3.5), (1.34, -9.77, 3.5))], 'interior', (-s, 0, 0)); lamina(P, [(s*1.34, y, z) for y, z in ((-9.0, 1.62), (-9.80, 1.62), (-9.80, 2.10), (-9.0, 2.10))], 'interior', (-s, 0, 0))
        P.box((-1.20, -10.36, 1.62), (1.20, -9.86, 2.44), 'mesa', .04); P.prism([(-10.42, 2.40), (-9.76, 2.40), (-9.80, 2.47), (-10.10, 2.62), (-10.42, 2.62)], 'x', -1.22, 1.22, 'negro', .01 if d1 else 0)
        lamina(P, [(x, y, z) for x, y, z in ((-.10, -9.795, 2.474), (.86, -9.795, 2.474), (.86, -10.095, 2.624), (-.10, -10.095, 2.624))], '#uv', (0, .45, 1), [tex.uv_rect(tex.PAN, *q) for q in ((1, 0), (0, 0), (0, 1), (1, 1))])
        for x in (.38, -.62): P.box((x-.24, -9.52, 2.05), (x+.24, -9.06, 2.17), 'asiento', .03); P.box((x-.23, -9.14, 2.16), (x+.23, -9.02, 2.86), 'asiento', .03); P.cyl((x, -9.29, 1.62), (x, -9.29, 2.06), .06, 8, 'negro')

def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; UP = (0, 0, 1); re = .002 if d1 else .005
    for s in (1, -1):
        X = (s, 0, 0); N_ = V((s, 0, 1)).normalized(); fn = lambda y, z, o=0.: V((s*(W+o), y, z)); ch = lambda y, t, o=0.: C_(s, y, t, o)
        # ---- radiadores, malla y rejilla del freno, en el faldon del techo
        for y0, y1, k in [(*q, 'REJ') for q in RAD]+[(*MAL, 'REJ'), (*FRE, 'neg')]:
            o = -.045 if d2 else .005; m = 2 if y1-y0 > 1.5 and k == 'REJ' else 1; L = y1-y0
            for j in range(m):
                q = [ch(y0+L*j/m, TR[0], o), ch(y0+L*(j+1)/m, TR[0], o), ch(y0+L*(j+1)/m, TR[1], o), ch(y0+L*j/m, TR[1], o)]; lamina(P, q, '#uv' if k == 'REJ' or not d2 else 'negro', N_, UVR(tex.REJ if k == 'REJ' else tex.LAM) if k == 'REJ' or not d2 else None)
            if d2: marco(P, rr((y0, TR[0]), (y1, TR[1]), 0, 1), ch, -.030, .012, -.05, .010, 'blanco')
            if k == 'neg' and d2:                                       # rejilla de cuadros: lamas a lo largo y montantes
                for j in range(1, 8): t = TR[0]+(TR[1]-TR[0])*j/8; P.viga(ch(y0+.02, t, -.012), ch(y1-.02, t, -.012), .030, .020, N_, 'techo', 0)
                for j in range(1, 9): y = y0+L*j/9; P.viga(ch(y, TR[0]+.02, -.014), ch(y, TR[1]-.02, -.014), .022, .024, N_, 'techo', 0)
        if d2:                                                          # tapas de registro lisas del centro
            for y0, y1 in ((-2.75, -.35), (.02, 2.55)): marco(P, rr((y0, .10), (y1, .78), .05, 3 if d1 else 1), ch, -.012, .012, -.004, .010, 'blanco')
            if d1:
                for y in np.arange(-2.6, 2.6, .38): P.bolt(ch(y, .045, 0), N_, .010, 'acero')
            for y in (-8.15, -2.95, 2.80, 8.15):                       # argollas de izado
                c = V((s*(XT-.10), y, ZT)); P.tube([c+V((0, -.05, -.01)), c+V((0, -.05, .05)), c+V((0, 0, .09)), c+V((0, .05, .05)), c+V((0, .05, -.01))], .011, 6, 'techo', bend=.03, seg=3)
            for y in (-7.86, 7.86): P.viga(fn(y, 1.36, .0), fn(y, 3.40, .0), .022, .010, X, 'polvo', 0)
            # puerta de la sala de maquinas: tirador y rotulos del bastidor
            P.box(fn(4.40, 2.28, -.01), fn(4.46, 2.42, .012), 'negro', .004); P.box(fn(4.415, 2.31, .0), fn(4.445, 2.39, .026), 'acero', .004)
            for k, y in (('num_b', 1.2), ('datos', -.6), ('rev', -2.1)): rotulo(P, k, lambda a, z, y=y: V((s*(W-.010+re), y+s*a, z)), 0, 1.283, X)
        # ---- larguero del bastidor y los apoyos altos de los muelles
        P.box((s*(W-.16), -9.04, ZS), (s*(W-.010), 9.04, ZC0+.01), 'bastidor', 0)
        for e in (1, -1):
            for u in (.93, -.93):
                y = e*YB+u; P.prism([(y-.26, ZS), (y+.26, ZS), (y+.05, 1.40), (y-.05, 1.40)], 'x', s*(W-.02), s*(W+.055), 'bastidor', .004 if d1 else 0); P.cyl((s*1.375, y, 1.215), (s*1.375, y, ZS+.02), .195, 20, 'bastidor')
            if d2: P.box((s*1.20, e*YB-.16, .70), (s*1.37, e*YB+.02, ZS), 'bastidor', .008); P.box((s*1.36, e*(YB)-.20, 1.27), (s*(W+.03), e*YB-.04, 1.34), 'polvo', .008)      # tope de arrastre entre los muelles
        # ---- cofres del costado
        P.box((s*.95, -.95, .43), (s*1.44, 2.28, 1.24), 'cofre', .012)
        if d2:
            P.box((s*1.435, -.95, 1.13), (s*1.462, 2.28, 1.22), 'cofre', .006); P.box((s*1.43, .66, .45), (s*1.452, .70, 1.12), 'cofre', .003)
            if d1:
                for y in np.linspace(-.80, 2.13, 14): P.bolt((s*1.44, y, .86), X, .009, 'acero'); P.bolt((s*1.44, y, .49), X, .009, 'acero')
            P.box((s*1.02, -2.35, .62), (s*1.40, -1.15, 1.22), 'bastidor', .012); P.cyl((s*1.24, -1.12, .50), (s*1.24, -2.30, .50), .145, 18, 'cofre', bev=.03 if d1 else 0); P.box((s*1.02, -3.55, .74), (s*1.36, -2.62, 1.20), 'cofre', .012); P.box((s*1.36, -3.40, .82), (s*1.375, -2.76, 1.12), 'bastidor', .004)
            P.box((s*1.02, 3.62, .86), (s*1.38, 4.42, 1.22), 'cofre', .012); P.cyl((s*1.20, 2.48, .72), (s*1.20, 3.52, .72), .175, 20, 'cofre', bev=.04 if d1 else 0); P.box((s*1.10, 2.62, .90), (s*1.34, 3.10, 1.22), 'bastidor', .01); P.cyl((s*1.40, 2.60, 1.02), (s*1.40, 2.60, 1.20), .05, 10, 'rojo'); P.cyl((s*1.30, 3.30, .92), (s*1.30, 3.30, 1.22), .035, 8, 'hierro')
            P.tube([(s*1.34, 2.30, 1.15), (s*1.34, 3.55, 1.15), (s*1.30, 3.62, 1.10)], .018, 7, 'hierro', bend=.05); P.tube([(s*1.30, 4.30, .88), (s*1.40, 4.40, .60), (s*1.36, 4.72, .52), (s*1.28, 4.86, .62)], .020, 7, 'polvo', bend=.10); P.tube([(s*1.30, -3.5, .80), (s*1.38, -3.72, .60), (s*1.36, -4.2, .52), (s*1.28, -4.5, .66)], .020, 7, 'polvo', bend=.10)
    P.box((-W+.15, -8.98, ZS+.02), (W-.15, 8.98, ZS+.06), 'negro', 0); P.box((-1.25, -10.30, ZC0-.03), (1.25, 10.30, ZC0), 'negro', 0)
    # ---- deposito de gasoleo, entre los cofres
    P.prism([(-1.08, .46), (-.90, .28), (.90, .28), (1.08, .46), (1.08, 1.25), (-1.08, 1.25)], 'y', -2.55, 3.45, 'negro', .015 if d1 else 0)
    # ---- techo: dos ventiladores en sus aros, silenciador, y la salida de las resistencias de freno
    for y in VT:
        P.lathe((0, y, ZT-.02), UP, [(.70, 0), (.70, .075), (.68, .115), (.655, .155), (.625, .165), (.60, .155), (.60, .11)], 40, 'negro', False); lamina(P, [(.61*cos(a), y+.61*sin(a), ZT+.105) for a in np.linspace(0, 2*pi, (40, 24, 12)[lv], endpoint=False)], '#uv', UP, [tex.uv_rect(tex.VEN, .5+.5*cos(a), .5+.5*sin(a)) for a in np.linspace(0, 2*pi, (40, 24, 12)[lv], endpoint=False)])
        if d2:
            for k in range(4): a = pi*k/4+.2; P.viga((-.61*cos(a), y-.61*sin(a), ZT+.132), (.61*cos(a), y+.61*sin(a), ZT+.132), .018, .014, UP, 'bastidor', 0)
            P.lathe((0, y, ZT+.10), UP, [(.12, 0), (.12, .045), (.10, .055), (0, .056)], 16, 'bastidor'); [P.lathe((0, y, ZT+.128), UP, [(r_, 0), (r_, .012), (r_-.012, .012), (r_-.012, 0), (r_, 0)], 32, 'bastidor', False) for r_ in (.28, .45)] if d1 else None
            for a in np.arange(0, 2*pi, pi/4)+.4: P.box((.70*cos(a)-.02, y+.70*sin(a)-.02, ZT-.01), (.70*cos(a)+.02, y+.70*sin(a)+.02, ZT+.06), 'bastidor', .003)
    P.box((-.50, -5.55, ZT-.01), (.50, -3.05, ZT+.085), 'negro', .015)
    lamina(P, [(-.45, -5.50, ZT+.088), (.45, -5.50, ZT+.088), (.45, -4.32, ZT+.088), (-.45, -4.32, ZT+.088)], '#uv', UP, UVR(tex.LAM)); lamina(P, [(-.45, -4.28, ZT+.088), (.45, -4.28, ZT+.088), (.45, -3.10, ZT+.088), (-.45, -3.10, ZT+.088)], '#uv', UP, UVR(tex.LAM))
    P.box((-.26, -2.35, ZT-.01), (.26, -1.45, ZT+.10), 'negro', .012)
    if d2:
        lamina(P, [(-.20, -2.29, ZT+.103), (.20, -2.29, ZT+.103), (.20, -1.51, ZT+.103), (-.20, -1.51, ZT+.103)], 'bastidor', UP); P.box((-.20, -1.92, ZT+.09), (.20, -1.88, ZT+.115), 'hierro', 0)
        for y0, y1 in ((-.9, .75), (.95, 2.6)): marco(P, rr((-.60, y0), (.60, y1), .05, 3 if d1 else 1), lambda a, b, o: V((a, b, ZT+o)), -.012, .012, -.004, .012, 'techo')
        P.lathe((.42, -6.6, ZT-.02), UP, [(.09, 0), (.09, .05), (.03, .08), (0, .09)], 14, 'techo'); P.box((-.55, -7.45, ZT-.01), (-.15, -6.95, ZT+.06), 'techo', .01)
    for e in (1, -1): P.cyl((0, e*YB, .90), (0, e*YB, ZS+.04), .24, 16, 'negro')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bogie'; bv = .012 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        # ---- larguero de cajon: alto en los extremos y con dos vientres bajo los muelles grandes
        P.prism([(-H-.62, .78), (-H-.40, .74), (-1.42, .74), (-1.28, .56), (-.60, .56), (-.46, .74), (.46, .74), (.60, .56), (1.28, .56), (1.42, .74), (H+.40, .74), (H+.62, .78), (H+.62, .92), (H+.45, 1.01), (-H-.45, 1.01), (-H-.62, .92)], 'x', s*1.0, s*1.19, B, bv)
        for y in (-.93, .93):                                           # muelle secundario, su asiento con cartabones y la caja maciza del lado interior
            c = lambda z: V((s*1.375, y, z)); u = 1 if y < 0 else -1; P.prism([(y-.27, .505), (y+.27, .505), (y+.27, .60), (y-.27, .60)], 'x', s*1.15, s*1.545, B, bv); P.box((s*1.17, y+u*.175, .59), (s*1.50, y+u*.275, .80), B, .02)
            P.prism([(y-u*.265, .60), (y-u*.265, .86), (y-u*.235, .86), (y-u*.235, .60)], 'x', s*1.17, s*1.47, B, 0)
            if d1: P.coil(c(.625), c(1.215), .152, .0245, 6.6, 'muelle', seg=16, n=7); P.cyl(c(.60), c(1.20), .085, 12, 'negro'); P.lathe(c(.60), (0, 0, 1), [(.185, 0), (.185, .03), (.12, .035), (0, .035)], 20, B)
            else: P.lathe(c(.60), (0, 0, 1), [p for k in range(6 if d2 else 1) for p in ((.150, (.62 if not d2 else .103)*k), (.178, .103*k+.05), (.150, .103*k+.10))]+([] if d2 else [(.165, .62)]), 14, 'muelle')
            if d2:                                                      # brazo de la suspension que sale del asiento hacia el eje
                P.prism([(y-u*.26, .52), (y-u*.62, .44), (y-u*.62, .52), (y-u*.40, .72), (y-u*.26, .80)], 'x', s*1.22, s*1.30, B, bv)
        for y in (-H, 0, H):
            fu = 1 if y <= 0 else -1; ex = y != 0
            # ---- caja de grasa de fundicion con sus dos tapas atornilladas
            P.box((s*.98, y-.20, .36), (s*1.18, y+.20, .72), B, .02); P.lathe((s*1.16, y, RR), X, [(.185, 0), (.185, .10), (.165, .125), (.135, .13), (.13, .19), (.115, .205), (0, .21)] if d2 else [(.185, 0), (.17, .13), (.12, .20), (0, .21)], 24, 'polvo'); P.prism([(y-.10, RR+.10), (y+.10, RR+.10), (y+.07, .76), (y-.07, .76)], 'x', s*1.17, s*1.27, B, bv)
            if d1:
                for k in range(8): a = k*pi/4+.2; P.bolt((s*1.29, y+.150*cos(a), RR+.150*sin(a)), X, .012, 'acero')
            for k in (1, -1) if ex else ():                             # muelles pequenos a cada lado de las cajas extremas
                q = lambda z: V((s*1.12, y+k*.30, z))
                if d1: P.coil(q(.43), q(.735), .088, .018, 4.6, 'muelle', seg=12, n=6); P.cyl(q(.43), q(.74), .050, 8, 'negro')
                else: P.cyl(q(.43), q(.74), .100, 10, 'muelle')
                P.box((s*1.02, y+k*.30-.11, .385), (s*1.22, y+k*.30+.11, .43), B, .008)
            if d2:
                # ---- amortiguador inclinado entre la caja y el larguero, zapatas y cable
                a, b = V((s*1.335, y+fu*.03, .66)), V((s*1.335, y+fu*.13, 1.10)); m = a.lerp(b, .55); P.cyl(a, m, .034, 12, 'polvo'); P.cyl(m, b, .046, 12, 'polvo'); P.box((s*1.17, b.y-.05, b.z-.05), (s*1.38, b.y+.05, b.z+.03), B, .008); P.cyl((s*1.25, a.y, a.z), (s*1.38, a.y, a.z), .032, 10, 'hierro')
                P.tube([(s*1.30, y-.10, RR+.12), (s*1.42, y-.22, .74), (s*1.36, y-.30, .92), (s*1.20, y-.30, 1.00)], .012, 6, 'cable', bend=.08)
                for k in (1, -1): y_ = y+k*(RR+.03); P.box((s*.81, min(y_, y_+k*.05), RR-.15), (s*.92, max(y_, y_+k*.05), RR+.15), 'hierro', .008); P.viga((s*.865, y_+k*.06, RR), (s*.865, y_+k*.10, .90), .05, .035, X, B, .003)
        if d2:
            # ---- amortiguador transversal junto al pivote (la mayor anchura de la maquina), biela de arrastre y cilindros de freno
            P.box((s*1.30, -.45, .60), (s*1.50, -.21, .77), 'polvo', .02); P.box((s*1.18, -.40, .66), (s*1.32, -.26, .74), B, .01); P.cyl((s*1.50, -.33, .685), (s*ANCHO/2, -.33, .685), .055, 14, 'hierro', bev=.008 if d1 else 0); P.box((s*1.24, -.50, .37), (s*1.40, -.12, .42), B, .006); P.box((s*1.24, -.46, .29), (s*1.38, -.16, .33), B, .006)
            for y in (-H-.44, H+.44): P.cyl((s*1.02, y, .86), (s*1.27, y, .86), .095, 16, B, bev=.014 if d1 else 0); P.cyl((s*1.27, y, .86), (s*1.30, y, .86), .035, 8, 'acero')
            P.viga((s*1.36, -H-.10, .47), (s*1.36, -H-.66, .74), .060, .05, X, 'polvo', .01); P.tube([(s*1.24, -H-.60, .72), (s*1.24, -H-.74, .52), (s*1.02, -H-.70, .26), (s*.80, -H-.62, .13)], .020, 7, 'polvo', bend=.10); P.tube([(s*1.24, H+.60, .72), (s*1.24, H+.74, .52), (s*1.02, H+.70, .26), (s*.80, H+.62, .13)], .020, 7, 'polvo', bend=.10)
            P.tube([(s*1.205, -H-.5, .97), (s*1.205, H+.5, .97)], .014, 6, 'cable'); P.tube([(s*1.205, -H-.5, .935), (s*1.205, H, .935)], .010, 5, 'hierro'); P.cyl((s*1.30, .50, .98), (s*1.30, .50, 1.14), .026, 8, 'rojo'); P.tube([(s*1.22, .30, .98), (s*1.42, .36, .84), (s*1.42, .52, .60), (s*1.24, .60, .54)], .013, 6, 'cable', bend=.10)
            P.prism([(-.10, .76), (.20, .76), (.28, 1.12), (.08, 1.16)], 'x', s*1.19, s*1.26, B, bv)
    for y in (-H-.52, -.93, .93, H+.52): P.box((-1.04, y-.10, .76), (1.04, y+.10, .97), B, .012)      # traviesas
    P.box((-.50, -.95, .80), (.50, .95, .98), 'negro', .02)
    for y in (-H, 0, H):                                                 # un motor suspendido por la nariz en cada eje
        c = y+(.46 if y <= 0 else -.46); P.cyl((-.60, c, .57), (.60, c, .57), .33, 20, 'negro', bev=.03 if d1 else 0); P.box((-.62, min(y, c), .38), (.62, max(y, c), .74), 'negro', .03); P.box((.60, min(y, c)-.12, .25), (.76, max(y, c)+.12, .78), 'negro', .04)
def eje(P):
    p = [(.09, .77), (.09, .955), (.14, .955), (.17, .925), (.36, .885), (.425, .905), (.442, .932), (.507, .925), (RR, .87), (RR+.0035, .842), (RR+.0125, .828), (RR+.028, .818), (RR+.028, .806), (RR+.0145, .797), (.44, .797), (.41, .82), (.20, .84), (.15, .77)]
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .92), (RR, .925), (RR+.0035, .842), (RR+.028, .81), (0, .797)], 44, 'rueda', False)
        P.cyl((s*.93, 0, 0), (s*1.05, 0, 0), .085, 12, 'acero')
        if P.lv == 0:
            for k in range(6): a = k*pi/3; P.cyl((s*.880, .27*cos(a), .27*sin(a)), (s*.905, .27*cos(a), .27*sin(a)), .035, 10, 'negro')      # para que se note el giro
    P.cyl((-.80, 0, 0), (.80, 0, 0), .095, 14, 'polvo')

# ================= MONTAJE =================
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio('Renfe_333_3', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = objeto(P, 'Detalles'); cr = [objeto(G, 'Cristales')] if G.f else []
    for o in (cj, det, *cr): o.parent = root
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for e, b, y in zip(ejes, (b1,)*3+(b2,)*3, (-H, 0, H, H, 0, -H)): e.parent = b; e.location = (0, y, 0)
    for i, e in ((1, -1), (2, 1)): o = vacio(f'Enganche_{i}', .2); o.parent = root; o.location = (0, e*YT, 1.05)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr[0] if cr else None); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                          # chapas grandes o de muchos lados: un solo tono, sin sombras triangulares
        if (len(p.vertices) > 4 and p.area > .1) or p.area > 1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    uv = np.empty(len(det.data.loops)*2, np.float32); det.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; uv[:, 1] = tex.N-uv[:, 1]
    for R in tex.RECT.values():                                         # los rotulos no llevan sombra: su fondo es el de la pintura
        for i in np.where((uv[:, 0] > R[0]) & (uv[:, 0] < R[0]+R[2]) & (uv[:, 1] > R[1]) & (uv[:, 1] < R[1]+R[3]))[0]: a[int(i)].color = (1, 1, 1, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))     # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', [(t, ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri, flush=True); return col
if __name__ == '__main__': r269.generar('Renfe_333_3', '3333', SAL+'/', montar)
