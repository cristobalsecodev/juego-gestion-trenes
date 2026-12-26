"""Pantografos de rombo y de un solo brazo, con sus articulaciones. Origen: el eje del pantografo, sobre el techo (z = 0 es donde apoyan los aisladores).
Cada uno tiene monta(i, raiz, T, hechos) -> articulaciones, giros(angulo) y el angulo de plegado, en grados."""
import math
from mathutils import Vector as V
sin, cos, pi = math.sin, math.cos, math.pi
def preparar(m): globals().update({k: getattr(m, k) for k in ('P3', 'lamina', 'marco', 'rr', 'objeto', 'r269', 'I4')})
def aislador(P, x, y, z, h, r=.075, n=4, col='aislador'):
    """aislador de campanas entre z y z+h"""
    if P.lv == 2: P.cyl((x, y, z), (x, y, z+h), r*.8, 6, col); return
    b = h/n; pr = [(r*.55, 0)]+[q for k in range(n) for q in (((r*.55, b*(k+.12)), (r, b*(k+.30)), (r*.94, b*(k+.46)), (r*.55, b*(k+.72))) if P.lv == 0 else ((r*.6, b*(k+.1)), (r, b*(k+.4))))]+[(r*.55, h)]; P.lathe((x, y, z), (0, 0, 1), pr, 14, col)
class Rombo:
    """rombo clasico: base con cuatro aisladores, dos tijeras simetricas y mesilla de dos frotadores. ab: medio paso entre los ejes de abajo; l1, l2: brazos; za: altura de los ejes; w0, w1, w2: semianchos abajo, en la rodilla y arriba; col: color; base: medio largo del bastidor; dentro: las rodillas pliegan hacia fuera"""
    def __init__(s, ab=.44, l1=1.10, l2=1.52, za=.44, w0=.50, w1=.66, w2=.36, col='panto', base=.80, ais=.26, plegado=5, mesa=1.95, patines=2, cruz=True, cb=.08, rais=.085, col_mesa=None, tubo=1.):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'})
    def pose(s, th): return math.acos(max(-1, min(1, (s.ab+s.l1*cos(th)-s.cb)/s.l2)))
    def giros(s, th): ps = s.pose(th); g = ((-th, 0, 0), (th+ps, 0, 0)); return g+g+((-ps, 0, 0),)
    def alto(s, th): return s.za+s.l1*sin(th)+s.l2*sin(s.pose(th))
    def _base(s, P):
        d1, d2 = P.lv == 0, P.lv < 2; c, z, a = s.col, s.za, s.ais
        for x in (-s.w0-.04, s.w0+.04):
            for y in (-s.base+.12, s.base-.12): aislador(P, x, y, 0, a, s.rais, 3 if d1 else 2); d2 and P.box((x-.06, y-.06, a-.01), (x+.06, y+.06, a+.025), c, .006)
            P.box((x-.035, -s.base, z-.125), (x+.035, s.base, z-.07), c, .006)
            if a+.02 < z-.12: [P.box((x-.03, y-.03, a), (x+.03, y+.03, z-.08), c, 0) for y in (-s.base+.12, s.base-.12)]
        for y in (-s.base+.05, 0, s.base-.05): P.box((-s.w0-.04, y-.028, z-.12), (s.w0+.04, y+.028, z-.075), c, .005)
        for y in (-s.ab, s.ab):
            P.cyl((-s.w0-.10, y, z), (s.w0+.10, y, z), .030*s.tubo, 12, c)
            if d2: [P.prism([(y-.07, z-.08), (y+.07, z-.08), (y+.03, z+.045), (y-.03, z+.045)], 'x', x-.02, x+.02, c) for x in (-s.w0-.04, s.w0+.04)]
        if d2:
            for x in (-.17, .17): P.coil(V((x, -s.ab+.10, z-.03)), V((x, s.ab-.10, z-.03)), .034, .0085, 15, 'muelle', seg=7, n=4) if d1 else P.cyl((x, -s.ab+.1, z-.03), (x, s.ab-.1, z-.03), .036, 6, 'muelle')
            P.cyl((.33, -s.ab-.10, z-.04), (.33, .05, z-.04), .055, 12, 'cofre', bev=.008 if d1 else 0); P.cyl((.33, .05, z-.04), (.33, s.ab, z-.02), .016, 6, 'acero')
            P.viga((0, -s.ab, z+.03), (0, s.ab, z+.09), .04, .016, (0, 0, 1), c, 0)          # biela que iguala los dos lados
    def _inf(s, P):
        q = s.tubo; c = s.col
        for e in (1, -1): P.tube([(e*s.w0, 0, 0), (e*s.w1, -s.l1, 0)], .026*q, 9, c); P.lathe((e*s.w1, -s.l1, 0), (e, 0, 0), [(.040, -.05), (.040, .05)], 10, c)
        P.cyl((-s.w1-.06, -s.l1, 0), (s.w1+.06, -s.l1, 0), .020*q, 9, c)
        if P.lv < 2 and s.cruz: P.tube([(-s.w0-.02, -.16, 0), (s.w1-.02, -s.l1+.07, 0)], .0085, 5, c); P.tube([(s.w0+.02, -.16, 0), (-s.w1+.02, -s.l1+.07, 0)], .0085, 5, c)
    def _sup(s, P):
        q = s.tubo; c = s.col
        for e in (1, -1): P.tube([(e*(s.w1-.045), 0, 0), (e*s.w2, s.l2, 0)], .0175*q, 8, c)
        P.cyl((-s.w2-.04, s.l2, 0), (s.w2+.04, s.l2, 0), .016, 8, 'acero')
        if P.lv < 2 and s.cruz: P.tube([(-s.w1+.05, .06, 0), (s.w2+.01, s.l2-.20, 0)], .0075, 5, c); P.tube([(s.w1-.05, .06, 0), (-s.w2-.01, s.l2-.20, 0)], .0075, 5, c)
        if P.lv < 2: P.cyl((-s.w2-.03, s.l2-.20, 0), (s.w2+.03, s.l2-.20, 0), .010, 6, c)
    def _mesa(s, P): mesilla(P, s.cb, s.mesa, s.w2, s.patines, s.col, s.col_mesa)
    def monta(s, i, r, T, hechos):
        N = dict(base=s._base, inferior_a=s._inf, superior_a=s._sup, mesilla=s._mesa); ob = {}
        for n, f in N.items(): k = (id(s), n); ob[n] = T.copia(f'Panto_{i}_{n}', hechos[k]) if k in hechos else T.pieza(f'Panto_{i}_{n}', f); hechos.setdefault(k, ob[n])
        ib, sb = T.copia(f'Panto_{i}_inferior_b', ob['inferior_a']), T.copia(f'Panto_{i}_superior_b', ob['superior_a']); jb = T.vacio(f'Panto_{i}_lado_b', .2, r, (0, s.ab, s.za), (0, 0, pi)); ia, sa, me = ob['inferior_a'], ob['superior_a'], ob['mesilla']; ob['base'].parent = ia.parent = r; ia.location = (0, -s.ab, s.za); ib.parent = jb; sa.parent, sb.parent = ia, ib; sa.location = sb.location = (0, -s.l1, 0); me.parent = sa; me.location = (0, s.l2, 0); return ia, sa, ib, sb, me
class Brazo:
    """un solo brazo: el codo mira hacia +Y y la mesilla queda sobre el pivote. l1, l2: brazos; yh: del pivote al eje de la mesilla; za: altura del eje"""
    def __init__(s, l1=1.45, l2=1.95, yh=.52, za=.36, w0=.42, w2=.36, col='panto', ais=.24, plegado=4, mesa=1.95, patines=2, base=(-.62, 1.05), rais=.085, col_mesa=None, triple=False):
        s.__dict__.update({k: v for k, v in locals().items() if k != 's'})
    def pose(s, th): return math.acos(max(-1, min(1, (s.yh+s.l1*cos(th))/s.l2)))
    def giros(s, th): ph = s.pose(th); return (th, 0, 0), (-(ph+th), 0, 0), (ph, 0, 0)
    def alto(s, th): return s.za+s.l1*sin(th)+s.l2*sin(s.pose(th))
    def _base(s, P):
        d1, d2 = P.lv == 0, P.lv < 2; c, z, a = s.col, s.za, s.ais; y0, y1 = s.base; pies = [(-s.w0, y1-.1), (s.w0, y1-.1), (0, y0+.1)] if s.triple else [(x, y) for x in (-s.w0, s.w0) for y in (y0+.1, y1-.1)]
        for x, y in pies: aislador(P, x, y, 0, a, s.rais, 3 if d1 else 2); d2 and P.box((x-.055, y-.055, a-.01), (x+.055, y+.055, a+.03), c, .006)
        if s.triple:
            for x in (-s.w0, s.w0): P.tube([(x, y1-.1, a+.05), (x*.35, .1, a+.06), (0, y0+.1, a+.05)], .030, 8, c)
            P.box((-s.w0, y1-.13, a+.02), (s.w0, y1-.07, a+.075), c, .006)
        else:
            for x in (-s.w0, s.w0): P.box((x-.035, y0, a+.02), (x+.035, y1, a+.075), c, .006)
            for y in (y0+.1, 0, y1-.1): P.box((-s.w0, y-.035, a+.022), (s.w0, y+.035, a+.07), c, .005)
        for x in (-.20, .20): P.prism([(-.10, a+.05), (.10, a+.05), (.04, z+.05), (-.04, z+.05)], 'x', x-.015, x+.015, c)
        P.cyl((-.25, 0, z), (.25, 0, z), .030, 12, 'acero'); P.cyl((.13, -.06, z-.02), (.13, y0+.18, z-.02), .055, 14, 'cofre', bev=.01 if d1 else 0)
        if d2: P.cyl((-.10, .08, z-.03), (-.10, y1-.25, z-.03), .022, 8, 'acero'); P.box((-.30, y0-.02, a+.0), (.30, y0+.10, a+.10), c, .008)
    def _inf(s, P):
        c = s.col; P.tube([(0, -.05, 0), (0, s.l1, 0)], .048, 13, c); P.cyl((-.22, 0, 0), (.22, 0, 0), .044, 12, c); P.cyl((-.14, s.l1, 0), (.14, s.l1, 0), .050, 12, c); [P.tube([(e*.18, 0, 0), (e*.18, .06, 0), (0, .50, 0)], .022, 7, c, bend=.04) for e in (1, -1)]
        if P.lv < 2: P.tube([(.085, .14, .065), (.085, s.l1-.03, .065)], .013, 6, 'acero')
    def _sup(s, P):
        c = s.col; P.cyl((-.11, 0, 0), (.11, 0, 0), .034, 10, 'acero'); k = s.w2
        for e in (1, -1): P.tube([(e*.085, .03, 0), (e*.085, -.10, 0), (e*k, -s.l2+.05, 0), (e*k, -s.l2, 0)], .018, 8, c, bend=.05, seg=2)
        if P.lv < 2: [P.tube([(a, b, 0), (d, e, 0)], .0095, 5, c) for a, b, d, e in ((-.14, -.45, .14, -.45), (-k+.02, -s.l2+.22, k-.02, -s.l2+.22), (-.15, -.5, k-.04, -s.l2+.25), (.15, -.5, -k+.04, -s.l2+.25))]
        P.cyl((-k-.03, -s.l2, 0), (k+.03, -s.l2, 0), .017, 8, 'acero')
    def _mesa(s, P): mesilla(P, 0, s.mesa, s.w2, s.patines, s.col, s.col_mesa)
    def monta(s, i, r, T, hechos):
        N = dict(base=s._base, brazo_inferior=s._inf, brazo_superior=s._sup, mesilla=s._mesa); ob = {}
        for n, f in N.items(): k = (id(s), n); ob[n] = T.copia(f'Panto_{i}_{n}', hechos[k]) if k in hechos else T.pieza(f'Panto_{i}_{n}', f); hechos.setdefault(k, ob[n])
        a, lo, up, hd = ob.values(); a.parent = lo.parent = r; up.parent = lo; hd.parent = up; lo.location = (0, 0, s.za); up.location = (0, s.l1, 0); hd.location = (0, -s.l2, 0); return lo, up, hd
def mesilla(P, cb, ancho, w, patines, col, cm=None):
    """mesilla de uno o dos frotadores, con los cuernos curvados hacia abajo"""
    a = ancho/2; cm = cm or col; Q = [(-a, -.17), (-a+.02, -.07), (-a+.11, .055), (-a+.33, .118), (a-.33, .118), (a-.11, .055), (a-.02, -.07), (a, -.17)]
    for y in ((cb-.17, cb+.17) if patines == 2 else (cb,)): P.tube([(x, y, z) for x, z in Q], .0145, 7, cm, bend=.09 if P.lv == 0 else 0, seg=3); P.box((-a+.35, y-.024, .126), (a-.35, y+.024, .146), 'carbon', .004)
    for x in (-w, w):
        P.box((x-.016, cb-.18, .072), (x+.016, cb+.18, .102), cm, .004); P.cyl((x, cb, 0), (x, cb, .08), .020, 8, 'acero')
        if cb: P.box((x-.012, -.02, -.016), (x+.012, 2*cb+.02, .016), col, .003)
