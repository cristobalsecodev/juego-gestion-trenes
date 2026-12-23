"""Avlo serie 106 (Talgo Avril): cabeza motriz M y remolques E (extremo), TA, TB y TC (turista), A (accesible) y C (turista tecnico), cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en la M, el lado de la motriz en el E), Z = 0 en la cabeza del carril. Izquierda del tren = +X.
Las medidas se toman desde el plano de enganche delantero (en la M, la punta del morro): Y = medida - E1. Tren articulado con rodales de un solo eje (ver docs/contrato_modelos.md)."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex, morro, librea                                   # se cargan antes que la 440 para que sus funciones usen este atlas
from morro import LU, LV, DF, linea
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440); r269 = r440.r269
from mathutils import Vector as V, Matrix
from scipy.interpolate import PchipInterpolator
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.pista
sin, cos, pi = math.sin, math.cos, math.pi; I4 = Matrix()
assert r440.tex is tex and r269.tex is tex

# ---- longitudes: 19,38 la motriz y 13,14 los intermedios, publicadas; los extremos, lo que falta hasta los 201,8 m del tren
LM, LI = 19.38, 13.14; LE = round((201.8-2*LM-10*LI)/2, 2); YO = 10.821; EMP, RR, RT = 2.80, .52, .46; ZE = 1.00; DX = 2.48          # empate y radio de la motriz, radio del remolque; eje del rodal extremo
E1 = {'M': YO, 'E': (DX+LE)/2, **{t: LI/2 for t in ('TA', 'TB', 'TC', 'A', 'C')}}; LT = {t: LM if t == 'M' else LE if t == 'E' else LI for t in E1}; E2 = {t: LT[t]-a for t, a in E1.items()}
PIV = {'M': (-5.25, 5.25), 'E': (DX-E1['E'], E2['E']), **{t: (-E1[t], E2[t]) for t in ('TA', 'TB', 'TC', 'A', 'C')}}; BOG = {'M': (1, 2), 'E': (1, 2), 'TA': (2,), 'TB': (2,), 'TC': (2,), 'A': (2,), 'C': ()}          # bogies o rodales que trae cada modelo
r440.RR.update(M=RR); FU = .17                                          # del testero de un remolque al plano de enganche
FT, F0, F1, ZPA = tex.FC, 8.75, 16.65, 3.52                             # testero trasero de la motriz y foso de los pantografos
XC = lambda z: float(np.interp(z, morro.CAJA[:, 1], morro.CAJA[:, 0])); ZB = .90          # costado de la motriz y su borde bajo
ZS, ZL, ZC, ALTO_R = .76, 3.02, 3.12, 3.435                             # suelo, borde del techo, cielo raso y altura de los remolques
PERF = [(1.505, .60), (1.54, .80), (1.565, 1.05), (1.583, 1.35), (1.587, 1.70), (1.583, 2.05), (1.568, 2.35), (1.538, 2.62), (1.487, 2.84), (1.405, 3.02)]; _xr = PchipInterpolator([z for _, z in PERF], [x for x, _ in PERF])
CIMA = [(1.405, 3.02), (1.33, 3.10), (1.22, 3.17), (1.05, 3.25), (.80, 3.33), (.50, 3.39), (.25, 3.42), (0, ALTO_R)]
def xr(z, d=9., t=''):
    """semiancho del remolque; el extremo se estrecha hasta el de la motriz"""
    k = min(1, max(0, 1-d/2.3)) if t == 'E' else 0; return float(_xr(z))*(1-.068*k*k*(3-2*k))
# ---- ventanas (d0, d1, z0, z1), iguales en los dos costados, y puerta de cada tipo
PU, HOJA, ZU, ZD, CORRE = 1.62, .50, .63, 2.79, 1.12; W = lambda a, n, p, z: [(a+p*i, a+p*i+1.57, *z) for i in range(n)]; VZ_ = (1.46, 2.18)
VEN = {'TA': W(3.50, 5, 1.85, VZ_), 'A': W(.68, 4, 1.85, VZ_), 'C': W(.68, 5, 1.85, (1.86, 2.56)), 'E': W(4.28, 6, 1.87, VZ_)}; VEN['TB'] = VEN['TC'] = VEN['TA']
PUE = {'TA': PU, 'TB': PU, 'TC': PU, 'A': LI-PU, 'C': LI-PU}            # centro de la puerta
def pega(P, k, f, s, n=5, m=1):
    """rotulo que sigue la chapa: f(a, b) da el punto a 'a' metros hacia +Y y 'b' hacia arriba de su centro"""
    w, h = tex.ancho(k), tex.alto(k); n = (n, 2, 1)[P.lv]; R = tex.RECT[k]
    for i in range(m):
        for j in range(n): q = [(i/m, j/n), ((i+1)/m, j/n), ((i+1)/m, (j+1)/n), (i/m, (j+1)/n)]; lamina(P, [f(s*w*(a-.5), h*(b-.5)) for a, b in q], '#uv', (s, 0, 0), [tex.uv_rect(R, *e) for e in q])
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.001 if P.lv == 0 else 0), der, up, n)

# ================= CHAPA =================
def rejilla(C, G, uvf, eje=2.0):
    """puntos (n, m, 3) con normales suaves hacia fuera del eje del coche"""
    G = np.array(G, float); a, b = np.gradient(G, axis=0), np.gradient(G, axis=1); n = np.cross(a, b); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); s = np.sign((n*(G-[0, 0, eje])*[1, 0, 1]).sum(2, keepdims=True)); n *= np.where(s == 0, 1, s); n[np.abs(G[..., 0]) < 1e-6, 0] = 0
    for i in range(G.shape[0]-1):
        for j in range(G.shape[1]-1): q = ((i, j), (i+1, j), (i+1, j+1), (i, j+1)); C.cara([G[k] for k in q], [n[k] for k in q], [uvf(*k, G[k]) for k in q])
def canto(P, pts, dx, col, o):
    """canto de un recorte: une una linea de puntos con la misma, metida dx hacia el eje"""
    for a, b in zip(pts, pts[1:]): lamina(P, [a, b, (b[0]-dx, b[1], b[2]), (a[0]-dx, a[1], a[2])], col, o)
def fuelle(P, y0, y1, pf, n=1):
    """junta de goma entre el testero (y0) y el plano de enganche (y1), con n ondas; pf: medio contorno, de abajo al eje"""
    F = [(0, 0)]+[q for i in range(n) for q in (((i+.35)/n, .05), ((i+.65)/n, .05), ((i+1)/n, .008))] if P.lv < 2 else ((0, 0), (1, 0)); y1 = y0+(y1-y0)*.985; R = [[V((s*(max(x-d, 0)), y0+(y1-y0)*k, z-(d if z > 2.6 else 0))) for s, L in ((1, pf), (-1, pf[-2::-1])) for x, z in L] for k, d in F]; P.loft(R, 'goma')
def tubo_linea(P, p, n, w, h, col, cer=True, abajo=-.01):
    """junquillo que sigue una linea de la chapa: w hacia dentro y hacia fuera, h de resalte"""
    L = len(p); r = [[], [], [], []]; c = sum(p, V())/L
    for i in range(L):
        d = (p[(i+1) % L if cer else min(i+1, L-1)]-p[i-1 if cer else max(i-1, 0)]).cross(n[i]).normalized()
        if cer: d = d if d.dot(p[i]-c) > 0 else -d
        for q, u, z in zip(r, (-w[0], -w[0], w[1], w[1]), (abajo, h, h, -.003)): q.append(p[i]+d*u+n[i]*z)
    m = L if cer else L-1; P.add([q for z in r for q in z], [(i*L+j, i*L+(j+1) % L, ((i+1) % 4)*L+(j+1) % L, ((i+1) % 4)*L+j) for i in range(4 if cer else 3) for j in range(m)], col)

# ================= MORRO =================
MM = np.array([1, LV])
def Sm(s, uv, o=0.):
    """puntos de la chapa del morro, lado s, desplazados o hacia fuera"""
    uv = np.atleast_2d(uv); p = morro.S(*uv.T); p = p+morro.N(*uv.T)*o if o else p; return [V((s*x, d-YO, z)) for x, d, z in p]
def Nm(s, uv): return [V((s*a, b, c)) for a, b, c in morro.N(*np.atleast_2d(uv).T)]
def vs_caja(lv, v0):
    """alturas (v) de las filas de la caja de la motriz, comunes con el borde del morro"""
    return np.r_[np.interp([(ZB, 1.6, 2.3, 2.75, 3.02, 3.2, 3.36, 3.46), (ZB, 2.0, 2.75, 3.1, 3.3, 3.46), (ZB, 2.6, 3.2, 3.46)][lv], morro.CAJA[:, 1], tex._v), np.linspace(tex.V1, 1, (7, 4, 3)[lv])[1:]]
def nariz(C, G, P):
    lv = P.lv; d2 = lv < 2; h = (.10, .20, .50)[lv]; pa = (.05, .10, .32)[lv]; v0 = tex.V0; L = lambda k, e=1.: linea(k, pa*e); uv = lambda p: tex.uv_morro(p[0], p[1])
    bp = L('bajo_paso', 1.5); bp[-1] = (4.55, 0); vc = vs_caja(lv, v0); lado = np.c_[np.full(len(vc), LU), vc]; bp[0] = lado[0]; nu = max(6, int(LU/h)); us = LU*np.linspace(0, 1, nu)**1.15
    ext = np.vstack([np.c_[us[us < 4.35], np.zeros((us < 4.35).sum())], bp[::-1], lado[1:], np.c_[us[::-1][1:], np.ones(nu-1)], [(0, .66), (0, .33)]]); m = lambda q: np.asarray(q)*MM
    pf = L('faro'); lf = morro.encoge(pf, .062); lu = L('luna'); al = L('alto'); pt = L('puerta', 1.5); sim = lambda q: np.vstack([q, [(q[-1, 0], 1.03), (q[0, 0], 1.03)]]); zo, tg = [], []
    if d2: zo += [lf, sim(lu), sim(al), pt]; tg += ['faro', 'luna', 'alto', 'puerta']
    aa = [np.array(((5.565, .186), (5.565, .5565), (5.715, .5565), (5.715, .186))), np.array(((6.468, .2235), (6.468, .5605), (6.585, .5605), (6.585, .2235)))]; pie = np.array(((5.90, .1965), (5.92, .160), (6.265, .173), (6.28, .213)))
    if d2: zo += [*aa, pie]; tg += ['asa', 'asa', 'pie']
    ran = []
    if lv == 0:
        for i in range(3):
            for j in range(4): a, b = 1.50+.165*i, .115+.095*j+(.03 if j > 1 else 0); ran.append(np.array(((a, 1-b/LV), (a+.13, 1-(b-.012)/LV), (a+.13, 1-(b+.030)/LV), (a, 1-(b+.042)/LV))))
        zo += ran; tg += ['ranura']*12
    g = np.array([(u, v) for i, u in enumerate(np.arange(h*.6, LU-h*.4, h)) for v in np.arange((h*.6+(i % 2)*h*.5)/LV, 1-h*.4/LV, h/LV*(1 if u > .9 else 1.6 if u > .4 else 3))])
    q, f, t = morro.malla(m(ext), [m(z) for z in zo], m(g)); q = q/MM; q[q[:, 1] > .9995, 1] = 1; p, n = morro.S(*q.T), morro.N(*q.T); p[q[:, 1] == 1, 0] = 0; n[q[:, 1] == 1, 0] = 0; t_ = np.clip(1-q[:, :1]/.45, 0, 1)**1.5; n = n*(1-t_)+np.array([0, -1, .12])*t_; n /= np.linalg.norm(n, axis=1, keepdims=True); e = np.abs(q[:, 0]-LU) < 1e-6
    nb = np.gradient(morro.CAJA, axis=0); nb = np.c_[nb[:, 1], -nb[:, 0]]; nb /= np.linalg.norm(nb, axis=1, keepdims=True); w = np.clip((q[:, 0]-6.3)/.7, 0, 1)[:, None]; n = n*(1-w)+np.c_[np.interp(q[:, 1], tex._v, nb[:, 0]), np.zeros(len(q)), np.interp(q[:, 1], tex._v, nb[:, 1])]*w; n /= np.linalg.norm(n, axis=1, keepdims=True)          # enlaza con la seccion constante
    for s in (1, -1):
        X = (s, 0, 0); pts = [V((s*x, d-YO, z)) for x, d, z in p]; nn = [V((s*a, b, c)) for a, b, c in n]
        for tr, k in zip(f, t):
            k = tg[k] if k >= 0 else ''; a = [pts[i] for i in tr]; b = [nn[i] for i in tr]; o = sum(b, V())
            if k in ('faro', 'alto'): continue
            if k == 'luna': lamina(G, [x-y*.004 for x, y in zip(a, b)], '$cristal', o)
            elif k == 'puerta': C.cara([x-y*.014 for x, y in zip(a, b)], b, [uv(q[i]) for i in tr])
            elif not k: C.cara(a, b, [uv(q[i]) for i in tr])
            if d2 and not k and 2.5 < q[tr][:, 0].mean() < 6.45 and q[tr][:, 1].mean() > .22: lamina(P, [x-y*.05 for x, y in zip(a, b)], 'forro', -o)
        if not d2: continue
        def hondo(z, o, col, fondo, cer=True):
            """cajeado: paredes desde el contorno z y fondo a -o"""
            a, b = Sm(s, z), Sm(s, z, -o); nz = Nm(s, z); c = sum(a, V())/len(a)
            for i in range(len(a) if cer else len(a)-1): j = (i+1) % len(a); lamina(P, [a[i], a[j], b[j], b[i]], col, c-a[i])
            if fondo: lamina(P, b, fondo, sum(nz, V()))
        hondo(pt, .014, 'goma', None)
        for z in ran: hondo(z, .03, 'negro', 'negro')
        for z in aa:                                                    # pasamanos de acero en su canaleta
            hondo(z, .06, 'reja', 'reja'); a, b = z[:2].mean(0), z[2:].mean(0); u = (z[0, 0]+z[2, 0])/2; v_ = np.linspace(z[0, 1]+.012, z[1, 1]-.010, 7); P.tube([*Sm(s, [(u, v_[0])], -.05), *Sm(s, np.c_[np.full(7, u), v_], .004), *Sm(s, [(u, v_[-1])], -.05)], .017, 8, 'acero')
        hondo(pie, .22, 'visor', 'negro'); a, b, c_, d_ = Sm(s, pie, .004); e_ = V((s*.20, 0, 0)); lamina(P, [b, c_, c_-e_, b-e_], 'acero', (0, 0, 1)); P.tube([b, c_], .014, 6, 'amarillo')
        for v1, v2 in ((.446, .541), (.288, .375)):                     # tiradores de media luna en el canto delantero
            z = np.array([(5.757, v1), *[(5.757+.30*sin(k), (v1+v2)/2-(v2-v1)/2*cos(k)) for k in np.linspace(.35, pi-.35, 9 if lv == 0 else 5)], (5.757, v2)]); lamina(P, Sm(s, z, -.0125), 'reja', X); tubo_linea(P, Sm(s, z, -.0125), Nm(s, z), (.006, .006), .004, 'lama', False); vm = (v1+v2)/2
            P.tube([*Sm(s, [(5.80, vm-.030)], -.008), *Sm(s, [(5.845, vm-.022), (5.85, vm+.028)], .022), *Sm(s, [(5.83, vm+.036)], -.008)], .010, 6, 'acero')
        z = np.array(((5.84, .2355), (5.84, .2665), (6.34, .285), (6.34, .254))); a = Sm(s, z, .004); lamina(P, a, 'aro', X); [lamina(P, [x, y, y-V((s*.02, 0, 0)), x-V((s*.02, 0, 0))], 'aro', sum(a, V())/-4+x) for x, y in zip(a, a[1:]+a[:1])]
        z = L('vierteaguas'); tubo_linea(P, Sm(s, z), Nm(s, z), (.012, .012), .022, 'morado', False)
        # ---- faro: junquillo, cubeta, optica led y pilotos rojos
        z = lf; tubo_linea(P, Sm(s, z), Nm(s, z), (.004, .012), .004, 'visor'); a = Sm(s, z); c = sum(a, V())/len(a); q0 = [c+(x-c)*.86+V((-s*.085, .055, -.03)) for x in a]; lamina(P, q0, 'optica', (s, -.5, .4)); [lamina(P, [a[i], a[i-1], q0[i-1], q0[i]], 'blanco', c-a[i]) for i in range(len(a))]
        for u, v_, r, k in ((1.80, .580, .100, '$faro'), (2.03, .605, .066, '$faro'), (1.58, .572, .055, 'optroja')):
            o = Sm(s, [(u, v_)], -.055)[0]; d = V((s*.32, -.90, .18)).normalized(); P.lathe(o, d, [(r+.014, -.06), (r+.014, .014), (r, .018), (r-.008, .002)], 22, 'alu', False); P.lathe(o, d, [(r, -.004), (r*.6, .012), (0, .018)], 20, k)
    # ---- lineas que cruzan el eje: parabrisas, faro alto y su marco
    for k, w_, h_, col in (('luna', (.010, .022), .004, 'goma'), ('alto', (.004, .016), .004, 'visor'), ('altoplaca', (.006, .006), .0025, 'negro'), ('labio', (.012, .012), .010, 'mascara')) if d2 else ():
        z = L(k); z[[0, -1], 1] = 1; a, n_ = Sm(1, z), Nm(1, z); b, m_ = Sm(-1, z), Nm(-1, z); tubo_linea(P, a+b[-2:0:-1], n_+m_[-2:0:-1], w_, h_, col)
    if d2:
        P.box((-.30, 1.52-YO, 1.98), (.30, 1.98-YO, 2.02), 'blanco', 0); P.box((-.30, 1.95-YO, 2.0), (.30, 1.99-YO, 2.36), 'blanco', 0)
        for x in (-.12, .12): P.lathe((x, 1.80-YO, 2.16), (0, -.9, .42), [(.082, -.06), (.082, .02), (.066, .03), (.05, .01)], 20, 'alu', False); P.lathe((x, 1.80-YO, 2.16), (0, -.9, .42), [(.068, 0), (0, .02)], 18, '$faro')
        q = lambda u, x, o: Sm(1 if x >= 0 else -1, [(u, 1-abs(x)/LV)], o)[0]          # limpiaparabrisas de pantografo
        P.box(q(3.30, -.24, -.02)+V((-.10, -.05, -.01)), q(3.30, -.24, .03)+V((.10, .05, .01)), 'negro', .01); P.tube([q(3.32, -.28, .05), q(3.72, -.33, .07), q(4.05, -.10, .06), q(4.22, .02, .05)], .014, 7, 'negro', bend=.12); P.tube([q(3.36, -.20, .05), q(3.76, -.26, .06), q(4.05, -.06, .05), q(4.18, .04, .05)], .010, 6, 'negro', bend=.12); P.tube([q(3.62, .20, .014), q(4.12, .03, .035), q(4.80, -.16, .014)], .011, 6, 'goma', bend=.1)
        # ---- logotipo pequeno sobre la tapa, pegado a la chapa
        w_, h_ = tex.ancho('morro'), tex.alto('morro'); u = np.linspace(-w_/2, w_/2, 9); F = lambda x, k: q(1.20+h_*k, x, .0015)
        for a, b in zip(u, u[1:]): lamina(P, [F(a, 0), F(b, 0), F(b, 1), F(a, 1)], '#uv', (0, -.5, .8), [tex.uv_rect(tex.RECT['morro'], i/w_+.5, j) for i, j in ((a, 0), (b, 0), (b, 1), (a, 1))])
        # ---- numero de la rama y pictogramas, tambien sobre la chapa curva
        for k, (d, z) in tex.MORRO.items():
            for s in (1, -1): pega(P, k+('_i' if s > 0 else '_d'), lambda a, b: (lambda p: V((s*(p[0]+.002), d+a-YO, z+b)))(morro.S(*morro.uv_de(d+a, z+b).T).ravel()), s, 3, 2)
    # ---- barbilla: baja el borde de la tapa hasta z = .53; y faldon negro, metido hacia dentro
    ub = np.array([0, .05, .1, .2, .3, .5, .8, 1.2] if d2 else [0, .2, .5, 1.2]); a = morro.S(ub, 0*ub); nb = morro.N(ub, 0*ub); nb[ub < .35] = [0, -1, 0]; co = np.array([(0, .15)]+[(x*.90, d+.13) for x, d, _ in morro.S(np.array([.2, .35, .5, .7, .9, 1.2, 1.7, 2.3, 3.0, 4.3] if d2 else [.35, .9, 1.7, 4.3]), np.zeros(10 if d2 else 4))])
    for s in (1, -1):
        for i in range(len(a)-1): C.cara([(s*a[k][0], a[k][1]-YO, z) for k, z in ((i, a[i][2]), (i+1, a[i+1][2]), (i+1, .53), (i, .53))], [V((s*nb[k][0], min(nb[k][1], -.05), .05)) for k in (i, i+1, i+1, i)], [tex.sw('faldon')]*4)
        lamina(P, [(s*x, d-YO, .53) for x, d, _ in a]+[(0, a[-1][1]-YO, .53)], 'negro', (0, 0, -1))
        for i, ((a_, b), (c, d)) in enumerate(zip(co, co[1:])):
            o = V((s*(d-b), -(c-a_), 0)).normalized(); lamina(P, [(s*a_, b-YO, .58), (s*c, d-YO, .58), (s*c*.97, d-YO, .29), (s*a_*.97, b-YO, .29)], 'negro', o)
            if d2 and i > 2: P.bolt(V((s*(a_+c)/2*.98, (b+d)/2-YO, .37))+o*.002, o, .016, 'acero')
        lamina(P, [(s*a_*.97, b-YO, .29) for a_, b in co]+[(0, co[-1][1]-YO, .29)], 'negro', (0, 0, -1))
    x, y = co[-1]; lamina(P, [(-x, y-YO, .29), (x, y-YO, .29), (x, y-YO, .60), (-x, y-YO, .60)], 'negro', (0, 1, 0)); lamina(P, [(-1.12, .9-YO, .58), (1.12, .9-YO, .58), (1.12, 3.6-YO, .58), (-1.12, 3.6-YO, .58)], 'negro', (0, 0, -1))
    z = L('bajo_paso', 2)
    for s in (1, -1):                                                   # canto del paso de rueda
        a, b = Sm(s, z), [x-V((s*.12, 0, 0)) for x in Sm(s, z)]; [lamina(P, [a[i], a[i+1], b[i+1], b[i]], 'negro', (0, .6, -1)) for i in range(len(a)-1)]
def cabina(P):
    """interior del puesto de conduccion"""
    if P.lv > 1: return
    Y = lambda d: d-YO; z0 = 1.55; P.box((-.95, Y(2.95), z0), (.95, Y(3.55), 2.18), 'mesa', .05); P.box((-.62, Y(2.90), 2.18), (.62, Y(3.42), 2.27), 'mesa', .04); P.box((-.36, Y(3.02), 2.27), (.36, Y(3.12), 2.44), 'negro', .02)
    for x in (-.55, 0, .55): P.box((x-.15, Y(3.14), 2.27), (x+.15, Y(3.17), 2.42), 'visor', .01)
    P.box((-.28, Y(4.02), 1.98), (.28, Y(4.50), 2.12), 'asiento1', .04); P.box((-.27, Y(4.44), 2.10), (.27, Y(4.56), 2.74), 'asiento1', .04); P.box((-.15, Y(4.44), 2.76), (.15, Y(4.54), 2.93), 'asiento1', .04); P.cyl((0, Y(4.27), z0), (0, Y(4.27), 1.99), .06, 10, 'negro')
    d = 5.42; q = [(x, z) for x, _, z in (tuple(p) for p in Sm(1, np.c_[np.full(12, 6.44), np.linspace(.32, 1, 12)], -.05))]; lamina(P, [(x, Y(d), z) for x, z in q]+[(-x, Y(d), z) for x, z in q[-2::-1]], 'interior', (0, -1, 0)); P.box((-.36, Y(d-.05), z0), (.36, Y(d-.01), 3.45), 'forro', .01)
    lamina(P, [(-1.36, Y(2.7), z0), (1.36, Y(2.7), z0), (1.42, Y(d), z0), (-1.42, Y(d), z0)], 'suelo', (0, 0, 1)); lamina(P, [(-1.30, Y(2.45), z0), (1.30, Y(2.45), z0), (.95, Y(2.45), 2.40), (-.95, Y(2.45), 2.40)], 'negro', (0, 1, 0))
    a = Sm(1, np.c_[np.full(5, 5.45), np.linspace(.86, 1, 5)], -.05); b = Sm(1, np.c_[np.full(5, 6.4), np.linspace(.86, 1, 5)], -.05)
    for s in (1, -1):
        for i in range(4): lamina(P, [V((s*x[0], x[1], x[2])) for x in (a[i], a[i+1], b[i+1], b[i])], 'forro', (0, 0, -1))

# ================= CABEZA MOTRIZ =================
REJ = {1: ((7.50, 8.15, 1.87, 2.77), (14.55, 15.02, 1.87, 2.77)), -1: ((7.50, 8.15, 1.87, 2.77), (14.90, 15.98, 1.73, 2.75), (14.20, 14.85, 1.90, 2.76))}          # rejillas de cada costado
def caja_m(C, G, P):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Y = lambda d: d-YO; nariz(C, G, P); cabina(P); vc = vs_caja(lv, tex.V0); cx, cz = np.interp(vc, tex._v, morro.CAJA[:, 0]), np.interp(vc, tex._v, morro.CAJA[:, 1]); i1 = int(np.argmin(abs(vc-tex.V1))); ss = (1-vc)*LV
    s0 = float(np.interp(.86, cx[::-1], ss[::-1])); xf = .86; kf = int(np.argmin(abs(cx-xf))); cx[kf] = xf; cz[kf] = float(np.interp(xf, morro.CAJA[::-1, 0], morro.CAJA[::-1, 1])); ss[kf] = s0; zf = cz[kf]
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, o=0.: V((s*(XC(z)+o), Y(d), z)); der = (0, s, 0); up = (0, 0, 1); T = lambda d, k: [(s*cx[j], Y(d), cz[j]) for j in k]
        for a, b, fin in ((DF, F0, len(vc)), (F0, F1, kf+1), (F1, FT-.03, len(vc))):
            rejilla(C, [T(a, range(i1+1)), T(b, range(i1+1))], lambda i, j, p: tex.uv_caja(p[1]+YO, cz[j])); k = range(i1, fin); len(k) > 1 and rejilla(C, [T(a, k), T(b, k)], lambda i, j, p: tex.uv_techo(p[1]+YO, ss[i1+j], True))
        rejilla(C, [T(FT-.03, range(len(vc))), [(s*(x-.03*min(1, x*4)), Y(FT), z-.012) for x, z in zip(cx, cz)]], lambda i, j, p: tex.uv_caja(FT-.04, cz[j]) if j < i1 else tex.uv_techo(FT-.04, ss[j], True))
        if d2:
            for z, o in ((zf, 1),): lamina(P, [(s*xf, Y(F0), z), (s*xf, Y(F1), z), (s*xf, Y(F1), ZPA), (s*xf, Y(F0), ZPA)], 'carena', (-s, 0, 0))
        # ---- rejillas con marco y lamas verticales
        for a, b, z0, z1 in REJ[s]:
            q = [(a, z0), (b, z0), (b, z1), (a, z1)]
            if d2:
                lamina(P, [S(*e, .004) for e in q], 'lama', X); marco(P, q, S, -.045, .010, 0, .024, 'reja'); n = int((b-a-.09)/(.030 if d1 else .075))
                for k in range(n): d = a+.045+(b-a-.09)*(k+.5)/n; P.box(S(d-(.007 if d1 else .018), z0+.04, .002), S(d+(.007 if d1 else .018), z1-.04, .017), 'reja', 0)
            else: lamina(P, [S(*e, .010) for e in q], 'reja', X)
        if d2:                                                          # retrovisor de camara, rotulos
            P.box(S(6.07, 2.80, -.02), S(6.34, 2.98, .008), 'reja', .02); P.box(S(6.09, 2.82, 0), S(6.28, 2.96, .075), 'morado', .03); P.box(S(6.080, 2.84, .02), S(6.092, 2.94, .068), 'negro', .003)
            i_ = '_i' if s > 0 else '_d'
            for k, (d, z) in tex.FONDO.items(): pega(P, k+i_, lambda a, b: S(d+a, z+b, .002), s, 7 if k == 'avlo' else 3)
        else: pega(P, 'avlo_i' if s > 0 else 'avlo_d', lambda a, b: S(10.98+a, 2.335+b, .012), s)
        # ---- faldon entre bogies, piezas bajas y remate trasero
        xb = lambda z: 1.470-max(0, .80-z)**2*.55; B = lambda d, z, o=0.: V((s*(xb(z)+o), Y(d), z)); piel = lambda q, col: (lamina(P, [B(*p) for p in q], '#uv', X, [tex.uv_franja(col, d*0+.5, z) for d, z in q]), lamina(P, [B(*p, -.03) for p in q], 'negro', (-s, 0, 0)) if d2 else None)
        ar = [(7.44, .93), (7.63, .82), (7.72, .74)]; piel([(7.44, .93), (14.22, .925), (13.99, .74), (7.72, .74), (7.63, .82)] if d2 else [(7.44, .93), (14.22, .925), (13.99, .74), (7.72, .74)], 'morado'); piel([(7.72, .74), (13.99, .74), (13.64, .44), (7.50, .44), (7.70, .56)], 'faldon'); piel([(18.03, .90), (18.0, .72), (FT, .72), (FT, .90)], 'morado'); piel([(18.0, .72), (17.76, .50), (FT, .50), (FT, .72)], 'faldon')
        if d2:
            for d in (9.55, 11.6, 12.7):
                for z0, z1 in ((.45, .925),): lamina(P, [B(d-.004, z0, .0015), B(d+.004, z0, .0015), B(d+.004, z1, .0015), B(d-.004, z1, .0015)], 'negro', X)
                for z in (.52, .66): P.bolt(B(d+.05, z, .001), X, .012, 'aro'); P.bolt(B(d-.05, z, .001), X, .012, 'aro')
            for d in (8.62, 8.86): P.box(B(d, .76, -.01), B(d+.11, .84, .004), 'verde', 0)
        lamina(P, [B(7.50, .44), B(13.64, .44), (s*1.28, Y(13.5), .28), (s*1.28, Y(7.65), .28)], 'faldon', (s, 0, -.6)); lamina(P, [B(17.76, .50), B(FT, .50), (s*1.30, Y(FT), .36), (s*1.30, Y(17.9), .36)], 'faldon', (s, 0, -.6))
    zz = [(xf, zf)]+[(cx[j], cz[j]) for j in range(kf+1, len(vc))]
    lamina(P, [(-xf, Y(F0), ZPA), (xf, Y(F0), ZPA), (xf, Y(F1), ZPA), (-xf, Y(F1), ZPA)], 'chapa', (0, 0, 1))
    for d, o in ((F0, 1), (F1, -1)): lamina(P, [(-xf, Y(d), ZPA), (xf, Y(d), ZPA)]+[(a, Y(d), z) for a, z in zz]+[(-a, Y(d), z) for a, z in zz[-2::-1]], 'carena', (0, o, 0))
    if not d2: [lamina(P, [(s*xf, Y(F0), zf), (s*xf, Y(F1), zf), (s*xf, Y(F1), ZPA), (s*xf, Y(F0), ZPA)], 'carena', (-s, 0, 0)) for s in (1, -1)]
    pf = [(1.42, .50), (1.445, .72)]+[(max(x-.03*min(1, x*4), 0), z-.012) for x, z in zip(cx, cz)]; lamina(P, [(x, Y(FT), z) for x, z in pf]+[(-x, Y(FT), z) for x, z in pf[-2::-1]], 'visor', (0, 1, 0)); fuelle(P, Y(FT), Y(LM), [(1.30, .98), (1.34, 1.1), (1.34, 2.9), (1.24, 3.25), (1.0, 3.45), (.6, 3.55), (0, 3.60)])
    if d2:                                                              # techo: antenas, registros, aisladores y cables
        P.lathe((0, Y(6.55), 3.775), (0, 0, 1), [(.16, 0), (.15, .05), (.09, .12), (.05, .17), (0, .18)], 16, 'carena'); P.cyl((.42, Y(7.9), 3.75), (.42, Y(7.9), 3.93), .06, 12, 'blanco', r2=.035); P.box((.34, Y(7.80), 3.74), (.50, Y(8.0), 3.79), 'blanco', .01); P.box((-.62, Y(7.0), 3.735), (-.30, Y(7.5), 3.80), 'carena', .02)
        for y in (12.45, 13.25, 16.05): [r269.aislador(P, a, Y(y), .20, .07, ZPA, 4) for a in (-.66, .66)]
        P.tube([(.66, Y(12.45), ZPA+.21), (.70, Y(12.85), ZPA+.25), (.66, Y(13.25), ZPA+.21), (.68, Y(16.05), ZPA+.21)], .018, 7, 'cable', bend=.1); P.tube([(-.66, Y(12.45), ZPA+.21), (-.66, Y(16.05), ZPA+.21)], .016, 7, 'oxido'); P.box((-.30, Y(12.5), ZPA), (.30, Y(13.2), ZPA+.17), 'cofre', .02)
        for y in (17.0, 18.1): P.box((-.55, Y(y), 3.74), (.55, Y(y)+.95, 3.80), 'carena', .015)
        r269.aislador(P, .18, Y(18.95), .12, .06, 3.77, 3); P.tube([(.18, Y(16.5), ZPA+.30), (.18, Y(16.8), 3.92), (.18, Y(18.95), 3.90), (.18, Y(LM)-.004, 3.90)], .028, 8, 'cable', bend=.10)
    for a, b in ((3.5, 7.44), (14.22, FT)): lamina(P, [(-1.45, Y(a), ZB+.02), (1.45, Y(a), ZB+.02), (1.45, Y(b), ZB+.02), (-1.45, Y(b), ZB+.02)], 'negro', (0, 0, -1))
    lamina(P, [(-1.28, Y(7.65), .28), (1.28, Y(7.65), .28), (1.28, Y(13.5), .28), (-1.28, Y(13.5), .28)], 'faldon', (0, 0, -1)); lamina(P, [(-1.30, Y(17.9), .36), (1.30, Y(17.9), .36), (1.30, Y(FT), .36), (-1.30, Y(FT), .36)], 'faldon', (0, 0, -1))
    for a, b, c, o, z0 in ((7.44, 7.72, 7.65, -1, .28), (14.22, 13.99, 13.5, 1, .28), (18.03, 18.0, 17.9, -1, .36)): lamina(P, [(-1.44, Y(a), ZB+.02), (1.44, Y(a), ZB+.02), (1.43, Y(b), .72), (1.28, Y(c), z0), (-1.28, Y(c), z0), (-1.43, Y(b), .72)], 'negro', (0, o, 0))
    if d2: P.box((-.12, Y(19.0), .55), (.12, Y(FT+.10), .80), 'negro', .02); [P.box((s*.7-.08, Y(FT), .62), (s*.7+.08, Y(FT+.12), .74), 'cofre', .02) for s in (1, -1)]

# ================= REMOLQUES =================
UC = lambda t: (lambda d, z: tex.uv_coche(6.6-abs(6.6-abs(d-LT[t]*.47)), z))
def costado(C, G, P, t, s):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Lg = LT[t]; Y = lambda d: d-E1[t]; X = (s, 0, 0); S = lambda d, z, o=0.: V((s*(xr(z, d, t)+o), Y(d), z)); nr = (6, 3, 1)[lv]; hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .17 if d2 else 0, nr); con = t in PUE; ini, fin = (.10 if t == 'E' else FU), Lg-FU; der, up = (0, s, 0), (0, 0, 1); uc = UC(t)
    base = [(ini, .60), (fin, .60)] if t != 'E' else [(ini, .60), (1.72, .60), (1.90, .82), (3.02, .82), (3.22, .60), (fin, .60)]; n = (13, 6, 2)[lv]; x0 = [(ini+(fin-ini)*k/n, ZL) for k in range(n, -1, -1)]; ext = base+x0
    zo, tg = [], []
    for c, *p in sorted(librea.ARCOS[t, s], key=lambda a: a[0] != 'lila'):
        b = librea.banda(p, (.16, .40, 1.1)[lv]); zo.append(b); tg.append(c)
    for q in VEN[t]: zo.append(np.array(hv(q))); tg.append('luna' if d2 else 'vidrio')
    if con: c = PUE[t]; hp = rr((c-HOJA, ZU), (c+HOJA, ZD), .10 if d2 else 0, nr) if d2 else [(c-HOJA, ZU), (c+HOJA, ZU), (c+HOJA, ZD), (c-HOJA, ZD)]; zo.append(np.array(hp)); tg.append('puerta' if d2 else 'naranja')
    if con and not d2: zo.append(np.array([(c-.17, 1.40), (c+.17, 1.40), (c+.17, 2.10), (c-.17, 2.10)])); tg.append('vidrio')
    zz = {0: (.72, .85, 1.05, 1.35, 1.70, 2.05, 2.35, 2.55, 2.72, 2.86, 2.95), 1: (.80, 1.20, 1.70, 2.30, 2.65, 2.88), 2: (1.2, 2.3, 2.75)}[lv]; xs = np.linspace(ini, fin, (20, 9, 3)[lv]); pts = [(x, z) for x in xs[1:-1] for z in zz]
    if t == 'E' and d2: pts += [(x, z) for x in (.35, .7, 1.1, 1.6, 2.1) for z in zz]
    q, f, tag = morro.malla(ext, zo, pts, [[(ini, z), (fin, z)] for z in zz]); g = lambda z: V((s, 0, -float(_xr.derivative()(np.clip(z, .62, 3.0))))).normalized()
    for tr in f:                                                        # cada cara toma el color del arco en que cae
        a = [tuple(q[i]) for i in tr]; k = tg[tag_] if (tag_ := tag[np.nonzero((f == tr).all(1))[0][0]]) >= 0 else ''
        if k == 'puerta' or k == 'luna':
            if k == 'luna': lamina(G, [S(*p, -.004) for p in a], '$cristal', X)
            continue
        uv = uc if not k else (lambda d, z: tex.sw('vidrio')) if k == 'vidrio' else (lambda d, z, k=k: tex.uv_franja(k, .5, z)); C.cara([S(*p) for p in a], [g(p[1]) for p in a], [uv(*p) for p in a])
    for v in VEN[t] if d2 else (): marco(P, hv(v), S, -.030, .012, -.03, .003, 'goma')
    canto(P, [S(*p) for p in base], s*.10, 'negro', (0, 0, -1)); W_ = 'negro'
    ln = lambda pts, e=.005: [lamina(P, [S(a[0]+n_[0], a[1]+n_[1], .0012), S(b[0]+n_[0], b[1]+n_[1], .0012), S(b[0]-n_[0], b[1]-n_[1], .0012), S(a[0]-n_[0], a[1]-n_[1], .0012)], W_, X) for a, b in zip(pts, pts[1:]) for n_ in ((lambda dx, dz, L: (-dz/L*e/2, dx/L*e/2))(b[0]-a[0], b[1]-a[1], math.dist(a, b)),)]
    if con and d2:                                                      # marco de goma, estribo, vierteaguas y rotulos de la puerta
        c = PUE[t]; e = 1 if c < Lg/2 else -1; D = lambda a: c-e*a; canto(P, [S(*p) for p in hp]+[S(*hp[0])], s*.12, 'goma', (0, 0, 0)) if False else None; marco(P, hp, S, -.004, .042, -.11, .010, 'goma'); P.box(S(c-HOJA-.02, .555, -.16), S(c+HOJA+.02, ZU-.012, .055), 'acero', .008); P.box((s*1.10, Y(c-HOJA), .60), (s*1.44, Y(c+HOJA), ZS), 'suelo', 0)
        z = 2.90; P.viga(S(c-.75, z, .004), S(c+.75, z, .004), .030, .035, V((s*.8, 0, .5)), 'morado', 0)
        rotulo(P, 'cerr', S(D(.84), 1.32, .002), der, up, X); P.cyl(S(D(.88), 2.70, -.01), S(D(.88), 2.70, .006), .050, 16, 'aro'); P.cyl(S(D(.86), 1.52, -.01), S(D(.86), 1.52, .008), .034, 14, 'visor'); P.cyl(S(D(.86), 1.52, 0), S(D(.86), 1.52, .011), .020, 12, 'verde'); P.box(S(D(1.19), 1.475, -.01), S(D(1.27), 1.50, .003), 'verde', 0)
        for z in (1.02, 1.24): P.box(S(D(1.12), z, -.01), S(D(1.34), z+.055, .007), 'acero', .012); [P.bolt(S(D(1.16+.07*k), z+.028, .006), X, .015, 'aro') for k in range(3)]
        ln([(D(.84), .62), (D(.84), .80), (D(.90), .885), (D(1.42), .90)]); [P.bolt(S(D(a), z, .001), X, .011, 'aro') for a, z in ((.86, .68), (.88, .85), (1.08, .885), (1.36, .89))]
    # ---- registro con bisagras del testero opuesto, rotulos y gatos
    if d2:
        e2 = 1 if con and PUE[t] > Lg/2 else -1; b0 = 0 if e2 > 0 else Lg; D = lambda a: b0+e2*a; ln([(D(.60), .62), (D(.60), 2.93)], .007); ln([(D(.18), 2.72), (D(.60), 2.72)]); ln([(D(.18), .86), (D(.60), .86)])
        for z in (1.30, 2.02): P.box(S(D(.53), z, -.01), S(D(.605), z+.13, .006), 'aro', .003); P.cyl(S(D(.61), z, .006), S(D(.61), z+.13, .006), .010, 8, 'acero')
        for a, z in ((.38, 2.66), (.38, .92), (.38, 1.76), (.30, .79), (.50, .79), (.32, 2.80), (.50, 2.80)): P.bolt(S(D(a), z, .001), X, .014, 'gris')
        [pega(P, f'{k}_{t}_{"i" if s > 0 else "d"}', lambda a, b: S(d_+a, z_+b, .002), s, 5 if k in ('wifi', 'cero2') else 2) for k, (d_, z_) in tex.placas(t).items()]; [rotulo(P, 'gato', V((s*1.4485, Y(d), .52)), der, V((s*.35, 0, 1)), V((s, 0, -.35))) for d in (D(1.0), D(Lg-(4.0 if t == 'E' else 3.0)))]
        for v in VEN[t][:1]+VEN[t][-2:-1]: P.box(S(v[0]+.75, v[3]+.10, -.01), S(v[0]+.79, v[3]+.16, .002), 'piloto', 0)
    if t == 'E' and d2:                                                 # panel tecnico junto a la motriz: rejillas, tapas y registro
        ln([p for p in rr((.42, 1.36), (1.62, 2.62), .06, nr)]+[rr((.42, 1.36), (1.62, 2.62), .06, nr)[0]]); ln([(1.42, .84), (1.42, 1.22), (1.50, 1.28), (3.20, 1.28), (3.28, 1.22), (3.28, .64)]); ln([(.42, .95), (.42, 1.22), (.92, 1.22), (.92, .95), (.42, .95)])
        for z0, z1 in ((2.10, 2.40), (1.56, 1.82)):
            q = [(.70, z0), (1.30, z0), (1.30, z1), (.70, z1)]; lamina(P, [S(*p, .002) for p in q], 'lama', X); marco(P, q, S, -.02, .012, 0, .010, 'reja')
            for k in range(13 if d1 else 6): d = .73+.54*(k+.5)/(13 if d1 else 6); P.box(S(d-.008, z0+.03, 0), S(d+.008, z1-.03, .009), 'reja', 0)
        for a, z in ((.62, 2.50), (1.40, 2.50), (.62, 1.96), (1.40, 1.96)): P.box(S(a-.06, z-.025, -.01), S(a+.06, z+.025, .003), 'negro', 0)
        for a in np.arange(1.6, 3.3, .33): P.bolt(S(a, 1.25, .001), X, .012, 'gris')
        P.cyl(S(.67, 1.12, -.01), S(.67, 1.12, .004), .022, 12, 'amarillo')
    # ---- faldon oscuro bajo la caja
    TR = [(ini, fin)] if t != 'E' else [(ini, 1.72), (3.22, fin)]
    for a, b in TR:
        a2, b2 = a+(.45 if a < .3 and t != 'E' else .05), b-(.45 if b > Lg-.3 else .05); lamina(P, [S(a, .60, -.01), S(b, .60, -.01), (s*1.44, Y(b2), .56), (s*1.44, Y(a2), .56)], 'negro', (s*.2, 0, -1)); lamina(P, [(s*1.47, Y(a2), .57), (s*1.47, Y(b2), .57), (s*1.36, Y(b2-.1), .24), (s*1.36, Y(a2+.1), .24)], 'faldon', (s, 0, -.35))
def caja_r(C, G, P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; Lg = LT[t]; Y = lambda d: d-E1[t]; ext = t == 'E'; ini, fin = (.10 if ext else FU), Lg-FU; K = CIMA if lv == 0 else [CIMA[i] for i in ((0, 1, 3, 5, 7) if lv == 1 else (0, 3, 7))]; kx = lambda d: xr(3.02, d, t)/1.405
    de = [0.]; [de.append(de[-1]+math.dist(a, b)) for a, b in zip(K[::-1], K[::-1][1:])]; de = de[::-1]; ds = [ini, .5, 1.1, 1.7, 2.4, fin] if ext and d2 else [ini, 2.4, fin] if ext else [ini, Lg/2, fin]
    for s in (1, -1):
        costado(C, G, P, t, s); rejilla(C, [[(s*x*kx(d), Y(d), z) for x, z in K] for d in ds], lambda i, j, p: tex.uv_techo(6.6-abs(6.6-abs(p[1]+E1[t]-Lg*.47)), de[j]))
        if d2: a, b = Lg*.22, Lg*.70; P.prism([(1.43, 2.965), (1.445, 2.985), (1.40, 3.055), (1.375, 3.05)], 'y', Y(a), Y(b), 'techo', 0) if s > 0 else P.prism([(-1.43, 2.965), (-1.445, 2.985), (-1.40, 3.055), (-1.375, 3.05)], 'y', Y(a), Y(b), 'techo', 0)
    # ---- fondo, mamparas de los rodales y testeros
    for a, b in ([(ini+.45, fin-.45)] if not ext else [(ini+.05, 1.67), (3.27, fin-.45)]):
        lamina(P, [(-1.36, Y(a+.1), .24), (1.36, Y(a+.1), .24), (1.36, Y(b-.1), .24), (-1.36, Y(b-.1), .24)], 'faldon', (0, 0, -1))
        for d, e, o in ((a, a+.1, -1), (b, b-.1, 1)): lamina(P, [(-1.47, Y(d), .57), (1.47, Y(d), .57), (1.36, Y(e), .24), (-1.36, Y(e), .24)], 'negro', (0, o, -.3))
    for a, b in ((ini, ini+.45), (fin-.45, fin)) if not ext else ((1.6, 3.35), (fin-.45, fin)): lamina(P, [(-1.46, Y(a), .84), (1.46, Y(a), .84), (1.46, Y(b), .84), (-1.46, Y(b), .84)], 'negro', (0, 0, -1)); [lamina(P, [(s*.42, Y(a), .30), (s*.42, Y(b), .30), (s*.42, Y(b), .84), (s*.42, Y(a), .84)], 'negro', (s, 0, 0)) for s in (1, -1)]
    todo = lambda q: q+[(-a, z) for a, z in q[-2::-1]]; mf = [(1.05, .95), (1.05, 2.75), (.97, 3.0), (.75, 3.12), (0, 3.17)]
    for e, d in ((-1, ini), (1, fin)):
        kk = kx(d); pf = [(x*kk if e < 0 else x, z) for x, z in PERF[:-1]]+[(x*kk if e < 0 else x, z) for x, z in K]; lamina(P, [(a, Y(d), z) for a, z in todo(pf)], 'visor', (0, e, 0))
        if ext and e < 0: fuelle(P, Y(ini), Y(0), [(1.30, .98), (1.34, 1.1), (1.34, 2.9), (1.24, 3.25), (1.0, 3.45), (.6, 3.55), (0, 3.60)]); continue
        fuelle(P, Y(d), Y(d+e*FU), mf)
        if d2:
            for z in (.72, 2.62): P.cyl((-1.20, Y(d+e*FU*.55), z), (1.20, Y(d+e*FU*.55), z), .045, 10, 'cofre') if z < 1 else [P.cyl((s*1.05, Y(d+e*.02), z), (s*1.40, Y(d+e*.02), z), .05, 10, 'cofre') for s in (1, -1)]
            for s in (1, -1): P.box((s*1.36, min(Y(d), Y(d+e*.05)), 1.05), (s*1.47, max(Y(d), Y(d+e*.05)), 2.7), 'goma', .01)
    # ---- techo: carenas, linea de alta tension y, en el extremo, el carenado que sube al techo de la motriz
    f0 = 5.5 if ext else .95; ZH = ALTO_R; a = Lg*.72 if not ext else Lg*.70
    q = [(-.62, 3.36), (-.52, 3.50), (-.40, 3.545), (.40, 3.545), (.52, 3.50), (.62, 3.36)]; R = [[V((x*k, Y(y), 3.36+(z-3.36)*k2)) for x, z in q] for y, k, k2 in ((a, .92, .12), (a+.18, 1, .85), (a+.35, 1, 1), (a+1.75, 1, 1), (a+1.95, 1, .85), (a+2.15, .92, .12))]; P.loft(R if d2 else [R[0], R[2], R[3], R[5]], 'techo', close=False)
    if d2:
        P.tube([(0, Y(f0), ZH+.03), (0, Y(a-.1), ZH+.03)], .022, 7, 'cable'); P.tube([(0, Y(a+2.2), ZH+.03), (0, Y(Lg-.8), ZH+.03)], .022, 7, 'cable'); [P.box((x-.018, Y(f0+.2), 3.39), (x+.018, Y(a-.2), ZH+.012), 'gris', 0) for x in (-.36, .36)]
        for e, d in ((1, Lg),)+(() if ext else ((-1, 0.),)):
            q = lambda a: Y(d-e*a); P.box((-.14, min(q(.45), q(.85)), 3.40), (.14, max(q(.45), q(.85)), ZH+.05), 'gris', .01); [r269.aislador(P, x, q(.62), .15, .055, ZH+.04, 3) for x in (-.07, .07)]
            for x in (-.07, .07): P.tube([(x, q(.62), ZH+.18), (x*1.3, q(.42), ZH+.27), (x*1.6, q(.16), ZH+.19), (x*1.6, q(.004), ZH+.17)], .026, 8, 'aislador' if x > 0 else 'cable', bend=.10)
    if not ext: return
    H = [(1.36, 3.05), (1.31, 3.20), (1.24, 3.38), (1.12, 3.53), (.94, 3.62), (.65, 3.69), (.35, 3.725), (0, 3.735)] if d2 else [(1.36, 3.05), (1.24, 3.38), (.94, 3.62), (0, 3.735)]; zr = lambda x: float(np.interp(abs(x), [q[0] for q in CIMA][::-1], [q[1] for q in CIMA][::-1])); G_ = []
    for d in ([.02, .05, .5, 1.4, 2.4, 3.2, 3.8, 4.3, 4.7, 5.0, 5.2, 5.32] if lv == 0 else [.02, .6, 2.4, 3.6, 4.5, 5.0, 5.32] if d2 else [.02, 2.6, 4.2, 5.32]):
        k = max(0., (d-2.0)/3.32); f = 1-k*k*(3-2*k); ce = .02 if d < .03 and d2 else 0; G_.append([(max(0, x-ce)*(1-.10*k*k), Y(d), zr(x)+.004+(z-ce-zr(x))*f if k < 1 else zr(x)-.012) for x, z in H])
    G_ = np.array(G_)
    for s in (1, -1): rejilla(C, G_*[s, 1, 1], lambda i, j, p: tex.sw('carena'))
    q = [tuple(p) for p in G_[0]]; lamina(P, q+[(-x, y, z) for x, y, z in q[-2::-1]], 'visor', (0, -1, 0))
    if d2: [P.bolt(V((s*1.275, Y(d), 3.30)), V((s*.93, 0, .36)), .022, 'gris') for s in (1, -1) for d in (.35, .95, 1.55, 2.1)]
def puertas(P, t, s):
    """hoja encajable del costado s: sale y corre hacia el centro del coche"""
    lv = P.lv; c = PUE[t]; S = lambda d, z, o=0.: V((s*(xr(z)-.003+o), d-E1[t], z)); X = (s, 0, 0); nr = (6, 3, 1)[lv]; e = rr((c-HOJA+.006, ZU+.004), (c+HOJA-.006, ZD-.006), .095, nr); w = rr((c-.155, 1.36), (c+.155, 2.06), .10, nr); zz = (.85, 1.35, 1.70, 2.05, 2.35, 2.62) if lv == 0 else (1.2, 1.7, 2.3); A, B = c-HOJA+.006, c+HOJA-.006
    q, f, tag = morro.malla(e, [w], [], [[(A, z), (B, z)] for z in zz])
    for tr, k in zip(f, tag):
        a = [tuple(q[i]) for i in tr]
        if k >= 0: lamina(P, [S(*p, -.004) for p in a], '$cristal', X); continue
        lamina(P, [S(*p) for p in a], '#uv', X, [tex.uv_franja('naranja', .5, z) for _, z in a]); lamina(P, [S(*p, -.05) for p in a], 'forro', (-s, 0, 0))
    a = [S(*p) for p in e]; b = [S(*p, -.05) for p in e]; m = sum(a, V())/len(a); [lamina(P, [a[i-1], a[i], b[i], b[i-1]], 'goma', a[i]-m) for i in range(len(a))]
    marco(P, w, S, -.030, .010, -.03, .004, 'goma'); der, up = (0, s, 0), (0, 0, 1); n = V((s, 0, .13)); rotulo(P, 'panel', S(c, 2.36, .003), der, V((-s*.11, 0, 1)), n); rotulo(P, 'pega', S(c+s*.075, 1.68, .001), der, up, X)
    for d, z in ((c-s*.36, 1.36),): P.cyl(S(d, z, -.01), S(d, z, .005), .022, 12, 'acero')
    P.box(S(c+s*.33-.012, 1.26, -.01), S(c+s*.33+.012, 1.42, .002), 'negro', 0)
FILAS = {'E': (3.75, 15.05, 11), 'TA': (2.75, 12.55, 10), 'A': (.60, 6.80, 6), 'C': (.60, 10.40, 10)}; FILAS['TB'] = FILAS['TC'] = FILAS['TA']
def interior(P, t):
    lv = P.lv; d1 = lv == 0; Lg = LT[t]; Y = lambda d: d-E1[t]; a, b = (3.42 if t == 'E' else .26), Lg-.26; hv = lambda q: rr((q[0], q[2]), (q[1], q[3]), .15, (3, 1)[lv]); x = 1.47; zs = ZS+(.38 if t == 'C' else 0); c = PUE.get(t); u, v_, n = FILAS[t]
    for s in (1, -1):
        S = lambda d, z: V((s*x, Y(d), z)); pu = [(c-HOJA, ZS), (c-HOJA, ZD-.05), (c+HOJA, ZD-.05), (c+HOJA, ZS)] if c else []; panel(P, [(a, ZS)]+pu+[(b, ZS), (b, 2.80), (a, 2.80)], [hv(q) for q in VEN[t]], S, 'interior', (-s, 0, 0)); lamina(P, [S(a, 2.80), S(b, 2.80), (s*1.10, Y(b), ZC), (s*1.10, Y(a), ZC)], 'interior', (-s, 0, -1))
        if d1: P.box((s*.98, Y(u), 2.62), (s*1.44, Y(v_), 2.65), 'forro', 0)
    lamina(P, [(-x, Y(a), ZS), (x, Y(a), ZS), (x, Y(b), ZS), (-x, Y(b), ZS)], 'suelo', (0, 0, 1)); lamina(P, [(-1.10, Y(a), ZC), (1.10, Y(a), ZC), (1.10, Y(b), ZC), (-1.10, Y(b), ZC)], 'interior', (0, 0, -1))
    if zs > ZS: P.box((-x, Y(u-.1), ZS), (x, Y(v_+.1), zs), 'suelo', 0)
    def mampara(d, x0=-.06, x1=.53, col='interior'): P.box((-1.46, Y(d)-.02, ZS), (x0, Y(d)+.02, 2.80), col, 0); P.box((x1, Y(d)-.02, ZS), (1.46, Y(d)+.02, 2.80), col, 0); P.box((-1.08, Y(d)-.02, 2.80), (1.08, Y(d)+.02, ZC), col, 0)
    for d in (a+.02, b-.02): mampara(d, 0, .001)
    if u-a > .5: mampara(u-.12)
    if b-v_ > .5: mampara(v_+.12)
    p = (v_-u)/n; Xs = (-1.24, -.76, -.28, .76, 1.24); e = -1 if t in ('A', 'C') else 1; e = 1          # tres y dos plazas, todas hacia el extremo 1
    for i in range(n):
        y = Y(u+(i+.5)*p); quita = 1 if (t.startswith('T') and i == 0) or (t == 'C' and i == n-1) else 0
        for q_ in (Xs[quita:] if d1 else ((-.76, .66), (1.0, .43))):
            q_, h = (q_, .218) if d1 else q_; k = 'asiento'; P.box((q_-h, y-.22, zs+.32), (q_+h, y+.22, zs+.45), 'asiento1', .03 if d1 else 0); P.box((q_-h, y+.17, zs+.40), (q_+h, y+.28, zs+1.12), k, .03 if d1 else 0)
            if d1: P.box((q_-h*.75, y+.155, zs+.90), (q_+h*.75, y+.18, zs+1.09), 'cabecero', 0); P.box((q_-h*.8, y-.10, zs), (q_+h*.8, y+.10, zs+.33), 'mesa', 0)
    if t == 'A':                                                        # modulo accesible: dos plazas de silla de ruedas y aseo grande
        mampara(8.35, -.10, .75, 'madera'); P.box((-1.46, Y(8.37), ZS), (-.02, Y(10.7), 2.80), 'madera', 0); P.box((.98, Y(8.6), ZS), (1.46, Y(10.3), 1.55), 'forro', .02)
        for q_ in (-1.0, 1.05): P.box((q_-.30, Y(7.95), ZS+.70), (q_+.30, Y(8.30), ZS+.74), 'mesa', .01)

# ================= BOGIES Y RODALES (origen en el pivote, a la altura de los ejes) =================
def bogie(P):
    """bogie motor de 2,80 m de empate: dos muelles por caja, amortiguadores verticales y dos amortiguadores de lazo a la vista"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B, A = 'bastidor', 'amort'; h = EMP/2
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-2.02, .84), (-1.95, .74), (-.82, .74), (-.52, .44), (.52, .44), (.82, .74), (1.95, .74), (2.02, .84), (1.90, .92), (-1.90, .92)] if d2 else [(-2.0, .74), (-.6, .44), (.6, .44), (2.0, .74), (1.9, .92), (-1.9, .92)], 'x', s*.98, s*1.14, B, .012 if d1 else 0)
        for y in (-h, h):
            e = 1 if y > 0 else -1; P.prism([(y-.62, .42), (y-.24, .35), (y+.24, .35), (y+.62, .42), (y+.62, .49), (y+.22, .62), (y-.22, .62), (y-.62, .49)], 'x', s*1.0, s*1.15, 'hierro', .010 if d1 else 0)
            P.box((s*1.0, y-.17, RR-.15), (s*1.22, y+.17, RR+.15), B, .03); P.lathe((s*1.21, y, RR), X, [(.140, 0), (.140, .045), (.12, .06), (.07, .062), (0, .065)], 20, 'oxido')
            if d1: [P.bolt((s*1.268, y+.105*cos(a*pi/3), RR+.105*sin(a*pi/3)), X, .012, 'acero') for a in range(6)]
            for k in (-.40, .40):                                       # suspension primaria
                q = lambda z: V((s*1.07, y+k, z)); P.cyl(q(.48), q(.505), .13, 14, B)
                if d1: P.coil(q(.505), q(.735), .100, .020, 3.6, 'muelle', seg=10, n=5); P.cyl(q(.505), q(.73), .055, 9, 'negro')
                else: P.cyl(q(.505), q(.735), .115, 10, 'muelle')
                if d2: z = lambda a: V((s*1.26, y+k*.66, a)); P.cyl(z(.42), z(.68), .046, 10, A); P.cyl(z(.68), z(.84), .028, 8, 'acero'); P.box((s*1.10, y+k*.66-.05, .82), (s*1.31, y+k*.66+.05, .88), A, .01); P.box((s*1.10, y+k*.66-.05, .38), (s*1.31, y+k*.66+.05, .43), A, .01)
            if d2: P.tube([(s*1.18, y+e*.60, .42), (s*1.18, y+e*.78, .36), (s*.95, y+e*.80, .22)], .030, 7, 'hierro'); P.box((s*.74, y+e*.68, .14), (s*.90, y+e*.86, .30), 'hierro', .01)
        for y in (-.30, .30):                                           # suspension secundaria
            q = lambda z: V((s*1.02, y, z)); P.cyl(q(.60), q(.66), .19, 16, B)
            if d1: P.coil(q(.66), q(.90), .145, .028, 3.2, 'muelle', seg=12, n=6); P.cyl(q(.66), q(.90), .08, 10, 'negro')
            else: P.cyl(q(.66), q(.90), .165, 12, 'muelle')
        if d2:                                                          # amortiguadores de lazo hacia los dos lados del centro, y el inclinado
            for e in (1, -1):
                P.cyl((s*1.30, e*.10, .76), (s*1.30, e*.62, .76), .062, 14, A); P.cyl((s*1.30, e*.62, .76), (s*1.30, e*.86, .76), .034, 8, 'acero'); P.prism([(e*.80, .90), (e*1.02, .90), (e*.98, .66), (e*.84, .66)], 'x', s*1.27, s*1.33, 'balon', .008 if d1 else 0); P.box((s*1.14, e*.02-.05, .70), (s*1.35, e*.02+.05, .82), A, .01)
            P.cyl((s*1.30, -.10, .24), (s*1.30, .02, .58), .055, 12, A); P.cyl((s*1.30, .02, .58), (s*1.28, .07, .72), .030, 8, 'acero'); P.box((s*1.10, -.18, .18), (s*1.34, -.02, .26), A, .01); P.box((s*1.10, -.86, .24), (s*1.36, -.36, .30), 'balon', .01); P.box((s*1.34, -.86, .235), (s*1.375, -.36, .31), 'amarillo', 0)          # y estribo amarillo
            for y in (-h, h): e = 1 if y > 0 else -1; P.tube([(s*1.20, y-e*.05, RR+.12), (s*1.24, y-e*.45, .50), (s*1.20, y-e*.75, .62), (s*1.16, y-e*.82, .86)], .014, 5, 'cable', bend=.08); P.tube([(s*1.20, y+e*.10, RR+.10), (s*1.26, y+e*.52, .62), (s*1.18, y+e*.62, .84)], .011, 5, 'cable', bend=.08)
    P.box((-1.02, -.36, .50), (1.02, .36, .72), B, .02)
    for y in (-1.95, 1.95): P.box((-1.02, y-.05, .78), (1.02, y+.05, .90), B, .01)
    for e in (1, -1): P.box((-.55, min(e*.40, e*1.05), .42), (.42, max(e*.40, e*1.05), .84), 'negro', .05); P.cyl((.30, e*h, RR), (.62, e*h, RR), .27, 20, 'cofre', bev=.03 if d1 else 0)
def rodal(P):
    """rodal Talgo: dos ruedas independientes en un bastidor de portico, con los balones de la suspension entre los dos coches"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'
    P.prism([(-.17, .22), (.17, .22), (.13, .34), (-.13, .34)], 'x', -1.12, 1.12, B, .008 if d1 else 0)
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-.30, .36), (-.12, .22), (.12, .22), (.30, .36), (.24, .62), (.12, .82), (-.12, .82), (-.24, .62)], 'x', s*1.0, s*1.10, B, .010 if d1 else 0); P.lathe((s*1.10, 0, RT), X, [(.13, 0), (.13, .05), (.10, .07), (0, .075)], 18, 'hierro')
        P.box((s*.60, -.12, .30), (s*.70, .12, .62), B, .01)
        # ---- columna clara con su cartela y, encima, el balon de aire con dos abrazaderas
        P.prism([(1.06, .80), (1.40, .80), (1.40, 1.10), (1.30, 1.20), (1.22, 1.45), (1.40, 1.72), (1.40, 1.86), (1.14, 1.90), (1.06, 1.6)] if s > 0 else [(-a, z) for a, z in [(1.06, .80), (1.40, .80), (1.40, 1.10), (1.30, 1.20), (1.22, 1.45), (1.40, 1.72), (1.40, 1.86), (1.14, 1.90), (1.06, 1.6)]], 'y', -.05, .05, 'balon', .008 if d1 else 0)
        P.lathe((s*1.27, 0, 1.86), (0, 0, 1), [(.05, 0), (.10, .02), (.135, .08), (.14, .16), (.14, .58), (.135, .66), (.10, .71), (.04, .73), (.04, .80), (0, .80)] if d2 else [(.10, 0), (.14, .1), (.14, .62), (0, .73)], 20 if d1 else 12, 'balon')
        if d2:
            for z in (2.02, 2.42): P.lathe((s*1.27, 0, z), (0, 0, 1), [(.139, 0), (.144, .003), (.144, .037), (.139, .04)], 20, 'aro', False)
            P.box((s*1.10, -.13, 1.00), (s*1.43, .13, 1.13), 'cofre', .015); P.box((s*1.30, -.045, 1.04), (s*1.47, .045, 1.24), 'balon', .012); [P.bolt((s*1.43, y, 1.07), X, .022, 'aro') for y in (-.09, .09)]; P.cyl((s*1.44, -.08, 1.19), (s*1.44, .08, 1.19), .026, 10, 'aro')
            P.cyl((s*1.38, -.13, .66), (s*1.38, .13, .66), .038, 10, 'cofre'); P.box((s*1.10, -.09, .74), (s*1.36, .09, .82), B, .01)
            for y in (-.34, .34): P.box((s*.78, y-.07, .34), (s*.96, y+.07, .56), 'cofre', .015); P.cyl((s*1.14, y, .40), (s*1.24, y, .40), .05, 10, 'cofre')
            P.tube([(s*1.20, -.52, .46), (s*1.20, .52, .52)], .024, 7, 'hierro'); P.tube([(s*1.15, .10, RT+.12), (s*1.22, .28, .62), (s*1.18, .40, .76)], .010, 5, 'cable', bend=.05)
def eje(P, motor):
    if motor: r440.eje(P, 'M'); return
    r = RT; q = [(.09, .72), (.09, .92), (.15, .92), (.18, .885), (r-.17, .872), (r-.085, .90), (r-.025, .905), (r-.0025, .90), (r, .834), (r+.0035, .80), (r+.013, .782), (r+.0285, .772), (r+.0285, .757), (r+.015, .747), (r-.08, .747), (r-.12, .765), (.20, .79), (.15, .72)]; i0, i1 = 7, 12
    if P.lv == 1: q = [(.09, .92), (.18, .885), (r-.17, .872), (r-.025, .905), (r-.0025, .90), (r+.0035, .80), (r+.0285, .765), (r-.08, .747), (.15, .72)]; i0, i1 = 4, 5
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(a, x*s) for a, x in q+q[:1]], 40, 'rueda', False); P.c[k+i0*n:k+i1*n] = ['pulido']*((i1-i0)*n); P.cyl((s*.715, 0, 0), (s*.755, 0, 0), .29, 26, 'disco'); P.cyl((s*.915, 0, 0), (s*.955, 0, 0), .29, 26, 'disco')
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (r-.0025, .90), (r+.003, .80), (r+.0285, .757), (0, .747)], 40, 'rueda', False)
        P.cyl((s*.66, 0, 0), (s*1.05, 0, 0), .075, 12, 'acero')

# ================= MONTAJE =================
TREN = [('M', 0), ('E', 0), ('TA', 0), ('TB', 0), ('TC', 0), ('A', 0), ('C', 0), ('TA', 1), ('TB', 1), ('TC', 1), ('TA', 1), ('TB', 1), ('E', 1), ('M', 1)]
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_106_'+t, 2); P = P3(lv); G = P3(lv); C = Casco(); caja_m(C, G, P) if t == 'M' else caja_r(C, G, P, t)
    if lv < 2 and t != 'M': interior(P, t)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array(C.uv, np.float32).ravel())
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); cj = bpy.data.objects.new('Caja', me); link(cj)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2 and t in PUE: e = 1 if PUE[t] < LT[t]/2 else -1; hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{2 if e > 0 else 1}', puertas, t, s), s, e) for s in (1, -1)]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1[t]), (2, E2[t])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    ejes = []; b0 = e0 = None; mo = t == 'M'; r_ = RR if mo else RT
    for i in BOG[t]:
        b = copia(f'Bogie_{i}', b0) if b0 else pieza(f'Bogie_{i}', bogie if mo else rodal, M=Matrix.Translation((0, 0, -r_))); b0 = b0 or b; b.location = (0, PIV[t][i-1], r_); b.parent = root
        for j, y in ((2*i-1, -EMP/2), (2*i, EMP/2)) if mo else ((i, 0.),): e = copia(f'Eje_{j}', e0) if e0 else pieza(f'Eje_{j}', eje, mo); e0 = e0 or e; e.parent = b; e.location = (0, y, 0); ejes.append(e)
    pan = []
    if t == 'M':                                                        # los de la 269, en el foso del techo y con los codos enfrentados
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i, yp in ((1, 10.62), (2, 14.78)):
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
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.085*sm((f-1)/14), k*CORRE*sm((f-10)/51), 0)) for f in range(1, 62, 2)])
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
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace('_440', '_106'), ns); ns['materiales']()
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
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_106_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:
                if not o.name.startswith('Renfe_106'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection; O = bpy.data.objects
    for lv in ('', '_LOD1', '_LOD2'):                                   # en el .blend aparece formado el tren; los coches repetidos son copias enlazadas
        y = 0; hecho = set()
        for n, (t, g) in enumerate(TREN):
            a, b = (E2[t], E1[t]) if g else (E1[t], E2[t]); y += a; r = O.get(f'Renfe_106_{t}{lv}')
            if r and t in hecho:
                cs = bpy.data.collections[f'{t}{lv or "_LOD0"}']; q = {}
                for o in [r, *r.children_recursive]: k = o.copy(); k.animation_data_clear(); k.name = f'C{n}.'+o.name; cs.objects.link(k); q[o] = k
                for o, k in q.items(): k.parent = q.get(o.parent)
                r = q[r]
            if r: r.location.y = y-E1['M']; r.rotation_euler.z = pi if g else 0; hecho.add(t)
            y += b
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_106.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
