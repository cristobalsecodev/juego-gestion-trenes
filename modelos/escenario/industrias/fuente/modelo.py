"""Industrias: de donde sale y a donde va cada mercancia. Cada una es un solo modelo, al lado derecho de su via, con el punto donde se carga o descarga.
Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from obra import *
S0 = TIERRA; MX = ANDEN_X; MODELOS = {}
class _M(Modelo):
    """aqui todo es grande: el dibujo se corre de una tira a otra para que no se note que se repite"""
    def pieza(s, *a, **k): M = super().pieza(*a, **k); M.mezcla = 1; return M
import kit; kit.Modelo = _M
def pon(n, fn, nombre, produce, consume, puntos, huella, notas='', **k):
    """puntos: [(mercancias, operacion, (x, altura, y))]. huella: (x0, y0, x1, y1), lo que ocupa a la derecha de la via"""
    MODELOS[n] = (fn, {'nombre': nombre, 'tipo': 'industria', 'lado': 'derecha', 'produce': produce, 'consume': consume, 'puntos': [{'nodo': 'Carga' if i == 0 else f'Carga_{i+1}', 'mercancias': m, 'operacion': o, 'posicion_m': list(p)} for i, (m, o, p) in enumerate(puntos)], 'huella_m': [list(huella)], **k, 'notas': notas})
def carga(g, *p): [g.nodo('Carga' if i == 0 else f'Carga_{i+1}', q) for i, q in enumerate(p)]

# ================= PIEZAS =================
def solera(M, x0, x1, y0, y1, t='hormigon', c=None, z=.03): M.caja((x0, y0, S0-.5), (x1, y1, S0+z), t, c, caras='xXyYZ', mundo=True)
def pared(k, b): a, u = LADO[k](b); u = V((*u, 0)); return V((*a, 0)), u, V((u.y, -u.x, 0))
def banda(M, W, k, b, u0, u1, z0, z1, paso=1.8, c='blanco', filas=1):
    """ventanal corrido por fuera de una pared: un cristal y su reja de perfiles"""
    a, u, n = pared(k, b); P = lambda x, z, o: a+u*x+Z*z+n*o; W.cara([P(u0, z0, .03), P(u1, z0, .03), P(u1, z1, .03), P(u0, z1, .03)], 'M_Ventana')
    if M.lv == 2: return
    for z in (z0, z1): M.viga(P(u0-.06, z, .03), P(u1+.06, z, .03), .10, .09, 'metal', c, n)
    m = max(1, round((u1-u0)/paso)); [M.viga(P(u0+(u1-u0)*i/m, z0, .03), P(u0+(u1-u0)*i/m, z1, .03), .10 if i in (0, m) else .05, .08, 'metal', c, n) for i in range(m+1)]
    if M.lv == 0: [M.viga(P(u0, z0+(z1-z0)*i/filas, .03), P(u1, z0+(z1-z0)*i/filas, .03), .04, .07, 'metal', c, n) for i in range(1, filas)]
def porton(M, k, b, u0, u1, z1, c='verde', z0=S0+.03):
    a, u, n = pared(k, b); hoja(M, (a.x, a.y), (u.x, u.y), u0, u1, z0, z1, -.10, .10, 'chapa', c, c, False); P = lambda x, z: a+u*x+Z*z+n*.06
    if M.lv < 2: [M.viga(p, q, .18, .16, 'metal', 'griso', n) for p, q in ((P(u0-.08, z0), P(u0-.08, z1+.1)), (P(u1+.08, z0), P(u1+.08, z1+.1)), (P(u0-.17, z1+.09), P(u1+.17, z1+.09)))]
def cuerpo(M, b, z1, t='chapa', c='grisc', zoc=1.1, techo=True, ct='gris', z0=S0-.3):
    """volumen cerrado con zocalo de hormigon y peto en la cubierta plana"""
    x0, x1, y0, y1 = b; M.caja((x0, y0, z0), (x1, y1, z1), t, c, caras='xXyY', mundo=True)
    if zoc: M.caja((x0-.05, y0-.05, z0), (x1+.05, y1+.05, S0+zoc), 'hormigon', None, caras='xXyYZ', mundo=True)
    if techo: M.cara([(x0, y0, z1-.35), (x1, y0, z1-.35), (x1, y1, z1-.35), (x0, y1, z1-.35)], 'grava', ct); [M.viga(p, q, .22, .40, 'metal', ct) for p, q in (((x0, y0, z1-.18), (x1, y0, z1-.18)), ((x1, y0, z1-.18), (x1, y1, z1-.18)), ((x1, y1, z1-.18), (x0, y1, z1-.18)), ((x0, y1, z1-.18), (x0, y0, z1-.18)))]
def nave(g, b, h, alto, c='grisc', ct='gris', eje='y', t='chapa', zoc=1.1, luz=True, tubos=True, vent=3, techo='chapa', W=None):
    """nave a dos aguas. eje: hacia donde corre la cumbrera"""
    M = g.pieza('Edificio'); W = W or g.pieza('Ventanas'); cuerpo(M, b, h, t, c, zoc, False); x0, x1, y0, y1 = b
    B = b if eje == 'y' else (y0, y1, -x1, -x0); giro = 0 if eje == 'y' else 90
    with M.en(giro=giro):
        dos_aguas(M, *B, h, alto, .35, .14, techo, ct, 'metal', 'griso', t, c, .2); m = (B[0]+B[1])/2; k = alto/(m-B[0]); L = B[3]-B[2]
        for i in range(vent if M.lv < 2 else 0): y = B[2]+L*(i+.5)/vent; M.torno((m, y, h+alto), (0, 0, 1), [(.45, 0), (.45, .7), (.70, .75), (.70, 1.0), (0, 1.25)], 'metal', 'aluminio', 12)
    if luz:                                                        # planchas translucidas en los faldones
        R = Matrix.Rotation(math.radians(giro), 4, 'Z'); n = max(2, round(L/9)); e = .14*math.sqrt(1+k*k)+.03
        for i in range(n):
            y = B[2]+L*(i+.5)/n
            for s in (-1, 1): f0, f1 = .25, .75; w = m-B[0]; q = [(m+s*w*f1, y-.6, h+alto*(1-f1)+e), (m+s*w*f1, y+.6, h+alto*(1-f1)+e), (m+s*w*f0, y+.6, h+alto*(1-f0)+e), (m+s*w*f0, y-.6, h+alto*(1-f0)+e)]; q = [R @ V(p) for p in q]; W.cara(q if (q[1]-q[0]).cross(q[2]-q[1]).z > 0 else q[::-1], 'M_Ventana')
    if tubos and M.lv == 0:
        n = max(2, round(L/12)); [M.cil(p, V((p[0], p[1], h-.1)), .07, 'metal', 'griso', n=6, tapas=False) for i in range(n+1) for s in (0, 1) for p in [(x0-.10 if s == 0 else x1+.10, y0+.3+(y1-y0-.6)*i/n, S0) if eje == 'y' else (x0+.3+(x1-x0-.6)*i/n, y0-.10 if s == 0 else y1+.10, S0)]]
    return M, W
def sierra(g, b, h, n, alto=2.6, c='grisc', ct='gris', t='chapa', zoc=1.1):
    """nave de cubierta en dientes de sierra, con los cristales mirando a +y"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); cuerpo(M, b, h, t, c, zoc, False); x0, x1, y0, y1 = b; p = (y1-y0)/n
    for i in range(n):
        a, d = y0+p*i, y0+p*(i+1); q = d-.5; M.cara([(x0-.2, a, h), (x1+.2, a, h), (x1+.2, q, h+alto), (x0-.2, q, h+alto)], 'chapa', ct, eje=(1, 0, 0)); M.cara([(x1+.2, q, h+alto), (x1+.2, d, h), (x0-.2, d, h), (x0-.2, q, h+alto)], 'metal', c); W.cara([(x1-.5, q+.06, h+alto*.90), (x1-.5, d-.08, h+alto*.12), (x0+.5, d-.08, h+alto*.12), (x0+.5, q+.06, h+alto*.90)], 'M_Ventana')
        for x, s in ((x0-.2, -1), (x1+.2, 1)): f = [(x, a, h), (x, d, h), (x, q, h+alto)]; M.cara(f if s > 0 else f[::-1], t, c)
        if M.lv == 0: m = max(2, round((x1-x0)/3)); [M.viga((x0+.5+(x1-x0-1)*j/m, q+.09, h+alto*.9), (x0+.5+(x1-x0-1)*j/m, d-.05, h+alto*.12), .06, .06, 'metal', 'blanco', (0, 1, .3)) for j in range(m+1)]
    M.caja((x0-.2, y0-.02, h-.12), (x1+.2, y1+.02, h), 'metal', 'griso', caras='xXyYz'); return M, W
def oficina(g, b, plantas=2, c='#e9e4d8', t='revoco', banda_c='griso', puerta='S', hp=3.2):
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); z1 = S0+plantas*hp+.7; cuerpo(M, b, z1, t, c, .5, ct='grisc')
    for k in 'SENO':
        L = b[1]-b[0] if k in 'SN' else b[3]-b[2]
        for i in range(plantas):
            z = S0+i*hp+1.0
            if k == puerta and i == 0: banda(M, W, k, b, .8, L/2-1.2, z, z+1.5, 1.4, banda_c); banda(M, W, k, b, L/2+1.2, L-.8, z, z+1.5, 1.4, banda_c); banda(M, W, k, b, L/2-.9, L/2+.9, S0+.05, S0+2.5, .9, 'griso'); a, u, n = pared(k, b); p = a+u*(L/2-1.6)+Z*(S0+2.75); q = a+u*(L/2+1.6)+Z*(S0+2.75); M.viga(p+n*.7, q+n*.7, 1.4, .14, 'hormigon', None)
            else: banda(M, W, k, b, .8, L-.8, z, z+1.5, 1.4, banda_c)
    if M.lv < 2: x, y = (b[0]+b[1])/2, (b[2]+b[3])/2; [M.caja((x+i*1.8-.6, y-.5, z1-.35), (x+i*1.8+.6, y+.5, z1+.55), 'metal', 'grisc') for i in (-1, 1)]
def chimenea(g, M, x, y, h, r0, r1, t='hormigon', c=None, franjas=False, nodo='Humo', z0=S0-.3, n=24):
    """chimenea; arriba lleva un nodo para el humo"""
    f = lambda z: r0+(r1-r0)*(z-z0)/(h-z0); zf = h-min(h*.35, 30) if franjas else h; M.torno((x, y, z0), (0, 0, 1), [(f(z0), 0), (f(zf), zf-z0)], t, c, n, tapas=False)
    if franjas: q = 5; e = (h-zf)/q; [M.torno((x, y, zf+e*i), (0, 0, 1), [(f(zf+e*i)+.01, 0), (f(zf+e*(i+1))+.01, e)], 'metal', 'rojo' if i % 2 == 0 else 'blanco', n, tapas=False) for i in range(q)]
    M.torno((x, y, h-.5), (0, 0, 1), [(r1+.02, 0), (r1+.16, .1), (r1+.16, .5), (r1*.72, .5), (r1*.72, -1.2)], 'metal' if franjas or t == 'metal' else t, 'griso' if franjas or t == 'metal' else c, n, tapas=False); M.cara([(x+r1*.75*cos(a), y+r1*.75*sin(a), h-1.1) for a in np.linspace(0, 2*pi, 8, endpoint=False)], 'metal', 'negro')
    if h > 25 and M.lv < 2:
        for z in (h*.5, h-3.): R = f(z); k = 16; q = [(x+(R+.8)*cos(2*pi*i/k), y+(R+.8)*sin(2*pi*i/k), z) for i in range(k)]; M.torno((x, y, z-.08), (0, 0, 1), [(R, 0), (R+.9, 0), (R+.9, .08), (R, .08)], 'metal', 'griso', 16, tapas=False); M.lv == 0 and M.barandilla([*q, q[0]], 1.0, 'metal', 'griso', 3)
    g.nodo(nodo, (x, y, h))
def cinta(M, a, b, w=2.0, h=2.2, c='grisc', apoyos=(.35, .7), cerrada=True):
    """galeria inclinada con la cinta dentro, sobre pilares"""
    a, b = V(a), V(b); u = (b-a).normalized(); x = u.cross(Z).normalized(); n = x.cross(u); P = lambda p, i, j: p+x*i+n*j
    if cerrada: M.piel([[P(p, -w/2, 0), P(p, w/2, 0), P(p, w/2, h*.85), P(p, 0, h), P(p, -w/2, h*.85)] for p in (a, b)], ['metal', 'chapa', 'chapa', 'chapa', 'chapa'], c); M.viga(a+x*w/2, b+x*w/2, .18, .26, 'metal', 'griso'); M.viga(a-x*w/2, b-x*w/2, .18, .26, 'metal', 'griso')
    else: celosia(M, a, b, w, .8, 1.8, 'metal', 'azulc', e=.09, caras=2); M.piel([[P(p, -w*.36, .45), P(p, w*.36, .45), P(p, w*.36, .52), P(p, -w*.36, .52)] for p in (a, b)], 'metal', 'gomma')
    for t in apoyos:
        p = a+(b-a)*t
        if p.z-S0 < 2: continue
        k = .8+(p.z-S0)*.05
        for s in (1, -1): q = p+x*s*k; M.perfil((q.x, q.y, S0-.1), p+x*s*w*.42-n*.1, .24, .20, 'metal', 'griso', u); M.caja((q.x-.4, q.y-.4, S0-.3), (q.x+.4, q.y+.4, S0+.15), 'hormigon')
        m = max(1, int((p.z-S0)/5))
        for i in range(m) if M.lv < 2 else (): t0, t1 = i/m, (i+1)/m; F = lambda s, t: V((p.x, p.y, 0))+x*s*(k*(1-t)+w*.42*t)+Z*(S0+(p.z-S0)*t); M.viga(F(1, t0), F(-1, t1), .10, .06, 'metal', 'griso'); M.viga(F(-1, t0), F(1, t1), .10, .06, 'metal', 'griso')
def tanque(M, x, y, r, h, c='blanco', techo=.09, escal=True, foso=None, a0=0.):
    """deposito cilindrico con escalera de caracol y barandilla"""
    n = 30; M.torno((x, y, S0-.2), (0, 0, 1), [(r+.4, 0), (r+.4, .35), (r, .35)], 'hormigon', None, n, tapas=False); M.torno((x, y, S0), (0, 0, 1), [(r, 0), (r, h)], 'metal', c, n, tapas=False); M.torno((x, y, S0+h), (0, 0, 1), [(r+.04, -.15), (r+.08, .02), (r*.5, r*techo*.6), (0, r*techo)], 'metal', c, n, tapas=False)
    if M.lv < 2:
        [M.torno((x, y, S0+h*q), (0, 0, 1), [(r, 0), (r+.09, .02), (r+.09, .12), (r, .14)], 'metal', c, n, tapas=False) for q in ((.33, .66, .93) if M.lv == 0 else (.93,))]; k = 18 if M.lv == 0 else 6; q = [(x+(r-.05)*cos(2*pi*i/k), y+(r-.05)*sin(2*pi*i/k), S0+h+.02) for i in range(k+1)]; M.barandilla(q, 1.0, 'metal', 'grisc', 2.4 if M.lv == 0 else 9)
    if escal and M.lv < 2:
        m = int(h/.34) if M.lv == 0 else 10; A = lambda i: a0+(h/.75)/r*i/m; E = [(x+(r+R)*cos(A(i)), y+(r+R)*sin(A(i)), S0+h*(i+1)/m) for i in range(m) for R in (.08, .85)]
        for i in range(m): p, q = V(E[2*i]), V(E[2*i+1]); d = (q-p).cross(Z).normalized()*.16*(1 if M.lv == 0 else 3); M.piel([[p-d-Z*.04, p+d-Z*.04, p+d, p-d], [q-d-Z*.04, q+d-Z*.04, q+d, q-d]], 'metal', 'griso')
        M.barandilla([V(E[2*i+1]) for i in range(0, m, max(1, m//10))], 1.0, 'metal', 'amarillo', 9.)
def esfera(M, x, y, r, c='blanco'):
    z = S0+r+2.2; k = 12 if M.lv == 0 else 8 if M.lv == 1 else 6; M.torno((x, y, z-r), (0, 0, 1), [(r*sin(pi*i/k), r-r*cos(pi*i/k)) for i in range(k+1)], 'metal', c, 24, tapas=False)
    for i in range(8): a = 2*pi*i/8; M.cil((x+r*.98*cos(a), y+r*.98*sin(a), S0-.2), (x+r*.98*cos(a), y+r*.98*sin(a), z), .28, 'metal', c, n=10); M.lv < 2 and M.viga((x+r*.98*cos(a), y+r*.98*sin(a), S0+1), (x+r*.98*cos(a+pi/4), y+r*.98*sin(a+pi/4), z-1.5), .09, .09, 'metal', 'gris')
    M.torno((x, y, z+r-.1), (0, 0, 1), [(1.4, 0), (1.4, .15), (0, .15)], 'metal', 'griso', 14); M.lv < 2 and M.barandilla([(x+1.35*cos(a), y+1.35*sin(a), z+r+.05) for a in np.linspace(0, 2*pi, 9)], 1.0)
    if M.lv < 2: M.tubo([(x+r+1.2, y+1, S0), (x+r+1.2, y-1, z*.6), (x+r*.75, y-.4, z+r*.72), (x+1.2, y, z+r)], .12, 'metal', 'amarillo', 6)
def torre_proceso(M, x, y, r, h, c='aluminio', plataformas=3, z0=S0-.2, n=14):
    """columna vertical con plataformas y escalera"""
    M.torno((x, y, z0), (0, 0, 1), [(r*1.25, 0), (r, 1.6), (r, h-z0-r*.6), (r*.8, h-z0-r*.25), (0, h-z0)], 'metal', c, n, tapas=False)
    if M.lv == 2: return
    for i in range(plataformas):
        z = z0+(h-z0)*(i+1)/(plataformas+.6); M.torno((x, y, z), (0, 0, 1), [(r, 0), (r+1.0, 0), (r+1.0, .08), (r, .08)], 'metal', 'griso', 14, tapas=False); M.lv == 0 and M.barandilla([(x+(r+.95)*cos(a), y+(r+.95)*sin(a), z+.08) for a in np.linspace(0, 2*pi, 9)], 1.0, 'metal', 'amarillo', 4)
    M.lv == 0 and M.escalera(x+r+.02, y, S0, h-r, (1, 0))
def tubos(M, pts, r=.18, c='aluminio', n=3, sep=.5, lado=(0, 1, 0)): L = V(lado); [M.tubo([V(p)+L*sep*(i-(n-1)/2) for p in pts], r, 'metal', c, 7 if M.lv == 0 else 5, codo=.6) for i in range(0, n, (1, 2, n)[M.lv])]
def tolva_via(M, y, z=5.5, c='verdec', X=2.95, L=3.2, alto=11, granel=('grava', 'carbon')):
    """tolva a caballo de la via, con la boca a la altura z"""
    for s in (1, -1):
        for yy in (-L, L): pata(M, s*X, y+yy, S0, alto-.4, .32, .32, c='griso', dado=.9)
        for a, b in (((-L, S0+.3), (L, 5.6)), ((L, S0+.3), (-L, 5.6))): M.viga((s*X, y+a[0], a[1]), (s*X, y+b[0], b[1]), .12, .06, 'metal', 'griso', (1, 0, 0))
        M.perfil((s*X, y-L, z+.5), (s*X, y+L, z+.5), .30, .20, 'metal', 'griso')
    for yy in (-L, L): M.perfil((-X, y+yy, z+.5), (X, y+yy, z+.5), .34, .20, 'metal', 'griso')
    q = [(X-.25, L-.15, alto), (X-.25, L-.15, z+2.4), (.6, .9, z+.5), (.6, .9, z)]; M.piel([[(-a, y-b, k), (a, y-b, k), (a, y+b, k), (-a, y+b, k)] for a, b, k in q], 'chapa', c, tapas=False); M.cara([(-.6, y+.9, z+.01), (.6, y+.9, z+.01), (.6, y-.9, z+.01), (-.6, y-.9, z+.01)], 'metal', 'negro')
    M.cara([(-X+.3, y-L+.2, alto-.5), (X-.3, y-L+.2, alto-.5), (X-.3, y+L-.2, alto-.5), (-X+.3, y+L-.2, alto-.5)], *granel); M.lv < 2 and [M.viga(p, r, .12, .14, 'metal', 'griso') for k in (z+2.4, alto) for p, r in (((-X+.2, y-L+.1, k), (X-.2, y-L+.1, k)), ((-X+.2, y+L-.1, k), (X-.2, y+L-.1, k)), ((-X+.2, y-L+.1, k), (-X+.2, y+L-.1, k)), ((X-.2, y-L+.1, k), (X-.2, y+L-.1, k)))]
def foso_via(M, y0, y1):
    """rejillas de descarga junto a los carriles y foso tapado"""
    G = ANCHO/2; [M.caja((a, y0, -.45), (b, y1, -.17), 'rejilla', 'griso') for a, b in ((.105-G, G-.105), (EJE_CARRIL+.12, 2.1), (-2.1, -EJE_CARRIL-.12))]
def muelle(M, y0, y1, w=4., x0=MX, h=1.2, marquesina=0.):
    M.caja((x0, y0, S0-.3), (x0+w, y1, h), 'hormigon', None, caras='xXyYZ', mundo=True); M.viga((x0+.075, y0, h-.04), (x0+.075, y1, h-.04), .13, .10, 'metal', 'amarillo'); M.lv < 2 and [M.caja((x0-.0, y, h-.45), (x0+.0+.001, y+.3, h-.12), 'metal', 'gomma', caras='x') for y in np.arange(y0+1, y1-1, 3)]
def farola(M, L, x, y, h=9., d=(-1, 0)): M.torno((x, y, S0-.2), (0, 0, 1), [(.12, 0), (.07, h)], 'metal', 'galva', 8); p = V((x, y, S0+h-.2)); q = p+V((*d, 0))*1.3+Z*.15; M.tubo([p, q], .045, 'metal', 'galva', 6); foco(M, L, q, (d[0]*.3, d[1]*.3, -1), .2)
def pila(M, x, y, z, w, l, h, t, c, bis=0): M.caja((x-w/2, y-l/2, z), (x+w/2, y+l/2, z+h), t, c, caras='xXyYZ', bis=bis if M.lv == 0 else 0)
def valla(M, p, h=2.2, c='galva', paso=3.):
    """cercado de malla: postes, y la malla solo como tres hilos y un liston"""
    for a, b in zip(p, p[1:]):
        a, b = V((*a, S0)), V((*b, S0)); L = (b-a).length; n = max(1, round(L/paso)); [M.cil(a+(b-a)*i/n-Z*.2, a+(b-a)*i/n+Z*h, .035, 'metal', c, n=5) for i in range(n+1 if M.lv < 2 else 0)]; [M.viga(a+Z*z, b+Z*z, .03, .03, 'metal', c) for z in ((.1, h*.36, h*.68, h) if M.lv < 2 else (h*.5, h))]

# ================= CARBON Y ENERGIA =================
def mina(g):
    """pozo minero: castillete con poleas que giran, casa de maquinas de ladrillo, lavadero y tolva sobre la via"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; X, Y = 34., 6.; H = 29.; solera(M, 4.2, 66, -27, 27, 'asfalto', 'griso')
    # castillete
    for sx in (-1, 1):
        for sy in (-1, 1): M.perfil((X+sx*3.2, Y+sy*2.6, S0), (X+sx*1.7, Y+sy*1.9, H), .42, .36, 'metal', 'verde', (1, 0, 0), e=.03); M.caja((X+sx*3.2-.7, Y+sy*2.6-.7, S0-.3), (X+sx*3.2+.7, Y+sy*2.6+.7, S0+.4), 'hormigon')
    for sy in (-1, 1): M.perfil((X+15, Y+sy*3.0, S0), (X+1.7, Y+sy*1.9, H-1.5), .50, .40, 'metal', 'verde', (0, 1, 0), e=.03); M.caja((X+14.2, Y+sy*3-.8, S0-.3), (X+15.8, Y+sy*3+.8, S0+.5), 'hormigon')
    F = lambda sx, sy, z: V((X+sx*(3.2-1.5*(z-S0)/(H-S0)), Y+sy*(2.6-.7*(z-S0)/(H-S0)), z)); zs = np.linspace(S0, H, 8 if d else 3)
    for a, b in zip(zs, zs[1:]):
        for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): M.viga(F(*p, a), F(*q, b), .14, .10, 'metal', 'verde'); d and M.viga(F(*q, a), F(*p, b), .14, .10, 'metal', 'verde'); M.viga(F(*p, b), F(*q, b), .18, .18, 'metal', 'verde')
    for k in range(1, 6): t = k/6; M.viga(V((X+15, Y-3, S0)).lerp(V((X+1.7, Y-1.9, H-1.5)), t), V((X+15, Y+3, S0)).lerp(V((X+1.7, Y+1.9, H-1.5)), t), .2, .2, 'metal', 'verde')
    pasarela(M, X-2.4, X+3.2, Y-2.8, Y+2.8, H-.2, c='verde'); d and M.escalera(X-3.3, Y, S0, H-.2, (-1, 0), aros=True)
    R = g.pieza('Poleas', (X, Y, H+2.3))                          # dos poleas de radios
    for y in (-.9, .9):
        c = V((X, Y+y, H+2.3)); n = 28; A = np.linspace(0, 2*pi, R.lados(n), endpoint=False); q = lambda r, o: [c+V((r*cos(a), o, r*sin(a))) for a in A]; an = [q(2.15, -.12), q(2.3, -.12), q(2.2, 0), q(2.3, .12), q(2.15, .12)]; R.piel(an, 'metal', 'griso', tapas=False, cierra=True); R.cil(c-V((0, .3, 0)), c+V((0, .3, 0)), .25, 'metal', 'griso', n=10); [R.viga(c, c+V((2.16*cos(a), 0, 2.16*sin(a))), .09, .09, 'metal', 'griso', (0, 1, 0)) for a in np.linspace(0, 2*pi, 8 if d else 4, endpoint=False)]
        for s in (-1, 1): M.viga((X-1.2, Y+y+s*.45, H), (X, Y+y+s*.45, H+2.3), .14, .14, 'metal', 'verde'); M.viga((X+1.2, Y+y+s*.45, H), (X, Y+y+s*.45, H+2.3), .14, .14, 'metal', 'verde')
        M.cil((X-2.2, Y+y, S0+5), (X-2.2, Y+y, H+2.3), .035, 'metal', 'negro', n=4, tapas=False); M.cil((X+1.0, Y+y, H+4.3), (57, Y+y, S0+6.4), .035, 'metal', 'negro', n=4, tapas=False)
    g.gira('Poleas', 'Poleas_girar', 'y', [(i*1., i*90) for i in range(5)])
    cuerpo(M, (X-6, X+4.5, Y-5, Y+5), S0+6.5, 'chapa', '#8f5a45'); banda(M, W, 'N', (X-6, X+4.5, Y-5, Y+5), 1, 9.5, S0+4, S0+5.6); porton(M, 'S', (X-6, X+4.5, Y-5, Y+5), 3, 7, S0+4.6)
    b = (54, 65, Y-8, Y+8); nave(g, b, S0+7.5, 2.6, '#c98f78', None, 'y', 'ladrillo', .8, False, True, 0, 'teja'); [banda(M, W, k, b, u, u+1.7, S0+1.8, S0+5.4, .85, 'blanco', 4) for k in 'EO' for u in np.arange(1.2, 14, 3.0) if k == 'E' or abs(u+.8-8) > 2.4]; porton(M, 'S', b, 4, 7, S0+4)
    # lavadero, cintas y tolva
    b = (13, 25, -22, -8); cuerpo(M, b, 19, 'ladrillo', '#c98f78', 1.5); [banda(M, W, k, b, 1.2, (12 if k in 'SN' else 14)-1.2, z, z+2.0, 1.5, 'blanco', 3) for k in 'SENO' for z in (3, 7.5, 12, 16)]; [M.caja((b[0]-.08, b[2]-.08, z), (b[1]+.08, b[3]+.08, z+.35), 'hormigon', None, caras='xXyYzZ') for z in (1.8, 6.3, 10.8, 15)]; porton(M, 'S', b, 4, 8, S0+4.6)
    cinta(M, (X-5, Y-3, S0+4), (24, -11, 15.5), apoyos=(.4, .75)); tolva_via(M, -15, 5.5, 'verdec'); cinta(M, (14, -15, 13), (.5, -15, 12.2), apoyos=()); dos_aguas(M, -2.9, 2.9, -18.3, -11.7, 14.2, .9, .2, .08, 'chapa', 'verdec', 'metal', 'griso'); M.caja((-2.9, -18.3, 11.2), (2.9, -11.7, 14.2), 'chapa', 'verdec', caras='xXyY')
    with M.en((46, -16, S0)): M.monton(9, 7.5, 5.2, 'grava', 'carbon', 26, 5, 3)
    with M.en((32, -19, S0)): M.monton(5, 4.5, 3., 'grava', '#4a4643', 20, 4, 5)
    oficina(g, (12, 22, 12, 22), 2, '#e6d8b4'); chimenea(g, M, 51, Y+12, 24, 1.5, .9, 'ladrillo', '#c98f78'); [farola(M, L, x, y, 9, d_) for x, y, d_ in ((10, 2, (-1, 0)), (28, 20, (0, -1)), (44, -2, (0, -1)))]; pantalla(M, L, (0, -12.5, 6.), .2); carga(g, (0, -15, 5.5))
pon('Mina_Carbon', mina, 'Mina de carbón', ['carbon'], [], [(['carbon'], 'carga', (0, 5.5, -15))], (4, -27, 66, 27), 'Las poleas del castillete giran con Poleas_girar (4 s por vuelta).', animaciones={'Poleas_girar': 4.0}, luces=['Lampara', 'Ventanas'])
def central(g):
    """central termica de carbon: caldera, sala de turbinas, silos, chimenea y descarga bajo la via"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 4.2, 104, -42, 42, 'hormigon', '#e8e8e4')
    A = (44, 72, -14, 14); cuerpo(M, A, 46, 'chapa', '#c9ced2', 2); B = (72, 96, -30, 32); M2, _ = nave(g, B, 17, 2.4, '#dfe3e5', 'gris', 'y', zoc=1.6, vent=6); banda(M, W, 'E', B, 3, 59, 6, 12, 2.4, 'griso', 3); banda(M, W, 'S', B, 3, 21, 6, 12, 2.4, 'griso', 3); porton(M, 'S', B, 9, 15, S0+5.4, 'azul')
    for z in (12, 23, 34): M.caja((A[0]-.12, A[2]-.12, z), (A[1]+.12, A[3]+.12, z+1.2), 'chapa', 'azul', caras='xXyYzZ')
    [banda(M, W, k, A, 3, 25, z, z+2, 2.2, 'griso') for k in 'SN' for z in (6, 17, 28, 39)]; M.caja((50, -8, 46), (66, 8, 51), 'chapa', '#aeb6bc', caras='xXyYZ')
    if d:                                                         # escalera exterior y conductos
        for i in range(9): z = S0+i*5.; s = 1 if i % 2 == 0 else -1; peldanos(M, (57-s*3, 15.2, z), (57+s*3, 15.2, z+5), 1.0, c='griso') if z+5 < 45.5 else None; M.caja((53, 14, z+4.9), (61, 15.9, z+5), 'rejilla', 'griso')
        [M.perfil((x, 16, S0), (x, 16, 44), .2, .2, 'metal', 'griso') for x in (53, 61)]
    b = (36, 44, -12, 12); cuerpo(M, b, 32, 'chapa', '#b9c2c8', 2)                              # tolvas de carbon
    for y in (-7, 7):                                             # filtros de humo
        c = (52, 68, y-5+26*(1 if y > 0 else -1)*0, y+5); 
    F = (18, 34, -8, 8); [M.caja((F[0], y, 7), (F[1], y+7, 19), 'chapa', '#c3a98c', caras='xXyYzZ') for y in (-8, 1)]; [M.piel([[(x, y, 7), (x+5, y, 7), (x+5, y+7, 7), (x, y+7, 7)], [(x+2, y+2.8, 3), (x+3, y+2.8, 3), (x+3, y+4.2, 3), (x+2, y+4.2, 3)]], 'metal', 'gris') for x in (18.1, 23.4, 28.7) for y in (-8, 1)]; [pata(M, x, y, S0, 7, .3, .3, c='griso', dado=1.) for x in (18.4, 26, 33.6) for y in (-7.7, -.0, 7.7)]; M.piel([[(44, y0, z) for y0, z in ((-4, 20), (4, 20), (4, 26), (-4, 26))], [(34, y0, z) for y0, z in ((-4, 12), (4, 12), (4, 18), (-4, 18))]], 'metal', 'gris'); M.tubo([(18, 0, 14), (14.6, 0, 14)], 1.8, 'metal', 'gris', 14)
    chimenea(g, M, 12, 0, 118, 4.2, 2.6, franjas=True, n=30)
    # descarga de carbon y parque
    foso_via(M, -34, -22); T = (2.6, 9, -33, -23); cuerpo(M, T, 5.5, 'chapa', '#c9ced2'); porton(M, 'S', T, 1.4, 4.8, S0+4.2, 'azul'); cinta(M, (8, -28, S0+2), (31, -28, 15)); C = (28, 35, -32, -24); cuerpo(M, C, 20, 'chapa', '#b9c2c8'); cinta(M, (34, -26, 15), (41, -10, 29), apoyos=(.35,))
    with M.en((56, -29, S0)): M.monton(13, 10, 7, 'grava', 'carbon', 28, 5, 2)
    # silo de cenizas con su manga sobre la via
    silo_alto(M, 7.5, 24, 2.6, 7, 20, 'grisc'); puente_manga(M, 24, 7.5-2.6)
    [M.caja((86+i*0, -39+i*6, S0), (92, -36+i*6, S0+3.4), 'metal', 'gris', caras='xXyYZ') for i in range(1)]; oficina(g, (20, 34, 20, 34), 3, '#e3e6e8'); [farola(M, L, x, y, 10, d_) for x, y, d_ in ((12, -16, (0, 1)), (38, 20, (0, 1)), (66, 24, (0, 1)))]; carga(g, (0, -28, 0), (0, 24, 5.05))
def silo_alto(M, x, y, r, z0, z1, c='grisc'):
    M.torno((x, y, z0-2.4), (0, 0, 1), [(.35, 0), (r, 2.4), (r, z1-z0+2.4)], 'metal', c, 24, tapas=False); M.torno((x, y, z1), (0, 0, 1), [(r+.04, 0), (r+.04, .15), (.5, .9), (0, .95)], 'metal', c, 24, tapas=False); [pata(M, x+r*.72*i, y+r*.72*j, S0, z0+.4, .26, .26, c='griso', dado=.8) for i in (-1, 1) for j in (-1, 1)]
    if M.lv < 2: M.barandilla([(x+(r-.1)*cos(a), y+(r-.1)*sin(a), z1+.15) for a in np.linspace(0, 2*pi, 13)], 1.0, 'metal', 'amarillo', 3); [M.torno((x, y, z), (0, 0, 1), [(r, 0), (r+.06, .03), (r+.06, .13), (r, .16)], 'metal', 'gris', 24, tapas=False) for z in np.arange(z0+2, z1, 3)]; M.escalera(x+r+.02, y, S0, z1, (1, 0), aros=M.lv == 0)
def puente_manga(M, y, x1, z=6.4, boca=5.05, c='azulc'):
    """pasarela de la torre a la via con una manga de carga en el eje"""
    pasarela(M, -1.6, x1, y-1.1, y+1.1, z, c='griso', baranda='xyY'); [pata(M, -2.75, y+s*1.0, S0, z-.1, .2, .2, c='griso', dado=.6) for s in (-1, 1)]; [M.viga((-2.75, y+s*1., z-.12), (-1.5, y+s*1., z-.12), .2, .2, 'metal', 'griso') for s in (-1, 1)]
    M.tubo([(x1+.6, y, z+1.6), (.0, y, z+.9), (0, y, z+.2)], .24, 'metal', c, 10, codo=.4); M.torno((0, y, z+.3), (0, 0, -1), [(.3, 0), (.3, .3), (.24, .35), (.24, z+.3-boca-.3), (.34, z+.3-boca)], 'metal', c, 12)
pon('Central_Termica', central, 'Central térmica de carbón', ['ceniza'], ['carbon'], [(['carbon'], 'descarga', (0, 0, -28)), (['ceniza'], 'carga', (0, 5.05, 24))], (4, -42, 104, 42), 'El carbón se descarga por debajo del vagón, en un foso entre los carriles. Se acompaña de una o dos Torre_Refrigeracion.', luces=['Lampara', 'Ventanas'])
def torre_frio(g):
    """torre de refrigeracion de tiro natural, 95 m"""
    M = g.pieza('Edificio'); H = 95.; k = (22, 12, 6)[M.lv]; R = lambda z: 22*math.sqrt(1+((z-70)/58)**2); z0 = 7.; n = 48; M.torno((0, 0, z0), (0, 0, 1), [(R(z0+(H-z0)*i/k), (H-z0)*i/k) for i in range(k+1)], 'hormigon', '#d9d6cf', n, tapas=False); M.torno((0, 0, H), (0, 0, 1), [(R(H), 0), (R(H)-.8, .01)]+[(R(H-q)-1.2, -q) for q in range(12, 73, 12)], 'hormigon', '#8f8c86', n, tapas=False); m = M.lados(n)
    M.torno((0, 0, H-1.2), (0, 0, 1), [(R(H-1.2), 0), (R(H)+.5, .3), (R(H)+.5, 1.2), (R(H)-.6, 1.21)], 'hormigon', None, n, tapas=False); q = 40 if M.lv < 2 else 20; b = R(z0)
    for i in range(q): a0, a1 = 2*pi*i/q, 2*pi*(i+.5)/q; a2 = 2*pi*(i+1)/q; P = lambda r, a, z: (r*cos(a), r*sin(a), z); M.viga(P(b+2.2, a1, S0-.3), P(b-.2, a0, z0+.2), .7, .7, 'hormigon'); M.viga(P(b+2.2, a1, S0-.3), P(b-.2, a2, z0+.2), .7, .7, 'hormigon')
    M.torno((0, 0, S0-.5), (0, 0, 1), [(b+4, 0), (b+4, 1.3), (b+3.5, 1.3), (b+3.5, .7)], 'hormigon', None, n, tapas=False); M.poli([((b+3.6)*cos(a), (b+3.6)*sin(a), S0+.25) for a in np.linspace(0, 2*pi, 32, endpoint=False)], 'M_Agua'); g.nodo('Vapor', (0, 0, H))
pon('Torre_Refrigeracion', torre_frio, 'Torre de refrigeración', [], [], [], (-42, -42, 42, 42), 'Va suelta, con el origen en su centro. El nodo Vapor marca dónde sale la nube.'); MODELOS['Torre_Refrigeracion'][1].pop('lado')

# ================= ACERO =================
def alto_horno(g):
    """alto horno con sus tres estufas, el plano inclinado de carga y la nave de colada"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 4.2, 72, -32, 32, 'hormigon', '#c9c2b8'); X, Y = 40., 0.; OX = '#8a5a44'
    M.torno((X, Y, S0), (0, 0, 1), [(5.4, 0), (5.4, 8), (5.9, 11), (6.2, 14), (4.6, 30), (3.0, 33.5), (3.0, 36), (1.6, 38)], 'oxido', '#b58c78', 26, tapas=False); [M.torno((X, Y, z), (0, 0, 1), [(5.4+k, 0), (6.6+k, 0), (6.6+k, .2), (5.4+k, .2)], 'metal', 'griso', 20, tapas=False) for z, k in ((9, .2), (16, .6), (24, -.2), (32, -1.8))]; [M.barandilla([(X+r*cos(a), Y+r*sin(a), z+.2) for a in np.linspace(0, 2*pi, 17)], 1.0, 'metal', 'amarillo', 3) for z, r in ((9, 6.7), (16, 7.1), (24, 6.3), (32, 4.7)) if d]
    M.torno((X, Y, 10.4), (0, 0, 1), [(7.0, -.5), (7.6, 0), (7.0, .5), (6.6, 0), (7.0, -.5)], 'metal', OX, 26, tapas=False); [M.tubo([(X+7*cos(a), Y+7*sin(a), 10.2), (X+6.4*cos(a), Y+6.4*sin(a), 7.5), (X+5.3*cos(a), Y+5.3*sin(a), 6.6)], .22, 'metal', OX, 6) for a in np.linspace(0, 2*pi, 16 if d else 0, endpoint=False)]
    for a in range(4): t = pi/4+a*pi/2; pata(M, X+8.2*cos(t), Y+8.2*sin(t), S0, 38, .55, .55, c='griso', dado=1.6, e=.03)
    h = 8.2*sin(pi/4)
    for z in np.arange(4, 39, 5.6 if d else 11): [M.viga(p, q, .3, .3, 'metal', 'griso') for p, q in (((X-h, Y-h, z), (X+h, Y-h, z)), ((X+h, Y-h, z), (X+h, Y+h, z)), ((X+h, Y+h, z), (X-h, Y+h, z)), ((X-h, Y+h, z), (X-h, Y-h, z)))]
    for s in (-1, 1): M.tubo([(X+s*1.6, Y, 36), (X+s*3.6, Y, 45), (X, Y, 48.5)], .85, 'metal', OX, 12, codo=1.5)          # tragantes
    M.tubo([(X, Y, 47.6), (X, Y+13, 41), (X, Y+20, 22)], 1.25, 'metal', OX, 14, codo=3); M.torno((X, Y+20, S0+3), (0, 0, 1), [(.8, 0), (4.0, 5), (4.0, 15), (1.3, 19)], 'metal', OX, 22); [pata(M, X+2.6*i, Y+20+2.6*j, S0, 8, .35, .35, c='griso', dado=1) for i in (-1, 1) for j in (-1, 1)]
    for i, y in enumerate((-9., 0, 9.)):                          # estufas
        x = 58; M.torno((x, y, S0-.2), (0, 0, 1), [(3.5, 0), (3.5, 27), (3.1, 29), (1.8, 30.6), (0, 31.2)], 'metal', '#a9745c', 24, tapas=False); d and [M.torno((x, y, z), (0, 0, 1), [(3.5, 0), (3.62, .04), (3.62, .24), (3.5, .28)], 'metal', OX, 24, tapas=False) for z in (6, 13, 20, 26)]; M.tubo([(x-3.3, y, 9), (52, y, 9)], .7, 'metal', OX, 10)
    M.tubo([(52, -12, 9), (52, 12, 9)], .9, 'metal', OX, 12); M.tubo([(52, 0, 9), (47.2, 0, 10.4)], .9, 'metal', OX, 12); chimenea(g, M, 66, 0, 52, 2.4, 1.6, 'ladrillo', '#b98a76', n=22)
    # plano inclinado, nave de colada, tolvas de mineral
    a, b = V((13, -8, S0+1)), V((X-2.5, -1.2, 40)); celosia(M, a, b, 3.0, 2.4, 3.2, 'metal', 'griso', e=.18); C = g.pieza('Vagoneta', tuple(a.lerp(b, .12)+Z*1.3)); p = a.lerp(b, .12); u = (b-a).normalized(); x = u.cross(Z).normalized(); n = x.cross(u); C.piel([[p+u*i+x*j*1.1+n*(1.3+.2) for i, j in ((-1.6, -1), (1.6, -1), (1.6, 1), (-1.6, 1))], [p+u*i+x*j*1.1+n*(1.3+1.8) for i, j in ((-1.6, -1), (1.6, -1), (1.6, 1), (-1.6, 1))]], 'oxido', '#a07860'); v = (b-a)*.80; g.mueve('Vagoneta', 'Vagoneta_subir', [(0, (0, 0, 0)), (12, tuple(v)), (14, tuple(v)), (24, (0, 0, 0))])
    N = (28, 52, -29, -9); nave(g, N, 14, 3.2, '#9d8f84', '#6f6a66', 'x', zoc=2, vent=4); banda(M, W, 'S', N, 2, 22, 7, 10, 2.2, 'griso', 2); porton(M, 'S', N, 9, 14, S0+5.4, 'griso'); porton(M, 'O', N, 6, 12, S0+5.4, 'griso')
    foso_via(M, -14, 2); T = (6, 14, -20, 6); M.caja((T[0], T[2]+.2, S0-.2), (T[1], T[3]+.2, 6.5), 'hormigon', '#d9cfc3', caras='xXyY', mundo=True); [M.caja((T[0]-.1, y, S0), (T[1]+.1, y+.5, 6.6), 'hormigon', None) for y in np.arange(T[2], T[3]+.1, 6.37)]
    for i, c in enumerate(('carbon', OX, '#7a4634', 'carbon')):
        with M.en((10, T[2]+3.4+6.37*i, 4.9)): M.monton(3.7, 2.8, 2.6, 'grava', c, 16, 3, i)
    cinta(M, (3.2, -6, S0+1), (3.2+.01, -6.01, S0+1.6), apoyos=()) if 0 else None; M.caja((2.7, -14, S0), (5.8, 2, 1.8), 'hormigon', '#b9afa3'); oficina(g, (12, 22, 16, 28), 2, '#d9cdbd'); [farola(M, L, x, y, 10, d_) for x, y, d_ in ((24, 12, (0, 1)), (24, -30, (0, 1)))]; carga(g, (0, -6, 0), (0, 40, 5.85))
pon('Alto_Horno', alto_horno, 'Alto horno', ['arrabio'], ['carbon', 'mineral', 'balasto'], [(['carbon', 'mineral', 'balasto'], 'descarga', (0, 0, -6)), (['arrabio'], 'carga', (0, 5.85, 40))], (4, -32, 72, 32), 'Hace el arrabio para la Aceria con mineral, carbón y piedra caliza. El arrabio se carga con Cargadero_Arrabio, que se pone a continuación, en Carga_2. La vagoneta sube el mineral con Vagoneta_subir.', animaciones={'Vagoneta_subir': 24.0}, luces=['Lampara', 'Ventanas'])
def aceria(g):
    """aceria y tren de laminacion: la via entra en la nave y los puentes grua cargan dentro"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; c, ct = '#7f97a8', '#5c6a74'; y0, y1, h = -46., 46., 13.; solera(M, 2.3, 66, -50, 50, 'hormigon', '#cfcac2')
    x0, x1 = -4.2, 19.5; b = (x0, x1, y0, y1); xm = (x0+x1)/2
    for s, y in ((-1, y0), (1, y1)):                              # testeros con el paso del tren
        hu = [[(-2.6, S0), (2.6, S0), (2.6, 6.3), (-2.6, 6.3)]]; M.prisma([(x0, S0-.3), (x0+.001, S0-.3), (-2.6, S0-.3), (-2.6, 6.3), (2.6, 6.3), (2.6, S0-.3), (x1, S0-.3), (x1, h), (xm, h+3), (x0, h)], 'y', y, y-s*.3, 'chapa', c); [M.perfil((q, y+s*.08, S0), (q, y+s*.08, 6.4), .25, .25, 'metal', 'amarillo') for q in (-2.6, 2.6)]; M.viga((-2.75, y+s*.08, 6.42), (2.75, y+s*.08, 6.42), .25, .25, 'metal', 'amarillo')
    for x, s in ((x0, -1), (x1, 1)):
        q = [(x, y1, S0-.3), (x, y0, S0-.3), (x, y0, h), (x, y1, h)]; M.cara(q if s < 0 else q[::-1], 'chapa', c, mundo=True); q = [(x-s*.3, y, z) for _, y, z in q]; M.cara(q[::-1] if s < 0 else q, 'chapa', 'grisc', mundo=True)
    dos_aguas(M, x0, x1, y0, y1, h, 3, .4, .16, 'chapa', ct, 'metal', 'griso'); banda(M, W, 'O', b, 2, 90, 8.6, 11.6, 3, 'griso', 2)
    for y in np.linspace(y0+1, y1-1, 13 if d else 7): [M.perfil((x, y, S0-.1), (x, y, h-.2), .5, .3, 'metal', 'azul', (1, 0, 0)) for x in (x0+.7, x1-.7)]; d and [M.viga((x0+.7, y, h-.3), (xm, y, h+2.6), .2, .3, 'metal', 'griso'), M.viga((x1-.7, y, h-.3), (xm, y, h+2.6), .2, .3, 'metal', 'griso'), M.viga((x0+.7, y, h-.3), (x1-.7, y, h-.3), .2, .2, 'metal', 'griso')]
    [M.perfil((x, y0+.5, 9.4), (x, y1-.5, 9.4), .7, .35, 'metal', 'amarillo') for x in (x0+1.25, x1-1.25)]
    P = g.pieza('Puente', (0, -8, 9.9)); [P.caja((x0+1.1, -8+s*1.1-.3, 9.8), (x1-1.1, -8+s*1.1+.3, 10.9), 'metal', 'amarillo') for s in (-1, 1)]; P.caja((-1.2, -9.3, 10.9), (1.2, -6.7, 11.7), 'metal', 'griso'); [P.cil((q, -8, 6.4), (q, -8, 10.9), .03, 'metal', 'negro', n=4) for q in (-.3, .3)]; P.caja((-.5, -8.5, 5.9), (.5, -7.5, 6.4), 'metal', 'amarillo'); g.mueve('Puente', 'Puente_mover', [(0, (0, 0, 0)), (10, (0, 24, 0)), (20, (0, 0, 0))])
    for i in range(5):                                            # bobinas y perfiles en el suelo de la nave
        y = -34+i*6; [M.torno((7.5+k*2.6, y-.8, S0+.03+.95), (0, 1, 0), [(.95, 0), (.95, 1.6)], 'metal', '#8f9499', 20) for k in range(3)]; d and [M.torno((7.5+k*2.6, y-.82, S0+.98), (0, 1, 0), [(.38, 0), (.38, 1.64)], 'metal', 'negro', 14) for k in range(3)]
    for i in range(4): y = 10+i*8.; [M.perfil((8+k*.5, y-3, S0+.2+j*.42), (8+k*.5, y+3, S0+.2+j*.42), .4, .2, 'metal', '#7d6a5e') for k in range(6) for j in range(3 if d else 1)]
    N = (19.8, 44, y0+4, y1-4); nave(g, N, 20, 4, c, ct, 'y', zoc=2, vent=8); [M.caja((N[0]-.1+.2, N[2]-.1, z), (N[1]+.1, N[3]+.1, z+1), 'chapa', '#c9762e', caras='XyY') for z in (15,)]; banda(M, W, 'E', N, 3, 81, 9, 13, 3, 'griso', 2); porton(M, 'S', N, 9, 15, S0+6, 'griso')
    chimenea(g, M, 51, -22, 46, 2.0, 1.5, 'metal', 'gris', n=20); chimenea(g, M, 51, -12, 46, 2.0, 1.5, 'metal', 'gris', nodo='Humo_2', n=20); [M.tubo([(44, y, 12), (51, y, 12)], 1.1, 'metal', 'gris', 12) for y in (-22, -12)]; F = (47, 60, 2, 20); M.caja((F[0], F[2], 6), (F[1], F[3], 17), 'chapa', '#b9a48c', caras='xXyYzZ'); [pata(M, x, y, S0, 6, .35, .35, c='griso', dado=1) for x in (47.6, 53.5, 59.4) for y in (2.6, 11, 19.4)]; M.tubo([(44, 11, 14), (47, 11, 14)], 1.4, 'metal', 'gris', 12)
    with M.en((55, 36, S0)): M.monton(7, 9, 3.6, 'oxido', '#c08a6a', 20, 4, 6, .22)
    oficina(g, (50, 62, -44, -30), 3, '#dfe3e5'); [farola(M, L, x, y, 10, d_) for x, y, d_ in ((47, 26, (1, 0)), (47, -34, (1, 0)))]; carga(g, (0, -34, 1.2), (0, 10, 1.2), (0, 36, 1.2))
pon('Aceria', aceria, 'Acería y laminación', ['acero', 'bobinas'], ['chatarra', 'carbon', 'arrabio'], [(['bobinas'], 'carga', (0, 1.2, -34)), (['acero'], 'carga', (0, 1.2, 10)), (['chatarra', 'carbon', 'arrabio'], 'descarga', (0, 1.2, 36))], (-5, -50, 66, 50), 'La vía la atraviesa de lado a lado: paso de 5,2 m de ancho y 6,3 de alto.', animaciones={'Puente_mover': 20.0}, luces=['Lampara', 'Ventanas'])
def chatarreria(g):
    """desguace: montones de chatarra entre muros, prensa y cubos de coche"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); r = np.random.default_rng(4); solera(M, 3.2, 40, -22, 22, 'hormigon', '#c9bfb2')
    def bloques(p, q, h=2.4):                                     # muro de bloques de hormigon
        p, q = V((*p, S0)), V((*q, S0)); n = max(1, round((q-p).length/1.6)) if M.lv == 0 else 1; u = (q-p)/n; x = u.normalized().cross(Z)*.4
        for i in range(n):
            for j in range(3 if M.lv == 0 else 1): a = p+u*(i+.01)+Z*(.03+h/3*j); b = p+u*(i+.99)+Z*(.03+h/3*j); k = Z*(h/3-.02 if M.lv == 0 else h); M.piel([[a-x, a+x, a+x+k, a-x+k], [b-x, b+x, b+x+k, b-x+k]], 'hormigon', '#cfc8bc')
    for y in (-21, -9, 3): bloques((14, y), (28, y))
    bloques((28, -21), (28, 21.)); bloques((14, 15), (28, 15))
    for i, (y, c) in enumerate(((-15, '#e0b49a'), (-3, '#e8e8e8'), (9, '#d9a68c'))):
        with M.en((21, y, S0)): M.monton(6, 5., 4.2+i*.4, 'oxido', c, 18, 4, 3+i, .28)
        for k in range((26, 8, 0)[M.lv]): a, q = r.uniform(0, 6.28), r.uniform(.1, .85); z = (4.2+i*.4)*(1-q)*.95; p = V((21+6*q*cos(a), y+5*q*sin(a), S0+z)); e = V(r.normal(0, 1, 3)).normalized()*r.uniform(.3, 1.1); M.viga(p-e, p+e, r.uniform(.08, .5), r.uniform(.05, .3), 'oxido' if k % 2 else 'metal', ['#b5a89c', '#7b8a94', '#8a4a3a', '#a9a9a0'][k % 4])
    for i in range(5):                                            # cubos prensados
        for j in range(3): [pila(M, 34+j*1.25, -18+i*1.4, S0+.03+k*.92, 1.15, 1.25, .88, 'oxido', ['#8fa0ad', '#b05a48', '#c9c4b8', '#5f7a66', '#b89a5a'][(i*3+j+k*2) % 5], .05) for k in range(3 if (i+j) % 3 else 2)]
    M.caja((32, -6, S0), (38, 4, S0+2.8), 'metal', 'naranja'); M.caja((33, -3.5, S0+2.8), (37, 1.5, S0+5.2), 'metal', 'griso'); M.caja((32.4, 4, S0), (37.6, 7, S0+1.4), 'metal', 'griso'); [M.cil((34+k*2, -1, S0+5.2), (34+k*2, -1, S0+7), .35, 'metal', 'aluminio', n=12) for k in (0, 1)]     # prensa
    b = (32, 39, 12, 18); oficina(g, b, 1, '#d8d3c6'); muelle(M, -12, 12, 5); valla(M, [(7, -21.8), (39.8, -21.8), (39.8, 21.8), (7, 21.8)]); farola(M, L, 12, -20, 9, (1, 0)); farola(M, L, 12, 18, 9, (1, 0)); g.nodo('Grua', (10.5, 0, S0)); carga(g, (0, 0, 1.2))
pon('Chatarreria', chatarreria, 'Chatarrería y desguace', ['chatarra'], [], [(['chatarra'], 'carga', (0, 1.2, 0))], (3, -22, 40, 22), 'Se carga con Grua_Pinza, que se pone en la vía.', luces=['Lampara', 'Ventanas'])

# ================= PIEDRA Y CEMENTO =================
def cantera(g, suelo='#b9b0a0', chapa='#c9a24a', conos=(None, '#cfc6b5', '#a8a196')):
    """planta de machaqueo: tolva, machacadora, criba, cintas con sus conos de piedra y carga sobre la via"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 4.2, 76, -30, 30, 'grava', suelo); G = 'grisc'
    # rampa y machacadora primaria
    M.prisma([(58, S0-.2), (75, S0-.2), (62, 7), (58, 7)], 'y', 2, 12, 'hormigon', '#b5a995'); [M.barandilla([(74, y, S0+.4), (62, y, 7), (58.4, y, 7)], 1.0) for y in (2.2, 11.8)]; b = (50, 58, 2, 12); M.caja((50, 2, S0-.2), (58, 12, 4.5), 'hormigon', '#b5a995', caras='xXyYZ'); M.piel([[(50.3, 2.5, 7.4), (57.9, 2.5, 7.4), (57.9, 11.5, 7.4), (50.3, 11.5, 7.4)], [(52, 5, 4.4), (56, 5, 4.4), (56, 9, 4.4), (52, 9, 4.4)]], 'metal', 'amarillo', tapas=False); A_, B_ = [(50.5, 2.7, 7.38), (57.7, 2.7, 7.38), (57.7, 11.3, 7.38), (50.5, 11.3, 7.38)], [(52.2, 5.2, 4.7), (55.8, 5.2, 4.7), (55.8, 8.8, 4.7), (52.2, 8.8, 4.7)]; [M.cara([A_[i], A_[(i+1) % 4], B_[(i+1) % 4], B_[i]], 'metal', 'griso') for i in range(4)]; M.cara([(51.6, 4.6, 5.3), (56.6, 4.6, 5.3), (56.6, 9.4, 5.3), (51.6, 9.4, 5.3)], 'grava', None)
    # torre de cribas
    T = (30, 38, 2, 11); [pata(M, x, y, S0, 14, .35, .35, c='griso', dado=1.1) for x in (30.4, 37.6) for y in (2.4, 10.6)]; M.caja((30, 2, 7), (38, 11, 14), 'chapa', chapa, caras='xXyYzZ'); dos_aguas(M, 30, 38, 2, 11, 14, 1.2, .3, .1, 'chapa', 'gris', 'metal', 'griso', 'chapa', chapa); banda(M, W, 'S', T, 1, 7, 10.5, 12, 1.5, 'griso'); d and [M.viga(p, q, .14, .1, 'metal', 'griso') for x in (30.4, 37.6) for p, q in (((x, 2.4, S0), (x, 10.6, 6.8)), ((x, 10.6, S0), (x, 2.4, 6.8)))]; d and peldanos(M, (28.6, -1, S0), (28.6, 9, 7), 1.0)
    cinta(M, (52, 7, S0+1.5), (37, 7, 12.5), 1.6, cerrada=False, apoyos=(.35, .7))
    for i, (a, bz, R, h, c) in enumerate((((32, 2.5, 7), (32, -13, 7.6), 6.2, 7.2, conos[0]), ((36, 10.5, 7), (40, 22, 7.2), 6., 6.6, conos[1]), ((30.5, 9, 7), (20, 20, 7.4), 6.2, 6.8, conos[2]))):
        cinta(M, a, bz, 1.2, cerrada=False, apoyos=(.45,))
        with M.en((bz[0], bz[1]-(1 if i == 0 else -1)*.6, S0)): M.monton(R, R, h, 'grava', c, 24, 5, i, .05)
    cinta(M, (31, 3, 6), (0.4, -10, 11.6), 1.6, cerrada=False, apoyos=(.3, .62)); tolva_via(M, -10, 5.5, chapa, granel=('grava', conos[0])); B = (52, 62, -26, -18); nave(g, B, S0+5, 1.4, '#c9c4b5', 'gris', 'x', vent=1); porton(M, 'N', B, 3, 7, S0+4); oficina(g, (12, 21, -28, -20), 1, '#ddd4c2')
    [farola(M, L, x, y, 9, d_) for x, y, d_ in ((46, -10, (-1, 0)), (12, 10, (1, 0)))]; carga(g, (0, -10, 5.5))
pon('Cantera', cantera, 'Cantera y planta de áridos', ['balasto'], [], [(['balasto'], 'carga', (0, 5.5, -10))], (4, -30, 76, 30), 'El frente de la cantera se hace con el terreno y los Cortado_ de naturaleza.', luces=['Lampara', 'Ventanas'])
pon('Mina_Hierro', lambda g: cantera(g, '#a87e66', '#7f938f', ('#8a4a34', '#a3603f', '#6b3a2c')), 'Mina de hierro a cielo abierto', ['mineral'], [], [(['mineral'], 'carga', (0, 5.5, -10))], (4, -30, 76, 30), 'La planta es la de la Cantera, con la piedra roja del mineral. El hoyo se hace con el terreno.', luces=['Lampara', 'Ventanas'])
def cementera(g):
    """fabrica de cemento: torre de ciclones, horno que gira, silos y manga sobre la via"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 4.2, 96, -34, 34, 'hormigon', '#e6e0d4'); C = '#d2ccbf'
    # torre de precalentamiento
    X, Y, H = 80., 0., 58.; [M.perfil((X+i*5, Y+j*5, S0), (X+i*5, Y+j*5, H), .7, .7, 'hormigon', C, (1, 0, 0), 'O' if 0 else 'I', .2) if d else M.viga((X+i*5, Y+j*5, S0), (X+i*5, Y+j*5, H), .7, .7, 'hormigon', C) for i in (-1, 1) for j in (-1, 1)]
    for k in range(6):
        z = 9+k*9.6; M.caja((X-5.4, Y-5.4, z), (X+5.4, Y+5.4, z+.4), 'hormigon', C); d and M.barandilla([(X-5.3, Y-5.3, z+.4), (X+5.3, Y-5.3, z+.4), (X+5.3, Y+5.3, z+.4), (X-5.3, Y+5.3, z+.4), (X-5.3, Y-5.3, z+.4)], 1.0, 'metal', 'amarillo', 2.7)
        if k < 5:
            for s in ((-1, 1) if k == 4 else ((-1) ** k,)): M.torno((X+s*2.2, Y, z+.6), (0, 0, 1), [(.5, 0), (2.1, 4), (2.1, 7.4), (.8, 7.8), (.8, 9)], 'metal', '#b9a894', 18)
            M.tubo([(X-(-1)**k*2.2, Y+2.6, z+.4), (X-(-1)**k*2.2, Y+2.6, z+8.8)], .8, 'metal', '#b9a894', 10)
    if d: [M.viga((X+5.1*i, Y-5, z), (X+5.1*i, Y+5, z+9), .25, .25, 'hormigon', C) for i in (-1, 1) for z in np.arange(S0, 49, 9.6)]
    # horno rotatorio (eje y): 46 m
    hx, hz = 66., 10.; K = g.pieza('Horno', (hx, 0, hz)); K.torno((hx, -23, hz), (0, 1, 0), [(2.0, 0), (2.0, 46)], 'oxido', '#b9a59a', 26); [K.torno((hx, y, hz), (0, 1, 0), [(2.0, 0), (2.45, 0), (2.45, .9), (2.0, .9)], 'metal', 'gris', 26, tapas=False) for y in (-17, 0, 17)]; K.torno((hx, 6, hz), (0, 1, 0), [(2.0, 0), (2.7, 0), (2.7, .5), (2.0, .5)], 'metal', 'griso', 26, tapas=False); g.gira('Horno', 'Horno_girar', 'y', [(i*3., i*90) for i in range(5)])
    for y in (-16.5, .5, 17.5): M.caja((hx-2.6, y-1.4, S0-.2), (hx+2.6, y+1.4, hz-3.2), 'hormigon', C); [M.cil((hx+s*1.55, y-.6, hz-2.75), (hx+s*1.55, y+.6, hz-2.75), .62, 'metal', 'griso', n=14) for s in (-1, 1)]
    A = (60, 73, -33, -23.2); cuerpo(M, A, 15, 'chapa', '#c9c4b8'); banda(M, W, 'S', A, 2, 11, 8, 11, 1.8, 'griso', 2); E = (61, 71, 23.2, 32); cuerpo(M, E, 18, 'chapa', '#c9c4b8'); M.tubo([(70, 27, 15), (X, 27, 15), (X, 5.6, 14)], 1.6, 'metal', '#b9a894', 12, codo=3); chimenea(g, M, 90, 22, 64, 2.4, 1.8, 'metal', 'grisc', n=20); M.tubo([(X+4, 3, 54), (90, 12, 40), (90, 20.5, 14)], 1.3, 'metal', '#b9a894', 12, codo=3)
    # cupula de clinker y silos
    k = 9 if d else 5; M.torno((44, -18, S0-.2), (0, 0, 1), [(13, 0), (13, 3)]+[(13*cos(pi/2*i/k), 3+10*sin(pi/2*i/k)) for i in range(1, k+1)], 'chapa', '#cfd3d2', 32, tapas=False); cinta(M, (66, -28, 9), (45, -19, 13.4), apoyos=(.4,))
    for i, y in enumerate((-2., 9., 20.)): x = 18.; M.torno((x, y, S0-.2), (0, 0, 1), [(4.9, 0), (4.9, 30)], 'hormigon', C, 30, tapas=False); M.torno((x, y, 29.7), (0, 0, 1), [(5.1, 0), (5.1, .8), (0, 1.1)], 'hormigon', None, 30, tapas=False); d and M.barandilla([(x+4.9*cos(a), y+4.9*sin(a), 30.6) for a in np.linspace(0, 2*pi, 15)], 1.0, 'metal', 'amarillo', 3)
    M.caja((16.6, -4, 31.6), (19.4, 22, 34.4), 'chapa', '#c9c4b8'); cinta(M, (44, -8, S0+2), (19, -3, 31), apoyos=(.3, .55, .8)); [M.perfil((x, y, 30.6), (x, y, 31.6), .2, .2, 'metal', 'griso') for x in (17, 19) for y in (-3, 4, 14, 21)]
    N = (8.6, 14, 0, 14); cuerpo(M, N, 9, 'chapa', '#c9c4b8'); banda(M, W, 'O', N, 1.5, 12.5, 4.5, 6, 1.8, 'griso'); puente_manga(M, 7, 8.6); foso_via(M, -26, -16); D = (2.6, 8, -26, -16); cuerpo(M, D, 5.5, 'chapa', '#c9c4b8'); cinta(M, (7, -21, S0+2), (34, -19, 12), apoyos=(.4, .75)); oficina(g, (28, 40, 18, 30), 2, '#e3ddcf'); nave(g, (46, 58, 4, 30), 12, 2.4, '#c9c4b8', 'gris', 'y', vent=3); [farola(M, L, x, y, 10, d_) for x, y, d_ in ((26, -28, (0, 1)), (43, 14, (0, 1)))]; carga(g, (0, 7, 5.05), (0, -21, 0))
pon('Cementera', cementera, 'Fábrica de cemento', ['cemento'], ['carbon', 'ceniza'], [(['cemento'], 'carga', (0, 5.05, 7)), (['carbon', 'ceniza'], 'descarga', (0, 0, -21))], (4, -34, 96, 34), 'El horno gira con Horno_girar.', animaciones={'Horno_girar': 12.0}, luces=['Lampara', 'Ventanas'])

# ================= MADERA =================
def troncos(M, x, y, w, l, h, sem=1, r0=.2):
    """pila de troncos a lo ancho (eje x): vistos de cabeza desde los lados"""
    r = np.random.default_rng(sem)
    if M.lv == 2: M.piel([[(x-l/2, y-w/2, S0), (x-l/2, y+w/2, S0), (x-l/2, y+w/2-h*.5, S0+h), (x-l/2, y-w/2+h*.5, S0+h)], [(x+l/2, y-w/2, S0), (x+l/2, y+w/2, S0), (x+l/2, y+w/2-h*.5, S0+h), (x+l/2, y-w/2+h*.5, S0+h)]], 'corteza'); return
    z = S0+r0; k = 0; p = r0*2*(1 if M.lv == 0 else 1.9); R = p/2
    while z < S0+h:
        yy = y-w/2+R+k*R*1.0
        while yy < y+w/2-k*R*1.0-R*.5: q = R*r.uniform(.86, 1.02); e = r.uniform(-.25, .25); M.piel([[(x-l/2+e+u, yy+q*w_*cos(a), z+q*w_*sin(a)) for a in np.linspace(0, 2*pi, 7 if M.lv == 0 else 5, endpoint=False)] for u, w_ in ((0, 1), (l, .94))], 'corteza', None, tapas=False); [M.poli([(X_, yy+q*.98*cos(a)*s, z+q*.98*sin(a)) for a in np.linspace(0, 2*pi, 7 if M.lv == 0 else 5, endpoint=False)], 'madera', '#e0c39a') for X_, s in ((x-l/2+e, -1), (x+l/2+e, 1))]; yy += p
        z += p*.87; k += 1
def aserradero(g):
    """aserradero: parque de troncos, nave abierta con la sierra, silo de serrin y pilas de tablones"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 62, -30, 30, 'grava', '#b8a88e'); N = (22, 40, -12, 20); x0, x1, y0, y1 = N
    M.caja((x0, y0, S0-.2), (x1, y1, S0+.35), 'hormigon', None, caras='xXyYZ', mundo=True)
    for y in np.linspace(y0+.3, y1-.3, 9 if d else 5):
        for x in (x0+.3, x1-.3): M.viga((x, y, S0+.3), (x, y, 5.6), .28, .28, 'madera', 'madera')
        d and [M.viga((x0+.3, y, 5.5), ((x0+x1)/2, y, 9.0), .2, .28, 'madera', 'madera'), M.viga((x1-.3, y, 5.5), ((x0+x1)/2, y, 9.0), .2, .28, 'madera', 'madera'), M.viga((x0+.3, y, 5.5), (x1-.3, y, 5.5), .2, .24, 'madera', 'madera')]
    dos_aguas(M, x0, x1, y0, y1, 5.6, 3.6, .8, .12, 'chapa', '#9c5a48', 'madera', 'marron', 'madera', 'marron'); q = [(x1, y0, 1.), (x1, y1, 1.), (x1, y1, 5.5), (x1, y0, 5.5)]; M.cara(q, 'madera', 'marron'); M.cara([(x-.06, y, z) for x, y, z in q[::-1]], 'madera', 'marron')
    M.caja((25, -10, S0+.3), (26.4, 18, S0+1.2), 'metal', 'verde'); [M.cil((25, y, S0+1.3), (26.4, y, S0+1.3), .12, 'metal', 'gris', n=8) for y in np.arange(-9.5, 18, 1.4)] if d else None; M.caja((24.4, 2, S0+.3), (27.4, 5, S0+3.4), 'metal', 'verde', bis=.08 if M.lv == 0 else 0); M.tubo([(26, -9.5, S0+1.62), (26, 1.6, S0+1.62)], .26, 'corteza', None, 9); [pila(M, 32+k*3, y, S0+.35, 1.3, 4.6, 1.3, 'madera', '#e3bd84') for k in (0, 1) for y in (-6, 2, 10)]
    silo_alto(M, 46, 16, 2.4, 7, 15, 'verdec'); M.tubo([(39, 14, 9.6), (44, 16, 16.4), (46, 16, 16.2)], .32, 'metal', 'aluminio', 10, codo=1); [troncos(M, 13, y, 6.4, 6.2, 2.9, i, .22) for i, y in enumerate((-24, -16.5, -9, -1.5))]
    for i in range(4 if d else 3):                                # tablones apilados con rastreles
        for j in range(3):
            x, y = 46+j*4.6, -24+i*6.2
            for k in range(3): pila(M, x, y, S0+.12+k*1.0, 1.25*2.4, 4.8, .85, 'madera', ('#ecca94', '#dfb87c', '#e6c48c')[(i+j+k) % 3]); M.lv == 0 and [M.viga((x-1.6, y+q, S0+.07+k*1.0), (x+1.6, y+q, S0+.07+k*1.0), .1, .1, 'madera', 'marron') for q in (-1.8, 0, 1.8)]
    muelle(M, 6, 22, 6); [pila(M, 4.2+2.2*(i % 2), 8+i*1.9, 1.2, 1.2, 1.2, 1.3, 'madera', '#e6c48c') for i in range(7)]; oficina(g, (46, 56, 22, 29), 1, '#e2d3b8'); [farola(M, L, x, y, 9, d_) for x, y, d_ in ((19, 24, (0, -1)), (42, -20, (1, 0)))]; g.nodo('Grua', (8, -14, S0)); carga(g, (0, 14, 1.2), (0, -14, 1.2))
pon('Aserradero', aserradero, 'Aserradero', ['paletizada'], ['madera'], [(['paletizada'], 'carga', (0, 1.2, 14)), (['madera'], 'descarga', (0, 1.2, -14))], (3, -30, 62, 30), 'Los troncos se descargan con Grua_Pinza.', luces=['Lampara', 'Ventanas'])
def monte_maderero(g):
    """parque de madera del monte: pilas de troncos junto a la via y una caseta"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); solera(M, 3.2, 26, -26, 26, 'grava', '#a3927a'); [troncos(M, 14+7.4*k, -21+8*i, 7, 6.2, 3.2-.3*((i+k) % 3), i*2+k, .25+.03*(i % 2)) for i in range(5) for k in (0, 1) if (i, k) != (4, 1)]; b = (12, 18, 19, 23.4); M.caja((b[0], b[2], S0), (b[1], b[3], S0+2.8), 'madera', 'marron', caras='xXyY'); dos_aguas(M, b[0], b[1], b[2], b[3], S0+2.8, 1.1, .4, .08, 'chapa', 'verde', 'madera', 'marron', 'madera', 'marron'); banda(M, W, 'O', b, 1, 2.6, S0+1.1, S0+2.1, .8); hoja(M, (12, 19), (1, 0), 3.8, 4.8, S0+.05, S0+2.1, -.06, .06, 'madera', 'verde', 'verde', False); farola(M, L, 10, 18, 8, (0, -1)); g.nodo('Grua', (8, -6, S0)); carga(g, (0, -6, 1.2))
pon('Parque_Madera', monte_maderero, 'Parque de madera', ['madera'], [], [(['madera'], 'carga', (0, 1.2, -6))], (3, -26, 26, 26), 'Donde se junta la madera cortada en el monte. Se carga con Grua_Pinza.', luces=['Lampara', 'Ventanas'])

# ================= PETROLEO =================
def refineria(g):
    """refineria: columnas, horno, antorcha, depositos y cargadero de cisternas"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 6.2, 104, -42, 42, 'hormigon', '#e2ded6')
    for x, y, r, h, c, p in ((34, -20, 2.3, 48, 'aluminio', 5), (43, -20, 1.6, 38, 'aluminio', 4), (34, -8, 1.3, 30, 'grisc', 3), (43, -8, 2.9, 27, 'aluminio', 3), (52, -14, 1.2, 42, 'grisc', 4), (52, -24, 1.7, 24, 'aluminio', 2)): torre_proceso(M, x, y, r, h, c, p)
    M.caja((60, -26, 3), (72, -12, 13), 'chapa', '#a8896f', caras='xXyYzZ'); [pata(M, x, y, S0, 3, .35, .35, c='griso', dado=1) for x in (60.6, 66, 71.4) for y in (-25.4, -12.6)]; [chimenea(g, M, 66, y, 34, 1.3, 1.1, 'metal', 'gris', nodo=n, z0=12.8, n=16) for y, n in ((-22, 'Humo'), (-16, 'Humo_2'))]
    # estructura con intercambiadores
    for z in (4., 9., 14.): M.caja((30, 2, z), (56, 11, z+.2), 'rejilla', 'griso'); d and M.barandilla([(30.1, 2.1, z+.2), (55.9, 2.1, z+.2), (55.9, 10.9, z+.2), (30.1, 10.9, z+.2), (30.1, 2.1, z+.2)], 1.0, 'metal', 'amarillo', 3.2 if M.lv == 0 else 13); [M.torno((32+i*6, 3.2, z+1.5), (0, 1, 0), [(.6, 0), (1.0, .4), (1.0, 6), (.6, 6.6)], 'metal', ('aluminio', 'grisc')[i % 2], 11 if M.lv == 0 else 9) for i in range(4)]
    [M.perfil((x, y, S0), (x, y, 14.2), .35, .35, 'metal', 'griso') for x in (30.2, 38.7, 47.3, 55.8) for y in (2.2, 10.8)]
    # racks de tuberias
    for x0, x1, y in ((10, 58, -2.),):
        for x in np.arange(x0, x1+.1, 8): [M.perfil((x, y+s*2.2, S0), (x, y+s*2.2, 7.2), .28, .28, 'metal', 'griso') for s in (-1, 1)]; [M.viga((x, y-2.4, z), (x, y+2.4, z), .25, .25, 'metal', 'griso') for z in (5, 7)]
        for z in (5.3, 7.3): tubos(M, [(x0-1, y, z), (x1+1, y, z)], .2, ('aluminio', 'grisc')[z > 6], 6, .7)
    for x, y in ((34, -8), (43, -8), (34, -20), (43, -20), (52, -14)): M.tubo([(x, y+1.2, 14), (x, y+4.4, 14), (x, -2, 7.4)] if y > -15 else [(x+2, y, 20), (x+4.5, y, 20), (x+4.5, -3, 7.4)], .28, 'metal', 'aluminio', 8, codo=.8)
    # antorcha
    a = (94, -34); M.torno((*a, S0-.2), (0, 0, 1), [(.6, 0), (.45, 62)], 'metal', 'gris', 12, tapas=False); M.torno((*a, 61.5), (0, 0, 1), [(.45, 0), (.75, .4), (.75, 2.4), (.6, 2.4)], 'metal', 'negro', 12); g.nodo('Llama', (*a, 64)); [M.cil((a[0]+8*cos(t), a[1]+8*sin(t)*.8, S0), (*a, z), .04, 'metal', 'griso', n=4) for t in (.4, 2.5, 4.6) for z in (30, 58)]
    # depositos con sus cubetos
    for i, (x, y, r, h) in enumerate(((78, 6, 9, 13), (78, 28, 9, 13), (56, 28, 9, 13), (34, 28, 9, 13), (98 -2, 16, 6, 10))): tanque(M, x, y, r, h, ('blanco', '#e8e4d8')[i % 2], a0=i)
    for p, q in (((22, 16), (90, 16)), ((22, 40), (90, 40)), ((22, 16), (22, 40)), ((45, 16), (45, 40)), ((67, 16), (67, 40)), ((90, 16), (90, 40))): M.viga((*p, S0+.5), (*q, S0+.5), .3, 1.1, 'hormigon', '#cfc8bc')
    esfera(M, 80, -16, 6.); esfera(M, 80, -34, 6.); oficina(g, (12, 24, -36, -22), 2, '#e6e3da')
    # cargadero: tres bocas sobre la via
    for y in (-16.8, 0, 16.8): puente_manga(M, y, 5.4, 6.6, 5.05, 'grisc'); pata(M, 5.2, y-1, S0, 6.5, .2, .2, c='griso'); pata(M, 5.2, y+1, S0, 6.5, .2, .2, c='griso'); M.tubo([(6, y, 8.2), (8, y, 8.2), (8, y, 5.3), (10, -2 if y == 0 else y*.12-2, 5.3)], .2, 'metal', 'aluminio', 8, codo=.5)
    M.lv < 2 and [pasarela(M, 4.2, 5.4, y+1.1, y+15.7, 6.6, c='griso', baranda='xX') for y in (-16.8, 0)]; [farola(M, L, x, y, 11, d_) for x, y, d_ in ((26, -34, (1, 0)), (58, 13, (0, -1)), (14, 12, (-1, 0)))]; carga(g, (0, 0, 5.05), (0, -16.8, 5.05), (0, 16.8, 5.05))
pon('Refineria', refineria, 'Refinería', ['combustible'], [], [(['combustible'], 'carga', (0, 5.05, y)) for y in (0, -16.8, 16.8)], (4, -42, 104, 42), 'Tres bocas de carga a 16,8 m, la medida de una cisterna RR92. El nodo Llama es la punta de la antorcha.', luces=['Lampara', 'Ventanas'])
def parque_combustible(g):
    """almacen de combustible para la ciudad: depositos, bombas y cargadero de camiones"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 52, -24, 24, 'hormigon', '#e2ddd3'); [tanque(M, x, y, r, h, c, a0=i) for i, (x, y, r, h, c) in enumerate(((21, -13, 7, 11, 'blanco'), (38, -13, 7, 11, 'blanco'), (18, 13, 5, 9, '#d9e2e6')))]; [M.viga((*p, S0+.5), (*q, S0+.5), .3, 1.1, 'hormigon', '#cfc8bc') for p, q in (((12, -22), (47, -22)), ((12, -4), (47, -4)), ((12, -22), (12, -4)), ((47, -22), (47, -4)), ((29.5, -22), (29.5, -4)))]
    M.caja((3.0, -14, S0-.1), (4.0, 14, S0+.25), 'hormigon'); [(M.torno((3.5, y, S0+.2), (0, 0, 1), [(.18, 0), (.18, .9), (.28, .95), (.28, 1.2), (0, 1.3)], 'metal', 'rojo', 10), M.tubo([(3.5, y, S0+.8), (2.6, y+.4, S0+.35), (2.4, y+1.6, S0+.3)], .07, 'metal', 'gomma', 6)) for y in (-8.4, 8.4, 0)]; tubos(M, [(4.6, -14, S0+.6), (4.6, 14, S0+.6)], .14, 'aluminio', 2, .5, (1, 0, 0)); tubos(M, [(4.8, -3, S0+.6), (28, -3, S0+.6), (28, 6, S0+.6)], .14, 'aluminio', 2, .5, (0, 1, 0))
    for y in (6, 16): [M.perfil((x, y, S0), (x, y, 5.2), .3, .3, 'metal', 'gris') for x in (30, 44)]                         # marquesina de camiones
    M.caja((28, 4, 5.2), (46, 18, 5.9), 'metal', 'blanco'); M.caja((27.95, 3.95, 5.35), (46.05, 18.05, 5.6), 'metal', 'rojo', caras='xXyY'); [M.caja((36.4+0*s, y-.5, S0), (37.6, y+.5, S0+2.2), 'metal', 'grisc') for s in (0,) for y in (8, 14)]; [foco(M, L, (x, y, 5.15), (0, 0, -1), .2) for x in (33, 41) for y in (8, 14)] if d else None; oficina(g, (6, 11, 17, 23), 1, '#e6e3da'); valla(M, [(5, -23.8), (51.8, -23.8), (51.8, 23.8), (5, 23.8)]); farola(M, L, 8, -20, 9, (1, 0)); carga(g, (0, 0, S0+.3))
pon('Parque_Combustible', parque_combustible, 'Parque de combustible', [], ['combustible'], [(['combustible'], 'descarga', (0, -.4, 0))], (3, -24, 52, 24), 'La cisterna se vacía por debajo, con mangueras.', luces=['Lampara', 'Ventanas'])

# ================= CAMPO Y ALIMENTACION =================
def silo_chapa(M, x, y, r, h): M.torno((x, y, S0-.2), (0, 0, 1), [(r+.2, 0), (r+.2, .5)], 'hormigon', None, 30); M.torno((x, y, S0+.3), (0, 0, 1), [(r, 0), (r, h)], 'chapa', 'galva', 30, tapas=False); M.torno((x, y, S0+.3+h), (0, 0, 1), [(r+.12, -.05), (r+.12, .06), (.5, r*.52), (.5, r*.52+.5), (0, r*.52+.6)], 'metal', 'galva', 30, tapas=False); M.lv < 2 and ([M.viga((x+(r+.05)*cos(a), y+(r+.05)*sin(a), S0+.3), (x+(r+.05)*cos(a), y+(r+.05)*sin(a), S0+.3+h), .10, .08, 'metal', 'galva', (cos(a), sin(a), 0)) for a in np.linspace(0, 2*pi, 14, endpoint=False)], M.escalera(x-r-.05, y, S0, S0+h, (-1, 0), aros=M.lv == 0))
def cooperativa(g):
    """cooperativa agricola: silos de chapa, torre de elevadores, nave de abono y oficina con tienda"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 58, -28, 28, 'hormigon', '#e4dccc'); [silo_chapa(M, x, y, 4.4, 13) for x in (20, 31) for y in (-21, -10)]; T = (11, 14.5, -9, -5.4); [M.viga((x, y, S0), (x, y, 26), .22, .22, 'metal', 'galva') for x in T[:2] for y in T[2:]]
    for z in np.arange(S0+3, 26, 3 if d else 6): [M.viga(p, q, .12, .12, 'metal', 'galva') for p, q in (((T[0], T[2], z), (T[1], T[2], z)), ((T[1], T[2], z), (T[1], T[3], z)), ((T[1], T[3], z), (T[0], T[3], z)), ((T[0], T[3], z), (T[0], T[2], z)))]; d and [M.viga((T[0], y, z-3), (T[1], y, z), .08, .08, 'metal', 'galva') for y in T[2:]]
    [M.caja((x-.35, -7.6, S0), (x+.35, -6.8, 27), 'metal', 'grisc', caras='xXyYZ') for x in (12, 13.4)]; pasarela(M, 10.6, 14.9, -9.4, -5, 26, c='galva'); M.caja((11.2, -8.6, 26.6), (14.2, -5.8, 28.6), 'metal', 'azul')
    for x, y in ((20, -21), (20, -10), (31, -21), (31, -10)): M.tubo([(13, -7.2, 26.4), (x, y, S0+16.4)], .17, 'metal', 'galva', 7)
    celosia(M, (19.5, -10, S0+17.2), (19.5, -21, S0+17.2), .9, .7, 1.5, c='galva', e=.06, caras=2) if d else None; M.tubo([(12.4, -7.2, 25), (6, -7.2, 13), (0.4, -7.2, 7.5), (0, -7.2, 6.6)], .2, 'metal', 'galva', 10, codo=.8); M.torno((0, -7.2, 6.9), (0, 0, -1), [(.3, 0), (.3, .4), (.22, .5), (.22, 1.4), (.32, 1.85)], 'metal', 'galva', 12); M.perfil((3.4, -7.2, S0), (3.4, -7.2, 9.2), .24, .24, 'metal', 'galva'); M.caja((3, -7.6, S0-.2), (3.8, -6.8, S0+.2), 'hormigon'); M.viga((3.4, -7.2, 8.2), (.6, -7.2, 7.3), .12, .16, 'metal', 'galva')
    N = (20, 40, 2, 26); nave(g, N, 6.5, 2.4, '#e0d8c4', '#a5573f', 'y', 'revoco', 1, vent=3, techo='teja' if 0 else 'chapa'); [porton(M, 'O', N, u, u+4.2, S0+4.8, 'verde') for u in (3, 13)]; porton(M, 'S', N, 7.5, 12.5, S0+5, 'verde'); banda(M, W, 'E', N, 2, 22, 3.8, 5, 2.4); foso_via(M, 9, 17); M.caja((2.6, 9, S0), (4.4, 17, .6), 'hormigon'); cinta(M, (4, 13, S0+.6), (20.4, 13.01, 5.2), 1.2, cerrada=False, apoyos=(.6,))
    M.caja((8, 20, S0), (13, 26, S0+.06), 'metal', 'griso'); B = (46, 56, 6, 22); oficina(g, B, 2, '#ede3cc'); M.caja((41.5, -24, S0-.1), (45, -8, S0+.12), 'metal', 'griso'); [farola(M, L, x, y, 9, d_) for x, y, d_ in ((42, 0, (0, 1)), (16, 27, (0, -1)))]; carga(g, (0, -7.2, 5.05), (0, 13, 0), (0, 44, 1.2))
pon('Cooperativa', cooperativa, 'Cooperativa agrícola', ['grano', 'fruta'], ['abono'], [(['grano'], 'carga', (0, 5.05, -7.2)), (['abono'], 'descarga', (0, 0, 13)), (['fruta'], 'carga', (0, 1.2, 44))], (3, -28, 58, 28), 'La fruta se carga con Nave_Mercancias, que se pone a continuación, en Carga_3.', luces=['Lampara', 'Ventanas'])
def harinera(g):
    """fabrica de harinas de ladrillo, de principios del siglo XX, con sus silos"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; LA = '#d19a80'; solera(M, 3.2, 50, -28, 28, 'hormigon', '#e2d9ca'); b = (16, 30, -24, 6); h = 19.; nave(g, b, h, 3.4, LA, None, 'y', 'ladrillo', 1.2, False, True, 0, 'teja')
    for z in range(5):
        for k, n in (('O', 9), ('E', 9), ('S', 4), ('N', 4)): Lg = 30 if k in 'OE' else 14; [banda(M, W, k, b, u-.7, u+.7, S0+1.4+z*3.8, S0+3.6+z*3.8, .7, 'blanco', 3) for u in np.linspace(2, Lg-2, n if d else 0) if not (k == 'O' and z == 0 and int(u*10) % 3 == 0)]
        M.caja((b[0]-.10, b[2]-.10, S0+4.1+z*3.8), (b[1]+.10, b[3]+.10, S0+4.45+z*3.8), 'hormigon', '#e8dcc4', caras='xXyYzZ') if z < 4 or 1 else None
    if not d: [banda(M, W, k, b, 1.4, (30 if k in 'OE' else 14)-1.4, S0+1.6+z*3.8, S0+3.2+z*3.8) for k in 'OESN' for z in range(5)]
    [M.caja((x-.35, y-.35, S0), (x+.35, y+.35, h), 'ladrillo', LA, caras='xXyY') for x in (b[0], b[1]) for y in np.linspace(b[2], b[3], 6)]; Q = (30, 36, -12, -4); cuerpo(M, Q, 27, 'ladrillo', LA, 1.2); [banda(M, W, k, Q, 2 if k in 'SN' else 3, 4 if k in 'SN' else 5, z, z+2.2, 1, 'blanco', 3) for k in 'ESN' for z in (4, 9, 14, 20)]; [M.caja((Q[0]-.12, Q[2]-.12, z), (Q[1]+.12, Q[3]+.12, z+.5), 'hormigon', '#e8dcc4', caras='xXyYzZ') for z in (18.4, 26.2)]
    for i in range(4): y = 10.5+i*5.; M.torno((20, y, S0-.2), (0, 0, 1), [(2.5, 0), (2.5, 21)], 'hormigon', '#e3d8c2', 24, tapas=False); M.torno((20, y, 20.6), (0, 0, 1), [(2.6, 0), (2.6, .5), (0, .8)], 'hormigon', None, 24, tapas=False)
    M.caja((18.4, 6, 21.6), (21.6, 28, 24.4), 'chapa', 'grisc'); foso_via(M, 12, 22); D = (2.6, 8, 12, 22); cuerpo(M, D, 6, 'ladrillo', LA); banda(M, W, 'S', D, 1.4, 4, 2, 3.6, .9); cinta(M, (7, 17, 3), (18, 17, 21), apoyos=(.5,)); muelle(M, -20, 4, 5.4); M.caja((MX+.6, -20, 5.3), (16, 4, 5.5), 'chapa', '#8c4a38'); [M.perfil((6.8, y, 1.2), (6.8, y, 5.3), .16, .16, 'metal', 'verde') for y in np.linspace(-19.5, 3.5, 6)]; M.caja((7.15, -20, S0-.2), (16, 4, 1.2), 'hormigon', None, caras='yYZ', mundo=True); [hoja(M, (16, 6), (0, -1), u, u+2.6, 1.22, 4.2, -.08, .08, 'madera', 'verde', 'verde') for u in (6, 14, 22)]
    [pila(M, 9+2*(i % 3), -18+i*2.2, 1.2, 1.1, 1.1, 1.2, 'revoco', '#efe6d0', .06) for i in range(9)]; chimenea(g, M, 40, -18, 32, 1.7, 1.0, 'ladrillo', LA); oficina(g, (38, 48, 2, 14), 2, '#efe2c4'); farola(M, L, 34, 8, 9, (0, -1)); farola(M, L, 12, 26, 9, (0, -1)); [pantalla(M, L, (6, y, 5.2), .2) for y in (-14, -4)]; carga(g, (0, 17, 0), (0, -8, 1.2))
pon('Harinera', harinera, 'Fábrica de harinas', ['paletizada'], ['grano'], [(['grano'], 'descarga', (0, 0, 17)), (['paletizada'], 'carga', (0, 1.2, -8))], (3, -28, 50, 28), '', luces=['Lampara', 'Ventanas'])
def fertilizantes(g):
    """fabrica de abono: torre de granulado, almacen en forma de A y carga sobre la via"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 4.2, 88, -34, 34, 'hormigon', '#e4dfd4'); M.torno((66, -14, S0-.2), (0, 0, 1), [(7.2, 0), (7.2, 52)], 'hormigon', '#dcd7ca', 34, tapas=False); M.torno((66, -14, 51.6), (0, 0, 1), [(7.7, 0), (7.7, 1.2), (6.6, 1.2), (6.6, 5), (6.9, 5), (0, 6.4)], 'metal', 'grisc', 34, tapas=False); E = (73.4, 78.4, -17, -11); cuerpo(M, E, 60, 'chapa', '#9db3a6'); [M.caja((72.8, -16, z), (73.6, -12, z+.4), 'metal', 'griso') for z in np.arange(8, 56, 8)]; [banda(M, W, 'E', E, 2, 4, z, z+2, 1, 'griso') for z in np.arange(6, 58, 6)] if d else None
    x0, x1, y0, y1 = 20., 46., -28., 30.; xm = 33.; A = [(x0, S0-.2), (x1, S0-.2), (x1, 2), (xm+2.2, 17), (xm-2.2, 17), (x0, 2)]; M.prisma(A, 'y', y0, y1, 'chapa', '#c9d1c6'); M.caja((xm-2.2, y0-.02, 16.8), (xm+2.2, y1+.02, 20.2), 'chapa', '#8fa898'); [M.viga((x, y0, z), (x, y1, z), .3, .3, 'metal', 'griso') for x, z in ((x0, 2), (x1, 2))]; b = (x0, x1, y0, y1); porton(M, 'S', b, 10, 16, S0+6, 'verde'); porton(M, 'N', b, 10, 16, S0+6, 'verde')
    if d: [M.viga(p, q, .2, .3, 'metal', '#9fb0a4') for y in np.linspace(y0+3, y1-3, 9) for p, q in (((x0-.02, y, 2), (xm-2.2, y, 17.06)), ((x1+.02, y, 2), (xm+2.2, y, 17.06)))]
    cinta(M, (66, -14, S0+3), (35, -26, 18), apoyos=(.35, .7)); cinta(M, (xm, 12, S0+2), (13, 6, 15), apoyos=()) if 0 else None; T = (10, 17, 2, 10); cuerpo(M, T, 17, 'chapa', '#9db3a6'); banda(M, W, 'S', T, 1, 6, 8, 10, 1.6, 'griso'); banda(M, W, 'O', T, 1, 7, 12, 14, 1.6, 'griso'); cinta(M, (21, 6, 2), (16, 6.01, 13), apoyos=()); puente_manga(M, 6, 10); [tanque(M, x, 18, 5, 11, c, a0=i) for i, (x, c) in enumerate(((56, 'blanco'), (68, 'blanco'), (80, '#d9e2e6')))]; esfera(M, 84-2, -24, 5.)
    torre_proceso(M, 55, 0, 1.4, 34, 'aluminio', 3); torre_proceso(M, 61, 1, 1.9, 26, 'grisc', 2); chimenea(g, M, 55, -26, 45, 1.6, 1.2, 'metal', 'gris', n=18); tubos(M, [(56, 1, 8), (66, 1, 8), (66, -6.6, 8)], .25, 'aluminio', 3, .7); oficina(g, (54, 68, 26, 33), 2, '#e3e1d6'); [farola(M, L, x, y, 10, d_) for x, y, d_ in ((49, 8, (1, 0)), (12, -14, (1, 0)))]; carga(g, (0, 6, 5.05))
pon('Fabrica_Abono', fertilizantes, 'Fábrica de abono', ['abono'], [], [(['abono'], 'carga', (0, 5.05, 6))], (4, -34, 88, 34), '', luces=['Lampara', 'Ventanas'])

# ================= FABRICAS Y DISTRIBUCION =================
def fabrica_coches(g):
    """fabrica de automoviles: nave de montaje en dientes de sierra, pintura, oficinas y campa"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 116, -56, 56, 'asfalto', 'gris'); B = (34, 88, -52, 28); sierra(g, B, 9.5, 10, 2.8, '#e4e7e9', '#9aa3a9'); M.caja((B[0]-.1, B[2]-.1, 7.2), (B[1]+.1, B[3]+.1, 8.4), 'chapa', '#2f6fa3', caras='xXyYzZ')
    banda(M, W, 'O', B, 3, 77, 3.2, 5.4, 2.6, 'griso', 2); banda(M, W, 'E', B, 3, 77, 3.2, 5.4, 2.6, 'griso', 2); [porton(M, 'S', B, u, u+4.6, S0+5, '#2f6fa3') for u in (6, 14, 36, 44)]
    P = (88.2, 112, -40, 10); cuerpo(M, P, 17, 'chapa', '#cfd6da', 1.6); M.caja((P[0], P[2]-.1, 13), (P[1]+.1, P[3]+.1, 14.4), 'chapa', '#2f6fa3', caras='XyYzZ'); [chimenea(g, M, 94+6*i, y, 24, .8, .8, 'metal', 'aluminio', nodo=f'Humo_{i*2+j+1}' if i+j else 'Humo', z0=16.6, n=12) for i in range(3) for j, y in enumerate((-28, -8))]; d and [M.caja((x, y, 16.6), (x+4, y+3, 18.8), 'metal', 'gris') for x in (92, 103) for y in (-36, -20, 0)]
    N = (13, 32, -50, 6); nave(g, N, 9, 2, '#e4e7e9', '#9aa3a9', 'y', vent=5); [porton(M, 'O', N, u, u+4, 4.6, '#2f6fa3', 1.22) for u in (8, 20, 32, 44)]; muelle(M, -50, 6, 11.25); M.caja((3.4, -50, 6.0), (13, 6, 6.25), 'chapa', '#9aa3a9'); [M.perfil((5, y, 1.2), (5, y, 6), .24, .24, 'metal', '#2f6fa3') for y in np.linspace(-49, 5, 9)]; [M.torno((9+2.4*(i % 2), -46+i*2.6, 1.2+.8), (0, 1, 0), [(.8, 0), (.8, 1.4)], 'metal', '#8f9499', 16) for i in range(6)]
    O = (34, 74, 34, 48); oficina(g, O, 4, '#eef0f1', 'revoco', 'griso', 'N', 3.5); M.caja((52, 48, S0+3.6), (56, 53, S0+3.9), 'metal', 'griso'); [M.perfil((x, 52.6, S0), (x, 52.6, S0+3.6), .2, .2, 'metal', 'griso') for x in (52.3, 55.7)]
    # campa: plazas pintadas; los coches los pone el juego en los nodos
    for i in range(5): x = 8+i*5.2; [M.cara([(x, y, S0+.035), (x+4.6, y, S0+.035), (x+4.6, y+.1, S0+.035), (x, y+.1, S0+.035)], 'metal', 'blanco') for y in np.arange(14, 54.1, 2.6)] if d else None
    [g.nodo(f'Plaza_{i*15+j+1}', (10.3+i*5.2, 15.3+j*2.6, S0+.03), 90) for i in range(5) for j in range(15)]; [farola(M, L, x, y, 12, d_) for x, y, d_ in ((7, 34, (1, 0)), (31, 34, (-1, 0)), (80, 40, (0, -1)), (31.9, 10, (-1, 0)))]; valla(M, [(5, 55.8), (115.8, 55.8), (115.8, -55.8), (5, -55.8)], 2.4, paso=6); carga(g, (0, -22, 1.2), (0, 34, S0+.3))
pon('Fabrica_Automoviles', fabrica_coches, 'Fábrica de automóviles', ['automoviles'], ['bobinas', 'acero', 'paletizada'], [(['bobinas', 'acero', 'paletizada'], 'descarga', (0, 1.2, -22)), (['automoviles'], 'carga', (0, -.4, 34))], (3, -56, 116, 56), 'Los coches se cargan con Rampa_Automoviles. Los nodos Plaza_1 a Plaza_75 son las plazas de la campa.', luces=['Lampara', 'Ventanas'])
def centro_logistico(g):
    """almacen de reparto: muelle del tren a un lado y puertas de camion al otro"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 74, -46, 46, 'asfalto', 'gris'); B = (10, 50, -40, 36); NA = '#d9742b'; cuerpo(M, B, 12.5, 'chapa', '#e9ecee', 1.9, ct='grisc'); M.caja((B[0]-.1, B[2]-.1, 9.6), (B[1]+.1, B[3]+.1, 11.4), 'chapa', NA, caras='xXyYzZ')
    muelle(M, -40, 36, 8.25); M.caja((3.2, -40, 6.0), (10, 36, 6.3), 'chapa', '#9aa3a9'); [M.perfil((5.2, y, 1.2), (5.2, y, 6), .24, .24, 'metal', 'griso') for y in np.linspace(-39, 35, 11)]; [porton(M, 'O', B, u, u+4, 5, 'gris', 1.22) for u in np.arange(6, 72, 9)]
    for i, y in enumerate(np.arange(-36, 32, 5.)):                 # muelles de camion
        a = (50, y); M.caja((50, y, S0), (50.5, y+3.4, .55), 'metal', 'gomma'); M.caja((50, y-.1, .5), (50.7, y+3.5, 4.4), 'metal', 'griso', caras='XyYzZ'); M.cara([(50.72, y+.35, .6), (50.72, y+3.05, .6), (50.72, y+3.05, 3.7), (50.72, y+.35, 3.7)], 'chapa', 'blanco'); d and M.cara([(50.72, y+1.2, 4.0), (50.72, y+2.2, 4.0), (50.72, y+2.2, 4.3), (50.72, y+1.2, 4.3)], 'metal', NA); d and [M.cara([(54, q, S0+.036), (68, q, S0+.036), (68, q+.12, S0+.036), (54, q+.12, S0+.036)], 'metal', 'blanco') for q in (y-.8,)]
    for i in range(3 if d else 1): [M.caja((14+j*8, -34+i*24, 12.2), (17+j*8, -31+i*24, 13.8), 'metal', 'grisc') for j in range(4)]
    for i in range(6): [W.cara([(15+j*9, -30+i*11, 12.2), (17+j*9, -30+i*11, 12.2), (17+j*9, -25+i*11, 12.2), (15+j*9, -25+i*11, 12.2)], 'M_Ventana') for j in range(4)]
    oficina(g, (30, 50, 36.2, 45), 3, '#eef0f1', puerta='N'); [pila(M, 7.6+1.4*(i % 2), -37+i*4.4+(i % 3)*.6, 1.2, 1.2, 1., 1.1+.5*(i % 3), 'madera', '#c9a06a', .03) for i in range(16)]; [farola(M, L, x, y, 12, d_) for x, y, d_ in ((71, -30, (-1, 0)), (71, 0, (-1, 0)), (71, 28, (-1, 0)))]; d and [pantalla(M, L, (6.5, y, 5.9), .2) for y in np.arange(-32, 36, 13)]; carga(g, (0, -16, 1.2), (0, 16, 1.2))
pon('Centro_Logistico', centro_logistico, 'Centro logístico', ['paqueteria'], ['paqueteria', 'paletizada', 'contenedores', 'fruta'], [(['paqueteria', 'paletizada', 'fruta'], 'ambas', (0, 1.2, -16)), (['paqueteria', 'paletizada', 'contenedores', 'fruta'], 'ambas', (0, 1.2, 16))], (3, -46, 74, 46), 'Los contenedores necesitan Grua_Portico al lado.', luces=['Lampara', 'Ventanas'])
def obra(g):
    """edificio en construccion con grua torre que gira"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 50, -24, 24, 'grava', '#b5a68e'); x0, x1, y0, y1 = 22., 42., -14., 10.; C = '#cbc6bb'; F = 5
    for k in range(F+1):
        z = S0+k*3.4; r = 1 if k < F else .55; M.caja((x0, y0, z), (x1, y0+(y1-y0)*r, z+.28), 'hormigon', C)
        if k == F: break
        for x in np.linspace(x0+.6, x1-.6, 4): [M.viga((x, y, z+.28), (x, y, z+3.4), .42, .42, 'hormigon', C) for y in np.linspace(y0+.6, y1-.6, 5) if k < F-1 or y < y0+14]
        if k > 0 and d: M.barandilla([(x0+.1, y0+.1, z+.28), (x1-.1, y0+.1, z+.28), (x1-.1, y1-.1, z+.28), (x0+.1, y1-.1, z+.28), (x0+.1, y0+.1, z+.28)], 1.0, 'metal', 'naranja', 3.2)
    for k in range(2): z = S0+k*3.4+.28; M.muro((x0+.1, y0+.1), (x1-.1, y0+.1), z, z+3.12, .24, 'ladrillo', None, [(u, u+1.6, z+.9, z+2.4) for u in (2, 6.5, 11.5, 16)], puntas=False); k == 0 and M.muro((x1-.1, y0+.1), (x1-.1, y1-.1), z, z+3.12, .24, 'ladrillo', None, [(u, u+1.6, z+.9, z+2.4) for u in (3, 9, 15)], puntas=False)
    [M.cil((x, y, S0+F*3.4+.2), (x, y, S0+F*3.4+1.5), .03, 'v_oxido', None, n=4) for x in np.linspace(x0+.4, x1-.4, 12) for y in (y0+.4, y0+6.4, y0+12.5)] if M.lv == 0 else None
    if d:                                                         # andamio
        for x in np.arange(x0, x1+.1, 2.5): [M.cil((x, y0-q, S0), (x, y0-q, S0+9.8), .03, 'metal', 'galva', n=4) for q in (.35, 1.3)]
        for z in (S0+2, S0+4, S0+6, S0+8): M.caja((x0, y0-1.3, z), (x1, y0-.35, z+.05), 'madera', 'madera'); M.viga((x0, y0-1.3, z+1), (x1, y0-1.3, z+1), .04, .04, 'metal', 'galva')
    G = (16., -4.); H = 38.; M.caja((G[0]-2.4, G[1]-2.4, S0-.3), (G[0]+2.4, G[1]+2.4, S0+.7), 'hormigon'); celosia(M, (*G, S0+.7), (*G, H), 1.6, 1.6, 1.8, 'metal', 'amarillo', (0, 1, 0), .14); T = g.pieza('Grua', (*G, H)); gx, gy = G; T.cil((gx, gy, H), (gx, gy, H+.8), .95, 'metal', 'griso', n=14); celosia(T, (gx, gy, H+.8), (gx, gy, H+6.5), 1.2, 1.2, 1.6, 'metal', 'amarillo', (0, 1, 0), .12); celosia(T, (gx+.7, gy, H+1.6), (gx+34, gy, H+1.6), 1.1, 1.2, 1.7, 'metal', 'amarillo', e=.09); celosia(T, (gx-.7, gy, H+1.6), (gx-11, gy, H+1.6), 1.1, .9, 1.7, 'metal', 'amarillo', e=.09); T.caja((gx-11, gy-1, H-.4), (gx-8, gy+1, H+1.8), 'hormigon'); [T.cil((gx, gy, H+6.6), p, .035, 'metal', 'negro', n=4) for p in ((gx+22, gy, H+2.2), (gx-10, gy, H+2.1))]; T.caja((gx+.7, gy-1.7, H+.2), (gx+2.2, gy-.6, H+2.2), 'metal', 'blanco'); T.caja((gx+19, gy-.6, H+.7), (gx+20.4, gy+.6, H+1.1), 'metal', 'griso'); T.cil((gx+19.7, gy, 24), (gx+19.7, gy, H+.7), .03, 'metal', 'negro', n=4); T.caja((gx+19.4, gy-.3, 23.3), (gx+20, gy+.3, 24), 'metal', 'amarillo'); g.gira('Grua', 'Grua_girar', 'z', [(0, 0), (12, 110), (18, 110), (30, 0)])
    [M.caja((8, y, S0+.1), (14, y+2.4, S0+2.7), 'chapa', c) for y, c in ((14, 'blanco'), (17, 'azulc'))]; muelle(M, -20, -4, 5); [pila(M, 9.5+i*2.2, -14, S0+.05, 1.8, 6, .9, 'v_oxido', None) for i in range(2)]; [pila(M, 10+(i % 3)*1.5, 2+i//3*1.5, S0+.05, 1.2, 1.2, 1.2, 'ladrillo', None) for i in range(6)]; silo_alto(M, 46, 14, 1.3, 5, 10, 'grisc')
    with M.en((46, -16, S0)): M.monton(3.6, 3.4, 2.4, 'grava', '#cbb890', 16, 3, 2)
    with M.en((46, -8, S0)): M.monton(3.4, 3.2, 2.2, 'grava', None, 16, 3, 4)
    valla(M, [(7.5, -23.8), (49.8, -23.8), (49.8, 23.8), (7.5, 23.8)], 2., 'verdec'); farola(M, L, 18, 20, 9, (0, -1)); carga(g, (0, -12, 1.2))
pon('Obra', obra, 'Edificio en obras', [], ['cemento', 'acero', 'balasto', 'paletizada'], [(['cemento', 'acero', 'balasto', 'paletizada'], 'descarga', (0, 1.2, -12))], (3, -24, 50, 24), 'La grúa torre gira con Grua_girar. Su brazo llega a 34 m.', animaciones={'Grua_girar': 30.0}, luces=['Lampara'])
def cuartel(g):
    """cuartel: garita y barrera, dos pabellones, hangar de carros y torre de vigilancia"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; solera(M, 3.2, 76, -40, 40, 'asfalto', 'gris'); OC, TJ = '#d8c39a', None
    for y in (-34, 20):
        b = (46, 60, y, y+14); 
    for b in ((40, 68, 14, 26), (40, 68, -8, 4)): nave(g, b, S0+7.2, 2.6, OC, None, 'x', 'revoco', .7, False, True, 0, 'teja'); [banda(M, W, k, b, u, u+1.2, z, z+1.6, .6, 'blanco', 2) for k in 'SN' for z in (S0+1.2, S0+4.6) for u in np.arange(2, 26, 3.2) if not (k == 'S' and abs(u-13) < 2 and z < 1)] if d else [banda(M, W, k, b, 2, 26, z, z+1.4) for k in 'SN' for z in (S0+1.2, S0+4.6)]; hoja(M, (b[0], b[2]), (1, 0), 13, 15, S0+.05, S0+2.6, -.08, .08, 'madera', 'verde', 'verde', False)
    H = (24, 68, -36, -18); nave(g, H, 7, 2.6, '#7d8468', '#5f6650', 'x', vent=4); [porton(M, 'N', H, u, u+6.6, 5.4, '#5f6650') for u in np.arange(2, 42, 8.2)]
    P = [(8, -39.5), (75.5, -39.5), (75.5, 39.5), (8, 39.5)]                    # muro y torres
    for p, q in zip(P, P[1:]): M.viga((*p, S0+1.2), (*q, S0+1.2), .3, 2.8, 'revoco', OC); d and M.viga((*p, S0+2.75), (*q, S0+2.75), .4, .16, 'hormigon')
    for x, y in ((72, 36), (72, -36)): [M.viga((x+i*1.1, y+j*1.1, S0), (x+i*.9, y+j*.9, 7), .2, .2, 'metal', 'griso') for i in (-1, 1) for j in (-1, 1)]; M.caja((x-1.5, y-1.5, 7), (x+1.5, y+1.5, 8.1), 'chapa', '#7d8468'); b = (x-1.4, x+1.4, y-1.4, y+1.4); W.caja((x-1.35, y-1.35, 8.1), (x+1.35, y+1.35, 9.3), 'M_Ventana', caras='xXyY'); M.piel([[(x-2, y-2, 9.3), (x+2, y-2, 9.3), (x+2, y+2, 9.3), (x-2, y+2, 9.3)], [(x-.1, y-.1, 10.3), (x+.1, y-.1, 10.3), (x+.1, y+.1, 10.3), (x-.1, y+.1, 10.3)]], 'chapa', '#5f6650'); d and M.escalera(x-1.6, y, S0, 7, (-1, 0))
    G = (14, 18, 28, 32); oficina(g, G, 1, OC); B = g.pieza('Barrera', (13, 30, S0+1)); B.cil((13, 30, S0+1), (13, 22.6, S0+1), .06, 'metal', 'blanco', n=8); [B.cil((13, 30-q, S0+1), (13, 29.4-q, S0+1), .063, 'metal', 'rojo', n=8) for q in (1, 2.6, 4.2, 5.8)]; M.caja((12.7, 29.8, S0), (13.3, 30.5, S0+1.2), 'metal', 'amarillo'); g.gira('Barrera', 'Barrera_subir', 'x', [(0, 0), (3, 85)]); M.cil((32, 10, S0), (32, 10, 12), .07, 'metal', 'blanco', n=8, r1=.04); M.torno((32, 10, S0), (0, 0, 1), [(1.2, 0), (1.2, .3), (.5, .5)], 'hormigon', None, 10)
    BA = g.pieza('Bandera', (32, 10, 11)); n = 6 if d else 1; Q = lambda i, z: V((32.08+2.6*i/n, 10+.12*sin(i*1.7)*(i/n), z))
    for i in range(n):
        for z0, z1, c in ((9.9, 10.35, 'rojo'), (10.35, 11.25, 'amarillo'), (11.25, 11.7, 'rojo')): q = [Q(i, z0), Q(i+1, z0), Q(i+1, z1), Q(i, z1)]; BA.cara(q, 'metal', c); BA.cara([p+V((0, .01, 0)) for p in q[::-1]], 'metal', c)
    [farola(M, L, x, y, 10, d_) for x, y, d_ in ((36, -12, (0, -1)), (36, 30, (1, 0)))]; [g.nodo(f'Plaza_{i+1}', (28+i*7, -12, S0+.03), 180) for i in range(5)]; carga(g, (0, -20, 1.2))
pon('Cuartel', cuartel, 'Cuartel', ['vehiculos_militares'], ['vehiculos_militares'], [(['vehiculos_militares'], 'ambas', (0, 1.2, -20))], (3, -40, 76, 40), 'Los vehículos suben por Rampa_Testera, al final de una vía. Los nodos Plaza_1 a Plaza_5 son para los carros.', animaciones={'Barrera_subir': 3.0}, luces=['Lampara', 'Ventanas'])

# ================= PUERTO =================
def muelle_puerto(g):
    """24 m de muelle: la via a un lado y el agua al otro. El borde esta a 26 m de la via; el agua, a -3,2 m"""
    M = g.pieza('Muelle'); x0, x1, z = 2.6, 26., S0+.05; g.vecinos = [Matrix.Translation((0, k, 0)) for k in (-24, 24)]; M.cara([(x0, 0, z), (x1-.6, 0, z), (x1-.6, 24, z), (x0, 24, z)], 'hormigon', 'grisc', mundo=True); M.piel([[(x1-.6, y, z), (x1-.6, y, z+.28), (x1, y, z+.28), (x1, y, S0-9)] for y in (0, 24)], 'hormigon', '#b9b4a8', tapas=False, abierto=True); M.cara([(x0, 24, S0-9), (x0, 0, S0-9), (x0, 0, z), (x0, 24, z)], 'hormigon'); [M.cara([(x0, y, S0-9), (x1, y, S0-9), (x1, y, z), (x0, y, z)][::q], 'hormigon', '#b9b4a8') for y, q in ((0, 1), (24, -1))]
    for y in (4, 12, 20): M.torno((x1-1.2, y, z), (0, 0, 1), [(.32, 0), (.24, .1), (.2, .42), (.38, .5), (.34, .64), (0, .68)], 'metal', 'griso', 12); M.torno((x1+.02, y+2, S0-1.4), (1, 0, 0), [(.55, 0), (.55, .5), (.3, .5)], 'metal', 'gomma', 14); M.lv < 2 and [M.cil((x1+.3, y+2+s*.3, S0-1.0), (x1, y+2+s*.5, z+.2), .025, 'metal', 'oxido' if 0 else 'griso', n=4) for s in (-1, 1)]
    [M.caja((x-.06, 0, z-.02), (x+.06, 24, z+.03), 'metal', 'gris', caras='xXZ') for x in (5.5, 23.5)]; [M.cara([(x, 0, z+.005), (x+.15, 0, z+.005), (x+.15, 24, z+.005), (x, 24, z+.005)], 'metal', 'amarillo') for x in (4.4, 24.6)]; M.lv < 2 and M.escalera(x1+.02, 23, S0-5, z+.2, (1, 0), c='oxido' if 0 else 'griso')
pon('Muelle_Puerto', muelle_puerto, 'Muelle de puerto, 24 m', [], [], [], (2.6, 0, 26, 24), 'Se repite cada 24 m a lo largo de la vía. El nivel del agua va a −3,2 m.', tipo_=None, borde_m=26.0, agua_m=-3.2)
def grua_puerto(g):
    """grua de contenedores de puerto: coge del barco y deja en el vagon"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); L = g.pieza('Lampara'); d = M.lv < 2; c = '#2f6fa3'; xa, xb, Y = 5.5, 23.5, 9.; H = 30.; z0 = S0+.05
    for x in (xa, xb):
        for s in (-1, 1): M.caja((x-.6, s*Y-1.0, z0+1.2), (x+.6, s*Y+1.0, H), 'metal', c); M.caja((x-.5, s*Y-3.4, z0+.7), (x+.5, s*Y+3.4, z0+1.5), 'metal', c); [M.torno((x-.2, s*Y+q, z0+.40), (1, 0, 0), [(.38, 0), (.38, .4)], 'metal', 'griso', 14) for q in (-3, -2, 2, 3)]
        M.caja((x-.6, -Y, 12.), (x+.6, Y, 13.6), 'metal', c); M.caja((x-.6, -Y, H-1.6), (x+.6, Y, H), 'metal', c)
    for s in (-1, 1): M.caja((xa, s*Y-.6, 11.8), (xb, s*Y+.6, 13.2), 'metal', c); M.viga((xa, s*Y, 13), (xb, s*Y, H-1.5), .8, .8, 'metal', c)
    # pluma: del vagon (x = 0) a 34 m mas alla del borde
    for s in (-1, 1): M.caja((-6, s*3-.45, H), (60, s*3+.45, H+1.9), 'metal', c)
    for x in np.arange(-6, 60.1, 6 if d else 22): M.viga((x, -3, H+1.4), (x, 3, H+1.4), .5, .5, 'metal', c)
    A = V((xb-1, 0, H+20)); [M.viga((xb, s*Y, H), A+V((0, s*1.2, 0)), .8, .8, 'metal', c) for s in (-1, 1)]; [M.viga((xa, s*Y*.9, H), A+V((0, s*1.2, 0)), .5, .5, 'metal', c) for s in (-1, 1)]; M.caja((xb-1.6, -1.8, H+19.4), (xb-.4, 1.8, H+20.8), 'metal', c); [M.viga(A+V((0, s*1.2, 0)), (x, s*3, H+1.9), .22, .22, 'metal', 'griso') for x in (40, 57) for s in (-1, 1)]; [M.viga(A+V((0, s*1.2, 0)), (-4, s*3, H+1.9), .22, .22, 'metal', 'griso') for s in (-1, 1)]
    M.caja((2, -3.4, H+1.9), (14, 3.4, H+6.4), 'chapa', 'blanco'); b = (2, 14, -3.4, 3.4); banda(M, W, 'S', b, 2, 10, H+3.6, H+4.8, 2)
    if d: peldanos_torre(M, xa-1.6, -Y, z0, H); [M.barandilla([(-6, s*3.4, H+1.9), (60, s*3.4, H+1.9)], 1.0, 'metal', 'amarillo', 4) for s in (-1, 1)]
    T = g.pieza('Carro', (0, 0, H)); T.caja((-2.4, -3.2, H-.5), (2.4, 3.2, H+.2), 'metal', 'amarillo'); T.caja((2.6, -1.2, H-3.2), (5, 1.2, H-.5), 'metal', 'blanco'); W2 = g.pieza('Cabina', (0, 0, H), 'Carro'); W2.caja((2.7, -1.22, H-2.4), (5.02, 1.22, H-1.1), 'M_Ventana', caras='XyY'); g.mueve('Carro', 'Carro_mover', [(0, (0, 0, 0)), (10, (42, 0, 0)), (14, (42, 0, 0)), (24, (0, 0, 0))])
    K = g.pieza('Agarre', (0, 0, 16), 'Carro'); [K.cil((x, y, 16.6), (x*1.0, y, H-.5), .025, 'metal', 'negro', n=4, tapas=False) for x in (-.8, .8) for y in (-1.5, 1.5)]; K.caja((-1.0, -2, 16.2), (1.0, 2, 16.7), 'metal', 'amarillo'); [K.caja((x-.15, -6.05, 15.9), (x+.15, 6.05, 16.2), 'metal', 'amarillo') for x in (-1, 1)]; [K.caja((-1.2, y-.15, 15.8), (1.2, y+.15, 16.2), 'metal', 'amarillo') for y in (-5.9, 5.9)]
    [foco(M, L, (x, s*3.3, H-.1), (0, 0, -1), .25) for x in (10, 30, 50) for s in (-1, 1)]; carga(g, (0, 0, 1.2))
def peldanos_torre(M, x, y, z0, z1):
    n = int((z1-z0)/3.6)
    for i in range(n): s = 1 if i % 2 == 0 else -1; a = z0+(z1-z0)*i/n; b = z0+(z1-z0)*(i+1)/n; peldanos(M, (x, y-s*1.6, a), (x, y+s*1.6, b), .8, c='griso') if M.lv == 0 else M.viga((x, y-s*1.6, a), (x, y+s*1.6, b), .8, .1, 'metal', 'griso'); M.caja((x-.5, y+s*1.6-.5, b-.05), (x+.5, y+s*1.6+.5, b), 'rejilla', 'griso')
    [M.perfil((x-.55, y+q, z0), (x-.55, y+q, z1), .14, .14, 'metal', 'griso') for q in (-2.1, 2.1)]
pon('Grua_Puerto', grua_puerto, 'Grúa de contenedores de puerto', ['contenedores', 'automoviles', 'paletizada'], ['contenedores', 'acero', 'bobinas', 'automoviles', 'cemento'], [(['contenedores'], 'ambas', (0, 1.2, 0))], (4, -13, 26, 13), 'Va sobre Muelle_Puerto, con sus carriles a 5,5 y 23,5 m de la vía. El carro llega 34 m más allá del borde.', animaciones={'Carro_mover': 24.0}, luces=['Lampara', 'Ventanas'])
for n in ('Muelle_Puerto',): MODELOS[n][1].pop('tipo_')
if __name__ == '__main__': lanzar('industrias', MODELOS)
