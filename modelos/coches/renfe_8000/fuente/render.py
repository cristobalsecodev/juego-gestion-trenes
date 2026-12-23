"""Renders de comprobacion. Uso: python render.py [BB8500|AA8000] vista vista...   (tren: los dos coches enganchados)"""
import os, sys, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((7.4, -20.6, 3.0), (.3, -7.6, 2.1), 40), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 0), 'bogie': ((5.6, -10.6, 1.3), (.9, -9.4, .85), 40), 'extremo': ((4.2, -18.2, 2.5), (.2, -12.6, 2.1), 40), 'techo': ((6.5, -17.5, 8.0), (0, -8.0, 3.0), 38), 'ventana': ((4.6, -3.3, 2.75), (.0, -2.3, 2.3), 38), 'departamentos': ((-4.4, 3.2, 2.9), (0, 2.6, 2.3), 38), 'rotulos': ((6.4, .6, 1.9), (1.4, .5, 1.7), 44), 'tren': ((8.6, 7.4, 3.4), (.3, 17.5, 2.0), 34)}
def main():
    a = sys.argv[1:]; k = a.pop(0) if a and a[0] in ('BB8500', 'AA8000') else 'BB8500'
    for v in a or list(VISTAS):
        bpy.ops.wm.open_mainfile(filepath=f'{AQUI}/salida/Renfe_{k}.blend', use_scripts=False, load_ui=False)
        if v == 'tren':
            n = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/Renfe_AA8000_LOD0.glb'); next(o for o in bpy.data.objects if o not in n and o.name.startswith('Renfe_AA8000')).location.y = 26.4
        r.DEST = AQUI+'/salida'; r.V = {v: VISTAS[v]} if v != 'lateral' else {'lado': VISTAS[v]}; bpy.context.view_layer.update(); r.shoot(k.lower(), list(r.V))
        if v == 'lateral': c = bpy.context.scene.camera.data; c.ortho_scale = 27.4; bpy.context.scene.render.resolution_y = 400; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
