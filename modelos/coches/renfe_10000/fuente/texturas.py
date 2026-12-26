"""Atlas de los coches de la serie 10000, uno por coche: primera (A10x), segunda (B11x), segunda con cafeteria (BR4x) y literas (Bc10x), con la decoracion Estrella y con la blanca y azul."""
import os, sys, math, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
from PIL import ImageDraw
pl.PAL.update({'forro': ('#cfc6b2', .6, 0), 'suelo': ('#5b4a3c', .85, 0), 'madera': ('#b58c5a', .45, 0), 'cabezal': ('#ddd9cd', .8, 0), 'lechoso': ('#cfd3cf', .3, 0), 'aluminio': ('#b9bcbc', .35, .7), 'asiento_1': ('#7a3f2a', .9, 0), 'asiento_2': ('#b3602a', .85, 0), 'cortina': ('#c06a24', .9, 0),
    'naranja_p': ('#c2561c', .4, 0), 'blanco_p': ('#dcdddb', .35, 0), 'laton': ('#b4b8ba', .3, .85), 'cofre': ('#6c6a63', .75, .1), 'bastidor10': ('#5d605f', .65, .2), 'techo_e': ('#5a5148', .6, 0), 'techo_b': ('#9fabb5', .55, 0), 'inox': ('#c4c7c8', .28, .9), 'optica': ('#d5d8d6', .15, .6), 'verde_p': ('#2f6b48', .4, 0), 'manta': ('#8a4a2c', .95, 0), 'almohada': ('#e6e3da', .8, 0)})
v3 = lambda h, d=3: tuple('#'+''.join(f'{int(np.clip(int(h[i:i+2], 16)*k, 0, 255)):02x}' for i in (1, 3, 5)) for k in (1, 1+d/100, 1-d/100))
rgb = lambda h: tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
MARRON, CREMA, NARANJA, BLANCO, AZUL, GRIS = '#5e2d1c', '#dccda6', '#b5611c', '#dfe0de', '#2b3f94', '#4d565b'
Z0, ZB, ZA = .57, .95, 3.22                                                    # bajo de las puertas, bajo del costado y alero
PU = (11.42, 12.44)                                                            # puerta, desde el centro del coche
# bandas de abajo arriba: (altura desde la que manda, color)
LIBREAS = {'estrella': dict(bandas=((Z0, MARRON), (1.09, CREMA), (1.60, NARANJA), (1.73, CREMA), (1.87, MARRON), (3.05, CREMA)), techo='#5f564c', puerta='naranja_p', letra=rgb('#d9cfa0'), fondo=MARRON),
           'azul': dict(bandas=((Z0, GRIS), (1.12, BLANCO), (1.25, AZUL), (1.72, BLANCO)), techo='#a3aeb7', puerta='blanco_p', letra=(40, 52, 104), fondo=BLANCO)}
class Coche:
    """n departamentos de 'paso' metros con ventanas de 'vano'; banco: plazas de cada asiento. bar: el resto del coche es cafeteria. literas: los departamentos llevan tres camas a cada lado"""
    def __init__(s, k, librea, uic, serie, clase, n, paso, vano, banco, tara, plazas, bar=False, literas=False):
        s.k, s.librea, s.uic, s.serie, s.clase, s.n, s.paso, s.vano, s.banco, s.tara, s.plazas, s.bar, s.literas = k, librea, uic, serie, clase, n, paso, vano, banco, tara, plazas, bar, literas; s.asiento = f'asiento_{clase}'; s.nombre = 'Renfe_'+k; s.dc = pl.digito(uic); s.L = L = LIBREAS[librea]
        s.tex = pl.Atlas(Z0-.02, ZA+.03, 260, largo=13.2, iguales=True, relieve=s.relieve, lado=[(z, v3(c)) for z, c in L['bandas']], zonas={'techo': (420, v3(L['techo']))}, altos=(200, 200))
    def ventanas(s):
        """(r, ancho, clase) de un costado: d departamento, b cafeteria, t extrema, w retrete"""
        return ([((i-(s.n-1)/2)*s.paso, s.vano, 'd') for i in range(s.n)] if not s.bar else [((i-5)*1.878, s.vano, 'd' if i < 4 else 'b') for i in range(11) if i not in (4, 5)])+[(-10.84, .63, 'w'), (10.84, .63, 't')]
    def relieve(s, r, z):
        """juntas de la chapa y bordes de la puerta"""
        R = np.zeros(np.broadcast_shapes(r.shape, z.shape), np.float32); a = np.abs(r); g = lambda d, w=.005: np.exp(-(d/w)**2); return R-.8*g(np.abs((a-1.88) % 3.756-1.878), .004)*(a < PU[0]-.5)*(z > ZB)-1.2*g(z-1.02, .004)*(a < PU[0]-.2)
    def rotulos(s, T, R, sd):
        L = s.L; AM = L['letra']; MA = rgb(L['fondo']); es = s.librea == 'estrella'; NE = (30, 28, 26); u = s.uic; num = f'{u[:2]} {u[2:4]} {u[4:6]}-{u[6:8]} {u[8:]}-{s.dc}'
        def centro(r, z, t, h, f, est=1.): T(r-len(t)*h*.36*est, z, t, h, f, est=est)
        def galleta(r, z, b, f, fo):
            """emblema ovalado de la Renfe de los ochenta: las dos flechas dentro de una elipse"""
            a = b*.55; R.poli([(r+a*math.cos(t)*.97+b*.12*math.sin(t), z+b*math.sin(t)) for t in np.linspace(0, 2*math.pi, 40)], f)
            for k in (1, -1): R.poli([(r+k*p, z+k*q) for p, q in ((-a*.95, .035*b), (a*.30, .035*b), (a*.30, .20*b), (-a*.02, .20*b), (a*.02, .42*b), (-a*1.2, .16*b))], fo)
        if not es:                                                             # una linea fina bajo las ventanas
            R(-PU[0], -.0001, 1.785, 1.80, (52, 58, 70), 1, (52, 58, 70)); R(.0001, PU[0], 1.785, 1.80, (52, 58, 70), 1, (52, 58, 70))
        r1 = (s.n-1)/2*s.paso-s.paso/2 if not s.bar else 8.45
        for e in (1, -1):
            if es: galleta(e*r1, 2.46, .29, AM, MA)
            else:                                                              # rombo de las unidades de negocio
                r = e*r1; R.poli([(r, 2.72), (r+.17, 2.46), (r, 2.20), (r-.17, 2.46)], AM)
                for q in (-.085, .0, .085): R.poli([(r-.10+q*.4, 2.46+q-.035), (r+.12+q*.4, 2.46+q+.02), (r+.12+q*.4, 2.46+q+.045), (r-.10+q*.4, 2.46+q-.005)], MA)
            q = e*10.27; R(q-.10, q+.10, 1.98, 2.74, AM, 2); T(q-.055, 2.69, str(s.clase), .20, AM); [T(q-.075, 2.42-.07*i, t, .034, AM) for i, t in enumerate((f'{s.plazas} PLZ', 'NO FUM', 'ASEO', 'CLIMAT'))]
            k = .085; r = e*9.75; R.poli([(r, 1.02+k), (r+k, 1.02), (r, 1.02-k), (r-k, 1.02)], AM if es else (225, 225, 222)); R.poli([(r, 1.02+k*.75), (r+k*.75, 1.02), (r, 1.02-k*.75), (r-k*.75, 1.02)], MA if es else rgb(GRIS)); T(r-.045, 1.045, '160', .042, AM if es else (225, 225, 222))
        if es: centro(-.94, 1.52, 'RENFE', .085, NE, 1.05); centro(-.94, 1.40, num, .058, NE); centro(-.94, 1.29, s.serie, .085, NE)
        else: T(-3.2, 1.075, f'RENFE  {num}  {s.serie}', .070, (225, 225, 222))
        f = AM if es else (225, 225, 222)
        for a, t in ((1.2, f'{s.tara} t'), (1.62, '26,4 m'), (2.15, 'R 160'), (2.65, 'AIRE ACONDICIONADO'), (-6.4, 'FRENO DE AIRE'), (-7.3, 'REV. 24 M')): T(a, 1.055, t, .042, f)
        for a in (-1.62, .80): R(a, a+.20, 1.22, 1.60, tuple(int(v*.82) for v in (rgb(CREMA) if es else rgb(AZUL))), 2)          # registros
        if s.literas: [centro(e*10.27+.0, 1.93, 'LITERAS', .045, AM) for e in (1, -1)]
        if s.bar: centro(-1.75, 2.50, 'CAFETERIA', .16, AM, 1.)
COCHES = {c.k: c for c in (
    Coche('A10x_Estrella', 'estrella', '50711970012', 'A10x-10012', 1, 10, 2.066, 1.28, 3, 44, 60), Coche('B11x_Estrella', 'estrella', '51712170204', 'B11x-10204', 2, 11, 1.878, 1.16, 4, 44, 88), Coche('BR4x_Estrella', 'estrella', '51718570807', 'BR4x-10807', 2, 4, 1.878, 1.16, 4, 44, 32, True), Coche('Bc10x_Estrella', 'estrella', '51715070601', 'Bc10x-10601', 2, 10, 2.066, 1.16, 3, 44, 60, literas=True),
    Coche('A10x_Azul', 'azul', '50711970025', 'A10x-10025', 1, 10, 2.066, 1.28, 3, 44, 60), Coche('B11x_Azul', 'azul', '51712170243', 'B11x-10243', 2, 11, 1.878, 1.16, 4, 44, 88), Coche('BR4x_Azul', 'azul', '51718570814', 'BR4x-10814', 2, 4, 1.878, 1.16, 4, 44, 32, True))}
def main():
    for k in sys.argv[1:] or COCHES: c = COCHES[k]; es = c.librea == 'estrella'; c.tex.pintar(SAL, c.k, v3(c.L['fondo']), ('#3a3733', '#45413c', '#2c2a27'), '#4a3324', c.rotulos, None, fondo='#8d7c5c' if es else '#a9abab', mugre=.05, dano=.02)
if __name__ == '__main__': main()
