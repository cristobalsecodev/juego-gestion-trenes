"""Renders de comprobacion. Uso: python render.py AMX_30E M_47:atras M_41:arriba ...
vagon@M_47 y vagon_lado@M_47 lo cargan en una MM1; tren pone los tres detras de una 269, y tren_actual, dos Leopardos y un Pizarro en PMM detras de una Euro 4000 (usan los GLB ya publicados del vagon y la locomotora)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); r.DEST = AQUI+'/salida'
VISTAS = {'': ((-6.8, -11.0, 3.6), (0, -1.1, 1.15), 40), 'atras': ((7.2, 8.6, 3.8), (0, -.2, 1.15), 42), 'arriba': ((-5.0, -6.5, 8.5), (0, -.6, 1.2), 38), 'cadena': ((-5.2, -4.6, 1.3), (-.9, -1.7, .85), 40), 'lado': ((-60, 0, 1.6), (0, -.8, 1.6), 0)}
def traer(ruta, y=0, padre=None):
    ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); nu = [o for o in bpy.data.objects if o not in ant]; bpy.context.view_layer.update(); raiz = next(o for o in nu if o.parent is None and o.type == 'EMPTY')
    if padre: raiz.parent = padre
    raiz.location.y += y; return next((o for o in nu if o.name.split('.')[0] == 'Carga'), None)
MM1 = co.RAIZ+'/vagones/renfe_mm1/Renfe_MM1_LOD0.glb'; PMM = co.RAIZ+'/vagones/renfe_pmm/Renfe_PMM_LOD0.glb'; ACTUALES = ('Leopard_2E', 'Pizarro')
CON = {'vagon': ((-9.0, -12.6, 3.6), (-.1, -1.0, 1.75), 42), 'vagon_lado': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'tren_actual': ((-15.5, -15.0, 4.1), (0, 5.0, 2.0), 32), 'tren': ((-15.5, -15.5, 3.9), (0, 5.5, 1.9), 32)}
def main():
    for a in sys.argv[1:] or ['AMX_30E', 'M_47', 'M_41']:
        if a.split('@')[0] in CON:
            bpy.ops.wm.read_factory_settings(use_empty=True); k, _, n = a.partition('@')
            if k == 'tren':
                traer(co.RAIZ+'/locomotoras/renfe_269/Renfe_269_LOD0.glb', -8.7-6.9-.05)
                for i, c in enumerate(('AMX_30E', 'M_47', 'M_41')): traer(f'{AQUI}/salida/{c}_LOD0.glb', 0, traer(MM1, 13.7*i))
            elif k == 'tren_actual':
                traer(co.RAIZ+'/locomotoras/euro_4000/Euro_4000_LOD0.glb', -23.02/2-6.48-.05)
                for i, c in enumerate(('Leopard_2E', 'Pizarro', 'Leopard_2E')): traer(f'{AQUI}/salida/{c}_LOD0.glb', 0, traer(PMM, 12.98*i))
            else: traer(f'{AQUI}/salida/{n}_LOD0.glb', 0, traer(PMM if n in ACTUALES else MM1))
            r.V = {'lado' if k == 'vagon_lado' else 'v': CON[k]}; r.shoot(a.replace('@', '_'), list(r.V)); continue
        n, _, v = a.partition(':'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/{n}_LOD0.glb'); r.V = {'lado' if v == 'lado' else 'v': VISTAS[v]}; r.shoot(n+('_'+v if v else ''), list(r.V))
if __name__ == '__main__': main()
