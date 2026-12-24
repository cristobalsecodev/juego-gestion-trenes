"""Comprueba los modelos de epoca: lo comun, las medidas de la ficha y que las ruedas tocan el suelo y giran sobre su eje. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if a.lv: return
    p = a.pts(); L, W = np.ptp(p[:, 1]), np.ptp(p[:, 0]); pide(abs(L-F['largo_m']) < max(.12, .05*F['largo_m']), a.n, 'mide', L.round(2), 'de largo y la ficha dice', F['largo_m']); pide(-max(.12, .08*F['ancho_m']) < W-F['ancho_m'] < (.60 if F['tipo'] in ('servicio', 'mercancia') else max(.12, .08*F['ancho_m'])), a.n, 'mide', W.round(2), 'de ancho y la ficha dice', F['ancho_m'])
    for k in [k for k in a.mallas if k.startswith('Rueda')]: q = a.pts(k); c = a.pos(k); pide(abs(q[:, 2].min()) < .03, a.n, k, 'no toca el suelo', q[:, 2].min()); r = np.hypot(q[:, 1]-c.y, q[:, 2]-c.z).max(); pide(abs(c.z-r) < .04, a.n, k, 'el eje no esta en el centro', c.z, r)
if __name__ == '__main__': grupo('epoca', MODELOS, extra)
