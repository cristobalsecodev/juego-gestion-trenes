"""Una textura para toda la mercancia de acero: chapa laminada, carril oxidado, tubo pintado, madera, canto de bobina y corte."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; os.makedirs(SAL, exist_ok=True)
N = 2048; K = 300                                                              # px por metro, a lo ancho de las piezas
Z = {'LAM': (0, 560), 'OXI': (564, 496), 'TUB': (1064, 236), 'MAD': (1304, 176)}; DISCO = (0, 1484, 560); ROLLO = (900, 1484, 1140, 556); CORTE = (570, 1484, 330, 200)
PAL = {'fleje': ('#23262a', .35, .7), 'negro': ('#141414', .8, 0), 'blanco': ('#d8d6cc', .6, 0), 'hueco': ('#35241b', .8, .2)}
def zona(z, a, v, L=1.):                                                       # a: 0 a 1 a lo largo; v: metros a lo ancho, en espejo
    y, h = Z[z]; t = abs(v*K) % (2*(h-8)); t = min(t, 2*(h-8)-t); return (np.clip(a, .002, .998), 1-(y+4+t)/N)
def disco(a, b): x, y, d = DISCO; return ((x+d/2+a*(d/2-3))/N, 1-(y+d/2-b*(d/2-3))/N)     # -1 a 1
def corte(a, b): x, y, w, h = CORTE; return ((x+4+(a*K) % (w-8))/N, 1-(y+4+(b*K) % (h-8))/N)
def rollo(a, v): x, y, w, h = ROLLO; a = abs(a) % 2; v = abs(v) % 2; return ((x+4+min(a, 2-a)*(w-8))/N, 1-(y+4+min(v, 2-v)*(h-8))/N)     # espiras de alambre: a a lo largo del hilo, v cruzando los hilos; de 0 a 1 y en espejo
def pal(k): i = list(PAL).index(k); return ((600+60*i)/N, 1-(1484+240)/N)
def main():
    sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as c_, cv2; ruido, mix, sm, rgb = c_.ruido, c_.mix, c_.sm, c_.rgb
    C = np.zeros((N, N, 3), np.float32)+rgb('#3a3a3a'); R = np.full((N, N), .6, np.float32); M = np.zeros((N, N), np.float32); H = np.zeros((N, N), np.float32); OX, OX2, OX3 = rgb('#5a2f1d'), rgb('#8a4c2a'), rgb('#3c2620')
    def pon(z, c, r, m, h): y, a = z if isinstance(z, tuple) else Z[z]; q = slice(y, y+a); C[q], R[q], M[q], H[q] = c, r, m, h
    a = Z['LAM'][1]; g, l, f = ruido(a, N, 200, 40, 1), ruido(a, N, 140, 3, 2), ruido(a, N, 3, 3, 3); ox = sm(1.0, 2.0, ruido(a, N, 40, 14, 4)*.8+ruido(a, N, 5, 4, 5)*.5)
    c = mix(np.broadcast_to(rgb('#4d5258'), (a, N, 3)), rgb('#6b7075'), np.clip(.4+.2*g+.16*l, 0, 1)); c = mix(c, OX2, np.clip(.08+.05*l+ox*.6, 0, .8))*(1+.02*f)[..., None]; pon('LAM', c, .45+.05*l+.3*ox, np.clip(.6-.5*ox, 0, 1), .15*l+.2*f*ox)
    a = Z['OXI'][1]; g, l, f = ruido(a, N, 160, 30, 11), ruido(a, N, 90, 3, 12), ruido(a, N, 2.5, 2.5, 13); c = mix(np.broadcast_to(OX, (a, N, 3)), OX2, np.clip(.45+.25*g+.15*l+.08*f, 0, 1)); c = mix(c, OX3, np.clip(.2*ruido(a, N, 30, 12, 14)+.12, 0, .6)); pon('OXI', c, .78+.05*f, .25, .3*f+.15*l)
    a = Z['TUB'][1]; g, l, f = ruido(a, N, 200, 30, 21), ruido(a, N, 120, 4, 22), ruido(a, N, 3, 3, 23); d = sm(1.9, 2.4, ruido(a, N, 24, 5, 24)+.4*f); c = mix(np.broadcast_to(rgb('#1f2426'), (a, N, 3)), rgb('#4a4b47'), np.clip(.25+.16*g+.10*l, 0, .8)); c = mix(c, OX2, d*.8); pon('TUB', c, .42+.06*g+.35*d, 0, .1*l-.3*d)
    a = Z['MAD'][1]; g, l, f = ruido(a, N, 60, 20, 31), ruido(a, N, 70, 2, 32), ruido(a, N, 2, 2, 33); c = mix(np.broadcast_to(rgb('#8a7350'), (a, N, 3)), rgb('#b59a6e'), np.clip(.5+.2*g+.22*l, 0, 1)); pon('MAD', c*(1+.03*f)[..., None], .85, 0, .5*l)
    x, y, d = DISCO; yy, xx = np.mgrid[0:d, 0:d]-(d-1)/2; r = np.hypot(xx, yy)/(d/2); an = np.arctan2(yy, xx); rn = np.random.default_rng(6); es = rn.normal(size=400).astype(np.float32); es2 = np.convolve(rn.normal(size=400), np.ones(9)/3, 'same').astype(np.float32); v = r*330+an/(2*np.pi)*2        # espiras del canto
    i = np.clip(v, 0, 398).astype(int); t = es[i]*.5+es2[i]*.5; n = ruido(d, d, 30, 30, 41); c = mix(np.broadcast_to(rgb('#5c5e5f'), (d, d, 3)), rgb('#8b8a86'), np.clip(.4+.25*t, 0, 1)); c = mix(c, OX2, np.clip(.22+.18*es2[i]*.6+.16*n, 0, .8)); q = (slice(y, y+d), slice(x, x+d)); C[q], R[q], M[q], H[q] = c, .5+.05*t, .5, .5*t
    x, y, w, h = CORTE; f = ruido(h, w, 3, 3, 51); C[y:y+h, x:x+w] = mix(np.broadcast_to(rgb('#8d8c88'), (h, w, 3)), OX2, np.clip(.35+.15*ruido(h, w, 14, 14, 52)+.05*f, 0, .9)); M[y:y+h, x:x+w] = .4
    x, y, w, h = ROLLO; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); on = 3.2*ruido(h, w, 160, 16, 61)+.9*ruido(h, w, 60, 7, 62); fa = (yy+on)/7.; hi = np.abs(np.sin(np.pi*fa)); t = np.random.default_rng(8).normal(size=400).astype(np.float32)[np.clip(fa+20, 0, 399).astype(int)]; hon = np.clip(.5+.5*ruido(h, w, 60, 5, 63), 0, 1)      # hilos cruzados, con los hondos en sombra
    c = mix(np.broadcast_to(rgb('#4c4c4e'), (h, w, 3)), rgb('#76726d'), np.clip(.4+.25*t, 0, 1)); c = mix(c, OX2, np.clip(.22+.16*ruido(h, w, 50, 20, 64)+.10*t, 0, .7))*(.25+.75*hi*(.55+.45*hon))[..., None]; q = (slice(y, y+h), slice(x, x+w)); C[q], R[q], M[q], H[q] = c, .5, .35, 2.2*hi*hon
    for i, k in enumerate(PAL): hx, a, b = PAL[k]; q = (slice(1484+210, 1484+270), slice(570+60*i, 630+60*i)); C[q] = rgb(hx); R[q] = a; M[q] = b; H[q] = 0
    c_.guardar(SAL, 'Acero', C, R, M, H)
if __name__ == '__main__': main()
