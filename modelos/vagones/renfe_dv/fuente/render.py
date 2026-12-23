"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta corre las puertas)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((6.9, -10.2, 3.3), (.1, -.7, 1.85), 38), 'foto': ((4.8, -9.6, 2.0), (.1, -1.6, 2.0), 36), 'lateral': ((60, 0, 1.9), (0, 0, 1.9), 0), 'otro_lado': ((-6.6, 9.4, 3.0), (0, .8, 1.85), 36), 'jefe': ((5.4, -4.6, 2.5), (1.2, -2.9, 2.2), 36), 'puerta': ((6.0, 2.4, 2.4), (.6, .5, 2.1), 34)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_DV.blend', use_scripts=False, load_ui=False)
        for l in ('izq', 'der') if n else (): bpy.data.objects[f'Puertas_{l}_1'].location[1] = 1.86
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('dv'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main()
