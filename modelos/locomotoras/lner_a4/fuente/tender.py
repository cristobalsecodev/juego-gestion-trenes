"""Tender con pasillo de la A4 60007: cuatro ejes en bastidor rigido, repartidos en dos grupos para que el juego lo guie como un vagon. El pasillo va por la derecha y sale al centro del testero, con su fuelle y el ojo de buey que le da luz.
Mismas medidas y ordenes que modelo.py. El costado se pinta una vez para cada lado; el leon mira siempre hacia delante."""
from comunes import *
from modelo import ARCO, arco
import modelo as M
D0, D1 = 14.100, 21.560; W, ZB, ZL = 1.300, 1.310, 3.330          # caja del tender, enganche, semiancho, canto de abajo y arranque de la curva de arriba
LT = LARGO-BAR; EJ1, EJ2 = (EJES_T[0]+EJES_T[1])/2, (EJES_T[2]+EJES_T[3])/2
Q0 = D0-.02                                                               # d donde empieza el costado de la hoja de texturas
PERF = [(W, 1.31), (W, ZL-.035), (1.292, ZL), (1.268, 3.370), (1.225, 3.408), (1.130, 3.468), (1.000, 3.540)]          # costado y curva negra de arriba
def lado(L, i):
    a, e, z0, z1 = 14.640-Q0, 21.285-Q0, 1.470, 3.175; q = m.arco([((a+e)/2, z0), (a, z0), (a, z1), (e, z1), (e, z0), ((a+e)/2, z0)], [0]+[.10]*4+[0], 6)
    L.trazo(q, .074, BLANCO, True); L.trazo(q, .054, NEGRO, True); L.banda(ZL-.006, 4, NEGRO, r=.4); L.banda(1.2, 1.318, NEGRO, r=.4)
    L.remaches((.1, 1.36), (21.5-Q0, 1.36), .15, 2, .8); [L.linea([(k, 1.3), (k, 3.33)], 1, -.45) for k in (2.80, 5.17)]; L.linea([(.4, ZL-.045), (7.4, ZL-.045)], 1, -.6); pega(L, i, (espejo(leon), leon)[i], 17.93-Q0, 2.355, .76, .715, AZUL)
def leon(im, D, e):
    """emblema de 1949: el leon sobre la rueda, copiado a mano de las fotos. Mira a la derecha"""
    w, h_ = im.size; f = lambda x, y: ((x-195)/1020*w*.97+w*.015, (y-(x-195)*.072-215)/1885*h_*.96+h_*.02); q = lambda pts, col: h.poli(im, [f(*k) for k in pts], col)
    T = [2*pi*k/60 for k in range(60)]; el = lambda r: [(720+280*r*cos(t), 1560+20*r*cos(t)+520*r*sin(t)) for t in T]
    q(el(1.02), '#e8e6dc'); q(el(.94), '#b5302c'); q(el(.80), '#e8e6dc'); q(el(.765), '#7d1f20')
    for k in range(12): t = 2*pi*k/12; n = t+pi/2; q([(720+280*r*cos(t)+g*cos(n)*280, 1560+20*r*cos(t)+520*r*sin(t)+g*sin(n)*520) for r, g in ((.18, .075), (.78, .030), (.78, -.030), (.18, -.075))], '#c9423c' if k % 2 else '#e2ddd0')
    q(el(.24), '#e8e6dc'); q(el(.14), '#b5302c')
    A = '#e3b41e'; cola = [(440, 850), (385, 800), (345, 720), (322, 620), (320, 520), (340, 430), (385, 345), (450, 285), (530, 250), (610, 246), (675, 275), (718, 330), (730, 395), (712, 450), (670, 485), (600, 492)]
    for a, c_ in zip(cola, cola[1:]): v_ = np.subtract(c_, a); n = np.array([-v_[1], v_[0]])/np.hypot(*v_)*23; q([tuple(np.array(a)+n), tuple(np.array(c_)+n), tuple(np.array(c_)-n), tuple(np.array(a)-n)], A); q([(c_[0]+23*cos(t), c_[1]+23*sin(t)) for t in T[::6]], A)
    q([(610, 452), (570, 440), (535, 500), (455, 572), (490, 592), (565, 592), (612, 530), (690, 505)], A)
    q([(890, 268), (930, 270), (932, 315), (975, 330), (1020, 385), (1030, 430), (1010, 450), (985, 455), (995, 500), (1018, 560), (1000, 610), (1005, 650), (1050, 740), (1062, 850), (1050, 930), (1070, 1100), (1100, 1280), (1110, 1325), (1160, 1340), (1190, 1385), (1190, 1402), (1060, 1395), (1000, 1250), (945, 1090), (895, 1000), (780, 950), (650, 890), (590, 920), (560, 1000), (480, 1080), (360, 1180), (360, 1270), (395, 1290), (400, 1342), (270, 1342), (250, 1270), (270, 1110), (320, 1095), (400, 980), (430, 830), (560, 760), (700, 715), (820, 715), (800, 600), (795, 420), (820, 340), (860, 290)], A)
    for a in ((820, 700, 1040, 790), (850, 640, 1010, 700), (850, 480, 900, 660)): n = 9; q([(a[0], a[1]-n), (a[2], a[3]-n), (a[2], a[3]+n), (a[0], a[1]+n)], '#a9761a')
    q([(1000, 520), (1050, 540), (1078, 550), (1045, 560), (1010, 545)], '#b5302c')
    q([(195, 1345), (1215, 1418), (1215, 1722), (195, 1672)], '#e8e6dc'); q([(222, 1383), (1188, 1450), (1188, 1690), (222, 1636)], '#15161a'); x, y = f(705, 1536+36); al = h_*.073; h.texto(im, x, y+al*.5, 'BRITISH RAILWAYS', al, '#ecebe2', an=.80, b='Sans-Bold', centro=True)
def espejo(fn):
    def f(im, D, e):
        from PIL import Image, ImageDraw, ImageOps
        k = im.copy(); fn(k, ImageDraw.Draw(k), e); im.paste(ImageOps.mirror(k))
        w, h_ = im.size; g = lambda x, y: (w-((x-195)/1020*w*.97+w*.015), (y-(x-195)*.072-215)/1885*h_*.96+h_*.02); h.poli(im, [g(*k) for k in ((222, 1383), (1188, 1450), (1188, 1690), (222, 1636))], '#15161a'); x, y = g(705, 1572); al = h_*.073; h.texto(im, x, y+al*.5, 'BRITISH RAILWAYS', al, '#ecebe2', an=.80, b='Sans-Bold', centro=True)
    return f
H = h.Hoja('T_A4T', AQUI+'/salida', D1-Q0+.02, (1.20, 3.40), pal=PAL, color='azul', lado=lado, c_techo='negro', semitecho=.3, rotulos={'aviso': M.ROT['aviso']}, mugre=.45, mugre_techo=.6, K=544, KT=60); m.preparar(H); v.preparar(m)
def carbon(o, zb):
    """monton de carbon: un relieve con bultos, mas alto hacia atras, y trozos sueltos encima"""
    P, lv = o.P, o.lv; nx, ny = ((26, 58), (12, 24), (4, 6))[lv]; X = np.linspace(-.97, .97, nx+1); D = np.linspace(15.32, 19.70, ny+1); rng = np.random.default_rng(7); R = rng.normal(size=(ny+1, nx+1)); base = lambda x, d: zb+.62*np.exp(-((d-18.2)/1.9)**2)*(1-.50*(x/.97)**2)+.05*(1-(x/.97)**2)
    Z = np.array([[base(x, d) for x in X] for d in D])+R*(.034, .03, 0)[lv]; jx = rng.normal(size=R.shape)*(.018 if lv == 0 else 0); jx[:, (0, -1)] = 0
    for j in range(ny):
        for i in range(nx):
            q = [(X[a]+jx[k, a], o.Y(D[k]), Z[k, a]) for k, a in ((j, i), (j, i+1), (j+1, i+1), (j+1, i))]; col = 'carbon' if (i*7+j*3) % 5 else 'carbon_o'
            for t in ((0, 1, 2), (0, 2, 3)): m.lamina(P, [q[k] for k in t], col, (0, 0, 1))
    if lv == 0:
        for _ in range(760):          # terrones: cubos deformes, sin las caras que quedan enterradas
            x, d = rng.uniform(-.92, .92), rng.uniform(15.4, 19.65); k = rng.uniform(.030, .062); w = np.linalg.qr(rng.normal(size=(3, 3)))[0]; g = rng.uniform(.65, 1.15, 3)*k; O = np.array((x, o.Y(d), base(x, d)+k*.5)); q = np.array([[a, e, i] for a in (-1, 1) for e in (-1, 1) for i in (-1, 1)])*g*(1+rng.uniform(-.28, .28, (8, 3))); q = q@w+O
            for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                n = q[list(f)].mean(0)-O
                if n[2] > -.35*k: [m.lamina(P, [V(q[f[i]]) for i in t], ('carbon', 'carbon_o')[f[0] == 2], V(n)) for t in ((0, 1, 2), (0, 2, 3))]
def dibuja(o):
    o.Y = lambda d: d-OT          # d se sigue midiendo desde los topes de la maquina
    P, d1, d2, lv, Y = o.P, o.d1, o.d2, o.lv, o.Y; bv = .008 if d1 else 0; n = 8 if d1 else 5; C, tex = o.C, m.tex
    # costado: chapa azul con la curva negra de arriba, que se afina hacia dentro
    pf = PERF if d2 else [PERF[0], PERF[1], PERF[3], PERF[-1]]; ang = [(1, 0)]*2+[(.95, .30), (.75, .66), (.55, .83), (.50, .87), (.48, .88)]; ang = ang if d2 else [ang[0], ang[1], ang[3], ang[-1]]; ne = tex.sw('techo')
    DS = [14.50]+list(np.linspace(14.50, D1, (9, 4, 2)[lv]))[1:]; fr = [(D0, ZB), (D0, 2.86), (14.112, 2.915), (14.15, 2.955), (14.21, 2.970), (14.36, 2.975), (14.41, 2.995), (14.435, 3.045), (14.445, 3.22), (14.462, 3.27), (14.50, PERF[1][1])] if d2 else [(D0, ZB), (D0, 2.97), (14.44, 2.98), (14.50, PERF[1][1])]
    for s in (1, -1):
        i = 0 if s > 0 else 1; chapa(o, s, [(D1, ZB), (D1, PERF[1][1])]+fr[::-1], x=W, uv=lambda d, z: tex.uv_lado(d-Q0, z, i))
        for a, e in zip(DS, DS[1:]):
            for j in range(1, len(pf)-1): q = [(a, j), (e, j), (e, j+1), (a, j+1)]; C.cara([(s*pf[k][0], Y(d), pf[k][1]) for d, k in q], [V((s*ang[k][0], 0, ang[k][1])) for _, k in q], [tex.uv_lado(d-Q0, pf[k][1], i) if pf[k][1] < ZL+.01 and j == 1 else ne for d, k in q])
        P.loft([[V((s*x, Y(d), z)) for x, z in ((1.000, 3.540), (.975, 3.548), (.975, 2.60), (1.0, 2.60))] for d in (15.0, D1-.03)], 'techo')
        # faldon metalico entre el arco de delante y el costado
        q = [(1.297, 3.440)]+[(x, arco(x)-.012) for x in ((1.29, 1.205, 1.05, .8) if d2 else (1.29, .8))]; w = [(1.299, 3.310), (1.27, 3.372), (1.20, 3.424), (1.10, 3.488), (.99, 3.55)]; w = w if d2 else w[:2]+w[-1:]
        P.loft([[V((s*(a[0]*k+e[0]*(1-k)), Y(d), a[1]*k+e[1]*(1-k))) for a, e in zip(q, w)] for d, k in ((14.56, 1), (14.75, .88), (14.95, .60), (15.20, .25), (15.55, 0))[::1 if d1 else 2]], 'techo', False, False, s < 0)
        if d2: p.asa(P, (s*W, Y(14.36), 1.46), (s*W, Y(14.36), 2.80), (s, 0, 0), .06, .015, 'biela'); p.asa(P, (s*1.16, Y(D1), 1.55), (s*1.16, Y(D1), 2.72), (0, 1, 0), .06, .014, 'negro')
    # frente: arco alto pegado al techo de la cabina, con la boca del pasillo y la puerta de la carbonera
    Kf = [(1.297, 3.425)]*d2+[(x, arco(x)-.012) for x in ((1.29, 1.205, 1.05, .8, .5, .23, 0) if d2 else (1.29, .8, 0))]; Kf = Kf+[(-a, z) for a, z in Kf[-2::-1]]
    P.loft([[V((x, Y(d), z)) for x, z in Kf]+[V((x*.955, Y(d), z-.055)) for x, z in Kf[::-1]] for d in (14.50, 14.60)], 'negro'); P.loft([[V((x, Y(14.58), z)) for x, z in Kf[1:-1]], [V((x*.93, Y(15.12), z-.045)) for x, z in Kf[1:-1]]], 'techo', False, False, True)
    q = [(x*.93, z-.045) for x, z in Kf[1:-1]]; P.prism([(-.99, 1.5)]+q[::-1]+[(.99, 1.5)] if q[0][0] > 0 else q, 'y', *b.par(Y(15.10), Y(15.14)), 'mate', 0)
    P.box((-1.285, Y(D0), 1.33), (1.285, Y(15.12), 1.45), 'mate', 0); P.box((-1.285, Y(14.98), 1.45), (1.285, Y(15.02), 2.72), 'negro', 0); P.box((-1.285, Y(14.60), 1.45), (-.62, Y(15.10), 2.95), 'negro', bv)
    if d2: P.box((-.32, Y(14.955), 1.50), (.42, Y(14.98), 2.35), 'mate', bv); [P.lathe((x, Y(14.97), z), (0, -1, 0), [(.08, 0), (.08, .03), (.02, .04), (0, .04)], n+2, 'laton') for x, z in ((.75, 2.45), (.98, 2.45))]; P.prism([(.36*cos(a)-.30, 3.02+.44*sin(a)) for a in np.linspace(0, pi, 9)]+[(-.66, 2.7), (.06, 2.7)], 'y', *b.par(Y(15.085), Y(15.10)), 'carbon_o', 0)
    # carbonera, mamparo trasero, depositos y boca de llenado
    P.box((-.98, Y(15.12), 2.60), (.98, Y(19.72), 2.66), 'carbon_o', 0); carbon(o, 3.05 if lv < 2 else 3.12); mq = [(.985, 3.545), (.80, 3.635), (.5, 3.735), (.23, 3.780), (0, 3.792)] if d2 else [(.985, 3.545), (.5, 3.735), (0, 3.792)]; mq = mq+[(-a, z) for a, z in mq[-2::-1]]
    P.prism([(.985, 2.6)]+mq+[(-.985, 2.6)], 'y', *b.par(Y(19.72), Y(19.755)), 'mate', 0); P.loft([[V((x, Y(d), z)) for x, z in mq]+[V((x*.965, Y(d), z-.03)) for x, z in mq[::-1]] for d in (19.68, 19.80)], 'negro') if d2 else None
    P.box((-.98, Y(19.75), 2.95), (.98, Y(D1-.03), 3.18), 'mate', 0)
    for s in (1, -1): P.lathe((s*.60, Y(19.76), 3.24), (0, 1, 0), [(.300, 0), (.300, 1.08), (.270, 1.17), (.17, 1.22), (0, 1.235)], (22, 12, 7)[lv], 'techo')
    if d2:
        P.loft([[V((.27*k*cos(a), Y(20.62)+.40*k*sin(a), z)) for a in np.linspace(0, 2*pi, 22 if d1 else 11)[:-1]] for z, k in ((3.18, .86), (3.40, .86), (3.40, 1), (3.435, 1), (3.448, .92))], 'techo'); P.lathe((0, Y(20.62), 3.445), (0, 0, 1), [(.05, 0), (.05, .03), (.02, .035), (.02, .07), (0, .072)], n, 'hierro'); P.box((-.14, Y(20.97), 3.40), (.14, Y(21.06), 3.47), 'hierro', bv); P.viga((-.12, Y(20.62), 3.475), (.12, Y(20.62), 3.475), .022, .022, (0, 0, 1), 'hierro', 0)
        P.box((-.96, Y(21.02), 3.185), (.96, Y(D1-.03), 3.20), 'reja_o', 0); [P.box((-.96, Y(d-.006), 3.20), (.96, Y(d+.006), 3.215), 'techo', 0) for d in np.arange(21.05, 21.5, .045)] if d1 else None
    # testero trasero, en arco, con el fuelle, el ojo de buey, estribos y soportes de farol
    kt = [(W-.004, ZB), (W-.004, ZL-.03)]+[(1.225, 3.40), (1.05, 3.53), (.80, 3.655), (.5, 3.755), (.23, 3.80), (0, 3.812)] if d2 else [(W-.004, ZB), (W-.004, ZL-.03), (.8, 3.655), (0, 3.812)]; kt = kt+[(-a, z) for a, z in kt[-2::-1]]
    P.prism(kt, 'y', *b.par(Y(D1-.025), Y(D1)), 'azul', 0); P.prism([(x*.995, z-.006) for x, z in kt], 'y', *b.par(Y(D1-.034), Y(D1-.024)), 'mate', 0)
    f = m.arco([(-.46, 1.24), (-.46, 3.42), (.46, 3.42), (.46, 1.24)], [0, .30, .30, 0], (5, 3, 1)[lv]); mt = LARGO-D1-.02
    for k, (a, e, g, col) in enumerate(((0, .035, 1.03, 'negro'), (.035, mt-.05, .93, 'goma'), (mt-.05, mt-.02, 1.0, 'hierro'))) if d2 else ((0, (0, .06, 1., 'goma')),): q = [(x*g, 2.33+(z-2.33)*(g*.5+.5)) for x, z in f]; P.prism(q, 'y', Y(D1+a) if a else Y(D1), Y(D1+min(e, .075)), col, 0)
    P.prism([(x*.80, 2.30+(z-2.33)*.90) for x, z in f], 'y', *b.par(Y(D1+.076), Y(D1+.080)), 'carbon_o', 0)
    if d2:
        q = V((-.900, Y(D1), 2.985)); P.lathe(q, (0, 1, 0), [(.185, -.01), (.190, .012), (.180, .022), (.162, .022), (.158, .006)], 26 if d1 else 12, 'laton', False); P.lathe(q, (0, 1, 0), [(.160, .006), (0, .006)], 26 if d1 else 12, 'vidrio')
        for x, z in ((-.80, 2.45), (-.80, 1.95), (.80, 2.45), (.80, 1.95), (.80, 2.95)): P.box((x-.11, Y(D1), z), (x+.11, Y(D1+.075), z+.018), 'negro', bv)
        for x, z in ((-.62, 1.52), (.62, 1.52), (.62, 3.10)): P.box((x-.025, Y(D1), z), (x+.025, Y(D1+.05), z+.02), 'negro', 0); P.box((x-.020, Y(D1+.035), z), (x+.020, Y(D1+.05), z+.13), 'negro', 0)
        p.rotulo(P, 'aviso', (.70, Y(D1)+.003, 3.22), (-1, 0, 0), (0, 0, 1), (0, 1, 0))
    # traviesa trasera, topes y enganche
    P.box((-1.22, Y(D1-.16), .80), (1.22, Y(D1-.02), 1.31), 'negro', bv); yf = Y(LARGO)
    for s in (1, -1):
        x = s*.870; N = 28 if d1 else 14 if d2 else 9; y = Y(D1-.02); L_ = yf-y; P.box((x-.17, y-.01, ZE-.17), (x+.17, y+.018, ZE+.17), 'negro', bv) if d2 else None; P.lathe((x, y, ZE), (0, 1, 0), [(.13, 0), (.115, .025), (.105, L_*.55)] if d2 else [(.12, 0), (.10, L_*.55)], N, 'negro'); P.lathe((x, yf-.055, ZE), (0, 1, 0), [(.05, -.03), (.12, -.012), (.215, 0), (.230, .010), (.230, .026), (.215, .036), (.12, .050), (0, .055)] if d2 else [(.23, 0), (.23, .03), (0, .055)], N, 'pulido')
    if d2: P.prism([(Y(D1-.03), ZE-.05), (Y(D1+.02), ZE-.05), (Y(D1+.06), ZE-.02), (Y(D1+.065), ZE+.05), (Y(D1+.03), ZE+.07), (Y(D1+.02), ZE+.03), (Y(D1-.03), ZE+.04)], 'x', -.028, .028, 'hierro', bv); P.tube([(-.04, Y(D1+.03), ZE-.02), (-.05, Y(D1+.04), ZE-.35), (.05, Y(D1+.04), ZE-.35), (.04, Y(D1+.03), ZE-.02)], .018, n, 'hierro', bend=.04); [P.tube([(x, Y(D1-.02), .92), (x, Y(D1+.05), .90), (x+.02, Y(D1+.055), .55), (x+.12, Y(D1+.04), .48), (x+.20, Y(D1+.02), .56)], r_, n, 'goma', bend=.08) for x, r_ in ((-.40, .030), (.30, .022))]
    # bastidor: placas por fuera de las ruedas, con sus huecos, y viga de union
    for s in (1, -1):
        q = [(14.24, 1.30), (14.24, .92), (14.60, .70), (14.95, .66)]
        for k, d in enumerate(EJES_T): q += [(d-.24, .66), (d-.17, .40), (d-.13, .40), (d-.13, .86), (d+.13, .86), (d+.13, .40), (d+.17, .40), (d+.24, .66)]+([((d+EJES_T[k+1])/2-.16, .92), ((d+EJES_T[k+1])/2+.16, .92)] if k < 3 and d2 else [])
        q += [(20.55, .66), (20.80, .86), (21.42, .86), (21.42, 1.30)]; q = q if d2 else [(14.24, 1.30), (14.6, .68), (20.6, .66), (21.42, .9), (21.42, 1.30)]; pts = [(Y(a), z) for a, z in q]
        for e, x in ((s, 1.045), (-s, 1.015)):
            for t in m.tessellate_polygon([[V((*k, 0)) for k in pts]]): m.lamina(P, [(s*x, *pts[i]) for i in t], 'bastidor', (e, 0, 0))
        P.loft([[V((s*x, *k)) for k in pts] for x in (1.015, 1.045)], 'bastidor', caps=False); P.box((s*1.00, Y(14.16), 1.255), (s*1.285, Y(D1-.05), 1.312), 'negro', 0)
        if d2:
            [P.box((s*1.045, Y(d-.02), .92), (s*1.20, Y(d+.02), 1.26), 'bastidor', 0) for d in (14.40, 16.02, 17.66, 19.30, 20.9)]; [P.bolt((s*1.045, Y(d+k), z), (s, 0, 0), .013, 'bastidor') for d in EJES_T for k in (-.20, .20) for z in (.72, .82, .92)] if d1 else None
            P.tube([(s*1.20, Y(15.0), .985), (s*1.20, Y(20.9), .985)], .016, n, 'hierro'); P.box((s*1.10, Y(15.95), .285), (s*1.125, Y(21.0), .335), 'bastidor', 0); [P.viga((s*1.112, Y(d), .30), (s*1.06, Y(d-.10), .95), .045, .022, (s, 0, 0), 'bastidor', 0) for d in (16.05, 17.62, 19.30, 20.88)]          # tirante del freno
            for zz in (.42, .76): P.box((s*1.04, Y(14.18), zz), (s*1.29, Y(14.54), zz+.022), 'tira', bv); P.box((s*1.04, Y(14.18), zz), (s*1.06, Y(14.54), zz+.14), 'cofre', 0)
            [P.box((s*1.04, Y(d-.012), .40), (s*1.08, Y(d+.012), 1.26), 'cofre', 0) for d in (14.20, 14.52)]; p.deposito(P, (s*.66, Y(20.70), .72), (s*.66, Y(21.30), .72), .14, 'cofre', 14)
    P.box((-1.0, Y(14.26), 1.00), (1.0, Y(D1-.06), 1.32), 'mate', 0); P.box((-.60, Y(14.30), .70), (.60, Y(14.60), 1.05), 'mate', bv); P.box((-.09, Y(BAR), ZE-.06), (.09, Y(14.75), ZE+.06), 'hierro', bv); P.box((-1.10, Y(13.78), 1.30), (1.10, Y(14.16), 1.325), 'tira', 0)
    if d2:          # toma de agua en marcha y sus tubos, entre las ruedas
        P.box((-.28, Y(18.75), .35), (.28, Y(19.75), .62), 'mate', bv); P.prism([(Y(18.70), .52), (Y(19.05), .24), (Y(19.35), .22), (Y(19.35), .52)], 'x', -.16, .16, 'cofre', bv)
def bogie(P):
    """dos ejes con sus cajas y ballestas, que van por fuera de la placa del bastidor. Origen entre los dos, a la altura de los ejes"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; e = (EJES_T[1]-EJES_T[0])/2
    for s in (1, -1):
        for y in (-e, e):
            P.box((s*1.00, y-.125, RT-.185), (s*1.150, y+.125, RT+.165), 'cofre', bv)
            if not d2: P.box((s*1.05, y-.45, .98), (s*1.14, y+.45, 1.08), 'bastidor', 0); continue
            P.box((s*1.145, y-.095, RT-.15), (s*1.195, y+.095, RT+.115), 'hierro', .02 if d1 else 0); P.box((s*1.190, y-.05, RT-.02), (s*1.205, y+.05, RT+.06), 'cofre', .004 if d1 else 0); [P.bolt((s*1.195, y+a, RT+c_), (s, 0, 0), .012, 'hierro') for a in (-.075, .075) for c_ in (-.12, .085)] if d1 else None
            b.ballesta(P, s, y, RT+.30, .98, 8, .016, 1.105, .085, .085, 'bastidor'); P.box((s*1.07, y-.05, RT+.16), (s*1.14, y+.05, RT+.32), 'bastidor', 0); [P.cyl((s*1.105, y+k, RT+.22), (s*1.105, y+k, RT+.60), .018, 7 if d1 else 4, 'hierro') for k in (-.47, .47)]; P.box((s*1.02, y-.20, .375), (s*1.06, y+.20, .425), 'bastidor', bv)
def mas(o, T):
    Bs = [T.pieza('Bogie_1', bogie, Matrix.Translation((0, 0, -RT)))]; Bs.append(T.copia('Bogie_2', Bs[0])); e = (EJES_T[1]-EJES_T[0])/2; w = T.pieza('Eje_1', v.libre(RT, 0, 1.02)); E = [w]+[T.copia(f'Eje_{i}', w) for i in (2, 3, 4)]
    for q, d in zip(Bs, (EJ1, EJ2)): q.parent = T.root; q.location = (0, o.Y(d), RT)
    for i, k in enumerate(E): k.parent = Bs[i//2]; k.location = (0, (-e, e)[i % 2], 0); T.ejes.append((k, 1, 'Ruedas_avance'))
U = m.Maquina('LNER_A4_Tender', 'modelos/locomotoras/lner_a4', AQUI+'/salida', H, LT, W, 3.812, [], dibuja, mas=mas, ze=ZE, E1=OT-BAR, E2=LARGO-OT, animas={'Ruedas_avance'}, maximo=(70000, 22000, 6000))
if __name__ == '__main__':          # lo llama conjunto.py
    a = sys.argv[1:]
    if not a or 'textura' in a: H.pintar()
    if not a or 'modelo' in a: m.generar(U, a)
