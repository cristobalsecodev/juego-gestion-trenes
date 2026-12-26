"""Renders de comprobacion, hechos con los GLB. Uso: python render.py [rapido] [LODn] [coche] vista vista..."""
import os, sys, math, bpy
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '../../../vagones/renfe_mm1/fuente')); import comun as co
r = co.cargar('r252', co.RAIZ+'/locomotoras/renfe_252/fuente/render.py'); V = r.Vector
L = 26.4; COCHES = ('A10x_Estrella', 'B11x_Estrella', 'BR4x_Estrella', 'A10x_Azul', 'B11x_Azul', 'BR4x_Azul', 'Bc10x_Estrella')
VISTAS = {  # nombre: (camara, punto, focal u ortografica, resolucion, puertas abiertas)
 'tres_cuartos': ((8.6, -20.8, 2.9), (.2, -8.6, 2.0), 38, (1500, 900), 0), 'lateral': ((60, 0, 2.1), (0, 0, 2.1), 27.4, (1900, 420), 0), 'bogie': ((5.4, -10.6, 1.2), (1.0, -9.2, .75), 40, (1400, 900), 0), 'extremo': ((3.6, -17.4, 2.4), (.1, -12.9, 1.95), 36, (1400, 1000), 0), 'puerta': ((5.2, -14.6, 2.3), (.6, -11.6, 1.85), 34, (1400, 1000), 1),
 'techo': ((6.5, -17.5, 8.0), (0, -8.0, 3.0), 38, (1500, 900), 0), 'ventana': ((4.6, -3.3, 2.75), (.0, -2.3, 2.3), 38, (1400, 900), 0), 'departamentos': ((-4.4, 3.2, 2.9), (0, 2.6, 2.3), 38, (1400, 900), 0), 'cafeteria': ((4.8, 5.6, 2.7), (0, 4.6, 2.2), 32, (1400, 900), 0), 'bajos': ((6.4, -1.0, 1.0), (1.2, 0, .9), 36, (1500, 800), 0),
 'tren': ((22, -33, 6.5), (0, 8, 2.0), 40, (1900, 900), 0), 'libreas': ((9.0, -20, 3.2), (-2.4, -9, 1.9), 34, (1700, 900), 0)}
def carga(ruta, y=0, x=0):
    n = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta); n = [o for o in bpy.data.objects if o not in n]; e = bpy.data.objects.new('sitio', None); bpy.context.scene.collection.objects.link(e); e.location = (x, y, 0)
    for o in n:
        if o.parent is None: o.parent = e
        if o.name.startswith('Icosphere'): o.hide_render = True
        if o.animation_data: o.animation_data.action = None; [setattr(k, 'mute', True) for k in o.animation_data.nla_tracks]
    return n
def main():
    a = sys.argv[1:]; rapido = 'rapido' in a; niv = next((v for v in a if v.startswith('LOD')), 'LOD0'); coche = next((v for v in a if v in COCHES), 'B11x_Estrella'); vs = [v for v in a if v in VISTAS] or list(VISTAS); g = lambda c: f'{AQUI}/salida/Renfe_{c}_{niv}.glb'; r.DEST = AQUI+'/salida'
    for v in vs:
        p, t, fl, res, ab = VISTAS[v]; bpy.ops.wm.read_factory_settings(use_empty=True)
        if v == 'tren': carga(f'{co.RAIZ}/locomotoras/renfe_269/Renfe_269_LOD0.glb', -L/2-17.27/2); [carga(g(c+'_Estrella'), L*i) for i, c in enumerate(('B11x', 'B11x', 'BR4x', 'A10x'))]
        elif v == 'libreas': carga(g('B11x_Azul')); carga(g('B11x_Estrella'), 0, -5.2)
        else:
            for o in carga(g(coche)):
                if ab and o.name.startswith('Puertas'): s = 1 if 'izq' in o.name else -1; e = -1 if '_1' in o.name else 1; o.location = (s*.075, -e*1.04, 0)
        r.V = VISTAS; r.shoot('c', []); s = bpy.context.scene; s.cycles.samples = 10 if rapido else 48; c = bpy.data.cameras.new(v); ob = bpy.data.objects.new(v, c); s.collection.objects.link(ob); ob.location = p; ob.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler(); c.clip_end = 500
        if v == 'lateral': c.type = 'ORTHO'; c.ortho_scale = fl
        else: c.lens = fl
        s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 70 if rapido else 100; s.camera = ob; s.render.filepath = f'{r.DEST}/{coche}_{v}.jpg' if v not in ('tren', 'libreas') else f'{r.DEST}/{v}.jpg'; bpy.ops.render.render(write_still=True)
if __name__ == '__main__': main()
