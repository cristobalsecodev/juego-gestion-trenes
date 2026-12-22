"""Vehiculos militares sin armamento para cargar en una plataforma: tres Pegaso 3046 (lona, aljibe y grua) y un Jeep.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, morro hacia -Y, Z = 0 en el suelo (el piso del vagon). Origen en el centro del vehiculo."""
import bpy, os, sys, math, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente'))
import comun as co; from mathutils import Vector as V, Matrix
tex = co.cargar('texturas_militar', AQUI+'/texturas.py'); P3 = co.P3; sin, cos, pi = math.sin, math.cos, math.pi; G, B, L = '@rojo', '@sucio', '@int'     # verde, bajos, lona

def rotulo(P, k, a, b, c, d, out): P.chapa(a, b, c, d, 1, 1, '#uv', out, [(*tex.uv_rect(tex.ROT[k], u, v), 0) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
def tapa(P, o, s, prof, n, col, e):
    """disco de rueda: superficie abierta, asi que se orienta a mano. e = 1 si mira hacia el lado s, -1 si mira al contrario"""
    i = len(P.f); P.lathe(o, (s, 0, 0), prof, n, col, False); f = P.M.to_3x3() @ V((s*e, 0, 0))
    for j in range(i, len(P.f)):
        a, b, c = (V(P.v[k]) for k in P.f[j][:3]); P.ab.add(P.pr[j]); P.f[j] = P.f[j] if (b-a).cross(c-b).dot(f) > 0 else P.f[j][::-1]
def rueda(P, x, y, r, w, llanta, tacos, s):
    """rueda con el eje en X, vista desde el lado s"""
    a = x-s*w/2; k = r-llanta
    if P.lv == 2:
        n = 30 if r > .5 else 22; P.lathe((a, y, r), (s, 0, 0), [(llanta, .06*w), (r, .1*w), (r, .9*w), (llanta, .94*w)], n, 'goma', False); tapa(P, (a, y, r), s, [(llanta, .94*w), (0, .8*w)], n, G, 1); tapa(P, (a, y, r), s, [(0, .1*w), (llanta, .06*w)], n, B, -1); return
    P.lathe((a, y, r), (s, 0, 0), [(llanta, .03*w), (r-.25*k, 0), (r-.04, .12*w), (r-.012, .25*w), (r-.012, .75*w), (r-.04, .88*w), (r-.25*k, w), (llanta, .97*w)], 26 if r > .5 else 20, 'goma', False)
    tapa(P, (a, y, r), s, [(llanta+.004, .95*w), (llanta-.02, .90*w), (llanta*.80, .70*w), (llanta*.48, .74*w), (llanta*.44, .98*w), (llanta*.30, 1.06*w), (0, 1.07*w)], 18, G, 1); tapa(P, (a, y, r), s, [(0, .1*w), (llanta, .1*w)], 14, B, -1)
    if P.lv == 0:
        for i in range(tacos):                                    # tacos alternos
            t = 2*pi*i/tacos; e = 1 if i % 2 else -1; R = Matrix.Rotation(t, 3, 'X'); c = V((x+e*w*.205, y, r))+R @ V((0, 0, r-.011)); h = V((w*.20, r*pi/tacos*.80, .011)); P.box(c-h, c+h, 'goma', 0, R=R)
        for i in range(8 if r > .5 else 5): t = 2*pi*i/(8 if r > .5 else 5); P.bolt((a+s*.74*w, y+llanta*.62*cos(t), r+llanta*.62*sin(t)), (s, 0, 0), llanta*.05, 'hierro')
def calzos(P, xs, ys, r, w):
    """cunas de madera delante y detras de cada rueda"""
    for x in xs:
        for y in ys:
            for e in (1, -1): d = r*.62; P.prism([(y+e*d, 0), (y+e*(d+r*.62), 0), (y+e*(d+.02), r*.26)], 'x', x-w*.6, x+w*.6, 'madera')

# ================= PEGASO 3046 (medido en el plano 1:35 del 3046/50) =================
RP, XP, Y1, Y2 = .63, 1.0, -1.794, 1.858; ZC, YA, YM, YT = 2.16, -2.383, -3.02, -1.113      # rueda, via/2, ejes; base de la luna, luna, morro y trasera de cabina
def costado(z): return 1.23-max(0, z-ZC)/.62*.11
def pegaso(P, mat_, repuesto=True):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0
    # cabina: cuerpo bajo con paso de rueda, capo inclinado y parte acristalada
    P.prism([(YM+.03, 1.30), (-2.46, 1.30), (-2.46, ZC-.045), (YM+.03, 1.80)], 'x', -1.21, 1.21, G); P.prism([(-2.46, 1.30), (-2.22, 1.30), (-2.0, 1.33), (-1.33, 1.33), (YT, 1.05), (YT, ZC), (YA, ZC), (-2.46, ZC-.045)], 'x', -1.23, 1.23, G)
    c = lambda z, f, w: [(-w, f, z), (w, f, z), (w, YT, z), (-w, YT, z)]
    P.loft([c(ZC, YA, 1.23), c(2.70, YA+.03, 1.13)], G); P.loft([c(2.69, YA-.03, 1.15), c(2.74, YA-.03, 1.15), c(2.80, YA+.32, 1.04)], L)
    P.loft([[(-.62, YM+.02, 1.80), (.62, YM+.02, 1.80), (.34, YA-.05, ZC-.02), (-.34, YA-.05, ZC-.02)], [(-.50, YM+.06, 1.89), (.50, YM+.06, 1.89), (.30, YA-.02, ZC+.03), (-.30, YA-.02, ZC+.03)]], G)       # nervio del capo
    fr = lambda x, z, o: V((x, YA+.03*(z-ZC)/.54-o, z))                          # parabrisas en dos hojas
    for x0, x1 in ((-1.07, -.035), (.035, 1.07)):
        q = [(x0, 2.225), (x1, 2.225), (x1*(.955 if x1 > .5 else 1), 2.62), (x0*(.955 if x0 < -.5 else 1), 2.62)]; P.chapa(*[fr(x, z, .006) for x, z in q], 1, 1, 'vidrio', (0, -1, 0))
        if d2:
            for i in range(4): P.viga(fr(*q[i], .012), fr(*q[(i+1) % 4], .012), .035, .02, (0, -1, 0), G, 0)
            P.cyl(fr((x0+x1)/2, 2.60, .03), fr((x0+x1)/2-.22, 2.33, .03), .008, 5, 'negro')
    for s in (1, -1):
        la = lambda y, z, o=0: V((s*(costado(z)+o), y, z))
        for q in ([(-2.30, 2.20), (-1.64, 2.20), (-1.64, 2.62), (-2.28, 2.62)], [(-1.44, 2.27), (-1.30, 2.27), (-1.24, 2.62), (-1.52, 2.62)]):       # ventanilla y luneta lateral
            P.chapa(*[la(y, z, .005) for y, z in q], 1, 1, 'vidrio', (s, 0, 0))
            if d2:
                for i in range(4): P.viga(la(*q[i], .008), la(*q[(i+1) % 4], .008), .035, .018, (s, 0, 0), G, 0)
        if d2:
            for y in (-2.34, -1.55): P.box((s*1.225, y-.007, 1.45), (s*1.233, y+.007, 2.15), 'negro', 0)                                     # juntas de la puerta
            P.box((s*1.225, -2.34, 1.445), (s*1.233, -1.55, 1.458), 'negro', 0); P.box((s*1.23, -1.78, 1.95), (s*1.262, -1.62, 1.985), 'hierro', .004); P.box((s*1.225, -1.95, 1.84), (s*1.24, -1.60, 2.06), B, .006)
            P.tube([(s*1.22, -2.36, 2.02), (s*1.42, -2.44, 2.10), (s*1.42, -2.44, 2.46)], .013, 6, 'hierro', bend=.05); P.box((s*1.35, -2.46, 2.18), (s*1.49, -2.43, 2.44), G, .01); P.chapa((s*1.36, -2.428, 2.19), (s*1.48, -2.428, 2.19), (s*1.48, -2.428, 2.43), (s*1.36, -2.428, 2.43), 1, 1, 'faro', (0, 1, 0))
        # aleta, faros y paragolpes
        P.prism([(-2.52, 1.06), (-2.22, 1.30), (-1.34, 1.30), (-1.13, 1.04), (-1.08, 1.04), (-1.30, 1.36), (-2.25, 1.36), (-2.56, 1.12)], 'x', s*.84, s*1.27, G)
        P.box((s*.62, YM-.01, 1.35), (s*.98, YM+.05, 1.78), G, .012); P.cyl((s*.88, YM+.02, 1.49), (s*.88, YM-.045, 1.49), .085, 16, 'hierro'); P.cyl((s*.88, YM-.04, 1.49), (s*.88, YM-.052, 1.49), .072, 14, 'faro')
        if d2:
            P.box((s*.78, YM-.03, 1.60), (s*.96, YM-.005, 1.74), 'negro', .004); P.cyl((s*1.12, -3.0, 1.46), (s*1.12, -3.05, 1.46), .045, 10, 'ambar')
            for z in (1.63, 1.67, 1.71): P.box((s*.78, YM-.04, z-.006), (s*.96, YM-.025, z+.006), G, 0)
    P.box((-1.29, -3.10, 1.06), (1.29, -2.90, 1.316), G, .025); P.prism([(-2.95, 1.06), (-2.95, 1.30), (-2.42, 1.30), (-2.55, 1.10)], 'x', -1.27, 1.27, G)
    P.box((-.60, YM-.005, 1.35), (.60, YM+.04, 1.86), 'negro', .004)
    for i in range(11 if d2 else 0): x = -.55+1.1*i/10; P.box((x-.018, YM-.055, 1.35), (x+.018, YM, 1.85), G, 0)
    for z in (1.34, 1.85): P.box((-.64, YM-.065, z-.02), (.64, YM, z+.025), G, .006)
    rotulo(P, mat_, (-.26, -3.103, 1.13), (.26, -3.103, 1.13), (.26, -3.103, 1.26), (-.26, -3.103, 1.26), (0, -1, 0))
    if d2:
        for x in (-.75, .75): P.tube([(x-.06, -3.09, 1.13), (x-.06, -3.17, 1.13), (x+.06, -3.17, 1.13), (x+.06, -3.09, 1.13)], .016, 6, 'hierro', bend=.04)
    # bastidor, ejes, ballestas y transmision
    for s in (1, -1):
        P.box((s*.36, -2.9, 1.10), (s*.43, 2.96, 1.30), B, 0)
        for y in (Y1, Y2):
            f = (.10 if d2 else .07)
            for k in range((3, 2, 0)[lv]):
                l = .62-.14*k; z = .90-.035*k
                for e in (1, -1): P.viga((s*.52, y, z-.06), (s*.52, y+e*l, z+f-.01*k), .08, .03 if d2 else .06, (0, 0, 1), 'hierro', 0)
            if d2: P.box((s*.47, y-.05, .66), (s*.57, y+.05, .90), B, .006)
            rueda(P, s*XP, y, RP, .38, .30, 36, s)
    for y in (Y1, Y2) if d2 else (): P.cyl((-.84, y, RP), (.84, y, RP), .085, 10, B); P.lathe((-.24, y, RP), (1, 0, 0), [(.09, 0), (.20, .10), (.23, .24), (.20, .38), (.09, .48)], 14, B)
    if d2: P.cyl((0, Y1+.2, .70), (0, -.35, .92), .045, 8, 'hierro'); P.cyl((0, .15, .92), (0, Y2-.2, .70), .045, 8, 'hierro')
    P.box((-.22, -.45, .74), (.22, .20, 1.10), B, .03)
    for y in (-.95, .75, 2.9) if d2 else (): P.box((-.37, y-.05, 1.12), (.37, y+.05, 1.28), B, 0)
    P.cyl((-.76, -.74, 1.06), (-.76, .32, 1.06), .235, 18, G, bev=.03 if d1 else 0)                                                     # deposito de combustible
    for y in (-.45, .05) if d2 else (): P.lathe((-.76, y-.02, 1.06), (0, 1, 0), [(.236, 0), (.243, 0), (.243, .04), (.236, .04)], 18, 'hierro', False)
    for z, x in ((1.12, .82), (.90, .72)): P.cyl((x, -.55, z), (x, .18, z), .115, 14, G, bev=.015 if d1 else 0)
    if d2:
        P.box((-.10, 2.93, 1.06), (.10, 3.06, 1.26), 'hierro', .01); P.tube([(0, 3.05, 1.15), (0, 3.16, 1.13), (0, 3.18, 1.20), (0, 3.12, 1.24)], .025, 7, 'hierro', bend=.03)
        for s in (1, -1): P.box((s*.95-.14, 2.94, 1.10), (s*.95+.14, 3.0, 1.22), 'negro', .005); P.box((s*.95-.12, 2.998, 1.12), (s*.95, 3.006, 1.20), 'piloto', 0); P.box((s*.95+.01, 2.998, 1.12), (s*.95+.12, 3.006, 1.20), 'ambar', 0); P.box((s*.80, 2.52, .55), (s*1.20, 2.535, 1.20), 'negro', 0)
    # filtro de aire y rueda de repuesto, detras de la cabina
    P.cyl((-.88, -.95, 1.25), (-.88, -.95, 2.58), .085, 12, G); P.cyl((-.88, -.95, 2.56), (-.88, -.95, 2.76), .13, 14, G, bev=.02 if d1 else 0)
    if repuesto: P.M = Matrix.Translation((.25, -.87, 1.31)) @ Matrix.Rotation(pi/2, 4, 'Z'); rueda(P, 0, 0, .60, .34, .30, 36, 1); P.M = Matrix(); P.box((.15, -1.08, 1.28), (.35, -.66, 1.33), B, 0)
CAJA = (-.60, 3.045)
def lona(P):
    pegaso(P, 'P1'); lv = P.lv; a, b = CAJA; z0, z1, zt = 1.316, 2.06, 2.90
    P.box((-1.22, a, z0), (1.22, b, z0+.06), G, 0)
    for s in (1, -1):
        P.box((s*1.19, a, z0), (s*1.23, b, z1), G, .004)
        for y in np.linspace(a+.04, b-.04, 8 if lv < 2 else 3): P.box((s*1.228, y-.03, z0+.02), (s*1.262, y+.03, z1-.01), G, .004)
        for z in (z0+.03, z1-.03): P.box((s*1.225, a, z-.03), (s*1.255, b, z+.03), G, .004)
        for y in np.linspace(a+.25, b-.25, 9) if lv == 0 else (): P.tube([(s*1.262, y, z1-.16), (s*1.285, y, z1-.19), (s*1.262, y, z1-.22)], .008, 5, 'hierro'); P.cyl((s*1.20, y, z1+.10), (s*1.274, y, z1-.19), .006, 5, 'cable')      # cuerdas de la lona
    for y0, y1 in ((a, a+.04), (b-.04, b)): P.box((-1.20, y0, z0), (1.20, y1, z1), G, .004)
    for x in (-.9, -.3, .3, .9) if lv < 2 else (): P.box((x-.03, b, z0+.02), (x+.03, b+.03, z1-.02), G, .004)
    # toldo rebajado, hundido entre arquillos
    n = (17, 9, 2)[lv]; A = []
    for i in range(n):
        t = i/(n-1); y = a+.02+(b-a-.04)*t; h = -.045*sin(pi*((t*4) % 1))**2 if lv < 2 else 0; w = 1.215+h*.35
        q = [(-w-.02, z1-.10), (-w-.01, 2.45), (-w, zt-.22), (-w+.05, zt-.09), (-w+.18, zt-.02), (-.6, zt+h), (0, zt+.005+h), (.6, zt+h), (w-.18, zt-.02), (w-.05, zt-.09), (w, zt-.22), (w+.01, 2.45), (w+.02, z1-.10)]
        A.append([(x, y, z) for x, z in (q if lv < 2 else q[::2])])
    P.loft(A, L)
    if lv < 2: P.box((-.42, b-.022, 2.08), (.42, b-.012, 2.72), 'negro', 0); P.prism([(-.44, 2.66), (.44, 2.66), (.44, 2.78), (-.44, 2.78)], 'y', b-.03, b+.02, L)
    rotulo(P, 'P1', (.25, b+.034, 1.40), (-.25, b+.034, 1.40), (-.25, b+.034, 1.53), (.25, b+.034, 1.53), (0, 1, 0))
def aljibe(P):
    pegaso(P, 'P2'); lv = P.lv; d2 = lv < 2; a, b = -.58, 2.95; zc = 2.02; n = P.sg(34); f = lambda y, k, e=.02: [(1.15*k*math.copysign(abs(cos(t))**.8, cos(t)), y, zc+.60*k*math.copysign(abs(sin(t))**.8, sin(t))) for t in [2*pi*i/n for i in range(n)]]
    P.loft([f(a-.06, .80), f(a-.03, .95), f(a, 1)]+([f(y, 1) for y in (.6, 1.8)] if lv == 0 else [])+[f(b, 1), f(b+.03, .95), f(b+.06, .80)], G)                       # cisterna
    for y in (a+.10, .57, 1.80, b-.10) if d2 else (): P.loft([f(y-.025, 1.004), f(y-.025, 1.022), f(y+.025, 1.022), f(y+.025, 1.004)], G, caps=False)
    for s in (1, -1):
        for y in (-.1, 1.2, 2.5) if d2 else (1.2,): P.prism([(s*.36, 1.29), (s*.95, 1.29), (s*.95, 1.60), (s*.36, 1.46)], 'y', y-.05, y+.05, G)
        P.cyl((s*1.10, a+.2, 1.46), (s*1.10, b-.2, 1.46), .07, 12, 'goma'); P.box((s*1.0, a+.15, 1.36), (s*1.20, b-.15, 1.385), G, 0)                                                             # mangueras en su bandeja
        rotulo(P, 'AGUA', (s*1.176, .85-s*.42, 1.94), (s*1.176, .85+s*.42, 1.94), (s*1.176, .85+s*.42, 2.15), (s*1.176, .85-s*.42, 2.15), (s, 0, 0))
        if d2: P.tube([(s*.42, a+.3, 2.60), (s*.42, a+.3, 2.76), (s*.42, b-.3, 2.76), (s*.42, b-.3, 2.60)], .014, 6, G, bend=.05)
    P.box((-.34, a+.25, 2.61), (.34, b-.25, 2.635), B, 0)
    for y in (.0, 1.2, 2.35) if d2 else (): P.cyl((0, y, 2.58), (0, y, 2.70), .24, 18, G); P.cyl((0, y, 2.70), (0, y, 2.725), .255, 18, G); P.viga((-.25, y, 2.735), (.25, y, 2.735), .04, .02, (0, 0, 1), 'hierro', 0) if d2 else None
    P.box((-.55, b+.02, 1.34), (.55, 3.12, 1.86), G, .015); P.box((-.50, 3.118, 1.38), (.50, 3.13, 1.82), B, 0)                                                                        # armario de valvulas
    if d2:
        for x in (-.32, 0, .32): P.cyl((x, 3.05, 1.42), (x, 3.19, 1.36), .05, 10, 'acero'); P.cyl((x, 3.18, 1.365), (x, 3.21, 1.355), .062, 10, 'gancho')
        for s in (1, -1): P.cyl((s*.62, 3.04, 1.30), (s*.62, 3.04, 2.62), .016, 6, G) if s > 0 else None
        P.cyl((.92, 3.04, 1.30), (.92, 3.04, 2.40), .016, 6, G)
        for z in np.arange(1.45, 2.40, .22): P.cyl((.62, 3.04, z), (.92, 3.04, z), .012, 6, G)
    rotulo(P, 'P2', (-.60, 3.075, 1.36), (-1.02, 3.075, 1.36), (-1.02, 3.075, 1.47), (-.60, 3.075, 1.47), (0, 1, 0)); P.box((-1.03, 2.96, 1.30), (-.59, 3.07, 1.48), G, .004)
def grua(P):
    pegaso(P, 'P3', False); lv = P.lv; d2 = lv < 2; d1 = lv == 0; b = 3.05
    P.box((-1.22, -.98, 1.30), (1.22, b, 1.40), G, .008); P.box((-1.24, -.98, 1.27), (1.24, b, 1.31), G, 0)
    if d2:
        for s in (1, -1):
            for y in np.arange(-.7, 3.0, .6): P.box((s*1.22, y-.02, 1.28), (s*1.25, y+.02, 1.40), G, 0)
            P.box((s*.95, -.62, .72), (s*1.21, -.10, 1.27), G, .01) if s > 0 else None
            for x in (.30, .62): P.cyl((s*1.20, x, .72), (s*1.20, x, 1.28), .014, 6, G)
            for z in (.74, .92, 1.10): P.cyl((s*1.20, .30, z), (s*1.20, .62, z), .012, 6, G)
    y0 = .55; P.cyl((0, y0, 1.40), (0, y0, 1.52), .52, 24, B); P.cyl((0, y0, 1.52), (0, y0, 1.60), .60, 26, G)                                          # corona de giro
    P.box((-1.02, -.55, 1.58), (.48, 1.55, 1.72), G, .015); P.box((.20, -.72, 1.70), (.98, -.02, 2.12), G, .03); P.box((-.98, -.74, 1.60), (.98, -.50, 2.06), G, .03)                                # plataforma y contrapeso
    # cabina del gruista, a la izquierda
    q = [(.28, 1.60), (1.48, 1.60), (1.56, 2.02), (1.22, 2.80), (.28, 2.80)]; P.prism(q, 'x', -1.10, -.34, G); P.box((-1.12, .26, 2.79), (-.32, 1.23, 2.83), G, .01)
    v = [(.50, 2.02), (1.06, 2.02), (1.06, 2.58), (.96, 2.70), (.50, 2.70)]; v2 = [(1.14, 2.02), (1.47, 2.02), (1.24, 2.56), (1.14, 2.56)]
    for x in (-1.103, -.337):
        for w in (v, v2): P.prism(w, 'x', x-.003, x+.003, 'vidrio')
        if d2:
            for w in (v, v2):
                for i in range(len(w)): P.viga((x, *w[i]), (x, *w[(i+1) % len(w)]), .03, .022, (1, 0, 0), G, 0)
    n = V((0, .78, .34)).normalized(); P.chapa(*[V(p)+n*.006 for p in ((-1.03, 1.545, 2.055), (-.41, 1.545, 2.055), (-.41, 1.24, 2.755), (-1.03, 1.24, 2.755))], 1, 1, 'vidrio', n)
    # pluma telescopica recogida, casi horizontal, hacia atras
    A, Z = V((.12, -.18, 2.36)), V((.12, 3.42, 2.60)); d = (Z-A).normalized(); u = V((0, -d.z, d.y))
    for s in (1, -1): P.prism([(-.42, 1.70), (.30, 1.70), (.02, 2.56), (-.30, 2.56)], 'x', .12+s*.24, .12+s*.29, G)
    P.viga(A-d*.22, A+d*2.75, .36, .44, u, G, .012); P.viga(A+d*2.7, A+d*3.25, .29, .35, u, G, .008); P.viga(A+d*3.2, Z, .23, .28, u, G, .006)
    if d2:
        for t in (.35, 1.5, 2.68): P.viga(A+d*t, A+d*(t+.06), .385, .465, u, G, .004)
    if d2: P.cyl((-.20, -.18, 2.36), (.44, -.18, 2.36), .09, 14, 'hierro'); P.cyl((.12, .95, 1.74), (.12, 1.48, 2.17), .085, 14, G); P.cyl((.12, 1.45, 2.145), (.12, 1.75, 2.36), .055, 10, 'acero')                                   # bulon y cilindro de elevacion
    for x in (-.10, .16) if d2 else (): P.cyl((x, -.50, 2.30), (x+.18, -.50, 2.30), .15, 18, 'cable'); P.cyl((x-.02, -.50, 2.30), (x, -.50, 2.30), .20, 18, G); P.cyl((x+.18, -.50, 2.30), (x+.20, -.50, 2.30), .20, 18, G)            # cabrestantes
    for s in (1, -1): P.prism([(3.36, 2.42), (3.62, 2.32), (3.72, 2.44), (3.66, 2.64), (3.36, 2.76)], 'x', .12+s*.10, .12+s*.125, G)
    P.cyl((.03, 3.58, 2.46), (.21, 3.58, 2.46), .11, 16, 'hierro'); P.cyl((.12, 3.68, 2.44), (.12, 3.68, 2.10), .012, 6, 'cable'); P.box((.05, 3.61, 1.88), (.19, 3.75, 2.12), 'gancho', .02); None if lv == 2 else P.tube([(.12, 3.68, 1.90), (.12, 3.68, 1.80), (.12, 3.62, 1.74), (.12, 3.70, 1.67), (.12, 3.77, 1.73)], .026, 8, 'hierro', bend=.04)
    # estabilizadores recogidos
    for y in (-.20, 2.90):
        P.box((-1.20, y-.12, 1.12), (1.20, y+.12, 1.28), G, .008) if y > 0 else None
        for s in (1, -1): P.box((s*1.05, y-.10, .88 if y > 0 else 1.10), (s*1.25, y+.10, 1.62 if y > 0 else 1.30), G, .012); P.cyl((s*1.15, y, .72), (s*1.15, y, .95), .045, 10, 'acero') if y > 0 else None; P.cyl((s*1.15, y, .68), (s*1.15, y, .73), .13, 14, G) if y > 0 else None
    rotulo(P, 'P3', (.25, b+.004, 1.28), (-.25, b+.004, 1.28), (-.25, b+.004, 1.39), (.25, b+.004, 1.39), (0, 1, 0))

# ================= JEEP (medidas habituales del Willys MB) =================
def jeep(P):
    lv = P.lv; d2 = lv < 2; d1 = lv == 0; R, W, XV = .365, .165, .62; E1, E2 = -1.06, .97; Yf, Yr = -1.60, 1.52
    # carroceria: morro, capo, banera
    P.loft([[(-.44, -1.44, .60), (.44, -1.44, .60), (.44, -1.44, .97), (.36, -1.44, 1.03), (-.36, -1.44, 1.03), (-.44, -1.44, .97)], [(-.60, -.52, .60), (.60, -.52, .60), (.60, -.52, 1.0), (.50, -.52, 1.075), (-.50, -.52, 1.075), (-.60, -.52, 1.0)]], G)
    P.prism([(-.54, .47), (.42, .47), (.56, .84), (1.36, .84), (1.42, .60), (1.46, .60), (1.46, 1.0), (.30, 1.0), (.18, .78), (-.30, .78), (-.46, 1.0), (-.54, 1.06)], 'x', -.76, -.735, G); P.prism([(-.54, .47), (.42, .47), (.56, .84), (1.36, .84), (1.42, .60), (1.46, .60), (1.46, 1.0), (.30, 1.0), (.18, .78), (-.30, .78), (-.46, 1.0), (-.54, 1.06)], 'x', .735, .76, G)
    P.box((-.75, -.54, .45), (.75, .50, .49), G, 0); P.box((-.75, -.55, .47), (.75, -.51, 1.07), G, 0); P.box((-.75, .44, .47), (.75, .48, .62), G, 0); P.box((-.75, .46, .60), (.75, 1.46, .63), G, 0); P.box((-.75, 1.43, .60), (.75, 1.46, 1.0), G, .004)
    for s in (1, -1):
        P.box((s*.46, .50, .60), (s*.74, 1.42, .86), G, .006)
        P.prism([(-1.56, .80), (-1.56, .835), (-.74, .835), (-.56, .52), (-.51, .52), (-.51, .56), (-.70, .865), (-1.57, .865), (-1.585, .85), (-1.585, .80)], 'x', s*.43, s*.76, G)                                    # aletas planas
        if d2: P.box((s*.12, -.14, .60), (s*.56, .30, .72), 'asiento', .03); P.viga((s*.34, .30, .66), (s*.34, .42, 1.12), .44, .08, (0, -1, .2), 'asiento', .02)
        P.cyl((s*.325, -1.45, .865), (s*.325, -1.466, .865), .078, 16, 'negro'); P.cyl((s*.325, -1.46, .865), (s*.325, -1.472, .865), .066, 14, 'faro')
        for y in (E1, E2): rueda(P, s*XV, y, R, W, .205, 28, s); None if lv == 2 else P.box((s*.36, y-.42, .46), (s*.42, y+.42, .50), 'hierro', 0)
        P.box((s*.28, Yf+.02, .43), (s*.36, 1.45, .53), B, 0)
        if d2: P.box((s*.62, 1.462, .74), (s*.70, 1.48, .80), 'piloto', .003); None if lv else P.tube([(s*.77, .52, .80), (s*.80, .54, .90), (s*.80, .80, .90), (s*.77, .82, .80)], .011, 6, G, bend=.03)
    for y in (E1, E2) if d2 else (): P.cyl((-.56, y, R), (.56, y, R), .04, 8, B); P.lathe((-.02 if y > 0 else .10, y, R), (1, 0, 0), [(.04, 0), (.11, .05), (.12, .12), (.10, .19), (.04, .24)], 12, B)
    P.box((-.62, Yf-.03, .44), (.62, Yf+.03, .58), G, .006); P.box((-.44, -1.452, .62), (.44, -1.44, .98), G, .003)
    for i in range((9, 5, 0)[lv]): x = -.20+(.05 if d1 else .10)*i; P.box((x-.013, -1.456, .66), (x+.013, -1.446, .97), 'negro', 0)
    # luna abatible, volante, lona
    f = lambda x, t, o=0: V((x, -.50+.17*t-o, 1.07+.53*t))
    P.chapa(f(-.66, .10), f(.66, .10), f(.66, .93), f(-.66, .93), 1, 1, 'vidrio', (0, -1, .3)); d = V((0, .006, 0)); P.chapa(*[V(f(x, z))+d for x, z in ((-.66, .10), (.66, .10), (.66, .93), (-.66, .93))], 1, 1, 'vidrio', (0, 1, -.3))
    for a, b in ((f(-.70, 0), f(-.70, 1)), (f(.70, 0), f(.70, 1)), (f(-.72, .05), f(.72, .05)), (f(-.72, .97), f(.72, .97)), (f(0, .05), f(0, .97))): P.viga(a, b, .055, .03, (0, -1, .3), G, .004)
    if d2: P.tube([V((-.34, -.20, .98))+V((.19*cos(a), .06*sin(a), .17*sin(a))) for a in np.linspace(0, 2*pi, (15, 9, 5)[lv])], .012, 6, 'negro')
    if d2: P.cyl((-.34, -.52, .84), (-.34, -.20, .98), .018, 6, 'negro')
    n = (9, 5, 2)[lv]; A = []
    for i in range(n):                                            # capota: techo tenso sobre dos arcos
        t = i/(n-1); y = -.35+1.70*t; h = -.02*sin(2*pi*t)**2+.03*sin(pi*min(1, t*1.4)); w = .70; c = .03+.06*min(1, t*4)      # c: comba del techo, que arranca plana en la luna
        A.append([(-w-.015, y, 1.50), (-w, y, 1.60+h), (-w+.07, y, 1.60+c*.6+h), (0, y, 1.60+c+h), (w-.07, y, 1.60+c*.6+h), (w, y, 1.60+h), (w+.015, y, 1.50), (w-.02, y, 1.50), (w-.03, y, 1.60+h), (0, y, 1.57+c+h), (-w+.03, y, 1.60+h), (-w+.02, y, 1.50)])
    P.loft(A, L)
    P.prism([(-.72, 1.0), (.72, 1.0), (.70, 1.64), (-.70, 1.64)], 'y', 1.335, 1.355, L); P.prism([(-.24, 1.22), (.24, 1.22), (.24, 1.46), (-.24, 1.46)], 'y', 1.354, 1.360, 'vidrio')
    for s in (1, -1): None if lv == 2 else P.cyl((s*.70, .55, .98), (s*.70, .55, 1.60), .014, 6, 'hierro'); P.prism([(.62, 1.0), (1.35, 1.0), (1.35, 1.62), (.62, 1.62)], 'x', s*.705, s*.72, L)
    # repuesto, bidon y herramientas
    P.M = Matrix.Translation((.24, 1.56, .52)) @ Matrix.Rotation(pi/2, 4, 'Z'); rueda(P, 0, 0, R, W, .205, 28, 1); P.M = Matrix()
    P.box((-.62, 1.47, .62), (-.28, 1.63, 1.06), G, .02)
    if d2: P.box((-.60, 1.462, .58), (-.30, 1.64, .62), B, 0); P.cyl((-.45, 1.55, 1.05), (-.45, 1.55, 1.09), .035, 8, G); P.cyl((.775, -.45, .70), (.775, .35, .66), .016, 6, 'madera'); P.box((.765, .33, .60), (.785, .52, .72), 'hierro', .003)
    rotulo(P, 'J1', (-.16, Yf-.0315, .455), (.16, Yf-.0315, .455), (.16, Yf-.0315, .535), (-.16, Yf-.0315, .535), (0, -1, 0))

# ================= MONTAJE =================
PEG = ((XP, -XP), (Y1, Y2), RP, .38)
VEHICULOS = {'Pegaso_3046_Lona': (lona, PEG), 'Pegaso_3046_Aljibe': (aljibe, PEG), 'Pegaso_3046_Grua': (grua, PEG), 'Jeep': (jeep, ((.62, -.62), (-1.06, .97), .365, .165))}
def main():
    t0 = time.time(); pide = sys.argv[1:] or list(VEHICULOS); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'Militar'); ocultas = []
    for lv in (0, 1, 2):
        co.mitad() if lv else None
        for n in pide:
            f, c = VEHICULOS[n]; antes = set(bpy.data.objects); root = co.nodo(n); P = P3(lv); f(P); v = co.objeto(P, 'Vehiculo', mat, tex); v.parent = root
            if lv < 2: P = P3(lv); calzos(P, *c); co.objeto(P, 'Calzos', mat, tex).parent = root          # a lo lejos no se ven
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv or n != pide[0] else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name                       # deja libres los nombres de pieza para el siguiente
    co.guardar_blend(SAL+'/Vehiculos_militares.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
