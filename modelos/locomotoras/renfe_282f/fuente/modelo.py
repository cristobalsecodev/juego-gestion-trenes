"""Renfe 282F-0421 «Garrafeta», locomotora de vapor articulada Garratt: geometria en tres niveles, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, delante hacia -Y, Z = 0 en la cabeza del carril. Izquierda de la maquina = +X.
Todo se dibuja en 'd', la distancia al primer eje creciendo hacia atras. Los dos grupos motores son iguales y miran hacia fuera: cada uno se dibuja
en la distancia a su eje extremo, y el trasero se gira 180 grados al montarlo. Encima llevan los depositos, que son distintos."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # antes que la 141F, para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r141f', os.path.join(AQUI, '../../renfe_141f/fuente/modelo.py')); r141f = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r141f)
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
r242f, r269 = r141f.r242f, r141f.r269; P3, Casco, lamina, marco, rr = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.rr; malla, placa, enganche, radios, giro, con = r242f.malla, r242f.placa, r242f.enganche, r242f.radios, r242f.giro, r242f.con; bridaje, estriada, ojo = r141f.bridaje, r141f.estriada, r141f.ojo
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot; I4 = Matrix(); ROT = Matrix.Rotation(pi, 4, 'Z'); UP = V((0, 0, 1)); F = V((0, -1, 0)); assert r269.tex is tex and r242f.tex is tex

# ---- medidas publicadas: 25,36 m entre topes, empates de 22,50 (total) y 5,50 (rigido), ruedas de 1,20 m, carrera de 610 mm y 4,232 m de alto
R, MAN, LT, ALTO = .60, .305, 22.50, 4.232
# ---- medidas en las fotos, con las camaras reconstruidas (ver README)
DM = [2.25+1.40*i for i in range(4)]; DT = 7.75; RL = .425              # ejes acoplados y trasero de cada grupo, y radio de las ruedas libres
TOPE, PV = -1.43, 5.90; OM = LT/2                                       # tope; pivote del grupo, estimado; y origen, en el centro
ZC, RC, RH, HF = 2.66, .98, 1.0, 11.90                                  # eje y radio de la caldera, radio de la caja de humos y principio del hogar
ZP, XP, XC, XV = 1.75, 1.545, 1.525, 1.25                               # plataforma y su borde, cabina y vigas del bastidor central
B0, B1, CB0, CB1 = 5.42, 17.14, 13.97, 16.33                            # bastidor central y cabina
XT, ZT, RQ = 1.50, 3.335, .43                                           # depositos: semiancho, alto y radio de la esquina
TT = (XT-RQ, RQ*pi/2)                                                   # desarrollo de lo alto y de la esquina
# ---- mecanismo Walschaerts: el de la 141F con las cotas de esta
MEC = dict(R=R, MAN=MAN, DM=DM, ZCI=.605, BIE=2.65, EXC=(-.125, -.03), PCO=(3.54, 1.02), BCO=.36, BEX=1.51, TAC=.12, RAD=1.47, ZPA=1.065, ZVA=.975, ZBA=.335, BUN=.36, XCI=1.20)
for k_, v_ in MEC.items(): setattr(r141f, k_, v_)
ZCI, EXC, PCO, BCO, TAC, XCI, ZVA, ZPA, ZBA = (MEC[k] for k in ('ZCI', 'EXC', 'PCO', 'BCO', 'TAC', 'XCI', 'ZVA', 'ZPA', 'ZBA')); mecanismo = r141f.mecanismo; REPOSO = math.radians(-65)

# ================= CHAPA PINTADA =================
def B(s, f, d, o=0.): return V((s*(RC+o)*sin(f), d, ZC+(RC+o)*cos(f)))  # punto de la caldera a 'f' radianes de lo alto
zt = lambda x: 4.16-.31*(x/1.53)**2                                     # techo de la cabina
VN = (14.12, 14.62, 2.96, 3.68); OV = (1.0, 1.35, 3.0, 3.62)            # ventanilla (d, z) y ventana ovalada de los frentes (x, z)
def vent(lv): a, b, c, d = VN; return rr((a, c), (b, d), .08 if lv < 2 else .05, (4, 2, 1)[lv])
def ovalo(lv): a, b, c, d = OV; return rr((a, c), (b, d), .17 if lv < 2 else .08, (6, 3, 1)[lv])
def puerta(lv):                                                         # hueco de la puerta y de la ventana abierta, de una pieza
    n = (5, 3, 1)[lv]; q = lambda x, z, a0: [(x+.10*cos(a), z+.10*sin(a)) for a in np.linspace(a0, a0+pi/2, n+1)]
    return [(15.31, 1.80), (15.94, 1.80)]+q(15.84, 3.55, 0)+q(14.84, 3.55, pi/2)+[(14.74, 3.02), (14.78, 2.96), (15.27, 2.96), (15.31, 2.90)]
def frentes(lv, tras):                                                  # medio frente de la cabina: el delantero abraza la caldera
    xs = np.linspace(XC, 0, (7, 5, 3)[lv]); a = [(0, 1.72), (XC, 1.72)] if tras else [(1.03, 1.72), (XC, 1.72)]; t = [(x, zt(x)) for x in xs]
    return a+t+([] if tras else [((RC-.03)*sin(f), ZC+(RC-.03)*cos(f)) for f in np.linspace(0, pi/2, (8, 5, 3)[lv])])
HOY = [8.29, 9.16, 9.95, 10.63, 11.30, 12.11, 13.04, 13.98]             # huecos de las vigas
def viga(lv): return [(B0+.03, ZP-.09), (B1-.03, ZP-.09), (B1-.03, 1.45), (16.07, 1.33), (13.97, .97), (8.77, .97), (6.43, 1.31), (B0+.03, 1.45)]
def hoyo(d, lv): return rr((d-.23, 1.21), (d+.23, 1.45), .118 if lv < 2 else .06, (5, 3, 1)[lv])
def caja(lv):
    C = Casco(); C.M = Matrix.Translation((0, -OM, 0)); n = (20, 12, 6)[lv]; TA = RC*pi/2
    for s in (1, -1):
        for a, b, r, f1 in ((6.17, 7.80, RH, pi), (7.80, HF, RC, pi), (HF, CB0+.02, RC, pi/2)):
            g = lambda f, d: (V((s*r*sin(f), d, ZC+r*cos(f))), V((s*sin(f), 0, cos(f))), tex.uv_cal(d, RC*f)); m = round(n*f1/pi)
            for i in range(m): q = [g(f1*(i+e)/m, d) for e, d in ((0, a), (1, a), (1, b), (0, b))]; C.cara(*[[t[k] for t in q] for k in range(3)])
        xf = lambda z: RC+.05*min(1, (ZC-z)/.45); zs = [ZC, 2.43, 2.21, ZP-.03]          # costados del hogar y su frente
        for z0, z1 in zip(zs, zs[1:]):
            k = V((s*(z0-z1), 0, xf(z1)-xf(z0))).normalized(); C.cara([(s*xf(z), d, z) for d, z in ((HF, z0), (CB0+.02, z0), (CB0+.02, z1), (HF, z1))], [k]*4, [tex.uv_cal(d, TA+ZC-z) for d, z in ((HF, z0), (CB0, z0), (CB0, z1), (HF, z1))])
            xi = lambda z: math.sqrt(max(0, RC*RC-(ZC-z)**2))-.03; C.cara([(s*xi(z0), HF, z0), (s*xf(z0), HF, z0), (s*xf(z1), HF, z1), (s*xi(z1), HF, z1)], [(0, -1, 0)]*4, [tex.uv_cal(12.5+a*.2, TA+ZC-z) for a, z in ((0, z0), (1, z0), (1, z1), (0, z1))])
        C.panel([(CB0, 1.72), (CB1, 1.72), (CB1, zt(XC)), (CB0, zt(XC))], [vent(lv), puerta(lv)], lambda d, z: (s*XC, d, z), (s, 0, 0), tex.uv_cab)
        for d, e in ((CB0, -1), (CB1, 1)): C.panel(frentes(lv, e > 0), [ovalo(lv)], lambda x, z: (s*x, d, z), (0, e, 0), lambda x, z: tex.uv_cab(14.06+x, min(z, 3.87)))
        hu = [hoyo(d, lv) for d in HOY] if lv < 2 else []; C.panel(viga(lv), hu, lambda d, z: (s*XV, d, z), (s, 0, 0), tex.uv_vig); C.panel(viga(lv), hu, lambda d, z: (s*(XV-.02), d, z), (-s, 0, 0), tex.uv_vig)
    return malla(C, 'Caja')

# ================= AYUDAS =================
def sg_(s, n): return -n if n < 0 else max(8 if n >= 8 else 5, n) if s.lv == 0 else max(5 if n >= 12 else 4 if n >= 8 else 3, round(n*(.52, .30)[s.lv-1]))
P3.sg = sg_                                                             # esta maquina lleva el doble de ruedas y bielas: menos lados en los niveles lejanos
def remache(P, c, n, r, col):                                           # cabeza de cinco lados, sin fondo
    c, n = V(c), V(n); u, w = P.frame(n); p = [c+(u*cos(2*pi*i/5)+w*sin(2*pi*i/5))*r*k+n*h for k, h in ((1, -.001), (.6, r*.7)) for i in range(5)]; fs = [(i, (i+1) % 5, 5+(i+1) % 5, 5+i) for i in range(5)]+[tuple(range(5, 10))]
    if (p[1]-p[0]).cross(p[6]-p[0]).dot(p[0]-c) < 0: fs = [f[::-1] for f in fs]
    P.ab.add(P.npr); P.add(p, fs, col)
def llanta(P, s, r, ri):
    """aro con pestana, sin las caras que no se ven"""
    q = ([(ri, .80), (ri, .900), (ri+.045, .912), (r-.003, .909), (r, .845), (r+.029, .803), (r+.027, .784), (r-.01, .778)], [(ri, .80), (ri, .90), (r-.003, .910), (r, .845), (r+.030, .803), (r-.005, .778)], [(ri, .905), (r, .905), (r+.03, .80)])[P.lv]
    n = ((40, 20, 10), (30, 16, 8))[r < .5][P.lv]; k = len(P.c); P.loft([[V((s*x, a*sin(2*pi*i/n), a*cos(2*pi*i/n))) for i in range(n)] for a, x in q+q[:1]], 'rueda', False)
    a, b, c = ((2, 3, 5), (1, 2, 4), (0, 1, 2))[P.lv]; P.c[k+a*n:k+b*n] = ['llanta']*((b-a)*n); P.c[k+b*n:k+c*n] = ['pulido']*((c-b)*n)
def ojo_(P, s, d, z, r, x0, x1, col='blanco', tapa='rojo'):
    n = (14, 8, 5)[P.lv]; P.cyl((s*x0, d, z), (s*x1, d, z), r, n, col)
    if P.lv == 0 and tapa: P.lathe((s*x1, d, z), (s, 0, 0), [(r*.62, -.001), (r*.56, .006)], 10, tapa)
r141f.ojo = ojo = ojo_                                                  # los ojos de las bielas, mas ligeros que en la 141F
canal_ = r141f.canal
def canal(P, s, a, b, h0, h1, x0, x1, col='blanco', fl='rojo'):         # todas las barras largas llevan el canal rojo; de lejos, la barra entera
    fl = 'rojo' if b-a > .5 else None; canal_(P, s, a, b, h0, h1, x0, x1, 'rojo' if fl and P.lv == 2 else 'blanco', fl)
r141f.canal = canal
tubo_ = P3.tube
def tube_(s, pts, r, n, col, bend=0, seg=4, closed=False): tubo_(s, pts, r, min(n, 7) if s.lv == 0 and r < .05 else n, col, bend, min(seg, 3 if r < .05 else 4) if s.lv == 0 else 2+s.lv, closed)
P3.tube = tube_
add_ = P3.add
def add(s, vs, fs, col, uvs=None):                                      # en los niveles lejanos no se dibuja lo que alli no se veria
    if s.lv and col[0] not in '#$':
        e = sorted(max(p[i] for p in vs)-min(p[i] for p in vs) for i in range(3))
        if e[2] < (.10, .24)[s.lv-1] or e[1] < (.024, .055)[s.lv-1]: return
    add_(s, vs, fs, col, uvs)
P3.add = add
def piel(P, pts, nu, nv, uvs, out):
    """rejilla de nu x nv puntos con sus UV, orientada hacia 'out' en su primera cara"""
    fs = [(j*nu+i, j*nu+i+1, (j+1)*nu+i+1, (j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]; q = [V(pts[k]) for k in fs[0]]
    if (q[2]-q[0]).cross(q[3]-q[1]).dot(V(out)) < 0: fs = [f[::-1] for f in fs]
    P.ab.add(P.npr); P.add(pts, fs, '#uv', [[uvs[k] for k in f] for f in fs])
def forrada(P, pts, r):
    """tubo con manguera calorifugada: la textura se repite cada 30 cm"""
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); L = (b-a).length; u, w = P.frame(b-a); n = (12, 7, 5)[P.lv]; k = max(1, round(L/.30)) if P.lv < 2 else 1
        for j in range(k): p = [a+(b-a)*(j+e)/k+(u*cos(2*pi*i/n)+w*sin(2*pi*i/n))*r for e in (0, 1) for i in range(n+1)]; piel(P, p, n+1, 2, [tex.uv_rect(tex.LAG, e, i/n) for e in (0, 1) for i in range(n+1)], (p[0]+p[1])/2-a-(b-a)*j/k)
def cinta(P, pts, h, x0, x1, col):
    """chapa de canto que sigue una linea (d, z), con h de alto hacia abajo"""
    R_ = []
    for i, p in enumerate(pts): a, b = V((*pts[max(0, i-1)], 0)), V((*pts[min(len(pts)-1, i+1)], 0)); t = (b-a).normalized(); n = V((-t.y, t.x)); n = -n if (n.y > 0 or (abs(n.y) < 1e-6 and n.x < 0)) else n; q = (p[0]+n.x*h, p[1]+n.y*h); R_.append([V((x, *k)) for x, k in ((x0, p), (x1, p), (x1, q), (x0, q))])
    P.loft(R_, col)
def bola(P, c, r=.030, col='rojo'): P.lathe(V(c)-UP*r, UP, [(0, 0), (r*.7, r*.3), (r, r), (r*.7, r*1.7), (0, 2*r)], 10 if P.lv == 0 else 8, col)
def brida(P, c, n, r, l=.03, col='tubo'): c, n = V(c), V(n).normalized(); P.cyl(c-n*l/2, c+n*l/2, r, 12, col)
def lampara(P, c, r, largo, col='aluminio', aro=1.14):
    """faro: c, centro del cristal, que mira a -Y"""
    c = V(c); n = ((-22, -12, -6), (-12, -8, -6))[r < .15][P.lv]; P.lathe(c-F*largo, F, [(r*.75, 0), (r*.95, largo*.25), (r, largo*.72), (r*aro, largo*.76), (r*aro, largo), (r*.96, largo+.006), (r*.90, largo-.02)] if P.lv == 0 else [(r*.75, 0), (r*aro, largo*.75), (r*aro, largo)] if P.lv == 1 else [(r*.75, 0), (r*aro, largo)], n, col); lamina(P, [c+F*.004+V((r*.98*cos(a), 0, r*.98*sin(a))) for a in np.linspace(0, 2*pi, 7)[:-1]], '$faro', F) if P.lv == 2 else P.lathe(c-F*(.016 if P.lv == 0 else -.001), F, [(r*.92, 0), (r*.6, .018), (0, .028)] if P.lv == 0 else [(r*.95, 0), (0, .012)], n, '$faro')

# ================= GRUPO MOTOR =================
SUB = [(.34, 1.752), (.24, 1.748), (.15, 1.71), (.08, 1.63), (.02, 1.50), (-.04, 1.37), (-.12, 1.27), (-.22, 1.215), (-.34, 1.195), (-.82, 1.19)]          # curva con la que la plataforma baja al tope
def seccion(lv, z0=ZP, x=XT, z1=ZT, r=RQ):
    """medio perfil del deposito, de lo alto al pie: (x, z, desarrollo)"""
    m = (6, 4, 2)[lv]; return [(0, z1, 0), (x-r, z1, x-r)]+[(x-r+r*sin(a), z1-r+r*cos(a), x-r+r*a) for a in np.linspace(0, pi/2, m+1)[1:]]+[(x, z0, x-r+r*pi/2+z1-r-z0)]
def deposito(P, tras):
    """deposito de agua del grupo; el trasero lleva encima el de fuel y esta recortado junto a la cabina"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; S = seccion(lv); T0 = .34; T1 = 5.94 if tras else 5.12; ds = [T0, 5.03, 5.24, T1] if tras else [T0, T1]; pie = lambda d: ZP if not tras or d <= 5.03 else min(2.04, ZP+(d-5.03)/.21*.29)
    for s in (1, -1):
        X = V((s, 0, 0)); Q = lambda x, d, z: V((s*x, d, z)); p, u = [], []
        for d in ds:
            for i, (x, z, t) in enumerate(S): z_ = z if i < len(S)-1 else pie(d); p.append((s*x, d, z_)); u.append(tex.uv_dep(tras, d, t+z-z_))
        piel(P, p, len(S), len(ds), u, UP)
        # ---- testero, su canto y la chapa trasera
        f = [(x, z) for x, z, _ in S]+[(0, ZP)]; lamina(P, [Q(x, T0, z) for x, z in f], '#uv', F, [tex.uv_fre(s*x, z) for x, z in f]); g = [(x, z) for x, z, _ in S[:-1]]+[(XT, pie(T1)), (0, pie(T1))]; lamina(P, [Q(x, T1, z) for x, z in g], 'negro', (0, 1, 0))
        if d2:                                                          # angulares remachados de los dos extremos
            for d0, d_ in ((T0-.004, T0+.09), (T1-.09, T1+.004)): P.loft([[Q(x+e*nx, d, z+e*nz) for e, d in ((0, d0), (.010, d0), (.010, d_), (0, d_))] for x, z, nx, nz in [(x, z if i < len(S)-1 else pie(d_ if d_ > 3 else d0), sin(a), cos(a)) for i, ((x, z, _), a) in enumerate(zip(S, [0, 0, *np.linspace(0, pi/2, len(S)-2)[1:], pi/2]))]], 'negro')
            if d1: [remache(P, Q(XT+.010, d, z), X, .013, 'negro') for d in (T0+.045, T1-.045) for z in np.arange(pie(d)+.05, 2.9, .115)]
        # ---- pasamanos y mastiles
        if d2: P.cyl(Q(XT+.055, .45, 3.05), Q(XT+.055, T1-.05, 3.05), .014, 7, 'negro'); [P.cyl(Q(XT-.01, d, 3.05), Q(XT+.055, d, 3.05), .016, 7, 'negro') for d in np.linspace(.50, T1-.12, 6 if d1 else 4)]
        # ---- areneros
        for d in ((2.10, 5.32) if tras else (1.60,)):
            q = [(d-.17, 2.86), (d+.17, 2.86), (d+.17, 2.58), (d+.05, 2.40), (d-.05, 2.40), (d-.17, 2.58)]; P.prism(q, 'x', s*(XT-.02), s*(XT+.13), 'negro', .008 if d1 else 0); P.box(Q(XT-.02, d-.185, 2.86), Q(XT+.14, d+.185, 2.885), 'negro', 0)
            if d2: P.cyl(Q(XT+.06, d, 2.885), Q(XT+.06, d, 2.94), .055, 12, 'negro'); P.cyl(Q(XT+.05, d, 2.27), Q(XT+.05, d, 2.41), .032, 9, 'negro'); P.tube([Q(XT+.05, d, 2.29), Q(XT+.05, d+.02, 2.0), Q(XT+.02, d+.04, ZP)], .016, 6, 'tubo', bend=.08); P.tube([Q(XT+.05, d+.02, 2.33), Q(XT+.07, d+.16, 2.30), Q(XT+.03, d+.20, 2.08), Q(XT+.03, d+.12, ZP)], .009, 5, 'cobre' if tras else 'tubo', bend=.08)
        # ---- escalera, brazo de la luz de cola, faro bajo y mastil con bola del testero
        for x in ((.56, .86) if d2 else ()): P.box(Q(x-.012, T0-.055, ZP+.05), Q(x+.012, T0-.001, 3.25), 'negro', 0)
        for z in ((2.02, 2.36, 2.70, 3.04) if d2 else ()): P.box(Q(.57, T0-.13, z), Q(.85, T0-.03, z+.018), 'negro', 0); P.box(Q(.57, T0-.135, z-.02), Q(.85, T0-.125, z+.018), 'negro', 0)
        if d2: P.cyl(Q(.71, .20, 1.72), Q(.71, .20, 3.58), .011, 7, 'negro'); bola(P, Q(.71, .20, 3.60), .022); bola(P, Q(.71, .20, 1.90), .022); [P.cyl(Q(.71, .20, z), Q(.71, T0, z), .012, 6, 'negro') for z in (2.45, 3.20)]
        P.viga(Q(1.22, T0-.06, 3.02), Q(1.56, T0-.10, 3.05), .05, .014, UP, 'negro', 0); P.lathe(Q(1.53, T0-.10, 3.04), -UP, [(.022, 0), (.026, .03), (.042, .035), (.052, .15), (0, .155)], 12, 'rojo') if d2 else None
        lampara(P, Q(.96, -.03, 1.875), .088, .15); P.box(Q(.93, .04, 1.62), Q(.99, .10, 1.80), 'negro', 0); d2 and P.tube([Q(.96, .10, 1.93), Q(1.05, .06, 1.99), Q(1.09, .02, 1.88), Q(1.03, 0, 1.76)], .011, 6, 'blanco', bend=.06)
    # ---- faro grande con los numeros en los costados, farolillo y repisa
    lampara(P, (0, -.09, 3.47), .205, .30); P.box((-.17, -.01, 3.25), (.17, T0+.05, 3.275), 'negro', 0); P.prism([(.0, 3.25), (T0, 3.25), (T0, 3.05)], 'x', -.10, -.085, 'negro'); P.prism([(.0, 3.25), (T0, 3.25), (T0, 3.05)], 'x', .085, .10, 'negro'); P.box((-.215, -.03, 3.375), (.215, .37, 3.565), 'aluminio', .008 if d1 else 0)
    for s in (1, -1): placa(P, 'faro', (s*.215, .17, 3.47), (0, s, 0), UP, .375, .165, (s, 0, 0), .004)
    lampara(P, (0, .10, 3.06), .075, .14); d2 and P.tube([(.05, .22, 3.10), (.13, .12, 3.12), (.17, .10, 3.02), (.12, .14, 2.92), (.06, T0, 2.95)], .011, 6, 'blanco', bend=.06)
    # ---- lo alto: bocas de llenado, orejetas y respiraderos
    ho = ((1.0, .80, 1), (-1.0, .80, 1)) if tras else ((.0, 1.15, 0),)
    for x, d, red in ho:
        if red: P.lathe((x, d, ZT-.12), UP, [(.235, 0), (.235, .24), (.27, .245), (.27, .27), (.23, .30), (0, .31)] if d2 else [(.24, 0), (.26, .27), (0, .30)], 24, 'negro')
        else: q = rr((x-.33, d-.52), (x+.33, d+.52), .32 if d2 else .15, 6 if d1 else 2); P.prism(q, 'z', ZT-.01, ZT+.055, 'negro', .008 if d1 else 0); P.prism([(x+(a-x)*1.08, d+(b-d)*1.05) for a, b in q], 'z', ZT+.055, ZT+.075, 'negro'); d2 and [P.box((x+a-.03, d+b-.05, ZT+.07), (x+a+.03, d+b+.05, ZT+.11), 'negro', 0) for a in (-.32, .32) for b in (-.3, .3)]
    if not tras:
        if d2:
            for d in (2.45, 4.25): P.prism([(d-.10, ZT-.01), (d+.10, ZT-.01), (d+.06, ZT+.13), (d-.02, ZT+.15), (d-.07, ZT+.08)], 'x', .50, .52, 'negro'); P.prism([(d-.10, ZT-.01), (d+.10, ZT-.01), (d+.06, ZT+.13), (d-.02, ZT+.15), (d-.07, ZT+.08)], 'x', -.52, -.50, 'negro')
            for d in (3.10, 3.55): P.tube([(0, d, ZT-.01), (0, d, ZT+.14), (0, d+.13, ZT+.19), (0, d+.20, ZT+.07)], .035, 9, 'negro', bend=.09)
        # ---- cola estrecha del deposito, con peldanos por dentro, y tolvas de arena de los rincones
        S2 = [(x, z) for x, z, _ in seccion(lv, ZP, 1.10, 3.27, .16)]; q = S2+[(-x, z) for x, z in S2[::-1][:-1]]; P.loft([[V((x, d, z)) for x, z in q] for d in (T1-.02, 6.04)], 'negro')
        for s in (1, -1):
            Q = lambda x, d, z: V((s*x, d, z)); P.loft([[Q(a, d, z) for a, d in ((x0, T1), (x1, T1), (x1, T1+l), (x0, T1+l))] for x0, x1, l, z in ((1.12, 1.52, .36, 3.17), (1.12, 1.52, .36, 2.80), (1.27, 1.37, .10, 2.55))], 'negro', flip=s > 0)
            if d2: P.cyl(Q(1.32, T1+.05, 2.38), Q(1.32, T1+.05, 2.57), .04, 10, 'negro'); P.tube([Q(1.32, T1+.05, 2.40), Q(1.30, T1+.06, 2.1), Q(1.20, T1+.06, ZP-.1)], .020, 7, 'tubo', bend=.1); [P.box(Q(1.10, d_-.10, z), Q(1.24, d_+.12, z+.015), 'negro', 0) for d_, z in ((5.75, 1.98), (5.75, 2.32), (5.75, 2.66))]
            if d1: [P.bolt(Q(1.10, 6.0, z), (s, 0, 0), .012, 'negro') for z in np.arange(1.85, 3.1, .10)]
    else:
        # ---- deposito de fuel, estrecho y con los cantos redondeados
        S2 = seccion(lv, ZT-.03, .97, 3.86, .20); U0, U1 = 1.35, 5.94
        for s in (1, -1):
            Q = lambda x, d, z: V((s*x, d, z)); p, u = [], []
            for d in (U0+.10, U1):
                for x, z, t in S2: p.append((s*x, d, z)); u.append(tex.uv_tol(d, t))
            piel(P, p, len(S2), 2, u, UP); g = [(x, z) for x, z, _ in S2]; h = [(max(0, x-.09) if x > 0 else 0, z-.09 if z > ZT else z) for x, z in g]
            for (a, b), (c, e) in zip(list(zip(g, h)), list(zip(g, h))[1:]): lamina(P, [Q(a[0], U0+.10, a[1]), Q(c[0], U0+.10, c[1]), Q(e[0], U0, e[1]), Q(b[0], U0, b[1])], 'negro', (s*(a[0]+c[0])*.3, -.6, .3))
            lamina(P, [Q(x, U0, z) for x, z in h]+[Q(0, U0, ZT-.03)], 'negro', F); lamina(P, [Q(x, U1, z) for x, z in g]+[Q(0, U1, ZT-.03)], 'negro', -F)
            if d2:
                P.tube([Q(.80, U1-.55, 3.70), Q(1.05, U1-.35, 3.62), Q(1.44, U1-.06, 3.10), Q(1.46, U1-.02, 2.60)], .014, 7, 'negro', bend=.10); P.tube([Q(XT+.05, U1-.20, 3.30), Q(XT+.05, U1-.38, 2.70), Q(XT+.05, U1-.28, 2.52), Q(XT, U1-.20, 2.52)], .014, 7, 'negro', bend=.08)
                for z in (2.22, 2.62, 3.0, 3.38): P.box(Q(XT-.03 if z < 3 else 1.10, U1-.32, z), Q(XT+.12, U1-.02, z+.014), 'negro', 0)
        if d2:
            for d in (2.0, 5.2): P.prism([(d-.10, 3.85), (d+.10, 3.85), (d+.06, 3.98), (d-.02, 4.0), (d-.07, 3.93)], 'x', .40, .42, 'negro'); P.prism([(d-.10, 3.85), (d+.10, 3.85), (d+.06, 3.98), (d-.02, 4.0), (d-.07, 3.93)], 'x', -.42, -.40, 'negro')
            P.tube([(.45, 1.62, 3.84), (.45, 1.62, 4.03), (.45, 1.50, 4.08), (.45, 1.42, 3.98)], .024, 8, 'negro', bend=.07); P.tube([(-.10, 1.75, 3.85), (-.10, 1.75, 3.93), (.16, 1.75, 3.93), (.16, 1.75, 3.85)], .014, 7, 'negro', bend=.03); P.lathe((0, 3.1, 3.85), UP, [(.24, 0), (.24, .05), (.27, .055), (.27, .075), (0, .085)], 20, 'negro')
        # ---- armario del testero, con su candado
        P.box((-.36, T0-.05, 1.80), (.36, T0, 2.94), 'negro', .006); P.box((-.012, T0-.058, 1.82), (.012, T0-.05, 2.92), 'mate', 0); d2 and P.box((-.03, T0-.075, 2.50), (.03, T0-.055, 2.58), 'laton', .004)
        if d1: [remache(P, (x, T0-.05, z), F, .012, 'negro') for x in (-.33, -.05, .05, .33) for z in np.arange(1.87, 2.92, .11)]
def testero(P):
    """plataforma, rampa estriada, traviesa y topes"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; sb = SUB if d1 else SUB[::2]+SUB[-1:] if d2 else [SUB[0], SUB[3], SUB[6], SUB[-1]]
    for s in (1, -1):
        Q = lambda x, d, z: V((s*x, d, z)); cinta(P, [(5.25, 1.752)]+sb, .105, s*(XP-.02), s*XP, 'rojo'); P.box(Q(1.44, .35, 1.725), Q(XP-.02, 5.25, 1.752), 'negro', 0)
    for a, b in zip(sb, sb[1:]): estriada(P, [(-XP+.02, a[0], a[1]), (XP-.02, a[0], a[1])], [(-XP+.02, b[0], b[1]), (XP-.02, b[0], b[1])], (0, -1, .8)) if d2 or b[0] > -.5 else P.box((-1.52, b[0], b[1]-.03), (1.52, a[0], b[1]), 'negro', 0)
    P.box((-1.50, .36, 1.66), (1.50, 5.10, 1.715), 'bastidor', 0); P.box((-1.50, -.82, .93), (1.50, -.60, 1.19), 'rojo', .008); P.box((-1.49, -.83, 1.175), (1.49, -.58, 1.192), 'rojo', 0)
    placa(P, 'renfe', (-.47, -.82, 1.065), (1, 0, 0), UP, .50, .158, F, .003); placa(P, 'numt', (.43, -.82, 1.065), (1, 0, 0), UP, .63, .158, F, .003)
    M = P.M; P.M = M @ Matrix.Translation((0, 0, .12)); [r141f.tope(P, s*.975, TOPE, -1) for s in (1, -1)]; P.M = M; enganche(P, -.82, -1, 1.03)
    for s in (1, -1):
        X = V((s, 0, 0)); Q = lambda x, d, z: V((s*x, d, z)); P.prism([(-.80, .94), (-.60, .94), (-.60, .14), (-.68, .10), (-.74, .14)], 'x', s*.70, s*.76, 'bastidor')
        if d2:
            P.cyl(Q(1.40, -.72, 1.19), Q(1.40, -.72, 1.93), .013, 7, 'negro'); bola(P, Q(1.40, -.72, 1.95)); P.box(Q(1.36, -.76, 1.19), Q(1.44, -.68, 1.22), 'negro', 0)
            P.box(Q(.98, -.10, 1.33), Q(1.26, -.30, 1.35), 'negro', 0); P.box(Q(.98, -.31, 1.29), Q(1.26, -.295, 1.35), 'negro', 0); P.box(Q(.40, -.80, 1.19), Q(.62, -.68, 1.25), 'rojo', .004)
            for d_ in (-.84, -.60): P.viga(Q(1.38, d_, .94), Q(1.46, d_, .40), .03, .014, F, 'negro', 0)
            for z, x in ((.68, 1.42), (.41, 1.455)): P.box(Q(x-.09, -.86, z), Q(x+.10, -.58, z+.016), 'negro', 0); P.box(Q(x+.085, -.86, z-.03), Q(x+.10, -.58, z+.016), 'negro', 0)
            P.tube([Q(.30, -.80, .97), Q(.30, -1.02, .95), Q(.33, -1.04, .55), Q(.22, -.92, .36), Q(.10, -.80, .42)], .030, 9, 'goma', bend=.12, seg=4)
    if d2: P.tube([(.24, -.80, 1.52), (.20, -.90, 1.50), (.10, -1.02, 1.42), (.02, -1.06, 1.24), (-.06, -1.02, 1.10)], .040, 10, 'hueso', bend=.18, seg=5); P.tube([(.24, -.62, 1.16), (.24, -.66, 1.52), (.24, -.72, 1.60), (.20, -.80, 1.63)], .046, 9, 'goma', bend=.08); P.tube([(-.26, -.62, 1.16), (-.26, -.70, 1.62), (-.22, -.86, 1.50), (-.24, -.98, 1.16), (-.12, -.94, .88)], .020, 7, 'goma', bend=.14); P.cyl((-1.0, -.70, .16), (1.0, -.70, .16), .012, 6, 'bastidor')
def bastidor(P):
    """bastidor del grupo, cilindros, guias, soportes de la distribucion y frenos"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = .006 if d1 else 0
    for s in (1, -1):
        X = V((s, 0, 0)); Q = lambda x, d, z: V((s*x, d, z)); P.prism([(-.62, .74), (-.62, 1.16), (.40, 1.30), (4.9, 1.30), (5.3, 1.22), (8.30, 1.10), (8.42, .98), (8.42, .56), (7.10, .50), (1.90, .48), (1.70, .42), (.75, .42), (.60, .66), (-.40, .66)], 'x', s*.60, s*.66, 'bastidor', bv)
        if d2:
            P.box(Q(.60, .45, 1.28), Q(.64, 4.9, 1.68), 'bastidor', 0)
            for d in DM: P.box(Q(.66, d-.17, .42), Q(.72, d+.17, .86), 'hierro', bv)
            for a, b in zip([DM[0]-1.4]+DM[:-1]+[DM[3]], DM+[DT]): c = (a+b)/2; c > 1.7 and P.prism([(c-.40, 1.16), (c+.40, 1.16), (c+.12, 1.02), (c-.12, 1.02)], 'x', s*.67, s*.76, 'hierro')
            for d in DM[1:]+[DM[3]+1.30]: y = d-R-.075; P.prism([(y-.05, .36), (y+.02, .34), (y+.045, .60), (y+.02, .84), (y-.05, .82)], 'x', s*.79, s*.91, 'polvo') if d < 7 else None; d < 7 and P.viga(Q(.85, y-.055, 1.08), Q(.85, y-.055, .26), .06, .024, X, 'hierro', 0); d < 7 and P.cyl(Q(.66, y-.05, .30), Q(.98, y-.05, .30), .026, 8, 'hierro')
            for d in (DM[1], DM[2]): P.tube([Q(1.02, d-.52, 1.66), Q(.96, d-.60, 1.05), Q(.86, d-.60, .40), Q(.85, d-.46, .12)], .016, 6, 'tubo', bend=.12)
            P.prism([(DT-.30, .94), (DT+.30, .94), (DT+.55, .84), (DT+.55, .76), (DT-.55, .76), (DT-.55, .84)], 'x', s*.67, s*.77, 'hierro'); P.prism([(-.42, .94), (.42, .94), (.10, 1.04), (-.10, 1.04)], 'x', s*.67, s*.77, 'hierro')
        # ---- cilindro y caja de distribucion: bloque de cara plana y cantos redondos
        q = rr((.70, .335), (1.415, 1.16), .19 if d2 else .10, 6 if d1 else 3 if d2 else 1); P.prism([(s*a, b) for a, b in q], 'y', .70, 1.58, 'cilindro', .012 if d1 else 0); P.prism([(s*a, b) for a, b in rr((.66, .30), (1.40, 1.12), .10, 1)], 'y', .85, 1.42, 'cilindro')
        for (x, z), r in (((XCI, ZCI), .245), ((XCI, 1.0), .150)):
            P.lathe(Q(x, .70, z), F, [(r, -.02), (r, .035), (r*.90, .06), (r*.35, .09), (r*.30, .13)] if d1 else [(r, -.02), (r*.9, .06)], (-18, -9, -6)[lv], 'cilindro'); d2 and P.lathe(Q(x, 1.58, z), -F, [(r, -.02), (r, .03), (r*.9, .05), (r*.42, .06), (r*.38, .15)] if d1 else [(r, -.02), (r*.9, .05)], (-16, -8, -4)[lv], 'cilindro')
            if d1: bridaje(P, Q(x, .66, z), F, r*.80, 9 if r > .2 else 6, 'hierro')
        P.cyl(Q(XCI, .60, ZCI), Q(XCI, -.36, ZCI), .055, 12, 'cilindro'); P.cyl(Q(XCI, .60, 1.0), Q(XCI, .42, 1.0), .042, 10, 'cilindro')
        if d2:
            P.lathe(Q(XCI, -.36, ZCI), F, [(.066, -.03), (.066, .03), (.04, .045), (0, .045)], 12, 'hierro'); P.lathe(Q(XCI, .36, ZCI), F, [(.085, 0), (.085, .06), (.06, .07)], 12, 'cilindro')
            P.lathe(Q(1.10, 1.14, 1.15), UP, [(.09, 0), (.09, .07), (.07, .08), (.07, .16), (.045, .18), (0, .19)], 12, 'cilindro'); P.lathe(Q(1.415, .92, 1.03), X, [(.05, 0), (.05, .015), (0, .02)], 12, 'cilindro'); P.box(Q(1.41, 1.03, .66), Q(1.42, 1.25, .82), 'hierro', 0); P.cyl(Q(1.30, .78, .33), Q(1.30, .78, .20), .024, 7, 'bronce'); P.cyl(Q(1.30, 1.50, .33), Q(1.30, 1.50, .20), .024, 7, 'bronce'); P.tube([Q(1.30, .78, .22), Q(1.30, .70, .16), Q(1.24, .62, .15)], .014, 6, 'hierro', bend=.04)
            P.tube([Q(1.30, 1.50, .24), Q(1.30, 1.62, .20), Q(1.05, 2.1, .19)], .012, 5, 'hierro', bend=.05); P.cyl(Q(.72, 1.14, 1.12), Q(.80, 1.30, 1.68), .11, 12, 'cilindro')
        # ---- guias de la cruceta, placa que las sujeta y viga de la distribucion
        for z0, z1 in ((.75, .81), (.95, 1.01)): z0 < .9 and P.box(Q(XCI-.055, 1.62, z0), Q(XCI+.055, 3.02, z1), 'blanco', .004)
        d2 and P.box(Q(XCI-.03, 1.62, .955), Q(XCI+.03, 3.02, 1.005), 'hierro', 0); P.prism([(s*.66, 1.30), (s*1.28, 1.30), (s*1.28, .74), (s*1.12, .74), (s*1.0, .96), (s*.66, 1.0)], 'y', 2.98, 3.03, 'hierro')
        P.box(Q(.66, 2.98, 1.40), Q(1.34, 4.30, 1.43), 'hierro', .003)
        if d2: P.box(Q(1.30, 3.02, 1.20), Q(1.325, 4.18, 1.41), 'hierro', 0); P.box(Q(.66, 4.27, 1.05), Q(1.33, 4.31, 1.42), 'hierro', 0); P.box(Q(1.20, 3.05, 1.42), Q(1.30, 3.12, 1.67), 'hierro', 0); P.box(Q(1.20, 4.18, 1.42), Q(1.30, 4.25, 1.67), 'hierro', 0)
        P.prism([(3.40, 1.21), (3.68, 1.21), (3.62, .97), (3.54, .94), (3.46, .97)], 'x', s*1.330, s*1.355, 'blanco', .003 if d1 else 0); P.cyl(Q(1.22, *PCO), Q(1.37, *PCO), .042, 10, 'blanco')
        P.cyl(Q(.3, 2.95, 1.33), Q(1.36, 2.95, 1.33), .045, 10, 'hierro'); P.prism([(2.90, 1.27), (2.88, 1.36), (2.95, 1.40), (3.10, 1.385), (3.36, 1.375), (3.385, 1.345), (3.36, 1.315), (3.10, 1.31), (3.0, 1.28)], 'x', s*1.335, s*1.365, 'blanco', .003 if d1 else 0); P.viga(Q(1.245, 3.345, 1.345), Q(1.245, 3.30, 1.03), .05, .022, X, 'blanco', 0)
        if d2:
            P.lathe(Q(1.37, *PCO), X, [(.05, 0), (.05, .006), (0, .008)], 12, 'rojo'); P.lathe(Q(1.365, 2.95, 1.335), X, [(.058, 0), (.058, .022), (0, .028)], 14, 'rojo'); P.lathe(Q(1.365, 3.345, 1.345), X, [(.026, 0), (.026, .014), (0, .016)], 9, 'rojo')
            # ---- engrasador, volante rojo y junta de rotula del vapor
            P.box(Q(1.10, 4.42, 1.05), Q(1.38, 4.82, 1.32), 'hierro', .010); P.box(Q(1.08, 4.40, 1.32), Q(1.40, 4.84, 1.345), 'hierro', 0); [P.cyl(Q(1.38, d, 1.12), Q(1.41, d, 1.12), .016, 6, 'laton') for d in (4.47, 4.57, 4.67, 4.77)]; [P.tube([Q(1.36, 4.50+.07*k, 1.08), Q(1.34, 4.45+.05*k, .98-.02*k), Q(1.22, 4.1-.2*k, .96-.02*k), Q(.80, 3.7-.4*k, .98)], .007, 4, 'cobre', bend=.06) for k in range(3)] if d1 else None
            c = V((s*1.44, 4.62, 1.23)); P.tube([c+V((0, .075*cos(a), .075*sin(a))) for a in np.linspace(0, 2*pi, 15 if d1 else 9)[:-1]], .010, 5, 'rojo', closed=False); P.viga(c+V((0, -.075, 0)), c+V((0, .075, 0)), .016, .010, X, 'rojo', 0); P.cyl(c-X*.06, c+X*.01, .014, 6, 'hierro'); P.viga(c-UP*.075, c+UP*.075, .016, .010, X, 'rojo', 0)
        P.cyl(Q(1.30, 3.62 if d2 else 4.4, 1.50), Q(1.30, 4.92, 1.47), .062, 10, 'tubo'); P.cyl(Q(1.30, 4.92, 1.47), Q(1.32, 5.62, 1.42), .080, 12, 'tubo'); d2 and [brida(P, Q(1.30, d, 1.465), (0, 1, 0), .105, .035) for d in (4.90, 5.0, 5.50)]; d2 and P.cyl(Q(1.31, 5.20, 1.445), Q(1.31, 5.26, 1.44), .088, 12, 'laton')
        P.tube([Q(1.30, 4.4, 1.50), Q(1.10, 3.4, 1.55), Q(.85, 1.6, 1.52), Q(.80, 1.30, 1.40)], .062, 9, 'tubo', bend=.2)
        d2 and P.tube([Q(1.42, 4.35, 1.62), Q(1.44, 4.55, 1.34), Q(1.46, 5.0, 1.20), Q(1.44, 5.5, 1.32), Q(1.42, 5.62, 1.60)], .013, 6, 'goma', bend=.18)
    for d in (-.45, 1.14, 2.95, 4.35, 5.75, 7.10, 8.30): P.box((-.61, d-.05, .58), (.61, d+.05, 1.24), 'bastidor', 0)
    P.box((-.62, .5, 1.24), (.62, 8.1, 1.28) if d2 else (.62, 4.9, 1.68), 'mate', 0); P.lathe((0, PV, 1.27), UP, [(.42, 0), (.42, .07), (.30, .10), (0, .11)], 20, 'hierro'); P.cyl((-.62, 3.6, 1.45), (.62, 3.6, 1.45), .10, 9, 'bastidor'); d2 and P.cyl((.25, .9, 1.42), (.25, 2.3, 1.42), .16, 14, 'bastidor')
def grupo(P, tras): deposito(P, tras); testero(P); bastidor(P)

# ================= RUEDAS Y BIELAS PROPIAS =================
def eje_motor(P, principal=False):
    for s, f in ((-1, 0), (1, -pi/2)):                                  # un costado va un cuarto de vuelta por detras del otro
        q = lambda x, p: V((s*x, *giro(f, p))); X = (s, 0, 0); llanta(P, s, R, .485); radios(P, s, 12, .13, .49, .030, .021)
        P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in (((.16, .79), (.15, .92), (.14, .945)) if P.lv == 0 else ((.16, .80), (.14, .945)))], (-16, -9, -4)[P.lv], 'rueda'); P.lathe((s*.945, 0, 0), X, [(.078, -.001), (.074, .006)], (-12, -7, -4)[P.lv], 'rojo')
        if P.lv < 2: P.cyl(q(.80, (0, -MAN)), q(.955, (0, -MAN)), .100, 14, 'rueda')
        P.lv < 2 and P.prism([giro(f, p) for p in ((-.11, 0), (-.085, -MAN), (.085, -MAN), (.11, 0))], 'x', s*.805, s*.935, 'rueda'); P.lv < 2 and P.cyl(q(.94, (0, -MAN)), q(1.28 if principal else 1.085, (0, -MAN)), .06 if principal else .045, 12, 'pulido')
        h = .20 if principal else .30; r = .49; a = math.acos(h/r); m = (10, 6, 4)[P.lv]; P.prism([giro(f, (r*sin(-a+2*a*i/m), r*cos(-a+2*a*i/m))) for i in range(m+1)], 'x', s*.80, s*.89, 'rueda', .006 if P.lv == 0 else 0)
        if principal: c = [giro(f, (0, -MAN)), giro(f, EXC)]; P.viga((s*1.30, *c[0]), (s*1.30, *c[1]), .10, .05, X, 'blanco', .008); P.cyl((s*1.268, *c[0]), (s*1.335, *c[0]), .09, 14, 'blanco'); P.cyl((s*1.275, *c[1]), (s*1.395, *c[1]), .040, 12, 'pulido'); P.lv < 2 and P.lathe((s*1.335, *c[0]), X, [(.062, 0), (.062, .006), (0, .008)], 14, 'rojo')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .09, 12, 'polvo')
def eje_libre(P):
    for s in (1, -1): llanta(P, s, RL, RL-.095); radios(P, s, 8, .10, RL-.09, .030, .021, .2) if P.lv < 2 else radios(P, s, 6, .0, RL-.05, .034, .030, .2); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in (((.135, .79), (.13, .915), (.12, .93)) if P.lv == 0 else ((.135, .80), (.12, .93)))], (-14, -8, -4)[P.lv], 'rueda'); P.lathe((s*.93, 0, 0), (s, 0, 0), [(.066, -.001), (.062, .006)], (-12, -7, -4)[P.lv], 'rojo')
    P.cyl((-.78, 0, 0), (.78, 0, 0), .08, 10, 'polvo')
def corredera(P, s):
    n = (9, 5, 3)[P.lv]; zz = np.linspace(-.27, .27, n); cu = lambda z: .055*(z/.27)**2          # arco abierto hacia delante
    P.prism([(-cu(z)-.046, z) for z in zz]+[(-cu(z)+.046, z) for z in zz[::-1]], 'x', s*1.25, s*1.295, 'blanco'); P.prism([(-.095, -.24), (-.01, -.26), (.040, -BCO), (.0, -BCO-.042), (-.040, -BCO), (-.09, -.31)], 'x', s*1.25, s*1.33, 'blanco'); P.cyl((s*1.25, 0, -BCO), (s*1.39, 0, -BCO), .030, 10, 'blanco')
    if P.lv < 2: lamina(P, [(s*1.2962, -cu(z)-.017, z) for z in np.linspace(-.21, .21, 5)]+[(s*1.2962, -cu(z)+.017, z) for z in np.linspace(.21, -.21, 5)], 'mate', (s, 0, 0)); P.lathe((s*1.30, 0, -TAC), (s, 0, 0), [(.026, 0), (.026, .012), (0, .014)], 10, 'rojo')
def palanca(P, s): L = ZPA-ZBA; P.loft([[V((s*x, y, z)) for x, y in ((1.258, -w), (1.29, -w), (1.29, w), (1.258, w))] for z, w in ((.03, .036), (-.10, .042), (-.35, .032), (-L, .024))], 'blanco'); ojo(P, s, 0, 0, .042, 1.254, 1.296); ojo(P, s, 0, -L, .038, 1.254, 1.296)
def vastago(P, s): P.cyl((s*XCI, -.62, 0), (s*XCI, .16, 0), .026, 9, 'pulido'); P.cyl((s*(XCI-.02), 0, 0), (s*1.30, 0, 0), .024, 9, 'blanco')
PIEZAS = {**r141f.PIEZAS, 'Corredera': corredera, 'Palanca': palanca, 'Vastago': vastago}

# ================= CUERPO CENTRAL =================
def caldera(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; n = (56, 40, 22)[lv]
    # ---- frente de la caja de humos: anillo remachado y puerta
    P.lathe((0, 6.17, ZC), F, [(RH-.02, -.06), (1.045, -.05), (1.045, .02), (1.02, .035), (.90, .04), (.80, .06), (.50, .09), (0, .10)] if d2 else [(RH, -.05), (1.045, 0), (.8, .06), (0, .10)], n, 'humo')
    if d1: [remache(P, (1.012*sin(f), 6.135, ZC+1.012*cos(f)), F, .014, 'humo') for f in np.linspace(0, 2*pi, 41)[:-1] if cos(f) > -.8]
    P.lathe((0, 7.78, ZC), (0, 1, 0), [(RH+.012, -.02), (RH+.012, .03), (RC+.004, .05)], n, 'humo', False)
    for d in (tex.BAN if d1 else ()): f1 = pi if d < HF else pi/2+.02; m = round(20*f1/pi); [P.loft([[B(s, f1*i/m, d+b, o) for b, o in ((-.028, -.002), (-.026, .007), (.026, .007), (.028, -.002))] for i in range(m+1)], 'negro', False, False, flip=s > 0) for s in (1, -1)]
    # ---- chimenea, silenciador, domo, valvulas de seguridad, silbato
    P.lathe((0, 7.08, 0), UP, [(.46, 3.52), (.44, 3.66), (.36, 3.70), (.305, 3.78), (.278, 3.92), (.285, 4.04), (.33, 4.12), (.377, 4.145), (.377, 4.19), (.345, ALTO), (.27, ALTO), (.25, 4.0)] if d1 else [(.46, 3.52), (.40, 3.69), (.29, 3.82), (.285, 4.02), (.377, 4.15), (.36, ALTO), (.27, ALTO), (.25, 4.05)] if d2 else [(.44, 3.55), (.29, 3.8), (.377, 4.16), (.36, ALTO)], 32, 'humo'); P.lathe((0, 7.08, 4.08), UP, [(.27, 0), (0, .001)], 16, 'mate')
    P.cyl((0, 7.62, 3.55), (0, 7.62, 4.10), .105, 14, 'humo'); P.lathe((0, 7.62, 4.05), UP, [(.115, 0), (.115, .05), (.07, .055)], 14, 'humo') if d2 else None
    P.lathe((0, 9.09, 0), UP, [(.58, 3.46), (.535, 3.60), (.50, 3.68), (.49, 3.76), (.49, 3.98), (.47, 4.07), (.41, 4.135), (.28, 4.175), (.10, 4.185), (.05, 4.20), (0, 4.20)] if d2 else [(.55, 3.5), (.49, 3.7), (.49, 4.0), (.36, 4.16), (0, 4.19)], 36, 'negro')
    for d in (12.60, 12.92): P.lathe((0, d, 3.60), UP, [(.095, 0), (.095, .08), (.062, .09), (.062, .22), (.075, .23), (.075, .27), (.03, .29), (.03, .34), (0, .345)] if d2 else [(.09, 0), (.065, .30), (0, .34)], 14, 'bronce')
    if d2: P.lathe((.16, 13.45, 3.58), UP, [(.05, 0), (.03, .02), (.03, .18), (.045, .20), (.045, .38), (.02, .40), (0, .41)], 12, 'laton'); P.box((-.30, 13.25, 3.55), (-.05, 13.62, 3.74), 'hierro', .02); P.tube([(.16, 6.62, 3.58), (.16, 6.60, 4.10), (.22, 6.60, 4.18)], .010, 6, 'negro', bend=.03); P.lathe((.20, 6.62, 4.05), UP, [(0, 0), (.035, .02), (.035, .10), (0, .12)], 8, 'aluminio')
    if d2: P.box((-.22, 6.30, 3.64), (.22, 6.62, 3.655), 'negro', 0); [P.cyl((x, d, 3.60), (x, d, 3.65), .012, 6, 'negro') for x in (-.2, .2) for d in (6.33, 6.6)]; P.box((-.16, 7.98, 3.60), (.16, 8.22, 3.70), 'negro', .01)
    # ---- calderines del aire
    for s in (1, -1):
        Q = lambda x, d, z: V((s*x, d, z)); P.lathe(Q(.62, 11.10, 3.83), (0, 1, 0), [(0, 0), (.10, .012), (.155, .05), (.175, .10), (.175, 1.18), (.155, 1.23), (.10, 1.268), (0, 1.28)] if d2 else [(.10, 0), (.175, .09), (.175, 1.19), (.10, 1.28)], 20, 'negro'); [P.box(Q(.40, d-.025, 3.40), Q(.78, d+.025, 3.70), 'negro', 0) for d in (11.35, 12.10)]
        if d2: [P.lathe(Q(.62, d, 3.83), (0, 1, 0), [(.182, -.022), (.182, .022)], 18, 'negro', True) for d in (11.35, 12.10)]; P.lathe(Q(.62, 11.10, 3.83), F, [(.05, -.02), (.05, .03), (.02, .04), (.02, .07), (0, .07)], 10, 'hierro'); P.lathe(Q(.785, 11.40, 3.90), (s, 0, .4), [(.05, 0), (.05, .02), (.025, .03), (0, .04)], 12, 'hierro')
def costado(P, G, s):
    """un costado del cuerpo central: plataforma, viga, tuberias y aparatos. s = 1, izquierda"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; X = V((s, 0, 0)); Q = lambda x, d, z: V((s*x, d, z)); f0 = 1.24; Nf = lambda f: V((s*sin(f), 0, cos(f))); b = lambda f, d, o=0.: B(s, f, d, o)
    # ---- plataforma con su borde rojo, alas de la viga y cartelas
    estriada(P, [Q(.36, B0, ZP), Q(XP-.02, B0, ZP)], [Q(.36, CB0, ZP), Q(XP-.02, CB0, ZP)], UP); P.box(Q(.36, B0, ZP-.04), Q(XP-.02, B1, ZP-.012), 'negro', 0); P.box(Q(XP-.02, B0, ZP-.105), Q(XP, B1, ZP+.002), 'rojo', 0); P.box(Q(.9, CB1, ZP-.012), Q(XP-.02, B1, ZP), 'negro', 0); P.box(Q(.70, B0, ZP-.105), Q(XP, B0+.015, ZP), 'negro', 0)
    q = [(B0+.03, 1.45), (6.43, 1.31), (8.77, .97), (13.97, .97), (16.07, 1.33), (B1-.03, 1.45)]
    for (a, z0), (c, z1) in (zip(q, q[1:]) if d2 else ()): P.loft([[Q(x, d, z+e) for x, e in ((XV-.02, 0), (XV+.10, 0), (XV+.10, .016), (XV-.02, .016))] for d, z in ((a, z0), (c, z1))], 'negro', flip=s > 0)
    if d1:
        zv = lambda d: float(np.interp(d, *zip(*q))); [remache(P, Q(XV, d, zv(d)+.055), X, .013, 'negro') for d in np.arange(5.7, 16.9, .28)]
        for d in (7.35, 8.72, 11.70, 14.45, 15.6): P.box(Q(XV, d-.03, zv(d)+.10), Q(XV+.012, d+.03, ZP-.10), 'negro', 0); [remache(P, Q(XV+.012, d, z), X, .013, 'negro') for z in np.arange(zv(d)+.16, 1.6, .12)]
    if d2: [P.prism([(XV, ZP-.04), (XP-.03, ZP-.04), (XV, ZP-.24)] if s > 0 else [(-XV, ZP-.04), (-XP+.03, ZP-.04), (-XV, ZP-.24)], 'y', d-.006, d+.006, 'negro') for d in np.arange(6.3, 16.6, 1.03)]
    # ---- escaleras y mastiles con bolas
    for d0, d_, zs, za, zb in ((5.47, 5.97, (1.27, .85), 1.27, 2.38), (15.31, 15.94, (1.26, .85, .45), 1.42, 3.03)):
        for d in (d0, d_): P.box(Q(1.47, d-.022, zs[-1]), Q(1.482, d+.022, ZP-.1), 'negro', 0); d2 and P.cyl(Q(1.585, d-.02, za), Q(1.585, d-.02, zb), .013, 7, 'negro'); d2 and [bola(P, Q(1.585, d-.02, z)) for z in ((zb,) if za < 1.3 else (za, zb))]; d2 and P.box(Q(1.53, d-.035, ZP-.06), Q(1.60, d-.005, ZP-.03), 'negro', 0)
        for z in zs: P.box(Q(1.40, d0, z), Q(1.60, d_, z+.016), 'negro', 0); d2 and P.box(Q(1.592, d0, z-.03), Q(1.604, d_, z+.016), 'negro', 0)
    # ---- silla de la caja de humos con su agujero, y estribos del hogar
    P.prism([(6.62, ZP), (7.24, ZP), (7.18, 2.08), (6.66, 2.08)], 'x', s*.80, s*.93, 'negro', .004 if d1 else 0); d2 and P.lathe(Q(.93, 6.92, 1.93), X, [(.085, 0), (.085, .012), (.06, .013), (.055, .002), (0, .001)], 16, 'mate'); P.box(Q(.78, 6.58, ZP), Q(1.02, 7.28, ZP+.03), 'negro', 0)
    if d2: [P.box(Q(1.03, d-.05, 1.76), Q(1.09, d+.05, 1.84), 'hierro', .004) for d in np.arange(12.2, 13.8, .22 if d1 else .5)]
    # ---- pasamanos de la caldera
    if d2: P.cyl(Q(1.115, 6.35, 2.96), Q(1.115, 13.94, 2.96), .015, 7, 'negro'); [P.cyl(b(1.26, d), Q(1.125, d, 2.96), .013, 6, 'negro') for d in np.linspace(6.5, 13.7, 8 if d1 else 5)]
    # ---- tapones de lavado: cupulas de cobre y tapas negras
    if d2:
        for i, d in enumerate((12.09, 12.45, 12.63, 12.81, 13.08, 13.27, 13.45)):
            big = i in (2, 5); P.lathe(b(1.17, d), Nf(1.17), [(.085, 0), (.085, .02), (.055, .025), (.055, .045), (0, .05)] if big else [(.055, 0), (.052, .025), (.032, .048), (0, .056)], 14, 'negro' if big else 'cobre')
        P.lathe(b(1.0, 13.80), Nf(1.0), [(.055, 0), (.052, .025), (.032, .048), (0, .056)], 12, 'cobre'); P.lathe(b(.75, 11.90), Nf(.75), [(.085, 0), (.085, .025), (0, .035)], 14, 'negro'); [P.lathe(Q(1.03, d, 2.18), X, [(.045, 0), (.045, .02), (.02, .025), (0, .04)], 10, 'hierro') for d in (12.55, 13.30)]
    # ---- alimentacion: valvula de laton con su bajante
    c = b(1.36, 9.22 if s > 0 else 9.26, .07); P.cyl(c-UP*.10, c+UP*.08, .042, 10, 'laton'); P.cyl(c-V((0, .30 if s > 0 else -.30, 0)), c, .028, 9, 'laton')
    if d2: P.lathe(b(1.36, c.y), Nf(1.36), [(.085, 0), (.085, .015), (.045, .02), (.045, .05)], 14, 'negro'); [P.lathe(c-V((0, e, 0)), (0, -1, 0), [(.044, -.02), (.044, .02)], 10, 'laton', True) for e in ((.12, .20) if s > 0 else (-.12, -.20))]
    if s > 0: P.tube([c-UP*.08, c-UP*.30, Q(1.18, 9.40, 2.48), Q(1.22, 9.40, 2.40)], .038, 9, 'tubo', bend=.10)
    else: P.tube([c-UP*.08, c-UP*.45, Q(1.12, 9.24, 1.98), Q(1.14, 9.24, ZP)], .042, 9, 'cobre', bend=.10); P.cyl(Q(1.13, 9.24, ZP), Q(1.13, 9.24, ZP+.10), .062, 9, 'laton')
    if s > 0:
        # ---- bomba de alimentacion: tres cuerpos sobre dos pares de cilindros
        x = 1.29; P.box((1.08, 9.12, ZP), (1.50, 9.44, ZP+.05), 'negro', 0); P.box((1.08, 10.40, ZP), (1.50, 10.74, ZP+.05), 'negro', 0)
        P.lathe((x, 9.10, 2.0), (0, 1, 0), [(0, 0), (.12, 0), (.165, .02), (.165, .09), (.145, .10), (.145, .34), (.165, .35), (.165, .40), (.09, .42), (.09, .52), (.15, .54), (.155, .60), (.155, 1.04), (.15, 1.10), (.09, 1.12), (.09, 1.22), (.165, 1.24), (.165, 1.29), (.145, 1.30), (.145, 1.52), (.165, 1.53), (.165, 1.60), (.12, 1.62), (0, 1.62)] if d1 else [(.16, 0), (.16, .40), (.10, .42), (.10, .52), (.155, .55), (.155, 1.08), (.10, 1.12), (.10, 1.22), (.16, 1.24), (.16, 1.62)], 18, 'cilindro')
        for d0 in (9.17, 10.42): P.box((x-.17, d0, 1.98), (x+.17, d0+.29, 2.36), 'cilindro', .03); P.box((x-.19, d0-.02, 2.36), (x+.19, d0+.31, 2.41), 'cilindro', .008); d2 and P.lathe((x+.17, d0+.145, 2.20), X, [(.085, 0), (.085, .02), (.03, .025), (.03, .04), (0, .04)], 14, 'cilindro'); d2 and [P.box((x-.20, d0+.02, z), (x+.20, d0+.27, z+.02), 'cilindro', 0) for z in (2.08, 2.30)]; d2 and P.cyl((x+.10, d0+.145, 2.41), (x+.10, d0+.145, 2.50), .022, 8, 'laton')
        P.lathe((x, 9.93, 2.10), UP, [(.14, 0), (.14, .10), (.12, .14), (.085, .18), (.085, .22), (.10, .225), (.10, .25), (.045, .26), (.045, .36), (0, .37)], 14, 'cilindro'); d2 and P.lathe((x+.150, 9.92, 2.02), X, [(.050, 0), (.050, .008), (0, .010)], 14, 'aluminio')
        if d1: [bridaje(P, (x, d, 2.0), (0, e, 0), .125, 8, 'hierro') for d, e in ((9.10, -1), (10.72, 1))]
        d2 and [P.cyl((x, d, ZP), (x, d, 1.90), .035, 8, 'negro') for d in (9.70, 10.18)]
        # ---- turbina pequena, colador y sus tubos
        P.lathe((1.30, 7.44, 1.94), (0, 1, 0), [(0, 0), (.06, 0), (.11, .02), (.11, .10), (.085, .12), (.085, .20), (.125, .22), (.125, .34), (.085, .36), (.085, .46), (.095, .47), (.095, .58), (.05, .60), (0, .60)] if d2 else [(.10, 0), (.10, .60)], 16, 'cilindro'); P.box((1.18, 7.56, ZP), (1.42, 7.92, 1.86), 'negro', .01)
        P.lathe((1.36, 11.07, ZP), UP, [(.105, 0), (.105, .02), (.085, .03), (.085, .15), (.11, .16), (.11, .19), (.05, .20), (.05, .24), (0, .25)] if d2 else [(.10, 0), (.10, .22)], 14, 'cilindro')
        P.tube([b(.35, 7.95, .06), b(.75, 7.90, .06), b(1.25, 7.72, .06), b(1.55, 7.72, .08), Q(1.30, 7.66, 2.35), Q(1.30, 7.66, 2.05)], .040, 9, 'tubo', bend=.14); d2 and P.tube([b(.35, 7.42, .06), b(.9, 7.42, .05), b(1.35, 7.55, .05), b(1.65, 7.60, .06), Q(1.22, 7.58, 2.04)], .024, 8, 'laton', bend=.14)
        P.tube([b(.45, 6.75, .05), b(.62, 6.70, .05), b(.62, 8.0, .05), b(.62, 11.0, .05)], .024, 7, 'tubo', bend=.12); d2 and P.tube([b(.62, 6.72, .05), b(.95, 6.66, .05), b(1.5, 6.62, .04), b(1.75, 6.62, .04)], .016, 6, 'laton', bend=.10)
        # ---- haz de tubos de los calderines a la bomba y a la cabina
        P.tube([Q(.62, 11.06, 3.70), b(.80, 11.0, .06), b(1.25, 11.0, .06), b(1.42, 10.80, .07), b(1.42, 10.2, .07), b(1.42, 9.95, .10), Q(1.29, 9.93, 2.42)], .034, 8, 'tubo', bend=.12)
        P.tube([b(.60, 11.42, .06), b(1.0, 11.42, .06), b(1.44, 11.42, .06), b(1.48, 11.28, .06), b(1.48, 10.3, .06)], .040, 8, 'tubo', bend=.12)
        for k in range(3 if d2 else 1): P.tube([b(.85, 12.28+.07*k, .04), b(1.25, 12.28+.07*k, .04), b(1.45+.05*k, 12.10+.05*k, .04), b(1.45+.05*k, 10.4+.1*k, .05), Q(1.20, 10.1+.1*k, 2.44)], .020, 6, 'tubo', bend=.12)
        P.tube([Q(1.22, 10.72, 2.28), Q(1.24, 11.30, 2.28), Q(1.30, 11.60, 2.20), Q(1.36, 11.62, 1.95), Q(1.36, 11.62, ZP)], .036, 8, 'tubo', bend=.12)
        forrada(P, [Q(1.20, 12.05, 2.02), Q(1.20, 13.90, 2.02)], .092); P.tube([Q(1.20, 12.05, 2.02), Q(1.18, 11.80, 1.98), Q(1.14, 11.45, ZP-.03)], .075, 10, 'tubo', bend=.15); d2 and [brida(P, Q(1.20, d, 2.02), (0, 1, 0), .115, .03) for d in (12.05, 13.90)]
        if d2:
            for k in range(3): P.tube([Q(1.20, 9.5+.35*k, 2.46), b(1.50+.02*k, 9.9+.3*k, .05), b(1.50+.03*k, 11.6, .05), b(1.38+.03*k, 12.9, .05), b(1.22+.05*k, 13.6, .05), b(1.20+.05*k, 13.95, .05)], .009, 5, 'cobre', bend=.25)
            P.tube([b(1.35, 13.90, .06), b(1.38, 13.76, .06), b(1.6, 13.74, .08), Q(1.16, 13.76, 2.10), Q(1.14, 13.76, ZP)], .024, 7, 'cobre', bend=.10); P.box(b(1.2, 13.86, .02), b(1.75, 13.93, .06), 'hierro', 0)
            for k in range(5 if d1 else 2): z = 2.95-.11*k; P.cyl(Q(1.10, 13.86, z), Q(1.13, 13.97, z), .018, 6, 'laton')
    else:
        # ---- compresor de aire de dos cuerpos
        x = 1.21; P.lathe(Q(x, 7.22, 2.03), UP, [(0, 0), (.10, 0), (.135, .02), (.135, .05), (.115, .06), (.115, .30), (.135, .31), (.135, .35), (.06, .37), (.06, .47), (.13, .49), (.13, .53), (.105, .54), (.105, .82), (.13, .83), (.13, .88), (.06, .90), (.06, .99), (0, 1.0)] if d1 else [(.125, 0), (.125, .35), (.06, .37), (.06, .47), (.12, .49), (.12, .88), (.06, .90), (.05, .99)], 16, 'cilindro'); P.box(Q(.93, 7.08, 2.30), Q(1.12, 7.36, 2.80), 'negro', .01)
        if d1: [P.lathe(Q(x, 7.22, 2.10+.034*i), UP, [(.128, 0), (.128, .012)], 14, 'cilindro') for i in range(6)]
        if d2: P.lathe(Q(x, 7.42, 2.62), UP, [(.045, 0), (.045, .30), (.02, .32), (.02, .40), (0, .40)], 10, 'laton'); P.tube([Q(x-.02, 7.24, 3.0), Q(x-.05, 7.26, 3.12), b(.95, 7.45, .06), b(.55, 7.50, .06), b(.25, 7.40, .06)], .030, 8, 'cobre', bend=.10); P.tube([Q(x, 7.36, 2.15), Q(x+.02, 7.60, 2.12), Q(x, 7.62, ZP)], .022, 7, 'tubo', bend=.08); P.tube([Q(x-.02, 7.10, 2.55), Q(1.12, 6.85, 2.50), b(1.75, 6.80, .05), Q(1.05, 6.80, ZP)], .022, 7, 'tubo', bend=.10)
        P.tube([b(.35, 6.70, .05), b(.62, 6.75, .05), b(.62, 8.0, .05), b(.62, 11.1, .05)], .030, 8, 'tubo', bend=.12); d2 and P.tube([b(.80, 7.4, .05), b(.80, 11.6, .05), b(.70, 11.9, .05)], .022, 7, 'tubo', bend=.12); d2 and P.tube([b(.50, 7.35, .05), b(.50, 8.2, .05), b(.72, 8.6, .05), b(.72, 11.2, .05)], .018, 6, 'cobre', bend=.12)
        # ---- tubo grueso calorifugado del vapor, que baja delante de la cabina
        P.tube([Q(.45, 11.72, 3.72), Q(.80, 12.05, 3.62), Q(1.06, 12.75, 3.30), Q(1.17, 13.02, 2.90), Q(1.19, 13.02, 2.30), Q(1.19, 12.82, 2.02), Q(1.19, 12.10, 2.0)], .085, 12, 'tubo', bend=.22, seg=5); P.cyl(Q(1.19, 12.95, 2.0), Q(1.19, 13.95, 2.0), .080, 12, 'tubo'); d2 and [brida(P, Q(1.19, d, 2.0), (0, 1, 0), .12, .035) for d in (12.10, 12.30, 13.30)]; P.lathe(Q(1.19, 11.62, 2.0), (0, 1, 0), [(0, 0), (.09, 0), (.12, .03), (.12, .18), (.07, .22), (.07, .32), (.12, .34), (.12, .46), (0, .48)], 14, 'cilindro')
        # ---- engrasadores mecanicos con su haz de tubillos de cobre
        for d in (10.35, 10.92):
            P.box(Q(1.14, d-.16, ZP+.03), Q(1.42, d+.16, 2.06), 'cilindro', .012); P.box(Q(1.12, d-.18, 2.06), Q(1.44, d+.18, 2.085), 'cilindro', 0)
            if d2: P.lathe(Q(1.42, d, 1.92), X, [(.055, 0), (.055, .03), (.02, .04), (.02, .08), (0, .08)], 12, 'aluminio'); [P.cyl(Q(1.30, d+e, 2.085), Q(1.30, d+e, 2.13), .016, 6, 'laton') for e in (np.arange(-.13, .14, .052) if d1 else (-.1, .1))]
        if d2:
            for k in range(6 if d1 else 3): P.tube([Q(1.28, 10.24+.05*k, 2.10), Q(1.20, 10.0+.03*k, 2.20+.022*k), Q(1.16, 9.3, 2.20+.024*k), Q(1.14, 8.1-.12*k, 2.12+.03*k), Q(1.12, 7.9-.16*k, ZP)], .008, 5, 'cobre', bend=.12)
            for k in range(4 if d1 else 2): P.tube([b(1.10+.05*k, 13.95, .05), b(1.10+.05*k, 13.62-.05*k, .05), b(1.55, 13.45-.06*k, .06), b(1.60, 12.6-.1*k, .06), Q(1.12, 11.4-.1*k, 2.22+.03*k), Q(1.28, 11.0-.05*k, 2.12)], .009, 5, 'cobre', bend=.12)
            for k in range(5 if d1 else 2): z = 2.95-.11*k; P.cyl(Q(1.10, 13.84, z), Q(1.13, 13.97, z), .018, 6, 'laton')
        # ---- inyector de bronce bajo la plataforma, con sus tubos de cobre
        P.lathe(Q(1.42, 14.62, 1.42), (0, 1, 0), [(0, 0), (.035, 0), (.05, .02), (.05, .10), (.035, .12), (.035, .20), (.065, .22), (.065, .32), (.035, .34), (.035, .42), (.05, .43), (.05, .50), (0, .51)] if d2 else [(.05, 0), (.05, .5)], 12, 'bronce'); P.tube([Q(1.42, 15.10, 1.42), Q(1.42, 15.7, 1.40), Q(1.36, 16.2, 1.45)], .034, 8, 'cobre', bend=.10); P.tube([Q(1.42, 14.64, 1.42), Q(1.42, 14.1, 1.36), Q(1.42, 12.3, 1.34), Q(1.42, 11.95, 1.42), Q(1.42, 11.90, 1.64)], .032, 8, 'cobre', bend=.10)
        if d2: P.cyl(Q(1.42, 14.89, 1.40), Q(1.42, 14.89, 1.27), .030, 9, 'bronce'); P.tube([Q(1.42, 14.98, 1.44), Q(1.45, 15.22, 1.50), Q(1.46, 15.20, 1.58), Q(1.46, 15.0, 1.60), Q(1.46, 13.7, 1.57)], .026, 7, 'laton', bend=.08); [P.cyl(Q(1.42, d, 1.45), Q(1.42, d, 1.64), .016, 6, 'hierro') for d in (14.76, 14.92)]
    # ---- tubo de vapor a lo largo de la viga
    if s > 0 or d2: P.tube([Q(1.33, 5.62, 1.42), Q(1.35, 7.6, 1.36), Q(1.35, 11.4, 1.28), Q(1.35, 14.5, 1.33), Q(1.33, LT-5.62, 1.42)], .048 if s > 0 else .040, 9, 'tubo', bend=.3)
    if d2 and s > 0: P.lathe(Q(1.36, 11.52, 1.10), UP, [(.05, 0), (.075, .03), (.075, .10), (.05, .14), (.05, .26), (.08, .30), (.08, .40), (.05, .42), (.05, .54)], 12, 'cilindro'); [brida(P, Q(1.35, d, 1.29), (0, 1, 0), .075) for d in (11.38, 11.66)]
    if d2: P.tube([Q(1.44, 5.9, 1.60), Q(1.44, 16.8, 1.60)], .016, 6, 'tubo')
def bajos(P, G):
    lv = P.lv; d2 = lv < 2; P.box((-.70, B0+.02, ZP-.06), (.70, 6.3, ZP-.02), 'negro', 0)
    for d in (PV, LT-PV): P.box((-XV+.02, d-.32, 1.40), (XV-.02, d+.32, 1.66), 'bastidor', 0)
    for d in (B0+.08, 8.75, 11.20, B1-.08): P.box((-XV+.02, d-.04, 1.10 if 8 < d < 12 else 1.48), (XV-.02, d+.04, 1.62), 'bastidor', 0)
    P.box((-.98, HF+.05, 1.20), (.98, CB0-.10, ZP-.02), 'mate', 0); P.prism([(HF+.05, 1.20), (CB0-.1, 1.20), (CB0-.45, .72), (HF+.35, .72)], 'x', -.80, .80, 'mate'); P.box((-1.22, 14.0, 1.52), (1.22, 16.3, 1.60), 'bastidor', 0)
    if d2: P.cyl((-.55, 11.55, .92), (.55, 11.55, .92), .13, 14, 'bastidor'); P.cyl((0, 11.55, .92), (0, 12.3, 1.0), .05, 9, 'tubo'); [P.tube([(x, 11.4, 1.0), (x, 10.0, 1.05), (x, 8.4, 1.2), (x, 7.5, 1.55)], .032, 7, 'tubo', bend=.2) for x in (-.5, .45)]; P.cyl((-.62, 9.7, 1.30), (-.62, 11.0, 1.30), .17, 14, 'bastidor')
def cabina(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; xs = np.linspace(-1.60, 1.60, (19, 11, 7)[lv]); z = lambda x: zt(x)+.004; q = [(x, z(x)+.03) for x in xs]+[(x, z(x)) for x in xs[::-1]]
    P.loft([[V((x, d, zz)) for x, zz in q] for d in (13.85, 16.43)], 'techo')
    for s in (1, -1):
        X = V((s, 0, 0)); Q = lambda x, d, zz: V((s*x, d, zz)); P.cyl(Q(1.60, 13.85, z(1.6)+.012), Q(1.60, 16.43, z(1.6)+.012), .024, 7, 'negro') if d2 else None
        placa(P, 'num', Q(XC, 14.66, 2.095), (0, s, 0), UP, .595, .185, X, .012); placa(P, 'fab', Q(XC, 14.65, 2.45), (0, s, 0), UP, .38, .285, X, .012, [(0, .16), (0, .84)]+[(.5-.5*cos(a), .84+.16*sin(a)) for a in np.linspace(.35, pi-.35, (7, 5, 3)[lv])]+[(1, .84), (1, .16)]+[(.5+.5*cos(a), .16-.16*sin(a)) for a in np.linspace(.35, pi-.35, (7, 5, 3)[lv])]); placa(P, 'rombo', Q(XC, 14.12, 1.875), (0, s, 0), UP, .15, .20, X, .003, r141f.ROMB)
        placa(P, 'freno', Q(XC, 14.51, 1.900), (0, s, 0), UP, .26, .145, X, .003); placa(P, 'datos', Q(XC, 14.86, 1.898), (0, s, 0), UP, .23, .165, X, .003); placa(P, 'uic', Q(XC, 14.62, 1.788), (0, s, 0), UP, .27, .036, X, .003)
        # ---- junquillos, cristal, apoyabrazos y pasamanos
        co = lambda a, b, o: Q(XC+o, a, b)
        if d1: marco(P, vent(lv), co, .0, .030, .0, .012, 'negro'); marco(P, puerta(lv), co, .0, .022, .0, .010, 'negro'); P.box(Q(XC-.02, 14.72, 2.935), Q(XC+.07, 15.28, 2.965), 'negro', .01); P.cyl(Q(XC+.045, 14.02, 2.82), Q(XC+.045, 15.24, 2.82), .013, 7, 'negro'); [P.cyl(Q(XC, d, 2.82), Q(XC+.045, d, 2.82), .014, 6, 'negro') for d in (14.06, 14.65, 15.2)]; P.cyl(Q(XC+.05, 15.29, 2.86), Q(XC+.05, 15.92, 2.86), .009, 6, 'negro')
        q = vent(lv); lamina(G, [Q(XC-.012, a, b) for a, b in q], '$cristal', X); lamina(G, [Q(XC-.013, a, b) for a, b in q], '$cristal', -X)
        for d, e in ((CB0, -1), (CB1, 1)):
            q = ovalo(lv); lamina(G, [Q(a, d-e*.012, b) for a, b in q], '$cristal', (0, e, 0)); lamina(G, [Q(a, d-e*.013, b) for a, b in q], '$cristal', (0, -e, 0)); d2 and marco(P, q, lambda a, b, o: Q(a, d+e*o, b), 0, .028, 0, .014, 'negro')
        d2 and P.tube([Q(1.44, CB0, 3.52), Q(1.44, CB0-.08, 3.52), Q(1.44, CB0-.08, 2.98), Q(1.44, CB0, 2.98)], .015, 7, 'negro', bend=.03)
        # ---- forro interior con los mismos huecos
        for ext, hu, mp, nn in (([(CB0+.02, ZP+.03), (CB1-.02, ZP+.03), (CB1-.02, zt(XC)-.02), (CB0+.02, zt(XC)-.02)], [vent(lv), puerta(lv)], lambda a, b: Q(XC-.03, a, b), -X), (frentes(lv, False), [ovalo(lv)], lambda a, b: Q(a, CB0+.025, b), (0, 1, 0)), (frentes(lv, True), [ovalo(lv)], lambda a, b: Q(a, CB1-.025, b), (0, -1, 0))):
            pts = ext+[p for h in hu for p in h]; [lamina(P, [mp(*pts[i]) for i in t], 'interior', nn) for t in tessellate_polygon([[V((*p, 0)) for p in h] for h in [ext]+hu])]
        for d in (15.31, 15.94): P.box(Q(XC-.032, d-(.012 if d < 15.5 else 0), ZP+.03), Q(XC, d+(0 if d < 15.5 else .012), 2.93 if d < 15.5 else 3.5), 'negro', 0)
        P.box(Q(XC-.032, 15.31, ZP), Q(XC, 15.94, 1.80), 'negro', 0)
        if d2: P.cyl(Q(1.12, 15.0, ZP), Q(1.12, 15.0, 2.32), .025, 8, 'negro'); P.lathe(Q(1.12, 15.0, 2.32), UP, [(.17, 0), (.18, .03), (.17, .06), (0, .07)], 16, 'cuero'); P.box(Q(1.36, 14.86, 2.52), Q(1.40, 15.14, 2.84), 'cuero', .01)
    # ---- ventilador del techo, frente del hogar y suelo
    P.box((-.42, 14.45, 4.12), (.42, 16.0, 4.205), 'techo', .008); P.box((-.46, 14.40, 4.205), (.46, 16.05, 4.22), 'techo', 0); d2 and P.lathe((.55, 14.05, 4.10), UP, [(.05, 0), (.05, .05), (.02, .06), (.02, .10), (0, .11)], 10, 'negro')
    q = [(-.94, 1.79), (.94, 1.79)]+[(.94*cos(a), 2.70+.90*sin(a)) for a in np.linspace(0, pi, (17, 9, 5)[lv])]; P.prism(q, 'y', CB0, CB0+.16, 'interior'); lamina(P, [(x, CB0+.162, zz) for x, zz in q], '#uv', (0, 1, 0), [tex.uv_rect(tex.HOG, .5-x/1.9, (zz-1.79)/1.86) for x, zz in q]); P.box((-XC+.03, CB0, ZP-.01), (XC-.03, CB1, ZP+.035), 'polvo', 0)
    if d2:
        P.viga((-.30, CB0+.26, 3.22), (.34, CB0+.26, 3.05), .035, .02, (0, 1, 0), 'pulido', 0); P.cyl((0, CB0+.16, 3.14), (0, CB0+.27, 3.14), .035, 9, 'hierro'); [P.tube([(x, CB0+.16, 3.3), (x, CB0+.24, 3.2), (x, CB0+.24, 2.1), (x*1.05, CB0+.18, 1.9)], .018, 6, c, bend=.06) for x, c in ((-.72, 'cobre'), (-.58, 'cobre'), (.62, 'laton'), (.76, 'cobre'))]
        for x, zz, r in ((-.42, 3.42, .075), (-.22, 3.50, .085), (.10, 3.52, .075), (.32, 3.44, .06)): P.lathe((x, CB0+.16, zz), (0, 1, 0), [(r, 0), (r, .05), (r*.86, .052), (r*.84, .046), (0, .046)], 14, 'laton'); P.lathe((x, CB0+.206, zz), (0, 1, 0), [(r*.82, 0), (0, .001)], 12, 'esfera')
        P.box((.95, 14.35, ZP+.03), (1.20, 14.60, 2.42), 'interior', .02); P.cyl((.95, 14.48, 2.30), (.86, 14.48, 2.30), .015, 7, 'hierro'); P.tube([(.85, 14.48+.16*cos(a), 2.30+.16*sin(a)) for a in np.linspace(0, 2*pi, 17)[:-1]], .012, 5, 'rojo')

# ================= MONTAJE =================
def moviles(root, pieza, copia, vacio, lv):
    clips = []; V_ = r242f.VUELTA; k = 0
    for g, tras in ((1, False), (2, True)):
        G_ = ROT if tras else I4; e = -1 if tras else 1; y0 = (LT-PV if tras else PV)-OM; b = pieza(con(grupo, tras), f'Bogie_{g}', G_ @ Matrix.Translation((0, -PV, -R))); b.parent = root; b.location = (0, y0, R)
        D = [0, *DM, DT]; ny = lambda d: e*(d-PV); orden = list(enumerate(D)) if not tras else [(i, D[i]) for i in range(5, -1, -1)]          # los ejes se numeran seguidos desde delante
        libre = pieza(eje_libre, 'libre'); mot = pieza(eje_motor, 'motor', G_); prin = pieza(con(eje_motor, True), 'principal', G_); usados = set()
        for i, d in orden:
            k += 1; base = libre if i in (0, 5) else prin if i == 3 else mot; o = base if base not in usados else copia(f'Eje_{k}', base); usados.add(base); o.name = f'Eje_{k}'; o.parent = b
            if i in (0, 5): o.location = (0, ny(d), RL-R); clips.append((o, 'Ruedas_libres_avance', [(t, (0, ny(d), RL-R), a) for t, a in V_]))
            else: o.location = (0, ny(d), 0); o.rotation_euler = (e*REPOSO, 0, 0); clips.append((o, 'Ruedas_avance', [(t, (0, ny(d), 0), e*REPOSO+a) for t, a in V_]))
        for s, fase in ((1, -pi/2), (-1, 0)):                           # en el grupo trasero el mecanismo trabaja al reves: 'delante' es hacia su tope
            lado = 'izq' if s*e > 0 else 'der'; q_ = [mecanismo(REPOSO+fase+e*a) for _, a in V_]
            for n in PIEZAS if lv < 2 else ('Acople', 'Motriz', 'Cruceta'):
                o = pieza(lambda P: PIEZAS[n](P, s), f'{n}_{lado}_{g}', G_); o.parent = b; fr = [(t, (0, ny(q[n][0][0]), q[n][0][1]-R), e*q[n][1]) for (t, _), q in zip(V_, q_)]; o.location = fr[0][1]; o.rotation_euler = (fr[0][2], 0, 0); clips.append((o, 'Ruedas_avance', fr))
    r242f.enganches(root, vacio, TOPE-OM, LT-TOPE-OM); return clips
base_ = r242f.vehiculo('Renfe_282F', OM, caja, (caldera, lambda P, G: [costado(P, G, s) for s in (1, -1)], bajos, cabina), moviles)
def montar(lv):
    """el montaje de la 242F; ademas, los depositos llevan la suciedad pintada, asi que van sin oclusion por vertice"""
    col = base_(lv)
    for o in col.objects:
        if not o.name.startswith('Bogie'): continue
        me = o.data; uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)*tex.N; uv[:, 1] = tex.N-uv[:, 1]; at = me.color_attributes['AO'].data; c = np.empty(len(me.loops)*4, np.float32); at.foreach_get('color', c); c = c.reshape(-1, 4); m = np.zeros(len(uv), bool)
        for Q in (*tex.PIELES, *tex.RECT.values()): m |= (uv[:, 0] > Q[0]) & (uv[:, 0] < Q[0]+Q[2]) & (uv[:, 1] > Q[1]) & (uv[:, 1] < Q[1]+Q[3])
        c[m] = 1
        for p in me.polygons:                                           # chapas lisas grandes: un solo tono
            if (len(p.vertices) > 4 and p.area > .1) or p.area > .5: c[p.loop_start:p.loop_start+p.loop_total, :3] = c[p.loop_start:p.loop_start+p.loop_total, 0].mean()
        at.foreach_set('color', c.ravel())
    return col
if __name__ == '__main__': r269.generar('Renfe_282F', '282F', SAL+'/', montar)
