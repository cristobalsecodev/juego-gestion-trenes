"""Comprueba los modelos de obra: lo comun, las medidas de la ficha, que las ruedas y cadenas pisan el suelo y que las animaciones no se hunden. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
ANIMA = {'Excavadora': 'Excavar', 'Pala_Cargadora': 'Cargar', 'Dumper': 'Volcar', 'Carretilla_Elevadora': 'Subir', 'Grua_Movil': 'Girar', 'Grua_Torre': 'Girar'}
def extra(a, F):
    if a.lv: return
    p = a.pts(); L, W = np.ptp(p[:, 1]), np.ptp(p[:, 0]); pide(abs(L-F['largo_m']) < max(.12, .05*F['largo_m']), a.n, 'mide', L.round(2), 'de largo y la ficha dice', F['largo_m']); pide(abs(W-F['ancho_m']) < max(.15, .08*F['ancho_m']), a.n, 'mide', W.round(2), 'de ancho y la ficha dice', F['ancho_m'])
    for k in [k for k in a.mallas if k.startswith('Rueda')]: q = a.pts(k); c = a.pos(k); pide(abs(q[:, 2].min()) < .04, a.n, k, 'no toca el suelo', q[:, 2].min()); r = np.hypot(q[:, 1]-c.y, q[:, 2]-c.z).max(); pide(abs(c.z-r) < .05, a.n, k, 'el eje no esta en el centro', c.z, r)
    if a.n in ANIMA:
        bajo = 9
        for t in np.linspace(0, F['animaciones'][ANIMA[a.n]], 18): a.posar(ANIMA[a.n], t); bajo = min(bajo, a.pts()[:, 2].min())
        pide(bajo > (-1.6 if a.n == 'Excavadora' else -.40), a.n, 'se hunde en el suelo', bajo)
if __name__ == '__main__': grupo('obra', MODELOS, extra)
