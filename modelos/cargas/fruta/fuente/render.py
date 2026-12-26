"""Render de comprobacion. Uso: python render.py [piezas]   (dentro del Ibbs: su render.py, vista puerta@cargado)"""
import os, sys, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); VISTAS = {'piezas': ((5.2, -7.4, 3.0), (0, 0, .75), 36)}
def main():
    for v in sys.argv[1:] or list(VISTAS): bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Palets.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('fruta', [v])
if __name__ == '__main__': main()
