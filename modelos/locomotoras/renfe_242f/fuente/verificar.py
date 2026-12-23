"""Reimporta los GLB de la maquina y del tender y comprueba medidas, piezas y animaciones. Falla si algo no cuadra."""
import bpy, os, sys, math
from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
OM, OT, ENG = 7.425, 19.97, 15.95                                       # origenes de cada vehiculo y punto de enganche, en distancia al primer eje
MAX = {'Maquina': (120000, 40000, 9000), 'Tender': (70000, 22000, 6000)}; LARGO, LOCO, EMPATE, ALTO, RUEDA, CARRERA = 26.83, 17.48, 22.93, 4.436, .95, .710      # publicados
NIV = [('Maquina', k) for k in (0, 1, 2)]+[('Tender', k) for k in (0, 1, 2)]; frente = cola = 0
for veh, k in NIV:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_242F_{veh}_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; org = OM if veh == 'Maquina' else OT; Y = lambda o: O[o+q].matrix_world.translation.y+org; Z = lambda o: O[o+q].matrix_world.translation.z
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'{veh} LOD{k}: {n} triangulos, de {tot[1][0]+org:.3f} a {tot[1][1]+org:.3f} m del primer eje, {tot[0][1]-tot[0][0]:.3f} de ancho, {tot[2][1]:.3f} de alto, pestana {tot[2][0]:.3f}, animaciones {sorted(pistas)}')
    assert n <= MAX[veh][k], 'demasiados triangulos'; assert abs(tot[2][0]+.03) < (.005, .005, .03)[k] and tot[0][1]-tot[0][0] < 3.30, 'pestana o anchura'
    if veh == 'Maquina':
        frente = tot[1][0]+org; ruedas = [('Eje_1', 0), ('Eje_2', 2.36), *((f'Eje_{3+i}', 4.15+2.183*i) for i in range(4)), ('Eje_7', 13.36), ('Eje_8', 14.83)]
        assert abs(cota['Caja'+q][1][1]+org-frente-LOCO) < .20 and abs(tot[2][1]-ALTO) < .002, 'largo o alto'
        assert all(O[a+q].parent.name == b+q for a, b in (('Eje_1', 'Bogie_1'), ('Eje_2', 'Bogie_1'), ('Eje_3', 'Renfe_242F_Maquina'), ('Eje_6', 'Renfe_242F_Maquina'), ('Eje_7', 'Bogie_2'), ('Eje_8', 'Bogie_2'))), 'jerarquia'
        assert abs(sum(Y(f'Eje_{i}') for i in (3, 4, 5, 6))/4-OM) < .001 and all(abs(Z(f'Eje_{i}')-RUEDA) < .001 for i in (3, 4, 5, 6)), 'ejes acoplados'
        assert abs(Y('Enganche_1')-frente) < .002 and abs(Y('Enganche_2')-ENG) < .001, 'enganches'
        assert pistas == ({'Ruedas_avance', 'Ruedas_libres_avance'} if k == 0 else set()), 'animaciones'
    else:
        ruedas = list(zip(('Eje_1', 'Eje_2', 'Eje_3', 'Eje_4'), (17.01, 18.75, 21.19, 22.93))); cola = tot[1][1]+org; assert abs(cola-frente-LARGO) < .002, 'largo total'; assert abs(ruedas[-1][1]-EMPATE) < .001
        assert abs(Y('Enganche_1')-ENG) < .001 and abs(Y('Enganche_2')-cola) < .002 and abs(Y('Bogie_1')+Y('Bogie_2')-2*OT) < .001 and pistas == ({'Ruedas_avance'} if k == 0 else set()), 'enganches, pivotes o animaciones'
    assert all(abs(Y(e)-y) < .001 for e, y in ruedas), 'posicion de los ejes'
    if veh == 'Maquina' and k == 0:                                     # las articulaciones tienen que coincidir en toda la vuelta
        for o in O:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
        loc = lambda o, y, z: O[o].matrix_world @ V((0, y, z)); peor = 0; cr = {'izq': [], 'der': []}; C = CARRERA/2; LB = math.hypot(4.15+2.183-3.10, C); BEX = math.hypot(6.333-4.26, .24)
        for f in range(1, 32):
            bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
            for lado, g in (('der', lambda y, z: (y, z)), ('izq', lambda y, z: (-z, y))):          # la izquierda va calada a 90 grados
                pares = [(loc('Eje_4', *g(0, -C)), loc('Motriz_'+lado, LB, 0)), (loc('Motriz_'+lado, 0, 0), loc('Cruceta_'+lado, 0, 0)), (loc('Eje_4', *g(.19, -.06)), loc('Excentrica_'+lado, BEX, 0)), (loc('Excentrica_'+lado, 0, 0), loc('Corredera_'+lado, 0, -.40)), (loc('Radio_'+lado, 0, 0), loc('Palanca_'+lado, 0, 0)), (loc('Radio_'+lado, 1.38, 0), loc('Corredera_'+lado, 0, -.13)),
                         (loc('Palanca_'+lado, 0, -.11), loc('Vastago_'+lado, 0, 0)), (loc('Palanca_'+lado, 0, -1.06), loc('Bieleta_'+lado, 0, 0)), (loc('Bieleta_'+lado, .34, 0), loc('Cruceta_'+lado, .02, -.35))]+[(loc(f'Eje_{3+i}', *g(0, -C)), loc('Acople_'+lado, 2.183*i, 0)) for i in range(4)]
                d = [math.hypot(a.y-b.y, a.z-b.z) for a, b in pares]; peor = max(peor, max(d)); assert max(d) < .025, (f, lado, [round(x, 3) for x in d])
                cr[lado].append(O['Cruceta_'+lado].matrix_world.translation.y)
        print('  articulaciones: separacion maxima %.1f mm; recorrido de las crucetas %s mm' % (peor*1000, [round((max(c)-min(c))*1000) for c in cr.values()])); assert all(abs(max(c)-min(c)-CARRERA) < .006 for c in cr.values()), 'carrera'
print(f'conjunto: {cola-frente:.3f} m entre topes'); print('CORRECTO')
