"""VL80S (ВЛ80С) de los ferrocarriles rusos, la 206: datos, textura y piezas propias de una seccion. La locomotora son dos secciones iguales, la segunda girada. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina hacia -Y. Distancias d desde el eje de enganche delantero. Medidas de tres fotos de la misma locomotora ajustadas a la vez (error medio de 2,4 px), con el largo y el ancho publicados."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas, sello
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, EMP, W, D, RR = 16.420, 7.500, 1.500, 1.550, 2.58, .625
E1 = L/2; FIN = 15.74                                                    # los bogies van centrados en la seccion
VERDE, VERDE2, ROJO, ROSA, PLATA, BLANCO, NEG = '#128058', '#138a60', '#b8242f', '#cf4a55', '#a9aeb3', '#e4e6e2', '#17181a'
ZB, ZC, ZE, ZT = .915, 1.836, 3.755, 4.340                               # bajo de la caja, linea del faldon, borde del techo y cumbrera
TE = [(1.562, 3.760), (1.558, 3.87), (1.515, 3.97), (1.40, 4.065), (1.20, 4.145), (.90, 4.225), (.55, 4.290), (0, ZT)]
K = [(W, ZB), (W, ZE), *TE]
# ================= FRENTE =================
AL, DE = [ZB-.5, 1.834, 1.842, 2.74, 2.82, 2.90, 2.955, 3.70, 3.77, 3.835, 3.90, 3.96, 4.05, 4.15, 4.25, 4.315, 4.34], [.500, .500, .545, .545, .565, .620, .668, .855, .866, .872, .890, .925, .995, 1.16, 1.44, 1.78, 2.15]
CO, CV = [ZC, ZC+.02, 2.75, 2.95, 3.7, 4.0, 4.34], [.092, .098, .098, .135, .150, .13, .05]
def fondo(x, z): return np.interp(z, AL, DE)+np.interp(z, CO, CV)*np.asarray(x, float)**2
VID = m.arco([(.7, 3.000), (1.233, 3.000), (1.217, 3.632), (.111, 3.632), (.124, 3.000), (.7, 3.000)], [0, .03, .03, .03, .03, 0], 3)[:-1]
ld = lambda q: [('l', *v) for v in q]
LAT1 = ld(m.arco([(1.2, 2.985), (1.415, 2.985), (1.415, 3.60), (1.095, 3.60), (.955, 2.985), (1.2, 2.985)], [0, .03, .05, .07, .06, 0], 4)[:-1])
LAT2 = ld(m.arco([(1.8, 2.985), (2.075, 2.985), (2.075, 3.60), (1.475, 3.60), (1.475, 2.985), (1.8, 2.985)], [0, .05, .07, .03, .03, 0], 4)[:-1])
SN, SF = sello('12561064', .165, 'Sans-Regular', .72), sello('051005', .075, 'Sans-Regular', .8)
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1).astype(np.float32)
def pinta(X, D_, Z, A):
    r = m.rgb; ax = np.abs(X); c = np.broadcast_to(r(VERDE), X.shape+(3,)).copy(); c = m.mix(c, r(VERDE2), aa(D_-.75, 40)); re = lambda d: 1-aa(D_-d)
    c = m.mix(c, r(ROSA), aa(Z-2.738)*aa(2.838-Z)*re(1.00)); c = m.mix(c, r(ROJO), aa(Z-ZC-.004)*aa(2.101-Z)*re(1.00)); c = m.mix(c, r(ROJO), aa(Z-1.247)*aa(1.445-Z)*re(1.055)); c = m.mix(c, r('#0c5c3f'), aa(Z-ZC+.010)*aa(ZC+.006-Z)*.8)
    c = m.mix(c, r(BLANCO), aa(Z-3.772)*aa(3.835-Z)*aa(1.35-D_, 8)); c = m.mix(c, r(PLATA), aa(Z-3.835)); c = m.mix(c, r(PLATA), aa(Z-3.772)*(1-aa(1.35-D_, 8)))
    u = np.where(X > 0, D_, -D_); q = lambda f, d, z: f(u-np.where(X > 0, d, -d), Z-z)*(D_ > 1.05); c = m.mix(c, r('#e6e8e2'), q(SN, 1.94, 2.093)); c = m.mix(c, r('#b9d2c5'), q(SF, 2.16, 2.55))
    mz = np.clip(1-np.abs(Z-2.93)/.05, 0, 1)*.10*(D_ < 1.1); c = c*(1-mz[..., None]); return c.astype(np.float32), np.where(Z > 3.772, .5, .38).astype(np.float32), None
def radio(x, z): return (.10, .13) if z < 2.80 else (.13, .42) if z < 3.77 else (.13, .40) if z < 4.1 else (.10, .15)
FR = m.Frente(K, D, fondo, radio=radio, regiones=dict(luna=VID, lat1=LAT1, lat2=LAT2), aristas=[[(0, 1.834), (1.44, 1.834), ('l', 1.2, 1.834), ('l', D, 1.834)], [(0, 1.844), (1.44, 1.844), ('l', 1.2, 1.844), ('l', D, 1.844)], [(0, 3.772), (1.38, 3.772)], [(0, 3.835), (1.38, 3.835)]], guia=[[(0, z), (1.36, z), ('l', 1.2, z), ('l', D, z)] for z in (1.247, 1.445, 2.101, 2.738, 2.79, 2.838, 2.90, 2.955)]+[[(0, z), (1.2, z)] for z in (3.89, 3.95, 4.0, 4.05, 4.10, 4.15, 4.20, 4.25)], pintura=pinta, relieve=[], zc=2.9, paso=.12)
# ================= TEXTURA =================
NR = (1.974, 2.220, 2.469, 2.709, 2.945, 3.182, 3.424, 3.668)            # nervios del costado, de abajo arriba
OJO = ((3.765, 9.448, 12.769, 15.292), (9.456, 12.757)); PER = ((4.250, 6.680), (9.985, 12.385))      # ventanas redondas y persianas
def lado(A, i):
    A.rect(D-.1, FIN+.1, ZB-.1, ZE+.1, VERDE2, r=.38); A.linea([(D, ZC), (FIN, ZC)], 2, .5); A.linea([(D, ZC-.012), (FIN, ZC-.012)], 1, -.5)
    for d in (5.0, 7.6, 10.2, 12.8): A.linea([(d, ZB), (d, ZC)], 1, -.35)
    A.linea([(3.42, 2.78), (FIN, 2.78)], 1, -.4)
    if not i: A.rect(2.17, 2.66, 2.86, 3.32, '#e8ebea'); A.rect(2.21, 2.62, 2.98, 3.28, '#1d56a8'); A.rect(2.28, 2.60, 3.09, 3.15, '#e6d43c'); A.rect(2.25, 2.58, 3.02, 3.07, '#e8ebea')
    A.rect(8.17, 8.36, 1.55, 1.75, '#c9cbbf') if i else None
    for a, c in PER: A.chorro(a+.2, a+1.0, 3.20 if not i else 2.66, .9, .13); A.chorro(a+1.4, a+2.2, 3.20 if not i else 2.66, .9, .13)
    for d in np.arange(3.7, FIN, .95): A.chorro(d-.1, d+.1, 1.95, .5, .08)
def techo(A):
    A.rect(D, FIN, -1.45, 0, '#8d9194'); A.rect(D, 4.6, -.9, 0, '#7b7d7e')
    for d in (4.17, 6.86, 9.90, 12.60): A.linea([(d, 0), (d, -2.2)], 2, -.7)
def matricula(im, D_, e):
    w, hh = im.size; D_.rectangle((2, 2, w-3, hh-3), outline=(20, 66, 122), width=max(3, hh//26)); q = lambda t, x, y, k, a: h.texto(im, w*x, hh*y, t, hh*k, '#eef0ec', an=a, b='Sans-Bold', centro=True)
    q('ВЛ80', .252, .795, .80, .90); q('206', .775, .795, .80, 1.0); q('С', .528, .47, .36, .8); D_.rectangle((w*.495, hh*.56, w*.56, hh*.62), fill=(238, 240, 236))
ROT = {'numero': (1.38, .275, '#1c6bb4', 330, matricula)}
H = h.Hoja('T_RZD_VL80', AQUI+'/salida', L, (.88, 3.80), dict(caja=(VERDE2, .38, .05), verde_f=(VERDE, .38, .05), rojo_c=(ROJO, .38, 0), rosa=(ROSA, .38, 0), plata=(PLATA, .5, .2), gris_t=('#8f969b', .55, .2), gris_o=('#6f7578', .6, .2), blanco_f=(BLANCO, .45, 0), techo=(PLATA, .5, .2), malla=('#38322d', .85, .1), negro_b=(NEG, .7, .05), bogie=('#3a3733', .75, .1), bajos=('#2b2927', .8, .1), cofre=('#5a5650', .7, .1), junta=('#1b1d1e', .6, 0), inox=('#b4b9ba', .3, .8), rojo_f=('#b32028', .4, 0), azul_f=('#1f6fc0', .4, 0), amar_f=('#e2c625', .4, 0), estrella=('#c22a35', .35, .1), panto=('#6d2a26', .55, .2), interior=('#8fa88f', .7, 0), dep=('#a3a8a8', .5, .2), enganche=('#34302c', .75, .3), oxido=('#6e4a3a', .8, .1), crema_f=('#d9d6c4', .5, 0), vid_c=('#5f6d70', .22, .2), bombona=('#2f7a68', .4, .1), aislador=('#c9c4b6', .3, 0)), 'caja', lado, techo, semitecho=2.05, c_techo='techo', frentes=dict(cara=(FR, 280)), rotulos=ROT, mugre=1.0, mugre_techo=1.2)
m.preparar(H)
CAJA = m.Cuerpo(K, D, FIN, ZE, [(D, ZB), (FIN, ZB)], [[ventana(d-.215, d+.215, 2.990, 3.440, .214, clase='ciega', marco='caja', ancho=.035, alto=.018, hondo=.018) for d in OJO[i]] for i in (0, 1)], tapas=(False, 'caja'))
# ================= CAJA =================
de = lambda x, z=2.: float(fondo(x, z))
def ojo(o, s, c, n):
    """faro doble: placa en gota con el foco grande hacia dentro y el piloto rojo hacia fuera, bajo su visera"""
    P = o.P; d1, d2 = o.d1, o.d2; x0, x1, r0, r1, z = .897, 1.151, .148, .098, 2.398; k = .072; w = lambda x, zz, e=0.: V((s*x, o.Y(de(1.0)-.02)-e+(x-1.0)*.13, zz))
    a = math.acos((r0-r1)/(x1-x0)); g = [(x0+r0*cos(t), z+r0*sin(t)) for t in np.linspace(a, 2*pi-a, 14 if d1 else 7)]+[(x1+r1*cos(t), z+r1*sin(t)) for t in np.linspace(-a, a, 8 if d1 else 4)]
    P.loft([[w(x, zz, -.10) for x, zz in g], [w(x, zz, k) for x, zz in g]], 'crema_f'); p.faro(o, w(x0, z, k-.004), (0, -1, 0), .108, .0, 'crema_f', None, '$faro'); p.faro(o, w(x1, z, k-.004), (0, -1, 0), .058, .0, 'crema_f', None, 'optroja')
    if not d2: return
    R0, R1 = r0+.030, r1+.040; v = [(x0+R0*cos(t), z+R0*sin(t)) for t in np.linspace(pi*1.02, a, 11 if d1 else 6)]+[(x1+R1*cos(t), z+R1*sin(t)) for t in np.linspace(a, -.25, 6 if d1 else 3)]; ln = np.linspace(0, 1, len(v)); vu = lambda t: .10+.12*sin(pi*min(1, max(0, t*1.05)))
    for (p0, t0), (p1, t1) in zip(zip(v, ln), zip(v[1:], ln[1:])):
        q = [w(*p0, -.10), w(*p1, -.10), w(*p1, vu(t1)), w(*p0, vu(t0))]; c = V((s*((p0[0]+p1[0])/2-(x0+x1)/2), 0, (p0[1]+p1[1])/2-z)); m.lamina(P, q, 'verde_f', c); m.lamina(P, [e-c.normalized()*.006 for e in q], 'verde_f', -c)
def morro(o, i):
    if i: return
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; B = V((0, -o.E1, 0)); en = lambda x, z, k=0.: FR.en(x, z, k)+B; S = lambda s, d, z, k=0.: FR.ed(s, d, z, k)+B
    mc = dict(marco='verde_f', ancho=.055, hondo=.012, alto=.016); ml = dict(marco='junta', ancho=.018, hondo=.012, alto=.008); m.pon_frente(o, FR, dict(luna=mc, lat1=ml, lat2=ml), 'cara', 0, 2.9); m.cabina(o, .98, 2.50, 1.90, w=1.44, zc=3.72, dt=.05, kt=.93)
    p.cinta(o, FR, 0, [(-1, D), (-1, 2.0), (-1, 1.65), (-1, 1.42), -1.36, -1.25, -1.0, -.6, 0, .6, 1.0, 1.25, 1.36, (1, 1.42), (1, 1.65), (1, 2.0), (1, D)], lambda x: 3.752 if isinstance(x, tuple) and x[1] > 2.3 else 3.768, lambda x: 3.795 if isinstance(x, tuple) and x[1] > 2.3 else 3.826, .046, 'blanco_f'); p.cinta(o, FR, 0, [-1.44, -1.1, -.6, 0, .6, 1.1, 1.44], 1.826, 1.840, .030, 'verde_f')
    # ---- faro alto, en su tubo que se funde con el techo
    c = V((0, y(.855), 4.184)); n = V((0, -1, 0)); P.lathe(c, n, [(.232, -1.15), (.236, -.75), (.240, -.35), (.243, 0), (.236, .012), (.205, .012), (.200, -.02)] if d2 else [(.232, -1.0), (.243, 0), (.2, .0)], 28 if d1 else 14, 'plata', False); P.lathe(c, n, [(.249, -.03), (.252, .014), (.205, .018), (.203, -.01)], 28 if d1 else 14, 'blanco_f', False) if d2 else None; p.faro(o, c+n*-.01, n, .20, 0, 'blanco_f', None, '$faro')
    # ---- estrella, pasamanos, estribos y placa
    c = en(0, 2.413, .004); est = [V((r*sin(pi*k/5), 0, r*cos(pi*k/5))) for k, r in ((k, .248 if k % 2 == 0 else .098) for k in range(10))]
    for k in range(10): a, e = c+est[k], c+est[(k+1) % 10]; m.lamina(P, [a, e, c+V((0, -.055, 0))], 'estrella', V((0, -1, 0))+(est[k]+est[(k+1) % 10])*2)
    p.r_frente(o, FR, 'numero', 0, 1.490, 0, .022)
    if d2:
        q = m.rr((-.69, 1.352), (.69, 1.628), .02, 1); m.marco(P, q, lambda u, v, k=0.: en(u, v, k), -.004, .012, 0, .026, 'azul_f'); [P.box(en(x, 1.62, 0)+V((-.012, 0, 0)), en(x, 1.80, .018)+V((.012, 0, 0)), 'verde_f', 0) for x in (-.56, 0, .55)]
        for s in (1, -1): p.baranda(o, FR, 0, (s*.31, s*1.26), 2.652, .055, .013, 'verde_f', ()); P.tube([en(s*.31, 2.652, .055), en(s*.42, 2.60, 0)], .012, 5, 'verde_f'); P.tube([en(s*1.26, 2.652, .055), en(s*1.16, 2.60, 0)], .012, 5, 'verde_f')
        for x0, x1, z in ((1.00, 1.41, 1.730), (.69, 1.10, 1.193), (-1.07, -.73, 1.494)):
            xm = (x0+x1)/2; P.viga(en(x0, z, .05), en(x1, z, .05), .10, .024, (0, 0, 1), 'blanco_f', .004 if d1 else 0); P.tube([en(x0+.02, z-.01, .09), en(x0+.05, z-.13, .0)], .010, 5, 'verde_f'); P.tube([en(x1-.02, z-.01, .09), en(x1-.05, z-.13, .0)], .010, 5, 'verde_f')
        # tomas de mando multiple
        P.box(en(.53, 2.0, -.02), en(1.33, 2.185, .02)+V((0, -.02, 0)), 'verde_f', .006 if d1 else 0)
        for x, cl in ((.645, 'azul_f'), (.914, 'amar_f'), (1.180, 'rojo_f')): e = en(x, 2.105, .02); P.box(e+V((-.03, -.03, .07)), e+V((.13, .02, .115)), 'verde_f', 0); P.lathe(e, (0, -1, 0), [(.075, 0), (.080, .07), (.096, .075), (.096, .095), (.06, .115), (0, .12)], 18 if d1 else 9, cl)
        P.tube([en(.0, 3.52, 0), en(.0, 3.52, .05), en(0, 3.10, .05), en(0, 3.10, 0)], .012, 6 if d1 else 4, 'verde_f', bend=.03)
        for x, a, q, g in ((.50, (.50, 3.73), (.33, 3.66), 74), (-.62, (-.62, 3.73), (-.40, 3.52), -48)): p.limpia(o, FR, 0, a, q, .42, g, 'junta', .034)
        for x in (.48, -.52): P.lathe(en(x+.03, 3.712, -.02), (0, -1, -.25), [(.040, 0), (.045, .06), (.045, .10), (.036, .10), (.03, .02)], 12 if d1 else 7, 'verde_f', False)
        P.tube([en(-1.24, 1.03, .02), en(-1.24, .90, .09), en(-.55, .66, .16), en(-.34, .74, .22)], .013, 6 if d1 else 4, 'bajos'); P.box(en(-1.27, .93, 0), en(-1.21, 1.08, .06), 'bajos', 0); P.tube([en(-1.24, .90, .09), en(-1.29, .60, .10)], .017, 6, 'rojo_f')
    for s in (1, -1):
        ojo(o, s, 0, 0)
        if not d2: continue
        # ---- costado de la cabina: nervios, luna corrediza con su deflector
        for z in NR[:3]: P.loft([[S(s, d, z-.026, -.003), S(s, d, z-.009, .018), S(s, d, z+.009, .018), S(s, d, z+.026, -.003)] for d in (1.02, 1.5, D-.005)], 'caja'); P.loft([[V((s*(W+k), y(d), z+e)) for e, k in ((-.026, -.003), (-.009, .018), (.009, .018), (.026, -.003))] for d in (D-.005, 2.72)], 'caja')
        P.tube([S(s, 1.445, 2.90, .03), S(s, 1.445, 3.74, .03)], .013, 6 if d1 else 4, 'verde_f'); a = S(s, 1.445, 2.96, .035); e = S(s, 1.445, 3.64, .035); u = V((s*.20, .20, 0)); m.lamina(P, [a, a+u, e+u, e], 'verde_f', (s, -1, 0)); m.lamina(P, [a+V((0, .008, 0)), a+u+V((0, .008, 0)), e+u+V((0, .008, 0)), e+V((0, .008, 0))], 'verde_f', (-s, 1, 0)); P.box(S(s, 1.40, 2.90, 0), S(s, 1.60, 2.935, .06), 'bajos', 0)
        q = [S(s, d, z, .006) for d, z in ((2.25, 3.42), (2.55, 3.46), (2.52, 3.36), (2.40, 3.32), (2.27, 3.33))]; m.lamina(P, [S(s, 2.40+.15*sin(t), 3.46+.09*cos(t), .012) for t in np.linspace(0, 2*pi, 5, endpoint=False)], 'verde_f' if s > 0 else 'rojo_f', (s, 0, 0))
def pechera(o):
    """faldon de abajo: chapa curva con ocho ranuras que se cierra hacia los bogies, quitapiedras y enganche"""
    P, y = o.P, o.Y; d1, d2 = o.d1, o.d2; Zs = (.920, .640, .345); dc, xw, xb, db = (.590, .655, .725), (1.43, 1.24, 1.02), (1.50, 1.36, 1.18), (1.78, 1.42, 1.02); j = lambda k, a: float(np.interp(-k, [-z for z in Zs], a)); f = lambda x, z: j(z, dc)+.11*x*x
    fila = lambda z: [(s*x, d) for s, q in ((-1, 1), (1, -1)) for x, d in [(j(z, xb), j(z, db)), (j(z, xw)+.045, f(j(z, xw), z)+.13), (j(z, xw), f(j(z, xw), z)+.02), (j(z, xw)*.62, f(j(z, xw)*.62, z)), (0.001, f(0, z))][::q]]
    N = [[V((x, y(d), z)) for x, d in fila(z)] for z in ((.920, .78, .640, .49, .345) if d2 else (.920, .345))]
    for a, c in zip(N, N[1:]):
        for u, v, w, t in zip(a, a[1:], c[1:], c):
            if (u-v).length < .01: continue
            n = V(((u.x+v.x), (u.y+v.y)/2-y(1.6), -.3)); n.normalize(); [m.lamina(P, q, 'verde_f', n) for q in ((t, w, v), (t, v, u))]; d2 and [m.lamina(P, [e-n*.04 for e in q], 'bajos', -n) for q in ((t, w, v), (t, v, u))]
    for s in (1, -1):
        for x in (.105, .335, .565, .800):
            q = m.rr((x-.075, .412), (x+.075, .862), .074, 4 if d1 else 2) if d2 else [(x-.07, .42), (x+.07, .42), (x+.07, .85), (x-.07, .85)]; m.lamina(P, [V((s*a, y(f(a, z)+.0)-.006, z)) for a, z in q], 'negro_b', (0, -1, 0))
        if d2: m.lamina(P, [V((s*(1.075+.075*cos(t)), y(f(1.075+.075*cos(t), .585)+.02)-.012, .585+.085*sin(t))) for t in np.linspace(0, 2*pi, 14, endpoint=False)], 'negro_b', (s*.3, -1, 0)); P.box((s*.88, y(f(1, .5)), .30), (s*.96, y(1.5), .40), 'bajos', 0)
    q = [V((x, y(.70+.09*x*x), z)) for x, z in ((-.77, .170), (.79, .170), (.88, .375), (-.86, .375))]; m.lamina(P, q, 'negro_b', (0, -1, 0)); d2 and (m.lamina(P, [e+V((0, .012, 0)) for e in q], 'negro_b', (0, 1, 0)), P.box((.18, y(.72), .19), (.52, y(.67), .27), 'bajos', 0), P.box((-.86, y(.86), .355), (.88, y(.70), .380), 'negro_b', 0))
    P.box((-.30, y(.62), .905), (.30, y(.44), 1.305), 'negro_b', .012 if d1 else 0); P.box((-.45, y(1.9), .80), (.45, y(.62), 1.25), 'bajos', 0); p.sa3(P, y(.50), y(0), 1.055, 'enganche', .62, .55)
    for s in (1, -1) if d2 else (): P.cyl((s*.36, y(.60), .84), (s*.36, y(.42), .82), .032, 9, 'rojo_f' if s > 0 else 'cofre'); P.tube([(s*.36, y(.44), .82), (s*.36, y(.36), .74), (s*.24, y(.38), .42), (s*.32, y(.50), .30), (s*.44, y(.56), .33)], .028, 8 if d1 else 5, 'goma', bend=.12); P.cyl((s*.44, y(.55), .33), (s*.50, y(.57), .31), .034, 8, 'rojo_f' if s > 0 else 'cofre')
def persianas(o, s, a, c):
    """modulo de tomas de aire: rejillas en el costado y, encima, otras dos inclinadas que se meten en el techo"""
    P = o.P; d1, d2 = o.d1, o.d2; S = p.S_(o, s); X = (s, 0, 0); md, g = (a+c)/2, .115; z0, z1 = (3.245 if s > 0 else 2.685), 3.755; N = V((s*.947, 0, .322)); q = lambda d, t, k=0.: V((s*(1.556-.172*t), o.Y(d), 3.872+.505*t))+N*k
    P.loft([[q(d, -.03, -.03), q(d, 0, .010), q(d, 1.02, .010), V((s*1.20, o.Y(d), 4.392)), V((s*1.10, o.Y(d), 4.20))] for d in (a-.085, c+.175)], 'gris_t')
    for d, e in ((a-.085, -1), (c+.175, 1)): [m.lamina(P, [V((s*x, o.Y(d+e*.004), z)) for x, z in v], 'gris_t', (0, e, 0)) for v in (((1.555, 3.86), (1.384, 4.386), (1.36, 4.03), (1.50, 3.94)), ((1.384, 4.386), (1.17, 4.393), (1.17, 4.12), (1.36, 4.03)))]
    for d in (a-.085, c+.175): P.box(S(d-.022, 2.98 if s > 0 else 2.55, -.004), S(d+.022, 3.88, .034), 'caja', 0)
    if d2: P.box(S(a-.06, 3.765, 0), S(c+.15, 3.872, .024), 'caja', 0)
    for d0, d3 in ((a, md-g), (md+g, c)):
        v = [(d0, z0), (d3, z0), (d3, z1), (d0, z1)]; m.lamina(P, [S(d, z, .010) for d, z in v], 'malla', X); m.lamina(P, [q(d, t, .016) for d, t in ((d0, .06), (d3, .06), (d3, .95), (d0, .95))], 'malla', N)
        if not d2: continue
        m.marco(P, m.rr((d0, z0), (d3, z1), .004, 1), S, -.030, .030, -.004, .028, 'caja'); m.marco(P, [(d0, .06), (d3, .06), (d3, .95), (d0, .95)], lambda u, t, k=0.: q(u, t, k), -.02, .035, .006, .032, 'gris_t')
        if s < 0: P.box(S(d0-.02, 3.170, 0), S(d3+.02, 3.272, .026), 'caja', 0)
        if d1: [P.box(S(d0+.03, z, .008), S(d3-.03, z+.009, .016), 'cofre', 0) for z in np.linspace(z0+.05, z1-.05, 7 if s > 0 else 13)]
    if d2: P.lathe(q(md, .30, -.05), N, [(.13, 0), (.13, .07), (0, .072)], 12 if d1 else 7, 'gris_t')
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for i, s in enumerate((1, -1)):
        S = p.S_(o, s); X = (s, 0, 0)
        for a, c in PER: persianas(o, s, a, c)
        if d2:
            q0 = 3.50; tr = [(NR[k], q0, FIN) for k in range(3 if i else 4)]+([(NR[3], q0, 4.12), (NR[3], 6.91, 9.80), (NR[3], 12.61, FIN)]+[(NR[k], q0, 4.12) for k in (4, 5, 6, 7)]+[(NR[k], 6.91, 9.12) for k in (4, 5, 6)]+[(NR[7], 6.91, 9.75)]+[(NR[k], 13.14, FIN) for k in (4, 5, 6)] if i else [(NR[4], 4.25, 9.10), (NR[4], 9.91, 12.34)]+[(NR[k], 6.91, 9.10) for k in (5, 6)]+[(NR[k], 13.20, 14.87) for k in (4, 5, 6)]+[(NR[7], 6.91, 9.70), (NR[7], 12.70, FIN), (NR[7], 3.53, 4.03)])
            for z, a, c in tr: P.loft([[S(d, z-.026, -.003), S(d, z-.009, .018), S(d, z+.009, .018), S(d, z+.026, -.003)] for d in (a, c)], 'caja')
        # ---- puerta, pasamanos y peldano hundido
        p.puerta(o, s, 3.11, .56, 1.876, 3.585, None, None, .10, 'junta', False, umbral=None)
        if d2:
            P.cyl(S(3.30, 2.92, 0), S(3.30, 2.92, .05), .018, 8, 'junta'); P.box(S(3.18, 2.905, .04), S(3.32, 2.935, .058), 'junta', 0)
            for d in (2.735, 3.450): P.tube([S(d, 3.30, 0), S(d, 3.24, .070), S(d, 1.50, .070), S(d, 1.38, .0)], .018, 8 if d1 else 4, 'junta', bend=.05)
            m.lamina(P, [S(d, z, .004) for d, z in ((2.985, 1.31), (3.265, 1.31), (3.265, 1.47), (2.985, 1.47))], 'negro_b', X); P.box(S(2.96, 1.295, 0), S(3.29, 1.312, .02), 'caja', 0)
            for d in (2.86, 3.22): P.viga((s*1.40, Y(d), .50), (s*1.46, Y(d), .93), .045, .02, X, 'cofre', 0)
            for z in (.51, .80): P.box((s*1.36, Y(2.84), z), (s*1.46, Y(3.24), z+.024), 'cofre', 0)
        # ---- canalon del techo, por tramos
        for a, c in ((1.62, 4.14), (6.90, 9.86), (12.60, FIN)): P.box((s*1.55, Y(max(a, D)), 3.748), (s*1.578, Y(c), 3.778), 'plata', 0)
        d2 and [P.box((s*1.13, Y(a), 4.165), (s*1.19, Y(c), 4.205), 'gris_o', 0) for a, c in ((2.9, 4.1), (7.0, 9.8), (12.7, 15.6))]
        # ---- bajo el bastidor
        P.prism([(Y(7.15), .93), (Y(7.60), .52), (Y(9.05), .52), (Y(9.05), .93)], 'x', *b.par(s*.55, s*1.34), 'cofre', .010 if d1 else 0); d2 and P.tube([(s*1.30, Y(7.0), .90), (s*1.34, Y(6.75), .60), (s*1.25, Y(6.35), .28), (s*1.0, Y(6.15), .22)], .026, 7 if d1 else 5, 'cofre', bend=.2); d2 and P.tube([(s*1.30, Y(14.35), .90), (s*1.34, Y(14.35), .60), (s*1.25, Y(14.05), .30), (s*1.05, Y(13.8), .24)], .026, 7 if d1 else 5, 'cofre', bend=.2)
    P.box((-1.38, Y(1.7), .86), (1.38, Y(FIN-.02), ZB+.001), 'bajos', 0); P.box((-.55, Y(6.9), .58), (.55, Y(9.4), .90), 'bajos', 0)
def union(o):
    """testero de atras: pestana de chapa, paso de fuelle, botella de aire, mangueras y estribo entre las dos secciones"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; a, c = Y(FIN), Y(L); n = 7 if d1 else 2; q = lambda w: [(-w, 1.42), (w, 1.42), (w, 3.40), (w-.12, 3.52), (-w+.12, 3.52), (-w, 3.40)]
    P.loft([[V((x, y_, z)) for x, z in q(.54 if j % 2 == 0 else .46)] for j, y_ in enumerate(np.linspace(a-.01, c, 2*n+1))], 'junta'); P.box((-.12, Y(FIN-.5), .97), (.12, c, 1.15), 'hierro', 0); P.box((-.6, Y(FIN), .92), (.6, Y(FIN+.10), 1.34), 'bajos', 0)
    for s in (1, -1): P.box((s*1.44, Y(FIN), ZB), (s*W, Y(FIN+.05), 3.80), 'caja', 0)
    P.lathe((1.18, Y(16.02), 2.02), (0, 0, 1), [(.02, 0), (.15, .03), (.165, .09), (.165, .80), (.13, .88), (.04, .92), (.04, .97)], 16 if d1 else 8, 'bombona'); P.box((-1.36, Y(FIN), 1.55), (-.85, Y(FIN+.16), 2.35), 'caja', 0)
    if d2:
        P.tube([(1.18, Y(16.02), 2.95), (1.18, Y(16.0), 3.5), (1.0, Y(15.76), 3.75)], .016, 6, 'crema_f', bend=.1); [P.box((1.0, Y(FIN), z), (1.36, Y(15.90), z+.03), 'bajos', 0) for z in (2.18, 2.72)]; [P.tube([(s*x, Y(FIN), z), (s*x, Y(FIN+.36), z-.25), (s*x, Y(L), z-.32)], .026, 6 if d1 else 4, k, bend=.14) for s in (1, -1) for x, z, k in ((.80, 1.75, 'goma'), (.95, 1.62, 'crema_f'), (.72, 1.30, 'goma'))]
        for e in (15.66, 16.32): P.box((-1.46, Y(e)-.014, .62), (-1.42, Y(e)+.014, ZB+.02), 'cofre', 0)
        P.box((-1.48, Y(16.34), .61), (-1.22, Y(15.64), .640), 'cofre', 0)
def tejado(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for a, c in PER:                                                     # bancadas y casetas de las resistencias, en tronco de piramide
        P.loft([[V((x, Y(d), z)) for x, z in ((-1.22, 4.18), (1.22, 4.18), (1.20, 4.392), (-1.20, 4.392))] for d in (a-.085, c+.175)], 'gris_t'); P.prism([(Y(a+.55), 4.38), (Y(a+1.25), 4.640), (Y(c+.30), 4.640), (Y(c+.45), 4.38)], 'x', -.93, .93, 'gris_t', 0)
        d0, d3 = a+1.38, c+.22; P.loft([[V((x, Y(d), z)) for x, d in ((-w, d0-e), (w, d0-e), (w, d3+e), (-w, d3+e))] for w, z, e in ((.90, 4.640, .04), (.73, 5.085, -.05))], 'gris_t')
        for s in (1, -1): N = V((s*.93, 0, .36)); r = lambda d, t, k=0.: V((s*(.90-.17*t), Y(d), 4.640+.445*t))+N*k; m.lamina(P, [r(d, t, .006) for d, t in ((d0+.03, .07), (d3-.03, .07), (d3-.07, .93), (d0+.07, .93))], 'gris_o', N); d2 and P.viga(r(d0-.02, .02, .008), r(d3+.02, .02, .008), .05, .02, N, 'plata', 0)
    # ---- depositos de aire con su tejadillo
    for a, c in ((12.62, 13.62), (14.0, 15.45)):
        for s in (1, -1): p.deposito(P, (s*.50, Y(a), 4.640), (s*.50, Y(c), 4.640), .235, 'dep', 20, 2); d2 and [P.box((s*.30, Y(d)-.03, 4.24), (s*.70, Y(d)+.03, 4.46), 'gris_o', 0) for d in (a+.25, c-.25)]
    if not d2: return
    A_ = lambda x, d, z, hh=.26, r=.075, n=4, col='aislador': p.aislador(P, x, Y(d), z, hh, r, n, col)
    # ---- linea de alta tension, disyuntor de aire comprimido y aislador de paso
    for x, d, z, hh in ((.15, 7.18, 4.42, .36), (.15, 7.72, 4.60, .34), (.15, 8.62, 4.60, .30), (.15, 9.35, 4.36, .52)): A_(x, d, z, hh)
    P.box((-.35, Y(7.45), 4.30), (.65, Y(8.95), 4.42), 'gris_o', .01 if d1 else 0); p.deposito(P, (.42, Y(7.55), 4.53), (.42, Y(8.40), 4.53), .16, 'dep', 14, 0); P.box((.02, Y(8.75), 4.41), (.28, Y(7.62), 4.60), 'gris_o', 0); P.lathe((.15, Y(7.45), 5.02), (0, -1, 0), [(0, 0), (.10, .02), (.13, .10), (.13, .22), (.08, .26), (.08, .30), (0, .31)] if False else [(0, -.30), (.09, -.28), (.10, .02), (.13, .06), (.13, .26), (.07, .33), (0, .34)], 14 if d1 else 8, 'gris_t')
    p.cable(P, [(.0, Y(4.6), 4.80), (.05, Y(5.0), 5.10), (.10, Y(5.6), 5.17), (.15, Y(7.0), 5.12), (.15, Y(7.2), 4.86)], .014, 'panto'); p.cable(P, [(.15, Y(8.62), 4.94), (.15, Y(9.35), 4.92), (.15, Y(10.2), 5.16), (.15, Y(12.6), 5.16), (.05, Y(14.0), 5.02), (.0, Y(15.6), 4.86), (.0, Y(16.4), 4.80)], .014, 'cobre'); A_(.0, 15.58, 4.34, .48)
    # ---- pequeno: antenas, bocinas, anillas y pasarela
    P.tube([(-.16, Y(1.30), 4.24), (-.16, Y(1.30), 4.72), (-.10, Y(1.30), 4.76), (-.04, Y(1.30), 4.72), (-.04, Y(1.30), 4.24)], .008, 5, 'gris_o', bend=.03); P.cyl((-.62, Y(1.55), 4.24), (-.62, Y(1.55), 4.36), .03, 8, 'plata'); p.bocina(P, .55, Y(2.0), 4.27, .30, .06, col='plata'); p.bocina(P, -.40, Y(1.9), 4.29, .24, .05, col='plata')
    for s in (1, -1):
        for d in (4.05, 6.98, 9.78, 12.72, 15.5): d1 and P.tube([(s*.98, Y(d)-.06, 4.19), (s*.98, Y(d)-.05, 4.27), (s*.98, Y(d)+.05, 4.27), (s*.98, Y(d)+.06, 4.19)], .010, 5, 'plata', bend=.03)
# ================= BOGIE =================
def bogie(P):
    """bogie de los VL: ballesta colgada bajo cada caja de grasa, con un muelle en cada punta que sube al bastidor; en medio, los apoyos de la caja con su amortiguador inclinado"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .010 if d1 else 0; r = RR; e_ = EMP; par = b.par
    for s in (1, -1):
        X = (s, 0, 0); P.prism([(-2.55, .70), (-2.40, .66), (-.55, .66), (-.42, .52), (.42, .52), (.55, .66), (2.40, .66), (2.55, .70), (2.55, .87), (-2.55, .87)], 'x', *par(s*.94, s*1.06), 'bogie', bv)
        for y in (-e_, e_):
            P.lathe((s*.90, y, r), X, [(.21, 0), (.21, .13), (.185, .14), (.185, .22), (.15, .23), (.14, .30), (0, .31)] if d2 else [(.2, 0), (.18, .29), (0, .30)], 24 if d1 else 10, 'cofre'); P.prism([(y-.15, .30), (y+.15, .30), (y+.20, .62), (y-.20, .62)], 'x', *par(s*.98, s*1.12), 'cofre', bv)
            if d1: [P.bolt((s*1.125, y+.165*cos(a), r+.165*sin(a)), X, .013, 'bogie') for a in np.linspace(0, 2*pi, 8, endpoint=False)]
            if d2: P.lathe((s*1.10, y+.10, .66), (s*.8, .3, .15), [(.095, 0), (.095, .20), (.11, .205), (.11, .235), (0, .25)], 14 if d1 else 7, 'cofre')
            # ballesta: hojas cada vez mas cortas, con su brida
            n = 7 if d1 else 3
            for k in range(n): u = .66-.56*k/n; h0 = .150/n; P.box((s*1.035, y-u, .372-(k+1)*h0), (s*1.145, y+u, .372-k*h0-.002), 'oxido' if k else 'cofre', 0)
            P.box((s*1.02, y-.085, .195), (s*1.16, y+.085, .40), 'cofre', bv); d1 and [P.box((s*1.03, y+u-.014, .25), (s*1.152, y+u+.014, .385), 'crema_f', 0) for u in (-.34, .34)]
            for e in (1, -1):
                c = y+e*.61
                if d2: b.muelle(P, s*1.09, c, .40, .655, .085, .022, 4, 'cofre', platos=False); P.cyl((s*1.09, c, .30), (s*1.09, c, .40), .095, 10 if d1 else 6, 'bogie')
                else: P.cyl((s*1.09, c, .32), (s*1.09, c, .66), .085, 6, 'cofre')
            if d1: P.tube([(s*1.12, y-.12, .60), (s*1.20, y-.22, .56), (s*1.18, y-.30, .78), (s*1.08, y-.30, .86)], .014, 6, 'goma', bend=.08)
        # ---- apoyos de la caja y amortiguador inclinado
        for e in (1, -1):
            if d2: b.muelle(P, s*1.20, e*.62, .69, .885, .095, .025, 3, 'cofre', platos=False); P.box((s*1.0, e*.62-.12, .655), (s*1.31, e*.62+.12, .690), 'bogie', bv); P.cyl((s*1.20, e*.62, .56), (s*1.20, e*.62, .66), .045, 8, 'bogie')
        if d2: P.prism([(-.40, .60), (-.34, .50), (.02, .50), (.06, .56), (.06, .60)], 'x', *par(s*1.06, s*1.24), 'bogie', bv); b.amortiguador(P, (s*1.19, -.20, .58), (s*1.19, .32, .88), .055, 'cofre')
        else: P.box((s*1.0, -.72, .62), (s*1.28, .72, .88), 'bogie', 0)
        if d2: P.tube([(s*.98, -2.3, .30), (s*.98, 2.3, .30)], .018, 6 if d1 else 4, 'hierro'); [P.viga((s*.98, y+e*.80, .72), (s*.98, y+e*.76, .26), .06, .03, X, 'bogie', 0) for y in (-e_, e_) for e in (1, -1)]; [P.tube([(s*1.0, y, .80), (s*1.05, y, .50), (s*.86, y-.05*np.sign(y), .16)], .022, 6 if d1 else 4, 'hierro', bend=.08) for y in (-2.42, 2.42)]
    b.traviesas(P, (-2.48, 2.48), .62, .86, .96, .07); b.traviesas(P, (0,), .45, .84, .96, .30); P.cyl((0, 0, .5), (0, 0, .90), .24, 16, 'hierro'); b.zapatas(P, (-e_, e_), r); b.motores(P, (-e_, e_), r, (1, -1), .38)
PANT = pt.Rombo(ab=.55, l1=1.27, l2=1.55, za=.40, w0=.52, w1=.66, w2=.42, col='panto', base=.72, ais=.30, plegado=5, rais=.085, tubo=1.25)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, morro, (0,)); pechera(o); costados(o); tejado(o); union(o)
E = (-EMP, EMP); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('RZD_VL80', 'modelos/locomotoras/rzd_vl80', AQUI+'/salida', H, L, W, ZT, BO, dibuja, pantos=[NS(tipo=PANT, d=3.20, z=ZT-.03, giro=False, alzado=True)], ze=1.055, E1=E1, E2=L-E1, ancho_total=3.75, W_cornisa=1.562, maximo=(85000, 26000, 6000), doble=True)
DATOS = dict(id='rzd_vl80', nombre='RZD ВЛ80С (VL80S)', tipo='electrica', potencia_kw=6520, esfuerzo_arranque_kn=649, velocidad_max_kmh=110, masa_t=192, longitud_m=2*L, distancia_pivotes_m=PIV, radio_rueda_m=RR, secciones=[dict(centro_m=round(E1-L, 3), girado=False), dict(centro_m=round(L-E1, 3), girado=True)], longitud_seccion_m=L, precio_compra=2200000, alquiler_mensual=33000, mantenimiento_km=3.7, notas='Eléctrica rusa de mercancías para 25 kV y 50 Hz, de dos secciones iguales con una cabina cada una: el modelo es una sección y la segunda va girada. La masa, la potencia y el esfuerzo son los de la locomotora entera. Es la 206, verde con franjas rojas y la estrella en el frente. El esfuerzo de arranque es el de cálculo de trenes en Rusia, sin comprobar en una fuente publicada. Lleva las ruedas en el ancho ibérico del juego, no en el ruso de 1 520 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'o_lateral': ((-60, L-E1, 2.62), (0, L-E1, 2.62), 2*L+.9, (2400, 420)), 'o_planta': ((0, L-E1, 40), (0, L-E1, 0), 2*L+.9, (2400, 380))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/rzd_vl80', DATOS, VISTAS, 150)
