"""Renders de comprobacion. Uso: python render.py vista vista..."""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((-7.4, -17.2, 2.9), (-.1, -4.6, 2.05), 42), 'foto': ((-7.6, -16.6, 1.9), (-.1, -4.9, 2.2), 36), 'lateral': ((60, 0, 2.4), (0, 0, 2.4), 0), 'frente': ((0, -40, 2.1), (0, 0, 2.1), 0), 'morro': ((-3.0, -15.4, 2.5), (-.05, -8.8, 1.95), 40), 'cabina': ((-4.4, -9.6, 3.9), (-.6, -7.3, 3.2), 36), 'arriba': ((-7.0, -13.5, 8.4), (0, -3.0, 3.2), 38), 'techo': ((-5.0, -8.0, 7.2), (0, -2.6, 3.9), 34), 'bogie': ((-4.8, -7.6, 1.3), (-1.0, -5.7, .75), 34), 'centro': ((-6.0, -3.6, 2.4), (-1.0, 0, 2.0), 32)}
def main():
    for k in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_278.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('278', list(r.V))
        if k == 'lateral': s = bpy.context.scene; s.camera.data.ortho_scale = 22; s.render.resolution_x, s.render.resolution_y = 2000, 620; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
