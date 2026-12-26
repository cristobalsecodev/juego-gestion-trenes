"""Render de comprobacion. Uso: python render.py [piezas] [detalle] [tren]"""
import json, os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); LISTA = ('Palets_lona', 'Bidones', 'Bobinas_cable', 'Depositos_1000', 'Cajones_madera', 'Sacas')
VISTAS = {'piezas': ((7.5, -11.5, 5.4), (0, -.3, .5), 36), 'detalle': ((3.4, -8.2, 2.3), (-.2, -2.0, .75), 34), 'tren': ((10.5, -15.5, 4.6), (0, -1.0, 1.7), 34)}
def trae(ruta, padre=None, y=0):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); o = next(o for o in bpy.data.objects if o not in a and o.parent is None and not o.name.startswith('Ico')); o.parent = padre; o.location = (0, y, 0); return o
def main():
    for v in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Bultos.blend', use_scripts=False, load_ui=False)
        if v == 'tren':                                                         # una M1 y una MM2, con una carga de cada
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; k = 0; y0 = -9
            for w, n in (('renfe_m1', 3), ('renfe_mm2', 5)):
                f = json.load(open(f'{co.RAIZ}/../datos/vagones/{w}.json')); o = trae(f'{co.RAIZ}/../{f["modelo"]}_LOD0.glb', None, y0+f['longitud_m']/2); y0 += f['longitud_m']; c = next(h for h in o.children if h.name.split('.')[0] == 'Carga')
                for i in range(n): trae(f'{AQUI}/salida/{LISTA[k % 6]}_LOD0.glb', c, (i-(n-1)/2)*3.72); k += 1
        r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('bultos', [v])
if __name__ == '__main__': main()
