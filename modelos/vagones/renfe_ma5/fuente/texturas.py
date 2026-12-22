"""Atlas del portaautomoviles MA5: verde de los costados, gris de los testeros y piso de chapa acanalada. La malla lateral lleva una textura propia, con transparencia."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl
NUM = '26714352050'; DC = pl.digito(NUM); assert [pl.digito(n) for n in ('26714352001', '26714352109', '22714352086', '22714352110')] == ['8', '9', '3', '1']         # extremos de las series en la ficha de Renfe
VERDE = ('#1f7d50', '#2b8c5d', '#15613c'); GRIS = ('#667478', '#76848a', '#525f63')
tex = pl.Atlas(.90, 3.30, 300, entero=True, largo=13.6, iguales=True, zonas={'gris': (230, GRIS)}, altos=(230, 230))
def rotulos(T, R, sd):
    W = (226, 226, 216); T(-5.02, 1.60, 'E', .20, W); R(-4.55, -4.18, 1.03, 1.22, (30, 60, 140), 2, (210, 210, 205)); T(-4.50, 1.19, 'LAVADO', .045, (214, 70, 60)); T(-4.40, 1.12, '0', .08, W)
    T(3.62, 1.21, 'RENFE', .10, W); T(3.62, 1.10, 'MA 435', .06, W); T(-3.95, 1.24, f'Laaes {NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7:]}-{DC}', .085, W); T(-3.95, 1.12, '27 700 kg   21,5 t', .06, W); T(1.10, 1.17, '27,00 m', .055, W); T(1.75, 1.17, '8,62 m', .055, W); T(-1.6, 1.17, 'REV 4-96', .055, W)
    R(-.16, .16, 2.72, 2.88, (34, 40, 52), 2, (222, 222, 214)); T(-.13, 2.85, 'MALLA', .05, W); T(-5.75, 1.13, '100 km/h', .05, W)
def piso(h):
    """chapa con canales a lo ancho y dos rodadas lisas"""
    N = pl.Atlas.N; co = pl.co; g = co.ruido(h, N, 40, 40, 520); f = co.ruido(h, N, 2, 2, 521); x = np.arange(N)/N*13.6; k = np.abs((x/.09) % 1-.5)*2; c = co.mix(np.broadcast_to(co.rgb('#4e5a56'), (h, N, 3)), co.rgb('#7a7264'), np.clip(.3+.2*g+.05*f, 0, 1))*(.62+.38*np.clip(k*3-.4, 0, 1))[None, :, None]; return c, np.full((h, N), .7, np.float32)+.04*f, np.broadcast_to(4*np.clip(k*3-.4, 0, 1), (h, N)).astype(np.float32)+.2*f
def malla_px(n=256):
    """una baldosa de 40 x 40 cm con ocho hilos: color y transparencia"""
    a = (np.arange(n)+.5)/n*8 % 1; h = np.minimum(a, 1-a)*n/8 < 1.7; al = np.maximum(h[None], h[:, None]).astype(np.float32); p = np.ones((n, n, 4), np.float32); p[..., :3] = np.array((.16, .30, .23)); p[..., 3] = al; return p
def main(): tex.pintar(SAL, 'MA5', VERDE, ('#2e302e', '#3a3d3a', '#232524'), '#6b4630', rotulos, piso, mugre=.03, dano=.35)
if __name__ == '__main__': main()
