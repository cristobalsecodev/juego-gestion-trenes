"""Atlas de la tolva TT8: tanque verde azulado, descolorido y desconchado por arriba, y bastidor pardo. El grano es el de la TT5."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_rr92/fuente')); import cisterna as ci; pl = ci.pl; co = pl.co
NUM = '81719335038'; DC = pl.digito(NUM); assert pl.digito('81719335000') == '3' and pl.digito('81719335058') == '1' and DC == '3'         # extremos de la serie en la ficha y el de la foto
NAC = '576.039'; ZU = 4.05; CORTES = (-6., -3.6, -1.2, 1.2, 3.6, 6.)
VERDE = ('#3f6d60', '#4d7c6e', '#345a50'); PARDO = ('#5c423d', '#6b4f48', '#483230')
def interior(h, N=4096):
    c = co.ruido(h, N, 30, 60, 5); return co.mix(np.broadcast_to(co.rgb('#6d5a48'), (h, N, 3)), co.rgb('#b79f74'), np.clip(.35+.15*c, 0, .8)), np.full((h, N), .7, np.float32), .1*c
tex = pl.Atlas(.93, 6.37, 50, True, ci.relieve(CORTES, 1.8), largo=15., iguales=True, lado=[(0, PARDO), (1.70, VERDE)], zonas={'verde': (180, VERDE)}, altos=(110, 80))
def rotulos(T, R, sd):
    W = (214, 216, 206); z = lambda h: ZU+pl.np.arcsin((h-2.67)/1.47)*1.47                          # h: altura real sobre el carril
    T(-5.55, z(3.02), '81', .15); T(-5.55, z(2.83), '71', .15); T(-5.55, z(2.64), f'{NUM[4:7]} {NUM[7]} {NUM[8:]} {DC}', .15); T(-5.55, z(2.42), 'Uagps', .12)
    T(-5.55, z(2.02), '25 500 kg', .075); T(-5.55, z(1.92), '88 m³', .075)
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '38,5', '46,5', '54,5'))):                    # 16, 18 y 20 t por eje menos la tara
        for j, t in enumerate(fl): x, y = -4.35+.24*j, z(2.08)-.12*i; R(x, x+.24, y-.12, y, g=2); T(x+.03, y-.02, t, .07)
    R(-2.75, -2.25, z(1.92), z(2.05), g=2); T(-2.71, z(2.035), 'CEREALES', .06); R(1.55, 2.05, z(2.14), z(2.36), g=2); [T(1.58, z(2.34-.06*i), t, .038) for i, t in enumerate(('TECHO CON', 'VOLANTE', '12,00 x 0,50'))]
    R(2.85, 3.17, z(2.04), z(2.38), g=2); [T(2.88, z(2.36-.065*i), t, .038) for i, t in enumerate(('REV', '6 A', 'ALBACETE'[:0], '16.8.02'))]; [T(2.75, z(1.78-.07*i), t, .05) for i, t in enumerate(('RENFE', 'MERCANCIAS', 'CARGA A GRANEL'))]
    T(-5.05, 1.47, f'TT  {NAC}', .11); T(-4.2, 1.14, 'Y 21-Cse', .055); T(.95, 1.45, '15,74 m', .06); T(2.2, 1.45, '- 9,50 m -', .06); T(-2.7, 1.14, 'REV', .055); R(-2.5, -2.0, 1.04, 1.13); T(4.4, 1.14, '54 500 kg', .06)
    g = np.random.default_rng(12); f = (118, 82, 78)                                                  # desconchones hasta la imprimacion, a los lados del techo
    for x in np.concatenate([g.normal(-5.2, .55, 60), g.normal(-3.2, .6, 34), g.uniform(-6.5, 6.5, 40)]): h = 5.95-abs(g.normal(0, .33)); a = g.uniform(.02, .11); n = 9; R.poli([(x+a*g.uniform(.4, 1.1)*np.cos(6.283*k/n), h+a*1.5*g.uniform(.4, 1.1)*np.sin(6.283*k/n)) for k in range(n)], f)
    for x in g.uniform(-6.2, 6.2, 60): h = g.uniform(.4, 1.8); w = g.uniform(.008, .03); k = g.uniform(.9, 1.35); R.poli([(x-w, 6.05), (x+w, 6.05), (x+w*.3, 6.05-h), (x-w*.3, 6.05-h)], tuple(int(q*k) for q in (76, 122, 104)))          # polvo que escurre de la boca
def main():
    tex.pintar(SAL, 'TT8', PARDO, ('#41322d', '#4e3d37', '#2f2421'), '#5b332a', rotulos, interior, mugre=.02, dano=.22); co.cargar('texturas_tt5', co.RAIZ+'/vagones/renfe_tt5/fuente/texturas.py').grano(co.rgb, SAL)
if __name__ == '__main__': main()
