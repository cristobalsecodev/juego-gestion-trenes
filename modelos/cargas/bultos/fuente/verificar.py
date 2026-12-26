"""Reimporta los GLB de los bultos y comprueba medidas, sentido de las caras, que caben en los cuatro vagones que los llevan y los topes de triangulos."""
import bpy, json, os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; RAIZ = AQUI+'/../../../../'; TOPE = (70000, 22000, 6000); ficha = lambda p: json.load(open(f'{RAIZ}datos/{p}.json'))
NOMBRES = ('Bidones', 'Depositos_1000', 'Cajones_madera', 'Palets_lona', 'Sacas', 'Bobinas_cable'); VAGONES = {n: ficha('vagones/'+n) for n in ('renfe_jj2', 'renfe_j300000', 'renfe_m1', 'renfe_mm2')}; HUECO = .5
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); n = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); m += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    return n, m, np.vstack(ps)
def cuantos(v, f):
    if 'huecos_carga_m' in v: return len(v['huecos_carga_m'])
    n = 0; sitio = v['largo_util_m']
    while f['longitud_m'] <= sitio and (n+1)*f['masa_t'] <= v['carga_max_t']: n += 1; sitio -= f['longitud_m']+HUECO
    return n
vacio = {(w, k): leer(f'{RAIZ}{v["modelo"]}_LOD{k}.glb')[0] for w, v in VAGONES.items() for k in range(3)}; mal = []
for n in NOMBRES:
    f = ficha('cargas/'+n.lower())
    for k in range(3):
        t, m, p = leer(f'{OUT}/{n}_LOD{k}.glb'); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; lo, hi = p.min(0), p.max(0); d = hi-lo; print(f'{n} LOD{k}: {t} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.2f} MB')
        e = (.03, .06, .22)[k]; ok = m == 0 and -.001 < lo[2] < .001 and (abs(d[1]-f['longitud_m']) < e and abs(d[0]-f['anchura_m']) < e and abs(hi[2]-f['altura_m']) < (.03 if k == 0 else .25)) and np.abs(lo[:2]+hi[:2]).max() < .04; mal += [] if ok else [f'{n} LOD{k}: medidas {d.round(3)} {lo.round(3)} {hi.round(3)}, {m} degenerados']
        assert {o.name for o in O if o.parent == O[n+q]} == {'Mercancia'+q}|({'Palets'+q} if k < 2 else set()), 'piezas'
        for w, v in VAGONES.items(): c = cuantos(v, f); s = vacio[w, k]+c*t; mal += [f'{n} en {w}: {s} triangulos en LOD{k}'] if s > TOPE[k] else []
    for w, v in VAGONES.items():
        c = cuantos(v, f); L = f['longitud_m']; H = v.get('huecos_carga_m'); print(f'  {w}: {c} grupos, {c*f["masa_t"]:.1f} t'); bien = c > 0 and f['anchura_m'] < v['ancho_util_m'] and c*f['masa_t'] <= v['carga_max_t'] and f['altura_m'] < v.get('alto_puerta_m', 9) and (not H or all(b-a >= L-.01 for a, b in zip(H, H[1:]))); mal += [] if bien else [f'{n} no cabe en {w}']
print('\n'.join(mal) or 'CORRECTO'); sys.exit(bool(mal))
