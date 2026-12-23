"""Reimporta los GLB y comprueba medidas, piezas, pantografos y animaciones. Falla si algo no cuadra."""
import bpy, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (120000, 40000, 9000); TOPES, ANCHO, PIV, EMP, RR = 18.932, 3.055, 9.47, 2.30, .625      # publicadas, salvo EMP (entre ejes seguidos), medida en las fotos de fabrica
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_276_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    dim = lambda c, i: c[i][1]-c[i][0]; tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim(tot, 1):.3f} m entre topes, caja {dim(cj, 0):.2f} x {dim(cj, 1):.2f} m y techo a {cj[2][1]:.2f} m, pestana {tot[2][0]:.3f}, mesillas {[round(cota[f"Panto_{i}_mesilla{q}"][2][1], 2) for i in (1, 2)]}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Renfe_276_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k], 'demasiados triangulos'
    assert abs(dim(tot, 1)-TOPES) < .01 and abs(cj[2][1]-3.597) < .003 and abs(dim(cj, 0)-2.95) < .001 and ANCHO-.02 < dim(cota['Detalles'+q], 0) < ANCHO+.02 and 17.70 < dim(cj, 1) < 17.80 and 4.0 < cota['Detalles'+q][2][1] < 4.12 and abs(tot[2][0]+.0285) < (.01, .01, .02)[k], 'medidas'      # en LOD2 la rueda es un poligono de pocos lados
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert all(abs(p.y-y) < .001 and abs(p.x) < .001 for p, y in zip(b, (-PIV/2, PIV/2))), 'pivotes'
    for i in range(1, 7): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+2)//3}{q}' and abs(e.matrix_world.translation.z-RR) < .001 and min(abs(e.location.y), abs(abs(e.location.y)-EMP)) < .001, 'ejes'
    ys = [O[f'Eje_{i}{q}'].matrix_world.translation.y for i in range(1, 7)]; assert ys == sorted(ys), 'orden de los ejes'
    for i in (1, 2): assert O[f'Pantografo_{i}{q}'].parent.name == 'Renfe_276'+q, 'pantografos'
    z1, z2 = (cota[f'Panto_{i}_mesilla{q}'][2][1] for i in (1, 2)); assert 4.45 < z1 < 4.6 and 5.55 < z2 < 5.75, 'pose de los pantografos'
    if k == 0:
        assert pistas == {'Ruedas_avance', 'Pantografo_1_subir', 'Pantografo_2_subir'}, 'animaciones'
        # al subir, la mesilla debe moverse en vertical y quedar horizontal
        ob = [o for o in O if o.name.startswith('Panto_1_') and o.animation_data]; h = O['Panto_1_mesilla']; ys = []; zs = []
        for o in O:
            if o.animation_data:
                o.animation_data.action = None
                for t in o.animation_data.nla_tracks: t.mute = o not in ob; t.is_solo = False
        for f in range(1, 122, 20): bpy.context.scene.frame_set(f); m = h.matrix_world; ys.append(m.translation.y); zs.append(m.translation.z); assert m.to_3x3().col[2].z > .999, 'mesilla inclinada'
        print('  mesilla 1 al subir: z', [round(z, 2) for z in zs], 'deriva', round(max(ys)-min(ys), 4)); assert max(ys)-min(ys) < .02 and zs == sorted(zs) and zs[-1]-zs[0] > 1.1, 'recorrido del pantografo'
# el .blend debe quedar en la misma pose que los GLB
bpy.ops.wm.open_mainfile(filepath=OUT+'/Renfe_276.blend', use_scripts=False, load_ui=False)
for i, z0, z1 in ((1, 4.45, 4.6), (2, 5.55, 5.75)): o = bpy.data.objects[f'Panto_{i}_mesilla']; z = max((o.matrix_world @ v.co).z for v in o.data.vertices); assert z0 < z < z1, f'pose del .blend: {z:.2f}'
print('CORRECTO')
