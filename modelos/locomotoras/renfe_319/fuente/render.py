"""Renders de comprobacion. Uso: python render.py [LODn] vista vista..."""
import os, sys, math, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((9.8, -21.4, 2.5), (.5, -3.9, 2.05), 40), 'lateral': ((60, 0, 2.3), (0, 0, 2.3), 0), 'lateral_derecho': ((-60, 0, 2.3), (0, 0, 2.3), 0), 'techo': ((8.0, -16.5, 10.5), (0, -2.6, 3.0), 36), 'radiador': ((9.0, 19.5, 6.8), (.2, 3.6, 2.6), 38), 'morro': ((4.4, -15.6, 2.4), (.1, -9.0, 2.15), 40), 'bogie': ((7.4, -7.9, 1.2), (1.0, -5.9, .85), 36), 'frente': ((0, -24, 2.1), (0, -9, 2.1), 80), 'cab': ((6.8, -12.6, 3.0), (1.2, -8.1, 2.5), 44), 'bajos': ((8.0, -.8, 1.1), (1.0, .4, 1.0), 34), 'esquina': ((3.6, -11.2, 1.9), (1.3, -9.05, 1.65), 70), 'ventiladores': ((3.0, 9.5, 7.0), (0, 5.9, 4.0), 45), 'foto': ((5.81, -19.87, 1.94), (.40, -9.0, 1.94), 56.7)}
def sol(*_):          # los de la 252 alumbran el costado -X: para las camaras del otro lado se gira
    bpy.data.objects['sun'].rotation_euler.z = math.radians(52 if bpy.context.scene.camera.location.x > 0 else -52)
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_319.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    bpy.app.handlers.render_init.append(sol); r.DEST = AQUI+'/salida'; tag = 'r319' if niv == 'LOD0' else 'r319_'+niv
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; r.V = {k: VISTAS[v]}; ya = set(bpy.data.objects); r.shoot(tag, [k]); [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-ya]          # 'lado' es la vista ortografica apaisada de la 252
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
