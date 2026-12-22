"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Railes_18,... cuelga esas cargas de modelos/cargas/acero, una tras otra)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/acero/'
VISTAS = {'tres_cuartos': ((8.8, -15.5, 3.6), (.1, -3.2, 1.1), 38), 'foto': ((5.2, -13.6, 1.3), (.3, -4.3, 1.35), 38), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((6.5, -14.5, 8.5), (0, -3.0, .8), 36), 'extremo': ((3.6, -13.2, 2.3), (.2, -8.6, 1.05), 42), 'centro': ((6.5, -5.5, 1.7), (0, 0, .9), 38), 'bogie': ((6.0, -8.8, 1.2), (0, -6.6, .7), 48)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_MM2.blend', use_scripts=False, load_ui=False)
        for t in [t for t in n.split(',') if t]: ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{t}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == t); o.parent = bpy.data.objects['Carga']; o.location = (0, 0, 0)
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('mm2'+('_'+n.split(',')[0] if n else ''), list(r.V))
if __name__ == '__main__': main()
