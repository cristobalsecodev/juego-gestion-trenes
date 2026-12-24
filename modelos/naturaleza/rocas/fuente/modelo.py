"""Rocas, cortados, canchales, carcavas, nieve, hielo y montanas de fondo. Uso: python modelo.py [nombre | Prefijo*]..."""
import os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from nat import *; import montes, bmesh
MODELOS = {}; AT, AL, ME, MD, DE, BO = 'atlantico', 'alpino', 'meseta', 'mediterraneo', 'desierto', 'boreal'
def pon(n, fn, nombre, tipo, climas, alto, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'climas': climas, 'altura_m': alto, 'niveles': 3, **k, 'notas': notas})
_ico = {}
def esfera(k):
    if k not in _ico: b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=k, radius=1); b.verts.ensure_lookup_table(); _ico[k] = (np.array([v.co[:] for v in b.verts]), [tuple(v.index for v in f.verts) for f in b.faces]); b.free()
    return _ico[k]
def olas(p, sem, f0=1.3, oct_=4):                               # ruido suave en 3D, hecho de ondas; igual en todos los niveles
    r = np.random.default_rng(sem); s = 0; a = 1.
    for o in range(oct_):
        for _ in range(5): d = r.normal(size=3); d /= np.linalg.norm(d); s = s+a*np.sin(p@d*f0*2**o*r.uniform(1.6, 3.2)+r.uniform(0, 6.28))/5**.5
        a *= .5
    return s
def malla(M, P, F, tira, c=None, esc=1., nieve=None, tinte=None):
    """caras con la textura proyectada por el eje dominante de cada una"""
    k = TIRAS[tira][3]/2048*esc; M.n += 1; mat = tira; P = np.asarray(P)
    for f in F:
        q = P[list(f)]; n = np.cross(q[1]-q[0], q[2]-q[0]); L = np.linalg.norm(n)
        if L < 1e-9: continue
        a = int(np.argmax(np.abs(n)*(1, 1, 1.15))); i, j = ((1, 2), (0, 2), (0, 1))[a]; t = 1. if tinte is None else float(tinte(q.mean(0), n/L)); col = lin(c) if c is not None else (1, 1, 1); M._cara([tuple(v) for v in q], [(float(v[i])*k, float(v[j])*k) for v in q], mat, tuple(min(1, x*t) for x in col))
def forma(sem, s, cortes=9, aspero=.10, plano=.62, k=4, base=-.28):
    """piedra: esfera abollada y luego tajada por planos, que dejan caras y aristas"""
    P, F = esfera(k); r = np.random.default_rng(sem); P = P*(1+aspero*1.5*olas(P, sem, .8, 3))[:, None]
    for _ in range(cortes): d = r.normal(size=3); d[2] *= .8; d /= np.linalg.norm(d); h = r.uniform(plano, .95); e = P@d-h; P = P-np.outer(np.maximum(e, 0)*.94, d)
    P = P*(1+aspero*.35*olas(P, sem+9, 3.2, 3))[:, None]; P = P*np.array(s)/2; P[:, 2] -= P[:, 2].min()+(P[:, 2].max()-P[:, 2].min())*-base*0; P[:, 2] += base*s[2]*.55; return P, F
def capa(M, P, F, tira, alto, desde=.55, c=None, esc=1.):
    """nieve o musgo encima: las caras que miran hacia arriba, levantadas"""
    P = np.asarray(P); N = np.zeros_like(P); f = np.array(F); n = np.cross(P[f[:, 1]]-P[f[:, 0]], P[f[:, 2]]-P[f[:, 0]]); [np.add.at(N, f[:, i], n) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; up = np.clip((N[:, 2]-desde)/(1-desde), 0, 1)**.6; Q = P+np.array([0, 0, 1])*(up*alto-.02)[:, None]+N*(up*alto*.25)[:, None]; s = N[:, 2]-desde; X = [tuple(v) for v in Q]; k = []; hecho = {}
    def corte(i, j):                                           # donde el borde cruza una arista: asi el filo de la nieve es una linea limpia y no unos dientes
        e = (min(i, j), max(i, j))
        if e not in hecho: w = s[i]/(s[i]-s[j]); hecho[e] = len(X); X.append(tuple(P[i]*(1-w)+P[j]*w-N[i]*.02))
        return hecho[e]
    for g in F:
        if max(s[list(g)]) <= 0: continue
        q = []
        for i, j in zip(g, g[1:]+g[:1]): s[i] > 0 and q.append(i); (s[i] > 0) != (s[j] > 0) and q.append(corte(i, j))
        k += [(q[0], q[i], q[i+1]) for i in range(1, len(q)-1)]
    k and malla(M, X, k, tira, c, esc)
def roca(sem, s, tira, cortes=9, aspero=.10, plano=.62, encima=None, esc=1., c=None):
    def f(g): M = g.pieza('Roca'); M.ang = 38; P, F = forma(sem, s, cortes, aspero, plano, (4, 3, 2)[g.lv]); sh = lambda p, n: .82+.18*min(1, max(0, p[2]/s[2]*2)); malla(M, P, F, tira, c, esc, tinte=sh); encima and capa(g.pieza('Encima'), P, F, encima, .10+.05*s[2] if 'nieve' in encima else .035, .45 if 'nieve' in encima else .62)
    return f
T4 = [('Caliza', 's_caliza', [AT, AL, ME, MD], 'caliza', dict(cortes=11, aspero=.13)), ('Granito', 's_granito', [AT, AL, ME, BO], 'granito', dict(cortes=5, aspero=.07, plano=.78)), ('Arenisca', 's_arenisca', [DE, ME, MD], 'arenisca', dict(cortes=8, aspero=.12)), ('Esquisto', 's_esquisto', [AT, DE, AL], 'esquisto', dict(cortes=14, aspero=.08, plano=.5))]
for i, (n, t, cl, nm, k) in enumerate(T4):
    a = (1., 1., .62) if n == 'Esquisto' else (1, 1, 1); z = lambda *s: tuple(x*y for x, y in zip(s, a)); pon(f'Roca_{n}_Grande', roca(10*i+1, z(5.2, 4.2, 4.2), t, **k), f'Roca grande de {nm}', 'roca', cl, 3.2); pon(f'Roca_{n}_Mediana', roca(10*i+2, z(2.3, 1.9, 1.7), t, esc=1.3, **k), f'Roca mediana de {nm}', 'roca', cl, 1.3); pon(f'Roca_{n}_Losa', roca(10*i+3, (3.6, 2.6, 1.3), t, **{**k, 'cortes': 12, 'plano': .5}), f'Losa de {nm}', 'roca', cl, .8)
pon('Roca_Musgo', roca(52, (3.0, 2.5, 2.3), 's_granito', 6, .08, .74, 's_musgo'), 'Roca con musgo', 'roca', [AT, AL, BO], 1.8); pon('Roca_Nevada_Grande', roca(1, (5.2, 4.2, 4.2), 's_granito', 7, .10, .7, 's_nieve'), 'Roca grande, nevada', 'roca', [AL, BO], 3.4); pon('Roca_Nevada_Mediana', roca(2, (2.3, 1.9, 1.7), 's_granito', 7, .10, .7, 's_nieve'), 'Roca mediana, nevada', 'roca', [AL, BO], 1.5)
def piedras(tira, sem, n=34, R=2.6, t0=.45, cantos=False):
    def f(g):
        """grupo de piedras sueltas"""
        M = g.pieza('Roca'); M.ang = 40; r = np.random.default_rng(sem)
        for i in range(n):
            a, q = r.uniform(0, 6.28), R*math.sqrt(r.random()); s = t0*(.25+.9*r.random()**2)*(1.15-.5*q/R); e = r.uniform(.75, 1.25, 3)*s*(1, 1, .62 if cantos else .8); k = (2, 1, 1)[g.lv]; b = r.uniform(.82, 1.05)
            if g.lv == 2 and s < t0*.42: continue
            P, F = forma(sem*50+i, e*2, 0 if cantos else 7, .05 if cantos else .10, .62, k); P = P+np.array([q*cos(a), q*sin(a), 0]); malla(M, P, F, tira, (b, b, b), 2.)
    return f
for n, t, cl, nm, k in (('Caliza', 's_caliza', [AT, AL, ME, MD], 'caliza', {}), ('Granito', 's_granito', [AT, AL, ME, BO], 'granito', {}), ('Arenisca', 's_arenisca', [DE, ME], 'arenisca', {}), ('Rio', 's_granito', [AT, AL, ME], 'río', dict(cantos=True, n=46))): pon(f'Piedras_{n}', piedras(t, 7+len(n), **k), f'Piedras de {nm}' if n != 'Rio' else 'Cantos rodados de río', 'roca', cl, .5)
def rejilla(f, nu, nv): P = [f(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]; w = nu+1; return np.array(P), [t for j in range(nv) for i in range(nu) for t in ((j*w+i, j*w+i+1, (j+1)*w+i+1), (j*w+i, (j+1)*w+i+1, (j+1)*w+i))]
def cortado(tira, sem, W, H, estratos, suelo, nieve=False, D=5., esc=.8, columnas=.5, bloques=1.):
    def f(g):
        """pared de roca de W metros de ancho. Mira hacia -y; por detras se mete en la ladera. Las puntas se afilan para que una pared case con la siguiente"""
        M = g.pieza('Roca'); M.ang = 34; nu, nv = ((64, 34), (30, 16), (12, 7))[g.lv]; r = np.random.default_rng(sem); q = r.uniform(0, 6.28, 8)
        def alt(u): x = (u-.5)*W; return H*(.88+.07*sin(x*.35+q[0])+.05*sin(x*.9+q[1]))*min(1, .55+2.6*min(u, 1-u))
        def pt(u, v):
            x = (u-.5)*W; h = alt(u); b = (min(u, 1-u)*2)**.45; z = -1.2+(h+1.2)*v; e = z/H*estratos; k = e-math.floor(e); esc_ = (math.floor(e)+suave_(.0, .32, k))/estratos; p = np.array([x*.45, 3., z*.6]); n = float(olas(p[None], sem, .7, 3)[0]); c = abs(sin(x*.42+q[2]+.5*sin(z*.3)))*.7+abs(sin(x*1.1+q[3]))*.3; j = math.floor(e+.18*n); w = 1.9+.9*fijo(j, 7, sem); i = math.floor(x/w+3*fijo(j, 3, sem)+.12*sin(z*2)); tajo = fijo(j, i, sem)*.95+.30*fijo(j*3+math.floor(k*2), i*2+math.floor(2*(x/w-math.floor(x/w))), sem+1); d = D*b*(.86-.50*esc_-.10*v)+columnas*c*b+(.20*n+tajo*bloques)*b; return (x+.22*sin(z*1.3+q[4]), -d+D*.15, z)
        P, F = rejilla(pt, nu, nv); malla(M, P, F, tira, None, esc, tinte=lambda p, n: .80+.20*min(1, max(0, .5+p[2]/H)))
        E = g.pieza('Encima'); m = (5, 3, 1)[g.lv]
        def arriba(u, v): x, y, z = pt(u, 1); return (x, y+(D*1.15-y)*v, z+(.10+.05*sin(x*1.7)+(.22 if nieve else 0))*sin(pi*min(1, v*3+.05))**.5-.02+.5*v*0)
        P, F = rejilla(arriba, nu, m); malla(E, P, F, 's_nieve' if nieve else suelo); B = [pt(i/nu, 1) for i in range(nu+1)]; [M.cara([(a[0], D*1.15, a[2]), (b[0], D*1.15, b[2]), (b[0], D*1.15, -1.2), (a[0], D*1.15, -1.2)], tira) for a, b in zip(B, B[1:])]
        for u, s in ((0, 1), (1, -1)): c = [pt(u, j/nv) for j in range(nv+1)]; pol = c+[(c[-1][0], D*1.15, c[-1][2]), (c[0][0], D*1.15, c[0][2])]; M.poli(pol if s > 0 else pol[::-1], tira)
    return f
def fijo(a, b, s): return math.sin(a*127.1+b*311.7+s*74.7)*43758.5453 % 1  # azar fijo por casilla
def suave_(a, b, x): t = min(1, max(0, (x-a)/(b-a))); return t*t*(3-2*t)
pon('Cortado_Caliza_A', cortado('s_caliza', 1, 16, 9, 4, 's_hierba'), 'Cortado de caliza', 'cortado', [AT, AL, MD], 9, ancho_m=16.0); pon('Cortado_Caliza_B', cortado('s_caliza', 2, 22, 15, 5, 's_hierba', D=6.5), 'Cortado de caliza alto', 'cortado', [AT, AL, MD], 15, ancho_m=22.0); pon('Cortado_Granito', cortado('s_granito', 3, 18, 11, 2.5, 's_hierba', columnas=1.1), 'Cortado de granito', 'cortado', [AT, AL, BO, ME], 11, ancho_m=18.0); pon('Cortado_Nevado', cortado('s_granito', 4, 18, 11, 3, 's_nieve', True, columnas=.9), 'Cortado nevado', 'cortado', [AL, BO], 11, ancho_m=18.0); pon('Cortado_Arenisca', cortado('s_arenisca', 5, 18, 8, 6, 's_hierba_seca', columnas=.35), 'Cortado de arenisca', 'cortado', [DE, ME, MD], 8, ancho_m=18.0); pon('Trinchera_Tierra', cortado('s_tierra', 6, 14, 4.2, 1, 's_hierba', D=4.2, columnas=.3, bloques=.15), 'Talud de tierra', 'cortado', [AT, ME, AL], 4.2, 'Para los lados de una trinchera de la vía.', ancho_m=14.0)
def bola(g): M = g.pieza('Roca'); M.ang = 45; [malla(M, P+np.array(o), F, 's_granito', None, .7) for o, s, k in (((0, 0, 0), (6, 5, 3.4), 60), ((.3, .2, 2.0), (4.2, 3.8, 3.2), 61), ((2.9, -1.2, 0), (3, 2.8, 2.4), 62), ((-.2, .1, 4.1), (3.2, 2.7, 2.2), 63)) for P, F in [forma(k, s, 3, .06, .86, (4, 3, 2)[g.lv], base=-.12)]]
pon('Berrocal', bola, 'Berrocal de granito', 'roca', [ME, AT], 6., 'Bolos apilados, como en La Pedriza o en Galicia.')
def chimenea(g):
    """columna de arcilla con una piedra encima: la piedra la protege de la lluvia"""
    M = g.pieza('Roca'); r = np.random.default_rng(5)
    for x, y, h, b in ((0, 0, 5.4, 1.15), (2.1, .8, 3.8, .95), (-1.6, 1.2, 3.0, .85), (.9, -1.7, 2.1, .8)):
        n, k = ((16, 14), (10, 8), (7, 4))[g.lv]; q = r.uniform(0, 6.28, 4); R = lambda t, a: b*(1.25*(1-t)**1.6+.42+.07*sin(9*t*h/3+q[0]))*(1+.12*sin(3*a+q[1]+t*2)+.10*abs(sin(5*a+q[2]))); M.piel([[(x+R(t, 2*pi*i/n)*cos(2*pi*i/n)+.15*sin(3*t+q[3]), y+R(t, 2*pi*i/n)*sin(2*pi*i/n), -.4+(h+.4)*t) for i in range(n)] for t in np.linspace(0, 1, k+1)], 's_arcilla'); P, F = forma(int(h*10), (b*2.1, b*1.8, b*.9), 8, .1, .6, (3, 2, 1)[g.lv]); malla(M, P+np.array([x+.15*sin(3+q[3]), y, h+b*.05]), F, 's_arenisca')
pon('Chimenea_Hadas', chimenea, 'Chimeneas de hadas', 'roca', [DE], 6.)
def carcava(sem, L, H):
    def f(g):
        """cerro de arcilla surcado por el agua, como los de Tabernas. L metros de lado"""
        M = g.pieza('Roca'); M.ang = 60; n = (72, 36, 14)[g.lv]; N = 145; m = montes.isla(N, .62, sem, .3); h = m*(.45+.65*montes.crestas(N, sem, .13, 5, .5, .4)); h = montes.rio(h/h.max()*N*.22, 1., 40000, sem, .3); h = montes._suaviza(montes.talud(h, 1., 1.1, 12), .8); h = np.maximum(h, 0); h = h/h.max()*H*np.minimum(1, m*9); i = np.round(np.linspace(0, N-1, n+1)).astype(int); q = h[np.ix_(i, i)]; P = [((a/n-.5)*L, (b/n-.5)*L, float(q[b, a])-.35) for b in range(n+1) for a in range(n+1)]; w = n+1; F = [t for b in range(n) for a in range(n) if q[b:b+2, a:a+2].max() > .02*H for t in ((b*w+a, b*w+a+1, (b+1)*w+a+1), (b*w+a, (b+1)*w+a+1, (b+1)*w+a))]; lap = h-montes._suaviza(h, 3.); hu = {}; malla(M, P, F, 's_arcilla', None, .5, tinte=lambda p, nn: 1-.35*min(1, max(0, -float(lap[min(N-1, int((p[1]/L+.5)*(N-1))), min(N-1, int((p[0]/L+.5)*(N-1)))])/H*22)))
    return f
pon('Carcava_A', carcava(5, 60, 17), 'Cerro de cárcavas', 'relieve', [DE], 17, 'Se hunde un poco en el terreno.', lado_m=60.0); pon('Carcava_B', carcava(9, 38, 9), 'Cerro de cárcavas pequeño', 'relieve', [DE], 9, 'Se hunde un poco en el terreno.', lado_m=38.0)
# ---- nieve y hielo ----
def monton(rx, ry, h, sem, tira='s_nieve'):
    def f(g): M = g.pieza('Nieve'); P, F = rejilla(lambda u, v: (rx*v*cos(2*pi*u), ry*v*sin(2*pi*u), h*(1-v**1.7)*(1+.16*sin(6*pi*u+sem)*v+.1*sin(10*pi*u+2*sem)*v)-.06-.35*(v > .99))      , (28, 16, 9)[g.lv], (8, 5, 3)[g.lv]); malla(M, P, [t[::-1] for t in F], tira)
    return f
pon('Monton_Nieve', monton(2.2, 1.8, 1.1, 1), 'Montón de nieve', 'nieve', [AL, BO], 1.1); pon('Cordon_Nieve', monton(4.6, 1.1, .75, 3), 'Cordón de nieve apartada', 'nieve', [AL, BO], .75, 'El que deja la quitanieves a los lados de la vía. Se repite cada 7 m.')
def ventisquero(g): M = g.pieza('Nieve'); P, F = rejilla(lambda u, v: ((u-.5)*9, (v-.5)*4.4, 1.35*sin(pi*u)**.8*(v/.68 if v < .68 else (1-v)/.32)**(1.7 if v < .68 else .65)*(1+.15*sin(9*u))-.05-.3*(min(u, v, 1-u, 1-v) < .001)), (30, 15, 7)[g.lv], (12, 7, 5)[g.lv]); malla(M, P, F, 's_nieve')
pon('Ventisquero', ventisquero, 'Ventisquero', 'nieve', [AL, BO], 1.35, 'Nieve amontonada por el viento, que sopla hacia +Z.')
def carambanos(g):
    M = g.pieza('Hielo'); r = np.random.default_rng(3)
    for i in range((30, 18, 9)[g.lv]): x = -1.5+3*(i+.5)/(30, 18, 9)[g.lv]; l = r.uniform(.15, .75)*(1+.5*sin(x*4)); M.torno((x, r.normal(0, .03), 0), (0, 0, -1), [(.035+.03*l, -.02), (.03+.025*l, l*.25), (.015, l*.7), (0, l)], 's_hielo', None, 7)
pon('Carambanos', carambanos, 'Carámbanos, 3 m', 'nieve', [AL, BO], .9, 'Cuelgan de la altura 0: se ponen en un alero o en la boca de un túnel.')
pon('Hielo_Bloque', roca(71, (5.5, 4.5, 4.6), 's_hielo', 13, .07, .55, 's_nieve', .6), 'Bloque de hielo de glaciar', 'nieve', [AL, BO], 3.8); pon('Hielo_Placas', lambda g: [malla(g.pieza('Hielo'), P+np.array([1.5*cos(i*2.1)*(i > 0), 1.5*sin(i*2.1)*(i > 0), .05*i]), F, 's_hielo', None, .8) for i in range(5) for P, F in [forma(80+i, (1.9, 1.5, .5), 9, .03, .5, (3, 2, 1)[g.lv])]] and None, 'Placas de hielo', 'nieve', [BO, AL], .6, 'Para la orilla de un río helado.')
# ---- norte de Europa y Mediterraneo ----
NO = 'nordico'; pon('Cortado_Esquisto', cortado('s_esquisto', 6, 20, 12, 7, 's_musgo', D=6.), 'Cortado de pizarra con musgo', 'cortado', [NO, AT], 12, ancho_m=20.0)
def fiordo(L=240., H=170., F_=170.):
    def f(g):
        """ladera de fiordo: canchal verde abajo, pared de roca con torrenteras y cumbre redonda. Mira hacia -y. Los extremos casan entre si"""
        M, V_ = g.pieza('Roca'), g.pieza('Verde'); M.ang = 40; V_.ang = 70; nu, nv = ((112, 52), (52, 26), (20, 12))[g.lv]; R = L/2/pi; va, vb = .20, .70
        def ruido(u, z, k, s, o=4): a = 2*pi*u; return float(olas(np.array([[R*cos(a)*k, R*sin(a)*k, z*k*.45]]), s, 1., o)[0])
        def pt(u, v):
            a = 2*pi*u; g1 = ruido(u, 0, .016, 7); val = .5+.5*cos(a+.6*sin(a)); za = 34+16*g1*.6-12*val; zb = H*(.80+.07*g1-.10*val); ya = 58+12*g1-10*val; yb = ya+34+14*g1
            if v <= va: k = v/va; z = -5+(za+5)*k**1.12; y = ya*k**.94+2.2*ruido(u, z, .06, 11)*sin(pi*k)
            elif v <= vb: k = (v-va)/(vb-va); z = za+(zb-za)*k; e = k*6+.5*g1; e_ = (math.floor(e)+suave_(.45, .85, e-math.floor(e))-.5*g1)/6; y = ya+(yb-ya)*(k*.6+e_*.4)-(9*abs(ruido(u, z, .05, 13, 3))-5+4.5*ruido(u, z, .11, 17, 4))*min(1, 5*k, 5*(1-k))
            else: k = (v-vb)/(1-vb); z = zb+(H*(1+.05*g1)-zb)*sin(pi/2*k); y = yb+(F_-yb)*k**1.25+2.*ruido(u, z, .05, 19)*sin(pi*k)
            return ((u-.5)*L, y, z)
        ja, jb = round(nv*va), round(nv*vb); vs = [va*i/ja for i in range(ja+1)]+[va+(vb-va)*i/(jb-ja) for i in range(1, jb-ja+1)]+[vb+(1-vb)*i/(nv-jb) for i in range(1, nv-jb+1)]
        P = np.array([[pt(i/nu, v) for i in range(nu+1)] for v in vs]); n = nu+1; Q = P.reshape(-1, 3); F = lambda a, b: [t for r in range(a, b) for i in range(nu) for t in ((r*n+i, r*n+i+1, (r+1)*n+i+1), (r*n+i, (r+1)*n+i+1, (r+1)*n+i))]
        so = lambda p, nn: .84+.16*min(1, max(0, .5+.5*ruido(p[0]/L+.5, p[2], .03, 23, 2))); malla(M, Q, F(ja, jb), 's_granito', '#e8e6e0', .22, tinte=lambda p, nn: so(p, nn)*(1 if abs(nn[2]) < .5 else .92)); malla(V_, Q, F(0, ja)+F(jb, nv), 's_hierba', '#d3d6b2', .35, tinte=so)
        def corte(p):                                              # cierre plano de los extremos y de atras, sin partirlo en cuadros
            q = [V(tuple(v)) for v in p]; n = sum((q[k-1].cross(q[k]) for k in range(len(q))), V((0, 0, 0))); malla(M, [tuple(v) for v in q], [f if (q[f[1]]-q[f[0]]).cross(q[f[2]]-q[f[0]]).dot(n) > 0 else f[::-1] for f in geometry.tessellate_polygon([q])], 's_granito', None, .22)
        for s, c in ((1, P[:, 0]), (-1, P[:, -1])): p = [*c, (c[-1][0], F_, -5)]; corte(p if s > 0 else p[::-1])
        T = P[-1]; corte([(T[-1][0], F_, -5), (T[0][0], F_, -5), *[(q[0], F_, q[2]) for q in T]])
    return f
pon('Pared_Fiordo', fiordo(), 'Ladera de fiordo', 'relieve', [NO], 170, 'Tramo de 240 m que se repite: sale del agua casi en vertical. Por detrás es un corte plano.', ancho_m=240.0)
pon('Menhir', roca(91, (1.1, .7, 5.2), 's_granito', 7, .08, .72), 'Menhir', 'roca', [NO, AT], 3.6)
def circulo(g):
    """circulo de piedras hincadas, como los de las islas escocesas"""
    M = g.pieza('Roca'); M.ang = 38
    for i in range(11):
        if i == 7: continue
        a = 2*pi*i/11; r = np.random.default_rng(i); s = (r.uniform(.8, 1.2), r.uniform(.4, .6), r.uniform(3., 5.)); P, F = forma(100+i, s, 7, .07, .72, (2, 1, 1)[g.lv]); q = a+pi/2; T = np.array([[cos(q), -sin(q), 0], [sin(q), cos(q), 0], [0, 0, 1]]); malla(M, P@T.T+np.array((7*cos(a), 7*sin(a), 0)), F, 's_granito', None, 1.3)
    P, F = forma(130, (2.6, 1.5, 1.1), 8, .07, .7, (2, 1, 1)[g.lv]); malla(M, P, F, 's_granito', None, 1.2)
pon('Circulo_Piedras', circulo, 'Círculo de piedras', 'roca', [NO], 3.4)
[MODELOS[n][1]['climas'].append(NO) for n in ('Roca_Granito_Grande', 'Roca_Granito_Mediana', 'Roca_Musgo', 'Piedras_Granito')]
# ---- montanas de fondo ----
ALT = np.load(os.path.join(os.path.dirname(montes.__file__), 'montes_alturas.npz'))
def montana(k, i):
    d = montes.MONTES[k]
    def f(g):
        """montana entera para el horizonte. La base queda en z = 0 y el borde se hunde"""
        M = g.pieza('Montana'); M.ang = 180; g.sin_ao.add('Montana'); h = ALT[k].astype(np.float32); N = h.shape[0]; n = (128, 64, 26)[g.lv]; L = d['lado']; ix = np.round(np.linspace(0, N-1, n+1)).astype(int); q = h[np.ix_(ix, ix)]; P = [((a/n-.5)*L, (.5-b/n)*L, float(q[b, a])-(d['alto']*.03 if q[b, a] < d['alto']*.012 else 0)) for b in range(n+1) for a in range(n+1)]; w = n+1; x0, y0 = i % 4*1024, i//4*1024; uvp = lambda a, b: ((x0+3+a/n*1018)/4096, 1-(y0+3+b/n*1018)/2048); M.n += 1
        for b in range(n):
            for a in range(n):
                if q[b:b+2, a:a+2].max() <= d['alto']*.004: continue
                for t in (((a, b+1), (a+1, b+1), (a+1, b)), ((a, b+1), (a+1, b), (a, b))): M._cara([P[y*w+x] for x, y in t], [uvp(x, y) for x, y in t], 'montes', None)
    return f
NOM = {'Montana_Alpina_A': ('Montaña alpina', [AL]), 'Montana_Alpina_B': ('Montaña alpina', [AL]), 'Montana_Caliza': ('Montaña caliza, como los Picos de Europa', [AT, AL]), 'Montana_Atlantica': ('Monte verde del norte', [AT]), 'Sierra_Seca': ('Sierra seca con encinas', [ME, MD]), 'Sierra_Tabernas': ('Sierra desértica', [DE]), 'Montana_Nevada': ('Montaña nevada', [BO, AL]), 'Colina_Boreal': ('Colina con taiga', [BO])}
for i, k in enumerate(montes.MONTES): pon(k, montana(k, i), NOM[k][0], 'fondo', NOM[k][1], montes.MONTES[k]['alto'], 'Para el horizonte: se ve bien a partir de unos cientos de metros.', lado_m=montes.MONTES[k]['lado'])
if __name__ == '__main__': lanzar('rocas', MODELOS)
