"""Comprueba el deposito: galibo con las puertas abiertas y cerradas, que el puente gira sin rozar el foso y que las bocas llegan a los tenderes."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
GR = {'Cochera', 'Puente_Giratorio'}; LOC = {n: json.load(open(f'{DATOS}/../locomotoras/{n}.json')) for n in ('renfe_242f', 'renfe_141f', 'renfe_282f', 'euro_4000')}
def dentro(p, n, m): d = p[m]; pide(not len(d), n, 'invade el galibo en', d[:3].round(2).tolist(), len(d))
def uno(n):
    def f():
        normal('deposito', n, 'grande' if n in GR else 'mediano'); F = ficha(n)
        if n == 'Cochera':
            a = Abierto('deposito', n); L = max(v['longitud_m'] for v in LOC.values()); pide(F['largo_util_m'] > L, 'la mas larga no cabe')
            sin = [k for k in a.mallas if not k.startswith('Puerta')]
            for e in (0, 4.5): p = a.pts(*sin); p = p[p[:, 1] < F['largo_util_m']]; galibo(p, n, eje=e, techo=5.2, margen=.02)
            a.posar('Puertas_abrir', 5)
            for e in (0, 4.5): galibo(a.pts(*[k for k in a.mallas if k.startswith('Puerta')]), n+' abierta', eje=e, techo=5.2, margen=.15)
        elif n == 'Puente_Giratorio':
            a = Abierto('deposito', n); P = a.pts('Puente'); r = np.hypot(P[:, 0], P[:, 1]); pide(r.max() < 13.9, n, 'el puente roza el foso', r.max()); pide(F['largo_puente_m'] > max(v['longitud_m'] for v in LOC.values()), 'la mas larga no cabe'); galibo(P, n); q = a.pts('Foso'); pide(P[:, 2].min() > q[:, 2].min(), n, 'toca el fondo'); a.posar('Puente_girar', 10); d = a.pos('Puente_1'); pide(abs(abs(d.x)-13.85) < .01 and abs(d.y) < .05, n, 'no gira 90 grados', d); print(f'  puente: radio maximo {r.max():.2f} en un foso de 13,90 m')
        elif n not in ('Deposito_Agua',): galibo(Abierto('deposito', n).pts(), n)
        if n in ('Aguada', 'Toma_Fuel'): a = Abierto('deposito', n); a.posar('Brazo_girar', 4); p = a.pts('Brazo'); q = p[np.abs(p[:, 0]) < .4]; pide(4.29 < q[:, 2].min() < 4.6 and abs(q[q[:, 2] < q[:, 2].min()+.05][:, 0].mean()) < .05, n, 'la boca no queda sobre el tender', q[:, 2].min()); print(f'  {n}: boca a {q[:, 2].min():.2f} m; tender mas alto, 4,29')
    return f
if __name__ == '__main__': repartir({n: uno(n) for n in MODELOS})
