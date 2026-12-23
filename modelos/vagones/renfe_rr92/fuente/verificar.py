"""Comprueba los GLB de la RR92 contra su ficha: medidas, piezas, capacidad del tanque y que la tapa abra sin clavarse en el."""
import os, sys, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl
v = m.T.volumen(); print(f'tanque: {v:.1f} m3'); assert 85 <= v < 89, 'capacidad del tanque'
pl.verificar('Renfe_RR92', 'renfe_rr92', AQUI+'/salida', (70000, 22000, 6000), 2.87, m.ALTO, lambda k: ('Caja', 'Detalles', *(('Tapa',) if k < 2 else ())), extra={'Tapa_abrir'})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQUI+'/salida/Renfe_RR92_LOD0.glb'); t = bpy.data.objects['Tapa']
for f in range(1, 47, 5):
    pl.posar(t, 'Tapa_abrir', f); p = np.array([t.matrix_world @ q.co for q in t.data.vertices]); assert all(np.hypot(p[:, 0], p[:, 2]-m.T.z0) > m.T.R), 'la tapa se clava en el tanque'
assert p[:, 0].max() < -.2 and p[:, 2].max() < 4.9, 'abierta, estorba'; print('CORRECTO')
