"""AVE serie 102 (Talgo 350 «Pato»): cabeza motriz M y remolques PE, B, P, C, H, T y TE. Datos, textura y geometria; el trabajo lo hace el molde comun de unidades.
Uso: python tren.py [textura] [modelo [coche...] [LODn...]] [verificar] [render [vista...]]   (con el modulo bpy)
Casi todas las cotas salen de los escaneos laterales de un 102 completo publicados por dllu en Wikimedia Commons (ver README). Distancias d desde la punta o el plano de enganche delantero."""
import os, sys, math, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, AQUI+'/../../comun')
import atlas as at, unidad as u; from atlas import rgb, mix, texto, poli
NS = u.NS; U = NS(nombre='Renfe_102', carpeta='modelos/unidades/renfe_102', sal=SAL)
LM, LE, LI, DX, D = 20.41, 13.89, 13.14, 3.25, 7.08                     # longitudes: publicadas, y la motriz es lo que falta hasta los 200 m; eje del rodal del extremo; largo del morro
MO, GR, PL = '#7a1f57', '#8d9196', '#93a3b1'                            # morado, gris y plata azulada
# ================= MORRO =================
f_ = lambda *p: (lambda d, q=u.PchipInterpolator(*zip(*p)): q(np.clip(d, p[0][0], p[-1][0])).astype(np.float32))
NEGRA = f_((2.95, 1.72), (4.1, 1.96), (5.1, 2.16), (5.8, 2.41), (6.4, 2.74), (6.93, 3.12)); CRESTA = f_((1.9, 1.99), (2.6, 2.13), (3.1, 2.24), (3.6, 2.35), (4.6, 2.53), (5.1, 2.72), (5.65, 3.04), (6.2, 3.38), (6.7, 3.66), (7.08, 3.73))
LINEAS = [
 [(0, 0, 1.05), (.06, 0, .92), (.2, 0, .80), (.4, 0, .72), (.62, 0, .66), (.9, 0, .50), (1.4, 0, .36), (2.2, 0, .32), (D, 0, .32)],
 [(0, 0, 1.06), (.06, .26, .93), (.2, .48, .82), (.4, .62, .745), (.62, .72, .69), (.9, .82, .56), (1.4, .94, .42), (2.2, 1.06, .35), (3.5, 1.17, .33), (D, 1.22, .33)],
 [(0, 0, 1.08), (.06, .32, 1.0), (.2, .58, .92), (.4, .78, .86), (.62, .90, .83), (.9, 1.0, .80), (1.4, 1.13, .78), (2.2, 1.27, .775), (3.5, 1.41, .77), (5, 1.46, .77), (D, 1.465, .77)],
 [(0, 0, 1.12), (.06, .36, 1.12), (.2, .63, 1.11), (.4, .82, 1.10), (.62, .94, 1.10), (.9, 1.05, 1.11), (1.4, 1.18, 1.13), (2.2, 1.31, 1.16), (3.5, 1.44, 1.18), (5, 1.478, 1.2), (D, 1.48, 1.2)],
 [(0, 0, 1.15), (.06, .34, 1.21), (.2, .59, 1.25), (.4, .78, 1.29), (.62, .90, 1.33), (.9, 1.01, 1.38), (1.4, 1.14, 1.47), (2.2, 1.27, 1.60), (3.1, 1.38, 1.76), (4.1, 1.45, 1.96), (5.1, 1.475, 2.17), (5.8, 1.48, 2.42), (6.4, 1.48, 2.75), (6.9, 1.48, 3.10), (D, 1.48, 3.22)],
 [(0, 0, 1.17), (.06, .25, 1.28), (.2, .45, 1.35), (.4, .60, 1.42), (.62, .70, 1.48), (.9, .79, 1.56), (1.4, .90, 1.70), (2.2, 1.02, 1.92), (3.1, 1.14, 2.17), (3.6, 1.19, 2.30), (4.6, 1.26, 2.50), (5.1, 1.28, 2.68), (5.65, 1.29, 3.0), (6.2, 1.27, 3.35), (6.7, 1.22, 3.64), (D, 1.20, 3.72)],
 [(0, 0, 1.18), (.06, .17, 1.305), (.2, .31, 1.395), (.4, .42, 1.475), (.62, .50, 1.545), (.9, .57, 1.635), (1.4, .66, 1.80), (2.2, .76, 2.01), (3.1, .92, 2.27), (3.6, 1.02, 2.42), (4.1, 1.06, 2.62), (4.6, 1.07, 2.87), (5.1, 1.06, 3.13), (5.65, 1.04, 3.42), (6.2, 1.02, 3.65), (6.7, 1.0, 3.80), (D, 1.0, 3.85)],
 [(0, 0, 1.195), (.06, .09, 1.325), (.2, .16, 1.415), (.4, .22, 1.505), (.62, .26, 1.58), (.9, .30, 1.685), (1.4, .35, 1.855), (2.2, .42, 2.06), (3.0, .52, 2.27), (3.23, .58, 2.37), (3.6, .70, 2.64), (4.1, .78, 3.02), (4.6, .78, 3.34), (5.1, .74, 3.58), (5.65, .70, 3.75), (6.2, .66, 3.88), (6.7, .62, 3.95), (D, .60, 3.98)],
 [(0, 0, 1.20), (.06, 0, 1.33), (.2, 0, 1.42), (.5, 0, 1.545), (1.03, 0, 1.74), (1.54, 0, 1.90), (2.05, 0, 2.03), (2.57, 0, 2.16), (3.0, 0, 2.29), (3.23, 0, 2.40), (3.6, 0, 2.74), (4.1, 0, 3.18), (4.62, 0, 3.53), (5.13, 0, 3.74), (5.65, 0, 3.87), (6.2, 0, 3.96), (6.7, 0, 4.01), (D, 0, 4.03)]]
z_ = lambda *p: [('z', d, z) for d, z in p]; x_ = lambda *p: [('x', d, x) for d, x in p]; G0 = 4.40
FARO = u.redonda(z_((.66, 1.485), (1.12, 1.665), (1.60, 1.80), (2.14, 1.625), (1.55, 1.505), (1.0, 1.42)), (.03, .5, .06, .05, .5, .3), 6); VENTANA = u.redonda(z_((3.80, 2.60), (4.25, 2.97), (4.74, 3.32), (5.13, 3.05), (4.62, 2.77), (4.10, 2.60)), (.06, .4, .10, .07, .3, .08), 6)
REG = dict(luna=u.redonda(x_((3.33, 0), (3.37, .60), (4.1, .715), (4.90, .60), (4.94, 0)), (0, .20, 1.2, .22, 0), 8), ventana=VENTANA, faro=FARO, luz=u.redonda(x_((5.10, 0), (5.105, .34), (5.355, .31), (5.36, 0)), (0, .06, .06, 0), 4), bogie=[('v', G0, 0)]+z_(*[(d, 1.0) for d in np.linspace(G0, D, 8)])+[('v', D, 0)])
CERCO = u.redonda(z_((3.42, 2.40), (4.25, 3.05), (4.95, 3.47), (5.44, 3.08), (4.67, 2.51)), (.06, .5, .14, .10, .4), 7); caja = lambda a, b, c, d: z_((a, c), (b, c), (b, d), (a, d))
def pintura(X, D_, Z, A):
    k = 460; aa = lambda v: np.clip(v*k+.5, 0, 1); c = np.broadcast_to(A.C['blanco'], X.shape+(3,)).copy(); r = np.full(X.shape, .28, np.float32); t = np.clip((D_-.2)/2.2, 0, 1); t = t*t*(3-2*t)
    xc = np.interp(D_, (1.25, 1.8, 2.4, 2.8, 3.05, 3.25), (0, .15, .38, .60, .84, 1.02)); c = mix(c, A.C['plata'], np.where(D_ < 3.05, aa((xc-X)*.8)*(Z > 1.5), aa(Z-CRESTA(D_))*np.maximum(aa((xc-X)*.8), D_ > 3.25))); a0, a1, b0, b1 = .90+.10*t, .985+.205*t, 1.045+.215*t, 1.075+.265*t
    c = mix(c, A.C['franja'], np.minimum(aa(Z-a0), aa(a1-Z))); c = mix(c, A.C['gris'], np.minimum(aa(Z-b0), aa(b1-Z))); q = aa(.77+.02*np.clip(1-D_, 0, 1)-Z)*aa(D_-.12); c = mix(c, A.C['faldon'], q); r = r+.25*q
    for f, a, b, g in ((NEGRA, 2.97, 6.93, .013),): c = mix(c, A.C['negro'], np.minimum(aa(g-np.abs(Z-f(D_))), np.minimum(aa(D_-a), aa(b-D_))))
    c = mix(c, A.C['negro'], np.minimum(aa(.012-np.abs(D_-6.93)), aa(Z-3.10))); c = mix(c, A.C['visor'], u.cv2.GaussianBlur((u.dentro(np.c_[D_.ravel(), Z.ravel()], [p[1:] for p in CERCO]).reshape(X.shape) & (X > .75)).astype(np.float32), (0, 0), 1.2)); return c, r
M = u.Morro(D, LINEAS, REG, pintura, [(caja(1.52, 2.42, 1.13, 1.48), True, 3), (z_((3.0, .35), (3.0, 1.0), (3.0, 1.7), (3.0, 2.0), (3.0, 2.27)), False, 6), (z_((.24, 1.40), (.62, 1.33), (.84, 1.10), (1.0, .80)), False, 4), (caja(3.17, 3.38, 1.13, 1.34), True, 3), (z_((5.93, 1.72), (5.93, 2.24), (6.38, 2.50), (6.46, 2.44), (6.46, 1.72)), True, 3)])
# ================= TEXTURA =================
def r_renfe(im, D_, e): at.renfe(im, 3, 3, im.width-6, im.height-6, MO)
def r_ave(im, D_, e):
    """rotulo AVE, con el pajaro sobre la V"""
    h = im.height; w = im.width; a = h*.46; az = '#3d6ea8'; texto(im, 0, h-3, 'A', a*.98, az, an=1.75); texto(im, w*.73, h-3, 'E', a*.98, az, an=1.45); c = w*.53
    for s in (1, -1): poli(im, [(c, h-2), (c+s*w*.07, h-2-a*.25), (c+s*w*.17, h-2-a), (c+s*w*.09, h-2-a)], az); poli(im, [(c, h*.62), (c+s*w*.05, h*.36), (c+s*w*.16, h*.10), (c+s*w*.23, h*.02), (c+s*w*.17, h*.24), (c+s*w*.08, h*.44)], '#2a5590' if s > 0 else '#4f86c0')
    poli(im, [(c, h*.80), (c-w*.03, h*.60), (c+w*.03, h*.60)], '#e2b13a')
txt = lambda t, k=.62, col='#33373b': (lambda im, D_, e: texto(im, 4, im.height*.78, t, im.height*k, col, b='Sans-Regular'))
def r_panel(im, D_, e): D_.rounded_rectangle((0, 0, im.width-1, im.height-1), 8, fill=(18, 20, 24)); texto(im, 8, im.height*.42, 'COCHE 4', im.height*.20, '#d0a040'); texto(im, 8, im.height*.80, 'AVE  MADRID', im.height*.20, '#d0a040')
def r_wifi(im, D_, e):
    w, h = im.size
    for r in (.42, .28, .14): D_.arc((w/2-r*w, h*.80-r*w, w/2+r*w, h*.80+r*w), 220, 320, fill=at.T_(rgb(MO)), width=max(2, int(w*.055)))
    D_.ellipse((w*.45, h*.70, w*.55, h*.70+w*.10), fill=at.T_(rgb(MO)))
MAT_ = {'M': '96 71 91-02 002-3', 'PE': '90 71 71-02 101-3', 'B': '90 71 71-02 201-1', 'P': '90 71 71-02 301-9', 'C': '90 71 71-02 401-7', 'H': '90 71 71-02 501-4', 'T': '90 71 7-102 601-2', 'TE': '90 71 7-102 701-0'}
ROT = {'renfe': (2.58, 1.02, 'blanco', 330, r_renfe), 'ave': (1.42, .64, 'blanco', 330, r_ave), 'renfe2': (.74, .285, 'blanco', 420, r_renfe), 'ave2': (.36, .155, 'blanco', 480, r_ave), 'wifi': (.26, .24, 'blanco', 400, r_wifi), 'panel': (.48, .24, 'blanco', 420, r_panel), 'talgo': (.30, .12, 'blanco', 480, txt('Talgo', .5, '#3d6ea8')), 'num': (.16, .13, 'blanco', 480, txt('01', .6, '#3d6ea8')), **{'m_'+k: (1.05, .10, 'blanco', 420, txt(v)) for k, v in MAT_.items()}}
A = at.Atlas('T_102', SAL, [(1.0, 1.19, 'franja'), (1.26, 1.34, 'gris'), (0, .775, 'faldon')], ROT, z=(.28, 3.75), limpio=(1.47, 'blanco'), lineas=[(3.22, 2, -.5)], techo='techo', zonas={'morro': (2700, 1750, lambda A, w, h: M.pinta(A, w, h))},
    pal={'franja': (MO, .30, 0), 'gris': (GR, .32, 0), 'plata': ('#90a1ae', .26, .35), 'blanco': ('#e6e5e1', .28, 0), 'faldon': ('#4b4e51', .6, 0), 'azul': ('#262c36', .18, 0), 'asiento': ('#2f4a78', .85, 0), 'asiento1': ('#6b4a3a', .7, 0)})
# ================= COCHES =================
u.preparar(A); sys.modules['morro'] = mo = type(sys)('morro'); mo.PANOS = mo.LIN = {}; mo.linea = mo.arista = None; m130 = u.cargar('m130', AQUI+'/../../renfe_130/fuente/modelo.py'); V, lamina, sin, cos, pi = u.V, u.lamina, u.sin, u.cos, u.pi          # del 130 salen el rodal y su eje
def secM(lv): q = [(1.22, .33), (1.40, .52), (1.465, .77), (1.48, 1.0), (1.48, 1.2), (1.48, 3.22), (1.34, 3.47), (1.20, 3.72), (1.0, 3.85), (.60, 3.98), (.30, 4.02), (0, 4.03)]; return q if lv < 2 else [q[i] for i in (0, 2, 3, 4, 5, 7, 9, 11)]
def secR(lv): return [(1.26, .32), (1.40, .55), (1.44, .70), (1.462, .86), (1.471, .95)]+[(x, z) for x, z, _ in m130.alto_r(lv)]
def rejilla(o, s, a, b, z0, z1, paso, col='negro'):
    """rejilla de lamas verticales enrasada"""
    S = lambda d, z, k=0.: V((s*(o.xz(z)+k), o.Y(d), z)); lamina(o.P, [S(a, z0, .002), S(b, z0, .002), S(b, z1, .002), S(a, z1, .002)], 'negro', (s, 0, 0))
    if o.P.lv < 2:
        n = max(2, int((b-a)/paso)); u.marco(o.P, [(a, z0), (b, z0), (b, z1), (a, z1)], S, -.004, .022, -.004, .008, col)
        for k in range(1, n): d = a+(b-a)*k/n; o.P.box(S(d-paso*.22, z0+.02, 0), S(d+paso*.22, z1-.02, .007), col, 0)
def cable(o, a, b, z):
    """linea de alta tension del techo, que salta de coche a coche"""
    P, Y, L = o.P, o.Y, o.c.L; P.tube([(0, Y(a), z), (0, Y(b), z)], .022, 7, 'cable')
    for d, e in ((a, -1), (b, 1)):
        if (e < 0 and a > 1) or P.lv > 1: continue
        en = 0 if e < 0 else L; y = lambda k: Y(en-e*k); P.box((-.12, min(y(.40), y(.70)), z-.07), (.12, max(y(.40), y(.70)), z+.03), 'visor', .01); m130.r269.aislador(P, 0, y(.55), .15, .055, z+.02, 3)
        P.tube([(0, y(.55), z+.16), (.03, y(.36), z+.25), (.05, y(.14), z+.19), (.05, y(.004), z+.17)], .028, 8, 'aislador', bend=.10)
def extraM(o):
    P, Y, c = o.P, o.Y, o.c; d1, d2 = P.lv == 0, P.lv < 2
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); rejilla(o, s, 14.72, 16.30, 2.26, 3.06, .045 if d1 else .12, 'lama')
        for k, d, z in (('renfe', 12.32, 2.46), ('ave', 13.55, 1.78)): u.r440.rotulo(P, k, S(d, z, (.0014 if d2 else .008)*(1 if k == 'renfe' else 2.2)), (0, s, 0), (0, 0, 1), X)
        if d2:                                                          # puerta de la cabina, enrasada, con sus pasamanos y el hueco del pie
            for a, b, z0, z1 in ((7.93, 8.59, 1.50, 3.17),): u.marco(P, u.rr((a, z0), (b, z1), .05, 3), S, -.004, .006, -.002, .0016, 'negro')
            for d in (7.78, 8.74): P.box(S(d-.075, 1.32, -.03), S(d+.075, 3.24, .0018), 'lama', 0); P.tube([S(d, 1.42, .0), S(d, 1.42, .045), S(d, 3.14, .045), S(d, 3.14, .0)], .016, 8 if d1 else 5, 'inox', bend=.03)
            for z in (2.32, 1.80): P.lathe(S(8.05, z, 0), X, [(.10, 0), (.10, .003), (0, .003)], 14, 'mampara'); P.box(S(8.0, z-.015, .003), S(8.16, z+.015, .03), 'inox', .004 if d1 else 0)
            q = u.rr((7.98, 1.09), (8.52, 1.27), .08, 4); lamina(P, [S(d, z, .003) for d, z in q], 'negro', X); P.box(S(8.09, 1.13, 0), S(8.41, 1.16, .025), 'acero', 0); P.box(S(7.18, 2.955, -.01), S(7.66, 3.05, .05), 'blanco', .02 if d1 else 0)          # estribo y camara
            for a, b in ((7.55, 8.05), (8.75, 14.75), (18.6, 20.1)): P.box(S(a, .775, -.03), S(b, .995, .006), 'blanco', 0); [P.box(S(d-.003, .78, -.01), S(d+.003, .99, .008), 'negro', 0) for d in np.arange(a+1.2, b-.3, 1.4)]
            u.r440.rotulo(P, 'm_M', S(14.05, .885, .0075), (0, s, 0), (0, 0, 1), X); u.r440.rotulo(P, 'talgo', S(9.05, .885, .0075), (0, s, 0), (0, 0, 1), X); u.r440.rotulo(P, 'num', S(6.2, 1.56, .004), (0, s, 0), (0, 0, 1), X)
            for b0 in (5.92, 16.92):                                    # amortiguadores de lazo, a la vista en el hueco
                for e in (1, -1): P.cyl((s*1.40, Y(b0+e*.22), .86), (s*1.40, Y(b0+e*.98), .88), .050, 12, 'amort'); P.cyl((s*1.40, Y(b0+e*.98), .88), (s*1.40, Y(b0+e*1.24), .885), .030, 8, 'acero'); P.box((s*1.30, Y(b0+e*1.30)-.10, .78), (s*1.45, Y(b0+e*1.30)+.10, .98), 'hierro', .01); P.box((s*1.30, Y(b0+e*.18)-.05, .80), (s*1.45, Y(b0+e*.18)+.05, .97), 'hierro', .01)
            for d, r, k in ((1.15, .085, 'optica'), (1.48, .10, 'optica')):          # opticas dentro del faro
                p = M(*M.param(z_((d, 1.565 if d < 1.3 else 1.63))).T)[0]; q = V((s*(p[0]-.10), Y(p[1]+.06), p[2]-.02)); n = V((s*.25, -.95, .12)).normalized(); u.optica(P, q, n, r)
            p, t, r = M.triangulos(.12 if d1 else .24); X3 = M(p[:, 0], p[:, 1]); N = M.normal(p[:, 0], p[:, 1])          # cuenco claro detras del cristal del faro
            for f, k in zip(t, r):
                if k == 'faro': lamina(P, [V((s*(X3[i][0]-N[i][0]*.20), X3[i][1]-c.E1+.05, X3[i][2]-N[i][2]*.16)) for i in f], 'mampara', V((s*N[f[0]][0], N[f[0]][1], N[f[0]][2])))
    if d2:                                                              # quitapiedras, gancho en la punta, limpiaparabrisas, antenas y registros del techo
        u.quitapiedras(P, Y, [(0, .50), (.36, .56), (.72, .82), (.96, 1.35), (1.04, 2.2)], [(.46, .04), (.44, 0), (.27, .02), (.21, .06), (.20, .12)], 'faldon', 2.7)
        P.cyl((0, Y(.04), 1.0), (0, Y(.01), 1.0), .03, 10, 'negro'); P.tube([(.05, Y(.10), .98), (.05, Y(.02), .95)], .018, 7, 'hierro')
        q = lambda x, d, h: V((0, -c.E1, 0))+V(M(*M.param(x_((d, abs(x)))).T)[0]*[1 if x >= 0 else -1, 1, 1])+V((0, -.6, .8))*h; P.tube([q(.05, 3.25, .03), q(.12, 3.6, .05), q(.30, 4.05, .045)], .014, 6, 'negro'); P.tube([q(.18, 3.55, .02), q(.30, 4.05, .03), q(.38, 4.45, .02)], .010, 5, 'goma')
        for x in (-.18, .18): u.optica(P, q(x, 5.22, -.012), (0, -.75, .60), .078)
        for d, h, r in ((7.2, .10, .05), (8.55, .07, .06), (9.85, .10, .05), (12.9, .07, .06)): P.cyl((0, Y(d), 4.0), (0, Y(d), 4.03+h), r, 10, 'blanco', r2=r*.7)
        P.box((-1.15, Y(c.fin-.02), .42), (1.15, Y(c.L-.03), .96), 'negro', .02 if d1 else 0); P.box((-.60, Y(13.2), 4.0), (.60, Y(15.1), 4.055), 'lama', .01); [P.box((-.52, Y(13.3+.16*k), 4.05), (.52, Y(13.39+.16*k), 4.062), 'negro', 0) for k in range(11 if d1 else 0)]
        for s in (1, -1): P.box((s*.92, Y(16.45), 3.80), (s*1.02, Y(20.1), 3.99), 'blanco', .02 if d1 else 0); [m130.r269.aislador(P, s*.55, Y(d), .17, .06, 4.0, 3) for d in (18.9, 19.5)]
        P.tube([(.55, Y(18.9), 4.19), (.55, Y(19.5), 4.19), (.20, Y(20.0), 4.12), (.06, Y(c.L)-.03, 3.98)], .026, 8, 'cable', bend=.10)
def extraR(o):
    P, Y, c, t = o.P, o.Y, o.c, o.c.t; d1, d2 = P.lv == 0, P.lv < 2; ext = t in ('PE', 'TE'); ca = t == 'C'; oe = .0014 if d2 else .007
    for s in (1, -1):
        X = (s, 0, 0); S = lambda d, z, k=0.: V((s*(o.xz(z)+k), Y(d), z)); R = lambda k, d, z: u.r440.rotulo(P, k, S(d, z, oe if z > 1 else .007), (0, s, 0), (0, 0, 1), X); L = c.L-LI; v = 11.80 if ca else 5.15 if t == 'TE' else 10.0 if t == 'H' else 12.13+L
        if t == 'H': v = 2.95
        rejilla(o, s, v-.09, v+.09, 1.55 if ca else 1.62, 2.28 if ca else 2.34, .035 if d1 else .07, 'blanco' if ca else 'visor'); R('renfe2', 11.95+L-(.0 if not ca else -.48), 2.70); R('ave2', 12.16+L+(.0 if not ca else .48), 2.465); R('m_'+t, 11.9+L-(.0 if not ca else .10), .87)
        if t != 'TE': R('panel', .42, 2.22) if not ext else None; R('wifi', .50 if not ext else 3.4, 2.70)
        if d2:
            if t != 'PE': P.box(S(12.42+L-.003, .56, -.01), S(12.42+L+.003, 2.95, .0022), 'negro', 0) if not ca else None; P.lathe(S(.18, 1.77, 0), X, [(.055, 0), (.055, .004), (0, .005)], 14, 'mampara') if not ext else None
            for d, z in ((12.55+L, 2.88), (12.80+L, 2.88), (12.55+L, 1.28), (12.80+L, 1.28)): P.lathe(S(d, z, 0), X, [(.022, 0), (.022, .003), (0, .003)], 8, 'negro')
            for d in np.arange(1.6, c.L-1, 1.5): P.box(S(d-.002, .56, -.01), S(d+.002, .69, .0025), 'negro', 0)
            for d in (2.0, 11.4+L): P.box(S(d-.07, .40, -.05), S(d+.07, .54, .003), 'negro', 0)          # apoyos de gato
    ZC = 3.365; a = .7 if not ext else 7.9; cable(o, a, c.L-.7, ZC+.03)
    if ca:                                                              # cupula de la antena del satelite
        P.box((-.75, Y(5.25), 3.30), (.75, Y(6.55), 3.44), 'blanco', .02 if d1 else 0); r = [(.66, 0), (.67, .10), (.60, .20), (.42, .28), (.2, .315), (0, .32)]; P.lathe((0, Y(5.95), 3.42), (0, 0, 1), r if d2 else r[::2]+[r[-1]], 28, 'blanco'); P.box((-.35, Y(6.5), 3.30), (.35, Y(7.0), 3.56), 'lama', .02 if d1 else 0)
        for d in ((8.3, 9.7, 11.2) if d2 else ()): P.box((-.20, Y(d-.15), 3.33), (.20, Y(d+.15), 3.42), 'lama', 0)
    if ext:                                                             # carenado que baja del techo de la motriz al de los coches
        lv = P.lv; se = secM(lv); ks = [q for q in se if q[1] >= 3.2]; zr = lambda x: float(np.interp(abs(x), [q[0] for q in secR(0)[4:]][::-1], [q[1] for q in secR(0)[4:]][::-1])); ds = {0: [.17, .30, 1.4, 2.8, 4.2, 5.0, 5.5, 5.9, 6.3, 6.7, 7.1, 7.4, 7.65, 7.85], 1: [.17, 2.5, 5.0, 5.8, 6.6, 7.3, 7.85], 2: [.17, 5.0, 6.6, 7.85]}[lv]; F = []; base = lambda d: float(np.interp(d, (0, 4.95, 5.3, 7.85), (3.0, 3.0, 3.12, 3.37)))
        for d in ds:
            k = max(0., (d-5.0)/2.85); f = max(0., 1-k**1.9); w = 1-.30*k**2.2; ce = .10 if d == .17 else 0; fila = []
            for x, z in [(1.471, 3.0)]+ks: x2 = max(0, x*w-ce*(.3 if x < .2 else .7)); z0 = zr(x2); z2 = max(z0-.012, z0+(z-ce-3.365)*f+(3.365-z0)*f) if x < 1.45 else 3.0; fila.append((x2, Y(d), max(z2, min(base(d), z0-.012)) if x > 1.45 else z2))
            F.append(fila)
        F = np.array(F)
        for s in (1, -1): u.malla(o.C, F*[s, 1, 1], lambda i, j, p: A.uv_coche(1.0+i, 2.6+.2*min(1, j/3)) if j < 3 else A.sw('blanco' if j < 5 else 'techo'))
        q = [tuple(p) for p in F[0]]; lamina(P, q+[(-x, y, z) for x, y, z in q[-2::-1]], 'visor', (0, -1, 0))
        u.fuelle(P, Y(.17), Y(0), [(1.18, .95), (1.18, 3.2), (1.05, 3.55), (.80, 3.72), (0, 3.78)])
        if d1: [P.box((-.80, Y(d-.004), F[1][:, 2].max()-.03), (.80, Y(d+.004), 4.034), 'negro', 0) for d in (1.45, 5.0)]
VZ = (1.575, 2.35); vv = lambda *q, z=VZ: [(a, b, *z) for a, b in q]; PUE = [(1.44, .54, .70, 2.97, 1, (.19, 1.60, 2.36))]; BA = lambda a, b: (a, b, 1.54, 2.38)
_t = vv((3.0, 4.5), (4.85, 6.35), (6.70, 8.20), (8.53, 10.03), (10.40, 11.88)); _c = vv((4.20, 5.77), (6.13, 7.70), (8.05, 9.63), (10.0, 11.57), z=(1.95, 2.72)); W2, W1 = (-.99, -.51, .51, .99), (-.95, .41, .97)
def coche(t, L, e1, **k):
    d = dict(E1=e1, E2=L-e1, piv=(DX-e1 if t in ('PE', 'TE') else -e1, L-e1), sec=secR, za=.95, zb=2.85, zt=2.97, ini=.12 if t not in ('PE', 'TE') else .17, fin=L-.12, unico=True, radio=.44, bogie=m130.rodal, eje=lambda P: m130.eje(P, False), gap=.60, zgap=.86, zs=.756, zc=3.08, pu=PUE, int0=.30, extra=extraR, r_ven=.11, marco='visor', bogies=(2,), corre=1.12, ze=1.0); d.update(k); return u.Coche(t, **d)
sill = lambda d0, d1, n, X, c, e, h: [(d0, d1, n, X, c, e, h)]; vent = lambda v, **k: dict(ven=(v, v), **k)
COCHES = [u.Coche('M', E1=11.42, E2=LM-11.42, piv=(-5.5, 5.5), sec=secM, za=1.2, zb=3.22, zt=3.72, ini=D, fin=LM-.20, motor=True, cabina=True, radio=.52, emp=2.65, bogie=lambda P: u.bogie(P, 2.65, .52, True), gap=1.52, zgap=1.0, cortes=[13.6], morro=M, vidrios=dict(luna='hueco', ventana='hueco', faro='hueco', luz='hueco', bogie='nada'), mando=4.15, int0=None, zcab=1.80, zc=3.75, punta='blanco', pantos=[(17.35, 3.93, False, False)], extra=extraM),
 coche('PE', LE, (DX+LE)/2, bogies=(1, 2), **vent(vv((4.62, 5.66), (6.83, 8.33), (8.68, 10.18), (10.53, 12.03))), pu=[(1.02, .54, .70, 2.97, 1, (.19, 1.60, 2.40))], banda=BA(1.58, 13.35), cortes=[6.25], filas=sill(6.6, 13.0, 6, W1, 'asiento1', -1, .255)+sill(4.4, 5.9, 1, W1, 'asiento1', 0, .255), mamparas=[(4.2, .40, 'madera'), (6.3, .40, 'madera')]),
 coche('B', LI, LI/2, **vent(_t[:4]), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 10.4, 7, W1, 'asiento1', -1, .255), mamparas=[(2.75, .40, 'madera'), (10.7, .40, 'madera')]), coche('P', LI, LI/2, **vent(_t), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 12.2, 9, W1, 'asiento1', -1, .255), mamparas=[(2.75, .40, 'madera')]),
 coche('C', LI, LI/2, bogies=(), **vent(_c), banda=(4.08, 11.66, 1.925, 2.745), cortes=[5.95], mamparas=[(2.6, .40, 'madera')], muebles=[((-1.38, 3.1, .756), (-1.05, 7.9, 2.6), 'inox'), ((-.66, 3.3, .756), (-.24, 7.8, 1.80), 'madera'), ((-.72, 3.2, 1.80), (-.16, 7.9, 1.85), 'barra')]+[((s*1.06, a, 1.80), (s*1.38, b, 1.84), 'madera') for s, a, b in ((1, 2.9, 12.3), (-1, 8.6, 12.3))]+[((x-.02, y, .756), (x+.02, y+.04, 1.45), 'barra') for x in (.95, -.95) for y in (9.2, 10.4, 11.6)]+[((x-.16, y-.14, 1.45), (x+.16, y+.18, 1.52), 'asiento') for x in (.95, -.95) for y in (9.2, 10.4, 11.6)]),
 coche('H', LI, LI/2, **vent(vv((4.24, 5.74), (6.77, 8.25), (8.62, 10.10), (10.45, 11.95))), banda=BA(2.0, 12.42), cortes=[6.25], filas=sill(6.6, 12.2, 5, W2, 'asiento', -1, .225), mamparas=[(4.0, .45, 'madera')]), coche('T', LI, LI/2, **vent(_t), banda=BA(2.0, 12.42), cortes=[6.52], filas=sill(2.95, 12.2, 9, W2, 'asiento', 1, .225), mamparas=[(2.75, .40, 'madera')]),
 coche('TE', LE, (DX+LE)/2, bogies=(1, 2), **vent(vv((5.43, 6.93), (7.32, 8.80), (9.13, 10.62), (10.98, 12.47))), pu=[], banda=BA(.85, 13.35), cortes=[7.12], filas=sill(5.2, 12.9, 7, W2, 'asiento', 1, .225), mamparas=[(5.0, .40, 'madera')])]
INFO = {'M': ('Cabeza motriz, con un pantógrafo', 68, 0), 'PE': ('Remolque extremo, Club, con sala de reuniones', 17, 24), 'B': ('Remolque intermedio, Club', 15, 21), 'P': ('Remolque intermedio, Preferente', 15, 26), 'C': ('Cafetería', 14, 0), 'H': ('Remolque intermedio, Turista, con plazas para sillas de ruedas', 15, 21), 'T': ('Remolque intermedio, Turista', 15, 36), 'TE': ('Remolque extremo, Turista', 16, 30)}
FORMA = [('M', 0), ('PE', 0), ('B', 0), ('P', 0), ('P', 0), ('P', 0), ('C', 0), ('H', 1)]+[('T', 1)]*4+[('TE', 1), ('M', 1)]
DATOS = dict(id='renfe_102', nombre='AVE serie 102', tipo='unidad_electrica', articulada=True, servicio=['alta_velocidad'], potencia_kw=8000, esfuerzo_arranque_kn=200, velocidad_max_kmh=330, ancho_variable=False, unidades_acoplables_max=2, notas='Talgo 350, «Pato». Publicado: 200 m, 8 000 kW, 200 kN, velocidad de proyecto de 330 km/h (circula a 300) y 316 plazas; aquí la preferente con cocina lleva las mismas 26 que las otras dos. Longitudes de los remolques publicadas; la de la motriz es lo que falta hasta los 200 m. El reparto de masas es supuesto. De la cafetería hacia atrás, los coches van girados 180°. Solo circula en ancho internacional.')
C_ = 100.0; R9, R5 = (1500, 900), (1900, 420)
VISTAS = {'tres_cuartos': ((-8.4, -7.6, 2.3), (-.4, 4.6, 2.0), 36, R9, FORMA[:3], 0), 'o_motriz': ((-60, 10.2, 2.2), (0, 10.2, 2.2), 21.6, R5, FORMA[:1], 0), 'o_extremo': ((-60, LM+7, 2.2), (0, LM+7, 2.2), 21.6, R5, FORMA[:3], 0), 'o_cafeteria': ((-60, 13.1, 2.2), (0, 13.1, 2.2), 27.5, (1900, 380), [('P', 0), ('C', 0)], 0), 'o_turista': ((-60, 13.5, 2.2), (0, 13.5, 2.2), 28.5, (1900, 380), [('H', 1), ('T', 1)], 0),
 'morro': ((-4.6, -4.2, 2.5), (-.1, 2.9, 1.8), 34, R9, FORMA[:1], 0), 'frente': ((0, -30, 2.1), (0, 0, 2.1), 130, (1000, 950), FORMA[:1], 0), 'arriba': ((-6.8, -3.6, 7.5), (0, 4.0, 2.2), 34, R9, FORMA[:1], 0), 'cabina': ((-4.4, 2.2, 3.4), (-.4, 4.4, 2.8), 38, R9, FORMA[:1], 0), 'union': ((-8.6, 13.6, 4.4), (0, 22.4, 2.5), 32, R9, FORMA[:3], 0), 'puertas': ((-5.6, 30.8, 2.1), (-1.0, 35.4, 1.6), 32, R9, FORMA[:4], 1), 'bogie': ((-5.2, 3.0, 1.1), (-1.0, 5.9, .7), 38, R9, FORMA[:1], 0), 'tren': ((-36, -30, 11), (0, 34, 0), 34, (1900, 850), FORMA, 0)}
def main():
    a = sys.argv[1:]; todo = not a
    if todo or 'textura' in a: A.pintar()
    if todo or 'ficha' in a: u.ficha(U, COCHES, 'unidades/renfe_102', dict(DATOS), INFO, [('Tren de catorce', FORMA)])
    if todo or 'modelo' in a: u.generar(U, COCHES, a)
    if todo or 'verificar' in a: u.verificar(U, COCHES, 'unidades/renfe_102', lambda c: 2.96 if c.motor else 2.942, lambda c: 4.03 if c.t in ('M', 'PE', 'TE') else 3.365)
    if 'render' in a: u.vistas(U, COCHES, VISTAS, a)
if __name__ == '__main__': main()
