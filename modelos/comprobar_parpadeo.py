"""Busca superficies que parpadearian de lejos: dos caras que miran al mismo lado, una encima de otra y a menos de 2,5 mm.
Uso: python modelos/comprobar_parpadeo.py <GLB...>   (con el modulo bpy)
Se lanzan rayos en rejilla contra los dos costados y contra el frente; en cada punto visto se mira si hay otra cara justo detras o delante. Las que solo se tocan por el borde no cuentan, ni las que son del mismo color liso, que no se distinguen. Falla si pasa en mas del 0,1 % de los puntos.
Lo que va pintado en la chapa (rotulos, bandas, placas) se incrusta en ella: opcion 'enrasado' de Coche, en unidades/comun/unidad.py."""
import bpy, os, sys, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
CERCA, PASO, MARGEN = .0025, .031, .0015
def dentro(p, t):
    """p, dentro del triangulo t y a mas de MARGEN de sus lados"""
    n = (t[1]-t[0]).cross(t[2]-t[0]); n.normalize(); return all((b-a).length > 1e-7 and (b-a).normalized().cross(p-a).dot(n) > MARGEN for a, b in zip(t, (t[1], t[2], t[0])))
def mira(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); v, f, pieza, color = [], [], [], []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); b = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; T = [tuple(b+i for i in t.vertices) for t in o.data.loop_triangles]; f += T; pieza += [o.name.split('_LOD')[0]]*len(T); u = o.data.uv_layers[0].data if o.data.uv_layers else None
        for t in o.data.loop_triangles: q = [tuple(u[i].uv) for i in t.loops] if u else [(0, 0)]; m = o.data.materials[t.material_index].name if o.data.materials else ''; color.append((m, round(q[0][0], 3), round(q[0][1], 3)) if max(abs(a-b) for w in q for a, b in zip(w, q[0])) < 2e-4 else None)
    arbol = BVHTree.FromPolygons(v, f); P = np.array(v); lo, hi = P.min(0), P.max(0); R = []; vistos = 0; mal = {}
    ejes = [((s*9, y, z), (-s, 0, 0)) for s in (1, -1) for y in np.arange(lo[1]+.0137, hi[1], PASO) for z in np.arange(.4137, hi[2], PASO)]+[((x, lo[1]-3, z), (0, 1, 0)) for x in np.arange(lo[0]+.0137, hi[0], PASO/2) for z in np.arange(.4137, hi[2], PASO/2)]
    for a, d in ejes:
        p, n, i, _ = arbol.ray_cast(V(a), V(d))
        if p is None: continue
        vistos += 1; n = n if n.dot(V(d)) < 0 else -n
        for q, m, j, e in arbol.find_nearest_range(p, CERCA):
            if j != i and (color[i] is None or color[i] != color[j]) and m.dot(n) > .98 and (q-p).cross(n).length < e*.2+2e-5 and dentro(q, [v[k] for k in f[j]]): k = tuple(sorted((pieza[i], pieza[j]))); mal.setdefault(k, []).append((*p, e)); break
    n = sum(map(len, mal.values())); print(f'{os.path.basename(ruta)}: {n} de {vistos} puntos ({100*n/vistos:.2f} %)', 'MAL' if n > vistos*.001 else 'bien', flush=True)
    for k, L in sorted(mal.items(), key=lambda q: -len(q[1])):
        if len(L) > vistos*.0001: a = np.array(L); print('   ', ' y '.join(k), len(L), 'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % tuple(w for c in a.T[:3] for w in (c.min(), c.max())), 'a %.1f mm' % (1000*np.median(a[:, 3])))
    return n <= vistos*.001
if __name__ == '__main__': sys.exit(0 if all([mira(r) for r in sys.argv[1:]]) else 1)
