"""Comprueba los GLB de este grupo. Uso: python verificar.py [nombre]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar_ciu import *; from modelo import MODELOS, SEC
def bocas(a, F):
    """en cada conexion, la pieza acaba justo ahi y tiene el ancho de su seccion"""
    p = a.pts()
    for c in F.get('conexiones', ()):
        x, y, r = c['posicion_m'][0], c['posicion_m'][2], np.radians(c['giro_grados']); u = (p[:, 0]-x)*np.sin(r)+(p[:, 1]-y)*np.cos(r); v = (p[:, 0]-x)*np.cos(r)-(p[:, 1]-y)*np.sin(r); m = (abs(u) < .02) & (abs(v) < 15); f = SEC[c['seccion']]['fin']
        pide(u.max() < .02, a.n, a.lv, 'sobresale por la boca', c['id'], u.max().round(3)); pide(abs(v[m].max()-f) < .03 and abs(v[m].min()+f) < .03, a.n, a.lv, 'la boca', c['id'], 'no mide su seccion', v[m].min().round(2), v[m].max().round(2), f)
if __name__ == '__main__': grupo('carretera', MODELOS, bocas)
