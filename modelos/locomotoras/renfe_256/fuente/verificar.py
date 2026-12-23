"""Reimporta los GLB y comprueba medidas, piezas y animaciones. Falla si algo no cuadra."""
import bpy, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
MAX = (120000, 40000, 9000); TOPES, ANCHO, ALTO, PIV, EMP, RR = 23.02, 2.90, 4.23, 14.00, 3.60, .55      # longitud, anchura de caja, altura y empate, publicados o rotulados
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_256_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; dim = [b-a for a, b in tot]; cj = cota['Caja'+q]; mes = [cota[f'Panto_{i}_mesilla{q}'][2][1] for i in range(1, 5)]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim[1]:.3f} m entre topes, {dim[0]:.3f} de ancho con las camaras, caja {cj[0][1]-cj[0][0]:.3f} x {cj[1][1]-cj[1][0]:.2f} x {cj[2][1]:.3f}, pantografos {[round(m, 3) for m in mes]}, pestana {tot[2][0]:.3f}, animaciones {sorted(pistas)}')
    assert n <= MAX[k], 'demasiados triangulos'
    assert abs(dim[1]-TOPES) < .002 and abs(tot[1][0]+tot[1][1]) < .002 and abs(cj[0][1]-cj[0][0]-ANCHO) < .001 and abs(dim[0]-3.13) < (.02, .02, .10)[k] and abs(tot[2][0]+.028) < (.01, .01, .02)[k], 'medidas'
    assert all(abs(m-ALTO) < .002 for i, m in enumerate(mes) if i != 2) and mes[2] > 5.2 and all(c[2][1] < ALTO+.002 for m, c in cota.items() if not m.startswith('Panto_3')), 'altura con los pantografos plegados'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert all(abs(p.y-y) < .001 and abs(p.x) < .001 for p, y in zip(b, (-PIV/2, PIV/2))), 'pivotes'
    for i in range(1, 7): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+2)//3}{q}' and abs(e.matrix_world.translation.z-RR) < .001, 'ejes'
    ys = [O[f'Eje_{i}{q}'].matrix_world.translation.y for i in range(1, 7)]; assert all(abs(a-b) < .001 for a, b in zip(ys, [e*PIV/2+u for e in (-1, 1) for u in (-EMP/2, 0, EMP/2)])), 'orden de los ejes'
    for i, e in ((1, -1), (2, 1)): p = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(p.y-e*TOPES/2) < .001 and abs(p.z-1.05) < .001, 'enganches'
    assert pistas == ({'Ruedas_avance', *(f'Pantografo_{i}_subir' for i in range(1, 5))} if k == 0 else set()), 'animaciones'
print('CORRECTO')
