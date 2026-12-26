"""MAV serie M61 (M61.006, roja con banda crema y estrella alada, como la conserva MAV Nosztalgia): datos, textura y piezas propias. La caja, el morro y los bogies son los de las NOHAB (../../comun/nohab.py); lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de una foto de costado y de varias de la 006, la 017 y la 020, ajustando la camara con las cotas publicadas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, nohab as n; from maquina import NS, V; from hoja import letrero, lineas; from nohab import W, D, ZL, K
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV = 18.900, 10.300                                                  # publicado: longitud entre topes y entre pivotes
n.RR = RR = .520; ROJO, CRE, GRIS = '#8e1622', '#e6dfc4', '#a3a6a3'; NERV = (2.55, 2.24, 1.92, 1.65, 1.35)
BANDA = (2.245, 2.515); aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
UVE = [(3, BANDA[1])]+m.arco([(1.40, BANDA[1]), (.80, BANDA[1]-.02), (.335, 1.36)], [0, .62, 0], 10)+m.arco([(.31, 1.36), (.735, BANDA[0]-.02), (1.40, BANDA[0])], [0, .50, 0], 10)+[(3, BANDA[0])]
def estrella(X, Z, c, r):
    a = np.arctan2(X, Z-c); q = np.abs((a/(2*pi/5)+.5) % 1-.5)*2*pi/5; R = np.hypot(X, Z-c); k = .382; u, v = R*np.cos(q), R*np.sin(q); x1, y1 = r*k*cos(pi/5), r*k*sin(pi/5); return aa(((x1-r)*(v-0)-(y1-0)*(u-r))/math.hypot(x1-r, y1))
def emblema(X, Z):
    """estrella en su disco, con cuatro barras a cada lado"""
    c = 2.44; x = np.abs(X); R = np.hypot(X, Z-c); k = np.maximum(aa(.014-np.abs(R-.172)), estrella(X, Z, c, .135))
    for i in range(4): z0 = c+.145-i*.093; k = np.maximum(k, aa(.021-np.abs(Z-z0))*aa(R-.205)*aa(.66-i*.105-x+(Z-z0)*.6))
    return k
def pinta(X, D_, Z, A):
    c = np.broadcast_to(A.C['caja'], X.shape+(3,)).copy(); r = np.full(X.shape, .30, np.float32); x = np.abs(X); f = np.where(D_ > 1.6, 2., x); k = np.maximum(n.en_poli(UVE, f, Z), emblema(X, Z)*(D_ < 1.6)); c = m.mix(c, m.rgb(CRE), k.astype(np.float32)); c = m.mix(c, m.rgb(GRIS), aa(ZL-.012-Z).astype(np.float32)); return c, r, None
FR = n.morro(pinta)
# ================= TEXTURA =================
def lado(A, i): A.banda(*BANDA, CRE, r=.30); A.banda(.90, ZL-.012, GRIS, r=.4); n.lado_comun(A, L, i, NERV)
def techo(A): A.rect(0, L, -2, -1.05, ROJO, r=.34); [A.rect(a, c, -2, 0, ROJO, r=.32) for a, c in ((0, 3.55), (L-3.55, L))]; n.techo_comun(A, L)
BL = '#f1eee6'; NG = '#141414'
ROT = {'num': (.56, .165, NG, 420, letrero('M61.006', BL, .72, .86, 'Sans-Bold', an=.9, orla=(BL, 4))), 'pais': (.34, .085, ROJO, 420, letrero('H-MNOS', BL, .80, .90, 'Sans-Regular')), 'matr': (.80, .18, ROJO, 380, lineas(('H-MNOS', '92 55 0618 006-4'), BL, .74, 'Sans-Regular')), 'casa': (.52, .20, ROJO, 380, lineas(('máv', 'nosztalgia'), BL, .74, 'Sans-Bold')), 'placa': (.30, .24, '#8b8d8c', 460, lineas(('NOHAB', 'TROLLHÄTTAN', '1963', 'GENERAL MOTORS'), '#2c2c2c', .6, 'Sans-Bold', ('#4a4a4a', 3))), 'fren': (.62, .07, GRIS, 380, letrero('R  76 t   P  66 t   LÜP 18,9 m', '#26292a', .7, .84, 'Sans-Regular'))}
H = h.Hoja('T_MAV_M61', AQUI+'/salida', L, (.93, 3.68), dict(caja=(ROJO, .30, 0), techo=('#b9bcba', .40, .25), carcasa=(ROJO, .30, 0), aro_f=('#8f9294', .3, .8), mesa_t=(GRIS, .45, .1), faldon_v=('#b7b8b2', .42, 0), enchufe=('#6f1019', .4, 0), canto=('#c9c6ba', .5, 0), escala=('#1b1c1d', .5, .1), pasa=(CRE, .38, 0), marco_r=('#7a121c', .35, 0), nervio=('#cfb9a6', .35, .1), bogie=('#292a2b', .6, .15), bajos=('#222323', .6, .1), rojo_f=('#a3140f', .15, 0), rojo_d=('#c22418', .4, 0), interior=('#8d9282', .7, 0)), 'caja', lado, techo, semitecho=2.0, c_techo='techo', frentes=dict(morro=(FR, 300)), rotulos=ROT, mugre=.7, mugre_techo=.8)
m.preparar(H)
CAJA = n.cuerpo(L)
def topes(o, s): p.tope(o.P, s*.875, o.Y(.42), o.Y(0), 1.05, .235, 'mesa_t', plato='negro')
def extra(o, i, F, en):
    P = o.P; y = o.Y; q = V((0, min(en(a, c).y for a in (0, .3) for c in (1.34, 1.54))-.004, 0)); P.box((-.30, q.y-.022, 1.345), (.30, q.y+.05, 1.535), 'negro', .006 if o.d1 else 0); w = .28; m.lamina(P, [V((a, q.y-.024, 1.44+c)) for a, c in ((-w, -.0825), (w, -.0825), (w, .0825), (-w, .0825))], '#uv', (0, -1, 0), [m.tex.uv_rect(m.tex.rect('num'), *t) for t in ((0, 0), (1, 0), (1, 1), (0, 1))])
    if not o.d2: return
    p.r_frente(o, F, 'pais', 0, 1.625, 0); p.piloto(o, en(0, 1.97, .05), (0, -1, 0), .062, 'optroja', 'carcasa', .03); P.lathe(en(0, 1.97, -.02), (0, -1, 0), [(.10, 0), (.085, .06), (.06, .075)], 16, 'carcasa')
    for s in (1, -1):
        P.cyl((s*.62, y(.42), .80), (s*.62, y(.36), .80), .085, 14, 'rojo_d'); P.tube([(s*1.0, y(.42), 1.24), (s*1.0, y(.40), 1.38)], .016, 6, 'blanco_p'); p.asa(P, en(s*.52, 1.33), en(s*.80, 1.33), (0, -1, 0), .06, .012, 'pasa')
    p.antena(P, .35, y(3.0), 4.17, .16, 'negro'); [p.bocina(P, x, y(2.80), 4.20, .34, .085, -1, 'negro', .13) for x in (-.20, .20)]; P.lathe((0, y(3.2), 4.22), (0, 0, 1), [(.075, 0), (.075, .03), (.06, .035), (.06, .12), (.03, .15), (0, .155)], 14, 'rojo_f')
EX = NS(faldon='faldon_v', topes=topes, faros=[(.93, 1.93, .125, '$faro', .26)], extra=extra, nervios=NERV)
def dibuja(o):
    m.cuerpo(o, CAJA); m.extremos(o, lambda o, i: n.extremo(o, i, FR, EX)); n.costados(o, L, EX); n.techo(o, L)
    for s in (1, -1): g = (lambda d: d) if s < 0 else (lambda d: L-d); S = p.S_(o, s); o.d2 and [p.r_lado(o, s, 'matr', g(4.55), 1.495), p.r_lado(o, s, 'casa', g(L-5.2), 1.50), p.r_lado(o, s, 'fren', g(8.6), 1.13)]; p.placa(o, 'placa', S(n.PM(L, 0 if s > 0 else 1), 2.40), (0, s, 0), (0, 0, 1), (s, 0, 0), .008, 'bajos', .004)
E = (-2.0, 0, 2.0); BO = [NS(fn=n.bogie, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=n.bogie, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('MAV_M61', 'modelos/locomotoras/mav_m61', AQUI+'/salida', H, L, W, n.ALTO, BO, dibuja, ze=1.05)
DATOS = dict(id='mav_m61', nombre='MÁV serie M61', tipo='diesel', potencia_kw=1435, esfuerzo_arranque_kn=290, velocidad_max_kmh=105, masa_t=108, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=900000, alquiler_mensual=13500, mantenimiento_km=2.1, notas='Diésel-eléctrica húngara construida por NOHAB en Suecia, de 1963 y 1964; el modelo es la M61.006 que conserva MÁV Nosztalgia, roja con banda crema y estrella alada. Publicado: 18,90 m, 108 t, 1 950 CV, ruedas de 1 040 mm y 105 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/mav_m61', DATOS, VISTAS, 150)
