"""Comprobaciones de los modelos de agua: las de naturaleza, y que los tramos que se repiten casan por los dos extremos."""
import os, sys; AQA = os.path.dirname(os.path.abspath(__file__)); AGU = os.path.abspath(os.path.join(AQA, '..')); sys.path[:0] = [AQA, os.path.join(AGU, '..', 'naturaleza', 'comun')]
import revisar_nat as rn; from revisar_nat import *; from revisar import repartir
rn.BASE, rn.NDATOS, rn.PREFIJO = AGU, os.path.join(AGU, '..', '..', 'datos', 'agua'), 'modelos/agua'; rn.CLASES.update(rios='cauce', costa='cauce', obras='obra', barcos='barco')
def casa(a, F):
    """si se repite cada largo_m, los puntos de y = 0 son los mismos que los de y = largo_m"""
    L = F.get('largo_m')
    if not F.get('se_repite'): return
    from scipy.spatial import cKDTree; p = a.pts(); A, B = sorted((np.unique(p[abs(p[:, 1]-y) < .003][:, (0, 2)].round(3), axis=0) for y in (0, L)), key=len); pide(len(A) and (cKDTree(B).query(A)[0] > .05).mean() < .15, a.n, a.lv, 'los extremos no casan', len(A), len(B))      # las tapas pueden partir las caras de otra manera
def grupo(g, modelos, extra=None):
    def f(a, F): casa(a, F); extra and extra(a, F)
    repartir({n: uno(g, n, f) for n in modelos})
