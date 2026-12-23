"""Renfe 7621 (276-021): geometria en tres niveles de detalle, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
Las herramientas de mallas, los ejes y la exportacion son los de la 269; lo demas es propio."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
def cargar(n, f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
r9 = cargar('modelo_269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); tex = cargar('texturas_276', AQUI+'/texturas.py'); r9.tex = tex
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, Casco, lamina, marco, UVR, rr, MAT = r9.P3, r9.oclusion, r9.roundpoly, r9.Casco, r9.lamina, r9.marco, r9.UVR, r9.rr, r9.MAT; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- datos publicados
TOPES, PIV, RR, ANCHO = 18.932, 9.47, .625, 3.055
# ---- cotas medidas en las fotos de fabrica, con la camara reconstruida (ver README)
EMP, W, TAP = 2.30, 1.475, .017                                # entre ejes seguidos; semiancho; lo que se cierra el costado por metro de altura
VP, XF, RY, W_R = .075, 1.055, .17, .72                        # quilla del frente; donde empieza la esquina; fondo de la esquina; peso de su curva
ZY = ([.40, 1.20, 1.66, 2.62, 3.32], [8.865, 8.885, 8.865, 8.775, 8.735])          # perfil del frente en el eje: z, |y|
ZS, ZG, ZC = 1.205, 3.20, 3.597                                # bajo del costado, arranque del techo, cumbre del techo de cabina
LADO = [(0, 3.20), (.014, 3.275), (.050, 3.345), (.095, 3.395), (.15, 3.435), (.27, 3.503), (.42, 3.545)]          # (metido, z) del canto del techo en el costado
FREN = [(0, 3.20), (.004, 3.26), (.0069, 3.32), (.034, 3.405), (.090, 3.485), (.19, 3.545), (.36, 3.578)]; CAE = (0, 0, 0, .25, .6, .85, 1)          # y en el frente; caida hacia los lados
PANZA = [(0, .75), (.022, .64), (.075, .56), (.16, .515), (.27, .50)]          # canto de abajo del faldon
ARCO = [(-6.80, ZS), (-7.30, 1.192), (-7.60, 1.160), (-7.83, 1.085), (-8.01, .975), (-8.15, .86), (-8.235, .75)]; ARCO_B = [-8.235, -8.30, -8.34, -8.36, -8.365]          # hueco del bogie, lado de la cabina
QUILLA = [(-1.045, .75), (-1.12, .86), (-1.30, 1.03), (-1.55, 1.125), (-1.90, 1.185), (-2.25, ZS)]; QUILLA_B = [-1.045, -.985, -.955, -.95, -.95]          # y del faldon central
OJOS = (1.42, 3.75); ZO, RO = 2.87, .222; VC = ((-8.075, 2.605), (-7.345, 3.180)); PAR = [(.045, 2.685), (1.015, 2.685), (1.015, 3.245), (.045, 3.245)]
YT, YR = 7.20, 7.62                                            # marquesina: fin del tramo recto y punta de la rampa

wz = lambda z: W-TAP*max(0, z-1.2)
def yf(x, z): return float(np.interp(z, *ZY))-VP*abs(x)
F = lambda x, z, o=0.: V((x, -yf(x, z)-o, z))
def esquina(z, t):
    """contorno de la esquina +X a la altura z: punto y normal; t = 0 en el frente, 1 en el costado"""
    A = V((XF, -yf(XF, z), z)); E = V((wz(z), -yf(wz(z), z), z)); B = V((wz(z), E.y+RY, z)); a, b, c = (1-t)**2, 2*t*(1-t)*W_R, t*t; p = (A*a+E*b+B*c)/(a+b+c)
    d0 = (E-A).normalized(); d1 = (B-E).normalized(); k = (t*(W_R+(1-W_R)*t)/((1-t)*(W_R+(1-W_R)*(1-t))+t*(W_R+(1-W_R)*t))); d = (d0*(1-k)*(B-E).length+d1*k*(E-A).length).normalized() if 0 < t < 1 else (d0 if t == 0 else d1); return p, V((d.y, -d.x, 0))
def piel(x, z, o=0.):
    """punto y normal del morro (+X) en x, z, aunque x caiga ya en la esquina"""
    n = V((VP, -1, 0)).normalized()
    if x <= XF: return F(x, z)+n*o, n
    a, b = 0., 1.
    for _ in range(24): m = (a+b)/2; a, b = (m, b) if esquina(z, m)[0].x < x else (a, m)
    p, n = esquina(z, a); return p+n*o, n
def cont(z, o=0., n=6, y1=None):
    """contorno +X del morro a la altura z, separado o: del eje al costado"""
    q = [(F(0, z), V((VP, -1, 0)).normalized()), (F(XF, z), V((VP, -1, 0)).normalized())]+[esquina(z, k/n) for k in range(1, n+1)]+([(V((wz(z), y1, z)), V((1, 0, 0)))] if y1 is not None else []); return [p+m*o for p, m in q], [m for _, m in q]
def huecos(lv):
    n = (5, 2, 1)[lv]; r = lambda q: q if lv < 2 else 0; m = (28, 14, 8)[lv]; O = {f'o{i}': [(-y+RO*cos(2*pi*k/m), ZO+RO*sin(2*pi*k/m)) for k in range(m)] for i, y in enumerate(OJOS)}
    a, b, c, d = PAR; q = lambda p, u, v, r_: [p] if lv == 2 else [(u+r_*cos(t), v+r_*sin(t)) for t in [math.radians(t) for t in np.linspace(*((-90, 0) if v < 3 else (0, 90)), n+2)]]
    return {**O, 'cab': rr(*VC, r(.095), n), 'par': [a]+q(b, 1.015-.05, 2.685+.05, .05)+q(c, 1.015-.155, 3.245-.155, .155)+[d]}

def caja(lv):
    C = Casco(); H = huecos(lv); na = (8, 5, 2)[lv]; T = [k/na for k in range(na+1)]; jt = (range(7), (0, 2, 3, 4, 5, 6), (0, 2, 4, 6))[lv]
    for M in (I4, ROT):
        C.M = M
        for s in (1, -1):
            esp = lambda v: V((s*v[0], v[1], v[2])); ul = (lambda p: tex.uv_lado(min(p[1], -1e-5), p[2], 0)) if s > 0 else (lambda p: tex.uv_lado(max(-p[1], 1e-5), p[2], 1)); uf = lambda p: tex.uv_frente(s*p[0], p[2])
            def quad(ps, ns, frente): C.cara([esp(p) for p in ps], [esp(n) for n in ns], [(uf if frente else ul)(p) for p in ps])
            yb = lambda z: esquina(z, 1)[0].y; zl = [.75, 1.20, 1.66, 2.62, ZG] if lv < 2 else [.75, 1.20, 2.62, ZG]
            # ---- costado: un paño por debajo de 1,2 y otro, algo cerrado, por encima
            C.panel([(0, 1.2), (yb(1.2), 1.2), (yb(.75), .75)]+(ARCO if lv < 2 else ARCO[::2])[::-1]+QUILLA[::-1][::1 if lv < 2 else 2]+([] if lv < 2 else [QUILLA[0]])+[(0, .75)], [], lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: ul((0, y, z)))
            C.panel([(0, 1.2), (0, ZG)]+[(yb(z), z) for z in zl[::-1] if z >= 1.2], [H['o0'], H['o1'], H['cab']], lambda y, z: (s*wz(z), y, z), (s, 0, TAP), lambda y, z: ul((0, y, z)))
            # ---- frente en V y esquina
            nf = lambda a, b: V((VP, -1, (yf(0, a)-yf(0, b))/(b-a))).normalized()
            for a, b in zip(zl, zl[1:]+[None]):
                if a == zl[-1]: break
                if a >= 2.6: b = 3.32
                n = nf(a, b); x0 = .26 if a < 1.1 else 0; q = [(x0, a), (XF, a), (XF, b), (x0, b)]; C.panel(q, [H['par']] if b > 3.2 else [], lambda x, z: esp(F(x, z)), esp(n), lambda x, z: tex.uv_frente(s*x, z))
            for a, b in zip(zl, zl[1:]):
                n = nf(a, b)
                for t0, t1 in zip(T, T[1:]):
                    q = [esquina(a, t0), esquina(a, t1), esquina(b, t1), esquina(b, t0)]; quad([p for p, _ in q], [V((m.x, m.y, n.z*(1-t))).normalized() for (_, m), t in zip(q, (t0, t1, t1, t0))], t0 < .5)
            # ---- cantos de abajo: faldon del morro y faldon central
            def malla(G, frente, tapa=None, n0=None, sg=1):
                """rejilla de puntos con normales suaves calculadas de la propia rejilla"""
                n, m = len(G), len(G[0]); g = lambda i, j: G[max(0, min(n-1, i))][max(0, min(m-1, j))]
                def nn(i, j): v = (g(i+1, j)-g(i-1, j)).cross(g(i, j+1)-g(i, j-1))*sg; return v.normalized() if v.length > 1e-7 and frente != 'techo' else V((.10*g(i, j).x, 0, 1)).normalized()
                N_ = [[n0(i) if n0 and j == 0 else nn(i, j) for j in range(m)] for i in range(n)]
                for i in range(n-1):
                    for j in range(m-1):
                        q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; ps = [G[a][b] for a, b in q]; ns = [N_[a][b] for a, b in q]; k = (ps[1]-ps[0]).cross(ps[2]-ps[0])+(ps[2]-ps[0]).cross(ps[3]-ps[0])
                        if tapa and tapa(i, j): continue
                        f = frente(i) if callable(frente) else frente
                        C.cara([esp(p) for p in ps], [esp(a) for a in ns], [tex.uv_zona('techo', p.y+20, p.x*s+1.5) if f == 'techo' else (uf if f else ul)(p) for p in ps])
            RB = PANZA if lv < 2 else PANZA[::2]; ab = ARCO_B if lv < 2 else ARCO_B[::2]; qb = QUILLA_B if lv < 2 else QUILLA_B[::2]; G = []
            for x in (.26, .7): G.append([F(x, z, -d) for d, z in RB])
            for t in T: G.append([(lambda q: q[0]-q[1]*d+V((0, 0, z-.75)))(esquina(.75, t)) for d, z in RB])
            G.append([V((W-d, y, z)) for (d, z), y in zip(RB, ab)]); malla(G, lambda i: i < 2+na//2, sg=-1)
            malla([[V((W-d, 0, z-.0)) for d, z in RB], [V((W-d, y, z)) for (d, z), y in zip(RB, qb)]][::-1], False)
            for a, b in (((0, -.95), (0, 0)),): C.cara([esp(V(p)) for p in ((W-.27, -.95, .50), (W-.27, 0, .50), (0, 0, .50), (0, -.95, .50))], [(0, 0, -1)]*4, [tex.sw('bastidor')]*4)
            # ---- techo de la cabina: canto redondeado y lomo; entre cabinas solo queda el arranque, bajo la marquesina
            col = [('f', x) for x in ((0, .35, .7) if lv < 2 else (0, ))]+[('e', t) for t in T]+[('l', y) for y in (-8.2, -YR+.02)]; mid = [('l', -YR+.02), ('l', -4.), ('l', 0.)]
            def anillo(q, j):
                k, a = q; w = 0 if k == 'f' else 1 if k == 'l' else a*a*(3-2*a); d = FREN[j][0]*(1-w)+LADO[j][0]*w; z = FREN[j][1]*(1-w)+LADO[j][1]*w
                p, n = (F(a, ZG), V((VP, -1, 0)).normalized()) if k == 'f' else esquina(ZG, a) if k == 'e' else (V((wz(ZG), a, ZG)), V((1, 0, 0))); 
                if k == 'e':          # en la esquina los anillos van hacia un punto interior: retranqueados en paralelo se cruzarian
                    f = FREN[j][0]/FREN[-1][0]*(1-w)+LADO[j][0]/LADO[-1][0]*w; A = esquina(ZG, 0)[0]-V((VP, -1, 0)).normalized()*FREN[-1][0]; p = p.lerp(A.lerp(V((wz(ZG)-LADO[-1][0], -8.23, ZG)), w), f)
                else: p = p-n*d
                p.x = max(0, p.x); p.z = z-.095*(p.x/1.2)**2*CAE[j]*(1-w); return p
            G = [[anillo(q, j) for j in jt] for q in col]; nfx = sum(q[0] == 'f' for q in col); nq = lambda Q: lambda i: V((VP, -1, .03)).normalized() if Q[i][0] == 'f' else V((1, 0, TAP)) if Q[i][0] == 'l' else (lambda m: V((m.x, m.y, .02)).normalized())(esquina(ZG, Q[i][1])[1]); malla(G, lambda i: i < nfx+na//2, lambda i, j: i < nfx and jt[j] < 2, nq(col))
            malla([[anillo(q, j) for j in jt if j <= 4] for q in mid], False, None, nq(mid))
            ns = (5, 3, 2)[lv]; B0 = [g[-1] for g in G]
            def lomo(p, u): g = max(0, min(1, (8.40-abs(p.y))/.45)); zc = FREN[-1][1]+(ZC-FREN[-1][1])*g*g*(3-2*g); return V((p.x*u, p.y, p.z+(zc-p.z)*(1-u*u)))
            malla([[lomo(p, 1-k/ns) for k in range(ns+1)] for p in B0], 'techo')
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= AYUDAS =================
def cinta(P, pts, ns, w, t, col, up=None):
    """moldura plana que sigue una linea sobre la chapa: ancho w, grueso t"""
    pts = [V(p) for p in pts]; rg = []
    for i, (p, n) in enumerate(zip(pts, ns)):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); n = V(n).normalized(); u = n.cross(d).normalized()*w/2; rg.append([p-u-n*.004, p-u+n*t, p+u+n*t, p+u-n*.004])
    P.loft(rg, col)
def zona(P, q, out, k='techo'):
    """chapa sucia, con la textura en metros"""
    q = [V(p) for p in q]; o = V(out); lamina(P, q, '#uv', out, [tex.uv_zona(k, p.y+20, p.x+1.5) for p in q])
def placa(P, c, u, v, R, t=.006, col='negro'):
    """placa con rotulo: centro, semiejes horizontal y vertical, y rectangulo de la textura"""
    c, u, v = V(c), V(u), V(v); n = u.cross(v).normalized(); q = [c-u-v, c+u-v, c+u+v, c-u+v]; P.loft([[p-n*.004 for p in q], [p+n*t for p in q]], col); lamina(P, [p+n*(t+.0008) for p in q], '#uv', n, UVR(R))

# ================= CABINA Y TESTERO =================
def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); bv = lambda q: q if d1 else 0; FN = V((0, -1, 0))
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(wz(z)+o), y, z)); FS = lambda x, z, o=0.: F(s*x, z, o); X = (s, 0, 0); esp = lambda v: V((s*v[0], v[1], v[2]))
        # ---- parabrisas de marco de aluminio, con su disco giratorio
        marco(P, H['par'], FS, -.010, .036, -.05, .012, 'alu'); lamina(G, [FS(a, b, -.020) for a, b in H['par']], '$cristal', FN)
        if d2:
            o = FS(.533, 2.965, -.018); P.lathe(o, FN, [(.212, 0), (.212, .012), (.232, .012), (.232, 0)], 28, 'acero', False); P.lathe(o, FN, [(.022, 0), (.022, .02), (0, .024)], 8, 'acero')
            a = FS(.60 if s > 0 else .40, 3.40, .0); P.lathe(a+V((0, .02, 0)), FN, [(.022, 0), (.022, .05), (0, .055)], 8, 'acero'); b = FS(.47 if s > 0 else .50, 2.98, .024); P.tube([a+V((0, -.02, 0)), b], .006, 5, 'acero'); P.tube([b+(a-b)*.55+V((0, .008, 0)), b+(a-b)*-.38+V((0, .008, 0))], .008, 5, 'goma')          # limpiaparabrisas
            P.tube([FS(x, z, .012) for x, z in [(.55, 3.318), (.86, 3.318)]+[(.86+.205*sin(t), 3.113+.205*cos(t)) for t in (.4, .8, 1.2, 1.57)]+[(1.066, 3.05)]], .008, 5, 'claro')          # vierteaguas
        # ---- ventanilla
        marco(P, H['cab'], S, -.010, .036, -.05, .012, 'alu'); lamina(G, [S(a, b, -.02) for a, b in H['cab']], '$cristal', X)
        if d2:
            P.box(S(-7.722, 2.61, -.03), S(-7.698, 3.175, -.008), 'alu', 0)
            P.tube([S(y, z, .012) for y, z in [(-8.128, 3.0), (-8.128, 3.12)]+[(-8.022-.106*cos(t), 3.12+.106*sin(t)) for t in (.5, 1.05, 1.57)]+[(-7.40, 3.226)]+[(-7.398+.106*sin(t), 3.12+.106*cos(t)) for t in (.5, 1.05, 1.57)]+[(-7.292, 3.0)]], .008, 5, 'claro')
        # ---- puerta: vierteaguas, estribo, manilla y los dos pasamanos largos
        a, b, z0, z1, r = tex.PUERTA
        if d2:
            P.tube([S(-y, z, .012) for y, z in [(a-.03, z1-.20)]+[(a+r-.03-r*cos(t), z1-r+.035+r*sin(t)) for t in (0, .4, .8, 1.2, 1.57)]+[(b-r+.03+r*sin(t), z1-r+.035+r*cos(t)) for t in (0, .4, .8, 1.2, 1.57)]+[(b+.03, z1-.20)]], .008, 5, 'claro')
            P.box(S(-b+.02, 1.545, -.005), S(-a-.02, 1.575, .035), 'alu', bv(.004)); P.lathe(S(-a-.055, 2.13, 0), X, [(.022, 0), (.022, .02), (0, .024)], 8, 'cromo'); P.box(S(-a-.16, 2.122, .012), S(-a-.045, 2.140, .024), 'cromo', .003)
        for y in (-a+.065, -b-.055):
            P.tube([S(y, 1.30, .042), S(y, 2.68, .042)], .0135, 8, 'alu')
            for z in (1.27, 2.71) if d2 else (): P.box(S(y-.018, z-.045, -.003), S(y+.018, z+.045, .010), 'alu', bv(.003)); P.tube([S(y, z, .0), S(y, z, .042), S(y, z+(.05 if z < 2 else -.05), .042)], .0135, 6, 'alu', bend=.015 if d1 else 0, seg=2)
        # ---- molduras del costado y del frente, con el arco sobre el faro
        N1 = (6, 4, 2)[lv]; q, m = cont(tex.B1, 0, N1, 0.); k0 = len(q)-1
        A_ = tex.arco((12, 6, 3)[lv]) if d2 else tex.arco(3)[::2]+[tex.arco(3)[-1]]; Li = [tuple(esp(v) for v in piel(x, z)) for x, z in A_]; ye = piel(*A_[-1])[0].y; Li += [(esp(p), esp(n)) for p, n in zip(q, m) if p.x > XF and p.y > ye+.02]; cinta(P, [p for p, _ in Li], [n for _, n in Li], .030, .009, 'alu')
        q, m = cont(tex.B3, 0, N1, 0.); P.viga(S(-7.2, tex.B3, .003), S(0, tex.B3, .003), .026, .014, X, 'alu', 0); d1 and P.viga(S(-5.92, tex.B2, .002), S(0, tex.B2, .002), .010, .008, X, 'alu', 0)
        if d1: [P.bolt(FS(x, z, .009), FN, .006, 'acero') for x, z in [(.18, tex.ZF), (.36, tex.ZF), (.51, 1.80), (.60, 2.02), (.825, 2.115), (1.04, 2.03)]]
        # ---- barra de arriba y perfil de abajo, que rodean el morro
        for z, o, r, y1 in ((2.425, .036, .0125, -7.22), (tex.B3, .038, .0125, -7.20)):
            q, _ = cont(z, o, (8, 5, 2)[lv], y1); P.tube([esp(p) for p in q]+([S(y1, z, 0)] if d2 else []), r, 7, 'claro' if z > 2 else 'alu')
            if d2 and z > 2: [P.cyl(p, p2, .010, 5, 'claro') for p, p2 in [(FS(x, z, -.005), FS(x, z, o)) for x in (.14, .62, 1.02)]+[(S(y, z, -.005), S(y, z, o)) for y in (-8.35, -7.8)]]
            if d1 and z < 2: q, m = cont(z, .018, 8, y1); cinta(P, [esp(p) for p in q], [esp(n) for n in m], .010, .02, 'alu')
        # ---- faros: cubeta ancha cromada, aro verde y optica saliente
        o = FS(.825, 1.835); k = (28, 14, 10)[lv]; R_ = lambda pf, c, n=k: P.lathe(o, FN, pf, 30, c, False)
        if d2:
            R_([(.232, -.03), (.232, .020), (.216, .030), (.196, .022), (.168, .030)] if d1 else [(.232, -.03), (.23, .028), (.168, .030)], 'cromo'); R_([(.168, .030), (.164, .070), (.150, .076)], 'oscuro'); R_([(.150, .076), (.147, .112), (.138, .120), (.126, .116), (.122, .092)] if d1 else [(.150, .076), (.147, .118), (.122, .11)], 'cromo'); d1 and R_([(.122, .092), (.07, .060), (.02, .045)], 'optica')
            P.lathe(o, FN, [(.123, .100), (.09, .122), (.04, .134), (0, .137)] if d1 else [(.123, .1), (.07, .128), (0, .137)], 24, '$faro')
        else: P.lathe(o, FN, [(.232, 0), (.232, .02), (.15, .03), (.147, .115)], 24, 'cromo'); P.lathe(o, FN, [(.125, .10), (0, .137)], 24, '$faro')
        # ---- luces pequenas del techo
        o = V((s*.915, -8.70, 3.405)); (d2 or None) and P.lathe(o+V((0, .36, .01)), FN, [(.03, 0), (.062, .10), (.080, .24), (.082, .345)] if d1 else [(.05, 0), (.082, .345)], 16, 'claro'); P.lathe(o, FN, [(.082, -.02), (.097, -.015), (.097, .02), (.088, .028), (.074, .026), (.070, .006)] if d1 else [(.095, -.02), (.09, .025), (.07, .02)], 20, 'oscuro', False); P.lathe(o, FN, [(.072, .004), (.05, .018), (0, .026)], 16, '$faro'); d1 and P.lathe(o, FN, [(.078, .026), (.074, .030), (.068, .027)], 20, 'cromo', False)
        # ---- cajas del mando multiple, bicolores como la chapa
        for a, b, c in ((1.232, 1.345, 'claro'), (1.345, 1.455, 'oscuro')): P.box((s*.370, -8.985, a), (s*.700, -8.80, b), c, 0)
        if d1: [P.bolt((s*x, -8.985, z), FN, .012, 'acero') for x in (.405, .665) for z in (1.262, 1.425)]
        # ---- piloto rojo sobre cada caja
        if d2: P.box((s*.50, -8.90, 1.530), (s*.60, -8.82, 1.600), 'oscuro', .005); lamina(P, [(s*x, -8.901, z) for x, z in ((.525, 1.54), (.575, 1.54), (.575, 1.59), (.525, 1.59))], 'optroja', FN)
        # ---- topes: chaflan en la esquina de abajo y afuera
        x = .985*s; zt = 1.045; P.cyl((x, -8.80, zt), (x, -9.22, zt), .118, 18, 'claro', bev=bv(.01)); P.cyl((x, -9.20, zt), (x, -9.41, zt), .088, 16, 'acero')
        if d2: P.cyl((x, -8.965, zt), (x, -8.995, zt), .165, 18, 'claro'); d1 and P.lathe((x, -9.17, zt), FN, [(.118, 0), (.132, .006), (.132, .045), (.118, .052)], 18, 'claro', False); [P.bolt((x+a*.125, -8.99, zt+b*.125), FN, .018, 'acero') for a in (1, -1) for b in (1, -1)] if d1 else None
        q = roundpoly([(s*a, b) for a, b in ((.770, .875), (1.245, .875), (1.410, 1.035), (1.410, 1.215), (.770, 1.215))][::s], .028 if d2 else 0, (4, 2, 1)[lv]); P.loft([[V((x+(a-x)*k, y, zt+(b-zt)*k)) for a, b in q] for y, k in ((-9.405, 1.), (-9.448, 1.), (-9.458, .97), (-9.4655, .55), (-9.466, .0))], 'plato')
        if d2: P.lathe((x, -9.4648, zt), FN, [(.10, 0), (0, .0011)], 14, 'grasa')
        # ---- mangas de freno, cadenas y soportes
        if d2:
            for x_, c in ((.40, 'claro'), (.56, 'rojo')):
                x_ *= s; y = -9.0; P.box((x_-.028, y-.05, .74), (x_+.028, y+.12, .81), c, bv(.008)); P.box((x_-.010, y-.03, .80), (x_+.010, y+.05, .89), c, 0); P.tube([(x_, y-.02, .77), (x_, y-.16, .72), (x_+.02*s, y-.19, .48), (x_+.09*s, y-.12, .36), (x_+.15*s, y+.02, .44), (x_+.15*s, y+.14, .60)], .024, 7, 'goma', bend=.12, seg=3 if d1 else 1)
            P.box((s*.33, -8.995, .915), (s*.66, -8.97, 1.105), 'rojo', bv(.006))
            if d1: [P.bolt((s*x, -8.995, z), FN, .010, 'acero') for x in (.355, .635) for z in (.94, 1.08)]
        # ---- quitapiedras delante de la primera rueda
        P.box((s*.77, -8.56, .14), (s*.90, -8.53, .52), 'bastidor', bv(.004)); d2 and P.viga((s*.835, -8.52, .30), (s*.835, -8.25, .62), .05, .03, X, 'bastidor', 0)
        # ---- numero iluminado del costado
        c = S(-8.355, 1.995); u = V((0, s*.215, 0)); P.box(S(-8.57, 1.875, -.006), S(-8.14, 2.115, .012), 'claro', bv(.004)); placa(P, S(-8.355, 1.995, .012), u*.70, (0, 0, .070), tex.LUZ, .003, 'alu')
        if d1: [P.bolt(S(y, z, .012), X, .007, 'acero') for y in (-8.55, -8.355, -8.16) for z in (1.89, 2.10)]
    # ---- montante central del parabrisas y placa de la cumbre
    P.loft([[F(-.056, z, .002), F(-.050, z, .020), F(0, z, .026), F(.050, z, .020), F(.056, z, .002), F(.050, z, -.05), F(-.050, z, -.05)] for z in (2.645, 3.300)], 'alu')
    # ---- foco grande con su capota, que muere en el techo
    zf = 3.56; n = 26; ci = lambda y, r, z: [V((r*cos(2*pi*k/P.sg(n)), y, z+r*sin(2*pi*k/P.sg(n)))) for k in range(P.sg(n))]; P.loft([ci(-8.80, .170, zf), ci(-8.60, .168, zf), ci(-8.35, .150, zf+.002), ci(-8.10, .118, zf+.006), ci(-7.90, .075, zf+.004)], 'claro'); o = V((0, -8.80, zf))
    if d2:
        P.lathe(o, FN, [(.170, -.03), (.190, -.02), (.192, .045), (.180, .056), (.160, .055), (.155, .030)], 30, 'oscuro', False); d1 and P.lathe(o, FN, [(.166, .055), (.158, .062), (.150, .052)], 30, 'cromo', False); d1 and P.lathe(o, FN, [(.156, .035), (.10, .0), (.03, -.02)], 26, 'optica', False); P.lathe(o, FN, [(.155, .040), (.10, .058), (.04, .067), (0, .069)], 26, '$faro')
        P.box((-.05, -8.86, 3.350), (.05, -8.76, 3.385), 'oscuro', .006); P.box((-.018, -8.875, 3.34), (.018, -8.85, 3.40), 'acero', .003); P.box((-.05, -8.80, 3.745), (.05, -8.74, 3.785), 'oscuro', .006)
    else: P.lathe(o, FN, [(.192, -.02), (.192, .045), (.155, .05)], 24, 'oscuro'); P.lathe(o, FN, [(.155, .052), (0, .069)], 20, '$faro')
    # ---- bocinas
    for x, r in ((-.30, .055), (-.44, .045)) if d2 else (): P.lathe((x, -7.70, 3.70), FN, [(.028, 0), (.018, .06), (.018, .14), (r, .25)], 10, 'negro') if not d1 else P.lathe((x, -7.70, 3.70), FN, [(.028, 0), (.028, .05), (.016, .06), (.018, .14), (.030, .20), (r, .25), (r-.008, .25), (.02, .19)], 14, 'negro'); P.cyl((x, -7.74, 3.55), (x, -7.74, 3.70), .014, 6, 'negro')
    # ---- emblema alado y placa del numero
    c = F(0, 2.262)
    if d2:
        P.lathe(c+V((0, .02, 0)), FN, [(.198, 0), (.198, .040), (.190, .046), (.178, .046), (.174, .036)], 36, 'alu', False); n = P.sg(36); q = [(.176*cos(2*pi*k/n), .176*sin(2*pi*k/n)) for k in range(n)]; lamina(P, [c+V((a, -.0165, b)) for a, b in q], '#uv', FN, [tex.uv_rect(tex.EMB, .5+a/.352, .5+b/.352) for a, b in q])
        for s in (1, -1):
            for z in (.058, 0, -.058): x0 = math.sqrt(.194**2-z*z)-.004; P.loft([[F(s*a, 2.262+z+b, o_) for a, b in ((x0, -.012), (.290 if z else .296, -.012), (.290 if z else .296, .012), (x0, .012))] for o_ in (-.003, .020)], 'alu')
        P.box(c+V((-.06, -.02, -.20)), c+V((.06, .01, -.16)), 'alu', 0)
    P.box(F(-.215, 1.905)+V((0, -.026, 0)), F(.215, 2.098)+V((0, .02, 0)), 'alu' if d2 else 'negro', bv(.006)); placa(P, V((0, -yf(0, 2.0)-.018, 2.0015)), (.198, 0, 0), (0, 0, .080), tex.NUM, .012)
    # ---- toma de aire con su manguera
    if d2:
        y = -8.955; P.tube([(.012, y, 1.275), (.012, y, 1.86), (.005, y-.045, 1.915), (-.03, y-.06, 1.885)], .026, 10, 'claro', bend=.05); P.lathe((.012, -8.86, 1.275), FN, [(.062, 0), (.062, .035), (.036, .045), (.036, .10)], 16, 'claro'); P.cyl((.012, y, 1.24), (.012, y, 1.31), .036, 10, 'claro'); P.lathe((.012, y, 1.60), (0, 0, 1), [(.026, 0), (.036, .004), (.036, .036), (.026, .04)], 12, 'claro', False); P.box((.012, -8.94, 1.60), (.085, -8.86, 1.65), 'claro', .004)
        h = [(-.03, y-.06, 1.885), (-.075, y-.075, 1.76), (-.125, y-.06, 1.55), (-.150, y-.035, 1.33)]; P.tube(h, .031, 10, 'manga', bend=.10, seg=5)
        for i in range(13) if d1 else (): t = (i+.5)/13*3; j = int(t); a = V(h[j]).lerp(V(h[j+1]), t-j); e = (V(h[j+1])-V(h[j])).normalized(); P.lathe(a-e*.005, e, [(.030, 0), (.0355, .006), (.030, .012)], 10, 'manga', False)
        P.cyl((-.150, y-.035, 1.34), (-.156, y-.02, 1.26), .038, 10, 'hierro')
    # ---- estribo de senales del lado -X
    if d2: P.box((-1.30, -8.86, 1.50), (-1.13, -8.66, 1.56), 'oscuro', .005); P.box((-1.255, -8.80, 1.615), (-1.19, -8.70, 1.70), 'oscuro', .005)
    # ---- traviesa de topes, placa del gancho, gancho y husillo
    q = [(-1.30, -8.70), (-1.30, -8.90), (-1.235, -8.975), (1.235, -8.975), (1.30, -8.90), (1.30, -8.70)]; P.loft([[V((a, b, z)) for a, b in q] for z in (.82, 1.185)], 'rojo'); P.box((-1.31, -8.985, 1.178), (1.31, -8.70, 1.196), 'rojo', 0)
    P.box((-.262, -9.0, .895), (.262, -8.96, 1.072), 'rojo', bv(.012)); P.box((-.16, -9.002, .935), (.13, -8.99, 1.025), 'negro', 0); D = -.70
    P.box((-.032, -8.30+D, .93), (.032, -7.95+D, 1.05), 'hierro', .010); P.tube([(0, -8.27+D, 1.02), (0, -8.40+D, 1.06), (0, -8.47+D, 1.02), (0, -8.47+D, .94), (0, -8.40+D, .92)], .030, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -8.31+D, .71), (x+.012, -8.23+D, 1.01), 'acero', .006)
        P.cyl((-.10, -8.27+D, .72), (.10, -8.27+D, .72), .024, 8, 'hierro'); P.cyl((0, -8.27+D, .81), (0, -8.27+D, .43), .020, 8, 'hierro'); P.cyl((-.10, -8.27+D, .57), (.10, -8.27+D, .57), .02, 8, 'hierro'); P.tube([(-.065, -8.27+D, .52), (-.07, -8.27+D, .36), (0, -8.27+D, .31), (.07, -8.27+D, .36), (.065, -8.27+D, .52)], .02, 7, 'acero', bend=.05, seg=3)
        if d1: [P.bolt((x, -9.0, z), FN, .013, 'acero') for x in (-.235, .235) for z in (.92, 1.048)]
    P.box((-1.25, -8.60, .56), (1.25, -8.40, .82), 'negro', 0); P.box((-1.38, -8.40, .60), (1.38, -8.34, ZS+.05), 'negro', 0)          # fondo oscuro del morro
    # ---- interior de cabina
    if d2:
        for s in (1, -1):
            for ext, hue, mp, out in (([(-8.40, 1.80), (-7.05, 1.80), (-7.05, 3.30), (-8.40, 3.30)], H['cab'], lambda y, z: V((s*(wz(z)-.05), y, z)), (-s, 0, 0)), ([(0, 2.55), (1.10, 2.55), (1.10, 3.31), (0, 3.31)], H['par'], lambda x, z: F(s*x, z, -.05), (0, 1, 0))):
                pts = ext+hue; [lamina(P, [mp(*pts[i]) for i in t], 'interior', out) for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in (ext, hue)])]
        P.box((-1.30, -8.60, 1.80), (1.30, -8.12, 2.50), 'mesa', bv(.03)); P.box((.15, -8.55, 2.50), (1.15, -8.36, 2.70), 'mesa', bv(.02)); lamina(P, [(x, -8.358, z) for x, z in ((1.13, 2.505), (.17, 2.505), (.17, 2.695), (1.13, 2.695))], '#uv', (0, 1, 0), UVR(tex.PAN))
        P.lathe((.62, -8.10, 2.50), (0, 0, 1), [(.03, 0), (.03, .05), (.15, .055), (.15, .075), (0, .08)], 16, 'negro')
        for x in (.68, -.68): P.box((x-.20, -7.72, 2.20), (x+.20, -7.34, 2.28), 'asiento', .03); P.box((x-.19, -7.38, 2.28), (x+.19, -7.31, 2.66), 'asiento', .025); P.cyl((x, -7.52, 1.80), (x, -7.52, 2.20), .04, 8, 'negro')
    lamina(P, [(-1.42, -8.60, 1.81), (1.42, -8.60, 1.81), (1.42, -6.90, 1.81), (-1.42, -6.90, 1.81)], 'mesa', (0, 0, 1)); lamina(P, [(-1.42, -6.95, 1.80), (1.42, -6.95, 1.80), (1.42, -6.95, 3.30), (1.10, -6.95, 3.52), (-1.10, -6.95, 3.52), (-1.42, -6.95, 3.30)], 'interior', (0, -1, 0))

# ================= COSTADOS, MARQUESINA Y BAJOS =================
ZD = 3.655                                                     # canto de la marquesina
dk = lambda x: ZD+.085*(1-(x/1.30)**2)
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0; H = huecos(lv)
    for s in (1, -1):
        X = (s, 0, 0)
        for e in (1, -1):
            for i, y in enumerate(OJOS):                        # ojos de buey
                q = [(e*-a, b) for a, b in H[f'o{i}']][::e]; S = lambda u, z, o=0.: V((s*(wz(z)+o), u, z)); marco(P, q, S, -.008, .042, -.045, .012, 'alu') if d2 else lamina(P, [S(e*y+(a-e*y)*1.18, ZO+(b-ZO)*1.18, .004) for a, b in q], 'alu', X); lamina(G, [S(a, b, -.022 if d2 else .008) for a, b in q], '$cristal', X); lamina(P, [S(e*y+a, ZO+b, -.13) for a, b in ((-.34, -.34), (.34, -.34), (.34, .34), (-.34, .34))], 'hueco', X)
                if d1: [P.bolt(S(e*y+.252*cos(t), ZO+.252*sin(t), .012), X, .006, 'acero') for t in [pi*k/3+.2 for k in range(6)]]
        # ---- placas del centro: RENFE en la franja y la del constructor encima
        for z, h, w, R, c in ((1.555, .105, .335, tex.ROT_, 'alu'), (2.035, .130, .215, tex.ESC, 'laton')): z = 1.543 if R is tex.ROT_ else z; P.box((s*(wz(z)-.01), -w, z-h), (s*(wz(z)+.012), w, z+h), c, bv(.005)); placa(P, (s*(wz(z)+.012), 0, z), (0, s*(w-.018), 0), (0, 0, h-.016), R, .001, c)
        # ---- hueco de ventilacion bajo la marquesina, con sus montantes
        lamina(P, [(s*1.12, -YT, 3.38), (s*1.12, YT, 3.38), (s*1.12, YT, 3.61), (s*1.12, -YT, 3.61)], '#uv', X, [tex.uv_rect(tex.LAM, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]); lamina(P, [(s*1.11, -YR, 3.395), (s*1.11, YR, 3.395), (s*(wz(ZG)-.145), YR, 3.434), (s*(wz(ZG)-.145), -YR, 3.434)], 'claro', (0, 0, 1))
        for y in (0, .86, 1.95, 3.10, 4.25, 5.13, 6.15, 7.13) if d2 else ():
            for e in ((1, -1) if y else (1,)): P.viga((s*1.300, e*y, 3.425), (s*1.255, e*y, 3.625), .045, .014, X, 'claro', 0); P.viga((s*1.27, e*y, 3.60), (s*1.12, e*y, 3.60), .014, .04, (0, 0, 1), 'claro', 0) if d1 else None
        P.box((s*1.272, -YT, 3.595), (s*1.300, YT, ZD), 'claro', bv(.004)); lamina(P, [(s*1.28, -YT, 3.615), (s*1.28, YT, 3.615), (0, YT, 3.615), (0, -YT, 3.615)], 'claro', (0, 0, -1))
        # ---- tapa bombeada y rampas hacia el techo de cada cabina
        xs = (0, .45, .90, 1.30) if d2 else (0, .75, 1.30); ys = (-YT, -3.6, 0, 3.6, YT); rz = lambda x: ZC-.150*(x/1.30)**2.2-.003
        for a, b in zip(xs, xs[1:]):
            for y0, y1 in zip(ys, ys[1:]): zona(P, [(s*a, y0, dk(a)), (s*b, y0, dk(b)), (s*b, y1, dk(b)), (s*a, y1, dk(a))], (0, 0, 1))
            for e in (1, -1): zona(P, [(s*a, e*YT, dk(a)), (s*b, e*YT, dk(b)), (s*b, e*YR, rz(b)), (s*a, e*YR, rz(a))], (0, 0, 1))
        for e in (1, -1): P.loft([[V((s*1.30, e*YT, ZD)), V((s*1.30, e*YT, 3.595)), V((s*1.272, e*YT, 3.595)), V((s*1.272, e*YT, ZD))], [V((s*1.30, e*YR, rz(1.3)+.002)), V((s*1.30, e*YR, rz(1.3)-.045)), V((s*1.272, e*YR, rz(1.3)-.045)), V((s*1.272, e*YR, rz(1.3)+.002))]], 'claro'); [lamina(P, [(0, e*(YR-.06)+k*.004, 3.38), (s*1.34, e*(YR-.06)+k*.004, 3.38), (s*1.28, e*(YR-.06)+k*.004, 3.47), (0, e*(YR-.06)+k*.004, 3.58)], 'hueco', (0, k, 0)) for k in (1, -1)]
        # ---- conductos de alta tension, sobre aisladores de campana
        xc, zc = s*.985, dk(.985)+.125; ya = (-2.75, -1.65, -.55, .55, 1.65, 2.75) if d2 else (-2.75, 0, 2.75)
        for y in ya: (r9.aislador(P, xc, y, .115, .050, dk(.985)+.01, 2) if d1 else P.cyl((xc, y, dk(.985)), (xc, y, zc), .045, 7, 'aislador'))
        for o_ in ((.0, .055) if d2 else (0,)): P.tube([(xc-s*o_*1.1, -2.95, zc+o_*.3), (xc-s*o_*1.1, 2.95, zc+o_*.3)], .020, 8, 'panto')
        if d1: [P.lathe((xc, y-.03, zc), (0, 1, 0), [(.020, 0), (.040, .006), (.040, .054), (.020, .06)], 9, 'laton', False) for y in (-2.2, -1.1, 0, 1.1, 2.2)]
        if d2: [P.tube([(xc, e*2.95, zc), (xc-s*.05, e*3.15, zc+.05), (s*.80, e*3.55, dk(.8)+.10), (s*.62, e*3.95, dk(.6)+.20)], .013, 6, 'cobre', bend=.06) for e in (1, -1)]
    # ---- trampillas, respiraderos, disyuntor y pararrayos
    for y in (-2.3, -.0, 2.3):
        z = dk(.35); P.box((-.62, y-.88, z-.02), (.62, y+.88, z+.032), 'claro', bv(.010)); zona(P, [(-.59, y-.85, z+.033), (.59, y-.85, z+.033), (.59, y+.85, z+.033), (-.59, y+.85, z+.033)], (0, 0, 1))
        if d1: [P.tube([(x, y+a, z+.03), (x, y+a, z+.065), (x, y+a+.12, z+.065), (x, y+a+.12, z+.03)], .008, 5, 'claro', bend=0, seg=2) for x in (-.5, .5) for a in (-.72, .60)]
    z = dk(0)+.03
    for x, y in ((.0, -.62), (.0, .62)): r9.aislador(P, x, y, .26, .085, z, 5 if d1 else 2)
    P.box((-.06, -.70, z+.24), (.06, .70, z+.30), 'acero', bv(.012)); P.box((-.17, -.30, z-.02), (.17, .30, z+.13), 'cofre', bv(.02))
    for e in (1, -1):
        if d2: P.tube([(0, e*.66, z+.27), (e*.45, e*.95, z+.20), (e*.93, e*1.10, dk(.985)+.13)], .012, 5, 'cobre', bend=.08 if d1 else 0); r9.aislador(P, -e*.55, e*1.42, .30, .070, z-.01, 6 if d1 else 2); P.tube([(-e*.55, e*1.42, z+.29), (-e*.80, e*1.42, z+.24), (-e*.95, e*1.35, dk(.985)+.14)], .010, 6, 'cobre', bend=.05)
        for x in (-.45, .45) if d2 else (): P.lathe((x, e*7.35, dk(x)-.10), (0, 0, 1), [(.10, 0), (.10, .07), (.135, .075), (.135, .10), (0, .13)] if d1 else [(.135, .02), (.135, .10), (0, .13)], 14, 'claro')
    # ---- bajos: bastidor, faldon central lleno de aparatos y depositos
    P.box((-1.44, -8.36, ZS+.0), (1.44, 8.36, ZS+.05), 'negro', 0); P.box((-.02, -8.36, .86), (.02, 8.36, ZS), 'negro', 0)          # tabique central: no se ve el cielo por encima de los bogies
    for e in (1, -1):
        P.box((-1.20, min(e*.93, e*1.05), .52), (1.20, max(e*.93, e*1.05), ZS), 'negro', 0)
        for s in (1, -1): P.cyl((s*.35, e*1.28, .62), (s*1.12, e*1.28, .62), .17, 18, 'bastidor', bev=bv(.02)) if d2 else None
        if d2: P.box((-.75, e*1.12-.05, .46), (.75, e*1.12+.05, .60), 'bastidor', .008)

# ================= BOGIE DE TRES EJES (origen en el pivote; exterior hacia -Y) =================
def bogie(P):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bastidor'; bv = lambda q: q if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0)
        # ---- larguero de acero moldeado: lomo curvo, morro que cae y arcos sobre las ruedas
        up = [(-3.44, .80), (-3.36, .90), (-3.10, 1.00), (-2.70, 1.08), (-2.20, 1.135), (-1.6, 1.16)]; lo = [(-3.42, .74), (-3.10, .775), (-2.80, .80), (-2.66, .895), (-2.30, .935), (-1.94, .895), (-1.78, .72), (-1.62, .52), (-.68, .52), (-.52, .72), (-.36, .895), (0, .935)]
        if not d2: up = up[::2]+up[-1:]; lo = [lo[i] for i in (0, 2, 4, 7, 8, 11)]
        q = up+[(-a, b) for a, b in up[::-1]]+[(-a, b) for a, b in lo[:-1]]+lo[::-1]; P.prism(q, 'x', s*1.015, s*1.165, B, bv(.014))
        if d2: P.tube([(s*1.09, y, z-.045) for y, z in up]+[(s*1.09, -y, z-.045) for y, z in up[::-1]], .062, 8, B)          # nervio redondo del lomo
        for i, y in enumerate((-EMP, 0, EMP)):
            # ---- caja de grasa de tapa acampanada, con sus dos bieletas en diagonal
            o = V((s*1.05, y, RR)); P.lathe(o, X, [(.250, -.10), (.258, .02), (.258, .11), (.235, .130), (.205, .165), (.172, .205), (.150, .225)] if d1 else [(.25, -.1), (.258, .11), (.15, .225)], 20, B); P.lathe(o, X, [(.105, .222), (.098, .262), (.072, .295), (.03, .310), (0, .312)] if d1 else [(.10, .22), (.075, .30), (0, .312)], 14, B)
            if d1: [P.bolt(o+V((s*.128, .232*cos(a), .232*sin(a))), X, .024, 'acero') for a in [pi/6+k*pi/3 for k in range(6)]]; P.prism([(y-.085, .86), (y+.085, .86), (y+.045, 1.0), (y-.045, 1.0)], 'x', s*1.12, s*1.19, B, .006)
            for k, z in ((-s, .775), (s, .475)):
                if not d2: continue
                a, b = y+k*.255, y+k*.565; z2 = z+.0; P.viga((s*1.225, a, z), (s*1.225, b, z), .058, .040, X, B, bv(.004)); P.cyl((s*1.17, a, z), (s*1.27, a, z), .058, 12 if d1 else 8, B); P.box((s*1.10, b-.095, z-.045), (s*1.275, b+.095, z+.105), B, bv(.016)); d1 and P.bolt((s*1.275, b, z), X, .026, 'acero')
                k == s and P.box((s*1.03, b-.055, z+.09), (s*1.14, b+.055, .75), B, 0)
            # ---- ballesta colgada bajo la caja
            n = 9 if d1 else 3 if d2 else 1; h = .165/n; zt = .315
            for j in range(n): L = .66-.052*j*(9/n); P.box((s*1.045, y-L, zt-h*(j+1)+.0012), (s*1.165, y+L, zt-h*j), 'muelle', 0)
            P.box((s*1.030, y-.078, .085), (s*1.180, y+.078, .365), B, bv(.008))
            for k in (1, -1):                                   # tacos de goma en las puntas
                yy = y+k*.63; P.lathe((s*1.105, yy, zt), (0, 0, 1), [(.085, 0), (.085, .014), (.076, .020), (.084, .048), (.076, .078), (.085, .084), (.085, .098)] if d1 else [(.085, 0), (.085, .10)], 10, B) if d2 else None; d1 and P.cyl((s*1.105, yy, zt+.09), (s*1.105, yy, zt+.19 if abs(yy) < 2.7 else .62), .022, 6, B); d1 and P.cyl((s*1.105, yy, zt-.12), (s*1.105, yy, zt), .014, 6, 'acero')
            if d2:                                              # zapatas
                for k in (1, -1): y_ = y+k*(RR+.035); P.box((s*.79, min(y_, y_+k*.05), RR-.17), (s*.89, max(y_, y_+k*.05), RR+.17), 'hierro', .008); P.viga((s*.84, y_+k*.05, RR-.1), (s*.84, y_+k*.09, .95), .05, .035, X, B, 0)
        # ---- suspension secundaria: un muelle alto entre cada dos ejes, entre dos areneros
        for y in (-1.15, 1.15):
            f = lambda z: V((s*1.27, y, z))
            if d1: P.coil(f(.625), f(.905), .112, .021, 6.2, 'muelle', seg=11, n=5); P.cyl(f(.62), f(.95), .070, 10, 'negro')
            else: P.cyl(f(.625), f(.905), .130, 12 if d2 else 8, 'muelle')
            d2 and P.cyl(f(.905), f(.94), .135, 14, B); P.box((s*1.12, y-.155, .575), (s*1.42, y+.155, .625), B, bv(.006))
            if d2: P.cyl(f(.94), f(1.05), .085, 12, 'goma'); P.lathe(f(1.05), (0, 0, 1), [(.095, 0), (.150, .008), (.150, .055), (.095, .06), (.095, .13), (.125, .135), (.125, .152)] if d1 else [(.15, 0), (.15, .055), (.095, .06), (.095, .15)], 12, B); P.prism([(y-.145, .575), (y+.145, .575), (y+.145, .40), (y+.06, .285), (y-.06, .285), (y-.145, .40)], 'x', s*1.18, s*1.30, B, bv(.008)); P.lathe((s*1.30, y, .47), X, [(.055, 0), (.055, .03), (.035, .035), (.035, .06), (0, .06)], 12, 'hierro')
            for k in (1, -1):                                   # areneros: el fondo sube hacia el eje
                a, b = y+k*.185, y+k*.625; q = [(a, 1.065), (b, 1.065), (b, .69), (a+k*.13, .515), (a, .515)]; P.prism(q[::k], 'x', s*1.175, s*1.425, 'cofre', bv(.010)); d2 and P.box((s*1.165, min(a, b)-.012, 1.062), (s*1.438, max(a, b)+.012, 1.100), 'cofre', bv(.008))
                if d2: c = y+k*.40; P.box((s*1.425, c-.065, .985), (s*1.436, c+.065, 1.085), 'cofre', 0); P.cyl((s*1.33, a+k*.085, .515), (s*1.33, a+k*.085, .42), .036, 7, 'hierro'); d1 and P.tube([(s*1.33, a+k*.085, .43), (s*1.28, a+k*.12, .32), (s*1.0, a+k*.30, .20), (s*.86, a+k*.44, .10)], .018, 5, B, bend=.08)
        # ---- punta del bogie: muelle corto bajo una mensula, y chapa guardabarros
        for e in (1, -1):
            y = e*2.93; f = lambda z: V((s*1.105, y, z))
            if d1: P.coil(f(.425), f(.725), .080, .017, 5.6, 'muelle', seg=9, n=4); P.cyl(f(.42), f(.73), .045, 8, 'negro')
            else: P.cyl(f(.425), f(.725), .095, 10, 'muelle')
            P.box((s*1.0, y-.30 if e < 0 else y-.24, .725), (s*1.21, y+.24 if e < 0 else y+.30, .775), B, bv(.006)); d2 and [P.prism([(y+a-.012, .77), (y+a+.012, .77), (y+a+.012, .90), (y+a-.012, .90)], 'x', s*1.16, s*1.20, B) for a in (-.16, .0, .16)]
            a, b = e*3.20, e*3.62; P.prism([(a, .80), (b, .80), (b, .60), (a+e*.10, .52), (a, .52)][::e], 'x', s*1.10, s*1.32, 'cofre', bv(.008))
        if d1: P.tube([(s*1.19, -3.2, .97), (s*1.19, -2.6, 1.05), (s*1.19, 2.6, 1.05), (s*1.19, 3.2, .97)], .011, 6, 'cobre'); placa(P, (s*1.166, -s*.30, 1.045), (0, s*.085, 0), (0, 0, .045), tex.ESC, .006, 'laton')
    # ---- por dentro: traviesas y un motor por eje
    for y in (-3.38, -1.15, 1.15, 3.38): P.box((-1.03, y-.10, .60 if abs(y) < 2 else .74), (1.03, y+.10, .98 if abs(y) < 2 else .90), B, bv(.015))
    P.cyl((0, 0, .95), (0, 0, 1.22), .26, 20, B)
    for y, e in ((-EMP, 1), (0, 1), (EMP, -1)) if d2 else ():
        c = y+e*.50; P.cyl((-.62, c, .66), (.52, c, .66), .36, 20, 'negro', bev=bv(.04)); P.box((-.55, min(c, y+e*.85), .42), (.45, max(c, y+e*.85), .92), 'negro', bv(.03)); P.prism([(y-e*.33, .46), (y, .29), (c, .27), (c+e*.36, .5), (c+e*.36, .82), (c, 1.0), (y, .95), (y-e*.33, .8)][::e], 'x', .53, .70, B, bv(.02))
    P.box((-.30, -3.60, .16), (.30, -3.56, .40), B, 0) if d2 else None

# ================= PANTOGRAFO DE ROMBO =================
YP, ZP = -4.735, ZD+.085+.235; AB, L1, L2, CB = .52, 1.20, 1.665, .085          # centro; altura de los ejes; medio ancho de la base, brazos y medio ancho de la cima
def pose(th): return math.acos(min(1, (AB+L1*cos(th)-CB)/L2))          # inclinacion del brazo de arriba
def giros(th): ps = pose(th); g = ((-th, 0, 0), (th+ps, 0, 0)); return g+g+((-ps, 0, 0),)          # inferior y superior de un lado, los del otro y la mesilla
def pbase(P):
    d2 = P.lv < 2; z0 = ZD+.05
    for x in (-.60, .60):
        for y in (-.62, .62): r9.aislador(P, x, YP+y, .17, .085, z0+.02, (3, 1, 1)[P.lv])
        P.box((x-.035, YP-.76, ZP-.075), (x+.035, YP+.76, ZP-.025), 'panto', .006)
    for y in (-.62, 0, .62): P.box((-.60, YP+y-.03, ZP-.072), (.60, YP+y+.03, ZP-.030), 'panto', .005)
    for y in (-AB, AB):
        P.cyl((-.68, YP+y, ZP), (.68, YP+y, ZP), .026, 10, 'panto'); [P.box((x-.03, YP+y-.045, ZP-.03), (x+.03, YP+y+.045, ZP+.04), 'panto', .006) for x in (-.60, .60)]
    if d2:
        for x in (-.20, .20): P.coil(V((x, YP-.40, ZP-.0)), V((x, YP+.40, ZP-.0)), .036, .009, 16, 'muelle', seg=7, n=4) if P.lv == 0 else P.cyl((x, YP-.40, ZP), (x, YP+.40, ZP), .040, 6, 'muelle')
        P.tube([(-.60, YP+.70, ZP-.05), (-.72, YP+.95, ZP-.10), (-.90, YP+1.35, ZP-.16)], .012, 6, 'cobre', bend=.05); P.cyl((.33, YP-.55, z0+.03), (.33, YP-.20, z0+.03), .06, 12, 'cofre')
def pinf(P):                                                   # a lo largo de -Y: dos brazos y el tubo ancho de la rodilla
    for s in (1, -1): P.tube([(s*.56, 0, 0), (s*.70, -L1, 0)], .024, 8, 'panto'); P.lathe((s*.70, -L1, 0), (s, 0, 0), [(.036, -.05), (.036, .05)], 10, 'panto')
    P.cyl((-.86, -L1, 0), (.86, -L1, 0), .021, 10, 'panto')
    if P.lv < 2: P.tube([(-.58, -.18, 0), (.68, -L1+.08, 0)], .008, 5, 'panto'); P.tube([(.58, -.18, 0), (-.68, -L1+.08, 0)], .008, 5, 'panto'); P.cyl((-.57, -.12, 0), (.57, -.12, 0), .013, 6, 'panto')
def psup(P):                                                   # de la rodilla hacia +Y
    for s in (1, -1): P.tube([(s*.64, 0, 0), (s*.36, L2, 0)], .017, 7, 'panto')
    P.cyl((-.40, L2, 0), (.40, L2, 0), .015, 8, 'acero')
    if P.lv < 2: P.tube([(-.63, .06, 0), (.40, L2-.25, 0)], .007, 5, 'panto'); P.tube([(.63, .06, 0), (-.40, L2-.25, 0)], .007, 5, 'panto'); P.cyl((-.40, L2-.25, 0), (.40, L2-.25, 0), .009, 6, 'panto')
def pmesa(P):                                                  # el eje de la mesilla esta entre los dos brazos: +CB
    for y in (CB-.17, CB+.17):
        Q = [(-.975, -.15), (-.955, -.06), (-.87, .06), (-.64, .120), (.64, .120), (.87, .06), (.955, -.06), (.975, -.15)]; P.tube([(x, y, z) for x, z in Q], .015, 7, 'panto', bend=.08 if P.lv == 0 else 0, seg=3); P.box((-.62, y-.024, .128), (.62, y+.024, .148), 'carbon', .004)
    for x in (-.36, .36):
        P.box((x-.018, CB-.18, .075), (x+.018, CB+.18, .105), 'panto', .004); P.cyl((x, CB, -.0), (x, CB, .08), .022, 8, 'acero'); P.box((x-.012, -.02, -.018), (x+.012, 2*CB+.02, .018), 'panto', .003)

# ================= MONTAJE =================
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return r9.objeto(P, n)
    root = vacio('Renfe_276', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = r9.objeto(P, 'Detalles'); cr = r9.objeto(G, 'Cristales')
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -PIV/2, RR); b2.location = (0, PIV/2, RR); b2.rotation_euler = (0, 0, pi)
    for o in (cj, det, cr, b1, b2): o.parent = root
    e0 = pieza(r9.eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for e, b, y in zip(ejes, (b1, b1, b1, b2, b2, b2), (-1, 0, 1, 1, 0, -1)): e.parent = b; e.location = (0, y*EMP, 0)
    pan = []; m = [pieza(f, f'Panto_1_{n}') for f, n in ((pbase, 'base'), (pinf, 'inferior_a'), (psup, 'superior_a'), (pmesa, 'mesilla'))]
    for i in (1, 2):
        r = vacio(f'Pantografo_{i}'); r.parent = root; ba, ia, sa, me = m if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in m]; ib, sb = copia(f'Panto_{i}_inferior_b', ia), copia(f'Panto_{i}_superior_b', sa)
        if i == 2: r.rotation_euler = (0, 0, pi)
        # el lado b es el a girado media vuelta: su giro propio va dentro de una articulacion vacia
        jb = vacio(f'Panto_{i}_lado_b', .2); jb.parent = r; jb.location = (0, YP+AB, ZP); jb.rotation_euler = (0, 0, pi); ba.parent = r; ia.parent = r; ia.location = (0, YP-AB, ZP); ib.parent = jb; sa.parent = ia; sb.parent = ib; sa.location = sb.location = (0, -L1, 0); me.parent = sa; me.location = (0, L2, 0)
        j = (ia, sa, ib, sb, me); pan.append(j)
        for o, g in zip(j, giros(math.radians(4 if i == 1 else 34))): o.rotation_euler = g          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                         # chapas grandes: un solo tono, sin sombras triangulares
        if len(p.vertices) > 4 and p.area > .1:
            t = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (t, t, t, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): r9.pista(e, 'Ruedas_avance', [(t, ((1 if i < 3 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
        for k in (0, 1):
            fr = [[] for _ in range(5)]
            for t in range(1, 122, 6):
                u = (t-1)/120; u = u*u*(3-2*u); [L.append((t, g)) for L, g in zip(fr, giros(math.radians(4+34*u)))]
            for o, L in zip(pan[k], fr): r9.pista(o, f'Pantografo_{k+1}_subir', L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col
if __name__ == '__main__': r9.generar('Renfe_276', '276', SAL+'/', montar)
