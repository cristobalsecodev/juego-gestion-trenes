"""Modo locomotora del molde: maquinas de caja con dos cabinas iguales. Usa unidad.py con un Coche(loco=True) y pone lo que una unidad no lleva: topes, bogies de tres ejes y su propia comprobacion."""
import bpy, os, json, math, numpy as np
import unidad as u
def extremos(o, fn):
    """dibuja fn(o, i) en los dos extremos (i = 0, 1), el segundo girado media vuelta"""
    for i, M in enumerate((u.I4, u.Matrix.Rotation(math.pi, 4, 'Z'))): o.P.M = o.G.M = o.C.M = M; fn(o, i)
    o.P.M = o.G.M = o.C.M = u.I4
def topes(P, y0, yt, z=1.06, x=.975, col='bastidor', plato=.30):
    """dos topes de plato rectangular entre la traviesa (y0) y el plano de topes (yt), hacia -Y, con el gancho y las mangas"""
    V, d1, d2 = u.V, P.lv == 0, P.lv < 2
    for s in (1, -1):
        P.box((s*x-.17, y0-.03, z-.17), (s*x+.17, y0+.01, z+.17), col, .01 if d1 else 0); P.cyl((s*x, y0, z), (s*x, y0-.32, z), .115, 16, col, bev=.01 if d1 else 0); P.cyl((s*x, y0-.30, z), (s*x, yt+.05, z), .085, 14, 'acero')
        q = u.rr((s*x-plato, z-.21), (s*x+plato, z+.21), .05, 3 if d1 else 1); P.loft([[V((s*x+(a-s*x)*k, y, z+(b-z)*k)) for a, b in q] for y, k in ((yt+.07, 1.), (yt+.022, 1.), (yt+.006, .92), (yt, .5))], 'negro')
        if d2:
            for k, c in ((.36, 'rojo_p'), (.52, 'goma')): P.box((s*k-.03, y0-.10, z-.23), (s*k+.03, y0+.02, z-.16), c if c != 'goma' else 'hierro', .006 if d1 else 0); P.tube([(s*k, y0-.08, z-.20), (s*k, y0-.22, z-.26), (s*(k+.03), y0-.24, z-.50), (s*(k+.10), y0-.16, z-.62), (s*(k+.16), y0-.06, z-.50), (s*(k+.16), y0+.02, z-.36)], .024, 8 if d1 else 5, 'goma', bend=.10)
    P.box((-.28, y0-.02, z-.18), (.28, y0+.02, z+.16), col, .01 if d1 else 0); P.box((-.06, y0-.30, z-.05), (.06, y0, z+.05), 'hierro', .01 if d1 else 0); P.tube([(0, y0-.28, z), (0, y0-.40, z+.05), (0, y0-.47, z), (0, y0-.46, z-.08), (0, y0-.39, z-.10)], .032, 8 if d1 else 5, 'hierro', bend=.04)
    if d2: P.cyl((0, y0-.27, z-.18), (0, y0-.27, z-.56), .020, 8, 'hierro'); [P.box((k-.012, y0-.31, z-.30), (k+.012, y0-.23, z+.02), 'hierro', 0) for k in (-.075, .075)]; P.cyl((-.10, y0-.27, z-.42), (.10, y0-.27, z-.42), .02, 8, 'hierro'); P.tube([(-.065, y0-.27, z-.47), (-.07, y0-.27, z-.62), (0, y0-.27, z-.67), (.07, y0-.27, z-.62), (.065, y0-.27, z-.47)], .02, 7 if d1 else 5, 'hierro', bend=.05)
def bogie_alco(P, ejes, r, col='bajos'):
    """bogie de tres ejes de Alco: bastidor de acero moldeado con el larguero alto, vigas en U colgadas entre las cajas de grasa, con dos muelles cada una, y cilindros de freno encima. Origen en el pivote, sobre el carril"""
    lv, V = P.lv, u.V; d1, d2 = lv == 0, lv < 2; bv = .012 if d1 else 0; a, m, b = ejes; zt = r+.36
    for s in (1, -1):
        X = (s, 0, 0); x0, x1 = s*.99, s*1.13; T = [(a-.62, zt-.12), (a-.55, zt+.02), (a-.20, zt+.07), (b+.20, zt+.07), (b+.55, zt+.02), (b+.62, zt-.12)]; I = [(b+.40, zt-.10), (b+.20, zt-.07), (b-.20, zt-.07), (b-.42, zt-.14), (m+.42, zt-.14), (m+.20, zt-.07), (m-.20, zt-.07), (m-.42, zt-.14), (a+.42, zt-.14), (a+.20, zt-.07), (a-.20, zt-.07), (a-.40, zt-.10)]; P.prism(T+I, 'x', min(x0, x1), max(x0, x1), col, bv)
        for y in ejes:                                                  # placas de guarda y cajas de grasa
            for e in (1, -1): P.prism([(y+e*.17, zt-.05), (y+e*.34, zt-.05), (y+e*.27, r-.20), (y+e*.17, r-.20)], 'x', min(x0, x1), max(x0, x1), col, bv)
            P.box((s*1.0, y-.165, r-.16), (s*1.17, y+.165, r+.17), col, bv); P.lathe((s*1.17, y, r), X, [(.135, 0), (.135, .05), (.115, .07), (.06, .078), (0, .08)] if d2 else [(.13, 0), (.13, .07), (0, .07)], 18, 'cofre')
            if d1: [P.bolt((s*1.24, y+.09*math.cos(k*math.pi/3), r+.09*math.sin(k*math.pi/3)), X, .011, 'acero') for k in range(6)]
        for p, q in ((a, m), (m, b)):                                   # viga en U y sus dos muelles
            w = q-p; L = [(p+.06, r+.20), (p+.30, r+.20), (p+.44, r-.12), (q-.44, r-.12), (q-.30, r+.20), (q-.06, r+.20), (q-.06, r+.10), (q-.24, r+.10), (q-.38, r-.25), (p+.38, r-.25), (p+.24, r+.10), (p+.06, r+.10)]; P.prism(L, 'x', min(s*1.15, s*1.20), max(s*1.15, s*1.20), col, bv)
            for y in (p+.36+.16, q-.36-.16):
                f = lambda z: V((s*1.12, y, z)); P.lathe(f(r-.14), (0, 0, 1), [(.12, 0), (.12, .03), (0, .03)], 14, col)
                if d1: P.coil(f(r-.10), f(zt-.14), .085, .020, 4.2, 'muelle', seg=11, n=6); P.cyl(f(r-.10), f(zt-.14), .045, 8, 'negro')
                else: P.cyl(f(r-.10), f(zt-.14), .095, 9, 'muelle')
        if d2:
            for y, e in ((a+.28, -1), (m+.10, -1), (m+.62, 1), (b-.10, 1)):          # cilindros de freno y su palanca
                P.cyl((s*1.20, y-.20, zt+.05), (s*1.20, y+.14, zt+.05), .105, 16, col, bev=.02 if d1 else 0); P.cyl((s*1.20, y+e*.16, zt+.05), (s*1.20, y+e*.42, zt+.05), .026, 8, 'acero'); P.box((s*1.10, y-.10, zt-.06), (s*1.20, y+.04, zt+.06), col, 0); P.viga((s*1.22, y+e*.42, zt+.10), (s*1.20, y+e*.46, r-.10), .05, .025, X, col, 0)
            for y, e in ((a, -1), (b, 1)): P.box((s*1.02, min(y+e*.60, y+e*.78), r-.10), (s*1.26, max(y+e*.60, y+e*.78), zt-.02), col, .01 if d1 else 0)          # arenero
            P.tube([(s*1.27, a-.55, zt+.13), (s*1.27, a+.6, zt+.19), (s*1.27, b-.5, zt+.19), (s*1.27, b+.5, zt+.10)], .012, 6 if d1 else 4, 'cable', bend=.06)
        for y, e in ((a-.52, 1), (m-.55, 1), (m+.55, -1), (b+.52, -1)): P.prism([(y-.05, r-.18), (y+.05, r-.18), (y+.05, r+.22), (y-.05, r+.22)], 'x', min(s*.78, s*.90), max(s*.78, s*.90), 'hierro', 0) if d2 else None
    for y in (a-.58, (m+b)/2, b+.58): P.box((-1.0, y-.09, zt-.13), (1.0, y+.09, zt+.03), col, 0)
    P.cyl((0, 0, zt-.05), (0, 0, zt+.20), .34, 20, 'hierro'); [P.cyl((-.42, y, r+.02), (.42, y, r+.02), .30, 16, 'cofre', bev=.03 if d1 else 0) for y in ((a+m)/2-.02, (m+b)/2-.25, (m+b)/2+.35)] if d2 else None
def ficha(U, ruta, d): open(f'{u.RAIZ}/datos/{ruta}.json', 'w', encoding='utf-8').write(json.dumps(dict(d, modelo=f'{U.carpeta}/{U.nombre}'), ensure_ascii=False, indent=2)+'\n')
def verificar(U, c, ruta, ancho, alto, maximo=(120000, 40000, 9000), tol=.02):
    """reimporta los tres GLB y los compara con la ficha y con los datos de la maquina"""
    f = json.load(open(f'{u.RAIZ}/datos/{ruta}.json', encoding='utf-8')); assert abs(f['longitud_m']-c.L) < .002 and abs(f['distancia_pivotes_m']-(c.piv[1]-c.piv[0])) < .001 and f['radio_rueda_m'] == c.radio and f['modelo'] == f'{U.carpeta}/{U.nombre}', 'ficha'
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); g = f'{U.sal}/{U.nombre}_LOD{k}.glb'; bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; co = {}
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); co[o.name] = u.cotas(o)
        t = np.array(list(co.values())); lo, hi = t[..., 0].min(0), t[..., 1].max(0); cj = co['Caja'+q]; pis = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        print(f'LOD{k}: {n} triangulos, {hi[1]-lo[1]:.3f} m entre topes, caja {cj[1, 1]-cj[1, 0]:.3f} x {cj[0, 1]-cj[0, 0]:.3f} m, techo a {cj[2, 1]:.3f}, {os.path.getsize(g)/1e6:.1f} MB, {sorted(pis)}', flush=True)
        assert n <= maximo[k], 'demasiados triangulos'; assert U.nombre+q in O, 'raiz'; assert abs(hi[1]-lo[1]-c.L) < .01 and abs(hi[1]+lo[1]) < .01, 'longitud'; assert abs(cj[0, 1]-cj[0, 0]-ancho) < tol and abs(cj[2, 1]-alto) < tol, 'medidas'; ne = len(c.ejes)
        for i in (1, 2):
            b = O[f'Bogie_{i}{q}']; assert abs(b.matrix_world.translation.y-c.piv[i-1]) < .001, 'pivotes'
            for j, y in enumerate(c.ejes): e = O[f'Eje_{j+1 if i == 1 else 2*ne-j}{q}']; w = e.matrix_world.translation; assert e.parent == b and abs(w.z-c.radio) < .001 and abs(w.y-c.piv[i-1]-y*(1 if i == 1 else -1)) < .001 and abs(co[e.name][2, 0]+.0285) < (.01, .012, .025)[k], 'ejes'
        for i, y in ((1, -c.E1), (2, c.E2)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-y) < .001 and abs(e.z-c.ze) < .001, 'enganches'
        assert pis == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
    print('CORRECTO')
