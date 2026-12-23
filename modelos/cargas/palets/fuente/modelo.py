"""Mercancia paletizada para el cerrado JJ2: ocho europalets de cajas o de sacos, en tres niveles de detalle.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, Z = 0 en la superficie de apoyo."""
import bpy, os, sys, time, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
tex = co.cargar('texturas_palets', AQUI+'/texturas.py'); P3 = co.P3; PASO, H0 = .805, .144                     # europalet de 1,2 x 0,8 x 0,144 m, con el lado largo a traves del vagon
def madera(P, lo, hi, sem):
    b = len(P.f); P.box(lo, hi, '@x', 0); d = [q-p for p, q in zip(lo, hi)]; k = max(range(3), key=lambda i: d[i])
    for i in range(b, len(P.f)): P.uvq[i] = [tex.mad(sem*1.37+v[k]-lo[k], sem*.31+sum(v[j]-lo[j] for j in range(3) if j != k)) for v in (P.v[j] for j in P.f[i])]
def palet(P, x, y, s):
    if P.lv == 2: return
    if P.lv == 1: madera(P, (x-.6, y-.4, .10), (x+.6, y+.4, H0), s); [madera(P, (x-.6, y+c-.05, 0), (x+.6, y+c+.05, .101), s+i) for i, c in enumerate((-.35, 0, .35))]; return
    madera(P, (x-.6, y-.4, .10), (x+.6, y+.4, H0), s)
    for i, c in enumerate((-.35, 0, .35)): madera(P, (x-.6, y+c-.05, 0), (x+.6, y+c+.05, .022), s+i); [madera(P, (x+a-.0725, y+c-.05, .0215), (x+a+.0725, y+c+.05, .1005), s+i+a) for a in (-.5275, 0, .5275) if a or c]
def caja(P, t, x, y, z0, z1, h0, h1, a=.6, b=.4, tapa=True):
    """capa de cajas: caras con el trozo de textura que les toca (h0 a h1, metros desde el palet)"""
    vs = [(x+i*a, y+j*b, z) for z in (z0, z1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)]; k = len(P.f)
    for i in range(4): c = 'yx'[i % 2]; w = (.6, .4)[i % 2]; P.uvq[k+i] = [tex.cara(t, c, u, v) for u, v in ((-w, h0), (w, h0), (w, h1), (-w, h1))]
    P.uvq[k+4] = [tex.cara(t, 'z', u, v) for u, v in ((-.6, -.4), (.6, -.4), (.6, .4), (-.6, .4))]; P.uvq[k+5] = [tex.cara(t, 'z', 0, 0)]*4; P.ab.add(P.npr); P.add(vs, F, '@x')
def cajas(P, W):
    rn = np.random.default_rng(3)
    for i in range(8):
        x, y, t = (-.6, .6)[i % 2], (i//2-1.5)*PASO, 'AB'[(i+i//2) % 2]; palet(W, x, y, i); h, n = tex.ALTO[t], tex.CAPAS[t] if P.lv == 0 else 1; ox = np.sign(x)*.003
        for k in range(n): d = rn.uniform(0, .006, 2) if P.lv == 0 else (0, 0); caja(P, t, x+ox, y, H0+h*k/n, H0+h*(k+1)/n+(.0005 if k < n-1 else 0), h*k/n, h*(k+1)/n, .594-d[0], .396-d[1])
def sacos(P, W):
    rn = np.random.default_rng(5); h, n = tex.ALTO['S'], tex.CAPAS['S']; u = h/n
    for i in range(8):
        x, y = (-.602, .602)[i % 2], (i//2-1.5)*PASO; palet(W, x, y, i)
        if P.lv: caja(P, 'S', x, y, H0, H0+h, 0, h, .585, .385); continue
        R = []; Z = []; c = .07
        for k in range(n):                                                      # cada capa, estrecha en las juntas y abombada en medio
            e = rn.uniform(-.008, .004, 2)
            for q, g in ((0, .020), (.5, 0)): R.append((.592-g+e[0]*(q > 0), .393-g+e[1]*(q > 0))); Z.append((k+q)*u)
        R.append((.560, .362)); Z.append(h); vs = [(x+s*(a-c*(m == 0)), y+t*(b-c*(m == 1)), H0+z) for (a, b), z in zip(R, Z) for s, t, m in ((-1, -1, 0), (1, -1, 0), (1, -1, 1), (1, 1, 1), (1, 1, 0), (-1, 1, 0), (-1, 1, 1), (-1, -1, 1))]; F = []; b0 = len(P.f)
        for r in range(len(R)-1):
            for m in range(8):
                m2 = (m+1) % 8; F.append((8*r+m, 8*r+m2, 8*r+8+m2, 8*r+8+m)); ca = 'y' if m in (0, 4) else 'x'; w = .6 if ca == 'y' else .4; p = (-w+c, w-c) if m % 2 == 0 else ((w-c, w) if ca == 'y' else (-w, -w+c)); P.uvq[b0+len(F)-1] = [tex.cara('S', ca, a, z) for a, z in ((p[0], Z[r]), (p[1], Z[r]), (p[1], Z[r+1]), (p[0], Z[r+1]))]
        k = 8*(len(R)-1); F += [tuple(range(k, k+8)), tuple(range(7, -1, -1))]; P.uvq[b0+len(F)-2] = [tex.cara('S', 'z', vs[j][0]-x, vs[j][1]-y) for j in F[-2]]; P.uvq[b0+len(F)-1] = [tex.cara('S', 'z', 0, 0)]*8; P.ab.add(P.npr); P.add(vs, F, '@x')
MODELOS = {'Palets_cajas': cajas, 'Palets_sacos': sacos}
class T: ROJO = SUCIO = INT = (0, 10); LM = 10; sw = staticmethod(lambda c: (0, 0))
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'Palets'); ocultas = []
    for lv in (0, 1, 2):
        if lv: co.mitad()
        for i, (n, f) in enumerate(MODELOS.items()):
            antes = set(bpy.data.objects); root = co.nodo(n); P, W = P3(lv), P3(lv); f(P, W)
            for q, m in ((P, 'Mercancia'), (W, 'Palets')):
                if q.f: co.objeto(q, m, mat, T).parent = root
            objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None); col = co.nivel(objs, f'{n}_LOD{lv}', lv); co.exportar(col, f'{SAL}/{n}_LOD{lv}.glb'); ocultas.append(col.name) if lv else None
            for o in objs: o.name = f'{n}__{o.name}' if o is not root else o.name
            root.location.x = (-1.9, 1.9)[i]
    co.guardar_blend(SAL+'/Palets.blend', ocultas); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
