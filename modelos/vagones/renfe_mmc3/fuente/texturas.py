"""Atlas de la portacontenedores MMC3: azul grisaceo de Cargas Renfe, con mucho uso."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI); import plataforma as pl
NUM = '36714570734'; DC = pl.digito(NUM); assert pl.digito('36714570011') == '1' and pl.digito('36714570938') == '5'         # extremos de la serie en la ficha de Renfe
tex = pl.Atlas(.40, 1.21)
def rotulos(T, R, sd):
    A = (222, 172, 40); n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}'
    T(-2.62, 1.165, n, .095); T(-2.62, 1.04, 'RENFE  Sgss', .062); T(-1.25, 1.165, 'MMC3', .095); R(-.70, -.30, .965, 1.165); T(-.67, 1.15, '19 800 kg', .042); T(-.67, 1.075, '9 T 38 000', .036)
    R(3.35, 4.25, .96, 1.17)                                               # cuadro de cargas: 16, 18 y 20 t por eje menos la tara
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '44,2', '52,2', '60,2'), ('120', '00,0', '', ''))):
        for j, t in enumerate(fl): T(3.38+.215*j, 1.158-.066*i, t, .042)
    T(5.05, 1.16, '19,90 m', .05); T(5.05, 1.075, '14,60 m', .05); T(-4.35, 1.15, '60 000 kg', .045); T(-4.35, 1.07, "3 x 20'", .045); T(1.35, 1.17, 'renfe', .125, tp='BoldItalic'); T(1.98, 1.15, 'Mercancías', .07, tp='Italic')
    R(-7.05, -6.75, .97, 1.16, lleno=(30, 30, 30)); T(7.35, 1.15, 'Y 21-Cse', .045); T(-8.35, 1.15, 'REV', .045); R(-8.35, -7.95, .975, 1.07); [R(a, a+.04, .955, 1.185, f=A, g=1, lleno=A) for a in (-9.2, 9.14)]
def main(): tex.pintar(SAL, 'MMC3', ('#33505f', '#40606e', '#263d49'), ('#3b4a50', '#48565a', '#2f3a3e'), '#5a2e1f', rotulos, None, mugre=.10)
if __name__ == '__main__': main()
