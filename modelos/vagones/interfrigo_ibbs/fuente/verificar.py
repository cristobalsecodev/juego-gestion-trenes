"""Comprueba los GLB del frigorifico Ibbs contra su ficha: medidas, piezas, interior, recorrido de las puertas y que quepan los pales."""
import os, sys, json, glob, bpy, numpy as np; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; pl = m.pl
P = ['Puertas_izq_1', 'Puertas_der_1']; f = json.load(open(f'{pl.co.RAIZ}/../datos/vagones/interfrigo_ibbs.json')); assert abs(m.ANCHO-f['ancho_util_m']) < .01 and abs(m.LARGO-f['largo_util_m']) < 1e-6 and (f['tara_t']+f['carga_max_t'])/2 <= 20, 'ficha'
pl.verificar('Interfrigo_Ibbs', 'interfrigo_ibbs', AQUI+'/salida', (70000, 22000, 6000), (3.11, 3.11, 2.97), (4.15, 4.15, 4.064), lambda k: ('Caja', 'Detalles', *(P if k < 2 else ())), extra={p+'_abrir' for p in P})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=AQUI+'/salida/Interfrigo_Ibbs_LOD0.glb'); O = bpy.data.objects; sc = bpy.context.scene
def pts(n): o = O[n]; return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def rayo(o, d): h = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), o, d); return h[1], h[4].name if h[0] else None
for o in O:
    if o.animation_data:
        for t in o.animation_data.nla_tracks: t.mute = True
bpy.context.view_layer.update(); y0, y1 = -m.YI, m.YI
a, b = [rayo((0, 2.3, 2.2), (e, 0, 0))[0].x for e in (1, -1)]; assert abs(a-b-m.ANCHO) < .01, f'ancho interior {a-b}'; a, b = [rayo((.2, 0, 2.2), (0, e, 0))[0].y for e in (1, -1)]; assert abs(a-b-m.LARGO) < .01, f'largo interior {a-b}'
assert abs(rayo((.3, .2, 2.5), (0, 0, -1))[0].z-f['altura_piso_m']) < .005, 'piso'
for p in P:                                              # cerrada tapa el hueco; abierta lo deja libre, por fuera del costado y sin salirse por el extremo
    s = 1 if 'izq' in p else -1; c = pts(p); hueco = lambda: [y for y in np.arange(-1.6, 1.6, .01) if rayo((s*5, y, 2.2), (-s, 0, 0))[0].x*s < 0]; assert not hueco(), 'cerrada, se ve el interior'
    pl.posar(O[p], p, 61); d = pts(p); assert np.abs((d-c).mean(0)-(s*m.FUERA, s*m.CORRE, 0)).max() < .002, f'recorrido {p}'; assert (d[:, 0]*s).min() > m.XE+.004 and np.abs(d[:, 1]).max() < m.YB-.1, 'abierta, se clava en el costado o se sale'
    h = hueco(); zs = [z for z in np.arange(1.0, 3.7, .01) if rayo((s*5, 0, z), (-s, 0, 0))[0].x*s < 0]; print(p, 'hueco', round(h[-1]-h[0]+.01, 2), 'x', round(zs[-1]-zs[0]+.01, 2)); assert h[-1]-h[0]+.02 >= f['ancho_puerta_m'] and zs[-1]-zs[0]+.02 >= f['alto_puerta_m'], 'hueco de la puerta'
    for q in range(1, 62, 6): pl.posar(O[p], p, q); d = pts(p); assert ((d[:, 0]*s > m.XE+.003) | (np.abs(d[:, 1]) < m.W)).all(), f'roza el marco al abrir (fotograma {q})'
    pl.posar(O[p], None, 1)
ap = lambda x: min(rayo((x, y, 2.5), (0, 0, 1))[0].z for y in np.linspace(y0+.05, y1-.05, 60))
for r in glob.glob(pl.co.RAIZ+'/../datos/cargas/*.json'):
    c = json.load(open(r))
    if c['mercancia'] != 'fruta': continue
    e = [(y-c['longitud_m']/2, y+c['longitud_m']/2) for y in f['huecos_carga_m']]; assert e[0][0] > y0 and all(a[1] < b[0] for a, b in zip(e, e[1:])) and e[-1][1] < y1 and c['anchura_m'] < f['ancho_util_m'] and c['masa_t']*len(e) <= f['carga_max_t'], f'no cabe {c["id"]}'
    libre = min(ap(x) for x in (-c['anchura_m']/2, 0, c['anchura_m']/2))-f['altura_piso_m']-c['altura_m']; print(c['id'], 'holgura bajo el techo', round(libre, 2)); assert libre > .02, 'toca el techo'
print('CORRECTO')
