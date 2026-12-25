"""FS E.424 N «navetta» (E.424.243, gris con flechas rojas y filete naranja): datos, textura y piezas propias. Lo demas lo hace el molde de locomotoras (../../comun).
Uso: python modelo.py [textura] [ficha] [modelo [LODn...]] [verificar] [render [rapido] [vista...]]   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y. Distancias d desde el plano de topes delantero. Medidas tomadas de fotos de los dos costados, ajustando la camara con las cotas publicadas."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI+'/../../comun')
import maquina as m, hoja as h, piezas as p, bogies as b, pantografos as pt, italianas as it; from maquina import NS, V, Hueco, ventana; from hoja import letrero, lineas; from italianas import F, W, D, ZB, ZL, ZC, K, EMP, RR, aa, fondo
sin, cos, pi = math.sin, math.cos, math.pi
L, PIV = 15.500, 7.35                                                   # publicado: longitud y pivotes; lo demas, en italianas.py
GRIS, ROJO, NAR = '#bcc6cc', '#c8261f', '#e4621f'; PR = 2.10            # puerta: solo en el lado derecho junto a la cabina 1 (y en el izquierdo junto a la 2)
# ================= FRENTE =================
rgb = lambda c: np.array(h.rgb(c), np.float32)
def pinta_frente(X, D_, Z, A):
    c = np.broadcast_to(A.C['gris'], X.shape+(3,)).copy(); r = np.full(X.shape, .36, np.float32); a = np.abs(X); fin = aa(.86+(Z-1.85)*.20-a)*aa(1.2-D_)
    c = m.mix(c, rgb(ROJO), aa(Z-1.995)*aa(2.335-Z)*fin); c = m.mix(c, rgb(NAR), aa(Z-1.865)*aa(1.955-Z)*fin); d = D_+F; lado = aa(a-1.42)
    c = m.mix(c, rgb(ROJO), lado*aa(d-np.where(Z > 1.88, 1.17+(Z-1.88)*.61, 1.17+(1.88-Z)*.68))*aa(Z-1.62)*aa(3.40-Z)); c = m.mix(c, rgb(NAR), lado*aa(d-(1.17+(1.88-Z)*.68))*aa(Z-1.445)*aa(1.60-Z)); k = aa(Z-(ZC+.015)); c = m.mix(c, A.C['techo'], k); return c, r+.1*k, None
FR = it.frente(pinta_frente)
# ================= TEXTURA =================
B0 = [(D+F, ZB), (2.42, ZB), (3.05, 1.05)]; BORDE = B0+[(L-d, z) for d, z in B0[::-1]]
VEN = [3.29, 5.78, 9.72, 12.21]; ZV = (2.92, 3.355)                     # ventanas del pasillo; en el centro, una mas o la rejilla
def lado(A, i):
    A.banda(ZC+.012, 9, '#aeb3b6', r=.42)
    for e in (0, 1):                                                     # flechas rojas con el filete naranja, las dos iguales
        f = (lambda d: L-d) if e else (lambda d: d); g = lambda *q: [(f(d), z) for d, z in q]
        A.poli(g((1.17+.68*.26, 1.62), (1.17, 1.88), (1.17+1.52*.61, 3.40), (3.60, 3.40), (2.66, 1.62)), ROJO); A.poli(g((1.17+.68*.28, 1.60), (1.17+.68*.435, 1.445), (3.2, 1.445), (3.2, 1.60)), NAR)
        A.linea(g((2.60, 1.40), (2.60, 3.40)), 2, -.7); A.linea(g((2.60, 1.40), (4.5, 1.40)), 1, -.5)
    A.rect(2.6, L-2.6, 3.345, ZC-.01, ROJO); A.rect(2.6, L-2.6, 1.62, 1.752, ROJO); A.rect(2.6, L-2.6, 1.445, 1.60, NAR); A.linea([(2.6, 1.40), (L-2.6, 1.40)], 2, -.7)
    P_ = lambda a, c, z0, z1, px=2, v=-.9: A.linea([(a, z0), (c, z0), (c, z1), (a, z1)], px, v, True)
    if i == 0: P_(7.13, 8.37, 1.50, 2.90); [A.remaches((a, 1.55), (a, 2.85), .16, 1, .8) for a in (7.17, 8.33)]
    else:
        for a, c in ((3.95, 4.98), (7.16, 8.24), (10.62, 11.62)): P_(a, c, 1.78 if a != 7.16 else 1.52, 2.44); A.remaches((a+.04, 2.40), (c-.04, 2.40), .2, 2, .9)
        for a, c in ((5.18, 6.34), (9.16, 10.32)): P_(a, c, 1.96, 2.62, 1, -.6); [A.linea([(q, 1.42), (q, 3.36)], 2, -.7) for q in (a, c)]; [A.remaches((q+e, 1.98), (q+e, 3.3), .11, 1, .8) for q, e in ((a, .035), (c, -.035))]; A.remaches((a, 1.99), (c, 1.99), .09, 1, .8)
        for a in REJ_: A.chorro(a[0], a[1], 1.44, .4, .25)
    e = i; f = (lambda d: d) if i else (lambda d: L-d); A.linea([(f(PR-.33), ZB), (f(PR-.33), 1.69), (f(PR-.33), 3.40), (f(PR+.34), 3.40), (f(PR+.34), ZB)], 2, -.8)
    for q in VEN: A.chorro(q-.45, q+.45, 2.91, .5, .10)
REJ_ = [(5.21, 6.31), (9.19, 10.29)]
def techo(A):
    for d in np.arange(2.62, L-2.5, .93): A.linea([(d, 0), (d, -1.9)], 2, -.7); A.remaches((d+.02, 0), (d+.02, -1.8), .07, 1, .7)
    for d in (3.1, L-3.1): A.chorro(d-1.9, d+1.9, 0, 1.6, .30)
CL = '#e6e6e0'
def fs(im, Dr, e):
    """logotipo FS de los anos ochenta: letras azules cursivas dentro de un marco inclinado"""
    w, t = im.size; q = lambda k: [(w*(.5+(x-.5)*k+(.5-y)*.20), t*(.5+(y-.5)*k)) for x, y in ((.24, .06), (.86, .06), (.86, .80), (.76, .94), (.14, .94), (.14, .20))]; AZ = (27, 33, 66); R_ = im.getpixel((2, 2)); Dr.polygon(q(1.), fill=AZ); Dr.polygon(q(.90), fill=R_); g = lambda L_: Dr.polygon([(w*(x+(.5-y)*.20), t*y) for x, y in L_], fill=AZ)
    g([(.20, .84), (.20, .20), (.27, .14), (.50, .14), (.50, .30), (.36, .30), (.36, .42), (.48, .42), (.48, .57), (.36, .57), (.36, .84)]); g([(.52, .84), (.52, .69), (.65, .69), (.65, .56), (.56, .56), (.52, .50), (.52, .20), (.58, .14), (.81, .14), (.81, .30), (.68, .30), (.68, .42), (.77, .42), (.81, .48), (.81, .78), (.75, .84)])
def franjas(im, Dr, e):
    """rejilla quitapiedras: franjas negras y amarillas"""
    w, t = im.size; n = 5; [Dr.polygon([(w*(k/n)+t*.62, 0), (w*((k+.5)/n)+t*.62, 0), (w*((k+.5)/n)-t*.38, t), (w*(k/n)-t*.38, t)], fill=(224, 158, 28)) for k in range(-1, n+1)]
ROT = {'num': (.92, .165, 'rojo_t', 420, letrero('424    243', CL, .82, .90, an=.72)), 'e': (.05, .075, 'rojo_t', 420, letrero('E', CL, .8, .9)), 'fs': (.40, .32, ROJO, 420, fs), 'quita': (2.20, .66, '#1c1d1e', 200, franjas), 'placa': (.34, .24, ROJO, 460, lineas(('ANSALDO', 'E 424  243', 'GENOVA 1950'), '#3a1210', .62, 'Sans-Bold', ('#5a1a16', 3))), 'rap': (.24, .10, 'gris', 420, letrero('19/65', '#e8eaea', .8, .9, 'Sans-Bold', an=.8)), 'a': (.07, .13, ROJO, 460, letrero('A', '#ececea', .9, .95)), 'pesos': (.34, .16, 'gris', 460, lineas(('72 t', 'FRENO 60 t', 'VEL. 120'), '#f4f5f5', .7, 'Sans-Bold')), 'rev': (.42, .11, 'gris', 460, lineas(('REV. 14-10-95', 'O.G.R. FOLIGNO'), '#eef0f0', .7))}
H = h.Hoja('T_FS_E424', AQUI+'/salida', L, (.40, 3.50), dict(gris=(GRIS, .36, 0), techo=('#aeb3b6', .42, .25), panto=('#9c3b2a', .5, .2), bastidor=('#191a1b', .42, .1), cofre=('#202223', .42, .1), bajos=('#1b1c1d', .5, .1), faldon=('#171818', .7, 0), interior=('#7d8069', .7, 0), rojo_t=('#6e1512', .4, 0), rojo_c=(ROJO, .36, 0), reja_o=('#0c0d0e', .8, 0), aislador=('#cfc9b8', .25, 0), lamag=('#9ea7ac', .4, .2), oscuro=('#26292b', .5, .2), goma=('#1d1d1e', .7, 0), muelle=('#2a2c2e', .45, .4)), 'gris', lado, techo, frentes=dict(morro=(FR, 320)), rotulos=ROT, mugre=.45, mugre_techo=1.0, polvo='#4d4438')
m.preparar(H); lamina, marco, rr = m.lamina, m.marco, m.rr
# ================= CAJA =================
def nicho(a, c, z0, z1, r=.03, col='negro', hondo=.05, borde=None, marco_='gris', ancho=.012): return lambda lv: Hueco(rr((a, z0), (c, z1), r if lv < 2 else 0, 2), 'nicho', marco_, ancho, .005, hondo, col, borde or col)
def ran(d): return nicho(d-.05, d+.05, 2.235, 2.675, .05, 'negro', .06)
HU = []
for i in (0, 1):
    f = (lambda d: L-d) if i == 0 else (lambda d: d); g = (lambda d: d) if i == 0 else (lambda d: L-d); w = [ventana(q-.47, q+.47, *ZV, .05, clase='ciega', marco='goma', ancho=.024) for q in VEN+([7.75] if i else [])]
    w += [ventana(*sorted((g(1.71), g(2.27))), 2.76, 3.36, .06, marco='goma', ancho=.022), ventana(f(PR)-.235, f(PR)+.235, 2.79, 3.345, .04, marco='gris', ancho=.018), nicho(f(PR)-.19, f(PR)+.19, 1.44, 1.60, .05), nicho(f(PR)-.19, f(PR)+.19, 1.08, 1.25, .05)]
    HU.append(w+([nicho(7.27, 8.23, 2.93, 3.35, 0, 'reja_o', .045)]+[ran(q) for q in (9.94, 11.03, 12.21)] if i == 0 else [nicho(a, c, 1.455, 1.70, 0, 'reja_o', .045) for a, c in REJ_]))
CAJA = m.Cuerpo(K, F+D, L-F-D, ZC+.06, BORDE, HU, forros=((F+D, 2.60, 1.9, 3.42), (L-2.60, L-F-D, 1.9, 3.42)))
def extremo(o, i):
    P = o.P; d1, d2 = o.d1, o.d2; y = o.Y; ma = dict(marco='goma', ancho=.024, hondo=.006, alto=.004); m.pon_frente(o, FR, dict(luna=ma, cent=ma), 'morro', F, 1.95); m.cabina(o, F+.70, 2.56, 1.70, w=1.37, zc=3.42, dt=.30, kt=.84); en = lambda x, z, k=0.: FR.en(x, z, k)+V((0, F-o.E1, 0))
    p.r_frente(o, FR, 'fs', 0, 2.165, F, .004, (2, 2))
    for s in (1, -1):
        p.baranda(o, FR, F, (s*.44, s*1.32), 2.555, .06, .013, 'gris'); d2 and p.limpia(o, FR, F, (s*1.16, 2.70), (s*.84, 2.755), .52, s*88, e=.03)
        for x, r, e in ((.90, .135, -.36), (.62, .115, -.24)):          # faro blanco y piloto rojo, en cilindros largos
            c = V((s*x, y(F+fondo(x, 1.57))+e+(.10 if x > .8 else .06), 1.565)); P.cyl(c+V((0, -.005, 0)), c+V((0, .40, 0)), r*1.06, 20 if d1 else 10, 'gris', bev=.01 if d1 else 0); p.faro(o, c, (0, -1, 0), r*.86, 0, 'gris' if x > .8 else 'negro', None, '$faro' if x > .8 else 'optroja')
        d1 and [P.cyl(en(s*x, z, 0), en(s*x, z, .05), .012, 7, 'negro') for x, z in ((.385, 3.44), (1.09, 3.44), (.36, 2.62), (1.17, 2.62))]
        # ---- pasamanos de las esquinas y escalera
        x = s*1.21; P.tube([(x, y(.60), ZL-.12), (x, y(.60), 2.02), (x, y(.84), 2.02), (x, y(.84), 1.26)], .017, 8 if d1 else 4, 'gris', bend=.09, seg=4 if d1 else 1) if d2 else None
        if d2: S = p.S_(o, s); q = 1.02; p.asa(P, V((s*1.40, y(q), 1.24)), V((s*1.40, y(q), 2.02)), (s, -.35, 0), .10, .016, 'gris')
        it.escala(o, s, .74, 1.16, 1.335, (.40, .77), 1.0)
        if d2: P.box((s*1.24, y(.74), 1.075), (s*1.46, y(1.16), 1.105), 'oscuro', 0); P.box((s*1.24, y(.76), .96), (s*1.31, y(1.14), 1.075), 'negro', 0)
        p.tope(P, s*.925, y(F-.03), y(0), 1.05, .235, 'negro')
        if d2:
            for x, g, z in ((.36, 'amarillo_p', .92), (.56, 'rojo_p', .86)): p.manga(P, s*x, y(F-.04), z, .42, lado=s, grifo=g)
            P.tube([(s*1.16, y(F-.12), 1.62), (s*1.16, y(F-.12), 1.18), (s*1.18, y(F-.15), .75), (s*1.10, y(F-.17), .34), (s*.96, y(F-.17), .32), (s*.90, y(F-.12), .62), (s*.93, y(F), .80)], .028, 8 if d1 else 5, 'goma', bend=.12); P.cyl((s*1.16, y(F-.12), 1.32), (s*1.16, y(F-.12), 1.60), .055, 12, 'gris', bev=.008 if d1 else 0); P.box((s*1.16-.045, y(F-.10), 1.36), (s*1.16+.045, y(F), 1.44), 'gris', 0)
        S = p.S_(o, s); d2 and p.canalon(o, s, F+D+.0, 2.62, 3.545, col='techo', a=-.02, h=.02)
    # ---- piloto pequeno de la derecha, traviesa roja, enganche y quitapiedras
    c = V((-.40, y(F-.10), 1.56)); P.cyl(c, c+V((0, .22, 0)), .085, 14 if d1 else 8, 'gris'); p.faro(o, c, (0, -1, 0), .07, .0, 'negro', None, 'vidrio')
    P.box((-1.215, y(F-.035), .60), (1.215, y(F+.06), ZL-.015), 'rojo_t', 0); P.box((-1.25, y(F-.05), ZL-.018), (1.25, y(F+.12), ZL+.006), 'gris', 0); p.rotulo(P, 'num', V((.02, y(F-.035)-(.003 if d2 else .01), 1.215)), (1, 0, 0), (0, 0, 1), (0, -1, 0)); d2 and p.rotulo(P, 'e', V((-.49, y(F-.035)-.003, 1.17)), (1, 0, 0), (0, 0, 1), (0, -1, 0)); p.husillo(P, y(F-.04), 1.05)
    a, c_ = V((0, y(F-.02), .80)), V((0, y(F-.20), .13)); n = V((0, -1, -.27)).normalized(); t = V((0, (c_-a).y, (c_-a).z)); g = [(-1.20, 0), (1.20, 0), (1.20, .86), (1.05, 1), (-1.05, 1), (-1.20, .86)]; q = lambda k: [a+t*v+V((x, 0, 0))+n*k for x, v in g]; P.loft([q(-.02), q(0)], 'oscuro'); R = m.tex.rect('quita'); lamina(P, [a+t*v+V((x*.985, 0, 0))+n*(.003 if d2 else .009) for x, v in ((-1.2, .0), (1.2, .0), (1.2, .86), (1.06, .99), (-1.06, .99), (-1.2, .86))], '#uv', n, [m.tex.uv_rect(R, x, 1-v) for x, v in ((0, 0), (1, 0), (1, .86), (.94, .99), (.06, .99), (0, .86))])
    if d2: P.box((-1.15, y(F+.02), .55), (1.15, y(F+.30), .85), 'bastidor', 0); P.cyl((.55, y(F-.30), .62), (.55, y(F-.02), .62), .10, 14, 'gris', bev=.02 if d1 else 0)
    # ---- lado de la puerta
    S = p.S_(o, -1); p.puerta(o, -1, PR, .60, 1.70, 3.395, None, (.235, 2.79, 3.345), .04, 'negro', True, umbral='gris', sentido=1); it.escala(o, -1, PR-.29, PR+.29, 1.50, (.44, .74), .90)
    if d2:
        for k in (-.37, .37): p.asa(P, S(PR+k, 1.02), S(PR+k, 2.90), (-1, 0, 0), .06, .0155, 'gris')
        for z in (1.44, 1.08): P.box(S(PR-.18, z-.012, -.05), S(PR+.18, z+.016, .075), 'oscuro', 0)
    p.r_lado(o, 1, 'a', 2.70, 2.02) if i == 0 and d2 else None
def costados(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    for s in (1, -1):
        X = (s, 0, 0); S = p.S_(o, s); g = (lambda d: d) if s > 0 else (lambda d: L-d); p.canalon(o, s, 2.62, L-2.62, ZC-.006, col='techo', a=.018, h=.016) if d2 else None
        p.r_lado(o, s, 'pesos', g(12.6), 1.30); p.r_lado(o, s, 'rev', g(3.4), 1.24); p.placa(o, 'placa', S(g(4.31), 2.92), (0, s, 0), (0, 0, 1), X, .008, 'rojo_c', .006); p.r_lado(o, s, 'rap', g(4.31), 2.71)
        if d2:
            for q in (4.02, L-4.13): P.prism([(Y(q), 3.02), (Y(q)+.11, 3.13), (Y(q), 3.26)], 'x', *b.par(s*(W+.001), s*(W+.03)), 'gris', 0); d1 and P.cyl(S(q+.02, 2.93, .015), S(q+.02, 3.05, .015), .008, 6, 'oscuro')
        if s > 0:
            p.lamas(o, s, 7.28, 8.22, 2.94, 3.34, 13, 'lamag', hondo=.043, vuelo=.045, ancho=.42)
            for q in (3.53, 4.65, 5.75):                                  # tapas abombadas de las tomas de aire
                if d2: R = [[V((s*(W-.002+k*.065*cos(a)), Y(q)+k*.058*sin(a), z)) for a in np.linspace(-pi/2, pi/2, 7 if d1 else 4)] for z, k in ((2.225, .35), (2.245, .8), (2.28, 1), (2.62, 1), (2.655, .8), (2.675, .35))]; P.loft(R, 'gris'); P.box(S(q-.17, 2.205, -.002), S(q+.04, 2.225, .03), 'gris', 0)
                else: P.box(S(q-.05, 2.23, 0), S(q+.05, 2.67, .055), 'gris', 0)
            for q in (9.94, 11.03, 12.21): d2 and P.box(S(q-.04, 2.205, -.002), S(q+.17, 2.225, .03), 'gris', 0)
        else:
            for a, c in REJ_: p.lamas(o, s, a+.01, c-.01, 1.465, 1.69, 7, 'oscuro', hondo=.043, vuelo=.045, ancho=.42); d2 and P.box(S((a+c)/2-.02, 1.455, -.04), S((a+c)/2+.02, 1.70, .006), 'gris', 0)
        # ---- tuberia y valvulas bajo el bastidor
        if d2: P.tube([(s*1.44, Y(3.1), 1.02), (s*1.44, Y(L-3.1), 1.02)], .016, 6, 'gris'); [(P.box((s*1.33, Y(q)-.05, .86), (s*1.45, Y(q)+.05, 1.0), 'gris', .012 if d1 else 0), P.cyl((s*1.40, Y(q)+.13, .84), (s*1.40, Y(q)+.13, 1.0), .055, 10, 'gris', bev=.012 if d1 else 0), P.tube([(s*1.40, Y(q), .86), (s*1.36, Y(q)-.02, .62), (s*1.25, Y(q)-.14, .48), (s*1.15, Y(q)-.2, .62)], .015, 6, 'cable', bend=.06)) for q in ((3.35, 11.5) if s > 0 else (4.0, 12.0))]
    P.box((-1.30, Y(2.9), .98), (1.30, Y(L-2.9), 1.06), 'bastidor', 0); P.box((-.75, Y(6.9), .55), (.75, Y(L-6.9), 1.0), 'bastidor', .01 if d1 else 0)
    for s in (1, -1):
        p.cofre(P, (s*.82, Y(7.25), .47), (s*1.24, Y(8.45), .93), 'cofre', (.62, .78), .015, None, True)
        if d2: p.deposito(P, (s*1.0, Y(6.65), .74), (s*1.0, Y(7.12), .74), .17, 'cofre', bandas=1)
def equipo_techo(o):
    P, Y = o.P, o.Y; d1, d2 = o.d1, o.d2
    # ---- sobretecho inclinado del centro, con sus tapas de aireacion
    B, T = [(-1.12, 3.695), (1.12, 3.695)], 4.20; a = lambda d0, d1_, k: [(-1.10+k*.55, Y(d0), 0), (1.10-k*.55, Y(d0), 0)]; z0 = 3.70; q0 = [V((-1.12, Y(4.95), z0)), V((1.12, Y(4.95), z0)), V((1.12, Y(L-4.95), z0)), V((-1.12, Y(L-4.95), z0))]; q1 = [V((-.56, Y(5.18), T)), V((.56, Y(5.18), T)), V((.56, Y(L-5.18), T)), V((-.56, Y(L-5.18), T))]; P.loft([q0, q1], 'techo')
    it.tapa(o, 5.12, 7.30, T); it.tapa(o, L-7.30, L-5.12, T)
    if d2:
        n = V((-.50, 0, .56)).normalized()                              # haz de tubos del refrigerador, solo en la ladera derecha
        for k in range(6 if d1 else 3): t = .16+k*(.125 if d1 else .3); A = V((-1.12+.56*t, 0, z0+.50*t))+n*.03; P.cyl(A+V((0, Y(8.0), 0)), A+V((0, Y(10.45), 0)), .020, 6, 'cofre')
        for q in (8.1, 9.2, 10.35): P.prism([(-1.12+.56*.08, z0+.04), (-1.12+.56*.92, z0+.46), (-1.12+.56*.92-.05, z0+.50), (-1.12+.56*.08-.05, z0+.08)], 'y', Y(q)-.02, Y(q)+.02, 'cofre')
        for s in (1, -1):
            for e in (0, 1):
                f = (lambda d: L-d) if e else (lambda d: d); u = sorted((Y(f(2.95)), Y(f(5.0)))); P.tube([(s*1.16, u[0], 3.80), (s*1.16, u[1], 3.80)], .016, 6, 'techo'); P.box((s*1.0, u[0], 3.735), (s*1.13, u[1], 3.75), 'techo', 0); [P.box((s*1.15, y_-.012, 3.67), (s*1.17, y_+.012, 3.80), 'techo', 0) for y_ in np.linspace(u[0]+.02, u[1]-.02, 5 if d1 else 2)]
        for e, q in ((1, 1.28), (-1, L-1.28)):
            f = lambda d: Y(q+e*d)
            for x in (-.13, .13): p.bocina(P, x, f(0), 3.80, .34 if x < 0 else .26, .06, -e, 'negro', .08)
            p.silbato(P, .92*e, f(.58), 3.745, 'laton'); p.antena(P, -.5*e, f(.35), 3.78, .2, 'gris')
        for x in (.32, -.32): p.barra_techo(P, [(x, Y(q)) for q in (4.45, 5.02)], 3.80, .32, 'cobre', .013, .055); p.barra_techo(P, [(x, Y(L-q)) for q in (4.45, 5.02)], 3.80, .32, 'cobre', .013, .055)
        for e in (1, -1): f = lambda d: Y(d if e > 0 else L-d); p.cable(P, [(.32, f(4.45), 4.12), (.52, f(4.3), 4.22), (.56, f(3.75), 4.16), (.45, f(3.55), 4.24)], .022, 'cable'); p.cable(P, [(-.32, f(4.45), 4.12), (-.5, f(4.35), 4.24), (-.58, f(3.85), 4.17), (-.45, f(3.6), 4.24)], .022, 'cable')
def dibuja(o): m.cuerpo(o, CAJA); m.extremos(o, extremo); costados(o); equipo_techo(o)
# ================= BOGIE =================
PANT = pt.Rombo(ab=.55, l1=1.42, l2=1.66, za=.40, w0=.56, w1=.60, w2=.36, col='panto', base=1.0, ais=.20, plegado=4, rais=.12, tubo=1.5)
E = (-EMP/2, EMP/2); BG = it.bogie(); BO = [NS(fn=BG, y=-PIV/2, ejes=E, r=RR, giro=False), NS(fn=BG, y=PIV/2, ejes=E, r=RR, giro=True)]
U = m.Maquina('FS_E424', 'modelos/locomotoras/fs_e424', AQUI+'/salida', H, L, W, 3.83, BO, dibuja, pantos=[NS(tipo=PANT, d=3.12, z=3.80, giro=False, alzado=False), NS(tipo=PANT, d=L-3.12, z=3.80, giro=True, alzado=True)], ze=1.05)
DATOS = dict(id='fs_e424', nombre='FS E.424 N', tipo='electrica', potencia_kw=1500, esfuerzo_arranque_kn=177, velocidad_max_kmh=120, masa_t=72, longitud_m=L, distancia_pivotes_m=PIV, radio_rueda_m=RR, precio_compra=700000, alquiler_mensual=10500, mantenimiento_km=1.6, notas='Locomotora italiana de 1943, 158 unidades. La N es la reforma «navetta» de los años ochenta, para trenes lanzadera con coche piloto; el modelo es la E.424.243. Publicado: 15,50 m, 72 t, 1 500 kW, ruedas de 1 250 mm y 120 km/h tras la reforma. El esfuerzo de arranque es una estimación. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
VISTAS = m.vistas_de(L)
if __name__ == '__main__': m.principal(U, H, 'locomotoras/fs_e424', DATOS, VISTAS, 150)
