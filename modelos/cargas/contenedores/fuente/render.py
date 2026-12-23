"""Renders de comprobacion. Uso: python render.py [fila] [tren]"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'fila': ((16.5, -19.0, 8.5), (8.6, .8, .9), 40), 'tren': ((17.5, -33, 7.5), (2.2, 1.0, 2.0), 42)}
def trae(ruta, padre=None, y=0):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); o = next(o for o in bpy.data.objects if o not in a and o.parent is None and not o.name.startswith('Ico')); o.parent = padre; o.location = (0, y, 0); return o
def main():
    for v in sys.argv[1:] or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Contenedores.blend', use_scripts=False, load_ui=False)
        if v == 'fila':
            for o in list(bpy.data.objects):
                if o.name.startswith('Contenedor') and o.parent is None: o.location.y = 3.1*('_40' in o.name)
        else:
            for o in list(bpy.data.objects): bpy.data.objects.remove(o)
            trae(co.RAIZ+'/locomotoras/renfe_252/Renfe_252_LOD0.glb', y=-4.0); y = -4.0+20.38/2
            for c in (('20_Renfe', '20_Rojo', '20_Gris'), ('40_Azul', '20_Renfe'), ('20_Gris', '40_Verde')):
                w = trae(co.RAIZ+'/vagones/renfe_mmc3/Renfe_MMC3_LOD0.glb', y=y+9.95); y += 19.9; n = next(o for o in w.children if o.name.startswith('Carga')); L = [6.096*(1+(t[0] == '4')) for t in c]; p = -sum(L)/2
                for t, l in zip(c, L): trae(f'{AQUI}/../Contenedor_{t}_LOD0.glb', n, p+l/2); p += l
        r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]}; r.shoot('cont', [v])
if __name__ == '__main__': main()
