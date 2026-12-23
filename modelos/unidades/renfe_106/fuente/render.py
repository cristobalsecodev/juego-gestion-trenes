"""Renders de comprobacion. Uso: python render.py [LODn] [rapido] [abiertas] vista vista...
El tren sale formado: la M delantera en y = 0 y los demas coches detras. 'abiertas' abre las puertas del lado derecho (-X)."""
import os, sys, importlib.util, bpy
AQUI = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('r252', os.path.join(AQUI, '../../../locomotoras/renfe_252/fuente/render.py')); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
J = 8.559; K = J+15.82; L = K+13.14; C = 201.8/2-10.821          # enganche entre la M y el E, y las dos juntas siguientes; centro del tren
VISTAS = {'tres_cuartos': ((-8.8, -22.5, 2.4), (-.3, -5.6, 2.0), 38), 'izquierda': ((8.0, -21.5, 3.4), (.2, -6.8, 1.9), 40), 'motriz': ((-60, -1.0, 2.2), (0, -1.0, 2.2), 0), 'extremo': ((-60, J+9.5, 2.2), (0, J+9.5, 2.2), 0), 'intermedio': ((-60, L+13, 2.2), (0, L+13, 2.2), 0), 'accesible': ((60, K+3*13.14+13, 2.2), (0, K+3*13.14+13, 2.2), 0), 'izq_motriz': ((60, -1.0, 2.2), (0, -1.0, 2.2), 0), 'izq_extremo': ((60, J+9.5, 2.2), (0, J+9.5, 2.2), 0),
          'unidad': ((-160, C, 9), (0, C, 2.4), 0), 'conjunto': ((-19, -30.0, 7.5), (0, 12.0, .8), 40), 'techo': ((-8.0, -17, 9.5), (0, -1.5, 3.2), 36), 'pantografos': ((-7.0, -5.5, 7.6), (0, 2.6, 3.8), 40), 'bogie': ((-5.8, -8.2, 1.3), (-.8, -5.4, .75), 44), 'articulacion': ((-5.6, K-3.2, 1.9), (-1.0, K+.3, 1.5), 40), 'morro': ((4.3, -15.8, 2.6), (.1, -10.0, 1.9), 40),
          'perfil': ((-20, -9.0, 2.2), (0, -9.0, 2.2), 0), 'frente': ((0, -50, 2.2), (0, 0, 2.2), 0), 'puertas': ((-6.4, K-1.6, 2.2), (-1.2, K+2.6, 1.8), 36), 'union': ((-8.0, J-6.0, 3.2), (0, J+1.4, 2.6), 38), 'cabina': ((-4.6, -11.4, 3.5), (-.4, -7.4, 2.9), 44), 'cielo': ((-5.5, K-5.5, 6.6), (0, K+1.0, 3.2), 38)}
ANCHOS = {'motriz': 22.4, 'extremo': 22.4, 'intermedio': 27.5, 'accesible': 27.5, 'izq_motriz': 22.4, 'izq_extremo': 22.4, 'unidad': 205}
def main():
    a = sys.argv[1:]; niv = a.pop(0) if a and a[0].startswith('LOD') else 'LOD0'; rapido = 'rapido' in a; ab = 'abiertas' in a; a = [v for v in a if v not in ('rapido', 'abiertas')] or list(VISTAS)
    bpy.ops.wm.open_mainfile(filepath=AQUI+'/salida/Renfe_106.blend', use_scripts=False, load_ui=False); r.DEST = AQUI+'/salida'
    for c in bpy.data.collections: v = not c.name.endswith(niv); c.hide_render = v; bpy.context.view_layer.layer_collection.children[c.name].hide_viewport = v
    if ab:
        for o in bpy.data.objects:                                      # los coches girados muestran en -X su lado izquierdo
            for k in (1, 2):
                g = o.parent and abs(o.parent.rotation_euler.z) > 1
                if f'Puertas_{"izq" if g else "der"}_{k}' in o.name: o.location.y = 1.12*(-1 if k == 1 else 1); o.location.x = .085*(1 if g else -1)
    r.V = VISTAS; tag = 'r106' if niv == 'LOD0' else 'r106_'+niv; r.shoot(tag, [])
    s = bpy.context.scene; s.cycles.samples = 8 if rapido else 32
    for v in a:                                                         # las vistas ortograficas largas necesitan su propio encuadre
        p, t, fl = VISTAS[v]; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (r.Vector(t)-r.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        s.render.resolution_x, s.render.resolution_y = (1500, 900) if fl else (900, 900) if v in ('frente', 'perfil') else (1900, 260) if v == 'unidad' else (1900, 400)
        if fl: c.lens = fl
        else: c.type = 'ORTHO'; c.ortho_scale = ANCHOS.get(v, 5.2)
        s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{tag}_{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
