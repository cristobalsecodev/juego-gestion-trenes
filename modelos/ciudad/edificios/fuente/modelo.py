"""Viviendas y edificios: pueblo, ensanche, barrio y casas de otros paises de Europa. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from ciu import *
MODELOS = {}
def pon(n, fn, nombre, tipo, zona, b, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'zona': zona, 'huella_m': [[b[0], b[2], b[1], b[3]]], 'niveles': 3, **k, 'notas': notas})
ES, FR, DE_, NL, UK, EU = 'España', 'Francia', 'Alemania', 'Países Bajos', 'Reino Unido', 'Europa'
def chim(M, x, y, z0, z1, w=.6, d=.5, t='ladrillo', c=None): M.caja((x-w/2, y-d/2, z0), (x+w/2, y+d/2, z1), t, c, caras='xXyY'); M.caja((x-w/2-.06, y-d/2-.06, z1), (x+w/2+.06, y+d/2+.06, z1+.1), 'hormigon'); M.lv < 2 and M.cil((x, y, z1+.1), (x, y, z1+.5), .12, 'teja', n=8)

# ================= PUEBLO =================
def pueblo(b, n, m, c, bajo, w=1.0, t='revoco', zoc=None, balc=(0,), rec=None, alero=1.5, marco='marron', sem=1, tol=None):
    def f(g):
        """casa entre medianeras, de fachada a la calle y tejado de teja"""
        M, W, H = edificio(g, b, n, 3.3, 2.9, m, m, w=w, h=1.3, alf=.95, t=t, c=c, marco=marco, tipo=lambda k, p, i: 'balcon' if k == 'S' and p == 0 and i in balc else None, bajo=bajo, persiana='#8a7358' if sem % 2 else 'verde', recerco=rec, sem=sem); x0, x1, y0, y1 = b
        if zoc: a, u, q = pared('S', b); us = sorted([(0, 0)]+[h[:2] for h in bajo['S'] if h[2] < .4]+[(x1-x0, x1-x0)]); [bloque(M, a, u, p[1], s[0], -.4, .9, 0, .05, 'piedra', zoc) for p, s in zip(us, us[1:]) if s[0]-p[1] > .05]
        M.caja((x0, y0-.35, H-.02), (x1, y1+.35, H+.10), 'madera', OSC); tejado(M, (x0+.02, x1-.02, y0, y1), H+.08, alero, 'x', .5, pinon=(t, c)); chim(M, x1-1.3, (y0+y1)/2+1.4, H, H+alero+.9, c=None)
    return f
B5, B6, B7 = (-3, 3, -5, 5), (-3.5, 3.5, -5, 5), (-4.2, 4.2, -5.5, 5.5)
pon('Casa_Pueblo_Blanca', pueblo(B5, 1, 2, CAL, {'S': [(.9, 2.0, 0, 2.3, 'puerta', '#5a3a24'), (3.6, 4.7, 1.0, 2.2, 'v')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, balc=(1,), sem=1), 'Casa de pueblo encalada', 'vivienda', ES, B5); pon('Casa_Pueblo_Ocre', pueblo(B6, 2, 2, '#e3b878', {'S': [(.7, 2.0, 0, 2.5, 'puerta', '#3f5a44'), (3.0, 6.3, .0, 2.9, 'tienda', 'panaderia', '#6b3a1c')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, balc=(0, 1), rec=('hormigon', '#f2e6cc'), marco='blanco', sem=2), 'Casa de pueblo con panadería', 'vivienda', ES, B6)
pon('Casa_Pueblo_Piedra', pueblo(B6, 2, 3, None, {'S': [(2.8, 4.2, 0, 2.6, 'puerta', '#5a3a24'), (.8, 1.7, 1.0, 2.2, 'v'), (5.3, 6.2, 1.0, 2.2, 'v')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, w=.95, t='piedra', balc=(1,), rec=('hormigon', '#d9cdb4'), sem=3), 'Casa de pueblo de piedra', 'vivienda', ES, B6); pon('Casa_Pueblo_Rosa', pueblo(B5, 2, 2, '#dba08a', {'S': [(.7, 1.8, 0, 2.4, 'puerta', '#5a3a24'), (2.6, 5.4, .0, 2.9, 'tienda', 'fruteria', 'verde')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, balc=(0,), rec=('hormigon', '#f2e0d2'), sem=4), 'Casa de pueblo con frutería', 'vivienda', ES, B5)
pon('Casa_Pueblo_Bar', pueblo(B7, 1, 3, '#efe3c6', {'S': [(.6, 5.4, 0, 2.95, 'tienda', 'bar', '#5a1f1a'), (6.4, 7.6, 0, 2.4, 'puerta', '#5a3a24')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, zoc=PIEDRA, balc=(1,), sem=5), 'Bar del pueblo', 'vivienda', ES, B7); pon('Casa_Pueblo_Azul', pueblo(B5, 1, 2, '#9fb9c9', {'S': [(.8, 1.9, 0, 2.3, 'puerta', '#27405e'), (3.5, 4.7, 1.0, 2.2, 'v')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, balc=(), marco='blanco', rec=('hormigon', CAL), sem=6), 'Casa de pueblo azul', 'vivienda', ES, B5)
def soportales(g):
    """casa de plaza mayor, con soportales de piedra"""
    b = (-4.5, 4.5, -5, 6); M, W, H = edificio(g, b, 2, 3.8, 3.0, 3, 3, w=1.1, h=1.4, c='#e6c9a0', marco='marron', tipo=lambda k, p, i: 'balcon' if k == 'S' else None, bajo={'S': [], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}, recerco=('hormigon', '#f0e4cc'), imposta=('hormigon', None), persiana='#6d5237', sem=7) if 0 else (g.pieza('Edificio'), g.pieza('Ventanas'), 0)
    A = (-4.5, 4.5, -2, 6); edificio(g, A, 0, 3.8, 3, 0, 0, c='#e6c9a0', bajo={'S': [(.8, 5.2, 0, 3.1, 'tienda', 'libreria', '#24466b'), (6.4, 7.7, 0, 2.6, 'puerta', '#5a3a24')], 'N': [(1.6, 2.5, 0, 2.2, 'puerta')]}); a, u, n = pared('S', b); C = '#e2d8c4'
    for x in (-4.1, -1.37, 1.37, 4.1): M.caja((x-.3, -5, -.4), (x+.3, -4.4, .5), 'hormigon', C); M.torno((x, -4.7, .5), (0, 0, 1), [(.22, 0), (.2, 2.3), (.3, 2.45), (.3, 2.6)], 'hormigon', C, 12)
    M.viga((-4.5, -4.7, 3.45), (4.5, -4.7, 3.45), .5, .7, 'madera', OSC); M.lv < 2 and [M.viga((x, -4.95, 3.65), (x, -2, 3.65), .16, .22, 'madera', OSC) for x in np.linspace(-4.3, 4.3, 9)]; M.cara([(-4.5, -2, 3.79), (4.5, -2, 3.79), (4.5, -5, 3.79), (-4.5, -5, 3.79)], 'madera', OSC)
    M2 = _alto(g, b, 3.8, 2, 3.0, '#e6c9a0'); H = 9.8; M.caja((b[0], b[2]-.35, H-.02), (b[1], b[3]+.35, H+.1), 'madera', OSC); tejado(M, (b[0]+.02, b[1]-.02, b[2], b[3]), H+.08, 1.7, 'x', .5, pinon=('revoco', '#e6c9a0'))
def _alto(g, b, z0, n, hp, c):
    """plantas altas apoyadas en columnas"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas')
    for k, m in (('S', 3), ('N', 3), ('E', 0), ('O', 0)):
        a, u, nn = pared(k, b); L = b[1]-b[0] if k in 'SN' else b[3]-b[2]; hs = [(L*(i+.5)/m-.55, L*(i+.5)/m+.55, z0+p*hp+.12, z0+p*hp+2.4) for p in range(n) for i in range(m)]; e = .2 if M.lv < 2 else -.03
        lienzo(M, a, u, L, z0, z0+n*hp, hs, .2, 'revoco', c) if M.lv < 2 else M.cara([a+Z*z0, a+u*L+Z*z0, a+u*L+Z*(z0+n*hp), a+Z*(z0+n*hp)], 'revoco', c, mundo=True)
        for h in hs: vano(M, W, a, u, h, e, 'marron', 2, 3); k == 'S' and balcon(M, a, u, h, .6)
pon('Casa_Soportales', soportales, 'Casa con soportales', 'vivienda', ES, (-4.5, 4.5, -5, 6), 'Para la plaza mayor: puestas en fila, los soportales siguen de una a otra.')
def chale(v):
    def f(g):
        """chale con jardin: garaje, porche y tejado a cuatro aguas"""
        c, cb = (('#f1e8d6', None), ('#e9ddd0', 'x'))[v]; b = (-5, 5, -4.5, 4.5); M, W, H = edificio(g, b, 1, 3.0, 2.8, 3, 3, 2, 2, w=1.3, h=1.25, c=c, tb='ladrillo' if v else None, cb=None, persiana='blanco', tipo=lambda k, p, i: 'vidrio' if k == 'S' and i == 0 and v == 0 else None, bajo={'S': [(4.2, 5.3, 0, 2.3, 'puerta', '#6b3a24'), (6.4, 9.0, .0, 2.3, 'garaje', '#7a5a42'), (1., 3., .8, 2.2, 'v')], 'N': [(1., 3.6, 0, 2.3, 'portal'), (6.4, 8, .9, 2.2, 'v')], 'E': [(3, 4.4, .9, 2.2, 'v')], 'O': [(3, 4.4, .9, 2.2, 'v')]}, sem=11+v)
        cuatro(M, b, H, 1.9, .6, c=None if v == 0 else '#8a7a72'); M.caja((-1.6, -6.0, 2.55), (1., -4.5, 2.7), 'hormigon'); [M.caja((x-.12, -5.95, -.3), (x+.12, -5.7, 2.55), 'ladrillo' if v else 'revoco', None if v else c) for x in (-1.4, .8)]; M.caja((-1.6, -6.2, -.4), (1, -4.5, .02), 'hormigon'); M.caja((1.2, -8.5, -.4), (4.4, -4.5, .015), 'hormigon', 'grisc'); chim(M, 3, 2, H, H+2.4)
    return f
pon('Chale_A', chale(0), 'Chalé', 'vivienda', ES, (-5, 5, -8.5, 4.5)); pon('Chale_B', chale(1), 'Chalé de ladrillo', 'vivienda', ES, (-5, 5, -8.5, 4.5))
def adosados(g):
    """cuatro casas adosadas"""
    for i in range(4):
        x = -12+6*i; b = (x, x+6, -4.5, 4.5); c = ('#efe0c4', '#e8cdb4')[i % 2]; M, W, H = edificio(g, b, 1, 2.9, 2.8, 2, 2, 2 if i == 3 else 0, 2 if i == 0 else 0, w=1.2, c=c, tb='ladrillo', persiana='blanco', bajo={'S': [(.6, 3.2, 0, 2.2, 'garaje', '#6f7a74'), (4.1, 5.1, 0, 2.2, 'puerta', '#4f3a2a')], 'N': [(1.2, 3.8, 0, 2.2, 'portal')]}, sem=20+i); tejado(M, b, H, 2.2, 'x', .4, pinon=('ladrillo', None)); chim(M, x+5.6, 1.5, H, H+2.4); M.caja((x-.1, -7.5, -.4), (x+.1, -4.5, 1.1), 'ladrillo'); M.caja((x+.5, -7.5, -.4), (x+5.5, -4.5, .015), 'hormigon', 'grisc'); a, u, n = pared('S', b); bloque(M, a, u, 3.7, 5.6, 2.45, 2.57, 0, 1.0, 'hormigon')
    M.caja((11.9, -7.5, -.4), (12.1, -4.5, 1.1), 'ladrillo')
pon('Adosados', adosados, 'Casas adosadas', 'vivienda', EU, (-12, 12, -7.5, 4.5))

# ================= BARRIO =================
def bloque60(g):
    """bloque de ladrillo de los anos sesenta, con toldos verdes"""
    b = (-10, 10, -5.5, 5.5); M, W, H = edificio(g, b, 5, 3.4, 2.8, 6, 6, 1, 1, w=1.4, h=1.2, t='ladrillo', c='#e2a88c', tb='revoco', cb='#d9cfbd', persiana='#d8d2c4', tipo=lambda k, p, i: 'obra' if k == 'S' and i in (1, 4) else None, bajo={'S': [(.6, 5.6, 0, 3.0, 'tienda', 'peluqueria', '#7a2458'), (8.9, 11.1, 0, 2.6, 'portal'), (13.4, 19.4, 0, 3.0, 'tienda', 'ferreteria', NEG)], 'N': [(2+4*i, 3.2+4*i, 1, 2.2, 'v') for i in range(4)]}, imposta=('hormigon', '#e8e0d0'), sem=31); a, u, n = pared('S', b); r = np.random.default_rng(3)
    for p in range(5):
        for i in range(6): r.random() < .45 and M.lv < 2 and toldo(M, a+(n*1.15 if i in (1, 4) else V((0, 0, 0))), u, 20*(i+.5)/6-.85, 20*(i+.5)/6+.85, 3.4+p*2.8+2.45, .8, ('#2f6b46', '#2f6b46', '#c9742e')[r.integers(3)], .55, .15)
    azotea(M, b, H, '#e2a88c', 'ladrillo', sem=2)
NEG = 'negro'
pon('Bloque_Ladrillo', bloque60, 'Bloque de pisos de ladrillo', 'vivienda', ES, (-10, 10, -5.5, 5.5))
def bloque80(g):
    """bloque de ocho alturas con terrazas corridas"""
    b = (-12, 12, -6, 6); M, W, H = edificio(g, b, 8, 3.8, 2.85, 6, 6, 2, 2, w=1.6, h=1.3, c='#ece4d4', tb='hormigon', cb='#d9d2c6', persiana='#b9a48a', tipo=lambda k, p, i: 'puerta' if k == 'S' and i not in (2, 3) else None, bajo={'S': [(.6, 9.4, 0, 3.3, 'tienda', 'super', '#d9471f'), (10.8, 13.2, 0, 2.7, 'portal'), (14.6, 19, 0, 3.3, 'tienda', 'optica', '#0f6f86'), (19.6, 23.4, 0, 3.3, 'tienda', 'floristeria', '#2f7040')], 'N': [(2, 4.6, 0, 2.6, 'garaje')]}, sem=41); a, u, n = pared('S', b)
    for p in range(8):
        z = 3.8+p*2.85+.12
        for u0, u1 in ((.4, 7.8), (16.2, 23.6)): bloque(M, a, u, u0, u1, z-.18, z-.01, 0, 1.4, 'hormigon', '#f1ebde'); bloque(M, a, u, u0, u1, z-.02, z+.62, 1.28, 1.4, 'revoco', ('#b5654a', '#b5654a')[p % 2]); reja(M, a, u, u0+.05, u1-.05, z+.0, 1.34, 1.05, 'griso', .5) if M.lv < 2 else None; [bloque(M, a, u, q, q+.12, z-.02, z+1.0, 0, 1.4, 'revoco', '#ece4d4') for q in (u0, (u0+u1)/2, u1-.12)]
    azotea(M, b, H, '#ece4d4', sem=5)
pon('Bloque_Terrazas', bloque80, 'Bloque de pisos con terrazas', 'vivienda', ES, (-12, 12, -7.4, 6))
def moderno(g):
    """edificio actual: volumenes blancos y grises, terrazas de vidrio que se alternan"""
    b = (-9, 9, -6.5, 6.5); M, W, H = edificio(g, b, 6, 4.0, 3.0, 4, 4, 2, 2, w=2.2, h=2.0, alf=.35, c='#f3f3f0', tb='hormigon', cb='#6b6f72', marco='griso', px=2, persiana='#8d9296', tipo=lambda k, p, i: 'vidrio' if k == 'S' and (p+i) % 2 == 0 else None, bajo={'S': [(.6, 6.8, 0, 3.4, 'tienda', 'farmacia', '#1f8a4c'), (8, 10, 0, 2.8, 'portal'), (11.2, 17.4, 0, 3.4, 'tienda', 'moda', NEG)], 'N': [(2, 5, 0, 2.6, 'garaje', '#6b6f72')]}, sem=51); a, u, n = pared('S', b)
    for p in range(6):
        for i in range(4): (p+i) % 2 and M.lv < 2 and bloque(M, a, u, 18*(i+.5)/4+1.2, 18*(i+.5)/4+1.9, 4.0+p*3+.2, 4+p*3+2.6, 0, .05, 'madera', '#b98a5c')
    cornisa(M, b, 3.7, .3, .5, 'metal', 'griso', 'S'); azotea(M, b, H, '#f3f3f0', suelo=None, sem=6); senal_cruz(M, a, u, .3)
def senal_cruz(M, a, u, x): n = V((u.y, -u.x, 0)); P = lambda o, z, s: a+u*(x+s)+n*o+Z*z; [letra(M, q, 'cruz_farmacia') for q in ([P(.2, 3.5, -.05), P(1.2, 3.5, -.05), P(1.2, 4.5, -.05), P(.2, 4.5, -.05)][::1], [P(1.2, 3.5, .05), P(.2, 3.5, .05), P(.2, 4.5, .05), P(1.2, 4.5, .05)])]
pon('Edificio_Moderno', moderno, 'Edificio de pisos moderno', 'vivienda', EU, (-9, 9, -7.7, 6.5))
def torre(g):
    b = (-9, 9, -9, 9); M, W, H = edificio(g, b, 15, 4.5, 2.95, 4, 4, 4, 4, w=1.8, h=1.4, c='#dcd6ca', tb='hormigon', cb='#8a8d8f', marco='blanco', persiana='#cfc7b8', tipo=lambda k, p, i: 'obra' if i in (0, 3) and k in 'SN' else None, bajo={'S': [(6.5, 11.5, 0, 3.4, 'tienda', None, 'griso')], 'E': [(2, 7, 0, 3.4, 'tienda', 'banco', '#123c33'), (11, 16, 0, 3.4, 'tienda', None, 'griso', .2, .45, False)], 'O': [(2, 7, .0, 3.4, 'tienda', 'cafe', '#22332c')]}, sem=61)
    for x in (-3, 3):
        for y, s in ((-9, -1), (9, 1)): M.caja((x-.35, min(y, y+s*.3), 4.5), (x+.35, max(y, y+s*.3), H+1), 'revoco', '#b5654a')
    cornisa(M, b, 4.1, .4, 1.4, 'hormigon', None); azotea(M, b, H, '#dcd6ca', sem=8)
pon('Torre_Pisos', torre, 'Torre de pisos', 'vivienda', EU, (-10.4, 10.4, -10.4, 10.4))
def oficinas(g):
    """torre de oficinas de cristal, 24 plantas"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); x, y, H = 11., 11., 92.; nz = 24; hp = (H-6)/nz; b = (-x, x, -y, y); W.caja((-x, -y, 6), (x, y, H), 'M_Ventana', caras='xXyY'); W.caja((-x+1.5, -y+1.5, 0), (x-1.5, y-1.5, 6), 'M_Ventana', caras='xXyY'); M.caja((-x, -y, 5.6), (x, y, 6.2), 'metal', 'grisc'); [M.caja((i*(x-.5)-.4, j*(y-.5)-.4, -.4), (i*(x-.5)+.4, j*(y-.5)+.4, 5.7), 'hormigon', 'blanco') for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
    for k in 'SENO':
        a, u, n = pared(k, b); m = 14 if M.lv < 2 else 4; [bloque(M, a, u, 2*x*i/m-.06, 2*x*i/m+.06, 6, H, 0, .22, 'metal', 'aluminio') for i in range(m+1)]
        for i in range(1, nz+1) if M.lv < 2 else range(4, nz+1, 4): z = 6+hp*i; bloque(M, a, u, 0, 2*x, z-.7, z, 0, .05, 'metal', '#5f7280')
    M.caja((-x-.1, -y-.1, H), (x+.1, y+.1, H+2.4), 'metal', 'grisc', caras='xXyY'); M.cara([(-x, -y, H+.5), (x, -y, H+.5), (x, y, H+.5), (-x, y, H+.5)], 'grava', None); M.caja((-6, -6, H+.5), (6, 6, H+5), 'chapa', 'grisc', caras='xXyYZ'); M.cil((0, 0, H+5), (0, 0, H+16), .15, 'metal', 'blanco', r1=.04, n=8); M.caja((-x-3, -y-3, -.4), (x+3, y+3, .02), 'hormigon', None)
pon('Torre_Oficinas', oficinas, 'Torre de oficinas', 'oficinas', EU, (-14, 14, -14, 14))

# ================= CENTRO HISTORICO =================
def ensanche(g):
    """edificio de principios del siglo XX: miradores de hierro y cristal, balcones y buhardillas"""
    b = (-7.5, 7.5, -7, 7); C = '#e9d2ac'; M, W, H = edificio(g, b, 4, 4.6, 3.5, 5, 5, 0, 0, w=1.15, h=1.75, alf=.9, c=C, tb='hormigon', cb='#e4dac6', marco='blanco', px=2, pz=3, tipo=lambda k, p, i: ('nada' if k == 'S' and i in (0, 4) and p < 3 else 'balcon' if k == 'S' else None), bajo={'S': [(.5, 5.4, 0, 3.9, 'tienda', 'cafe', '#22332c', .2, .5, True, ('#22332c', '#e8cf9a')), (6.5, 8.5, 0, 3.6, 'puerta', '#4a2f1e'), (9.6, 14.5, 0, 3.9, 'tienda', 'banco', '#123c33')], 'N': [(2, 3.2, 0, 2.6, 'puerta')]}, recerco=('hormigon', '#f4ead6'), imposta=('hormigon', '#f4ead6'), sem=71); a, u, n = pared('S', b)
    for i in (0, 4): mirador(M, W, a, u, 15*(i+.5)/5, 1.05, 4.6, 4.6+3*3.5, 3, 'blanco')
    cornisa(M, b, H-.05, .45, .55, 'hormigon', '#f4ead6', 'SN'); mansarda(M, W, (b[0], b[1], b[2]+.2, b[3]-.2), H+.4, 2.8, 1.0, {'S': 5, 'N': 3})
def mirador(M, W, a, u, x, r, z0, z1, n, c, f=.95):
    """mirador acristalado que recorre varias plantas"""
    q = V((u.y, -u.x, 0)); P = lambda s, o, z: a+u*(x+s)+q*o+Z*z; A = [(-r, 0), (-r+.3, f), (r-.3, f), (r, 0)]; hp = (z1-z0)/n
    for i in range(n):
        z = z0+i*hp; M.piel([[P(s*1.04, o*1.05, zz) for s, o in A] for zz in (z-.18, z+.55)], 'metal', c)
        for (s0, o0), (s1, o1) in zip(A, A[1:]):
            W.cara([P(s0, o0, z+.55), P(s1, o1, z+.55), P(s1, o1, z+hp-.18), P(s0, o0, z+hp-.18)], 'M_Ventana')
            if M.lv < 2: p0, p1 = P(s0, o0, 0), P(s1, o1, 0); m = 3 if s1-s0 > 1 else 1; nn = (p1-p0).cross(Z).normalized(); [M.viga(p0+(p1-p0)*j/m+Z*(z+.5), p0+(p1-p0)*j/m+Z*(z+hp-.15), .08, .08, 'metal', c, nn) for j in range(m+1)]; M.lv == 0 and M.viga(p0+Z*(z+2.3), p1+Z*(z+2.3), .06, .06, 'metal', c, nn)
    M.piel([[P(s*1.06, o*1.08, z1-.18) for s, o in A], [P(s*1.06, o*1.08, z1+.05) for s, o in A], [P(s*.5, o*.5, z1+.35) for s, o in A]], 'metal', 'gris'); M.piel([[P(s*.35, o*.45, z0-.75) for s, o in A], [P(s*1.0, o*1.0, z0-.18) for s, o in A]], 'hormigon', None)
pon('Edificio_Ensanche', ensanche, 'Edificio de ensanche', 'vivienda', ES, (-7.5, 7.5, -8.3, 7))
def paris(g):
    """edificio de Paris del siglo XIX: piedra clara, balcon corrido y mansarda"""
    b = (-8, 8, -7, 7); C = '#efe4cc'; M, W, H = edificio(g, b, 4, 4.8, 3.3, 6, 6, 0, 0, w=1.15, h=1.9, alf=.55, t='revoco', c=C, marco='blanco', px=2, pz=3, tipo=lambda k, p, i: 'puerta' if k == 'S' else None, bajo={'S': [(.6, 6.6, 0, 4.0, 'tienda', 'boulangerie', '#163a34', .2, .5, True, ('#163a34',)), (7.2, 8.8, 0, 3.6, 'puerta', '#26473f'), (9.4, 15.4, 0, 4.0, 'tienda', 'hotel', '#1c2433')], 'N': [(2, 3.2, 0, 2.6, 'puerta')]}, recerco=('hormigon', '#f7eedc'), imposta=('hormigon', '#f7eedc'), sem=81); a, u, n = pared('S', b)
    for p in (0, 3): z = 4.8+p*3.3+.12; bloque(M, a, u, .2, 15.8, z-.24, z-.02, 0, .75, 'hormigon', C); reja(M, a, u, .25, 15.75, z, .7, .95, 'negro', .2)
    [reja(M, a, u, 16*(i+.5)/6-.6, 16*(i+.5)/6+.6, 4.8+p*3.3+.12, .12, .9, 'negro', .2, False) for p in (1, 2) for i in range(6)] if M.lv < 2 else None; cornisa(M, b, H-.05, .4, .5, 'hormigon', '#f7eedc', 'SN'); mansarda(M, W, (b[0], b[1], b[2]+.2, b[3]-.2), H+.35, 3.2, 1.1, {'S': 6, 'N': 4}); [M.caja((x-.35, -3, H+2.6), (x+.35, 3, H+5.4), 'ladrillo', '#d9a487', caras='xXyYZ') for x in (-7.4, 7.4)]; M.lv < 2 and [M.cil((x, y, H+5.4), (x, y, H+5.9), .11, 'teja', n=6) for x in (-7.4, 7.4) for y in np.linspace(-2.6, 2.6, 7)]
pon('Edificio_Paris', paris, 'Edificio parisino', 'vivienda', FR, (-8, 8, -8.3, 7))
def entramado(v):
    def f(g):
        """casa alemana de entramado de madera, con los pisos que vuelan"""
        c = ('#f1e6cc', '#e2b06a')[v]; b = (-4, 4, -5, 5); M, W, H = edificio(g, b, 0, 3.0, 2.7, 0, 0, t='revoco', c=c, tb='piedra', cb=None, bajo={'S': [(.6, 4.8, 0, 2.7, 'tienda', 'backerei', '#7a4a1e')] if v == 0 else [(1., 2.2, .9, 2.1, 'v'), (5.2, 6.6, .9, 2.1, 'v'), (3.2, 4.5, 0, 2.3, 'puerta', '#3f5a44')], 'N': [(3, 4, 0, 2.2, 'puerta')]} if v else {'S': [(.6, 5.0, 0, 2.75, 'tienda', 'backerei', '#7a4a1e'), (6., 7.1, 0, 2.3, 'puerta', '#5a3a24')], 'N': [(3, 4, 0, 2.2, 'puerta')]}); z = 3.0; x0, x1 = -4., 4.; y0, y1 = -5., 5.; D = '#4a3222'
        for p in range(2):
            s = .3*(p+1); q = (x0, x1, y0-s, y1+s*0); _piso(g, q, z, 2.7, c, D, 4, p+v); z += 2.7
        alto = 4.6; m = 0; q = (x0, x1, y0-.6, y1); T = [(x0, z), (x1, z), (m, z+alto)]
        for y, s in ((q[2], -1), (q[3], 1)):
            P = [V((a, y, zz)) for a, zz in T]; M.cara(P if s < 0 else [P[1], P[0], P[2]], 'revoco', c, mundo=True); o = V((0, s*.05, 0)); up = (0, s, 0)
            if M.lv < 2: [M.viga(V((a, y, zz))+o, V((b_, y, z2))+o, .2, .12, 'madera', D, up) for a, zz, b_, z2 in ((-4, z+.1, 4, z+.1), (-2.7, z+1.5, 2.7, z+1.5), (-1.4, z+3, 1.4, z+3), (-2.6, z+.1, -1.4, z+1.5), (2.6, z+.1, 1.4, z+1.5), (0, z+3, 0, z+4.4), (-1.3, z+.1, -1.3, z+3), (1.3, z+.1, 1.3, z+3))]; a, u, n = pared('S' if s < 0 else 'N', q); vano(M, W, a+n*.04, u, (3.3, 4.7, z+.4, z+1.4), 0, 'blanco', 2, 2); M.lv == 0 and vano(M, W, a+n*.04, u, (3.6, 4.4, z+1.9, z+2.7), 0, 'blanco', 1, 1)
        tejado(M, q, z, alto, 'y', .4, .12, 'teja', '#b5705a'); chim(M, 1.6, 2, z+1, z+alto+.7)
    return f
def _piso(g, b, z, h, c, D, m, sem):
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); M.caja((b[0], b[2], z), (b[1], b[3], z+h), 'revoco', c, caras='xXyYz')
    for k in 'SENO':
        a, u, n = pared(k, b); L = b[1]-b[0] if k in 'SN' else b[3]-b[2]; o = n*.03; q = m if k in 'SN' else 4; P = lambda x, zz: a+u*x+Z*zz+o; [M.viga(P(0, zz), P(L, zz), .22, .14, 'madera', D, n) for zz in (z+.1, z+h-.08)]
        if M.lv < 2 and k in 'SN' or M.lv == 0: [M.viga(P(x, z), P(x, z+h), .18, .12, 'madera', D, n) for x in np.linspace(.09, L-.09, 2*q+1)]; [M.viga(P(L*i/q+.15, z+.1), P(L*(i+.5)/q-.1, z+.9), .15, .1, 'madera', D, n) for i in range(q) if (i+sem) % 2]; [M.viga(P(L*(i+1)/q-.15, z+.1), P(L*(i+.5)/q+.1, z+.9), .15, .1, 'madera', D, n) for i in range(q) if (i+sem) % 2 == 0]; M.viga(P(0, z+.9), P(L, z+.9), .15, .11, 'madera', D, n)
        if k in 'SN': [(vano(M, W, a+n*.05, u, (L*(i+.5)/q-.42, L*(i+.5)/q+.42, z+1., z+2.2), 0, 'blanco', 2, 2), M.lv < 2 and k == 'S' and [M.cara([P(L*(i+.5)/q+s*.44, z+1.)+n*.07, P(L*(i+.5)/q+s*.44+.4*s, z+1.)+n*.07, P(L*(i+.5)/q+s*.44+.4*s, z+2.2)+n*.07, P(L*(i+.5)/q+s*.44, z+2.2)+n*.07][::s], 'madera', '#4f7a5a') for s in (-1, 1)]) for i in range(q)]
pon('Casa_Entramado_A', entramado(0), 'Casa de entramado con panadería', 'vivienda', DE_, (-4, 4, -5.6, 5)); pon('Casa_Entramado_B', entramado(1), 'Casa de entramado', 'vivienda', DE_, (-4, 4, -5.6, 5))
def canal(v):
    def f(g):
        """casa de canal holandesa, estrecha y con el piñon escalonado o de campana"""
        c, z_ = (('#a8604a', '#f1ead8'), ('#5d4038', '#f1ead8'))[v]; b = (-2.8, 2.8, -6, 6); M, W, H = edificio(g, b, 3, 3.6, 3.1, 3, 3, 0, 0, w=1.05, h=1.75, alf=.7, t='ladrillo', c=c, marco='blanco', px=2, pz=3, bajo={'S': [(.5, 1.6, 0, 2.7, 'puerta', '#1f4636'), (2.1, 3.3, .7, 2.9, 'v'), (3.8, 5.0, .7, 2.9, 'v')], 'N': [(2, 3, 0, 2.3, 'puerta')]}, sem=91+v); a, u, n = pared('S', b); F = [(-2.8, H), (2.8, H)]
        if v == 0: F += [(2.8, H+.8), (2.1, H+.8), (2.1, H+1.6), (1.4, H+1.6), (1.4, H+2.4), (.7, H+2.4), (.7, H+3.3), (-.7, H+3.3), (-.7, H+2.4), (-1.4, H+2.4), (-1.4, H+1.6), (-2.1, H+1.6), (-2.1, H+.8), (-2.8, H+.8)]
        else: F += [(2.8, H+.5), (2.2, H+.8), (1.5, H+1.9), (1.0, H+2.9), (.7, H+3.2), (0, H+3.6), (-.7, H+3.2), (-1.0, H+2.9), (-1.5, H+1.9), (-2.2, H+.8), (-2.8, H+.5)]
        M.prisma(F, 'y', -6, -5.65, 'ladrillo', c); vano(M, W, a+n*.03, u, (2.3, 3.3, H+.6, H+2.0), 0, 'blanco', 2, 2); M.lv < 2 and [M.caja((p[0]-.08 if p[0] < q[0] else q[0]-.08, -6.06, p[1]-.01), (max(p[0], q[0])+.08, -5.6, p[1]+.12), 'hormigon', z_) for p, q in zip(F[2:], F[3:]) if abs(p[1]-q[1]) < .01]; v and M.lv < 2 and [M.viga((*p[:1], -6.02, p[1]), (*q[:1], -6.02, q[1]), .16, .14, 'hormigon', z_, (0, -1, 0)) for p, q in zip(F[2:], F[3:])]
        tejado(M, (-2.8, 2.8, -5.65, 6), H, 2.4, 'y', .1, .12, 'teja', '#8a5a4a', pinon=('ladrillo', c)); M.viga((0, -6.9, H+2.75), (0, -5.7, H+2.75), .16, .2, 'madera', OSC); [M.caja((-2.3, -7.3+i*.3, -.4), (-1.1, -6, .0), 'hormigon', None) for i in (0,)]
    return f
pon('Casa_Canal_A', canal(0), 'Casa de canal, piñón escalonado', 'vivienda', NL, (-2.8, 2.8, -7.3, 6)); pon('Casa_Canal_B', canal(1), 'Casa de canal, piñón de campana', 'vivienda', NL, (-2.8, 2.8, -7.3, 6))
def inglesa(g):
    """fila de cuatro casas inglesas de ladrillo con ventanal saliente"""
    for i in range(4):
        x = -10.4+5.2*i; b = (x, x+5.2, -4.5, 4.5); M, W, H = edificio(g, b, 1, 3.1, 2.9, 2, 2, 0, 0, w=1.05, h=1.6, alf=.7, t='ladrillo', c='#c98a70', marco='blanco', px=1, pz=2, bajo={'S': [(3.7, 4.7, .15, 2.5, 'puerta', ('#1d3f78', '#7d1f2b', '#1f4636', '#2b2a2b')[i])], 'N': [(1, 2.1, 0, 2.2, 'puerta'), (3, 4.2, .9, 2.2, 'v')]}, recerco=('hormigon', '#efe6d4'), sem=101+i); a, u, n = pared('S', b); P = lambda s, o, z: a+u*(1.75+s)+n*o+Z*z; A = [(-1.25, 0), (-.7, .75), (.7, .75), (1.25, 0)]
        M.piel([[P(s, o, z) for s, o in A] for z in (-.4, .8)], 'ladrillo', '#c98a70'); M.piel([[P(s*1.05, o*1.07, z) for s, o in A] for z in (2.45, 2.75)]+[[P(s*.8, o*.2, 3.05) for s, o in A]], 'hormigon', '#efe6d4')
        for (s0, o0), (s1, o1) in zip(A, A[1:]): W.cara([P(s0, o0, .8), P(s1, o1, .8), P(s1, o1, 2.45), P(s0, o0, 2.45)], 'M_Ventana'); M.lv < 2 and [M.viga(P(s, o, .8), P(s, o, 2.45), .12, .12, 'metal', 'blanco', n) for s, o in ((s0, o0), (s1, o1), ((s0+s1)/2, (o0+o1)/2))[:3 if s1-s0 > 1 else 2]]
        tejado(M, b, H, 2.6, 'x', .25, .1, 'pizarra', None, pinon=('ladrillo', '#c98a70')); M.caja((x-.35, -.6, H+1.2), (x+.35, .6, H+3.6), 'ladrillo', '#b97a60', caras='xXyYZ'); M.lv < 2 and [M.cil((x, y, H+3.6), (x, y, H+4.1), .12, 'teja', '#d9a070', n=8) for y in (-.35, 0, .35)]; M.caja((x+3.5, -5.2, -.4), (x+4.9, -4.5, .14), 'hormigon'); M.caja((x-.08, -6.6, -.4), (x+.08, -4.5, .8), 'ladrillo', '#c98a70'); M.caja((x, -6.7, -.4), (x+3.6, -6.5, .7), 'ladrillo', '#c98a70')
    M.caja((10.05, -.6, H+1.2), (10.75, .6, H+3.6), 'ladrillo', '#b97a60', caras='xXyYZ')
pon('Casas_Inglesas', inglesa, 'Fila de casas inglesas', 'vivienda', UK, (-10.4, 10.4, -6.7, 4.5))
def nordica(v):
    def f(g):
        """casa de madera escandinava, pintada"""
        c = ('#a8392c', '#e0b04a')[v]; b = (-4, 4, -3.4, 3.4); M, W, H = edificio(g, b, 1, 2.8, 2.5, 3, 3, 2, 2, w=.9, h=1.2, alf=.8, t='madera', c=c, marco='blanco', px=2, pz=2, bajo={'S': [(1., 2, .9, 2.1, 'v'), (3.4, 4.6, .1, 2.3, 'puerta', '#e9e4d8'), (6, 7, .9, 2.1, 'v')], 'N': [(1.5, 2.5, .9, 2.1, 'v'), (5.5, 6.5, .9, 2.1, 'v')], 'E': [(2.8, 3.8, .9, 2.1, 'v')], 'O': [(2.8, 3.8, .9, 2.1, 'v')]}, recerco=('madera', 'blanco'), sem=111+v); M.caja((-4.06, -3.46, -.5), (4.06, 3.46, .35), 'piedra', None, caras='xXyYZ'); [M.caja((x-.1, y-.1, .3), (x+.1, y+.1, H), 'madera', 'blanco', caras='xXyY') for x in (-3.98, 3.98) for y in (-3.38, 3.38)]; tejado(M, b, H, 2.7, 'x', .45, .1, 'teja' if v else 'pizarra', None, 'madera', 'blanco', ('madera', c)); chim(M, 1.5, 0, H+1.5, H+3.5); M.caja((-1.1, -4.8, -.4), (1.1, -3.4, .1), 'madera', MAD); [M.viga((x, -4.7, 0), (x, -4.7, 2.5), .12, .12, 'madera', 'blanco') for x in (-1, 1)]; tejado(M, (-1.2, 1.2, -4.8, -3.4), 2.5, .8, 'y', .2, .08, 'pizarra', None, 'madera', 'blanco', ('madera', 'blanco'))
    return f
pon('Casa_Nordica_Roja', nordica(0), 'Casa nórdica roja', 'vivienda', 'Escandinavia', (-4, 4, -4.8, 3.4)); pon('Casa_Nordica_Amarilla', nordica(1), 'Casa nórdica amarilla', 'vivienda', 'Escandinavia', (-4, 4, -4.8, 3.4))
if __name__ == '__main__': lanzar('edificios', MODELOS)
