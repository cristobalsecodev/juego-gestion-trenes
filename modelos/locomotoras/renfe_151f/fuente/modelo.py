"""Renfe 151F-3101 «Santa Fe», locomotora de vapor 1-5-1 de tres cilindros, y su tender: geometria en tres niveles, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, delante hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X. Todo se dibuja en 'd', la distancia al eje delantero creciendo hacia atras.
Las bielas, topes, faroles, bogies del tender y el montaje son los de la 242F, con las cotas de esta maquina."""
import os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI)
import texturas as tex
sp_ = importlib.util.spec_from_file_location('r242', AQUI+'/../../renfe_242f/fuente/modelo.py'); m = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(m); assert m.tex is tex
from mathutils import Vector as V, Matrix; from mathutils.geometry import tessellate_polygon
P3, Casco, lamina, marco, rr, UVR, placa, farol, tope, enganche, malla, canal, ojo, llanta, radios, giro, hypot, UP = m.P3, m.Casco, m.lamina, m.marco, m.rr, m.UVR, m.placa, m.farol, m.tope, m.enganche, m.malla, m.canal, m.ojo, m.llanta, m.radios, m.giro, m.hypot, m.UP; sin, cos, pi = math.sin, math.cos, math.pi; F_ = V((0, -1, 0))
# ---- publicado: ruedas de 1,56 m, carrera de 750 mm, 7,20 m entre ejes acoplados extremos, 13,50 de empate y 22,20 con el tender
R, RB, RT, RTE, ALTO, MAN = .78, .45, .52, .50, 4.436, .375
# ---- medido en la foto lateral de fabrica (ver README)
DM = [3.20, 5.18, 6.94, 8.68, 10.40]; BT = 13.50; TE = (15.98, 17.78, 20.40, 22.20); DP = DM[2]          # ejes; el del medio es el que mueven los cilindros de fuera
TOPE, FIN, ENG, TOPE_T, DTR = -1.50, 14.77, 14.92, 24.15, 23.52          # tope delantero, trasera de la cabina, barra de enganche, tope y trasera del tender
OM, OT = (DM[0]+DM[-1])/2, sum(TE)/4; ZC, RC, RH, ZP, XP, XC, XT = 3.06, 1.03, 1.06, 1.79, 1.52, 1.47, 1.50
XCI, ZCI, BIE = 1.13, .86, 3.78; EXC = (.19, -.06); PCO = (4.86, 1.42); BCO = .42; TAC = .13; RAD = 2.0; ZPA, ZVA, ZBA, BUN = 1.51, 1.40, .55, .34; BEX = hypot(DP+.10-PCO[0], R-PCO[1]+BCO)
for k in 'R RB RTE ALTO MAN DM TE TOPE FIN ENG TOPE_T DTR OM OT ZC RC RH ZP XP XC XT XCI ZCI BIE EXC PCO BCO TAC ZPA ZVA ZBA BUN BEX'.split(): setattr(m, k, globals()[k])
def mecanismo(a):
    """posicion (d, z) y giro de cada pieza de un costado con la manivela girada 'a' desde abajo"""
    p = giro(a, (0, -MAN)); p = (DP+p[0], R+p[1]); c = p[0]-math.sqrt(BIE**2-(p[1]-ZCI)**2); e = giro(a, EXC); e = (DP+e[0], R+e[1])
    d = hypot(e[0]-PCO[0], e[1]-PCO[1]); b = math.atan2(e[1]-PCO[1], e[0]-PCO[0]); q = b-math.acos((BCO**2+d*d-BEX**2)/(2*BCO*d)); f = (PCO[0]+BCO*cos(q), PCO[1]+BCO*sin(q)); g = q+pi/2; t = giro(g, (0, -TAC)); t = (PCO[0]+t[0], PCO[1]+t[1]); L = ZPA-ZBA; ar = t[0]-math.sqrt(RAD**2-(t[1]-ZPA)**2)
    u = (c+.02, ZCI-.35); w = (u[0]-ar, u[1]-ZPA); d = hypot(*w); h = (L*L-BUN**2+d*d)/(2*d); j = math.sqrt(L*L-h*h); b = (ar+(w[0]*h+w[1]*j)/d, ZPA+(w[1]*h-w[0]*j)/d); k = math.atan2(b[0]-ar, ZPA-b[1]); val = ar+sin(k)*(ZPA-ZVA)
    return {'Acople': ((DM[0]+p[0]-DP, p[1]), 0), 'Motriz': ((c, ZCI), math.atan2(p[1]-ZCI, p[0]-c)), 'Cruceta': ((c, ZCI), 0), 'Excentrica': (f, math.atan2(e[1]-f[1], e[0]-f[0])), 'Corredera': (PCO, g), 'Radio': ((ar, ZPA), math.atan2(t[1]-ZPA, t[0]-ar)), 'Palanca': ((ar, ZPA), k), 'Bieleta': (b, math.atan2(u[1]-b[1], u[0]-b[0])), 'Vastago': ((val, ZVA), 0)}

# ================= CHAPA PINTADA =================
zt = lambda x: 4.24-.55*(min(abs(x), 1.5)/1.5)**2.6                     # techo de la cabina y del abrigo del tender
ALE, CF = 3.66, 12.69; VN = [(13.32, 14.03, 2.88, 3.55), (14.09, 14.62, 2.88, 3.55)]; VO = (1.13, 1.38, 2.95, 3.50)          # alero, frente de la cabina, ventanillas (d, z) y la de delante (x, z)
vent = lambda k, lv: rr((VN[k][0], VN[k][2]), (VN[k][1], VN[k][3]), .05 if lv < 2 else 0, (4, 2, 1)[lv]); ovalo = lambda lv: rr((VO[0], VO[2]), (VO[1], VO[3]), .12 if lv < 2 else .05, (5, 3, 1)[lv])
DEF = [(2.02, 3.41), (.16, 3.41), (-.60, 2.76), (-.66, 2.60), (-.70, 1.56), (.10, 2.24), (2.02, 2.24)]          # deflector
FAL = [(2.02, 2.24), (.12, 2.24), (-.80, 1.42), (-.80, 1.13), (-.60, 1.13), (.22, 1.80), (.85, 1.80), (.85, 1.62), (2.02, 1.62)]          # faldon bajo el deflector
def caja(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OM, 0)); n = (18, 10, 6)[lv]
    for s in (1, -1):
        g = lambda f, d: (V((s*RC*sin(f), d, ZC+RC*cos(f))), V((s*sin(f), 0, cos(f))), tex.uv_cal(d, RC*f))
        for a, b, f1 in ((2.35, 10.85, pi), (10.85, 12.72, pi/2)):
            k = round(n*f1/pi)
            for i in range(k): q = [g(f1*(i+e)/k, d) for e, d in ((0, a), (1, a), (1, b), (0, b))]; C.cara(*[[t[j] for t in q] for j in range(3)])
        q = [(s*RC, d, z) for d, z in ((10.85, ZC), (12.72, ZC), (12.72, 1.80), (10.85, 1.80))]; C.cara(q, [(s, 0, 0)]*4, [tex.uv_cal(d, RC*pi/2+ZC-z) for _, d, z in q])
        C.panel([(CF, 1.70), (FIN, 1.70), (FIN, ALE), (CF, ALE)], [vent(0, lv), vent(1, lv)], lambda d, z: (s*XC, d, z), (s, 0, 0), tex.uv_cab)
        zb = lambda x: ZC+math.sqrt(max(0, RC*RC-x*x))-.02; xs = [(0, .3, .55, .78, .92, RC), (0, .55, .92, RC), (0, .75, RC)][lv]; uv = lambda x, z: tex.uv_cab(13.2+x*.5, min(z, 3.6)); fr = lambda x, z: (s*x, CF, z)
        for a, b in zip(xs, xs[1:]): C.cara([fr(a, zb(a)), fr(b, zb(b)), fr(b, zt(b)), fr(a, zt(a))], [(0, -1, 0)]*4, [uv(a, zb(a)), uv(b, zb(b)), uv(b, zt(b)), uv(a, zt(a))])
        C.panel([(RC, 1.80), (XC, 1.80), (XC, ALE), (1.3, zt(1.3)), (RC, zt(RC))], [ovalo(lv)], fr, (0, -1, 0), uv)
    return malla(C, 'Caja')

# ================= DETALLES =================
def frente(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2
    # ---- caja de humos, anillo y puerta abombada
    P.lathe((0, 2.36, ZC), F_, [(RC+.005, 0), (RH-.004, .01), (RH, .03), (RH, 2.14), (1.085, 2.145), (1.085, 2.20), (1.07, 2.215), (.835, 2.217), (.82, 2.207), (.81, 2.22), (.805, 2.24), (.75, 2.29), (.62, 2.355), (.44, 2.415), (.22, 2.45), (0, 2.46)] if d2 else [(RH, 0), (RH, 2.17), (.82, 2.217), (.62, 2.355), (.30, 2.44), (0, 2.46)], (48, 32, 16)[lv], 'humo')
    if d1:
        for i in range(40): f = 2*pi*(i+.5)/40; P.bolt((.96*sin(f), .143, ZC+.96*cos(f)), F_, .013, 'humo'); P.lathe((RH*sin(f)*.999, 2.31, ZC+RH*cos(f)*.999), (sin(f), 0, cos(f)), [(.015, 0), (.011, .010), (0, .013)], 6, 'humo')
    if d2:
        for i in range(8): f = 2*pi*i/8; q = lambda r, y: (r*sin(f), y, ZC+r*cos(f)); P.viga(q(.91, .13), q(.755, .09), .045, .025, F_, 'rojo'); P.cyl(q(.86, .145), q(.86, .06), .016, 6, 'acero')
        for z in (ZC+.36, ZC-.36): P.viga((-.99, .125, z), (-.58, .02, z), .07, .022, F_, 'humo'); P.box((-1.0, .09, z-.07), (-.88, .14, z+.07), 'humo', .006)
        P.tube([(.60, .03, 3.18), (.60, -.03, 3.18), (.60, -.03, 2.98), (.60, .03, 2.98)], .012, 6, 'rojo', bend=.02)
    P.cyl((0, -.09, 3.08), (0, -.24, 3.08), .026, 10, 'acero'); k = (20, 12, 8)[lv]; P.tube([(.135*cos(2*pi*i/k), -.22, 3.08+.135*sin(2*pi*i/k)) for i in range(k+1)], .015, 7 if d1 else 5, 'rojo'); d2 and [P.viga((0, -.22, 3.08), (.13*cos(a), -.22, 3.08+.13*sin(a)), .026, .014, F_, 'rojo', 0) for a in np.arange(4)*pi/2+.4]; P.cyl((0, -.23, 3.05), (0, -.25, 2.88), .017, 7, 'rojo')
    # ---- faro alto, con su repisa y el numero a los lados
    P.lathe((0, .22, 4.09), F_, [(.12, 0), (.185, .06), (.19, .42), (.215, .425), (.215, .48), (.195, .49), (.18, .455), (.09, .39), (0, .37)] if d2 else [(.18, 0), (.20, .45), (0, .42)], 26, 'negro'); P.lathe((0, -.225, 4.09), F_, [(.178, 0), (.16, .014), (0, .03)], 22, '$faro'); P.box((-.24, -.20, 3.86), (.24, .20, 3.905), 'negro', .006 if d1 else 0); P.prism([(-.18, 3.87), (.16, 3.87), (.16, 3.62)], 'x', -.02, .02, 'negro')
    for s in (1, -1): P.box((s*.18, -.12, 4.0), (s*.225, .16, 4.18), 'negro', 0); placa(P, 'faro', (s*.226, .02, 4.09), (0, s, 0), UP, .25, .14, (s, 0, 0), .003)
    if d2: P.tube([(.06, -.12, 3.88), (.35, .02, 3.72), (.66, .06, 3.55), (.84, .12, 3.10), (.80, .12, 2.55), (.74, .02, 2.02)], .012, 5, 'negro', bend=.15)
    # ---- tubo de mano que rodea la caja de humos
    k = (24, 14, 8)[lv]; P.tube([(1.14*sin(f), .10, ZC+1.14*cos(f)) for f in np.linspace(-1.30, 1.30, k)], .018, 7 if d1 else 5, 'barra'); d2 and [P.cyl((1.0*sin(f), .16, ZC+1.0*cos(f)), (1.14*sin(f), .10, ZC+1.14*cos(f)), .014, 6, 'gris') for f in (-1.25, -.75, .75, 1.25)]
    # ---- chimenea baja y ovalada, con su base
    k = (10, 6, 3)[lv]; est = lambda w, l, z: [V((w*cos(f), 1.66+(l-w)*(1 if i <= k else -1)+w*sin(f), z)) for i, f in enumerate([pi*j/k for j in range(k+1)]+[pi+pi*j/k for j in range(k+1)])]
    P.loft([est(.44, .72, 3.92), est(.36, .62, 4.14), est(.32, .56, 4.20), est(.31, .54, 4.36), est(.34, .57, 4.40), est(.34, .57, ALTO), est(.28, .51, ALTO), est(.27, .50, 4.22)] if d2 else [est(.44, .72, 3.92), est(.32, .56, 4.20), est(.34, .57, ALTO), est(.28, .51, ALTO)], 'humo'); lamina(P, [p for p in est(.28, .51, 4.24 if d2 else ALTO)], 'mate', UP)
    # ---- calentador ACFI: un deposito a cada lado de la chimenea
    for s in (1, -1):
        P.lathe((s*.84, 2.05, 3.93), F_, [(0, 0), (.12, .01), (.18, .05), (.20, .11), (.20, 1.60), (.18, 1.66), (.12, 1.70), (0, 1.71)] if d2 else [(0, 0), (.20, .06), (.20, 1.65), (0, 1.71)], 20 if d2 else 9, 'humo')
        if d2: [P.lathe((s*.84, d, 3.93), F_, [(.203, 0), (.21, .005), (.21, .035), (.203, .04)], 20, 'humo', False) for d in (.62, 1.24, 1.86)]; P.box((s*1.0, .76, 3.83), (s*1.052, 1.24, 4.05), 'negro', 0); placa(P, 'faro', (s*1.053, 1.0, 3.94), (0, s, 0), UP, .42, .20, (s, 0, 0), .002); P.tube([(s*.96, .80, 4.05), (s*1.12, .74, 3.8), (s*1.12, .74, 3.44), (s*1.16, .74, 2.6)], .034, 8 if d1 else 5, 'tubo', bend=.10); P.tube([(s*.84, 2.0, 3.98), (s*.92, 2.35, 3.96), (s*1.10, 2.75, 3.55), (s*1.17, 3.05, 2.7), (s*1.25, 3.05, ZP)], .04, 8 if d1 else 5, 'tubo', bend=.15)
    P.lathe((.84, .66, 4.11), UP, [(.02, 0), (.02, .08), (.05, .10), (.055, .24), (.03, .26), (0, .27)], 10, 'laton') if d2 else None
    # ---- plataforma en rampa de chapa estriada, de la caja de humos a la traviesa
    T = .62; y0, z0, y1, z1 = .16, 2.13, -.82, 1.335
    def tira(x0, x1, a, b, za, zb):
        k = max(1, round(abs(x1-x0)/T)) if d2 else 1; h = min(1, hypot(b-a, zb-za)/T)
        for i in range(k): u, w = x0+(x1-x0)*i/k, x0+(x1-x0)*(i+1)/k; lamina(P, [(u, a, za), (w, a, za), (w, b, zb), (u, b, zb)], '#uv', (0, -.6, 1), [tex.uv_rect(tex.APR, *t) for t in ((0, 1), (1, 1), (1, 1-h), (0, 1-h))])
    ym, zm = (y0+y1)/2, (z0+z1)/2; [tira(-1.47, 1.47, *p) for p in ((y0, ym, z0, zm), (ym, y1, zm, z1))]; P.prism([(y0+.6, z0-.03), (y0, z0-.012), (y1, z1-.02), (y1, z1-.05), (y0, z0-.06), (y0+.6, z0-.06)], 'x', -1.46, 1.46, 'negro', 0); P.box((-1.47, .14, 2.10), (1.47, .75, 2.135), 'negro', 0); P.box((-.72, .40, 1.45), (.72, 2.2, 2.30), 'negro', 0)
    zr_ = lambda d: z1+(z0-z1)*(d-y1)/(y0-y1); n = V((0, -(z0-z1), y0-y1)).normalized()
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z))
        if d2: P.prism([(-.44, zr_(-.44)-.01), (-.22, zr_(-.22)-.01), (-.24, zr_(-.22)+.03), (-.44, zr_(-.44)+.17)], 'x', s*.40, s*.58, 'negro', .006 if d1 else 0); farol(P, (s*1.12, -.74, zr_(-.62)+.13), .085, -1, 'blanco', .14); P.box(S(1.07, -.66, zr_(-.62)-.02), S(1.17, -.58, zr_(-.62)+.10), 'negro', 0); P.box(S(.93, -.12, zr_(-.10)), S(1.02, -.05, zr_(-.10)+.11), 'rojo', .004 if d1 else 0)
        # ---- deflector plano con ribete y apoyos, y faldon con su canto rojo
        for e, k in ((0, s), (.022, -s)): lamina(P, [S(1.49-e, *p) for p in DEF], 'verde', (k, 0, 0)); lamina(P, [S(1.50-e, *p) for p in FAL], 'verde', (k, 0, 0))
        P.tube([S(1.48, *p) for p in DEF[:5]], .018, 7 if d1 else 4, 'rojo', bend=.05 if d1 else 0)
        P.loft([[S(x, a, b+e) for x, e in ((1.47, .01), (1.525, .01), (1.525, -.045), (1.47, -.045))] for a, b in ((2.02, 2.24), (.12, 2.24), (-.80, 1.42))], 'rojo')
        if d1: [P.lathe(S(1.501, *p), X, [(.013, 0), (.010, .008), (0, .010)], 6, 'verde') for p in [(a, 2.16) for a in np.arange(.2, 2.0, .12)]+[(-.72+.092*i, 1.42+.082*i) for i in range(10)]]
        if d2:
            for d in (.45, 1.75): P.viga(S(1.02, d, 3.25), S(1.47, d, 3.25), .03, .012, (0, 1, 0), 'negro')
            P.viga(S(1.45, -.35, 1.75), S(1.45, -.35, 2.92), .035, .014, (0, 1, 0), 'negro'); P.tube([S(1.52, -.58, 1.66), S(1.58, -.56, 1.70), S(1.58, -.50, 2.05), S(1.50, -.50, 2.10)], .013, 6, 'rojo', bend=.04)
        # ---- estribo, quitapiedras y tope
        P.box(S(1.36, -.80, .42), S(1.39, -.50, 1.0), 'negro', 0); P.box(S(1.22, -.82, .40), S(1.50, -.48, .43), 'negro', 0); P.viga(S(.76, -.72, .95), S(.76, -.66, .14), .14, .03, F_, 'negro'); tope(P, s*.975, TOPE, -1, 'negro')
    # ---- traviesa roja, remaches, letras y enganche
    P.box((-1.50, -.885, .90), (1.50, -.84, 1.335), 'rojo', .004 if d1 else 0); placa(P, 'frente1', (-.40, -.885, 1.10), (1, 0, 0), UP, .46, .18, F_, .002); placa(P, 'frente2', (.43, -.885, 1.10), (1, 0, 0), UP, .50, .18, F_, .002)
    if d1: [P.lathe((x, -.884, z), F_, [(.017, 0), (.013, .010), (0, .014)], 7, 'rojo') for x in np.linspace(-1.43, 1.43, 20) for z in (1.29, .945)]
    enganche(P, -.885, -1); P.box((-.60, -.85, .90), (.60, .5, 1.02), 'negro', 0)

def costado(P, G, s):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); B = lambda f, d, o=0.: V((s*(RC+o)*sin(f), d, ZC+(RC+o)*cos(f))); Nf = lambda f: V((s*sin(f), 0, cos(f)))
    # ---- plataforma con canto rojo; tramo bajo de la cabina
    P.box(S(.90, 2.0, ZP-.03), S(XP-.012, CF+.05, ZP), 'cubierta', 0); P.box(S(XP-.018, 2.02, ZP-.085), S(XP+.006, CF+.02, ZP+.008), 'rojo', .003 if d1 else 0); P.box(S(1.0, CF, 1.64), S(XC+.01, FIN+.05, 1.70), 'negro', 0); P.box(S(XC-.01, CF, 1.635), S(XC+.03, FIN+.05, 1.705), 'rojo', .003 if d1 else 0)
    if d1: [P.lathe(S(XP+.005, d, ZP-.04), X, [(.013, 0), (.010, .008), (0, .010)], 6, 'rojo') for d in np.arange(2.2, 12.6, .30)]
    if d2:
        for z, r_ in ((ZP-.13, .024), (ZP-.20, .018)): P.tube([S(1.46, 4.2, z), S(1.46, 12.3, z), S(1.44, 12.6, z-.12), S(1.40, 14.0, z-.14)], r_, 7 if d1 else 5, 'tubo', bend=.08)
        for d in (4.4, 6.1, 7.8, 9.5, 11.6): P.box(S(1.0, d-.02, ZP-.24), S(1.48, d+.02, ZP-.03), 'negro', 0)
    # ---- cilindro con su caja de valvulas forrada
    P.lathe(S(XCI, 2.12, ZCI), F_, [(.10, 0), (.12, .08), (.33, .10), (.385, .12), (.42, .15), (.42, 1.22), (.40, 1.26), (.34, 1.30), (.20, 1.325), (.20, 1.38), (.085, 1.40), (.075, 1.44), (.075, 2.05), (.06, 2.08), (0, 2.08)] if d2 else [(.12, 0), (.42, .13), (.42, 1.24), (.20, 1.32), (.075, 1.42), (.075, 2.08), (0, 2.08)], (36, 26, 14)[lv], 'cilindro')
    P.prism([(s*.80, 2.22), (s*1.495, 2.22), (s*1.495, 1.05), (s*1.44, .72), (s*.80, .60)], 'y', .88, 2.0, 'cilindro', .008 if d1 else 0)
    if d2:
        P.lathe(S(1.13, 2.02, ZVA), (0, 1, 0), [(.20, 0), (.20, .05), (.14, .07), (.07, .09), (.07, .20), (0, .20)], 20, 'cilindro'); P.box(S(1.494, 1.10, 1.28), S(1.505, 1.62, 1.66), 'negro', .003); [P.box(S(1.494, a-.006, .82), S(1.501, a+.006, 2.20), 'mate', 0) for a in (.98, 1.90)]
        for a in (1.05, 1.85): P.cyl(S(XCI, a, .47), S(XCI, a, .36), .025, 8, 'bronce'); P.tube([S(XCI, a, .40), S(XCI+.06, a-.10, .33), S(XCI+.10, a-.34, .30)], .014, 5, 'cobre', bend=.05)
        P.lathe(S(1.505, 1.36, 1.47), X, [(.10, 0), (.10, .02), (.06, .03), (0, .03)], 14, 'gris')
    if d1: [P.bolt(S(XCI+.36*cos(a), .86, ZCI+.36*sin(a)), F_, .015, 'cilindro') for a in np.arange(14)*2*pi/14]; [P.bolt(S(1.495, a, z), X, .012, 'cilindro') for a in (.92, 1.96) for z in np.arange(1.15, 2.2, .13)]
    # ---- pasamanos alto, tubo de arenas y conductos de la caldera
    P.tube([B(1.18, 12.65, .07), B(1.18, 4.0, .07), B(1.18, 2.4, .09), B(1.20, .30, .10)], .021, 8 if d1 else 5, 'barra', bend=.1)
    if d2:
        [P.cyl(B(1.18, d, -.01), B(1.18, d, .07), .014, 6, 'gris') for d in np.arange(3.0, 12.6, 1.6)]; P.tube([B(.98, 12.6, .05), B(.98, 8.3, .05), B(1.05, 8.15, .05), B(1.05, 7.9, .05), B(.98, 7.7, .05), B(.98, 2.4, .07)], .017, 6, 'tubo', bend=.1)
        P.tube([B(.62, 4.6, .03), B(1.0, 4.62, .06), B(1.42, 4.75, .06), B(1.55, 5.2, .06), B(1.55, 7.2, .06), S(1.10, 7.55, 2.75), S(1.16, 7.6, ZP)], .034, 8 if d1 else 5, 'tubo', bend=.15); P.tube([B(1.72, 2.4, .08), B(1.72, 6.3, .08), S(1.18, 6.6, 2.75), S(1.22, 6.65, 2.45)], .026, 7 if d1 else 5, 'tubo', bend=.1)
        P.tube([B(1.8, 2.4, .10), B(1.8, 5.6, .10), S(1.2, 5.8, 2.65), S(1.24, 5.85, 2.45)], .020, 6, 'tubo', bend=.1)
    n = (30, 18, 0)[lv]                                                 # flejes
    for d in tex.BAN if n else ():
        f1 = pi*.86 if d < 10.5 else pi/2; k = max(2, round(n*f1/pi)); q = [[B(f1*i/k, d+a, o) for a, o in (((-.022, 0), (-.022, .006), (.022, .006), (.022, 0)) if d1 else ((-.022, .006), (.022, .006)))] for i in range(k+1)]; P.loft(q, 'verde', close=False, caps=False, flip=s < 0); P.ab.add(P.npr-1)
    # ---- tapones de lavado y grifos de la caja de fuegos
    for f, d in ((.70, 11.2), (.70, 12.0), (1.32, 11.0), (1.32, 9.6)) if d2 else ():
        P.lathe(B(f, d), Nf(f), [(.085, 0), (.085, .014), (.04, .016), (.035, .03), (0, .03)], 14, 'gris'); [P.bolt(B(f, d, .012)+V((0, 1, 0))*.062*cos(a)+Nf(f+pi/2)*.062*sin(a), Nf(f), .010, 'acero') for a in np.arange(6)*pi/3] if d1 else None
    # ---- aparatos sobre la plataforma: engrasadores a la derecha; bomba de alimentacion y escalera a la izquierda
    if s < 0:
        for d in (5.35, 6.75) if d2 else ():
            P.box(S(1.14, d-.18, ZP), S(1.40, d+.18, 2.02), 'negro', .006); P.box(S(1.10, d-.24, 2.02), S(1.44, d+.24, 2.10), 'gris', .006); P.cyl(S(1.27, d-.20, 2.26), S(1.27, d+.20, 2.26), .12, 14, 'gris', bev=.02 if d1 else 0); P.box(S(1.14, d-.24, 2.38), S(1.40, d+.24, 2.44), 'gris', .006)
            for k in range(5 if d1 else 2): y = d-.18+k*(.36/(4 if d1 else 1)); P.cyl(S(1.44, y, 2.06), S(1.49, y, 2.06), .02, 8, 'laton'); P.tube([S(1.47, y, 2.06), S(1.49, y, 1.95), S(1.47, y, ZP)], .007, 4, 'cobre')
        P.box(S(1.12, 5.88, ZP), S(1.40, 6.22, 2.14), 'negro', .01 if d1 else 0); P.box(S(1.0, 5.1, 2.0), S(1.12, 7.0, 2.08), 'gris', 0)
    else:
        P.box(S(1.12, 5.6, ZP), S(1.40, 6.6, 2.0), 'negro', .01 if d1 else 0); P.cyl(S(1.27, 5.55, 2.22), S(1.27, 6.02, 2.22), .19, 18 if d2 else 8, 'gris', bev=.03 if d1 else 0); P.cyl(S(1.27, 6.18, 2.22), S(1.27, 6.66, 2.22), .16, 18 if d2 else 8, 'gris', bev=.03 if d1 else 0); P.box(S(1.20, 6.0, 2.14), S(1.34, 6.2, 2.30), 'acero', 0)
        if d2:
            for x in (0, .30): P.viga(S(1.42, 2.62+x, ZP), S(1.02, 2.50+x, 3.46), .035, .012, X, 'negro')
            for k in range(7): z = ZP+.22*(k+1); u = (z-ZP)/1.67; P.cyl(S(1.42-.40*u, 2.62-.12*u, z), S(1.42-.40*u, 2.92-.12*u, z), .011, 6, 'negro')
            P.tube([S(1.27, 6.62, 2.30), S(1.27, 6.95, 2.45), B(1.62, 7.4, .07), B(1.30, 7.6, .07)], .036, 8 if d1 else 5, 'tubo', bend=.15)
    P.box(S(1.20, 3.3, 2.60), S(1.222, 12.66, 2.68), 'barra' if s > 0 else 'tubo', 0)
    if d2: [P.box(S(.98, d-.02, 2.61), S(1.21, d+.02, 2.67), 'negro', 0) for d in np.arange(3.35, 12.6, 1.85)]; P.box(S(1.20, 3.28, ZP), S(1.235, 3.34, 2.70), 'negro', 0)
    if d2:                                                              # valvula de seguridad, silbato y grifos altos
        for d, f in ((8.95, .52), (3.0, .18)): P.lathe(B(f, d, 0), Nf(f), [(.07, 0), (.07, .05), (.05, .06), (.05, .17), (.03, .19), (0, .20)], 12, 'bronce')
        P.tube([B(.30, 5.95, .10), B(.75, 5.98, .06), B(1.25, 5.7, .07), B(1.62, 5.3, .10), S(1.22, 4.9, 2.0), S(1.24, 4.85, ZP)], .015, 5, 'tubo', bend=.15); P.tube([B(.30, 6.4, .10), B(.80, 6.4, .06), B(1.30, 6.9, .07), S(1.20, 7.4, 2.3), S(1.24, 7.45, ZP)], .015, 5, 'tubo', bend=.15)

def cabina(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; xs = np.linspace(-1.5, 1.5, (17, 11, 7)[lv]); TR = 14.86
    for a, b in zip(xs, xs[1:]):
        for o, up in ((0, 1), (-.03, -1)): lamina(P, [(a, CF-.05, zt(a)+o), (b, CF-.05, zt(b)+o), (b, TR, zt(b)+o), (a, TR, zt(a)+o)], 'techo' if up > 0 else 'interior', (0, 0, up))
        for d, e in ((TR, 1), (CF-.05, -1)): lamina(P, [(a, d, zt(a)), (b, d, zt(b)), (b, d, zt(b)-.05), (a, d, zt(a)-.05)], 'negro', (0, e, 0))
        lamina(P, [(a, TR-.02, zt(a)-.05), (b, TR-.02, zt(b)-.05), (b, TR-.02, zt(b)), (a, TR-.02, zt(a))], 'negro', (0, -1, 0)) if d2 else None
    if d2: P.box((-.42, 13.3, 4.21), (.42, 13.95, 4.265), 'techo', .006)
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); f = lambda a, b, o=0.: S(XC+o, a, b); g = lambda a, b, o=0.: S(a, CF-o, b); P.box(S(XC-.02, CF-.05, ALE-.01), S(1.515, TR, 3.705), 'verdeo', .004 if d1 else 0)
        for k in (0, 1): q = vent(k, lv); d2 and marco(P, q, f, -.004, .028, -.03, .012, 'verdeo'); lamina(G, [S(XC-(.018 if d2 else 0), *p) for p in q], '$cristal', X)
        q = ovalo(lv); d2 and marco(P, q, g, -.004, .024, -.03, .014, 'laton'); lamina(G, [g(*p, -.015) for p in q], '$cristal', F_)
        P.box(S(XC, 13.10, 2.775), S(XC+.035, 14.70, 2.81), 'negro', .004 if d1 else 0); placa(P, 'num', (s*XC, 13.70, 2.42), (0, s, 0), UP, .60, .20, X, .014); placa(P, 'oval', (s*XC, 13.70, 2.66), (0, s, 0), UP, .30, .19, X, .012, m.ovalada(lv)) if 0 else None; placa(P, 'rombo', (s*XC, 13.70-s*.45*0-.62, 2.06), (0, s, 0), UP, .20, .27, X, .003, m.ROMB); placa(P, 'datos', (s*XC, 13.75, 2.06), (0, s, 0), UP, .60, .21, X, .003)
        # ---- interior: forro, asiento, estribos e inyector
        hue = [vent(0, lv), vent(1, lv)]; ext = [(CF+.02, 1.72), (FIN, 1.72), (FIN, ALE-.02), (CF+.02, ALE-.02)]; pts = ext+[p for h in hue for p in h]; [lamina(P, [S(XC-.022, *pts[i]) for i in t], 'interior', -X) for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in [ext]+hue])]
        ext = [(0, 3.9), (.6, 3.8), (RC, 3.0), (RC, 1.8), (XC-.01, 1.8), (XC-.01, ALE), (1.3, zt(1.3)-.04), (.7, zt(.7)-.04), (0, zt(0)-.04)]; pts = ext+q; [lamina(P, [S(pts[i][0], CF+.02, pts[i][1]) for i in t], 'interior', (0, 1, 0)) for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in (ext, q)])]
        if d2: P.cyl(S(1.10, 14.0, 1.70), S(1.10, 14.0, 2.28), .025, 8, 'negro'); P.cyl(S(1.10, 14.0, 2.28), S(1.10, 14.0, 2.33), .18, 16, 'cuero', bev=.01); P.tube([S(XC, FIN-.05, 1.85), S(XC+.05, FIN-.05, 1.88), S(XC+.05, FIN-.05, 2.85), S(XC, FIN-.05, 2.88)], .016, 7, 'barra', bend=.03)
        for z in (.50, 1.0, 1.45) if d2 else (.50, 1.0): P.box(S(1.22, 14.42, z-.012), S(1.55, 14.72, z+.012), 'gris', 0)
        for d in (14.46, 14.68): P.viga(S(1.40, d, 1.66), S(1.40, d, .50), .03, .012, X, 'negro')
        if d2: P.cyl(S(1.30, 13.75, 1.32), S(1.30, 14.30, 1.32), .06, 12, 'bronce', bev=.01 if d1 else 0); P.lathe(S(1.30, 13.92, 1.32), UP, [(.05, 0), (.05, .12), (.02, .13), (.02, .24), (0, .24)], 10, 'bronce'); P.tube([S(1.30, 14.28, 1.32), S(1.34, 14.42, 1.15), S(1.30, 14.55, .75), S(1.20, 14.9, .62)], .038, 8 if d1 else 5, 'tubo', bend=.12); P.tube([S(1.30, 13.78, 1.32), S(1.30, 13.3, 1.36), S(1.34, 12.9, 1.55)], .03, 7 if d1 else 5, 'tubo', bend=.1)
    P.loft([[V((x, d, z)) for x, z in [(-.94, 1.72), (-.94, 3.05)]+[(.94*cos(a), 3.05+.94*sin(a)) for a in np.linspace(pi, 0, (12, 8, 5)[lv])][1:-1]+[(.94, 3.05), (.94, 1.72)]] for d in (12.70, 13.05)], 'interior'); lamina(P, [(x, 13.054, z) for x, z in ((.90, 1.74), (-.90, 1.74), (-.90, 3.54), (.90, 3.54))], '#uv', (0, 1, 0), [tex.uv_rect(tex.HOG, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))]); P.box((-1.46, CF, 1.66), (1.46, FIN+.05, 1.72), 'negro', 0)
    if d2: P.tube([(.10, 13.06, 3.40), (.10, 13.20, 3.40), (-.12, 13.22, 3.0)], .018, 7, 'rojo', bend=.03)

def bajos(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2
    # ---- domos bajos en fila: valvulas, arena y toma de vapor
    for d, l, w, z in ((8.93, .60, .52, 4.25), (7.64, .42, .42, 4.21), (6.15, .86, .56, 4.29), (4.64, .42, .44, 4.26), (2.92, .34, .34, 4.25)):
        k = (12, 8, 4)[lv]; an = lambda e, f: [V((w*e*cos(t), d+l*e*sin(t), f)) for t in np.arange(2*k)*pi/k]; P.loft([an(1.12, 3.86), an(1.03, 4.10), an(1.0, z-.05), an(.95, z-.015), an(.80, z), an(.3, z+.004)] if d2 else [an(1.06, 3.9), an(1.0, z-.04), an(.85, z)], 'humo')
        if d1: [P.bolt(q, UP, .012, 'humo') for q in an(.88, z-.008)[::2]]
    if d2: P.tube([(-.10, 6.05, 4.29), (-.10, 6.05, 4.36), (.10, 6.05, 4.36), (.10, 6.05, 4.29)], .012, 5, 'negro', bend=.02); [P.lathe((x, 2.92, 4.24), UP, [(.05, 0), (.05, .05), (.03, .07), (.03, .12), (0, .13)], 10, 'bronce') for x in (-.12, .12)]
    # ---- largueros, bajo de la caja de fuegos, frenos y areneros
    P.box((-1.0, .2, 1.60), (1.0, 12.6, 1.66), 'mate', 0); P.box((-.52, 2.2, 1.62), (.52, 11.0, 2.20), 'mate', 0)
    for s in (1, -1): P.cyl((s*.70, 3.0, 1.90), (s*.70, 5.0, 1.90), .19, 16 if d2 else 7, 'negro', bev=.04 if d1 else 0); P.cyl((s*.70, 7.4, 1.90), (s*.70, 10.2, 1.90), .19, 16 if d2 else 7, 'negro', bev=.04 if d1 else 0)          # depositos de aire
    for s in (1, -1):
        S = lambda x, d, z: V((s*x, d, z)); X = (s, 0, 0); P.prism([(-.84, .90), (-.84, 1.30), (.60, 1.60), (10.9, 1.60), (11.3, 1.34), (14.55, 1.34), (14.55, .96), (11.9, .94), (11.2, .52), (2.4, .52), (1.6, .82), (.6, .95)], 'x', s*.55, s*.62, 'bastidor')
        P.prism([(10.95, 1.60), (12.72, 1.60), (12.72, 1.10), (12.0, .92), (10.95, 1.05)], 'x', s*.62, s*1.16, 'bastidor', .01 if d1 else 0); P.prism([(12.75, 1.62), (14.5, 1.62), (14.5, 1.20), (14.1, 1.12), (12.75, 1.12)], 'x', s*1.10, s*1.18, 'bastidor')
        if d2:
            for d in DM: P.box(S(.62, d-.20, .55), S(.68, d+.20, 1.05), 'gris', .006)
            for a, b in zip(DM, DM[1:]): [P.box(S(.64, a+.28, 1.34+.02*k), S(.72, b-.28, 1.356+.02*k), 'bastidor', 0) for k in ((0, 1, 2, 3) if d1 else (0,))]
            for i, d in enumerate(DM):                                  # zapata y tubo del arenero
                y = d-R-.04; P.prism([(y+.015, .58), (y+.045, .68), (y+.045, .88), (y+.01, 1.0), (y-.03, .98), (y-.03, .60)], 'x', s*.76, s*.88, 'polvo'); P.viga(S(.95, y-.01, 1.50), S(.95, y-.01, .46), .05, .022, X, 'gris'); P.cyl(S(.70, y-.01, .46), S(.97, y-.01, .46), .022, 8, 'gris')
                P.tube([S(1.0, d+.34, ZP-.04), S(.97, d+R*.98, 1.25), S(.95, d+R*1.02, .5), S(.84, d+R*.72, .08)], .016, 5, 'acero', bend=.12) if i in (1, 2, 3) else None
            P.cyl(S(.80, 2.6, .38), S(.80, 10.6, .38), .018, 6, 'gris')
        # ---- soporte de guias, guias de la cruceta y de la corredera
        P.prism([(s*.60, ZP-.04), (s*1.44, ZP-.04), (s*1.44, .46), (s*1.36, .38), (s*1.02, .38), (s*1.02, .50), (s*1.28, .50), (s*1.34, .57), (s*1.34, 1.14), (s*.60, 1.14)], 'y', 3.93, 3.97, 'negro')
        for z in (ZCI+.215, ZCI-.285): P.box(S(XCI-.055, 2.02, z-.033), S(XCI+.055, 3.94, z+.033), 'biela', .004 if d1 else 0)
        P.prism([(3.96, 1.72), (4.70, 1.62), (5.0, 1.58), (5.0, 1.30), (4.75, 1.26), (3.96, 1.16)], 'x', s*1.30, s*1.335, 'gris'); P.cyl(S(1.19, *PCO), S(1.36, *PCO), .045, 12, 'acero'); P.lathe(S(1.335, *PCO), X, [(.075, 0), (.075, .03), (0, .03)], 12, 'rojo') if d2 else None
        P.box(S(1.17, 3.38, ZVA-.06), S(1.35, 3.50, ZVA+.05), 'gris', 0); P.box(S(1.20, 3.42, ZVA+.04), S(1.32, 3.48, ZP-.05), 'gris', 0)
    for d in (1.5, 4.19, 6.06, 7.81, 9.54, 11.4, 14.2): P.box((-.56, d-.05, .60 if 3 < d < 11 else .92), (.56, d+.05, 1.26), 'bastidor', 0)
    P.lathe((0, 3.2, 1.06), F_, [(.10, 0), (.12, .06), (.38, .08), (.42, .12), (.42, 1.20), (.36, 1.26), (0, 1.27)] if d2 else [(.12, 0), (.42, .1), (.42, 1.2), (0, 1.27)], 26 if d2 else 8, 'cilindro')          # cilindro interior, que mueve el segundo eje
    P.box((-1.38, 14.42, 1.02), (1.38, 14.58, 1.64), 'negro', .01 if d1 else 0); P.box((-.05, 14.5, 1.0), (.05, ENG, 1.08), 'gris', 0); P.box((-1.20, 14.66, 1.70), (1.20, 15.10, 1.72), 'gris', 0)

# ================= RUEDAS Y BIELAS =================
def eje_motor(P, tipo=0):
    """rueda acoplada de 14 radios; tipo 1, la motriz, con manivela larga y contramanivela"""
    for s, f in ((-1, 0), (1, pi/2)):                                   # la derecha lleva la manivela abajo; la izquierda va calada a 90 grados
        q = lambda x, p: V((s*x, *giro(f, p))); X = (s, 0, 0); llanta(P, s, R, R-.13); radios(P, s, 14, .16, R-.12, .040, .028)
        P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in (((0, .76), (.19, .76), (.205, .80), (.195, .93), (.16, .955), (0, .955)) if P.lv == 0 else ((.205, .79), (.195, .93), (.16, .955), (0, .955)) if P.lv == 1 else ((.20, .80), (.17, .955), (0, .955)))], 22, 'rueda'); P.lathe((s*.955, 0, 0), X, [(.105, 0), (.102, .008), (0, .010)], 16, 'rojo')
        if P.lv < 2: P.cyl(q(.80, (0, -MAN)), q(.965, (0, -MAN)), .125, 16, 'rueda')
        P.prism([giro(f, p) for p in ((-.15, 0), (-.11, -MAN), (.11, -MAN), (.15, 0))], 'x', s*.805, s*.945, 'rueda'); P.lv < 2 and P.cyl(q(.95, (0, -MAN)), q(1.185 if tipo else 1.075, (0, -MAN)), .07 if tipo else .055, 12, 'pulido')
        h, r_ = .26 if tipo else .42, R-.125; a = math.acos(h/r_); k = (12, 8, 4)[P.lv]; P.prism([giro(f, (r_*sin(-a+2*a*i/k), r_*cos(-a+2*a*i/k))) for i in range(k+1)], 'x', s*.80, s*.895, 'rueda', .006 if P.lv == 0 else 0)
        if tipo: c = [giro(f, (0, -MAN)), giro(f, EXC)]; P.viga((s*1.215, *c[0]), (s*1.215, *c[1]), .10, .05, X, 'biela', .008 if P.lv == 0 else 0); P.cyl((s*1.18, *c[0]), (s*1.245, *c[0]), .085, 14, 'biela'); P.cyl((s*1.185, *c[1]), (s*1.32, *c[1]), .045, 12, 'pulido')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .11, 14, 'polvo')
def acople(P, s):
    D = [d-DM[0] for d in DM]; x0, x1 = .985, 1.055
    for i, d in enumerate(D):
        P.box((s*x0, d-.12, -.10), (s*(x1+.012), d+.12, .10), 'bronce', .012 if P.lv == 0 else 0); P.lathe((s*(x1+.012), d, 0), (s, 0, 0), [(.075, 0), (.07, .014), (.035, .018), (0, .018)], 16, 'acero') if i != 2 else None
        if P.lv < 2: P.box((s*(x0+.01), d-.035, .10), (s*x1, d+.035, .165), 'bronce', 0)
    for a, b in zip(D, D[1:]): canal(P, s, a+.115, b-.115, .058, .058, x0+.005, x1)
    if P.lv < 2: [P.cyl((s*(x0-.004), d, 0), (s*(x1+.018), d, 0), .05, 12, 'biela') for d in (D[1]+.24, D[2]-.24, D[2]+.24, D[3]+.24)]
def cruceta(P, s): m.cruceta(P, s); P.cyl((s*XCI, -1.0, 0), (s*XCI, -1.55, 0), .05, 14 if P.lv < 2 else 6, 'pulido')
def radio(P, s): P.viga((s*1.155, 0, 0), (s*1.155, RAD, 0), .07, .035, (s, 0, 0), 'biela', .005 if P.lv == 0 else 0); ojo(P, s, 0, 0, .05, 1.13, 1.235); ojo(P, s, RAD, 0, .055, 1.13, 1.20)
def corredera(P, s): m.corredera(P, s)
PIEZAS = {**m.PIEZAS, 'Acople': acople, 'Cruceta': cruceta, 'Radio': radio}
def bogie_del(P):
    """bogie Krauss: el eje libre y el brazo que lo une al primer acoplado. Origen en el eje"""
    d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        P.prism([(-.55, .38), (-.55, .62), (.60, .62), (1.9, .56), (1.9, .44), (.60, .36)], 'x', s*.56, s*.62, 'bastidor', .006 if d1 else 0); P.box((s*.62, -.15, .30), (s*.70, .15, .64), 'gris', .006 if d1 else 0)
        if d2: [P.box((s*.63, -(.50-.07*k), .74-.022*k), (s*.71, .50-.07*k, .758-.022*k), 'gris', 0) for k in range(6 if d1 else 2)]
    P.prism([(-.10, .42), (.7, .42), (2.1, .46), (2.1, .58), (.7, .60), (-.10, .60)], 'x', -.30, .30, 'bastidor'); P.box((-.60, .30, .40), (.60, .46, .60), 'bastidor', 0); P.box((-.60, -.54, .42), (.60, -.44, .60), 'bastidor', 0); P.cyl((-.46, .62, .72), (.46, .62, .72), .14, 14, 'gris'); P.cyl((0, .9, .55), (0, .9, .88), .16, 14, 'bastidor')
def bogie_tra(P):
    """bisel trasero, con el bastidor por fuera de las ruedas. Origen en el eje"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .008 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-1.75, .52), (-1.75, .80), (-.42, 1.02), (.75, 1.02), (.75, .78), (.32, .74), (.27, .34), (.17, .34), (.17, .74), (-.17, .74), (-.17, .34), (-.27, .34), (-.32, .72)], 'x', s*1.10, s*1.17, 'bastidor', bv); P.box((s*1.08, -.165, .34), (s*1.22, .165, .72), 'negro', bv); P.lathe((s*1.22, 0, RT), X, [(.14, 0), (.14, .05), (.12, .075), (.07, .10), (0, .105)] if d2 else [(.14, 0), (.10, .09)], 18, 'gris'); d1 and [P.bolt((s*1.30, .105*cos(a), RT+.105*sin(a)), X, .013, 'gris') for a in np.arange(6)*pi/3]
        if d2: [P.box((s*1.18, -(.58-.07*k), 1.16-.03*k), (s*1.27, .58-.07*k, 1.185-.03*k), 'gris', 0) for k in range(7 if d1 else 2)]; P.box((s*1.17, -.05, .72), (s*1.28, .05, 1.20), 'gris', bv); [P.cyl((s*1.225, e*.56, .92), (s*1.225, e*.56, 1.24), .018, 8, 'gris') for e in (-1, 1)]
    P.box((-1.12, .55, .55), (1.12, .72, .95), 'bastidor', 0); P.prism([(-1.75, .60), (-1.70, .78), (.60, .82), (.60, .62)], 'x', -.30, .30, 'bastidor'); P.box((-1.12, -1.75, .60), (1.12, -1.62, .80), 'bastidor', 0); P.cyl((0, -1.6, .55), (0, -1.6, .95), .14, 12, 'bastidor')

# ================= TENDER =================
CUR = [(15.22, 1.86), (15.22, 3.66), (16.24, 3.66), (16.24, 3.60), (21.22, 3.60), (21.32, 3.56), (21.88, 2.94), (22.05, 2.86), (22.35, 2.80), (22.40, 2.72), (DTR, 2.72), (DTR, 1.62), (16.42, 1.62), (16.30, 1.68), (16.22, 1.80), (16.10, 1.86)]
HAB = (15.10, 15.42, 2.90, 3.50)                                        # escotadura del abrigo, al lado de la puerta
def caja_t(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OT, 0)); q = [(15.22, 1.86), (15.42, 1.86), (15.42, 1.86)]
    e = [(15.22, 1.86), (15.22, 2.88), (15.40, 2.88), (15.47, 2.95), (15.47, 3.44), (15.40, 3.51), (15.22, 3.51)] if lv < 2 else [(15.22, 1.86), (15.22, 2.88), (15.47, 2.90), (15.47, 3.50), (15.22, 3.51)]; pf = e+CUR[1:]
    for s in (1, -1): C.panel(pf, [], lambda d, z: (s*XT, d, z), (s, 0, 0), tex.uv_ten)
    C.panel([(-XT, 1.62), (XT, 1.62), (XT, 2.72), (-XT, 2.72)], [], lambda a, z: (a, DTR, z), (0, 1, 0), lambda a, z: tex.uv_ten(20.0+a, z)); return malla(C, 'Caja')
def tender(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; xs = np.linspace(-1.5, 1.5, (17, 11, 7)[lv])
    # ---- abrigo delantero: techo como el de la cabina, redondeado por detras
    pt = lambda x, d: zt(x)-(.0 if d < 15.95 else .52*(1-math.sqrt(max(0, 1-((d-15.95)/.29)**2)))*(1 if abs(x) < 1.49 else .1)); ds = [14.92, 15.95, 16.05, 16.14, 16.21, 16.24] if d2 else [14.92, 15.95, 16.24]
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(ds, ds[1:]): lamina(P, [(a, c, max(pt(a, c), 3.66)), (b, c, max(pt(b, c), 3.66)), (b, d, max(pt(b, d), 3.66)), (a, d, max(pt(a, d), 3.66))], 'techo', (0, .3 if c > 15.9 else 0, 1))
        lamina(P, [(a, 14.92, zt(a)-.03), (b, 14.92, zt(b)-.03), (b, 16.0, zt(b)-.03), (a, 16.0, zt(a)-.03)], 'interior', (0, 0, -1)); lamina(P, [(a, 14.92, zt(a)), (b, 14.92, zt(b)), (b, 14.92, zt(b)-.05), (a, 14.92, zt(a)-.05)], 'negro', (0, -1, 0))
    P.box((-XT+.02, 16.16, 1.80), (XT-.02, 16.24, 3.66), 'negro', 0); lamina(P, [(-XT+.02, 16.155, 1.86), (XT-.02, 16.155, 1.86), (XT-.02, 16.155, 3.70), (-XT+.02, 16.155, 3.70)], 'interior', (0, -1, 0)); P.box((-.55, 16.10, 1.86), (.55, 16.16, 3.0), 'negro', .01 if d1 else 0); P.box((-XT+.03, 15.22, 1.80), (XT-.03, 16.2, 1.86), 'cubierta', 0)
    # ---- carbon, cubierta del agua y su boca, y cajon de herramientas
    rng = np.random.default_rng(151); nx, ny = ((14, 40), (8, 20), (4, 8))[lv]; X_ = np.linspace(-XT+.03, XT-.03, nx+1); D_ = np.linspace(16.25, 21.95, ny+1)
    ze = lambda x, d: 3.50+.36*(1-(x/1.5)**2)*(1-((d-18.6)/3.2)**2)-(max(0, d-21.1)*1.05 if d > 21.1 else 0)-.06; Zc = np.array([[max(2.74, ze(x, d)+(rng.normal(0, .035) if 0 < i < nx and 0 < j < ny else -.02)) for j, d in enumerate(D_)] for i, x in enumerate(X_)])
    for i in range(nx):
        for j in range(ny): u = (i % 4)/4; w = (j % 5)/5; lamina(P, [(X_[i], D_[j], Zc[i, j]), (X_[i+1], D_[j], Zc[i+1, j]), (X_[i+1], D_[j+1], Zc[i+1, j+1]), (X_[i], D_[j+1], Zc[i, j+1])], '#uv', UP, [tex.uv_rect(tex.CARB, u+a*.25, w+b*.2) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
    if d1:
        for _ in range(330): x, d = rng.uniform(-1.35, 1.35), rng.uniform(16.4, 21.0); r_ = rng.uniform(.025, .065); c = V((x, d, ze(x, d)+.01)); M = Matrix.Rotation(rng.uniform(0, 3), 3, 'Z') @ Matrix.Rotation(rng.uniform(0, 3), 3, 'X'); P.loft([[c+M @ V((a*r_, b*r_*1.2, e*r_*.7)) for a, b in ((-1, -.7), (.8, -1), (1, .8), (-.6, 1))] for e in (-1, 1)], 'mate')
    P.box((-XT+.01, 21.9, 2.68), (XT-.01, DTR-.01, 2.71), 'negro', 0); P.lathe((0, 22.78, 2.70), UP, [(.34, 0), (.34, .16), (.37, .165), (.37, .19), (.10, .235), (0, .24)], 24 if d2 else 10, 'visera'); P.box((-1.38, 22.15, 2.70), (-.55, 22.60, 3.0), 'visera', .01 if d1 else 0)
    if d2: P.box((-.05, 22.42, 2.86), (.05, 23.16, 2.90), 'visera', 0); [P.box((x-.02, 22.40, 2.70), (x+.02, 22.44, 2.90), 'visera', 0) for x in (-.03, .03)]
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); lamina(P, [S(XT-.02, *p) for p in [(15.22, 1.86), (15.22, 2.88), (15.40, 2.88), (15.47, 2.95), (15.47, 3.44), (15.40, 3.51), (15.22, 3.51), (15.22, 3.66), (16.2, 3.66), (16.2, 1.86)]], 'interior', -X); lamina(P, [S(XT-.012, *p) for p in ((16.2, 2.9), (16.2, 3.60), (21.22, 3.60), (21.88, 2.94), (22.40, 2.72), (16.2, 2.72))], 'mate', -X)
        P.tube([S(XT-.004, *p) for p in CUR[3:11]], .014, 6 if d1 else 4, 'verdeo'); P.box(S(XT-.02, 14.92, 3.655), S(1.515, 16.24, 3.70), 'verdeo', 0)
        placa(P, 'num', (s*XT, 19.12, 2.86), (0, s, 0), UP, .60, .20, X, .014); placa(P, 'oval', (s*XT, 19.12, 2.42), (0, s, 0), UP, .34, .22, X, .014, m.ovalada(lv))
        # ---- filete rojo, faldon hundido, bastidor y estribos
        b = [(DTR, 1.59), (16.44, 1.59), (16.32, 1.62), (16.22, 1.74), (16.08, 1.83), (15.22, 1.83)]; P.loft([[S(x, a, z+e) for x, e in ((XT-.01, -.03), (XT+.03, -.03), (XT+.03, .03), (XT-.01, .03))] for a, z in b], 'rojo'); P.box(S(1.0, 16.4, 1.12), S(1.34, DTR-.05, 1.60), 'bastidor', 0); P.box(S(1.30, 15.5, .98), S(1.40, DTR-.03, 1.16), 'bastidor', 0)
        P.prism([(15.18, 1.83), (16.05, 1.83), (16.25, 1.60), (16.25, 1.42), (15.18, 1.42)], 'x', s*1.38, s*1.47, 'verde')
        for z in (.50, 1.0, 1.42) if d2 else (.5,): P.box(S(1.22, 15.22, z-.012), S(1.55, 15.52, z+.012), 'gris', 0); P.box(S(1.12, DTR+.02, z-.012), S(1.48, DTR+.26, z+.012), 'gris', 0)
        for d in (15.26, 15.48, DTR+.05): P.viga(S(1.38, d, 1.70 if d < 20 else 1.5), S(1.38, d, .50), .03, .012, X, 'negro')
        if d2:
            P.tube([S(1.50, 15.25, 1.95), S(1.56, 15.25, 1.98), S(1.56, 15.25, 2.80), S(1.50, 15.25, 2.84)], .015, 6, 'barra', bend=.03); P.tube([S(1.47, DTR+.02, 1.70), S(1.50, DTR+.09, 1.72), S(1.50, DTR+.09, 2.60), S(1.44, DTR, 2.64)], .014, 6, 'barra', bend=.05)
            [P.viga(S(1.35, d, 1.58), S(1.05, d, 1.14), .05, .02, (0, 1, 0), 'bastidor', 0) for d in np.arange(16.9, 23.2, .9)]
            for z in (1.95, 2.25, 2.55): P.tube([S(1.12, DTR, z), S(1.12, DTR+.07, z), S(1.38, DTR+.07, z), S(1.38, DTR, z)], .011, 5, 'negro', bend=.02)
        tope(P, s*.975, TOPE_T, 1, 'negro'); farol(P, (s*1.02, DTR+.20, 2.42), .10, 1, 'blanco', .18)
    # ---- trasera, frente y bastidor
    P.box((-1.48, DTR-.10, .84), (1.48, DTR+.02, 1.42), 'rojo', .006 if d1 else 0); P.box((-1.30, DTR-.5, 1.36), (1.30, DTR-.04, 1.64), 'negro', 0); enganche(P, DTR+.02, 1); d1 and [P.lathe((x, DTR+.019, z), (0, 1, 0), [(.016, 0), (.012, .010), (0, .013)], 6, 'rojo') for x in np.linspace(-1.42, 1.42, 21) for z in (.90, 1.36)]; placa(P, 'tanque', (0, DTR, 2.1), (-1, 0, 0), UP, .62, .20, (0, 1, 0), .003)
    P.box((-1.38, 15.2, 1.0), (1.38, 15.32, 1.80), 'negro', 0); P.box((-.05, ENG, 1.0), (.05, 15.3, 1.08), 'gris', 0); P.box((-.62, 15.3, .98), (.62, DTR-.05, 1.16), 'mate', 0); P.box((-1.0, 18.55, .56), (1.0, 19.6, 1.10), 'bastidor', .01 if d1 else 0)

# ================= MONTAJE =================
def moviles_m(root, pieza, copia, vacio, lv):
    clips = []; T = lambda r: Matrix.Translation((0, 0, -r)); b1, b2 = pieza(bogie_del, 'Bogie_1', T(RB)), pieza(bogie_tra, 'Bogie_2', T(RT)); con = m.con; e1 = pieza(con(m.eje_libre, RB, 10), 'Eje_1'); e7 = pieza(con(m.eje_libre, RT, 12, True), 'Eje_7')
    for b, e, d, r in ((b1, e1, 0., RB), (b2, e7, BT, RT)): b.parent = root; b.location = (0, d-OM, r); e.parent = b; clips.append((e, 'Ruedas_libres_avance', [(t, (0, 0, 0), a) for t, a in m.VUELTA]))
    a = pieza(eje_motor, 'Eje_2'); E = [a, copia('Eje_3', a), pieza(con(eje_motor, 1), 'Eje_4'), copia('Eje_5', a), copia('Eje_6', a)]
    for e, d in zip(E, DM): e.parent = root; e.location = (0, d-OM, R); e.rotation_euler = (m.REPOSO, 0, 0); clips.append((e, 'Ruedas_avance', [(t, (0, d-OM, R), m.REPOSO+a) for t, a in m.VUELTA]))
    for s, lado, fase in ((1, 'izq', pi/2), (-1, 'der', 0)):
        Q = [mecanismo(m.REPOSO+fase+a) for _, a in m.VUELTA]
        for n in PIEZAS if lv < 2 else ('Acople', 'Motriz', 'Cruceta'):
            o = pieza(lambda P: PIEZAS[n](P, s), f'{n}_{lado}'); o.parent = root; fr = [(t, (0, q[n][0][0]-OM, q[n][0][1]), q[n][1]) for (t, _), q in zip(m.VUELTA, Q)]; o.location = fr[0][1]; o.rotation_euler = (fr[0][2], 0, 0); clips.append((o, 'Ruedas_avance', fr))
    m.enganches(root, vacio, TOPE-OM, ENG-OM); return clips
def main(q):
    v = {'Maquina': m.vehiculo('Renfe_151F_Maquina', OM, caja, (frente, lambda P, G: [costado(P, G, s) for s in (1, -1)], cabina, bajos), moviles_m), 'Tender': m.vehiculo('Renfe_151F_Tender', OT, caja_t, (tender,), m.moviles_t)}
    for n in q: m.r269.generar(f'Renfe_151F_{n}', '151F', SAL+'/', v[n])
if __name__ == '__main__': main(sys.argv[1:] or ('Maquina', 'Tender'))
