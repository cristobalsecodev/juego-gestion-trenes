"""Renders de comprobacion. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
La unidad sale formada: M en y = 0, R en 24,73 y el segundo M, girado, en 49,47. 'abiertas' abre las puertas del lado derecho (-X)."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
C = 24.7345
VISTAS = {'tres_cuartos': ((-8.6, -26.5, 2.7), (-.1, -6.6, 2.0), 44), 'izquierda': ((8.6, -24.5, 2.6), (.1, -7.4, 2.0), 44), 'motor': ((-60, -.55, 2.3), (0, -.55, 2.3), 0), 'intermedio': ((-60, C, 2.68), (0, C, 2.68), 0), 'unidad': ((-120, C, 9), (0, C, 2.6), 0), 'conjunto': ((-26, -30.0, 8.5), (0, 13.0, .8), 40),
          'techo': ((-8.5, -21, 9.5), (0, -5.0, 3.0), 38), 'pantografos': ((-8.5, 6.5, 8.0), (0, 18.5, 3.6), 38), 'bogie': ((-6.6, -11.2, 1.2), (-.6, -8.6, .85), 46), 'morro': ((4.4, -18.4, 2.4), (.1, -12.6, 1.95), 44), 'perfil': ((-12, -11.6, 2.1), (0, -11.6, 2.1), 0), 'puertas': ((-6.8, -9.6, 2.2), (-1.0, -5.2, 1.9), 36), 'union': ((-8.0, 7.0, 2.6), (0, 12.4, 2.0), 40), 'frente': ((0, -50, 2.2), (0, 0, 2.2), 0), 'interior': ((-.05, 11.0, 2.25), (.05, 0, 2.05), 24),
          'enganche': ((-2.2, -16.2, 1.7), (0, -13.0, 1.15), 44), 'foto187': ((7.0, -14.0, 7.5), (.8, -9.4, 2.2), 40)}
ANCHOS = {'motor': 27.5, 'intermedio': 27.5, 'unidad': 79}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or list(VISTAS)
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_447.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'
    for c in bpy.data.collections: v = not c.name.endswith(niv); c.hide_render = v; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = v
    if ab:
        for o in bpy.data.objects:                                      # el segundo M va girado: su lado izquierdo da a -X
            for k in (1, 2):
                if f'Puertas_{"izq" if o.name.startswith("B.") else "der"}_{k}' in o.name: o.location.y = .76*(-1 if k == 1 else 1); o.location.x = .062*(1 if o.name.startswith('B.') else -1)
    r.V = VISTAS; tag = 'r447' if niv == 'LOD0' else 'r447_'+niv; r.shoot(tag, [])
    s = bpy.context.scene; s.cycles.samples = 8 if rapido else 32
    for v in a:                                                         # las vistas ortograficas largas necesitan su propio encuadre
        p, t, fl = VISTAS[v]; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        s.render.resolution_x, s.render.resolution_y = (1500, 900) if fl else (900, 900) if v in ('frente', 'perfil') else (1900, 260) if v == 'unidad' else (1900, 400)
        if fl: c.lens = fl
        else: c.type = 'ORTHO'; c.ortho_scale = ANCHOS.get(v, 5.2)
        s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
