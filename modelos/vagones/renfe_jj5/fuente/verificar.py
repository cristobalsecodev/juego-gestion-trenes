"""Comprueba los GLB de la JJ5 contra su ficha, que el toldo cerrado cubra las cunas, que se recoja sin tocar las bobinas y que deje abiertos 10 m."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; SAL = AQUI+'/salida'
pl.verificar('Renfe_JJ5', 'renfe_jj5', SAL, (60000, 18500, 5300), 3.13, m.ALTO, ('Caja', 'Detalles', 'Toldo'), apoyo='altura_apoyo_m', extra={'Toldo_abrir'})
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SAL}/Renfe_JJ5_LOD{k}.glb'); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; kb = O['Toldo'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[i].data]) for i in (0, 'Recogido')]
    assert a[:, 1].min() < -5.2 and a[:, 1].max() > 5.2 and np.isfinite(b).all(), 'el toldo cerrado no llega a los testeros'
    ab = m.INTERIOR/2-.18-b[:, 1].max(); print(f'LOD{k}: recogido deja {ab:.2f} m'); assert ab > m.ABRE-.05 and b[:, 1].min() > -5.56, 'abertura'
    for f in np.linspace(0, 1, 6):                               # ningun punto entra en el hueco de las bobinas: 2,43 m de ancho y, en el centro, 2,70 m de diametro
        p = a*(1-f)+b*f; t = (np.abs(p[:, 0]) < 1.215) & (p[:, 2] < 3.75); assert not t.any(), f'el toldo toca la carga: {p[t][0]}'
print('CORRECTO')
