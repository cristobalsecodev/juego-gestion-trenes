"""Renders de comprobacion. Uso: python render.py vista vista...   (vista+'@Pegaso_3046_Lona,Jeep' cuelga esas cargas, repartidas a lo largo)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); CARGAS = co.RAIZ+'/cargas/militares/fuente/salida/'
VISTAS = {'tres_cuartos': ((-9.0, -12.6, 3.4), (-.1, -1.3, 1.45), 42), 'lateral': ((-60, 0, 2.1), (0, 0, 2.1), 0), 'arriba': ((-6.5, -9.5, 8.5), (0, -.6, 1.4), 36), 'extremo': ((-3.4, -10.4, 2.5), (-.1, -5.9, 1.2), 42), 'bogie': ((-6.0, -6.6, 1.2), (0, -3.9, .75), 50)}
def main():
    for a in sys.argv[1:] or list(VISTAS):
        k, _, cs = a.partition('@'); bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_MM1.blend', use_scripts=False, load_ui=False); y = None; L = []
        for n in filter(None, cs.split(',')):
            ant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{CARGAS}{n}_LOD0.glb'); nu = [o for o in bpy.data.objects if o not in ant]; bpy.context.view_layer.update()
            ys = [(o.matrix_world @ v.co).y for o in nu if o.type == 'MESH' for v in o.data.vertices]; L.append((next(o for o in nu if o.name.split('.')[0] == n), min(ys), max(ys)))
        hueco = .35; y = -(sum(b-a_ for _, a_, b in L)+hueco*(len(L)-1))/2
        for o, a_, b in L: o.parent = bpy.data.objects['Carga']; o.location.y += y-a_; y += b-a_+hueco
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]} if k != 'lateral' else {'lado': VISTAS[k]}; r.shoot('mm1'+(('_'+'_'.join(x[-5:] for x in cs.split(','))) if cs else ''), list(r.V))
if __name__ == '__main__': main()
