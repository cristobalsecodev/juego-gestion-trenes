"""Geometria de la linea central de una via: tramos rectos y curvos encadenados. Giro positivo = hacia la derecha."""
from math import sin, cos, radians, degrees, pi
class Linea:
    def __init__(s, tramos, x=0., y=0., rumbo=0.):
        """tramos: [('recta', largo)] o [('curva', radio, grados)], con grados positivos hacia la derecha"""
        s.t = []; s.L = 0
        for t in tramos:
            l = t[1] if t[0] == 'recta' else t[1]*radians(abs(t[2])); s.t.append((s.L, l, x, y, rumbo, 0 if t[0] == 'recta' else (1 if t[2] > 0 else -1)/t[1])); x, y, rumbo = s._en(s.t[-1], l); s.L += l
        s.def_ = [({'tipo': 'recta', 'largo_m': round(t[1], 4)} if t[0] == 'recta' else {'tipo': 'curva', 'radio_m': t[1], 'giro_grados': round(t[2], 4)}) for t in tramos]
    @staticmethod
    def _en(t, d):
        _, _, x, y, r, k = t
        if not k: return x+d*sin(r), y+d*cos(r), r
        q = r+d*k; return x+(cos(r)-cos(q))/k, y+(sin(q)-sin(r))/k, q
    def en(s, d):                                                # (x, y, rumbo en radianes) a la distancia d; fuera del tramo sigue en linea recta
        for t in s.t:
            if d <= t[0]+t[1]+1e-9: break
        if d < 0: x, y, r = s._en(s.t[0], 0); return x+d*sin(r), y+d*cos(r), r
        if d > s.L: x, y, r = s._en(t, t[1]); d -= s.L; return x+d*sin(r), y+d*cos(r), r
        return s._en(t, d-t[0])
    def lado(s, d, o): x, y, r = s.en(d); return x+o*cos(r), y-o*sin(r)      # punto desplazado o metros a la derecha
class Encaje:
    """lleva los vertices de un cruce dibujado con rectas a gr grados a dos vias de verdad, con el angulo y las curvas que tengan. Es la misma cuenta que hace el juego.
    Cada vertice conserva lo que dista de los dos ejes, asi que no cambian ni el ancho de via ni las gargantas; en las cuatro puntas, el corte queda a escuadra con su via para que case con la pieza siguiente"""
    def __init__(s, gr, media, una, a, otra, b):
        """una y otra son Lineas que se cortan a las distancias a y b. La otra pasa hacia la derecha de una"""
        s.w = radians(gr); s.H = media/sin(s.w); s.u, s.a, s.o, s.b = una, a, otra, b
        s.k = sin(s.w)/sin(otra.en(b)[2]-una.en(a)[2])                             # lo que se estira a lo largo de las dos
        s.punta = [[abs(s._corte(0, media*-g, g*s.H*s.k, 0)[0]) for g in (-1, 1)], [abs(s._corte(media*g, 0, 0, g*s.H*s.k)[1]) for g in (-1, 1)]]
    def _corte(s, a, b, m, n):
        """avance en cada via del punto que esta a metros de la derecha de una y b de la otra, buscando desde m y n"""
        for _ in range(4):
            x, y, r = s.u.en(s.a+m); X, Y, q = s.o.en(s.b+n); dx, dy = X+b*cos(q)-x-a*cos(r), Y-b*sin(q)-y+a*sin(r); d = sin(q-r); m += (dy*sin(q)-dx*cos(q))/d; n += (dy*sin(r)-dx*cos(r))/d
        return m, n
    def __call__(s, x, y):
        sw, cw = sin(s.w), cos(s.w); a, b, t = x, x*cw-y*sw, x*sw+y*cw; m, n = s._corte(a, b, y*s.k, t*s.k); suave = lambda u: (lambda v: v*v*(3-2*v))(max(0, min(1, u)))
        x0, y0 = s.u.lado(s.a+m, a)
        P = lambda d, o: suave((abs(d)/s.H-.75)/.25)*max(0, min(1, (abs(o)-.95)/.5)); p, q = P(y, b), P(t, a)
        x1, y1 = s.u.lado(s.a+y/s.H*s.punta[0][y > 0], a); x2, y2 = s.o.lado(s.b+t/s.H*s.punta[1][t > 0], b); return x0+p*(x1-x0)+q*(x2-x0), y0+p*(y1-y0)+q*(y2-y0)
