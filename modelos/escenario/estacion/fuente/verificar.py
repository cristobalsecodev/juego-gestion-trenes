"""Comprueba la estacion: altura y borde de los andenes, galibo de cada via, hueco para la catenaria y que los modulos casan entre si."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
GR = ('Edificio_Viajeros', 'Puente', 'Viaducto', 'Tunel_Boca', 'Paso_Superior', 'Subestacion', 'Cabina'); SUELTO = {'mobiliario'}
def uno(n):
    def f():
        F = ficha(n); normal('estacion', n, 'grande' if n.startswith(GR) else 'menor' if F['tipo'] == 'mobiliario' else 'mediano'); a = Abierto('estacion', n); p = a.pts()
        if F['tipo'] == 'mobiliario' or n in ('Subestacion', 'Paso_Vias'): pide(n == 'Subestacion' or F['tipo'] != 'mobiliario' or p[:, 2].min() > -.05, n, 'se hunde en el suelo'); return
        ejes = [4.5*i for i in range(F.get('vias', 1))]+([9.0] if 'entrevia_m' in F or n == 'Marquesina_Central_6' else [])
        for e in ejes:
            galibo(p, n, eje=e, techo=6.2 if 'vias' in F and F['tipo'] != 'tunel' else HILO)
            if 'vias' in F: d = np.abs(p[:, 0]-e); m = (d < 1.1) & (p[:, 2] > .02) & (p[:, 2] < 6.35); pide(not m.any(), n, 'no cabe el pantografo con su hilo', p[m][:2])
        if 'altura_m' in F and F['tipo'] == 'anden':
            T = a.arbol(); y = {'Anden_Rampa': -.01, 'Anden_Central_Rampa': -.01, 'Anden_Rampa_Fin': .01}.get(n, 3); h = T.ray_cast(V((F['borde_m']+.2, y, 3)), V((0, 0, -1)))[0]; pide(h is not None and abs(h.z-F['altura_m']) < .005, n, 'altura del anden', h); pide(abs(p[:, 0].min()-F['borde_m']) < .002, n, 'borde del anden', p[:, 0].min())
        if n.startswith(('Puente', 'Viaducto')): T = a.arbol(); [pide((h := T.ray_cast(V((e+.3, y, 5)), V((0, 0, -1)))[0]) is not None and -.73 < h.z < -.69, n, 'el tablero no queda a la cota del terreno', h) for e in ejes for y in (1., F['largo_m']/2, F['largo_m']-1)]
        if 'largo_m' in F and F['largo_m'] in (6., 12., 36.): pide(abs(np.ptp(p[:, 1])-F['largo_m']) < (.02 if not n.startswith('Puente') else .5), n, 'largo', np.ptp(p[:, 1]))
    return f
if __name__ == '__main__': repartir({n: uno(n) for n in MODELOS})
