"""Atlas de la plataforma MM2: pardo rojizo de Renfe, con mucho uso, y piso de tablones."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
NUM = '32713992118'; DC = pl.digito(NUM); assert pl.digito('32713992000') == '0' and pl.digito('32713992221') == '2'         # extremos de la serie en la ficha de Renfe
tex = pl.Atlas(.45, 1.22, 1180)
def rotulos(T, R, sd):
    n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:8]} {NUM[8:]}-{DC}'; A = (222, 172, 40)
    T(-7.96, 1.16, n, .072); T(-7.96, 1.06, 'RENFE  Rs', .06); T(-5.85, 1.14, '24 500 kg', .055); R(-5.90, -5.42, 1.05, 1.16)
    R(-2.72, -2.38, .82, 1.14, lleno=(38, 48, 42)); T(-.72, 1.12, '252 562', .085); R(-.42, -.03, .52, .80)                              # etiquetero y cuadro
    for i, t in enumerate(('MM2', '18,50 m', '50 m²', '55 500 kg')): T(-.39, .78-.063*i, t, .042)
    T(1.12, .78, 'RENFE', .13); T(1.12, .94, 'Cargas', .075, tp='BoldItalic'); T(3.25, .98, 'REV', .05); R(3.25, 3.85, .80, .92)
    R(4.10, 4.92, .94, 1.15)                                                                                  # cuadro de cargas: 16, 18 y 20 t por eje menos la tara
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '39,5', '47,5', '55,5'), ('120', '00,0', '', ''))):
        for j, t in enumerate(fl): T(4.13+.20*j, 1.135-.066*i, t, .042)
    T(5.45, 1.14, '19,90 m', .05); T(5.45, 1.06, '14,86 m', .05); T(7.6, 1.13, 'Y 21-Cse', .05); R(.35, .43, .62, .72, f=A, g=1, lleno=A)
def main(): tex.pintar(SAL, 'MM2', ('#8a4b2d', '#9a5a38', '#6f3c25'), ('#3d3029', '#4a3a30', '#2f2620'), '#4a2417', rotulos, pl.tablones, mugre=.14)
if __name__ == '__main__': main()
