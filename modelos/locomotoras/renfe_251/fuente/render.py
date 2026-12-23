"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((8.2, 21.0, 2.6), (.5, 4.2, 2.15), 40), 'lateral': ((60, 0, 2.6), (0, 0, 2.6), 0), 'lateral_b': ((-60, 0, 2.6), (0, 0, 2.6), 0), 'techo': ((-8.5, -18.5, 11.0), (0, -3.2, 2.9), 38), 'morro': ((4.6, 15.6, 2.4), (.1, 9.6, 2.2), 40), 'bogie': ((-8.6, -7.2, 1.5), (-.6, -1.6, 1.15), 34), 'foto': ((-7.5, -24.9, 1.25), (.2, -5.0, 2.3), 36)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_251.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; tag = 'r251' if niv == 'LOD0' else 'r251_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; r.shoot(tag, [k])          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
