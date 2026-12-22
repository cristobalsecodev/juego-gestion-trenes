"""Atlas del cerrado JJ2: puertas crema con la franja amarilla, bastidor granate, techo pardo y piso de tablones."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
NUM = '32712850218'; DC = pl.digito(NUM); assert [pl.digito(n) for n in ('32712850000', '32712850374', '32712850576', '32712850846')] == ['3', '2', '2', '9']         # extremos de la serie en la ficha de Renfe
GRANATE = ('#6f2428', '#80302f', '#571c20'); CREMA = ('#cbbc9e', '#d6c9ae', '#b5a585'); DENTRO = ('#a9aca6', '#b6b9b2', '#8f928c'); TECHO = ('#7f4634', '#8f5440', '#693829')
tex = pl.Atlas(.55, 3.62, 300, largo=10.3, iguales=True, lado=[(0, GRANATE), (1.25, CREMA)], zonas={'techo': (360, TECHO), 'dentro': (320, DENTRO)}, altos=(240, 240)); AM = (222, 178, 40)
def rotulos(T, R, sd):
    z = lambda r: 3.36-.0785*(r+9.0); R.poli([(-9.0, z(-9)-.045), (8.6, z(8.6)-.075), (8.6, z(8.6)+.075), (-9.0, z(-9)+.045)], AM)          # franja, algo mas ancha a la derecha
    for i in range(-10, 11): w = .16*(1-abs(i)/11); R(-7.05-w, -7.05+w, 2.66+.012*i-.007, 2.66+.012*i+.007, AM, 1, AM)
    T(-6.80, 2.735, 'RENFE', .13, AM); R(-8.05, -7.80, 1.58, 2.02, (40, 44, 42), 3, (58, 62, 58)); R(-9.35, -9.10, 1.56, 1.80, (60, 50, 40), 3, (214, 210, 196))          # tableros
    R(7.15, 7.72, 2.28, 2.72, (150, 160, 170), 3, (196, 206, 214)); T(7.19, 2.67, 'PALETIZADO', .062, (60, 80, 120)); T(7.19, 2.55, '4 puertas', .06, (60, 80, 120)); T(7.19, 2.43, '137 m³', .06, (60, 80, 120))
    for x in (-.62, .42): R(x, x+.20, 1.60, 1.80, (150, 145, 132), 2)
    W = (222, 216, 204); T(3.4, .80, f'Habiss {NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7:]}-{DC}', .085, W); T(-5.0+.9, .82, '50,0 t', .06, W); T(-3.4, .82, '53 m²', .06, W); R(-2.75, -2.25, .69, .85, W, 2); T(-2.70, .83, '30 000 kg', .055, W); R(-1.75, -1.35, .69, .85, W, 2); T(-1.70, .83, '120 km', .055, W)
    T(.9, .80, '21,70 m', .06, W); T(1.6, .80, '16,66 m', .06, W); T(5.15, .80, 'REV 6-88', .05, W)
def main(): tex.pintar(SAL, 'JJ2', GRANATE, ('#3a2f2a', '#473a33', '#2c2421'), '#4a2a1e', rotulos, lambda h: pl.tablones(h, K=pl.Atlas.N/10.3), mugre=.025, dano=.3)
if __name__ == '__main__': main()
