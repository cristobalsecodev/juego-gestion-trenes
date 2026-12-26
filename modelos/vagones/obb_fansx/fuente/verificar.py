"""Comprueba los GLB de la Fans-x contra su ficha: medidas, piezas, volumen, que el mineral no se salga y que la cuba vuelque sin clavarse en el bastidor."""
import os, sys, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl; from mathutils.bvhtree import BVHTree; V = pl.V; SAL = AQUI+'/salida'
z = np.linspace(m.PISO, 3.60, 400); D = np.array(m.DEN); v = np.trapezoid([(np.interp(a, D[:, 0], D[:, 1])-np.interp(a, D[:, 0], D[:, 3]))*2*np.interp(a, D[:, 0], D[:, 2]) for a in z], z); print(f'volumen a ras {v:.1f} m3'); assert abs(v-40) < 2, 'volumen'
T = pl.verificar('OBB_Fansx', 'obb_fansx', SAL, (70000, 22000, 6000), (3.03, 3.03, 2.92), 3.63, ('Caja', 'Bielas', 'Detalles'), suelta=False, extra={'Caja_abrir'}, repite=True)
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SAL}/OBB_Fansx_LOD{k}.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; assert O['Costado'+q].parent == O['Caja'+q], 'el costado cuelga de la cuba'
    kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[n].data]) for n in (0, 'Vaciado')]
    for t in np.linspace(0, 1, 6): p = a*(1-t)+b*t; h = p[:, 2] < 3.55; assert (p[h, 0] < np.interp(p[h, 2], D[:, 0], D[:, 1])+.03).all() and p[:, 0].min() > -1.40 and np.abs(p[:, 1]).max() < 4.66, 'el mineral se sale'
    assert 3.6 < a[:, 2].max() < 3.95 and b[:, 2].max() < m.PISO+.012, 'altura del mineral'
def arbol(ns): vs, fs = [], []; [(fs.extend([[len(vs)+i for i in p.vertices] for p in O[n].data.polygons]), vs.extend([O[n].matrix_world @ w.co for w in O[n].data.vertices])) for n in ns]; return BVHTree.FromPolygons(vs, fs), vs
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{SAL}/OBB_Fansx_LOD0.glb'); O = bpy.data.objects
for f in range(1, 92, 15):
    for n in ('Caja', 'Costado', 'Bielas', 'Carga'): pl.posar(O[n], 'Caja_abrir', f)
    fijo, _ = arbol(['Detalles', 'Bogie_1', 'Bogie_2']); c, vs = arbol(['Costado']); assert not c.overlap(fijo), f'el costado choca con el bastidor (fotograma {f})'
    c, _ = arbol(['Caja']); h = [vs_ for vs_ in c.overlap(fijo)]; cen = [sum((O['Caja'].matrix_world @ O['Caja'].data.vertices[i].co for i in O['Caja'].data.polygons[a].vertices), V())/len(O['Caja'].data.polygons[a].vertices) for a, _ in h]; assert all(abs(abs(p.x)-.67) < .25 for p in cen), f'la cuba choca con el bastidor (fotograma {f}): {[tuple(round(t, 2) for t in p) for p in cen][:5]}'
    u = O['Bielas'].matrix_world @ (m.LEV-m.ANC); w = O['Costado'].matrix_world @ (m.LEV-m.BIS); assert ((u-w)*1).length < .02, f'la biela se suelta de la palanca ({(u-w).length:.3f})'
x = min(p.x for p in vs); assert x > -3.2, 'volcada, invade la otra via'; print(f'volcada llega a {-x:.2f} m del eje'); print('CORRECTO')
