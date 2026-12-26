"""Atlas del vagon torpedo: recipiente tostado por el calor, carros pardos de siderurgia y caseta gris. Aparte, la superficie del arrabio."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
def cuba(h, N=4096, K=4096/9.6):
    """chapa del recipiente: a lo largo, desde el centro (izquierda) hasta los munones. Mas clara y anaranjada donde mas calienta, con chorretones de escoria"""
    ru, mix, rgb, sm = co.ruido, co.mix, co.rgb, co.sm; y = np.arange(N)[None]/K*np.ones((h, 1)); n, g, f = ru(h, N, 50, 50, 801), ru(h, N, 12, 12, 802), ru(h, N, 2, 2, 803); st = ru(h, N, 60, 7, 804)
    c = mix(np.broadcast_to(rgb('#5a4238'), (h, N, 3)), rgb('#6d5145'), np.clip(.5+.25*n+.15*g, 0, 1)); ca = np.clip(sm(4.6, 1.2, y+.55*n+.15*st)*.95, 0, 1); c = mix(c, rgb('#a97450'), ca*.85); c = mix(c, rgb('#c9a07a'), np.clip(sm(2.7, .8, y+.7*n+.3*g)*(.45+.2*st), 0, .8))
    c = mix(c, rgb('#7e4a32'), np.clip(sm(.9, 1.8, g+.5*n)*.5, 0, .5)); c = mix(c, rgb('#2f2723'), np.clip(sm(1.2, 2.0, st+.5*g)*sm(3.2, .5, y)*.8, 0, .7)); j = np.exp(-((y-1.35)/.012)**2)+np.exp(-((y-3.9)/.012)**2)+np.exp(-((y-5.6)/.012)**2)          # cordones de soldadura
    return mix(c, rgb('#3b2c26'), .45*j), .8+.05*n, .35*f+.5*g+3*j
def refractario(h, N=4096):
    n, g = co.ruido(h, N, 20, 20, 821), co.ruido(h, N, 3, 3, 822); return co.mix(np.broadcast_to(co.rgb('#3a2a22'), (h, N, 3)), co.rgb('#75503a'), np.clip(.35+.25*n+.15*g, 0, 1)), np.full((h, N), .9, np.float32), 1.5*g+n
tex = pl.Atlas(.52, .92, 180, iguales=True, zonas={'cuba': (640, cuba), 'caseta': (300, ('#77797a', '#878988', '#5f6162'))}, altos=(230, 230))
def rotulos(T, R, sd): B = (214, 208, 192); T(-4.85, .765, 'TORPEDO  7', .12, B); T(-3.3, .80, 'TARA 150 t', .08, B); T(-3.3, .70, 'CARGA 150 t', .08, B); T(1.4, .79, 'ARRABIO', .12, B); R(3.0, 3.8, .62, .79, B, 3); T(3.1, .75, '14 EJES', .085, B)
def arrabio(N=512):
    """hierro liquido: amarillo vivo entre costras mas oscuras. Se repite cada 1,4 m"""
    g = np.random.default_rng(9); fx, fy = np.meshgrid(np.fft.rfftfreq(N), np.fft.fftfreq(N)); ru = lambda s: (lambda f: f/f.std())(np.fft.irfft2(np.fft.rfft2(g.normal(size=(N, N)))*np.exp(-(np.hypot(fx, fy)*s)**2), (N, N))); a, b = ru(60), ru(22); v = np.exp(-(np.abs(a+.35*b)/.35)**2)          # venas calientes
    c = co.mix(np.broadcast_to(co.rgb('#e0480c'), (N, N, 3)), co.rgb('#a02806'), np.clip(.3+.3*b, 0, 1)); c = co.mix(c, co.rgb('#ffb638'), np.clip(v*1.05, 0, 1)); c = co.mix(c, co.rgb('#fff0a8'), np.clip(v*1.6-.95, 0, 1)); co.guardar(SAL, 'Arrabio', c.astype(np.float32), np.full((N, N), .5, np.float32), np.zeros((N, N), np.float32), (2*b-2*v).astype(np.float32))
def main(): tex.pintar(SAL, 'Torpedo', ('#5b4236', '#694d40', '#49342b'), ('#463630', '#54423a', '#352823'), '#7d4a2c', rotulos, refractario, mugre=.12, dano=.8); arrabio()
if __name__ == '__main__': main()
