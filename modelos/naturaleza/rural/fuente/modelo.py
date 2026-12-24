"""Casas, horreos, molinos, muros y demas construcciones del campo: lo que dice en que lugar se esta. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); import nat; from obra import *; from nat import *
AT, AL, ME, MD, DE, BO = 'atlantico', 'alpino', 'meseta', 'mediterraneo', 'desierto', 'boreal'; TODOS = [AT, AL, ME, MD, DE, BO]; MODELOS = {}
def pon(n, fn, nombre, tipo, climas, alto, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'climas': climas, 'altura_m': alto, 'niveles': 3, **k, 'notas': notas})
CAL, PIEDRA, MAD, OSC = '#f4f1e8', '#d8d0c0', '#8f6f4e', '#5d4632'

# ================= PIEZAS =================
class _R(nat._Modelo):
    def pieza(s, *a, **k): M = super().pieza(*a, **k); M.bisel = .012; M.fino = 1.5; return M
kit.Modelo = _R; _ventana = ventana
def ventana(M, W, a, d, u0, u1, z0, z1, e, *k, **kk):
    """la de siempre y, de cerca, con visillos detras del cristal en muchas de ellas"""
    _ventana(M, W, a, d, u0, u1, z0, z1, e, *k, **kk); f = k[3] if len(k) > 3 else kk.get('fondo', .12)
    if M.lv or z1-z0 < .5 or u1-u0 < .4: return
    r = np.random.default_rng(int(abs(a[0]*131+a[1]*71+u0*53+z0*37)*10)); g = r.random(); o = V((*a, 0)); d = V((*d, 0)); n = V((d.y, -d.x, 0)); L = u1-u0; P = lambda u, z: o+d*u+Z*z-n*(f+.024)
    if g > .75: return
    w, zc = (r.uniform(.18, .34)*L, z0+.03) if g < .5 else (L*.5, z0+(z1-z0)*.45); cv = ('#f3efe6', '#e9e2d0', '#f7f5f0', '#c9b39a')[int(r.integers(4))]
    for p, q in ((u0+.03, u0+w), (u1-w, u1-.03)): M.cara([P(p, zc), P(q, zc), P(q, z1-.03), P(p, z1-.03)], 'chapa', cv)
def losa(M, p, e, t, c=None, bordes=(), canto='madera', cc=OSC, bajo=None):
    """faldon de tejado: poligono visto desde arriba en sentido antihorario. bordes: lados que quedan al aire"""
    p = [V(q) for q in p]; n = geometry.normal(p); u = Z.cross(n); u = u.normalized() if u.length > 1e-3 else V((1, 0, 0)); q = [a+Z*e for a in p]; M.cara(q, t, c, eje=u); M.cara(p[::-1], bajo or canto, cc)
    for i in bordes: a, b = i, (i+1) % len(p); M.cara([p[a], p[b], q[b], q[a]], canto, cc)
    if t == 'teja' and 0 in bordes and abs(q[0].z-q[1].z) < .01: alero(M, q[0], q[1], c, canal=False)
def manto(M, p, e0, g, bordes, dentro=.28):
    """capa de nieve sobre un faldon, con los bordes redondeados"""
    p = [V(q) for q in p]; n = geometry.normal(p); m = len(p); L = [((p[(i+1) % m]-p[i]).normalized()) for i in range(m)]; N = [n.cross(d) for d in L]
    def anillo(k, z):
        r = []
        for i in range(m):
            a, b = i-1, i; da, db = (k if a % m in bordes else 0), (k if b in bordes else 0); den = 1+N[a].dot(N[b]); v = N[a].cross(N[b]).dot(n)
            w = (N[a]*da+N[b]*db)/max(den, .3) if da == db else (L[a]*(-da/max(.2, abs(v)))*-1*0+ (L[b]*da/max(.25, abs(L[b].dot(N[a]))) if da else L[a]*-db/max(.25, abs(L[a].dot(N[b])))))
            r.append(p[i]+w+Z*z)
        return r
    k = (0, -.05, .06, dentro) if M.lv == 0 else (0, .10) ; z = (e0-.02, e0+g*.45, e0+g*.85, e0+g) if M.lv == 0 else (e0-.02, e0+g); A = [anillo(a, b) for a, b in zip(k, z)]; M.n += 1
    for a, b in zip(A, A[1:]):
        for i in bordes: j = (i+1) % m; M.cara([a[i], a[j], b[j], b[i]], 's_nieve', None, nuevo=False)
    M.cara(A[-1], 's_nieve', nuevo=False)
def cubierta(g, M, b, z, alto, vx=.5, vy=.4, e=.10, t='teja', c=None, nieve=False, canto='madera', cc=OSC):
    """dos aguas con la cumbrera a lo largo de y. b = (x0, x1, y0, y1). z: apoyo en los muros"""
    x0, x1, y0, y1 = b; m = (x0+x1)/2; k = alto/(m-x0); zb = z-vx*k; a, b_ = x0-vx, x1+vx; c0, c1 = y0-vy, y1+vy; zt = z+alto; F = [[(a, c1, zb), (a, c0, zb), (m, c0, zt), (m, c1, zt)], [(b_, c0, zb), (b_, c1, zb), (m, c1, zt), (m, c0, zt)]]
    for f in F: losa(M, f, e, t, c, (0, 1, 3), canto, cc); nieve and manto(g.pieza('Nieve'), f, e, .34, (0, 1, 3))
    if t == 'teja' and not nieve and M.lv < 2: M.tubo([(m, c0-.02, zt+e), (m, c1+.02, zt+e)], .11, 'teja', None, 8)
def cuatro_aguas(g, M, b, z, alto, v=.5, e=.10, t='teja', c=None, cumbre=0., nieve=False, canto='madera', cc=OSC):
    """tejado a cuatro aguas. cumbre: largo de la cumbrera, a lo largo de y"""
    x0, x1, y0, y1 = b[0]-v, b[1]+v, b[2]-v, b[3]+v; m, n = (x0+x1)/2, (y0+y1)/2; zb = z-v*alto/((b[1]-b[0])/2); zt = z+alto; p, q = (m, n-cumbre/2, zt), (m, n+cumbre/2, zt); A, B, C, D = (x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)
    F = [[A, B, p], [B, C, q, p], [C, D, q], [D, A, p, q]] if cumbre else [[A, B, p], [B, C, p], [C, D, p], [D, A, p]]
    for f in F: losa(M, f, e, t, c, (0,), canto, cc); nieve and manto(g.pieza('Nieve'), f, e, .30, (0,))
    if t == 'teja' and not nieve and M.lv < 2:
        for a, r in ((A, p), (B, p), (C, q), (D, q))+(((p, q),) if cumbre else ()): M.tubo([V(a)+Z*e, V(r)+Z*e], .10, 'teja', None, 8)
def pinon(M, b, z, alto, e, t, c=None, huecos=()):
    """triangulo de los dos extremos, bajo la cubierta"""
    x0, x1, y0, y1 = b; m = (x0+x1)/2; T = [(x0, z), (x1, z), (m, z+alto)]; M.prisma(T, 'y', y0, y0+e, t, c, huecos); M.prisma(T, 'y', y1-e, y1, t, c)
def casa(g, b, z0, z1, e, t, c, hu, marco='blanco', puerta=MAD, recerco=None, contra=None):
    """muros con sus huecos. Cada hueco: (u0, u1, z0, z1, clase): v ventana, k ventana con contraventanas, p puerta, g porton, d hueco abierto"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); caja_muros(M, *b, z0, z1, e, t, c, {k: [h[:4] for h in v] for k, v in hu.items()})
    for k, v in hu.items():
        a, u = LADO[k](b); n = V((u[1], -u[0], 0)); o = V((*a, 0)); u3 = V((*u, 0))
        for h in v:
            q = h[4] if len(h) > 4 else 'v'; h = h[:4]
            if q in 'vk': ventana(M, W, a, u, *h, e, marco, 2, 2 if h[3]-h[2] < 1.3 else 3, .12, None)
            if q == 'p': hoja(M, a, u, *h, .12, .06, 'madera', puerta, puerta, False)
            if q == 'g': m = (h[0]+h[1])/2; hoja(M, a, u, h[0], m-.01, *h[2:], .08, .06, 'madera', puerta, puerta); hoja(M, a, u, m+.01, h[1], *h[2:], .08, .06, 'madera', puerta, puerta)
            if q == 'k' and M.lv < 2:
                w = (h[1]-h[0])/2
                for s, x in ((-1, h[0]-w-.03), (1, h[1]+.03)): i, j = o+u3*x+Z*h[2]+n*.03, o+u3*(x+w)+Z*h[3]+n*.07; P = [i, i+u3*w, i+u3*w+n*.05, i+n*.05]; M.piel([P, [r+Z*(h[3]-h[2]) for r in P]], 'madera', contra or 'verde')
            if recerco and M.lv < 2 and q != 'd':
                T, C = recerco; w = .16
                for p0, p1 in ((o+u3*(h[0]-w/2)+Z*h[2], o+u3*(h[0]-w/2)+Z*h[3]), (o+u3*(h[1]+w/2)+Z*h[2], o+u3*(h[1]+w/2)+Z*h[3]), (o+u3*(h[0]-w)+Z*(h[3]+w/2), o+u3*(h[1]+w)+Z*(h[3]+w/2)))+(((o+u3*(h[0]-w)+Z*(h[2]-w/2), o+u3*(h[1]+w)+Z*(h[2]-w/2)),) if q in 'vk' else ()): M.viga(p0+n*.01, p1+n*.01, w, .07, T, C, n)
    return M, W
def esquinas(M, b, z0, z1, t='piedra', c=PIEDRA, h=.34):
    if M.lv == 2: return
    x0, x1, y0, y1 = b; n = max(1, round((z1-z0)/h)); h = (z1-z0)/n; o = .025
    for sx, x in ((1, x0), (-1, x1)):
        for sy, y in ((1, y0), (-1, y1)):
            for i in range(n):
                a, d = (.52, .30) if i % 2 else (.30, .52)
                if M.lv == 1: a = d = .4
                if M.lv == 1 and i: continue
                M.caja((min(x-sx*o, x+sx*a), min(y-sy*o, y+sy*d), z0+i*h+.01), (max(x-sx*o, x+sx*a), max(y-sy*o, y+sy*d), (z0+(i+1)*h-.01) if M.lv == 0 else z1), t, c, caras='xXyY')
def chimenea(g, M, x, y, z0, z1, w=.6, d=.6, t='piedra', c=None, nieve=False):
    M.caja((x-w/2, y-d/2, z0), (x+w/2, y+d/2, z1), t, c, caras='xXyYZ'); M.caja((x-w/2-.07, y-d/2-.07, z1), (x+w/2+.07, y+d/2+.07, z1+.10), 'hormigon', None)
    if M.lv < 2: M.caja((x-w*.28, y-d*.28, z1+.10), (x+w*.28, y+d*.28, z1+.32), t, c, caras='xXyYZ')
    if nieve: M.lv < 2 and M.caja((x-w*.33, y-d*.33, z1+.30), (x+w*.33, y+d*.33, z1+.46), 's_nieve')
def tablas(M, a, b, z0, z1, w=.16, e=.03, c=MAD, hueco=.012, pico=0., t='madera'):
    """tabla vertical tras tabla, de a a b; en el nivel lejano, un solo panel"""
    a, b = V((*a, 0)), V((*b, 0)); d = (b-a); L = d.length; d.normalize(); n = V((d.y, -d.x, 0)); k = max(1, round(L/w)) if M.lv == 0 else 1; r = np.random.default_rng(int(L*100)+7)
    for i in range(k):
        u0, u1 = L*i/k+(hueco if k > 1 else 0), L*(i+1)/k-(hueco if k > 1 else 0); P = [a+d*u0, a+d*u1, a+d*u1-n*e, a+d*u0-n*e]; s = r.uniform(.86, 1.08); q = tuple(min(1, x*s) for x in lin(c)); zz = z1+r.uniform(-.02, .02)*(pico > 0)
        if pico and k > 1: m = (u0+u1)/2; F = [a+d*u0+Z*z0, a+d*u1+Z*z0, a+d*u1+Z*(zz-pico), a+d*m+Z*zz, a+d*u0+Z*(zz-pico)]; M.cara(F, t, q, eje=Z); M.cara([f-n*e for f in F[::-1]], t, q, eje=Z); [M.cara([F[j-1], F[j-1]-n*e, F[j]-n*e, F[j]], t, q, nuevo=False) for j in (0, 2, 3, 4)] if 0 else [M.cara([F[j], F[j]-n*e, F[(j+1) % 5]-n*e, F[(j+1) % 5]], t, q, nuevo=False) for j in range(1, 5)]
        else: M.piel([[p+Z*z0 for p in P], [p+Z*zz for p in P]], t, q)
def balcon(M, x0, x1, y, z, fondo=1.1, c=MAD, alto=.95, pies=False, lados=True):
    """corredor de madera delante de un muro que mira a -y"""
    Y = y-fondo; M.caja((x0, Y, z-.10), (x1, y, z), 'madera', c); n = max(2, round((x1-x0)/2.2))
    for i in range(n+1): x = x0+.06+(x1-x0-.12)*i/n; M.viga((x, Y+.06, z), (x, Y+.06, z+alto), .09, .09, 'madera', c); M.viga((x, y, z-.42), (x, Y+.1, z-.14), .10, .12, 'madera', c) if M.lv < 2 and not pies else None; pies and M.viga((x, Y+.06, -.1), (x, Y+.06, z-.1), .16, .16, 'madera', c)
    M.viga((x0, Y+.05, z+alto), (x1, Y+.05, z+alto), .08, .09, 'madera', c); tablas(M, (x0+.05, Y+.03), (x1-.05, Y+.03), z+.06, z+alto-.04, .17, .025, c, .028)
    if lados: [M.viga((x, Y, z+alto), (x, y, z+alto), .08, .08, 'madera', c) for x in (x0+.04, x1-.04)]; tablas(M, (x0+.03, y), (x0+.03, Y), z+.06, z+alto-.04, .17, .025, c, .028); tablas(M, (x1-.03, Y), (x1-.03, y), z+.06, z+alto-.04, .17, .025, c, .028)
def nieve_suelo(g, b, r=.9, h=.30):
    """nieve acumulada al pie de los muros"""
    M = g.pieza('Nieve'); x0, x1, y0, y1 = b; n = 3 if M.lv < 2 else 1; P = lambda k, z: [(x0-k, y0-k, z), (x1+k, y0-k, z), (x1+k, y1+k, z), (x0-k, y1+k, z)]; A = [P(r*(1-i/n)+.0*i, h*(i/n)**1.6-.03) for i in range(n+1)]; M.n += 1
    for a, b_ in zip(A, A[1:]): [M.cara([a[i], a[(i+1) % 4], b_[(i+1) % 4], b_[i]], 's_nieve', nuevo=False) for i in range(4)]
def lena(M, x0, x1, y0, y1, h, sem=1, c=None):
    """pila de lena vista por las cabezas"""
    r = np.random.default_rng(sem)
    if M.lv: return M.caja((x0, y0, 0), (x1, y1, h), 'cor_haya', c)
    z = .09; k = 0
    while z < h:
        x = x0+.09+.09*(k % 2)
        while x < x1-.05: q = r.uniform(.075, .098); y_ = y0+r.uniform(-.03, .03); M.torno((x, y_, z), (0, 1, 0), [(q, 0), (q, y1-y0)], 'cor_haya', c, 7, tapas=False); M.poli([(x+q*cos(t), y_, z+q*sin(t)) for t in np.linspace(0, 2*pi, 6, endpoint=False)][::1], 'madera', '#d9b98a'); x += .185
        z += .16; k += 1
    M.cara([(x1, y1, 0), (x0, y1, 0), (x0, y1, h-.1), (x1, y1, h-.1)], 'cor_haya', '#6b5a48')          # por detras y a los lados, un fondo
    M.cara([(x0, y0+.12, 0), (x1, y0+.12, 0), (x1, y0+.12, h-.1), (x0, y0+.12, h-.1)], 'cor_haya', '#4a3d30')
    M.cara([(x0+.02, y1, 0), (x0+.02, y0+.06, 0), (x0+.02, y0+.06, h-.1), (x0+.02, y1, h-.1)], 'cor_haya', '#6b5a48'); M.cara([(x1-.02, y0+.06, 0), (x1-.02, y1, 0), (x1-.02, y1, h-.1), (x1-.02, y0+.06, h-.1)], 'cor_haya', '#6b5a48')

# ================= NORTE =================
def horreo(g):
    """horreo asturiano: caja de madera sobre cuatro pegollos con muelas de piedra, para que no suban los ratones"""
    M = g.pieza('Edificio'); d = M.lv < 2; s = 2.35; H = 2.25
    for x in (-s, s):
        for y in (-s, s): M.piel([[(x+i*r, y+j*r, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((.36, -.2), (.34, .1), (.20, H-.42))], 'piedra', PIEDRA); M.torno((x, y, H-.42), (0, 0, 1), [(.62, 0), (.66, .06), (.62, .16)], 'piedra', PIEDRA, 14); M.caja((x-.28, y-.28, H-.26), (x+.28, y+.28, H-.10), 'madera', OSC)
    for q in (-s, s): M.viga((q, -s-.55, H+.05), (q, s+.55, H+.05), .32, .30, 'madera', OSC); M.viga((-s-.55, q, H+.27), (s+.55, q, H+.27), .30, .20, 'madera', OSC)
    z = H+.37; M.caja((-s-1.05, -s-1.05, z), (s+1.05, s+1.05, z+.09), 'madera', MAD); z += .09; h = 2.25; w = s+.05; [tablas(M, a, b, z, z+h, .30, .05, '#7a5b3f', .006) for a, b in (((-w, -w), (w, -w)), ((w, -w), (w, w)), ((w, w), (-w, w)), ((-w, w), (-w, -w)))]
    for x in (-w, w): [M.viga((x, y, z), (x, y, z+h), .20, .20, 'madera', OSC) for y in (-w, w)]
    M.viga((0, -w-.03, z+1.0), (0, -w-.03, z+1.0+.001), .01, .01, 'madera', OSC) if 0 else None; hoja(M, (-w, -w), (1, 0), w-.45, w+.45, z+.02, z+1.75, -.05, .05, 'madera', '#4f3b2a', '#4f3b2a', False)
    r = s+1.0; k = 12 if d else 1                                  # corredor con barrotes
    for a, b in (((-r, -r), (r, -r)), ((r, -r), (r, r)), ((r, r), (-r, r)), ((-r, r), (-r, -r))):
        M.viga((*a, z+.92), (*b, z+.92), .09, .09, 'madera', OSC); n = 26 if M.lv == 0 else 7 if d else 0
        for i in range(n): t = (i+.5)/n; x, y = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t; M.viga((x, y, z), (x, y, z+.90), .05, .05, 'madera', MAD)
        M.viga((*a, z), (*a, z+h+.10), .13, .13, 'madera', OSC); M.viga((*a, z+h+.06), (*b, z+h+.06), .14, .16, 'madera', OSC)
    cuatro_aguas(g, M, (-r, r, -r, r), z+h+.12, 1.75, .45, .10, 'teja', None, 0.); M.torno((0, 0, z+h+1.9), (0, 0, 1), [(.14, 0), (.12, .15), (.05, .22), (.09, .32), (0, .42)], 'piedra', PIEDRA, 8)
    for i in range(6): M.caja((-.75, -r-2.05+i*.30, -.2), (.75, -r-1.75+i*.30+(0 if i < 5 else .05), .30+i*.33), 'piedra', PIEDRA)      # subidoria: no llega a tocar el horreo
pon('Horreo', horreo, 'Hórreo asturiano', 'casa', [AT], 6.9)
def horreo_gallego(g):
    """granero estrecho de piedra sobre pies, con rendijas para que corra el aire"""
    M = g.pieza('Edificio'); L, w, h0 = 3.4, .85, 1.35
    for y in np.linspace(-L+.5, L-.5, 4):
        M.muro((-w, y-.18), (w, y-.18), -.2, h0-.14, .36, 'piedra', PIEDRA); M.caja((-w-.22, y-.38, h0-.14), (w+.22, y+.38, h0), 'piedra', PIEDRA)
    M.caja((-w-.05, -L-.05, h0), (w+.05, L+.05, h0+.2), 'piedra', PIEDRA); z, h = h0+.2, 1.55; b = (-w, w, -L, L); caja_muros(M, *b, z, z+h, .18, 'piedra', PIEDRA, {'S': [(w-.35, w+.35, z+.05, z+1.4)]}); hoja(M, (-w, -L), (1, 0), w-.35, w+.35, z+.05, z+1.4, .08, .05, 'madera', '#6b2f22', '#6b2f22', False); pinon(M, b, z+h, .62, .18, 'piedra', PIEDRA)
    if M.lv < 2:
        for s in (-1, 1):
            for i in range(4): y = -L+.55+i*1.6; [M.caja((min(s*(w-.02), s*(w+.025)), y+j*.17, z+.2), (max(s*(w-.02), s*(w+.025)), y+j*.17+.06, z+h-.2), 'madera', '#2b221a', caras='xXyYzZ') for j in range(7 if M.lv == 0 else 1)] if M.lv == 0 else M.caja((min(s*(w-.02), s*(w+.02)), y, z+.2), (max(s*(w-.02), s*(w+.02)), y+1.1, z+h-.2), 'madera', '#4b4034')
    cubierta(g, M, b, z+h, .62, .22, .16, .07, 'teja'); zt = z+h+.66
    for y in (-L, L): M.piel([[(i*r, y+j*r, zz) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, zz in ((.14, zt), (.09, zt+.35))], 'piedra', PIEDRA); M.caja((-.05, y-.05, zt+.35), (.05, y+.05, zt+.85), 'piedra', PIEDRA); M.caja((-.2, y-.05, zt+.58), (.2, y+.05, zt+.68), 'piedra', PIEDRA)
pon('Horreo_Gallego', horreo_gallego, 'Hórreo gallego', 'casa', [AT], 4.6)
def cabana(nieve):
    def f(g):
        """cabana de pastores: piedra vista y losas de pizarra"""
        b = (-2.9, 2.9, -4.2, 4.2); h = 2.9; M, W = casa(g, b, -.3, h, .55, 'piedra', None, {'S': [(2.2, 3.5, -.05, 2.0, 'p')], 'E': [(1.5, 2.2, 1.1, 1.8), (5.8, 6.5, 1.1, 1.8)], 'O': [(5.6, 6.3, 1.1, 1.8)]}, OSC, '#6d5237', ('madera', OSC)); pinon(M, b, h, 1.75, .55, 'piedra', None, [[(-.35, h+.35), (.35, h+.35), (.35, h+.95), (-.35, h+.95)]]); M.caja((-.36, -4.0, h+.34), (.36, -3.9, h+.96), 'madera', OSC); esquinas(M, b, -.1, h)
        cubierta(g, M, b, h, 1.75, .32, .22, .10, 'pizarra', None, nieve, 'pizarra', None); chimenea(g, M, 1.2, 2.4, h+.6, h+2.1, .55, .7, 'piedra', None, nieve); nieve and nieve_suelo(g, b)
    return f
pon('Cabana_Piedra', cabana(0), 'Cabaña de piedra y pizarra', 'casa', [AT, AL], 5.2); pon('Cabana_Piedra_Nevada', cabana(1), 'Cabaña de piedra, nevada', 'casa', [AT, AL], 5.4)
def casa_norte(g):
    """casa de aldea de dos plantas con corredor de madera"""
    b = (-5.2, 5.2, -4, 4); M, W = casa(g, b, -.3, 5.6, .5, 'revoco', '#efe2c4', {'S': [(1.2, 2.2, 1.0, 2.2), (4.6, 5.8, -.05, 2.2, 'p'), (8.0, 9.0, 1.0, 2.2), (1.4, 2.4, 3.05, 5.0, 'p'), (4.7, 5.7, 3.05, 5.0, 'p'), (8.0, 9.0, 3.05, 5.0, 'p')], 'E': [(3.4, 4.4, 1.0, 2.2), (3.4, 4.4, 3.8, 4.9)], 'N': [(1.6, 2.5, 1.0, 2.1), (7.7, 8.6, 1.0, 2.1), (1.6, 2.5, 3.8, 4.9), (7.7, 8.6, 3.8, 4.9)], 'O': [(3.4, 4.4, 3.8, 4.9)]}, 'blanco', '#3c5a48', ('piedra', PIEDRA)); esquinas(M, b, -.1, 5.6); [M.muro(p, q, -.3, .9, .04, 'piedra', None, h, puntas=False) for p, q, h in (((-5.24, -4.04), (5.24, -4.04), [(4.5, 5.9, -.3, .9)]), ((5.24, -4.04), (5.24, 4.04), ()), ((5.24, 4.04), (-5.24, 4.04), ()), ((-5.24, 4.04), (-5.24, -4.04), ()))]
    balcon(M, -4.9, 4.9, -4, 3.0, 1.15, '#6b4a30'); [M.viga((x, -5.08, 3.9), (x, -5.08, 5.42), .12, .12, 'madera', '#6b4a30') for x in np.linspace(-4.84, 4.84, 5)]; M.viga((-5.0, -5.08, 5.46), (5.0, -5.08, 5.46), .14, .16, 'madera', '#6b4a30')
    with M.en(giro=90):
        B = (-5.2, 4, -5.2, 5.2); m = -.6; al = 2.2; F = [[(-5.55, 5.6, 5.42), (-5.55, -5.6, 5.42), (0, -5.6, 7.9), (0, 5.6, 7.9)], [(4.5, -5.6, 5.42), (4.5, 5.6, 5.42), (0, 5.6, 7.9), (0, -5.6, 7.9)]]; [losa(M, f, .11, 'teja', None, (0, 1, 3)) for f in F]; M.lv < 2 and M.tubo([(0, -5.62, 8.0), (0, 5.62, 8.0)], .11, 'teja', None, 8)
        for y, e in ((-5.2, .5), (4.7, .5)): M.prisma([(-4, 5.6), (4, 5.6), (4, 5.66), (0, 7.87), (-4, 6.08)], 'y', y, y+e, 'revoco', '#efe2c4')
    chimenea(g, M, 2.9, 1.4, 6.6, 8.6, .7, .6, 'revoco', '#efe2c4')
pon('Casa_Norte', casa_norte, 'Casa de aldea del norte', 'casa', [AT], 8.9)
def muro_seco(fin=False, sem=4):
    def f(g):
        """3 m de muro de piedra sin mortero: piedras una a una de cerca, un bloque de lejos"""
        M = g.pieza('Muro'); M.ang = 50; r = np.random.default_rng(sem); L = 3.; H = 1.05
        if M.lv: M.piel([[(-.30, y, -.2), (.30, y, -.2), (.20, y, H*(1.17 if y < 2.9 or not fin else .45)), (-.20, y, H*(1.17 if y < 2.9 or not fin else .45))] for y in (0, L)], 'piedra', PIEDRA); return
        M.piel([[(-.24, y, -.2), (.24, y, -.2), (.15, y, H*.85), (-.15, y, H*.85)] for y in (.02, L-.02 if not fin else L-.5)], 'piedra', '#6a655a'); z = -.05
        while z < H-.08:
            h = r.uniform(.15, .22); y = 0. if z > .1 else 0.; an = .30-.10*z/H; tope = L if not fin else L-.9*max(0, z)/H
            while y < tope-.05:
                w = min(r.uniform(.22, .48), tope-y); w = tope-y if tope-y-w < .14 else w
                for s in (-1, 1): p = r.uniform(-.02, .03); t = r.uniform(.72, 1.04); c = tuple(t*x for x in lin(PIEDRA)); j = r.uniform(-.025, .025, 8); x0, x1 = s*.06, s*(an+p); a = [(x0, y+.006, z), (x1, y+.012+j[0], z+.01+j[1]), (x1, y+w-.012+j[2], z+.01+j[3]), (x0, y+w-.006, z)]; b_ = [(x0, y+.006, z+h), (x1-s*.03, y+.02+j[4], z+h-.012+j[5]), (x1-s*.03, y+w-.02+j[6], z+h-.012+j[7]), (x0, y+w-.006, z+h)]; M.piel([a, b_], 's_granito', c)
                y += w
            z += h
        y = 0.; tope = L if not fin else L-.75
        while y < tope-.05: w = min(r.uniform(.12, .26), tope-y); h = r.uniform(.13, .24); t = r.uniform(.78, 1.05); a = r.normal(0, .04); M.piel([[(-.21, y+.006, z-.02), (.21, y+.006, z-.02), (.19, y+w-.006, z-.02), (-.19, y+w-.006, z-.02)], [(-.17, y+.02+a, z+h), (.16, y+.02+a, z+h*.9), (.16, y+w-.02+a, z+h*.92), (-.17, y+w-.02+a, z+h)]], 's_granito', tuple(t*x for x in lin(PIEDRA))); y += w
    return f
pon('Muro_Piedra', muro_seco(), 'Muro de piedra seca, 3 m', 'cerca', [AT, AL, ME, MD], 1.25, 'Se repite cada 3 m, hacia el fondo.', largo_m=3.0); pon('Muro_Piedra_Final', muro_seco(True, 9), 'Final de muro de piedra', 'cerca', [AT, AL, ME, MD], 1.25, largo_m=3.0)
def cerca(nieve):
    def f(g):
        """3 m de valla de prado: dos postes de media vara y tres travesanos"""
        M = g.pieza('Cerca'); r = np.random.default_rng(2)
        for y in (.0, 1.5): M.torno((0, y, -.4), (0, 0, 1), [(.075, 0), (.07, 1.62), (.02, 1.66)], 'cor_seca', None, 7); nieve and M.torno((0, y, 1.22), (0, 0, 1), [(.08, 0), (.09, .05), (.03, .13)], 's_nieve', None, 7)
        for z in (.35, .70, 1.04): a, b = r.normal(0, .015, 2); M.tubo([(.075, -.06, z+a), (.08, 1.5, z), (.075, 3.06, z+a)], .045, 'cor_seca', None, 6); nieve and M.tubo([(.075, 0, z+a+.055), (.08, 1.5, z+.055), (.075, 3, z+a+.055)], .034, 's_nieve', None, 5)
    return f
pon('Cerca_Madera', cerca(0), 'Valla de prado, 3 m', 'cerca', [AT, AL, BO], 1.26, 'Se repite cada 3 m, hacia el fondo.', largo_m=3.0); pon('Cerca_Madera_Nevada', cerca(1), 'Valla de prado nevada, 3 m', 'cerca', [AL, BO], 1.35, 'Se repite cada 3 m, hacia el fondo.', largo_m=3.0)
def portilla(g): M = g.pieza('Portilla'); [M.viga((0, y, -.4), (0, y, 1.5), .16, .16, 'madera', MAD) for y in (0, 3.0)]; [M.viga((.02, .12, z), (.02, 2.88, z), .11, .04, 'madera', MAD, (1, 0, 0)) for z in (.25, .52, .79, 1.06, 1.3)]; [M.viga((-.015, a, b), (-.015, c, d), .10, .03, 'madera', MAD, (1, 0, 0)) for a, b, c, d in ((.16, .2, .16, 1.35), (2.84, .2, 2.84, 1.35), (.2, .25, 2.8, 1.3))]
pon('Portilla', portilla, 'Portilla de prado', 'cerca', [AT, AL, ME], 1.5, largo_m=3.0)
def almiar(g): M = g.pieza('Almiar'); n = M.lados(20); r = np.random.default_rng(3); q = r.uniform(0, 6.28, 3); P = [(1.55, -.05), (1.75, .5), (1.8, 1.3), (1.55, 2.2), (1.05, 3.0), (.5, 3.6), (.12, 3.95)]; P = P if M.lv < 2 else P[::2]; M.piel([[(R*(1+.05*sin(3*a+q[0])+.04*sin(7*a+q[1]+z))*cos(a), R*(1+.05*sin(3*a+q[0])+.04*sin(7*a+q[1]+z))*sin(a), z) for a in np.linspace(0, 2*pi, n, endpoint=False)] for R, z in P], 'paja', '#cfcab8'); M.cil((0, 0, 3.7), (.04, 0, 5.0), .05, 'cor_seca', n=6, r1=.03)
pon('Almiar', almiar, 'Almiar de hierba', 'campo', [AT, BO], 5.)
def cruceiro(g):
    M = g.pieza('Cruceiro'); [M.torno((0, 0, z), (0, 0, 1), [(r, 0), (r, h)], 'piedra', PIEDRA, 8, gira=pi/8) for r, z, h in ((1.35, -.2, .45), (1.0, .25, .25), (.66, .50, .25))]; M.caja((-.32, -.32, .75), (.32, .32, 1.3), 'piedra', PIEDRA); M.torno((0, 0, 1.3), (0, 0, 1), [(.17, 0), (.14, 2.7), (.20, 2.78), (.24, 2.95), (.16, 3.0)], 'piedra', PIEDRA, 8)
    for a, b in (((-.075, -.07, 4.3), (.075, .07, 5.45)), ((-.42, -.07, 4.92), (.42, .07, 5.07))): M.caja(a, b, 'piedra', PIEDRA, bis=.02)
    M.lv < 2 and [M.torno((0, -.10, 4.62), (0, 0, 1), [(.04, 0), (.06, .2), (.05, .34), (.03, .38), (.05, .46), (0, .52)], 'piedra', '#c9c0af', 7), M.viga((-.3, -.10, 5.0), (.3, -.10, 5.0), .04, .04, 'piedra', '#c9c0af')]
pon('Cruceiro', cruceiro, 'Cruceiro', 'monumento', [AT], 5.45)

# ================= ALPES =================
def chalet(nieve):
    def f(g):
        """chalet suizo: planta baja encalada, las de arriba de madera, tejado de mucho vuelo y balcones con flores"""
        b = (-5.4, 5.4, -5, 5); M, W = casa(g, b, -.3, 2.7, .45, 'revoco', CAL, {'S': [(1.2, 2.5, .9, 2.1, 'k'), (4.75, 6.05, -.05, 2.2, 'p'), (8.3, 9.6, .9, 2.1, 'k')], 'E': [(2., 3.1, .9, 2.1), (6.6, 7.7, .9, 2.1)], 'N': [(2., 3.1, .9, 2.1), (7.4, 8.5, .9, 2.1)], 'O': [(2., 3.1, .9, 2.1), (6.6, 7.7, .9, 2.1)]}, 'blanco', '#6b4a30', ('madera', OSC), '#8f2f22')
        c = '#d2bda4'; B = (-5.5, 5.5, -5.1, 5.1); casa(g, B, 2.7, 5.4, .3, 'tronco_pared', c, {'S': [(1.4, 2.5, 3.5, 4.8, 'k'), (4.5, 6.5, 2.85, 4.9, 'p'), (8.5, 9.6, 3.5, 4.8, 'k')], 'E': [(2., 3.1, 3.5, 4.8, 'k'), (7.0, 8.1, 3.5, 4.8, 'k')], 'N': [(2., 3.1, 3.5, 4.8), (7.9, 9., 3.5, 4.8)], 'O': [(2., 3.1, 3.5, 4.8, 'k'), (7.0, 8.1, 3.5, 4.8, 'k')]}, 'blanco', '#6b4a30', None, '#8f2f22')
        al = 2.75; pinon(M, B, 5.4, al, .3, 'tronco_pared', c, [[(-1.5, 5.75), (-.6, 5.75), (-.6, 6.9), (-1.5, 6.9)], [(.6, 5.75), (1.5, 5.75), (1.5, 6.9), (.6, 6.9)]]); [ventana(M, W, (-5.5, -5.1), (1, 0), u, u+.9, 5.75, 6.9, .3, 'blanco', 2, 2, .10, None) for u in (4.0, 6.1)]
        balcon(M, -5.5, 5.5, -5.1, 2.85, 1.25, '#7a5233'); balcon(M, -3.4, 3.4, -5.1, 5.5, 1.05, '#7a5233')
        for q, y, z, n in ((5.2, -6.42, 3.72, 10), (3.1, -6.22, 6.37, 6)):         # jardineras
            M.caja((-q, y-.14, z-.24), (q, y+.10, z), 'madera', OSC)
            if not nieve and M.lv < 2: r = np.random.default_rng(n); H = g.hojas('Flores'); [H.tarjeta((x, y-.03, z-.05), (r.normal(0, .15), -.35, 1), (1, r.normal(0, .2), 0), .62, .42, 'amapola', None, (1, 1, 1)) for x in np.linspace(-q+.25, q-.25, n*(2 if M.lv == 0 else 1))]
        z = 5.4
        cubierta(g, M, B, z, al, 1.45, 1.75, .16, 'pizarra', '#b9b3aa', nieve, 'madera', '#6b4a30')
        if M.lv < 2:
            k = al/5.5
            for y in (-6.75, 6.75, -5.1, 5.1): [M.viga((s*6.75, y, z-1.25*k-.10), (0, y, z+al-.10), .16, .20, 'madera', '#6b4a30') for s in (-1, 1)]
            for x in (-5.4, -2.7, 0, 2.7, 5.4): zz = z+al-abs(x)*k-.30; M.viga((x, -6.8, zz), (x, -5.1, zz), .16, .20, 'madera', '#6b4a30'); M.viga((x, 5.1, zz), (x, 6.8, zz), .16, .20, 'madera', '#6b4a30')
        chimenea(g, M, 2.4, 1.6, 6.4, 8.9, .75, .75, 'revoco', CAL, nieve); lena(M, 5.46, 5.9, -3.6, -.6, 1.3) if 0 else None; nieve and nieve_suelo(g, b, 1.2, .38)
    return f
pon('Chalet', chalet(0), 'Chalet alpino', 'casa', [AL], 9.3); pon('Chalet_Nevado', chalet(1), 'Chalet alpino nevado', 'casa', [AL, BO], 9.4)
def granero(nieve):
    def f(g):
        """granero de troncos sobre pies de piedra"""
        M = g.pieza('Edificio'); w, L, z, h = 2.6, 3.1, .85, 2.5; c = '#b8a791'; [M.piel([[(x+i*r, y+j*r, zz) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, zz in ((.32, -.2), (.22, z-.16))], 'piedra', PIEDRA) for x in (-w+.2, 0, w-.2) for y in (-L+.2, L-.2)]; [M.torno((x, y, z-.16), (0, 0, 1), [(.42, 0), (.42, .10)], 'piedra', PIEDRA, 10) for x in (-w+.2, 0, w-.2) for y in (-L+.2, L-.2)]
        M.caja((-w-.1, -L-.1, z-.06), (w+.1, L+.1, z+.14), 'madera', c); z += .14; b = (-w, w, -L, L); casa(g, b, z, z+h, .2, 'tronco_pared', c, {'S': [(w-.55, w+.55, z+.05, z+1.8, 'p')]}, 'blanco', '#553c28'); pinon(M, b, z+h, 1.45, .2, 'tronco_pared', c)
        if M.lv < 2:                                               # cabezas de los troncos cruzados en las esquinas
            for i in range(10 if M.lv == 0 else 0):
                zz = z+.125+i*.25; [M.torno((s*(w-.08), t*L, zz), (0, t, 0), [(.115, 0), (.115, .24)], 'madera', '#a58560', 7) for s in (-1, 1) for t in (-1, 1)] if i % 2 else [M.torno((s*w, t*(L-.08), zz), (s, 0, 0), [(.115, 0), (.115, .24)], 'madera', '#a58560', 7) for s in (-1, 1) for t in (-1, 1)]
        cubierta(g, M, b, z+h, 1.45, .75, .85, .12, 'pizarra', '#a9a298', nieve, 'madera', c); [M.caja((-.6, -L-.95+i*.3, -.1), (.6, -L-.6+i*.3, .28+i*.27), 'piedra', PIEDRA) for i in range(3)]; nieve and nieve_suelo(g, b, .5, .2)
    return f
pon('Granero_Alpino', granero(0), 'Granero de troncos', 'casa', [AL, BO], 5.1); pon('Granero_Alpino_Nevado', granero(1), 'Granero de troncos nevado', 'casa', [AL, BO], 5.4)
def iglesia(nieve):
    def f(g):
        """iglesia de pueblo de montana con torre de aguja"""
        b = (-4, 4, -5, 9); h = 5.2; hu = {'E': [(u, u+1.0, 1.7, 4.2) for u in (2.5, 6.2, 9.9)], 'O': [(u, u+1.0, 1.7, 4.2) for u in (3.1, 6.8, 10.5)]}; M, W = casa(g, b, -.3, h, .6, 'revoco', CAL, hu, OSC, '#5a3f2a', ('piedra', PIEDRA)); pinon(M, b, h, 3.9, .6, 'revoco', CAL); cubierta(g, M, b, h, 3.9, .45, .35, .13, 'pizarra', None, nieve); esquinas(M, b, -.1, h)
        t = (-2.1, 2.1, -8.8, -4.6); H = 12.; casa(g, t, -.3, H, .6, 'revoco', CAL, {'S': [(1.4, 2.8, -.05, 2.7, 'p'), (1.75, 2.45, 5.6, 7.0), (1.35, 2.85, 9.3, 11.2, 'd')], 'E': [(1.35, 2.85, 9.3, 11.2, 'd')], 'O': [(1.35, 2.85, 9.3, 11.2, 'd')], 'N': [(1.35, 2.85, 9.3, 11.2, 'd')]}, OSC, '#5a3f2a', ('piedra', PIEDRA)); esquinas(M, t, -.1, H); M.caja((-2.25, -8.95, 8.6), (2.25, -4.45, 8.8), 'piedra', PIEDRA); M.caja((-2.3, -9.0, H-.12), (2.3, -4.4, H+.12), 'piedra', PIEDRA); M.caja((-1.6, -8.3, 9.0), (1.6, -5.1, 9.1), 'madera', OSC)
        M.torno((0, -6.7, 10.95), (0, 0, -1), [(.05, -.15), (.22, 0), (.30, .35), (.36, .62), (.50, .85)], 'metal', '#7a6a3c', 14); M.viga((-1.6, -6.7, 11.05), (1.6, -6.7, 11.05), .16, .16, 'madera', OSC)
        cuatro_aguas(g, M, t, H+.1, 7.2, .30, .10, 'pizarra', None, 0, nieve, 'metal', 'griso'); z = H+7.2; M.cil((0, -6.7, z), (0, -6.7, z+1.5), .035, 'metal', 'negro', n=6); M.viga((-.35, -6.7, z+1.05), (.35, -6.7, z+1.05), .05, .05, 'metal', 'negro'); M.torno((0, -6.7, z+.1), (0, 0, 1), [(0, 0), (.16, .14), (.16, .22), (0, .36)], 'metal', '#c9a53a', 10)
        for k in 'SEO': a, u = LADO[k](t); n = V((u[1], -u[0], 0)); c = V((*a, 0))+V((*u, 0))*2.1+Z*8.0+n*.03; M.torno(c-n*.03, n, [(.72, 0), (.72, .06), (.64, .07)], 'metal', 'blanco', 20); M.lv < 2 and [M.viga(c+n*.06, c+n*.06+d, .05, .02, 'metal', 'negro', n) for d in (Z*.52, V((*u, 0))*.34)]
        nieve and (nieve_suelo(g, b, 1., .34), nieve_suelo(g, t, 1., .34))
    return f
pon('Iglesia_Montana', iglesia(0), 'Iglesia de montaña', 'casa', [AL, AT], 20.7); pon('Iglesia_Montana_Nevada', iglesia(1), 'Iglesia de montaña nevada', 'casa', [AL, BO], 20.7)

# ================= MESETA Y SUR =================
def molino(g):
    """molino de viento manchego: torre encalada, caperuza de madera y cuatro aspas de lona"""
    M = g.pieza('Edificio'); W = g.pieza('Ventanas'); M.torno((0, 0, -.3), (0, 0, 1), [(3.42, 0), (3.40, 1.1)], 'revoco', '#5f7fa8', 26, tapas=False); M.torno((0, 0, .8), (0, 0, 1), [(3.40, 0), (3.36, 0)], 'revoco', '#5f7fa8', 26, tapas=False) if 0 else None; M.torno((0, 0, .8), (0, 0, 1), [(3.37, 0), (3.05, 6.9)], 'revoco', '#fbf9f3', 26, tapas=False); z = 7.7; M.torno((0, 0, z-.12), (0, 0, 1), [(3.05, 0), (3.22, .06), (3.22, .22), (3.0, .24)], 'madera', OSC, 26, tapas=False)
    M.torno((0, 0, z+.08), (0, 0, 1), [(3.38, 0), (2.5, 1.0), (1.35, 2.15), (.25, 3.0), (0, 3.1)], 'pizarra', '#9b958c', 26, tapas=False); M.torno((0, 0, z+.08), (0, 0, -1), [(3.38, 0), (2.9, .001)], 'madera', OSC, 26, tapas=False)
    for a in range(12):                                            # ventanucos bajo la caperuza
        t = 2*pi*(a+.5)/12; n = V((cos(t), sin(t), 0)); u = V((-n.y, n.x, 0)); q = n*3.12+Z*6.9; M.lv < 2 and M.piel([[q-u*.2-n*.12-Z*.22, q+u*.2-n*.12-Z*.22, q+u*.2+n*.0-Z*.22, q-u*.2+n*.0-Z*.22], [q-u*.2-n*.12+Z*.22, q+u*.2-n*.12+Z*.22, q+u*.2+Z*.22, q-u*.2+Z*.22]], 'madera', '#2a221b')
    hoja(M, (-.6, -3.42), (1, 0), 0, 1.2, -.05, 2.1, 0, .12, 'madera', '#3f618f', '#3f618f', False); [M.viga((x, -3.40, -.05), (x, -3.40, 2.2), .16, .2, 'piedra', PIEDRA) for x in (-.68, .68)]; M.viga((-.8, -3.40, 2.2), (.8, -3.40, 2.2), .2, .18, 'piedra', PIEDRA)
    for zz, x in ((4.0, 0), (4.0, 1)): t = -pi/2+x*2.2; n = V((cos(t), sin(t), 0)); u = V((-n.y, n.x, 0)); q = n*3.24+Z*zz; W.piel([[q-u*.28-n*.15-Z*.35, q+u*.28-n*.15-Z*.35, q+u*.28-Z*.35, q-u*.28-Z*.35], [q-u*.28-n*.15+Z*.35, q+u*.28-n*.15+Z*.35, q+u*.28+Z*.35, q-u*.28+Z*.35]], 'M_Ventana'); M.lv < 2 and [M.viga(q+a+n*.0, q+b+n*.0, .08, .08, 'madera', '#3f618f', n) for a, b in ((-u*.32-Z*.38, u*.32-Z*.38), (-u*.32+Z*.38, u*.32+Z*.38), (-u*.32-Z*.38, -u*.32+Z*.38), (u*.32-Z*.38, u*.32+Z*.38), (-Z*.38, Z*.38))]
    M.tubo([(0, 3.0, z+.6), (.3, 7.2, .4)], .14, 'cor_seca', n=8); M.cil((.3, 7.0, -.3), (.3, 7.0, .8), .12, 'piedra', PIEDRA, n=8)          # palo de gobierno
    zc = z+1.05; yc = -4.35; M.cil((0, -1.5, zc), (0, yc+.1, zc), .28, 'madera', OSC, n=10); A = g.pieza('Aspas', (0, yc, zc)); A.cil((0, yc+.12, zc), (0, yc-.35, zc), .30, 'madera', OSC, n=10)
    for k in range(4):
        t = pi/4+k*pi/2; d = V((cos(t), 0, sin(t))); s = V((-sin(t), 0, cos(t))); c = V((0, yc-.12, zc)); y = V((0, 1, 0)); A.viga(c-d*0, c+d*7.6, .20, .16, 'madera', '#6b4d33', y); r0, r1 = 1.5, 7.5; w = 1.0
        for sg in (-1, 1): A.viga(c+d*r0+s*sg*w, c+d*r1+s*sg*w, .06, .05, 'madera', '#7d5d40', y); A.lv == 0 and A.viga(c+d*r0+s*sg*w/2, c+d*r1+s*sg*w/2, .04, .04, 'madera', '#7d5d40', y)
        for i in range((17, 7, 3)[A.lv]): q = c+d*(r0+(r1-r0)*i/(16, 6, 2)[A.lv]); A.viga(q-s*w, q+s*w, .05, .05, 'madera', '#7d5d40', y)
        q = [c+d*r0+s*.05-y*.05, c+d*r1+s*.05-y*.05, c+d*r1+s*w-y*.05, c+d*r0+s*w-y*.05]; n = (q[1]-q[0]).cross(q[2]-q[1]); q = q if n.y < 0 else q[::-1]; A.cara(q, 'revoco', '#e9e2cf'); A.cara([p+y*.012 for p in q[::-1]], 'revoco', '#e9e2cf')
    g.gira('Aspas', 'Aspas_girar', 'y', [(i*3., i*90) for i in range(5)])
pon('Molino_Manchego', molino, 'Molino de viento manchego', 'casa', [ME], 14.2, 'La pieza Aspas gira con la animación Aspas_girar (12 s por vuelta).', animaciones={'Aspas_girar': 12.0})
def casa_mancha(g):
    """casa de labor encalada, con zocalo anil, porton y corral"""
    b = (-6.5, 6.5, -3.2, 3.2); AN = '#5f7fa8'; hs = [(1.6, 2.5, 1.1, 2.2), (5.9, 7.1, -.05, 2.3, 'p'), (10.4, 11.3, 1.1, 2.2)]; M, W = casa(g, b, -.3, 3.5, .5, 'revoco', '#fbf9f3', {'S': hs, 'E': [(2.8, 3.6, 1.2, 2.2)], 'N': [(3., 3.8, 1.2, 2.1), (9., 9.8, 1.2, 2.1)]}, OSC, '#4a6fa0')
    zoc = lambda a, q, h=(): M.muro(a, q, -.3, .75, .025, 'revoco', AN, h, puntas=False); zoc((-6.525, -3.225), (6.525, -3.225), [(5.85, 7.2, -.3, .75)]); zoc((6.525, -3.225), (6.525, 3.225)); zoc((6.525, 3.225), (-6.525, 3.225)); zoc((-6.525, 3.225), (-6.525, -3.225))
    if M.lv < 2:                                                   # rejas
        for u in (1.6, 10.4): x = -6.5+u; [M.cil((x+.08+i*.185, -3.26, 1.06), (x+.08+i*.185, -3.26, 2.24), .012, 'metal', 'negro', n=5) for i in range(5)]; [M.viga((x-.04, -3.26, z), (x+.94, -3.26, z), .03, .03, 'metal', 'negro') for z in (1.2, 1.65, 2.1)]
    with M.en(giro=90): B = (-3.2, 3.2, -6.5, 6.5); pinon(M, B, 3.5, 1.25, .5, 'revoco', '#fbf9f3'); cubierta(g, M, B, 3.5, 1.25, .35, .15, .10, 'teja', None, False, 'teja', None)
    chimenea(g, M, -3.6, .9, 4., 5.6, .9, .6, 'revoco', '#fbf9f3'); C = (6.5, 14., -3.2, 3.2)          # corral
    M.muro((6.5, -3.2), (14, -3.2), -.3, 2.3, .35, 'revoco', '#f3efe4', [(2.2, 5.0, -.05, 2.05)] if 0 else [(2.2, 5.0, -.05, 2.3)], puntas=False); M.muro((14, -3.2), (14, 3.2), -.3, 2.1, .35, 'revoco', '#f3efe4'); M.muro((14, 3.2), (6.5, 3.2), -.3, 2.1, .35, 'revoco', '#f3efe4'); hoja(M, (6.5, -3.2), (1, 0), 2.2, 3.59, -.05, 2.25, .1, .07, 'madera', '#4a6fa0', '#4a6fa0'); hoja(M, (6.5, -3.2), (1, 0), 3.61, 5., -.05, 2.25, .1, .07, 'madera', '#4a6fa0', '#4a6fa0')
    for u0, u1 in ((6.5, 8.7), (11.5, 14.05)): losa(M, [(u0, -3.45, 2.3), (u1, -3.45, 2.3), (u1, -2.62, 2.3), (u0, -2.62, 2.3)], .09, 'teja', None, (0, 1, 2, 3), 'teja', None)
pon('Casa_Manchega', casa_mancha, 'Casa de labor manchega', 'casa', [ME, MD], 5.9)
def ruina(g):
    """cortijo abandonado, sin tejado, con los muros comidos"""
    M = g.pieza('Edificio'); M.ang = 40; r = np.random.default_rng(8)
    def pared(a, b, h, sem, hu=()):                                # el borde de arriba, roto
        a, b = V((*a, 0)), V((*b, 0)); d = b-a; L = d.length; d.normalize(); n = V((d.y, -d.x, 0)); q = np.random.default_rng(sem); k = (16, 8, 4)[M.lv]; u = np.linspace(0, L, k+1); hh = np.interp(u, np.linspace(0, L, 17), h*(.72+.28*np.sin(np.linspace(0, 9, 17)+sem)*.8+q.uniform(-.12, .12, 17))); hh = np.maximum(hh, .5); hh[0] = max(hh[0], h*.8); hh[-1] = max(hh[-1], h*.8); e = .55
        for h_ in hu: hh = np.where((u > h_[0]-L/k*1.01) & (u < h_[1]+L/k*1.01), np.maximum(hh, h_[3]+.22), hh)        # sobre cada hueco aguanta el dintel
        P = lambda x, z, s: a+d*x+Z*z-n*s
        F = [(0, -.3)]+[(L, -.3)]+[(float(x), float(z)) for x, z in zip(u[::-1], hh[::-1])]; hs = [[(h_[0], h_[2]), (h_[1], h_[2]), (h_[1], h_[3]), (h_[0], h_[3])] for h_ in hu]
        for c0, c1, s in (('revoco', '#d9c7a4', 0), ('s_tierra', '#e8d6b8', e)): f = [P(x, z, s) for x, z in F]; g_ = [[P(x, z, s) for x, z in w] for w in hs]; M.poli(f if s == 0 else f[::-1], c0, c1, g_)
        M.n += 1
        for i in range(1, len(F)): (x0, z0), (x1, z1) = F[i], F[(i+1) % len(F)]; M.cara([P(x0, z0, 0), P(x0, z0, e), P(x1, z1, e), P(x1, z1, 0)], *(('revoco', '#d9c7a4') if x0 == x1 else ('s_tierra', '#d8c6a8')), nuevo=False)
        for w in hs:
            for i in range(4): (x0, z0), (x1, z1) = w[i], w[(i+1) % 4]; M.cara([P(x0, z0, 0), P(x1, z1, 0), P(x1, z1, e), P(x0, z0, e)], 's_tierra', '#c9b696', nuevo=False)
    pared((-6, -3), (6, -3), 3.6, 1, [(1.8, 2.8, 1.1, 2.2), (5.4, 6.7, -.1, 2.3), (9.2, 10.2, 1.1, 2.2)]); pared((6, -2.45), (6, 2.45), 3.8, 2, [(1.9, 2.9, 1.2, 2.2)]); pared((6, 3), (-6, 3), 3.0, 3, [(3.6, 4.6, 1.1, 2.0)]); pared((-6, 2.45), (-6, -2.45), 4.4, 5); pared((1.2, -2.45), (1.2, 2.45), 2.6, 6); q = 7
    for i in range((46, 18, 6)[M.lv]): x, y, s = r.uniform(-5.2, 5.2), r.uniform(-4.2, 2.3), r.uniform(.12, .38); y = y if y > -2.4 or y < -3.2 else -2.1; a = r.uniform(0, 3); c, n_ = cos(a)*s, sin(a)*s; M.piel([[(x+c, y+n_, -.1), (x-n_, y+c, -.1), (x-c, y-n_, -.1), (x+n_, y-c, -.1)], [(x+c*.7, y+n_*.7, s*.8), (x-n_*.7, y+c*.7, s*.9), (x-c*.7, y-n_*.7, s*.8), (x+n_*.7, y-c*.7, s*.7)]], 's_arenisca', '#d8c6a8')
    for a, b in (((-5.4, -2.6, 3.0), (-2.6, 2.2, .2)), ((-3.8, 2.6, 2.7), (-1.4, -1.8, .15)), ((3.0, 2.6, 2.6), (4.2, -1.6, .12))): M.tubo([a, b], .10, 'cor_seca', n=7)
pon('Cortijo_Ruinas', ruina, 'Cortijo en ruinas', 'casa', [DE, MD, ME], 4.4)
def cortijo(g):
    """cortijo de Almeria: volumenes encalados de cubierta plana"""
    c = '#f7f3e8'; M = None
    for b, h, hu in (((-6, 2, -3, 3), 3.4, {'S': [(1.4, 2.1, 1.3, 2.1), (3.6, 4.7, -.05, 2.2, 'p'), (6.1, 6.8, 1.3, 2.1)], 'N': [(3., 3.6, 1.5, 2.1)], 'O': [(2.6, 3.2, 1.5, 2.1)]}), ((2, 6.6, -2.2, 3), 2.7, {'S': [(1.6, 2.8, -.05, 2.1, 'g')], 'E': [(2.2, 2.8, 1.4, 1.9)]}), ((-6, -2, 3, 6.4), 2.4, {'O': [(1.4, 1.9, 1.3, 1.8)]})):
        M, W = casa(g, b, -.3, h+.35, .5, 'revoco', c, hu, '#3f618f', '#4f7a63'); M.cara([(b[0]+.5, b[2]+.5, h), (b[1]-.5, b[2]+.5, h), (b[1]-.5, b[3]-.5, h), (b[0]+.5, b[3]-.5, h)], 's_arcilla', '#d8c9b0'); M.lv < 2 and [M.cil((x, b[2]+.1, h-.05), (x, b[2]-.35, h-.09), .05, 'teja', n=6) for x in (b[0]+.9, b[1]-.9) if b[2] < 0]
    chimenea(g, M, -4.6, 1.4, 3.4, 4.9, .7, .5, 'revoco', c); H = M; H.torno((8.6, .5, -.2), (0, 0, 1), [(1.35, 0), (1.3, 1.0), (1.15, 1.6), (.8, 2.1), (.35, 2.4), (0, 2.45)], 'revoco', c, 16, tapas=False); H.caja((8.2, -1.05, -.05), (9.0, -.6, .9), 'ladrillo', None); H.caja((8.38, -1.07, .15), (8.82, -1.0, .7), 'madera', '#1d1712')      # horno
    [M.viga((x, -3, 2.6), (x, -5.4, 2.45), .10, .12, 'cor_seca') for x in np.linspace(-5.6, 1.6, 7)] if M.lv < 2 else None; [M.viga((x, -5.3, -.2), (x, -5.3, 2.42), .16, .16, 'madera', MAD) for x in (-5.6, -2., 1.6)]; M.viga((-5.8, -5.3, 2.36), (1.8, -5.3, 2.36), .14, .14, 'madera', MAD); losa(M, [(-5.9, -5.7, 2.52), (1.9, -5.7, 2.52), (1.9, -3.0, 2.70), (-5.9, -3.0, 2.70)], .10, 'paja', '#b9b2a0', (0, 1, 3), 'paja', '#b9b2a0')
pon('Cortijo', cortijo, 'Cortijo de Almería', 'casa', [DE, MD], 5.3)
def ermita(g):
    b = (-3.2, 3.2, -4.5, 5.5); h = 4.4; c = '#fbf9f3'; M, W = casa(g, b, -.3, h, .6, 'revoco', c, {'S': [(2.4, 4.0, -.05, 2.7, 'g')], 'E': [(3.6, 4.2, 2.3, 3.3), (6.8, 7.4, 2.3, 3.3)], 'O': [(2.6, 3.2, 2.3, 3.3), (5.8, 6.4, 2.3, 3.3)]}, OSC, '#5a3f2a', ('piedra', '#d9b98a')); esquinas(M, b, -.1, h, 'piedra', '#d9b98a'); cubierta(g, M, (b[0], b[1], b[2]+.6, b[3]), h, 1.7, .3, .12, .10, 'teja', None, False, 'teja', None); T = [(-3.2, h), (3.2, h), (3.2, h+.35), (.95, h+1.75), (.95, h+3.6), (0, h+4.3), (-.95, h+3.6), (-.95, h+1.75), (-3.2, h+.35)]
    arco = [(-.42, h+1.95), (.42, h+1.95), (.42, h+2.95)]+[(.42*cos(t), h+2.95+.42*sin(t)) for t in np.linspace(0, pi, 7)[1:-1]]+[(-.42, h+2.95)]; M.prisma(T, 'y', -4.5, -3.9, 'revoco', c, [arco]); M.torno((0, -4.2, h+3.15), (0, 0, -1), [(.03, -.12), (.12, 0), (.17, .25), (.20, .42), (.29, .62)], 'metal', '#7a6a3c', 12); M.viga((-.42, -4.2, h+3.2), (.42, -4.2, h+3.2), .08, .08, 'madera', OSC); M.prisma([(-3.2, h), (3.2, h), (0, h+1.7)], 'y', 4.9, 5.5, 'revoco', c); M.torno((0, -4.52, 3.6), (0, 1, 0), [(.42, 0), (.42, .1)], 'M_Ventana', n=14); [M.cil((0, -4.2, h+4.25), (0, -4.2, h+5.1), .03, 'metal', 'negro', n=6), M.viga((-.22, -4.2, h+4.8), (.22, -4.2, h+4.8), .04, .04, 'metal', 'negro')]
pon('Ermita', ermita, 'Ermita con espadaña', 'casa', [ME, MD, DE], 9.5)
def pozo(g): M = g.pieza('Pozo'); n = M.lados(18); [M.torno((0, 0, -.2), (0, 0, 1), [(1.05, 0), (1.05, 1.0), (1.10, 1.02), (1.10, 1.15), (.74, 1.15), (.74, .2)], 'piedra', PIEDRA, 18, tapas=False)]; M.poli([(.75*cos(a), .75*sin(a), .05) for a in np.linspace(0, 2*pi, n, endpoint=False)], 'M_Agua'); [M.caja((x-.17, -.17, .9), (x+.17, .17, 2.6), 'piedra', PIEDRA) for x in (-.93, .93)]; M.viga((-1.25, 0, 2.7), (1.25, 0, 2.7), .24, .22, 'madera', OSC); M.torno((0, -.05, 2.3), (0, 1, 0), [(.16, 0), (.12, .03), (.12, .07), (.16, .10)], 'metal', 'oxido' if 'oxido' in COL else '#6b4a35', 12); M.lv < 2 and [M.cil((.13, 0, 2.3), (.13, 0, 1.55), .012, 'madera', '#cdb98a', n=5), M.cil((0, 0, 2.6), (0, 0, 2.3), .015, 'metal', 'negro', n=5), M.torno((.13, 0, 1.2), (0, 0, 1), [(.11, 0), (.15, .3)], 'metal', 'galva', 10)]
pon('Pozo', pozo, 'Pozo de piedra', 'campo', [ME, MD, DE], 2.8)
def aljibe(g):
    """deposito de agua de lluvia con boveda, tipico del campo de Nijar"""
    M = g.pieza('Edificio'); w, L = 2.1, 4.4; n = (12, 8, 5)[M.lv]; A = [(-w, -.3), (w, -.3), (w, .9)]+[(w*cos(t), .9+1.25*sin(t)) for t in np.linspace(0, pi, n+1)[1:-1]]+[(-w, .9)]; M.prisma(A, 'y', -L, L, 'revoco', '#efe8d8'); M.caja((-.75, -L-.9, -.3), (.75, -L+.1, 1.75), 'revoco', '#efe8d8'); hoja(M, (-.75, -L-.9), (1, 0), .3, 1.2, .35, 1.3, -.03, .05, 'madera', '#4a3a2a', '#4a3a2a', False); M.caja((-2.0, -L-2.1, -.2), (-.9, -L-.3, .55), 'piedra', PIEDRA, caras='xXyYZ'); M.cara([(-1.85, -L-1.95, .56), (-1.05, -L-1.95, .56), (-1.05, -L-.45, .56), (-1.85, -L-.45, .56)], 'M_Agua')
pon('Aljibe', aljibe, 'Aljibe', 'campo', [DE, MD], 2.2)
def bombo(g): M = g.pieza('Edificio'); M.torno((0, 0, -.3), (0, 0, 1), [(3.1, 0), (3.0, 1.9), (2.7, 2.0), (2.3, 2.9), (1.5, 3.7), (.6, 4.15), (0, 4.25)], 'piedra', '#e6d3b0', 22, tapas=False); M.caja((-.75, -3.35, -.3), (-.45, -2.6, 1.9), 'piedra', PIEDRA); M.caja((.45, -3.35, -.3), (.75, -2.6, 1.9), 'piedra', PIEDRA); M.caja((-.8, -3.4, 1.9), (.8, -2.5, 2.2), 'piedra', PIEDRA); hoja(M, (-.45, -3.25), (1, 0), 0, .9, -.05, 1.9, 0, .06, 'madera', OSC, OSC, False)
pon('Chozo', bombo, 'Chozo de piedra', 'casa', [ME], 3.95, 'Refugio de pastores y viñadores; en Tomelloso se llama bombo.')
def paca(g): M = g.pieza('Paca'); M.torno((-.62, 0, .72), (1, 0, 0), [(.70, 0), (.75, .06), (.75, 1.18), (.70, 1.24)], 'paja', '#dcd6c2', 22)
pon('Paca_Redonda', paca, 'Paca redonda', 'campo', [ME, AT, AL], 1.47); pon('Pacas_Apiladas', lambda g: [g.pieza('Paca').caja((x-1.2+dx, y*.92+.01, z*.72), (x+1.2+dx, y*.92+.90, z*.72+.71), 'paja', '#dcd6c2', bis=.03 if g.lv == 0 else 0) for z in range(4) for y in range(6-z % 2*0) for x, dx in ((-1.22, .02*((y*7+z*3) % 5-2)), (1.22, .02*((y*5+z*2) % 5-2)))] and None, 'Montón de pacas', 'campo', [ME], 2.9)

# ================= SIBERIA =================
def isba(nieve):
    def f(g):
        """isba: casa de troncos con ventanas talladas de colores"""
        b = (-3.6, 3.6, -4.6, 4.6); c = '#bdad98'; AZ = '#3f7fa0'; h = 3.3; M = g.pieza('Edificio'); M.caja((-3.65, -4.65, -.3), (3.65, 4.65, .45), 'piedra', PIEDRA, caras='xXyYZ'); S = [(u, u+.85, 1.35, 2.6) for u in (.95, 3.175, 5.4)]; E_ = [(u, u+.85, 1.35, 2.6) for u in (1.4, 4.2)]; M, W = casa(g, b, .45, h, .25, 'tronco_pared', c, {'S': S, 'E': E_, 'O': [(5.6, 6.45, 1.35, 2.6)]}, 'blanco', '#3f5f4a')
        al = 2.7; pinon(M, b, h, al, .2, 'madera', '#8a6a4a', [[(-.4, h+.6), (.4, h+.6), (.4, h+1.5), (-.4, h+1.5)]]); ventana(M, W, (-3.6, -4.6), (1, 0), 3.2, 4.0, h+.6, h+1.5, .2, 'blanco', 2, 2, .10, None)
        for k, hs in (('S', S), ('E', E_), ('O', [(5.6, 6.45, 1.35, 2.6)])):   # guarniciones talladas
            if M.lv == 2: break
            a, u = LADO[k](b); n = V((u[1], -u[0], 0)); o = V((*a, 0)); u = V((*u, 0)); q = lambda x, z, e=.05: o+u*x+Z*z+n*e
            for x0, x1, z0, z1 in hs:
                for p0, p1, w in ((q(x0-.09, z0-.1), q(x0-.09, z1), .18), (q(x1+.09, z0-.1), q(x1+.09, z1), .18), (q(x0-.24, z0-.12), q(x1+.24, z0-.12), .14)): M.viga(p0, p1, w, .06, 'madera', 'blanco', n)
                m = (x0+x1)/2; F = [q(x0-.26, z1, .08), q(x1+.26, z1, .08), q(x1+.26, z1+.16, .08), q(m+.22, z1+.26, .08), q(m, z1+.50, .08), q(m-.22, z1+.26, .08), q(x0-.26, z1+.16, .08)]; M.piel([[p-n*.07 for p in F], F], 'madera', AZ)
                if M.lv == 0: [M.viga(q(x, z1+.05, .10), q(x, z1+.14, .10), .05, .03, 'madera', 'blanco', n) for x in np.linspace(x0-.15, x1+.15, 7)]
                w = .36
                for s, x in ((-1, x0-.20-w), (1, x1+.20)): P = [q(x, z0-.02, .02), q(x+w, z0-.02, .02), q(x+w, z0-.02, .06), q(x, z0-.02, .06)]; M.piel([P, [p+Z*(z1-z0) for p in P]], 'madera', AZ)
        for i in range(11 if M.lv == 0 else 0):                    # cabezas de los troncos
            z = .45+.125+i*.25; [M.torno((s*3.52, t*4.6, z), (0, t, 0), [(.115, 0), (.115, .26)], 'madera', '#b08e66', 7) for s in (-1, 1) for t in (-1, 1)] if i % 2 else [M.torno((s*3.6, t*4.52, z), (s, 0, 0), [(.115, 0), (.115, .26)], 'madera', '#b08e66', 7) for s in (-1, 1) for t in (-1, 1)]
        cubierta(g, M, b, h, al, .55, .60, .09, 'chapa', '#7d8f86', nieve, 'madera', 'blanco')
        k = al/3.6
        for s in (-1, 1):                                          # tabla calada del alero delantero
            a, t = V((s*4.15, -5.22, h-.55*k-.02)), V((0, -5.22, h+al-.02)); M.viga(a, t, .05, .26, 'madera', 'blanco', (0, 0, 1)); n = 16 if M.lv == 0 else 0
            for i in range(n): p = a+(t-a)*((i+.5)/n); M.cara([p+V((-.12, -.03, -.10)), p+V((0, -.03, -.27)), p+V((.12, -.03, -.10))], 'madera', AZ); M.cara([p+V((.12, -.02, -.10)), p+V((0, -.02, -.27)), p+V((-.12, -.02, -.10))], 'madera', AZ)
        B = (-6.3, -3.6, 1.2, 4.2); casa(g, B, -.2, 2.6, .12, 'madera', '#8a6a4a', {'S': [(.9, 1.9, .3, 2.2, 'p')]}, 'blanco', '#3f5f4a'); f_ = [(-6.75, 4.5, 2.38), (-6.75, .9, 2.38), (-3.55, .9, 3.15), (-3.55, 4.5, 3.15)]; losa(M, f_, .08, 'chapa', '#7d8f86', (0, 1, 3), 'madera', 'blanco'); nieve and manto(g.pieza('Nieve'), f_, .08, .30, (0, 1, 3)); [M.caja((-5.5, .3+i*.3, -.1), (-4.3, .6+i*.3, .13+i*.14), 'madera', MAD) for i in range(3)]; M.prisma([(1.32, 2.55), (4.08, 2.55), (4.08, 3.1), (1.32, 3.1)], 'x', -3.75, -3.6, 'madera', '#8a6a4a')
        chimenea(g, M, .9, 1.2, h+1.6, h+3.4, .6, .6, 'ladrillo', None, nieve); nieve and (nieve_suelo(g, b, 1.0, .42), nieve_suelo(g, B, .8, .3))
    return f
pon('Isba', isba(0), 'Isba siberiana', 'casa', [BO], 7.1); pon('Isba_Nevada', isba(1), 'Isba siberiana nevada', 'casa', [BO], 7.1)
def lenera(nieve):
    def f(g):
        M = g.pieza('Edificio'); M.fino = 1.; [M.viga((x, y, -.3), (x, y, 2.0 if y < 0 else 2.5), .14, .14, 'madera', MAD) for x in (-1.9, 0, 1.9) for y in (-.7, .7)]; tablas(M, (1.95, .76), (-1.95, .76), .1, 2.35, .2, .03, '#7a5f45'); f_ = [(-2.3, -1.15, 1.92), (2.3, -1.15, 1.92), (2.3, 1.1, 2.6), (-2.3, 1.1, 2.6)]; losa(M, f_, .06, 'madera', '#7a5f45', (0, 1, 2, 3)); nieve and manto(g.pieza('Nieve'), f_, .06, .28, (0, 1, 2, 3)); lena(M, -1.8, -.1, -.6, .2, 1.45, 1); lena(M, .1, 1.8, -.6, .2, 1.1, 2)
    return f
pon('Lenera', lenera(0), 'Leñera', 'campo', [BO, AL], 2.7); pon('Lenera_Nevada', lenera(1), 'Leñera nevada', 'campo', [BO, AL], 2.95)
def estacas(g):
    M = g.pieza('Cerca'); [M.viga((.0, y, -.3), (.0, y, 1.1), .10, .10, 'madera', MAD) for y in (.05, 1.5)]; [M.viga((-.05, 0, z), (-.05, 3, z), .035, .08, 'madera', MAD) for z in (.3, .85)]
    if M.lv < 2: tablas(M, (-.07, 3), (-.07, 0), .06, 1.2, .15, .022, '#7fa3bf', .022, .09)
    else: M.caja((-.10, 0, .06), (-.07, 3, 1.15), 'madera', '#7fa3bf')
pon('Cerca_Estacas', estacas, 'Valla de tablas, 3 m', 'cerca', [BO], 1.2, 'Se repite cada 3 m, hacia el fondo.', largo_m=3.0)

# ================= EN TODAS PARTES =================
def aero(g):
    """aerogenerador de 80 m de torre y 82 m de rotor"""
    M = g.pieza('Torre'); H = 80.; k = (8, 4, 2)[M.lv]; M.torno((0, 0, -.3), (0, 0, 1), [(2.05-.85*i/k, (H+.3)*i/k) for i in range(k+1)], 'metal', 'blanco', 26, tapas=False); M.torno((0, 0, -.3), (0, 0, 1), [(3.6, 0), (3.6, .45), (2.4, .6), (2.0, .6)], 'hormigon', None, 24, tapas=False); hoja(M, (-.5, -2.14), (1, 0), 0, 1., .6, 2.8, 0, .12, 'metal', 'griso', 'griso', False); w = 1.9; P = lambda y, a, b, z0: [(a*cos(t)*1.0, y, z0+b*sin(t)) for t in np.linspace(pi/8, 2*pi+pi/8, 8, endpoint=False)]; z = H+1.6
    M.piel([P(-3.6, 1.5, 1.5, z), P(-3.0, 1.9, 1.95, z), P(4.6, 1.8, 1.95, z+.05), P(6.2, 1.3, 1.5, z+.2)], 'metal', 'blanco'); M.cil((0, 5.0, z+1.8), (0, 5.0, z+3.0), .05, 'metal', 'gris', n=5); R = g.pieza('Rotor', (0, -4.6, z)); R.torno((0, -3.62, z), (0, -1, 0), [(1.5, 0), (1.6, .6), (1.45, 1.6), (.9, 2.4), (0, 2.75)], 'metal', 'blanco', 20, tapas=False)
    for j in range(3):
        t = pi/2+j*2*pi/3; d = V((cos(t), 0, sin(t))); s = V((-sin(t), 0, cos(t))); y = V((0, 1, 0)); c = V((0, -4.7, z)); m = (12, 6, 3)[R.lv]; an = []
        for i in range(m+1):
            u = i/m; r = 1.2+39.8*u; cu = (1.9 if u < .02 else 3.3*(1-.80*max(0, u-.12)/.88) if u > .10 else 1.9+1.4*(u-.02)/.08); gr = cu*(.9 if u < .02 else .32-.20*min(1, u*2)); tw = math.radians(16*(1-u)**2+2); e = s*cos(tw)+y*sin(tw); f = y*cos(tw)-s*sin(tw); fl = -y*1.6*u*u; an.append([c+d*r+fl+e*(cu*a)+f*(gr*b_) for a, b_ in ((-.30, 0), (-.18, .42), (.1, .5), (.70, .06), (.70, -.06), (.1, -.42), (-.18, -.4))])
        R.piel(an, 'metal', 'blanco'); R.lv < 2 and R.piel([[p+(p-c-d*(p-c).dot(d))*.004 for p in an[-1]], [p for p in an[-1]]], 'metal', 'blanco') if 0 else None
    g.gira('Rotor', 'Rotor_girar', 'y', [(i*1., i*90) for i in range(5)])
pon('Aerogenerador', aero, 'Aerogenerador', 'energia', [ME, AT, BO], 122., 'La pieza Rotor gira con la animación Rotor_girar (4 s por vuelta). El nivel 2 vale hasta varios kilómetros.', animaciones={'Rotor_girar': 4.0})
BR = ((17.5, 4.2), (21.5, 5.2), (25.5, 3.8))                       # altura y vuelo de cada cruceta
def torre(g):
    """torre de celosia de una linea de alta tension"""
    M = g.pieza('Torre'); M.fino = 1.; H = 30.; an = lambda z: 2.6*(1-z/17.5)+.75 if z < 17.5 else .75*(1-(z-17.5)/12.5*.75); zs = {0: (0, 2.6, 5, 7.3, 9.4, 11.4, 13.2, 14.8, 16.2, 17.5, 18.8, 20.1, 21.5, 22.8, 24.1, 25.5, 27.5, 29.6), 1: (0, 5, 9.4, 13.2, 17.5, 21.5, 25.5, 29.6), 2: (0, 9.4, 17.5, 25.5, 29.6)}[M.lv]; C = ((-1, -1), (1, -1), (1, 1), (-1, 1)); t = 'metal'; c = 'galva'; P = lambda i, z: V((C[i][0]*an(z), C[i][1]*an(z), z)); V_ = lambda a, b, w: M.viga(a, b, w, w*.6 if M.lv else w*.35, t, c)
    for i in range(4):
        M.caja((C[i][0]*3.35-.4, C[i][1]*3.35-.4, -.4), (C[i][0]*3.35+.4, C[i][1]*3.35+.4, .25), 'hormigon'); V_(P(i, 0), P(i, 17.5), .20 if M.lv == 0 else .24); V_(P(i, 17.5), P(i, 29.6), .15 if M.lv == 0 else .2); j = (i+1) % 4
        for a, b in zip(zs, zs[1:]): V_(P(i, a), P(j, b), .09); M.lv < 2 and V_(P(j, a), P(i, b), .09); M.lv == 0 and V_(P(i, b), P(j, b), .08)
    n = 0
    for z, w in BR:
        for s in (-1, 1):
            q = V((s*w, 0, z)); a = an(z); [V_(V((s*a, y*a, z)), q, .11) for y in (-1, 1)]; [V_(V((s*an(z+1.5), y*an(z+1.5), z+1.5)), q, .10) for y in (-1, 1)]; n += 1
            if M.lv == 0:
                for f0 in (.35, .65): A = [V((s*(a+(w-a)*f0), y*a*(1-f0), z)) for y in (-1, 1)]; B = [V((s*(an(z+1.5)+(w-an(z+1.5))*f0), y*an(z+1.5)*(1-f0), z+1.5*(1-f0))) for y in (-1, 1)]; V_(A[0], A[1], .06); [V_(A[i], B[i], .06) for i in (0, 1)]
            M.torno(q, (0, 0, -1), [(.03, 0)]+[(r, .15+i*.16+d) for i in range(9) for r, d in ((.05, 0), (.14, .05), (.05, .10))]+[(.03, 1.75)] if M.lv == 0 else [(.10, 0), (.10, 1.75)], 'metal', '#5d8f86', 8); g.nodo(f'Cable_{n}', (s*w, 0, z-1.8))
    g.nodo('Cable_Guarda', (0, 0, 29.7))
pon('Torre_Electrica', torre, 'Torre de alta tensión', 'linea', TODOS, 29.7, 'Los nodos Cable_1 a Cable_6 y Cable_Guarda dicen dónde se cuelgan los cables.')
def cables(g):
    M = g.pieza('Cables'); L = 100.; n = (16, 8, 3)[M.lv]
    for x, z, f in [(s*w, z-1.8, 2.6) for z, w in BR for s in (-1, 1)]+[(0, 29.7, 1.8)]: M.tubo([(x, L*i/n, z-4*f*(i/n)*(1-i/n)) for i in range(n+1)], .028, 'metal', '#3b3f42', 5)
pon('Cables_Electricos', cables, 'Cables de alta tensión, 100 m', 'linea', TODOS, 29.7, 'De una torre a la siguiente, a 100 m, hacia el fondo.', largo_m=100.0)
def poste(g):
    M = g.pieza('Poste'); M.torno((0, 0, -.5), (0, 0, 1), [(.15, 0), (.10, 8.2), (.02, 8.28)], 'cor_seca', '#a8937c', 9)
    for z in (6.9, 7.4): M.viga((-.85, -.12, z), (.85, -.12, z), .10, .10, 'madera', OSC)
    for z in (6.95, 7.45): [M.torno((x, -.12, z), (0, 0, 1), [(.02, 0), (.02, .08), (.055, .09), (.055, .15), (.03, .17), (.045, .2), (0, .24)] if M.lv == 0 else [(.045, 0), (.045, .2)], 'metal', '#dfe6e2', 8) for x in (-.75, -.35, .35, .75)]
    M.lv < 2 and [M.viga((s*.6, -.10, 6.88), (0, -.10, 6.35), .04, .03, 'metal', 'galva') for s in (-1, 1)]; [g.nodo(f'Hilo_{i+1}', (x, -.12, z+.17)) for i, (x, z) in enumerate((x, z) for z in (6.95, 7.45) for x in (-.75, -.35, .35, .75))]
pon('Poste_Telefono', poste, 'Poste de teléfono', 'linea', TODOS, 7.8, 'Va cada 40 o 50 m junto a la vía. Los nodos Hilo_1 a Hilo_8 dicen dónde van los hilos.')
def palo(g): M = g.pieza('Palo'); [M.cil((0, 0, a), (0, 0, b), .035, 'metal', c, n=8) for a, b, c in ((-.4, .5, 'negro'), (.5, 1.0, 'naranja'), (1.0, 1.5, 'negro'), (1.5, 2.0, 'naranja'), (2.0, 2.4, 'negro'))]
pon('Palo_Nieve', palo, 'Palo para marcar la nieve', 'campo', [AL, BO], 2.4)
# ================= MEDITERRANEO =================
NO = 'nordico'; AZU = '#2f6fa3'
def terrado(M, b, z, c=CAL, h=.75): x0, x1, y0, y1 = b; M.caja((x0, y0, z-.02), (x1, y1, z+.1), 'hormigon', '#d9b89a', caras='Z'); [M.muro(p, q, z, z+h, .25, 'revoco', c) for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))]
def casa_blanca(g):
    """casa encalada de la costa: dos cubos con terrado, escalera por fuera y carpinteria azul"""
    b = (-4.6, 1.4, -4, 4); casa(g, b, -.3, 6.0, .4, 'revoco', CAL, {'S': [(1., 1.9, 1., 2.3, 'k'), (3.6, 4.7, -.05, 2.2, 'p'), (1., 1.9, 3.9, 5.2, 'k'), (3.6, 4.7, 3.2, 5.3, 'p')], 'O': [(3., 3.9, 1., 2.2, 'k'), (5.4, 6.2, 3.9, 5.0, 'k')], 'N': [(2.4, 3.3, 1., 2.2, 'k'), (2.4, 3.3, 3.9, 5.0, 'k')], 'E': [(5.6, 6.5, 3.2, 5.2, 'p')]}, 'blanco', AZU, None, AZU); M = g.pieza('Edificio'); terrado(M, b, 6.0)
    b2 = (1.4, 5.6, -3, 4); casa(g, b2, -.3, 3.05, .4, 'revoco', CAL, {'S': [(1.2, 2.9, .9, 2.2, 'k')], 'E': [(2.6, 3.5, .9, 2.1, 'k')], 'N': [(1.6, 2.5, .9, 2.1)]}, 'blanco', AZU, None, AZU); terrado(M, b2, 3.05)
    M.caja((-1.4, -5.1, 2.98), (.6, -4., 3.1), 'hormigon', CAL); [M.viga((x, -5.05, 3.1), (x, -5.05, 4.0), .03, .03, 'metal', AZU) for x in np.linspace(-1.36, .56, 13 if M.lv == 0 else 4)]; M.viga((-1.4, -5.05, 4.0), (.6, -5.05, 4.0), .05, .05, 'metal', AZU)
    for i in range(10): M.caja((5.6, -2.9+.32*i, -.3), (6.6, -2.9+.32*(i+1), .30*(i+1)), 'revoco', CAL)
    M.caja((5.6, .3, -.3), (6.6, 1.6, 3.1), 'revoco', CAL); M.caja((-3.6, .8, 6.75), (-2.9, 1.5, 7.9), 'revoco', CAL); M.caja((-3.75, .65, 7.9), (-2.75, 1.65, 8.0), 'teja', None)
    [M.viga((x, -6.6, -.1), (x, -6.6, 2.45), .12, .12, 'madera', MAD) for x in (-4.4, -1.6)]; [M.viga((-4.6+.62*i, -6.9, 2.5), (-4.6+.62*i, -4., 2.62), .07, .10, 'madera', MAD) for i in range(6)]; M.viga((-4.7, -6.6, 2.45), (-1.3, -6.6, 2.45), .12, .14, 'madera', MAD)
pon('Casa_Blanca_Costa', casa_blanca, 'Casa blanca de la costa', 'casa', [MD], 8.0, 'La buganvilla queda muy bien en la pared.')
def iglesia_blanca(g):
    """iglesia encalada con cupula azul y espadana"""
    b = (-3.6, 3.6, -7, 6); M, W = casa(g, b, -.3, 5.4, .5, 'revoco', CAL, {'S': [(2.7, 4.5, -.05, 2.9, 'g')], 'E': [(3.4, 4., 2.6, 4.2), (9., 9.6, 2.6, 4.2)], 'O': [(3.4, 4., 2.6, 4.2), (9., 9.6, 2.6, 4.2)]}, 'blanco', AZU); terrado(M, b, 5.4, h=.35); n = (24, 14, 8)[g.lv]
    M.torno((0, 2.2, 5.4), (0, 0, 1), [(2.75, 0), (2.75, 1.5), (2.9, 1.55), (2.9, 1.7), (2.65, 1.72)], 'revoco', CAL, n); k = (8, 5, 3)[g.lv]; M.torno((0, 2.2, 7.1), (0, 0, 1), [(2.65*cos(pi/2*i/k), 2.65*sin(pi/2*i/k)) for i in range(k)]+[(.16, 2.64), (.16, 2.95), (0, 3.0)], 'metal', '#3f86bd', n); [M.viga(*q, .07, .07, 'metal', 'blanco') for q in (((0, 2.2, 10.), (0, 2.2, 10.9)), ((-.28, 2.2, 10.6), (.28, 2.2, 10.6)))]
    M.muro((-1.7, -7.), (1.7, -7.), 5.4, 8.6, .55, 'revoco', CAL, [(.45, 1.35, 6.2, 7.9), (2.05, 2.95, 6.2, 7.9)]); M.prisma([(-1.85, 8.6), (1.85, 8.6), (0, 9.7)], 'y', -7.05, -6.4, 'revoco', CAL); [M.torno((x, -6.72, 7.55), (0, 0, -1), [(.05, -.1), (.16, 0), (.2, .35), (.32, .6), (.3, .62)], 'metal', '#8a6a3c', 12) for x in (-.8, .8)]; [M.viga((x-.45, -6.72, 7.68), (x+.45, -6.72, 7.68), .1, .1, 'madera', OSC) for x in (-.8, .8)]
    M.caja((-1.6, -8.4, -.3), (1.6, -7., .0), 'piedra', PIEDRA); [M.caja((s*3.6-(0 if s > 0 else .7), y, -.3), (s*3.6+(.7 if s > 0 else 0), y+.8, 3.6), 'revoco', CAL) for s in (-1, 1) for y in (-1.6, 3.6)]
pon('Iglesia_Blanca', iglesia_blanca, 'Iglesia blanca de cúpula azul', 'casa', [MD], 10.9)
def masia(g):
    """casa de labranza de piedra, de dos plantas, con galeria de arcos"""
    b = (-6.4, 6.4, -5, 5); T = '#e3cda2'; M, W = casa(g, b, -.3, 6.4, .55, 'piedra', '#e8dcc2', {'S': [(1.4, 2.3, 1., 2.3, 'k'), (5.5, 7.3, -.05, 2.7, 'g'), (10.4, 11.3, 1., 2.3, 'k'), (1.4, 2.3, 3.9, 5.3, 'k'), (6., 6.8, 3.9, 5.4, 'k'), (10.4, 11.3, 3.9, 5.3, 'k')], 'E': [(2., 2.9, 1., 2.2, 'k'), (6.6, 7.5, 3.9, 5.2, 'k')], 'O': [(2., 2.9, 3.9, 5.2, 'k'), (6.6, 7.5, 1., 2.2, 'k')], 'N': [(3., 3.9, 1., 2.2), (8.4, 9.3, 3.9, 5.2)]}, 'marron', '#5d4632', ('hormigon', T), '#4d6a4c'); cubierta(g, M, b, 6.4, 1.9, .5, .4, .12); pinon(M, b, 6.4, 1.9, .55, 'piedra', '#e8dcc2')
    b2 = (6.4, 11.4, -3.4, 4.4); M.muro((6.4, -3.4), (11.4, -3.4), -.3, 3.3, .45, 'piedra', '#e8dcc2', [(.7, 2.2, -.3, 2.5), (2.9, 4.4, -.3, 2.5)]); M.muro((11.4, -3.4), (11.4, 4.4), -.3, 3.3, .45, 'piedra', '#e8dcc2', [(1., 2.6, -.3, 2.5)]); M.muro((11.4, 4.4), (6.4, 4.4), -.3, 3.3, .45, 'piedra', '#e8dcc2'); losa(M, [(6.4, -3.9, 4.5), (11.9, -3.9, 3.1), (11.9, 4.9, 3.1), (6.4, 4.9, 4.5)], .12, 'teja', None, (0, 1, 2)); [M.prisma([(6.4, 3.3), (11.4, 3.3), (6.4, 4.45)], 'y', y, y+.4, 'piedra', '#e8dcc2') for y in (-3.4, 4.0)]; M.cara([(6.4, -3.4, .02), (11.4, -3.4, .02), (11.4, 4.4, .02), (6.4, 4.4, .02)], 's_tierra'); chimenea(g, M, -3.4, 2.6, 7., 9.2, .7, .7, 'piedra', '#e8dcc2')
pon('Masia', masia, 'Casa de labranza mediterránea', 'casa', [MD, ME], 9.5)
def bancal(g, L=6., H=1.5):
    """6 m de bancal: muro de piedra seca que aguanta un trozo llano, para olivos o vinas en ladera"""
    M = g.pieza('Bancal'); M.piel([[(0, y, -.4), (.55, y, -.4), (.55, y, H), (.14, y, H)] for y in (0, L)], 'piedra', PIEDRA); r = np.random.default_rng(4); M.cara([(.55, 0, H-.03), (4.5, 0, H+.02), (4.5, L, H+.02), (.55, L, H-.03)], 's_tierra', eje=(0, 1, 0))
    for i in range(22 if M.lv == 0 else 8 if M.lv == 1 else 0): y = L*(i+.5)/(22 if M.lv == 0 else 8); w = L/(22 if M.lv == 0 else 8)*.46; h = r.uniform(.08, .2); M.piel([[(.10, y-w, H-.02), (.60, y-w, H-.02), (.60, y+w, H-.02), (.10, y+w, H-.02)], [(.14, y-w*.85, H+h), (.56, y-w*.85, H+h), (.56, y+w*.85, H+h*.9), (.14, y+w*.85, H+h*.9)]], 's_granito', PIEDRA)
    [M.cara(q, 's_tierra') for q in ([(.55, 0, -.4), (4.5, 0, -.4), (4.5, 0, H+.02), (.55, 0, H-.03)], [(4.5, L, -.4), (.55, L, -.4), (.55, L, H-.03), (4.5, L, H+.02)], [(4.5, 0, -.4), (4.5, L, -.4), (4.5, L, H+.02), (4.5, 0, H+.02)])]
pon('Bancal', bancal, 'Bancal de piedra seca, 6 m', 'cerca', [MD, AT, AL], 1.7, 'La ladera baja hacia −X. Se repite cada 6 m; varios escalonados hacen las terrazas de viñas y olivos.', largo_m=6.0)

# ================= NORTE DE EUROPA =================
FAL = '#8f2f22'
def rorbu(g):
    """cabana roja de pescadores, sobre pilotes en la orilla"""
    z = 1.3; b = (-2.8, 2.8, -4.2, 4.2); M, W = casa(g, b, z, z+2.7, .2, 'madera', FAL, {'S': [(1.0, 1.9, z+.9, z+2.0), (3.4, 4.4, z, z+2.1, 'p')], 'E': [(1.4, 2.4, z+.9, z+2.0), (5.6, 6.6, z+.9, z+2.0)], 'O': [(1.4, 2.4, z+.9, z+2.0), (5.6, 6.6, z+.9, z+2.0)], 'N': [(2.3, 3.3, z+.9, z+2.0)]}, 'blanco', '#e9e4d8', ('madera', 'blanco')); cubierta(g, M, b, z+2.7, 2.5, .35, .3, .12, 'pizarra', None, False, 'madera', 'blanco'); pinon(M, b, z+2.7, 2.5, .2, 'madera', FAL, [[(-.4, z+3.3), (.4, z+3.3), (.4, z+4.2), (-.4, z+4.2)]]); W.cara([(-.4, -4.1, z+3.3), (.4, -4.1, z+3.3), (.4, -4.1, z+4.2), (-.4, -4.1, z+4.2)], 'M_Ventana'); M.cara([(.4, 4.1, z+3.3), (-.4, 4.1, z+3.3), (-.4, 4.1, z+4.2), (.4, 4.1, z+4.2)], 'madera', FAL)
    M.caja((-3.1, -7.2, z-.2), (3.1, 4.5, z), 'madera', '#9a8f80'); [M.cil((x, y, -2.4), (x, y, z-.2), .14, 'madera', '#6b6055', n=8) for x in (-2.8, 0, 2.8) for y in (-6.9, -3.2, .5, 4.2)]; [M.viga((x, -7.1, z), (x, -7.1, z+.95), .08, .08, 'madera', 'blanco') for x in (-3., -1.5, 0, 1.5, 3.)]; M.viga((-3., -7.1, z+.95), (3., -7.1, z+.95), .08, .08, 'madera', 'blanco'); chimenea(g, M, .9, 1.4, z+3.4, z+5.6, .5, .5, 'ladrillo')
    [M.viga((x, y, z), (x, y, z+2.7), .14, .14, 'madera', 'blanco') for x in (-2.8, 2.8) for y in (-4.2, 4.2)]
pon('Rorbu', rorbu, 'Cabaña roja de pescadores', 'casa', [NO], 6.9, 'Con la fachada hacia el agua; los pilotes bajan 2,4 m.', hunde_m=2.4)
def casa_turba(g):
    """cabana de troncos con hierba en el tejado"""
    b = (-3.4, 3.4, -4, 4); M, W = casa(g, b, .2, 2.6, .28, 'tronco_pared', '#a5876a', {'S': [(1.0, 2.0, 1.0, 1.9), (4., 5., .2, 2.1, 'p')], 'E': [(2.6, 3.6, 1.0, 1.9)], 'O': [(4.4, 5.4, 1.0, 1.9)], 'N': [(2.9, 3.9, 1.0, 1.9)]}, 'blanco', '#4d6a4c', ('madera', OSC)); M.caja((-3.5, -4.1, -.3), (3.5, 4.1, .2), 'piedra', None); pinon(M, b, 2.6, 1.7, .28, 'tronco_pared', '#a5876a'); T = g.pieza('Hierba'); k = 1.7/3.4; vx, vy = .55, .5; T.ang = 60; r = np.random.default_rng(5)
    for s in (-1, 1): f = [(s*(3.4+vx), s*(4+vy), 2.6-vx*k), (s*(3.4+vx), -s*(4+vy), 2.6-vx*k), (0, -s*(4+vy), 4.3), (0, s*(4+vy), 4.3)]; f = f if s < 0 else f; q = [V(p) for p in f]; q = q if (q[1]-q[0]).cross(q[3]-q[0]).z > 0 else q[::-1]; losa(T, q, .26, 's_hierba', '#e6e8c8', (0, 1, 2, 3), 's_tierra', None, 'madera')
    [M.viga((s*(3.4+vx+.02), -4.55, 2.6-vx*k+.14), (s*(3.4+vx+.02), 4.55, 2.6-vx*k+.14), .09, .32, 'madera', OSC) for s in (-1, 1)]; chimenea(g, M, .8, 1.2, 3.6, 5.5, .6, .6, 'piedra'); M.caja((-.2, -5.4, -.2), (2.2, -4., .12), 'piedra', None)
pon('Casa_Turba', casa_turba, 'Cabaña con hierba en el tejado', 'casa', [NO], 5.8)
def iglesia_madera(g):
    """iglesia de tablas oscuras con tejados escalonados, como las medievales de Noruega"""
    M = g.pieza('Edificio'); W = g.pieza('Ventanas'); C = '#4a3524'; R = '#5d4a38'
    def cuerpo(w, l, y0, z0, z1, alto, v=.55): b = (-w, w, y0, y0+l); M.caja((b[0], b[2], z0), (b[1], b[3], z1), 'madera', C, caras='xXyY', eje=Z) ; pinon(M, b, z1, alto, .2, 'madera', C); cubierta(g, M, b, z1, alto, v, v*.8, .10, 'pizarra', '#a08a74', False, 'madera', OSC); return b
    M.caja((-5.2, -6.2, -.3), (5.2, 8.2, .25), 'piedra', None); cuatro_aguas(g, M, (-4.6, 4.6, -5.6, 7.6), 2.3, 1.7, .4, .10, 'pizarra', '#a08a74', 4., False, 'madera', OSC); [M.cil((x, y, .2), (x, y, 2.3), .13, 'madera', C, n=8) for x in (-4.5, 4.5) for y in np.linspace(-5.5, 7.5, 7)]; [M.cil((x, y, .2), (x, y, 2.3), .13, 'madera', C, n=8) for y in (-5.5, 7.5) for x in (-1.6, 1.6)]
    cuerpo(3.2, 9.6, -3.8, .2, 5.4, 2.9); cuerpo(1.9, 7., -2.5, 6.4, 8.4, 2.3, .4); b = (-1.1, 1.1, .0, 2.2); M.caja((b[0], b[2], 8.6), (b[1], b[3], 11.8), 'madera', C, caras='xXyY', eje=Z); cuatro_aguas(g, M, b, 11.8, 4.2, .35, .08, 'pizarra', '#a08a74', 0., False, 'madera', OSC); M.viga((0, 1.1, 15.9), (0, 1.1, 17.1), .06, .06, 'metal', 'negro'); M.viga((-.3, 1.1, 16.7), (.3, 1.1, 16.7), .06, .06, 'metal', 'negro')
    for y, z, s in ((-4.35, 8.4, 1), (6.35, 8.4, 1), (-2.95, 10.75, .8), (4.85, 10.75, .8)): d = -1 if y < 1 else 1; M.tubo([(0, y, z-.1), (0, y+d*.35*s, z+.55*s), (0, y+d*.75*s, z+.85*s), (0, y+d*1.0*s, z+.75*s)], .09*s, 'madera', OSC, 6)
    hoja(M, (-4.6, -5.62), (1, 0), 3.7, 5.5, .25, 2.2, .05, .06, 'madera', R, R, False) if 0 else M.caja((-.8, -3.86, .25), (.8, -3.8, 2.6), 'madera', '#6b4a30'); [W.cara([(s*3.22, y+s*-.25, 3.9), (s*3.22, y+s*.25, 3.9), (s*3.22, y+s*.25, 4.6), (s*3.22, y+s*-.25, 4.6)], 'M_Ventana') for s in (-1, 1) for y in (-1.6, 1, 3.6)]
pon('Iglesia_Madera', iglesia_madera, 'Iglesia medieval de madera', 'casa', [NO], 17.1)
def granero_rojo(g):
    """granero nordico rojo con rampa"""
    b = (-4.6, 4.6, -8, 8); M, W = casa(g, b, .4, 4.6, .25, 'madera', FAL, {'S': [(3.1, 6.1, .4, 3.8, 'g')], 'E': [(2.4, 3.3, 1.5, 2.4), (7.4, 8.4, .4, 2.5, 'p'), (12.4, 13.3, 1.5, 2.4)], 'O': [(3., 3.9, 1.5, 2.4), (12., 12.9, 1.5, 2.4)], 'N': [(4.1, 5.1, 1.5, 2.4)]}, 'blanco', '#e9e4d8', ('madera', 'blanco')); M.caja((-4.7, -8.1, -.4), (4.7, 8.1, .4), 'piedra', None); cubierta(g, M, b, 4.6, 3.6, .4, .4, .12, 'pizarra', None, False, 'madera', 'blanco'); pinon(M, b, 4.6, 3.6, .25, 'madera', FAL); M.piel([[(x, y, z) for y, z in ((-8.1, -.3), (-8.1, .4), (-11.5, .0), (-11.5, -.3))] for x in (-1.9, 1.9)], 's_tierra', None); [M.viga((x, y, .4), (x, y, 4.6), .18, .18, 'madera', 'blanco') for x in (-4.6, 4.6) for y in (-8, 8)]
pon('Granero_Rojo', granero_rojo, 'Granero rojo', 'casa', [NO, BO], 8.3)
def cottage(g):
    """casa escocesa de una planta: encalada, pizarra y una chimenea en cada extremo"""
    b = (-3., 3., -6.2, 6.2); M, W = casa(g, b, -.3, 2.6, .6, 'revoco', CAL, {'E': [(2., 3., .8, 1.9), (5.7, 6.7, -.05, 2.1, 'p'), (9.4, 10.4, .8, 1.9)], 'O': [(3., 3.9, .9, 1.8), (8.5, 9.4, .9, 1.8)], 'S': [], 'N': []}, 'blanco', '#7a2a22'); cubierta(g, M, b, 2.6, 2.5, .15, .02, .10, 'pizarra', None, False, 'revoco', CAL); pinon(M, b, 2.6, 2.5, .6, 'revoco', CAL); [chimenea(g, M, 0, y, 4.2, 6.1, 1.1, .7, 'revoco', CAL) for y in (-5.8, 5.8)]
    for y in (-3.4, 3.8): B = (1.2, 3.1, y-.75, y+.75); M.caja((1.9, y-.7, 2.6), (3.0, y+.7, 3.7), 'revoco', CAL, caras='yYX'); W.cara([(3.02, y-.45, 2.85), (3.02, y+.45, 2.85), (3.02, y+.45, 3.6), (3.02, y-.45, 3.6)], 'M_Ventana'); M.prisma([(y-.75, 3.7), (y+.75, 3.7), (y, 4.35)], 'x', 1.2, 3.0, 'revoco', CAL); [losa(M, q, .06, 'pizarra', None, (0, 1, 3)) for q in ([(.9, y-.95, 3.52), (3.2, y-.95, 3.52), (3.2, y, 4.36), (.9, y, 4.36)], [(3.2, y+.95, 3.52), (.9, y+.95, 3.52), (.9, y, 4.36), (3.2, y, 4.36)])]
pon('Casa_Escocesa', cottage, 'Casa de campo escocesa', 'casa', [NO], 6.4, 'La puerta mira a la derecha (+X).')
def castillo(g):
    """torre senorial en ruinas, con sus murallas rotas"""
    M = g.pieza('Castillo'); W = g.pieza('Ventanas') if 0 else None; r = np.random.default_rng(6); b = (-5, 5, -6, 6); caja_muros(M, *b, -1., 11., 1.4, 'piedra', None, {'S': [(3.9, 5.7, -.1, 2.6), (4.2, 5., 6., 7.4)], 'E': [(3., 3.7, 5.6, 7.), (8., 8.7, 5.6, 7.), (5.5, 6.2, 2., 3.2)], 'N': [(4.4, 5.2, 6., 7.4)], 'O': [(3., 3.7, 5.6, 7.), (8., 8.7, 2., 3.2)]})
    n = (9, 6, 3)[g.lv]
    for k, (p, q) in enumerate((((-5, -6), (5, -6)), ((5, -6), (5, 6)), ((5, 6), (-5, 6)), ((-5, 6), (-5, -6)))):      # coronacion rota
        p, q = V((*p, 0)), V((*q, 0)); d = (q-p).normalized(); L = (q-p).length; no = V((-d.y, d.x, 0)); hs = [max(0, 2.6*(.55+.55*sin(i*1.3+k*2.1)))*(1 if k != 1 else .5) for i in range(n+1)]
        for i in range(n):
            a, c = p+d*(L*i/n), p+d*(L*(i+1)/n); h = (hs[i]+hs[i+1])/2; h > .1 and M.piel([[a, c, c+no*1.4, a+no*1.4], [a+Z*0, c, c+no*1.4, a+no*1.4]] if 0 else [[v+Z*10.98 for v in (a, c, c+no*1.4, a+no*1.4)], [v+Z*(11+z) for v, z in ((a, hs[i]), (c, hs[i+1]), (c+no*1.4, hs[i+1]), (a+no*1.4, hs[i]))]], 'piedra', None)
    for x, y, h in ((5, 6, 14.6), (-5, -6, 13.2)): M.torno((x, y, -1), (0, 0, 1), [(1.9, 0), (1.75, h*.6), (1.75, h), (2.05, h+.2), (2.05, h+1.1), (1.5, h+1.1), (1.5, h+.3)], 'piedra', None, 16)
    for a, q, h0, h1 in (((-5, -6.5), (-16, -9), 3.8, 2.), ((-16, -9), (-17, 6), 2., 3.4), ((5.4, 5.6), (15, 8), 4.2, 1.2), ((-17, 6), (-9, 12), 3.4, .6)): d = (V((*q, 0))-V((*a, 0))).normalized(); no = V((-d.y, d.x, 0))*.5; A, Q = V((*a, 0)), V((*q, 0)); M.piel([[A+no, A-no, A-no+Z*h0, A+no+Z*h0], [Q+no, Q-no, Q-no+Z*h1, Q+no+Z*h1]] if 0 else [[p+no-Z, p-no-Z, p-no+Z*h, p+no+Z*h] for p, h in ((A, h0), (A.lerp(Q, .3), h0*.8), (A.lerp(Q, .45), min(h0, h1)*.6), (A.lerp(Q, .7), (h0+h1)/2), (Q, h1))], 'piedra', None)
    M.cara([(-3.6, -4.6, .05), (3.6, -4.6, .05), (3.6, 4.6, .05), (-3.6, 4.6, .05)], 's_hierba')
pon('Castillo_Ruinas', castillo, 'Torre señorial en ruinas', 'casa', [NO, AT, ME], 14.7)
[MODELOS[n][1]['climas'].append(NO) for n in ('Muro_Piedra', 'Muro_Piedra_Final', 'Cerca_Madera', 'Cabana_Piedra')]
if __name__ == '__main__': lanzar('rural', MODELOS)
