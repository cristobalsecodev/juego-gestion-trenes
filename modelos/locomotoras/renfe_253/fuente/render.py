"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-8.4, 20.0, 2.5), (-.5, 4.0, 2.1), 40), 'lateral': ((-60, 0, 2.6), (0, 0, 2.6), 0), 'techo': ((-8.5, -17.5, 11.0), (0, -3.0, 2.9), 38), 'morro': ((4.4, -14.6, 2.3), (.1, -8.6, 2.1), 40), 'bogie': ((-7.6, 8.4, 1.4), (-.8, 5.2, .95), 40), 'bajos': ((-7.5, 2.4, 1.3), (-.8, 0, .8), 34), 'foto': ((-15, 27.8, 3.0), (0, 1.5, 2.2), 44)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_253.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; tag = 'r253' if niv == 'LOD0' else 'r253_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; r.shoot(tag, [k])          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
