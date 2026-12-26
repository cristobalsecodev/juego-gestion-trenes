"""OSE serie A 301-310 (A 304, Alco DL500C, tipo FPD7, roja con dos bandas blancas): datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 (la del morro) hacia -Y; en el otro extremo hay otra, plana. Distancias d desde el plano de topes delantero. Medidas tomadas de una foto de costado de la 316-017 de Renfe, que es la misma maquina de Alco, y comprobadas con una WDM-1 india; la decoracion, de fotos de la A 302 y la A 304."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, nohab as n; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, W, D, D2, ALTO, RR = 17.986, 9.10, 1.420, 2.92, .95, 4.00, .508  # publicado: longitud y rueda (serie 318 de Renfe), ancho y alto; D2, donde acaba el testero plano
ROJO, BL, NEG, TECHO = '#a8351f', '#dcd8cc', '#1d1c1b', '#453d39'
ZB, ZT, F0 = 1.40, 3.64, .548                                           # bajo de la caja; costura del techo; traviesa
K = m.arco([(W, ZB), (W, 3.61), (1.355, 3.80), (.80, 3.945), (0, ALTO)], [0, .13, .22, 1.6, 0], 5)
zt_ = lambda x: 3.315-.075*np.minimum(np.abs(x), 1.35)**2; HC = .33
def fondo(x, z):
    """capo de costados llenos y, detras, las dos lunas inclinadas"""
    x, z = np.asarray(x, float), np.asarray(z, float); q = np.minimum(np.abs(x), 1.1); s = (z-(zt_(x)-HC))/HC; capo = .717+.02*np.clip(z-1.4, 0, None)+.07*q**2+.62*(1-np.sqrt(np.clip(1-np.clip(s, 0, 1)**2.2, 0, 1)))+np.clip(s-1, 0, None)*9; luna = 1.84+.71*(np.maximum(z, 2.95)-3.22)+.07*(np.sqrt(x*x+.006)-.07)
    k = .032; return -k*np.logaddexp(-capo/k, -luna/k)
def radio(x, z): t = float(np.clip((z-2.85)/.45, 0, 1)); t = t*t*(3-2*t); e = float(np.clip((z-3.72)/.2, 0, 1)); return (.38*(1-t)+.12*t+.05*e, (.54*(1-t)+.17*t)*(1-e)+.38*e)
LUNA = m.arco([(.09, 3.60), (.09, 3.415), (.65, 3.40), (1.21, 3.335), (1.235, 3.735), (.70, 3.80), (.09, 3.825), (.09, 3.60)], [0, .05, .8, .09, .16, .8, .05, 0], 3)[:-1]
HOM = np.r_[np.arange(2.99, 3.12, .02), np.arange(3.12, 3.24, .005), np.arange(3.25, 3.385, .02)]                                      # a la altura del hombro del capo el frente cambia de golpe: el contorno de la ventana lleva ahi mas puntos
LAT = [('l', d, z) for d, z in m.arco([(2.5, 2.935), (2.05, 2.935)]+[(2.05+.30*(z-2.935)/.495, z) for z in HOM]+[(2.35, 3.43), (2.86, 3.43)]+[(2.86, z) for z in HOM[::-1]]+[(2.86, 2.935), (2.5, 2.935)], [0, .05]+[0]*len(HOM)+[.06, .04]+[0]*len(HOM)+[.04, 0], 3)[:-1]]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def en_uve(z1, z0, xq, r, fin, gr):
    """banda que llega recta por el costado y baja en curva hasta el eje, cada vez mas estrecha"""
    return [(3, z1)]+m.arco([(1.35, z1), (xq, z1-.03), (fin+gr, 1.44)], [0, r, 0], 12)+m.arco([(fin, 1.44), (xq-.02, z0-.03), (1.35, z0)], [0, r, 0], 12)+[(3, z0)]
B1, B2 = en_uve(2.565, 2.40, .74, 1.05, .0, .035), en_uve(2.325, 2.15, .74, .85, .062, .045)
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .38, np.float32); f = np.where(D_ > 1.45, 2., np.abs(X)); k = np.maximum(n.en_poli(B1, f, Z), n.en_poli(B2, f, Z)); c = m.mix(c, m.rgb(BL), k.astype(np.float32)); c = m.mix(c, m.rgb(TECHO), aa(Z-3.845).astype(np.float32)); return c, r, None
FR = m.Frente(K, D, fondo, radio=radio, regiones=dict(luna=LUNA, lat=LAT), pintura=pinta, relieve=[([(-1.40, 1.545), (1.40, 1.545)], False, 1)], guia=[[(x, float(zt_(x))-HC*(1-s)) for x in np.linspace(.02, 1.24, 12)] for s in (.42, .68, .86, .96)]+[[(x, float(zt_(x))+k) for x in np.linspace(.02, 1.36, 13)] for k in (.012, .045)], paso=.105, zc=2.5)
# ---- testero plano de la cabina 2: tres panos y la puerta de paso en el centro
fondo2 = lambda x, z: .575+.13*np.clip(np.abs(np.asarray(x, float))-.44, 0, None)+.05*np.clip(np.asarray(z, float)-3.55, 0, None)
PTA = [(0, 1.42), (.40, 1.42), (.40, 3.50), (0, 3.50)]; VT = m.arco([(.86, 2.86), (1.16, 2.86), (1.16, 3.40), (.56, 3.40), (.56, 2.86), (.86, 2.86)], [0, .07, .07, .07, .07, 0], 3)[:-1]
def pinta2(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .38, np.float32); c = m.mix(c, m.rgb(TECHO), aa(Z-3.80).astype(np.float32)); return c, r, None
FT = m.Frente(K, D2, fondo2, radio=((.07, .09), (.12, .20)), regiones=dict(puerta=PTA, luna=VT), aristas=[[(.44, 1.42), (.44, 3.60)]], pintura=pinta2, paso=.13, zc=2.5)
# ================= TEXTURA =================
PU = [(4.07, 4.60), (7.91, 8.38)]; MO = [(4.00, 4.69), (7.81, 8.49)]     # puertas y sus montantes
PER = [(2.95, 3.96), (4.73, 7.77), (8.53, L-5.14), (L-2.95, L-1.83)]; RAD = (L-5.00, L-3.05)      # persianas altas y toma del radiador
def lado(A, i):
    A.rect(0, 7.02, 2.40, 2.565, BL, r=.38); A.rect(0, 10.95, 2.15, 2.325, BL, r=.38); A.poli([(7.02, 2.40), (7.30, 2.40), (7.02, 2.565)], BL); A.poli([(10.95, 2.15), (11.22, 2.15), (10.95, 2.325)], BL); A.rect(7.0, 9.2, 2.345, 2.378, BL)
    for a, c in PER:
        A.rect(a, c, 2.90, 3.545, '#93301d', h=-.25); [A.linea([(d, 2.92), (d, 3.53)], 1, -.55) for d in np.arange(a+.03, c, .026)]; A.linea([(a, 2.90), (c, 2.90), (c, 3.545), (a, 3.545)], 2, -.7, True)
    a, c = L-5.02, L-3.01; A.rect(a, c, 1.47, 2.10, '#8a2e1c', h=-.3); [A.linea([(a+.02, z), (c-.02, z)], 1, -.9) for z in np.arange(1.50, 2.10, .03)]
    for z in (2.855, 2.13, 1.44, 3.60): A.linea([(D2, z), (L-D2, z)], 2, -.7); A.remaches((D2, z+.03), (L-D2, z+.03), .115, 1, .9)
    for d in (1.70, 2.93, 3.98, 4.71, 7.79, 8.51, 10.9, L-5.07, L-2.98, L-1.76): A.linea([(d, ZB), (d, 3.60)], 2, -.7); A.remaches((d+.025, 1.45), (d+.025, 3.58), .115, 1, .9)
    [A.chorro(a, c, 2.90, .8, .25) for a, c in PER]; A.chorro(*RAD, 2.93, .9, .45)
def techo(A):
    for d in (1.9, 2.95, 4.7, 7.8, 10.9, 14.9, 16.2): A.linea([(d, 0), (d, -1.6)], 2, -.8); A.remaches((d+.03, -.05), (d+.03, -1.5), .10, 1, .8)
    A.linea([(0, -1.02), (L, -1.02)], 2, -.8); A.remaches((0, -1.06), (L, -1.06), .12, 1, .8); A.rect(4.0, 12, -.8, 0, '#322d2b')
def alada(im, D_, e):
    """emblema de los OSE: circulo con las letras y tres plumas por lado"""
    w, h_ = im.size; c = (222, 217, 204); r = h_*.45; x0, y0 = w/2, h_/2; D_.ellipse((x0-r, y0-r, x0+r, y0+r), outline=c, width=max(3, int(h_*.10))); h.texto(im, x0, y0+h_*.19, 'ΣΕ', h_*.40, BL, an=.80, b='Sans-Bold', centro=True)
    for i in range(3):
        y = y0-h_*.14+i*h_*.13; a = r*1.14; q = w*.5-i*w*.09
        for s in (1, -1): D_.polygon([(x0+s*a, y), (x0+s*q, y-h_*.02), (x0+s*(q-w*.03), y+h_*.05), (x0+s*a, y+h_*.07)], fill=c)
NUM = 'A.304'
ROT = {'ala': (.66, .27, ROJO, 420, alada), 'num': (.62, .17, ROJO, 420, letrero(NUM, BL, .80, .90, 'Sans-Bold')), 'numl': (.34, .11, ROJO, 420, letrero(NUM, BL, .80, .90, 'Sans-Bold')), 'emb': (.54, .22, ROJO, 420, alada), 'tara': (.40, .15, ROJO, 380, lineas(('ΒΑΡΟΣ  105 t', 'ΠΕΔΗ   70 t', 'V max 120'), BL, .68, 'Sans-Regular')), 'placa': (.32, .16, '#8b8d8c', 420, lineas(('ALCO', 'SCHENECTADY, N.Y.', 'DL-500-C  1962'), '#26282a', .62, 'Sans-Bold', ('#4a4a4a', 3)))}
H = h.Hoja('T_OSE_A301', AQUI+'/salida', L, (1.36, 3.68), dict(caja=(ROJO, .38, 0), techo=(TECHO, .6, .05), delantal=(ROJO, .45, 0), blanco_b=(BL, .4, 0), negro_b=(NEG, .6, .05), nervio=('#7d2a1b', .4, .1), bogie=('#3b3632', .75, .15), bajos=('#2e2a28', .75, .1), escala=('#262322', .55, .15), pasa=('#8e2f1e', .4, .1), alum=('#a9abaa', .3, .85), cromo=('#c0c2c2', .25, .9), rojo_f=('#a3140f', .15, 0), verde_f=('#1b6b3a', .15, 0), rojo_d=('#b0221a', .4, 0), pluma=('#3a3432', .6, .2), interior=('#8d9a86', .7, 0)), 'caja', lado, techo, semitecho=1.75, c_techo='techo', frentes=dict(morro=(FR, 290), testero=(FT, 210)), rotulos=ROT, mugre=1.2, mugre_techo=1.2)
m.preparar(H)
def huecos(i):
    q = [ventana(L-1.17+.02, L-.985, 2.95, 3.42, .04, marco='alum', ancho=.02), ventana(L-1.64, L-1.17-.02, 2.95, 3.42, .04, marco='alum', ancho=.02)]
    q.append(ventana(*RAD, 2.95, 3.48, .02, clase='nicho', marco='caja', ancho=.03, alto=.012, hondo=.14, col='reja_o', borde='negro')); q.append(ventana(4.20, 4.47, 2.89, 3.36, .04, clase='ciega', marco='goma', ancho=.02))
    for a, c in PU: q.append((lambda a, c: lambda lv: Hueco(m.rr((a+.08, 1.68), (c-.08, 1.86), .02 if lv < 2 else 0, 2), 'nicho', 'caja', .012, .004, .10, 'negro', 'caja'))(a, c))
    return q
CAJA = m.Cuerpo(K, D, L-D2, ZT, None, [huecos(0), huecos(1)], forros=((L-2.0, L-D2, 1.9, 3.6),))
# ---- delantales: chapa de la traviesa que da la vuelta hasta el arco de la rueda
PL = [(x, F0+.03*x*x) for x in np.linspace(0, 1.12, 5)]+[(1.12+.285*sin(t), .586+.30*(1-cos(t))) for t in np.linspace(0, pi/2, 6)[1:]]+[(1.405, d) for d in (1.06, 1.20, 1.31, 1.36, 1.43, 1.52, 1.64)]
def bajo(x, d): return .34 if d < 1.32 else ZB-1.06*math.sqrt(max(0., 1-((d-1.31)/.34)**2)) if d < 1.64 else ZB-.02
def comun(o, i, F, en):
    """lo que llevan los dos extremos por debajo de la caja"""
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; pl = PL if d1 else PL[::2]+PL[-1:] if d2 else [PL[0], PL[4], PL[7], PL[9], PL[12], PL[-1]]
    p.falda(P, y(0), pl, [ZB, 1.10, .8, .55, .34] if d2 else [ZB, .34], bajo, lambda x, d, z: 'delantal', lambda z: .06*max(0., .95-z)/.6)
    for s in (1, -1):
        for (a, c), (e, f) in zip(pl, pl[1:]): m.lamina(P, [V((s*a, y(c), ZB+.002)), V((s*e, y(f), ZB+.002)), V((s*e*.9, y(max(f, 1.25)+.05), ZB+.002)), V((s*a*.9, y(max(c, 1.25)+.05), ZB+.002))], 'negro_b', (0, 0, 1))
        p.tope(P, s*.875, y(.56), y(0), 1.06, .225, 'negro_b')
        if d2:
            P.box((s*.62, y(.52), .85), (s*1.13, y(.60), 1.28), 'delantal', .01 if d1 else 0)
            for z in (1.16, .68): P.box((s*1.398, y(.99), z-.10), (s*1.4085, y(1.20), z+.10), 'negro', 0); P.box((s*1.38, y(.98), z-.115), (s*1.43, y(1.21), z-.10), 'escala', 0)
            for x in (.42, .60): p.manga(P, s*x, y(.55), 1.10, .46, lado=s)
            P.tube([(s*1.18, y(.56), ZB), (s*1.18, y(.55), 1.72), (s*1.24, y(.62), 1.74)] if i == 0 else [(s*1.30, y(.60), ZB), (s*1.30, y(.50), 1.45), (s*1.30, y(.50), 2.75), (s*1.30, y(.62), 2.80)], .013, 6 if d1 else 4, 'pasa', bend=.05)
    P.box((-.34, y(.50), .84), (.34, y(.60), 1.24), 'negro_b', .01 if d1 else 0); p.husillo(P, y(.51), 1.05, 'negro'); P.box((-1.36, y(.62), 1.30), (1.36, y(3.2), 1.385), 'bajos', 0)
def morro(o):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; g = dict(marco='goma', ancho=.028, hondo=.010, alto=.014); m.pon_frente(o, FR, dict(luna=g, lat=dict(g, marco='alum', ancho=.022)), 'morro', 0, 2.2); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, -o.E1, 0)); ed = lambda s, d, z, k=0.: FR.ed(s, d, z, k)+V((0, -o.E1, 0))
    m.cabina(o, 2.05, 3.95, 1.80, w=1.30, zc=3.78, dt=.40, kt=.80); comun(o, 0, FR, en)
    # ---- disco de los faros, con los dos focos dentro
    c = V((0, y(.655), 2.95)); P.lathe(c, (0, -1, 0), [(.30, -.95), (.302, -.03), (.292, .0), (.262, .012), (.252, -.02), (0, -.025)] if d2 else [(.30, -.8), (.30, .0), (0, .01)], 30 if d1 else 16, 'caja')
    for x in (-.105, .105): p.faro(o, c+V((x, -.008, -.02)), (0, -1, 0), .080, 0, 'cromo', None)
    p.r_frente(o, FR, 'ala', 0, 2.44, 0) if d2 else None; p.r_frente(o, FR, 'num', 0, 2.10, 0)
    for s in (1, -1):
        X = (s, 0, 0)
        q = en(s*.93, 1.80); e = en(s*1.08, 1.80)-en(s*.78, 1.80); e.normalize(); nn = FR.nor(s*.93, 1.80)
        P.viga(q-e*.17, q+e*.17, .115, .05, nn, 'negro_b', .012 if d1 else 0); [P.lathe(q+e*k+nn*.022, nn, [(.036, 0), (.030, .012), (0, .017)], 12 if d1 else 6, le) for k, le in ((-.095, 'verde_f' if s < 0 else 'rojo_f'), (0, 'optica'), (.095, 'rojo_f' if s < 0 else 'verde_f'))] if d2 else None
        if d2:
            p.limpia(o, FR, 0, (s*.68, 3.845), (s*.62, 3.60), .36, s*6, e=.03); P.viga(ed(s, 1.05, 1.60, .05), ed(s, 1.60, 1.60, .05), .022, .022, X, 'pasa', 0); [P.viga(ed(s, d, 1.60, -.01), ed(s, d, 1.60, .055), .018, .018, (0, 0, 1), 'pasa', 0) for d in (1.05, 1.60)]
            P.viga(ed(s, 2.60, 2.94, .0), ed(s, 2.60, 3.43, .0), .024, .018, X, 'alum', 0); P.box((s*1.44, y(2.20), 3.05), (s*1.60, y(2.24), 3.36), 'negro_b', .01 if d1 else 0); P.viga(ed(s, 2.24, 3.10, 0), V((s*1.46, y(2.22), 3.10)), .014, .014, (0, 0, 1), 'negro', 0)
            P.viga(ed(s, 1.40, 1.43, .003), ed(s, 1.40, 2.90, .003), .05, .010, X, 'caja', 0) if d1 else None; P.viga(ed(s, 1.70, 1.43, .004), ed(s, 1.70, 2.90, .004), .05, .010, X, 'caja', 0)
    if d2:
        P.box((-.65, y(.765), 3.03), (-.47, y(1.0), 3.21), 'caja', .012 if d1 else 0); P.lathe((-.56, y(.765), 3.12), (0, -1, 0), [(.066, 0), (.066, .010), (.056, .012), (0, .018)], 16 if d1 else 8, 'rojo_f'); [P.tube([en(x, 3.27, 0)+V((0, .15, .0)), en(x, 3.27, .06)+V((0, .15, .03)), en(x, 3.27, .06)+V((0, .28, .10)), en(x, 3.27, 0)+V((0, .28, .08))], .012, 6, 'pasa', bend=.02) for x in (-.40, .40)]
        # ---- bocinas en su poste, sobre el centro de las lunas
        P.cyl((0, y(2.62), 3.88), (0, y(2.62), 4.12), .035, 10, 'negro_b'); P.box((-.24, y(2.60), 4.10), (.24, y(2.64), 4.14), 'negro_b', 0); [p.bocina(P, x, y(2.62), 4.02, .30, .095, dr, 'negro_b', .10) for x, dr in ((-.24, -1), (.24, -1), (-.10, 1))]
def testero(o):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; g = dict(marco='goma', ancho=.024, hondo=.010, alto=.010); m.pon_frente(o, FT, dict(luna=g, puerta=dict(col='caja', marco='caja', ancho=.012, hondo=.09, alto=.004)), 'testero', 0, 2.2); en = lambda x, z, k=0.: FT.en(x, z, k)+V((0, -o.E1, 0)); m.cabina(o, .95, 1.80, 1.80, w=1.30, zc=3.72, dt=.1, kt=.95, asientos=()); comun(o, 1, FT, en)
    yp = y(.665)-.003; q = m.rr((-.17, 2.90), (.17, 3.38), .05, 3 if d1 else 1); m.lamina(P, [V((a, yp-.004, c)) for a, c in q], 'vidrio', (0, -1, 0))
    if d2:
        p.marco(P, q, lambda a, c, k=0.: V((a, yp-.004-k, c)), -.004, .022, -.004, .012, 'goma'); P.cyl((.30, yp+.01, 2.30), (.30, yp-.06, 2.30), .012, 8, 'alum'); P.box((.22, yp-.06, 2.29), (.32, yp-.04, 2.31), 'alum', 0)
        for s in (1, -1): p.asa(P, en(s*.48, 1.62), en(s*.48, 2.75), (0, -1, 0), .06, .013, 'pasa'); p.asa(P, en(s*.52, 2.72), en(s*1.22, 2.72), (0, -1, 0), .06, .012, 'pasa'); p.limpia(o, FT, 0, (s*.86, 3.47), (s*.84, 3.22), .30, s*10, e=.02); [p.faro(o, en(s*x, z, .01), (0, -1, 0), .06, 0, 'cromo', None, le) for x, z, le in ((.98, 1.86, 'rojo_f'), (.98, 3.60, 'optica'))]
    for x in (-.105, .105): p.faro(o, en(x, 3.68, .015), (0, -1, 0), .078, 0, 'cromo', None)
    p.r_frente(o, FT, 'numl', .86, 2.30, 0)
    if d2: [p.bocina(P, x, y(1.35), 3.94, .28, .085, -1, 'negro_b', .10) for x in (-.16, .16)]
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        S = p.S_(o, s); X = (s, 0, 0)
        if d2:
            for a, c in PER: [P.prism([(s*(W-.003), z-.020), (s*(W+.020), z-.012), (s*(W+.020), z+.012), (s*(W-.003), z+.020)], 'y', Y(a+.02), Y(c-.02), 'nervio', 0) for z in (3.38, 3.215, 3.05)]
            [P.prism([(s*(W-.003), z-.018), (s*(W+.018), z-.010), (s*(W+.018), z+.010), (s*(W-.003), z+.018)], 'y', Y(L-5.0), Y(L-3.03), 'nervio', 0) for z in (1.94, 1.79, 1.63)]
            # ---- plumas verticales del radiador
            for d in np.arange(RAD[0]+.05, RAD[1], .098 if d1 else .20): P.box(S(d-.012, 2.955, -.11), S(d+.012, 3.475, -.012), 'pluma', 0)
            for z in (3.12, 3.30): P.box(S(RAD[0], z-.012, -.10), S(RAD[1], z+.012, -.06), 'pluma', 0)
            for d in (6.37, L-5.69): P.lathe(S(d, 2.63, 0), X, [(.075, 0), (.075, .012), (.055, .02), (.05, .0), (0, .0)], 14, 'negro_b')
            # ---- puertas entre montantes, con sus pasamanos por fuera
            for (a, c), (e, f) in zip(PU, MO):
                p.puerta(o, s, (a+c)/2, c-a, 1.44, 3.52, None, None, .03, 'negro', True, umbral=None, bisagras=3 if d1 else 0); [P.tube([S(d, 3.42, 0), S(d, 3.42, .07), S(d, 1.33, .07), S(d, 1.33, -.03)], .014, 7 if d1 else 4, 'pasa', bend=.05, seg=2) for d in (e+.03, f-.03)]; [P.box(S(d-.03, ZB-.02, 0), S(d+.03, 3.56, .012), 'caja', 0) for d in (e, f)]; P.box(S(a+.08, 1.665, -.02), S(c-.08, 1.682, .035), 'escala', 0)
            p.estribo(P, s, Y(7.90), Y(8.38), (.62, .90, 1.17), 1.24, 1.44, 'escala', None, 1.38); P.box((s*1.30, Y(4.05), 1.30), (s*1.45, Y(4.62), 1.33), 'escala', 0)
        p.canalon(o, s, 2.62, L-.75, 3.655, None, 'caja', .022, .03)
        # ---- deposito, baterias y equipo entre bogies
        P.prism([(s*.10, .36), (s*1.02, .36), (s*1.30, .56), (s*1.30, 1.36), (s*.10, 1.36)] if s > 0 else [(-.10, .36), (-.10, 1.36), (-1.30, 1.36), (-1.30, .56), (-1.02, .36)], 'y', Y(8.55), Y(10.35), 'bajos', .012 if d1 else 0); p.cofre(P, (s*.55, Y(7.30), .62), (s*1.30, Y(7.84), 1.36), 'bajos', (.85, 1.1))
        if d2: P.lathe((s*1.16, Y(7.95), .60), (0, 1, 0), [(0, 0), (.11, .02), (.13, .05), (.13, .42), (.11, .45), (0, .47)], 14, 'bajos'); P.cyl((s*1.28, Y(9.9), 1.18), (s*1.36, Y(9.9), 1.18), .05, 12, 'escala'); P.box((s*1.30, Y(8.75), .62), (s*1.315, Y(9.6), 1.28), 'bogie', 0); [b.tuberia(P, [(s*1.30, Y(d0), 1.30), (s*1.33, Y(d0+.9*k), 1.27), (s*1.33, Y(d1_), 1.27)], .016) for d0, d1_, k in ((1.75, 7.2, 1), (16.2, 10.5, -1))]
    P.box((-1.36, Y(1.6), 1.26), (1.36, Y(L-1.6), 1.385), 'bajos', 0)
def equipo(o):
    """techo: escape, freno dinamico, ventilador del radiador y tapas"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    P.prism([(-.80, 3.90), (-.66, 4.045), (.66, 4.045), (.80, 3.90)], 'y', Y(3.75), Y(6.95), 'techo', .01 if d1 else 0); P.box((-.30, Y(8.55), 3.95), (.30, Y(9.25), 4.07), 'negro_b', .012 if d1 else 0); d2 and P.box((-.22, Y(8.63), 4.068), (.22, Y(9.17), 4.075), 'reja_o', 0)
    c = V((0, Y(L-4.03), 3.93)); P.lathe(c, (0, 0, 1), [(.72, 0), (.72, .125), (.68, .14), (.66, .10), (0, .10)] if d2 else [(.72, 0), (.70, .13), (0, .12)], 32 if d1 else 14, 'techo')
    if d2: P.lathe(c+V((0, 0, .102)), (0, 0, 1), [(.655, 0), (0, .004)], 28 if d1 else 14, 'reja_o'); P.lathe(c, (0, 0, 1), [(.16, .10), (.16, .135), (0, .14)], 14, 'techo'); [P.viga(c+V((.15*cos(t), .15*sin(t), .125)), c+V((.68*cos(t), .68*sin(t), .125)), .022, .02, (0, 0, 1), 'techo', 0) for t in np.arange(0, 2*pi-.01, pi/4)]; [P.lathe(c+V((0, 0, .12)), (0, 0, 1), [(R, 0), (R+.012, .006), (R, .012)], 28, 'techo') for R in (.30, .45, .58)] if d1 else None
    if d2:
        P.lathe((0, Y(L-2.65), 3.97), (0, 0, 1), [(.17, 0), (.20, .05), (.17, .10), (.08, .12), (0, .125)], 16, 'alum')
        for d in (4.4, 6.3): [P.box((s*.30-.10, Y(d)-.04, 4.04), (s*.30+.10, Y(d)+.04, 4.07), 'negro_b', 0) for s in (1, -1)]
        for d in (3.3, 7.5, 10.4, 11.6): [P.tube([(s*.45, Y(d), 3.95), (s*.45, Y(d), 4.02), (s*.62, Y(d), 4.00), (s*.62, Y(d), 3.92)], .010, 5, 'techo', bend=.02) for s in (1, -1)]
AX = (-2.095, -.199, 2.095)
def bogie(P):
    """bogie Trimount de Alco: larguero, balancines bajos con muelles y cilindros de freno por encima"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; r = RR; par = b.par
    q = [(-2.66, .74), (-2.52, .90), (-1.75, .95), (-1.30, .84), (-.90, .84), (-.55, .95), (.15, .95), (.52, .84), (1.45, .84), (1.80, .95), (2.52, .90), (2.66, .74), (2.42, .70), (-2.42, .70)]
    for s in (1, -1):
        X = (s, 0, 0); b.larguero(P, s, q, .98, 1.10, 'bogie', .014)
        for y in AX:
            b.caja_grasa(P, s, y, r, 1.04, .26, .150, 'bogie', 'bogie', ancho=.17, alto=.19)
            for e in (1, -1): P.prism([(y+e*.20, .80), (y+e*.36, .80), (y+e*.31, .30), (y+e*.20, .30)], 'x', *par(s*.99, s*1.10), 'bogie', bv)
            d2 and P.box((s*1.02, y-.24, .245), (s*1.08, y+.24, .285), 'bogie', bv)
        for y0, y1 in zip(AX, AX[1:]):          # balancin y sus muelles
            u, w = y0+.02, y1-.02; A = [(u, .72), (u+.26, .72), (u+.50, .325), (w-.50, .325), (w-.26, .72), (w, .72)]; B = [(u, .635), (u+.32, .635), (u+.56, .215), (w-.56, .215), (w-.32, .635), (w, .635)]
            for k in range(5): P.prism([A[k], A[k+1], B[k+1], B[k]], 'x', *par(s*1.13, s*1.20), 'bogie', bv)
            if d2: [(b.muelle(P, s*1.06, k, .33, .74, .10, .021, 4, 'bogie'), P.box((s*.96, k-.12, .74), (s*1.17, k+.12, .78), 'bogie', bv)) for k in (u+.66, w-.66)]
        if d2:
            for y0, e in ((-2.40, 1), (-.58, -1), (.62, 1), (2.40, -1)): b.cilindro_freno(P, (s*1.16, y0-e*.17, 1.03), (s*1.16, y0+e*.17, 1.03), .105, 'bogie', .24); k = y0+e*.44; P.prism([(k-.035, 1.10), (k+.035, 1.10), (k+.028, .55), (k-.028, .55)], 'x', *par(s*1.13, s*1.17), 'bogie', 0); P.box((s*1.05, y0-.10, .90), (s*1.16, y0+.10, .97), 'bogie', bv)
            b.tuberia(P, [(s*1.12, -2.5, 1.0), (s*1.10, -1.6, 1.14), (s*1.10, 1.6, 1.14), (s*1.12, 2.5, 1.0)], .013)
            for e in (1, -1): P.tube([(s*1.0, e*2.62, .95), (s*.92, e*2.74, .60), (s*.80, e*2.70, .10)], .022, 6, 'hierro', bend=.1)
    b.traviesas(P, (-2.50, 2.50), .66, .90, .98, .06); b.traviesas(P, (-1.05, .95), .50, .92, .98, .13); P.cyl((0, 0, .75), (0, 0, 1.26), .32, 18, 'hierro'); b.zapatas(P, AX, r); b.motores(P, AX, r, (1, 1, -1), .31)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, lambda o, i: (testero if i else morro)(o)); costados(o); equipo(o)
    for s in (1, -1):
        p.r_lado(o, s, 'numl', 6.55, 1.60)
        if o.d2: p.r_lado(o, s, 'emb', 6.55, 1.86); p.r_lado(o, s, 'tara', 3.3, 1.56); p.placa(o, 'placa', V((s*W, o.Y(3.45), 2.72)), (0, s, 0), (0, 0, 1), (s, 0, 0), .008, 'bajos', .004)
BO = [NS(fn=bogie, y=-PIV/2, ejes=AX, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=AX, r=RR, giro=True)]
U = m.Maquina('OSE_A301', 'modelos/locomotoras/ose_a301', AQUI+'/salida', H, L, W, ALTO, BO, dibuja, ze=1.05, ancho_total=3.24)
DATOS = dict(id='ose_a301', nombre='OSE serie A 301-310', tipo='diesel', potencia_kw=1450, esfuerzo_arranque_kn=274, velocidad_max_kmh=120, masa_t=105, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=880000, alquiler_mensual=13500, mantenimiento_km=2.3, notas='Diésel-eléctrica griega: diez Alco DL500C, tipo FPD7, de 1962, hermanas de las series 316 y 318 de Renfe. El modelo es la A 304, roja con dos bandas blancas que se juntan en uve en el morro. La cabina principal es la del morro; la trasera, plana, solo se ve por fuera. No hay ficha publicada de la serie griega: la longitud, el ancho, la altura y las ruedas son las de la 318 de Renfe; la potencia y el esfuerzo, los de la DL500C india (WDM-1); la masa y la velocidad son aproximadas. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L, {'trasera': ((-8.8, L/2+7.6, 2.7), (-.3, L/2-5.8, 2.1), 40, (1500, 900))})
if __name__ == '__main__': m.principal(U, H, 'locomotoras/ose_a301', DATOS, VISTAS, 140, cabinas=1)
