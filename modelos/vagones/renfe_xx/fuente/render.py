"""Renders de comprobacion. Uso: python render.py vista vista...   (vista+'_vacio' oculta los troncos; '_medio' y '_fondo' los bajan)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'composicion': ((-15, -21, 5.6), (0, 5.5, 1.9), 38), 'tres_cuartos': ((-8.6, -13.0, 3.9), (-.1, -1.4, 1.8), 40), 'foto': ((-6.6, -10.4, 1.9), (-.2, -2.4, 1.8), 34), 'lateral': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((-5.5, -10.0, 8.5), (0, -1.0, 2.2), 36), 'extremo': ((-3.6, -10.2, 2.9), (.0, -5.8, 1.9), 34), 'extremo2': ((-5.0, 10.6, 3.0), (0, 5.2, 1.8), 34), 'bogie': ((-5.8, -7.2, 1.2), (0, -4.2, .95), 45), 'troncos': ((-2.9, -8.6, 4.9), (0, -4.6, 3.1), 42), 'bajos': ((-5.0, -2.2, .5), (0, .1, .95), 32), 'puerta': ((-4.6, -4.2, 2.5), (-1.4, -4.2, 2.0), 32)}
def main():
    for v in sys.argv[1:] or list(VISTAS):
        k, modo = (v, '') if v in VISTAS else v.rsplit('_', 1)
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_XX.blend', use_scripts=False, load_ui=False); O = bpy.data.objects
        if modo == 'vacio': O['Carga'].hide_render = True
        elif modo: O['Carga'].data.shape_keys.key_blocks['Vaciado'].value = {'medio': .5, 'fondo': 1}[modo]
        if k == 'composicion':                      # detras de la 333, con otro vagon igual
            for n, y in (('locomotoras/renfe_333/Renfe_333', 0), ('vagones/renfe_xx/Renfe_XX', 20.7/2+14.04*1.5)):
                a = set(O); bpy.ops.import_scene.gltf(filepath=f'{co.RAIZ}/{n}_LOD0.glb'); [setattr(o, 'location', (0, y, 0)) for o in O if o not in a and o.parent is None]
            O['Renfe_XX'].location.y = 20.7/2+14.04/2
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('xx'+(f'_{modo}' if modo else ''), list(r.V))
if __name__ == '__main__': main()
