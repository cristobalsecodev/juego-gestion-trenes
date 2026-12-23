"""Reimporta los GLB y comprueba medidas, piezas y animaciones. Falla si algo no cuadra."""
import bpy, os, sys, math
from mathutils import Vector as V
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'
MAX = (120000, 40000, 9000); LARGO, EMPATE, RIGIDO, RUEDA, CARRERA, ALTO = 25.36, 22.50, 5.50, .60, .610, 4.232          # cotas publicadas
OM, PV, RL = 11.25, 5.90, .425; EJES = [0, 2.25, 3.65, 5.05, 6.45, 7.75]; EJES += [EMPATE-d for d in EJES[::-1]]          # medido y repartido segun las fotos
LB, BEX, BCO, TAC, RAD, EXC, SV, SB, UN = 2.65, 1.51, .36, .12, 1.47, (-.125, -.03), .09, .73, .36                        # bielas: largos entre ojos
assert abs(EJES[5]-EJES[1]-RIGIDO) < 1e-6
for k in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_282F_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; cota = {}; W = lambda o: O[o+q].matrix_world.translation
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = [o.matrix_world @ v.co for v in o.data.vertices]; cota[o.name] = [(min(a[i] for a in p), max(a[i] for a in p)) for i in range(3)]
    tot = [(min(c[i][0] for c in cota.values()), max(c[i][1] for c in cota.values())) for i in range(3)]; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}
    print(f'LOD{k}: {n} triangulos, {tot[1][1]-tot[1][0]:.3f} m entre topes, {tot[0][1]-tot[0][0]:.3f} de ancho, {tot[2][1]:.3f} de alto, pestana {tot[2][0]:.3f}, animaciones {sorted(pistas)}')
    assert n <= MAX[k], 'demasiados triangulos'; assert abs(tot[1][1]-tot[1][0]-LARGO) < .003 and abs(tot[1][0]+tot[1][1]) < .003, 'largo o centrado'
    assert abs(tot[2][1]-ALTO) < .003 and abs(tot[2][0]+.03) < (.005, .008, .03)[k] and tot[0][1]-tot[0][0] < 3.36, 'alto, pestana o anchura'
    assert all(abs(W(f'Eje_{i+1}').y-(d-OM)) < .001 and abs(W(f'Eje_{i+1}').z-(RL if i in (0, 5, 6, 11) else RUEDA)) < .001 for i, d in enumerate(EJES)), 'posicion de los ejes'
    assert all(O[f'Eje_{i}'+q].parent.name == f'Bogie_{1 if i < 7 else 2}'+q for i in range(1, 13)) and all(O[f'Bogie_{i}'+q].parent.name == 'Renfe_282F'+q for i in (1, 2)), 'jerarquia'
    assert abs(W('Bogie_1').y+OM-PV) < .001 and abs(W('Bogie_1').y+W('Bogie_2').y) < .001 and abs(W('Enganche_1').y-tot[1][0]) < .003 and abs(W('Enganche_2').y-tot[1][1]) < .003, 'pivotes o enganches'
    piezas = {'Acople', 'Motriz', 'Cruceta'} | (set() if k == 2 else {'Excentrica', 'Corredera', 'Radio', 'Palanca', 'Bieleta', 'Vastago'}); assert all(O[f'{p}_{l}_{g}'+q].parent.name == f'Bogie_{g}'+q for p in piezas for l in ('izq', 'der') for g in (1, 2)), 'bielas'
    assert pistas == ({'Ruedas_avance', 'Ruedas_libres_avance'} if k == 0 else set()), 'animaciones'
    if k: continue
    for o in O:
        for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
    loc = lambda o, d, z, e=1: O[o].matrix_world @ V((0, e*d, z)); peor = 0; cr = {}
    for f in range(1, 32):                                              # las articulaciones tienen que coincidir en toda la vuelta
        bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        for g, e, mot, D in ((1, 1, 'Eje_4', (2, 3, 4, 5)), (2, -1, 'Eje_9', (11, 10, 9, 8))):
            for l in ('izq', 'der'):
                giro = (lambda y, z: (z, -y)) if (l == 'izq') == (e > 0) else (lambda y, z: (y, z)); N = lambda p: f'{p}_{l}_{g}'; C = CARRERA/2
                pares = [(loc(mot, *giro(0, -C), e), loc(N('Motriz'), LB, 0, e)), (loc(N('Motriz'), 0, 0), loc(N('Cruceta'), 0, 0)), (loc(mot, *giro(*EXC), e), loc(N('Excentrica'), BEX, 0, e)), (loc(N('Excentrica'), 0, 0), loc(N('Corredera'), 0, -BCO)), (loc(N('Radio'), 0, 0), loc(N('Palanca'), 0, 0)), (loc(N('Radio'), RAD, 0, e), loc(N('Corredera'), 0, -TAC)),
                         (loc(N('Palanca'), 0, -SV), loc(N('Vastago'), 0, 0)), (loc(N('Palanca'), 0, -SB), loc(N('Bieleta'), 0, 0)), (loc(N('Bieleta'), UN, 0, e), loc(N('Cruceta'), 0, -.25))]+[(loc(f'Eje_{i}', *giro(0, -C), e), loc(N('Acople'), 1.4*j, 0, e)) for j, i in enumerate(D)]
                d = [math.hypot(a.y-b.y, a.z-b.z) for a, b in pares]; peor = max(peor, max(d)); assert max(d) < .025, (f, l, g, [round(x, 3) for x in d]); cr.setdefault((l, g), []).append(O[N('Cruceta')].matrix_world.translation.y)
    print('  articulaciones: separacion maxima %.1f mm; recorrido de las crucetas %s mm' % (peor*1000, [round((max(c)-min(c))*1000) for c in cr.values()])); assert all(abs(max(c)-min(c)-CARRERA) < .006 for c in cr.values()), 'carrera'
print('CORRECTO')
