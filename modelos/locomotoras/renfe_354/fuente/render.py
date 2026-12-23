"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-9.4, -20.5, 2.2), (-.5, -4.0, 1.75), 42), 'lateral': ((-60, 0, 2.3), (0, 0, 2.3), 0), 'techo': ((-8.5, -18.5, 9.5), (0, -3.6, 2.4), 40), 'morro': ((-4.6, -15.6, 2.1), (-.2, -9.1, 1.85), 42), 'bogie': ((-7.4, -7.2, 1.2), (-.9, -5.5, .85), 38), 'frente': ((0, -23, 1.95), (0, -9, 1.85), 80), 'faro': ((-4.2, -11.6, 1.75), (-.55, -9.2, 1.55), 65), 'cab': ((-6.8, -12.9, 2.3), (-1.0, -8.0, 1.9), 48), 'foto': ((6.8, -14.8, 1.9), (.6, -5.0, 1.9), 32)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_354.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; tag = 'r354' if niv == 'LOD0' else 'r354_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; r.shoot(tag, [k])          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
