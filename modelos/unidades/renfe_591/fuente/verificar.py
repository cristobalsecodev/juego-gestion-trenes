"""Comprueba los GLB del ferrobus contra su ficha: medidas, piezas, puertas que se pliegan y union de los dos coches."""
import os, sys, json, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; V, pl = m.V, m.pl
FICHA = json.load(open(pl.co.RAIZ+'/../datos/unidades/renfe_591.json')); MAX = {'Mc': (120000, 40000, 9000), 'Rc': (70000, 22000, 6000)}; PU = [f'Puertas_{l}_{i}' for l in ('izq', 'der') for i in (1, 2)]
def importar(k, lv): bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/Renfe_591_{k}_LOD{lv}.glb'); bpy.context.view_layer.update()
def mallas(): return [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Ico')]
def pts(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
for k, c in FICHA['coches'].items():
    for lv in (0, 1, 2):
        bpy.ops.wm.read_factory_settings(use_empty=True); importar(k, lv); O = bpy.data.objects; q = f'_LOD{lv}' if lv else ''; n = 0
        for o in mallas(): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
        p = np.vstack([pts(o) for o in mallas()]); lo, hi = p.min(0), p.max(0); cj = pts(O['Caja'+q]); pistas = {t.name.split('.')[0] for d in [*O, *bpy.data.shape_keys] if d.animation_data for t in d.animation_data.nla_tracks}
        print(f'{k} LOD{lv}: {n} triangulos, {hi[1]-lo[1]:.3f} m, {hi[0]-lo[0]:.2f} m de ancho, {hi[2]:.2f} m de alto, pestana {lo[2]:.3f}, {os.path.getsize(f"{AQUI}/salida/Renfe_591_{k}_LOD{lv}.glb")/1e6:.1f} MB, pistas {sorted(pistas)}')
        assert n <= MAX[k][lv], 'demasiados triangulos'; assert abs(lo[1]+c['enganche_1_m']) < .01 and abs(hi[1]-c['enganche_2_m']) < .01 and abs(c['enganche_1_m']+c['enganche_2_m']-c['longitud_m']) < 1e-6, f'longitud: {lo[1]:.3f} {hi[1]:.3f}'
        assert abs(np.ptp(cj[:, 0])-3.0) < .05 and abs(hi[2]-3.44) < .06 and abs(lo[2]+.028) < .012, 'ancho, alto o rueda'
        r = O[f'Renfe_591_{k}{q}']; assert {o.name for o in O if o.parent == r} == {a+q for a in ('Caja', 'Detalles', 'Eje_1', 'Eje_2', 'Enganche_1', 'Enganche_2', *(('Cristales', *PU) if lv < 2 else ()))}, 'piezas'
        for i, s in ((1, -1), (2, 1)): e = O[f'Eje_{i}{q}'].matrix_world.translation; g = O[f'Enganche_{i}{q}'].matrix_world.translation; assert abs(e.y-s*c['distancia_ejes_m']/2) < .001 and abs(e.z-c['radio_rueda_m']) < .001 and abs(g.y-s*c[f'enganche_{i}_m']) < .001, 'ejes o enganches'
        assert pistas == ({'Ruedas_avance', *(x+'_abrir' for x in PU)} if lv == 0 else set()), 'animaciones'
        pl.co.comprobar_abrir(f'{AQUI}/salida/Renfe_591_{k}_LOD{lv}.glb')
        if lv > 1: continue
        sc = bpy.context.scene; O['Cristales'+q].hide_viewport = True; L = m.L
        def dentro(s, d, z=2.3): h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), V((s*5, d-L, z)), V((-s, 0, 0))); return h[1].x*s < m.W-.10
        for a, b in m.VENT: assert dentro(1, a+.3) and dentro(-1, a+.3), 'ventana tapada'
        for s, l in ((1, 'izq'), (-1, 'der')):
            for i, (a, b, _) in ((1, m.P1), (2, m.P2)):
                kb = O[f'Puertas_{l}_{i}{q}'].data.shape_keys.key_blocks['Plegada']; D = np.arange(a+.02, b-.01, .02); assert not any(dentro(s, d) for d in D), 'cerrada, se ve el interior'
                kb.value = 1; bpy.context.view_layer.update(); libre = sum(dentro(s, d) for d in D)*.02; x = np.array([w.co[:] for w in kb.data])[:, 0]*s; kb.value = 0; bpy.context.view_layer.update(); assert libre > (b-a)*.55 and x.max() < m.W+.03, f'puerta: {libre:.2f}'
                if lv == 0 and k == 'Mc': print(f'  Puertas_{l}_{i}: paso libre {libre:.2f} m')
for comp in FICHA['composiciones']:
    bpy.ops.wm.read_factory_settings(use_empty=True); y = 0; caras = []
    for p in comp['coches']:
        c = FICHA['coches'][p['coche']]; a, b = c['enganche_1_m'], c['enganche_2_m']; a, b = (b, a) if p['girado'] else (a, b); antes = set(bpy.data.objects); importar(p['coche'], 2); nu = [o for o in bpy.data.objects if o not in antes]; r = next(o for o in nu if o.parent is None and o.name.startswith('Renfe'))
        r.rotation_mode = 'XYZ'; r.location.y = y+a; r.rotation_euler = (0, 0, math.pi if p['girado'] else 0); bpy.context.view_layer.update(); w = np.vstack([pts(o) for o in nu if o.type == 'MESH' and not o.name.startswith('Ico')])[:, 1]; caras.append((w.min(), w.max())); y += a+b
    print(comp['nombre'], round(y, 3), 'm'); assert abs(y-27.5) < .001 and abs(caras[1][0]-caras[0][1]) < .02, 'composicion'
print('CORRECTO')
