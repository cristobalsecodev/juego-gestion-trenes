"""Renders de comprobacion. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
La unidad sale formada: M en y = 0, Ri en 26,67 y Rc, girado, en 53,34. 'abiertas' abre las puertas del lado derecho (-X)."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
VISTAS = {'tres_cuartos': ((-9.5, -26.0, 3.0), (-.2, -5.4, 2.0), 46), 'motor': ((-60, 0, 2.68), (0, 0, 2.68), 0), 'intermedio': ((-60, 26.67, 2.68), (0, 26.67, 2.68), 0), 'remolque': ((60, 53.34, 2.68), (0, 53.34, 2.68), 0), 'unidad': ((-120, 26.67, 9), (0, 26.67, 2.6), 0),
          'techo': ((-10, -21, 11.5), (0, -3.5, 3.0), 38), 'bogie': ((-6.6, -12.6, 1.2), (0, -9.2, .85), 46), 'morro': ((4.6, -18.6, 2.5), (.2, -12.9, 2.0), 44), 'perfil': ((-12, -13.05, 2.0), (0, -13.05, 2.0), 0), 'puertas': ((-7.5, -9.0, 2.2), (-1.0, -4.6, 1.9), 40), 'union': ((-8.5, 7.5, 2.8), (0, 13.6, 2.0), 40), 'frente': ((0, -50, 2.2), (0, 0, 2.2), 0),
          'cola': ((-8.5, 79.0, 2.8), (-.1, 61.5, 2.0), 46), 'foto': ((8.5, 85.0, 2.2), (.2, 55.0, 2.5), 60)}
ANCHOS = {'motor': 29, 'intermedio': 29, 'remolque': 29, 'unidad': 84}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or list(VISTAS)
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_440.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'
    for c in bpy.data.collections: v = not c.name.endswith(niv); c.hide_render = v; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = v
    if ab:
        for o in bpy.data.objects:                                      # el Rc va girado: su lado izquierdo da a -X
            for k in (1, 2):
                if f'Puertas_{"izq" if o.name.startswith("Rc") else "der"}_{k}' in o.name: o.location.y = .70*(-1 if k == 1 else 1)
    r.V = VISTAS; tag = 'r440' if niv == 'LOD0' else 'r440_'+niv; r.shoot(tag, [])
    s = bpy.context.scene; s.cycles.samples = 8 if rapido else 32
    for v in a:                                                         # las vistas ortograficas largas necesitan su propio encuadre
        p, t, fl = VISTAS[v]; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        s.render.resolution_x, s.render.resolution_y = (1500, 900) if fl else (900, 900) if v in ('frente', 'perfil') else (1900, 260) if v == 'unidad' else (1900, 430)
        if fl: c.lens = fl
        else: c.type = 'ORTHO'; c.ortho_scale = ANCHOS.get(v, 5.2)
        s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
