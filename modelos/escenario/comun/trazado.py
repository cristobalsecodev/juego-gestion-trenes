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
