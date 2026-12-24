"""Rios por tramos, arroyo, canal, cascada y orilla de lago. Uso: python modelo.py [nombre | Prefijo*]...
Los tramos avanzan hacia +y, que es hacia donde corre el agua. El terreno del juego se abre a los lados: la pieza trae las orillas y el agua."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from agu import *
MODELOS = {}; HONDO = -1.9
SEC = {'rio': dict(agua=8., fin=13.), 'arroyo': dict(agua=1.7, fin=4.), 'canal': dict(agua=5., fin=6.2)}
def con(i, x, y, giro, s, z=0): return {'id': i, 'posicion_m': [x, z, y], 'giro_grados': giro, 'seccion': s}
def pon(n, fn, nombre, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'agua', 'zona': 'Europa', 'niveles': 3, 'hunde_m': 2.6, **k, 'notas': notas})
def orilla(M, Y, L, sg, w, fin, sem, na=AGUA, z0=lambda y: 0., k=1.):
    """una orilla: hierba, talud de tierra y playa de guijarros que se mete bajo el agua. w: borde del agua; fin: hasta donde llega"""
    e = min(1, (fin-w)/5)*k; X = lambda b, s, a: (lambda y: sg*(b+a*e*onda(y, L, sem+s))); f = [(lambda y: sg*fin, 0.), (X(w+(fin-w)*.72, 1, .45), .03), (X(w+(fin-w)*.52, 2, .5), -.16), (X(w+(fin-w)*.34, 3, .5), na*.72), (X(w+(fin-w)*.12, 4, .5), na*.90), (X(w-.6*e, 5, .5), na-.45)]
    P = [[(x(y), y, z0(y)+z) for x, z in f] for y in Y]; P = P if sg < 0 else [p[::-1] for p in P]; q = lambda a, b: [p[a:b+1] for p in P] if sg < 0 else [p[5-b:6-a] for p in P]
    banda(M, q(0, 2), 's_hierba'); banda(M, q(2, 3), 's_tierra'); banda(M, q(3, 5), 's_rambla'); banda(M, [([(sg*fin, y, z0(y)-2.4), (sg*fin, y, z0(y))] if sg < 0 else [(sg*fin, y, z0(y)), (sg*fin, y, z0(y)-2.4)]) for y in Y], 's_tierra'); [tapa(M, P[i], z0(Y[i])-2.4, 's_tierra', i == 0) for i in (0, -1)]
def estela(E, x, y, t, i):
    """espuma detras de una piedra: se abre en dos y se va apagando hasta el color del agua"""
    n = 7 if E.lv == 0 else 4; L = t*4.2; r = np.random.default_rng(i)
    for sg in (-1, 1):
        P = [[(x+sg*t*(.55+.35*k-.32*(1-k)+.12*sin(9*k+i))-.0, y-t*.7+L*k, AGUA+.15-.10*k), (x+sg*t*(.60+.45*k+.30*(1-k)*min(1, 5*k+.3)+.10*sin(11*k+2*i)), y-t*.7+L*k, AGUA+.14-.10*k)][::sg] for k in np.linspace(0, 1, n)]; y0 = y-t*.7; banda(E, P, 's_espuma', c='#dfece6', tinte=lambda p: 1-.62*max(0, (p.y-y0)/L)**.8)
def tramo(s, L=12., sem=1, piedras=6, rapido=False, tira='s_rio'):
    q = SEC[s]; w, fin = q['agua'], q['fin']
    def f(g):
        M, A = g.pieza('Orilla'), g.pieza('Agua'); M.ang = 60; Y = ys(L, g.lv); [orilla(M, Y, L, sg, w, fin, sem+(sg > 0)*20) for sg in (-1, 1)]; r = np.random.default_rng(sem); n = 1 if not rapido else (8, 4, 2)[g.lv]; hw = w+.4*min(1, (fin-w)/5)
        xs = np.linspace(-hw, hw, n+1); banda(A, [[(x, y, AGUA+(.10*onda(y+x*2.3, L, 40)+.07*onda(y*1-x, L, 41, 4) if rapido and abs(x) < w else 0)) for x in xs] for y in Y], tira)
        for i in range(piedras):
            sg = 1 if i % 2 else -1; t = r.uniform(.35, 1.1)*min(1, w/4+.3); y = r.uniform(1.2, L-1.2); x = sg*(w+(fin-w)*r.uniform(-.05, .3)) if not rapido or i % 3 == 0 else r.uniform(-w*.8, w*.8); piedra(M, int(sem*50+i), (t*1.3, t, t*.8), (x, y, AGUA-.05+(.1 if rapido else 0)), tope=2, giro=i*70)
            if rapido and i % 3 and g.lv < 2: estela(g.pieza('Espuma'), x, y, t, i)
    return f
def prec(n, s, fn, nombre, notas='', L=12, **k): pon(n, fn, nombre, notas or 'Se repite y se dobla. La textura del agua corre hacia +Z.', seccion=s, largo_m=L, se_repite=True, doblable=True, ancho_m=2*SEC[s]['fin'], agua_m=AGUA, conexiones=[con('A', 0, 0, 180, s), con('B', 0, L, 0, s)], **k)
prec('Rio', 'rio', tramo('rio', piedras=7), 'Río'); prec('Rio_Rapidos', 'rio', tramo('rio', piedras=14, sem=1, rapido=True), 'Río con rápidos', 'Encaja con `Rio`. La pieza `Espuma` puede moverse aparte.'); prec('Arroyo', 'arroyo', tramo('arroyo', piedras=7, sem=3), 'Arroyo')
def canal(L):
    def f(g):
        """rio encauzado entre muros de piedra, para cruzar una ciudad"""
        M, A = g.pieza('Muros'), g.pieza('Agua'); Y = ys(L, g.lv, (4, 4, 12)); banda(A, [[(-5, y, AGUA-.9), (5, y, AGUA-.9)] for y in Y], 's_rio')
        for sg in (-1, 1):
            for a, b in zip(Y, Y[1:]):
                q = [(sg*5, a, -2.6), (sg*5, b, -2.6), (sg*5.0, b, -.05), (sg*5.0, a, -.05)]; M.cara(q[::-1] if sg > 0 else q, 'piedra', mundo=True)
            for a, b in zip(Y, Y[1:]): M.caja((sg*4.92, a, -.05), (sg*5.5, b, .12), 'hormigon', '#d8ccb4', caras='xXZz', eje=(0, 1, 0)); banda(M, [[(min(sg*5.5, sg*6.2), y, .02), (max(sg*5.5, sg*6.2), y, .02)] for y in (a, b)], 's_acera'); q = [(sg*6.2, a, -2.6), (sg*6.2, b, -2.6), (sg*6.2, b, .02), (sg*6.2, a, .02)]; M.cara(q if sg > 0 else q[::-1], 'piedra')
            [tapa(M, [(sg*5, y, .0), (sg*6.2, y, .02)], -2.6, 'piedra', y == 0) for y in (0, L)]
            for y in ((1, 3, 5, 7, 9, 11) if g.lv < 2 else (1, 11)): M.cil((sg*5.2, y, .12), (sg*5.2, y, 1.1), .025, 'metal', 'negro', n=6)
            for z in (.62, 1.1): [M.cil((sg*5.2, a, z), (sg*5.2, b, z), .02, 'metal', 'negro', n=6, tapas=False) for a, b in zip(Y, Y[1:])]
    return f
prec('Canal', 'canal', canal(12), 'Río encauzado por la ciudad', 'Muros de piedra y barandilla. El agua queda a −2,0 m. Se repite y se dobla.'); MODELOS['Canal'][1]['agua_m'] = AGUA-.9
def cambia(a, b, L=12):
    def f(g):
        """de un cauce a otro mas ancho o mas estrecho"""
        M, A = g.pieza('Orilla'), g.pieza('Agua'); M.ang = 60; Y = ys(L, g.lv); e = lambda y: (lambda k: k*k*(3-2*k))(y/L); I = lambda k, y: SEC[a][k]+(SEC[b][k]-SEC[a][k])*e(y)
        for sg in (-1, 1):
            P = []
            for y in Y:
                w, fin = I('agua', y), I('fin', y); r = []
                for i, (u, z) in enumerate(((1, 0.), (.72, .03), (.52, -.16), (.34, AGUA*.72), (.12, AGUA*.90), (None, AGUA-.45))):
                    c = []
                    for s, se in ((a, 3), (b, 1)): q = SEC[s]; k = min(1, (q['fin']-q['agua'])/5); d = 0 if i == 0 else (.45 if i == 1 else .5)*k*onda(y, 12, se+(sg > 0)*20+i); c.append((q['agua']-.6*k if u is None else q['agua']+(q['fin']-q['agua'])*u)+d)
                    r.append((sg*(c[0]+(c[1]-c[0])*e(y)), y, z))
                P.append(r if sg < 0 else r[::-1])
            q = lambda i, j: [p[i:j+1] for p in P] if sg < 0 else [p[5-j:6-i] for p in P]; banda(M, q(0, 2), 's_hierba'); banda(M, q(2, 3), 's_tierra'); banda(M, q(3, 5), 's_rambla'); [tapa(M, P[i], -2.4, 's_tierra', i == 0) for i in (0, -1)]; banda(M, [([(sg*I('fin', y), y, -2.4), (sg*I('fin', y), y, 0)])[::-sg] for y in Y], 's_tierra')
        banda(A, [[(-I('agua', y)-.3, y, AGUA), (I('agua', y)+.3, y, AGUA)] for y in Y], 's_rio')
    return f
pon('Paso_Arroyo_Rio', cambia('arroyo', 'rio'), 'De arroyo a río', agua_m=AGUA, conexiones=[con('A', 0, 0, 180, 'arroyo'), con('B', 0, 12, 0, 'rio')])
def cascada(g, H=14.):
    """el rio cae por un escalon de roca de 14 m y sigue por abajo"""
    lv = g.lv; M, R, A = g.pieza('Orilla'), g.pieza('Roca'), g.pieza('Agua'); M.ang = 60; R.ang = 50; Y0, Y1 = 9.6, 24.; w = SEC['rio']['agua']; e = lambda x: 1/(1+math.exp((abs(x)-6.2)*1.6))                # 1 en el cauce, 0 fuera
    for sg in (-1, 1): Y = [y for y in ys(12, lv) if y < 9.]+[9.]; orilla(M, Y, 12, sg, w, 13., 1+(sg > 0)*20, z0=lambda y: H); Y = [y for y in ys(24, lv) if y > 15.7]; orilla(M, Y, 12, sg, w, 13., 1+(sg > 0)*20)
    xs = np.linspace(-13, 13, (27, 14, 7)[lv]); N = (18, 9, 4)[lv]; P = []; top = lambda x: H-1.6*e(x)*1.0-(.9 if abs(x) < 9.5 else 0)*(1-e(x))
    X = lambda x: x
    for i in range(N+1):
        t = i/N; fila = []
        for x in xs: z = top(x)*(1-t)+(-2.0)*t; ru = (rocas.olas(np.array([[x*.16, t*2.2, 3.]]), 7, 1.0, 3)[0]*1.1+.55*math.floor(t*4+.3*sin(x*.6)))*(.25+.75*sin(pi*min(1, t*1.15+.02))) if 0 < t else 0; fila.append((x, 9.0+t*3.4+ru*(1-.45*e(x)), z+(.25*sin(x*1.7+5*t) if 0 < t < 1 else 0)))
        P.append(fila)
    banda(R, P, 's_granito'); banda(R, [[(x, 7.5, H-1.9 if abs(x) < 8.4 else H+(-.9 if abs(x) < 9.5 else -.02)) for x in xs], P[0]], 's_granito'); banda(R, [[(x, P[-1][j][1]-.2, -.9 if abs(x) > 8 else -2.0) for j, x in enumerate(xs)], [(x, 16.8, -.04 if abs(x) > 11.5 else -1.4) for x in xs]], 's_rambla')
    for sg in (-1, 1): c = [(sg*13, 12.2, -2.5), (sg*13, 16.9, -2.5), (sg*13, 16.9, -.03), (sg*13, 12.2, -.9)]; R.poli(c if sg > 0 else c[::-1], 's_granito', mundo=False)
    for sg in (-1, 1): c = [(sg*13, 7., H), *[(sg*13, q[0 if sg < 0 else -1][1], q[0 if sg < 0 else -1][2]) for q in P], (sg*13, 7., -2.)]; R.poli(c if sg < 0 else c[::-1], 's_granito', mundo=False)
    R.cara([(-13, 7., -2.), (13, 7., -2.), (13, 7., H-1.5), (-13, 7., H-1.5)], 's_granito'); ax = np.linspace(-6.6, 6.6, (12, 7, 4)[lv]); banda(A, [[(-8.4, y, H+AGUA), (8.4, y, H+AGUA)] for y in (0, 4, 8.)], 's_rio'); banda(A, [[(x*8.4/6.6*(1-k)+x*k, 8.+1.4*k, H+AGUA-.12*k*k) for x in ax] for k in (0, .5, 1)], 's_rio'); C = g.pieza('Cascada'); n = (14, 7, 3)[lv]
    banda(C, [[(x*(1-.10*t+.05*sin(9*t)), 9.4+.7*t**.5*3.0+1.6*t+.16*sin(x*2.3+3*t)*(t > 0), H+AGUA-.12-(H-.3)*t**1.35) for x in ax] for t in np.linspace(0, 1, n+1)], 's_espuma', corre=True); banda(A, [[(-8.4, y, AGUA), (8.4, y, AGUA)] for y in (11.5, 16, 20, 24)], 's_rio')
    E = g.pieza('Espuma'); k = E.lados(20); banda(E, [[(rr*7.6*cos(a), 13.6+rr*2.6*sin(a)*(1+.12*sin(5*a)), AGUA+.22*(1-rr)+.03) for a in np.linspace(0, 2*pi, k+1)[::-1]] for rr in (.05, .6, 1)], 's_espuma'); r = np.random.default_rng(8)
    for i in range(16): sg = 1 if i % 2 else -1; t = r.uniform(.8, 2.4); piedra(R, 90+i, (t*1.3, t, t*.9), (sg*r.uniform(6.6, 11.5), r.uniform(12.5, 18), -1.0), tope=2, giro=i*50)
    g.nodo('Bruma', (0, 13.6, AGUA+.5))
pon('Cascada', cascada, 'Cascada de 14 m', 'El río entra por arriba (A, a 14 m) y sale por abajo (B). `Bruma` es el sitio para la nube de gotas. El terreno tiene que hacer el mismo escalón a los lados.', agua_m=AGUA, conexiones=[con('A', 0, 0, 180, 'rio', 14), con('B', 0, 24, 0, 'rio')], clase_='obra')
def lago(g): L = 12.; M, A = g.pieza('Orilla'), g.pieza('Agua'); M.ang = 60; Y = ys(L, g.lv); M.T = Matrix.Translation((13, 0, 0)); orilla(M, Y, L, -1, 8., 13., 61); M.T = Matrix(); banda(A, [[(4.6, y, AGUA), (12, y, AGUA)] for y in Y], 's_rio'); r = np.random.default_rng(6); [piedra(M, 200+i, (t*1.3, t, t*.8), (r.uniform(3.2, 6), r.uniform(1.2, 10.8), AGUA-.05), tope=2, giro=i*70) for i in range(4) for t in (r.uniform(.4, 1.1),)]
pon('Orilla_Lago', lago, 'Orilla de lago', 'El terreno queda a la izquierda (x = 0) y el agua a la derecha, hasta x = 12. Se repite y se dobla; el resto del lago se rellena con `Lamina_Lago`.', largo_m=12, se_repite=True, doblable=True, agua_m=AGUA)
def lamina(t, z, L=48.):
    def f(g): n = (6, 3, 1)[g.lv]; x = np.linspace(0, L, n+1); banda(g.pieza('Agua'), [[(a, b, z) for a in x] for b in x], t)
    return f
pon('Lamina_Lago', lamina('s_rio', AGUA), 'Agua de lago o embalse, 48 × 48 m', 'Se repite en las dos direcciones. Origen en una esquina.', largo_m=48, agua_m=AGUA)
if __name__ == '__main__': lanzar('rios', MODELOS)
