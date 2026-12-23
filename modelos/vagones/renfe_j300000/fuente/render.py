"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta corre la puerta de ese lado; vista@cargado, ademas, pone dos grupos de pales)"""
import json, os, sys, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import modelo as m; co = m.pl.co
VISTAS = {'tres_cuartos': ((6.4, -10.2, 2.9), (.1, -.7, 1.75), 38), 'testero': ((-6.6, 9.6, 2.6), (0, .8, 1.75), 38), 'lateral': ((30, 0, 1.9), (0, 0, 1.9), 95), 'plataforma': ((3.8, -7.4, 2.5), (.2, -4.0, 1.5), 34), 'arriba': ((6, -8.5, 7.0), (0, -.3, 1.6), 38), 'puerta': ((5.6, -2.6, 2.4), (0, .6, 1.85), 32), 'bajos': ((4.4, -4.8, .8), (.8, -1.8, .9), 34)}
def main():
    r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); f = json.load(open(co.RAIZ+'/../datos/vagones/renfe_j300000.json'))
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_J300000.blend', use_scripts=False, load_ui=False)
        if n: bpy.data.objects['Puertas_izq_1'].location.y = m.CORRE
        for y, c in zip(f['huecos_carga_m'], ('sacos', 'cajas')) if n == 'cargado' else (): b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{co.RAIZ}/cargas/palets/Palets_{c}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in b and o.parent is None and not o.name.startswith('Ico')); o.parent = bpy.data.objects['Carga']; o.location = (0, y, 0)
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]}; r.shoot('j300000'+('_'+n if n else ''), [k])
if __name__ == '__main__': main()
