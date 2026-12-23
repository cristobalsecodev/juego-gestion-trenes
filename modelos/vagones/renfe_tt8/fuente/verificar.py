"""Comprueba los GLB de la TT8 contra su ficha: medidas, piezas, volumen, que el grano no se salga del tanque al vaciarse y que la tapa abra libre."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; T = m.T; SAL = AQUI+'/salida'
z = np.linspace(1.2, 4.14, 500); vol = sum(np.trapezoid(np.where(z > m.fondo(y), 2*np.sqrt(np.maximum(0, T.radio(y)**2-(z-T.z0)**2)), 0), z) for y in np.arange(-7.68, 7.68, .02)+.01)*.02; print(f'volumen interior {vol:.1f} m3'); assert abs(vol-88) < 4, 'volumen'
pl.verificar('Renfe_TT8', 'renfe_tt8', SAL, (70000, 22000, 6000), (3.05, 3.05, 2.94), m.ALTO, ('Caja', 'Detalles', 'Tapa'), suelta=False, extra={'Tapa_abrir'}, repite=True)
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SAL}/Renfe_TT8_LOD{k}.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[n].data]) for n in (0, 'Vaciado')]
    for f in np.linspace(0, 1, 11): p = a*(1-f)+b*f; d = np.hypot(p[:, 0], p[:, 2]-T.z0); assert d.max() < T.R+.035 and np.abs(p[:, 1]).max() < T.L+.02, f'el grano sale del tanque ({f:.1f}: {d.max():.3f})'
    assert 3.7 < a[:, 2].max() < 4.0 and all(zz < m.fondo(y)+1e-3 or zz < 1.21 for _, y, zz in b), 'altura del grano'
    if k == 0:
        t = O['Tapa']
        for f in range(1, 47, 5): pl.posar(t, 'Tapa_abrir', f); p = np.array([t.matrix_world @ v.co for v in t.data.vertices]); assert np.hypot(p[:, 0], p[:, 2]-T.z0).min() > T.R-.02, 'la tapa se clava en el tanque'
        assert p[:, 0].max() < -m.BOCA_A/2, 'abierta, tapa la boca'
print('CORRECTO')
