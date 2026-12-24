"""Costa: playa, acantilado, escollera, mar, faro, rocas y embarcadero. Uso: python modelo.py [nombre | Prefijo*]...
Los tramos avanzan hacia +y con la tierra a la izquierda (x = 0) y el mar a la derecha."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from agu import *
MODELOS = {}; MAR = -2.5                                          # nivel del mar bajo el terreno: el mismo que en Muelle_Puerto
def pon(n, fn, nombre, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'costa', 'zona': 'Europa', 'niveles': 3, 'hunde_m': 4., 'mar_m': MAR, **k, 'notas': notas})
def cil3(y, L): R = L/2/pi; return R*cos(2*pi*y/L), R*sin(2*pi*y/L)      # para que el ruido se repita cada L metros
def playa(dunas, L=24.):
    def f(g):
        M, A, E = g.pieza('Playa'), g.pieza('Agua'), g.pieza('Espuma'); M.ang = 70; Y = ys(L, g.lv, (1.5, 3, 8)); o = lambda y, s, n=3: onda(y, L, s, n)
        per = lambda y: [(0, 0), (3+o(y, 1)*.8, .35 if dunas else .05), (6+o(y, 2), 1.5+.5*o(y, 3) if dunas else .06), (9+o(y, 4), 1.1+.5*o(y, 5) if dunas else -.02), (13+o(y, 6), .1), (22, -.55+.08*o(y, 7)), (31+o(y, 8)*.8, -1.6), (36+1.4*o(y, 9), -2.12), (41, -2.75), (47, -3.6)]
        P = [[(x, y, z) for x, z in per(y)] for y in Y]; banda(M, [p[0:2] for p in P], 's_hierba_seca'); banda(M, [p[1:8] for p in P], 's_arena'); banda(M, [p[7:] for p in P], 's_arena', c='#d6cdbf')
        e = lambda y: 37.6+1.5*o(y, 9); banda(E, [[(e(y), y, MAR+.10), (e(y)+1.1+.5*o(y, 11, 5), y, MAR+.06), (e(y)+2.6+.7*o(y, 12, 4), y, MAR+.03)] for y in Y], 's_espuma'); banda(A, [[(e(y)+2.2, y, MAR+.02), (46+.8*o(y, 13), y, MAR+.02), (47.6+.8*o(y, 13), y, MAR+.34), (48.6+.8*o(y, 13), y, MAR+.05), (56, y, MAR), (64, y, MAR)] for y in Y], 's_mar'); R_ = lambda y: max(0., .35+1.0*o(y, 15, 4)); banda(E, [[(47.7+.8*o(y, 13)-.35*R_(y), y, MAR+.36), (47.75+.8*o(y, 13)+.1*R_(y), y, MAR+.38), (47.8+.8*o(y, 13)+(1.1+.5*o(y, 14, 5))*R_(y), y, MAR+.38-.22*min(1, R_(y)))] for y in Y], 's_espuma')
    return f
pon('Playa', playa(False), 'Playa de arena', 'Ocupa 64 m hacia el mar. Se repite y se dobla. `Espuma` puede moverse aparte.', largo_m=24, se_repite=True, doblable=True); pon('Playa_Dunas', playa(True), 'Playa con dunas', 'Como `Playa`, con dunas detrás. No casa con ella de un tramo a otro.', largo_m=24, se_repite=True, doblable=True)
def acantilado(tira, sem, H=18., L=24.):
    def f(g):
        """pared de roca con estratos. z = 0 es el terreno de arriba"""
        lv = g.lv; M, A, E = g.pieza('Roca'), g.pieza('Agua'), g.pieza('Espuma'); M.ang = 42; Y = ys(L, lv, (1.0, 2.4, 6)); N = (20, 10, 4)[lv]; cap = 7; P = []
        for y in Y:
            a, b = cil3(y, L); fila = [(0, y, 0), (2.2+.5*onda(y, L, sem), y, .12)]
            for i in range(N+1): t = i/N; z = .05-(H+1.6)*t; q = rocas.olas(np.array([[a*.30, b*.30, z*.16]]), sem, .62, 5)[0]; s = z*.36+.55*onda(y, L, sem+3)+.0; es = math.floor(s)+min(1, max(0, (s-math.floor(s)-.55)/.45)); fila.append((4.0+.9*onda(y, L, sem+1)*(1-t)+t*5.2-(es+cap*0-s)*-0+(s-es)*-1.5+q*2.1*(.15+.85*min(1, 3*t)), y, z))
            P.append(fila)
        banda(M, [p[:3] for p in P], 's_hierba'); banda(M, [p[2:] for p in P], tira); [tapa(M, P[i][:2]+P[i][2:-1], -H-1.6, tira, i == 0) for i in (0, -1)]; M.cara([(0, L, -H-1.6), (0, 0, -H-1.6), (0, 0, 0), (0, L, 0)], tira); r = np.random.default_rng(sem)
        for i in range(9): t = r.uniform(1.2, 3.6); piedra(M, 300+sem*9+i, (t*1.2, t, t*.9), (r.uniform(9.5, 15.5), r.uniform(2, L-2), -H-.5), tira, tope=2, giro=i*60)
        e = lambda y: 11.2+.9*onda(y, L, sem+5); banda(E, [[(6.5, y, -H+.22), (e(y), y, -H+.16), (e(y)+1.6+.8*onda(y, L, sem+6, 5), y, -H+.04)] for y in Y], 's_espuma'); banda(A, [[(e(y)-.5, y, -H), (20, y, -H+.05), (32, y, -H)] for y in Y], 's_mar')
    return f
for n, t, s, q in (('Caliza', 's_caliza', 3, 'caliza'), ('Esquisto', 's_esquisto', 5, 'pizarra oscura')): pon(f'Acantilado_{n}', acantilado(t, s), f'Acantilado de {q}, 18 m', 'La altura 0 es el terreno de arriba, a la izquierda; el mar queda a −18 m. Se repite y se dobla un poco.', largo_m=24, se_repite=True, doblable=True, clase_='obra'); MODELOS[f'Acantilado_{n}'][1].update(mar_m=-18., hunde_m=20.5)
def escollera(g, L=12.):
    """dique de bloques con camino encima: protege un puerto"""
    M = g.pieza('Escollera'); M.ang = 35; r = np.random.default_rng(4); M.caja((-2.2, 0, MAR-1), (2.2, L, .9), 'hormigon', None, caras='xXyYZ', mundo=True); M.caja((1.5, 0, .9), (2.2, L, 2.0), 'hormigon', None, caras='xXyYZ', mundo=True)
    for i in range(30 if g.lv < 2 else 16):
        sg = 1 if i % 2 else -1; k = (i//2) % 3; t = r.uniform(1.6, 2.3); piedra(M, 400+i, (t*1.2, t, t*.95), (sg*(2.7+1.35*k), (i//6)*2.4+1.2+r.uniform(-.3, .3)+(k % 2)*.8-.4, .1-1.15*k), 's_granito', tope=2 if g.lv else 1, giro=i*77, cortes=9)
    banda(g.pieza('Espuma'), [[(sg*x, y, MAR+z) for x, z in (((8.2+.5*onda(y, L, 5, 5), .03), (5.5, .1))[::sg])] for y in ys(L, g.lv) for sg in (1,)], 's_espuma') if 0 else None
pon('Escollera', escollera, 'Escollera de puerto', 'Dique para cerrar un puerto: se repite cada 12 m. El mar bate por la derecha (+X).', largo_m=12, doblable=True); MODELOS['Escollera'][1]['hunde_m'] = 5.
def lamina(g, L=48.): n = (12, 6, 1)[g.lv]; x = np.linspace(0, L, n+1); banda(g.pieza('Agua'), [[(a, b, MAR+.10*onda(a+b*.7*0+3*sin(2*pi*b/L), L, 8)+.05*onda(b*1, L, 9)) for a in x] for b in x], 's_mar')
pon('Lamina_Mar', lamina, 'Mar, 48 × 48 m', 'Se repite en las dos direcciones. Origen en una esquina.', largo_m=48, se_repite=True)
def islote(g):
    M = g.pieza('Roca'); M.ang = 40; r = np.random.default_rng(9)
    for i, (x, y, t) in enumerate(((0, 0, 7), (4.6, 2.5, 4), (-4.2, 1.6, 3.4), (1.5, -4.4, 3), (-7, -2, 1.8), (7.6, -1.6, 2))): piedra(M, 500+i, (t*1.3, t, t*1.3), (x, y, MAR-.3), 's_esquisto', tope=3 if i < 3 else 2, giro=i*50, cortes=26)
    n = 18 if g.lv < 2 else 10; banda(g.pieza('Espuma'), [[(k*(8.6+.7*sin(5*a))*cos(a), k*(6.4+.6*sin(4*a+1))*sin(a), MAR+z) for a in np.linspace(0, 2*pi, n+1)[::-1]] for k, z in ((.55, .15), (1., .02))], 's_espuma')
pon('Islote', islote, 'Rocas en el mar'); MODELOS['Islote'][1]['hunde_m'] = 5.
def faro(g):
    """faro blanco de 24 m con la casa del farero"""
    M, W, L = g.pieza('Faro'), g.pieza('Ventanas'), g.pieza('Lampara'); B = '#f2f0ea'; M.torno((0, 0, -.5), (0, 0, 1), [(3.4, 0), (3.4, 1.1), (2.9, 1.2), (2.0, 18.4), (2.0, 18.9), (3.0, 19.3), (3.0, 19.55), (.3, 19.55)], 'revoco', B, 20)
    for z0, z1 in ((5, 8), (12, 15)): R = lambda z: 2.9-(z-1.2)*(.9/17.2)+.02; M.torno((0, 0, z0-.5), (0, 0, 1), [(R(z0), 0), (R(z1), z1-z0)], 'revoco', 'rojo', 20, tapas=False)
    n = M.lados(16); M.barandilla([(2.85*cos(2*pi*i/n), 2.85*sin(2*pi*i/n), 19.05) for i in range(n+1)], 1.0, 'metal', 'griso', 1.2); M.torno((0, 0, 19), (0, 0, 1), [(1.5, 0), (1.5, 1.0), (1.6, 1.0), (1.6, 1.1)], 'metal', 'griso', 14); W.torno((0, 0, 20.1), (0, 0, 1), [(1.42, 0), (1.42, 2.1)], 'M_Cristal', n=14, tapas=False)
    [M.cil((1.45*cos(a), 1.45*sin(a), 20.0), (1.45*cos(a), 1.45*sin(a), 22.3), .04, 'metal', 'griso', n=5) for a in np.linspace(0, 2*pi, 8, endpoint=False)]; M.torno((0, 0, 22.2), (0, 0, 1), [(1.75, 0), (1.75, .12), (1.3, .7), (.5, 1.2), (.14, 1.3), (.14, 1.7), (.0, 1.75)], 'metal', 'rojo', 16)
    O = g.pieza('Optica', (0, 0, 21)); O.torno((0, 0, 20.2), (0, 0, 1), [(.3, 0), (.3, .4), (.16, .45), (.16, 1.4)], 'metal', 'griso', 10); [L.torno((0, 0, 21.1), (0, s, 0), [(.12, .1), (.55, .35), (.55, .5), (0, .56)], 'M_Lampara', n=14) for s in (1, -1)] if 0 else [O.torno((0, 0, 21.1), (0, s, 0), [(.12, .1), (.55, .35), (.55, .5), (0, .56)], 'M_Lampara', n=14) for s in (1, -1)]
    g.gira('Optica', 'Optica_girar', 'z', [(0, 0), (3, 120), (6, 240), (9, 360)]); L.torno((0, -3.36, 3.0), (0, -1, 0), [(.12, 0), (.12, .12)], 'M_Lampara', n=8)
    hs = {'S': [(1.2, 2.3, .5, 2.7), (3.6, 4.7, 1.2, 2.6), (6.4, 7.5, 1.2, 2.6)], 'E': [(2.6, 3.8, 1.2, 2.6)], 'N': [(2, 3.2, 1.2, 2.6), (5.4, 6.6, 1.2, 2.6)]}; x0, x1, y0, y1 = 2.4, 11.2, -3.2, 3.2; caja_muros(M, x0, x1, y0, y1, -.5, 3.4, .3, 'revoco', B, hs)
    for k, H in hs.items():
        a, d = LADO[k]((x0, x1, y0, y1)); [ventana(M, W, a, d, *h, .3, '#2f6a55', 2, 2) for h in H if h[2] > .6]
    M.caja((3.6, -3.05, .5), (4.7, -2.98, 2.7), 'madera', '#2f6a55'); M.caja((2.0, -4.2, -.5), (11.6, 3.6, .5), 'piedra', None, caras='xXyYZ') if 0 else M.caja((3.4, -4.0, -.5), (4.9, -3.2, .48), 'piedra', None)
    with M.en(((x0+x1)/2, 0, 0), 90): dos_aguas(M, -3.2, 3.2, -4.4, 4.4, 3.4, 1.5, .4, .12, 'teja', hastial='revoco', ch=B)
    for z, a in ((4.5, -pi/2), (9.5, .3), (14.5, -pi/2)): r = 2.9-(z-.7)*(.9/17.2)+.01; d = V((cos(a), sin(a), 0)); t = V((-d.y, d.x, 0)); W.cara([d*r-t*.3+Z*(z-.5), d*r+t*.3+Z*(z-.5), d*(r-.05)+t*.3+Z*(z+.5), d*(r-.05)-t*.3+Z*(z+.5)], 'M_Ventana')
pon('Faro', faro, 'Faro', 'La óptica gira una vuelta cada 9 s (`Optica_girar`) y es la luz (`M_Lampara`).', clase_='obra', luces=['Lampara', 'Optica'], animaciones={'Optica_girar': 9.0})
def embarcadero(g):
    """pasarela de madera sobre pilotes, para barcas. Sale desde la orilla hacia +y"""
    M = g.pieza('Embarcadero'); L = 18.; n = (45, 18, 1)[g.lv]
    for i in range(n): a = L*i/n; M.caja((-1.2, a+.01, .02), (1.2, a+L/n-(.03 if g.lv < 2 else 0), .09), 'madera', ('#c4b49a', '#b3a288', '#cbbda6')[i*7 % 3], eje=(1, 0, 0), caras='xXyYZz' if g.lv == 0 else 'xXyYZ')
    [M.viga((x, 0, -.06), (x, L, -.06), .12, .16, 'madera', '#8f7f68') for x in (-.95, .95)]
    for y in np.arange(1.5, L+.1, 3.3): [M.cil((x, y, -4.), (x, y, .75), .12, 'madera', '#7d6e5a', n=9) for x in (-1.32, 1.32)]; M.viga((-1.3, y, -.22), (1.3, y, -.22), .14, .16, 'madera', '#8f7f68')
    M.torno((-.7, 12, .09), (0, 0, 1), [(.28, 0), (.28, .1), (.12, .1), (.12, .0)], 'metal', '#c9b27c', 12); M.escalera(1.3, 17.4, -2.9, .1, (1, 0), .4)
pon('Embarcadero', embarcadero, 'Embarcadero de madera', 'Sale 18 m desde la orilla hacia +Z. Vale para un lago o para el mar.', largo_m=18, clase_='obra')
if __name__ == '__main__': lanzar('costa', MODELOS)
