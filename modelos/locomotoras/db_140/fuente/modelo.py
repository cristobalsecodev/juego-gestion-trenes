"""DB serie 140, antes E 40 (E 40 128 en verde botella): datos, textura y piezas propias. Lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, F, W, PIV, EMP, RR = 16.490, .62, 1.500, 7.90, 3.40, .625          # publicado: longitud, pivotes, empate y ruedas; el resto, medido en foto
D, ZF, ZC = .90, 1.70, 3.40                                            # fin del frente; franja blanca; arranque del techo
K = [(W, .92), (W, ZC)]+m.arco([(W, ZC), (1.47, 3.56), (1.20, 3.70), (.62, 3.815), (0, 3.845)], .30, 4)[1:]
PU, AN, ZP = F+1.97, .62, (1.76, 3.36)                                 # puertas: centro, ancho, altos
VERDE = '#274e34'
# ================= FRENTE =================
fondo = lambda x, z: .055*np.abs(x)**2+.045*np.clip(z-1.74, 0, None)+.12*np.clip(z-2.64, 0, None)
LUNA = m.arco([(.70, 2.76), (.17, 2.765), (.165, 3.10), (.17, 3.345), (.70, 3.355), (1.20, 3.33), (1.225, 3.05), (1.215, 2.79), (.70, 2.76)], [0, .10, 0, .10, 0, .11, 0, .11, 0], 5)[:-1]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def pinta_frente(X, D_, Z, A):
    c = np.broadcast_to(A.C['verde'], X.shape+(3,)).copy(); r = np.full(X.shape, .34, np.float32); c = m.mix(c, A.C['negro_'], aa(ZF-Z)); c = m.mix(c, A.C['blanco_p'], aa(Z-ZF)*aa(ZF+.035-Z)); k = aa(Z-(ZC+.02)); c = m.mix(c, A.C['techo'], k); return c, r+.12*k, None
FR = m.Frente(K, D, fondo, radio=((.40, .40), (.30, .52)), regiones=dict(luna=LUNA), pintura=pinta_frente, relieve=[([(-1.5, 1.225), (1.5, 1.225)], False, 2)])
# ================= TEXTURA =================
B0 = [(D+F, .92), (1.62, .925), (1.95, .97), (2.30, 1.055), (2.75, 1.10), (3.6, 1.125), (L/2, 1.15)]; BORDE = B0+[(L-d, z) for d, z in B0[-2::-1]]
def lado(A, i):
    A.banda(0, ZF, h.PAL['negro'][0], r=.42); A.banda(ZF, ZF+.035, '#e9e8e2'); A.banda(ZC+.02, 9, '#8f9394', r=.45)
    for d in (F+1.45, 4.35, 6.35, L/2, L-6.35, L-4.35, L-F-1.45): A.linea([(d, ZF+.04), (d, 2.70)], 1, -.5)
    for e in (0, 1):
        f = (lambda d: L-d) if e else (lambda d: d); A.linea([(f(PU-AN/2-.05), .9), (f(PU-AN/2-.05), ZF)], 2, -.7); A.linea([(f(PU+AN/2+.05), .9), (f(PU+AN/2+.05), ZF)], 2, -.7)
    for a, c in REJ: A.chorro(a, c, 2.72, .75, .16)
    A.remaches((F+D, ZF-.03), (L-F-D, ZF-.03), .16, 1, .8)
def techo(A):
    for d in np.arange(2.2, L-2, 1.36): A.linea([(d, 0), (d, -1.9)], 2, -.8); A.remaches((d+.02, 0), (d+.02, -1.8), .07, 1, .7)
    A.chorro(5.0, 6.2, 0, 1.5, .25)
def r_db(im, Dr, e):
    w, t = im.size; q = '#b9bbb6'; Dr.rounded_rectangle((3, 3, w-4, t-4), 16, fill=(24, 24, 26), outline=(185, 187, 182), width=5); Dr.rounded_rectangle((16, 16, w-17, t-17), 9, outline=(185, 187, 182), width=4); h.texto(im, w/2, t*.72, 'DB', t*.46, q, b='Sans-Bold', an=.86, centro=True)
ROT = {'num': (.86, .165, '#17181a', 460, letrero('E 40 128', '#e6e6e0', .74, .87)), 'numl': (.56, .125, '#17181a', 460, letrero('E 40 128', '#dcdcd6', .74, .87)), 'db': (.36, .36, 'verde', 460, r_db), 'c1': (.11, .17, 'verde', 460, letrero('1', '#e2e2da', .86, .92, 'Sans-Regular')), 'c2': (.13, .17, 'verde', 460, letrero('2', '#e2e2da', .86, .92, 'Sans-Regular')),
    'krauss': (.26, .20, '#17181a', 460, lineas(('KRAUSS', 'MAFFEI', 'MÜNCHEN'), '#cfd0ca', .66, 'Sans-Bold', ('#9a9b96', 2))), 'siemens': (.20, .20, '#17181a', 460, lineas(('  S', 'SIEMENS', '1959'), '#cfd0ca', .66, 'Sans-Bold', ('#9a9b96', 2))), 'pesos': (.50, .20, '#1c1d1f', 460, lineas(('83,0 t   Br.-Gew. P 77 t', 'LüP 16,49 m   KE-GPR·E', 'Untersuchung Mü-Freimann'), '#c9cac4', .62)), 'epi': (.20, .07, '#1c1d1f', 460, letrero('REV 15.05.59', '#c9cac4', .6, .8, 'Sans-Regular'))}
PASO = 11.3; T_ = lambda t: PU+PASO*t; REJ = [(T_(a), T_(c)) for a, c in ((.068, .165), (.197, .292), (.325, .4195), (.5805, .675), (.708, .803), (.835, .932))]; VEN = (T_(.4535), T_(.5465)); ZR = (2.74, 3.33)
H = h.Hoja('T_DB_140', AQUI+'/salida', L, (.80, 3.50), dict(verde=(VERDE, .34, 0), negro_=('#1c1d1f', .42, 0), techo=('#8f9394', .45, .1), panto=('#9c2226', .42, .1), bastidor=('#2b2b2b', .7, .1), cofre=('#343536', .6, .2), faldon=('#1f2021', .7, 0), interior=('#a9ad92', .7, 0), lama=('#e2e4e0', .4, 0), aislador=('#4a2f26', .25, 0), puerta=(VERDE, .36, 0)), 'verde', lado, techo, frentes=dict(morro=(FR, 330)), rotulos=ROT, mugre=.75, mugre_techo=1.3)
m.preparar(H); lamina, marco, rr = m.lamina, m.marco, m.rr
# ================= CAJA =================
def nicho(d): return lambda lv: Hueco(rr((d-AN/2+.02, 1.38), (d+AN/2-.02, ZF-.03), .03 if lv == 0 else 0, 2), 'nicho', 'negro', .012, .004, .16, 'negro')
HU = [ventana(PU-.20, PU+.20, 2.72, 3.31, .12), ventana(*VEN, *ZR, .09, clase='ciega', marco='mampara'), ventana(L-PU-.20, L-PU+.20, 2.72, 3.31, .12), nicho(PU), nicho(L-PU)]+[(lambda a, c: lambda lv: Hueco(rr((a, ZR[0]), (c, ZR[1]), .09 if lv < 2 else 0, 3), 'nicho', 'lama', .020, .008, .045, 'lama' if lv == 2 else 'reja_o', 'lama'))(a, c) for a, c in REJ]
CAJA = m.Cuerpo(K, F+D, L-F-D, ZC+.12, BORDE, (HU, HU), forros=((F+D, 3.05, 1.80, 3.45), (L-3.05, L-F-D, 1.80, 3.45)))
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; m.pon_frente(o, FR, dict(luna=dict(marco='goma', ancho=.026, hondo=.012, alto=.010)), 'morro', F, 1.85); m.cabina(o, F+.55, 3.05, 1.76, zc=3.42); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, F-o.E1, 0)); y = o.Y
    for s in (1, -1): p.faro(o, en(s*1.10, 1.99, -.01), (s*.10, -1, .02), .098, .085, 'alu', 'verde'); p.limpia(o, FR, F, (s*.52, 2.735), (s*.84, 2.98), .46, s*-50)
    c = en(0, 3.60, .02); P.cyl(c+V((0, .30, .02)), c+V((0, -.03, .0)), .135, 22, 'techo'); p.faro(o, c+V((0, -.03, 0)), (0, -1, .03), .100, .02, 'alu', 'techo'); p.placa(o, 'num', en(0, 2.02, .004), (1, 0, 0), (0, .04, 1), (0, -1, .04), .014, 'negro')
    if d2:
        p.baranda(o, FR, F, (-1.47, 1.47), 2.655, .022, .011, 'verde'); xs = np.linspace(-1.46, 1.46, 15 if d1 else 7); [P.viga(en(a, 1.755, .006), en(c_, 1.755, .006), .028, .026, (0, 0, 1), 'verde', 0) for a, c_ in zip(xs, xs[1:])]          # vierteaguas del bajo de la chapa verde
        P.box(en(-.02, 2.38, .0)-V((.045, .035, .06)), en(-.02, 2.38, 0)+V((.045, 0, .06)), 'blanco_p', .01); lamina(P, [en(-.045+a, 2.38+q, .042) for a, q in ((0, -.05), (.05, -.05), (.05, -.015), (0, -.015))], 'rojo_p', (0, -1, 0))
        for s, x0, x1 in ((-1, 1.05, .45),): P.box(en(s*x0, 1.46, 0)-V((0, .16, .012)), V((s*x1, en(s*x1, 1.46).y+.02, 1.472)), 'blanco_p', .004)          # estribo de la testera
        p.asa(P, en(1.15, 2.55, 0), en(1.15, 2.55, 0), (0, -1, 0)) if False else None
    # ---- traviesa de topes, enganche y mangas
    P.box((-1.40, y(F+.03), .74), (1.40, y(F+.32), 1.21), 'negro', .012 if d1 else 0); P.prism([(y(F+.02), .92), (y(F+.02), .60), (y(F+.40), .60), (y(F+.9), .92)], 'x', -.55, .55, 'bastidor')
    for s in (1, -1):
        p.tope(P, s*.98, y(F+.03), y(0), 1.05, .235, 'negro')
        for x, lado_, g in ((.34, 1, 'rojo_p'), (.50, 1, 'rojo_p')) if d2 else (): p.manga(P, s*x, y(F+.02), .84, .42, lado=s*lado_, grifo=g)
        p.quitapiedras(P, y(F+.42), 1.02, .13, .80, 'negro', .10, s > 0)
    p.husillo(P, y(F+.03), 1.04); p.toma_calefaccion(P, 1.02*(1 if i == 0 else 1), y(F+.0)+.02, 1.36, .78, -1)
    # ---- techo de la cabina: deposito de la bocina, silbato y antena
    e = 1 if i == 0 else -1; P.lathe((e*.36, y(F+1.55), 3.98), (0, -1, 0), [(0, 0), (.09, .01), (.125, .05), (.125, .62), (.105, .63), (.095, .55), (0, .54)], 20, 'techo'); d2 and P.lathe((e*.36, y(F+1.02), 3.98), (0, -1, 0), [(.092, 0), (.060, .05), (0, .055)], 16, 'rojo_p'); d2 and [P.box((e*.36-.10, y(F+q)-.02, 3.76), (e*.36+.10, y(F+q)+.02, 3.90), 'techo', 0) for q in (1.05, 1.42)]; p.silbato(P, -e*.62, y(F+.95), 3.76, 'laton')
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s)
        for q, e in ((PU, 1), (L-PU, -1)):
            p.puerta(o, s, q, AN, *ZP, None, (.20, 2.72, 3.31), .05, 'negro', True, umbral=None, sentido=-e if s > 0 else -e)
            if d2:
                for k in (-1, 1): p.asa(P, S(q+k*(AN/2+.065), 1.36), S(q+k*(AN/2+.065), 3.0), X, .052, .0145, 'blanco_p')
                P.box(S(q-AN/2+.02, 1.372, -.15), S(q+AN/2-.02, 1.392, .028), 'negro', 0); P.box(S(q-AN/2+.02, 1.370, .028), S(q+AN/2-.02, 1.394, .034), 'blanco_p', 0)
            p.r_lado(o, s, 'c1' if e > 0 else 'c2', q-e*.62, 3.07)
        for a, c in REJ: d2 and p.lamas(o, s, a+.012, c-.012, ZR[0]+.012, ZR[1]-.012, 13, 'lama', hondo=.040, vuelo=.030, ancho=.50)
        c = sum(VEN)/2; d2 and P.box(S(c-.014, ZR[0], -.004), S(c+.014, ZR[1], .006), 'mampara', 0); p.canalon(o, s, F+D-.1, L-F-D+.1, ZC+.03, col='techo', a=.022, h=.026) if d2 else None
        p.placa(o, 'db', S(L/2, 2.40), (0, s, 0), (0, 0, 1), X, .016, 'negro', .004); p.placa(o, 'numl', S(L/2, 1.545), (0, s, 0), (0, 0, 1), X, .010)
        if d2: p.placa(o, 'siemens', S(PU+.62 if s > 0 else L-PU-.62, 1.53), (0, s, 0), (0, 0, 1), X, .006); p.placa(o, 'krauss', S(PU+.90 if s > 0 else L-PU-.90, 1.53), (0, s, 0), (0, 0, 1), X, .006); p.r_lado(o, s, 'pesos', L-PU-1.05 if s > 0 else PU+1.05, 1.50); p.r_lado(o, s, 'epi', L/2+1.7*s, 1.26)
        if d2: P.box(S(F+D, ZF+.036, -.004), S(L-F-D, ZF+.060, .014), 'verde', 0)          # reborde de la chapa verde sobre la negra
    # ---- cofres entre bogies
    p.cofre(P, (-1.40, Y(L/2-1.15), .50), (1.40, Y(L/2+1.15), 1.13), 'cofre', (.70, .95)); P.box((-1.2, Y(5.9), .98), (1.2, Y(L-5.9), 1.16), 'bastidor', 0)
    if d2:
        for s in (1, -1): [P.bolt((s*1.40, Y(L/2-1.05+k*.262), .56), (s, 0, 0), .017, 'cofre') for k in range(9)] if d1 else None; p.deposito(P, (s*.95, Y(L/2-1.95), .84), (s*.95, Y(L/2-1.22), .84), .17, 'cofre'); P.cyl((s*1.28, Y(L/2+1.30), .92), (s*1.28, Y(L/2+1.30), 1.08), .045, 10, 'rojo_p')
def equipo_techo(o):
    """del lado de la cabina 1 a la 2: pantografo, disyuntor, caja de rejillas, carenado largo y pantografo"""
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; zt = 3.80; p.cajon(P, Y(6.25), Y(7.60), .80, zt-.08, 4.13, 'techo', .62, .10, .04, lamas=.075); p.cajon(P, Y(7.62), Y(11.35), .82, zt-.08, 4.18, 'techo', .60, .12, .45, nervios=6 if d2 else 0)
    if not d2: P.box((-.5, Y(5.15), zt), (.5, Y(5.95), 4.25), 'cofre', 0); return
    p.disyuntor(P, -.34, Y(5.62), zt, 'cofre', 'panto'); p.barra_techo(P, [(.40, Y(5.15)), (.40, Y(5.75))], zt-.02, .30, 'panto', .020); p.barra_techo(P, [(.95, Y(5.2)), (.95, Y(7.4)), (.95, Y(9.4)), (.95, Y(11.45))], 3.70, .30, 'cobre', .014, .050); p.cable(P, [(.40, Y(5.15), 4.09), (.10, Y(4.95), 4.13), (-.10, Y(4.55), 4.12)], .014); p.cable(P, [(.95, Y(11.45), 4.02), (.6, Y(11.75), 4.10), (.2, Y(11.95), 4.12)], .014); p.cable(P, [(.95, Y(5.2), 4.02), (.70, Y(5.2), 4.08), (.40, Y(5.2), 4.09)], .014); p.aislador(P, -.45, Y(11.62), zt-.02, .34, .085, 5)
    for s in (1, -1):                                                   # tubo de aire sobre soportes, a lo largo del techo
        z = 3.665; P.tube([(s*1.26, Y(3.0), z+.075), (s*1.26, Y(L-3.0), z+.075)], .013, 6 if d1 else 4, 'techo'); [P.box((s*1.26-.014, Y(q)-.014, z-.03), (s*1.26+.014, Y(q)+.014, z+.10), 'techo', 0) for q in np.arange(3.1, L-3, .42 if d1 else 1.26)]
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo_techo(o)
# ================= BOGIE =================
def bogie(P):
    d1, d2 = P.lv == 0, P.lv < 2; a = EMP/2; r = RR; bv = .012 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); b.larguero(P, s, [(-2.52, .74), (-2.52, .94), (-1.4, 1.0), (1.4, 1.0), (2.52, .94), (2.52, .74), (1.30, .70), (1.05, .46), (-1.05, .46), (-1.30, .70)], .96, 1.09, 'bastidor', .014)
        for y, e in ((-a, -1), (a, 1)): b.columnas(P, s, y, r, .98, 1.10); b.caja_grasa(P, s, y, r, 1.04, .20, .150, 'bastidor'); b.arenero(P, s, y+e*.42, y+e*.92, .50, .90, 1.05, 1.40, 'cofre', y+e*.70); d1 and b.tuberia(P, [(s*1.26, y, r+.12), (s*1.34, y-e*.20, r-.10), (s*1.28, y-e*.45, r-.12), (s*1.14, y-e*.62, r+.10)], .013)
        # ---- apoyo central: soporte, dos muelles cortos y la mensula que baja del bastidor de la caja
        P.box((s*1.05, -.34, .40), (s*1.42, .34, .50), 'bastidor', bv); P.box((s*1.05, -.26, .30), (s*1.36, .26, .41), 'bastidor', bv); [b.muelle(P, s*1.25, q, .52, .76, .115, .027, 3) for q in (-.155, .155)]; P.prism([(-.36, 1.12), (.36, 1.12), (.33, .90), (.24, .79), (-.24, .79), (-.33, .90)], 'x', *b.par(s*1.08, s*1.40), 'cofre', bv)
        if d2:
            b.amortiguador(P, (s*1.36, -.50, .40), (s*1.36, -.50, 1.08), .042, 'cofre'); b.amortiguador(P, (s*1.18, .52, .84), (s*1.18, 1.10, .84), .040, 'cofre'); P.box((s*1.10, .40, .80), (s*1.38, .62, 1.06), 'cofre', bv); P.cyl((s*1.40, .51, .93), (s*1.43, .51, .93), .05, 10, 'hierro')
            p.estribo(P, s, -a+.28, -a+.66, (.40, .80), 1.18, 1.44, 'negro', 'blanco_p', 1.10); P.viga((s*1.30, -.62, .52), (s*1.34, -.70, .30), .03, .012, X, 'rojo_p', 0); b.cilindro_freno(P, (s*1.18, .92, .62), (s*1.18, 1.18, .62), .10)
    b.traviesas(P, (-2.46, 2.46), .72, .92, 1.0); P.box((-1.0, -.42, .55), (1.0, .42, .92), 'bastidor', bv); P.cyl((0, 0, .9), (0, 0, 1.14), .22, 18, 'hierro'); b.zapatas(P, (-a, a), r); b.motores(P, (-a, a), r, (1, -1), .36)
    if d2: P.prism([(-1.05, .30), (-.55, .30), (-.40, .16), (-.45, .115), (-1.15, .115), (-1.20, .16)], 'x', *b.par(-1.06, -1.30), 'cofre', bv); P.box((-1.12, -.86, .28), (-1.24, -.74, .62), 'cofre', 0)          # iman del Indusi, solo a la derecha
PANT = pt.Rombo(ab=.42, l1=1.12, l2=1.47, za=.44, w0=.50, w1=.66, w2=.35, col='panto', base=.92, ais=.27, plegado=3, rais=.105)
E = (-EMP/2, EMP/2); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('DB_140', 'modelos/locomotoras/db_140', AQUI+'/salida', H, L, W, 3.845, BO, dibuja, pantos=[NS(tipo=PANT, d=3.95, z=3.79, giro=False, alzado=False), NS(tipo=PANT, d=L-3.95, z=3.79, giro=True, alzado=True)], ze=1.04)
DATOS = dict(id='db_140', nombre='DB serie 140 (E 40)', tipo='electrica', potencia_kw=3700, esfuerzo_arranque_kn=275, velocidad_max_kmh=110, masa_t=83, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=1100000, alquiler_mensual=17000, mantenimiento_km=2.1, notas='Locomotora alemana de mercancías de la familia unificada, 879 unidades entre 1957 y 1973; el modelo es la E 40 128 en su verde botella de origen. Publicado: 16,49 m, 83 t, 3 700 kW, 275 kN, ruedas de 1 250 mm y 110 km/h (100 hasta 1969). Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/db_140', DATOS, VISTAS, 150)
