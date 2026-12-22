"""Renders de comprobacion. Uso: python render.py vista vista...   (vista+'_vacia' oculta la carga)"""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-10.5, -17.5, 2.9), (-.2, -2.6, 1.75), 42), 'foto': ((9.0, -13.2, 1.75), (.9, -5.2, 2.0), 42), 'lateral': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((-8, -13, 10.5), (0, -1.2, 2.4), 36), 'extremo': ((-3.6, -12.6, 2.9), (-.1, -7.3, 1.6), 42), 'bogie': ((-6.2, -9.0, 1.1), (0, -6.35, .75), 50), 'interior': ((-3.5, -9.5, 8.5), (0, -2.2, 2.6), 42)}
def main():
    a = sys.argv[1:]
    for v in a or list(VISTAS):
        vacia = v.endswith('_vacia'); k = v.removesuffix('_vacia'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_TT4.blend', use_scripts=False, load_ui=False)
        for o in bpy.data.objects:
            if o.name == 'Carga': o.hide_render = vacia
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}
        r.shoot('tt4'+('_vacia' if vacia else ''), list(r.V))
if __name__ == '__main__': main()
