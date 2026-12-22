"""Renders de comprobacion. Uso: python render.py vista vista...   (vista+'_abierta' abre la tapa; '_vacia' la abre y baja el grano)"""
import math, os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'composicion': ((-16, -22, 4.2), (0, 5.5, 1.8), 38), 'tres_cuartos': ((-9.2, -13.2, 2.7), (-.1, -1.6, 2.0), 40), 'foto': ((-7.2, -10.6, 1.7), (-.2, -2.6, 2.15), 34), 'lateral': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((-6.5, -10.5, 9.5), (0, -.8, 2.8), 36), 'extremo': ((-3.8, -10.2, 3.2), (.0, -5.6, 2.3), 34), 'extremo2': ((-5.0, 10.6, 3.0), (0, 5.2, 2.1), 34), 'bogie': ((-5.8, -7.4, 1.1), (0, -4.3, .8), 45), 'boca': ((-2.6, -8.0, 6.6), (0, -3.6, 3.95), 40), 'bajos': ((-5.0, -2.2, .5), (0, .1, .95), 32)}
def main():
    for v in sys.argv[1:] or list(VISTAS):
        k, _, modo = v.partition('_') if v not in VISTAS else (v, '', '')
        if v.startswith('tres_cuartos'): k, modo = 'tres_cuartos', v[13:]
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_TT5.blend', use_scripts=False, load_ui=False); O = bpy.data.objects
        if modo: O['Tapa'].rotation_euler[1] = -math.radians(115)
        if modo == 'vacia': O['Carga'].data.shape_keys.key_blocks['Vaciado'].value = 1
        if modo == 'media': O['Carga'].data.shape_keys.key_blocks['Vaciado'].value = .5
        if k == 'composicion':                      # detras de la 333, con otra tolva igual
            for n, y in (('locomotoras/renfe_333/Renfe_333', 0), ('vagones/renfe_tt5/Renfe_TT5', 20.7/2+14.16/2+14.16)):
                a = set(O); bpy.ops.import_scene.gltf(filepath=f'{co.RAIZ}/{n}_LOD0.glb'); [setattr(o, 'location', (0, y, 0)) for o in O if o not in a and o.parent is None]
            O['Renfe_TT5'].location.y = 20.7/2+14.16/2
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('tt5'+(f'_{modo}' if modo else ''), list(r.V))
if __name__ == '__main__': main()
