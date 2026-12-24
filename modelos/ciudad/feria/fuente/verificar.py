"""Comprueba la feria: lo comun, la huella, que nada se hunde al moverse y que las cabinas de la noria siguen derechas. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS
def extra(a, F):
    if a.lv or 'animaciones' not in F: return
    (pista, dur), = F['animaciones'].items(); bajo = 9; ini = {}
    for i, t in enumerate(np.linspace(0, dur, 25)):
        a.posar(pista, t); bajo = min(bajo, a.pts()[:, 2].min())
        if a.n == 'Noria': m = a.o['Cabina_3'].matrix_world; pide(m.to_3x3().col[2].z > .995, a.n, 'la cabina se inclina en', t)
        if i in (0, 24): ini[i] = a.pts()
    if a.n == 'Montana_Rusa':                                  # los vagones van siempre pegados a la via
        via = a.arbol(*[k for k in a.mallas if k.startswith('Vagon')]); lejos = 0
        for t in np.linspace(0, dur, 60): a.posar(pista, t); lejos = max(lejos, *[min(via.find_nearest(V(q))[3] for q in a.pts(k)[::9]) for k in ('Vagon_1', 'Vagon_4')])
        pide(lejos < .35, a.n, 'un vagon se separa de la via', lejos)
    pide(bajo > -.45, a.n, 'se hunde', bajo); pide(abs(ini[0]-ini[24]).max() < .25, a.n, 'la animacion no acaba donde empieza', abs(ini[0]-ini[24]).max())
if __name__ == '__main__': grupo('feria', MODELOS, extra)
