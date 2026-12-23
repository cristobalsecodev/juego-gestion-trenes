"""Catenaria: postes con mensula, porticos rigidos, soportes colgados, anclaje y vanos de cable. Uso: python modelo.py [nombre | Prefijo*]...
Los soportes traen dos puntos vacios, Hilo y Sustentador. Un vano se tiende del Hilo de un soporte al del siguiente, en linea recta."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
S0 = TIERRA; ZH, HC, DES = HILO, 1.40, .20                         # hilo de contacto, altura del sistema y descentramiento
ZS = ZH+HC; PX = 3.10; ZV = 7.88                                 # sustentador, eje del poste y parte baja del dintel de un portico
def aislador(M, a, b, r=.055, n=6, c='marron'):
    """cadena de campanas de porcelana entre dos puntos"""
    a, b = V(a), V(b); L = (b-a).length
    if M.lv == 2: return M.cil(a, b, r*.8, 'metal', c, n=8)
    n = n if M.lv == 0 else 3; q = [(.02, 0)]
    for i in range(n): t = L*(i+.5)/n; q += [(.022, t-L/n*.3), (r, t-L/n*.12), (r*.9, t+L/n*.12), (.022, t+L/n*.3)]
    M.torno(a, b-a, q+[(.02, L)], 'metal', c, 12)
def poste(M, x, z1, w=.42, prof=.30, y=0, base=True):
    """poste tipico de dos perfiles en U unidos por barras en zigzag; se estrecha hacia arriba"""
    if base: M.caja((x-.45, y-.55, S0-.6), (x+.45, y+.55, S0+.10), 'hormigon', bis=.03)
    a, b = lambda z: w/2-(w/2-.10)*(z-S0)/(z1-S0), S0+.10
    for s in (1, -1): M.perfil((x+s*a(b), y, b), (x+s*a(z1), y, z1), prof, .08, 'metal', 'galva', (0, 1, 0), 'U', .010) if M.lv < 2 else M.viga((x+s*a(b), y, b), (x+s*a(z1), y, z1), .08, prof, 'metal', 'galva', (0, 1, 0))
    n = 13 if M.lv < 2 else 4; zs = np.linspace(b, z1-.1, n+1)
    for i, (p, q) in enumerate(zip(zs, zs[1:])):
        s = 1 if i % 2 else -1
        for k in (1, -1) if M.lv < 2 else (0,): M.viga((x+s*a(p), y+k*(prof/2+.005), p), (x-s*a(q), y+k*(prof/2+.005), q), .06, .010 if M.lv < 2 else .06, 'metal', 'galva', (0, 1, 0))
    M.caja((x-.13, y-prof/2, z1-.02), (x+.13, y+prof/2, z1), 'metal', 'galva')
def mensula(M, x0, des, sx=1):
    """mensula de tubo desde el poste (cara en x0) hasta la via, con sus aisladores y el brazo que coloca el hilo. des: descentramiento del hilo"""
    hs = V((des, 0, ZS)); a = V((x0, 0, 7.30)); b = V((x0, 0, 5.70)); f = hs+V((-.05*sx, 0, .06)); u = (f-a).normalized(); v = (f-b).normalized(); lv = M.lv
    for p in (a, b): M.caja((x0-.02, -.07, p.z-.09), (x0+.10, .07, p.z+.09), 'metal', 'griso') if lv < 2 else None
    M.cil(a, a+u*.14, .025, 'metal', 'griso', n=6); M.cil(b, b+v*.14, .03, 'metal', 'griso', n=6); aislador(M, a+u*.12, a+u*.55, .06, 6); M.cil(a+u*.55, f, .028, 'metal', 'galva', n=8); aislador(M, b+v*.12, b+v*.62, .075, 7); M.cil(b+v*.62, f, .040, 'metal', 'galva', n=10)
    # tubo de atirantado: sale de la diagonal y baja algo hacia el otro lado de la via
    j = b+(f-b)*.32; s = 1 if des*sx > 0 else -1      # el brazo siempre tira del hilo hacia fuera: desde el lado del poste (1) o desde el contrario (-1)
    e = V((des+(.95 if s > 0 else -.95)*sx, 0, ZH+.30)); t0 = V((min(e.x*sx, des*sx-.3)*sx-.35*sx, 0, ZH+.52)); M.cil(j, t0, .024, 'metal', 'galva', n=8); M.viga(V((t0.x+.12*sx, 0, ZH+.52)), f-V((0, 0, .12)), .014, .014, 'metal', 'griso') if lv < 2 else None
    k = V((e.x, 0, ZH+.52+(j.z-ZH-.52)*max(0, (e.x-t0.x)/(j.x-t0.x)))); M.cil(k, e, .015, 'metal', 'galva', n=6); w = V((des, 0, ZH+.02)); M.tubo([e, (e+w)/2+Z*.07, w+Z*.05, w], .013, 'metal', 'aluminio', 6)
    if lv < 2: M.caja((des-.04, -.05, ZS-.05), (des+.04, .05, ZS+.06), 'metal', 'griso'); M.caja((des-.02, -.04, ZH), (des+.02, .04, ZH+.045), 'metal', 'griso')
def con_poste(des):
    def f(g):
        M = g.pieza('Poste'); poste(M, PX, 7.93); mensula(M, PX-.17, des); g.nodo('Hilo', (des, 0, ZH)); g.nodo('Sustentador', (des, 0, ZS))
        if M.lv < 2: M.rot([(PX-.12, -.165, 1.7), (PX+.12, -.165, 1.7), (PX+.12, -.165, 1.94), (PX-.12, -.165, 1.94)], 'riesgo'); M.tubo([(PX+.18, .2, 7.5), (PX+.18, .2, S0)], .012, 'metal', 'griso', 5)
        aislador(M, (PX, 0, 7.93), (PX, 0, 8.20), .05, 4); g.nodo('Cable_Tierra', (PX, 0, 8.22))
    return f
def colgado(des):
    def f(g):
        """soporte de una via para colgarlo del dintel de un portico. Origen en el eje de la via, a la altura del carril"""
        M = g.pieza('Soporte'); x = 1.25; M.perfil((x, 0, ZV+.02), (x, 0, 5.53), .12, .10, 'metal', 'galva', (1, 0, 0), 'I', .012); M.caja((x-.12, -.12, ZV), (x+.12, .12, ZV+.03), 'metal', 'galva'); mensula(M, x-.06, des); g.nodo('Hilo', (des, 0, ZH)); g.nodo('Sustentador', (des, 0, ZS))
    return f
def portico(n):
    def f(g):
        """dintel de celosia sobre dos postes. Origen en el eje de la primera via (la de la izquierda); las demas, a 4,50 m"""
        M = g.pieza('Portico'); a, b = -PX, ENTREVIA*(n-1)+PX; poste(M, a, ZV+1.0, .46, .36); poste(M, b, ZV+1.0, .46, .36); celosia(M, (a-.35, 0, ZV+.42), (b+.35, 0, ZV+.42), .46, .74, .95, c='galva', e=.09)
        for i in range(n): g.nodo(f'Soporte_{i+1}', (ENTREVIA*i, 0, 0))
        if M.lv < 2: [M.rot([(x-.12, -.195, 1.7), (x+.12, -.195, 1.7), (x+.12, -.195, 1.94), (x-.12, -.195, 1.94)], 'riesgo') for x in (a, b)]
    return f
def anclaje(g):
    """poste donde acaban los cables, con su tirante y las pesas que los mantienen tensos. La linea llega desde -y"""
    M = g.pieza('Poste'); poste(M, PX, 7.93, .46, .36); y = 5.0; M.caja((PX-.5, y-.5, S0-.6), (PX+.5, y+.5, S0+.12), 'hormigon', bis=.03); M.cil((PX, .1, 7.5), (PX, y, S0+.1), .025, 'metal', 'galva', n=8); xs = PX-.42
    for z in (ZH, ZS): aislador(M, (xs, -1.05, z), (xs, -.55, z), .06, 7); M.cil((xs, -.55, z), (xs, -.1, z), .012, 'metal', 'griso', n=5); M.cil((xs, -1.25, z), (xs, -1.05, z), .012, 'metal', 'griso', n=5)
    c = (xs, .12, 6.03); M.cil((xs-.035, c[1], c[2]), (xs+.035, c[1], c[2]), .30, 'metal', 'galva', n=20); M.cil((xs-.06, c[1], c[2]), (PX-.1, c[1], c[2]), .035, 'metal', 'griso', n=8); M.viga((xs, -.1, ZH), (xs, -.12, ZS), .03, .05, 'metal', 'griso', (1, 0, 0)); M.cil((xs, -.1, 5.98), (xs, .0, 5.78), .010, 'metal', 'griso', n=4)
    P = g.pieza('Pesas', (xs, .44, 0)); P.cil((xs, .43, 6.03), (xs, .43, 2.6), .010, 'metal', 'griso', n=4); [P.cil((xs, .43, .9+i*.14), (xs, .43, 1.03+i*.14), .17, 'metal', 'gris' if i % 2 else 'griso', n=14) for i in range(12)] if M.lv < 2 else P.cil((xs, .43, .9), (xs, .43, 2.57), .17, 'metal', 'griso', n=10)
    M.viga((PX-.2, .43, 3.2), (xs, .43, 3.2), .04, .04, 'metal', 'galva'); g.nodo('Hilo', (xs, -1.25, ZH)); g.nodo('Sustentador', (xs, -1.25, ZS))
def vano(L):
    def f(g):
        """cables de un vano: hilo de contacto, sustentador en parabola y pendolas. Origen en el Hilo del primer soporte; corre recto hacia +y. Se estira a lo largo para ajustar el largo"""
        M = g.pieza('Cables'); lv = M.lv; n = 4; r = (.0085, .012, .018)[lv]; fl = min(.95, L*L/3600*.95); z = lambda y: HC-4*fl*(y/L)*(1-y/L)
        M.cil((0, 0, 0), (0, L, 0), r, 'metal', 'cobre', n=n, tapas=False); m = (14, 8, 4)[lv]; ys = [L*i/m for i in range(m+1)]; M.tubo([(0, y, z(y)) for y in ys], r, 'metal', 'cobre', n)
        k = max(3, round(L/6)); [M.viga((0, L*(i+.5)/k, 0), (0, L*(i+.5)/k, z(L*(i+.5)/k)), .009 if lv == 0 else .013, .009 if lv == 0 else .013, 'metal', 'cobre') for i in range(k)] if lv < 2 else None
        M.lv == 0 and [M.caja((-.014, L*(i+.5)/k-.02, -.004), (.014, L*(i+.5)/k+.02, .03), 'metal', 'griso') for i in range(k)]
    return f
def cable(L):
    def f(g): M = g.pieza('Cables'); r = (.008, .011, .016)[M.lv]; m = (10, 6, 3)[M.lv]; M.tubo([(0, L*i/m, -4*.5*(L/50)**2*(i/m)*(1-i/m)) for i in range(m+1)], r, 'metal', 'aluminio', 4)
    return f
NOR = 'Altura de catenaria (1,40 m), habitual en líneas convencionales de Adif. '; F = lambda nombre, tipo, notas, **k: {'nombre': nombre, 'tipo': tipo, **k, 'notas': notas}
P3 = lambda x, z, y=0: [round(x, 3), round(z, 3), round(y, 3)]
S = lambda d: dict(altura_hilo_m=ZH, descentramiento_m=d, hilo_m=P3(d, ZH), sustentador_m=P3(d, ZS))
MODELOS = {
 'Poste_Catenaria_Tira': (con_poste(DES), F('Poste de catenaria, hilo hacia el poste', 'poste_catenaria', NOR+'El hilo queda 20 cm hacia el lado del poste. Alterna con el otro en recta. Forma y medidas del poste supuestas.', lado='derecha', poste_m=PX, **S(DES))),
 'Poste_Catenaria_Empuja': (con_poste(-DES), F('Poste de catenaria, hilo hacia fuera', 'poste_catenaria', NOR+'El hilo queda 20 cm hacia el lado contrario del poste. Forma y medidas del poste supuestas.', lado='derecha', poste_m=PX, **S(-DES))),
 'Soporte_Portico_Tira': (colgado(DES), F('Soporte colgado de pórtico, hilo a la derecha', 'soporte_catenaria', 'Se cuelga de un nodo Soporte de un pórtico. Medidas supuestas.', **S(DES))),
 'Soporte_Portico_Empuja': (colgado(-DES), F('Soporte colgado de pórtico, hilo a la izquierda', 'soporte_catenaria', 'Se cuelga de un nodo Soporte de un pórtico. Medidas supuestas.', **S(-DES))),
 **{f'Portico_{n}': (portico(n), F(f'Pórtico rígido para {n} vías', 'portico_catenaria', 'Origen en el eje de la primera vía, la de la izquierda; las demás, a 4,50 m. Medidas supuestas.', vias=n, soportes_m=[P3(ENTREVIA*i, 0) for i in range(n)])) for n in (2, 3, 4, 6)},
 'Poste_Anclaje': (anclaje, F('Poste de anclaje con pesas', 'poste_catenaria', 'Al principio y al final de cada tramo de cable. La línea llega desde atrás; para el otro extremo se gira 180°. Medidas supuestas.', lado='derecha', poste_m=PX, altura_hilo_m=ZH, hilo_m=P3(PX-.42, ZH, -1.25), sustentador_m=P3(PX-.42, ZS, -1.25))),
 'Vano_50': (vano(50.), F('Cables de un vano de 50 m', 'vano_catenaria', 'Se estira a lo largo para vanos de 40 a 60 m.', largo_m=50.0, vano_min_m=40, vano_max_m=60)),
 'Vano_30': (vano(30.), F('Cables de un vano de 30 m', 'vano_catenaria', 'Para curvas: se estira de 22 a 40 m.', largo_m=30.0, vano_min_m=22, vano_max_m=40)),
 'Cable_50': (cable(50.), F('Cable de tierra de 50 m', 'vano_catenaria', 'Une los nodos Cable_Tierra de los postes.', largo_m=50.0, vano_min_m=20, vano_max_m=60))}
if __name__ == '__main__': lanzar('catenaria', MODELOS)
