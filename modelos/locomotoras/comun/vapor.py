"""Piezas de locomotora de vapor para el molde de maquina.py: ruedas motrices y libres, bielas acanaladas y distribucion Walschaerts resuelta con sus articulaciones.
Las distancias d crecen hacia atras y el cilindro va por delante del eje motor. El giro 'a' de una rueda es el de su manivela, contado desde abajo; al avanzar crece."""
import math, bpy, numpy as np
from mathutils import Vector as V
sin, cos, pi, hypot = math.sin, math.cos, math.pi, math.hypot
def preparar(m): globals().update({k: getattr(m, k) for k in ('P3', 'lamina', 'marco', 'rr', 'tex', 'u')})
def giro(a, p): return p[0]*cos(a)-p[1]*sin(a), p[0]*sin(a)+p[1]*cos(a)

class Walschaerts:
    """eje: (d, z) del eje motor. man, bie: manivela y biela. zci: altura del cilindro. exc: bulon de la contramanivela respecto al eje con la manivela abajo. pco, bco: eje de la corredera y largo de su brazo. tac: lo que baja el taco. bex: biela de excentrica.
    rad: largo de la barra de radio. zpa, zva, zba: alturas de las tres tomas de la palanca de avance (barra, vastago y bieleta). bun: largo de la bieleta. brazo: su toma en la cruceta, respecto al bulon"""
    def __init__(s, **k): s.__dict__.update(k)
    def __call__(s, a):
        """(d, z) y giro de cada pieza de un costado"""
        m = giro(a, (0, -s.man)); m = (s.eje[0]+m[0], s.eje[1]+m[1]); c = m[0]-math.sqrt(s.bie**2-(m[1]-s.zci)**2); e = giro(a, s.exc); e = (s.eje[0]+e[0], s.eje[1]+e[1]); P = s.pco
        d = hypot(e[0]-P[0], e[1]-P[1]); b = math.atan2(e[1]-P[1], e[0]-P[0]); q = b-math.acos((s.bco**2+d*d-s.bex**2)/(2*s.bco*d)); f = (P[0]+s.bco*cos(q), P[1]+s.bco*sin(q)); g = q+pi/2          # el pie de la corredera cierra el triangulo
        t = giro(g, (0, -s.tac)); t = (P[0]+t[0], P[1]+t[1]); L = s.zpa-s.zba; ar = t[0]-math.sqrt(s.rad**2-(t[1]-s.zpa)**2)
        v = (c+s.brazo[0], s.zci+s.brazo[1]); w = (v[0]-ar, v[1]-s.zpa); d = hypot(*w); h = (L*L-s.bun**2+d*d)/(2*d); j = math.sqrt(L*L-h*h); b = (ar+(w[0]*h+w[1]*j)/d, s.zpa+(w[1]*h-w[0]*j)/d)          # palanca y bieleta: corte de dos circulos
        k = math.atan2(b[0]-ar, s.zpa-b[1]); val = ar+sin(k)*(s.zpa-s.zva)
        return {'Motriz': ((c, s.zci), math.atan2(m[1]-s.zci, m[0]-c)), 'Cruceta': ((c, s.zci), 0), 'Excentrica': (f, math.atan2(e[1]-f[1], e[0]-f[0])), 'Corredera': (P, g), 'Radio': ((ar, s.zpa), math.atan2(t[1]-s.zpa, t[0]-ar)),
                'Palanca': ((ar, s.zpa), k), 'Bieleta': (b, math.atan2(v[1]-b[1], v[0]-b[0])), 'Vastago': ((val, s.zva), 0), 'manivela': (m, a)}
VUELTA = [(1+k, 2*pi*k/30) for k in range(31)]                          # un giro completo de rueda en un segundo
def pistas(o, name, fr):
    """clip con posicion y giro sobre X: fr = [(cuadro, (x, y, z), angulo)]"""
    act = bpy.data.actions.new(f'{name}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; l0, r0 = o.location.copy(), o.rotation_euler.copy(); mueve = max((V(p)-V(fr[0][1])).length for _, p, _ in fr) > 1e-5; gira = max(abs(a-fr[0][2]) for *_, a in fr) > 1e-5
    for t, p, a in fr:
        if mueve: o.location = p; o.keyframe_insert('location', frame=t)
        if gira: o.rotation_euler = (a, 0, 0); o.keyframe_insert('rotation_euler', frame=t)
    for kp in [kp for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves for kp in fc.keyframe_points]: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.action_slot = slot; tr.mute = True; o.location, o.rotation_euler = l0, r0

# ================= RUEDAS =================
def llanta(P, s, r, ri, col='rueda', aro='llanta'):
    """aro con pestana y perfil de rodadura, cerrado"""
    q = [(ri, .775), (ri, .895), (ri+.045, .900), (ri+.05, .912), (r-.012, .914), (r-.002, .905), (r, .845), (r+.012, .815), (r+.0285, .806), (r+.0285, .790), (r+.014, .778), (ri, .775)] if P.lv == 0 else [(ri, .775), (ri, .90), (ri+.05, .912), (r-.002, .905), (r, .845), (r+.0285, .806), (r+.028, .79), (r-.01, .778), (ri, .775)] if P.lv == 1 else [(ri, .905), (r, .905), (r+.0285, .80), (ri, .905)]
    m = (64, 40, 28)[P.lv] if r > .7 else (44, 30, 20)[P.lv]; k = len(P.c); n = P.sg(m); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in q], m, col, False); a, b, c = ((3, 5, 8), (2, 3, 5), (0, 1, 2))[P.lv]; P.c[k+a*n:k+b*n] = [aro]*((b-a)*n); P.c[k+b*n:k+c*n] = ['pulido']*((c-b)*n)
def radios(P, s, n, r0, r1, w0, w1, ph=0., col='rueda'):
    for i in range(n):
        a = 2*pi*i/n+ph; e = V((0, -sin(a), cos(a))); t = V((0, cos(a), sin(a)))
        if P.lv == 2: lamina(P, [V((s*.86, 0, 0))+e*r+t*w for r, w in ((r0, w0), (r0, -w0), (r1, -w1), (r1, w1))], col, (s, 0, 0)); continue
        sec = lambda r, w, g: [V((s*(.845+q), 0, 0))+e*r+t*p for p, q in (((-w, 0), (-w*.5, g), (w*.5, g), (w, 0), (w*.5, -g), (-w*.5, -g)) if P.lv == 0 else ((-w, 0), (0, g), (w, 0), (0, -g)))]; P.loft([sec(r0, w0, .046), sec(r1, w1, .034)], col, caps=False)
def motor(R, man, n=20, fase=pi/2, exc=None, xm=(1.0, 1.08), pin=.055, contrapeso=.52, tapa='pulido', xe=None, luna=(0, 0)):
    """eje acoplado: ruedas de radios con su cubo de manivela y contrapeso, la izquierda calada 'fase' por delante de la derecha. xm: donde acaba el bulon. exc: con contramanivela; xe = (x de su brazo, x donde acaba su bulon). contrapeso: distancia de la cuerda del contrapeso al centro. luna: su giro"""
    def f(P):
        for s, g in ((-1, 0), (1, fase)):
            q = lambda x, p: V((s*x, *giro(g, p))); X = (s, 0, 0); llanta(P, s, R, R-.145); radios(P, s, n, .19, R-.14, .032, .022)
            P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in (((0, .76), (.21, .76), (.225, .80), (.215, .925), (.18, .945), (0, .945)) if P.lv == 0 else ((.225, .79), (.215, .925), (.18, .945), (0, .945)) if P.lv == 1 else ((.22, .80), (.19, .945), (0, .945)))], 24, 'rueda')
            if P.lv == 0: P.lathe((s*.945, 0, 0), X, [(.125, 0), (.122, .006), (.022, .008), (.018, .014), (0, .014)], 20, 'rueda')
            P.prism([giro(g, p) for p in ((-.155, .02), (-.115, -man*.95), (-.07, -man-.105), (.07, -man-.105), (.115, -man*.95), (.155, .02))], 'x', *sorted((s*.80, s*.935)), 'rueda', .012 if P.lv == 0 else 0)
            if P.lv < 2: P.cyl(q(.92, (0, -man)), q(xm[1] if exc else xm[0], (0, -man)), pin*1.25 if exc else pin, 14, tapa)
            rc = R-.142; h = contrapeso*rc; a = math.acos(h/rc); m = (14, 9, 5)[P.lv]; P.prism([giro(g+luna[s > 0], (rc*sin(-a+2*a*i/m), rc*cos(-a+2*a*i/m))) for i in range(m+1)], 'x', *sorted((s*.795, s*.90)), 'rueda', .008 if P.lv == 0 else 0)
            if exc:
                c = [giro(g, (0, -man)), giro(g, exc)]
                if P.lv < 2: P.viga((s*xe[0], *c[0]), (s*xe[0], *c[1]), .085, .045, X, 'biela', .008); P.cyl((s*(xe[0]-.03), *c[0]), (s*(xe[0]+.03), *c[0]), .082, 16, 'biela', bev=.005 if P.lv == 0 else 0); P.cyl((s*(xe[0]-.02), *c[1]), (s*xe[1], *c[1]), .042, 12, 'pulido')
        P.cyl((-.78, 0, 0), (.78, 0, 0), .11, 14, 'polvo')
    return f
def libre(r, n=10, pasa=0., cubo=.13):
    """eje de ruedas de radios sin acoplar, o de disco si n = 0. pasa: hasta donde sale el munon, si las cajas son exteriores"""
    def f(P):
        for s in (1, -1):
            llanta(P, s, r, r-.115)
            if n: radios(P, s, n, cubo*.8, r-.11, .036, .026, .15); P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in (((0, .76), (cubo, .76), (cubo*1.05, .80), (cubo, .94), (cubo*.8, .955), (0, .955)) if P.lv == 0 else ((cubo*1.05, .79), (cubo, .95), (0, .95)))], 20, 'rueda'); P.lathe((s*.955, 0, 0), (s, 0, 0), [(.05, 0), (.045, .010), (.018, .012), (0, .012)], 12, 'rueda') if not pasa and P.lv == 0 else None
            else: P.lathe((0, 0, 0), (1, 0, 0), [(a, b*s) for a, b in ((0, .77), (.14, .77), (.16, .80), (r-.12, .81), (r-.12, .84), (.17, .85), (.15, .93), (0, .93))], 26, 'rueda')
            if pasa: P.cyl((s*.92, 0, 0), (s*pasa, 0, 0), .07, 10, 'acero')
        P.cyl((-.78, 0, 0), (.78, 0, 0), .085, 12, 'polvo')
    return f

# ================= BIELAS =================
def canal(P, s, a, b, h0, h1, x0, x1, col='biela', fondo='biela_o'):
    """barra acanalada de a a b a lo largo de d; h0, h1: medio canto en cada punta"""
    P.loft([[V((s*x, d, z*h)) for x, z in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))] for d, h in ((a, h0), (b, h1))], col)
    if P.lv == 2: return
    m = .10*(1 if b > a else -1); g = .0015
    if P.lv == 1: lamina(P, [(s*(x1+g), a+m, -h0*.5), (s*(x1+g), b-m, -h1*.5), (s*(x1+g), b-m, h1*.5), (s*(x1+g), a+m, h0*.5)], fondo, (s, 0, 0)); return
    for e in (1, -1): P.loft([[V((s*(x1+x), d, e*h*z)) for x, z in ((0, .46), (.006, .52), (.006, .98), (0, 1.))] for d, h in ((a+m*.4, h0), (b-m*.4, h1))], col)          # alas del perfil
    lamina(P, [(s*(x1+g), a+m*.5, -h0*.5), (s*(x1+g), b-m*.5, -h1*.5), (s*(x1+g), b-m*.5, h1*.5), (s*(x1+g), a+m*.5, h0*.5)], fondo, (s, 0, 0))
def ojo(P, s, d, z, r, x0, x1, tapa=None, col='biela'):
    P.cyl((s*x0, d, z), (s*x1, d, z), r, 18, col, bev=.004 if P.lv == 0 else 0)
    if P.lv < 2: P.lathe((s*x1, d, z), (s, 0, 0), [(r*.62, 0), (r*.58, .006), (r*.2, .008), (0, .008)], 14, tapa or 'pulido')
