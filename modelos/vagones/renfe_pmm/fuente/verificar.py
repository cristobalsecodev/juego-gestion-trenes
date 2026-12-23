"""Reimporta los GLB y comprueba medidas, piezas y animacion. Falla si algo no cuadra con la ficha."""
import bpy, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'; f = json.load(open(AQUI+'/../../../../datos/vagones/renfe_pmm.json')); PISO = f['altura_piso_m']
MAX = (43000, 12700, 3450)                         # menos que el tope de un vagon: lo que falta es para la carga
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_PMM_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; lo = [9e9]*3; hi = [-9e9]*3
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    d = [h-l for l, h in zip(lo, hi)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, pestana {lo[2]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{OUT}/Renfe_PMM_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k] and abs(d[1]-f['longitud_m']) < .01 and 2.94 < d[0] < 3.02 and -.04 < lo[2] < 0 and abs(hi[2]-PISO-.52) < .01, 'medidas o triangulos fuera de rango'
    assert O['Renfe_PMM'+q].parent is None and abs(O['Carga'+q].matrix_world.translation.z-PISO) < .001 and O['Carga'+q].type == 'EMPTY', 'nodo de la carga'
    piso = max((O['Caja'+q].matrix_world @ v.co).z for v in O['Caja'+q].data.vertices); assert abs(piso-PISO) < .01, 'altura del piso'
    piv = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((piv[1]-piv[0]).length-f['distancia_pivotes_m']) < .001 and piv[0].y < 0, 'pivotes'
    ej = [O[f'Eje_{i}{q}'] for i in range(1, 5)]; assert [e.parent.name for e in ej] == [f'Bogie_{i}{q}' for i in (1, 1, 2, 2)], 'jerarquia de los ejes'
    ys = [e.matrix_world.translation.y for e in ej]; assert ys == sorted(ys) and abs(ys[-1]-ys[0]-9.06) < .001 and all(abs(e.matrix_world.translation.z-f['radio_rueda_m']) < .001 for e in ej), 'ejes'
    if k == 0: assert 'Ruedas_avance' in pistas, 'falta la animacion'
print('CORRECTO')
