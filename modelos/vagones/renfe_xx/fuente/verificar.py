"""Reimporta los GLB y comprueba medidas, piezas, animacion y carga. Falla si algo no cuadra con la ficha de Renfe."""
import bpy, math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from modelo import XI, YI, PISO, ALTO, tex
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))+'/salida'
MAX = (70000, 22000, 6000); assert tex.PY+tex.PC+8+tex.FRENTE[3] <= tex.N, 'el atlas se sale'
print(f'interior {2*XI*2*YI:.1f} m2, {2*XI*2*YI*2:.1f} m3'); assert abs(4*XI*YI-35.3) < .1 and abs(8*XI*YI-70) < 1, 'superficie o volumen'
def rayo(o, d):                                          # que se ve desde un punto, en todo el modelo
    h = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d); return h[1], (h[4].name if h[0] else None)
for k in (0, 1, 2):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{OUT}/Renfe_XX_LOD{k}.glb'); bpy.context.view_layer.update()
    O = bpy.data.objects; q = f'_LOD{k}' if k else ''; n = 0; lo = np.full(3, 9e9); hi = -lo; M = {}
    for o in O:
        if o.type != 'MESH' or o.name.startswith('Ico'): continue
        o.data.calc_loop_triangles(); n += len(o.data.loop_triangles); p = np.array([o.matrix_world @ v.co for v in o.data.vertices]); M[o.name] = p; assert np.isfinite(p).all()
        if o.name != 'Carga'+q: lo = np.minimum(lo, p.min(0)); hi = np.maximum(hi, p.max(0))
    d = hi-lo; pistas = {t.name.split('.')[0] for o in O if o.animation_data for t in o.animation_data.nla_tracks}; cg = M['Carga'+q]
    print(f'LOD{k}: {n} triangulos, {d[0]:.2f} x {d[1]:.2f} x {hi[2]:.2f} m, carga hasta {cg[:, 2].max():.2f} m, pestana {lo[2]:.3f}, materiales {[m.name for m in bpy.data.materials]}, texturas {[tuple(i.size) for i in bpy.data.images if i.size[0]]}, pistas {pistas}, {os.path.getsize(f"{OUT}/Renfe_XX_LOD{k}.glb")/1e6:.1f} MB')
    assert n <= MAX[k] and abs(d[1]-14.04) < .01 and abs(lo[1]+hi[1]) < .01 and abs(hi[2]-ALTO) < .005 and d[0] < 3.10 and -.04 < lo[2] < 0, 'medidas o triangulos fuera de rango'
    assert O['Renfe_XX'+q].parent is None and all(O[a+q].parent == O['Renfe_XX'+q] for a in ('Caja', 'Detalles', 'Carga', 'Bogie_1', 'Bogie_2')), 'jerarquia'
    piv = [O[f'Bogie_{i}{q}'].matrix_world.translation for i in (1, 2)]; assert abs((piv[1]-piv[0]).length-9) < .001 and piv[0].y < 0, 'pivotes'
    ej = [O[f'Eje_{i}{q}'] for i in range(1, 5)]; ys = [e.matrix_world.translation.y for e in ej]; assert [e.parent.name for e in ej] == [f'Bogie_{i}{q}' for i in (1, 1, 2, 2)] and ys == sorted(ys) and all(abs(e.matrix_world.translation.z-.46) < .001 for e in ej), 'ejes'
    kb = O['Carga'+q].data.shape_keys.key_blocks; a, b = [np.array([p.co[:] for p in kb[m].data]) for m in (0, 'Vaciado')]
    assert np.abs(a[:, 0]).max() < XI and np.abs(a[:, 1]).max() < YI and np.abs(a[:, :2]-b[:, :2]).max() < 1e-4, 'los troncos se salen de la caja'       # solo bajan, asi que basta con mirar la planta
    assert 3.40 < a[:, 2].max() < 3.60 and b[:, 2].max() < 1.75 and b[:, 2].min() > PISO-.03, 'altura de la carga'
    for f in (0, .5, 1):                                   # mirando desde arriba no puede verse el piso entre los troncos
        kb['Vaciado'].value = f; bpy.context.view_layer.update(); v = [rayo((x, y, 6), (0, 0, -1))[1] for x in (-.8, 0, .8) for y in np.linspace(-5.9, 5.9, 60)]; pc = sum(t != 'Carga'+q for t in v)/len(v)
        if f < 1: assert pc < .01, f'se ve el piso ({pc:.0%}, vaciado {f})'
    O['Carga'+q].hide_set(True); O['Carga'+q].hide_viewport = True; bpy.context.view_layer.update(); p, t = rayo((.3, .2, 6), (0, 0, -1)); assert t == 'Caja'+q and abs(p.z-PISO) < .025, 'altura del piso'      # y sin carga, el piso esta donde dice la ficha
    p, _ = rayo((0, .2, 2.2), (1, 0, 0)); r_, _ = rayo((0, .2, 2.2), (-1, 0, 0)); assert abs(p.x-r_.x-2.76) < .01, 'anchura interior'
    p, _ = rayo((.2, 0, 2.2), (0, 1, 0)); r_, _ = rayo((.2, 0, 2.2), (0, -1, 0)); assert abs(p.y-r_.y-12.80) < .01, 'largo interior'
    if k == 0: assert 'Ruedas_avance' in pistas, 'falta la animacion'
print('CORRECTO')
