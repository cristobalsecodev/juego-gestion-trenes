"""Render de comprobacion. Uso: python render.py [piezas] [detras] [lado] [vagon]"""
import json, os, sys, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); VISTAS = {'piezas': ((5.6, -9.6, 2.9), (.15, 0, .55), 40), 'detras': ((5.6, 9.6, 3.1), (.15, 0, .55), 40), 'noventa': ((-.2, -7.2, 1.9), (-2.35, -.3, .62), 52), 'actuales': ((4.9, -7.4, 2.0), (2.6, -.3, .65), 52), 'noventa_zaga': ((-.2, 7.2, 2.0), (-2.35, .3, .62), 52), 'actuales_zaga': ((4.9, 7.4, 2.1), (2.6, .3, .65), 52), 'costado': ((14, 0, 1.0), (0, 0, .7), 70), 'costado_90': ((-14, 0, 1.0), (0, 0, .7), 70)}
def main():
    for v in sys.argv[1:] or list(VISTAS): bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Turismos.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('turismos', [v])
if __name__ == '__main__': main()
