"""Senales luminosas y mecanicas, carteles y piquetes. Uso: python modelo.py [nombre | Prefijo*]...
Todas se miran desde -y: el tren que tiene que obedecerlas llega hacia +y y las ve a su derecha. Origen en el eje de su via."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
S0 = TIERRA; PX = 2.832; FO = .08                               # distancia del poste al eje y radio de foco, del Catalogo Oficial de Senales
COLF = {'verde': 'M_Foco_verde', 'rojo': 'M_Foco_rojo', 'blanco': 'M_Foco_blanco', 'azul': 'M_Foco_azul', 'amarillo': 'M_Foco_amarillo'}
def foco_luz(g, M, n, c, p, visera=True):
    """un foco: lente suelta, para poder encenderla, y su visera"""
    F = g.pieza(n); x, y, z = p; F.torno((x, y-.006, z), (0, -1, 0), [(FO, 0), (FO*.8, .012), (0, .022)], COLF[c], n=18, tapas=False)
    if M.lv < 2: M.torno((x, y, z), (0, -1, 0), [(FO+.004, 0), (FO+.018, 0), (FO+.018, .012), (FO+.004, .012)], 'metal', 'negro', 18, tapas=False)
    if visera and M.lv < 2:                                       # media cana abierta por abajo
        n_ = 9 if M.lv == 0 else 5; A = [math.radians(-25+230*i/(n_-1)) for i in range(n_)]; L = lambda a: .20 if sin(a) > .3 else .13
        for r, s in ((FO+.018, 1), (FO+.012, -1)):
            M.n += 1
            for a, b in zip(A, A[1:]): q = [(x+r*cos(a), y, z+r*sin(a)), (x+r*cos(b), y, z+r*sin(b)), (x+r*cos(b), y-L(b), z+r*sin(b)), (x+r*cos(a), y-L(a), z+r*sin(a))]; M.cara(q if s > 0 else q[::-1], 'metal', 'negro', nuevo=False)
        r, r2 = FO+.018, FO+.012; [M.cara([(x+r*cos(a), y-L(a), z+r*sin(a)), (x+r2*cos(a), y-L(a), z+r2*sin(a)), (x+r2*cos(b), y-L(b), z+r2*sin(b)), (x+r*cos(b), y-L(b), z+r*sin(b))][::-1], 'metal', 'negro') for a, b in zip(A, A[1:])] if M.lv == 0 else None
def mastil(M, x, z1, bandas=True, r=.07):
    """mastil con pie negro y bandas blancas y negras, sobre su dado"""
    M.caja((x-.32, -.32, S0-.35), (x+.32, .32, S0+.12), 'hormigon', bis=.02); M.cil((x, 0, S0+.1), (x, 0, .35), r*1.5, 'metal', 'negro', n=14); M.caja((x-.16, -.16, S0+.12), (x+.16, .16, S0+.15), 'metal', 'negro')
    zs = np.linspace(.35, z1, max(2, round((z1-.35)/.28)+1)) if bandas and M.lv < 2 else [.35, z1]; [M.cil((x, 0, a), (x, 0, b), r, 'metal', 'negro' if i % 2 else 'blanco', n=14, tapas=False) for i, (a, b) in enumerate(zip(zs, zs[1:]))]
def alta(focos, placa, blanco_aparte=False, pn=False):
    def f(g):
        M = g.pieza('Senal'); d = M.lv < 2; n = len(focos); paso = .255; z0 = 2.5; zt = z0+(n-1)*paso; mastil(M, PX, z0-.22)
        # caja con los focos y pantalla de contraste de esquinas redondas
        w, h0, h1 = .25, z0-.25, zt+.25; q = []
        for cx, cz, a0 in ((w-.12, h1-.12, 0), (.12-w, h1-.12, 90), (.12-w, h0+.12, 180), (w-.12, h0+.12, 270)): q += [(PX+cx+.12*cos(math.radians(a0+90*k/m)), cz+.12*sin(math.radians(a0+90*k/m))) for m in ((4, 2, 1)[M.lv],) for k in range(m+1)]
        M.prisma(q, 'y', -.150, -.135, 'metal', 'negro'); M.caja((PX-.14, -.135, z0-.16), (PX+.14, .10, zt+.16), 'metal', 'griso', bis=.012); M.caja((PX-.05, -.05, z0-.25), (PX+.05, .05, z0-.15), 'metal', 'griso')
        rep = {}
        for i, c in enumerate(focos): k = focos.count(c); rep[c] = rep.get(c, 0)+1; foco_luz(g, M, f'Foco_{c}'+(f'_{rep[c]}' if k > 1 else ''), c, (PX, -.150, zt-i*paso))
        if placa: M.placa((PX, -.125, z0-.52), .20, placa, h=.40); M.caja((PX-.03, -.12, z0-.6), (PX+.03, -.06, z0-.45), 'metal', 'gris')
        if blanco_aparte: zb = z0-1.05; M.caja((PX-.13, -.14, zb-.13), (PX+.13, .02, zb+.13), 'metal', 'negro', bis=.02); foco_luz(g, M, 'Foco_blanco', 'blanco', (PX, -.14, zb))
        if d: M.escalera(PX, .07, S0+.15, zt-.1, (0, 1), .30, c='gris'); M.tubo([(PX+.09, .03, S0+.1), (PX+.09, .03, z0-.1), (PX+.09, .03, z0)], .018, 'metal', 'gomma', 6); M.caja((PX+.40, -.16, S0-.1), (PX+.78, .12, S0+.65), 'metal', 'gris', bis=.02)
    return f
def baja(cuerpos, placa):
    """senal baja: uno o dos cuerpos de dos focos; el del lado de la via lleva rojo y blanco. Va a 2,25 m, para que quepa entre dos vias"""
    def f(g):
        M = g.pieza('Senal'); x = 2.25; k = len(cuerpos); z0 = .381
        M.caja((x-.16*k-.03, -.17, S0-.2), (x+.16*k+.03, .17, S0+.35), 'hormigon', bis=.02); tot = [c for q in cuerpos for c in q]; rep = {}
        for i, par in enumerate(cuerpos):
            c = x+(i-(k-1)/2)*.30; M.caja((c-.135, -.10, z0-.15), (c+.135, .12, z0+.255+.15), 'metal', 'negro', bis=.03); M.cil((c, 0, S0+.3), (c, 0, z0-.1), .05, 'metal', 'griso', n=10)
            for j, co in enumerate(par): rep[co] = rep.get(co, 0)+1; foco_luz(g, M, f'Foco_{co}'+(f'_{rep[co]}' if tot.count(co) > 1 else ''), co, (c, -.10, z0+.255-.255*j))
        if placa: M.placa((x, -.06, z0+.255+.26), .20, placa, h=.20)
        M.lv < 2 and M.viga((x, -.04, z0+.38), (x, -.04, z0+.62), .03, .02, 'metal', 'griso')
    return f

# ================= MECANICAS =================
def poste_mec(M, h):
    """poste de celosia de cuatro angulares, con escalera y remate"""
    M.caja((PX-.45, -.45, S0-.4), (PX+.45, .45, S0+.12), 'hormigon', bis=.03); zs = np.linspace(S0+.12, h, 10 if M.lv < 2 else 3); w = lambda z: .19-.09*(z-S0)/(h-S0); q = lambda z, k: V((PX+(w(z) if k in (0, 3) else -w(z)), w(z) if k < 2 else -w(z), z))
    for k in range(4):
        M.viga(q(zs[0], k), q(zs[-1], k), .05, .05, 'metal', 'grisc')
        for i, (a, b) in enumerate(zip(zs, zs[1:])): u, v = (k, (k+1) % 4) if i % 2 else ((k+1) % 4, k); M.viga(q(a, u), q(b, v), .03, .012 if M.lv < 2 else .03, 'metal', 'grisc')
    M.caja((PX-.13, -.13, h-.02), (PX+.13, .13, h+.03), 'metal', 'negro'); M.torno((PX, 0, h+.03), (0, 0, 1), [(.05, 0), (.03, .10), (.075, .20), (.05, .32), (0, .48)], 'metal', 'rojo', 12); M.lv < 2 and M.escalera(PX, .16, S0+.12, h-.6, (0, 1), .32, c='gris')
def brazo(g, M, n, z, punta, colores, pista, caida=False):
    """brazo de semaforo: cuelga hacia el lado contrario de la via. En reposo, horizontal (parada); al abrir baja 45 grados. Lleva las dos lentes, que pasan delante del farol"""
    B = g.pieza(n, (PX, -.22, z)); o = -.22; c1, c2 = colores; L = 1.55; x0, x1 = PX-.10, PX+L
    q = [(PX-.16, z-.12), (PX+.25, z-.125), (x1, z-.16)]+([(x1-.14, z)] if punta == 'pez' else [])+[(x1, z+.16), (PX+.25, z+.125), (PX-.16, z+.12)]; B.prisma(q, 'y', o-.012, o+.0, 'metal', c1)
    b0, b1 = PX+1.02, PX+1.20; B.cara([(b0, o-.0135, z-.150), (b1, o-.0135, z-.153), (b1, o-.0135, z+.153), (b0, o-.0135, z+.150)], 'metal', c2) if punta != 'pez' else B.cara([(b0, o-.0135, z), (b0-.12, o-.0135, z-.150), (b1-.12, o-.0135, z-.153), (b1, o-.0135, z)], 'metal', c2) or B.cara([(b0, o-.0135, z), (b1, o-.0135, z), (b1-.12, o-.0135, z+.153), (b0-.12, o-.0135, z+.150)], 'metal', c2)
    B.cara([q_ for q_ in [(PX+.2, o+.001, z-.125), (PX+.2, o+.001, z+.125), (x1-.15, o+.001, z+.155), (x1-.15, o+.001, z-.155)]], 'metal', 'blanco')
    for i, (c, a) in enumerate((('rojo' if punta != 'pez' else 'amarillo', 180), ('verde', 225))):     # lentes en abanico, al otro lado del eje
        p = V((PX+.34*cos(math.radians(a)), o, z+.34*sin(math.radians(a)))); B.torno(p+V((0, .015, 0)), (0, -1, 0), [(.095, 0), (.125, 0), (.125, .03), (.095, .03)], 'metal', 'negro', 16, tapas=False); H = g.pieza(f'Lente_{c}' if '_' not in n else f'Lente_{c}_{n[-1]}', (PX, -.22, z), n); H.torno(p, (0, -1, 0), [(.096, 0), (.096, .008)], COLF[c], n=16); B.viga((PX-.05, o, z), p+(V((PX, o, z))-p)*.3, .05, .012, 'metal', 'negro', (0, 1, 0))
    M.cil((PX, -.30, z), (PX, .02, z), .03, 'metal', 'negro', n=10); M.caja((PX-.06, -.2, z-.09), (PX+.06, -.05, z+.09), 'metal', 'griso'); g.gira(n, pista, 'y', [(0, 0), (1.5, 45)])
    # farol fijo detras de las lentes: la lampara queda tras la roja con la via cerrada y tras la verde con la via abierta
    f = V((PX-.34, 0, z)); M.caja((f.x-.10, -.16, z-.16), (f.x+.10, .06, z+.14), 'metal', 'negro', bis=.012); M.lv < 2 and M.torno((f.x, -.05, z+.14), (0, 0, 1), [(.10, 0), (.05, .07), (.05, .12), (0, .13)], 'metal', 'negro', 12); M.viga((PX-.1, 0, z-.18), (f.x-.1, 0, z-.18), .10, .04, 'metal', 'griso'); W = g.pieza('Lampara'); W.torno((f.x, -.16, z), (0, -1, 0), [(.08, 0), (0, .02)], 'M_Lampara', n=12, tapas=False)
    # biela de mando por el poste
    if M.lv < 2: M.viga((PX+.10, -.17, S0+.5), (PX+.10, -.17, z-.05), .015, .015, 'metal', 'griso'); M.viga((PX+.02, -.17, S0+.5), (PX+.45, -.17, S0+.62), .04, .012, 'metal', 'griso'); M.cil((PX+.45, -.21, S0+.62), (PX+.45, -.13, S0+.62), .11, 'metal', 'negro', n=14)
def semaforo(g): M = g.pieza('Poste'); poste_mec(M, 7.6); brazo(g, M, 'Brazo', 7.0, 'recta', ('rojo', 'blanco'), 'Brazo_abrir')
def semaforo_avanzada(g): M = g.pieza('Poste'); poste_mec(M, 6.0); brazo(g, M, 'Brazo', 5.4, 'pez', ('amarillo', 'negro'), 'Brazo_abrir')
def semaforo_doble(g): M = g.pieza('Poste'); poste_mec(M, 8.4); brazo(g, M, 'Brazo_1', 7.8, 'recta', ('rojo', 'blanco'), 'Brazo_1_abrir'); brazo(g, M, 'Brazo_2', 6.0, 'recta', ('rojo', 'blanco'), 'Brazo_2_abrir')
def disco_maniobras(g):
    """senal mecanica baja: un disco con una banda que gira un cuarto de vuelta. Va a 2,25 m"""
    M = g.pieza('Poste'); x = 2.25; M.caja((x-.28, -.25, S0-.25), (x+.28, .25, S0+.10), 'hormigon', bis=.02); M.cil((x, .06, S0+.1), (x, .06, .52), .04, 'metal', 'griso', n=10); M.caja((x-.10, .02, .40), (x+.10, .20, .66), 'metal', 'negro', bis=.012); M.torno((x, .11, .66), (0, 0, 1), [(.09, 0), (.04, .06), (.04, .10), (0, .11)], 'metal', 'negro', 12); z = .53
    D = g.pieza('Brazo', (x, -.03, z)); D.torno((x, 0, z), (0, -1, 0), [(.24, 0), (.24, .012)], 'metal', 'blanco', 26); D.cara([(x-.235, -.0135, z-.05), (x+.235, -.0135, z-.05), (x+.235, -.0135, z+.05), (x-.235, -.0135, z+.05)], 'metal', 'rojo'); M.cil((x, -.05, z), (x, .04, z), .02, 'metal', 'negro', n=8); g.gira('Brazo', 'Brazo_abrir', 'y', [(0, 0), (1., 45)]); W = g.pieza('Lampara'); W.torno((x, .20, z), (0, 1, 0), [(.05, 0), (0, .012)], 'M_Lampara', n=10, tapas=False)

# ================= CARTELES =================
def poste(M, z, x=PX, r=.03): M.cil((x, .025, S0-.3), (x, .025, z), r, 'metal', 'gris', n=8)
def cartel(n, w, h=None, forma='cuadro', bajo=1.65, x=PX):
    def f(g):
        M = g.pieza('Cartel'); H = h or w; c = bajo+H/2; poste(M, bajo+H*.92, x); M.placa((x, -.02, c), w, n, forma, H)
        if M.lv == 0: [M.caja((x-.05, -.014, c+k*H*.25-.015), (x+.05, .05, c+k*H*.25+.015), 'metal', 'gris') for k in (-1, 1)]
    return f
def velocidades(g):
    M = g.pieza('Cartel'); d = .9*math.sqrt(2)*.62; poste(M, 1.2+d*1.9); M.placa((PX, -.02, 1.2+d*1.5), d, 'v60', 'rombo'); M.placa((PX, -.02, 1.2+d*.5), d, 'v30', 'rombo')
def piquete(g):
    """poliedro blanco con franjas negras que se pone donde dos vias se juntan: mas alla, los vagones se tocarian. Origen en su centro"""
    M = g.pieza('Piquete'); z0, z1 = -.20, .03; a, b = (.40, .20), (.24, .07); r = lambda k, z: [(-k[0], -k[1], z), (k[0], -k[1], z), (k[0], k[1], z), (-k[0], k[1], z)]; M.piel([r(a, z0), r(b, z1)], 'metal', 'blanco')
    for i in (-1, 0, 1):
        for s in (1, -1):
            P = lambda t, u: V(((a[0]+(b[0]-a[0])*t)*u, s*(a[1]+(b[1]-a[1])*t+.003), z0+(z1-z0)*t+.002)); u = i*.5; q = [P(.02, u-.13), P(.02, u+.13), P(1, u+.13), P(1, u-.13)]; M.cara(q[::-1] if s > 0 else q, 'metal', 'negro')
        u = i*.5; M.cara([((u-.13)*b[0], -b[1], z1+.003), ((u+.13)*b[0], -b[1], z1+.003), ((u+.13)*b[0], b[1], z1+.003), ((u-.13)*b[0], b[1], z1+.003)], 'metal', 'negro')
def hito(g):
    """hito kilometrico antiguo, de piedra"""
    M = g.pieza('Hito'); x = PX; q = [(-.17, S0-.3), (.17, S0-.3), (.17, .0)]+[(.17*cos(a), .17*sin(a)) for a in np.linspace(.4, pi-.4, (6, 4, 2)[M.lv])]+[(-.17, .0)]; M.prisma([(x+u, z) for u, z in q], 'y', -.09, .09, 'hormigon', '#f3efe4'); M.rot([(x-.13, -.092, -.32), (x+.13, -.092, -.32), (x+.13, -.092, .02), (x-.13, -.092, .02)], 'km')
def pie_hm(g): M = g.pieza('Hito'); M.caja((PX-.09, -.06, S0-.3), (PX+.09, .06, -.05), 'hormigon', '#f3efe4', bis=.02); M.rot([(PX-.075, -.062, -.24), (PX+.075, -.062, -.24), (PX+.075, -.062, -.09), (PX-.075, -.062, -.09)], 'hm')

CAT = 'Medidas del Catálogo Oficial de Señales de Circulación Ferroviaria (BOE-A-2017-556).'; F = lambda nombre, tipo, notas, x=PX, **k: {'nombre': nombre, 'tipo': tipo, 'lado': 'derecha', 'poste_m': x, **k, 'notas': notas}
ORD = lambda c: [f'Foco_{q}' for q in c]
MODELOS = {
 'Senal_Alta_3': (alta(('verde', 'rojo', 'amarillo'), 'placa_s'), F('Señal alta de tres focos', 'senal_luminosa', 'De salida o de entrada. Verde, vía libre; amarillo, anuncio de parada; rojo, parada; verde y amarillo, anuncio de precaución. '+CAT, luces=ORD(('verde', 'rojo', 'amarillo')))),
 'Senal_Alta_4': (alta(('verde', 'rojo', 'blanco', 'amarillo'), 'placa_e'), F('Señal alta de cuatro focos', 'senal_luminosa', 'Como la de tres, con el blanco para el rebase autorizado (rojo y blanco). '+CAT, luces=ORD(('verde', 'rojo', 'blanco', 'amarillo')))),
 'Senal_Alta_5': (alta(('verde', 'rojo', 'blanco', 'azul', 'amarillo'), 'placa_e'), F('Señal alta de cinco focos', 'senal_luminosa', 'Añade el azul de la parada selectiva (rojo y azul). '+CAT, luces=ORD(('verde', 'rojo', 'blanco', 'azul', 'amarillo')))),
 'Senal_Avanzada': (alta(('verde', 'amarillo'), None), F('Señal avanzada', 'senal_luminosa', 'Anuncia la de entrada. '+CAT, luces=ORD(('verde', 'amarillo')))),
 'Senal_Baja_2': (baja((('rojo', 'blanco'),), 'placa_m'), F('Señal baja de maniobras de dos focos', 'senal_luminosa', 'Rojo, parada; blanco, movimiento autorizado. La que más se usa en una playa. Colocada a 2,25 m, cabe entre dos vías a 4,50. '+CAT, 2.25, luces=ORD(('rojo', 'blanco')))),
 'Senal_Baja_4': (baja((('rojo', 'blanco'), ('verde', 'amarillo')), 'placa_m'), F('Señal baja de cuatro focos', 'senal_luminosa', 'De salida desde una vía de apartado. Los focos rojo y blanco son los más próximos a la vía. '+CAT, 2.25, luces=ORD(('rojo', 'blanco', 'verde', 'amarillo')))),
 'Semaforo': (semaforo, F('Semáforo de un brazo', 'senal_mecanica', 'Brazo horizontal, parada; inclinado, vía libre. De noche, la lámpara luce a través de la lente que queda delante. Medidas supuestas.', luces=['Lampara'], animaciones={'Brazo_abrir': 1.5})),
 'Semaforo_Avanzada': (semaforo_avanzada, F('Semáforo de avanzada', 'senal_mecanica', 'Brazo amarillo con cola de pez: horizontal, la siguiente está en parada. Medidas supuestas.', luces=['Lampara'], animaciones={'Brazo_abrir': 1.5})),
 'Semaforo_Doble': (semaforo_doble, F('Semáforo de dos brazos', 'senal_mecanica', 'El brazo de arriba manda en la vía directa y el de abajo, en la desviada. Medidas supuestas.', luces=['Lampara'], animaciones={'Brazo_1_abrir': 1.5, 'Brazo_2_abrir': 1.5})),
 'Disco_Maniobras': (disco_maniobras, F('Señal mecánica baja de maniobras', 'senal_mecanica', 'Banda horizontal, parada; inclinada, paso. Medidas supuestas.', 2.25, luces=['Lampara'], animaciones={'Brazo_abrir': 1.0})),
 'Cartel_Anuncio_60': (cartel('anuncio60', .9, forma='disco'), F('Anuncio de velocidad máxima', 'cartel', 'Disco de 900 mm. '+CAT)),
 'Cartel_Velocidad_30': (cartel('v30', .9*math.sqrt(2), forma='rombo'), F('Velocidad máxima, 30 km/h', 'cartel', 'Rombo de 900 mm de lado. '+CAT, velocidad_kmh=30)),
 'Cartel_Velocidad_60': (cartel('v60', .9*math.sqrt(2), forma='rombo'), F('Velocidad máxima, 60 km/h', 'cartel', 'Rombo de 900 mm de lado. '+CAT, velocidad_kmh=60)),
 'Cartel_Velocidad_100': (cartel('v100', .9*math.sqrt(2), forma='rombo'), F('Velocidad máxima, 100 km/h', 'cartel', 'Rombo de 900 mm de lado. '+CAT, velocidad_kmh=100)),
 'Cartel_Silbar': (cartel('silbar', .6), F('Silbar', 'cartel', 'Forma y colores del Catálogo Oficial de Señales; el tamaño es aproximado.')),
 'Cartel_Limite_Maniobra': (cartel('limite', .3, bajo=.55, x=2.25), F('Punto límite de maniobra', 'cartel', 'Hasta aquí pueden llegar las maniobras. Forma y colores del Catálogo Oficial de Señales; el tamaño es aproximado.', 2.25)),
 'Cartel_Fin_Via': (cartel('fin_via', .8, .5), F('Ubicación de final de vía', 'cartel', 'Forma y colores del Catálogo Oficial de Señales; el tamaño es aproximado.')),
 'Cartel_Bajar_Pantografo': (cartel('panto', .7*math.sqrt(2), forma='rombo'), F('Bajar pantógrafos', 'cartel', 'Forma y colores del Catálogo Oficial de Señales; el tamaño es aproximado.')),
 'Pantalla_Proximidad_1': (cartel('prox1', .45, 1.4, bajo=.9), F('Pantalla de proximidad, una banda', 'cartel', 'La última de las tres que avisan de una señal avanzada. Forma y colores del Catálogo Oficial de Señales; el tamaño es aproximado.')),
 'Pantalla_Proximidad_2': (cartel('prox2', .45, 1.4, bajo=.9), F('Pantalla de proximidad, dos bandas', 'cartel', 'La segunda. Tamaño aproximado.')),
 'Pantalla_Proximidad_3': (cartel('prox3', .45, 1.4, bajo=.9), F('Pantalla de proximidad, tres bandas', 'cartel', 'La primera que ve el tren. Tamaño aproximado.')),
 'Punto_Kilometrico': (cartel('km', .5), F('Punto kilométrico', 'cartel', 'El número es de ejemplo: el juego puede poner otro encima. Tamaño aproximado.')),
 'Hito_Kilometrico': (hito, F('Hito kilométrico de piedra', 'cartel', 'Para líneas antiguas. Medidas supuestas.')),
 'Hito_Hectometrico': (pie_hm, F('Hito hectométrico', 'cartel', 'Medidas supuestas.')),
 'Piquete': (piquete, {'nombre': 'Piquete de entrevías', 'tipo': 'cartel', 'notas': 'Origen en su centro. Se pone entre las dos vías de un desvío donde sus ejes ya están a unos 3,8 m: un vagón parado no debe pasarlo. Forma del Catálogo Oficial de Señales.'})}
if __name__ == '__main__': lanzar('senales', MODELOS)
