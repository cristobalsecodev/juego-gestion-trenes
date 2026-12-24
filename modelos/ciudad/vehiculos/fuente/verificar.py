"""Comprueba los vehiculos: lo comun, que miden lo que dice su ficha y que las ruedas tocan el suelo y giran sobre su eje. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if a.lv: return
    p = a.pts(); L = np.ptp(p[:, 1]); pide(abs(L-F['largo_m']) < max(.25, .05*F['largo_m']), a.n, 'mide', L.round(2), 'de largo y la ficha dice', F['largo_m']); R = [k for k in a.mallas if k.startswith('Rueda')]; pide(len(R) >= (2 if a.n == 'Moto' else 4), a.n, 'ruedas', R)
    for k in R: q = a.pts(k); c = a.pos(k); pide(abs(q[:, 2].min()) < .03, a.n, k, 'no toca el suelo', q[:, 2].min()); r = np.hypot(q[:, 1]-c.y, q[:, 2]-c.z).max(); pide(abs(c.z-r) < .04, a.n, k, 'el eje no esta en el centro', c.z, r)
if __name__ == '__main__': grupo('vehiculos', MODELOS, extra)
