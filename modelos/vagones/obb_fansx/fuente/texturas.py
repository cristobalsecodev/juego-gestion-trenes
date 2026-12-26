"""Atlas de la tolva basculante Fans-x: bastidor negro, cuba amarilla y chapa gastada por dentro. Aparte, el mineral de hierro."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
NUM = '33816769025'; DC = pl.digito(NUM); assert DC == '8'                        # el de la foto de la ficha
NEGRO, AMAR = ('#2e2d2c', '#393836', '#232221'), ('#d9a90f', '#deb01a', '#c6970f')
def chapa(h, N=4096):
    """chapa que el mineral ha dejado sin pintura: acero pardo, con rayas hacia el lado que vuelca y polvo rojo"""
    r, mix, rgb = co.ruido, co.mix, co.rgb; a = r(h, N, 2.5, 60, 520); b = r(h, N, 60, 40, 521); f = r(h, N, 3, 3, 522); c = mix(np.broadcast_to(rgb('#6a5a50'), (h, N, 3)), rgb('#84746a'), np.clip(.4+.14*a+.12*f, 0, 1)); c = mix(c, rgb('#6e3626'), np.clip(.45+.16*b+.10*f, 0, .85)); return c, .62+.08*b.astype(np.float32), .12*a+.25*f
tex = pl.Atlas(.90, 3.66, 330, True, largo=11., iguales=True, lado=[(0, NEGRO), (1.62, AMAR)], zonas={'amarilla': (330, AMAR)}, altos=(150, 100))
def rotulos(T, R, sd):
    B = (214, 212, 204); N = (34, 32, 30)
    T(-2.80, 1.35, f'{NUM[:2]} {NUM[2:4]} {NUM[4:8]} {NUM[8:]}-{DC}', .075, B); T(-2.80, 1.23, 'RIV A-RCW  Fans-x', .075, B); R(-3.80, -3.42, 1.10, 1.30, B, 2); T(-3.77, 1.27, 'REV', .05, B)
    for i, t in enumerate(('26 000 kg', '40,0 m³', '21,2 kN')): R(-1.40, -.97, 1.27-.09*i, 1.36-.09*i, B, 2); T(-1.37, 1.35-.09*i, t, .055, B)
    T(-1.72, 1.10, '10,70 m', .045, B); T(3.0, 1.36, '6,30 m', .05, B); R(3.9, 4.35, 1.12, 1.34, B, 2); T(3.93, 1.31, 'Fans-x 6769', .04, B); T(3.93, 1.24, 'REV', .045, B)
    T(-4.18, 2.36+.05, 'Mineral', .085, N); R(-4.12, -3.88, 2.45, 2.60, N, 4); R.poli([(-4.12, 2.60), (-4.05, 2.67), (-3.81, 2.67), (-3.88, 2.60)], N)
    x0, z0 = -2.75, 2.17; F = (('A', 'B1', 'B2', 'C2', 'C3', 'C4', 'D2', 'D3', 'D4'), ('33,5', '46,0', '50,0', '50,0', '56,0', '56,0', '50,0', '59,5', '64,0'))          # cuadro de cargas de la foto
    T(x0-.12, z0+.075, 'S', .06, N)
    for j in range(9): R(x0+.155*j, x0+.155*(j+1), z0, z0+.085, N, 2); R(x0+.155*j, x0+.155*(j+1), z0+.085, z0+.17, N, 2); T(x0+.02+.155*j, z0+.155, F[0][j], .055, N); T(x0+.01+.155*j, z0+.070, F[1][j], .048, N)
    for i, (r, z, k) in enumerate(((.42, 2.55, (62, 168, 214)), (.68, 2.55, (150, 200, 226)), (.42, 2.30, (24, 92, 158)), (.68, 2.30, (24, 92, 158)))):          # avisos: casco, gafas, orejeras y guantes
        c = lambda q, n=26: [(r+q*np.cos(6.2832*a/n), z+q*np.sin(6.2832*a/n)) for a in range(n)]; R.poli(c(.115), (236, 236, 232)); R.poli(c(.10), k); R.poli([(r+.045*np.cos(a), z-.035+.05*np.sin(a)) for a in np.linspace(0, 6.28, 14)], (238, 238, 234)); R.poli([(r-.05, z+.025), (r+.05, z+.025), (r+.035, z+.06), (r-.035, z+.06)], (238, 238, 234))
def main():
    tex.pintar(SAL, 'Fansx', NEGRO, ('#2b2725', '#37312d', '#1f1c1b'), '#5a3626', rotulos, chapa, mugre=.04, dano=.4, fondo='#4a2c22'); pl.piedras(SAL, 'Mineral', ('#5b3127', '#7d4a39'), '#24140f')
if __name__ == '__main__': main()
