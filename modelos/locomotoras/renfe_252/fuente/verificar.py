"""Reimporta los GLB y comprueba medidas, piezas, pantografos, logotipos y animaciones. Falla si algo no cuadra."""
import bpy, os, sys
import numpy as np
from mathutils import Vector as V
from mathutils.geometry import barycentric_transform
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import texturas as tx
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (120000, 40000, 9000); TOPES, PIV, EMP, RR = 20.38, 10.50, 3.00, .625      # plano y ficha de Via Libre
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_252_LOD{k}.glb'); bpy.context.view_layer.update()
    # el importador puede añadir un sufijo (_d, .001) a los nombres repetidos: se comparan sin el
    O = {}
    for o in bpy.data.objects: O[o.name.split('.')[0].removesuffix('_d')] = o
    q = f'_LOD{k}' if k else ''; n = 0; cota = {}
    for nom, o in O.items():
        if o.type != 'MESH' or nom.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[nom] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; dim = [b-a for a, b in tot]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O.values() if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {dim[1]:.3f} m entre topes, ancho {dim[0]:.3f} m (caja {cj[0][1]-cj[0][0]:.3f}), pestana {tot[2][0]:.3f}, mesillas {[round(cota[f"Panto_{i}_mesilla{q}"][2][1], 2) for i in (1, 2)]}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Renfe_252_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k], 'demasiados triangulos'
    assert abs(dim[1]-TOPES) < .02 and abs(cj[0][1]-cj[0][0]-3.0) < .02 and abs(tot[2][0]+.028) < (.01, .01, .02)[k], 'medidas'
    for i, y in ((1, -PIV/2), (2, PIV/2)): p = O[f'Bogie_{i}{q}'].matrix_world.translation; assert abs(p.x) < .001 and abs(p.y-y) < .001, 'pivotes'
    for i in range(1, 5): e = O[f'Eje_{i}{q}']; assert e.parent == O[f'Bogie_{(i+1)//2}{q}'] and abs(e.matrix_world.translation.z-RR) < .001 and abs(abs(e.location.y)-EMP/2) < .001, 'ejes'
    ys = [O[f'Eje_{i}{q}'].matrix_world.translation.y for i in range(1, 5)]; assert ys == sorted(ys), 'orden de los ejes'
    if k == 0: assert pistas == {'Ruedas_avance', 'Pantografo_1_subir', 'Pantografo_2_subir'}, 'animaciones'
    # rotulos y logotipo del costado: en cada punto de una rejilla, la caja debe enseñar la zona de textura que le toca
    ca = O['Caja'+q]; mi = ca.matrix_world.inverted(); uv = ca.data.uv_layers.active.data; peor = 0
    for s in (1, -1):
        for u in np.linspace(-6.4, 6.4, 65):
            for z in (1.12, 1.42, 1.7, 2.05, 2.35, 2.65, 2.95, 3.1):
                if min(abs(abs(u)-2.36)+abs(z-1.337), 9) < .2 or abs(u) < .01: continue          # huecos de izado y costura
                ok, p, _, i = ca.ray_cast(mi @ V((3*s, u*s, z)), mi.to_3x3() @ V((-s, 0, 0))); assert ok, 'hueco en el costado'
                f = ca.data.polygons[i]; P = [ca.data.vertices[v].co for v in f.vertices]; t = barycentric_transform(p, *P, *[uv[l].uv.to_3d() for l in f.loop_indices]); w = tx.uv_side(u, z)
                peor = max(peor, abs(t.x-w[0])*tx.N/tx.K, abs(t.y-w[1])*tx.N/tx.K)
    print(f'  textura del costado: desvio maximo {peor*1000:.1f} mm'); assert peor < .012, 'rotulos del costado deformados'
print('CORRECTO')
