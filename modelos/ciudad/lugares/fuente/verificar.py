"""Comprueba los grandes lugares: lo comun, la huella y que los aviones se apoyan en las ruedas. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if F['tipo'] == 'aeronave' and not a.lv: p = a.pts(); pide(abs(p[:, 2].min()) < .12, a.n, 'no se apoya', p[:, 2].min()); pide(abs(np.ptp(p[:, 1])-F['largo_m']) < 2.2, a.n, 'mide', np.ptp(p[:, 1]))
    if F.get('se_repite'): y = a.pts()[:, 1]; pide(abs(y.min()) < .05 and abs(y.max()-F['largo_m']) < .05, a.n, 'no llega de punta a punta', y.min(), y.max())
if __name__ == '__main__': grupo('lugares', MODELOS, extra)
