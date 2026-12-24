"""Barcos: barcas, pesquero, velero, lancha, gabarra de rio, carguero, granelero y transbordador. Uso: python modelo.py [nombre | Prefijo*]...
La altura 0 es la linea de flotacion y la proa mira a -y (+Z en el juego). Nombres y matriculas inventados."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from agu import *
MODELOS = {}; ROJ, BLA = '#7e2a22', '#eeece5'
def pon(n, fn, nombre, L, B, T, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'barco', 'zona': 'Europa', 'niveles': 3, 'largo_m': L, 'ancho_m': B, 'calado_m': T, 'hunde_m': T+.2, **k, 'notas': notas})
class Casco:
    """casco por secciones a lo largo de la eslora. t va de 0 (proa) a 1 (popa)"""
    def __init__(s, M, L, B, T, alto, proa=.30, popa=.12, lleno=.9, lanza=.06, arrufo=.0, espejo=.8, c='azul', cf=ROJ, borda=.9, n=(22, 12, 7), tira='metal'):
        s.M, s.L, s.B, s.T, s.alto = M, L, B, T, alto; s.arr = arrufo; s.lanza = lanza*L; s.proa = proa; nn = n[M.lv]; ts = sorted({*[proa*(i/(nn//2))**1.5 for i in range(nn//2+1)], *np.linspace(proa, 1, nn-nn//2)}); s.ts = ts
        s.f = lambda t, e: (max(.012, 1-(1-min(1, t/proa))**e) if t < proa else 1)*(1-(1-espejo)*max(0, (t-1+popa)/popa)**2)
        s.H = lambda t: alto+arrufo*max(0, 1-t/.35)**2+arrufo*.35*max(0, (t-.7)/.3)**2; s.y = lambda t, z: L*(t-.5)-s.lanza*(1-min(1, t/proa))*max(-.3, min(1.2, z/alto))*1.0+(s.lanza*.25*(1-min(1, t/proa)))
        an = []; m = 7 if M.lv == 0 else 6 if M.lv == 1 else 5
        def seccion(t):
            wl, wd = s.f(t, 1.9)*B/2*(lleno*.06+.94), s.f(t, 2.8)*B/2; k = min(1, t/proa); wb = wl*(.15+(lleno-.15)*k**.7); sube = T*.75*max(0, (t-1+popa)/popa)**2; h = s.H(t)
            z = [-T+sube, -T+sube, -T*.62+sube*.6, .02*T, .10*alto, h]; x = [0, wb*.86, wb+(wl-wb)*.45, wl, wl+(wd-wl)*.12, wd]; return x, z
        s.sec = seccion
        for t in ts: x, z = seccion(t); an.append([(a, s.y(t, q), q) for a, q in zip(x, z)])
        s.an = an; col = [(cf, 0, 3), ('negro' if cf == ROJ else c, 3, 4), (c, 4, 5)]
        for sg in (1, -1):
            for cc, a, b in col:
                M.n += 1
                for p, q in zip(an, an[1:]):
                    for j in range(a, b): r = [V((sg*v[0], v[1], v[2])) for v in (p[j], q[j], q[j+1], p[j+1])]; r = r if sg > 0 else r[::-1]; [s.chapa(u, tira, cc, r) for u in ([r[0], r[1], r[2]], [r[0], r[2], r[3]]) if (u[1]-u[0]).cross(u[2]-u[0]).length > 1e-5]
        e = an[-1]; p = [V((v[0], v[1], v[2])) for v in e[1:]]; q = [V((-v.x, v.y, v.z)) for v in p[::-1]]; M.poli([V(e[0])]+q[::-1][::-1][::-1][::-1] if 0 else (p+q)[::-1], tira, c, eje=(1, 0, 0)); s.bo = borda
    def chapa(s, u, tira, c, r):
        """cara del casco: el dibujo se estira para que quepa en una sola tira"""
        z0, z1 = min(v.z for v in r), max(v.z for v in r); H = alto(tira); k = H/max(z1-z0, H); s.M._cara(u, [uv(tira, v.y*k, (v.z-z0)*k) for v in u], tira, c)
    def ancho(s, t, z=None):
        """media manga en t; a la altura z si se da"""
        if z is None: return s.f(t, 2.8)*s.B/2
        x, q = s.sec(t); return float(np.interp(z, q[1:], x[1:]))
    def yy(s, t, z):
        """avance del costado en t a la altura z"""
        q = s.sec(t)[1][1:]; return float(np.interp(z, q, [s.y(t, h) for h in q]))
    def cubierta(s, dz, tira, c=None, t0=0., t1=1., m=.0, borda=True, cb=None, tb='metal'):
        """cubierta a dz por debajo del canto, con la cara interior de la borda y su remate"""
        M = s.M; T_ = [t0]+[t for t in s.ts if t0+.01 < t < t1-.01]+[t1]; P = [[(-max(.002, s.ancho(t, s.H(t)-dz)-m), s.yy(t, s.H(t)-dz), s.H(t)-dz), (max(.002, s.ancho(t, s.H(t)-dz)-m), s.yy(t, s.H(t)-dz), s.H(t)-dz)] for t in T_]; M.n += 1
        for a, b in zip(P, P[1:]): M.cara([a[0], a[1], b[1], b[0]], tira, c, eje=(0, 1, 0), mundo=True, nuevo=False)
        if borda and dz > .02:
            e = max(.045, min(.12, s.B*.02))
            for sg in (1, -1):
                M.n += 1
                for a, b in zip(T_, T_[1:]):
                    q = lambda t, z, k: V((sg*max(.002, s.ancho(t, s.H(t)-z)-k), s.yy(t, s.H(t)-z), s.H(t)-z)); r = [q(a, dz, e), q(b, dz, e), q(b, 0, e), q(a, 0, e)]; M.cara(r[::-1] if sg > 0 else r, tb, cb or BLA, nuevo=False); r = [q(a, 0, 0), q(a, 0, e), q(b, 0, e), q(b, 0, 0)]; M.cara(r[::-1] if sg > 0 else r, tb, cb or BLA, nuevo=False)
            q = [V((x, s.y(1, z)-(.0 if k else e), z)) for k, z, x in ((0, s.H(1)-dz, -s.ancho(1, s.H(1)-dz)), (0, s.H(1)-dz, s.ancho(1, s.H(1)-dz)), (0, s.H(1), s.ancho(1)), (0, s.H(1), -s.ancho(1)))]; M.cara(q, tb, cb or BLA) if t1 == 1 else None; y = s.y(1, s.H(1)); M.cara([(-s.ancho(1), y-e, s.H(1)), (s.ancho(1), y-e, s.H(1)), (s.ancho(1), y, s.H(1)), (-s.ancho(1), y, s.H(1))], tb, cb or BLA) if t1 == 1 else None
def estela(g, L, B): g.nodo('Proa', (0, -L/2, 0)); g.nodo('Popa', (0, L/2, 0))
def caseta(g, x0, x1, y0, y1, z0, z1, c=BLA, vent=(), techo=.12, incl=0., v=.35, ct=None, luz=True):
    """superestructura: caja con filas de ventanas. vent: [(cara, desde, hasta, z0, z1, cuantas)]; cara: S (proa), N, E, O"""
    M, W = g.pieza('Barco'), g.pieza('Ventanas'); M.piel([[(x0, y0+incl*k, z), (x1, y0+incl*k, z), (x1, y1, z), (x0, y1, z)] for k, z in ((0, z0), (1, z1))], 'metal', c); M.caja((x0-v, y0+incl-v, z1), (x1+v, y1+v*.5, z1+techo), 'metal', ct or c)
    for k, a, b, za, zb, n in vent:
        o, d = LADO[k]((x0, x1, y0, y1)); o, d = V((*o, 0)), V((*d, 0)); q = V((d.y, -d.x, 0)); n = n if M.lv < 2 else 1; s = (b-a)/n
        for i in range(n): ua, ub = a+s*i+(.12*s if n > 1 else 0), a+s*(i+1)-(.12*s if n > 1 else 0); f = lambda z: V((0, incl*(z-z0)/(z1-z0), 0)) if k == 'S' else V((0, 0, 0)); W.cara([o+d*ua+q*.02+f(za)+Z*za, o+d*ub+q*.02+f(za)+Z*za, o+d*ub+q*.02+f(zb)+Z*zb, o+d*ua+q*.02+f(zb)+Z*zb], 'M_Ventana')
def mastil(M, x, y, z0, z1, c=BLA, r=.08, cruz=1.2): M.cil((x, y, z0), (x, y, z1), r, 'metal', c, r1=r*.6, n=8); cruz and M.viga((x-cruz, y, z0+(z1-z0)*.7), (x+cruz, y, z0+(z1-z0)*.7), r*.9, r*.9, 'metal', c); M.torno((x, y, z0+(z1-z0)*.82), (0, 0, 1), [(.3, 0), (.3, .12)], 'metal', c, 10) if cruz else None
def luces(g, B, y, z, yt, zt): [g.pieza(n).caja((x-.1, y-.12, z), (x+.1, y+.12, z+.2), 'M_Foco_'+c) for n, x, c in (('Babor', B, 'rojo'), ('Estribor', -B, 'verde'))]; g.pieza('Lampara').caja((-.1, yt-.1, zt), (.1, yt+.1, zt+.2), 'M_Lampara')

def remos(g):
    M = g.pieza('Barco'); c = Casco(M, 4.2, 1.5, .18, .42, .45, .2, .75, .05, .14, .72, 'blanco', '#2f6a55', n=(14, 9, 8), tira='madera'); c.cubierta(.40, 'madera', '#b99b72', m=.05, cb='#c9ab80', tb='madera'); [M.caja((-.66, y-.13, .27), (.66, y+.13, .31), 'madera', '#b58f60') for y in (-.75, .35, 1.45)]
    for s in (1, -1): M.cil((s*.35, -1.2, .36), (s*.52, 1.2, .36), .025, 'madera', '#c4a878', n=6); M.caja((s*.45-.0, 1.1, .34), (s*.45+s*.15, 1.7, .37), 'madera', '#c4a878')
pon('Barca_Remos', remos, 'Barca de remos', 4.2, 1.5, .18, 'Para un lago o un río tranquilo.', pasajeros=3)
def velero(g):
    M = g.pieza('Barco'); c = Casco(M, 10.5, 3.3, .5, 1.05, .5, .3, .8, .10, .18, .7, 'blanco', '#24456b'); c.cubierta(.0, 'madera', '#c9b48c', borda=False); M.piel([[(-.05, y0, 0-.4), (.05, y0, -.4), (.05, y1, -.4), (-.05, y1, -.4)] if z else [(-.1, -.9, -1.7), (.1, -.9, -1.7), (.1, .9, -1.7), (-.1, .9, -1.7)] for z, y0, y1 in ((0, 0, 0), (1, -1.3, .9))], 'metal', '#24456b')
    caseta(g, -.95, .95, -1.6, 1.4, .95, 1.5, vent=[('E', .5, 2.6, 1.12, 1.36, 2), ('O', .5, 2.6, 1.12, 1.36, 2)], v=.0, techo=.05); M.cil((0, -1.1, 1.0), (0, -1.1, 14.2), .075, 'metal', 'aluminio', n=8); M.cil((0, -1.0, 2.3), (0, 3.4, 2.3), .06, 'metal', 'aluminio', n=8); Ve = g.pieza('Velas'); k = (8, 5, 2)[g.lv]
    ma = lambda u, v: (.45*sin(pi*u)*(1-v)**.6*(1 if v < 1 else 0), -.95+u*4.2*(1-v)**1.0, 2.45+11.2*v); ge = lambda u, v: (.40*sin(pi*u)*(1-v), -4.9+3.7*v+u*(3.5*(1-v)), 1.3+10.8*v)
    for f in (ma, ge):
        P = [[f(i/k, j/k) for i in range(k+1)] for j in range(k+1)]; Ve.n += 1
        for a, b in zip(P, P[1:]):
            for i in range(k):
                for q in ([a[i], a[i+1], b[i+1]], [a[i], b[i+1], b[i]]): q = [V(x) for x in q]; (q[1]-q[0]).cross(q[2]-q[0]).length > 1e-5 and (Ve.cara(q, 's_nieve', '#f6f3ea', nuevo=False), Ve.cara([x-V((.012, 0, 0)) for x in q[::-1]], 's_nieve', '#f6f3ea', nuevo=False))
    M.lv < 2 and [M.cil(a, b, .012, 'metal', 'gris', n=4) for a, b in (((0, -5.35, 1.2), (0, -1.1, 13.4)), ((0, 5.1, 1.0), (0, -1.1, 14.1)), ((1.5, -.8, 1.), (0, -1.1, 9.5)), ((-1.5, -.8, 1.), (0, -1.1, 9.5)))]; M.torno((0, 4.1, 1.75), (0, 1, 0), [(.42, 0), (.42, .04)], 'metal', 'aluminio', 14); M.cil((0, 4.1, 1.0), (0, 4.1, 1.8), .05, 'metal', 'aluminio', n=6)
pon('Velero', velero, 'Velero', 10.5, 3.3, 1.7, 'Las velas van en la pieza `Velas`: se pueden esconder en puerto.', pasajeros=6)
def lancha(g):
    M = g.pieza('Barco'); c = Casco(M, 7.2, 2.4, .35, .8, .5, .1, .8, .10, .22, .95, 'blanco', '#1f3f66'); c.cubierta(.32, 'revoco', '#d9d4c8'); M.piel([[(x*k, y, z) for x, y in ((-.95, -2.0), (.95, -2.0), (.95, -.4), (-.95, -.4))] for k, z in ((1, .5), (.85, .95))], 'metal', BLA); W = g.pieza('Ventanas'); W.cara([(-.85, -.75, .95), (.85, -.75, .95), (.72, -.35, 1.45), (-.72, -.35, 1.45)], 'M_Ventana'); W.cara([(.85, -.74, .95), (-.85, -.74, .95), (-.72, -.34, 1.45), (.72, -.34, 1.45)], 'M_Ventana')
    [M.caja((x-.3, y, .48), (x+.3, y+.55, .85), 'revoco', '#b5532f') or M.caja((x-.3, y+.5, .8), (x+.3, y+.62, 1.35), 'revoco', '#b5532f') for x in (-.5, .5) for y in (.3, 1.6)]; M.caja((-.28, 3.5, -.2), (.28, 4.0, 1.15), 'metal', 'negro', bis=.06); luces(g, .6, -2.4, .82, 3.2, 1.2)
pon('Lancha', lancha, 'Lancha de recreo', 7.2, 2.4, .35, pasajeros=5)
def pesquero(g):
    M = g.pieza('Barco'); c = Casco(M, 18., 5.4, 1.9, 1.7, .42, .25, .8, .10, 1.3, .8, '#24568f'); c.cubierta(.85, 'madera', '#a8906c'); z = .85; caseta(g, -1.7, 1.7, -3.4, .8, z, 3.4, vent=[('E', .5, 3.6, 2.1, 2.8, 3), ('O', .5, 3.6, 2.1, 2.8, 3)], v=.2); caseta(g, -1.5, 1.5, -3.2, -.8, 3.5, 5.6, vent=[('S', .15, 2.85, 4.4, 5.2, 3), ('E', .2, 2.2, 4.4, 5.2, 2), ('O', .2, 2.2, 4.4, 5.2, 2)], incl=-.25, v=.25, ct='#24568f')
    mastil(M, 0, -1.4, 5.7, 9.4); mastil(M, 0, 1.4, z, 8.0, '#d9a91c', .12, 0); M.viga((0, 1.4, 2.), (0, 6.4, 6.4), .16, .16, 'metal', '#d9a91c'); M.cil((0, 1.4, 7.8), (0, 6.4, 6.4), .02, 'metal', 'gris', n=4); [M.viga((x, 7.6, z), (x, 7.6, 4.6), .18, .18, 'metal', '#d9a91c') for x in (-1.9, 1.9)]; M.viga((-2.0, 7.6, 4.6), (2.0, 7.6, 4.6), .18, .22, 'metal', '#d9a91c')
    M.torno((-1.4, 5.6, z+.7), (1, 0, 0), [(.85, 0), (.85, .1), (.5, .1), (.5, 2.7), (.85, 2.7), (.85, 2.8)], 'metal', '#2f7a5a', 16); M.caja((-1.6, 5.2, z), (1.6, 6.0, z+.3), 'metal', 'griso'); r = np.random.default_rng(2); [M.caja((x, y, z+.4*k), (x+.75, y+.5, z+.38+.4*k), 'metal', ('#d9501c', '#2f6fa3', '#e0e0da')[int(r.integers(3))]) for x in (-1.9, 1.1) for y in (2.4, 3.1) for k in range(3)]
    n = 7; [M.cil((sg*(c.ancho(t)-.05), c.y(t, 1)-.15, 1.0), (sg*(c.ancho(t)-.05), c.y(t, 1)+.15, 1.0), .28, 'metal', 'negro', n=10) for t in (.45, .62, .79) for sg in (1, -1)]; luces(g, 1.7, -3.2, 3.6, -1.4, 9.4); estela(g, 18, 5)
pon('Pesquero', pesquero, 'Pesquero', 18., 5.4, 1.9)
def gabarra(g):
    """barco de carga de rio, largo y bajo"""
    M = g.pieza('Barco'); L = 67.; c = Casco(M, L, 8.2, 2.5, 1.3, .12, .08, .96, .01, .5, .85, '#1f2f3f', '#1f2022'); c.cubierta(.12, 'metal', '#6d3a30', borda=True, cb='#1f2f3f'); M.piel([[(x*k, y, z) for x, y in ((-3.3, -24), (3.3, -24), (3.3, 18), (-3.3, 18))] for k, z in ((1, 1.1), (1, 2.3))], 'metal', '#8d9296'); n = 12 if g.lv < 2 else 4
    for i in range(n): a = -24+42*i/n; M.piel([[(x, y, z) for x, z in ((-3.45, 2.3), (3.45, 2.3), (3.3, 2.62), (0, 2.85), (-3.3, 2.62))] for y in (a+.05, a+42/n-.05)], 'metal', '#b9c1c4')
    caseta(g, -3.0, 3.0, 20, 28.5, 1.1, 3.2, vent=[('E', .8, 8, 2.0, 2.8, 5), ('O', .8, 8, 2.0, 2.8, 5), ('S', .6, 5.4, 2.0, 2.8, 3)], v=.1); caseta(g, -2.1, 2.1, 20.6, 24, 3.3, 5.5, vent=[('S', .15, 4.05, 4.3, 5.2, 4), ('E', .2, 3.2, 4.3, 5.2, 3), ('O', .2, 3.2, 4.3, 5.2, 3), ('N', .2, 4.0, 4.3, 5.2, 3)], v=.3, ct='#1f2f3f'); mastil(M, 0, 24.6, 5.4, 8.); M.caja((-2.0, 29, 1.15), (-.4, 32.4, 1.3), 'metal', 'gris'); [M.cil((x, y, 1.2), (x, y, 1.75), .14, 'metal', 'negro', n=8) for x in (-3.4, 3.4) for y in (-29, -10, 8, 30)]
    M.caja((-2.6, 29.6, 1.18), (-1.0, 32., 2.1), 'metal', 'rojo', bis=.15) if 0 else None; M.torno((0, -30.5, 1.2), (0, 0, 1), [(.5, 0), (.5, .5), (.3, .5), (.3, .9)], 'metal', 'griso', 12); luces(g, 2.6, 20.6, 5.6, 24.6, 8.); estela(g, L, 8)
pon('Gabarra', gabarra, 'Gabarra de río', 67., 8.2, 2.5, 'Navega por ríos y canales grandes. Lleva carbón, grano o áridos.', carga_t=1300)
def acastillaje(g, c, L, zc, y, n, wx, wy, cchim, hp=2.7):
    """castillo de popa de un barco mercante: n cubiertas, puente con alerones, chimenea y botes"""
    M = g.pieza('Barco')
    for i in range(n): k = 1-.04*i; v = [('S', 1.2, 2*wx*k-1.2, .9, 1.9, 7), ('E', 1., wy-1., .9, 1.9, 5), ('O', 1., wy-1., .9, 1.9, 5), ('N', 1.2, 2*wx*k-1.2, .9, 1.9, 5)]; z = zc+hp*i; caseta(g, -wx*k, wx*k, y, y+wy, z, z+hp-.15, vent=[(a, b, d, z+e, z+f, m) for a, b, d, e, f, m in v], v=.5, techo=.15)
    z = zc+hp*n; caseta(g, -wx*.9, wx*.9, y+.4, y+wy*.6, z, z+hp, vent=[('S', .3, 1.8*wx-.3, z+1.1, z+2.2, 9), ('E', .3, wy*.6-.7, z+1.1, z+2.2, 3), ('O', .3, wy*.6-.7, z+1.1, z+2.2, 3), ('N', .3, 1.8*wx-.3, z+1.1, z+2.2, 5)], incl=-.3, v=.6); M.caja((-c.B/2+.1, y+.5, z-.15), (c.B/2-.1, y+wy*.45, z+.02), 'metal', BLA)
    for s in (1, -1): M.caja((s*wx*.9, y+.5, z), (s*(c.B/2-.1), y+.58, z+1.1), 'metal', BLA); M.lv < 2 and M.barandilla([(s*wx*.9, y+wy*.45, z), (s*(c.B/2-.1), y+wy*.45, z), (s*(c.B/2-.1), y+.6, z)], 1.05, 'metal', BLA, 1.6, .03)
    mastil(M, 0, y+wy*.3, z+hp, z+hp+5.5, BLA, .16, 2.); q = lambda k, h: [(x*k*wx*.30, y+wy+2.4+yy*k*2.2, h) for x, yy in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7))]; zz = zc+hp*(n+.6); M.piel([q(1, zc), q(1, zz-2.4)], 'metal', BLA); M.piel([q(1.0, zz-2.4), q(.98, zz-.6)], 'metal', cchim); M.piel([q(.98, zz-.6), q(.96, zz)], 'metal', 'negro'); g.nodo('Humo', (0, y+wy+2.4, zz+.3))
    for s in (1, -1): x = s*(wx+1.1); M.torno((x, y+wy*.25, zc+hp*1.3), (0, 1, 0), [(.1, 0), (.75, .8), (.95, 2), (.95, 4), (.75, 5.2), (.1, 6)], 'metal', '#d9601c', 12); [M.viga((s*wx, y+wy*.25+k, zc+hp*1.3+1.6), (x, y+wy*.25+k, zc+hp*1.3+1.2), .15, .2, 'metal', BLA) for k in (1.2, 4.8)]
    luces(g, c.B/2-.4, y+.8, z+1.1, y+wy*.3, z+hp+5.5); return z
def proa_util(M, c, L, zc): [M.torno((s*c.B*.16, -L/2+L*.10, zc), (s, 0, 0), [(.55, -.9), (.55, -.8), (.35, -.8), (.35, .8), (.55, .8), (.55, .9)], 'metal', '#5d7a6a', 12) for s in (1, -1)]; mastil(M, 0, -L/2+L*.12, zc, zc+9, BLA, .2, 1.)
COLS = ['#1f4f82', '#a5321f', '#2f6a48', '#c9752a', '#8d9296', '#d8d3c4', '#6d2a26', '#27343f']
def carguero(g):
    """portacontenedores mediano, con sitio para 7 filas"""
    M = g.pieza('Barco'); L = 142.; B = 22.; H = 7.6; c = Casco(M, L, B, 7.2, H, .26, .14, .93, .055, 2.6, .92, '#1f3d5c', n=(24, 14, 7)); c.cubierta(1.0, 'metal', '#7a3a2e', cb='#1f3d5c'); zc = H-1.; acastillaje(g, c, L, zc, 42., 5, 8.5, 11., '#c9752a'); proa_util(M, c, L, zc+1.3); C = g.pieza('Contenedores'); r = np.random.default_rng(12); w = 2.44; h = 2.6
    for b in range(7):
        y = -47.5+12.6*b; k = 5 if b == 0 else 7 if b == 1 else 8; M.caja((-k*w/2-.1, y, zc), (k*w/2+.1, y+12.2, zc+1.5), 'metal', 'grisc')
        alt = [int(r.integers(2, 5)) if b else 2 for _ in range(k)]
        for i in range(k):
            for j in range(alt[i]):
                x = -k*w/2+i*w; z = zc+1.5+j*h; viz = lambda q: 0 <= q < k and alt[q] > j; ca = 'yY'+('' if viz(i-1) else 'x')+('' if viz(i+1) else 'X')+('Z' if j == alt[i]-1 else ''); C.caja((x+.02, y, z), (x+w-.02, y+12.2, z+h-.03), 'chapa', COLS[int(r.integers(len(COLS)))], caras=ca)
        g.lv < 2 and [M.viga((x, y+12.4, zc), (x, y+12.4, zc+9), .3, .16, 'metal', 'grisc') for x in (-B/2+1.2, B/2-1.2)]
    estela(g, L, B)
pon('Carguero_Contenedores', carguero, 'Portacontenedores', 142., 22., 7.2, 'Atraca en `Muelle_Puerto`. Los contenedores van en su pieza (`Contenedores`): el juego puede quitarlos.', carga_t=9000)
def granelero(g):
    M = g.pieza('Barco'); L = 118.; B = 18.; H = 6.4; c = Casco(M, L, B, 6.6, H, .24, .14, .95, .05, 2.2, .92, '#7a2a22', '#3a3f45', n=(24, 14, 8)); c.cubierta(.9, 'metal', '#4f6b5a', cb='#7a2a22'); zc = H-.9; acastillaje(g, c, L, zc, 37., 4, 7., 9.5, '#24568f'); proa_util(M, c, L, zc+1.2)
    for i in range(4): y = -40+18.4*i; M.caja((-5.6, y, zc), (5.6, y+14, zc+1.5), 'metal', '#8a4a3a'); n = 5 if g.lv < 2 else 1; [M.caja((-5.9, y+14*j/n+.06, zc+1.5), (5.9, y+14*(j+1)/n-.06, zc+1.85), 'metal', '#a9563f') for j in range(n)]
    for y in (-23.8, 13.): M.cil((0, y, zc), (0, y, zc+9.5), .9, 'metal', '#d9a91c', n=14); M.caja((-1.3, y-1.3, zc+9.5), (1.3, y+1.3, zc+12), 'metal', '#d9a91c'); M.piel([[(x*k, y+(1.2 if e == 0 else 15.5), zc+10.6+z*k+(0 if e == 0 else 3.2)) for x, z in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))] for e, k in ((0, 1), (1, .6))], 'metal', '#d9a91c'); M.cil((0, y, zc+12), (0, y+15.2, zc+14.1), .05, 'metal', 'gris', n=4)
    estela(g, L, B)
pon('Granelero', granelero, 'Barco granelero', 118., 18., 6.6, 'Carbón, grano o áridos. Cuatro bodegas y dos grúas propias.', carga_t=8000)
def transbordador(g):
    """ferry de pasajeros y coches"""
    M = g.pieza('Barco'); L = 96.; B = 17.; H = 5.4; c = Casco(M, L, B, 4.4, H, .30, .10, .9, .055, 1.6, .95, '#1c4a7d', n=(24, 14, 8)); c.cubierta(.0, 'metal', '#4f6b5a', borda=False)
    for i, (y0, y1, w) in enumerate(((-30, 44, 8.3), (-27, 40, 8.1), (-23, 30, 7.6))): z = H+2.8*i; v = [('E', 2, y1-y0-2, z+1., z+1.9, 22), ('O', 2, y1-y0-2, z+1., z+1.9, 22), ('S', 1.5, 2*w-1.5, z+1., z+1.9, 7)]; caseta(g, -w, w, y0, y1, z, z+2.65, vent=v if g.lv < 2 else [(*q[:5], 1) for q in v], v=.15, techo=.15, incl=1.2 if i == 0 else .8)
    z = H+8.4; caseta(g, -7., 7., -20.5, -12, z, z+2.7, vent=[('S', .4, 13.6, z+1.1, z+2.2, 9), ('E', .6, 7, z+1.1, z+2.2, 4), ('O', .6, 7, z+1.1, z+2.2, 4)], incl=-.5, v=.5); mastil(M, 0, -14, z+2.8, z+9, BLA, .2, 2.); q = lambda k, h, s=0: [(x*k*2.4, 16+yy*k*3.6+s, h) for x, yy in ((-1, -.7), (-.6, -1), (.6, -1), (1, -.7), (1, .7), (.6, 1), (-.6, 1), (-1, .7))]; M.piel([q(1, z), q(.95, z+3.6, .8)], 'metal', '#1c4a7d'); M.piel([q(.95, z+3.6, .8), q(.93, z+4.6, 1.)], 'metal', 'negro'); g.nodo('Humo', (0, 17, z+4.8))
    for s in (1, -1): [M.torno((s*8.9, y, H+7.3), (0, 1, 0), [(.1, 0), (.8, .8), (1.0, 2), (1.0, 5), (.8, 6.2), (.1, 7)], 'metal', '#d9601c', 12) for y in (-10, 2, 14)]; M.lv < 2 and M.barandilla([(s*7.4, 30.5, H+8.4), (s*7.4, -11, H+8.4)], 1.1, 'metal', BLA, 2.4, .03); M.caja((s*8.52-.02, 34, .8), (s*8.52+.02, 40, 4.6), 'metal', '#c9d3da') if 0 else None
    R = g.pieza('Rampa', (0, L/2+.05, 1.0)); y = L/2+.05; R.caja((-3.4, y, 1.0), (3.4, y+.3, 6.4), 'metal', 'griso'); g.gira('Rampa', 'Rampa_bajar', 'x', [(0, 0), (8, -84)]); luces(g, 7.4, -19, z+.2, -14, z+9); estela(g, L, B)
pon('Transbordador', transbordador, 'Transbordador de coches y pasajeros', 96., 17., 4.4, 'La rampa de popa baja con `Rampa_bajar`.', pasajeros=600, animaciones={'Rampa_bajar': 8.0})
if __name__ == '__main__': lanzar('barcos', MODELOS)
