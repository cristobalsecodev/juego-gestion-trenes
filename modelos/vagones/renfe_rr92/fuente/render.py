"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta levanta la tapa de la boca de carga)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((8.6, -14.0, 3.6), (.1, -1.6, 1.9), 40), 'foto': ((-6.4, 11.6, 1.75), (-.2, 2.6, 2.05), 40), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((5.5, -10.5, 9.0), (0, -1.5, 2.4), 38), 'extremo': ((3.8, -11.6, 3.0), (.1, -7.0, 2.2), 42), 'boca': ((2.6, -3.4, 6.0), (0, -.3, 4.0), 40), 'desague': ((4.2, -2.6, 1.1), (.6, .1, .95), 36), 'placa': ((4.6, -6.6, 1.9), (1.2, -5.4, 1.5), 50)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_RR92.blend', use_scripts=False, load_ui=False)
        if n: bpy.data.objects['Tapa'].rotation_euler[1] = -2.0
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('rr92'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main()
