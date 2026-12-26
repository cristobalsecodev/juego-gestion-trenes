"""Lo que comparten la E.424 y la E.636 de las FS: el frente de tres caras inclinadas, las escalerillas y el bogie. Las dos salieron del mismo proyecto y llevan la misma cabina."""
import numpy as np, maquina as m, piezas as p, bogies as b; from maquina import V
F, W, D, ZB, ZL, ZC, EMP, RR = .54, 1.500, 1.14, .86, 1.39, 3.42, 3.15, .625  # frente a los topes; semiancho; fin del frente; bajo de la caja en las cabinas; repisa del bastidor; arranque del techo; empate; rueda
K = [(W, ZB), (W, ZC-.02)]+m.arco([(W, ZC-.02), (1.44, 3.56), (1.22, 3.68), (.75, 3.785), (0, 3.83)], .25, 4)[1:]
esc = lambda v: (lambda k: k*k*(3-2*k))(np.clip(v, 0, 1)); aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def fondo(x, z):
    a = np.abs(x); bajo = .02+1.75*np.clip(a-1.21, 0, None); alto = .025+.08*np.clip(z-1.4, 0, .45)+.23*np.clip(z-1.85, 0, None)+(.33+.035*np.clip(z-1.4, 0, 2.1))*np.clip(a-.33, 0, None); return bajo+(alto-bajo)*esc((z-1.378)/.024)
LUNA = m.arco([(.75, 2.715), (.415, 2.705), (.405, 3.355), (.75, 3.36), (1.105, 3.365), (1.145, 2.725), (.75, 2.715)], [0, .035, .035, 0, .035, .035, 0], 3)[:-1]
CENT = m.arco([(0, 2.70), (0, 3.355), (.225, 3.355), (.24, 2.70), (0, 2.70)], [0, 0, .04, .04, 0], 3)[:-1]
def frente(pintura):
    sim = lambda q: [(-x, z) for x, z in q]; q = [(.375, 2.665), (1.175, 2.675), (1.135, 3.41), (.375, 3.40)]
    return m.Frente(K, D, fondo, radio=((.03, .06), (.16, .30)), regiones=dict(luna=LUNA, cent=CENT), pintura=pintura, aristas=([(.33, 1.41), (.33, 2.6), (.33, 3.50)], [(0, 1.402), (.33, 1.402), (1.44, 1.402)], [(0, 1.376), (1.21, 1.376), (1.47, 1.376)], [(1.21, .88), (1.21, 1.372)]), relieve=[([(-1.49, 1.85), (1.49, 1.85)], False, 2), (q, True, 2), (sim(q), True, 2), ([(-.275, 3.40), (.275, 3.40), (.285, 2.655), (-.285, 2.655)], True, 2)], paso=.10, zc=2.3)
def escala(o, s, d0, d1, x, zs, zt, col='gris'):
    """chapa vertical con peldanos de reja, del color de la caja"""
    P = o.P; y = o.Y; z0 = min(zs)-.05
    if o.lv == 2: P.box((s*(x-.02), y(d0), z0), (s*x, y(d1), zt), col, 0); return
    S = lambda d, z, k=0.: V((s*(x+k), y(d), z)); [P.box(S(a, u, -.02), S(c, v, 0), col, 0) for a, c, u, v in ((d0, d0+.055, z0, zt), (d1-.055, d1, z0, zt), (d0+.05, d1-.05, z0, zs[0]+.03), (d0+.05, d1-.05, zs[0]+.27, zt))]
    for z in zs: P.box(S(d0+.05, z, -.10), S(d1-.05, z+.03, .085), 'oscuro', 0); P.box(S(d0+.04, z-.012, .0), S(d1-.04, z, .09), col, 0); o.d1 and P.box(S(d0+.07, z-.10, .001), S(d1-.07, z-.012, .003), 'negro', 0)
def bogie(arenas=False):
    """bogie de dos ejes: ballestas colgadas bajo las cajas de grasa y otra grande en el centro. arenas: areneros en las cuatro esquinas"""
    def f(P):
        d1, d2 = P.lv == 0, P.lv < 2; r = RR; bv = .010 if d1 else 0; E = EMP/2; par = b.par
        for s in (1, -1):
            X = (s, 0, 0); b.larguero(P, s, [(-2.30, .60), (-2.30, .80), (-2.0, .95), (-1.15, .95), (-.95, .84), (.95, .84), (1.15, .95), (2.0, .95), (2.30, .80), (2.30, .60), (1.98, .60), (1.92, .74), (1.23, .74), (1.17, .42), (.95, .36), (-.95, .36), (-1.17, .42), (-1.23, .74), (-1.92, .74), (-1.98, .60)], 1.0, 1.09, 'bastidor', .012)
            for e in (1, -1):
                y = e*E; b.caja_grasa(P, s, y, r, 1.02, .30, .175, 'cofre', ancho=.21, alto=.19)
                for k in (1, -1): P.prism([(y+k*.215, .80), (y+k*.33, .80), (y+k*.30, .44), (y+k*.215, .44)], 'x', *par(s*1.04, s*1.15), 'bastidor', bv)
                b.ballesta(P, s, y, .41, 1.36, 8, .017, 1.14, .11, .0, 'muelle', True, True)  # ballesta colgada bajo la caja de grasa
                if d2: [(P.cyl((s*1.14, y+k*.62, .37), (s*1.14, y+k*.62, .66), .020, 8, 'bastidor'), P.cyl((s*1.14, y+k*.62, .425), (s*1.14, y+k*.62, .50), .058, 10, 'goma'), P.cyl((s*1.14, y+k*.62, .50), (s*1.14, y+k*.62, .52), .068, 10, 'bastidor'), P.cyl((s*1.14, y+k*.62, .34), (s*1.14, y+k*.62, .38), .045, 8, 'bastidor')) for k in (1, -1)]
                if d1: P.lathe((s*1.089, e*.52, .62), X, [(.135, 0), (.135, .012), (.10, .012), (.10, .001), (0, .001)], 20, 'negro')
                elif d2: P.cyl((s*1.085, e*.52, .62), (s*1.094, e*.52, .62), .12, 10, 'negro')
                if arenas: b.arenero(P, s, e*1.96, e*2.26, .50, .98, 1.10, 1.36, 'cofre', e*2.10, False, .4)
                elif d2: b.amortiguador(P, (s*1.18, e*2.06, .46), (s*1.18, e*2.06, .88), .04, 'cofre')
                if d2: P.tube([(s*1.30, y-.05, r+.12), (s*1.36, y-.10, r+.32), (s*1.30, y-.16, .95)], .013, 6, 'cable', bend=.05)
            # ---- ballesta secundaria, de hojas hacia arriba, y la caja central con su eje
            b.ballesta(P, s, 0, .845, 1.62, 10, .017, 1.22, .13, .03, 'muelle', False, True)
            if d2:
                for e in (1, -1): P.prism([(e*.70, .80), (e*.84, .80), (e*.80, 1.0), (e*.74, 1.0)], 'x', *par(s*1.13, s*1.30), 'bastidor', bv)
                P.box((s*1.05, -.30, .34), (s*1.26, .30, .66), 'cofre', bv); P.box((s*1.24, -.33, .635), (s*1.275, .33, .675), 'bastidor', 0); P.lathe((s*1.26, 0, .52), X, [(.085, 0), (.085, .03), (.05, .035), (.05, .06), (0, .062)], 14, 'bastidor'); P.prism([(-.06, .68), (.06, .68), (.045, 1.0), (-.045, 1.0)], 'x', *par(s*1.29, s*1.32), 'bastidor', 0); P.lathe((s*1.30, 0, .77), X, [(.075, 0), (.075, .05), (.05, .055), (0, .056)], 14, 'cofre')
                b.cilindro_freno(P, (s*1.12, .98, .74), (s*1.12, .72, .74), .075, 'cofre', .12)
        b.traviesas(P, (-2.22, 2.22), .60, .84, 1.02, .07); b.traviesas(P, (-.36, .36), .42, .80, 1.02, .08); P.cyl((0, 0, .5), (0, 0, 1.0), .22, 18, 'hierro'); b.zapatas(P, (-E, E), r); b.motores(P, (-E, E), r, (1, -1), .36)
    return f
def tapa(o, d0, d1, T, col='lamag', fondo_='oscuro'):
    """tapa de aireacion, sobre el sobretecho del centro"""
    P, Y = o.P, o.Y; P.box((-.50, Y(d0+.06), T-.01), (.50, Y(d1-.06), T+.10), fondo_, 0); P.prism([(-.70, T+.05), (-.56, T+.16), (.56, T+.16), (.70, T+.05), (.70, T+.035), (-.70, T+.035)], 'y', Y(d0), Y(d1), col, 0)
