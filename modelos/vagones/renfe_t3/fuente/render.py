"""Renders de comprobacion, con las dos mitades. Uso: python render.py vista vista@vacia ...   (vista@vacia, sin balasto)"""
import json, os, sys, bpy; from math import pi; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
VISTAS = {'tres_cuartos': ((7.6, -12.4, 3.5), (.1, -2.6, 1.2), 38), 'foto': ((6.4, -9.6, 1.5), (0, -3.9, 1.4), 32), 'lateral': ((60, 0, 1.4), (0, 0, 1.4), 0), 'arriba': ((6.6, -9.4, 7.2), (0, -2.0, 1.2), 38), 'centro': ((5.6, -1.6, 2.7), (.2, .3, 1.35), 34), 'bajos': ((4.6, -6.2, .8), (.8, -3.9, .75), 34), 'boca': ((3.2, -7.2, 4.4), (0, -3.6, 1.5), 34)}
def trae(ruta, y, giro):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); n = [o for o in bpy.data.objects if o not in a]; r = next(o for o in n if o.parent is None and not o.name.startswith('Ico')); r.rotation_mode = 'XYZ'; r.location = (0, y, 0); r.rotation_euler = (0, 0, pi*giro); return n
def vagon(nivel=0, vacia=False, sal=AQUI+'/salida/Renfe_T3'):
    f = json.load(open(AQUI+'/../../../../datos/vagones/renfe_t3.json')); todo = [o for h in f['mitades'] for o in trae(f'{sal}_LOD{nivel}.glb', h['centro_m'], h['girado'])]
    for o in todo:
        if o.type == 'MESH' and o.name.startswith('Carga') and vacia: o.data.shape_keys.key_blocks['Vaciado'].value = 1
    return todo
def main(args):
    import modelo as m; r = m.co.cargar('r252', m.co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
    for a in args or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_T3.blend', use_scripts=False, load_ui=False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; vagon(0, n == 'vacia'); r.DEST = AQUI+'/salida'; r.V = {k if k != 'lateral' else 'lado': VISTAS[k]}; r.shoot('t3'+('_'+n if n else ''), list(r.V))
if __name__ == '__main__': main(sys.argv[1:])
