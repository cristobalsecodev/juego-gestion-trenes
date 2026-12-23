"""Reimporta los GLB y comprueba medidas, piezas, animacion y que la franja del nombre vaya a ras. Falla si algo no cuadra."""
import bpy, os, sys
from mathutils import Vector as V
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (120000, 40000, 9000); TOPES, ANCHO, PIV, EMP, RR, ALTO = 19.92, 3.040, 11.0, 3.20, .575, 3.45          # ficha de Renfe
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_354_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    dim = lambda c, i: c[i][1]-c[i][0]; tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim(tot, 1):.3f} m entre topes, caja {dim(cj, 0):.3f} x {dim(cj, 1):.2f} m y {cj[2][1]:.2f} m de alto, pestana {tot[2][0]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Renfe_354_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k], 'demasiados triangulos'
    assert abs(dim(tot, 1)-TOPES) < .01 and abs(cj[2][1]-ALTO) < .01 and abs(dim(cj, 0)-ANCHO) < .001 and abs(dim(cj, 1)-18.82) < .001 and tot[2][1] < ALTO+.08 and dim(tot, 0) < ANCHO+.14 and abs(tot[2][0]+.0285) < (.01, .01, .02)[k], 'medidas'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert all(abs(p.y-y) < .001 and abs(p.x) < .001 for p, y in zip(b, (-PIV/2, PIV/2))), 'pivotes'
    for i in range(1, 5): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+1)//2}{q}' and abs(e.matrix_world.translation.z-RR) < .001 and abs(abs(e.location.y)-EMP/2) < .001, 'ejes'
    ys = [O[f'Eje_{i}{q}'].matrix_world.translation.y for i in range(1, 5)]; assert ys == sorted(ys), 'orden de los ejes'
    assert pistas == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
    # la franja azul es pintura: en ella solo sobresalen los cajetines de los faros
    dg = bpy.context.evaluated_depsgraph_get(); toca = lambda x, z, e: (lambda h: (h[1].y, h[4].name))(bpy.context.scene.ray_cast(dg, V((x*e, e*12, z)), V((0, -e, 0))))
    for e in (1, -1):
        for x in (-.8, -.5, -.2, 0, .2, .5, .8):
            (a, na), (c, _), (d, _) = (toca(x, z, e) for z in (1.59, 1.42, 1.76)); assert na == 'Caja'+q and abs(a-c) < .004 and abs(a-d) < .004, f'la franja del nombre no va a ras en x = {x}: {a:.3f}, {c:.3f}, {d:.3f}'
        for x in (-1.1, 1.1): assert abs(toca(x, 1.47, e)[0])-abs(toca(x, 1.42, e)[0]) > .08, 'cajetin del faro'
print('CORRECTO')
