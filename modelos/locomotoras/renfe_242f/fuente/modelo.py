"""Renfe 242F-2009 «Confederacion», locomotora de vapor, y su tender: geometria en tres niveles, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, delante hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X.
Todo se dibuja en 'd', la distancia al primer eje del bogie delantero creciendo hacia atras; al montar se resta el origen de cada vehiculo."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 269, para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); r269 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r269)
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, Casco, lamina, marco, objeto, oclusion, rr, roundpoly, UVR = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.objeto, r269.oclusion, r269.rr, r269.roundpoly, r269.UVR
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot; I4 = Matrix(); UP = V((0, 0, 1)); assert r269.tex is tex

# ---- medidas publicadas: 17,48 m de tope a trasera de la maquina, 26,83 m en total, 22,93 m de empate total, ruedas de 1,90 m, carrera de 710 mm y 4,436 m de alto
R, RB, RTE, ALTO = .95, .49, .50, 4.436
# ---- medidas en las fotos, con las camaras reconstruidas (ver README)
BD = (0, 2.36); DM = [4.15+2.183*i for i in range(4)]; BT = (13.36, 14.83); TE = (17.01, 18.75, 21.19, 22.93)          # ejes
TOPE, FIN, ENG, TOPE_T = -1.85, 15.78, 15.95, 24.98                     # tope delantero, trasera de la cabina, barra de enganche y tope del tender
OM, OT = (DM[0]+DM[3])/2, (TE[0]+TE[1]+TE[2]+TE[3])/4                   # origenes: centro de los ejes acoplados y centro entre bogies del tender
ZC, RC, RH = 3.05, 1.06, 1.095                                          # eje de la caldera, radio del calorifugado y de la caja de humos
ZP, XP, XC = 2.105, 1.60, 1.50                                          # plataforma, su borde y costado de la cabina
XT, XCI = 1.52, 1.13                                                    # costado del tender y eje de los cilindros
# ---- mecanismo: manivela, biela, contramanivela y distribucion Walschaerts
MAN, ZCI = .355, .95; BIE = hypot(DM[1]-3.10, MAN)                      # con la manivela abajo la cruceta esta en d = 3,10
EXC = (.19, -.06); PCO = (4.23, 1.58); BCO = .40; BEX = hypot(DM[1]-4.26, .24); TAC = .13          # contramanivela con la manivela abajo, eje y brazo de la corredera, biela de excentrica y posicion del taco
ZPA, ZVA, ZBA, BUN = 1.66, 1.55, .60, .34                               # palanca de avance: toma de la barra, del vastago y de la bieleta, y largo de esta
def giro(a, p): return p[0]*cos(a)-p[1]*sin(a), p[0]*sin(a)+p[1]*cos(a)
def mecanismo(a):
    """posicion (d, z) y giro de cada pieza de un costado con la manivela girada 'a' desde abajo"""
    m = giro(a, (0, -MAN)); m = (DM[1]+m[0], R+m[1]); c = m[0]-math.sqrt(BIE**2-(m[1]-ZCI)**2); e = giro(a, EXC); e = (DM[1]+e[0], R+e[1])
    d = hypot(e[0]-PCO[0], e[1]-PCO[1]); b = math.atan2(e[1]-PCO[1], e[0]-PCO[0]); q = b-math.acos((BCO**2+d*d-BEX**2)/(2*BCO*d)); f = (PCO[0]+BCO*cos(q), PCO[1]+BCO*sin(q))          # el pie de la corredera cierra el triangulo
    g = q+pi/2; t = giro(g, (0, -TAC)); t = (PCO[0]+t[0], PCO[1]+t[1]); L = ZPA-ZBA; ar = t[0]-math.sqrt(1.38**2-(t[1]-ZPA)**2)
    u = (c+.02, ZCI-.35); w = (u[0]-ar, u[1]-ZPA); d = hypot(*w); h = (L*L-BUN**2+d*d)/(2*d); j = math.sqrt(L*L-h*h); b = (ar+(w[0]*h+w[1]*j)/d, ZPA+(w[1]*h-w[0]*j)/d)          # palanca y bieleta: corte de dos circulos
    k = math.atan2(b[0]-ar, ZPA-b[1]); val = ar+sin(k)*(ZPA-ZVA)
    return {'Acople': ((DM[0]+m[0]-DM[1], m[1]), 0), 'Motriz': ((c, ZCI), math.atan2(m[1]-ZCI, m[0]-c)), 'Cruceta': ((c, ZCI), 0), 'Excentrica': (f, math.atan2(e[1]-f[1], e[0]-f[0])), 'Corredera': (PCO, g),
            'Radio': ((ar, ZPA), math.atan2(t[1]-ZPA, t[0]-ar)), 'Palanca': ((ar, ZPA), k), 'Bieleta': (b, math.atan2(u[1]-b[1], u[0]-b[0])), 'Vastago': ((val, ZVA), 0)}

# ================= CHAPA PINTADA =================
def malla(C, name):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(r269.MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def sup(f, o=0.): return V(((RC+o)*sin(f), 0, ZC+(RC+o)*cos(f)))        # punto de la caldera a 'f' radianes de lo alto
zt = lambda x: 4.27-.375*(x/XC)**2                                      # techo de la cabina
df = lambda x: 14.10-.68*(XC-x) if x > 1. else 13.76-.28*(1-x)          # frente en cuna de la cabina
ALE = 3.895; VN = [(15.10, 15.70, 3.09, 3.65), (14.31, 14.96, 3.09, 3.68)]; VO = (1.15, 1.41, 3.13, 3.72)          # alero, ventanillas (d, z) y ventana del frente (x, z)
def vent(k, lv): a, b, c, d = VN[k]; return rr((a, c), (b, d), .11 if lv < 2 else .06, (5, 3, 1)[lv])
def ovalo(lv): a, b, c, d = VO; return rr((a, c), (b, d), .115 if lv < 2 else .05, (5, 3, 1)[lv])
def deflector(u, v, s, o=0.):
    """punto del deflector: u de delante atras, v de abajo arriba (de 0 a 1), con las esquinas redondeadas"""
    h = min(v, 1-v)*1.42; m = .20-math.sqrt(max(0, .04-(.20-h)**2)) if h < .20 else 0; a, b = -1.0+m, 2.065-m; d = a+(b-a)*u; q = (d+1)/3.07; z = (2.49+.185*q)*(1-v)+(3.885+.045*q)*v; w = (z-2.5)/1.4
    n = V((1, 0, .23*w)).normalized(); p = V((1.58-.165*w*w, d, z))+n*o; return V((s*p.x, p.y, p.z)), V((s*n.x, 0, n.z)), v*1.42+.04
FV = lambda lv: ([0, .015, .045, .09, .145, .30, .50, .70, .855, .91, .955, .985, 1], [0, .03, .09, .145, .5, .855, .91, .97, 1], [0, .07, .93, 1])[lv]
def caja(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OM, 0)); n = (18, 10, 6)[lv]
    for s in (1, -1):
        g = lambda f, d: (V((s*RC*sin(f), d, ZC+RC*cos(f))), V((s*sin(f), 0, cos(f))), tex.uv_cal(d, RC*f))
        for a, b, f1 in ((4.10, 11.50, pi), (11.50, 14.0, pi/2)):       # caldera y boveda de la caja de fuegos
            m = round(n*f1/pi)
            for i in range(m): q = [g(f1*(i+e)/m, d) for e, d in ((0, a), (1, a), (1, b), (0, b))]; C.cara(*[[t[k] for t in q] for k in range(3)])
        q = [(s*RC, d, z) for d, z in ((11.50, ZC), (14.0, ZC), (14.0, 1.60), (11.50, 1.60))]; C.cara(q, [(s, 0, 0)]*4, [tex.uv_cal(d, RC*pi/2+ZC-z) for _, d, z in q])
        # ---- cabina: costado y frente en cuna, que baja hasta la caldera
        m = lambda d, z: (s*XC, d, z); C.panel([(14.10, 1.79), (FIN, 1.79), (FIN, ALE), (14.10, ALE)], [vent(0, lv), vent(1, lv)], m, (s, 0, 0), tex.uv_cab)
        zb = lambda x: ZC+math.sqrt(max(0, RC*RC-x*x))-.02 if x < RC-.001 else 2.0; fr = lambda x, z: (s*x, df(x), z); xs = [(0, .3, .55, .78, .94, 1.03, RC), (0, .55, .94, RC), (0, .75, RC)][lv]
        for a, b in zip(xs, xs[1:]): q = [(a, zb(a)), (b, max(zb(b), ZC) if b >= RC else zb(b)), (b, zt(b)), (a, zt(a))]; k = V((s*(.28 if b <= 1 else .68), -1, 0)).normalized(); C.cara([fr(*p) for p in q], [k]*4, [tex.uv_cab(C0F+p[0]*.4, min(p[1], 3.9)) for p in q])
        k = V((s*.68, -1, 0)).normalized(); C.panel([(RC, 2.0), (XC, 2.0), (XC, ALE), (1.3, zt(1.3)), (RC, zt(RC))], [ovalo(lv)], fr, k, lambda x, z: tex.uv_cab(C0F+x*.4, min(z, 3.9)))
        # ---- deflector: fuera verde, dentro negro (la cara de dentro va en Detalles)
        vs = FV(lv); us = [i/(6, 4, 2)[lv] for i in range((6, 4, 2)[lv]+1)]
        for v0, v1 in zip(vs, vs[1:]):
            for u0, u1 in zip(us, us[1:]): q = [deflector(u, v, s) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; C.cara([p for p, _, _ in q], [k for _, k, _ in q], [tex.uv_def(p.y, t) for p, _, t in q])
    return malla(C, 'Caja')
C0F = 14.6                                                              # el frente toma la textura de una zona lisa del costado

# ================= DETALLES DE LA MAQUINA =================
def placa(P, k, c, u, v, w, h, n, o=.012, forma=None):
    """placa en relieve centrada en c, con u hacia la derecha de quien mira y v hacia arriba"""
    c, u, v, n = V(c), V(u), V(v), V(n); f = forma or [(0, 0), (1, 0), (1, 1), (0, 1)]; q = [c+u*(a-.5)*w+v*(b-.5)*h for a, b in f]
    lamina(P, [p+n*o for p in q], '#uv', n, [tex.uv_rect(tex.RECT[k], a, b) for a, b in f])
    if P.lv < 2 and o > .006: P.loft([[p for p in q], [p+n*(o-.001) for p in q]], 'bronce')
def ovalada(lv): m = (28, 16, 8)[lv]; return [(.5+.497*cos(2*pi*i/m), .5+.497*sin(2*pi*i/m)) for i in range(m)]
ROMB = [(.5, 0), (1, .5), (.5, 1), (0, .5)]
def rotulos(P, s, dn, zn, do, zo, dr, zr, dd, zd, x):
    """las cuatro placas de cabina y tender; u apunta a la derecha de quien mira"""
    u = (0, s, 0); X = (s, 0, 0); placa(P, 'num', (s*x, dn, zn), u, UP, .60, .18, X, .014); placa(P, 'oval', (s*x, do, zo), u, UP, .36, .21, X, .014, ovalada(P.lv)); placa(P, 'rombo', (s*x, dr, zr), u, UP, .19, .25, X, .003, ROMB); placa(P, 'datos', (s*x, dd, zd), u, UP, .62, .19, X, .003)
def tope(P, x, d, e, neg):
    """tope de placa rectangular. d: plano de choque; e: -1 delante, 1 detras"""
    d2 = P.lv < 2; b = d-e*.61; P.box((x-.19, b, .85), (x+.19, b+e*.03, 1.24), neg, .006); P.lathe((x, b+e*.02, 1.04), (0, e, 0), [(.135, 0), (.125, .20), (.12, .34), (.095, .34), (.095, .36)], 18, neg); P.cyl((x, d-e*.30, 1.04), (x, d-e*.04, 1.04), .075, 14, 'acero')
    q = rr((x-.18, .865), (x+.18, 1.215), .025 if d2 else 0, 2); P.loft([[V((a, y, z)) for a, z in q] for y in (d-e*.045, d-e*.004)]+[[V((x+(a-x)*.8, d, 1.04+(z-1.04)*.8)) for a, z in q]], 'gris')
    if P.lv == 0: [P.bolt((x+i*.155, b+e*.03, 1.045+j*.16), (0, e, 0), .016, neg) for i in (-1, 1) for j in (-1, 1)]; P.lathe((x, d-e*.001, 1.04), (0, e, 0), [(.022, 0), (.022, .0015), (0, .0015)], 10, 'mate')
def enganche(P, d, e, z=1.04):
    """gancho de traccion con husillo colgando y manga del freno"""
    d2 = P.lv < 2; y = lambda q: d+e*q; P.loft([[V((a, y(q), z+b)) for a, b in ((-.20, -.04), (-.06, -.13), (.06, -.13), (.20, -.04), (.20, .04), (.06, .13), (-.06, .13), (-.20, .04))] for q in (0, .03)], 'negro', flip=e < 0); P.box((-.035, y(0), z-.05), (.035, y(.30), z+.05), 'gris', .012); P.tube([(0, y(.27), z+.03), (0, y(.40), z+.08), (0, y(.47), z+.02), (0, y(.44), z-.05), (0, y(.36), z-.06)], .034, 8, 'gris', bend=.05)
    if d2:
        for x in (-.07, .07): P.box((x-.012, y(.27), z-.34), (x+.012, y(.33), z+.02), 'gris', .005)
        P.cyl((-.11, y(.30), z-.33), (.11, y(.30), z-.33), .024, 8, 'gris'); P.cyl((0, y(.30), z-.22), (0, y(.30), z-.56), .020, 8, 'acero'); P.tube([(-.06, y(.30), z-.42), (-.075, y(.30), z-.62), (0, y(.30), z-.70), (.075, y(.30), z-.62), (.06, y(.30), z-.42)], .019, 7, 'gris', bend=.06)
        x = -.30; P.cyl((x, y(-.05), .98), (x, y(.14), .98), .035, 10, 'gris'); P.tube([(x, y(.12), .98), (x, y(.26), .94), (x-.01, y(.27), .62), (x+.06, y(.20), .46), (x+.16, y(.10), .50), (x+.17, y(.02), .64)], .034, 10, 'hueso', bend=.12, seg=5)
def farol(P, c, r, e, col='laton', largo=.16):
    """faro pequeno: c, centro del cristal; e, sentido"""
    c = V(c); n = V((0, e, 0)); P.lathe(c-n*largo, n, [(r*.55, 0), (r*.95, largo*.45), (r, largo*.8), (r*1.12, largo*.82), (r*1.12, largo), (r*.98, largo+.006), (r*.90, largo-.012), (0, largo-.03)] if P.lv < 2 else [(r*.6, 0), (r*1.1, largo), (0, largo-.01)], 18, col); P.lathe(c-n*.014, n, [(r*.90, 0), (r*.6, .018), (0, .026)], 16, '$faro')
    if P.lv < 2: P.box(c+V((-.03, -e*largo*.7-.03, -r*1.7)), c+V((.03, -e*largo*.7+.03, -r*.7)), 'negro', .005); P.cyl(c+V((0, -e*largo*.7, r*.8)), c+V((0, -e*largo*.7, r*1.35)), r*.35, 10, col)

def frente(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; F = V((0, -1, 0))
    # ---- caja de humos con su anillo y la puerta abombada
    P.lathe((0, 4.11, ZC), F, [(1.06, 0), (RH-.005, .004), (RH, .02), (RH, 4.15), (1.115, 4.155), (1.115, 4.215), (1.10, 4.23), (.895, 4.232), (.880, 4.222), (.868, 4.235), (.862, 4.255), (.80, 4.305), (.66, 4.365), (.46, 4.420), (.24, 4.450), (0, 4.460)] if d1 else [(1.06, 0), (RH, .02), (RH, 4.15), (1.115, 4.155), (1.10, 4.23), (.88, 4.232), (.862, 4.255), (.66, 4.365), (.36, 4.435), (0, 4.46)] if d2 else [(RH, 0), (RH, 4.15), (1.115, 4.23), (.87, 4.235), (.62, 4.38), (0, 4.46)], (72, 40)[0] if d1 else (60, 40)[lv-1], 'humo')
    if d1:
        for i in range(44): f = 2*pi*(i+.5)/44; P.bolt((1.005*sin(f), -.121, ZC+1.005*cos(f)), F, .013, 'humo'); P.lathe((RH*sin(f)*.999, 4.06, ZC+RH*cos(f)*.999), (sin(f), 0, cos(f)), [(.016, 0), (.012, .010), (0, .013)], 6, 'humo')
        for i in range(12): f = 2*pi*i/12+.13; q = lambda r, y: (r*sin(f), y, ZC+r*cos(f)); P.viga(q(.97, -.145), q(.815, -.185), .035, .018, F, 'humo'); P.cyl(q(.915, -.12), q(.915, -.20), .014, 6, 'acero')
    if d2:
        for z in (ZC+.42, ZC-.42): P.viga((-1.02, -.14, z), (-.60, -.295, z), .055, .018, F, 'humo'); P.cyl((-1.0, -.15, z-.07), (-1.0, -.15, z+.07), .024, 8, 'humo')          # bisagras
    P.tube([(1.02*sin(f), -.20, ZC+.02+1.02*cos(f)) for f in np.linspace(-1.12, 1.12, (22, 12, 7)[lv])], .015, 7, 'laton'); [P.cyl((1.02*sin(f), -.10, ZC+.02+1.02*cos(f)), (1.02*sin(f), -.20, ZC+.02+1.02*cos(f)), .013, 6, 'laton') for f in (-1.1, -.55, .55, 1.1)] if d2 else None
    P.cyl((0, -.35, 3.0), (0, -.52, 3.0), .022, 10, 'acero'); m = (22, 14, 10)[lv]; P.tube([(.125*cos(2*pi*i/m), -.50, 3.0+.125*sin(2*pi*i/m)) for i in range(m+1)], .013, 7, 'laton')
    if d2: [P.tube([(0, -.50, 3.0), (.06*cos(f+.5), -.50, 3.0+.06*sin(f+.5)), (.12*cos(f), -.50, 3.0+.12*sin(f))], .011, 5, 'laton') for f in np.arange(5)*2*pi/5]; P.tube([(0, -.54, 3.0), (.02, -.55, 2.88), (.02, -.55, 2.76)], .013, 6, 'acero'); P.tube([(-.14, -.52, 3.72), (-.30, -.42, 3.55), (-.44, -.36, 3.22), (-.60, -.32, 3.14), (-.76, -.26, 3.35), (-.92, -.17, 3.62)], .012, 6, 'laton', bend=.12)
    # ---- faro alto con las placas del numero y faro de cruce
    P.lathe((0, -.30, 3.86), F, [(.10, 0), (.175, .05), (.195, .10), (.20, .30), (.222, .31), (.222, .37), (.205, .38), (.19, .35), (.10, .27), (0, .25)] if d2 else [(.18, 0), (.20, .30), (.222, .33), (0, .30)], 26, 'negro'); P.lathe((0, -.645, 3.86), F, [(.20, 0), (.232, 0), (.232, .03), (.20, .03), (.20, 0)], 26, 'laton', False); P.lathe((0, -.61, 3.86), F, [(.198, 0), (.17, .022), (.10, .038), (0, .044)], 24, '$faro')
    P.box((-.255, -.52, 3.775), (.255, -.27, 3.935), 'negro', .006); [placa(P, 'faro', (s*.255, -.395, 3.855), (0, s, 0), UP, .235, .135, (s, 0, 0), .004) for s in (1, -1)]; P.box((-.11, -.42, 3.50), (.11, -.24, 3.70), 'negro', .01); farol(P, (0, -.55, 3.43), .085, -1, 'laton', .15); P.box((-.07, -.50, 3.28), (.07, -.30, 3.40), 'negro', .008) if d2 else None
    # ---- cajon de la chimenea, chimenea ovalada y su reborde
    cj = lambda d, w, z, zb: [V((a, d, b)) for a, b in ((-w, zb), (-w, z-.045), (-w+.05, z), (w-.05, z), (w, z-.045), (w, zb))]
    P.loft([cj(.32, .60, 4.22, 3.8), cj(.42, .645, 4.31, 3.8), cj(3.62, .645, 4.315, 3.8), cj(5.05, .66, 4.255, 3.78)], 'humo')
    if d1: [P.lathe((s*.57, d, 4.309), UP, [(.017, 0), (.012, .010), (0, .012)], 6, 'humo') for s in (1, -1) for d in np.arange(.50, 3.6, .17)]
    m = (8, 5, 3)[lv]; est = lambda w, l, z: [V((w*cos(f), 1.30+(l-w)*(1 if sin(f) > 0 or i == 0 else -1)+w*sin(f), z)) for i, f in enumerate([pi*k/m for k in range(m+1)]+[pi+pi*k/m for k in range(m+1)])]
    P.loft([est(.40, .74, 4.29), est(.40, .74, 4.325), est(.315, .655, 4.335), est(.30, .635, 4.385), est(.345, .68, 4.41), est(.345, .68, ALTO), est(.285, .62, ALTO), est(.265, .60, 4.34)] if d2 else [est(.31, .65, 4.29), est(.345, .68, ALTO), est(.27, .60, ALTO), est(.265, .60, 4.34)], 'humo', caps=False); lamina(P, est(.27, .605, 4.342), 'mate', UP)
    if d1: [P.lathe((p.x*.93, 1.30+(p.y-1.30)*.96, 4.324), UP, [(.017, 0), (.012, .012), (0, .014)], 6, 'humo') for p in est(.40, .74, 4.29)]; P.tube([(-.50, .55, 4.30), (-.50, .55, 4.41), (-.44, .30, 4.41)], .018, 7, 'tubo', bend=.03)
    # ---- montura y frontal de chapa estriada: centro curvo y dos alas en rampa con sus huecos
    P.box((-1.584, -.165, 1.55), (1.584, -.12, 2.098), 'negro', 0); P.box((-.96, -.125, 2.06), (.96, .60, 2.10), 'negro', 0); P.box((-.70, .55, 1.55), (.70, 2.15, 2.14), 'negro', .01); T = .55; uv = lambda a, b: tex.uv_rect(tex.APR, a/T % 1.0001 if a % T else (0 if a == 0 else 1), b)
    def tira(q0, q1, out, c='#uv'):                                     # franja estriada, troceada para repetir la textura
        a, b = V(q0[0]), V(q0[1]); e, f = V(q1[0]), V(q1[1]); L = (b-a).length; k = max(1, round(L/T)) if d2 else 1; h = min(1, (e-a).length/T); o = V(out).normalized()*-.016; lamina(P, [p+o for p in (a, b, f, e)], 'negro', o)
        for i in range(k): p = [a.lerp(b, i/k), a.lerp(b, (i+1)/k), e.lerp(f, (i+1)/k), e.lerp(f, i/k)]; lamina(P, p, c, out, [tex.uv_rect(tex.APR, *t) for t in ((0, 0), (1, 0), (1, h), (0, h))])
    cur = [(-.13, 2.10), (-.15, 1.86), (-.20, 1.66), (-.32, 1.50), (-.50, 1.405), (-.72, 1.375), (-1.24, 1.37)] if d2 else [(-.13, 2.10), (-.20, 1.64), (-.50, 1.40), (-1.24, 1.37)]
    for (a, za), (b, zb) in zip(cur, cur[1:]): tira([(.52, a, za), (-.52, a, za)], [(.52, b, zb), (-.52, b, zb)], (0, -1, .8))
    if d2:
        for x in (-.17, .17): P.prism([(-.17, 1.84), (-.42, 1.84), (-.42, 1.81), (-.22, 1.58), (-.17, 1.58)], 'x', x-.008, x+.008, 'negro'); P.tube([(x*.9, -.15, 2.0), (x*.9, -.20, 1.995), (x*.8, -.20, 1.92)], .010, 5, 'negro', bend=.02); P.box((x-.04, -.20, 1.84), (x+.04, -.15, 1.90), 'negro', .004)
        P.cyl((-.18, -.40, 1.82), (.18, -.40, 1.82), .014, 7, 'negro'); P.box((-.17, -.42, 1.835), (.17, -.17, 1.845), 'gris', 0); P.tube([(-1.45, -1.17, 1.40), (.62, -1.17, 1.40), (.56, -.62, 1.44), (.555, -.22, 1.66), (.555, -.18, 2.06)], .019, 7, 'negro', bend=.08)
    if d1: [P.lathe((x, -.152+.0*k, 2.06), F, [(.014, 0), (.010, .008), (0, .010)], 6, 'gris') for k, x in enumerate(np.linspace(-1.5, 1.5, 21))]
    for s in (1, -1):
        tira([(s*.52, -.17, 2.10), (s*1.58, -.17, 2.10)], [(s*.52, -.17, 1.80), (s*1.58, -.17, 1.80)], F); tira([(s*.52, -.17, 1.80), (s*1.58, -.17, 1.80)], [(s*.52, -.70, 1.59), (s*1.58, -.70, 1.59)], (0, -.4, 1)); tira([(s*.52, -.70, 1.59), (s*1.58, -.70, 1.59)], [(s*.52, -1.24, 1.375), (s*1.58, -1.24, 1.375)], (0, -.4, 1))
        lamina(P, [(s*.52, *p) for p in [(-.17, 2.10), (-.17, 1.80), (-1.24, 1.375)]+cur[::-1][1:]], 'gris', (-s, 0, 0)); lamina(P, [(-s*0+s*.52, -.13, 2.10), (s*1.58, -.13, 2.10), (s*1.58, -.17, 2.10), (s*.52, -.17, 2.10)], 'gris', UP)
        if d2:
            for x0, x1, d_ in ((.72, .98, -.42), (1.12, 1.40, -.42), (.72, .98, -.86)): zz = lambda d: 1.80+(d+.17)*.397+.004; lamina(P, [(s*x0, d_-.09, zz(d_-.09)), (s*x1, d_-.09, zz(d_-.09)), (s*(x1-.06), d_+.09, zz(d_+.09)), (s*(x0+.06), d_+.09, zz(d_+.09))], 'mate', UP)
        # ---- canto rojo que baja del costado a la traviesa
        P.prism([(0, 2.11), (-.18, 2.11), (-.18, 1.83), (-.21, 1.77), (-.29, 1.725), (-1.26, 1.385), (-1.26, 1.25), (-.22, 1.60), (-.09, 1.68), (-.055, 1.77), (-.055, 1.965), (0, 1.965)], 'x', s*1.585, s*1.605, 'rojo', .003 if d1 else 0)
        if d1: [P.bolt((s*1.605, d_, 1.315+(d_+1.26)*.35), (s, 0, 0), .013, 'rojo') for d_ in np.arange(-1.18, -.3, .16)]
        P.lathe((s*1.42, -1.16, 1.37), UP, [(.03, 0), (.03, .02), (.0165, .03), (.0165, .88), (.028, .90), (.028, .935), (0, .95)], 9, 'laton'); farol(P, (s*1.0, -1.17, 1.60), .098, -1); P.box((s*1.0-.05, -1.12, 1.40), (s*1.0+.05, -1.02, 1.52), 'negro', .008)
        tope(P, s*.975, TOPE, -1, 'negro')
        # ---- estribo delantero y quitapiedras
        P.prism([(-1.22, .76), (-1.22, 1.25), (-.55, 1.45), (-.55, .76), (-.72, .36), (-1.06, .36)], 'x', s*1.40, s*1.42, 'negro'); P.box((s*1.28, -1.08, .345), (s*1.60, -.72, .37), 'negro', .004); P.box((s*1.40, -1.10, .74), (s*1.58, -.70, .765), 'negro', .004) if d2 else None; P.viga((s*.76, -.95, .80), (s*.76, -.86, .13), .14, .03, F, 'negro')
    # ---- traviesa roja con remaches y letras de laton
    P.box((-1.55, -1.265, .75), (1.55, -1.225, 1.375), 'rojo', .004); placa(P, 'frente1', (-.50, -1.265, 1.02), (1, 0, 0), UP, .42, .19, F, .002); placa(P, 'frente2', (.44, -1.265, 1.02), (1, 0, 0), UP, .50, .19, F, .002)
    if d1:
        for i, x in enumerate(np.linspace(-1.47, 1.47, 19)): [P.lathe((x, -1.264, z+.0*i), F, [(.017, 0), (.013, .010), (0, .014)], 7, 'rojo') for z in (1.325, .795)]
        for x in (-1.47, -1.25, -.72, -.24, .24, .74, 1.25, 1.47): [P.lathe((x, -1.264, z), F, [(.017, 0), (.013, .010), (0, .014)], 7, 'rojo') for z in (1.22, .90)]
    enganche(P, -1.265, -1); P.box((-.60, -1.23, .82), (.60, .1, .95), 'negro', 0)

def costado(P, G, s):
    """plataforma, cilindro, tuberias y griferia de un costado"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); B = lambda f, d, o=0.: V((s*sup(f, o).x, d, sup(f, o).z)); Nf = lambda f: V((s*sin(f), 0, cos(f)))
    # ---- plataforma con el canto rojo, su tuberia y el tramo bajo de la cabina
    P.box(S(.95, -.17, ZP-.03), S(XP-.012, 14.02, ZP), 'cubierta', 0); P.box(S(XP-.018, -.05, 1.965), S(XP+.004, 12.95, ZP+.006), 'rojo', .003); P.box(S(XP-.02, 12.93, 1.76), S(XP+.004, 12.99, ZP+.006), 'rojo', .003); P.box(S(XP-.02, 12.99, 2.05), S(XP-.002, 14.08, ZP+.006), 'rojo', 0)
    P.box(S(1.05, 12.96, 1.725), S(XP-.02, 15.86, 1.785), 'negro', 0); P.box(S(XP-.02, 12.93, 1.715), S(XP+.004, 15.90, 1.795), 'rojo', .003); P.box(S(XP-.02, 15.84, 1.30), S(XP+.004, 15.90, 1.75), 'rojo', .003); lamina(P, [S(XP-.03, a, b) for a, b in ((12.99, 1.78), (14.09, 1.78), (14.09, 2.06), (12.99, 2.06))], 'rojo', X)
    if d2:
        P.tube([S(1.622, 3.42, 2.045), S(1.622, 12.90, 2.045), S(1.622, 13.0, 1.90), S(1.622, 13.05, 1.765), S(1.622, 15.8, 1.765)], .020, 7, 'rojo', bend=.08); P.lathe(S(1.60, 3.42, 2.045), X, [(.05, 0), (.05, .035), (.03, .045), (0, .045)], 12, 'rojo'); P.lathe(S(1.60, 14.45, 1.765), X, [(.045, 0), (.045, .035), (0, .045)], 12, 'rojo')
        for d_ in (5.0, 6.6, 8.2, 9.8, 11.4): P.box(S(1.60, d_-.012, 2.015), S(1.645, d_+.012, 2.07), 'rojo', .002)
    if d1: [P.lathe(S(1.603, d_, 2.035), X, [(.014, 0), (.010, .008), (0, .011)], 6, 'rojo') for d_ in [*np.arange(.1, 3.3, .20)]]
    # ---- cilindro con su camisa, cajon de valvulas con registro, y prolongacion del vastago
    P.lathe(S(XCI, 2.02, ZCI), (0, -1, 0), [(.13, 0), (.14, .06), (.36, .07), (.385, .09), (.40, .11), (.42, .13), (.42, 1.12), (.40, 1.16), (.34, 1.20), (.20, 1.225), (.20, 1.30), (.12, 1.32), (.085, 1.34), (.075, 1.36), (.075, 2.02), (.065, 2.05), (0, 2.05)] if d1 else [(.36, .07), (.42, .13), (.42, 1.12), (.34, 1.20), (.20, 1.225), (.20, 1.30), (.085, 1.34), (.075, 2.05), (0, 2.05)] if d2 else [(.14, 0), (.42, .11), (.42, 1.14), (.20, 1.22), (.075, 1.34), (.075, 2.04)], (40, 34, 40)[lv], 'cilindro')
    P.prism([(s*.80, 1.97), (s*1.505, 1.97), (s*1.505, 1.42), (s*1.49, 1.18), (s*.80, 1.10)], 'y', .63, 2.07, 'cilindro', .006 if d1 else 0)
    if d2:
        P.lathe(S(1.50, 1.33, 1.56), X, [(.175, 0), (.165, .035), (.145, .05), (.13, .045), (0, .045)], 26, 'cilindro')
        for a, b, c, d in ((1.0, 1.83, 1.68, 1.838), (1.0, 1.24, 1.68, 1.248), (1.0, 1.24, 1.008, 1.838), (1.672, 1.24, 1.68, 1.838), (1.68, 1.61, 2.06, 1.616), (1.68, 1.50, 2.06, 1.506)): P.box(S(1.503, a, b), S(1.5065, c, d), 'mate', 0)
        for a in (1.15, 1.5): P.box(S(1.505, a-.045, 1.795), S(1.522, a+.045, 1.875), 'gris', .003); P.cyl(S(1.525, a-.05, 1.835), S(1.525, a+.05, 1.835), .010, 6, 'gris'); P.box(S(1.505, a-.012, 1.17), S(1.53, a+.012, 1.27), 'acero', .004)
        P.lathe(S(XCI, .62, ZCI), (0, -1, 0), [(.0, 0), (.33, 0), (.33, .012), (0, .012)], 24, 'gris')
    if d1:
        for z in np.arange(1.45, 1.95, .12): P.bolt(S(1.505, .67, z), X, .013, 'cilindro'); P.bolt(S(1.505, 2.03, z), X, .013, 'cilindro')
        for a in np.arange(14)*2*pi/14: P.bolt(S(XCI+.355*cos(a), .885, ZCI+.355*sin(a)), (0, -1, 0), .016, 'cilindro')
        for d_ in (.90, 1.88): P.cyl(S(XCI, d_, .54), S(XCI, d_, .42), .025, 8, 'bronce'); P.tube([S(XCI, d_, .46), S(XCI+.05, d_-.1, .40), S(XCI+.10, d_-.30, .36)], .014, 6, 'cobre', bend=.05)
        P.cyl(S(XCI+.10, .80, .66), S(XCI+.10, .52, .60), .045, 10, 'bronce'); P.tube([S(1.33, .75, 1.32), S(1.36, .58, 1.18), S(1.30, .40, 1.02), S(1.24, .30, 1.05)], .009, 5, 'cobre', bend=.10)
    # ---- grupo de aire delante del cilindro, entre la plataforma y el vastago
    if d2:
        P.cyl(S(1.18, .10, 1.52), S(1.18, .60, 1.52), .13, 16, 'negro', bev=.02 if d1 else 0); P.cyl(S(1.18, .28, 1.68), S(1.18, .28, 1.95), .05, 10, 'negro'); P.box(S(1.02, .20, 1.24), S(1.34, .55, 1.40), 'negro', .02); P.cyl(S(1.36, .22, 1.50), S(1.36, .22, 1.74), .04, 10, 'bronce'); P.tube([S(1.36, .22, 1.72), S(1.40, .12, 1.82), S(1.36, -.02, 1.90), S(1.2, -.05, 1.95)], .018, 6, 'tubo', bend=.06)
    # ---- conducto del vapor bajo el deflector, deflector por dentro, ribete y soportes
    P.prism([(s*.70, 2.02), (s*1.47, 2.10), (s*1.37, 2.66), (s*.95, 2.80)], 'y', .82, 1.98, 'humo'); vs = FV(lv); us = [i/(4, 2, 1)[lv] for i in range((4, 2, 1)[lv]+1)]
    for v0, v1 in zip(vs, vs[1:]):
        for u0, u1 in zip(us, us[1:]): q = [deflector(u, v, s, -.012)[0] for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]; lamina(P, q, 'humo', -X)
    if d2: cz = [deflector(u, v, s, -.004)[0] for u, v in [(0, v) for v in vs]+[(u/5, 1) for u in range(1, 5)]+[(1, v) for v in vs[::-1]]+[(u/5, 0) for u in range(4, 0, -1)]]; P.tube(cz+cz[:1], .021, 7, 'verde')
    if d2:
        for d_ in (-.45, 1.55): P.tube([V((s*.72, d_*.3+.5 if d_ < 0 else d_, 3.86)), deflector((d_+1)/3.07, .86, s, -.02)[0]], .014, 6, 'negro')
        for d_ in (.02, 1.90): P.viga(S(1.49, d_, ZP), S(1.565, d_, 2.66), .035, .018, (0, 1, 0), 'gris'); P.prism([(s*1.44, 2.52), (s*1.565, 2.52), (s*1.565, 2.68), (s*1.545, 2.68)], 'y', d_-.10, d_+.10, 'gris') if d_ > 1 else None
    # ---- barandilla plana blanca con su poste, y tubos a lo largo de la caldera
    if s < 0: P.box(S(1.24, 3.45, 2.765), S(1.262, 14.0, 2.855), 'barra', .003); P.box(S(1.235, 3.42, ZP), S(1.30, 3.49, 2.87), 'gris', .006); P.lathe(S(1.22, 3.455, 2.81), X, [(.055, 0), (.055, .085), (.04, .10), (0, .10)], 12, 'gris') if d2 else None
    if d2 and s < 0:
        for d_ in (6.62, 8.98, 11.3): P.box(S(1.02, d_-.03, 2.77), S(1.24, d_+.03, 2.85), 'negro', .004); P.box(S(1.262, d_-.025, 2.70), S(1.275, d_+.025, 2.94), 'negro', .003); P.cyl(S(1.24, d_-.05, 2.945), S(1.30, d_+.05, 2.945), .012, 6, 'negro')
    P.tube([S(1.08, 13.80, 3.42), B(1.225, 12.95, .055), B(1.10, 12.70, .06), B(1.06, 9.0, .06), B(1.0, 4.4, .06), B(1.0, 2.6, .09)], .034, 9, 'tubo', bend=.18); P.tube([B(1.27, 13.75, .055), B(1.27, 7.1, .055), B(1.33, 6.85, .055), B(1.33, 6.55, .055), B(1.22, 6.2, .055), B(1.16, 3.0, .07)], .019, 8, 'barra', bend=.10)
    if d2:
        for f, r_ in ((.90, .013), (.955, .013), (.80, .018)): P.tube([B(f, 13.55, .045), B(f, 7.0, .045)], r_, 6, 'tubo')
        for z in (2.56, 2.50): P.tube([S(1.12, 13.85, z), S(1.12, 11.7, z), S(1.14, 11.5, z-.05), S(1.14, 4.2, z-.05), S(1.14, 2.3, z-.05)], .015, 6, 'tubo', bend=.06)
        for d_ in (12.7, 11.2, 9.7, 8.2, 5.4): P.box(B(1.02, d_-.02, .0), B(1.13, d_+.02, .075), 'negro', 0)
        P.tube([S(1.30, 14.0, 2.31), S(1.30, 11.35, 2.31), S(1.30, 11.28, 2.25), S(1.30, 11.28, ZP)], .012, 6, 'negro', bend=.05); P.tube([S(1.16, 13.82, 3.62), S(1.30, 13.70, 3.52), S(1.30, 13.62, 3.40), S(1.30, 13.62, ZP)], .034, 9, 'bronce', bend=.09); P.lathe(S(1.30, 13.62, 2.93), UP, [(.034, 0), (.055, .01), (.055, .05), (.034, .06)], 10, 'bronce', False)
    # ---- flejes del calorifugado
    n = (30, 18, 0)[lv]
    for d_ in tex.BAN if n else ():
        w, h = (.05, .012) if d_ == 4.10 else (.020, .005); f1 = pi*.86 if d_ < 11.4 else pi/2; m = max(2, round(n*f1/pi)); q = [[B(f1*i/m, d_+a, o) for a, o in (((-w, 0), (-w, h), (w, h), (w, 0)) if d1 else ((-w, h), (w, h)))] for i in range(m+1)]; P.loft(q, 'verde' if d_ > 4.2 else 'humo', close=False, caps=False, flip=s < 0); P.ab.add(P.npr-1)
    if d1: [P.lathe(B(f, d_, .011), Nf(f), [(.014, 0), (.010, .008), (0, .010)], 6, 'humo') for d_ in (4.075, 4.125) for f in np.arange(.06, 2.5, .13)]
    # ---- tapones de lavado, valvulas de alimentacion y grifos
    for f, d_ in ((.55, 12.75), (.62, 12.15), (.75, 11.85), (.34, 10.15), (1.36, 9.75), (1.30, 12.2)) if d2 else ():
        P.lathe(B(f, d_), Nf(f), [(.085, 0), (.085, .014), (.04, .016), (.035, .03), (0, .03)], 14, 'gris'); [P.bolt(B(f, d_, .012)+V((0, 1, 0))*.062*cos(a)+Nf(f+pi/2)*.062*sin(a), Nf(f), .010, 'acero') for a in np.arange(6)*pi/3] if d1 else None
    if d2 and s < 0:
        P.cyl(B(1.67, 4.82, -.02), B(1.67, 4.82, .13), .05, 10, 'gris'); P.lathe(S(1.17, 4.82, 2.72), UP, [(.045, 0), (.06, .03), (.06, .20), (.075, .21), (.075, .25), (.05, .27), (.05, .33), (0, .35)], 12, 'gris'); P.tube([S(1.17, 4.82, 2.74), S(1.17, 4.82, 2.45), S(1.10, 4.70, 2.28)], .035, 8, 'cobre', bend=.05)
    if d2:
        c = B(1.22, 6.55, .09); P.lathe(c-V((0, 0, .06)), UP, [(.05, 0), (.07, .02), (.07, .10), (.04, .12), (.04, .17), (0, .18)], 10, 'negro')
        for i, (a, b, f) in enumerate(((7.75, 2.32, 1.60), (6.35, 2.36, 1.66), (5.55, 2.36, 1.72), (4.10, 2.25, 1.55)) if s < 0 else ((7.60, 2.50, 1.55), (6.30, 2.42, 1.66))): P.tube([c+V((0, .05*(1.5-i), -.03)), B(1.36, 6.55+(a-6.55)*.18, .075), B(f, 6.55+(a-6.55)*.62, .085), S(1.22, a, b)], .017+.004*(i % 2), 6, 'negro', bend=.18)
    if s > 0:                                                           # izquierda: retenciones, tuberia gruesa y bomba de alimentacion con dos cuerpos
        for i, d_ in enumerate((4.95, 5.55) if d2 else ()):
            P.cyl(B(1.42, d_, -.02), B(1.42, d_, .17), .05, 10, 'gris'); P.cyl(B(1.42, d_-.13, .12), B(1.42, d_+.05, .12), .055, 12, 'gris', bev=.01 if d1 else 0); P.lathe(B(1.42, d_-.12, .12), (0, -1, 0), [(.03, 0), (.03, .05), (.05, .06), (.05, .09), (0, .10)], 10, 'gris'); P.tube([B(1.42, d_, .12), S(1.22, d_, 2.95), S(1.24, d_+.02, 2.60), S(1.20, d_-.30, 2.28), S(1.10, d_-.75, 2.14)], .036, 9, 'gris' if i else 'polvo', bend=.12)
        for z, x, q in ((2.62, 1.17, .042), (2.50, 1.20, .05), (2.36, 1.19, .062)): P.tube([S(x-.05, 1.6, z-.22), S(x, 2.3, z), S(x, 7.35, z-.10), S(1.28, 7.75, z-.12)], q, 9, 'tubo', bend=.18)
        for d_ in (3.2, 6.1) if d2 else (): P.box(S(1.05, d_-.02, 2.20), S(1.26, d_+.02, 2.70), 'negro', .004)
        P.prism([(7.70, 2.22), (7.70, 2.66), (7.76, 2.74), (8.10, 2.78), (8.16, 2.72), (8.16, 2.22)], 'x', 1.12, 1.44, 'gris', .02 if d1 else 0); P.cyl((1.28, 8.16, 2.60), (1.28, 8.62, 2.60), .15, 18, 'gris', bev=.03 if d1 else 0); P.cyl((1.28, 8.16, 2.33), (1.28, 8.58, 2.33), .13, 18, 'gris', bev=.03 if d1 else 0); P.box((1.16, 7.80, ZP), (1.40, 8.50, 2.24), 'negro', .01)
        if d2:
            P.lathe((1.44, 7.93, 2.46), X, [(.15, 0), (.15, .03), (.12, .05), (.05, .06), (.05, .09), (0, .09)], 18, 'gris'); P.box((1.425, 8.22, 2.57), (1.438, 8.44, 2.67), 'rojo', .002); [P.tube([(1.28, d_, 2.76), (1.28, d_, 2.88), (1.28, d_+.05, 2.88), (1.28, d_+.05, 2.76)], .010, 5, 'negro', bend=.02) for d_ in (7.80, 8.02)]
            P.lathe((1.30, 7.52, ZP), UP, [(.07, 0), (.07, .05), (.04, .07), (.04, .16), (.065, .18), (.065, .28), (.035, .30), (.035, .38), (0, .40)], 12, 'gris'); P.tube([(1.28, 8.60, 2.60), (1.30, 8.78, 2.62), (1.30, 8.82, 2.95), B(1.16, 8.75, .07), B(1.0, 8.6, .06)], .022, 8, 'barra', bend=.10); P.lathe((1.31, 8.80, 2.42), UP, [(.02, 0), (.05, .03), (.05, .16), (.03, .18), (.03, .30), (0, .31)], 12, 'bronce'); P.tube([(1.20, 8.05, 2.76), B(1.36, 7.6, .08), B(1.25, 7.0, .09), B(1.20, 6.6, .10)], .024, 7, 'negro', bend=.2)
    # ---- arenero: mandos y varillas
    if d2:
        for d_ in (6.86, 6.52): P.box(S(.44, d_-.06, 4.14), S(.53, d_+.06, 4.27), 'gris', .008); P.cyl(S(.52, d_, 4.24), S(.60, d_, 4.24), .03, 10, 'acero'); P.viga(S(.58, d_, 4.24), S(.60, d_+.07, 4.06), .03, .012, X, 'gris')
        P.tube([S(.60, 6.95, 4.06), B(.62, 7.6, .06), B(.66, 13.5, .06)], .014, 6, 'tubo', bend=.1); P.tube([S(.60, 5.95, 4.02), B(.60, 5.2, .06), B(.60, 4.3, .10)], .022, 7, 'tubo', bend=.08)
    # ---- aparatos sobre la plataforma: bombas de engrase, turbina y purgadores
    if s < 0: P.lathe(S(1.12, 9.0, 2.33), X, [(.0, 0), (.17, 0), (.19, .03), (.19, .20), (.15, .24), (.12, .30), (.05, .32), (0, .32)] if d2 else [(.19, 0), (.19, .20), (.05, .32)], 20, 'negro')
    if d2 and s < 0:
        P.box(S(1.12, 8.90, ZP), S(1.36, 9.10, 2.18), 'negro', .01); P.cyl(S(1.27, 6.20, 2.27), S(1.27, 6.62, 2.27), .095, 14, 'negro', bev=.01 if d1 else 0); P.lathe(S(1.27, 6.21, 2.27), (0, -1, 0), [(.06, 0), (.06, .06), (.115, .07), (.115, .10), (.03, .12), (.03, .16), (0, .16)], 14, 'gris'); P.box(S(1.17, 6.30, ZP), S(1.37, 6.52, 2.20), 'negro', .006)
        for d_, w in ((5.45, .22), (4.62, .25)):
            P.box(S(1.14, d_-w, 2.20), S(1.42, d_+w, 2.43), 'negro', .012); P.box(S(1.12, d_-w-.02, 2.425), S(1.44, d_+w+.02, 2.45), 'gris', .005); P.box(S(1.16, d_-w+.04, ZP), S(1.40, d_+w-.04, 2.20), 'negro', .004)
            for k in range(5 if d1 else 2): y = d_-w+.05+k*(2*w-.10)/(4 if d1 else 1); P.cyl(S(1.42, y, 2.27), S(1.47, y, 2.27), .020, 8, 'laton'); P.cyl(S(1.46, y, 2.27), S(1.46, y, 2.17), .008, 5, 'cobre')
            P.cyl(S(1.30, d_+w+.02, 2.32), S(1.30, d_+w+.12, 2.32), .05, 12, 'gris')
    if d2:
        P.box(S(1.14, 2.66, ZP), S(1.40, 3.02, 2.17), 'gris', .006); P.box(S(1.20, 2.76, 2.17), S(1.36, 2.94, 2.34), 'gris', .012); P.cyl(S(1.27, 3.02, 2.20), S(1.27, 3.16, 2.20), .06, 12, 'gris'); P.cyl(S(1.27, 2.64, 2.22), S(1.27, 2.50, 2.22), .035, 10, 'bronce'); P.lathe(S(1.40, 2.28, ZP), UP, [(.05, 0), (.05, .10), (.075, .12), (.075, .22), (.04, .26), (.04, .33), (0, .35)], 12, 'bronce'); P.lathe(S(1.28, 2.22, ZP), UP, [(.04, 0), (.04, .16), (.06, .18), (.06, .26), (0, .30)], 12, 'bronce')
        P.prism([(4.05, ZP), (3.85, 2.18), (3.90, 2.235), (4.0, 2.262), (4.15, 2.27), (4.30, 2.262), (4.40, 2.235), (4.45, 2.18), (4.38, ZP)], 'x', s*1.20, s*1.26, 'gris')          # arco de la corredera, que asoma
    # ---- tuberias bajo la plataforma
        P.tube([S(1.50, 13.9, 1.60), S(1.50, 13.0, 1.60), S(1.50, 12.42, 1.93), S(1.50, 5.4, 1.93), S(1.42, 4.6, 1.88)], .026, 8, 'tubo', bend=.12); P.tube([S(1.46, 13.9, 1.52), S(1.46, 12.95, 1.52), S(1.46, 12.35, 1.855), S(1.46, 6.2, 1.855)], .022, 8, 'tubo', bend=.12)
        for d_ in (11.6, 9.4, 7.2, 5.6): P.box(S(1.44, d_-.012, 1.80), S(1.53, d_+.012, 1.97), 'negro', .003)
    # ---- valvulas de seguridad y silbato
    if s < 0: P.lathe(S(.82, 13.12, 3.70), UP, [(.02, 0), (.02, .08), (.05, .10), (.055, .13), (.055, .17), (.035, .18), (.035, .20), (.058, .21), (.058, .40), (.03, .43), (.012, .44), (.012, .49), (0, .49)], 12, 'laton'); P.tube([S(1.04, 13.72, 3.52), S(.96, 13.42, 3.66), S(.82, 13.12, 3.71)], .022, 7, 'cobre', bend=.08) if d2 else None
    f, d_ = (.44, 9.72) if s < 0 else (.36, 10.95); P.lathe(B(f, d_, -.01), Nf(f), [(.10, 0), (.10, .03), (.055, .04), (.055, .12), (.08, .13), (.08, .16), (.062, .18), (.062, .27), (.035, .29), (.02, .36), (0, .36)] if d2 else [(.08, 0), (.07, .28), (0, .36)], 12, 'bronce')

def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2
    # ---- techo bombeado con alero, juntas y trampilla
    xs = np.linspace(-1.535, 1.535, (17, 11, 7)[lv]); fr = lambda x: df(abs(x))-.03 if abs(x) < 1.5 else 14.08; TR = 16.62
    for a, b in zip(xs, xs[1:]):
        for o, up in ((0, 1), (-.03, -1)): lamina(P, [(a, fr(a), zt(a)+o), (b, fr(b), zt(b)+o), (b, TR, zt(b)+o), (a, TR, zt(a)+o)], 'techo' if up > 0 else 'interior', (0, 0, up))
        lamina(P, [(a, TR, zt(a)), (b, TR, zt(b)), (b, TR, zt(b)-.09), (a, TR, zt(a)-.09)], 'negro', (0, 1, 0)); lamina(P, [(a, TR-.03, zt(a)), (b, TR-.03, zt(b)), (b, TR-.03, zt(b)-.09), (a, TR-.03, zt(a)-.09)], 'negro', (0, -1, 0)) if d2 else None
        lamina(P, [(a, fr(a), zt(a)), (b, fr(b), zt(b)), (b, fr(b), zt(b)-.03), (a, fr(a), zt(a)-.03)], 'verdeo', (a+b, -2, 0))
        if d2: [P.loft([[V((x, d_-.018, zt(x)-.005)), V((x, d_-.018, zt(x)+.006)), V((x, d_+.018, zt(x)+.006)), V((x, d_+.018, zt(x)-.005))] for x in (a, b)], 'techo') for d_ in (14.55, 15.45)]
    for s in (1, -1): x = s*1.535; lamina(P, [(x, 14.08, zt(x)), (x, TR, zt(x)), (x, TR, zt(x)-.03), (x, 14.08, zt(x)-.03)], 'verdeo', (s, 0, 0))
    if d2: P.box((-.42, 14.72, 4.245), (.42, 15.30, 4.29), 'techo', .006); P.box((-.46, 15.28, 4.245), (.46, 15.32, 4.31), 'techo', .004)
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); m = lambda a, b, o=0.: S(XC+o, a, b)
        P.prism([(FIN-.02, ALE+.005), (FIN-.02, 3.64), (16.0, 3.70), (TR, 3.80), (TR, ALE+.005)], 'x', s*(XC-.022), s*XC, 'verde'); P.box(S(XC-.01, 14.10, ALE-.012), S(XC+.035, TR, ALE+.010), 'verdeo', .004)
        # ---- ventanillas con marco, vierteaguas, pasamanos y placas
        for k in (0, 1): q = vent(k, lv); d2 and marco(P, q, m, -.004, .028, -.03, .012, 'verdeo' if k == 0 else 'bronce'); lamina(G, [S(XC-(.018 if d2 else 0), *p) for p in q], '$cristal', X)
        n = V((s*.68, -1, 0)).normalized(); mo = lambda a, b, o=0.: S(a, df(a), b)+n*o; q = ovalo(lv); d2 and marco(P, q, mo, -.004, .022, -.03, .012, 'negro'); lamina(G, [mo(*p, -.015) for p in q], '$cristal', n)
        P.box(S(XC, 14.34, 2.930), S(XC+.028, 15.62, 2.965), 'negro', .004); P.box(S(XC, 14.36, 2.885), S(XC+.012, 15.60, 2.905), 'negro', 0)
        if d2: P.tube([S(XC, FIN-.05, 1.95), S(XC+.05, FIN-.05, 1.98), S(XC+.05, FIN-.05, 2.95), S(XC, FIN-.05, 2.98)], .016, 7, 'negro', bend=.03)
        rotulos(P, s, 14.96, 2.30, 14.96, 2.60, 15.50, 2.03, 15.0, 2.0, XC)
        # ---- interior: forro con las mismas ventanas, asiento y mandos
        lamina(G, [mo(*p, -.017) for p in q], '$cristal', -n); [lamina(G, [S(XC-.020, *p) for p in vent(k, lv)], '$cristal', -X) for k in (0, 1)]
        for ext, hue, mp, nn in (([(RC-.02, 1.8), (XC-.01, 1.8), (XC-.01, ALE), (1.3, zt(1.3)-.02), (RC-.02, zt(RC)-.02)], [ovalo(lv)], lambda a, b: S(a, df(a)+.02, b), -n), ([(0, 3.7), (.55, 3.7), (RC, 3.0), (RC, zt(RC)-.02), (.55, zt(.55)-.02), (0, zt(0)-.02)], [], lambda a, b: S(a, 13.79, b), (0, 1, 0))):
            pts = ext+[p for h in hue for p in h]; [lamina(P, [mp(*pts[i]) for i in t], 'interior', nn) for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in [ext]+hue])]
        if True:
            hue = [vent(0, lv), vent(1, lv)]; ext = [(14.12, 1.80), (FIN, 1.80), (FIN, ALE-.02), (14.12, ALE-.02)]; pts = ext+[p for h in hue for p in h]
            for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in [ext]+hue]): lamina(P, [S(XC-.022, *pts[i]) for i in t], 'interior', -X)
        if d2:
            P.cyl(S(1.10, 15.10, 1.80), S(1.10, 15.10, 2.38), .025, 8, 'negro'); P.cyl(S(1.10, 15.10, 2.38), S(1.10, 15.10, 2.43), .18, 16, 'cuero', bev=.01); P.viga(S(1.10, 15.10, 2.2), S(1.45, 15.10, 2.25), .05, .03, (0, 1, 0), 'negro')
        P.box(S(XC-.022, FIN-.012, 1.80), S(XC, FIN, 3.66), 'negro', 0)
        # ---- estribos y pasarela de la trasera
        for z in (.52, 1.02, 1.52) if d2 else (.52, 1.02): P.box(S(1.30, 15.56, z-.012), S(1.60, 15.80, z+.012), 'gris', .003)
        for d_ in (15.60, 15.76): P.viga(S(1.42, d_, 1.72), S(1.42, d_, .52), .03, .012, X, 'negro')
        if d2:                                                          # inyector y manga hacia el tender
            P.cyl(S(1.34, 15.15, 1.42), S(1.34, 15.50, 1.42), .055, 12, 'bronce'); P.lathe(S(1.34, 15.22, 1.42), UP, [(.05, 0), (.05, .10), (.02, .11), (.02, .20), (.045, .21), (.045, .225), (0, .225)], 10, 'bronce'); P.cyl(S(1.34, 15.38, 1.36), S(1.40, 15.30, 1.20), .04, 10, 'bronce'); P.box(S(1.30, 13.60, 1.42), S(1.42, 15.0, 1.47), 'negro', .004)
            P.tube([S(1.36, 15.48, 1.42), S(1.42, 15.58, 1.30), S(1.42, 15.52, .95), S(1.38, 15.62, .60), S(1.34, 15.80, .52)], .035, 9, 'hueso', bend=.12)
    # ---- trasdos del hogar con la puerta y la griferia, y piso
    P.loft([[V((x, d_, z)) for x, z in [(-1.02, 1.80), (-1.02, 3.0)]+[(1.02*cos(a), 3.0+1.02*sin(a)) for a in np.linspace(pi, 0, (12, 8, 5)[lv])][1:-1]+[(1.02, 3.0), (1.02, 1.80)]] for d_ in (13.95, 14.42)], 'interior'); lamina(P, [(x, 14.424, z) for x, z in ((.98, 1.82), (-.98, 1.82), (-.98, 3.78), (.98, 3.78))], '#uv', (0, 1, 0), [tex.uv_rect(tex.HOG, *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))])
    P.box((-1.48, 13.98, 1.74), (1.48, FIN+.05, 1.80), 'negro', 0)
    if d2: P.tube([(.10, 14.44, 3.45), (.10, 14.58, 3.45), (-.12, 14.60, 3.05)], .018, 7, 'acero', bend=.03); P.lathe((-.62, 14.42, 2.9), (0, 1, 0), [(.02, 0), (.02, .12), (.14, .12), (.14, .14), (0, .14)], 16, 'rojo'); P.lathe((.55, 14.42, 3.35), (0, 1, 0), [(.09, 0), (.09, .05), (.08, .055), (0, .055)], 16, 'laton'); P.cyl((.55, 14.47, 3.35), (.55, 14.478, 3.35), .078, 16, 'esfera'); [P.cyl((x, 14.46, 1.8), (x, 14.46, 3.1), .014, 6, 'cobre') for x in (-.80, -.72, .74, .82)]

def bajos(P, G):
    """bastidor, frenos, areneros y lo que va en el centro"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2
    # ---- domo y arenero sobre la caldera
    P.lathe((0, 8.22, 4.0), UP, [(.78, 0), (.78, .115), (.72, .135), (.66, .155), (.62, .235), (.52, .275), (.25, .29), (0, .292)] if d2 else [(.72, 0), (.70, .13), (.60, .24), (0, .29)], 36, 'verde'); P.cyl((0, 8.22, 4.29), (0, 8.22, 4.33), .02, 8, 'gris') if d2 else None
    ar = lambda d, w, z, c=.10: [V((a, d, b)) for a, b in ((-w, 3.85), (-w, z-c), (-w+c*.35, z-c*.3), (-w+c, z), (w-c, z), (w-c*.35, z-c*.3), (w, z-c), (w, 3.85))]
    P.loft([ar(7.34, .40, 4.20, .05), ar(7.30, .44, 4.27, .07), ar(6.97, .45, 4.29, .07), ar(6.94, .47, 4.40), ar(6.86, .49, 4.42), ar(6.05, .49, 4.42), ar(5.60, .44, 4.37), ar(5.10, .30, 4.25, .05), ar(4.45, .10, 4.13, .02)], 'verde')
    if d2: [P.box((-.22, d_-.13, 4.41), (.22, d_+.13, 4.432), 'verdeo', .005) for d_ in (6.62, 6.20)]
    # ---- largueros con las aberturas entre ejes, riostras y cenicero
    P.box((-1.02, -.1, 1.66), (1.02, 13.9, 1.70), 'mate', 0)
    for s in (1, -1):
        S = lambda x, d, z: V((s*x, d, z)); P.prism([(-1.22, .80), (-1.22, 1.36), (-.35, 1.66), (11.0, 1.66), (11.35, 1.36), (15.62, 1.36), (15.62, .98), (12.1, .98), (11.6, .66), (3.2, .66), (2.6, .95), (-.4, 1.0)], 'x', s*.55, s*.62, 'bastidor')
        if d2:
            for d_ in DM: P.box(S(.62, d_-.20, .70), S(.68, d_+.20, 1.18), 'gris', .006)
            for a, b in zip(DM, DM[1:]): P.lathe(S(.62, (a+b)/2, 1.30), (s, 0, 0), [(.0, 0), (.16, 0), (.16, .012), (0, .012)], 14, 'mate'); [P.box(S(.64, a+.30, 1.44+.018*k), S(.72, b-.30, 1.456+.018*k), 'bastidor', 0) for k in ((0, 1, 2, 3) if d1 else (0,))]
            for i, d_ in enumerate(DM):                                 # zapatas por delante de cada rueda acoplada, con su tirante, y tubo del arenero
                y = d_-R-.055; P.prism([(y+.02, .70), (y+.055, .82), (y+.05, .95), (y+.045, 1.08), (y+.01, 1.20), (y-.05, 1.16), (y-.05, .74)], 'x', s*.76, s*.88, 'polvo'); P.viga(S(.95, y-.03, 1.60), S(.95, y-.03, .52), .07, .025, (s, 0, 0), 'gris'); P.cyl(S(.70, y-.03, .52), S(.98, y-.03, .52), .025, 8, 'gris'); P.box(S(.90, y-.10, 1.56), S(1.0, y+.04, 1.66), 'gris', .006)
                P.tube([S(1.0, d_+.42, 1.85), S(.98, d_+R*.96, 1.45), S(.95, d_+R*.99, .62), S(.82, d_+R*.72, .10)], .017, 6, 'acero', bend=.14)
            P.cyl(S(.80, 3.0, .42), S(.80, 11.0, .42), .018, 6, 'gris')
        P.box(S(.55, 11.55, 1.10), S(1.0, 14.0, 1.70), 'bastidor', 0); P.prism([(s*.3, .72), (s*.75, .72), (s*1.0, 1.14), (s*.3, 1.14)], 'y', 11.75, 13.2, 'bastidor')
        # ---- placa de las guias, que cuelga de la plataforma, guias de la cruceta y soporte de la corredera
        P.prism([(s*.60, 2.06), (s*1.50, 2.06), (s*1.50, .52), (s*1.42, .43), (s*1.02, .43), (s*1.02, .55), (s*1.32, .55), (s*1.38, .62), (s*1.38, 1.24), (s*.60, 1.24)], 'y', 3.73, 3.775, 'negro'); P.prism([(s*1.485, 2.0), (s*1.51, 2.0), (s*1.51, .52), (s*1.43, .418), (s*1.05, .418), (s*1.05, .44), (s*1.42, .44), (s*1.485, .52)], 'y', 3.70, 3.80, 'gris')
        for z in (1.165, .665): P.box(S(XCI-.055, 1.95, z-.035), S(XCI+.055, 3.76, z+.035), 'biela', .004)
        P.prism([(3.76, 1.92), (4.10, 1.70), (4.30, 1.66), (4.30, 1.50), (4.10, 1.46), (3.76, 1.30)], 'x', s*1.30, s*1.335, 'gris'); P.cyl(S(1.19, *PCO), S(1.36, *PCO), .045, 12, 'acero'); P.lathe(S(1.335, *PCO), (s, 0, 0), [(.075, 0), (.075, .03), (0, .03)], 12, 'rojo') if d2 else None
        P.box(S(1.19, 2.06, ZVA-.055), S(1.31, 2.40, ZVA+.055), 'gris', .006); P.box(S(1.17, 3.20, ZVA-.06), S(1.33, 3.32, ZVA+.05), 'gris', .008); P.box(S(1.20, 3.26, ZVA+.04), S(1.30, 3.32, 2.06), 'gris', .003)
    for d_ in (-.6, 3.3, 5.24, 7.42, 9.6, 11.3, 15.3): P.box((-.56, d_-.05, .80 if d_ > 0 else 1.0), (.56, d_+.05, 1.34), 'bastidor', 0)
    P.box((-1.42, 15.42, 1.06), (1.42, 15.60, 1.72), 'negro', .01); P.box((-1.05, 15.55, .92), (1.05, 15.66, 1.36), 'negro', .01); P.box((-.05, 15.5, 1.0), (.05, ENG, 1.08), 'gris', .01); P.box((-1.20, 15.60, 1.74), (1.20, 16.02, 1.765), 'gris', .004)
    if d1: [P.lathe((x, 15.66, z), (0, 1, 0), [(.016, 0), (.012, .010), (0, .013)], 6, 'negro') for x in np.linspace(-.98, .98, 13) for z in (.96, 1.32)]

# ================= RUEDAS =================
def llanta(P, s, r, ri, col='rueda'):
    """aro con pestana y perfil de rodadura, cerrado"""
    q = [(ri, .775), (ri, .895), (ri+.045, .900), (ri+.05, .912), (r-.012, .914), (r-.002, .905), (r, .845), (r+.012, .815), (r+.030, .806), (r+.030, .790), (r+.014, .778), (ri, .775)] if P.lv == 0 else [(ri, .775), (ri, .90), (ri+.05, .912), (r-.002, .905), (r, .845), (r+.030, .806), (r+.028, .79), (r-.01, .778), (ri, .775)] if P.lv == 1 else [(ri, .905), (r, .905), (r+.03, .80), (ri, .905)]
    k = len(P.c); n = P.sg(56 if r > .7 else 40); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in q], 56 if r > .7 else 40, col, False)
    a, b, c = ((3, 5, 8), (2, 3, 5), (0, 1, 2))[P.lv]; P.c[k+a*n:k+b*n] = ['llanta']*((b-a)*n); P.c[k+b*n:k+c*n] = ['pulido']*((c-b)*n)
def radios(P, s, n, r0, r1, w0, w1, ph=0):
    for i in range(n):
        a = 2*pi*i/n+ph; e = V((0, -sin(a), cos(a))); t = V((0, cos(a), sin(a)))
        if P.lv == 2: [lamina(P, [V((s*x, 0, 0))+e*r+t*w for r, w in ((r0, w0), (r0, -w0), (r1, -w1), (r1, w1))], 'rueda', (s*o, 0, 0)) for x, o in ((.86, 1),)]; continue
        sec = lambda r, w, g: [V((s*(.845+q), 0, 0))+e*r+t*p for p, q in (((-w, 0), (-w*.5, g), (w*.5, g), (w, 0), (w*.5, -g), (-w*.5, -g)) if P.lv == 0 else ((-w, 0), (0, g), (w, 0), (0, -g)))]; P.loft([sec(r0, w0, .046), sec(r1, w1, .034)], 'rueda', caps=False)
def eje_motor(P, principal=False):
    for s, f in ((-1, 0), (1, pi/2)):                                   # la derecha lleva la manivela abajo; la izquierda va calada a 90 grados
        q = lambda x, p: V((s*x, *giro(f, p))); X = (s, 0, 0); llanta(P, s, R, .805); radios(P, s, 18, .17, .81, .036, .026)
        P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in (((0, .76), (.20, .76), (.215, .80), (.205, .93), (.17, .955), (0, .955)) if P.lv == 0 else ((.215, .79), (.205, .93), (.17, .955), (0, .955)) if P.lv == 1 else ((.21, .80), (.18, .955), (0, .955)))], 22, 'rueda'); P.lathe((s*.955, 0, 0), X, [(.115, 0), (.112, .008), (.022, .010), (.018, .016), (0, .016)], 18, 'rojo')
        if P.lv < 2: P.cyl(q(.80, (0, -MAN)), q(.965, (0, -MAN)), .125, 16, 'rueda')
        P.prism([giro(f, p) for p in ((-.13, 0), (-.10, -MAN), (.10, -MAN), (.13, 0))], 'x', s*.805, s*.945, 'rueda'); P.lv < 2 and P.cyl(q(.95, (0, -MAN)), q(1.185 if principal else 1.075, (0, -MAN)), .07 if principal else .055, 12, 'pulido')
        h = .40 if principal else .56; a = math.acos(h/.81); m = (12, 8, 4)[P.lv]; P.prism([giro(f, (.81*sin(-a+2*a*i/m), .81*cos(-a+2*a*i/m))) for i in range(m+1)], 'x', s*.80, s*.895, 'rueda', .006 if P.lv == 0 else 0)
        if principal:                                                   # contramanivela
            c = [giro(f, (0, -MAN)), giro(f, EXC)]; P.viga((s*1.215, *c[0]), (s*1.215, *c[1]), .10, .05, X, 'biela', .008); P.cyl((s*1.18, *c[0]), (s*1.245, *c[0]), .085, 14, 'biela'); P.cyl((s*1.185, *c[1]), (s*1.32, *c[1]), .045, 12, 'pulido')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .11, 14, 'polvo')
def eje_libre(P, r, n, pasa=False):
    """rueda de radios de los bogies de la maquina, o de disco si n = 0 (tender)"""
    for s in (1, -1):
        llanta(P, s, r, r-.115)
        if n: radios(P, s, n, .11, r-.11, .036, .026, .15); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in (((0, .76), (.135, .76), (.14, .80), (.13, .945), (0, .945)) if P.lv == 0 else ((.14, .79), (.13, .945), (0, .945)))], 18, 'rueda'); P.lathe((s*.945, 0, 0), (s, 0, 0), [(.085, 0), (.08, .008), (0, .010)], 16, 'rojo') if not pasa else None
        else: P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((0, .77), (.14, .77), (.16, .80), (r-.12, .81), (r-.12, .84), (.17, .85), (.15, .93), (0, .93))], 22, 'rueda'); [P.lathe((s*.846, .27*cos(a), .27*sin(a)), (s, 0, 0), [(.035, 0), (.035, .004), (0, .004)], 10, 'mate') for a in np.arange(4)*pi/2] if P.lv == 0 else None
        if pasa: P.cyl((s*.92, 0, 0), (s*1.10, 0, 0), .075, 10, 'acero')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .085, 12, 'polvo')

# ================= BIELAS =================
def canal(P, s, a, b, h0, h1, x0, x1):
    """barra de biela de a a b a lo largo de d, con el canal pintado de rojo"""
    P.loft([[V((s*x, d, z*h)) for x, z in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))] for d, h in ((a, h0), (b, h1))], 'biela')
    if P.lv < 2: lamina(P, [(s*(x1+.0015), a+.03, -h0*.62), (s*(x1+.0015), b-.03, -h1*.62), (s*(x1+.0015), b-.03, h1*.62), (s*(x1+.0015), a+.03, h0*.62)], 'rojo', (s, 0, 0))
def ojo(P, s, d, z, r, x0, x1, tapa='rojo'): P.cyl((s*x0, d, z), (s*x1, d, z), r, 16, 'biela', bev=.004 if P.lv == 0 else 0); P.lathe((s*x1, d, z), (s, 0, 0), [(r*.55, 0), (r*.5, .006), (0, .007)], 12, tapa) if P.lv < 2 else None
def acople(P, s):
    D = [d-DM[0] for d in DM]; x0, x1 = .985, 1.055
    for i, d in enumerate(D):
        P.box((s*x0, d-.125, -.105), (s*(x1+.012), d+.125, .105), 'bronce', .012); P.lathe((s*(x1+.012), d, 0), (s, 0, 0), [(.075, 0), (.07, .014), (.035, .018), (0, .018)], 16, 'biela') if i != 1 else None
        if P.lv < 2: P.box((s*(x0+.01), d-.035, .10), (s*(x1), d+.035, .17), 'bronce', .006)
    for a, b in zip(D, D[1:]): canal(P, s, a+.12, b-.12, .062, .062, x0+.005, x1)
    if P.lv < 2: [P.cyl((s*(x0-.004), d, 0), (s*(x1+.018), d, 0), .052, 12, 'biela') for d in (D[1]+.22, D[2]-.22 if 0 else D[2]+.22)]
def motriz(P, s):
    x0, x1 = 1.09, 1.17; canal(P, s, .10, BIE-.16, .062, .088, x0, x1); ojo(P, s, 0, 0, .085, x0-.005, x1+.01); P.box((s*(x0-.008), BIE-.19, -.14), (s*(x1+.010), BIE+.15, .14), 'biela', .014); P.lathe((s*(x1+.010), BIE, 0), (s, 0, 0), [(.10, 0), (.10, .008), (0, .008)], 18, 'bronce')
    if P.lv == 0: P.cyl((s*1.13, BIE-.03, .14), (s*1.13, BIE-.03, .20), .035, 10, 'laton'); [P.bolt((s*(x1+.010), BIE-.16+.27*i, .09*j), (s, 0, 0), .016, 'acero') for i in (0, 1) for j in (-1, 1)]
def cruceta(P, s):
    P.prism([(-.20, .19), (.20, .19), (.20, .12), (.11, .06), (.11, -.06), (.20, -.12), (.20, -.255), (-.20, -.255), (-.20, -.12), (-.12, -.06), (-.12, .06), (-.20, .12)], 'x', s*(XCI-.085), s*(XCI-.055), 'gris'); P.prism([(-.20, .19), (.20, .19), (.20, .12), (.11, .05), (.11, -.05), (.20, -.12), (.20, -.255), (-.20, -.255), (-.20, -.12), (-.12, -.05), (-.12, .05), (-.20, .12)], 'x', s*(XCI+.055), s*(XCI+.085), 'gris')
    for z in (.155, -.225): P.box((s*(XCI-.07), -.20, z-.032), (s*(XCI+.07), .20, z+.032), 'gris', .004)
    P.cyl((s*(XCI-.10), 0, 0), (s*(XCI+.105), 0, 0), .06, 14, 'acero'); P.cyl((s*XCI, -.06, 0), (s*XCI, -1.12, 0), .05, 14, 'pulido'); P.cyl((s*XCI, -.05, 0), (s*XCI, -.20, 0), .075, 14, 'gris')
    if P.lv < 2: P.box((s*(XCI+.085), -.02, -.38), (s*(XCI+.105), .06, -.02), 'gris', .004); P.cyl((s*(XCI+.08), .02, -.35), (s*1.285, .02, -.35), .024, 10, 'acero')
def excentrica(P, s): x0, x1 = 1.262, 1.305; canal(P, s, .07, BEX-.06, .036, .042, x0, x1); ojo(P, s, 0, 0, .055, x0-.004, x1+.008); ojo(P, s, BEX, 0, .075, x0-.006, x1+.012)
def corredera(P, s):
    ar = [(.055*u-.10*(z/.40)**2+.10*0, z) for u, zz in ((1, np.linspace(-.42, .36, (9, 5, 3)[P.lv])), (-1, np.linspace(.36, -.42, (9, 5, 3)[P.lv]))) for z in zz]
    P.prism([(y+.10*(1 if z < -.30 else (z/.40)**2 if z < 0 else 0), z) for y, z in ar], 'x', s*1.205, s*1.25, 'gris'); P.cyl((s*1.20, 0, -BCO), (s*1.31, 0, -BCO), .035, 12, 'acero'); [P.lathe((s*1.25, -.05*(z > 0), z), (s, 0, 0), [(.024, 0), (.024, .002), (0, .002)], 10, 'mate') for z in (.22, -.24)] if P.lv == 0 else None
def radio(P, s): P.viga((s*1.155, .0, 0), (s*1.155, 1.38, 0), .07, .035, (s, 0, 0), 'biela', .005); ojo(P, s, 0, 0, .05, 1.13, 1.235); ojo(P, s, 1.38, 0, .055, 1.13, 1.20)
def palanca(P, s): L = ZPA-ZBA; P.loft([[V((s*x, y, z)) for x, y in ((1.24, -w), (1.275, -w), (1.275, w), (1.24, w))] for z, w in ((.03, .04), (-.16, .05), (-.30, .034), (-L, .026))], 'biela'); ojo(P, s, 0, -.11, .045, 1.232, 1.283); ojo(P, s, 0, -L, .04, 1.232, 1.283)
def bieleta(P, s): P.viga((s*1.30, 0, 0), (s*1.30, BUN, 0), .042, .022, (s, 0, 0), 'biela', .004); [ojo(P, s, d, 0, .042, 1.284, 1.318) for d in (0, BUN)]
def vastago(P, s): P.box((s*1.215, -.62, -.026), (s*1.29, .50, .026), 'biela', .005) if 0 else P.box((s*1.285, -.55, -.030), (s*1.325, .58, .030), 'biela', .005); P.cyl((s*1.20, 0, 0), (s*1.33, 0, 0), .032, 10, 'acero')
PIEZAS = {'Acople': acople, 'Motriz': motriz, 'Cruceta': cruceta, 'Excentrica': excentrica, 'Corredera': corredera, 'Radio': radio, 'Palanca': palanca, 'Bieleta': bieleta, 'Vastago': vastago}

# ================= BOGIES DE LA MAQUINA =================
def bogie_del(P):
    d1 = P.lv == 0; d2 = P.lv < 2
    for s in (1, -1):
        P.prism([(-.32, .34), (-.32, .62), (.45, .62), (.75, .80), (1.61, .80), (1.91, .62), (2.68, .62), (2.68, .34), (1.9, .30), (.45, .30)], 'x', s*.58, s*.66, 'bastidor', .006 if d1 else 0)
        if d2:
            for d_ in BD: P.box((s*.66, d_-.16, .33), (s*.72, d_+.16, .66), 'gris', .006)
            for k in range(6 if d1 else 2): w = .62-.085*k; P.box((s*.67, 1.18-w, .60-.022*k), (s*.75, 1.18+w, .618-.022*k), 'gris', 0)
            P.viga((s*.70, .95, .24), (s*.70, 1.41, .24), .05, .03, (s, 0, 0), 'gris')
            for e, d_ in ((-1, BD[0]), (1, BD[1])): y = d_-e*(RB+.05); P.box((s*.77, y-.035, .36), (s*.88, y+.035, .64), 'polvo', .01)
    for d_ in (-.28, 1.18, 2.62): P.box((-.60, d_-.08, .42), (.60, d_+.08, .60), 'bastidor', 0)
    P.cyl((0, 1.18, .55), (0, 1.18, .95), .20, 14, 'bastidor')
def bogie_tra(P):
    d1 = P.lv == 0; d2 = P.lv < 2; bv = .008 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); q = [(15.52, .30), (15.42, .50), (15.30, .66), (15.20, .96), (15.13, 1.09), (15.03, 1.145), (14.63, 1.16), (14.54, 1.11), (14.49, 1.01), (13.79, .99), (13.73, 1.11), (13.66, 1.15), (13.12, 1.16), (13.02, 1.08), (12.91, .88), (12.80, .70), (12.68, .62), (12.27, .59), (12.23, .24), (13.05, .23), (15.42, .24)]; P.prism(q, 'x', s*1.18, s*1.24, 'bastidor', bv)
        if d2: P.tube([(s*1.245, a, b) for a, b in q], .014, 5, 'bastidor')
        for d_ in BT:
            if d2: P.prism([(d_-.24, .25), (d_-.24, .70), (d_-.20, .765), (d_+.20, .765), (d_+.24, .70), (d_+.24, .25), (d_+.19, .25), (d_+.19, .70), (d_-.19, .70), (d_-.19, .25)], 'x', s*1.24, s*1.275, 'gris', .004 if d1 else 0); P.box((s*1.235, d_-.17, .27), (s*1.26, d_+.17, .68), 'negro', .006)
            P.lathe((s*1.25, d_, RB), X, [(.155, 0), (.155, .05), (.135, .075), (.09, .095), (.05, .10), (0, .10)] if d2 else [(.15, 0), (.10, .09)], 20, 'gris'); [P.bolt((s*1.325, d_+.118*cos(a), RB+.118*sin(a)), X, .014, 'gris') for a in np.arange(6)*pi/3+.3] if d1 else None
        if d2:
            for a, b, c, d in ((13.87, .64, 14.33, .86), (12.45, .32, 12.95, .50)): P.box((s*1.238, a, b), (s*1.243, c, d), 'mate', 0)
            P.lathe((s*1.24, 14.10, .52), X, [(.085, 0), (.085, .03), (.05, .045), (.05, .06), (0, .06)], 16, 'gris'); [P.cyl((s*1.22, d_, .98), (s*1.22, d_, 1.12), .035, 8, 'gris') for d_ in (13.92, 14.36, 12.6)]
            P.lathe((s*1.24, 15.02, .92), X, [(.03, 0), (.03, .01), (0, .012)], 10, 'gris'); P.box((s*1.19, 13.80, 1.02), (s*1.30, 14.48, 1.07), 'gris', .006)
    for d_ in (12.35, 14.10, 15.35): P.box((-1.19, d_-.08, .34), (1.19, d_+.08, .62), 'bastidor', 0)
    P.box((-.50, 12.3, .62), (.50, 15.3, .90), 'bastidor', 0); P.cyl((0, 14.10, .85), (0, 14.10, 1.05), .22, 12, 'bastidor')
def con(f, *a): return lambda P: f(P, *a)

# ================= TENDER =================
XR, ZT0, ZT1, ZTA = .34, 1.57, 3.50, 3.81                               # radio de las esquinas traseras, bajo y alto del costado, y techo de la tolva
DTR = 24.24                                                             # testero trasero
PERF = [(16.25, 1.88), (16.25, 2.94), (16.70, 2.94), (16.84, 2.98), (16.93, 3.08), (16.96, 3.22), (16.96, 3.40), (16.99, 3.47), (17.06, 3.50), (21.88, 3.50), (21.97, 3.46), (22.04, 3.38), (22.62, 2.86), (22.72, 2.77), (22.88, 2.72), (DTR-XR, 2.72), (DTR-XR, ZT0), (17.24, ZT0), (17.12, 1.60), (17.03, 1.70), (16.96, 1.81), (16.88, 1.86), (16.76, 1.88)]
def caja_t(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OT, 0)); pf = PERF if lv < 2 else [PERF[i] for i in (0, 1, 2, 5, 8, 9, 14, 15, 16, 17, 21)]; n = (8, 5, 3)[lv]
    for s in (1, -1):
        C.panel(pf, [], lambda d, z: (s*XT, d, z), (s, 0, 0), tex.uv_ten)
        for i in range(n):                                              # esquina redondeada
            q = [(a, z) for a, z in ((pi/2*i/n, ZT0), (pi/2*(i+1)/n, ZT0), (pi/2*(i+1)/n, 2.72), (pi/2*i/n, 2.72))]; C.cara([(s*(XT-XR+XR*cos(a)), DTR-XR+XR*sin(a), z) for a, z in q], [(s*cos(a), sin(a), 0) for a, _ in q], [tex.uv_ten(DTR-XR+XR*a, z) for a, z in q])
    x = XT-XR; C.panel([(x, ZT0), (x, 2.72), (-x, 2.72), (-x, ZT0), (-1.06, ZT0), (-1.06, 1.93), (-1.0, 2.0), (1.0, 2.0), (1.06, 1.93), (1.06, ZT0)], [], lambda a, z: (a, DTR, z), (0, 1, 0), lambda a, z: tex.uv_tra(-a, z)); return malla(C, 'Caja')
def tender(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; X1 = XT-.02
    # ---- tolva de fuel: faldones inclinados, techo con trampillas y pared trasera
    sec = lambda d: [V((x, d, z)) for x, z in ((-XT+.01, 3.42), (-XT+.01, 3.505), (-1.22, ZTA), (1.22, ZTA), (XT-.01, 3.505), (XT-.01, 3.42))]
    P.loft([sec(17.42), sec(21.86), [p+V((0, .10 if p.z < 3.6 else -.06, 0)) for p in sec(21.90)]], 'visera'); P.box((-1.19, 17.46, ZTA), (1.19, 21.70, ZTA+.012), 'cubierta', 0)
    P.box((-XT+.02, 17.24, 1.62), (XT-.02, 17.44, 3.43), 'negro', 0); lamina(P, [(-X1, 21.94, 2.66), (X1, 21.94, 2.66), (X1, 21.94, 3.46), (-X1, 21.94, 3.46)], 'negro', (0, 1, 0)); P.box((-X1, 21.90, 2.60), (X1, DTR-.36, 2.66), 'negro', 0); P.box((-XT+XR, 23.7, 2.60), (XT-XR, DTR-.02, 2.66), 'negro', 0)
    for s in (1, -1):
        X = V((s, 0, 0)); S = lambda x, d, z: V((s*x, d, z)); n = (8, 5, 3)[lv]
        # ---- cara de dentro de los costados y ribetes
        lamina(P, [S(XT-.012, d, z) for d, z in PERF[:9]+[(17.24, 3.50), (17.24, 1.88)]], 'interior', -X); lamina(P, [S(XT-.012, d, z) for d, z in ((21.94, 2.66), (DTR-XR, 2.66), (DTR-XR, 2.72), (22.88, 2.72), (22.62, 2.86), (22.04, 3.38), (21.94, 3.47))], 'negro', -X)
        cor = [S(XT-.004, *p) for p in PERF[13:16]]+[S(XT-XR+(XR-.004)*cos(a), DTR-XR+(XR-.004)*sin(a), 2.72) for a in np.linspace(0, pi/2, n+1)][1:]+[V((0, DTR-.004, 2.72))]; P.tube([S(XT-.004, *p) for p in PERF[9:13]]+cor, .014, 6, 'verdeo'); P.tube([S(XT-.004, *p) for p in PERF[1:9]], .014, 6, 'verdeo') if d2 else None
        # ---- filete rojo: borde de abajo, subida de la escalera y bajada de los extremos
        bajo = [(DTR-.02, 1.545), (17.26, 1.545), (17.11, 1.575), (17.01, 1.685), (16.93, 1.80), (16.82, 1.855), (16.24, 1.855)]; alto_ = [(a, b+(.045 if i else .03)) for i, (a, b) in enumerate(bajo)]
        P.loft([[S(x, a, b) for x, (a, b) in ((XT-.01, p), (XT+.035, p), (XT+.035, q), (XT-.01, q))] for p, q in zip(bajo, alto_)], 'rojo'); P.box(S(XT-.02, 16.22, .88), S(XT+.035, 16.29, 1.88), 'rojo', .004); P.box(S(XT-.02, DTR-.04, .84), S(XT+.035, DTR+.04, 1.575), 'rojo', .004); P.tube([S(XT+.045, DTR-.5, 1.565), S(XT+.045, 17.28, 1.565), S(XT+.045, 17.10, 1.61), S(XT+.045, 16.92, 1.83), S(XT+.045, 16.30, 1.875)], .016, 7, 'rojo', bend=.08) if d2 else None
        rotulos(P, s, 20.0, 2.70, 20.0, 2.30, 18.14, 1.93, 20.0, 1.80, XT)
        q = [S(XT-XR+(XR+.003)*cos(a), DTR-XR+(XR+.003)*sin(a), 0) for a in np.linspace(.15, pi/2, n+1)]          # aviso de la catenaria, pegado a la esquina
        for i in range(n): u0, u1 = ((i/n, (i+1)/n) if s < 0 else (1-i/n, 1-(i+1)/n))[::1]; lamina(P, [q[i]+UP*1.93, q[i+1]+UP*1.93, q[i+1]+UP*2.33, q[i]+UP*2.33], '#uv', q[i]-S(XT-XR, DTR-XR, 0), [tex.uv_rect(tex.RECT['cat'], a, b) for a, b in ((1-u0, 0), (1-u1, 0), (1-u1, 1), (1-u0, 1))])
        # ---- faldon oscuro de abajo, bastidor y estribos
        P.prism([(s*.60, 1.55), (s*1.49, 1.55), (s*1.47, 1.42), (s*1.38, 1.27), (s*1.20, 1.18), (s*.60, 1.16)], 'y', 17.25, DTR-.05, 'bastidor'); P.box(S(.62, 16.3, 1.0), S(.78, DTR, 1.20), 'bastidor', 0)
        for z in (.50, .98, 1.46): P.box(S(1.22, 16.40, z-.012), S(1.55, 16.74, z+.012), 'gris', .003)
        for d_ in (16.46, 16.68): P.viga(S(1.38, d_, 1.84), S(1.38, d_, .50), .03, .012, X, 'negro')
        for z in (.52, .98, 1.40) if d2 else (.52,): P.box(S(1.12, DTR+.02, z-.012), S(1.50, DTR+.30, z+.012), 'gris', .003)
        P.viga(S(1.31, DTR+.03, 1.5), S(1.31, DTR+.03, .50), .28, .015, (0, 1, 0), 'negro')
        if d2:
            P.tube([S(1.50, 16.29, 1.95), S(1.56, 16.29, 1.98), S(1.56, 16.29, 2.86), S(1.50, 16.29, 2.90)], .015, 7, 'negro', bend=.03); P.tube([S(1.47, DTR+.02, 1.10), S(1.50, DTR+.10, 1.12), S(1.50, DTR+.10, 2.05), S(1.44, DTR-.08, 2.08)], .014, 7, 'negro', bend=.05)
            P.tube([S(XT+.02, 17.86, 3.52), S(XT+.02, 17.86, 1.60)], .012, 6, 'verdeo'); P.cyl(S(XT+.03, 17.36, 1.62), S(XT+.03, 17.36, 2.58), .017, 8, 'laton')
            for z in (1.66, 1.98, 2.28): P.cyl(S(XT, 17.36, z), S(XT+.07, 17.36, z), .020, 8, 'bronce'); P.box(S(XT+.05, 17.38, z-.012), S(XT+.07, 17.49, z+.012), 'rojo', .004)
            for d_ in (17.95, 19.6): P.lathe(S(1.36, d_, 3.80), (0, 1, 0), [(.035, -.012), (.085, -.012), (.085, .012), (.035, .012), (.035, -.012)], 14, 'visera', False)          # orejas de izado
            for d_ in (18.7, 20.6, 21.6): P.tube([S(1.0, d_, ZTA), S(1.0, d_, 3.96), S(1.0, d_+.10, 3.98), S(1.0, d_+.10, 3.88)], .012, 6, 'negro', bend=.04)
            for d_ in (17.9, 19.0, 20.1, 21.2): P.cyl(S(XT-.005, d_, 3.40), S(XT-.005, d_, 3.52), .014, 6, 'negro')
            P.tube([S(1.42, 17.2, 1.32), S(1.42, 20.4, 1.24), S(1.42, 24.0, 1.32)], .018, 6, 'tubo')
        tope(P, s*.975, TOPE_T, 1, 'negro')
        # ---- faroles traseros, portasenales rojos y tubos del testero
        farol(P, (s*1.02, DTR+.24, 2.58), .105, 1, 'verdeo', .22)
        if d2:
            c = S(1.27, DTR-.04, 2.78); P.box(c+V((-.07, -.02, -.03)), c+V((.07, .02, 0)), 'rojo', .004); [P.box(c+V((x-.014, -.02, -.03)), c+V((x+.014, .02, .16)), 'rojo', .004) for x in (-.06, .06)]; P.viga(S(1.27, DTR+.03, 2.70), S(1.23, DTR+.03, 2.52), .05, .02, (0, 1, 0), 'rojo')
            P.tube([S(.62, DTR+.025, 2.57), S(.62, DTR+.025, 2.07), S(.98, DTR+.025, 2.07), S(1.13, DTR+.025, 1.94), S(1.13, DTR+.025, 1.58)], .012, 6, 'verdeo', bend=.12)
    # ---- techo de la tolva: trampillas, asideros y boca de llenado; asas altas de la escalera trasera
    for a, b in ((17.75, 19.25), (19.45, 20.95)):
        P.box((-.95, a, ZTA+.01), (.95, b, ZTA+.05), 'cubierta', .006)
        if d2: [P.tube([(x-.09, a+.12, ZTA+.045), (x-.09, a+.12, ZTA+.09), (x+.09, a+.12, ZTA+.09), (x+.09, a+.12, ZTA+.045)], .009, 5, 'negro', bend=.02) for x in (-.6, 0, .6)]; [P.box((x-.05, b-.02, ZTA+.03), (x+.05, b+.06, ZTA+.07), 'visera', .004) for x in (-.6, .6)]
    P.lathe((.15, 21.35, ZTA), UP, [(.30, 0), (.30, .06), (.33, .065), (.33, .085), (.10, .13), (0, .135)], 24, 'visera'); P.tube([(-.35, 17.62, ZTA), (-.35, 17.62, 4.0), (-.28, 17.55, 4.06), (-.2, 17.55, 4.0), (-.2, 17.62, 3.92)], .022, 7, 'negro', bend=.05) if d2 else None
    if d2: [P.tube([(x, 22.0, 2.68), (x, 22.0, 4.20), (x+.19, 22.0, 4.20), (x+.19, 22.0, 3.62)], .015, 7, 'tubo', bend=.09) for x in (-.02, .36)]; [P.cyl((-.02, 22.0, z), (.36, 22.0, z), .012, 6, 'tubo') for z in np.arange(2.85, 3.6, .24)]
    for x0, x1, d0, d_, z in ((-1.15, -.42, 21.95, 22.48, 3.36), (.55, 1.30, 22.25, 22.80, 3.22)): P.box((x0, d0, 2.66), (x1, d_, z), 'negro', .01); P.box((x0-.025, d0-.02, z-.02), (x1+.025, d_+.025, z+.015), 'visera', .006)
    P.cyl((-.55, 23.12, 2.94), (1.10, 23.12, 2.94), .25, 24, 'negro', bev=.04 if d2 else 0); P.lathe((-.98, 22.86, 2.66), UP, [(.17, 0), (.15, .10), (.09, .34), (.09, .46), (.13, .48), (.13, .54), (.06, .56), (.06, .68), (0, .69)] if d2 else [(.15, 0), (.09, .4), (.06, .68)], 14, 'negro')
    if d2: [P.box((x-.03, 22.94, 2.66), (x+.03, 23.30, 2.76), 'negro', 0) for x in (-.2, .75)]; P.tube([(-.98, 22.86, 3.24), (-.35, 22.86, 3.26), (-.1, 22.0, 3.26)], .03, 8, 'negro', bend=.12)
    # ---- trasera: traviesa negra con remaches, bajo del tanque, enganche y luz de cola
    P.box((-1.50, DTR-.10, .78), (1.50, DTR+.02, 1.46), 'negro', .006); P.box((-1.30, 23.6, 1.40), (1.30, DTR-.10, 2.06), 'negro', 0); P.box((-1.47, DTR-.40, 1.46), (1.47, DTR+.02, 1.56), 'negro', .004); P.tube([(-1.06, DTR+.005, 1.56), (-1.06, DTR+.005, 1.93), (-1.0, DTR+.005, 2.0), (1.0, DTR+.005, 2.0), (1.06, DTR+.005, 1.93), (1.06, DTR+.005, 1.56)], .012, 5, 'verde', bend=.03) if d2 else None; P.tube([(-1.30, DTR+.025, 2.57), (1.30, DTR+.025, 2.57)], .013, 6, 'verde'); enganche(P, DTR+.02, 1); farol(P, (.52, DTR+.12, 1.72), .10, 1, 'negro', .20)
    if d1: [P.lathe((x, DTR+.019, z), (0, 1, 0), [(.016, 0), (.012, .010), (0, .013)], 6, 'negro') for x in np.linspace(-1.42, 1.42, 21) for z in (.84, 1.40)]
    # ---- frente: pared con puertas de los cofres, plataforma y bastidor central
    P.box((-XT+.03, 16.24, 1.80), (XT-.03, 17.3, 1.86), 'negro', 0); lamina(P, [(-X1, 17.236, 1.86), (X1, 17.236, 1.86), (X1, 17.236, 3.45), (-X1, 17.236, 3.45)], 'interior', (0, -1, 0)); P.box((-1.40, 16.28, 1.06), (1.40, 16.40, 1.80), 'negro', .01); P.box((-.05, ENG, 1.0), (.05, 16.3, 1.08), 'gris', .01)
    if d2: [P.box((x-.30, 17.20, 1.95), (x+.30, 17.24, 2.75), 'visera', .01) for x in (-1.05, -.35, .35, 1.05)]; [P.box((x+.20, 17.18, 2.30), (x+.24, 17.21, 2.42), 'laton', .003) for x in (-1.05, -.35, .35, 1.05)]; P.lathe((.62, 16.62, 1.86), UP, [(.02, 0), (.02, .75), (.16, .75), (.16, .775), (0, .775)], 14, 'negro')
    P.box((-.62, 16.35, .96), (.62, DTR-.05, 1.16), 'mate', 0); P.box((-1.18, 19.2, .62), (1.18, 20.75, 1.18), 'bastidor', .01) if d2 else None
def bogie_ten(P):
    """bogie de caja remachada con ballestas sobre las cajas de grasa. Origen en el pivote"""
    d1 = P.lv == 0; d2 = P.lv < 2; H = (TE[1]-TE[0])/2; bv = .006 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-H-.42, .30), (-H-.42, .72), (H+.42, .72), (H+.42, .30), (H+.19, .30), (H+.19, .66), (H-.19, .66), (H-.19, .26), (-H+.19, .26), (-H+.19, .66), (-H-.19, .66), (-H-.19, .30)], 'x', s*1.02, s*1.07, 'gris', bv); P.box((s*1.07, -.38, .24), (s*1.10, .38, .76), 'gris', bv); P.box((s*1.0, -H-.45, .72), (s*1.12, H+.45, .77), 'gris', bv)
        if d1: [P.lathe((s*1.10, x, z), X, [(.015, 0), (.011, .009), (0, .012)], 6, 'gris') for x in (-.32, -.16, .16, .32) for z in (.30, .42, .54, .70)]; [P.lathe((s*1.07, e*(H+.34), z), X, [(.015, 0), (.011, .009), (0, .012)], 6, 'gris') for e in (-1, 1) for z in (.36, .47, .58)]
        for y in (-H, H):
            P.box((s*1.0, y-.165, .32), (s*1.12, y+.165, .67), 'negro', bv); P.lathe((s*1.12, y, RTE), X, [(.13, 0), (.13, .05), (.115, .075), (.075, .10), (0, .105)] if d2 else [(.13, 0), (.09, .10)], 18, 'gris'); P.box((s*1.13, y-.10, .62), (s*1.25, y+.10, .67), 'gris', bv)
            if d2:                                                      # ballesta invertida, con las hojas a la vista
                for k in range(7 if d1 else 1): w = .47-.058*k if d1 else .42; P.box((s*1.08, y-w, 1.02-.035*k-.031), (s*1.17, y+w, 1.02-.035*k), 'gris', 0)
                if not d1: P.prism([(y-.42, .99), (y+.42, .99), (y+.10, .77), (y-.10, .77)], 'x', s*1.08, s*1.17, 'gris')
                P.box((s*1.07, y-.05, .67), (s*1.18, y+.05, 1.04), 'gris', bv); [P.cyl((s*1.125, y+e*.45, .74), (s*1.125, y+e*.45, 1.10), .018, 8, 'gris') for e in (-1, 1)]; P.prism([(y-.22, 1.03), (y+.22, 1.03), (y+.19, 1.12), (y+.10, 1.18), (y-.10, 1.18), (y-.19, 1.12)], 'x', s*1.04, s*1.06, 'gris')
            else: P.prism([(y-.45, 1.02), (y+.45, 1.02), (y+.10, .72), (y-.10, .72)], 'x', s*1.08, s*1.17, 'gris')
            if d2: e = 1 if y < 0 else -1; P.box((s*.77, y+e*(RTE+.02), .36), (s*.90, y+e*(RTE+.09), .66), 'polvo', bv); P.viga((s*.98, y+e*(RTE+.08), .30), (s*.98, y+e*(RTE+.08), .95), .05, .02, X, 'gris')
    for y in (-H-.36, 0, H+.36): P.box((-1.03, y-.09, .40 if y else .34), (1.03, y+.09, .66), 'bastidor', 0)
    P.cyl((0, 0, .6), (0, 0, .97), .22, 14, 'bastidor')

# ================= MONTAJE =================
REPOSO = math.radians(52)                                               # giro de los ejes acoplados en el modelo parado
def pistas(o, name, fr):
    """clip con posicion y giro sobre X: fr = [(cuadro, (x, y, z), angulo)]"""
    act = bpy.data.actions.new(f'{name}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; l0, r0 = o.location.copy(), o.rotation_euler.copy(); mueve = max((V(p)-V(fr[0][1])).length for _, p, _ in fr) > 1e-5; gira = max(abs(a-fr[0][2]) for *_, a in fr) > 1e-5
    for t, p, a in fr:
        if mueve: o.location = p; o.keyframe_insert('location', frame=t)
        if gira: o.rotation_euler = (a, 0, 0); o.keyframe_insert('rotation_euler', frame=t)
    for kp in [kp for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves for kp in fc.keyframe_points]: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.action_slot = slot; tr.mute = True; o.location, o.rotation_euler = l0, r0
def vehiculo(raiz, orig, caja_, fijas, moviles):
    """monta un vehiculo. moviles(root, pieza, copia, lv) cuelga lo que se mueve y devuelve los clips"""
    def montar(lv):
        sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link; T = Matrix.Translation((0, -orig, 0))
        def vacio(n, t=.3): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
        def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
        def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
        root = vacio(raiz, 2); cj = caja_(lv); P, G = P3(lv), P3(lv); P.M = G.M = T
        for f in fijas: f(P, G)
        det = objeto(P, 'Detalles'); cr = [objeto(G, 'Cristales')] if G.f else []
        for o in (cj, det, *cr): o.parent = root
        clips = moviles(root, pieza, copia, vacio, lv); bpy.context.view_layer.update(); objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr[0] if cr else None); a = det.data.color_attributes['AO'].data
        for p in det.data.polygons:                                      # chapas grandes o de muchos lados: un solo tono, sin sombras triangulares
            if (len(p.vertices) > 4 and p.area > .1) or p.area > 1:
                m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
                for i in p.loop_indices: a[i].color = (m, m, m, 1)
        uv = np.empty(len(det.data.loops)*2, np.float32); det.data.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; uv[:, 1] = tex.N-uv[:, 1]
        for Q in tex.RECT.values():                                      # los rotulos no llevan sombra: su fondo es el de la pintura
            for i in np.where((uv[:, 0] > Q[0]) & (uv[:, 0] < Q[0]+Q[2]) & (uv[:, 1] > Q[1]) & (uv[:, 1] < Q[1]+Q[3]))[0]: a[int(i)].color = (1, 1, 1, 1)
        cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la chapa pintada lleva la suciedad en la textura
        if lv == 0:
            sc.render.fps = 30
            for o, n, fr in clips: pistas(o, n, fr)
        col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
        for o in objs:
            col.objects.link(o); sc.collection.objects.unlink(o)
            if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
            if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
        print(raiz, f'LOD{lv}', sum(tri.values()), tri, flush=True); return col
    return montar
VUELTA = [(1+k, 2*pi*k/30) for k in range(31)]                          # un giro completo de rueda en un segundo
def enganches(root, vacio, *ps):
    for i, d in enumerate(ps, 1): o = vacio(f'Enganche_{i}', .2); o.parent = root; o.location = (0, d, 1.05)
def moviles_m(root, pieza, copia, vacio, lv):
    clips = []; b1 = pieza(bogie_del, 'Bogie_1', Matrix.Translation((0, -1.18, -RB))); b2 = pieza(bogie_tra, 'Bogie_2', Matrix.Translation((0, -sum(BT)/2, -RB))); b1.parent = b2.parent = root; b1.location = (0, 1.18-OM, RB); b2.location = (0, sum(BT)/2-OM, RB)
    e1 = pieza(con(eje_libre, RB, 10), 'Eje_1'); e2 = copia('Eje_2', e1); m1 = pieza(eje_motor, 'Eje_3'); m2 = pieza(con(eje_motor, True), 'Eje_4'); m3, m4 = copia('Eje_5', m1), copia('Eje_6', m1); t1 = pieza(con(eje_libre, RB, 10, True), 'Eje_7'); t2 = copia('Eje_8', t1)
    for e, b, y in ((e1, b1, -1.18), (e2, b1, 1.18), (t1, b2, -(BT[1]-BT[0])/2), (t2, b2, (BT[1]-BT[0])/2)): e.parent = b; e.location = (0, y, 0); clips.append((e, 'Ruedas_libres_avance', [(t, (0, y, 0), a) for t, a in VUELTA]))
    for e, d in zip((m1, m2, m3, m4), DM): e.parent = root; e.location = (0, d-OM, R); e.rotation_euler = (REPOSO, 0, 0); clips.append((e, 'Ruedas_avance', [(t, (0, d-OM, R), REPOSO+a) for t, a in VUELTA]))
    for s, lado, fase in ((1, 'izq', pi/2), (-1, 'der', 0)):
        Q = [mecanismo(REPOSO+fase+a) for _, a in VUELTA]
        for n in PIEZAS if lv < 2 else ('Acople', 'Motriz', 'Cruceta'):
            o = pieza(lambda P: PIEZAS[n](P, s), f'{n}_{lado}'); o.parent = root; fr = [(t, (0, q[n][0][0]-OM, q[n][0][1]), q[n][1]) for (t, _), q in zip(VUELTA, Q)]; o.location = fr[0][1]; o.rotation_euler = (fr[0][2], 0, 0); clips.append((o, 'Ruedas_avance', fr))
    enganches(root, vacio, TOPE-OM, ENG-OM); return clips
def moviles_t(root, pieza, copia, vacio, lv):
    clips = []; b1 = pieza(bogie_ten, 'Bogie_1', Matrix.Translation((0, 0, -RTE))); b2 = copia('Bogie_2', b1); e = pieza(con(eje_libre, RTE, 0, True), 'Eje_1'); E = [e]+[copia(f'Eje_{i}', e) for i in (2, 3, 4)]; H = (TE[1]-TE[0])/2
    for b, d in ((b1, (TE[0]+TE[1])/2), (b2, (TE[2]+TE[3])/2)): b.parent = root; b.location = (0, d-OT, RTE)
    for i, q in enumerate(E): q.parent = (b1, b2)[i//2]; y = (-H, H)[i % 2]; q.location = (0, y, 0); clips.append((q, 'Ruedas_avance', [(t, (0, y, 0), a) for t, a in VUELTA]))
    enganches(root, vacio, ENG-OT, TOPE_T-OT); return clips
def main(q=('Maquina', 'Tender')):
    m = {'Maquina': vehiculo('Renfe_242F_Maquina', OM, caja, (frente, lambda P, G: [costado(P, G, s) for s in (1, -1)], cabina, bajos), moviles_m), 'Tender': vehiculo('Renfe_242F_Tender', OT, caja_t, (tender,), moviles_t)}
    for n in q: r269.generar(f'Renfe_242F_{n}', '242F', SAL+'/', m[n])
if __name__ == '__main__': main(sys.argv[1:] or ('Maquina', 'Tender'))
