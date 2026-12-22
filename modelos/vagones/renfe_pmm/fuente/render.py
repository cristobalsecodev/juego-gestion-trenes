"""Renders de comprobacion. Uso: python render.py vista vista...   (vista+'@Leopard_2E' cuelga ese carro del vagon)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/carros/'
VISTAS = {'tres_cuartos': ((-9.0, -12.2, 3.4), (-.1, -1.2, 1.2), 42), 'lateral': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((-6.5, -9.5, 8.5), (0, -.6, 1.3), 36), 'extremo': ((-3.4, -10.0, 2.6), (-.1, -5.6, 1.15), 42), 'bogie': ((-6.0, -6.4, 1.2), (0, -3.6, .75), 50)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_PMM.blend', use_scripts=False, load_ui=False)
        if n: ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{n}_LOD0.glb'); next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == n).parent = bpy.data.objects['Carga']
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('pmm'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main()
