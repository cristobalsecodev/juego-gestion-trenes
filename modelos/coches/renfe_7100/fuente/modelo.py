"""Coche camas WL26x-7100 de Renfe, reformado a partir de los de la serie 8000, en blanco con dos franjas moradas.
Uso: python modelo.py   (ver comun/hacer.py)"""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import coche as k, interiores as i, hacer; from coche import pl
BLANCO, MORADO, BAJO, TECHO = '#e6e1d5', '#6b1f47', '#36393a', '#4d545c'; NE, GR = (52, 50, 50), (190, 188, 182)
pl.PAL.update({'manta': ('#3f5f86', .95, 0), 'almohada': ('#ece9e2', .8, 0), 'espejo': ('#aeb9bd', .08, .9), 'techo_x': (TECHO, .55, 0), 'gris_p': ('#d5d2c8', .45, 0), 'marco_x': ('#8b8168', .4, .5)})
def rotulos(c, T, R):
    R(-12.74, -12.02, 1.10, 1.56, k.rgb(BLANCO), 1, k.rgb(BLANCO)); R(12.02, 12.74, 1.10, 1.56, k.rgb(BLANCO), 1, k.rgb(BLANCO))          # las puertas van sin franjas
    T(-1.75, 1.90, 'renfe', .13, k.rgb(MORADO)); u = '51717070041'; T(-3.4, 1.72, f'{u[:2]} {u[2:4]} {u[4:6]}-{u[6:8]} {u[8:]}-{pl.digito(u)}', .06, NE); T(-2.2, 1.72, 'WL26x-7141', .06, NE)
    for r in (-6.4, -5.3, -4.4, 1.2, 2.3, 3.4): T(r, 1.00, {-6.4: '160 km/h', -5.3: '26,4 m', -4.4: '44 t', 1.2: '24 CAMAS', 2.3: 'FRENO', 3.4: 'REV'}[r], .055, GR)
    for r in (-11.24, 11.0): T(r, 1.88, 'CAMAS', .06, NE)
V0, V1, N, PASO = 2.02, 2.97, 12, 1.74
WC = [(e*11.12, .56, V0, V1, 'w') for e in (1, -1)]
def camas(P): i.camas(P, -N*PASO/2, N, PASO)
COCHES = {'WL7100': k.Coche('WL7100', 'Renfe_WL7100', 26.40, 19.00, [(.84, 1.405), (1.05, 1.4125), (3.22, 1.4125)], 4.05, puerta=dict(r=(11.98, 12.76), z=(1.05, 3.12), v=(.46, 2.02, 2.98), tipo='gira'),
 ventanas=lambda s: [((j-(N-1)/2)*PASO, 1.16, V0, V1, 'h') for j in range(N)]+WC, bandas=[(0, BAJO), (1.05, BLANCO), (1.18, MORADO), (1.35, BLANCO), (1.41, MORADO), (1.50, BLANCO)], rotulos=rotulos, interior=camas, bajo=[(0, 11.98, .92), (11.98, 99, 1.05)], zb=1.0, bogie='minden', hombro=.46, caida=(1.35, .90, 'curva'), estrecha=(.055, 11.72), techo=TECHO, fondo='#8f8a7c', marco=dict(col='marco_x', g=.022, r=.09, o=.008, d=.012), armarios=((-6.1, -3.9, .52, 2, 'cofre'), (-3.6, -1.6, .52, 2, 'cofre'), (1.4, 2.3, .56, 1, 'cofre'), (2.6, 4.0, .60, 2, 'cofre')), mugre=.05)}
if __name__ == '__main__': hacer.main(COCHES, AQUI, {'WL7100': 'renfe_wl7100'})
