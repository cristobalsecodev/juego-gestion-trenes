"""Comprueba los GLB de la 303 contra su ficha y el plano acotado: medidas, piezas, ejes, bielas (que sigan a los munones sin tropezar) y huecos de la cabina."""
import os, sys, json, math, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; from mathutils.bvhtree import BVHTree; V, pl = m.V, m.pl
F = json.load(open(pl.co.RAIZ+'/../datos/locomotoras/renfe_303.json')); MAX = (120000, 40000, 9000)
def pts(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def arbol(o): return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
for lv in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); f = f'{AQUI}/salida/Renfe_303_LOD{lv}.glb'; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{lv}' if lv else ''; n = 0; ma = [o for o in O if o.type == 'MESH' and not o.name.startswith('Ico')]
    for o in ma: o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert u.min() > -.001 and u.max() < 1.001, 'UV fuera de la textura'
    pistas = {t.name.split('.')[0] for d in O if d.animation_data for t in d.animation_data.nla_tracks}; p = np.vstack([pts(o) for o in ma]); lo, hi = p.min(0), p.max(0); d = hi-lo
    print(f'LOD{lv}: {n} triangulos, {d[0]:.3f} x {d[1]:.3f} x {hi[2]:.3f} m, pestana {lo[2]:.3f}, {os.path.getsize(f)/1e6:.1f} MB, pistas {sorted(pistas)}')
    assert n <= MAX[lv], 'demasiados triangulos'; assert abs(d[1]-F['longitud_m']) < .01 and abs(hi[1]+lo[1]) < .005, 'longitud'; assert abs(d[0]-3.03) < .04 and abs(hi[2]-4.187) < .01 and abs(lo[2]+.028) < .012, 'ancho, alto o rueda'
    r = O['Renfe_303'+q]; h = {o.name for o in O if o.parent == r}; assert h == {a+q for a in ('Caja', 'Detalles', 'Eje_1', 'Eje_2', 'Eje_3', 'Acople_izq', 'Acople_der', 'Enganche_1', 'Enganche_2', *(('Cristales',) if lv < 2 else ()))}, f'piezas: {h}'
    ej = [O[f'Eje_{i}{q}'] for i in (1, 2, 3)]; assert all(abs(e.matrix_world.translation.y-y) < .001 and abs(e.matrix_world.translation.z-F['radio_rueda_m']) < .001 for e, y in zip(ej, m.EJES)) and abs(m.EJES[2]-m.EJES[0]-F['distancia_pivotes_m']) < .001, 'ejes'
    assert pistas == ({'Ruedas_avance'} if lv == 0 else set()), 'animaciones'
    if lv == 0:
        fijo = arbol(O['Detalles']); peor = 0
        for t in (1, 4, 8, 11, 14, 16, 19, 23, 26, 29, 31):
            for o in O:
                k = o.animation_data and next((k for k in o.animation_data.nla_tracks if k.name.startswith('Ruedas_avance')), None)
                if k: o.animation_data.action = k.strips[0].action; o.animation_data.action_slot = k.strips[0].action_slot
            bpy.context.scene.frame_set(t); bpy.context.view_layer.update()
            for s, l in ((1, 'izq'), (-1, 'der')):
                b = O['Acople_'+l]; assert not fijo.overlap(arbol(b)), f'la biela {l} choca en el fotograma {t}'
                for e, y in zip(ej, m.EJES): a = e.matrix_world @ V((s*m.XB, 0, -m.RM) if s > 0 else (s*m.XB, m.RM, 0)); peor = max(peor, (a-b.matrix_world @ V((s*m.XB, y-m.EJES[0], 0))).length)
            if t == 4: assert (ej[0].matrix_world @ V((0, 0, m.RR))).y < m.EJES[0]-.1, 'la rueda gira al reves'
        print(f'  bielas: se separan del munon {peor*1000:.2f} mm como mucho, sin choques'); assert peor < .002
    if lv < 2:
        O['Cristales'+q].hide_viewport = True; dg = bpy.context.evaluated_depsgraph_get(); ry = lambda o, d: bpy.context.scene.ray_cast(dg, V(o), V(d))[1]
        for s in (1, -1):
            for y, z, lim in ((1.40, 3.2, .3), (2.10, 3.1, .3), (2.0, 2.2, .02)): assert abs(ry((s*5, y, z), (-s, 0, 0)).x) < m.W-lim, f'tapado: {y} {z}'
            for e, y in ((-1, m.YC0), (1, m.YC1)): h = bpy.context.scene.ray_cast(dg, V((s*1.15, e*8, 3.55)), V((0, -e, 0))); c = h[1]; assert not h[0] or (y-c.y)*e > .3, f'luna tapada: {s} {e} {c}'
print('CORRECTO')
