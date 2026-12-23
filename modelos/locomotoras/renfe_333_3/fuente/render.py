"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((8.6, 24.5, 2.3), (.3, 5.6, 2.1), 38), 'lateral': ((60, 0, 2.6), (0, 0, 2.6), 0), 'techo': ((9.5, 16.5, 10.5), (0, 4.2, 3.0), 40), 'morro': ((3.6, 17.2, 2.3), (.05, 10.6, 2.15), 40), 'bogie': ((7.4, 9.6, 1.5), (.9, 7.2, .95), 44), 'bajos': ((8.5, 1.5, 1.3), (.8, .3, .9), 44), 'ventanilla': ((6.0, 11.6, 2.8), (1.2, 9.4, 2.4), 40), 'cab1': ((-9.6, -23.0, 2.6), (-.3, -6.2, 2.1), 38), 'foto': ((13.5, 27.5, 3.4), (0, 2.0, 2.1), 44)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_333_3.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    r.DEST = AQUI+'/salida'; tag = 'r3333' if niv == 'LOD0' else 'r3333_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; r.shoot(tag, [k])          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
