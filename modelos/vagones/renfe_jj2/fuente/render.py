"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@izq_1 abre esa puerta)"""
import os, sys, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; co = m.pl.co
VISTAS = {'tres_cuartos': ((9.0, -16.5, 3.4), (.2, -3.0, 1.9), 36), 'foto': ((13.5, -10.5, 1.9), (0, -.6, 1.9), 30), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'extremo': ((4.6, -15.2, 2.7), (.2, -9.8, 2.1), 40), 'arriba': ((9, -15, 9), (0, -2, 1.8), 36), 'abierta': ((8.6, -9.5, 2.9), (0, -3.9, 1.9), 30), 'bajos': ((5.2, -5.6, 1.1), (1.2, -7.2, 1.0), 40)}
if __name__ == '__main__':
    r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_JJ2.blend', use_scripts=False, load_ui=False)
        for p in [p for p in n.split(',') if p]: bpy.data.objects['Puertas_'+p].location = ((1 if 'izq' in p else -1)*m.SALE, (1 if p[-1] == '1' else -1)*m.CORRE, 0)
        r.DEST = AQUI+'/salida'; r.V = {k if k != 'lateral' else 'lado': VISTAS[k]}; r.shoot('jj2'+('_'+n.split(',')[0] if n else ''), list(r.V))
