"""FS E.636 (E.636.131, castano e isabella): datos, textura y piezas propias. Comparte cabina y bogies con la E.424 (../../comun/italianas.py); lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de fotos de los dos costados, ajustando la camara con las cotas publicadas.
La caja son dos mitades unidas por un fuelle sobre el bogie central; aqui van fijas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt, italianas as it; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas; from italianas import F, W, D, ZB, ZL, ZC, K, EMP, RR, aa, fondo
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV, M = 18.250, 5.20, 9.125                                         # publicado: longitud y distancia entre pivotes; M: el centro
ISA, CAS = '#a27a5c', '#5e3429'; PR, ZP = 2.10, 1.80                    # isabella y castano; puerta: solo en el lado derecho junto a la cabina 1 (y en el izquierdo junto a la 2); alto del castano en la cabina
def pinta_frente(X, D_, Z, A):
    c = np.broadcast_to(A.C['isa'], X.shape+(3,)).copy(); r = np.full(X.shape, .40, np.float32); c = m.mix(c, A.C['gris'], aa(ZP-Z)); k = aa(Z-(ZC+.015)); c = m.mix(c, A.C['techo'], k); return c, r+.15*k, None
FR = it.frente(pinta_frente)
# ================= TEXTURA =================
JU = .13                                                                # medio ancho del fuelle
B0 = [(D+F, ZB), (2.42, ZB), (3.05, 1.05), (M-JU, 1.05)]; B1 = [(L-d, z) for d, z in B0[::-1]]
VEN = [3.08, 5.58, 8.03]; VEN += [L-d for d in VEN[::-1]]; RAN = [3.33, 4.46, 5.58, 6.70, 8.10]; RAN += [L-d for d in RAN[::-1]]; ZV = (3.045, 3.40)
def lado(A, i):
    A.banda(0, ZL, CAS); A.banda(ZC+.012, 9, '#604541', r=.55)
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); a, c = sorted((f(0), f(2.72))); A.rect(a, c, 0, ZP, CAS); A.linea([(f(2.62), ZL), (f(2.62), 3.40)], 2, -.6); A.linea([(f(2.72), ZL), (f(M), ZL)], 2, -.7); A.linea([(f(2.72), ZL+.10), (f(M-JU), ZL+.10)], 1, .5)
    f = (lambda d: d) if i else (lambda d: L-d); A.linea([(f(PR-.33), ZB), (f(PR-.33), 1.69), (f(PR-.33), 3.40), (f(PR+.34), 3.40), (f(PR+.34), ZB)], 2, -.8)
    for q in VEN: A.chorro(q-.45, q+.45, 3.03, .7, .14)
    for q in RAN: A.chorro(q-.06, q+.06, 1.96, .5, .22)
    A.remaches((3.1, 1.08), (L-3.1, 1.08), .12, 1, .7)
def techo(A):
    for d in [*np.arange(2.62, M-.3, .93), *(L-np.arange(2.62, M-.3, .93))]: A.linea([(d, 0), (d, -1.9)], 2, -.7); A.remaches((d+.02, 0), (d+.02, -1.8), .07, 1, .7)
    for d in (2.95, L-2.95): A.chorro(d-1.9, d+1.9, 0, 1.6, .35)
CL = '#e9e7e0'
ROT = {'num': (1.02, .165, 'rojo_t', 420, letrero('636 - 131', CL, .82, .90, 'Sans-Bold', an=.74)), 'e': (.05, .075, 'rojo_t', 420, letrero('E', CL, .8, .9)), 'placa': (.38, .28, '#2b2523', 460, lineas(('BREDA', 'E 636  131', 'MILANO 1954'), '#b9ae98', .62, 'Sans-Bold', ('#8a7f6c', 3))), 'placa2': (.38, .28, '#2b2523', 460, lineas(('FERROVIE', 'DELLO', 'STATO'), '#b9ae98', .62, 'Sans-Bold', ('#8a7f6c', 3))), 'rap': (.24, .10, ISA, 420, letrero('21/65', '#d9a032', .8, .9, 'Sans-Bold', an=.8)),
    'pesos': (.40, .20, ISA, 460, lineas(('Peso reale  101 t', 'Peso frenato  78 t', 'Vel. mass. 110'), '#e0a83c', .66, 'Sans-Bold', ('#e0a83c', 2))), 'rev': (.52, .08, CAS, 460, letrero('Dep. Loc. PALERMO C.', '#dcd6cc', .72, .92))}
H = h.Hoja('T_FS_E636', AQUI+'/salida', L, (.40, 3.50), dict(isa=(ISA, .40, 0), gris=(CAS, .40, 0), techo=('#604541', .55, .05), panto=('#a83a28', .45, .2), bastidor=('#3d2a24', .6, .1), cofre=('#4a3029', .6, .1), bajos=('#33241f', .6, .1), faldon=('#241b18', .7, 0), interior=('#7d8069', .7, 0), rojo_t=('#c3281b', .38, 0), reja_o=('#0f0b0a', .8, 0), aislador=('#4a2a1e', .25, 0), lamag=('#54403b', .5, .1), oscuro=('#3a2c27', .6, .1), goma=('#4d3a30', .7, 0), muelle=('#3a2b26', .55, .3), fuelle=('#3c302c', .7, 0), topes=('#5c3b2f', .55, .1), rem=(ISA, .45, 0), hule=('#1f1d1c', .7, 0)), 'isa', lado, techo, frentes=dict(morro=(FR, 320)), rotulos=ROT, mugre=1.0, mugre_techo=1.2, polvo='#4a3a2c')
m.preparar(H); lamina, marco, rr = m.lamina, m.marco, m.rr
# ================= CAJA =================
def nicho(a, c, z0, z1, r=.03, col='negro', hondo=.05, borde=None, marco_='rem', ancho=.012): return lambda lv: Hueco(rr((a, z0), (c, z1), r if lv < 2 else 0, 2), 'nicho', marco_, ancho, .005, hondo, col, borde or col)
HU = []
for i in (0, 1):
    f = (lambda d: L-d) if i == 0 else (lambda d: d); g = (lambda d: d) if i == 0 else (lambda d: L-d); w = [ventana(q-.45, q+.45, *ZV, .02, clase='ciega', marco='rem', ancho=.016) for q in VEN]+[nicho(q-.045, q+.045, 1.965, 2.405, .045, 'negro', .06) for q in RAN]
    HU.append(w+[ventana(*sorted((g(1.71), g(2.27))), 2.76, 3.36, .04, marco='rem', ancho=.018), ventana(f(PR)-.235, f(PR)+.235, 2.79, 3.345, .02, marco='rem', ancho=.018), nicho(f(PR)-.19, f(PR)+.19, 1.44, 1.62, .07, marco_='inox'), nicho(f(PR)-.19, f(PR)+.19, 1.08, 1.26, .07, marco_='inox')])
parte = lambda a, c: [[q for q in w if a < (lambda y: (min(y)+max(y))/2)([v[0] for v in q(0).poly]) < c] for w in HU]
CAJAS = [m.Cuerpo(K, F+D, M-JU, ZC+.06, B0, parte(0, M), forros=((F+D, 2.60, 1.9, 3.42),), tapas=(None, 'fuelle')), m.Cuerpo(K, M+JU, L-F-D, ZC+.06, B1, parte(M, L), forros=((L-2.60, L-F-D, 1.9, 3.42),), tapas=('fuelle', None))]
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; ma = dict(marco='rem', ancho=.022, hondo=.006, alto=.004); m.pon_frente(o, FR, dict(luna=ma, cent=ma), 'morro', F, 1.95); m.cabina(o, F+.70, 2.56, 1.70, w=1.37, zc=3.42, dt=.30, kt=.84); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, F-o.E1, 0))
    for s in (1, -1):
        p.baranda(o, FR, F, (s*.44, s*1.32), 2.555, .06, .013, 'topes'); d2 and p.limpia(o, FR, F, (s*1.16, 2.66), (s*.98, 2.80), .42, s*62, e=.03, col='topes')
        c = V((s*.84, y(F+fondo(.84, 1.57))-.20, 1.57)); P.cyl(c+V((0, -.005, 0)), c+V((0, .32, 0)), .135, 20 if d1 else 10, 'gris', bev=.012 if d1 else 0); p.faro(o, c, (0, -1, 0), .112, 0, 'inox', None)
        d1 and [P.cyl(en(s*x, z, 0), en(s*x, z, .05), .012, 7, 'topes') for x, z in ((.385, 3.44), (1.09, 3.44), (.36, 2.62), (1.17, 2.62))]
        if d2: P.box((s*.60-.03, y(F-.03), ZL), (s*.60+.03, y(F-.02), ZL+.15), 'inox', .004)
        # ---- pasamanos de las esquinas y escalera
        x = s*1.21; P.tube([(x, y(.60), ZL-.12), (x, y(.60), 2.08), (x, y(.84), 2.08), (x, y(.84), ZL)], .017, 8 if d1 else 4, 'topes', bend=.10, seg=4 if d1 else 1) if d2 else None
        if d2: p.asa(P, V((s*1.40, y(1.02), 1.24)), V((s*1.40, y(1.02), 2.02)), (s, -.35, 0), .10, .016, 'topes')
        it.escala(o, s, .74, 1.16, 1.335, (.40, .77), 1.0)
        if d2: P.box((s*1.24, y(.74), 1.075), (s*1.46, y(1.16), 1.105), 'oscuro', 0); P.box((s*1.24, y(.76), .96), (s*1.31, y(1.14), 1.075), 'negro', 0); P.prism([(y(.66), .96), (y(.74), .96), (y(.66), .12), (y(.60), .10)], 'x', *b.par(s*1.26, s*1.30), 'oscuro')
        p.tope(P, s*.925, y(F-.03), y(0), 1.05, .235, 'topes')
        if d2:
            for x, z in ((.36, .74), (.62, .70)): p.manga(P, s*x, y(F-.04), z, .40, lado=s, grifo='topes')
            P.tube([(s*1.16, y(F-.10), 1.50), (s*1.16, y(F-.12), 1.18), (s*1.12, y(F-.15), .75), (s*1.04, y(F-.17), .40), (s*.90, y(F-.17), .38), (s*.80, y(F-.12), .58), (s*.82, y(F), .74)], .028, 8 if d1 else 5, 'goma', bend=.12); P.cyl((s*1.16, y(F-.10), 1.36), (s*1.16, y(F-.10), 1.62), .05, 12, 'topes', bev=.008 if d1 else 0); P.box((s*1.16-.04, y(F-.10), 1.40), (s*1.16+.04, y(F), 1.46), 'topes', 0)
        d2 and p.canalon(o, s, F+D+.0, 2.62, 3.545, col='techo', a=-.02, h=.02)
    # ---- traviesa roja y enganche
    P.box((-1.215, y(F-.035), .60), (1.215, y(F+.06), ZL-.012), 'rojo_t', 0); P.box((-1.20, y(F+.02), .52), (1.20, y(F+.20), .62), 'bastidor', 0); p.rotulo(P, 'num', V((.05, y(F-.035)-(.003 if d2 else .01), 1.225)), (1, 0, 0), (0, 0, 1), (0, -1, 0)); d2 and p.rotulo(P, 'e', V((-.50, y(F-.035)-.003, 1.18)), (1, 0, 0), (0, 0, 1), (0, -1, 0)); p.husillo(P, y(F-.04), 1.05, 'topes')
    # ---- lado de la puerta
    S = p.S_(o, -1); p.puerta(o, -1, PR, .60, 1.70, 3.395, None, (.235, 2.79, 3.345), .04, 'negro', True, umbral='gris', sentido=1); it.escala(o, -1, PR-.29, PR+.29, 1.50, (.44, .74), .90)
    if d2:
        for k in (-.37, .37): p.asa(P, S(PR+k, 1.02), S(PR+k, 2.90), (-1, 0, 0), .06, .0155, 'topes')
        for z in (1.44, 1.08): P.box(S(PR-.18, z-.012, -.05), S(PR+.18, z+.016, .075), 'oscuro', 0)
    p.r_lado(o, -1, 'rev', 1.42, 1.30) if d2 else None
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s); g = (lambda d: d) if s > 0 else (lambda d: L-d)
        for a, c in ((2.62, M-JU), (M+JU, L-2.62)): p.canalon(o, s, a, c, ZC-.006, col='techo', a=.018, h=.016) if d2 else None
        p.r_lado(o, s, 'pesos', g(L-3.05), 1.62); p.r_lado(o, s, 'rap', g(4.20), 2.66)
        for k, q in (('placa', 4.0), ('placa2', 4.40)): p.placa(o, k, S(g(q), 2.89), (0, s, 0), (0, 0, 1), X, .008, 'oscuro', .006)
        if d2:
            for q, e in ((6.12, 1), (L-6.12, -1)): P.prism([(Y(q), 3.08), (Y(q)+e*.11, 3.19), (Y(q), 3.34)], 'x', *b.par(s*(W+.001), s*(W+.03)), 'rem', 0); d1 and P.cyl(S(q+e*.03, 3.0, .015), S(q+e*.03, 3.12, .015), .008, 6, 'oscuro')
            for q in RAN: P.box(S(q-.17, 1.935, -.002), S(q+.05, 1.955, .03), 'rem', 0)
            for a, c in ((3.1, M-.35), (M+.35, L-3.1)): P.tube([(s*1.44, Y(a), 1.02), (s*1.44, Y(c), 1.02)], .016, 6, 'topes')
            for q in (3.35, 8.4, 9.9, 14.2): P.box((s*1.33, Y(q)-.05, .86), (s*1.45, Y(q)+.05, 1.0), 'cofre', .012 if d1 else 0); P.cyl((s*1.40, Y(q)+.13, .84), (s*1.40, Y(q)+.13, 1.0), .055, 10, 'cofre', bev=.012 if d1 else 0); d1 and P.tube([(s*1.40, Y(q), .86), (s*1.36, Y(q)-.02, .62), (s*1.25, Y(q)-.14, .48), (s*1.15, Y(q)-.2, .62)], .015, 6, 'cable', bend=.06)
            for e in (1, -1) if d1 else (): P.tube([(s*1.38, Y(M+e*.62), 1.03), (s*1.42, Y(M+e*.42), .78), (s*1.42, Y(M), .70), (s*1.42, Y(M-e*.40), .82), (s*1.38, Y(M-e*.5), 1.03)], .022, 6, 'cable', bend=.12)
    for a, c in ((2.9, M-JU), (M+JU, L-2.9)): P.box((-1.30, Y(a), .98), (1.30, Y(c), 1.06), 'bastidor', 0)
    # ---- fuelle entre las dos mitades
    q = [(-1.40, 1.44), (-1.40, 3.40), (-1.33, 3.52), (-1.08, 3.62), (-.60, 4.12), (.60, 4.12), (1.08, 3.62), (1.33, 3.52), (1.40, 3.40), (1.40, 1.44)]; P.prism(q, 'y', Y(M-JU-.01), Y(M+JU+.01), 'fuelle')
    if d1: [P.prism([(x*1.018, z*1.004) for x, z in q], 'y', Y(M+k)-.014, Y(M+k)+.014, 'fuelle') for k in (-.08, 0, .08)]
    for s in (1, -1): d2 and [P.box((s*1.30, Y(M+e*JU)-.012, 1.05), (s*(W+.004), Y(M+e*JU)+.012, 3.40), 'rem' if e else 'oscuro', 0) for e in (-1, 1)]; P.box((s*1.10, Y(M-JU), 1.10), (s*1.38, Y(M+JU), 1.47), 'hule', 0)
def equipo_techo(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; T = 4.20; z0 = 3.70
    for e in (0, 1):                                                     # sobretecho en dos mitades, con sus tapas de aireacion
        f = (lambda d: L-d) if e else (lambda d: d); q0 = [V((-1.12, Y(f(4.95)), z0)), V((1.12, Y(f(4.95)), z0)), V((1.12, Y(f(M-JU)), z0)), V((-1.12, Y(f(M-JU)), z0))]; q1 = [V((-.56, Y(f(5.18)), T)), V((.56, Y(f(5.18)), T)), V((.56, Y(f(M-JU)), T)), V((-.56, Y(f(M-JU)), T))]; q0, q1 = (q0, q1) if not e else (q0[::-1], q1[::-1]); P.loft([q0, q1], 'techo'); it.tapa(o, *sorted((f(5.10), f(8.92))), T)
    if not d2: return
    for s in (1, -1):
        for e in (0, 1): f = (lambda d: L-d) if e else (lambda d: d); u = sorted((Y(f(2.45)), Y(f(4.95)))); P.tube([(s*1.16, u[0], 3.82), (s*1.16, u[1], 3.82)], .016, 6, 'topes'); [P.box((s*1.145, y_-.014, 3.67), (s*1.175, y_+.014, 3.82), 'topes', 0) for y_ in np.linspace(u[0]+.02, u[1]-.02, 5 if d1 else 2)]
    for e in (1, -1):
        f = lambda d: Y(d if e > 0 else L-d)
        for x in (-.13, .13): p.bocina(P, x*e, f(1.28), 3.80, .34 if x < 0 else .26, .06, -e, 'negro', .08)
        p.silbato(P, .92*e, f(1.86), 3.745, 'laton'); p.antena(P, -.5*e, f(1.6), 3.78, .2, 'topes')
        for x in (.32, -.32): p.barra_techo(P, [(x, f(q)) for q in (4.40, 5.02)], 3.80, .32, 'cobre', .013, .055)
        p.cable(P, [(.32, f(4.40), 4.12), (.52, f(4.2), 4.22), (.56, f(3.65), 4.16), (.45, f(3.4), 4.24)], .022, 'cable'); p.cable(P, [(-.32, f(4.40), 4.12), (-.5, f(4.25), 4.24), (-.58, f(3.7), 4.17), (-.45, f(3.45), 4.24)], .022, 'cable')
def dibuja(o): [m.cuerpo(o, c) for c in CAJAS]; m.extremos(o, extremo); costados(o); equipo_techo(o)
PANT = pt.Rombo(ab=.55, l1=1.42, l2=1.66, za=.40, w0=.56, w1=.60, w2=.36, col='panto', base=1.0, ais=.20, plegado=4, rais=.12, tubo=1.5)
E = (-EMP/2, EMP/2); BG = it.bogie(True); BO = [NS(fn=BG, y=-PIV, ejes=E, r=RR, giro=False), NS(fn=BG, y=0, ejes=E, r=RR, giro=False), NS(fn=BG, y=PIV, ejes=E, r=RR, giro=True)]
U = m.Maquina('FS_E636', 'modelos/locomotoras/fs_e636', AQUI+'/salida', H, L, W, 3.83, BO, dibuja, pantos=[NS(tipo=PANT, d=2.97, z=3.80, giro=False, alzado=False), NS(tipo=PANT, d=L-2.97, z=3.80, giro=True, alzado=True)], ze=1.05)
DATOS = dict(id='fs_e636', nombre='FS E.636', tipo='electrica', potencia_kw=2100, esfuerzo_arranque_kn=226, velocidad_max_kmh=110, masa_t=101, longitud_m=L, distancia_pivotes_m=2*PIV, bogies_m=[-PIV, 0, PIV], radio_rueda_m=RR, precio_compra=900000, alquiler_mensual=13500, mantenimiento_km=1.9, notas='Locomotora italiana articulada de tres bogies, 469 unidades entre 1940 y 1962; el modelo es la E.636.131, en castaño e isabella. Publicado: 18,25 m, 101 t, 2 100 kW, ruedas de 1 250 mm y 110 km/h. La caja de la real se articula sobre el bogie central; la del modelo es rígida. El esfuerzo de arranque es una estimación. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/fs_e636', DATOS, VISTAS, 150)
