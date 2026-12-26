"""Atlas de la plataforma de teleros Snps 719: pardo rojizo de la DB y piso de chapa perforada. La textura de los troncos es la del XX."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
NUM = '31804719012'; DC = pl.digito(NUM); PARDO = ('#6e3024', '#7c3a2c', '#57251c')
def chapa(h, N=4096, K=4096/9.9):
    """chapa antideslizante: filas de agujeros con el borde levantado, con barro y corteza"""
    c, r, R, st, m = co.pintura(h, N, [co.rgb(x) for x in ('#5f463b', '#6d5548', '#463229')], co.rgb('#7a4a30'), 520, 1.2); y, x = np.mgrid[0:h, 0:N]/K; p = .085; j = np.floor(y/p); u = (x/p+.5*(j % 2)) % 1-.5; v = (y/p) % 1-.5; d = np.hypot(u, v)*p
    a = co.sm(.0165, .0125, d); b = np.exp(-((d-.021)/.005)**2); c = co.mix(c, co.rgb('#15110f'), a*.92); c = co.mix(c, co.rgb('#8d7f74'), b*.35); n = co.ruido(h, N, 45, 45, 530); c = co.mix(c, co.rgb('#4a3826'), np.clip(.15+.22*n, 0, .6)); return c, r+.1, R+3.*b-3.5*a
tex = pl.Atlas(.48, 1.26, 700, iguales=True, largo=9.9, altos=(200, 160))
def rotulos(T, R, sd):
    B = (222, 218, 206); n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:8]} {NUM[8:]}-{DC}'
    # entre telero y telero, que tapan buena parte del larguero
    T(-7.82, 1.18, n, .068, B); T(-7.82, 1.07, 'DB   Snps 719', .068, B); R(-5.46, -5.08, 1.00, 1.18, B, 5); T(-5.40, 1.155, 'DB', .11, B); R(-4.98, -4.03, 1.0, 1.18, B, 2)          # y cuadro de cargas de la ficha
    for i, fl in enumerate((('', 'A', 'B', 'C', 'D'), ('S', '39,0', '47,0', '57,0', '63,0'))): [T(-4.96+.19*j, 1.165-.08*i, t, .05, B) for j, t in enumerate(fl)]
    T(-3.05, 1.17, '24 990 kg', .068, B); T(-3.05, 1.07, '20,84 m', .055, B); T(-.65, 1.17, '19,00 m', .06, B); T(-.65, 1.07, '51,7 m²', .06, B); T(1.75, 1.17, 'REV', .06, B); R(1.75, 2.45, .98, 1.09, B, 2); T(4.05, 1.17, 'Holz / Madera', .07, B); T(4.05, 1.07, '- 15,80 m -', .05, B); T(6.5, 1.17, 'Y 21', .06, B)
def main():
    tex.pintar(SAL, 'Snps719', PARDO, ('#3a2c27', '#463630', '#2b211e'), '#4a2417', rotulos, chapa, mugre=.10, dano=.7); co.cargar('texturas_xx', co.RAIZ+'/vagones/renfe_xx/fuente/texturas.py').madera(co, SAL)
if __name__ == '__main__': main()
