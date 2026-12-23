"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta levanta las tapas de las bocas de carga)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((8.0, -12.6, 3.4), (.1, -1.3, 1.95), 40), 'foto': ((-5.4, 9.0, 2.0), (-.2, 2.0, 2.2), 32), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((5.0, -9.5, 8.6), (0, -1.0, 2.4), 38), 'extremo': ((3.9, -10.4, 2.9), (.1, -5.8, 2.2), 38), 'boca': ((2.7, -4.9, 6.0), (0, -1.9, 4.1), 40), 'descarga': ((4.2, -4.3, 1.2), (.7, -1.9, .85), 36), 'faldon': ((4.6, 7.4, 2.1), (.9, 4.6, 1.7), 40)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_TTC9.blend', use_scripts=False, load_ui=False)
        if n: bpy.data.objects['Tapa_1'].rotation_euler[1] = bpy.data.objects['Tapa_2'].rotation_euler[1] = -2.0
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('ttc9'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main()
