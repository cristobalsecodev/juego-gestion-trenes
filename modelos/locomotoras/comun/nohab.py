"""Lo que comparten las NOHAB de morro redondo (SNCB 52-54 y MAV M61): caja, morro, bogies de tres ejes y techo. Cada maquina pone la librea, los faros y sus rotulos.
Aqui el frente se mide desde el plano de topes (F = 0) y llega hasta la puerta de la cabina (D)."""
import math, numpy as np, maquina as m, piezas as p, bogies as b; from maquina import V, NS, Hueco, ventana
sin, cos, pi = math.sin, math.cos, math.pi
W, D, ZS, ALTO, RR = 1.470, 3.08, 1.20, 4.237, .505                    # semiancho; donde acaba el morro; bajo de la caja; techo; rueda
K = m.arco([(W, ZS), (W, 3.44), (1.425, 3.60), (1.27, 3.77), (.95, 3.95), (.5, 4.14), (0, ALTO)], [0, .3, .3, .5, .8, 1.2, 0], 3)
def en_poli(p, x, z, k=260):
    """mascara suave de un poligono en el frente"""
    q = np.array(p, float); r = np.full(x.shape, 1e9); dentro = np.zeros(x.shape, bool)
    for a, c in zip(q, np.roll(q, -1, 0)):
        e = c-a; t = np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/max(e@e, 1e-12), 0, 1); r = np.minimum(r, np.hypot(x-a[0]-t*e[0], z-a[1]-t*e[1])); dentro ^= ((a[1] > z) != (c[1] > z)) & (x < (c[0]-a[0])*(z-a[1])/(c[1]-a[1]+1e-12)+a[0])
    return np.clip(np.where(dentro, r, -r)*k+.5, 0, 1)
ZL = 1.27                                                               # costura entre la caja y el faldon
d_frente = lambda x, z: .62+.045*np.clip(z-1.24, 0, None)+.085*np.clip(z-1.24, 0, None)**2*.95+.10*np.minimum(np.abs(x), 1)**2+.10*np.minimum(np.abs(x), 1)**4
zt_ = lambda x: 3.38-.235*np.minimum(np.abs(x), 1.35)**2                # lomo del morro, al pie de las lunas
def fondo(x, z):
    """capo redondeado por arriba y, detras, las dos lunas inclinadas en uve"""
    x, z = np.asarray(x, float), np.asarray(z, float); zt = zt_(x); s = (z-(zt-.62))/.62; capo = d_frente(x, z)+1.02*(1-np.sqrt(np.clip(1-np.clip(s, 0, 1)**2.2, 0, 1)))+np.clip(s-1, 0, None)*30; luna = 1.93+.68*(np.maximum(z, 2.95)-3.37)+.25*(np.sqrt(x*x+.006)-.06)+.10*np.clip(z-3.95, 0, None)
    k = .035; return -k*np.logaddexp(-capo/k, -luna/k)
def radio(x, z): t = float(np.clip((z-2.55)/.60, 0, 1)); t = t*t*(3-2*t); e = float(np.clip((z-3.45)/.4, 0, 1)); return (.54*(1-t)+.10*t, (.95*(1-t)+.26*t)*(1-e)+.20*e)
LUNA = m.arco([(.135, 3.385), (.55, 3.345), (.95, 3.21), (1.235, 3.075), (1.325, 3.13), (1.29, 3.34), (1.13, 3.62), (.90, 3.83), (.62, 3.93), (.135, 3.985), (.135, 3.385)], [0, .6, .8, .05, .05, .3, .5, .5, .6, .05, 0], 3)[:-1]
LAT = [('l', d, z) for d, z in m.arco([(2.70, 2.91), (2.36, 2.91), (2.655, 3.40), (3.0, 3.40), (3.0, 2.91), (2.70, 2.91)], [0, .05, .06, .05, .05, 0], 3)[:-1]]
def morro(pintura, relieve=()):
    g = [[(x, float(zt_(x))-.62*(1-s)) for x in np.linspace(.02, 1.36, 12)] for s in (.62, .80, .91, .965, .992)]
    return m.Frente(K, D, fondo, radio=radio, regiones=dict(luna=LUNA, lat=LAT), pintura=pintura, relieve=[([(-1.45, 1.27), (1.45, 1.27)], False, 2), *relieve], guia=g, paso=.105, zc=2.55)
PV = lambda L, i: [5.60, 8.92, 10.76, L-5.60] if i == 0 else [5.60, L-10.76, L-8.92, L-5.60]          # ojos de buey: girar la maquina media vuelta la deja igual
PM = lambda L, i: 9.76 if i == 0 else L-9.76                            # puerta del centro
GR = (4.38, 2.835, 3.385)                                               # rejilla larga: comienzo y alturas
def borde(L): q = [(D, ZS), (6.72, ZS), (6.90, 1.17), (7.02, 1.09), (7.10, .95)]; return q+[(L-d, z) for d, z in q[::-1]]
def cuerpo(L):
    H = []
    for i in (0, 1):
        q = []
        for a in (3.475, L-3.475): q += [ventana(a-.185, a+.185, 2.92, 3.40, .05, marco='goma', ancho=.016), (lambda a: lambda lv: Hueco(m.rr((a-.20, 1.60), (a+.20, 1.80), .02 if lv < 2 else 0, 2), 'nicho', 'caja', .012, .004, .10, 'negro', 'caja'))(a)]
        for d in PV(L, i): q.append((lambda d: lambda lv: Hueco([(d+.17*cos(t), 2.57+.17*sin(t)) for t in np.arange(0, 2*pi-1e-6, 2*pi/(20, 12, 6)[lv])], 'ciega', 'caja', .028, .012, .02))(d))
        H.append(q)
    return m.Cuerpo([(W, .93)]+K[1:], D, L-D, 3.60, borde(L), H, forros=((D, 4.2, 1.9, 3.5), (L-4.2, L-D, 1.9, 3.5)))
def rejilla(A, L):
    """rejilla larga de malla, con las diagonales de la celosia detras, pintada en el costado"""
    a, z0, z1 = GR; c = L-a; A.rect(a, c, z0, z1, '#1b1d1f', r=.7)
    n = 11; ps = np.linspace(a, c, n+1)
    for i, (u, w) in enumerate(zip(ps, ps[1:])): A.poli([(u+.03, z0), (u+.13, z0), (w-.22, z1), (w-.32, z1)] if i % 2 else [(w-.03, z0), (w-.13, z0), (u+.22, z1), (u+.32, z1)], '#3b3e40'); A.rect(w-.045, w+.045, z0, z1, '#3f4244')
    for d in np.arange(a, c, .05): A.linea([(d, z0), (d+.55, z1)], 1, -.6); A.linea([(d+.55, z0), (d, z1)], 1, -.6)
def lado_comun(A, L, i, nerv):
    rejilla(A, L); c = PM(L, i); A.linea([(c-.46, ZL), (c-.46, 2.78), (c+.46, 2.78), (c+.46, ZL)], 2, -1); A.linea([(0, ZL), (L, ZL)], 2, -.8); A.chorro(GR[0], L-GR[0], GR[1], .5, .12)
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); A.linea([(f(3.12), ZL), (f(3.12), 3.46), (f(3.83), 3.46), (f(3.83), ZL)], 3, -1); A.linea([(f(3.13), 1.93), (f(3.82), 1.93)], 3, -1); A.linea([(f(3.17), 1.97), (f(3.17), 3.44), (f(3.79), 3.44), (f(3.79), 1.97)], 2, -.7)
        A.linea([(f(4.30), 2.79), (f(4.30), 3.43)], 1, -.5)
    A.remaches((GR[0], GR[1]-.03), (L-GR[0], GR[1]-.03), .16, 1, .8); A.remaches((GR[0], GR[2]+.03), (L-GR[0], GR[2]+.03), .16, 1, .8)
    for d in (7.3, 8.2, 9.2, 11.3): A.linea([((d if i else L-d), ZL), ((d if i else L-d), .95)], 1, -.7)
def techo_comun(A, L):
    for d in np.arange(2.7, L-2.6, 1.07): A.linea([(d, 0), (d, -1.05)], 2, -.8); A.remaches((d+.03, 0), (d+.03, -1.0), .09, 1, .7)
    A.linea([(2.7, -1.04), (L-2.7, -1.04)], 2, -.8); A.remaches((2.7, -1.0), (L-2.7, -1.0), .10, 1, .8)
def pelo(o, s, d, z0=1.30, z1=3.36, col='pasa'):
    """pasamanos alto de la puerta, con el quiebro de abajo"""
    P = o.P; x = lambda k: s*(W+k); y = o.Y(d); P.tube([(x(0), y, z1), (x(.075), y, z1), (x(.075), y, 2.05), (x(.045), y, 1.86), (x(.045), y, z0+.02), (x(0), y, z0)], .0165, 8 if o.d1 else 4, col, bend=.05, seg=3 if o.d1 else 1)
def faldon(o, F, col):
    """delantal bajo el morro: sigue su planta y se recorta en arco delante del bogie"""
    P = o.P; n = (9, 5, 3)[o.lv]; pts = [F.en(x, ZL-.02, -.012) for x in np.linspace(0, 1.0, n)]+[F.ed(1, d, ZL-.02, -.012) for d in np.linspace(1.62, 2.26, (12, 6, 4)[o.lv])]; con = [F.en(x, ZL-.02, -.012) for x in np.linspace(1.06, 1.40, (5, 3, 2)[o.lv])]; pts = pts[:n]+con+pts[n:]
    def bajo(q):
        d, x = q.y, q.x; return .60+(ZS-.60)*(1-math.sqrt(max(0, 1-min(1, max(0, (d-1.62)/.64))**2))) if d > 1.62 else .60 if d > 1.10 else .60-.30*min(1, (1.10-d)/.10)
    for s in (1, -1):
        L = [V((s*q.x, q.y-o.E1, q.z)) for q in pts]; B = [V((s*(q.x-.05*max(0, (.75-bajo(q)))), q.y-o.E1+.10*max(0, .75-bajo(q)), bajo(q))) for q in pts]
        for a, c, d_, e in zip(L, L[1:], B, B[1:]):
            w = V((0, 0, 1)).cross(c-a)*s*-1; w = w if w.y < 0 or w.x*s > 0 else -w; m.lamina(P, [a, c, e, d_], col, w)
            if o.d2: m.lamina(P, [a-w.normalized()*.02, c-w.normalized()*.02, e-w.normalized()*.02, d_-w.normalized()*.02], 'bajos', -w)
def extremo(o, i, F, E):
    """un extremo completo. E: NS con faldon, bocel (color de los marcos de las lunas), pasa, topes(o), faros [(x, z, radio, lente, largo de la carcasa)], extra(o, i)"""
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; g = dict(marco='goma', ancho=.026, hondo=.008, alto=.012); m.pon_frente(o, F, dict(luna=g, lat=dict(g, ancho=.018)), 'morro', 0, 1.95); m.cabina(o, 2.02, 4.15, 1.98, w=1.33, zc=3.80, dt=.42, kt=.72); en = lambda x, z, k=0.: F.en(x, z, k)+V((0, -o.E1, 0))
    faldon(o, F, E.faldon)
    # ---- faro alto y faros bajos, cada uno en su carcasa
    c = V((0, y(.93), 3.03)); P.lathe(c, (0, -1, 0), [(.175, -.62), (.178, -.10), (.170, -.02), (.158, .012), (.12, .014)] if d2 else [(.175, -.5), (.16, .01)], 24, 'carcasa'); p.faro(o, c+V((0, -.012, 0)), (0, -1, 0), .122, 0, 'aro_f', None)
    for x, z, r, lente, lar in E.faros:
        for s in (1, -1):
            q = en(s*x, z); a = V((s*x, q.y-lar, z)); P.lathe(a, (s*-.05, -1, 0), [(r*1.62, -lar-.42), (r*1.56, -lar*.8), (r*1.42, -.03), (r*1.30, .006), (r*1.0, .008)] if d2 else [(r*1.6, -lar-.3), (r*1.3, .006)], 22, 'carcasa'); p.faro(o, a+V((0, -.006, 0)), (s*-.05, -1, 0), r, 0, 'aro_f', None, lente)
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s)
        d2 and p.limpia(o, F, 0, (s*1.02, 3.80), (s*1.00, 3.50), .40, s*-24, e=.035)
        E.topes(o, s); P.box((s*.62, y(.40), .86), (s*1.13, y(1.05), 1.235), 'mesa_t', .012 if d1 else 0)
        # ---- enchufes de mando multiple y estribos rehundidos del costado del morro
        if d2:
            q = lambda d, z, k=0.: F.ed(s, d, z, k)+V((0, -o.E1, 0)); a, c = q(1.86, 2.06, .0), q(2.20, 2.06, .0); P.viga(a, c, .27, .05, X, 'enchufe', .008); [P.viga(q(d, 2.17, .03), q(d, 1.95, .03), .03, .02, X, 'enchufe', 0) for d in (1.93, 2.03, 2.13)] if d1 else None
            for d, z in ((1.74, 2.44), (2.48, 2.02)): P.viga(q(d-.11, z, .004), q(d+.11, z, .004), .10, .034, X, 'negro', 0); P.viga(q(d-.12, z-.055, .01), q(d+.12, z-.055, .01), .016, .035, X, 'caja', 0)
        # ---- puerta, pasamanos y escalerilla
        d2 and [pelo(o, s, d) for d in (3.12, 3.83)]; p.canalon(o, s, 2.66, 3.96, 3.475, col='caja', a=.03, h=.022)
        if d2:
            P.prism([(W-.03, 1.96), (W+.02, 1.93), (W+.02, 1.915), (W-.03, 1.90)] if s > 0 else [(-W+.03, 1.96), (-W-.02, 1.93), (-W-.02, 1.915), (-W+.03, 1.90)], 'y', y(3.15), y(3.80), 'caja', 0); P.box(S(3.27, 1.585, -.09), S(3.68, 1.602, .012), 'canto', 0); k = 3.71; P.cyl(S(k, 2.55, 0), S(k, 2.55, .05), .012, 8, 'inox'); P.box(S(k-.11, 2.54, .036), S(k+.01, 2.56, .052), 'inox', 0); d1 and p.marco(P, m.rr((3.165, 1.955), (3.785, 3.445), .05, 4), S, -.004, .008, -.003, .003, 'negro')
            for d in (3.23, 3.69): P.tube([(s*(W-.07), y(d), ZL+.03), (s*(W-.005), y(d), ZL+.03), (s*(W-.005), y(d), .54)], .022, 6 if d1 else 4, 'escala', bend=.06, seg=3)
            for z in (.55, .84, 1.12): P.box((s*(W-.16), y(3.22), z), (s*(W+.01), y(3.70), z+.025), 'escala', 0); P.box((s*(W+.008), y(3.23), z-.002), (s*(W+.013), y(3.69), z+.027), 'canto', 0)
        else: P.box((s*(W-.12), y(3.22), .54), (s*W, y(3.70), .58), 'escala', 0)
    # ---- enganche, mangas
    P.box((-.30, y(.50), .84), (.30, y(1.0), 1.23), 'mesa_t', 0); p.husillo(P, y(.50), 1.05, 'negro')
    if d2:
        for x, z in ((.36, .98), (.56, .96)): [p.manga(P, s*x, y(.60), z, .42, lado=s) for s in (1, -1)]
    E.extra(o, i, F, en)
def costados(o, L, E):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; a, z0, z1 = GR
    for s in (1, -1):
        S = p.S_(o, s); X = (s, 0, 0); i = 0 if s > 0 else 1; f = (lambda d: d) if i == 0 else (lambda d: L-d); c = PM(L, i)
        # ---- marcos de la rejilla y nervios
        for z in (z0-.02, z1): P.box(S(a-.03, z, -.004), S(L-a+.03, z+.02, .016), 'marco_r', 0)
        for d in (a-.03, a+(L-2*a)*.345, a+(L-2*a)*.655, L-a): P.box(S(d, z0, -.004), S(d+.03, z1, .016), 'marco_r', 0)
        if d2:
            pv = PV(L, i)
            for k, z in enumerate(E.nervios):
                T = [(4.02, c-.52), (c+.52, L-4.02)]
                if k == 0: T = [(max(u, 4.02), min(w, L-4.02)) for u, w in zip([0]+[d+.24 for d in pv], [d-.24 for d in pv]+[L])]; T = [(u, w) for u, w in T if w-u > .4 and not (u < c < w)]
                for u, w in T: P.prism([(s*(W-.004), z-.022), (s*(W+.024), z-.010), (s*(W+.024), z+.008), (s*(W-.004), z+.020)], 'y', Y(u), Y(w), 'nervio', 0)
            for d in (6.84, 12.06): u = f(d); P.box(S(u-.17, 1.935, 0), S(u+.17, 2.20, .045), 'enchufe', .010 if d1 else 0); d1 and [P.box(S(u+k-.012, 1.95, .04), S(u+k+.012, 2.185, .065), 'enchufe', 0) for k in (-.09, 0, .09)]
            u = c+(.40 if i == 0 else -.40); [P.cyl(S(u, z-.05, .014), S(u, z+.05, .014), .014, 6, 'caja') for z in (1.6, 2.5)] if d1 else None; P.box(S(c-.12, 2.62, 0), S(c+.12, 2.74, .02), 'caja', 0)
            for q, z in ((c, 1.12),): P.box(S(q-.20, z-.07, -.03), S(q+.20, z+.05, .004), 'negro', 0)
        # ---- bajo el bastidor: bateria, deposito de gasoleo y estribos
        p.cofre(P, (s*.62, Y(f(7.35)), .46), (s*1.30, Y(f(9.05)), .96), 'bajos', (.62, .80)); p.cofre(P, (s*.80, Y(f(9.12)), .52), (s*1.25, Y(f(9.86)), .96), 'bajos', (), .012)
        if d2:
            for z in (.62, .90): P.box((s*1.24, Y(c-.22), z), (s*1.47, Y(c+.22), z+.025), 'escala', 0); P.box((s*1.468, Y(c-.21), z-.002), (s*1.474, Y(c+.21), z+.027), 'canto', 0)
            for k in (-.22, .22): P.box((s*1.24, Y(c+k)-.012, .60), (s*1.30, Y(c+k)+.012, .97), 'escala', 0)
            P.tube([(s*1.34, Y(3.9), 1.13), (s*1.34, Y(6.9), 1.13)], .016, 6, 'bajos'); P.tube([(s*1.34, Y(L-3.9), 1.13), (s*1.34, Y(L-6.9), 1.13)], .016, 6, 'bajos')
            for e in (1, -1): g = (lambda d: d) if e > 0 else (lambda d: L-d); P.tube([(s*1.36, Y(g(6.75)), 1.18), (s*1.38, Y(g(6.86)), .95), (s*1.30, Y(g(6.80)), .70), (s*1.18, Y(g(6.62)), .62)], .021, 6, 'goma', bend=.08); P.tube([(s*1.40, Y(g(2.42)), 1.18), (s*1.42, Y(g(2.20)), .92), (s*1.36, Y(g(2.32)), .60), (s*1.22, Y(g(2.66)), .56)], .021, 6, 'goma', bend=.08)
        P.lathe((s*.60, Y(f(10.05)), .66), (0, 1 if i == 0 else -1, 0), [(0, 0), (.30, .02), (.36, .07), (.36, 1.43), (.30, 1.48), (0, 1.50)] if d2 else [(0, 0), (.36, .02), (.36, 1.48), (0, 1.50)], 24, 'bajos')
    [P.box((-1.41, Y(min(a, c)), 1.13), (1.41, Y(max(a, c)), 1.225), 'bajos', 0) for a, c in ((1.15, 3.2), (L-1.15, L-3.2))]
    P.box((-1.30, Y(3.0), .98), (1.30, Y(L-3.0), 1.20), 'bajos', 0); P.box((-.60, Y(7.3), .50), (.60, Y(L-7.3), 1.0), 'bajos', 0)
def techo(o, L, vent=(7.55, 9.25), escape=11.7, persiana=6.45):
    """dos ventiladores con su sombrerete, el escape y las persianas"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; Z = lambda x: float(np.interp(abs(x), [q[0] for q in K[::-1]], [q[1] for q in K[::-1]]))
    for d in vent:
        n = 28 if d1 else 14; R = .66; c = V((0, Y(d), 0)); q = [V((R*cos(t), Y(d)+R*sin(t), Z(R*cos(t))+.006)) for t in np.arange(0, 2*pi-1e-6, 2*pi/n)]
        for a, e in zip(q, q[1:]+q[:1]): m.lamina(P, [c+V((0, 0, ALTO-.05)), a, e], 'negro', (0, 0, 1))
        if d2: [P.viga(a+V((0, 0, .012)), e+V((0, 0, .012)), .035, .03, (0, 0, 1), 'techo', 0) for a, e in zip(q, q[1:]+q[:1])]
        P.lathe((0, Y(d), ALTO-.03), (0, 0, 1), [(.50, 0), (.50, .055), (.47, .075), (.30, .115), (0, .125)] if d2 else [(.50, 0), (.48, .07), (0, .12)], 26, 'techo')
        if d1: [P.viga((.36*cos(t), Y(d)+.36*sin(t), ALTO+.075), (.485*cos(t), Y(d)+.485*sin(t), ALTO+.052), .018, .02, (0, 0, 1), 'negro', 0) for t in np.arange(0, 2*pi-1e-6, 2*pi/22)]
    P.lathe((0, Y(escape), ALTO-.06), (0, 0, 1), [(.30, 0), (.30, .08), (.24, .10), (.23, .17), (.27, .18), (.27, .22), (.20, .225), (.19, .12), (0, .12)] if d2 else [(.28, 0), (.25, .22), (0, .22)], 22, 'bajos')
    if d2:
        for s in (1, -1):
            for k in range(7): x = .28+k*.085; P.viga((s*x, Y(persiana-.32), Z(x)+.012), (s*x, Y(persiana+.32), Z(x)+.012), .045, .022, (s*.35, 0, 1), 'negro' if k % 2 else 'techo', 0)
        for d in (5.2, 13.4): P.lathe((0, Y(d), ALTO-.02), (0, 0, 1), [(.16, 0), (.16, .05), (.13, .07), (0, .08)], 16, 'techo')
def bogie(P):
    """bogie fundido de tres ejes, con la timoneria del freno por fuera"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; r = RR; A = (-2.0, 0, 2.0); par = b.par
    q = [(-2.62, .90), (-2.40, 1.08), (-1.95, 1.12), (0, 1.10), (1.95, 1.12), (2.40, 1.08), (2.62, .90), (2.36, .30), (1.72, .30), (1.56, .49), (.42, .49), (.27, .30), (-.27, .30), (-.42, .49), (-1.56, .49), (-1.72, .30), (-2.36, .30)]
    for s in (1, -1):
        X = (s, 0, 0); b.larguero(P, s, q, .98, 1.10, 'bogie', .016)
        for y in A:
            b.caja_grasa(P, s, y, r, 1.04, .30, .165, 'bogie', 'bogie', ancho=.20, alto=.20)
            if d2:
                for e in (1, -1): P.prism([(y+e*.21, .86), (y+e*.30, .86), (y+e*.42, .70), (y+e*.34, .30), (y+e*.21, .30)], 'x', *par(s*1.09, s*1.145), 'bogie', bv)
                P.prism([(y-.30, .86), (y+.30, .86), (y+.22, .92), (y-.22, .92)], 'x', *par(s*1.09, s*1.145), 'bogie', bv); P.box((s*1.06, y-.15, .73), (s*1.19, y+.15, .765), 'negro', 0); P.box((s*1.05, y-.24, .275), (s*1.14, y+.24, .315), 'bogie', bv)
        if d2:
            # ---- palancas junto al eje central, tirantes de arriba y cilindros entre ejes
            for e, yp in ((-1, -.38), (1, .42)): P.prism([(yp-.09, 1.18), (yp+.09, 1.18), (yp+.055, .56), (yp-.055, .56)], 'x', *par(s*1.17, s*1.215), 'bogie', bv); P.cyl((s*1.15, yp, 1.06), (s*1.24, yp, 1.06), .045, 10, 'bogie'); P.cyl((s*1.15, yp, .62), (s*1.24, yp, .62), .035, 8, 'bogie'); yc = e*1.0; b.cilindro_freno(P, (s*1.19, yc+e*.30, .61), (s*1.19, yc-e*.02, .61), .105, 'bogie', .26); P.cyl((s*1.19, yp, 1.03), (s*1.19, e*1.35, 1.01), .028, 7, 'bogie'); P.cyl((s*1.19, yp+e*.28, 1.03), (s*1.19, yp+e*.66, 1.022), .055, 10, 'bogie', bev=.012 if d1 else 0); P.cyl((s*1.19, e*1.35, 1.01), (s*1.19, e*2.42, .99), .016, 6, 'bogie'); P.box((s*1.10, yp-.12, 1.10), (s*1.25, yp+.12, 1.17), 'bogie', bv)
            for e in (1, -1): P.tube([(s*1.12, e*1.52, .56), (s*1.16, e*1.52, .84), (s*1.16, e*1.05, .86), (s*1.16, e*.95, .74)], .013, 6, 'cable', bend=.05); b.amortiguador(P, (s*1.16, e*2.44, .56), (s*1.16, e*2.44, .92), .035, 'bogie'); P.tube([(s*1.0, e*2.5, .62), (s*.92, e*2.58, .40), (s*.84, e*2.52, .10)], .02, 6, 'hierro', bend=.08)
    b.traviesas(P, (-2.46, 2.46), .66, .95, .98, .06); b.traviesas(P, (-1.0, 1.0), .55, 1.02, .98, .10); P.cyl((0, 0, .75), (0, 0, 1.12), .30, 18, 'hierro'); b.zapatas(P, A, r); b.motores(P, A, r, (1, 1, -1), .32)
