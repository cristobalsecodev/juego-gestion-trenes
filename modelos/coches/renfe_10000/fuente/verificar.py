"""Comprueba los GLB de los coches contra sus fichas: medidas, piezas, puertas que se abren y ventanas que dejan ver el interior. Uso: python verificar.py [coche...]"""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; V = m.V
for k in sys.argv[1:] or m.tx.COCHES:
    m.partes(k); c = m.C; print(k); pl.verificar(c.nombre, '../coches/renfe_'+k.lower(), AQUI+'/salida', (70000, 22000, 6000), (2.95, 2.95, 2.882), 4.078, lambda lv: ('Caja', 'Detalles', *(('Cristales', *m.HOJAS) if lv < 2 else ())), apoyo=None, extra={'Puertas_izq_abrir', 'Puertas_der_abrir'})          # el ancho incluye el mando de las puertas y el alto, las tomas del techo
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/{c.nombre}_LOD0.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; sc = bpy.context.scene
    for n, (s, e) in m.HOJAS.items():
        q = lambda: np.array([O[n].matrix_world @ v.co for v in O[n].data.vertices]); a = q(); pl.posar(O[n], n[:-2]+'_abrir', 61); b = q(); assert abs((b-a)[:, 1].mean()+e*m.CORRE) < .01 and abs((b-a)[:, 0].mean()-s*.075) < .005 and np.abs(b[:, 1]).max() < m.PU[0]+.02, 'recorrido de las puertas'
        h = sc.ray_cast((bpy.context.view_layer.update(), bpy.context.evaluated_depsgraph_get())[1], V((s*5, e*m.PC, 2.0)), V((-s, 0, 0)))[1]; assert h.x*s < 1.2, 'la puerta abierta deja paso'; pl.posar(O[n], None, 1)
    O['Cristales'].hide_viewport = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in ('Caja', 'Detalles'): y = np.array([v.co for v in O[o].data.vertices])[:, 1]; assert abs(y.max()-13.2) < .012, 'burletes y topes, en el mismo plano'
    for s in (1, -1):
        for r, a, t in c.ventanas(): p = sc.ray_cast(dg, V((s*5, s*r+a*.3, 2.3)), V((-s, 0, 0)))[1]; assert (p.x*s > 1.35) == (t == 'w'), f'ventana {r:.2f}: {p.x:.2f}'
    for x in np.arange(-1.2, 1.21, .1):                                        # el cielo raso no asoma por el techo
        for y in np.arange(-12.9, 12.91, .3): p = sc.ray_cast(dg, V((x, y, 6)), V((0, 0, -1)))[1]; assert p.z > m.zt(x, y)-.04, f'techo en {x:.2f}, {y:.2f}'
print('CORRECTO')
