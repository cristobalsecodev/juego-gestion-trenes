"""Reimporta los GLB de los siete coches y comprueba medidas, piezas y animaciones; despues forma el tren con su ficha. Falla si algo no cuadra.
Uso: python verificar.py [carpeta de los GLB]"""
import bpy, json, math, os, sys
from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
FICHA = json.load(open(AQUI+'/../../../../datos/unidades/renfe_130.json', encoding='utf-8')); C = FICHA['coches']; EMP, ZE = 2.80, 1.00
PUBL = {'M': 20.749, 'PE': 12.140, 'TE': 12.140, 'PP': 13.140, 'P': 13.140, 'C': 13.140, 'T': 13.140}; ANCHO = {'M': 2.960, 'R': 2.942}; TECHO = {'M': 4.030, 'R': 3.365, 'E': 3.95}      # todos publicados, menos el alto del carenado de los extremos
MAX = {'M': (120000, 40000, 9000), 'R': (70000, 22000, 6000)}; CORRE = 1.10; PUE = ('PP', 'P', 'C', 'T')
def importar(t, k): bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_130_{t}_LOD{k}.glb'); bpy.context.view_layer.update()
def cotas(o): p = [o.matrix_world @ v.co for v in o.data.vertices]; return [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
for t, c in C.items():
    M = 'M' if t == 'M' else 'R'; ext = t in ('PE', 'TE'); par = lambda i: (2*i-1, 2*i) if t == 'M' else (i,)          # ejes de cada bogie o rodal
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); importar(t, k); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; e1, e2 = c['enganche_1_m'], c['enganche_2_m']
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); cota[o.name] = cotas(o)
        cj, det = cota['Caja'+q], cota['Detalles'+q]; pistas = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        # el importador deja delante hacia -Y, igual que en Blender
        print(f'{t} LOD{k}: {n} triangulos, caja {cj[1][1]-cj[1][0]:.3f} m de largo, {cj[0][1]-cj[0][0]:.3f} m de ancho y techo a {cj[2][1]:.3f} m, {os.path.getsize(f"{OUT}/Renfe_130_{t}_LOD{k}.glb")/1e6:.1f} MB, pistas {sorted(pistas)}', flush=True)
        assert n <= MAX[M][k], 'demasiados triangulos'; assert f'Renfe_130_{t}{q}' in O, 'raiz'
        assert abs(e1+e2-PUBL[t]) < 1e-6 and c['longitud_m'] == PUBL[t] and 0 <= cj[1][0]+e1 < (.02 if t == 'M' else .13) and 0 <= e2-cj[1][1] < .151, 'longitud'          # la chapa acaba antes que el fuelle, que llega al plano de enganche
        assert abs(cj[0][1]-cj[0][0]-ANCHO[M]) < .004 and abs(cj[2][1]-TECHO['E' if ext else M]) < .02 and max(det[0][1], -det[0][0]) < ANCHO[M]/2+.07, 'medidas'          # solo sobresalen los pasamanos de la cabina
        assert det[1][0] > -e1-.005 and e2-.01 < det[1][1] < e2+.005, 'algo se sale del coche o el fuelle no llega'
        # ---- bogies: solo los suyos; los que faltan son de los coches vecinos y queda el punto de enganche
        assert {i for i in (1, 2) if f'Bogie_{i}{q}' in O} == set(c['bogies']) and {i for i in range(1, 9) if f'Eje_{i}{q}' in O} == {j for i in c['bogies'] for j in par(i)}, 'bogies propios'
        for i in c['bogies']:
            b = O[f'Bogie_{i}{q}'].matrix_world.translation; assert abs(b.y-(-1 if i == 1 else 1)*c['distancia_pivotes_m']/2) < .001 and abs(b.x) < .001, 'pivotes'
            for j in par(i): e = O[f'Eje_{j}{q}']; assert e.parent.name == f'Bogie_{i}{q}' and abs(e.matrix_world.translation.z-c['radio_rueda_m']) < .001 and abs(e.location.y-((-1 if j % 2 else 1)*EMP/2 if t == 'M' else 0)) < .001 and abs(cota[f'Eje_{j}{q}'][2][0]+.0285) < (.01, .01, .02)[k], 'ejes'
        for i, s in ((1, -1), (2, 1)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-s*c[f'enganche_{i}_m']) < .001 and abs(e.z-ZE) < .001, 'enganches'
        assert (f'Pantografo_1{q}' in O) == (f'Pantografo_2{q}' in O) == (t == 'M'), 'pantografos'
        if t == 'M':
            z1, z2 = (cota[f'Panto_{i}_mesilla{q}'][2][1] for i in (1, 2)); print('   mesillas a', round(z1, 3), round(z2, 3)); assert 3.9 < z1 < 4.32 and 4.9 < z2 < 5.7, 'pose de los pantografos'
            for i in (1, 2): a = [cota[o][1] for o in cota if o.startswith(f'Panto_{i}_')]; assert max(v[1] for v in a) < e2, 'el pantografo se sale del coche'
        hojas = [o for o in cota if o.startswith('Puertas')]
        if k < 2 and t in PUE: assert {o.split('_')[1] for o in hojas} == {'izq', 'der'}, 'puertas'
        if k == 0:
            assert pistas == ({'Ruedas_avance'} if c['bogies'] else set()) | ({'Pantografo_1_subir', 'Pantografo_2_subir'} if t == 'M' else {'Puertas_izq_abrir', 'Puertas_der_abrir'} if t in PUE else set()), 'animaciones'
            for o in O:
                if o.animation_data:
                    o.animation_data.action = None
                    for p in o.animation_data.nla_tracks: p.mute = not o.name.startswith('Puertas'); p.is_solo = False
            y0 = {(f, o): cotas(O[o]) for f in (1, 61) for _ in [bpy.context.scene.frame_set(f)] for o in hojas}
            for o in hojas: a, b = y0[1, o], y0[61, o]; s = -1 if o[-1] == '1' else 1; x = 1 if 'izq' in o else -1; assert a[0][0]*x > 0 and abs(b[1][0]-a[1][0]-s*CORRE) < .002 and abs(b[0][0]-a[0][0]-x*.075) < .002 and b[1][0] > -e1 and b[1][1] < e2, 'recorrido de las puertas'
# ---- composicion: los planos de enganche deben coincidir, el total ser el publicado y cada articulacion tener un solo rodal
for comp in FICHA['composiciones']:
    bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; caras = []; juntas = []; bog = []
    for p in comp['coches']:
        c = C[p['coche']]; a, b = c['enganche_1_m'], c['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); importar(p['coche'], 2); nuevos = [o for o in bpy.data.objects if o not in antes]; raiz = next(o for o in nuevos if o.parent is None and o.name.startswith('Renfe'))
        raiz.rotation_mode = 'XYZ'; raiz.location.y = y+a; raiz.rotation_euler = (0, 0, math.pi if p['girado'] else 0); bpy.context.view_layer.update(); r = [cotas(o)[1] for o in nuevos if o.name.split('_')[0] == 'Caja']; caras.append((min(v[0] for v in r), max(v[1] for v in r))); bog += [o.matrix_world.translation.y for o in nuevos if o.name.startswith('Bogie')]; y += a+b; juntas.append(y)
    hu = [q[0]-p[1] for p, q in zip(caras, caras[1:])]; bog.sort(); m = juntas[0]; esp = [5.93, 16.93, m+3.45, *juntas[1:-2], juntas[-2]-3.45, y-16.93, y-5.93]
    print(comp['nombre'], round(y, 3), 'm; huecos entre coches', [round(h, 3) for h in hu], '; bogies en', [round(b, 2) for b in bog]); assert abs(y-comp['longitud_m']) < .001 and all(0 <= h < .28 for h in hu), 'composicion'
    assert len(bog) == len(esp) == 16 and all(abs(a-b) < .002 for a, b in zip(bog, esp)), 'un rodal en cada articulacion'; m = sum(C[p['coche']]['masa_t'] for p in comp['coches']); assert abs(m-comp['masa_t']) < .05, 'masa'
print('CORRECTO')
