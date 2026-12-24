"""Comprueba el turismo: lo comun, la huella y que nada se hunde al moverse. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if a.lv: return
    for pista, dur in F.get('animaciones', {}).items():
        bajo = 9
        for t in np.linspace(0, dur, 17): a.posar(pista, t); bajo = min(bajo, a.pts()[:, 2].min())
        pide(bajo > -.65, a.n, 'se hunde', bajo)
if __name__ == '__main__': grupo('turismo', MODELOS, extra)
