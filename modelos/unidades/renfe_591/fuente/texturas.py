"""Atlas del ferrobus 591-528, uno por coche, en crema y granate."""
import os, sys, numpy as np; from PIL import Image, ImageDraw, ImageFont; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
CREMA, GRANATE, BLANCO = ('#e3d7ad', '#e9deb8', '#d8cba0'), ('#6b271c', '#742e22', '#5f2118'), ('#ece8da', '#f0ecdf', '#e0dbca'); ORO = (205, 146, 62); NUM = '591-528-5'
pl.PAL.update({'cromo': ('#c9cbcb', .22, .9), 'crema': ('#e6dcb6', .45, 0), 'granate': ('#6b271c', .45, 0), 'madera': ('#a8642c', .4, 0), 'forro': ('#cfb27a', .5, 0), 'suelo': ('#46403a', .8, 0), 'asiento': ('#2f3a33', .45, 0), 'cortina': ('#c8ae7e', .9, 0), 'optica': ('#d7dcde', .1, .8), 'gris': ('#8d9090', .5, .3), 'aluminio': ('#b9bcbc', .35, .7)})
ZB, ZA = .555, 2.80; BANDAS = [(ZB-.05, GRANATE), (1.02, BLANCO), (1.08, GRANATE), (1.12, CREMA), (1.90, GRANATE)]          # bajo de la caja, alero y franjas del costado
TM = 2.25                                                                     # semiancho del testero desarrollado
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def sucia(h, w, base, seed, k=.10):
    """ensucia un color ya pintado con los ruidos de la pintura vieja"""
    c, r, R, st, m = co.pintura(h, w, [co.rgb(x) for x in ('#a0a0a0', '#a6a6a6', '#989898')], co.rgb('#7a5a48'), seed, .12); n = co.ruido(h, w, 40, 40, seed+9); return co.mix(base*(c/160.), co.rgb('#5a5040'), np.clip(k*.5+k*.35*n+k*.3*st, 0, .4)), r, R
class Coche:
    def __init__(s, k, nombre):
        s.k, s.nombre = k, nombre; s.tex = pl.Atlas(ZB-.05, ZA+.06, 100, True, largo=13.2, relieve=s.relieve, lado=BANDAS, zonas={'techo': (560, s.techo), 'morro': (int((ZA+.06-ZB+.05)*4096/13.2), s.morro)}, altos=(200, 200))
    def relieve(s, r, z): g = lambda d, w=.005: np.exp(-(d/w)**2); return -1.6*g(np.abs((np.abs(r)+.3) % 1.274-.637), .004)*(z < 1.75)-1.2*g(z-.98, .004)
    def morro(s, h):
        """testero desarrollado: el bigote, el numero y las franjas"""
        N, K = 4096, 4096/13.2; im = Image.new('RGB', (N, h), rgb(CREMA[0])); d = ImageDraw.Draw(im); X = lambda t: (t+TM)*K; Q = lambda z: (ZA+.06-z)*K; g = rgb(GRANATE[0])
        for (z, t), sig in zip(BANDAS, BANDAS[1:]+[(ZA+.1, None)]): d.rectangle((0, Q(sig[0]), N, Q(z)), fill=rgb(t[0]))
        for e in (1, -1): d.polygon([(X(e*a), Q(b)) for a, b in ((2.02, 1.755), (.66, 1.755), (.46, 1.66), (0, 1.12), (.02, 1.10), (.60, 1.655), (.72, 1.665), (2.02, 1.665))], fill=g)
        F = ImageFont.truetype(pl.FT+'Bold.ttf', int(.115*K*1.38)); d.text((X(.27), Q(1.36)), NUM, font=F, fill=ORO); c, r, R = sucia(h, N, np.asarray(im, np.float32), 810, .08); return c, r-.10, R
    def techo(s, h):
        """del alero hacia el eje: ribete granate, crema y, bajo las nervaduras, gris"""
        N, K = 4096, 4096/13.2; b = np.zeros((h, N, 3), np.float32)+co.rgb('#e2ddcc'); v = (np.arange(h)+.5)/K; b[v < .045] = co.rgb(GRANATE[0]); b[v > .62] = co.rgb('#9a9c9a'); u = (np.arange(N)+.5)/K; b[np.ix_((v > .62), u < 2.05)] = co.rgb('#e2ddcc'); return sucia(h, N, b, 830, .22)
    def rotulos(s, T, R, sd):
        X = lambda a, b: a if sd > 0 else -b                                    # r donde empieza algo que ocupa de y = a a y = b
        x = X(-1.55, -.75); k = .10; c = (x+.10, 1.56); R.poli([(c[0]+k*np.cos(a), c[1]+k*np.sin(a)) for a in np.linspace(0, 2*np.pi, 24)], rgb(GRANATE[0])); R.poli([(c[0]+k*.8*np.cos(a), c[1]+k*.8*np.sin(a)) for a in np.linspace(.3, np.pi+.3, 14)], ORO); T(x+.25, 1.62, 'RENFE', .125, (40, 52, 92)); T(x+.06, 1.30, NUM, .075, ORO)
        for a, b, t in ((-2.95, -2.6, '20 t'), (-.6, -.1, 'REV. 6-84'), (.35, .95, '56 PLAZAS' if s.k == 'Mc' else '55 PLAZAS'), (1.5, 2.0, 'FRENO')): T(X(a, b), .84, t, .05, ORO)
        for q in (-3.9, 4.0): R(q-.10, q+.10, .74, .90, (70, 26, 18), 2)
COCHES = {k: Coche(k, 'Renfe_591_'+k) for k in ('Mc', 'Rc')}
def main():
    for c in COCHES.values(): c.tex.pintar(SAL, '591'+c.k, GRANATE, ('#2b2825', '#35312d', '#201d1b'), '#4a3324', c.rotulos, None, fondo='#7a6248', mugre=.04, dano=.12)
if __name__ == '__main__': main()
