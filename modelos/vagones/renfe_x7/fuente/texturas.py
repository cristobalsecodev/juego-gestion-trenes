"""Atlas del abierto X7: rojo oxido vivo, interior oxidado y rotulos."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI); import abierto as ab; pl = ab.pl
NUM = '41715583107'; DC = pl.digito(NUM); NAC = '380.523'; assert pl.digito('41715576884') == '5' and pl.digito('41715583993') == '5'         # extremos de la serie en la ficha de Renfe
RIB = (.38, 1.14, 2.66, 3.42)                                                  # montantes, a cada lado del centro
PAN = [(-4.36, -3.42), (-3.42, -2.66), (-2.66, -1.90), (-1.90, -1.14), (-1.14, -.38), (-.38, .38), (.38, 1.14), (1.14, 1.90), (1.90, 2.66), (2.66, 3.42), (3.42, 4.36)]
def relieve(r, z):
    """cada pano de abajo va estampado: un rebajo de 12 mm con el fondo en punta de diamante"""
    H = np.zeros((z.shape[0], r.shape[1]), np.float32); K = pl.Atlas.K
    for a, b in PAN: d = np.minimum(np.minimum(r-a-.10, b-.10-r), np.minimum((z-1.32)*.8, (2.24-z)*.8)); H = np.maximum(H, np.clip(d/.05, 0, 1)*.6+np.clip(d/.26, 0, 1)*.4)
    return -.010*K*H
tex = pl.Atlas(.86, 3.24, 420, True, relieve, (1.482, .88, 3.19, lambda T: [T(x, 2.26, f'X.{NAC}', .10) for x in (-1.32, .72)]))
def rotulos(T, R, sd):
    T(-3.32, 2.02, 'RENFE', .10); T(-3.32, 1.87, f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]}', .075); T(-3.32, 1.76, f'{NUM[7:]}-{DC}', .075); T(-3.32, 1.60, 'Ekklos', .075); T(-1.02, 1.72, 'RN', .16)
    for i in range(-10, 11): w = .15*(1-abs(i)/11); R(-w, w, 1.86+.011*i-.006, 1.86+.011*i+.006, (206, 158, 40), 1, (206, 158, 40))          # rombo amarillo
    T(-.115, 1.88, 'RENFE', .04, (90, 40, 24))
    T(-.27, 1.42, f'X.{NAC}', .075); x, z = .47, 1.80
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '20,2', '24,2', '28,2'))):
        for j, t in enumerate(fl): R(x+j*.145, x+(j+1)*.145, z-(i+1)*.085, z-i*.085, g=2); T(x+j*.145+(.05 if len(t) < 2 else .015), z-i*.085-.015, t, .05)
    T(.47, 1.52, 'S 100 km/h', .05); T(2.74, 1.72, 'TARA  11 800 kg', .055); T(2.74, 1.62, 'CARGA 28 200 kg', .055); T(2.74, 1.52, 'VOL.  51 m³', .055); T(3.55, 1.45, '9,95 m', .05); T(3.55, 1.37, 'EMPATE 6,00 m', .04)
def main(): tex.pintar(SAL, 'X7', ('#a03a20', '#b2482a', '#84301c'), ('#3b2e28', '#483930', '#2d2520'), '#4b2a1c', rotulos, ab.interior('#7d3a26'), mugre=.09, dano=.6); ab.xx.tex.madera(ab.co, SAL)
if __name__ == '__main__': main()
