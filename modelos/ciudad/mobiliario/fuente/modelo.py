"""Mobiliario urbano: farolas, bancos, fuente, quiosco, marquesina, contenedores, parque infantil... Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from ciu import *
MODELOS = {}; H_ = 'negro'
def pon(n, fn, nombre, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'mobiliario', 'zona': 'Europa', 'niveles': 3, **k, 'notas': notas})
def farola_c(g): M, L = g.pieza('Farola'), g.pieza('Lampara'); M.torno((0, 0, -.2), (0, 0, 1), [(.2, 0), (.2, .45), (.12, .55), (.12, .95), (.15, 1.0), (.055, 1.15), (.045, 3.4), (.08, 3.45), (.05, 3.6)], 'metal', H_, 12); A = lambda r, z: [(r*cos(pi/4+k*pi/2), r*sin(pi/4+k*pi/2), z) for k in range(4)]; L.piel([A(.12, 3.42), A(.21, 3.95)], 'M_Lampara'); M.piel([A(.25, 3.95), A(.06, 4.2), A(.03, 4.32)], 'metal', H_); M.lv == 0 and [M.viga(p, q, .02, .02, 'metal', H_) for p, q in zip(A(.125, 3.42), A(.215, 3.95))]
pon('Farola_Clasica', farola_c, 'Farola de fundición', luces=['Lampara'])
def farola_a(d):
    def f(g):
        M, L = g.pieza('Farola'), g.pieza('Lampara'); M.torno((0, 0, -.3), (0, 0, 1), [(.11, 0), (.11, 1.2), (.075, 1.3), (.055, 8.3)], 'metal', 'galva', 10)
        for s in (1, -1)[:d]: M.tubo([(0, 0, 7.9), (0, -s*.5, 8.35), (0, -s*1.6, 8.45)], .035, 'metal', 'galva', 6); M.piel([[(x, -s*1.4, 8.42) for x in (-.1, .1)]+[(x, -s*1.4, 8.5) for x in (.1, -.1)], [(x, -s*2.1, 8.44) for x in (-.13, .13)]+[(x, -s*2.1, 8.5) for x in (.13, -.13)]], 'metal', 'griso'); L.caja((-.1, min(-s*1.5, -s*2.05), 8.40), (.1, max(-s*1.5, -s*2.05), 8.425), 'M_Lampara')
    return f
pon('Farola_Calle', farola_a(1), 'Farola de calle', luces=['Lampara']); pon('Farola_Doble', farola_a(2), 'Farola doble', luces=['Lampara'])
def banco(g):
    M = g.pieza('Banco'); [(M.viga((x, -.22, 0), (x, -.2, .43), .06, .08, 'metal', H_), M.viga((x, .2, 0), (x, .3, .86), .06, .08, 'metal', H_), M.viga((x, -.25, .43), (x, .24, .41), .06, .06, 'metal', H_)) for x in (-.8, .8)]; [M.caja((-.95, -.26+i*.125, .44), (.95, -.16+i*.125, .475), 'madera', '#a5703f') for i in range(4)]; [M.viga((-.95, .235+i*.028, .56+i*.12), (.95, .235+i*.028, .56+i*.12), .10, .03, 'madera', '#a5703f', (0, -1, .25)) for i in range(3)]
pon('Banco_Calle', banco, 'Banco de madera')
def papelera(g): M = g.pieza('Papelera'); M.cil((0, 0, -.1), (0, 0, .35), .05, 'metal', H_, n=8); M.torno((0, 0, .3), (0, 0, 1), [(.16, 0), (.21, .55), (.23, .56), (.23, .6), (.18, .6), (.17, .3)], 'metal', '#2f4a40', 14)
pon('Papelera', papelera, 'Papelera')
def contenedor(c, tapa, l=1.35):
    def f(g):
        M = g.pieza('Contenedor'); w, d = l/2, .52; M.piel([[(x*w*k, y*d*k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((.82, .16), (1, 1.15), (1.05, 1.15), (1.05, 1.22))], 'metal', c); M.piel([[(-w*1.05, -d*1.05, 1.2), (w*1.05, -d*1.05, 1.2), (w*1.05, d*1.05, 1.2), (-w*1.05, d*1.05, 1.2)], [(-w*1.02, -d*.7, 1.42), (w*1.02, -d*.7, 1.42), (w*1.02, d*.9, 1.52), (-w*1.02, d*.9, 1.52)]], 'metal', tapa); [M.cil((x-.03, y, .09), (x+.03, y, .09), .09, 'metal', 'gomma', n=10) for x in (-w*.7, w*.7) for y in (-.36, .36)]; M.lv < 2 and [M.cil((s*w, 0, 1.02), (s*(w+.12), 0, 1.02), .035, 'metal', 'griso', n=6) for s in (-1, 1)]
    return f
for n, c, t, d in (('Verde', '#2f5a40', '#24463a', 'de basura'), ('Amarillo', '#d9a91c', '#c99a14', 'de envases'), ('Azul', '#24568f', '#1d4675', 'de papel')): pon(f'Contenedor_{n}', contenedor(c, t), f'Contenedor {d}')
def iglu(g): M = g.pieza('Contenedor'); k = (8, 5, 3)[M.lv]; M.torno((0, 0, 0), (0, 0, 1), [(.72, 0), (.78, .5)]+[(.78*cos(pi/2*i/k), .5+1.05*sin(pi/2*i/k)) for i in range(1, k+1)], 'metal', '#2f7a48', 20); [M.torno((s*.66, 0, 1.05), (s, 0, .25), [(.15, 0), (.15, .12), (.11, .12)], 'metal', 'negro', 12) for s in (-1, 1)]
pon('Contenedor_Vidrio', iglu, 'Iglú de vidrio')
def bus(g):
    """marquesina de autobus: abierta hacia -y"""
    M, C = g.pieza('Marquesina'), g.pieza('Cristales'); L = g.pieza('Lampara'); [M.viga((x, y, -.1), (x, y, 2.45), .08, .08, 'metal', 'griso') for x in (-1.9, 1.9) for y in (.6,)]; M.viga((-1.9, -.4, -.1), (-1.9, -.4, 2.45), .06, .06, 'metal', 'griso'); M.piel([[(-2.1, -.95, 2.45), (2.1, -.95, 2.45), (2.1, .8, 2.4), (-2.1, .8, 2.4)], [(-2.1, -.95, 2.56), (2.1, -.95, 2.56), (2.1, .8, 2.52), (-2.1, .8, 2.52)]], 'metal', 'griso')
    for q in ([(-1.85, .6, .25), (1.85, .6, .25), (1.85, .6, 2.3), (-1.85, .6, 2.3)], [(-1.9, .56, .25), (-1.9, -.36, .25), (-1.9, -.36, 2.3), (-1.9, .56, 2.3)]): C.cara(q, 'M_Cristal'); C.cara([V(p)+V((.004, .004, 0)) for p in q[::-1]], 'M_Cristal')
    M.caja((1.82, -.75, .15), (1.98, .55, 2.2), 'metal', 'griso'); letra(M, [(1.81, .5, .3), (1.81, -.7, .3), (1.81, -.7, 2.1), (1.81, .5, 2.1)], 'anuncio1'); letra(M, [(1.99, -.7, .3), (1.99, .5, .3), (1.99, .5, 2.1), (1.99, -.7, 2.1)], 'anuncio2'); M.caja((-1.3, .2, .44), (1.0, .52, .49), 'madera', '#a5703f'); [M.caja((x-.03, .25, 0), (x+.03, .5, .44), 'metal', 'griso') for x in (-1.1, .8)]; letra(M, [(-1.2, -.96, 2.46), (-.5, -.96, 2.46), (-.5, -.96, 2.6), (-1.2, -.96, 2.6)], 'bus'); L.cil((-1.5, 0, 2.38), (1.5, 0, 2.38), .025, 'M_Lampara', n=6); letra(M, [(-1.5, .57, 1.2), (-1.0, .57, 1.2), (-1.0, .57, 1.7), (-1.5, .57, 1.7)], 'mapa_bus')
pon('Marquesina_Bus', bus, 'Parada de autobús', luces=['Lampara'])
def poste_bus(g): M = g.pieza('Poste'); M.cil((0, .04, -.2), (0, .04, 2.7), .035, 'metal', 'griso', n=8); senal(M, 0, 0, 2.45, 'estacion' if 0 else 'bus', .62, 'cuadro', .14); senal(M, 0, 0, 1.6, 'mapa_bus', .34, 'cuadro', .5)
pon('Poste_Bus', poste_bus, 'Poste de parada')
def fuente(g):
    """fuente de plaza, con pilon octogonal y taza"""
    M = g.pieza('Fuente'); P = '#e2d8c4'; M.torno((0, 0, -.3), (0, 0, 1), [(3.2, 0), (3.2, .45), (2.7, .45), (2.7, 1.0), (2.85, 1.05), (2.85, 1.2), (2.4, 1.2), (2.4, .5)], 'piedra', P, 12, tapas=False); M.lados; n = M.lados(12); M.poli([(2.42*cos(2*pi*i/n), 2.42*sin(2*pi*i/n), .68) for i in range(n)], 'M_Agua'); M.torno((0, 0, .2), (0, 0, 1), [(.5, 0), (.34, .6), (.26, 1.2), (.4, 1.5), (1.15, 1.75), (1.25, 1.9), (1.1, 1.9), (.3, 1.75)], 'hormigon', P, 16, tapas=False); M.poli([(1.12*cos(2*pi*i/n), 1.12*sin(2*pi*i/n), 2.05) for i in range(n)], 'M_Agua'); M.torno((0, 0, 1.9), (0, 0, 1), [(.22, 0), (.14, .5), (.3, .75), (.42, .85), (.1, .85), (.12, 1.1), (0, 1.25)], 'hormigon', P, 12, tapas=False); g.nodo('Agua', (0, 0, 3.15))
pon('Fuente_Plaza', fuente, 'Fuente de plaza', 'El nodo Agua marca el surtidor.')
def quiosco(g): M, W = g.pieza('Quiosco'), g.pieza('Ventanas'); c = '#26572f'; A = lambda r, z: [(r*cos(pi/8+k*pi/4), r*sin(pi/8+k*pi/4), z) for k in range(8)]; M.piel([A(1.45, -.1), A(1.45, .95)], 'metal', c); W.piel([A(1.4, .95), A(1.4, 2.2)], 'M_Ventana', tapas=False); [M.viga((*p[:2], .9), (*p[:2], 2.3), .1, .1, 'metal', c) for p in A(1.42, 0)]; M.piel([A(1.55, 2.2), A(1.55, 2.6), A(2.05, 2.65), A(1.0, 3.2), A(.3, 3.5), A(.05, 3.9)], 'metal', c); M.caja((-.8, -1.75, .9), (.8, -1.3, .97), 'metal', c); y = -1.46; letra(M, [(-.55, -1.47, 2.22), (.55, -1.47, 2.22), (.55, -1.47, 2.56), (-.55, -1.47, 2.56)], 'kiosco'); [letra(M, [(x-.17, -1.36, .4), (x+.17, -1.36, .4), (x+.17, -1.36, .85), (x-.17, -1.36, .85)], n) for x, n in ((-.3, 'menu'), (.3, 'mapa_bus'))]
pon('Quiosco_Prensa', quiosco, 'Quiosco de prensa')
def buzon(g): M = g.pieza('Buzon'); M.torno((0, 0, -.05), (0, 0, 1), [(.22, 0), (.22, .1), (.19, .12), (.19, 1.1), (.22, 1.12), (.22, 1.18), (.12, 1.32), (0, 1.36)], 'metal', '#e8b51c', 16); M.caja((-.12, -.2, .92), (.12, -.17, .97), 'metal', 'negro')
pon('Buzon', buzon, 'Buzón')
def bolardo(g): g.pieza('Bolardo').torno((0, 0, -.1), (0, 0, 1), [(.07, 0), (.06, .8), (.085, .84), (.085, .9), (.05, .98), (0, 1.0)], 'metal', H_, 10)
pon('Bolardo', bolardo, 'Bolardo')
def jardinera(g):
    M = g.pieza('Jardinera'); M.piel([[(x*k*.8, y*k*.35, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((.86, 0), (1, .45), (1.05, .45), (1.05, .52))], 'hormigon', None); M.cara([(-.76, -.32, .525), (.76, -.32, .525), (.76, .32, .525), (-.76, .32, .525)], 's_tierra'); r = np.random.default_rng(3); H = g.hojas('Flores'); [H.tarjeta((r.uniform(-.6, .6), r.uniform(-.2, .2), .48), (r.normal(0, .2), r.normal(0, .25), 1), (cos(a), sin(a), 0), .5, .45, ('amapola', 'margarita', 'hierba')[i % 3], None) for i in range((14, 8, 4)[M.lv]) for a in [r.uniform(0, 3)]]
pon('Jardinera', jardinera, 'Jardinera con flores')
def alcorque(g): M = g.pieza('Alcorque'); [M.caja(p, q, 'hormigon', None) for p, q in (((-.75, -.75, -.15), (.75, -.6, .05)), ((-.75, .6, -.15), (.75, .75, .05)), ((-.75, -.6, -.15), (-.6, .6, .05)), ((.6, -.6, -.15), (.75, .6, .05)))]; M.cara([(-.6, -.6, .01), (.6, -.6, .01), (.6, .6, .01), (-.6, .6, .01)], 's_tierra')
pon('Alcorque', alcorque, 'Alcorque', 'El hueco para un árbol en la acera. El árbol va en el mismo punto.')
def terraza(g):
    """mesa de bar con cuatro sillas y sombrilla"""
    M = g.pieza('Terraza'); M.cil((0, 0, .7), (0, 0, .73), .4, 'metal', 'aluminio', n=18); M.cil((0, 0, 0), (0, 0, 2.5), .025, 'metal', 'aluminio', n=8); M.torno((0, 0, 0), (0, 0, 1), [(.28, 0), (.28, .05), (.05, .08)], 'metal', 'griso', 12); A = [(1.25*cos(k*pi/4), 1.25*sin(k*pi/4), 2.12) for k in range(8)]; [(M.cara([A[k], A[(k+1) % 8], (0, 0, 2.6)], 'revoco', c), M.cara([(0, 0, 2.594), V(A[(k+1) % 8])-Z*.006, V(A[k])-Z*.006], 'revoco', c)) for k in range(8) for c in [('#8f1620', '#f0e6d0')[k % 2]]]
    for k in range(4):
        with M.en((.75*cos(k*pi/2+.5), .75*sin(k*pi/2+.5), 0), math.degrees(k*pi/2+.5)-90): M.caja((-.2, -.2, .43), (.2, .2, .46), 'metal', 'aluminio'); M.lv < 2 and [M.cil((x, y, 0), (x, y, .43 if y < 0 else .85), .014, 'metal', 'aluminio', n=5) for x in (-.18, .18) for y in (-.18, .18)]; M.caja((-.2, .165, .62), (.2, .185, .85), 'metal', 'aluminio')
pon('Terraza_Bar', terraza, 'Mesa de terraza')
def parque(g):
    """parque infantil: tobogan, columpios y balancin sobre suelo de goma"""
    M = g.pieza('Parque'); R, A_, V_, AZ = 'rojo', 'amarillo', '#3f8f4a', '#2f6fa3'; M.caja((-6, -4.5, -.3), (6, 4.5, .02), 'asfalto', '#c98a70', caras='xXyYZ'); [M.viga((x, y, 0), (x, y, 2.5), .1, .1, 'madera', '#c9a06a') for x in (-4.5, -3.1) for y in (-.7, .7)]; M.caja((-4.55, -.75, 1.3), (-3.05, .75, 1.4), 'madera', '#c9a06a'); tejado(M, (-4.6, -3, -.8, .8), 2.5, .7, 'y', .15, .05, 'metal', R, 'metal', R); M.piel([[(x, -.35, z), (x, .35, z), (x, .35, z+.22), (x, .31, z+.22), (x, .31, z+.04), (x, -.31, z+.04), (x, -.31, z+.22), (x, -.35, z+.22)] for x, z in ((-3.05, 1.38), (-2.6, 1.3), (-.9, .4), (-.3, .32))], 'metal', A_); peldanos(M, (-6., 0, 0), (-4.55, 0, 1.38), .6, 'madera', '#c9a06a', 'madera', '#c9a06a')
    for y in (1.6, 4.0): [M.viga((x, y-0, 0), (x*0+2.6, y, 2.3), .08, .08, 'metal', AZ) for x in (1.7, 3.5)]
    M.cil((2.6, 1.6, 2.3), (2.6, 4.0, 2.3), .05, 'metal', AZ, n=8)
    for y in (2.3, 3.3): [M.cil((2.6, y+s*.2, .5), (2.6, y+s*.2, 2.3), .01, 'metal', 'gris', n=4) for s in (-1, 1)]; M.caja((2.48, y-.23, .46), (2.72, y+.23, .5), 'metal', 'gomma')
    M.viga((1., -2.6, .62), (4.4, -2.6, .5), .16, .08, 'metal', V_); M.caja((2.55, -2.75, 0), (2.85, -2.45, .52), 'metal', R); [M.cil((x, -2.6, .6), (x, -2.6, .85), .02, 'metal', R, n=6) for x in (1.4, 4.)]; [M.viga(p, q, .06, .5, 'madera', c) for p, q, c in (((-6, -4.5, .5), (6, -4.5, .5), V_), ((-6, 4.5, .5), (6, 4.5, .5), A_))] if M.lv == 2 else [M.viga((x, y, 0), (x, y, .8), .09, .03, 'madera', (R, A_, V_, AZ)[i % 4], (0, 1, 0)) for y in (-4.5, 4.5) for i, x in enumerate(np.arange(-5.9, 6, .4 if M.lv == 0 else .8))]+[M.viga((-6, y+.03, z), (6, y+.03, z), .06, .03, 'madera', '#c9a06a') for y in (-4.5, 4.5) for z in (.25, .6)]
pon('Parque_Infantil', parque, 'Parque infantil', huella_m=[[-6, -4.5, 6, 4.5]])
def estatua(g): M = g.pieza('Estatua'); P = '#e2d8c4'; M.caja((-1.2, -1.2, -.2), (1.2, 1.2, .3), 'hormigon', P); M.piel([[(x*k, y*k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, z in ((.8, .3), (.65, .6), (.6, 2.4), (.75, 2.5), (.75, 2.7))], 'piedra', P); B = '#5f7a66'; M.torno((0, 0, 2.7), (0, 0, 1), [(.38, 0), (.3, .5), (.24, .9), (.3, 1.3), (.27, 1.55), (.09, 1.65), (.14, 1.8), (.13, 1.95), (0, 2.03)], 'metal', B, 12); M.tubo([(.25, 0, 4.2), (.55, -.15, 4.0), (.75, -.45, 4.45)], .07, 'metal', B, 6); M.tubo([(-.25, 0, 4.2), (-.42, 0, 3.75), (-.3, -.25, 3.55)], .07, 'metal', B, 6)
pon('Estatua', estatua, 'Estatua de bronce')
def hidrante(g): M = g.pieza('Hidrante'); M.torno((0, 0, -.05), (0, 0, 1), [(.13, 0), (.13, .08), (.09, .1), (.09, .6), (.12, .62), (.12, .68), (.05, .78), (0, .8)], 'metal', 'rojo', 12); [M.cil((0, 0, .48), (s*.17, 0, .48), .05, 'metal', 'rojo', n=8) for s in (-1, 1)]
pon('Hidrante', hidrante, 'Boca de incendios')
def cartelera(g): M = g.pieza('Cartelera'); [M.perfil((x, .1, -.4), (x, .1, 6.6), .2, .2, 'metal', 'griso') for x in (-2.4, 2.4)]; M.caja((-3.2, -.02, 2.6), (3.2, .08, 6.95), 'metal', 'griso'); letra(M, [(-3.1, -.03, 2.7), (3.1, -.03, 2.7), (3.1, -.03, 6.85), (-3.1, -.03, 6.85)], 'anuncio1'); letra(M, [(3.1, .09, 2.7), (-3.1, .09, 2.7), (-3.1, .09, 6.85), (3.1, .09, 6.85)], 'anuncio2')
pon('Valla_Publicidad', cartelera, 'Valla de publicidad')
def bicis(g):
    M = g.pieza('Bicis'); [M.tubo([(x, -.35, -.1), (x, -.35, .75), (x, .35, .75), (x, .35, -.1)], .025, 'metal', 'galva', 7, codo=.15) for x in (-1.6, -.8, 0, .8, 1.6)]
    for x, c in ((-1.45, 'rojo'), (.15, 'azul'), (.95, '#3f8f4a')):
        for y in (-.52, .52): n = M.lados(18); A = np.linspace(0, 2*pi, n, endpoint=False); q = lambda r, o: [(x+o, y+r*cos(a), .33+r*sin(a)) for a in A]; M.piel([q(.31, -.015), q(.34, 0), q(.31, .015)], 'metal', 'gomma', tapas=False, cierra=True); M.lv == 0 and [M.viga((x, y, .33), (x, y+.32*cos(a), .33+.32*sin(a)), .006, .006, 'metal', 'aluminio') for a in np.linspace(0, 2*pi, 8, endpoint=False)]
        [M.cil(p, r, .018, 'metal', c, n=6) for p, r in (((x, .52, .33), (x, .15, .82)), ((x, .15, .82), (x, -.4, .85)), ((x, -.4, .85), (x, .02, .3)), ((x, .02, .3), (x, .15, .9)), ((x, .02, .3), (x, .52, .33)), ((x, -.52, .33), (x, -.38, .98)))]; M.cil((x-.25, -.36, 1.0), (x+.25, -.36, 1.0), .013, 'metal', 'negro', n=6); M.caja((x-.07, .06, .9), (x+.07, .32, .95), 'metal', 'negro')
pon('Aparcabicis', bicis, 'Aparcabicis con tres bicicletas')
if __name__ == '__main__': lanzar('mobiliario', MODELOS)
