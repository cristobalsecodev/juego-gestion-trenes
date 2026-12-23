"""Renders de comprobacion de la maquina con su tender. Uso: python render.py [LODn] [@cuadro] vista vista...
Las camaras se dan en 'd', la distancia al primer eje (ver modelo.py)."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); OM, OT = 7.425, 19.97
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((9.8, -13.0, 2.5), (0, 6.2, 2.0), 38), 'conjunto': ((17.5, -14.5, 5.0), (0, 10.2, 1.7), 42), 'lateral': ((60, 11.56, 2.6), (0, 11.56, 2.6), 0), 'lateral_dcho': ((-60, 11.56, 2.6), (0, 11.56, 2.6), 0), 'frente': ((-3.4, -8.6, 2.1), (0, -.5, 2.2), 40), 'mecanismo': ((-7.0, 4.6, 1.9), (-.9, 5.0, 1.25), 34), 'ruedas': ((7.6, 7.0, 1.7), (.9, 7.8, 1.2), 32),
          'techo': ((-8.0, -3.0, 9.5), (0, 6.6, 3.2), 38), 'cabina': ((-7.8, 15.6, 3.0), (-.9, 14.6, 2.5), 36), 'interior': ((3.4, 18.8, 3.6), (-.1, 14.6, 2.7), 28), 'tender': ((9.8, 13.6, 3.6), (0, 20.6, 1.9), 34), 'trasera': ((-7.8, 31.5, 4.0), (0, 22.4, 1.9), 36), 'bogie': ((-6.5, 13.0, 1.4), (-1.0, 13.7, .8), 40)}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; cuadro = int(a.pop(0)[1:]) if a and a[0][0] == '@' else 0
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_242F_Maquina.blend', use_scripts=False, load_ui=False)
    for n in ('LOD0', 'LOD1', 'LOD2'): bpy.data.collections[n].hide_render = n != niv; bpy.context.view_layer.layer_collection.children[n].hide_viewport = n != niv
    with bpy.data.libraries.load(AQUI+'/salida/Renfe_242F_Tender.blend') as (de, a_): a_.collections = [niv]
    c = a_.collections[0]; c.hide_render = False; bpy.context.scene.collection.children.link(c)
    for o in c.objects:
        if o.parent is None: o.location.y += OT-OM
    if cuadro:                                                          # posicion del mecanismo en ese cuadro del clip
        for o in bpy.data.objects:
            for t in (o.animation_data.nla_tracks if o.animation_data else ()): t.mute = False
        bpy.context.scene.frame_set(cuadro)
    r.DEST = AQUI+'/salida'; tag = ('r242f' if niv == 'LOD0' else 'r242f_'+niv)+(f'_c{cuadro}' if cuadro else '')
    for v in a or list(VISTAS):
        k = 'lado' if v.startswith('lateral') else v; p, t, f = VISTAS[v]; r.V = {k: ((p[0], p[1]-OM, p[2]), (t[0], t[1]-OM, t[2]), f)}
        if k == 'lado':                                                 # la 252 encuadra 21,5 m; el conjunto mide 26,8
            nueva = bpy.data.cameras.new; bpy.app.handlers.render_pre.clear(); bpy.app.handlers.render_pre.append(lambda s, *_: setattr(s.camera.data, 'ortho_scale', 27.6)); bpy.context.scene.render.resolution_percentage = 100
        r.shoot(tag, [k])
        if k != v: os.replace(f'{r.DEST}/{tag}_{k}.jpg', f'{r.DEST}/{tag}_{v}.jpg')
if __name__ == '__main__': main()
