"""Reimporta los GLB de los cinco coches y comprueba medidas, piezas y animaciones; despues forma las cuatro series con su ficha. Falla si algo no cuadra.
Uso: python verificar.py [carpeta de los GLB] [coche... | trenes]   (sin coches, lo comprueba todo; por partes se puede lanzar en paralelo)"""
import bpy, json, math, os, sys
from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); FICHA = json.load(open(AQUI+'/../../../../datos/unidades/renfe_civia.json', encoding='utf-8')); C = FICHA['coches']
arg = sys.argv[1:]; OUT = arg.pop(0) if arg and os.path.isdir(arg[0]) else AQUI+'/salida'; solo = arg or [*C, 'trenes']
ANCHO, ALTO, ALTM, ZE, EMP, MORRO = 2.940, 3.71, 4.265, 1.05, 2.40, 3.88; MAX = (70000, 22000, 6000)    # se exige a todos el tope de coche sin motor
def importar(t, k): bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_Civia_{t}_LOD{k}.glb'); bpy.context.view_layer.update()
def cotas(o): p = [o.matrix_world @ v.co for v in o.data.vertices]; return [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
for t in [t for t in C if t in solo]:
    c = C[t]
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); importar(t, k); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; ei = c['enganche_2_m']
        for o in O:
            if o.type != 'MESH' or o.name.startswith('Ico'): continue
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); cota[o.name] = cotas(o)
        fijas = [cota[p+q] for p in ('Caja', 'Detalles')]; fy = min(a[1][0] for a in fijas), max(a[1][1] for a in fijas); cj = cota['Caja'+q]; det = cota['Detalles'+q]; pistas = {p.name.split('.')[0] for o in O if o.animation_data for p in o.animation_data.nla_tracks}
        # el importador deja delante hacia -Y, igual que en Blender
        print(f'{t} LOD{k}: {n} triangulos, {fy[1]-fy[0]:.3f} m, caja {cj[0][1]-cj[0][0]:.3f} m de ancho y techo a {cj[2][1]:.3f} m, {os.path.getsize(f"{OUT}/Renfe_Civia_{t}_LOD{k}.glb")/1e6:.1f} MB, pistas {sorted(pistas)}', flush=True)
        assert n <= MAX[k], 'demasiados triangulos'; assert f'Renfe_Civia_{t}{q}' in O, 'raiz'
        assert abs(fy[0]+c['enganche_1_m']) < .035 and abs(fy[1]-ei) < .01 and abs(c['enganche_1_m']+ei-c['longitud_m']) < 1e-6, 'longitud'
        assert abs(cj[0][1]-cj[0][0]-ANCHO) < .001 and abs(cj[2][1]-(MORRO if c['cabina'] else ALTO)) < .003 and abs(det[2][1]-ALTM) < .02 and max(det[0][1], -det[0][0]) < 1.56, 'medidas'
        # ---- bogies: solo los suyos; el que falta es del coche vecino y queda el punto de enganche
        assert {i for i in (1, 2) if f'Bogie_{i}{q}' in O} == set(c['bogies']) and {i for i in range(1, 9) if f'Eje_{i}{q}' in O} == {j for i in c['bogies'] for j in (2*i-1, 2*i)}, 'bogies propios'
        for i in c['bogies']:
            b = O[f'Bogie_{i}{q}'].matrix_world.translation; assert abs(b.y-(ei if i == 2 else ei-c['distancia_pivotes_m'])) < .001 and abs(b.x) < .001, 'pivotes'
            for j in (2*i-1, 2*i): e = O[f'Eje_{j}{q}']; assert e.parent.name == f'Bogie_{i}{q}' and abs(e.matrix_world.translation.z-c['radio_rueda_m']) < .001 and abs(e.location.y-(-1 if j % 2 else 1)*EMP/2) < .001 and abs(cota[f'Eje_{j}{q}'][2][0]+.0285) < (.01, .01, .02)[k], 'ejes'
        for i, s in ((1, -1), (2, 1)): e = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-s*c[f'enganche_{i}_m']) < .001 and abs(e.z-ZE) < .001, 'enganches'
        pan = c.get('pantografos', False); assert (f'Pantografo_1{q}' in O) == (f'Pantografo_2{q}' in O) == pan, 'pantografos'
        if pan:
            z1, z2 = (cota[f'Panto_{i}_mesilla{q}'][2][1] for i in (1, 2)); assert 3.9 < z1 < 4.35 and 5.0 < z2 < 5.7, f'pose de los pantografos {z1} {z2}'
            for i in (1, 2): a = [cota[o][1] for o in cota if o.startswith(f'Panto_{i}_')]; assert min(v[0] for v in a) > -ei and max(v[1] for v in a) < ei, 'el pantografo se sale del coche'
        if k < 2: assert all(f'Puertas_{l}_{i}{q}' in O for l in ('izq', 'der') for i in (1, 2)), 'puertas'
        if k == 0:
            assert pistas == {'Ruedas_avance', 'Puertas_izq_abrir', 'Puertas_der_abrir'} | ({'Pantografo_1_subir', 'Pantografo_2_subir'} if pan else set()), 'animaciones'
            assert cota['Puertas_izq_1'][0][0] > 0 > cota['Puertas_der_1'][0][1], 'lados de las puertas'
            for o in O:
                if o.animation_data:
                    o.animation_data.action = None
                    for p in o.animation_data.nla_tracks: p.mute = not o.name.startswith('Puertas'); p.is_solo = False
            y0 = {}; [y0.update({(f, o.name): cotas(o)}) for f in (1, 46) for _ in [bpy.context.scene.frame_set(f)] for o in O if o.name.startswith('Puertas')]
            for l, x in (('izq', 1), ('der', -1)):
                for i, s in ((1, -1), (2, 1)): a, b = y0[1, f'Puertas_{l}_{i}'], y0[46, f'Puertas_{l}_{i}']; assert abs(b[1][0]-a[1][0]-s*.72) < .002 and abs(b[0][0]-a[0][0]-x*.065) < .002, 'recorrido de las puertas'
            bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ym = ei-8.875                                  # con las puertas abiertas se cruza el coche de lado a lado
            for y in (ym-4.18, ym+4.18):
                for d in (-.45, .45): h = bpy.context.scene.ray_cast(dg, V((-4, y+d, 2.2)), V((1, 0, 0))); assert not h[0], f'algo tapa la puerta: {h[4].name}'
# ---- composiciones: los planos de enganche deben coincidir, el total ser el de la ficha y cada articulacion tener un solo bogie
for comp in FICHA['composiciones'] if 'trenes' in solo else ():
    bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; caras = []; juntas = []; bog = []
    for p in comp['coches']:
        c = C[p['coche']]; a, b = c['enganche_1_m'], c['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); importar(p['coche'], 2); nuevos = [o for o in bpy.data.objects if o not in antes]; raiz = next(o for o in nuevos if o.parent is None and o.name.startswith('Renfe'))
        raiz.rotation_mode = 'XYZ'; raiz.location.y = y+a; raiz.rotation_euler = (0, 0, math.pi if p['girado'] else 0); bpy.context.view_layer.update(); r = [cotas(o)[1] for o in nuevos if o.name.split('_')[0] in ('Caja', 'Detalles')]; caras.append((min(v[0] for v in r), max(v[1] for v in r))); bog += [o.matrix_world.translation.y for o in nuevos if o.name.startswith('Bogie')]; y += a+b; juntas.append(y)
    hu = [q[0]-p[1] for p, q in zip(caras, caras[1:])]; bog.sort(); esp = [5.05, *juntas[:-1], y-5.05]
    print(comp['nombre'], round(y, 3), 'm; huecos entre coches', [round(h, 3) for h in hu], '; bogies en', [round(b, 2) for b in bog]); assert abs(y-comp['longitud_m']) < .001 and all(0 <= h < .02 for h in hu), 'composicion'
    assert len(bog) == len(esp) and all(abs(a-b) < .002 for a, b in zip(bog, esp)), 'un bogie en cada articulacion'; m = sum(C[p['coche']]['masa_t'] for p in comp['coches']); assert abs(m-comp['masa_t']) < .05, 'masa'
print('CORRECTO', *solo)
