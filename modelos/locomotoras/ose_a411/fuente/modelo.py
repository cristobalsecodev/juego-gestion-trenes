"""OSE serie A 411-430 (A 420, la V 200.1 alemana en crema y azul oceano, con la rueda alada griega): datos, textura y piezas propias. El resto lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de una foto de costado de la 221 134 y otra de frente de la 221 147, ajustando la camara con las cotas publicadas; la decoracion, de fotos de la A 420, la A 422 y la A 426."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, W, D, ALTO, RR = 18.440, 11.500, 1.541, 3.06, 4.10, .475         # publicado: longitud, pivotes, ancho 3,082, rueda de 950
CREMA, AZUL, GRIS, NEG = '#dbd2ae', '#1b3f6b', '#3f4a5e', '#1a1c1e'
ZF, ZB, ZT = 1.42, .955, 3.95                                           # costura caja-bastidor; bajo del bastidor; alto de la faja de ventanas
K = m.arco([(W, ZF), (1.532, 1.9), (1.507, 2.4), (1.475, 2.8), (1.43, 3.12), (1.20, 3.36), (.92, ZT), (.80, 4.025), (.45, 4.08), (0, ALTO)], [0, .3, .5, .5, .22, .22, 0, .05, .5, 0], 4)
zt_ = lambda x: 3.44-.17*np.minimum(np.abs(x), 1.4)**2
def fondo(x, z):
    """capo muy redondeado y, detras, las lunas inclinadas en uve"""
    x, z = np.asarray(x, float), np.asarray(z, float); q = np.minimum(np.abs(x), 1.05); s = (z-(zt_(x)-.78))/.78; capo = .50+.04*np.clip(z-1.42, 0, None)+.17*q**2+.86*(1-np.sqrt(np.clip(1-np.clip(s, 0, 1)**2.4, 0, 1)))+np.clip(s-1, 0, None)*30; luna = 1.15+.66*(np.maximum(z, 3.1)-3.4)+.23*(np.sqrt(x*x+.004)-.04)+.9*np.clip(z-3.93, 0, None)**1.3
    k = .03; return -k*np.logaddexp(-capo/k, -luna/k)
def radio(x, z): t = float(np.clip((z-2.75)/.62, 0, 1)); t = t*t*(3-2*t); e = float(np.clip((z-3.8)/.2, 0, 1)); return (.58*(1-t)+.07*t+.03*e, (1.28*(1-t)+.13*t)*(1-e)+.10*e)
LUNA = m.arco([(.115, 3.575), (.98, 3.395), (1.045, 3.44), (.80, 3.83), (.66, 3.865), (.115, 3.90), (.115, 3.575)], [0, .05, .04, .10, .10, .06, 0], 4)[:-1]
LAT = [('l', d, z) for d, z in m.arco([(2.3, 3.405), (1.70, 3.405), (1.99, 3.925), (2.99, 3.925), (2.99, 3.405), (2.3, 3.405)], [0, .06, .07, .06, .06, 0], 4)[:-1]]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .34, np.float32); H = np.zeros(X.shape, np.float32); c = m.mix(c, m.rgb(AZUL), (aa(Z-1.53)*aa(1.80-Z)).astype(np.float32)); c = m.mix(c, m.rgb(GRIS), aa(Z-3.945-.0*X).astype(np.float32)); return c, r, H
TR = m.arco([(-.54, 1.42), (-.54, 2.38), (.54, 2.38), (.54, 1.42)], [0, .13, .13, 0], 5)
FR = m.Frente(K, D, fondo, radio=radio, regiones=dict(luna=LUNA, lat=LAT), pintura=pinta, relieve=[(TR, False, 2)], guia=[[(x, float(zt_(x))-.78*(1-s)) for x in np.linspace(.02, 1.22, 12)] for s in (.55, .75, .88, .96)], paso=.105, zc=2.6)
# ================= TEXTURA =================
PV, LA, LB = (4.80, 5.88), (6.58, 7.56, 7.67, 8.63), (6.58, 7.56, 7.67, 8.63)      # ventana baja; rejillas altas y bajas
def lado(A, i):
    A.poli([(4.06, 3.30), (3.95, 4.05), (L-3.95, 4.05), (L-4.06, 3.30)], GRIS, r=.42); A.linea([(4.06, 3.30), (L-4.06, 3.30)], 2, -.6); A.banda(ZB+.022, ZF, AZUL, r=.36); A.banda(.2, ZB-.012, NEG, r=.6); A.linea([(0, ZF), (L, ZF)], 3, -1)
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); A.poli([(f(0), 1.53), (f(4.64), 1.53), (f(4.50), 1.80), (f(0), 1.80)], AZUL, r=.34)
        A.linea([(f(4.02), 1.45), (f(4.02), 3.92)], 1, -.6); [A.chorro(min(f(a), f(c)), max(f(a), f(c)), z, .9, .22) for a, c, z in ((3.2, 3.9, 3.38), (4.8, 5.9, 2.42), (6.5, 8.8, 2.40))]
        A.linea([(f(6.48), 2.40), (f(6.48), 3.18), (f(8.72), 3.18), (f(8.72), 2.40)], 2, -.7, True); A.linea([(f(7.62), 1.98), (f(7.62), 1.44)], 1, -.5); A.linea([(f(6.60), 1.44), (f(6.60), 1.98), (f(7.62), 1.98)], 1, -.5)
        A.rect(min(f(7.87), f(7.99)), max(f(7.87), f(7.99)), 1.56, 1.75, '#24211d', h=-.8); A.rect(min(f(7.87), f(7.99)), max(f(7.87), f(7.99)), 1.10, 1.24, '#8a6f1e')
        for d in (.9, 5.35): A.linea([(f(d-.11), 1.13), (f(d-.11), 1.34), (f(d+.11), 1.34), (f(d+.11), 1.13)], 1, -.8, True); A.rect(min(f(d-.025), f(d+.025)), max(f(d-.025), f(d+.025)), 1.19, 1.30, '#dcdcd4')
    A.remaches((5.7, .90), (L-5.7, .90), .22, 1, .8)
    for d, a, c in ((7.05, .10, .07), (8.35, .24, .10), (9.55, .24, .10), (12.0, .11, .11)): d = d if i else L-d; A.poli([(d+a*math.copysign(abs(cos(t))**.7, cos(t)), .67+c*sin(t)) for t in np.linspace(0, 2*pi, 20)[:-1]], '#070808', h=-1)
def techo(A):
    for d in (4.02, 6.35, 9.22, L-6.35, L-4.02): A.linea([(d, 0), (d, -1.1)], 2, -.8); A.remaches((d+.04, -.05), (d+.04, -.85), .10, 1, .7)
    A.linea([(2.0, -.80), (L-2.0, -.80)], 2, -.8)
def alada(im, D_, e):
    """rueda alada de los OSE: circulo con las letras y cuatro plumas por lado"""
    w, h_ = im.size; c = (28, 28, 30); r = h_*.44; x0, y0 = w/2, h_/2; D_.ellipse((x0-r, y0-r, x0+r, y0+r), outline=c, width=max(3, int(h_*.085))); h.texto(im, x0, y0+h_*.19, 'ΣΕ', h_*.40, '#1c1c1e', an=.78, b='Sans-Bold', centro=True)
    for i in range(4):
        y = y0-h_*.16+i*h_*.105; a = r*(1.12 if i in (1, 2) else 1.16); q = w*.5-i*w*.075
        for s in (1, -1): D_.polygon([(x0+s*a, y), (x0+s*(q-2), y-h_*.03), (x0+s*(q-w*.03), y+h_*.05), (x0+s*a, y+h_*.055)], fill=c)
BL = '#dedbd0'
ROT = {'ala': (.62, .265, CREMA, 420, alada), 'num': (.34, .155, CREMA, 420, letrero('420', '#1c1c1e', .84, .92, 'Sans-Regular')), 'nums': (.30, .125, CREMA, 420, letrero('420', '#1c1c1e', .84, .92, 'Sans-Regular')), 'pesos': (.42, .17, AZUL, 380, lineas(('ΒΑΡΟΣ  79 t', 'ΠΕΔΗ   75 t', 'V max 140'), BL, .68, 'Sans-Regular')), 'largo': (.36, .10, AZUL, 380, lineas(('← 11,50 m →', '← 18,44 m →'), BL, .72, 'Sans-Regular')), 'uic': (.60, .10, AZUL, 380, letrero('Ο.Σ.Ε.  A 420  ΘΕΣ/ΝΙΚΗ', BL, .66, .82, 'Sans-Regular')), 'placa': (.34, .10, '#8b8d8c', 420, letrero('KRAUSS-MAFFEI 1963', '#26282a', .62, .80, 'Sans-Bold'))}
H = h.Hoja('T_OSE_A411', AQUI+'/salida', L, (.30, 4.02), dict(caja=(CREMA, .34, 0), techo=('#3a4454', .45, .05), gris=(GRIS, .42, .05), azul=(AZUL, .36, 0), negro_b=(NEG, .6, .05), reja=('#8d8f8c', .4, .4), rejo=('#22262d', .55, .2), rejb=('#c9c2a6', .4, .05), alum=('#b4b6b6', .3, .85), cromo=('#c3c5c5', .22, .9), tapa_v=('#5e6c86', .45, 0), bogie=('#25272a', .65, .15), bajos=('#1e2022', .65, .1), escala=('#1f2123', .55, .15), pasa=('#c8c7bf', .35, .2), rojo_f=('#5c1614', .15, 0), rojo_d=('#b0221a', .4, 0), interior=('#9aa28c', .7, 0)), 'caja', lado, techo, semitecho=1.6, c_techo='techo', frentes=dict(morro=(FR, 290)), rotulos=ROT, mugre=1.0, mugre_techo=1.1)
m.preparar(H)
def huecos():
    q = []
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); r = lambda a, c: (min(f(a), f(c)), max(f(a), f(c)))
        q += [ventana(*r(3.32, 3.85), 3.405, 3.925, .07, marco='alum', ancho=.022, alto=.010), ventana(*r(*PV), 2.50, 3.13, .07, clase='ciega', marco='alum', ancho=.030, alto=.014, hondo=.03)]
        for a, c in ((3.10, 3.175), (3.845, 3.92)): q.append((lambda t: lambda lv: Hueco(m.rr((t[0], 1.55), (t[1], 2.72), 0, 1), 'nicho', 'caja', .008, .003, .05, 'negro', 'caja'))(r(a, c)))
        q.append((lambda t: lambda lv: Hueco(m.rr((t[0], 1.05), (t[1], 1.235), .02 if lv < 2 else 0, 2), 'nicho', 'azul', .012, .004, .12, 'negro', 'azul'))(r(3.22, 3.72)))
    q.append(ventana(8.83, L-8.83, 2.46, 3.13, .09, clase='nicho', marco='goma', ancho=.022, alto=.008, hondo=.012, col='tapa_v', borde='goma'))
    return q
BORDE = [(D, ZB), (5.50, ZB), (6.04, .36), (L-6.04, .36), (L-5.50, ZB), (L-D, ZB)]
CAJA = m.Cuerpo([(W, .30)]+K, D, L-D, ZT, BORDE, [huecos(), huecos()], forros=((D, 4.1, 2.3, 3.9), (L-4.1, L-D, 2.3, 3.9)))
# ---- delantal del bastidor
PL = [(x, .42+.05*x*x) for x in np.linspace(0, 1.05, 6)]+[(1.05+.488*sin(t), .475+.50*(1-cos(t))) for t in np.linspace(0, pi/2, 7)[1:]]+[(1.539, d) for d in (1.10, 1.21, 1.29, 1.37, 1.44, 2.2, D)]
def bajo(x, d): return .33 if d < 1.205 else float(np.interp(d, (1.205, 1.44, 1.45), (.33, ZB, ZB)))
def mete(z): return .42*(1-math.sqrt(max(0., 1-(max(0., .88-z)/.58)**2)))
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; g = dict(marco='goma', ancho=.030, hondo=.010, alto=.014); m.pon_frente(o, FR, dict(luna=g, lat=dict(g, marco='alum', ancho=.024)), 'morro', 0, 2.3); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, -o.E1, 0)); ed = lambda s, d, z, k=0.: FR.ed(s, d, z, k)+V((0, -o.E1, 0))
    m.cabina(o, 1.78, 4.05, 2.10, w=.96, zc=3.90, dt=.35, kt=.84, asientos=(.52, -.52))
    pl = PL if d1 else PL[::2]+PL[-1:] if d2 else [PL[0], PL[5], PL[8], PL[11], PL[13], PL[16], PL[-1]]; zs = [ZF, ZB+.022, ZB-.012, .80, .62, .46, .33] if d2 else [ZF, ZB, .33]
    p.falda(P, y(0), pl, zs, bajo, lambda x, d, z: ('negro_b' if x < 1.22 else 'azul') if z > ZB+.005 else 'caja' if z > ZB-.013 and x > 1.22 and d2 else 'negro_b', mete)
    for s in (1, -1):
        for (a, c), (e, f) in zip(pl, pl[1:]): m.lamina(P, [V((s*a, y(c), ZF)), V((s*e, y(f), ZF)), V((s*e*.93, y(max(f, .62)+.25*(f < 1.3)), ZF+.004)), V((s*a*.93, y(max(c, .62)+.25*(c < 1.3)), ZF+.004))], 'negro_b', (0, 0, 1))
        P.box((s*.02 if s > 0 else -1.46, y(1.0), 1.36), (1.46 if s > 0 else -.02, y(D), 1.40), 'bajos', 0)
        # ---- frente: rejilla ovalada, faros, pasamanos y peldanos sobre los topes
        X = (s, 0, 0); p.ovalo(o, FR, 0, s*.85, 2.23, .092, .205); [p.faro(o, en(s*.85, z, .012), FR.nor(s*.85, z), .088, 0, 'cromo', None, le) for z, le in ((1.875, 'rojo_f'), (1.625, '$faro'))]
        if d2: p.limpia(o, FR, 0, (s*.62, 3.93), (s*.46, 3.74), .38, s*8, e=.03); p.asa(P, ed(s, 1.02, 1.95), ed(s, 1.02, 1.60), ed(s, 1.02, 1.8, .1)-ed(s, 1.02, 1.8), .07, .014, 'pasa'); P.box((s*.72, y(.14), 1.335), (s*1.00, y(.44), 1.355), 'escala', 0); [P.box((s*k-.01, y(.16), 1.24), (s*k+.01, y(.44), 1.34), 'escala', 0) for k in (.73, .99)]
        p.tope(P, s*.875, y(.42), y(0), 1.06, .225, 'negro_b')
        if d2:
            P.box((s*1.06, y(.42), .48), (s*1.44, y(.98), .50), 'escala', 0); [P.box((s*1.05, y(d), .40), (s*1.07, y(d+.03), .56), 'escala', 0) for d in (.46, .9)]        # peldano bajo de maniobra
            for x, z in ((.40, 1.14), (.60, 1.14)): p.manga(P, s*x, y(.44), z, .44, lado=s)
            # ---- puerta y sus barras, estribo colgado
            S = p.S_(o, s, CAJA); [P.cyl(S(d, 1.60, -.012), S(d, 2.67, -.012), .014, 8 if d1 else 5, 'cromo') for d in (3.1375, 3.8825)]; p.puerta(o, s, 3.51, .56, 1.565, 3.20, CAJA, None, .10, 'negro', True, umbral='acero', sentido=1)
            for z in (.60,): P.box((s*1.24, y(3.22), z), (s*1.52, y(3.72), z+.03), 'escala', 0); [P.box((s*1.46, y(d)-.012, z), (s*1.50, y(d)+.012, ZB+.02), 'escala', 0) for d in (3.23, 3.71)]
            P.box((s*1.46, y(3.22), .92), (s*1.50, y(3.72), .955), 'escala', 0)
            # ---- montante de la ventanilla y trampillas del morro
            Sf = lambda d, z, k=0.: V((s*(CAJA.x(z)+k), y(d), z)); P.viga(Sf(2.48, 3.40, .002), Sf(2.48, 3.93, .002), .030, .016, X, 'alum', 0); d1 and p.marco(P, p.fino(m.rr((1.66, 1.50), (3.02, 2.03), .02, 2)), lambda d, z, k=0.: ed(s, d, z, k), -.004, .004, -.003, .002, 'negro')
        else: P.box((s*1.24, y(3.22), .60), (s*1.52, y(3.72), .64), 'escala', 0)
    # ---- faro alto, pasamanos del capo, persianas y rotulos del frente
    c = V((0, y(1.52), 4.05)); P.lathe(c, (0, -1, 0), [(.10, -.40), (.128, -.05), (.128, .02), (.112, .03)] if d2 else [(.1, -.3), (.12, .02)], 20, 'gris'); p.faro(o, c+V((0, -.02, 0)), (0, -1, 0), .100, 0, 'cromo', None)
    if d2:
        p.asa(P, en(-.17, 3.36), en(.17, 3.36), (0, -.5, 1), .07, .014, 'pasa'); p.asa(P, en(0, 3.05), en(0, 2.72), (0, -1, .3), .07, .014, 'pasa'); p.asa(P, en(-.66, 2.31), en(-.66, 2.01), (0, -1, 0), .06, .013, 'pasa')
        for x in (-.245, .245):
            for z in (2.32, 2.265, 1.61): P.viga(en(x-.16, z, .006), en(x+.16, z, .006), .022, .020, (0, -1, 0), 'azul' if z < 1.8 else 'caja', 0)
        p.r_frente(o, FR, 'ala', 0, 2.09, 0); p.r_frente(o, FR, 'num', 0, 1.885, 0)
        # ---- manga gruesa del mando multiple
        q = en(-1.12, 1.50, .02); P.box(q+V((-.09, -.05, -.05)), q+V((.09, .05, .06)), 'negro_b', .01 if d1 else 0); P.tube([q+V((0, -.06, -.02)), q+V((.01, -.13, -.30)), q+V((.04, -.12, -.95)), q+V((.12, -.16, -1.14)), q+V((.24, -.12, -1.02)), q+V((.22, .02, -.82))], .030, 8 if d1 else 5, 'goma', bend=.12, seg=4 if d1 else 2)
        P.box((-.30, y(.40), .92), (.30, y(.50), 1.20), 'negro_b', .01 if d1 else 0); P.lathe((.30, y(2.15), 4.07), (0, 0, 1), [(.05, 0), (.05, .05), (.03, .08), (.045, .16), (0, .17)], 10, 'negro')
    else: p.r_frente(o, FR, 'ala', 0, 2.09, 0)
    p.husillo(P, y(.41), 1.05, 'negro')
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        S = p.S_(o, s, CAJA); X = (s, 0, 0)
        for e in (0, 1):
            f = (lambda d: L-d) if e else (lambda d: d); r = lambda a, c: (min(f(a), f(c)), max(f(a), f(c)))
            a, c = r(4.84, 5.90); p.lamas(o, s, a, c, 3.385, 3.915, 20 if d1 else 9, 'rejo', CAJA, 'reja_o', vertical=True, marco_='gris')
            for k in (0, 2): a, c = r(*LA[k:k+2]); p.lamas(o, s, a, c, 3.385, 3.86, 16 if d1 else 8, 'rejo', CAJA, 'reja_o', vertical=True, marco_='gris'); p.lamas(o, s, a, c, 2.475, 3.10, 13 if d1 else 7, 'rejb', CAJA, 'reja_o', vertical=True, marco_='caja')
            if d2:
                a, c = r(*PV)
                for z in (2.62, 2.78, 2.94): P.box(S(a+.03, z-.012, -.02), S(c-.03, z+.012, .012), 'alum', 0)
                P.tube([(s*1.36, Y(f(5.6)), .90), (s*1.38, Y(f(5.75)), .60), (s*1.30, Y(f(5.55)), .50)], .02, 5, 'goma', bend=.06)
        d2 and [p.canalon(o, s, 3.12+k*(L-7.0), 3.92+k*(L-7.0), 3.262, CAJA, 'caja', .022, .018) for k in (0, 1)]
        p.canalon(o, s, 2.05, L-2.05, 3.985, CAJA, 'techo', .018, .022)
    P.box((-1.44, Y(5.62), .55), (1.44, Y(L-5.62), .60), 'bajos', 0); P.box((-1.30, Y(6.0), .36), (1.30, Y(L-6.0), .56), 'bajos', 0); P.box((-1.44, Y(D-.1), 1.26), (1.44, Y(L-D+.1), 1.36), 'bajos', 0)
    for e in (1, -1): P.box((-1.45, e*(L/2-5.66)-.03, .56), (1.45, e*(L/2-5.66)+.03, 1.3), 'bajos', 0)
def equipo(o):
    """trampillas y rejillas del techo, escapes y tapas"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); r = lambda a, c: (min(Y(f(a)), Y(f(c))), max(Y(f(a)), Y(f(c))))
        a, c = r(6.75, 9.0); P.prism([(-.78, 4.04), (-.70, 4.105), (.70, 4.105), (.78, 4.04)], 'y', a, c, 'techo', .008 if d1 else 0)
        if d2:
            for q in (r(6.85, 7.82), r(7.93, 8.90)): P.box((-.60, q[0], 4.10), (.60, q[1], 4.112), 'reja_o', 0); [P.box((x-.012, q[0]+.02, 4.108), (x+.012, q[1]-.02, 4.135), 'rejo', 0) for x in np.linspace(-.55, .55, 12 if d1 else 6)]; [P.box((-.62, y_-.02, 4.10), (.62, y_+.02, 4.14), 'techo', 0) for y_ in q]
        for d in (4.55, 6.20): a, c = r(d-.17, d+.17); P.box((-.42, a, 4.05), (.42, c, 4.14), 'negro_b', .012 if d1 else 0); P.box((-.52, a-.05, 4.155), (.52, c+.05, 4.18), 'negro_b', 0); d2 and [P.box((x-.02, a+.02, 4.13), (x+.02, c-.02, 4.16), 'negro_b', 0) for x in (-.38, .38)]
        a, c = r(3.0, 3.62); P.prism([(-.46, 4.06), (-.40, 4.135), (.40, 4.135), (.46, 4.06)], 'y', a, c, 'gris', .01 if d1 else 0); d2 and [p.asa(P, (s*.25, Y(f(5.4)), 4.09), (s*.55, Y(f(5.4)), 4.06), (0, 0, 1), .05, .01, 'techo') for s in (1, -1)]
def bogie(P):
    """bogie de bastidor interior: por fuera se ven las ruedas, la barra baja y las piezas del centro"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; A = (-1.6, 1.6); r = RR; par = b.par
    b.traviesas(P, (-.55, .55), .42, .86, .70, .14); P.box((-.62, -2.25, .52), (-.50, 2.25, .80), 'bogie', bv); P.box((.50, -2.25, .52), (.62, 2.25, .80), 'bogie', bv); P.cyl((0, 0, .55), (0, 0, 1.24), .26, 16, 'hierro'); b.motores(P, A, r, (1, -1), .30)
    for s in (1, -1):
        P.prism([(-1.02, .60), (-.78, .43), (-.40, .36), (.40, .36), (.78, .43), (1.02, .60), (.92, .66), (.60, .52), (-.60, .52), (-.92, .66)], 'x', *par(s*.93, s*1.05), 'bogie', bv)
        P.box((s*1.02, -2.28, .165), (s*1.07, 2.42, .235), 'bogie', bv)
        if not d2: continue
        for y in A: P.lathe((s*.90, y, r), (s, 0, 0), [(.155, 0), (.155, .06), (.13, .085), (.05, .09), (0, .09)], 18, 'bogie'); P.box((s*1.015, y-.62, .15), (s*1.045, y+.62, .30), 'bogie', bv); [P.box((s*.90, y+e*.62, .15), (s*1.04, y+e*.70, .62), 'bogie', bv) for e in (1, -1)]; [P.prism([(y+e*(r+.05), .82), (y+e*(r+.16), .82), (y+e*(r+.14), .30), (y+e*(r+.045), .30)], 'x', *par(s*.74, s*.86), 'zapata', 0) for e in (1, -1)]
        P.cyl((s*.98, -.72, .52), (s*.98, -.72, .86), .165, 16, 'bogie', bev=.012 if d1 else 0); P.cyl((s*.98, -.36, .56), (s*.98, -.36, .82), .10, 14, 'bogie'); P.box((s*.88, .30, .56), (s*1.10, .72, .84), 'bogie', bv); P.cyl((s*1.05, .36, .62), (s*1.12, .36, .62), .06, 10, 'hierro'); P.cyl((s*1.05, .60, .72), (s*1.12, .60, .72), .05, 10, 'hierro'); b.tuberia(P, [(s*1.06, .74, .78), (s*1.06, 1.05, .90), (s*1.0, 1.3, .98)], .014); b.tuberia(P, [(s*1.08, .5, .84), (s*1.08, .5, 1.0), (s*1.02, .1, 1.05), (s*1.02, -.6, 1.02)], .013); P.cyl((s*1.06, .95, .72), (s*1.0, 1.52, .50), .022, 6, 'hierro'); b.amortiguador(P, (s*1.0, -1.10, .42), (s*1.0, -.95, .90), .035, 'bogie')
        for e in (1, -1): P.box((s*.72, e*2.26-.03, .06), (s*1.02, e*2.26+.03, .24), 'bogie', bv); P.tube([(s*.86, e*2.05, .95), (s*.86, e*2.12, .5), (s*.79, e*2.10, .10)], .022, 6, 'goma', bend=.1)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo(o)
    for s in (1, -1):
        g = (lambda d: d) if s < 0 else (lambda d: L-d); p.r_lado(o, s, 'ala', L/2, 2.03, CAJA); p.r_lado(o, s, 'nums', L/2, 1.715, CAJA)
        if o.d2: p.r_lado(o, s, 'pesos', g(6.75), 1.20, CAJA); p.r_lado(o, s, 'largo', g(L/2), 1.12, CAJA); p.r_lado(o, s, 'uic', g(4.35), 1.10, CAJA); p.r_lado(o, s, 'placa', g(4.32), 1.63, CAJA)
E2 = (-1.6, 1.6); BO = [NS(fn=bogie, y=-PIV/2, ejes=E2, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E2, r=RR, giro=True)]
U = m.Maquina('OSE_A411', 'modelos/locomotoras/ose_a411', AQUI+'/salida', H, L, W, ALTO, BO, dibuja, ze=1.05)
DATOS = dict(id='ose_a411', nombre='OSE serie A 411-430', tipo='diesel', potencia_kw=1986, esfuerzo_arranque_kn=240, velocidad_max_kmh=140, masa_t=81, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=1000000, alquiler_mensual=15000, mantenimiento_km=2.4, notas='Diésel-hidráulica griega: son las V 200.1 (221) de la DB, construidas por Krauss-Maffei entre 1962 y 1965, que los OSE compraron en 1989. El modelo es la A 420, en crema y azul océano con la rueda alada. Publicado: 18,44 m, 81 t, 2 700 CV, ruedas de 950 mm y 140 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/ose_a411', DATOS, VISTAS, 160)
