"""Reimporta los GLB de la maquina y del tender y comprueba medidas, piezas y animaciones. Falla si algo no cuadra."""
import bpy, os, sys, math
from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
OM, OT, ENG = 5.46, 16.5035, 12.40                                       # origenes de cada vehiculo y punto de enganche, en distancia al primer eje
DM, PA = 2.90, 5.12/3                                                   # primer eje acoplado y paso entre ellos
MAX = {'Maquina': (120000, 40000, 9000), 'Tender': (70000, 22000, 6000)}; LARGO, LOCO, EMPATE, ALTO, RUEDA, CARRERA = 23.06, 13.75, 19.57, 4.40, .78, .710      # empate, ruedas y carrera son los publicados; el resto, medido
NIV = [('Maquina', k) for k in (0, 1, 2)]+[('Tender', k) for k in (0, 1, 2)]; frente = cola = 0
for veh, k in NIV:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_141F_{veh}_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; org = OM if veh == 'Maquina' else OT; Y = lambda o: O[o+q].matrix_world.translation.y+org; Z = lambda o: O[o+q].matrix_world.translation.z
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'{veh} LOD{k}: {n} triangulos, de {tot[1][0]+org:.3f} a {tot[1][1]+org:.3f} m del primer eje, {tot[0][1]-tot[0][0]:.3f} de ancho, {tot[2][1]:.3f} de alto, pestana {tot[2][0]:.3f}, animaciones {sorted(pistas)}')
    assert n <= MAX[veh][k], 'demasiados triangulos'; assert abs(tot[2][0]+.03) < (.005, .005, .03)[k] and tot[0][1]-tot[0][0] < 3.36, 'pestana o anchura'
    if veh == 'Maquina':
        frente = tot[1][0]+org; ruedas = [('Eje_1', 0), *((f'Eje_{2+i}', DM+PA*i) for i in range(4)), ('Eje_6', 10.85)]
        assert abs(cota['Caja'+q][1][1]+org-frente-LOCO) < .20 and abs(tot[2][1]-ALTO) < .002, 'largo o alto'
        assert all(O[a+q].parent.name == b+q for a, b in (('Eje_1', 'Bogie_1'), ('Eje_2', 'Renfe_141F_Maquina'), ('Eje_5', 'Renfe_141F_Maquina'), ('Eje_6', 'Bogie_2'))), 'jerarquia'
        assert abs(sum(Y(f'Eje_{i}') for i in (2, 3, 4, 5))/4-OM) < .001 and all(abs(Z(f'Eje_{i}')-RUEDA) < .001 for i in (2, 3, 4, 5)), 'ejes acoplados'
        assert abs(Y('Enganche_1')-frente) < .002 and abs(Y('Enganche_2')-ENG) < .001, 'enganches'
        assert pistas == ({'Ruedas_avance', 'Ruedas_libres_avance'} if k == 0 else set()), 'animaciones'
    else:
        ruedas = list(zip(('Eje_1', 'Eje_2', 'Eje_3', 'Eje_4'), (13.437, 15.252, 17.755, 19.57))); cola = tot[1][1]+org; assert abs(cola-frente-LARGO) < .002, 'largo total'; assert abs(ruedas[-1][1]-EMPATE) < .001
        assert abs(Y('Enganche_1')-ENG) < .001 and abs(Y('Enganche_2')-cola) < .002 and abs(Y('Bogie_1')+Y('Bogie_2')-2*OT) < .001 and pistas == ({'Ruedas_avance'} if k == 0 else set()), 'enganches, pivotes o animaciones'
    assert all(abs(Y(e)-y) < .001 for e, y in ruedas), 'posicion de los ejes'
    if veh == 'Maquina' and k == 0:                                     # las articulaciones tienen que coincidir en toda la vuelta
        for o in O:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
        loc = lambda o, y, z: O[o].matrix_world @ V((0, y, z)); peor = 0; cr = {'izq': [], 'der': []}; C = CARRERA/2; LB, BEX, E = 3.50, 1.89, (-.215, -.035)
        for f in range(1, 32):
            bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
            for lado, g in (('der', lambda y, z: (y, z)), ('izq', lambda y, z: (z, -y))):          # la izquierda va un cuarto de vuelta por detras
                pares = [(loc('Eje_4', *g(0, -C)), loc('Motriz_'+lado, LB, 0)), (loc('Motriz_'+lado, 0, 0), loc('Cruceta_'+lado, 0, 0)), (loc('Eje_4', *g(*E)), loc('Excentrica_'+lado, BEX, 0)), (loc('Excentrica_'+lado, 0, 0), loc('Corredera_'+lado, 0, -.49)), (loc('Radio_'+lado, 0, 0), loc('Palanca_'+lado, 0, 0)), (loc('Radio_'+lado, 1.98, 0), loc('Corredera_'+lado, 0, -.17)),
                         (loc('Palanca_'+lado, 0, -.10), loc('Vastago_'+lado, 0, 0)), (loc('Palanca_'+lado, 0, -.93), loc('Bieleta_'+lado, 0, 0)), (loc('Bieleta_'+lado, .48, 0), loc('Cruceta_'+lado, 0, -.25))]+[(loc(f'Eje_{2+i}', *g(0, -C)), loc('Acople_'+lado, PA*i, 0)) for i in range(4)]
                d = [math.hypot(a.y-b.y, a.z-b.z) for a, b in pares]; peor = max(peor, max(d)); assert max(d) < .025, (f, lado, [round(x, 3) for x in d])
                cr[lado].append(O['Cruceta_'+lado].matrix_world.translation.y)
        print('  articulaciones: separacion maxima %.1f mm; recorrido de las crucetas %s mm' % (peor*1000, [round((max(c)-min(c))*1000) for c in cr.values()])); assert all(abs(max(c)-min(c)-CARRERA) < .006 for c in cr.values()), 'carrera'
print(f'conjunto: {cola-frente:.3f} m entre topes'); print('CORRECTO')
