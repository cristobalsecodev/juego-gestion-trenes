"""SBB Ae 6/6 de serie (11411 «Zug», verde con bigote cromado): datos, textura y piezas propias. Lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas del plano acotado de los SBB para las 11403-11425."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas
sin, cos, pi = math.sin, math.cos, math.pi
L, F, W, PIV, EMP, RR = 18.400, .62, 1.485, 8.70, 2.15, .630           # publicado: longitud, anchura, pivotes, paso entre ejes y ruedas
D, ZB, ZL, ZF, ZC = 1.10, .93, 1.385, 2.215, 3.42                       # fin del frente; bajo de la caja; reborde; filete cromado; arranque del techo
K = [(W, ZB), (W, ZC)]+m.arco([(W, ZC), (1.43, 3.55), (1.22, 3.66), (.62, 3.745), (0, 3.765)], .28, 4)[1:]
VERDE = '#1d4636'; PR = 2.145                                           # puerta: solo en el lado derecho junto a la cabina 1 (y en el izquierdo junto a la 2)
# ================= FRENTE =================
esc = lambda v: (lambda k: k*k*(3-2*k))(np.clip(v, 0, 1))
def fondo(x, z):
    a = np.abs(x); bajo = .05*a**2+.42*(1-np.sqrt(1-np.clip((a-.95)/.56, 0, .97)**2)); alto = .09+.15*np.clip(z-2.5, 0, None)+.26*(np.sqrt(np.minimum(a, 1.15)**2+.01)-.1)/1.05+1.05*np.clip(a-1.15, 0, None); return bajo+(alto-bajo)*esc((z-2.43)/.055)
LUNA = m.arco([(.65, 2.545), (.20, 2.55), (.20, 2.95), (.20, 3.345), (.65, 3.34), (1.115, 3.33), (1.125, 2.95), (1.125, 2.55), (.65, 2.545)], [0, .10, 0, .10, 0, .12, 0, .10, 0], 5)[:-1]
ESQ = m.arco([(1.30, 2.555), (1.185, 2.555), (1.185, 3.325), (1.30, 3.32), (1.43, 3.30), (1.435, 2.95), (1.435, 2.56), (1.30, 2.555)], [0, .06, .06, 0, .05, 0, .05, 0], 4)[:-1]
aa = lambda v, k=260: np.clip(v*k+.5, 0, 1)
def pinta_frente(X, D_, Z, A):
    c = np.broadcast_to(A.C['verde'], X.shape+(3,)).copy(); r = np.full(X.shape, .32, np.float32); H = np.zeros(X.shape, np.float32); k = aa(Z-(ZC+.015)); c = m.mix(c, A.C['techo'], k); return c, r+.1*k, H
FR = m.Frente(K, D, fondo, radio=((.05, .10), (.22, .36)), regiones=dict(luna=LUNA, esq=ESQ), pintura=pinta_frente, aristas=([(0, 2.43), (.5, 2.43), (1.0, 2.43), (1.30, 2.43)],), relieve=[([(.17, 2.395), (1.02, 2.395), (1.02, 1.70), (.17, 1.70)], True, 2)], paso=.09)
# ================= TEXTURA =================
B0 = [(D+F, ZB), (L-F-D, ZB)]
def lado(A, i):
    A.banda(ZC+.015, 9, '#a3a6a6', r=.42)
    for d in (3.95, 5.55, 6.85, 9.2, L-6.85, L-5.55, L-3.95): A.linea([(d, ZB), (d, 2.15)], 1, -.45)
    A.remaches((F+D, ZB+.03), (L-F-D, ZB+.03), .13, 1, .7)
    for a, c in LAM: A.chorro(a, c, 2.54, .9, .20)
    for a, c in VEN: A.chorro(a, c, 2.54, .5, .10)
    f = (lambda d: d) if i else (lambda d: L-d); A.linea([(f(PR-.33), ZB), (f(PR-.33), 1.60), (f(PR-.33), 3.36), (f(PR+.33), 3.36), (f(PR+.33), ZB)], 2, -.9)
    for e in (0, 1): f = (lambda d: L-d) if e else (lambda d: d); A.linea([(f(a), z) for a, z in ((1.80 if e == i else 1.35, 1.36), (1.80 if e == i else 1.35, 1.0))], 1, -.01)
def techo(A):
    for d in np.arange(1.9, L-1.5, 1.32): A.linea([(d, 0), (d, -1.9)], 2, -.8); A.remaches((d+.02, 0), (d+.02, -1.8), .07, 1, .7)
    A.chorro(2.2, 5.6, 0, 1.6, .28); A.chorro(L-5.6, L-2.2, 0, 1.6, .28); A.chorro(6.8, 11.6, 0, 1.6, .18)
CR = '#d9dcdc'
def escudo(im, Dr, e):
    """escudo del canton de Zug, blanco con una faja azul, y su nombre encima"""
    w, t = im.size; q = [(.06, .22), (.94, .22), (.94, .62), (.86, .78), (.70, .90), (.5, .99), (.30, .90), (.14, .78), (.06, .62)]; f = lambda k: [((.5+(x-.5)*k)*w, (.60+(y-.60)*k)*t) for x, y in q]; Dr.polygon(f(1.), fill=(214, 217, 217)); Dr.polygon(f(.90), fill=(240, 240, 236)); a = im.copy(); Dr.rectangle((0, t*.46, w, t*.68), fill=(48, 98, 172)); mk = h.Image.new('L', im.size, 0); h.ImageDraw.Draw(mk).polygon(f(.90), fill=255); a.paste(im, (0, 0), mk); im.paste(a); h.texto(im, w/2, t*.155, 'ZUG', t*.13, CR, b='Sans-Bold', an=1.05, centro=True)
def suizo(im, Dr, e):
    w, t = im.size; Dr.rectangle((w*.42, t*.22, w*.58, t*.78), fill=(238, 236, 230)); Dr.rectangle((w*.22, t*.42, w*.78, t*.58), fill=(238, 236, 230))
ROT = {'num': (.34, .15, '#16352a', 460, letrero('11411', CR, .74, .87)), 'numl': (.50, .19, 'verde', 420, letrero('11411', CR, .82, .91)), 'sbb': (1.62, .20, 'verde', 300, letrero('S     B     B', CR, .94, .97, an=1.2)), 'ffs': (1.62, .20, 'verde', 300, letrero('F     F     S', CR, .94, .97, an=1.2)), 'zug': (.46, .66, 'verde', 420, escudo), 'cruz': (.30, .30, '#c3201f', 420, suizo),
    'placa': (.38, .22, '#4a4f4c', 460, lineas(('SLM WINTERTHUR', 'BROWN BOVERI BADEN', 'OERLIKON  1956'), '#c8cac6', .62, 'Sans-Bold', ('#a9aca8', 2))), 'serie': (.24, .10, '#4a4f4c', 460, letrero('Ae 6/6', '#c8cac6', .7, .86)), 'pesos': (.44, .20, 'verde', 420, lineas(('R 135 t   P 120 t', 'V max 125   Gew 120 t', 'LüP 18,4 m   R3'), '#e0e2de', .64)), 'dep': (.34, .10, '#4a4f4c', 460, letrero('ERSTFELD', '#d8dad6', .66, .84, 'Sans-Bold', orla=('#a9aca8', 2))), 'rev': (.36, .08, 'verde', 420, letrero('R° Er 30.04.07', '#e0e2de', .74, .87, 'Sans-Regular'))}
LAM = [(3.0, 3.93), (5.75, 6.68), (11.72, 12.65), (14.47, 15.40)]; VEN = [(4.22, 5.44), (7.01, 8.22), (10.18, 11.39), (12.96, 14.18)]; ZV = (2.56, 3.285)
H = h.Hoja('T_SBB_Ae66', AQUI+'/salida', L, (.85, 3.50), dict(verde=(VERDE, .32, 0), techo=('#a3a6a6', .42, .2), panto=('#5b6063', .42, .4), bastidor=('#33363a', .7, .1), cofre=('#54595b', .6, .2), gris=('#8c8f8f', .5, .1), faldon=('#232525', .7, 0), interior=('#c3c6b4', .7, 0), lamav=('#1a3f31', .4, 0), reja_o=('#0f1a16', .8, 0), aislador=('#5b2f22', .25, 0), cromo=('#d6d9da', .16, .95), pasarela=('#3a3734', .8, .1), marcov=('#173a2c', .4, 0)), 'verde', lado, techo, frentes=dict(morro=(FR, 320)), rotulos=ROT, mugre=.6, mugre_techo=1.1, polvo='#524a3d')
m.preparar(H); lamina, marco, rr = m.lamina, m.marco, m.rr
# ================= CAJA =================
def lam(a, c): return lambda lv: Hueco(rr((a, ZV[0]), (c, ZV[1]), .09 if lv < 2 else 0, 3), 'nicho', 'marcov', .022, .008, .045, 'lamav' if lv == 2 else 'reja_o', 'lamav')
def paso(d, z0, z1): return lambda lv: Hueco(rr((d-.24, z0), (d+.24, z1), .02 if lv == 0 else 0, 2), 'nicho', None, .012, .004, .16, 'negro', 'negro')
HU = []
for i in (0, 1):
    f = (lambda d: L-d) if i == 0 else (lambda d: d); g = (lambda d: d) if i == 0 else (lambda d: L-d); HU.append([lam(a, c) for a, c in LAM]+[ventana(a, c, *ZV, .10, clase='ciega', marco='marcov', ancho=.026) for a, c in VEN]+[ventana(*sorted((g(1.77), g(2.36))), *ZV, .10, marco='marcov', ancho=.026), ventana(f(PR)-.225, f(PR)+.225, 2.56, 3.27, .08, marco='alu', ancho=.018), paso(f(PR), 1.10, 1.345), paso(f(PR), .955, 1.075)])
CAJA = m.Cuerpo(K, F+D, L-F-D, ZC+.08, None, HU, forros=((F+D, 2.60, 2.0, 3.42), (L-2.60, L-F-D, 2.0, 3.42)))
def delantal(o):
    """quitanieves gris bajo la traviesa: frente curvo y dos costados, el del lado de la puerta mas largo y con peldano"""
    P = o.P; y = o.Y; d1 = o.d1; bv = 0; A = [(0, .0), (.55, .015), (.95, .06), (1.20, .16), (1.36, .33), (1.42, .52)]; xs = [-a for a, _ in A[::-1]]+[a for a, _ in A[1:]]; ds = [q for _, q in A[::-1]]+[q for _, q in A[1:]]
    F_ = lambda k, z, dz, e: [V((x*k, y(F+q+dz+e), z if abs(x) < 1.0 else z+za*(abs(x)-1.0)/.42)) for x, q in zip(xs, ds)]; R = []
    for z, k, dz, za in ((ZB+.01, 1., .02, 0), (.58, 1., -.045, .0), (.14, .985, -.14, .16)): R.append(([V((x*k, y(F+q+dz), z+za*max(0, abs(x)-1.0)/.42)) for x, q in zip(xs, ds)]))
    for a, c in zip(R, R[1:]): [lamina(P, [c[i], c[i+1], a[i+1], a[i]], 'gris', (((a[i]+a[i+1])/2).x*.6, -1, -.1)) for i in range(len(a)-1)]; o.d2 and [lamina(P, [c[i]+V((0, .012, 0)), c[i+1]+V((0, .012, 0)), a[i+1]+V((0, .012, 0)), a[i]+V((0, .012, 0))], 'bastidor', (-((a[i]+a[i+1])/2).x*.6, 1, .1)) for i in range(len(a)-1)]
    for s in (1, -1):
        q = [(F+.52-.14, .30), (1.18, .30), (1.36, .46), (1.62, .585), (2.0, .66), (2.22, .78), (2.34, ZB+.01), (F+.54, ZB+.01), (F+.475, .58)] if s > 0 else [(F+.52-.14, .30), (1.18, .30), (1.36, .46), (1.62, .585), (1.95, .64), (2.05, .575), (2.62, .575), (2.80, .68), (3.05, .84), (3.22, ZB+.01), (F+.54, ZB+.01), (F+.475, .58)]; P.prism([(y(d), z) for d, z in q], 'x', *b.par(s*1.405, s*1.425), 'gris')
        if s < 0 and o.d2: P.box((-1.425, y(PR-.20), .60), (-1.445, y(PR+.24), .84), 'gris', .006); lamina(P, [(-1.447, y(PR-.17), .625), (-1.447, y(PR+.21), .625), (-1.447, y(PR+.19), .82), (-1.447, y(PR-.15), .82)], 'bastidor', (-1, 0, 0)); P.box((-1.38, y(PR-.17), .612), (-1.475, y(PR+.21), .628), 'inox', 0)
    if o.d2: P.box((-.155, y(F-.155), .19), (.155, y(F-.10), .78), 'hierro', .006); d1 and [P.bolt((sx*.125, y(F-.155), z), (0, -1, 0), .012, 'hierro') for sx in (1, -1) for z in np.linspace(.23, .74, 5)]
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; ma = dict(marco='marcov', ancho=.028, hondo=.012, alto=.008); m.pon_frente(o, FR, dict(luna=ma, esq=ma), 'morro', F, 1.9); m.cabina(o, F+.55, 2.50, 1.62, w=1.40, zc=3.40, dt=.35, kt=.86); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, F-o.E1, 0)); lat = lambda s: [s*1.43, s*1.455]+[(s, a) for a in (.46, .52, .58, .65, .74, .86, D)]; xs = lat(-1)[::-1]+[-1.40, -1.30, -1.18, -1.05, -.8, -.5, -.2, .2, .5, .8, 1.05, 1.18, 1.30, 1.40]+lat(1)
    # ---- repisas y filetes
    p.cinta(o, FR, F, xs, 2.415, 2.440, .055, 'verde'); p.cinta(o, FR, F, xs, ZL-.012, ZL+.012, .040, 'verde')
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s); P.box(S(F+D-.002, 2.417, -.01), S(F+D+.35 if s > 0 else F+D+.02, 2.438, .045), 'verde', 0); P.box(S(F+D-.002, ZL-.011, -.01), S(F+D+.30 if s > 0 else F+D+.03, ZL+.011, .035), 'verde', 0)
        t = [s*a for a in (.26, .5, .8, 1.05, 1.18, 1.30, 1.40)]+lat(s); p.cinta(o, FR, F, t, ZF-.047, ZF+.047, .010, 'cromo')
        p.cinta(o, FR, F, [s*a for a in (.26, .5, .78, .94, 1.06)], lambda x: 2.025+(.085 if abs(x) > 1.0 else .045 if abs(x) > .9 else 0), 2.112, .010, 'cromo'); p.cinta(o, FR, F, [s*a for a in (.22, .4, .55, .68)], lambda x: 1.905+(.085 if abs(x) > .65 else .05 if abs(x) > .5 else 0), 1.992, .010, 'cromo')
        p.faro(o, en(s*.90, 1.585, -.01), FR.nor(s*.35, 1.585), .092, .055, 'alu', 'verde'); d2 and p.limpia(o, FR, F, (s*.60, 3.405), (s*.80, 2.99), .55, s*-28, col='inox', e=.03)
        if d1: [P.bolt(en(s*a, z, .002), FR.nor(s*a, z), .010, 'verde') for a in (.20, .47, .74, .99) for z in (2.37, 1.725)]
    p.faro(o, en(0, 3.13, -.01), (0, -1, .10), .098, .10, 'alu', 'verde'); p.placa(o, 'num', en(0, 2.655, .004), (1, 0, 0), (0, .15, 1), (0, -1, .15), .014, 'cromo', .006)
    if d2: P.box(en(.0, 2.875)-V((.04, .05, .04)), en(0, 2.875)+V((.04, .02, .04)), 'blanco_p', .01); P.cyl(en(0, 2.86, .03), en(0, 2.86, .06), .02, 8, 'rojo_p')
    e = lambda k, q: [(x*k, 2.035+z*k) for x, z in ((-.25, .20), (-.13, .275), (0, .29), (.13, .275), (.25, .20), (.235, -.06), (.15, -.22), (0, -.305), (-.15, -.22), (-.235, -.06))]; yb = en(0, 2.03).y; P.prism(e(1, 0), 'y', yb-.030, yb+.03, 'cromo', .008 if d1 else 0); P.prism(e(.80, 0), 'y', yb-.036, yb-.01, 'rojo_p'); p.rotulo(P, 'cruz', V((0, yb-(.0375 if d2 else .046), 2.03)), (1, 0, 0), (0, 0, 1), (0, -1, 0)) if d2 else None
    # ---- traviesa, topes de plato, enganche y mangas
    for s in (1, -1):
        p.tope(P, s*.875, y(F+.02), y(0), 1.05, .225, 'negro', ancho=.32, plato='cofre')
        for x, g in ((.30, 'rojo_p'), (.52, 'rojo_p')) if d2 else (): p.manga(P, s*x, y(F-.02), .86, .40, lado=s, grifo=g)
    P.box((-1.30, y(F-.03), .82), (1.30, y(F+.10), .955), 'verde', .01 if d1 else 0); p.husillo(P, y(F-.02), 1.05); delantal(o)
    if d2:                                                               # repisa del guardafrenos, asidero y tapa del arenero
        P.box((.35, y(F-.16), ZL+.005), (1.15, y(F+.05), ZL+.045), 'gris', .006); p.asa(P, en(1.17, 1.44), en(1.17, 2.0), FR.nor(1.0, 1.7), .07, .013, 'negro')
        for s in (1, -1): S = p.S_(o, s); a = 1.42 if s > 0 else 1.66; P.box(S(a-.13, 1.02, -.004), S(a+.13, 1.345, .016), 'verde', .004); P.box(S(a-.02, 1.20, .016), S(a+.02, 1.28, .026), 'negro', 0)
    # ---- lado de la puerta
    S = p.S_(o, -1); X = (-1, 0, 0); p.puerta(o, -1, PR, .60, 1.46, 3.345, None, (.225, 2.56, 3.27), .05, 'marcov', True, umbral=None, sentido=-1)
    if d2:
        for k in (-.365, .365): p.asa(P, S(PR+k, 1.03), S(PR+k, 2.86), X, .05, .0145, 'inox')
        for z in (1.105, .958): P.box(S(PR-.235, z-.004, -.14), S(PR+.235, z+.014, .022), 'inox', 0)
        P.box(S(PR-.29, 1.52, -.002), S(PR+.29, 1.535, .012), 'alu', 0); p.r_lado(o, -1, 'dep', PR+.60, 1.04); p.r_lado(o, -1, 'rev', PR+.95, 1.50)
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s); g = (lambda d: d) if s > 0 else (lambda d: L-d); u0, u1 = sorted((g(F+D), g(L-PR-.42))); P.box(S(u0, ZF-.047, -.004), S(u1, ZF+.047, .010), 'cromo', 0); u0, u1 = sorted((g(L-PR+.385), g(L-F-D))); P.box(S(u0, ZF-.047, -.004), S(u1, ZF+.047, .010), 'cromo', 0); P.box(S(g(L-PR)-.29, ZF-.047, -.004), S(g(L-PR)+.29, ZF+.047, .010), 'cromo', 0)
        for a, c in LAM: p.lamas(o, s, a+.012, c-.012, ZV[0]+.014, ZV[1]-.014, 14, 'lamav', hondo=.040, vuelo=.032, ancho=.5) if d2 else None
        if d2: a, c = sorted((g(1.77), g(2.36))); P.box(S((a+c)/2-.014, ZV[0], -.006), S((a+c)/2+.014, ZV[1], .006), 'marcov', 0); p.canalon(o, s, F+D-.05, L-F-D+.05, ZC+.012, col='verde', a=.020, h=.030)
        p.r_lado(o, s, 'sbb', g(4.80), 1.71); p.r_lado(o, s, 'ffs', g(L-4.92), 1.71); p.r_lado(o, s, 'numl', L/2, 1.815); p.r_lado(o, s, 'zug', L/2, 2.88)
        if d2: p.placa(o, 'placa', S(L/2, 1.46), (0, s, 0), (0, 0, 1), X, .006, 'alu', .008); p.placa(o, 'serie', S(L/2, 1.12), (0, s, 0), (0, 0, 1), X, .006, 'alu', .006); p.r_lado(o, s, 'pesos', g(3.20), 1.33)
        # ---- pasarela de tablas a lo largo del techo, sobre soportes
        P.box((s*1.24, Y(2.45), 3.755), (s*.93, Y(L-2.45), 3.785), 'pasarela', 0); d2 and [P.prism([(.95, 3.66), (1.20, 3.62), (1.22, 3.755), (.95, 3.755)], 'y', Y(q)-.012, Y(q)+.012, 'techo') if s > 0 else P.prism([(-.95, 3.66), (-1.20, 3.62), (-1.22, 3.755), (-.95, 3.755)], 'y', Y(q)-.012, Y(q)+.012, 'techo') for q in np.arange(2.6, L-2.5, .88 if d1 else 2.64)]
    # ---- cofre central y tirantes bajo la caja
    P.box((-1.25, Y(F+D+1.2), .84), (1.25, Y(L-F-D-1.2), .95), 'bastidor', 0)
    for s in (1, -1): P.prism([(s*.5, .40), (s*1.18, .36), (s*1.36, .94), (s*.5, .94)], 'y', Y(8.55), Y(9.75), 'cofre', .015 if d1 else 0)
    P.box((-.95, Y(8.15), .36), (.95, Y(10.25), .92), 'bastidor', .02 if d1 else 0)
    if d2:
        P.cyl((-.55, Y(9.2), .14), (.55, Y(9.2), .14), .06, 10, 'hierro')
        for s in (1, -1): p.deposito(P, (s*1.05, Y(10.35), .68), (s*1.05, Y(11.0), .68), .17, 'cofre', bandas=1); [P.bolt((s*1.30, Y(q), .80), (s, 0, -.2), .016, 'hierro') for q in (8.7, 9.15, 9.6)] if d1 else None
def equipo_techo(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2; zt = 3.75
    for a in (6.78, 10.95): P.box((-.62, Y(a), zt+.05), (.62, Y(a+.68), 4.16), 'gris', .05 if d1 else 0)
    if not d2: return
    for a in (6.78, 10.95):
        for q in (.10, .58): [P.box((x-.03, Y(a+q)-.03, zt-.02), (x+.03, Y(a+q)+.03, zt+.07), 'bastidor', 0) for x in (-.5, .5)]
        d1 and [P.box((-.625, Y(a+.05)+k*.074, 3.86), (.625, Y(a+.05)+k*.074+.03, 4.08), 'bastidor', 0) for k in range(8)]
    p.disyuntor(P, .30, Y(8.15), zt-.01, 'cofre', 'cobre'); p.barra_techo(P, [(-.55, Y(q)) for q in (5.60, 6.60, 8.0, 9.40, 10.6, 11.9, L-5.60)], zt-.03, .30, 'cobre', .015, .065); p.aislador(P, .30, Y(9.40), zt, .52, .10, 6)
    for q in (9.85, 10.25): p.aislador(P, .30, Y(q), zt, .34, .085, 4)
    P.cyl((.30, Y(9.80), 4.12), (.30, Y(10.30), 4.12), .06, 12, 'cofre', bev=.01 if d1 else 0); p.cable(P, [(.30, Y(8.55), 4.20), (.30, Y(9.0), 4.42), (.30, Y(9.40), 4.27)], .014); p.cable(P, [(.30, Y(9.40), 4.27), (-.1, Y(9.40), 4.28), (-.55, Y(9.40), 4.03)], .014)
    for e, q in ((1, 5.60), (-1, L-5.60)): p.aislador(P, .25, Y(q), zt-.02, .30, .075, 3); p.cable(P, [(-.55, Y(q), 4.03), (.25, Y(q), 4.05), (.42, Y(q-e*.55), 4.12)], .013); p.bocina(P, .62, Y(q-e*3.55), 3.70, .34, .07, -e, 'gris', .08)
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo_techo(o)
# ================= BOGIE =================
def bogie(P):
    d1, d2 = P.lv == 0, P.lv < 2; r = RR; bv = .010 if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); par = b.par; b.larguero(P, s, [(-2.75, .60), (-2.75, .80), (-2.2, .90), (2.2, .90), (2.75, .80), (2.75, .60), (2.45, .50), (1.75, .50), (1.55, .44), (.55, .44), (.35, .52), (-.35, .52), (-.55, .44), (-1.55, .44), (-1.75, .50), (-2.45, .50)], .97, 1.06, 'bastidor', .012)
        for y in (-EMP, 0, EMP): b.caja_grasa(P, s, y, r, 1.05, .22, .165, 'bastidor', ancho=.18)
        # ---- ballesta central con su cuna de chapa gris y los colgadores de las puntas
        b.ballesta(P, s, 0, .60, 1.95, 9, .019, 1.24, .12, .10, 'muelle', True, False); P.prism([(-.33, .90), (.33, .90), (.36, .50), (.24, .50), (.20, .55), (-.20, .55), (-.24, .50), (-.36, .50)], 'x', *par(s*1.32, s*1.345), 'gris'); P.box((s*1.06, -.33, .84), (s*1.345, .33, .90), 'gris', bv)
        for e in (1, -1):
            P.prism([(e*.80, .80), (e*1.12, .76), (e*1.16, .52), (e*1.07, .52), (e*1.05, .66), (e*.80, .70)], 'x', *par(s*1.20, s*1.34), 'gris', bv)
            if d2: P.box((s*1.30, e*1.06-.045, .50), (s*1.36, e*1.06+.045, .74), 'gris', bv); P.viga((s*1.37, e*.44, .46), (s*1.40, e*.44, 1.00), .045, .016, X, 'gris', 0); P.prism([(e*1.35, .92), (e*1.75, .92), (e*1.68, .72), (e*1.42, .72)], 'x', *par(s*1.08, s*1.30), 'gris', bv); b.amortiguador(P, (s*1.20, e*.62, .84), (s*1.20, e*1.28, .84), .045, 'cofre'); d1 and [P.cyl((s*1.21, e*q, .84), (s*1.28, e*q, .84), .035, 8, 'amarillo_p') for q in (.62, 1.22)]
            b.arenero(P, s, e*2.78, e*3.12, .55, .86, 1.0, 1.25, 'cofre', e*2.80) if d2 and e > 0 else None
        if d2: b.tuberia(P, [(s*1.18, EMP-.12, r+.14), (s*1.34, EMP-.32, r-.05), (s*1.32, EMP-.55, r-.12), (s*1.12, EMP-.75, r+.15)], .015); b.cilindro_freno(P, (s*1.14, 1.42, .60), (s*1.14, 1.70, .60), .09, 'cofre', .1)
    b.traviesas(P, (-2.68, -1.07, 1.07, 2.68), .58, .84, 1.0, .08); P.cyl((0, 0, .5), (0, 0, .92), .24, 18, 'hierro'); b.zapatas(P, (-EMP, 0, EMP), r); b.motores(P, (-EMP, 0, EMP), r, (1, 1, -1), .34)
PANT = pt.Rombo(ab=.46, l1=1.36, l2=1.62, za=.42, w0=.52, w1=.62, w2=.34, col='panto', base=.95, ais=.22, plegado=3, rais=.085, tubo=1.1)
E = (-EMP, 0, EMP); EJ = b.eje_radios(RR, 10, .075, .19); BO = [NS(fn=bogie, y=-PIV/2, ejes=E, r=RR, giro=False, eje=EJ), NS(fn=bogie, y=PIV/2, ejes=E, r=RR, giro=True, eje=EJ)]
U = m.Maquina('SBB_Ae66', 'modelos/locomotoras/sbb_ae66', AQUI+'/salida', H, L, W, 3.765, BO, dibuja, pantos=[NS(tipo=PANT, d=3.80, z=3.74, giro=False, alzado=False), NS(tipo=PANT, d=L-3.80, z=3.74, giro=True, alzado=True)], ze=1.05)
DATOS = dict(id='sbb_ae66', nombre='SBB Ae 6/6', tipo='electrica', potencia_kw=4300, esfuerzo_arranque_kn=392, velocidad_max_kmh=125, masa_t=120, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=1500000, alquiler_mensual=23000, mantenimiento_km=2.7, notas='Locomotora suiza del San Gotardo, 120 unidades entre 1952 y 1966, contando las dos primeras de prueba; el modelo es la 11411 «Zug», de las 25 con bigote cromado y escudo de cantón. Publicado: 18,40 m, 120 t, 4 300 kW, 392 kN, ruedas de 1 260 mm y 125 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/sbb_ae66', DATOS, VISTAS, 150)
