"""Reimporta los GLB y comprueba medidas y piezas, que cada vehiculo cabe en la MM1 y que las cargas mixtas respetan el tope de triangulos de un vagon."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from modelo import VEHICULOS
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (13500, 6000, 1400); VAGON, MM1 = (70000, 22000, 6000), (46000, 13300, 3300); LARGO, ANCHO, PISO, ALTO = 12.25, 3.20, 1.375, 4.31; HUECO = .35
T = {}; L = {}
for n in VEHICULOS:
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/{n}_LOD{k}.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; t = 0; ps = []
        for o in O:
            if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); t += len(o.data.loop_triangles); ps += [o.matrix_world @ v.co for v in o.data.vertices]
        lo, hi = [[f(p[i] for p in ps) for i in range(3)] for f in (min, max)]; d = [b-a for a, b in zip(lo, hi)]; T[n, k] = t; L[n] = max(L.get(n, 0), d[1])
        print(f'{n} LOD{k}: {t} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.1f} MB')
        assert t <= MAX[k] and d[0] < ANCHO and PISO+hi[2] < ALTO and abs(lo[2]) < (.02, .03, .06)[k], 'medidas o triangulos fuera de rango'
        assert O['Vehiculo'+q].parent.name == n+q and O[n+q].parent is None and (k == 2 or O['Calzos'+q].parent.name == n+q), 'piezas'
for c in [(p, 'Jeep') for p in VEHICULOS if p != 'Jeep']+[('Jeep',)*3]:
    l = sum(L[n] for n in c)+HUECO*(len(c)-1); t = [MM1[k]+sum(T[n, k] for n in c) for k in (0, 1, 2)]; print(' + '.join(c), f'{l:.2f} m', t); assert l < LARGO and all(a <= b for a, b in zip(t, VAGON)), 'la carga no cabe'
print('CORRECTO')
