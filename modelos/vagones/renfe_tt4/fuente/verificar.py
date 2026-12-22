"""Reimporta los GLB y comprueba medidas, piezas, animacion y vaciado. Falla si algo no cuadra con la ficha."""
import bpy, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from modelo import pared, Lt
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (70000, 22000, 6000)
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_TT4_LOD{k}.glb'); bpy.context.view_layer.update()
    n = 0; lo = [9e9]*3; hi = [-9e9]*3; O = bpy.data.objects; q = f'_LOD{k}' if k else ''
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    d = [h-l for l, h in zip(lo, hi)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, pestana {lo[2]:.3f}, materiales {[m.name for m in bpy.data.materials]}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{OUT}/Renfe_TT4_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k] and abs(d[1]-18.0) < .03 and abs(hi[2]-4.0) < .06 and d[0] < 3.1, 'medidas o triangulos fuera de rango'
    piv = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((piv[1]-piv[0]).length-12.96) < .01, 'pivotes'
    for i in range(1, 5): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+1)//2}{q}' and abs(e.matrix_world.translation.z-.46) < .001, 'ejes'
    kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[n_].data]) for n_ in (0, 'Vaciado')]
    for f in (0, .25, .5, .75, 1):                 # el carbon no debe asomar por las paredes mientras baja
        for x, y, z in a*(1-f)+b*f: assert abs(x) < pared(y, max(z, 1.0)) and abs(y) < max(Lt(z), 4.0), f'el carbon sale de la tolva ({f})'
    if k == 0: assert 'Ruedas_avance' in pistas, 'falta la animacion'
print('CORRECTO')
