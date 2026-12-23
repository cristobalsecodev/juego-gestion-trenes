"""Comprueba los GLB de los dos coches contra sus fichas: medidas, piezas, ventanas que dejan ver el interior y enganche de uno con otro."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; V = m.V
for k in m.tx.COCHES:
    m.partes(k); c = m.C; print(k); pl.verificar(c.nombre, '../coches/renfe_'+k.lower(), AQUI+'/salida', (70000, 22000, 6000), (2.96, 2.96, 2.825), 4.06, lambda lv: ('Caja', 'Detalles', *(('Cristales',) if lv < 2 else ())), apoyo=None)          # el ancho incluye los asideros y el alto, los respiraderos
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/{c.nombre}_LOD0.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; sc = bpy.context.scene; O['Cristales'].hide_viewport = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    caja = np.array([v.co for v in O['Caja'].data.vertices]); det = np.array([v.co for v in O['Detalles'].data.vertices]); assert abs(caja[:, 1].max()-13.2) < .01 and abs(det[:, 1].max()-13.2) < .01, 'los burletes y los topes acaban en el mismo plano'
    for s in (1, -1):
        for r, a, t in m.ventanas():
            p = sc.ray_cast(dg, V((s*5, s*r+a*.3, 2.3)), V((-s, 0, 0)))[1]; assert (p.x*s > 1.3) == (t == 'w'), f'ventana {r:.2f}: {p.x:.2f}'
    for x in np.arange(-1.2, 1.21, .1):                                        # el cielo raso no asoma por el techo
        for y in np.arange(-13.0, 13.01, .25): p = sc.ray_cast(dg, V((x, y, 6)), V((0, 0, -1)))[1]; assert p.z > m.zt(x, y)-.03, f'techo en {x:.2f}, {y:.2f}'
print('CORRECTO')
