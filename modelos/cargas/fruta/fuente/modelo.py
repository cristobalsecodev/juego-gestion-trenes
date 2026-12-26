"""Fruta para el frigorifico Ibbs: ocho europales de cajones de naranjas o de cajas de platanos, en tres niveles de detalle. Los pales, las cajas y la salida son los de modelos/cargas/palets.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, Z = 0 en la superficie de apoyo."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
pm = co.cargar('modelo_palets', AQUI+'/../../palets/fuente/modelo.py'); tex = pm.tex = co.cargar('texturas_fruta', AQUI+'/texturas.py'); pm.SAL = SAL; H0 = pm.H0
def pila(t):
    def f(P, W):
        rn = np.random.default_rng(3); h, n = tex.ALTO[t], tex.CAPAS[t] if P.lv == 0 else 1; h -= .02*(t == 'N')
        for i in range(8):
            x, y = (-.6, .6)[i % 2], (i//2-1.5)*pm.PASO; pm.palet(W, x, y, i); x += np.sign(x)*.003
            for k in range(n): d = rn.uniform(0, .006, 2) if P.lv == 0 else (0, 0); pm.caja(P, t, x, y, H0+h*k/n, H0+h*(k+1)/n+(.0005 if k < n-1 else 0), h*k/n, h*(k+1)/n, .594-d[0], .396-d[1])
            if t == 'N' and P.lv == 0:                                             # borde de los cajones de arriba
                for a in (-.594, -.006, .582): pm.madera(P, (x+a, y-.396, H0+h-.01), (x+a+.012, y+.396, H0+h+.02), i)
                for b in (-.396, -.006, .384): pm.madera(P, (x-.594, y+b, H0+h-.012), (x+.594, y+b+.012, H0+h+.018), i+3)
    return f
pm.MODELOS = {'Palets_naranjas': pila('N'), 'Palets_platanos': pila('P')}
if __name__ == '__main__': pm.main()
