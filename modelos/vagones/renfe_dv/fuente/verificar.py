"""Comprueba los GLB del furgon DV contra su ficha: medidas, piezas, interior y recorrido de las puertas."""
import os, sys, json, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; P = ['Puertas_izq_1', 'Puertas_der_1']; f = json.load(open(f'{pl.co.RAIZ}/../datos/vagones/renfe_dv.json'))
pl.verificar('Renfe_DV', 'renfe_dv', AQUI+'/salida', (70000, 22000, 6000), (3.11, 3.11, 3.05), 4.01, lambda k: ('Caja', 'Detalles', *(P if k < 2 else ())), extra={p+'_abrir' for p in P})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQUI+'/salida/Renfe_DV_LOD0.glb'); O = bpy.data.objects; sc = bpy.context.scene
def pts(n): o = O[n]; return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def rayo(o, d): h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d); return h[1], h[4].name if h[0] else None
bpy.context.view_layer.update(); assert abs(rayo((.3, .2, 2.5), (0, 0, -1))[0].z-f['altura_piso_m']) < .005, 'piso'
fijo = np.vstack([pts('Caja')])
for p in P:                                              # cerrada tapa el hueco; abierta lo deja libre, sin tocar lo que hay en el costado
    s = 1 if 'izq' in p else -1; c = pts(p); hueco = lambda: [y for y in np.arange(-1.2, 1.2, .01) if rayo((s*5, y, 2.2), (-s, 0, 0))[0].x*s < 0]; assert not hueco(), 'cerrada, se ve el interior'
    t = fijo[(fijo[:, 0]*s > 1) & (fijo[:, 1] > 1.0) & (fijo[:, 1] < 2.72) & (fijo[:, 2] > 1.2) & (fijo[:, 2] < 3.2)]; assert (t[:, 0]*s).max() < m.XD, f'la puerta roza el costado: {(t[:, 0]*s).max():.3f}'
    pl.posar(O[p], p, 61); d = (pts(p)-c).mean(0); assert abs(d[1]-m.CORRE) < .002 and abs(d[0])+abs(d[2]) < .002, 'recorrido'; h = hueco(); print(p, 'hueco', round(h[-1]-h[0]+.01, 2)); assert h[-1]-h[0] > 1.6; pl.posar(O[p], None, 1)
print('CORRECTO')
