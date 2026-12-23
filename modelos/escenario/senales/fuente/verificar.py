"""Comprueba las senales: triangulos, galibo, medidas del catalogo oficial y que cada lente mecanica queda delante de su lampara."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
def uno(n):
    def f():
        normal('senales', n, 'menor'); F = ficha(n); a = Abierto('senales', n); c = lambda k: a.pts(k).mean(0)
        if n != 'Piquete': galibo(a.pts(), n)
        for k in F.get('luces', ()):
            if k.startswith('Foco'): p = a.pts(k); pide(abs(np.ptp(p[:, 2])/2-.08) < .003, n, k, 'no mide 160 mm')
        if n.startswith('Senal_A'): zs = [a.pts(k)[:, 2] for k in F['luces']]; pide(abs(min((z.min()+z.max())/2 for z in zs)-2.5) < .005, n, 'el foco de abajo no esta a 2,50 m'); pide(abs(c(F['luces'][0])[0]-2.832) < .01, n, 'poste')
        if n.startswith('Semaforo'):
            for i in ('_1', '_2') if n.endswith('Doble') else ('',):
                L = a.pts('Lampara'); z0 = a.o['Brazo'+i].matrix_world.translation.z; L = L[np.abs(L[:, 2]-z0) < .4].mean(0); y = [k for k in a.mallas if k.startswith('Lente') and k.endswith(i or k[-1])]; cerrado = [k for k in y if 'verde' not in k][0]; verde = [k for k in y if 'verde' in k][0]; d = lambda k: math.hypot(*(c(k)-L)[[0, 2]])
                pide(d(cerrado) < .03, n, 'en parada la lampara no queda tras la lente', d(cerrado)); a.posar(f'Brazo{i}_abrir', 1.5); pide(d(verde) < .03, n, 'abierto, la lampara no queda tras la lente verde', d(verde))
    return f
if __name__ == '__main__': repartir({n: uno(n) for n in MODELOS})
