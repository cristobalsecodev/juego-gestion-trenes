"""Vagon torpedo para arrabio, de 14 ejes: geometria en tres niveles de detalle. Lo comun esta en renfe_mmc3/fuente/plataforma.py.
El recipiente (pieza Caja) se apoya por sus munones en dos carros de siete ejes, que son los nodos Bogie_1 y Bogie_2: cada uno lleva su bastidor, sus topes y lo que va encima. No hay bastidor entre ellos, como en los de verdad.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 hacia -Y, Z = 0 en la cabeza del carril."""
import os, sys, math; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_m1/fuente'))
import dos_ejes as de; from dos_ejes import pl, V, sin, cos, pi; np, co = pl.np, pl.co; tex = co.cargar('texturas_torpedo', AQUI+'/texturas.py').tex; B, R, G = '@sucio', '@rojo', '@caseta'; RR = pl.RR
# ---- medidas supuestas, a partir de fotos: de los reales solo constan los ejes y las masas (ver README)
TOPES, PIVOTES = 30.0, 18.0; EJES = (-4.7, -3.2, -1.7, -.2, 1.7, 3.2, 4.7)          # ejes de cada carro, desde el pivote: cuatro en un bogie y tres en el otro
ZG, RG, YC, YF, RF = 2.62, 1.48, 2.4, 8.0, .60; EJE = V((0, 0, ZG))                 # eje de giro; radio y medio largo del cilindro; fin y radio del cono
BX, BY, ZL, ZN, ZF = .44, .50, ZG+1.34, ZG+1.76, ZG-1.05; VUELCO = math.radians(105)          # pozo de la boca: medio ancho y medio largo; nivel del arrabio, borde y fondo
YT, YU, ZP = -(TOPES/2-PIVOTES/2-.62), 5.12, 1.36                                    # en cada carro: traviesa de topes, punta de dentro y piso
def radio(y): y = abs(y); return RG if y <= YC else RG-(RG-RF)*(y-YC)/(YF-YC)
def aro(a, b, z, n=1):
    """rectangulo de esquinas cortadas"""
    k = .16; return [(x, y, z) for x, y in ((a-k, -b), (a, -b+k), (a, b-k), (a-k, b), (-a+k, b), (-a, b-k), (-a, -b+k), (-a+k, -b))]
def caja(P):
    """recipiente: huso de chapa con su boca, munones y corona dentada"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; n = (40, 22, 12)[lv]; hueco = (2, 1, 0)[lv]; ys = [-YF, -6.2, -4.3, -YC, -BY-.06, 0, BY+.06, YC, 4.3, 6.2, YF] if d2 else [-YF, -YC, 0, YC, YF]; b = len(P.f)
    vs = [(radio(y)*sin(2*pi*j/n), y, ZG+radio(y)*cos(2*pi*j/n)) for y in ys for j in range(n)]; fs, uv = [], []; Z = tex.Z['cuba']; H = (Z[1]-6)/tex.K
    for i in range(len(ys)-1):
        for j in range(n):
            if d2 and -BY-.07 < ys[i] < BY and (j < hueco or j >= n-hueco): continue          # hueco de la boca
            k = (j+1) % n; fs.append((i*n+j, i*n+k, (i+1)*n+k, (i+1)*n+j)); uv.append([tex.uv_zona(Z, y, 6*H*t/n) for y, t in ((ys[i], j), (ys[i], j+1), (ys[i+1], j+1), (ys[i+1], j))])
    for q, u in enumerate(uv): P.uvq[b+q] = u
    P.ab.add(P.npr); P.add(vs, fs, '#uv')
    w = .035 if d1 else .055
    for y in (-YC, -1.35, 1.35, YC) if d2 else (): P.lathe((0, y-.09, ZG), (0, 1, 0), [(RG-.03, 0), (RG+w, .01), (RG+w, .17), (RG-.03, .18)], n, B)          # zunchos
    for e in (1, -1):
        P.lathe((0, e*(YF-.05), ZG), (0, e, 0), [(RF-.05, 0), (RF+.13, 0), (RF+.13, .10), (RF-.08, .11), (RF-.10, .28), (.34, .32), (.34, 1.28), (.004, 1.28)] if d2 else [(RF+.13, 0), (RF+.13, .10), (.34, .3), (.34, 1.28), (.004, 1.28)], (28, 16, 8)[lv], B)
        if d1: [P.bolt((.65*sin(a), e*(YF+.05), ZG+.65*cos(a)), (0, e, 0), .028, 'hierro') for a in (2*pi*i/16 for i in range(16))]
        if d1:
            for i in range(8): a = 2*pi*i/8+.2; u = V((sin(a), 0, cos(a))); P.viga(u*(RF+.30)+V((0, e*(YF-1.55), ZG)), u*(RF+.02)+V((0, e*(YF-.06), ZG)), .10, .03, V((0, e, 0)).cross(u).cross(V((0, e, 0))), B, 0)          # nervios del cono
    m = (36, 20, 10)[lv]; y = -YF-.36; w = .15                                    # corona dentada, en el extremo 1
    P.lathe((0, y, ZG), (0, 1, 0), [(.33, 0), (.80, 0), (.80, w), (.33, w)], m, 'hierro')
    for i in range(m if d1 else 0): a = 2*pi*i/m; u = V((sin(a), 0, cos(a))); P.viga(V((0, y+w/2, ZG))+u*.79, V((0, y+w/2, ZG))+u*.86, w-.01, .06, (cos(a), 0, -sin(a)), 'hierro', 0)
    A = [aro(.63, .72, ZG+1.22), aro(.60, .69, ZN-.12), aro(.70, .79, ZN-.12), aro(.70, .79, ZN), aro(BX+.03, BY+.03, ZN), aro(BX, BY, ZN-.10)]+([aro(BX, BY, ZF)] if d2 else [aro(BX, BY, ZG+1.60)])          # boca: cuello, pestana y pozo de refractario
    for a, c, col in zip(A, A[1:], ('hierro', 'hierro', 'hierro', 'hierro', '@int', '@int')): P.ab.add(P.npr); P.add(a+c, [(i, (i+1) % 8, 8+(i+1) % 8, 8+i) for i in range(8)], col)
    P.ab.add(P.npr); P.add(A[-1], [tuple(range(8))], '@int')
    if d2:                                                                       # escoria pegada alrededor de la boca
        g = np.random.default_rng(3)
        for s in (1, -1):
            for i in range(7 if d1 else 4):
                yc = -.62+1.24*(i+.5)/(7 if d1 else 4); w = g.uniform(.05, .13); t1 = g.uniform(.65, 1.25); q = [(.40, w*1.25), ((.4+t1)/2, w*.8), (t1-.08, w*.85), (t1, w*.35)]; p = [((RG+h)*s*sin(t), yc+k*a, ZG+(RG+h)*cos(t)) for (t, a), h in zip(q, (.03, .022, .03, .004)) for k in (-1, 1)]; P.ab.add(P.npr); P.add(p, [((2*j, 2*j+1, 2*j+3, 2*j+2) if s > 0 else (2*j, 2*j+2, 2*j+3, 2*j+1)) for j in range(3)], 'polvo')
def eje(P):
    """en el nivel intermedio, uno mas ligero que el comun: son catorce"""
    if P.lv != 1: return co.tt4.eje(P)
    for s in (1, -1): P.lathe((0, 0, 0), (s, 0, 0), [(.004, .905), (.24, .865), (.38, .895), (.457, .90), (.463, .80), (.488, .757), (.38, .747), (.004, .75)], 22, 'rueda', False)
    P.cyl((-.75, 0, 0), (.75, 0, 0), .085, 8, 'polvo')
def bogie(P, a, b):
    """bogie de los ejes a a b: bastidor recto por fuera de las ruedas, con guardas, cajas y ballestas a la vista"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; E = EJES[a:b]; y0, y1 = E[0]-.66, E[-1]+.66; ym = (E[0]+E[-1])/2
    for s in (1, -1):
        X = (s, 0, 0); P.box((s*.97, y0, .86), (s*1.10, y1, .985), B, bv)
        if d2: P.box((s*.93, y0, .972), (s*1.16, y1, .992), B, 0)
        for y in E:
            P.box((s*.98, y-.14, RR-.15), (s*1.21, y+.14, RR+.12), B, .025); P.lathe((s*1.205, y, RR-.01), X, [(.13, 0), (.13, .04), (.10, .075), (.05, .085), (.004, .085)] if d1 else [(.13, 0), (.10, .075), (.004, .08)], (14, 9, 5)[P.lv], B)
            if d1: [P.bolt((s*1.245, y+.10*cos(t), RR-.01+.10*sin(t)), X, .014, 'hierro') for t in (pi/4, 5*pi/4)]
            if d2: de.ballesta(P, s, s*1.10, y, RR+.12, .47, 5)
            else: P.prism([(y-.45, .70), (y+.45, .70), (y+.12, .58), (y-.12, .58)], 'x', s*1.05, s*1.15, 'muelle')
            for k in (1, -1) if d2 else ():
                P.prism([(y+k*.15, .25), (y+k*.21, .25), (y+k*.27, .60), (y+k*.27, .87), (y+k*.15, .87)], 'x', s*.985, s*1.03, B, 0)          # guardas
                P.box((s*1.03, y+k*.53-.06, .69), (s*1.17, y+k*.53+.06, .87), B, bv)          # apoyo de la ballesta
                if d1: c = y+k*(RR+.035); P.box((s*.79, min(c, c+k*.05), RR-.16), (s*.88, max(c, c+k*.05), RR+.12), 'zapata', 0); P.viga((s*.835, c+k*.05, RR), (s*.835, c+k*.09, .84), .05, .03, X, B, 0)
            if d2: P.box((s*.985, y-.22, .235), (s*1.03, y+.22, .27), B, 0)
    for y in (y0+.05, y1-.05, *((E[i]+E[i+1])/2 for i in range(len(E)-1))) if d2 else (y0+.05, y1-.05): P.box((-.98, y-.06, .80), (.98, y+.06, .95), B, 0)
    P.cyl((0, ym, .90), (0, ym, 1.07), .34, 16, B); P.box((-.98, ym-.28, .955), (.98, ym+.28, 1.03), B, bv)
def baranda(P, p, h=1.0):
    """barandilla por los puntos dados, a la altura del piso"""
    if P.lv == 2: return
    for z in (h, h*.52): P.tube([(x, y, ZP+z) for x, y in p], .020, 6, B, bend=.04)
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        n = max(1, round(math.hypot(x1-x0, y1-y0)/1.1)); [P.cyl((x0+(x1-x0)*i/n, y0+(y1-y0)*i/n, ZP), (x0+(x1-x0)*i/n, y0+(y1-y0)*i/n, ZP+h), .020, 6, B) for i in range((x0, y0) != p[0], n+1)]
def carro(P):
    """lo que tienen igual los dos: bogies, bastidor, soporte del munon, topes y enganche. Hacia -Y, el extremo del vagon"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .006 if d1 else 0; bogie(P, 0, 4); bogie(P, 4, 7)
    for s in (1, -1):
        a, b = YT+.03, YU; P.chapa((s*1.06, a, 1.05), (s*1.06, b, 1.05), (s*1.06, b, 1.29), (s*1.06, a, 1.29), (6, 3, 1)[P.lv], 1, '@lado', (s, 0, 0)); P.chapa((s*1.04, a, 1.05), (s*1.04, b, 1.05), (s*1.04, b, 1.29), (s*1.04, a, 1.29), 1, 1, R, (-s, 0, 0))
        for z in (1.03, 1.28): P.box((s*.94, a, z), (s*1.14, b, z+.025), R, bv)
        for y in (-4.4, -3.4, -2.4, -1.2, 1.1, 2.1, 4.1) if d1 else (): P.box((s*1.055, y-.012, 1.05), (s*1.13, y+.012, 1.285), R, 0)          # nervios
        P.prism([(-.75, 1.30), (1.05, 1.30), (.60, ZG-.40), (.50, ZG+.02), (-.20, ZG+.02), (-.30, ZG-.40)], 'x', s*.44, s*.52, R, bv)
        P.box((s*.52, -.80, 1.305), (s*.96, 1.10, 1.335), R, 0)
        for y in (-.10, .40) if d2 else (): P.prism([(s*.52, 1.33), (s*.94, 1.33), (s*.58, ZG-.25), (s*.52, ZG-.25)], 'y', y-.02, y+.02, R)
        if d2: P.tube([(s*1.12, YT-.02, 1.20), (s*1.25, YT-.02, 1.10), (s*1.25, YT-.02, .62)], .016, 6, B, bend=.04); pl.estribo(P, 1.33, YT+.18, 1.05, s, B); pl.gancho(P, 1.14, -3.95, 1.06, s)
    P.box((-.45, -.20, ZG-.62), (.45, .50, ZG-.34), R, bv)                         # cojinete, con su tapa
    P.lathe((0, -.17, ZG), (0, 1, 0), [(.33, 0), (.47, 0), (.47, .64), (.33, .64)] if d2 else [(.46, 0), (.46, .64)], (24, 14, 8)[P.lv], 'hierro')
    if d1:
        for y in (-.05, .35): P.box((-.56, y-.05, ZG-.05), (.56, y+.05, ZG+.05), 'hierro', .01)
    for y in (YT+.04, -3.0, -.65, .95, 2.6, YU-.04): P.box((-1.04, y-.06, 1.06), (1.04, y+.06, 1.285), R, 0)
    P.box((-.18, YT+.04, 1.04), (.18, YU-.04, 1.27), R, 0); P.box((-1.36, YT, .84), (1.36, YT+.05, ZP-.01), R, bv)
    P.box((-1.36, YT+.05, ZP-.05), (1.36, -1.02, ZP), B, 0); P.box((-1.10, 1.25, 1.306), (1.10, YU-.05, 1.325), B, 0)          # pisos
    pl.topes(P, YT, -(TOPES-PIVOTES)/2, 1.03, 'redondo', B); pl.enganche(P, YT, 1.0, B)
    if d2:
        P.tube([(.42, YT+.03, .90), (.42, YT+.5, .94), (.30, -3.9, 1.01), (.30, 4.6, 1.01)], .02, 7, B, bend=.12)
        for y in (-2.45, 2.3): P.cyl((-.62, y-.45+.75, 1.17), (-.62, y+.45+.75, 1.17), .10, 12, B)          # cilindros del freno
def gris(f):
    """la pintura de la caseta y los armarios, estirada para que los churretes caigan de una vez de arriba abajo"""
    def g(P):
        f(P)
        for i, c in enumerate(P.c):
            if c == G: q = [V(P.v[k]) for k in P.f[i]]; n = (q[1]-q[0]).cross(q[2]-q[0]); P.uvq[i] = [tex.uv_zona(tex.Z['caseta'], (v.x+4 if abs(n.y) > abs(n.x) else v.y+(7 if v.x > 0 else 0)), .22*v.z) for v in q]; P.c[i] = '#uv'
    return g
def carro1(P):
    """extremo 1: caseta con el motor que hace girar el recipiente"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .008 if d1 else 0; carro(P); x, y0, y1, z = 1.12, -4.15, -1.30, 2.92; n = (8, 5, 2)[P.lv]; T = [(x*cos(pi*i/n), z+.34*sin(pi*i/n)) for i in range(n+1)]
    P.prism([(x, ZP), *T, (-x, ZP)], 'y', y0, y1, G); P.loft([[(r*cos(a), y, z-.02+h*sin(a)) for r, h, y in ((x+.02, .36, y0-.10), (x+.08, .42, y0-.10), (x+.08, .42, y1+.10), (x+.02, .36, y1+.10))] for a in (pi*i/n for i in range(n+1))], B)          # techo curvo
    if d2:
        for s in (1, -1):
            for a in (-3.45, -2.05): P.box((s*(x-.01), a-.32, 2.15), (s*(x+.022), a+.32, 2.70), B, 0); P.box((s*(x+.01), a-.27, 2.20), (s*(x+.03), a+.27, 2.65), 'cristal', 0)
            for i in range(5 if d1 else 0): P.box((s*(x-.01), -3.0, 1.55+.09*i), (s*(x+.03), -2.4, 1.60+.09*i), B, 0)          # rejilla del motor
        P.box((-.40, y0-.03, ZP+.03), (.34, y0+.01, 3.02), B, bv); P.box((-.24, y0-.045, 2.35), (.18, y0-.02, 2.80), 'cristal', 0); P.tube([(.26, y0-.03, 2.05), (.26, y0-.09, 2.05), (.26, y0-.09, 2.30), (.26, y0-.03, 2.30)], .012, 6, 'acero', bend=.02)
        P.cyl((.55, -3.5, 3.2), (.55, -3.5, 3.55), .10, 10, B); P.cyl((.55, -3.5, 3.53), (.55, -3.5, 3.58), .16, 10, B)
        P.box((-1.0, .84, 1.33), (-.50, 1.20, 2.00), 'amarillo', .03 if d1 else 0); P.cyl((-.79, -.98, 1.54), (-.79, .86, 1.54), .20, 14, B)          # motor y reductor, con el pinon junto a la corona
    P.cyl((-.62, .62, 1.84), (-.62, .86, 1.84), .155, (14, 9, 5)[P.lv], 'hierro')
    baranda(P, [(1.30, y0-.02), (1.30, YT+.08), (.35, YT+.08)]); baranda(P, [(-1.30, y0-.02), (-1.30, YT+.08), (-.35, YT+.08)])
def carro2(P):
    """extremo 2: plataforma con barandillas, armarios y freno de mano"""
    d1, d2 = P.lv == 0, P.lv < 2; bv = .012 if d1 else 0; carro(P); P.box((-1.05, -2.6, ZP), (-.25, -1.3, 2.35), G, bv); P.box((.35, -2.3, ZP), (1.05, -1.45, 1.95), G, bv); P.cyl((.62, -4.5, 1.72), (.62, -3.0, 1.72), .24, (18, 10, 6)[P.lv], B)
    if d2:
        [P.box((.55, y-.03, ZP), (.69, y+.03, 1.55), B, 0) for y in (-4.3, -3.2)]; P.box((-1.08, -2.5, 1.5), (-1.045, -1.4, 2.25), B, 0); P.box((1.045, -2.2, 1.45), (1.08, -1.55, 1.85), B, 0)
        P.cyl((-.75, -4.7, ZP), (-.75, -4.7, 2.15), .035, 8, B); P.M = P.M @ pl.Matrix.Translation((-.75, -4.7, 2.16)) @ pl.Matrix.Rotation(-pi/2, 4, 'Y'); pl.volante(P, (0, 0, 0), .24, 1, 'amarillo', .05); P.M = pl.Matrix.Translation((0, 0, -RR))
    baranda(P, [(1.30, -1.08), (1.30, YT+.08), (.35, YT+.08)]); baranda(P, [(-1.30, -1.08), (-1.30, YT+.08), (-.35, YT+.08)])
def mat_arrabio():
    m = pl.bpy.data.materials.get('M_Arrabio')
    if m: return m
    m = pl.mat_granel(SAL, 'Arrabio'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .5; c = b.inputs['Base Color'].links[0].from_socket; m.node_tree.links.new(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.; return m
def carga(lv):
    """el arrabio que se ve por la boca; al vaciarse baja hasta el fondo del pozo"""
    n = (8, 4, 1)[lv]; a, b = BX-.004, BY-.004; z1 = ZL if lv < 2 else ZN-.06; z0 = ZF+.01 if lv < 2 else ZG+1.605; k = .16; dentro = lambda x, y: (x, y) if abs(x)+abs(y) <= a+b-k else (x*(a+b-k)/(abs(x)+abs(y)), y*(a+b-k)/(abs(x)+abs(y)))
    q = [dentro(-a+2*a*i/n, -b+2*b*j/n) for j in range(n+1) for i in range(n+1)]; h = lambda x, y: .012*sin(9*x+2)*cos(8*y) if n > 1 else 0; vs = [(x, y, z1+h(x, y)) for x, y in q]; v0 = [(x, y, z0+h(x, y)*.5) for x, y in q]; uv = [(x/1.4+.5, y/1.4+.5) for x, y in q]
    return pl.malla_carga(vs, v0, [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)], uv, mat_arrabio())
def pistas(O):
    K = [(f, -VUELCO*(lambda v: v*v*(3-2*v))((f-1)/120)) for f in range(1, 122, 8)]; pl.girar(O['Caja'], 'Caja_abrir', [(f, EJE, (0, -g, 0)) for f, g in K]); pl.girar(O['Carga'], 'Caja_abrir', [(f, EJE-pl.Matrix.Rotation(-g, 3, 'Y') @ EJE, (0, -g, 0)) for f, g in K])
if __name__ == '__main__': pl.generar('Torpedo', 'Torpedo', SAL, tex, PIVOTES, {'Caja': caja}, carga, pistas=pistas, giros={'Caja': EJE}, rodaje=((gris(carro1), gris(carro2)), EJES, eje))
