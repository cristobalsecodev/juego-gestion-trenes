"""Reimporta los GLB de la maquina y del tender y comprueba medidas, piezas y animaciones. Falla si algo no cuadra."""
import bpy, os, json, math; from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = AQUI+'/salida'; F = json.load(open(AQUI+'/../../../../datos/locomotoras/renfe_151f.json', encoding='utf-8'))
DM, BT, TE = [3.20, 5.18, 6.94, 8.68, 10.40], 13.50, (15.98, 17.78, 20.40, 22.20); OM, OT, ENG, R, RB, RT, C = 6.80, 19.09, 14.92, .78, .45, .52, .375          # publicados: 7,20 de empate acoplado, 13,50 de maquina, 22,20 en total, ruedas de 1,56 y carrera de 750
MAX = {'Maquina': (120000, 40000, 9000), 'Tender': (70000, 22000, 6000)}; PCO, BCO, RAD, EXC, L, BUN = (4.86, 1.42), .42, 2.0, (.19, -.06), .96, .34; BEX = math.hypot(DM[2]+.10-PCO[0], R-PCO[1]+BCO); frente = cola = 0
for veh, k in [(v, k) for v in MAX for k in (0, 1, 2)]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_151F_{veh}_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; org = OM if veh == 'Maquina' else OT; Y = lambda o: O[o+q].matrix_world.translation.y+org; Z = lambda o: O[o+q].matrix_world.translation.z
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; pis = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'{veh} LOD{k}: {n} triangulos, de {tot[1][0]+org:.3f} a {tot[1][1]+org:.3f} m del primer eje, {tot[0][1]-tot[0][0]:.3f} de ancho, {tot[2][1]:.3f} de alto, pestana {tot[2][0]:.3f}, {os.path.getsize(f"{OUT}/Renfe_151F_{veh}_LOD{k}.glb")/1e6:.1f} MB, {sorted(pis)}')
    assert n <= MAX[veh][k], 'demasiados triangulos'; assert abs(tot[2][0]+.03) < (.005, .005, .03)[k] and tot[0][1]-tot[0][0] < 3.30, 'pestana o anchura'
    if veh == 'Maquina':
        frente = tot[1][0]+org; ru = [('Eje_1', 0), *((f'Eje_{2+i}', d) for i, d in enumerate(DM)), ('Eje_7', BT)]; assert abs(tot[2][1]-4.436) < .002, 'alto'
        assert O['Eje_1'+q].parent.name == 'Bogie_1'+q and O['Eje_7'+q].parent.name == 'Bogie_2'+q and all(O[f'Eje_{i}{q}'].parent.name == 'Renfe_151F_Maquina'+q and abs(Z(f'Eje_{i}')-R) < .001 for i in range(2, 7)), 'jerarquia'
        assert abs(Z('Eje_1')-RB) < .001 and abs(Z('Eje_7')-RT) < .001 and abs(Y('Enganche_1')-frente) < .002 and abs(Y('Enganche_2')-ENG) < .001, 'ruedas libres o enganches'; assert pis == ({'Ruedas_avance', 'Ruedas_libres_avance'} if k == 0 else set()), 'animaciones'
        assert abs(DM[-1]-DM[0]-F['distancia_pivotes_m']) < .001 and all(abs(Y(f'Bogie_{i+1}')-OM-b) < .001 for i, b in enumerate(F['bogies_m'])) and abs(-O['Enganche_1'+q].matrix_world.translation.y-F['enganche_1_m']) < .002 and abs(ENG-OM-F['enganche_2_m']) < .001, 'ficha'
    else:
        ru = [(f'Eje_{i+1}', d) for i, d in enumerate(TE)]; cola = tot[1][1]+org; assert abs(cola-frente-F['longitud_m']) < .005, 'largo total'; assert abs(Y('Enganche_1')-ENG) < .001 and abs(Y('Enganche_2')-cola) < .002 and abs(Y('Bogie_1')+Y('Bogie_2')-2*OT) < .001 and abs(Y('Bogie_2')-Y('Bogie_1')-F['tender']['distancia_pivotes_m']) < .001 and pis == ({'Ruedas_avance'} if k == 0 else set()), 'tender'
    assert all(abs(Y(e)-y) < .001 for e, y in ru), 'posicion de los ejes'
    if veh == 'Maquina' and k == 0:                                     # las articulaciones tienen que coincidir en toda la vuelta
        for o in O:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
        loc = lambda o, y, z: O[o].matrix_world @ V((0, y, z)); peor = 0; cr = {'izq': [], 'der': []}
        for f in range(1, 32):
            bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
            for l, g in (('der', lambda y, z: (y, z)), ('izq', lambda y, z: (-z, y))):          # la izquierda va calada a 90 grados
                par = [(loc('Eje_4', *g(0, -C)), loc('Motriz_'+l, 3.78, 0)), (loc('Motriz_'+l, 0, 0), loc('Cruceta_'+l, 0, 0)), (loc('Eje_4', *g(*EXC)), loc('Excentrica_'+l, BEX, 0)), (loc('Excentrica_'+l, 0, 0), loc('Corredera_'+l, 0, -BCO)), (loc('Radio_'+l, 0, 0), loc('Palanca_'+l, 0, 0)), (loc('Radio_'+l, RAD, 0), loc('Corredera_'+l, 0, -.13)), (loc('Palanca_'+l, 0, -.11), loc('Vastago_'+l, 0, 0)), (loc('Palanca_'+l, 0, -L), loc('Bieleta_'+l, 0, 0)), (loc('Bieleta_'+l, BUN, 0), loc('Cruceta_'+l, .02, -.35))]+[(loc(f'Eje_{2+i}', *g(0, -C)), loc('Acople_'+l, d-DM[0], 0)) for i, d in enumerate(DM)]
                d = [math.hypot(a.y-b.y, a.z-b.z) for a, b in par]; peor = max(peor, *d); assert max(d) < .025, (f, l, [round(x, 3) for x in d]); cr[l].append(O['Cruceta_'+l].matrix_world.translation.y)
        print('  articulaciones: separacion maxima %.1f mm; recorrido de las crucetas %s mm' % (peor*1000, [round((max(c)-min(c))*1000) for c in cr.values()])); assert all(abs(max(c)-min(c)-2*C) < .006 for c in cr.values()), 'carrera'
print(f'conjunto: {cola-frente:.3f} m entre topes'); print('CORRECTO')
