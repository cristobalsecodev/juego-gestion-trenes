"""Render de comprobacion. Uso: python render.py [piezas] [vagon]"""
import json, os, sys, bpy; AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); VISTAS = {'piezas': ((5.2, -7.4, 3.0), (0, 0, .75), 36), 'vagon': ((10.5, -11.5, 3.3), (0, -3.6, 1.9), 32)}
def trae(ruta, padre=None, y=0):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); o = next(o for o in bpy.data.objects if o not in a and o.parent is None and not o.name.startswith('Ico')); o.parent = padre; o.location = (0, y, 0); return o
def main():
    for v in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Palets.blend', use_scripts=False, load_ui=False)
        if v == 'vagon':
            [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; f = json.load(open(co.RAIZ+'/../datos/vagones/renfe_jj2.json')); w = trae(f'{co.RAIZ}/../{f["modelo"]}_LOD0.glb'); H = {o.name: o for o in w.children}; H['Puertas_izq_1'].location = (.16, 9.86, 0)
            for i, y in enumerate(f['huecos_carga_m']): trae(f'{AQUI}/salida/Palets_{("cajas", "sacos")[i % 2]}_LOD0.glb', H['Carga'], y)
        r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('palets', [v])
if __name__ == '__main__': main()
