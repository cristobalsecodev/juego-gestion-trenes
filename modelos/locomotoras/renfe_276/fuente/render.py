"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-9.4, -20.8, 2.5), (-.5, -3.6, 2.0), 40), 'lateral': ((-60, 0, 2.3), (0, 0, 2.3), 0), 'techo': ((-8.0, -17.5, 10.0), (0, -3.4, 3.0), 38), 'morro': ((-4.2, -15.2, 2.4), (-.1, -8.7, 2.05), 40), 'bogie': ((-7.4, -7.0, 1.2), (-1.0, -4.7, .85), 36), 'frente': ((0, -23, 2.1), (0, -9, 2.0), 80), 'faro': ((-3.2, -11.8, 2.3), (-.5, -8.8, 1.95), 62), 'cab': ((-6.6, -12.0, 3.0), (-1.2, -7.6, 2.4), 44), 'panto': ((6.5, 10.5, 6.6), (0, 4.6, 4.5), 45), 'foto': ((-5.97, -14.45, 1.27), (-.9, -5.0, 2.0), 32)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_276.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; tag = 'r276' if niv == 'LOD0' else 'r276_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; r.shoot(tag, [k])          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
