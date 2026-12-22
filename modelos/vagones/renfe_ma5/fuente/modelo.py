"""Portaautomoviles Renfe MA5 (Laaes), dos pisos y dos mitades de dos ejes unidas en el centro. Las mitades son iguales: se modela una y la otra es la misma, girada.
Uso: python texturas.py && python modelo.py && python verificar.py   (con el modulo bpy). Metros, Z arriba, extremo 1 (el de los topes) hacia -Y, Z = 0 en la cabeza del carril, origen en el centro de los dos ejes."""
import os, sys, time, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); SAL = AQUI+'/salida'; sys.path.insert(0, os.path.join(AQUI, '../../renfe_m1/fuente'))
import dos_ejes as de; from mathutils.geometry import tessellate_polygon; pl = de.pl; co, geo, V, sin, cos, pi = pl.co, pl.geo, pl.V, pl.sin, pl.cos, pl.pi; tx = co.cargar('texturas_ma5', AQUI+'/texturas.py'); tex = tx.tex; B, R = '@sucio', '@rojo'; VERDE, GRIS = tex.ROJO, tex.Z['gris']
# ---- medidas de la ficha de Renfe
TOTAL, EMPATE, BAJO, ALTA, ALTO, ANCHO, L_BAJO, L_ALTO = 27.0, 8.62, 1.22, 2.81, 3.61, 2.75, 25.68, 26.52
# ---- medidas tomadas del plano y la foto de la ficha (ver README)
E1, E2 = -6.79, 6.71; assert abs(E2-E1-TOTAL/2) < 1e-9                                      # plano de los topes y plano de union, desde el centro de los ejes
YB, YA = E2-L_BAJO/2, E2-L_ALTO/2; YT = -6.17; XI, XO = ANCHO/2, ANCHO/2+.06; RAD = de.R2; ZL = .93; J = .015          # comienzo de cada piso, traviesa, cara interior y exterior del costado, canto del larguero, holgura en la union
def contorno():
    """silueta del costado, sin los huecos"""
    pie = [(-5.98, 1.215), (-5.62, 1.32), (-5.38, 1.56), (-5.24, 1.88), (-5.20, 2.18), (-5.27, 2.44), (-5.43, 2.62)]
    return [(YB, .97), (YB, 1.20), *pie, (-5.66, 2.80), (-6.02, 3.10), (-6.02, 3.23), (-5.50, 3.07), (-5.26, 2.93), (E2-J, 2.93), (E2-J, 2.70), (5.62, 2.70), *[(-y, z) for y, z in pie[::-1]], (6.10, 1.20), (E2-J, 1.20), (E2-J, .97)]
def huecos(lv):
    n = (5, 2, 1)[lv]; rp = geo.roundpoly; b = [(-5.03, 2.67), (-3.64, 2.67), (-4.08, 1.40), (-4.60, 1.40)]; c = [(-2.62, 2.71), (-.40, 2.71), (-.40, 1.28), (-3.50, 1.28), (-3.34, 1.72), (-2.98, 2.42)]; e = lambda q: [(-y, z) for y, z in q[::-1]]; b, c = rp(b, .24, n), rp(c, [.42, .24, .24, .22, .5, .5], n); return [b, c, e(c), e(b)]+([[(-.14, 1.32), (.14, 1.32), (.14, 2.60), (-.14, 2.60)]] if lv < 2 else [])
def costado(P, s):
    H = huecos(P.lv); C = contorno(); C = [q for i, q in enumerate(C) if P.lv < 2 or i not in (3, 5, 7, 19, 21, 23)]; T = tessellate_polygon([[V((y, z, 0)) for y, z in p] for p in (C, *H)]); q = [a for p in (C, *H) for a in p]
    for x, n in ((s*XO, s), (s*XI, -s)):
        F = []
        for t in T: a, b, c = (q[i] for i in t); k = (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); F.append(tuple(t) if k*n > 0 else tuple(t)[::-1])
        P.ab.add(P.npr); P.add([(x, y, z) for y, z in q], F, '@lado')
    for h, p in enumerate((C, *H)):                                                # cantos: miran hacia fuera de la chapa
        A = sum(p[i][0]*p[(i+1) % len(p)][1]-p[(i+1) % len(p)][0]*p[i][1] for i in range(len(p))); p = p if (A > 0) == (h == 0) else p[::-1]; m = len(p); F = [(i, m+i, m+(i+1) % m, (i+1) % m) for i in range(m)]; F = [f if s < 0 else f[::-1] for f in F]; P.ab.add(P.npr); d = len(P.f); u = [0]
        for i in range(m): u.append(u[-1]+((p[(i+1) % m][0]-p[i][0])**2+(p[(i+1) % m][1]-p[i][1])**2)**.5)
        for i, f in enumerate(F): P.uvq[d+i] = [tex.uv_zona(VERDE, u[i+(k % m == (i+1) % m)*1 if k % m != i else i], .1+.06*(k >= m)) for k in f]
        P.add([(s*XI, y, z) for y, z in p]+[(s*XO, y, z) for y, z in p], F, '@x')
BARANDA = [(-5.05, -.27), (.27, 6.35)]
def baranda(P, s):
    d2 = P.lv < 2; xs = [(XI+.045, 2.90), (XI+.065, 3.16), (XI-.02, ALTO-.02)]
    for a, b in BARANDA:
        q = [(s*xs[0][0], a, 2.90), (s*xs[1][0], a+.10, 3.16), (s*xs[2][0], a+.28, ALTO-.02), (s*xs[2][0], b-(.28 if b > 0 else .02), ALTO-.02), (s*xs[1][0], b-(.10 if b > 0 else .02), 3.16), (s*xs[0][0], b, 2.90)]
        if d2: P.tube(q, .020, 7 if P.lv == 0 else 3, R)
        else: P.box((s*xs[2][0]-.02, q[2][1], ALTO-.04), (s*xs[2][0]+.02, q[3][1], ALTO), R, 0)
        for y in [q[2][1]+(q[3][1]-q[2][1])*k/4 for k in ((1, 2, 3) if P.lv == 0 else (2,) if d2 else ())]: [P.viga((s*c[0], y, c[1]), (s*d[0], y, d[1]), .035, .022, (s, 0, 0), R, 0) for c, d in zip(xs, xs[1:])]
def losa(P, y0, y1, z, g, zona_abajo):
    """piso: chapa por encima, con la acanaladura a lo ancho, y nervios por debajo"""
    n = max(1, round((y1-y0)/(1.1, 2.2, 20)[P.lv])); w = XI+.005; Y = [y0+(y1-y0)*i/n for i in range(n+1)]
    for a, b in zip(Y, Y[1:]): f = [(-w, a, z), (w, a, z), (w, b, z), (-w, b, z)]; P.uvq[len(P.f)] = [tex.uv_zona(tex.INT, v[1]+20.4, v[0]+3) for v in f]; P.ab.add(P.npr); P.add(f, [(0, 1, 2, 3)], '@int'); P.ab.add(P.npr); P.add([(x, y, z-g) for x, y, _ in f][::-1], [(0, 1, 2, 3)], zona_abajo)
    for y, k in ((y0, -1), (y1, 1)): P.chapa((-w, y, z-g), (w, y, z-g), (w, y, z), (-w, y, z), 1, 1, R, (0, k, 0))
def caja(P):
    """costados, barandas y piso de arriba, todo verde"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = VERDE; losa(P, YA+.05, E2-J, ALTA, .05, R); y0 = YA
    for s in (1, -1):
        costado(P, s); baranda(P, s); P.box((s*(XI-.03), y0, 2.70), (s*(XI+.05), -5.40, 2.87), R, .006 if d1 else 0)          # larguero del piso de arriba, en el voladizo
        if d2:
            for y in (-1.95, 1.95): P.cyl((s*(XI+.03), y, 1.27), (s*(XI+.03), y, 2.72), .018, 6, R)
            P.box((s*(XI+.005), 6.02, 1.19), (s*(XI+.055), 6.08, 2.71), R, 0)
            for z in [1.50+.25*k for k in range(5)]: P.box((s*(XI+.01), -.15, z-.012), (s*(XI+.05), .15, z+.012), R, 0)          # peldanos
            P.box((s*(XI-.13), -5.98, 2.36), (s*(XI-.01), -5.74, 2.62), R, .02 if d1 else 0); P.viga((s*(XI-.07), -5.86, 2.60), (s*(XI-.07), -5.70, 2.80), .16, .05, (s, 0, 0), R, 0)          # mecanismo del voladizo
            P.box((s*.62-.05, y0+.05, ALTA-.115), (s*.62+.05, E2-J-.01, ALTA-.045), R, 0)          # nervios largos
    for y in [y0+.9+1.32*k for k in range(10)] if d1 else [-4.3, 0, 4.3] if d2 else (): P.box((-XI, y-.03, ALTA-.13), (XI, y+.03, ALTA-.045), R, 0)
    P.box((-XI-.063, y0-.012, 2.66), (XI+.063, y0+.06, 2.875), R, .008 if d1 else 0)          # viga del extremo, con su trampilla levantada
    if d2:
        P.box((-1.30, y0-.045, 2.74), (1.30, y0+.005, 2.90), R, .008 if d1 else 0); [P.box((x-.03, y0-.065, 2.70), (x+.03, y0-.03, 2.93), R, 0) for x in (-1.0, 0, 1.0)]
def detalles(P):
    """bastidor, piso de abajo y testero, gris"""
    d1, d2 = P.lv == 0, P.lv < 2; tex.ROJO = GRIS; b = .008 if d1 else 0; losa(P, YB, E2-J, BAJO, .05, B)
    for s in (1, -1):
        P.box((s*1.0, YT+.04, ZL), (s*1.07, E2-.15, 1.18), B, b); P.box((s*(XI-.02), YB+.02, .95), (s*(XO+.012), E2-.03, 1.03), R, 0)
        if d2: P.cyl((s*1.47, -6.10, .96), (s*1.47, -6.0, 2.78), .010, 5, 'acero'); P.box((s*1.40, -6.14, .93), (s*1.50, -6.05, 1.02), R, 0)          # tirante del extremo
    for y in [-5.4, -3.0, -1.4, 0, 1.4, 3.0, 5.4] if d2 else (0,): P.box((-XI, y-.04, .98), (XI, y+.04, 1.175), B, 0)
    P.box((-1.33, YT, .86), (1.33, YT+.12, 1.215), R, b)
    P.box((-1.17, YT+.02, 1.19), (1.17, YT+.055, 1.63), R, b)                      # trampilla del piso de abajo, levantada
    if d2:
        for x in (-1.02, -.35, .35, 1.02): P.prism([(YT+.03, 1.20), (YT-.045, 1.20), (YT-.02, 1.52), (YT+.03, 1.58)], 'x', x-.018, x+.018, R)
        P.box((-.42, YT-.005, 1.47), (.42, YT+.03, 1.53), R, 0)
        for s in (1, -1): P.box((s*.93-.10, YT, 1.51), (s*.93+.04*s, YT+.03, 1.59), 'blanco', 0); P.box((s*.93+.03*s-.03, YT-.012, 1.51), (s*.93+.03*s+.03, YT+.03, 1.59), 'rojo', 0); P.tube([(s*1.24, YT+.03, 1.20), (s*1.24, YT+.03, 1.44), (s*1.17, YT+.04, 1.50)], .016, 6, 'hierro', bend=.03)
    pl.topes(P, YT, E1, 1.03, 'rect'); lv = P.lv; P.lv = 0 if d1 else 2; pl.enganche(P, YT, 1.0); P.lv = lv
    if d2: pl.estribo(P, 1.33, YT+.16, .90, 1); pl.estribo(P, 1.33, YT+.16, .90, -1)
    f = de.ballesta; de.ballesta = lambda P, *a: (setattr(P, 'lv', lv), f(P, *a), setattr(P, 'lv', max(lv, 1)))[1]; P.lv = max(lv, 1)          # rodaje del nivel medio, con las hojas de ballesta del nivel alto
    for y in (-EMPATE/2, EMPATE/2): de.suspension(P, y, ZL)
    P.lv = lv; de.ballesta = f; de.freno(P, 0, ZL)
    P.box((-.11, 6.0, .90), (.11, E2-.02, 1.08), B, b); P.box((-.45, 6.46, .86), (.45, 6.56, 1.17), B, b)          # barra de union con la otra mitad
    for s in (1, -1) if d2 else (): P.cyl((s*.62, 6.40, 1.02), (s*.62, E2-.01, 1.02), .075, 10, 'grasa')
def eje(P):
    """en LOD1, una rueda mas sencilla que la comun"""
    if P.lv != 1: return co.tt4.eje(P)
    for s in (1, -1): P.lathe((0, 0, 0), (s, 0, 0), [(.10, .93), (.33, .87), (.457, .900), (.463, .80), (.488, .770), (.475, .747), (.10, .755)], 26, 'rueda', False); P.cyl((s*.92, 0, 0), (s*1.08, 0, 0), .07, 10, 'acero')
    P.cyl((-.75, 0, 0), (.75, 0, 0), .085, 10, 'polvo')
def material_malla():
    m = bpy.data.materials.new('M_MA5_Malla'); m.use_backface_culling = True; N, L = m.node_tree.nodes, m.node_tree.links; p = tx.malla_px(); i = bpy.data.images.new('T_MA5_Malla', p.shape[1], p.shape[0], alpha=True); i.pixels.foreach_set(p.ravel()); i.pack(); t = N.new('ShaderNodeTexImage'); t.image = i; r = N.new('ShaderNodeMath'); r.operation = 'ROUND'; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .7; L.new(t.outputs[0], b.inputs['Base Color']); L.new(t.outputs[1], r.inputs[0]); L.new(r.outputs[0], b.inputs['Alpha']); return m
def mallas(mat):
    """tela metalica de los huecos y de las barandas, por las dos caras. Solo en LOD0"""
    vs, F, U = [], [], []
    def pon(q, uv, T):
        for g in (1, -1): k = len(vs); vs.extend(V(p)+V((g*.002, 0, 0)) for p in q); F.extend(tuple(k+i for i in (t if g > 0 else t[::-1])) for t in T); U.extend([uv[i] for i in (t if g > 0 else t[::-1])] for t in T)
    for s in (1, -1):
        for h in huecos(1)[:4]:
            T = [tuple(t) for t in tessellate_polygon([[V((y, z, 0)) for y, z in h]])]; T = [t if (h[t[1]][0]-h[t[0]][0])*(h[t[2]][1]-h[t[0]][1])-(h[t[1]][1]-h[t[0]][1])*(h[t[2]][0]-h[t[0]][0]) > 0 else t[::-1] for t in T]; pon([(s*(XI+.03), y, z) for y, z in h], [(y/.4, z/.4) for y, z in h], T)
        for a, b in BARANDA:
            e = (b-.10, b-.28) if b > 0 else (b-.02, b-.02); q = [(XI+.045, a, 2.93), (XI+.045, b, 2.93), (XI+.065, e[0], 3.16), (XI-.02, e[1], ALTO-.03), (XI-.02, a+.28, ALTO-.03), (XI+.065, a+.10, 3.16)]; pon([(s*x, y, z) for x, y, z in q], [(y/.4, z/.4) for x, y, z in q], [(0, 1, 2, 5), (5, 2, 3, 4)])
    me = bpy.data.meshes.new('Mallas'); me.from_pydata([tuple(v) for v in vs], [], F); me.materials.append(mat); u = me.uv_layers.new(name='UVMap'); [setattr(u.data[l], 'uv', c) for p, q in zip(me.polygons, U) for l, c in zip(p.loop_indices, q)]; o = bpy.data.objects.new('Mallas', me); bpy.context.scene.collection.objects.link(o); return o
def montar(lv, mat, mm):
    antes = set(bpy.data.objects); root = co.nodo('Renfe_MA5'); root.empty_display_size = 2; sc = bpy.context.scene
    for n, f in (('Caja', caja), ('Detalles', detalles)): P = pl.P3(lv); f(P); pl.malla(P, n, mat, tex).parent = root
    P = pl.P3(lv); P.M = pl.Matrix.Diagonal((1, RAD/pl.RR, RAD/pl.RR, 1)); eje(P); e1 = pl.malla(P, 'Eje_1', mat, tex); e2 = bpy.data.objects.new('Eje_2', e1.data); sc.collection.objects.link(e2)
    for e, y in ((e1, -EMPATE/2), (e2, EMPATE/2)): e.parent = root; e.location = (0, y, RAD)
    objs = [o for o in bpy.data.objects if o not in antes]; co.tt4.oclusion(objs, None)
    for n, p in (('Carga', (0, 0, BAJO)), ('Enganche_1', (0, E1, 1.03)), ('Enganche_2', (0, E2, 1.03))): objs.append(co.nodo(n, root, p)); objs[-1].empty_display_size = .5
    if lv == 0:
        o = mallas(mm); o.parent = root; objs.append(o); sc.render.fps = 30; sc.frame_end = 31
        for e in (e1, e2): pl.animar(e, 'Ruedas_avance', [(t, 2*pi*(t-1)/30) for t in range(1, 32, 5)], 0)
    return co.nivel(objs, f'LOD{lv}', lv)
def main():
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mat = co.material(SAL, 'MA5'); mm = material_malla()
    for lv in (0, 1, 2): c = montar(lv, mat, mm); co.mitad() if lv else None; co.exportar(c, f'{SAL}/Renfe_MA5_LOD{lv}.glb', lv == 0)
    co.guardar_blend(SAL+'/Renfe_MA5.blend', ('LOD1', 'LOD2')); print('s', round(time.time()-t0, 1))
if __name__ == '__main__': main()
