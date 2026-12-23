"""Atlas del furgon DV en verde oliva, con la numeracion UIC en amarillo."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente')); import abierto as ab; pl = ab.pl; co = pl.co
NUM = '40719501057'; DC = pl.digito(NUM); NAC = '340.058'                       # los dos numeros, del modelo a escala de las fotos
VERDE = ('#5b6238', '#676e42', '#4c522e'); TECHO = ('#46484a', '#525456', '#3a3c3e'); AM = (212, 178, 48)
def frente(T): T(-1.12, 2.56, f'DV {NAC}', .062, AM); T(.62, 2.56, f'DV {NAC}', .062, AM)
tex = pl.Atlas(.86, 3.42, 300, True, largo=9.0, frente=(1.36, .88, 3.72, frente), zonas={'techo': (190, TECHO)}, altos=(250, 210))
def rotulos(T, R, sd):
    X = lambda a, b: a if sd > 0 else -b                                        # r donde empieza algo que ocupa de y = a a y = b
    x = X(-3.10, -2.35)
    for i, t in enumerate(('40 RIV', '71 RENFE', f'{NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', '.Us')): T(x, 1.92-.115*i, t, .078, AM)
    for i, t in enumerate(('CARGA MAX. 10 000 kg', 'TARA   12 700 kg', 'FRENO MANO  12 t')): T(x, 1.44-.062*i, t, .038, AM)
    x = X(-2.08, -1.60); R(x, x+.48, 1.36, 1.50, AM, 3); T(x+.02, 1.488, 'FRENO VACIO', .038, AM); T(x+.02, 1.43, 'EMPATE 6,00 m', .038, AM)
    T(-.62, 1.40, '1ª ZONA', .075, AM); T(.18, 1.40, f'DV {NAC}', .075, AM); T(X(-4.0, -3.52), 1.75, 'JEFE DE TREN', .042, AM); T(X(3.07, 3.40), 2.12, 'PERRERA', .055, AM)
    for a in (.18, .40):                                                       # emblema de cuatro rombos
        for b in (1.56, 1.72): k = .070; R.poli([(a, b+k), (a+k, b), (a, b-k), (a-k, b)], AM); R.poli([(a, b+k*.45), (a+k*.45, b), (a, b-k*.45), (a-k*.45, b)], GR)
GR = tuple(int(VERDE[0][i:i+2], 16) for i in (1, 3, 5))
def main(): tex.pintar(SAL, 'DV', VERDE, ('#23211f', '#2e2b28', '#181716'), '#4a3324', rotulos, pl.tablones, mugre=.06, dano=.25)
if __name__ == '__main__': main()
