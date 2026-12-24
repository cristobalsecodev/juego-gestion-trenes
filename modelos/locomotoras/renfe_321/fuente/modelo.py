"""Renfe serie 321, antes 2100 (Alco DL-500S): datos, textura y piezas propias. El trabajo lo hace el molde comun de unidades, en su modo locomotora.
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de los topes delanteros: el frente de la caja esta en d = F."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../../unidades/comun')
import atlas as at, unidad as u, locomotora as lo; from atlas import mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_321', carpeta='modelos/locomotoras/renfe_321', sal=SAL)
L, F, PIV, EJES, RR, W = 18.567, .58, 9.71, (-2.095, -.199, 2.095), .508, 1.494          # topes, ruedas y ancho, publicados; empate, el de la DL-500; lo demas, medido en foto
SEC_ = [(1.47, 1.40), (W, 1.46), (W, 3.72), (1.475, 3.80), (1.42, 3.89), (1.30, 3.98), (1.08, 4.075), (.80, 4.145), (.42, 4.20), (0, 4.216)]
def sec(lv): return SEC_ if lv == 0 else [SEC_[i] for i in ((0, 1, 2, 3, 4, 5, 6, 7, 9) if lv == 1 else (0, 1, 2, 3, 5, 7, 9))]
VE, AM = '#24453a', '#d9a11d'; B0, B1, A0, A1 = 2.06, 2.27, 2.66, 2.99                    # verde y amarillo; franjas baja y alta
# ================= FRENTE =================
f_ = lambda *p: [('f', x, z) for x, z in p]; LUNA = f_((.10, 3.07), (1.16, 3.09), (1.23, 3.16), (1.20, 3.55), (1.12, 3.63), (.10, 3.65)); aa = lambda v: np.clip(v*330+.5, 0, 1)
def pintura(X, D_, Z, A):
    c = np.broadcast_to(A.C['verde'], X.shape+(3,)).copy(); r = np.full(X.shape, .42, np.float32); ln = lambda p, q: p[0]+(q[0]-p[0])*(Z-p[1])/(q[1]-p[1])          # x de una recta a cada altura
    for a, b, (i0, i1), (e0, e1) in ((A0, A1, ((.37, A1), (.10, 1.58)), ((.63, A0), (.30, 1.58))), (B0, B1, ((.70, B1), (.38, 1.58)), ((.80, B0), (.60, 1.58)))):
        d = aa(X-ln(i0, i1)); q = np.maximum(np.minimum(aa(Z-a), d), np.minimum(np.minimum(d, aa(ln(e0, e1)-X)), aa(Z-1.58))*(Z < a+.02)); c = mix(c, A.C['amarillo_'], np.minimum(q, aa(b-Z)))
    c = mix(c, A.C['techo'], aa(Z-3.80)*np.clip((Z-3.78)/.06, 0, 1)); return c, r
def t_renfe(im, D_, e): texto(im, im.width/2, im.height*.86, 'RENFE', im.height*.72, '#e6c56a', b='Serif-Bold', an=.92, centro=True)
def t_num(im, D_, e): texto(im, im.width/2, im.height*.84, '321-046-5', im.height*.70, '#ddd4b4', an=.95, centro=True)
FR = u.Testero(SEC_, [(0, .36), (.012, .25), (.04, .15), (.09, .065), (.15, .02), (.22, 0)], lambda x, z: .075*x+.22*np.maximum(z-2.98, 0), dict(luna=LUNA), pintura, [(f_((0, 1.60), (0, 3.02)), False, 3)], zc=2.7, rotulos=[(t_renfe, 0, 2.70, .50, .16)])
# ================= TEXTURA =================
tx = lambda t, k=.66, col='#d9a11d', **o: (lambda im, D_, e: texto(im, 4, im.height*.82, t, im.height*k, col, **o))
def r_rombo(im, D_, e): w, h = im.size; D_.line([(w/2, 4), (w-4, h/2), (w/2, h-4), (4, h/2), (w/2, 4)], fill=(222, 200, 130), width=4); texto(im, w/2, h*.62, '120', h*.20, '#dec882', centro=True, an=.8)
def r_tabla(im, D_, e):
    w, h = im.size; D_.rectangle((2, 2, w-3, h-3), outline=(205, 190, 140), width=3)
    for k, t in enumerate(('PESO EN SERVICIO  111 t', 'FRENO  VACIO Y AIRE', 'LONGITUD  18,57 m')): texto(im, 9, h*(.30+.26*k), t, h*.13, '#cdbe8c', b='Sans-Regular')
ROT = {'numf': (.68, .13, 'verde', 420, t_num), 'renfe': (.98, .30, 'verde', 420, tx('RENFE', .70, b='Serif-Bold', an=.86)), 'num': (.76, .17, 'verde', 420, lambda im, D_, e: (texto(im, 4, im.height*.72, '321-046-5', im.height*.56, '#e6c56a'), D_.line((8, im.height*.88, im.width-8, im.height*.88), fill=(217, 161, 29), width=4))), 'c1': (.12, .17, 'verde', 420, tx('1')), 'c2': (.12, .17, 'verde', 420, tx('2')), 'rombo': (.26, .36, 'verde', 420, r_rombo), 'tabla': (.50, .24, 'verde', 420, r_tabla), 'gasoil': (.28, .08, 'verde', 420, tx('GASOIL', .60, an=.88)), 'agua': (.24, .08, 'verde', 420, tx('AGUA', .60, an=.88))}
A = at.Atlas('T_321', SAL, [(B0, B1, 'amarillo_'), (A0, A1, 'amarillo_')], ROT, base_lado='verde', z=(1.38, 3.90), largo=6.0, limpio=(1.62, 'techo'), lineas=[(z, 2, -.6) for z in (3.16, 3.30, 3.44, 3.58)]+[(3.72, 3, -1.)], techo='techo', zonas={'morro': (2000, 1900, lambda A, w, h: FR.pinta(A, w, h))},
    pal={'verde': (VE, .42, 0), 'amarillo_': (AM, .42, 0), 'blanco': (VE, .42, 0), 'techo': ('#4b4a45', .75, 0), 'faldon': (VE, .5, 0), 'bajos': ('#595246', .8, .1), 'bastidor': ('#3b3a34', .75, .1), 'interior': ('#8b9384', .7, 0), 'mesa': ('#3b413c', .6, 0), 'asiento': ('#33392f', .85, 0), 'cristal_': ('#5e6a68', .1, 0), 'reja': ('#5d5a4c', .7, .1)}, mugre=2.0, mugre_techo=1.8)
u.preparar(A); V, lamina, sin, cos, pi, rr, marco = u.V, u.lamina, u.sin, u.cos, u.pi, u.rr, u.marco
# ================= PIEZAS PROPIAS =================
def extremo(o, i):
    P, Y = o.P, o.Y; d1, d2 = P.lv == 0, P.lv < 2; nr = 4 if d1 else 2; B = V((0, F-L/2, 0)); f = lambda x, z, k=0.: (lambda w: V((x, FR(*w.T)[0][1]-k, z))+B)(FR.param(f_((abs(x), z))))
    # ---- traviesa saliente con la matricula ya pintada en el frente, delantal y costados del delantal
    xs = [-1.45, -1.25, -.7, 0, .7, 1.25, 1.45]; ft = lambda x: F+.075*abs(x)+(.10 if abs(x) > 1.4 else 0)
    for z0, z1, k in ((1.395, 1.585, .045),): P.loft([[(x, Y(ft(x)-k), z) for x in xs]+[(1.45, Y(F+.4), z), (-1.45, Y(F+.4), z)] for z in (z0, z1)], 'verde')
    u.r440.rotulo(P, 'numf', V((0, Y(F-.045)-.012, 1.49)), (1, 0, 0), (0, 0, 1), (0, -1, 0))
    q = [(-1.30, .24), (1.30, .24), (1.44, .60), (1.45, 1.41), (-1.45, 1.41), (-1.44, .60)]; g = lambda x: F+.02+.075*abs(x); [lamina(P, [(s*x, Y(g(x)), z) for x, z in ((0, .24), (1.30, .24), (1.44, .60), (1.45, 1.41), (0, 1.41))], 'verde', (s*.07, -1, 0)) for s in (1, -1)]
    [lamina(P, [(s*x, Y(g(x)+.03), z) for x, z in ((0, .24), (1.30, .24), (1.44, .60), (1.45, 1.41), (0, 1.41))], 'bastidor', (0, 1, 0)) for s in (1, -1)]
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); b = [(F+.12, 1.41), (F+.12, .60), (F+.13, .24), (F+.30, .24), (F+1.05, 1.41)]; T = lambda d, z: V((s*(1.45 if z > .5 else 1.30+(z-.24)*.4), Y(d), z)); lamina(P, [T(*p) for p in b], 'verde', X); lamina(P, [T(*p)-V((s*.03, 0, 0)) for p in b], 'bastidor', (-s, 0, 0))
        # ---- ventanilla de dos hojas y espejo
        if d2: P.box(S(F+.80, 3.06, -.02), S(F+.84, 3.62, .012), 'verde', 0); P.box(S(F+.38, 2.985, 0), S(F+1.30, 3.01, .03), 'verde', 0); P.box(S(F+.36, 3.665, 0), S(F+1.34, 3.69, .04), 'verde', 0)
        P.box(S(F+.70, 3.20, .05), S(F+.78, 3.54, .20), 'verde', .03 if d1 else 0); lamina(P, [S(F+.785, a, k) for a, k in ((3.23, .065), (3.23, .185), (3.51, .185), (3.51, .065))], 'mampara', (0, 1, 0))
        # ---- frente: faros bajos, pilotos, pasamanos, tomas de mando y limpiaparabrisas
        P.lathe(f(s*1.02, 1.95, -.01), (0, -1, 0), [(.125, 0), (.125, .035), (.105, .05), (.092, .03), (0, .04)] if d2 else [(.12, 0), (.12, .04), (0, .04)], 20, 'mampara'); P.lathe(f(s*1.02, 1.95, .008), (0, -1, 0), [(.088, 0), (.08, .02), (0, .032)], 16, '$faro')
        P.lathe(f(s*.98, 3.885, -.06), (0, -1, .15), [(.075, 0), (.075, .07), (.055, .085), (0, .09)], 14, 'optica')
        if d2:
            P.tube([f(s*.34, 1.86, 0), f(s*.34, 1.86, .06), f(s*.34, 2.86, .06), f(s*.34, 2.86, 0)], .013, 7 if d1 else 5, 'bastidor', bend=.03); P.tube([f(s*.62, 3.02, 0), f(s*.62, 3.02, .055), f(s*1.24, 3.02, .055), f(s*1.24, 3.02, 0)], .013, 7 if d1 else 5, 'bastidor', bend=.03)
            a, b = f(s*.66, 3.72, .02), f(s*.30, 3.36, .03); P.cyl(f(s*.66, 3.72, -.02), f(s*.66, 3.72, .04), .022, 8, 'negro'); P.tube([a, b], .009, 5, 'negro'); P.tube([f(s*.46, 3.54, .018), f(s*.17, 3.20, .018)], .010, 5, 'goma')
    if d2: P.lathe(f(.50, 2.84, 0), (0, -1, 0), [(.10, 0), (.10, .05), (.075, .07), (0, .075)], 16, 'amarillo_'); P.box(f(-.62, 2.42, 0)-V((.05, .06, .07)), f(-.62, 2.42, 0)+V((.05, .02, .07)), 'bastidor', .01); P.lathe(f(0, 3.02, 0), (0, -1, 0), [(.035, 0), (.035, .04), (0, .05)], 10, 'optroja')
    P.box((-.05, f(0, 3.36).y-.012, 3.08), (.05, f(0, 3.36).y+.10, 3.64), 'verde', 0) if d2 else None
    # ---- faro alto, bocina doble y antena
    p = f(0, 3.98, 0); P.cyl(p+V((0, .42, 0)), p+V((0, -.06, 0)), .20, 24, 'techo'); P.lathe(p+V((0, -.05, 0)), (0, -1, 0), [(.21, 0), (.21, .03), (.18, .04), (.165, .01), (.10, -.02), (0, -.03)] if d2 else [(.20, 0), (0, .01)], 24, 'mampara'); P.lathe(p+V((0, -.045, 0)), (0, -1, 0), [(.16, 0), (.10, .025), (0, .035)], 20, '$faro')
    if d2:
        P.cyl((.42, Y(F+.85), 4.15), (.42, Y(F+.85), 4.33), .025, 8, 'bastidor')
        for e, k in ((-1, .30), (1, .22)): P.lathe((.42, Y(F+.85), 4.36), (0, e, 0), [(.03, -.05), (.03, .10), (.045, k-.08), (.085, k), (.07, k-.01), (0, k-.10)], 14, 'bastidor')
    lo.topes(P, Y(F+.05), Y(0), 1.06, .975, 'bastidor', .28)
def puerta(o, s, d0, ancho, est=True):
    """puerta de acceso, dibujada y rehundida, con sus pasamanos, ventanita redonda y estribos"""
    P, Y = o.P, o.Y; d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(W+k), Y(d), z)); a, b = d0, d0+ancho; q = rr((a, 1.62), (b, 3.70), .05, 3 if d1 else 1)
    if not d2: lamina(P, [S(a+.18, z, .008) for z in (3.02, 3.50)]+[S(b-.18, z, .008) for z in (3.50, 3.02)], 'vidrio', X); return
    marco(P, q, S, -.004, .014, -.003, .003, 'negro'); marco(P, rr((a-.03, 1.59), (b+.03, 3.73), .06, 3 if d1 else 1), S, 0, .03, -.003, .012, 'verde')
    v = [((a+b)/2+.16*cos(t), 3.36+.16*sin(t)) for t in np.linspace(0, pi, 9 if d1 else 5)]+[((a+b)/2-.16, 3.02), ((a+b)/2+.16, 3.02)]; lamina(P, [S(d, z, .004) for d, z in v], 'vidrio', X); marco(P, v, S, -.004, .020, -.003, .010, 'goma'); P.box(S(a+.06, 2.56, 0), S(a+.18, 2.60, .035), 'inox', 0); P.cyl(S(a+.08, 2.58, 0), S(a+.08, 2.58, .05), .016, 8, 'inox')
    for d in (a-.10, b+.10): P.tube([S(d, 1.36, 0), S(d, 1.36, .055), S(d, 3.62, .055), S(d, 3.62, 0)], .015, 7 if d1 else 5, 'reja', bend=.04)
    if est: lamina(P, [S(d, z, .005) for d, z in ((a+.10, 1.80), (b-.10, 1.80), (b-.10, 2.0), (a+.10, 2.0))], 'negro', X); P.box(S(a+.08, 1.78, -.01), S(b-.08, 1.805, .045), 'reja', 0)
def extra(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; lo.extremos(o, extremo); H = lambda k: F+k; CL = L-2*F
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(W+k), Y(H(d)), z)); R = lambda k, d, z: u.r440.rotulo(P, k, S(d, z, .0016 if d2 else .008), (0, s, 0), (0, 0, 1), X); m = lambda d: d          # el radiador cae en el mismo extremo por los dos lados
        E = lambda a, b: tuple(sorted((m(a), m(b)))); [puerta(o, s, H(E(a, a+w)[0]), w, e) for a, w, e in ((1.43, .70, True), (10.85, .70, True), (CL-2.13, .70, True))]
        R('renfe', m(9.45), 2.46); R('num', m(9.45), 1.83); R('c1', 1.78, 2.44); R('c2', CL-1.78, 2.44); R('rombo', .62, 1.78); R('rombo', CL-.62, 1.78)
        if d2: R('tabla', 1.05, 1.76); R('tabla', CL-1.05, 1.76); R('gasoil', m(10.35), 1.52); R('agua', m(8.35), 1.52)
        if d2:
            for d in (2.35, 5.14, 8.06, 12.9, CL-2.35): d = m(d); P.box(S(d-.03, 1.46, -.01), S(d+.03, 3.74, .006), 'verde', 0); [P.bolt(S(d+e, z, .006), X, .009, 'verde') for e in (-.018, .018) for z in np.arange(1.52, 3.72, .115)] if d1 else None
            for z in (2.03, 2.30, 2.63, 3.02):                          # tapajuntas remachados entre las franjas
                for a, b in ((2.38, 10.68), (11.70, CL-2.38)): a, b = E(a, b); P.box(S(a, z-.018, -.01), S(b, z+.018, .007), 'amarillo_' if 2.27 < z < 2.32 or z < 2.05 else 'verde', 0); [P.bolt(S(d, z, .007), X, .008, 'verde') for d in np.arange(a+.08, b, .16)] if d1 else None
        # ---- rejillas: el radiador arriba y abajo en un extremo, y las lumbreras del motor
        for a, b, z0, z1, n, k in ((13.0, 15.0, 3.05, 3.66, 26, 0), (13.0, 15.0, 1.52, 1.98, 9, 1), (11.75, 12.85, 3.06, 3.66, 8, 1), (7.0, 10.6, 3.06, 3.66, 8, 1)):
            a, b = E(a, b); q = [(a, z0), (b, z0), (b, z1), (a, z1)]; lamina(P, [S(d, z, .003 if d2 else .008) for d, z in q], 'negro' if d2 else 'reja', X)
            if not d2: continue
            marco(P, q, S, -.004, .03, -.003, .012, 'verde')
            if k: [lamina(P, [S(a+.02, z, .004), S(b-.02, z, .004), S(b-.02, z+(z1-z0)/n*.72, .016), S(a+.02, z+(z1-z0)/n*.72, .016)], 'reja', X) for z in np.arange(z0+.01, z1-.03, (z1-z0)/n)]
            else: [lamina(P, [S(a+(b-a)*(j+.1)/n, z0+.01, .006), S(a+(b-a)*(j+.62)/n, z0+.01, .012), S(a+(b-a)*(j+.62)/n, z1-.01, .012), S(a+(b-a)*(j+.1)/n, z1-.01, .006)], 'reja', X) for j in range(n if d1 else n//2)]
        if d2:
            for d in (5.5, 12.5): p = S(m(d), 2.80, 0); P.lathe(p, X, [(.075, 0), (.075, .02), (.05, .03), (.05, .01), (0, .01)], 14, 'bajos')          # agujeros de izado
            a, b = E(10.72, 11.18)                                        # escala junto al deposito
            for d in (a, b): P.box((s*1.36, Y(H(d))-.02, .42), (s*1.44, Y(H(d))+.02, 1.40), 'bajos', 0)
            for z in (.45, .76, 1.08): P.box((s*1.30, Y(H(a)), z), (s*1.45, Y(H(b)), z+.03), 'bajos', 0)
    # ---- bajos: larguero, deposito de gasoil y agua, depositos de aire
    P.box((-1.38, Y(F+.5), 1.24), (1.38, Y(L-F-.5), 1.41), 'bastidor', 0); a, b = 6.95, 10.55; P.prism([(-1.40, 1.30), (-1.42, .62), (-1.20, .40), (1.20, .40), (1.42, .62), (1.40, 1.30)], 'y', Y(H(a)), Y(H(b)), 'bajos', .02 if d1 else 0)
    if d2:
        for s in (1, -1):
            for d in (a+.02, a+2.2, b-.02): P.box((s*1.40, Y(H(d))-.02, .60), (s*1.435, Y(H(d))+.02, 1.28), 'bajos', 0)
            P.cyl((s*1.40, Y(H(a+.45)), 1.02), (s*1.50, Y(H(a+.45)), 1.06), .06, 12, 'hierro'); P.cyl((s*1.41, Y(H(b-.5)), .95), (s*1.45, Y(H(b-.5)), .95), .05, 12, 'mampara'); P.box((s*1.05, Y(H(6.35)), .75), (s*1.36, Y(H(6.85)), 1.24), 'bajos', .01)
    # ---- techo: trampillas largas con sus nervios, ventilador del radiador y escape
    for a, b, w, z in ((2.6, 8.8, .78, 4.235), (9.1, 12.4, .78, 4.235)):
        P.box((-w, Y(H(a)), 4.05), (w, Y(H(b)), z), 'techo', .02 if d1 else 0)
        if d2: [P.box((-w-.10, Y(H(d))-.03, 4.03), (w+.10, Y(H(d))+.03, z+.014), 'techo', 0) for d in np.arange(a+.15, b, 1.2)]; [P.tube([(s*(w-.1), Y(H(d))-.07, z), (s*(w-.1), Y(H(d))-.07, z+.06), (s*(w-.1), Y(H(d))+.07, z+.06), (s*(w-.1), Y(H(d))+.07, z)], .010, 5, 'techo') for s in (1, -1) for d in (a+.6, b-.6)]
    P.lathe((0, Y(H(14.0)), 4.16), (0, 0, 1), [(.86, 0), (.86, .09), (.80, .11), (.78, .05), (0, .05)] if d2 else [(.86, 0), (.86, .09), (0, .09)], 32, 'techo')
    if d2: [P.viga((-.80*cos(k), Y(H(14.0))-.80*sin(k), 4.265), (.80*cos(k), Y(H(14.0))+.80*sin(k), 4.265), .024, .014, (0, 0, 1), 'bastidor', 0) for k in (np.arange(6)*pi/6 if d1 else np.arange(3)*pi/3)]
    P.box((-.42, Y(H(7.0)), 4.22), (.42, Y(H(7.7)), 4.32), 'oxido', .02 if d1 else 0); P.box((-.36, Y(H(7.06)), 4.318), (.36, Y(H(7.64)), 4.324), 'negro', 0)
# ================= MAQUINA =================
CAB = [(F+.40, F+1.28, 3.04, 3.64), (L-F-1.28, L-F-.40, 3.04, 3.64)]
M = u.Coche('', E1=L/2, E2=L/2, piv=(-PIV/2, PIV/2), sec=sec, loco=True, morro0=F, za=1.46, zb=3.72, zt=3.80, ini=F+.36, fin=L-F-.36, motor=True, cabina=True, radio=RR, ejes=EJES, gap=0, zgap=1.0, ven=(CAB, CAB), cortes=[F+4.6, F+8.7, F+12.8], morro=FR, vidrios=dict(luna='hueco'), mando=F+.55, zcab=1.95, zc=3.85, ze=1.06, int0=None, r_ven=.05, marco='goma', bogie=lambda P: lo.bogie_alco(P, EJES, RR), extra=extra)
DATOS = dict(id='renfe_321', nombre='Renfe serie 321', tipo='diesel', potencia_kw=1590, esfuerzo_arranque_kn=258, velocidad_max_kmh=120, masa_t=111, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=950000, alquiler_mensual=15000, mantenimiento_km=2.6, notas='Alco DL-500S, antes serie 2100; 80 unidades entre 1965 y 1971. Publicado: 18,567 m, 111 t, 1 590 kW, 120 km/h y ruedas de 1 016 mm. El esfuerzo de arranque es el publicado para la DL-500 de exportación (58 025 libras). La distancia entre pivotes está medida en una foto. Los precios son provisionales para el juego.')
R9, X1 = (1500, 900), [('', 0)]
VISTAS = {'tres_cuartos': ((-8.8, -7.6, 2.7), (-.3, 5.8, 2.1), 40, R9, X1, 0), 'morro': ((-4.6, -4.4, 2.6), (-.1, .9, 2.25), 36, R9, X1, 0), 'frente': ((0, -30, 2.2), (0, 0, 2.2), 135, (1000, 950), X1, 0), 'o_lateral': ((-60, L/2, 2.2), (0, L/2, 2.2), 19.4, (1900, 480), X1, 0), 'bogie': ((-5.6, 1.6, 1.3), (-1.0, 4.4, .95), 36, R9, X1, 0), 'techo': ((-7.5, -3, 9.5), (0, 7.5, 3.4), 36, R9, X1, 0), 'costado': ((-6.4, 8.6, 2.6), (-1.4, 13.2, 2.4), 34, R9, X1, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: lo.ficha(U, 'locomotoras/renfe_321', DATOS)
    if todo or 'modelo' in a: u.generar(U, [M], a)
    if todo or 'verificar' in a: lo.verificar(U, M, 'locomotoras/renfe_321', 2*W, 4.216)
    if 'render' in a: u.vistas(U, [M], VISTAS, a)
if __name__ == '__main__': main()
