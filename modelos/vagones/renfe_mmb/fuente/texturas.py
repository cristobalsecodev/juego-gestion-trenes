"""Atlas de la portabobinas MMB: rojo oxido, con las cunas rozadas por las bobinas."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
NUM = '32714765184'; DC = pl.digito(NUM); assert pl.digito('32714765001') == '1' and pl.digito('32714765401') == '3'         # extremos de la serie en la ficha de Renfe
tex = pl.Atlas(.48, 1.84); ROJOS = ('#8a2f22', '#9a3c2c', '#6f241b')
def cunas(h, N=4096):
    """chapas de las cunas: pintura arrastrada hasta el acero"""
    ruido, mix, sm, rgb = co.ruido, co.mix, co.sm, co.rgb; c, r, R, st, m = co.pintura(h, N, [rgb(t) for t in ROJOS], rgb('#5a2a1c'), 61, 1.); f = ruido(h, N, 2, 50, 62); g = ruido(h, N, 70, 40, 63); d = sm(.7, 1.6, f*.7+g*.7); c = mix(c, rgb('#7d6a5e'), d*.75); c = mix(c, rgb('#4a2c20'), np.clip(.12+.12*m, 0, .5)); return c, r-.12*d, R-.3*d
def rotulos(T, R, sd):
    A = (222, 172, 40); BL = (214, 210, 200); n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}'
    T(-4.90, 1.31, n, .085); T(-4.90, 1.17, 'RENFE  Shhmms', .072); T(-3.30, 1.31, 'MMB', .085); T(-3.30, 1.17, '21 800 kg', .055); R(-3.33, -2.92, 1.09, 1.19)
    # cuadro de las cunas, sobre la cresta de la izquierda: diametro y peso de la ficha
    R(-1.61, -1.29, 1.42, 1.78, lleno=(196, 190, 178)); [T(-1.59, 1.765-.066*i, t, .036, f=(70, 26, 20)) for i, t in enumerate(('CUNA   t', '1-5  2250  29', '2-4  1700  15', ' 3   2700  45', '')) if t]
    R(-.50, .0, .92, 1.33); R(.01, .50, .92, 1.33)                              # cuadro de cargas: 16, 18 y 20 t por eje menos la tara
    for i, fl in enumerate((('A', 'B'), ('42,2', '50,2'), ('', ''))): [T(-.44+.22*j, 1.31-.10*i, t, .07) for j, t in enumerate(fl)]
    T(.06, 1.31, 'C', .07); T(.06, 1.21, '58,2', .07); T(-.44, 1.10, 'S', .07); T(.06, 1.10, '100', .07)
    R(1.29, 1.61, 1.44, 1.77, lleno=(196, 190, 178)); [T(1.31, 1.755-.075*i, t, .034, f=(70, 26, 20)) for i, t in enumerate(('BOBINAS CON', 'EL EJE', 'HORIZONTAL', 'Y CALZADAS'))]
    T(1.62, 1.28, 'REV', .055); R(1.62, 2.22, 1.05, 1.20); T(2.45, 1.10, '12,04 m', .055); T(3.0, 1.30, '- 7,00 m -', .05); T(-.35, .60, '- 12,04 m -', .045)
    # letrero azul: se pinta en el hueco de la cuna y el modelo lo pone .455 m mas abajo
    R(3.98, 4.42, 1.40, 1.82, f=BL, lleno=(38, 86, 150)); R(4.27, 4.33, 1.725, 1.785, f=A, g=1, lleno=A)
    for i, (t, q) in enumerate((('CARGA', '58,2'), ('TARA', '21,8'), ('CUNAS', '5'))): T(4.01, 1.66-.085*i, t, .05); T(4.27, 1.66-.085*i, q, .05)
def main(): tex.pintar(SAL, 'MMB', ROJOS, ('#5c2a20', '#6a3528', '#40201a'), '#4a2218', rotulos, cunas, mugre=.10)
if __name__ == '__main__': main()
