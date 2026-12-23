"""Renders de comprobacion. Uso: python render.py vista vista...   (vista@abierta, con las puertas abiertas; tren: Mc y Rc unidos)"""
import os, sys, math, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py')
VISTAS = {'tres_cuartos': ((6.6, -14.0, 2.6), (.3, -3.4, 1.75), 40), 'lateral': ((60, 0, 1.8), (0, 0, 1.8), 0), 'morro': ((3.4, -10.9, 1.9), (.15, -6.3, 1.85), 40), 'frente': ((0, -40, 1.8), (0, 0, 1.8), 0), 'puertas': ((5.0, -7.6, 2.0), (1.0, -4.3, 1.75), 36), 'dentro': ((-.1, -5.2, 2.55), (.0, 2.0, 1.75), 20), 'techo': ((5.5, -11.0, 7.0), (0, -3.0, 2.4), 38), 'bajos': ((4.8, -2.6, .75), (.3, .2, .75), 34), 'union': ((5.6, 2.6, 2.4), (.6, 6.7, 1.8), 34), 'tren': ((9.5, -14.5, 3.4), (.2, 2.8, 1.5), 34), 'unidad': ((80, 6.775, 1.8), (0, 6.775, 1.8), 0)}
def main():
    for v in sys.argv[1:] or list(VISTAS):
        k, _, ab = v.partition('@'); bpy.ops.wm.open_mainfile(filepath=f'{AQUI}/salida/Renfe_591_Mc.blend', use_scripts=False, load_ui=False)
        if k in ('union', 'tren', 'unidad'):
            n = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{AQUI}/salida/Renfe_591_Rc_LOD0.glb'); o = next(o for o in bpy.data.objects if o not in n and o.name.startswith('Renfe_591')); o.location.y = 13.55; o.rotation_mode = 'XYZ'; o.rotation_euler.z = math.pi
            for q in bpy.data.shape_keys: q.key_blocks[1].value = 0
        for q in bpy.data.shape_keys if ab else (): q.key_blocks[1].value = 1
        r.DEST = AQUI+'/salida'; r.V = {k: VISTAS[k]}; bpy.context.view_layer.update(); r.shoot('591'+('_'+ab if ab else ''), [k])
        if k in ('lateral', 'unidad'): s = bpy.context.scene; s.camera.data.ortho_scale = 14.6 if k == 'lateral' else 28.4; s.render.resolution_x, s.render.resolution_y = 1900, 560 if k == 'lateral' else 330; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
