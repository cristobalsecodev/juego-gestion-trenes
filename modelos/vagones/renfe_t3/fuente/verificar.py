"""Comprueba los GLB de la T3 contra su ficha: una mitad suelta, la tolva montada con las dos, el volumen y que el balasto no asome al vaciarse."""
import os, sys, json, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import render as rd, modelo as m; f = json.load(open(AQUI+'/../../../../datos/vagones/renfe_t3.json')); SAL = AQUI+'/salida/Renfe_T3'
xs, ys = np.linspace(-1.535, 1.535, 160), np.linspace(m.YO, m.YI, 240); vol = np.mean([[max(0, m.ALTO-m.fondo(x, y)) for x in xs] for y in ys])*m.BOCA_A*m.BOCA_L*2; print(f'volumen a ras {vol:.1f} m3'); assert abs(vol-f['volumen_m3']) < 3.5, 'volumen'
def nube(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def mallas(n): return [o for o in n if o.type == 'MESH' and not o.name.startswith('Ico')]
for k in range(3):
    bpy.ops.wm.read_factory_settings(use_empty=True); n = rd.trae(f'{SAL}_LOD{k}.glb', 0, False); bpy.context.view_layer.update(); O = bpy.data.objects; q = f'_LOD{k}' if k else ''; r = O['Renfe_T3'+q]; [o.data.calc_loop_triangles() for o in mallas(n)]; t = sum(len(o.data.loop_triangles) for o in mallas(n))
    assert {o.name for o in O if o.parent == r} == {a+q for a in ('Caja', 'Detalles', 'Eje_1', 'Eje_2', 'Carga', 'Enganche_1', 'Enganche_2')}, 'piezas'
    for o in mallas(n): assert not any(p.area < 1e-10 for p in o.data.loop_triangles), 'triangulos sin area'; u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert o.name == 'Carga'+q or (u.min() > -.001 and u.max() < 1.001), 'UV fuera de la textura'
    y = [O[f'Eje_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs(y[1].y-y[0].y-f['distancia_ejes_m']) < .001 and abs(y[0].y+y[1].y) < .001 and all(abs(v.z-f['radio_rueda_m']) < .001 for v in y), 'ejes'
    e = [O[f'Enganche_{i}{q}'].matrix_world.translation.y for i in (1, 2)]; assert abs(e[0]+f['enganche_1_m']) < .001 and abs(e[1]-f['enganche_2_m']) < .001, 'enganches'
    pi_ = {x.name.split('.')[0] for o in O if o.animation_data for x in o.animation_data.nla_tracks}; assert pi_ == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
    kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[i].data]) for i in (0, 'Vaciado')]; assert np.allclose(a[:, :2], b[:, :2], atol=1e-4) and all(z < m.fondo(x, y_)+1e-3 for x, y_, z in b) and np.abs(a[:, 0]).max() < m.BOCA_A/2 and all(z > m.fondo(x, y_)-1e-3 for x, y_, z in a) and a[:, 2].max() < 2.55, 'balasto'
    bpy.ops.wm.read_factory_settings(use_empty=True); n = rd.vagon(k); bpy.context.view_layer.update(); p = np.vstack([nube(o) for o in mallas(n) if not o.name.startswith('Carga')]); a, b = p.min(0), p.max(0); d = b-a; print(f'LOD{k}: {t} triangulos por mitad, {2*t} la tolva; montada {d[0]:.2f} x {d[1]:.2f} x {b[2]:.2f} m, pestana {a[2]:.3f}, {os.path.getsize(f"{SAL}_LOD{k}.glb")/1e6:.1f} MB')
    assert 2*t <= (70000, 22000, 6000)[k] and abs(d[1]-f['longitud_m']) < .02 and abs(a[1]+b[1]) < .01 and abs(b[2]-m.ALTO) < .03 and -.04 < a[2] < 0 and d[0] < 3.30, 'medidas de la tolva'
    v = [o.matrix_world.translation for o in n if o.name.startswith('Enganche_2')]; assert (v[0]-v[1]).length < .001, 'las dos mitades no se tocan'
print('CORRECTO')
