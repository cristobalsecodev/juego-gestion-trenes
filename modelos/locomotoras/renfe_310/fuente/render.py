"""Renders de comprobacion. Uso: python render.py vista vista..."""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'foto': ((21.79, -34.52, 8.87), (2.36, -4.88, 2.54), 105), 'tres_cuartos': ((7.5, -14.5, 3.6), (.0, -.9, 2.0), 42), 'derecha': ((-9.5, -12.0, 2.3), (0, -.6, 2.0), 40), 'cola': ((8.0, 14.0, 3.4), (0, .9, 2.0), 42), 'lateral': ((60, 0, 2.3), (0, 0, 2.3), 0), 'arriba': ((8.0, -12.0, 9.5), (0, -.6, 2.2), 40), 'cabina': ((3.6, -9.8, 3.6), (.1, -5.3, 2.7), 42), 'bogie': ((5.2, -6.6, 1.5), (0, -3.2, .8), 45)}
def main():
    for k in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_310.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('310', list(r.V))
if __name__ == '__main__': main()
