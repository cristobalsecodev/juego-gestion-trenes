"""Reimporta los GLB y comprueba medidas, piezas, animaciones, volumen y vaciado. Falla si algo no cuadra con la ficha de Renfe."""
import bpy, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from modelo import ancho, Lt, lomo, Y0, Y1, YC, DESC_Z, LC
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (70000, 22000, 6000)
z = np.linspace(.72, 4.14, 2001); vol = np.trapezoid([4*ancho(a)*(Lt(a)-lomo(a)) for a in z], z); print(f'volumen interior {vol:.1f} m3'); assert abs(vol-75) < 4, 'volumen'
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_TT5_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; lo = np.full(3, 9e9); hi = -lo; alto = 0
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = np.array([o.matrix_world @ v.co for v in o.data.vertices]); lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
        if o.name == 'Tapa'+q: alto = p[:, 2].max()
    d = hi-lo; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {d[0]:.2f} x {d[1]:.2f} m, tapa a {alto:.2f} m, maxima {hi[2]:.2f} m, pestana {lo[2]:.3f}, materiales {[m.name for m in bpy.data.materials]}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{OUT}/Renfe_TT5_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k] and abs(d[1]-14.16) < .01 and abs(lo[1]+hi[1]) < .01 and abs(alto-4.25) < .02 and hi[2] < 4.27 and 3.08 < d[0] < 3.14 and -.04 < lo[2] < 0, 'medidas o triangulos fuera de rango'
    assert O['Renfe_TT5'+q].parent is None and all(O[a+q].parent == O['Renfe_TT5'+q] for a in ('Caja', 'Detalles', 'Tapa', 'Carga', 'Bogie_1', 'Bogie_2')), 'jerarquia'
    piv = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((piv[1]-piv[0]).length-8.87) < .001 and piv[0].y < 0, 'pivotes'
    ej = [O[f'Eje_{i}{q}'] for i in range(1, 5)]; ys = [e.matrix_world.translation.y for e in ej]; assert [e.parent.name for e in ej] == [f'Bogie_{i}{q}' for i in (1, 1, 2, 2)] and ys == sorted(ys) and all(abs(e.matrix_world.translation.z-.46) < .001 for e in ej), 'ejes'
    kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[m].data]) for m in (0, 'Vaciado')]
    for f in np.linspace(0, 1, 11):                    # el grano no debe asomar por la chapa mientras baja
        for x, y, zz in a*(1-f)+b*f: assert abs(x) < ancho(zz) and abs(y) < Lt(zz) and (abs(y) > lomo(zz)-.02 or zz > 1.8), f'el grano sale de la tolva ({f:.1f}: {x:.2f} {y:.2f} {zz:.2f})'
    assert a[:, 2].max() < 4.06 and b[:, 2].max() < 1.81, 'altura del grano'
    if k == 0:
        assert {'Ruedas_avance', 'Tapa_abrir'} <= pistas, 'faltan animaciones'; t = O['Tapa']; t.rotation_mode = 'XYZ'; t.rotation_euler[1] = -math.radians(115); bpy.context.view_layer.update()
        p = np.array([t.matrix_world @ v.co for v in t.data.vertices]); assert p[:, 0].max() < -.22 and all(zz > np.interp(-x, (.30, 1.07, 1.46), (4.14, 4.06, 3.64))-.03 for x, _, zz in p), 'la tapa abierta estorba o se clava en el techo'
print('CORRECTO')
