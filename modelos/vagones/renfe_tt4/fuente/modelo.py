"""Tolva de carbon Renfe TT4 (Faoos): geometria en tres niveles de detalle, UV, oclusion, carga y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, bmesh, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
sys.path[:0] = [AQUI, os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente')]      # Part se comparte con la 252
import texturas as tex
import importlib.util
sp_ = importlib.util.spec_from_file_location('geometria', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/geometria.py')); geo = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(geo)
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z')

# ---- medidas de la ficha de Renfe
TOPES, PIVOTES, ALTO, BOCA_L, BOCA_A, DESC_A = 18.0, 12.96, 4.0, 11.56, 1.75, 2.30
# ---- medidas tomadas del plano o supuestas (ver README)
EMPATE, RR, ANCHO = 2.0, .46, 3.0
YB, L4, PEND = PIVOTES/2, BOCA_L/2, .632        # pendiente del testero de la tolva (m por m)
S1, S0, SX = 1.28, 1.04, 1.36                   # larguero: arriba, abajo, cara exterior

class P3(geo.Part):
    """Part con nivel de detalle: menos segmentos y sin chaflanes en LOD1 y LOD2."""
    def __init__(s, lv): super().__init__(); s.lv = lv; s.pr = []; s.ab = set(); s.npr = 0
    def sg(s, n): return max((8, 6, 4)[s.lv] if n >= 8 else (5, 4, 3)[s.lv], round(n*(1, .6, .34)[s.lv]))
    def add(s, vs, fs, col, uvs=None): super().add(vs, fs, col, uvs); s.pr += [s.npr]*len(fs); s.npr += 1
    def box(s, a, b, col, bev=.006, R=None): super().box(a, b, col, bev if s.lv == 0 else 0, R)
    def lathe(s, o, d, prof, n, col, caps=True, ph=0): super().lathe(o, d, prof, s.sg(n), col, caps, ph)
    def tube(s, pts, r, n, col, bend=0, seg=4, closed=False): super().tube(pts, r, s.sg(n), col, bend if s.lv < 2 else 0, max(1, seg-s.lv*2), closed)
    def viga(s, a, b, w, t, out, col, bev=.005):
        """barra rectangular de a a b; t = grueso en la direccion 'out', w = ancho"""
        a = V(a); b = V(b); d = (b-a); L = d.length; d.normalize(); o = V(out); o = (o-d*o.dot(d)).normalized(); u = d.cross(o)
        R = Matrix((u, d, o)).transposed(); c = (a+b)/2; h = V((w/2, L/2, t/2)); s.box(c-h, c+h, col, bev, R=R)
    def chapa(s, p00, p10, p11, p01, nu, nv, col, out, uvs=None):
        """panel plano subdividido, orientado hacia 'out'"""
        q = [V(p) for p in (p00, p10, p11, p01)]; k = (1, .5, .01)[s.lv]; nu = max(1, round(nu*k)); nv = max(1, round(nv*k)); g = lambda A, i, j: (A[0]*(1-i)+A[1]*i)*(1-j)+(A[3]*(1-i)+A[2]*i)*j
        vs = [g(q, i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; W = nu+1
        fs = [(j*W+i, j*W+i+1, (j+1)*W+i+1, (j+1)*W+i) for j in range(nv) for i in range(nu)]
        n = (q[2]-q[0]).cross(q[3]-q[1]); fl = n.dot(V(out)) < 0; fs = [f[:1]+f[:0:-1] for f in fs] if fl else fs
        U = None
        if uvs: vu = [g([V(t) for t in uvs], i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; U = [[tuple(vu[k_]) for k_ in f] for f in fs]
        s.ab.add(s.npr); s.add(vs, fs, col, U)

# ================= TOLVA =================
# secciones octogonales: z, semiancho, semilargo recto del costado, semilargo del testero
SEC = [(ALTO, BOCA_A/2, L4), (3.50, 1.42, 4.90), (3.27, 1.40, 4.84), (2.62, 1.34, 4.58), (1.95, 1.28, 4.33)]
Lt = lambda z: L4-(ALTO-z)*PEND
E = BOCA_A/2
BOCAS = [(-4.17, -2.45, -4.33, -2.07), (-1.93, -.23, -2.07, 0.), (.23, 1.93, 0., 2.07), (2.45, 4.17, 2.07, 4.33)]   # y abajo, y arriba
ZB = 1.0; T_ = .010
def tolva(P):
    for s in (1, -1):
        for (z1, w1, y1), (z0, w0, y0) in zip(SEC, SEC[1:]):
            nv = max(1, round((z1-z0)/.17)); l1, l0 = Lt(z1), Lt(z0)
            for col, d in (('@lado', 0), ('@int', T_)):
                sg = 1 if d == 0 else -1
                P.chapa((s*(w1-d), d-y1, z1), (s*(w1-d), y1-d, z1), (s*(w0-d), y0-d, z0), (s*(w0-d), d-y0, z0), 40, nv, col, (s*sg, 0, 0))
                for e in (1, -1):
                    P.chapa((s*(w1-d), e*(y1-d), z1), (s*(E-d), e*(l1-d), z1), (s*(E-d), e*(l0-d), z0), (s*(w0-d), e*(y0-d), z0), 3, nv, '@rojo' if d == 0 else col, (s*sg, e*sg, 0))
        for a, b, A, B in BOCAS:                                 # costados de las cuatro bocas
            for col, d in (('@lado', 0), ('@int', T_)): P.chapa((s*(1.28-d), A, 1.95), (s*(1.28-d), B, 1.95), (s*(DESC_A/2-d), b, ZB), (s*(DESC_A/2-d), a, ZB), 8, 5, col, (s if d == 0 else -s, 0, 0))
    for e in (1, -1):
        for (z1, *_), (z0, *_) in zip(SEC, SEC[1:]):
            nv = max(1, round((z1-z0)/.17))
            for col, d in (('@rojo', 0), ('@int', T_)):
                l1, l0 = Lt(z1)-d, Lt(z0)-d; P.chapa((-E, e*l1, z1), (E, e*l1, z1), (E, e*l0, z0), (-E, e*l0, z0), 8, nv, col, (0, e if d == 0 else -e, 0))
        l = Lt(1.95)                                             # cierre entre el testero estrecho y la boca ancha
        for s in (1, -1):
            for col, d in (('@rojo', 0), ('@int', T_)): P.chapa((s*(1.28-d), e*(4.33-d), 1.95), (s*(E-d), e*(l-d), 1.95), (s*(E-d), e*(4.17-d), ZB), (s*(DESC_A/2-d), e*(4.17-d), ZB), 2, 5, col, (s*(1 if d == 0 else -1), e*(1 if d == 0 else -1), 0))
        for col, d in (('@rojo', 0), ('@int', T_)): P.chapa((-E, e*(l-d), 1.95), (E, e*(l-d), 1.95), (E, e*(4.17-d), ZB), (-E, e*(4.17-d), ZB), 6, 5, col, (0, e if d == 0 else -e, 0))
    for i, (a, b, A, B) in enumerate(BOCAS):
        for y0, y1, e in ((A, a, -1), (B, b, 1)):                # lomos transversales entre bocas
            if (i == 0 and e < 0) or (i == 3 and e > 0): continue
            for col, d in (('@rojo', 0), ('@int', T_)): P.chapa((-1.28, y0-e*d, 1.95), (1.28, y0-e*d, 1.95), (DESC_A/2, y1-e*d, ZB), (-DESC_A/2, y1-e*d, ZB), 8, 5, col, (0, e if d == 0 else -e, -.5 if d == 0 else .5))
        # compuerta: chapa, marco y refuerzos
        P.box((-1.17, a-.02, ZB-.035), (1.17, b+.02, ZB-.004), '@rojo', .004); P.box((-1.12, a+.03, ZB-.003), (1.12, b-.03, ZB+.004), '@int', 0)
        if P.lv < 2:
            for y in np.linspace(a+.12, b-.12, 4 if P.lv == 0 else 2): P.box((-1.12, y-.02, ZB-.10), (1.12, y+.02, ZB-.033), '@rojo', .003)
            for x in (-1.0, 0, 1.0): P.box((x-.025, a+.02, ZB-.085), (x+.025, b-.02, ZB-.03), '@rojo', .003)
    # borde superior con vuelo
    z = ALTO
    for s in (1, -1): P.box((s*(E-.015), -L4-.02, z-.05), (s*(E+.085), L4+.02, z), '@rojo', .006)
    for e in (1, -1): P.box((-E-.085, e*(L4-.015), z-.052), (E+.085, e*(L4+.085), z-.001), '@rojo', .006)
    # refuerzos inclinados de la parte alta
    for s in (1, -1):
        n = V((s*.5, 0, .545)).normalized()
        for y in [i*1.07 for i in range(-4, 5)]: P.viga(V((s*(E+.02), y, 3.975))+n*.03, V((s*1.42, y, 3.50))+n*.03, .055, .06, n, '@rojo')
        # cordon superior: viga corrida y tramo achaflanado hasta el testero
        P.prism([(s*1.405, 3.27), (s*1.50, 3.27), (s*1.50, 3.46), (s*1.425, 3.505)], 'y', -4.90, 4.90, '@rojo', .004 if P.lv == 0 else 0)
        for e in (1, -1): P.viga((s*1.44, e*4.88, 3.385), (s*(E+.03), e*(Lt(3.38)+.03), 3.385), .22, .09, (s, e, 0), '@rojo')
        # viga inferior con tapa inclinada, por donde resbala el carbon caido
        P.prism([(s*1.285, 1.70), (s*1.42, 1.70), (s*1.42, 1.83), (s*1.292, 2.02)], 'y', -4.33, 4.33, '@rojo', .004 if P.lv == 0 else 0)
        # celosia
        C = 1.45; D = 1.335
        for e in (1, -1):
            for a, b in ((4.48, 6.50), (4.12, 2.27), (.20, 1.80)): P.viga((s*C, e*a, 3.28), (s*D, e*b, S1-.01), .135, .075, (s, 0, 0), '@rojo', .008)
            P.viga((s*C, e*4.33, 3.28), (s*D, e*4.33, S1-.01), .11, .07, (s, 0, 0), '@rojo', .008)
            P.viga((s*1.435, e*2.07, 3.28), (s*1.32, e*2.07, 1.98), .05, .06, (s, 0, 0), '@rojo')
        P.viga((s*1.435, 0, 3.28), (s*1.32, 0, 1.98), .05, .06, (s, 0, 0), '@rojo')
        for y, h in ((-2.07, .20), (0, .42), (2.07, .20)):       # caballetes en A
            for e in (1, -1): P.viga((s*1.36, y+e*.03, 1.76), (s*D, y+e*h, S1-.01), .09, .06, (s, 0, 0), '@rojo')
            if P.lv < 2: P.box((s*1.30, y-.10, 1.60), (s*1.375, y+.10, 1.76), '@rojo', .004)
        # nervios gruesos del testero
        for e in (1, -1):
            n = V((0, e, -PEND)).normalized()
            for x, w in ((.80, .12), (.30, .07)): P.viga(V((s*x, e*Lt(3.95), 3.95))+n*.045, V((s*x, e*Lt(1.62 if x > .5 else 2.9), 1.62 if x > .5 else 2.9))+n*.045, w, .09, n, '@rojo')
    for y in (-2.07, 0, 2.07): P.box((-.90, y-.04, 3.74), (.90, y+.04, 3.84), '@int', .006)      # tirantes

# ================= BASTIDOR =================
def bastidor(P):
    lv = P.lv; leja = lv == 2
    for s in (1, -1):
        P.chapa((s*SX, -8.26, S1), (s*SX, 8.26, S1), (s*SX, 8.26, S0), (s*SX, -8.26, S0), 60, 2, '@lado', (s, 0, 0))
        P.box((s*(SX-.014), -8.26, S0), (s*(SX-.001), 8.26, S1), '@rojo', 0)
        for z in () if leja else ((S0, S0+.018), (S1-.018, S1)): P.box((s*(SX-.10), -8.26, z[0]), (s*(SX+.004), 8.26, z[1]), '@rojo', .003)
        for y0, y1 in () if leja else ((-8.3, -4.35), (4.35, 8.3)): P.box((s*.17, y0, 1.0), (s*.25, y1, 1.26), '@sucio', 0)          # larguero central
    for y in () if leja else (-7.5, -4.45, -2.07, 0, 2.07, 4.45, 7.5): P.box((-SX+.02, y-.05, 1.06 if abs(y) > 4.4 else .93), (SX-.02, y+.05, 1.25 if abs(y) > 4.4 else 1.0), '@sucio', .004)
    for y in (-YB, YB): P.box((-SX+.02, y-.24, 1.0), (SX-.02, y+.24, 1.265), '@sucio', .01); P.cyl((0, y, .84), (0, y, 1.02), .19, 14, '@sucio')
    # apoyos y levas de cierre de las bocas
    for s in (1, -1):
        for y in (-2.07, 0, 2.07):
            P.prism([(y-.17, S0), (y+.17, S0), (y+.06, .80), (y+.09, .60), (y-.09, .60), (y-.06, .80)] if lv == 0 else [(y-.17, S0), (y+.17, S0), (y+.08, .60), (y-.08, .60)], 'x', s*1.20, s*1.26, '@rojo')
            P.box((s*1.12, y-.42, .555), (s*1.30, y+.42, .60), '@sucio', .006)
            if lv < 2:
                for e in (1, -1): P.cyl((s*1.14, y+e*.36, .575), (s*1.28, y+e*.36, .575), .06, 12, 'hierro', bev=.006 if lv == 0 else 0)
        for e in (1, -1):
            P.viga((s*1.20, e*4.75, S0), (s*1.20, e*3.98, .60), .09, .05, (s, 0, 0), '@rojo'); P.cyl((s*1.13, e*3.95, .56), (s*1.27, e*3.95, .56), .085, 12, 'hierro')
            if lv < 2: P.viga((s*1.20, e*3.98, .62), (s*1.20, e*4.16, .98), .07, .04, (s, 0, 0), '@rojo')
    if lv < 2:
        P.tube([(.55, -7.2, .98), (.55, -5.2, .90), (.62, -4.6, .84), (.62, 4.6, .84), (.55, 5.2, .90), (.55, 7.2, .98)], .022, 7, '@sucio', bend=.2)   # tuberia de freno
        P.cyl((-.62, -4.7, .86), (-.62, 4.7, .86), .02, 6, '@sucio')
        for y in (-3.3, -1.1, 1.1, 3.3):
            P.box((.56, y-.03, .82), (.68, y+.03, .97), '@sucio', .003)

def extremo(P, uno):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d2 = lv < 2; d1 = lv == 0
    # traviesa de topes
    P.box((-1.36, -8.38, .92), (1.36, -8.25, 1.31), '@rojo', .010)
    # piso estriado
    cu = lambda x0, x1, y0, y1: [(*tex.uv_rect(tex.CHAPA, a, b), 0) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]
    for y0, y1 in ((-8.25, -7.35), (-7.35, -6.45), (-6.45, -5.55)):
        for x0, x1 in ((-1.26, -.42), (-.42, .42), (.42, 1.26)): P.chapa((x0, y0, S1+.012), (x1, y0, S1+.012), (x1, y1, S1+.012), (x0, y1, S1+.012), 2, 2, '#uv', (0, 0, 1), cu(x0, x1, y0, y1))
    P.box((-1.26, -8.25, S1-.012), (1.26, -5.55, S1+.010), '@sucio', 0)
    # topes
    for s in (1, -1):
        x = .975*s; z = 1.06
        P.box((x-.20, -8.405, z-.165), (x+.20, -8.378, z+.165), '@rojo', .006); P.cyl((x, -8.40, z), (x, -8.76, z), .135, 20, '@rojo', bev=.01 if d1 else 0); P.lathe((x, -8.60, z), (0, -1, 0), [(.135, 0), (.155, .01), (.155, .05), (.135, .06)], 20, '@rojo', False) if d2 else None
        P.cyl((x, -8.74, z), (x, -8.95, z), .105, 18, 'grasa'); P.lathe((x, -8.93, z), (0, -1, 0), [(.12, -.03), (.225, .0), (.23, .025), (.215, .043), (.12, .058), (0, .07)], 24, '@rojo'); P.lathe((x, -8.9305, z), (0, -1, 0), [(.19, .0475), (.12, .059), (0, .0715)], 24, 'tope', False)
        if d1:
            for a in (-1, 1):
                for b in (-1, 1): P.bolt((x+a*.165, -8.405, z+b*.13), (0, -1, 0), .018, 'hierro')
        # estribo de maniobra y peldanos
        P.tube([(1.31*s, -8.32, .95), (1.31*s, -8.34, .50), (.82*s, -8.34, .50), (.82*s, -8.32, .95)], .016, 7, '@rojo', bend=.05); P.box((.84*s, -8.42, .49), (1.30*s, -8.20, .512), '@sucio', .003)
        if d2: P.tube([(1.31*s, -8.32, .74), (.82*s, -8.32, .74)], .013, 6, '@rojo')
        # pasamanos de esquina (0,4 m a lo largo)
        P.tube([(1.29*s, -8.24, 1.25), (1.29*s, -8.24, 2.05), (1.29*s, -7.86, 2.05), (1.29*s, -7.86, 1.25)], .019, 8, '@rojo', bend=.09); P.tube([(1.29*s, -8.24, 1.68), (1.29*s, -7.86, 1.68)], .015, 6, '@rojo')
        # mangas de freno
        if d2:
            for k, sg in ((.36, 1), (.56, -1)):
                x_ = k*s; P.cyl((x_, -8.36, .90), (x_, -8.50, .88), .028, 8, 'hierro'); P.tube([(x_, -8.48, .88), (x_, -8.60, .80), (x_+.03*sg, -8.62, .55), (x_+.10*sg, -8.52, .42), (x_+.15*sg, -8.40, .52)], .024, 8, 'goma', bend=.12)
                P.box((x_-.012, -8.46, .92), (x_+.012, -8.38, 1.02), 'naranja' if k < .5 else '@rojo', .003)
    # barandilla frontal
    P.tube([(-.80, -8.31, 1.25), (-.80, -8.31, 2.08), (.80, -8.31, 2.08), (.80, -8.31, 1.25)], .021, 8, '@rojo', bend=.13); P.box((-.79, -8.318, 1.60), (.79, -8.302, 1.67), '@rojo', .003)
    # enganche
    P.box((-.09, -8.62, 1.0), (.09, -8.37, 1.12), 'hierro', .015); P.tube([(0, -8.58, 1.08), (0, -8.72, 1.13), (0, -8.80, 1.09), (0, -8.80, 1.01), (0, -8.72, .98)], .034, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -8.66, .78), (x+.012, -8.58, 1.07), 'hierro', .006)
        P.cyl((-.10, -8.62, .79), (.10, -8.62, .79), .025, 8, 'hierro'); P.cyl((0, -8.62, .86), (0, -8.62, .50), .021, 8, 'hierro'); P.cyl((-.10, -8.62, .64), (.10, -8.62, .64), .02, 8, 'hierro')
        P.tube([(-.06, -8.62, .58), (-.07, -8.62, .42), (0, -8.62, .37), (.07, -8.62, .42), (.06, -8.62, .58)], .02, 7, 'hierro', bend=.05, seg=3)
    # tejadillo inclinado sobre los equipos
    a, b = (-5.42, 3.12), (-7.55, 2.42); n = V((0, -.312, .95))
    P.viga((0, a[0], a[1]), (0, b[0], b[1]), 1.86, .012, n, '@rojo', 0)
    for x in (-.91, 0, .91): P.viga(V((x, a[0], a[1]))-n*.035, V((x, b[0], b[1]))-n*.035, .05, .06, n, '@rojo')
    P.box((-.95, -7.60, 2.35), (.95, -7.54, 2.43), '@rojo', .005)
    for s in (1, -1):
        for y, z, w in ((-7.55, 2.38, .075), (-6.60, 2.68, .055), (-6.17, 2.82, .055)): P.box((s*.91-w/2, y-w/2, S1), (s*.91+w/2, y+w/2, z), '@rojo', .004)
        P.tube([(s*1.30, -4.36, 1.93), (s*1.12, -5.6, 1.92), (s*.95, -6.4, 1.92), (s*.95, -7.50, 1.92)], .02, 7, '@rojo', bend=.2)
    # deposito de aire transversal
    P.cyl((-.78, -5.47, 2.68), (.78, -5.47, 2.68), .33, 26, '@rojo', bev=.05)
    for x in (-.5, .5):
        if d2: P.lathe((x-.03, -5.47, 2.68), (1, 0, 0), [(.332, 0), (.342, .0), (.342, .06), (.332, .06)], 26, '@rojo', False)
        if d2: P.viga((x, -5.47, 2.40), (x, -5.05, 2.25), .07, .05, (0, 0, 1), '@rojo')
    # equipo de freno y de descarga sobre el piso
    z = S1+.012
    P.cyl((-.55, -6.95, z+.30), (.25, -6.95, z+.30), .17, 18, '@rojo', bev=.03)
    for x in (-.4, .1) if d2 else (): P.box((x-.03, -7.10, z), (x+.03, -6.80, z+.16), '@rojo', .004)
    P.box((.45, -7.15, z), (.85, -6.78, z+.34), '@sucio', .02)
    if d2: P.cyl((.65, -6.97, z+.34), (.65, -6.97, z+.44), .09, 12, '@sucio', bev=.01 if d1 else 0)
    for s in (1, -1):                                             # cilindros neumaticos de las compuertas
        P.cyl((s*.62, -6.45, z+.20), (s*.62, -5.75, z+.20), .11, 16, '@rojo', bev=.015 if d1 else 0); P.cyl((s*.62, -5.75, z+.20), (s*.62, -5.0, z+.22), .03, 8, 'acero')
        if d2: P.box((s*.62-.08, -6.52, z), (s*.62+.08, -6.40, z+.30), '@rojo', .005); P.box((s*.62-.05, -5.06, z-.05), (s*.62+.05, -4.94, z+.32), '@rojo', .005)
    P.cyl((-1.22, -4.98, z+.24), (1.22, -4.98, z+.24), .04, 10, '@sucio')
    if d2:
        P.box((-.95, -7.95, z), (-.62, -7.70, z+.30), '@sucio', .015); P.box((-.12, -5.98, z), (.22, -5.62, z+.36), '@sucio', .02)
        for x, y in ((-.30, 7.28), (0, 7.34), (.35, 7.28)): P.tube([(x, -y, z+.03), (x, -y, z+.42), (x+.10, -6.9, z+.50)], .014, 6, '@sucio', bend=.08)
        P.tube([(.65, -6.97, z+.42), (.65, -6.6, z+.55), (.2, -6.2, z+.5), (.05, -5.8, z+.36)], .017, 6, '@sucio', bend=.12); P.tube([(-.55, -5.47, 2.35), (-.55, -5.9, 2.1), (-.55, -6.6, 1.95), (-.45, -6.95, 1.75)], .017, 6, '@sucio', bend=.15)
        P.tube([(.25, -6.95, z+.3), (.45, -6.95, z+.24)], .02, 6, '@sucio'); P.tube([(-1.1, -7.8, z+.06), (-1.1, -5.3, z+.06), (-1.0, -4.6, z+.1)], .018, 6, '@sucio', bend=.1); P.tube([(1.08, -7.8, z+.06), (1.08, -5.3, z+.06)], .018, 6, '@sucio')
    # palanca de apertura en el costado
    for s in (1, -1):
        P.viga((s*1.40, -4.98, z+.34), (s*1.42, -4.98, S0+.08), .07, .025, (s, 0, 0), 'naranja', .004); P.viga((s*1.42, -4.98, S0+.10), (s*1.42, -5.06, .56), .065, .025, (s, 0, 0), 'naranja', .004); P.cyl((s*1.20, -4.98, z+.24), (s*1.44, -4.98, z+.24), .055, 12, 'naranja')
        if d2: P.viga((s*1.40, -4.98, z+.33), (s*1.40, -5.22, z+.22), .05, .022, (s, 0, 0), 'naranja', .003)
        # deflector sobre el larguero y ganchos
        P.prism([(-6.72, S1), (-6.28, S1), (-6.34, S1+.10)] if s > 0 else [(-6.72, S1), (-6.28, S1), (-6.34, S1+.10)], 'x', s*1.27, s*1.385, '@rojo')
        if d1:
            for y in (-7.9, -5.6): P.tube([(s*1.365, y, 1.08), (s*1.42, y, 1.05), (s*1.42, y, .98), (s*1.37, y, .97)], .011, 5, 'hierro', bend=.02, seg=2)
    # pizarra de pesos
    q = [(*tex.uv_rect(tex.PIZ, a_, b_), 0) for a_, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]
    P.box((.955, -7.36, 1.86), (.970, -6.86, 2.21), 'negro', 0); P.chapa((.9715, -7.36, 1.86), (.9715, -6.86, 1.86), (.9715, -6.86, 2.21), (.9715, -7.36, 2.21), 1, 1, '#uv', (1, 0, 0), q)
    P.box((-.970, -7.36, 1.86), (-.955, -6.86, 2.21), 'negro', 0); P.chapa((-.9715, -6.86, 1.86), (-.9715, -7.36, 1.86), (-.9715, -7.36, 2.21), (-.9715, -6.86, 2.21), 1, 1, '#uv', (-1, 0, 0), q)
    # freno de estacionamiento, solo en el extremo 1
    if uno:
        P.box((1.02, -8.16, S1), (1.10, -8.08, 2.10), '@rojo', .006); P.cyl((1.06, -8.12, 2.10), (1.06, -8.12, 2.24), .022, 8, 'acero'); P.tube([(.98, -8.12, 2.23), (1.06, -8.12, 2.24), (1.26, -8.12, 2.24), (1.26, -8.12, 2.36)], .015, 7, '@rojo', bend=.03)
        if d2: P.box((1.0, -8.18, 1.55), (1.12, -8.06, 1.68), '@sucio', .006)

# ================= BOGIE Y-21 (origen en el pivote, a la altura de los ejes) =================
def bogie(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; B = '@sucio'
    for s in (1, -1):
        # larguero en vientre de pez: alma y alas
        T = [((-.50, .50), (.36, .82)), ((.50, .72), (.36, .82), (.66, .80)), ((.72, 1.62), (.66, .80), (.68, .80))]
        P.prism([(-.50, .36), (.50, .36), (.50, .82), (-.50, .82)], 'x', s*1.10, s*1.135, B)
        for e in (1, -1):
            P.prism([(e*.50, .36), (e*.74, .68), (e*.74, .81), (e*.50, .82)], 'x', s*1.10, s*1.135, B); P.box((s*1.10, e*.74, .68), (s*1.135, e*1.68, .80), B, 0)
            P.viga((s*1.12, e*.49, .355), (s*1.12, e*.75, .685), .20, .022, (0, e, -.8), B, .004); P.box((s*1.02, e*.74, .668), (s*1.22, e*1.70, .69), B, .004)
        P.box((s*1.02, -.51, .345), (s*1.22, .51, .37), B, .004); P.box((s*1.02, -1.70, .795), (s*1.22, 1.70, .82), B, .004)
        P.box((s*1.13, -.20, .44), (s*1.20, .20, .74), B, .012); P.box((s*.72, -.16, .82), (s*1.0, .16, .955), B, .015)      # apoyo lateral
        for y in (-EMPATE/2, EMPATE/2):
            P.box((s*1.03, y-.13, RR-.13), (s*1.25, y+.13, RR+.20), B, .02); P.cyl((s*1.24, y, RR), (s*1.29, y, RR), .118, 16, B, bev=.012 if d1 else 0)
            if d1:
                for k in range(3): a = 2*pi*k/3+pi/2; P.bolt((s*1.29, y+.078*cos(a), RR+.078*sin(a)), (s, 0, 0), .015, 'hierro')
            for k in (1, -1):
                yy = y+k*.225; P.box((s*1.05, min(y+k*.12, y+k*.33), RR-.135), (s*1.25, max(y+k*.12, y+k*.33), RR-.10), B, .006)
                if d1: P.coil((s*1.15, yy, RR-.10), (s*1.15, yy, .668), .078, .0165, 5, 'muelle', seg=9, n=5); P.cyl((s*1.15, yy, RR-.10), (s*1.15, yy, .66), .045, 8, 'negro')
                else: P.cyl((s*1.15, yy, RR-.10), (s*1.15, yy, .668), .08, 10, 'muelle')
            # zapatas y su timoneria
            for k in (1, -1):
                y_ = y+k*(RR+.03)
                if d2: P.box((s*.79, min(y_, y_+k*.05), RR-.16), (s*.88, max(y_, y_+k*.05), RR+.16), 'zapata', .006)
                if d2: P.viga((s*.835, y_+k*.05, RR), (s*.835, y_+k*.10, .80), .05, .03, (s, 0, 0), B, .003)
        if d2:
            P.cyl((s*1.21, -.34, .56), (s*1.21, .02, .60), .03, 8, 'hierro')
            for y in (-1.66, 1.66): P.tube([(s*1.12, y, .68), (s*1.18, y, .58), (s*1.10, y, .52)], .012, 5, B, bend=.03)
    P.box((-1.11, -.27, .52), (1.11, .27, .80), B, .02); P.cyl((0, 0, .78), (0, 0, .86), .25, 18, B)
    for e in (1, -1):
        P.box((-1.11, e*1.66-.035, .69), (1.11, e*1.66+.035, .80), B, .006)
        if d2:
            for k in (.47, 1.53): P.cyl((-.80, e*k, RR-.02), (.80, e*k, RR-.02), .028, 8, B)
            P.viga((0, e*.30, .50), (0, e*1.50, .50), .05, .03, (0, 0, 1), B, .003)
def eje(P):
    p = [(.09, .70), (.09, .93), (.15, .93), (.17, .885), (.24, .862), (.33, .868), (.385, .895), (.42, .902), (.457, .900), (.4595, .834), (.463, .80), (.473, .782), (.488, .772), (.488, .757), (.475, .747), (.385, .747), (.33, .775), (.20, .80), (.15, .755), (.15, .70)]
    for s in (1, -1):
        if P.lv < 2:
            k = len(P.c); n = P.sg(28); P.lathe((0, 0, 0), (1, 0, 0), [(r, h*s) for r, h in p+p[:1]], 28, 'rueda', False); P.c[k+8*n:k+13*n] = ['pulido']*(5*n)      # banda de rodadura
        else: P.lathe((0, 0, 0), (s, 0, 0), [(.0, .90), (.457, .90), (.463, .80), (.488, .757), (.0, .747)], 24, 'rueda', False)
        P.cyl((s*.92, 0, 0), (s*1.08, 0, 0), .07, 10, 'acero')
    P.cyl((-.75, 0, 0), (.75, 0, 0), .085, 12, 'polvo')

# ================= CARGA =================
ZV = 1.13                                         # altura de la superficie con la tolva vacia
def ancho(z):
    zs = [ZB]+[q[0] for q in SEC][::-1]; ws = [DESC_A/2]+[q[1] for q in SEC][::-1]; return float(np.interp(z, zs, ws))
def recto(z): return float(np.interp(z, [q[0] for q in SEC][::-1], [q[2] for q in SEC][::-1]))
def pared(y, z):                                  # semiancho interior a la altura z en la seccion y
    w, r, l = ancho(z), recto(z), Lt(z); a = abs(y); return w if a <= r or l-r < 1e-3 else w+(E-w)*min(1, (a-r)/(l-r))
def carga(lv, mats):
    nx, ny = ((22, 130), (10, 54), (4, 16))[lv]; m = .02; vs = []; v0 = []; uv = []
    def alt(u, y):
        h = 3.62+.30*sum(math.exp(-((y-c)/1.05)**2) for c in (-4.0, -1.35, 1.35, 4.0))*(1-.75*u*u)-.13*u*u-.10*max(0, abs(y)-4.6)
        if lv < 2: h += .085*noise.fractal(V((u*2.4, y*1.9, 3.)), .8, 2., 4)+(.05*noise.noise(V((u*8, y*6.5, 9.))) if lv == 0 else 0)
        return min(h, 4.03)
    for j in range(ny+1):
        for i in range(nx+1):
            u = i/nx*2-1; t = j/ny*2-1; z = alt(u, t*5.5)
            for _ in range(3): y = t*(Lt(z)-m); z = alt(u, y)
            x = u*(pared(y, z)-m); vs.append((x, y, z)); y0 = t*(Lt(ZV+.3)-.28); v0.append((u*(DESC_A/2-.05)*(1-.30*max(0, abs(t)-.7)/.3), y0, ZV-.05)); uv.append((x/1.6, y/1.6))
    fs = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; W = nx+1
    if lv == 0:                                   # trozos sueltos
        rng = np.random.default_rng(3); ico = [V(p).normalized() for p in ((0, 0, 1), (.9, 0, .4), (.28, .85, .4), (-.72, .53, .4), (-.72, -.53, .4), (.28, -.85, .4), (.72, .53, -.4), (-.28, .85, -.4), (-.9, 0, -.4), (-.28, -.85, -.4), (.72, -.53, -.4), (0, 0, -1))]
        fi = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 1), (1, 6, 2), (2, 7, 3), (3, 8, 4), (4, 9, 5), (5, 10, 1), (2, 6, 7), (3, 7, 8), (4, 8, 9), (5, 9, 10), (1, 10, 6), (6, 11, 7), (7, 11, 8), (8, 11, 9), (9, 11, 10), (10, 11, 6)]
        for _ in range(230):
            i = int(rng.integers(2, nx-1)); j = int(rng.integers(3, ny-2)); k = j*W+i; r = rng.uniform(.028, .075); b = len(vs); R = Matrix.Rotation(rng.uniform(0, 6.28), 3, V(rng.normal(size=3)).normalized())
            for q in ico: o = R @ q*r*rng.uniform(.7, 1.2); vs.append(tuple(V(vs[k])+o+V((0, 0, r*.3)))); v0.append(tuple(V(v0[k])+o*.6-V((0, 0, .03)))); uv.append((vs[-1][0]/1.6+o.z, vs[-1][1]/1.6+o.z))
            fs += [(b+a, b+c, b+d) for a, c, d in fi]
    me = bpy.data.meshes.new('Carga'); me.from_pydata(vs, [], fs); me.materials.append(mats['carbon']); U = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        p.use_smooth = p.index < nx*ny and lv < 2 or lv == 2
        for li, vi in zip(p.loop_indices, p.vertices): U.data[li].uv = uv[vi]
    o = bpy.data.objects.new('Carga', me); bpy.context.scene.collection.objects.link(o)
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='Vaciado'); k.data.foreach_set('co', np.array(v0, np.float32).ravel()); k.value = 0
    return o

# ================= MATERIALES Y MONTAJE =================
def materiales():
    def img(n, cs): i = bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name = cs; return i
    def mk(name, c, n, orm=None, rough=.8, ao=True):
        m = bpy.data.materials.new(name); m.use_backface_culling = True; N_, L_ = m.node_tree.nodes, m.node_tree.links; b = N_['Principled BSDF']
        tc = N_.new('ShaderNodeTexImage'); tc.image = img(c, 'sRGB'); tn = N_.new('ShaderNodeTexImage'); tn.image = img(n, 'Non-Color'); nm = N_.new('ShaderNodeNormalMap'); L_.new(tn.outputs[0], nm.inputs[1]); L_.new(nm.outputs[0], b.inputs['Normal'])
        if ao:
            va = N_.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L_.new(tc.outputs[0], mx.inputs[6]); L_.new(va.outputs[0], mx.inputs[7]); L_.new(mx.outputs[2], b.inputs['Base Color'])
        else: L_.new(tc.outputs[0], b.inputs['Base Color'])
        if orm: to = N_.new('ShaderNodeTexImage'); to.image = img(orm, 'Non-Color'); sp = N_.new('ShaderNodeSeparateColor'); L_.new(to.outputs[0], sp.inputs[0]); L_.new(sp.outputs[1], b.inputs['Roughness']); L_.new(sp.outputs[2], b.inputs['Metallic'])
        else: b.inputs['Roughness'].default_value = rough
        return m
    return {'tt4': mk('M_TT4', 'T_TT4_Color.png', 'T_TT4_Normal.png', 'T_TT4_ORM.png'), 'carbon': mk('M_Carbon', 'T_Carbon_Color.png', 'T_Carbon_Normal.png', rough=.62, ao=False)}

def objeto(P, name, mats, angle=32):
    """malla con UV: @lado = proyeccion lateral, @rojo/@sucio/@int = zona generica a escala real, resto = paleta"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in P.v], [], P.f); me.materials.append(mats['tt4']); U = me.uv_layers.new(name='UVMap'); ZO = {'@rojo': tex.ROJO, '@sucio': tex.SUCIO, '@int': tex.INT}
    ext = {}
    for f, k in zip(P.f, P.pr):
        a = np.array([P.v[i] for i in f]); lo, hi = ext.get(k, (a.min(0), a.max(0))); ext[k] = (np.minimum(lo, a.min(0)), np.maximum(hi, a.max(0)))
    rng = np.random.default_rng(5); off = rng.uniform(0, 1, (P.npr, 2))*(tex.LM, 2.5)
    for p, c, k in zip(me.polygons, P.c, P.pr):
        p.use_smooth = True; q = P.uvq.get(p.index); n = p.normal
        if not q and c[0] == '@':
            if c == '@lado': sd = 1 if p.center.x > 0 else -1; q = [tex.uv_lado(me.vertices[i].co.y, me.vertices[i].co.z, sd) for i in p.vertices]
            else:
                ax = max(range(3), key=lambda i: abs(n[i])); r = [i for i in range(3) if i != ax]; d = ext[k][1]-ext[k][0]; r.sort(key=lambda i: -d[i])
                if c == '@int' and ax < 2 and d[2] > .3:                              # paredes: coordenadas absolutas, sin saltos entre chapas
                    q = [tex.uv_zona(ZO[c], me.vertices[i].co[1-ax]+(9 if ax == 0 else 4+6*(p.center.y > 0)), me.vertices[i].co.z-1.2) for i in p.vertices]
                else: q = [tex.uv_zona(ZO[c], me.vertices[i].co[r[0]]-ext[k][0][r[0]]+off[k][0], me.vertices[i].co[r[1]]-ext[k][0][r[1]]+(off[k][1] if d[r[1]] < .6 else 0)) for i in p.vertices]
        for j, li in enumerate(p.loop_indices): U.data[li].uv = q[j][:2] if q else tex.sw(c)
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(bm, faces=[bm.faces[i] for i, k in enumerate(P.pr) if k not in P.ab])
    por = {}
    for i, k in enumerate(P.pr):
        if k not in P.ab: por.setdefault(k, []).append(bm.faces[i])
    for k, fc in por.items():                      # volumen negativo = pieza del reves
        c0 = sum((f.calc_center_median() for f in fc), V())/len(fc)
        if sum((f.calc_center_median()-c0).dot(f.normal)*f.calc_area() for f in fc) < 0: bmesh.ops.reverse_faces(bm, faces=fc)
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(4) < math.radians(angle)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bm.to_mesh(me); bm.free(); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def oclusion(objs, omit):
    vv = []; ff = []; bpy.context.view_layer.update()
    for o in objs:
        if o.type != 'MESH' or o is omit: continue
        b = len(vv); vv += [o.matrix_world @ v.co for v in o.data.vertices]; ff += [[b+i for i in p.vertices] for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(vv, ff); dirs = []; R = .8
    for i in range(20): z = 1-(i+.5)/20; r = math.sqrt(1-z*z); a = i*2.39996; dirs.append(V((r*cos(a), r*sin(a), z)))
    done = set()
    for o in objs:
        if o.type != 'MESH' or o is omit or o.data.name in done: continue
        done.add(o.data.name); me = o.data; at = me.color_attributes.new('AO', 'BYTE_COLOR', 'CORNER'); mw = o.matrix_world; r3 = mw.to_3x3(); vals = np.empty(len(me.loops)); cache = {}
        for p in me.polygons:
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index; n = (r3 @ me.corner_normals[li].vector).normalized(); key = (vi, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in cache:
                    ce = r3 @ (p.center-me.vertices[vi].co); w = mw @ me.vertices[vi].co+n*.006+ce*.04; q = n.to_track_quat('Z', 'Y'); hit = tot = 0
                    for d in dirs:
                        D = q @ d; h = bvh.ray_cast(w, D, R); tot += d.z
                        if h[0] is not None: hit += d.z*(1-h[3]/R)
                        elif D.z < -.3: hit += d.z*.35
                    cache[key] = 1-.75*hit/tot
                vals[li] = cache[key]
        c = np.repeat(vals[:, None], 4, 1); c[:, 3] = 1; at.data.foreach_set('color', c.astype(np.float32).ravel()); me.color_attributes.active_color = at

def montar(lv, mats):
    sc = bpy.context.scene; antes = set(bpy.data.objects); root = bpy.data.objects.new('Renfe_TT4', None); sc.collection.objects.link(root); root.empty_display_size = 2
    P = P3(lv); tolva(P); caja = objeto(P, 'Caja', mats); P = P3(lv); bastidor(P); extremo(P, True); P.M = ROT; extremo(P, False); P.M = Matrix(); det = objeto(P, 'Detalles', mats)
    ca = carga(lv, mats)
    for o in (caja, det, ca): o.parent = root
    P = P3(lv); P.M = Matrix.Translation((0, 0, -RR)); bogie(P); b1 = objeto(P, 'Bogie_1', mats); b2 = bpy.data.objects.new('Bogie_2', b1.data); sc.collection.objects.link(b2)
    b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); P = P3(lv); eje(P); e0 = objeto(P, 'Eje_1', mats); ejes = [e0]
    for i in (2, 3, 4): e = bpy.data.objects.new(f'Eje_{i}', e0.data); sc.collection.objects.link(e); ejes.append(e)
    for b in (b1, b2): b.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-EMPATE/2, EMPATE/2, EMPATE/2, -EMPATE/2)): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, ca)
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes):                                # una vuelta, en bucle
            act = bpy.data.actions.new(f'Ruedas_avance|{e.name}'); e.animation_data_create(); e.animation_data.action = act
            for t in range(1, 32, 5): e.rotation_euler = ((1 if i < 2 else -1)*2*pi*(t-1)/30, 0, 0); e.keyframe_insert('rotation_euler', frame=t)
            for fc in [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
            slot = e.animation_data.action_slot; e.animation_data.action = None; tr = e.animation_data.nla_tracks.new(); tr.name = 'Ruedas_avance'; st = tr.strips.new('Ruedas_avance', 1, act); st.action_slot = slot; tr.mute = True; e.rotation_euler = (0, 0, 0)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col

def main():
    t0 = time.time(); OUT = (sys.argv[1] if len(sys.argv) > 1 else SAL).rstrip('/')+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); mats = materiales(); cols = []
    for lv in (0, 1, 2):
        c = montar(lv, mats); cols.append(c)
        if lv:                                                      # texturas mas pequenas en los niveles lejanos
            for i in bpy.data.images: i.scale(max(256, i.size[0]//2), max(256, i.size[1]//2))
        for o in bpy.data.objects: o.select_set(o.name in c.objects)
        bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_TT4_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False, export_morph_normal=False)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para no pesar 36 MB
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection
    for n in ('LOD1', 'LOD2'): vl.children[n].hide_viewport = True; bpy.data.collections[n].hide_render = True
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 31; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_TT4.blend', compress=True); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
