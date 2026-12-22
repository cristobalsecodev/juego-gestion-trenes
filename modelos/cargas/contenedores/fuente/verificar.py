"""Reimporta los GLB y comprueba medidas ISO, piezas y textura, y que los contenedores caben en la MMC3, encajan en sus clavijas y no pasan del tope de triangulos."""
import bpy, json, os, sys, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; DATOS = AQUI+'/../../../../datos/'; TOPE = (70000, 22000, 6000); VAGON = AQUI+'/../../../vagones/renfe_mmc3/'
NOM = ('Contenedor_20_Renfe', 'Contenedor_20_Rojo', 'Contenedor_20_Gris', 'Contenedor_40_Azul', 'Contenedor_40_Verde'); fv = json.load(open(DATOS+'vagones/renfe_mmc3.json')); n20 = {}; n40 = {}
def leer(ruta):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=ruta); bpy.context.view_layer.update(); t = m = 0; ps = []
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); t += len(o.data.loop_triangles); m += sum(f.area < 1e-10 for f in o.data.loop_triangles); ps.append(np.array([o.matrix_world @ v.co for v in o.data.vertices]))
    return t, m, np.vstack(ps)
for n in NOM:
    f = json.load(open(f'{DATOS}cargas/{n.lower()}.json')); L = 6.058 if '_20_' in n else 12.192
    for k in (0, 1, 2):
        t, m, p = leer(f'{OUT}/{n}_LOD{k}.glb'); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; lo, hi = p.min(0), p.max(0); d = hi-lo; (n20 if L < 7 else n40)[k] = t
        print(f'{n} LOD{k}: {t} triangulos, {d[0]:.3f} x {d[1]:.3f} x {hi[2]:.3f} m, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.2f} MB')
        assert m == 0 and np.abs(d-(2.438, L, 2.591)).max() < .012 and abs(lo[2]) < .002 and np.abs(lo[:2]+hi[:2]).max() < .012, 'medidas'
        assert O['Contenedor'+q].parent.name == n+q and O[n+q].parent is None and (f['anchura_m'], f['longitud_m'], f['altura_m']) == (2.438, L, 2.591), 'piezas o ficha'
        u = np.array([l.uv[:] for l in O['Contenedor'+q].data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
for k in (0, 1, 2):
    t, _, p = leer(f'{VAGON}fuente/salida/Renfe_MMC3_LOD{k}.glb'); a, b = t+3*n20[k], t+n20[k]+n40[k]; print(f'LOD{k}: MMC3 con tres de 20 pies {a}, con uno de 40 y uno de 20 {b}, tope {TOPE[k]}'); assert max(a, b) <= TOPE[k], 'demasiados triangulos'
    # cada cantonera (2,259 m a lo ancho; 5,853 y 11,985 a lo largo) tiene debajo una clavija
    cl = p[p[:, 2] > fv['altura_apoyo_m']+.05]
    for c, l in ((-6.096, 5.853), (0, 5.853), (6.096, 5.853), (-3.048, 11.985), (3.048, 11.985)):
        for s in (1, -1):
            for e in (1, -1): r = np.hypot(cl[:, 0]-s*1.1295, cl[:, 1]-c-e*l/2).min(); assert r < .06, f'sin clavija en y = {c+e*l/2:.3f} ({r:.3f})'
assert fv['largo_util_m'] >= 3*6.096-.01 and 6.096*1.5+.05 < fv['longitud_m']/2, 'no caben a lo largo'
print('CORRECTO')
