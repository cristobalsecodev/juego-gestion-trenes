"""Comprueba los GLB del JJ2 contra su ficha: medidas, piezas, interior y recorrido de las puertas."""
import os, sys, json, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl
P = [f'Puertas_{l}_{n}' for l in ('izq', 'der') for n in (1, 2)]; f = json.load(open(f'{pl.co.RAIZ}/../datos/vagones/renfe_jj2.json')); assert abs(m.ANCHO-f['ancho_util_m'])+abs(m.LARGO-f['largo_util_m']) < 1e-6
pl.verificar('Renfe_JJ2', 'renfe_jj2', AQUI+'/salida', (70000, 22000, 6000), 3.10, 4.10, lambda k: ('Caja', 'Detalles', *(P if k < 2 else ())), extra={p+'_abrir' for p in P})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQUI+'/salida/Renfe_JJ2_LOD0.glb'); O = bpy.data.objects; sc = bpy.context.scene
def caja(n): o = O[n]; return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def rayo(o, d): h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d); return h[1], h[4].name if h[0] else None
for o in O:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = True
fijo = {n: caja(n) for n in P}; assert fijo['Puertas_izq_1'][:, 0].min() > 0 > fijo['Puertas_der_1'][:, 0].max() and fijo['Puertas_izq_1'][:, 1].max() < 0 < fijo['Puertas_izq_2'][:, 1].min(), 'lados de las puertas'
for p in P:                                              # abierta, se ve el fondo de la caja y no toca a su vecina
    s, e = (1 if 'izq' in p else -1), (-1 if p[-1] == '1' else 1); tr = next(t for t in O[p].animation_data.nla_tracks if t.name.startswith(p)); tr.mute = False; tr.is_solo = True; sc.frame_set(91); bpy.context.view_layer.update(); a = caja(p); d = (a-fijo[p]).mean(0); v = fijo[p[:-1]+('2' if p[-1] == '1' else '1')]
    assert abs(d[0]-s*m.SALE) < .002 and abs(d[1]+e*m.CORRE) < .002 and (np.abs(a[:, 0]).min() > np.abs(v[:, 0]).max()+.01), f'recorrido {p}: {d}'
    libre = [y for y in np.arange(.10, 9.98, .02) if rayo((s*5, e*y, 2.2), (-s, 0, 0))[1] != p and abs(rayo((s*5, e*y, 2.2), (-s, 0, 0))[0].x) < 1.45 and rayo((s*5, e*y, 2.2), (-s, 0, 0))[0].x*s < 0]; print(p, 'hueco', round(libre[-1]-libre[0]+.02, 2)); assert libre[-1]-libre[0]+.04 >= f['ancho_puerta_m'], 'hueco de la puerta'
    zs = [z for z in np.arange(1.0, 3.7, .02) if rayo((s*5, e*5, z), (-s, 0, 0))[0].x*s < 0]; assert zs[-1]-zs[0] > f['alto_puerta_m'], 'alto del hueco'; tr.is_solo = False; tr.mute = True; O[p].location = (0, 0, 0); sc.frame_set(1); bpy.context.view_layer.update()
print('CORRECTO')
