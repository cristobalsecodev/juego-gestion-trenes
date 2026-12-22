"""Mercancia de acero para las plataformas MM2 y MMB: carriles, vigas, tubos y bobinas, en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, Z = 0 en la superficie de apoyo."""
import bpy, os, sys, time, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co; from mathutils import Vector as V
from math import sin, cos, pi; tex = co.cargar('texturas_acero', AQUI+'/texturas.py'); P3 = co.P3
def barra(P, pf, y0, y1, zona, x, z, sem, tapas=True):
    """perfil (x, z) recorrido a lo largo de Y, con sus dos cortes"""
    n = len(pf); A = sum(pf[i][0]*pf[(i+1) % n][1]-pf[(i+1) % n][0]*pf[i][1] for i in range(n)); pf = pf if A > 0 else pf[::-1]; b = len(P.f); q = [0]
    for i in range(n): q.append(q[-1]+((pf[(i+1) % n][0]-pf[i][0])**2+(pf[(i+1) % n][1]-pf[i][1])**2)**.5)
    vs = [(x+a, y, z+c) for y in (y0, y1) for a, c in pf]; F = [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)]
    for i in range(n): P.uvq[b+i] = [tex.zona(zona, a, sem+u) for a, u in ((0, q[i]), (1, q[i]), (1, q[i+1]), (0, q[i+1]))]
    if tapas:
        for k, o in ((0, range(n)), (n, range(n-1, -1, -1))): f = tuple(k+i for i in o); F.append(f); P.uvq[b+len(F)-1] = [tex.corte(vs[j][0]-x+.6, vs[j][2]-z+.35) for j in f]
    P.ab.add(P.npr); P.add(vs, F, '@x')
def tabla(P, x0, x1, y, z0, z1, a=.08):
    """liston de madera cruzado"""
    b = len(P.f); P.box((x0, y-a/2, z0), (x1, y+a/2, z1), '@x', 0)
    for i in range(b, len(P.f)): p = [P.v[j] for j in P.f[i]]; m = min(v[1]+v[2] for v in p); P.uvq[i] = [tex.zona('MAD', (v[0]-x0)/(x1-x0)*.5, .11+v[1]+v[2]-m+abs(y)*.013) for v in p]
CARRIL = {0: [(70, 0), (70, 11), (22, 26), (8, 42), (8, 112), (35, 124), (35, 150), (26, 159)], 1: [(70, 0), (70, 13), (8, 36), (8, 115), (35, 126), (30, 159)]}
def carriles(P, W):
    """56 carriles de 54 kg/m y 18 m, en cuatro tongadas de catorce"""
    rn = np.random.default_rng(3); z = .06
    for t in range(4):
        for y in (-7.6, -3.9, 0, 3.9, 7.6) if P.lv < 2 else (): tabla(W, -1.16, 1.16, y, z-(.06 if t == 0 else .03), z)
        if P.lv == 2 and t < 3: barra(P, [(1.11, 0), (1.11, .159), (-1.11, .159), (-1.11, 0)], -9, 9, 'OXI', 0, z, .3*t)
        else:
            for i in range(14):
                h = CARRIL[P.lv] if P.lv < 2 else [(36, 0), (36, 159)]; p = [(a/1000, b/1000) for a, b in h]; p += [(-a, b) for a, b in p[::-1]]; d = rn.uniform(-.03, .03); barra(P, p, -9+d if d > 0 else -9, 9+d if d < 0 else 9, 'OXI', (i-6.5)*.160, z, rn.uniform(0, 1.6))
        z += .189
def vigas(P, W):
    """24 vigas HEB 300 de 12 m, en tres tongadas de ocho"""
    rn = np.random.default_rng(5); z = .08; b, t, w, h = .15, .019, .0055, .30
    for k in range(3):
        for y in (-4.6, -1.6, 1.6, 4.6) if P.lv < 2 else (): tabla(W, -1.25, 1.25, y, z-(.08 if k == 0 else .04), z)
        for i in range(8):
            p = [(b, 0), (b, t), (w, t), (w, h-t), (b, h-t), (b, h)]; p += [(-a, c) for a, c in p[::-1]]; d = rn.uniform(-.05, .05); barra(P, p, -6.05+max(d, 0), 6.05+min(d, 0), 'LAM', (i-3.5)*.306, z, rn.uniform(0, 1.8))
        z += .34
def tubos(P, W):
    """nueve tubos de 508 mm y 12 m, cinco abajo y cuatro encima"""
    rn = np.random.default_rng(7); R, r, n, D = .254, .2413, (24, 14, 8)[P.lv], .512; z0 = .08
    for x, z in [((i-2)*D, z0+R) for i in range(5)]+[((i-1.5)*D, z0+R+D*.8615) for i in range(4)]:
        c = [(cos(2*pi*(i+.5)/n), sin(2*pi*(i+.5)/n)) for i in range(n)]; d = rn.uniform(-.06, .06); y0, y1, s = -6+max(d, 0), 6+min(d, 0), rn.uniform(0, .7); barra(P, [(R*a, R*b) for a, b in c], y0, y1, 'TUB', x, z, s, False)
        for y, e in ((y0, -1), (y1, 1)):                                        # corte del tubo y su interior
            vs = [(x+q*a, y+e*g, z+q*b) for q, g in ((R, 0), (r, 0), (r, -1.0)) for a, b in c]; F = []; U = []
            for i in range(n):
                j = (i+1) % n; f = (i, n+i, n+j, j); g = (n+i, 2*n+i, 2*n+j, n+j); f, g = (f, g) if e > 0 else (f[::-1], g[::-1]); F += [f, g]; U += [[tex.corte(vs[k][0]-x+.4, vs[k][2]-z+.4) for k in f], [tex.pal('hueco')]*4]
            f = tuple(range(2*n, 3*n)); F.append(f if e < 0 else f[::-1]); U.append([tex.pal('negro')]*n)
            for i, u in enumerate(U): P.uvq[len(P.f)+i] = u
            P.ab.add(P.npr); P.add(vs, F, '@x')
    if P.lv < 2:
        for y in (-4.5, -1.5, 1.5, 4.5):
            tabla(W, -1.30, 1.30, y, 0, z0, .12)
            for s in (1, -1): b = len(W.f); W.prism([(s*1.02+s*.19, z0), (s*1.30, z0), (s*1.30, z0+.15)], 'y', y-.06, y+.06, '@x'); [W.uvq.__setitem__(i, [tex.zona('MAD', .3+W.v[j][0]*.2, .1+W.v[j][1]-y+W.v[j][2]) for j in W.f[i]]) for i in range(b, len(W.f))]
def bobina(R, an, r=.38):
    def f(P, W):
        n = (44, 24, 14)[P.lv]; rn = np.random.default_rng(int(R*100)); m = (6, 3, 1)[P.lv]; b = len(P.f); h = an/2
        lad = [(R-(R-r)*i/m, h+(rn.uniform(-.010, .004) if 0 < i < m else 0)) for i in range(m+1)]; pr = [(q, x) for q, x in lad]+[(q, -x) for q, x in lad[::-1]]; K = len(pr); an_ = [2*pi*i/n for i in range(n)]
        vs = [(x, q*cos(t), R+q*sin(t)) for t in an_ for q, x in pr]; F = []
        for i in range(n):
            for k in range(K):
                l = (k+1) % K; f = (i*K+k, i*K+l, ((i+1) % n)*K+l, ((i+1) % n)*K+k); F.append(f); c = len(P.f)+len(F)-1
                if k == m: P.uvq[c] = [tex.pal('hueco')]*4
                elif k == K-1: P.uvq[c] = [tex.zona('LAM', (i+d)/n, vs[f[q]][0]+h) for q, d in enumerate((0, 0, 1, 1))]
                else: P.uvq[c] = [tex.disco(vs[j][1]/R, (vs[j][2]-R)/R) for j in f]
        for i in range(b, b+len(F)): P.uvq[i] = P.uvq[i][::-1]
        P.ab.add(P.npr); P.add(vs, [f[::-1] for f in F], '@x')
        for x in ((-an*.3, 0, an*.3) if P.lv < 2 else ()):                       # flejes
            q = [(x+a, (R+.003)*cos(t), R+(R+.003)*sin(t)) for t in an_ for a in (-.016, .016)]; G = [(2*i, 2*((i+1) % n), 2*((i+1) % n)+1, 2*i+1) for i in range(n)]
            for i in range(n): P.uvq[len(P.f)+i] = [tex.pal('fleje')]*4
            P.ab.add(P.npr); P.add(q, G, '@x')
        if P.lv == 0:
            for t in (.5, 2.6, 4.7):                                             # flejes que pasan por el ojo
                for s in (1, -1):
                    u = V((0, cos(t), sin(t))); w = V((0, -sin(t), cos(t)))*.016; o = V((s*(h+.006), 0, R)); q = [o+u*(r-.002)-w, o+u*(R+.002)-w, o+u*(R+.002)+w, o+u*(r-.002)+w]; q = q if s > 0 else q[::-1]; P.uvq[len(P.f)] = [tex.pal('fleje')]*4; P.ab.add(P.npr); P.add(q, [(0, 1, 2, 3)], '@x')
    return f
def palanquilla(P, W):
    """16 palanquillas de 130 mm y 12 m, en dos tongadas de ocho"""
    rn = np.random.default_rng(9); z, h, c = .08, .065, .012
    for k in range(2):
        for y in (-4.8, -1.6, 1.6, 4.8) if P.lv < 2 else (): tabla(W, -.90, .90, y, z-(.08 if k == 0 else .04), z)
        for i in range(8):
            p = [(h, c), (h, 2*h-c), (h-c, 2*h), (c-h, 2*h), (-h, 2*h-c), (-h, c), (c-h, 0), (h-c, 0)] if P.lv == 0 else [(h, 0), (h, 2*h), (-h, 2*h), (-h, 0)]; d = rn.uniform(-.06, .06); barra(P, p, -6+max(d, 0), 6+min(d, 0), 'OXI', (i-3.5)*.225+rn.uniform(-.02, .02), z, rn.uniform(0, 1.6))
        z += .17
def alambron(P, W):
    """16 rollos de alambron de 1,5 t, tumbados en dos filas con el eje a lo largo del vagon"""
    rn = np.random.default_rng(11); n, m = ((26, 9), (12, 2), (12, 1))[P.lv]; R, r, L = .60, .40, 1.36; z0 = .10
    for s in (-1, 1):
        for i in range(8):
            y, gi = (i-3.5)*1.46+rn.uniform(-.03, .03), rn.uniform(0, 6); pr = [(R-.02, -L/2+.05)]+[(R-(0 if P.lv == 2 else rn.uniform(0, .022)), -L/2+.05+(L-.1)*k/m) for k in range(1, m)]+[(R-.02, L/2-.05), (R-.09, L/2), (r+.06, L/2), (r, L/2-.05), (r, -L/2+.05), (r+.06, -L/2), (R-.09, -L/2)]; pr = [(R, -L/2), (R, L/2), (r, L/2), (r, -L/2)] if P.lv == 2 else pr; K = len(pr); q = [0]
            for a, b in zip(pr, pr[1:]+pr[:1]): q.append(q[-1]+((a[0]-b[0])**2+(a[1]-b[1])**2)**.5)
            vs = []; F = []; on = rn.normal(0, .007 if P.lv == 0 else 0, (n, K))
            for j in range(n):
                t = 2*pi*j/n; ap = 1-.05*max(0, -sin(t))**4                       # aplastado donde apoya
                vs += [(s*.625+(a+on[j, k])*cos(t), y+b+on[j, k]*.8, z0+R*.955+(a+on[j, k])*sin(t)*ap) for k, (a, b) in enumerate(pr)]
            for j in range(n):
                for k in range(K):
                    l, j2 = (k+1) % K, (j+1) % n; F.append((j*K+k, j2*K+k, j2*K+l, j*K+l)); a0, a1 = 4*j/n, 4*(j+1)/n; P.uvq[len(P.f)+len(F)-1] = [tex.rollo(a, gi+v/1.5) for a, v in ((a0, q[k]), (a1, q[k]), (a1, q[k+1]), (a0, q[k+1]))]
            F = [f[::-1] for f in F]
            for k in range(len(F)): P.uvq[len(P.f)+k] = P.uvq[len(P.f)+k][::-1]
            P.ab.add(P.npr); P.add(vs, F, '@x')
            if P.lv < 2:                                                         # cuatro flejes por rollo
                for g in range(4):
                    t = gi+pi/2*g+.4; u, w_ = V((cos(t), 0, sin(t))), V((-sin(t), 0, cos(t)))*.014; o = V((s*.625, y, z0+R*.955)); C = [(R+.004, .05-L/2), (R+.004, L/2-.05), (R-.09, L/2+.006), (r+.06, L/2+.006), (r-.006, L/2-.05), (r-.006, .05-L/2), (r+.06, -L/2-.006), (R-.09, -L/2-.006)]
                    for (a, b), (c, d) in list(zip(C, C[1:]+C[:1]))[:8 if P.lv == 0 else 3]:
                        f = [o+u*a+V((0, b, 0))-w_, o+u*c+V((0, d, 0))-w_, o+u*c+V((0, d, 0))+w_, o+u*a+V((0, b, 0))+w_]; fu = u*((a+c)/2-(R+r)/2)+V((0, (b+d)/2, 0)); f = f if (f[1]-f[0]).cross(f[2]-f[1]).dot(fu) > 0 else f[::-1]; P.uvq[len(P.f)] = [tex.pal('fleje')]*4; P.ab.add(P.npr); P.add(f, [(0, 1, 2, 3)], '@x')
        for x in (s*.36, s*.89):                                                 # dos rastreles a lo largo hacen de cuna
            if P.lv < 2: b = len(W.f); W.box((x-.05, -5.85, 0), (x+.05, 5.85, .10), '@x', 0); [W.uvq.__setitem__(i, [tex.zona('MAD', (W.v[j][1]+5.85)/11.7, .1+W.v[j][0]-x+W.v[j][2]) for j in W.f[i]]) for i in range(b, len(W.f))]
MODELOS = {'Carriles_18': carriles, 'Vigas_12': vigas, 'Tubos_12': tubos, 'Bobina_15': bobina(.85, 1.05), 'Bobina_28': bobina(1.125, 1.02), 'Palanquilla_12': palanquilla, 'Alambron_24': alambron}
class T: ROJO = SUCIO = INT = (0, 10); LM = 10; sw = staticmethod(lambda c: (0, 0))
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'Acero'); ocultas = []
    for lv in (0, 1, 2):
        if lv: co.mitad()
        for i, (n, f) in enumerate(MODELOS.items()):
            antes = set(bpy.data.objects); root = co.nodo(n); P, W = P3(lv), P3(lv); f(P, W)
            for q, m in ((P, 'Acero'), (W, 'Calzos')):
                if q.f: co.objeto(q, m, mat, T).parent = root
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None)
            for o in objs:
                if o.type != 'MESH': continue
                c = o.data.color_attributes['AO'].data
                for p in o.data.polygons:                                      # las caras largas, de un solo tono
                    if max((o.data.vertices[a].co-o.data.vertices[b].co).length for a in p.vertices for b in p.vertices) > 2: m = sum(c[k].color[0] for k in p.loop_indices)/len(p.loop_indices); [setattr(c[k], 'color', (m, m, m, 1)) for k in p.loop_indices]
            col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name
            root.location.x = (-6.5, -3, 0, 2.8, 4.6, 7.0, 10.0)[i]
    co.guardar_blend(SAL+'/Acero.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
