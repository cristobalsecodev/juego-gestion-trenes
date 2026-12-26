"""Piezas sueltas de locomotora: topes, enganches, faros, pasamanos, puertas, rejillas, rotulos y equipo de techo. Todas reciben P (la malla) u 'o' (el contexto de maquina.contexto)."""
import math, numpy as np
from mathutils import Vector as V, Matrix
from pantografos import aislador
sin, cos, pi = math.sin, math.cos, math.pi
def preparar(m): globals().update({k: getattr(m, k) for k in ('P3', 'lamina', 'marco', 'rr', 'tex', 'u', 'arco', 'NS')})
UNO = ((0, 0), (1, 0), (1, 1), (0, 1))
# ================= ROTULOS =================
def rotulo(P, k, c, der, arr, out):
    """rotulo plano de su tamano real; der: hacia donde se lee"""
    c, d, a = V(c), V(der)*tex.ancho(k)/2, V(arr)*tex.alto(k)/2; lamina(P, [c-d-a, c+d-a, c+d+a, c-d+a], '#uv', out, [tex.uv_rect(tex.rect(k), *q) for q in UNO])
def rotulo_redondo(P, k, c, der, arr, out, r):
    """la parte redonda de un rotulo, de radio r: para emblemas y placas circulares"""
    c, d, a = V(c), V(der), V(arr).normalized(); n = (24, 12, 6)[P.lv]; T = [2*pi*i/n for i in range(n)]; R = tex.rect(k); w, h = tex.ancho(k), tex.alto(k); lamina(P, [c+d*(r*cos(t))+a*(r*sin(t)) for t in T], '#uv', out, [tex.uv_rect(R, .5+r*cos(t)/w, .5+r*sin(t)/h) for t in T])
def r_lado(o, s, k, d, z, x=None, e=.003):
    """rotulo pegado al costado. x: semiancho ahi, o el Cuerpo, si la chapa esta inclinada"""
    e = e if o.d2 else .009; h = tex.alto(k)/2; f = x.x if hasattr(x, 'x') else lambda _: o.W if x is None else x; a = V((s*(f(z+h)-f(z-h))/2, 0, h)); rotulo(o.P, k, V((s*(max((f(z+h)+f(z-h))/2, f(z))+e), o.Y(d), z)), (0, s, 0), a.normalized(), (s, 0, 0))
def r_frente(o, F, k, x, z, d0, e=.004, n=(6, 3), out=None):
    """rotulo pegado a la chapa curva de un frente"""
    w, h = tex.ancho(k), tex.alto(k); nx, nz = n if o.d1 else (2, 1) if o.d2 else (1, 1); e = e if o.d2 else .012; R = tex.rect(k); pt = lambda a, b: F.en(x+(a-.5)*w, z+(b-.5)*h, e)+V((0, d0-o.E1, 0)); G = [[pt(i/nx, j/nz) for i in range(nx+1)] for j in range(nz+1)]
    for j in range(nz):
        for i in range(nx): lamina(o.P, [G[j][i], G[j][i+1], G[j+1][i+1], G[j+1][i]], '#uv', (0, -1, .1), [tex.uv_rect(R, a/nx, b/nz) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))])
def placa(o, k, c, der, arr, out, g=.012, col='negro', borde=.012):
    """placa en relieve con su rotulo"""
    P = o.P; c, d, a, n = V(c), V(der).normalized(), V(arr).normalized(), V(out).normalized(); w, h = tex.ancho(k)/2+borde, tex.alto(k)/2+borde; R = Matrix((d, a, n)).transposed(); P.box(c+n*g/2-V((w, h, g/2)), c+n*g/2+V((w, h, g/2)), col, .003, R=R) if o.d2 else None; rotulo(P, k, c+n*(g+.0012 if o.d2 else .010), d, a, n)
def rayada(P, a, b, c, d, col, out): lamina(P, [a, b, c, d], col, out)
# ================= TESTERA =================
def tope(P, x, y0, yt, z=1.06, r=.225, col='negro', plato=None, ancho=None, base=.17, cesta=.125):
    """tope redondo (o de plato recortado si se da 'ancho') entre la traviesa (y0) y el plano de topes (yt), hacia -Y"""
    d1, d2 = P.lv == 0, P.lv < 2; L = y0-yt; pl = plato or 'tope'; P.box((x-base, y0-.028, z-base*.95), (x+base, y0+.012, z+base*.95), col, .008 if d1 else 0)
    P.lathe((x, y0-.02, z), (0, -1, 0), [(cesta*1.12, 0), (cesta*1.02, .06), (cesta, L*.50), (cesta*1.10, L*.51), (cesta*1.10, L*.57), (cesta*.92, L*.58)] if d2 else [(cesta*1.1, 0), (cesta, L*.57)], 20, col); P.cyl((x, y0-L*.5, z), (x, yt+.04, z), cesta*.74, 16, 'acero' if d1 else col)
    if ancho: q = rr((x-ancho, z-r*.78), (x+ancho, z+r*.78), .07, 4 if d1 else 1); P.loft([[V((x+(a-x)*k, y, z+(b-z)*k)) for a, b in q] for y, k in ((yt+.055, 1.), (yt+.018, 1.), (yt+.005, .90), (yt, .5))], pl)
    else: P.lathe((x, yt+.055, z), (0, -1, 0), [(cesta*.8, -.03), (r*.96, 0), (r, .008), (r, .030), (r*.93, .040), (r*.6, .050), (0, .055)] if d2 else [(r, 0), (r, .03), (0, .055)], 26, pl)
    if d1: [P.bolt((x+a*base*.80, y0-.028, z+b*base*.76), (0, -1, 0), .016, 'hierro') for a in (-1, 1) for b in (-1, 1)]
def husillo(P, y0, z=1.04, col='hierro', colgado=True):
    """gancho de traccion y enganche de husillo, colgado sobre su propio gancho"""
    d1, d2 = P.lv == 0, P.lv < 2; P.box((-.16, y0-.025, z-.13), (.16, y0+.01, z+.13), 'negro', .008 if d1 else 0)
    if not d2: P.box((-.05, y0-.34, z-.40), (.05, y0, z+.06), col, 0); return
    P.prism([(y0, z-.055), (y0-.20, z-.055), (y0-.30, z-.095), (y0-.375, z-.06), (y0-.395, z+.03), (y0-.36, z+.085), (y0-.315, z+.075), (y0-.335, z+.01), (y0-.30, z-.025), (y0-.24, z+.045), (y0, z+.05)], 'x', -.028, .028, col, .006 if d1 else 0); q = y0-.22
    for x in (-.062, .062): P.viga((x, q, z+.02), (x*1.1, q-.02, z-.30), .045, .018, (1, 0, 0), col, .003)
    P.cyl((-.085, q, z), (.085, q, z), .026, 10, col); P.cyl((-.105, q-.02, z-.30), (.105, q-.02, z-.30), .024, 8, col); P.cyl((-.125, q-.02, z-.46), (.125, q-.02, z-.46), .024, 8, col); P.cyl((0, q-.02, z-.24), (0, q-.02, z-.54), .020, 8, 'acero'); P.viga((0, q-.02, z-.38), (.12, q-.06, z-.40), .022, .022, (0, 0, 1), col, 0); P.lathe((.13, q-.062, z-.402), (1, 0, 0), [(.026, 0), (.026, .03), (0, .035)], 8, col)
    P.tube([(-.085, q-.02, z-.46), (-.085, q-.03, z-.62), (-.03, q-.03, z-.69), (.03, q-.03, z-.69), (.085, q-.03, z-.62), (.085, q-.02, z-.46)], .019, 7 if d1 else 5, col, bend=.05)
def manga(P, x, y0, z, caida=.42, col='goma', grifo='rojo_p', lado=1, vuelta=.13, r=.026):
    """manguera de freno que cuelga y vuelve a su soporte, con su grifo"""
    d1, d2 = P.lv == 0, P.lv < 2
    if P.lv == 2: return
    P.cyl((x, y0+.04, z), (x, y0-.11, z-.03), r*1.25, 9, 'hierro'); P.tube([(x, y0-.10, z-.02), (x, y0-.20, z-.08), (x+lado*vuelta*.2, y0-.22, z-caida*.72), (x+lado*vuelta*.55, y0-.20, z-caida), (x+lado*vuelta, y0-.15, z-caida*.72), (x+lado*vuelta, y0-.08, z-caida*.35)], r, 8 if d1 else 4, col, bend=.09, **({} if d1 else dict(seg=1)))
    if grifo and d1: P.viga((x, y0-.045, z+.02), (x+.012, y0-.05, z+.13), .020, .009, (0, -1, 0), grifo, 0)
    if d1: P.cyl((x+lado*vuelta, y0-.08, z-caida*.36), (x+lado*vuelta, y0-.05, z-caida*.16), r*1.3, 8, 'hierro')
def toma_calefaccion(P, x, y0, z, caida=.62, lado=-1):
    """caja y cable grueso de la calefaccion del tren"""
    if P.lv == 2: return
    P.box((x-.055, y0-.10, z-.02), (x+.055, y0+.01, z+.20), 'negro', .010); P.lathe((x, y0-.055, z+.20), (0, 0, 1), [(.045, 0), (.045, .06), (.03, .075), (0, .08)], 10, 'negro'); P.tube([(x, y0-.055, z), (x, y0-.09, z-.30), (x+lado*.05, y0-.13, z-caida), (x+lado*.17, y0-.13, z-caida-.05), (x+lado*.27, y0-.08, z-caida+.10), (x+lado*.28, y0-.03, z-caida+.26)], .026, 8 if P.lv == 0 else 5, 'goma', bend=.10)
def sa3(P, y0, yt, z=1.06, col='hierro', barra=.62, xb=1.05):
    """enganche automatico sovietico SA-3: mano grande y pulgar pequeno, con su caja y, a la altura 'barra', la palanca de desenganche que llega hasta xb en el lado -X"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; P.box((-.24, y0-.05, z-.20), (.24, y0+.02, z+.20), 'negro', bv); P.box((-.10, yt+.34, z-.10), (.10, y0, z+.09), col, bv)
    if P.lv == 2: P.box((-.20, yt, z-.13), (.20, yt+.36, z+.13), col, 0); return
    P.prism([(-.115, yt+.40), (.115, yt+.40), (.165, yt+.30), (.235, yt+.20), (.235, yt+.07), (.165, yt+.03), (.120, yt+.05), (.105, yt+.165), (-.055, yt+.19), (-.085, yt+.06), (-.155, yt), (-.225, yt+.03), (-.225, yt+.15), (-.165, yt+.26)], 'z', z-.155, z+.135, col, bv); P.prism([(-.09, yt+.155), (.10, yt+.14), (.10, yt+.20), (-.09, yt+.20)], 'z', z-.10, z+.08, 'acero'); P.cyl((-.10, yt+.27, z-.16), (-.10, yt+.27, z-.23), .02, 8, col)
    if barra: P.tube([(-.13, yt+.27, z-.20), (-.20, yt+.30, barra+.06), (-.30, y0-.10, barra), (-xb+.10, y0-.10, barra), (-xb, y0-.10, barra-.05), (-xb, y0-.10, barra-.22)], .012, 5, 'hierro', bend=.05); [P.box((-x-.02, y0-.115, barra-.02), (-x+.02, y0+.02, barra+.03), 'negro', 0) for x in (.45, xb-.18)]
def quitapiedras(P, y, w, z0, z1, col='negro', fondo=.10, barra=True):
    """chapa quitapiedras delante de cada rueda y barra que las une"""
    for s in (1, -1): P.prism([(y, z1), (y, z0+.05), (y-fondo*.5, z0), (y-fondo*.5-.02, z0+.02), (y-.02, z1)], 'x', *sorted((s*(w-.16), s*w)), col, 0)
    if barra: P.box((-w, y-.03, z0+.10), (w, y+.03, z0+.17), col, .006)
# ================= LUCES Y FRENTE =================
def faro(o, c, n, g, cono=0., aro='alu', cuerpo=None, lente='$faro', visera=False):
    """faro redondo. c: centro en la chapa; n: hacia donde mira; g: radio; cono: lo que sobresale su carcasa, del color 'cuerpo'"""
    P = o.P; c, n = V(c), V(n).normalized(); d1, d2 = o.d1, o.d2
    if cono: P.lathe(c, n, [(g*1.42, -.10), (g*1.38, cono*.35), (g*1.22, cono*.9), (g*1.16, cono), (g*1.02, cono)] if d2 else [(g*1.35, -.05), (g*1.15, cono)], 26, cuerpo)
    p = c+n*cono
    if not d2: P.lathe(p, n, [(g, -.02), (g, .003), (0, .006)], 12, 'optica'); return
    P.lathe(p, n, [(g*1.03, -.05), (g*1.13, -.002), (g*1.13, .008), (g*1.02, .012), (g*.97, .003), (g*.72, -g*.42), (g*.40, -g*.68), (0, -g*.75)] if d1 else [(g*1.13, -.05), (g*1.13, .008), (g*.97, .003), (0, -g*.6)], 26 if d1 else 14, aro); P.lathe(p, n, [(g*.98, .003), (g*.85, .010), (g*.5, .016), (0, .019)] if d1 else [(g*.98, .003), (0, .019)], 24 if d1 else 12, lente)
    if visera and d1: P.lathe(p+n*.0, n, [(g*1.16, 0), (g*1.2, .07), (g*1.17, .07), (g*1.13, 0)], 24, cuerpo or aro, False)
def piloto(o, c, n, g=.045, lente='optroja', aro='negro', alto=.02):
    P = o.P; P.lathe(V(c), V(n).normalized(), [(g*1.25, -.03), (g*1.25, alto*.6), (g*1.05, alto)] if o.d2 else [(g, -.02), (g, alto)], 14 if o.d1 else 8, aro); P.lathe(V(c)+V(n).normalized()*alto, V(n).normalized(), [(g*1.04, -.006), (g*.8, .012), (0, .02)], 14 if o.d1 else 8, lente)
def limpia(o, F, d0, a, b, hoja=.42, giro=0., col='negro', e=.022):
    """limpiaparabrisas: brazo del eje a (x, z) al centro de la escobilla b (x, z), y la escobilla girada 'giro' grados respecto a la vertical"""
    if not o.d2: return
    P = o.P; B = V((0, d0-o.E1, 0)); q = lambda x, z, k: F.en(x, z, k)+B; P.cyl(q(*a, -.01), q(*a, e+.02), .017, 8, col); P.tube([q(*a, e+.012), q(*b, e+.012)], .0075, 5, col); g = math.radians(giro); dx, dz = sin(g)*hoja/2, cos(g)*hoja/2; n = F.nor(*b); P.viga(q(b[0]-dx, b[1]-dz, e*.55), q(b[0]+dx, b[1]+dz, e*.55), .016, .020, n, col, 0)
def asa(P, a, b, n, sep=.055, r=.012, col='blanco_p', pie=True):
    """pasamanos recto de a a b separado sep de la chapa hacia n"""
    a, b, n = V(a), V(b), V(n).normalized()*sep; P.tube([a, a+n, b+n, b], r, 8 if P.lv == 0 else 4, col, bend=min(.035, sep*.6), seg=3 if P.lv == 0 else 1)
    if pie and P.lv == 0: [P.lathe(p, n, [(r*2.2, 0), (r*2.2, .006), (r, .008)], 8, col) for p in (a, b)]
def baranda(o, F, d0, L, z, sep=.05, r=.012, col='blanco_p', apoyos=()):
    """barra que sigue la curva del frente: L = (x0, x1); con apoyos en las x que se den"""
    if not o.d2: return
    B = V((0, d0-o.E1, 0)); n = 13 if o.d1 else 6; xs = np.linspace(*L, n); q = [F.en(x, z, sep)+B for x in xs]; o.P.tube([F.en(L[0], z, 0)+B, *q, F.en(L[1], z, 0)+B], r, 7 if o.d1 else 5, col, bend=.02, seg=2); [o.P.cyl(F.en(x, z, 0)+B, F.en(x, z, sep)+B, r*.8, 6, col) for x in apoyos]
def cinta(o, F, d0, xs, z0, z1, e=.012, col='cromo', k0=.0):
    """tira en relieve que sigue la chapa de un frente: xs, puntos de lado a lado (x, o (lado, d) si ya caen en el costado); z0 y z1, numeros o funciones de x"""
    P = o.P; B = V((0, d0-o.E1, 0)); a = z0 if callable(z0) else lambda x: z0; b = z1 if callable(z1) else lambda x: z1; R = [[(F.ed(x[0], x[1], z, k) if isinstance(x, tuple) else F.en(x, z, k))+B for z, k in ((a(x), k0-.004), (a(x), e), (b(x), e), (b(x), k0-.004))] for x in xs]
    if not o.d2: R = [R[0], R[len(R)//2], R[-1]] if len(R) > 2 else R; R = [[p+V((0, -.006, 0)) for p in r] for r in R]
    P.loft(R, col)
def falda(P, y0, pts, zs, bajo, col, mete=None, g=.02):
    """chapa colgada que sigue en planta la linea pts = [(x, d), ...] de un costado y su simetrica: bandejas entre las alturas zs, de arriba abajo. bajo(x, d): hasta donde baja; mete(z): lo que se retranquea hacia dentro; col(x, d, z): color de cada pano. y0: y del plano de topes"""
    q = [V((a, b, 0)) for a, b in pts]; n = []
    for i, c in enumerate(q): t = q[min(i+1, len(q)-1)]-q[max(i-1, 0)]; w = V((t.y, -t.x, 0)); n.append((V((0, -1, 0)) if abs(c.x) < 1e-6 else w).normalized())
    m = mete or (lambda z: 0.); f = lambda i, z, k: (lambda z: q[i]-n[i]*(m(z)+k)+V((0, y0, z)))(max(z, bajo(q[i].x, q[i].y)))
    for i in range(len(q)-1):
        for a, b in zip(zs, zs[1:]):
            if a <= min(bajo(q[j].x, q[j].y) for j in (i, i+1))+1e-6: continue
            c = col((q[i].x+q[i+1].x)/2, (q[i].y+q[i+1].y)/2, (a+b)/2)
            for s in (1, -1):
                for k, e, h in ((0., 1, c), (g, -1, 'bajos')) if P.lv < 2 else ((0., 1, c),): r = [f(i, a, k), f(i+1, a, k), f(i+1, b, k), f(i, b, k)]; o = (n[i]+n[i+1])*e; lamina(P, [V((s*v.x, v.y, v.z)) for v in r], h, (s*o.x, o.y, 0))
def ovalo(o, F, d0, x, z, a, b, n=5, col='goma', fondo='reja_o', barras='reja'):
    """rejilla ovalada en la chapa de un frente: a, b, semiejes"""
    P = o.P; B = V((0, d0-o.E1, 0)); m = (28, 14, 8)[o.lv]; e = lambda t, k: F.en(x+k*a*math.copysign(abs(cos(t))**.8, cos(t)), z+k*b*math.copysign(abs(sin(t))**.55, sin(t)), .005 if o.d2 else .015)+B; T = [2*pi*i/m for i in range(m)]; q = [e(t, 1) for t in T]; c = F.en(x, z, .005 if o.d2 else .015)+B
    for u_, w in zip(q, q[1:]+q[:1]): lamina(P, [c, u_, w], fondo, (0, -1, 0))
    if not o.d2: return
    [P.viga(u_, w, .034, .034, (0, -1, 0), col, 0) for u_, w in zip(q, q[1:]+q[:1])]
    if o.d1: [P.viga(F.en(x+k*a, z-b*.9*(1-abs(k)**3), .010)+B, F.en(x+k*a, z+b*.9*(1-abs(k)**3), .010)+B, a*.8/n, .012, (0, -1, 0), barras, 0) for k in np.linspace(-1, 1, n+2)[1:-1]]
# ================= COSTADO =================
def fino(q, paso=.18):
    """contorno con los lados largos partidos, para que siga una chapa curva"""
    r = []
    for a, b in zip(q, list(q[1:])+[q[0]]): n = max(1, int(math.dist(a, b)/paso)); r += [(a[0]+(b[0]-a[0])*k/n, a[1]+(b[1]-a[1])*k/n) for k in range(n)]
    return r
def S_(o, s, c=None): return lambda d, z, k=0.: V((s*((c.x(z) if c else o.W)+k), o.Y(d), z))
def puerta(o, s, d, a, z0, z1, c=None, vent=None, r=.05, junta='negro', manilla=True, hondo=0., col=None, bisagras=0, umbral='acero', sentido=1):
    """puerta de acceso: junta, ventanilla, manilla y umbral. d: centro; a: ancho; vent: (medio ancho, z0, z1, radio)"""
    P = o.P; S = S_(o, s, c); X = (s, 0, 0); q = rr((d-a/2, z0), (d+a/2, z1), r if o.d1 else 0, 4 if o.d1 else 1); q = fino(q) if c and o.d1 else q
    if o.d2: marco(P, q, S, -.005, .009, -.003, .002, junta); umbral and P.box(S(d-a/2, z0-.03, -.02), S(d+a/2, z0-.006, .03), umbral, 0)
    if bisagras and o.d1: [P.cyl(S(d-sentido*a/2, z-.05, .012), S(d-sentido*a/2, z+.05, .012), .013, 7, junta) for z in np.linspace(z0+.25, z1-.25, bisagras)]
    if vent and o.lv == 2: lamina(P, [S(d-vent[0], vent[1], .007), S(d+vent[0], vent[1], .007), S(d+vent[0], vent[2], .007), S(d-vent[0], vent[2], .007)], 'vidrio', X)
    if manilla and o.d1: k = d+sentido*(a/2-.09); z = z0+.95; P.cyl(S(k, z, 0), S(k, z, .045), .012, 8, 'inox'); P.box(S(k-sentido*.10, z-.012, .035), S(k+sentido*.01, z+.012, .052), 'inox', .004); P.lathe(S(k, z-.14, 0), X, [(.022, 0), (.022, .006), (0, .008)], 10, 'inox')
def lamas(o, s, d0, d1, z0, z1, n, col, c=None, fondo='reja_o', e=.0, vuelo=.018, marco_=None, vertical=False, ancho=.62, hondo=0.):
    """rejilla de lamas inclinadas sobre la chapa (o dentro de un nicho, con hondo)"""
    P = o.P; S = S_(o, s, c); X = (s, 0, 0); k0 = -hondo
    if not o.d2: lamina(P, [S(d0, z0, .006), S(d1, z0, .006), S(d1, z1, .006), S(d0, z1, .006)], col, X); return
    if not hondo: lamina(P, [S(d0, z0, .002), S(d1, z0, .002), S(d1, z1, .002), S(d0, z1, .002)], fondo, X)
    m = n if o.d1 else max(3, n//2)
    if vertical: p = (d1-d0)/m; [lamina(P, [S(a, z0, k0+.004), S(a+p*ancho, z0, k0+.004+vuelo), S(a+p*ancho, z1, k0+.004+vuelo), S(a, z1, k0+.004)], col, (s, -.5, 0)) for a in d0+p*np.arange(m)]
    else:
        p = (z1-z0)/m
        for a in z0+p*np.arange(m): lamina(P, [S(d0, a, k0+.004+vuelo), S(d1, a, k0+.004+vuelo), S(d1, a+p*(ancho+.25), k0+.004), S(d0, a+p*(ancho+.25), k0+.004)], col, (s, 0, .5))
    if marco_: marco(P, rr((d0, z0), (d1, z1), 0, 1), S, -.012, .016, -.003, .010, marco_)
def canalon(o, s, d0, d1, z, c=None, col='negro', a=.02, h=.022):
    P = o.P; S = S_(o, s, c); P.box(S(d0, z-h/2, -.004), S(d1, z+h/2, a), col, .004 if o.d1 else 0)
def estribo(P, s, y0, y1, zs, x0, x1, col='negro', canto='blanco_p', zt=None, g=.022):
    """escalerilla: dos montantes y sus peldanos, con el canto pintado"""
    if P.lv == 2: P.box((s*x0, y0, min(zs)), (s*x1, y1, min(zs)+.03), col, 0); return
    for y in (y0, y1): P.box((s*(x1-.05), y-.011, min(zs)-.02), (s*(x1-.012), y+.011, zt or max(zs)+.25), col, 0)
    for z in zs: P.box((s*x0, y0, z), (s*x1, y1, z+g), col, 0); canto and P.box((s*(x1-.001), y0, z-.001), (s*(x1+.004), y1, z+g+.001), canto, 0)
def cofre(P, a, b, col='bajos', nervios=(), bev=.012, tapa=None, pernos=False):
    """caja bajo el bastidor, con nervios horizontales en sus dos caras"""
    a, b = V(a), V(b); P.box(a, b, col, bev if P.lv == 0 else 0)
    if P.lv < 2: [P.box((s*max(abs(a.x), abs(b.x))-.002, min(a.y, b.y)+.02, z-.012), (s*(max(abs(a.x), abs(b.x))+.012), max(a.y, b.y)-.02, z+.012), col, 0) for s in (1, -1) for z in nervios if (a.x < 0) != (b.x < 0) or s*a.x > 0]
def deposito(P, a, b, r, col='negro', n=18, bandas=2):
    """deposito cilindrico de aire con fondos abombados y sus bandas"""
    a, b = V(a), V(b); L = (b-a).length; P.lathe(a, b-a, [(0, 0), (r*.6, r*.10), (r*.92, r*.28), (r, r*.5), (r, L-r*.5), (r*.92, L-r*.28), (r*.6, L-r*.10), (0, L)] if P.lv == 0 else [(r*.8, 0), (r, r*.4), (r, L-r*.4), (r*.8, L)], n, col)
    if P.lv == 0: [P.lathe(a+(b-a)*k, b-a, [(r+.001, 0), (r+.008, 0), (r+.008, .05), (r+.001, .05)], n, 'hierro', False) for k in ((.2, .8) if bandas == 2 else (.5,))]
# ================= TECHO =================
def cable(P, pts, r=.014, col='cobre', bend=.05): P.tube(pts, r, 6 if P.lv == 0 else 4, col, bend=bend) if P.lv < 2 else None
def barra_techo(P, pts, z, h=.22, col='cobre', r=.016, rais=.055, ais='aislador'):
    """conductor tendido sobre aisladores: pts = [(x, y), ...]"""
    for x, y in pts: aislador(P, x, y, z, h, rais, 3)
    P.tube([(x, y, z+h+r*.5) for x, y in pts], r, 7 if P.lv == 0 else 4, col)
def disyuntor(P, x, y, z, col='cofre', rojo='panto', giro=False):
    """disyuntor de aire comprimido: dos columnas aisladoras, camara y contacto"""
    if P.lv == 2: P.box((x-.2, y-.45, z), (x+.2, y+.45, z+.45), col, 0); return
    P.box((x-.20, y-.55, z), (x+.20, y+.55, z+.09), col, .01); aislador(P, x, y-.36, z+.09, .30, .095, 4); aislador(P, x, y+.36, z+.09, .30, .095, 4); P.cyl((x, y-.44, z+.46), (x, y+.10, z+.46), .085, 14, col, bev=.012); aislador(P, x, y+.0, z+.09, .30, .06, 4); P.cyl((x, y+.10, z+.46), (x, y+.42, z+.44), .022, 8, rojo); P.cyl((x, y+.36, z+.39), (x, y+.36, z+.50), .05, 10, col)
def cajon(P, y0, y1, w, z0, z1, col='techo', w1=None, r0=0., r1=0., lamas=0, z_curva=None, nervios=0):
    """carenado sobre el techo: trapecio de semiancho w abajo y w1 arriba, con los extremos en rampa (r0, r1). lamas: rejillas en los costados"""
    w1 = w1 if w1 is not None else w-.10; P.loft([[(x*k, y, z) for x, y in ((-1, y0+a), (1, y0+a), (1, y1-b), (-1, y1-b))] for k, z, a, b in ((w, z0, 0, 0), (w1, z1-.02, r0*.94, r1*.94), (w1-.02, z1, r0, r1))], col)
    if P.lv == 2: return
    if nervios: [P.box((-w1+.02, y-.014, z1-.004), (w1-.02, y+.014, z1+.012), col, 0) for y in np.linspace(y0+r0+.12, y1-r1-.12, nervios)]
    if lamas and P.lv == 0:
        for s in (1, -1):
            for y in np.arange(y0+r0+.10, y1-r1-.08, lamas): a, b = V((s*(w+(w1-w)*.18), y, z0+(z1-z0)*.18)), V((s*(w+(w1-w)*.86), y, z0+(z1-z0)*.86)); P.viga(a, b, lamas*.5, .022, (s, 0, .4), 'reja_o', 0)
def bocina(P, x, y, z, L=.32, g=.075, dir=-1, col='negro', pie=.10):
    """tifon"""
    P.cyl((x, y, z), (x, y, z+pie), .018, 7, col) if P.lv < 2 else None; P.lathe((x, y, z+pie+.03), (0, dir, 0), [(.028, -.10), (.036, -.04), (.020, 0), (.024, L*.4), (.040, L*.75), (g, L), (g*.86, L-.004), (.02, L*.6), (0, L*.6)] if P.lv < 2 else [(.03, 0), (g, L), (0, L-.02)], 14, col)
def silbato(P, x, y, z, col='laton'): P.lathe((x, y, z), (0, 0, 1), [(.018, 0), (.018, .07), (.034, .08), (.034, .11), (.028, .115), (.034, .12), (.034, .20), (.02, .215), (0, .22)], 10, col) if P.lv < 2 else None
def antena(P, x, y, z, h=.22, col='negro'): P.lathe((x, y, z), (0, 0, 1), [(.05, 0), (.05, .02), (.016, .04), (.010, h), (0, h+.005)], 10, col) if P.lv < 2 else None
def remaches(P, a, b, paso, n, r=.009, col='negro'):
    a, b = V(a), V(b); k = max(1, int((b-a).length/paso)); [P.bolt(a+(b-a)*i/k, n, r, col) for i in range(k+1)] if P.lv == 0 else None
