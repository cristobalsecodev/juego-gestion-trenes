"""Atlas del cerrado J-300.000 en los colores de los anos cincuenta y sesenta: tablas grises, bastidor negro y rotulos blancos."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente')); import abierto as ab; pl = ab.pl
NUM = '303.417'; Z0, PASO = 1.185, .1075                                       # numero dentro de la serie, no de un vagon concreto; canto de abajo de la primera tabla y alto de cada una
GRIS = ('#7a8380', '#88918d', '#656e6b'); TECHO = ('#5f6160', '#6b6d6b', '#4d4f4e')
def relieve(r, z):
    """tablas horizontales con su junta rebajada; por debajo de ellas, liso"""
    t = (z-Z0)/PASO; f = np.abs(t-np.round(t))*PASO; k = np.clip(1-f/.009, 0, 1)*(z > Z0-.02); q = np.floor(t).astype(int) % 7; return -(.011*k+.0016*(q % 3))*pl.Atlas.K*np.ones_like(r)
def frente(T): W = (214, 214, 206); T(-.15, 2.92, 'RN', .20, W); [T(x, 2.33, f'J {NUM}', .075, W) for x in (-1.28, .86)]
tex = pl.Atlas(.86, 3.42, 380, relieve=relieve, iguales=True, frente=(1.44, .88, 3.72, frente), zonas={'techo': (200, TECHO)}, altos=(300, 260)); tex.relieve_frente = relieve
def rotulos(T, R, sd):
    W = (214, 214, 206); AM = (206, 164, 52); T(-.57, 1.66, 'RN', .17, W); T(.10, 1.40, f'J {NUM}', .07, W)
    for x, z in ((.36, 1.80), (.26, 1.62), (.46, 1.62)): R.poli([(x, z+.095), (x+.085, z), (x, z-.095), (x-.085, z)], AM); R.poli([(x, z+.055), (x+.05, z), (x, z-.055), (x-.05, z)], GR)          # emblema de tres rombos
    T(-1.60, 1.60, 'TARA   11 000 kg', .055, W); T(-1.60, 1.50, 'CARGA 20 000 kg', .055, W); T(-1.60, 1.40, 'SUP.  22,6 m²', .055, W); T(1.0, 1.46, 'FRENO  VACIO', .05, W); T(1.0, 1.36, 'EMPATE 6,00 m', .05, W)
    R(3.42, 3.62, 1.44, 1.72, (40, 42, 40), 3, (205, 200, 184)); T(3.435, 1.69, 'RENFE', .038, (60, 50, 44))
GR = tuple(int(GRIS[0][i:i+2], 16) for i in (1, 3, 5))
def main(): tex.pintar(SAL, 'J300000', GRIS, ('#23211f', '#2e2b28', '#181716'), '#4a3a2e', rotulos, pl.tablones, mugre=.07, dano=.14)
if __name__ == '__main__': main()
