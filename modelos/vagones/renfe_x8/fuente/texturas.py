"""Atlas del abierto X8: verde palido gastado, interior oxidado y rotulos amarillentos."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente')); import abierto as ab; pl = ab.pl
NUM = '22715133121'; DC = pl.digito(NUM); assert [pl.digito('2271513'+n) for n in ('3000', '3199', '3146')] == ['7', '7', '8']         # extremos de la serie en la ficha de Renfe y el vagon de su foto
RIB = (.99, 2.15, 3.27); A = (240, 228, 168)                                   # montantes, a cada lado del centro; amarillo de los rotulos
PAN = [(-4.36, -3.27), (-3.27, -2.15), (-2.15, -.99), (.99, 2.15), (2.15, 3.27), (3.27, 4.36)]
def relieve(r, z):
    """cada pano va estampado en punta: un rebajo de 15 mm que se cierra hacia abajo"""
    H = np.zeros((z.shape[0], r.shape[1]), np.float32); K = pl.Atlas.K
    for a, b in PAN: d = np.minimum(np.minimum(r-a-.14, b-.14-r)*1.3, np.minimum((z-1.36)*.8, (2.54-z)*2)); H = np.maximum(H, np.clip(d/.35, 0, 1))
    return -.015*K*H
tex = pl.Atlas(.86, 3.24, 420, True, relieve, (1.392, .88, 3.19, lambda T: None))
def rotulos(T, R, sd):
    for z, t in ((2.42, '22 RIV'), (2.25, '71 RENFE'), (2.08, f'{NUM[4:7]} {NUM[7:]}-{DC}'), (1.91, 'Elos')): T(-4.18, z, t, .11, A, 'Regular')
    R(-4.18, -3.86, 1.56, 1.66, A); T(-4.12, 1.645, '24 m²', .06, A, 'Regular'); R(-3.78, -3.46, 1.40, 1.49, A); T(-3.75, 1.475, '13 300 kg', .05, A, 'Regular'); R(-3.78, -3.46, 1.29, 1.39, (40, 40, 38)); T(-3.70, 1.375, '24 m²', .06, (40, 40, 38), 'Regular')
    T(-3.10, 1.46, 'TARA            13 300 k', .05, A); T(-3.10, 1.37, 'CARGA MAX  26 700 k', .05, A); x, z = -2.02, 1.50
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '18,7', '22,7', '26,7'))):
        for j, t in enumerate(fl): R(x+j*.17, x+(j+1)*.17, z-(i+1)*.10, z-i*.10, A, 2); T(x+j*.17+(.06 if len(t) < 2 else .025), z-i*.10-.022, t, .055, A)
    T(1.30, 1.42, '10,0 m', .05, A); T(2.44, 1.42, 'EMPATE 6,00 m', .05, A); R(3.60, 4.0, 1.38, 1.60, A); T(3.64, 1.57, 'REV', .055, A); T(3.64, 1.48, '12-3-02', .055, A); T(1.32, 2.42, 'renfe', .20, A, 'BoldItalic')
def main(): tex.pintar(SAL, 'X8', ('#86b29c', '#9bc4af', '#719d88'), ('#4d3e34', '#5b4a3d', '#3a2f28'), '#6b3a22', rotulos, ab.interior('#5d9a83'), mugre=.08, dano=.75); ab.xx.tex.madera(ab.co, SAL)
if __name__ == '__main__': main()
