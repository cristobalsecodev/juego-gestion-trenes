"""Atlas del frigorifico Ibbs de Interfrigo: blanco de paneles, con el rotulo azul y el platano gigante que llevaban los del trafico de fruta."""
import os, sys, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_x7/fuente')); import abierto as ab; pl = ab.pl; co = pl.co
NUM = '21800824017'; DC = pl.digito(NUM); BLANCO = ('#dcd8ca', '#e4e0d4', '#ccc7b6'); PASO = .345; AZUL = (42, 108, 160)
def relieve(r, z): f = np.abs(r/PASO-np.round(r/PASO))*PASO; return -.012*np.clip(1-f/.012, 0, 1)*pl.Atlas.K*np.ones_like(z)
def interior(h, N=4096):
    """paneles lavables del interior, con roces a la altura de los pales"""
    n, s, f = co.ruido(h, N, 40, 60, 510), co.ruido(h, N, 4, 90, 511), co.ruido(h, N, 2, 2, 512); c = co.mix(np.broadcast_to(co.rgb('#c3c3bb'), (h, N, 3)), co.rgb('#aeada2'), np.clip(.35+.2*n+.1*f, 0, 1)); c = co.mix(c, co.rgb('#6f6a5e'), np.clip(.2*s-.12, 0, .5)); return c, .45+.05*n, .15*f
tex = pl.Atlas(1.08, 3.56, 280, entero=True, relieve=relieve, largo=12.9, iguales=True, zonas={'rejilla': (150, lambda h: pl.tablones(h, K=4096/12.9, ancho=.11)), 'chapa': (150, ('#8a5a40', '#9d7a64', '#74452f'))}, altos=(220, 200))
def platano(R):
    """la fruta de los costados: contorno negro, panza moteada y rabillo"""
    C = np.array([(1.72, 2.66), (3.1, 2.28), (5.15, 1.05), (5.35, 3.40)]); t = np.linspace(0, 1, 60)[:, None]; p = (1-t)**3*C[0]+3*t*(1-t)**2*C[1]+3*t*t*(1-t)*C[2]+t**3*C[3]; d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); t = t[:, 0]
    w = np.interp(t, [0, .03, .12, .35, .62, .80, .90, .96, 1], [.05, .13, .24, .33, .31, .20, .075, .055, .065]); g = lambda a, b: [tuple(q) for q in p+n*(a*w)[:, None]]+[tuple(q) for q in (p+n*(b*w)[:, None])[::-1]]; NE = (34, 32, 28)
    b = (w+.028)/w; R.poli(g(b, -b), NE); R.poli(g(1, -1), (193, 176, 82)); R.poli(g(-.30, -1), (163, 146, 58)); R.poli(g(-.26, -.32), (110, 98, 44)); R.poli([tuple(q) for q in (*(p+n*w[:, None])[-4:], *(p-n*w[:, None])[-4:][::-1])], NE); R.poli([tuple(q) for q in (*(p+n*w[:, None])[:3], *(p-n*w[:, None])[:3][::-1])], NE)
    G = np.random.default_rng(7)
    for i in np.linspace(4, 47, 40):
        for k in (-.48, -.70, -.88): i_ = int(i+G.uniform(-.6, .6)); c = p[i_]+n[i_]*w[i_]*(k+G.uniform(-.06, .06)); r = G.uniform(.013, .026); R.poli([(c[0]+r*1.2*np.cos(a), c[1]+r*np.sin(a)) for a in np.linspace(0, 2*np.pi, 9)[:-1]], NE)
def rotulos(T, R, sd):
    G, N_ = (150, 148, 140), (52, 52, 50)
    for k in range(-18, 19): x = k*PASO; R.poli([(x-.004, 1.0), (x+.004, 1.0), (x+.004, 3.6), (x-.004, 3.6)], G)
    platano(R); T(-6.02, 2.86, 'INTERFRIGO', .36, AZUL, 'Bold', .92); x, z = -2.02, 2.68
    for a in np.arange(4)*np.pi/2+np.pi/4:                                          # copo de nieve de cuatro brazos con sus puntas
        c, s = np.cos(a), np.sin(a); f = lambda u, v: (x+u*c-v*s, z+u*s+v*c); R.poli([f(0, -.018), f(.20, -.018), f(.20, .018), f(0, .018)], AZUL); [R.poli([f(u, 0), f(u+.075, k*.075), f(u+.035, k*.075), f(u-.035, 0)], AZUL) for k in (1, -1) for u in (.07, .13)]
    n = f'{NUM[:2]} {NUM[2:4]} {NUM[4:7]} {NUM[7]} {NUM[8:]}-{DC}'; T(-5.95, 2.18, n, .085, N_); T(-5.95, 2.05, 'INTERFRIGO', .07, N_); T(-5.95, 1.93, 'Ibbs', .085, N_); T(-5.95, 1.62, 'TARA 15 500 kg', .06, N_); T(-5.95, 1.53, '27,0 m²    10,5 m', .06, N_); T(-5.95, 1.44, '14,02 m', .06, N_)
    R(-4.30, -3.30, 1.98, 2.18, N_, 2)
    for i, fl in enumerate((('', 'A', 'B', 'C'), ('S', '16,5', '20,5', '24,5'))): [T(-4.27+.25*j, 2.165-.09*i, t, .055, N_) for j, t in enumerate(fl)]
    T(-3.05, 1.80, 'FRUTA FRESCA', .06, N_); T(-3.05, 1.70, 'HIELO  2 x 3,5 m³', .055, N_); T(5.55, 1.30, 'REV', .055, N_); R(5.55, 6.1, 1.13, 1.23, N_, 2)
def main(): tex.pintar(SAL, 'Ibbs', BLANCO, ('#4c382d', '#5b4335', '#38291f'), '#7d4a2c', rotulos, interior, fondo='#7a6a55', mugre=.05, dano=.17)
if __name__ == '__main__': main()
