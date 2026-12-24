"""Puentes, presa, azud, molino de agua y esclusa. Uso: python modelo.py [nombre | Prefijo*]...
Los puentes van a lo largo de +y y cruzan un rio que corre a lo largo de x; z = 0 es el terreno de la orilla."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from agu import *
MODELOS = {}; SI = '#d8ccb4'; GA = 'galva'
def pon(n, fn, nombre, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'obra', 'zona': 'Europa', 'niveles': 3, **k, 'notas': notas})
def con(i, y, giro, s): return {'id': i, 'posicion_m': [0, 0, y], 'giro_grados': giro, 'seccion': s}
def rasante(L, alto): return lambda y: alto*max(0, 1-((y-L/2)/(L/2))**2)
def puente_piedra(g, L=36., W=2.75, H=2.6):
    """puente viejo de tres arcos, con la calle de adoquin en lomo de asno"""
    M = g.pieza('Puente'); lv = g.lv; ra = rasante(L, H); N = (24, 12, 6)[lv]; na = (14, 8, 5)[lv]; ar = [(7.4, 3.0, -1.5), (18., 5.0, -2.6), (28.6, 3.0, -1.5)]; t = W+.45; Yt = [L*i/N for i in range(N+1)]
    arc = [[(c-R*cos(pi*i/na), z+R*.86*sin(pi*i/na)) for i in range(na+1)] for c, R, z in ar]; lin_ = [(0, -4.)]+[q for (c, R, z), a in zip(ar, arc) for q in [(c-R, -4.), *a, (c+R, -4.)]]+[(L, -4.)]+[(y, ra(y)) for y in Yt[::-1]]
    for sg in (-1, 1):
        p = [(sg*t, *q) for q in lin_]; M.poli(p if sg > 0 else p[::-1], 'piedra', eje=(0, 1, 0))
        for (c, R, z), a in zip(ar, arc):                       # dovelas
            if lv == 2: continue
            o = [(c-(R+.5)*cos(pi*i/na), z+(R*.86+.5)*sin(pi*i/na)) for i in range(na+1)]; x = sg*(t+.06); M.n += 1
            for i in range(na): q = [(x, *a[i]), (x, *a[i+1]), (x, *o[i+1]), (x, *o[i])]; M.cara(q if sg > 0 else q[::-1], 'hormigon', SI, nuevo=False); q = [(sg*t, *o[i]), (sg*t, *o[i+1]), (x, *o[i+1]), (x, *o[i])]; M.cara(q[::-1] if sg > 0 else q, 'hormigon', SI, nuevo=False); q = [(sg*t, *a[i]), (sg*t, *a[i+1]), (x, *a[i+1]), (x, *a[i])]; M.cara(q if sg > 0 else q[::-1], 'hormigon', SI, nuevo=False)
        for a, b in zip(Yt, Yt[1:]): M.piel([[(x, y, ra(y)+z) for x, z in ((sg*W, -.05), (sg*t, -.05), (sg*t, .95), (sg*W, .95))] for y in (a, b)], 'piedra', tapas=a == 0 or b == L); M.piel([[(x, y, ra(y)+z) for x, z in ((sg*(W-.06), .95), (sg*(t+.06), .95), (sg*(t+.06), 1.08), (sg*(W-.06), 1.08))] for y in (a, b)], 'hormigon', SI, tapas=a == 0 or b == L)
        for y in (12.0, 24.3):                                   # tajamares
            q = [(sg*t, y-1.35), (sg*(t+1.5), y), (sg*t, y+1.35)]; q = q if sg > 0 else q[::-1]; [M.cara([(*q[i], -4.), (*q[i+1], -4.), (*q[i+1], .6), (*q[i], .6)], 'piedra') for i in (0, 1)]; M.cara([(*q[0], .6), (*q[1], .6), (sg*t, y, 1.5)], 'hormigon', SI); M.cara([(*q[1], .6), (*q[2], .6), (sg*t, y, 1.5)], 'hormigon', SI)
    for (c, R, z), a in zip(ar, arc):
        M.n += 1
        for p, q in zip(a, a[1:]): M.cara([(-t, *p), (-t, *q), (t, *q), (t, *p)], 'piedra', eje=(1, 0, 0), nuevo=False)
        for s in (-1, 1): q = [(-t, c+s*R, -4.), (t, c+s*R, -4.), (t, c+s*R, z), (-t, c+s*R, z)]; M.cara(q if s > 0 else q[::-1], 'piedra')
    banda(M, [[(x, y, ra(y)+.06) for x in (-W, -.3)] for y in Yt], 's_adoquin'); banda(M, [[(x, y, ra(y)+.06) for x in (.3, W)] for y in Yt], 's_adoquin'); banda(M, [[(x, y, ra(y)+.06) for x in (-.3, .3)] for y in Yt], 's_acera', c='#c9c1b2'); [M.cara(q, 'piedra') for q in ([(-t, 0, -4), (t, 0, -4), (t, 0, .05), (-t, 0, .05)], [(t, L, -4), (-t, L, -4), (-t, L, .05), (t, L, .05)])]
pon('Puente_Piedra', puente_piedra, 'Puente de piedra de tres arcos', 'Para la calle de adoquín (sección `pueblo`). Mide 36 m y sube 2,6 m en el centro. Salva `Rio`, que mide 26 m de orilla a orilla.', largo_m=36, hunde_m=4., conexiones=[con('A', 0, 180, 'pueblo'), con('B', 36, 0, 'pueblo')])
def puente_carretera(g, L=36.):
    """puente de hormigon de tres vanos para la carretera"""
    M = g.pieza('Puente'); C = 'cemento'; Y = ys(L, g.lv, (3, 6, 12)); P = [(-5.4, .06), (-5.4, -.35), (-3.0, -.55), (-2.4, -1.35), (2.4, -1.35), (3.0, -.55), (5.4, -.35), (5.4, .06)]
    M.piel([[(x, y, z) for x, z in P] for y in (0, L)], 'hormigon', C, abierto=True, tapas=False); [M.poli([(x, y, z) for x, z in (P if y == 0 else P[::-1])], 'hormigon', C) for y in (0, L)]
    for x0, x1, t in ((-4.5, -3.575, 's_calzada'), (-3.425, -.06, 's_calzada'), (.06, 3.425, 's_calzada'), (3.575, 4.5, 's_calzada')): banda(M, [[(x0, y, .06), (x1, y, .06)] for y in Y], t)
    for x0, x1 in ((-3.575, -3.425), (3.425, 3.575), (-.06, .06)): banda(M, [[(x0, y, .06), (x1, y, .06)] for y in Y], 's_acera', c='#ffffff')
    for sg in (-1, 1):
        M.piel([[(sg*x, y, z) for x, z in ((4.5, .06), (4.5, .32), (5.4, .32), (5.4, .06))] for y in (0, L)], 'hormigon', None); n = 18 if g.lv < 2 else 6
        for i in range(n+1): M.viga((sg*5.1, .08+(L-.16)*i/n, .3), (sg*5.1, .08+(L-.16)*i/n, 1.25), .07, .07, 'metal', GA)
        [M.viga((sg*5.1, 0, z), (sg*5.1, L, z), .06, .10, 'metal', GA) for z in (.65, .95, 1.27)]
    for y in (11.5, 24.5): M.caja((-3.2, y-.55, -1.95), (3.2, y+.55, -1.35), 'hormigon', C); [M.cil((x, y, -5.5), (x, y, -1.95), .5, 'hormigon', C, n=16) for x in (-1.9, 1.9)]
    for y, s in ((0, 1), (L, -1)): M.caja((-5.4, min(y, y+s*1.1), -4.), (5.4, max(y, y+s*1.1), -1.36), 'hormigon', C); [M.caja((min(q*4.9, q*5.4), min(y, y+s*2.6), -4), (max(q*4.9, q*5.4), max(y, y+s*2.6), -.38), 'hormigon', C) for q in (-1, 1)] if 0 else None
pon('Puente_Carretera', puente_carretera, 'Puente de carretera sobre un río', 'Sección `carretera`. Mide 36 m y salva `Rio`. El tablero queda a la altura de la carretera.', largo_m=36, hunde_m=5.5, conexiones=[con('A', 0, 180, 'carretera'), con('B', 36, 0, 'carretera')])
def presa(g, L=84., H=24.):
    """presa de gravedad con aliviadero en el centro. El rio corre hacia +y; el embalse queda detras (y < 0). z = 0 es la orilla de aguas abajo"""
    M, W, La = g.pieza('Presa'), g.pieza('Ventanas'), g.pieza('Lampara'); C = 'cemento'; x0, x1 = -L/2, L/2; B = -3.; T = H; va = 13.5
    pf = [(0, B), (17.5, B), (5.0, T-5.5), (5.0, T), (0, T)]
    for a, b in ((x0, -va), (va, x1)): n = max(1, round((b-a)/9.5)); [M.prisma([(y, z) for y, z in pf], 'x', a+(b-a)*i/n, a+(b-a)*(i+1)/n-(.04 if i < n-1 else 0), 'hormigon', C) for i in range(n)]
    k = (14, 8, 4)[g.lv]; oj = [(0, B)]+[(0, T-5.)]+[(1.2+(17.5-1.2)*t, (T-4.2)+(B+3.2-(T-4.2))*(t**1.45*.55+t*.45)) for t in np.linspace(0, 1, k+1)]+[(20.5, B+2.9), (20.5, B)]
    M.prisma(oj, 'x', -va, va, 'hormigon', C); A = g.pieza('Agua'); ch = oj[2:-2]+[(20.5, B+2.9)]
    for i in range(3):
        a = -va+1.5+i*8.5; b = a+7.; banda(A, [[(a+.3*t/len(ch), y+.10, z+.14), (b-.3*t/len(ch), y+.10, z+.14)] for t, (y, z) in enumerate(ch)], 's_espuma', corre=True)
        M.caja((a, .9, T-4.6), (b, 1.15, T-1.7), 'metal', '#4b6f86'); M.lv < 2 and [M.caja((a, 1.15, z), (b, 1.35, z+.18), 'metal', '#3e5d70') for z in (T-4.4, T-3.2, T-2.1)]
    for x in (-va, -va+8.5, -va+17, -va+25.5): M.caja((x-.0, -1.6, T-7), (x+1.5, 6.2, T-.6), 'hormigon', C)
    for sg in (-1, 1): q = [(20.5, B), (20.5, B+5), (15., B+8.5), (6., T-3.4), (4, T-3.4), (4, B)]; M.prisma(q, 'x', sg*va-(.5 if sg > 0 else -.5)*1-.5, sg*va-(.5 if sg > 0 else -.5)+.5, 'hormigon', C)
    M.caja((-va, -.3, T-.6), (va, 5.3, T-.05), 'hormigon', C); banda(M, [[(x, y, T+.06) for x in (x0, x1)] for y in (.9, 4.6)], 's_calzada')
    for y0, y1 in ((-.3, .5), (4.7, 5.4)): M.caja((x0, y0, T-.3), (x1, y1, T+.18), 'hormigon', C); M.caja((x0, (y0 if y0 < 0 else y1-.3), T+.18), (x1, (y0+.3 if y0 < 0 else y1), T+1.1), 'hormigon', C)
    for x in np.arange(x0+6, x1, 12): M.cil((x, .3, T+.18), (x, .3, T+5.2), .06, 'metal', GA, n=8); M.viga((x, .3, T+5.2), (x, 1.5, T+5.4), .08, .08, 'metal', GA); La.caja((x-.12, 1.2, T+5.30), (x+.12, 1.9, T+5.36), 'M_Lampara')
    for x in (-5.5, 3.): caja_muros(M, x+.2, x+3.2, -2.6, .4, T-.05, T+3.4, .25, 'revoco', '#d9d2c2', {'S': [(.5, 2.5, T+1.3, T+2.6)]}); ventana(M, W, (x+.2, -2.6), (1, 0), .5, 2.5, T+1.3, T+2.6, .25, 'griso'); M.caja((x, -2.8, T+3.4), (x+3.4, .6, T+3.65), 'hormigon', C); M.caja((x+.2, -2.6, T-1.2), (x+3.2, .4, T-.05), 'hormigon', C)
    # central electrica al pie
    bx = (22., 38., 19., 30.); hs = {'N': [(1.5+3.6*i, 3.9+3.6*i, 3., 7.) for i in range(4)], 'O': [(3, 7.5, 0, 5.4)]}; caja_muros(M, *bx, -3., 9., .4, 'hormigon', '#dcd8cc', hs); M.caja((21.6, 18.6, 9), (38.4, 30.4, 9.5), 'hormigon', C)
    a, d = LADO['N'](bx); [ventana(M, W, a, d, *h, .4, 'griso', 3, 3) for h in hs['N']]; hoja(M, *LADO['O'](bx), 3, 7.5, 0, 5.4, .15, c='#4b6f86', marco='#3e5d70')
    for x in (26., 34.): M.cil((x, 9.5 if 0 else 12., 6.), (x, 19.2, 2.2), 1.05, 'metal', '#8fa3ad', n=16)
    for x in (41.5,): 
        for y in (20., 25.): M.caja((x-1.2, y-1.5, 0), (x+1.2, y+1.5, .4), 'hormigon'); M.caja((x-.8, y-1.1, .4), (x+.8, y+1.1, 2.6), 'metal', 'grisc'); [M.torno((x+k*.5, y, 2.6), (0, 0, 1), [(.10, 0), (.10, .12), (.06, .2), (.10, .32), (.06, .42), (.10, .54), (.03, .7)], 'metal', 'marron', 8) for k in (-1, 0, 1)]
    g.nodo('Bruma', (0, 21, 0)); g.nodo('Cable_1', (41, 20, 3.3)); g.nodo('Cable_2', (41.5, 20, 3.3)); g.nodo('Cable_3', (42, 20, 3.3))
pon('Presa', presa, 'Presa con central eléctrica', 'El río corre hacia +Z. Detrás (Z < 0) va el embalse, a +21,5 m: se rellena con `Lamina_Lago`. Por encima pasa un camino. Los extremos se meten en el terreno. `Cable_1` a `Cable_3` son la salida del tendido.', largo_m=84, hunde_m=3.1, embalse_m=21.5, luces=['Lampara'])
def azud(g):
    """presa baja que cruza un rio en diagonal"""
    M, A = g.pieza('Azud'), g.pieza('Agua'); h = AGUA; M.prisma([(-.6, -2.6), (3.4, -2.6), (3.4, h-.05), (.6, h+1.05), (-.6, h+1.05)], 'x', -8.6, 8.6, 'piedra'); xs = np.linspace(-7.8, 7.8, (9, 5, 2)[g.lv]); banda(A, [[(x, y, z) for x in xs] for y, z in ((-.62, h+1.10), (.55, h+1.12), (2., h+.62), (3.5, h+.06), (4.6, h+.05))], 's_espuma', corre=True); [M.caja((min(s*7.8, s*8.8), -1., -2.6), (max(s*7.8, s*8.8), 3.8, h+1.7), 'piedra') for s in (-1, 1)]
pon('Azud', azud, 'Azud', 'Presa baja que se pone encima de `Rio`, con el agua corriendo hacia +Z. Aguas arriba, el agua sube 1 m: se puede poner otra lámina encima.', hunde_m=2.6)
def molino(g):
    """molino de agua, con la rueda en el costado del rio (x < 0)"""
    M, W = g.pieza('Molino'), g.pieza('Ventanas'); b = (0, 9, -5, 5); hs = {'S': [(3.8, 5.0, 0, 2.2), (1.2, 2.1, 1.1, 2.2), (6.8, 7.7, 1.1, 2.2), (2.2, 3.1, 3.7, 4.7), (5.9, 6.8, 3.7, 4.7)], 'E': [(2.4, 3.3, 1.1, 2.2), (6.6, 7.5, 1.1, 2.2)], 'O': [(1.6, 2.4, 3.3, 4.2)]}
    caja_muros(M, *b, -3., 5.4, .5, 'piedra', None, hs)
    for k, H in hs.items(): a, d = LADO[k](b); [ventana(M, W, a, d, *h, .5, '#6b4a30', 2, 2) if h[2] > .5 else hoja(M, a, d, *h, .2, t='madera', c='#7a5a3c', marco='#5d4632') for h in H]
    dos_aguas(M, 0, 9, -5, 5, 5.4, 3.1, .5, .14, 'teja', hastial='piedra', eh=.5); M.caja((6.6, 1.6, 7), (7.4, 2.4, 9.6), 'piedra'); M.caja((6.5, 1.5, 9.6), (7.5, 2.5, 9.75), 'hormigon')
    R = g.pieza('Rueda', (-1.5, 0, .6)); r = 2.5; n = 16; k = R.lados(28); mad = '#6f5a42'
    for x in (-2.1, -.9): R.piel([[(x+e, rr*cos(a), .6+rr*sin(a)) for rr, e in ((r-.3, -.05), (r, -.05), (r, .05), (r-.3, .05))] for a in np.linspace(0, 2*pi, k, endpoint=False)], 'madera', mad, tapas=False, cierra=True); [R.viga((x, 0, .6), (x, (r-.2)*cos(a), .6+(r-.2)*sin(a)), .1, .1, 'madera', mad, (1, 0, 0)) for a in np.linspace(0, 2*pi, 8, endpoint=False)]
    for i in range(n if g.lv < 2 else 8): a = 2*pi*i/n*(1 if g.lv < 2 else 2); R.viga((-2.1, (r-.22)*cos(a), .6+(r-.22)*sin(a)), (-.9, (r-.22)*cos(a), .6+(r-.22)*sin(a)), .05, .5, 'madera', '#7d674c', (0, cos(a), sin(a)))
    R.cil((-2.5, 0, .6), (.1, 0, .6), .16, 'madera', '#5d4a36', n=10); M.caja((-3.1, -.4, -3), (-2.45, .4, .5), 'piedra'); g.gira('Rueda', 'Rueda_girar', 'x', [(0, 0), (3, 120), (6, 240), (9, 360)])
pon('Molino_Agua', molino, 'Molino de agua', 'Se pone en la orilla con la rueda dentro del río: el río corre por su izquierda (−X). La rueda gira una vuelta en 9 s (`Rueda_girar`).', hunde_m=3., animaciones={'Rueda_girar': 9.0})
def esclusa(g, L=48., W=6.):
    """esclusa de canal: camara entre dos parejas de puertas. El barco avanza hacia +y; aguas arriba en y = 0"""
    M, A = g.pieza('Esclusa'), g.pieza('Agua'); C = 'cemento'; na, nb = -1.1, -3.6
    for s in (-1, 1): a, b = sorted((s*W, s*(W+1.6))); M.caja((a, 0, -6.), (b, L, .0), 'piedra', None, caras='xXyYz'); M.caja((a-(.05 if s > 0 else 0), 0, .0), (b+(.05 if s < 0 else 0), L, .16), 'hormigon', SI); [M.torno((s*(W+.7), y, .16), (0, 0, 1), [(.13, 0), (.13, .32), (.2, .36), (.2, .45)], 'metal', 'negro', 10) for y in np.arange(8, L-4, 8)]; M.escalera(s*W, 24, -5.4, .15, (-s, 0), .4)
    banda(A, [[(-W, y, na), (W, y, na)] for y in (0, 6.2)], 's_rio'); banda(A, [[(-W, y, nb), (W, y, nb)] for y in (6.2, 24, L)], 's_rio')
    for i, (y, z) in enumerate(((6., -1.0), (42., -1.0))):
        for s in (-1, 1):
            n = f'Puerta_{2*i+(1 if s < 0 else 2)}'; P = g.pieza(n, (s*W, y, 0)); a, b = V((s*W, y, 0)), V((0, y-2.2, 0)); P.viga(a+Z*-2.9, b+Z*-2.9, .3, 6.0, 'madera', '#4d4236'); d = (a-b).normalized(); P.viga(b+Z*.3, a+d*3.6+Z*.55, .3, .32, 'madera', 'blanco'); P.lv < 2 and [P.viga(a+Z*q, b+Z*q, .42, .18, 'metal', 'negro') for q in (-.2, -1.6, -3.)]
            g.gira(n, f'{n}_abrir', 'z', [(0, 0), (6, s*70)])
    M.caja((W+4, 18, -.3), (W+4, 18, -.3)) if 0 else None
pon('Esclusa', esclusa, 'Esclusa de canal', 'Cámara de 36 × 12 m entre dos parejas de puertas (`Puerta_1` a `Puerta_4`, cada una con su animación `_abrir`). El agua baja 2,5 m de un lado a otro. El nivel de la cámara lo mueve el juego con la pieza `Agua`.', largo_m=48, hunde_m=6., animaciones={f'Puerta_{i}_abrir': 6.0 for i in (1, 2, 3, 4)})
if __name__ == '__main__': lanzar('obras', MODELOS)
