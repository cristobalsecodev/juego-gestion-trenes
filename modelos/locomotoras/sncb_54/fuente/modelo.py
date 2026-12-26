"""SNCB serie 54 (5404, verde de origen con bandas amarillas): datos, textura y piezas propias. La caja, el morro y los bogies son los de las NOHAB (../../comun/nohab.py); lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de fotos de la 5404 y de una M61 de costado, ajustando la camara con las cotas publicadas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, nohab as n; from maquina import NS, V; from hoja import letrero, lineas; from nohab import W, D, ZL, K, RR
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV = 18.850, 10.300                                                  # publicado: longitud entre topes y entre pivotes
VER, AMA = '#173c33', '#edbb24'; NERV = (2.58, 2.27, 1.98, 1.66, 1.36)   # verde y amarillo de la SNCB; nervios del costado
ALTA, BAJA = (2.475, 2.705), (2.065, 2.205)                              # las dos bandas amarillas
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
arco = m.arco
B1 = [(3, ALTA[1])]+arco([(1.0, ALTA[1]), (.40, ALTA[1]), (.215, 2.30)], [0, .34, 0], 8)+arco([(.375, 2.30), (.47, ALTA[0]), (1.0, ALTA[0])], [0, .14, 0], 8)+[(3, ALTA[0])]          # banda alta: baja hasta el numero
B2 = [(3, BAJA[1])]+arco([(1.2, BAJA[1]), (.74, BAJA[1]), (.50, 1.70)], [0, .22, 0], 8)+[(.62, 1.70)]+arco([(.66, 1.72), (.86, BAJA[0]), (1.2, BAJA[0])], [0, .12, 0], 8)+[(3, BAJA[0])]
B3 = [(.52, 1.57), (.635, 1.53), (.40, 1.30)]; B4 = [(.18, 1.985), (.335, 1.985), (.115, 1.30), (.10, 1.30)]
def emblema(X, Z):
    """rueda alada"""
    x, z = np.abs(X), Z; r = np.hypot(X, Z-2.72); k = aa(.012-np.abs(np.hypot(X/.8, Z-2.72)-.098)); k = np.maximum(k, aa(.024-r)); a = np.arctan2(Z-2.72, X); k = np.maximum(k, aa(.006-np.abs(((a/(pi/4)+.5) % 1-.5)*(pi/4)*r))*(r < .10))
    for i, (z0, lar) in enumerate(((2.80, .46), (2.775, .41), (2.75, .35), (2.725, .28), (2.70, .20))): zc = z0+.16*np.clip((x-.09)/.38, 0, 1)**1.3-.0*i; k = np.maximum(k, aa(.0105-np.abs(z-zc-.0))*aa(x-.10)*aa(lar-x))
    return k
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .30, np.float32); x = np.abs(X); f = np.where(D_ > 1.6, 2., x); k = np.zeros(X.shape)
    for q in (B1, B2, B3, B4): k = np.maximum(k, n.en_poli(q, f, Z))
    k = np.maximum(k, aa(.022-np.abs(Z-1.262))); k = np.maximum(k, emblema(X, Z)*(D_ < 1.6)); c = m.mix(c, m.rgb(AMA), k.astype(np.float32)); return c, r, None
FR = n.morro(pinta)
# ================= TEXTURA =================
def lado(A, i):
    for z in (ALTA, BAJA): A.banda(*z, AMA, r=.30)
    A.banda(1.24, 1.284, AMA, r=.30); n.lado_comun(A, L, i, NERV)
CR = '#d9cfae'
ROT = {'num': (.70, .265, VER, 420, letrero('5404', CR, .84, .92, 'Sans-Regular', an=1.02)), 'numl': (.34, .11, VER, 420, letrero('5404', CR, .82, .92, 'Sans-Bold', an=.9)), 'fren': (.24, .13, '#ddd8c8', 420, lineas(('Anvers', 'Dam FKR'), '#2a2a28', .7, 'Sans-Bold')), 'pesos': (.26, .20, VER, 460, lineas(('Masse  108 t', 'Frein  77 t', 'V max 120'), '#d8b84e', .66, 'Sans-Bold', ('#d8b84e', 2))), 'placa': (.28, .28, '#7a3a2c', 460, lineas(('S.A.', 'ANGLO-FRANCO', 'BELGE', 'LA CROYERE'), '#cfae7a', .6, 'Sans-Bold', ('#cfae7a', 4)))}
H = h.Hoja('T_SNCB_54', AQUI+'/salida', L, (.93, 3.68), dict(caja=(VER, .30, 0), techo=('#3d5650', .38, .15), carcasa=('#1a3f36', .32, 0), aro_f=('#8f9294', .3, .8), mesa_t=('#16201d', .5, .1), faldon_v=(VER, .36, 0), enchufe=('#1a1d1c', .5, .1), canto=('#e2b32a', .5, 0), escala=('#1b1e1d', .5, .1), pasa=('#c9bfa4', .35, .1), marco_r=('#5d625f', .45, .4), nervio=('#7f8a84', .35, .4), bogie=('#262829', .6, .15), bajos=('#1f2222', .6, .1), rojo_f=('#a3140f', .15, 0), rojo_d=('#c22418', .4, 0), interior=('#8a927c', .7, 0)), 'caja', lado, lambda A: n.techo_comun(A, L), semitecho=2.0, c_techo='techo', frentes=dict(morro=(FR, 300)), rotulos=ROT, mugre=.7, mugre_techo=.9)
m.preparar(H)
CAJA = n.cuerpo(L)
def topes(o, s): p.tope(o.P, s*.875, o.Y(.40), o.Y(0), 1.05, .235, 'mesa_t', plato='negro', ancho=.30)
def extra(o, i, F, en):
    P = o.P; y = o.Y; p.r_frente(o, F, 'num', 0, 2.145, 0, n=(8, 3))
    if not o.d2: return
    for s in (1, -1):
        P.cyl((s*.62, y(.42), .80), (s*.62, y(.36), .80), .085, 14, 'rojo_d'); P.tube([(s*1.0, y(.40), 1.24), (s*1.0, y(.38), 1.36)], .016, 6, 'negro')
        P.cyl(en(s*.33, 1.10), en(s*.33, 1.10, .05), .03, 8, 'negro')
    p.antena(P, .35, y(3.0), 4.17, .16, 'negro'); P.box((-.24, y(3.15), 4.20), (.24, y(3.62), 4.30), 'negro', .02); [P.lathe((x, y(3.13), 4.255), (0, -1, 0), [(.02, -.1), (.025, 0), (.05, .06), (0, .03)], 12, 'negro') for x in (-.12, .12)]
EX = NS(faldon='faldon_v', topes=topes, faros=[(.93, 1.95, .098, 'rojo_f', .10), (.63, 1.655, .098, '$faro', .10)], extra=extra, nervios=NERV)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, lambda o, i: n.extremo(o, i, FR, EX)); n.costados(o, L, EX); n.techo(o, L)
    for s in (1, -1): g = (lambda d: d) if s < 0 else (lambda d: L-d); S = p.S_(o, s); p.r_lado(o, s, 'pesos', g(3.98+.16), 1.50) if o.d2 else None; p.r_lado(o, s, 'numl', g(L-4.32), 2.375); o.d2 and p.r_lado(o, s, 'fren', g(L-4.2), 1.50); p.placa(o, 'placa', S(n.PM(L, 0 if s > 0 else 1), 2.40), (0, s, 0), (0, 0, 1), (s, 0, 0), .008, 'bajos', .004)
E = (-2.0, 0, 2.0); BO = [NS(fn=n.bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=n.bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('SNCB_54', 'modelos/locomotoras/sncb_54', AQUI+'/salida', H, L, W, n.ALTO, BO, dibuja, ze=1.05)
DATOS = dict(id='sncb_54', nombre='SNCB serie 54', tipo='diesel', potencia_kw=1265, esfuerzo_arranque_kn=245, velocidad_max_kmh=120, masa_t=108, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=850000, alquiler_mensual=12800, mantenimiento_km=2.1, notas='Diésel-eléctrica belga con licencia NOHAB-GM, de 1955 a 1957; las series 52, 53 y 54 son casi iguales y el modelo es la 5404, en su verde de origen con bandas amarillas. Publicado: 18,85 m, 108 t, 245 kN, ruedas de 1 010 mm y 120 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/sncb_54', DATOS, VISTAS, 150)
