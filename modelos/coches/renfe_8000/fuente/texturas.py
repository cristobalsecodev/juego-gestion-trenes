"""Atlas de los coches de la serie 8000, uno por coche: BB-8500, de segunda, y AA-8000, de primera."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mmc3/fuente')); import plataforma as pl; co = pl.co
VERDE = ('#2f3c26', '#33412b', '#2b3722'); TECHO = ('#8f9596', '#9a9f9f', '#7f8586'); AM = (226, 194, 66); GR = tuple(int(VERDE[0][i:i+2], 16) for i in (1, 3, 5))
pl.PAL.update({'laton': ('#b08a3c', .35, .8), 'madera': ('#8a5c36', .45, 0), 'forro': ('#c9bd9c', .6, 0), 'suelo': ('#4a4238', .8, 0), 'asiento_2': ('#5a3a26', .6, 0), 'asiento_1': ('#5d6b4a', .9, 0), 'cabezal': ('#ddd9cd', .8, 0), 'lechoso': ('#dfe2de', .3, 0), 'aluminio': ('#b9bcbc', .35, .7)})
ZB, ZA = 1.07, 3.22                                                            # bajo del costado y alero
class Coche:
    """n departamentos de 'paso' metros, con ventanas de 'vano'; 'plazas' por banco"""
    def __init__(s, k, uic, serie, clase, n, paso, vano, banco, asiento, tara, plazas):
        s.k, s.uic, s.serie, s.clase, s.n, s.paso, s.vano, s.banco, s.asiento, s.tara, s.plazas = k, uic, serie, clase, n, paso, vano, banco, asiento, tara, plazas; s.nombre = 'Renfe_'+k; s.dc = pl.digito(uic)
        s.tex = pl.Atlas(ZB-.03, ZA+.03, 260, largo=13.2, iguales=True, relieve=s.relieve, zonas={'techo': (420, TECHO)}, altos=(260, 200))
    def relieve(s, r, z):
        """juntas de la chapa, bordes de las puertas y nervio de debajo de las ventanas"""
        R = np.zeros(np.broadcast_shapes(r.shape, z.shape), np.float32); a = np.abs(r); g = lambda d, w=.005: np.exp(-(d/w)**2)
        R = R-3.*(g(a-PU[0])+g(a-PU[1]))*(z < 3.12)-3.*g(z-3.12)*(a > PU[0])*(a < PU[1])-.8*g(np.abs((a-1.74) % 3.48-1.74), .004)*(a < PU[0]-.3)-1.2*g(z-1.16, .004)
        return R
    def rotulos(s, T, R, sd):
        def centro(r, z, t, h, est=1.): T(r-len(t)*h*.36*est, z, t, h, AM, est=est)
        centro(.42, 1.86, 'RENFE', .13, 1.15); u = s.uic; T(.10, 1.64, f'{u[:2]} {u[2:4]} {u[4:6]}-{u[6:8]} {u[8:]}-{s.dc}', .075, AM); T(.24, 1.50, f'{s.serie}', .11, AM)
        for r in (-11.66, 11.60): T(r-.05, 3.0, str(s.clase), .20, AM)
        for r in (-9.95, 9.95):                                                 # rombo de los 120 km/h
            k = .10; z = 1.20; R.poli([(r, z+k), (r+k*1.5, z), (r, z-k), (r-k*1.5, z)], AM); R.poli([(r, z+k*.72), (r+k*1.08, z), (r, z-k*.72), (r-k*1.08, z)], GR); T(r-.06, z+.028, '120', .045, AM)
        for a, b, t in ((-2.3, -1.66, f'{s.plazas} PLAZAS'), (-1.50, -1.08, '1ª ZONA'), (-.92, -.40, f'{s.tara} t'), (.40, .98, 'FRENO VACIO'), (1.12, 1.42, 'REV.'), (1.56, 1.90, '26,4 m')): R(a, b, 1.12, 1.22, AM, 2); T(a+.03, 1.20, t, .050, AM)
        if s.clase == 1: R(-13.0, -.0001, 3.10, 3.165, AM, 1, AM); R(.0001, 13.0, 3.10, 3.165, AM, 1, AM)
        R(9.60, 10.50, 1.72, 1.98, (225, 228, 228), 2, (225, 228, 228)); T(9.70, 1.93, 'MADRID-CHAMARTIN', .062, (40, 60, 110)); T(9.70, 1.82, 'A CORUÑA', .062, (40, 60, 110))
PU = (11.86, 12.70)                                                            # puerta, desde el centro del coche
COCHES = {'BB8500': Coche('BB8500', '50712208578', 'BB-8578', 2, 12, 1.74, 1.20, 4, 'asiento_2', '38', 96), 'AA8000': Coche('AA8000', '50711908098', 'AA-8098', 1, 10, 2.08, 1.40, 3, 'asiento_1', '38', 60)}
def main():
    for c in COCHES.values(): c.tex.pintar(SAL, c.k, VERDE, ('#2b2926', '#36332f', '#201e1c'), '#4a3324', c.rotulos, None, fondo='#333a2c', mugre=.05, dano=.12)
if __name__ == '__main__': main()
