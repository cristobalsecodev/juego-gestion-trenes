"""Renfe 251-004: geometria en tres niveles de detalle, UV, oclusion, animaciones y exportacion.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, cabina 1 hacia -Y, Z = 0 en la cabeza del carril. +X = lado izquierdo de la marcha.
Los bogies, los ejes, los pantografos y la exportacion son los de la 269: las dos series comparten el bogie."""
import bpy, os, sys, math, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida')
def cargar(n, f): sp = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
r9 = cargar('modelo_269', os.path.join(AQUI, '../../renfe_269/fuente/modelo.py')); tex = cargar('texturas_251', AQUI+'/texturas.py'); r9.tex = tex
from mathutils import Vector as V, Matrix
from mathutils.geometry import tessellate_polygon
P3, oclusion, roundpoly, Casco, lamina, marco, UVR, rr, MAT = r9.P3, r9.oclusion, r9.roundpoly, r9.Casco, r9.lamina, r9.marco, r9.UVR, r9.rr, r9.MAT; sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()

# ---- ficha de Renfe
TOPES, PIV, EMP, RR, W = 20.70, 6.25, 2.28, .625, 3.19/2       # PIV: entre pivotes seguidos; hay tres bogies
# ---- medidas sacadas de las fotos (ver README)
ZB, Z1, ZM, ZC = 1.29, 3.55, 1.58, 3.80                        # canto bajo del costado, arranque del techo, bajo del morro y centro del techo
VP, RC, YCJ, RCJ = .22, .27, 9.70, .17                         # quilla del morro, radio de sus esquinas; frente del cajon de los topes y su radio
MORRO = [(ZM, 10.05), (1.77, 10.08), (2.05, 10.13), (2.39, 10.15), (2.69, 10.15), (2.77, 10.10), (2.975, 9.935), (3.0, 9.855), (3.65, 9.425)]          # perfil del morro en el centro: (z, y)
CAE = (0, 0, 0, 0, 0, .02, .07, .075, .08)                     # lo que baja cada linea por metro hacia fuera
PAR = [(.06, 3.045), (1.27, 2.965), (1.27, 3.505), (.06, 3.60)]; VC = ((-8.86, 2.79), (-8.41, 3.43)); PU = ((-8.20, 1.76), (-7.72, 3.43))
ZH = 1.455                                                     # el costado sube sobre el bogie central
al = math.atan(VP); TG = RC*math.tan((pi/2-al)/2)

def yf(x, z):                                                  # |y| del morro
    x = abs(x); zs = [a-c*x for (a, _), c in zip(MORRO, CAE)]; return float(np.interp(z, zs, [b for _, b in MORRO]))-VP*x
F = lambda x, z, o=0.: V((x, -yf(x, z)-o, z))
def niv(lv): return (range(9), (0, 2, 4, 5, 6, 7, 8), (0, 4, 6, 7, 8))[lv]
def huecos(lv):
    n = (4, 2, 1)[lv]; r = lambda q: q if lv < 2 else 0
    return {'cab': rr(*VC, r(.05), n), 'puerta': rr(*PU, r(.10), n), 'par': roundpoly(PAR, r(.03), n)}
def esq(z0, i, t):                                             # contorno +X de la linea i del morro, en el angulo t de la esquina
    x = W-RC+RC*sin(t); z = MORRO[i][0]-CAE[i]*(W-RC*.5); yc = -(MORRO[i][1]-VP*W)+TG; return V((x, yc-RC*cos(t), z))

def caja(lv):
    C = Casco(); H = huecos(lv); na = (7, 4, 2)[lv]; I = niv(lv); angs = [al+(pi/2-al)*k/na for k in range(na+1)]; xe = W-TG*cos(al)
    for M in (I4, ROT):
        C.M = M; e = 1 if M is I4 else -1                      # e: este extremo esta en -Y (1) o en +Y (-1)
        for s in (1, -1):
            sd = s*e; der = sd*-e > 0; ul = lambda y, z: tex.uv_lado(e*y, z, sd, der); uf = lambda x, z: tex.uv_frente(s*x, z); esp = lambda v: V((s*v[0], v[1], v[2]))
            fin = [esq(0, i, pi/2) for i in I]; ext = [(0, ZH), (0, Z1)]+[(p.y, min(p.z, Z1)) for p in fin[::-1]]+[(-YCJ+RCJ, ZM), (-YCJ+RCJ, ZB), (-1.62, ZB), (-1.24, ZH)]; ext[2] = (ext[2][0], Z1)
            C.panel(ext, [H['cab'], H['puerta']], lambda y, z: (s*W, y, z), (s, 0, 0), ul)
            # ---- medio morro: bandas planas entre las lineas, con el parabrisas en la de arriba
            nb = [V((VP, -1, 0)) for _ in I]
            for k, (i, j) in enumerate(zip(I, I[1:])): d = MORRO[i][1]-MORRO[j][1]; h = MORRO[j][0]-MORRO[i][0]; nb[k] = V((VP, -1, d/h)).normalized()
            def nn(k, abajo):                                   # suaves en el lomo, vivas en el quiebro del parabrisas
                i = I[k] if abajo else I[k+1]; o = k-1 if abajo else k+1; return (nb[k]+nb[o]).normalized() if 0 <= o < len(I)-1 and i in (4, 5) else nb[k]
            L = lambda i, x: V((x, -(MORRO[i][1]-VP*x), MORRO[i][0]-CAE[i]*x)); X = [0, xe]
            for k, (i, j) in enumerate(zip(I, I[1:])):
                if j == 8:
                    q = [L(i, 0), L(i, xe), L(j, xe), L(j, 0)]; C.panel([(p.x, p.z) for p in q], [H['par']], lambda x, z: esp(F(x, z)), esp(nb[k]), uf); continue
                C.cara([esp(p) for p in (L(i, 0), L(i, xe), L(j, xe), L(j, 0))], [esp(nn(k, True))]*2+[esp(nn(k, False))]*2, [uf(p.x, p.z) for p in (L(i, 0), L(i, xe), L(j, xe), L(j, 0))])
            E = [[L(i, xe)]+[esq(0, i, t) for t in angs[1:]] for i in I]          # esquinas
            for k in range(len(I)-1):
                for a in range(na):
                    q = [E[k][a], E[k][a+1], E[k+1][a+1], E[k+1][a]]; ns = [V((sin(t), -cos(t), nn(k, z).z*(1-(t-al)/(pi/2-al)))).normalized() for t, z in ((angs[a], True), (angs[a+1], True), (angs[a+1], False), (angs[a], False))]
                    C.cara([esp(p) for p in q], [esp(n) for n in ns], [ul(p.y, p.z) for p in q] if a >= na/2 else [uf(p.x, p.z) for p in q])
            C.cara([esp(p) for p in [V((0, -9.3, ZM)), *([L(0, 0)]+E[0]), V((W, -9.3, ZM))]], [(0, 0, -1)]*(len(E[0])+3), [tex.sw('azul_osc')]*(len(E[0])+3))          # panza
            # ---- cajon de los topes, bajo el morro
            K = [V((0, -YCJ, 0)), V((1.0, -YCJ, 0))]+[V((W-RCJ+RCJ*sin(t), -YCJ+RCJ-RCJ*cos(t), 0)) for t in [pi/2*k/na for k in range(na+1)]]; nK = [V((0, -1, 0))]*2+[V((sin(pi/2*k/na), -cos(pi/2*k/na), 0)) for k in range(na+1)]
            for a in range(len(K)-1): q = [K[a]+V((0, 0, ZB)), K[a+1]+V((0, 0, ZB)), K[a+1]+V((0, 0, ZM)), K[a]+V((0, 0, ZM))]; C.cara([esp(p) for p in q], [esp(nK[a]), esp(nK[a+1]), esp(nK[a+1]), esp(nK[a])], [uf(p.x, p.z) for p in q])
            # ---- techo: canto redondeado, visera saliente y lomo bombeado
            i = 8; nx = (4, 2, 1)[lv]; per = [(L(i, xe*k/nx), V((VP, -1, 0)).normalized(), 1.) for k in range(nx+1)]+[(esq(0, i, t), V((sin(t), -cos(t), 0)), max(0, cos(t))**2) for t in angs[1:]]+[(V((W, y, Z1)), V((1, 0, 0)), 0.) for y in ((-7.5, -6, -4, -2, 0) if lv < 2 else (-5, 0))]
            per = [(V((p.x, p.y, max(p.z, Z1-.02) if n.x > .99 else p.z)), n, f) for p, n, f in per]
            pf = [(0, 0, 0), (.012, .004, .012), (.02, .035, .16), (.0, .075, .15), (-.06, .105, .07), (-.17, .13, -.05)] if lv < 2 else [(0, 0, 0), (.01, .04, .15), (-.17, .13, -.05)]          # (fuera, arriba, fuera en el morro)
            def bo(q, j): p, n, f = q; a, b, c = pf[j]; return p+n*(a+(c-a)*f)+V((0, 0, b))
            def nb_(q, j): a, b = pf[max(0, j-1)], pf[min(len(pf)-1, j+1)]; f = q[2]; d = (b[0]+(b[2]-b[0])*f)-(a[0]+(a[2]-a[0])*f); h = b[1]-a[1]; return (q[1]*h+V((0, 0, -d))).normalized() if (h or d) else q[1]
            for q0, q1 in zip(per, per[1:]):
                for j in range(len(pf)-1): p = [bo(q0, j), bo(q1, j), bo(q1, j+1), bo(q0, j+1)]; C.cara([esp(a) for a in p], [esp(n) for n in (nb_(q0, j), nb_(q1, j), nb_(q1, j+1), nb_(q0, j+1))], [tex.sw('azul')]*4)
            zc = lambda y: ZC-.055*max(0, min(1, (-y-8.7)/.9))**2; b0 = [bo(q, len(pf)-1) for q in per]; ns = (4, 3, 2)[lv]
            tz = lambda p, u: (V((p.x*u, p.y, zc(p.y)-(zc(p.y)-p.z)*u*u)), V((p.x*u*.13, 0, 1)))
            for p, q in zip(b0, b0[1:]):
                for j in range(ns): g = [tz(p, j/ns), tz(p, (j+1)/ns), tz(q, (j+1)/ns), tz(q, j/ns)]; C.cara([esp(a) for a, _ in g], [esp(n) for _, n in g], [tex.sw('azul')]*4 if (p.y+q.y)/2 < -8.6 else [tex.uv_zona('techo', a.y*e+20, s*a.x+1.5) for a, _ in g])
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, t in enumerate(C.uv): u.data[i].uv = t
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(n) for n in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= CABINA Y TESTERO =================
def cabina(P, G):
    """un extremo completo, dibujado hacia -Y"""
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; H = huecos(lv); bv = lambda q: q if d1 else 0
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); FS = lambda x, z, o=0.: F(s*x, z, o); X = (s, 0, 0)
        # ---- parabrisas y ventanilla
        marco(P, H['par'], FS, -.012, .034, -.05, .012, 'alu'); lamina(G, [FS(a, b, -.020) for a, b in H['par']], '$cristal', (0, -1, 0)); marco(P, H['cab'], S, -.020, .016, -.05, .010, 'alu'); lamina(G, [S(a, b, -.02) for a, b in H['cab']], '$cristal', X)
        if d1:
            for i in range(9): t = i/8; [P.bolt(FS(.07+1.19*t, z0+(z1-z0)*t, .012), (0, -1, .3), .008, 'acero') for z0, z1 in ((3.025, 2.945), (3.615, 3.52))]
        if d2:
            a = FS(.30 if s > 0 else .42, 3.63, .02); b = FS(.62, 3.40, .035); P.tube([a, b], .009, 5, 'negro'); P.tube([b+V((s*-.10, 0, .13)), b+V((s*.12, -.02, -.22))], .010, 5, 'goma')          # limpiaparabrisas, colgados de la visera
            P.tube([FS(.02, 2.955, .0), FS(.02, 2.955, .03), FS(1.05, 2.865, .03), FS(1.12, 2.80, .02)], .010, 6, 'azul', bend=.03, seg=2)          # barra bajo el cristal
        # ---- cristal abatible gris, retrovisor plegado, piloto lateral
        q = [(-8.99, 2.80), (-8.99, 3.36), (-9.07, 3.36), (-9.20, 3.20), (-9.22, 2.80)]; P.prism(roundpoly(q, .03 if d2 else 0, 2), 'x', s*(W-.002), s*(W+.022), 'gris', bv(.004))
        if d2:
            for z in (2.92, 3.24): P.box(S(-9.25, z-.012, .0), S(-9.12, z+.012, .040), 'azul_osc', .003)
            P.tube([S(-9.26, 3.38, -.03), S(-9.26, 3.36, .05), S(-9.26, 2.58, .05), S(-9.26, 2.55, -.03)], .012, 6, 'azul', bend=.02, seg=2)
            p = esq(0, 7, .95); p = V((s*p.x, p.y, 2.93)); P.box(p+V((-.05, -.05, -.035)), p+V((.05, .05, .035)), 'azul', .006); P.lathe(p+V((s*.03, -.045, 0)), (s*.4, -1, 0), [(.030, 0), (.030, .02), (0, .028)], 10, 'optroja')
        # ---- puerta rehundida con sus dos asideros de media luna, y pasamanos
        lamina(P, [S(y, z, -.035) for y, z in H['puerta']], 'azul', X); marco(P, H['puerta'], S, -.012, .008, -.04, .008, 'azul'); lamina(P, [S(y, z, -.032) for y, f in ((PU[0][0]+.04, 1), (PU[1][0]-.04, -1)) for z in tex.FRANJA[::f]], 'amarillo', X)
        if d2:
            for z in (2.80, 2.08): P.prism([(PU[0][0]+.02, z-.15)]+[(PU[0][0]+.02+.12*sin(t), z-.15*cos(t)) for t in [pi*k/8 for k in range(1, 8)]]+[(PU[0][0]+.02, z+.15)], 'x', s*(W-.040), s*(W-.030), 'azul_osc'); P.box(S(PU[0][0]+.03, z-.012, -.035), S(PU[0][0]+.11, z+.012, -.010), 'acero', .003)
            for y in (-7.63, -8.31): P.tube([S(y, 1.06 if y < -8 else 1.30, -.02), S(y, 1.18 if y < -8 else 1.34, .042), S(y, 3.50, .042), S(y, 3.52, -.005)], .013, 7, 'azul', bend=.02, seg=2); [P.box(S(y-.018, z-.012, 0), S(y+.018, z+.012, .036), 'azul', 0) for z in (1.75, 2.45, 3.15)]
        # ---- faros: caja saliente en la esquina, con dos opticas; piloto doble encima
        sec = lambda y, x0, x1, z0, z1: [V((s*a, y+.13*(b-1.68) if y < -9.8 else y, b)) for a, b in roundpoly([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .035 if d2 else 0, (3, 1, 1)[lv])]; sec2 = lambda k: [V((p.x, p.y-k-.26*(p.z-1.68), p.z)) for p in sec(-9.93, 1.12, 1.555, 1.68, 2.39)]
        P.loft([sec(-9.25, 1.12, W-.012, 1.72, 2.385), sec2(0.)], 'azul')
        if d2: P.loft([[V((p.x*.0+(s*1.3375+(p.x-s*1.3375)*k), p.y+o, 2.035+(p.z-2.035)*(1-(1-k)*.62))) for p in sec2(0.)] for k, o in ((1., .0), (1., -.012), (.955, -.012), (.955, .03))], 'azul', caps=False)
        for z in (2.215, 1.855):
            o = V((s*1.335, -9.935-.13*(z-1.68), z)); d = V((0, -1, 0)); P.lathe(o+d*-.01, d, [(.118, 0), (.118, .022), (.092, .030), (.090, .012)] if d2 else [(.112, 0), (.095, .02)], 22, 'blanco', not d2); P.lathe(o, d, [(.092, .0), (.090, .014), (.05, .026), (0, .030)] if d2 else [(.09, .02), (0, .03)], 18, '$faro' if z > 2 else 'optica')
        if d2:
            P.box(FS(1.08, 2.445, -.03), FS(1.40, 2.50, .0)+V((0, -.05, 0)), 'amarillo', .005); [P.box(FS(x-.035, 2.45, .02), FS(x+.035, 2.495, .02)+V((0, -.05, 0)), 'optroja', .004) for x in (1.17, 1.31)]
            P.tube([FS(1.10, 2.37, -.02), FS(.95, 2.37, .10), FS(.95, 1.62, .10), FS(.95, 1.60, -.02)], .012, 6, 'azul', bend=.03, seg=2)
        # ---- persiana cromada del morro y alas de la placa
        for z in [1.795+.058*k for k in range(5)] if d2 else (): P.viga(FS(0, z, .008), FS(1.07, z, .008), .034, .030, (0, -1, 0), 'cromo', bv(.006))
        P.loft([[V((s*.45, -10.19, 2.59)), V((s*.45, -10.19, 2.39)), FS(.45, 2.39, -.02), FS(.45, 2.59, -.02)], [FS(.90, 2.59, .004), FS(.90, 2.575, .004), FS(.90, 2.575, -.02), FS(.90, 2.59, -.02)]], 'amarillo')
        # ---- faldon gris de la esquina, con su estribo
        P.prism([(-8.27, ZB+.005), (-8.36, 1.22), (-8.64, .85), (-YCJ+RCJ, .85), (-YCJ+RCJ, ZB+.005)], 'x', s*(W-.035), s*(W-.004), 'gris', 0); n = (6, 3, 1)[lv]; ar = [pi/2*k/n for k in range(n+1)]
        P.loft([[V((s*(W-RCJ+(RCJ-d)*sin(t)), -YCJ+RCJ-(RCJ-d)*cos(t), z)) for t, z, d in ((t, .85, .004), (t, ZB+.005, .004), (t, ZB+.005, .035), (t, .85, .035))] for t in ar[::-1]], 'gris'); P.box((s*1.31, -YCJ+.004, .85), (s*(W-RCJ+.002), -YCJ+.035, ZB+.005), 'gris', 0)
        if d2: P.box(S(-9.17, 1.05, -.01), S(-8.98, 1.24, .006), 'gris', .004); P.box(S(-9.12, 1.115, .0), S(-9.03, 1.135, .03), 'gris_osc', .003)
        # ---- topes
        D = -1.715; x = .975*s; P.cyl((x, -7.80+D, 1.06), (x, -8.32+D, 1.06), .150, 18, 'bastidor', bev=bv(.01)); P.cyl((x, -8.30+D, 1.06), (x, -8.56+D, 1.06), .115, 16, 'acero')
        if d2: P.lathe((x, -8.26+D, 1.06), (0, -1, 0), [(.150, 0), (.170, .008), (.170, .045), (.150, .055)], 18, 'bastidor', False)
        T = [(.675, .90), (.74, .85), (1.21, .85), (1.275, .90), (1.275, 1.225), (1.23, 1.275), (.72, 1.275), (.675, 1.225)]; q = [(s*a, b) for a, b in T][::s]; P.loft([[V((x+(a-x)*k, y+D, 1.06+(b-1.06)*k)) for a, b in q] for y, k in ((-8.545, 1.), (-8.60, 1.), (-8.618, .96), (-8.632, .60), (-8.635, .0))], 'negro')
        if d2:                                                          # mangas y conos de aire
            for x_, c in ((.33, 'azul'), (.47, 'rojo')):
                x_ *= s; P.box((x_-.028, -8.10+D, .80), (x_+.028, -7.90+D, .87), c, .008); P.box((x_-.010, -8.08+D, .86), (x_+.010, -8.0+D, .95), c, .003); P.tube([(x_, -8.08+D, .83), (x_, -8.22+D, .78), (x_+.02*s, -8.25+D, .54), (x_+.09*s, -8.18+D, .42), (x_+.15*s, -8.04+D, .50), (x_+.15*s, -7.90+D, .64)], .024, 8, 'goma', bend=.12)
            P.cyl((s*1.25, -9.45, .66), (s*1.25, -9.66, .66), .10, 14, 'hierro', bev=bv(.01)); P.box((s*.86, -9.62, .58), (s*1.12, -9.45, .80), 'bastidor', .01)
        P.prism([(-9.05, ZB), (-8.50, ZB), (-8.62, .56), (-8.72, .47), (-8.84, .50)], 'x', s*1.10, s*1.22, 'bastidor')          # soporte de la barra de traccion de fuera
        P.prism([(.60*s, 3.70), (.83*s, 3.70), (.715*s, 4.04)], 'y', -8.99, -8.975, 'azul')          # aletas del techo
        if d2: P.cyl((s*.72, -8.975, 3.93), (s*.72, -8.80, 3.93), .022, 8, 'azul'); P.lathe((s*.72, -8.84, 3.93), (0, 1, 0), [(.03, 0), (.045, .06), (.09, .13), (.095, .14)], 14, 'azul', True); P.box((s*.68, -8.80, 3.72), (s*.76, -8.76, 3.93), 'azul', 0)
    # ---- placa de matricula, luz roja y faro alto
    P.box((-.45, -10.19, 2.39), (.45, -10.10, 2.59), 'azul_osc', 0); lamina(P, [(-.45, -10.1915, 2.39), (.45, -10.1915, 2.39), (.45, -10.1915, 2.59), (-.45, -10.1915, 2.59)], '#uv', (0, -1, 0), UVR(tex.PLACA))
    if d2: P.box(F(-.045, 2.20, -.01), F(.045, 2.33, .05), 'amarillo', .010); P.box((-.05, -9.62, 3.655), (.05, -9.45, 3.725), 'azul', .006); P.box((-.028, -9.63, 3.665), (.028, -9.61, 3.715), 'optroja', .003)
    ro = lambda w, h, r: roundpoly([(-w, -h), (w, -h), (w, h), (-w, h)], r, (4, 2, 1)[lv])
    P.loft([[V((a, y, zc_+b)) for a, b in ro(w, h, r)] for y, w, h, r, zc_ in ((-8.62, .10, .03, .025, 3.80), (-8.80, .17, .085, .07, 3.85), (-9.10, .195, .135, .11, 3.885), (-9.52, .195, .14, .11, 3.89))], 'gris_osc'); P.loft([[V((a, y, 3.89+b)) for a, b in ro(w, h, .10)] for y, w, h in ((-9.505, .205, .150), (-9.55, .205, .150), (-9.55, .180, .125), (-9.525, .180, .125))], 'gris', caps=False)
    for x in (-.088, .088): P.lathe((x, -9.515, 3.89), (0, -1, 0), [(.082, 0), (.084, .026), (.074, .026), (.05, .012), (0, .006)], 18, 'optica'); P.lathe((x, -9.525, 3.89), (0, -1, 0), [(.072, .008), (.05, .022), (0, .028)], 14, '$faro')
    # ---- cajon de los topes: rejilla saliente, traviesa, gancho y husillo
    P.box((-.56, -9.875, 1.27), (.56, -YCJ+.02, 1.555), 'azul', bv(.008)); [lamina(P, [(x-.25, -9.8765, 1.315), (x+.25, -9.8765, 1.315), (x+.25, -9.8765, 1.525), (x-.25, -9.8765, 1.525)], '#uv', (0, -1, 0), UVR(tex.LAM)) for x in (-.27, .27)]
    P.box((-1.33, -9.60, .84), (1.33, -9.40, ZB+.01), 'bastidor', bv(.012)); P.box((-.32, -9.72, .86), (.32, -9.58, 1.24), 'negro', bv(.012)); D = -1.715
    P.box((-.07, -8.30+D, 1.0), (.07, -7.95+D, 1.11), 'hierro', .015); P.tube([(0, -8.27+D, 1.07), (0, -8.40+D, 1.11), (0, -8.47+D, 1.07), (0, -8.47+D, .99), (0, -8.40+D, .97)], .032, 8, 'hierro', bend=.04)
    if d2:
        for x in (-.075, .075): P.box((x-.012, -8.31+D, .76), (x+.012, -8.23+D, 1.06), 'cromo', .006)
        P.cyl((-.10, -8.27+D, .77), (.10, -8.27+D, .77), .024, 8, 'hierro'); P.cyl((0, -8.27+D, .86), (0, -8.27+D, .48), .020, 8, 'hierro'); P.cyl((-.10, -8.27+D, .62), (.10, -8.27+D, .62), .02, 8, 'hierro'); P.tube([(-.065, -8.27+D, .57), (-.07, -8.27+D, .41), (0, -8.27+D, .36), (.07, -8.27+D, .41), (.065, -8.27+D, .57)], .02, 7, 'cromo', bend=.05, seg=3)
        P.tube([(1.12, -9.80, 1.50), (1.12, -9.82, 1.0), (1.12, -9.86, .60), (.98, -9.88, .36), (.80, -9.86, .40), (.76, -9.74, .66)], .026, 8, 'goma', bend=.14); P.cyl((1.12, -9.80, 1.28), (1.12, -9.78, 1.60), .038, 10, 'azul')          # cable de calefaccion del tren
        P.lathe((0, -9.55, .50), (0, -1, 0), [(.26, 0), (.26, .05), (.18, .13), (0, .15)], 18, 'hierro')
    # ---- quitanieves plano, de lado a lado
    q = lambda k: [V((-1.53, -9.53-k, .52)), V((-.92, -9.83-k, .17)), V((.92, -9.83-k, .17)), V((1.53, -9.53-k, .52))]; P.loft([q(0.), q(-.022)], 'oxido'); P.box((-1.53, -9.53, .505), (1.53, -9.38, .52), 'bastidor', 0)
    for x in (-1.12, -.42, .42, 1.12) if d2 else (): P.viga((x, -9.62, .40), (x, -9.35, .84), .08, .025, (1, 0, 0), 'bastidor')
    # ---- interior de cabina
    if d2:
        for s in (1, -1):
            for ext, hue, mp, out in (([(-9.05, 1.75), (-8.33, 1.75), (-8.33, 3.50), (-9.05, 3.50)], H['cab'], lambda y, z: V((s*(W-.05), y, z)), (-s, 0, 0)), ([(0, 3.0), (1.36, 2.90), (1.36, 3.53), (0, 3.64)], H['par'], lambda x, z: F(s*x, z, -.05), (0, 1, 0))):
                pts = ext+hue; [lamina(P, [mp(*pts[i]) for i in t], 'interior', out) for t in tessellate_polygon([[V((*p, 0)) for p in q] for q in (ext, hue)])]
        P.box((-1.42, -9.45, 1.75), (1.42, -8.98, 2.70), 'mesa', .03); P.box((.2, -9.42, 2.70), (1.25, -9.15, 2.86), 'mesa', .02)
        for x in (.45, .72, .99): P.cyl((x, -9.17, 2.78), (x, -9.135, 2.78), .055, 10, 'blanco')
        for x in (.72, -.72): P.box((x-.23, -8.62, 2.16), (x+.23, -8.22, 2.27), 'asiento', .03); P.box((x-.22, -8.29, 2.25), (x+.22, -8.19, 2.85), 'asiento', .03); P.cyl((x, -8.42, 1.76), (x, -8.42, 2.17), .05, 8, 'negro')
    lamina(P, [(-1.53, -9.45, 1.76), (1.53, -9.45, 1.76), (1.53, -7.55, 1.76), (-1.53, -7.55, 1.76)], 'mesa', (0, 0, 1)); lamina(P, [(-1.53, -7.56, 1.75), (1.53, -7.56, 1.75), (1.53, -7.56, 3.60), (-1.53, -7.56, 3.60)], 'interior', (0, -1, 0))

# ================= COSTADOS, TECHO Y BAJOS =================
def aisl(P, x, y, h, r=.08, z0=ZC, n=4): r9.aislador(P, x, y, h, r, z0, n)
def chapa_zona(P, q, out, k='capota'):                                  # chapa sucia, con la textura en metros
    q = [V(p) for p in q]; a = (q[1]-q[0]); L = a.length; h = (q[3]-q[0]).length; y0 = q[0].y+20; lamina(P, q, '#uv', out, [tex.uv_zona(k, y0+u, v) for u, v in ((0, .1), (L, .1), (L, .1+h), (0, .1+h))])
def centro(P, G):
    lv = P.lv; d1 = lv == 0; d2 = lv < 2; bv = lambda q: q if d1 else 0
    for sd in (1, -1):                                                  # rejillas de cada costado; r = hacia la derecha de quien mira
        S = lambda r, z, o=0.: V((sd*(W+o), sd*r, z)); X = (sd, 0, 0)
        for a, b, t in tex.REJ[sd]:
            if d2: marco(P, roundpoly([(a, tex.ZR0), (b, tex.ZR0), (b, tex.ZR1), (a, tex.ZR1)], .09, (3, 1)[lv]), S, -.035, .004, -.002, .010, 'gris')
            if t == 1:
                x0, x1, z0, z1 = tex.ventanilla(a, b); q = rr((x0, z0), (x1, z1), .07 if d2 else 0, (4, 2, 1)[lv]); lamina(G, [S(u, v, .006) for u, v in q], '$cristal', X); lamina(P, [S(u, v, .004) for u, v in q], 'negro', X)
                if d2: marco(P, q, S, -.004, .020, -.002, .016, 'goma')
            if d1:                                                      # lamas de verdad en primer plano
                za, zb, n = (2.47, 3.47, 24) if t == 2 else (2.525, 3.20, 17); c = 'rejilla' if t == 2 else 'gris'; dz = (zb-za)/n
                for e, g in tex.columnas(a, b, t):
                    lamina(P, [S(u, v, .003) for u, v in ((e, za), (g, za), (g, zb), (e, zb))], 'negro', X)
                    for k in range(n): z = za+dz*k; lamina(P, [S(e, z, .024), S(g, z, .024), S(g, z+dz*.86, .005), S(e, z+dz*.86, .005)], c, (sd, 0, .8)); [lamina(P, [S(u, z, .024), S(u, z+dz*.86, .005), S(u, z, .004)], c, (0, w, 0)) for u, w in ((e, -sd), (g, sd))]
        P.prism([(-1.80, 1.36), (-1.30, 1.71), (1.30, 1.71), (1.80, 1.36), (1.62, ZB-.005), (1.24, ZH-.005), (-1.24, ZH-.005), (-1.62, ZB-.005)], 'x', sd*(W-.01), sd*(W+.035), 'azul', bv(.008))          # chapa saliente sobre el bogie central
        P.box((sd*(W-.16), -1.70, ZB-.01), (sd*(W-.13), 1.70, ZH+.06), 'bastidor', 0)          # fondo del hueco del bogie central
        for e in (1, -1): P.box((sd*(W-.12), min(e*1.64, e*8.30), ZB-.02), (sd*(W-.004), max(e*1.64, e*8.30), ZB+.012), 'bastidor', 0)
    P.box((-W+.02, -8.4, ZB+.0), (W-.02, 8.4, ZB+.05), 'negro', 0); P.box((-1.30, -9.55, ZB+.0), (1.30, 9.55, ZB+.04), 'negro', 0)
    # ---- capota: faldones azules, chapa clara encima y testeros en pendiente
    YB_, YT_ = 5.38, 5.06; A, B_, C_, D_ = (1.40, ZC-.13), (1.13, 3.95), (.80, 4.20), (0, 4.25)          # perfil: pie, quiebro, canto y cumbrera
    ye = lambda z: YB_-(YB_-YT_)*(z-A[1])/(C_[1]-A[1])
    for sd in (1, -1):
        X = (sd, 0, .6); p = lambda q, y: V((sd*q[0], y, q[1])); N_ = [-3.6, -1.75, 0, 1.75, 3.6] if d2 else []
        for (q0, q1, col) in ((A, B_, 'azul'), (B_, C_, None), (C_, D_, None)):
            ys0, ys1 = [-ye(q0[1])]+N_+[ye(q0[1])], [-ye(q1[1])]+N_+[ye(q1[1])]
            for a0, b0, a1, b1 in zip(ys0, ys0[1:], ys1, ys1[1:]):
                c = [p(q0, a0), p(q0, b0), p(q1, b1), p(q1, a1)]; lamina(P, c, 'azul', X) if col else chapa_zona(P, c, X if q0 is B_ else (0, 0, 1))
        P.box((sd*1.385, -YB_, ZC-.20), (sd*1.405, YB_, A[1]), 'azul', 0)
        if d2:
            for y in (-4.5, -3.3, -2.1, 2.1, 3.3, 4.5): P.box((sd*1.09, y-.04, 3.955), (sd*1.17, y+.04, 3.995), 'gris', .005)          # junta y cancamos
            for y in (-4.6, -2.75, 2.75, 4.6): P.cyl((sd*.86, y-.02, 4.185), (sd*.86, y+.02, 4.185), .045, 10, 'gris_osc')
            for y in (-3.55, 3.55): P.box((sd*.80, y-.03, 4.17), (sd*1.0, y+.03, 4.21), 'gris', 0)
    # tres trampillas inclinadas sobre el faldon del costado +X
    for y in (-1.03, 0, 1.03):
        n = V((.67, 0, .745)); q = [V((1.415, y-.49, 3.69)), V((1.415, y+.49, 3.69)), V((.84, y+.49, 4.205)), V((.84, y-.49, 4.205))]; c = sum(q, V())/4; P.loft([q, [a+n*.030 for a in q]], 'gris')
        chapa_zona(P, [c+(a-c)*.86+n*.036 for a in q], n)               # metida respecto al marco: sus esquinas no quedan tapadas
        if d2: P.viga((q[0]+q[1])/2+n*.036, (q[2]+q[3])/2+n*.036, .05, .016, n, 'gris', 0)
    for y in (-1.70, 1.70):                                             # juntas del tramo central de la capota
        for a, b in ((B_, C_), (C_, (-C_[0], C_[1])), ((-C_[0], C_[1]), (-B_[0], B_[1]))):
            m = V((a[0]+b[0], 0, 0 if a[1] != b[1] else 1)); m.z = 1. if a[1] == b[1] else .8; P.viga(V((a[0], y, a[1]+(.012 if a[1] == b[1] else .0))), V((b[0], y, b[1]+(.012 if a[1] == b[1] else .0))), .07, .03, m.normalized(), 'gris', 0)
    for e in (1, -1):                                                   # testeros de la capota, con su persiana
        c = [V((x, e*ye(z), z)) for x, z in ((-A[0], A[1]), (A[0], A[1]), B_, C_, D_, (-C_[0], C_[1]), (-B_[0], B_[1]))]; P.ab.add(P.npr); P.add(c if e < 0 else c[::-1], [tuple(range(7))], 'gris'); n = V((0, e*.86, .5))
        q = [V((x, e*ye(z), z))+n*.004 for x, z in ((-.70, 3.80), (.70, 3.80), (.62, 4.12), (-.62, 4.12))]; lamina(P, q, 'negro', n)
        for z in [3.82+.05*k for k in range(6)] if d2 else (): P.box((-.67, e*ye(z)-.012, z), (.67, e*(ye(z))+.012*e+.0, z+.022), 'gris_osc', 0)
        # ---- alta tension entre la capota y el pantografo
        for x in (-.62, .62): aisl(P, x, e*5.72, .20, .085, 3.77, 4); P.box((x-.07, e*5.72-.10, 3.955), (x+.07, e*5.72+.10, 4.03), 'rojo', bv(.01))
        P.box((-.62, e*5.72-.025, 3.97), (.62, e*5.72+.025, 4.02), 'rojo', 0)
        if d2: P.tube([(-.62, e*5.72, 4.03), (-.40, e*5.55, 4.10), (-.30, e*5.05, 4.26)], .015, 6, 'cable', bend=.05); P.lathe((.95, e*6.6, 3.68), (0, 0, 1), [(.12, 0), (.12, .10), (.16, .11), (.16, .14), (0, .18)], 14, 'gris_osc'); P.box((-1.15, e*7.9-.2, 3.66), (-.75, e*7.9+.2, 3.80), 'azul', .01)
        for x in (-1.22, 1.22) if d2 else (): P.box((x-.02, min(e*5.5, e*8.6), 3.70), (x+.02, max(e*5.5, e*8.6), 3.735), 'gris_osc', 0)
    # ---- bajos, entre bogies: cofre en el costado -X, depositos en el +X, soportes de las barras de traccion
    for M in (I4, ROT):
        P.M = M
        P.box((-1.46, 2.42, .26), (-.60, 3.74, ZB), 'cofre', .012); lamina(P, [(-1.462, a, b) for a, b in ((2.42, .27), (3.74, .27), (3.74, 1.27), (2.42, 1.27))], '#uv', (-1, 0, 0), UVR(tex.BAT))
        for y, z, r in ((2.80, .86, .25), (3.40, .86, .25)): P.cyl((.50, y, z), (1.38, y, z), r, 20, 'bastidor', bev=bv(.03)); P.box((.98, y-.04, z), (1.04, y+.04, ZB), 'bastidor', 0) if d2 else None
        P.box((.55, 2.45, 1.12), (1.42, 3.75, ZB), 'bastidor', bv(.01))
    P.M = I4
    for s in (1, -1):
        for y in (-3.70, -2.56, 2.56, 3.70):                            # donde se anclan las barras
            P.prism([(y-.22, ZB), (y+.22, ZB), (y+.10, .72), (y+.08, .48), (y-.08, .48), (y-.10, .72)], 'x', s*1.10, s*1.22, 'bastidor'); P.cyl((s*1.06, y, .56), (s*1.27, y, .56), .06, 12, 'hierro') if d2 else None
        if d1: P.tube([(s*1.36, -8.2, 1.27), (s*1.36, 0, 1.27), (s*1.36, 8.2, 1.27)], .016, 6, 'cable')
        P.box((s*1.15, -.62, 1.10), (s*1.50, .62, ZB+.02), 'bastidor', bv(.012)); P.prism([(-1.05, ZB), (1.05, ZB), (.62, 1.12), (-.62, 1.12)], 'x', s*1.30, s*1.48, 'bastidor')          # apoyo del bogie central
def bogie_c(P):
    """bogie central: el mismo, con un muelle y un amortiguador por lado y sin escalera"""
    r9.bogie(P, muelles=(.14,), escalera=False)
    for s in (1, -1):
        P.box((s*1.24, -.36, 1.20), (s*1.53, .36, 1.295), 'bastidor', 0)
        if P.lv < 2: P.cyl((s*1.40, -.20, .50), (s*1.40, -.20, .86), .055, 12, 'bastidor'); P.cyl((s*1.40, -.20, .86), (s*1.40, -.20, 1.20), .035, 10, 'acero')

# ================= MONTAJE =================
YP, DZP = -7.12, .07                                                    # pivote del pantografo y altura extra sobre el de la 269
ZP = r9.ZP+DZP
def pbase(P):                                                           # la base de la 269, llevada a su sitio
    M = P.M; P.M = M @ Matrix.Translation((0, YP-r9.YPB, DZP)); r9.pbase(P); P.M = M
def montar(lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, t=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = t; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(fn, n, M=I4): P = P3(lv); P.M = M; fn(P); return r9.objeto(P, n)
    root = vacio('Renfe_251', 2); cj = caja(lv); P = P3(lv); G = P3(lv)
    for M in (I4, ROT): P.M = G.M = M; cabina(P, G)
    P.M = G.M = I4; centro(P, G); det = r9.objeto(P, 'Detalles'); cr = r9.objeto(G, 'Cristales'); B0 = Matrix.Translation((0, 0, -RR))
    b1 = pieza(lambda P: r9.bogie(P, escalera=False), 'Bogie_1', B0); b2 = pieza(bogie_c, 'Bogie_2', B0); b3 = copia('Bogie_3', b1); e0 = pieza(r9.eje, 'Eje_1'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in range(2, 7)]
    for b, y in ((b1, -PIV), (b2, 0), (b3, PIV)): b.location = (0, y, RR)
    b3.rotation_euler = (0, 0, pi)
    for o in (cj, det, cr, b1, b2, b3): o.parent = root
    for e, b, y in zip(ejes, (b1, b1, b2, b2, b3, b3), (-1, 1, -1, 1, 1, -1)): e.parent = b; e.location = (0, y*EMP/2, 0)
    pan = []; base = [pieza(f, f'Panto_1_{n}') for f, n in ((pbase, 'base'), (r9.plow, 'brazo_inferior'), (r9.pup, 'brazo_superior'), (r9.phead, 'mesilla'))]
    for i in (1, 2):
        r = vacio(f'Pantografo_{i}'); r.parent = root; q = base if i == 1 else [copia(o.name.replace('_1_', '_2_'), o) for o in base]
        if i == 2: r.rotation_euler = (0, 0, pi)
        a, lo, up, hd = q; a.parent = lo.parent = r; up.parent = lo; hd.parent = up; lo.location = (0, YP, ZP); up.location = (0, r9.L1, 0); hd.location = (0, -r9.L2, 0); pan.append((lo, up, hd))
        for o, g in zip((lo, up, hd), r9.giros(math.radians(3 if i == 1 else 23))): o.rotation_euler = g          # el 1 plegado, el 2 en toma
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr); a = det.data.color_attributes['AO'].data
    for p in det.data.polygons:                                         # chapas grandes: un solo tono, sin sombras triangulares
        if len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    cj.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(cj.data.loops)*4, np.float32))          # la caja lleva la suciedad en la textura
    if lv == 0:
        sc.render.fps = 30
        for i, e in enumerate(ejes): r9.pista(e, 'Ruedas_avance', [(t, ((1 if i < 4 else -1)*2*pi*(t-1)/30, 0, 0)) for t in range(1, 32, 5)])
        for k in (0, 1):
            fr = [[], [], []]
            for t in range(1, 122, 6):
                u = (t-1)/120; u = u*u*(3-2*u); [L.append((t, g)) for L, g in zip(fr, r9.giros(math.radians(3+27*u)))]
            for o, L in zip(pan[k], fr): r9.pista(o, f'Pantografo_{k+1}_subir', L)
    col = bpy.data.collections.new(f'LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'LOD{lv}', sum(tri.values()), tri); return col
if __name__ == '__main__': r9.generar('Renfe_251', '251', SAL+'/', montar)
