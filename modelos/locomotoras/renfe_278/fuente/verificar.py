"""Comprueba los GLB de la 278 contra su ficha y el plano acotado: medidas, piezas, bogies, pantografos y puertas metidas en su hueco."""
import os, sys, json, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; V, pl = m.V, m.pl
F = json.load(open(pl.co.RAIZ+'/../datos/locomotoras/renfe_278.json')); MAX = (120000, 40000, 9000); BRAZOS = [f'{a}_{b}' for a in ('inferior', 'superior') for b in 'ab']
def mallas(): return [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith('Ico')]
def pts(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
for lv in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); f = f'{AQUI}/salida/Renfe_278_LOD{lv}.glb'; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{lv}' if lv else ''; n = 0
    for o in mallas(): o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    pistas = {t.name.split('.')[0] for d in O if d.animation_data for t in d.animation_data.nla_tracks}
    p = np.vstack([pts(o) for o in mallas() if not o.name.startswith('Panto_')]); lo, hi = p.min(0), p.max(0); cj = pts(O['Caja'+q])
    print(f'LOD{lv}: {n} triangulos, {hi[1]-lo[1]:.3f} m entre topes, caja de {np.ptp(cj[:, 0]):.2f} m, {np.ptp(p[:, 0]):.2f} con espejos, {cj[:, 2].max():.2f} m de alto, pestana {lo[2]:.3f}, {os.path.getsize(f)/1e6:.1f} MB, pistas {sorted(pistas)}')
    assert n <= MAX[lv], 'demasiados triangulos'; assert abs(hi[1]-lo[1]-F['longitud_m']) < .01 and abs(hi[1]+lo[1]) < .005, 'longitud'; assert abs(np.ptp(cj[:, 0])-2.953) < .06 and abs(cj[:, 2].max()-4.115) < .03 and abs(lo[2]+.028) < .012, 'ancho, alto o rueda'
    r = O['Renfe_278'+q]; h = {o.name for o in O if o.parent == r}; assert h == {a+q for a in ('Caja', 'Detalles', 'Bogie_1', 'Bogie_2', 'Bogie_3', 'Pantografo_1', 'Pantografo_2', 'Enganche_1', 'Enganche_2', *(('Cristales',) if lv < 2 else ()))}, f'piezas: {h}'
    b = [O[f'Bogie_{i}{q}'].matrix_world.translation.y for i in (1, 2, 3)]; assert abs(b[2]-b[0]-F['distancia_pivotes_m']) < .001 and abs(b[1]) < .001, 'pivotes'
    e = [O[f'Eje_{i}{q}'].matrix_world.translation for i in range(1, 7)]; y = [-7.227, -4.407, -1.41, 1.41, 4.407, 7.227]; assert all(abs(a.y-c) < .002 and abs(a.z-F['radio_rueda_m']) < .001 for a, c in zip(e, y)), f'ejes {[round(a.y, 3) for a in e]}'
    g = np.vstack([pts(O[f'Bogie_{i}{q}']) for i in (1, 2, 3)]); assert g[:, 2].max() < m.ZB and np.abs(g[:, 0]).max() < 1.40, 'el bogie toca la caja'
    if lv == 0:
        assert pistas == {'Ruedas_avance', 'Pantografo_1_subir', 'Pantografo_2_subir'}, 'animaciones'
        for i in (1, 2):
            z = []
            for t in (1, 121):
                for o in O:
                    k = o.animation_data and next((k for k in o.animation_data.nla_tracks if k.name.startswith(f'Pantografo_{i}_subir')), None)
                    if k: o.animation_data.action = k.strips[0].action; o.animation_data.action_slot = k.strips[0].action_slot
                bpy.context.scene.frame_set(t); bpy.context.view_layer.update(); z.append(pts(O[f'Panto_{i}_mesilla'])[:, 2].max()); a, c = (O[f'Panto_{i}_superior_{l}'].matrix_world @ V((0, m.p6.L2, 0)) for l in 'ab'); assert abs(a.z-c.z) < .003 and abs(abs(a.y-c.y)-2*m.p6.CB) < .006, f'el rombo no cierra: {a} {c}'
            print(f'  Pantografo_{i}: plegado {z[0]:.2f} m, arriba {z[1]:.2f} m'); assert z[0] < 4.62 and z[1] > 5.6, 'alturas del pantografo'
    else: assert not pistas, 'animaciones'
    if lv < 2:
        O['Cristales'+q].hide_viewport = True; dg = bpy.context.evaluated_depsgraph_get()
        for s in (1, -1):
            for a in (1, -1):
                for d, z, lim in ((2.55, 3.35, .10), (3.35, 2.0, .04), (3.57, 1.42, .10)): h = bpy.context.scene.ray_cast(dg, V((s*5, a*(d-m.L), z)), V((-s, 0, 0))); assert abs(h[1].x) < m.W-lim, f'tapado: {d} {z} {h[1]}'
print('CORRECTO')
