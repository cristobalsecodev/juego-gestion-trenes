"""Comprueba los GLB de este grupo; ademas, que las aspas y el rotor giran sin tocar el suelo ni la torre. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_nat import *; from modelo import MODELOS
GIRAN = {'Molino_Manchego': 'Aspas', 'Aerogenerador': 'Rotor'}
def extra(a, F):
    k = GIRAN.get(a.n)
    if k and a.lv == 0:
        otra = a.arbol(k); bajo = 9e9
        for i in range(9): a.posar(k+'_girar', i*.4); p = a.pts(k); bajo = min(bajo, p[:, 2].min()); n = sum((otra.find_nearest(V(q))[3] or 0) < .02 for q in p[(p[:, 2] < p[:, 2].max()) & (np.hypot(p[:, 0], p[:, 2]-a.pos(k).z) > 1.7)][::5]); pide(n == 0, a.n, 'roza la torre', n)
        pide(bajo > .3, a.n, 'toca el suelo', bajo)
if __name__ == '__main__': grupo('rural', MODELOS, extra)
