"""Renfe 269-038: geometria en tres niveles de detalle, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril."""
import bpy, bmesh, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex
sp_ = importlib.util.spec_from_file_location('tt4', os.path.join(AQUI, '../../../vagones/renfe_tt4/fuente/modelo.py')); tt4 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(tt4)
from mathutils import Vector as V, Matrix                              # constructor de mallas y oclusion: compartidos con la TT4 y la 252
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, offpoly = tt4.P3, tt4.oclusion, tt4.geo.roundpoly, tt4.geo.offpoly
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- ficha de Renfe (Album de Material Motor, 1984)
TOPES, ALTO, RR = 17.27, 3.68, .625
PIV, EMP = 10.4, 2.28; YB = PIV/2
W, L0 = 3.126/2, 8.05              # semiancho y punta del testero (en x = 0)
VP, RK, RC, RT = .075, .045, .20, .20   # quilla del testero, inclinacion, radio de esquina y del borde del techo
ZL, Z1, ZF, ZS = 1.54, 3.48, .76, 1.30  # linea del bastidor, arranque del techo, bajo del faldon, bajo del larguero
DZ = .15

# ================= CAJA =================
yf = lambda x, z, off=0.: L0-VP*abs(x)-RK*max(0, z-ZL)+off             # |y| del testero
NF = V((VP, -1, RK)).normalized()                                       # normal del testero, lado +X, cabina 1
al = math.atan(VP); TG = RC*math.tan((pi/2-al)/2)                       # distancia de la esquina al punto de tangencia
def esquina(z):                                                         # centro del redondeo de la esquina +X, cabina 1
    yc = -(L0-VP*W-RK*max(0, z-ZL)); return V((W-RC, yc+TG, z))
def rr(a, b, r, n): return roundpoly([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])], r, n)
VENT_C = ((-7.60, 2.63), (-6.85, 3.41)); REJS = ((-4.35, -2.80), (-2.36, -.76)); REJZ = (2.60, 3.39); PU = ((-6.22, 1.72), (-5.73, 3.42))
def huecos(lv):
    n = (4, 2, 1)[lv]; r = lambda q: q if lv < 2 else 0
    return {'cab': rr(*VENT_C, r(.07), n), 'v1': rr((-5.22, 2.60), (-4.70, 3.39), r(.08), n), 'vc': rr((-.26, 2.60), (.26, 3.39), r(.08), n),
            'puerta': rr(*PU, r(.07), n), **{f'rej{i}': rr((a, REJZ[0]), (b, REJZ[1]), r(.075), n) for i, (a, b) in enumerate(REJS)}, 'par': roundpoly([(.09, 3.0), (1.28, 3.0), (1.26, 3.44), (.09, 3.44)], r(.045), n),
            'boca': [(0, .80), (.56, .80), (.56, 1.26), (0, 1.26)]}

class Casco:
    """caja con UV y normales puestas a mano: asi los paneles planos quedan planos en todos los niveles"""
    def __init__(s): s.v = []; s.f = []; s.n = []; s.uv = []; s.M = I4
    def cara(s, ps, ns, uvs):
        ps = [V(p) for p in ps]; ns = [V(n) for n in ns]; g = V(); c = [ps[i]-ps[0] for i in range(1, len(ps))]
        for i in range(len(c)-1): g += c[i].cross(c[i+1])
        if g.length < 1e-10: return
        if g.dot(sum(ns, V())) < 0: ps, ns, uvs = ps[::-1], ns[::-1], uvs[::-1]
        b = len(s.v); s.v += [s.M @ p for p in ps]; s.f.append(list(range(b, b+len(ps)))); s.n += [(s.M.to_3x3() @ n).normalized() for n in ns]; s.uv += uvs
    def panel(s, ext, hue, mapa, n, uvf):
        polys = [[V((*p, 0)) for p in q] for q in [ext]+hue]; pts = [p for q in [ext]+hue for p in q]
        for t in tessellate_polygon(polys): s.cara([mapa(*pts[i]) for i in t], [n]*3, [uvf(*pts[i]) for i in t])

def caja(lv):
    C = Casco(); H = huecos(lv); na, nt = ((7, 6), (4, 3), (2, 2))[lv]; ul = lambda y, z: tex.uv_lado(y, z, 0 if y <= 0 else 1)
    for M in (I4, ROT):
        C.M = M
        # ---- los dos medios costados de este extremo: +X (izquierda del que mira) y -X (derecha)
        for s in (1, -1):
            mapa = lambda y, z: (s*W, y, z); n = (s, 0, 0); y1 = lambda z: esquina(z).y; vc = [p for p in H['vc'] if p[0] <= 1e-6]
            arr = sorted([p for p in H['vc'] if p[0] < -1e-6], key=lambda p: math.atan2(p[1]-2.995, -p[0]))
            ext = [(0, ZS), (0, 2.60)]+arr+[(0, 3.39), (0, Z1), (y1(Z1), Z1), (y1(ZL), ZL), (y1(ZF), ZF), (-7.62, ZF), (-7.12, ZS)]
            C.panel(ext, [H['cab'], H['v1'], H['puerta'], H['rej0'], H['rej1']], mapa, n, (lambda y, z: ul(min(y, -1e-5), z)) if s > 0 else (lambda y, z: tex.uv_lado(max(-y, 1e-5), z, 1)))
            # ---- medio testero, partido en la linea del bastidor
            mf = lambda x, z: (s*x, -yf(x, z), z); uf = lambda x, z: tex.uv_frente(s*x, z); xe = lambda z: W-TG*cos(al)
            nf = V((s*VP, -1, 0)).normalized(); C.panel([(0, ZF), (0, .80), (.56, .80), (.56, 1.26), (0, 1.26), (0, ZL), (xe(0), ZL), (xe(0), ZF)], [], mf, nf, uf)
            C.panel([(0, ZL), (0, Z1), (xe(0), Z1), (xe(0), ZL)], [H['par']], mf, (NF.x*s, NF.y, NF.z), uf)
            # ---- esquina y borde redondeado del techo
            angs = [al+(pi/2-al)*k/na for k in range(na+1)]              # 0 = testero, 90 = costado
            def pl(z, d, t):                                             # contorno +X a la altura z, metido d
                e = esquina(z); r = max(RC-d, .0); q = V((e.x-(d-RC if d > RC else 0), e.y+(d-RC if d > RC else 0), 0)); return V((q.x+r*sin(t), q.y-r*cos(t), z))
            esp = lambda v: V((s*v[0], v[1], v[2]))
            for a, b in ((ZF, ZL), (ZL, Z1)):
                for k in range(na):
                    t0, t1 = angs[k], angs[k+1]; q = [esp(pl(z, 0, t)) for z, t in ((a, t0), (a, t1), (b, t1), (b, t0))]; nn = [(s*sin(t), -cos(t), 0) for t in (t0, t1, t1, t0)]
                    lado = k >= na/2; C.cara(q, nn, [ul(min(p.y, 0), p.z) if s > 0 else tex.uv_lado(-p.y, p.z, 1) for p in q] if lado else [tex.uv_frente(p.x, p.z) for p in q])
            per = [('f', x) for x in ((0, .35, .7, 1.05) if lv < 2 else (0, .8))]+[('e', t) for t in angs]+[('l', y) for y in ((-7.4, -6.2, -4.4, -2.2, 0) if lv < 2 else (-5, 0))]
            def borde(q, ph):                                           # ph: 0 vertical, 90 horizontal
                d = RT*(1-cos(ph)); z = Z1+DZ*sin(ph); k, a = q
                if k == 'f': p = V((a, -(yf(a, Z1)-d), z)); n = V((VP, -1, 0)).normalized()
                elif k == 'e': p = pl(Z1, d, a); p.z = z; n = V((sin(a), -cos(a), 0))
                else: p = V((W-d, a, z)); n = V((1, 0, 0))
                return esp(p), esp(n*cos(ph)+V((0, 0, 1))*sin(ph))
            for i in range(len(per)-1):
                fr = per[i+1][0] != 'l' and (per[i][0] == 'f' or per[i][1] < angs[na//2]-1e-6)
                for j in range(nt):
                    f0, f1 = pi/2*j/nt, pi/2*(j+1)/nt; e = [borde(per[i], f0), borde(per[i+1], f0), borde(per[i+1], f1), borde(per[i], f1)]; zz = [Z1+f*.24 for f in (f0, f0, f1, f1)]
                    C.cara([p for p, _ in e], [n for _, n in e], [tex.uv_frente(p.x, z) if fr else (ul(min(p.y, 0), z) if s > 0 else tex.uv_lado(-p.y, z, 1)) for (p, _), z in zip(e, zz)])
            # ---- techo, ligeramente bombeado
            zr = Z1+DZ; b0 = [borde(q, pi/2)[0] for q in per]; ns = (4, 3, 2)[lv]
            def tz(p, u):
                g = min(1, max(0, (7.85-abs(p.y))/.6)); g = g*g*(3-2*g); return V((p.x*u, p.y, zr+(ALTO-zr)*(1-u*u)*g)), V((p.x*u*.09, 0, 1))
            for p, q in zip(b0, b0[1:]):
                for j in range(ns):
                    e = [tz(p, j/ns), tz(p, (j+1)/ns), tz(q, (j+1)/ns), tz(q, j/ns)]; C.cara([a for a, _ in e], [n for _, n in e], [tex.uv_techo(a.x, a.y) if M is I4 else tex.uv_techo(-a.x, -a.y) for a, _ in e])
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= DETALLES DE LA CAJA =================
def lamina(P, pts, col, out, uvs=None):
    """chapa plana sin grueso, orientada hacia 'out'"""
    p = [V(q) for q in pts]; n = V()
    for i in range(1, len(p)-1): n += (p[i]-p[0]).cross(p[i+1]-p[0])
    f = list(range(len(p))); f = f[::-1] if n.dot(V(out)) < 0 else f; P.ab.add(P.npr); P.add(p, [f], col, [[uvs[i] for i in f]] if uvs else None)
def marco(P, poly, mapa, w0, w1, s0, h, col):
    """junquillo cerrado alrededor de un hueco"""
    L = [[mapa(a, b, o) for a, b in offpoly(poly, w)] for w, o in ((w0, s0), (w0, h), (w1, h), (w1, s0))]; n = len(poly); k = P.npr; vs = [V(p) for r in L for p in r]
    P.add(vs, [(i*n+j, i*n+(j+1) % n, ((i+1) % 4)*n+(j+1) % n, ((i+1) % 4)*n+j) for i in range(4) for j in range(n)], col)
UVR = lambda R: [tex.uv_rect(R, a, b) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]

def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); F = lambda x, z, o=0.: V((x, -yf(x, z, o), z))
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); FS = lambda x, z, o=0.: F(s*x, z, o); X = (s, 0, 0)
        # ---- parabrisas y ventanilla de cabina
        marco(P, H['par'], FS, -.018, .020, -.05, .010, 'goma'); lamina(G, [FS(a, b, -.022) for a, b in H['par']], '$cristal', (0, -1, 0))
        marco(P, H['cab'], S, -.022, .018, -.05, .012, 'alu'); lamina(G, [S(a, b, -.02) for a, b in H['cab']], '$cristal', X)
        P.box(S(-7.59, 3.0, -.03), S(-6.86, 3.04, .010), 'alu', .003)
        if d2:
            a = FS(.42, 2.95, .02); b = FS(.86, 3.24, .02) if s < 0 else FS(.95, 3.05, .02); P.cyl(FS(.42, 2.95, -.02), FS(.42, 2.95, .04), .022, 8, 'negro'); P.tube([a, b], .008, 5, 'negro')      # limpiaparabrisas
            c = V(b); P.tube([c-V((0, 0, .02)), c+V((s*.26, .012, .06))], .010, 5, 'goma')
        # espejo
        if d2: P.tube([S(-7.70, 3.12, -.01), S(-7.72, 3.12, .13), S(-7.72, 3.02, .15)], .012, 6, 'negro', bend=.03)
        P.box(S(-7.755, 2.72, .06), S(-7.70, 3.10, .235), 'negro', .018)
        lamina(P, [S(y, z, o) for y, z, o in ((-7.699, 2.75, .08), (-7.699, 2.75, .215), (-7.699, 3.07, .215), (-7.699, 3.07, .08))], 'espejo', (0, 1, 0))
        # ---- puerta rehundida, con su manilla y pasamanos
        lamina(P, [S(y, z, -.05) for y, z in H['puerta']], 'gris', X); marco(P, H['puerta'], S, -.012, .006, -.055, .006, 'gris')
        if d2:
            P.box(S(-6.19, 2.50, -.05), S(-6.07, 2.54, -.012), 'acero', .004); P.box(S(-6.10, 1.78, -.05), S(-5.85, 1.80, -.015), 'acero', .004)
            for y in (-6.262, -5.688): P.tube([S(y, 1.40, -.005), S(y, 1.40, .030), S(y, 3.42, .030), S(y, 3.42, -.005)], .011, 7, 'gris', bend=.015, seg=2)
            P.box(S(-7.66, 3.452, -.005), S(-5.60, 3.468, .018), 'amarillo', .004)       # vierteaguas
        # ---- ventana de la sala de maquinas y rejillas
        marco(P, H['v1'], S, -.020, .014, -.05, .008, 'goma'); lamina(G, [S(a, b, -.018) for a, b in H['v1']], '$cristal', X); lamina(P, [S(a, b, -.16) for a, b in rr((-5.30, 2.53), (-4.62, 3.46), 0, 1)], 'interior', X)
        for i, (a, b) in enumerate(REJS):                               # tres columnas de lamas
            q = H[f'rej{i}']; marco(P, q, S, -.020, .014, -.05, .008, 'gris')
            if d1:                                                      # lamas de verdad en primer plano
                lamina(P, [S(y, z, -.06) for y, z in q], 'negro', X); n = 20; dz = (REJZ[1]-REJZ[0]-.03)/n
                for k in range(n):
                    z = REJZ[0]+.015+dz*k; lamina(P, [S(a+.01, z, -.006), S(b-.01, z, -.006), S(b-.01, z+dz*1.15, -.040), S(a+.01, z+dz*1.15, -.040)], 'gris', (s, 0, .6))
                for k in (1, 2): y = a+(b-a)*k/3; P.box(S(y-.03, REJZ[0]+.005, -.045), S(y+.03, REJZ[1]-.005, -.002), 'gris', .003)
            else: lamina(P, [S(y, z, -.012) for y, z in q], '#uv', X, [tex.uv_rect(tex.REJ, (y-a)/(b-a) if s > 0 else (b-y)/(b-a), (z-REJZ[0])/(REJZ[1]-REJZ[0])) for y, z in q])
        # ---- faros del testero: dos por lado, el exterior blanco y el interior rojo
        for x, c in ((1.05, '$faro'), (.50, 'optroja')):
            o = FS(x, 1.85); d = V((0, -1, 0)); P.lathe(o+d*-.03, d, [(.150, 0), (.150, .075), (.135, .088), (.115, .088), (.105, .05), (.06, .034)] if d2 else [(.150, .0), (.150, .08)], 22, 'amarillo' if x > 1 else 'negro', True)
            P.lathe(o+d*.012, d, [(.108, 0), (.106, .022), (.07, .036), (0, .042)] if d2 else [(.108, .04), (0, .062)], 18, c)
            P.lathe(o+d*.052, d, [(.112, 0), (.124, .0), (.124, .010), (.112, .010)], 20, 'alu', False) if d2 else None
            if d2: P.box(FS(x-.075, 2.065, -.01), FS(x+.075, 2.105, .05), 'amarillo', .006); P.box(FS(x-.05, 2.05, .0), FS(x+.05, 2.068, .04), 'optroja', 0)
        # ---- pasamanos
        if d2:
            P.tube([FS(1.36, 1.60, -.01), FS(1.36, 1.60, .055), FS(1.36, 2.20, .055), FS(1.36, 2.20, -.01)], .011, 7, 'amarillo', bend=.03, seg=2)
            P.tube([S(-7.72, 1.36, -.01), S(-7.72, 1.36, .022), S(-7.72, 1.86, .022), S(-7.72, 1.86, -.01)], .011, 6, 'faldon', bend=.02, seg=2)
        # ---- taco de izado y tornillos del larguero
        if d2: P.lathe(S(-YB, 1.42, -.01), X, [(.085, 0), (.085, .020), (.075, .026), (0, .026)], 16, 'faldon')
        if d2: P.cyl(S(-7.70, 1.02, -.01), S(-7.70, 1.02, .008), .035, 12, 'negro')
        P.box((s*(W-.10), -7.14, ZS-.02), (s*(W-.004), 0, ZS+.01), 'bastidor', 0)
        # ---- topes, con plataforma
        x = .975*s; P.cyl((x, -7.90, 1.06), (x, -8.32, 1.06), .125, 18, 'bastidor', bev=.01 if d1 else 0); P.cyl((x, -8.30, 1.06), (x, -8.56, 1.06), .095, 16, 'acero')
        if d2: P.lathe((x, -8.26, 1.06), (0, -1, 0), [(.125, 0), (.145, .008), (.145, .045), (.125, .055)], 18, 'bastidor', False)
        T = [(.655, .90), (.72, .84), (1.23, .84), (1.295, .90), (1.295, 1.235), (1.25, 1.285), (.70, 1.285), (.655, 1.235)]; q = [(s*a, b) for a, b in T][::s]; rg = []
        for y, k in ((-8.545, 1.), (-8.60, 1.), (-8.618, .96), (-8.632, .60), (-8.635, .0)): rg.append([V((x+(a-x)*k, y, 1.06+(b-1.06)*k)) for a, b in q])
        P.loft(rg, 'negro')
        P.box((s*.68, -8.52, 1.292), (s*1.30, -7.92, 1.305), 'bastidor', .003); lamina(P, [(s*a, b, 1.3065) for a, b in ((.69, -8.51), (1.29, -8.51), (1.29, -7.95), (.69, -7.95))], '#uv', (0, 0, 1), UVR(tex.EST))
        if d2: P.viga((s*1.27, -7.95, .98), (s*1.27, -8.46, 1.28), .05, .02, (s, 0, 0), 'bastidor'); P.viga((s*.70, -7.95, .98), (s*.70, -8.46, 1.28), .05, .02, (s, 0, 0), 'bastidor')
        # ---- mangas de freno
        if d2:
            for x_, c in ((.33, 'rojo'), (.47, 'goma')):
                x_ *= s; P.box((x_-.028, -8.12, .82), (x_+.028, -7.96, .89), c if c == 'rojo' else 'hierro', .008); P.box((x_-.010, -8.10, .88), (x_+.010, -8.02, .97), c if c == 'rojo' else 'hierro', .003)
                P.tube([(x_, -8.10, .85), (x_, -8.24, .80), (x_+.02*s, -8.27, .56), (x_+.09*s, -8.20, .44), (x_+.15*s, -8.06, .52), (x_+.15*s, -7.96, .66)], .024, 8, 'goma', bend=.12)
        # ---- estribo bajo la puerta (en la caja)
        if d2: P.tube([(s*1.50, -6.22, 1.32), (s*1.50, -6.22, 1.21), (s*1.50, -5.73, 1.21), (s*1.50, -5.73, 1.32)], .013, 6, 'bastidor', bend=.02, seg=2)
        # ---- soporte de la barra de traccion exterior, bajo el faldon
        P.prism([(-7.98, .80), (-7.60, .80), (-7.66, .50), (-7.80, .42), (-7.98, .50)], 'x', s*1.10, s*1.22, 'bastidor'); P.cyl((s*1.06, -7.70, .54), (s*1.27, -7.70, .54), .06, 12, 'hierro') if d2 else None
        # ---- aletas de chapa a los lados del faro alto (en la 269 se ven como dos triangulos)
        P.prism([(.66*s, 3.60), (.86*s, 3.60), (.76*s, 3.78)], 'y', -7.55, -7.535, 'amarillo')
    # ---- faro alto en su capota
    P.loft([[V((a, -y, 3.86+b)) for a, b in roundpoly([(-w, -h), (w, -h), (w, h), (-w, h)], .10, (4, 2, 1)[lv])] for y, w, h in ((7.35, .20, .13), (7.50, .225, .155), (7.99, .225, .155), (8.00, .21, .14))], 'amarillo')
    P.loft([[V((a, -y, 3.86+b)) for a, b in roundpoly([(-w, -h), (w, -h), (w, h), (-w, h)], .10, (4, 2, 1)[lv])] for y, w, h in ((7.985, .232, .162), (8.03, .232, .162), (8.03, .20, .13), (8.005, .20, .13))], 'goma', caps=False)
    P.prism([(-7.95, 3.52), (-7.40, 3.62), (-7.40, 3.74), (-7.95, 3.74)], 'x', -.12, .12, 'amarillo')
    for x in (-.105, .105): P.lathe((x, -7.99, 3.86), (0, -1, 0), [(.092, 0), (.095, .028), (.085, .028), (.06, .014), (0, .008)], 18, 'optica'); P.lathe((x, -8.0, 3.86), (0, -1, 0), [(.082, .008), (.06, .026), (0, .034)], 14, '$faro')
    if d1: P.tube([(-.13, -7.94, 3.70), (-.45, -7.72, 3.63), (-.9, -7.55, 3.63)], .011, 5, 'cable', bend=.05)
    # ---- cajon de detras del faro
    P.box((-.56, -7.30, 3.60), (.56, -6.62, 3.98), 'amarillo', .018); P.box((-.60, -7.33, 3.965), (.60, -6.59, 3.995), 'amarillo', .008)
    # ---- barra horizontal bajo los parabrisas
    if d2:
        for s in (1, -1): P.tube([F(.02*s, 2.84, .055), F(1.30*s, 2.84, .055), F(1.30*s, 2.84, -.01)], .011, 6, 'amarillo', bend=.02, seg=2)
        for x in (-.85, -.4, 0, .4, .85): P.cyl(F(x, 2.84, -.01), F(x, 2.84, .055), .009, 5, 'amarillo')
    # ---- acoplamiento de mando multiple: caja con cable en -X, tapa redonda en +X
    o = F(-1.30, 2.66); P.box(o+V((-.12, -.10, -.09)), o+V((.12, .03, .09)), 'amarillo', .012); P.cyl(o+V((.0, -.09, -.02)), o+V((.06, -.20, -.13)), .06, 12, 'hierro')
    b = F(-.85, 2.33); P.lathe(b+V((0, .01, 0)), (0, -1, 0), [(.115, 0), (.115, .03), (.08, .035), (.08, .10), (.05, .12)], 16, 'amarillo'); P.cyl(b+V((0, -.10, 0)), b+V((.03, -.18, -.04)), .05, 10, 'hierro')
    P.tube([o+V((.06, -.20, -.13)), F(-1.30, 2.35, .20), F(-1.36, 1.95, .17), F(-1.20, 1.60, .15), F(-.90, 1.54, .15), F(-.66, 1.72, .17), F(-.68, 2.10, .20), b+V((.03, -.17, -.04))], .036, 10 if d2 else 5, 'goma', bend=.24, seg=6)
    b = F(.88, 2.33); P.lathe(b+V((0, .01, 0)), (0, -1, 0), [(.155, 0), (.155, .05), (.135, .065), (.135, .085), (.10, .10), (0, .105)], 22, 'amarillo'); P.box(b+V((-.02, -.10, .10)), b+V((.02, -.03, .20)), 'amarillo', .005); P.box(b+V((.02, -.08, -.25)), b+V((.10, .01, -.12)), 'amarillo', .008)
    # ---- toma del lado +X
    b = F(1.33, 1.80); P.box(b+V((-.05, -.09, -.14)), b+V((.05, .02, .14)), 'amarillo', .012); P.tube([b+V((0, -.05, -.12)), F(1.34, 1.35, .10), F(1.38, .95, .16), F(1.30, .55, .20), F(1.12, .50, .14), F(1.08, .72, .03)], .024, 8, 'goma', bend=.15)
    # ---- emblema alado de RENFE
    c = F(0, 2.42)
    if d2:
        lamina(P, [c+V((a, -.0275, b_)) for a, b_ in ((-.098, -.035), (.098, -.035), (.098, .035), (-.098, .035))], '#uv', (0, -1, 0), UVR(tex.EMB))
        P.lathe(c+V((0, .01, 0)), (0, -1, 0), [(.155, 0), (.155, .036), (.125, .036), (.125, .026), (0, .026)], 28, 'amarillo'); P.lathe(c+V((0, -.02, 0)), (0, -1, 0), [(.118, 0), (.118, .003), (.102, .003), (.102, 0)], 26, 'negro', False)
        for s in (1, -1):
            for z0, z1, x1 in ((.055, .115, .68), (-.012, .045, .50), (-.075, -.022, .34)):
                q = [(.14, z0), (x1-.10, z0+.02), (x1, z1), (.14, z1)]; P.loft([[F(s*a, 2.42+b_, o_) for a, b_ in q] for o_ in (-.005, .018)], 'amarillo')
    # ---- hueco del enganche, gancho y husillo
    P.box((-.57, -7.92, .78), (.57, -7.80, 1.28), 'negro', 0)
    for s in (1, -1): lamina(P, [(s*.56, -8.02, .80), (s*.56, -7.90, .80), (s*.56, -7.90, 1.26), (s*.56, -8.02, 1.26)], 'negro', (-s, 0, 0))
    for z in (.80, 1.26): lamina(P, [(-.56, -8.04, z), (.56, -8.04, z), (.56, -7.90, z), (-.56, -7.90, z)], 'negro', (0, 0, 1 if z < 1 else -1))
    P.box((-.30, -7.99, .86), (.30, -7.90, 1.22), 'bastidor', .015); P.box((-.07, -8.30, 1.0), (.07, -7.95, 1.11), 'hierro', .015); P.tube([(0, -8.27, 1.07), (0, -8.40, 1.11), (0, -8.47, 1.07), (0, -8.47, .99), (0, -8.40, .97)], .032, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -8.31, .76), (x+.012, -8.23, 1.06), 'hierro', .006)
        P.cyl((-.10, -8.27, .77), (.10, -8.27, .77), .024, 8, 'hierro'); P.cyl((0, -8.27, .86), (0, -8.27, .48), .020, 8, 'hierro'); P.cyl((-.10, -8.27, .62), (.10, -8.27, .62), .02, 8, 'hierro'); P.tube([(-.065, -8.27, .57), (-.07, -8.27, .41), (0, -8.27, .36), (.07, -8.27, .41), (.065, -8.27, .57)], .02, 7, 'hierro', bend=.05, seg=3)
        if d1:
            for x in (-.25, .25):
                for z in (.91, 1.04, 1.17): P.bolt((x, -7.99, z), (0, -1, 0), .018, 'acero')
    # ---- quitapiedras ancho en V
    xs = (0, .75, 1.15, 1.48); sec = lambda x, k: [V((x, -(8.36-.16*x-(.0 if k else .012)), .12+.10*max(0, x-1.15)/.33)), V((x, -(8.20-.14*x-(.0 if k else .012)), .47))]
    for s in (1, -1):
        rg = []
        for x in xs: a = sec(x, 1); b = sec(x, 0); rg.append([V((s*p.x, p.y, p.z)) for p in (a[0], a[1], b[1]+V((0, .02, 0)), b[0]+V((0, .02, 0)))])
        P.loft(rg, 'bastidor')
        for x in (.40, 1.10): P.viga((s*x, -8.10, .42), (s*x, -7.80, .66), .07, .02, (s, 0, 0), 'bastidor'); P.box((s*x-.035, -8.16, .30), (s*x+.035, -8.06, .46), 'bastidor', .004)
    # ---- interior de cabina: forro con las mismas ventanas, pupitre y asientos
    F_ = lambda x, z: F(x, z, -.05)
    if lv < 2:
        for s in (1, -1):
            for ext, hue, mp, out in (([(-7.66, 1.75), (-6.30, 1.75), (-6.30, 3.45), (-7.66, 3.45)], H['cab'], lambda y, z: V((s*(W-.05), y, z)), (-s, 0, 0)), ([(0, 1.75), (1.42, 1.75), (1.42, 3.47), (0, 3.47)], H['par'], lambda x, z: F_(s*x, z), (0, 1, 0))):
                pts = ext+hue
                for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in (ext, hue)]): lamina(P, [mp(*pts[i]) for i in t], 'interior', out)
        P.box((-1.45, -7.80, 1.75), (1.45, -7.38, 2.62), 'mesa', .03); P.box((.2, -7.72, 2.62), (1.3, -7.50, 2.78), 'mesa', .02)
        for x in (.45, .72, .99): P.cyl((x, -7.52, 2.70), (x, -7.485, 2.70), .055, 10, 'blanco')
        for x in (.72, -.72): P.box((x-.23, -7.05, 2.16), (x+.23, -6.65, 2.27), 'asiento', .03); P.box((x-.22, -6.72, 2.25), (x+.22, -6.62, 2.80), 'asiento', .03); P.cyl((x, -6.85, 1.76), (x, -6.85, 2.17), .05, 8, 'negro')
    lamina(P, [(-1.49, -7.80, 1.76), (1.49, -7.80, 1.76), (1.49, -6.30, 1.76), (-1.49, -6.30, 1.76)], 'mesa', (0, 0, 1)); lamina(P, [(-1.49, -6.31, 1.75), (1.49, -6.31, 1.75), (1.49, -6.31, 3.50), (-1.49, -6.31, 3.50)], 'interior', (0, -1, 0))

def aislador(P, x, y, h, r=.08, z0=ALTO, n=4, c='aislador'):
    pr = [(r*.6, 0)]
    if P.lv < 2:
        for k in range(n): a = .02+(h-.04)*k/n; b = (h-.04)/n; pr += [(r*.6, a+b*.1), (r, a+b*.4), (r*.6, a+b*.8)]
    P.lathe((x, y, z0-.03), (0, 0, 1), pr+[(r*.55, h)], 12, c)

def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); z = ALTO
    for s in (1, -1):                                                   # ventana central
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); marco(P, H['vc'], S, -.020, .014, -.05, .008, 'goma'); lamina(G, [S(a, b, -.018) for a, b in H['vc']], '$cristal', (s, 0, 0)); lamina(P, [S(a, b, -.16) for a, b in rr((-.34, 2.53), (.34, 3.46), 0, 1)], 'interior', (s, 0, 0))
        if d2:                                                          # placas de fabricante
            for y0, y1, z0, z1 in ((-.26, .26, 1.86, 2.03), (-.16, .16, 1.65, 1.82)): y0, y1 = sorted((-s*y0, -s*y1)); P.box(S(y0, z0, -.005), S(y1, z1, .008), 'gris', .003)
    # ---- bajo bastidor
    P.box((-1.555, -7.70, ZS+.005), (1.555, 7.70, ZS+.05), 'negro', 0); P.box((-1.40, -7.86, ZS+.005), (1.40, 7.86, ZS+.05), 'negro', 0)
    for s in (1, -1):
        k = s                                                           # el mismo orden visto desde cada costado
        q = sorted((k*-2.20, k*-.93)); P.box((s*.60, q[0], .47), (s*1.40, q[1], ZS), 'negro', .01); lamina(P, [(s*1.402, a, b) for a, b in ((q[0], .47), (q[1], .47), (q[1], 1.22), (q[0], 1.22))], '#uv', (s, 0, 0), UVR(tex.BAT))
        q = sorted((k*-.86, k*.66)); P.box((s*.60, q[0], .52), (s*1.44, q[1], ZS), 'cofre', .015)
        if d2:
            for y in (q[0]+.06, q[1]-.06): P.box((s*1.44, y-.02, .55), (s*1.452, y+.02, 1.26), 'cofre', .003)
            P.box((s*1.44, k*-.1-.05, .86), (s*1.465, k*-.1+.05, .91), 'acero', .004); P.box((s*1.42, k*-2.12-.04, 1.24), (s*1.47, k*-2.12+.04, 1.32), 'amarillo', .005)
        for y, z_, r_ in ((1.14, .80, .27), (1.62, .98, .17)):          # depositos de aire, atravesados
            P.cyl((s*.55, k*y, z_), (s*1.36, k*y, z_), r_, 20, 'bastidor', bev=.03 if d1 else 0)
            if d2: P.box((s*1.0, k*y-.04, z_), (s*1.06, k*y+.04, ZS), 'bastidor', .004)
        for e in (1, -1):                                               # soportes de las barras de traccion interiores
            P.prism([(e*2.22, ZS), (e*2.74, ZS), (e*2.74, .76), (e*2.70, .48), (e*2.60, .42), (e*2.44, .48), (e*2.40, .76)], 'x', s*1.10, s*1.22, 'bastidor'); P.cyl((s*1.06, e*2.58, .54), (s*1.27, e*2.58, .54), .06, 12, 'hierro')
            if d2: P.viga((s*1.16, e*2.72, .82), (s*1.16, e*3.02, ZS), .06, .08, (s, 0, 0), 'bastidor')
        if d1: P.tube([(s*1.32, -7.0, 1.27), (s*1.32, -3.2, 1.27), (s*1.32, 3.2, 1.27), (s*1.32, 7.0, 1.27)], .016, 6, 'cable')
    # ---- doble capota de ventilacion del reostato, junto a la cabina 1
    y0, y1 = -3.95, -1.87; n = (9, 5, 3)[lv]
    for s in (1, -1):
        arc = [(s*1.24, z-.10), (s*1.24, z+.37)]+[(s*(1.24-1.16*k/n), z+.37+.16*sin(pi*(.12+.88*k/n))-(.52*max(0, k/n-.62)/.38 if k/n > .62 else 0)*.75) for k in range(1, n+1)]+[(s*.08, z-.05)]
        P.prism(arc[::s], 'y', y0, y1, 'oxido'); u = UVR(tex.LAM); lamina(P, [(s*1.244, y0+.04, z+.0), (s*1.244, y1-.04, z+.0), (s*1.244, y1-.04, z+.36), (s*1.244, y0+.04, z+.36)], '#uv', (s, 0, 0), u)
        if d1:
            for y in (y0, (y0+y1)/2, y1): P.prism([(s*1.255, z-.08), (s*1.255, z+.39), (s*1.235, z+.39), (s*1.235, z-.08)], 'y', y-.02, y+.02, 'oxido')
    # ---- alta tension: barras, aisladores, disyuntor y resistencias
    for y in (-1.15, -.1, 1.0, 2.1, 3.2): aislador(P, .30, y, .24)
    P.tube([(.30, -1.25, z+.22), (.30, 3.9, z+.22)], .015, 7, 'oxido'); P.tube([(.05, -4.2, z+.30), (.05, -4.0, z+.20), (0, -3.9, z+.12), (0, -1.87, z+.12), (.30, -1.25, z+.22)], .014, 6, 'oxido', bend=.05)
    P.box((-.75, 1.60, z-.03), (-.15, 2.60, z+.08), 'oxido', .02)
    for y in (1.93, 2.27): aislador(P, -.45, y, .34, .10, z+.10, 5)        # disyuntor
    P.box((-.51, 1.78, z+.41), (-.39, 2.42, z+.48), 'acero', .012); P.tube([(-.45, 2.1, z+.45), (0, 2.1, z+.40), (.30, 2.1, z+.22)], .016, 7, 'acero', bend=.08)
    for e in (1, -1): aislador(P, .62, e*4.18, .50, .09, z, 6)            # pararrayos
    for x in (-.85, .75): P.box((x-.22, 2.75, z-.06), (x+.22, 3.45, z+.13), 'rojo', .015)
    for x, y in ((-.7, .5), (.85, 1.6), (.85, .2)) if d2 else (): P.lathe((x, y, z-.05), (0, 0, 1), [(.16, 0), (.16, .10), (.20, .10), (.20, .14), (0, .19)], 16, 'techo')
    for s in (1, -1):
        for e in (1, -1):
            P.box((s*1.18, e*5.0-1.2 if e > 0 else -6.2, z-.085), (s*1.22, 6.2 if e > 0 else -3.95, z-.03), 'techo', .004)
    P.box((1.18, -1.5, z-.085), (1.22, 3.8, z-.03), 'techo', .004); P.box((-1.22, -1.5, z-.085), (-1.18, 3.8, z-.03), 'techo', .004)

# ================= PANTOGRAFO (pivote hacia la cabina, codo hacia el centro) =================
L1, L2, YH, ZP, YPB = 1.50, 2.10, .60, ALTO+.24, -5.55
pose = lambda th: math.acos(min(1, (YH+L1*cos(th))/L2))                 # angulo del brazo superior para que la mesilla suba en vertical
def pbase(P):                                                           # aqui el codo va hacia +Y
    y0, y1 = YPB-.55, YPB+1.10
    for x in (-.52, .52):
        for y in (y0+.08, y1-.08): aislador(P, x, y, .17, .085)
        P.box((x-.04, y0, ALTO+.13), (x+.04, y1, ALTO+.19), 'rojo', .008)
    for y in (y0+.08, YPB, y1-.08): P.box((-.52, y-.04, ALTO+.135), (.52, y+.04, ALTO+.185), 'rojo', .006)
    for x in (-.24, .24): P.prism([(YPB-.10, ALTO+.17), (YPB+.10, ALTO+.17), (YPB+.04, ZP+.05), (YPB-.04, ZP+.05)], 'x', x-.015, x+.015, 'rojo')
    P.cyl((-.28, YPB, ZP), (.28, YPB, ZP), .028, 10, 'acero'); P.cyl((.13, YPB-.08, ZP), (.13, YPB-.48, ZP), .055, 12, 'negro'); P.box((-.62, y0-.20, ALTO-.03), (-.20, y0+.02, ALTO+.24), 'rojo', .015)
    P.tube([(-.4, y1-.1, ALTO+.18), (-.2, y1+.12, ALTO+.26), (.05, -4.2, ALTO+.30)], .012, 6, 'cable', bend=.05)
def plow(P):                                                            # a lo largo de +Y
    P.tube([(0, -.05, 0), (0, L1, 0)], .050, 12, 'rojo'); P.cyl((-.24, 0, 0), (.24, 0, 0), .045, 12, 'rojo'); P.cyl((-.15, L1, 0), (.15, L1, 0), .055, 12, 'rojo')
    for s in (1, -1): P.tube([(s*.20, 0, 0), (s*.20, .06, 0), (0, .55, 0)], .024, 7, 'rojo', bend=.04)
    if P.lv < 2: P.tube([(.09, .14, .07), (.09, L1-.03, .07)], .013, 6, 'acero')
def pup(P):                                                             # de codo (origen) hacia -Y
    P.cyl((-.12, 0, 0), (.12, 0, 0), .035, 10, 'acero')
    for s in (1, -1): P.tube([(.09*s, .03, 0), (.09*s, -.10, 0), (.38*s, -L2+.05, 0), (.38*s, -L2, 0)], .019, 8, 'rojo', bend=.05, seg=2)
    if P.lv < 2:
        for a, b, c, d in ((-.15, -.45, .15, -.45), (-.36, -L2+.22, .36, -L2+.22), (-.16, -.5, .34, -L2+.25), (.16, -.5, -.34, -L2+.25)): P.tube([(a, b, 0), (c, d, 0)], .010, 5, 'rojo')
    P.cyl((-.41, -L2, 0), (.41, -L2, 0), .017, 8, 'acero')
def phead(P):
    for y in (-.19, .19):
        Q = [(-.975, -.16), (-.95, -.06), (-.86, .05), (-.62, .115), (.62, .115), (.86, .05), (.95, -.06), (.975, -.16)]; P.tube([(x, y, z-.015) for x, z in Q], .015, 7, 'negro', bend=.06, seg=3); P.box((-.60, y-.022, .100), (.60, y+.022, .128), 'carbon', .004)
    for x in (-.38, .38): P.box((x-.018, -.20, .055), (x+.018, .20, .085), 'rojo', .005); P.cyl((x, 0, -.02), (x, 0, .07), .02, 8, 'acero')

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P, muelles=(-.20, .20), escalera=True):      # costados segun el dibujo y la foto de detalle de la ficha. La 251 usa el mismo
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; B = 'bastidor'; h = EMP/2
    for s in (1, -1):
        X = (s, 0, 0)
        # larguero recto, con un vientre central que baja hasta el apoyo de los muelles
        P.box((s*1.05, -1.66, .86), (s*1.23, 1.66, 1.06), B, .012); P.prism([(-.72, .87), (.72, .87), (.42, .62), (.42, .48), (-.42, .48), (-.42, .62)], 'x', s*1.06, s*1.22, B, .006 if d1 else 0)
        # suspension secundaria: dos muelles helicoidales altos a cada lado
        P.box((s*1.05, -.38, .40), (s*1.535, .38, .505), B, .010)
        if d1:
            for y in (-.37, -.12, .12, .37): P.box((s*1.533, y-.008, .405), (s*1.545, y+.008, .50), B, .002)
        for y in muelles:
            f = lambda z: V((s*1.385, y, z))
            if d1: P.coil(f(.505), f(1.19), .122, .025, 9.4, 'muelle', seg=12, n=6); P.cyl(f(.505), f(1.17), .080, 10, 'negro')
            else: P.cyl(f(.505), f(1.19), .142, 12, 'muelle')
            if d2: P.cyl(f(.50), f(.525), .150, 16, B); P.cyl(f(1.175), f(1.20), .150, 16, B)
            P.box((s*1.24, y-.165, 1.20), (s*1.53, y+.165, 1.295), B, .008)
        # amortiguador vertical junto al eje exterior y antilazo hacia el interior
        if d2:
            P.cyl((s*1.36, -h-.36, .90), (s*1.36, -h-.36, 1.17), .048, 12, B); P.cyl((s*1.36, -h-.36, 1.17), (s*1.36, -h-.36, 1.30), .028, 8, 'acero'); P.box((s*1.22, -h-.42, .88), (s*1.41, -h-.30, .92), B, .005)
            P.cyl((s*1.34, .70, 1.12), (s*1.34, 1.02, 1.12), .045, 12, B); P.cyl((s*1.34, 1.0, 1.12), (s*1.34, 1.34, 1.12), .024, 8, 'acero'); P.box((s*1.22, 1.30, .98), (s*1.39, 1.44, 1.17), B, .010); P.box((s*1.27, .60, 1.05), (s*1.41, .72, 1.29), B, .015)
        for y in (-h, h):
            e = 1 if y > 0 else -1
            # caja de grasa triangular: base ancha que sostiene un muelle a cada lado
            P.box((s*1.03, y-.50, .465), (s*1.28, y+.50, .515), B, .008); P.prism([(y-.49, .50), (y+.49, .50), (y+.13, .80), (y-.13, .80)], 'x', s*1.25, s*1.285, B); P.box((s*1.02, y-.15, .50), (s*1.27, y+.15, .80), B, .02)
            P.lathe((s*1.27, y, RR), X, [(.155, 0), (.155, .055), (.130, .070), (.085, .072), (.08, .092), (0, .097)], 20, B)
            if d1:
                for k in range(6): a = k*pi/3; P.bolt((s*1.34, y+.110*cos(a), RR+.110*sin(a)), X, .013, 'acero')
            for k in (1, -1):
                f = lambda z: V((s*1.14, y+k*.35, z))
                if d1: P.coil(f(.515), f(.86), .105, .020, 4.8, 'muelle', seg=10, n=5); P.cyl(f(.515), f(.86), .062, 10, 'negro')
                elif d2: P.cyl(f(.515), f(.86), .120, 10, 'muelle')
                if d2:                                                   # zapata
                    y_ = y+k*(RR+.035); P.box((s*.79, min(y_, y_+k*.05), RR-.17), (s*.89, max(y_, y_+k*.05), RR+.17), 'hierro', .008); P.viga((s*.84, y_+k*.06, RR), (s*.84, y_+k*.10, .93), .05, .035, X, B, .003)
            if d2: P.box((s*1.10, y-.33, .345), (s*1.22, y+.33, .42), B, .008); P.box((s*1.12, y-.06, .41), (s*1.20, y+.06, .47), B, .004)
            # arenero de tapa inclinada, por fuera de cada eje
            c = e*1.84; P.prism([(s*1.16, .64), (s*1.50, .64), (s*1.50, .99), (s*1.16, 1.09)], 'y', c-.20, c+.20, 'cofre', .006 if d1 else 0); P.viga((s*1.13, c, 1.103), (s*1.53, c, .985), .45, .014, (0, 0, 1), 'cofre', 0)
            if d2: P.box((s*1.05, e*1.62, .88), (s*1.17, e*1.98, 1.02), B, .006); P.tube([(s*1.30, c, .65), (s*1.24, c-e*.02, .42), (s*.92, c-e*.05, .24), (s*.84, c-e*.10, .11)], .020, 7, 'acero', bend=.09)
            # barra de traccion baja, de la punta del bogie al soporte de la caja
            y1, z1 = (YB-2.58, .54) if e > 0 else (YB-7.70, .54); P.tube([(s*1.165, e*1.62, .31), (s*1.165, y1, z1)], .036, 8, B)
            if d2: P.box((s*1.10, min(e*1.52, e*1.68), .25), (s*1.23, max(e*1.52, e*1.68), .38), B, .012); P.viga((s*1.14, e*1.60, .36), (s*1.14, e*1.60, .88), .10, .04, X, B, .004)
        # escalerilla de acceso, entre el eje exterior y los muelles
        if d2 and escalera:
            for y in (-.98, -.68): P.box((s*1.44, y-.016, .47), (s*1.475, y+.016, 1.02), B, .004)
            for z in (.47, .76): P.box((s*1.36, -1.0, z), (s*1.51, -.66, z+.022), B, .003)
            P.box((s*1.22, -.99, .97), (s*1.46, -.67, 1.0), B, .003); P.tube([(s*.98, -.5, .29), (s*.98, .62, .29)], .024, 7, B)
        if d1: P.tube([(s*1.245, -1.6, 1.03), (s*1.245, 1.6, 1.03)], .010, 5, 'oxido')
    # un solo motor por bogie y su reductor, que mueve los dos ejes
    P.box((-.80, -.52, .84), (.72, .52, 1.27), 'negro', .06)
    P.cyl((-.62, 0, .70), (.40, 0, .70), .40, 22, 'negro', bev=.04 if d1 else 0); P.box((-.50, -.42, .55), (.30, .42, .86), 'negro', .03); P.prism([(-h-.38, .50), (-h, .27), (h, .27), (h+.38, .50), (h+.38, .76), (h, .97), (-h, .97), (-h-.38, .76)], 'x', .42, .66, B, .02 if d1 else 0)
    P.box((-1.08, -.24, .42), (1.08, .24, .56), B, .02)
    for y in (-1.66, 1.66): P.box((-1.08, y-.05, .88), (1.08, y+.05, 1.02), B, .01)
    if d2:
        for y in (-1.60, 1.60): P.cyl((-.95, y, .80), (.95, y, .80), .028, 8, B)
def eje(P):
    p = [(.10, .72), (.10, .92), (.17, .92), (.20, .885), (.44, .872), (.535, .90), (.60, .905), (.6225, .90), (.625, .834), (.6285, .80), (.638, .782), (.6535, .772), (.6535, .757), (.640, .747), (.54, .747), (.50, .765), (.22, .79), (.17, .72)]
    for s in (1, -1):
        if P.lv < 2:
            k = len(P.c); n = P.sg(40); P.lathe((0, 0, 0), (1, 0, 0), [(r, a*s) for r, a in p+p[:1]], 40, 'rueda', False); P.c[k+7*n:k+12*n] = ['pulido']*(5*n)
        else: P.lathe((0, 0, 0), (s, 0, 0), [(0, .90), (.6225, .90), (.628, .80), (.6535, .757), (0, .747)], 40, 'rueda', False)
        P.cyl((s*.90, 0, 0), (s*1.06, 0, 0), .085, 12, 'acero')
        if P.lv == 0:
            for k in range(8): a = k*pi/4; P.cyl((s*.874, .33*cos(a), .33*sin(a)), (s*.880, .33*cos(a), .33*sin(a)), .035, 10, 'negro')
    P.cyl((-.76, 0, 0), (.76, 0, 0), .095, 14, 'polvo')

# ================= MATERIALES Y MONTAJE =================
MAT = {}
def materiales(sigla='269', sal=SAL):
    def img(n, cs): i = bpy.data.images.load(f'{sal}/{n}'); i.colorspace_settings.name = cs; return i
    m = bpy.data.materials.new('M_'+sigla); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; t = []
    for f, cs in ((f'T_{sigla}_Color.png', 'sRGB'), (f'T_{sigla}_Normal.png', 'Non-Color'), (f'T_{sigla}_ORM.png', 'Non-Color')): q = N.new('ShaderNodeTexImage'); q.image = img(f, cs); t.append(q)
    nm = N.new('ShaderNodeNormalMap'); sp = N.new('ShaderNodeSeparateColor'); va = N.new('ShaderNodeVertexColor'); va.layer_name = 'AO'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    for a, c in ((t[0].outputs[0], mx.inputs[6]), (va.outputs[0], mx.inputs[7]), (mx.outputs[2], b.inputs['Base Color']), (t[1].outputs[0], nm.inputs[1]), (nm.outputs[0], b.inputs['Normal']), (t[2].outputs[0], sp.inputs[0]), (sp.outputs[1], b.inputs['Roughness']), (sp.outputs[2], b.inputs['Metallic'])): L.new(a, c)
    g = bpy.data.materials.new('M_Cristal'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .034, 1); b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = .55; g.surface_render_method = 'BLENDED'
    f = bpy.data.materials.new('M_Faro'); f.use_nodes = True; b = f.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (1, .86, .66, 1); b.inputs['Emission Color'].default_value = (1, .70, .40, 1); b.inputs['Emission Strength'].default_value = .5
    MAT.update({'m': m, '$cristal': g, '$faro': f})

def objeto(P, name, angle=32):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in P.v], [], P.f); U = me.uv_layers.new(name='UVMap'); sl = []
    for p, c in zip(me.polygons, P.c):
        m = MAT.get(c, MAT['m'])
        if m not in sl: sl.append(m); me.materials.append(m)
        p.material_index = sl.index(m); p.use_smooth = True; q = P.uvq.get(p.index); w = (0, 0) if c[0] == '$' else None if q else tex.sw(c)
        for j, li in enumerate(p.loop_indices): U.data[li].uv = q[j] if q else w
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); por = {}
    for i, k in enumerate(P.pr):
        if k not in P.ab: por.setdefault(k, []).append(bm.faces[i])
    bmesh.ops.recalc_face_normals(bm, faces=[f for q in por.values() for f in q])
    for fc in por.values():                                             # volumen negativo = pieza del reves
        c0 = sum((f.calc_center_median() for f in fc), V())/len(fc)
        if sum((f.calc_center_median()-c0).dot(f.normal)*f.calc_area() for f in fc) < 0: bmesh.ops.reverse_faces(bm, faces=fc)
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(4) < math.radians(angle)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges); bm.to_mesh(me); bm.free(); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def pista(o, name, fr):
    act = bpy.data.actions.new(f'{name}|{o.name}'); o.animation_data_create(); o.animation_data.action = act; r0 = o.rotation_euler.copy()
    for t, r in fr: o.rotation_euler = r; o.keyframe_insert('rotation_euler', frame=t)
    for kp in [kp for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves for kp in fc.keyframe_points]: kp.interpolation = 'LINEAR'
    slot = o.animation_data.action_slot; o.animation_data.action = None; tr = o.animation_data.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.action_slot = slot; tr.mute = True; o.rotation_euler = r0

def giros(th): ph = pose(th); return (th, 0, 0), (-(ph+th), 0, 0), (ph, 0, 0)     # brazo inferior, superior y mesilla
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return objeto(P, n)
    root = vacio('Renfe_269', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales')
    for o in (cj, det, cr): o.parent = root
    b1 = pieza(bogie, 'Bogie_1', Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -YB, RR); b2.location = (0, YB, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza(eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-EMP/2, EMP/2, EMP/2, -EMP/2)): e.parent = b; e.location = (0, y, 0)
    pan = []; base = [pieza(f, f'Panto_1_{n}') for f, n in ((pbase, 'base'), (plow, 'brazo_inferior'), (pup, 'brazo_superior'), (phead, 'mesilla'))]
    for i in (1, 2):
        r = vacio(f'Pantografo_{i}'); r.parent = root; q = base if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in base]
        if i == 2: r.rotation_euler = (0, 0, pi)
        a, lo, up, hd = q; a.parent = lo.parent = r; up.parent = lo; hd.parent = up; lo.location = (0, YPB, ZP); up.location = (0, L1, 0); hd.location = (0, -L2, 0); pan.append((lo, up, hd))
        for o, g in zip((lo, up, hd), giros(math.radians(3 if i == 1 else 24))): o.rotation_euler = g          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data                             # chapas de muchos lados: un solo tono, sin sombras triangulares
    for p in det.data.polygons:
        if len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    at = cj.data.color_attributes['AO']; at.data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))     # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', [(t, ((1 if i < 2 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
        for k in (0, 1):
            fr = [[], [], []]
            for t in range(1, 122, 6):
                u = (t-1)/120; u = u*u*(3-2*u)
                for L, g in zip(fr, giros(math.radians(3+28*u))): L.append((t, g))
            for o, L in zip(pan[k], fr): pista(o, f'Pantografo_{k+1}_subir', L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col

def generar(nombre, sigla, OUT, montar):
    """monta y exporta los tres niveles y el .blend. Lo usa tambien la 251"""
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); materiales(sigla, OUT)
    for lv in (0, 1, 2):
        c = montar(lv)
        if lv:                                                          # texturas mas pequenas en los niveles lejanos
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for o in bpy.data.objects: o.select_set(o.name in c.objects)
        pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
        bpy.ops.export_scene.gltf(filepath=OUT+f'{nombre}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=91, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
        for o, (l, g) in pose_.items():                                      # la exportacion deja las piezas animadas en otra pose
            if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(t, 'is_solo', False), setattr(t, 'mute', True)) for t in o.animation_data.nla_tracks]
            o.location, o.rotation_euler = l, g
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection
    for n in ('LOD1', 'LOD2'): vl.children[n].hide_viewport = True; bpy.data.collections[n].hide_render = True
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 121; bpy.ops.wm.save_as_mainfile(filepath=OUT+nombre+'.blend', compress=True); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': generar('Renfe_269', '269', (sys.argv[1] if len(sys.argv) > 1 else SAL).rstrip('/')+'/', montar)
