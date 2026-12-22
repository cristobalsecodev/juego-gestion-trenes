"""Unidad electrica Renfe 440-096: sus tres coches (M, Ri y Rc), cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en M y Rc), Z = 0 en la cabeza del carril. Izquierda del tren = +X."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # se carga antes que la 269 para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r269', os.path.join(AQUI, '../../../locomotoras/renfe_269/fuente/modelo.py')); r269 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r269)
from mathutils import Vector as V, Matrix                              # de la 269: constructor, junquillos, normales, oclusion y pantografo
from mathutils.geometry import tessellate_polygon
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT = r269.P3, r269.Casco, r269.lamina, r269.marco, r269.objeto, r269.oclusion, r269.rr, r269.MAT
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()
assert r269.tex is tex

# ---- ficha de Via Libre (abril de 2005)
LARGO = {'M': 26.747, 'Ri': 26.670, 'Rc': 26.747}; PIV, ALTO, W, ZE = 18.85, 3.682, 2.900/2, 1.05    # ZE: eje del enganche
EMP = {'M': 2.6, 'Ri': 2.5, 'Rc': 2.5}; RR = {'M': .50, 'Ri': .47, 'Rc': .47}
VM_A, VM_H, HOJA = 1.170, 1.008, .75                                    # marco de ventana y hoja de puerta (1,5 m de paso)
YB = PIV/2; EI = LARGO['Ri']/2; EC = LARGO['M']-EI                      # del centro al plano de enganche: extremo interior y cabina
# ---- medidas sobre el dibujo y las fotos (ver README)
L0, VP, RF = EC-.28, .06, .12                                           # punta del testero, quilla en planta y redondeo de sus bordes
ZB, Z1, R1 = .70, 3.24, .26                                             # bajo del faldon, arranque del techo y radio de su esquina
ZQ, BQ, IA, IB = 1.87, .11, .09, .19                                    # quiebro del testero, sobre las luces: altura, media banda redondeada e inclinacion por encima y por debajo
YP, ZU, ZD = 5.16, .80, 3.13                                            # centro de las puertas, umbral y dintel
ZV0, ZV1 = 2.03, 2.03+VM_H; ZS, ZC = 1.03, 3.20                         # ventanas, suelo y cielo raso
CT, CB, CZ = 1.75, 2.20, 1.12                                           # hueco del faldon sobre cada bogie
FU = .42                                                                # del costado al plano de enganche en los extremos interiores
XI, XH = W-.095, W-.034                                                 # forro interior y hojas de las puertas
CAB = lambda t: t != 'Ri'

# ================= CAJA =================
def lean(z):
    """lo que retrocede el testero a cada altura: sobresale en ZQ y vuelve atras hacia el techo y hacia el enganche"""
    d = z-ZQ; return IA*d if d >= BQ else -IB*d if d <= -BQ else -IB*d+(IA+IB)*(d+BQ)**2/(4*BQ)
incl = lambda z: max(-IB, min(IA, -IB+(IA+IB)*(z-ZQ+BQ)/(2*BQ)))          # su pendiente, que es la z de la normal
YF = lambda x, z: -(L0-VP*abs(x)-lean(z))                               # testero de cabina
R2 = ((W-R1)**2+(Z1-ALTO)**2-R1**2)/(2*(ALTO-Z1-R1)); A1 = math.atan2(Z1-ALTO+R2, W-R1)      # arco del techo, tangente a la esquina
def contorno(lv, cab):
    """medio perfil, de abajo al eje: (x, z, nx, nz, desarrollo desde el eje)"""
    na, nc = ((6, 8), (3, 5), (2, 2))[lv]; P = [(W, z, 1, 0) for z in (ZB, *([ZQ+BQ*k for k in ((-1, -1/3, 1/3, 1), (-1, 1), (0,))[lv]] if cab else []), Z1)]
    P += [(W-R1+R1*cos(a), Z1+R1*sin(a), cos(a), sin(a)) for a in [A1*k/na for k in range(1, na+1)]]
    P += [(R2*cos(a), ALTO-R2+R2*sin(a), cos(a), sin(a)) for a in [A1+(pi/2-A1)*k/nc for k in range(1, nc+1)]]
    P[-1] = (0, ALTO, 0, 1); d = 0; Q = []
    for i in range(len(P)-1, -1, -1):
        if i < len(P)-1: d += math.hypot(P[i][0]-P[i+1][0], P[i][1]-P[i+1][1])
        Q.append((*P[i], d))
    return Q[::-1]
def ventanas(t, s):
    """(centro, ancho, clase) de cada ventana del costado s. g grande, p pequena, n estrecha sin marco, c cabina, d puerta de cabina"""
    g, p = VM_A, .87; L = [(0, g, 'g')]+[(e*y, w, k) for e in (1, -1) for y, w, k in ((1.72, g, 'g'), (3.33, p, 'p'))]; F = [(7.125, p, 'p'), (8.70, g, 'g'), (10.43, g, 'g')]
    L += F+[(12.16, g, 'g')]
    if t == 'Ri': return L+[(-y, w, k) for y, w, k in F]+[(-12.16, g, 'g')]
    L += [(-y, w, k) for y, w, k in F] if t == 'Rc' else [(-7.20, .50, 'n'), (-8.70, g, 'g'), (-10.15, .50, 'n')]
    return L+[(-12.41, .58, 'c')]+([(-11.59, .52, 'd')] if s > 0 else [])
def hueco(v, lv, z0=ZV0, z1=ZV1): n = (4, 2, 1)[lv]; return rr((v[0]-v[1]/2, z0), (v[0]+v[1]/2, z1), .085 if lv < 2 else 0, n)
puerta = lambda y: [(y-HOJA, ZU), (y+HOJA, ZU), (y+HOJA, ZD), (y-HOJA, ZD)]
tira = lambda y, s: 1 if y >= tex.YC else (0 if s > 0 else 2)
PARA = ((.40, 2.03), (1.29, 3.01))                                      # ventana frontal; la puerta central va rehundida entre |x| = .31
BOCA = [(.31, 1.24), (.38, 1.24), (.44, 1.20), (.47, 1.12)]             # contorno del hueco del enganche

def caja(t, lv):
    C = Casco(); K = contorno(lv, CAB(t)); nr = (4, 2, 1)[lv]; mitad = len(K); iz = [q[1] for q in K].index(Z1)
    def anillo(q, e, ph):                                               # e: -1 extremo 1, +1 extremo 2; ph 0 = costado, 90 = testero
        x, z, nx, nz, _ = q; cab = e < 0 and CAB(t); r = RF if cab else .05; xi, zi = x-nx*r, z-(nz*r if z > Z1 else 0); y = YF(xi, zi) if cab else e*(EI-FU)
        a = 1-cos(ph); return V((x-nx*r*a, y-e*r*(1-sin(ph)), z-(nz*r*a if z > Z1 else 0))), V((nx*cos(ph)+(VP*sin(ph) if cab else 0), e*sin(ph), nz*cos(ph)+(incl(zi)*sin(ph) if cab else 0)))
    f0 = [anillo(q, -1, 0)[0].y for q in K]; f1 = [anillo(q, 1, 0)[0].y for q in K]; ex = .10 if CAB(t) else 0
    for s in (1, -1):
        esp = lambda p: V((s*p[0], p[1], p[2])); H = [hueco(v, lv) for v in ventanas(t, s)] if lv < 2 else []; H += [puerta(e*YP) for e in (1, -1)] if lv < 2 else []
        for td, ext in ((0, [(f0[0], ZB), (-YB-CB, ZB), (-YB-CT, CZ), (-YB+CT, CZ), (-YB+CB, ZB), (-3.95, ZB), (-3.6, 1.0), (tex.YC, 1.0), (tex.YC, Z1)]+[(f0[i], K[i][1]) for i in range(iz, 0, -1)]),
                        (1, [(tex.YC, 1.0), (3.6, 1.0), (3.95, ZB), (YB-CB, ZB), (YB-CT, CZ), (YB+CT, CZ), (YB+CB, ZB), (f1[0], ZB), (f1[iz], Z1), (tex.YC, Z1)])):
            r = td if td else (0 if s > 0 else 2); C.panel(ext, [h for h in H if (sum(p[0] for p in h)/len(h) > tex.YC) == (td == 1)], lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: tex.uv_lado(y, z, r))
        # ---- techo, partido en el centro porque la textura es simetrica
        for a, b, i in zip(K[iz:], K[iz+1:], range(iz, mitad)):
            na, nb = (esp((a[2], 0, a[3])), esp((b[2], 0, b[3])))
            for y0a, y0b, y1a, y1b in ((f0[i]+ex, f0[i+1]+ex, 0, 0), (0, 0, f1[i], f1[i+1])):
                C.cara([esp((a[0], y0a, a[1])), esp((a[0], y1a, a[1])), esp((b[0], y1b, b[1])), esp((b[0], y0b, b[1]))], [na, na, nb, nb], [tex.uv_techo(y0a, a[4]), tex.uv_techo(y1a, a[4]), tex.uv_techo(y1b, b[4]), tex.uv_techo(y0b, b[4])])
            if ex: C.cara([esp((a[0], f0[i], a[1])), esp((a[0], f0[i]+ex, a[1])), esp((b[0], f0[i+1]+ex, b[1])), esp((b[0], f0[i+1], b[1]))], [na, na, nb, nb], [tex.uv_frente(s*q[0], max(q[1], 3.26)) for q in (a, a, b, b)])
        # ---- bordes redondeados y testeros
        for e in (-1, 1):
            cab = e < 0 and CAB(t)
            for i in range(mitad-1):
                for j in range(nr):
                    q = [anillo(K[i], e, pi/2*j/nr), anillo(K[i+1], e, pi/2*j/nr), anillo(K[i+1], e, pi/2*(j+1)/nr), anillo(K[i], e, pi/2*(j+1)/nr)]; P = [esp(p) for p, _ in q]
                    if cab and (i >= iz or j >= nr/2): u = [tex.uv_frente(p.x, max(p.z, 3.26) if i >= iz else p.z) for p in P]
                    elif i >= iz: u = [tex.uv_techo(p.y, k[4]) for p, k in zip(P, (K[i], K[i+1], K[i+1], K[i]))]
                    else: u = [tex.uv_lado(p.y, p.z, tira(p.y, s)) for p in P]
                    C.cara(P, [esp(n) for _, n in q], u)
            pf = [anillo(q, e, pi/2)[0] for q in K]; borde = [(p.x, p.z) for p in pf]
            if not cab: C.panel([(0, ZB)]+borde, [], lambda x, z: (s*x, e*(EI-FU), z), (0, e, 0), lambda x, z: tex.sw('azul')); continue
            mf = lambda x, z: (s*x, YF(x, z), z); uf = lambda x, z: tex.uv_frente(s*x, z)
            x0 = .31 if lv < 2 else 0; zq = [q[1] for q in K[1:iz]]; na, nb = (s*VP, -1, IA), (s*VP, -1, -IB)      # sobre el quiebro, el quiebro y debajo
            C.panel([(x0, 3.16), (x0, zq[-1])]+borde[iz-1:]+([(0, 3.16)] if x0 else []), [rr(*PARA, .09, (4, 2)[lv])] if lv < 2 else [], mf, na, uf)
            for i in range(1, iz-1): q = [(x0, zq[i-1]), borde[i], borde[i+1], (x0, zq[i])]; C.cara([V(mf(*p)) for p in q], [V((s*VP, -1, incl(p[1]))) for p in q], [uf(*p) for p in q])
            C.panel([(x0, zq[0])]+(BOCA+[(.47, .585)] if lv < 2 else [(0, .56)])+[borde[0], borde[1]], [], mf, nb, uf)
        # ---- tapas del paso entre coches: del mismo perfil, algo metidas y pintadas como la caja
        for e in ((1,) if CAB(t) else (1, -1)):
            ins = lambda q, d=.06: esp((q[0]-q[2]*d, 0, q[1]-(q[3]*d if q[1] > Z1 else 0))); ya, yb = e*(EI-FU-.02), e*(EI-.10)
            for i in range(mitad-1):
                a, b = ins(K[i]), ins(K[i+1]); n = [esp((q[2], 0, q[3])) for q in (K[i], K[i+1])]; P = [V((a.x, ya, a.z)), V((a.x, yb, a.z)), V((b.x, yb, b.z)), V((b.x, ya, b.z))]
                C.cara(P, [n[0], n[0], n[1], n[1]], [tex.uv_lado(p.y, p.z, tira(p.y, s)) for p in P] if i < iz else [tex.sw('gris')]*4)
            C.panel([(0, ZB)]+[(abs(ins(q).x), ins(q).z) for q in K], [], lambda x, z: (s*x, yb, z), (0, e, 0), lambda x, z: tex.sw('negro'))
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(C.uv): u.data[i].uv = q
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

def panel(P, ext, hue, mapa, col, out, uvf=None):
    """chapa plana con huecos, para piezas que no son la caja"""
    pts = [p for q in [ext]+hue for p in q]
    for tr in tessellate_polygon([[V((*p, 0)) for p in q] for q in [ext]+hue]): lamina(P, [mapa(*pts[i]) for i in tr], '#uv' if uvf else col, out, [uvf(*pts[i]) for i in tr] if uvf else None)
def rotulo(P, k, centro, der, arr, out):
    """rotulo de su tamano real: 'der' es hacia donde se lee"""
    c, d, a = V(centro), V(der)*tex.ancho(k)/2, V(arr)*tex.alto(k)/2; lamina(P, [c-d-a, c+d-a, c+d+a, c-d+a], '#uv', out, [tex.uv_rect(tex.RECT[k], *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))])
UVR = lambda R: [tex.uv_rect(R, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]

# ================= COSTADOS =================
def costados(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0)
        for v in ventanas(t, s):
            q = hueco(v, lv); a, b = v[0]-v[1]/2, v[0]+v[1]/2; mc = 'goma' if v[2] == 'n' else 'alu'
            if not d2:                                                  # de lejos: cerco claro y cristal opaco sobre la chapa
                lamina(P, [S(y, z, .004) for y, z in q], mc, X); lamina(P, [S(y, z, .008) for y, z in rr((a+.045, ZV0+.045), (b-.045, ZV1-.045), 0, 1)], 'vidrio', X); continue
            marco(P, q, S, -.040 if v[2] != 'n' else -.02, .012, -.05, .010, mc); lamina(G, [S(y, z, -.022) for y, z in q], '$cristal', X)
            if v[2] != 'n': P.box(S(a+.02, 2.585, -.035), S(b-.02, 2.625, .004), mc, .003)
        for e in (1, -1):                                               # puertas de viajeros
            y0 = e*YP; c = tira(y0, s)
            if d2:
                for y in (y0-HOJA, y0+HOJA): lamina(P, [S(y, ZU), S(y, ZD), V((s*XI, y, ZD)), V((s*XI, y, ZU))], 'azul', (0, 1 if y < y0 else -1, 0))
                lamina(P, [S(y0-HOJA, ZD), S(y0+HOJA, ZD), V((s*XI, y0+HOJA, ZD)), V((s*XI, y0-HOJA, ZD))], 'azul', (0, 0, -1)); lamina(P, [S(y0-HOJA, ZU), S(y0+HOJA, ZU), V((s*1.25, y0+HOJA, ZU)), V((s*1.25, y0-HOJA, ZU))], 'acero', (0, 0, 1))
                lamina(P, [V((s*1.25, y, z)) for y, z in ((y0-HOJA, ZU), (y0+HOJA, ZU), (y0+HOJA, ZS), (y0-HOJA, ZS))], 'suelo', X)
                for k in (1, -1):                                       # asideros
                    y = y0+k*(HOJA+.13); P.tube([S(y, 1.22, -.01), S(y, 1.22, .045), S(y, 2.02, .045), S(y-k*.10, 2.02, .045), S(y-k*.10, 2.02, -.01)], .013, 7, 'azul', bend=.04, seg=2)
                P.box(S(y0-HOJA-.05, ZD+.015, -.01), S(y0+HOJA+.05, ZD+.035, .020), 'azul', .004)
                y = y0+HOJA+.30; P.box(S(y-.05, 2.20, -.01), S(y+.05, 2.36, .012), 'blanco', .004); P.box(S(y0+HOJA+.20, 1.66, -.01), S(y0+HOJA+.25, 1.76, .03), 'azul', .006)      # pulsador y llave
            else:
                for y in (y0-HOJA, y0, y0+HOJA): lamina(P, [S(y-.012, ZU, .003), S(y+.012, ZU, .003), S(y+.012, ZD, .003), S(y-.012, ZD, .003)], 'negro', X)
                for y in (y0-HOJA/2, y0+HOJA/2): lamina(P, [S(a, z, .004) for a, z in rr((y-.21, 1.98), (y+.21, 3.0), 0, 1)], 'vidrio', X)
            P.box(S(y0-HOJA-.03, ZB-.03, -.10), S(y0+HOJA+.03, ZB+.015, .025), 'bastidor', .004); P.box(S(y0-HOJA, ZU-.03, -.04), S(y0+HOJA, ZU, .012), 'acero', .003) if d2 else None
            P.box(S(e*(YB-.50)-.09, .66, -.05), S(e*(YB-.50)+.09, CZ+.02, -.002), 'azul', .004)                                                 # pletina que cruza el hueco del bogie
            if d2: y = y0+1.75; P.box(S(y-.20, 1.40, -.01), S(y+.20, 1.70, .006), 'blanco', .002)                                                # cartel de destino
            if d1: P.lathe(S(e*(YB+2.55), 1.02, -.01), X, [(.085, 0), (.085, .014), (.06, .014), (.06, .004), (0, .004)], 16, 'azul')            # taco de izado
        der = (0, s, 0)                                                 # hacia donde se lee en cada costado
        rotulo(P, 'renfe_l', S(0, 1.875, .004), der, (0, 0, 1), X); rotulo(P, 'num_'+t, S(0, 1.655, .004), der, (0, 0, 1), X)
        if d2: rotulo(P, 'dat_'+t, S(0, 1.24, .004), der, (0, 0, 1), X)
        if CAB(t) and s > 0 and d2:                                     # puerta de cabina, solo en el lado izquierdo
            for a, b in (((-11.90, 1.02), (-11.888, 3.10)), ((-11.29, 1.02), (-11.278, 3.10)), ((-11.90, 1.02), (-11.278, 1.032)), ((-11.90, 3.09), (-11.278, 3.102))): lamina(P, [S(y, z, .002) for y, z in rr(a, b, 0, 1)], 'negro', X)
            P.box(S(-11.42, 1.86, -.01), S(-11.32, 1.90, .035), 'alu', .006); P.tube([S(-11.20, 1.20, -.01), S(-11.20, 1.20, .045), S(-11.20, 2.10, .045), S(-11.20, 2.10, -.01)], .012, 7, 'azul', bend=.04, seg=2); P.box(S(-11.78, 1.0, -.01), S(-11.42, 1.015, .07), 'azul', .003)
        if CAB(t):                                                      # retrovisor abatido sobre la ventanilla
            P.box(S(-12.70, 2.22, .02), S(-12.45, 2.56, .055), 'alu', .012); P.cyl(S(-12.72, 2.12, .03), S(-12.72, 2.70, .03), .012, 6, 'alu') if d2 else None

def puertas(P, s, k):
    """las dos hojas del costado s que se esconden hacia el extremo k (-1 o +1)"""
    S = lambda y, z, o=0.: V((s*(XH+o), y, z)); X = (s, 0, 0)
    for y0 in (-YP, YP):
        a, b = sorted((y0, y0+k*HOJA)); c = (a+b)/2; q = rr((c-.20, 1.98), (c+.20, 3.0), .08, (4, 2, 1)[P.lv]); ext = [(a, ZU+.005), (b, ZU+.005), (b, ZD), (a, ZD)]
        panel(P, ext, [q], S, None, X, lambda y, z: tex.uv_lado(y, z, tira(y0, s))); panel(P, ext, [q], lambda y, z: S(y, z, -.030), 'interior', (-s, 0, 0))
        marco(P, q, S, -.028, .010, -.034, .007, 'alu'); lamina(P, [S(y, z, -.014) for y, z in q], '$cristal', X); y = y0+k*.006; P.box(S(y-.006, ZU+.01, -.03), S(y+.006, ZD-.01, .004), 'goma', 0)

# ================= CABINA =================
def cabina(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; F = lambda x, z, o=0.: V((x, YF(x, z)-o, z)); N = (0, -1, 0)
    for s in (1, -1):
        FS = lambda x, z, o=0.: F(s*x, z, o); q = rr(*PARA, .09 if d2 else 0, (4, 2, 1)[lv])
        if d2: marco(P, q, FS, -.035, .022, -.05, .014, 'alu'); lamina(G, [FS(a, b, -.018) for a, b in q], '$cristal', N)
        else: lamina(P, [FS(a, b, .005) for a, b in q], 'alu', N); lamina(P, [FS(a, b, .010) for a, b in rr((.46, 2.09), (1.23, 2.95), 0, 1)], 'vidrio', N)
        if d2:                                                          # limpiaparabrisas y asideros de la puerta central
            P.cyl(FS(.62, 3.055, -.01), FS(.62, 3.055, .05), .022, 8, 'negro'); P.tube([FS(.62, 3.055, .045), FS(1.0, 2.50, .035)], .009, 5, 'negro'); P.tube([FS(.80, 2.93, .028), FS(1.14, 2.20, .028)], .011, 5, 'goma')
            P.tube([FS(.345, 2.30, -.01), FS(.345, 2.30, .06), FS(.345, 2.80, .06), FS(.345, 2.80, -.01)], .013, 7, 'alu', bend=.03, seg=2)
        # ---- luces: faro blanco abajo, dobles rojas arriba y pilotos naranjas
        P.box(FS(1.28, 1.60, -.02), FS(1.00, 1.785, .050), 'alu', .02); P.box(FS(1.255, 1.622, .03), FS(1.025, 1.763, .060), '$faro', .012)
        P.box(FS(1.16, 3.285, -.03), FS(.87, 3.455, .075), 'alu', .022)
        for x in (.945, 1.085): P.box(FS(x-.055, 3.315, .05), FS(x+.055, 3.425, .098), 'optroja', .004)
        if d2:
            for x, z in ((.52, 1.69), (1.245, 3.315)): P.box(FS(x-.075, z-.035, -.03), FS(x+.075, z+.035, .025), 'amarillo', .006); P.box(FS(x-.03, z-.03, .02), FS(x+.03, z+.03, .055), 'piloto', .006)
        # ---- topes de choque: un tronco de piramide azul con la cara de goma
        r = lambda x0, x1, z0, z1, o: [V((s*x, YF(.9, 1.2)-o, z)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))][::s]
        P.loft([r(.74, 1.24, 1.0, 1.44, -.08), r(.81, 1.17, 1.06, 1.40, .22)], 'azul'); P.loft([r(.79, 1.19, 1.045, 1.415, .215), r(.79, 1.19, 1.045, 1.415, .265), r(.81, 1.17, 1.065, 1.395, .278)], 'goma')
        # ---- bocinas y mangas
        if d2:
            c = V((s*1.24, YF(1.2, .85)-.07, 0)); P.lathe(c+V((0, 0, .72)), (0, 0, 1), [(.075, 0), (.045, .06), (.026, .14), (.026, .30), (.0, .31)], 14, 'azul'); P.box(c+V((-.02, -.01, .94)), c+V((.02, .09, .98)), 'azul', .003)
            P.tube([FS(.56, 1.22, -.01), FS(.56, 1.22, .07), FS(.56, 1.06, .09)], .032, 9, 'azul', bend=.05); P.tube([FS(.56, 1.08, .09), FS(.57, .78, .10), FS(.44, .60, .14), FS(.30, .64, .20), FS(.20, .86, .26)], .024, 8, 'goma', bend=.14, seg=5)
        if d2: P.cyl(FS(.33, 1.93, .0), FS(.33, 1.93, .02), .02, 6, 'alu')
    P.box(F(.68, 1.60, -.02), F(.96, 1.785, .050), 'alu', .02); P.box(F(.705, 1.622, .03), F(.935, 1.763, .060), 'optroja', .012)      # piloto rojo de cola, solo a la izquierda
    # ---- faro doble sobre la puerta
    P.box(F(-.24, 3.275, -.06), F(.24, 3.57, .050), 'goma', .04)
    for x in (-.11, .11): P.lathe(F(x, 3.42, .040), N, [(.095, 0), (.095, .014), (.085, .020), (.078, .012)], 18, 'alu', False); P.lathe(F(x, 3.42, .045), N, [(.084, 0), (.06, .012), (0, .018)], 16, '$faro')
    # ---- puerta central rehundida, con su trampilla
    q = rr((-.205, 2.02), (.205, 2.93), .10 if d2 else 0, (4, 2, 1)[lv]); yd = YF(0, 2.4)+.12; D = lambda x, z, o=0.: V((x, yd-o, z)); ud = lambda x, z: tex.uv_frente(x, min(z, 3.15))
    if d2:
        for s in (1, -1): zs = (1.24, *[q[1] for q in contorno(lv, True)[1:-1] if q[1] < Z1], 3.15); lamina(P, [F(s*.31, z) for z in zs]+[V((s*.31, yd, 3.15)), V((s*.31, yd, 1.24))], '#uv', (-s, 0, 0), [tex.uv_frente(s*.31, z) for z in (*zs, 3.15, 1.24)])
        lamina(P, [F(-.31, 3.16), F(.31, 3.16), V((.31, yd, 3.16)), V((-.31, yd, 3.16))], 'azul', (0, 0, -1)); panel(P, [(-.31, 1.24), (.31, 1.24), (.31, 3.16), (-.31, 3.16)], [q], D, None, N, ud)
        marco(P, q, D, -.02, .012, -.03, .008, 'goma'); lamina(G, [D(a, b, -.012) for a, b in q], '$cristal', N); P.tube([D(-.27, 1.66, .012), D(-.27, 3.06, .012), D(.27, 3.06, .012), D(.27, 1.66, .012)], .012, 6, 'alu', bend=.08)
        P.box(D(-.29, 1.26, -.01), D(.29, 1.60, .055), 'azul', .008); P.box(D(-.30, 1.60, -.01), D(.30, 1.635, .085), 'amarillo', .005)
        for x in (-.19, .19): P.box(D(x-.02, 1.20, .03), D(x+.02, 1.44, .085), 'azul', .005)
        P.box(D(.17, 1.78, -.01), D(.27, 1.80, .04), 'alu', .004)
    else: lamina(P, [F(a, b, .022) for a, b in q], 'vidrio', N); [lamina(P, [F(x-.01, a, .006), F(x+.01, a, .006), F(x+.01, b, .006), F(x-.01, b, .006)], 'negro', N) for x in (-.31, .31) for a, b in ((1.24, ZQ), (ZQ, 3.16))]
    D_ = D if d2 else lambda x, z, o=0.: F(x, z, o+.016); rotulo(P, 'renfe_f', D_(0, 3.105, .006), (1, 0, 0), (0, 0, 1), N); rotulo(P, 'caf', D_(0, 1.90, .008), (1, 0, 0), (0, 0, 1), N) if d2 else None
    c = F(.80, 1.505, .005); rotulo(P, 'num_'+t, c, (1, VP, 0), (0, -IB, 1), N)
    # ---- hueco del enganche y cabeza Scharfenberg
    y0 = YF(0, 1.0)
    if d2:
        for s in (1, -1): lamina(P, [F(s*.47, .585, -.005), F(s*.47, 1.24, -.005), (s*.47, y0+.75, 1.24), (s*.47, y0+.75, .56)], 'negro', (-s, 0, 0))
        lamina(P, [F(-.47, 1.245, -.005), F(.47, 1.245, -.005), (.47, y0+.75, 1.245), (-.47, y0+.75, 1.245)], 'negro', (0, 0, -1)); lamina(P, [(-.47, y0+.75, .5), (.47, y0+.75, .5), (.47, y0+.75, 1.25), (-.47, y0+.75, 1.25)], 'negro', N)
    else: lamina(P, [F(x, z, .034) for x, z in ((-.47, .58), (.47, .58), (.47, 1.22), (-.47, 1.22))], 'negro', N)
    y = -EC; P.cyl((0, y+.12, ZE), (0, y+.95, ZE), .075, 12, 'hierro'); P.box((-.25, y, ZE-.17), (.25, y+.11, ZE+.13), 'cebado', .02); P.box((-.17, y+.08, ZE-.13), (.17, y+.30, ZE+.11), 'hierro', .03)
    for x in (-.115, .115):                                             # cono y embudo
        P.lathe((x, y-.001, ZE-.02), (0, 1, 0), [(.098, 0), (.098, .003), (.078, .003), (.078, .0)], 18, 'acero', False); P.cyl((x, y-.002, ZE-.02), (x, y+.02, ZE-.02), .080, 16, 'negro')
    P.box((-.31, y+.03, ZE+.13), (.31, y+.26, ZE+.215), 'negro', .02)
    if d2:
        P.tube([(.10, y+.14, ZE-.16), (.20, y+.12, ZE-.30), (.30, y+.06, ZE-.42)], .016, 6, 'rojo'); P.tube([(-.22, y+.16, ZE-.12), (-.30, y+.20, .62), (-.12, y+.34, .46), (.18, y+.50, .60)], .022, 7, 'goma', bend=.12)
        # faldon bajo el testero, soporte de ASFA y antena
        for s in (1, -1): P.box((s*.62, -12.55, .24), (s*.92, -12.40, .62), 'bastidor', .01); P.viga((s*.77, -12.48, .60), (s*.77, -12.10, 1.0), .10, .05, (s, 0, 0), 'bastidor')
        P.box((-.22, -11.9, .20), (.22, -11.5, .36), 'cofre', .02); P.box((-.03, -11.75, .34), (.03, -11.65, 1.0), 'bastidor', .004)
        P.cyl((0, -12.35, ALTO-.02), (0, -12.35, ALTO+.24), .035, 8, 'gris'); P.box((-.07, -12.42, ALTO-.01), (.07, -12.28, ALTO+.05), 'gris', .01)
    # ---- interior
    yi = YF(0, 1.9)+.12
    if d2:
        for s in (1, -1): a, b = sorted((s*.36, s*1.33)); P.box((a, yi+.12, ZS+.12), (b, yi+.62, 1.98), 'mesa', .03)
        P.box((.45, yi+.10, 1.98), (1.28, yi+.32, 2.10), 'mesa', .02); P.box((.60, -11.95, 1.50), (1.06, -11.50, 1.62), 'mesa', .04); P.box((.61, -11.56, 1.60), (1.05, -11.46, 2.25), 'mesa', .04); P.cyl((.83, -11.72, ZS+.1), (.83, -11.72, 1.52), .05, 8, 'negro')
        lamina(P, [(-XI, -11.12, ZS), (XI, -11.12, ZS), (XI, -11.12, ZC), (-XI, -11.12, ZC)], 'interior', N); lamina(P, [(-XI, -11.08, ZS), (XI, -11.08, ZS), (XI, -11.08, ZC), (-XI, -11.08, ZC)], 'interior', (0, 1, 0))

# ================= INTERIOR DE VIAJEROS =================
def interior(P, t):
    y0 = -12.72 if CAB(t) else -(EI-FU-.03); y1 = EI-FU-.03; h = ZS+.12
    for s in (1, -1):
        ext = [(y0, h)]                                                 # por encima del hueco del bogie, para que no asome
        for y in (-YP, YP): ext += [(y-HOJA, h), (y-HOJA, ZD), (y+HOJA, ZD), (y+HOJA, h)]
        ext += [(y1, h), (y1, ZC), (y0, ZC)]; panel(P, ext, [hueco(v, P.lv) for v in ventanas(t, s)], lambda y, z: V((s*XI, y, z)), 'interior', (-s, 0, 0))
    for y in (y0, y1):
        if not (y < 0 and CAB(t)): lamina(P, [(-XI, y, ZS), (XI, y, ZS), (XI, y, ZC), (-XI, y, ZC)], 'interior', (0, 1 if y < 0 else -1, 0))
    lamina(P, [(-XI, y0, ZC), (XI, y0, ZC), (XI, y1, ZC), (-XI, y1, ZC)], 'interior', (0, 0, -1)); pf = YP+HOJA+.10; pi_ = YP-HOJA-.10      # mamparas a cada lado de las plataformas
    for a, b, z, z2 in ((y0, -pf-.3, h, h), (-pf-.3, -pf, h, ZS), (-pf, -pi_, ZS, ZS), (-pi_, -pi_+.3, ZS, h), (-pi_+.3, pi_-.3, h, h), (pi_-.3, pi_, h, ZS), (pi_, pf, ZS, ZS), (pf, pf+.3, ZS, h), (pf+.3, y1, h, h)): lamina(P, [(-XI, a, z), (XI, a, z), (XI, b, z2), (-XI, b, z2)], 'suelo', (0, 0, 1))
    for y in (-pf, -pi_, pi_, pf):
        for s in (1, -1): a, b = sorted((s*.36, s*XI)); P.box((a, y-.015, ZS), (b, y+.015, ZC), 'interior', 0)
    dobles = [.86, 2.55, -.86, -2.55]+[e*y for y in (7.88, 9.56, 11.30) for e in ((1,) if t == 'M' else (1, -1))]+([-7.9, -9.5] if t == 'M' else [])
    if t == 'Rc': dobles.remove(-11.30)
    juntos = [(e*(pi_-.10), -e) for e in (1, -1)]+[(pf+.10, 1), (-pf-.10, -1), (y1-.10, -1)]+([(-10.92, 1)] if CAB(t) else [(y0+.10, 1)])
    for y, caras in [(y, (1, -1)) for y in dobles]+[(y, (e,)) for y, e in juntos]:
        for s in (1, -1):
            a, b = sorted((s*.31, s*1.32)); P.box((a, y-.06, h+.30), (b, y+.06, h+1.02), 'skai', .035)
            for e in caras: q = sorted((y+e*.05, y+e*.50)); P.box((a, q[0], h+.28), (b, q[1], h+.43), 'skai', .035)

# ================= BAJOS =================
def bajos(P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'
    y0 = -12.70 if CAB(t) else -(EI-FU)
    for a, b, z in ((y0, -YB-CT-.2, .80), (-YB-CT-.2, -YB+CT+.2, CZ+.02), (-YB+CT+.2, -3.7, .80), (-3.7, 3.7, 1.0), (3.7, YB-CT-.2, .80), (YB-CT-.2, YB+CT+.2, CZ+.02), (YB+CT+.2, EI-FU, .80)): lamina(P, [(-W+.01, a, z), (W-.01, a, z), (W-.01, b, z), (-W+.01, b, z)], 'negro', (0, 0, -1))
    for s in (1, -1): P.box((s*.95, -7.0, .78), (s*1.07, 7.0, 1.0), B, .01)
    def armario(a, b, z, c='cofre', x=1.34, lamas=True):
        P.box((-x, a, z), (x, b, 1.0), c, .02)
        for s in (1, -1):
            n = max(1, round((b-a)/.75)); w = (b-a)/n
            if d2:
                for k in range(n):
                    ya, yb = a+k*w+.04, a+(k+1)*w-.04
                    if lamas and k % 2: lamina(P, [(s*(x+.003), y, z_) for y, z_ in ((ya, z+.07), (yb, z+.07), (yb, .93), (ya, .93))], '#uv', (s, 0, 0), UVR(tex.LAM))
                    else: P.box((s*(x-.01), ya, z+.05), (s*(x+.012), yb, .95), c, .005); P.box((s*(x+.01), (ya+yb)/2-.04, .86), (s*(x+.025), (ya+yb)/2+.04, .89), 'acero', .003)
    def deposito(y, x, r, L, z=None, c=B): P.cyl((x, y-L/2, z or .98-r), (x, y+L/2, z or .98-r), r, 18, c, bev=.03 if d1 else 0); [P.box((x-.02, y+k*L*.3-.03, .98-r), (x+.02, y+k*L*.3+.03, 1.0), B, 0) for k in ((1, -1) if d2 else ())]
    if t == 'M': armario(-3.30, 1.15, .40); armario(1.35, 3.05, .52, B, 1.30, False); deposito(-6.55, -.4, .17, .9); deposito(-6.55, .4, .17, .9)
    elif t == 'Ri':
        armario(1.0, 1.95, .50, B, 1.28, False)
        for x in (-.95, .95): deposito(-1.6, x, .21, 1.5)
        deposito(.2, .6, .16, 1.0); deposito(2.7, -.7, .16, 1.0)
    else:                                                               # grupo motor-generador, bateria y compresor
        deposito(-1.75, .0, .37, 1.3, .60, 'cofre'); deposito(-.45, .0, .31, .9, .60, 'cofre'); P.box((-.6, -2.5, .92), (.6, .1, 1.0), B, .01); armario(.35, 2.0, .46, B, 1.30); deposito(2.75, .8, .17, .9); deposito(2.75, -.8, .17, .9)
        for x in (-1.0, 1.0): P.box((x-.25, -2.2, .55), (x+.25, -1.3, 1.0), B, .02)
    if d2:
        for s in (1, -1): P.tube([(s*.80, -YB+2.0, .92), (s*.80, YB-2.0, .92)], .022, 6, 'cable'); P.tube([(s*.72, -YB+2.0, .90), (s*.72, YB-2.0, .90)], .016, 6, 'oxido')
    # ---- barra de enganche corta, pasarela y mangas de los extremos interiores
    for e in ((1,) if CAB(t) else (1, -1)):
        P.cyl((0, e*(EI-1.0), ZE-.10), (0, e*EI, ZE-.10), .085, 12, 'hierro'); P.box((-.17, e*(EI-.10), ZE-.24), (.17, e*(EI-.012), ZE+.04), 'hierro', .01)
        a, b = sorted((e*(EI-.12), e*(EI-.004))); P.box((-.62, a, 1.10), (.62, b, 3.12), 'goma', .03)
        if d2:
            for x in (-.78, .80): P.tube([(x, e*(EI-.12), 1.0), (x, e*(EI-.06), .80), (x*.9, e*(EI-.04), .62)], .026, 7, 'goma', bend=.08)

# ================= TECHOS =================
ztecho = lambda x: ALTO-R2+math.sqrt(R2*R2-x*x)
def techo_remolque(P, t):
    for y in (-11.05, -8.1, -2.15, 2.15, 8.1, 11.05):
        for x in (-.72, .72): z = ztecho(.72); P.box((x-.13, y-.20, z-.06), (x+.13, y+.20, z+.055), 'techo', .03)
    for y in (-YP, YP): P.box((-.20, y-.24, ALTO-.04), (.20, y+.24, ALTO+.045), 'techo', .03)
def techo_motor(P):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; T = 'gris'
    # ---- carenados laterales: chapa inclinada con tramos ciegos y tramos abiertos por abajo
    ciegos = ((-12.45, -9.97), (-7.27, -5.49), (5.70, 6.90), (11.83, 12.62))
    for s in (1, -1):
        ent = [(1.245, 3.47), (1.055, 3.90), (1.02, 3.935), (.93, 3.935), (.93, 3.56)]; alta = [(1.120, 3.755), (1.055, 3.90), (1.02, 3.935), (.93, 3.935), (.93, 3.80)]
        sec = lambda p, y, k=1.: [V((s*x, y, 3.47+(z-3.47)*k)) for x, z in p][::s]
        for i, (a, b) in enumerate(ciegos):
            r = [sec(ent, a+.35, 1) if i == 0 else sec(ent, a), sec(ent, b-.25 if i == 3 else b)]
            if i == 0: r = [sec(ent, a, .35)]+r
            if i == 3: r += [sec(ent, b, .35)]
            P.loft(r, T)
            if d2 and b-a > 1: c = (a+b)/2; P.prism([(s*1.225, 3.53), (s*1.085, 3.85), (s*1.095, 3.855), (s*1.235, 3.535)], 'y', c-.55, c+.55, 'techo')
        for (_, a), (b, _) in zip(ciegos, ciegos[1:]):
            P.loft([sec(alta, a), sec(alta, b)], T); lamina(P, [(s*.95, a, 3.55), (s*.95, b, 3.55), (s*.95, b, 3.82), (s*.95, a, 3.82)], 'negro', (s, 0, 0))
            if d2:
                n = max(2, round((b-a)/.9))
                for k in range(1, n): y = a+(b-a)*k/n; P.viga((s*1.20, y, 3.50), (s*1.09, y, 3.78), .04, .02, (s, 0, .4), T)
    # ---- resistencias de arranque y freno, en su jaula
    y0, y1, n = -5.42, 5.62, (16, 16, 4)[lv]; w = (y1-y0-.5)/n; zt = 4.26
    P.box((-.70, y0, ALTO-.06), (.70, y1, ALTO+.05), T, .01)
    for k in range(n):
        a = y0+.25+k*w; b = a+w-.06; P.box((-.60, a, ALTO+.05), (.60, b, 4.17), 'cofre', .01)
        for s in (1, -1): lamina(P, [(s*.604, y, z) for y, z in ((a, ALTO+.07), (b, ALTO+.07), (b, 4.15), (a, 4.15))], '#uv', (s, 0, 0), UVR(tex.RES))
    P.box((-.64, y0+.32, zt-.030), (.64, y1-.32, zt), T, .006)
    if d2:
        r = .016
        for k in range(0, n+1, 1 if d1 else 2):
            y = y0+.25+k*w-.03
            for s in (1, -1): P.tube([(s*.74, y, ALTO-.03), (s*.74, y, 4.06), (s*.62, y, zt-.02)], r, 6, T)
        for s in (1, -1):
            for x, z in ((.74, 4.06), (.74, 3.88)): P.tube([(s*x, y0+.10, z), (s*x, y1-.10, z)], r, 6, T)
            for y, k in ((y0, 1), (y1, -1)): P.tube([(s*.74, y, ALTO), (s*.62, y+k*.34, zt-.02)], r, 6, T)
    for y, k in ((y0, 1), (y1, -1)): lamina(P, [(-.70, y, ALTO+.04), (.70, y, ALTO+.04), (.60, y+k*.32, zt-.02), (-.60, y+k*.32, zt-.02)], T, (0, -k, .3))
    # ---- alta tension: pararrayos, disyuntor y barras de los pantografos a las resistencias
    r269.aislador(P, .45, -8.05, .36, .08, ALTO, 5); r269.aislador(P, -.45, 8.05, .36, .08, ALTO, 5); P.box((-.55, -7.75, ALTO-.05), (.05, -6.75, ALTO+.16), T, .02); P.box((-.35, 6.75, ALTO-.05), (.35, 7.55, ALTO+.14), T, .02)
    if d2:
        for e in (1, -1):
            for y in (6.0, 8.3): r269.aislador(P, .10*e, e*y, .20, .06, ALTO, 3)
            P.tube([(.05*e, e*9.0, ALTO+.24), (.10*e, e*8.3, ALTO+.21), (.10*e, e*5.6, ALTO+.21)], .014, 6, 'oxido')

# ================= BOGIES (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'; h = EMP[t]/2; r = RR[t]; motor = t == 'M'
    for s in (1, -1):
        X = (s, 0, 0)
        P.prism([(-h-.46, .80), (-h-.40, .93), (-.80, .93), (-.48, .74), (.48, .74), (.80, .93), (h+.40, .93), (h+.46, .80), (.86, .77), (.52, .52), (-.52, .52), (-.86, .77)], 'x', s*1.00, s*1.16, B, .008 if d1 else 0)
        # suspension secundaria: balon neumatico bajo la traviesa
        P.lathe((s*1.08, 0, .73), (0, 0, 1), [(.20, 0), (.255, .035), (.262, .075), (.235, .115), (.262, .155), (.255, .20), (.20, .235)] if d2 else [(.25, 0), (.25, .235)], 22, 'goma'); P.box((s*.80, -.30, .955), (s*1.34, .30, 1.02), B, .012)
        if d2:
            P.cyl((s*1.27, -.42, .55), (s*1.27, -.42, .80), .042, 10, B); P.cyl((s*1.27, -.42, .80), (s*1.27, -.42, 1.0), .024, 8, 'acero'); P.box((s*1.14, -.47, .53), (s*1.31, -.37, .57), B, .004)          # amortiguador vertical
            P.cyl((s*1.29, .42, .84), (s*1.29, .86, .84), .042, 10, B); P.cyl((s*1.29, .84, .84), (s*1.29, 1.16, .84), .024, 8, 'acero'); P.box((s*1.14, 1.12, .78), (s*1.33, 1.22, .92), B, .008)                 # antilazo
            P.tube([(s*1.22, -.36, .60), (s*1.22, .36, .60)], .030, 8, B)
        for y in (-h, h):
            e = 1 if y > 0 else -1
            # caja de grasa con un muelle helicoidal a cada lado
            P.box((s*1.0, y-.40, r-.17), (s*1.25, y+.40, r-.115), B, .01); P.box((s*.99, y-.15, r-.13), (s*1.24, y+.15, r+.16), B, .03); P.lathe((s*1.22, y, r), X, [(.150, 0), (.150, .05), (.120, .068), (.075, .072), (.07, .095), (0, .10)], 18, B)
            if d1:
                for k in range(6): a = k*pi/3; P.bolt((s*1.287, y+.10*cos(a), r+.10*sin(a)), X, .012, 'acero')
            for k in (1, -1):
                f = lambda z: V((s*1.12, y+k*.285, z)); za = r-.115
                if d1: P.coil(f(za), f(.84), .092, .019, 4.6, 'muelle', seg=10, n=5); P.cyl(f(za), f(.84), .055, 9, 'negro')
                else: P.cyl(f(za), f(.84), .105, 10, 'muelle')
                if d2: P.cyl(f(.82), f(.845), .115, 12, B)
            if d2:                                                      # brazo de guiado, arenero y quitapiedras
                P.viga((s*1.20, y-e*.18, r), (s*1.20, y-e*.72, .66), .07, .05, X, B, .004); P.box((s*.72, y+e*(r+.10), .13), (s*.82, y+e*(r+.125), .80), B, .003) if e < 0 else None; P.tube([(s*1.02, y+e*.42, .80), (s*.90, y+e*(r+.06), .40), (s*.83, y+e*(r+.02), .10)], .016, 6, 'acero', bend=.08)
                if d1: P.tube([(s*1.28, y, r+.05), (s*1.30, y-e*.12, r+.25), (s*1.18, y-e*.35, .95)], .012, 5, 'cable', bend=.06)
        # patin electromagnetico entre ruedas
        P.box((s*.76, -.62, .075), (s*.86, .62, .19), 'hierro', .012)
        if d2:
            for y in (-.45, .45): P.box((s*.79, y-.03, .18), (s*.83, y+.03, .56), B, .003)
            P.box((s*.74, -.50, .52), (s*1.02, .50, .58), B, .006)
    for y in (-.32, .32): P.box((-1.02, y-.10, .58), (1.02, y+.10, .80), B, .015)
    P.box((-1.02, -.16, .955), (1.02, .16, 1.10), B, .02); P.cyl((0, 0, .60), (0, 0, 1.12), .13, 14, B)
    for y in (-h-.42, h+.42): P.box((-1.02, y-.035, .80), (1.02, y+.035, .90), B, .008)
    if motor:
        for e in (1, -1): P.cyl((-.55*e, e*(h-.52), .56), (.42*e, e*(h-.52), .56), .27, 18, 'negro', bev=.03 if d1 else 0); P.box((-.50*e, e*(h-.80), .62), (.36*e, e*(h-.30), .84), 'negro', .03); P.prism([(e*(h-.66), .40), (e*(h+.24), .30), (e*(h+.24), .72), (e*(h-.50), .80)], 'x', .46*e, .62*e, B)
    elif d2:
        for y in (-h, h):
            for x in (-.42, .42): e = 1 if y > 0 else -1; P.box((x-.09, y-e*.42, r-.10), (x+.09, y-e*.20, r+.16), 'cofre', .02)
def eje(P, t):
    r = RR[t]; q = [(.09, .72), (.09, .92), (.15, .92), (.18, .885), (r-.17, .872), (r-.085, .90), (r-.025, .905), (r-.0025, .90), (r, .834), (r+.0035, .80), (r+.013, .782), (r+.0285, .772), (r+.0285, .757), (r+.015, .747), (r-.08, .747), (r-.12, .765), (.20, .79), (.15, .72)]
    if P.lv == 1: q = [(.09, .92), (.18, .885), (r-.17, .872), (r-.025, .905), (r-.0025, .90), (r+.0035, .80), (r+.0285, .765), (r-.08, .747), (.15, .72)]
    i0, i1 = (7, 12) if P.lv == 0 else (4, 5)
    for s in (1, -1):
        if P.lv < 2: k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(a, x*s) for a, x in q+q[:1]], 40, 'rueda', False); P.c[k+i0*n:k+i1*n] = ['pulido']*((i1-i0)*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (r-.0025, .90), (r+.003, .80), (r+.0285, .757), (0, .747)], 40, 'rueda', False)
        P.cyl((s*.90, 0, 0), (s*1.05, 0, 0), .075, 12, 'acero')
        if t != 'M': P.cyl((s*.42-.045, 0, 0), (s*.42+.045, 0, 0), .33, 24, 'hierro'); P.cyl((s*.42-.07, 0, 0), (s*.42+.07, 0, 0), .15, 14, 'polvo') if P.lv < 2 else None
    P.cyl((-.76, 0, 0), (.76, 0, 0), .085, 14, 'polvo')

# ================= MATERIALES Y MONTAJE =================
def materiales():
    def img(n, cs): i = bpy.data.images.load(f'{SAL}/{n}'); i.colorspace_settings.name = cs; return i
    m = bpy.data.materials.new('M_440'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = []
    for f, cs in (('T_440_Color.png', 'sRGB'), ('T_440_Normal.png', 'Non-Color'), ('T_440_ORM.png', 'Non-Color')): q = N.new('ShaderNodeTexImage'); q.image = img(f, cs); t.append(q)
    nm = N.new('ShaderNodeNormalMap'); sp = N.new('ShaderNodeSeparateColor'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    for a, c in ((t[0].outputs[0], mx.inputs[6]), (va.outputs[0], mx.inputs[7]), (mx.outputs[2], b.inputs['Base Color']), (t[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal']), (t[2].outputs[0], sp.inputs[0]), (sp.outputs[1], b.inputs['Roughness']), (sp.outputs[2], b.inputs['Metallic'])): L.new(a, c)
    g = bpy.data.materials.new('M_Cristal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .028, .032, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .50; g.surface_render_method = 'BLENDED'
    f = bpy.data.materials.new('M_Faro'); f.use_nodes = True; b = f.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .90, .74, 1); b.inputs['Emission Color'].default_value = (1, .74, .46, 1); b.inputs['Emission Strength'].default_value = .4
    MAT.update({'m': m, '$cristal': g, '$faro': f})

def pista(o, name, canal, fr):
    """accion con interpolacion lineal guardada como pista NLA; deja la pieza en su pose"""
    act = bpy.data.actions.new(f'{name}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; r0 = getattr(o, canal).copy()
    for f, v in fr: setattr(o, canal, v); o.keyframe_insert(canal, frame=f)
    for kp in [kp for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves for kp in fc.keyframe_points]: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.action_slot = slot; tr.mute = True; setattr(o, canal, r0)

YPAN = 10.20                                                            # pivote de los pantografos; el codo mira al centro del coche
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_440_'+t, 2); cj = caja(t, lv); P = P3(lv); G = P3(lv)
    costados(P, G, t); bajos(P, t)
    if CAB(t): cabina(P, G, t)
    techo_motor(P) if t == 'M' else techo_remolque(P, t)
    if lv < 2: interior(P, t)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2: hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{1 if k < 0 else 2}', puertas, s, k), s, k) for s in (1, -1) for k in (-1, 1)]
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -EC if CAB(t) else -EI), (2, EI)): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    r = RR[t]; h = EMP[t]/2; b1 = pieza('Bogie_1', bogie, t, M=Matrix.Translation((0, 0, -r))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, r); b2.location = (0, YB, r); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza('Eje_1', eje, t); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-h, h, h, -h)): e.parent = b; e.location = (0, y, 0)
    pan = []
    if t == 'M':                                                        # los de la 269, con la base corrida a su sitio
        q0 = [pieza(f'Panto_1_{n}', f) for f, n in ((r269.pbase, 'base'), (r269.plow, 'brazo_inferior'), (r269.pup, 'brazo_superior'), (r269.phead, 'mesilla'))]
        for i in (1, 2):
            rz = vacio(f'Pantografo_{i}'); rz.parent = root; q = q0 if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in q0]; dy = -YPAN-r269.YPB; rz.location = (0, dy if i == 1 else -dy, 0); rz.rotation_euler = (0, 0, 0 if i == 1 else pi)
            a, lo, up, hd = q; a.parent = lo.parent = rz; up.parent = lo; hd.parent = up; lo.location = (0, r269.YPB, r269.ZP); up.location = (0, r269.L1, 0); hd.location = (0, -r269.L2, 0); pan.append((lo, up, hd))
            for o, g in zip((lo, up, hd), r269.giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g                          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data                            # chapas de muchos lados: un solo tono, sin sombras triangulares
    uvd = det.data.uv_layers[0].data; u0, v0, v1 = tex.ROT[0]/tex.N, 1-(tex.PY+400)/tex.N, 1-tex.PY/tex.N
    for p in det.data.polygons:
        q = uvd[p.loop_indices[0]].uv
        if q.x > u0 and v0 < q.y < v1:                                  # los rotulos, como la pintura de la caja
            for i in p.loop_indices: a[i].color = (1, 1, 1, 1)
        if len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    for o in [cj]+[h_[0] for h_ in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))        # la pintura lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', 'rotation_euler', [(f, ((1 if i < 2 else -1)*2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (0, k*.70*(lambda u: u*u*(3-2*u))((f-1)/45), 0)) for f in range(1, 47, 5)])
        for k in range(len(pan)):
            fr = [[], [], []]
            for f in range(1, 122, 6):
                u = (f-1)/120; u = u*u*(3-2*u)
                for L, g in zip(fr, r269.giros(math.radians(3+28*u))): L.append((f, g))
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', 'rotation_euler', L)
    col = bpy.data.collections.new(f'{t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{t} LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if '_2' not in k or 'Puertas' in k}, flush=True); return col

def main():
    t0 = time.time(); OUT = SAL+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); materiales(); solo = sys.argv[1:] or ['M', 'Ri', 'Rc']
    for lv in (0, 1, 2):
        if lv:                                                          # texturas mas pequenas en los niveles lejanos
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for t in solo:
            c = montar(t, lv)
            for o in bpy.data.objects: o.select_set(o.name in c.objects)
            pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_440_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:                                         # libera los nombres para el coche siguiente
                if not o.name.startswith('Renfe_440'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    x = 0; vl = bpy.context.view_layer.layer_collection                 # en el .blend la unidad aparece formada: M delante, Ri y Rc girado
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    if len(solo) == 3:
        for lv in ('', '_LOD1', '_LOD2'):
            O = bpy.data.objects; O['Renfe_440_Ri'+lv].location.y = EI*2; O['Renfe_440_Rc'+lv].location.y = EI*4; O['Renfe_440_Rc'+lv].rotation_euler.z = pi
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_440.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
