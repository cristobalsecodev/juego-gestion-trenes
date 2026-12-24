"""Comprueba las grandes obras: lo mismo que en la naturaleza, y que sobre cada via queda libre el galibo, cabe la catenaria y el tablero esta a la cota del terreno."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); ESC_ = os.path.abspath(os.path.join(AQUI, '../..')); sys.path[:0] = [os.path.join(ESC_, '..', 'naturaleza', 'comun')]
import revisar_nat as rn; from revisar_nat import *; from revisar import repartir, galibo; from kit import HILO; from modelo import MODELOS
rn.BASE, rn.NDATOS, rn.PREFIJO = ESC_, os.path.join(ESC_, '..', '..', 'datos', 'escenario'), 'modelos/escenario'; rn.CLASES.update(obras='gran_obra')
def libre(a, F):
    if a.lv: return
    ejes = F.get('vias_x_m') or [4.5*i for i in range(F.get('vias', 1))]; p = a.pts(); n = a.n
    for e in ejes: galibo(p, n, eje=e, techo=6.2 if F['tipo'] != 'tunel' or n == 'Galeria_Aludes' else HILO)
    if F['tipo'] == 'puente': T = a.arbol(); [pide((h := T.ray_cast(V((e+.3, y, 5)), V((0, 0, -1)))[0]) is not None and -.75 < h.z < -.69, n, 'el tablero no queda a la cota del terreno', h) for e in ejes for y in (1., F['largo_m']/2, F['largo_m']-1)]
if __name__ == '__main__': repartir({n: uno('obras', n, libre) for n in MODELOS})
