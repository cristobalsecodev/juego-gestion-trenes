"""Atlas de la tolva TTC9: deposito y faldones verdes, bastidor gris y polvo de cemento bajo las bocas."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_rr92/fuente')); import cisterna as ci; pl = ci.pl
pl.PAL['claro'] = ('#b9bcaa', .6, 0)                                                         # topes, mas claros que el bastidor
NUM = '32719326002'; DC = pl.digito(NUM); assert pl.digito('32719326001') == '2' and pl.digito('32719326060') == '8'         # extremos de la serie, en la ficha de Renfe
RT, EJE, ZU = 1.43, 2.77, 3.30; CORTES = (-4.86, -3.75, -.76, .76, 3.75, 4.86)                # radio y altura del deposito, altura de su eje en el atlas y soldaduras
VERDE, GRIS = ('#419c74', '#4fab84', '#368a66'), ('#6f7165', '#7d7f72', '#5a5c51')
tex = pl.Atlas(.93, 5.60, 60, True, ci.relieve(CORTES, 2.1), largo=15., iguales=True, lado=[(0, GRIS), (1.195, VERDE)], zonas={'verde': (320, VERDE)}, altos=(150, 100))
def rotulos(T, R, sd):
    W = (226, 230, 220); z = lambda h: ZU+np.arcsin((h-EJE)/RT)*RT                              # h: altura real sobre el carril
    for h, t in ((3.62, '32 RIV'), (3.44, '71 RENFE'), (3.26, f'{NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}'), (3.08, 'Uacns')): T(-3.60, z(h), t, .13, W)
    for i, fl in enumerate((('', 'A', 'B', 'C', 'D'), ('S', '40,9', '48,9', '56,9', '66,9'))):       # 16, 18, 20 y 22,5 t por eje menos la tara
        for j, t in enumerate(fl): x, y = -2.35+.24*j, z(2.86)-.12*i; R(x, x+.24, y-.12, y, f=W, g=2); T(x+.03, y-.025, t, .065, W)
    R(-3.62, -3.22, z(2.42), z(2.55), f=W, g=2); T(-3.58, z(2.525), '23 100 kg', .055, W); R(-2.95, -2.55, z(2.32), z(2.60), f=W, g=2); T(-2.92, z(2.58), 'TTC9', .07, W); T(-2.92, z(2.47), '220.052', .06, W); T(-2.25, z(2.47), '- 9,20 m -', .055, W); R(-1.62, -1.25, z(2.40), z(2.53), f=W, g=2); T(-1.59, z(2.505), '14,24 m', .055, W); T(-1.95, z(2.22), '67 m³', .07, W)
    T(1.0, z(2.62), 'CEMENTO Y CENIZAS', .085, W); T(1.0, z(2.48), 'PRESION DE TRABAJO 2 kg/cm²', .05, W)
    R(-4.50, -4.12, 1.30, 1.60, f=W, g=5, lleno=(92, 100, 96)); R(-3.45, -3.18, 1.28, 1.58, f=(190, 196, 188), g=3, lleno=(222, 226, 220)); [T(-3.42, 1.55-.06*i, t, .031, (50, 54, 52)) for i, t in enumerate(('REV', '14.5.03', 'RENFE', 'CEMENTO'))]          # placa y tarjetero del faldon
    T(-3.35, 1.13, f'Uacns  {NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', .065, W); T(-5.6, 1.13, 'Y 21-Pse', .05, W); T(1.3, 1.13, 'REV', .05, W); R(1.5, 2.0, 1.03, 1.14, f=W, g=2); T(3.9, 1.13, '66 900 kg', .055, W); T(2.12, 1.11, 'DESCARGA', .04, (214, 176, 60))
    g = np.random.default_rng(21)                                                             # cemento que escurre de las bocas de carga
    for c in (-2., 2.):
        for x in g.normal(c, .30, 34): h = g.uniform(.3, 1.9); w = g.uniform(.006, .028); k = g.uniform(.82, 1.05); R.poli([(x-w, 5.52), (x+w, 5.52), (x+w*.3, 5.52-h), (x-w*.3, 5.52-h)], tuple(int(q*k) for q in (112, 170, 142)))
def main(): tex.pintar(SAL, 'TTC9', GRIS, ('#44453e', '#525348', '#33332d'), '#5a3f2e', rotulos, None, mugre=-.08, dano=.07)
if __name__ == '__main__': main()
