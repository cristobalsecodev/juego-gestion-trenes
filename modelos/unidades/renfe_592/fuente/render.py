"""Renders de comprobacion. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
El tren sale formado: Mc en y = 0, R en 23,245 y el segundo Mc, girado, en 46,49. 'abiertas' abre las puertas del lado -X."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-8.8, -23.0, 2.7), (-.1, -5.2, 2.05), 46), 'motor': ((60, 0, 2.2), (0, 0, 2.2), 0), 'remolque': ((60, 23.245, 2.2), (0, 23.245, 2.2), 0), 'unidad': ((120, 23.245, 7), (0, 23.245, 2.4), 0), 'techo': ((-9.5, -20, 10.5), (0, -3.2, 3.0), 38),
          'bogie': ((-6.2, -11.6, 1.2), (0, -8.3, .85), 46), 'morro': ((4.4, -17.6, 2.3), (.1, -11.6, 1.9), 44), 'perfil': ((12, -9.6, 2.2), (0, -9.6, 2.2), 0), 'puertas': ((-7.0, -7.6, 2.2), (-1.0, -3.6, 1.95), 40), 'union': ((-8.0, 6.0, 2.8), (0, 11.8, 2.0), 40), 'frente': ((0, -50, 2.1), (0, 0, 2.1), 0),
          'cola': ((-8.5, 70.0, 2.8), (-.1, 53.5, 2.0), 46), 'foto': ((8.6, -22.5, 1.9), (.4, 1.0, 2.6), 52), 'bajos': ((-7.5, -4.5, .9), (-.3, .6, 1.0), 38), 'dentro': ((0, -7.6, 2.55), (0, 1.0, 2.0), 22)}
ANCHOS = {'motor': 25, 'remolque': 25, 'unidad': 73}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or list(VISTAS)
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_592.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'
    for c in bpy.data.collections: v = not c.name.endswith(niv); c.hide_render = v; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = v
    if ab:
        for o in bpy.data.objects:                                      # el segundo Mc va girado: su lado izquierdo da a -X
            for k in (1, 2):
                l = 'izq' if o.name.startswith('B.') else 'der'
                if f'Puertas_{l}_{k}' in o.name: o.location.y = 1.10*(-1 if k == 1 else 1); o.location.x = .062*(1 if l == 'izq' else -1)
    r.V = VISTAS; tag = 'r592' if niv == 'LOD0' else 'r592_'+niv; r.shoot(tag, [])
    s = bpy.context.scene; s.cycles.samples = 8 if rapido else 32
    for v in a:                                                         # las vistas ortograficas largas necesitan su propio encuadre
        p, t, fl = VISTAS[v]; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        s.render.resolution_x, s.render.resolution_y = (1500, 900) if fl else (900, 900) if v in ('frente', 'perfil') else (1900, 260) if v == 'unidad' else (1900, 430)
        if fl: c.lens = fl
        else: c.type = 'ORTHO'; c.ortho_scale = ANCHOS.get(v, 5.2)
        s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
