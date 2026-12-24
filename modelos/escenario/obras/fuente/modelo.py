"""Grandes obras del ferrocarril: viaductos, arco metalico, puente levadizo, boca de tunel en la ladera, galeria contra aludes, gran estacion con cubierta y estacion de pueblo.
Uso: python modelo.py [nombre | Prefijo*]...     Altura 0 = cabeza del carril; el tablero de los puentes queda a la cota del terreno (-0,70 m) y encima siguen los modulos de via."""
import importlib.util, os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../agua/comun')); from agu import *; import agu
nat.SALIDA, nat.PREFIJO, nat.NDATOS = kit.ESC, 'modelos/escenario', kit.DATOS
_e = importlib.util.spec_from_file_location('estacion_mod', os.path.join(kit.ESC, 'estacion', 'fuente', 'modelo.py')); est = importlib.util.module_from_spec(_e); _e.loader.exec_module(est)
S0, E, HA, AX = TIERRA, ENTREVIA, .68, ANDEN_X; SI, CR = '#d8ccb4', '#e6d8b4'; MODELOS = {}
def pon(n, fn, nombre, tipo, notas='', **k): MODELOS[n] = (fn, {'nombre': nombre, 'tipo': tipo, 'niveles': 3, **k, 'notas': notas})
DOS = ((1, 'vía única'), (2, 'vía doble'))

# ================= VIADUCTOS Y PUENTES =================
def viaducto_alto(vias, L=18., R=7.1, H=34.):
    def f(g):
        """arco de viaducto de piedra de 18 m, con pilas de 34 m que se ensanchan hacia abajo"""
        M = g.pieza('Viaducto'); lv = M.lv; xa, xb = -3.3, E*(vias-1)+3.3; zc = S0-1.5-R; zt = S0-.02; zb = S0-H; n = (24, 14, 8)[lv]; A = [pi*i/n for i in range(n+1)]; arco = [(L/2-R*cos(t), zc+R*sin(t)) for t in A]; ta = lambda z: max(0, (zc-z))*.030
        zs = [zb+(zc-zb)*i/(4, 2, 1)[lv] for i in range((5, 3, 2)[lv])]
        for x, s in ((xa, -1), (xb, 1)):
            c = [(0, zc), *arco, (L, zc), (L, zt), (0, zt)]; M.poli([(x, *q) for q in (c if s > 0 else c[::-1])], 'piedra', eje=(0, 1, 0)); o = [(L/2-(R+.75)*cos(t), zc+(R+.75)*sin(t)) for t in A]; xo = x+s*.08
            for i in range(n if lv < 2 else 0): q = [(xo, *arco[i]), (xo, *arco[i+1]), (xo, *o[i+1]), (xo, *o[i])]; M.cara(q if s > 0 else q[::-1], 'hormigon', SI); q = [(x, *o[i]), (x, *o[i+1]), (xo, *o[i+1]), (xo, *o[i])]; M.cara(q[::-1] if s > 0 else q, 'hormigon', SI); q = [(x, *arco[i]), (x, *arco[i+1]), (xo, *arco[i+1]), (xo, *arco[i])]; M.cara(q if s > 0 else q[::-1], 'hormigon', SI)
            M.caja((min(x, x+s*.42), 0, zt-.34), (max(x, x+s*.42), L, zt), 'hormigon', SI, eje=(0, 1, 0)); M.caja((min(x+s*.36, x), 0, zt), (max(x+s*.36, x), L, zt+1.0), 'piedra', caras='xXyYZ', eje=(0, 1, 0)); M.caja((min(x+s*.45, x-s*.06), 0, zt+1.0), (max(x+s*.45, x-s*.06), L, zt+1.16), 'hormigon', SI, eje=(0, 1, 0))
            for a, b in zip(zs, zs[1:]):                          # cara de fuera de las dos medias pilas
                for y0, sg in ((0, 1), (L, -1)): w = L/2-R; q = [(x+s*ta(a), y0, a), (x+s*ta(a), y0+sg*(w+ta(a)*.5), a), (x+s*ta(b), y0+sg*(w+ta(b)*.5), b), (x+s*ta(b), y0, b)]; M.cara(q if sg*s > 0 else q[::-1], 'piedra')
            if lv < 2: [M.caja((min(x-s*.1, x+s*.35), y0, zc-.1), (max(x-s*.1, x+s*.35), y1, zc+.28), 'hormigon', SI) for y0, y1 in ((0, L/2-R+.12), (L/2+R-.12, L))]
        M.n += 1
        for a, b in zip(arco, arco[1:]): M.cara([(xa, *a), (xa, *b), (xb, *b), (xb, *a)], 'piedra', eje=(1, 0, 0), nuevo=False)
        for a, b in zip(zs, zs[1:]):
            for y0, sg in ((0, 1), (L, -1)): w = L/2-R; q = [(xa-ta(a), y0+sg*(w+ta(a)*.5), a), (xb+ta(a), y0+sg*(w+ta(a)*.5), a), (xb+ta(b), y0+sg*(w+ta(b)*.5), b), (xa-ta(b), y0+sg*(w+ta(b)*.5), b)]; M.cara(q[::-1] if sg > 0 else q, 'piedra'); q = [(xa-ta(a), y0, a), (xb+ta(a), y0, a), (xb+ta(b), y0, b), (xa-ta(b), y0, b)]; M.cara(q if sg > 0 else q[::-1], 'piedra')
        M.cara([(xa, 0, zt), (xb, 0, zt), (xb, L, zt), (xa, L, zt)], 'grava', 'gris', mundo=True, eje=(0, 1, 0)); M.cara([(xa, 0, zc), (xb, 0, zc), (xb, 0, zt), (xa, 0, zt)], 'piedra'); M.cara([(xb, L, zc), (xa, L, zc), (xa, L, zt), (xb, L, zt)], 'piedra')
    return f
def viaducto_moderno(vias, L=40., H=34.):
    def f(g):
        """vano de hormigon de linea moderna: cajon de 3 m de canto y pila al principio"""
        M = g.pieza('Viaducto'); lv = M.lv; C = 'cemento'; m = E*(vias-1)/2; w = E*(vias-1)/2+3.6; z = S0-.02; P = [(-w, z), (-w, z-.35), (-w*.52, z-.75), (-w*.42, z-3.1), (w*.42, z-3.1), (w*.52, z-.75), (w, z-.35), (w, z)]; M.piel([[(m+x, y, q) for x, q in P] for y in (.03, L-.03)], 'hormigon', C)
        for s in (-1, 1): a, b = sorted((m+s*w, m+s*(w-.28))); M.caja((a, .03, z), (b, L-.03, z+.75), 'hormigon', C, eje=(0, 1, 0)); M.lv < 2 and M.barandilla([(m+s*(w-.14), .03, z+.75), (m+s*(w-.14), L-.03, z+.75)], .5, 'metal', 'galva', 2.5)
        q = lambda k, h, e=1.: [(m+x*k, y*e, h) for x, y in ((-w*.44, -.9), (-w*.36, -1.25), (w*.36, -1.25), (w*.44, -.9), (w*.44, .9), (w*.36, 1.25), (-w*.36, 1.25), (-w*.44, .9))]; M.piel([q(1.30, S0-H, 1.35), q(.86, z-9), q(.82, z-6.5), q(1.12, z-3.6, 1.1), q(1.12, z-3.12, 1.1)], 'hormigon', C)
        [M.caja((m+s*w*.25-.4, -.5, z-3.13), (m+s*w*.25+.4, .5, z-3.05), 'metal', 'negro') for s in (-1, 1)] if lv == 0 else None
    return f
def arco_metalico(vias, L=120., H=44.):
    def f(g):
        """gran arco de hierro en celosia con el tablero por encima, sobre un barranco"""
        M = g.pieza('Puente'); lv = M.lv; c = '#8a4a3c'; m = E*(vias-1)/2; w = E*(vias-1)/2+2.6; z0 = S0-.55; hv = 3.4; n = (40, 20, 10)[lv]; p = L/n; d = lv < 2
        M.caja((m-w-.6, 0, S0-.24), (m+w+.6, L, S0-.01), 'hormigon', None, eje=(0, 1, 0)); V_ = lambda a, b, e, ar=(1, 0, 0): M.viga(a, b, e, e, 'metal', c, ar)
        for s in (-1, 1):                                        # viga del tablero
            x = m+s*w; [V_((x, 0, z), (x, L, z), .42, (0, 0, 1)) for z in (z0-.2, z0-hv)]
            for i in range(n): a, b = ((z0-.2, z0-hv) if i % 2 else (z0-hv, z0-.2)); V_((x, i*p, a), (x, (i+1)*p, b), .20); d and V_((x, i*p, z0-.2), (x, i*p, z0-hv), .14)
            k = x+s*.75; M.cara([(min(k, x), 0, S0), (max(k, x), 0, S0), (max(k, x), L, S0), (min(k, x), L, S0)], 'rejilla', eje=(0, 1, 0)); M.cara([(min(k, x), L, S0-.05), (max(k, x), L, S0-.05), (max(k, x), 0, S0-.05), (min(k, x), 0, S0-.05)], 'rejilla', eje=(0, 1, 0)); M.barandilla([(k, 0, S0), (k, L, S0)], 1.05, 'metal', c, 3.)
        for i in range(0, n+1, 1 if lv == 0 else 2): V_((m-w, i*p, z0-hv), (m+w, i*p, z0-hv), .2, (0, 0, 1)); d and i < n and V_((m-w, i*p, z0-hv), (m+w, min(L, (i+2 if lv else i+1)*p), z0-hv), .12, (0, 0, 1))
        # arco: dos cordones, separados en el centro y juntos en los arranques; los planos se abren hacia abajo
        y0, y1 = 9., L-9.; zb, zk = S0-H+3., z0-hv-.9; N = (28, 16, 10)[lv]; T_ = [i/N for i in range(N+1)]; ex = lambda t: zb+(zk-zb)*(1-(2*t-1)**2); de = lambda t: .5+3.6*sin(pi*t)**.8; xw = lambda z: w-.1+(zk-z)*.115
        up = [(y0+(y1-y0)*t, ex(t)) for t in T_]; dn = [(y0+(y1-y0)*t+(.0 if abs(t-.5) < .01 else (1 if t < .5 else -1)*de(t)*.8*abs(2*t-1)), ex(t)-de(t)) for t in T_]
        for s in (-1, 1):
            P = [V((m+s*xw(z), y, z)) for y, z in up]; Q = [V((m+s*xw(z), y, z)) for y, z in dn]
            for C_ in (P, Q): [V_(a, b, .46) for a, b in zip(C_, C_[1:])]
            for i in range(N+1): V_(P[i], Q[i], .20); i < N and V_(P[i] if i < N/2 else P[i+1], Q[i+1] if i < N/2 else Q[i], .20)
        for C_ in (up, dn):
            for i in range(N+1):
                a, b = V((m-xw(C_[i][1]), *C_[i])), V((m+xw(C_[i][1]), *C_[i])); V_(a, b, .22, (0, 0, 1))
                if i < N and d: q = V((m+xw(C_[i+1][1]), *C_[i+1])); r = V((m-xw(C_[i+1][1]), *C_[i+1])); V_(a, q, .13, (0, 0, 1)); lv == 0 and V_(b, r, .13, (0, 0, 1))
        # torres de celosia: dos sobre el arco y dos en los arranques
        for y in (y0-1.5, 30., L-30., y1+1.5):
            t = (y-y0)/(y1-y0); zz = ex(t) if 0 < t < 1 else zb-.5; zt = z0-hv; k = max(2, round((zt-zz)/4.2)) if d else max(1, round((zt-zz)/9)); e = lambda z: (w-.1+(zt-z)*.115, 1.1+(zt-z)*.045)
            for i in range(k):
                a, b = zz+(zt-zz)*i/k, zz+(zt-zz)*(i+1)/k; (xa, ya), (xb, yb) = e(a), e(b); A = [V((m+sx*xa, y+sy*ya, a)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; B = [V((m+sx*xb, y+sy*yb, b)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                for j in range(4): V_(A[j], B[j], .34, (0, 1, 0)); q = (j+1) % 4; V_(B[j], B[q], .18, (0, 0, 1)); V_(A[j], B[q], .14, (0, 0, 1)); d and V_(A[q], B[j], .14, (0, 0, 1))
        for y, s in ((0, 1), (L, -1)):                          # macizos de silleria: arranque del arco y pila de acceso
            a, b = sorted((y+s*4.4, y+s*12.)); xx = xw(zb)+1.3; M.piel([[(m+sx*(xx+o), yy, z) for sx, yy in ((-1, a-o), (1, a-o), (1, b+o), (-1, b+o))] for z, o in ((S0-H-1, .5), (zb+.3, 0))], 'piedra'); M.caja((m-xx-.2, a-.2, zb+.3), (m+xx+.2, b+.2, zb+.7), 'hormigon', SI)
            a, b = sorted((y, y+s*2.2)); zz = [S0-H-1, S0-H*.6, S0-H*.3, z0-hv-.5]; M.piel([[(m+sx*(w+.9+(z0-hv-z)*.045), yy, z) for sx, yy in ((-1, a), (1, a), (1, b+(s > 0)*(z0-hv-z)*.02), (-1, b+(s > 0)*(z0-hv-z)*.02))] if s > 0 else [(m+sx*(w+.9+(z0-hv-z)*.045), yy, z) for sx, yy in ((-1, a-(z0-hv-z)*.02), (1, a-(z0-hv-z)*.02), (1, b), (-1, b))] for z in zz], 'piedra'); M.caja((m-w-1.1, a, z0-hv-.5), (m+w+1.1, b, z0-hv-.18), 'hormigon', SI)
    return f
def levadizo(vias, L=30.):
    def f(g):
        """puente que sube entero entre dos torres para dejar pasar barcos"""
        M, T = g.pieza('Torres'), g.pieza('Tablero', (0, 0, 0)); lv = M.lv; d = lv < 2; c = '#4d6a5c'; xa, xb = -3.5, E*(vias-1)+3.5; Ht = 24.; La = g.pieza('Lampara'); W = g.pieza('Ventanas')
        for y, s in ((-2.2, 1), (L+2.2, -1)):
            for x in (xa-1.1, xb+1.1):
                P = [(x+i*.75, y+j*1.7) for i in (-1, 1) for j in (-1, 1)]; [M.viga((*p, S0-1), (*p, Ht), .28, .28, 'metal', c) for p in P]; k = (6, 4, 2)[lv]; h = (Ht-S0)/k
                for i in range(k):
                    for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)): M.viga((*P[a], S0+i*h), (*P[b], S0+(i+1)*h), .14, .14, 'metal', c, (1, 0, 0)); M.viga((*P[a], S0+(i+1)*h), (*P[b], S0+(i+1)*h), .14, .14, 'metal', c)
                M.caja((x-1.3, y-2.3, S0-9), (x+1.3, y+2.3, S0-.1), 'piedra'); M.caja((x-1.45, y-2.45, S0-.4), (x+1.45, y+2.45, S0-.02), 'hormigon', SI)
                R = 1.15; M.torno((x-.25, y, Ht+1.3), (1, 0, 0), [(R*.3, -.05), (R, 0), (R, .5), (R*.3, .55)], 'metal', 'griso', 18); [M.viga((x+q*.55, y-1.4, Ht+.1), (x+q*.55, y, Ht+1.3), .16, .2, 'metal', c) for q in (-1, 1)]
            M.caja((xa-2.1, y-2., Ht), (xb+2.1, y+2., Ht+.25), 'metal', c); [M.barandilla([(xa-2, yy, Ht+.25), (xb+2, yy, Ht+.25)], 1., 'metal', c, 2.) for yy in (y-1.9, y+1.9)]; M.caja((xa, min(y, y+s*2.2), S0-.6), (xb, max(y, y+s*2.2)+(0 if s > 0 else 0), S0-.02), 'hormigon', None); M.caja((xa, min(y-s*2.2, y), S0-.6), (xb, max(y-s*2.2, y), S0-.02), 'hormigon', None)
            [La.caja((x-.12, y-.12, Ht+3.), (x+.12, y+.12, Ht+3.3), 'M_Foco_rojo') for x in (xa-1.1,)]; d and M.cil((xa-1.1, y, Ht+2.4), (xa-1.1, y, Ht+3.), .05, 'metal', c, n=6)
        Tc = g.pieza('Contrapesos', (0, 0, 0)); [Tc.caja((xa-1.65, y-.9, Ht-5.2), (xa-.55, y+.9, Ht-1.6), 'hormigon', 'cemento') or Tc.caja((xb+.55, y-.9, Ht-5.2), (xb+1.65, y+.9, Ht-1.6), 'hormigon', 'cemento') for y in (-2.2, L+2.2)]
        T.caja((xa+.3, .1, S0-.3), (xb-.3, L-.1, S0-.01), 'hormigon', None, eje=(0, 1, 0)); n = 6; p = (L-.2)/n; z0, z1 = S0-.55, 6.9
        for x in (xa, xb):
            T.perfil((x, .1, z0), (x, L-.1, z0), .5, .36, 'metal', c); T.perfil((x, .1+p, z1), (x, L-.1-p, z1), .4, .36, 'metal', c); N = [(.1+i*p, z0 if i % 2 == 0 else z1) for i in range(n+1)]; [T.perfil((x, *a), (x, *b), .3, .28, 'metal', c, (1, 0, 0)) for a, b in zip(N, N[1:])]; [T.viga((x, .1+i*p, z0), (x, .1+i*p, z1), .2, .2, 'metal', c) for i in range(1, n)]
            for y in (.35, L-.35): T.viga((x, y, z0), (x, y, z0+1.3), .3, .4, 'metal', c); q = x+(-1.1 if x == xa else 1.1); T.viga((x, y, z0+.3), (q, y, z0+.3), .3, .4, 'metal', c); d and M.cil((q, y, S0+.4), (q, y, Ht+1.3), .03, 'metal', 'gris', n=5)
        for i in range(n+1): T.perfil((xa, .1+i*p, z0), (xb, .1+i*p, z0), .5, .24, 'metal', c)
        for i in range(1, n): T.perfil((xa, .1+i*p, z1), (xb, .1+i*p, z1), .3, .2, 'metal', c); i < n-1 and T.viga((xa, .1+i*p, z1), (xb, .1+(i+1)*p, z1), .12, .1, 'metal', c)
        g.mueve('Tablero', 'Tablero_subir', [(0, (0, 0, 0)), (14, (0, 0, 14.))]); g.mueve('Contrapesos', 'Tablero_subir', [(0, (0, 0, 0)), (14, (0, 0, -14.))])
        # caseta del encargado, en la torre de entrada
        x0 = xb+2.6; caja_muros(M, x0, x0+3.2, -3.8, -.6, S0+3.2, S0+6.0, .15, 'chapa', 'crema', {'E': [(.4, 2.8, S0+4.2, S0+5.6)], 'S': [(.4, 2.8, S0+4.2, S0+5.6)], 'N': [(.4, 2.8, S0+4.2, S0+5.6)]}); [ventana(M, W, *LADO[k]((x0, x0+3.2, -3.8, -.6)), .4, 2.8, S0+4.2, S0+5.6, .15, 'verde', 3, 1) for k in 'ESN']; M.caja((x0-.3, -4.1, S0+6.0), (x0+3.5, -.3, S0+6.2), 'metal', 'verde'); M.caja((x0, -3.8, S0+3.0), (x0+3.2, -.6, S0+3.2), 'metal', c); [M.viga((x, y, S0-1), (x, y, S0+3.), .2, .2, 'metal', c) for x in (x0+.2, x0+3.) for y in (-3.6, -.8)]; peldanos(M, (x0+1.6, 5.6, S0), (x0+1.6, -.6, S0+3.2), .9, c=c, baranda=c)
    return f
for v, t in DOS:
    pon(f'Viaducto_Alto_{v}', viaducto_alto(v), f'Arco de viaducto alto de piedra, {t}', 'puente', 'Mide 18 m y se repite en recta. Baja 34 m: se hunde en el terreno lo que haga falta. Medidas supuestas.', vias=v, largo_m=18., hunde_m=35.); pon(f'Viaducto_Moderno_{v}', viaducto_moderno(v), f'Vano de viaducto de hormigón, {t}', 'puente', 'Mide 40 m, con la pila al principio, y se repite en recta. La última pila es la del vano siguiente o un estribo. Baja 34 m. Medidas supuestas.', vias=v, largo_m=40., hunde_m=35.)
    pon(f'Puente_Arco_{v}', arco_metalico(v), f'Gran arco de hierro de 120 m, {t}', 'puente', 'Para un valle hondo: necesita 45 m de altura bajo la vía. Es una pieza entera, sin repetir. Inspirado en los grandes puentes de hierro del siglo XIX, sin copiar ninguno.', vias=v, largo_m=120., hunde_m=46.); pon(f'Puente_Levadizo_{v}', levadizo(v), f'Puente levadizo, {t}', 'puente', 'El tramo central (30 m) sube 14 m con `Tablero_subir`: los módulos de vía de encima tienen que colgar de la pieza `Tablero`. Hay 4,4 m más de tablero fijo a cada lado. Medidas supuestas.', vias=v, largo_m=30., hunde_m=9.8, luces=['Lampara'], animaciones={'Tablero_subir': 14.0})

# ================= TUNEL Y GALERIA =================
def ladera(vias):
    base = est.tunel_boca(vias)
    def f(g):
        """la boca de tunel con el trozo de monte donde se abre"""
        base(g); M = g.pieza('Ladera'); M.ang = 50; lv = g.lv; _, m, R, zc = est.seccion(vias, 8); W = R+3.1; zt = zc+R+1.9; nx, ny = ((34, 16), (18, 8), (10, 4))[lv]; X = np.linspace(-24, 24, nx+1); X = np.array(sorted({*[round(x, 3) for x in X if abs(abs(x)-W) > .7], -W-.02, W+.02, -W+.4, W-.4})); P = []
        for j in range(ny+1):
            t = j/ny; fila = []
            for x in X:
                d = max(0., abs(x)-W); yf = 1.0-(1-math.exp(-d/5))*9; y = yf+(30-yf)*t**1.25; al = zt+9.5+3*sin(x*.13+1)-d*.18; q = rocas.olas(np.array([[x*.11, y*.11, 2.]]), 21, 1., 4)[0]; z = S0+(al-S0)*min(1, t*1.35)**.80+q*1.5*min(1, t*4)
                fila.append((m+x, y if d else max(y, .9), z if d else max(z, zt+.2)))
            P.append(fila)
        def tira(sel, tx):
            M.n += 1
            for A, B in zip(P, P[1:]):
                for i in range(len(A)-1):
                    q = [V(A[i]), V(A[i+1]), V(B[i+1]), V(B[i])]
                    for h in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                        n = (h[1]-h[0]).cross(h[2]-h[0])
                        if n.length < 1e-6 or (n.normalized().z > .60) != sel: continue
                        a = max(range(3), key=lambda k: abs(n[k])*(1, 1, 1.2)[k]); u = [(p.y/4, p.x/4) if a == 2 else (p.y/4, p.z/4) if a == 0 else (p.x/4, p.z/4) for p in h]; M._cara(h, u, tx, None)
        tira(True, 's_hierba'); tira(False, 's_granito'); r = np.random.default_rng(3)
        for sg in (-1, 1): L = [p[0 if sg < 0 else -1] for p in P]; c = [V(q) for q in L]+[V((L[-1][0], L[-1][1], S0-1.)), V((L[0][0], L[0][1], S0-1.))]; M.poli(c if sg < 0 else c[::-1], 's_granito', mundo=False)
        L = P[-1]; M.poli(([V(q) for q in L[::-1]]+[V((L[0][0], L[0][1], S0-1.)), V((L[-1][0], L[-1][1], S0-1.))])[::-1], 's_granito', mundo=False)
        for i in range(10): s = 1 if i % 2 else -1; t = r.uniform(.6, 1.9); piedra(M, 600+i, (t*1.3, t, t), (m+s*(W+r.uniform(2, 13)), r.uniform(-9.5, -5), S0), tope=2, giro=i*50)
    return f
def galeria(L=12.):
    def f(g):
        """galeria contra aludes: muro del lado del monte (x < 0), pilares al otro y tejado inclinado cubierto de tierra"""
        M, T = g.pieza('Galeria'), g.pieza('Tierra'); C = 'cemento'; Y = ys(L, g.lv, (2, 4, 12)); xa, xb = -3.4, 3.5; za, zb = 7.9, 6.75
        M.piel([[(x, y, z) for x, z in ((xa-.7, S0-.6), (xa, S0-.6), (xa, za-.55), (xb+.9, zb-.55), (xb+.9, zb), (xa-.7, za))] for y in (0, L)], 'hormigon', C); banda(M, [[(xa+.001, y, S0-.02), (xb+.9, y, S0-.02)] for y in (0, L)], 's_rambla') if 0 else None
        for y in (1.5, 4.5, 7.5, 10.5): M.piel([[(xb+a, y+b, z) for a, b in ((-.05, -.35), (.7, -.35), (.7, .35), (-.05, .35))] for z in (S0-.6, zb-.5)], 'hormigon', C)
        M.caja((xb-.1, 0, zb-1.05), (xb+.8, L, zb-.5), 'hormigon', C, eje=(0, 1, 0)); M.caja((xb-.05, 0, S0-.6), (xb+.75, L, S0+.55), 'hormigon', C, eje=(0, 1, 0)); M.lv < 2 and M.cil((xa+.08, 0, 2.), (xa+.08, L, 2.), .04, 'metal', 'negro', n=6)
        P = [[(xb+.88, y, zb+.02), (xb+.7, y, zb+.42+.05*onda(y, L, 3)), (1.2+.3*onda(y, L, 4), y, zb+1.0+.12*onda(y, L, 5)), (-1.6, y, za+.55+.14*onda(y, L, 6)), (xa-.7, y, za+1.5+.18*onda(y, L, 7)), (xa-4.2, y, za+3.4+.2*onda(y, L, 8))][::-1] for y in Y]; banda(T, P, 's_hierba'); banda(T, [[(xa-4.2, y, S0-.6), (xa-4.2, y, za+3.4+.2*onda(y, L, 8))] for y in Y], 's_tierra')
        for i in (0, -1): p = [V(q) for q in P[i]]; q = [V((xa-4.2, Y[i], S0-.6)), V((xa-.7, Y[i], S0-.6)), V((xa-.7, Y[i], za)), V((xb+.9, Y[i], zb))]+p[::-1]; T.poli(q if i == 0 else q[::-1], 's_tierra', eje=(1, 0, 0))
    return f
for v, t in DOS: pon(f'Tunel_Montana_{v}', ladera(v), f'Boca de túnel en la ladera, {t}', 'tunel', 'La boca de siempre con un trozo de monte de 48 × 40 m alrededor, para fundirlo con el terreno. Detrás siguen los `Tunel_Tramo`.', vias=v, hunde_m=1.8)
pon('Galeria_Aludes', galeria(), 'Galería contra aludes', 'tunel', 'El monte queda a la izquierda (−X). Se repite cada 12 m y se dobla. Cabe la catenaria.', vias=1, largo_m=12., doblable=True, hunde_m=1.4)

# ================= ESTACIONES =================
VX = [0, 9., 13.5, 22.5, 27., 36.]; CX0, CX1 = -5.3, 41.3; ZC, ZK = 7.6, 21.5         # vias, apoyos y alturas de la gran cubierta
def boveda(t, k=0.): a = pi*(1-t); cx, r, h = (CX0+CX1)/2, (CX1-CX0)/2-k, ZK-ZC-k; return cx+r*cos(a), ZC+h*max(0, sin(a))**.86
def cubierta(L=12.):
    def f(g):
        """un tramo de la gran cubierta: arcos de celosia de hierro cada 12 m, correas y cristal en el centro"""
        M, C, La = g.pieza('Cubierta'), g.pieza('Cristales'), g.pieza('Lampara'); lv = g.lv; c = '#54685f'; n = (32, 20, 12)[lv]; T = [i/n for i in range(n+1)]; O = [boveda(t) for t in T]; I = [boveda(t, .9+.5*sin(pi*t)) for t in T]; y = L/2
        for A in (O, I): [M.viga((a[0], y, a[1]), (b[0], y, b[1]), .22, .20, 'metal', c, (0, 1, 0)) for a, b in zip(A, A[1:])]
        for i in range(n): M.viga((O[i][0], y, O[i][1]), (I[i][0], y, I[i][1]), .10, .10, 'metal', c, (0, 1, 0)); a, b = (O[i], I[i+1]) if i % 2 else (I[i], O[i+1]); M.viga((a[0], y, a[1]), (b[0], y, b[1]), .09, .09, 'metal', c, (0, 1, 0))
        for i in range(0, n+1, 2 if lv < 2 else 3): M.viga((O[i][0], 0, O[i][1]+.04), (O[i][0], L, O[i][1]+.04), .12, .20, 'metal', c)
        P = [boveda(t, -.16) for t in T]; Q = [boveda(t, -.10) for t in T]
        for i in range(n):
            t = (i+.5)/n; vid = .30 < t < .70 or .12 < t < .20 or .80 < t < .88; a, b, a_, b_ = P[i], P[i+1], Q[i], Q[i+1]; q = [(a[0], 0, a[1]), (a[0], L, a[1]), (b[0], L, b[1]), (b[0], 0, b[1])]; r = [(a_[0], 0, a_[1]), (b_[0], 0, b_[1]), (b_[0], L, b_[1]), (a_[0], L, a_[1])]; s = lambda q, up: q if ((V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])).z > 0) == up else q[::-1]
            if vid: C.cara(s(q, True), 'M_Cristal'); C.cara(s(r, False), 'M_Cristal'); lv == 0 and [M.viga((a[0], yy, a[1]), (b[0], yy, b[1]), .05, .06, 'metal', c, (0, 1, 0)) for yy in (0, 2, 4, 8, 10)]
            else: M.cara(s(q, True), 'chapa', 'galva', eje=(b[0]-a[0], 0, b[1]-a[1])); M.cara(s(r, False), 'chapa', '#c9c3b2', eje=(b[0]-a[0], 0, b[1]-a[1]))
        for x, s in ((CX0, 1), (CX1, -1)):                       # columnas de fundicion, con sus cartabones
            M.torno((x, y, S0-.3), (0, 0, 1), [(.42, 0), (.42, HA-S0+.9), (.30, HA-S0+1.05), (.22, HA-S0+1.3), (.20, ZC-S0-.6), (.34, ZC-S0-.2), (.34, ZC-S0+.35)], 'metal', c, 14); M.viga((x, 0, ZC+.02), (x, L, ZC+.02), .30, .55, 'metal', c); d = [(x, y+k*(.2+1.9*sin(pi/2*i/5)), ZC-2.1*cos(pi/2*i/5)-.2) for k in (1,) for i in range(6)]; [M.tubo([(x, y+k*(.2+1.9*sin(pi/2*i/4)), ZC-.25-2.0*cos(pi/2*i/4)) for i in range(5)], .06, 'metal', c, 6) for k in (-1, 1)] if lv < 2 else None
        for x in (4.5, 18., 31.5): M.cil((x, y, 9.4), (x, y, boveda((x-CX0)/(CX1-CX0), .9)[1]+.5), .02, 'metal', 'griso', n=4); pantalla(M, La, (x, y, 9.3), .45, 'verde')
    return f
pon('Cubierta_Estacion', cubierta(), 'Gran cubierta de estación, 12 m', 'estacion', 'Cubre seis vías (en x = 0, 9, 13,5, 22,5, 27 y 36 m) con andenes centrales entre las parejas a 9 m y uno lateral a cada lado. Se repite en recta. Cabe la catenaria. Medidas supuestas.', lado='derecha', largo_m=12., vias_x_m=VX, luces=['Lampara'], hunde_m=1.2)
def testero(g):
    """cierre de cristal de un extremo de la cubierta, abierto por debajo para los trenes. Mira a -y"""
    M, C = g.pieza('Testero'), g.pieza('Cristales'); lv = g.lv; c = '#54685f'; n = (32, 20, 12)[lv]; O = [boveda(i/n) for i in range(n+1)]; zb = 8.6; [M.viga((a[0], 0, a[1]), (b[0], 0, b[1]), .35, .35, 'metal', c, (0, 1, 0)) for a, b in zip(O, O[1:])]; p = [(x, z) for x, z in O if z > zb+.05]; x0, x1 = p[0][0], p[-1][0]; q = [(x0, 0, zb)]+[(x1, 0, zb)]+[(x, 0, z) for x, z in p[::-1]]; C.poli(q, 'M_Cristal'); C.poli([(x, .05, z) for x, _, z in q[::-1]], 'M_Cristal')
    M.viga((CX0-.2, 0, zb), (CX1+.2, 0, zb), .3, .6, 'metal', c); xs = np.arange(CX0+2.33, CX1-1, 2.33 if lv < 2 else 6.99)
    zz = lambda x: ZC+(ZK-ZC)*max(0, 1-((x-18)/((CX1-CX0)/2))**2)**.43
    for x in xs: zz(x) > zb+.3 and M.viga((x, 0, zb), (x, 0, zz(x)), .12, .16, 'metal', c, (0, 1, 0))
    for z in (11.2, 13.8, 16.4, 19.): k = (CX1-CX0)/2*math.sqrt(max(0, 1-((z-ZC)/(ZK-ZC))**(2/.86))); M.viga((18-k, 0, z), (18+k, 0, z), .10, .12, 'metal', c)
    [M.torno((x, 0, S0-.3), (0, 0, 1), [(.42, 0), (.42, HA-S0+.9), (.22, HA-S0+1.3), (.20, ZC-S0-.4), (.34, ZC-S0+.3)], 'metal', c, 14) for x in (CX0, CX1)]; n = M.lados(28); [M.poli([(18+1.5*cos(2*pi*i/n), y, 12.5+1.5*sin(2*pi*i/n)) for i in range(n)][::s], 'metal', 'blanco') for y, s in ((-.28, 1), (.28, -1))]; M.torno((18, -.24, 12.5), (0, 1, 0), [(1.62, 0), (1.62, .48)], 'metal', c, 28)
    for yy, s in ((-.30, 1), (.30, -1)):
        for h, l, w, a in (('h', .85, .12, .9), ('m', 1.25, .08, -.6)): d = V((sin(a)*s, 0, cos(a))); M.viga(V((18, yy, 12.5))-d*.2, V((18, yy, 12.5))+d*l, w, .02, 'metal', 'negro', (0, 1, 0))
pon('Testero_Estacion', testero, 'Cierre de la gran cubierta', 'estacion', 'Uno en cada extremo; el del final se gira 180° con el origen en la última vía (x = 36). Deja 8,3 m libres para los trenes.', lado='derecha', vias_x_m=VX, hunde_m=1.2)
def arcada(M, W, k, b, us, z0, r, h, t='hormigon', c=SI, puerta=False, fondo=.05):
    """huecos en arco pegados a una fachada: cristal, marco de piedra y montantes"""
    a, u = LADO[k](b); a, u = V((*a, 0)), V((*u, 0)); n = V((u.y, -u.x, 0)); m = (12, 8, 5)[M.lv]
    for uu in us:
        P = lambda x, z, o: a+u*(uu+x)+Z*z+n*o; ar = [(-r*cos(pi*i/m), z0+h+r*sin(pi*i/m)) for i in range(m+1)]; q = [(-r, z0), (r, z0)]+ar[::-1]; W.poli([P(x, z, .03) for x, z in q], 'M_Ventana'); e = .32
        ou = [(-(r+e)*cos(pi*i/m), z0+h+(r+e)*sin(pi*i/m)) for i in range(m+1)]; S = [(-r, z0), *ar[1:-1], (r, z0)]; S = [(-r, z0)]+ar+[(r, z0)]; O = [(-r-e, z0)]+ou+[(r+e, z0)]; M.n += 1
        for (p, q_), (s, w) in zip(zip(S, S[1:]), zip(O, O[1:])): M.cara([P(*p, .14), P(*q_, .14), P(*w, .14), P(*s, .14)][::-1] if 0 else [P(*s, .14), P(*p, .14), P(*q_, .14), P(*w, .14)], t, c, nuevo=False); M.cara([P(*p, .03), P(*q_, .03), P(*q_, .14), P(*p, .14)], t, c, nuevo=False); M.lv < 2 and M.cara([P(*w, 0), P(*s, 0), P(*s, .14), P(*w, .14)], t, c, nuevo=False)
        if M.lv < 2: [M.viga(P(x, z0, .06), P(x, z0+h+math.sqrt(r*r-x*x)-.02, .06), .07, .05, 'madera', 'marron', n) for x in (-r/3, r/3)]; [M.viga(P(-r, z, .06), P(r, z, .06), .07, .05, 'madera', 'marron', n) for z in ((z0+h, z0+h*.5) if not puerta else (z0+h, z0+2.6))]
        if puerta: M.cara([P(-r, z0, .05), P(r, z0, .05), P(r, z0+2.55, .05), P(-r, z0+2.55, .05)], 'madera', '#6b4a30')
def principal(g):
    """gran edificio de viajeros: cuerpo central con tres arcos, dos torres con reloj y alas de dos plantas"""
    M, W, La = g.pieza('Edificio'), g.pieza('Ventanas'), g.pieza('Lampara'); X = 6.; P0 = S0-.3; G0 = HA+.02; lv = g.lv; T, C = 'revoco', '#e2cfa4'
    def cuerpo(b, zt, alt=None): M.caja((b[0], b[2], P0), (b[1], b[3], zt), T, C, caras='xXyYZ', mundo=True); M.caja((b[0]-.12, b[2]-.12, P0), (b[1]+.12, b[3]+.12, G0+1.0), 'piedra', None, mundo=True); [M.caja((b[0]-k, b[2]-k, z), (b[1]+k, b[3]+k, z+h), 'hormigon', SI) for z, k, h in ((zt-.6, .35, .35), (zt-.25, .55, .25), *((z, .18, .25) for z in (alt or ())))]
    def rectas(k, b, us, z0, w, h, e=.14):
        a, u = LADO[k](b); a, u = V((*a, 0)), V((*u, 0)); n = V((u.y, -u.x, 0))
        for uu in us:
            P = lambda x, z, o: a+u*(uu+x)+Z*z+n*o; W.cara([P(-w, z0, .02), P(w, z0, .02), P(w, z0+h, .02), P(-w, z0+h, .02)], 'M_Ventana')
            for x0, x1, y0, y1 in ((-w-.22, -w, z0-.1, z0+h), (w, w+.22, z0-.1, z0+h), (-w-.34, w+.34, z0+h, z0+h+.30), (-w-.30, w+.30, z0-.24, z0)): M.piel([[P(x0, z, 0), P(x1, z, 0), P(x1, z, e), P(x0, z, e)] for z in (y0, y1)], 'hormigon', SI)
            if lv < 2: M.viga(P(0, z0, .05), P(0, z0+h, .05), .07, .05, 'madera', 'marron', n); M.viga(P(-w, z0+h*.68, .05), P(w, z0+h*.68, .05), .07, .05, 'madera', 'marron', n)
    def mansarda_(b, z, h, r, c='#ffffff'): x0, x1, y0, y1 = b; A = [[(x0-.3+k, y0-.3+k, zz), (x1+.3-k, y0-.3+k, zz), (x1+.3-k, y1+.3-k, zz), (x0-.3+k, y1+.3-k, zz)] for k, zz in ((0, z), (r, z+h))]; M.piel(A, 'pizarra', c); M.caja((x0-.4+r, y0-.4+r, z+h), (x1+.4-r, y1+.4-r, z+h+.18), 'metal', 'galva')
    # cuerpo central
    b = (X, X+22., -14., 14.); cuerpo(b, HA+15.5, (HA+5.6,)); mansarda_(b, HA+15.5, 4.2, 2.6); aa = (6., 14., 22.)
    arcada(M, W, 'E', b, aa, HA+6.4, 2.6, 4.6); arcada(M, W, 'O', b, aa, HA+6.4, 2.6, 4.6); arcada(M, W, 'E', b, aa, G0, 1.5, 3.0, puerta=True); arcada(M, W, 'O', b, aa, G0, 1.5, 3.0, puerta=True)
    for s, x in ((-1, b[0]), (1, b[1])): [M.piel([[(x, y-.55, z), (x+s*.35, y-.55, z), (x+s*.35, y+.55, z), (x, y+.55, z)] for z in (G0+1., HA+14.9)], 'hormigon', SI) for y in (-12.6, -4., 4., 12.6)]
    x = b[1]; M.prisma([(-9, HA+15.5), (9, HA+15.5), (0, HA+20.)], 'x', x-1.2, x+.5, 'hormigon', SI); n = M.lados(30); M.poli([(x+.56, 1.25*cos(2*pi*i/n), HA+17.3+1.25*sin(2*pi*i/n)) for i in range(n)], 'metal', 'blanco'); M.torno((x+.5, 0, HA+17.3), (1, 0, 0), [(1.4, 0), (1.4, .1)], 'hormigon', SI, 28, tapas=False); [M.viga((x+.58, 0, HA+17.3), (x+.58, -sin(q)*l, HA+17.3+cos(q)*l), w, .02, 'metal', 'negro', (1, 0, 0)) for q, l, w in ((.9, .7, .13), (-.6, 1.05, .08))]
    M.rot([(b[0]-.42, 5.2, HA+5.02), (b[0]-.42, -5.2, HA+5.02), (b[0]-.42, -5.2, HA+5.98), (b[0]-.42, 5.2, HA+5.98)], 'nombre'); M.caja((b[0]-.40, -5.3, HA+4.94), (b[0], 5.3, HA+6.06), 'metal', 'azul'); M.rot([(x+.42, -5.2, HA+5.02), (x+.42, 5.2, HA+5.02), (x+.42, 5.2, HA+5.98), (x+.42, -5.2, HA+5.98)], 'nombre'); M.caja((x, -5.3, HA+4.94), (x+.40, 5.3, HA+6.06), 'metal', 'azul')
    # torres
    for s in (-1, 1):
        y0, y1 = sorted((s*14., s*20.)); t = (X+15., X+21.8, y0, y1); cuerpo(t, HA+23., (HA+5.6, HA+15.)); rectas('E', t, (3.,), HA+7.2, .8, 3.2); rectas('E', t, (3.,), HA+11.4, .8, 2.4); k = 'N' if s > 0 else 'S'; rectas(k, t, (3.4,), HA+16.6, .8, 3.); rectas('O', t, (3.,), HA+16.6, .8, 3.)
        M.poli([(t[1]+.06, s*17+1.5*cos(2*pi*i/n), HA+18.3+1.5*sin(2*pi*i/n)) for i in range(n)], 'metal', 'blanco'); M.torno((t[1], s*17, HA+18.3), (1, 0, 0), [(1.7, 0), (1.7, .1), (1.5, .1), (1.5, .0)], 'hormigon', SI, 28, tapas=False); [M.viga((t[1]+.09, s*17, HA+18.3), (t[1]+.09, s*17-sin(q)*l, HA+18.3+cos(q)*l), w, .02, 'metal', 'negro', (1, 0, 0)) for q, l, w in ((.9, .85, .15), (-.6, 1.25, .09))]
        A = [[(t[0]-.3+k_, y0-.3+k_, z), (t[1]+.3-k_, y0-.3+k_, z), (t[1]+.3-k_, y1+.3-k_, z), (t[0]-.3+k_, y1+.3-k_, z)] for k_, z in ((0, HA+23.), (1.6, HA+25.2), (2.6, HA+29.), (3.05, HA+30.4))]; M.piel(A, 'pizarra', '#ffffff'); M.cil(((t[0]+t[1])/2, s*17, HA+30.2), ((t[0]+t[1])/2, s*17, HA+33.), .05, 'metal', 'griso', n=6)
        # alas
        y0, y1 = sorted((s*14., s*38.)); a = (X, X+15., y0, y1); cuerpo(a, HA+10.4, (HA+5.4,)); mansarda_(a, HA+10.4, 3., 2.); us = [2.4+3.2*i for i in range(7)] if s < 0 else [2.4+3.2*i for i in range(7)]
        us = [2.4+3.2*i for i in range(7)]; rectas('O', a, us, HA+6.6, .75, 2.4); rectas('O', a, us, G0+1.1, .75, 2.6); e2 = (X, X+15., s*20. if s > 0 else -38., 38. if s > 0 else -20.); u2 = [2.2+3.4*i for i in range(5)]; rectas('E', e2, u2, HA+6.6, .75, 2.4); rectas('E', e2, u2, G0+1.1, .75, 2.6); k = 'N' if s > 0 else 'S'; rectas(k, a, (2.5, 5.8, 9.1, 12.4), HA+6.6, .75, 2.4); rectas(k, a, (2.5, 5.8, 9.1, 12.4), G0+1.1, .75, 2.6)
        if lv < 2: [M.caja((X+5.+4*i, s*26-.5, HA+12.6), (X+5.9+4*i, s*26+.5, HA+15.2), 'ladrillo') for i in (0, 1)]
    # marquesina de la calle y escalinata
    M.caja((x+.1, -11.5, HA+4.35), (x+4.6, 11.5, HA+4.6), 'metal', '#54685f'); [M.torno((x+4.2, y, S0-.2), (0, 0, 1), [(.24, 0), (.24, .9), (.13, 1.1), (.11, HA+4.1-S0), (.22, HA+4.5-S0)], 'metal', '#54685f', 10) for y in (-11, -5.5, 5.5, 11)]; [M.caja((x, -11.5-.0, S0-.2), (x+.9+.36*(4-i), 11.5, S0+.02+(HA-S0)*(i+1)/5), 'piedra' if i == 0 else 'hormigon', None if i == 0 else SI) for i in range(5)]; [pantalla(M, La, (x+2.4, y, HA+4.2), .25, 'verde') for y in (-8, 0, 8)]; [pantalla(M, La, (X-.9, y, HA+3.9), .22, 'verde', brazo=(X, y, HA+4.1)) for y in (-30, -22, -10, 10, 22, 30)]
pon('Estacion_Principal', principal, 'Gran edificio de viajeros', 'edificio', 'Su fachada de andenes queda a 6 m del eje de la última vía, igual que en `Edificio_Viajeros`, y la de la calle mira a la derecha. Mide 76 m de largo. Inventado, al estilo de las grandes estaciones de 1900.', lado='derecha', fachada_m=6., luces=['Lampara'], huella_m=[[6, -38.6, 33.5, 38.6]], hunde_m=1.2)
def pueblo(g):
    """estacion pequena de una planta, con porche hacia el anden"""
    M, W, La = g.pieza('Edificio'), g.pieza('Ventanas'), g.pieza('Lampara'); X = 6.; P = HA+.02; V1 = HA+1.; zt = HA+4.1; b = (X, X+7.4, -7.5, 7.5); H = {'O': [(1.4, 2.4, V1, HA+2.8), (3.8, 5.0, P, HA+2.8, 1), (6.8, 8.2, P, HA+2.8, 1), (10., 11.2, P, HA+2.8, 1), (12.6, 13.6, V1, HA+2.8)], 'E': [(1.4, 2.4, V1, HA+2.8), (4.4, 5.4, V1, HA+2.8), (6.8, 8.2, P, HA+2.8, 1), (9.6, 10.6, V1, HA+2.8), (12.6, 13.6, V1, HA+2.8)], 'N': [(1.6, 2.6, V1, HA+2.8), (4.8, 5.8, V1, HA+2.8)], 'S': [(1.6, 2.6, V1, HA+2.8), (4.8, 5.8, V1, HA+2.8)]}
    caja_muros(M, *b, S0-.3, zt, .45, 'piedra', None, {k: [h[:4] for h in v] for k, v in H.items()})
    for k, v in H.items():
        a, d = LADO[k](b); o, u = V((*a, 0)), V((*d, 0)); n = V((u.y, -u.x, 0))
        for h in v:
            hoja(M, a, d, *h[:4], .16, .06, 'madera', '#2f6a55', '#28594a', False) if len(h) > 4 else ventana(M, W, a, d, *h[:4], .45, '#2f6a55', 2, 2, .16)
            if M.lv < 2: [M.viga(o+u*p+Z*z0+n*.02, o+u*q+Z*z1+n*.02, .22, .07, 'hormigon', SI, n) for p, q, z0, z1 in ((h[0]-.11, h[0]-.11, h[2], h[3]), (h[1]+.11, h[1]+.11, h[2], h[3]), (h[0]-.22, h[1]+.22, h[3]+.11, h[3]+.11))]
    dos_aguas(M, X, X+7.4, -7.5, 7.5, zt, 2.2, .55, .14, 'teja', None, 'madera', 'marron', 'piedra', None, .45); [M.caja((X+4.6, y-.4, zt+1.), (X+5.4, y+.4, zt+3.), 'ladrillo') for y in (-4., 4.)]
    M.piel([[(X, y, zt-.25), (X-2.6, y, zt-.95), (X-2.6, y, zt-.83), (X, y, zt-.13)] for y in (-5.2, 5.2)], 'teja', None); [M.viga((X-2.4, y, HA), (X-2.4, y, zt-.95), .16, .16, 'madera', 'marron') or M.viga((X-2.4, y, zt-1.02), (X, y, zt-.45), .12, .16, 'madera', 'marron') for y in (-5, -1.7, 1.7, 5)]; M.viga((X-2.4, -5.2, zt-1.0), (X-2.4, 5.2, zt-1.0), .16, .2, 'madera', 'marron')
    M.rot([(X-2.66, 1.9, zt-1.5), (X-2.66, -1.9, zt-1.5), (X-2.66, -1.9, zt-.95), (X-2.66, 1.9, zt-.95)], 'nombre'); M.caja((X-2.65, -1.95, zt-1.55), (X-2.58, 1.95, zt-.9), 'metal', 'azul'); [pantalla(M, La, (X-1.3, y, zt-1.0), .18, 'verde') for y in (-3.3, 3.3)]; [M.caja((X+7.4, 6.0*0-1.4-.2*i, S0-.2), (X+7.75+.34*(3-i), 1.4+.2*i, S0+(HA-S0)*(i+1)/5), 'hormigon', SI) for i in range(4)]
    M.caja((X+.8, -10.6, S0-.3), (X+5.4, -8.6, HA+2.6), 'piedra', None, caras='xXyYZ'); M.piel([[(xx, y, z) for y, z in ((-10.9, HA+2.6), (-8.3, HA+2.95), (-8.3, HA+3.1), (-10.9, HA+2.75))] for xx in (X+.5, X+5.7)], 'teja', None); [M.caja((X+.74, y, HA), (X+.8, y+.7, HA+2.), 'madera', '#2f6a55') for y in (-10.4, -9.5)]
pon('Estacion_Pueblo', pueblo, 'Estación de pueblo', 'edificio', 'Una planta de piedra, con porche hacia el andén y el retrete aparte. Se coloca como `Edificio_Viajeros`. Medidas supuestas.', lado='derecha', fachada_m=6., luces=['Lampara'], huella_m=[[3.4, -10.9, 15., 8.1]], hunde_m=1.2)
def refugio(g):
    """refugio de anden de hormigon y cristal, para un apeadero sin edificio"""
    M, C, La = g.pieza('Refugio'), g.pieza('Cristales'), g.pieza('Lampara'); x0, x1 = 3.9, 5.75; M.caja((x1-.16, -2.6, HA-.1), (x1, 2.6, HA+2.6), 'hormigon', 'cemento'); [M.caja((x0+.4, s*2.6-(.12 if s > 0 else 0), HA-.1), (x1, s*2.6+(0 if s > 0 else .12), HA+.55), 'hormigon', 'cemento') for s in (-1, 1)]
    for s in (-1, 1): y = s*2.54; q = [(x0+.4, y, HA+.55), (x1-.16, y, HA+.55), (x1-.16, y, HA+2.5), (x0+.4, y, HA+2.5)]; C.cara(q, 'M_Cristal'); C.cara([(a, b+.012, c) for a, b, c in q[::-1]], 'M_Cristal'); M.viga((x0+.4, y, HA+.5), (x0+.4, y, HA+2.6), .07, .07, 'metal', 'griso')
    M.piel([[(x, y, z) for x, z in ((x0-.5, HA+2.78), (x1+.25, HA+2.55), (x1+.25, HA+2.73), (x0-.5, HA+2.92))] for y in (-3., 3.)], 'hormigon', 'cemento'); [M.caja((x1-.62, -2.2, HA+.42), (x1-.2, 2.2, HA+.48), 'madera', '#b08d5c')]; [M.caja((x1-.5, y-.05, HA), (x1-.3, y+.05, HA+.42), 'metal', 'griso') for y in (-1.8, 0, 1.8)]; M.rot([(x1-.17, .9, HA+1.6), (x1-.17, -.9, HA+1.6), (x1-.17, -.9, HA+1.9), (x1-.17, .9, HA+1.9)], 'nombre'); La.caja((x0+.6, -.6, HA+2.60), (x0+.75, .6, HA+2.66), 'M_Lampara')
pon('Refugio_Anden', refugio, 'Refugio de andén', 'edificio', 'Para un apeadero: se pone sobre un andén lateral, a su altura.', lado='derecha', luces=['Lampara'], en_anden=True)
if __name__ == '__main__': lanzar('obras', MODELOS)
