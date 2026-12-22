"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Railes_18,... cuelga esas cargas de modelos/cargas/acero, una tras otra)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/acero/'
VISTAS = {'tres_cuartos': ((7.6, -12.6, 3.3), (.1, -1.3, 1.15), 38), 'foto': ((-5.4, -9.4, 1.9), (-.2, -2.6, 1.3), 36), 'lateral': ((60, 0, 1.9), (0, 0, 1.9), 0), 'arriba': ((5.5, -11.5, 6.5), (0, -1.6, .9), 36), 'extremo': ((3.4, -10.4, 2.2), (.3, -5.6, 1.2), 42), 'eje': ((4.6, -6.0, .95), (.9, -4.0, .75), 48)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_M1.blend', use_scripts=False, load_ui=False)
        for t in [t for t in n.split(',') if t]: ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{t}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == t); o.parent = bpy.data.objects['Carga']; o.location = (0, 0, 0)
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('m1'+('_'+n.split(',')[0] if n else ''), list(r.V))
if __name__ == '__main__': main()
