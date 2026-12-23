"""Reimporta los GLB de los turismos y comprueba medidas, piezas, color de la chapa, y que caben en el MA5 sin pasarse de triangulos."""
import bpy, json, os, sys, struct, itertools, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; RAIZ = AQUI+'/../../../../'; sys.path.insert(0, RAIZ+'modelos/vagones/renfe_mm1/fuente'); import comun as co
ma5 = co.cargar('render_ma5', RAIZ+'modelos/vagones/renfe_ma5/fuente/render.py'); TOPE = (70000, 22000, 6000); ficha = ma5.ficha; vagon = ficha('vagones/renfe_ma5'); COCHES = ('Utilitario_90', 'Berlina_90', 'Compacto_actual', 'Todocamino_actual')
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); n = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico') and o.name != 'Mallas': o.data.calc_loop_triangles(); m += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
        if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n, m, np.vstack(ps)
def materiales(ruta): d = open(ruta, 'rb').read(); return {m['name']: m for m in json.loads(d[20:20+struct.unpack('<I', d[12:16])[0]])['materials']}
tri = {}
for n in COCHES:
    f = ficha('cargas/'+n.lower())
    for k in range(3):
        r = f'{OUT}/{n}_LOD{k}.glb'; t, m, p = leer(r); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; tri[n, k] = t; lo, hi = p.min(0), p.max(0); d = hi-lo; w = np.ptp(np.array([v.co for v in O['Pintura'+q].data.vertices])[:, 0]); print(f'{n} LOD{k}: {t} triangulos ({m} sin area), {w:.3f} ({d[0]:.2f} con retrovisores) x {d[1]:.3f} x {hi[2]:.3f} m, {os.path.getsize(r)/1e6:.2f} MB')
        tol = (.02, .05, .13)[k]
        assert abs(d[1]-f['longitud_m']) < tol and abs(w-f['anchura_m']) < tol and abs(hi[2]-f['altura_m']) < .02 and np.abs(lo[:2]+hi[:2]).max() < tol and -.003 < lo[2] < (.05 if k == 2 else .001), 'medidas'
        assert {o.name for o in O if o.parent == O[n+q]} == {'Pintura'+q, 'Vehiculo'+q}|({'Calzos'+q} if k < 2 else set()), 'piezas'
        M = materiales(r); assert len(M) == 2 and M['M_Pintura']['pbrMetallicRoughness']['baseColorFactor'][:3] != [1, 1, 1], 'color de la chapa'
L = {n: ficha('cargas/'+n.lower()) for n in COCHES}; peor = [0, 0, 0]; masa = 0
for i, p in enumerate(vagon['pisos']):
    ok = [c for c in itertools.combinations_with_replacement(COCHES, 3) if ma5.colocar(p, [L[n] for n in c], vagon['separacion_coches_m'])]; print('piso', i+1, 'admite', [' + '.join(c) for c in ok]); assert ok and max(L[n]['anchura_m'] for n in COCHES) < vagon['ancho_util_m']; masa += 2*max(sum(L[n]['masa_t'] for n in c) for c in ok)
    for k in range(3): peor[k] += 2*max(sum(tri[n, k] for n in c) for c in ok)
assert masa <= vagon['carga_max_t'], 'demasiada carga'
for c in ma5.CARGAS.values(): assert all(ma5.colocar(vagon['pisos'][i % 2], [ficha('cargas/'+n) for n in q], vagon['separacion_coches_m']) for i, q in enumerate(c)), 'carga de muestra'
for k in range(3): a = 2*leer(f'{RAIZ}{vagon["modelo"]}_LOD{k}.glb')[0]+peor[k]; print(f'LOD{k}: MA5 lleno, como mucho {a}, tope {TOPE[k]}'); assert a <= TOPE[k], 'demasiados triangulos'
print('masa maxima', round(masa, 2), 't'); print('CORRECTO')
