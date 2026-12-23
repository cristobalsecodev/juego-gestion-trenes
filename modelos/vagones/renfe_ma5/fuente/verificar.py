"""Comprueba los GLB del MA5 contra su ficha: una mitad suelta, el vagon montado con las dos, y que los coches no tocan el piso de arriba."""
import bpy, os, sys, json, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import render as rd; f = rd.ficha('vagones/renfe_ma5'); SAL = AQUI+'/salida/Renfe_MA5'; TOPE = (70000, 22000, 6000); ALTO = 3.61; from mathutils import Vector as V
def limpia(): bpy.ops.wm.read_factory_settings(use_empty=True)
def nube(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
for k in range(3):
    limpia(); r, n = rd.trae(f'{SAL}_LOD{k}.glb'); bpy.context.view_layer.update(); q = f'_LOD{k}' if k else ''; O = bpy.data.objects; ms = [o for o in n if o.type == 'MESH' and not o.name.startswith('Ico')]; [o.data.calc_loop_triangles() for o in ms]; t = sum(len(o.data.loop_triangles) for o in ms); p = np.vstack([nube(o) for o in ms]); lo, hi = p.min(0), p.max(0)
    assert r.name == 'Renfe_MA5'+q and {o.name for o in O if o.parent == r} == {a+q for a in ('Caja', 'Detalles', 'Eje_1', 'Eje_2', 'Carga', 'Enganche_1', 'Enganche_2')}|({'Mallas'} if k == 0 else set()), 'piezas'
    for o in ms: assert sum(t.area < 1e-10 for t in o.data.loop_triangles) == 0, 'triangulos sin area'; u = np.array([l.uv[:] for l in o.data.uv_layers[0].data]); assert o.name == 'Mallas' or (u.min() > -.001 and u.max() < 1.001), 'UV fuera de la textura'
    y = [O[f'Eje_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs(y[1].y-y[0].y-f['distancia_ejes_m']) < .001 and abs(y[0].y+y[1].y) < .001 and all(abs(v.z-f['radio_rueda_m']) < .001 for v in y), 'ejes'
    assert O['Carga'+q].type == 'EMPTY' and abs(O['Carga'+q].matrix_world.translation.z-f['altura_piso_m']) < .001 and abs(f['pisos'][1]['altura_m']+f['altura_piso_m']-f['altura_piso_superior_m']) < .001, 'pisos'
    e = [O[f'Enganche_{i}{q}'].matrix_world.translation.y for i in (1, 2)]; assert abs(e[0]+f['enganche_1_m']) < .001 and abs(e[1]-f['enganche_2_m']) < .001 and abs(lo[1]-e[0]) < .01, 'enganches'
    pi_ = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}; assert pi_ == ({'Ruedas_avance'} if k == 0 else set()), 'animaciones'
    limpia(); n = rd.vagon(None, k); bpy.context.view_layer.update(); p = np.vstack([nube(o) for o in n if o.type == 'MESH' and not o.name.startswith('Ico')]); a, b = p.min(0), p.max(0); d = b-a; print(f'LOD{k}: {t} triangulos por mitad, {2*t} el vagon; montado {d[0]:.2f} x {d[1]:.2f} x {b[2]:.2f} m, pestana {a[2]:.3f}, {os.path.getsize(f"{SAL}_LOD{k}.glb")/1e6:.1f} MB')
    assert 2*t <= TOPE[k] and abs(d[1]-f['longitud_m']) < .02 and abs(a[1]+b[1]) < .01 and abs(b[2]-ALTO) < .03 and -.04 < a[2] < 0 and abs(d[0]-(3.00, 3.00, 2.89)[k]) < .03, 'medidas del vagon'
    v = sorted(o.matrix_world.translation.y for o in n if o.name.startswith('Enganche_2')); assert abs(v[1]-v[0]) < .001, 'las dos mitades no se tocan'
for c in rd.CARGAS:                                          # sobre la carroceria de cada coche no hay nada del vagon a menos de 1 cm, y el coche toca el piso
    limpia(); n = rd.vagon(c, 0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene; m = 9; s = []
    for o in [o for o in n if o.name.startswith('Pintura')]:
        p = nube(o); veh = {o.name}|{h.name for h in o.parent.children}
        for x, y, z in p[p[:, 2] > p[:, 2].max()-.12]:
            z += .0005; h = sc.ray_cast(dg, (x, y, z), (0, 0, 1), distance=2)
            while h[0] and h[4].name in veh: z = h[1].z+.0005; h = sc.ray_cast(dg, (x, y, z), (0, 0, 1), distance=2)
            m = min(m, h[1].z-z) if h[0] else m
        r = next(h for h in o.parent.children if h.name.startswith('Vehiculo')); q = nube(r); y0 = q[q[:, 2] < q[:, 2].min()+.002]; x, y, z = y0[0]; r = []
        for g in [i for i in n if i.name.startswith(('Caja', 'Detalles'))]: M = g.matrix_world.inverted(); h = g.ray_cast(M @ V((x*.97, y, z+.04)), M.to_3x3() @ V((0, 0, -1)), distance=.2); r += [abs((g.matrix_world @ h[1]).z-z)] if h[0] else []
        s.append(min(r, default=9))
    print(f'{c}: {len(s)} coches, holgura minima bajo el piso de arriba {m*100:.1f} cm, separacion maxima del piso {max(s)*1000:.0f} mm'); assert len(s) == 12 and m > .01 and max(s) < .02, 'los coches no encajan'
print('CORRECTO')
