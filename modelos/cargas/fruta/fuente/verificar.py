"""Reimporta los GLB de la fruta y comprueba medidas, sentido de las caras, y que tres grupos caben en el frigorifico Ibbs y pasan por su puerta."""
import bpy, json, os, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; RAIZ = AQUI+'/../../../../'; TOPE = (70000, 22000, 6000); ficha = lambda p: json.load(open(f'{RAIZ}datos/{p}.json')); v = ficha('vagones/interfrigo_ibbs')
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); n = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); m += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ w.co for w in o.data.vertices])); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    return n, m, np.vstack(ps)
def volumen(o): p = [q.co for q in o.data.vertices]; return sum(p[a].dot(p[b].cross(p[c])) for a, b, c in (t.vertices for t in o.data.loop_triangles))/6
mayor = [0, 0, 0]; H = v['huecos_carga_m']
for n in ('Palets_naranjas', 'Palets_platanos'):
    f = ficha('cargas/'+n.lower()); L, W = f['longitud_m'], f['anchura_m']
    for k in range(3):
        t, m, p = leer(f'{OUT}/{n}_LOD{k}.glb'); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; lo, hi = p.min(0), p.max(0); d = hi-lo; mayor[k] = max(mayor[k], t); print(f'{n} LOD{k}: {t} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.2f} MB')
        assert m == 0 and abs(d[1]-L) < (.03 if k < 2 else .05) and abs(d[0]-W) < (.03 if k < 2 else .05) and abs(hi[2]-f['altura_m']) < .03 and np.abs(lo[:2]+hi[:2]).max() < .03 and -.001 < lo[2] < (.15 if k == 2 else .001), 'medidas'
        ms = {o.name for o in O if o.parent == O[n+q]}; assert ms == {'Mercancia'+q}|({'Palets'+q} if k < 2 else set()) and all(volumen(O[a]) > 0 for a in ms), 'piezas o caras del reves'
    assert W < min(v['ancho_util_m'], v['ancho_puerta_m']) and f['altura_m'] < v['alto_puerta_m'] and all(b-a >= L for a, b in zip(H, H[1:])) and max(H)+L/2 < v['largo_util_m']/2 and len(H)*f['masa_t'] <= v['carga_max_t'], 'no cabe en el Ibbs'
for k in range(3): a = leer(f'{RAIZ}modelos/vagones/interfrigo_ibbs/fuente/salida/Interfrigo_Ibbs_LOD{k}.glb')[0]+len(H)*mayor[k]; print(f'LOD{k}: Ibbs lleno {a}, tope {TOPE[k]}'); assert a <= TOPE[k], 'demasiados triangulos'
print('CORRECTO')
