"""Reimporta los GLB y comprueba medidas, piezas y animacion. Falla si algo no cuadra."""
import bpy, os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (120000, 40000, 9000); TOPES, ANCHO, ALTO, PIV = 19.55, 2.80, 4.233, 11.552          # publicadas
RR, EJES = .508, (-2.554, -.728, 1.433)                                                # medidas en las fotos: radio y ejes respecto al pivote
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_319_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    dim = lambda c, i: c[i][1]-c[i][0]; tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim(tot, 1):.3f} m entre topes, caja {dim(cj, 0):.3f} x {dim(cj, 1):.2f} m, techo a {cj[2][1]:.3f}, alto total {tot[2][1]:.3f}, ancho con espejos {dim(tot, 0):.2f}, pestana {tot[2][0]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Renfe_319_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k], 'demasiados triangulos'
    assert abs(dim(tot, 1)-TOPES) < .01 and abs(dim(cj, 0)-ANCHO) < .001 and abs(tot[2][1]-ALTO) < (.012, .012, .012)[k] and 18.8 < dim(cj, 1) < 18.95 and abs(tot[2][0]+.0285) < (.01, .01, .02)[k], 'medidas'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert all(abs(p.y-y) < .001 and abs(p.x) < .001 for p, y in zip(b, (-PIV/2, PIV/2))), 'pivotes'
    ys = [O[f'Eje_{i}{q}'].matrix_world.translation.y for i in range(1, 7)]; bien = [-PIV/2+e for e in EJES]; assert all(abs(a-c) < .001 for a, c in zip(ys, bien+[-c for c in bien[::-1]])), 'ejes'
    for i in range(1, 7): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+2)//3}{q}' and abs(e.matrix_world.translation.z-RR) < .001, 'ejes y bogies'
    if k == 0: assert pistas == {'Ruedas_avance'}, 'animaciones'
print('CORRECTO')
