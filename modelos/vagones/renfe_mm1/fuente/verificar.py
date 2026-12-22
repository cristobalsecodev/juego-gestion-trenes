"""Reimporta los GLB y comprueba medidas, piezas y animacion. Falla si algo no cuadra con la ficha de Renfe."""
import bpy, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (46000, 13500, 3300)                         # menos que el tope de un vagon: lo que falta es para la carga
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_MM1_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; lo = [9e9]*3; hi = [-9e9]*3
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    d = [h-l for l, h in zip(lo, hi)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, pestana {lo[2]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{OUT}/Renfe_MM1_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k] and abs(d[1]-13.70) < .01 and 3.19 < d[0] < 3.25 and -.04 < lo[2] < 0, 'medidas o triangulos fuera de rango'
    assert O['Renfe_MM1'+q].parent is None and abs(O['Carga'+q].matrix_world.translation.z-1.375) < .001 and O['Carga'+q].type == 'EMPTY', 'nodo de la carga'
    piso = max((O['Caja'+q].matrix_world @ v.co).z for v in O['Caja'+q].data.vertices); assert abs(piso-1.375) < .03, 'altura del piso'
    piv = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((piv[1]-piv[0]).length-7.80) < .001 and piv[0].y < 0, 'pivotes'
    ej = [O[f'Eje_{i}{q}'] for i in range(1, 7)]; assert [e.parent.name for e in ej] == [f'Bogie_{i}{q}' for i in (1, 1, 1, 2, 2, 2)], 'jerarquia de los ejes'
    ys = [e.matrix_world.translation.y for e in ej]; assert ys == sorted(ys) and abs(ys[-1]-ys[0]-10.80) < .001 and all(abs(e.matrix_world.translation.z-.46) < .001 for e in ej), 'ejes'
    if k == 0: assert 'Ruedas_avance' in pistas, 'falta la animacion'
print('CORRECTO')
