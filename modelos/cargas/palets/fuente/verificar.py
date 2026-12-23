"""Reimporta los GLB de los palets y comprueba medidas, sentido de las caras, y que seis grupos caben en el JJ2 y pasan por sus puertas."""
import bpy, json, os, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; RAIZ = AQUI+'/../../../../'; TOPE = (70000, 22000, 6000); ficha = lambda p: json.load(open(f'{RAIZ}datos/{p}.json')); jj2 = ficha('vagones/renfe_jj2')
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); n = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); m += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    return n, m, np.vstack(ps)
def volumen(o): v = [p.co for p in o.data.vertices]; return sum(v[a].dot(v[b].cross(v[c])) for a, b, c in (t.vertices for t in o.data.loop_triangles))/6
mayor = [0, 0, 0]
for n in ('Palets_cajas', 'Palets_sacos'):
    f = ficha('cargas/'+n.lower())
    for k in range(3):
        t, m, p = leer(f'{OUT}/{n}_LOD{k}.glb'); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; lo, hi = p.min(0), p.max(0); d = hi-lo; mayor[k] = max(mayor[k], t); print(f'{n} LOD{k}: {t} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.2f} MB')
        assert m == 0 and abs(d[1]-f['longitud_m']) < (.03 if k < 2 else .05) and abs(d[0]-f['anchura_m']) < (.03 if k < 2 else .05) and abs(hi[2]-f['altura_m']) < .03 and np.abs(lo[:2]+hi[:2]).max() < .03 and -.001 < lo[2] < (.15 if k == 2 else .001), 'medidas'
        ms = {o.name for o in O if o.parent == O[n+q]}; assert ms == {'Mercancia'+q}|({'Palets'+q} if k < 2 else set()) and all(volumen(O[a]) > 0 for a in ms), 'piezas o caras del reves'
    H = jj2['huecos_carga_m']; L, W = f['longitud_m'], f['anchura_m']; assert W < jj2['ancho_util_m'] and f['altura_m'] < jj2['alto_puerta_m'] and all(b-a >= L-.01 for a, b in zip(H, H[1:])) and all(.18 <= abs(y)-L/2 and abs(y)+L/2 <= jj2['largo_util_m']/2 for y in H) and len(H)*f['masa_t'] <= jj2['carga_max_t'], 'no cabe en el JJ2'
for k in range(3): a = leer(f'{RAIZ}{jj2["modelo"]}_LOD{k}.glb')[0]+len(H)*mayor[k]; print(f'LOD{k}: JJ2 lleno {a}, tope {TOPE[k]}'); assert a <= TOPE[k], 'demasiados triangulos'
print('CORRECTO')
