"""Atlas de la cisterna RR92: tanque y placas azules, bastidor gris verdoso y placa de rotulos, que se pinta en la parte del tanque que ella misma tapa."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI); import cisterna as ci; pl = ci.pl
NUM = '32717836014'; DC = pl.digito(NUM); assert DC == '2' and pl.digito('32717836001') == '9' and pl.digito('32717836022') == '5'         # el de la foto y los extremos de la serie, en la ficha de Renfe
ZU, DP = 3.5, .13; CORTES = (-6.69, -4.18, -1.68, 1.68, 4.18, 6.69)                          # altura del eje del tanque en el atlas, y lo que sube en el la placa de rotulos
AZUL = ('#33669a', '#3f75a8', '#2b5a88'); tex = pl.Atlas(.95, 5.71, 60, True, ci.relieve(CORTES), largo=15., iguales=True, lado=[(0, ('#74766a', '#828476', '#5f6156')), (1.27, AZUL)], zonas={'azul': (330, AZUL)}, altos=(150, 100))
def rotulos(T, R, sd):
    W = (222, 220, 210); r0, z0 = -6.45, 1.22+DP; X = lambda a: r0+a; Z = lambda b: z0+b; t = lambda a, b, s, h, f=W, tp='Bold': T(X(a), Z(b), s, h, f, tp); c = lambda a, b, u, v, **k: R(X(a), X(b), Z(u), Z(v), **k)
    R(X(-.02), X(2.02), Z(-.04), Z(.95), f=(38, 84, 132), lleno=(38, 84, 132)); c(.01, 1.99, 0, .92, f=(60, 108, 156), g=2)
    t(.06, .88, '32 RIV', .085); t(.06, .74, '71 RENFE', .085); t(.06, .60, f'{NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', .085); t(.06, .45, 'Zans', .085); t(.06, .30, '24 500 kg', .05); t(.06, .22, '85 000 l', .05); t(.06, .13, '16,74 m   - 11,70 m -', .042)
    c(.62, 1.02, .05, .30, g=2)                                                              # cuadro de cargas: 16, 18, 20 y 22,5 t por eje menos la tara
    for i, fl in enumerate((('', 'A', 'B', 'C', 'D'), ('S', '39,5', '47,5', '55,5', '65,5'), ('120', '39,5', '47,5', '55,5', ''))): [T(X(1.00+.19*j), Z(.88-.07*i), q, .045) for j, q in enumerate(fl)]
    c(.98, 1.95, .67, .89, g=2); c(1.02, 1.32, .33, .60, f=W, g=4, lleno=(44, 44, 42)); t(1.05, .55, 'RR92', .05); t(1.05, .47, '310.714', .035)
    R.poli([(X(1.50+.13*a), Z(.47+.13*b)) for a, b in ((0, 1), (1, 0), (0, -1), (-1, 0))], (196, 60, 38)); R.poli([(X(1.50+.03*a), Z(.465+.05*b)) for a, b in ((-1, -.6), (0, 1.3), (1, -.6))], (30, 26, 24))          # rombo de liquido inflamable
    c(1.62, 1.95, .05, .31, f=(24, 22, 20), g=4, lleno=(214, 104, 34)); R(X(1.62), X(1.95), Z(.175), Z(.185), f=(24, 22, 20), g=1); t(1.69, .295, '30', .085, (24, 22, 20)); t(1.655, .165, '1202', .085, (24, 22, 20))         # gasoleo
    t(1.05, .22, 'DESCARGA POR', .032); t(1.05, .17, 'LAS DOS BOCAS', .032); t(1.05, .10, 'REV', .04)
    A = (214, 176, 60); T(-7.0, 1.15, 'Y 21-Pse', .05); T(-2.6, 1.15, f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}', .06); T(2.4, 1.15, 'REV', .05); R(2.6, 3.1, 1.05, 1.14); T(5.0, 1.15, '65 500 kg', .055); T(-.25, 1.13, 'DESCARGA', .045, A)
    g = np.random.default_rng(8)                                                              # chorretones de combustible bajo la boca de carga
    for x in g.uniform(-.75, .45, 26): h = g.uniform(.5, 2.6); w = g.uniform(.006, .03); k = g.uniform(.6, .88); R.poli([(x-w, 5.5), (x+w, 5.5), (x+w*.4, 5.5-h), (x-w*.4, 5.5-h)], tuple(int(q*k) for q in (42, 92, 146)))
def main(): tex.pintar(SAL, 'RR92', ('#74766a', '#828476', '#5f6156'), ('#46463e', '#545348', '#33322c'), '#5a3a28', rotulos, None, mugre=.02, dano=.16)
if __name__ == '__main__': main()
