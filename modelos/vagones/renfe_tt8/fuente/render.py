"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta abre la tapa; vista@vacia, ademas, baja el grano)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((8.4, -13.2, 3.6), (.1, -1.6, 1.9), 40), 'foto': ((6.4, -9.8, 1.9), (.2, -2.0, 2.2), 32), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((5.5, -10.5, 9.0), (0, -1.5, 2.4), 38), 'extremo': ((4.6, -11.6, 2.6), (.1, -6.6, 2.2), 38), 'boca': ((1.9, -8.6, 6.4), (0, -4.6, 3.95), 40), 'escala': ((-6.4, 4.6, 2.6), (0, .6, 2.1), 34), 'bajos': ((4.6, -4.4, .8), (.3, -2.0, .95), 34)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_TT8.blend', use_scripts=False, load_ui=False)
        if n: bpy.data.objects['Tapa'].rotation_euler[1] = -2.0
        if n == 'vacia': bpy.data.objects['Carga'].data.shape_keys.key_blocks['Vaciado'].value = 1
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('tt8'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main()
