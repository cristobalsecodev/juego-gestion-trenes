"""Reimporta los GLB de los cinco coches Talgo y comprueba medidas, piezas y animaciones; despues forma las ramas de la ficha. Falla si algo no cuadra.
Uso: python verificar.py [carpeta de los GLB]"""
import bpy, json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
F = json.load(open(AQUI+'/../../../../datos/coches/talgo_pendular.json', encoding='utf-8')); C = F['coches']; ZE, MAX, ANCHO, ALTO = 1.00, (70000, 22000, 6000), 2.942, 3.365
def importar(t, k): bpy.ops.import_scene.gltf(filepath=f'{OUT}/Talgo_Pendular_{t}_LOD{k}.glb'); bpy.context.view_layer.update()
def cotas(o): p = [o.matrix_world @ v.co for v in o.data.vertices]; return [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
for t, c in C.items():
    ext = t in 'EG'; assert c['longitud_m'] == (12.49 if ext else 13.14) and abs(c['enganche_1_m']+c['enganche_2_m']-c['longitud_m']) < 1e-6, 'ficha'
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); importar(t, k); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; e1, e2 = c['enganche_1_m'], c['enganche_2_m']
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); cota[o.name] = cotas(o)
        cj, det = cota['Caja'+q], cota['Detalles'+q]; pistas = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        print(f'{t} LOD{k}: {n} triangulos, {cj[0][1]-cj[0][0]:.3f} m de ancho, techo a {cj[2][1]:.3f} m, {os.path.getsize(f"{OUT}/Talgo_Pendular_{t}_LOD{k}.glb")/1e6:.1f} MB, {sorted(pistas)}', flush=True)
        assert n <= MAX[k] and f'Talgo_Pendular_{t}{q}' in O, 'triangulos o raiz'; assert abs(cj[0][1]-cj[0][0]-ANCHO) < .004 and abs(cj[2][1]-ALTO) < .02 and max(det[0][1], -det[0][0]) < ANCHO/2+.07, 'medidas'
        assert abs(det[1][0]+e1) < .02 and e2-.01 < det[1][1] < e2+.005, 'topes o fuelle fuera de su plano'
        assert {i for i in (1, 2) if f'Bogie_{i}{q}' in O} == set(c['bogies']) == {i for i in range(1, 9) if f'Eje_{i}{q}' in O}, 'rodales propios'
        for i in c['bogies']: b, e = O[f'Bogie_{i}{q}'], O[f'Eje_{i}{q}']; w = b.matrix_world.translation; assert abs(w.y-(-1 if i == 1 else 1)*c['distancia_pivotes_m']/2) < .001 and abs(w.x) < .001 and e.parent == b and abs(e.matrix_world.translation.z-c['radio_rueda_m']) < .001 and abs(cota[e.name][2][0]+.0285) < (.01, .01, .02)[k], 'rodal'
        for i, s in ((1, -1), (2, 1)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-s*c[f'enganche_{i}_m']) < .001 and abs(e.z-ZE) < .001, 'enganches'
        hojas = [o for o in cota if o.startswith('Puertas')]; assert len(hojas) == (2 if k < 2 else 0), 'puertas'
        if k == 0:
            assert pistas == {'Ruedas_avance', 'Puertas_izq_abrir', 'Puertas_der_abrir'}, 'animaciones'
            for o in O:
                if o.animation_data:
                    o.animation_data.action = None
                    for p in o.animation_data.nla_tracks: p.mute = not o.name.startswith('Puertas'); p.is_solo = False
            z = {(f, o): cotas(O[o]) for f in (1, 46) for _ in [bpy.context.scene.frame_set(f)] for o in hojas}
            for o in hojas: a, b = z[1, o], z[46, o]; s = 1 if 'izq' in o else -1; fuera = lambda r: max(s*r[0][0], s*r[0][1]); dentro = lambda r: min(s*r[0][0], s*r[0][1]); assert abs(fuera(a)-ANCHO/2) < .03 and fuera(b) < ANCHO/2+.08 and .5 < dentro(b) < .85 and b[1][1]-b[1][0] < .16, 'giro de las puertas'
# ---- ramas: los planos de enganche coinciden y cada articulacion tiene un solo rodal
for comp in F['composiciones']:
    bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; caras = []; juntas = []; bog = []
    for p in comp['coches']:
        c = C[p['coche']]; a, b = c['enganche_1_m'], c['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); importar(p['coche'], 2); nuevos = [o for o in bpy.data.objects if o not in antes]; r = next(o for o in nuevos if o.parent is None and o.name.startswith('Talgo'))
        r.rotation_mode = 'XYZ'; r.location.y = y+a; r.rotation_euler = (0, 0, math.pi if p['girado'] else 0); bpy.context.view_layer.update(); r = [cotas(o)[1] for o in nuevos if o.name.split('_')[0] == 'Caja']; caras.append((min(v[0] for v in r), max(v[1] for v in r))); bog += [o.matrix_world.translation.y for o in nuevos if o.name.startswith('Bogie')]; y += a+b; juntas.append(y)
    hu = [q[0]-p[1] for p, q in zip(caras, caras[1:])]; bog.sort(); esp = [3.15, *juntas[:-1], y-3.15]; print(comp['nombre'], round(y, 3), 'm; huecos', [round(h, 3) for h in hu], '; rodales en', [round(b, 2) for b in bog])
    assert abs(y-comp['longitud_m']) < .001 and all(.2 < h < .28 for h in hu) and len(bog) == len(esp) == len(comp['coches'])+1 and all(abs(a-b) < .002 for a, b in zip(bog, esp)), 'composicion'; assert abs(sum(C[p['coche']]['masa_t'] for p in comp['coches'])-comp['masa_t']) < .05 and sum(C[p['coche']]['plazas'] for p in comp['coches']) == comp['plazas'], 'masa y plazas'
print('CORRECTO')
