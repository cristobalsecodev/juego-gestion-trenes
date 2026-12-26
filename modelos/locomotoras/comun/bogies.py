"""Componentes de bogie. Origen en el pivote, sobre el carril (la malla ya viene bajada un radio); el extremo exterior mira a -Y. s: lado (1 izquierda, -1 derecha)."""
import math, numpy as np
from mathutils import Vector as V
from piezas import deposito
sin, cos, pi = math.sin, math.cos, math.pi
def preparar(m): globals().update({k: getattr(m, k) for k in ('P3', 'lamina', 'marco', 'rr', 'tex', 'arco')})
par = lambda a, b: (min(a, b), max(a, b))
def larguero(P, s, perfil, x0=.99, x1=1.12, col='bastidor', bev=.010): P.prism(perfil, 'x', *par(s*x0, s*x1), col, bev if P.lv == 0 else 0)
def simetrico(p): return list(p)+[(-a, b) for a, b in p[::-1] if abs(a) > 1e-6]
def muelle(P, x, y, z0, z1, R=.10, g=.020, v=4, col='muelle', alma=True, platos=True):
    """muelle helicoidal vertical"""
    f = lambda z: V((x, y, z))
    if P.lv == 0: P.coil(f(z0), f(z1), R, g, v, col, seg=11, n=5); alma and P.cyl(f(z0), f(z1), R*.5, 8, 'negro')
    else: P.cyl(f(z0), f(z1), R*1.12, 10 if P.lv == 1 else 6, col)
    if platos and P.lv < 2: P.cyl(f(z0-.022), f(z0+.004), R*1.32, 14, 'bastidor'); P.cyl(f(z1-.004), f(z1+.022), R*1.32, 14, 'bastidor')
def ballesta(P, s, y, z, L=1.0, n=7, h=.016, x=1.06, w=.09, comba=.05, col='muelle', abajo=True, brida=True):
    """ballesta de hojas; z: la cara de la hoja maestra en el centro. abajo: las hojas cortas van por debajo"""
    m = n if P.lv == 0 else 3 if P.lv == 1 else 1; e = h*n/m; k = -1 if abajo else 1
    for j in range(m):
        l = L/2*(1-j*.82/m); z0 = z+k*j*e; q = lambda t: z0+comba*(t/(L/2))**2*(1 if abajo else -1); N = 6 if P.lv == 0 else 2; P.loft([[(s*(x-w/2), y+t, q(t)), (s*(x+w/2), y+t, q(t)), (s*(x+w/2), y+t, q(t)+k*e*.92), (s*(x-w/2), y+t, q(t)+k*e*.92)] for t in np.linspace(-l, l, N+1)], col)
    if brida and P.lv < 2: P.box((s*(x-w/2-.016), y-.05, z+min(0, k*h*n)-.014), (s*(x+w/2+.016), y+.05, z+max(0, k*h*n)+.014), 'bastidor', .005)
def caja_grasa(P, s, y, r, x=1.02, L=.17, g=.135, col='cofre', tapa='cofre', cuerpo=True, pernos=6, alto=.15, ancho=.16):
    """caja de grasa con su tapa redonda. x: cara interior; L: lo que sobresale"""
    d1, d2 = P.lv == 0, P.lv < 2; X = (s, 0, 0)
    if cuerpo: P.box((s*x, y-ancho, r-alto), (s*(x+L*.62), y+ancho, r+alto), col, .014 if d1 else 0)
    P.lathe((s*(x+L*.55), y, r), X, [(g, 0), (g, L*.28), (g*.92, L*.34), (g*.78, L*.36), (g*.62, L*.45), (0, L*.46)] if d2 else [(g, 0), (g*.9, L*.45), (0, L*.46)], 20, tapa)
    if d1 and pernos: [P.bolt((s*(x+L*.89), y+g*.84*cos(k*2*pi/pernos), r+g*.84*sin(k*2*pi/pernos)), X, .013, 'acero') for k in range(pernos)]
def guarda(P, s, y, r, zt, x0=1.0, x1=1.12, a=.17, b=.36, zb=None, col='bastidor', tirante=True):
    """placas de guarda a los lados de una caja de grasa y el tirante que las cierra por abajo"""
    zb = zb if zb is not None else r-.24
    for e in (1, -1): P.prism([(y+e*a, zt), (y+e*b, zt), (y+e*(a+.10), zb), (y+e*a, zb)], 'x', *par(s*x0, s*x1), col, .008 if P.lv == 0 else 0)
    if tirante and P.lv < 2: P.box((s*x0, y-a-.10, zb-.03), (s*x1, y+a+.10, zb+.005), col, 0)
def columnas(P, s, y, r, zt, x=1.06, a=.215, g=.052, col='bastidor', pie=True):
    """caja guiada por columnas cilindricas, con la placa de abajo (maquinas unificadas alemanas y suizas)"""
    d1, d2 = P.lv == 0, P.lv < 2
    for e in (1, -1):
        P.box((s*(x-.055), y+e*a-.065, r-.30), (s*(x+.075), y+e*a+.065, zt), col, .012 if d1 else 0)
        if d2: P.cyl((s*(x+.075), y+e*a, r-.12), (s*(x+.075), y+e*a, zt-.05), g, 12, col); P.lathe((s*(x+.075), y+e*a, r-.12), (0, 0, -1), [(g*1.2, 0), (g*1.2, .05), (g*.5, .06), (g*.5, .13), (0, .14)], 12, col)
    if pie: P.prism([(y-a-.10, r-.30), (y+a+.10, r-.30), (y+a+.10, r-.36), (y+a-.06, r-.43), (y-a+.06, r-.43), (y-a-.10, r-.36)], 'x', *par(s*(x-.03), s*(x+.06)), col, .006 if d1 else 0)
def amortiguador(P, a, b, r=.036, col='amort', vast='acero'):
    if P.lv == 2: return
    a, b = V(a), V(b); m = a.lerp(b, .55); P.cyl(a, m, r, 10, col); P.cyl(m, b, r*.55, 8, vast); P.lv == 0 and [P.lathe(p-V((.02, 0, 0)), (1, 0, 0), [(r*.9, 0), (r*.9, .04)], 8, 'hierro') for p in (a, b)]
def arenero(P, s, y0, y1, z0, z1, x0=1.02, x1=1.36, col='cofre', tubo=None, tapa=True, corte=.4):
    """arenero con el fondo inclinado. tubo: y de la rueda a la que echa"""
    y0, y1 = par(y0, y1); d1, d2 = P.lv == 0, P.lv < 2; h = z1-z0; P.prism([(y0, z1), (y1, z1), (y1, z0+h*.35), (y1-(y1-y0)*.25, z0), (y0+(y1-y0)*.25, z0), (y0, z0+h*.35)], 'x', *par(s*x0, s*x1), col, .018 if d1 else 0)
    if tapa and d2: P.box((s*(x0+.01), y0-.010, z1-.012), (s*(x1+.012), y1+.010, z1+.028), col, .006 if d1 else 0); d1 and P.box((s*(x1-.002), (y0+y1)/2-.03, z1-.10), (s*(x1+.018), (y0+y1)/2+.03, z1+.01), 'hierro', .003)
    if tubo is not None and d2: ym = (y0+y1)/2; P.tube([(s*(x0+.12), ym, z0+.03), (s*(x0+.08), ym, z0-.10), (s*.86, tubo, z0*.38), (s*.835, tubo, .09)], .020, 7 if d1 else 5, 'hierro', bend=.10)
def zapatas(P, ejes, r, lados=(1, -1), x=.835, col='hierro', techo=.35, dobles=True):
    """zapatas de freno a los lados de cada rueda, con sus portazapatas y pendolas"""
    if P.lv == 2: return
    for s in lados:
        for y in ejes:
            for e in (1, -1) if dobles else (1,):
                A = np.linspace(-.38, .38, 5 if P.lv == 0 else 3); R = r+.006; q = [(y+e*R*cos(a), r-.02+R*sin(a)) for a in A]+[(y+e*(R+.055)*cos(a), r-.02+(R+.055)*sin(a)) for a in A[::-1]]; P.prism(q, 'x', *par(s*(x-.048), s*(x+.048)), 'zapata'); P.box((s*(x-.03), min(y+e*(R+.05), y+e*(R+.115)), r-.10), (s*(x+.03), max(y+e*(R+.05), y+e*(R+.115)), r+.10), col, 0); P.viga((s*x, y+e*(R+.09), r), (s*x, y+e*(R+.06), r+techo), .035, .028, (s, 0, 0), col, 0)
def motores(P, ejes, r, hacia=None, g=.33, col='cofre', w=.46, rueda=True):
    """motores suspendidos por la nariz. hacia: +1 si el motor queda hacia +Y de su eje"""
    if P.lv == 2: return
    for i, y in enumerate(ejes): e = hacia[i] if hacia else (1 if y < 0 else -1); c = y+e*(g+.17); P.cyl((-w, c, r+.02), (w*.88, c, r+.02), g, 18, col, bev=.03 if P.lv == 0 else 0); P.box((-w*.9, *[min(c, y+e*.12)][:1], r-.16), (w*.7, max(c, y+e*.12), r+.20), col, 0); rueda and P.prism([(y-e*.26, r-.20), (y, r-.32), (c, r-.30), (c+e*g*.9, r), (c, r+.30), (y, r+.32), (y-e*.26, r+.20)], 'x', .50, .66, col, .015 if P.lv == 0 else 0)
def traviesas(P, ys, z0, z1, x=1.0, g=.07, col='bastidor'): [P.box((-x, y-g, z0), (x, y+g, z1), col, .010 if P.lv == 0 else 0) for y in ys]
def cilindro_freno(P, a, b, r=.095, col='cofre', vast=.2):
    """cilindro de freno de a a b y su vastago"""
    a, b = V(a), V(b); d = (b-a).normalized(); P.lathe(a, b-a, [(r*.8, 0), (r, .02), (r, (b-a).length-.03), (r*1.12, (b-a).length-.028), (r*1.12, (b-a).length), (r*.4, (b-a).length+.01)] if P.lv < 2 else [(r, 0), (r, (b-a).length)], 16, col); P.lv < 2 and P.cyl(b, b+d*vast, .020, 7, 'acero')
def tuberia(P, pts, r=.012, col='cable', bend=.06): P.tube(pts, r, 6 if P.lv == 0 else 4, col, bend=bend) if P.lv < 2 else None
def eje_radios(r, n=12, ancho=.05, cubo=.17, contrapeso=False, disco=False):
    """rueda de radios colados, con las mismas llantas que las demas"""
    def f(P):
        q = [(r-.115, .885), (r-.085, .902), (r-.025, .905), (r-.0025, .90), (r, .834), (r+.0035, .80), (r+.013, .782), (r+.0285, .772), (r+.0285, .757), (r+.015, .747), (r-.08, .747), (r-.115, .765)] if P.lv == 0 else [(r-.11, .89), (r-.0025, .90), (r+.0035, .80), (r+.0285, .765), (r-.11, .75)]; i0, i1 = (3, 8) if P.lv == 0 else (1, 2)
        for s in (1, -1):
            if P.lv == 2: P.lathe((0, 0, 0), (s, 0, 0), [(0, .88), (r-.0025, .90), (r+.003, .80), (r+.0285, .757), (0, .757)], 36, 'rueda', False); continue
            k = len(P.c); m = P.sg(44); P.lathe((0, 0, 0), (1, 0, 0), [(a, x*s) for a, x in q+q[:1]], 44, 'rueda', False); P.c[k+i0*m:k+i1*m] = ['pulido']*((i1-i0)*m); P.lathe((0, 0, 0), (s, 0, 0), [(cubo*.6, .73), (cubo, .75), (cubo, .92), (cubo*.7, .935), (.10, .935), (0, .935)], 20, 'rueda')
            for j in range(n): a = 2*pi*j/n; u, w = V((0, cos(a), sin(a))), V((0, -sin(a), cos(a))); P.loft([[V((s*(x), 0, 0))+u*h+w*b*e for x, e in ((.795, -1), (.865, -1), (.865, 1), (.795, 1))] for h, b in ((cubo*.9, ancho*.62), (r-.10, ancho*.40))], 'rueda')
            if contrapeso: A = np.linspace(-.62, .62, 7); P.prism([((r-.10)*cos(a), (r-.10)*sin(a)) for a in A]+[((r-.27)*cos(a), (r-.27)*sin(a)) for a in A[::-1]], 'x', *par(s*.80, s*.87), 'rueda')
            P.cyl((s*.90, 0, 0), (s*1.05, 0, 0), .075, 12, 'acero')
        P.cyl((-.76, 0, 0), (.76, 0, 0), .09, 14, 'polvo')
    return f
