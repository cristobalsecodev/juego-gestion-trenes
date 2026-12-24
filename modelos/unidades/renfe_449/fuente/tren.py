"""Serie 449 (CAF, Media Distancia): coche extremo con cabina A1, motor con pantografo A4 y remolque de piso bajo A3. Datos, textura y piezas propias; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [ficha] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)"""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_449', carpeta='modelos/unidades/renfe_449', sal=SAL)
LI, PE, D = 17.75, 17.40, 3.06; LE = (98.97-3*LI)/2; E1 = LE-PE/2             # publicados: intermedio, pivotes del extremo y total; el extremo es lo que falta hasta el total
NA, MO, GR = '#e8692c', '#6b1c5c', '#5d6468'
SEC_ = [(1.30, .27), (1.40, .55), (1.468, .98), (1.47, 1.10), (1.47, 3.10), (1.45, 3.32), (1.38, 3.52), (1.29, 3.66), (1.17, 3.82), (1.0, 3.98), (.78, 4.12), (.50, 4.22), (.25, 4.257), (0, 4.265)]
def sec(lv): return SEC_ if lv == 0 else [SEC_[i] for i in ((0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13) if lv == 1 else (0, 3, 4, 6, 7, 9, 11, 13))]
def sec4(lv): return [q for q in sec(lv) if q[1] < 3.7]+[(1.12, 3.76), (.60, 3.84), (0, 3.86)]                                             # el coche del pantografo, sin el carenado
# ================= MORRO: medido en la foto lateral de Via Libre =================
z_ = lambda *p: [('z', d, z) for d, z in p]; x_ = lambda *p: [('x', d, x) for d, x in p]
ANCHO = [(0, 0), (.02, .40), (.05, .62), (.10, .80), (.2, .95), (.35, 1.06), (.55, 1.16), (.8, 1.25), (1.1, 1.33), (1.5, 1.40), (2., 1.445), (2.6, 1.467), (D, 1.47)]
ALTO = [(0, 1.02), (.02, 1.13), (.05, 1.22), (.11, 1.40), (.2, 1.53), (.30, 1.64), (.43, 1.80), (.64, 2.13), (1.01, 2.64), (1.38, 3.05), (1.8, 3.42), (2.22, 3.72), (2.54, 3.94), (2.8, 4.11), (D, 4.265)]
BAJO = [(0, .84), (.02, .74), (.05, .66), (.11, .54), (.2, .42), (.33, .32), (.5, .27), (1., .25), (D, .27)]; CINTA = [(0, .93), (.35, 1.0), (1.2, 1.08), (D, 1.10)]
REG = dict(luna=x_((.80, 0), (.81, .72), (.86, .79), (1.4, .75), (2.05, .70), (2.12, .63), (2.13, 0)), faro=x_((.46, .60), (.455, .82), (.48, .86), (.60, .86), (.63, .82), (.635, .62), (.61, .58), (.48, .575)), alto=x_((2.36, 0), (2.36, .30), (2.42, .40), (2.50, .40), (2.56, .30), (2.56, 0)))
aa = lambda v: np.clip(v*430+.5, 0, 1); caja_ = lambda x, z, a, b, r: np.hypot(np.maximum(x-(a-r), 0), np.maximum(z-(b-r), 0))+np.minimum(np.maximum(x-(a-r), z-(b-r)), 0)-r          # distancia a un rectangulo redondo
def pintura(X, D_, Z, A):
    c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .26, np.float32); b = -.31*np.clip(2.3-D_, 0, 1.9)
    for z0, z1, k in ((1.42, 1.53, 'naranja'), (1.20, 1.38, 'franja')): c = mix(c, A.C[k], np.minimum(aa(Z-z0-b), aa(z1+b-Z)))
    xm = np.interp(D_, (.2, .6, 1.4, 1.8, 2.1, 2.35, 2.6), (.955, .955, .93, .95, 1.02, 1.14, 1.35)); q = aa(-caja_(X, -Z, np.maximum(xm, .3), -1.62, .16))*aa(D_-.2); q = np.maximum(q, aa(Z-3.66)*aa(D_-2.2)); c = mix(c, A.C['techo'], q); r = r+.2*q
    g = caja_(X, np.abs(Z-.6), .955, .985, .17); w = np.clip((1.45-Z)/.25, 0, 1)*np.clip((Z-.45)/.3, 0, 1); w = w*w*(3-2*w); g = g*(1-w)+(D_-.335)*w; c = mix(c, A.C['negro'], aa(.010-np.abs(g))*aa(.95-D_)); e = np.hypot(X/.40, (Z-1.86)/.135)-1; c = mix(c, A.C['negro'], aa(.010-np.abs(e)*.16)*.7*(D_ < .8)); c = mix(c, A.C['negro'], aa(.065-np.hypot(X, Z-1.80))*(D_ < .8)); return c, r
caja = lambda a, b, c, d: z_((a, c), (b, c), (b, d), (a, d))
LIN = u.lineas_de(SEC_, D, ANCHO, ALTO, BAJO, CINTA, .75); M0 = u.Morro(D, LIN); LG = (1.04, .42, 1.285)                       # logotipo de la tapa: ancho, alto y centro
def marca():
    """contorno del logotipo sobre la tapa: su punto (d, z) para cada (x, z) de frente"""
    a, b = np.meshgrid(np.linspace(.02, .55, 150), np.linspace(.2, 1, 500), indexing='ij'); q = M0(a, b).reshape(-1, 3); p = np.c_[a.ravel(), b.ravel()]; w, h, z = LG; n = 9; X = [0]*n+list(np.linspace(0, w/2, n))+[w/2]*n+list(np.linspace(w/2, 0, n)); Z = list(np.linspace(z+h/2, z-h/2, n))+[z-h/2]*n+list(np.linspace(z-h/2, z+h/2, n))+[z+h/2]*n; r = []
    for x, y in zip(X, Z): k = p[np.argmin((q[:, 0]-x)**2+(q[:, 2]-y)**2)]; r.append(('v', D*k[0]**2, 1. if x == 0 else k[1])) if not r or abs(r[-1][1]-D*k[0]**2)+abs(r[-1][2]-k[1]) > 1e-4 else None
    return r
REG['marca'] = marca()
M = u.Morro(D, LIN, REG, pintura, [(z_((2.39, 2.40), (2.82, 2.40), (2.82, 2.84), (2.53, 2.84), (2.39, 2.68)), True, 3), (z_((2.95, .30), (2.95, 1.5), (2.95, 3.0)), False, 4)])
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
txt = lambda t, k=.62, col='#33373b', **o: (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b=o.get('b', 'Sans-Regular')))
def r_caf(im, D_, e): texto(im, 3, im.height*.86, 'CAF', im.height*.72, '#23272b', an=1.35)
def r_panel(im, D_, e): D_.rounded_rectangle((0, 0, im.width-1, im.height-1), 8, fill=(16, 18, 21)); texto(im, im.width/2, im.height*.66, 'MÁLAGA', im.height*.38, '#e08a2a', centro=True)
def r_dest(im, D_, e): D_.rectangle((0, 0, im.width, im.height), fill=(17, 19, 21)); texto(im, im.width/2, im.height*.70, 'MALAGA  MD', im.height*.44, '#e2503a', centro=True)
def r_silla(im, D_, e):
    w, h = im.size; D_.rectangle((0, 0, w, h), fill=(36, 84, 160)); b = (240, 242, 244); D_.ellipse((w*.40, h*.10, w*.54, h*.24), fill=b); D_.line([(w*.47, h*.26), (w*.49, h*.54), (w*.70, h*.54), (w*.78, h*.80)], fill=b, width=int(w*.08)); D_.arc((w*.22, h*.42, w*.66, h*.88), 40, 270, fill=b, width=int(w*.07))
ROT = {'renfe': (.66, .26, 'blanco', 420, r_renfe), 'renfeg': (LG[0], LG[1], 'blanco', 420, lambda im, D_, e: at.renfe(im, .03*e, .02*e, im.width-.06*e, (im.width-.06*e)/at.LOGO_AN, MO)), 'md': (.80, .09, 'blanco', 480, txt('Media Distancia', .74, '#9a9ea2')), 'caf': (.27, .12, 'blanco', 420, r_caf), 'panel': (.62, .17, 'blanco', 420, r_panel), 'dest': (1.10, .20, 'blanco', 420, r_dest), 'silla': (.22, .22, 'blanco', 420, r_silla), 'm_A1': (1.42, .10, 'blanco', 420, txt('96  71  9  449  001 - 7')), 'm_A4': (1.42, .10, 'blanco', 420, txt('96  71  9  449  201 - 3')), 'm_A3': (1.42, .10, 'blanco', 420, txt('96  71  7  449  101 - 7'))}
A = at.Atlas('T_449', SAL, [(1.42, 1.53, 'naranja'), (1.20, 1.38, 'franja'), (0, .98, 'faldon')], ROT, z=(.25, 3.50), limpio=(1.80, 'blanco'), lineas=[(.98, 3, -.9)], techo='techo', zonas={'morro': (2400, 2100, lambda A, w, h: M.pinta(A, w, h))},
    pal={'naranja': (NA, .28, 0), 'franja': (MO, .28, 0), 'blanco': ('#e7e6e0', .26, 0), 'faldon': ('#565c5e', .55, 0), 'techo': ('#5f6467', .5, .05), 'azul': ('#171c20', .12, 0), 'asiento': ('#2f5c86', .85, 0), 'interior': ('#e2dcc6', .6, 0), 'mampara': ('#e2dcc6', .5, 0), 'suelo': ('#b5a98d', .8, 0), 'mesa': ('#cfc8b2', .6, 0)})
u.preparar(A); V, lamina, sin, cos, pi, rr, marco, r269 = u.V, u.lamina, u.sin, u.cos, u.pi, u.rr, u.marco, u.r269
# ================= PIEZAS PROPIAS =================
def carena(P, Y, tramos, z=4.265):
    """equipos del techo, enrasados en el carenado: v, ventilador; r, rejilla de n lamas"""
    d1 = P.lv == 0
    for t, c, n in tramos if P.lv < 2 else ():
        if t == 'v':
            for x in (0,):
                P.lathe((x, Y(c), z-.10), (0, 0, 1), [(.36, 0), (.36, .115), (.32, .12), (.30, .07), (0, .07)], 24, 'visor')
                for k in range(5 if d1 else 0): P.viga((x-.31*cos(k*pi/5), Y(c)-.31*sin(k*pi/5), z+.012), (x+.31*cos(k*pi/5), Y(c)+.31*sin(k*pi/5), z+.012), .014, .008, (0, 0, 1), 'negro', 0)
        elif t == 'r':
            P.box((-.62, Y(c-.05), z-.12), (.62, Y(c+.13*n), z+.004), 'cofre', 0)
            for k in range(n if d1 else 0): P.box((-.56, Y(c+.13*k), z), (.56, Y(c+.13*k+.07), z+.012), 'negro', 0)
def comunes(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; L = c.L; ex = c.t == 'A1'
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); R = lambda k, d, z, f=1.: u.r440.rotulo(P, k, S(d, z, (.0014 if d2 else .008)*f), (0, s, 0), (0, 0, 1), X)
        for k, d, z in c.letras: R(k, d, z)
        if d2:
            for p in c.pu: a = 1 if p[0] < L/2 else -1; P.box(S(p[0]-.62, p[2]-.10, -.05), S(p[0]+.62, p[2]-.03, .035), 'amarillo', .008 if d1 else 0); R('panel', p[0]-a*1.12, 2.93); R('silla', p[0]+a*.90, 1.86) if c.t == 'A3' else None
            a, b = (7.44 if ex else 1.98), L-1.98                         # tapas del faldon, con sus cierres
            n = int(round((b-a)/1.55)); w = (b-a)/n
            for i in range(n+1):
                d = a+i*w; lamina(P, [S(d-.004, .30, .002), S(d+.004, .30, .002), S(d+.004, .55, .002), S(d+.004, .97, .002), S(d-.004, .97, .002), S(d-.004, .55, .002)], 'negro', X)
                if i < n and not any(abs(d+w/2-p[0]) < 1.2 and p[2] < .9 for p in c.pu):
                    if d1: [P.box(S(d+k*w-.05, .86, -.01), S(d+k*w+.05, .90, .006), 'negro', 0) for k in (.2, .8)]
                    if i in c.rej:
                        q = rr((d+.16, .50), (d+w-.16, .82), .04, 3); T = lambda e, z, k=0.: S(e, z, k); lamina(P, [T(e, z, .003) for e, z in q], 'negro', X); m = int((w-.4)/(.06 if d1 else .2)); [lamina(P, [T(d+.2+(w-.4)*(j+.1)/m, .52, .006), T(d+.2+(w-.4)*(j+.55)/m, .52, .006), T(d+.2+(w-.4)*(j+.55)/m, .80, .010), T(d+.2+(w-.4)*(j+.1)/m, .80, .010)], 'faldon', X) for j in range(m)]
    carena(P, Y, c.techo_)
    if d2:
        for e, d in ((1, c.ini), (-1, c.fin)):                          # junta: mangueras y tirantes
            if ex and e > 0: continue
            [P.tube([(s*.55, Y(d), 3.55), (s*.60, Y(d-e*.06), 3.40), (s*.62, Y(d-e*(abs(d-(0 if e > 0 else L))-.03)), 3.38)], .022, 6, 'cable', bend=.05) for s in (1, -1)]
def extraE(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; B = V((0, -c.E1, 0)); esp = lambda v, s: V((s*v[0], v[1], v[2])); W = lambda t, d, a: M.param([(t, d, a)]); pt = lambda t, d, a, s=1, h=0.: esp(M(*W(t, d, a).T)[0]+M.normal(*W(t, d, a).T)[0]*h, s)+B
    for s in (1, -1):                                                   # absorbedores de choque a cada lado de la tapa
        q = lambda x, d, z: V((s*x, Y(d), z)); P.loft([[q(.80, .52, z0), q(1.02, d0, z0), q(1.20, d0+.06, z0), q(1.265, d0+.20, z0), q(1.285, .96, z0), q(.90, .96, z0)] for z0, d0 in ((.66, .42), (.69, .345), (1.05, .33), (1.10, .40))], 'blanco')
    for s in (1, -1): S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); lamina(P, [S(d, z, .003 if d2 else .008) for d, z in ((D, .27), (3.47, .27), (3.47, .55), (3.47, .985), (D, .985), (D, .55))], 'blanco', (s, 0, 0))
    p, t, r = M.triangulos((.13, .26, .60)[P.lv]); X3 = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1]); RL = A.RECT['renfeg']
    for s in (1, -1): [o.C.cara([esp(X3[i], s)+B for i in f], [esp(N[i], s) for i in f], [A.uv_rect(RL, float(np.clip(.5+s*X3[i][0]/LG[0], 0, 1)), float(np.clip(.5+(X3[i][2]-LG[2])/LG[1], 0, 1))) for i in f]) for f, k in zip(t, r) if k == 'marca']
    if not d2: return
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        p, t, r = M.triangulos(.26); X3 = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1])          # faros: cuenco claro y dos opticas
        for f, k in zip(t, r):
            if k in ('faro', 'alto'): lamina(P, [esp(X3[i]-N[i]*(.09 if k == 'faro' else .06), s)+B for i in f], 'visor', esp(N[f[0]], s))
        for d, x, g, k in ((.545, .72, .105, '$faro'), (2.46, .105, .085, '$faro')): a = pt('x', d, x, s, -.06); P.lathe(a, V((s*.12, -.95, .25)).normalized(), [(g+.012, -.05), (g+.012, .012), (g, .014), (0, .026)], 18, k)
        if s < 0:                                                       # puerta de la cabina, solo en el lado derecho, con pasamanos
            marco(P, rr((3.02, 1.0), (3.72, 3.16), .08, 4 if d1 else 2), S, -.004, .006, -.002, .0018, 'negro'); P.box(S(3.62, 1.94, 0), S(3.69, 2.00, .022), 'inox', 0); P.box((s*1.10, Y(3.08), .48), (s*1.40, Y(3.66), .51), 'hierro', 0)
            for d in (3.80,): P.tube([S(d, 1.20, 0), S(d, 1.20, .05), S(d, 2.45, .05), S(d, 2.45, 0)], .014, 7 if d1 else 5, 'inox', bend=.03)
        q = rr((3.13, 2.33), (3.60, 3.06), .03, 2); lamina(P, [S(d, z, .002) for d, z in q], 'azul', X); q = rr((3.25, 2.42), (3.48, 2.96), .03, 2); lamina(P, [S(d, z, .004) for d, z in q], 'vidrio', X); marco(P, q, S, -.004, .012, -.002, .008, 'goma')
    P.lathe(pt('x', .425, 0, 1, -.01), V((0, -.85, .5)).normalized(), [(.05, 0), (.05, .012), (0, .018)], 16, 'visor')
    # ---- tapa del enganche: rotulo, ranura y tirador
    h = [pt('v', d, v, 1, -.014) for d, v in ((.035, .20), (.05, .16), (.10, .12), (.18, .08))]; P.tube(h, .045, 8, 'negro'); P.tube([V((0, Y(.07), .70)), V((0, Y(.03), .60)), V((0, Y(.03), .50))], .018, 7, 'rojo_p')
    # ---- parabrisas: letrero de destino, limpiaparabrisas
    a, b = pt('x', 1.92, 0, 1, -.06), pt('x', 2.06, 0, 1, -.06); up = (b-a).normalized(); nn = V((0, -up.z, up.y)); nn = nn if nn.y < 0 else -nn; m = (a+b)/2; q = [m+V((x, 0, 0))+up*k for x, k in ((-.66, -.16), (.66, -.16), (.63, .10), (-.63, .10))]; lamina(P, q, 'negro', nn); u.r440.rotulo(P, 'dest', m+nn*.004, (1, 0, 0), up, nn)
    q = lambda d, x, h: pt('x', d, abs(x), 1 if x >= 0 else -1, h); P.cyl(q(.70, .28, -.02), q(.70, .28, .05), .038, 12, 'negro'); P.tube([q(.70, .28, .05), q(1.05, .05, .07), q(1.45, -.16, .05)], .014, 6, 'negro', bend=.05); P.tube([q(.74, .20, .045), q(1.10, -.02, .06)], .009, 5, 'negro'); P.tube([q(1.02, -.02, .018), q(1.45, -.16, .028), q(1.92, -.34, .018)], .011, 5, 'goma')
    P.loft([[(x*(1-k*.04), Y(d+k*.05), z) for x, d in [(-1.2, 1.9), (-1.12, 1.0), (-.95, .62), (-.60, .45), (0, .40), (.60, .45), (.95, .62), (1.12, 1.0), (1.2, 1.9), (1.1, 2.4), (-1.1, 2.4)]] for k, z in ((0, .32), (.6, .22), (1, .17))], 'faldon')
    for d, h, r in ((3.6, .12, .04), (4.2, .08, .055)): P.cyl((0, Y(d), 4.2), (0, Y(d), 4.265+h), r, 10, 'blanco', r2=r*.6)
def extraA4(o):
    comunes(o); P, Y = o.P, o.Y
    if P.lv > 1: return
    for a, b, e in FOSO: K = [(x, z) for x, z in sec(P.lv) if z > 3.6]; q = [(s*x, z) for s, L in ((1, K), (-1, K[-2::-1])) for x, z in L]; f = lambda d, k: [(x*(1 if z < 3.7 else 1-.04*k), Y(d), 3.66+(z-3.66)*(1-k)-.012) for x, z in q]; P.loft([f(a, .55 if e < 0 else 0), f(a+(.30 if e < 0 else .001), 0), f(b-(.30 if e > 0 else .001), 0), f(b, .55 if e > 0 else 0)], 'techo')
    d = o.c.pantos[0][0]; [r269.aislador(P, s*.62, Y(k), .20, .06, 3.82, 3) for s in (1, -1) for k in (d+2.0, d+2.6)]
    P.tube([(.62, Y(d+.9), 4.0), (.62, Y(d+2.0), 4.06), (.62, Y(d+2.6), 4.06), (.62, Y(d+3.0), 3.9)], .024, 7, 'cable', bend=.08)
def extraA3(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; e = .003 if P.lv < 2 else .008; a, b = c.pu[0][0]-.66, c.pu[0][0]+.66
    for s in (1, -1):                                                   # piso bajo: el blanco baja hasta el faldon y las ventanas de junto a la puerta son mas hondas
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        for d0, d1 in ((4.2, a), (b, 13.55)): lamina(P, [S(d, z, e) for d, z in ((d0, .55), (d1, .55), (d1, .985), (d0, .985))], 'blanco', X)
        for d0, d1 in ((a-1.95, a-.22), (b+.22, b+1.95)): lamina(P, [S(d, z, e) for d, z in rr((d0, 1.60), (d1, 2.03), .04, 2)], 'azul', X)
# ================= COCHES =================
VZ = (2.04, 2.76); tira = lambda a, b, n, h=.07: [(a+(b-a)*i/n+h/2, a+(b-a)*(i+1)/n-h/2, *VZ) for i in range(n)]; W2, H2 = (-1.0, -.53, .53, 1.0), .222; FOSO = [(.14, 11.6, 1), (16.75, 17.61, -1)]
def puerta(d): return (d, .66, .80, 3.08, 1, (.20, 1.92, 2.82), 'blanco')
def coche(t, L, e1, bandas, pu, **k):
    d = dict(E1=e1, E2=L-e1, piv=(-e1, L-e1), sec=sec, za=1.10, zb=3.10, zt=3.66, ini=.13, fin=L-.13, radio=.445, emp=(2.50, 2.70), bogie=(lambda P: u.bogie(P, 2.50, .445, False), lambda P: u.bogie(P, 2.70, .445, True)), gap=1.98, zgap=.98, zs=1.27, zc=3.42, ze=1.04, int0=.25, r_ven=.05, r_pu=.08, marco='goma', onda=3, paredes=False, corre=1.36, extra=comunes, pu=pu, rej=(), techo_=[]); ven = [q for a, b, n in bandas for q in tira(a+.05, b-.05, n)]; d['ven'] = (ven, ven); d['banda'] = [(a, b, 2.00, 2.80) for a, b, n in bandas]; d.update(k); return u.Coche(t, **d)
F = lambda a, b, n, g=0: (a, b, n, W2, 'asiento', g, H2); BI = [(.45, 7.9, 4), (9.85, 17.3, 4)]; CI = [6.0125, 9.70, 15.4125]; RT = [('v', 2.2, 0), ('r', 3.3, 11), ('v', 5.7, 0)]; mas = lambda k, R: [(t, c+k, n) for t, c, n in R]
COCHES = [coche('A1', LE, E1, [(4.0, 12.75, 5), (14.6, 22.4, 4)], [puerta(13.7)], piv=(-PE/2, PE/2), bogies=(1, 2), ini=D, motor=True, cabina=True, int0=3.95, morro=M, vidrios=dict(luna='hueco', faro='hueco', alto='hueco', marca='nada'), mando=1.78, zcab=1.55, punta='blanco', extra=extraE, cortes=[9.24, 14.48, 20.425], rej=(2, 5), techo_=mas(3.6, RT)+mas(14.6, RT), letras=[('renfe', 4.5, 1.77), ('md', 5.02, 1.587), ('renfe', 12.2, 1.77), ('m_A1', 4.55, 1.085)], filas=[F(4.3, 12.6, 9), F(14.9, 21.0, 6)], mamparas=[(12.75, .40, 'mampara'), (14.65, .40, 'mampara'), (21.2, .40, 'mampara')]),
 coche('A4', LI, LI/2, BI, [puerta(LI/2)], sec=sec4, bogies=(2,), motor=True, extra=extraA4, pantos=[(12.6, 3.88, False, False)], cortes=CI, rej=(1, 7), techo_=mas(.9, RT), letras=[('renfe', 1.1, 1.77), ('md', 1.62, 1.587), ('m_A4', 11.2, 1.085)], filas=[F(.9, 7.8, 7), F(9.95, 16.85, 7)], mamparas=[(7.95, .40, 'mampara'), (9.8, .40, 'mampara')]),
 coche('A3', LI, LI/2, BI, [puerta(LI/2)], bogies=(), extra=extraA3, cortes=CI, rej=(), zs=.79, techo_=mas(.9, RT)+mas(8.95, RT), letras=[('renfe', 1.1, 1.77), ('md', 1.62, 1.587), ('m_A3', 11.2, 1.085)], filas=[F(2.4, 5.4, 3), F(10.9, 14.9, 4)], mamparas=[(7.95, .40, 'mampara'), (9.8, .40, 'mampara')], muebles=[((-1.36, .26, .79), (1.36, 2.2, 1.27), 'suelo'), ((-1.36, LI-2.2, .79), (1.36, LI-.26, 1.27), 'suelo'), ((-1.38, 5.6, .79), (.10, 7.6, 2.95), 'mampara')])]
INFO = {'A1': ('Coche extremo con cabina', 38, 60), 'A4': ('Motor intermedio con pantógrafo', 32, 56), 'A3': ('Remolque intermedio de piso bajo, con aseo adaptado', 32, 28)}
FORMA = [('A1', 0), ('A4', 0), ('A3', 0), ('A4', 1), ('A1', 1)]
DATOS = dict(id='renfe_449', nombre='Serie 449', tipo='unidad_electrica', articulada=True, servicio=['media_distancia'], potencia_kw=2400, esfuerzo_arranque_kn=170, velocidad_max_kmh=160, ancho_variable=False, unidades_acoplables_max=3, notas='CAF, Media Distancia. Publicado por Renfe: 98,97 m, 172 t, 2 400 kW, 160 km/h, 260 plazas y una de silla de ruedas, coches intermedios de 17,75 m y 17,40 m entre pivotes en los extremos; la longitud del coche extremo es lo que falta hasta el total. El esfuerzo de arranque es el publicado en Vía Libre. El reparto de masas entre coches es supuesto. Los dos últimos coches van girados 180°.')
R9, R5 = (1500, 900), (1900, 420)
VISTAS = {'tres_cuartos': ((-8.2, -7.0, 2.2), (-.2, 4.6, 1.95), 36, R9, FORMA[:2], 0), 'morro': ((-3.9, -4.0, 2.0), (-.1, 1.3, 1.7), 36, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.0), (0, 0, 2.05), 135, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.4, -4.4, 7.0), (0, 3.4, 2.4), 34, R9, FORMA[:1], 0), 'o_extremo': ((-60, 11.4, 2.15), (0, 11.4, 2.15), 23.6, R5, FORMA[:1], 0), 'o_cabina': ((-60, 3.2, 2.15), (0, 3.2, 2.15), 7.4, (1500, 960), FORMA[:1], 0), 'o_a4': ((-60, 8.875, 2.2), (0, 8.875, 2.2), 20.4, R5, FORMA[1:3], 0), 'o_a3': ((-60, 8.875, 2.2), (0, 8.875, 2.2), 20.4, R5, FORMA[2:4], 0), 'o_tren': ((-130, 49.5, 2.2), (0, 49.5, 2.2), 101, (1900, 130), FORMA, 0),
 'puertas': ((-5.6, 9.6, 2.2), (-1.0, 14.0, 1.7), 32, R9, FORMA[:2], 1), 'interior': ((-4.6, 8.0, 2.9), (-.2, 10.8, 2.1), 34, R9, FORMA[:1], 0), 'bogie': ((-5.2, 21.0, 1.1), (-1.0, 23.0, .8), 34, R9, FORMA[:2], 0), 'techo': ((-8, 26, 9.5), (0, 36.5, 3.4), 34, R9, FORMA[:3], 0), 'tren': ((-26, -20, 8), (0, 22, .5), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_449', dict(DATOS), INFO, [('Unidad de cinco coches', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_449', 2.94, lambda c: 3.86 if c.t == 'A4' else 4.265)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
