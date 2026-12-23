"""Renders de comprobacion. Uso: python render.py vista vista..."""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((6.2, -9.6, 2.7), (.1, -.7, 1.95), 38), 'derecha': ((-6.0, -9.4, 3.0), (-.1, -.7, 1.95), 38), 'detras': ((5.4, 9.8, 2.9), (0, .8, 2.0), 38), 'lateral': ((60, 0, 2.2), (0, 0, 2.2), 0), 'frente': ((0, -40, 2.1), (0, 0, 2.1), 0), 'fondo': ((0, 40, 2.1), (0, 0, 2.1), 0), 'cabina': ((4.2, -2.2, 4.0), (.4, 1.3, 3.2), 34), 'arriba': ((5.6, -7.2, 7.0), (0, -.3, 2.6), 36), 'bielas': ((4.4, -4.0, 1.2), (1.0, -.6, .75), 34)}
def main():
    for k in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_303.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('303', list(r.V))
        if k == 'lateral': s = bpy.context.scene; s.camera.data.ortho_scale = 11; s.render.resolution_x, s.render.resolution_y = 2000, 960; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
