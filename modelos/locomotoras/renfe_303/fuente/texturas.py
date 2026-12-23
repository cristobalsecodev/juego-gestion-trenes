"""Atlas de la 303-032: verde con franja amarilla, que baja hacia la rejilla del morro, y testeros a rayas."""
import os, sys, math, numpy as np; from PIL import Image, ImageDraw, ImageFont; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
VERDE, AMA, ORO, PLACA = ('#2f5b41', '#366549', '#284f38'), (222, 154, 44), (216, 168, 62), (158, 44, 36); NUM = '303-032-7'
pl.PAL.update({'verde': ('#2f5b41', .5, 0), 'verdeosc': ('#1f3d2c', .6, 0), 'forro': ('#9aa79a', .6, 0), 'mesa': ('#7d8a80', .6, 0), 'asiento': ('#3a2a24', .85, 0), 'suelo': ('#46403a', .8, 0), 'optica': ('#d7dcde', .1, .8), 'optroja': ('#9c1414', .15, .1), 'aluminio': ('#b4b6b4', .42, .75), 'bielaroja': ('#7e2a22', .5, .2), 'radiador': ('#191715', .8, .2), 'manga': ('#8f8a7c', .8, 0), 'gris': ('#8f938d', .5, .4), 'ambar': ('#d98a20', .5, 0)})
LM, Z0, Z1, F0, F1 = 7.8, 1.28, 3.66, 1.28, 3.12                                 # metros de cada tira; alturas del costado y de los frentes en el atlas
A, RC, TA = .85, .14, .0; TC = A-RC+math.pi/2*RC                                  # semiancho del capo, radio de su esquina y desarrollo hasta el final de la esquina
U_MORRO, U_TRAS, U_VIGA = 1.05, 3.65, 6.45; BR = 1.34                            # centro, en la zona de los frentes, del morro, la caja de atras y la traviesa
YE = 3.70-RC                                                                     # |y| donde acaba la esquina del morro
JA, JB = 2.605, 2.43                                                            # la franja, donde el costado pasa al morro
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def sucia(h, w, base, seed, k=.10):
    """ensucia un color ya pintado con los ruidos de la pintura vieja"""
    c, r, R, st, m = co.pintura(h, w, [co.rgb(x) for x in ('#a0a0a0', '#a8a8a8', '#969696')], co.rgb('#7a5a48'), seed, .15); n = co.ruido(h, w, 40, 40, seed+9); return co.mix(base*(c/160.), co.rgb('#2f2a22'), np.clip(k*.5+k*.35*n+k*.35*st, 0, .5)), r, R
def frentes(h):
    N, K = 4096, 4096/LM; im = Image.new('RGB', (N, h), rgb(VERDE[0])); d = ImageDraw.Draw(im); Q = lambda z: (F1-z)*K; ft = lambda a, n='Bold': ImageFont.truetype(pl.FT+n+'.ttf', int(a*K*1.38))
    def txt(cx, z, t, a, f): F = ft(a); d.text((cx-F.getlength(t)/2, Q(z)-F.getbbox('H')[1]), t, font=F, fill=f)
    X = lambda t: (U_MORRO+t)*K                                                  # ---- morro
    for e in (1, -1): d.polygon([(X(e*a), Q(b)) for a, b in ((TC+.02, JA+.013), (TC+.02, JB+.013), (.64, JB-.187), (.64, JA-.187))], fill=AMA)
    g = int(.022*K); d.line([(X(-.42), Q(2.03)), (X(0), Q(1.50)), (X(.42), Q(2.03))], fill=AMA, width=g); d.rectangle((X(-.36), Q(2.045), X(.36), Q(1.93)), fill=(24, 34, 28)); txt(X(0), 2.022, NUM, .085, ORO)
    X = lambda t: (U_TRAS+t)*K; d.rectangle((X(-BR-.02), Q(2.735), X(BR+.02), Q(2.565)), fill=AMA); txt(X(.0), 2.40, NUM, .10, ORO)          # ---- caja de atras
    for t in (-1.24, -.44, .44, 1.24): d.line((X(t), Q(2.98), X(t), Q(1.46)), fill=(20, 40, 29), width=4)
    X = lambda t: (U_VIGA+t)*K; Y = lambda z: (F1-(z+1.70))*K; n = (34, 32, 30)          # ---- traviesa a rayas, bajada 1,70 m en el atlas
    d.rectangle((X(-1.33), Q(F1), X(1.33), h), fill=n)
    for k in range(-1, 8):
        for e in (1, -1): p = .30*k; d.polygon([(X(e*a), Y(b)) for a, b in ((0, .30+p), (0, .45+p), (1.33, .45+p-1.10), (1.33, .30+p-1.10))], fill=AMA)
    im2 = np.asarray(im, np.float32); c, r, R = sucia(h, N, im2, 810, .12); im = Image.fromarray(np.uint8(np.clip(c, 0, 255))); d = ImageDraw.Draw(im); F = ft(.13)
    for x, t in ((-.52, 'RENFE'), (.50, '10332')): d.text((X(x)-F.getlength(t)/2, Y(1.185)), t, font=F, fill=(214, 212, 204))
    return np.asarray(im, np.float32), r-.05, R
def relieve(r, z): g = lambda d, w=.004: np.exp(-(d/w)**2); q = np.abs(r); return -1.1*g(z-1.47)*(np.abs(r) > .55)
tex = pl.Atlas(Z0, Z1, 60, True, largo=LM, relieve=relieve, zonas={'frentes': (int((F1-F0)*4096/LM)+6, frentes)}, altos=(180, 240))
PUERTAS = [(-2.79, -1.67), (-1.67, -.59), (-.59, .57)]                          # hojas del capo, de dos en dos
COLS = [(-2.665, -2.285), (-2.20, -1.82), (-1.57, -1.19), (-1.07, -.69), (-.46, -.11), (.05, .42)]          # persianas del capo
PASO = .04
VENT, PU = (1.08, 1.70), (1.79, 2.45)                                          # ventanilla y puerta de la cabina
def rotulos(T, R, sd):
    """r = sd*y: en el costado izquierdo (+X) el morro queda a la izquierda de quien mira; en el derecho, a la derecha"""
    q = lambda a, b: (sd*a, sd*b) if sd > 0 else (sd*b, sd*a); s = sd; o = (18, 36, 26)
    R.poli([(s*-3.24, 2.565), (s*4, 2.565), (s*4, 2.735), (s*-3.24, 2.735)], AMA); R.poli([(s*-3.24, 2.735), (s*-YE, JA), (s*-(YE+.03), JA-.012), (s*-(YE+.03), JB-.012), (s*-YE, JB), (s*-3.24, 2.565)], AMA)
    for a, b in PUERTAS: a_, b_ = q(a, b); R(a_, b_, 1.50 if a < -.7 else 1.80, 2.97, o, 3); m = (a_+b_)/2; R(m, m+.004, 1.50 if a < -.7 else 1.80, 2.97, o, 2)
    for a, b in COLS+[(2.55, 2.92)]:
        a_, b_ = q(a, b); z0, z1 = (2.16, 2.94) if a < 2 else (2.07, 2.39)
        for k in range(int(round((z1-z0)/PASO))+1): R(a_, b_, z0+k*PASO-.004, z0+k*PASO+.006, None, 0, (24, 44, 33))          # sombra de cada lama
    a, b = q(*PU); R(a, b, 1.70, 3.60, o, 4)                                    # puerta, para la version lejana
    c = s*.80; k = .10; R.poli([(c, 2.12+k*1.35), (c+k*.8, 2.12), (c, 2.12-k*1.35), (c-k*.8, 2.12)], ORO); R.poli([(c, 2.12+k*.9), (c+k*.5, 2.12), (c, 2.12-k*.9), (c-k*.5, 2.12)], (47, 91, 65)); T(c-.035, 2.155, 'R', .07, ORO)
    x = s*1.37; W = .27
    for z0, z1 in ((2.30, 2.49), (1.80, 1.99)): R(x-W, x+W, z0, z1, (205, 170, 120), 3, PLACA)
    T(x-.20, 2.445, 'RENFE', .085, (225, 205, 170)); T(x-.235, 1.965, '10332', .125, (225, 205, 170)); T(x-.17, 2.22, 'RENFE', .075, ORO); T(x-.15, 2.11, 'PTV 48 t', .05, ORO); T(x-.31, 1.74, NUM, .10, ORO)
def main(): tex.pintar(SAL, '303', VERDE, ('#2b2826', '#34302d', '#211f1d'), '#5a3a28', rotulos, None, fondo='#33302a', mugre=.05, dano=.2)
if __name__ == '__main__': main()
