"""Busca caras del reves en los GLB: lanza rayos desde fuera y mira si lo primero que tocan es la espalda de una cara, que en el juego no se dibuja y deja un hueco.
Uso: python comprobar_caras.py vagones/renfe_mmb/*.glb ...    Un 1 % es normal (interiores que se cuelan por rendijas); por encima, falla. Los renders de Blender no lo revelan.
Los materiales de doble cara (las hojas de los arboles) no cuentan. Con --suelo solo se mira desde encima del horizonte: es para lo que se apoya en el terreno y no tiene fondo."""
import bpy, os, sys, numpy as np
from collections import Counter; from mathutils import Vector as V; from mathutils.bvhtree import BVHTree
def caras(ruta, n=12000, suelo=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); vs, fs, pieza, doble = [], [], [], []
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); b = len(vs); vs += [o.matrix_world @ v.co for v in o.data.vertices]; T = [tuple(b+i for i in t.vertices) for t in o.data.loop_triangles]; fs += T; pieza += [o.name]*len(T); dc = [m is not None and not m.use_backface_culling for m in o.data.materials] or [False]; doble += [dc[t.material_index] for t in o.data.loop_triangles]
    arbol = BVHTree.FromPolygons(vs, fs); P = np.array(vs); lo, hi = P.min(0), P.max(0); azar = np.random.default_rng(1); tocan = 0; mal = Counter(); ej = {}; lejos = max(40, float(np.linalg.norm(hi-lo)))
    for _ in range(n):
        q = V(lo+(hi-lo)*azar.random(3)); d = V(azar.normal(size=3)).normalized(); d.z = -abs(d.z) if suelo else d.z; p, _, i, _ = arbol.ray_cast(q-d*lejos, d)
        if p is None: continue
        tocan += 1; a, b, c = (vs[k] for k in fs[i])
        if not doble[i] and (b-a).cross(c-a).dot(d) > 0: mal[pieza[i]] += 1; ej.setdefault(pieza[i], tuple(round(x, 2) for x in p))
    return tocan, mal, ej
if __name__ == '__main__':
    peor = 0; a = sys.argv[1:]; suelo = '--suelo' in a
    for r in a:
        if r == '--suelo': continue
        t, m, e = caras(r, suelo=suelo); f = sum(m.values())/t; peor = max(peor, f); print(f'{os.path.basename(r)}: {f:.2%} del reves', '; '.join(f'{k} {v}, p. ej. en {e[k]}' for k, v in m.most_common(3)))
    print('CORRECTO' if peor < .01 else 'HAY CARAS DEL REVES'); sys.exit(peor >= .01)
