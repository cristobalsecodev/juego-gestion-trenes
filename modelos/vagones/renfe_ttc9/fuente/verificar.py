"""Comprueba los GLB de la TTC9 contra su ficha: medidas, piezas, capacidad del deposito, altura de los tubos de descarga y que las tapas abran sin clavarse en nada."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl
v = m.T.volumen(); print(f'deposito: {v:.1f} m3'); assert 67 <= v < 70, 'capacidad del deposito'
pl.verificar('Renfe_TTC9', 'renfe_ttc9', AQUI+'/salida', (70000, 22000, 6000), 2.86, m.ALTO, lambda k: ('Caja', 'Detalles', *(('Tapa_1', 'Tapa_2') if k < 2 else ())), extra={'Tapa_1_abrir', 'Tapa_2_abrir'})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQUI+'/salida/Renfe_TTC9_LOD0.glb'); O = bpy.data.objects
for n in m.BIS:
    t = O[n]
    for f in range(1, 47, 5):
        pl.posar(t, n+'_abrir', f); p = np.array([t.matrix_world @ q.co for q in t.data.vertices]); assert all(np.hypot(p[:, 0], p[:, 2]-m.T.z0) > m.T.R), 'la tapa se clava en el deposito'
    assert p[:, 0].max() < -.2 and p[:, 2].max() < 4.9, 'abierta, estorba'; assert not ((p[:, 0] < -.33) & (p[:, 2] < 4.268)).any(), 'se clava en la pasarela'
print('CORRECTO')
