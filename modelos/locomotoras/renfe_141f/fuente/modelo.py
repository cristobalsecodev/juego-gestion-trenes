"""Renfe 141F-2295 «Mikado», locomotora de vapor, y su tender de fuel: geometria en tres niveles, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, delante hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X.
Todo se dibuja en 'd', la distancia al eje delantero creciendo hacia atras; al montar se resta el origen de cada vehiculo.
El montaje, las animaciones y las piezas comunes de las locomotoras de vapor son los de la 242F."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 242F, para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r242f', os.path.join(AQUI, '../../renfe_242f/fuente/modelo.py')); r242f = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r242f)
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
r269 = r242f.r269; P3, Casco, lamina, marco, rr, roundpoly = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.rr, r269.roundpoly; malla, placa, farol, enganche, llanta, radios, giro, con = r242f.malla, r242f.placa, r242f.farol, r242f.enganche, r242f.llanta, r242f.radios, r242f.giro, r242f.con
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot; I4 = Matrix(); UP = V((0, 0, 1)); assert r269.tex is tex and r242f.tex is tex

# ---- medidas publicadas: empates de 10,85 m (maquina), 5,12 (rigido) y 19,57 (con el tender), ruedas de 1,56 m y carrera de 710 mm
R, MAN = .78, .355
# ---- medidas en las fotos, con las camaras reconstruidas (ver README)
RB, RT, RTE, ALTO = .40, .55, .51, 4.40                                 # ruedas del bisel delantero, del trasero y del tender, y alto de la chimenea
DM = [2.90+5.12/3*i for i in range(4)]; DT = 10.85; TE = (13.437, 15.252, 17.755, 19.57)          # ejes acoplados, trasero y del tender
TOPE, FIN, ENG, TOPE_T = -1.51, 12.24, 12.40, 21.55                     # tope delantero, trasera de la cabina, barra de enganche y tope del tender
OM, OT = (DM[0]+DM[3])/2, sum(TE)/4                                     # origenes: centro de los ejes acoplados y centro entre bogies del tender
ZC, RC = 2.925, .985                                                    # eje y radio de la caldera
ZP, XP, XC, XT, XD, XCI = 2.275, 1.593, 1.595, 1.52, 1.30, 1.22          # plataforma y su borde, cabina, tender, deflector y eje de los cilindros
# ---- mecanismo Walschaerts, con la manivela medida desde abajo
ZCI, BIE = .77, 3.50; EXC = (-.215, -.035); PCO = (4.36, 1.34); BCO, BEX, TAC = .49, 1.89, .17; RAD = 1.98; ZPA, ZVA, ZBA, BUN = 1.44, 1.34, .51, .48
def corte(a, ra, b, rb):                                                # corte de dos circulos: el punto que queda mas adelante
    w = (b[0]-a[0], b[1]-a[1]); d = hypot(*w); h = (ra*ra-rb*rb+d*d)/(2*d); j = math.sqrt(ra*ra-h*h); return min(((a[0]+(w[0]*h+e*w[1]*j)/d, a[1]+(w[1]*h-e*w[0]*j)/d) for e in (1, -1)))
def mecanismo(a):
    """posicion (d, z) y giro de cada pieza de un costado con la manivela girada 'a' desde abajo"""
    g_ = lambda p: (DM[2]+giro(a, p)[0], R+giro(a, p)[1]); m = g_((0, -MAN)); c = m[0]-math.sqrt(BIE**2-(m[1]-ZCI)**2); e = g_(EXC)
    d = hypot(e[0]-PCO[0], e[1]-PCO[1]); q = math.atan2(e[1]-PCO[1], e[0]-PCO[0])-math.acos((BCO**2+d*d-BEX**2)/(2*BCO*d)); f = (PCO[0]+BCO*cos(q), PCO[1]+BCO*sin(q)); g = q+pi/2; t = giro(g, (0, -TAC)); t = (PCO[0]+t[0], PCO[1]+t[1])
    ar = t[0]-math.sqrt(RAD**2-(t[1]-ZPA)**2); u = (c, ZCI-.25); b = corte((ar, ZPA), ZPA-ZBA, u, BUN); k = math.atan2(b[0]-ar, ZPA-b[1]); val = ar+math.tan(k)*(ZPA-ZVA)
    return {'Acople': ((DM[0]+m[0]-DM[2], m[1]), 0), 'Motriz': ((c, ZCI), math.atan2(m[1]-ZCI, m[0]-c)), 'Cruceta': ((c, ZCI), 0), 'Excentrica': (f, math.atan2(e[1]-f[1], e[0]-f[0])), 'Corredera': (PCO, g),
            'Radio': ((ar, ZPA), math.atan2(t[1]-ZPA, t[0]-ar)), 'Palanca': ((ar, ZPA), k), 'Bieleta': (b, math.atan2(u[1]-b[1], u[0]-b[0])), 'Vastago': ((val, ZVA), 0)}

# ================= CHAPA PINTADA =================
def B(s, f, d, o=0.): return V((s*(RC+o)*sin(f), d, ZC+(RC+o)*cos(f)))  # punto de la caldera a 'f' radianes de lo alto
zt = lambda x: 4.27-.365*(x/1.5)**2                                     # techo de la cabina hasta x = 1,50
BOR = [(1.50, 3.905), (1.548, 3.865), (1.578, 3.81), (1.592, 3.74), (1.595, 3.66)]          # canto redondeado del techo
df = lambda x: 10.17+max(0, x-.95)*.34                                  # frente de la cabina, algo en cuna
VN = [(10.66, 11.27, 2.93, 3.57), (11.40, 12.05, 2.95, 3.58)]; VO = (1.06, 1.50, 3.06, 3.72)          # ventanillas (d, z) y ventana del frente (x, z)
def vent(k, lv): a, b, c, d = VN[k]; return rr((a, c), (b, d), .055 if lv < 2 else .03, (4, 2, 1)[lv])
def ovalo(lv): a, b, c, d = VO; return roundpoly([(a, c), (b, c+.02), (b, d-.10), (a, d)], .08 if lv < 2 else .03, (4, 2, 1)[lv])
def defl(lv): return [(-.39, 1.40), (-.36, 1.38), (.36, 2.27), (2.04, 2.27)]+[(2.04-.21*(1-cos(a)), 3.21+.21*sin(a)) for a in np.linspace(0, pi/2, (7, 4, 2)[lv])]+[(.12, 3.42), (.08, 3.40), (-.375, 2.95), (-.39, 2.91)]
XF, ZF = 1.22, 1.53                                                     # caja de fuegos: semiancho y bajo
def caja(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OM, 0)); n = (20, 11, 6)[lv]; TA = RC*pi/2
    for s in (1, -1):
        g = lambda f, d: (B(s, f, d), V((s*sin(f), 0, cos(f))), tex.uv_cal(d, RC*f))
        for a, b, f1 in ((-.02, 8.0, pi), (8.0, 10.22, pi/2), (8.0, 8.56, pi)):      # el cuerpo sigue por dentro de la garganta
            m = round(n*f1/pi)
            for i in range(m//2 if b == 8.56 else 0, m): q = [g(f1*(i+e)/m, d) for e, d in ((0, a), (1, a), (1, b), (0, b))]; C.cara(*[[t[k] for t in q] for k in range(3)])
        # ---- la caja de fuegos se abre hasta el ancho de la parrilla, con la garganta inclinada
        x1 = lambda z: RC+(XF-RC)*min(1, (ZC-z)/.65); zs = [ZC, 2.70, 2.50, ZC-.65, ZF]; fr = lambda z: 8.0+(ZC-z)*.72 if z > 2.25 else 8.49+(2.25-z)*.12
        for z0, z1 in zip(zs, zs[1:]):
            k = V((s*(z0-z1), 0, x1(z1)-x1(z0))).normalized(); C.cara([(s*x1(z), d, z) for d, z in ((fr(z0), z0), (10.24, z0), (10.24, z1), (fr(z1), z1))], [k]*4, [tex.uv_cal(d, TA+ZC-z) for d, z in ((fr(z0), z0), (10.2, z0), (10.2, z1), (fr(z1), z1))])
            k = V((s*.35, -1, -.6)).normalized(); xi = lambda z: math.sqrt(max(0, RC*RC-(ZC-z)**2))-.03 if z > ZC-RC else 0; C.cara([(s*xi(z0), fr(z0), z0), (s*x1(z0), fr(z0), z0), (s*x1(z1), fr(z1), z1), (s*xi(z1), fr(z1), z1)], [k]*4, [tex.uv_cal(8.6+a*.2, TA+ZC-z) for a, z in ((0, z0), (1, z0), (1, z1), (0, z1))])
        # ---- cabina: costado, canto redondeado y frente
        m = lambda d, z: (s*XC, d, z); C.panel([(df(XC), 1.77), (12.03, 1.77), (12.08, 2.90), (12.08, 3.60), (12.17, 3.66), (df(XC), 3.66)], [vent(0, lv), vent(1, lv)], m, (s, 0, 0), tex.uv_cab)
        bo = BOR if lv < 2 else BOR[::2]
        for p, q in zip(bo, bo[1:]): ns = [V((s*(r[1]-3.66 < .1 or .8*(1-(r[1]-3.66)/.3)), 0, max(0, (r[1]-3.66)/.27))).normalized() for r in (p, q)]; C.cara([(s*r[0], d, r[1]) for r, d in ((p, df(p[0])-.05), (p, FIN), (q, FIN), (q, df(q[0])-.05))], [ns[0], ns[0], ns[1], ns[1]], [tex.uv_cab(d, r[1]) for r, d in ((p, 10.42), (p, FIN), (q, FIN), (q, 10.42))])
        zb = lambda x: ZC+math.sqrt(max(0, RC*RC-x*x))-.03 if x < RC-.001 else 2.2; f_ = lambda x, z: (s*x, df(x), z); xs = [(0, .3, .55, .78, .95, RC), (0, .55, .95, RC), (0, .75, RC)][lv]; uf = lambda x, z: tex.uv_cab(10.7+x*.3, min(z, 3.9))
        for a, b in zip(xs, xs[1:]): C.cara([f_(a, zb(a)), f_(b, max(zb(b), ZC)), f_(b, zt(b)), f_(a, zt(a))], [(0, -1, 0)]*4, [uf(*p) for p in ((a, zb(a)), (b, max(zb(b), ZC)), (b, zt(b)), (a, zt(a)))])
        C.panel([(RC, 2.2), (XC, 2.2), *BOR[::-1], (RC, zt(RC))], [ovalo(lv)], f_, V((s*.32, -1, 0)).normalized(), uf)
        # ---- pantalla deflectora
        C.panel(defl(lv), [], lambda d, z: (s*XD, d, z), (s, 0, 0), tex.uv_def)
    return malla(C, 'Caja')

# ================= DETALLES DE LA MAQUINA =================
ROMB = [(.5, 0), (1, .5), (.5, 1), (0, .5)]; F = V((0, -1, 0))
def fabf(lv): m = (8, 5, 2)[lv]; return [(i/m, .10*(2*i/m-1)**2) for i in range(m+1)]+[(1-i/m, 1-.10*(1-2*i/m)**2) for i in range(m+1)]
def rotulos(P, s, x, dat, num, fab, rom, da):
    """placas de cabina y tender, cada una en (d, z); u apunta a la derecha de quien mira"""
    u = (0, s, 0); X = (s, 0, 0); placa(P, 'num', (s*x, *num), u, UP, .58, .185, X, .014); placa(P, 'fab', (s*x, *fab), u, UP, .29, .20, X, .014, fabf(P.lv)); placa(P, 'rombo', (s*x, *rom), u, UP, .35, .35, X, .003, ROMB); placa(P, dat, (s*x, *da), u, UP, .57, .235, X, .003)
def bridaje(P, c, n, r, k, col='gris'):                                 # corona de tuercas
    c, n = V(c), V(n); a = V((0, 0, 1)) if abs(n.z) < .8 else V((0, 1, 0)); u = n.cross(a).normalized(); w = n.cross(u)
    for i in range(k): P.bolt(c+u*r*cos(2*pi*i/k+.2)+w*r*sin(2*pi*i/k+.2), n, .015, col)
def estriada(P, q0, q1, out, inv='negro'):
    """chapa estriada entre dos bordes, troceada para repetir la textura, con su reverso"""
    a, b, e, f = (V(p) for p in (*q0, *q1)); L = (b-a).length; T = .55; k = max(1, round(L/T)) if P.lv < 2 else 1; j = max(1, round((e-a).length/T)) if P.lv < 2 else 1; o = V(out).normalized()*-.012; lamina(P, [p+o for p in (a, b, f, e)], inv, o)
    L0 = lambda i, v: a.lerp(b, i/k).lerp(e.lerp(f, i/k), v/j)
    for i in range(k):
        for v in range(j): lamina(P, [L0(i, v), L0(i+1, v), L0(i+1, v+1), L0(i, v+1)], '#uv', out, [tex.uv_rect(tex.APR, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))])
def tope(P, x, d, e):
    """tope de placa rectangular con el plano de choque pintado de blanco delante. d: plano de choque; e: -1 delante, 1 detras"""
    b = d-e*.62; z = .93; P.box((x-.20, b, z-.20), (x+.20, b+e*.03, z+.20), 'negro', .006); P.lathe((x, b+e*.02, z), (0, e, 0), [(.15, 0), (.135, .03), (.125, .28), (.13, .285), (.13, .34), (.115, .345), (.11, .52), (0, .52)] if P.lv < 2 else [(.13, 0), (.12, .52)], 18, 'negro')
    q = rr((x-.17, z-.17), (x+.17, z+.17), .05 if P.lv < 2 else 0, 3); col = 'blanco' if e < 0 else 'gris'; P.loft([[V((a, y, w)) for a, w in q] for y in (d-e*.045, d-e*.004)]+[[V((x+(a-x)*.85, d, z+(w-z)*.85)) for a, w in q]], col)
    if P.lv == 0: [P.bolt((x+i*.165, b+e*.03, z+j*.165), (0, e, 0), .017, 'negro') for i in (-1, 1) for j in (-1, 1)]; P.lathe((x, d-e*.001, z), (0, e, 0), [(.016, 0), (.016, .0015), (0, .0015)], 10, 'mate'); P.cyl((x, b+e*.22, z+.12), (x, b+e*.22, z+.17), .03, 8, 'negro')

def frente(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; n = (60, 58, 46)[lv]
    # ---- anillo de la caja de humos y puerta abombada con sus presillas
    P.lathe((0, 0, ZC), F, [(RC-.02, -.05), (RC+.006, -.04), (RC+.006, .03), (.975, .055), (.885, .058), (.875, .075), (.868, .095), (.80, .145), (.66, .215), (.46, .285), (.24, .325), (0, .338)] if d1 else [(RC-.02, -.05), (RC+.006, -.03), (.975, .055), (.875, .06), (.86, .10), (.66, .215), (.36, .31), (0, .338)] if d2 else [(RC, -.04), (.975, .055), (.87, .07), (.60, .24), (0, .338)], n, 'humo')
    if d1:
        for i in range(36): f = 2*pi*(i+.5)/36; P.lathe((.93*sin(f), -.056, ZC+.93*cos(f)), F, [(.015, 0), (.011, .009), (0, .012)], 6, 'humo')
    for f in ((1.25, 1.95, 2.45, 3.13, -.55, .55, -2.45) if d2 else ()): q = lambda r, y: V((r*sin(f), y, ZC+r*cos(f))); P.viga(q(.965, -.075), q(.80, -.17), .05, .022, F, 'humo'); P.cyl(q(.915, -.06), q(.915, -.17), .020, 8, 'gris')
    if d2:
        for z in (ZC+.50, ZC-.36): P.viga((-.96, -.075, z), (-.60, -.245, z), .06, .02, F, 'humo'); P.cyl((-.94, -.10, z-.08), (-.94, -.10, z+.08), .026, 8, 'gris')          # bisagras, al lado derecho de la maquina
        for a, b, c, d in ((.56, -.29, 3.30, 3.62),): P.tube([(a, -.20, c), (a, b, c+.02), (a, b, d-.02), (a, -.20, d)], .016, 7, 'rojo', bend=.03)
        P.tube([(-.20, -.18, 3.72), (-.20, -.27, 3.71), (.02, -.29, 3.71), (.02, -.20, 3.71)], .015, 7, 'rojo', bend=.03)
        for x in (-.36, .36): P.prism([(-.27, 2.52), (-.44, 2.55), (-.44, 2.565), (-.27, 2.55)], 'x', x-.12, x+.12, 'negro'); P.prism([(-.24, 2.36), (-.42, 2.55), (-.24, 2.55)], 'x', x-.012, x+.012, 'negro')          # peldanos de la puerta
    # ---- volantes del cierre
    P.cyl((0, -.33, ZC), (0, -.60, ZC), .026, 10, 'gris'); m = (22, 14, 8)[lv]
    for y, r_ in ((-.56, .105), (-.45, .085)): P.tube([(r_*cos(2*pi*i/m), y, ZC+r_*sin(2*pi*i/m)) for i in range(m+1)], .013, 7, 'bronce'); d2 and [P.cyl((0, y, ZC), (r_*cos(f), y, ZC+r_*sin(f)), .010, 5, 'bronce') for f in (.5, .5+2*pi/3, .5+4*pi/3)]
    if d2: P.box((-.018, -.585, ZC-.25), (.018, -.57, ZC), 'bronce', .003); P.lathe((0, -.33, ZC), F, [(.07, 0), (.06, .03), (.03, .04)], 12, 'gris')
    # ---- faro grande sobre su repisa, con el numero a los lados, y faro de cruce
    P.lathe((0, .10, 4.15), F, [(0, 0), (.15, 0), (.20, .035), (.21, .09), (.21, .64), (.20, .655)] if d2 else [(0, 0), (.19, .02), (.21, .09), (.21, .65)], (30, 26, 20)[lv], 'negro'); P.lathe((0, -.545, 4.15), F, [(.20, 0), (.232, .002), (.232, .035), (.215, .045), (.195, .045), (.195, 0)], 28, 'bronce', False); P.lathe((0, -.56, 4.15), F, [(.197, 0), (.17, .018), (.10, .034), (0, .04)], 24, '$faro')
    P.box((-.225, -.42, 4.00), (.225, .02, 4.25), 'negro', .006); [placa(P, 'faro', (s*.225, -.20, 4.125), (0, s, 0), UP, .39, .205, (s, 0, 0), .004) for s in (1, -1)]
    P.prism([(-.60, 3.905), (.15, 3.905), (.15, 3.93), (-.60, 3.93)], 'x', -.30, .30, 'negro'); [P.prism([(-.56, 3.90), (.14, 3.90), (.14, 3.62), (-.05, 3.70)], 'x', x-.010, x+.010, 'negro') for x in (-.24, .24)]
    farol(P, (0, -.52, 3.49), .085, -1, 'bronce', .16); P.box((-.05, -.42, 3.36), (.05, -.22, 3.44), 'negro', .008)
    if d2: P.tube([(.06, -.38, 3.46), (.16, -.32, 3.36), (.24, -.27, 3.52), (.20, -.20, 3.75)], .012, 6, 'mate', bend=.08)
    # ---- chimenea con su reborde y su tubo
    P.lathe((0, 1.22, 3.70), UP, [(.47, .10), (.42, .20), (.34, .235), (.29, .27), (.268, .34), (.268, .58), (.285, .615), (.318, .625), (.318, .655), (.295, .665), (.29, .70), (.262, .70), (.25, .60), (.25, .30)] if d1 else [(.46, .10), (.40, .20), (.29, .27), (.268, .34), (.268, .58), (.318, .625), (.318, .655), (.29, .70), (.262, .70), (.25, .40)] if d2 else [(.44, .10), (.28, .27), (.268, .60), (.315, .64), (.29, .70), (.262, .70), (.25, .45)], (36, 34, 34)[lv], 'humo', False); P.lathe((0, 1.22, 4.12), UP, [(.255, 0), (0, 0)], (36, 34, 34)[lv], 'mate')
    P.tube([(.10, 1.56, 4.40), (.10, 1.56, 4.00), (.20, 1.52, 3.955), B(1, .55, 1.40, .04), B(1, .9, 1.62, .04)], .030, 8, 'tubo', bend=.10)
    # ---- precalentador: cajon atravesado con su tapa de esparragos y sus codos
    P.box((-.60, .24, 3.62), (.60, .67, 3.955), 'humo', .006); P.box((-.62, .22, 3.955), (.62, .69, 3.985), 'humo', .004)
    if d1: [P.bolt((x, d, 3.985), UP, .017, 'gris') for x in np.linspace(-.56, .56, 9) for d in (.265, .645)]; [P.bolt((x, d, 3.985), UP, .017, 'gris') for x in (-.585, .585) for d in (.39, .52)]
    if d2:
        P.lathe((-.16, .44, 3.98), UP, [(.09, 0), (.09, .03), (.06, .035), (.06, .12), (0, .13)], 12, 'gris'); P.lathe((.16, .44, 3.98), UP, [(.09, 0), (.09, .03), (.06, .035), (.06, .10)], 12, 'gris')
        for o in (0, .085): P.tube([(.16, .44+o*.3, 4.06), (.16, .48+o, 4.15), (.30, .62+o, 4.15), B(1, .42, .80+o, .05), B(1, .75, .76+o, .045), B(1, 1.15, .68+o, .045)], .032, 8, 'tubo', bend=.12)
        P.tube([(-.16, .44, 4.06), (-.16, .56, 4.10), (-.22, .85, 4.06), (-.18, 1.0, 3.98)], .034, 8, 'tubo', bend=.10); P.tube([(-.30, .46, 4.0), (-.30, .60, 4.05), (-.34, .84, 4.01), (-.30, 1.0, 3.93)], .028, 8, 'tubo', bend=.10); [P.lathe((x, 1.98, 3.90-.0*x), UP, [(.10, 0), (.10, .025), (.03, .03), (.03, .06), (0, .06)], 12, 'gris') for x in (0,)]
    # ---- montura, frontal bajo la puerta, consola central y cartelas con su agujero
    P.box((-.70, .02, 1.36), (.70, 2.05, 2.05), 'negro', .01); lamina(P, [(-.70, -.30, 1.375), (.70, -.30, 1.375), (.70, .02, 2.16), (-.70, .02, 2.16)], 'negro', (0, -1, .4)); P.lathe((0, -.62, 1.37), UP, [(.17, 0), (.17, .10), (.155, .17), (.11, .23), (.04, .26), (0, .262)], 18, 'negro'); P.box((-.22, -.60, 1.56), (.22, -.52, 1.64), 'negro', .008) if d2 else None
    if d2: P.lathe((0, -.10, 1.90), F, [(.09, 0), (.09, .03), (.05, .04), (0, .04)], 14, 'gris'); [P.box((x-.07, -.80, 1.372), (x+.07, -.66, 1.43), 'bronce', .008) for x in (-.40, .40)]
    for s in (1, -1):
        for x0, x1 in ((.88, .90),): P.prism([(-.84, 1.37), (-.10, 1.37), (.10, 1.80), (-.30, 1.72), (-.62, 1.60), (-.80, 1.46)], 'x', s*x0, s*x1, 'negro'); d2 and P.lathe((s*x1, -.42, 1.52), (s, 0, 0), [(.05, 0), (.05, .004), (0, .004)], 14, 'mate')
        # ---- plataforma delantera y rampas de chapa estriada, con sus huecos de pie
        estriada(P, [(s*.70, -.86, 1.372), (s*1.59, -.86, 1.372)], [(s*.70, -.34, 1.372), (s*1.59, -.34, 1.372)], UP); estriada(P, [(s*.70, -.34, 1.375), (s*1.59, -.34, 1.375)], [(s*.70, .38, 2.27), (s*1.59, .38, 2.27)], (0, -.9, .7))
        if d2: k = V((0, .72, .895)).normalized(); c = lambda x, t: V((s*x, -.34, 1.375))+k*t+V((0, -.004, .003)); [lamina(P, [c(x-.10, .60), c(x+.10, .60), c(x+.10, .77), c(x-.10, .77)], 'mate', (0, -.9, .7)) for x in (.98, 1.45)]; P.viga((s*(XD+.02), -.33, 1.40), (s*(XD+.02), .37, 2.27), .05, .035, (s, 0, 0), 'negro')
        P.prism([(-.86, 1.375), (-.375, 1.375), (.345, 2.275), (.40, 2.275), (.53, 2.185), (-.315, 1.275), (-.86, 1.275)], 'x', s*1.578, s*1.60, 'rojo', .003 if d1 else 0); P.box((s*1.40, -.865, .62), (s*1.60, -.855, 1.375), 'rojo', 0); P.box((s*1.578, -.86, .62), (s*1.60, -.755, 1.30), 'rojo', .003)
        # ---- deflector por dentro, ribete y puntales
        q = defl(lv); lamina(P, [(s*(XD-.012), *p) for p in q], 'humo', (-s, 0, 0)); d2 and P.tube([(s*(XD-.004), *p) for p in q[1:]+q[:2]], .017, 6, 'rojo')
        if d2:
            for d_, z in ((.15, 3.15), (1.75, 3.15)): P.tube([(s*(XD-.01), d_, z), (s*(XD-.10), d_, z), B(s, 1.25, d_, -.01)], .014, 6, 'negro', bend=.03); P.viga((s*(XD-.06), d_, ZP), (s*(XD-.02), d_, 3.0), .05, .02, F, 'negro')
            P.tube([(s*XD+s*.01, -.20, 2.02), (s*XD+s*.05, -.20, 2.02), (s*XD+s*.05, -.20, 1.94)], .012, 6, 'rojo', bend=.02); P.lathe((s*XD+s*.05, -.20, 1.72), UP, [(0, 0), (.032, 0), (.045, .19), (0, .19)], 10, 'rojo')          # portasenales
        # ---- faroles bajos, topes, estribos y quitapiedras
        farol(P, (s*1.08, -.80, 1.645), .115, -1, 'bronce', .24); P.box((s*1.08-.045, -.68, 1.37), (s*1.08+.045, -.60, 1.56), 'negro', .008); tope(P, s*.975, TOPE, -1)
        P.box((s*1.36, -.73, .44), (s*1.38, -.40, 1.36), 'negro', 0); P.box((s*1.38, -.73, .44), (s*1.52, -.715, 1.36), 'negro', 0)
        for z in (.46, .84, 1.20) if d2 else (.46, .84): estriada(P, [(s*1.36, -.70, z), (s*1.62, -.70, z)], [(s*1.36, -.44, z), (s*1.62, -.44, z)], UP)
        P.viga((s*.74, -.62, .66), (s*.74, -.52, .12), .20, .03, F, 'negro')
    # ---- traviesa roja con remaches y letras de laton
    P.box((-1.59, -.875, .615), (1.59, -.83, 1.375), 'rojo', .004); P.box((-1.60, -.89, 1.36), (1.60, -.82, 1.385), 'negro', .004); placa(P, 'frente1', (-.43, -.875, .955), (1, 0, 0), UP, .43, .165, F, .002); placa(P, 'frente2', (.43, -.875, .955), (1, 0, 0), UP, .45, .165, F, .002)
    if d1:
        rem = [(x, z) for x in np.linspace(-1.53, 1.53, 29) for z in (1.325, .665)]+[(x, 1.215) for x in np.linspace(-1.53, 1.53, 29) if not .25 < abs(x) < .62]+[(x, z) for x in (-1.53, -.72, .72, 1.53) for z in (.80, .94, 1.08)]
        for x, z in rem: P.lathe((x, -.874, z), F, [(.018, 0), (.014, .010), (0, .014)], 6, 'rojo')
    P.lathe((0, -.874, 1.265), F, [(.035, 0), (.035, .003), (0, .003)], 12, 'mate') if d2 else None; P.box((-.18, -.89, .85), (.18, -.87, 1.06), 'negro', .004); enganche(P, -.88, -1, .955)
    if d2:
        for s in (1, -1): P.tube([(s*.72, -.90, 1.0), (s*.725, -.93, .86), (s*.72, -.93, .62), (s*.72, -.93, .34), (s*.70, -.96, .27), (s*.745, -.99, .30)], .017, 6, 'negro', bend=.03); P.lathe((s*.72, -.875, 1.0), F, [(.03, 0), (.03, .05), (0, .05)], 8, 'negro')          # cadenas de seguridad

def costado(P, G, s):
    """plataforma, cilindro, tuberias y griferia de un costado"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); b = lambda f, d, o=0.: B(s, f, d, o); Nf = lambda f: V((s*sin(f), 0, cos(f)))
    # ---- plataforma con el canto rojo
    P.box(S(.70, .34, ZP-.03), S(XP-.012, 10.40, ZP), 'cubierta', 0); P.box(S(XP-.018, .40, 2.185), S(XP+.005, 10.39, ZP+.004), 'rojo', .003)
    # ---- cilindro: tapas, camisa de chapa plana por fuera y caja de la distribucion encima, con las guias de los vastagos
    P.lathe(S(XCI, 1.86, ZCI), F, [(0, 0), (.12, 0), (.13, .05), (.33, .06), (.355, .08), (.36, .16), (.36, 1.18), (.345, 1.23), (.33, 1.25), (.20, 1.262), (.19, 1.275), (.115, 1.285), (.11, 1.36), (.075, 1.37), (.072, 1.94), (.06, 1.96), (0, 1.96)] if d1 else [(.13, 0), (.33, .06), (.36, .12), (.36, 1.18), (.33, 1.25), (.19, 1.27), (.11, 1.285), (.075, 1.37), (.072, 1.94), (0, 1.96)] if d2 else [(.13, 0), (.36, .10), (.36, 1.2), (.12, 1.27), (.075, 1.36), (.07, 1.95)], 34, 'cilindro')
    P.lathe(S(XCI, 1.92, ZVA), F, [(0, 0), (.21, 0), (.245, .02), (.25, .05), (.25, 1.35), (.24, 1.39), (.225, 1.40), (.05, 1.405), (.045, 1.60), (.03, 1.62), (0, 1.62)] if d2 else [(0, 0), (.24, .02), (.25, 1.38), (0, 1.40)], 28, 'cilindro')
    ca = [(s*.80, 1.56), (s*1.36, 1.585), (s*1.50, 1.50), (s*1.565, 1.36), (s*1.585, 1.20), (s*1.585, .62), (s*1.54, .48), (s*1.42, .40), (s*1.22, .385), (s*.80, .40)]; P.prism(ca, 'y', .70, 1.66, 'cilindro', .006 if d1 else 0)
    if d2: P.lathe(S(1.585, 1.17, 1.05), X, [(.165, 0), (.165, .012), (.15, .016), (0, .016)], 26, 'cilindro'); P.box(S(1.60, 1.06, 1.045), S(1.615, 1.22, 1.06), 'gris', .002)
    if d1:
        bridaje(P, S(XCI, .61, ZCI), F, .29, 14, 'cilindro'); bridaje(P, S(XCI, .575, ZCI), F, .15, 8, 'cilindro'); bridaje(P, S(XCI, .52, ZVA), F, .185, 10, 'cilindro')
        for z in (.55, .75, .95, 1.15, 1.35): [P.bolt(S(1.585, d_, z), X, .012, 'cilindro') for d_ in (.725, 1.635)]
    if d2:
        for d_ in (.80, 1.55): P.lathe(S(1.38, d_, 1.575), (s*.35, 0, 1), [(.055, 0), (.055, .018), (0, .02)], 12, 'cilindro')
        for d_, e in ((.60, -1), (1.76, 1)): P.lathe(S(XCI+.03, d_, .50), (0, e, 0), [(.05, 0), (.05, .09), (.025, .11), (.022, .17), (0, .175)], 10, 'laton')
        for d_ in (.82, 1.55): P.lathe(S(XCI, d_, .40), (0, 0, -1), [(.032, 0), (.032, .06), (.020, .07), (.017, .14), (0, .14)], 8, 'laton')
        P.cyl(S(1.30, .75, .29), S(1.30, 1.65, .29), .012, 6, 'gris')
    # ---- fundicion que guia la barra de la distribucion, tubo del vapor y valvulas doradas
    P.loft([[S(x, d, z) for x, z in ((XCI-w, ZVA-h), (XCI+w, ZVA-h), (XCI+w, ZVA+h), (XCI-w, ZVA+h))] for d, w, h in ((1.90, .17, .19), (2.05, .14, .15), (2.22, .095, .095), (2.62, .09, .085))] if d2 else [[S(x, d, z) for x, z in ((XCI-w, ZVA-w), (XCI+w, ZVA-w), (XCI+w, ZVA+w), (XCI-w, ZVA+w))] for d, w in ((1.90, .16), (2.62, .09))], 'cilindro')
    if d2: P.lathe(S(XCI+.092, 2.44, ZVA), X, [(.045, 0), (.045, .004), (0, .004)], 12, 'mate'); P.box(S(XCI-.04, 2.50, ZVA+.08), S(XCI+.04, 2.60, ZVA+.16), 'gris', .006)
    P.loft([[S(cx+rx*cos(a), 1.18+ry*sin(a), z) for a in np.linspace(0, 2*pi, (18, 11, 8)[lv]+1)[:-1]] for cx, rx, ry, z in ((XCI, .20, .26, 1.55), (XCI-.02, .16, .20, 1.72), (1.08, .15, .17, 1.90), (.86, .16, .18, 2.24))], 'negro')
    if d2:
        for d_ in (.78, 1.60):
            P.box(S(1.13, d_-.11, 1.59), S(1.36, d_+.11, 1.64), 'gris', .004); P.box(S(1.15, d_-.09, 1.64), S(1.34, d_+.09, 1.76), 'laton', .012); [P.lathe(S(1.17+.07*i, d_+e, 1.76), UP, [(.022, 0), (.022, .06), (.012, .065), (0, .07)], 7, 'laton') for i in range(3) for e in ((-.045, .045) if d1 else (0,))]; P.cyl(S(1.34, d_, 1.70), S(1.385, d_, 1.70), .035, 10, 'laton')
        P.cyl(S(1.24, .90, 1.69), S(1.24, 1.05, 1.69), .045, 10, 'gris'); P.cyl(S(1.24, 1.30, 1.69), S(1.24, 1.48, 1.69), .045, 10, 'gris')
    # ---- caldera: remaches gordos del anillo de la caja de humos y flejes
    if d1: [P.lathe(b(f, 2.255, .001), Nf(f), [(.019, 0), (.015, .009), (0, .014)], 6, 'humo') for f in np.arange(.05, 1.9, .085)]
    if d2:
        n = (26, 14)[lv]
        for d_ in tex.BAN: m = round(n*.75); q = [[b(pi*.75*i/m, d_+a, o) for a, o in (((-.018, 0), (-.018, .005), (.018, .005), (.018, 0)) if d1 else ((-.018, .005), (.018, .005)))] for i in range(m+1)]; P.loft(q, 'negro', close=False, caps=False, flip=s < 0); P.ab.add(P.npr-1)
    # ---- barandilla y tuberias a lo largo de la caldera
    f_ = .77; al = [(.24, f_+.03), (1.78, f_), (3.05, f_), (4.5, f_), (6.95, f_), (7.14, f_+.045), (7.50, f_+.045), (7.66, f_), (10.20, f_)] if s > 0 else [(2.05, .84), (3.3, .78), (4.3, .74), (4.45, .69), (5.0, .72), (10.2, .75)]
    P.tube([b(f, d_, .055) for d_, f in al], .020, 8, 'tubo', bend=.06)
    if d2: [P.cyl(b(f_ if s > 0 else .75, d_, -.01), b(f_ if s > 0 else .75, d_, .075), .017, 6, 'gris') for d_ in ((3.0, 4.75, 5.35, 7.05, 8.35, 9.95) if s > 0 else (3.0, 4.7, 6.2, 7.9, 9.6))]
    if s < 0:                                                           # derecha: tubo grueso, mando del regulador y barra de la marcha
        P.tube([S(1.02, 10.28, 3.29), b(1.17, 9.9, .045), b(1.17, 4.6, .045), b(1.17, 2.0, .045)], .036, 9, 'tubo'); P.tube([b(.60, 10.2, .05), b(.60, 4.75, .05), b(.52, 4.5, .06), b(.52, 3.75, .10)], .017, 7, 'tubo', bend=.08)
        P.cyl(S(1.255, 10.0, 2.765), S(1.255, 3.92, 2.475), .036, 10, 'tubo'); P.box(S(1.235, 9.95, 2.72), S(1.275, 10.45, 2.81), 'gris', .006); P.prism([(3.96, 2.44), (3.96, 2.515), (3.72, 2.50), (3.60, 2.42), (3.54, 2.30), (3.62, 2.27), (3.70, 2.37)], 'x', s*1.235, s*1.275, 'gris', .004 if d1 else 0)
        if d2:
            for d_ in (6.0, 9.2): P.box(S(1.0, d_-.02, 2.565+.047*(d_-6)-.02), S(1.255, d_+.02, 2.565+.047*(d_-6)+.0), 'negro', 0); P.box(S(1.225, d_-.20, 2.50+.047*(d_-6)), S(1.285, d_+.20, 2.565+.047*(d_-6)), 'negro', .006); P.box(S(1.22, d_-.03, 2.48+.047*(d_-6)), S(1.295, d_+.03, 2.64+.047*(d_-6)), 'gris', .004)
    elif d2:                                                            # izquierda: escalera roja, toma de la griferia y reten
        fs = np.linspace(.80, 1.72, (9, 5)[lv]); [P.tube([b(f, d_-.10*(f-.8), .05+max(0, f-1.45)*.55) for f in fs], .016, 6, 'rojo') for d_ in (4.42, 4.71)]; [P.cyl(b(f, 4.42-.10*(f-.8), .05+max(0, f-1.45)*.55), b(f, 4.71-.10*(f-.8), .05+max(0, f-1.45)*.55), .011, 6, 'rojo') for f in (.98, 1.22, 1.46, 1.68)]
        c = b(.80, 7.33, .04); P.box(c+V((-.10, -.17, .02)), c+V((.10, .17, .06)), 'gris', .006); P.cyl(c+V((0, -.12, 0)), c+V((0, .12, 0)), .05, 12, 'gris')
    # ---- tapas de limpieza del hogar con sus canaletas, y tapones de lavado
    if d2:
        for i, d_ in enumerate((8.91, 9.53, 10.02)): P.lathe(b(.985, d_), Nf(.985), [(.115, 0), (.115, .016), (.10, .022), (0, .022)], 20, 'gris'); bridaje(P, b(.985, d_, .022), Nf(.985), .08, 6, 'gris') if d1 else None; P.bolt(b(.985, d_, .022), Nf(.985), .017, 'gris')
        for f in (.865, 1.10): P.tube([b(f, 8.40, .022), b(f, 10.18, .022)], .026, 7, 'negro')
        P.box(b(.985, 8.42, -.01)-V((.05, 0, .05)), b(.985, 8.42, .012)+V((.05, .02, .05)), 'negro', 0)
        for x, d_, z in ((1.015, 7.73, 2.77),): P.lathe(b(1.1, 7.73), Nf(1.1), [(.075, 0), (.075, .008), (.035, .010), (.030, .03), (0, .03)], 14, 'gris')
        for d_ in (9.22, 10.04): P.lathe(S(1.18, d_, 2.47), X, [(.075, 0), (.075, .008), (.05, .010), (.05, -.0)], 14, 'mate'); P.box(S(1.18, d_-.022, 2.448), S(1.215, d_+.022, 2.492), 'gris', .003)
        P.box(S(1.20, 9.62, 2.46), S(1.30, 9.80, 2.50), 'laton', .006); P.box(S(1.20, 9.64, 2.38), S(1.29, 9.78, 2.46), 'laton', .010); [P.cyl(S(1.26, d_, 2.38), S(1.26, d_, 2.29), .020, 8, 'gris') for d_ in (9.67, 9.75)]
        # ---- valvulas de alimentacion y bajantes de los areneros
        for d_ in ((3.17, 3.62) if s > 0 else (3.0,)):
            f = 1.59; P.lathe(b(f, d_-.10), Nf(f), [(.105, 0), (.105, .012), (.06, .014), (.06, .03)], 18, 'mate'); P.cyl(b(f, d_-.17, .10), b(f, d_-.02, .10), .042, 12, 'laton', bev=.006 if d1 else 0); P.lathe(b(f, d_-.17, .10), F, [(.028, 0), (.028, .05), (.020, .06), (.020, .10), (0, .10)], 8, 'laton'); P.cyl(b(f, d_, .10)-UP*.12, b(f, d_, .10)+UP*.05, .050, 12, 'laton', bev=.006 if d1 else 0); P.lathe(b(f, d_, .10)-UP*.21, UP, [(.045, 0), (.052, .02), (.052, .10)], 8, 'negro')
            P.tube([b(f, d_, .10)-UP*.18, b(f, d_, .10)-UP*.38, S(1.11, d_+(.12 if d_ < 3.5 else 0), 2.42), S(1.11, d_+(.12 if d_ < 3.5 else 0), ZP)], .032, 9, 'tubo', bend=.12)
        for d0, l in ((3.55, ((3.58, 1.30), (4.25, 1.70))), (3.75, ((3.98, 1.25), (5.0, 1.68)))): (a, f), (e, h) = l; P.tube([b(1.0, d0, .02), b(1.12, d0+.02, .05), b(f, a, .055), b(h, e, .06), S(1.12, e+.1, ZP)], .017, 6, 'negro', bend=.10)
        P.box(b(.98, 3.68, .0)-V((.05, .12, .04)), b(.98, 3.68, .05)+V((.05, .12, .03)), 'gris', .010); [P.lathe(b(1.0, d_, .06), (s*.5, 0, .8), [(.03, 0), (.03, .03), (.018, .035), (0, .05)], 8, 'gris') for d_ in (3.60, 3.76)]
    # ---- arqueta del arenero: palancas de mando y espigas (el cuerpo va en bajos)
    if d2:
        for d_ in (3.49, 3.79): P.lathe(S(.565, d_, 3.86), (s, 0, .25), [(.065, 0), (.065, .02), (.045, .03), (.045, .055), (.025, .06), (.025, .09), (0, .09)], 12, 'gris'); P.viga(S(.64, d_, 3.88), S(.675, d_+.02, 3.72), .035, .012, X, 'gris'); P.cyl(S(.50, d_+.05, 4.0), S(.52, d_+.05, 4.13), .022, 8, 'gris')
        P.lathe(S(.655, 3.66, 3.67), (s, 0, .4), [(.05, 0), (.05, .03), (.02, .04), (0, .05)], 12, 'gris')
    # ---- tuberias bajo la plataforma, con sus abrazaderas
    P.tube([S(1.50, 10.2, 2.00), S(1.50, 9.6, 2.14), S(1.50, .72, 2.115), S(1.50, .52, 2.02), S(1.50, -.08, 1.14), S(1.40, -.20, 1.06)] if s < 0 else [S(1.49, 9.0, 2.13), S(1.49, .80, 2.11), S(1.40, .60, 2.06)], .036, 9, 'tubo', bend=.12)
    P.tube([S(1.40, 9.9, 2.05), S(1.40, 5.0, 2.03), S(1.35, 4.8, 1.95)], .014, 6, 'tubo', bend=.06) if d2 else None
    P.tube([S(1.45, 7.9, 2.10), S(1.45, 8.5, 2.10), S(1.45, 10.15, 1.37), S(1.45, 11.20, 1.35)], .040, 9, 'tubo', bend=.18)
    if d2:
        for d_ in (1.0, 2.8, 4.6, 6.4, 8.2, 9.7): P.box(S(1.44, d_-.015, 2.03), S(1.55, d_+.015, 2.19), 'negro', .003)
        for d_ in (2.9, 4.4, 5.9, 7.4, 8.9): P.viga(S(1.52, d_, 2.22), S(.98, d_, 2.05), .05, .02, F, 'negro')
        P.box(S(1.40, 10.3, 1.28), S(1.50, 10.34, 1.70), 'gris', .003)
    # ---- barandilla de la cabina, cartabon y engrasadores
    if d2: P.tube([S(XC, 10.42, 3.60), S(XC+.055, 10.34, 3.60), S(XC+.055, 10.34, 3.12), S(XC, 10.42, 3.12)], .017, 7, 'rojo', bend=.03)

def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; xs = np.linspace(-1.5, 1.5, (17, 11, 7)[lv]); f0 = lambda x: df(abs(x))-.06; TR = 12.36
    ph = [(-x, z) for x, z in BOR[::-1]]+[(x, zt(x)) for x in xs[1:-1]]+BOR
    if not d2: ph = [(-x, z) for x, z in BOR[::-2]]+[(x, zt(x)) for x in xs[1:-1]]+BOR[::2]
    # ---- techo: exterior, forro, canto trasero, juntas, respiradero y argollas
    for (a, za), (b_, zb) in zip(ph, ph[1:]):
        e = 1 if abs(a+b_)/2 < 1.5 else 0; da, db = f0(a), f0(b_); ta, tb = (TR if e else FIN,)*2
        if e: lamina(P, [(a, da, za), (b_, db, zb), (b_, tb, zb), (a, ta, za)], 'techo', UP)
        lamina(P, [(a*.985, da, za-.03), (b_*.985, db, zb-.03), (b_*.985, tb, zb-.03), (a*.985, ta, za-.03)], 'interior', (-a*.6, 0, -1)); lamina(P, [(a, da, za), (b_, db, zb), (b_*.985, db, zb-.03), (a*.985, da, za-.03)], 'negro', F)
        P.loft([[V((x*k, y, z-h)) for y, k, h in ((t-.012, 1, 0), (t+.012, 1, 0), (t+.012, .985, .035), (t-.012, .985, .035))] for x, z, t in ((a, za, ta), (b_, zb, tb))], 'negro')
        if d2 and e: [P.loft([[V((x, d_-.018, z-.004)), V((x, d_-.018, z+.006)), V((x, d_+.018, z+.006)), V((x, d_+.018, z-.004))] for x, z in ((a, za), (b_, zb))], 'techo') for d_ in (10.98,)]
    P.box((-.55, 11.02, 4.23), (.55, 12.11, 4.285), 'techo', .006); P.box((-.60, 10.99, 4.285), (.60, 12.14, 4.315), 'techo', .006); P.box((-.45, 10.45, 4.24), (.45, 10.86, 4.275), 'techo', .005) if d2 else None
    if d2: [P.tube([(s*1.05, d_, zt(1.05)), (s*1.05, d_, zt(1.05)+.07), (s*1.05, d_+.09, zt(1.05)+.07), (s*1.05, d_+.09, zt(1.05))], .011, 5, 'negro', bend=.025) for s in (1, -1) for d_ in (10.55, 11.75)]
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); m = lambda a, b, o=0.: S(XC+o, a, b); n = V((s*.32, -1, 0)).normalized(); mo = lambda a, b, o=0.: S(a, df(a), b)+n*o; q = ovalo(lv)
        for k in (0, 1): w = vent(k, lv); d2 and marco(P, w, m, -.004, .034, -.02, .022, 'rojo'); lamina(G, [S(XC-(.022 if d2 else 0), *p) for p in w], '$cristal', X); lamina(G, [S(XC-.024, *p) for p in w], '$cristal', -X)
        if d2: marco(P, q, mo, -.004, .022, -.02, .012, 'gris'); P.box(S(XC-.05, 11.90, 2.96), S(XC-.02, 11.94, 3.57), 'gris', 0)
        lamina(G, [mo(*p, -.014) for p in q], '$cristal', n); lamina(G, [mo(*p, -.016) for p in q], '$cristal', -n)
        # ---- borde trasero rojo, montante, pasamanos bajo las ventanas y placas
        P.tube([S(XC+.004, 12.235, 3.88), S(XC+.004, 12.235, 3.70), S(XC+.004, 12.20, 3.655), S(XC+.004, 12.12, 3.65), S(XC+.004, 12.09, 3.60), S(XC+.004, 12.06, 3.59)], .017, 6, 'rojo', bend=.02) if d2 else None; P.cyl(S(XC, 12.065, 1.80), S(XC, 12.065, 3.62), .022, 9, 'rojo')
        P.cyl(S(XC+.05, 10.58, 2.70), S(XC+.05, 11.80, 2.70), .017, 7, 'negro'); d2 and [P.cyl(S(XC-.01, d_, 2.70), S(XC+.055, d_, 2.70), .014, 6, 'negro') for d_ in (10.60, 11.78)]
        P.box(S(XC-.005, 10.42, 2.79), S(XC+.006, 12.05, 2.81), 'negro', 0) if d2 else None; rotulos(P, s, XC, 'datosm', (11.18, 2.35), (11.20, 2.57), (10.62, 1.995), (11.18, 1.955))
        # ---- interior: forro con las mismas ventanas, asiento
        hue = [vent(0, lv), vent(1, lv)]
        for ext, hu, mp, nn in (([(RC-.02, 2.25), (XC-.01, 2.25), (XC-.01, 3.70), (1.52, 3.86), (RC-.02, zt(RC)-.02)], [q], lambda a, b: S(a, df(a)+.018, b), -n), ([(0, 3.7), (.55, 3.6), (RC, 3.0), (RC, zt(RC)-.02), (.55, zt(.55)-.02), (0, zt(0)-.02)], [], lambda a, b: S(a, 10.19, b), (0, 1, 0)), ([(10.41, 1.78), (12.02, 1.78), (12.07, 2.90), (12.07, 3.64), (10.41, 3.70)], hue, lambda a, b: S(XC-.026, a, b), -X)):
            pts = ext+[p for h in hu for p in h]; [lamina(P, [mp(*pts[i]) for i in t], 'interior', nn) for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in [ext]+hu])]
        if d2: P.cyl(S(1.18, 11.60, 1.80), S(1.18, 11.60, 2.36), .025, 8, 'negro'); P.cyl(S(1.18, 11.60, 2.36), S(1.18, 11.60, 2.43), .18, 16, 'cuero', bev=.02); P.box(S(1.36, 11.45, 2.55), S(1.40, 11.75, 2.90), 'cuero', .01)
        P.box(S(XC-.026, 12.02, 1.78), S(XC, 12.034, 2.90), 'negro', 0); P.box(S(XC-.026, df(XC)-.01, 1.77), S(XC-.001, 12.03, 1.785), 'negro', 0)
        # ---- estribo largo bajo la cabina, chapa de los peldanos y peldanos rojos de madera
        P.box(S(1.02, 10.0, 1.60), S(1.57, 12.17, 1.625), 'negro', .003); d2 and [P.box(S(1.30, d_-.03, 1.625), S(1.56, d_+.03, 1.77), 'negro', 0) for d_ in (10.5, 11.05, 11.6, 12.1)]
        P.prism([(11.86, 1.62), (12.11, 1.62), (12.11, .46), (11.72, .46), (11.80, .56), (11.86, .75)], 'x', s*1.30, s*1.315, 'negro')
        for z, a in ((1.445, 11.82), (.925, 11.82), (.465, 11.67)): P.box(S(1.30, a, z-.03), S(1.585, 12.12, z), 'negro', 0); lamina(P, [S(x, d, z+.002) for x, d in ((1.31, a+.01), (1.58, a+.01), (1.58, 12.11), (1.31, 12.11))], '#uv', UP, [tex.uv_rect(tex.MAD, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))]); P.box(S(1.575, a, z-.028), S(1.592, 12.12, z+.006), 'rojo', .003)
        if d2:                                                          # inyector bajo la cabina, varillas y tubos
            c = 'verdin' if s > 0 else 'gris'; P.lathe(S(1.42, 11.22, 1.26), (0, 1, 0), [(.05, 0), (.075, .01), (.075, .03), (.045, .05), (.045, .12), (.075, .14), (.08, .22), (.055, .26), (.055, .34), (.075, .36), (.07, .44), (0, .47)], 12, c); P.lathe(S(1.42, 11.22, 1.36), F, [(.055, 0), (.075, .0), (.075, .025), (.045, .03)], 12, c); P.cyl(S(1.42, 11.46, 1.30), S(1.42, 11.46, 1.60), .018, 7, 'gris'); P.cyl(S(1.42, 11.62, 1.30), S(1.42, 11.62, 1.60), .018, 7, 'gris'); P.cyl(S(1.42, 11.46, 1.30), S(1.42, 11.46, 1.38), .035, 9, c)
            P.tube([S(1.40, 11.46, 1.22), S(1.38, 11.50, .80), S(1.30, 11.40, .62), S(1.20, 11.10, .58)], .034, 8, 'tubo', bend=.10); P.tube([S(1.42, 11.66, 1.26), S(1.42, 11.78, 1.24), S(1.30, 11.80, .90), S(1.10, 12.0, .55), S(1.0, 12.3, .50)], .034, 8, 'goma', bend=.12); [P.cyl(S(1.36, d_, 1.60), S(1.36, d_, 1.10), .012, 5, 'gris') for d_ in (10.75, 10.98)]
    # ---- frente del hogar con su griferia, y piso
    P.loft([[V((x, d_, z)) for x, z in [(-1.10, 1.80), (-.985, 2.95)]+[(.985*cos(a), 2.95+.96*sin(a)) for a in np.linspace(pi, 0, (12, 8, 5)[lv])][1:-1]+[(.985, 2.95), (1.10, 1.80)]] for d_ in (10.2, 10.62)], 'interior'); lamina(P, [(x, 10.624, z) for x, z in ((.96, 1.82), (-.96, 1.82), (-.96, 3.74), (.96, 3.74))], '#uv', (0, 1, 0), [tex.uv_rect(tex.HOG, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))])
    P.box((-1.57, 10.2, 1.735), (1.57, 12.13, 1.775), 'negro', 0)
    if d2:
        P.tube([(.05, 10.64, 3.55), (.05, 10.78, 3.55), (-.18, 10.80, 3.05)], .018, 7, 'acero', bend=.03); P.lathe((-.62, 10.62, 2.75), (0, 1, 0), [(.02, 0), (.02, .16), (.14, .16), (.14, .18), (0, .18)], 16, 'rojo'); [P.cyl((x, 10.66, 1.8), (x, 10.66, 3.1), .016, 6, 'cobre') for x in (-.86, -.78, .78, .88)]
        P.lathe((.95, 10.75, 2.65), (0, 1, 0), [(.10, .10), (.135, .10), (.135, .125), (.10, .125), (.10, .10)], 16, 'laton', False); P.cyl((.95, 10.62, 2.65), (.95, 10.86, 2.65), .02, 8, 'laton'); [P.cyl((.95, 10.86, 2.65), (.95+.115*cos(f), 10.86, 2.65+.115*sin(f)), .009, 5, 'laton') for f in np.arange(4)*pi/2]

def domos(P):
    """arenero con sus arquetas a los costados, domo del vapor y valvulas de seguridad"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2
    def sec(d, w, z, wb, k=.10):
        """seccion del arenero: tapa a la altura z y ancho w, y faldones que bajan a buscar la caldera en x = wb"""
        zb = ZC+math.sqrt(RC*RC-wb*wb)-.03; L = [(wb, zb), (wb-(wb-w)*.10, zb+(z-zb)*.18), (w+(wb-w)*.10, zb+(z-zb)*.62), (w, z-k), (w-k*.30, z-k*.30), (w-k, z)] if d2 else [(wb, zb), (w, z-k), (w-k, z)]; return [V((x, d, a)) for x, a in L]+[V((-x, d, a)) for x, a in L[::-1]]
    P.loft([sec(*q) for q in (((2.96, .26, 3.97, .30, .02), (3.02, .36, 4.09, .42, .08), (3.12, .42, 4.165, .50, .12), (3.30, .45, 4.195, .58, .12), (3.34, .50, 4.20, .80, .12), (3.95, .50, 4.20, .80, .12), (3.99, .45, 4.20, .58, .12), (4.16, .43, 4.175, .52, .12), (4.30, .38, 4.11, .44, .09), (4.40, .30, 4.02, .36, .05), (4.45, .24, 3.95, .28, .02)) if d2 else ((2.97, .30, 3.98, .34, .03), (3.12, .43, 4.17, .50, .12), (3.34, .50, 4.20, .80, .12), (3.95, .50, 4.20, .80, .12), (4.16, .43, 4.175, .52, .12), (4.43, .26, 3.97, .30, .03)))], 'negro')
    P.box((-.24, 3.38, 4.19), (.24, 4.07, 4.235), 'negro', .012); d2 and P.box((-.27, 3.36, 4.232), (.27, 4.09, 4.248), 'negro', .004)
    P.lathe((0, 6.20, ZC), UP, [(.84, .52), (.78, .64), (.70, .76), (.63, .87), (.575, .965), (.548, 1.06), (.543, 1.20), (.52, 1.31), (.455, 1.395), (.36, 1.435), (.20, 1.45), (0, 1.453)] if d1 else [(.82, .55), (.70, .76), (.575, .965), (.543, 1.20), (.50, 1.34), (.36, 1.435), (0, 1.453)] if d2 else [(.80, .55), (.575, .97), (.54, 1.22), (.40, 1.42), (0, 1.453)], (40, 40, 38)[lv], 'negro'); P.cyl((0, 6.20, 4.37), (0, 6.20, 4.40), .025, 8, 'gris') if d2 else None
    P.lathe((0, 7.30, ZC+RC-.03), UP, [(.24, 0), (.24, .045), (0, .05)], 20, 'negro')
    for x in (-.11, .11): P.lathe((x, 7.30, 3.92), UP, [(.075, 0), (.075, .03), (.055, .04), (.055, .09), (.095, .10), (.095, .20), (.075, .215), (.05, .22), (.045, .29), (0, .30)] if d2 else [(.06, 0), (.09, .10), (.09, .20), (.04, .30)], 14, 'bronce')
    if d2:
        P.lathe((0, 6.95, ZC+RC-.02), UP, [(.12, 0), (.12, .035), (.05, .04), (.05, .06), (0, .06)], 14, 'negro'); P.tube([(.12, 6.6, 3.88), (.16, 6.9, 3.91), (.16, 7.6, 3.93), (.14, 10.15, 3.93)], .013, 6, 'negro'); P.tube([(.30, 5.9, 3.72), (.34, 6.5, 3.78), (.24, 7.0, 3.91), (.22, 7.6, 3.92), (.2, 10.15, 3.92)], .012, 6, 'negro')

def bajos(P, G):
    """bastidor, soporte del mecanismo, frenos, cenicero y aparatos"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; domos(P)
    P.box((-.95, .4, 1.92), (.95, 8.2, 1.96), 'mate', 0)
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); P.prism([(-.84, .62), (-.84, 1.34), (.10, 2.05), (1.95, 2.05), (2.05, 1.66), (8.40, 1.66), (9.0, 1.28), (12.10, 1.28), (12.10, .92), (9.6, .92), (8.9, .62), (2.2, .60), (1.9, .52), (.7, .52), (.45, .90), (-.40, .90), (-.6, .62)], 'x', s*.60, s*.66, 'bastidor', .004 if d1 else 0)
        if d1: [P.lathe(S(.66, d_, z), X, [(.016, 0), (.012, .009), (0, .013)], 6, 'bastidor') for d_, z in [(x, 1.90) for x in np.arange(.2, 1.9, .28)]+[(x, y) for x in (2.10, 3.72, 3.80, 5.42, 5.50, 7.12, 7.20) for y in (.85, 1.05, 1.25, 1.45)]+[(x, 1.20) for x in np.arange(9.1, 12, .24)]]
        if d2:
            for d_ in DM: P.box(S(.66, d_-.19, .56), S(.72, d_+.19, 1.02), 'gris', .006)
            for a, b_ in zip(DM, DM[1:]): P.prism([((a+b_)/2-.32, 1.62), ((a+b_)/2+.32, 1.62), ((a+b_)/2+.10, 1.50), ((a+b_)/2-.10, 1.50)], 'x', s*.67, s*.77, 'gris')
            for i, d_ in enumerate(DM):                                 # zapatas por detras de cada rueda y tubos de los areneros
                y = d_+R+.06 if i < 3 else d_+R+.05; P.prism([(y-.03, .50), (y-.055, .66), (y-.055, .84), (y-.03, 1.0), (y+.05, .98), (y+.05, .52)], 'x', s*.80, s*.92, 'polvo'); P.viga(S(.86, y+.045, 1.30), S(.86, y+.045, .40), .07, .025, X, 'gris'); P.cyl(S(.70, y+.045, .44), S(1.0, y+.045, .44), .032, 9, 'gris')
                if i < 3: P.tube([S(1.0, d_-.45, 1.98), S(.97, d_-R*.93, 1.50), S(.95, d_-R*1.0, .55), S(.86, d_-R*.80, .13)], .018, 6, 'gris', bend=.12)
        # ---- guias de la cruceta y placa que las sujeta
        XG = XCI; P.box(S(XG-.055, 1.86, 1.115), S(XG+.055, 3.74, 1.19), 'gris', .005); P.box(S(XG-.055, 1.86, .915), S(XG+.055, 3.74, .985), 'gris', .005); P.prism([(1.86, .88), (1.86, 1.03), (1.98, 1.02), (2.06, .97), (2.02, .90)], 'x', s*(XG-.09), s*(XG+.09), 'cilindro')
        P.prism([(s*.66, 1.66), (s*1.30, 1.66), (s*1.30, .88), (s*1.15, .88), (s*1.05, 1.20), (s*.66, 1.25)], 'y', 3.69, 3.74, 'negro'); P.box(S(1.29, 3.66, .88), S(1.31, 3.77, 1.66), 'gris', .003)
        # ---- viga con nervios que lleva la corredera, eje del cambio de marcha y su brazo
        P.box(S(.70, 3.44, 1.655), S(1.40, 5.90, 1.685), 'negro', .004); P.box(S(1.335, 3.74, 1.42), S(1.36, 5.20, 1.66), 'negro', 0); P.prism([(5.15, 1.66), (5.88, 1.66), (5.85, 1.60), (5.52, 1.48), (5.15, 1.58)], 'x', s*1.38, s*1.40, 'negro'); P.box(S(1.20, 3.74, 1.405), S(1.40, 5.0, 1.43), 'negro', .003)
        if d2: [P.box(S(1.355, d_-.012, 1.42), S(1.395, d_+.012, 1.66), 'negro', 0) for d_ in (3.80, 4.10, 4.40, 4.68, 4.98)]; [P.bolt(S(1.36, 3.92, z), X, .018, 'gris') for z in (1.48, 1.60)]
        P.prism([(4.22, 1.43), (4.52, 1.43), (4.47, 1.27), (4.36, 1.24), (4.26, 1.27)], 'x', s*1.325, s*1.355, 'gris'); P.cyl(S(1.24, *PCO), S(1.37, *PCO), .05, 12, 'gris'); P.lathe(S(1.37, *PCO), X, [(.06, 0), (.06, .006), (0, .008)], 14, 'rojo') if d2 else None
        P.cyl(S(.3, 3.60, 1.86), S(1.33, 3.60, 1.86), .055, 12, 'gris'); P.box(S(1.02, 3.48, 1.68), S(1.20, 3.72, 1.96), 'gris', .015); P.prism([(3.52, 1.80), (3.50, 1.90), (3.58, 1.96), (3.72, 1.94), (3.90, 1.87), (4.06, 1.785), (4.09, 1.73), (4.05, 1.695), (3.98, 1.71), (3.85, 1.80), (3.70, 1.83), (3.62, 1.77)], 'x', s*1.24, s*1.285, 'gris', .006 if d1 else 0); P.lathe(S(1.285, 3.60, 1.86), X, [(.075, 0), (.075, .03), (.062, .035), (0, .037)], 16, 'rojo') if d2 else None; P.lathe(S(1.285, 4.03, 1.735), X, [(.032, 0), (.032, .02), (0, .022)], 10, 'rojo') if d2 else None
        if s < 0: P.viga(S(1.265, 3.60, 1.86), S(1.255, 3.58, 2.32), .10, .035, X, 'gris')
        # ---- aparatos sobre la viga: engrasadores a la derecha; bomba de agua de alimentacion a la izquierda
        if s < 0:
            for d_ in (5.55, 5.17):
                P.box(S(1.12, d_-.12, 1.685), S(1.36, d_+.12, 1.91), 'negro', .012); P.box(S(1.10, d_-.14, 1.91), S(1.38, d_+.14, 1.94), 'gris', .004); d2 and (P.lathe(S(1.36, d_, 1.80), X, [(.055, 0), (.055, .04), (.03, .05), (.03, .08), (0, .08)], 12, 'gris'), P.lathe(S(1.24, d_, 1.94), UP, [(.05, 0), (.05, .03), (.02, .04), (0, .06)], 10, 'gris'))
        else:
            P.lathe((1.04, 5.47, 2.05), X, [(0, 0), (.22, 0), (.245, .03), (.245, .33), (.22, .36), (.10, .375), (0, .375)] if d2 else [(.24, 0), (.24, .35), (0, .37)], 24, 'negro'); P.box((1.0, 5.24, 1.685), (1.36, 5.70, 1.84), 'negro', .010); P.box((1.05, 4.72, 1.72), (1.36, 5.20, 2.12), 'negro', .03); P.prism([(5.20, 2.18), (5.74, 2.18), (5.74, 1.70), (5.20, 1.70)], 'x', 1.01, 1.04, 'negro')
            if d2: [P.lathe((1.36, d_, 1.93), X, [(.105, 0), (.105, .03), (.085, .045), (0, .045)], 16, 'gris') for d_ in (4.84, 5.08)]; [bridaje(P, (1.39, d_, 1.93), X, .085, 5, 'gris') for d_ in (4.84, 5.08)] if d1 else None; P.box((1.405, 5.36, 1.98), (1.42, 5.58, 2.06), 'verdin', .003); P.tube([(1.20, 4.72, 1.95), (1.20, 4.40, 1.97), (1.22, 3.2, 2.05), (1.22, 2.6, 2.10)], .045, 9, 'tubo', bend=.12); P.tube([(1.20, 5.72, 2.0), (1.20, 6.1, 1.98), (1.12, 8.2, 1.82), (1.08, 8.75, 1.74)], .045, 9, 'tubo', bend=.12); P.lathe((1.22, 6.05, 1.90), UP, [(.05, 0), (.075, .02), (.075, .16), (.05, .18), (.03, .24), (0, .25)], 12, 'gris')
        # ---- cenicero, bajo de la caja de fuegos y cartelas del bastidor trasero
        P.prism([(8.55, 1.53), (10.22, 1.53), (10.22, 1.44), (9.9, 1.20), (9.0, 1.20), (8.60, 1.36)], 'x', s*.66, s*1.14, 'negro'); P.box(S(.66, 8.40, 1.50), S(XF+.025, 10.24, 1.56), 'gris', .004)
        if d1: [P.lathe(S(XF+.025, d_, 1.53), X, [(.015, 0), (.011, .008), (0, .011)], 6, 'gris') for d_ in np.arange(8.5, 10.2, .12)]
    P.box((-.66, 8.55, 1.10), (.66, 10.22, 1.53), 'mate', 0)
    for d_ in (-.5, .9, 2.0, 3.72, 5.45, 7.15, 8.9, 9.9, 11.9): P.box((-.61, d_-.05, .70 if d_ > 0 else .95), (.61, d_+.05, 1.26), 'bastidor', 0)
    P.box((-1.30, 11.95, .95), (1.30, 12.12, 1.73), 'negro', .01); P.box((-.05, 12.0, .95), (.05, ENG, 1.03), 'gris', .01); estriada(P, [(-1.25, 12.12, 1.785), (1.25, 12.12, 1.785)], [(-1.25, 12.52, 1.805), (1.25, 12.52, 1.805)], UP)
    if d2: [P.cyl((x, 12.0, .72), (x, 12.40, .70), .04, 9, 'goma') for x in (-.45, .45)]

# ================= RUEDAS =================
def eje_motor(P, principal=False):
    for s, f in ((-1, 0), (1, -pi/2)):                                  # la derecha lleva la manivela abajo; la izquierda va un cuarto de vuelta por detras
        q = lambda x, p: V((s*x, *giro(f, p))); X = (s, 0, 0); llanta(P, s, R, .645); radios(P, s, 15, .15, .65, .034, .024)
        P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in (((0, .76), (.17, .76), (.185, .80), (.175, .92), (.165, .945), (0, .945)) if P.lv == 0 else ((.185, .79), (.17, .94), (0, .945)) if P.lv == 1 else ((.18, .80), (.165, .945), (0, .945)))], 22, 'rueda'); P.lathe((s*.945, 0, 0), X, [(.105, 0), (.10, .007), (.015, .008), (.012, .014), (0, .014)], 18, 'rojo')
        if P.lv < 2: P.cyl(q(.80, (0, -MAN)), q(.955, (0, -MAN)), .115, 16, 'rueda')
        P.prism([giro(f, p) for p in ((-.125, 0), (-.095, -MAN), (.095, -MAN), (.125, 0))], 'x', s*.805, s*.935, 'rueda'); P.lv < 2 and P.cyl(q(.94, (0, -MAN)), q(1.28 if principal else 1.085, (0, -MAN)), .065 if principal else .05, 12, 'pulido')
        h = .20 if principal else .40; r = .65; a = math.acos(h/r); m = (12, 8, 4)[P.lv]; P.prism([giro(f, (r*sin(-a+2*a*i/m), r*cos(-a+2*a*i/m))) for i in range(m+1)], 'x', s*.80, s*.89, 'rueda', .006 if P.lv == 0 else 0)
        if principal: c = [giro(f, (0, -MAN)), giro(f, EXC)]; P.viga((s*1.30, *c[0]), (s*1.30, *c[1]), .11, .05, X, 'gris', .008); P.cyl((s*1.268, *c[0]), (s*1.335, *c[0]), .10, 14, 'gris'); P.cyl((s*1.275, *c[1]), (s*1.395, *c[1]), .045, 12, 'pulido'); P.lv < 2 and P.lathe((s*1.335, *c[0]), X, [(.05, 0), (.05, .006), (0, .006)], 4, 'rojo')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .10, 14, 'polvo')
def eje_libre(P, r, n=0, pasa=False):
    """rueda de disco en el bisel delantero y de radios en el trasero y el tender"""
    for s in (1, -1):
        llanta(P, s, r, r-.105)
        if n: radios(P, s, n, .11, r-.10, .034, .024, .15); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in (((0, .76), (.135, .76), (.14, .80), (.13, .93), (0, .93)) if P.lv == 0 else ((.14, .79), (.13, .93), (0, .93)))], 16, 'rueda')
        else: P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((0, .77), (.14, .77), (.16, .80), (r-.11, .82), (r-.11, .85), (.20, .86), (.17, .885), (.15, .93), (0, .93))], 24, 'rueda'); [P.lathe((s*.853, .235*cos(a), .235*sin(a)), (s, 0, 0), [(.025, 0), (.025, .004), (0, .004)], 10, 'mate') for a in (.8, .8+pi)] if P.lv == 0 else None; P.lathe((s*.93, 0, 0), (s, 0, 0), [(.085, 0), (.08, .007), (0, .008)], 16, 'rojo')
        if pasa: P.cyl((s*.92, 0, 0), (s*1.12, 0, 0), .07, 10, 'acero')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .085, 12, 'polvo')

# ================= BIELAS =================
def canal(P, s, a, b, h0, h1, x0, x1, col='blanco', fl='rojo'):
    """barra de biela de a a b a lo largo de d; si fl, con el canal pintado"""
    P.loft([[V((s*x, d, z*h)) for x, z in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))] for d, h in ((a, h0), (b, h1))], col)
    if fl and P.lv < 2: lamina(P, [(s*(x1+.0015), a+.04, -h0*.60), (s*(x1+.0015), b-.04, -h1*.60), (s*(x1+.0015), b-.04, h1*.60), (s*(x1+.0015), a+.04, h0*.60)], fl, (s, 0, 0))
def ojo(P, s, d, z, r, x0, x1, col='blanco', tapa='rojo'): P.cyl((s*x0, d, z), (s*x1, d, z), r, 16, col, bev=.004 if P.lv == 0 else 0); P.lathe((s*x1, d, z), (s, 0, 0), [(r*.62, 0), (r*.58, .006), (0, .007)], 12, tapa) if P.lv < 2 and tapa else None
def acople(P, s):
    D = [d-DM[0] for d in DM]; x0, x1 = .985, 1.055
    for i, d in enumerate(D):
        ojo(P, s, d, 0, .115 if i != 2 else .15, x0, x1+.012, tapa=None if i == 2 else 'rojo')
        if P.lv < 2 and i != 2: P.lathe((s*(x1+.0125), d, 0), (s, 0, 0), [(.082, 0), (.082, .004), (.070, .004)], 16, 'negro')
        if P.lv < 2: P.prism([(d-.085, .06), (d+.085, .06), (d+.075, .25), (d-.075, .25)], 'x', s*(x0+.002), s*(x1+.004), 'blanco', .005 if P.lv == 0 else 0); P.lathe((s*(x0+.035), d, .25), UP, [(.018, 0), (.018, .02), (.010, .025), (.010, .055), (0, .06)], 8, 'blanco')
    for a, b in zip(D, D[1:]): canal(P, s, a+.09, b-.09, .062, .062, x0+.006, x1-.004, fl=None)
    if P.lv < 2: [ojo(P, s, d, 0, .07, x0-.002, x1+.010) for d in (D[1]-.22, D[2]+.24)]
def motriz(P, s):
    x0, x1 = 1.165, 1.25; canal(P, s, .22, BIE-.12, .070, .105, x0, x1); ojo(P, s, 0, 0, .09, x0-.005, x1+.005, 'gris', None); P.prism([(-.02, .09), (.24, .085), (.30, .068), (.30, -.068), (.24, -.085), (-.02, -.09)], 'x', s*(x0+.004), s*(x1-.004), 'blanco'); ojo(P, s, BIE, 0, .165, x0-.008, x1+.008, tapa=None); P.lathe((s*(x1+.008), BIE, 0), (s, 0, 0), [(.118, 0), (.118, .008), (0, .008)], 20, 'negro')
    if P.lv < 2: P.prism([(BIE-.10, .12), (BIE+.09, .12), (BIE+.085, .25), (BIE-.085, .25)], 'x', s*(x0+.005), s*(x1-.002), 'blanco'); [P.lathe((s*1.205, BIE+e, .25), UP, [(.018, 0), (.018, .02), (.010, .025), (.010, .055), (0, .06)], 8, 'blanco') for e in (-.04, .045)]
def cruceta(P, s):
    X = (s, 0, 0); P.box((s*(XCI-.06), -.24, .218), (s*(XCI+.06), .24, .342), 'gris', .005)
    for a, b in ((XCI-.10, XCI-.062), (XCI+.062, XCI+.10)): P.prism([(-.25, .37), (.25, .37), (.25, .21), (.14, .15), (.115, -.10), (-.15, -.10), (-.17, .15), (-.25, .21)], 'x', s*a, s*b, 'gris', .005 if P.lv == 0 else 0)
    P.cyl((s*(XCI-.11), 0, 0), (s*(XCI+.115), 0, 0), .062, 14, 'gris'); P.cyl((s*XCI, -.10, 0), (s*XCI, -1.36, 0), .048, 14, 'pulido'); P.cyl((s*XCI, -.08, 0), (s*XCI, -.26, 0), .082, 14, 'gris')
    if P.lv < 2: P.lathe((s*(XCI+.115), 0, 0), X, [(.072, 0), (.072, .012), (.045, .014), (.045, .03), (0, .03)], 6, 'rojo'); P.box((s*(XCI+.055), -.045, -.29), (s*(XCI+.085), .045, -.08), 'gris', .006); P.cyl((s*(XCI+.05), 0, -.25), (s*1.35, 0, -.25), .024, 10, 'gris'); [P.bolt((s*(XCI+.10), d_, .29), X, .018, 'negro') for d_ in ((-.19, -.095, 0, .095, .19) if P.lv == 0 else ())]
def excentrica(P, s): x0, x1 = 1.342, 1.382; canal(P, s, .07, BEX-.09, .034, .046, x0, x1, 'gris'); ojo(P, s, 0, 0, .052, x0-.004, x1+.006, 'gris'); ojo(P, s, BEX, 0, .10, x0-.006, x1+.016, 'gris', None); P.lathe((s*(x1+.016), BEX, 0), (s, 0, 0), [(.085, 0), (.06, .02), (0, .026)], 14, 'negro') if P.lv < 2 else None
def corredera(P, s):
    n = (9, 5, 3)[P.lv]; zz = np.linspace(-.36, .16, n); cu = lambda z: .10*((z+.10)/.42)**2          # arco abierto hacia delante
    P.prism([(-cu(z)-.055, z) for z in zz]+[(-cu(z)+.055, z) for z in zz[::-1]], 'x', s*1.25, s*1.295, 'gris'); P.prism([(-.10, -.30), (.02, -.34), (.045, -BCO), (.0, -BCO-.045), (-.045, -BCO), (-.06, -.42)], 'x', s*1.25, s*1.33, 'gris'); P.cyl((s*1.25, 0, -BCO), (s*1.39, 0, -BCO), .032, 12, 'gris')
    if P.lv < 2: lamina(P, [(s*1.2962, -cu(z)-.020, z) for z in np.linspace(-.28, .02, 5)]+[(s*1.2962, -cu(z)+.020, z) for z in np.linspace(.02, -.28, 5)], 'mate', (s, 0, 0)); P.lathe((s*1.30, 0, -TAC), (s, 0, 0), [(.03, 0), (.03, .012), (0, .014)], 10, 'rojo')
def radio(P, s):
    x0, x1 = 1.205, 1.243; canal(P, s, .10, RAD-.42, .040, .034, x0, x1, 'gris'); canal(P, s, RAD-.42, RAD-.02, .045, .055, x0-.004, x1+.004, 'gris', None); ojo(P, s, 0, 0, .05, x0, 1.30, 'gris'); ojo(P, s, RAD, 0, .055, x0-.004, x1+.004, 'gris', None)
    if P.lv < 2: P.lathe((s*(x1+.004), RAD-.36, 0), (s, 0, 0), [(.028, 0), (.028, .010), (0, .012)], 10, 'rojo')
def palanca(P, s): L = ZPA-ZBA; P.loft([[V((s*x, y, z)) for x, y in ((1.258, -w), (1.29, -w), (1.29, w), (1.258, w))] for z, w in ((.03, .04), (-.14, .048), (-.40, .036), (-L, .026))], 'gris'); ojo(P, s, 0, 0, .046, 1.254, 1.296, 'gris'); ojo(P, s, 0, -L, .042, 1.254, 1.296, 'gris')
def bieleta(P, s): P.viga((s*1.318, 0, 0), (s*1.318, BUN, 0), .045, .026, (s, 0, 0), 'gris', .004); [ojo(P, s, d, 0, .044, 1.300, 1.338, 'gris') for d in (0, BUN)]
def vastago(P, s): P.cyl((s*XCI, -.45, 0), (s*XCI, .28, 0), .028, 10, 'pulido'); P.cyl((s*(XCI-.02), 0, 0), (s*1.30, 0, 0), .026, 10, 'gris')
PIEZAS = {'Acople': acople, 'Motriz': motriz, 'Cruceta': cruceta, 'Excentrica': excentrica, 'Corredera': corredera, 'Radio': radio, 'Palanca': palanca, 'Bieleta': bieleta, 'Vastago': vastago}

# ================= BISELES DE LA MAQUINA =================
def ballesta(P, s, x, d, z, L, n, h=.018, inv=False):                   # paquete de hojas; inv: la mas corta arriba
    if P.lv == 0:                                                       # hojas arqueadas: las puntas quedan altas y el centro cargado
        for k in range(n):
            l = L-L*.8*k/n; u = np.linspace(-l, l, 7); e = 1 if inv else -1; c = lambda y: z-.055*(1-(y/L)**2)+e*(h+.002)*k; P.prism([(d+y, c(y)) for y in u]+[(d+y, c(y)-h) for y in u[::-1]], 'x', s*x, s*(x+.10), 'gris')
    else: e = 1 if inv else -1; H = n*(h+.002)*e; P.prism([(d-L, z), (d+L, z), (d+L*.2, z+H), (d-L*.2, z+H)], 'x', s*x, s*(x+.10), 'gris')
def bisel_del(P):
    d2 = P.lv < 2
    for s in (1, -1): P.prism([(-.45, .34), (-.45, .56), (.55, .56), (1.75, .50), (1.75, .40), (.55, .34)], 'x', s*.56, s*.62, 'bastidor'); d2 and P.box((s*.62, -.15, .24), (s*.70, .15, .56), 'gris', .006)
    ballesta(P, 1, -.55, 0, .74, .001, 1) if 0 else None; P.box((-.60, -.40, .42), (.60, -.32, .54), 'bastidor', 0); P.box((-.60, .34, .40), (.60, .44, .54), 'bastidor', 0); P.box((-.30, 1.65, .40), (.30, 1.85, .52), 'bastidor', 0); P.cyl((0, 0, .60), (0, 0, .92), .17, 12, 'bastidor')
    for k in range(6 if P.lv == 0 else 1): w = .60-.07*k; P.box((-w, -.40, .60+.022*k), (w, -.30, .618+.022*k if P.lv == 0 else .72), 'gris', 0)          # ballesta atravesada, que se ve por delante
def bisel_tra(P):
    d1 = P.lv == 0; d2 = P.lv < 2; bv = .006 if d1 else 0; D = DT
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(8.60, .60), (8.72, .52), (9.40, .50), (10.45, .46), (10.45, .60), (9.45, .72), (8.95, .80), (8.60, .82)], 'x', s*1.0, s*1.08, 'gris', bv); P.prism([(11.20, .46), (11.62, .50), (11.72, .72), (11.60, .80), (11.20, .70)], 'x', s*1.04, s*1.20, 'gris', bv)
        P.prism([(10.44, .38), (11.24, .38), (11.24, .78), (11.05, .86), (10.65, .86), (10.44, .78)], 'x', s*.98, s*1.16, 'gris', bv); P.box((s*1.15, D-.22, .33), (s*1.25, D+.22, .78), 'gris', .012 if d1 else 0); P.box((s*1.14, D-.26, .78), (s*1.27, D+.26, .84), 'gris', bv)
        if d2:
            P.lathe((s*1.25, D, RT), X, [(.165, 0), (.165, .018), (.15, .03), (0, .034)], 20, 'gris'); [P.bolt((s*1.275, D+.14*i, RT+.14*j), X, .022, 'gris') for i in (-1, 1) for j in (-1, 1)] if d1 else None
            ballesta(P, s, 1.06, D, 1.09, .60, 7 if d1 else 6, .018); P.box((s*1.05, D-.06, .84), (s*1.17, D+.06, 1.12), 'gris', bv); P.box((s*1.10, 9.46, .925), (s*1.16, 11.86, .955), 'gris', bv); P.cyl((s*1.13, D-.12, .885), (s*1.13, D+.12, .885), .045, 10, 'gris'); [P.box((s*1.08, d_-.03, .93), (s*1.14, d_+.03, 1.16), 'gris', bv) for d_ in (10.24, 11.46)]
            for x in (1.06, 1.12, 1.18): P.prism([(8.88, .86), (8.96, .86), (9.42, .56), (9.42, .50), (9.30, .50)], 'x', s*(x-.010), s*(x+.010), 'gris')          # cartelas del tirante
            P.box((s*.95, 9.28, .40), (s*1.20, 9.46, .62), 'gris', .006); P.box((s*.80, D-RT-.12, .38), (s*.92, D-RT-.055, .74), 'polvo', bv); P.box((s*.66, 8.58, .55), (s*1.02, 8.72, .82), 'gris', .006)
        else: P.prism([(D-.6, 1.09), (D+.6, 1.09), (D+.1, .94), (D-.1, .94)], 'x', s*1.06, s*1.16, 'gris')
    for d_ in (8.68, 10.1, 11.55): P.box((-1.0, d_-.07, .48), (1.0, d_+.07, .70), 'bastidor', 0)
    P.cyl((0, D, .75), (0, D, .95), .20, 12, 'bastidor')

# ================= TENDER =================
DTR = 20.88; ZT0, ZTB = 1.62, 3.535                                     # testero trasero, bajo y alto del costado
def perf(lv): n = (6, 4, 2)[lv]; arc = lambda cx, cz, r, a, b: [(cx+r*cos(t), cz+r*sin(t)) for t in np.linspace(a, b, n)]; return [(12.56, 1.85), (12.56, 2.875)]+arc(12.71, 3.045, .17, -pi/2, 0)+arc(12.66, 3.42, .22, 0, pi/2)+[(12.43, 3.64), (12.43, 3.80), (13.655, 3.80), (13.655, ZTB), (18.20, ZTB)]+arc(18.20, 3.285, .25, pi/2, .74)+[(19.10, 2.86)]+[(19.44+.42*cos(t), 3.13+.42*sin(t)) for t in np.linspace(pi+.82, 1.5*pi, n)]+[(DTR, 2.71), (DTR, ZT0), (13.68, ZT0), (13.56, 1.665), (13.50, 1.75), (13.48, 1.85)]
BT_ = [(1.44, 3.955), (1.49, 3.92), (1.51, 3.87), (XT, 3.80)]; dtr = lambda r: 13.66+.10*(r[1]-3.80)/.155; ztt = lambda x: 4.20-.245*(x/1.44)**2          # canto y techo de la media cabina
def caja_t(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OT, 0)); pf = perf(lv)
    for s in (1, -1):
        C.panel(pf, [], lambda d, z: (s*XT, d, z), (s, 0, 0), tex.uv_ten)
        for i, (p, q) in enumerate(zip(BT_, BT_[1:])): ns = [V((s*(.35+.65*(i+e)/3), 0, .9*(1-(i+e)/3)+.001)).normalized() for e in (0, 1)]; C.cara([(s*r[0], d, r[1]) for r, d in ((p, 12.44), (p, dtr(p)), (q, dtr(q)), (q, 12.44))], [ns[0], ns[0], ns[1], ns[1]], [tex.uv_ten(d, min(r[1], 3.89)) for r, d in ((p, 12.44), (p, dtr(p)), (q, dtr(q)), (q, 12.44))])
    C.panel([(XT, ZT0), (XT, 2.71), (-XT, 2.71), (-XT, ZT0)], [], lambda a, z: (a, DTR, z), (0, 1, 0), lambda a, z: tex.uv_tra(-a*.985, z)); return malla(C, 'Caja')
def tender(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; pf = perf(lv)
    # ---- tanque de fuel sobre el de agua: faldones inclinados, tapa y boca de carga
    sc = lambda d, k=1: [V((x, d, z)) for x, z in ((-1.42, 3.50), (-1.42, 3.55), (-1.12, 3.50+.365*k), (1.12, 3.50+.365*k), (1.42, 3.55), (1.42, 3.50))]
    P.loft([sc(14.22), sc(17.93), [V((p.x, p.y+(3.865-p.z)*.93-.02 if p.z > 3.52 else p.y+.30, p.z)) for p in sc(17.96)]], 'humo'); P.box((-1.40, 13.70, 3.46), (1.40, 18.22, 3.52), 'negro', 0); P.box((-1.15, 13.80, 3.50), (1.15, 14.23, 3.83), 'negro', .008)
    P.box((-1.08, 14.26, 3.862), (1.08, 17.86, 3.872), 'cubierta', 0); [P.box((-1.0, a, 3.87), (1.0, b, 3.895), 'gris', .005) for a, b in ((14.45, 15.35), (15.42, 16.32))]
    if d2: [P.box((s*.98, d_-.03, 3.87), (s*1.06, d_+.03, 3.93), 'negro', .004) for s in (1, -1) for d_ in (14.6, 15.2, 15.6, 16.2)]
    P.lathe((.15, 17.38, 3.865), UP, [(.30, 0), (.30, .055), (.335, .06), (.335, .085), (.10, .11), (0, .115)], 26, 'gris'); P.tube([(.15, 17.70, 3.93), (.15, 17.78, 3.95), (.15, 17.90, 4.20), (.15, 17.86, 4.22)], .018, 6, 'gris', bend=.03) if d2 else None
    d2 and P.tube([(.62, 18.02, 3.80), (.62, 17.90, 4.02), (.62, 17.93, 4.20), (.62, 18.05, 4.27), (.62, 18.20, 4.25), (.62, 18.30, 4.12), (.62, 18.40, 3.45)], .024, 8, 'rojo', bend=.08); d2 and P.tube([(1.02, 18.02, 3.80), (1.02, 17.90, 4.02), (1.02, 17.93, 4.20), (1.02, 18.05, 4.27), (1.02, 18.20, 4.25), (1.02, 18.30, 4.12), (1.02, 18.40, 3.45)], .024, 8, 'rojo', bend=.08)          # pasamanos de la escalera
    # ---- plataforma trasera hundida, con los calderines, las bocas de agua y su caja
    lamina(P, [(x, *p) for x, p in ((-1.49, (18.24, 3.50)), (1.49, (18.24, 3.50)), (1.49, (19.16, 2.62)), (-1.49, (19.16, 2.62)))], 'negro', (0, 1, .9)); P.box((-1.49, 19.0, 2.57), (1.49, DTR-.02, 2.62), 'negro', 0); P.box((-.85, 18.72, 2.62), (-.25, 19.10, 3.20), 'gris', .01); P.box((.35, 18.66, 2.62), (1.0, 19.02, 3.12), 'gris', .01)
    for d_ in (19.41, 19.86): P.lathe((-1.05, d_, 2.84), (1, 0, 0), [(0, 0), (.16, .012), (.205, .05), (.21, .09), (.21, 2.01), (.205, 2.05), (.16, 2.09), (0, 2.10)] if d2 else [(0, 0), (.21, .05), (.21, 2.05), (0, 2.10)], 24, 'negro'); d2 and [P.box((x-.03, d_-.16, 2.61), (x+.03, d_+.16, 2.72), 'gris', 0) for x in (-.6, .6)]; d2 and [P.tube([(x, d_-.215, 2.65)]+[(x, d_-.215*cos(a), 2.84+.215*sin(a)) for a in np.linspace(0, pi, 7)]+[(x, d_+.215, 2.65)], .008, 4, 'gris') for x in (-.6, .6)]
    if d2: P.tube([(1.05, 19.41, 2.84), (1.12, 19.41, 2.84), (1.14, 19.86, 2.86), (1.14, 20.05, 2.86), (1.12, 20.2, 2.65)], .022, 7, 'gris', bend=.08)
    for x in (-.68, .68):
        q = roundpoly([(x-.52, 20.16), (x+.52, 20.16), (x+.52, 20.74), (x-.52, 20.74)], .16 if d2 else .10, (4, 2, 1)[lv]); P.loft([[V((a, b, z)) for a, b in q] for z in (2.61, 2.80)], 'negro'); P.loft([[V((x+(a-x)*k, 20.45+(b-20.45)*k, z)) for a, b in q] for k, z in ((1.03, 2.80), (1.03, 2.825), (.94, 2.85))], 'negro'); d2 and P.tube([(x-.14, 20.50, 2.85), (x-.14, 20.50, 2.91), (x+.14, 20.50, 2.91), (x+.14, 20.50, 2.85)], .012, 6, 'gris', bend=.03)
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); Q = tessellate_polygon([[V((*p, 0)) for p in pf]]); [lamina(P, [S(XT-.014, *pf[i]) for i in t], 'interior' if max(pf[i][0] for i in t) < 13.8 else 'negro', -X) for t in Q]; n = (6, 4, 2)[lv]
        P.tube([S(XT-.006, *p) for p in pf[2*n+5:4*n+8]], .013, 5, 'negro') if d2 else None; P.tube([S(XT, *p) for p in [(12.43, 2.875)]+pf[2:2*n+3]], .019, 7, 'rojo') if d2 else None          # ribete rojo de la media ventana
        # ---- perfil rojo: borde de abajo, subida del pie y extremos
        P.loft([[S(x, a, b) for x, (a, b) in ((XT-.01, p), (XT+.03, p), (XT+.03, q), (XT-.01, q))] for p, q in zip(((20.97, 1.56), (13.66, 1.56), (13.52, 1.605), (13.42, 1.70), (13.40, 1.765), (12.42, 1.765)), ((20.97, 1.645), (13.68, 1.645), (13.575, 1.675), (13.515, 1.75), (13.50, 1.855), (12.42, 1.855)))], 'rojo', caps=True); P.box(S(XT-.02, 12.42, .93), S(XT+.03, 12.505, 1.78), 'rojo', .003); P.box(S(XT-.02, 20.885, .81), S(XT+.03, 20.975, 1.60), 'rojo', .003)
        rotulos(P, s, XT, 'datost', (16.50, 2.35), (16.52, 2.11), (15.08, 2.02), (15.66, 1.995))
        P.cyl(S(XT+.01, 12.575, 1.86), S(XT+.01, 12.575, 2.90), .021, 8, 'rojo'); d2 and P.lathe(S(XT+.01, 12.575, 2.88), UP, [(.02, 0), (.034, .02), (.034, .045), (.02, .065), (0, .07)], 10, 'rojo'); d2 and P.tube([S(1.36, 12.60, 1.72), S(1.40, 12.60, 1.72), S(1.40, 12.60, 1.46), S(1.36, 12.60, 1.46)], .012, 6, 'rojo', bend=.02)
        # ---- bajo del tanque, bastidor y cofre de los peldanos
        P.prism([(s*.60, 1.64), (s*(XT-.02), 1.64), (s*(XT-.03), 1.48), (s*1.42, 1.36), (s*1.28, 1.30), (s*.60, 1.29)], 'y', 13.60, DTR-.02, 'negro'); P.box(S(.62, 12.6, 1.02), S(.80, DTR, 1.31), 'bastidor', 0); P.box(S(1.02, 13.3, 1.14), S(1.10, 20.7, 1.31), 'bastidor', 0)
        P.prism([(12.52, 1.80), (13.46, 1.80), (13.30, 1.50), (13.05, 1.42), (12.86, 1.20), (12.84, .60), (12.95, .46), (12.52, .46)], 'x', s*1.28, s*1.30, 'negro')
        for z, b_ in ((1.40, 12.83), (.90, 12.83), (.48, 12.98)): P.box(S(1.28, 12.52, z-.03), S(1.535, b_, z), 'negro', 0); lamina(P, [S(x, d, z+.002) for x, d in ((1.29, 12.53), (1.53, 12.53), (1.53, b_-.01), (1.29, b_-.01))], '#uv', UP, [tex.uv_rect(tex.MAD, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))]); P.box(S(1.525, 12.52, z-.028), S(1.542, b_, z+.006), 'rojo', .003)
        if d2:
            for d_ in (14.35, 18.66): P.lathe(S(1.30, d_, 1.22), UP, [(.05, 0), (.05, .05), (.03, .06), (.03, .10)], 10, 'gris'); P.box(S(1.12, d_-.05, 1.06), S(1.36, d_+.05, 1.12), 'rojo', .008); P.cyl(S(1.30, d_-.06, 1.10), S(1.30, d_-.06, 1.19), .025, 8, 'rojo')
            for d_ in (14.36, 16.85): P.prism([(d_-.09, ZTB-.01), (d_+.09, ZTB-.01), (d_+.09, 3.88), (d_+.05, 3.94), (d_-.05, 3.94), (d_-.09, 3.88)], 'x', s*1.40, s*1.425, 'humo'); P.lathe(S(1.425, d_, 3.86), X, [(.04, 0), (.04, .003), (0, .003)], 12, 'mate')
            P.tube([S(1.05, 13.78, 3.52), S(1.05, 13.78, 3.90), S(1.05, 13.86, 3.99), S(1.05, 13.98, 3.99), S(1.05, 14.02, 3.92)], .017, 7, 'rojo', bend=.06); P.tube([S(1.42, 13.68, 3.60), S(1.42, 13.68, 3.93), S(1.42, 13.72, 3.96), S(1.40, 13.78, 3.90)], .015, 7, 'rojo', bend=.04)
            P.lathe(S(XT, 20.62, 2.60), X, [(.055, 0), (.05, .014), (.03, .016), (.03, .035), (.012, .036), (.012, .03), (0, .03)], 12, 'rojo')
            P.tube([S(1.38, DTR+.02, 2.62), S(1.38, DTR+.10, 2.62), S(1.38, DTR+.10, 2.80), S(1.38, DTR-.03, 2.83)], .010, 5, 'negro', bend=.03) if 0 else None; P.tube([S(1.28, DTR-.03, 2.70), S(1.28, DTR-.02, 2.82), S(1.28, DTR+.05, 2.82), S(1.28, DTR+.05, 1.62)], .014, 6, 'negro', bend=.03)
            P.tube([S(1.46, DTR+.08, 1.62), S(1.46, DTR+.22, 1.62), S(1.46, DTR+.22, 2.04), S(1.46, DTR+.14, 2.04), S(1.46, DTR+.14, 1.10), S(1.46, DTR+.06, 1.10)] if 0 else [S(1.44, DTR+.10, 1.62), S(1.44, DTR+.16, 2.00), S(1.44, DTR+.22, 2.00), S(1.44, DTR+.22, 1.18), S(1.44, DTR+.08, 1.12)], .015, 7, 'rojo', bend=.03)
            P.box(S(1.02, DTR+.0, 2.44), S(1.10, DTR+.05, 2.62), 'rojo', .006)
        farol(P, (s*.95, DTR+.235, 2.40), .105, 1, 'negro', .20); P.box((s*.95-.03, DTR, 2.27), (s*.95+.03, DTR+.10, 2.33), 'negro', 0); tope(P, s*.975, TOPE_T, 1)
        # ---- estribos traseros
        P.prism([(DTR-.02, 1.58), (DTR+.08, 1.58), (DTR+.08, .34), (DTR-.02, .34)], 'x', s*1.30, s*1.32, 'negro'); [estriada(P, [(s*1.18, DTR+.02, z), (s*1.52, DTR+.02, z)], [(s*1.18, DTR+.26, z), (s*1.52, DTR+.26, z)], UP) for z in ((.80, 1.22) if d2 else (.80,))]
        P.prism([(20.55, .80), (20.70, .80), (20.62, .50), (20.50, .50)], 'x', s*.74, s*.77, 'negro')
    # ---- media cabina: techo, forro y frente del tanque con sus cofres
    xs = np.linspace(-1.44, 1.44, (15, 9, 7)[lv])
    for a, b_ in zip(xs, xs[1:]): lamina(P, [(a, 12.44, ztt(a)), (b_, 12.44, ztt(b_)), (b_, 13.76, ztt(b_)), (a, 13.76, ztt(a))], 'techo', UP); lamina(P, [(a, 12.44, ztt(a)-.03), (b_, 12.44, ztt(b_)-.03), (b_, 13.76, ztt(b_)-.03), (a, 13.76, ztt(a)-.03)], 'interior', -UP); [lamina(P, [(a, y, ztt(a)), (b_, y, ztt(b_)), (b_, y, ztt(b_)-.03), (a, y, ztt(a)-.03)], 'negro', (0, e, 0)) for y, e in ((12.44, -1), (13.76, 1))]
    for s in (1, -1): L = [(x*.985, z-.02) for x, z in BT_]; [lamina(P, [(s*p[0], 12.44, p[1]), (s*q[0], 12.44, q[1]), (s*q[0], dtr(q)-.005, q[1]), (s*p[0], dtr(p)-.005, p[1])], 'interior', (-s, 0, -.5)) for p, q in zip(L, L[1:])]
    lamina(P, [(-XT+.02, 13.655, 1.85), (XT-.02, 13.655, 1.85), (XT-.02, 13.655, 3.80), (1.44, 13.655, 3.93), (0, 13.655, 4.16), (-1.44, 13.655, 3.93), (-XT+.02, 13.655, 3.80)], 'interior', F); lamina(P, [(-XT+.02, 13.665, 3.50), (XT-.02, 13.665, 3.50), (XT-.02, 13.665, 3.80), (1.44, 13.665, 3.93), (0, 13.665, 4.16), (-1.44, 13.665, 3.93), (-XT+.02, 13.665, 3.80)], 'negro', (0, 1, 0))
    P.box((-XT+.02, 12.50, 1.80), (XT-.02, 13.66, 1.86), 'negro', 0); P.box((-1.28, 12.52, 1.0), (1.28, 12.66, 1.80), 'negro', .01); P.box((-.05, ENG, .95), (.05, 12.6, 1.03), 'gris', .01)
    if d2: [(P.box((x-.36, 13.60, 1.95), (x+.36, 13.65, 2.90), 'gris', .01), P.box((x+.26, 13.57, 2.36), (x+.30, 13.61, 2.50), 'laton', .003)) for x in (-1.0, 0, 1.0)]; P.lathe((.95, 12.95, 1.86), UP, [(.022, 0), (.022, .85), (.17, .85), (.17, .875), (0, .875)], 14, 'negro')
    # ---- trasera: traviesa, enganche, luz de cola y timoneria del freno en el centro
    P.box((-1.50, DTR-.03, .78), (1.50, DTR+.04, 1.60), 'negro', .006); enganche(P, DTR+.05, 1, .955); P.box((-.80, 12.6, .98), (.80, DTR-.05, 1.10), 'mate', 0); farol(P, (0, DTR+.20, 1.88), .09, 1, 'negro', .18)
    if d1: [P.lathe((x, DTR+.039, z), (0, 1, 0), [(.017, 0), (.012, .010), (0, .013)], 6, 'negro') for x in np.linspace(-1.42, 1.42, 24) for z in (.84, 1.52)]
    for s in (1, -1):
        for e in (1, -1): P.prism([(16.504+e*a, z) for a, z in ((-.06, 1.0), (.10, 1.0), (.16, .74), (.42, .66), (.44, .54), (.36, .50), (.10, .64), (-.06, .66))], 'x', s*.93, s*.97, 'gris'); P.lathe((s*.97, 16.504+e*.165, .585), (s, 0, 0), [(.075, 0), (.075, .05), (.045, .052), (.045, .058), (0, .06)], 14, 'rojo' if 0 else 'gris'); d2 and P.lathe((s*1.03, 16.504+e*.165, .585), (s, 0, 0), [(.048, 0), (.048, .004), (0, .005)], 12, 'rojo')
        if d2: P.lathe((s*.80, 16.30, .84), UP, [(.10, 0), (.12, .03), (.12, .16), (.10, .19), (0, .20)], 14, 'negro')
def bogie_ten(P):
    """bogie de chapa con las ballestas a la vista sobre las cajas de grasa. Origen en el pivote"""
    d1 = P.lv == 0; d2 = P.lv < 2; H = (TE[1]-TE[0])/2; bv = .006 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-H-.64, .52), (-H-.64, .76), (-H-.42, .96), (-.62, .96), (-.48, .88), (.48, .88), (.62, .96), (H+.42, .96), (H+.64, .76), (H+.64, .52), (H+.52, .46), (H+.22, .46), (H+.22, .84), (H-.22, .84), (H-.22, .46), (-H+.22, .46), (-H+.22, .84), (-H-.22, .84), (-H-.22, .46), (-H-.52, .46)], 'x', s*1.06, s*1.10, 'gris', bv)
        if d1: [P.lathe((s*1.10, y, z), X, [(.015, 0), (.011, .009), (0, .012)], 6, 'gris') for y, z in [(e*(H+a), z) for e in (-1, 1) for a in (.46, .57) for z in (.56, .66, .76)]+[(y, z) for y in (-.5, -.34, .34, .5) for z in (.52, .65, .78)]+[(y, .50) for y in (-.17, 0, .17)]]
        for y in (-H, H):
            P.prism([(y-.44, .96)]+[(y+.44*cos(a), .96+.31*sin(a)) for a in np.linspace(pi, 0, (10, 7, 4)[P.lv])][1:-1]+[(y+.44, .96)], 'x', s*1.045, s*1.065, 'gris'); P.box((s*1.10, y-.155, .38), (s*1.17, y+.155, .74), 'gris', bv); P.lathe((s*1.17, y, RTE), X, [(.12, 0), (.12, .06), (.105, .08), (.06, .092), (0, .095)] if d2 else [(.12, 0), (.10, .09)], 18, 'gris'); P.box((s*1.07, y-.30, .35), (s*1.16, y+.30, .405), 'gris', bv); P.lathe((s*1.14, y, .64), UP, [(.11, 0), (.11, .05), (.06, .10), (.06, .14)], 12, 'gris') if d2 else None
            ballesta(P, s, 1.10, y, 1.08, .40, 9 if d1 else 9, .021); P.box((s*1.09, y-.04, .76), (s*1.215, y+.04, 1.10), 'gris', bv)
            if d2:
                for e in (-1, 1): P.box((s*1.10, y+e*.43-.022, .86), (s*1.16, y+e*.43+.022, 1.16), 'gris', bv); P.cyl((s*1.14, y+e*.43, .52), (s*1.14, y+e*.43, .90), .020, 7, 'gris'); P.cyl((s*1.14, y+e*.43, .60), (s*1.14, y+e*.43, .70), .045, 10, 'gris'); P.prism([(y+e*.17, .42), (y+e*.25, .42), (y+e*.30, .50), (y+e*.30, .72), (y+e*.24, .80), (y+e*.17, .80)], 'x', s*1.10, s*1.125, 'gris'); d1 and [P.bolt((s*1.125, y+e*.235, z), X, .018, 'negro') for z in (.48, .56, .64, .72)]; d1 and [P.box((s*1.05, y+e*.27-.06, 1.12+.0*k), (s*1.12, y+e*.27+.06, 1.16), 'gris', .006) for k in (0,)]
                e = 1 if y < 0 else -1; P.box((s*.80, y+e*(RTE+.05), .36), (s*.92, y+e*(RTE+.115), .74), 'polvo', bv); P.viga((s*.98, y+e*(RTE+.12), .34), (s*.98, y+e*(RTE+.12), .90), .05, .02, X, 'gris')
        if d2: P.lathe((s*1.0, 0, .88), UP, [(.13, 0), (.13, .03), (.10, .035), (.10, .06), (.13, .065), (.13, .10), (0, .10)], 14, 'gris')
    for y in (-H-.56, 0, H+.56): P.box((-1.07, y-.08, .50), (1.07, y+.08, .80), 'bastidor', 0)
    P.cyl((0, 0, .7), (0, 0, .99), .22, 14, 'bastidor')

# ================= MONTAJE =================
REPOSO = math.radians(-25)                                              # giro de los ejes acoplados en el modelo parado, como en las fotos
def moviles_m(root, pieza, copia, vacio, lv):
    clips = []; b1 = pieza(bisel_del, 'Bogie_1', Matrix.Translation((0, 0, -RB))); b2 = pieza(bisel_tra, 'Bogie_2', Matrix.Translation((0, -DT, -RT))); b1.parent = b2.parent = root; b1.location = (0, -OM, RB); b2.location = (0, DT-OM, RT)
    e1 = pieza(con(eje_libre, RB), 'Eje_1'); m1 = pieza(eje_motor, 'Eje_2'); m3 = pieza(con(eje_motor, True), 'Eje_4'); m2, m4 = copia('Eje_3', m1), copia('Eje_5', m1); t1 = pieza(con(eje_libre, RT, 10, True), 'Eje_6'); V_ = r242f.VUELTA
    for e, b in ((e1, b1), (t1, b2)): e.parent = b; e.location = (0, 0, 0); clips.append((e, 'Ruedas_libres_avance', [(t, (0, 0, 0), a) for t, a in V_]))
    for e, d in zip((m1, m2, m3, m4), DM): e.parent = root; e.location = (0, d-OM, R); e.rotation_euler = (REPOSO, 0, 0); clips.append((e, 'Ruedas_avance', [(t, (0, d-OM, R), REPOSO+a) for t, a in V_]))
    for s, lado, fase in ((1, 'izq', -pi/2), (-1, 'der', 0)):
        Q = [mecanismo(REPOSO+fase+a) for _, a in V_]
        for n in PIEZAS if lv < 2 else ('Acople', 'Motriz', 'Cruceta'):
            o = pieza(lambda P: PIEZAS[n](P, s), f'{n}_{lado}'); o.parent = root; fr = [(t, (0, q[n][0][0]-OM, q[n][0][1]), q[n][1]) for (t, _), q in zip(V_, Q)]; o.location = fr[0][1]; o.rotation_euler = (fr[0][2], 0, 0); clips.append((o, 'Ruedas_avance', fr))
    r242f.enganches(root, vacio, TOPE-OM, ENG-OM); return clips
def moviles_t(root, pieza, copia, vacio, lv):
    clips = []; b1 = pieza(bogie_ten, 'Bogie_1', Matrix.Translation((0, 0, -RTE))); b2 = copia('Bogie_2', b1); e = pieza(con(eje_libre, RTE, 10, True), 'Eje_1'); E = [e]+[copia(f'Eje_{i}', e) for i in (2, 3, 4)]; H = (TE[1]-TE[0])/2
    for b, d in ((b1, (TE[0]+TE[1])/2), (b2, (TE[2]+TE[3])/2)): b.parent = root; b.location = (0, d-OT, RTE)
    for i, q in enumerate(E): q.parent = (b1, b2)[i//2]; y = (-H, H)[i % 2]; q.location = (0, y, 0); clips.append((q, 'Ruedas_avance', [(t, (0, y, 0), a) for t, a in r242f.VUELTA]))
    r242f.enganches(root, vacio, ENG-OT, TOPE_T-OT); return clips
def main(q=('Maquina', 'Tender')):
    m = {'Maquina': r242f.vehiculo('Renfe_141F_Maquina', OM, caja, (frente, lambda P, G: [costado(P, G, s) for s in (1, -1)], cabina, bajos), moviles_m), 'Tender': r242f.vehiculo('Renfe_141F_Tender', OT, caja_t, (tender,), moviles_t)}
    for n in q: r269.generar(f'Renfe_141F_{n}', '141F', SAL+'/', m[n])
if __name__ == '__main__': main(sys.argv[1:] or ('Maquina', 'Tender'))
