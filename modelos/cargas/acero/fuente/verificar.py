"""Reimporta los GLB de la mercancia de acero y comprueba medidas, masa, sentido de las caras, y que cabe en la MM2 o asienta en las cunas de la MMB."""
import bpy, json, math, os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; DATOS = AQUI+'/../../../../datos/'; VAG = AQUI+'/../../../vagones/'; TOPE = (70000, 22000, 6000); ficha = lambda p: json.load(open(f'{DATOS}{p}.json')); mm2, mmb, m1 = (ficha('vagones/renfe_'+v) for v in ('mm2', 'mmb', 'm1')); EN_M1 = ('Tubos_12', 'Palanquilla_12', 'Alambron_24')
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); n = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico'):
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); m += sum(t.area < 1e-10 for t in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    return n, m, np.vstack(ps)
def volumen(o):                                                                   # solo tiene sentido en piezas cerradas; positivo = caras hacia fuera
    v = [p.co for p in o.data.vertices]; return sum(v[a].dot(v[b].cross(v[c])) for a, b, c in (t.vertices for t in o.data.loop_triangles))/6
N = {}
for n in ('Carriles_18', 'Vigas_12', 'Tubos_12', 'Palanquilla_12', 'Alambron_24', 'Bobina_15', 'Bobina_28'):
    f = ficha('cargas/'+n.lower()); bob = n.startswith('Bobina')
    for k in (0, 1, 2):
        t, m, p = leer(f'{OUT}/{n}_LOD{k}.glb'); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; lo, hi = p.min(0), p.max(0); d = hi-lo; N[n, k] = t; ac = O['Acero'+q]; vol = volumen(ac)
        print(f'{n} LOD{k}: {t} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, volumen {vol:.2f} m3, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.2f} MB'); tol = .03 if k < 2 else .12
        assert m == 0 and abs(d[1]-f['longitud_m']) < tol and abs(d[0]-f['anchura_m']) < tol and abs(hi[2]-f['altura_m']) < tol and np.abs(lo[:2]+hi[:2]).max() < .06 and -.004 < lo[2] < (.105 if k == 2 else .001), 'medidas'
        assert {o.name for o in O if o.parent == O[n+q]} == {'Acero'+q}|({'Calzos'+q} if k < 2 and not bob else set()) and vol > 0, 'piezas o caras del reves'
        # acero a 7,85 t/m3; los perfiles estan simplificados, de ahi el margen
        if k == 0 and n in ('Carriles_18', 'Vigas_12', 'Palanquilla_12', 'Bobina_15', 'Bobina_28'): assert abs(vol*7.85/f['masa_t']-1) < .08, f'la masa no cuadra con el volumen: {vol*7.85:.1f} t'
        # los teleros tienen que pasar de lo mas alto; en los rollos basta con que pasen de su centro
        if not bob: assert d[1] < mm2['largo_util_m'] and d[0] < mm2['ancho_util_m'] and hi[2]*(.5 if n == 'Alambron_24' else 1) < mm2['altura_teleros_m'] and f['masa_t'] <= mm2['carga_max_t'], 'no cabe en la MM2'
        if n in EN_M1: assert d[1] < m1['largo_util_m'] and d[0] < m1['ancho_util_m'] and f['masa_t'] <= m1['carga_max_t'], 'no cabe en la M1'
for k in (0, 1, 2):
    a = leer(f'{VAG}renfe_mm2/fuente/salida/Renfe_MM2_LOD{k}.glb')[0]+max(N[n, k] for n in ('Carriles_18', 'Vigas_12', 'Tubos_12', 'Palanquilla_12', 'Alambron_24')); c1 = leer(f'{VAG}renfe_m1/fuente/salida/Renfe_M1_LOD{k}.glb')[0]+max(N[n, k] for n in EN_M1); b, _, p = leer(f'{VAG}renfe_mmb/fuente/salida/Renfe_MMB_LOD{k}.glb'); b += 3*max(N['Bobina_15', k], N['Bobina_28', k])
    print(f'LOD{k}: M1 con la carga mayor {c1}, MM2 con la carga mayor {a}, MMB con tres bobinas {b}, tope {TOPE[k]}'); assert max(a, b, c1) <= TOPE[k], 'demasiados triangulos'
    # las bobinas tocan las chapas de su cuna (la distancia del eje a la chapa es el radio) y no atraviesan nada
    ca = next(o for o in bpy.data.objects if o.name.startswith('Caja')); tr = [[ca.matrix_world @ ca.data.vertices[i].co for i in t.vertices] for t in ca.data.loop_triangles] if ca.data.calc_loop_triangles() is None else []
    for c in mmb['cunas']:
        for n, h in c['altura_m'].items():
            f = ficha('cargas/'+n); R, w = f['altura_m']/2, f['anchura_m']/2; y, z = c['posicion_m'], mmb['altura_apoyo_m']+h+R; ds = []
            for t in tr:
                if min(v.x for v in t) > w or max(v.x for v in t) < -w: continue
                for i in range(3):                                                 # distancia, en el plano YZ, del eje de la bobina a cada arista
                    a, b_ = np.array(t[i])[1:], np.array(t[(i+1) % 3])[1:]; e = b_-a; s = np.clip(np.dot((y, z)-a, e)/max(np.dot(e, e), 1e-12), 0, 1); ds.append(np.hypot(*(a+s*e-(y, z))))
            assert abs(min(ds)-R) < .012, f'{n} en la cuna {c["cuna"]}: a {min(ds)-R:.3f} m de la chapa'; assert f['masa_t'] <= c['carga_max_t'], 'pesa demasiado para la cuna'
assert 28.2+2*15 <= mmb['carga_max_t'] and 2*28.2 <= mmb['carga_max_t'], 'reparto de bobinas'
print('CORRECTO')
