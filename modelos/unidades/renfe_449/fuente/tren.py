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
# Todo lo del frente va en medidas de frente (x, z), sacadas de las fotos de Vía Libre en las que la 449 y la 599 posan juntas
DIESEL = False                                                          # la 599 lo pone a True: su mascara es recta, los faros van en marcos atornillados y la tapa no lleva contorno negro
red = lambda p, r, n=5: [(a, b) for _, a, b in u.redonda([('f', *q) for q in p], r, n)]; rect = lambda x0, x1, z0, z1, r, n=5: red([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (0, r, r, 0) if x0 == 0 else r, n)
LIN = u.lineas_de(SEC_, D, ANCHO, ALTO, BAJO, CINTA, .75, suelo=.52); M0 = u.Morro(D, LIN)
LG = (1.18, .47, 1.44) if DIESEL else (1.12, .445, 1.36)                 # logotipo de la tapa: ancho, alto y centro
LUZ = NS(marco=(.500, .972, 1.805, 2.200, .080), boca=red([(.608, 1.888), (.868, 1.888), (.892, 2.118), (.590, 2.118)], .045), foco=(.735, 2.002, .104)) if DIESEL else NS(marco=(.535, .905, 1.850, 2.185, .085), boca=red([(.572, 1.886), (.868, 1.886), (.872, 2.150), (.568, 2.150)], .062), foco=(.716, 2.016, .108))
ALTA = NS(marco=(.43, 3.645, 3.915), boca=rect(0, .335, 3.690, 3.868, .075), x=.135) if DIESEL else NS(marco=(.56, 3.640, 3.935), boca=rect(0, .285, 3.690, 3.885, .085), x=.128)
AL = .915 if DIESEL else .885; VIDRIO = red([(0, 2.475), (AL-.035, 2.475), (AL-.05, 3.555), (0, 3.565)], (0, .035, .035, 0), 3)
REG = {k: u.frontal(M0, q) for k, q in dict(luna=VIDRIO, faro=LUZ.boca, alto=ALTA.boca).items()}; REG['marca'] = u.marca(M0, *LG)
aa = lambda v, k=430: np.clip(v*k+.5, 0, 1)
def caja_(X, Z, x0, x1, z0, z1, r): a, b = np.abs(X-(x0+x1)/2)-((x1-x0)/2-r), np.abs(Z-(z0+z1)/2)-((z1-z0)/2-r); return r-np.hypot(np.maximum(a, 0), np.maximum(b, 0))-np.minimum(np.maximum(a, b), 0)          # > 0 dentro
def pintura(X, D_, Z, A):
    c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .26, np.float32); n = A.C['negro']; g = lambda e, w: aa(w-np.abs(e))
    # ---- bandas: caen desde la caja hasta los bloques y vuelven a salir en la tapa, en sonrisa en la 449 y rectas en la 599
    b = (-.23 if DIESEL else -.31)*np.clip(2.3-D_, 0, 1.9); b = b if DIESEL else b+.15*np.clip(X/.965, 0, 1)**2*(D_ < .75); en = np.where(D_ > 1.12, 1., aa((1.12 if DIESEL else .955)-X)*(D_ < 1.0))
    for z0, z1, k in ((1.425, 1.495, 'naranja'), (1.235, 1.352, 'franja')) if DIESEL else ((1.42, 1.51, 'naranja'), (1.21, 1.35, 'franja')):
        z0, z1 = (np.where(D_ > 1.05, v, w) for v, w in ((1.42 if k == 'naranja' else 1.20, z0), (1.53 if k == 'naranja' else 1.38, z1))); c = mix(c, A.C[k], np.minimum(aa(Z-z0-b), aa(z1+b-Z))*en)
    # ---- mascara gris
    xm, rb, zm = (1.035, .055, 1.785) if DIESEL else (1.0, .17, 1.77); g1, g2 = xm-X, np.minimum(Z-3.655, (D_-1.9)*1.5); h = np.clip(.5+.5*(g1-g2)/.30, 0, 1); m = g2*(1-h)+g1*h+.30*h*(1-h); e = np.hypot(np.maximum(X-xm+rb, 0), np.maximum(zm+rb-Z, 0))-rb          # sus lados se abren en curva hasta el borde del techo
    q = aa(m)*aa(np.where(Z < 1.98, -e, 1.))*aa(D_-.2); c = mix(c, A.C['techo'], q); r = r+.12*q; ar = Z > 1.7
    # ---- marcos: luna, faros y foco alto
    for m in (caja_(X, Z, -2, AL, 2.430, 3.598, .05), caja_(X, Z, *LUZ.marco), caja_(X, Z, -ALTA.marco[0], *ALTA.marco, .065) if DIESEL else (1-np.hypot(X/ALTA.marco[0], (Z-3.7875)/.1475))*.147): m = aa(m)*ar; c = mix(c, n, m); r = r*(1-m)+.30*m
    # ---- registro del centro, con la camara
    if DIESEL: a = np.abs(X); k = np.where(a < .455, np.abs(Z-(1.822+.36*a*a)), 9)-.004; m = np.minimum(k, np.where((Z > 1.895) & (Z < 2.225), np.abs(a-.455), 9)); c = mix(c, n, np.maximum(aa(.0045-np.where(k < m+1e-6, np.maximum(k, 0), 9)), aa(.0035-m)*.6)); c = mix(c, n, g(Z-2.225, .0025)*(a < .455)*.6); k = caja_(X, Z, -.115, .115, 1.852, 1.995, .045); c = mix(c, c*.82, g(k, .005))
    else: k = (1-np.hypot(X/.385, (Z-2.015)/.170))*.17; c = mix(c, n, g(k, .0032)*.75)
    m = aa(.052-np.hypot(X, Z-1.935))*ar; c = mix(c, (48, 14, 18), m)
    # ---- tapa del enganche
    if DIESEL: c = mix(c, c*.55, g(caja_(X, Z, -1.12, 1.12, -1, 1.765, .30), .0028)*(D_ < 1.1)); m = aa(caja_(X, Z, -.085, .085, .30, .735, .080)); c = mix(c, n, m*(D_ < .6)*(Z < .8))
    else: c = mix(c, n, g(caja_(X, Z, -.965, .965, -1, 1.735, .25), .0115)*(D_ < 1.0))
    return c, r
caja = lambda a, b, c, d: z_((a, c), (b, c), (b, d), (a, d))
M = u.Morro(D, LIN, REG, pintura, [(z_((2.39, 2.40), (2.82, 2.40), (2.82, 2.84), (2.53, 2.84), (2.39, 2.68)), True, 3), (z_((2.95, .30), (2.95, 1.5), (2.95, 3.0)), False, 4)]+([(u.frontal(M0, [(1.04, 2.27)], 0)+z_((1.22, 2.10), (1.37, 1.80), (1.44, 1.35), (1.46, .85), (1.44, .32)), False, 3, True)] if DIESEL else []))
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
txt = lambda t, k=.62, col='#33373b', **o: (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b=o.get('b', 'Sans-Regular')))
def r_caf(im, D_, e): texto(im, 3, im.height*.82, 'CAF', im.height*.60, '#23272b', an=1.1)
def r_panel(im, D_, e): D_.rounded_rectangle((0, 0, im.width-1, im.height-1), 8, fill=(16, 18, 21)); texto(im, im.width/2, im.height*.66, 'MÁLAGA', im.height*.38, '#e08a2a', centro=True)
def r_dest(im, D_, e): D_.rectangle((0, 0, im.width, im.height), fill=(17, 19, 21)); texto(im, im.width/2, im.height*.70, 'MALAGA  MD', im.height*.44, '#e2503a', centro=True)
def r_silla(im, D_, e):
    w, h = im.size; D_.rectangle((0, 0, w, h), fill=(36, 84, 160)); b = (240, 242, 244); D_.ellipse((w*.40, h*.10, w*.54, h*.24), fill=b); D_.line([(w*.47, h*.26), (w*.49, h*.54), (w*.70, h*.54), (w*.78, h*.80)], fill=b, width=int(w*.08)); D_.arc((w*.22, h*.42, w*.66, h*.88), 40, 270, fill=b, width=int(w*.07))
ROT = {'renfe': (.66, .26, 'blanco', 420, r_renfe), 'renfeg': (LG[0], LG[1], 'blanco', 420, lambda im, D_, e: at.renfe(im, .03*e, .02*e, im.width-.06*e, (im.width-.06*e)/at.LOGO_AN, '#8f3f8b' if DIESEL else MO)), 'md': (.80, .09, 'blanco', 480, txt('Media Distancia', .74, '#9a9ea2')), 'caf': (.27, .12, 'blanco', 420, r_caf), 'panel': (.62, .17, 'blanco', 420, r_panel), 'dest': (1.10, .20, 'blanco', 420, r_dest), 'silla': (.22, .22, 'blanco', 420, r_silla), 'm_A1': (1.42, .10, 'blanco', 420, txt('96  71  9  449  001 - 7')), 'm_A4': (1.42, .10, 'blanco', 420, txt('96  71  9  449  201 - 3')), 'm_A3': (1.42, .10, 'blanco', 420, txt('96  71  7  449  101 - 7'))}
A = at.Atlas('T_449', SAL, [(1.42, 1.53, 'naranja'), (1.20, 1.38, 'franja'), (0, .98, 'faldon')], ROT, z=(.25, 3.50), limpio=(1.80, 'blanco'), lineas=[(.98, 3, -.9)], techo='techo', zonas={'morro': (2400, 2100, lambda A, w, h: M.pinta(A, w, h))},
    pal={'naranja': (NA, .28, 0), 'franja': (MO, .28, 0), 'blanco': ('#e7e6e0', .26, 0), 'faldon': ('#565c5e', .55, 0), 'techo': ('#4f5b5b', .5, .05), 'azul': ('#171c20', .12, 0), 'asiento': ('#2f5c86', .85, 0), 'interior': ('#e2dcc6', .6, 0), 'mampara': ('#e2dcc6', .5, 0), 'suelo': ('#b5a98d', .8, 0), 'mesa': ('#cfc8b2', .6, 0), 'cubeta': ('#c3c6c4', .3, .15)})
u.preparar(A); V, lamina, sin, cos, pi, rr, marco, r269 = u.V, u.lamina, u.sin, u.cos, u.pi, u.rr, u.marco, u.r269
# ================= PIEZAS PROPIAS =================
VCAB = ((3.27, 2.42), (3.50, 2.96))                                      # luna de la puerta de la cabina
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
def tapas(c):
    """tapas del faldon entre c.fal[0] y c.fal[1]: numero, donde empieza, ancho y si es de quitar (las de debajo de las puertas y la ultima junta, no)"""
    a, b = c.fal; n = int(round((b-a)/1.55)); w = (b-a)/n; return [(i, a+i*w, w, i < n and not any(abs(a+i*w+w/2-p[0]) < 1.2 and p[2] < .9 for p in c.pu)) for i in range(n+1)]
def pintado(c):
    """rotulos y placas que van enrasados en la chapa del coche c. Lo devuelve ya puesto"""
    pl, ro = [], [(k, d, z, 0) for k, d, z in c.letras]
    for p in c.pu: a = 1 if p[0] < c.L/2 else -1; ro += [('panel', p[0]-a*1.12, c.zpanel, 0)]+([('silla', p[0]+a*1.04, 1.815, 0)] if c.silla else [])
    for i, d, w, tapa in tapas(c): pl += [(0, [(d-.004, .30), (d+.004, .30), (d+.004, .97), (d-.004, .97)], 'negro', 1)]+([(0, rr((d+.16, .50), (d+w-.16, .82), .04, 3), 'negro', 1)] if tapa and i in c.rej else [])
    if c.morro:                                                         # el blanco baja tras el morro hasta el bogie; puerta de la cabina, solo en el lado derecho
        f, d = u.aro(rr((3.08, 1.0), (3.74, 3.16), .08, 4), -.004, .006); q = c.piv[0]+c.E1-c.gap; pl += [(0, [(c.ini, .27), (q, .27), (q, .985), (c.ini, .985)], 'blanco'), (-1, f, 'negro', 1), (-1, d, '#lado', 1), (-1, rr((3.15, 2.33), (3.62, 3.06), .03, 2), 'azul'), (-1, rr(*VCAB, .03, 2), 'vidrio', 1)]
    c.placas, c.rotulos, c.enrasado = pl+list(c.placas), ro, True; return c
def comunes(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; L = c.L; ex = bool(c.morro)
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        if d2:
            for p in c.pu: P.box(S(p[0]-.62, p[2]-.10, -.05), S(p[0]+.62, p[2]-.03, .035), 'amarillo', .008 if d1 else 0)
            for i, d, w, tapa in tapas(c):                                # tapas del faldon, con sus cierres
                if tapa:
                    if d1: [P.box(S(d+k*w-.05, .86, -.01), S(d+k*w+.05, .90, .006), 'negro', 0) for k in (.2, .8)]
                    if i in c.rej:
                        T = lambda e, z, k=0.: S(e, z, k); m = int((w-.4)/(.06 if d1 else .2)); [lamina(P, [T(d+.2+(w-.4)*(j+.1)/m, .52, .006), T(d+.2+(w-.4)*(j+.55)/m, .52, .006), T(d+.2+(w-.4)*(j+.55)/m, .80, .010), T(d+.2+(w-.4)*(j+.1)/m, .80, .010)], 'faldon', X) for j in range(m)]
    carena(P, Y, c.techo_)
    if d2:
        for e, d in ((1, c.ini), (-1, c.fin)):                          # junta: mangueras y tirantes
            if ex and e > 0: continue
            [P.tube([(s*.55, Y(d), 3.55), (s*.60, Y(d-e*.06), 3.40), (s*.62, Y(d-e*(abs(d-(0 if e > 0 else L))-.03)), 3.38)], .022, 6, 'cable', bend=.05) for s in (1, -1)]
def extraE(o):
    comunes(o); P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2; B = V((0, -c.E1, 0)); esp = lambda v, s: V((s*v[0], v[1], v[2])); W = lambda t, d, a: M.param([(t, d, a)]); pt = lambda t, d, a, s=1, h=0.: esp(M(*W(t, d, a).T)[0]+M.normal(*W(t, d, a).T)[0]*h, s)+B
    for s in (1, -1):                                                   # absorbedores de choque: bloques de cantos redondos que salen a cada lado de la tapa
        n = 5 if d1 else 2 if d2 else 1; esq = [(1.36, 1.28), (1.445, .80), (1.425, .235), (.945, .135), (.90, .75), (1.0, 1.28)]; ct = [(a_, b_) for _, a_, b_ in u.redonda([('f', a_, b_) for a_, b_ in esq], (0, .3, .13, .07, .1, 0), n)] if d2 else esq; m = (sum(a_ for a_, _ in ct)/len(ct), .75); k = lambda e: [V((s*(m[0]+(a_-m[0])*(1-e/.26)), Y(m[1]+(b_-m[1])*(1-e/.58)), 0)) for a_, b_ in ct]
        P.loft([[q+V((0, 0, z0)) for q in k(e)] for z0, e in (tuple((z+.14, e) for z, e in ((.600, .060), (.612, .028), (.635, .008), (.675, 0), (1.035, 0), (1.075, .008), (1.098, .028), (1.110, .060))) if d1 else ((.75, .04), (.79, 0), (1.20, 0), (1.24, .04)))], 'blanco')
        t = [V((s*x, Y(d), z)) for x, d, z in ((1.39, .26, .77), (.98, .17, .77), (.98, .80, .77), (1.38, .98, .77))]; q = [V((s*x, Y(d), z)) for x, d, z in ((1.02, .34, .46), (.98, .30, .46), (.98, .70, .46), (1.06, .74, .46))]; P.loft([q, t], 'blanco') if d2 else None          # la cuna que lo une a la chapa por debajo
    u.pon_marca(o, M, 'renfeg', *LG); fr = lambda x, z, h=0.: (lambda w: esp(M(*w)[0]+M.normal(*w)[0]*h, 1 if x >= 0 else -1)+B)(M.param(u.frontal(M0, [(abs(x), z)], 0)).T)
    for s in (1, -1) if not d2 else (): x, z, g = LUZ.foco; u.foco_led(P, fr(s*x, z, .012), (0, -.9, .42), g); u.optica(P, fr(s*ALTA.x, 3.785, .012), (0, -.8, .6), .085, 'optica')
    if not d2: return
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z))
        u.cubeta(P, M, [('f', *q) for q in LUZ.boca], lambda x, z, k, s=s: fr(s*x, z, k), .13, 'cubeta'); x, z, g = LUZ.foco; u.foco_led(P, fr(s*x, z, -.062), (0, -.93, .36), g)          # faro: cubeta clara y un solo foco de LED, blanco o rojo segun vaya en cabeza o en cola
        u.optica(P, fr(s*ALTA.x, 3.787, -.014), fr(0, 3.787, .1)-fr(0, 3.787)+V((0, -.03, 0)), .086)
        if DIESEL and d1:                                               # tornillos del marco
            x0, x1, z0, z1, _ = LUZ.marco
            for a, b in [(x0+.05+(x1-x0-.10)*k/2, z) for k in range(3) for z in (z0+.028, z1-.028)]+[(x, z0+.11+(z1-z0-.22)*k) for k in (0, 1) for x in (x0+.028, x1-.028)]: q = fr(s*a, b); P.lathe(q, (fr(s*a, b, .1)-q).normalized(), [(.0095, -.002), (.0095, .003), (0, .006)], 6, 'inox')
        if s < 0:                                                       # puerta de la cabina, solo en el lado derecho, con pasamanos
            marco(P, rr(*VCAB, .03, 2), S, -.004, .012, -.002, .008, 'goma'); P.box(S(3.62, 1.94, 0), S(3.69, 2.00, .022), 'inox', 0); P.box((s*1.10, Y(3.08), .48), (s*1.40, Y(3.66), .51), 'hierro', 0)
            for d in (3.80,): P.tube([S(d, 1.20, 0), S(d, 1.20, .05), S(d, 2.45, .05), S(d, 2.45, 0)], .014, 7 if d1 else 5, 'inox', bend=.03)
    u.cubeta(P, M, [('f', *q) for q in ALTA.boca], fr, .11, 'negro', entera=True); q = fr(0, 1.935); P.lathe(q, (fr(0, 1.935, .1)-q).normalized(), [(.066, -.01), (.066, .006), (.056, .010), (.050, .002)], 18, 'techo', False)          # caja del foco alto y aro de la camara
    # ---- tapa del enganche: hueco y tirador rojo
    a, b, c_ = ((.0, .66, .01), (.01, .62, .035), (.075, .44, .06)) if DIESEL else ((.19, .735, -.02), (.215, .70, .025), (.36, .47, .10)); q = lambda t: fr(t[0], t[1], t[2]); P.tube([q(a), q(b), q(c_)], .017, 7 if d1 else 5, 'rojo_p', bend=.03)
    if not DIESEL: P.loft([[fr(x, z, h) for x, z in ((.118, .668), (.262, .668), (.262, .805), (.118, .805))] for h in (-.01, .012)], 'negro')
    # ---- parabrisas: letrero de destino, limpiaparabrisas
    a, b = pt('x', 1.80, 0, 1, -.06), pt('x', 1.94, 0, 1, -.06); up = (b-a).normalized(); nn = V((0, -up.z, up.y)); nn = nn if nn.y < 0 else -nn; m = (a+b)/2; q = [m+V((x, 0, 0))+up*k for x, k in ((-.66, -.16), (.66, -.16), (.63, .10), (-.63, .10))]; lamina(P, q, 'negro', nn); u.r440.rotulo(P, 'dest', m+nn*.004, (1, 0, 0), up, nn)
    k = -1 if DIESEL else 1; f = lambda x, z, h: fr(k*x, z, h); P.box(fr(-.075, 2.30, -.02), fr(.075, 2.345, .05), 'negro', .01 if d1 else 0); a, b = (.56, 2.90), (.50, 3.20)          # limpiaparabrisas de dos brazos, del centro a un lado
    for e in (-.035, .035): P.cyl(f(e, 2.325, .0), f(e, 2.325, .07), .022, 8, 'negro'); P.tube([f(e, 2.325, .06), f(.27+e*.8, 2.62, .085), f(a[0]+e*.6, a[1]-e*.6, .055)], .012, 6, 'negro')
    P.tube([f(b[0], b[1], .020), f(*a, .032), f(.625, 2.56, .020)], .012, 5, 'goma'); P.box(f(a[0]-.03, a[1]-.04, .024), f(a[0]+.03, a[1]+.04, .062), 'negro', 0)
    u.quitapiedras(P, Y, [(0, .40), (.62, .45), (1.06, .74), (1.20, 1.9)], [(.33, 0), (.24, .02), (.17, .06)], 'faldon', 2.4)
    for d, h, r in ((3.6, .12, .04), (4.2, .08, .055)): P.cyl((0, Y(d), 4.2), (0, Y(d), 4.265+h), r, 10, 'blanco', r2=r*.6)
def extraA4(o):
    comunes(o); P, Y = o.P, o.Y
    if P.lv > 1: return
    for a, b, e in FOSO: K = [(x, z) for x, z in sec(P.lv) if z > 3.6]; q = [(s*x, z) for s, L in ((1, K), (-1, K[-2::-1])) for x, z in L]; f = lambda d, k: [(x*(1 if z < 3.7 else 1-.04*k), Y(d), 3.66+(z-3.66)*(1-k)-.012) for x, z in q]; P.loft([f(a, .55 if e < 0 else 0), f(a+(.30 if e < 0 else .001), 0), f(b-(.30 if e > 0 else .001), 0), f(b, .55 if e > 0 else 0)], 'techo')
    d = o.c.pantos[0][0]; [r269.aislador(P, s*.62, Y(k), .20, .06, 3.82, 3) for s in (1, -1) for k in (d+2.0, d+2.6)]
    P.tube([(.62, Y(d+.9), 4.0), (.62, Y(d+2.0), 4.06), (.62, Y(d+2.6), 4.06), (.62, Y(d+3.0), 3.9)], .024, 7, 'cable', bend=.08)
# ================= COCHES =================
VZ = (2.04, 2.76); tira = lambda a, b, n, h=.07: [(a+(b-a)*i/n+h/2, a+(b-a)*(i+1)/n-h/2, *VZ) for i in range(n)]; W2, H2 = (-1.0, -.53, .53, 1.0), .222; FOSO = [(.14, 11.6, 1), (16.75, 17.61, -1)]
def puerta(d): return (d, .66, .80, 3.08, 1, (.20, 1.92, 2.82), 'blanco')
def coche(t, L, e1, bandas, pu, **k):
    d = dict(E1=e1, E2=L-e1, piv=(-e1, L-e1), sec=sec, za=1.10, zb=3.10, zt=3.66, ini=.13, fin=L-.13, radio=.445, emp=(2.50, 2.70), bogie=(lambda P: u.bogie(P, 2.50, .445, False), lambda P: u.bogie(P, 2.70, .445, True)), gap=1.98, zgap=.98, zs=1.27, zc=3.42, ze=1.04, int0=.25, r_ven=.05, r_pu=.08, marco='goma', onda=3, paredes=False, corre=1.36, extra=comunes, pu=pu, rej=(), techo_=[], fal=(1.98, L-1.98), zpanel=2.93, silla=False); ven = [q for a, b, n in bandas for q in tira(a+.05, b-.05, n)]; d['ven'] = (ven, ven); d['banda'] = [(a, b, 2.00, 2.80) for a, b, n in bandas]; d.update(k); return pintado(u.Coche(t, **d))
F = lambda a, b, n, g=0: (a, b, n, W2, 'asiento', g, H2); BI = [(.45, 7.9, 4), (9.85, 17.3, 4)]; CI = [6.0125, 9.70, 15.4125]; RT = [('v', 2.2, 0), ('r', 3.3, 11), ('v', 5.7, 0)]; mas = lambda k, R: [(t, c+k, n) for t, c, n in R]
_a, _b = LI/2-.66, LI/2+.66; BAJO3 = [(0, [(a, .55), (b, .55), (b, .985), (a, .985)], 'blanco') for a, b in ((4.2, _a), (_b, 13.55))]+[(0, rr((a, 1.60), (b, 2.03), .04, 2), 'azul') for a, b in ((_a-1.95, _a-.22), (_b+.22, _b+1.95))]          # piso bajo: el blanco baja hasta el faldon y las ventanas de junto a la puerta son mas hondas
COCHES = [coche('A1', LE, E1, [(4.0, 12.75, 5), (14.6, 22.4, 4)], [puerta(13.7)], piv=(-PE/2, PE/2), bogies=(1, 2), ini=D, motor=True, cabina=True, int0=3.95, morro=M, vidrios=dict(luna='hueco', faro='hueco', alto='hueco', marca='nada'), mando=1.78, zcab=1.55, punta='blanco', extra=extraE, cortes=[9.24, 14.48, 20.425], fal=(7.44, LE-1.98), rej=(2, 5), techo_=mas(3.6, RT)+mas(14.6, RT), letras=[('renfe', 4.5, 1.77), ('md', 5.02, 1.587), ('renfe', 12.2, 1.77), ('m_A1', 4.55, 1.085)], filas=[F(4.3, 12.6, 9), F(14.9, 21.0, 6)], mamparas=[(12.75, .40, 'mampara'), (14.65, .40, 'mampara'), (21.2, .40, 'mampara')]),
 coche('A4', LI, LI/2, BI, [puerta(LI/2)], sec=sec4, bogies=(2,), motor=True, extra=extraA4, pantos=[(12.6, 3.88, False, False)], cortes=CI, rej=(1, 7), techo_=mas(.9, RT), letras=[('renfe', 1.1, 1.77), ('md', 1.62, 1.587), ('m_A4', 11.2, 1.085)], filas=[F(.9, 7.8, 7), F(9.95, 16.85, 7)], mamparas=[(7.95, .40, 'mampara'), (9.8, .40, 'mampara')]),
 coche('A3', LI, LI/2, BI, [puerta(LI/2)], bogies=(), silla=True, placas=BAJO3, cortes=CI, rej=(), zs=.79, techo_=mas(.9, RT)+mas(8.95, RT), letras=[('renfe', 1.1, 1.77), ('md', 1.62, 1.587), ('m_A3', 11.2, 1.085)], filas=[F(2.4, 5.4, 3), F(10.9, 14.9, 4)], mamparas=[(7.95, .40, 'mampara'), (9.8, .40, 'mampara')], muebles=[((-1.36, .26, .79), (1.36, 2.2, 1.27), 'suelo'), ((-1.36, LI-2.2, .79), (1.36, LI-.26, 1.27), 'suelo'), ((-1.38, 5.6, .79), (.10, 7.6, 2.95), 'mampara')])]
INFO = {'A1': ('Coche extremo con cabina', 38, 60), 'A4': ('Motor intermedio con pantógrafo', 32, 56), 'A3': ('Remolque intermedio de piso bajo, con aseo adaptado', 32, 28)}
FORMA = [('A1', 0), ('A4', 0), ('A3', 0), ('A4', 1), ('A1', 1)]
DATOS = dict(id='renfe_449', nombre='Serie 449', tipo='unidad_electrica', articulada=True, servicio=['media_distancia'], potencia_kw=2400, esfuerzo_arranque_kn=170, velocidad_max_kmh=160, ancho_variable=False, unidades_acoplables_max=3, notas='CAF, Media Distancia. Publicado por Renfe: 98,97 m, 172 t, 2 400 kW, 160 km/h, 260 plazas y una de silla de ruedas, coches intermedios de 17,75 m y 17,40 m entre pivotes en los extremos; la longitud del coche extremo es lo que falta hasta el total. El esfuerzo de arranque es el publicado en Vía Libre. El reparto de masas entre coches es supuesto. Los dos últimos coches van girados 180°.')
R9, R5 = (1500, 900), (1900, 420)
VISTAS = {'tres_cuartos': ((-8.2, -7.0, 2.2), (-.2, 4.6, 1.95), 36, R9, FORMA[:2], 0), 'morro': ((-3.9, -4.0, 2.0), (-.1, 1.3, 1.7), 36, R9, FORMA[:1], 0), 'frente': ((1.2, -22, 1.9), (0, 0, 2.12), 150, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.4, -4.4, 7.0), (0, 3.4, 2.4), 34, R9, FORMA[:1], 0), 'o_extremo': ((-60, 11.4, 2.15), (0, 11.4, 2.15), 23.6, R5, FORMA[:1], 0), 'o_cabina': ((-60, 3.2, 2.15), (0, 3.2, 2.15), 7.4, (1500, 960), FORMA[:1], 0), 'o_a4': ((-60, 8.875, 2.2), (0, 8.875, 2.2), 20.4, R5, FORMA[1:3], 0), 'o_a3': ((-60, 8.875, 2.2), (0, 8.875, 2.2), 20.4, R5, FORMA[2:4], 0), 'o_tren': ((-130, 49.5, 2.2), (0, 49.5, 2.2), 101, (1900, 130), FORMA, 0),
 'puertas': ((-5.6, 9.6, 2.2), (-1.0, 14.0, 1.7), 32, R9, FORMA[:2], 1), 'interior': ((-4.6, 8.0, 2.9), (-.2, 10.8, 2.1), 34, R9, FORMA[:1], 0), 'bogie': ((-5.2, 21.0, 1.1), (-1.0, 23.0, .8), 34, R9, FORMA[:2], 0), 'techo': ((-8, 26, 9.5), (0, 36.5, 3.4), 34, R9, FORMA[:3], 0), 'tren': ((-26, -20, 8), (0, 22, .5), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_449', dict(DATOS), INFO, [('Unidad de cinco coches', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_449', 2.94, lambda c: 3.86 if c.t == 'A4' else 4.265)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
