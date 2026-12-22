"""Atlas de la plataforma M1: pardo rojizo de Renfe y piso de tablones."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
NUM = '22713301062'; DC = pl.digito(NUM); assert pl.digito('22713301001') == '6' and pl.digito('22713301147') == '7'         # extremos de la serie en la ficha de Renfe
LISOS = ((-3.86, -2.74), (-1.86, -.66), (.66, 1.30), (2.76, 3.24), (-6.02, -5.30))                       # tramos del costado sin nervios, donde van los rotulos (hacia la derecha de quien mira)
tex = pl.Atlas(.88, 1.72, 1190)
def rotulos(T, R, sd):
    T(-3.82, 1.615, f'{NUM[:2]}  {NUM[2:4]}  {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', .085); T(-3.82, 1.49, 'RIV RENFE', .085); T(-2.98, 1.49, 'Ks', .085); T(-3.45, 1.315, '+13,86 m+', .05)
    R(-1.82, -1.12, 1.40, 1.61); [R(-1.82+.175*i, -1.645+.175*i, 1.54, 1.61, g=2) for i in range(4)]
    for i, t in enumerate(('A', 'B', 'C', 'S')): T(-1.77+.175*i, 1.600, t, .05)
    T(-1.80, 1.525, '19,0  23,0  27,0', .045); T(-1.80, 1.455, 'S 100 km/h', .045); R(-1.04, -.72, 1.48, 1.60); T(-1.02, 1.57, '34 m²', .06); T(-1.04, 1.45, '13 000 kg', .045)
    R(.70, 1.24, 1.40, 1.62, lleno=(34, 50, 42), g=6); T(.70, 1.33, 'REV  3', .045); T(.70, 1.275, 'CARGAS  12-7-85', .035)
    R(2.80, 3.06, 1.38, 1.62, lleno=(50, 96, 150), g=3); T(2.83, 1.59, 'RENFE', .035); T(-5.98, 1.60, 'M', .07); T(-5.98, 1.50, '450 063', .07)
    T(-5.2, 1.0, 'RIV', .05); R(-3.62, -3.28, .935, .995); T(-3.59, .990, 'KE-GP', .04); T(3.7, 1.00, '8,00 m', .045); T(1.34, 1.315, 'Nº 450 063', .05)
def main(): tex.pintar(SAL, 'M1', ('#7d3f26', '#8f4e31', '#643220'), ('#3d2e27', '#4b382e', '#2f2520'), '#47251a', rotulos, pl.tablones, mugre=.12)
if __name__ == '__main__': main()
