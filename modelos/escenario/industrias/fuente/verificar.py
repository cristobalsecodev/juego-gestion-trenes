"""Comprueba las industrias: triangulos, galibo de la via, puntos de carga, y que cada mercancia del juego tiene quien la produce y quien la recibe."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
def uno(n):
    def f():
        F = ficha(n); caja = normal('industrias', n, 'grande', [p['nodo'] for p in F['puntos']]); a = Abierto('industrias', n); p = a.pts()
        if n != 'Torre_Refrigeracion': galibo(p, n, techo=5.0, alto=2.15); hx0, hy0, hx1, hy1 = F['huella_m'][0]; b = p[p[:, 2] < 4.9]; b = b[b[:, 0] > 3.2]; pide(b[:, 0].max() < hx1+.6 and hy0-.6 < b[:, 1].min() and b[:, 1].max() < hy1+.6, n, 'se sale de su huella', b.min(0).round(1), b.max(0).round(1))
        for q in F['puntos']: x, z, y = q['posicion_m']; pide((a.pos(q['nodo'])-V((x, y, z))).length < .02, n, q['nodo'], 'no esta en su sitio'); bajo = p[(np.abs(p[:, 0]-x) < .7) & (np.abs(p[:, 1]-y) < 1.) & (p[:, 2] > 3)]; q['operacion'] == 'carga' and z > 3 and n != 'Alto_Horno' and pide(len(bajo) and abs(bajo[:, 2].min()-z) < .1, n, 'la boca no coincide con', q['nodo'], bajo[:, 2].min() if len(bajo) else None)
        for k, t in F.get('animaciones', {}).items(): a.posar(k, t/2); q = a.pts(); pide(n == 'Aceria' or not ((np.abs(q[:, 0]) < 1.7) & (q[:, 2] > .3) & (q[:, 2] < 4.7)).any(), n, 'al moverse invade la via')
    return f
def cadena():
    m = {x['id'] for x in json.load(open(f'{DATOS}/../mercancias.json'))}; P, C = {}, {}
    for n in MODELOS: F = ficha(n); [P.setdefault(x, []).append(n) for x in F['produce']]; [C.setdefault(x, []).append(n) for x in F['consume']]; u = {y for q in F['puntos'] for y in q['mercancias']}; pide(u <= m, n, 'mercancia desconocida', u-m); pide(n in ('Grua_Puerto',) or u == set(F['produce'])|set(F['consume']), n, 'los puntos no cuadran con lo que produce y consume', u)
    for x in sorted(m): pide(x in P, 'nadie produce', x); pide(x in C, 'nadie recibe', x); print(f'  {x}: {", ".join(P.get(x, []))} -> {", ".join(C.get(x, []))}')
T = {n: uno(n) for n in MODELOS}; T['cadena'] = cadena
if __name__ == '__main__': repartir(T)
