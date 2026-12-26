"""Maquina y tender de la A4 juntos: ficha, verificacion y vistas.
Ordenes, desde modelo.py: [textura] [ficha] [modelo [LODn]] [verificar] [render [rapido] [vista...]]; sin ninguna, todo menos las vistas. El tender se genera en otro proceso, porque cada uno pinta con su propia hoja de texturas."""
import bpy, subprocess
from comunes import *
RUTA = 'locomotoras/lner_a4'; CAR = 'modelos/locomotoras/lner_a4'; EJ = [(EJES_T[i]+EJES_T[i+1])/2 for i in (0, 2)]; r3 = lambda x: round(x, 3)
FICHA = dict(id='lner_a4', nombre='LNER A4 60007 «Sir Nigel Gresley»', tipo='vapor', potencia_kw=1790, esfuerzo_arranque_kn=157.7, velocidad_max_kmh=160, masa_t=169.8, masa_adherente_t=67, longitud_m=LARGO, distancia_pivotes_m=r3(EJES[4]-EJES[2]), bogies_m=[round((EJES[0]+EJES[1])/2-OM, 4), r3(EJES[5]-OM)], enganche_1_m=OM, enganche_2_m=r3(BAR-OM), radio_rueda_m=RM, radio_rueda_libre_m=RB,
    modelo=CAR+'/LNER_A4_Maquina', modelo_cabina=CAR+'/LNER_A4_Maquina_Cabina', velocimetro_kmh=200, cabinas=1, tender=dict(modelo=CAR+'/LNER_A4_Tender', masa_t=65.2, distancia_pivotes_m=r3(EJ[1]-EJ[0]), enganche_1_m=r3(OT-BAR), radio_rueda_m=RT, agua_l=23000, carbon_t=8.1), precio_compra=1600000, alquiler_mensual=22000, mantenimiento_km=6.8,
    notas='Locomotora británica carenada para los expresos de Londres a Edimburgo, 35 unidades entre 1935 y 1938; es la 60007, que lleva el nombre de su diseñador, con el azul de los expresos de British Railways y el ténder con pasillo. Publicado: 21,65 m, masas, ruedas de 2 032 mm, tres cilindros, 157,7 kN, carbón y agua. La masa y la longitud son de la máquina con su ténder; la máquina sola pesa 104,6 t. distancia_pivotes_m es el empate de los ejes acoplados, que son los que la guían en las curvas. La potencia es una estimación y los 160 km/h, un valor del juego: una hermana suya, la Mallard, tiene el récord del vapor con 202 km/h. Lleva las ruedas en el ancho ibérico del juego, no en el de 1 435 mm. Los precios son provisionales para el juego.')
def verificar(M):
    """reimporta los seis GLB: triangulos, medidas, ejes, enganches, animaciones y que las articulaciones de las bielas coincidan en toda la vuelta"""
    f = json.load(open(f'{m.RAIZ}/datos/{RUTA}.json', encoding='utf-8')); assert f == json.loads(json.dumps(FICHA)), 'la ficha no es la de este script'; K = M.MEC; giro = v.giro
    for veh, k in [(a, i) for a in ('Maquina', 'Tender') for i in (0, 1, 2)]:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; g = f'{AQUI}/salida/LNER_A4_{veh}_LOD{k}.glb'; bpy.ops.import_scene.gltf(filepath=g); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; maq = veh == 'Maquina'; org = OM if maq else OT; n = 0; co = {}; D = lambda o: O[o+q].matrix_world.translation.y+org
        for o in O:
            if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); co[o.name] = m.u.cotas(o)
        t = np.array(list(co.values())); lo, hi = t[..., 0].min(0), t[..., 1].max(0); pis = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        print(f'{veh} LOD{k}: {n} triangulos, de {lo[1]+org:.3f} a {hi[1]+org:.3f} m, {hi[0]-lo[0]:.3f} de ancho, {hi[2]:.3f} de alto, pestana {lo[2]:.3f}, {os.path.getsize(g)/1e6:.1f} MB, {sorted(pis)}', flush=True)
        assert n <= ((120000, 40000, 9000) if maq else (70000, 22000, 6000))[k], 'demasiados triangulos'; assert abs(lo[2]+.0285) < (.004, .012, .025)[k] and hi[0]-lo[0] < 2.85 and hi[2] < 4.02, 'pestana, ancho o alto'; ini, fin = (0, BAR) if maq else (BAR, LARGO)
        assert (abs(lo[1]+org) if maq else abs(hi[1]+org-LARGO)) < .012, 'plano de topes'; assert all(abs(D(f'Enganche_{i}')-d) < .001 and abs(O[f'Enganche_{i}{q}'].matrix_world.translation.z-ZE) < .001 for i, d in ((1, ini), (2, fin))), 'enganches'
        R = [RB, RB, RM, RM, RM, RC] if maq else [RT]*4; P = ['Bogie_1', 'Bogie_1']+['LNER_A4_Maquina']*3+['Bogie_2'] if maq else ['Bogie_1', 'Bogie_1', 'Bogie_2', 'Bogie_2']
        for i, (d, r, p) in enumerate(zip(EJES if maq else EJES_T, R, P), 1): e = O[f'Eje_{i}{q}']; assert abs(D(f'Eje_{i}')-d) < .001 and abs(e.matrix_world.translation.z-r) < .001 and e.parent.name == p+q, f'eje {i}'
        assert all(abs(D(f'Bogie_{i}')-d) < .001 for i, d in enumerate([OM+a for a in f['bogies_m']] if maq else EJ, 1)), 'pivotes'; assert pis == (set() if k else {'Ruedas_avance', 'Ruedas_libres_avance'} if maq else {'Ruedas_avance'}), 'animaciones'
        if not maq or k: continue
        for o in O:
            for p in (o.animation_data.nla_tracks if o.animation_data else ()): p.mute = False
        peor = 0; cr = {'izq': [], 'der': []}
        for t in range(1, 32):
            bpy.context.scene.frame_set(t); bpy.context.view_layer.update(); w = lambda o, y=0, z=0: O[o].matrix_world@V((0, y, z))
            for l, fa in (('izq', M.FASE), ('der', 0)):
                man = giro(fa, (0, -K.man)); A = lambda n: n+'_'+l; T = [(w('Eje_4', *man), w(A('Motriz'), K.bie)), (w(A('Motriz')), w(A('Cruceta'))), (w('Eje_4', *giro(fa, K.exc)), w(A('Excentrica'), K.bex)), (w(A('Excentrica')), w(A('Corredera'), 0, -K.bco)), (w(A('Corredera'), 0, -K.tac), w(A('Radio'), K.rad)), (w(A('Radio')), w(A('Palanca'))), (w(A('Palanca'), 0, K.zva-K.zpa), w(A('Vastago'))), (w(A('Palanca'), 0, K.zba-K.zpa), w(A('Bieleta'))), (w(A('Bieleta'), K.bun), w(A('Cruceta'), *K.brazo))]+[(w(f'Eje_{i}', *man), w(A('Acople'), EJES[i-1]-EJES[3])) for i in (3, 4, 5)]
                s = [math.hypot(a.y-e.y, a.z-e.z) for a, e in T]; peor = max(peor, *s); assert max(s) < .025, (t, l, [r3(a) for a in s]); cr[l].append(w(A('Cruceta')).y)
        c_ = [max(a)-min(a) for a in cr.values()]; print(f'  articulaciones: separacion maxima {peor*1000:.1f} mm; recorrido de las crucetas {[r3(a) for a in c_]} m'); assert all(abs(a-2*K.man) < .006 for a in c_), 'carrera'
    print('CORRECTO')
y = lambda d: d-OM; cam = lambda p, t, f, r=(1500, 900): ((p[0], y(p[1]), p[2]), (t[0], y(t[1]), t[2]), f, r)
VISTAS = {'tres_cuartos': cam((8.6, -7.6, 2.7), (.3, 6.4, 1.95), 38), 'alto': cam((9.5, -6.5, 6.4), (0, 8.2, 1.9), 38, (1500, 1000)), 'detras': cam((-8.2, 29.5, 4.6), (0, 14.6, 1.9), 38), 'o_lateral': cam((60, LARGO/2, 2.1), (0, LARGO/2, 2.1), LARGO+.7, (1900, 440)), 'o_lateral_dcho': cam((-60, LARGO/2, 2.1), (0, LARGO/2, 2.1), LARGO+.7, (1900, 440)), 'frente': cam((0, -30, 2.2), (0, 0, 2.05), 190, (1000, 1000)), 'morro': cam((-4.4, -3.6, 2.2), (-.2, 1.6, 1.9), 34),
    'mecanismo': cam((5.6, 4.2, 1.5), (1.0, 6.6, 1.25), 27), 'cabina': cam((5.4, 9.6, 3.6), (.9, 13.1, 2.6), 32), 'tender': cam((6.8, 11.0, 5.2), (0, 17.4, 2.2), 32, (1500, 1000)), 'trasera': cam((-5.0, 26.6, 3.6), (0, 20.4, 2.1), 36, (1500, 1000)), 'emblema': cam((4.2, 17.0, 2.2), (1.3, 17.9, 2.2), 50, (1200, 900)), 'bajos_tender': cam((4.6, 14.2, 1.1), (1, 17.2, .85), 32)}
def principal(M, a):
    todo = not a; b_ = [k for k in a if k in ('textura', 'modelo') or k[:3] == 'LOD']
    if todo or 'textura' in a: M.H.pintar()
    if todo or 'modelo' in a: m.generar(M.U, a)
    if todo or b_: subprocess.run([sys.executable, AQUI+'/tender.py', *b_], check=True)
    if todo or 'ficha' in a: open(f'{m.RAIZ}/datos/{RUTA}.json', 'w', encoding='utf-8').write(json.dumps(FICHA, ensure_ascii=False, indent=2)+'\n')
    if todo or 'verificar' in a: verificar(M)
    if 'render' in a: m.vistas(M.U, VISTAS, a)
