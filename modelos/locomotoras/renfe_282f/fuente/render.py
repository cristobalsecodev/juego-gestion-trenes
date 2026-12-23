"""Renders de comprobacion. Uso: python render.py [LODn] [@cuadro] vista vista...
Las camaras se dan en 'd', la distancia al primer eje (ver modelo.py)."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); OM = 11.25
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((9.4, -11.2, 2.6), (0, 5.6, 1.9), 36), 'conjunto': ((17.0, -10.0, 5.2), (0, 9.6, 1.4), 36), 'lateral': ((60, 11.25, 2.4), (0, 11.25, 2.4), 0), 'lateral_dcho': ((-60, 11.25, 2.4), (0, 11.25, 2.4), 0), 'frente': ((-3.6, -8.4, 2.4), (0, 0, 2.1), 40), 'mecanismo': ((6.4, 1.8, 1.6), (1.0, 3.4, 1.1), 34), 'mecanismo_dcho': ((-6.4, 2.2, 1.7), (-1.0, 3.4, 1.1), 34), 'ruedas': ((6.4, 7.6, 1.6), (1, 7.0, 1.2), 36),
          'caldera': ((8.4, 7.6, 3.6), (.4, 9.9, 2.6), 34), 'caldera_dcha': ((-8.4, 7.4, 3.6), (-.4, 9.9, 2.6), 34), 'techo': ((-8.4, 2.0, 10.4), (0, 11.0, 3.2), 38), 'cabina': ((-8.2, 14.2, 3.0), (-.9, 15.2, 2.5), 36), 'interior': ((3.4, 17.6, 3.6), (-.1, 14.4, 2.7), 28), 'trasera': ((8.6, 32.0, 3.4), (0, 18.8, 1.9), 36), 'testero_tras': ((3.8, 30.6, 3.2), (0, 22.2, 2.2), 38), 'derecha': ((-12.5, -8.5, 3.4), (0, 7.8, 1.8), 38)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; cuadro = int(a.pop(0)[1:]) if a and a[0][0] == '@' else 0
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_282F.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    if cuadro:                                                          # posicion del mecanismo en ese cuadro del clip
        for o in bpy.data.objects:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
        bpy.context.scene.frame_set(cuadro)
    r.DEST = AQUI+'/salida'; tag = ('r282f' if niv == 'LOD0' else 'r282f_'+niv)+(f'_c{cuadro}' if cuadro else '')
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; p, t, f = VISTAS[v]; r.V = {k: ((p[0], p[1]-OM, p[2]), (t[0], t[1]-OM, t[2]), f)}
        if k == 'lado':                                                 # la 252 encuadra 21,5 m; esta mide 25,4
            bpy.app.handlers.render_pre.clear(); bpy.app.handlers.render_pre.append(lambda s, *_: setattr(s.camera.data, 'ortho_scale', 26.2)); bpy.context.scene.render.resolution_percentage = 100
        r.shoot(tag, [k])
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
