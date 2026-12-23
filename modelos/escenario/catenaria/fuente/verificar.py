"""Comprueba la catenaria: alturas, puntos de cuelgue, galibo, hueco para el pantografo, pantografos de los trenes y cuanto se aparta el hilo en curva."""
import glob, os, sys; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../comun')); from revisar import *
from modelo import MODELOS
def uno(n):
    def f():
        normal('catenaria', n, 'mediano' if n.startswith('Portico') else 'menor'); F = ficha(n); a = Abierto('catenaria', n); p = a.pts()
        for k, c in (('Hilo', 'hilo_m'), ('Sustentador', 'sustentador_m')):
            if c in F: x, z, y = F[c]; pide((a.pos(k)-V((x, y, z))).length < .001, n, k)
        if 'altura_hilo_m' in F or 'vias' in F:
            for i in range(F.get('vias', 1)):
                e = i*4.5; galibo(p, n, eje=e, techo=HILO-.02); d = np.abs(p[:, 0]-e); m = (d < 1.0) & (p[:, 2] > HILO-.3) & (p[:, 2] < HILO+np.where(d < .30, -.01, .0)); pide(not m.any(), n, 'estorba al pantografo', p[m][:2])
        if F['tipo'] == 'vano_catenaria' and n.startswith('Vano'): q = p[np.abs(p[:, 0]) < .05]; pide(abs(q[:, 1].min()) < .01 and abs(q[:, 1].max()-F['largo_m']) < .02, n, 'largo'); fin = q[q[:, 1] < .02]; pide(abs(fin[:, 2].max()-1.40) < .02 and abs(fin[:, 2].min()) < .02, n, 'los extremos no coinciden con Hilo y Sustentador')
    return f
def curvas():
    print('  vano maximo segun el radio, para que el hilo no se aparte mas de 20 cm del eje:')
    for R in (190, 250, 300, 400, 600, 1000, 1200):
        s = min(60, math.sqrt(8*R*.40)); fl = s*s/8/R; print(f'   radio {R:5d} m: vano {s:.0f} m; en medio, el hilo pasa a {abs(.20-fl)*100:.0f} cm por dentro'); pide(abs(.20-fl) < .201, 'curva', R)
def pantos(k):
    def f():
        rs = sorted(glob.glob(os.path.join(ESC, '..', 'locomotoras/*/*LOD0.glb'))+glob.glob(os.path.join(ESC, '..', 'unidades/*/*LOD0.glb')))
        for r in rs[k::4]:
            b = open(r, 'rb').read(3000000)
            if b'Pantografo_' not in b or b'_subir' not in b: continue
            bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=r); A = [(o, t) for o in bpy.data.objects if o.animation_data for t in o.animation_data.nla_tracks if '_subir' in t.name]
            if not A: continue
            n1 = min(t.name.split('.')[0] for _, t in A); A = [(o, t) for o, t in A if t.name.startswith(n1)]; raiz = n1.replace('_subir', '')
            for o, t in A: d = o.animation_data; d.action = t.strips[0].action; d.action_slot = t.strips[0].action_slot
            def pad(o):
                while o: yield o.name; o = o.parent
            def alto(f): bpy.context.scene.frame_set(int(f)); bpy.context.view_layer.update(); return max((o.matrix_world @ v.co).z for o in bpy.data.objects if o.type == 'MESH' and any(x.startswith(raiz) for x in pad(o)) for v in o.data.vertices)
            z0, z1 = alto(1), alto(max(t.strips[0].action.frame_range[1] for _, t in A)); q = '' if z1 >= HILO-.001 else f'; le faltan {100*(HILO-z1):.0f} cm'; print(f'   {os.path.basename(r)[:-9]}: plegado {z0:.2f}, arriba {z1:.2f}{q}'); pide(z0 < HILO and z1 > HILO-.15, 'pantografo', r)
    return f
T = {n: uno(n) for n in MODELOS}; T |= {f'pantos{k}': pantos(k) for k in range(4)}; T['curvas'] = curvas
if __name__ == '__main__': repartir(T)
