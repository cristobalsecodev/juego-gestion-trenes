"""Estacion de viajeros e infraestructura: andenes, marquesina, edificio, paso superior, mobiliario, enclavamiento, subestacion, puentes y tuneles.
Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
S0 = TIERRA; HA, AX = .68, ANDEN_X; E = ENTREVIA                    # altura y borde del anden

# ================= ANDENES =================
def losa_anden(M, x0, x1, y0, y1, bordes=(1,), z=None, tapas='yY'):
    """anden entre x0 y x1. bordes: lados que dan a una via (1, el de x0; -1, el de x1)"""
    z = z or (lambda y: HA); n = 1; lad = {1: x0, -1: x1}
    for s, x in lad.items():
        via = s in bordes; k = x+s*(.12 if via else 0); q = [(k, y1, S0-.2), (k, y0, S0-.2), (k, y0, z(y0)-.14), (k, y1, z(y1)-.14)]; M.cara(q if s > 0 else q[::-1], 'hormigon', mundo=True); q = [(x, y1, z(y1)-.14), (x, y0, z(y0)-.14), (x, y0, z(y0)), (x, y1, z(y1))]; M.cara(q if s > 0 else q[::-1], 'hormigon', 'blanco')
        if via: q = [(x, y1, z(y1)-.14), (k, y1, z(y1)-.14), (k, y0, z(y0)-.14), (x, y0, z(y0)-.14)]; M.cara(q[::-1] if s < 0 else q, 'hormigon')
    cor = [x0]+([x0+.45, x0+.55, x0+.95] if 1 in bordes else [])+([x1-.95, x1-.55, x1-.45] if -1 in bordes else [])+[x1]; mat = lambda a, b: ('hormigon', '#e9e4da') if (1 in bordes and b <= x0+.46) or (-1 in bordes and a >= x1-.46) else ('metal', 'amarillo') if b-a < .12 else ('rejilla', '#d8b070') if abs(b-a-.40) < .01 else ('asfalto', 'grisc')
    for a, b in zip(cor, cor[1:]): t, c = mat(a, b); M.cara([(a, y0, z(y0)), (b, y0, z(y0)), (b, y1, z(y1)), (a, y1, z(y1))], t, c, mundo=t != 'metal')
    M.cara([(x0, y1, S0-.2), (x1, y1, S0-.2), (x1, y0, S0-.2), (x0, y0, S0-.2)], 'hormigon')
    for k, y, r in (('y', y0, 1), ('Y', y1, -1)):
        if k in tapas and z(y)-S0 > .05: ka, kb = x0+(.12 if 1 in bordes else 0), x1-(.12 if -1 in bordes else 0); M.cara([(ka, y, S0-.2), (kb, y, S0-.2), (kb, y, z(y)-.14), (ka, y, z(y)-.14)][::r], 'hormigon'); M.cara([(x0, y, z(y)-.14), (x1, y, z(y)-.14), (x1, y, z(y)), (x0, y, z(y))][::r], 'hormigon')
VEC = [Matrix.Translation((0, k, 0)) for k in (-6, 6)]
def anden(g): g.vecinos = VEC; M = g.pieza('Anden'); losa_anden(M, AX, AX+4.25, 0, 6)
def anden_central(g): g.vecinos = VEC; M = g.pieza('Anden'); losa_anden(M, AX, 2*E-AX, 0, 6, (1, -1))
def rampa_anden(central, fin=False):
    def f(g):
        """final de anden: 9 m en rampa. Acaba donde empieza el anden (y = 0) y baja hacia -y"""
        M = g.pieza('Anden'); x1 = 2*E-AX if central else AX+4.25; b = (1, -1) if central else (1,); z = lambda y: HA+(HA-S0-.05)*y/9; losa_anden(M, AX, x1, -9, 0, b, z)
        if not central: M.barandilla([(x1-.1, -7.5, z(-7.5)), (x1-.1, 0, HA)], 1.0, 'metal', 'gris')
        if fin: M.v = [V((v.x, -v.y, v.z)) for v in M.v]; M.f = [f[::-1] for f in M.f]; M.uv = [u[::-1] for u in M.uv]
    return f
def marquesina(central):
    def f(g):
        """6 m de marquesina: una fila de pilares de fundicion y cubierta en mariposa con cenefa"""
        M = g.pieza('Marquesina'); d = M.lv < 2; X = E if central else 4.6; x0, x1 = (2.2, 2*E-2.2) if central else (2.2, 6.0); y = 3.; z = 3.75; M.torno((X, y, HA), (0, 0, 1), [(.24, 0), (.24, .12), (.17, .18), (.17, .75), (.20, .80), (.11, .88), (.085, 2.7), (.14, 2.78), (.14, 2.86), (.09, 2.92), (.09, z-HA+.25)], 'metal', 'verde', 14)
        ze = lambda x: z+.25+.10*abs(x-X)
        [M.perfil((X, y, z+.12), (x, y, ze(x)-.10), .18, .10, 'metal', 'verde') for x in (x0+.05, x1-.05)]
        if d:
            for s, x in ((-1, x0), (1, x1)):                       # mensulas curvas
                L = min(1.5, abs(x-X)*.7); M.tubo([(X+s*(.09+L*(1-cos(t))), y, z-.95+1.05*sin(t)) for t in np.linspace(0, pi/2, 6)], .025, 'metal', 'verde', 6); M.tubo([(X+s*(.30+.17*cos(t)), y, z-.12+.17*sin(t)) for t in np.linspace(0, 2*pi, 10, endpoint=False)], .012, 'metal', 'verde', 5, cierra=True)
        for x in (x0+.06, (x0+X)/2, X, (x1+X)/2, x1-.06): M.viga((x, 0, ze(x)-.03), (x, 6, ze(x)-.03), .07, .12, 'metal', 'verde')
        M.piel([[(x0, q, ze(x0)+.03), (X, q, ze(X)+.03), (x1, q, ze(x1)+.03), (x1, q, ze(x1)+.08), (X, q, ze(X)+.08), (x0, q, ze(x0)+.08)] for q in (0, 6)], 'chapa', 'grisc', tapas=False)
        for q, r in ((0, 1), (6, -1)): M.cara([(x0, q, ze(x0)+.03), (X, q, ze(X)+.03), (X, q, ze(X)+.08), (x0, q, ze(x0)+.08)][::r], 'metal', 'gris'); M.cara([(X, q, ze(X)+.03), (x1, q, ze(x1)+.03), (x1, q, ze(x1)+.08), (X, q, ze(X)+.08)][::r], 'metal', 'gris')
        for x, s in ((x0, -1), (x1, 1)):                           # cenefa de tablas en pico
            n = 24 if M.lv == 0 else 1
            for i in range(n):
                a, b = 6*i/n, 6*(i+1)/n; zt, zb = ze(x)+.10, ze(x)-.20
                for o, r in ((x+s*.02, s), (x, -s)): q = [(o, a, zb+.06), (o, (a+b)/2, zb-.02), (o, b, zb+.06), (o, b, zt), (o, a, zt)] if n > 1 else [(o, a, zb+.02), (o, b, zb+.02), (o, b, zt), (o, a, zt)]; M.cara(q if r > 0 else q[::-1], 'madera', 'verde', eje=(0, 0, 1))
        L = g.pieza('Lampara'); [pantalla(M, L, (x, y+q, ze(x)-.35), .18, 'verde') for x in ((X-1.2, X+1.2) if central else (X-1.3,)) for q in (-1.5, 1.5)]; d and [M.viga((x, y+q, ze(x)-.08), (x, y+q, ze(x)-.25), .02, .02, 'metal', 'verde') for x in ((X-1.2, X+1.2) if central else (X-1.3,)) for q in (-1.5, 1.5)]
    return f
def paso_vias(g):
    """paso de tablones a la altura del carril para cruzar una via de anden a anden"""
    M = g.pieza('Paso'); G = ANCHO/2; h = -.004; [M.caja((a, .3, -.16), (b, 2.7, h), 'madera', 'madera', eje=(0, 1, 0)) for a, b in ((.105-G, G-.105), (EJE_CARRIL+.05, AX), (-AX, -EJE_CARRIL-.05))]
    for s in (1, -1): M.lv < 2 and [M.caja((min(s*1.6, s*AX), y0, h), (max(s*1.6, s*AX), y0+.1, h+.004), 'metal', 'amarillo', caras='Z') for y0 in (.3, 2.6)]
def paso_superior(g):
    """pasarela con dos escaleras que cruza dos vias. Origen en el eje de la via izquierda; las escaleras arrancan de los andenes"""
    M = g.pieza('Estructura'); d = M.lv < 2; z = 6.75; xa, xb = -3.6, E+3.6; w = 2.2; y0, y1 = 0, w
    for y in (y0, y1): celosia(M, (xa-1.1, y, z+.55), (xb+1.1, y, z+.55), .14, 1.15, 1.25, c='verde', e=.09, caras=2)
    M.caja((xa-1.1, y0+.05, z-.10), (xb+1.1, y1-.05, z), 'hormigon'); M.cara([(xa-1.1, y0+.07, z+.004), (xb+1.1, y0+.07, z+.004), (xb+1.1, y1-.07, z+.004), (xa-1.1, y1-.07, z+.004)], 'asfalto', 'grisc'); d and [M.viga((x, y0, z-.18), (x, y1, z-.18), .10, .18, 'metal', 'verde') for x in np.linspace(xa-1, xb+1, 9)]
    for x, s in ((xa, -1), (xb, 1)):
        for yy in (y0+.1, y1-.1): [M.perfil((x+q, yy, HA-.05), (x+q, yy, z-.1), .20, .20, 'metal', 'verde', (0, 1, 0), e=.014) for q in (-.95, .95)]; M.caja((x-1.3, yy-.35, S0-.3), (x+1.3, yy+.35, HA-.02), 'hormigon')
        # dos tramos de escalera con descansillo, hacia +y
        ym, zm = y1+5.4, HA+(z-HA)/2; ye = ym+1.4+5.4; peldanos(M, (x, ym, zm), (x, y1, z), 1.8, 'metal', 'verde', 'rejilla', 'verde'); M.caja((x-.95, ym, zm-.12), (x+.95, ym+1.4, zm), 'hormigon'); [M.barandilla([(x+q*.9, ym, zm), (x+q*.9, ym+1.4, zm)], 1.0, 'metal', 'verde') for q in (1, -1)]; peldanos(M, (x, ye, HA), (x, ym+1.4, zm), 1.8, 'metal', 'verde', 'rejilla', 'verde'); [M.perfil((x+q*.8, ym+.7, HA-.05), (x+q*.8, ym+.7, zm-.1), .16, .16, 'metal', 'verde', (0, 1, 0)) for q in (1, -1)]; M.caja((x-1.0, ym+.4, S0-.3), (x+1.0, ym+1.0, HA-.02), 'hormigon'); M.caja((x-1.0, ye-.3, S0-.3), (x+1.0, ye+.3, HA+.005), 'hormigon')
        k = x+s*1.1; q = [(k, y0, z), (k, y1, z)]; M.barandilla(q, 1.1, 'metal', 'verde')
    L = g.pieza('Lampara')
    for x in (xa-.9, E/2, xb+.9): M.cil((x, y0, z+1.1), (x, y0, z+3.2), .045, 'metal', 'verde', n=8); pantalla(M, L, (x, y0+.8, z+3.0), .2, 'verde', brazo=(x, y0, z+3.2))

# ================= EDIFICIO DE VIAJEROS =================
def edificio(g):
    """edificio de viajeros de dos plantas con dos alas, de los de los anos cincuenta. Origen en el eje de la via 1, en el centro; el suelo, a la altura del anden"""
    M = g.pieza('Edificio'); d = M.lv < 2; W = g.pieza('Ventanas'); L_ = g.pieza('Lampara'); X = AX+4.25; e = .40
    def cuerpo(b, zt, hu, puertas, alto_t, zoc=1.2):
        x0, x1, y0, y1 = b; caja_muros(M, *b, S0-.2, zt, e, 'revoco', 'crema', {k: [h[:4] for h in v] for k, v in hu.items()})
        for k, v in hu.items():
            a, u = LADO[k](b); n = V((u[1], -u[0], 0)); o = V((*a, 0)); u = V((*u, 0))
            for q in v:
                ps = len(q) > 4; (hoja(M, a, (u.x, u.y), q[0], q[1], q[2], q[3]-.9, .12, .06, 'madera', 'marron', 'marron', False), ventana(M, W, a, (u.x, u.y), q[0], q[1], q[3]-.9, q[3], e, 'marron', 3, 1, .12, None)) if ps else ventana(M, W, a, (u.x, u.y), *q[:4], e, 'verde', 2, 3, .15)
                if d:                                             # recercado de piedra
                    for p0, p1, w in ((o+u*(q[0]-.09)+Z*q[2], o+u*(q[0]-.09)+Z*q[3], .18), (o+u*(q[1]+.09)+Z*q[2], o+u*(q[1]+.09)+Z*q[3], .18), (o+u*(q[0]-.18)+Z*(q[3]+.11), o+u*(q[1]+.18)+Z*(q[3]+.11), .22)): M.viga(p0+n*.02, p1+n*.02, w, .08, 'hormigon', '#efe6d2', n)
        t = .06; hz = {k: [(h[0], h[1], h[2], h[3]) for h in v if h[2] < HA+zoc-.1] for k, v in hu.items()}      # zocalo de piedra, por delante del muro
        for k, bb in (('S', (x0-t, x1+t, y0-t)), ('E', (y0-t, y1+t, x1+t)), ('N', (x0-t, x1+t, y1+t)), ('O', (y0-t, y1+t, x0-t))):
            hs = hz.get(k, []); a, b_ = {'S': ((x0-t, y0-t), (x1+t, y0-t)), 'E': ((x1+t, y0-t), (x1+t, y1+t)), 'N': ((x1+t, y1+t), (x0-t, y1+t)), 'O': ((x0-t, y1+t), (x0-t, y0-t))}[k]; M.muro(a, b_, S0-.2, HA+zoc, t, 'piedra', None, [(h[0]+t-.18, h[1]+t+.18, max(h[2], S0-.2), HA+zoc) for h in hs], puntas=False)
        M.caja((x0-.12, y0-.12, zt-.28), (x1+.12, y1+.12, zt), 'hormigon', '#efe6d2')
        return b
    P, V1 = HA+.02, HA+1.25                                        # puertas desde el suelo, ventanas con antepecho
    # cuerpo central, de dos plantas, con la cumbrera a lo largo de la via
    b = (X, X+9., -6., 6.); f1 = [(1.2, 2.8, P, P+3.3, 1), (5.2, 6.8, P, P+3.3, 1), (9.2, 10.8, P, P+3.3, 1)]; f2 = [(u, u+1.2, HA+5.2, HA+7.1) for u in (1.4, 3.4, 5.4, 7.4, 9.4)]; s2 = [(2.4, 3.6, HA+5.2, HA+7.1), (5.4, 6.6, HA+5.2, HA+7.1)]; zt = HA+8.0
    cuerpo(b, zt, {'O': f1+f2, 'E': f1+f2, 'S': s2, 'N': s2}, 1, 2.2); dos_aguas(M, b[0], b[1], b[2], b[3], zt, 2.3, .55, .14, 'teja', None, 'madera', 'marron', 'revoco', 'crema', e); M.caja((b[0]-.08, b[2]-.08, HA+4.45), (b[1]+.08, b[3]+.08, HA+4.70), 'hormigon', '#efe6d2')
    # alas de una planta
    for s in (1, -1):
        y0, y1 = sorted((s*6., s*13.)); b2 = (X+.8, X+8.2, y0, y1); k = 'N' if s > 0 else 'S'; v = [(u, u+1.3, V1, V1+2.0) for u in (1.2, 4.5)]; zl = HA+4.2; cuerpo(b2, zl, {'O': [v[0], (4.3, 5.9, P, P+3.2, 1)], 'E': v, k: v}, 0, 1.6); dos_aguas(M, b2[0], b2[1], y0, y1, zl, 1.7, .4, .12, 'teja', None, 'madera', 'marron', 'revoco', 'crema', e)
        M.caja((X+5.6, s*4.2-.35, zt+.8), (X+6.3, s*4.2+.35, zt+2.9), 'ladrillo'); M.caja((X+5.5, s*4.2-.45, zt+2.9), (X+6.4, s*4.2+.45, zt+3.02), 'hormigon')
    # letrero y reloj, en las dos fachadas largas
    for x, s in ((X, 1), (X+9., -1)):
        M.rot([(x-s*.16, s*2.6, HA+3.72), (x-s*.16, -s*2.6, HA+3.72), (x-s*.16, -s*2.6, HA+4.42), (x-s*.16, s*2.6, HA+4.42)], 'nombre'); M.caja((min(x-s*.155, x), -2.66, HA+3.66), (max(x-s*.155, x), 2.66, HA+4.46), 'metal', 'azul')
    z0 = zt+.55; M.caja((X-.18, -.95, zt-.3), (X+.5, .95, zt+1.75), 'revoco', 'crema'); M.prisma([(-1.1, zt+1.75), (1.1, zt+1.75), (0, zt+2.35)], 'x', X-.28, X+.6, 'hormigon', '#efe6d2'); n = M.lados(28); M.poli([(X-.20, .72*cos(-2*pi*i/n), z0+.25+.72*sin(-2*pi*i/n)) for i in range(n)], 'hormigon'); M._cara([(X-.21, .66*cos(-2*pi*i/n), z0+.25+.66*sin(-2*pi*i/n)) for i in range(n)], [uv_rot('reloj', .5-.46*cos(-2*pi*i/n), .5+.46*sin(-2*pi*i/n)) for i in range(n)], 'rot', None, True)
    for nom, L, w, a in (('Aguja_horas', .34, .05, 0), ('Aguja_minutos', .52, .035, 0)): A = g.pieza(nom, (X-.22, 0, z0+.25)); A.viga((X-.225-.006*(nom[6] == 'm'), 0, z0+.25-.08), (X-.225-.006*(nom[6] == 'm'), 0, z0+.25+L), w, .008, 'metal', 'negro', (1, 0, 0))
    # escalinata del lado de la calle y faroles
    [M.caja((X+9.0, -5, S0-.2), (X+9.0+.34*(i+1), 5, HA-.02-.23*i), 'hormigon') for i in range(6)]; [pantalla(M, L_, (x, y, HA+3.35), .2, 'verde', brazo=(x2, y, HA+3.55)) for x, x2 in ((X-.75, X), (X+9.75, X+9.)) for y in (-4, 4)]; M.cara([(X, 13., S0-.19), (X+9, 13., S0-.19), (X+9, -13., S0-.19), (X, -13., S0-.19)], 'hormigon')

# ================= MOBILIARIO DE ANDEN =================
def banco(g):
    M = g.pieza('Banco'); d = M.lv < 2
    for x in (-.8, .8): M.tubo([(x, .22, .0), (x, .20, .42), (x, -.24, .42), (x, -.26, 0)], .022, 'metal', 'verde', 6, codo=.06); M.tubo([(x, .18, .40), (x, .30, .90)], .022, 'metal', 'verde', 6)
    [M.caja((-1.0, -.25+i*.115, .435), (1.0, -.15+i*.115, .465), 'madera', 'madera') for i in range(4)] if d else M.caja((-1.0, -.25, .435), (1.0, .2, .465), 'madera', 'madera'); [M.viga((-1.0, .225+i*.035, .56+i*.14), (1.0, .225+i*.035, .56+i*.14), .025, .10, 'madera', 'madera', (0, .25, 1)) for i in range(3)]
def papelera(g): M = g.pieza('Papelera'); M.cil((0, .2, 0), (0, .2, .95), .03, 'metal', 'verde', n=8); M.torno((0, 0, .30), (0, 0, 1), [(.15, 0), (.19, .55), (.21, .55), (.21, .60)], 'metal', 'verde', 16, tapas=True); M.cara([(.18*cos(2*pi*i/10), .18*sin(2*pi*i/10), .905) for i in range(10)], 'metal', 'negro')
def reloj(g):
    """reloj de dos caras sobre poste. Las agujas estan a las doce y giran en el eje y; cada cara tiene las suyas"""
    M = g.pieza('Reloj'); M.torno((0, 0, 0), (0, 0, 1), [(.16, 0), (.16, .08), (.07, .16), (.045, .6), (.045, 2.75)], 'metal', 'verde', 14); z = 3.1; M.cil((0, -.11, z), (0, .11, z), .38, 'metal', 'verde', n=28); n = M.lados(28)
    for s, k in ((1, 1), (-1, 2)):
        p = [(s*.35*cos(2*pi*i/n), -s*.112, z+.35*sin(2*pi*i/n)) for i in range(n)]; M._cara(p, [uv_rot('reloj', .5+.46*cos(2*pi*i/n), .5+.46*sin(2*pi*i/n)) for i in range(n)], 'rot', None, True)
        for nom, L, w, o in ((f'Aguja_horas_{k}', .19, .030, .120), (f'Aguja_minutos_{k}', .29, .020, .126)): A = g.pieza(nom, (0, -s*o, z)); A.viga((0, -s*o, z-.05), (0, -s*o, z+L), w, .005, 'metal', 'negro', (0, 1, 0))
def cartel_nombre(g): M = g.pieza('Cartel'); [M.cil((x, .03, 0), (x, .03, 2.75), .035, 'metal', 'gris', n=8) for x in (-1.2, 1.2)]; M.rot([(-1.5, -.012, 2.2), (1.5, -.012, 2.2), (1.5, -.012, 2.7), (-1.5, -.012, 2.7)], 'nombre'); M.rot([(1.5, .07, 2.2), (-1.5, .07, 2.2), (-1.5, .07, 2.7), (1.5, .07, 2.7)], 'nombre'); M.caja((-1.52, -.011, 2.18), (1.52, .069, 2.72), 'metal', 'azul')
def cartel_anden(n):
    def f(g): M = g.pieza('Cartel'); M.cil((0, .03, 0), (0, .03, 2.9), .03, 'metal', 'gris', n=8); M.caja((-.26, -.011, 2.38), (.26, .069, 2.90), 'metal', 'azul'); M.rot([(-.25, -.012, 2.39), (.25, -.012, 2.39), (.25, -.012, 2.89), (-.25, -.012, 2.89)], n); M.rot([(.25, .07, 2.39), (-.25, .07, 2.39), (-.25, .07, 2.89), (.25, .07, 2.89)], n)
    return f
def panel(g): M = g.pieza('Panel'); [M.cil((x, .04, 0), (x, .04, 2.05), .03, 'metal', 'verde', n=8) for x in (-.95, .95)]; M.caja((-.95, 0, .85), (.95, .08, 2.0), 'metal', 'verde', bis=.01); M.rot([(-.85, -.004, .90), (-.10, -.004, .90), (-.10, -.004, 1.93), (-.85, -.004, 1.93)], 'horario'); M.rot([(0, -.004, 1.05), (.88, -.004, 1.05), (.88, -.004, 1.75), (0, -.004, 1.75)], 'mapa')
def farola(g): M = g.pieza('Farola'); M.torno((0, 0, 0), (0, 0, 1), [(.16, 0), (.16, .10), (.09, .18), (.09, .8), (.11, .85), (.055, .95), (.045, 4.3), (.07, 4.35), (.0, 4.5)], 'metal', 'verde', 14); L = g.pieza('Lampara'); [pantalla(M, L, (s*.75, 0, 4.0), .22, 'verde', brazo=(0, 0, 4.25)) for s in (1, -1)]; M.lv < 2 and [M.tubo([(0, 0, 3.7), (s*.25, 0, 3.85), (s*.4, 0, 4.15)], .012, 'metal', 'verde', 5) for s in (1, -1)]

# ================= ENCLAVAMIENTO Y SUBESTACION =================
def enclavamiento(g):
    """cabina de enclavamiento: planta baja de ladrillo y mirador acristalado. Origen en el eje de la via"""
    M = g.pieza('Edificio'); W = g.pieza('Ventanas'); d = M.lv < 2; x0, x1, y0, y1 = 3.6, 7.6, -4.2, 4.2; b = (x0, x1, y0, y1); z1 = 3.6; hu = {'O': [(u, u+.9, .8, 2.0) for u in (1.2, 3.75, 6.3)], 'S': [(1.5, 2.5, S0+.05, 1.45)], 'N': [(1.5, 2.5, .8, 2.0)]}; caja_muros(M, *b, S0-.2, z1, .3, 'ladrillo', None, hu); M.caja((x0-.06, y0-.06, S0-.2), (x1+.06, y1+.06, S0+.35), 'piedra')
    for k, v in hu.items(): [ventana(M, W, *LADO[k](b), *h, .3, 'blanco', 2, 2) if h[2] > 0 else hoja(M, *LADO[k](b), *h, .1, .05, 'madera', 'verde', cruz=False) for h in v]
    M.caja((x0-.25, y0-.25, z1), (x1+.25, y1+.25, z1+.22), 'hormigon'); z = z1+.22; zt = z+3.0
    c = (x0-.15, x1+.15, y0-.15, y1+.15); hs = lambda L: [(.15+i*(L-.3)/n+.04, .15+(i+1)*(L-.3)/n-.04, z+.85, zt-.35) for n in (max(3, round(L/1.35)),) for i in range(n)]; h2 = {'O': hs(8.7), 'S': hs(4.3), 'N': hs(4.3), 'E': [(.9, 1.9, z+.02, z+2.2), *[h for h in hs(8.7) if h[0] > 2.4]]}; caja_muros(M, *c, z, zt, .12, 'madera', 'crema', h2)
    for k, v in h2.items(): [ventana(M, W, *LADO[k](c), *h, .12, 'verde', 1, 2, .03, None) if h[2] > z+.5 else hoja(M, *LADO[k](c), *h, .03, .04, 'madera', 'verde', cruz=False) for h in v]
    dos_aguas(M, c[0], c[1], c[2], c[3], zt, 1.1, .7, .12, 'teja', None, 'madera', 'marron', 'madera', 'crema', .1); M.rot([(x0-.17, 1.6, z1-.95), (x0-.17, -1.6, z1-.95), (x0-.17, -1.6, z1-.43), (x0-.17, 1.6, z1-.43)], 'enclavamiento'); M.caja((x0-.165, -1.64, z1-.99), (x0+.01, 1.64, z1-.39), 'metal', 'verde')
    ye = y0-.15+1.4; pasarela(M, c[1], c[1]+1.1, ye-1.3, ye+.7, z, c='verde', baranda='XY', cb='verde'); [M.perfil((c[1]+1.0, yy, S0), (c[1]+1.0, yy, z-.14), .1, .1, 'metal', 'verde') for yy in (ye-1.2, ye+.6)]; peldanos(M, (c[1]+.55, ye-7.2, S0), (c[1]+.55, ye-1.3, z), .95, 'metal', 'verde', baranda='verde')
    # palancas y mesa, que se ven por los cristales
    if d: M.caja((x0+.7, -2.6, z), (x0+1.3, 2.6, z+.35), 'metal', 'griso'); [M.viga((x0+1.0, y, z+.3), (x0+.85 if i % 4 else x0+1.35, y, z+1.45), .035, .02, 'metal', ('rojo', 'azul', 'negro', 'rojo')[i % 4], (0, 1, 0)) for i, y in enumerate(np.arange(-2.4, 2.45, .2))]
    M.cara([(c[0]+.12, c[2]+.12, z+.005), (c[1]-.12, c[2]+.12, z+.005), (c[1]-.12, c[3]-.12, z+.005), (c[0]+.12, c[3]-.12, z+.005)], 'madera', 'madera'); L = g.pieza('Lampara'); pantalla(M, L, ((x0+x1)/2, 0, zt-.25), .25); pantalla(M, L, (x0-.6, 3.6, 2.6), .2, 'verde', brazo=(x0, 3.6, 2.8))
def subestacion(g):
    """subestacion electrica: edificio, dos transformadores y portico de entrada, dentro de una valla. Origen en el centro del recinto; el frente, hacia -y"""
    M = g.pieza('Edificio'); d = M.lv < 2; W = g.pieza('Ventanas'); M.cara([(-12, -9, S0+.03), (12, -9, S0+.03), (12, 9, S0+.03), (-12, 9, S0+.03)], 'grava', 'grisc'); b = (-11., -1., -4., 4.); zt = 4.8; hu = {'S': [(.8, 2.2, 1.8, 3.4), (3.4, 6.2, S0+.1, 2.9), (7.8, 9.2, 1.8, 3.4)], 'O': [(1.5, 3.0, 1.8, 3.4), (5., 6.5, 1.8, 3.4)], 'N': [(1., 2.5, 1.8, 3.4), (4.2, 5.8, 1.8, 3.4), (7.5, 9., 1.8, 3.4)]}; caja_muros(M, *b, S0-.2, zt, .3, 'ladrillo', None, hu); M.caja((b[0]-.06, b[2]-.06, S0-.2), (b[1]+.06, b[3]+.06, S0+.4), 'hormigon', caras='xXyYZ')
    for k, v in hu.items(): [ventana(M, W, *LADO[k](b), *h, .3, 'gris', 3, 3) if h[2] > 0 else hoja(M, *LADO[k](b), *h, .12, .06, 'metal', 'gris', 'griso') for h in v]
    M.caja((b[0]-.35, b[2]-.35, zt), (b[1]+.35, b[3]+.35, zt+.35), 'hormigon'); M.caja((b[0]-.1, b[2]-.1, zt+.35), (b[1]+.1, b[3]+.1, zt+.38), 'grava', 'gris', caras='xXyYZ'); M.rot([(-7.9, -4.02, 3.5), (-4.1, -4.02, 3.5), (-4.1, -4.02, 4.12), (-7.9, -4.02, 4.12)], 'subestacion'); M.caja((-7.95, -4.015, 3.45), (-4.05, -3.95, 4.17), 'metal', 'gris')
    def aisl(p, h, r=.07): n = 6 if M.lv == 0 else 2; M.torno(p, (0, 0, 1), [(.03, 0)]+[q for i in range(n) for q in ((r, h*(i+.3)/n), (.035, h*(i+.8)/n))]+[(.03, h)], 'metal', 'marron', 10)
    for y in (-3.2, 3.2):                                          # transformadores
        x = 3.6; M.caja((x-1.7, y-1.3, S0-.2), (x+1.7, y+1.3, S0+.25), 'hormigon'); M.caja((x-1.15, y-.7, S0+.35), (x+1.15, y+.7, 1.55), 'metal', 'gris', bis=.04); M.caja((x-1.2, y-.75, 1.55), (x+1.2, y+.75, 1.65), 'metal', 'gris'); [M.viga((x+q, y-.75, S0+.3), (x+q, y+.75, S0+.3), .14, .12, 'metal', 'griso') for q in (-.8, .8)]
        for s in (1, -1): [M.caja((x-1.0+i*.17, y+s*.72, S0+.6), (x-.95+i*.17, y+s*1.08, 1.4), 'metal', 'gris') for i in range(12)] if d else M.caja((x-1.0, min(y+s*.72, y+s*1.08), S0+.6), (x+1.0, max(y+s*.72, y+s*1.08), 1.4), 'metal', 'gris')
        M.cil((x-.9, y, 2.15), (x+.5, y, 2.15), .24, 'metal', 'gris', n=16); [M.viga((x+q, y, 1.6), (x+q, y, 2.0), .06, .1, 'metal', 'griso') for q in (-.7, .3)]; [aisl((x-.6+i*.6, y+.45, 1.65), .75) for i in range(3)]; [aisl((x-.6+i*.6, y-.45, 1.65), .40, .05) for i in range(3)]
        for i in range(3): px = x-.6+i*.6; M.tubo([(px, y+.45, 2.4), (px, y+.45, 3.4), (7.8, y+.45+(i-1)*.5, 5.3)], .012, 'metal', 'aluminio', 4)
    for y in (-6.4, 0, 6.4): poste_c = [(7.8+sx*.25, y+sy*.25) for sx in (1, -1) for sy in (1, -1)]; [M.viga((px, py, S0), (7.8+(px-7.8)*.4, y+(py-y)*.4, 7.4), .08, .08, 'metal', 'galva') for px, py in poste_c]; M.caja((7.35, y-.45, S0-.2), (8.25, y+.45, S0+.15), 'hormigon'); d and [M.viga((7.8+s*.25*(1-.6*k/6), y-.25*(1-.6*k/6), S0+k*1.3), (7.8-s*.25*(1-.6*(k+1)/6), y-.25*(1-.6*(k+1)/6), S0+(k+1)*1.3), .04, .04, 'metal', 'galva') for k in range(6) for s in ((1,) if k % 2 else (-1,))]
    celosia(M, (7.8, -6.6, 6.4), (7.8, 6.6, 6.4), .35, .45, .9, c='galva', e=.06); [M.torno((7.8, y+(i-1)*.9, 6.15), (0, 0, -1), [(.02, 0)]+[q for k in range(5) for q in ((.09, .12*k+.04), (.03, .12*k+.10))]+[(.02, .7)], 'metal', 'marron', 10) for y in (-3.2, 3.2) for i in range(3)] if d else None
    # valla
    P = [(-12, -9), (3.0, -9), None, (7.2, -9), (12, -9), (12, 9), (-12, 9), (-12, -9)]
    for a, c in zip(P, P[1:]):
        if not a or not c: continue
        a, c = V((*a, S0)), V((*c, S0)); L = (c-a).length; n = max(1, round(L/2.5)); [M.cil(a+(c-a)*i/n, a+(c-a)*i/n+Z*2.2, .03, 'metal', 'galva', n=6) for i in range(n+1)] if d else None; [M.viga(a+Z*z, c+Z*z, .025, .025, 'metal', 'galva') for z in ((.1, .6, 1.1, 1.6, 2.1) if d else (.6, 1.6))]
        if M.lv == 0: k = round(L/.35); [M.viga(a+(c-a)*i/k+Z*.1, a+(c-a)*i/k+Z*2.1, .012, .012, 'metal', 'galva') for i in range(k)]
    for i, (x0, x1) in enumerate(((3.0, 5.1), (7.2, 5.1))):
        Q = g.pieza(f'Puerta_{i+1}', (x0, -9, S0)); s = 1 if x1 > x0 else -1; [Q.viga((x0, -9, S0+z), (x1-s*.03, -9, S0+z), .05, .05, 'metal', 'gris') for z in (.15, 1.1, 2.1)]; [Q.viga((x0+(x1-x0)*k/(12 if d else 3), -9, S0+.15), (x0+(x1-x0)*k/(12 if d else 3), -9, S0+2.1), .03, .03, 'metal', 'gris') for k in range(12 if d else 3)]; g.gira(f'Puerta_{i+1}', 'Puertas_abrir', 'z', [(0, 0), (4., s*88)])
    M.placa((2.2, -9.05, S0+1.5), .4, 'riesgo'); L = g.pieza('Lampara'); pantalla(M, L, (-6., -4.6, 3.15), .2, brazo=(-6., -4., 3.35)); M.cara([(-12, 9, S0-.02), (12, 9, S0-.02), (12, -9, S0-.02), (-12, -9, S0-.02)], 'grava'); [M.cara(q, 'hormigon') for q in ([(-12, -9, S0-.02), (12, -9, S0-.02), (12, -9, S0+.03), (-12, -9, S0+.03)], [(12, 9, S0-.02), (-12, 9, S0-.02), (-12, 9, S0+.03), (12, 9, S0+.03)], [(12, -9, S0-.02), (12, 9, S0-.02), (12, 9, S0+.03), (12, -9, S0+.03)], [(-12, 9, S0-.02), (-12, -9, S0-.02), (-12, -9, S0+.03), (-12, 9, S0+.03)])]

# ================= PUENTES =================
def puente_celosia(vias, L=36.):
    def f(g):
        """puente metalico de celosia con tablero para via con balasto: encima se ponen los modulos de via normales. Origen en el eje de la primera via, en un extremo; corre hacia +y"""
        M = g.pieza('Puente'); d = M.lv < 2; xa, xb = -3.35, E*(vias-1)+3.35; n = 6; p = L/n; z0, z1 = S0-.55, 7.15; c = 'gris'
        M.caja((xa+.35, 0, S0-.22), (xb-.35, L, S0-.01), 'hormigon', mundo=True)
        for x, s in ((xa, 1), (xb, -1)):
            M.caja((x+s*.35-.10, 0, S0-.1), (x+s*.35+.10, L, S0+.38), 'hormigon', mundo=True)
            M.perfil((x, 0, z0), (x, L, z0), .55, .40, 'metal', c, e=.03); M.perfil((x, p, z1), (x, L-p, z1), .45, .40, 'metal', c, e=.03)
            nudo = [(0, z0), (p, z1), (2*p, z0), (3*p, z1), (4*p, z0), (5*p, z1), (6*p, z0)]
            for a, b in zip(nudo, nudo[1:]): M.perfil((x, *a), (x, *b), .36, .32, 'metal', c, (1, 0, 0), e=.022)
            for i in range(1, n): M.perfil((x, i*p, z0), (x, i*p, z1), .24, .24, 'metal', c, (0, 1, 0), e=.016)
            if d: [M.caja((x-.23, y-.55, z-.45), (x+.23, y+.55, z+.45), 'metal', c) for y, z in nudo[1:-1]]; [M.tornillo((x+s*.235, y+i*.2, z+j*.2), (s, 0, 0), .022, .02, 'metal', 'gris') for y, z in nudo[1:-1] for i in (-2, -1, 0, 1, 2) for j in (-1.5, -.5, .5, 1.5)]
            # pasillo de servicio
            k = x-s*.95; M.cara([(min(k, x-s*.2), 0, S0), (max(k, x-s*.2), 0, S0), (max(k, x-s*.2), L, S0), (min(k, x-s*.2), L, S0)], 'rejilla', eje=(0, 1, 0)); M.cara([(min(k, x-s*.2), L, S0-.03), (max(k, x-s*.2), L, S0-.03), (max(k, x-s*.2), 0, S0-.03), (min(k, x-s*.2), 0, S0-.03)], 'rejilla', eje=(0, 1, 0)); M.barandilla([(k, 0, S0), (k, L, S0)], 1.05, 'metal', c, 2.4); M.viga((k, 0, S0-.08), (k, L, S0-.08), .06, .14, 'metal', c)
        for i in range(n+1): M.perfil((xa, i*p, S0-.55), (xb, i*p, S0-.55), .60, .28, 'metal', c, e=.025); [M.viga((x, i*p, S0-.3), (x+s*.95, i*p, S0-.12), .10, .12, 'metal', c) for x, s in ((xa, -1), (xb, 1))]
        for i in range(2*n if d else 0): M.perfil((xa+.2, (i+.5)*p/2, S0-.42), (xb-.2, (i+.5)*p/2, S0-.42), .34, .16, 'metal', c)
        for i in range(1, n): M.perfil((xa, i*p, z1), (xb, i*p, z1), .34, .24, 'metal', c); d and [M.viga((x, i*p, z1-1.0), (x+s*1.0, i*p, z1-.1), .12, .12, 'metal', c) for x, s in ((xa, 1), (xb, -1))]
        for i in range(1, n-1): M.viga((xa, i*p, z1+.12), (xb, (i+1)*p, z1+.12), .12, .10, 'metal', c); M.viga((xb, i*p, z1+.12), (xa, (i+1)*p, z1+.12), .12, .10, 'metal', c)
        [M.caja((x-.35, y-.35, z0-.55), (x+.35, y+.35, z0-.27), 'metal', 'griso') for x in (xa, xb) for y in (.4, L-.4)]
    return f
def estribo(vias, H=9.):
    def f(g):
        """estribo de piedra donde se apoya un puente y acaba el terraplen. El puente empieza en y = 0 y va hacia +y"""
        M = g.pieza('Estribo'); xa, xb = -4.35, E*(vias-1)+4.35; zb = S0-1.38; q = [(-4., S0-H), (1.1, S0-H), (.95, zb), (-.05, zb), (-.05, S0-.02), (-4., S0-.02)]; M.prisma(q, 'x', xa, xb, 'piedra'); M.caja((xa-.12, -.4, zb-.25), (xb+.12, 1.08, zb+.004), 'hormigon'); M.caja((xa-.12, -4.0, S0-.02), (xa+.35, -.05, S0+.40), 'hormigon'); M.caja((xb-.35, -4.0, S0-.02), (xb+.12, -.05, S0+.40), 'hormigon')
        for x, s in ((xa, -1), (xb, 1)):                           # aletas que contienen el talud
            q = [(-4., S0-.05), (-4., S0-H), (-4.-H*1.5, S0-H), (-4.-1., S0-.05)]; M.prisma(q, 'x', x, x-s*.6, 'piedra')
    return f
def pila(vias, H=9.):
    def f(g): M = g.pieza('Pila'); xa, xb = -4.2, E*(vias-1)+4.2; zb = S0-1.38; a = lambda e, z: [(xa-e, -1.0-e, z), (xb+e, -1.0-e, z), (xb+e+.5, 0, z), (xb+e, 1.0+e, z), (xa-e, 1.0+e, z), (xa-e-.5, 0, z)]; M.piel([a(.45, S0-H), a(0, zb-.45)], 'piedra'); M.piel([a(.15, zb-.45), a(.15, zb)], 'hormigon'); M.piel([a(.8, S0-H-.2), a(.8, S0-H+.5)], 'hormigon')
    return f
def viaducto(vias, L=12., H=12.):
    def f(g):
        """un arco de viaducto de piedra: 12 m de largo, 10 de luz. Se repite a lo largo de la via; encima van los modulos de via"""
        M = g.pieza('Viaducto'); lv = M.lv; xa, xb = -3.3, E*(vias-1)+3.3; R = 5.; zc = S0-1.35-R; zt = S0-.02; n = (20, 12, 6)[lv]; A = [pi*i/n for i in range(n+1)]; arco = [(6-R*cos(t), zc+R*sin(t)) for t in A]
        for x, s in ((xa, -1), (xb, 1)):                            # timpanos, con el arco de dovelas
            c = [(0, S0-H), (1., S0-H), *arco, (11., S0-H), (12., S0-H), (12., zt), (0, zt)]; M.poli([(x, *q) for q in (c if s > 0 else c[::-1])], 'piedra', eje=(0, 1, 0)); o = [(6-(R+.6)*cos(t), zc+(R+.6)*sin(t)) for t in A]; xo = x+s*.07
            for i in range(n): q = [(xo, *arco[i]), (xo, *arco[i+1]), (xo, *o[i+1]), (xo, *o[i])]; M.cara(q if s > 0 else q[::-1], 'hormigon', '#d8ccb4'); q = [(x, *o[i]), (x, *o[i+1]), (xo, *o[i+1]), (xo, *o[i])]; M.cara(q[::-1] if s > 0 else q, 'hormigon', '#d8ccb4'); q = [(x, *arco[i]), (x, *arco[i+1]), (xo, *arco[i+1]), (xo, *arco[i])]; M.cara(q if s > 0 else q[::-1], 'hormigon', '#d8ccb4')
            M.caja((x if s > 0 else x-.35, 0, zt-.30), (x+.35 if s > 0 else x, 12, zt), 'hormigon', '#d8ccb4', caras='xXyYzZ', mundo=True); k = sorted((x+s*.30, x)); M.caja((k[0], 0, zt), (k[1], 12, zt+1.0), 'piedra', caras='xXyYZ', mundo=True); k = sorted((x+s*.38, x-s*.06)); M.caja((k[0], 0, zt+1.0), (k[1], 12, zt+1.14), 'hormigon', '#d8ccb4', caras='xXyYzZ')
            for y0, y1 in ((0, 1.), (11., 12.)): k = sorted((x, x+s*.28)); M.caja((k[0], y0, S0-H), (k[1], y1, zc+.2), 'piedra', mundo=True); k = sorted((x, x+s*.36)); M.caja((k[0], y0, zc+.2), (k[1], y1, zc+.45), 'hormigon', '#d8ccb4')
        M.n += 1; g_ = M.n
        for i in range(n): a, b = arco[i], arco[i+1]; M.cara([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], 'piedra', eje=(1, 0, 0), nuevo=False)
        for y, s in ((1., 1), (11., -1)): q = [(xa, y, zc), (xb, y, zc), (xb, y, S0-H), (xa, y, S0-H)]; M.cara(q if s > 0 else q[::-1], 'piedra', mundo=True)
        M.cara([(xa, 0, zt), (xb, 0, zt), (xb, 12, zt), (xa, 12, zt)], 'grava', 'gris', mundo=True); M.cara([(xa, 0, S0-H), (xb, 0, S0-H), (xb, 0, zt), (xa, 0, zt)], 'piedra'); M.cara([(xb, 12, S0-H), (xa, 12, S0-H), (xa, 12, zt), (xb, 12, zt)], 'piedra'); [M.cara([(xa, b, S0-H), (xb, b, S0-H), (xb, a, S0-H), (xa, a, S0-H)], 'piedra') for a, b in ((0, 1), (11, 12))]
    return f

# ================= TUNELES =================
def seccion(vias, n, e=0.):
    """perfil interior de un tunel, de derecha a izquierda; e: grosor anadido por fuera"""
    m = E*(vias-1)/2; R, zc = (2.95, 3.85) if vias == 1 else (5.4, 2.4); R += e; return [(m+R, S0-.3)]+[(m+R*cos(t), zc+R*sin(t)) for t in np.linspace(0, pi, n+1)]+[(m-R, S0-.3)], m, R, zc
def tunel_boca(vias):
    def f(g):
        """boca de tunel de silleria con aletas. El frente mira hacia -y y el tunel sigue hacia +y"""
        M = g.pieza('Boca'); lv = M.lv; n = (22, 14, 8)[lv]; s, m, R, zc = seccion(vias, n); o = seccion(vias, n, .65)[0]; W = R+3.1; zt = zc+R+1.9; e = 1.2; h = [(x, 0, z) for x, z in s]
        fr = [(m+W, S0-.3), (m+W, zt), (m-W, zt), (m-W, S0-.3)]+[(x, z) for x, z in s[::-1]]; M.poli([(x, 0, z) for x, z in fr], 'piedra', eje=(1, 0, 0)); M.poli([(x, e, z) for x, z in fr[::-1]], 'piedra', eje=(1, 0, 0))
        M.n += 1
        for a, b in zip(s, s[1:]): M.cara([(a[0], 0, a[1]), (a[0], e, a[1]), (b[0], e, b[1]), (b[0], 0, b[1])][::-1], 'piedra', eje=(0, 1, 0), nuevo=False)
        for i in range(len(s)-1):                                   # arco de dovelas, resaltado
            a, b, c, k = s[i], s[i+1], o[i+1], o[i]; M.cara([(a[0], -.12, a[1]), (b[0], -.12, b[1]), (c[0], -.12, c[1]), (k[0], -.12, k[1])][::-1], 'hormigon', '#d8ccb4'); M.cara([(k[0], -.12, k[1]), (c[0], -.12, c[1]), (c[0], 0, c[1]), (k[0], 0, k[1])][::-1], 'hormigon', '#d8ccb4'); M.cara([(a[0], -.12, a[1]), (b[0], -.12, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], 'hormigon', '#d8ccb4')
        M.prisma([(m-.35, zc+R-.12), (m+.35, zc+R-.12), (m+.5, zc+R+.85), (m-.5, zc+R+.85)], 'y', -.26, 0.02, 'hormigon', '#d8ccb4'); M.caja((m-W-.15, -.2, zt), (m+W+.15, e+.1, zt+.35), 'hormigon', '#d8ccb4'); M.caja((m-W, -.1, zt-.55), (m+W, .02, zt-.35), 'hormigon', '#d8ccb4'); M.rot([(m-.6, -.03, zc+R+.92), (m+.6, -.03, zc+R+.92), (m+.6, -.03, zc+R+1.31), (m-.6, -.03, zc+R+1.31)], 'tunel')
        for q in (1, -1): x = m+q*W; M.caja((x-.5 if q > 0 else x-.12, -.22, S0-.3), (x+.12 if q > 0 else x+.5, e, zt), 'piedra', mundo=True)
        for q in (1, -1):                                          # aletas en talud
            x = m+q*W; k = sorted((x-q*.6, x)); L = (zt-S0)*1.25; M.prisma([(-.2, S0-.3), (-.2, zt-.4), (-L, S0+.25), (-L, S0-.3)], 'x', *k, 'piedra'); M.piel([[(k[0]-.06, y, z), (k[1]+.06, y, z), (k[1]+.06, y, z+.16), (k[0]-.06, y, z+.16)] for y, z in ((-L-.1, S0+.18), (-.2, zt-.4))], 'hormigon', '#d8ccb4')
        [M.cara([(a, e, S0-.3), (b, e, S0-.3), (b, 0, S0-.3), (a, 0, S0-.3)], 'piedra') for a, b in ((m-W, m-R), (m+R, m+W))]
        for q in (1, -1): x = m+q*W; M.cara([(x, 0, S0-.3), (x, e, S0-.3), (x, e, zt), (x, 0, zt)][::q], 'piedra')
    return f
def tunel_tramo(vias, L=6.):
    def f(g):
        """6 m de revestimiento interior, que se repite y se dobla como la via. Solo se ve por dentro"""
        M = g.pieza('Tunel'); lv = M.lv; n = (20, 12, 7)[lv]; s, m, R, zc = seccion(vias, n); o = seccion(vias, n, .35)[0]; ys = [L*i/(4 if lv == 0 else 2 if lv == 1 else 1) for i in range((5, 3, 2)[lv])]; M.n += 1; v = 0
        for a, b in zip(s, s[1:]):
            l = math.dist(a, b); [M.cara([(a[0], p, a[1]), (a[0], q, a[1]), (b[0], q, b[1]), (b[0], p, b[1])][::-1], 'hormigon', '#8f8a80', eje=(0, 1, 0), nuevo=False) for p, q in zip(ys, ys[1:])]; v += l
        for a, b in zip(o, o[1:]): M.cara([(a[0], 0, a[1]), (a[0], L, a[1]), (b[0], L, b[1]), (b[0], 0, b[1])], 'hormigon', 'griso', eje=(0, 1, 0))
        for i in range(len(s)-1):
            for y, r in ((0, 1), (L, -1)): M.cara([(s[i][0], y, s[i][1]), (s[i+1][0], y, s[i+1][1]), (o[i+1][0], y, o[i+1][1]), (o[i][0], y, o[i][1])][::-r], 'hormigon', 'griso')
        for q in (0, 1): a, b = (s[0], o[0]) if q == 0 else (o[-1], s[-1]); M.cara([(a[0], L, a[1]), (b[0], L, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], 'hormigon', 'griso')
        for q in (1, -1): x = m+q*(R-.02); k = sorted((x, x-q*.35)); M.caja((k[0], 0, S0-.3), (k[1], L, S0+.45), 'hormigon', mundo=True); M.lv < 2 and M.cil((x-q*.06, 0, 1.6), (x-q*.06, L, 1.6), .035, 'metal', 'negro', n=6)
        G_ = g.pieza('Lampara'); x = m+R-.04; M.lv < 2 and M.caja((x-.12, 2.7, 2.35), (x, 3.3, 2.55), 'metal', 'gris'); G_.caja((x-.125, 2.75, 2.32), (x-.02, 3.25, 2.351), 'M_Lampara', caras='xXyYz')
    return f

F = lambda nombre, tipo, notas, **k: {'nombre': nombre, 'tipo': tipo, **k, 'notas': notas}; MB = 'Mueble de andén: origen en su centro, a la altura del suelo donde se pone. Medidas supuestas.'
MODELOS = {
 'Anden_6': (anden, F('Andén lateral, 6 m', 'anden', 'Se repite a lo largo de la vía. Ancho supuesto.', lado='derecha', largo_m=6.0, altura_m=HA, borde_m=AX, ancho_m=4.25)),
 'Anden_Central_6': (anden_central, F('Andén central, 6 m', 'anden', 'Entre dos vías separadas 9 m. Origen en el eje de la de la izquierda.', lado='derecha', largo_m=6.0, altura_m=HA, borde_m=AX, ancho_m=5.5, entrevia_m=9.0)),
 'Anden_Rampa': (rampa_anden(False), F('Final de andén lateral, en rampa', 'anden', 'Mide 9 m. Para el otro extremo se usa Anden_Rampa_Fin, que es su reflejo.', lado='derecha', largo_m=9.0, altura_m=HA, borde_m=AX)),
 'Anden_Rampa_Fin': (rampa_anden(False, True), F('Final de andén lateral, en rampa, al otro extremo', 'anden', 'Mide 9 m. Empieza donde acaba el andén y baja hacia +Z.', lado='derecha', largo_m=9.0, altura_m=HA, borde_m=AX)),
 'Anden_Central_Rampa': (rampa_anden(True), F('Final de andén central, en rampa', 'anden', 'Mide 9 m. Para el otro extremo se coloca girado 180°, con el origen en la otra vía.', lado='derecha', largo_m=9.0, altura_m=HA, borde_m=AX, entrevia_m=9.0)),
 'Marquesina_6': (marquesina(False), F('Marquesina de andén lateral, 6 m', 'anden', 'Se repite con los módulos de andén. Medidas supuestas.', lado='derecha', largo_m=6.0, luces=['Lampara'])),
 'Marquesina_Central_6': (marquesina(True), F('Marquesina de andén central, 6 m', 'anden', 'Para el andén entre dos vías a 9 m. Medidas supuestas.', lado='derecha', largo_m=6.0, luces=['Lampara'])),
 'Edificio_Viajeros': (edificio, F('Edificio de viajeros', 'edificio', 'Dos plantas y dos alas, con reloj. La fachada queda a 6 m del eje de la vía, justo detrás del andén de 4,25 m. Las agujas del reloj giran sobre el eje de la derecha (X). Medidas supuestas, sin copiar ninguna estación real.', lado='derecha', fachada_m=AX+4.25, altura_m=HA, luces=['Lampara', 'Ventanas'])),
 'Paso_Superior': (paso_superior, F('Paso superior entre andenes', 'anden', 'Cruza dos vías a 4,50 m con andenes laterales a los dos lados. El piso está a 6,75 m, por encima del hilo de contacto. Medidas supuestas.', vias=2, luces=['Lampara'])),
 'Paso_Vias': (paso_vias, F('Paso de tablones entre andenes', 'anden', 'A la altura del carril. Se pone encima de un módulo de vía recta. Mide 3 m.', largo_m=3.0)),
 'Banco': (banco, F('Banco', 'mobiliario', MB)), 'Papelera': (papelera, F('Papelera', 'mobiliario', MB)), 'Reloj': (reloj, F('Reloj de andén', 'mobiliario', MB+' Las agujas vienen a las doce. Las de la cara 1 giran en el sentido de las agujas alrededor de +Z; las de la 2, al revés.')),
 'Cartel_Estacion': (cartel_nombre, F('Cartel con el nombre de la estación', 'mobiliario', MB+' El nombre es de ejemplo.')), 'Cartel_Anden_1': (cartel_anden('anden1'), F('Cartel de vía 1', 'mobiliario', MB)), 'Cartel_Anden_2': (cartel_anden('anden2'), F('Cartel de vía 2', 'mobiliario', MB)), 'Panel_Horarios': (panel, F('Panel de horarios y plano', 'mobiliario', MB)), 'Farola_Anden': (farola, F('Farola de andén', 'mobiliario', MB, luces=['Lampara'])),
 'Cabina_Enclavamiento': (enclavamiento, F('Cabina de enclavamiento', 'edificio', 'Con el mirador acristalado y las palancas dentro. Medidas supuestas.', lado='derecha', luces=['Lampara', 'Ventanas'])),
 'Subestacion': (subestacion, F('Subestación eléctrica', 'edificio', 'Recinto de 24 × 18 m. Origen en su centro; el frente, hacia atrás (−Z). Medidas supuestas.', animaciones={'Puertas_abrir': 4.0}, luces=['Lampara', 'Ventanas'])),
 **{f'Puente_Celosia_{v}': (puente_celosia(v), F(f'Puente metálico de celosía, {t}', 'puente', 'Mide 36 m. Tiene tablero para vía con balasto: los módulos de vía siguen por encima como en tierra. Cabe la catenaria. Medidas supuestas.', vias=v, largo_m=36.0)) for v, t in ((1, 'vía única'), (2, 'vía doble'))},
 **{f'Estribo_{v}': (estribo(v), F(f'Estribo de puente, {t}', 'puente', 'Para los dos extremos de un puente de celosía; el del final se gira 180°. Baja 9 m; se hunde en el terreno lo que haga falta. Medidas supuestas.', vias=v)) for v, t in ((1, 'vía única'), (2, 'vía doble'))},
 **{f'Pila_{v}': (pila(v), F(f'Pila de puente, {t}', 'puente', 'Entre dos puentes de celosía seguidos. Baja 9 m. Medidas supuestas.', vias=v)) for v, t in ((1, 'vía única'), (2, 'vía doble'))},
 **{f'Viaducto_{v}': (viaducto(v), F(f'Arco de viaducto de piedra, {t}', 'puente', 'Mide 12 m y se repite a lo largo de la vía recta. Baja 12 m. Los módulos de vía van encima. Medidas supuestas.', vias=v, largo_m=12.0)) for v, t in ((1, 'vía única'), (2, 'vía doble'))},
 **{f'Tunel_Boca_{v}': (tunel_boca(v), F(f'Boca de túnel, {t}', 'tunel', 'El frente mira hacia atrás (−Z) y el túnel sigue hacia +Z; la otra boca se gira 180°. Cabe la catenaria con el sustentador bajado. Medidas supuestas.', vias=v)) for v, t in ((1, 'vía única'), (2, 'vía doble'))},
 **{f'Tunel_Tramo_{v}': (tunel_tramo(v), F(f'Interior de túnel, {t}, 6 m', 'tunel', 'Se repite y se dobla igual que la vía. Medidas supuestas.', vias=v, largo_m=6.0, doblable=True, luces=['Lampara'])) for v, t in ((1, 'vía única'), (2, 'vía doble'))}}
if __name__ == '__main__': lanzar('estacion', MODELOS)
