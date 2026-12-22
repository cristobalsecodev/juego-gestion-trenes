"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Contenedor_20_Rojo,Contenedor_20_Gris... cuelga esas cargas, repartidas)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/contenedores/'
VISTAS = {'puertas': ((8.5, 15.0, 4.2), (0, 4.0, 1.7), 36), 'tres_cuartos': ((8.8, -15.5, 3.6), (.1, -3.2, .9), 38), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((6.5, -14.5, 8.5), (0, -3.0, .8), 36), 'extremo': ((3.6, -13.2, 2.3), (.2, -8.6, .95), 42), 'centro': ((6.5, -5.5, 1.7), (0, 0, .7), 38), 'bogie': ((6.0, -8.8, 1.2), (0, -6.6, .7), 48)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_MMC3.blend', use_scripts=False, load_ui=False); n = [t for t in n.split(',') if t]
        L = [12.192 if '_40' in t else 6.096 for t in n]; y = -sum(L)/2
        for t, l in zip(n, L): ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{t}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == t); o.parent = bpy.data.objects['Carga']; o.location = (0, y+l/2, 0); y += l
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('mmc3'+('_carga' if n else ''), list(r.V))
if __name__ == '__main__': main()
