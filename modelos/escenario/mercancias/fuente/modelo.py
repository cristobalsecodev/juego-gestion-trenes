"""Playa de maniobras y mercancias: cargaderos, muelles, gruas, bascula, galibo, calces, alumbrado y caseta.
Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
S0 = TIERRA                                                     # terreno
MU, MX = 1.20, ANDEN_X                                           # muelle: altura y distancia del borde al eje

# ================= CARGA POR ARRIBA =================
def cargadero_carbon(g):
    """tolva elevada a caballo de la via, con cinta que sube desde el monton"""
    M = g.pieza('Estructura'); d = M.lv < 2; X, Yv = 2.75, 3.0; zb, zt = 6.4, 10.6
    for s in (1, -1):
        for y in (-Yv, Yv): pata(M, s*X, y, S0, zt, .30, .30, c='griso', dado=.9)
        for z in (2.3, 6.1): M.perfil((s*X, -Yv, z), (s*X, Yv, z), .22, .16, 'metal', 'griso')
        for a, b in (((-Yv, S0+.3), (Yv, 2.2)), ((Yv, S0+.3), (-Yv, 2.2)), ((-Yv, 2.4), (Yv, 6.0)), ((Yv, 2.4), (-Yv, 6.0))): M.viga((s*X, a[0], a[1]), (s*X, b[0], b[1]), .10, .05, 'metal', 'griso', (1, 0, 0))
    for y in (-Yv, Yv): M.perfil((-X, y, 6.1), (X, y, 6.1), .30, .18, 'metal', 'griso'); M.perfil((-X, y, zt), (X, y, zt), .22, .16, 'metal', 'griso')
    # tolva: cuerpo recto y embudo hasta la boca
    B = [(2.55, 2.8, zt), (2.55, 2.8, 8.2), (.62, .92, zb), (.62, .92, 5.62)]; an = [[(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)] for x, y, z in B]
    M.piel(an, 'chapa', 'verdec', tapas=False)
    M.cara([(-2.55, -2.8, 9.9), (2.55, -2.8, 9.9), (2.55, 2.8, 9.9), (-2.55, 2.8, 9.9)], 'grava', 'carbon')
    for i in range(3): z = 8.35+i*.95; k = 2.60; [M.viga(p, q, .08, .10, 'metal', 'verde') for p, q in (((-k, -2.85, z), (k, -2.85, z)), ((-k, 2.85, z), (k, 2.85, z)), ((-k, -2.85, z), (-k, 2.85, z)), ((k, -2.85, z), (k, 2.85, z)))]
    if d: M.viga((-.9, -.96, 5.72), (.9, -.96, 5.72), .10, .14, 'metal', 'griso'); M.viga((-.9, .96, 5.72), (.9, .96, 5.72), .10, .14, 'metal', 'griso'); M.cil((.9, 0, 5.75), (1.55, 0, 5.75), .09, 'metal', 'amarillo', n=12)
    M.cara([(-.62, .92, 5.63), (.62, .92, 5.63), (.62, -.92, 5.63), (-.62, -.92, 5.63)], 'metal', 'negro')
    P = g.pieza('Compuerta', (0, 0, 5.55)); P.caja((-.60, -.9, 5.52), (.60, .9, 5.58), 'metal', 'marron'); P.cil((.60, 0, 5.55), (1.2, 0, 5.55), .035, 'metal', 'aluminio', n=8); g.mueve('Compuerta', 'Compuerta_abrir', [(0, (0, 0, 0)), (1.5, (1.15, 0, 0))])
    # tejadillo y cabeza de la cinta
    dos_aguas(M, -2.7, 2.7, -3.0, 3.0, 12.5, .9, .25, .06, 'chapa', 'verdec', 'metal', 'griso'); [M.perfil((sx*2.6, sy*2.9, zt), (sx*2.6, sy*2.9, 12.5), .14, .14, 'metal', 'griso') for sx in (1, -1) for sy in (1, -1)]
    M.cara([(-2.6, -2.95, 11.3), (2.6, -2.95, 11.3), (2.6, -2.95, 12.5), (-2.6, -2.95, 12.5)], 'chapa', 'verdec'); M.cara([(2.6, 2.95, 11.3), (-2.6, 2.95, 11.3), (-2.6, 2.95, 12.5), (2.6, 2.95, 12.5)], 'chapa', 'verdec'); M.cara([(-2.6, -2.94, 12.5), (2.6, -2.94, 12.5), (2.6, -2.94, 11.3), (-2.6, -2.94, 11.3)], 'chapa', 'verdec'); M.cara([(2.6, 2.94, 12.5), (-2.6, 2.94, 12.5), (-2.6, 2.94, 11.3), (2.6, 2.94, 11.3)], 'chapa', 'verdec')
    pasarela(M, X-.05, X+1.0, -2.9, 2.9, 7.2, c='griso', baranda='yXY')
    M.escalera(X+1.03, 2.2, S0, 7.2, (1, 0), aros=True)
    # cinta: 26 m de celosia, del foso al techo de la tolva
    a, b = V((27, 0, .3)), V((.8, 0, 11.6)); celosia(M, a, b, 1.3, 1.3, 1.6, c='griso', e=.10); u = (b-a).normalized(); n = V((-u.z, 0, u.x)); n = n if n.z > 0 else -n; w = V((0, .45, 0))
    M.piel([[p-w+n*.05, p+w+n*.05, p+w+n*.15, p-w+n*.15] for p in (a-u*.4, b)], 'metal', 'gomma'); M.piel([[p-w*.8+n*.151, p+w*.8+n*.151, p+n*.30] for p in (a, b)], 'grava', 'carbon'); M.piel([[p-w*1.5+n*.75, p+w*1.5+n*.75, p+w*1.2+n*1.0, p-w*1.2+n*1.0] for p in (a+u*3, b)], 'chapa', 'verdec')
    for t in (.28, .55, .80):
        p = a+(b-a)*t
        for s in (1, -1): M.perfil((p.x, s*1.1, S0), (p.x, s*.62, p.z-.6), .16, .14, 'metal', 'griso', (1, 0, 0)); M.caja((p.x-.35, s*1.1-.35, S0-.3), (p.x+.35, s*1.1+.35, S0+.1), 'hormigon')
        d and M.viga((p.x, -1.0, S0+1.2), (p.x, 1.0, S0+1.2), .08, .08, 'metal', 'griso')
    # receptor y motor al pie
    M.piel([[(25.2, -1.3, 1.9), (28.8, -1.3, 1.9), (28.8, 1.3, 1.9), (25.2, 1.3, 1.9)], [(26.4, -.5, .7), (27.6, -.5, .7), (27.6, .5, .7), (26.4, .5, .7)]], 'metal', 'verdec', tapas=False); M.cara([(25.2, -1.3, 1.75), (28.8, -1.3, 1.75), (28.8, 1.3, 1.75), (25.2, 1.3, 1.75)], 'grava', 'carbon'); [pata(M, 25.5+3*i, s*1.05, S0, 1.75, .14, .14, c='griso', dado=.4) for i in (0, 1) for s in (1, -1)]
    L = g.pieza('Lampara'); [pantalla(M, L, (0, y*2.4, 6.0), .2) for y in (-1, 1)]; g.nodo('Carga', (0, 0, 5.5))

def cargadero_arrabio(g):
    """nave de colada: un mezclador cilindrico guarda el arrabio y lo vierte en un canal, que lo lleva hasta encima de la via"""
    M = g.pieza('Estructura'); d = M.lv < 2; zp, zt = 6.1, 13.2; x0, x1, Y = -3.3, 14.2, 5.6; XS, YS = (x0+.3, 3.2, 8.4, x1-.3), (-Y+.3, Y-.3); C, R = 'griso', '#8a5a44'
    for x in XS:
        for y in YS: pata(M, x, y, S0, zt, .40, .36, c=C, dado=1.1)
    for y in YS:
        for a, b in zip(XS, XS[1:]):
            if a > 0: M.viga((a, y, S0+.4), (b, y, zp-.6), .14, .08, 'metal', C, (0, 1, 0)); M.viga((b, y, S0+.4), (a, y, zp-.6), .14, .08, 'metal', C, (0, 1, 0))
        M.perfil((x0, y, zp-.45), (x1, y, zp-.45), .50, .24, 'metal', C); M.perfil((x0, y, zt), (x1, y, zt), .34, .20, 'metal', C)
    for x in XS: M.perfil((x, -Y, zp-.45), (x, Y, zp-.45), .50, .24, 'metal', C); M.perfil((x, -Y, zt), (x, Y, zt), .34, .20, 'metal', C)
    # piso de colada, de losas refractarias, con el hueco por donde cae el chorro
    hx, hy = .75, 1.0; e = .22
    for a, b, c_, f_ in ((x0, -hx, -Y, Y), (hx, x1, -Y, Y), (-hx, hx, -Y, -hy), (-hx, hx, hy, Y)): M.caja((a, c_, zp-e), (b, f_, zp), 'hormigon', '#b09a86', mundo=True)
    M.barandilla([(x0+.1, Y-.1, zp), (x0+.1, -Y+.1, zp), (11.0, -Y+.1, zp)], 1.05); M.barandilla([(12.5, -Y+.1, zp), (x1-.1, -Y+.1, zp), (x1-.1, Y-.1, zp), (x0+.1, Y-.1, zp)], 1.05)
    if d: [M.caja((x0+.05, y, zp), (x0+.09, y+2*Y/3-.1, zp+.18), 'metal', 'amarillo') for y in (-Y+.05, -Y/3+.05, Y/3+.05)]
    # canal fijo: U de refractario con el arrabio corriendo por dentro
    def canal(P, xa, xb, za, zb, w=.42, h=.42, g_=.16, tapa=True):
        q = [(-w, 0), (w, 0), (w, h), (w-g_, h), (w-g_-.05, .14), (-w+g_+.05, .14), (-w+g_, h), (-w, h)]; P.piel([[(x, y, z+k) for y, k in q] for x, z in ((xa, za), (xb, zb))], 'hormigon', '#8c7466'); s = w-g_-.03; P.cara([(xa, s, za+.22), (xa, -s, za+.22), (xb, -s, zb+.22), (xb, s, zb+.22)], 'M_Colada')
        if d: [P.piel([[(x+k, y*(w+.03), z+j) for y, j in ((-1, -.03), (1, -.03), (1, h-.06), (-1, h-.06))] for k in (-.05, .05)], 'metal', 'griso', tapas=True) for x, z in ((xa+(xb-xa)*t, za+(zb-za)*t) for t in ((.12, .5, .88) if abs(xb-xa) > 2 else (.5,)))]
    canal(M, 7.2, 1.55, zp+.75, zp+.42)
    if d: [M.caja((x-.12, -.55, zp), (x+.12, .55, zp+.44+(x-1.55)*.058), 'metal', C) for x in (2.2, 4.4, 6.6)]
    # canal basculante, que vierte por el hueco
    P = g.pieza('Canal', (1.45, 0, zp+.28)); canal(P, 1.75, .12, zp+.10, zp+.06, .40, .40); [P.cil((1.45, s*.40, zp+.28), (1.45, s*.72, zp+.28), .09, 'metal', 'griso', n=12) for s in (1, -1)]; [M.caja((1.25, s*.60-.09, zp), (1.65, s*.60+.09, zp+.36), 'metal', C) for s in (1, -1)]; g.gira('Canal', 'Canal_bascular', 'y', [(0, 0), (2.0, -9)])
    # mezclador: recipiente tumbado sobre rodillos
    xm, zm, rm, lm = 9.4, 10.0, 2.05, 3.6; n = 30
    M.torno((xm, -lm, zm), (0, 1, 0), [(0, -.55), (rm*.62, -.42), (rm*.93, -.12), (rm, 0), (rm, 2*lm), (rm*.93, 2*lm+.12), (rm*.62, 2*lm+.42), (0, 2*lm+.55)], 'oxido', '#a88f80', n)
    if d: [M.torno((xm, y, zm), (0, 1, 0), [(rm, 0), (rm+.12, 0), (rm+.12, .30), (rm, .30)], 'metal', 'griso', n, tapas=False) for y in (-2.5, 2.2)]; [M.torno((xm, y, zm), (0, 1, 0), [(rm, 0), (rm+.05, .02), (rm+.05, .14), (rm, .16)], 'metal', R, n, tapas=False) for y in (-1.2, 1.04)]
    for y in (-2.35, 2.35):
        M.prisma([(xm-2.5, zp), (xm+2.5, zp), (xm+2.1, zm-1.35), (xm+1.35, zm-2.15), (xm-1.35, zm-2.15), (xm-2.1, zm-1.35)], 'y', y-.35, y+.35, 'metal', C)
        if d: [M.cil((xm+s*1.42, y-.45, zm-1.86), (xm+s*1.42, y+.45, zm-1.86), .24, 'metal', 'gris', n=14) for s in (1, -1)]
    M.piel([[(xm-1.45, -.60, zm-.55), (xm-1.45, .60, zm-.55), (xm-1.45, .60, zm+.75), (xm-1.45, -.60, zm+.75)], [(xm-2.75, -.36, zm-.62), (xm-2.75, .36, zm-.62), (xm-2.75, .36, zm+.02), (xm-2.75, -.36, zm+.02)]], 'metal', R)          # pico
    M.cara([(xm-2.76, .22, zm-.52), (xm-2.76, -.22, zm-.52), (xm-2.76, -.22, zm-.20), (xm-2.76, .22, zm-.20)], 'M_Colada'); q = [(xm-2.66, zm-.50), (xm-2.80, zm-.95), (xm-2.84, zp+.97)]; M.piel([[(x-.05, -w, z), (x+.05, -w, z), (x+.05, w, z), (x-.05, w, z)] for (x, z), w in zip(q, (.18, .13, .10))], 'M_Colada')          # chorro al canal
    M.torno((xm, 0, zm+rm-.06), (0, 0, 1), [(.72, 0), (.72, .45), (.58, .45), (.58, .10)], 'metal', C, 18, tapas=False); M.cil((xm, 0, zm+rm+.02), (xm, 0, zm+rm+.05), .60, 'M_Colada', n=18)          # boca de carga
    # campana de humos encima del chorro, con su conducto y su chimenea
    A = [[(x, y, z) for x, y in ((-a+.35, -b), (a+.35, -b), (a+.35, b), (-a+.35, b))] for a, b, z in ((1.5, 1.6, zp+2.2), (1.5, 1.6, zp+2.5), (.45, .45, zp+3.7))]; M.piel(A, 'metal', 'gris', tapas=False); M.piel([[(.35+(x-.35)*.96, y*.96, z-.04*(i > 0)) for x, y, z in a][::-1] for i, a in enumerate(A)], 'metal', C, tapas=False)
    M.tubo([(.35, 0, zp+3.6), (.35, 0, zp+4.7), (.35, Y+.9, zp+4.7), (.35, Y+.9, zt+4.6)], .42, 'metal', 'gris', 16, codo=.7); M.torno((.35, Y+.9, zt+4.55), (0, 0, 1), [(.42, 0), (.50, .02), (.50, .16), (.36, .16)], 'metal', C, 16)
    if d: [M.viga((.35, Y-.3, z), (.35, Y+.6, z), .12, .12, 'metal', C) for z in (zp+5.6, zt+.05)]
    # paredes de chapa solo en lo alto, y tejado con linternon
    z0, z1 = 10.6, zt+.1; b = (x0, x1, -Y, Y); caja_muros(M, *b, z0, z1, .06, 'chapa', R, {})
    dos_aguas(M, x0, x1, -Y, Y, z1, 2.3, .5, .08, 'chapa', '#7d5442', 'metal', C, 'chapa', R, .06); m = (x0+x1)/2; caja_muros(M, m-1.7, m+1.7, -Y+1, Y-1, z1+1.75, z1+3.0, .05, 'chapa', '#5e5a57', {}); dos_aguas(M, m-1.7, m+1.7, -Y+1, Y-1, z1+3.0, .55, .3, .06, 'chapa', '#7d5442', 'metal', C, 'chapa', R, .05)
    if d: [M.caja((m+s*1.72-.03, -Y+1.1+i*1.35, z1+2.35), (m+s*1.72+.03, -Y+2.3+i*1.35, z1+2.85), 'metal', 'negro') for s in (1, -1) for i in range(7)]
    # escalera, pupitre y luces
    peldanos(M, (4.6, -Y-.65, S0), (11.75, -Y-.65, zp), 1.0, c=C); M.caja((11.7, -Y-1.2, zp-.14), (12.9, -Y, zp), 'rejilla', None); M.barandilla([(12.85, -Y, zp), (12.85, -Y-1.15, zp), (11.75, -Y-1.15, zp)], 1.05); M.caja((11.4, -Y-1.2, S0-.3), (12.9, -Y-.1, S0+.05), 'hormigon'); [M.perfil((12.7, y, S0), (12.7, y, zp-.1), .16, .14, 'metal', C) for y in (-Y-1.1,)]
    M.caja((3.6, 3.4, zp), (6.6, 5.0, zp+2.5), 'chapa', 'crema'); W = g.pieza('Ventanas'); W.cara([(3.9, 3.38, zp+1.1), (6.3, 3.38, zp+1.1), (6.3, 3.38, zp+2.1), (3.9, 3.38, zp+2.1)], 'M_Ventana'); W.cara([(3.58, 4.8, zp+1.1), (3.58, 3.6, zp+1.1), (3.58, 3.6, zp+2.1), (3.58, 4.8, zp+2.1)], 'M_Ventana'); M.caja((3.5, 3.3, zp+2.5), (6.7, 5.1, zp+2.6), 'metal', C)
    L = g.pieza('Lampara'); [pantalla(M, L, (x, y, zt-.6), .28) for x in (-1.6, 5.6) for y in (-3.4, 3.4)]; g.nodo('Carga', (0, 0, 5.85))
    # al pie: solera y un cono de escoria
    M.caja((2.4, -Y, S0-.3), (x1, Y, S0+.04), 'hormigon', '#a39a90', mundo=True)
    with M.en((11.4, 2.6, S0)): M.monton(1.9, 1.7, 1.1, 'grava', '#5b5552', 16, 3, 2, .1)

def manga(M, a, b, r, n=9, c='gomma'):
    """fuelle de goma entre dos puntos"""
    a, b = V(a), V(b); L = (b-a).length; n = n if M.lv == 0 else 3; pr = [(r*(1 if i % 2 else .8), L*i/(2*n)) for i in range(2*n+1)] if M.lv < 2 else [(r*.9, 0), (r*.9, L)]; M.torno(a, b-a, pr, 'metal', c, 14)
def silo(M, x, y, r, z0, z1, tira, c, cono=1.2, aros=True, techo='metal', ct='grisc'):
    M.torno((x, y, z0), (0, 0, 1), [(r, 0), (r, z1-z0)], tira, c, 28, tapas=False); M.torno((x, y, z1), (0, 0, 1), [(r+.06, -.05), (r+.06, .08), (.35, cono), (.35, cono+.25), (0, cono+.3)], techo, ct, 28)
    if aros and M.lv < 2: [M.torno((x, y, z), (0, 0, 1), [(r+.005, 0), (r+.045, .02), (r+.045, .10), (r+.005, .12)], 'metal', ct, 28, tapas=False) for z in np.arange(z0+1.6, z1-.4, 2.2)]
def silo_grano(g):
    """tres silos de hormigon con su torre de elevador; un tubo articulado baja a la boca del vagon"""
    M = g.pieza('Estructura'); d = M.lv < 2; x, r = 7.4, 2.9
    for y in (-6.0, 0, 6.0): M.torno((x, y, S0-.2), (0, 0, 1), [(r+.25, 0), (r+.25, .7)], 'hormigon', None, 28); silo(M, x, y, r, S0+.5, 14.2, 'revoco', 'crema', 1.0, True, 'metal', 'gris')
    # torre
    y0, y1 = 9.1, 12.7; b = (x-1.9, x+1.9, y0, y1); hu = {'O': [(1.2, 2.4, 1.2, 2.6), (1.2, 2.4, 6, 7.4), (1.2, 2.4, 11, 12.4), (1.2, 2.4, 16, 17.4)], 'N': [(1.3, 2.4, S0+.1, 1.5), (1.2, 2.6, 8.5, 9.9), (1.2, 2.6, 13.5, 14.9)], 'E': [(1.2, 2.4, 6, 7.4), (1.2, 2.4, 16, 17.4)]}
    caja_muros(M, *b, S0-.2, 19, .25, 'revoco', 'crema', hu); W = g.pieza('Ventanas')
    for k, hs in hu.items():
        for h in hs:
            if h[2] > 0: ventana(M, W, *LADO[k](b), *h, .25, 'verde', 2, 3)
            else: hoja(M, *LADO[k](b), *h, .1, c='verde', cruz=False)
    dos_aguas(M, b[0], b[1], y0, y1, 19, 1.1, .35, .12, 'teja', None, 'metal', 'marron', 'revoco', 'crema'); M.caja((b[0]-.06, y0-.06, 5), (b[1]+.06, y1+.06, 5.18), 'revoco', 'ocre'); M.caja((b[0]-.06, y0-.06, 15.3), (b[1]+.06, y1+.06, 15.48), 'revoco', 'ocre')
    # galeria sobre los silos
    M.caja((x-1.1, -8.4, 15.9), (x+1.1, y0, 18.0), 'chapa', 'verdec'); M.prisma([(x-1.35, 17.9), (x+1.35, 17.9), (x, 18.7)], 'y', -8.6, y0, 'chapa', 'gris'); [M.perfil((x+s*.9, y, 14.9), (x+s*.9, y, 15.9), .16, .16, 'metal', 'verde') for s in (1, -1) for y in (-7.6, -3, 3, 7.6)]
    M.rot([(x-r-.02, -3.8, 10.4), (x-r-.02, -8.2, 10.4), (x-r-.02, -8.2, 11.5), (x-r-.02, -3.8, 11.5)], 'cereales'); M.caja((x-r-.01, -8.26, 10.34), (x-r+.6, -3.74, 11.56), 'metal', 'marron')
    # tubo de carga: baja por delante del silo del centro y se articula a 8 m
    M.tubo([(x-1.0, 0, 15.6), (x-r-.35, 0, 14.4), (x-r-.35, 0, 8.6), (3.3, 0, 8.0)], .19, 'metal', 'aluminio', 14, codo=.5); [M.viga((x-r+.1, 0, z), (x-r-.4, 0, z), .12, .08, 'metal', 'gris') for z in (9.5, 12.0)] if d else None
    pasarela(M, 2.6, x-r+.2, -1.0, 1.0, 7.0, c='gris', baranda='xyY'); [M.perfil((x-r+.25, s*.9, 5.2), (2.75, s*.9, 6.9), .10, .10, 'metal', 'gris') for s in (1, -1)]; M.escalera(3.4, 1.02, S0, 7.0, (0, 1), aros=True); M.caja((3.0, .2, 7.7), (3.6, .8, 8.4), 'metal', 'amarillo', bis=.03)
    T = g.pieza('Tubo', (3.05, 0, 7.75)); o = V((3.05, 0, 7.75)); an = math.atan2(3.05, 7.75-4.45); L = math.hypot(3.05, 7.75-4.45)-.55
    # se dibuja colgado, en reposo; al bajar gira hasta que la boca queda sobre el eje
    q = V((sin(-.12), 0, -cos(.12))); f = o+q*L; T.torno(o, q, [(.24, -.18), (.24, .25), (.18, .3), (.18, L-.1), (.21, L-.1), (.21, L)], 'metal', 'aluminio', 14); manga(T, f, f+q*.55, .20)
    g.gira('Tubo', 'Tubo_bajar', 'y', [(0, 0), (4., math.degrees(an)-6.9)]); L_ = g.pieza('Lampara'); pantalla(M, L_, (2.45, -.7, 6.7), .2, brazo=(2.6, -.7, 7.0)); pantalla(M, L_, (x-2.6, 11, 3.2), .22, brazo=(x-1.9, 11, 3.6)); g.nodo('Carga', (0, 0, 4.40))
def silo_cemento(g):
    """dos silos de acero sobre patas y un puente que cruza la via con la manga telescopica"""
    M = g.pieza('Estructura'); d = M.lv < 2; x, r = 6.0, 1.7
    for y in (-2.1, 2.1):
        M.torno((x, y, 5.0), (0, 0, 1), [(.25, 0), (r, 2.4), (r, 13.5)], 'metal', 'grisc', 26, tapas=False); M.torno((x, y, 18.45), (0, 0, 1), [(r+.03, 0), (r+.03, .1), (.4, .7), (0, .75)], 'metal', 'grisc', 26); [M.torno((x, y, z), (0, 0, 1), [(r, 0), (r+.05, .03), (r+.05, .12), (r, .15)], 'metal', 'gris', 26, tapas=False) for z in (7.5, 10.5, 13.5, 16.5)] if d else None
        for a in range(4): p, q = x+1.45*cos(pi/4+a*pi/2), y+1.45*sin(pi/4+a*pi/2); pata(M, p, q, S0, 7.6, .22, .22, c='azulc', dado=.7)
        for z in (2.2, 5.0): h = 1.45*sin(pi/4); [M.viga(*s_, .12, .10, 'metal', 'azulc') for s_ in (((x-h, y-h, z), (x+h, y-h, z)), ((x+h, y-h, z), (x+h, y+h, z)), ((x+h, y+h, z), (x-h, y+h, z)), ((x-h, y+h, z), (x-h, y-h, z)))]
        d and M.cil((x, y, 4.4), (x, y, 5.1), .22, 'metal', 'griso', n=14)
    M.rot([(x-r-.02, 4.3, 14.2), (x-r-.02, -4.3, 14.2), (x-r-.02, -4.3, 16.3), (x-r-.02, 4.3, 16.3)], 'cemento'); M.caja((x-r-.01, -4.36, 14.14), (x-r+.04, 4.36, 16.36), 'metal', 'gris'); [M.viga((x-r+.05, y, z), (x-1.0, y*.6, z), .08, .08, 'metal', 'gris') for y in (-3.4, 3.4) for z in (14.6, 15.9)]
    pasarela(M, x-1.0, x+1.0, -3.6, 3.6, 19.3, c='azulc'); [M.viga((x+sx*.9, y, 18.6), (x+sx*.9, y, 19.2), .08, .08, 'metal', 'azulc') for sx in (1, -1) for y in (-3.3, -1.2, 1.2, 3.3)]; M.caja((x-.6, -.6, 19.35), (x+.6, .6, 21.1), 'metal', 'gris', bis=.03); M.escalera(x+1.03, 0, S0, 19.3, (1, 0), aros=True)
    # puente sobre la via
    zp = 6.9
    for s in (1, -1): pata(M, -2.75, s*1.1, S0, zp, .22, .22, c='azulc', dado=.7)
    M.viga((-2.75, -1.1, 2.6), (-2.75, 1.1, 2.6), .12, .10, 'metal', 'azulc'); M.viga((-2.75, -1.1, 2.8), (-2.75, 1.1, zp-.2), .08, .05, 'metal', 'azulc', (1, 0, 0)); pasarela(M, -2.9, x-1.1, -1.2, 1.2, zp, c='azulc', baranda='xyY', e=.24)
    M.tubo([(x, -2.1, 4.5), (x, -2.1, 3.7), (x, 0, 3.7), (x-1.75, 0, 3.7), (x-1.75, 0, zp+1.1), (0, 0, zp+1.1), (0, 0, zp+.1)], .14, 'metal', 'aluminio', 12, codo=.45); d and M.tubo([(x, 2.1, 4.5), (x, 2.1, 3.7), (x, 0, 3.7)], .14, 'metal', 'aluminio', 12, codo=.4); M.caja((.5, -.5, zp), (1.5, .5, zp+1.5), 'metal', 'azulc', bis=.03); M.torno((0, 0, zp-.65), (0, 0, 1), [(.30, 0), (.30, .55), (.2, .75)], 'metal', 'amarillo', 16)
    T = g.pieza('Manga', (0, 0, zp-.65)); manga(T, (0, 0, zp-.60), (0, 0, 5.65), .22); T.torno((0, 0, 5.65), (0, 0, -1), [(.22, 0), (.26, .05), (.26, .18), (.12, .38)], 'metal', 'griso', 16); g.mueve('Manga', 'Manga_bajar', [(0, (0, 0, 0)), (3., (0, 0, -.97))])
    C = M; C.muro((3.2, -8.2), (6.8, -8.2), S0-.1, 2.3, .2, 'ladrillo', None, [(.5, 1.7, .6, 1.7)]); C.muro((6.8, -8.2), (6.8, -5.4), S0-.1, 2.3, .2, 'ladrillo'); C.muro((6.8, -5.4), (3.2, -5.4), S0-.1, 2.3, .2, 'ladrillo', None, [(1.2, 2.2, S0+.05, 1.4)]); C.muro((3.2, -5.4), (3.2, -8.2), S0-.1, 2.3, .2, 'ladrillo', None, [(.7, 2.1, .6, 1.7)]); C.caja((3.0, -8.4, 2.3), (7.0, -5.2, 2.48), 'hormigon')
    W = g.pieza('Ventanas'); ventana(M, W, (3.2, -8.2), (1, 0), .5, 1.7, .6, 1.7, .2, 'azulc'); ventana(M, W, (3.2, -5.4), (0, -1), .7, 2.1, .6, 1.7, .2, 'azulc'); hoja(M, (6.8, -5.4), (-1, 0), 1.2, 2.2, S0+.05, 1.4, .08, c='azulc', marco='azul', cruz=False); L = g.pieza('Lampara'); pantalla(M, L, (-1.6, -1.0, zp-.35), .2); pantalla(M, L, (1.6, 1.0, zp-.35), .2); g.nodo('Carga', (0, 0, 4.30))
def cargadero_cisternas(g):
    """pasarela a la altura de la boca de la cisterna, con brazo articulado que gira sobre la via"""
    M = g.pieza('Estructura'); d = M.lv < 2; X, zp = 3.05, 3.55
    for y in (-5.4, 0, 5.4): pata(M, X, y, S0, zp-.12, .16, .16, c='grisc', dado=.6); M.perfil((X-.6, y, zp-.16), (X+.6, y, zp-.16), .16, .10, 'metal', 'grisc'); d and [M.viga((X, y, zp-.9), (X+s*.5, y, zp-.25), .06, .06, 'metal', 'grisc') for s in (1, -1)]
    pasarela(M, X-.6, X+.6, -5.6, 5.6, zp, c='grisc', baranda='yYX'); M.barandilla([(X-.6, -5.6, zp), (X-.6, -.9, zp)]); M.barandilla([(X-.6, .9, zp), (X-.6, 5.6, zp)]); peldanos(M, (X, 10.9, S0), (X, 5.6, zp), .9, c='grisc')
    # colectores y contador
    for k, (c, z) in enumerate((('rojo', .15), ('verde', .45))): M.tubo([(X+.75, -5.8, z), (X+.75, 1.0+k*.5, z), (X+.75, 1.0+k*.5, zp+1.5-k*.35), (X+.1, .1 if k == 0 else 1.0+k*.5, zp+1.5-k*.35)], .09, 'metal', c, 12, codo=.25); d and [M.caja((X+.65, y-.05, S0), (X+.85, y+.05, z-.08), 'metal', 'griso') for y in (-5, -2)]
    M.caja((X+.35, .75, zp+.02), (X+.60, 1.2, zp+1.15), 'metal', 'rojo', bis=.02); M.rot([(X-.09, 5.2, .9), (X-.09, 3.0, .9), (X-.09, 3.0, 1.5), (X-.09, 5.2, 1.5)], 'gasoleo'); M.caja((X-.085, 2.96, .86), (X-.05, 5.24, 1.54), 'metal', 'grisc'); [M.viga((X-.06, y, S0), (X-.06, y, 1.5), .06, .06, 'metal', 'grisc') for y in (3.2, 5.0)]
    B = g.pieza('Brazo', (X, 0, zp+1.1)); o = V((X, 0, zp+1.45)); B.cil((X, 0, zp), (X, 0, zp+1.75), .10, 'metal', 'aluminio', n=12); B.cil((X, 0, zp+1.45), (X, 0, zp+1.75), .16, 'metal', 'amarillo', n=14)
    B.tubo([(X, 0, zp+1.45), (X, X, zp+1.45)], .075, 'metal', 'aluminio', 10); B.viga((X, 0, zp+1.75), (X, X*.7, zp+1.5), .04, .04, 'metal', 'aluminio'); B.viga((X, -1.0, zp+1.45), (X, 0, zp+1.45), .08, .08, 'metal', 'amarillo'); B.caja((X-.18, -1.35, zp+1.28), (X+.18, -.95, zp+1.62), 'metal', 'amarillo', bis=.03); B.cil((X, X, zp+1.5), (X, X, zp+1.0), .10, 'metal', 'griso', n=12); B.cil((X, X, zp+1.1), (X, X, 4.35), .07, 'metal', 'aluminio', n=12); B.torno((X, X, 4.42), (0, 0, -1), [(.17, 0), (.20, .05), (.14, .10)], 'metal', 'gomma', 14)
    g.gira('Brazo', 'Brazo_girar', 'z', [(0, 0), (4., 90)])
    P = g.pieza('Pasarela', (X-.6, 0, zp)); P.caja((X-.62, -.8, zp), (X-.55, .8, zp+1.5), 'rejilla', eje=(0, 1, 0)); [P.viga((X-.585, s*.8, zp), (X-.585, s*.8, zp+1.55), .07, .05, 'metal', 'amarillo') for s in (1, -1)]; P.viga((X-.585, -.8, zp+1.52), (X-.585, .8, zp+1.52), .05, .05, 'metal', 'amarillo'); g.gira('Pasarela', 'Pasarela_bajar', 'y', [(0, 0), (3., -84)])
    L = g.pieza('Lampara')
    for y in (-5.4, 5.4): M.cil((X+.6, y, zp), (X+.6, y, zp+3.4), .05, 'metal', 'grisc', n=10); pantalla(M, L, (X-.1, y, zp+3.2), .24, brazo=(X+.6, y, zp+3.4))
    g.nodo('Carga', (0, 0, 4.30))
def deposito_combustible(g):
    """tanque vertical con escalera de caracol y cubeto"""
    M = g.pieza('Estructura'); r, h = 4.5, 8.0; M.torno((0, 0, S0-.1), (0, 0, 1), [(r+.4, 0), (r+.4, .35)], 'hormigon', None, 36); M.torno((0, 0, S0+.25), (0, 0, 1), [(r, 0), (r, h)], 'metal', 'blanco', 36, tapas=False); M.torno((0, 0, S0+.25+h), (0, 0, 1), [(r+.05, -.06), (r+.05, .06), (0, .9)], 'metal', 'blanco', 36)
    if M.lv < 2: [M.torno((0, 0, S0+.25+z), (0, 0, 1), [(r, 0), (r+.012, .01), (r+.012, .05), (r, .06)], 'metal', 'grisc', 36, tapas=False) for z in (2, 4, 6)]
    n = 42 if M.lv < 2 else 10; z0, z1 = S0+.3, S0+.25+h; P = lambda i, q: V((q*cos(-i/n*2.6-2.2), q*sin(-i/n*2.6-2.2), z0+(z1-z0)*i/n))
    for i in range(n):
        a, b, c, e = P(i, r+.02), P(i, r+.75), P(i+1, r+.75), P(i+1, r+.02); z = V((0, 0, (c.z-a.z))); q = [a+z, b+z, V((c.x, c.y, b.z+z.z)), V((e.x, e.y, a.z+z.z))]; q = q if (q[1]-q[0]).cross(q[2]-q[1]).z > 0 else q[::-1]; M.cara(q, 'rejilla'); M.cara([p-Z*.03 for p in q[::-1]], 'rejilla')
    bar = [P(i, r+.75) for i in range(0, n+1, 3 if M.lv < 2 else 5)]; M.barandilla(bar, 1.0, paso=9); M.piel([[p+Z*.05, p-Z*.15, p-Z*.15+V((p.x, p.y, 0)).normalized()*.04, p+Z*.05+V((p.x, p.y, 0)).normalized()*.04] for p in bar], 'metal', 'grisc'); M.barandilla([((r-.1)*cos(a), (r-.1)*sin(a), z1+.05) for a in np.linspace(0, 2*pi, 17)], 1.0)
    for y in (-1, 1): M.tubo([(y*.6, -r+.1, .1), (y*.6, -r-1.0, .1), (y*.6, -r-1.0, S0+.1), (y*.6, -7.6, S0+.1)], .11, 'metal', 'rojo' if y > 0 else 'verde', 12, codo=.2); M.lv < 2 and M.torno((y*.6, -r-.75, .28), (0, 0, 1), [(.02, 0), (.02, .16), (.14, .17), (.14, .19)], 'metal', 'amarillo', 14)
    k = 7.2; M.muro((-k, -k), (k, -k), S0-.2, S0+.8, .2, 'hormigon', puntas=False); M.muro((k, -k), (k, k), S0-.2, S0+.8, .2, 'hormigon', puntas=False); M.muro((k, k), (-k, k), S0-.2, S0+.8, .2, 'hormigon', puntas=False); M.muro((-k, k), (-k, -k), S0-.2, S0+.8, .2, 'hormigon', puntas=False); M.cara([(-k, -k, S0+.02), (k, -k, S0+.02), (k, k, S0+.02), (-k, k, S0+.02)], 'hormigon', 'grisc'); M.cara([(-k, k, S0-.2), (k, k, S0-.2), (k, -k, S0-.2), (-k, -k, S0-.2)], 'hormigon')
    M.rot([(-1.6, -r-.03, 4.4), (1.6, -r-.03, 4.4), (1.6, -r-.03, 5.25), (-1.6, -r-.03, 5.25)], 'gasoleo'); M.caja((-1.63, -r-.01, 4.37), (1.63, -r+.35, 5.28), 'metal', 'grisc')
def foso(g):
    """parrilla de descarga: sustituye al balasto de 6 m de via; el grano o el carbon cae entre los carriles"""
    M = g.pieza('Estructura'); G = ANCHO/2; M.caja((-2.25, 0, S0-.05), (2.25, 6, -.21), 'hormigon', caras='xXyYz'); h = -.02
    for a, b in ((-G+.10, G-.10), (G+.12, 2.2), (-2.2, -G-.12)): M.cara([(a, .3, h), (b, .3, h), (b, 5.7, h), (a, 5.7, h)], 'rejilla', eje=(0, 1, 0)); M.caja((a, .3, -.21), (b, 5.7, h), 'metal', 'griso', caras='xXyY')
    [M.caja((-2.25, y0, -.21), (2.25, y1, h-.001), 'hormigon', caras='yYZ') for y0, y1 in ((0, .3), (5.7, 6))]
    for s in (1, -1): M.caja((min(s*2.2, s*2.25), .3, -.21), (max(s*2.2, s*2.25), 5.7, h), 'hormigon', caras='xXZ'); M.caja((s*EJE_CARRIL-.13, .3, -.21), (s*EJE_CARRIL+.13, 5.7, -.161), 'metal', 'griso', caras='Z'); M.lv < 2 and [M.caja((s*x-.03, .3, h), (s*x+.03, 5.7, h+.012), 'metal', 'amarillo', caras='xXyYZ') for x in [2.12]]
    g.nodo('Carga', (0, 3, -.05))

# ================= MUELLES Y RAMPAS =================
def muelle(L, ancho, tope=False):
    def f(g):
        """muelle de hormigon a 1,20 m. Origen en el eje de la via; corre hacia +y"""
        M = g.pieza('Muelle'); x0, x1 = MX, MX+ancho; M.caja((x0+.06, 0, S0-.2), (x1, L, MU-.18), 'hormigon', caras='xXyY', mundo=True); M.caja((x0, 0, MU-.18), (x1, L, MU), 'hormigon', caras='xXyY', mundo=True); M.cara([(x0+.06, L, MU-.18), (x0+.06, 0, MU-.18), (x0, 0, MU-.18), (x0, L, MU-.18)], 'hormigon'); M.cara([(x0+.35, 0, MU), (x1, 0, MU), (x1, L, MU), (x0+.35, L, MU)], 'asfalto', 'grisc', mundo=True); M.cara([(x0+.12, 0, MU), (x0+.35, 0, MU), (x0+.35, L, MU), (x0+.12, L, MU)], 'metal', 'amarillo'); M.cara([(x0, 0, MU), (x0+.12, 0, MU), (x0+.12, L, MU), (x0, L, MU)], 'metal', 'griso')
        M.cara([(x0, L, S0-.2), (x1, L, S0-.2), (x1, 0, S0-.2), (x0, 0, S0-.2)], 'hormigon')
        if M.lv < 2: [M.caja((x0+.0, y-.15, MU-.75), (x0+.07, y+.15, MU-.22), 'metal', 'gomma', bis=.01) for y in np.arange(1, L, 2)]
    return f
def muelle_rampa(g):
    """rampa de acceso al muelle: 12 m, del terreno a 1,20 m; termina donde empieza el muelle (y = 0) y baja hacia -y"""
    M = g.pieza('Muelle'); x0, x1, L = MX, MX+4.5, 13.; zz = S0+.02; M.cara([(x0, -L, zz), (x1, -L, zz), (x1, 0, MU), (x0, 0, MU)], 'asfalto', 'grisc'); q = [(0, S0-.2), (0, MU), (-L, zz), (-L, S0-.2)]; M.cara([(x0, *q[k]) for k in (3, 2, 1, 0)], 'hormigon'); M.cara([(x1, *q[k]) for k in (0, 1, 2, 3)], 'hormigon'); M.cara([(x1, 0, S0-.2), (x0, 0, S0-.2), (x0, 0, MU), (x1, 0, MU)], 'hormigon'); M.cara([(x0, -L, S0-.2), (x1, -L, S0-.2), (x1, -L, zz), (x0, -L, zz)], 'hormigon'); M.cara([(x0, 0, S0-.2), (x1, 0, S0-.2), (x1, -L, S0-.2), (x0, -L, S0-.2)], 'hormigon')
    k = (MU-zz)/L; M.barandilla([(x1-.1, -L*.75, MU-L*.75*k), (x1-.1, 0, MU)])
def rampa_testera(g):
    """rampa de cabeza: al final de la via, para subir vehiculos por el testero de las plataformas. El tren llega desde -y y toca los topes en y = 0"""
    M = g.pieza('Rampa'); W, L, h = 2.1, 17., 1.20; y0 = .35; zz = S0+.02
    perf = [(y0, S0-.3), (y0, h), (y0+3, h), (y0+L, zz), (y0+L, S0-.3)]; M.prisma(perf, 'x', -W, W, 'hormigon'); M.cara([(-W+.05, y0+.4, h+.004), (W-.05, y0+.4, h+.004), (W-.05, y0+3, h+.004), (-W+.05, y0+3, h+.004)], 'asfalto'); k = (h-zz)/(L-3); M.cara([(-W+.05, y0+3, h+.004), (W-.05, y0+3, h+.004), (W-.05, y0+L-.1, zz+.1*k+.004), (-W+.05, y0+L-.1, zz+.1*k+.004)], 'asfalto'); M.cara([(-W, y0, h+.005), (W, y0, h+.005), (W, y0+.4, h+.005), (-W, y0+.4, h+.005)], 'metal', 'amarillo')
    for s in (1, -1):
        M.torno((s*.975, y0, 1.03), (0, -1, 0), [(.12, 0), (.12, .20), (.15, .21), (.155, .30), (.14, .35)], 'metal', 'griso', 18)
        M.caja((s*W-(.24 if s > 0 else 0), y0+.4, h), (s*W+(0 if s > 0 else .24), y0+3, h+.18), 'metal', 'amarillo'); q = [(s*W, y0+3), (s*W-s*.24, y0+3), (s*W-s*.24, y0+L-1), (s*W, y0+L-1)]; z = lambda y: h-(y-y0-3)*k; M.piel([[(q[0][0], y, z(y)), (q[1][0], y, z(y)), (q[1][0], y, z(y)+.18), (q[0][0], y, z(y)+.18)] for y in (y0+3, y0+L-1)], 'metal', 'amarillo')
        P = g.pieza(f'Plancha_{1 if s > 0 else 2}', (s*.95, y0+.35, h+.03)); P.caja((s*.95-.38, y0+.10, h+.01), (s*.95+.38, y0+1.2, h+.05), 'metal', 'griso'); g.mueve(f'Plancha_{1 if s > 0 else 2}', 'Planchas_poner', [(0, (0, 0, 0)), (2., (0, -1.05, .04))])
    g.nodo('Via_A', (0, 0, 0), 180); g.nodo('Carga', (0, y0, h))
def rampa_automoviles(g):
    """rampa de dos alturas para cargar los portaautomoviles por el testero: el tablero sube del piso de abajo al de arriba. El tren llega desde -y"""
    M = g.pieza('Estructura'); d = M.lv < 2; W, y0, L = 1.55, .9, 16.; zb, za = 1.22, 2.81; z0 = S0+.02; h0 = .0
    M.prisma([(y0+L, S0-.3), (y0+L, h0), (y0+L+5.5, z0), (y0+L+5.5, S0-.3)], 'x', -W-.1, W+.1, 'hormigon')
    for s in (1, -1):
        for y in (y0+.5, y0+2.2): pata(M, s*2.0, y, S0, 5.2, .20, .20, c='azul', dado=.7)
        M.perfil((s*2.0, y0+.4, 5.2), (s*2.0, y0+2.3, 5.2), .2, .16, 'metal', 'azul'); d and M.viga((s*2.0, y0+.5, S0+.4), (s*2.0, y0+2.2, 2.2), .08, .05, 'metal', 'azul', (1, 0, 0)); d and M.viga((s*2.0, y0+.5, 5.0), (s*2.0, y0+2.2, 3.2), .08, .05, 'metal', 'azul', (1, 0, 0)); M.torno((s*.975, y0-.55, 1.03), (0, -1, 0), [(.12, 0), (.12, .20), (.20, .22), (.21, .3), (.19, .35)], 'metal', 'griso', 18)
    M.perfil((-2.0, y0+1.35, 5.2), (2.0, y0+1.35, 5.2), .26, .2, 'metal', 'azul'); M.caja((-.4, y0+1.1, 5.3), (.4, y0+1.7, 5.75), 'metal', 'gris', bis=.02); M.caja((-1.35, y0-.55, .78), (1.35, y0-.35, 1.28-.12), 'hormigon'); M.caja((-1.35, y0-.35, S0-.2), (1.35, y0+.1, 1.10), 'hormigon')
    R = g.pieza('Tablero', (0, y0+L, h0)); al = math.atan2(zb-h0, L+.7); u = V((0, -cos(al), sin(al))); n = V((0, sin(al), cos(al))); o = V((0, y0+L, h0)); Lr = (L+.7)/cos(al)
    for s in (1, -1):
        R.piel([[o+u*t+V((s*x, 0, 0))+n*z for x, z in ((.45, -.04), (1.35, -.04), (1.35, 0), (.45, 0))] for t in (0, Lr)], 'rejilla'); R.perfil(o+u*0+V((s*1.42, 0, 0))-n*.12, o+u*Lr+V((s*1.42, 0, 0))-n*.12, .36, .14, 'metal', 'amarillo', n); R.barandilla([o+u*.3+V((s*1.5, 0, 0))+n*.05, o+u*(Lr-.9)+V((s*1.5, 0, 0))+n*.05], .9, 'metal', 'amarillo')
    for i in range(12 if d else 0): R.viga(o+u*(.3+i*1.4)+V((-1.4, 0, 0))-n*.12, o+u*(.3+i*1.4)+V((1.4, 0, 0))-n*.12, .10, .08, 'metal', 'amarillo')
    al2 = math.atan2(za-h0, L+.7); g.gira('Tablero', 'Tablero_subir', 'x', [(0, 0), (6., -math.degrees(al2-al))]); g.nodo('Via_A', (0, 0, 0), 180); g.nodo('Carga', (0, 0, zb))

# ================= GRUAS =================
def grua_portico(g):
    """portico de contenedores sobre carriles: 20 m entre patas, con carro, cables y marco de agarre. Origen en el eje de la primera via, en el centro"""
    lv = g.lv; d = lv < 2; xa, xb, H, by = -3.6, 16.4, 12.0, 4.2; P = g.pieza('Portico', (0, 0, S0+.1)); zr = S0+.14
    for x in (xa, xb):
        for s in (1, -1):
            P.viga((x, s*by, zr+.95), (x, s*2.3, H), .55, .45, 'metal', 'amarillo', (0, 1, 0), .02); P.caja((x-.28, s*by-1.1, zr+.45), (x+.28, s*by+1.1, zr+1.0), 'metal', 'amarillo', bis=.02)
            for k in (-.65, .65): P.cil((x-.09, s*by+k, zr+.30), (x+.09, s*by+k, zr+.30), .30, 'metal', 'griso', n=18); d and [P.caja((x+a-.02, s*by+k-.12, zr+.2), (x+a+.02, s*by+k+.12, zr+.5), 'metal', 'amarillo') for a in (-.16, .16)]
            P.caja((x-.35, s*(by+1.1)-.12, zr+.15), (x+.35, s*(by+1.1)+.12, zr+.6), 'metal', 'gomma')
        P.viga((x, -by, zr+1.25), (x, by, zr+1.25), .40, .50, 'metal', 'amarillo', bis=.02); P.viga((x, -2.3, H-.2), (x, 2.3, H-.2), .45, .5, 'metal', 'amarillo', bis=.02)
    for s in (1, -1): P.viga((xa-1.2, s*1.75, H+.55), (xb+1.2, s*1.75, H+.55), .55, 1.1, 'metal', 'amarillo', bis=.02); P.viga((xa-1.2, s*1.75, H+1.14), (xb+1.2, s*1.75, H+1.14), .08, .08, 'metal', 'griso')
    for x in (xa-1.2, xb+1.2): P.viga((x, -1.95, H+.55), (x, 1.95, H+.55), .3, .9, 'metal', 'amarillo')
    pasarela(P, xa-1.0, xb+1.0, 2.05, 2.95, H+.95, c='amarillo', baranda='xXY', cb='gris'); P.caja((xb-.5, by-3.3, zr+1.6), (xb+.7, by-1.9, zr+3.3), 'metal', 'gris', bis=.02); P.escalera(xb+.28, -1.2, zr+1.5, H+1.0, (1, 0), aros=True)
    P.rot([(4.2, -2.03, H+.20), (8.6, -2.03, H+.20), (8.6, -2.03, H+.92), (4.2, -2.03, H+.92)], 'mercancias')
    C = g.pieza('Carro', (0, 0, H+1.2), 'Portico'); zc = H+1.2
    for s in (1, -1): C.viga((-1.6, s*1.75, zc+.22), (1.6, s*1.75, zc+.22), .30, .30, 'metal', 'gris'); [C.cil((x, s*1.75-.06, zc+.16), (x, s*1.75+.06, zc+.16), .16, 'metal', 'griso', n=12) for x in (-1.2, 1.2)]
    [C.viga((x, -1.75, zc+.25), (x, 1.75, zc+.25), .25, .28, 'metal', 'gris') for x in (-1.4, 1.4)]; C.cil((-.2, -1.0, zc+.75), (-.2, 1.0, zc+.75), .36, 'metal', 'griso', n=18); C.caja((-1.2, -.6, zc+.38), (-.75, .6, zc+1.1), 'metal', 'azul', bis=.02); C.caja((.6, -.9, zc+.38), (1.3, .2, zc+1.2), 'metal', 'gris', bis=.02)
    # cabina colgada del carro
    W = g.pieza('Ventanas', (0, 0, H+1.2), 'Carro'); cx, cy = 2.4, -1.0; C.caja((cx-.75, cy-.75, H-2.45), (cx+.75, cy+.75, H-2.35), 'metal', 'amarillo'); C.caja((cx-.78, cy-.78, H-.45), (cx+.78, cy+.78, H-.35), 'metal', 'amarillo'); [C.viga((cx+i*.72, cy+j*.72, H-2.4), (cx+i*.72, cy+j*.72, H-.4), .07, .07, 'metal', 'amarillo') for i in (1, -1) for j in (1, -1)]; W.caja((cx-.70, cy-.70, H-2.35), (cx+.70, cy+.70, H-.45), 'M_Ventana'); C.viga((cx, cy, H-.4), (cx, cy, zc+.2), .25, .25, 'metal', 'gris'); C.viga((1.4, cy, zc+.2), (cx+.1, cy, zc+.2), .2, .2, 'metal', 'gris')
    # marco de agarre para 20 y 40 pies y sus cables: los cables se estiran con la escala vertical
    ze = 9.0; E = g.pieza('Agarre', (0, 0, ze), 'Carro'); [E.viga((sx*1.05, -3.0, ze+.28), (sx*1.05, 3.0, ze+.28), .14, .24, 'metal', 'rojo') for sx in (1, -1)]; [E.viga((-1.2, y, ze+.2), (1.2, y, ze+.2), .18, .26, 'metal', 'rojo') for y in (-2.95, 2.95)]; [E.viga((-1.1, y, ze+.28), (1.1, y, ze+.28), .20, .22, 'metal', 'rojo') for y in (-1.0, 1.0)]; E.caja((-.45, -.55, ze+.38), (.45, .55, ze+.75), 'metal', 'gris', bis=.02)
    [E.cil((sx*1.13, sy*2.93, ze+.12), (sx*1.13, sy*2.93, ze-.06), .035, 'metal', 'aluminio', n=8) for sx in (1, -1) for sy in (1, -1)]; [E.cil((sx*.8, sy*1.0, ze+.38), (sx*.8, sy*1.0, ze+.62), .14, 'metal', 'gris', n=12) for sx in (1, -1) for sy in (1, -1)]
    K = g.pieza('Cables', (0, 0, zc+.4), 'Carro'); [K.cil((sx*.8, sy*1.0, ze+.55), (sx*.8, sy*1.0, zc+.4), .014, 'metal', 'griso', n=4, tapas=False) for sx in (1, -1) for sy in (1, -1)]
    g.mueve('Portico', 'Portico_mover', [(0, (0, 0, 0)), (8., (0, 12, 0))]); g.mueve('Carro', 'Carro_mover', [(0, (0, 0, 0)), (6., (12., 0, 0))]); g.mueve('Agarre', 'Agarre_bajar', [(0, (0, 0, 0)), (6., (0, 0, 3.80-ze))]); g.nodo('Carga', (0, 0, ze), 0, 'Agarre')
    L = g.pieza('Lampara', (0, 0, S0+.1), 'Portico'); [foco(P, L, (x, s*1.75, H-.15), (.25 if x < 5 else -.25, 0, -1), .2) for x in (1.5, 11.5) for s in (1, -1)]
def grua_via(g):
    """6 m de camino de rodadura de la grua portico: un carril sobre su viga de hormigon. Origen en el eje de ese carril; corre hacia +y"""
    M = g.pieza('Via'); M.caja((-.45, 0, S0-.3), (.45, 6, S0), 'hormigon', mundo=True); h = [(.070, .0), (.070, .02), (.012, .03), (.012, .10), (.035, .105), (.035, .14)] if M.lv < 2 else [(.05, 0), (.035, .14)]; p = [(x, S0+z) for x, z in h]; p += [(-x, z) for x, z in p[::-1]]; T = ['oxido']*len(p); M.piel([[(x, y, z) for x, z in p] for y in (0, 6)], T); M.cara([(-.03, 0, S0+.1405), (.03, 0, S0+.1405), (.03, 6, S0+.1405), (-.03, 6, S0+.1405)], 'metal', 'grisc')
    if M.lv == 0: [M.caja((-.13, y-.1, S0), (.13, y+.1, S0+.015), 'oxido', caras='xXyYZ') for y in np.arange(.5, 6, 1.)]
def puente_grua(g):
    """nave abierta de acero con puente grua para bobinas, chapas, vigas y carriles. La via pasa por dentro, junto a los pilares de la izquierda"""
    M = g.pieza('Estructura'); lv = M.lv; d = lv < 2; xa, xb, Y, zv, zt = -2.9, 13.5, 12., 7.6, 9.6
    for y in (-12, -4, 4, 12):
        for x in (xa, xb): pata(M, x, y, S0, zt, .26, .42, c='azul', dado=1.0); s = 1 if x == xa else -1; M.perfil((x, y, zv-.45), (x+s*.55, y, zv-.45), .30, .2, 'metal', 'azul')
        celosia(M, (xa, y, zt+.55), (xb, y, zt+.55), .3, 1.1, 1.65, c='azul', e=.10, caras=2)
    for x, s in ((xa, 1), (xb, -1)):
        M.perfil((x+s*.42, -Y, zv), (x+s*.42, Y, zv), .60, .24, 'metal', 'azulc', e=.02); M.viga((x+s*.42, -Y, zv+.34), (x+s*.42, Y, zv+.34), .06, .07, 'metal', 'griso'); M.perfil((x, -Y, zt), (x, Y, zt), .2, .16, 'metal', 'azul')
        for y in (-12, 4): M.viga((x, y, S0+.4), (x, y+8, zv-.5), .10, .05, 'metal', 'azul', (1, 0, 0)); M.viga((x, y+8, S0+.4), (x, y, zv-.5), .10, .05, 'metal', 'azul', (1, 0, 0))
    m = (xa+xb)/2; dos_aguas(M, xa-.3, xb+.3, -Y, Y, zt+1.15, 1.4, .6, .06, 'chapa', 'grisc', 'metal', 'gris'); [M.perfil((xa+(xb-xa)*t, -Y, zt+1.13+1.3*(1-abs(2*t-1))), (xa+(xb-xa)*t, Y, zt+1.13+1.3*(1-abs(2*t-1))), .12, .08, 'metal', 'azul') for t in (.12, .3, .5, .7, .88)] if d else None
    M.caja((2.3, -Y, S0-.2), (xb-.6, Y, S0+.02), 'hormigon', mundo=True)
    # cunas de madera para bobinas y durmientes para barras
    for y in (-10.2, -7.6, -5.0): [M.prisma([(y+s*.35, S0+.02), (y+s*.80, S0+.02), (y+s*.80, S0+.34)], 'x', 4.0, 11.6, 'madera', 'madera') for s in (1, -1)]
    for x in (4.2, 6.6, 9.0, 11.4): M.caja((x-.12, -1.5, S0+.02), (x+.12, 10.5, S0+.24), 'madera', 'madera')
    B = g.pieza('Puente', (0, 0, zv)); zb = zv+.40
    for s in (1, -1): B.viga((xa+.42, s*1.1, zb+.55), (xb-.42, s*1.1, zb+.55), .36, .80, 'metal', 'amarillo', bis=.015); B.viga((xa+.42, s*1.1, zb+.98), (xb-.42, s*1.1, zb+.98), .05, .06, 'metal', 'griso')
    for x in (xa+.42, xb-.42): B.viga((x, -1.7, zb+.28), (x, 1.7, zb+.28), .26, .40, 'metal', 'amarillo', bis=.015); [B.cil((x-.05, y, zb+.14), (x+.05, y, zb+.14), .17, 'metal', 'griso', n=14) for y in (-1.4, 1.4)]
    pasarela(B, xa+.7, xb-.7, 1.35, 2.0, zb+.55, c='amarillo', baranda='xXY', cb='gris'); B.rot([(3.2, -1.285, zb+.24), (7.4, -1.285, zb+.24), (7.4, -1.285, zb+.88), (3.2, -1.285, zb+.88)], 'mercancias')
    C = g.pieza('Carro', (0, 0, zb+1.0), 'Puente'); zc = zb+1.0; C.caja((-.75, -1.25, zc+.10), (.75, 1.25, zc+.24), 'metal', 'gris'); C.cil((0, -.75, zc+.50), (0, .75, zc+.50), .24, 'metal', 'griso', n=16); C.caja((.30, -.9, zc+.24), (.7, -.1, zc+.72), 'metal', 'azul', bis=.02); [C.cil((x, s*1.1-.05, zc+.08), (x, s*1.1+.05, zc+.08), .12, 'metal', 'griso', n=12) for x in (-.5, .5) for s in (1, -1)]
    zg = 6.2; K = g.pieza('Cables', (0, 0, zc+.4), 'Carro'); [K.cil((a, b, zg+.55), (a, b, zc+.4), .012, 'metal', 'griso', n=4, tapas=False) for a in (-.14, .14) for b in (-.12, .12)]
    H = g.pieza('Gancho', (0, 0, zg), 'Carro'); H.caja((-.24, -.2, zg+.18), (.24, .2, zg+.62), 'metal', 'amarillo', bis=.03); H.cil((0, 0, zg-.02), (0, 0, zg+.2), .05, 'metal', 'griso', n=10); H.viga((0, -1.9, zg-.12), (0, 1.9, zg-.12), .14, .22, 'metal', 'amarillo')
    for s in (1, -1): H.tubo([(0, s*1.7, zg-.2), (0, s*1.7, zg-.45), (0, s*1.7+.09, zg-.55), (0, s*1.7, zg-.65), (0, s*1.7-.10, zg-.56)], .028, 'metal', 'griso', 8)
    g.mueve('Puente', 'Puente_mover', [(0, (0, 0, 0)), (8., (0, 9, 0))]); g.mueve('Carro', 'Carro_mover', [(0, (0, 0, 0)), (6., (9., 0, 0))]); g.mueve('Gancho', 'Gancho_bajar', [(0, (0, 0, 0)), (4., (0, 0, -1.65))]); g.nodo('Carga', (0, 0, zg-.65), 0, 'Gancho'); L = g.pieza('Lampara'); [pantalla(M, L, (m+k, y, zt+.1), .3) for y in (-8, 0, 8) for k in (-3.5, 3.5)]
def grua_pinza(g):
    """grua fija con pinza para troncos y chatarra. Origen en el eje de la via; el pedestal, a 5 m"""
    M = g.pieza('Base'); d = M.lv < 2; X = 5.0; M.caja((X-1.3, -1.3, S0-.4), (X+1.3, 1.3, S0+.25), 'hormigon', bis=.05); M.torno((X, 0, S0+.25), (0, 0, 1), [(.85, 0), (.85, .06), (.48, .10), (.48, 3.6), (.70, 3.65), (.70, 3.8)], 'metal', 'amarillo', 22); M.escalera(X+.48, 0, S0+.25, 3.2, (1, 0)); z = S0+4.05
    T = g.pieza('Torreta', (X, 0, z)); T.caja((X-1.0, -.95, z), (X+1.5, .95, z+.25), 'metal', 'griso', bis=.02); T.caja((X+.5, -.9, z+.25), (X+1.75, .9, z+1.35), 'metal', 'amarillo', bis=.05); T.viga((X-.2, -.35, z+.2), (X+.1, -.35, z+1.5), .10, .5, 'metal', 'amarillo', (1, 0, 0)); T.viga((X-.2, .35, z+.2), (X+.1, .35, z+1.5), .10, .5, 'metal', 'amarillo', (1, 0, 0))
    W = g.pieza('Ventanas', (X, 0, z), 'Torreta'); W.caja((X-1.35, .62, z+.35), (X-.25, 1.62, z+1.95), 'M_Ventana'); T.caja((X-1.40, .57, z+.15), (X-.2, 1.67, z+.36), 'metal', 'amarillo'); T.caja((X-1.40, .57, z+1.92), (X-.2, 1.67, z+2.02), 'metal', 'amarillo'); [T.viga((x, y, z+.3), (x, y, z+1.95), .07, .07, 'metal', 'amarillo') for x in (X-1.35, X-.25) for y in (.62, 1.62)]; T.viga((X-.6, 1.1, z+.1), (X-.6, .6, z+.1), .3, .16, 'metal', 'griso')
    # pluma y antebrazo; en reposo apuntan a lo largo de la via, fuera del galibo
    p0 = V((X-.05, 0, z+1.4)); p1 = p0+V((0, 4.4, 3.2)); p2 = p1+V((0, 2.6, -2.0)); P = g.pieza('Pluma', p0, 'Torreta'); P.viga(p0, p0+(p1-p0)*.55+Z*.25, .30, .42, 'metal', 'amarillo', bis=.02); P.viga(p0+(p1-p0)*.5+Z*.25, p1, .28, .36, 'metal', 'amarillo', bis=.02); P.cil(p0+V((-.3, 0, 0)), p0+V((.3, 0, 0)), .12, 'metal', 'griso', n=12)
    for s in (1, -1): a, b = V((X+s*.24, .55, z+.35)), p0+(p1-p0)*.45+V((s*.24, 0, .1)); m = a+(b-a)*.55; P.cil(a, m, .085, 'metal', 'griso', n=10); P.cil(m, b, .05, 'metal', 'aluminio', n=10)
    A = g.pieza('Antebrazo', p1, 'Pluma'); A.viga(p1-(p2-p1)*.12, p2, .24, .30, 'metal', 'amarillo', bis=.02); A.cil(p1+V((-.24, 0, 0)), p1+V((.24, 0, 0)), .11, 'metal', 'griso', n=12); d and A.cil(p1-(p2-p1)*.1+Z*.12, p1-(p1-p0)*.35+Z*.42, .06, 'metal', 'aluminio', n=10)
    q = p2-Z*.75; N = g.pieza('Pinza', p2, 'Antebrazo'); N.cil(p2, p2-Z*.45, .06, 'metal', 'griso', n=10); N.torno(p2-Z*.4, (0, 0, -1), [(.16, 0), (.2, .05), (.2, .35), (.12, .4)], 'metal', 'amarillo', 14)
    for s in (1, -1):
        for x in (-.28, .28): N.piel([[q+V((x+i*.04, s*(r+j*.05)*sin(a), -(r+j*.05)*(1-cos(a))*1.1)) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for r, a in ((.75, .35), (.75, .9), (.75, 1.5), (.75, 2.1), (.72, 2.6))], 'metal', 'griso')
        N.viga(q+V((-.32, s*.72, -.7)), q+V((.32, s*.72, -.7)), .06, .10, 'metal', 'griso')
    g.gira('Torreta', 'Grua_girar', 'z', [(0, 0), (5., 90)]); g.nodo('Carga', p2-Z*1.6, 0, 'Pinza')
def troncos(largo, capas, base, sem):
    def f(g):
        """pila de troncos entre estacas, cruzada o a lo largo segun se coloque: los troncos van a lo largo de y"""
        M = g.pieza('Troncos'); r = np.random.default_rng(sem); lv = M.lv; R = .17; z = S0+.16; n = base
        for k in range(capas):
            for i in range(n):
                x = (i-(n-1)/2)*R*2.02+float(r.uniform(-.01, .01)); q = R*float(r.uniform(.86, 1.02)); dy = float(r.uniform(-.12, .12)); t = float(r.uniform(.75, 1)); s = 9 if lv == 0 else 6 if lv == 1 else 4
                a = [(x+q*cos(2*pi*j/s+k), z+q*sin(2*pi*j/s+k)) for j in range(s)]; M.piel([[(u, y, w) for u, w in a] for y in (-largo/2+dy, largo/2+dy)], 'corteza', (t, t, t), tapas=False)
                for y, sg in ((-largo/2+dy, -1), (largo/2+dy, 1)): p = [(u, y, w) for u, w in a]; p = p[::-1] if sg > 0 else p; M._cara(p, [uv_rot('tronco', .5+.46*(v[0]-x)/q, .5+.46*(v[2]-z)/q) for v in p], 'rot', (t, t, t), True)
            z += R*1.76; n -= 1
        W = base*R*2.02/2
        for y in (-largo*.3, largo*.3):
            M.caja((-W-.35, y-.12, S0-.05), (W+.35, y+.12, S0), 'madera', 'marron')
            for s in (1, -1): M.perfil((s*(W+.12), y, S0), (s*(W+.12), y, S0+capas*R*1.3), .12, .12, 'oxido', None, (0, 1, 0))
    return f
def chatarra(g):
    M = g.pieza('Chatarra'); r = np.random.default_rng(5)
    with M.en((0, 0, S0)): M.monton(3.4, 4.2, 1.9, 'oxido', None, 20, 4, 3, .08)
    for i in range((90, 40, 8)[M.lv]):
        a, q = float(r.uniform(0, 6.28)), float(r.uniform(.1, .85)); z = S0+1.9*(1-q**1.15)+float(r.uniform(0, .15)); p = V((3.3*q*cos(a), 4.1*q*sin(a), z)); u = V((float(r.normal()), float(r.normal()), float(r.normal()*.4))).normalized(); L = float(r.uniform(.4, 1.1)); c = ['griso', 'marron', 'azulc', 'rojo', 'gris', 'verdec'][int(r.integers(6))]; k = int(r.integers(3))
        if k == 0: M.viga(p-u*L/2, p+u*L/2, float(r.uniform(.05, .5)), .03, 'metal', c)
        elif k == 1: M.perfil(p-u*L/2, p+u*L/2, .14, .10, 'oxido')
        else: M.cil(p-u*L/2, p+u*L/2, float(r.uniform(.03, .14)), 'metal', c, n=8)

# ================= NAVE DE MERCANCIAS =================
def nave(g):
    """muelle cubierto: almacen de ladrillo con tres portones a la via y marquesina que cubre el vagon. Origen en el eje de la via, en el centro"""
    M = g.pieza('Edificio'); d = M.lv < 2; L, x0, x1, zt = 12.0, 4.6, 14.6, 5.6; b = (x0, x1, -L, L); M.caja((MX+.06, -L-1.2, S0-.3), (x1+.0, L+1.2, MU-.18), 'hormigon', caras='xXyYz', mundo=True); M.caja((MX, -L-1.2, MU-.18), (x1, L+1.2, MU), 'hormigon', mundo=True); M.cara([(MX+.01, -L-1.2, MU+.003), (MX+.30, -L-1.2, MU+.003), (MX+.30, L+1.2, MU+.003), (MX+.01, L+1.2, MU+.003)], 'metal', 'amarillo')
    pu = [-7.6, 0, 7.6]; po = lambda y: (y+L-1.5, y+L+1.5, MU, MU+3.0); hO = [(L-y-1.5, L-y+1.5, MU, MU+3.0) for y in pu]; hE = [po(y) for y in pu]; hS = [(2.0, 3.6, 2.4, 3.9), (6.4, 8.0, 2.4, 3.9)]; hu = {'O': hO, 'E': hE, 'S': hS, 'N': hS}; W = g.pieza('Ventanas')
    caja_muros(M, *b, MU, zt, .3, 'ladrillo', None, hu, cd=None)
    for x in (x0, x1): [M.caja((x-.12, y-.25, MU), (x+.12, y+.25, zt-.1), 'ladrillo', '#e8d8c8') for y in (-L+.25, -3.8, 3.8, L-.25)]
    for k in 'SN': [ventana(M, W, *LADO[k](b), *h, .3, 'verde', 3, 3) for h in hS]
    for y0_, s in ((-L, -1), (L, 1)): M.caja((x0-.1, y0_-(.06 if s < 0 else 0), zt-.25), (x1+.1, y0_+(.06 if s > 0 else 0), zt-.05), 'hormigon')
    dos_aguas(M, x0, x1, -L, L, zt, 2.4, .55, .16, 'teja', None, 'madera', 'marron', 'ladrillo')
    for i, y in enumerate(pu):
        P = g.pieza(f'Puerta_{i+1}', (x0-.14, y, MU)); hoja(P, (x0, L), (0, -1), L-y-1.6, L-y+1.6, MU+.03, MU+3.1, -.14, .06, 'madera', 'verde', 'verde'); g.mueve(f'Puerta_{i+1}', 'Puertas_abrir', [(0, (0, 0, 0)), (3., (0, 3.15 if y < 7 else -3.15, 0))]); M.viga((x0-.12, y-1.7 if y < 7 else y-4.8, MU+3.16), (x0-.12, y+4.8 if y < 7 else y+1.7, MU+3.16), .05, .09, 'metal', 'griso'); hoja(M, (x1, -L), (0, 1), y+L-1.5, y+L+1.5, MU, MU+3.0, .1, .06, 'chapa', 'verde')
    # marquesina en voladizo hasta pasado el eje de la via: 5,25 m de altura libre
    zm = 5.32
    for y in np.linspace(-L+.4, L-.4, 7): M.perfil((x0, y, zm+.02+.10), (-1.6, y, zm+.50), .20, .12, 'metal', 'griso'); d and M.viga((x0-.02, y, 4.15), (x0-1.35, y, zm+.10), .08, .08, 'metal', 'griso')
    M.piel([[(x0-.02, y, zm+.24), (-1.75, y, zm+.62), (-1.75, y, zm+.68), (x0-.02, y, zm+.30)] for y in (-L, L)], 'chapa', 'grisc'); M.viga((-1.75, -L, zm+.58), (-1.75, L, zm+.58), .06, .22, 'metal', 'verde'); M.rot([(-1.785, 3.2, zm+.72), (-1.785, -3.2, zm+.72), (-1.785, -3.2, zm+1.72), (-1.785, 3.2, zm+1.72)], 'mercancias'); M.caja((-1.78, -3.25, zm+.68), (-1.70, 3.25, zm+1.77), 'metal', 'griso')
    peldanos(M, (x1-1.0, -L-3.9, S0), (x1-1.0, -L-1.2, MU), 1.4, 'metal', 'griso'); G_ = g.pieza('Lampara'); [pantalla(M, G_, (3.2, y, zm-.12), .22) for y in (-9, -3.8, 3.8, 9)]
    M.caja((x0+.3, -L+.3, MU+.002), (x1-.3, L-.3, MU+.01), 'hormigon', 'grisc', caras='Z'); g.nodo('Carga', (0, 0, MU))

# ================= BASCULA, GALIBO, CALCES =================
def bascula(g):
    """puente bascula de 18 m con su garita. Va encima de tres modulos de via. Origen en el eje, al principio"""
    M = g.pieza('Estructura'); d = M.lv < 2; G = ANCHO/2; L = 18.; h = -.03
    M.cara([(-G+.1, .2, h), (G-.1, .2, h), (G-.1, L-.2, h), (-G+.1, L-.2, h)], 'metal', 'griso', eje=(0, 1, 0)); M.caja((-G+.1, .2, -.19), (G-.1, L-.2, h), 'metal', 'griso', caras='xXyYz')
    for s in (1, -1):
        a, b = sorted((s*(G+.13), s*1.9)); M.caja((a, .2, -.24), (b, L-.2, h), 'metal', 'griso'); a, b = sorted((s*1.9, s*2.15)); M.caja((a, 0, S0), (b, L, h), 'hormigon', mundo=True); d and [M.cara([(x-.05, .2, h+.003), (x+.05, .2, h+.003), (x+.05, L-.2, h+.003), (x-.05, L-.2, h+.003)], 'metal', 'amarillo') for x in (s*2.02,)]
    for y0, y1 in ((0, .2), (L-.2, L)): M.caja((-G+.1, y0, S0), (G-.1, y1, h), 'hormigon', caras='xXyYZ')
    if M.lv == 0: [M.caja((-.72, y-.01, h), (.72, y+.01, h+.004), 'metal', 'negro', caras='Z') for y in np.arange(3, 17, 3)]
    # garita
    x0, x1, y0, y1 = 2.9, 5.9, 7., 11.; b = (x0, x1, y0, y1); hu = {'O': [(.6, 3.4, .9, 2.0)], 'S': [(.9, 2.1, .9, 2.0)], 'N': [(.4, 1.3, S0+.35, 1.75), (1.8, 2.6, .9, 2.0)]}; caja_muros(M, *b, S0-.2, 2.6, .22, 'ladrillo', None, hu); M.caja((x0-.05, y0-.05, S0-.2), (x1+.05, y1+.05, S0+.3), 'hormigon'); W = g.pieza('Ventanas')
    for k, hs in hu.items():
        for q in hs: ventana(M, W, *LADO[k](b), *q, .22, 'verde', 3 if q[1]-q[0] > 2 else 2, 1) if q[2] > 0 else hoja(M, *LADO[k](b), *q, .08, .05, 'madera', 'verde', cruz=False)
    M.caja((x0-.45, y0-.35, 2.6), (x1+.35, y1+.35, 2.78), 'hormigon', bis=.02); M.caja((x0-.45, y0-.35, 2.78), (x1+.35, y1+.35, 2.82), 'metal', 'griso', caras='xXyYZ'); M.rot([(x0-.47, 10.6, 2.9), (x0-.47, 7.4, 2.9), (x0-.47, 7.4, 3.42), (x0-.47, 10.6, 3.42)], 'bascula'); M.caja((x0-.465, 7.35, 2.82), (x0-.40, 10.65, 3.47), 'metal', 'verde')
    M.rot([(x0-.03, 7.55, 1.0), (x0-.03, 7.05, 1.0), (x0-.03, 7.05, 1.5), (x0-.03, 7.55, 1.5)], 'esfera_bascula'); M.caja((x0-.025, 7.03, .98), (x0+.05, 7.57, 1.52), 'metal', 'griso'); G_ = g.pieza('Lampara'); pantalla(M, G_, (x0-.55, 11.0, 2.35), .2, brazo=(x0-.05, 11.0, 2.55)); M.caja((3.6, 11.0, S0-.1), (5.4, 11.7, S0+.25), 'hormigon')
    g.nodo('Centro', (0, 9, 0))
def galibo_carga(g):
    """portico con el perfil maximo de la carga hecho de tubo colgado: si la carga lo toca, no puede salir"""
    M = g.pieza('Portico'); X, H = 2.75, 5.75
    for s in (1, -1): pata(M, s*X, 0, S0, H, .16, .16, c='grisc', dado=.7); M.viga((s*X, 0, H-1.0), (s*(X-1.0), 0, H-.05), .08, .08, 'metal', 'grisc')
    M.perfil((-X-.1, 0, H), (X+.1, 0, H), .18, .14, 'metal', 'grisc'); P = g.pieza('Perfil', (0, 0, H)); q = [(1.88, .95), (1.88, 3.75), (1.35, 4.50), (.6, 4.72), (0, 4.75)]; q = q+[(-x, z) for x, z in q[-2::-1]]
    for i, (a, b) in enumerate(zip(q, q[1:])):
        n = max(1, round(math.dist(a, b)/.4)) if M.lv < 2 else 1; [P.cil((a[0]+(b[0]-a[0])*k/n, 0, a[1]+(b[1]-a[1])*k/n), (a[0]+(b[0]-a[0])*(k+1)/n, 0, a[1]+(b[1]-a[1])*(k+1)/n), .03, 'metal', 'rojo' if (i+k) % 2 else 'blanco', n=8) for k in range(n)]
    for x, z in ((1.35, 4.5), (-1.35, 4.5), (.6, 4.72), (-.6, 4.72)): P.cil((x, 0, z), (x, 0, H-.09), .012, 'metal', 'griso', n=5)
    for s in (1, -1): [P.cil((s*1.88, 0, z), (s*(X-.08), 0, z), .012, 'metal', 'griso', n=5) for z in (1.2, 3.6)]
def calce_mano(g):
    """calce de hierro que se deja sobre el carril para frenar o inmovilizar un vagon. Origen en el eje del carril, donde apoya la rueda; la rueda llega desde -y"""
    M = g.pieza('Calce'); w = .055; pf = [(-.36, .0), (.17, .0), (.17, .10), (.13, .16), (.06, .125), (.0, .06), (-.06, .025), (-.36, .008)]; M.prisma(pf, 'x', -w, w, 'metal', 'amarillo'); [M.caja((s*(w+.008)-.008, -.34, -.035), (s*(w+.008)+.008, .15, .02), 'metal', 'amarillo') for s in (1, -1)]; M.tubo([(0, .16, .06), (0, .24, .10), (0, .52, .16)], .014, 'metal', 'rojo', 7, codo=.05); M.tubo([(-.06, .52, .16), (.06, .52, .16)], .014, 'metal', 'rojo', 7)
def descarrilador(g):
    """zapata abatible sobre el carril derecho que saca de la via al vagon que se escapa. Origen en el eje de la via"""
    M = g.pieza('Base'); X = EJE_CARRIL; d = M.lv < 2; M.caja((X+.12, -.55, -.19), (X+1.15, -.30, -.15), 'metal', 'griso'); M.caja((X+.12, .30, -.19), (X+1.15, .55, -.15), 'metal', 'griso'); [M.caja((X+.16, y-.04, -.15), (X+.26, y+.04, -.01), 'metal', 'griso') for y in (-.42, .42)]; M.cil((X+.21, -.46, -.05), (X+.21, .46, -.05), .022, 'metal', 'aluminio', n=8)
    Z_ = g.pieza('Zapata', (X+.21, 0, -.05)); Z_.piel([[(X-.055, y, .005), (X+.20, y, .005), (X+.20, y, h*.8), (X-.055, y, h)] for y, h in ((-.40, .02), (-.05, .085), (.40, .085))], 'metal', 'amarillo'); Z_.viga((X-.05, -.35, .06), (X+.16, .38, .13), .035, .10, 'metal', 'rojo')
    P = g.pieza('Palanca', (X+.95, 0, -.10)); o = V((X+.95, 0, -.10)); a = math.radians(-55); u = V((sin(a), 0, cos(a))); P.cil(o-V((0, .3, 0)), o+V((0, .3, 0)), .025, 'metal', 'griso', n=8); P.viga(o, o+u*.95, .035, .02, 'metal', 'blanco', (0, 1, 0)); P.cil(o+u*.45-V((0, .06, 0)), o+u*.45+V((0, .06, 0)), .12, 'metal', 'amarillo', n=16)
    g.gira('Zapata', 'Quitar', 'y', [(0, 0), (1.2, 150)]); g.gira('Palanca', 'Quitar', 'y', [(0, 0), (1.2, 110)])

# ================= ALUMBRADO Y CASETA =================
def torre_luz(g):
    """torre de celosia de 20 m con ocho proyectores"""
    M = g.pieza('Torre'); lv = M.lv; H = 20.; M.caja((-1.1, -1.1, S0-.4), (1.1, 1.1, S0+.25), 'hormigon', bis=.04); w = lambda z: 1.5-(1.5-.7)*(z/H); n = 9 if lv < 2 else 4; zs = [S0+.25+(H)*i/n for i in range(n+1)]; q = lambda z, k: V(((w(z-S0)/2)*(1 if k in (0, 3) else -1), (w(z-S0)/2)*(1 if k < 2 else -1), z))
    for k in range(4):
        M.perfil(q(zs[0], k), q(zs[-1], k), .12, .12, 'metal', 'galva', (1, 0, 0), 'L', .014) if lv == 0 else M.viga(q(zs[0], k), q(zs[-1], k), .09, .09, 'metal', 'galva', (1, 0, 0))
        for i in range(n): a, b = (k, (k+1) % 4) if i % 2 else ((k+1) % 4, k); M.viga(q(zs[i], a), q(zs[i+1], b), .06, .02 if lv < 2 else .05, 'metal', 'galva'); lv == 0 and M.viga(q(zs[i+1], a), q(zs[i+1], b), .05, .02, 'metal', 'galva')
    zt = zs[-1]; pasarela(M, -1.3, 1.3, -1.3, 1.3, zt, c='galva', cb='galva'); M.escalera(w(4)/2+.02, 0, S0+.3, zt, (1, 0), c='galva', aros=True) if lv < 2 else None; L = g.pieza('Lampara')
    for s in (1, -1):
        for y in (-.85, .85): foco(M, L, (s*1.45, y, zt+.75), (s*1, y*.25, -.75), .24, 'grisc'); foco(M, L, (y, s*1.45, zt+.75), (y*.25, s*1, -.75), .24, 'grisc')
def farola(g):
    """poste de hormigon de 9 m con dos faroles, para poner entre vias o junto a un camino"""
    M = g.pieza('Poste'); M.torno((0, 0, S0-.3), (0, 0, 1), [(.16, 0), (.09, 9.3)], 'hormigon', None, 12); L = g.pieza('Lampara'); M.lv < 2 and M.caja((-.10, -.18, .3), (.10, -.10, .75), 'metal', 'gris', bis=.01); zt = S0+8.8
    for s in (1, -1): pantalla(M, L, (s*1.1, 0, zt-.2), .28, 'griso', brazo=(0, 0, zt+.05))
def caseta(g):
    """caseta de maniobras: ladrillo y teja, con estufa, banco y farol. Origen en el eje de la via"""
    M = g.pieza('Edificio'); x0, x1, y0, y1 = 3.2, 6.4, -2.2, 2.2; b = (x0, x1, y0, y1); zt = 2.35; hu = {'O': [(.6, 1.5, S0+.25, 1.6), (2.4, 3.7, .55, 1.6)], 'S': [(1.0, 2.2, .55, 1.6)], 'N': [(1.0, 2.2, .55, 1.6)]}; caja_muros(M, *b, S0-.2, zt, .24, 'revoco', 'crema', hu); W = g.pieza('Ventanas')
    for k, hs in hu.items():
        for q in hs: ventana(M, W, *LADO[k](b), *q, .24, 'verde', 2, 2) if q[2] > 0 else hoja(M, *LADO[k](b), *q, .09, .05, 'madera', 'verde', cruz=False)
    M.caja((x0-.04, y0-.04, S0-.2), (x1+.04, y1+.04, S0+.22), 'piedra')
    dos_aguas(M, x0, x1, y0, y1, zt, .95, .4, .10, 'teja', None, 'madera', 'marron', 'revoco', 'crema', .24); M.caja((x1-.75, .9, zt+.2), (x1-.35, 1.3, zt+1.65), 'ladrillo'); M.caja((x1-.80, .85, zt+1.65), (x1-.30, 1.35, zt+1.73), 'hormigon'); M.cil((x1-.55, 1.1, zt+1.7), (x1-.55, 1.1, zt+2.05), .08, 'metal', 'griso', n=10)
    M.caja((x0-.55, -2.0, S0-.1), (x0-.02, 2.2, S0+.12), 'hormigon'); L = g.pieza('Lampara'); pantalla(M, L, (x0-.45, .55, 2.0), .18, brazo=(x0-.02, .55, 2.05))
    if M.lv < 2: M.caja((x0-.45, -1.9, S0+.50), (x0-.08, -.35, S0+.55), 'madera', 'marron'); [M.caja((x0-.42, y-.03, S0+.1), (x0-.10, y+.03, S0+.5), 'metal', 'griso') for y in (-1.7, -.55)]; [M.viga((x0-.05, 2.35+i*.12, S0), (x0+.12, 2.30+i*.12, S0+1.5), .03, .03, 'madera', 'madera') for i in range(3)]; M.torno((x0+.45, 2.65, S0), (0, 0, 1), [(.28, 0), (.31, .45), (.28, .9)], 'metal', 'azul', 14)
def monton_granel(rx, ry, h, c, tira='grava'):
    def f(g):
        M = g.pieza('Monton')
        with M.en((0, 0, S0-.03)): M.monton(rx, ry, h, tira, c, 30, 7, 4, .06)
    return f

F = lambda nombre, tipo, notas, **k: {'nombre': nombre, 'tipo': tipo, **k, 'notas': notas}
MODELOS = {
 'Cargadero_Carbon': (cargadero_carbon, F('Cargadero de carbón, balasto y mineral', 'cargadero', 'Tolva elevada a caballo de la vía, alimentada por una cinta que sube desde la derecha. El tren pasa por debajo; altura libre, 5,5 m. No vale en vías con catenaria. Medidas supuestas.', lado='derecha', operacion='carga', mercancias=['carbon', 'balasto', 'mineral'], punto_carga_m=[0, 5.5, 0], animaciones={'Compuerta_abrir': 1.5}, luces=['Lampara'])),
 'Cargadero_Arrabio': (cargadero_arrabio, F('Nave de colada de arrabio', 'cargadero', 'Un mezclador guarda el arrabio del alto horno y lo vierte en el torpedo por un canal que bascula. El tren pasa por debajo; altura libre, 5,3 m. No vale en vías con catenaria. Medidas supuestas.', lado='derecha', operacion='carga', mercancias=['arrabio'], punto_carga_m=[0, 5.85, 0], animaciones={'Canal_bascular': 2.0}, luces=['Lampara', 'Ventanas'])),
 'Silo_Grano': (silo_grano, F('Silo de cereal y abono', 'cargadero', 'El tubo baja hasta 15 cm por encima de la boca de las tolvas TT5 y TT8. No vale en vías con catenaria. Medidas supuestas, inspiradas en los silos de la red nacional.', lado='derecha', operacion='carga', mercancias=['grano', 'abono'], punto_carga_m=[0, 4.4, 0], animaciones={'Tubo_bajar': 4.0}, luces=['Lampara', 'Ventanas'])),
 'Silo_Cemento': (silo_cemento, F('Silos de cemento y cenizas', 'cargadero', 'La manga baja a la boca de la TTC9, que tiene dos: el tren se para dos veces, con cada boca bajo el punto de carga. No vale en vías con catenaria. Medidas supuestas.', lado='derecha', operacion='carga', mercancias=['cemento', 'ceniza'], punto_carga_m=[0, 4.3, 0], animaciones={'Manga_bajar': 3.0}, luces=['Lampara', 'Ventanas'])),
 'Cargadero_Cisternas': (cargadero_cisternas, F('Cargadero de cisternas', 'cargadero', 'El brazo gira 90° hasta la boca de la RR92, que está a 0,32 m del centro del vagón. La pasarela baja para llegar a ella. No vale en vías con catenaria. Medidas supuestas.', lado='derecha', operacion='ambas', mercancias=['combustible'], punto_carga_m=[0, 4.3, 0], animaciones={'Brazo_girar': 4.0, 'Pasarela_bajar': 3.0}, luces=['Lampara'])),
 'Deposito_Combustible': (deposito_combustible, F('Depósito de combustible', 'edificio', 'Tanque de unos 500 m³ con su cubeto. Medidas supuestas.')),
 'Foso_Descarga': (foso, F('Foso de descarga', 'cargadero', 'Parrilla para vaciar tolvas por abajo. Mide 6 m y se pone encima de un módulo de vía recta. Medidas supuestas.', operacion='descarga', mercancias=['carbon', 'grano', 'abono', 'balasto', 'mineral'], punto_carga_m=[0, -.05, 3], largo_m=6.0)),
 'Muelle_6': (muelle(6., 4.5), F('Muelle de carga, 6 m', 'muelle', 'Se repite a lo largo de la vía. A la altura del piso de los vagones.', lado='derecha', largo_m=6.0, altura_m=MU, borde_m=MX, operacion='ambas', mercancias=['paletizada', 'paqueteria', 'fruta', 'vehiculos_militares', 'acero'])),
 'Muelle_Rampa': (muelle_rampa, F('Rampa de acceso al muelle', 'muelle', 'Sube del terreno al principio del muelle, con una pendiente del 14 %.', lado='derecha', largo_m=13.0, altura_m=MU, borde_m=MX)),
 'Rampa_Testera': (rampa_testera, F('Rampa de testero para vehículos', 'cargadero', 'Al final de una vía. Los vehículos suben por el testero y pasan de un vagón a otro. Las planchas cubren el hueco entre la rampa y el primer vagón. Medidas supuestas; la altura es la del piso de la PMM.', conexiones=[{'id': 'A', 'posicion_m': [0, 0, 0], 'giro_grados': 180}], operacion='ambas', mercancias=['vehiculos_militares'], punto_carga_m=[0, 1.2, .35], animaciones={'Planchas_poner': 2.0})),
 'Rampa_Automoviles': (rampa_automoviles, F('Rampa de automóviles de dos alturas', 'cargadero', 'Al final de una vía. El tablero llega al piso de abajo del MA5 (1,22 m) y sube al de arriba (2,81 m). Medidas supuestas.', conexiones=[{'id': 'A', 'posicion_m': [0, 0, 0], 'giro_grados': 180}], operacion='ambas', mercancias=['automoviles'], punto_carga_m=[0, 1.22, 0], alturas_m=[1.22, 2.81], animaciones={'Tablero_subir': 6.0})),
 'Grua_Portico': (grua_portico, F('Grúa pórtico de contenedores', 'cargadero', 'Cubre desde su primera vía hasta 12 m a la derecha: caben dos vías y un camino, o una vía y la pila. El agarre baja hasta el techo de un contenedor puesto sobre un vagón MMC3. Los cables se estiran con su escala vertical. Medidas supuestas.', lado='derecha', operacion='ambas', mercancias=['contenedores'], punto_carga_m=[0, 9.0, 0], recorrido_carro_m=[0, 12.0], carriles_m=[-3.6, 16.4], animaciones={'Portico_mover': 8.0, 'Carro_mover': 6.0, 'Agarre_bajar': 6.0}, luces=['Lampara', 'Ventanas'])),
 'Grua_Via': (grua_via, F('Camino de rodadura de la grúa pórtico, 6 m', 'grua_via', 'Una fila a 3,60 m a la izquierda de la vía y otra a 16,40 m a la derecha.', largo_m=6.0)),
 'Puente_Grua': (puente_grua, F('Nave abierta con puente grúa', 'cargadero', 'Para bobinas, chapas, vigas, tubos y carriles. La vía pasa por dentro; altura libre, 6,2 m con el gancho arriba. Los cables se estiran con su escala vertical. Medidas supuestas.', lado='derecha', operacion='ambas', mercancias=['bobinas', 'acero'], punto_carga_m=[0, 5.55, 0], recorrido_carro_m=[0, 9.0], animaciones={'Puente_mover': 8.0, 'Carro_mover': 6.0, 'Gancho_bajar': 4.0}, luces=['Lampara'])),
 'Grua_Pinza': (grua_pinza, F('Grúa de pinza', 'cargadero', 'Para troncos y chatarra. Las piezas Torreta, Pluma, Antebrazo y Pinza cuelgan una de otra y se pueden girar por separado. En reposo está paralela a la vía. Medidas supuestas.', lado='derecha', operacion='ambas', mercancias=['madera', 'chatarra'], alcance_m=7.0, animaciones={'Grua_girar': 5.0}, luces=['Ventanas'])),
 'Pila_Troncos': (troncos(4.2, 7, 14, 1), F('Pila de troncos', 'acopio', 'Troncos de 4,2 m, como los de los vagones.', mercancias=['madera'])),
 'Pila_Chatarra': (chatarra, F('Montón de chatarra', 'acopio', '', mercancias=['chatarra'])),
 'Monton_Carbon': (monton_granel(6., 9., 3.6, 'carbon'), F('Montón de carbón', 'acopio', 'Con otro color de vértice sirve para otro granel.', mercancias=['carbon'])),
 'Monton_Balasto': (monton_granel(5., 7., 3.0, '#c9c2b6'), F('Montón de balasto', 'acopio', '', mercancias=['balasto'])),
 'Monton_Mineral': (monton_granel(5.4, 8., 3.1, '#8a4a34'), F('Montón de mineral de hierro', 'acopio', '', mercancias=['mineral'])),
 'Nave_Mercancias': (nave, F('Muelle cubierto de mercancías', 'cargadero', 'Almacén con tres portones y marquesina sobre la vía, de 5,3 m de altura libre. No vale en vías con catenaria. Medidas supuestas, como los almacenes de las estaciones de los años cincuenta.', lado='derecha', operacion='ambas', mercancias=['paletizada', 'paqueteria', 'fruta'], punto_carga_m=[0, 1.2, 0], puertas_m=[-7.6, 0, 7.6], borde_m=MX, altura_m=MU, animaciones={'Puertas_abrir': 3.0}, luces=['Lampara', 'Ventanas'])),
 'Bascula': (bascula, F('Báscula de vagones', 'servicio', 'Mide 18 m y va encima de tres módulos de vía recta. Medidas supuestas.', lado='derecha', largo_m=18.0, peso_max_t=100, luces=['Lampara', 'Ventanas'])),
 'Galibo_Carga': (galibo_carga, F('Gálibo de carga', 'servicio', 'Arco colgado por donde pasa el tren para comprobar que la carga no sobresale. Es el único objeto que entra en el gálibo de la vía: deja 1,88 m a cada lado y 4,75 m de altura. No vale en vías con catenaria. Medidas supuestas.')),
 'Calce_Mano': (calce_mano, F('Calce de mano', 'servicio', 'Se deja sobre un carril, a 0,869 m del eje. Medidas supuestas.')),
 'Descarrilador': (descarrilador, F('Calce descarrilador', 'servicio', 'Protege una vía principal de un vagón que se escape. En reposo está puesto, sobre el carril derecho. Medidas supuestas.', animaciones={'Quitar': 1.2})),
 'Torre_Alumbrado': (torre_luz, F('Torre de alumbrado', 'alumbrado', 'Origen en su centro, a la altura del carril. Necesita 3,3 m al eje de la vía. Medidas supuestas.', altura_m=20.0, luces=['Lampara'])),
 'Farola_Playa': (farola, F('Farola de playa de vías', 'alumbrado', 'Origen en su centro, a la altura del carril. Cabe entre dos vías a 4,50 m. Medidas supuestas.', altura_m=8.5, luces=['Lampara'])),
 'Caseta_Maniobras': (caseta, F('Caseta de maniobras', 'edificio', 'Medidas supuestas.', lado='derecha', luces=['Lampara', 'Ventanas']))}
if __name__ == '__main__': lanzar('mercancias', MODELOS)
