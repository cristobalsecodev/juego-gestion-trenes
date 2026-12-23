"""Atlas de la 278-007: verde con la linea amarilla que baja hacia el centro del morro. Aqui esta tambien la planta del morro, que comparten la textura y la geometria."""
import os, sys, math, numpy as np; from PIL import Image, ImageDraw, ImageFont; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
VERDE, ROJO, AMA = ('#4a775b', '#538164', '#406b51'), '#9a4030', (222, 170, 58); NUM = '278-007-0'
pl.PAL.update({'verde': ('#4a775b', .5, 0), 'verdeosc': ('#34553f', .6, 0), 'lama': ('#8f978a', .5, .3), 'lamaosc': ('#50574f', .6, .2), 'forro': ('#9aa79a', .6, 0), 'mesa': ('#3b4245', .6, 0), 'asiento': ('#3a2a24', .85, 0), 'suelo': ('#46403a', .8, 0), 'optica': ('#d7dcde', .1, .8), 'panto': ('#6d4a3e', .6, .3), 'cobre': ('#8a5a3a', .5, .6), 'carbon': ('#1c1b1a', .7, 0), 'cofre': ('#4b4a45', .6, .3), 'aislador': ('#5e2f1e', .22, 0), 'manga': ('#c9c3b2', .8, 0), 'cromo': ('#b9bcbc', .3, .8), 'malla': ('#1d221f', .8, .2), 'ladrillo': (ROJO, .55, 0), 'gris': ('#6f7672', .55, .4)})
L, W = 9.4965, 1.475; Z0, Z1, ZM0, ZM1 = 1.28, 3.76, .56, 3.80; D_PUERTA, TM, LM, DR = 3.23, 4.75, 12.8, .82          # mitad de la caja, semiancho; alturas del costado y del morro en el atlas; donde pasa de uno a otro; donde acaba la esquina redonda
def _planta():
    """media planta del morro: puntos (x, d) y longitud desarrollada desde el centro; d = distancia al frente"""
    q = [(x, .08*x*x) for x in np.linspace(0, 1, 9)]; a, b, c, e = map(np.array, ((1., .08), (1.20, .112), (1.42, .30), (W, DR)))
    q += [tuple(a*(1-t)**3+b*3*t*(1-t)**2+c*3*t*t*(1-t)+e*t**3) for t in np.linspace(0, 1, 20)[1:]]+[(W, L)]; l = [0]
    for p, r in zip(q, q[1:]): l.append(l[-1]+math.dist(p, r))
    return np.array(q), np.array(l)
PL, PS = _planta(); en_d = lambda d: float(PS[-1]-(L-d)) if d >= DR else float(np.interp(d, PL[:, 1], PS))          # desarrollo del punto que esta a distancia d del frente
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def sucia(h, w, base, seed, k=.10):
    """ensucia un color ya pintado con los ruidos de la pintura vieja"""
    c, r, R, st, m = co.pintura(h, w, [co.rgb(x) for x in ('#a0a0a0', '#a8a8a8', '#969696')], co.rgb('#7a5a48'), seed, .10); n = co.ruido(h, w, 40, 40, seed+9); return co.mix(base*(c/160.), co.rgb('#3d3a30'), np.clip(k*.5+k*.35*n+k*.35*st, 0, .5)), r, R
def morro(h):
    """morro desarrollado, de puerta a puerta. Por debajo de 1,66 m, en el centro, va el frente de la traviesa"""
    N, K = 4096, 4096/LM; im = Image.new('RGB', (N, h), rgb(VERDE[0])); d = ImageDraw.Draw(im); X = lambda t: (t+TM)*K; Q = lambda z: (ZM1-z)*K; g = int(.052*K)
    d.rectangle((X(-1.19), Q(1.345), X(1.19), h), fill=rgb(ROJO))
    B = [(TM, 2.87), (1.60, 2.87), (1.46, 2.86), (1.32, 2.835), (1.16, 2.785), (.98, 2.70), (.80, 2.585), (.60, 2.44), (.40, 2.29), (.235, 2.175)]
    for e in (1, -1):
        d.line([(X(e*a), Q(b)) for a, b in B], fill=AMA, width=g, joint='curve'); d.line([(X(e*.235), Q(2.19)), (X(e*.205), Q(1.985)), (X(e*.08), Q(1.985)), (X(e*.055), Q(1.955)), (X(0), Q(1.94))], fill=AMA, width=g-3, joint='curve')
    d.line((X(-.235), Q(2.17), X(.235), Q(2.17)), fill=AMA, width=g)
    d.line((X(-1.9), Q(3.0), X(1.9), Q(3.0)), fill=(34, 62, 46), width=3)                     # junta de la tapa del morro
    F = ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', int(.105*K*1.38)); w = F.getlength(NUM); d.text((X(0)-w/2, Q(1.545)), NUM, font=F, fill=AMA); u = F.getlength(NUM[:-2]); d.line((X(0)-w/2, Q(1.41), X(0)-w/2+u, Q(1.41)), fill=AMA, width=3)
    for e in (1, -1): d.rectangle((X(e*en_d(2.35))-14, Q(1.56), X(e*en_d(2.35))+14, Q(1.42)), fill=(196, 130, 40))
    c, r, R = sucia(h, N, np.asarray(im, np.float32), 810, .10); z = (ZM1-(np.arange(h)+.5)/K)[:, None]; return co.mix(c, co.rgb('#3a3429'), np.clip(.35*co.sm(1.5, .7, z)*(1+.5*co.ruido(h, N, 30, 30, 77)), 0, .5)), r-.08, R
def techo(h):
    """del alero hacia el eje: verde que se va ensuciando de hollin y polvo de los frotadores"""
    N, K = 4096, 4096/LM; b = np.zeros((h, N, 3), np.float32)+co.rgb('#476e55'); v = ((np.arange(h)+.5)/K)[:, None]; b = co.mix(b, co.rgb('#4a4238'), np.repeat(np.clip(.12+.55*co.sm(.15, .9, v), 0, .7), N, 1)); return sucia(h, N, b, 830, .22)
def relieve(r, z): g = lambda d, w=.004: np.exp(-(d/w)**2); return -1.4*(g(np.abs(r)-3.2)+g(r))*(z < 2.34)-1.0*g(z-1.42)
tex = pl.Atlas(Z0, Z1, 60, True, largo=LM, relieve=relieve, zonas={'techo': (420, techo), 'morro': (int((ZM1-ZM0)*4096/LM)+6, morro)}, altos=(320, 220))
def rotulos(T, R, sd):
    R.poli([(-7, 2.844), (7, 2.844), (7, 2.896), (-7, 2.896)], AMA); o = (190, 150, 62)
    T(.70, 1.98, 'RENFE', .15, o); T(.72, 1.76, NUM, .10, o); T(-5.0, 1.86, 'T 120 t', .05, o); T(-5.0, 1.78, 'L 20,193 m', .05, o); T(-5.0, 1.70, 'V.M. 110', .05, o); R(-5.05, -4.55, 1.63, 1.90, o, 1); R.poli([(-4.42, 1.88), (-4.30, 1.88), (-4.36, 1.70)], o)
    for e in (1, -1): R(e*5.92-.32, e*5.92+.32, 1.33, 3.33, (24, 44, 33), 4)                  # puertas, para la version lejana
def main(): tex.pintar(SAL, '278', VERDE, ('#2f2c29', '#3a3531', '#24211f'), '#5a3a28', rotulos, None, fondo='#3f3a2e', mugre=.05, dano=.15)
if __name__ == '__main__': main()
