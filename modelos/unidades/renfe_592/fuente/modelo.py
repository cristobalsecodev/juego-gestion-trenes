"""Automotor diesel Renfe 592-022: sus dos coches, Mc (motor con cabina) y R (remolque), cada uno en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy)
Metros, Z arriba, extremo 1 hacia -Y (la cabina en Mc), Z = 0 en la cabeza del carril. Izquierda del tren = +X."""
import bpy, os, sys, math, time, importlib.util, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = os.path.join(AQUI, 'salida'); sys.path.insert(0, AQUI)
import texturas as tex                                                  # se carga antes que la 440 para que sus funciones usen este atlas
sp_ = importlib.util.spec_from_file_location('r440', os.path.join(AQUI, '../../renfe_440/fuente/modelo.py')); r440 = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(r440)
from mathutils import Vector as V, Matrix
P3, Casco, lamina, marco, objeto, oclusion, rr, MAT, panel, pista, UVR = r440.P3, r440.Casco, r440.lamina, r440.marco, r440.objeto, r440.oclusion, r440.rr, r440.MAT, r440.panel, r440.pista, r440.UVR
sin, cos, pi = math.sin, math.cos, math.pi; ROT = Matrix.Rotation(pi, 4, 'Z'); I4 = Matrix()
assert r440.tex is tex

# ---- ficha de Renfe (1984)
W, ALTO, HMAX, EMP, RR, PISO, HUECO = 2.860/2, 3.800, 3.965, 2.30, .455, 1.207, .510
PIV = {'Mc': 16.750, 'R': 16.520}; VM_A, VM_H, HP = 1.400, .950, tex.HP                # marco de ventana y hoja de puerta (1,08 m de paso)
YB = {t: p/2 for t, p in PIV.items()}; L0 = YB['Mc']+3.200; FIN = {t: YB[t]+3.050 for t in PIV}          # punta del testero y testeros interiores
E1 = {'Mc': L0+.287, 'R': FIN['R']+HUECO/2}; E2 = {t: FIN[t]+HUECO/2 for t in PIV}; ZE = 1.05          # planos de enganche
r440.RR = {'R': RR}
# ---- medidas sobre el plano y las fotos de la ficha (ver README)
Z1, R1, RF = 3.35, .20, .05                                             # arranque del techo, radio de su esquina y redondeo de los bordes
ZQ, IA, IB = 1.47, .148, .24                                            # quiebro del testero e inclinacion por encima y por debajo
YR, ZN = -10.86, 3.57                                                   # el techo baja desde aqui hasta el testero, donde queda a 3,57
ZB, ZM, ZU = .70, 1.0, .57                                              # bajo de la caja: extremos, centro y puertas
ZV0, ZV1, ZD = 1.92, 2.87, 3.12; PU = tex.PUERTAS; XI, ZC = W-.085, 3.16          # ventanas, dintel, forro interior y cielo raso
CAB = lambda t: t == 'Mc'
def rotulo(P, k, c, der, up, n): r440.rotulo(P, k, V(c)-V(n).normalized()*(.002 if P.lv == 0 else 0), der, up, n)          # de cerca, a 2 mm de la chapa
YF = lambda z: -(L0-(IA*(z-ZQ) if z > ZQ else IB*(ZQ-z)))
R2 = ((W-R1)**2+(Z1-ALTO)**2-R1**2)/(2*(ALTO-Z1-R1)); A1 = math.atan2(Z1-ALTO+R2, W-R1)
baja = lambda z: z if z <= 3.25 else 3.25+(z-3.25)*(ZN-3.25)/(ALTO-3.25)          # altura del perfil en el testero
def contorno(lv):
    """medio perfil, de abajo al eje: (x, z, nx, nz, desarrollo desde el eje)"""
    na, nc = ((5, 9), (3, 5), (1, 3))[lv]; P = [(W, z, 1, 0) for z in (ZB, ZQ, Z1)]
    P += [(W-R1+R1*cos(a), Z1+R1*sin(a), cos(a), sin(a)) for a in [A1*k/na for k in range(1, na+1)]]+[(R2*cos(a), ALTO-R2+R2*sin(a), cos(a), sin(a)) for a in [A1+(pi/2-A1)*k/nc for k in range(1, nc+1)]]
    P[-1] = (0, ALTO, 0, 1); d = 0; Q = []
    for i in range(len(P)-1, -1, -1):
        if i < len(P)-1: d += math.hypot(P[i][0]-P[i+1][0], P[i][1]-P[i+1][1])
        Q.append((*P[i], d))
    return Q[::-1]
def ventanas(t):
    """(centro, ancho, z0, z1, clase): g grande, b con hoja abatible, n estrecha, f furgon, c cabina"""
    G = lambda y, k='g': (y, VM_A, ZV0, ZV1, k)
    if t == 'R': return [G(0)]+[G(e*y, k) for e in (1, -1) for y, k in ((2.05, 'g'), (5.98, 'b'), (7.93, 'g'), (9.88, 'g'))]
    return [(-10.36, .50, 2.30, 3.13, 'c'), (-9.207, .74, 1.95, 2.90, 'f'), (-7.377, .49, ZV0, ZV1, 'n'), G(-5.835), G(-1.863, 'b'), G(.151), G(2.155), G(6.10, 'b'), G(8.03), G(9.94)]
def hueco(v, lv): return rr((v[0]-v[1]/2, v[2]), (v[0]+v[1]/2, v[3]), .10 if lv < 2 else 0, (4, 2, 1)[lv])
puerta = lambda y: [(y-HP/2, ZU+.03), (y+HP/2, ZU+.03), (y+HP/2, ZD), (y-HP/2, ZD)]
PARA = ((.435, 2.29), (1.315, 3.125)); PCEN = ((-.215, 2.30), (.215, 3.10))          # parabrisas y ventana de la puerta frontal
def bajo(t):
    """borde inferior del costado, del extremo 1 al 2"""
    f, y = FIN[t], []
    y = [(-10.43, ZB), (-10.13, ZM)] if CAB(t) else [(-10.31, ZB), (-10.0, ZM)]
    for c in PU[t]: y += [(c-1.0, ZM), (c-.60, ZU), (c+.60, ZU), (c+1.0, ZM)]
    return y+([(10.14, ZM), (10.43, ZB)] if CAB(t) else [(10.0, ZM), (10.31, ZB)])

def caja(t, lv):
    C = Casco(); K = contorno(lv); nr = (3, 2, 1)[lv]; n = len(K); iz = 2; yc = tex.YC[t]; f = FIN[t]
    def anillo(q, e, ph):                                               # e: -1 extremo 1, +1 extremo 2; ph 0 = costado, 90 = testero
        x, z, nx, nz, _ = q; cab = e < 0 and CAB(t); h = nz if z > Z1 else 0; a = 1-cos(ph); zz = baja(z) if cab else z; y = YF(zz-h*RF) if cab else e*f
        return V((x-nx*RF*a, y-e*RF*(1-sin(ph)), zz-h*RF*a)), V((nx*cos(ph), e*sin(ph), nz*cos(ph)+((IA if zz >= ZQ else -IB)*sin(ph) if cab else 0)))
    A0 = [anillo(q, -1, 0)[0] for q in K]; f1 = f-RF; ya = YR if CAB(t) else -f+RF
    for s in (1, -1):
        esp = lambda p: V((s*p[0], p[1], p[2])); H = [hueco(v, lv) for v in ventanas(t)]+[puerta(c) for c in PU[t]] if lv < 2 else []; B = bajo(t)
        for tras in (0, 1):
            ext = ([(yc, Z1), (ya, Z1)]+[(A0[i].y, A0[i].z) for i in ((2, 1, 0) if CAB(t) else (2, 0))]+[p for p in B if p[0] < yc]+[(yc, ZM)]) if not tras else ([(yc, ZM)]+[p for p in B if p[0] > yc]+[(f1, ZB), (f1, Z1), (yc, Z1)])
            if not CAB(t) and not tras: ext.remove((ya, Z1))
            C.panel(ext, [h for h in H if (sum(p[0] for p in h)/len(h) > yc) == bool(tras)], lambda y, z: (s*W, y, z), (s, 0, 0), lambda y, z: tex.uv_lado(t, y, z, tras))
        # ---- techo, partido en el centro porque la textura es simetrica
        for a, b, i in zip(K[iz:], K[iz+1:], range(iz, n)):
            na, nb = (esp((a[2], 0, a[3])), esp((b[2], 0, b[3])))
            for y0, y1 in ((ya, 0), (0, f1)): C.cara([esp((a[0], y0, a[1])), esp((a[0], y1, a[1])), esp((b[0], y1, b[1])), esp((b[0], y0, b[1]))], [na, na, nb, nb], [tex.uv_techo(y0, a[4]), tex.uv_techo(y1, a[4]), tex.uv_techo(y1, b[4]), tex.uv_techo(y0, b[4])])
            if CAB(t):                                                  # el tramo que baja hacia el testero
                m = [V((q[2]*s, -q[3]*(q[1]-A.z)/(YR-A.y), q[3])).normalized() for q, A in ((a, A0[i]), (b, A0[i+1]))]
                C.cara([esp(A0[i]), esp((a[0], YR, a[1])), esp((b[0], YR, b[1])), esp(A0[i+1])], [m[0], m[0], m[1], m[1]], [tex.uv_techo(11.4, a[4]), tex.uv_techo(10.86, a[4]), tex.uv_techo(10.86, b[4]), tex.uv_techo(11.4, b[4])])
        # ---- bordes redondeados y testeros interiores
        for e in (-1, 1):
            cab = e < 0 and CAB(t)
            for i in range(n-1):
                for j in range(nr):
                    q = [anillo(K[i], e, pi/2*j/nr), anillo(K[i+1], e, pi/2*j/nr), anillo(K[i+1], e, pi/2*(j+1)/nr), anillo(K[i], e, pi/2*(j+1)/nr)]; P = [esp(p) for p, _ in q]
                    if cab: u = [tex.uv_frente(p.x, max(p.z, 3.28) if i >= iz else p.z) for p in P]
                    elif i >= iz: u = [tex.uv_techo(p.y, k[4]) for p, k in zip(P, (K[i], K[i+1], K[i+1], K[i]))]
                    else: u = [tex.uv_lado(t, p.y, p.z, e > 0) for p in P]
                    C.cara(P, [esp(m) for _, m in q], u)
            if not cab: pf = [anillo(q, e, pi/2)[0] for q in K]; C.panel([(0, ZB)]+[(p.x, p.z) for p in pf], [], lambda x, z: (s*x, e*f, z), (0, e, 0), lambda x, z: tex.sw('azul'))
    if CAB(t):                                                          # testero: dos planos que se juntan en el quiebro
        pf = [anillo(q, -1, pi/2)[0] for q in K]; d = [(p.x, p.z) for p in pf]; m = lambda x, z: (x, YF(z), z); xe = d[0][0]
        esp2 = lambda q: [(-x, z) for x, z in q[::-1]]; H = [rr(*PARA, .10, (5, 3)[lv]), esp2(rr(*PARA, .10, (5, 3)[lv])), rr(*PCEN, .11, (5, 3)[lv])] if lv < 2 else []
        C.panel(d[1:]+esp2(d[1:-1]), H, m, (0, -1, IA), tex.uv_frente)
        C.panel([(xe, ZQ), (-xe, ZQ), (-xe, ZB), (-.46, ZB), (-.46, 1.32), (.46, 1.32), (.46, ZB), (xe, ZB)], [], m, (0, -1, -IB), tex.uv_frente)
    me = bpy.data.meshes.new('Caja'); me.from_pydata([tuple(v) for v in C.v], [], C.f); u = me.uv_layers.new(name='UVMap')
    for i, q in enumerate(C.uv): u.data[i].uv = q
    for p in me.polygons: p.use_smooth = True
    me.materials.append(MAT['m']); me.normals_split_custom_set([tuple(q) for q in C.n]); o = bpy.data.objects.new('Caja', me); bpy.context.scene.collection.objects.link(o); return o

# ================= COSTADOS =================
def costados(P, G, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2
    for s in (1, -1):
        S = lambda y, z, o=0.: V((s*(W+o), y, z)); X = (s, 0, 0); der = (0, s, 0); up = (0, 0, 1)
        for v in ventanas(t):
            q = hueco(v, lv); a, b = v[0]-v[1]/2, v[0]+v[1]/2; z0, z1, k = v[2:]
            if not d2: lamina(P, [S(y, z, .004) for y, z in q], 'alu', X); lamina(P, [S(y, z, .008) for y, z in rr((a+.04, z0+.04), (b-.04, z1-.04), 0, 1)], 'vidrio', X); continue
            marco(P, q, S, -.004, .016, -.03, .006, 'goma'); marco(P, q, S, -.032, -.004, -.04, .009, 'alu') if k != 'f' else None; lamina(G, [S(y, z, -.020) for y, z in q], '$cristal', X)
            if k in 'bc': z = z1-.30 if k == 'b' else (z0+z1)/2; P.box(S(a+.02, z-.014, -.03), S(b-.02, z+.014, .004), 'alu', .003)
            if k == 'f' and d1: [P.cyl(S(a+.01, z0+.2375*i, -.045), S(b-.01, z0+.2375*i, -.045), .008, 6, 'alu') for i in (1, 2, 3)]
        for c in PU[t]:                                                 # puertas: escalera, dintel y vierteaguas
            e = 1 if c < 0 else -1; a, b = c-HP/2, c+HP/2; o = -e        # la hoja corre hacia el centro (e); el pulsador y el 2 quedan al otro lado (o)
            if d2:
                pel = [(W, .62), (1.17, .62), (1.17, .915), (.92, .915), (.92, PISO)]
                for (x0, zz0), (x1, zz1) in zip(pel, pel[1:]): lamina(P, [(s*x0, a, zz0), (s*x0, b, zz0), (s*x1, b, zz1), (s*x1, a, zz1)], 'escalon', (0, 0, 1) if zz0 == zz1 else X)
                for x, z in ((W-.03, .62), (1.145, .915), (.895, PISO)): P.box((s*(x-.025), a+.02, z-.012), (s*(x+.025), b-.02, z+.006), 'alu', 0)
                for y, k in ((a, 1), (b, -1)): lamina(P, [(s*W, y, .60), (s*W, y, ZD), (s*.92, y, ZD), (s*.92, y, .60)], 'interior', (0, k, 0)); P.tube([(s*1.30, y+k*.03, 1.35), (s*.98, y+k*.03, 2.05)], .014, 6, 'granate')
                lamina(P, [(s*W, a, ZD), (s*W, b, ZD), (s*.92, b, ZD), (s*.92, a, ZD)], 'interior', (0, 0, -1)); P.box(S(a-.06, ZD+.012, -.01), S(b+.06, ZD+.034, .028), 'amarillo', .005)
                P.box(S(c+e*(HP/2+.02)-.02, .74, -.02), S(c+e*(HP/2+.02)+.14*e+.02, .80, .03), 'azul', .004)          # guia de la hoja
            y = c+o*(HP/2+.33); rotulo(P, 'clase', S(y, 2.50, .004), der, up, X)
            P.box(S(y-.06, 1.93, -.01), S(y+.06, 2.07, .016), 'blanco', .005)
            if d2: P.lathe(S(y, 2.0, .014), X, [(.030, 0), (.030, .010), (0, .012)], 10, 'optroja'); P.box(S(y-.03, 2.15, -.01), S(y+.03, 2.18, .03), 'alu', .004)
            y = c+o*1.55; P.box(S(y-.40, 1.38, -.01), S(y+.40, 1.72, .010), 'alu', .003) if d2 else None; rotulo(P, 'dest', S(y, 1.55, .013), der, up, X)
            P.box(S(c-HP/2-.05, .50, -.30), S(c+HP/2+.05, ZU+.02, -.004), 'bastidor', .005)
        rotulo(P, 'simb_z', S(.151 if CAB(t) else 0, 1.43, .004), der, up, X)
        if d2:
            y = 0 if t == 'R' else .15; rotulo(P, 'dat_'+t, S(y-1.55, 1.10, .004), der, up, X); rotulo(P, 'rev', S(y+1.55, 1.10, .004), der, up, X); [rotulo(P, 'nump_'+t, S(k, 1.63, .004), der, up, X) for k in ((10.55,) if CAB(t) else (10.45, -10.45))]
        if CAB(t):
            rotulo(P, 'num_Mc', S(-10.36, 1.665, .004), der, up, X); rotulo(P, 'simb_a', S(-11.30, 1.905, .004), der, up, X); rotulo(P, 'renfe', S(-10.86, 1.905, .004), der, up, X)
            if d2: rotulo(P, 'rombo', S(-9.465, 1.095, .004), der, up, X); rotulo(P, 'carga', S(-9.02, 1.095, .004), der, up, X)
            # ---- espejo plegado, cierre y carril de la puerta del furgon
            q = rr((-11.15, 2.58), (-10.84, 2.95), .05 if d2 else 0, (3, 2, 1)[lv]); marco(P, q, S, -.004, .022, -.01, .012, 'goma')
            if d2: [P.tube([S(-11.18, z, .0), S(-11.18, z, .03), S(-10.98, z, .03)], .010, 6, 'amarillo') for z in (2.66, 2.87)]; P.cyl(S(-11.17, 2.60, .02), S(-11.17, 2.96, .02), .013, 6, 'alu')
            P.box(S(-8.63, 1.695, -.01), S(-8.36, 1.785, .035), 'blanco', .010 if d1 else 0); P.box(S(-8.38, 1.722, -.01), S(-7.17, 1.752, .028), 'blanco', .003); P.box(S(-8.36, 1.732, .02), S(-7.19, 1.742, .030), 'cofre', 0) if d1 else None; P.box(S(-8.31, 1.83, -.02), S(-7.96, 1.93, .045), 'cofre', .015)
            P.box(S(-11.27, 3.20, -.01), S(-11.20, 3.225, .025), 'piloto', .004) if d2 else None
            if s < 0 and d2:                                            # puerta de servicio de la cabina, solo en el lado derecho
                for a, b in (((-10.70, 1.215), (-10.688, 3.19)), ((-10.03, 1.215), (-10.018, 3.19)), ((-10.70, 1.215), (-10.018, 1.227)), ((-10.70, 3.18), (-10.018, 3.192))): lamina(P, [S(y, z, .002) for y, z in rr(a, b, 0, 1)], 'negro', X)
                P.box(S(-10.12, 1.97, -.01), S(-10.05, 2.02, .04), 'alu', .006); P.box(S(-10.55, 1.185, -.01), S(-10.18, 1.20, .08), 'alu', .003); P.box(S(-10.50, .80, -.03), S(-10.22, .92, .004), 'negro', .004)
                P.tube([S(-9.93, 1.30, -.01), S(-9.93, 1.30, .05), S(-9.93, 2.15, .05), S(-9.93, 2.15, -.01)], .013, 7, 'alu', bend=.04, seg=2)

def hoja(P, s, c):
    """hoja de la puerta de centro c en el costado s; cerrada va a ras de la chapa"""
    S = lambda y, z, o=0.: V((s*(W-.006+o), y, z)); X = (s, 0, 0); a, b = c-HP/2+.012, c+HP/2-.012; z0, z1 = ZU+.035, ZD-.012; t = 'Mc' if c in PU['Mc'] else 'R'; lv = P.lv
    q = rr((c-.40, 1.93), (c+.40, 2.87), .09, (4, 2, 1)[lv]); ext = [(a, z0), (b, z0), (b, z1), (a, z1)]; tras = c > tex.YC[t]
    panel(P, ext, [q], S, None, X, lambda y, z: tex.uv_lado(t, y, z, tras)); panel(P, ext, [q], lambda y, z: S(y, z, -.036), 'interior', (-s, 0, 0))
    for p0, p1, o in (((a, z0), (a, z1), (0, -1, 0)), ((b, z0), (b, z1), (0, 1, 0)), ((a, z1), (b, z1), (0, 0, 1)), ((a, z0), (b, z0), (0, 0, -1))): lamina(P, [S(*p0), S(*p1), S(*p1, -.036), S(*p0, -.036)], 'goma', o)
    marco(P, q, S, -.026, .016, -.040, .007, 'goma'); lamina(P, [S(y, z, -.014) for y, z in q], '$cristal', X)
    y = c+(.38 if c > 0 else -.38); P.box(S(y-.085, 1.42, -.004), S(y+.085, 1.62, .004), 'azul', .002); P.box(S(y-.045, 1.45, 0), S(y+.045, 1.59, .007), 'negro', 0); P.box(S(y-.03, 1.47, .004), S(y+.03, 1.57, .012), 'blanco', 0)

# ================= CLIMATIZADORES (las "jorobas" del Camello), CHIMENEA Y TECHO =================
def techos(P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; zt = 3.935; xt = 1.20; z0, zr = 3.30, 3.47; xb = W-.004          # el costado sube a plomo hasta zr y desde ahi se tumba
    G = (((-5.41, -2.62), (-4.73, -3.295)), ((2.59, 5.39), (3.98, 4.70))) if CAB(t) else (((-5.28, -2.52), (-4.617, -3.21)), ((2.52, 5.28), (3.21, 4.617)))
    for (a, b), (g0, g1) in G:
        i = .185; tras = a > tex.YC[t]
        for s in (1, -1):
            H = lambda y, z, o=0.: V((s*(xb-(z-zr)*(xb-xt)/(zt-zr)+o), y, z+o*.3)); X = V((s, 0, (xb-xt)/(zt-zr))).normalized(); u = lambda y, z: tex.uv_lado(t, y+(3 if tras else -3), 2.92+(z-zr)*.30, tras)          # tres metros mas alla, donde no hay puerta
            q = [(a, zr), (b, zr), (b-i, zt), (a+i, zt)]; lamina(P, [H(*p) for p in q], '#uv', X, [u(*p) for p in q])
            lamina(P, [(s*(W+.006), a-.05, z0), (s*(W+.006), b+.05, z0), (s*xb, b, zr), (s*xb, a, zr)], '#uv', (s, 0, 0), [u(*p) for p in ((a, z0), (b, z0), (b, zr), (a, zr))])
            q = rr((g0, 3.505), (g1, 3.875), .05 if d2 else 0, (3, 2, 1)[lv]); lamina(P, [H(y, z, .003) for y, z in q], '#uv', X, [tex.uv_rect(tex.LAM, (y-g0)/(g1-g0)*(1 if g1-g0 > 1 else .5), (z-3.505)/.37) for y, z in q])
            if d2: marco(P, q, H, -.004, .018, 0, .010, 'alu')
            if d1:                                                      # lamas en relieve
                for k in range(7): z = 3.535+.051*k; P.viga(H(g0+.02, z, .006), H(g1-.02, z, .006), .020, .008, X+V((0, 0, .6)), 'cofre', 0)
            if d2: [P.tube([H(b-.52 if a < 0 else a+.24, z, -.005), H(b-.52 if a < 0 else a+.24, z, .05), H(b-.26 if a < 0 else a+.50, z, .05), H(b-.26 if a < 0 else a+.50, z, -.005)], .011, 6, 'amarillo') for z in (3.55, 3.83)]
        for y, yt, e in ((a, a+i, -1), (b, b-i, 1)): lamina(P, [(-W-.006, y+e*.05, z0), (W+.006, y+e*.05, z0), (xb, y, zr), (xt, yt, zt), (-xt, yt, zt), (-xb, y, zr)], 'azul', (0, e, .3))
        lamina(P, [(-xt, a+i, zt), (xt, a+i, zt), (xt, b-i, zt), (-xt, b-i, zt)], 'techo', (0, 0, 1)); c = (g0+g1)/2 if g1-g0 > 1 else (a+b)/2; P.box((-.88, c-.75, zt-.01), (.88, c+.75, zt+.018), 'gris', .006)
        for x in (-.42, .42): P.lathe((x, c, zt+.016), (0, 0, 1), [(.33, 0), (.33, .012), (.29, .014), (.29, .004), (.07, .004), (.06, .012), (0, .012)] if d2 else [(.33, 0), (.30, .012), (0, .008)], 20, 'cofre')
    ztecho = lambda x: ALTO-R2+math.sqrt(R2*R2-x*x)
    y = -1.715 if CAB(t) else 1.05; P.lathe((0, y, ALTO-.03), (0, 0, 1), [(.27, 0), (.20, .10), (.20, .115), (.34, .125), (.34, .15), (.16, .19), (0, .194)], 20, 'gris')
    if d2:
        for y in ([-9.6, -7.2, .6, 7.2, 10.2] if CAB(t) else [-9.6, -7.2, -1.2, 7.2, 9.6]): z = ztecho(.62); [P.box((x-.15, y-.22, z-.05), (x+.15, y+.22, z+.045), 'techo', .03) for x in (-.62, .62)]
        for s in (1, -1): P.tube([(s*1.14, YR+.3 if CAB(t) else -FIN[t]+.1, ztecho(1.14)+.004), (s*1.14, FIN[t]-.1, ztecho(1.14)+.004)], .012, 5, 'azul') if d1 else None

# ================= CABINA =================
def cabina(P, G):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; F = lambda x, z, o=0.: V((x, YF(z)-o, z)); N = V((0, -1, IA)).normalized(); M_ = V((0, -1, -IB)).normalized()
    for s in (1, -1):
        FS = lambda x, z, o=0.: F(s*x, z, o); q = rr(*PARA, .10 if d2 else 0, (5, 3, 1)[lv])
        if d2: marco(P, q, FS, -.010, .032, -.05, .012, 'blanco'); marco(P, q, FS, -.030, -.008, -.05, .006, 'goma'); lamina(G, [FS(a, b, -.018) for a, b in q], '$cristal', N)
        else: lamina(P, [FS(a, b, .005) for a, b in rr((.40, 2.255), (1.35, 3.16), 0, 1)], 'blanco', N); lamina(P, [FS(a, b, .010) for a, b in q], 'vidrio', N)
        if d2:                                                          # limpiaparabrisas colgados de las luces altas
            a = FS(.98, 3.235, .05); b = FS(1.06, 2.90, .045); P.cyl(FS(.98, 3.235, -.01), FS(.98, 3.235, .055), .020, 8, 'negro'); P.tube([a, b], .008, 5, 'negro'); P.tube([FS(1.02, 3.05, .030), FS(1.16, 2.56, .030)], .010, 5, 'goma'); P.tube([b, FS(1.09, 2.80, .034)], .007, 5, 'negro')
        # ---- luces: dobles rojas arriba, pilotos y faro blanco abajo
        P.box(FS(1.205, 3.315, -.03), FS(.895, 3.485, .055), 'blanco', .030); [P.box(FS(x-.052, 3.350, .04), FS(x+.052, 3.450, .066), 'optroja', .004) for x in (.985, 1.115)]
        if d2: P.box(FS(1.345, 3.325, -.02), FS(1.265, 3.375, .035), 'piloto', .010); P.box(FS(1.16, 1.815, -.02), FS(1.09, 1.865, .03), 'cofre', .004); P.cyl(FS(1.115, 1.862, .012), FS(1.115, 1.925, .012), .028, 9, 'piloto')
        P.box(FS(1.275, 1.525, -.03), FS(.985, 1.745, .045), 'alu', .030); P.box(FS(1.250, 1.550, .03), FS(1.010, 1.720, .054), 'optica', .015); q = rr((1.012, 1.552), (1.248, 1.718), .02, 2); lamina(P, [FS(a, b, .056) for a, b in q], '#uv', N, [tex.uv_rect(tex.FAR, (a-1.012)/.236, (b-1.552)/.166) for a, b in q])
        # ---- topes de goma y mangas
        P.box(V((s*.62, YF(1.05)-.12, .80)) if s > 0 else V((-1.10, YF(1.05)-.12, .80)), V((s*1.10, YF(1.05)+.10, 1.28)) if s > 0 else V((-.62, YF(1.05)+.10, 1.28)), 'negro', .03)
        if d2:
            P.box(V((s*.86-.30, YF(1.3)-.06, 1.285)), V((s*.86+.30, YF(1.3)+.06, 1.31)), 'azul', .004)
            P.tube([FS(.53, 1.40, -.02), FS(.53, 1.40, .07), FS(.56, 1.20, .10), FS(.50, .86, .12), FS(.36, .74, .14), FS(.24, .84, .16), FS(.22, .98, .14)], .022, 8, 'goma', bend=.10, seg=4); P.lathe(FS(.53, 1.40, .0), M_, [(.045, 0), (.045, .03), (.03, .035), (0, .035)], 10, 'acero')
    P.box(F(.695, 1.525, -.03), F(.970, 1.745, .045), 'alu', .030); P.box(F(.720, 1.550, .03), F(.945, 1.720, .058), 'optroja', .015)          # piloto rojo de cola, solo a la derecha de quien mira
    # ---- faro redondo
    P.lathe(F(0, 3.455, -.05), (0, -1, .10), [(.205, 0), (.205, .13), (.195, .15), (.170, .155), (.160, .135)], 32, 'blanco', False); P.lathe(F(0, 3.455, .080), (0, -1, .10), [(.165, 0), (.12, .018), (.05, .028), (0, .030)], 28, '$faro'); q = [(.135*cos(k*pi/10), 3.455+.135*sin(k*pi/10)) for k in range(20)]; lamina(P, [F(a, b, .098) for a, b in q], '#uv', N, [tex.uv_rect(tex.FAR, .5+a/.27, .5+(b-3.455)/.27) for a, b in q])
    # ---- puerta frontal: junta blanca y goma, ventana, placa, pasamanos y peldano
    q = rr((-.325, 1.525), (.325, 3.225), .10 if d2 else 0, (5, 3, 1)[lv])
    if d2:
        marco(P, q, F, -.014, .008, 0, .010, 'blanco'); marco(P, q, F, .008, .024, 0, .007, 'goma'); q = rr(*PCEN, .11, (5, 3)[lv]); marco(P, q, F, -.022, .022, -.05, .010, 'goma'); lamina(G, [F(a, b, -.014) for a, b in q], '$cristal', N)
        P.tube([F(-.375, 2.42, -.01), F(-.375, 2.42, .06), F(-.375, 2.92, .06), F(-.375, 2.92, -.01)], .015, 8, 'blanco', bend=.04, seg=2); P.box(F(-.30, 1.93, -.01), F(-.24, 2.05, .02), 'alu', .005); P.box(F(-.29, 1.98, .015), F(-.17, 2.00, .04), 'alu', .004)
    else:
        for a, b in (((-.335, 1.53), (-.32, 3.22)), ((.32, 1.53), (.335, 3.22)), ((-.335, 3.21), (.335, 3.225))): lamina(P, [F(x, z, .004) for x, z in rr(a, b, 0, 1)], 'blanco', N)
        lamina(P, [F(a, b, .008) for a, b in rr(*PCEN, 0, 1)], 'vidrio', N)
    P.box(F(-.11, 1.985, -.01), F(.11, 2.115, .012), 'blanco', .004); rotulo(P, 'macosa', F(0, 2.05, .016), (1, 0, 0), (0, IA, 1), N) if d2 else None; rotulo(P, 'num_f', F(-.80, 2.03, .004), (1, 0, 0), (0, IA, 1), N)
    P.box((-.50, YF(1.47)-.16, 1.44), (.50, YF(1.47)+.02, 1.475), 'negro', .006); P.box(F(-.035, 3.225, -.01), F(.035, 3.265, .03), 'piloto', .006) if d2 else None
    if d2:                                                              # caja de mando multiple a la izquierda de la puerta
        P.box(F(-.63, 1.60, -.02), F(-.47, 1.90, .06), 'amarillo', .012); P.box(F(-.60, 1.90, -.01), F(-.50, 1.98, .05), 'piloto', .010); P.lathe(F(-.55, 1.72, .055), N, [(.055, 0), (.055, .05), (.045, .06), (0, .06)], 12, 'cofre'); P.box(F(-.58, 1.50, -.01), F(-.52, 1.60, .04), 'cofre', .005)
    # ---- hueco del enganche y cabeza Scharfenberg
    y0 = YF(1.0); yh = y0+.80
    for s in (1, -1): lamina(P, [F(s*.46, ZB), F(s*.46, 1.32), (s*.46, yh, 1.32), (s*.46, yh, ZB)], 'negro', (-s, 0, 0))
    lamina(P, [F(-.46, 1.32), F(.46, 1.32), (.46, yh, 1.32), (-.46, yh, 1.32)], 'negro', (0, 0, -1)); lamina(P, [(-.46, yh, .5), (.46, yh, .5), (.46, yh, 1.32), (-.46, yh, 1.32)], 'negro', N)
    y = -E1['Mc']; P.cyl((0, y+.12, ZE), (0, y+1.1, ZE), .075, 12, 'hierro'); P.box((.0, y, ZE-.16), (.23, y+.10, ZE+.12), 'cebado', .012); P.box((-.23, y+.03, ZE-.16), (.01, y+.10, ZE+.12), 'cebado', .012); P.box((-.17, y+.08, ZE-.13), (.17, y+.30, ZE+.11), 'hierro', .03)
    P.lathe((-.10, y+.03, ZE-.02), (0, -1, 0), [(.085, 0), (.085, .012), (.035, .029), (0, .029)], 18, 'acero', True); P.lathe((.10, y+.001, ZE-.02), (0, -1, 0), [(.088, 0), (.088, .002), (0, .002)], 18, 'negro'); P.box((-.20, y-.0, ZE+.135), (.20, y+.05, ZE+.16), 'acero', .004) if d2 else None
    P.box((-.30, y+.03, ZE+.13), (.30, y+.26, ZE+.215), 'negro', .02)
    if d2: P.tube([(.10, y+.14, ZE-.16), (.20, y+.12, ZE-.30), (.30, y+.06, ZE-.40)], .016, 6, 'rojo')
    # ---- faldon negro y quitapiedras, metidos bajo la caja
    P.prism([(-11.05, .62), (-11.10, .24), (-11.06, .22), (-11.0, .62)], 'x', -1.22, 1.22, 'negro', .004 if d1 else 0)
    for s in (1, -1): P.viga((s*1.05, -11.03, .60), (s*1.05, -10.55, .95), .09, .04, (1, 0, 0), 'bastidor'); P.box((s*1.24-.02, -11.05, .30), (s*1.24+.02, -10.40, .72), 'bastidor', .004); P.box((s*.83-.05, -10.62, .10), (s*.83+.05, -10.57, .60), 'bastidor', .004)
    if d2: P.box((-.20, -10.75, .20), (.20, -10.35, .36), 'cofre', .02); P.box((-.03, -10.6, .34), (.03, -10.5, 1.0), 'bastidor', .004)
    # ---- interior
    if d2:
        yi = YF(2.0)+.10; Q = lambda x, y, z: V((x, y, z))
        P.box((-1.30, yi+.12, PISO+.65), (-.40, yi+.95, PISO+.74), 'cabezal', .010); P.box((-1.30, yi+.05, PISO), (-.40, yi+.16, 2.24), 'mesa', .010); P.prism([(yi+.14, PISO+.74), (yi+.52, PISO+.74), (yi+.30, 2.24), (yi+.14, 2.24)], 'x', -1.30, -.40, 'mesa')
        lamina(P, [Q(-.44, yi+.505, PISO+.765), Q(-1.26, yi+.505, PISO+.765), Q(-1.26, yi+.305, 2.225), Q(-.44, yi+.305, 2.225)], '#uv', (0, .9, .4), [tex.uv_rect(tex.PAN, *k) for k in ((0, 0), (1, 0), (1, 1), (0, 1))]); P.box((-.70, yi+.12, 2.24), (-.42, yi+.36, 2.36), 'mesa', .012); [P.box((x-.04, yi+.86, PISO), (x+.04, yi+.94, PISO+.65), 'mesa', 0) for x in (-1.24, -.46)]
        P.box((.42, yi+.05, PISO), (1.30, yi+.42, 2.10), 'mesa', .02)
        for x in (-.84, .84): P.box((x-.24, -10.35, 1.62), (x+.24, -9.90, 1.73), 'negro', .04); P.box((x-.24, -9.98, 1.70), (x+.24, -9.86, 2.38), 'negro', .05); P.cyl((x, -10.12, PISO), (x, -10.12, 1.64), .05, 8, 'cofre')
        for y in (-9.80, -9.76): lamina(P, [(-XI, y, PISO), (XI, y, PISO), (XI, y, ZC), (-XI, y, ZC)], 'interior', (0, -1 if y < -9.78 else 1, 0))

# ================= INTERIOR DE VIAJEROS =================
def interior(P, t):
    lv = P.lv; d1 = lv == 0; y0 = YF(2.0)+.08 if CAB(t) else -FIN[t]+.03; y1 = FIN[t]-.03; h = PISO; pared = 'interior'
    if CAB(t): y0 = -11.20
    for s in (1, -1):
        ext = [(y0, h)]
        for c in PU[t]: ext += [(c-HP/2, h), (c-HP/2, ZD), (c+HP/2, ZD), (c+HP/2, h)]
        panel(P, ext+[(y1, h), (y1, ZC), (y0, ZC)], [hueco(v, lv) for v in ventanas(t)], lambda y, z: V((s*XI, y, z)), pared, (-s, 0, 0))
        for a, b in salones(t):                                         # bandeja de equipajes y panel granate entre ventanas
            P.box((s*(XI-.30), a, 2.955), (s*(XI-.005), b, 2.985), 'granate', 0) if d1 else None
            if d1:
                vs = sorted(v for v in ventanas(t) if a < v[0] < b)
                for v, w in zip(vs, vs[1:]): p, q = v[0]+v[1]/2+.05, w[0]-w[1]/2-.05; lamina(P, [(s*(XI-.004), y, z) for y, z in ((p, ZV0-.02), (q, ZV0-.02), (q, 2.95), (p, 2.95))], 'granate', (-s, 0, 0))
    for y in (y0, y1):
        if not (y < 0 and CAB(t)): lamina(P, [(-XI, y, h), (XI, y, h), (XI, y, ZC), (-XI, y, ZC)], pared, (0, 1 if y < 0 else -1, 0)); lamina(P, [(-.36, y+(.01 if y < 0 else -.01), h), (.36, y+(.01 if y < 0 else -.01), h), (.36, y+(.01 if y < 0 else -.01), 3.0), (-.36, y+(.01 if y < 0 else -.01), 3.0)], 'granate', (0, 1 if y < 0 else -1, 0))
    lamina(P, [(-XI, y0, ZC), (XI, y0, ZC), (XI, y1, ZC), (-XI, y1, ZC)], pared, (0, 0, -1)); xs = [y0]+[k for c in PU[t] for k in (c-HP/2, c+HP/2)]+[y1]
    for i, (a, b) in enumerate(zip(xs, xs[1:])): x = .92 if i % 2 else XI; lamina(P, [(-x, a, h), (x, a, h), (x, b, h), (-x, b, h)], 'suelo', (0, 0, 1))
    for c in PU[t]:
        for y in (c-HP/2-.05, c+HP/2+.05):                              # mamparas de la plataforma
            for s in (1, -1): a, b = sorted((s*.36, s*XI)); P.box((a, y-.015, h), (b, y+.015, ZC), 'granate', 0); o = -1 if y < c else 1; lamina(P, [(k, y+o*.017, z) for k, z in ((a, h), (b, h), (b, ZC), (a, ZC))], pared, (0, o, 0))
            P.box((-.36, y-.012, 2.95), (.36, y+.012, ZC), 'granate', 0)
    for a, b in salones(t):
        if d1: [P.box((x-.07, a, ZC-.012), (x+.07, b, ZC-.002), 'blanco', 0) for x in (-.42, .42)]
        n = min(7, int((b-a)/.83)); m = (b-a-n*.83)/2          # las filas que dan las plazas de la ficha
        for k in range(n):
            y = a+m+.83*(k+.5); e = 1 if k < n/2 else -1                # media sala mira a cada lado
            for s in (1, -1):
                u, v = sorted((s*.34, s*1.30)); f = lambda q: tuple(sorted((y+e*q[0], y+e*q[1])))
                p, q = f((-.30, -.16)); P.box((u, p, h+.42), (v, q, h+1.10), 'asiento', .035); p, q = f((-.20, .27)); P.box((u, p, h+.30), (v, q, h+.45), 'asiento', .03)
                if d1:
                    for x in ((.34+1.30)/2-.25, (.34+1.30)/2+.25): p, q = f((-.315, -.15)); P.box((s*x-.13, p, h+.86), (s*x+.13, q, h+1.105), 'cabezal', 0)
                    p, q = f((-.16, .24))
                    for x in (.33, .82): P.box((s*x-.025, p, h+.58), (s*x+.025, q, h+.62), 'brazo', 0)
                    p, q = f((-.10, .18)); P.box((s*.33-.02, p, h), (s*.33+.02, q, h+.58), 'cabezal', 0)
def salones(t):
    """tramos con asientos: 18 filas en el Mc (72 plazas) y 21 en el R (84)"""
    p = [(PU[t][0]+HP/2+.08, PU[t][1]-HP/2-.08), (PU[t][1]+HP/2+.08, FIN[t]-.06)]; return p+([(-8.02, PU[t][0]-HP/2-.08)] if CAB(t) else [(-FIN[t]+.06, PU[t][0]-HP/2-.08)])

# ================= BAJOS =================
def bajos(P, t):
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bastidor'; c1, c2 = PU[t]; f = FIN[t]; a0 = -11.30 if CAB(t) else -f+.02
    lamina(P, [(-W+.01, a0, ZM), (W-.01, a0, ZM), (W-.01, f-.02, ZM), (-W+.01, f-.02, ZM)], 'negro', (0, 0, -1))
    for a, b in ((a0, -10.4), (10.4, f-.02)): lamina(P, [(-W+.01, a, ZB+.02), (W-.01, a, ZB+.02), (W-.01, b, ZB+.02), (-W+.01, b, ZB+.02)], 'negro', (0, 0, -1)); lamina(P, [(-W+.01, b if a < 0 else a, ZB+.02), (W-.01, b if a < 0 else a, ZB+.02), (W-.01, b if a < 0 else a, ZM), (-W+.01, b if a < 0 else a, ZM)], 'negro', (0, 1 if a < 0 else -1, 0))
    for c in (c1, c2):
        for e in (1, -1): lamina(P, [(-W+.01, c+e*.58, ZU+.01), (W-.01, c+e*.58, ZU+.01), (W-.01, c+e*.95, ZM), (-W+.01, c+e*.95, ZM)], 'negro', (0, e, -.8))
        lamina(P, [(-W+.01, c-.58, ZU+.01), (W-.01, c-.58, ZU+.01), (W-.01, c+.58, ZU+.01), (-W+.01, c+.58, ZU+.01)], 'negro', (0, 0, -1))
        if d2: [P.box((s*1.20, y-.03, .34), (s*1.26, y+.03, .60), B, .003) for s in (1, -1) for y in (c-.35, c+.35)]; [P.box((s*1.14, c-.42, .32), (s*1.36, c+.42, .35), B, .004) for s in (1, -1)]
    for s in (1, -1): P.box((s*.88, c1+1, .80), (s*1.0, c2-1, 1.0), B, .01)
    def armario(a, b, z, c='cofre', x=1.30, uv=None):
        P.box((-x, a, z), (x, b, ZM), c, .025)
        for s in (1, -1):
            if uv: lamina(P, [(s*(x+.004), y, z_) for y, z_ in ((a+.04, z+.05), (b-.04, z+.05), (b-.04, .96), (a+.04, .96))], '#uv', (s, 0, 0), UVR(uv))
            elif d2: P.box((s*(x-.01), a+.05, z+.06), (s*(x+.012), b-.05, .94), c, .006); P.box((s*(x+.01), (a+b)/2-.05, .86), (s*(x+.026), (a+b)/2+.05, .89), 'acero', .003)
    def deposito(y, x, r, L, z=None, c=B): z = z or .97-r; P.cyl((x, y-L/2, z), (x, y+L/2, z), r, 18, c, bev=.03 if d1 else 0); [P.box((x-.02, y+k*L*.3-.03, z), (x+.02, y+k*L*.3+.03, 1.0), B, 0) for k in ((1, -1) if d2 else ())]
    def motor(y, e):
        """motor tumbado con su carter, el escape y la transmision hacia el bogie (e)"""
        P.prism([(y-.85, .42), (y-.70, .34), (y+.70, .34), (y+.85, .46), (y+.85, .86), (y-.85, .86)], 'x', -1.18, .62, 'cofre', .03 if d1 else 0); P.cyl((-1.24, y-.6, .62), (-1.24, y+.6, .62), .13, 14, 'hierro', bev=.02 if d1 else 0)
        P.lathe((-.25, y+e*.80, .60), (0, e, 0), [(.30, 0), (.30, .12), (.24, .20), (.24, .55), (.15, .62), (0, .62)], 18, B, True); P.cyl((-.25, y+e*1.4, .58), (-.12, y+e*2.3, .50), .06, 10, 'hierro'); P.cyl((.95, y-.55, .70), (.95, y+.45, .70), .17, 16, 'oxido', bev=.03 if d1 else 0)
        if d2:
            for k in range(6): P.box((-1.21, y-.60+.21*k, .70), (-.80, y-.46+.21*k, .90), 'hierro', .012)
            P.tube([(.95, y-.55, .70), (.95, y-.75, .72), (.80, y-.80, .95)], .05, 8, 'oxido', bend=.10); P.tube([(-1.0, y+.75, .80), (-1.22, y+.9, .74), (-1.22, y+1.4*e, .80)], .03, 7, 'goma', bend=.08); P.lathe((1.22, y+.65, .62), (0, 1, 0), [(.12, 0), (.12, .30), (0, .30)], 14, 'azul', True)
    if t == 'Mc':
        armario(-6.17, -4.95, .32, B, 1.26, tex.REJ); motor(-1.95, -1); armario(-.77, .20, .36); armario(.42, 2.85, .36, B, 1.24, tex.LAM); motor(6.10-.45, 1); deposito(-.95, 1.10, .13, .5)
        if d2:
            for s in (1, -1): [P.box((s*1.18, y, .92), (s*1.33, y+.17, 1.0), 'cofre', .006) for y in (-1.35, -1.05, -.55, .0, .45)]; P.viga((s*1.25, .40, .97), (s*1.25, .75, .38), .07, .03, (s, 0, 0), B); P.viga((s*1.25, 2.90, .97), (s*1.25, 2.55, .38), .07, .03, (s, 0, 0), B)
    else:
        for x in (-.95, .95): deposito(-5.45, x, .22, 1.2); deposito(5.45, x, .22, 1.2)
        [P.cyl((-1.22, y, .80), (1.22, y, .80), .155, 16, B, bev=.02 if d1 else 0) for y in (-2.60, -2.22)]; armario(-1.90, -.92, .33); motor(.85, 1); armario(2.05, 2.90, .36, B, 1.24, tex.LAM)
    if d2:
        for s in (1, -1): P.tube([(s*.74, -YB[t]+1.9, .93), (s*.74, YB[t]-1.9, .93)], .022, 6, 'cable'); P.tube([(s*.66, -YB[t]+1.9, .91), (s*.66, YB[t]-1.9, .91)], .016, 6, 'oxido')
    for y in (-YB[t], YB[t]): P.box((-1.30, y-.34, .955), (1.30, y+.34, 1.0), B, 0)
    # ---- fuelle, barra de enganche y mangas de los extremos interiores
    for e in ((1,) if CAB(t) else (1, -1)):
        y = lambda d: e*(f+d); m = 4 if d2 else 0; R = []; n = (4, 2, 1)[lv]
        for k in range(2*m+1): d = HUECO/2*k/max(1, 2*m); g = -.045 if k % 2 else 0; R.append([V((x, y(d), z)) for x, z in rr((-.66-g*0+(-g), 1.12), (.66+g, 3.40+g), .10, n)])
        if m == 0: R = [[V((x, y(d), z)) for x, z in rr((-.66, 1.12), (.66, 3.40), .001, 1)] for d in (0, HUECO/2-.004)]
        R[-1] = [V((p.x, y(HUECO/2-.004), p.z)) for p in R[-1]]; P.loft(R, 'goma')
        P.cyl((0, y(-.7), ZE-.10), (0, y(HUECO/2), ZE-.10), .075, 12, 'hierro'); P.box((-.17, min(y(.14), y(HUECO/2-.01)), ZE-.24), (.17, max(y(.14), y(HUECO/2-.01)), ZE+.03), 'hierro', .01)
        if d2:
            for x in (-.86, .86, -.98): P.tube([(x, y(0), 1.05), (x, y(.12), 1.0), (x*.98, y(.20), .74), (x*.95, y(HUECO/2-.03), .66)], .026, 7, 'goma', bend=.08)
            P.box((-1.10, min(y(0), y(.10)), 1.10), (-.90, max(y(0), y(.10)), 1.30), 'cofre', .01); P.box((.78, min(y(0), y(.10)), 1.10), (.98, max(y(0), y(.10)), 1.30), 'cofre', .01)

# ================= BOGIE (origen en el pivote, a la altura de los ejes; exterior hacia -Y) =================
def bogie(P):
    """bastidor en ala de gaviota: alto sobre los ejes y bajo en el centro, donde apoya el balon neumatico"""
    lv = P.lv; d1, d2 = lv == 0, lv < 2; B = 'bogie'; h = EMP/2; r = RR; bv = lambda q: q if d1 else 0
    for s in (1, -1):
        X = (s, 0, 0); alto = [(-h-.66, .70), (-h-.66, .885), (-h+.36, .885), (-.52, .615), (.52, .615), (h-.36, .885), (h+.66, .885), (h+.66, .70), (h-.40, .70), (.62, .37), (-.62, .37), (-h+.40, .70)]
        P.prism(alto, 'x', s*1.00, s*1.20, B, bv(.010)); P.box((s*.90, -.52, .59), (s*1.24, .52, .63), B, bv(.006))
        if d2:
            for y in (-h-.655, h+.655): P.box((s*.98, y-.02, .55), (s*1.22, y+.02, .885), B, .004)          # testera del larguero
            P.box((s*1.195, -.50, .385), (s*1.207, .50, .60), B, .004); [P.box((s*1.19, y-.012, .36), (s*1.29, y+.012, .62), B, .003) for y in (-.60, .60)]
        # balon neumatico, amortiguador vertical y distribuidor
        P.lathe((s*1.02, -.02, .63), (0, 0, 1), [(.17, 0), (.235, .03), (.245, .075), (.215, .115), (.245, .155), (.235, .20), (.18, .235)] if d2 else [(.23, 0), (.23, .235)], 22, 'goma'); P.box((s*.80, -.30, .865), (s*1.30, .26, .96), B, .012); P.lathe((s*1.02, -.02, .955), (0, 0, 1), [(.18, 0), (.18, .05)], 16, B, True) if d2 else None
        if d2:
            P.cyl((s*1.26, -.36, .42), (s*1.26, -.36, .72), .040, 10, 'cofre'); P.cyl((s*1.26, -.36, .72), (s*1.26, -.36, .97), .022, 8, 'acero'); P.box((s*1.18, -.41, .38), (s*1.31, -.31, .43), B, .004)
            P.prism([(.42, .66), (.50, .52), (.78, .52), (.86, .66), (.82, .84), (.46, .84)], 'x', s*1.10, s*1.32, 'muelle', bv(.012)); P.tube([(s*1.28, .52, .56), (s*1.26, .40, .42), (s*1.22, .10, .36)], .014, 6, 'cable', bend=.06)
        for e in (1, -1):
            y = e*h
            # caja de grasa con alas y un muelle doble a cada lado
            P.prism([(y-.36, .27), (y-.20, .215), (y+.20, .215), (y+.36, .27), (y+.36, .325), (y+.17, .345), (y+.17, r+.12), (y-.17, r+.12), (y-.17, .345), (y-.36, .325)], 'x', s*1.0, s*1.22, B, bv(.012)); P.lathe((s*1.20, y, r), X, [(.145, 0), (.145, .05), (.115, .066), (.075, .070), (.07, .090), (0, .094)] if d2 else [(.14, 0), (0, .09)], 18, B)
            if d1: [P.bolt((s*1.262, y+.095*cos(k*pi/3), r+.095*sin(k*pi/3)), X, .012, 'acero') for k in range(6)]
            P.viga((s*1.11, y, r+.10), (s*1.11, y, .75), .10, .08, X, B, bv(.01)); P.box((s*1.205, y-.05, .66), (s*1.235, y+.05, .80), 'muelle', bv(.006)) if d2 else None
            for k in (1, -1):
                f = lambda z: V((s*1.10, y+k*.265, z))
                if d1: P.coil(f(.33), f(.70), .092, .021, 4.2, 'muelle', seg=9, n=5); P.cyl(f(.33), f(.70), .050, 9, 'negro')
                else: P.cyl(f(.33), f(.70), .105, 10, 'muelle')
                if d2: P.cyl(f(.68), f(.71), .118, 12, B)
            if d2:                                                      # laminas de guiado, arenero y quitapiedras
                P.box((s*1.08, min(y+e*.17, y+e*.60), r-.05), (s*1.14, max(y+e*.17, y+e*.60), r-.038), 'acero', 0); P.viga((s*1.11, y+e*.58, r-.06), (s*1.11, y+e*.58, .72), .07, .05, X, B, .004)
                P.box((s*.78, y+e*(r+.10)-.014, .11), (s*.88, y+e*(r+.10)+.014, .72), B, .003); P.tube([(s*1.04, y+e*.62, .72), (s*.92, y+e*(r+.07), .40), (s*.83, y+e*(r+.03), .09)], .016, 6, 'acero', bend=.08)
                if d1: P.tube([(s*1.27, y, r+.05), (s*1.29, y-e*.10, r+.22), (s*1.18, y-e*.35, .90)], .012, 5, 'cable', bend=.06)
    for y in (-.34, .34): P.box((-1.02, y-.10, .42), (1.02, y+.10, .62), B, .015)
    P.box((-.32, -.30, .60), (.32, .30, .72), B, .02); P.cyl((0, 0, .60), (0, 0, 1.0), .13, 14, 'hierro')
    for y in (-h-.60, h+.60): P.box((-1.02, y-.035, .72), (1.02, y+.035, .84), B, .008)
    for e in (1, -1):
        for x in (-.42, .42): P.box((x-.07, min(e*(h-.46), e*(h-.24)), r-.10), (x+.07, max(e*(h-.46), e*(h-.24)), r+.16), 'cofre', .02) if d2 else None
        P.cyl((-.22, e*(h-.62), .56), (.22, e*(h-.62), .56), .11, 14, 'cofre')
    P.lathe((-.20, h, r), (1, 0, 0), [(.12, 0), (.25, .05), (.25, .30), (.12, .36)], 16, 'cofre', True)          # reductora en el eje interior

# ================= MONTAJE =================
def montar(t, lv):
    sc = bpy.context.scene; antes = set(bpy.data.objects); link = sc.collection.objects.link
    def vacio(n, d=.4): o = bpy.data.objects.new(n, None); o.empty_display_size = d; link(o); return o
    def copia(n, o): q = bpy.data.objects.new(n, o.data); link(q); return q
    def pieza(n, fn, *a, M=I4): P = P3(lv); P.M = M; fn(P, *a); return objeto(P, n)
    root = vacio('Renfe_592_'+t, 2); cj = caja(t, lv); P = P3(lv); G = P3(lv); costados(P, G, t); bajos(P, t); techos(P, t)
    if CAB(t): cabina(P, G)
    if lv < 2: interior(P, t)
    det = objeto(P, 'Detalles'); cr = objeto(G, 'Cristales') if G.f else None; hojas = []
    if lv < 2: hojas = [(pieza(f'Puertas_{"izq" if s > 0 else "der"}_{1 if c > 0 else 2}', hoja, s, c), s, -1 if c > 0 else 1) for s in (1, -1) for c in PU[t]]          # la _1 corre hacia el extremo 1
    for o in [cj, det]+([cr] if cr else [])+[h[0] for h in hojas]: o.parent = root
    for i, y in ((1, -E1[t]), (2, E2[t])): e = vacio(f'Enganche_{i}', .3); e.location = (0, y, ZE); e.parent = root
    yb = YB[t]; b1 = pieza('Bogie_1', bogie, M=Matrix.Translation((0, 0, -RR))); b2 = copia('Bogie_2', b1); b1.location = (0, -yb, RR); b2.location = (0, yb, RR); b2.rotation_euler = (0, 0, pi); b1.parent = b2.parent = root
    e0 = pieza('Eje_1', r440.eje, 'R'); ejes = [e0]+[copia(f'Eje_{i}', e0) for i in (2, 3, 4)]; h = EMP/2
    for e, b, y in zip(ejes, (b1, b1, b2, b2), (-h, h, h, -h)): e.parent = b; e.location = (0, y, 0)
    objs = [o for o in bpy.data.objects if o not in antes]; oclusion(objs, cr)
    a = det.data.color_attributes['AO'].data; uvd = det.data.uv_layers[0].data; R = tex.ROT; u0, v0, v1 = R[0]/tex.N, 1-max(q[1]+q[3] for q in tex.RECT.values())/tex.N, 1-R[1]/tex.N; vs = 1-3*tex.PASO/tex.N
    for p in det.data.polygons:                                         # chapas de muchos lados: un solo tono; rotulos y pintura de las jorobas, limpios
        q = uvd[p.loop_indices[0]].uv
        if (q.x > u0 and v0 < q.y < v1) or q.y > vs:
            for i in p.loop_indices: a[i].color = (1, 1, 1, 1)
        elif len(p.vertices) > 4 and p.area > .1:
            m = sum(a[i].color[0] for i in p.loop_indices)/len(p.loop_indices)
            for i in p.loop_indices: a[i].color = (m, m, m, 1)
    for o in [cj]+[h_[0] for h_ in hojas]: o.data.color_attributes['AO'].data.foreach_set('color', np.ones(len(o.data.loops)*4, np.float32))
    if lv == 0:
        sc.render.fps = 30; sm = lambda u: (lambda q: q*q*(3-2*q))(max(0., min(1., u)))
        for i, e in enumerate(ejes): pista(e, 'Ruedas_avance', 'rotation_euler', [(f, ((1 if i < 2 else -1)*2*pi*(f-1)/30, 0, 0)) for f in range(1, 32, 5)])
        for o, s, k in hojas: pista(o, f'Puertas_{"izq" if s > 0 else "der"}_abrir', 'location', [(f, (s*.062*sm((f-1)/12), k*1.10*sm((f-9)/42), 0)) for f in range(1, 52, 2)])          # primero sale y luego corre por fuera
    col = bpy.data.collections.new(f'{t}_LOD{lv}'); sc.collection.children.link(col); tri = {}
    for o in objs:
        col.objects.link(o); sc.collection.objects.unlink(o)
        if lv: o.name = f'{o.name.split(".")[0]}_LOD{lv}'
        if o.type == 'MESH': o.data.calc_loop_triangles(); tri[o.name] = len(o.data.loop_triangles)
    print(f'{t} LOD{lv}', sum(tri.values()), {k: v for k, v in tri.items() if '_2' not in k or 'Puertas' in k}, flush=True); return col

def materiales():
    """los de la 440 con las texturas de este tren"""
    import inspect; ns = dict(vars(r440), SAL=SAL); exec(inspect.getsource(r440.materiales).replace('_440', '_592'), ns); ns['materiales']()
def main():
    t0 = time.time(); OUT = SAL+'/'; bpy.ops.wm.read_factory_settings(use_empty=True); materiales()
    for lv in (0, 1, 2):
        if lv:
            for i in bpy.data.images: i.scale(i.size[0]//2, i.size[1]//2)
        for t in ('Mc', 'R'):
            c = montar(t, lv)
            for o in bpy.data.objects: o.select_set(o.name in c.objects)
            pose_ = {o: (o.location.copy(), o.rotation_euler.copy()) for o in c.objects}
            bpy.ops.export_scene.gltf(filepath=OUT+f'Renfe_592_{t}_LOD{lv}.glb', export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_image_format='JPEG', export_jpeg_quality=90, export_animations=lv == 0, export_animation_mode='NLA_TRACKS', export_tangents=False, export_attributes=False, export_extras=False)
            for o, (l, g) in pose_.items():                             # la exportacion deja las piezas animadas en otra pose
                if o.animation_data: o.animation_data.action = None; o.animation_data.use_nla = True; [(setattr(k, 'is_solo', False), setattr(k, 'mute', True)) for k in o.animation_data.nla_tracks]
                o.location, o.rotation_euler = l, g
            for o in c.objects:
                if not o.name.startswith('Renfe_592'): o.name = f'{t}.{o.name}'
            print('s', round(time.time()-t0, 1), flush=True)
    import cv2
    for i in [i for i in bpy.data.images if i.filepath.endswith('.png')]:   # el .blend lleva las texturas en JPEG para pesar menos
        j = bpy.path.abspath(i.filepath); cv2.imwrite(j[:-3]+'jpg', cv2.imread(j), [cv2.IMWRITE_JPEG_QUALITY, 93]); i.filepath = j[:-3]+'jpg'; i.reload(); i.pack()
    vl = bpy.context.view_layer.layer_collection                        # en el .blend el tren aparece formado; el segundo Mc es una copia enlazada y girada
    for lv in ('', '_LOD1', '_LOD2'):
        O = bpy.data.objects; O['Renfe_592_R'+lv].location.y = E2['Mc']+E1['R']; cs = bpy.data.collections[f'Mc{lv or "_LOD0"}']; q = {}
        for o in list(cs.objects): n = o.copy(); n.animation_data_clear(); n.name = 'B.'+o.name; cs.objects.link(n); q[o] = n
        for o, n in q.items(): n.parent = q.get(o.parent)
        b = q[O['Renfe_592_Mc'+lv]]; b.location.y = 2*E2['Mc']+E1['R']+E2['R']; b.rotation_euler.z = pi
    for n in [c.name for c in bpy.data.collections]: v = not n.endswith('LOD0'); vl.children[n].hide_viewport = v; bpy.data.collections[n].hide_render = v
    bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.scene.frame_end = 51; bpy.ops.wm.save_as_mainfile(filepath=OUT+'Renfe_592.blend', compress=True); print('total s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
