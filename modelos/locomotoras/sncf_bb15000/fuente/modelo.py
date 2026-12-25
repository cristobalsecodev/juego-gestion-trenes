"""SNCF BB 15000 (BB 15001, «nez cassé», gris, rojo y naranja TEE): datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de dos fotos de costado de la 15002 y una de frente de la 15001, ajustando las tres camaras a la vez con las cotas publicadas (herramienta de triangulacion; error medio de 4 px, unos 3 cm)."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt, nohab as n; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, W, D, RR = 17.480, 9.694, 1.40, 1.475, 1.98, .625           # publicado: longitud, pivotes, empate 2,80, rueda de 1 250
GRIS, OSC, ROJO, NAR, TECHO, NEG = '#c4c4b8', '#4b565a', '#761a22', '#e5682a', '#8b979b', '#1c1d1e'
ZB, ZC, ZV, ZT = 1.17, 2.64, 3.200, 3.70                                 # bajo de la caja; pie de las lunas; cornisa; techo
K = [(W, ZB), (W, ZV), (W+.026, ZV+.028), (W+.008, 3.385)]+m.arco([(W+.008, 3.385), (1.26, 3.600), (.62, 3.672), (0, ZT)], [0, .06, .5, 0], 3)[1:]
AL = np.array([1.00, 1.50, 1.512, 2.17, 2.27, 2.35, 2.42, ZC, 2.665, ZV, ZV+.028, 3.385, 3.600, 3.75]); DE = np.array([.745, .735, .695, .600, .606, .640, .715, 1.185, 1.215, 1.045, 1.000, 1.045, 1.300, 2.00])
xc = lambda z: 1.155+.045*np.clip((2.17-z)/.67, -.3, 1.2)
def fondo(x, z):
    """tres caras: morro que se mete hacia abajo, capo tendido y lunas en contrapendiente bajo la cornisa"""
    x, z = np.abs(np.asarray(x, float)), np.asarray(z, float); t = np.clip((z-2.35)/(ZC-2.35), 0, 1); c = .60*np.clip(x-xc(z), 0, None)*(1-t)+t*(.03*x+.34*np.clip(x-1.225, 0, None)); return np.interp(z, AL, DE)+c
rad = lambda x, z: (.10, .12) if z < ZC else (.07, .10) if z < 3.40 else (.05, .10)
VID = m.arco([(.60, 2.685), (1.165, 2.695), (1.185, 3.150), (.115, 3.155), (.115, 2.685), (.60, 2.685)], [0, .05, .05, .03, .03, 0], 3)[:-1]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
NARP = lambda e: [(.86-e, 2.26), (3.25, 2.60), (2.73, ZV), (L-2.73, ZV), (L-3.25, 2.60), (L-.86+e, 2.26), (L-1.03, 1.88), (1.03, 1.88)]
ROJP = lambda e: [(.95, 2.205), (3.70, 2.445), (3.07, 3.14), (L-3.07, 3.14), (L-3.70, 2.445), (L-.95, 2.205), (L-1.105, 1.945), (1.105, 1.945)]
OSCP = [(1.0, ZC), (3.25, ZC-.035), (2.73, ZV), (1.0, ZV)]
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .42, np.float32); a = np.abs(X); lat = a > W-.004; f = np.float32
    c = m.mix(c, m.rgb(OSC), (((Z > ZC+.004) & (Z < ZV+.016) & ~lat) | (lat & (Z < ZV+.016) & (Z > ZC-.03) & (D_ > 1.0))).astype(f))
    for q, k in ((NARP(0), NAR), (ROJP(0), ROJO)): c = m.mix(c, m.rgb(k), (n.en_poli(q, D_, Z)*lat).astype(f))
    k = aa(xc(Z)-.012-a)*aa(Z-1.512)*aa(2.165-Z); c = m.mix(c, m.rgb(ROJO), k); c = m.mix(c, m.rgb(NAR), k*aa(Z-1.935)*aa(2.035-Z)); c = m.mix(c, m.rgb(TECHO), aa(Z-3.385)); return c, r, None
FR = m.Frente(K, D, fondo, radio=rad, regiones=dict(luna=VID), aristas=[[(0, 1.50), (1.30, 1.50)], [(0, ZC), (1.32, ZC)], [(0, ZV), (1.36, ZV), ('l', 1.30, ZV), ('l', 1.6, ZV), ('l', D, ZV)], [(0, ZV+.028), (1.38, ZV+.028), ('l', 1.30, ZV+.028), ('l', 1.6, ZV+.028), ('l', D, ZV+.028)], [(0, 3.385), (1.40, 3.385)], [(xc(2.17), 2.17), (xc(1.51), 1.51)], [(1.225, 2.68), (1.225, 3.17)]], guia=[[(0, 2.17), (1.12, 2.17)], [(0, 2.29), (1.15, 2.29)], [(0, 2.37), (1.2, 2.37)], [(0, 2.44), (1.25, 2.44)]], pintura=pinta, relieve=[([(-xc(2.165), 2.165), (xc(2.165), 2.165), (xc(1.515), 1.515), (-xc(1.515), 1.515)], True, 1)], paso=.12, zc=2.45, mezcla=.03)
# ================= TEXTURA =================
PU = (2.10, 2.70); G = (4.37, 12.84); ZG = (1.99, 3.03)                 # pasamanos de la puerta; rejilla grande del costado izquierdo (en el derecho, girada media vuelta)
def lado(A, i):
    e = lambda q: [(d, z) for d, z in q]
    for s in (0, 1): A.poli([(L-d if s else d, z) for d, z in OSCP], OSC, r=.42)
    A.poli(e(NARP(0)), NAR); A.poli(e(ROJP(0)), ROJO); g = G if i == 0 else (L-G[1], L-G[0]); A.rect(*g, *ZG, '#55534c', h=-.3)
    for z in (2.33, 2.68): A.rect(*g, z-.008, z+.008, '#7b7a71', h=.2)
    for d in (1.22, L-1.22): A.linea([(d, ZB), (d, ZC)], 3, -.9)
    for d in (6.2, 8.74, 11.28): A.linea([(d, ZB), (d, 1.86)], 1, -.4)
    A.linea([(D, 1.215), (L-D, 1.215)], 1, -.5); A.linea([(D, ZV-.004), (L-D, ZV-.004)], 2, -.8); A.chorro(*g, 1.99, .55, .35)
    for d in (5.0, 8.7, 12.4): A.chorro(d-.2, d+.2, 1.85, .5, .35)
def techo(A):
    for d in (2.78, 6.10, 11.35, L-2.78): A.linea([(d, 0), (d, -1.6)], 3, -.9)
    A.rect(6.2, 14.7, -1.0, 0, '#7f8a8d')
def emblema(im, D_, e):
    """SNCF entrelazada, en gris sobre disco naranja"""
    w, h_ = im.size; r = w*.49; x, y = w/2, h_/2; c = (190, 190, 182); D_.ellipse((x-r, y-r, x+r, y+r), fill=c); D_.ellipse((x-r*.90, y-r*.90, x+r*.90, y+r*.90), fill=(222, 100, 42)); D_.arc((x-r*.74, y-r*.74, x+r*.74, y+r*.74), 40, 320, fill=c, width=int(r*.15))
    h.texto(im, x+r*.02, y+r*.38, 'S', r*.85, '#bebeb6', an=.8, b='Sans-Bold', centro=True); h.texto(im, x+r*.20, y+r*.22, 'F', r*.80, '#bebeb6', an=.8, b='Sans-Bold', centro=True); h.texto(im, x+r*.42, y+r*.52, 'N', r*.70, '#bebeb6', an=.8, b='Sans-Bold', centro=True)
def escudo(im, D_, e):
    """escudo de Estrasburgo: banda roja sobre plata, con el borde dorado"""
    w, h_ = im.size; q = [(0, 0), (w, 0), (w, h_*.62), (w*.78, h_*.86), (w*.5, h_), (w*.22, h_*.86), (0, h_*.62)]; t = lambda k: [(w/2+(a-w/2)*k, h_*.48+(b_-h_*.48)*k) for a, b_ in q]; D_.polygon(q, fill=(196, 160, 70)); D_.polygon(t(.88), fill=(226, 226, 220)); D_.polygon([(w*.09, h_*.10), (w*.36, h_*.10), (w*.92, h_*.56), (w*.80, h_*.76), (w*.70, h_*.82), (w*.09, h_*.32)], fill=(170, 30, 34))
ROT = {'num': (.56, .165, ROJO, 420, letrero('15001', '#d8d8d0', .86, .96, 'Sans-Bold')), 'emb': (.37, .37, NAR, 420, emblema), 'sncf': (.78, .22, GRIS, 420, letrero('SNCF', '#5c6468', .90, .96, 'Sans-Bold')), 'numl': (.62, .17, GRIS, 420, letrero('BB 15001', '#4a5256', .80, .98, 'Sans-Regular')), 'esc': (.26, .34, GRIS, 420, escudo), 'tara': (.24, .30, GRIS, 380, lineas(('90 t', '69 t', '72 t', '160 km/h'), '#4a5256', .66, 'Sans-Regular')), 'placa': (.40, .15, '#7d7c74', 420, lineas(('SOCIÉTÉ MTE', 'ALSTHOM · 1971'), '#d8d6cc', .62, 'Sans-Bold', ('#4b4a45', 3)))}
H = h.Hoja('T_SNCF_BB15000', AQUI+'/salida', L, (1.13, 3.42), dict(caja=(GRIS, .42, 0), techo=(TECHO, .55, .1), rojo=(ROJO, .38, 0), oscuro=(OSC, .42, 0), blanco_b=(GRIS, .4, 0), negro_b=(NEG, .6, .05), bogie=('#4a4640', .75, .1), bajos=('#312f2c', .75, .1), cofre=('#5a564e', .7, .1), escala=('#8d8d86', .5, .4), lama=('#8f8d82', .45, .5), marco_g=('#a5a499', .4, .5), inox=('#b9bcbc', .3, .9), alum=('#a9abaa', .3, .85), cromo=('#c0c2c2', .25, .9), rojo_f=('#c8262a', .15, 0), panto=('#5f6568', .5, .3), interior=('#8f9a94', .7, 0), tanque=('#8a8176', .55, .3)), 'caja', lado, techo, semitecho=1.75, c_techo='techo', frentes=dict(morro=(FR, 290)), rotulos=ROT, mugre=1.0, mugre_techo=1.3)
m.preparar(H); pt.preparar(m)
def huecos(i):
    q = []
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); a, c = sorted((f(2.245), f(2.585))); q.append(ventana(a, c, 2.665, 3.13, .05, marco='goma', ancho=.018)); a, c = sorted((f(2.25), f(2.57))); q.append(ventana(a, c, 1.265, 1.395, .02, clase='nicho', marco='caja', ancho=.012, alto=.006, hondo=.12, col='negro', borde='negro'))
    g = G if i == 0 else (L-G[1], L-G[0]); q.append(ventana(g[0], g[1], *ZG, 0, clase='nicho', marco='marco_g', ancho=.045, alto=.035, hondo=.05, col='reja_o', borde='marco_g')); return q
CAJA = m.Cuerpo(K, D, L-D, 3.385, None, [huecos(0), huecos(1)], forros=((D, 3.0, 1.9, 3.1), (L-3.0, L-D, 1.9, 3.1)))
# ---- faldon rojo: traviesa que da la vuelta y sube en rampa hasta la puerta
PL = [(0, .745), (.6, .745), (1.12, .750), (1.20, .765), (W-.07, .925), (W-.01, .985), (W-.004, 1.06), (W-.004, 1.25), (W-.004, 1.6), (W-.004, 2.1), (W-.004, 2.62)]
bajo = lambda x, d: .84 if d < 1.30 else .84+(ZB-.02-.84)*(d-1.30)/1.32
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, -o.E1, 0)); m.pon_frente(o, FR, dict(luna=dict(marco='goma', ancho=.045, hondo=.012, alto=.016)), 'morro', 0, 2.2)
    m.cabina(o, 1.42, 2.95, 1.62, w=1.36, zc=3.42, dt=-.15, kt=.93); pl = PL if d1 else PL[::2]+PL[-1:] if d2 else [PL[0], PL[3], PL[5], PL[7], PL[-1]]
    p.falda(P, y(0), pl, [ZB+.002, 1.0, .84] if d2 else [ZB+.002, .84], bajo, lambda x, d, z: 'rojo', None)
    # ---- topes, enganche y quitapiedras de una pieza
    for s in (1, -1): P.lathe((s*.875, y(.76), 1.04), (0, -1, 0), [(.20, 0), (.19, .10), (.15, .13)], 18 if d1 else 10, 'cofre', False); p.tope(P, s*.875, y(.70), y(0), 1.04, .205, 'cofre', ancho=.29, base=.15, plato='negro_b')
    p.husillo(P, y(.74), 1.02, 'hierro'); q = [(-1.32, .98), (-1.10, .80), (-.55, .70), (0, .68), (.55, .70), (1.10, .80), (1.32, .98)]
    P.loft([[V((x*k, y(d+e), z)) for x, d in q]+[V((x*k, y(d+e+.025), z)) for x, d in q[::-1]] for z, e, k in ((.56, .10, .96), (.36, .07, .98), (.20, .0, 1.), (.13, -.07, 1.01))], 'bajos')
    if d2:
        for s in (1, -1): P.box((s*.95-.05, y(.92), .40), (s*.95+.05, y(1.02), .95), 'bajos', 0)
        P.box((-.38, y(.72), .86), (.38, y(.76), 1.14), 'negro_b', .01 if d1 else 0)
        for x, z, g in ((-.42, 1.02, .50), (.34, 1.05, .46), (.50, 1.05, .52)): p.manga(P, x, y(.735), z, g, lado=1 if x > 0 else -1)
        P.tube([(-.55, y(.74), 1.0), (-.55, y(.66), 1.30), (-.40, y(.66), 1.32), (-.40, y(.74), 1.08)], .022, 7 if d1 else 5, 'blanco_b', bend=.07)
        P.tube([(1.20, y(.76), 1.22), (1.22, y(.62), 1.05), (1.24, y(.66), .55), (1.02, y(.66), .42), (.92, y(.8), .55)], .018, 6, 'goma', bend=.12)
        # ---- plataformas de chapa estriada
        for x0, x1, d0, d1_ in ((-1.42, -.86, .53, .78), (.86, 1.42, .53, .78), (-.20, .20, .56, .76)): z = 1.475 if abs(x0) > .5 else 1.49; P.box((x0, y(d0), z-.022), (x1, y(d1_), z), 'escala', .004 if d1 else 0); P.box(((x0+x1)/2-.03, y(d0+.06), z-.12), ((x0+x1)/2+.03, y(d1_), z-.02), 'escala', 0)
        for s in (1, -1): P.box((s*(W-.01), y(1.30), 1.448), (s*(W+.13), y(1.78), 1.47), 'escala', 0); P.lathe((s*(W+.02), y(1.30), 1.35), (s, 0, 0), [(.085, -.012), (.100, 0), (.085, .012), (.070, 0), (.085, -.012)], 16 if d1 else 8, 'bogie', False)
    # ---- faros dobles, placa y emblema
    for s in (1, -1):
        c, e = en(s*.765, 1.71), en(s*.53, 1.69); nn = V((0, -1, .0)); p.faro(o, c, nn, .098, .055, 'cromo', 'rojo'); p.faro(o, e, nn, .070, .045, 'cromo', 'rojo', 'optroja')
        if d2: t = np.linspace(pi/2, 3*pi/2, 7 if d1 else 4); q = [(c.x+s*.128*-cos(a), 1.71+.128*sin(a)) for a in t]+[(e.x-s*.095*-cos(a), 1.69+.095*sin(a)) for a in t[::-1]]; ym = min(c.y, e.y); P.loft([[V((x, ym+k, z)) for x, z in q] for k in (.05, -.030)], 'rojo'); P.box((s*1.10-.045, en(s*1.10, 1.72).y-.06, 1.63), (s*1.10+.045, en(s*1.10, 1.72).y+.03, 1.79), 'rojo', .008 if d1 else 0)
    p.placa(o, 'num', en(0, 1.605, .012), (1, 0, 0), (0, .10, 1), (0, -1, .10), .014, 'rojo', .02); c = en(0, 1.975); P.lathe(c, (0, -1, .10), [(.195, -.02), (.195, .02), (.185, .03), (0, .03)], 28 if d1 else 12, 'marco_g'); d2 and p.rotulo_redondo(P, 'emb', c+V((0, -.032, .003)), (1, 0, 0), (0, .10, 1), (0, -1, .10), .186)
    # ---- barandilla al pie de las lunas, limpiaparabrisas y sus motores
    p.baranda(o, FR, 0, (-1.22, 1.22), 2.615, .06, .014, 'inox', (-.7, 0, .7))
    if d2:
        for s in (1, -1):
            p.limpia(o, FR, 0, (s*.62, 3.17), (s*.70, 2.93), .40, s*-14, e=.028); q = en(s*.62, 3.18); P.box((q.x-.05, q.y-.09, 3.14), (q.x+.05, q.y+.02, 3.22), 'negro_b', 0)
            P.tube([(s*(W-.002), y(1.38), 2.59), (s*(W+.05), y(1.38), 2.59), (s*(W+.05), y(1.98), 2.59), (s*(W-.002), y(1.98), 2.59)], .013, 6 if d1 else 4, 'inox', bend=.03)
        q = en(0, 2.93, .014); P.viga(en(0, 2.70, .012), en(0, 3.16, .012), .17, .02, FR.nor(0, 2.93), 'negro_b', 0); [P.box((-.055, en(0, z).y-.05, z-.02), (.055, en(0, z).y, z+.02), 'cofre', 0) for z in (2.80, 2.97, 3.10)] if d1 else None
        [p.bocina(P, x, y(2.05), 3.66, .34, .10, dr, 'negro_b', .10) for x, dr in ((-.62, -1), (-.36, 1))]; p.antena(P, .75, y(1.75), 3.62, .26, 'cofre')
        for x in (-1.12, 1.12): P.lathe((x, y(1.62), 3.655), (1, 0, 0), [(.035, -.008), (.045, 0), (.035, .008), (.028, 0), (.035, -.008)], 10, 'techo', False) if d1 else None
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        S = p.S_(o, s); X = (s, 0, 0); g = G if s > 0 else (L-G[1], L-G[0])
        if d2: p.lamas(o, s, g[0]+.03, g[1]-.03, ZG[0]+.02, ZG[1]-.02, 104 if d1 else 40, 'lama', vertical=True, hondo=.05, vuelo=.034, ancho=.50); [P.box(S(g[0], z-.012, -.03), S(g[1], z+.012, -.008), 'marco_g', 0) for z in (2.33, 2.68)]
        for e in (0, 1):
            f = (lambda d: L-d) if e else (lambda d: d); sg = -1 if e else 1
            p.puerta(o, s, f(2.41), .50, 1.50, 3.185, None, None, .07, 'negro', True, umbral=None, sentido=-sg)
            if d2:
                for d in PU: P.tube([S(f(d), 2.80, -.002), S(f(d), 2.79, .075), S(f(d), 1.24, .075), S(f(d), 1.23, -.002)], .015, 7 if d1 else 4, 'inox', bend=.04)
                a, c = sorted((f(2.18), f(2.60))); P.box(S(a, 1.60, 0), S(c, 1.625, .012), 'inox', 0); a, c = sorted((f(2.04), f(2.76))); P.box(S(a, ZV-.012, -.005), S(c, ZV+.016, .05), 'caja', .004 if d1 else 0)
                a, c = sorted((Y(f(2.08)), Y(f(2.62)))); [P.box((s*1.30, k-.015, .46), (s*1.36, k+.015, 1.16), 'escala', 0) for k in (a, c)]; [P.box((s*1.18, a, z), (s*1.37, c, z+.025), 'escala', 0) for z in (.47, .84)]
            [P.lathe(S(f(d), 1.33, .012), X, [(.070, -.010), (.083, 0), (.070, .010), (.057, 0), (.070, -.010)], 14 if d1 else 7, 'bogie', False) for d in (6.15,)] if d2 else None
        r = lambda k, d, z: p.r_lado(o, s, k, d if s > 0 else L-d, z); r('sncf', 5.25, 1.62); r('esc', 9.3, 1.56); r('numl', 11.9, 1.60)
        if d2: r('tara', 13.6, 1.45); p.placa(o, 'placa', V((s*(W+.001), Y(4.05 if s > 0 else L-4.05), 1.32)), (0, s, 0), (0, 0, 1), X, .008, 'cofre', .004)
        # ---- canal del techo, depositos y soportes de la caja sobre los bogies
        if d2: [P.prism([(s*1.476, 3.405), (s*1.331, 3.545), (s*1.30, 3.52), (s*1.445, 3.38)] if s > 0 else [(s*1.476, 3.405), (s*1.445, 3.38), (s*1.30, 3.52), (s*1.331, 3.545)], 'y', *sorted((Y(a), Y(c))), 'negro_b', 0) for a, c in ((2.92, 4.90), (L-4.90, L-2.92))]
        p.deposito(P, (s*1.12, Y(7.12), .80), (s*1.12, Y(10.36), .80), .225, 'tanque', 20)
        for q in (L/2-PIV/2, L/2+PIV/2):
            for e in (-1, 1): k = Y(q+e*.62); P.loft([[(s*x, k+a, z) for x, a in ((1.02, -g_), (1.36, -g_), (1.36, g_), (1.02, g_))] for z, g_ in ((ZB+.01, .30), (1.06, .22), (.78, .16))], 'cofre'); P.box((s*1.0, k-.18, .755), (s*1.385, k+.18, .785), 'cofre', 0)
        if d2: P.prism([(Y(6.35), ZB), (Y(6.75), ZB), (Y(6.70), .88), (Y(6.45), .98)], 'x', *b.par(s*1.05, s*1.36), 'cofre', .01 if d1 else 0); P.prism([(Y(10.75), ZB), (Y(11.10), ZB), (Y(11.05), .98), (Y(10.80), .88)], 'x', *b.par(s*1.05, s*1.36), 'cofre', 0)
    P.box((-1.40, Y(1.35), 1.09), (1.40, Y(L-1.35), 1.165), 'bajos', 0); P.box((-.88, Y(7.0), .36), (.88, Y(10.5), 1.10), 'bajos', .02 if d1 else 0)
def equipo(o):
    """techo: caja de ventilacion, disyuntor, aisladores y lineas"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; zt = 3.685
    a, c, w, w1, z1 = 6.44, 10.50, .86, .74, 4.17; P.loft([[(x*k, Y(d), z) for x, d in ((-1, a+q), (1, a+q), (1, c-r_), (-1, c-r_))] for k, z, q, r_ in ((w, zt-.03, 0, 0), (w1, z1, .30, .22))], 'techo')
    if d2:
        for s in (1, -1):
            f = lambda d, k, e: V((s*(w+(w1-w)*k+e), Y(d), zt-.03+(z1-zt+.03)*k))
            for j in range(4): d0, d1_ = 6.88+j*.86, 6.88+j*.86+.80; m.lamina(P, [f(d0, .08, .004), f(d1_, .08, .004), f(d1_, .94, .004), f(d0, .94, .004)], 'reja_o', (s, 0, .2)); [m.lamina(P, [f(d0+.02, k, .022), f(d1_-.02, k, .022), f(d1_-.02, k+.075, .006), f(d0+.02, k+.075, .006)], 'lama', (s, 0, .6)) for k in np.arange(.10, .88, .098 if d1 else .19)]
        P.box((-.60, Y(6.95), z1-.002), (.60, Y(10.1), z1+.02), 'negro_b', 0)
    p.disyuntor(P, .35, Y(11.18), zt, 'cofre', 'panto')
    if d2:
        for x, d in ((-.40, 10.95), (-.40, 11.55), (-.05, 11.85), (-.62, 14.75), (.62, 14.75)): p.aislador(P, x, Y(d), zt, .30 if d < 14 else .20, .10, 4)
        p.cable(P, [(-.40, Y(10.95), 4.0), (-.40, Y(11.55), 4.0), (-.05, Y(11.85), 4.0), (.0, Y(12.4), 4.06)], .018, 'cobre'); p.cable(P, [(.35, Y(11.55), 4.12), (.12, Y(11.75), 4.08), (-.05, Y(11.85), 4.0)], .016, 'cobre'); P.cyl((-.62, Y(14.75), 3.90), (.62, Y(14.75), 3.90), .018, 8, 'cobre')
        for s in (1, -1): P.lathe((s*.55, Y(3.9), 3.66), (0, 0, 1), [(.16, 0), (.18, .05), (.14, .09), (0, .10)], 14, 'techo')
        for d in (4.6, 6.0, 15.9): [P.tube([(s*1.0, Y(d-.05), 3.62), (s*1.0, Y(d-.05), 3.70), (s*1.0, Y(d+.05), 3.70), (s*1.0, Y(d+.05), 3.62)], .010, 5, 'techo', bend=.03) for s in (1, -1)] if d1 else None
def bogie(P):
    """bogie de dos ejes: cajas de grasa entre dos muelles, apoyadas en su balancin, y muelles de goma y chapa que llevan la caja"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; r = RR; par = b.par
    q = [(-1.98, .90), (-1.80, 1.02), (-.86, 1.02), (-.74, .74), (-.60, .50), (.60, .50), (.74, .74), (.86, 1.02), (1.80, 1.02), (1.98, .90)]; A = [(-1.98, .84), (-1.02, .84), (-.92, .60), (-.78, .24), (.78, .24), (.92, .60), (1.02, .84), (1.98, .84)]
    for s in (1, -1):
        X = (s, 0, 0); g = par(s*.93, s*1.06)
        for a in ([(-1.98, .84), (-.94, .84), (-.94, 1.02), (-1.80, 1.02), (-1.98, .92)], [(1.98, .84), (1.98, .92), (1.80, 1.02), (.94, 1.02), (.94, .84)], [(-.95, 1.0), (-.95, .66), (-.80, .24), (.80, .24), (.95, .66), (.95, 1.0), (.80, 1.02), (-.80, 1.02)]): P.prism(a, 'x', *g, 'bogie', bv)
        for y in (-EMP, EMP):
            P.prism([(y-.52, .255), (y+.52, .255), (y+.52, .315), (y+.25, .40), (y-.25, .40), (y-.52, .315)], 'x', *par(s*1.00, s*1.16), 'bogie', bv); P.box((s*1.0, y-.15, .36), (s*1.15, y+.15, r), 'bogie', bv); b.caja_grasa(P, s, y, r, 1.0, .20, .175, 'bogie', 'cofre', ancho=.18, pernos=8)
            if d2: [(b.muelle(P, s*1.08, y+e*.335, .325, .84, .095, .024, 5, 'bogie', platos=False), P.box((s*.98, y+e*.335-.11, .83), (s*1.18, y+e*.335+.11, .86), 'bogie', 0)) for e in (1, -1)]
            e = 1 if y > 0 else -1
            if d2: b.amortiguador(P, (s*1.12, y+e*.60, .98), (s*1.12, y+e*.50, .30), .040, 'bogie'); P.box((s*1.06, y-e*.62-.05, .42), (s*1.17, y-e*.62+.12, .54), 'cofre', bv); b.tuberia(P, [(s*1.16, y+.10, .74), (s*1.24, y+.34, .92), (s*1.20, y+.55, .80), (s*1.06, y+.62, .98)], .012, 'goma', .1)
        for e in (-1, 1):          # apoyo de la caja: asiento abajo y paquete de goma y chapa
            k = e*.62; P.loft([[(s*x, k+a, z) for x, a in ((.98, -g_), (1.36, -g_), (1.36, g_), (.98, g_))] for z, g_ in ((.24, .12), (.34, .17), (.46, .17))], 'bogie'); P.box((s*1.0, k-.19, .455), (s*1.385, k+.19, .485), 'cofre', 0)
            if d1: [P.box((s*1.05, k-.115, .49+j*.044), (s*1.33, k+.115, .515+j*.044), 'bajos', 0) for j in range(6)]
            else: P.box((s*1.05, k-.11, .485), (s*1.33, k+.11, .755), 'bajos', 0)
        if d2: P.prism([(-.26, .50), (.26, .50), (.26, .76), (-.26, .76)], 'x', *par(s*1.05, s*1.20), 'cofre', bv); P.prism([(-.26, .50), (.0, .44), (.26, .50)], 'x', *par(s*1.05, s*1.20), 'cofre', 0); P.cyl((s*1.10, -.36, .92), (s*1.10, .26, .92), .065, 12, 'bogie'); b.arenero(P, s, -2.48, -2.10, .48, .88, 1.0, 1.30, 'bajos', -2.12, corte=.3)
    b.traviesas(P, (-1.92, 1.92), .80, .98, .95, .07); b.traviesas(P, (0,), .42, .92, .95, .20); P.cyl((0, 0, .6), (0, 0, 1.10), .28, 18, 'hierro'); b.zapatas(P, (-EMP, EMP), r); P.box((-.60, -.75, .34), (.60, .75, .90), 'cofre', bv); b.motores(P, (-EMP, EMP), r, (1, -1), .34)
PANT = pt.Brazo(l1=1.72, l2=2.02, yh=.30, za=.40, w0=.46, w2=.36, col='panto', ais=.22, plegado=4, base=(-.60, .95), rais=.10)
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo(o)
E = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('SNCF_BB15000', 'modelos/locomotoras/sncf_bb15000', AQUI+'/salida', H, L, W, ZT, BO, dibuja, pantos=[NS(tipo=PANT, d=13.55, z=3.685, giro=True, alzado=True)], ze=1.02, W_cornisa=W+.026, ancho_total=3.22)
DATOS = dict(id='sncf_bb15000', nombre='SNCF BB 15000', tipo='electrica', potencia_kw=4400, esfuerzo_arranque_kn=295, velocidad_max_kmh=160, masa_t=90, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=1900000, alquiler_mensual=28500, mantenimiento_km=2.5, notas='Locomotora francesa de la familia «nez cassé», la del morro quebrado que dibujó Paul Arzens: 65 unidades de 1971 a 1978 para los rápidos de París a Estrasburgo. El modelo es la BB 15001, con los colores TEE. Publicado: 17,48 m, 90 t, 4 400 kW, 295 kN, ruedas de 1 250 mm y 160 km/h en servicio. Lleva un solo pantógrafo, como la real. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/sncf_bb15000', DATOS, VISTAS, 200)
