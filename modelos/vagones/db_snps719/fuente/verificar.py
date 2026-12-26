"""Comprueba los GLB del Snps 719 contra su ficha: medidas, piezas, teleros y que los troncos quepan entre ellos sin pisarse."""
import os, sys, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; SAL = AQUI+'/salida'
pl.verificar('DB_Snps719', 'db_snps719', SAL, (70000, 22000, 6000), 2*(m.W+m.GT+.012), m.ZT, suelta=False)
assert len(m.TEL) == 16 and abs(m.ZT-m.PISO-2.0) < 1e-6
for M in m.MONTONES:
    A = np.array([c[:3] for c in M]); d = np.hypot(A[:, None, 0]-A[None, :, 0], A[:, None, 1]-A[None, :, 1])-A[:, None, 2]-A[None, :, 2]; np.fill_diagonal(d, 9); s = (np.pi*A[:, 2]**2).sum(); print(f'{len(M)} troncos, {s*m.LT*4*.9:.0f} m3 de madera en las cuatro pilas, hueco minimo {d.min()*1000:.1f} mm'); assert d.min() > -.001, 'troncos que se pisan'; assert .62 < s/((m.ZT+.1-m.PISO)*2*m.XM) < .9, 'monton mal apretado'
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SAL}/DB_Snps719_LOD{k}.glb'); q = f'_LOD{k}' if k else ''; kb = bpy.data.objects['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[n].data]) for n in (0, 'Vaciado')]
    assert np.abs(a[:, 0]).max() < m.W+.012 and np.abs(a[:, 1]).max() < m.LARGO/2 and a[:, 2].min() > m.PISO+.03 and a[:, 2].max() < 3.6 and b[:, 2].max() < m.PISO+.5, 'troncos fuera de los teleros'
print('CORRECTO')
