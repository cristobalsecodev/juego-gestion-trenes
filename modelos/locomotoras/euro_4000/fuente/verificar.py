"""Reimporta los GLB y comprueba medidas, piezas, triangulos, superficie y animacion. Falla si algo no cuadra."""
import bpy, os, sys
OUT = os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (120000, 40000, 9000); TOPES, ALTO, ANCHO, PIV, EMP, RR = 23.02, 4.264, 2.85, 14.0, 3.60, .5335      # medidas publicadas
for k in [int(a) for a in sys.argv[1:]] or (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Euro_4000_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    dim = lambda c, i: c[i][1]-c[i][0]; tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim(tot, 1):.3f} m entre topes, caja {dim(cj, 0):.3f} x {dim(cj, 1):.2f} m, techo de la caja {cj[2][1]:.2f}, punto mas alto {tot[2][1]:.3f}, pestana {tot[2][0]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Euro_4000_LOD{k}.glb")/1e6:.1f} MB')
    assert set(o.name for o in O if not o.name.startswith('Ico')) == {a+q for a in ['Euro_4000', 'Caja', 'Detalles', 'Cristales', 'Bogie_1', 'Bogie_2', 'Enganche_1', 'Enganche_2']+[f'Eje_{i}' for i in range(1, 7)]}, 'piezas'
    assert n <= MAX[k], 'demasiados triangulos'
    # el acanalado y la chapa van dentro de los 2,85 m mas el resalte de los nervios (24 mm por lado; LOD2 no los lleva)
    assert abs(dim(tot, 1)-TOPES) < .002 and abs(tot[2][1]-ALTO) < .01 and abs(dim(cj, 0)-ANCHO-(.048 if k < 2 else 0)) < .003 and abs(tot[2][0]+.028) < (.005, .01, .03)[k], 'medidas'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((b[1]-b[0]).length-PIV) < .001 and b[0].y < b[1].y, 'pivotes'
    ys = []
    for i in range(1, 7): e = O[f'Eje_{i}{q}']; ys.append(e.matrix_world.translation.y); assert e.parent.name == f'Bogie_{(i+2)//3}{q}' and abs(e.matrix_world.translation.z-RR) < .001, 'ejes'
    assert all(abs(y-r) < .001 for y, r in zip(ys, (-8.8, -7, -5.2, 5.2, 7, 8.8))), f'ejes: {ys}'
    for i, s in ((1, -1), (2, 1)): t = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(t.y-s*TOPES/2) < .001, 'enganches'
    assert pistas == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
    # nada de la cabina puede asomar por fuera: a 1,8 m de altura, entre topes y cabina, solo hay testero
    d = O['Detalles'+q]; fuera = [v.co for v in d.data.vertices if 1.75 < (d.matrix_world @ v.co).z < 1.82 and abs((d.matrix_world @ v.co).y) > 10.5 and abs((d.matrix_world @ v.co).x) > 1.25]; assert not fuera, f'piezas que asoman por la esquina: {fuera[:3]}'
print('CORRECTO')
