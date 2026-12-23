"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@Bobina_28:1,Bobina_28:5 pone esas bobinas en las cunas indicadas)"""
import os, sys, json, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/acero/'; F = json.load(open(co.RAIZ+'/../datos/vagones/renfe_mmb.json'))
VISTAS = {'tres_cuartos': ((7.4, -10.8, 3.4), (.1, -1.0, 1.1), 36), 'foto': ((5.6, -9.2, 1.5), (.2, -1.9, 1.25), 40), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((5.0, -8.5, 6.5), (0, -.8, 1.0), 38), 'extremo': ((3.6, -9.2, 2.3), (.2, -4.6, 1.2), 42)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, n = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_MMB.blend', use_scripts=False, load_ui=False)
        for t in [t for t in n.split(',') if t]:
            t, c = t.split(':'); ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{t}_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in ant and o.name.split('.')[0] == t); o.parent = bpy.data.objects['Carga']; q = next(q for q in F['cunas'] if q['cuna'] == int(c)); o.location = (0, q['posicion_m'], q['altura_m'][t.lower()])
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('mmb'+(f'_{n.count(",")+1}' if n else ''), list(r.V))
if __name__ == '__main__': main()
