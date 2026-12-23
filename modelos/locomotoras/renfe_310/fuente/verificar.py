"""Reimporta los GLB y comprueba medidas, piezas, triangulos y animacion. Falla si algo no cuadra. Uso: python verificar.py [niveles]"""
import bpy, os, sys, json
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'
MAX = (120000, 40000, 9000); TOPES, TEST, ALTO, ANCHO, PIV, EMP, RR = 13.77, 12.55, 4.305, 3.085, 6.95, 2.438, .5335      # manual de Renfe; topes, del plano
f = json.load(open(AQUI+'/../../../../datos/locomotoras/renfe_310.json')); assert (f['longitud_m'], f['distancia_pivotes_m'], f['radio_rueda_m']) == (TOPES, PIV, RR), 'la ficha no coincide'
for k in [int(a) for a in sys.argv[1:]] or (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_310_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; malas = 0
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
        malas += sum(t.area < 1e-10 for t in o.data.loop_triangles); u = [c for l in o.data.uv_layers[0].data for c in l.uv]; assert min(u) > -.001 and max(u) < 1.001, 'UV fuera de la textura'
    dim = lambda c, i: c[i][1]-c[i][0]; tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; cj = cota['Caja'+q]
    pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos ({malas} sin area), {dim(tot, 1):.3f} m entre topes, ancho total {dim(tot, 0):.3f}, caja {dim(cj, 0):.3f} de ancho, punto mas alto {tot[2][1]:.3f}, pestana {tot[2][0]:.3f}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {sorted(pistas)}, {os.path.getsize(f"{OUT}/Renfe_310_LOD{k}.glb")/1e6:.1f} MB')
    assert set(o.name for o in O if not o.name.startswith('Ico')) == {a+q for a in ['Renfe_310', 'Caja', 'Detalles', 'Cristales', 'Bogie_1', 'Bogie_2', 'Enganche_1', 'Enganche_2']+[f'Eje_{i}' for i in range(1, 5)]}, 'piezas'
    assert n <= MAX[k] and malas == 0, 'triangulos'
    # el ancho de la cabina se mide en la chapa: los retrovisores y la bisagras sobresalen
    lado = max(abs((O['Caja'+q].matrix_world @ O['Caja'+q].data.vertices[i].co).x) for p in O['Caja'+q].data.polygons if p.area > .3 for i in p.vertices)
    assert abs(dim(tot, 1)-TOPES) < .002 and abs(tot[2][1]-ALTO) < .015 and abs(2*lado-ANCHO) < .005 and abs(tot[2][0]+.028) < (.005, .01, .03)[k], f'medidas: {2*lado:.3f}'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((b[1]-b[0]).length-PIV) < .001 and b[0].y < b[1].y, 'pivotes'
    for i in range(1, 5):
        e = O[f'Eje_{i}{q}']; t = e.matrix_world.translation; y = (-1 if i < 3 else 1)*PIV/2+(-1 if i % 2 else 1)*EMP/2; assert e.parent.name == f'Bogie_{(i+1)//2}{q}' and abs(t.z-RR) < .001 and abs(t.y-y) < .001, f'eje {i}: {t}'
    for i, s in ((1, -1), (2, 1)): t = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(t.y-s*TOPES/2) < .001 and abs(t.x) < .001, 'enganches'
    assert pistas == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
print('CORRECTO')
