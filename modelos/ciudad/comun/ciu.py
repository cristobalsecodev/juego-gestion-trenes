"""Lo que comparten los modelos de ciudad: guarda en modelos/ciudad y datos/ciudad, y anade letreros y un generador de edificios con fachada.
Se dibuja en metros, con x = derecha, y = fondo y z = altura; el suelo esta en z = 0 y la fachada principal mira a -y (+Z en el juego)."""
import os, sys; AQC = os.path.dirname(os.path.abspath(__file__)); CIU = os.path.abspath(os.path.join(AQC, '..')); sys.path[:0] = [AQC, os.path.join(CIU, '..', 'naturaleza', 'comun')]
import nat, letreros; from obra import *; from nat import *
nat.SALIDA, nat.PREFIJO, nat.NDATOS = CIU, 'modelos/ciudad', os.path.join(RAIZ, 'datos', 'ciudad')
TIRAS['letrero'] = ('Letreros', 0, 2048, 1., 2048, 2048); _ruta = kit.RUTA; kit.RUTA = lambda n: os.path.join(CIU, 'texturas', n+'.jpg') if n.startswith('Letreros') else _ruta(n)
class _C(nat._Modelo):
    def pieza(s, *a, **k): M = super().pieza(*a, **k); M.mezcla = 1; return M
kit.Modelo = _C
CAL, PIEDRA, OSC, MAD = '#f4f1e8', '#d8d0c0', '#5d4632', '#8f6f4e'
def letra(M, p, n, c=None): M._cara([V(q) for q in p], [letreros.uv(n, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))], 'letrero', c, True)
def pared(k, b): a, u = LADO[k](b); u = V((*u, 0)); return V((*a, 0)), u, V((u.y, -u.x, 0))
def rotulo(M, k, b, u0, u1, z0, z1, n, e=.12, c='griso'):
    """letrero de caja pegado a una pared"""
    a, u, q = pared(k, b); P = lambda x, z, o: a+u*x+Z*z+q*o; M.piel([[P(u0, z0, 0), P(u1, z0, 0), P(u1, z0, e), P(u0, z0, e)], [P(u0, z1, 0), P(u1, z1, 0), P(u1, z1, e), P(u0, z1, e)]], 'metal', c); letra(M, [P(u0+.03, z0+.03, e+.006), P(u1-.03, z0+.03, e+.006), P(u1-.03, z1-.03, e+.006), P(u0+.03, z1-.03, e+.006)], n)
def senal(M, x, y, z, n, w=.7, forma='disco', h=None):
    """senal plana que mira a -y, con su dorso"""
    h = h or w; q = {'cuadro': [(0, 0), (1, 0), (1, 1), (0, 1)], 'rombo': [(.5, 0), (1, .5), (.5, 1), (0, .5)], 'tri': [(0, 0), (1, 0), (.54, 1), (.46, 1)], 'inv': [(.46, 0), (.54, 0), (1, 1), (0, 1)], 'oct': [(.293, 0), (.707, 0), (1, .293), (1, .707), (.707, 1), (.293, 1), (0, .707), (0, .293)], 'disco': [(.5+.5*cos(2*pi*(i+.5)/m), .5+.5*sin(2*pi*(i+.5)/m)) for m in (M.lados(20),) for i in range(m)]}[forma]
    p = [V((x+(a-.5)*w, y, z+(b-.5)*h)) for a, b in q]; M._cara(p, [letreros.uv(n, *a) for a in q], 'letrero', None, True); M.cara([v+V((0, .012, 0)) for v in p[::-1]], 'metal', 'grisc'); [M.cara([p[i], p[i-1], p[i-1]+V((0, .012, 0)), p[i]+V((0, .012, 0))], 'metal', 'grisc', nuevo=False) for i in range(len(p))] if M.lv == 0 or forma == 'cuadro' else None

# ================= FACHADAS =================
def lienzo(M, a, u, L, z0, z1, hs, e, t, c):
    """pared con filas de huecos: solo la cara de fuera y los cantos de cada hueco. hs: (u0, u1, z0, z1)"""
    n = V((u.y, -u.x, 0)); P = lambda x, z, k=0: a+u*x+Z*z-n*k; Q = lambda x0, x1, y0, y1: x1-x0 > 1e-3 and y1-y0 > 1e-3 and M.cara([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], t, c, mundo=True, nuevo=False); M.n += 1; zs = sorted({z0, z1, *[z for h in hs for z in h[2:4] if z0 < z < z1]}); banda = None
    for y0, y1 in zip(zs, zs[1:]):
        fila = sorted((h[0], h[1]) for h in hs if h[2] < (y0+y1)/2 < h[3]); x = 0
        if not fila: Q(0, L, y0, y1); continue
        for h0, h1 in fila+[(L, L)]: Q(x, h0, y0, y1); x = h1
    for h in hs:
        M.n += 1; u0, u1, y0, y1 = h[:4]
        for q in ([P(u0, y0), P(u0, y0, e), P(u0, y1, e), P(u0, y1)][::-1], [P(u1, y0), P(u1, y0, e), P(u1, y1, e), P(u1, y1)], [P(u0, y1), P(u1, y1), P(u1, y1, e), P(u0, y1, e)], [P(u0, y0), P(u1, y0), P(u1, y0, e), P(u0, y0, e)][::-1]): M.cara(q[::-1], t, c, nuevo=False)
def vano(M, W, a, u, h, e=.22, marco='blanco', px=2, pz=1, persiana=None, baja=0., puerta=None):
    """cristal con su carpinteria plana, al fondo del hueco. persiana: color; baja: cuanto baja, de 0 a 1"""
    n = V((u.y, -u.x, 0)); u0, u1, z0, z1 = h[:4]; P = lambda x, z, k: a+u*x+Z*z-n*k; R = lambda x0, x1, y0, y1, k, t, c: M.cara([P(x0, y0, k), P(x1, y0, k), P(x1, y1, k), P(x0, y1, k)], t, c)
    if puerta:
        R(u0, u1, z0, z1, e-.02, 'madera', puerta)
        if M.lv == 0: m = max(1, round((u1-u0)/.9)); [R(u0+(u1-u0)*(i+.14)/m, u0+(u1-u0)*(i+.86)/m, z0+(z1-z0)*q0, z0+(z1-z0)*q1, e-.05, 'madera', puerta) for i in range(m) for q0, q1 in ((.08, .42), (.5, .92))]
        return
    zz = z1-(z1-z0)*baja; W.cara([P(u0, z0, e), P(u1, z0, e), P(u1, zz, e), P(u0, zz, e)], 'M_Ventana')
    if baja > .02: R(u0, u1, zz, z1, e-.06, 'chapa', persiana or 'grisc')
    if M.lv == 2: return
    k = e-.035; w = .065; [R(x0, x1, z0, zz, k, 'metal', marco) for x0, x1 in ((u0, u0+w), (u1-w, u1))]; [R(u0+w, u1-w, y0, y1, k, 'metal', marco) for y0, y1 in ((z0, z0+w), (zz-w, zz))]
    if M.lv == 0: [R(u0+(u1-u0)*i/px-.03, u0+(u1-u0)*i/px+.03, z0+w, zz-w, k, 'metal', marco) for i in range(1, px)]; [R(u0+w, u1-w, z0+(z1-z0)*i/pz-.02, z0+(z1-z0)*i/pz+.02, k, 'metal', marco) for i in range(1, pz) if z0+(z1-z0)*i/pz < zz-.1]
def bloque(M, a, u, u0, u1, z0, z1, o0, o1, t, c=None, caras=True):
    """caja pegada a una pared: de u0 a u1, de z0 a z1 y saliendo de o0 a o1"""
    n = V((u.y, -u.x, 0)); P = lambda x, o, z: a+u*x+Z*z+n*o; M.piel([[P(u0, o0, z), P(u1, o0, z), P(u1, o1, z), P(u0, o1, z)] for z in (z0, z1)], t, c)
def reja(M, a, u, u0, u1, z, f, h=1.0, c='negro', paso=.16, lados=True, o0=0.):
    """barandilla de barrotes alrededor de un balcon de fondo f"""
    n = V((u.y, -u.x, 0)); P = lambda x, o, z: a+u*x+Z*z+n*o; T = [P(u0, o0, z), P(u0, f, z), P(u1, f, z), P(u1, o0, z)] if lados else [P(u0, f, z), P(u1, f, z)]
    for p, q in zip(T, T[1:]):
        M.viga(p+Z*h, q+Z*h, .05, .05, 'metal', c); M.lv < 2 and M.viga(p+Z*.08, q+Z*.08, .03, .03, 'metal', c)
        if M.lv == 0: L = (q-p).length; m = max(1, round(L/paso)); d = (q-p)/L; x = d*.011; y = d.cross(Z)*.011; [M.piel([[r-x, r+y, r+x, r-y], [r-x+Z*(h-.08), r+y+Z*(h-.08), r+x+Z*(h-.08), r-y+Z*(h-.08)]], 'metal', c, tapas=False) for i in range(m+1) for r in [p+(q-p)*i/m+Z*.08]]
        elif M.lv == 1: L = (q-p).length; m = max(1, round(L/.8)); [M.viga(p+(q-p)*i/m, p+(q-p)*i/m+Z*h, .03, .03, 'metal', c) for i in range(m+1)]
def balcon(M, a, u, h, f=.7, tipo='reja', c='negro', cl=None, ex=.28):
    """losa y barandilla delante de un hueco. tipo: reja, vidrio, obra"""
    u0, u1, z = h[0]-ex, h[1]+ex, h[2]; bloque(M, a, u, u0, u1, z-.16, z-.01, 0, f, 'hormigon', cl)
    if tipo == 'reja': reja(M, a, u, u0+.03, u1-.03, z, f-.04, 1.0, c)
    elif tipo == 'obra': [bloque(M, a, u, x0, x1, z-.02, z+.95, o0, o1, 'revoco', c) for x0, x1, o0, o1 in ((u0, u1, f-.12, f), (u0, u0+.12, 0, f-.12), (u1-.12, u1, 0, f-.12))]
    else: n = V((u.y, -u.x, 0)); [bloque(M, a, u, x0, x1, z+.02, z+.98, o0, o1, 'metal', c) for x0, x1, o0, o1 in ((u0+.02, u1-.02, f-.04, f-.01), (u0, u0+.03, 0, f), (u1-.03, u1, 0, f))]
def toldo(M, a, u, u0, u1, z, f=1.2, c='verde', caida=.5, falda=.22, listas=None):
    n = V((u.y, -u.x, 0)); P = lambda x, o, z: a+u*x+Z*z+n*o; m = max(1, round((u1-u0)/.4)) if listas and M.lv == 0 else 1
    for i in range(m):
        x0, x1 = u0+(u1-u0)*i/m, u0+(u1-u0)*(i+1)/m; k = c if i % 2 == 0 else listas or c; q = [P(x0, f, z-caida), P(x1, f, z-caida), P(x1, .02, z), P(x0, .02, z)]; r = [P(x0, f, z-caida-falda), P(x1, f, z-caida-falda), P(x1, f, z-caida), P(x0, f, z-caida)]
        for s in (q, r): M.cara(s, 'revoco', k); M.cara([v-n*.012-Z*.012 for v in s[::-1]], 'revoco', k)
def tienda(M, W, a, u, u0, u1, z1, n=None, c='griso', e=.22, zoc=.45, puerta=True, tol=None, L_=None):
    """escaparate con zocalo, puerta de cristal y letrero encima"""
    zl = z1-.62 if n else z1; nn = V((u.y, -u.x, 0)); P = lambda x, z, k: a+u*x+Z*z-nn*k; R = lambda x0, x1, y0, y1, k, t, cc: M.cara([P(x0, y0, k), P(x1, y0, k), P(x1, y1, k), P(x0, y1, k)], t, cc); pu = u1-1.15 if puerta else u1; W.cara([P(u0, zoc, e), P(pu, zoc, e), P(pu, zl, e), P(u0, zl, e)], 'M_Ventana'); R(u0, pu, 0, zoc, e-.05, 'metal', c)
    if puerta: W.cara([P(pu, .05, e+.1), P(u1, .05, e+.1), P(u1, zl, e+.1), P(pu, zl, e+.1)], 'M_Ventana'); M.cara([P(pu, 0, e), P(pu, 0, e+.1), P(pu, zl, e+.1), P(pu, zl, e)][::-1], 'metal', c); R(pu, u1, -.02, .07, e+.09, 'metal', c)
    if M.lv < 2: m = max(1, round((pu-u0)/1.5)); [R(x-.035, x+.035, zoc, zl, e-.03, 'metal', c) for x in [u0+.035+(pu-u0-.07)*i/m for i in range(m+1)]]; R(u0, u1, zl-.07, zl, e-.031, 'metal', c); R(u0, pu, zoc, zoc+.06, e-.031, 'metal', c); puerta and [R(x0, x1, .07, zl-.07, e+.07, 'metal', c) for x0, x1 in ((pu, pu+.09), (u1-.09, u1))]
    if n: r = 508/100*.56; m = (u0+u1)/2; w = min(r, u1-u0)/2; bloque(M, a, u, u0, u1, zl, z1, -.02, .06, 'metal', c); letra(M, [P(m-w, zl+.03, -.07), P(m+w, zl+.03, -.07), P(m+w, z1-.03, -.07), P(m-w, z1-.03, -.07)], n)
    if tol: toldo(M, a, u, u0, u1, zl+.02, 1.3, tol[0], .55, .2, tol[1] if len(tol) > 1 else None)
def cornisa(M, b, z, h=.3, s=.25, t='hormigon', c=None, lados='SENO'): x0, x1, y0, y1 = b; s_ = {k: s if k in lados else 0. for k in 'SENO'}; M.caja((x0-s_['O'], y0-s_['S'], z), (x1+s_['E'], y1+s_['N'], z+h), t, c)
def azotea(M, b, z, c, t='revoco', h=1.0, e=.25, suelo='#b9a08c', cosas=True, sem=1):
    """cubierta plana con peto, casetones, antenas y maquinas"""
    x0, x1, y0, y1 = b; M.cara([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 'ladrillo' if suelo else 'grava', suelo); [M.caja(p, q, t, c, caras='xXyYZ') for p, q in (((x0, y0, z-.02), (x1, y0+e, z+h)), ((x0, y1-e, z-.02), (x1, y1, z+h)), ((x0, y0+e, z-.02), (x0+e, y1-e, z+h)), ((x1-e, y0+e, z-.02), (x1, y1-e, z+h)))]
    if not cosas: return
    r = np.random.default_rng(sem); w, d = min(3.4, (x1-x0)*.4), min(3.2, (y1-y0)*.4); cx, cy = (x0+x1)/2, y1-d/2-1.2; M.caja((cx-w/2, cy-d/2, z), (cx+w/2, cy+d/2, z+2.7), t, c, caras='xXyY'); M.caja((cx-w/2-.12, cy-d/2-.12, z+2.7), (cx+w/2+.12, cy+d/2+.12, z+2.9), 'hormigon', None)
    if M.lv == 2: return
    for i in range(3): x, y = r.uniform(x0+1.2, x1-1.6), r.uniform(y0+1.2, max(y0+1.3, cy-d/2-1.2)); M.caja((x, y, z+.1), (x+.9, y+.45, z+.85), 'metal', 'grisc')
    ax = cx+w*.3; M.cil((ax, cy, z+2.9), (ax, cy, z+5.6), .025, 'metal', 'gris', n=4); [M.viga((ax-.5, cy, z+4.7+i*.3), (ax+.5, cy, z+4.7+i*.3), .02, .02, 'metal', 'gris') for i in range(3)]
def tejado(M, b, z, alto, eje='x', v=.45, e=.12, t='teja', c=None, canto='madera', cc=OSC, pinon=None):
    """dos aguas. eje: hacia donde corre la cumbrera. pinon: (tira, color) de los triangulos"""
    B = b if eje == 'y' else (b[2], b[3], -b[1], -b[0]); x0, x1, y0, y1 = B; m = (x0+x1)/2; k = alto/(m-x0); zb = z-v*k; a, b_ = x0-v, x1+v; c0, c1 = y0-v*.6, y1+v*.6; zt = z+alto
    with M.en(giro=0 if eje == 'y' else 90):
        for f in ([(a, c1, zb), (a, c0, zb), (m, c0, zt), (m, c1, zt)], [(b_, c0, zb), (b_, c1, zb), (m, c1, zt), (m, c0, zt)]): losa(M, f, e, t, c, (0, 1, 3), canto, cc)
        if t == 'teja' and M.lv < 2: M.tubo([(m, c0-.02, zt+e), (m, c1+.02, zt+e)], .11, 'teja', c, 6)
        if pinon: [M.cara(q, *pinon, mundo=True) for q in ([(x0, y0, z), (x1, y0, z), (m, y0, zt)], [(x1, y1, z), (x0, y1, z), (m, y1, zt)])]
def cuatro(M, b, z, alto, v=.5, e=.12, t='teja', c=None, canto='madera', cc=OSC):
    """cuatro aguas, con la cumbrera en el lado largo"""
    lx, ly = b[1]-b[0], b[3]-b[2]; gira = lx > ly; B = b if not gira else (b[2], b[3], -b[1], -b[0]); x0, x1, y0, y1 = B[0]-v, B[1]+v, B[2]-v, B[3]+v; m = (x0+x1)/2; r = (x1-x0)/2; zb = z-v*alto/((B[1]-B[0])/2); zt = z+alto; p, q = (m, min(y0+r, (y0+y1)/2), zt), (m, max(y1-r, (y0+y1)/2), zt); A, B_, C, D = (x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)
    with M.en(giro=90 if gira else 0):
        for f in ([A, B_, p], [B_, C, q, p] if q != p else [B_, C, p], [C, D, q], [D, A, p, q] if q != p else [D, A, p]): losa(M, f, e, t, c, (0,), canto, cc)
        if t == 'teja' and M.lv < 2: [M.tubo([V(i)+Z*e, V(j)+Z*e], .10, 'teja', c, 6) for i, j in ((A, p), (B_, p), (C, q), (D, q), (p, q)) if i != j]
def losa(M, p, e, t, c=None, bordes=(), canto='madera', cc=OSC):
    """faldon de tejado, visto desde arriba en sentido antihorario; bordes: los lados que quedan al aire"""
    p = [V(q) for q in p]; n = geometry.normal(p); u = Z.cross(n); u = u.normalized() if u.length > 1e-3 else V((1, 0, 0)); q = [a+Z*e for a in p]; M.cara(q, t, c, eje=u); M.cara(p[::-1], canto, cc); [M.cara([p[i], p[(i+1) % len(p)], q[(i+1) % len(p)], q[i]], canto, cc) for i in bordes]
def mansarda(M, W, b, z, h=2.9, r=1.0, vanos=None, t='pizarra', c=None, marco='blanco'):
    """piso bajo cubierta de pizarra, con buhardillas"""
    x0, x1, y0, y1 = b; A = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; B = [(x0+r, y0+r), (x1-r, y0+r), (x1-r, y1-r), (x0+r, y1-r)]; [M.cara([(*A[i], z), (*A[(i+1) % 4], z), (*B[(i+1) % 4], z+h), (*B[i], z+h)], t, c) for i in range(4)]; M.piel([[(*p, z+h) for p in B], [((x0+x1)/2+(p[0]-(x0+x1)/2)*.35, (y0+y1)/2+(p[1]-(y0+y1)/2)*.35, z+h+.9) for p in B]], 'metal', 'gris')
    for k, m in (vanos or {}).items():
        a, u, n = pared(k, b); L = b[1]-b[0] if k in 'SN' else b[3]-b[2]
        for i in range(m):
            x = L*(i+.5)/m; w = .62; o = -.35; P = lambda s, d, zz: a+u*(x+s)+n*d+Z*zz; M.piel([[P(-w-.12, o, z+.35), P(w+.12, o, z+.35), P(w+.12, o, z+2.1), P(0, o, z+2.5), P(-w-.12, o, z+2.1)], [P(-w-.12, -r, z+.35), P(w+.12, -r, z+.35), P(w+.12, -r, z+2.1), P(0, -r, z+2.5), P(-w-.12, -r, z+2.1)]], 'metal', marco if M.lv < 2 else 'gris'); vano(M, W, a+n*(o+.03), u, (x-w+.05, x+w-.05, z+.5, z+1.95), 0, marco)
            M.lv < 2 and [(M.cara(q, t, c), M.cara(q[::-1], 'metal', marco)) for q in ([P(-w-.25, o+.1, z+2.06), P(0, o+.1, z+2.6), P(0, -r-.1, z+2.6), P(-w-.25, -r-.1, z+2.06)][::-1], [P(w+.25, o+.1, z+2.06), P(0, o+.1, z+2.6), P(0, -r-.1, z+2.6), P(w+.25, -r-.1, z+2.06)])]
def edificio(g, b, n, hb=3.6, hp=3.0, S=4, N=None, E=0, O=0, w=1.2, h=1.35, alf=1.0, t='revoco', c=CAL, tb=None, cb=None, marco='blanco', tipo=None, bajo=None, persiana=None, recerco=None, imposta=None, e=.2, sem=1, px=2, pz=1, desde=1):
    """cuerpo de un edificio. n: plantas altas. S, N, E, O: huecos por planta en cada lado (0, medianera ciega). tipo(k, planta, hueco): None, 'balcon', 'vidrio', 'obra', 'puerta', 'nada'. bajo: {lado: [(u0, u1, z0, z1, clase, ...)]}"""
    M, W = g.pieza('Edificio'), g.pieza('Ventanas'); r = np.random.default_rng(sem); N = S if N is None else N; H = hb+n*hp; bajo = bajo or {}
    for k, m in (('S', S), ('N', N), ('E', E), ('O', O)):
        a, u, nn = pared(k, b); L = b[1]-b[0] if k in 'SN' else b[3]-b[2]; hs = []; T = {}
        for p in range(desde-1, n):
            for i in range(m):
                q = tipo(k, p, i) if tipo else None; r1, r2 = r.random(), r.random()
                if q == 'nada': continue
                x = L*(i+.5)/m; z = hb+p*hp; hh = (x-w/2, x+w/2, z+.12, z+alf+h) if q else (x-w/2, x+w/2, z+alf, z+alf+h); hs.append(hh); T[hh] = (q, 0 if r1 > .55 or not persiana else round(.15+.75*r2, 2))
        hb_ = [q[:4] for q in bajo.get(k, ())]
        if M.lv < 2: lienzo(M, a, u, L, hb, H, hs, e, t, c); lienzo(M, a, u, L, -.5, hb, hb_, e, tb or t, cb if tb or cb else c); d = 0
        else: M.cara([a+Z*hb, a+u*L+Z*hb, a+u*L+Z*H, a+Z*H], t, c, mundo=True); M.cara([a-Z*.5, a+u*L-Z*.5, a+u*L+Z*hb, a+Z*hb], tb or t, cb if tb or cb else c, mundo=True); d = -e-.03
        for hh in hs:
            q, ba = T[hh]; vano(M, W, a, u, hh, e+d, marco, px, pz, persiana, ba)
            if q in ('balcon', 'vidrio', 'obra'): balcon(M, a, u, hh, .75 if q == 'balcon' else 1.2, {'balcon': 'reja', 'vidrio': 'vidrio', 'obra': 'obra'}[q], {'balcon': 'negro', 'vidrio': '#9fb3b8', 'obra': c}[q], None, .28 if q == 'balcon' else .7)
            if recerco and M.lv < 2: s = .13; [bloque(M, a, u, x0, x1, y0, y1, 0, .05, *recerco) for x0, x1, y0, y1 in ((hh[0]-s, hh[0], hh[2], hh[3]), (hh[1], hh[1]+s, hh[2], hh[3]), (hh[0]-s-.05, hh[1]+s+.05, hh[3], hh[3]+.17))+(() if q else ((hh[0]-s-.05, hh[1]+s+.05, hh[2]-.1, hh[2]),))]
            elif not q and M.lv == 0: bloque(M, a, u, hh[0]-.08, hh[1]+.08, hh[2]-.07, hh[2], 0, .07, 'hormigon', None)
        for q in bajo.get(k, ()):
            cl = q[4]; x = q[5:]
            if cl == 'tienda': tienda(M, W, a+(nn*(e+.05) if M.lv == 2 else V((0, 0, 0))), u, q[0], q[1], q[3], *(x+(None, 'griso')[len(x):])[:2], e, *x[3:])
            elif cl == 'puerta': vano(M, W, a, u, q, e+d, puerta=x[0] if x else 'marron')
            elif cl == 'portal': vano(M, W, a, u, q, e+d, x[0] if x else 'griso', 2, 1)
            elif cl == 'garaje': vano(M, W, a, u, q, e+d, 'grisc', persiana=x[0] if x else 'gris', baja=1.)
            else: vano(M, W, a, u, q, e+d, marco, px, pz, persiana)
        if imposta: [bloque(M, a, u, -.05, L+.05, hb+p*hp-.12, hb+p*hp+.06, 0, .07, *imposta) for p in range(n+1) if M.lv < 2 or p in (0, n)]
    return M, W, H
