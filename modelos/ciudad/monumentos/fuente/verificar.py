"""Comprueba los monumentos: lo comun, la huella y que los tramos que se repiten casan. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if F.get('se_repite'): p = a.pts(); L = F['largo_m']; y = p[abs(p[:, 0]) < 1.2][:, 1]; s = 1.5 if a.n == 'Muralla_Puerta' else .06; pide(-s < y.min() < .06 and -.06 < y.max()-L < s, a.n, a.lv, 'no llega de punta a punta', y.min(), y.max())
if __name__ == '__main__': grupo('monumentos', MODELOS, extra)
