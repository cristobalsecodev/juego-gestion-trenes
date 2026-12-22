"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-8.4, -18.6, 2.7), (-.4, -3.7, 2.15), 46), 'lateral': ((-60, 0, 2.68), (0, 0, 2.68), 0), 'techo': ((-7.5, -16, 10.5), (0, -2.2, 2.9), 38), 'morro': ((-4.2, -13.8, 2.6), (-.2, -8.0, 2.15), 42), 'bogie': ((-7.0, -8.0, 1.2), (0, -5.0, .85), 46), 'frente': ((0, -40, 2.2), (0, 0, 2.3), 0), 'foto': ((9.5, 13.0, 2.3), (.6, 1.4, 2.35), 32)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_269.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; vs = [('lado' if v == 'lateral' else v) for v in a or list(VISTAS)]; r.V = {('lado' if k == 'lateral' else k): v for k, v in VISTAS.items()}
    r.shoot('r269' if niv == 'LOD0' else 'r269_'+niv, vs)
if __name__ == '__main__': main()
