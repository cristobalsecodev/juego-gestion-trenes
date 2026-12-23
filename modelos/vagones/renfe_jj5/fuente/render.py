"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@medio abre el toldo a medias; vista@Bobina_28:1,Bobina_28:5 recoge el toldo y pone esas bobinas en las cunas indicadas)"""
import os, sys, json, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/acero/'; F = json.load(open(co.RAIZ+'/../datos/vagones/renfe_jj5.json'))
VISTAS = {'tres_cuartos': ((8.6, -12.4, 3.4), (.1, -1.0, 1.9), 40), 'foto': ((-5.4, 8.6, 1.6), (.2, 1.6, 2.4), 32), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((6.0, -9.5, 7.5), (0, -.6, 1.6), 38), 'extremo': ((3.8, -10.6, 2.9), (.2, -5.2, 2.2), 36), 'placa': ((4.4, 3.2, 1.9), (1.4, 4.4, 2.1), 40)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); medio = n == 'medio'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_JJ5.blend', use_scripts=False, load_ui=False)
        if n: bpy.data.objects['Toldo'].data.shape_keys.key_blocks['Recogido'].value = .4 if n == 'medio' else 1; n = '' if n == 'medio' else n
        for t in [t for t in n.split(',') if t]:
            t, c = t.split(':'); ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{t}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == t); o.parent = bpy.data.objects['Carga']; q = next(q for q in F['cunas'] if q['cuna'] == int(c)); o.location = (0, q['posicion_m'], q['altura_m'][t.lower()])
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('jj5'+('_medio' if medio else '')+(f'_{n.count(",")+1}' if n else ''), list(r.V))
if __name__ == '__main__': main()
