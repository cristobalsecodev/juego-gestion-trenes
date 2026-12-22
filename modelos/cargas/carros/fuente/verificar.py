"""Reimporta los GLB y comprueba medidas y piezas, y que cada carro cabe en su vagon (la MM1 o, el Leopardo y el Pizarro, la PMM) sin pasar del tope de triangulos ni de la carga del vagon."""
import bpy, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else AQUI+'/salida'; DATOS = AQUI+'/../../../../datos/'
VAGON = (70000, 22000, 6000); ficha = lambda n: json.load(open(f'{DATOS}vagones/{n}.json')); MM1, PMM = [(n, t, ficha(n)) for n, t in (('renfe_mm1', (45588, 13272, 3282)), ('renfe_pmm', (38880, 11916, 3324)))]
# ancho y alto de la ficha de cada carro (alto sin la ametralladora de techo en los norteamericanos), largo total con canon, largo del casco y vagon.
# El Leopardo va con la torre vuelta: el largo es el de viaje, no los 10,97 m con el canon delante
REAL = {'AMX_30E': (3.10, 2.85, 9.50, 6.59, MM1), 'M_47': (3.51, 3.03, 8.51, 6.36, MM1), 'M_41': (3.20, 2.80, 8.21, 5.82, MM1),
        'Leopard_2E': (3.75, 3.00, 9.91, 7.72, PMM), 'Pizarro': (3.27, 2.78, 7.13, 7.02, PMM)}
for n, (an, al, la, ca, (vagon, TV, fv)) in REAL.items():
    f = json.load(open(f'{DATOS}cargas/{n.lower()}.json'))
    for k in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/{n}_LOD{k}.glb'); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; t = 0; ps = []
        for o in O:
            if o.type == 'MESH' and not o.name.startswith('Ico'): o.data.calc_loop_triangles(); t += len(o.data.loop_triangles); ps += [o.matrix_world @ v.co for v in o.data.vertices]
        lo, hi = [[g(p[i] for p in ps) for i in range(3)] for g in (min, max)]; d = [b-a for a, b in zip(lo, hi)]; sup = lo[1]+fv['largo_util_m']/2
        print(f'{n} LOD{k}: {t} triangulos ({TV[k]+t} con la {vagon}, tope {VAGON[k]}), {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, suelo {lo[2]:.3f}, {os.path.getsize(f"{OUT}/{n}_LOD{k}.glb")/1e6:.1f} MB')
        # LOD2 no lleva el proyector del techo ni el gancho trasero: por eso se le admite mas diferencia
        assert TV[k]+t <= VAGON[k], 'demasiados triangulos'
        assert abs(d[0]-an) < .06 and abs(d[1]-la) < (.15, .15, .30)[k] and abs(hi[2]-al) < (.05, .05, .25)[k] and -.02 < lo[2] < .02, 'medidas'
        sue = [p.y for p in ps if p.z < .02]; fuera = max(-lo[1], hi[1]) if n == 'Leopard_2E' else 0          # las cadenas, dentro del piso; el canon del Leopardo pasa por encima del testero, sin llegar a los topes
        assert max(-min(sue), max(sue)) < fv['largo_util_m']/2 and (fuera < fv['longitud_m']/2 if fuera else sup > 0 and hi[1] < fv['largo_util_m']/2), 'se sale del piso a lo largo'
        assert O['Vehiculo'+q].parent.name == n+q and O[n+q].parent is None and (k == 2 or O['Calzos'+q].parent.name == n+q), 'piezas'
        if k == 0: assert abs(f['longitud_m']-d[1]) < .02 and abs(f['anchura_m']-d[0]) < .02 and abs(f['altura_m']-hi[2]) < .02 and f['masa_t'] <= fv['carga_max_t'], ('la ficha no coincide', d, hi[2])
print('CORRECTO')
