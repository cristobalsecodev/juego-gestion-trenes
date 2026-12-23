"""Reimporta los GLB de los dos coches y comprueba medidas, piezas y animaciones; despues forma el tren con su ficha. Falla si algo no cuadra.
Uso: python verificar.py [carpeta de los GLB]"""
import bpy, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
FICHA = json.load(open(AQUI+'/../../../../datos/unidades/renfe_592.json', encoding='utf-8'))
ALTO, ANCHO, HMAX, ZE, EMP = 3.800, 2.860, 3.965, 1.05, 2.30; MAX = {'Mc': (120000, 40000, 9000), 'R': (70000, 22000, 6000)}          # ficha de Renfe
def importar(t, k): bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_592_{t}_LOD{k}.glb'); bpy.context.view_layer.update()
def cotas(o): p = [o.matrix_world @ v.co for v in o.data.vertices]; return [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
for t, c in FICHA['coches'].items():
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); importar(t, k); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); cota[o.name] = cotas(o)
        tot = [(min(a[i][0] for a in cota.values()), max(a[i][1] for a in cota.values())) for i in range(3)]; cj = cota['Caja'+q]; pistas = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        # el importador deja delante hacia -Y, igual que en Blender
        print(f'{t} LOD{k}: {n} triangulos, {tot[1][1]-tot[1][0]:.3f} m, caja {cj[0][1]-cj[0][0]:.3f} m de ancho y techo a {cj[2][1]:.3f} m, pestana {tot[2][0]:.3f}, {os.path.getsize(f"{OUT}/Renfe_592_{t}_LOD{k}.glb")/1e6:.1f} MB, pistas {sorted(pistas)}')
        assert n <= MAX[t][k], 'demasiados triangulos'
        assert abs(tot[1][0]+c['enganche_1_m']) < .01 and abs(tot[1][1]-c['enganche_2_m']) < .01 and abs(c['enganche_1_m']+c['enganche_2_m']-c['longitud_m']) < 1e-6, 'longitud'
        assert abs(cj[0][1]-cj[0][0]-ANCHO) < .001 and abs(cj[2][1]-ALTO) < .002 and abs(tot[2][0]+.0285) < (.01, .01, .02)[k], 'medidas'      # en LOD2 la rueda es un poligono de pocos lados
        assert abs(cota['Detalles'+q][2][1]-HMAX) < .012, 'altura de los climatizadores'
        if t == 'Mc':                                                   # el testero se quiebra bajo los parabrisas y vuelve atras hacia arriba y hacia abajo
            pt = [o.matrix_world @ v.co for o in [O['Caja'+q]] for v in o.data.vertices]; sal = lambda z0, z1: -min(p.y for p in pt if z0 <= p.z <= z1); assert abs(sal(1.4, 1.55)-11.575) < .01 and .20 < 11.575-sal(3.2, 3.6) < .40 and .12 < 11.575-sal(.6, .8) < .28, 'testero'
        b = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((b[1]-b[0]).length-c['distancia_pivotes_m']) < .001 and b[0].y < b[1].y and abs(b[0].y+b[1].y) < .001, 'pivotes'
        for i in range(1, 5): e = O[f'Eje_{i}{q}']; assert e.parent.name == f'Bogie_{(i+1)//2}{q}' and abs(e.matrix_world.translation.z-c['radio_rueda_m']) < .001 and abs(abs(e.location.y)-EMP/2) < .001, 'ejes'
        for i, s in ((1, -1), (2, 1)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-s*c[f'enganche_{i}_m']) < .001 and abs(e.z-ZE) < .001, 'enganches'
        if k < 2: assert all(f'Puertas_{l}_{i}{q}' in O for l in ('izq', 'der') for i in (1, 2)), 'puertas'
        if k == 0:
            assert pistas == {'Ruedas_avance', 'Puertas_izq_abrir', 'Puertas_der_abrir'}, 'animaciones'
            assert cota['Puertas_izq_1'][0][0] > 0 > cota['Puertas_der_1'][0][1], 'lados de las puertas'
            for o in O:
                if o.animation_data:
                    o.animation_data.action = None
                    for p in o.animation_data.nla_tracks: p.mute = not o.name.startswith('Puertas'); p.is_solo = False
            y0 = {}; [y0.update({(f, o.name): cotas(o)}) for f in (1, 51) for _ in [bpy.context.scene.frame_set(f)] for o in O if o.name.startswith('Puertas')]
            for l in ('izq', 'der'):
                for i, s in ((1, -1), (2, 1)): a, b = y0[1, f'Puertas_{l}_{i}'], y0[51, f'Puertas_{l}_{i}']; assert abs(b[1][0]-a[1][0]-s*1.10) < .002 and abs(a[2][1]-b[2][1]) < .001 and min(abs(v) for v in b[0]) > ANCHO/2 > max(abs(v) for v in a[0])-.02, 'recorrido de las puertas'          # abierta, toda la hoja queda por fuera de la chapa
# ---- composiciones: los planos de enganche deben coincidir y el total ser el de la ficha
for comp, total in zip(FICHA['composiciones'], (70.214,)):
    bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; caras = []
    for i, p in enumerate(comp['coches']):
        c = FICHA['coches'][p['coche']]; a, b = c['enganche_1_m'], c['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); importar(p['coche'], 2); nuevos = [o for o in bpy.data.objects if o not in antes]; raiz = next(o for o in nuevos if o.parent is None and o.name.startswith('Renfe'))
        raiz.rotation_mode = 'XYZ'; raiz.location.y = y+a; raiz.rotation_euler = (0, 0, 3.141592653589793 if p['girado'] else 0); bpy.context.view_layer.update(); r = [cotas(o)[1] for o in nuevos if o.type == 'MESH' and not o.name.startswith('Ico')]; caras.append((min(v[0] for v in r), max(v[1] for v in r))); y += a+b
    print(comp['nombre'], round(y, 3), 'm; huecos entre coches', [round(q[0]-p[1], 3) for p, q in zip(caras, caras[1:])]); assert abs(y-total) < .001 and all(abs(q[0]-p[1]) < .02 for p, q in zip(caras, caras[1:])), 'composicion'
print('CORRECTO')
